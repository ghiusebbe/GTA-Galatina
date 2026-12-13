"""
Nuovi monumenti e luoghi delle citta' del Salento (pipeline kit.py + arredi CC0 Poly Haven):
- lecce_santa_croce   : Basilica di Santa Croce (Lecce) — facciata barocca e pianta sulla sagoma OSM
- corigliano_castello : Castello de' Monti (Corigliano d'Otranto) — pianta OSM, 4 torrioni, fossato, ponte, facciata barocca 1667, cortile
- melpignano_convento : Convento degli Agostiniani + Piazza della Pizzica (Melpignano)
- copertino_castello  : Castello di Copertino (1540) — fortezza stellare sulla sagoma OSM, fossato, ponte, portale, cortile e maschio
- castro_cattedrale   : Cattedrale dell'Annunziata (Castro) — transetto col rosone, portico, torre dell'orologio, facciata
- castro_torrione     : Torre Capanne e mura (Castro) — torrione, muri di pietrame, salita, blocchi messapici
- castro_porto_vecchio: Porto vecchio di Castro Marina — muro con gli archi dei depositi, blocco di tufo, colonna, scalo
- castro_zinzulusa    : Grotta Zinzulusa (Castro) — volta di roccia a strapiombo con le stalattiti, imbocco, approdo e sentiero
- nardo_piazza        : Piazza Salandra a Nardò — Guglia dell'Immacolata a cinque ordini con i santi e la statua in cima
- nardo_fontana_toro  : Fontana del Toro a Nardò — muro a timpano, arco bianco, edicola col toro, tazza, vasca
- leuca_basilica      : Basilica De Finibus Terrae a Leuca — facciata a due ordini, angeli, croce, colonna nel piazzale
- gallipoli_fontana_greca: Fontana Greca di Gallipoli — facciata antica coi rilievi modellati, attico, vasca
- gallipoli_castello  : Castello Angioino di Gallipoli — cortine a scarpa, torri tonde, torrione poligonale, Rivellino
- castro_castello     : Castello Aragonese di Castro — pianta OSM, torre tonda, torrione, bastione sulla piazza, portale e cortile

Uso:
    blender -b --python Tools/blender_landmark.py -- crea <id>       (una volta sola)
    blender -b Modelli/<id>.blend --python Modelli/citta_salento.py
    blender -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit import box, prism, wedge, slab, disc, half_disc, arch_band, arc_pts, lathe, cyl, ball, tube  # noqa: E402


# Santa Croce (Lecce): conci (texture propria, Tools/modelli/lecce_santa_croce_texture.py), pietra liscia dei membri scolpiti, fondi dei fregi
kit.COLORS["sc_pietra"] = (0.84, 0.767, 0.674)
kit.COLORS["sc_liscia"] = (0.76, 0.65, 0.51)
kit.COLORS["sc_fregio"] = (0.52, 0.43, 0.33)
kit.TILE["sc_pietra"] = 2.4
kit.TILE["sc_liscia"] = 1.6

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


SC_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")


def lecce_santa_croce():
    """Basilica di Santa Croce: corpo sulla sagoma OSM in conci di pietra leccese; facciata tutta modellata
    (barocco semplificato: colonne, trabeazioni, balconata, rosone, nicchie, statue, fastigio) sulle misure della foto vera."""
    S = "sc_pietra"

    # ---- 1. corpo: muri perimetrali, cornicione, parapetto e lastrico delle terrazze --------------------
    slab(S, poly_offset(SANTA_CROCE_POLY, 0.14), 0.0, 1.3)              # zoccolo appena sporgente
    slab(S, SANTA_CROCE_POLY, 1.3, 13.6)
    slab(S, poly_offset(SANTA_CROCE_POLY, 0.32), 12.95, 13.25)          # cornicione a due gole
    slab(S, poly_offset(SANTA_CROCE_POLY, 0.18), 12.7, 12.95)
    ring_wall(S, SANTA_CROCE_POLY, poly_offset(SANTA_CROCE_POLY, -0.4), 13.6, 14.35)
    slab("basolato", poly_offset(SANTA_CROCE_POLY, -0.4), 13.6, 13.68)

    W = kit.set_frame((-12.45, -30.13), (11.15, -28.13))                # fronte vero su Via Umberto I (~23,7 m)

    def anello(mat, x, z, a, b, t, d0, d1, n=16, t0=0.0, t1=2 * math.pi):
        """Fascia ad arco o anello in rilievo: solo fronte, bordo esterno e bordo interno (il retro è contro il muro)."""
        o, i = arc_pts(x, z, a, b, t0, t1, n), arc_pts(x, z, a - t, b - t, t0, t1, n)
        v = [kit.P(px, pz, d) for d in (d0, d1) for pts in (o, i) for px, pz in pts]
        m = n + 1
        fc = []
        for k in range(n):
            fc += [[2 * m + k, 2 * m + k + 1, 3 * m + k + 1, 3 * m + k], [k, k + 1, 2 * m + k + 1, 2 * m + k],
                   [m + k, m + k + 1, 3 * m + k + 1, 3 * m + k]]
        kit.add(mat, v, fc)

    def finestra(x, z0, z1, hw, d, mat=S):
        """Finestrone ad arco con mostra in pietra; d = filo del muro."""
        box("vetrina", x - hw, x + hw, z0, z1, d - 0.05, d + 0.04)
        half_disc("vetrina", x, z1, hw, d - 0.05, d + 0.04, seg=8)
        box(mat, x - hw - 0.24, x - hw, z0 - 0.1, z1, d, d + 0.2)
        box(mat, x + hw, x + hw + 0.24, z0 - 0.1, z1, d, d + 0.2)
        box(mat, x - hw - 0.36, x + hw + 0.36, z0 - 0.3, z0 - 0.08, d, d + 0.28)
        anello(mat, x, z1, hw + 0.24, hw + 0.24, 0.24, d, d + 0.2, n=8, t1=math.pi)

    # navata centrale: muri alti con cornice, finestroni, tetto a due falde basse in lastre
    NZ = 20.6
    box(S, -5.8, 5.8, 13.4, NZ, -54.0, -0.6)
    for s in (-1, 1):
        x0, x1 = sorted((s * 5.8, s * 6.12))
        box(S, x0, x1, NZ - 0.55, NZ, -54.0, -0.6)
        for sy in (-10.0, -18.0, -26.0, -46.0):                         # paraste fra le finestre
            xa, xb = sorted((s * 5.8, s * 6.05))
            box(S, xa, xb, 13.6, NZ - 0.55, sy - 0.55, sy + 0.55)
    wedge("basolato", -6.15, 6.15, [(-54.0, NZ), (-54.0, NZ + 0.1), (-0.6, NZ + 0.1), (-0.6, NZ)])
    kit.add("basolato", [kit.P(x, z, d) for d in (-54.0, -0.6) for x, z in ((-6.15, NZ + 0.1), (0.0, NZ + 2.1), (6.15, NZ + 0.1))],
            [[0, 1, 4, 3], [1, 2, 5, 4], [0, 2, 1], [3, 4, 5]])
    for dc in (-6.0, -14.0, -22.0, -50.0):
        for s in (-1, 1):
            a, b = kit.P(s * 5.8, 0, dc - 1.0), kit.P(s * 5.8, 0, dc + 1.0)
            vecchio = list(kit.frame)
            kit.set_frame((a[0], a[1]), (b[0], b[1])) if s < 0 else kit.set_frame((b[0], b[1]), (a[0], a[1]))
            finestra(0.0, 15.3, 17.6, 0.7, 0.0)
            kit.frame[:] = vecchio

    # transetto alto quanto la navata, con testate a timpano e oculo
    box(S, -13.8, 9.2, 13.4, 19.6, -41.5, -30.5)
    for x0, x1 in ((-14.1, -13.8), (9.2, 9.5)):
        box(S, x0, x1, 19.05, 19.6, -41.8, -30.2)
    wedge("basolato", -14.1, 9.5, [(-41.8, 19.6), (-36.0, 21.7), (-30.2, 19.6)])
    # tamburo ottagonale con finestre e paraste, cupola emisferica, lanterna
    DX, DD, R = 0.0, -36.0, 5.6
    DX0, DD0 = DX, DD
    cyl(S, DX, DD, 19.4, 25.2, R, R, seg=24)
    lathe(S, DX, DD, 25.2, [(0.0, R), (0.15, R + 0.3), (0.5, R + 0.35), (0.5, R - 0.1)], seg=24)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        ca, sa = math.cos(a), math.sin(a)
        px, pd = DX + (R + 0.02) * ca, DD + (R + 0.02) * sa
        tx, td = -sa, ca
        for w, z0, z1, mat, o in ((0.62, 21.4, 24.2, "vetrina", 0.0), (0.86, 21.15, 21.4, S, 0.1), (0.86, 24.2, 24.5, S, 0.1)):
            kit.add(mat, [kit.P(px + tx * e * w + ca * f, z, pd + td * e * w + sa * f) for f in (-0.3, o + 0.05) for z in (z0, z1)
                          for e in (-1, 1)], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
        a2 = k * math.pi / 4
        cyl(S, DX + (R + 0.05) * math.cos(a2), DD + (R + 0.05) * math.sin(a2), 19.6, 25.2, 0.34, 0.32, seg=6)
    CUP = [(0.0, 5.45), (0.9, 5.3), (2.0, 4.85), (3.1, 4.05), (4.1, 2.95), (4.8, 1.8), (5.15, 1.0)]
    lathe(S, DX, DD, 25.7, CUP, seg=24)
    for k in range(8):                         # costoloni
        a = k * math.pi / 4
        for (h0, r0), (h1, r1) in zip(CUP, CUP[1:]):
            tube("sc_liscia", (DX + (r0 + 0.04) * math.cos(a), 25.7 + h0, DD + (r0 + 0.04) * math.sin(a)),
                 (DX + (r1 + 0.04) * math.cos(a), 25.7 + h1, DD + (r1 + 0.04) * math.sin(a)), 0.16, seg=4)
    cyl(S, DX, DD, 30.8, 32.9, 1.0, 0.95, seg=8)
    lathe(S, DX, DD, 32.9, [(0.0, 1.2), (0.12, 1.2), (0.9, 0.5), (1.3, 0.12), (1.75, 0.04)], seg=8)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 8
        box("vetrina", DX + 1.0 * math.cos(a) - 0.16, DX + 1.0 * math.cos(a) + 0.16, 31.1, 32.5,
            DD + 1.0 * math.sin(a) - 0.16, DD + 1.0 * math.sin(a) + 0.16)

    # fianchi sulle due vie laterali: paraste e finestroni ad arco
    for a, b in (((9.65, -18.43), (7.85, 2.37)), ((-11.55, 0.47), (-9.95, -18.63))):
        hl = kit.set_frame(a, b)
        n = 4
        for k in range(n + 1):
            lx = -hl + 0.55 + k * (2 * hl - 1.1) / n
            box(S, lx - 0.5, lx + 0.5, 1.3, 12.7, 0.0, 0.22)
        for k in range(int(2 * hl / 0.7)):
            dx = -hl + 0.35 + k * 0.7
            box(S, dx - 0.14, dx + 0.14, 12.42, 12.7, 0.0, 0.2)
        for k in range(n):
            finestra(-hl + 0.55 + (k + 0.5) * (2 * hl - 1.1) / n, 6.6, 9.4, 0.8, 0.0)

    # ---- 2. facciata: tutta modellata, barocco semplificato ma a pezzi veri; misure prese sulla foto raddrizzata ----
    W = kit.set_frame((-12.45, -30.13), (11.15, -28.13))
    ZB = 0.75                                  # piano in cima alla gradinata: lo zero delle quote z qui sotto
    C, D = "sc_liscia", "sc_fregio"            # pietra liscia chiara dei membri scolpiti; fondo più scuro di fregi e specchiature

    def fbox(mat, x0, x1, z0, z1, d0, d1):
        box(mat, x0, x1, z0 + ZB, z1 + ZB, d0, d1)

    def fprism(mat, pts, d0, d1):
        prism(mat, [(x, z + ZB) for x, z in pts], d0, d1)

    def santo(x, z, d, h):
        """Statua panneggiata semplice (corpo tornito a pieghe, testa, braccia) nella pietra della facciata."""
        k = h / 1.72
        zb = z + ZB
        lathe(C, x, d, zb, [(0.0, 0.30), (0.35, 0.25), (0.82, 0.20), (1.10, 0.27), (1.18, 0.20), (1.26, 0.08)], k, 12, 0.72, (6, 0.10, 0.95))
        lathe(C, x, d, zb, [(1.26, 0.07), (1.34, 0.125), (1.45, 0.14), (1.56, 0.06)], k, 8, 0.9)
        lathe(C, x, d, zb - 0.0, [(0.0, 0.36), (0.05, 0.36)], k, 8, 0.8)
        for sd, mano in ((-1, (-0.10, 0.95, 0.24)), (1, (0.34, 1.25, 0.16))):
            gomito = (x + sd * 0.33 * k, zb + 0.80 * k, d + 0.08 * k)
            tube(C, (x + sd * 0.25 * k, zb + 1.08 * k, d), gomito, 0.075 * k, 0.065 * k, seg=6)
            tube(C, gomito, (x + mano[0] * k, zb + mano[1] * k, d + mano[2] * k), 0.065 * k, 0.05 * k, seg=6)

    def colonna(cx, d, z0, h, r0, r1, seg=16):
        """Colonna con capitello a foglie (corona increspata) e quattro volute d'angolo sotto l'abaco."""
        column(cx, d, z0, h, r0, r1, mat=C, seg=seg)
        zc = z0 + 0.54 + max(0.5, h - 1.34)
        lathe(C, cx, d, zc - 0.06, [(0.0, r1 * 1.02), (0.06, r1 * 1.14), (0.12, r1 * 1.02)], seg=seg)
        lathe(C, cx, d, zc + 0.02, [(0.0, r1 * 1.12), (0.3, r1 * 1.42), (0.32, r1 * 1.1)], seg=16, folds=(8, 0.13, 0.33))
        lathe(C, cx, d, zc + 0.3, [(0.0, r1 * 1.1), (0.26, r1 * 1.5), (0.28, r1 * 1.1)], seg=16, folds=(4, 0.2, 0.3))
        a = r1 * 1.4
        for ex in (-1, 1):
            for ed in (-1, 1):
                box(C, cx + ex * a - 0.09, cx + ex * a + 0.09, zc + 0.42, zc + 0.68, d + ed * a - 0.09, d + ed * a + 0.09)

    def putto(x, z, d, k=1.0):
        """Puttino: corpo, testa e braccia; alto circa 0,75 m per k = 1."""
        zb = z + ZB
        lathe(C, x, d, zb, [(0.0, 0.1), (0.14, 0.13), (0.3, 0.14), (0.44, 0.1), (0.5, 0.05)], k, 6, 0.8)
        ball(C, x, zb + 0.6 * k, d, 0.105 * k, seg=6)
        for e in (-1, 1):
            tube(C, (x + e * 0.12 * k, zb + 0.42 * k, d), (x + e * 0.24 * k, zb + 0.3 * k, d + 0.08 * k), 0.04 * k, seg=4)
            tube(C, (x + e * 0.24 * k, zb + 0.3 * k, d + 0.08 * k), (x + e * 0.16 * k, zb + 0.44 * k, d + 0.16 * k), 0.035 * k, seg=4)

    def cherubino(x, z, d, k=1.0):
        """Testa di cherubino con due ali, in rilievo."""
        ball(C, x, z + ZB, d + 0.1 * k, 0.17 * k, seg=8)
        for e in (-1, 1):
            fprism(C, [(x + e * 0.12 * k, z - 0.05 * k), (x + e * 0.62 * k, z + 0.22 * k), (x + e * 0.5 * k, z - 0.02 * k), (x + e * 0.56 * k, z - 0.2 * k),
                       (x + e * 0.3 * k, z - 0.12 * k), (x + e * 0.2 * k, z - 0.25 * k)], d, d + 0.07 * k)

    def urna(x, z, d, k=1.0, seg=8):
        lathe(C, x, d, z + ZB, [(0.0, 0.16), (0.08, 0.16), (0.12, 0.09), (0.2, 0.2), (0.42, 0.3), (0.6, 0.22), (0.68, 0.1), (0.76, 0.15),
                                (0.84, 0.06), (0.98, 0.02)], k, seg)

    def festoni(x0, x1, z, d, passo=0.8):
        """Fregio: rosette alternate a festoni pendenti."""
        n = max(1, int((x1 - x0) / passo))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            if i % 2 == (n // 2) % 2:
                disc(C, x, z + ZB, 0.25, d, d + 0.08, seg=8)
                disc(D, x, z + ZB, 0.1, d + 0.08, d + 0.11, seg=6)
            else:
                anello(C, x, z + 0.22 + ZB, 0.36, 0.5, 0.11, d, d + 0.08, n=6, t0=math.pi, t1=2 * math.pi)

    def dentelli(x0, x1, z, d, passo=0.42):
        n = int((x1 - x0) / passo)
        for i in range(n):
            cx = x0 + (x1 - x0) * (i + 0.5) / n
            fbox(C, cx - 0.1, cx + 0.1, z, z + 0.2, d, d + 0.16)

    def borchie(x0, x1, z, d, passo, r):
        n = max(1, int((x1 - x0) / passo))
        for i in range(n):
            disc(C, x0 + (x1 - x0) * (i + 0.5) / n, z + ZB, r, d, d + 0.07, seg=4)

    def oculo(x, z, r):
        disc("vetrina", x, z + ZB, r * 0.8, 0.25, 0.3, seg=16)
        anello(C, x, z + ZB, r, r, r * 0.12, 0.25, 0.58, n=16, t0=0.0, t1=2 * math.pi)
        anello(C, x, z + ZB, r * 0.88, r * 0.88, r * 0.1, 0.25, 0.45, n=16, t0=0.0, t1=2 * math.pi)
        for q in range(8):
            disc(C, x + r * 1.12 * math.cos(q * math.pi / 4 + math.pi / 8), z + ZB + r * 1.12 * math.sin(q * math.pi / 4 + math.pi / 8), r * 0.11, 0.25, 0.34, seg=6)
        fbox(C, x - 0.04, x + 0.04, z - r * 0.8, z + r * 0.8, 0.3, 0.34)
        fbox(C, x - r * 0.8, x + r * 0.8, z - 0.04, z + 0.04, 0.3, 0.34)

    for k in range(5):                         # gradinata di cinque alzate
        box("basolato", -W - 0.4, W + 0.4, k * 0.15, (k + 1) * 0.15, 0.0, 3.6 - k * 0.45)

    # -- ordine inferiore: parete a conci, zoccolo, sei colonne lisce su piedistallo con parasta --
    box(S, -W, W, ZB, ZB + 12.2, -0.6, 0.25)
    fbox(C, -W, W, 0.0, 0.55, 0.25, 0.4)
    COL = (4.1, 8.15, 10.9)
    for a in COL:
        for cx in (-a, a):
            fbox(C, cx - 0.58, cx + 0.58, 0.55, 8.1, 0.25, 0.42)
            fbox(C, cx - 0.72, cx + 0.72, 0.0, 0.75, 0.25, 1.55)
            fbox(C, cx - 0.8, cx + 0.8, 0.75, 0.9, 0.25, 1.63)
            colonna(cx, 0.9, ZB + 0.9, 7.2, 0.46, 0.40)
            fbox(C, cx - 0.72, cx + 0.72, 8.08, 8.5, 0.25, 1.5)          # risalti della trabeazione sopra la colonna
            fbox(D, cx - 0.66, cx + 0.66, 8.5, 9.5, 0.25, 1.42)
            disc(C, cx, 9.0 + ZB, 0.32, 1.42, 1.5, seg=10)
            disc(D, cx, 9.0 + ZB, 0.14, 1.5, 1.53, seg=6)
            fbox(C, cx - 0.76, cx + 0.76, 9.48, 9.9, 0.25, 1.56)
            fbox(C, cx - 0.95, cx + 0.95, 9.88, 10.34, 0.25, 1.8)
    # archetti pensili sotto l'architrave, fra una colonna e l'altra
    for x0, x1 in ((-10.25, -8.8), (-7.5, -4.75), (4.75, 7.5), (8.8, 10.25), (-3.4, -2.9), (2.9, 3.4)):
        n = max(1, round((x1 - x0) / 0.92))
        for i in range(n):
            anello(C, x0 + (x1 - x0) * (i + 0.5) / n, 7.45 + ZB, (x1 - x0) / n / 2, 0.5, 0.11, 0.25, 0.36, n=6, t1=math.pi)
    # trabeazione: architrave, fregio con borchie, dentelli, cornice
    fbox(C, -W, W, 8.1, 8.5, 0.25, 0.7)
    fbox(D, -W, W, 8.5, 9.5, 0.25, 0.6)
    xs = [-W] + [s * a + e for s in (-1, 1) for a in COL for e in (-0.76, 0.76)] + [W]
    xs.sort()
    for x0, x1 in zip(xs[0::2], xs[1::2]):
        festoni(x0 + 0.15, x1 - 0.15, 9.0, 0.6)
        dentelli(x0 + 0.1, x1 - 0.1, 9.49, 0.85)
        nm = max(1, int((x1 - x0) / 0.55))
        for i in range(nm):
            mx = x0 + (x1 - x0) * (i + 0.5) / nm
            kit.wedge(C, mx - 0.08, mx + 0.08, [(1.08, 9.7 + ZB), (1.14, 9.7 + ZB), (1.28, 9.84 + ZB), (1.28, 9.9 + ZB), (1.08, 9.9 + ZB)])
    fbox(C, -W, W, 9.5, 9.7, 0.25, 0.85)
    fbox(C, -W - 0.15, W + 0.15, 9.9, 10.3, 0.25, 1.3)
    fbox(C, -W - 0.08, W + 0.08, 9.7, 9.9, 0.25, 1.08)
    # balconata: 13 mensoloni a voluta, soletta, balaustra con pilastrini e balaustri veri
    PIL = [-11.3 + k * (22.6 / 12.0) for k in range(13)]
    for tx in PIL:
        kit.wedge(C, tx - 0.3, tx + 0.3, [(0.25, 10.3 + ZB), (0.7, 10.3 + ZB), (0.85, 10.75 + ZB), (1.1, 11.0 + ZB), (1.3, 11.45 + ZB),
                                           (1.36, 11.9 + ZB), (0.25, 11.9 + ZB)])
        # telamone inginocchiato che regge la soletta, alternato a un leone accovacciato
        if PIL.index(tx) % 2 == 0:
            fbox(C, tx - 0.2, tx + 0.2, 10.36, 10.72, 1.25, 1.66)                                 # gambe piegate
            lathe(C, tx, 1.45, 10.72 + ZB, [(0.0, 0.15), (0.2, 0.17), (0.42, 0.26), (0.5, 0.24), (0.56, 0.08)], seg=8, squash=0.62)
            ball(C, tx, 11.43 + ZB, 1.52, 0.13, seg=8)
            for e in (-1, 1):
                tube(C, (tx + e * 0.24, 11.18 + ZB, 1.45), (tx + e * 0.43, 11.42 + ZB, 1.5), 0.07, 0.06, seg=5)
                tube(C, (tx + e * 0.43, 11.42 + ZB, 1.5), (tx + e * 0.3, 11.88 + ZB, 1.55), 0.06, 0.05, seg=5)
        else:
            lathe(C, tx, 1.4, 10.36 + ZB, [(0.0, 0.26), (0.3, 0.27), (0.62, 0.2), (0.74, 0.1)], seg=8, squash=0.85)   # corpo seduto
            for e in (-1, 1):
                fbox(C, tx + e * 0.1 - 0.06, tx + e * 0.1 + 0.06, 10.36, 10.95, 1.58, 1.72)       # zampe davanti
            lathe(C, tx, 1.5, 11.0 + ZB, [(0.0, 0.2), (0.14, 0.27), (0.3, 0.2)], seg=8, folds=(8, 0.15, 0.3))           # criniera
            ball(C, tx, 11.28 + ZB, 1.6, 0.17, seg=8)
            fbox(C, tx - 0.08, tx + 0.08, 11.14, 11.28, 1.7, 1.86)                                # muso
        fbox(D, tx - 0.36, tx + 0.36, 11.62, 11.9, 0.25, 1.68)
    fbox(C, -W - 0.2, W + 0.2, 11.9, 12.15, 0.25, 1.82)
    fbox(C, -W - 0.15, W + 0.15, 12.15, 12.32, 1.42, 1.74)
    fbox(C, -W - 0.2, W + 0.2, 13.14, 13.32, 1.4, 1.78)
    for tx in PIL:
        fbox(C, tx - 0.2, tx + 0.2, 12.32, 13.14, 1.44, 1.72)
        fbox(D, tx - 0.12, tx + 0.12, 12.45, 13.0, 1.72, 1.75)
    for xa, xb in zip(PIL, PIL[1:]):
        for i in range(5):
            lathe(C, xa + 0.2 + (xb - xa - 0.4) * (i + 0.5) / 5, 1.58, 12.32 + ZB,
                  [(0.0, 0.1), (0.08, 0.06), (0.3, 0.14), (0.7, 0.05), (0.82, 0.1)], seg=6)

    # -- portale maggiore: colonne binate su piedistalli, trabeazione spezzata, stemma fra due volute --
    fbox("legno", -1.12, 1.12, 0.0, 4.9, 0.25, 0.32)
    for s in (-1, 1):
        fbox(C, s * 1.12, s * 1.42, 0.0, 4.9, 0.25, 0.62)             # stipiti
        fbox(C, s * 1.42, s * 3.15, 0.0, 7.2, 0.25, 0.5)              # fondale dell'edicola
        fbox(C, s * 1.5, s * 3.05, 0.0, 1.15, 0.5, 1.45)              # piedistallo doppio
        fbox(C, s * 1.44, s * 3.11, 1.15, 1.3, 0.5, 1.52)
        fbox(D, s * 1.75, s * 2.8, 0.28, 0.9, 1.45, 1.49)
        for cx in (1.84, 2.68):
            colonna(s * cx, 1.05, ZB + 1.3, 4.7, 0.21, 0.19, seg=10)
        fbox(C, s * 1.5, s * 3.05, 6.0, 6.3, 0.25, 1.42)              # trabeazione sopra le colonne binate
        fbox(D, s * 1.55, s * 3.0, 6.3, 6.75, 0.25, 1.36)
        fbox(C, s * 1.42, s * 3.15, 6.75, 7.0, 0.25, 1.56)
        fprism(C, [(s * 1.42, 7.0), (s * 3.15, 7.0), (s * 3.15, 7.25), (s * 1.42, 7.75)], 0.25, 1.4)    # mezzo timpano spezzato
        urna(s * 2.3, 7.5, 0.95, 0.9)
        kit.spiral(C, s * 1.0, 7.5 + ZB, 0.4, 0.25, 0.6, s=s, turns=1.4, t=0.15)
    fbox(C, -1.42, 1.42, 4.9, 5.3, 0.25, 0.7)                          # architrave del portone
    fbox(D, -1.42, 1.42, 5.3, 6.0, 0.25, 0.5)
    festoni(-1.3, 1.3, 5.6, 0.5, 0.52)
    fbox(C, -1.5, 1.5, 6.0, 6.25, 0.25, 0.8)
    fprism(C, [(-0.62, 6.25), (0.62, 6.25), (0.72, 7.6), (0.45, 8.0), (-0.45, 8.0), (-0.72, 7.6)], 0.25, 0.78)   # stemma
    fprism(D, [(-0.42, 6.55), (0.42, 6.55), (0.48, 7.45), (0.0, 7.8), (-0.48, 7.45)], 0.78, 0.84)
    disc("lettere_oro", 0.0, 3.55 + ZB, 0.3, 0.32, 0.36, seg=10)      # stemma sul portone
    # -- portali laterali con edicola, oculo grande sopra; oculi piccoli nelle campate esterne --
    for s in (-1, 1):
        px = s * 6.12
        fbox("legno", px - 0.58, px + 0.58, 0.0, 2.75, 0.25, 0.32)
        for e in (-1, 1):
            fbox(C, px + e * 0.58, px + e * 0.95, 0.0, 2.95, 0.25, 0.55)
        fbox(C, px - 1.05, px + 1.05, 2.75, 3.1, 0.25, 0.62)
        fbox(D, px - 0.95, px + 0.95, 3.1, 3.9, 0.25, 0.48)
        fbox(C, px - 0.3, px + 0.3, 3.12, 3.22, 0.48, 0.7)
        santo(px, 3.22, 0.58, 0.62)
        for e in (-1, 1):
            kit.spiral(C, px + e * 0.72, 3.5 + ZB, 0.24, 0.48, 0.54, s=e, turns=1.2, t=0.09)
        fbox(C, px - s * 3.45 - 0.42, px - s * 3.45 + 0.42, 3.2, 3.55, 0.25, 0.3)             # lapide accanto all'oculo piccolo
        fbox(C, px - 1.15, px + 1.15, 3.9, 4.15, 0.25, 0.78)
        fprism(C, [(px - 1.15, 4.15), (px + 1.15, 4.15), (px, 4.7)], 0.25, 0.7)
        for e in (-1, 1):
            urna(px + e * 0.95, 4.15, 0.52, 0.5, 6)
        oculo(px, 6.05, 1.2)
        oculo(s * 9.52, 5.3, 0.8)

    # -- ordine superiore: parete, quattro colonne su piedistallo, trabeazione --
    WU = 8.68
    fbox(S, -WU, WU, 12.1, 20.9, -0.6, 0.25)
    CU = (4.05, 7.97)
    for a in CU:
        for cx in (-a, a):
            fbox(C, cx - 0.48, cx + 0.48, 13.3, 20.0, 0.25, 0.38)
            fbox(C, cx - 0.55, cx + 0.55, 13.3, 14.15, 0.25, 1.15)
            fbox(C, cx - 0.62, cx + 0.62, 14.15, 14.3, 0.25, 1.22)
            fbox(D, cx - 0.36, cx + 0.36, 13.5, 13.95, 1.15, 1.19)
            colonna(cx, 0.75, ZB + 14.3, 5.7, 0.38, 0.33)
            lathe(D, cx, 0.75, ZB + 14.9, [(0.0, 0.395), (1.2, 0.385)], seg=16)
            lathe(C, cx, 0.75, ZB + 18.0, [(0.0, 0.36), (0.1, 0.42), (0.2, 0.36)], seg=16)
            for q in range(20):
                a0, a1 = q * math.pi / 5, (q + 1) * math.pi / 5
                tube(C, (cx + 0.375 * math.cos(a0), ZB + 16.35 + q * 0.08, 0.75 + 0.375 * math.sin(a0)),
                     (cx + 0.375 * math.cos(a1), ZB + 16.35 + (q + 1) * 0.08, 0.75 + 0.375 * math.sin(a1)), 0.045, seg=4)
                tube(C, (cx + 0.365 * math.cos(-a0), ZB + 18.25 + q * 0.085, 0.75 + 0.365 * math.sin(-a0)),
                     (cx + 0.365 * math.cos(-a1), ZB + 18.25 + (q + 1) * 0.085, 0.75 + 0.365 * math.sin(-a1)), 0.045, seg=4)
            lathe(C, cx, 0.75, ZB + 16.1, [(0.0, 0.38), (0.1, 0.44), (0.2, 0.38)], seg=16)       # anello a un terzo del fusto
            fbox(C, cx - 0.58, cx + 0.58, 19.98, 20.4, 0.25, 1.2)
            fbox(D, cx - 0.52, cx + 0.52, 20.4, 21.2, 0.25, 1.12)
            disc(C, cx, 20.8 + ZB, 0.28, 1.12, 1.2, seg=10)
            disc(D, cx, 20.8 + ZB, 0.12, 1.2, 1.23, seg=6)
            fbox(C, cx - 0.62, cx + 0.62, 21.18, 21.55, 0.25, 1.28)
            fbox(C, cx - 0.8, cx + 0.8, 21.53, 22.05, 0.25, 1.5)
    fbox(C, -WU - 0.2, WU + 0.2, 20.0, 20.4, 0.25, 0.62)
    fbox(D, -WU - 0.2, WU + 0.2, 20.4, 21.2, 0.25, 0.55)
    xs = sorted([-WU - 0.2] + [s * a + e for s in (-1, 1) for a in CU for e in (-0.62, 0.62)] + [WU + 0.2])
    for x0, x1 in zip(xs[0::2], xs[1::2]):
        festoni(x0 + 0.12, x1 - 0.12, 20.8, 0.55)
        dentelli(x0 + 0.1, x1 - 0.1, 21.34, 0.75)
        nm = max(1, int((x1 - x0) / 0.55))
        for i in range(nm):
            mx = x0 + (x1 - x0) * (i + 0.5) / nm
            kit.wedge(C, mx - 0.07, mx + 0.07, [(0.75, 21.05 + ZB), (0.8, 21.05 + ZB), (0.98, 21.28 + ZB), (0.98, 21.33 + ZB), (0.75, 21.33 + ZB)])
    fbox(C, -WU - 0.3, WU + 0.3, 21.2, 21.55, 0.25, 0.75)
    fbox(C, -WU - 0.55, WU + 0.55, 21.55, 22.0, -0.6, 1.05)
    # grande rosone: vetro con dodici raggi, tre ghirlande concentriche a gradini
    rz = 16.0 + ZB
    disc("vetrina", 0.0, rz, 1.62, 0.25, 0.28, seg=32)
    for k in range(24):
        a = k * math.pi / 12
        tube(C, (0.3 * math.cos(a), rz + 0.3 * math.sin(a), 0.3), (1.6 * math.cos(a), rz + 1.6 * math.sin(a), 0.3), 0.035, seg=4)
    anello(C, 0.0, rz, 0.38, 0.38, 0.14, 0.25, 0.36, n=12, t0=0.0, t1=2 * math.pi)
    anello(C, 0.0, rz, 1.0, 1.0, 0.07, 0.27, 0.33, n=24, t0=0.0, t1=2 * math.pi)
    for k in range(24):                        # archetti sul bordo del vetro
        a = (k + 0.5) * math.pi / 12
        disc(C, 1.5 * math.cos(a), rz + 1.5 * math.sin(a), 0.1, 0.28, 0.33, seg=5)
    anello(C, 0.0, rz, 2.0, 2.0, 0.4, 0.25, 0.5, n=32, t0=0.0, t1=2 * math.pi)
    anello(D, 0.0, rz, 2.52, 2.52, 0.52, 0.25, 0.62, n=32, t0=0.0, t1=2 * math.pi)
    anello(C, 0.0, rz, 3.0, 3.0, 0.48, 0.25, 0.85, n=32, t0=0.0, t1=2 * math.pi)
    anello(C, 0.0, rz, 3.22, 3.22, 0.22, 0.25, 0.6, n=32, t0=0.0, t1=2 * math.pi)
    for k in range(32):                        # foglie della ghirlanda esterna
        a = (k + 0.5) * math.pi / 16
        disc(C, 2.76 * math.cos(a), rz + 2.76 * math.sin(a), 0.15, 0.85, 0.93, seg=4)
    for k in range(20):
        a = (k + 0.5) * math.pi / 10
        disc(C, 2.26 * math.cos(a), rz + 2.26 * math.sin(a), 0.17, 0.62, 0.72, seg=8)
    # nicchie con i santi Benedetto e Celestino V
    for s in (-1, 1):
        nx = s * 6.0
        fbox(D, nx - 0.72, nx + 0.72, 13.95, 16.6, 0.25, 0.3)
        half_disc(D, nx, 16.6 + ZB, 0.72, 0.25, 0.3, seg=12)
        anello(C, nx, 16.6 + ZB, 0.95, 0.95, 0.23, 0.25, 0.55, n=12, t1=math.pi)
        for q in range(5):                         # conchiglia nel catino
            a = (q + 1) * math.pi / 6
            tube(C, (nx, 16.62 + ZB, 0.31), (nx + 0.68 * math.cos(a), 16.62 + ZB + 0.68 * math.sin(a), 0.31), 0.02, 0.06, seg=4)
        for e in (-1, 1):
            fbox(C, nx + e * 0.72, nx + e * 0.95, 13.95, 16.6, 0.25, 0.55)
        fbox(C, nx - 1.15, nx + 1.15, 13.3, 13.95, 0.25, 0.8)
        fbox(C, nx - 1.25, nx + 1.25, 17.75, 18.05, 0.25, 0.78)
        fprism(C, [(nx - 1.25, 18.05), (nx + 1.25, 18.05), (nx, 18.9)], 0.25, 0.72)
        disc(D, nx, 19.55 + ZB, 0.3, 0.25, 0.33, seg=8)
        santo(nx, 13.95, 0.52, 2.3)
        tube(C, (nx + s * 0.42, 14.0 + ZB, 0.62), (nx + s * 0.42, 16.35 + ZB, 0.62), 0.03, seg=5)      # pastorale
        anello(C, nx + s * 0.3, 16.35 + ZB, 0.15, 0.15, 0.05, 0.6, 0.65, n=6, t0=0.0, t1=math.pi)
        urna(nx, 18.9, 0.5, 0.55, 6)
        anello(C, nx, 16.05 + ZB, 0.27, 0.27, 0.05, 0.32, 0.36, n=12)
        for e in (-1, 1):                          # volute ai lati del timpano e putti seduti sulla mensola
            kit.spiral(C, nx + e * 1.05, 17.45 + ZB, 0.26, 0.25, 0.4, s=e, turns=1.2, t=0.1)
            putto(nx + e * 0.98, 13.95, 0.6, 0.75)
    # volute di raccordo e statue di Fede e Fortezza sui piedistalli ai lati
    for s in (-1, 1):
        fprism(C, [(s * 8.6, 19.5), (s * 8.95, 18.7), (s * 9.05, 17.2), (s * 9.3, 15.8), (s * 9.75, 14.9), (s * 10.5, 14.5),
                   (s * 10.5, 13.3), (s * 8.6, 13.3)], -0.25, 0.42)
        kit.spiral(C, s * 9.5, 14.2 + ZB, 0.62, 0.42, 0.56, s=-s, turns=1.5, t=0.2)
        kit.spiral(C, s * 8.98, 18.6 + ZB, 0.36, 0.42, 0.52, s=s, turns=1.3, t=0.14)
        fbox(C, s * 9.6, s * 10.7, 13.3, 14.4, 0.45, 1.3)
        fbox(C, s * 9.52, s * 10.78, 14.4, 14.6, 0.4, 1.36)
        santo(s * 10.15, 14.6, 0.88, 2.9)
        fbox(D, s * 9.75, s * 10.55, 13.5, 14.2, 1.3, 1.33)
        if s < 0:                                  # la Fede con la croce, la Fortezza con la colonna
            tube(C, (s * 10.72, 14.65 + ZB, 1.0), (s * 10.72, 17.6 + ZB, 1.0), 0.045, seg=5)
            tube(C, (s * 10.72 - 0.4, 16.95 + ZB, 1.0), (s * 10.72 + 0.4, 16.95 + ZB, 1.0), 0.045, seg=5)
        else:
            lathe(C, s * 10.72, 1.0, 14.6 + ZB, [(0.0, 0.2), (0.1, 0.2), (0.14, 0.14), (1.5, 0.12), (1.56, 0.19), (1.66, 0.19)], seg=8)

    # -- fastigio: edicola con il cartiglio, coronamento a volute, due frontoni curvi ai lati, acroteri --
    fbox(C, -2.05, 2.05, 22.0, 25.3, -0.35, 0.55)
    for s in (-1, 1):
        fbox(C, s * 1.55, s * 2.05, 22.0, 25.3, 0.55, 0.72)
    fbox(C, -2.35, 2.35, 25.3, 25.75, -0.35, 0.9)
    disc(D, 0.0, 23.65 + ZB, 1.12, 0.55, 0.6, seg=24)
    for k in range(16):
        a = (k + 0.5) * math.pi / 8
        disc(C, 1.2 * math.cos(a), 23.65 + ZB + 1.2 * math.sin(a), 0.09, 0.74, 0.8, seg=5)
    festoni(-1.5, 1.5, 24.95, 0.55, 0.75)
    dentelli(-2.25, 2.25, 25.1, 0.55, 0.36)
    anello(C, 0.0, 23.65 + ZB, 1.3, 1.3, 0.2, 0.55, 0.74, n=24, t0=0.0, t1=2 * math.pi)
    fbox(C, -0.11, 0.11, 22.95, 24.35, 0.6, 0.68)
    fbox(C, -0.6, 0.6, 23.6, 23.82, 0.6, 0.68)
    fprism(C, [(-1.75, 25.75), (1.75, 25.75), (1.2, 26.25), (0.8, 26.4), (0.7, 27.0), (0.0, 27.75), (-0.7, 27.0), (-0.8, 26.4),
               (-1.2, 26.25)], -0.2, 0.5)
    urna(0.0, 27.7, 0.15, 0.8)
    disc(D, 0.0, 26.75 + ZB, 0.36, 0.5, 0.56, seg=10)
    for s in (-1, 1):
        kit.spiral(C, s * 1.42, 26.2 + ZB, 0.42, 0.5, 0.62, s=s, turns=1.4, t=0.15)
        urna(s * 2.05, 25.75, 0.3, 0.6, 6)
        arch_band(C, s * 4.15, 22.0 + ZB, 1.85, 2.7, 0.45, -0.3, 0.6, n=16)
        anello(C, s * 4.15, 22.0 + ZB, 2.0, 2.85, 0.16, -0.3, 0.75, n=16, t1=math.pi)
        prism(D, arc_pts(s * 4.15, 22.0 + ZB, 1.42, 2.27, n=16), -0.25, 0.3)
        kit.spiral(C, s * 4.15, 23.0 + ZB, 0.8, 0.3, 0.46, s=-s, turns=1.6, t=0.2)
        for ax, h in ((6.7, 0.75), (8.5, 0.6)):
            fbox(C, s * ax - 0.3, s * ax + 0.3, 22.0, 22.0 + h, 0.1, 0.7)
            fbox(C, s * ax - 0.36, s * ax + 0.36, 22.0 + h, 22.0 + h + 0.1, 0.04, 0.76)
            urna(s * ax, 22.1 + h, 0.4, 0.95)

    # -- rifiniture: putti sulla balaustra, cherubini e volute attorno al rosone, stemmi, pinnacoli --
    for i, tx in enumerate(PIL):
        if abs(tx) < WU + 0.9 and min(abs(abs(tx) - a) for a in CU) > 0.75:
            putto(tx, 13.32, 1.58, 0.9 if i % 2 else 1.0)
        else:
            urna(tx, 13.32, 1.58, 0.6, 6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            kit.spiral(C, sx * 2.95, 16.0 + sz * 2.95 + ZB, 0.5, 0.25, 0.34, s=sx, turns=1.4, t=0.14)
            disc(C, sx * 2.2, 16.0 + sz * 3.35 + ZB, 0.16, 0.25, 0.33, seg=6)
    cherubino(0.0, 19.55, 0.25, 1.3)
    for s in (-1, 1):
        cherubino(s * 6.0, 19.55, 0.33, 0.9)
        putto(s * 1.05, 7.0, 0.62, 0.85)                                       # putti che reggono lo stemma del portale
        kit.spiral(C, s * 2.62, 22.55 + ZB, 0.42, -0.1, 0.5, s=s, turns=1.3, t=0.13)      # raccordo fra edicola e frontoni curvi
        urna(s * 4.15, 24.7, 0.2, 0.8)
        for e in (-1, 1):
            disc(C, s * 4.15 + e * 1.1, 22.55 + ZB, 0.2, 0.3, 0.38, seg=6)
        fbox(D, s * 1.62, s * 1.98, 22.4, 24.9, 0.72, 0.75)
        fprism(C, [(s * 9.6, 5.3 + 1.15), (s * 9.9, 5.3 + 1.5), (s * 9.52, 5.3 + 1.75), (s * 9.14, 5.3 + 1.5), (s * 9.44, 5.3 + 1.15)], 0.25, 0.33)
        cherubino(s * 6.12, 7.55, 0.25, 0.8)
    urna(0.0, 8.0, 0.5, 0.55, 6)                                               # corona sullo stemma
    # lanterna della cupola: colonnine e cornice
    for k in range(8):
        a = k * math.pi / 4
        cyl(C, DX0 + 1.08 * math.cos(a), DD0 + 1.08 * math.sin(a), 30.8, 32.9, 0.1, seg=5)
    kit.lathe(C, DX0, DD0, 32.75, [(0.0, 1.05), (0.12, 1.32), (0.2, 1.32)], seg=16)

    ob = kit.build("lecce_santa_croce")
    for nome in ("sc_pietra", "sc_liscia"):
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = bpy.data.images.load(os.path.join(SC_TEX, "lecce_" + nome + ".png"), check_existing=True)
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- 4. Castello di Copertino (1540, Evangelista Menga) -----------------------------
# Pianta da OpenStreetMap (way 246786944), in metri dal punto del luogo. Il luogo ha heading 90: x = -nord, y = est.
COP_POLY = [
    (67.4, -29.9), (48.8, -2.9), (38.6, -5.3), (23.5, 34.6), (32.1, 38.9), (25.2, 75.6), (-3.4, 54.1), (-1.4, 47.8),
    (-9.7, 42.8), (-46.6, 20.7), (-51.5, 29.4), (-78.6, 21.3), (-54.9, 0.1), (-48.5, 2.9), (-22.2, -39.1),
    (-28.9, -42.6), (-21.5, -72.0), (-2.6, -51.9), (-6.4, -44.3), (32.8, -26.0), (35.8, -32.9),
]
# muro di sostegno del fossato (OSM way 1288441603): è anche la sagoma dello "scavo" in world.json
COP_FOSSATO = [
    (-89.3, 22.8), (-91.4, 25.9), (-86.7, 31.8), (-73.7, 35.9), (-39.3, 53.0), (-32.8, 52.6), (-30.7, 45.7), (-24.6, 48.1),
    (-25.6, 51.7), (-16.6, 55.8), (-14.5, 57.7), (-14.2, 63.1), (10.6, 81.8), (26.3, 91.2), (32.8, 92.8), (35.1, 84.7),
    (36.4, 77.3), (37.9, 62.5), (38.1, 57.0), (38.7, 51.6), (38.7, 45.8), (42.7, 41.5), (40.0, 38.6), (47.4, 19.8),
    (55.7, 9.1), (61.3, 4.0), (65.2, -0.3), (66.5, -2.0), (69.4, -1.3), (69.8, -5.8), (77.0, -46.4), (67.9, -52.6),
    (16.7, -58.0), (12.8, -60.7), (-25.4, -91.6), (-34.3, -73.4), (-37.3, -63.4), (-47.4, -38.0), (-59.5, -16.9),
    (-68.8, -21.1), (-78.4, -7.6), (-71.5, -3.1), (-71.1, 1.1),
]
# cortile, dalla pianta di Cazzato e Costantini (1997) riportata sulla sagoma OSM (scarto entro 1,8 m)
COP_CORTE = [(1.4, 30.8), (-26.0, 15.5), (-12.4, -4.1), (3.2, -0.9), (5.2, 7.2), (2.3, 22.4)]
COP_A, COP_B = (-1.4, 47.8), (-46.6, 20.7)      # cortina d'ingresso, vista da fuori da sinistra a destra
COP_XP = -16.66                                 # asse del portale lungo la cortina

kit.COLORS.update({
    "cop_carparo": (0.80, 0.66, 0.45), "cop_scarpa": (0.58, 0.49, 0.35), "cop_roccia": (0.50, 0.45, 0.37),
    "cop_cordone": (0.86, 0.74, 0.54), "cop_portale": (0.90, 0.83, 0.68), "cop_ombra": (0.66, 0.56, 0.40),
    "cop_buio": (0.15, 0.12, 0.09), "cop_erba": (0.37, 0.45, 0.23),
})
kit.TILE.update({"cop_carparo": 3.2, "cop_scarpa": 3.2, "cop_roccia": 5.0, "cop_portale": 2.4, "cop_erba": 6.0})


def _pietre_texture(prefisso, seme, spec):
    """Texture di pietra generate e salvate in Modelli/textures: spec = {materiale: ("conci", lato, corsi, per_riga,
    variazione, fuga, macchie) oppure ("rumore", lato, forza, punti)}."""
    import numpy as np
    rng = np.random.default_rng(seme)

    def sfuma(n, celle):
        a = np.kron(rng.uniform(-1, 1, (celle, celle)), np.ones((n // celle, n // celle)))
        k = max(1, n // celle // 3)
        for _ in range(3):
            a = (a + np.roll(a, k, 0) + np.roll(a, -k, 0) + np.roll(a, k, 1) + np.roll(a, -k, 1)) / 5
        return a

    def conci(nome, n, corsi, per_riga, var, fuga, macchie):
        y, x = np.mgrid[0:n, 0:n]
        corso = y * corsi // n
        xo = (x + (corso % 2) * (n // (2 * per_riga)) + corso * 29) % n
        tono = 1 + rng.uniform(-var, var * 0.8, (corsi, per_riga))[corso, xo * per_riga // n]
        grana = np.kron(rng.uniform(-0.035, 0.035, (64, 64)), np.ones((n // 64, n // 64)))
        t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (tono + grana + sfuma(n, 8) * macchie)[..., None]
        t[((y * corsi % n) < corsi * 1.3) | ((xo * per_riga % n) < per_riga * 1.3)] *= fuga
        return t

    def rumore(nome, n, forza, punti):
        t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (1 + sfuma(n, 16) * forza + sfuma(n, 4) * forza
                                                               + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
        t[rng.random((n, n)) < punti] *= 0.72
        return t

    immagini = {}
    for nome, (tipo, *arg) in spec.items():
        t = (conci if tipo == "conci" else rumore)(nome, *arg)
        h, w = t.shape[:2]
        if nome in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[nome])
        img = bpy.data.images.new(nome, w, h)
        img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
        img.filepath_raw = os.path.join(kit.HERE, "textures", prefisso + nome[4:] + ".png")
        img.file_format = "PNG"
        img.save()
        immagini[nome] = img
    return immagini


def _cop_texture():
    """Conci di carparo, scarpa annerita, pietra chiara del portale, roccia ed erba del fossato di Copertino."""
    return _pietre_texture("copertino_", 1540, {
        "cop_carparo": ("conci", 256, 10, 4, 0.06, 0.82, 0.07), "cop_scarpa": ("conci", 256, 10, 4, 0.08, 0.76, 0.14),
        "cop_portale": ("conci", 256, 8, 3, 0.03, 0.90, 0.04), "cop_roccia": ("rumore", 256, 0.30, 0.06),
        "cop_erba": ("rumore", 256, 0.10, 0.10)})


def _dentro(poly, p):
    x, y = p
    c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


def _incrocio(p, q, r, s):
    """punto in cui la retta p-q incontra la retta r-s."""
    d1, d2 = (q[0] - p[0], q[1] - p[1]), (s[0] - r[0], s[1] - r[1])
    t = ((r[0] - p[0]) * d2[1] - (r[1] - p[1]) * d2[0]) / (d1[0] * d2[1] - d1[1] * d2[0])
    return (p[0] + d1[0] * t, p[1] + d1[1] * t)


def _cassa(mat, a0, b0, a1, b1, c0, d0, c1, d1, z0, z1):
    """solido chiuso tra il lato esterno (a-b, sotto 0 e sopra 1) e quello interno (c-d): un tratto di muro, anche a scarpa."""
    v = [(*a0, z0), (*b0, z0), (*d0, z0), (*c0, z0), (*a1, z1), (*b1, z1), (*d1, z1), (*c1, z1)]
    kit.add(mat, v, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def _anello(mat, poly, off0, off1, z0, z1, dentro=-1.4, salta=(), buchi=None):
    """giro di mura lungo il poligono: fuori va da off0 (a z0) a off1 (a z1), dentro resta a filo; salta = lati senza muro;
    buchi = {lato: [(t0, t1)]} tratti tolti (frazioni del lato)."""
    eb, et, inn = poly_offset(poly, off0), poly_offset(poly, off1), poly_offset(poly, dentro)
    n = len(poly)
    mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for i in range(n):
        if i in salta:
            continue
        j = (i + 1) % n
        tratti, t = [], 0.0
        for t0, t1 in sorted((buchi or {}).get(i, [])):
            if t0 > t + 1e-3:
                tratti.append((t, t0))
            t = max(t, t1)
        if t < 1 - 1e-3:
            tratti.append((t, 1.0))
        for t0, t1 in tratti:
            _cassa(mat, mix(eb[i], eb[j], t0), mix(eb[i], eb[j], t1), mix(et[i], et[j], t0), mix(et[i], et[j], t1),
                   mix(inn[i], inn[j], t0), mix(inn[i], inn[j], t1), mix(inn[i], inn[j], t0), mix(inn[i], inn[j], t1), z0, z1)


def _tappo(mat, esterno, buchi, z0, z1):
    """lastra chiusa (sopra, sotto e fianchi) sul poligono, con i buchi: terrazze, tetti, fondo del fossato."""
    import bmesh
    bm = bmesh.new()
    anelli = [esterno] + list(buchi)
    for anello in anelli:
        vs = [bm.verts.new((x, y, 0)) for x, y in anello]
        for i in range(len(vs)):
            bm.edges.new((vs[i], vs[(i + 1) % len(vs)]))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
    bm.verts.index_update()
    pts = [(v.co.x, v.co.y) for v in bm.verts]
    tri = []
    for f in bm.faces:
        g = (sum(v.co.x for v in f.verts) / 3, sum(v.co.y for v in f.verts) / 3)
        if _dentro(esterno, g) and not any(_dentro(b, g) for b in buchi):
            tri.append([v.index for v in f.verts])
    bm.free()
    n = len(pts)
    facce = [t for t in tri] + [[i + n for i in t[::-1]] for t in tri]
    o = 0
    for anello in anelli:
        m = len(anello)
        facce += [[o + i, o + (i + 1) % m, n + o + (i + 1) % m, n + o + i] for i in range(m)]
        o += m
    kit.add(mat, [(x, y, z1) for x, y in pts] + [(x, y, z0) for x, y in pts], facce)


def _lato(poly, i, interno=False):
    """mette il riferimento sul lato i del poligono, con il davanti (d > 0) fuori dal poligono (o dentro, se interno)."""
    a, b = poly[i], poly[(i + 1) % len(poly)]
    h = kit.set_frame(a, b)
    cx, cy, _, _, nx, ny = kit.frame
    if _dentro(poly, (cx + nx * 0.3, cy + ny * 0.3)) != interno:
        h = kit.set_frame(b, a)
    return h


def _x_lato(p):
    """ascissa del punto p (pianta) nel riferimento corrente."""
    cx, cy, ux, uy, _, _ = kit.frame
    return (p[0] - cx) * ux + (p[1] - cy) * uy


def _arco_muro(mat, xc, zs, r, x0, x1, zt, d0, d1, n=10):
    """muro tra x0 e x1, da zs a zt, con un arco a tutto sesto (raggio r, imposta a zs) aperto in mezzo."""
    if x0 < xc - r - 1e-3:
        box(mat, x0, xc - r, zs, zt, d0, d1)
    if x1 > xc + r + 1e-3:
        box(mat, xc + r, x1, zs, zt, d0, d1)
    pts = arc_pts(xc, zs, r, r, 0, math.pi, n)
    for i in range(n):
        (xa, za), (xb, zb) = pts[i], pts[i + 1]
        prism(mat, [(xa, za), (xb, zb), (xb, zt), (xa, zt)], d0, d1)


def _parete(mat, h, z1, aperture, sp=0.5, z0=0.0):
    """muro del lato corrente (da -h a h) spesso sp dietro il filo; aperture = [(x0, x1, colmo, ad_arco)] da terra."""
    x = -h
    for a, b, zt, arco in sorted(aperture):
        box(mat, x, a, z0, z1, -sp, 0)
        if arco:
            r = (b - a) / 2
            _arco_muro(mat, (a + b) / 2, zt - r, r, a, b, z1, -sp, 0)
        else:
            box(mat, a, b, zt, z1, -sp, 0)
        x = b
    box(mat, x, h, z0, z1, -sp, 0)


def _finestra(x, z0, z1, hw, d=0.0, cornice="cop_portale", buio="cop_buio"):
    """finestra rettangolare con cornice di pietra chiara e vano scuro."""
    box(buio, x - hw, x + hw, z0, z1, d - 0.05, d + 0.04)
    box(cornice, x - hw - 0.2, x - hw, z0, z1 + 0.18, d - 0.02, d + 0.14)
    box(cornice, x + hw, x + hw + 0.2, z0, z1 + 0.18, d - 0.02, d + 0.14)
    box(cornice, x - hw - 0.3, x + hw + 0.3, z0 - 0.16, z0, d - 0.02, d + 0.2)
    box(cornice, x - hw - 0.3, x + hw + 0.3, z1 + 0.18, z1 + 0.36, d - 0.02, d + 0.2)


def _portone(x, hw, zt, d=0.0, arco=True, cornice="cop_portale", legno="legno"):
    """portone di legno chiuso, con stipiti e arco (o architrave) di pietra chiara."""
    zs = zt - hw if arco else zt
    box(legno, x - hw, x + hw, 0.02, zs, d - 0.05, d + 0.05)
    box(cornice, x - hw - 0.28, x - hw, 0.02, zs, d - 0.02, d + 0.16)
    box(cornice, x + hw, x + hw + 0.28, 0.02, zs, d - 0.02, d + 0.16)
    if arco:
        half_disc(legno, x, zs, hw, d - 0.05, d + 0.05, seg=10)
        arch_band(cornice, x, zs, hw + 0.28, hw + 0.28, 0.28, d - 0.02, d + 0.16, 10)
    else:
        box(cornice, x - hw - 0.4, x + hw + 0.4, zs, zs + 0.3, d - 0.02, d + 0.2)


_COLL = {"on": False, "v": [], "f": [], "add": None}


def _collisioni_inizio():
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


def _collisioni_fine(nome):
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


def copertino_castello():
    sol = _collisioni_inizio()
    C, S, R, K, PM, OM, BU = "cop_carparo", "cop_scarpa", "cop_roccia", "cop_cordone", "cop_portale", "cop_ombra", "cop_buio"
    h_f = kit.set_frame(COP_A, COP_B)
    F = list(kit.frame)
    pf = lambda x, d: (F[0] + F[2] * x + F[4] * d, F[1] + F[3] * x + F[5] * d)
    XP, D0 = COP_XP, 1.2
    # la soglia del portale diventa un lato a sé, lasciato aperto nelle mura
    P22 = COP_POLY[:8] + [pf(XP - 1.75, 0), pf(XP + 1.75, 0)] + COP_POLY[9:]
    PORTA = {8}
    Z_FONDO, Z_TERR, Z_PAR, Z_ALA = -5.0, 8.8, 10.0, 12.0

    # 1. Fossato: fondo erboso, controscarpa, bordo lastricato a filo della piazza, muretto, rampa per risalire
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    FO = COP_FOSSATO
    _tappo("cop_erba", poly_offset(FO, 0.3), [], Z_FONDO - 0.4, Z_FONDO)
    _anello(S, FO, 0.0, 0.0, Z_FONDO - 0.2, 0.0, dentro=0.5)
    _tappo("basolato", poly_offset(FO, 3.6), [poly_offset(FO, -0.06)], -0.25, 0.09)
    testa = pf(XP, 14.7)                                   # dove il ponte tocca il bordo
    i_r = max(range(len(FO)), key=lambda i: math.dist(FO[i], FO[(i + 1) % len(FO)]) if 30 < i < 34 else 0)   # lato dritto a sud
    h_r = _lato(FO, i_r, interno=True)
    FR = list(kit.frame)
    cima = (FR[0] + FR[2] * -20.0, FR[1] + FR[3] * -20.0)   # pianerottolo in cima alla rampa
    prism(S, [(-22.0, Z_FONDO - 0.2), (6.0, Z_FONDO - 0.2), (6.0, Z_FONDO), (-18.0, 0.09), (-22.0, 0.09)], 0.0, 3.2)
    box(K, -22.0, 6.0, Z_FONDO - 0.2, Z_FONDO + 0.25, 3.2, 3.5)
    prism(K, [(-22.0, Z_FONDO), (6.0, Z_FONDO), (6.0, Z_FONDO + 0.35), (-18.0, 0.44), (-22.0, 0.44)], 3.2, 3.5)
    varchi = {}
    for i in range(len(FO)):
        a, b = FO[i], FO[(i + 1) % len(FO)]
        ln = math.dist(a, b)
        for c, r in ((testa, 2.6), (cima, 2.3)):
            t = ((c[0] - a[0]) * (b[0] - a[0]) + (c[1] - a[1]) * (b[1] - a[1])) / ln / ln
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if math.dist(q, c) < r and -r / ln < t < 1 + r / ln:
                w = math.sqrt(r * r - math.dist(q, c) ** 2) / ln
                varchi.setdefault(i, []).append((max(0.0, t - w), min(1.0, t + w)))
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    _anello(C, FO, 0.0, 0.0, 0.09, 0.95, dentro=0.4, buchi=varchi)
    _anello(K, FO, -0.05, -0.05, 0.95, 1.05, dentro=0.45, buchi=varchi)

    # 2. Mura a stella: roccia, scarpa, primo cordone, muro a scarpa leggera, secondo cordone, muro dritto col parapetto
    _anello(R, P22, 2.3, 2.0, Z_FONDO - 0.2, -3.6)
    _anello(S, P22, 2.0, 0.9, -3.6, 0.8, salta=PORTA)
    _anello(K, P22, 1.15, 1.15, 0.8, 1.15, salta=PORTA)
    _anello(C, P22, 0.9, 0.0, 1.15, 5.2, salta=PORTA)
    _anello(K, P22, 0.25, 0.25, 5.2, 5.55, salta=PORTA)
    _anello(C, P22, 0.0, 0.0, 5.55, Z_PAR)
    _anello(K, P22, 0.08, 0.08, Z_PAR, Z_PAR + 0.12, dentro=-1.48)
    _tappo("basolato", poly_offset(P22, -1.3), [poly_offset(COP_CORTE, 0.2)], Z_TERR - 0.3, Z_TERR)

    sol(False)
    # 3. Feritoie: una fila bassa sopra il primo cordone, una di troniere ad arco sopra il secondo
    for i in range(len(P22)):
        if i in PORTA:
            continue
        h = _lato(P22, i)
        ln = 2 * h
        n_b = int(round(ln / 14.0))
        for k in range(n_b):
            x = -h + ln * (k + 0.5) / n_b
            box(K, x - 0.55, x + 0.55, 2.15, 3.15, 0.0, 0.74)
            box(BU, x - 0.3, x + 0.3, 2.38, 2.92, 0.0, 0.77)
        if i in (7, 9):
            continue                                    # sulla cortina d'ingresso ci sono le finestre del piano nobile
        n_a = max(1, int(round(ln / 11.0)))
        for k in range(n_a):
            x = -h + ln * (k + 0.5) / n_a
            box(BU, x - 0.55, x + 0.55, 6.4, 7.3, -0.1, 0.04)
            half_disc(BU, x, 7.3, 0.55, -0.1, 0.04, seg=8)
            box(K, x - 0.8, x + 0.8, 6.24, 6.4, 0.0, 0.14)

    sol(True)
    # 4. Corpo interno attorno al cortile (ala d'ingresso profonda 16 m e ali del cortile), terrazzo e maschio
    CO = poly_offset(COP_CORTE, 7.0)
    bo = _incrocio(pf(0, -15.5), pf(10, -15.5), CO[1], CO[2])
    M = [pf(-26.3, 0), pf(26.3, 0), pf(26.3, -15.5), bo, CO[2], CO[3], CO[4], CO[5],
         pf(-31.0, -27.3), pf(-31.0, -15.5), pf(-26.3, -15.5)]
    for i in range(1, len(M)):
        h = _lato(M, i)
        box(C, -h, h, Z_TERR - 0.3, Z_ALA, -0.5, 0.0)
        box(K, -h, h, Z_ALA, Z_ALA + 0.1, -0.55, 0.06)
    _tappo("basolato", M, [COP_CORTE], Z_ALA - 0.8, Z_ALA - 0.5)
    _tappo("basolato", poly_offset(COP_CORTE, 0.4), [], -0.3, 0.02)
    kit.frame[:] = F
    # maschio angioino: torre quadrata liscia, più alta di tutto, con la sommità consumata e senza merli
    MX0, MX1, MD0, MD1, MZ = -30.5, -20.0, -27.0, -16.5, 23.5
    box(C, MX0, MX1, Z_TERR - 0.3, MZ, MD0, MD1)
    sol(False)
    box(K, MX0 - 0.1, MX1 + 0.1, 15.9, 16.2, MD0 - 0.1, MD1 + 0.1)
    for k, dz in enumerate((0.55, 0.9, 0.4, 0.8, 0.6)):
        x0 = MX0 + 2.1 * k
        box(C, x0, x0 + 2.1, MZ, MZ + dz, MD1 - 0.5, MD1)
        box(C, x0, x0 + 2.1, MZ, MZ + (1.3 - dz), MD0, MD0 + 0.5)
        box(C, MX0, MX0 + 0.5, MZ, MZ + dz * 0.9, MD0 + 2.1 * k, MD0 + 2.1 * k + 2.1)
        box(C, MX1 - 0.5, MX1, MZ, MZ + (1.25 - dz), MD0 + 2.1 * k, MD0 + 2.1 * k + 2.1)
    xm = (MX0 + MX1) / 2
    for z in (13.6, 19.2):
        box(BU, xm - 0.35, xm + 0.35, z, z + 1.1, MD1 - 0.05, MD1 + 0.04)
        box(K, xm - 0.55, xm + 0.55, z - 0.14, z, MD1, MD1 + 0.12)
    prism("statua", [(xm - 0.55, 18.1), (xm + 0.55, 18.1), (xm + 0.55, 17.4), (xm, 16.8), (xm - 0.55, 17.4)], MD1, MD1 + 0.12)  # stemma
    kit.set_frame(pf(MX1, MD1), pf(MX1, MD0))            # fianchi del maschio
    for z in (13.6, 19.2):
        box(BU, -0.35, 0.35, z, z + 1.1, -0.05, 0.04)
    kit.set_frame(pf(MX0, MD0), pf(MX0, MD1))
    box(BU, -0.35, 0.35, 19.2, 20.3, -0.05, 0.04)
    kit.frame[:] = F

    # 5. Cortina d'ingresso: piano nobile con finestre incorniciate, un balcone su mensole, cornice in cima
    sol(True)
    box(C, -26.3, 26.3, Z_PAR, Z_ALA, -0.5, 0.0)
    sol(False)
    box(K, -26.3, 26.3, Z_ALA, Z_ALA + 0.1, -0.55, 0.06)
    box(K, -26.3, 26.3, Z_ALA - 0.5, Z_ALA - 0.3, 0.0, 0.16)
    box(K, XP + 4.2, 26.3, 6.5, 6.64, 0.0, 0.1)
    for x in (-1.0, 5.0, 11.0, 17.0, 23.0):
        _finestra(x, 7.0, 9.2, 0.7)
    _finestra(-23.9, 7.5, 8.7, 0.5)
    xb = -7.0                                            # balcone
    _finestra(xb, 6.74, 9.2, 0.75)
    box(PM, xb - 1.5, xb + 1.5, 6.54, 6.74, 0.0, 1.0)
    for x in (xb - 1.2, xb, xb + 1.2):
        wedge(PM, x - 0.14, x + 0.14, [(0.0, 6.54), (0.9, 6.54), (0.9, 6.38), (0.0, 5.8)])
    for z in (7.24, 7.74):
        tube("ferro", (xb - 1.45, z, 0.95), (xb + 1.45, z, 0.95), 0.025, seg=4)
        for x in (xb - 1.45, xb + 1.45):
            tube("ferro", (x, z, 0.0), (x, z, 0.95), 0.025, seg=4)
    for k in range(11):
        x = xb - 1.45 + 0.29 * k
        tube("ferro", (x, 6.74, 0.95), (x, 7.74, 0.95), 0.018, seg=4)

    # 6. Portale (1540): arco tra colonne libere su piedistalli, trabeazione a rosette, lunetta con trofei,
    #    grande arco e cornice rettangolare scolpiti, attico con nicchia e campaniletto a vela
    def pb(x0, x1, z0, z1, d0, d1, mat=PM):
        box(mat, XP + min(x0, x1), XP + max(x0, x1), z0, z1, d0, d1)

    sol(True)
    box(S, XP - 4.2, XP + 4.2, Z_FONDO - 0.2, 0.0, -1.5, 2.4)                 # spalla sotto la soglia
    box("basolato", XP - 2.05, XP + 2.05, -0.3, 0.02, -15.7, 2.4)             # soglia e androne
    for s in (-1, 1):
        pb(s * 1.6, s * 4.2, 0.0, 3.6, -0.3, D0)
        box(C, XP + s * 1.9 - 0.15, XP + s * 1.9 + 0.15, 0.0, 3.6, -15.7, -0.3)   # muri dell'androne
        pb(s * 2.2, s * 3.2, 0.0, 1.5, D0, D0 + 0.95)
    _arco_muro(PM, XP, 3.6, 1.6, XP - 4.2, XP + 4.2, 5.6, -0.3, D0, 10)
    pb(-4.2, 4.2, 5.6, 10.8, -0.3, D0)
    arch_band(C, XP, 3.6, 2.05, 2.05, 0.3, -15.7, -0.3, 8)                    # volta a botte dell'androne
    sol(False)
    for s in (-1, 1):
        pb(s * 1.62, s * 1.72, 0.05, 3.5, -3.4, -0.35, "legno")                    # battenti aperti
        pb(s * 2.1, s * 3.3, 1.5, 1.62, D0, D0 + 1.02)
        pb(s * 2.32, s * 3.08, 0.3, 1.2, D0 + 0.95, D0 + 0.98, OM)
        column(XP + s * 2.7, D0 + 0.5, 1.62, 4.25, 0.3, 0.25, mat=PM)
        pb(s * 2.25, s * 3.15, 1.62, 5.87, D0, D0 + 0.1)
        pb(s * 2.42, s * 2.98, 1.95, 5.55, D0 + 0.1, D0 + 0.13, OM)
        pb(s * 1.55, s * 2.0, 3.42, 3.64, D0, D0 + 0.2)
        disc("statua", XP + s * 1.72, 5.22, 0.28, D0, D0 + 0.08, seg=8)
        pb(s * 2.15, s * 3.25, 5.87, 6.9, D0, D0 + 1.0)
        pb(s * 2.05, s * 3.35, 6.9, 7.0, D0, D0 + 1.08)
        kit.statue(XP + s * 2.7, 7.0, D0 + 0.55, 1.15)
        pb(s * 3.45, s * 4.2, 0.0, 10.1, D0, D0 + 0.22)
        for k in range(10):
            z = 1.3 + 0.93 * k
            if k % 2:
                disc("statua", XP + s * 3.82, z, 0.2, D0 + 0.22, D0 + 0.27, seg=8)
            else:
                prism("statua", [(XP + s * 3.82 - 0.2, z), (XP + s * 3.82, z - 0.3), (XP + s * 3.82 + 0.2, z), (XP + s * 3.82, z + 0.3)],
                      D0 + 0.22, D0 + 0.27)
        disc("statua", XP + s * 3.0, 9.45, 0.42, D0, D0 + 0.1, seg=10)
        disc(OM, XP + s * 3.0, 9.45, 0.26, D0 + 0.1, D0 + 0.13, seg=10)
        pb(s * 2.4, s * 3.4, 10.8, 11.5, -0.3, D0 + 0.1)
        pb(s * 0.45, s * 0.8, 12.5, 13.6, D0 - 0.3, D0 + 0.1)
        disc("statua", XP + s * 1.1, 7.6, 0.32, D0 + 0.06, D0 + 0.14, seg=8)      # scudi dei trofei
        tube("statua", (XP + s * 0.2, 7.15, D0 + 0.12), (XP - s * 1.5, 8.75, D0 + 0.12), 0.045, seg=5)   # lance incrociate
    arch_band(PM, XP, 3.6, 1.95, 1.95, 0.35, D0, D0 + 0.14, 12)
    prism(PM, [(XP - 0.2, 5.0), (XP + 0.2, 5.0), (XP + 0.28, 5.7), (XP - 0.28, 5.7)], D0, D0 + 0.26)
    pb(-3.4, 3.4, 5.87, 6.17, D0, D0 + 0.2)
    pb(-3.3, 3.3, 6.17, 6.67, D0, D0 + 0.12)
    for k in range(-4, 5):
        disc("statua", XP + k * 0.7, 6.42, 0.17, D0 + 0.12, D0 + 0.18, seg=8)
    pb(-3.6, 3.6, 6.67, 6.9, D0, D0 + 0.45)
    half_disc(OM, XP, 6.9, 2.4, D0, D0 + 0.06, seg=14)
    disc("statua", XP, 7.95, 0.5, D0 + 0.06, D0 + 0.16, seg=10)
    ball("statua", XP, 8.75, D0 + 0.16, 0.22, seg=8)
    arch_band(PM, XP, 6.9, 3.15, 3.15, 0.75, D0, D0 + 0.28, 16)
    arch_band("statua", XP, 6.9, 2.44, 2.44, 0.12, D0 + 0.06, D0 + 0.34, 16)
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        disc("statua", XP + 2.78 * math.cos(a), 6.9 + 2.78 * math.sin(a), 0.2, D0 + 0.28, D0 + 0.34, seg=8)
    pb(-4.2, 4.2, 10.1, 10.5, D0, D0 + 0.22)
    prism("statua", [(XP - 0.36, 10.62), (XP + 0.36, 10.62), (XP + 0.36, 10.2), (XP, 9.84), (XP - 0.36, 10.2)], D0 + 0.28, D0 + 0.42)
    pb(-4.4, 4.4, 10.5, 10.8, -0.3, D0 + 0.5)
    pb(-2.4, 2.4, 10.8, 12.3, -0.3, D0 + 0.1)
    pb(-0.55, 0.55, 11.0, 11.7, D0 + 0.1, D0 + 0.13, BU)
    half_disc(BU, XP, 11.7, 0.55, D0 + 0.1, D0 + 0.13, seg=8)
    half_disc("statua", XP, 11.7, 0.4, D0 + 0.13, D0 + 0.17, seg=8)           # conchiglia
    pb(-2.6, 2.6, 12.3, 12.5, -0.35, D0 + 0.3)
    _arco_muro(PM, XP, 13.6, 0.45, XP - 0.8, XP + 0.8, 14.2, D0 - 0.3, D0 + 0.1, 6)
    prism(PM, [(XP - 0.98, 14.2), (XP + 0.98, 14.2), (XP, 14.8)], D0 - 0.34, D0 + 0.14)
    lathe("bronzo", XP, D0 - 0.1, 12.95, [(0.0, 0.26), (0.12, 0.22), (0.38, 0.14), (0.5, 0.05)], seg=8)

    sol(True)
    # 7. Ponte in muratura a due arcate, con parapetti bassi di pietra grezza
    kit.frame[:] = [F[0] + F[2] * XP, F[1] + F[3] * XP, F[4], F[5], F[2], F[3]]      # x = distanza dalla cortina
    box("basolato", 2.4, 16.0, -0.45, 0.045, -2.2, 2.2)
    for s in (-1, 1):
        box(S, 2.4, 14.3, 0.045, 0.8, min(s * 1.85, s * 2.2), max(s * 1.85, s * 2.2))
        box(K, 2.4, 14.3, 0.8, 0.9, min(s * 1.8, s * 2.25), max(s * 1.8, s * 2.25))
    _arco_muro(S, 5.2, -3.6, 2.8, 2.4, 8.0, -0.45, -2.2, 2.2, 10)
    box(S, 8.0, 9.4, Z_FONDO - 0.2, -0.45, -2.2, 2.2)
    box(R, 7.7, 9.7, Z_FONDO - 0.2, -3.9, -2.5, 2.5)
    _arco_muro(S, 12.05, -3.4, 2.65, 9.4, 14.75, -0.45, -2.2, 2.2, 10)
    box(S, 14.4, 16.0, Z_FONDO - 0.2, -0.45, -2.2, 2.2)

    # 8. Cortile: i sei lati dalla pianta e dalle foto
    Z_C = Z_ALA
    h = _lato(COP_CORTE, 0, interno=True)               # lato dell'ala d'ingresso (B a sinistra, A a destra)
    xc = _x_lato(pf(XP, -16.0))
    _parete(C, h, Z_C, [(xc - 1.75, xc + 1.75, 5.35, True)])
    sol(False)
    for s in (-1, 1):                                    # portale angioino in cornice rettangolare
        box(PM, xc + s * 2.3 - 0.2, xc + s * 2.3 + 0.2, 0.02, 6.0, 0.0, 0.14)
    box(PM, xc - 2.5, xc + 2.5, 6.0, 6.3, 0.0, 0.2)
    arch_band(PM, xc, 3.6, 2.1, 2.1, 0.35, 0.0, 0.16, 12)
    xs = 0.5                                             # cappella di San Marco: portale a lesene e timpano curvo, rosone
    _portone(xs, 0.95, 3.3, arco=False)
    for s in (-1, 1):
        box(PM, xs + s * 1.6 - 0.22, xs + s * 1.6 + 0.22, 0.02, 3.9, 0.0, 0.2)
    box(PM, xs - 2.0, xs + 2.0, 3.9, 4.35, 0.0, 0.3)
    arch_band(PM, xs, 3.75, 2.0, 1.35, 0.25, 0.0, 0.3, 10, math.radians(25), math.radians(155))
    prism(OM, arc_pts(xs, 3.75, 1.75, 1.1, math.radians(25), math.radians(155), 10), 0.0, 0.1)
    xr = xs - 3.6
    disc(PM, xr, 7.3, 1.0, 0.0, 0.16, seg=14)
    disc(BU, xr, 7.3, 0.72, 0.16, 0.19, seg=14)
    for k in range(4):
        a = math.pi * k / 4
        tube(PM, (xr - 0.72 * math.cos(a), 7.3 - 0.72 * math.sin(a), 0.2), (xr + 0.72 * math.cos(a), 7.3 + 0.72 * math.sin(a), 0.2), 0.04, seg=4)
    for s in (-1, 1):                                    # campaniletto a vela sul tetto
        box(PM, xs + s * 0.6 - 0.18, xs + s * 0.6 + 0.18, Z_C, Z_C + 1.1, -0.45, -0.05)
    _arco_muro(PM, xs, Z_C + 1.1, 0.42, xs - 0.78, xs + 0.78, Z_C + 1.7, -0.45, -0.05, 6)
    prism(PM, [(xs - 0.95, Z_C + 1.7), (xs + 0.95, Z_C + 1.7), (xs, Z_C + 2.25)], -0.48, -0.02)
    _portone(-9.5, 1.5, 4.0)                             # portone della scuderia
    for x in (-13.0, -6.2, 5.2, 8.6):
        _finestra(x, 7.0, 8.8, 0.6)

    sol(True)
    h = _lato(COP_CORTE, 1, interno=True)               # ala nord-ovest: archetti pensili sotto la cornice
    _parete(C, h, Z_C, [])
    sol(False)
    box(K, -h, h, 10.0, 10.25, 0.0, 0.34)
    n_ar = int(2 * h / 0.9)
    for k in range(n_ar + 1):
        x = -h + 2 * h * k / n_ar
        box(K, x - 0.11, x + 0.11, 9.45, 10.0, 0.0, 0.26)
        if k < n_ar:
            box(BU, x + 0.11, x + 2 * h / n_ar - 0.11, 9.62, 10.0, 0.0, 0.03)
    for x in (-8.6, -4.3, 0.0, 4.3, 8.6):
        _finestra(x, 6.2, 8.2, 0.65)
    _portone(-6.4, 0.9, 3.0)
    _portone(5.6, 0.9, 3.0)
    for x in (-1.6, 1.4):
        _finestra(x, 2.0, 3.2, 0.5)

    sol(True)
    h = _lato(COP_CORTE, 2, interno=True)               # lato della scala scoperta (D a sinistra, C a destra) e loggia
    ZL, XL = 5.4, 1.6
    _parete(C, h, ZL, [])
    box(C, -h, XL, ZL, Z_C, -0.5, 0.0)
    _arco_muro(C, XL + 1.55, ZL + 2.0, 1.2, XL, XL + 3.1, Z_C, -0.5, 0.0, 8)       # due archi della loggia
    _arco_muro(C, XL + 4.65, ZL + 2.0, 1.2, XL + 3.1, h, Z_C, -0.5, 0.0, 8)
    box(BU, XL, h, ZL, Z_C - 0.6, -2.6, -2.5)
    box(OM, XL, h, ZL - 0.1, ZL, -2.6, -0.5)
    sol(False)
    for x in (XL + 0.35, XL + 3.1, h - 0.1):
        column(x, -0.25, ZL, 2.0, 0.2, 0.17, mat=PM, seg=8)
    sol(True)
    n_g = 28                                             # scala: sale da D verso C sopra un grande arco
    x0s, lg = -h + 0.6, (XL - (-h + 0.6)) / n_g
    for k in range(n_g):
        z = ZL * (k + 1) / n_g
        box(PM, x0s + lg * k, x0s + lg * (k + 1) + 0.03, max(0.0, z - 0.45), z, 0.0, 2.1)
    prism(C, [(x0s + 1.2, 0.0), (XL, 0.0), (XL, ZL - 0.35), (x0s + 1.2, ZL * 1.2 / (XL - x0s) - 0.3)], 0.0, 2.1)
    box(C, XL, h, 0.0, ZL - 0.25, 0.0, 2.1)
    box(PM, XL, h, ZL - 0.25, ZL, 0.0, 2.1)
    sol(False)
    xa = (x0s + XL) / 2 + 2.2
    box(BU, xa - 1.9, xa + 1.9, 0.02, 1.4, 2.1, 2.13)
    half_disc(BU, xa, 1.4, 1.9, 2.1, 2.13, seg=10)
    arch_band(PM, xa, 1.4, 2.15, 2.15, 0.25, 2.1, 2.2, 10)
    half_disc(BU, XL + 3.2, 2.2, 1.5, 2.1, 2.13, seg=10)
    box(BU, XL + 1.7, XL + 4.7, 0.02, 2.2, 2.1, 2.13)
    arch_band(PM, XL + 3.2, 2.2, 1.75, 1.75, 0.25, 2.1, 2.2, 10)
    tube(PM, (x0s, 0.95, 2.0), (XL, ZL + 0.95, 2.0), 0.09, seg=6)                   # parapetto della scala
    tube(PM, (XL, ZL + 0.95, 2.0), (h, ZL + 0.95, 2.0), 0.09, seg=6)
    for k in range(0, n_g + 1, 4):
        x = x0s + lg * k
        tube(PM, (x, ZL * k / n_g, 2.0), (x, ZL * k / n_g + 0.95, 2.0), 0.07, seg=5)
    for x in (XL + 2.2, XL + 4.4):
        tube(PM, (x, ZL, 2.0), (x, ZL + 0.95, 2.0), 0.07, seg=5)

    sol(True)
    h = _lato(COP_CORTE, 3, interno=True)               # lato corto a sud
    _parete(C, h, Z_C, [])
    sol(False)
    _portone(0.8, 0.8, 2.9)
    for x in (-1.9, 1.9):
        _finestra(x, 6.6, 8.4, 0.6)

    sol(True)
    h = _lato(COP_CORTE, 4, interno=True)               # portico Pinelli-Pignatelli: tre archi su pilastri con semicolonne
    pil, luce = 0.8, (2 * h - 4 * 0.8) / 3
    r_p = luce / 2
    archi = [(-h + pil + k * (luce + pil), -h + pil + k * (luce + pil) + luce, 2.7 + r_p, True) for k in range(3)]
    _parete(C, h, Z_C, archi)
    sol(False)
    for k in range(4):
        x = -h + pil / 2 + k * (luce + pil)
        column(x, 0.22, 0.02, 5.0, 0.27, 0.23, mat=PM, seg=8)
    for a, b, _, _ in archi:
        arch_band(PM, (a + b) / 2, 2.7, r_p + 0.25, r_p + 0.25, 0.25, 0.0, 0.1, 12)
    box(PM, -h, h, 5.05, 5.5, 0.0, 0.22)
    box(PM, -h, h, 5.5, 5.68, 0.0, 0.38)
    prism("statua", [(-0.45, 5.6), (0.45, 5.6), (0.45, 5.0), (0.0, 4.55), (-0.45, 5.0)], 0.22, 0.34)       # stemma
    for k in range(6):
        _finestra(-h + 2 * h * (k + 0.5) / 6, 6.7, 8.6, 0.6)
    sol(True)
    box(OM, -h, h, 0.0, 5.0, -4.1, -3.7)                 # fondo, fianchi e solaio del portico
    box(OM, -h - 0.3, -h, 0.0, 5.0, -3.7, -0.5)
    box(OM, h, h + 0.3, 0.0, 5.0, -3.7, -0.5)
    box(OM, -h, h, 4.85, 5.0, -3.7, -0.5)
    box("basolato", -h, h, -0.3, 0.02, -3.7, 0.0)
    sol(False)
    for x in (-4.6, 0.0, 4.6):
        box("legno", x - 0.7, x + 0.7, 0.02, 2.5, -3.72, -3.66)
        box(PM, x - 0.95, x + 0.95, 2.5, 2.75, -3.72, -3.6)
    sol(True)
    kit.lathe(PM, -h + 2.6, 4.2, 0.02, [(0.0, 0.95), (0.12, 0.95), (0.16, 0.82), (0.8, 0.8), (0.86, 0.92), (0.95, 0.92)], seg=8)   # pozzo
    sol(False)
    cyl(BU, -h + 2.6, 4.2, 0.9, 0.99, 0.62, seg=8)
    for s in (-1, 1):
        column(-h + 2.6 + s * 0.78, 4.2, 0.95, 2.1, 0.11, 0.09, mat=PM, seg=6)
    box(PM, -h + 2.6 - 1.0, -h + 2.6 + 1.0, 3.05, 3.25, 4.05, 4.35)

    sol(True)
    h = _lato(COP_CORTE, 5, interno=True)               # lato corto del maschio: un grande arco cieco
    _parete(C, h, Z_C, [(-3.1, 3.1, 6.3, True)])
    arch_band(C, 0.0, 3.2, 3.4, 3.4, 0.3, -2.4, -0.5, 10)
    for s in (-1, 1):
        box(C, min(s * 3.1, s * 3.4), max(s * 3.1, s * 3.4), 0.0, 3.2, -2.4, -0.5)
    box(OM, -3.4, 3.4, 0.0, 6.6, -2.7, -2.4)
    box("basolato", -3.4, 3.4, -0.3, 0.02, -2.4, 0.0)
    sol(False)
    _portone(0.0, 0.8, 2.6, d=-2.4)

    # disegno circolare del lastricato
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    gx, gy = -6.5, 12.5
    cyl("cop_cordone", gx, gy, 0.0, 0.03, 4.6, seg=20)
    cyl("basolato", gx, gy, 0.0, 0.04, 4.1, seg=20)
    cyl("cop_cordone", gx, gy, 0.0, 0.05, 1.5, seg=14)

    ob = kit.build("copertino_castello")
    _collisioni_fine("copertino_castello_collisioni")
    for nome, img in _cop_texture().items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- 2. Castello de' Monti, Corigliano d'Otranto ------------------------------------
# Pianta da OpenStreetMap (relazione 7737183), metri dal punto del luogo: x = est, y = nord (heading 0).
COR_TORRI = [(-32.95, 11.41), (14.2, 33.39), (31.84, -15.75), (-10.35, -34.5)]     # NO, NE, SE, SO (raggio 7 m)
COR_CORTINE = [((-26.4, 13.8), (8.5, 30.1)), ((15.1, 25.9), (27.8, -10.0)),        # facciata, est, retro, ovest
               ((24.9, -16.7), (-4.7, -30.3)), ((-13.2, -28.0), (-29.0, 5.2))]
COR_CORTE = [(-8.7, 6.2), (-3.0, -5.9), (14.9, 1.9), (9.4, 14.1)]
COR_INGRESSO = (-8.5, 22.2)
COR_CANCELLO = (18.9, -46.1)                    # cancello sul muro a sud: da lì parte l'accesso posteriore
# bordo del fossato: muri di sostegno e fronti delle case attorno (OSM way 540855240/41/42 e isolati vicini);
# l'ultimo lato è l'imbocco della rampa a trapezio che dalla piazza porta al ponte. È anche lo "scavo" in world.json
COR_FOSSATO = [
    (-22.4, 30.9), (-26.5, 28.4), (-29.7, 29.1), (-35.7, 28.6), (-40.8, 27.0), (-45.0, 24.2), (-48.0, 20.4), (-49.6, 16.5),
    (-50.5, 12.5), (-50.2, 7.4), (-48.7, 3.0), (-47.0, 0.4), (-45.1, -1.6), (-42.0, -3.9), (-36.0, -10.5), (-32.6, -17.7),
    (-28.7, -28.6), (-29.0, -33.8), (-28.3, -39.0), (-26.7, -43.4), (-23.1, -48.2), (-18.9, -51.3), (-6.5, -55.3),
    (3.8, -47.8), (8.9, -54.8), (15.2, -50.5), (15.5, -48.8), (16.5, -47.6), (18.9, -46.1), (21.0, -44.8), (22.8, -44.2),
    (23.8, -44.5), (50.0, -25.1), (50.2, -18.5), (49.9, -13.2), (48.7, -9.2), (50.3, -0.4), (44.5, 16.3), (42.8, 18.6),
    (40.0, 30.9), (33.5, 35.2), (32.1, 41.6), (26.3, 49.2), (22.0, 50.8), (19.7, 51.1), (16.3, 51.2), (11.6, 50.6),
    (6.8, 48.7), (2.3, 46.4), (-0.2, 43.1), (-1.7, 40.0), (-6.1, 38.5),
]

kit.COLORS.update({
    "cor_pietra": (0.83, 0.75, 0.59), "cor_scarpa": (0.66, 0.59, 0.46), "cor_roccia": (0.57, 0.52, 0.43),
    "cor_chiara": (0.92, 0.87, 0.75), "cor_ombra": (0.70, 0.62, 0.48), "cor_buio": (0.15, 0.12, 0.09),
    "cor_cotto": (0.66, 0.38, 0.24), "cor_legno": (0.11, 0.08, 0.055), "cor_verde": (0.25, 0.38, 0.20),
    "cor_terra": (0.50, 0.46, 0.33),
})
kit.TILE.update({"cor_pietra": 3.2, "cor_scarpa": 3.2, "cor_roccia": 5.0, "cor_chiara": 2.4, "cor_terra": 6.0})


def _acuto_pts(xc, zs, a, alt, n=6):
    """profilo di un arco a sesto acuto: luce 2a, imposta a zs, freccia alt (> a)."""
    rr = (alt * alt + a * a) / (2 * a)
    t1 = math.atan2(alt, rr - a)
    destra = [(xc - (rr - a) + rr * math.cos(t1 * i / n), zs + rr * math.sin(t1 * i / n)) for i in range(n + 1)]
    return destra + [(2 * xc - x, z) for x, z in destra[-2::-1]]


def _vano_muro(mat, pts, x0, x1, zt, d0, d1):
    """muro tra x0 e x1 dal piede del profilo fino a zt, aperto sotto il profilo (un arco di forma qualsiasi)."""
    xs = [p[0] for p in pts]
    zs = pts[0][1]
    if x0 < min(xs) - 1e-3:
        box(mat, x0, min(xs), zs, zt, d0, d1)
    if x1 > max(xs) + 1e-3:
        box(mat, max(xs), x1, zs, zt, d0, d1)
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        prism(mat, [(xa, za), (xb, zb), (xb, zt), (xa, zt)], d0, d1)


COR_ARREDI = []


def _arredo(pid, tris, x, z, d, sx=1.0, sz=None, dy=0.0, parte=None, verso=None):
    """prenota un arredo CC0 sul lato corrente: il suo davanti (-y) guarda fuori dal muro (d > 0); con verso = (a, b)
    è invece il suo asse +x a puntare lungo (x, d) del lato (ante aperte). parte = pezzo del modello da tenere."""
    X, Y, Z = kit.P(x, z, d + dy * sx)
    ux, uy, nx, ny = kit.frame[2:6]
    rot = math.atan2(nx, -ny) if verso is None else math.atan2(uy * verso[0] + ny * verso[1], ux * verso[0] + nx * verso[1])
    COR_ARREDI.append((pid, tris, X, Y, Z, rot, sx, sz or sx, parte))


def _portone_cor(x, hw, h, d=0.0, K="cor_chiara"):
    """portone a due ante (Large Castle Door di Poly Haven, CC0) con la sua mostra di pietra: piedritti, imposte,
    arco ribassato che segue il profilo vero delle ante, chiave."""
    zs, b = h * 2.45 / 2.94, h * 0.49 / 2.94
    box("cor_buio", x - hw, x + hw, 0.02, zs, d, d + 0.02)
    prism("cor_buio", arc_pts(x, zs, hw, b, 0, math.pi, 8), d, d + 0.02)
    for s_ in (-1, 1):
        box(K, x + s_ * (hw + 0.15) - 0.15, x + s_ * (hw + 0.15) + 0.15, 0.0, zs, d, d + 0.2)
        box(K, x + s_ * (hw + 0.15) - 0.2, x + s_ * (hw + 0.15) + 0.2, 0.0, 0.35, d, d + 0.25)
        box(K, x + s_ * (hw + 0.15) - 0.2, x + s_ * (hw + 0.15) + 0.2, zs - 0.14, zs + 0.04, d, d + 0.25)
    arch_band(K, x, zs, hw + 0.3, b + 0.3, 0.3, d, d + 0.2, 10)
    prism(K, [(x - 0.13, h - 0.03), (x + 0.13, h - 0.03), (x + 0.19, h + 0.4), (x - 0.19, h + 0.4)], d, d + 0.27)
    _arredo("large_castle_door", 520, x, 0.02, d, hw, h / 2.94, dy=0.19)


def _porta_cor(x, hw, h, d=0.0, K="cor_chiara"):
    """porta a un'anta (un'anta sola dello stesso portone, tagliata dritta) con stipiti, architrave e cornice."""
    box("cor_buio", x - hw, x + hw, 0.02, h, d, d + 0.02)
    for s_ in (-1, 1):
        box(K, x + s_ * (hw + 0.11) - 0.11, x + s_ * (hw + 0.11) + 0.11, 0.0, h, d, d + 0.16)
    box(K, x - hw - 0.3, x + hw + 0.3, h, h + 0.28, d, d + 0.18)
    box(K, x - hw - 0.38, x + hw + 0.38, h + 0.28, h + 0.38, d, d + 0.27)
    box("basolato", x - hw - 0.3, x + hw + 0.3, 0.0, 0.07, d, d + 0.4)
    _arredo("large_castle_door", 300, x, 0.05, d, 2 * hw / 0.98, (h - 0.03) / 2.0, dy=0.17, parte="anta")


def _lanterna(x, z, d=0.0):
    _arredo("street_lamp_02", 260, x, z - 0.2, d, 0.9, dy=0.405)


def _vaso(x, d, alberello=False):
    """vaso di cotto con una pianta: cespuglio tondo oppure alberello (agrume)."""
    if alberello:
        _arredo("potted_plant_01", 800, x, 0.02, d, 1.7)
    else:
        _arredo("potted_plant_02", 520, x, 0.02, d, 1.5)
    cyl("cor_cotto", x, d, 0.05, 0.5, 0.2, seg=6)       # anima nascosta nel vaso: serve alle collisioni


def _statuetta(x, z, d, h, mat="statua"):
    """figura panneggiata leggera (un centinaio di triangoli) per nicchie e rilievi."""
    k = h / 1.7
    lathe(mat, x, d, z, [(0.0, 0.28), (0.5, 0.22), (1.0, 0.2), (1.25, 0.27), (1.42, 0.12)], k, 6, 0.7)
    ball(mat, x, z + 1.56 * k, d, 0.13 * k, seg=6)


def _finestra_arco(x, z0, z1, hw, d=0.0, cornice="cor_chiara", buio="cor_buio"):
    """finestra ad arco con mostra chiara: z1 è l'imposta dell'arco."""
    box(buio, x - hw, x + hw, z0, z1, d - 0.05, d + 0.04)
    half_disc(buio, x, z1, hw, d - 0.05, d + 0.04, seg=8)
    box(cornice, x - hw - 0.22, x - hw, z0, z1, d - 0.02, d + 0.12)
    box(cornice, x + hw, x + hw + 0.22, z0, z1, d - 0.02, d + 0.12)
    arch_band(cornice, x, z1, hw + 0.22, hw + 0.22, 0.22, d - 0.02, d + 0.12, 8)
    box(cornice, x - hw - 0.3, x + hw + 0.3, z0 - 0.14, z0, d - 0.02, d + 0.18)


def corigliano_castello():
    C, S, R, K, OM, BU = "cor_pietra", "cor_scarpa", "cor_roccia", "cor_chiara", "cor_ombra", "cor_buio"
    sol = _collisioni_inizio()
    GLOB = [0, 0, 1, 0, 0, 1]
    Z_FONDO, Z_TERR = -5.5, 7.0
    Q = [_incrocio(*COR_CORTINE[i - 1], *COR_CORTINE[i]) for i in range(4)]       # NO, NE, SE, SO
    hA = _lato(Q, 0)
    FA = list(kit.frame)
    pa = lambda x, d: (FA[0] + FA[2] * x + FA[4] * d, FA[1] + FA[3] * x + FA[5] * d)
    XE = _x_lato(COR_INGRESSO)
    # la soglia del portale è un lato a sé delle mura, lasciato aperto
    s_no = 1 if _x_lato(Q[0]) < 0 else -1
    Q6 = [Q[0], pa(XE - 1.5 * s_no, 0), pa(XE + 1.5 * s_no, 0), Q[1], Q[2], Q[3]]
    CIME = {0: 12.6, 1: 12.6, 2: 12.6, 3: 8.5, 4: 7.9, 5: 8.5}

    # 1. Fossato asciutto: fondo di terra ed erba, controscarpa di roccia e muratura, bordo a filo piazza, muretto
    kit.frame[:] = GLOB
    FO = COR_FOSSATO
    ult = len(FO) - 1
    _tappo("cor_terra", poly_offset(FO, 0.3), [], Z_FONDO - 0.4, Z_FONDO)
    _anello(R, FO, 0.0, 0.0, Z_FONDO - 0.2, 0.0, dentro=0.5)
    _tappo("basolato", poly_offset(FO, 3.6), [poly_offset(FO, -0.06)], -0.25, 0.09)
    varchi = {}
    for i in range(len(FO)):
        a, b = FO[i], FO[(i + 1) % len(FO)]
        ln = math.dist(a, b)
        c, r = COR_CANCELLO, 3.9
        t = ((c[0] - a[0]) * (b[0] - a[0]) + (c[1] - a[1]) * (b[1] - a[1])) / ln / ln
        q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if math.dist(q, c) < r and -r / ln < t < 1 + r / ln:
            w = math.sqrt(r * r - math.dist(q, c) ** 2) / ln
            varchi.setdefault(i, []).append((max(0.0, t - w), min(1.0, t + w)))
    _anello(S, FO, 0.0, 0.0, 0.09, 0.95, dentro=0.4, buchi=varchi, salta={ult})
    _anello(K, FO, -0.05, -0.05, 0.95, 1.05, dentro=0.45, buchi=varchi, salta={ult})

    # 2. Cortine: scarpa fino al cordone, cordone a toro, muro dritto (facciata più alta, retro più basso e merlato)
    _anello(S, Q6, 1.75, 1.6, Z_FONDO - 0.2, Z_FONDO + 0.5, dentro=-1.0)
    _anello(S, Q6, 1.6, 0.25, Z_FONDO + 0.5, 2.4, dentro=-1.0, salta={1})
    _anello(K, Q6, 0.5, 0.5, 2.4, 2.75, dentro=-1.0, salta={1})
    for i, z in CIME.items():
        _anello(C, Q6, 0.0, 0.0, 3.9 if i == 1 else 2.75, z, dentro=-1.0, salta=set(range(6)) - {i})
    _tappo("basolato", poly_offset(Q, -0.9), [poly_offset(COR_CORTE, 0.2)], Z_TERR - 0.3, Z_TERR)

    # 3. Torrioni: toro alla base, scarpa, cordone, fusto, giro di beccatelli, tamburo con le cannoniere
    def raggio(c, a):
        kit.frame[:] = [c[0], c[1], -math.sin(a), math.cos(a), math.cos(a), math.sin(a)]

    for k, c in enumerate(COR_TORRI):
        davanti = k < 2
        kit.frame[:] = GLOB
        sol(True)
        lathe(S, c[0], c[1], Z_FONDO - 0.2, [(0.0, 8.2), (0.65, 8.2), (0.8, 7.95), (7.9, 6.95)], seg=24)
        lathe(C, c[0], c[1], 2.3, [(0.4, 6.85), (6.3, 6.75), (6.3, 7.2), (7.4 if davanti else 7.3, 7.2)], seg=24)
        sol(False)
        lathe(K, c[0], c[1], 2.3, [(0.0, 6.95), (0.08, 7.22), (0.32, 7.26), (0.44, 6.95)], seg=24)
        if davanti:                                      # calotta bassa arretrata
            lathe(K, c[0], c[1], 9.7, [(0.0, 7.3), (0.16, 7.3), (0.16, 6.6)], seg=24)
            lathe("basolato", c[0], c[1], 9.86, [(0.0, 6.6), (0.5, 5.9), (1.25, 0.8)], seg=24)
        else:                                            # terrazza aperta col parapetto rotto
            for j, hh in enumerate((1.1, 0.5, 1.4, 0.8, 1.2, 0.4, 1.0, 1.5, 0.6, 1.1, 0.9, 1.3, 0.5, 1.2)):
                raggio(c, 2 * math.pi * j / 14)
                box(C, -1.6, 1.6, 9.5, 9.6 + hh, 6.45, 7.2)
        d_cort = (Q[k][0] - c[0], Q[k][1] - c[1])
        fuori = math.atan2(c[1] - sum(p[1] for p in Q) / 4, c[0] - sum(p[0] for p in Q) / 4)
        for j in range(32):                              # beccatelli
            raggio(c, 2 * math.pi * j / 32)
            box(K, -0.2, 0.2, 7.95, 8.6, 6.7, 7.17)
        for j in range(-3, 4):                           # cannoniere del tamburo e troniere basse, verso l'esterno
            raggio(c, fuori + j * 0.62)
            box(BU, -0.6, 0.6, 8.95, 9.5, 7.15, 7.23)
            if j % 2:
                box(BU, -0.45, 0.45, 3.0, 3.35, 6.8, 6.9)
                half_disc(BU, 0.0, 3.35, 0.45, 6.8, 6.9, seg=6)
        # finestra quadrata tra due riquadri a rilievo (un santo e lo stemma dei de' Monti)
        a_r = math.atan2(FA[5], FA[4]) if davanti else (math.atan2(-FA[3], -FA[2]) if k == 3 else math.atan2(FA[3], FA[2]))
        a_r += (-0.5 if k in (1, 3) else 0.5)
        raggio(c, a_r)
        box(BU, -0.4, 0.4, 4.7, 5.6, 6.76, 6.86)
        for x0, x1, z0, z1 in ((-0.62, -0.4, 4.7, 5.6), (0.4, 0.62, 4.7, 5.6), (-0.7, 0.7, 4.52, 4.7), (-0.7, 0.7, 5.6, 5.78)):
            box(K, x0, x1, z0, z1, 6.74, 6.92)
        raggio(c, a_r + 0.3)
        box(K, -0.75, 0.75, 4.2, 6.2, 6.7, 6.84)
        box(OM, -0.6, 0.6, 4.35, 6.05, 6.84, 6.87)
        _statuetta(0.0, 4.4, 6.93, 1.5)
        raggio(c, a_r - 0.3)
        box(K, -0.7, 0.7, 4.3, 6.0, 6.7, 6.84)
        prism("statua", [(-0.45, 5.75), (0.45, 5.75), (0.45, 5.05), (0.0, 4.5), (-0.45, 5.05)], 6.84, 6.94)

    # 4. Corpi sopra la terrazza: blocco di facciata, ala ovest col mastio merlato, ala est
    sol(True)
    kit.frame[:] = FA
    box(C, -hA + 5.0, hA - 5.0, Z_TERR - 0.3, 12.6, -14.0, -0.5)
    box(C, -hA + 6.4, hA - 6.4, 12.6, 14.1, -0.5, 0.0)                 # fascia d'attico della facciata
    hD = _lato(Q, 3)
    FD = list(kit.frame)
    sD = 1 if _x_lato(Q[0]) > 0 else -1                 # t = metri dal torrione di nord-ovest
    xd = lambda t: sD * (hD - t)
    bx = lambda mat, t0, t1, z0, z1, d0, d1: box(mat, min(xd(t0), xd(t1)), max(xd(t0), xd(t1)), z0, z1, d0, d1)
    bx(C, 14.3, 2 * hD - 12.0, Z_TERR - 0.3, 10.5, -18.2, -4.5)
    bx(C, 15.0, 22.0, 10.5, 15.6, -12.5, -5.5)          # mastio quadrato
    bx(K, 14.65, 22.35, 15.6, 16.0, -12.85, -5.15)
    sol(False)
    bx(K, 14.3, 2 * hD - 12.0, 9.9, 10.2, -4.5, -4.2)
    for j in range(4):
        t = 15.0 + j * 1.95
        bx(C, t, t + 1.15, 16.0, 16.9, -5.65, -5.15)
        bx(C, t, t + 1.15, 16.0, 16.9, -12.85, -12.35)
        bx(C, 14.65, 15.15, 16.0, 16.9, -12.85 + j * 1.95 + 0.4, -12.85 + j * 1.95 + 1.55)
        bx(C, 21.85, 22.35, 16.0, 16.9, -12.85 + j * 1.95 + 0.4, -12.85 + j * 1.95 + 1.55)
    for t in (16.8, 20.2):
        box(BU, xd(t) - 0.3, xd(t) + 0.3, 12.4, 13.4, -5.52, -5.45)
    sol(True)
    hB = _lato(Q, 1)
    sB = 1 if _x_lato(Q[1]) > 0 else -1                 # t = metri dal torrione di nord-est
    xb = lambda t: sB * (hB - t)
    box(C, min(xb(14.3), xb(2 * hB - 10.0)), max(xb(14.3), xb(2 * hB - 10.0)), Z_TERR - 0.3, 9.0, -8.3, -3.0)
    sol(False)

    # 5. Cortine laterali e retro: fascia di mensoline, finestre ad arco con mostra chiara, merli sul retro
    for i, (ts, basse) in {1: ((13.0, 20.5, 28.0, 35.5), (17.0, 31.5)), 3: ((12.0, 19.5, 27.0, 34.5), (16.0, 30.5))}.items():
        h = _lato(Q, i)
        sg = 1 if _x_lato(Q[1 if i == 1 else 0]) > 0 else -1
        box(K, -h + 6.5, h - 6.5, 3.4, 3.62, 0.0, 0.2)
        for j in range(int((2 * h - 13) / 0.8)):
            box(K, -h + 6.6 + j * 0.8, -h + 6.9 + j * 0.8, 3.14, 3.4, 0.0, 0.16)
        for t in ts:
            _finestra_arco(sg * (h - t), 5.0, 6.3, 0.55)
        for t in basse:
            box(BU, sg * (h - t) - 0.4, sg * (h - t) + 0.4, 3.75, 4.05, 0.0, 0.05)
            half_disc(BU, sg * (h - t), 4.05, 0.4, 0.0, 0.05, seg=6)
        box(K, -h + 6.5, h - 6.5, 8.5, 8.6, -1.05, 0.06)
    hC = _lato(Q, 2)
    FC = list(kit.frame)
    XG = _x_lato(COR_CANCELLO)
    box(K, -hC + 6.5, hC - 6.5, 3.4, 3.62, 0.0, 0.2)
    for j in range(int((2 * hC - 14) / 2.0) + 1):
        box(C, -hC + 7.0 + j * 2.0, -hC + 8.0 + j * 2.0, 7.9, 8.7, -1.0, 0.0)
    for x in (-10.0, -4.0, 9.0):
        _finestra_arco(XG + x, 4.6, 5.6, 0.45)

    # 6. Accesso posteriore dal cancello a sud: terrapieno a filo strada, porta nella cortina, scala che scende nel fossato
    sol(True)
    d_m = (COR_CANCELLO[0] - FC[0]) * FC[4] + (COR_CANCELLO[1] - FC[1]) * FC[5]      # distanza del muro a sud
    box(S, XG - 3.5, XG + 3.5, Z_FONDO - 0.2, -0.1, 0.2, d_m + 0.6)
    box("basolato", XG - 3.5, XG + 3.5, -0.1, 0.1, 0.2, d_m + 0.6)
    box(C, XG - 2.2, XG + 2.2, 0.09, 4.4, 0.0, 0.8)
    d_s = d_m - 3.2                                      # cima della scala, sul fianco del terrapieno
    box(S, XG + 3.5, XG + 3.9, 0.09, 0.95, 1.4, d_m - 0.4)
    box(S, XG - 3.9, XG - 3.5, 0.09, 0.95, 1.4, d_s - 1.7)
    box(S, XG - 3.9, XG - 3.5, 0.09, 0.95, d_s, d_m - 0.4)
    box(S, XG - 5.3, XG - 3.5, Z_FONDO - 0.2, 0.09, d_s - 1.7, d_s)
    n_g = 30
    for j in range(n_g):
        z = 0.09 + (Z_FONDO - 0.09) * (j + 1) / n_g
        box(S, XG - 5.3, XG - 3.5, Z_FONDO - 0.2, z, d_s - 1.7 - 0.32 * (j + 1), d_s - 1.7 - 0.32 * j)
    sol(False)
    box(K, XG - 5.45, XG - 5.3, Z_FONDO, 0.5, d_s - 1.7, d_s)
    _portone_cor(XG, 1.1, 3.2, d=0.8)
    # cancello sul muro a sud: pilastri con cimasa e palla, muretti ai lati, ante di ferro battuto aperte verso il castello
    sol(True)
    for s in (-1, 1):
        xp = XG + s * 2.2
        box(C, xp - 0.4, xp + 0.4, 0.09, 3.5, d_m - 0.3, d_m + 0.5)
        box(K, xp - 0.47, xp + 0.47, 0.09, 0.5, d_m - 0.37, d_m + 0.57)
        box(K, xp - 0.5, xp + 0.5, 3.5, 3.68, d_m - 0.4, d_m + 0.6)
        box(K, xp - 0.34, xp + 0.34, 3.68, 3.8, d_m - 0.24, d_m + 0.44)
        box(S, min(xp + s * 0.4, XG + s * 5.0), max(xp + s * 0.4, XG + s * 5.0), 0.09, 0.95, d_m - 0.45, d_m + 0.5)
        box(K, min(xp + s * 0.4, XG + s * 5.0), max(xp + s * 0.4, XG + s * 5.0), 0.95, 1.12, d_m - 0.5, d_m + 0.55)
    sol(False)
    for s in (-1, 1):
        ball(K, XG + s * 2.2, 4.08, d_m + 0.1, 0.3, seg=8)
        _arredo("large_iron_gate", 700, XG + s * 1.74, 0.1, d_m - 0.95, 1.25, parte="left_door" if s < 0 else "right_door",
                verso=(0, -1) if s < 0 else (0, 1))

    # 7. Facciata barocca (1667): sotto resta il muro cinquecentesco, sopra finestre, nicchie con statue, busti, attico
    kit.frame[:] = FA
    for s in (-1, 1):
        x0, x1 = (XE + s * 4.3, s * (hA - 6.5)) if s > 0 else (s * (hA - 6.5), XE + s * 4.3)
        box(K, x0, x1, 3.4, 3.62, 0.0, 0.2)
        for j in range(int((x1 - x0) / 0.7)):
            box(K, x0 + 0.15 + j * 0.7, x0 + 0.45 + j * 0.7, 3.14, 3.4, 0.0, 0.16)
        box(K, x0, x1, 6.95, 7.1, 0.0, 0.14)
        box(K, x0, x1, 12.2, 12.6, 0.0, 0.5)                              # cornicione su mensole
        box(K, x0, x1, 14.0, 14.2, -0.55, 0.12)
        for j in range(int((x1 - x0) / 0.9)):
            box(K, x0 + 0.3 + j * 0.9, x0 + 0.55 + j * 0.9, 11.9, 12.2, 0.0, 0.36)
        for j in range(8):                                               # aperture a croce dell'attico
            x = x0 + (x1 - x0) * (j + 0.5) / 8
            box(BU, x - 0.28, x + 0.28, 13.2, 13.4, 0.0, 0.03)
            box(BU, x - 0.1, x + 0.1, 12.95, 13.65, 0.0, 0.03)
        for dx in (6.35, 9.7, 12.9, 16.0):                               # finestre alte, ognuna con un busto sopra
            x = XE + s * dx
            _finestra(x, 7.4, 9.6, 0.6, cornice=K, buio=BU)
            box(K, x - 0.75, x + 0.75, 9.96, 10.1, 0.0, 0.3)
            box(K, x - 0.3, x + 0.3, 10.1, 10.4, 0.0, 0.3)
            lathe("statua", x, 0.18, 10.4, [(0.0, 0.24), (0.3, 0.2), (0.38, 0.1)], seg=6)
            ball("statua", x, 10.92, 0.18, 0.15, seg=6)
        for dx in (4.85, 8.0, 11.3, 14.5, 17.5):                         # statue allegoriche nelle nicchie a conchiglia
            x = XE + s * dx
            box(OM, x - 0.48, x + 0.48, 9.0, 10.5, 0.0, 0.04)
            half_disc(OM, x, 10.5, 0.48, 0.0, 0.04, seg=8)
            arch_band(K, x, 10.5, 0.62, 0.62, 0.14, 0.0, 0.12, 8)
            box(K, x - 0.6, x + 0.6, 8.75, 9.0, 0.0, 0.42)
            wedge(K, x - 0.35, x + 0.35, [(0.0, 8.75), (0.36, 8.75), (0.0, 8.3)])
            _statuetta(x, 9.0, 0.22, 1.5)
        for dx, z0, z1 in ((9.2, 4.2, 5.4), (15.0, 4.2, 5.4)):           # finestrelle ad arco del muro vecchio
            _finestra_arco(XE + s * dx, z0, z1, 0.45, cornice=C)
        box(BU, XE + s * 12.1 - 0.45, XE + s * 12.1 + 0.45, 3.75, 4.0, 0.0, 0.05)
        half_disc(BU, XE + s * 12.1, 4.0, 0.45, 0.0, 0.05, seg=6)
    # corpo centrale: sporge appena ed è più alto, con portale, balcone su mensole figurate e tre statue
    sol(True)
    box(S, XE - 4.3, XE + 4.3, Z_FONDO - 0.2, 0.0, -1.0, 0.9)
    box("basolato", XE - 1.8, XE + 1.8, -0.3, 0.09, -14.5, 0.9)
    for s in (-1, 1):
        box(C, min(XE + s * 1.2, XE + s * 4.3), max(XE + s * 1.2, XE + s * 4.3), 0.0, 2.4, -0.5, 0.35)
        box(C, XE + s * 1.65 - 0.15, XE + s * 1.65 + 0.15, 0.0, 2.6, -14.5, -0.5)
    _arco_muro(C, XE, 2.4, 1.2, XE - 4.3, XE + 4.3, 3.9, -0.5, 0.35, 8)
    box(C, XE - 4.3, XE + 4.3, 3.9, 14.7, -0.5, 0.35)
    arch_band(C, XE, 2.6, 1.8, 1.8, 0.3, -14.5, -0.5, 8)
    sol(False)
    for s in (-1, 1):
        box(K, min(XE + s * 1.2, XE + s * 1.85), max(XE + s * 1.2, XE + s * 1.85), 0.0, 2.4, 0.35, 0.8)
        # battenti aperti contro i muri dell'androne: le due ante del portone da castello (Poly Haven, CC0)
        _arredo("large_castle_door", 450, XE + s * 1.27, 0.1, -1.35, 1.5, 1.2, parte="left" if s < 0 else "right",
                verso=(0, -1) if s < 0 else (0, 1))
        x = XE + s * 2.2
        _finestra(x, 7.1, 8.7, 0.45, d=0.35, cornice=K, buio=BU)
        box(OM, x - 0.5, x + 0.5, 9.75, 11.2, 0.35, 0.39)
        half_disc(OM, x, 11.2, 0.5, 0.35, 0.39, seg=8)
        arch_band(K, x, 11.2, 0.64, 0.64, 0.14, 0.35, 0.47, 8)
        box(K, x - 0.65, x + 0.65, 9.45, 9.75, 0.35, 0.8)
        _statuetta(x, 9.75, 0.58, 1.5)
    _arco_muro(K, XE, 2.4, 1.2, XE - 1.85, XE + 1.85, 5.6, 0.35, 0.8, 8)
    box(K, XE - 2.0, XE + 2.0, 5.6, 5.8, 0.35, 0.9)
    box(OM, XE - 1.3, XE + 1.3, 4.45, 5.15, 0.8, 0.83)                    # lapide (testo non riportato)
    for z in (4.6, 4.8, 5.0):
        box("lettere", XE - 1.1, XE + 1.1, z - 0.03, z + 0.03, 0.83, 0.84)
    box(K, XE - 4.55, XE + 4.55, 6.82, 7.0, 0.35, 1.8)                    # balcone
    for j in range(10):
        x = XE - 4.2 + j * 8.4 / 9
        wedge(K, x - 0.16, x + 0.16, [(0.35, 6.82), (1.7, 6.82), (1.7, 6.62), (0.35, 5.95)])
    box(K, XE - 4.55, XE + 4.55, 7.0, 7.95, 1.62, 1.8)
    box(K, XE - 4.6, XE + 4.6, 7.95, 8.05, 1.56, 1.86)
    for s in (-1, 1):
        box(K, min(XE + s * 4.37, XE + s * 4.55), max(XE + s * 4.37, XE + s * 4.55), 7.0, 7.95, 0.35, 1.62)
        for j in range(4):                                               # fregi del parapetto
            disc("statua", XE + s * (0.9 + j * 1.0), 7.48, 0.3, 1.8, 1.85, seg=8)
    prism("statua", [(XE - 0.36, 7.85), (XE + 0.36, 7.85), (XE + 0.36, 7.4), (XE, 7.05), (XE - 0.36, 7.4)], 1.8, 1.9)   # stemma
    box(OM, XE - 0.9, XE + 0.9, 10.2, 10.9, 0.35, 0.39)                   # cartiglio
    box(K, XE - 1.0, XE + 1.0, 10.9, 11.0, 0.35, 0.5)
    box(OM, XE - 0.55, XE + 0.55, 11.55, 13.2, 0.35, 0.39)                # Francesco Trane, in asse e più in alto
    half_disc(OM, XE, 13.2, 0.55, 0.35, 0.39, seg=8)
    arch_band(K, XE, 13.2, 0.7, 0.7, 0.15, 0.35, 0.47, 8)
    box(K, XE - 0.7, XE + 0.7, 11.25, 11.55, 0.35, 0.82)
    _statuetta(XE, 11.55, 0.6, 1.65)
    box(K, XE - 4.5, XE + 4.5, 13.9, 14.3, 0.35, 0.85)
    box(K, XE - 4.4, XE + 4.4, 14.7, 14.85, -0.55, 0.45)
    for j in range(10):
        box(K, XE - 4.2 + j * 0.9, XE - 3.95 + j * 0.9, 13.6, 13.9, 0.35, 0.7)

    # 8. Rampa a trapezio e ponte a due arcate: il piano è a filo della piazza, sotto restano i varchi verso il fossato
    kit.frame[:] = [FA[0] + FA[2] * XE, FA[1] + FA[3] * XE, FA[4], FA[5], FA[2], FA[3]]     # x = distanza dalla facciata
    GX, GY, gnx, gny, gux, guy = kit.frame
    in_g = lambda p: ((p[0] - GX) * gnx + (p[1] - GY) * gny, (p[0] - GX) * gux + (p[1] - GY) * guy)
    (xw0, lw0), (xw1, lw1) = in_g(FO[0]), in_g(FO[ult])
    lo, hi = (lw0, xw0), (lw1, xw1)
    if lo[0] > hi[0]:
        lo, hi = hi, lo
    X_P = 3.4                                            # fin qui i fianchi sono paralleli (ponte), poi si allargano
    lat0 = lambda x: -2.15 if x <= X_P else -2.15 + (lo[0] + 2.15) * (x - X_P) / (lo[1] - X_P)
    lat1 = lambda x: 2.15 if x <= X_P else 2.15 + (hi[0] - 2.15) * (x - X_P) / (hi[1] - X_P)
    X_F = min(lo[1], hi[1]) + 0.3

    def pezzo(mat, xa, za, xb, zb, zt, r0=0.0, r1=0.0):
        """tratto della rampa tra due sezioni: sotto può salire lungo un arco, i fianchi seguono il trapezio."""
        for x0, x1 in ((xa, min(xb, X_P)), (max(xa, X_P), xb)) if xa < X_P < xb else ((xa, xb),):
            f = lambda x: za + (zb - za) * (x - xa) / (xb - xa)
            v = [kit.P(x0, f(x0), lat0(x0) + r0), kit.P(x0, f(x0), lat1(x0) - r1), kit.P(x1, f(x1), lat1(x1) - r1), kit.P(x1, f(x1), lat0(x1) + r0),
                 kit.P(x0, zt, lat0(x0) + r0), kit.P(x0, zt, lat1(x0) - r1), kit.P(x1, zt, lat1(x1) - r1), kit.P(x1, zt, lat0(x1) + r0)]
            kit.add(mat, v, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])

    sol(True)
    pezzo("basolato", 0.8, -0.5, X_F, -0.5, 0.1)
    zb = Z_FONDO - 0.2
    pezzo(S, 1.6, zb, 2.1, zb, -0.5)
    pezzo(S, 5.7, zb, 6.6, zb, -0.5)
    pezzo(S, 10.2, zb, X_F, zb, -0.5)
    for xc in (3.9, 8.4):
        pts = arc_pts(xc, -2.65, 1.8, 1.8, 0, math.pi, 10)[::-1]
        for (xa, za), (xb_, zb_) in zip(pts, pts[1:]):
            pezzo(S, xa, za, xb_, zb_, -0.5)
    for z0, z1, mat, e in ((0.09, 0.95, S, 0.0), (0.95, 1.05, K, 0.05)):   # parapetti pieni
        for r0, r1 in ((-e, None), (None, -e)):
            for xa, xb_ in ((0.8, X_P), (X_P, X_F - 0.3)):
                v = []
                for zz in (z0, z1):
                    for x in (xa, xb_):
                        a = lat0(x) + r0 if r1 is None else lat1(x) - r1 - 0.4 - 2 * e
                        v += [kit.P(x, zz, a), kit.P(x, zz, a + 0.4 + 2 * e)]
                kit.add(mat, v, [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]])
    sol(False)

    # 9. Cortile: in fondo il grande arco acuto con la gradinata, a destra il balcone a balaustra, in alto i beccatelli
    kit.frame[:] = GLOB
    sol(True)
    _tappo("basolato", poly_offset(COR_CORTE, 0.4), [], -0.3, 0.02)
    _anello("basolato", COR_CORTE, 1.6, 1.6, Z_TERR - 0.28, Z_TERR + 0.06, dentro=0.15)
    h = _lato(COR_CORTE, 3, interno=True)               # lato del blocco di facciata: esce l'androne
    xc = _x_lato(pa(XE, -14.0))
    _parete(C, h, 12.72, [(xc - 1.5, xc + 1.5, 4.1, True)], sp=1.3)
    sol(False)
    arch_band(K, xc, 2.6, 1.8, 1.8, 0.3, 0.0, 0.12, 10)
    for x in (-6.5, -2.5, 2.5, 6.5):
        _finestra(x, 7.6, 9.4, 0.55, cornice=K, buio=BU)
    for x in (-5.5, 5.5):
        if abs(x - xc) > 3:
            _portone_cor(x, 1.0, 3.0)
    box(K, -h, h, 6.3, 6.5, 0.0, 0.14)                   # marcapiano, stemma sopra l'androne, beccatelli in cima
    box(K, xc - 0.7, xc + 0.7, 4.4, 5.9, 0.0, 0.1)
    prism("statua", [(xc - 0.45, 5.6), (xc + 0.45, 5.6), (xc + 0.45, 5.0), (xc, 4.6), (xc - 0.45, 5.0)], 0.1, 0.18)
    box(K, -h, h, 11.3, 11.55, 0.0, 0.3)
    for j in range(int(2 * h / 0.5)):
        box(K, -h + 0.12 + j * 0.5, -h + 0.38 + j * 0.5, 10.9, 11.3, 0.0, 0.24)
    for x in (xc - 2.6, xc + 2.6):
        _lanterna(x, 3.3)

    sol(True)
    h = _lato(COR_CORTE, 1, interno=True)               # parete di fondo
    A_G, ALT = 3.6, 3.95
    box(C, -h, -A_G, 0.0, 7.9, -0.5, 0.0)
    box(C, A_G, h, 0.0, 7.9, -0.5, 0.0)
    _vano_muro(C, _acuto_pts(0.0, 1.45, A_G, ALT, 6), -A_G, A_G, 7.9, -0.5, 0.0)
    box(C, -A_G - 0.3, -A_G, 0.0, 5.6, -3.6, -0.5)       # fianchi, fondo e cielo della grande nicchia
    box(C, A_G, A_G + 0.3, 0.0, 5.6, -3.6, -0.5)
    box(C, -A_G - 0.3, A_G + 0.3, 0.0, 5.9, -3.9, -3.6)
    box(C, -A_G - 0.3, A_G + 0.3, 5.5, 5.9, -3.6, -0.5)
    box("basolato", -A_G, A_G, -0.3, 0.68, -3.6, 0.0)
    for j in range(4):                                   # gradinata
        box("basolato", -2.6, 2.6, -0.2, 0.68 - 0.17 * (j + 1), 0.35 * j, 0.35 * (j + 1))
    sol(False)
    box(K, -0.28, 0.28, 0.0, 2.1, 1.5, 2.06)             # pilastrino davanti alla gradinata
    box(K, -0.36, 0.36, 2.1, 2.25, 1.42, 2.14)
    pa_g = _acuto_pts(0.0, 1.45, A_G + 0.45, ALT + 0.45, 6)
    pb_g = _acuto_pts(0.0, 1.45, A_G, ALT, 6)
    for (o0, o1, i0, i1) in zip(pa_g, pa_g[1:], pb_g, pb_g[1:]):         # ghiera chiara dell'arco
        prism(K, [o0, o1, i1, i0], 0.0, 0.06)
    prism(BU, _acuto_pts(0.0, 2.3, 0.55, 0.9, 4) + [(-0.55, 1.3), (0.55, 1.3)][::-1], -3.6, -3.55)   # finestra in fondo
    box(K, -0.75, 0.75, 1.1, 1.3, -3.6, -3.45)
    _porta_cor(2.3, 0.5, 2.1, d=-3.6)
    for xq in (-4.9, 4.9):                               # riquadri a rilievo
        box(K, xq - 0.45, xq + 0.45, 3.7, 4.7, 0.0, 0.08)
        box("statua", xq - 0.3, xq + 0.3, 3.85, 4.55, 0.08, 0.14)
    for xq in (-7.7, -6.1):                              # a sinistra due porte, a destra il portone
        _porta_cor(xq, 0.5, 2.15)
    _portone_cor(6.9, 1.15, 3.3)
    box(K, -h, h, 6.75, 7.0, 0.0, 0.3)                   # beccatelli in cima
    for j in range(int(2 * h / 0.5)):
        box(K, -h + 0.12 + j * 0.5, -h + 0.38 + j * 0.5, 6.35, 6.75, 0.0, 0.24)

    sol(True)
    h = _lato(COR_CORTE, 0, interno=True)               # lato ovest (a destra guardando il fondo): balcone a balaustra
    _parete(C, h, 10.62, [], sp=1.3)
    box(K, -h, h, 4.35, 4.55, 0.0, 1.3)
    sol(False)
    for j in range(9):
        x = -h + 0.5 + j * (2 * h - 1.0) / 8
        wedge(K, x - 0.15, x + 0.15, [(0.0, 4.35), (1.2, 4.35), (1.2, 4.2), (0.0, 3.6)])
    box(K, -h, h, 5.35, 5.47, 1.12, 1.3)
    for j in range(int(2 * h / 0.45)):
        lathe(K, -h + 0.25 + j * 0.45, 1.21, 4.55, [(0.0, 0.07), (0.3, 0.11), (0.6, 0.06), (0.8, 0.08)], seg=4)
    for x in (-3.4, 0.6, 4.2):
        _finestra_arco(x, 4.7, 6.2, 0.6)
    for x in (-4.0, 0.0, 4.0):
        _finestra(x, 7.9, 9.3, 0.5, cornice=K, buio=BU)
    sx = 1 if _x_lato(COR_CORTE[1]) > 0 else -1          # verso la parete di fondo: grande nicchia ad arco e porta
    _portone_cor(sx * 3.6, 1.2, 3.1)
    _porta_cor(-sx * 2.6, 0.55, 2.2)

    sol(True)
    h = _lato(COR_CORTE, 2, interno=True)               # lato est: finestrone a sesto acuto, beccatelli
    _parete(C, h, 9.12, [], sp=1.3)
    sol(False)
    sx = 1 if _x_lato(COR_CORTE[2]) > 0 else -1
    pts = _acuto_pts(sx * 3.4, 3.4, 0.8, 1.2, 4)
    prism(BU, pts + [(sx * 3.4 - 0.8, 2.2), (sx * 3.4 + 0.8, 2.2)], 0.0, 0.04)
    for (o0, o1, i0, i1) in zip(_acuto_pts(sx * 3.4, 3.4, 1.05, 1.45, 4), _acuto_pts(sx * 3.4, 3.4, 1.05, 1.45, 4)[1:], pts, pts[1:]):
        prism(K, [o0, o1, i1, i0], 0.0, 0.1)
    for s in (-1, 1):
        box(K, sx * 3.4 + s * 0.92 - 0.13, sx * 3.4 + s * 0.92 + 0.13, 2.2, 3.4, 0.0, 0.1)
    _portone_cor(-sx * 2.5, 0.95, 2.85)
    box(K, -h, h, 8.1, 8.3, 0.0, 0.28)
    for j in range(int(2 * h / 0.5)):
        box(K, -h + 0.12 + j * 0.5, -h + 0.38 + j * 0.5, 7.7, 8.1, 0.0, 0.22)

    # 10. Arredo del cortile (plausibile, non dalle foto): fascia chiara nel selciato, pozzo, vasi, panche, lanterne
    kit.frame[:] = GLOB
    _tappo(K, COR_CORTE, [poly_offset(COR_CORTE, -1.1)], 0.0, 0.04)
    sol(True)
    h = _lato(COR_CORTE, 1, interno=True)
    XW, DW = 0.0, 7.6
    lathe("basolato", XW, DW, 0.0, [(0.0, 1.8), (0.16, 1.8), (0.16, 1.45), (0.32, 1.45)], seg=8)
    lathe(K, XW, DW, 0.32, [(0.0, 0.95), (0.08, 1.0), (0.16, 0.92), (0.7, 0.92), (0.78, 1.02), (0.9, 1.02), (0.9, 0.7)], seg=8)
    cyl(BU, XW, DW, 0.4, 1.1, 0.7, seg=8)
    for s_ in (-1, 1):
        box(K, XW + s_ * 0.98 - 0.11, XW + s_ * 0.98 + 0.11, 1.22, 2.7, DW - 0.11, DW + 0.11)
    box(K, XW - 1.25, XW + 1.25, 2.7, 2.92, DW - 0.16, DW + 0.16)
    sol(False)
    tube("ferro", (XW, 2.7, DW), (XW, 2.3, DW), 0.02)
    cyl("ferro", XW, DW, 2.18, 2.34, 0.12, seg=6)
    for x in (-5.2, 5.2):                                # lanterne e vasi ai lati del grande arco
        _lanterna(x, 3.0)
    sol(True)
    for x, d, alb in ((-4.3, 0.8, True), (4.3, 0.8, True), (-8.6, 0.7, False), (8.6, 0.7, False)):
        _vaso(x, d, alb)
    for i in (0, 2):                                     # panche di pietra e vasi lungo le ali
        sol(True)
        h = _lato(COR_CORTE, i, interno=True)
        box(K, -1.1, 1.1, 0.42, 0.54, 0.08, 0.58)
        for s_ in (-0.8, 0.8):
            box(K, s_ - 0.1, s_ + 0.1, 0.0, 0.42, 0.12, 0.54)
        for x in (-5.9, 5.9):
            _vaso(x, 0.6, False)
        sol(False)
        _lanterna(0.0, 3.2)
    h = _lato(COR_CORTE, 3, interno=True)
    sol(True)
    for x in (-8.3, 8.3):
        _vaso(x, 0.7, True)
    sol(False)

    ob = kit.build("corigliano_castello")
    _collisioni_fine("corigliano_castello_collisioni")
    _posa_arredi()                                       # arredi CC0 (Poly Haven): portoni, piante, lanterne
    spec = {"cor_pietra": ("conci", 256, 10, 4, 0.06, 0.84, 0.07), "cor_scarpa": ("conci", 256, 10, 4, 0.08, 0.78, 0.14),
            "cor_chiara": ("conci", 256, 8, 3, 0.03, 0.91, 0.04), "cor_roccia": ("rumore", 256, 0.12, 0.06),
            "cor_terra": ("rumore", 256, 0.07, 0.05)}
    for nome, img in _pietre_texture("corigliano_", 1667, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- 3. Convento degli Agostiniani e chiesa del Carmine (Melpignano) ----------------
# Pianta da OpenStreetMap (way 425674642), in metri dal punto del luogo (x = est, y = nord). La facciata guarda a nord-est.
MEL_P0, MEL_P27 = (19.2, 32.4), (5.8, 42.4)      # i due spigoli della facciata (sinistro e destro per chi la guarda)
# piazzale (bordo del camminamento OSM 283243309) e i tre prati (276488407, 283079172, 283079174)
MEL_PIAZZALE = [
    (36.8, -4.5), (44.1, 36.7), (32.9, 63.0), (21.3, 69.8), (-13.1, 87.9), (-15.7, 86.7), (-32.1, 36.0), (-36.0, 31.3),
    (-43.2, 24.9), (-66.4, 9.3), (-68.5, 6.0), (-68.8, 0.7), (-66.7, -5.0), (-63.0, -10.8), (-59.3, -14.8), (-54.9, -17.2),
    (-12.3, -23.7), (-9.9, -23.8), (1.7, -24.5), (26.6, -21.3), (34.2, -19.6),
]
MEL_PRATI = [
    [(-42.7, 22.2), (-25.0, 9.5), (-31.5, 1.0), (-29.4, -0.8), (-31.4, -3.3), (-10.9, -18.3), (-12.8, -21.5), (-51.1, -16.5),
     (-58.4, -13.7), (-62.6, -8.1), (-66.5, 0.5), (-66.5, 5.5), (-63.2, 9.4), (-53.1, 14.4)],
    [(-40.4, 24.2), (-31.2, 32.2), (-15.8, 82.0), (-13.7, 85.8), (29.2, 63.5), (13.9, 44.1), (10.9, 44.0), (9.1, 45.2),
     (7.8, 44.8), (5.8, 46.1), (-10.5, 23.4), (-13.5, 25.4), (-24.0, 11.5)],
    [(33.4, 58.1), (42.7, 36.1), (35.7, -2.8), (28.6, 2.4), (10.3, 15.8), (23.1, 32.8), (20.9, 34.6), (20.9, 35.9),
     (19.3, 37.1), (19.2, 39.4)],
]
kit.COLORS.update({
    "mel_pietra": (0.55, 0.51, 0.43), "mel_chiara": (0.80, 0.71, 0.50), "mel_cornice": (0.66, 0.61, 0.50),
    "mel_fregio": (0.47, 0.44, 0.38), "mel_buio": (0.09, 0.08, 0.07), "mel_legno": (0.34, 0.12, 0.08),
    "mel_prato": (0.33, 0.47, 0.20),
})


def _posa_arredi():
    """mette nel modello gli arredi CC0 prenotati con _arredo (portoni, piante, lanterne, lampioni) e svuota l'elenco."""
    for pid, tris, X, Y, Z, rot, sx, sz, parte in COR_ARREDI:
        if parte and parte != "anta":                    # un pezzo solo del modello (ante aperte)
            me = kit.prop(pid, tris, keep=lambda n, p=parte: p in n, key=pid + "_" + parte)
        elif parte == "anta":                            # un'anta sola, tagliata dritta a 2 m
            me = kit.prop(pid, tris, keep=lambda n: "right" in n, key="castle_door_anta")
            if "tagliata" not in me:
                bm = bmesh.new()
                bm.from_mesh(me)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 2.0),
                                       plane_no=(0, 0, 1), clear_outer=True)
                bm.to_mesh(me)
                bm.free()
                me["tagliata"] = 1
        else:
            me = kit.prop(pid, tris)
        o = kit.place(me, X, Y, Z, rot=rot)
        o.scale = (sx, sx, sz)
    COR_ARREDI.clear()


def melpignano_convento():
    C, Y, K, FR, BU, LE = "mel_pietra", "mel_chiara", "mel_cornice", "mel_fregio", "mel_buio", "mel_legno"
    sol = _collisioni_inizio()
    L = math.dist(MEL_P0, MEL_P27)
    ex, ey = (MEL_P27[0] - MEL_P0[0]) / L, (MEL_P27[1] - MEL_P0[1]) / L
    # riferimento della facciata: x verso destra per chi la guarda, d > 0 davanti (nord-est), d < 0 dentro la chiesa
    BASE = [(MEL_P0[0] + MEL_P27[0]) / 2, (MEL_P0[1] + MEL_P27[1]) / 2, ex, ey, ey, -ex]
    HW = L / 2                                           # 8.36 m

    def G(x, d):
        return (BASE[0] + ex * x + ey * d, BASE[1] + ey * x - ex * d)

    def base():
        kit.frame[:] = BASE

    def lato(xa, da, xb, db):
        """riferimento su un lato dato nel riferimento della facciata: il davanti è a destra andando da a a b."""
        return kit.set_frame(G(xa, da), G(xb, db))

    def cornice(h, z, sp=0.2, alt=0.22):
        box(K, -h - 0.05, h + 0.05, z - alt, z, -0.1, sp)

    # quote (dalle foto, sulla larghezza OSM della facciata: 16,7 m)
    Z1, Z2 = 8.7, 16.5                                   # cornicione del primo ordine, cima del secondo
    Z_NAV, Z_ALA, Z_PRE, Z_CONV = 11.2, 12.8, 14.0, 9.0  # fianchi, aletta sinistra, presbiterio, convento
    D_MURO = -21.8                                       # muro della loggia (chiude il chiostro a nord-est)
    XB0, XB1 = -33.85, -26.15                            # corpo d'angolo a sinistra
    XC = -5.45                                           # lato del chiostro verso la chiesa
    D_CH = -43.5                                         # fondo del chiostro

    # 1. Piazzale e prati
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    sol(True)
    _tappo("basolato", MEL_PIAZZALE, [], -0.25, 0.09)
    for pr in MEL_PRATI:
        _tappo("mel_prato", pr, [], 0.0, 0.15)

    # 2. Volumi: chiesa, presbiterio, convento attorno al chiostro, corpo d'angolo
    base()
    box(C, -HW, HW + 0.1, 0.0, Z_NAV, -22.0, -1.2)
    box(C, XC, HW + 0.1, 0.0, Z_NAV, -26.4, -22.0)
    box(C, XC, 10.1, 0.0, Z_PRE, -40.0, -26.4)
    box(C, -5.1, 5.2, Z_NAV, 13.2, -26.4, -1.2)          # navata, più alta delle cappelle
    box(C, XC, 10.1, 0.0, Z_CONV, D_CH, -40.0)
    box(C, -21.25, 10.1, 0.0, Z_CONV, -57.7, D_CH)
    box(C, XB1, -21.25, 0.0, Z_CONV, -54.9, D_CH)
    box(C, -29.15, XB1, 0.0, Z_CONV, -49.8, -41.7)
    box(C, XB0, XB1, 0.0, Z_CONV, -41.7, -27.5)
    box(C, XB0, XB1, 0.0, 11.1, -27.5, -19.7)
    box(C, HW + 0.1, 11.3, 0.0, 5.6, -13.0, -5.0)        # corpo basso addossato al fianco destro (plausibile)
    for (x0, x1, d0, d1, z) in ((XC, 10.1, -40.0, -26.4, Z_PRE), (-21.25, 10.1, -57.7, D_CH, Z_CONV),
                                (XB0, XB1, -41.7, -27.5, Z_CONV), (XB0, XB1, -27.5, -19.7, 11.1)):
        for (a, b, c, e) in ((x0, x1, d1 - 0.25, d1), (x0, x1, d0, d0 + 0.25), (x0, x0 + 0.25, d0, d1), (x1 - 0.25, x1, d0, d1)):
            box(K, a, b, z, z + 0.3, c, e)                # parapetti delle terrazze

    # 3. Facciata: basamento, quattro semicolonne su piedistalli, trabeazione con fregio a girali
    box(Y, -HW, HW, 0.0, 2.0, -1.2, 0.12)
    box(C, -HW, HW, 2.0, 7.5, -1.2, 0.0)
    box(C, -HW, HW, 7.5, Z1, -1.2, 0.1)
    box(K, -HW, HW, 1.9, 2.05, 0.0, 0.2)
    box(FR, -HW, HW, 7.8, 8.3, 0.1, 0.14)
    box(K, -HW - 0.45, HW + 0.45, 8.3, 8.48, -0.2, 0.4)
    box(K, -HW - 0.6, HW + 0.6, 8.48, Z1, -0.3, 0.62)
    sol(False)
    box(Y, -2.7, 2.7, 0.0, 0.16, 0.12, 1.5)              # gradini
    box(Y, -2.4, 2.4, 0.16, 0.32, 0.12, 1.1)
    for j in range(28):
        x = -HW + 0.3 + j * (2 * HW - 0.6) / 27
        if min(abs(x - c) for c in (-7.45, -3.7, 3.7, 7.45)) > 0.8:
            kit.spiral(K, x, 8.05, 0.2, 0.14, 0.2, s=1 if j % 2 else -1, turns=1.1, t=0.07)
    for xc in (-7.45, -3.7, 3.7, 7.45):
        box(Y, xc - 0.62, xc + 0.62, 0.0, 2.0, 0.0, 0.62)
        box(K, xc - 0.7, xc + 0.7, 1.86, 2.05, 0.0, 0.7)
        lathe(C, xc, 0.3, 2.0, [(0.0, 0.5), (0.15, 0.5), (0.2, 0.42), (1.6, 0.41), (1.66, 0.49), (1.95, 0.49), (2.0, 0.4),
                               (4.9, 0.36), (5.0, 0.45), (5.15, 0.36), (5.35, 0.5), (5.5, 0.56)], seg=10)
        box(C, xc - 0.62, xc + 0.62, 7.5, 8.3, 0.0, 0.66)
        box(FR, xc - 0.5, xc + 0.5, 7.8, 8.3, 0.66, 0.7)
        box(K, xc - 0.78, xc + 0.78, 8.3, Z1, 0.0, 1.0)
    # portale: colonne binate su piedistalli, trabeazione, cimasa a volute con la statua della Madonna del Carmine
    box(BU, -1.0, 1.0, 0.32, 4.1, 0.0, 0.15)
    for s in (-1, 1):
        box(LE, s * 0.5 - 0.48, s * 0.5 + 0.48, 0.34, 4.08, 0.15, 0.2)           # anta a riquadri
        for r in range(5):
            for c in (-0.24, 0.24):
                box(LE, s * 0.5 + c - 0.18, s * 0.5 + c + 0.18, 0.5 + r * 0.72, 1.1 + r * 0.72, 0.2, 0.24)
        box(K, s * 1.12 - 0.13, s * 1.12 + 0.13, 0.32, 4.1, 0.0, 0.36)
        box(Y, s * 1.8 - 0.55, s * 1.8 + 0.55, 0.32, 1.5, 0.0, 0.72)
        box(K, s * 1.8 - 0.6, s * 1.8 + 0.6, 1.4, 1.52, 0.0, 0.78)
        for xk in (1.55, 2.05):
            lathe(K, s * xk, 0.42, 1.52, [(0.0, 0.2), (0.1, 0.2), (0.14, 0.15), (0.9, 0.15), (0.95, 0.18), (1.05, 0.18),
                                         (1.1, 0.14), (2.5, 0.13), (2.56, 0.19), (2.78, 0.22)], seg=8)
        kit.spiral(K, s * 1.45, 5.35, 0.42, 0.25, 0.5, s=-s, turns=1.3, t=0.14)
        prism(K, [(s * 2.5, 4.95), (s * 1.0, 4.95), (s * 1.0, 5.25), (s * 2.5, 5.05)][::s], 0.2, 0.5)
    box(K, -1.25, 1.25, 4.1, 4.32, 0.0, 0.38)
    box(K, -2.5, 2.5, 4.3, 4.75, 0.0, 0.8)
    box(FR, -2.3, 2.3, 4.42, 4.66, 0.8, 0.83)
    box(K, -2.65, 2.65, 4.75, 4.95, 0.0, 0.95)
    box(K, -0.5, 0.5, 4.95, 5.55, 0.1, 0.7)
    kit.statue(0.0, 5.55, 0.4, h=1.75)
    # nicchie con i santi (statue generiche: Sant'Agostino e Santa Monica)
    for xn in (-5.6, 5.6):
        box(BU, xn - 0.55, xn + 0.55, 3.4, 5.3, 0.0, 0.03)
        half_disc(BU, xn, 5.3, 0.55, 0.0, 0.03, seg=8)
        for s in (-1, 1):
            box(K, xn + s * 0.66 - 0.09, xn + s * 0.66 + 0.09, 3.4, 5.3, 0.0, 0.16)
            kit.spiral(K, xn + s * 0.42, 6.35, 0.2, 0.03, 0.14, s=-s, turns=1.1, t=0.07)
        arch_band(K, xn, 5.3, 0.75, 0.75, 0.18, 0.0, 0.16, 8)
        box(K, xn - 0.8, xn + 0.8, 6.05, 6.2, 0.0, 0.22)
        ball(K, xn, 6.6, 0.1, 0.16, seg=6)
        box(K, xn - 0.72, xn + 0.72, 3.18, 3.4, 0.0, 0.5)
        prism(K, [(xn - 0.6, 3.18), (xn + 0.6, 3.18), (xn, 2.5)], 0.0, 0.3)
        kit.statue(xn, 3.4, 0.22, h=1.5)
    # secondo ordine: corpo centrale con il finestrone a grata, paraste, trabeazione; ali basse con le aperture
    sol(True)
    box(C, -5.15, 5.15, Z1, 15.95, -1.2, 0.0)
    box(K, -5.6, 5.6, 15.95, 16.15, -1.3, 0.38)
    box(K, -5.78, 5.78, 16.15, Z2, -1.4, 0.62)
    box(C, 5.15, HW, Z1, Z_NAV, -1.2, -0.15)
    box(C, -HW, -5.15, Z1, Z_ALA, -1.2, -0.15)
    sol(False)
    box(K, 5.15, HW + 0.2, Z_NAV, Z_NAV + 0.2, -1.3, 0.0)
    box(K, -HW - 0.2, -5.15, Z_ALA, Z_ALA + 0.2, -1.3, 0.0)
    box(BU, 6.45, 7.05, 9.5, 10.7, -0.15, -0.12)
    box(BU, -7.1, -6.5, 9.4, 10.6, -0.15, -0.12)
    box(BU, -7.1, -6.5, 11.2, 12.3, -0.15, -0.12)
    box(FR, -5.15, 5.15, 15.45, 15.9, 0.0, 0.04)
    box(C, -5.15, 5.15, 15.2, 15.45, 0.0, 0.1)
    for j in range(16):
        kit.spiral(K, -4.6 + j * 9.2 / 15, 15.68, 0.18, 0.04, 0.1, s=1 if j % 2 else -1, turns=1.1, t=0.06)
    for xp in (-4.75, -3.5, 3.5, 4.75):
        box(C, xp - 0.35, xp + 0.35, 9.0, 14.7, 0.0, 0.18)
        box(K, xp - 0.42, xp + 0.42, 8.75, 9.0, 0.0, 0.26)
        box(K, xp - 0.43, xp + 0.43, 14.7, 15.2, 0.0, 0.27)
    box(BU, -0.8, 0.8, 11.3, 14.1, 0.0, 0.03)
    for j in range(6):
        box("ferro", -0.8 + 0.32 * j - 0.025, -0.8 + 0.32 * j + 0.025, 11.3, 14.1, 0.03, 0.07)
    for j in range(8):
        box("ferro", -0.8, 0.8, 11.3 + 0.4 * j - 0.025, 11.3 + 0.4 * j + 0.025, 0.03, 0.07)
    for s in (-1, 1):
        box(K, s * 1.05 - 0.14, s * 1.05 + 0.14, 11.3, 14.1, 0.0, 0.24)
        box(K, s * 0.9 - 0.12, s * 0.9 + 0.12, 10.6, 11.0, 0.0, 0.3)
        prism(K, [(s * 1.45, 14.45), (s * 0.3, 14.45), (s * 0.3, 15.0)][::s], 0.0, 0.26)
        # raccordi a voluta con figura ai lati del corpo centrale
        prism(C, [(s * 5.15, Z1), (s * 6.4, Z1), (s * 6.4, 9.2), (s * 5.75, 10.4), (s * 5.45, 12.6), (s * 5.15, 13.6)][::s], -0.9, -0.1)
        kit.spiral(K, s * 5.95, 9.45, 0.42, -0.1, 0.05, s=s, turns=1.3, t=0.13)
        _statuetta(s * 5.5, 12.3, -0.35, 1.9)
    box(K, -1.45, 1.45, 11.0, 11.3, 0.0, 0.36)
    box(K, -1.45, 1.45, 14.1, 14.45, 0.0, 0.3)
    ball("statua", 0.0, 14.85, 0.15, 0.2, seg=6)
    # fianchi della chiesa: zoccolo chiaro, lesene, finestre alte, cornice
    for (xa, da, xb, db) in ((-HW, -21.8, -HW, -1.2), (HW + 0.1, -1.2, HW + 0.1, -26.4)):
        h = lato(xa, da, xb, db)
        box(Y, -h, h, 0.0, 1.7, 0.0, 0.04)
        cornice(h, Z_NAV)
        for j in range(4):
            x = -h + 0.4 + j * (2 * h - 0.8) / 3
            box(C, x - 0.4, x + 0.4, 1.7, Z_NAV - 0.22, 0.0, 0.18)
        for j in range(3):
            x = -h + 0.4 + (j + 0.5) * (2 * h - 0.8) / 3
            _finestra(x, 7.4, 9.2, 0.5, cornice=K, buio=BU)

    # 4. Muro della loggia: cancello ad arco in basso, in alto la balconata a nove archi
    sol(True)
    h = lato(XB1, D_MURO, -HW, D_MURO)                   # 8.9: x = -h al corpo d'angolo, +h alla chiesa
    GX = -h + 0.45 * 2 * h
    _parete(C, h, 3.5, [(GX - 0.95, GX + 0.95, 2.95, True)], sp=0.9)
    box(C, -h, h, 3.5, 6.9, -0.9, 0.0)
    box(C, -h, -h + 0.8, 6.9, 10.7, -0.9, 0.0)           # tratto pieno con l'apertura alta e il balconcino
    box(C, -h + 1.7, -h + 2.5, 6.9, 10.7, -0.9, 0.0)
    box(C, -h + 0.8, -h + 1.7, 10.0, 10.7, -0.9, 0.0)
    sol(False)
    box(Y, -h, GX - 1.15, 0.0, 2.3, 0.0, 0.06)
    box(Y, GX + 1.15, h, 0.0, 2.3, 0.0, 0.06)
    arch_band(Y, GX, 2.0, 1.17, 1.17, 0.22, 0.0, 0.1, 8)
    for s in (-1, 1):
        box(Y, GX + s * 1.06 - 0.11, GX + s * 1.06 + 0.11, 0.0, 2.0, 0.0, 0.1)
    box(K, -h, h, 6.72, 6.92, -1.0, 0.14)
    box(K, -h + 0.8, -h + 1.7, 6.92, 7.02, -0.9, 0.3)
    box(K, -h + 0.8, -h + 1.7, 7.72, 7.84, 0.12, 0.26)
    for j in range(3):
        lathe(K, -h + 0.95 + j * 0.3, 0.19, 7.02, [(0.0, 0.07), (0.25, 0.11), (0.5, 0.06), (0.7, 0.09)], seg=4)
    X0, PAS = -h + 2.5, (2 * h - 2.5) / 9                # nove campate
    for j in range(10):
        xp = X0 + j * PAS
        box(C, xp - 0.17, xp + 0.17, 6.92, 9.0, -0.7, -0.2)
        box(C, xp - 0.1, xp + 0.1, 6.92, 9.9, -0.2, -0.1)
        box(K, xp - 0.22, xp + 0.22, 8.88, 9.0, -0.75, -0.06)
        box(K, xp - 0.2, xp + 0.2, 10.7, 10.86, -0.82, -0.04)
    for j in range(9):
        xc = X0 + (j + 0.5) * PAS
        _arco_muro(C, xc, 9.0, PAS / 2 - 0.17, xc - PAS / 2, xc + PAS / 2, 9.9, -0.7, -0.2, 6)
        box(K, xc - PAS / 2 + 0.17, xc + PAS / 2 - 0.17, 6.92, 7.02, -0.6, -0.3)
        box(K, xc - PAS / 2 + 0.17, xc + PAS / 2 - 0.17, 7.72, 7.84, -0.56, -0.34)
        for i in range(4):
            lathe(K, xc - PAS / 2 + 0.36 + i * (PAS - 0.72) / 3, -0.45, 7.02, [(0.0, 0.07), (0.25, 0.11), (0.5, 0.06), (0.7, 0.09)], seg=4)
    box(C, X0, h, 9.9, 10.35, -0.72, -0.18)
    box(K, X0 - 0.05, h, 10.35, 10.7, -0.84, -0.06)
    # cancello: lunetta a raggiera fissa, ante di ferro aperte verso il chiostro
    box("ferro", GX - 0.95, GX + 0.95, 1.98, 2.03, -0.47, -0.43)
    for j in range(1, 8):
        t = math.pi * j / 8
        tube("ferro", (GX, 2.0, -0.45), (GX + 0.93 * math.cos(t), 2.0 + 0.93 * math.sin(t), -0.45), 0.015, seg=4)
    for s in (-1, 1):
        for j in range(7):
            dk = -0.95 - j * 0.15
            box("ferro", GX + s * 0.9 - 0.015, GX + s * 0.9 + 0.015, 0.08, 1.95, dk - 0.015, dk + 0.015)
        for z in (0.12, 1.0, 1.9):
            box("ferro", GX + s * 0.9 - 0.02, GX + s * 0.9 + 0.02, z - 0.02, z + 0.02, -1.87, -0.93)

    # 5. Corpo d'angolo: finestra alta, finestrella, porta; fianco verso la strada
    h = lato(XB0, -19.7, XB1, -19.7)
    cornice(h, 11.1)
    box(Y, -h, h, 0.0, 2.3, 0.0, 0.06)
    _finestra(-0.5, 7.4, 9.0, 0.5, cornice=K, buio=BU)
    _finestra(-2.4, 3.5, 4.05, 0.32, cornice=K, buio=BU)
    _porta_cor(2.6, 0.5, 2.2, d=0.06, K=Y)
    h = lato(XB0, -41.7, XB0, -19.7)
    box(Y, -h, h, 0.0, 2.0, 0.0, 0.06)
    cornice(h, Z_CONV)
    for j in range(5):
        _finestra(-h + 2.2 + j * 3.6, 5.6, 7.2, 0.5, cornice=K, buio=BU)
    for x in (-6.0, 1.0):
        _finestra(x, 2.2, 2.9, 0.4, cornice=K, buio=BU)

    # 6. Chiostro (dalle fonti restano i resti del 1644 e il pozzo: la disposizione qui è plausibile)
    h = lato(XB1, -22.7, XB1, D_CH)                      # ala sud-est: resti del portico
    cornice(h, Z_CONV)
    for x in (-6.0, 4.5):
        _porta_cor(x, 0.5, 2.15)
    for j in range(5):
        _finestra(-h + 2.4 + j * 4.0, 5.6, 7.1, 0.5, cornice=K, buio=BU)
    sol(True)
    for j, alt in enumerate((3.0, 3.0, 3.0, 3.0, 2.1, 1.2)):
        xk = -h + 1.2 + j * 3.3
        box(Y, xk - 0.4, xk + 0.4, 0.05, 0.3, 2.8, 3.6)
        lathe(C, xk, 3.2, 0.3, [(0.0, 0.3), (0.12, 0.3), (0.16, 0.26), (alt - 0.3, 0.24)], seg=8)
        if alt == 3.0:
            box(K, xk - 0.36, xk + 0.36, 3.0, 3.3, 2.84, 3.56)
    sol(False)
    for j in range(3):
        xc = -h + 1.2 + (j + 0.5) * 3.3
        _arco_muro(C, xc, 3.3, 1.29, xc - 1.65, xc + 1.65, 5.0, 2.95, 3.45, 8)
    box(K, -h + 1.2 - 0.36, -h + 1.2 + 9.9 + 0.36, 5.0, 5.15, 2.9, 3.5)
    h = lato(XB1, D_CH, XC, D_CH)                        # fondo: arcate cieche e portone
    cornice(h, Z_CONV)
    for j in range(5):
        xc = -h + (j + 0.5) * 2 * h / 5
        arch_band(K, xc, 3.2, 1.75, 1.75, 0.22, 0.0, 0.1, 8)
        box(K, xc - 1.75, xc - 1.53, 0.0, 3.2, 0.0, 0.1)
        box(K, xc + 1.53, xc + 1.75, 0.0, 3.2, 0.0, 0.1)
        _finestra(xc, 5.8, 7.2, 0.5, cornice=K, buio=BU)
        if j != 2:
            _finestra(xc, 1.6, 2.6, 0.4, cornice=K, buio=BU)
    _portone_cor(0.0, 1.1, 3.1, K=Y)
    h = lato(XC, D_CH, XC, -22.7)                        # lato della chiesa
    box(Y, -h, h, 0.0, 1.7, 0.0, 0.06)
    for x in (-7.0, 2.0):
        _porta_cor(x, 0.5, 2.15)
    for x in (-3.5, 5.5):
        _finestra(x, 6.0, 7.6, 0.5, cornice=K, buio=BU)
    base()
    sol(True)
    XW, DW = -15.8, -33.0                                # pozzo (il rilievo con l'aquila è reso con un riquadro)
    lathe("basolato", XW, DW, 0.05, [(0.0, 1.7), (0.16, 1.7), (0.16, 1.4), (0.32, 1.4)], seg=8)
    lathe(Y, XW, DW, 0.37, [(0.0, 0.92), (0.08, 0.97), (0.16, 0.9), (0.7, 0.9), (0.78, 1.0), (0.9, 1.0), (0.9, 0.68)], seg=8)
    cyl(BU, XW, DW, 0.45, 1.15, 0.68, seg=8)
    sol(False)
    box("statua", XW - 0.3, XW + 0.3, 0.62, 1.05, DW + 0.83, DW + 0.93)

    # 7. Fronti del convento verso sud-ovest e nord-ovest (non visti nelle foto: finestre e portone plausibili)
    h = lato(10.1, -57.7, -21.25, -57.7)
    box(Y, -h, h, 0.0, 2.0, 0.0, 0.06)
    cornice(h, Z_CONV)
    for j in range(8):
        x = -h + 2.0 + j * (2 * h - 4.0) / 7
        _finestra(x, 5.6, 7.2, 0.5, cornice=K, buio=BU)
        if abs(x) > 2.5:
            _finestra(x, 2.0, 3.0, 0.45, cornice=K, buio=BU)
    _portone_cor(0.0, 1.1, 3.2, K=Y)
    h = lato(10.1, -26.4, 10.1, -57.7)
    box(Y, -h, h, 0.0, 2.0, 0.0, 0.06)
    for j in range(5):
        _finestra(-h + 15.5 + j * 3.2, 5.6, 7.2, 0.5, cornice=K, buio=BU)
    for x in (-h + 3.5, -h + 10.0):
        _finestra(x, 9.0, 10.8, 0.55, cornice=K, buio=BU)

    # 8. Palco della Notte della Taranta sul prato grande (montato, di tralicci), con lampioni lungo il viale
    kit.set_frame((-18.0, 64.0), (-6.0, 64.0))
    sol(True)
    box("legno", -6.5, 6.5, 0.1, 1.2, -3.5, 3.5)
    for s in range(4):
        box("legno", -1.4, 1.4, 0.1 + s * 0.27, 0.37 + s * 0.27, 3.5, 4.6 - s * 0.28)
    for tx in (-6.2, 6.2):
        for td in (-3.2, 3.2):
            box("ferro", tx - 0.16, tx + 0.16, 1.2, 6.5, td - 0.16, td + 0.16)
    sol(False)
    box("ferro", -6.6, 6.6, 0.1, 1.23, 3.45, 3.6)
    box("tenda_rossa", -6.4, 6.4, 5.95, 6.65, -3.4, 3.4)
    box("ferro", -6.3, 6.3, 1.2, 5.95, -3.4, -3.3)
    box("insegna", -6.45, 6.45, 5.5, 6.55, 3.35, 3.55)
    kit.inscription("NOTTE DELLA TARANTOLA", -5.6, 5.6, 6.03, 0.42, 3.58, mat="lettere_oro")
    for sx in (-5.3, 5.3):
        box("ferro", sx - 0.6, sx + 0.6, 1.2, 2.8, 1.9, 2.9)
    base()
    for x, d in ((-10.5, 3.0), (10.5, 3.0), (-4.0, 22.0), (4.0, 22.0), (-20.0, -15.0), (-31.0, -12.0)):
        _arredo("street_lamp_01", 340, x, 0.08, d, 1.2)

    ob = kit.build("melpignano_convento")
    _collisioni_fine("melpignano_convento_collisioni")
    _posa_arredi()
    spec = {"mel_pietra": ("conci", 256, 10, 4, 0.07, 0.86, 0.16), "mel_chiara": ("conci", 256, 8, 3, 0.05, 0.88, 0.10),
            "mel_cornice": ("conci", 256, 8, 3, 0.04, 0.9, 0.08), "mel_prato": ("rumore", 256, 0.04, 0.02)}
    for nome, img in _pietre_texture("melpignano_", 1638, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

# ---- 5. Castello Aragonese di Castro --------------------------------------------------
# Pianta da OpenStreetMap (relazione 5994818), metri dal punto del luogo (centro del cortile): x = est, y = nord.
# Alzati dalle foto di Wikimedia Commons (categoria "Castello di Castro"): torre tonda a ponente sopra gli orti,
# torrione alto a sud-est, bastione basso verso Piazza Perotti, portale con caditoia sulla cortina sud.
CAS_CORPO = [(-17.4, -13.2), (13.5, -1.2), (19.6, 7.9), (16.1, 17.9), (12.0, 21.7), (-17.4, 8.7), (-20.6, -0.7)]
CAS_CORTE = [(6.4, 7.3), (-12.5, 0.1), (-9.3, -8.1), (13.3, 0.5), (11.5, 5.1), (7.8, 3.7)]
CAS_TORRIONE = [(14.9, -5.0), (24.5, -1.2), (21.6, 6.5), (12.0, 2.7)]                        # sud-est, il più alto
CAS_BASTIONE = [(12.0, 21.7), (16.1, 17.9), (26.5, 22.8), (19.9, 39.3), (9.5, 29.9), (8.8, 28.9)]   # nord-est, sulla piazza
CAS_TONDA = (-23.0, 5.5)                                                                      # torre tonda, raggio 6 m
CAS_TERRAPIENO = [(-17.4, -13.2), (-11.8, -35.3), (-8.5, -33.8), (-7.3, -30.6), (-9.9, -21.7), (-5.0, -18.4), (-7.9, -9.6)]
CAS_FONDO = -6.0            # le mura scendono sotto terra: a ponente il terreno cala verso il mare

kit.COLORS.update({
    "cas_pietra": (0.70, 0.62, 0.47), "cas_scarpa": (0.60, 0.54, 0.42), "cas_chiara": (0.80, 0.72, 0.55),
    "cas_buio": (0.10, 0.09, 0.07), "cas_terra": (0.45, 0.43, 0.30),
})
kit.TILE.update({"cas_pietra": 2.4, "cas_scarpa": 2.4, "cas_chiara": 2.0, "cas_terra": 6.0})


def _merli(mat, poly, i, z, w=1.1, vuoto=0.8, h=0.9, sp=0.5):
    """merli lungo il lato i del poligono, a filo esterno."""
    hh = _lato(poly, i)
    n = max(1, int(2 * hh / (w + vuoto)))
    passo = 2 * hh / n
    for k in range(n):
        x0 = -hh + k * passo + vuoto / 2
        box(mat, x0, x0 + passo - vuoto, z, z + h, -sp, 0)


kit.COLORS.update({"cas_vetro": (0.93, 0.88, 0.62)})     # vetri accesi di lanterne e lampioni di Castro


def _raggiera(mat, x, z, r0, r1, n, w, d0, d1, t0=0.0, t1=2 * math.pi):
    """n tacche radiali (dentelli di una ghiera, ore di un orologio) tra i raggi r0 e r1."""
    for k in range(n):
        t = t0 + (t1 - t0) * (k + 0.5) / n
        c, s = math.cos(t), math.sin(t)
        prism(mat, [(x + c * r0 - s * w, z + s * r0 + c * w), (x + c * r1 - s * w, z + s * r1 + c * w),
                    (x + c * r1 + s * w, z + s * r1 - c * w), (x + c * r0 + s * w, z + s * r0 - c * w)], d0, d1)


def _lampione_tre_luci(x, y, h=4.3):
    """lampione di ghisa a tre lanterne delle piazze di Castro (x, y in pianta)."""
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    lathe("ferro", x, y, 0.0, [(0.0, 0.3), (0.25, 0.3), (0.4, 0.16), (1.0, 0.11), (1.1, 0.15), (1.2, 0.09), (h - 0.9, 0.06)], seg=8)
    box("ferro", x - 0.75, x + 0.75, h - 1.0, h - 0.93, y - 0.03, y + 0.03)
    for dx, zt in ((-0.75, h - 0.93), (0.75, h - 0.93), (0.0, h - 0.45)):
        if dx == 0.0:
            box("ferro", x - 0.03, x + 0.03, h - 0.95, zt, y - 0.03, y + 0.03)
        lathe("cas_vetro", x + dx, y, zt, [(0.0, 0.07), (0.38, 0.17)], seg=6)
        lathe("ferro", x + dx, y, zt + 0.38, [(0.0, 0.2), (0.14, 0.05), (0.24, 0.02)], seg=6)


def _panchina(x0, x1, d, mat="legno"):
    """panchina di doghe su due fianchi di ghisa, lungo il lato corrente, a distanza d dal muro."""
    for x in (x0 + 0.15, x1 - 0.15):
        box("ferro", x - 0.04, x + 0.04, 0.0, 0.8, d - 0.25, d + 0.25)
    box(mat, x0, x1, 0.4, 0.46, d - 0.22, d + 0.22)
    box(mat, x0, x1, 0.6, 0.85, d - 0.26, d - 0.21)


def castro_castello():
    C, S, K, BU = "cas_pietra", "cas_scarpa", "cas_chiara", "cas_buio"
    sol = _collisioni_inizio()
    GLOB = [0, 0, 1, 0, 0, 1]
    F = CAS_FONDO
    H, TETTO = 8.4, 7.6

    # 1. Corpo: cortine. Sud (portale) ed est (porta sulla piazza) dritte; nord e ovest con la scarpa e il cordone
    kit.frame[:] = GLOB
    t_c = 1 - 8.0 / math.dist(CAS_CORPO[0], CAS_CORPO[1])            # il portale è a 8 m dal torrione
    dt = 1.3 / math.dist(CAS_CORPO[0], CAS_CORPO[1])
    _anello(C, CAS_CORPO, 0, 0, F, H, dentro=-1.5, salta={1, 3, 4, 6}, buchi={0: [(t_c - dt, t_c + dt)]})
    _anello(S, CAS_CORPO, 0.9, 0.9, F, 0.0, dentro=-1.5, salta={0, 1, 2, 3, 5})
    _anello(S, CAS_CORPO, 0.9, 0.0, 0.0, 3.6, dentro=-1.5, salta={0, 1, 2, 3, 5})
    _anello(C, CAS_CORPO, 0, 0, 3.6, H, dentro=-1.5, salta={0, 1, 2, 3, 5})
    _anello(C, CAS_CORTE, 0, 0, 0, H - 0.3, dentro=0.6, salta={2})
    _tappo("basolato", poly_offset(CAS_CORPO, -0.6), [poly_offset(CAS_CORTE, 0.5)], TETTO - 0.3, TETTO)
    _tappo("basolato", poly_offset(CAS_CORTE, 0.1), [], -0.3, 0.06)
    sol(False)
    _anello(K, CAS_CORPO, 0.16, 0.16, 3.6, 3.9, dentro=-0.2, salta={0, 1, 2, 3, 5})
    for i in (0, 2, 4, 6):
        _merli(C, CAS_CORPO, i, H)

    # portale sulla cortina sud: arco, cornice di conci chiari, lunetta a sbarre, caditoia su tre mensole
    _lato(CAS_CORPO, 0)
    a, b = CAS_CORPO[0], CAS_CORPO[1]
    xp = _x_lato((a[0] + (b[0] - a[0]) * t_c, a[1] + (b[1] - a[1]) * t_c))
    sol(True)
    _arco_muro(C, xp, 2.6, 1.3, xp - 1.3, xp + 1.3, H, -1.5, 0)
    sol(False)
    arch_band(K, xp, 2.6, 1.55, 1.55, 0.25, -0.02, 0.1, 10)
    box(K, xp - 1.55, xp - 1.3, 0, 2.6, -0.02, 0.1)
    box(K, xp + 1.3, xp + 1.55, 0, 2.6, -0.02, 0.1)
    for k in range(-3, 4):
        hb = math.sqrt(max(0.0, 1.3 ** 2 - (k * 0.36) ** 2))
        box("ferro", xp + k * 0.36 - 0.03, xp + k * 0.36 + 0.03, 2.6, 2.6 + hb, -0.5, -0.44)
    box("ferro", xp - 1.3, xp + 1.3, 2.56, 2.66, -0.51, -0.43)
    for k in (-1, 0, 1):
        wedge(C, xp + k * 1.05 - 0.2, xp + k * 1.05 + 0.2, [(0.0, 4.7), (0.7, 5.6), (0.0, 5.6)])
    box(C, xp - 1.5, xp + 1.5, 5.6, 7.3, 0, 0.75)
    box(K, xp - 1.6, xp + 1.6, 7.3, 7.45, 0, 0.85)
    box(BU, xp - 0.35, xp + 0.35, 6.1, 6.9, 0.7, 0.78)

    # porta e finestre della cortina est, verso Piazza Perotti (ingresso del museo)
    he = _lato(CAS_CORPO, 2)
    _portone(-1.0, 0.8, 2.7, 0.0, True, K, "legno")
    for x, z in ((2.6, 2.2), (2.6, 5.2), (-1.0, 5.2), (-3.6, 5.2)):
        if abs(x) < he - 0.8:
            _finestra(x, z, z + 1.0, 0.4, 0.0, K, BU)

    # cortile: porte ad arco delle stanze a pianterreno e finestre del piano di sopra
    for i, xs in ((0, (-6.0, 0.0)), (1, (0.0,)), (3, (0.0,))):      # a destra del lato nord sale la scala
        hc = _lato(CAS_CORTE, i, interno=True)
        for x in xs:
            if abs(x) < hc - 1.2:
                _portone(x, 0.75, 2.5, 0.0, True, K, "legno")
                _finestra(x, 4.6, 5.7, 0.4, 0.0, K, BU)

    # 2. Torrione di sud-est: scarpa fino al toro, fusto, secondo cordone, beccatelli, parapetto merlato
    kit.frame[:] = GLOB
    T, TI = CAS_TORRIONE, poly_offset(CAS_TORRIONE, -0.9)
    sol(True)
    _anello(S, T, 0, 0, F, 0.0, dentro=-1.5)
    _anello(S, T, 0, -0.9, 0.0, 6.2, dentro=-1.6)
    _anello(C, T, -0.9, -0.9, 6.2, 12.7, dentro=-1.7)
    _tappo("basolato", poly_offset(T, -1.0), [], 13.2, 13.45)
    sol(False)
    _anello(K, T, -0.72, -0.72, 6.2, 6.5, dentro=-1.2)
    _anello(K, T, -0.78, -0.78, 11.9, 12.1, dentro=-1.2)
    _anello(C, T, -0.4, -0.4, 13.3, 14.4, dentro=-1.2)
    for i in range(4):
        hh = _lato(TI, i)
        n = int(2 * hh / 0.85)
        for k in range(n + 1):
            x = -hh + 2 * hh * k / n
            wedge(C, x - 0.16, x + 0.16, [(0.0, 12.5), (0.5, 13.3), (0.0, 13.3)])
        if i in (0, 1):                                  # una finestra ad arco per faccia, verso sud e verso est
            _finestra_arco(0.4, 8.6, 10.2, 0.45, 0.0, K, BU)
        box(BU, -0.3, 0.3, 7.0, 7.5, -0.05, 0.03)
    TP = poly_offset(T, -0.4)
    for i in range(4):
        _merli(C, TP, i, 14.4, w=1.0, vuoto=0.75, h=0.85, sp=0.45)

    # 3. Bastione di nord-est sulla piazza: scarpa, toro, muro liscio con due oculi, merli larghi e bassi
    kit.frame[:] = GLOB
    B, BI = CAS_BASTIONE, poly_offset(CAS_BASTIONE, -0.7)
    sol(True)
    _anello(S, B, 0, 0, F, 0.0, dentro=-1.5)
    _anello(S, B, 0, -0.7, 0.0, 4.2, dentro=-1.6)
    _anello(C, B, -0.7, -0.7, 4.2, 9.7, dentro=-1.7)
    _tappo("basolato", poly_offset(B, -0.9), [], 8.8, 9.05)
    sol(False)
    _anello(K, B, -0.54, -0.54, 4.2, 4.48, dentro=-1.2)
    for i in (1, 2, 3):
        _merli(C, BI, i, 9.7, w=2.3, vuoto=0.9, h=0.75, sp=0.6)
    hb = _lato(BI, 2)                                    # faccia verso la piazza
    disc(BU, -hb * 0.3, 7.6, 0.5, -0.05, 0.03, 12)
    disc(BU, hb * 0.35, 5.6, 0.45, -0.05, 0.03, 12)
    _finestra(hb * 0.05, 6.0, 6.9, 0.35, 0.0, K, BU)

    # 4. Torre tonda di ponente: scarpa, toro, fusto, beccatelli, corona merlata
    kit.frame[:] = GLOB
    cx, cy = CAS_TONDA
    sol(True)
    lathe(S, cx, cy, F, [(0.0, 6.7), (6.0, 6.5), (11.0, 5.5)], seg=20)
    lathe(C, cx, cy, 5.0, [(0.0, 5.5), (4.5, 5.45), (5.2, 5.95), (6.4, 5.95), (6.4, 5.3), (5.6, 5.3)], seg=20)
    sol(False)
    lathe(K, cx, cy, 5.0, [(0.0, 5.5), (0.08, 5.72), (0.3, 5.74), (0.4, 5.5)], seg=20)
    for j in range(20):
        t = 2 * math.pi * (j + 0.5) / 20
        kit.frame[:] = [cx, cy, -math.sin(t), math.cos(t), math.cos(t), math.sin(t)]
        box(C, -0.55, 0.55, 11.4, 12.2, 5.4, 5.9)
        box(BU, -0.12, 0.12, 9.6, 10.0, 5.9, 5.97)
    for t, z in ((math.radians(200), 7.2), (math.radians(110), 7.2), (math.radians(290), 7.2)):
        kit.frame[:] = [cx, cy, -math.sin(t), math.cos(t), math.cos(t), math.sin(t)]
        box(BU, -0.3, 0.3, z, z + 0.7, 5.4, 5.5)

    # 5. Terrapieno a sud (protegge Porta Terra): muro basso, cimasa chiara, piano di terra battuta
    kit.frame[:] = GLOB
    sol(True)
    _anello(S, CAS_TERRAPIENO, 0, 0, F, 3.0, dentro=-0.7, salta={6})
    _tappo("cas_terra", poly_offset(CAS_TERRAPIENO, -0.5), [], 1.9, 2.1)
    sol(False)
    _anello(K, CAS_TERRAPIENO, 0.06, 0.06, 3.0, 3.14, dentro=-0.76, salta={6})

    # 6. Dettagli: cordone sotto i merli, finestre e cannoniere, beccatelli della torre tonda, stemma e lanterne
    #    al portale, pozzo e scala di pietra nel cortile, asta della bandiera sul torrione
    kit.frame[:] = GLOB
    _anello(K, CAS_CORPO, 0.07, 0.07, H - 0.3, H - 0.14, dentro=-0.1, salta={1, 3, 5})
    hn = _lato(CAS_CORPO, 4)                              # cortina nord: finestre ad arco e cannoniere
    for x in (-hn * 0.55, -hn * 0.15, hn * 0.25):
        _finestra_arco(x, 5.2, 6.6, 0.4, 0.0, K, BU)
    for x in (-hn * 0.7, 0.0, hn * 0.6):
        box(BU, x - 0.3, x + 0.3, 1.2, 1.6, 0.45, 0.62)
    ho = _lato(CAS_CORPO, 6)                              # cortina ovest: la stanza di ponente guarda il mare
    for x in (-ho * 0.4, ho * 0.3):
        _finestra_arco(x, 5.0, 6.4, 0.4, 0.0, K, BU)
    _lato(CAS_CORPO, 0)                                   # portale: stemma, lanterne, soglia
    box(K, xp - 0.45, xp + 0.45, 4.0, 4.55, 0.0, 0.1)
    box(C, xp - 0.3, xp + 0.3, 4.1, 4.45, 0.1, 0.14)
    box("basolato", xp - 1.6, xp + 1.6, 0.0, 0.1, -1.6, 0.6)
    for sg in (-1, 1):
        box("ferro", xp + sg * 2.1 - 0.03, xp + sg * 2.1 + 0.03, 2.9, 2.96, 0.0, 0.4)
        box("cas_vetro", xp + sg * 2.1 - 0.11, xp + sg * 2.1 + 0.11, 2.55, 2.9, 0.26, 0.48)
        box("ferro", xp + sg * 2.1 - 0.14, xp + sg * 2.1 + 0.14, 2.9, 2.98, 0.23, 0.51)
    for i in (0, 1, 3):                                   # bastione: cannoniere strombate e doccioni
        hb2 = _lato(BI, i)
        box(BU, -0.45, 0.45, 5.0, 5.5, -0.05, 0.03)
        box(K, -0.6, 0.6, 4.86, 5.0, 0.0, 0.06)
        for x in (-hb2 * 0.6, hb2 * 0.6):
            box(K, x - 0.1, x + 0.1, 8.7, 8.86, 0.0, 0.5)
    for j in range(20):                                   # torre tonda: beccatelli a mensola sotto la corona
        t = 2 * math.pi * j / 20
        kit.frame[:] = [cx, cy, -math.sin(t), math.cos(t), math.cos(t), math.sin(t)]
        wedge(C, -0.2, 0.2, [(5.4, 9.3), (5.95, 10.15), (5.4, 10.15)])
    kit.frame[:] = GLOB
    lathe(K, cx, cy, 9.15, [(0.0, 5.45), (0.06, 5.56), (0.16, 5.56), (0.22, 5.45)], seg=20)
    hc = _lato(CAS_CORTE, 0, interno=True)                # cortile: scala di pietra lungo il lato nord, pozzo
    sol(True)
    for k in range(14):
        box(C, hc - 1.0 - (k + 1) * 0.42, hc - 1.0 - k * 0.42, 0.0, (k + 1) * 0.52, 0.0, 1.3)
    box(C, hc - 1.0, hc - 0.1, 0.0, 14 * 0.52, 0.0, 1.3)
    sol(False)
    kit.frame[:] = GLOB
    sol(True)
    lathe(K, -3.0, -3.0, 0.0, [(0.0, 0.95), (0.12, 0.95), (0.12, 0.85), (0.85, 0.85), (0.85, 0.95), (0.98, 0.95), (0.98, 0.6), (0.4, 0.6)], seg=10)
    sol(False)
    for sg in (-1, 1):
        box("ferro", -3.0 + sg * 0.8 - 0.03, -3.0 + sg * 0.8 + 0.03, 0.98, 2.3, -3.03, -2.97)
    box("ferro", -3.83, -2.17, 2.3, 2.36, -3.03, -2.97)
    sol(True)
    slab(C, [(10.4, 21.0), (13.6, 22.5), (14.6, 20.0), (11.4, 18.6)], F, H)      # chiude l'attacco tra cortina nord e bastione
    sol(False)
    tc = (sum(q[0] for q in CAS_TORRIONE) / 4, sum(q[1] for q in CAS_TORRIONE) / 4)
    lathe("ferro", tc[0], tc[1], 13.45, [(0.0, 0.06), (5.0, 0.03)], seg=6)
    lathe(K, tc[0], tc[1], 13.45, [(0.0, 0.3), (0.3, 0.3)], seg=8)

    ob = kit.build("castro_castello")
    _collisioni_fine("castro_castello_collisioni")
    spec = {"cas_pietra": ("conci", 256, 10, 4, 0.09, 0.80, 0.12), "cas_scarpa": ("conci", 256, 10, 4, 0.10, 0.76, 0.18),
            "cas_chiara": ("conci", 256, 8, 3, 0.04, 0.90, 0.05), "cas_terra": ("rumore", 256, 0.08, 0.05)}
    for nome, img in _pietre_texture("castro_", 1572, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

# ---- 6. Cattedrale dell'Annunziata, Castro ---------------------------------------------
# Pianta da OpenStreetMap (way 399072300), ruotata di 8° rispetto al nord: qui u = lungo la navata verso est,
# v = verso Piazza Vittoria (nord). Alzati dalle foto di Wikimedia Commons (categoria "Santissima Annunziata (Castro)"):
# fianco nord col transetto a capanna (rosone, archetti ciechi, monofora, portalino con lunetta), portico con terrazza,
# torre dell'orologio; facciata a ovest intonacata col rosone e il campanile a due fornici accanto.
CAT_ROT = math.radians(8.0)
kit.COLORS.update({
    "cat_pietra": (0.80, 0.74, 0.62), "cat_antica": (0.69, 0.64, 0.54), "cat_chiara": (0.89, 0.84, 0.73),
    "cat_intonaco": (0.86, 0.80, 0.70), "cat_buio": (0.09, 0.08, 0.07), "cat_legno": (0.20, 0.12, 0.08),
    "cat_bronzo": (0.25, 0.20, 0.12),
})
kit.TILE.update({"cat_pietra": 2.4, "cat_antica": 2.4, "cat_chiara": 2.0, "cat_intonaco": 5.0})


def _cat_w(u, v):
    c, s = math.cos(CAT_ROT), math.sin(CAT_ROT)
    return (u * c - v * s, u * s + v * c)


def _cat_fr(a, b):
    """facciata dal punto a al punto b (in u, v): il fuori resta a destra."""
    return kit.set_frame(_cat_w(*a), _cat_w(*b))


def _cat_blocco(mat, u0, u1, v0, v1, z0, z1):
    slab(mat, [_cat_w(u0, v0), _cat_w(u1, v0), _cat_w(u1, v1), _cat_w(u0, v1)], z0, z1)


def _rosone(x, z, r, K, BU, raggi=10):
    disc(BU, x, z, r, -0.05, 0.03, 16)
    arch_band(K, x, z, r + 0.28, r + 0.28, 0.28, -0.02, 0.14, 20, 0.0, 2 * math.pi)
    disc(K, x, z, r * 0.2, 0.0, 0.1, 8)
    for k in range(raggi):
        t = 2 * math.pi * k / raggi
        c, s, w = math.cos(t), math.sin(t), 0.045
        prism(K, [(x + c * r * 0.2 - s * w, z + s * r * 0.2 + c * w), (x + c * r - s * w, z + s * r + c * w),
                  (x + c * r + s * w, z + s * r - c * w), (x + c * r * 0.2 + s * w, z + s * r * 0.2 - c * w)], 0.0, 0.08)


def _archetti(K, x0, x1, z, n, sp=0.1):
    """fila di archetti ciechi su mensoline, tra x0 e x1, con l'imposta a quota z."""
    a = (x1 - x0) / n / 2
    for k in range(n):
        xc = x0 + a * (2 * k + 1)
        arch_band(K, xc, z, a, a, 0.12, 0.0, sp, 6)
    for k in range(n + 1):
        box(K, x0 + 2 * a * k - 0.09, x0 + 2 * a * k + 0.09, z - 0.3, z, 0.0, sp + 0.04)


def castro_cattedrale():
    C, A, K, I, BU, LE = "cat_pietra", "cat_antica", "cat_chiara", "cat_intonaco", "cat_buio", "cat_legno"
    U0, U1, VS, VN = -17.4, 17.5, -8.0, 4.5             # navata
    TU0, TU1, TV = -0.8, 10.8, 8.0                       # transetto, sporge verso la piazza
    # 1. Volumi
    _cat_blocco(A, U0, U1, VS, VN, -0.5, 10.0)                                     # navata
    _cat_blocco(A, TU1, 21.4, VS, 6.8, -0.5, 9.0)                                  # corpo a est
    _cat_blocco(K, U0 - 0.12, U1 + 0.12, VS - 0.12, VN + 0.12, 10.0, 10.22)        # cornice della navata
    hT = _cat_fr((TU1, TV), (TU0, TV))                                             # transetto a capanna
    prism(C, [(-hT, -0.5), (hT, -0.5), (hT, 11.0), (0, 13.2), (-hT, 11.0)], -(TV - VS), 0.0)
    for sg in (-1, 1):                                                              # falde, appena sporgenti
        prism(K, [(sg * (hT + 0.25), 10.92), (0, 13.22), (0, 13.42), (sg * (hT + 0.25), 11.12)], -(TV - VS) - 0.1, 0.22)

    # 2. Fronte del transetto su Piazza Vittoria
    box(C, -hT, -hT + 0.7, 0, 11.0, 0.0, 0.18)                                      # lesene d'angolo
    box(C, hT - 0.7, hT, 0, 11.0, 0.0, 0.18)
    _rosone(0.0, 9.3, 1.05, K, BU)
    box(K, -hT + 0.7, hT - 0.7, 7.3, 7.46, 0.0, 0.14)                               # cornice sotto il rosone
    _archetti(K, -hT + 0.7, -1.1, 6.6, 4)
    _archetti(K, 1.1, hT - 0.7, 6.6, 4)
    box(BU, -0.28, 0.28, 3.6, 6.3, -0.05, 0.03)                                     # monofora tra due colonnine
    half_disc(BU, 0.0, 6.3, 0.28, -0.05, 0.03, 8)
    for sg in (-1, 1):
        box(K, sg * 0.62 - 0.1, sg * 0.62 + 0.1, 3.3, 6.3, 0.0, 0.16)
        box(K, sg * 0.95 - 0.08, sg * 0.95 + 0.08, 3.3, 6.3, 0.0, 0.1)
    arch_band(K, 0.0, 6.3, 0.72, 0.72, 0.2, 0.0, 0.18, 10)
    arch_band(K, 0.0, 6.3, 1.03, 1.03, 0.16, 0.0, 0.1, 10)
    box(K, -1.1, 1.1, 3.14, 3.3, 0.0, 0.2)
    xp = 2.6                                                                        # portalino con architrave e lunetta
    box(LE, xp - 0.65, xp + 0.65, 0.0, 2.3, -0.05, 0.04)
    box(K, xp - 0.9, xp - 0.65, 0.0, 2.3, 0.0, 0.14)
    box(K, xp + 0.65, xp + 0.9, 0.0, 2.3, 0.0, 0.14)
    box(K, xp - 1.15, xp + 1.15, 2.3, 2.62, 0.0, 0.22)
    half_disc(C, xp, 2.62, 1.0, 0.0, 0.05, 10)
    arch_band(K, xp, 2.62, 1.22, 1.22, 0.22, 0.0, 0.16, 10)
    box(K, xp - 0.3, xp + 0.3, 2.85, 3.3, 0.05, 0.1)                                # lapide con lo stemma

    # 3. Portico con terrazza tra il transetto e la torre: un arco grande e uno piccolo
    PU0, PV = -10.6, 7.6
    hP = _cat_fr((TU0, PV), (PU0, PV))
    zP = 4.9
    for xc, r, zs, x0, x1 in ((1.5, 1.9, 2.2, -0.6, hP), (-2.1, 0.9, 2.3, -hP, -0.6)):
        _arco_muro(C, xc, zs, r, x0, x1, zP, -0.5, 0.0)
        box(C, x0, xc - r, 0.0, zs, -0.5, 0.0)
        box(C, xc + r, x1, 0.0, zs, -0.5, 0.0)
        arch_band(K, xc, zs, r + 0.18, r + 0.18, 0.18, 0.0, 0.08, 10)
    _cat_blocco("basolato", PU0, TU0, VN, PV, zP, zP + 0.25)
    _cat_blocco("basolato", PU0, TU0, VN, PV, -0.3, 0.05)
    hP = _cat_fr((TU0, PV), (PU0, PV))
    box(K, -hP, hP, zP + 0.25, zP + 0.4, -0.35, 0.1)
    for k in range(int(2 * hP / 0.45) + 1):                                         # balaustra della terrazza
        x = -hP + 0.2 + k * 0.45
        box(K, x - 0.07, x + 0.07, zP + 0.4, zP + 1.05, -0.2, -0.06)
    box(K, -hP, hP, zP + 1.05, zP + 1.2, -0.3, 0.04)
    hN = _cat_fr((TU0, VN), (PU0, VN))                                              # muro della navata dietro il portico
    _portone(1.5, 0.8, 2.9, 0.0, True, K, LE)
    for x in (-2.5, 2.5):
        box(BU, x - 0.3, x + 0.3, 7.2, 8.4, -0.05, 0.03)

    # 4. Torre dell'orologio (campanile): fusto liscio, fornici delle campane a ovest, cornice e campanella in cima
    TW0, TW1, TVS, TVN = -15.4, -10.6, 2.9, 7.5
    _cat_blocco(C, TW0, TW1, TVS, TVN, -0.5, 16.0)
    _cat_blocco(K, TW0 - 0.2, TW1 + 0.2, TVS - 0.2, TVN + 0.2, 16.0, 16.3)
    _cat_blocco(C, TW0 + 0.15, TW1 - 0.15, TVS + 0.15, TVN - 0.15, 16.3, 16.7)
    _cat_blocco(C, -13.5, -12.3, 4.9, 5.7, 16.7, 18.1)
    _cat_blocco(K, -13.65, -12.15, 4.75, 5.85, 18.1, 18.25)
    for a, b, orologio in (((TW1, TVN), (TW0, TVN), True), ((TW0, TVN), (TW0, TVS), False),
                           ((TW0, TVS), (TW1, TVS), False), ((TW1, TVS), (TW1, TVN), True)):
        h = _cat_fr(a, b)
        box(K, -h, h, 11.3, 11.45, 0.0, 0.1)
        if orologio:
            disc(K, 0.0, 14.3, 0.62, 0.0, 0.07, 16)
            disc(I, 0.0, 14.3, 0.5, 0.05, 0.1, 16)
            box(BU, -0.03, 0.03, 14.3, 14.7, 0.1, 0.12)
            box(BU, 0.0, 0.3, 14.27, 14.33, 0.1, 0.12)
            for x in (-0.6, 0.6):
                box(BU, x - 0.2, x + 0.2, 12.1, 12.7, -0.05, 0.03)
        else:                                                                       # due fornici con le campane
            for x in (-0.85, 0.85):
                box(BU, x - 0.48, x + 0.48, 12.3, 14.2, -0.05, 0.03)
                half_disc(BU, x, 14.2, 0.48, -0.05, 0.03, 8)
                arch_band(K, x, 14.2, 0.6, 0.6, 0.12, 0.0, 0.08, 8)
                lathe("cat_bronzo", x, 0.12, 12.7, [(0.0, 0.34), (0.15, 0.3), (0.7, 0.16), (0.85, 0.05)], seg=8)

    # 5. Facciata a ovest: campo intonacato tra due lesene di pietra, rosone, archetti a salire, portale, croce
    hF = _cat_fr((U0, VN - 1.2), (U0, VS))
    box(C, -hF, -hF + 1.3, 0.0, 10.6, 0.0, 0.35)
    box(C, hF - 1.3, hF, 0.0, 10.6, 0.0, 0.35)
    prism(I, [(-hF + 1.3, 0.0), (hF - 1.3, 0.0), (hF - 1.3, 10.3), (0.0, 11.2), (-hF + 1.3, 10.3)], 0.0, 0.12)
    prism(C, [(-hF, 10.0), (hF, 10.0), (hF, 10.6), (0.0, 11.5), (-hF, 10.6)], -0.6, 0.0)
    kit.frame[0] += kit.frame[4] * 0.12
    kit.frame[1] += kit.frame[5] * 0.12
    _archetti(K, -hF + 1.3, -0.9, 8.3, 4, sp=0.1)
    _archetti(K, 0.9, hF - 1.3, 8.3, 4, sp=0.1)
    arch_band(K, 0.0, 8.5, 0.9, 0.9, 0.14, 0.0, 0.1, 8)
    _rosone(0.0, 6.4, 0.85, K, BU, raggi=8)
    _portone(0.0, 1.0, 3.9, 0.0, True, K, LE)
    box(K, -0.06, 0.06, 11.4, 12.2, -0.42, -0.32)
    box(K, -0.28, 0.28, 11.85, 11.97, -0.42, -0.32)

    # 6. Fianco sud e corpo a est: monofore e contrafforti
    hS = _cat_fr((U0, VS), (U1, VS))
    for k in range(5):
        x = -hS + 4.0 + k * 6.6
        box(C, x - 0.5, x + 0.5, 0.0, 7.5, 0.0, 0.45)
        box(BU, x + 2.9, x + 3.5, 6.6, 8.2, -0.05, 0.03)
    hE = _cat_fr((21.4, VS), (21.4, 6.8))
    _archetti(K, -hE + 0.6, hE - 0.6, 6.4, 8)
    for x in (-2.4, 2.4):
        box(BU, x - 0.25, x + 0.25, 4.2, 5.8, -0.05, 0.03)
        arch_band(K, x, 5.8, 0.45, 0.45, 0.16, 0.0, 0.1, 8)
        _portone(x, 0.7, 2.6, 0.0, True, K, LE)

    # 7. Dettagli. Transetto: ghiera a dentelli del rosone su due mensole, lobi, dentelli della cornice, zoccolo, croce
    hT = _cat_fr((TU1, TV), (TU0, TV))
    arch_band(K, 0.0, 9.3, 1.78, 1.78, 0.16, 0.0, 0.24, 16, -0.3, math.pi + 0.3)
    _raggiera(K, 0.0, 9.3, 1.42, 1.62, 22, 0.05, 0.0, 0.2, -0.3, math.pi + 0.3)
    for sg in (-1, 1):
        box(K, sg * 1.62 - 0.14, sg * 1.62 + 0.14, 8.55, 8.8, 0.0, 0.26)
    for k in range(12):
        t = 2 * math.pi * k / 12
        disc(K, 1.02 * math.cos(t), 9.3 + 1.02 * math.sin(t), 0.15, 0.0, 0.1, 6)
    for k in range(30):
        x = -hT + 0.85 + k * (2 * hT - 1.7) / 29
        box(K, x - 0.06, x + 0.06, 7.16, 7.3, 0.0, 0.1)
    box(C, -hT, hT, 0.0, 0.55, 0.0, 0.28)
    box(K, -hT, hT, 0.55, 0.63, 0.0, 0.32)
    box(K, -0.07, 0.07, 13.3, 14.1, -0.3, -0.16)
    box(K, -0.3, 0.3, 13.75, 13.87, -0.3, -0.16)
    for k in range(9):                                   # dentelli dell'architrave del portalino
        box(K, xp - 1.0 + k * 0.25 - 0.05, xp - 1.0 + k * 0.25 + 0.05, 2.2, 2.3, 0.0, 0.2)
    box("basolato", xp - 1.3, xp + 1.3, 0.0, 0.14, 0.0, 0.7)
    _panchina(-3.4, -1.6, 2.2)

    # navata sopra il portico: fascia, pluviali, porta sulla terrazza, doccioni
    hN = _cat_fr((TU0, VN), (PU0, VN))
    box(K, -hN, hN, 8.9, 9.02, 0.0, 0.08)
    for x in (-3.6, 0.2, 3.9):
        box("ferro", x - 0.06, x + 0.06, zP + 0.25, 10.0, 0.02, 0.14)
        box(K, x - 0.1, x + 0.1, 9.75, 9.9, 0.0, 0.55)
    box(LE, -1.1, -0.3, zP + 0.25, zP + 2.2, -0.05, 0.04)
    box(K, -1.25, -0.15, zP + 2.2, zP + 2.36, 0.0, 0.1)
    _portone(-2.1, 0.6, 2.4, 0.0, True, K, LE)           # seconda porta in fondo al portico
    hP = _cat_fr((TU0, PV), (PU0, PV))                   # imposte e chiavi degli archi, gradino
    for xc, r, zs in ((1.5, 1.9, 2.2), (-2.1, 0.9, 2.3)):
        for sg in (-1, 1):
            box(K, xc + sg * r - 0.2, xc + sg * r + 0.2, zs - 0.16, zs, -0.5, 0.1)
        box(K, xc - 0.14, xc + 0.14, zs + r - 0.05, zs + r + 0.34, 0.0, 0.12)
    box("basolato", -hP, hP, 0.0, 0.12, 0.0, 0.5)

    # torre: cantonali, cornici a gradini, ore dell'orologio, fornice e campanella in cima, scarpa a ovest
    for a, b, orologio in (((TW1, TVN), (TW0, TVN), True), ((TW0, TVN), (TW0, TVS), False),
                           ((TW0, TVS), (TW1, TVS), False), ((TW1, TVS), (TW1, TVN), True)):
        h = _cat_fr(a, b)
        for k in range(16):
            w = 0.55 if k % 2 else 0.32
            box(K, -h, -h + w, k + 0.05, k + 0.5, 0.0, 0.035)
            box(K, h - w, h, k + 0.05, k + 0.5, 0.0, 0.035)
        box(K, -h - 0.08, h + 0.08, 15.82, 16.0, 0.0, 0.1)
        if orologio:
            _raggiera(BU, 0.0, 14.3, 0.38, 0.47, 12, 0.02, 0.1, 0.12)
    h = _cat_fr((TW0, TVN), (TW0, TVS))
    wedge(C, -h, h, [(0.0, -0.5), (1.3, -0.5), (0.0, 6.0)])
    for a, b in (((-12.3, 5.7), (-13.5, 5.7)), ((-13.5, 4.9), (-12.3, 4.9))):
        h = _cat_fr(a, b)
        box(BU, -0.28, 0.28, 17.0, 17.7, -0.05, 0.03)
        half_disc(BU, 0.0, 17.7, 0.28, -0.05, 0.03, 6)

    # facciata: gradini, stipiti e lunetta del portale, zoccolo, contrafforte a scarpa, vasi
    hF = _cat_fr((U0, VN - 1.2), (U0, VS))
    box("basolato", -2.2, 2.2, 0.0, 0.16, 0.0, 1.5)
    box("basolato", -1.8, 1.8, 0.16, 0.32, 0.0, 1.0)
    box(C, -hF + 1.3, hF - 1.3, 0.0, 0.6, 0.0, 0.2)
    wedge(C, hF - 1.3, hF, [(0.35, 0.0), (1.5, 0.0), (0.35, 5.5)])
    for x in (-2.4, 2.4):
        cyl("cor_cotto", x, 0.8, 0.32, 0.75, 0.2, 0.3, seg=8)
        ball("cor_verde", x, 1.1, 0.8, 0.38, seg=6)

    # Piazza Vittoria: due lampioni a tre luci
    for u, v in ((5.0, 11.8), (-8.5, 12.0)):
        _lampione_tre_luci(*_cat_w(u, v))

    ob = kit.build("castro_cattedrale")
    spec = {"cat_pietra": ("conci", 256, 10, 4, 0.05, 0.86, 0.06), "cat_antica": ("conci", 256, 10, 4, 0.09, 0.80, 0.14),
            "cat_chiara": ("conci", 256, 8, 3, 0.03, 0.92, 0.04), "cat_intonaco": ("rumore", 256, 0.05, 0.01)}
    for nome, img in _pietre_texture("castro_cat_", 1171, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

# ---- 7. Torre Capanne e mura di Castro ---------------------------------------------------
# Torrione quadrato della cinta (OSM way 515497648) sopra il Sentiero delle Mura Aragonesi, lato mare del borgo.
# Metri dal punto del luogo: x = est, y = nord. Dalle foto di Wikimedia Commons ("Torrione di Castro"):
# torre di pietra grezza con finestre ad arco a grata, muri di pietrame curvi ai lati della salita, lampioni;
# a nord i blocchi squadrati delle mura messapiche (sito archeologico Capanne).
TOR_PIANTA = [(-5.1, -2.7), (1.7, -3.3), (2.2, 3.1), (-4.5, 3.6)]
TOR_PARAPETTO = [(2.9, -16.0), (4.8, -12.4), (6.4, -9.7), (6.8, -7.7), (6.9, -4.2), (7.0, -1.3), (7.4, 3.5), (8.1, 15.1)]
TOR_SOSTEGNO = [(1.2, -13.0), (2.9, -9.0), (3.6, -5.5), (3.9, -1.5), (3.9, 2.5), (3.3, 6.0), (2.0, 8.5)]
kit.COLORS.update({
    "cto_grezza": (0.62, 0.59, 0.52), "cto_conci": (0.72, 0.68, 0.59), "cto_chiara": (0.84, 0.80, 0.70),
    "cto_buio": (0.08, 0.08, 0.08),
    "cto_palo": (0.16, 0.22, 0.36), "cto_messapi": (0.78, 0.72, 0.60),
})
kit.TILE.update({"cto_grezza": 3.0, "cto_conci": 2.4, "cto_chiara": 2.0, "cto_messapi": 3.0})


def _muro_grezzo(mat, pts, h, sp=0.7, z0=-4.0, cimasa=None):
    """muro di pietrame lungo la spezzata, alto h, con la cima un po' mossa."""
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        hh = kit.set_frame(a, b)
        dz = 0.18 * math.sin(i * 2.3)
        box(mat, -hh - 0.2, hh + 0.2, z0, h + dz, -sp / 2, sp / 2)
        if cimasa:
            box(cimasa, -hh - 0.2, hh + 0.2, h + dz, h + dz + 0.12, -sp / 2 - 0.05, sp / 2 + 0.05)


def _lampione_lanterna(x, y, h=3.6, mat="cto_palo"):
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    lathe(mat, x, y, 0.0, [(0.0, 0.14), (0.9, 0.09), (1.0, 0.12), (1.1, 0.06), (h - 0.6, 0.05)], seg=8)
    lathe("cas_vetro", x, y, h - 0.6, [(0.0, 0.1), (0.5, 0.24)], seg=4)
    lathe(mat, x, y, h - 0.1, [(0.0, 0.3), (0.2, 0.08), (0.32, 0.03)], seg=4)


def castro_torrione():
    G, C, K, BU = "cto_grezza", "cto_conci", "cto_chiara", "cto_buio"
    GLOB = [0, 0, 1, 0, 0, 1]
    T = TOR_PIANTA
    # 1. Torre: base di pietrame leggermente a scarpa, fusto di conci, cima sbrecciata con un merlo d'angolo
    kit.frame[:] = GLOB
    _anello(G, T, 0.5, 0.5, -6.0, 0.0, dentro=-1.2)
    _anello(G, T, 0.5, 0.0, 0.0, 5.0, dentro=-1.2)
    _anello(C, T, 0.0, 0.0, 5.0, 11.6, dentro=-1.2)
    _anello(K, T, 0.07, 0.07, 10.4, 10.55, dentro=-0.2)
    _tappo("basolato", poly_offset(T, -1.0), [], 10.6, 10.85)
    for i, tratti in ((0, ((-1.0, -0.2, 0.9), (0.35, 0.9, 0.4))), (1, ((-1.0, -0.55, 1.1), (0.1, 0.8, 0.5))),
                      (2, ((-0.9, 0.0, 0.6),)), (3, ((-0.3, 0.6, 0.7),))):
        hh = _lato(T, i)
        for f0, f1, alt in tratti:                         # quel che resta del parapetto
            box(C, hh * f0, hh * f1, 11.6, 11.6 + alt, -0.5, 0.0)
    he = _lato(T, 1)                                      # faccia est, verso il mare: le tre finestre delle foto
    for x, z0, z1, hw in ((-0.9, 5.6, 7.3, 0.6), (0.9, 8.6, 9.8, 0.38), (1.3, 5.9, 6.9, 0.33)):
        box(BU, x - hw, x + hw, z0, z1, -0.05, 0.03)
        half_disc(BU, x, z1, hw, -0.05, 0.03, 8)
        arch_band(K, x, z1, hw + 0.14, hw + 0.14, 0.14, 0.0, 0.06, 8)
        box(K, x - hw - 0.14, x + hw + 0.14, z0 - 0.12, z0, 0.0, 0.1)
        n = max(2, int(hw / 0.16))
        for k in range(-n + 1, n):                         # grata
            box("ferro", x + k * hw / n - 0.015, x + k * hw / n + 0.015, z0, z1 + hw * 0.8, 0.03, 0.06)
        for k in range(1, 4):
            box("ferro", x - hw, x + hw, z0 + (z1 - z0) * k / 4 - 0.015, z0 + (z1 - z0) * k / 4 + 0.015, 0.03, 0.06)
    box(BU, -1.6, -1.1, 2.6, 3.3, 0.2, 0.3)
    for x in (-he * 0.1, he * 0.5):                       # pluviali
        box("ferro", x - 0.05, x + 0.05, 4.0, 10.4, 0.02, 0.12)
    hs = _lato(T, 0)                                      # faccia sud: una finestra alta e la porta murata
    box(BU, -0.35, 0.35, 8.4, 9.5, -0.05, 0.03)
    half_disc(BU, 0.0, 9.5, 0.35, -0.05, 0.03, 8)
    arch_band(K, 0.0, 9.5, 0.5, 0.5, 0.15, 0.0, 0.06, 8)
    hw_ = _lato(T, 3)                                     # faccia ovest, verso il paese: porta
    _portone(0.0, 0.7, 2.6, 0.5, True, K, "legno")
    for i in range(4):                                    # cantonali di conci chiari
        hh = _lato(T, i)
        for k in range(6):
            w = 0.6 if k % 2 else 0.38
            box(K, -hh, -hh + w, 5.2 + k * 1.0, 5.65 + k * 1.0, 0.0, 0.03)
            box(K, hh - w, hh, 5.2 + k * 1.0, 5.65 + k * 1.0, 0.0, 0.03)

    # 2. Muri di pietrame: sostegno sotto la torre (col terrazzo), parapetto verso il mare lungo il sentiero
    _muro_grezzo(G, TOR_SOSTEGNO, 2.6, sp=0.9)
    _muro_grezzo(G, TOR_PARAPETTO, 1.9, sp=0.7, cimasa=C)
    kit.frame[:] = GLOB
    slab("cas_terra", [(1.7, -9.0), (3.2, -9.0), (3.6, -1.5), (3.5, 5.8), (2.0, 8.0), (2.2, 3.1), (1.7, -3.3)], -1.0, 2.45)
    for k in range(7):                                    # gradoni della salita, tra il sostegno e il parapetto
        y = -8.0 + k * 2.6
        slab("basolato", [(4.2, y), (6.6, y + 0.1), (6.6, y + 0.55), (4.2, y + 0.45)], -1.0, 0.14)

    # 4. Lampioni del sentiero e blocchi delle mura messapiche a nord
    _lampione_lanterna(6.2, -2.6)
    _lampione_lanterna(6.6, 10.5)
    kit.frame[:] = GLOB
    for k, (x, y, lx, ly, hz, rot) in enumerate(((-3.6, 7.2, 1.6, 0.8, 0.75, 4), (-1.9, 7.3, 1.5, 0.8, 0.7, -3), (-0.3, 7.5, 1.4, 0.8, 0.8, 6),
                                                 (-2.8, 7.25, 1.5, 0.75, 0.65, 2), (-1.1, 7.4, 1.6, 0.75, 0.6, -5),
                                                 (-4.4, 9.6, 1.4, 0.8, 0.7, 12), (-3.9, 11.4, 1.5, 0.8, 0.72, 18), (-3.2, 13.2, 1.3, 0.8, 0.6, 25))):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        z0 = 0.72 if k in (3, 4) else -0.6
        slab("cto_messapi", [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in
                             ((-lx / 2, -ly / 2), (lx / 2, -ly / 2), (lx / 2, ly / 2), (-lx / 2, ly / 2))], z0, z0 + hz + (0.6 if z0 < 0 else 0.0))
    box("ferro", 0.9, 0.95, 0.0, 1.3, 9.0, 9.05)          # leggio del sito archeologico
    box("cto_chiara", 0.6, 1.25, 1.0, 1.45, 8.96, 9.0)

    # 5. Vasi di terracotta con le gazanie sul terrazzo sotto la torre (Poly Haven, CC0)
    for k, (x, y, s) in enumerate(((2.75, -8.2, 2.3), (2.6, -6.6, 2.0), (2.75, -4.9, 2.4), (3.0, -1.4, 2.1), (2.95, 0.4, 2.4),
                                   (2.9, 2.2, 2.0), (3.0, 4.6, 2.3))):
        COR_ARREDI.append(("planter_pot_clay", 260, x, y, 2.45, k * 1.3, s, s, None))
        COR_ARREDI.append(("flower_gazania", 520, x, y, 2.45 + 0.19 * s, k * 2.1, s * 0.95, s * 0.95, "gazania_" + "hgf"[k % 3]))

    ob = kit.build("castro_torrione")
    _posa_arredi()
    spec = {"cto_grezza": ("conci", 256, 7, 3, 0.16, 0.66, 0.22), "cto_conci": ("conci", 256, 10, 4, 0.08, 0.80, 0.12),
            "cto_chiara": ("conci", 256, 8, 3, 0.03, 0.92, 0.04), "cto_messapi": ("conci", 256, 4, 2, 0.06, 0.80, 0.10)}
    for nome, img in _pietre_texture("castro_tor_", 1480, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Castro Marina, porto vecchio ---------------------------------------------------
# Origine = colonna in mezzo allo scalo (OSM nodo "tower:type=monument"), coordinate paese (110, -214).
# Il muro con gli archi dei depositi dei pescatori segue il muro di sostegno OSM 341131120 e guarda la caletta a ovest.
PV_A, PV_B = (-6.0, 28.0), (5.0, 4.0)
PV_TUFO = [(8.5, -1.0), (26.0, -4.0), (27.0, -14.0), (23.5, -18.0), (10.5, -16.0), (7.5, -8.0)]
PV_BANCHINA = [(-9.0, 30.0), (-22.0, 24.0), (-25.0, 6.0), (-21.0, -8.0), (-10.0, -17.0), (10.0, -21.0), (29.0, -20.5),
               (30.0, -1.0), (12.0, 5.0), (6.0, 30.0)]
kit.COLORS.update({
    "cpv_grezza": (0.66, 0.63, 0.56), "cpv_tufo": (0.80, 0.68, 0.44), "cpv_chiara": (0.86, 0.81, 0.69),
    "cpv_buio": (0.07, 0.07, 0.07), "cpv_banchina": (0.70, 0.68, 0.63), "cpv_rosso": (0.46, 0.13, 0.10),
    "cpv_blu": (0.22, 0.45, 0.64), "cpv_bianco": (0.93, 0.93, 0.90), "cpv_giallo": (0.92, 0.72, 0.16),
    "cpv_macchia": (0.21, 0.28, 0.15),
})
kit.TILE.update({"cpv_grezza": 3.0, "cpv_tufo": 6.0, "cpv_chiara": 2.0, "cpv_banchina": 6.0})


def _barca(x, y, rot, lung, colore, pedalo=False):
    """barca tirata in secco: scafo a punta, bordo chiaro, banco; pedalò = due scafi e lo scivolo."""
    c, s = math.cos(rot), math.sin(rot)
    W = lambda a, b: (x + c * a - s * b, y + s * a + c * b)
    if pedalo:
        for dy in (-0.55, 0.55):
            slab(colore, [W(-lung / 2, dy - 0.3), W(lung / 2 - 0.4, dy - 0.3), W(lung / 2, dy), W(lung / 2 - 0.4, dy + 0.3),
                          W(-lung / 2, dy + 0.3)], 0.0, 0.38)
        slab("cpv_bianco", [W(-lung / 2 + 0.2, -0.8), W(lung / 2 - 0.9, -0.8), W(lung / 2 - 0.9, 0.8), W(-lung / 2 + 0.2, 0.8)], 0.38, 0.46)
        slab(colore, [W(-0.5, -0.7), W(0.1, -0.7), W(0.1, 0.7), W(-0.5, 0.7)], 0.46, 0.95)
        return
    w = lung * 0.19
    slab(colore, [W(-lung / 2, -w * 0.8), W(lung * 0.2, -w), W(lung / 2, 0), W(lung * 0.2, w), W(-lung / 2, w * 0.8)], 0.0, 0.55)
    slab("cpv_bianco", [W(-lung / 2 - 0.04, -w * 0.8 - 0.04), W(lung * 0.2, -w - 0.05), W(lung / 2 + 0.06, 0), W(lung * 0.2, w + 0.05),
                       W(-lung / 2 - 0.04, w * 0.8 + 0.04)], 0.55, 0.62)
    slab("cpv_buio", [W(-lung / 2 + 0.2, -w * 0.6), W(lung * 0.18, -w * 0.78), W(lung / 2 - 0.5, 0), W(lung * 0.18, w * 0.78),
                     W(-lung / 2 + 0.2, w * 0.6)], 0.62, 0.63)
    slab("legno", [W(-0.2, -w * 0.9), W(0.15, -w * 0.9), W(0.15, w * 0.9), W(-0.2, w * 0.9)], 0.58, 0.66)


def _ombrellone(x, y):
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    cyl("ferro", x, y, 0.0, 2.3, 0.03, seg=6)
    lathe("cpv_bianco", x, y, 2.1, [(0.0, 1.5), (0.5, 0.05)], seg=8)


def castro_porto_vecchio():
    G, T, K, BU, Q = "cpv_grezza", "cpv_tufo", "cpv_chiara", "cpv_buio", "cpv_banchina"
    GLOB = [0, 0, 1, 0, 0, 1]
    sol = _collisioni_inizio()
    # 1. Banchina dello scalo e scalinata che scende in mare verso sud-ovest
    kit.frame[:] = GLOB
    slab(Q, PV_BANCHINA, -3.0, 0.0)
    hh = kit.set_frame((-21.0, -8.0), (-10.0, -17.0))
    for k in range(1, 9):
        box(K if k % 2 else Q, -hh + 1.0, hh - 1.0, -3.0, -0.22 * k, 0.45 * (k - 1), 0.45 * k)
    hh = kit.set_frame((-25.0, 6.0), (-21.0, -8.0))        # scivolo delle barche a ovest
    wedge(Q, -hh + 1.5, hh - 1.0, [(0.0, 0.0), (5.0, -1.6), (5.0, -3.0), (0.0, -3.0)])

    # 2. Muro di sostegno con gli archi dei depositi: pietrame, ghiere chiare, parapetto in cima
    H, HT = 5.9, 5.0
    hw = kit.set_frame(PV_A, PV_B)
    archi = ((-8.0, 1.6, 2.2, -10.6, -5.4), (-1.5, 1.5, 1.5, -3.4, 0.4), (2.0, 1.7, 0.6, 0.4, 3.6), (5.5, 1.4, 1.3, 3.6, 7.4))
    x = -hw
    for xc, zs, r, x0, x1 in archi:
        box(G, x, x0, 0.0, H, -1.0, 0.0)
        box(G, x0, xc - r, 0.0, zs, -1.0, 0.0)
        box(G, xc + r, x1, 0.0, zs, -1.0, 0.0)
        _arco_muro(G, xc, zs, r, x0, x1, H, -1.0, 0.0, 10)
        x = x1
    box(G, x, hw, 0.0, H, -1.0, 0.0)
    box(G, -hw, hw, 0.0, HT, -7.0, -1.0)                   # il terrapieno della strada che scende dalla piazza
    box("basolato", -hw, hw, HT, HT + 0.05, -7.0, -1.0)
    sol(False)
    box(K, -hw, hw, H, H + 0.14, -1.05, 0.06)              # cimasa
    box(K, -hw, hw, HT - 0.18, HT, 0.0, 0.07)              # marcapiano all'altezza della strada
    for xc, zs, r, x0, x1 in archi:
        arch_band(K, xc, zs, r + 0.28, r + 0.28, 0.28, 0.0, 0.06, 10)
        box(K, xc - r - 0.28, xc - r, 0.0, zs, 0.0, 0.05)
        box(K, xc + r, xc + r + 0.28, 0.0, zs, 0.0, 0.05)
        box(BU, xc - r, xc + r, 0.0, zs + r, -1.0, -0.85)  # fondo scuro del deposito
    box("cpv_rosso", -1.5 - 1.2, -1.5 + 1.2, 0.0, 2.3, -0.85, -0.75)   # portone rosso del secondo arco
    box("ferro", -1.5 - 0.02, -1.5 + 0.02, 0.0, 2.3, -0.75, -0.73)
    box("cpv_blu", 2.0 - 0.6, 2.0 + 0.6, 0.0, 2.1, -0.5, -0.42)        # porticina
    half_disc("cpv_blu", 2.0, 2.1, 0.6, -0.5, -0.42, 8)
    box("legno", -8.0 - 1.0, -8.0 + 1.0, 0.0, 2.4, -0.85, -0.78)      # porta in fondo al grande arco
    box("cpv_bianco", 8.3, 10.3, 2.6, 3.3, 0.0, 0.06)                  # targa dello scalo
    box("cpv_blu", 8.4, 10.2, 2.7, 3.2, 0.06, 0.07)
    for xx in (-12.0, -4.4, 9.2, 12.4):                               # anelli d'ormeggio e fioriere
        box("ferro", xx - 0.12, xx + 0.12, 0.9, 1.14, 0.0, 0.08)
    wedge("cpv_bianco", -5.2, -3.6, [(0.0, 2.9), (2.2, 2.3), (2.2, 2.2), (0.0, 2.8)])   # tenda del chiosco tra gli archi
    box("cpv_bianco", -5.1, -3.7, 0.0, 1.0, 0.3, 1.6)

    # 3. Blocco di tufo scavato (grotta, porte e finestrelle), con la macchia in cima
    sol(True)
    kit.frame[:] = GLOB
    _anello(T, PV_TUFO, 0.7, 0.0, 0.0, 4.2, dentro=-3.0)
    _anello(T, poly_offset(PV_TUFO, -0.5), 0.0, -0.3, 4.2, 6.4, dentro=-3.0)
    _tappo(T, poly_offset(PV_TUFO, 0.05), [], 4.1, 4.25)
    _tappo("cpv_macchia", poly_offset(PV_TUFO, -0.7), [], 6.3, 6.5)
    sol(False)
    for i, aperture in ((4, ((-2.5, 0.0, 2.1, 0.55, "cpv_buio"), (1.5, 1.4, 2.3, 0.4, "cpv_buio"))),
                        (5, ((-1.5, 0.0, 2.0, 0.5, "legno"), (1.6, 1.2, 2.0, 0.35, "cpv_buio"))),
                        (3, ((0.0, 0.0, 2.6, 1.3, "cpv_buio"), (-5.5, 0.0, 2.0, 0.5, "cpv_blu")))):
        hh = _lato(PV_TUFO, i)
        for xx, z0, z1, w, mat in aperture:
            box(mat, xx - w, xx + w, z0, z1, 0.3, 0.75)
            if w > 1.0:
                half_disc(mat, xx, z1, w, 0.3, 0.75, 8)
    kit.frame[:] = GLOB
    _tappo(T, [(13.0, -5.5), (22.5, -7.0), (23.5, -12.5), (20.0, -15.0), (13.0, -13.5)], [], 6.5, 7.1)   # cresta di roccia

    # 4. Colonna dello scalo: gradini, piedistallo, fusto e figura in cima
    sol(True)
    kit.frame[:] = GLOB
    box(K, -1.3, 1.3, 0.0, 0.25, -1.3, 1.3)
    box(K, -1.0, 1.0, 0.25, 0.5, -1.0, 1.0)
    box("cpv_tufo", -0.6, 0.6, 0.5, 2.2, -0.6, 0.6)
    sol(False)
    box(K, -0.72, 0.72, 2.2, 2.38, -0.72, 0.72)
    box(K, -0.66, 0.66, 0.5, 0.68, -0.66, 0.66)
    box("cpv_bianco", -0.35, 0.35, 1.0, 1.7, -0.63, -0.6)               # lapide
    lathe(K, 0.0, 0.0, 2.38, [(0.0, 0.36), (0.12, 0.3), (0.2, 0.26), (1.5, 0.22), (1.58, 0.3), (1.72, 0.36)], seg=10)
    lathe("statua", 0.0, 0.0, 4.1, [(0.0, 0.3), (0.5, 0.2), (0.85, 0.17), (0.95, 0.09), (1.02, 0.12), (1.14, 0.1), (1.2, 0.03)], seg=8)

    # 5. Barche in secco, pedalò, ombrelloni, bitte e lampioni
    for xx, yy, rot, lung, col, ped in ((-15.0, 15.0, 0.4, 5.2, "cpv_blu", False), (-17.5, 10.0, 0.2, 4.6, "cpv_bianco", False),
                                        (-13.5, 21.0, 0.7, 4.8, "cpv_rosso", False), (-16.0, 2.0, 0.1, 3.0, "cpv_giallo", True),
                                        (-15.5, -1.5, 0.15, 3.0, "cpv_giallo", True), (-12.0, -5.0, -0.6, 3.0, "cpv_blu", True),
                                        (-8.0, -11.0, -0.7, 4.4, "cpv_bianco", False)):
        kit.frame[:] = GLOB
        _barca(xx, yy, rot, lung, col, ped)
    hw = kit.set_frame(PV_A, PV_B)
    for xx in (-6.5, -2.2):
        X, Y, _ = kit.P(xx, 0.0, 3.2)
        _ombrellone(X, Y)
    kit.frame[:] = GLOB
    for xx, yy in ((-20.0, 20.0), (-23.0, 9.0), (-4.0, -17.5), (6.0, -19.0), (18.0, -19.5)):
        cyl("ferro", xx, yy, 0.0, 0.45, 0.16, 0.11, seg=8)
        cyl("ferro", xx, yy, 0.45, 0.55, 0.2, seg=8)
    _lampione_lanterna(-6.0, 6.0)
    _lampione_lanterna(4.0, -12.0)
    _lampione_lanterna(-12.0, 26.0)

    ob = kit.build("castro_porto_vecchio")
    _collisioni_fine("castro_porto_vecchio_collisioni")
    spec = {"cpv_grezza": ("conci", 256, 9, 5, 0.18, 0.66, 0.24), "cpv_chiara": ("conci", 256, 8, 3, 0.03, 0.92, 0.04),
            "cpv_tufo": ("rumore", 256, 0.10, 0.05), "cpv_banchina": ("rumore", 256, 0.05, 0.03)}
    for nome, img in _pietre_texture("castro_pv_", 1930, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Castro, Grotta Zinzulusa -------------------------------------------------------
# Origine = scoglio d'approdo davanti alla volta; la falesia è a ovest (x < 0), il mare a est. Misure stimate dalle foto:
# volta larga una cinquantina di metri e alta una trentina, a strapiombo, con le stalattiti ("zinzuli") sul bordo.
kit.COLORS.update({
    "zin_roccia": (0.72, 0.72, 0.68), "zin_ombra": (0.50, 0.51, 0.47), "zin_buio": (0.05, 0.05, 0.05),
    "zin_scoglio": (0.52, 0.47, 0.40), "zin_macchia": (0.27, 0.33, 0.19),
    "zin_grigia": (0.62, 0.63, 0.60), "zin_ocra": (0.66, 0.60, 0.50), "zin_acqua": (0.05, 0.30, 0.38),
})
kit.TILE.update({"zin_roccia": 9.0, "zin_grigia": 9.0, "zin_ocra": 9.0, "zin_ombra": 9.0, "zin_scoglio": 6.0, "zin_macchia": 8.0})
ZIN_W, ZIN_H, ZIN_FONDO = 36.0, 32.0, -62.0


def _zin_onda(y, z):
    """rumore morbido (somma di onde): la roccia si muove a pieghe larghe invece che a scatti."""
    return (1.3 * math.sin(y * 0.21 + z * 0.13 + 1.0) + 0.9 * math.sin(y * 0.47 - z * 0.31 + 2.2)
            + 0.6 * math.sin(y * 0.93 + z * 0.71) + 0.5 * math.sin(z * 0.55 + y * 0.08 + 4.0))


def _zin_x(y, z):
    """profilo della falesia: (x della parete, rientranza). La volta è un arco: alta al centro, bassa ai fianchi;
    in fondo si apre il cunicolo della grotta, che entra per altri venti metri."""
    u = (y + 2.0) / ZIN_W
    conca = max(0.0, 1.0 - (u / 0.72) ** 2) ** 0.7
    labbro = 7.0 + 21.0 * conca + 1.5 * math.sin(y * 0.3)              # quota del bordo della volta
    zz = max(z, 0.0)
    fondo = 30.0 * conca * max(0.0, 1.0 - (zz / labbro) ** 1.5) if conca > 0 else 0.0
    cunicolo = 22.0 * math.exp(-((y + 3.0) / 6.5) ** 2) * max(0.0, 1.0 - (zz / 10.5) ** 2)
    bocca = 7.0 * math.exp(-((y + 24.0) / 3.0) ** 2) * max(0.0, 1.0 - (zz / 5.0) ** 2)   # cavità minore a pelo d'acqua
    x = -0.16 * z - fondo - cunicolo - bocca + _zin_onda(y, z) + 3.0 * math.sin(u * 5.0) * (z / ZIN_H)
    return x, fondo + cunicolo + bocca


def castro_zinzulusa():
    import random
    R, O, BU, S = "zin_roccia", "zin_ombra", "zin_buio", "zin_scoglio"
    GLOB = [0, 0, 1, 0, 0, 1]
    rng = random.Random(1957)
    sol = _collisioni_inizio()
    kit.frame[:] = GLOB
    # 1. Falesia: superficie a facce triangolari, rientrata ad arco; in fondo alla volta il cunicolo che si perde nel buio
    NY, NZ = 44, 22
    cima = lambda y: ZIN_H + 2.5 * math.sin(y * 0.11 + 0.6) + 1.2 * math.sin(y * 0.37)
    G = [[None] * (NZ + 1) for _ in range(NY + 1)]
    for i in range(NY + 1):
        y0 = -ZIN_W + 2 * ZIN_W * i / NY
        for j in range(NZ + 1):
            z = -3.0 if j == 0 else cima(y0) * (j / NZ) ** 0.8
            dentro = 0 < i < NY and 0 < j < NZ
            y = y0 + (rng.uniform(-0.55, 0.55) if dentro else 0.0)
            z += rng.uniform(-0.35, 0.35) if dentro else 0.0
            x, prof = _zin_x(y, z)
            G[i][j] = ((x + (rng.uniform(-0.35, 0.35) if dentro else 0.0), y, z), prof)
    for i in range(NY):
        for j in range(NZ):
            q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
            for tri in ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3)):
                t = [q[k] for k in tri]
                prof = sum(p for _, p in t) / 3
                zm = sum(v[2] for v, _ in t) / 3
                ym = sum(v[1] for v, _ in t) / 3
                mat = (BU if prof > 37.0 else O if prof > 12.0 else "zin_ocra" if zm < 3.2 + 1.2 * math.sin(ym * 0.6) else
                       "zin_grigia" if math.sin(ym * 0.35 + zm * 0.22) > 0.45 else R)
                kit.add(mat, [v for v, _ in t], [[0, 1, 2]])
    top = [G[i][NZ][0] for i in range(NY + 1)]
    for i in range(NY):                                   # pianoro in cima, con la macchia
        a, b = top[i], top[i + 1]
        kit.add("zin_macchia", [a, (ZIN_FONDO, a[1], a[2] + 1.0), (ZIN_FONDO, b[1], b[2] + 1.0), b], [[0, 1, 2, 3]])
    for i, verso in ((0, 1), (NY, -1)):                   # fianchi
        for j in range(NZ):
            a, b = G[i][j][0], G[i][j + 1][0]
            q = [a, b, (ZIN_FONDO, b[1], b[2]), (ZIN_FONDO, a[1], a[2])]
            kit.add(R, q if verso > 0 else q[::-1], [[0, 1, 2, 3]])
    # 2. Scoglio d'approdo a nord, specchio d'acqua che entra sotto la volta a sud
    slab(S, [(-17.0, 3.0), (-9.0, -3.0), (-1.0, -5.0), (6.0, -3.0), (10.0, 5.0), (8.5, 17.0), (5.0, 29.0), (0.0, 34.0),
             (-7.0, 34.0), (-9.0, 20.0), (-19.0, 10.0)], -3.0, 1.2)
    slab(S, [(-21.0, -2.0), (-12.0, -5.0), (-9.0, 4.0), (-19.0, 9.0)], -3.0, 2.0)          # gradone davanti all'imbocco
    slab(S, [(3.0, -14.0), (7.0, -15.0), (8.0, -10.0), (4.0, -9.0)], -3.0, 0.9)            # scogli affioranti
    slab(S, [(-4.0, -24.0), (1.0, -26.0), (2.0, -21.0), (-3.0, -20.0)], -3.0, 1.4)
    sol(False)
    for k, (xx, yy, r, h) in enumerate(((7.5, 9.0, 3.2, 0.7), (4.0, -1.0, 3.0, 0.8), (-5.0, 12.0, 4.0, 1.75), (-12.0, 12.0, 4.5, 2.4),
                                        (5.5, 22.0, 2.6, 0.75), (-6.0, 26.0, 3.5, 2.0), (-24.0, 6.0, 5.0, 2.6), (-30.0, -2.0, 4.0, 1.6),
                                        (9.5, -18.0, 2.2, 1.1), (-9.0, -27.0, 3.0, 1.2), (11.0, 14.0, 2.0, 0.5))):
        n = 6 + k % 3                                     # massi e gradoni di scoglio, a pianta irregolare
        slab(S, [(xx + r * (0.75 + 0.3 * math.sin(k * 3.1 + m * 2.3)) * math.cos(2 * math.pi * m / n + k),
                  yy + r * (0.75 + 0.3 * math.sin(k * 1.7 + m * 4.1)) * math.sin(2 * math.pi * m / n + k)) for m in range(n)], -3.0, h)
    slab(S, [(-44.0, -8.0), (-20.0, -9.0), (-17.0, 2.0), (-22.0, 9.0), (-44.0, 6.0)], -3.0, 2.0)      # pavimento del cunicolo
    sol(False)
    slab("zin_acqua", [(-30.0, -33.0), (-8.0, -35.0), (13.0, -33.0), (14.5, -20.0), (12.0, -9.0), (7.0, -4.5), (-1.0, -5.5), (-9.0, -3.5),
                       (-13.0, -5.5), (-21.0, -9.0), (-33.0, -12.0), (-36.0, -24.0)], -0.2, 0.05)
    # 3. Sentiero di lastre dal fianco nord all'imbocco, ringhiera di paletti e corda verso il mare, scala che sale a nord
    sentiero = [(-1.0, 33.5), (1.5, 26.0), (4.0, 16.0), (3.5, 6.0), (-2.0, 1.0), (-9.5, 2.0), (-15.0, 3.5)]
    for k in range(len(sentiero) - 1):
        a, b = sentiero[k], sentiero[k + 1]
        hh = kit.set_frame(a, b)
        z = 2.0 if k == len(sentiero) - 2 else 1.2
        box("basolato", -hh - 0.4, hh + 0.4, z, z + 0.08, -0.9, 0.9)
        if k < 4:                                         # ringhiera sul lato del mare
            n = max(1, round(hh * 2 / 2.6))
            for m in range(n + 1):
                xx = -hh + 2 * hh * m / n
                box("ferro", xx - 0.04, xx + 0.04, 1.2, 2.2, -1.3, -1.22)
            box("legno", -hh, hh, 2.05, 2.1, -1.28, -1.24)
            box("legno", -hh, hh, 1.65, 1.69, -1.28, -1.24)
    sol(True)
    kit.frame[:] = GLOB
    for k in range(12):                                   # scala scavata nel fianco nord, verso la biglietteria in alto
        slab(S, [(-7.0 - 0.2 * k, 34.0 + 0.5 * k), (0.5 - 0.2 * k, 34.0 + 0.5 * k), (0.5 - 0.2 * k, 34.6 + 0.5 * k),
                 (-7.0 - 0.2 * k, 34.6 + 0.5 * k)], -3.0, 1.2 + 0.28 * (k + 1))
    sol(False)
    box("legno", -11.6, -11.5, 2.0, 3.6, 4.6, 4.7)                                         # cartello all'imbocco
    box("intonaco_bianco", -12.2, -10.9, 3.0, 3.8, 4.55, 4.6)
    box("insegna", -12.1, -11.0, 3.1, 3.7, 4.6, 4.62)
    # 4. Stalattiti che pendono dal bordo e dal soffitto della volta
    for _ in range(260):
        y = rng.uniform(-27.0, 24.0)
        z = rng.uniform(8.0, 29.0)
        x, prof = _zin_x(y, z)
        x2, _ = _zin_x(y, z - 1.5)
        if prof < 1.5 or x2 - x > 1.2 or x - x2 < 0.5:    # solo dove la roccia è davvero a strapiombo
            continue
        lung = rng.uniform(0.7, 3.2) * (1.4 if prof < 10.0 else 1.0)
        r = rng.uniform(0.14, 0.34)
        lathe(R if prof < 12.0 else O, x + 0.3, y, z - lung, [(0.0, 0.02), (lung * 0.6, r), (lung + 1.0, r * 2.4)], seg=4)

    ob = kit.build("castro_zinzulusa")
    _collisioni_fine("castro_zinzulusa_collisioni")
    spec = {"zin_roccia": ("rumore", 256, 0.10, 0.06), "zin_grigia": ("rumore", 256, 0.10, 0.06),
            "zin_ocra": ("rumore", 256, 0.12, 0.06), "zin_ombra": ("rumore", 256, 0.10, 0.06),
            "zin_scoglio": ("rumore", 256, 0.12, 0.06), "zin_macchia": ("rumore", 256, 0.10, 0.05)}
    for nome, img in _pietre_texture("castro_zin_", 1957, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Gallipoli, Castello Angioino e Rivellino ---------------------------------------
# Origine = centro del cortile, coordinate paese (-180, -50). Pianta dalla relazione OSM 6344776: quadrilatero con due
# torri tonde a nord, torrione poligonale a sud-est, spigolo tondo a sud-ovest; a est il Rivellino, basso, con la testa tonda.
def _ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


GAL_Q = _ccw([(-29.5, 11.2), (12.5, 25.5), (26.5, -3.0), (13.0, -21.8), (-15.0, -31.5)])
GAL_CORTE = _ccw([(8.0, 15.6), (-16.0, 7.5), (-8.0, -15.0), (12.5, -7.7), (17.0, -6.0)])
GAL_TONDE = (((11.0, 26.0), 8.5, 17.5), ((-31.0, 11.2), 8.4, 17.0), ((-13.5, -26.0), 6.2, 15.6))
GAL_POLIG = _ccw([(37.6, -0.7), (46.7, -9.3), (48.8, -19.3), (44.5, -28.9), (34.4, -33.9), (22.9, -32.2), (15.0, -22.5), (22.0, -6.0)])
GAL_RIV = _ccw([(33.9, 26.0), (37.7, 17.1), (49.0, 5.1), (73.4, 13.2), (83.0, 15.0), (83.0, 39.0), (69.0, 33.2), (63.5, 31.9)])
GAL_RIV_TESTA = ((83.0, 27.0), 12.0)
kit.COLORS.update({
    "gal_pietra": (0.66, 0.60, 0.47), "gal_scarpa": (0.57, 0.53, 0.43), "gal_chiara": (0.80, 0.74, 0.60),
    "gal_intonaco": (0.87, 0.83, 0.73), "gal_buio": (0.07, 0.07, 0.07), "gal_piazza": (0.74, 0.70, 0.62),
    "gal_mattone": (0.72, 0.60, 0.40), "gal_scoglio": (0.45, 0.42, 0.37),
})
kit.TILE.update({"gal_mattone": 1.2, "gal_scoglio": 5.0, "gal_pietra": 2.6, "gal_scarpa": 2.6, "gal_chiara": 2.0, "gal_intonaco": 5.0, "gal_piazza": 5.0})


def _mensola(mat, x0, x1, z0, z1, d0, d1):
    """mensolina con le sole facce che si vedono (fronte, sotto, fianchi): il dietro è nel muro, il sopra sotto il parapetto."""
    v = [kit.P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    kit.add(mat, v, [[4, 6, 7, 5], [0, 4, 5, 1], [0, 2, 6, 4], [1, 5, 7, 3]])


def _gal_radiale(cx, cy, r, a):
    """riferimento sulla superficie di una torre tonda, all'angolo a: x lungo la curva, d verso fuori."""
    kit.frame[:] = [cx + r * math.cos(a), cy + r * math.sin(a), -math.sin(a), math.cos(a), math.cos(a), math.sin(a)]


def _gal_corona(mat, cx, cy, r0, r1, z0, z1, seg=18):
    """anello a gradino (faccia interna, piano, faccia esterna) senza tappi: gradinate, cordoni larghi."""
    for k in range(seg):
        a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        pa = lambda r, z, t: (cx + r * math.cos(t), cy + r * math.sin(t), z)
        kit.add(mat, [pa(r0, z0, a), pa(r0, z0, b), pa(r0, z1, b), pa(r0, z1, a), pa(r1, z1, a), pa(r1, z1, b), pa(r1, z0, b), pa(r1, z0, a)],
                [[1, 0, 3, 2], [3, 4, 5, 2], [4, 7, 6, 5]])


def _gal_cannoniera(K, BU, x, z, w=0.55, h=0.5):
    """bocca da fuoco strombata nel riferimento corrente: buco scuro con davanzale e architrave chiari."""
    _mensola(K, x - w - 0.18, x + w + 0.18, z - 0.18, z + h * 2 + 0.18, -0.05, 0.08)     # cornice
    v = [kit.P(xx, zz, 0.1) for zz in (z, z + h * 2) for xx in (x - w, x + w)]
    kit.add(BU, v, [[0, 1, 3, 2]])


def _gal_cannone(x, y, rot):
    """cannone di ferro sull'affusto di legno, in piazza."""
    c, s_ = math.cos(rot), math.sin(rot)
    kit.frame[:] = [x, y, c, s_, -s_, c]
    box("legno", -0.9, 0.7, 0.25, 0.5, -0.35, -0.22)
    box("legno", -0.9, 0.7, 0.25, 0.5, 0.22, 0.35)
    for xx in (-0.55, 0.4):
        box("ferro", xx - 0.28, xx + 0.28, 0.0, 0.56, -0.45, -0.37)
        box("ferro", xx - 0.28, xx + 0.28, 0.0, 0.56, 0.37, 0.45)
    tube("ferro", (-1.0, 0.62, 0.0), (1.5, 0.78, 0.0), 0.2, 0.13, seg=8)


def _gal_beccatelli(cx, cy, r, z, mat, passo=1.45):
    """giro di mensoline sotto il parapetto di una torre tonda."""
    n = max(8, int(2 * math.pi * r / passo))
    for k in range(n):
        a = 2 * math.pi * k / n
        _gal_radiale(cx, cy, r, a)
        _mensola(mat, -0.2, 0.2, z, z + 0.7, -0.1, 0.45)


def _gal_torre(c, r, h, C, S, K, sol, scarpa=9.0, fondo=-4.0):
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    sol(True)
    lathe(S, c[0], c[1], 0.0, [(fondo, r + (scarpa - fondo) * 0.17), (scarpa, r)], seg=16)
    lathe(C, c[0], c[1], 0.0, [(scarpa, r), (h - 2.2, r)], seg=16)
    lathe(C, c[0], c[1], 0.0, [(h - 1.5, r + 0.5), (h, r + 0.5), (h, r - 0.5), (h - 1.3, r - 0.5)], seg=16)   # parapetto
    _tappo("basolato", [(c[0] + (r - 0.3) * math.cos(2 * math.pi * k / 16), c[1] + (r - 0.3) * math.sin(2 * math.pi * k / 16))
                        for k in range(16)], [], h - 1.6, h - 1.24)
    sol(False)
    lathe(K, c[0], c[1], 0.0, [(scarpa - 0.15, r + 0.05), (scarpa, r + 0.24), (scarpa + 0.3, r + 0.24), (scarpa + 0.45, r + 0.02)], seg=16)
    lathe(K, c[0], c[1], 0.0, [(h - 1.6, r + 0.5), (h - 1.48, r + 0.56)], seg=16)
    lathe(K, c[0], c[1], 0.0, [(h - 2.75, r + 0.02), (h - 2.6, r + 0.16), (h - 2.4, r + 0.16), (h - 2.25, r + 0.02)], seg=16)
    _gal_beccatelli(c[0], c[1], r, h - 2.2, K)
    for k in range(6):                                    # cannoniere sopra il cordone e bocche basse nella scarpa
        _gal_radiale(c[0], c[1], r, 2 * math.pi * (k + 0.5) / 6)
        _gal_cannoniera(K, "gal_buio", 0.0, scarpa + 1.6)
        _gal_radiale(c[0], c[1], r + (scarpa - 3.2) * 0.17, 2 * math.pi * (k + 0.2) / 6)
        box("gal_buio", -0.45, 0.45, 2.8, 3.9, -0.3, 0.12)


def gallipoli_castello():
    C, S, K, I, BU = "gal_pietra", "gal_scarpa", "gal_chiara", "gal_intonaco", "gal_buio"
    GLOB = [0, 0, 1, 0, 0, 1]
    sol = _collisioni_inizio()
    H, SC, FONDO = 14.6, 8.0, -4.0
    Q = GAL_Q
    # 1. Corpo: massa tra le cortine e il cortile, scarpa fino al cordone, mensoline e parapetto
    kit.frame[:] = GLOB
    _tappo(C, poly_offset(Q, -0.05), [GAL_CORTE], 0.0, H - 1.2)
    IW = [i for i in range(len(Q)) if {Q[i], Q[(i + 1) % len(Q)]} == {(-15.0, -31.5), (-29.5, 11.2)}][0]   # lato ovest: senza scarpa
    _anello(S, Q, 1.9, 0.0, FONDO, SC, dentro=-1.0, salta=(IW,))
    _anello(C, Q, 0.0, 0.0, FONDO, SC, dentro=-1.0, salta=tuple(i for i in range(len(Q)) if i != IW))
    _anello(C, Q, 0.0, 0.0, SC, H - 1.9, dentro=-1.0)
    _anello(C, Q, 0.45, 0.45, H - 1.3, H, dentro=-0.2)
    sol(False)
    _anello(K, Q, 0.2, 0.2, SC, SC + 0.3, dentro=-0.1)
    for i in range(len(Q)):
        hh = _lato(Q, i)
        n = int(2 * hh / 1.45)
        for k in range(n + 1):
            x = -hh + 2 * hh * k / n
            _mensola(K, x - 0.2, x + 0.2, H - 1.9, H - 1.3, -0.1, 0.42)
        for k in range(int(hh * 2 / 6.0)):                 # feritoie e finestrelle
            x = -hh + 4.0 + k * 6.0
            if x < hh - 3.0:
                box(BU, x - 0.25, x + 0.25, 10.2, 11.1, -0.05, 0.04)
                box(K, x - 0.42, x + 0.42, 10.0, 10.2, 0.0, 0.1)
                box(K, x + 2.9, x + 3.1, H - 2.25, H - 2.05, 0.0, 0.95)       # doccione
                if i != IW:
                    _gal_cannoniera(K, BU, x + 3.0, 3.0, 0.5, 0.45)
    kit.frame[:] = GLOB
    # 1b. Cortile: lastricato, portico ad archi al piano terra, finestre al piano nobile, scala, pozzo; parapetto in cima
    sol(True)
    _tappo("gal_piazza", GAL_CORTE, [], -0.3, 0.02)
    sol(False)
    _anello(K, GAL_CORTE, 0.45, 0.45, H - 1.2, H - 0.45, dentro=0.05)
    for i in range(len(GAL_CORTE)):
        hh = _lato(GAL_CORTE, i, interno=True)
        box(K, -hh, hh, 6.3, 6.55, 0.0, 0.15)             # marcapiano
        n = max(1, int(2 * hh / 4.6))
        for k in range(n):
            x = -hh + 2 * hh * (k + 0.5) / n
            box(BU, x - 1.3, x + 1.3, 0.0, 3.2, -0.05, 0.05)
            half_disc(BU, x, 3.2, 1.3, -0.05, 0.05, 5)
            arch_band(K, x, 3.2, 1.55, 1.55, 0.25, 0.0, 0.12, 5)
            _mensola(K, x - 0.75, x + 0.75, 7.8, 10.2, -0.05, 0.03)
            v = [kit.P(xx, zz, 0.05) for zz in (8.0, 10.0) for xx in (x - 0.55, x + 0.55)]
            kit.add(BU, v, [[0, 1, 3, 2]])
    hh = _lato(GAL_CORTE, 0, interno=True)                # scala scoperta lungo un lato
    for k in range(14):
        box(K, -hh + 1.0 + k * 0.5, -hh + 1.5 + k * 0.5, 0.0, 0.45 * (k + 1), 0.15, 1.75)
    box(K, -hh + 8.0, -hh + 10.5, 0.0, 6.3, 0.15, 1.75)
    box(C, -hh + 1.0, -hh + 10.5, 0.0, 7.2, 1.75, 1.95)
    kit.frame[:] = GLOB
    lathe(K, 3.0, 1.0, 0.0, [(0.0, 1.15), (0.2, 1.15), (0.2, 0.9), (0.95, 0.9), (0.95, 1.0), (1.08, 1.0), (1.08, 0.72)], seg=10)   # pozzo
    for sx in (-0.85, 0.85):
        box("ferro", 3.0 + sx - 0.04, 3.0 + sx + 0.04, 1.08, 2.4, 0.96, 1.04)
    box("ferro", 2.1, 3.9, 2.36, 2.44, 0.96, 1.04)
    # 1c. Terrazzo: volumi dei vani scala, comignoli, lucernari
    sol(True)
    box(C, -24.0, -19.0, H - 1.2, H + 1.6, -6.0, -1.0)
    box(C, 14.0, 19.5, H - 1.2, H + 1.4, 8.0, 12.5)
    box(I, -6.0, -1.0, H - 1.2, H + 0.9, -24.5, -20.5)
    sol(False)
    box(BU, -21.9, -21.1, H - 1.2, H + 0.8, -1.0, -0.95)
    box(BU, 16.2, 17.0, H - 1.2, H + 0.7, 7.95, 8.0)
    for xx, yy in ((-12.0, 13.5), (-4.0, 17.0), (20.0, 2.0), (2.0, -21.0), (-19.0, -12.0)):
        box(I, xx - 0.35, xx + 0.35, H - 1.2, H + 0.5, yy - 0.35, yy + 0.35)
        box(K, xx - 0.45, xx + 0.45, H + 0.5, H + 0.62, yy - 0.45, yy + 0.45)

    # 2. Torri tonde (nord-est con la bandiera, nord-ovest, spigolo sud-ovest) e torrione poligonale a sud-est
    for c, r, h in GAL_TONDE:
        _gal_torre(c, r, h, C, S, K, sol)
    kit.frame[:] = GLOB
    cyl("ferro", GAL_TONDE[0][0][0], GAL_TONDE[0][0][1], 16.0, 24.0, 0.07, seg=6)
    box("tenda_verde", 11.1, 12.1, 22.0, 23.9, 26.0, 26.03)
    box("intonaco_bianco", 12.1, 13.1, 22.0, 23.9, 26.0, 26.03)
    box("tenda_rossa", 13.1, 14.1, 22.0, 23.9, 26.0, 26.03)
    T, HT = GAL_POLIG, 16.0
    sol(True)
    _anello(S, T, 2.2, 0.0, FONDO, SC + 1.0, dentro=-2.0)
    _anello(C, T, 0.0, 0.0, SC + 1.0, HT - 2.0, dentro=-2.0)
    _anello(C, T, 0.5, 0.5, HT - 1.4, HT, dentro=-0.2)
    _tappo("basolato", poly_offset(T, -0.1), [], HT - 1.6, HT - 1.3)
    box(C, 28.0, 36.0, HT - 1.3, HT + 2.4, -22.0, -14.0)   # casamatta sul terrazzo
    sol(False)
    _anello(K, T, 0.22, 0.22, SC + 1.0, SC + 1.3, dentro=-0.1)
    for i in range(len(T) - 2):
        hh = _lato(T, i)
        n = max(2, int(2 * hh / 1.45))
        for k in range(n + 1):
            x = -hh + 2 * hh * k / n
            _mensola(K, x - 0.2, x + 0.2, HT - 2.0, HT - 1.4, -0.1, 0.47)
        box(BU, -0.3, 0.3, 11.0, 12.0, -0.05, 0.04)
        box(K, -0.5, 0.5, 10.8, 11.0, 0.0, 0.1)
        _gal_cannoniera(K, BU, hh * 0.45, 3.4, 0.5, 0.45)
        if i == 3:                                         # stemma sulla faccia verso il porto
            box(K, -3.6, -1.8, 10.6, 13.0, 0.0, 0.14)
            prism("gal_scarpa", [(-3.3, 12.7), (-2.1, 12.7), (-2.1, 11.6), (-2.7, 10.9), (-3.3, 11.6)], 0.14, 0.2)
            box(K, -2.76, -2.64, 11.2, 12.5, 0.2, 0.23)
            box(K, -3.15, -2.25, 11.95, 12.07, 0.2, 0.23)
    kit.frame[:] = GLOB
    _anello(K, T, 0.16, 0.16, HT - 2.5, HT - 2.3, dentro=-0.1)

    # 3. Facciata ovest verso la città: arconi ciechi intonacati, finestre murate, portale con la scritta CASTELLO
    hh = _lato(Q, IW)
    for x in (-13.0, -6.5, 6.5, 13.0):
        box(I, x - 2.6, x + 2.6, 0.0, 6.2, 0.0, 0.3)
        half_disc(I, x, 6.2, 2.6, 0.0, 0.3, 6)
        arch_band(K, x, 6.2, 2.85, 2.85, 0.25, 0.0, 0.36, 6)
        box(K, x - 0.7, x + 0.7, 9.6, 12.2, 0.0, 0.12)     # finestra murata con la cornice
        box(I, x - 0.5, x + 0.5, 9.8, 11.9, 0.12, 0.16)
        box(K, x - 0.9, x + 0.9, 12.2, 12.4, 0.0, 0.25)
    box(K, -2.6, 2.6, 0.0, 7.4, 0.0, 0.45)                 # avancorpo del portale
    box(I, -2.0, 2.0, 4.6, 6.6, 0.45, 0.5)
    kit.inscription("C A S T E L L O", -1.6, 1.6, 5.6, 0.5, 0.52)       # capitali con le grazie, come sull'intonaco vero
    box(K, -2.0, 2.0, 6.5, 6.62, 0.45, 0.56)                           # cornicetta sopra e sotto la targa
    box(K, -2.0, 2.0, 4.6, 4.7, 0.45, 0.56)
    for x, z, w, hz in ((-17.5, 9.5, 1.8, 2.4), (-9.8, 7.4, 1.2, 1.6), (0.0, 8.4, 2.2, 2.6), (9.8, 9.4, 1.4, 2.0), (17.8, 7.6, 1.6, 2.8),
                        (-2.8, 10.6, 1.0, 1.2)):
        box(I, x - w, x + w, z, z + hz, 0.0, 0.05)
    for sx in (-1, 1):                                     # ringhiere di ferro ai lati del portale, tabella
        for k in range(6):
            box("ferro", sx * (3.4 + k * 0.9) - 0.03, sx * (3.4 + k * 0.9) + 0.03, 0.0, 1.1, 2.0, 2.06)
        box("ferro", min(sx * 3.4, sx * 7.9), max(sx * 3.4, sx * 7.9), 1.05, 1.1, 2.0, 2.06)
        box("ferro", min(sx * 3.4, sx * 7.9), max(sx * 3.4, sx * 7.9), 0.55, 0.59, 2.0, 2.06)
    box("intonaco_bianco", 1.5, 2.1, 0.3, 1.9, 0.62, 0.68)
    box("insegna", 1.55, 2.05, 1.2, 1.8, 0.68, 0.69)
    box(BU, -1.2, 1.2, 0.0, 3.0, 0.3, 0.47)
    half_disc(BU, 0.0, 3.0, 1.2, 0.3, 0.47, 10)
    box("legno", -1.15, 1.15, 0.0, 3.0, 0.47, 0.52)
    half_disc("legno", 0.0, 3.0, 1.15, 0.47, 0.52, 10)
    arch_band(C, 0.0, 3.0, 1.75, 1.75, 0.55, 0.45, 0.6, 10)
    box(BU, 3.2, 4.2, 8.6, 10.2, 0.0, 0.05)                # finestra con la grata
    for k in range(4):
        box("ferro", 3.2 + 0.25 * k + 0.1, 3.2 + 0.25 * k + 0.14, 8.6, 10.2, 0.05, 0.08)
    for sx in (-3.0, 2.8):                                 # parapetti della rampa d'accesso
        box(C, sx, sx + 0.2, 0.0, 1.0, 1.0, 12.0)

    # 4. Rivellino: corpo basso a scarpa, testa tonda verso il mare, mensoline, casetta in cima; muro di raccordo
    R, HR, SR = GAL_RIV, 9.6, 5.5
    sol(True)
    kit.frame[:] = GLOB
    _tappo(C, poly_offset(R, -0.05), [], 0.0, HR - 1.3)
    _anello(S, R, 1.6, 0.0, FONDO, SR, dentro=-1.0)
    _anello(C, R, 0.0, 0.0, SR, HR - 1.9, dentro=-1.0)
    IE = [i for i in range(len(R)) if {R[i], R[(i + 1) % len(R)]} == {(83.0, 15.0), (83.0, 39.0)}][0]      # lato dentro la testa tonda
    _anello(C, R, 0.45, 0.45, HR - 1.3, HR, dentro=-0.2, salta=(IE,))
    (tx, ty), tr = GAL_RIV_TESTA
    lathe(S, tx, ty, 0.0, [(FONDO, tr + (SR - FONDO) * 0.17), (SR, tr)], seg=24)
    lathe(C, tx, ty, 0.0, [(SR, tr), (HR - 1.9, tr)], seg=24)
    lathe(C, tx, ty, 0.0, [(HR - 1.3, tr + 0.5), (HR, tr + 0.5), (HR, tr - 0.5), (HR - 1.2, tr - 0.5)], seg=24)
    _tappo("basolato", [(tx + (tr - 0.3) * math.cos(2 * math.pi * k / 24), ty + (tr - 0.3) * math.sin(2 * math.pi * k / 24))
                        for k in range(24)], [], HR - 1.6, HR - 1.14)
    box(C, 56.0, 63.0, HR - 1.3, HR + 2.6, 17.0, 23.0)     # casetta sul terrazzo
    slab(S, [(14.0, 20.5), (33.5, 27.5), (36.5, 20.0), (22.0, 9.0)], FONDO, 7.0)   # raccordo tra castello e Rivellino
    sol(False)
    lathe(K, tx, ty, 0.0, [(SR - 0.1, tr + 0.05), (SR, tr + 0.22), (SR + 0.28, tr + 0.22), (SR + 0.4, tr + 0.02)], seg=24)
    _gal_beccatelli(tx, ty, tr, HR - 1.9, K)
    for k, (r0, r1, hz) in enumerate(((10.9, 9.7, 1.0), (9.7, 8.5, 0.7), (8.5, 7.3, 0.4))):      # gradinate del teatro
        _gal_corona(K, tx, ty, r0, r1, HR - 1.14, HR - 1.14 + hz)
    kit.frame[:] = GLOB
    box("legno", tx - 9.5, tx - 5.5, HR - 1.14, HR - 0.74, ty - 4.0, ty + 4.0)                    # palco
    for k in range(7):
        _gal_radiale(tx, ty, tr + (SR - 3.0) * 0.17, -1.2 + 2.4 * k / 6)
        box(BU, -0.5, 0.5, 2.6, 3.7, -0.3, 0.12)
        _gal_radiale(tx, ty, tr, -1.3 + 2.6 * (k + 0.5) / 7)
        _gal_cannoniera(K, BU, 0.0, SR + 0.9, 0.45, 0.4)
    kit.frame[:] = GLOB
    _anello(K, R, 0.2, 0.2, SR, SR + 0.28, dentro=-0.1)
    for i in range(len(R)):
        if i == IE:
            continue
        hh = _lato(R, i)
        n = max(2, int(2 * hh / 1.45))
        for k in range(n + 1):
            x = -hh + 2 * hh * k / n
            _mensola(K, x - 0.2, x + 0.2, HR - 1.9, HR - 1.3, -0.1, 0.42)
    kit.frame[:] = GLOB
    box(BU, 58.0, 59.0, HR - 1.3, HR + 0.9, 16.95, 17.0)
    box(BU, 60.5, 61.5, HR + 0.2, HR + 1.3, 16.95, 17.0)

    # 5. Piazza sul lato della città (ovest e nord), col bordo della banchina
    sol(True)
    kit.frame[:] = GLOB
    _tappo("gal_piazza", _ccw([(-52.0, -40.0), (-14.0, -40.0), (-22.0, -10.0), (-27.0, 10.0), (-24.0, 22.0), (4.0, 36.0), (0.0, 48.0),
                               (-52.0, 44.0)]), [], FONDO, 0.0)
    sol(False)
    _lampione_lanterna(-36.0, -20.0)
    kit.frame[:] = GLOB
    pal = [(-50.5, -38.0 + 6.8 * k) for k in range(13)]
    for (xx, yy) in pal:                                   # paletti con la catena lungo la banchina
        cyl("ferro", xx, yy, 0.0, 0.8, 0.09, 0.07, seg=6)
    for a, b in zip(pal, pal[1:]):
        tube("ferro", (a[0], 0.7, a[1]), (b[0], 0.7, b[1]), 0.025, seg=4)
    _gal_cannone(-30.0, -17.0, 2.9)
    _gal_cannone(-33.5, -2.5, 2.9)
    hh = kit.set_frame((-44.0, -30.0), (-44.0, -24.0))
    _panchina(-1.0, 1.0, 0.0)
    hh = kit.set_frame((-44.0, 12.0), (-44.0, 18.0))
    _panchina(-1.0, 1.0, 0.0)
    kit.frame[:] = GLOB
    sol(True)
    for k, (xx, yy, r, hz) in enumerate(((52.0, -16.0, 3.0, 0.5), (47.0, -31.0, 3.4, 0.7), (33.0, -38.0, 3.0, 0.5), (20.0, -36.0, 2.6, 0.6),
                                        (-8.0, -37.0, 3.0, 0.5), (60.0, 5.0, 2.8, 0.5), (97.0, 24.0, 3.0, 0.6), (93.0, 38.0, 2.6, 0.5),
                                        (76.0, 42.0, 3.0, 0.4), (20.0, 36.0, 2.8, 0.5), (46.0, 33.0, 2.6, 0.4))):
        n = 6 + k % 3                                      # scogli ai piedi delle mura sul mare
        slab("gal_scoglio", [(xx + r * (0.75 + 0.3 * math.sin(k * 3.1 + m * 2.3)) * math.cos(2 * math.pi * m / n + k),
                              yy + r * (0.75 + 0.3 * math.sin(k * 1.7 + m * 4.1)) * math.sin(2 * math.pi * m / n + k)) for m in range(n)],
             FONDO, hz)
    sol(False)
    _lampione_lanterna(-41.0, 4.0)
    _lampione_lanterna(-30.0, 30.0)

    ob = kit.build("gallipoli_castello")
    _collisioni_fine("gallipoli_castello_collisioni")
    spec = {"gal_pietra": ("conci", 256, 10, 4, 0.10, 0.74, 0.20), "gal_scarpa": ("conci", 256, 10, 4, 0.12, 0.70, 0.24),
            "gal_chiara": ("conci", 256, 8, 3, 0.04, 0.90, 0.06), "gal_intonaco": ("rumore", 256, 0.06, 0.05),
            "gal_piazza": ("rumore", 256, 0.05, 0.03), "gal_mattone": ("conci", 256, 6, 8, 0.05, 0.85, 0.10),
            "gal_scoglio": ("rumore", 256, 0.12, 0.06)}
    for nome, img in _pietre_texture("gallipoli_", 1284, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Gallipoli, Fontana Greca ----------------------------------------------------------
# Origine: centro del monumento ai piedi della facciata antica (paese 6.7, -9.8), che guarda a sud verso il ponte.
# Misure prese su una foto frontale (Wikimedia Commons, Palickap): 109 px per metro, corpo largo 5.3 m,
# cornice a 3.56 m, colmo del timpano a 5.2 m; pianta OSM (way 426644155) 7.6 x 5.4 m con le vasche.
# Niente foto incollate: lesene con le cariatidi, tre scene con le figure, ninfe distese, fregio a girali e stemmi
# sono modellati in rilievo, semplificati. Il lato nord del 1765 resta liscio.
kit.COLORS.update({
    "fgr_pietra": (0.72, 0.66, 0.54), "fgr_fondo": (0.64, 0.58, 0.47), "fgr_rilievo": (0.78, 0.73, 0.62),
    "fgr_fregio": (0.79, 0.74, 0.63), "fgr_volute": (0.52, 0.39, 0.28), "fgr_carparo": (0.63, 0.53, 0.41), "fgr_cornice": (0.50, 0.37, 0.27),
    "fgr_chiara": (0.84, 0.80, 0.70), "fgr_bianco": (0.93, 0.92, 0.88), "fgr_acqua": (0.16, 0.36, 0.40),
    "fgr_piazza": (0.60, 0.58, 0.54),
})
kit.TILE.update({"fgr_pietra": 2.2, "fgr_fondo": 1.6, "fgr_rilievo": 1.5, "fgr_fregio": 1.5, "fgr_volute": 1.5, "fgr_carparo": 1.4,
                 "fgr_cornice": 1.5, "fgr_chiara": 2.4, "fgr_bianco": 3.0, "fgr_piazza": 4.0})
FGR_TIMPANO = [(-2.57, 3.56), (2.57, 3.56), (2.57, 4.42), (1.80, 4.62), (0.52, 5.08), (0.52, 5.20),
               (-0.52, 5.20), (-0.52, 5.08), (-1.80, 4.62), (-2.57, 4.42)]
FGR_R = "fgr_rilievo"


def _fgr_lastra(pts, d0, d1, mat="fgr_pietra", fronte=None):
    """sagoma (x, z) spessa da d0 (dietro) a d1 (davanti); la faccia davanti può avere un altro materiale."""
    n = len(pts)
    c = (sum(p[0] for p in pts[:2]) / 2, pts[0][1])
    ventaglio = [[n, i, (i + 1) % n] for i in range(1, n)]
    kit.add(fronte or mat, [kit.P(x, z, d1) for x, z in pts] + [kit.P(c[0], c[1], d1)], [f[::-1] for f in ventaglio])
    kit.add(mat, [kit.P(x, z, d0) for x, z in pts] + [kit.P(c[0], c[1], d0)], ventaglio)
    lati = [kit.P(x, z, d) for x, z in pts for d in (d0, d1)]
    kit.add(mat, lati, [[2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)] for i in range(1, n)])


def _fgr_pigna(x, d, z, h, r):
    """pinnacolo di stucco bianco: dado, collo e fiamma a punta."""
    box("fgr_bianco", x - r, x + r, z, z + 0.16, d - r, d + r)
    lathe("fgr_bianco", x, d, z + 0.16, [(0.0, r * 0.55), (h * 0.18, r * 0.95), (h * 0.45, r * 0.7), (h * 0.8, r * 0.28),
                                         (h, 0.02)], seg=8)


def _fgr_ricciolo(x, z, r, s, d, mat="fgr_fregio", giri=1.15, n=11):
    """girale a nastro appena staccato dal fondo: una voluta che si stringe verso il centro."""
    v = []
    for i in range(n + 1):
        a = 2 * math.pi * giri * i / n
        ro = r * (1 - 0.72 * i / n)
        ri = ro - 0.30 * r * (1 - 0.5 * i / n)
        v += [kit.P(x + s * ro * math.cos(a), z + ro * math.sin(a), d), kit.P(x + s * ri * math.cos(a), z + ri * math.sin(a), d)]
    kit.add(mat, v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)])


def _fgr_figura(x, z0, h, d, mani, passo=0.07, veste=False):
    """figura in piedi a mezzo rilievo: gambe (o veste), bacino, busto, testa, braccia fino ai punti 'mani' (dx, dz) in altezze."""
    t = kit.tube
    if veste:
        t(FGR_R, (x, z0, d), (x, z0 + 0.30 * h, d), 0.175 * h, 0.135 * h)
        t(FGR_R, (x, z0 + 0.30 * h, d), (x, z0 + 0.52 * h, d), 0.135 * h, 0.105 * h)
    else:
        for s in (-1, 1):
            gin = (x + s * 0.75 * passo * h, z0 + 0.27 * h, d + 0.01)
            t(FGR_R, (x + s * passo * h, z0 + 0.02 * h, d), gin, 0.036 * h, 0.050 * h)
            t(FGR_R, gin, (x + s * 0.05 * h, z0 + 0.52 * h, d), 0.050 * h, 0.072 * h)
            t(FGR_R, (x + s * passo * h - 0.03 * h, z0 + 0.02 * h, d), (x + s * passo * h + 0.05 * h, z0 + 0.02 * h, d), 0.03 * h)
    t(FGR_R, (x, z0 + 0.46 * h, d), (x, z0 + 0.60 * h, d), 0.115 * h, 0.090 * h)       # bacino e vita
    t(FGR_R, (x, z0 + 0.60 * h, d), (x, z0 + 0.78 * h, d), 0.090 * h, 0.125 * h)       # torace
    t(FGR_R, (x, z0 + 0.78 * h, d), (x, z0 + 0.83 * h, d), 0.125 * h, 0.050 * h)       # spalle
    t(FGR_R, (x, z0 + 0.82 * h, d), (x, z0 + 0.87 * h, d), 0.040 * h, 0.038 * h)
    kit.ball(FGR_R, x, z0 + 0.925 * h, d, 0.070 * h, seg=8)
    for s, (mx, mz) in zip((-1, 1), mani):
        sp = (x + s * 0.125 * h, z0 + 0.79 * h, d)
        ma = (x + mx * h, z0 + mz * h, d)
        go = ((sp[0] + ma[0]) / 2 + s * 0.05 * h, (sp[1] + ma[1]) / 2 - 0.05 * h, d + 0.01)
        t(FGR_R, sp, go, 0.040 * h, 0.033 * h)
        t(FGR_R, go, ma, 0.033 * h, 0.026 * h)
        kit.ball(FGR_R, ma[0], ma[1], d, 0.032 * h, seg=6)


def _fgr_distesa(c, z, s, d):
    """ninfa distesa sopra la vasca: busto sollevato sul gomito, gambe piegate."""
    t = kit.tube
    t(FGR_R, (c - s * 0.10, z + 0.19, d), (c + s * 0.10, z + 0.25, d), 0.125, 0.100)
    t(FGR_R, (c + s * 0.10, z + 0.25, d), (c + s * 0.30, z + 0.35, d), 0.100, 0.120)
    t(FGR_R, (c + s * 0.30, z + 0.35, d), (c + s * 0.36, z + 0.38, d), 0.120, 0.045)
    kit.ball(FGR_R, c + s * 0.45, z + 0.42, d, 0.082, seg=8)
    t(FGR_R, (c - s * 0.10, z + 0.19, d), (c - s * 0.36, z + 0.31, d), 0.105, 0.070)
    t(FGR_R, (c - s * 0.36, z + 0.31, d), (c - s * 0.54, z + 0.11, d), 0.065, 0.042)
    t(FGR_R, (c - s * 0.06, z + 0.13, d), (c - s * 0.50, z + 0.07, d), 0.075, 0.045)
    t(FGR_R, (c + s * 0.29, z + 0.32, d), (c + s * 0.23, z + 0.09, d), 0.046, 0.040)
    t(FGR_R, (c + s * 0.12, z + 0.31, d), (c - s * 0.14, z + 0.38, d), 0.042, 0.032)


def _fgr_stemma(x, z, w, h, d):
    """riquadro bruno con la lastra chiara e lo scudo coronato."""
    box("fgr_cornice", x - w / 2, x + w / 2, z, z + h, -0.04, d)
    box(FGR_R, x - w / 2 + 0.09, x + w / 2 - 0.09, z + 0.09, z + h - 0.09, d, d + 0.02)
    a, zc = w * 0.24, z + h * 0.50
    kit.prism(FGR_R, [(x - a, zc + a * 0.9), (x + a, zc + a * 0.9), (x + a, zc - a * 0.3), (x, zc - a * 1.3), (x - a, zc - a * 0.3)],
              d + 0.02, d + 0.06)
    box(FGR_R, x - a * 0.8, x + a * 0.8, zc + a * 1.0, zc + a * 1.35, d + 0.02, d + 0.06)       # corona
    for s in (-1, 1):
        _fgr_ricciolo(x + s * a * 1.25, zc - a * 0.2, a * 0.42, s, d + 0.035, n=8)


def gallipoli_fontana_greca():
    PI, K, B, FO = "fgr_pietra", "fgr_chiara", "fgr_bianco", "fgr_fondo"
    kit.frame[:] = [0, 0, -1, 0, 0, -1]                    # x locale verso ovest, d verso sud: la facciata antica guarda a sud
    sol = _collisioni_inizio()
    SP = 1.30                                              # spessore del muro
    # 1. Piazzetta di basoli attorno
    box("fgr_piazza", -5.2, 5.2, -0.30, 0.0, -4.0, 3.4)
    # 2. Corpo, fregio, cornice a gradini, attico col timpano
    _fgr_lastra([(-2.65, 0.0), (2.65, 0.0), (2.62, 2.78), (-2.62, 2.78)], -SP, 0.0, fronte=FO)
    _fgr_lastra([(-2.60, 2.78), (2.60, 2.78), (2.60, 3.33), (-2.60, 3.33)], -SP, 0.03, fronte=FO)
    box(FGR_R, -2.68, 2.68, 3.33, 3.41, -SP - 0.04, 0.08)
    box(FGR_R, -2.76, 2.76, 3.41, 3.56, -SP - 0.12, 0.17)
    _fgr_lastra(FGR_TIMPANO, -SP + 0.15, -0.04, fronte="fgr_carparo")
    sol(False)
    # 3. Intelaiatura dei rilievi: lesene con le cariatidi, fasce, zoccolo con le maschere
    box(FGR_R, -2.62, 2.62, 2.69, 2.82, 0.0, 0.07)         # architrave sopra le scene
    box(FGR_R, -2.62, 2.62, 3.27, 3.33, 0.03, 0.07)        # listello sopra il fregio
    box(PI, -2.65, 2.65, 0.0, 0.14, 0.0, 0.08)
    for x in (-2.42, -0.80, 0.80, 2.42):
        box(PI, x - 0.21, x + 0.21, 0.14, 2.69, 0.0, 0.07)
        box(FGR_R, x - 0.24, x + 0.24, 0.14, 0.62, 0.07, 0.13)          # dado con la maschera e la cannella
        kit.ball(FGR_R, x, 0.42, 0.13, 0.085, seg=6)
        kit.tube("ferro", (x, 0.38, 0.14), (x, 0.33, 0.30), 0.022, 0.018, seg=5)
        box(FGR_R, x - 0.19, x + 0.19, 0.66, 1.20, 0.07, 0.12)          # piedistallo
        kit.tube(FGR_R, (x, 1.22, 0.08), (x, 1.78, 0.08), 0.155, 0.125)   # veste a erma
        kit.tube(FGR_R, (x, 1.74, 0.08), (x, 2.18, 0.08), 0.125, 0.150)   # busto
        for q in (-1, 1):                                               # braccia raccolte sul petto
            kit.tube(FGR_R, (x + q * 0.15, 2.12, 0.10), (x + q * 0.17, 1.90, 0.13), 0.045, 0.040)
            kit.tube(FGR_R, (x + q * 0.17, 1.90, 0.13), (x - q * 0.03, 1.98, 0.17), 0.040, 0.034)
        kit.ball(FGR_R, x, 2.32, 0.09, 0.105, seg=8)
        box(FGR_R, x - 0.25, x + 0.25, 2.48, 2.69, 0.0, 0.15)           # capitello
    for c, s in ((-1.61, 1), (0.0, -1), (1.61, -1)):       # i tre scomparti
        w = 0.60 if c else 0.59
        box(PI, c - w, c + w, 1.18, 1.25, 0.0, 0.05)       # fascia tra la scena e la ninfa
        box(PI, c - w, c + w, 0.58, 0.64, 0.0, 0.05)
        box(FGR_R, c - w + 0.06, c + w - 0.06, 1.27, 2.66, 0.0, 0.015)   # lastra della scena, più chiara del fondo
        _fgr_distesa(c, 0.66, s, 0.02)
        for q in (-1, 1):                                  # girali dello zoccolo
            _fgr_ricciolo(c + q * 0.27, 0.36, 0.17, q, 0.02)
    _fgr_figura(1.72, 1.30, 1.22, 0.03, ((-0.22, 0.52), (0.30, 0.95)))               # a sinistra: figura col braccio alzato
    box(FGR_R, 1.08, 1.28, 1.27, 1.80, 0.015, 0.07)                                  # ara
    _fgr_figura(-0.10, 1.30, 1.25, 0.03, ((-0.28, 0.70), (0.26, 0.45)), passo=0.12)  # al centro: figura che avanza
    kit.tube(FGR_R, (-0.45, 1.32, 0.04), (-0.47, 2.50, 0.04), 0.022, 0.022, seg=5)   # asta
    kit.ball(FGR_R, 0.40, 2.42, 0.03, 0.075, seg=8)                                  # amorino in alto
    kit.tube(FGR_R, (0.40, 2.36, 0.03), (0.34, 2.14, 0.03), 0.06, 0.045)
    kit.tube(FGR_R, (0.36, 2.28, 0.03), (0.16, 2.36, 0.03), 0.025, 0.02, seg=5)
    _fgr_figura(-1.48, 1.30, 1.22, 0.03, ((-0.24, 0.84), (0.20, 0.50)), veste=True)  # a destra: figura con la veste
    kit.tube(FGR_R, (-1.98, 1.30, 0.03), (-1.94, 2.20, 0.03), 0.05, 0.035)           # albero
    for dx, dz in ((-0.16, 0.20), (0.14, 0.16), (-0.04, 0.36)):
        kit.tube(FGR_R, (-1.94, 2.12, 0.03), (-1.94 + dx, 2.20 + dz, 0.03), 0.03, 0.02, seg=5)
    for k in range(12):                                    # fregio a girali
        _fgr_ricciolo(-2.31 + 0.42 * k, 3.045, 0.19, 1 if k % 2 else -1, 0.045)
    # 4. Attico: riquadri con gli stemmi, girali sugli spioventi, pinnacoli bianchi
    for s in (-1, 1):
        _fgr_stemma(s * 2.195, 3.60, 0.71, 0.82, 0.03)
        box(B, min(s * 2.57, s * 2.72), max(s * 2.57, s * 2.72), 3.56, 4.66, -SP + 0.15, -0.10)   # paraste bianche ai fianchi
        kit.ball(B, s * 2.12, 4.84, -0.55, 0.15)
        cyl(B, s * 2.12, -0.55, 4.42, 4.72, 0.13, 0.07, seg=8)
        _fgr_pigna(s * 1.10, -0.60, 4.80, 0.62, 0.11)
        _fgr_pigna(s * 0.38, -0.60, 5.20, 0.42, 0.09)
        for k in range(7):                                 # girali di carparo lungo lo spiovente
            f = (k + 0.5) / 7
            _fgr_ricciolo(s * (1.84 - 1.30 * f), 4.59 + 0.47 * f, 0.13, s if k % 2 else -s, -0.02, mat="fgr_volute")
        kit.prism("fgr_cornice", [(s * 1.84, 4.50), (s * 0.50, 4.98), (s * 0.50, 5.09), (s * 1.84, 4.61)], -0.04, 0.03)
    _fgr_stemma(0.0, 3.62, 1.00, 1.58, 0.05)
    for s in (-1, 1):
        _fgr_ricciolo(s * 0.14, 5.33, 0.14, s, -0.02, mat="fgr_volute")
    box(B, -0.24, 0.24, 5.20, 5.42, -0.86, -0.38)          # il fastigio bianco in cima
    lathe(B, 0.0, -0.62, 5.42, [(0.0, 0.14), (0.12, 0.24), (0.30, 0.20), (0.44, 0.10), (0.56, 0.05), (0.62, 0.02)], seg=8)
    # 5. Vasca davanti, tra due paracarri
    sol(True)
    V0, V1, VH = 3.05, 1.15, 0.50
    box(K, -V0, V0, 0.0, VH, V1 - 0.20, V1)
    for s in (-1, 1):
        box(K, min(s * V0, s * (V0 - 0.20)), max(s * V0, s * (V0 - 0.20)), 0.0, VH, 0.0, V1 - 0.20)
        cyl(K, s * (V0 + 0.24), V1 - 0.18, 0.0, 0.82, 0.19, 0.17, seg=10)
    sol(False)
    box("fgr_acqua", -V0 + 0.20, V0 - 0.20, 0.0, 0.36, 0.08, V1 - 0.20)
    # 6. Lato nord (1765): abbeveratoio lungo il muro
    sol(True)
    box(K, -2.30, 2.30, 0.0, 0.62, -SP - 0.85, -SP - 0.70)
    for s in (-1, 1):
        box(K, min(s * 2.30, s * 2.15), max(s * 2.30, s * 2.15), 0.0, 0.62, -SP - 0.70, -SP)
    sol(False)
    box("fgr_acqua", -2.15, 2.15, 0.0, 0.48, -SP - 0.70, -SP)
    box(K, -2.62, 2.62, 2.70, 2.82, -SP - 0.06, -SP)       # marcapiano sul retro
    # 7. Paletti con la catena davanti alla vasca
    pali = [(-3.9, 0.4), (-3.9, 2.1), (-2.0, 2.4), (0.0, 2.4), (2.0, 2.4), (3.9, 2.1), (3.9, 0.4)]
    for i, (x, d) in enumerate(pali):
        cyl("ferro", x, d, 0.0, 0.85, 0.04, 0.035, seg=6)
        if i:
            xa, da = pali[i - 1]
            xm, dm = (x + xa) / 2, (d + da) / 2
            kit.tube("ferro", (xa, 0.80, da), (xm, 0.62, dm), 0.015, 0.015, seg=4)
            kit.tube("ferro", (xm, 0.62, dm), (x, 0.80, d), 0.015, 0.015, seg=4)

    ob = kit.build("gallipoli_fontana_greca")
    _collisioni_fine("gallipoli_fontana_greca_collisioni")
    me = ob.data
    k = {me.materials.find(n) for n in ("fgr_fregio", "fgr_volute")}   # i nastri dei girali sono fogli aperti: tutti verso sud
    for p in me.polygons:
        if p.material_index in k and p.normal.y > 0:
            p.flip()
    spec = {"fgr_pietra": ("conci", 256, 8, 3, 0.07, 0.86, 0.16), "fgr_fondo": ("rumore", 256, 0.10, 0.07),
            "fgr_rilievo": ("rumore", 256, 0.09, 0.06), "fgr_fregio": ("rumore", 256, 0.06, 0.04), "fgr_volute": ("rumore", 256, 0.08, 0.05),
            "fgr_carparo": ("conci", 256, 8, 4, 0.08, 0.80, 0.18), "fgr_cornice": ("rumore", 256, 0.08, 0.05),
            "fgr_chiara": ("rumore", 256, 0.05, 0.03), "fgr_bianco": ("rumore", 256, 0.04, 0.02),
            "fgr_piazza": ("conci", 256, 6, 5, 0.10, 0.80, 0.10)}
    for nome, img in _pietre_texture("gallipoli_fg_", 1765, spec).items():
        m = me.materials[me.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Nardò, Piazza Salandra: Guglia dell'Immacolata ------------------------------------
# Origine: centro della guglia (paese 32.5, 327.2; OSM way 417662337, base tonda larga 5.4 m). Alta 19 m.
# Proporzioni prese da una foto di riferimento (65 px per metro): base a gradini, cinque ordini ottagonali che si
# stringono, quattro santi sul primo cornicione, quattro pinnacoli al terzo, globo e statua bianca in cima.
# Niente foto incollate: specchiature, cartigli e volute sono modellati, semplificati.
kit.COLORS.update({
    "ngu_carparo": (0.55, 0.45, 0.31), "ngu_chiaro": (0.68, 0.59, 0.43), "ngu_scuro": (0.38, 0.31, 0.22),
    "ngu_statua": (0.82, 0.78, 0.68), "ngu_bianco": (0.94, 0.93, 0.90), "ngu_piazza": (0.56, 0.54, 0.50), "ngu_oro": (0.80, 0.62, 0.20),
})
kit.TILE.update({"ngu_carparo": 1.6, "ngu_chiaro": 1.4, "ngu_scuro": 1.2, "ngu_statua": 1.5, "ngu_bianco": 2.0, "ngu_piazza": 4.0})


def _ngu_v(k, r):
    a = math.radians(22.5 + 45 * k)
    return (r * math.cos(a), r * math.sin(a))


def _ngu_ott(r):
    return [_ngu_v(k, r) for k in range(8)]


def _ngu_fusto(mat, r0, z0, r1, z1):
    """le otto facce piane di un ordine, tra due quote."""
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    for k in range(8):
        (ax, ay), (bx, by) = _ngu_v(k, r0), _ngu_v(k + 1, r0)
        (cx, cy), (dx, dy) = _ngu_v(k + 1, r1), _ngu_v(k, r1)
        kit.add(mat, [(ax, ay, z0), (bx, by, z0), (cx, cy, z1), (dx, dy, z1)], [[0, 1, 2, 3]])


def _ngu_profilo(mat, z, profilo):
    """modanatura ottagonale: profilo = [(altezza, raggio)], comprese le facce piane tra un raggio e l'altro."""
    for (h0, r0), (h1, r1) in zip(profilo, profilo[1:]):
        _ngu_fusto(mat, r0, z + h0, r1, z + h1)
    kit.frame[:] = [0, 0, 1, 0, 0, 1]


def _ngu_cornice(z, r, sp, h, mat="ngu_chiaro"):
    """cornicione: listello, gola, toro sporgente, gocciolatoio e piano sopra, chiuso sotto e sopra."""
    _ngu_profilo(mat, z, [(0.0, r - 0.02), (0.0, r + 0.25 * sp), (0.14 * h, r + 0.25 * sp), (0.20 * h, r + 0.45 * sp),
                          (0.42 * h, r + 0.95 * sp), (0.60 * h, r + sp), (0.74 * h, r + 0.85 * sp), (0.80 * h, r + 0.62 * sp),
                          (h, r + 0.62 * sp), (h, 0.05)])


def _ngu_voluta(x, z, r, d0, d1, s, v=1, giri=1.05, n=9, mat="ngu_chiaro"):
    """voluta piena a spirale nel piano (x, z): s = verso in x, v = verso in z."""
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * giri * i / n
        ro = r * (1 - 0.74 * i / n)
        ri = ro * 0.62 - 0.01
        pts.append(((x + s * ro * math.cos(a), z - v * ro * math.sin(a)), (x + s * ri * math.cos(a), z - v * ri * math.sin(a))))
    for (o0, i0), (o1, i1) in zip(pts, pts[1:]):
        kit.prism(mat, [o0, i0, i1, o1], d0, d1)


def _ngu_statua(a, r, z, h, mat="ngu_statua", attributo=0, centro=(0.0, 0.0)):
    """figura in piedi col mantello; attributo: 0 mani giunte, 1 bastone, 2 libro, 3 croce, 4 palma."""
    kit.frame[:] = [centro[0] + r * math.cos(a), centro[1] + r * math.sin(a), -math.sin(a), math.cos(a), math.cos(a), math.sin(a)]
    box(mat, -0.19 * h, 0.19 * h, z, z + 0.05 * h, -0.15 * h, 0.15 * h)                 # zoccolo
    z += 0.05 * h
    h *= 0.95
    lathe(mat, 0.0, 0.0, z, [(0.0, 0.150 * h), (0.05 * h, 0.158 * h), (0.28 * h, 0.122 * h), (0.50 * h, 0.100 * h),
                             (0.63 * h, 0.108 * h), (0.75 * h, 0.140 * h), (0.80 * h, 0.140 * h), (0.835 * h, 0.058 * h),
                             (0.87 * h, 0.044 * h)], seg=8, squash=0.70)
    lathe(mat, 0.0, -0.035 * h, z + 0.10 * h, [(0.0, 0.185 * h), (0.30 * h, 0.170 * h), (0.60 * h, 0.172 * h),
                                               (0.71 * h, 0.180 * h), (0.76 * h, 0.120 * h)], seg=8, squash=0.42)   # mantello
    kit.ball(mat, 0.0, z + 0.928 * h, 0.0, 0.066 * h, seg=8)
    kit.ball(mat, 0.0, z + 0.935 * h, -0.025 * h, 0.078 * h, seg=6)                     # velo o capelli
    mani = {0: ((-0.025, 0.68), (0.025, 0.68)), 1: ((-0.20, 0.60), (0.03, 0.66)), 2: ((-0.05, 0.62), (0.05, 0.62)),
            3: ((-0.04, 0.66), (0.22, 0.74)), 4: ((-0.19, 0.56), (0.06, 0.68))}[attributo]
    for s, (mx, mz) in zip((-1, 1), mani):
        g = (s * 0.172 * h, z + 0.60 * h, 0.05 * h)
        kit.tube(mat, (s * 0.128 * h, z + 0.775 * h, 0.0), g, 0.042 * h, 0.036 * h)
        kit.tube(mat, g, (mx * h, z + mz * h, 0.12 * h), 0.036 * h, 0.028 * h)
    if attributo == 1:
        kit.tube(mat, (-0.21 * h, z + 0.02 * h, 0.12 * h), (-0.20 * h, z + 0.98 * h, 0.12 * h), 0.016 * h, 0.016 * h, seg=5)
    elif attributo == 2:
        box(mat, -0.07 * h, 0.07 * h, z + 0.58 * h, z + 0.70 * h, 0.12 * h, 0.16 * h)
    elif attributo == 3:
        kit.tube(mat, (0.22 * h, z + 0.55 * h, 0.12 * h), (0.22 * h, z + 1.05 * h, 0.12 * h), 0.015 * h, 0.015 * h, seg=5)
        kit.tube(mat, (0.15 * h, z + 0.94 * h, 0.12 * h), (0.29 * h, z + 0.94 * h, 0.12 * h), 0.015 * h, 0.015 * h, seg=5)
    elif attributo == 4:
        kit.tube(mat, (-0.19 * h, z + 0.50 * h, 0.12 * h), (-0.26 * h, z + 0.98 * h, 0.10 * h), 0.022 * h, 0.006 * h, seg=5)


def nardo_piazza():
    C, K, SC = "ngu_carparo", "ngu_chiaro", "ngu_scuro"
    GLOB = [0, 0, 1, 0, 0, 1]
    F = math.cos(math.radians(22.5))                       # dal raggio dei vertici alla distanza delle facce
    sol = _collisioni_inizio()
    # 1. Basolato della piazza e base tonda a tre gradini
    kit.frame[:] = GLOB
    box("ngu_piazza", -9.0, 9.0, -0.30, 0.0, -9.0, 9.0)
    lathe(C, 0.0, 0.0, 0.0, [(0.0, 2.78), (0.26, 2.78), (0.28, 2.62), (0.54, 2.62), (0.56, 2.48), (0.80, 2.48),
                             (0.86, 2.40)], seg=20)
    # 2. I quattro ordini ottagonali, rastremati: (sotto, sopra, raggio sotto, raggio sopra, sporto e altezza del cornicione)
    ordini = ((0.86, 3.85, 2.32, 2.22, 0.30, 0.50), (4.35, 7.40, 1.86, 1.72, 0.34, 0.62),
              (8.02, 10.30, 1.38, 1.27, 0.28, 0.52), (10.82, 12.45, 0.95, 0.85, 0.20, 0.42))
    for i, (z0, z1, r0, r1, sp, hc) in enumerate(ordini):
        _ngu_fusto(C, r0, z0, r1, z1)
        _ngu_profilo(K, z0, [(0.0, r0 + 0.10), (0.16, r0 + 0.10), (0.26, r0 + 0.02)])   # zoccolo dell'ordine
        _ngu_cornice(z1, r1, sp, hc)
        if i == 0:
            sol(False)
    # 3. Lesene sugli spigoli e rilievi delle facce
    for i, (z0, z1, r0, r1, sp, hc) in enumerate(ordini):
        hz, rm = z1 - z0, (r0 + r1) / 2
        for k in range(8):
            a = math.radians(22.5 + 45 * k)                # lesena sullo spigolo, con capitello
            kit.frame[:] = [0, 0, math.cos(a), math.sin(a), -math.sin(a), math.cos(a)]
            lw = 0.07 + 0.045 * rm
            box(K, rm - 0.10, rm + 0.075, z0 + 0.26, z1, -lw, lw)
            box(K, rm - 0.10, rm + 0.12, z1 - 0.13 * hz, z1 - 0.04 * hz, -lw - 0.03, lw + 0.03)
            h = kit.set_frame(_ngu_v(k, rm), _ngu_v(k + 1, rm))
            w = h - lw - 0.09
            za, zb = z0 + 0.26 + 0.07 * hz, z1 - 0.17 * hz
            zc = (za + zb) / 2
            if i == 0 and k % 2 == 0:
                continue                                   # facce diagonali del primo ordine: ci va il mensolone
            box(K, -w, w, za, zb, -0.06, 0.035)            # specchiatura con la cornice
            box(SC, -w + 0.07, w - 0.07, za + 0.07, zb - 0.07, 0.035, 0.045)
            if i == 0:                                     # stemma sopra l'epigrafe
                kit.prism(K, [(-0.30, zb - 0.22), (0.30, zb - 0.22), (0.30, zb - 0.62), (0.0, zb - 0.92), (-0.30, zb - 0.62)],
                          0.045, 0.10)
                box(K, -0.22, 0.22, zb - 0.20, zb - 0.10, 0.045, 0.10)
                for n in range(4):                         # righe dell'epigrafe
                    box(K, -w + 0.22, w - 0.22, za + 0.30 + 0.22 * n, za + 0.36 + 0.22 * n, 0.045, 0.055)
            elif i < 3:                                    # cartiglio ovale con il bottone e due ricci
                a2 = min(w - 0.12, 0.36 - 0.08 * i)
                ovale = lambda q, e: [(q * math.cos(2 * math.pi * m / 10), zc + e * q * math.sin(2 * math.pi * m / 10))
                                      for m in range(10)]
                kit.prism(K, ovale(a2, 1.45), 0.045, 0.10)
                kit.prism(SC, ovale(a2 * 0.55, 1.45), 0.10, 0.115)
                for s in (-1, 1):
                    kit.prism(K, [(-a2 * 0.7, zc + s * a2 * 1.58), (a2 * 0.7, zc + s * a2 * 1.58),
                                  (0.0, zc + s * a2 * 2.05)], 0.045, 0.09)             # fastigio a punta sopra e sotto
    # 4. Sugli spigoli diagonali: mensoloni coi santi, volutoni del secondo ordine, pinnacoli del terzo
    for q in range(4):
        a = math.radians(45 + 90 * q)
        kit.frame[:] = [0, 0, math.cos(a), math.sin(a), -math.sin(a), math.cos(a)]     # x lungo il raggio
        f1 = 2.27 * F
        box(K, f1 - 0.05, f1 + 0.16, 1.55, 3.45, -0.17, 0.17)                          # mensolone a S sotto il santo
        _ngu_voluta(f1 + 0.36, 3.42, 0.40, -0.17, 0.17, 1, v=1)
        _ngu_voluta(f1 + 0.20, 1.55, 0.26, -0.15, 0.15, 1, v=-1)
        box(K, f1 + 0.02, f1 + 0.56, 3.78, 3.90, -0.30, 0.30)                          # tavola sopra il mensolone
        f2 = 1.72 * F
        _ngu_voluta(f2 + 0.50, 7.70, 0.44, -0.13, 0.13, 1, v=1)                        # volutone del secondo ordine
        _ngu_voluta(f2 + 0.20, 7.05, 0.22, -0.11, 0.11, 1, v=-1)
        box(K, f2 - 0.04, f2 + 0.14, 7.05, 7.55, -0.11, 0.11)
        f3 = 1.27 * F
        _ngu_voluta(f3 + 0.34, 10.62, 0.27, -0.09, 0.09, 1, v=1)                       # mensola del pinnacolo
        lathe(K, f3 + 0.42, 0.0, 10.82, [(0.0, 0.17), (0.16, 0.17), (0.22, 0.09), (0.40, 0.18), (0.56, 0.09), (0.64, 0.12),
                                         (0.74, 0.07), (1.80, 0.03), (1.87, 0.075), (1.98, 0.02)], seg=8)
        _ngu_statua(a, 2.30, 4.35, 1.62, attributo=q + 1)
    for k in range(8):                                     # vasetti sugli spigoli del quarto cornicione
        a = math.radians(22.5 + 45 * k)
        kit.frame[:] = [0, 0, math.cos(a), math.sin(a), -math.sin(a), math.cos(a)]
        lathe(K, 0.92, 0.0, 12.87, [(0.0, 0.07), (0.10, 0.11), (0.24, 0.05), (0.36, 0.015)], seg=6)
    # 5. Parte alta tonda a balaustro, capitello, globo e statua dell'Immacolata con l'aureola
    kit.frame[:] = GLOB
    lathe(K, 0.0, 0.0, 12.87, [(0.0, 0.70), (0.14, 0.74), (0.32, 0.60), (0.80, 0.50), (1.22, 0.56), (1.50, 0.72),
                               (1.66, 0.74), (1.80, 0.54), (2.05, 0.40), (2.58, 0.33), (2.74, 0.47), (2.90, 0.52),
                               (3.02, 0.40)], seg=12)
    for q in range(4):                                     # quattro riccioli attorno al balaustro
        a = math.radians(45 + 90 * q)
        kit.frame[:] = [0, 0, math.cos(a), math.sin(a), -math.sin(a), math.cos(a)]
        _ngu_voluta(0.74, 14.25, 0.24, -0.07, 0.07, 1, v=1, n=7)
    kit.frame[:] = GLOB
    kit.ball("ngu_statua", 0.0, 16.36, 0.0, 0.50, seg=12)
    _ngu_statua(math.radians(-90), 0.0, 16.82, 2.15, mat="ngu_bianco")
    kit.frame[:] = [0, 0, -1, 0, 0, -1]                    # aureola di stelle dietro la testa, vista da sud
    for m in range(12):
        a0, a1 = 2 * math.pi * m / 12, 2 * math.pi * (m + 1) / 12
        kit.tube("ngu_oro", (0.30 * math.cos(a0), 18.86 + 0.30 * math.sin(a0), -0.06),
                 (0.30 * math.cos(a1), 18.86 + 0.30 * math.sin(a1), -0.06), 0.014, 0.014, seg=4)
        kit.ball("ngu_oro", 0.30 * math.cos(a0), 18.86 + 0.30 * math.sin(a0), -0.06, 0.035, seg=4)
    # 6. Arredo della piazza: paracarri con la catena, lampioni
    kit.frame[:] = GLOB
    sol(True)
    for k in range(8):
        x, y = 3.9 * math.cos(math.radians(45 * k)), 3.9 * math.sin(math.radians(45 * k))
        lathe(C, x, y, 0.0, [(0.0, 0.17), (0.55, 0.14), (0.62, 0.17), (0.72, 0.10)], seg=8)
    sol(False)
    for k in range(0, 8, 2):                               # catena un tratto sì e uno no, per passare
        a0, a1 = math.radians(45 * k), math.radians(45 * k + 45)
        p0, p1 = (3.9 * math.cos(a0), 3.9 * math.sin(a0)), (3.9 * math.cos(a1), 3.9 * math.sin(a1))
        pm = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        kit.tube("ferro", (p0[0], 0.60, p0[1]), (pm[0], 0.42, pm[1]), 0.018, 0.018, seg=4)
        kit.tube("ferro", (pm[0], 0.42, pm[1]), (p1[0], 0.60, p1[1]), 0.018, 0.018, seg=4)
    _lampione_lanterna(-7.0, -6.0)
    _lampione_lanterna(7.0, 6.0)

    ob = kit.build("nardo_piazza")
    _collisioni_fine("nardo_piazza_collisioni")
    spec = {"ngu_carparo": ("conci", 256, 10, 4, 0.10, 0.74, 0.22), "ngu_chiaro": ("rumore", 256, 0.10, 0.07),
            "ngu_scuro": ("rumore", 256, 0.10, 0.08), "ngu_statua": ("rumore", 256, 0.07, 0.05),
            "ngu_bianco": ("rumore", 256, 0.03, 0.02), "ngu_piazza": ("conci", 256, 6, 5, 0.10, 0.80, 0.10)}
    for nome, img in _pietre_texture("nardo_", 1769, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Nardò, Fontana del Toro -----------------------------------------------------------
# Origine: mezzo del muro di San Domenico contro cui sta la fontana (paese 34.85, 297.75), a terra; il muro è lungo
# 9.1 m (OSM way 417667267) e guarda a nord-ovest verso la piazza (heading 145). Misure da una foto di riferimento
# (120 px per metro): piedritti alti 6.1 m, colmo del timpano a 7.2 m, arco bianco di raggio 3.1 m, edicola alta 4.9 m.
# Tutto modellato: il toro, la tazza, le nicchie con i vasi e la vasca sono geometria semplificata.
kit.COLORS.update({
    "nft_muro": (0.66, 0.64, 0.58), "nft_bianco": (0.92, 0.91, 0.87), "nft_pietra": (0.76, 0.71, 0.60),
    "nft_fregio": (0.84, 0.80, 0.70), "nft_buio": (0.07, 0.07, 0.07), "nft_acqua": (0.18, 0.38, 0.42),
    "nft_piazza": (0.56, 0.54, 0.50),
})
kit.TILE.update({"nft_muro": 4.0, "nft_bianco": 5.0, "nft_pietra": 1.8, "nft_fregio": 1.5, "nft_piazza": 4.0})


def _nft_toro(x, z, d, k=1.0, mat="nft_fregio"):
    """toro in piedi di profilo su uno zoccolo, muso verso sinistra di chi guarda (x positivo)."""
    t = lambda a, b, r0, r1, seg=10: kit.tube(mat, (x + a[0] * k, z + a[1] * k, d + a[2] * k), (x + b[0] * k, z + b[1] * k, d + b[2] * k),
                                              r0 * k, r1 * k, seg=seg)
    box(mat, x - 0.62 * k, x + 0.62 * k, z, z + 0.06 * k, d - 0.26 * k, d + 0.26 * k)   # zoccolo
    z += 0.06 * k
    t((-0.50, 0.56, 0), (-0.22, 0.55, 0), 0.20, 0.25)      # groppa
    t((-0.22, 0.55, 0), (0.16, 0.55, 0), 0.25, 0.27)       # ventre
    t((0.16, 0.55, 0), (0.36, 0.60, 0), 0.27, 0.24)        # petto
    kit.ball(mat, x + 0.24 * k, z + 0.80 * k, d, 0.15 * k, seg=8)                       # gobba del garrese
    t((0.32, 0.64, 0), (0.52, 0.74, 0), 0.22, 0.15)        # collo
    t((0.34, 0.44, 0), (0.50, 0.58, 0), 0.07, 0.10, 6)     # giogaia
    t((0.50, 0.76, 0), (0.62, 0.68, 0), 0.14, 0.12)        # testa
    t((0.62, 0.68, 0), (0.76, 0.56, 0), 0.12, 0.075)       # muso
    for s in (-1, 1):
        t((0.52, 0.82, s * 0.09), (0.56, 0.93, s * 0.19), 0.035, 0.026, 5)             # corna, in due tratti
        t((0.56, 0.93, s * 0.19), (0.64, 1.03, s * 0.17), 0.026, 0.008, 5)
        t((0.48, 0.80, s * 0.11), (0.44, 0.78, s * 0.21), 0.035, 0.012, 5)             # orecchie
        for xx, piega in ((-0.40, -0.03), (0.26, 0.03)):   # zampe con ginocchio e zoccolo
            t((xx, 0.44, s * 0.13), (xx + piega, 0.22, s * 0.13), 0.085, 0.052, 6)
            t((xx + piega, 0.22, s * 0.13), (xx, 0.05, s * 0.13), 0.052, 0.045, 6)
            t((xx, 0.05, s * 0.13), (xx + 0.02, 0.0, s * 0.13), 0.060, 0.065, 6)
    t((-0.52, 0.68, 0), (-0.62, 0.40, 0), 0.028, 0.018, 5)                              # coda col fiocco
    t((-0.62, 0.40, 0), (-0.63, 0.22, 0), 0.030, 0.045, 5)


def _nft_rosone(x, z, d, r, mat="nft_fregio"):
    """rosone: anello, otto petali e bottone."""
    kit.tube(mat, (x, z, d), (x, z, d + 0.04), r, r, seg=14)
    kit.tube("nft_muro", (x, z, d + 0.04), (x, z, d + 0.05), r * 0.78, r * 0.78, seg=12)
    for m in range(8):
        a = 2 * math.pi * m / 8
        kit.prism(mat, [(x + 0.16 * r * math.cos(a + 1.57), z + 0.16 * r * math.sin(a + 1.57)),
                        (x + 0.72 * r * math.cos(a), z + 0.72 * r * math.sin(a)),
                        (x + 0.16 * r * math.cos(a - 1.57), z + 0.16 * r * math.sin(a - 1.57))], d + 0.05, d + 0.08)
    kit.ball(mat, x, z, d + 0.07, r * 0.20, seg=6)


def nardo_fontana_toro():
    M, W, P_, F, BU, AQ = "nft_muro", "nft_bianco", "nft_pietra", "nft_fregio", "nft_buio", "nft_acqua"
    kit.frame[:] = [0, 0, -1, 0, 0, -1]                    # x locale = sinistra di chi guarda, d = verso la piazza
    sol = _collisioni_inizio()
    L, HP, HC, RA, ZA = 4.55, 6.10, 7.20, 3.10, 2.50
    # 1. Sagrato di basoli e muro a timpano con il grande arco bianco
    box("nft_piazza", -6.0, 6.0, -0.30, 0.0, -0.30, 5.0)
    box(W, -RA - 0.05, RA + 0.05, 0.0, ZA + RA + 0.05, -0.25, 0.02)                   # fondo bianco dell'arco
    box(M, -L, -RA, 0.0, ZA, -0.25, 0.12)
    box(M, RA, L, 0.0, ZA, -0.25, 0.12)
    _arco_muro(M, 0.0, ZA, RA, -L, L, HP, -0.25, 0.12, 16)
    kit.prism(M, [(-L + 0.9, HP), (L - 0.9, HP), (0.0, HC)], -0.25, 0.12)             # timpano
    sol(False)
    kit.arch_band(W, 0.0, ZA, RA + 0.12, RA + 0.12, 0.12, 0.12, 0.16, n=16)           # ghiera chiara dell'arco
    kit.arch_band(W, 0.0, ZA, RA + 0.22, RA + 0.22, 0.04, 0.12, 0.19, n=16)
    kit.prism(F, [(-0.20, ZA + RA - 0.06), (0.20, ZA + RA - 0.06), (0.28, ZA + RA + 0.52), (-0.28, ZA + RA + 0.52)], 0.12, 0.24)   # chiave
    for s in (-1, 1):
        x0, x1 = sorted((s * L, s * (L - 0.9)))
        box(M, x0, x1, 0.0, HP, 0.12, 0.20)                # piedritti in aggetto
        box(P_, x0 - 0.03, x1 + 0.03, 0.0, 0.55, 0.12, 0.25)                           # zoccolo di pietra
        box(P_, x0 - 0.05, x1 + 0.05, 0.55, 0.63, 0.12, 0.27)
        box(M, x0 - 0.03, x1 + 0.03, 2.0, 2.3, 0.20, 0.25)                             # fascia del piedritto
        box(M, x0 - 0.03, x1 + 0.03, HP - 0.42, HP - 0.30, 0.20, 0.25)                 # collarino
        box(W, x0 - 0.04, x1 + 0.04, HP, HP + 0.10, -0.25, 0.24)
        box(W, x0 - 0.07, x1 + 0.07, HP + 0.10, HP + 0.15, -0.25, 0.28)
        _nft_rosone(s * (L - 0.45), 1.42, 0.20, 0.28)
        kit.prism(W, [(s * (L - 0.9), HP), (s * (L - 0.9), HP + 0.10), (0.0, HC + 0.10), (0.0, HC)], -0.25, 0.20)   # copertina del timpano
        kit.prism(W, [(s * (L - 0.9), HP + 0.10), (s * (L - 0.9), HP + 0.15), (0.0, HC + 0.15), (0.0, HC + 0.10)], -0.25, 0.24)
        box(F, min(s * (RA + 0.30), s * (RA - 0.02)), max(s * (RA + 0.30), s * (RA - 0.02)), ZA - 0.14, ZA + 0.04, 0.12, 0.22)   # imposte dell'arco
    # 2. Gradino, vasca bassa con i pannelli, banco
    sol(True)
    box(P_, -2.85, 2.85, 0.0, 0.26, 0.02, 2.30)
    box(P_, -2.60, 2.60, 0.30, 0.80, 0.02, 1.90)
    box(P_, -2.30, 2.30, 0.80, 1.15, 0.02, 1.25)           # banco su cui poggiano edicola e nicchie
    sol(False)
    box(F, -2.90, 2.90, 0.26, 0.31, 0.02, 2.35)            # toro del gradino
    box(F, -2.66, 2.66, 0.80, 0.92, 1.76, 1.96)            # orlo modanato della vasca
    box(F, -2.63, 2.63, 0.74, 0.815, 0.02, 1.93)
    for s in (-1, 1):
        box(F, min(s * 2.66, s * 2.46), max(s * 2.66, s * 2.46), 0.80, 0.92, 1.25, 1.76)
        box(P_, min(s * 2.70, s * 2.42), max(s * 2.70, s * 2.42), 0.30, 1.02, 1.70, 1.98)   # pilastrino d'angolo
        kit.ball(F, s * 2.56, 1.14, 1.84, 0.13, seg=8)
        box(F, min(s * 2.60, s * 2.63), max(s * 2.60, s * 2.63), 0.38, 0.70, 0.30, 1.50)   # specchiatura sul fianco
    for c in (-1.62, 0.0, 1.62):                           # tre specchiature sul fronte della vasca
        box(F, c - 0.70, c + 0.70, 0.36, 0.70, 1.90, 1.93)
        box(P_, c - 0.62, c + 0.62, 0.42, 0.64, 1.93, 1.94)
        kit.prism(F, [(c - 0.16, 0.53), (c, 0.61), (c + 0.16, 0.53), (c, 0.45)], 1.94, 1.97)
    box(AQ, -2.46, 2.46, 0.84, 0.87, 1.27, 1.76)           # acqua della vasca
    box(F, -2.34, 2.34, 1.15, 1.21, 0.02, 1.29)            # cimasa del banco
    # 3. Edicola centrale: corpo ad arco, nicchia scura, fregio, medaglione, volute, mensola e toro
    box(P_, -1.33, 1.33, 1.21, 3.55, 0.02, 0.30)
    kit.half_disc(P_, 0.0, 3.55, 1.33, 0.02, 0.30, seg=16)
    box(BU, -0.75, 0.75, 2.55, 3.05, 0.30, 0.31)           # nicchia
    kit.half_disc(BU, 0.0, 3.05, 0.75, 0.30, 0.31, seg=14)
    kit.arch_band(F, 0.0, 3.05, 0.95, 0.95, 0.18, 0.30, 0.36, n=14)                    # fregio attorno alla nicchia
    kit.arch_band(F, 0.0, 3.05, 0.79, 0.79, 0.04, 0.30, 0.39, n=14)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.77, s * 0.95))
        box(F, x0, x1, 2.55, 3.05, 0.30, 0.36)
        x0, x1 = sorted((s * 1.05, s * 1.33))
        box(F, x0, x1, 1.30, 3.40, 0.30, 0.34)             # lesene dell'edicola, con base e capitello
        box(F, x0 - 0.03, x1 + 0.03, 1.21, 1.36, 0.30, 0.37)
        box(F, x0 - 0.03, x1 + 0.03, 3.30, 3.46, 0.30, 0.37)
    for m in range(11):                                    # borchie del fregio
        a = math.pi * (m + 0.5) / 11
        kit.ball(F, 0.87 * math.cos(a), 3.05 + 0.87 * math.sin(a), 0.36, 0.045, seg=4)
    kit.prism(F, [(-0.13, 3.82), (0.13, 3.82), (0.17, 4.02), (-0.17, 4.02)], 0.36, 0.42)   # chiave della nicchia
    _nft_rosone(0.0, 4.36, 0.30, 0.34)
    kit.arch_band(F, 0.0, 3.55, 1.36, 1.36, 0.12, 0.30, 0.36, n=16)                    # cornice dell'edicola
    lathe(F, 0.0, 0.18, 4.90, [(0.0, 0.16), (0.08, 0.10), (0.20, 0.17), (0.36, 0.08), (0.50, 0.03)], seg=8, squash=0.7)   # vaso in cima
    box(F, -0.92, 0.92, 2.43, 2.50, 0.30, 0.74)            # mensola del toro, a due fasce
    box(F, -0.98, 0.98, 2.50, 2.56, 0.30, 0.80)
    _nft_toro(-0.04, 2.56, 0.54, k=0.84)
    # 4. Tazza baccellata su piede, con lo zampillo e l'acqua che trabocca
    lathe(P_, 0.0, 0.84, 1.21, [(0.0, 0.40), (0.07, 0.40), (0.12, 0.30), (0.20, 0.19), (0.34, 0.15), (0.40, 0.22),
                                (0.46, 0.15), (0.60, 0.17)], seg=12)
    lathe(P_, 0.0, 0.84, 1.81, [(0.0, 0.17), (0.10, 0.42), (0.26, 0.68), (0.36, 0.76), (0.40, 0.80), (0.45, 0.80),
                                (0.45, 0.73), (0.40, 0.71)], seg=24, folds=(12, 0.09, 0.40))
    cyl(AQ, 0.0, 0.84, 2.19, 2.235, 0.715, seg=16)
    kit.tube("ferro", (0.0, 2.47, 0.62), (0.0, 2.44, 0.80), 0.025, 0.02, seg=5)        # cannella sotto il toro
    kit.tube(AQ, (0.0, 2.44, 0.80), (0.0, 2.22, 0.86), 0.018, 0.022, seg=5)            # filo d'acqua
    for s in (-1, 1):                                      # due fili che cadono dalla tazza nella vasca
        kit.tube(AQ, (s * 0.30, 2.25, 1.60), (s * 0.31, 0.86, 1.66), 0.016, 0.024, seg=5)
    # 5. Nicchie laterali con la conchiglia, il vaso con i manici, la cannella e la vaschetta
    for s in (-1, 1):
        c = s * 1.90
        box(P_, c - 0.46, c + 0.46, 1.21, 2.30, 0.02, 0.26)
        kit.half_disc(P_, c, 2.30, 0.46, 0.02, 0.26, seg=12)
        box(BU, c - 0.24, c + 0.24, 1.45, 2.25, 0.26, 0.27)
        kit.half_disc(BU, c, 2.25, 0.24, 0.26, 0.27, seg=10)
        kit.arch_band(F, c, 2.25, 0.32, 0.32, 0.07, 0.26, 0.30, n=10)
        for q in (-1, 1):
            box(F, c + q * 0.32 - 0.035, c + q * 0.32 + 0.035, 1.45, 2.25, 0.26, 0.30)
        for m in range(5):                                 # costole della conchiglia
            a = math.pi * (m + 0.5) / 5
            kit.tube(F, (c, 2.26, 0.275), (c + 0.22 * math.cos(a), 2.26 + 0.22 * math.sin(a), 0.275), 0.012, 0.03, seg=4)
        lathe(F, c, 0.34, 1.52, [(0.0, 0.07), (0.07, 0.05), (0.18, 0.12), (0.36, 0.135), (0.46, 0.07), (0.52, 0.055),
                                 (0.58, 0.09)], seg=8, squash=0.6)
        for q in (-1, 1):                                  # manici del vaso
            kit.tube(F, (c + q * 0.07, 2.04, 0.34), (c + q * 0.17, 1.98, 0.34), 0.016, 0.016, seg=4)
            kit.tube(F, (c + q * 0.17, 1.98, 0.34), (c + q * 0.13, 1.86, 0.34), 0.016, 0.016, seg=4)
        kit.tube("ferro", (c, 1.56, 0.36), (c, 1.50, 0.54), 0.02, 0.016, seg=5)
        kit.tube(AQ, (c, 1.50, 0.54), (c, 1.30, 0.58), 0.012, 0.016, seg=4)
        lathe(P_, c, 0.56, 1.21, [(0.0, 0.10), (0.04, 0.20), (0.09, 0.24), (0.09, 0.20)], seg=10)   # vaschetta
        box(F, c - 0.52, c + 0.52, 1.21, 1.31, 0.26, 0.33)
        lathe(F, c, 0.16, 2.76, [(0.0, 0.10), (0.07, 0.06), (0.16, 0.11), (0.30, 0.03)], seg=6, squash=0.7)   # pigna sopra la nicchia
    # 6. Paracarri davanti e griglia dello scolo
    for xx in (-3.6, 3.6):
        lathe(P_, xx, 3.1, 0.0, [(0.0, 0.17), (0.55, 0.14), (0.62, 0.17), (0.72, 0.10)], seg=8)
    box(BU, -0.35, 0.35, 0.0, 0.012, 2.70, 3.05)

    ob = kit.build("nardo_fontana_toro")
    _collisioni_fine("nardo_fontana_toro_collisioni")
    spec = {"nft_muro": ("rumore", 256, 0.12, 0.08), "nft_bianco": ("rumore", 256, 0.04, 0.02),
            "nft_pietra": ("rumore", 256, 0.09, 0.06), "nft_fregio": ("rumore", 256, 0.07, 0.05),
            "nft_piazza": ("conci", 256, 6, 5, 0.10, 0.80, 0.10)}
    for nome, img in _pietre_texture("nardo_ft_", 1930, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Santa Maria di Leuca, Basilica De Finibus Terrae e colonna ------------------------
# Origine: mezzo della facciata a terra (paese 486.5, -48.75); la facciata guarda a ovest sul piazzale (heading 90).
# Pianta da OSM (way 378619879): fronte largo 20.2 m, corpo profondo circa 37 m; colonna (way 378619787) 48.5 m
# davanti e 4.85 m a destra. Altezze da una foto frontale di riferimento (43 px per metro): cornicione basso a 7.0 m,
# cornicione alto a 13.5 m, attico a 14.3 m. Tutto modellato, niente foto incollate.
kit.COLORS.update({
    "lbs_pietra": (0.80, 0.69, 0.48), "lbs_lesena": (0.70, 0.60, 0.42), "lbs_chiara": (0.88, 0.80, 0.62),
    "lbs_intonaco": (0.90, 0.86, 0.76), "lbs_buio": (0.07, 0.07, 0.07), "lbs_bronzo": (0.20, 0.27, 0.22),
    "lbs_lapide": (0.90, 0.89, 0.85), "lbs_statua": (0.93, 0.92, 0.88), "lbs_gradino": (0.82, 0.80, 0.74),
})
kit.TILE.update({"lbs_pietra": 2.4, "lbs_lesena": 1.6, "lbs_chiara": 2.0, "lbs_intonaco": 5.0, "lbs_lapide": 2.0,
                 "lbs_statua": 2.0, "lbs_gradino": 3.0})


def _lbs_arco(mat, xc, w, z0, zt, d0, d1, n=10):
    """campo ad arco pieno: rettangolo fino all'imposta e mezzo tondo sopra (zt = quota della chiave)."""
    r = w / 2
    box(mat, xc - r, xc + r, z0, zt - r, d0, d1)
    kit.half_disc(mat, xc, zt - r, r, d0, d1, seg=n)


def _lbs_finestra(xc, z0, cappello=True):
    box("lbs_chiara", xc - 0.52, xc + 0.52, z0 - 0.12, z0 + 1.42, 0.0, 0.06)        # mostra
    box("legno", xc - 0.36, xc + 0.36, z0, z0 + 1.25, 0.06, 0.07)
    for xa, xb in ((xc - 0.31, xc - 0.03), (xc + 0.03, xc + 0.31)):
        box("lbs_buio", xa, xb, z0 + 0.06, z0 + 1.19, 0.07, 0.085)
    box("lbs_chiara", xc - 0.62, xc + 0.62, z0 - 0.22, z0 - 0.12, 0.0, 0.14)        # davanzale
    if cappello:
        box("lbs_chiara", xc - 0.70, xc + 0.70, z0 + 1.62, z0 + 1.74, 0.0, 0.16)    # cimasa
        box("lbs_chiara", xc - 0.58, xc + 0.58, z0 + 1.50, z0 + 1.62, 0.0, 0.09)


def leuca_basilica():
    PI, LE, K, IN, BU = "lbs_pietra", "lbs_lesena", "lbs_chiara", "lbs_intonaco", "lbs_buio"
    kit.frame[:] = [0, 0, -1, 0, 0, -1]                    # x locale = sinistra di chi guarda la facciata, d = verso il piazzale
    sol = _collisioni_inizio()
    H1, H2, HA = 7.0, 13.5, 14.3
    # 1. Volumi: fronte basso di pietra, corpo alto della facciata, chiesa e convento dietro a intonaco
    box(PI, -10.1, 10.1, 0.0, H1, -6.0, 0.0)
    box(PI, -7.0, 7.0, H1, H2, -14.0, 0.0)
    box(PI, -6.75, 6.75, H2, HA, -13.75, -0.25)            # attico
    box(IN, -13.0, 15.0, 0.0, 9.6, -37.0, -6.0)
    box(IN, -9.5, -7.0, 9.6, 12.6, -13.5, -11.0)           # campaniletto a vela dietro
    box(IN, 10.1, 15.0, 0.0, 5.6, -6.0, -1.5)              # corpo basso a sinistra, verso il convento
    # 2. Scalinata davanti e muro ad archi verso il mare
    for i in range(3):
        box("lbs_gradino", -22.0, 3.0 + 0.45 * i, 0.0, 0.42 - 0.14 * i, 0.0, 1.6 + 0.9 * i)
    box(PI, -22.0, -10.1, 0.0, 2.9, -1.2, -0.6)
    sol(False)
    for xc in (-13.4, -18.4):
        _lbs_arco(BU, xc, 2.2, 0.42, 2.45, -0.6, -0.59)
        kit.arch_band(K, xc, 1.35, 1.22, 1.22, 0.12, -0.6, -0.56, n=10)
    box(K, -22.0, -10.1, 2.9, 3.02, -1.25, -0.55)
    # 3. Ordine basso: lesene bugnate, archi ciechi, portali, lapidi, cornicione
    lesene = ((-10.1, -9.1), (-7.4, -6.25), (-3.2, -1.85), (1.85, 3.2), (6.25, 7.4), (9.1, 10.1))
    for x0, x1 in lesene:
        box(LE, x0, x1, 0.0, H1 - 0.55, 0.0, 0.14)
        for n in range(11):                                # fughe del bugnato
            box(PI, x0, x1, 0.55 + 0.55 * n, 0.59 + 0.55 * n, 0.14, 0.145)
        box(K, x0 - 0.06, x1 + 0.06, 0.0, 0.35, 0.0, 0.20)
        box(K, x0 - 0.06, x1 + 0.06, H1 - 0.85, H1 - 0.55, 0.0, 0.20)
    box(K, -10.25, 10.25, H1 - 0.55, H1 - 0.30, -0.1, 0.16)                           # architrave
    box(K, -10.40, 10.40, H1 - 0.30, H1, -0.1, 0.34)                                 # cornicione
    box(K, -10.30, 10.30, H1 - 0.36, H1 - 0.30, -0.1, 0.26)
    for xc in (-4.8, 4.8):                                 # archi ciechi delle campate laterali
        kit.arch_band(K, xc, 4.45, 1.48, 1.48, 0.10, 0.0, 0.05, n=12)
        for s in (-1, 1):
            box(K, xc + s * 1.43 - 0.05, xc + s * 1.43 + 0.05, 0.35, 4.45, 0.0, 0.05)
    kit.arch_band(K, 0.0, 4.50, 1.50, 1.50, 0.14, 0.0, 0.08, n=12)                    # arco della campata centrale
    for s in (-1, 1):
        box(K, s * 1.43 - 0.07, s * 1.43 + 0.07, 0.42, 4.50, 0.0, 0.08)
    _lbs_arco(BU, 0.0, 2.36, 0.42, 4.34, 0.0, 0.02)                                  # portale centrale
    box("lbs_bronzo", -1.18, 1.18, 0.42, 3.05, 0.02, 0.05)                           # porta di bronzo
    box(BU, -0.012, 0.012, 0.42, 3.05, 0.05, 0.055)
    kit.half_disc("lbs_bronzo", 0.0, 3.16, 1.18, 0.02, 0.04, seg=10)                  # lunetta
    box(K, -1.30, 1.30, 3.05, 3.17, 0.02, 0.09)
    box("lbs_lapide", -0.95, 0.95, 4.82, 5.12, 0.0, 0.04)                            # targa col titolo
    kit.prism(K, [(-0.30, 6.05), (0.30, 6.05), (0.30, 5.62), (0.0, 5.32), (-0.30, 5.62)], 0.0, 0.10)   # stemma in chiave
    box(K, -0.22, 0.22, 6.07, 6.22, 0.0, 0.10)
    for s in (-1, 1):
        kit.tube("lbs_lapide", (s * 1.02, 4.42, 0.0), (s * 1.02, 4.42, 0.05), 0.20, 0.20, seg=10)   # stemmini ai lati
        xc = s * 8.25                                      # porte delle campate estreme
        _lbs_arco(BU, xc, 1.80, 0.0, 3.25, 0.0, 0.02)
        kit.arch_band(K, xc, 2.35, 1.02, 1.02, 0.12, 0.0, 0.06, n=10)
        for q in (-1, 1):
            box(K, xc + q * 0.96 - 0.06, xc + q * 0.96 + 0.06, 0.0, 2.35, 0.0, 0.06)
    box("legno", 7.40, 9.10, 0.0, 2.2, 0.02, 0.05)                                   # portone del museo, a sinistra
    for xc, w in ((4.8, 1.08), (-3.95, 1.08), (-5.75, 0.92)):                        # lapidi
        box("lbs_lapide", xc - w / 2, xc + w / 2, 2.05, 3.60, 0.0, 0.04)
        for n in range(9):
            box(LE, xc - w / 2 + 0.10, xc + w / 2 - 0.10, 2.22 + 0.15 * n, 2.25 + 0.15 * n, 0.04, 0.045)
    # 4. Ordine alto: lesene, finestre su due piani, cornicione, attico e croce
    for x0, x1 in ((-7.0, -5.55), (-2.65, -1.4), (1.4, 2.65), (5.55, 7.0)):
        box(LE, x0, x1, H1, H2 - 0.60, 0.0, 0.12)
        box(K, x0 - 0.05, x1 + 0.05, H1, H1 + 0.30, 0.0, 0.17)
        box(K, x0 - 0.05, x1 + 0.05, H2 - 1.75, H2 - 1.50, 0.0, 0.17)                # collarino
        box(K, x0 - 0.05, x1 + 0.05, H2 - 0.90, H2 - 0.60, 0.0, 0.17)
    box(K, -7.15, 7.15, H2 - 0.60, H2 - 0.32, -0.1, 0.14)
    box(K, -7.40, 7.40, H2 - 0.32, H2, -0.1, 0.42)                                   # cornicione alto
    box(K, -7.28, 7.28, H2 - 0.40, H2 - 0.32, -0.1, 0.30)
    box(K, -6.85, 6.85, HA - 0.10, HA, -13.85, -0.15)                                # copertina dell'attico
    for x0, x1 in ((-6.75, -5.4), (-2.6, -1.45), (1.45, 2.6), (5.4, 6.75)):
        box(K, x0, x1, H2, HA - 0.10, -0.25, -0.19)
    for xc in (-4.1, 0.0, 4.1):
        _lbs_finestra(xc, 7.75)
        _lbs_finestra(xc, 11.05, cappello=False)
        box(K, xc - 0.62, xc + 0.62, 12.42, 12.52, 0.0, 0.10)
    kit.tube("ferro", (0.0, HA, -0.6), (0.0, HA + 1.75, -0.6), 0.05, 0.04, seg=6)     # croce di ferro
    kit.tube("ferro", (-0.62, HA + 1.25, -0.6), (0.62, HA + 1.25, -0.6), 0.04, 0.04, seg=6)
    lathe("ferro", 0.0, -0.6, HA, [(0.0, 0.16), (0.30, 0.10), (0.42, 0.20), (0.55, 0.05)], seg=8)
    for xc in (-2.0, 2.0):                                 # i due angeli sul cornicione basso (x locale = -x del modello)
        _ngu_statua(math.radians(-90), 0.20, H1, 1.45, mat="lbs_statua", centro=(-xc, 0.0))
    kit.frame[:] = [0, 0, -1, 0, 0, -1]
    # 5. Colonna con la statua della Madonna, nel piazzale
    kit.frame[:] = [4.85, -48.5, -1, 0, 0, -1]
    sol(True)
    box(PI, -1.5, 1.5, 0.0, 0.30, -1.5, 1.5)
    box(PI, -1.2, 1.2, 0.30, 2.60, -1.2, 1.2)
    box(K, -1.3, 1.3, 2.60, 2.85, -1.3, 1.3)
    lathe(K, 0.0, 0.0, 2.85, [(0.0, 0.85), (0.18, 0.80), (0.30, 0.62), (0.42, 0.66), (0.50, 0.56)], seg=14)
    lathe(PI, 0.0, 0.0, 3.35, [(0.0, 0.56), (2.0, 0.55), (5.6, 0.47)], seg=14)
    sol(False)
    lathe(K, 0.0, 0.0, 8.95, [(0.0, 0.47), (0.10, 0.52), (0.18, 0.47), (0.55, 0.56), (0.80, 0.78), (0.92, 0.82),
                              (0.92, 0.60)], seg=12, folds=None)
    for q in range(4):                                     # volute del capitello
        a = math.radians(45 + 90 * q)
        kit.frame[:] = [4.85, -48.5, math.cos(a), math.sin(a), -math.sin(a), math.cos(a)]
        _ngu_voluta(0.78, 9.68, 0.20, -0.07, 0.07, 1, v=1, n=7, mat=K)
    for n in range(4):                                     # fasce del basamento
        kit.frame[:] = [4.85, -48.5, -1, 0, 0, -1]
        box(K, -1.22, 1.22, 0.80 + 0.5 * n, 0.84 + 0.5 * n, -1.22, 1.22)
    _ngu_statua(math.radians(-90), 0.0, 9.87, 1.75, mat="lbs_statua", centro=(4.85, -48.5))
    kit.frame[:] = [0, 0, -1, 0, 0, -1]

    ob = kit.build("leuca_basilica")
    _collisioni_fine("leuca_basilica_collisioni")
    spec = {"lbs_pietra": ("conci", 256, 10, 4, 0.07, 0.84, 0.14), "lbs_lesena": ("conci", 256, 8, 2, 0.08, 0.78, 0.16),
            "lbs_chiara": ("rumore", 256, 0.06, 0.04), "lbs_intonaco": ("rumore", 256, 0.04, 0.02),
            "lbs_lapide": ("rumore", 256, 0.03, 0.02), "lbs_statua": ("rumore", 256, 0.04, 0.03),
            "lbs_gradino": ("conci", 256, 4, 3, 0.05, 0.88, 0.06)}
    for nome, img in _pietre_texture("leuca_bas_", 1755, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


WHAT = {
    "lecce_santa_croce": lecce_santa_croce,
    "corigliano_castello": corigliano_castello,
    "melpignano_convento": melpignano_convento,
    "copertino_castello": copertino_castello,
    "castro_castello": castro_castello,
    "castro_cattedrale": castro_cattedrale,
    "castro_torrione": castro_torrione,
    "castro_porto_vecchio": castro_porto_vecchio,
    "castro_zinzulusa": castro_zinzulusa,
    "gallipoli_castello": gallipoli_castello,
    "gallipoli_fontana_greca": gallipoli_fontana_greca,
    "nardo_piazza": nardo_piazza,
    "leuca_basilica": leuca_basilica,
    "nardo_fontana_toro": nardo_fontana_toro,
}

name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
