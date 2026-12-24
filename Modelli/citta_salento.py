"""
Nuovi monumenti e luoghi delle citta' del Salento (pipeline kit.py + arredi CC0 Poly Haven):
- lecce_santa_croce   : Basilica di Santa Croce (Lecce) — facciata barocca e pianta sulla sagoma OSM
- corigliano_castello : Castello de' Monti (Corigliano d'Otranto) — pianta OSM, 4 torrioni, fossato, ponte, facciata barocca 1667, cortile
- melpignano_convento : Convento degli Agostiniani + Piazza della Pizzica (Melpignano)
- soleto_guglia       : Guglia di Raimondello (Soleto) — torre gotica di 43 m: carparo, due ordini di bifore, balaustra, lanterna ottagonale aperta e cupola a maioliche
- gallipoli_castello  : Castello di Gallipoli — torri tonde, torrione poligonale, Rivellino ed ex mercato coperto
- otranto_cattedrale  : Cattedrale di Otranto — facciata col rosone, portale barocco e Torre Campanaria
- nardo_piazza        : Piazza Salandra (Nardò) — guglia dell'Immacolata, Sedile, San Trifone, Palazzo di Città e case intorno
- copertino_castello  : Castello di Copertino (1540) — fortezza stellare sulla sagoma OSM, fossato, ponte, portale, cortile e maschio
- castro_cattedrale   : Cattedrale dell'Annunziata (Castro) — transetto col rosone, portico, torre dell'orologio, facciata
- castro_torrione     : Torre Capanne e mura (Castro) — torrione, muri di pietrame, salita, blocchi messapici
- castro_porto_vecchio: Porto vecchio di Castro Marina — muro con gli archi dei depositi, blocco di tufo, colonna, scalo
- castro_zinzulusa    : Grotta Zinzulusa (Castro) — volta di roccia a strapiombo con le stalattiti, imbocco, approdo e sentiero
- nardo_piazza        : Piazza Salandra a Nardò — Guglia dell'Immacolata a cinque ordini con i santi e la statua in cima
- nardo_fontana_toro  : Fontana del Toro a Nardò — muro a timpano, arco bianco, edicola col toro, tazza, vasca
- nardo_san_domenico  : Chiesa di San Domenico a Nardò — facciata di colonne ed erme, ordine alto coi santi, transetto, campanile
- leuca_basilica      : Basilica De Finibus Terrae a Leuca — facciata a due ordini, angeli, croce, colonna nel piazzale
- gallipoli_fontana_greca: Fontana Greca di Gallipoli — facciata antica coi rilievi modellati, attico, vasca
- gallipoli_castello  : Castello Angioino di Gallipoli — cortine a scarpa, torri tonde, torrione poligonale, Rivellino
- castro_castello     : Castello Aragonese di Castro — pianta OSM, torre tonda, torrione, bastione sulla piazza, portale e cortile
- galatina_torre_orologio: Torre dell'Orologio di Galatina (1861) — fronte a bugnato, attico, orologio tra le volute, campane

Uso:
    blender -b --python Tools/blender_landmark.py -- crea <id>       (una volta sola)
    blender -b Modelli/<id>.blend --python Modelli/citta_salento.py
    blender -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta
"""
import contextlib
import math
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from scultura import (pietre_texture as _pietre_texture, collisioni_inizio as _collisioni_inizio,  # noqa: E402
                       collisioni_fine as _collisioni_fine, arco_muro as _arco_muro)
from kit import box, prism, wedge, slab, disc, half_disc, arch_band, arc_pts, lathe, cyl, ball, tube  # noqa: E402


# Santa Croce (Lecce): conci (texture propria, Tools/modelli/lecce_santa_croce_texture.py), pietra liscia dei membri scolpiti, fondi dei fregi
kit.COLORS["sc_pietra"] = (0.865, 0.77, 0.625)
kit.COLORS["sc_liscia"] = (0.88, 0.795, 0.66)
kit.COLORS["sc_fregio"] = (0.72, 0.615, 0.475)                         # fondo dei fregi e delle specchiature
kit.COLORS["sc_girali"] = (0.81, 0.71, 0.565)                          # fondi tutti a girali
kit.COLORS["sc_scolpito"] = (0.855, 0.76, 0.62)                       # figure e capitelli
kit.COLORS["sc_fusto"] = (0.87, 0.78, 0.64)                           # fusti scanalati
kit.COLORS["sc_ombra"] = (0.52, 0.42, 0.30)                           # soffitti e fondi delle nicchie
kit.COLORS["sc_vetro"] = (0.06, 0.075, 0.10)
kit.COLORS["sc_porta"] = (0.31, 0.20, 0.13)
kit.COLORS["sc_scritta"] = (0.33, 0.26, 0.19)
kit.TILE.update({"sc_fregio": 1.4, "sc_girali": 1.5, "sc_scolpito": 1.4, "sc_fusto": 0.55, "sc_ombra": 1.6, "sc_porta": 1.0})
kit.FLAT_SHEETS += ("sc_scritta",)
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


SC_K = 1.045               # dalle unità lette sulle foto ai metri (la fronte OSM è 23,7 m)


def _sc_facciata(sol):
    """Facciata di Santa Croce in unità di foto: x dal centro, z dal piano in cima alla gradinata, muro a d = 0.25.
    Le quote vengono da quattro foto con la fotocamera ricostruita (Tools/sorgenti/lecce_santa_croce/misure.json)."""
    S, C, F, SC, FU, OM, VE, PO, GI = "sc_pietra", "sc_liscia", "sc_fregio", "sc_scolpito", "sc_fusto", "sc_ombra", "sc_vetro", "sc_porta", "sc_girali"
    G, B, ST = scultura.figure(), scultura.bestiario(), scultura.santi()
    posa, arco, nastro, chiocciola, curva, tornito = scultura.posa, scultura.arco, scultura.nastro, scultura.chiocciola, scultura.curva, scultura.tornito
    L = scultura.leggera
    TESTINA, PUTTO, STEMMA, CHERUBINO = L("testina", 480), L("putto_ala", 950), L("stemma", 520), L("cherubino", 640)
    SEDUTI = [L("seduto_" + n, 800) for n in ("palla", "libro", "mani")]
    M = 0.25                                                               # filo del muro
    PI = math.pi

    def dentelli(x0, x1, z0, z1, d0, d1, passo=0.2, mat=C):
        n = max(1, round((x1 - x0) / passo))
        for i in range(n):
            c = x0 + (x1 - x0) * (i + 0.5) / n
            box(mat, c - passo * 0.3, c + passo * 0.3, z0, z1, d0, d1)

    def gradoni(x, z0, z1, h0, h1, d0, d1, n=4, mat=C):
        """cornice di un risalto che si allarga verso l'alto a gradini."""
        for i in range(n):
            q = i / (n - 1)
            hw, d = h0 + (h1 - h0) * q, d0 + (d1 - d0) * q
            box(mat, x - hw, x + hw, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, M, d)
            if 0 < i < n:                                                      # dentelli sotto ogni gradino, anche sui fianchi
                q = (i - 1) / (n - 1)
                a, b, za = h0 + (h1 - h0) * q, d0 + (d1 - d0) * q, z0 + (z1 - z0) * i / n
                dentelli(x - a, x + a, za - 0.09, za, b, b + (d1 - d0) / (n - 1) * 0.7, 0.19)
                for s in (-1, 1):
                    for w in range(3):
                        c = b - 0.12 - 0.26 * w
                        box(mat, *sorted((x + s * a, x + s * (a + (h1 - h0) / (n - 1) * 0.7))), za - 0.09, za, c - 0.06, c + 0.06)

    def fiamma(x, z, d, k=1.0):
        """vaso col melograno e la fiamma, alto 1."""
        lathe(SC, x, d, z, [(0.0, 0.13), (0.05, 0.13), (0.10, 0.06), (0.17, 0.10), (0.30, 0.19), (0.45, 0.20), (0.58, 0.12), (0.63, 0.07), (0.68, 0.10), (0.80, 0.09), (1.0, 0.01)], k, 10)

    # ======== gradinata e muro dell'ordine basso, coi vani di porte e oculi ========
    sol(True)
    for i in range(5):
        box("basolato", -11.75, 11.6 + 0.36 * i, -0.718, -0.1436 * i, -0.5, 1.7 + 0.36 * i)
    for s in (-1, 1):
        def X(a, b):
            return (s * a, s * b) if s > 0 else (s * b, s * a)
        box(S, *X(1.14, 4.5), 0, 10.5, -0.6, M)
        box(S, *X(0, 1.14), 4.63, 10.5, -0.6, M)
        box(S, *X(4.5, 5.385), 0, 2.27, -0.6, M)
        box(S, *X(6.585, 7.5), 0, 2.27, -0.6, M)
        box(S, *X(4.5, 7.5), 2.27, 4.5, -0.6, M)
        sol(False)
        scultura.muro_tondo(S, s * 5.99, 5.62, 0.98, *X(4.5, 7.5), 4.5, 6.75, -0.6, M, 12)
        sol(True)
        box(S, *X(4.5, 11.3), 3.9, 6.8, -0.62, -0.42)                          # tompagno dietro gli oculi: serve alle collisioni
        box(S, *X(4.5, 7.5), 6.75, 10.5, -0.6, M)
        box(S, *X(7.5, 11.3), 0, 4.0, -0.6, M)
        sol(False)
        scultura.muro_tondo(S, s * 9.53, 5.03, 0.85, *X(7.5, 11.3), 4.0, 6.1, -0.6, M, 12)
        sol(True)
        box(S, *X(7.5, 11.3), 6.1, 10.5, -0.6, M)
        box(PO, *X(5.385, 6.585), 0, 2.27, -0.1, 0.06)
    box(PO, -1.14, 1.14, 0, 4.63, -0.1, 0.10)
    sol(False)

    # ======== ordine basso: sei colonne lisce su dadi scanalati, capitelli figurati ========
    COL = (4.05, 7.95, 10.9)
    for a in COL:
        for x in (-a, a):
            sol(True)
            prism(C, [(x - 0.70, 0), (x + 0.70, 0), (x + 0.60, 0.60), (x - 0.60, 0.60)], M, 1.32)
            sol(False)
            for i in range(7):                                             # baccellature del dado
                q = -0.54 + 0.18 * i
                kit.tube(C, (x + q * 1.12, 0.10, 1.33), (x + q * 0.98, 0.54, 1.33), 0.055, 0.05, seg=6)
            box(C, x - 0.72, x + 0.72, 0, 0.08, M, 1.40)
            box(C, x - 0.65, x + 0.65, 0.60, 0.70, M, 1.36)
            lathe(C, x, 0.72, 0.70, [(0.0, 0.48), (0.05, 0.51), (0.10, 0.47), (0.13, 0.41), (0.17, 0.44), (0.21, 0.42), (0.25, 0.355)], seg=20)
            sol(True)
            lathe(C, x, 0.72, 0.95, [(0.0, 0.345), (2.0, 0.342), (5.46, 0.322)], seg=16)
            sol(False)
            lathe(C, x, 0.72, 6.40, [(0.0, 0.322), (0.03, 0.36), (0.07, 0.36), (0.10, 0.322)], seg=16)
            box(C, x - 0.42, x + 0.42, 0, 6.50, M, 0.37)                       # parasta dietro la colonna
            box(SC, x - 0.52, x + 0.52, 6.50, 7.35, M, 0.44)
            posa(SC, B["capitello_figure"], x, 6.50, 0.72, 1.0, kz=0.92)
            scultura.abaco(C, x, 0.72, 7.45, 7.56, 0.66)
            # risalto della trabeazione
            box(C, x - 0.42, x + 0.42, 7.55, 7.75, M, 1.10)
            box(C, x - 0.46, x + 0.46, 7.75, 7.92, M, 1.14)
            box(C, x - 0.56, x + 0.56, 7.92, 8.00, M, 1.24)
            box(F, x - 0.37, x + 0.37, 8.00, 8.75, M, 1.00)
            posa(SC, TESTINA, x, 8.42, 0.99, 0.86)
            gradoni(x, 8.75, 9.27, 0.46, 0.95, 1.10, 1.58)
    for x0, x1, n in ((-10.48, -8.37, 3), (-7.53, -4.47, 4), (-3.63, 3.63, 9), (4.47, 7.53, 4), (8.37, 10.48, 3)):
        box(C, x0, x1, 7.35, 7.60, M, 0.46)
        box(C, x0, x1, 7.60, 7.88, M, 0.52)
        dentelli(x0, x1, 7.88, 7.94, M, 0.58, 0.13)
        box(C, x0, x1, 7.94, 8.00, M, 0.62)
        box(GI, x0, x1, 8.00, 8.74, M, 0.44)
        box(C, x0, x1, 8.74, 8.86, M, 0.58)
        dentelli(x0, x1, 8.86, 9.00, M, 0.74, 0.19)
        box(C, x0, x1, 9.00, 9.12, M, 0.92)
        dentelli(x0, x1, 9.03, 9.13, 0.92, 1.03, 0.24)
        box(C, x0, x1, 9.13, 9.27, M, 1.10)
        p = (x1 - x0) / n
        for i in range(n):                                                     # archetti pensili con la rosetta
            c = x0 + p * (i + 0.5)
            scultura.arco_muro(C, c, 6.95, p / 2 - 0.07, c - p / 2, c + p / 2, 7.35, M, 0.42, 7)
            posa(SC, B["fiore"], c, 7.00, M, 0.62)
            lathe(SC, c - p / 2, 0.34, 6.72, [(0.0, 0.02), (0.10, 0.09), (0.23, 0.10)], seg=8)
    # fregio: sirene fra i girali, leoni alla fonte, sirene col vaso e grifoni, angeli col cartiglio
    for s in (-1, 1):
        c = s * 9.425
        for e in (-1, 1):
            posa(SC, B["girale"], c + e * 0.74, 8.37, 0.43, 1.05, e)
        posa(SC, B["sirena"], c + 0.05, 8.04, 0.43, 1.02)
        c = s * 6.0
        posa(SC, B["vaso_fregio"], c, 8.03, 0.43, 1.15)
        for e in (-1, 1):
            if s < 0:
                posa(SC, B["leone_passante"], c + e * 0.66, 8.03, 0.43, 1.10, -e)
                posa(SC, B["girale"], c + e * 1.24, 8.37, 0.43, 1.0, e)
            else:
                posa(SC, B["sirena"], c + e * 0.60, 8.04, 0.43, 1.02, -e)
                posa(SC, B["grifone"], c + e * 1.24, 8.04, 0.40, 0.66)
    for x in (-3.0, -1.8, -0.6, 0.6, 1.8, 3.0):
        posa(SC, B["angelo_cartiglio"], x, 8.03, 0.43, 0.96)
    box(C, -3.5, 3.5, 8.20, 8.45, 0.44, 0.62)
    kit.inscription("TEMPLVM HOC DEO CRVCIS VEXILLO DICATVM", -3.4, 3.4, 8.325, 0.17, 0.628, "sc_scritta", 3)
    kit.inscription("M·D·LXXXII", -0.55, 0.55, 7.74, 0.14, 0.526, "sc_scritta", 3)

    # ======== balconata: telamoni e bestie, soletta, balaustra, putti ========
    PIL = (-11.0, -9.41, -7.83, -5.92, -3.94, -1.93, 0.0, 1.93, 3.94, 5.92, 7.83, 9.41, 11.0)
    CHI = (("telamone_lato", 1), ("pantera", 1), ("telamone_lato", -1), ("grifone", 1), ("telamone_su", 1), ("drago", 1), ("grifone", -1), ("leone", 1),
           ("telamone_ginocchio", 1), ("orso", 1), ("turco", 1), ("ippogrifo", 1), ("telamone_lato", -1))
    for x, (nome, s) in zip(PIL, CHI):
        box(C, x - 0.42, x + 0.42, 9.27, 9.33, M, 1.52)
        if min(abs(abs(x) - a) for a in COL) > 0.3:                            # mensola sotto le bestie, dove il cornicione non risalta
            wedge(C, x - 0.34, x + 0.34, [(M, 8.75), (0.60, 8.80), (1.05, 9.00), (1.45, 9.12), (1.48, 9.27), (M, 9.27)])
        posa(SC, B[nome], x, 9.33, 1.34, 1.08, s, kz=1.02)
        box(C, x - 0.26, x + 0.26, 9.33, 10.22, M, 0.62)
        wedge(C, x - 0.24, x + 0.24, [(M, 10.20), (1.10, 10.20), (1.30, 10.33), (1.76, 10.36), (1.78, 10.48), (M, 10.48)])
    sol(True)
    box(C, -11.34, 11.34, 10.48, 10.70, -0.6, 1.90)
    sol(False)
    box(OM, -11.2, 11.2, 10.455, 10.48, M, 1.70)
    box(C, -11.40, 11.40, 10.64, 10.70, M, 1.96)
    dentelli(-11.3, 11.3, 10.51, 10.61, 1.90, 1.95, 0.24, SC)
    for a, b in zip(PIL, PIL[1:]):
        posa(SC, B["foglia_soffitto"], (a + b) / 2, 10.46, 1.12, 0.92, inc=PI / 2)
    box(C, -11.30, 11.30, 10.70, 10.82, 1.60, 1.86)
    sol(True)
    box(C, -11.34, 11.34, 11.68, 11.86, 1.56, 1.90)
    for s in (-1, 1):                                                          # risvolti della balaustra
        x0, x1 = sorted((s * 11.02, s * 11.34))
        box(C, x0, x1, 11.68, 11.86, M, 1.56)
        box(C, x0, x1, 10.70, 11.68, M, 0.45)
    sol(False)
    for s in (-1, 1):
        for d in (0.72, 1.0, 1.28):
            lathe(C, s * 11.18, d, 10.70, [(0.0, 0.10), (0.08, 0.10), (0.12, 0.06), (0.36, 0.125), (0.60, 0.055), (0.86, 0.10), (0.98, 0.10)], seg=8)
    for x in PIL:
        box(C, x - 0.185, x + 0.185, 10.82, 11.68, 1.60, 1.86)
        box(F, x - 0.12, x + 0.12, 10.92, 11.58, 1.86, 1.865)
        posa(SC, B["fiore"], x, 11.42, 1.86, 0.5)
        posa(SC, B["alloro"], x, 11.12, 1.86, 0.9, giro=PI / 2)
    for a, b in zip(PIL, PIL[1:]):
        a, b = a + 0.185, b - 0.185
        for q in (0.20, 0.80):
            lathe(C, a + (b - a) * q, 1.73, 10.82, [(0.0, 0.12), (0.05, 0.12), (0.09, 0.07), (0.20, 0.135), (0.32, 0.15), (0.48, 0.09), (0.60, 0.055), (0.66, 0.085), (0.72, 0.06), (0.80, 0.12), (0.86, 0.12)], seg=10)
        c = (a + b) / 2                                                       # erma piatta fra i due balaustri
        prism(C, [(c - 0.09, 10.82), (c + 0.09, 10.82), (c + 0.17, 11.36), (c - 0.17, 11.36)], 1.66, 1.80)
        box(C, c - 0.20, c + 0.20, 11.58, 11.68, 1.62, 1.84)
        posa(SC, B["testina_piccola"], c, 11.45, 1.74, 1.0)
        for s in (-1, 1):
            chiocciola(SC, c + s * 0.13, 11.30, 0.10, 1.78, 1.84, s, 1.2, 0.34)
    for i, x in enumerate(PIL):
        if i % 2:
            posa(SC, PUTTO, x, 11.86, 1.68, 0.95, 1 if x < 0 else -1)
        else:
            posa(SC, SEDUTI[i % 3], x, 11.86, 1.68, 1.0, 1 if x < 0 else -1)

    # ======== portale: colonne binate in diagonale, trabeazione spezzata, scudo ========
    for i in range(2):                                                         # battenti con le specchiature
        x0 = -1.10 + 1.12 * i
        for z0, z1 in ((0.18, 1.10), (1.24, 2.30), (2.44, 3.50), (3.64, 4.50)):
            box(PO, x0 + 0.10, x0 + 0.98, z0, z1, 0.10, 0.15)
            box(PO, x0 + 0.22, x0 + 0.86, z0 + 0.12, z1 - 0.12, 0.15, 0.19)
    posa(PO, STEMMA, 0, 3.05, 0.17, 0.62)
    for s in (-1, 1):
        def X(a, b):
            return (s * a, s * b) if s > 0 else (s * b, s * a)
        box(C, *X(1.10, 1.24), 0, 4.70, M, 0.52)                               # stipite
        box(F, *X(1.24, 1.42), 0, 4.70, M, 0.44)
        for i in range(17):                                                   # greca
            z = 0.16 + 0.27 * i
            box(C, *X(1.27, 1.39), z, z + 0.05, 0.44, 0.48)
            box(C, *X(1.27, 1.31) if i % 2 else X(1.35, 1.39), z, z + 0.27, 0.44, 0.48)
        box(C, *X(1.42, 3.20), 0, 4.96, M, 0.42)                               # fondale
        sol(True)
        for x0, x1, d in ((1.98, 2.76, 1.34), (1.26, 1.98, 1.64)):               # dadi
            box(C, *X(x0, x1), 0, 1.40, M, d)
            sol(False)
            box(C, *X(x0 - 0.05, x1 + 0.05), 0, 0.16, M, d + 0.06)
            box(C, *X(x0 - 0.05, x1 + 0.05), 1.36, 1.51, M, d + 0.06)
            box(F, *X(x0 + 0.13, x1 - 0.13), 0.30, 1.22, d, d + 0.004)
            posa(SC, B["fiore"], s * (x0 + x1) / 2, 0.98, d, 1.0)
            posa(SC, B["girale"], s * (x0 + x1) / 2, 0.55, d, 0.75, s)
            sol(True)
        sol(False)
        for x, d in ((2.38, 0.98), (1.62, 1.28)):
            x *= s
            lathe(C, x, d, 1.51, [(0.0, 0.26), (0.05, 0.27), (0.09, 0.22), (0.13, 0.24), (0.17, 0.20)], seg=12)
            lathe(F, x, d, 1.68, [(0.0, 0.185), (0.90, 0.185)], seg=12)
            for j in range(3):
                for q in range(5):
                    t = 2 * PI * (q + 0.5 * (j % 2)) / 5
                    ball(SC, x + 0.17 * math.cos(t), 1.84 + 0.28 * j, d + 0.17 * math.sin(t), 0.075, 6)
            lathe(C, x, d, 2.56, [(0.0, 0.19), (0.03, 0.225), (0.07, 0.225), (0.10, 0.19)], seg=12)
            lathe(FU, x, d, 2.66, [(0.0, 0.185), (1.86, 0.168)], seg=12)
            posa(SC, G["capitello"], x, 4.50, d, 0.92, kz=1.0)
            scultura.abaco(C, x, d, 4.90, 4.97, 0.27)
        for z in (1.62, 3.20):                                                # nicchiette coi santi dietro le colonne
            box(OM, *X(1.72, 2.30), z, z + 1.32, 0.42, 0.425)
            posa(SC, L("santo" if z < 2 else "santa", 700), s * 2.01, z, 0.60, 0.68, s)
        gradi = ((4.96, 5.10, 0.00), (5.10, 5.22, 0.04), (5.52, 5.60, 0.06), (5.60, 5.70, 0.13), (5.70, 5.81, 0.20))
        for z0, z1, e in gradi:
            box(C, *X(1.30 - e, 2.68 + e), z0, z1, M, 1.52 + e)
        box(F, *X(1.32, 2.66), 5.22, 5.52, M, 1.50)
        for x in (1.60, 2.36):
            posa(SC, B["testina_piccola"], s * x, 5.36, 1.49, 1.05)
        box(C, *X(2.70, 3.38), 4.96, 5.22, M, 0.55)
        box(F, *X(2.70, 3.34), 5.22, 5.50, M, 0.50)
        box(C, *X(2.70, 3.50), 5.50, 5.72, M, 0.72)
        chiocciola(C, s * 3.18, 4.55, 0.34, M, 0.50, s, 1.5, 0.26)
        nastro(C, [(s * x, z) for x, z in curva([(3.46, 4.50), (3.36, 3.6), (3.24, 2.6), (3.30, 1.7)])], 0.16, M, 0.46)
        # sopra la trabeazione: dadi col cartoccio e melograni in fiamme
        box(C, *X(1.70, 2.30), 5.81, 6.42, 0.55, 1.30)
        box(C, *X(1.63, 2.37), 6.42, 6.53, 0.50, 1.38)
        posa(SC, STEMMA, s * 2.0, 7.05, 0.95, 1.08)
        fiamma(s * 1.24, 5.81, 1.25, 1.05)
        fiamma(s * 2.74, 5.81, 1.15, 1.05)
        chiocciola(C, s * 0.98, 6.36, 0.34, 0.30, 0.72, s, 1.5, 0.26)
        posa(SC, SEDUTI[2], s * 1.05, 6.70, 0.62, 0.95, -s)
    for z0, z1, d in ((4.63, 4.80, 0.52), (4.80, 4.96, 0.60), (5.42, 5.52, 0.62), (5.52, 5.62, 0.76), (5.62, 5.74, 0.90)):
        box(C, -1.30, 1.30, z0, z1, M, d)
    box(F, -1.30, 1.30, 4.96, 5.42, M, 0.50)
    for i in range(5):
        posa(SC, B["conchiglia"], -1.0 + 0.5 * i, 5.18, 0.49, 0.52)
    box(C, -0.62, 0.62, 5.74, 6.45, M, 0.80)
    box(C, -0.74, 0.74, 6.42, 6.55, M, 0.90)
    posa(SC, CHERUBINO, 0, 6.12, 0.80, 0.85)
    posa(SC, ST["stemma_corona"], 0, 7.32, 0.46, 1.62)
    for i in range(18):                                                       # serto attorno allo scudo
        t = -PI / 2 + 2 * PI * (i + 0.5) / 18
        posa(SC, B["alloro"], 0.86 * math.cos(t), 7.28 + 0.80 * math.sin(t), M, 1.0, giro=t + PI / 2)

    # ======== porte laterali, oculi grandi e piccoli ========
    for s in (-1, 1):
        x = s * 5.985
        for i in range(2):
            for z0, z1 in ((0.12, 0.75), (0.85, 1.45), (1.55, 2.15)):
                box(PO, x - 0.54 + 0.58 * i, x - 0.04 + 0.58 * i, z0, z1, 0.06, 0.11)
        for e in (-1, 1):
            x0, x1 = sorted((x + e * 0.58, x + e * 0.70))
            box(C, x0, x1, 0, 2.38, M, 0.48)
            x0, x1 = sorted((x + e * 0.70, x + e * 0.84))
            box(C, x0, x1, 0, 2.52, M, 0.40)
            x0, x1 = sorted((x + e * 0.84, x + e * 1.02))
            box(C, x0, x1, 1.95, 2.60, M, 0.40)                               # orecchie
            chiocciola(SC, x + e * 0.94, 2.78, 0.17, M, 0.55, e, 1.4, 0.3)
            fiamma(x + e * 0.86, 3.84, 0.46, 0.62)
            chiocciola(C, x + e * 1.00, 3.42, 0.20, M, 0.42, e, 1.4, 0.28)
        box(C, x - 0.70, x + 0.70, 2.27, 2.38, M, 0.48)
        box(C, x - 0.84, x + 0.84, 2.38, 2.52, M, 0.40)
        box(F, x - 0.80, x + 0.80, 2.52, 2.92, M, 0.38)
        for q in (-0.5, 0.5):
            posa(SC, B["girale"], x + q, 2.72, 0.37, 0.70, 1 if q > 0 else -1)
        posa(SC, B["testina_piccola"], x, 2.72, 0.37, 1.1)
        box(C, x - 1.05, x + 1.05, 2.92, 3.04, M, 0.58)
        box(C, x - 1.17, x + 1.17, 3.04, 3.20, M, 0.74)
        box(C, x - 0.86, x + 0.86, 3.20, 3.72, M, 0.44)
        box(C, x - 0.96, x + 0.96, 3.72, 3.84, M, 0.60)
        tornito(SC, x, 3.46, [(0.20, 0.43), (0.20, 0.50), (0.26, 0.53), (0.30, 0.43)], 16)
        posa(SC, B["testina_piccola"], x, 3.46, 0.43, 0.75)
        posa(SC, STEMMA, x, 4.36, 0.42, 0.98)
        # oculo grande: vetro incassato, strombo con le rose, ghirlanda
        z = 5.62
        disc(VE, x, z, 0.80, -0.20, -0.15, 24)
        tornito(C, x, z, [(0.75, -0.30), (0.75, -0.06), (0.82, 0.00), (0.86, 0.10), (0.96, 0.18), (0.98, 0.36), (1.05, 0.42), (1.13, 0.36), (1.13, 0.10)], 28)
        for i in range(16):
            t = 2 * PI * i / 16
            posa(SC, B["fiore"], x + 0.87 * math.cos(t), z + 0.87 * math.sin(t), 0.10, 0.62)
        for i in range(22):
            t = 2 * PI * i / 22
            posa(SC, B["alloro"], x + 1.12 * math.cos(t), z + 1.12 * math.sin(t), M, 0.92, giro=t + PI / 2)
        for q in (-0.25, 0.25):
            box(C, x + q - 0.02, x + q + 0.02, z - 0.72, z + 0.72, -0.15, -0.11)
            box(C, x - 0.72, x + 0.72, z + q - 0.02, z + q + 0.02, -0.15, -0.11)
        # oculo piccolo: strombo liscio a gradini
        x, z = s * 9.53, 5.03
        disc(VE, x, z, 0.50, -0.25, -0.20, 20)
        tornito(C, x, z, [(0.46, -0.35), (0.46, -0.10), (0.58, -0.08), (0.60, 0.03), (0.74, 0.06), (0.76, 0.18), (0.84, 0.22), (0.85, 0.34), (0.95, 0.34), (0.95, 0.10)], 28)
        box(C, x - 0.02, x + 0.02, z - 0.45, z + 0.45, -0.20, -0.16)
        box(C, x - 0.45, x + 0.45, z - 0.02, z + 0.02, -0.20, -0.16)
        box(C, x - 0.29, x + 0.29, 2.70, 3.12, M, 0.28)

    # ======== ordine alto: muro col rosone e le nicchie ========
    ZR = 15.67
    sol(True)
    sol(False)
    scultura.muro_tondo(S, 0, ZR, 2.14, -3.1, 3.1, 12.5, 18.8, -0.55, M, 20)
    sol(True)
    box(S, -3.1, 3.1, 12.4, 18.9, -0.62, -0.46)
    box(S, -3.1, 3.1, 10.7, 12.5, -0.55, M)
    box(S, -3.1, 3.1, 18.8, 20.35, -0.55, M)
    for s in (-1, 1):
        def X(a, b):
            return (s * a, s * b) if s > 0 else (s * b, s * a)
        box(S, *X(3.1, 5.22), 10.7, 20.35, -0.55, M)
        box(S, *X(6.48, 8.93), 10.7, 20.35, -0.55, M)
        box(S, *X(5.22, 6.48), 10.7, 12.95, -0.55, M)
        box(S, *X(5.22, 6.48), 12.95, 17.0, -0.55, -0.32)
        scultura.arco_muro(S, s * 5.85, 15.40, 0.63, *X(5.22, 6.48), 17.0, -0.32, M, 10)
        box(S, *X(5.22, 6.48), 17.0, 20.35, -0.55, M)
        sol(False)
        x = s * 2.92                                                          # porticina sulla balconata
        box(PO, x - 0.36, x + 0.36, 10.7, 12.25, M, 0.28)
        for a, b, z0, z1 in ((-0.50, -0.36, 10.7, 12.4), (0.36, 0.50, 10.7, 12.4), (-0.5, 0.5, 12.25, 12.4)):
            box(C, x + a, x + b, z0, z1, M, 0.36)
        sol(True)
    sol(False)
    # colonne scanalate con l'anello di foglie, capitelli con le aquile (dentro) e a foglie (fuori)
    CU = (4.0, 7.88)
    for a in CU:
        for x in (-a, a):
            box(C, x - 0.50, x + 0.50, 10.70, 11.85, M, 1.14)
            box(C, x - 0.56, x + 0.56, 11.75, 11.90, M, 1.20)
            box(C, x - 0.38, x + 0.38, 11.90, 18.13, M, 0.36)
            lathe(C, x, 0.68, 11.90, [(0.0, 0.41), (0.05, 0.43), (0.10, 0.39), (0.14, 0.34), (0.18, 0.37), (0.23, 0.30)], seg=16)
            lathe(FU, x, 0.68, 12.13, [(0.0, 0.295), (1.80, 0.290)], seg=16)
            posa(SC, B["anello_foglie"], x, 13.72, 0.68, 0.88, kz=1.0)
            lathe(FU, x, 0.68, 13.9, [(0.0, 0.275), (3.90, 0.250)], seg=16)
            lathe(C, x, 0.68, 17.75, [(0.0, 0.25), (0.03, 0.30), (0.08, 0.30), (0.11, 0.25)], seg=16)
            posa(SC, B["capitello_aquila" if a < 5 else "capitello_foglie"], x, 17.84, 0.68, 0.84, kz=0.98)
            scultura.abaco(C, x, 0.68, 18.90, 19.01, 0.54)
            box(C, x - 0.42, x + 0.42, 19.00, 19.17, M, 1.06)
            box(F, x - 0.37, x + 0.37, 19.17, 19.84, M, 0.98)
            posa(SC, TESTINA, x, 19.54, 0.97, 0.84)
            gradoni(x, 19.84, 20.35, 0.44, 0.90, 1.06, 1.50)
    for x0, x1, zb in ((-8.93, -8.30, 18.13), (-7.46, -4.42, 18.13), (-3.58, 3.58, 18.72), (4.42, 7.46, 18.13), (8.30, 8.93, 18.13)):
        box(C, x0, x1, zb, 18.92, M, 0.36)
        box(C, x0, x1, 18.92, 19.10, M, 0.42)
        box(C, x0, x1, 19.10, 19.20, M, 0.52)
        box(GI, x0, x1, 19.20, 19.87, M, 0.44)
        dentelli(x0, x1, 19.88, 20.00, M, 0.60, 0.17)
        box(C, x0, x1, 20.00, 20.05, M, 0.66)
        box(F, x0, x1, 20.19, 20.215, M, 0.93)
        box(C, x0, x1, 20.215, 20.35, M, 0.97)
        n = max(1, round((x1 - x0) / 0.40))
        for i in range(n):                                                    # mensoline col fiore
            c = x0 + (x1 - x0) * (i + 0.5) / n
            wedge(C, c - 0.10, c + 0.10, [(M, 20.02), (0.72, 20.02), (0.88, 20.10), (0.92, 20.215), (M, 20.215)])
        n = max(1, round((x1 - x0) / 0.60))
        for i in range(n):
            c, e = x0 + (x1 - x0) * (i + 0.5) / n, i - (n - 1) / 2
            if abs(e) < 0.4 or (n > 5 and i % 3 == 0):
                posa(SC, B["angelo_cartiglio"], c, 19.22, 0.43, 0.84)
            else:
                posa(SC, B["girale"], c, 19.53, 0.43, 1.02, 1 if e > 0 else -1)
    # rosone: vetro a ventiquattro raggi, giro di testine, di rose, di cherubini, modanatura chiara, ghirlanda
    scultura.muro_tondo(GI, 0, ZR, 2.72, -3.52, 3.52, 12.55, 18.70, 0.20, 0.28, 20)
    disc(VE, 0, ZR, 1.70, -0.38, -0.33, 40)
    for i in range(24):
        t = 2 * PI * i / 24
        tube(C, (0.34 * math.cos(t), ZR + 0.34 * math.sin(t), -0.29), (1.56 * math.cos(t), ZR + 1.56 * math.sin(t), -0.29), 0.034, 0.040, seg=5)
        t += PI / 24
        arco_r = 1.60 * math.sin(PI / 24)
        ball(C, 1.52 * math.cos(t), ZR + 1.52 * math.sin(t), -0.29, arco_r * 0.42, 6)
    for r0, r1 in ((0.26, 0.38), (0.94, 1.02), (1.54, 1.64)):
        tornito(C, 0, ZR, [(r0, -0.33), (r0, -0.24), (r1, -0.24), (r1, -0.33)], 36)
    posa(SC, B["fiore"], 0, ZR, -0.32, 1.1)
    tornito(C, 0, ZR, [(1.61, -0.45), (1.61, -0.16), (1.84, -0.12), (1.86, 0.04), (2.12, 0.08), (2.14, 0.24), (2.16, 0.30), (2.52, 0.38), (2.56, 0.56), (2.64, 0.62), (2.74, 0.54), (2.76, 0.30), (2.76, 0.10), (2.16, -0.45)], 48)
    for n, r, d, nome, k in ((26, 1.735, -0.13, "testina_piccola", 0.74), (24, 1.99, 0.06, "fiore", 1.12), (22, 2.34, 0.37, "testina_piccola", 1.28), (46, 2.90, 0.24, "alloro", 1.28)):
        for i in range(n):
            t = PI / 2 + 2 * PI * i / n
            posa(SC, B[nome], r * math.cos(t), ZR + r * math.sin(t), d, k, giro=t + (PI / 2 if nome == "alloro" else -PI / 2))
    for s in (-1, 1):
        posa(SC, B["acanto_angolo"], s * 3.50, 12.60, 0.24, 1.0, -s)
        posa(SC, B["drago_angolo"], s * 3.50, 18.60, 0.24, 1.0, -s, giro=s * PI / 2)

    # ======== nicchie coi due santi ========
    for s in (-1, 1):
        x = s * 5.85
        box(OM, x - 0.63, x + 0.63, 12.95, 16.03, -0.33, -0.315)
        posa(SC, B["conchiglia"], x, 15.62, -0.32, 1.35)
        box(C, x - 1.15, x + 1.15, 12.70, 12.95, M, 0.86)
        box(C, x - 1.05, x + 1.05, 12.45, 12.70, M, 0.62)
        for e in (-1, 1):
            wedge(C, x + e * 0.85 - 0.14, x + e * 0.85 + 0.14, [(M, 11.95), (0.40, 11.98), (0.58, 12.45), (M, 12.45)])
            x0, x1 = sorted((x + e * 0.63, x + e * 0.76))
            box(C, x0, x1, 12.95, 15.40, M, 0.42)
            x0, x1 = sorted((x + e * 0.80, x + e * 1.10))
            box(C, x0, x1, 12.95, 16.62, M, 0.40)
            x0, x1 = sorted((x + e * 0.86, x + e * 1.04))
            box(F, x0, x1, 13.9, 16.3, 0.40, 0.404)
            for i in range(5):
                posa(SC, B["alloro"], x + e * 0.95, 14.15 + 0.46 * i, 0.39, 0.85, giro=PI / 2)
            posa(SC, SEDUTI[2 if e < 0 else 0], x + e * 0.92, 12.95, 0.60, 0.72, -e)
        arco(C, x, 15.40, 0.76, 0.76, 0.13, M, 0.42, 12)
        posa(SC, CHERUBINO, x, 16.46, 0.33, 0.95)
        box(C, x - 1.12, x + 1.12, 16.62, 16.74, M, 0.50)
        dentelli(x - 1.12, x + 1.12, 16.74, 16.85, M, 0.60, 0.16)
        box(C, x - 1.29, x + 1.29, 16.85, 17.00, M, 0.78)
        R = 1.485
        t0 = math.asin(1.29 / R)
        arcata = [(x + (R - 0.08) * math.sin(t), 17.75 - R + (R - 0.08) * math.cos(t)) for t in (t0 * (-1 + i / 6) for i in range(13))]
        prism(C, [(x - 1.2, 17.0)] + arcata[1:-1] + [(x + 1.2, 17.0)], M, 0.38)
        nastro(C, arcata, 0.17, M, 0.74)
        posa(SC, B["testina_piccola"], x, 17.32, 0.385, 1.35)
        posa(SC, ST["mano_alzata" if s < 0 else "orante"], x, 12.95, 0.05, 1.56)
        posa(SC, B["vaso_fregio"], x, 17.72, 0.34, 0.75)
    tube(SC, (-6.42, 12.97, 0.36), (-6.42, 15.35, 0.36), 0.03, seg=6)              # pastorale del vescovo
    chiocciola(SC, -6.30, 15.42, 0.16, 0.33, 0.39, -1, 1.4, 0.26)

    # ======== fianchi dell'ordine alto: volute, Fede e Fortezza, draghi ========
    for s in (-1, 1):
        orlo = curva([(8.98, 19.0), (9.30, 18.2), (9.12, 17.2), (9.30, 16.1), (9.80, 15.2), (10.70, 14.5), (11.08, 13.7), (10.9, 13.1)], 4)
        prism(S, [(s * x, z) for x, z in [(8.9, 10.7), (11.0, 10.7), (11.0, 13.1)] + orlo[::-1] + [(8.9, 19.0)]], -0.50, -0.05)
        nastro(C, [(s * x, z) for x, z in orlo], 0.24, -0.52, 0.10)
        chiocciola(C, s * 10.55, 13.55, 0.55, -0.05, 0.16, s, 1.7, 0.22)
        chiocciola(C, s * 9.18, 18.55, 0.32, -0.05, 0.20, s, 1.5, 0.26)
        sol(True)
        box(C, *sorted((s * 9.42, s * 11.02)), 10.70, 13.30, -0.05, 1.15)
        sol(False)
        box(C, *sorted((s * 9.34, s * 11.10)), 12.95, 13.12, -0.05, 1.24)
        lathe(C, s * 10.24, 0.50, 13.30, [(0.0, 0.62), (0.10, 0.70), (0.22, 0.66), (0.30, 0.56), (0.38, 0.60)], seg=14)
        box(F, *sorted((s * 9.70, s * 10.76)), 12.05, 12.85, 1.15, 1.155)
        posa(SC, B["girale"], s * 10.23, 12.45, 1.15, 1.3, s)
        posa(SC, B["fede" if s < 0 else "fortezza"], s * 10.24, 13.68, 0.50, 1.56, 1, kz=1.78)
        posa(SC, B["drago_fianco"], s * 8.90, 17.0, -0.12, 0.95, s)
        posa(SC, B["fiore"], s * 9.42, 16.0, 0.04, 1.2)

    # ======== fastigio: edicola con la croce fiorita fra due mezze lunette ========
    sol(True)
    box(C, -8.93, 8.93, 20.35, 20.50, -0.55, 0.40)
    piano = kit.add

    def stira(k, k2=1.0, zk=99.0):
        """da qui le quote sopra 20,50 si allungano di k (e sopra zk di k2): il fastigio si legge meglio così sulle foto dal basso."""
        base = 20.5 + (zk - 20.5) * k
        kit.add = lambda m, v, f: piano(m, [(x, y, z if z < 20.5 else 20.5 + (z - 20.5) * k if z < zk else base + (z - zk) * k2) for x, y, z in v], f)

    stira(1.08, 1.14, 24.75)
    box(S, -1.98, 1.98, 20.50, 24.75, -0.50, 0.15)
    sol(False)
    for z0, z1, h, d in ((23.34, 23.44, 2.03, 0.22), (23.44, 23.56, 2.08, 0.30), (24.06, 24.18, 2.03, 0.24), (24.34, 24.48, 2.08, 0.34), (24.48, 24.62, 2.16, 0.44), (24.62, 24.75, 2.27, 0.52)):
        box(C, -h, h, z0, z1, -0.50, d)
    box(GI, -1.92, 1.92, 23.56, 24.06, 0.10, 0.18)
    dentelli(-2.0, 2.0, 24.20, 24.34, 0.15, 0.28, 0.17)
    # cartiglio a campana con le due volute in cima e la croce fiorita nel tondo
    ZC = 21.92
    bordo = curva([(0.42, 23.05), (0.62, 23.36), (0.98, 23.30), (1.36, 22.80), (1.52, 22.05), (1.46, 21.45), (1.66, 20.95), (2.12, 20.54)], 4)
    prism(C, [(x, z) for x, z in bordo] + [(-x, z) for x, z in bordo[::-1]], 0.12, 0.34)
    tornito(C, 0, ZC, [(1.00, 0.30), (1.00, 0.46), (1.08, 0.50), (1.14, 0.42), (1.14, 0.30)], 36)
    disc(F, 0, ZC, 1.04, 0.33, 0.345, 32)
    posa(SC, B["croce_fiorita"], 0, ZC, 0.34, 0.88)
    posa(SC, B["conchiglia"], 0, 23.42, 0.28, 0.80)
    posa(SC, B["conchiglia"], 0, 24.72, 0.44, 0.98)
    # frontone: due falde corte, il viso alato, le grandi volute e il fiore in punta
    prism(S, [(-2.12, 24.75), (-1.20, 25.42), (-1.16, 26.10), (-0.85, 26.60), (-0.40, 26.55), (0.0, 26.9), (0.40, 26.55), (0.85, 26.60), (1.16, 26.10), (1.20, 25.42), (2.12, 24.75)], -0.45, 0.12)
    posa(SC, B["testa_fastigio"], 0, 25.66, 0.12, 0.94)
    lathe(SC, 0, 0.0, 26.40, [(0.0, 0.16), (0.14, 0.24), (0.30, 0.20), (0.48, 0.10), (0.56, 0.13), (0.70, 0.08), (0.92, 0.01)], seg=10)
    for s in (-1, 1):
        nastro(C, [(s * x, z) for x, z in bordo], 0.27, 0.30, 0.56)
        for (xa, za), (xb, zb) in zip(bordo[5:20:2], bordo[7:22:2]):
            posa(SC, B["alloro"], s * (xa + xb) / 2, (za + zb) / 2, 0.55, 0.85, s, giro=s * math.atan2(zb - za, xb - xa))
        chiocciola(C, s * 0.36, 23.00, 0.24, 0.30, 0.60, s, 1.5, 0.30)
        chiocciola(C, s * 1.50, 21.62, 0.24, 0.30, 0.60, -s, 1.4, 0.30)
        chiocciola(C, s * 2.00, 22.60, 0.24, -0.30, 0.24, s, 1.4, 0.30)
        nastro(C, [(s * 2.20, 24.80), (s * 1.70, 25.12), (s * 1.18, 25.50)], 0.20, -0.45, 0.42)
        prism(C, [(s * x, z) for x, z in ((1.72, 24.98), (2.24, 24.75), (2.34, 25.05), (2.24, 25.52), (2.08, 25.18))], -0.30, 0.40)
        chiocciola(C, s * 0.86, 26.22, 0.44, -0.30, 0.40, s, 1.5, 0.26)
        nastro(SC, [(s * x, z) for x, z in curva([(0.06, 26.10), (0.16, 26.60), (0.36, 26.88), (0.46, 26.70)])], [0.20 - 0.006 * i for i in range(16)], -0.12, 0.26)
        stira(1.13)
        # mezza lunetta: orlo col bastone a perle, arco interno coi fiori, montante, voluta
        orlo = curva([(5.92, 20.50), (5.92, 21.35), (5.72, 22.15), (5.24, 22.95), (4.60, 23.48), (3.85, 23.72), (3.10, 23.72), (2.74, 23.52), (2.66, 22.8), (2.66, 22.35)], 4)
        sol(True)
        prism(S, [(s * x, z) for x, z in orlo + [(2.62, 20.50)]], -0.50, 0.02)
        sol(False)
        nastro(C, [(s * x, z) for x, z in orlo], 0.34, -0.54, 0.32)
        lung, passi = 0.0, []
        for (xa, za), (xb, zb) in zip(orlo[6:33], orlo[7:34]):                   # tondini messi di taglio, uno accanto all'altro
            ln = math.hypot(xb - xa, zb - za)
            while lung < ln:
                passi.append((xa + (xb - xa) * lung / ln - (zb - za) / ln * -0.20, za + (zb - za) * lung / ln + (xb - xa) / ln * -0.20))
                lung += 0.215
            lung -= ln
        for x, z in passi:
            tube(C, (s * x, z, -0.50), (s * x, z, 0.40), 0.125, seg=6)
        interno = curva([(5.22, 20.50), (5.18, 21.4), (4.90, 22.25), (4.42, 22.82), (3.92, 23.0)], 4)
        nastro(C, [(s * x, z) for x, z in interno], 0.14, 0.02, 0.22)
        for (xa, za), (xb, zb) in zip(interno[1::2], interno[2::2]):
            posa(SC, B["alloro"], s * (xa + 0.25), za + 0.15, 0.01, 1.0, s, giro=s * math.atan2(zb - za, xb - xa))
        box(C, *sorted((s * 3.58, s * 3.96)), 20.50, 23.45, 0.02, 0.26)
        box(GI, *sorted((s * 3.65, s * 3.89)), 20.9, 22.7, 0.26, 0.265)
        posa(SC, B["conchiglia"], s * 3.77, 23.05, 0.25, 0.72)
        posa(SC, B["acanto_angolo"], s * 5.16, 20.55, 0.01, 0.88, -s)
        chiocciola(C, s * 3.02, 21.98, 0.52, -0.05, 0.38, s, 1.8, 0.22)
        box(C, *sorted((s * 2.50, s * 3.50)), 20.50, 21.48, 0.02, 0.30)
        chiocciola(C, s * 6.28, 21.30, 0.30, -0.40, 0.24, s, 1.5, 0.26)
        nastro(C, [(s * 6.05, 21.1), (s * 6.25, 20.8), (s * 6.65, 20.55)], 0.22, -0.40, 0.20)
        stira(1.08, 1.14, 24.75)
    kit.add = piano


def lecce_santa_croce():
    """Basilica di Santa Croce: corpo sulla sagoma OSM in conci di pietra leccese; facciata tutta modellata
    (barocco semplificato: colonne, trabeazioni, balconata, rosone, nicchie, statue, fastigio) sulle misure della foto vera."""
    S = "sc_pietra"
    sol = _collisioni_inizio()

    # ---- 1. corpo: muri perimetrali, cornicione, parapetto e lastrico delle terrazze --------------------
    # la fronte del corpo sta 60 cm dietro: davanti c'è il muro della facciata, con gli oculi e il rosone incassati
    PIANTA = [(-12.501, -29.532)] + SANTA_CROCE_POLY[1:-1] + [(11.10, -27.532)]
    slab(S, poly_offset(PIANTA, 0.14), 0.0, 1.3)              # zoccolo appena sporgente
    slab(S, PIANTA, 1.3, 13.6)
    slab(S, poly_offset(PIANTA, 0.32), 12.95, 13.25)          # cornicione a due gole
    slab(S, poly_offset(PIANTA, 0.18), 12.7, 12.95)
    ring_wall(S, PIANTA, poly_offset(PIANTA, -0.4), 13.6, 14.35)
    slab("basolato", poly_offset(PIANTA, -0.4), 13.6, 13.68)

    kit.set_frame((-12.45, -30.13), (11.15, -28.13))                    # fronte vero su Via Umberto I (~23,7 m)
    sol(False)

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
    sol(True)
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
    sol(False)
    for dc in (-6.0, -14.0, -22.0, -50.0):
        for s in (-1, 1):
            a, b = kit.P(s * 5.8, 0, dc - 1.0), kit.P(s * 5.8, 0, dc + 1.0)
            vecchio = list(kit.frame)
            kit.set_frame((a[0], a[1]), (b[0], b[1])) if s < 0 else kit.set_frame((b[0], b[1]), (a[0], a[1]))
            finestra(0.0, 15.3, 17.6, 0.7, 0.0)
            kit.frame[:] = vecchio

    # transetto alto quanto la navata, con testate a timpano e oculo
    sol(True)
    box(S, -13.8, 9.2, 13.4, 19.6, -41.5, -30.5)
    for x0, x1 in ((-14.1, -13.8), (9.2, 9.5)):
        box(S, x0, x1, 19.05, 19.6, -41.8, -30.2)
    wedge("basolato", -14.1, 9.5, [(-41.8, 19.6), (-36.0, 21.7), (-30.2, 19.6)])
    # tamburo ottagonale con finestre e paraste, cupola emisferica, lanterna
    DX, DD, R = 0.0, -36.0, 5.6
    sol(False)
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

    # lanterna della cupola: colonnine e cornice
    kit.set_frame((-12.45, -30.13), (11.15, -28.13))
    for k in range(8):
        a = k * math.pi / 4
        cyl("sc_liscia", DX + 1.08 * math.cos(a), DD + 1.08 * math.sin(a), 30.8, 32.9, 0.1, seg=5)
    lathe("sc_liscia", DX, DD, 32.75, [(0.0, 1.05), (0.12, 1.32), (0.2, 1.32)], seg=16)

    # ---- 2. facciata ------------------------------------------------------------------------------------
    diretto, (CX, CY) = kit.add, kit.frame[:2]

    def scalato(mat, verts, faces):
        diretto(mat, [(CX + (x - CX) * SC_K, CY + (y - CY) * SC_K, z * SC_K + 0.75) for x, y, z in verts], faces)

    kit.add = scalato
    _sc_facciata(sol)
    kit.add = diretto

    ob = kit.build("lecce_santa_croce")
    ob["lod1_min"] = 0.45
    occhi = [(CX + s * 9.53 * SC_K * kit.frame[2], CY + s * 9.53 * SC_K * kit.frame[3], 5.03 * SC_K + 0.75) for s in (-1, 1)]

    def vetrini(c):                                        # i vetri in fondo agli oculi piccoli si vedono solo quasi di fronte
        return any(math.dist(c, o) < 0.6 for o in occhi)

    if "bozza" not in sys.argv:                            # "-- bozza": salta la pulizia nei giri di prova
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, tieni=vetrini))
    _collisioni_fine("lecce_santa_croce_collisioni")
    img = _pietre_texture("lecce_sc_", 1549, {
        "sc_fregio": ("rumore", 128, 0.12, 0.006), "sc_scolpito": ("rumore", 128, 0.08, 0.004), "sc_fusto": ("rumore", 128, 0.06, 0.004),
        "sc_pietra": ("conci", 256, 7, 4, 0.025, 0.93, 0.05), "sc_liscia": ("rumore", 128, 0.05, 0.002),
        "sc_ombra": ("rumore", 64, 0.10, 0.0), "sc_porta": ("rumore", 64, 0.12, 0.004)})
    scultura.righe(img["sc_fusto"], 6, 0.62)
    img["sc_girali"] = scultura.girali("sc_girali", "lecce_sc_girali.png", forza=0.55)
    scultura.vesti(ob, img)
    print(f"lecce_santa_croce: {kit.triangles()} triangoli")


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

    def fin(x, z0, z1, hw, **kw):
        """finestra con mensole sotto il davanzale; timpano se è alta, grata di ferro se è bassa."""
        _finestra(x, z0, z1, hw, cornice=K, buio=BU)
        for s in (-1, 1):
            box(K, x + s * (hw + 0.12) - 0.07, x + s * (hw + 0.12) + 0.07, z0 - 0.42, z0 - 0.16, 0.0, 0.13)
        if z1 - z0 > 1.2:
            box(K, x - hw - 0.38, x + hw + 0.38, z1 + 0.33, z1 + 0.4, 0.0, 0.26)
            prism(K, [(x - hw - 0.36, z1 + 0.4), (x, z1 + 0.74), (x + hw + 0.36, z1 + 0.4)], 0.0, 0.16)
        else:
            for k in (-0.5, 0.0, 0.5):
                box("ferro", x + k * hw - 0.02, x + k * hw + 0.02, z0, z1, 0.04, 0.07)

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
    sol(False)
    for pr in MEL_PRATI:                                 # cordolo di pietra attorno ai prati
        _tappo(K, pr, [poly_offset(pr, -0.22)], 0.0, 0.2)
    sol(True)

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
    # dettagli della facciata: scanalature e capitelli delle colonne, lesene, dentelli, conchiglie, cherubini
    for xc in (-7.45, -3.7, 3.7, 7.45):
        for i in range(9):                               # scanalature sul fusto alto
            a = math.pi * (i + 0.5) / 9
            xr, dr = 0.385 * math.cos(a), 0.385 * math.sin(a)
            box(K, xc + xr - 0.035, xc + xr + 0.035, 4.05, 6.85, 0.3 + dr - 0.02, 0.3 + dr + 0.03)
        for i in range(5):                               # fascia ornata sul terzo basso
            a = math.pi * (i + 0.5) / 5
            ball(K, xc + 0.43 * math.cos(a), 3.05, 0.3 + 0.43 * math.sin(a), 0.085, seg=5)
            ball(K, xc + 0.43 * math.cos(a), 2.6, 0.3 + 0.43 * math.sin(a), 0.06, seg=5)
        lathe(K, xc, 0.3, 7.0, [(0.0, 0.4), (0.2, 0.52), (0.24, 0.44), (0.42, 0.6), (0.5, 0.6)], seg=10)   # capitello a due giri
        for s in (-1, 1):
            ball(K, xc + s * 0.5, 7.36, 0.72, 0.11, seg=6)
            box(C, xc + s * 0.76 - 0.14, xc + s * 0.76 + 0.14, 2.05, 7.5, 0.0, 0.14)       # lesene ai lati della colonna
            box(K, xc + s * 0.76 - 0.17, xc + s * 0.76 + 0.17, 7.1, 7.5, 0.0, 0.2)
            box(K, xc + s * 0.76 - 0.17, xc + s * 0.76 + 0.17, 2.05, 2.3, 0.0, 0.2)
        box(K, xc - 0.42, xc + 0.42, 0.45, 1.55, 0.62, 0.66)                               # specchiatura del piedistallo
        box(Y, xc - 0.32, xc + 0.32, 0.55, 1.45, 0.66, 0.68)
        ball("statua", xc, 8.05, 0.72, 0.14, seg=6)                                        # testa di cherubino sul risalto
        for s in (-1, 1):
            prism("statua", [(xc + s * 0.1, 8.0), (xc + s * 0.42, 8.2), (xc + s * 0.38, 7.95)][::s], 0.7, 0.74)
    for j in range(int(2 * HW / 0.3)):
        x = -HW + 0.08 + j * 0.3
        if min(abs(x + 0.07 - c) for c in (-7.45, -3.7, 3.7, 7.45)) > 0.85:
            box(K, x, x + 0.15, 8.17, 8.3, 0.14, 0.3)                                      # dentelli
    for j in range(27):
        x = -HW + 0.3 + (j + 0.5) * (2 * HW - 0.6) / 27
        if min(abs(x - c) for c in (-7.45, -3.7, 3.7, 7.45)) > 0.8:
            ball(K, x, 8.05, 0.15, 0.06, seg=5)                                            # bottoni tra i girali
    for j in range(int(10.3 / 0.3)):
        box(K, -5.1 + j * 0.3, -4.95 + j * 0.3, 15.83, 15.95, 0.04, 0.2)
    for xn in (-5.6, 5.6):
        for j in range(1, 8):                            # conchiglia della nicchia
            t = math.pi * j / 8
            tube(K, (xn, 5.3, 0.04), (xn + 0.52 * math.cos(t), 5.3 + 0.52 * math.sin(t), 0.04), 0.025, seg=4)
        ball(K, xn, 5.3, 0.05, 0.09, seg=5)
        for s in (-1, 1):
            lathe(K, xn + s * 0.95, 0.14, 3.4, [(0.0, 0.1), (0.08, 0.1), (0.1, 0.07), (1.75, 0.06), (1.8, 0.1), (1.92, 0.11)], seg=6)
            box(K, xn + s * 0.95 - 0.13, xn + s * 0.95 + 0.13, 5.32, 6.05, 0.0, 0.2)
            box(K, xn + s * 0.95 - 0.14, xn + s * 0.95 + 0.14, 3.18, 3.4, 0.0, 0.3)
            kit.spiral(K, xn + s * 0.5, 2.95, 0.17, 0.0, 0.2, s=s, turns=1.1, t=0.06)
            arch_band(K, xn + s * 0.55, 6.2, 0.55, 0.42, 0.1, 0.0, 0.18, 5, 0.0 if s > 0 else math.pi - 1.9, 1.9 if s > 0 else math.pi)
        box(K, xn - 1.12, xn + 1.12, 6.05, 6.2, 0.0, 0.26)
        lathe(K, xn, 0.12, 6.2, [(0.0, 0.14), (0.1, 0.18), (0.3, 0.2), (0.45, 0.1), (0.55, 0.13), (0.7, 0.05)], seg=6)
        box(K, xn - 0.45, xn + 0.45, 2.52, 2.62, 0.0, 0.08)
    # portale: anelli delle colonne, frontone curvo spezzato, cherubino, paracarri ai lati dei gradini
    for s in (-1, 1):
        for xk in (1.55, 2.05):                          # colonne tortili: cordone a spirale sul fusto
            pts = [(s * xk + 0.15 * math.cos(s * 0.87 * i), 2.64 + i * 1.36 / 18, 0.42 + 0.15 * math.sin(s * 0.87 * i)) for i in range(19)]
            for i in range(18):
                tube(K, pts[i], pts[i + 1], 0.035, seg=4)
        arch_band(K, s * 1.5, 4.95, 1.05, 0.8, 0.16, 0.25, 0.6, 6, 0.0 if s > 0 else math.pi - 2.0, 2.0 if s > 0 else math.pi)
        for i in range(3):
            ball(K, s * (2.3 - i * 0.45), 5.25 + i * 0.22, 0.45, 0.09, seg=5)
        lathe(Y, s * 3.1, 2.3, 0.09, [(0.0, 0.2), (0.5, 0.17), (0.56, 0.21), (0.7, 0.14), (0.78, 0.02)], seg=8)
        box(K, s * 0.5 - 0.5, s * 0.5 + 0.5, 4.32, 4.4, 0.0, 0.3)
    ball("statua", 0.0, 4.53, 0.88, 0.13, seg=6)
    box(LE, -0.04, 0.04, 0.34, 4.08, 0.2, 0.27)          # battuta delle ante
    for s in (-1, 1):
        ball("ferro", s * 0.14, 2.0, 0.26, 0.05, seg=5)
    # finestrone: colonnine su mensole, frontone curvo spezzato, busti di cherubini; cornici delle aperture delle ali
    for s in (-1, 1):
        lathe(K, s * 1.3, 0.2, 11.3, [(0.0, 0.11), (0.1, 0.11), (0.12, 0.08), (2.6, 0.07), (2.65, 0.11), (2.8, 0.12)], seg=6)
        prism(K, [(s * 1.18, 11.0), (s * 1.42, 11.0), (s * 1.3, 10.55)][::s], 0.0, 0.3)
        arch_band(K, s * 0.75, 14.45, 0.75, 0.62, 0.14, 0.0, 0.3, 5, 0.0 if s > 0 else math.pi - 1.9, 1.9 if s > 0 else math.pi)
        ball("statua", s * 1.75, 12.7, 0.12, 0.17, seg=6)
        kit.spiral(K, s * 5.42, 13.2, 0.26, -0.1, 0.05, s=s, turns=1.2, t=0.09)
        for xp in (3.5, 4.75):
            ball(K, s * xp - 0.36, 15.08, 0.26, 0.08, seg=5)
            ball(K, s * xp + 0.36, 15.08, 0.26, 0.08, seg=5)
    for s in (-0.5, 0.5):
        ball("statua", s, 15.02, 0.2, 0.13, seg=6)
    for (x0, x1, z0, z1) in ((6.45, 7.05, 9.5, 10.7), (-7.1, -6.5, 9.4, 10.6), (-7.1, -6.5, 11.2, 12.3)):
        box(K, x0 - 0.13, x1 + 0.13, z0 - 0.13, z1 + 0.13, -0.15, -0.125)
        box(K, x0 - 0.2, x1 + 0.2, z0 - 0.22, z0 - 0.13, -0.15, -0.05)
    # seconda passata: risalti e capitelli in alto, specchiature, ali delle figure, borchie del portone, zoccolo
    for xp in (-4.75, -3.5, 3.5, 4.75):
        box(K, xp - 0.47, xp + 0.47, 15.95, Z2, 0.0, 0.8)
        box(K, xp - 0.2, xp + 0.2, 9.4, 14.3, 0.18, 0.21)
        box(C, xp - 0.13, xp + 0.13, 9.47, 14.23, 0.21, 0.22)
        for s in (-1, 1):
            kit.spiral(K, xp + s * 0.26, 14.95, 0.13, 0.27, 0.36, s=s, turns=1.1, t=0.05)
    for s in (-1, 1):
        prism("statua", [(s * 5.6, 13.3), (s * 6.25, 13.95), (s * 5.8, 12.75)][::-s], -0.42, -0.34)
        kit.spiral(K, s * 0.85, 5.3, 0.2, 0.2, 0.45, s=s, turns=1.1, t=0.08)
        ball(K, s * 0.85, 5.62, 0.33, 0.1, seg=5)
        box(K, s * (HW + 2.7) / 2 - (HW - 2.7) / 2, s * (HW + 2.7) / 2 + (HW - 2.7) / 2, 0.0, 0.3, 0.12, 0.18)
        box(K, s * (HW + 2.7) / 2 - (HW - 2.7) / 2, s * (HW + 2.7) / 2 + (HW - 2.7) / 2, 1.0, 1.06, 0.12, 0.14)
        for r in range(5):
            for c in (-0.24, 0.24):
                box("ferro", s * 0.5 + c - 0.03, s * 0.5 + c + 0.03, 0.77 + r * 0.72, 0.83 + r * 0.72, 0.24, 0.27)
    # fianchi della chiesa: zoccolo chiaro, lesene, finestre alte, cornice
    for (xa, da, xb, db) in ((-HW, -21.8, -HW, -1.2), (HW + 0.1, -1.2, HW + 0.1, -26.4)):
        h = lato(xa, da, xb, db)
        box(Y, -h, h, 0.0, 1.7, 0.0, 0.04)
        cornice(h, Z_NAV)
        for j in range(4):
            x = -h + 0.4 + j * (2 * h - 0.8) / 3
            box(C, x - 0.4, x + 0.4, 1.7, Z_NAV - 0.22, 0.0, 0.18)
            box(K, x - 0.46, x + 0.46, 1.7, 1.98, 0.0, 0.25)
            box(K, x - 0.46, x + 0.46, Z_NAV - 0.72, Z_NAV - 0.22, 0.0, 0.25)
            if j < 3:                                    # doccione di pietra
                box(K, x + 1.2, x + 1.36, Z_NAV - 0.5, Z_NAV - 0.38, 0.0, 0.75)
        for j in range(3):
            x = -h + 0.4 + (j + 0.5) * (2 * h - 0.8) / 3
            fin(x, 7.4, 9.2, 0.5, cornice=K, buio=BU)

    h = lato(11.3, -5.0, 11.3, -13.0)                    # corpo basso (plausibile): zoccolo, cornice, porta e finestra
    box(Y, -h, h, 0.0, 1.7, 0.0, 0.06)
    cornice(h, 5.6)
    fin(1.6, 2.7, 4.0, 0.45)
    _porta_cor(-1.6, 0.5, 2.15, d=0.06, K=Y)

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
    for j in range(10):                                  # semicolonne su piedistallo davanti ai pilastri
        xp = X0 + j * PAS
        box(C, xp - 0.16, xp + 0.16, 6.92, 7.84, -0.3, -0.04)
        lathe(C, xp, -0.18, 7.84, [(0.0, 0.13), (0.06, 0.13), (0.08, 0.1), (0.95, 0.09), (1.0, 0.13), (1.06, 0.15)], seg=6)
    for j in range(9):                                   # ghiere e chiavi degli archi, dentelli sotto la cornice
        xc = X0 + (j + 0.5) * PAS
        r = PAS / 2 - 0.17
        arch_band(K, xc, 9.0, r + 0.1, r + 0.1, 0.1, -0.2, -0.15, 6)
        box(K, xc - 0.07, xc + 0.07, 9.0 + r - 0.02, 9.9, -0.2, -0.12)
    for j in range(int((h - X0) / 0.3)):
        box(K, X0 + 0.05 + j * 0.3, X0 + 0.2 + j * 0.3, 10.23, 10.35, -0.18, -0.08)
    box(C, GX - 1.85, GX + 1.85, 4.55, 4.7, 0.0, 0.07)   # riquadro attorno al cancello
    for s in (-1, 1):
        box(C, GX + s * 1.8 - 0.07, GX + s * 1.8 + 0.07, 2.3, 4.55, 0.0, 0.07)
        _arredo("painted_wooden_bench", 320, GX + s * 4.6, 0.1, 0.5)
    for j in range(4):                                   # doccioni sotto la balconata, mensole del balconcino
        box(K, X0 + (2 * j + 1.5) * PAS - 0.08, X0 + (2 * j + 1.5) * PAS + 0.08, 6.5, 6.62, 0.0, 0.65)
    for xm in (-h + 0.9, -h + 1.6):
        prism(K, [(xm - 0.07, 6.92), (xm + 0.07, 6.92), (xm + 0.07, 6.5), (xm - 0.07, 6.5)], 0.0, 0.28)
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
    fin(-0.5, 7.4, 9.0, 0.5, cornice=K, buio=BU)
    fin(-2.4, 3.5, 4.05, 0.32, cornice=K, buio=BU)
    _porta_cor(2.6, 0.5, 2.2, d=0.06, K=Y)
    box(K, -h, h, 6.2, 6.38, 0.0, 0.1)                   # marcapiano e cantonali
    for j in range(13):
        for s in (-1, 1):
            w = 0.55 if j % 2 else 0.35
            box(K, min(s * h, s * (h - w)), max(s * h, s * (h - w)), 2.35 + j * 0.65, 2.9 + j * 0.65, 0.0, 0.05)
    h = lato(XB0, -41.7, XB0, -19.7)
    box(Y, -h, h, 0.0, 2.0, 0.0, 0.06)
    cornice(h, Z_CONV)
    for j in range(5):
        fin(-h + 2.2 + j * 3.6, 5.6, 7.2, 0.5, cornice=K, buio=BU)
    for x in (-6.0, 1.0):
        fin(x, 2.2, 2.9, 0.4, cornice=K, buio=BU)

    # 6. Chiostro (dalle fonti restano i resti del 1644 e il pozzo: la disposizione qui è plausibile)
    h = lato(XB1, -22.7, XB1, D_CH)                      # ala sud-est: resti del portico
    cornice(h, Z_CONV)
    for x in (-6.0, 4.5):
        _porta_cor(x, 0.5, 2.15)
    for j in range(5):
        fin(-h + 2.4 + j * 4.0, 5.6, 7.1, 0.5, cornice=K, buio=BU)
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
        fin(xc, 5.8, 7.2, 0.5, cornice=K, buio=BU)
        if j != 2:
            fin(xc, 1.6, 2.6, 0.4, cornice=K, buio=BU)
    _portone_cor(0.0, 1.1, 3.1, K=Y)
    h = lato(XC, D_CH, XC, -22.7)                        # lato della chiesa
    box(Y, -h, h, 0.0, 1.7, 0.0, 0.06)
    for x in (-7.0, 2.0):
        _porta_cor(x, 0.5, 2.15)
    for x in (-3.5, 5.5):
        fin(x, 6.0, 7.6, 0.5, cornice=K, buio=BU)
        box(Y, x - 0.9, x + 0.9, 0.42, 0.54, 0.06, 0.52)   # sedili di pietra
        for s in (-1, 1):
            box(Y, x + s * 0.7 - 0.1, x + s * 0.7 + 0.1, 0.05, 0.42, 0.1, 0.48)
    sol(True)
    for x in (-9.5, -1.0):
        _vaso(x, 0.55, True)
    h = lato(XB1, D_CH, XC, D_CH)
    for x in (-2.3, 2.3):
        _vaso(x, 0.55)
    base()
    # pavimento del chiostro: prato, camminamento lungo i muri e croce di vialetti verso il pozzo (plausibile)
    box("mel_prato", XB1, XC, 0.0, 0.13, D_CH, -22.7)
    for (x0, x1, d0, d1) in ((XB1, XC, -24.9, -22.7), (XB1, XC, D_CH, D_CH + 2.2), (XB1, XB1 + 2.2, D_CH + 2.2, -24.9), (XC - 2.2, XC, D_CH + 2.2, -24.9),
                             (-16.8, -14.8, D_CH + 2.2, -24.9), (XB1 + 2.2, -16.8, -34.0, -32.0), (-14.8, XC - 2.2, -34.0, -32.0)):
        box("basolato", x0, x1, 0.0, 0.16, d0, d1)
    XW, DW = -15.8, -33.0                                # pozzo (il rilievo con l'aquila è reso con un riquadro)
    lathe("basolato", XW, DW, 0.05, [(0.0, 1.7), (0.16, 1.7), (0.16, 1.4), (0.32, 1.4)], seg=8)
    lathe(Y, XW, DW, 0.37, [(0.0, 0.92), (0.08, 0.97), (0.16, 0.9), (0.7, 0.9), (0.78, 1.0), (0.9, 1.0), (0.9, 0.68)], seg=8)
    cyl(BU, XW, DW, 0.45, 1.15, 0.68, seg=8)
    sol(False)
    box("statua", XW - 0.3, XW + 0.3, 0.62, 1.05, DW + 0.83, DW + 0.93)
    for s in (-1, 1):                                    # arco di ferro con carrucola e secchio (plausibile)
        tube("ferro", (XW + s * 0.85, 1.27, DW), (XW + s * 0.85, 2.3, DW), 0.03, seg=5)
    arco = [(XW + 0.85 * math.cos(math.pi * i / 8), 2.3 + 0.6 * math.sin(math.pi * i / 8), DW) for i in range(9)]
    for i in range(8):
        tube("ferro", arco[i], arco[i + 1], 0.03, seg=5)
    ball("ferro", XW, 2.78, DW, 0.09, seg=6)
    tube("ferro", (XW, 2.7, DW), (XW, 1.75, DW), 0.012, seg=4)
    cyl("legno", XW, DW, 1.5, 1.78, 0.13, 0.16, seg=8)

    # 7. Fronti del convento verso sud-ovest e nord-ovest (non visti nelle foto: finestre e portone plausibili)
    h = lato(10.1, -57.7, -21.25, -57.7)
    box(Y, -h, h, 0.0, 2.0, 0.0, 0.06)
    cornice(h, Z_CONV)
    for j in range(8):
        x = -h + 2.0 + j * (2 * h - 4.0) / 7
        fin(x, 5.6, 7.2, 0.5, cornice=K, buio=BU)
        if abs(x) > 2.5:
            fin(x, 2.0, 3.0, 0.45, cornice=K, buio=BU)
    _portone_cor(0.0, 1.1, 3.2, K=Y)
    h = lato(10.1, -26.4, 10.1, -57.7)
    box(Y, -h, h, 0.0, 2.0, 0.0, 0.06)
    for j in range(5):
        fin(-h + 15.5 + j * 3.2, 5.6, 7.2, 0.5, cornice=K, buio=BU)
    for x in (-h + 3.5, -h + 10.0):
        fin(x, 9.0, 10.8, 0.55, cornice=K, buio=BU)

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
        for z in (1.62, 2.38):                           # coni delle casse
            ball(BU, sx, z, 2.88, 0.27, seg=6)
    for tx in (-6.2, 6.2):                               # controventi dei tralicci
        for td in (-3.2, 3.2):
            for k in range(5):
                a, b_ = (-0.16, 0.16) if k % 2 else (0.16, -0.16)
                tube("ferro", (tx + a, 1.2 + k * 0.95, td + (0.18 if td > 0 else -0.18)), (tx + b_, 2.15 + k * 0.95, td + (0.18 if td > 0 else -0.18)), 0.02, seg=4)
    for x in (-3.2, -1.6, 1.6, 3.2):                     # spie sul bordo del palco, asta del microfono
        prism("ferro", [(x - 0.3, 1.2), (x + 0.3, 1.2), (x + 0.3, 1.38), (x - 0.3, 1.55)], 2.7, 3.15)
    tube("ferro", (0.0, 1.2, 1.6), (0.0, 2.65, 1.6), 0.02, seg=5)
    ball("ferro", 0.0, 2.7, 1.6, 0.06, seg=5)
    lathe("ferro", 0.0, 1.6, 1.2, [(0.0, 0.22), (0.04, 0.22)], seg=8)
    base()
    for x, d in ((-10.5, 3.0), (10.5, 3.0), (-4.0, 22.0), (4.0, 22.0), (-23.5, -15.0), (-31.0, -12.0)):
        _arredo("street_lamp_01", 340, x, 0.08, d, 1.2)
    for x in (-3.7, 3.7):                                # panchine lungo il viale
        _arredo("painted_wooden_bench", 320, x, 0.09, 13.0)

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


@contextlib.contextmanager
def _alza(dz):
    """quello che si costruisce qui dentro va dz metri più in alto (o più in basso): porte e gradini alla quota vera della via."""
    prima = kit.add
    kit.add = lambda mat, verts, faces: prima(mat, [(x, y, z + dz) for x, y, z in verts], faces)
    try:
        yield
    finally:
        kit.add = prima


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
    _anello(C, CAS_CORPO, 0, 0, F, H, dentro=-1.5, salta={3, 4, 6}, buchi={0: [(t_c - dt, t_c + dt)]})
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
    with _alza(0.55):                                                 # la piazza è mezzo metro più alta del cortile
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
    box("basolato", xp - 1.6, xp + 1.6, -0.6, 0.1, -1.6, 0.6)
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
    F = -4.0                                             # i muri scendono fin qui: a levante la via è due metri più bassa del portico
    # 1. Volumi
    _cat_blocco(A, U0, U1, VS, VN, F, 10.0)                                     # navata
    _cat_blocco(A, TU1, 21.4, VS, 6.8, F, 9.0)                                  # corpo a est
    _cat_blocco(K, U0 - 0.12, U1 + 0.12, VS - 0.12, VN + 0.12, 10.0, 10.22)        # cornice della navata
    hT = _cat_fr((TU1, TV), (TU0, TV))                                             # transetto a capanna
    prism(C, [(-hT, F), (hT, F), (hT, 11.0), (0, 13.2), (-hT, 11.0)], -(TV - VS), 0.0)
    for sg in (-1, 1):                                                              # falde, appena sporgenti
        prism(K, [(sg * (hT + 0.25), 10.92), (0, 13.22), (0, 13.42), (sg * (hT + 0.25), 11.12)], -(TV - VS) - 0.1, 0.22)

    # 2. Fronte del transetto su Piazza Vittoria
    box(C, -hT, -hT + 0.7, F, 11.0, 0.0, 0.18)                                      # lesene d'angolo
    box(C, hT - 0.7, hT, F, 11.0, 0.0, 0.18)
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
        box(C, x0, xc - r, F, zs, -0.5, 0.0)
        box(C, xc + r, x1, F, zs, -0.5, 0.0)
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
    _cat_blocco(C, TW0, TW1, TVS, TVN, F, 16.0)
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
    with _alza(0.6):                                     # Piazza Vescovado è sessanta centimetri più alta del portico
        _portone(0.0, 1.0, 3.9, 0.0, True, K, LE)
    box(K, -0.06, 0.06, 11.4, 12.2, -0.42, -0.32)
    box(K, -0.28, 0.28, 11.85, 11.97, -0.42, -0.32)

    # 6. Fianco sud e corpo a est: monofore e contrafforti
    hS = _cat_fr((U0, VS), (U1, VS))
    for k in range(5):
        x = -hS + 4.0 + k * 6.6
        box(C, x - 0.5, x + 0.5, F, 7.5, 0.0, 0.45)
        box(BU, x + 2.9, x + 3.5, 6.6, 8.2, -0.05, 0.03)
    hE = _cat_fr((21.4, VS), (21.4, 6.8))
    _archetti(K, -hE + 0.6, hE - 0.6, 6.4, 8)
    for x in (-2.4, 2.4):
        box(BU, x - 0.25, x + 0.25, 4.2, 5.8, -0.05, 0.03)
        arch_band(K, x, 5.8, 0.45, 0.45, 0.16, 0.0, 0.1, 8)
        with _alza(-1.9):                                # porte su Via Mameli, che qui è due metri più in basso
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
    box(C, -hT, hT, F, 0.0, 0.0, 0.28)
    for a, b in ((-hT, xp - 0.92), (xp + 0.92, hT)):     # lo zoccolo si ferma ai lati del portalino
        box(C, a, b, 0.0, 0.55, 0.0, 0.28)
        box(K, a, b, 0.55, 0.63, 0.0, 0.32)
    box(K, -0.07, 0.07, 13.3, 14.1, -0.3, -0.16)
    box(K, -0.3, 0.3, 13.75, 13.87, -0.3, -0.16)
    for k in range(9):                                   # dentelli dell'architrave del portalino
        box(K, xp - 1.0 + k * 0.25 - 0.05, xp - 1.0 + k * 0.25 + 0.05, 2.2, 2.3, 0.0, 0.2)
    for k in range(4):                                   # quattro gradini: davanti al portalino la piazza è mezzo metro sotto
        box("basolato", xp - 1.3 - k * 0.3, xp + 1.3 + k * 0.3, -1.4, 0.14 - k * 0.17, 0.0, 0.7 + k * 0.32)
    with _alza(-0.67):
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
    box("basolato", -hP, hP, -1.0, 0.12, 0.0, 0.5)
    box("basolato", -hP, -hP + 4.4, -1.0, -0.05, 0.0, 0.85)                       # verso il transetto la piazza scende: un gradino in più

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
    with _alza(0.6):
        box("basolato", -2.2, 2.2, -0.3, 0.16, 0.0, 1.5)
        box("basolato", -1.8, 1.8, 0.16, 0.32, 0.0, 1.0)
        for a, b in ((-hF + 1.3, -1.3), (1.3, hF - 1.3)):
            box(C, a, b, -0.6, 0.6, 0.0, 0.2)
    wedge(C, hF - 1.3, hF, [(0.35, 0.0), (1.5, 0.0), (0.35, 5.5)])
    for x in (-2.4, 2.4):
        with _alza(0.4):
            cyl("cor_cotto", x, 0.8, 0.12, 0.75, 0.2, 0.3, seg=8)
            ball("cor_verde", x, 1.1, 0.8, 0.38, seg=6)

    # Piazza Vittoria: due lampioni a tre luci
    for u, v, dz in ((5.0, 11.8, -0.62), (-8.5, 12.0, 0.0)):
        with _alza(dz):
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
    terra = lambda x, y: -0.235 - 0.138 * x + 0.121 * y                 # il pendio del gioco qui attorno, dalla quota del luogo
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
    with _alza(0.6):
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
    for tratto in ([(1.9, 8.0), (2.1, 3.4)], [(1.65, -3.5), (1.65, -9.1), (3.2, -9.1)]):        # e il terrazzo chiuso verso il paese
        _muro_grezzo(G, tratto, 2.45, sp=0.4, z0=-2.0)
    kit.frame[:] = GLOB
    slab("cas_terra", [(1.7, -9.0), (3.2, -9.0), (3.6, -1.5), (3.5, 5.8), (2.0, 8.0), (2.2, 3.1), (1.7, -3.3)], -1.0, 2.45)
    for k in range(7):                                    # gradoni della salita, tra il sostegno e il parapetto
        y = -8.0 + k * 2.6
        slab("basolato", [(4.2, y), (6.6, y + 0.1), (6.6, y + 0.55), (4.2, y + 0.45)], -2.0, -0.5 + 0.077 * y + 0.14)

    # 4. Lampioni del sentiero e blocchi delle mura messapiche a nord
    for x, y, dz in ((6.2, -2.6, -0.8), (6.6, 10.5, 0.1)):
        with _alza(dz):
            _lampione_lanterna(x, y)
    kit.frame[:] = GLOB
    for k, (x, y, lx, ly, hz, rot) in enumerate(((-3.6, 7.2, 1.6, 0.8, 0.75, 4), (-1.9, 7.3, 1.5, 0.8, 0.7, -3), (-0.3, 7.5, 1.4, 0.8, 0.8, 6),
                                                 (-2.8, 7.25, 1.5, 0.75, 0.65, 2), (-1.1, 7.4, 1.6, 0.75, 0.6, -5),
                                                 (-4.4, 9.6, 1.4, 0.8, 0.7, 12), (-3.9, 11.4, 1.5, 0.8, 0.72, 18), (-3.2, 13.2, 1.3, 0.8, 0.6, 25))):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        z0 = 0.72 if k in (3, 4) else -0.6
        su = 0.85 if k < 5 else terra(x, y)
        slab("cto_messapi", [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in
                             ((-lx / 2, -ly / 2), (lx / 2, -ly / 2), (lx / 2, ly / 2), (-lx / 2, ly / 2))], z0 + su, z0 + su + hz + (0.6 if z0 < 0 else 0.0))
    with _alza(terra(0.9, 9.0)):
        box("ferro", 0.9, 0.95, -0.2, 1.3, 9.0, 9.05)     # leggio del sito archeologico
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
    # In gioco dietro la falesia non c'è una collina: il dorso scende fino a terra verso l'interno, come un promontorio,
    # così da dietro e dai fianchi il modello è chiuso (prima si vedeva dentro, dal rovescio delle facce).
    PIEDE = -1.0
    for i in range(NY):                                   # dorso con la macchia, dal ciglio fino a terra
        a, b = top[i], top[i + 1]
        kit.add("zin_macchia", [a, (ZIN_FONDO, a[1], PIEDE), (ZIN_FONDO, b[1], PIEDE), b], [[3, 2, 1, 0]])   # verso l'alto
    for i, verso in ((0, 1), (NY, -1)):                   # fianchi, sotto la linea del dorso
        c = top[i]
        dorso = lambda z: max(ZIN_FONDO, c[0] + (ZIN_FONDO - c[0]) * (c[2] - z) / (c[2] - PIEDE))
        for j in range(NZ):
            a, b = G[i][j][0], G[i][j + 1][0]
            q = [a, b, (dorso(b[2]), b[1], b[2]), (dorso(a[2]), a[1], a[2])]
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

    # La roccia è fatta di triangoli staccati col verso deciso qui: il ricalcolo delle normali di kit.build su facce
    # staccate sceglie a caso, e in Unity metà della falesia spariva (facce girate).
    prima = kit.FLAT_SHEETS
    kit.FLAT_SHEETS = tuple(prima) + ("zin_roccia", "zin_grigia", "zin_ocra", "zin_ombra", "zin_buio", "zin_macchia")
    try:
        ob = kit.build("castro_zinzulusa")
    finally:
        kit.FLAT_SHEETS = prima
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


# Versione del ramo Castro/Gallipoli: non registrata, in gioco c'è quella più sotto (ha prefab e clearArea).
def gallipoli_castello_angioino():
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


# ---- Stazione di Galatina: fabbricato viaggiatori, pensilina, marciapiedi e giardino ----------------------------
# Pianta da OpenStreetMap (edificio way 423859769, pensilina 423859510, binari e marciapiedi), alzati dalle due foto
# di Palickap su Wikimedia Commons (CC BY-SA 4.0). Origine = punto del luogo in world.json (sul piazzale, 7 m davanti
# all'ingresso: da lì parte il giocatore), x est, y nord.
STA_A, STA_B = (-15.35, 4.07), (12.65, 9.67)             # fronte verso il piazzale
STA_T0, STA_T1 = (-54.65, 10.77), (45.35, 29.27)         # asse del primo binario
kit.COLORS.update({
    "sta_intonaco": (0.93, 0.87, 0.66), "sta_pietra": (0.79, 0.77, 0.73), "sta_zoccolo": (0.63, 0.62, 0.59),
    "sta_porta": (0.34, 0.41, 0.50), "sta_infisso": (0.20, 0.24, 0.30), "sta_verde": (0.24, 0.58, 0.22),
    "sta_bianco": (0.84, 0.84, 0.82), "sta_tetto": (0.27, 0.28, 0.29), "sta_giallo": (0.85, 0.69, 0.14),
    "sta_cemento": (0.60, 0.59, 0.56), "sta_aiuola": (0.27, 0.40, 0.18), "sta_terra": (0.50, 0.44, 0.36),
    "sta_muro": (0.88, 0.84, 0.64),
})


def galatina_stazione():
    I, K, Z, PO, INF, V = "sta_intonaco", "sta_pietra", "sta_zoccolo", "sta_porta", "sta_infisso", "vetrina"
    VE, W, CE = "sta_verde", "sta_bianco", "sta_cemento"
    sol = _collisioni_inizio()
    kit.set_frame(STA_A, STA_B)
    BASE = kit.frame[:]

    def G(x, d):
        return (BASE[0] + BASE[2] * x + BASE[4] * d, BASE[1] + BASE[3] * x + BASE[5] * d)

    def base():
        kit.frame[:] = BASE

    # misure: larghezze da OSM (28,5 x 8,5 m), altezze dalla foto del fronte
    WM, WA, WW, D = 9.2, 5.45, 14.25, 8.5                # corpo a due piani, avancorpo, ali, profondità
    SA, SB = 0.15, 0.12                                  # sporgenza dell'avancorpo davanti e dietro
    Z0, ZM0, ZM1, ZF, ZC, ZP, ZPC = 0.55, 4.1, 4.4, 7.55, 8.1, 8.95, 9.15
    AX, R, ZS = (-3.3, 0.0, 3.3), 1.13, 2.57             # tre arcate vetrate
    NX, NR, NS = 7.15, 0.62, 2.58                        # nicchie delle campate laterali

    # 1. Volumi
    base()
    sol(True)
    for s in (-1, 1):
        a, b = sorted((s * WA, s * WM))
        box(I, a, b, 0.0, ZM0, -D + 0.2, -0.2)
        box(I, a, b, ZM0, ZC, -D, 0.0)
        a, b = sorted((s * WM, s * WW))
        box(I, a, b, 0.0, ZM1, -D + 0.2, -0.25)
    box(I, -WA, WA, 0.0, ZM0, -D - SB + 0.5, SA - 0.5)
    box(I, -WA, WA, ZM0, ZC, -D - SB, SA)

    def muro(x0, x1, z1, ap, d0, d1):
        x = x0
        for a, b, zt in sorted(ap):
            box(I, x, a, 0.0, z1, d0, d1)
            _arco_muro(I, (a + b) / 2, zt - (b - a) / 2, (b - a) / 2, a, b, z1, d0, d1)
            x = b
        box(I, x, x1, 0.0, z1, d0, d1)

    def bugne(xc, w, z0, z1, d, p=0.12):
        """lesena a bugne alterne sul filo d."""
        n = max(1, round((z1 - z0) / 0.5))
        hh = (z1 - z0) / n
        box(Z, xc - w / 2, xc + w / 2, z0, z1, d, d + p - 0.04)
        for j in range(n):
            e = 0.05 if j % 2 else 0.0
            box(K, xc - w / 2 - e, xc + w / 2 + e, z0 + j * hh + 0.02, z0 + (j + 1) * hh - 0.02, d, d + p)

    def vetrata(a, d):
        """portone grigio-azzurro in basso, vetrata a riquadri e lunetta a raggiera, sul piano d."""
        box(PO, a - R, a + R, 0.0, 1.15, d - 0.04, d + 0.02)
        box(INF, a - 0.02, a + 0.02, 0.0, 1.15, d + 0.02, d + 0.035)
        for s in (-1, 1):
            box(INF, a + s * R * 0.5 - 0.3, a + s * R * 0.5 + 0.3, 0.2, 0.95, d + 0.02, d + 0.03)
            ball("ferro", a + s * 0.12, 0.95, d + 0.05, 0.04, seg=4)
        box(V, a - R, a + R, 1.15, ZS, d - 0.04, d)
        half_disc(V, a, ZS, R, d - 0.04, d, seg=10)
        for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
            box(INF, a + k * R - 0.025, a + k * R + 0.025, 1.15, ZS, d, d + 0.04)
        for z in (1.15, 1.62, 2.1, ZS):
            box(INF, a - R, a + R, z - 0.03, z + 0.03, d, d + 0.04)
        arch_band(INF, a, ZS, R * 0.45, R * 0.45, 0.05, d, d + 0.04, 8)
        arch_band(INF, a, ZS, R * 0.75, R * 0.75, 0.04, d, d + 0.04, 10)
        for j in range(1, 8):
            t = math.pi * j / 8
            tube(INF, (a + R * 0.45 * math.cos(t), ZS + R * 0.45 * math.sin(t), d + 0.02),
                 (a + R * math.cos(t), ZS + R * math.sin(t), d + 0.02), 0.02, seg=4)

    def fronte(av, wf, retro):
        """un fronte nel suo riferimento: filo delle campate laterali a d = 0, avancorpo a d = av, ali a d = -wf."""
        sol(True)
        muro(-WA, WA, ZM0, [(a - R, a + R, ZS + R) for a in AX], av - 0.5, av)
        for s in (-1, 1):
            a, b = sorted((s * WA, s * WM))
            muro(a, b, ZM0, [(s * NX - NR, s * NX + NR, NS + NR)], -0.2, 0.0)
        sol(False)
        # zoccolo a pezzi tra le aperture
        for a, b in ((-WA - 0.05, -3.3 - R), (-3.3 + R, -R), (R, 3.3 - R), (3.3 + R, WA + 0.05)):
            box(Z, a, b, 0.0, Z0, av, av + 0.06)
        for s in (-1, 1):
            a, b = sorted((s * WA, s * (WM + 0.05)))
            if retro:                                    # dietro le campate laterali hanno una porta
                box(Z, a, s * NX - NR, 0.0, Z0, 0.0, 0.05)
                box(Z, s * NX + NR, b, 0.0, Z0, 0.0, 0.05)
            else:
                box(Z, a, b, 0.0, Z0, 0.0, 0.05)
            a, b = sorted((s * WM, s * (WW + 0.05)))
            box(Z, a, b, 0.0, Z0, -wf, -wf + 0.05)
            # lesene a bugne: cantonali del corpo alto e bordi dell'avancorpo, sui due piani
            for (xc, df) in ((s * 8.85, 0.0), (s * 5.1, av)):
                bugne(xc, 0.7, Z0, ZM0, df)
                bugne(xc, 0.7, ZM1 + 0.06, ZF, df)
            bugne(s * 1.65, 1.04, Z0, ZS, av, 0.07)      # pilastri tra le arcate
            bugne(s * 4.59, 0.32, Z0, ZS, av, 0.07)
            box(K, s * (WW - 0.3) - 0.3, s * (WW - 0.3) + 0.3, Z0, ZM0, -wf, -wf + 0.08)     # cantonale dell'ala
        for a in AX:
            arch_band(K, a, ZS, R + 0.28, R + 0.28, 0.28, av, av + 0.1, 10)
            prism(K, [(a - 0.14, ZS + R - 0.02), (a - 0.2, ZS + R + 0.42), (a + 0.2, ZS + R + 0.42), (a + 0.14, ZS + R - 0.02)], av, av + 0.17)
            for s in (-1, 1):
                box(K, a + s * (R + 0.16) - 0.17, a + s * (R + 0.16) + 0.17, ZS - 0.14, ZS + 0.04, av, av + 0.14)
            box(K, a - R, a + R, 0.0, 0.05, av - 0.3, av + 0.12)
            vetrata(a, av - 0.28)
        for s in (-1, 1):
            x = s * NX                                   # nicchia cieca davanti, porta con sopraluce dietro
            arch_band(K, x, NS, NR + 0.2, NR + 0.2, 0.2, 0.0, 0.08, 8)
            for t in (-1, 1):
                box(K, x + t * (NR + 0.1) - 0.1, x + t * (NR + 0.1) + 0.1, Z0 if not retro else 0.0, NS, 0.0, 0.08)
            if retro:
                box(PO, x - NR, x + NR, 0.0, 2.1, -0.14, -0.1)
                box(INF, x - 0.02, x + 0.02, 0.0, 2.1, -0.1, -0.09)
                box(V, x - NR, x + NR, 2.1, NS, -0.14, -0.1)
                half_disc(V, x, NS, NR, -0.14, -0.1, seg=8)
                box(INF, x - NR, x + NR, 2.07, 2.13, -0.1, -0.08)
            # ali: porta ad arco (a sinistra davanti, su tutte e due dietro), nicchia cieca a destra davanti
            x = s * 11.6
            arch_band(K, x, NS, NR + 0.2, NR + 0.2, 0.2, -wf, -wf + 0.08, 8)
            for t in (-1, 1):
                box(K, x + t * (NR + 0.1) - 0.1, x + t * (NR + 0.1) + 0.1, 0.0, NS, -wf, -wf + 0.08)
            if retro or s < 0:
                box(PO, x - NR, x + NR, 0.0, NS, -wf, -wf + 0.03)
                half_disc(PO, x, NS, NR, -wf, -wf + 0.03, seg=8)
                box(INF, x - 0.02, x + 0.02, 0.0, NS, -wf + 0.03, -wf + 0.045)
                box(INF, x - NR, x + NR, NS - 0.03, NS + 0.03, -wf + 0.03, -wf + 0.045)
        # finestre del primo piano: cinque, ad arco, con davanzale e specchiatura
        for wx in (-NX, -3.3, 0.0, 3.3, NX):
            df = av if abs(wx) < 5 else 0.0
            _finestra_arco(wx, 5.4, 6.55, 0.45, d=df, cornice=K, buio=V)
            box(INF, wx - 0.02, wx + 0.02, 5.4, 7.0, df + 0.04, df + 0.07)
            box(INF, wx - 0.45, wx + 0.45, 6.52, 6.58, df + 0.04, df + 0.07)
            box(K, wx - 0.55, wx + 0.55, 4.95, 5.26, df, df + 0.05)

    kit.set_frame(G(-WA, 0.0), G(WA, 0.0))
    fronte(SA, 0.25, False)
    kit.set_frame(G(WA, -D), G(-WA, -D))
    fronte(SB, 0.2, True)

    # 2. Fasce, cornicione, attico a gradino, parapetti delle ali
    base()
    sol(False)
    for (hw, d0, d1, e) in ((WM, -D, 0.0, 0.0), (WA, -D - SB, SA, 0.012)):     # e: niente facce complanari tra i due
        box(K, -hw - 0.08, hw + 0.08, ZM0 - e, ZM1 - e, d0 - 0.08, d1 + 0.08)
        box(K, -hw - 0.14, hw + 0.14, ZM1 - 0.07 - e, ZM1 + 0.04 + e, d0 - 0.14, d1 + 0.14)
        box(K, -hw - 0.06, hw + 0.06, ZF - e, ZF + 0.25 + e, d0 - 0.06, d1 + 0.06)
        box(K, -hw - 0.2, hw + 0.2, ZC - 0.3 - e, ZC - 0.14 - e, d0 - 0.2, d1 + 0.2)
        box(K, -hw - 0.34, hw + 0.34, ZC - 0.14 - e, ZC + e, d0 - 0.34, d1 + 0.34)
    for (d0, d1) in ((-0.3, 0.0), (-D, -D + 0.3)):
        box(I, -WM, WM, ZC, ZP, d0, d1)
        box(K, -WM - 0.04, WM + 0.04, ZP, ZP + 0.1, d0 - 0.04, d1 + 0.04)
    for (d0, d1) in ((SA - 0.3, SA), (-D - SB, -D - SB + 0.3)):
        box(I, -WA, WA, ZC, ZPC, d0, d1)
        box(K, -WA - 0.04, WA + 0.04, ZPC, ZPC + 0.1, d0 - 0.04, d1 + 0.04)
        for x in (-WM + 0.32, -WA + 0.32, WA - 0.32, WM - 0.32):
            top = ZPC if abs(x) < WA else ZP
            box(K, x - 0.34, x + 0.34, ZC, top + 0.2, d0 - 0.05, d1 + 0.05)
    box(CE, -WM + 0.3, WM - 0.3, ZC, ZC + 0.03, -D + 0.3, -0.3)
    for s in (-1, 1):
        a, b = sorted((s * (WM - 0.3), s * WM))
        box(I, a, b, ZC, ZP, -D, 0.0)
        box(K, a - 0.04, b + 0.04, ZP, ZP + 0.1, -D, 0.0)
        a, b = sorted((s * WM, s * (WW + 0.08)))
        box(K, a, b, ZM0, ZM1, -D + 0.12, -0.17)
        box(K, a, b + 0.05, ZM1 - 0.07, ZM1 + 0.04, -D + 0.07, -0.12)
        a, b = sorted((s * WM, s * WW))
        for (d0, d1) in ((-0.5, -0.25), (-D + 0.2, -D + 0.45)):
            box(I, a, b, ZM1, 4.9, d0, d1)
            box(K, a, b, 4.9, 5.0, d0 - 0.04, d1 + 0.04)
        a, b = sorted((s * (WW - 0.25), s * WW))
        box(I, a, b, ZM1, 4.9, -D + 0.2, -0.25)
        box(K, a - 0.04, b + 0.04, 4.9, 5.0, -D + 0.2, -0.25)
        a, b = sorted((s * WM, s * (WW - 0.25)))
        box(CE, a, b, ZM1, ZM1 + 0.03, -D + 0.45, -0.5)
    # insegna verde sopra l'arco di mezzo, lampade a braccio
    box(VE, -1.1, 1.1, 4.43, 4.97, SA + 0.4, SA + 0.48)
    kit.inscription("GALATINA", -0.8, 0.9, 4.7, 0.27, SA + 0.485, mat="statua")
    for s in (-1, 1):
        tube("ferro", (s * 0.8, 4.7, SA), (s * 0.8, 4.7, SA + 0.4), 0.025, seg=4)
        tube("ferro", (s * 6.05, 3.85, 0.0), (s * 6.05, 3.95, 0.5), 0.02, seg=4)
        box("ferro", s * 6.05 - 0.1, s * 6.05 + 0.1, 3.72, 3.95, 0.42, 0.62)
        ball("statua", s * 6.05, 3.7, 0.52, 0.08, seg=5)

    # 3. Marciapiede davanti con le quattro fioriere di pietra
    sol(True)
    box(CE, -15.0, 15.0, 0.0, 0.12, -0.25, 2.3)
    for x in (-5.1, -1.65, 1.65, 5.1):
        box(K, x - 0.45, x + 0.45, 0.12, 0.7, 0.5, 1.4)
    sol(False)
    for x in (-5.1, -1.65, 1.65, 5.1):
        box("terra", x - 0.38, x + 0.38, 0.66, 0.73, 0.57, 1.33)
        _arredo("potted_plant_01", 800, x, 0.1, 0.95, 1.25)

    # 4. Pensilina: copertura con la fascia verde, colonne tonde bianche, travatura a piramidi con i nodi a sfera
    X0, X1, DP0, DP1, DC = -31.5, 23.7, -12.2, -8.3, -10.4
    box("sta_tetto", X0, X1, 4.7, 4.98, DP0, DP1)
    box(VE, X0 - 0.1, X1 + 0.1, 4.55, 5.05, DP0 - 0.1, DP0)
    for (a, b) in ((X0 - 0.1, -WW), (WW, X1 + 0.1)):
        box(VE, a, b, 4.55, 5.05, DP1, DP1 + 0.1)
    for (a, b) in ((X0 - 0.1, X0), (X1, X1 + 0.1)):
        box(VE, a, b, 4.55, 5.05, DP0, DP1)
    sol(True)
    for i in range(8):
        cyl(W, -28.5 + 7.0 * i, DC, 0.0, 3.85, 0.3, seg=10)
    sol(False)
    for i in range(8):
        cyl(Z, -28.5 + 7.0 * i, DC, 0.25, 0.5, 0.33, seg=10)
    for i in range(15):
        x = -28.5 + 3.5 * i
        ball(W, x, 3.95, DC, 0.11, seg=6)
        for (sx, sd) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            tube(W, (x, 3.95, DC), (x + sx * 1.75, 4.66, DC + sd * 1.55), 0.03, seg=4)
    tube(W, (-28.5, 3.95, DC), (20.5, 3.95, DC), 0.03, seg=4)
    for i in range(16):
        x = -30.25 + 3.5 * i
        tube(W, (x, 4.66, DC - 1.55), (x, 4.66, DC + 1.55), 0.025, seg=4)
    for sd in (-1, 1):
        tube(W, (-30.25, 4.66, DC + sd * 1.55), (22.25, 4.66, DC + sd * 1.55), 0.025, seg=4)
    for x in (-18.0, 17.0):                              # cartelli verdi appesi, scritti sui due lati
        box(VE, x - 1.3, x + 1.3, 2.95, 3.55, -11.44, -11.36)
        for s in (-1, 1):
            tube("ferro", (x + s * 1.1, 3.55, -11.4), (x + s * 1.1, 4.7, -11.4), 0.02, seg=4)
        kit.inscription("GALATINA", x - 0.9, x + 1.1, 3.25, 0.3, -11.355, mat="statua")
        kit.frame[:] = [BASE[0], BASE[1], -BASE[2], -BASE[3], -BASE[4], -BASE[5]]
        kit.inscription("GALATINA", -x - 0.9, -x + 1.1, 3.25, 0.3, 11.445, mat="statua")
        base()

    # 5. Giardini ai lati (palme, fontanella), muri di cinta col cancello, casotto (plausibile)
    for (a, b) in ((X0, -WW), (WW, 24.0)):
        box("sta_aiuola", a, b, 0.0, 0.08, -8.6, -0.5)
    sol(True)
    box("sta_muro", X0, -WW, 0.0, 1.3, -0.5, -0.25)
    box("sta_muro", WW, 16.4, 0.0, 1.9, -0.5, -0.25)
    box("sta_muro", 18.0, 24.0, 0.0, 1.9, -0.5, -0.25)
    box("sta_muro", 23.75, 24.0, 0.0, 1.9, -1.0, -0.5)
    for x in (16.4, 18.0):
        box(K, x - 0.2, x + 0.2, 0.0, 2.2, -0.58, -0.17)
    box(I, 24.0, 28.1, 0.0, 3.0, -4.4, -1.0)
    box(K, 18.7, 19.2, 0.0, 1.1, -7.5, -7.0)             # fontanella di pietra
    sol(False)
    box(K, X0, -WW, 1.3, 1.38, -0.54, -0.21)
    box(K, WW, 16.2, 1.9, 1.98, -0.54, -0.21)
    box(K, 18.2, 24.0, 1.9, 1.98, -0.54, -0.21)
    for x in (16.4, 18.0):
        box(K, x - 0.25, x + 0.25, 2.2, 2.3, -0.63, -0.12)
    for j in range(9):
        box("ferro", 16.66 + j * 0.135 - 0.012, 16.66 + j * 0.135 + 0.012, 0.1, 1.9, -0.39, -0.365)
    for z in (0.2, 1.75):
        box("ferro", 16.6, 17.8, z - 0.02, z + 0.02, -0.39, -0.36)
    box(K, 23.95, 28.15, 3.0, 3.12, -4.45, -0.95)
    box(PO, 25.0, 25.9, 0.0, 2.1, -1.0, -0.97)
    _finestra(27.0, 1.2, 2.0, 0.35, d=-1.0, cornice=K, buio=V)
    box(K, 18.6, 19.3, 1.1, 1.2, -7.6, -6.9)
    box(K, 18.75, 19.15, 0.45, 0.6, -7.0, -6.6)
    # le palme non sono nel modello: sono la palma_2 della libreria del gioco (campo "arredi" del luogo in world.json)
    for (x, d, r) in ((15.6, -2.2, 0.7), (21.8, -1.6, 0.6), (17.8, -6.9, 0.55), (-17.0, -2.5, 0.75), (-29.0, -2.4, 0.65), (-24.0, -6.8, 0.6)):
        lathe("sta_aiuola", x, d, 0.05, [(0.0, r * 0.8), (r * 0.5, r), (r * 1.0, r * 0.75), (r * 1.3, 0.1)], seg=7)

    # 6. Marciapiedi lungo i binari (riferimento del primo binario: d > 0 verso il fabbricato)
    hT = kit.set_frame(STA_T0, STA_T1)
    sol(True)
    box("basolato", -hT, hT, 0.0, 0.25, 1.95, 5.3)
    box(CE, -hT, hT, 0.0, 0.27, 1.6, 1.95)
    prism("basolato", [(hT, 0.0), (hT, 0.25), (hT + 2.5, 0.0)], 1.6, 5.3)
    prism("basolato", [(-hT - 2.5, 0.0), (-hT, 0.25), (-hT, 0.0)], 1.6, 5.3)
    box("sta_terra", -hT, hT, 0.0, 0.18, -3.8, -1.8)     # marciapiede tra i binari, basso, coi lampioni
    for d in (-4.0, -1.8):
        box(CE, -hT, hT, 0.0, 0.2, d, d + 0.2)
    sol(False)
    box("sta_giallo", -hT + 1.0, hT - 1.0, 0.25, 0.262, 2.4, 2.8)
    for x in (-40.0, -20.0, 0.0, 20.0, 40.0):
        _arredo("street_lamp_01", 340, x, 0.18, -2.8, 1.3)
    for x in (-21.0, -18.6, 17.4, 19.8):
        _arredo("painted_wooden_bench", 320, x, 0.25, 4.5, verso=(-1, 0))
    _arredo("metal_trash_can", 200, 21.6, 0.25, 4.7, 0.75)

    ob = kit.build("galatina_stazione")
    _collisioni_fine("galatina_stazione_collisioni")
    _posa_arredi()
    spec = {"sta_intonaco": ("rumore", 256, 0.015, 0.004), "sta_muro": ("rumore", 256, 0.02, 0.005),
            "sta_pietra": ("conci", 256, 8, 3, 0.05, 0.88, 0.10), "sta_zoccolo": ("conci", 256, 6, 3, 0.05, 0.86, 0.12),
            "sta_cemento": ("rumore", 256, 0.04, 0.02), "sta_aiuola": ("rumore", 256, 0.05, 0.02),
            "sta_terra": ("rumore", 256, 0.05, 0.02)}
    for nome, img in _pietre_texture("stazione_", 1890, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Guglia di Raimondello (Soleto) ----------------------------------------------
# Pianta e posto da OSM (way 676484480), quote da cinque foto con Tools/sorgenti/soleto_guglia/misure.json (scarto 2 pixel).
# Facce: 0 = sud, 1 = est (chiesa), 2 = nord, 3 = ovest (la strada).
SOL_C = (0.22, -1.23)
SOL_ANG = math.atan2(-4.28 + 3.58, 2.22 + 2.48)

kit.COLORS.update({
    "sol_carparo": (0.755, 0.635, 0.495), "sol_base": (0.83, 0.75, 0.61), "sol_leccese": (0.90, 0.85, 0.725),
    "sol_scolpito": (0.875, 0.815, 0.68), "sol_ombra": (0.66, 0.585, 0.46), "sol_buio": (0.085, 0.075, 0.065),
    "sol_bianca": (0.90, 0.89, 0.85), "sol_verde": (0.10, 0.25, 0.17), "sol_rossa": (0.40, 0.17, 0.10), "sol_ocra": (0.40, 0.28, 0.10),
    "sol_sfera": (0.66, 0.65, 0.61), "sol_ferro": (0.42, 0.42, 0.42),
})
kit.TILE.update({"sol_carparo": 2.6, "sol_base": 3.0, "sol_leccese": 2.6, "sol_scolpito": 1.3,
                 "sol_bianca": 0.8, "sol_verde": 0.8, "sol_rossa": 0.8, "sol_ocra": 0.8})
kit.FLAT_SHEETS += ("sol_bianca", "sol_verde", "sol_rossa", "sol_ocra")


def soleto_guglia():
    C, L, S, O, B = "sol_carparo", "sol_leccese", "sol_scolpito", "sol_ombra", "sol_buio"
    D = scultura.bestiario()
    cordone, punte, lg = scultura.cordone, scultura.punte, scultura.leggera
    maschera = scultura.scolpisci("maschera", [("u", (0, 0, 0.06), (0.17, 0.23, 0.17)), ("u", (0, -0.01, 0.23), (0.035, 0.075, 0.045)), ("u", (0, 0.09, 0.19), (0.13, 0.03, 0.05)),
                                               ("u", (0, -0.12, 0.18), (0.075, 0.030, 0.05)), ("u", (-0.15, 0.08, 0.04), (0.05, 0.07, 0.05)), ("u", (0.15, 0.08, 0.04), (0.05, 0.07, 0.05))], 0.018, 110)
    sol = _collisioni_inizio()
    sol(False)

    def lato(k, giro=0.0):
        """piano di una faccia, con l'origine sull'asse della torre (k anche a metà: 0.5 = spigolo; ottagono: k/2)."""
        a = SOL_ANG + k * math.pi / 2 + giro
        u0, u1 = math.cos(a), math.sin(a)
        kit.frame[:] = [SOL_C[0], SOL_C[1], u0, u1, u1, -u0]

    def anello(mat, w, z0, z1):
        lato(0)
        box(mat, -w, w, z0, z1, -w, w)

    def archetti(hw, n, z0, zt, d, sp, teste=()):
        """fila di n archetti pensili tra -hw e hw della faccia corrente: ghiera tonda, due punte dentro (trilobo), mensole a rulli."""
        s = 2 * hw / n
        a = s / 2 - 0.028
        zi = zt - a - 0.045                                                        # imposta
        q = [(-hw, zt), (hw, zt), (hw, zi)]
        for i in range(n - 1, -1, -1):
            xc = -hw + s * (i + 0.5)
            q += [(xc + a * math.cos(t), zi + a * math.sin(t)) for t in (math.pi * j / 7 for j in range(8))]
        q.append((-hw, zi))
        prism(L, q, d - 0.02, d + sp * 0.8)
        box(O, -hw, hw, zi - 0.02, zt - 0.01, d - 0.02, d + 0.012)
        for i in range(n):
            xc = -hw + s * (i + 0.5)
            pts = [(xc + (a + 0.004) * math.cos(t), zi + (a + 0.004) * math.sin(t)) for t in (math.pi * j / 7 for j in range(8))]
            scultura.nastro(S, pts, 0.042, d + sp * 0.75, d + sp + 0.012)
            for l in (-1, 1):                                                      # le punte del trilobo
                prism(S, [(xc + l * a * 1.02, zi + 0.02), (xc + l * a * 0.36, zi + a * 0.34), (xc + l * a * 0.80, zi + a * 0.72)], d, d + sp * 0.6)
            scultura.posa(S, lg("fiore", 40), xc, zi + a * 0.62, d + sp * 0.25, a * 0.62)
        h = zi - z0
        for i in range(n + 1):
            x = -hw + s * i
            if i in teste:
                scultura.posa(S, maschera, x, z0 + h * 0.48, d + sp * 0.35, h * 1.35)
                box(L, x - 0.075, x + 0.075, zi - h * 0.16, zi, d - 0.02, d + sp)
                continue
            for j, pr in enumerate((1.0, 0.74, 0.46)):
                zb = zi - h * (j + 1) / 3
                box(L, x - 0.072 + 0.006 * j, x + 0.072 - 0.006 * j, zb + h * 0.075, zb + h / 3, d - 0.02, d + sp * pr)

    def cornice(w, z0, z1, righe=2, giri=4, met=None):
        """marcapiano con le punte di diamante: gola sotto, fascia a punte, listello sopra."""
        h = z1 - z0
        for k in range(giri):
            if met:
                met(k)
                hw = w * math.tan(math.pi / 8)
            else:
                lato(k)
                hw = w
            for i in range(righe):
                z = z0 + h * (0.30 + 0.46 / righe * (i + 0.5))
                n = max(3, round(2 * hw / 0.135))
                punte(S, -hw + 0.05 + (0.034 if i % 2 else -0.034), hw - 0.05 + (0.034 if i % 2 else -0.034), z, w - 0.055, n, 0.034, 0.05)

    def pilastrini(w, z0, z1, mat=L):
        """pilastrino su ogni spigolo, staccato dal muro da una scanalatura."""
        for k in range(4):
            lato(k)
            e, i, c = w + 0.012, w - 0.225, 0.045
            scultura.lastra(mat, [(i, i), (e, i), (e, e - c), (e - c, e), (i, e)], z0, z1)

    def nodo(w, z0, z1, sp):
        for k in range(4):
            lato(k)
            box(L, w - 0.25, w + sp, z0, z1, w - 0.25, w + sp)

    def croce(mat, w, z0, z1):
        """corpo pieno del piano con gli angoli scavati per i pilastrini."""
        lato(0)
        m = w - 0.28
        box(mat, -w, w, z0, z1, -m, m)
        box(mat, -m, m, z0, z1, -w, w)

    def corona(w, zb0, zb1, za0, za1, zc, sp, wc, righe=2, teste_a=(), teste_b=()):
        """le due file di archetti e la cornice in cima a ogni piano."""
        lato(0)
        anello(L, w, zb1 - 0.02, zc)
        for k in range(4):
            lato(k)
            archetti(w - 0.27, 10, zb0, zb1, w, 0.10, teste_b)
            hw = w + sp - 0.19
            archetti(hw, 11, za0, za1, w, sp, teste_a)
            box(L, hw - 0.005, w + sp * 0.99, za0 + 0.30, za1, hw - 0.005, w + sp * 0.99)
            for j, pr in enumerate((0.8, 0.55, 0.28)):                              # mensola d'angolo a rulli
                zz = za0 + 0.30 - 0.10 * (j + 1)
                box(L, w - 0.2, w + sp * pr, zz + 0.022, zz + 0.10, w - 0.2, w + sp * pr)
        for z0, z1, s in ((zb0 + 0.02, zb0 + 0.10, 0.05), (zb0 + 0.125, zb0 + 0.20, 0.085), (zb0 + 0.20, zb1, 0.03)):
            nodo(w, z0, z1, s)
        h = zc - za1
        anello(L, wc - 0.13, za1, za1 + h * 0.30)
        anello(L, wc - 0.055, za1 + h * 0.30, za1 + h * 0.76) if righe else anello(L, wc - 0.075, za1 + h * 0.30, za1 + h * 0.62)
        if righe:
            cornice(wc, za1, zc, righe)
        anello(L, wc, za1 + h * (0.76 if righe else 0.62), zc)

    def capitello(x, d, z, r, h=0.2, mat=S):
        lathe(mat, x, d, z, [(0.0, r), (h * 0.12, r * 1.35), (h * 0.26, r * 1.02), (h * 0.76, r * 1.5), (h * 0.80, r * 1.78), (h, r * 1.78)], seg=6)

    def base(x, d, z, r, h=0.2):
        lathe(S, x, d, z, [(0.0, r * 1.85), (h * 0.35, r * 1.85), (h * 0.5, r * 1.45), (h * 0.72, r * 1.6), (h, r)], seg=6)

    def finestra(w, zs, zb, zi, zt, ricca):
        """bifora in uno strombo a tre colonnine per parte, archi a cordone, riquadro, bestie sulle imposte.
        zs davanzale, zb marcapiano basso, zi imposta (centro degli archi), zt cima del riquadro."""
        fasci = ((0.86, -0.04, 0.066), (0.70, -0.15, 0.066), (0.55, -0.26, 0.060))
        for s in (-1, 1):
            for i, (x, d, r) in enumerate(fasci):
                if ricca or i == 0:
                    rr = r if ricca else 0.045
                    for za, zc in ((zs + 0.17, zb - 0.05), (zb + 0.05, zi - 0.18)):
                        cordone(S, [(s * x, za, w + d), (s * x, zc, w + d)], rr * 1.12, 0.145 if ricca else 0.10, seg=5)
                else:
                    cyl(L, s * x, w + d, zs + 0.15, zi - 0.18, r * 0.9, seg=8)
                base(s * x, w + d, zs, r)
                capitello(s * x, w + d, zi - 0.2, r)
                lathe(S, s * x, w + d, zb - 0.06, [(0.0, r), (0.03, r * 1.5), (0.09, r * 1.5), (0.12, r)], seg=6)
            for x0, d1 in ((0.78, -0.11), (0.625, -0.22)):                         # gradini dello strombo
                box(L, *sorted((s * x0, s * 0.955)), zs, zi, w - 0.36, w + d1)
        for (x, d, r), b0, d1 in zip(fasci, (0.78, 0.625, 0.47), (-0.11, -0.22, -0.33)):
            arco = [(x * math.cos(t), zi + x * math.sin(t), w + d) for t in (math.pi * j / 24 for j in range(25))]
            if ricca or b0 == 0.78:
                cordone(S, arco, r * 1.12, 0.145 if ricca else 0.11, seg=5)
            else:
                cordone(L, arco[::2], r * 0.85, 0, seg=6)
            if b0 > 0.5:
                scultura.nastro(L, [(0.5 * (b0 + 0.955) * math.cos(t), zi + 0.5 * (b0 + 0.955) * math.sin(t)) for t in (math.pi * j / 14 for j in range(15))],
                                0.975 - b0, w - 0.36, w + d1)
        # traforo: due luci a punta col trilobo e l'occhio
        d0, d1, zc = w - 0.46, w - 0.36, zi - 0.06
        for s in (-1, 1):
            _vano_muro(L, _acuto_pts(s * 0.235, zc, 0.175, 0.34, 4), s * 0.235 - 0.245, s * 0.235 + 0.245, zi + 0.60, d0, d1)
            box(L, *sorted((s * 0.46, s * 0.955)), zs, zi, d0, d1)
            box(L, *sorted((s * 0.47, s * 0.64)), zi - 0.01, zi + 0.48, d0, d1)
            for l in (-1, 1):
                prism(L, [(s * 0.235 + l * 0.178, zc - 0.01), (s * 0.235 + l * 0.062, zc + 0.11), (s * 0.235 + l * 0.12, zc + 0.20)], d0, d1 - 0.02)
            cordone(S, [(x, z, d1 + 0.01) for x, z in _acuto_pts(s * 0.235, zc, 0.20, 0.38, 5)], 0.022, 0, seg=4)
        disc(B, 0.0, zi + 0.335, 0.125, d1, d1 + 0.006, seg=12)
        scultura.tornito(S, 0.0, zi + 0.335, [(0.118, d1), (0.118, d1 + 0.035), (0.158, d1 + 0.035), (0.158, d1)], seg=12)
        scultura.posa(S, lg("fiore", 60), 0.0, zi + 0.335, d1 + 0.004, 0.115)
        cyl(L, 0.0, w - 0.41, zs + 0.18, zi - 0.32, 0.080, 0.072, seg=10)
        base(0.0, w - 0.41, zs, 0.085, 0.22)
        scultura.posa(S, lg("capitello_foglie", 260), 0.0, zi - 0.34, w - 0.41, 0.225, kz=0.25)
        # riquadro e pennacchi
        for s in (-1, 1):
            box(L, *sorted((s * 0.985, s * 1.025)), zi + 0.10, zt, w - 0.02, w + 0.045)
            if ricca:
                scultura.posa(S, D["fiore"], s * 0.80, zt - 0.21, w + 0.015, 0.62)
                for t in (0.56, 0.72, 0.88, 1.04, 1.20, 1.36, 1.52):
                    scultura.posa(S, lg("alloro", 40), s * 0.985 * math.cos(t), zi + 0.985 * math.sin(t), w + 0.02, 0.30, giro=(t if s > 0 else math.pi - t) - math.pi / 2)
            else:
                prism(O, [(s * 0.955, zi + 0.55), (s * 0.955, zt - 0.13), (s * 0.44, zt - 0.13), (s * 0.70, zi + 0.76)], w - 0.01, w + 0.006)
                punte(S, zi + 0.42, zt - 0.05, s * 0.945, w, 9, 0.03, 0.04, dritto=True)
            b = ("leone", "grifone") if s < 0 else ("drago", "leone")
            scultura.posa(S, lg(b[0 if ricca else 1], 420), s * 1.03, zi + 0.10, w + 0.13, 0.52)
            box(L, *sorted((s * 0.90, s * 1.17)), zi, zi + 0.10, w - 0.02, w + 0.26)
        box(L, -1.025, 1.025, zt - 0.04, zt, w - 0.02, w + 0.05)
        if not ricca:
            punte(S, -0.94, 0.94, zt - 0.085, w, 20, 0.03, 0.04)

    def piano(w, z0, z1, zs, zb, zi, zt, ricca):
        """ordine in pietra leccese con una bifora aperta per faccia: dalla finestra si vede il cielo attraverso la torre."""
        T, m, f = 0.36, w - 0.28, 0.955
        for k in range(4):
            lato(k)
            box(L, m - 0.02, w - 0.27, z0, z1, m - 0.02, w - 0.27)
            box(L, -m, m, z0, zs, w - T, w)
            for s in (-1, 1):
                box(L, *sorted((s * f, s * m)), zs, zi, w - T, w)
                box(L, *sorted((s * m, s * (m - 0.12))), z0, z1, w - T - 0.02, w - 0.27)
            _vano_muro(L, arc_pts(0.0, zi, f, f, n=16), -m, m, z1, w - T, w)
            for x0, x1, y0, y1 in ((-m, -0.46, z0, z1), (0.46, m, z0, z1), (-0.46, 0.46, z0, zs), (-0.46, 0.46, zi + 0.6, z1)):
                box(B, x0, x1, y0, y1, w - 0.52, w - 0.462)                        # fodera scura all'interno
            finestra(w, zs, zb, zi, zt, ricca)
            for z, dent in ((zb, 0), (zi - 0.04, 1)):                              # marcapiani
                for s in (-1, 1):
                    x0, x1 = sorted((s * f, s * (w + 0.0)))
                    box(L, x0, x1, z - 0.065, z, w - 0.02, w + 0.045)
                    box(L, x0, x1, z, z + 0.075, w - 0.02, w + 0.085)
                    if dent:
                        punte(S, x0 + 0.05, x1 - 0.3, z + 0.10, w, 9, 0.03, 0.06)
        for z in (zb, zi - 0.04):
            nodo(w, z - 0.065, z, 0.06)
            nodo(w, z, z + 0.075, 0.105)
        pilastrini(w, z0, z1)
        for a, b, s in ((z0, z0 + 0.42, 0.10), (z0 + 0.42, z0 + 0.52, 0.06)):
            nodo(w, a, b, s)
        lato(0)
        box(B, -w + 0.4, w - 0.4, z0 + 0.02, z0 + 0.10, -w + 0.4, w - 0.4)
        box(B, -w + 0.4, w - 0.4, z1 - 0.1, z1 - 0.02, -w + 0.4, w - 0.4)

    # quote dalle foto (metri)
    W0, W1, W2, W3 = 2.52, 2.46, 2.35, 2.22

    # 1. i due piani in conci di carparo, coi cantonali chiari a denti e la parte bassa rifatta in conci più chiari
    for w, z0, z1 in ((W0, 0.0, 7.95), (W1, 8.15, 14.25)):
        sol(True)
        lato(0)
        box(C, -w + 0.29, w - 0.29, z0, z1, -w + 0.29, w - 0.29)
        sol(False)
        if z0:
            croce(C, w, z0, z1)
        pilastrini(w, z0, z1)
        n = round((z1 - z0) / 0.52)
        for k in range(4):
            lato(k)
            for i in range(n):
                a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
                for s in (-1, 1):
                    largo = 0.40 if (i + (s > 0)) % 2 else 0.52
                    box(L, *sorted((s * (w - 0.28), s * (w - largo))), a, b, w - 0.02, w + 0.010)
    m, p = W0 - 0.28, 2 * (W0 - 0.28) / 7                                           # muro vero, non lastre: da lontano le lastre sparirebbero
    for k, quote in ((3, (3.95, 4.5, 4.95, 4.9, 5.15, 5.7, 6.0)), (2, (4.4, 4.1, 3.6, 3.9, 3.4, 3.1, 2.9)), (0, (3.1, 3.6, 3.4, 4.2, 4.5, 4.4, 4.9)), (1, (0.4,) * 7)):
        lato(k)
        for i, z in enumerate(quote):
            box("sol_base", -m + p * i, -m + p * (i + 1), 0.0, z, W0 - 0.32, W0)
            box(C, -m + p * i, -m + p * (i + 1), z, 7.95, W0 - 0.32, W0)
    sol(True)
    anello("sol_base", W0 + 0.12, 0.0, 0.28)
    sol(False)
    anello("sol_base", W0 + 0.055, 0.28, 0.62)
    anello(L, W0, 7.72, 8.04)
    for k in range(4):
        lato(k)
        archetti(W0 - 0.27, 10, 7.22, 7.86, W0, 0.085)
    nodo(W0, 7.24, 7.86, 0.04)
    anello(L, W0 + 0.07, 7.86, 7.98)
    anello(L, W0 + 0.12, 8.02, 8.15)
    corona(W1, 13.70, 14.24, 14.50, 15.14, 15.40, 0.20, 2.76, righe=0)
    # 2. e 3. i due piani con le bifore; la cornice, i grifi sugli spigoli, la balaustra
    sol(True)
    for w, z0, z1 in ((W1 + 0.2, 14.5, 15.4), (W2, 15.4, 22.44), (W3, 22.44, 30.6)):
        lato(0)
        scultura._COLL["on"] = False
        v = [kit.P(x, z, d) for z in (z0, z1) for x, d in ((-w, -w), (w, -w), (w, w), (-w, w))]
        o = len(scultura._COLL["v"])
        scultura._COLL["v"].extend(v)
        scultura._COLL["f"].extend([[i + o for i in q] for q in ([3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7])])
    sol(False)
    piano(W2, 15.40, 20.95, 16.50, 17.97, 19.47, 20.62, False)
    corona(W2, 20.78, 21.34, 21.50, 22.18, 22.44, 0.22, 2.66)
    piano(W3, 22.44, 27.95, 23.50, 25.12, 26.58, 27.66, True)
    corona(W3, 27.78, 28.38, 28.55, 29.28, 29.54, 0.24, 2.58, teste_a=(1, 3, 6, 8, 10), teste_b=(4,))
    for k in range(4):
        lato(k)
        for z0, z1, s, h in ((16.24, 16.36, 0.10, 1.03), (16.38, 16.50, 0.20, 1.10)):
            box(L, -h, h, z0, z1, W2 - 0.02, W2 + s)
        for z0, z1, s, h in ((23.22, 23.29, 0.08, 1.17), (23.29, 23.41, 0.14, 1.22), (23.41, 23.50, 0.22, 1.26)):
            box(L, -h, h, z0, z1, W3 - 0.02, W3 + s)
        punte(S, -1.17, 1.17, 23.38, W3 + 0.14, 19, 0.03, 0.05)
        punte(S, -1.11, 1.23, 23.32, W3 + 0.14, 19, 0.03, 0.05)
        scultura.posa(S, maschera, -1.24, 23.33, W3 + 0.12, 0.42)
        lato(k + 0.5)
        scultura.posa(S, lg("grifone", 1200), 0.0, 22.44, (W3 + 0.23) * math.sqrt(2), 1.14)
    # balaustra: lastra con cinque arcatelle traforate per parte e lo stemma in mezzo
    WB, z = 2.46, 29.54
    anello(L, WB - 0.10, z - 0.05, z + 0.02)
    for k in range(4):
        lato(k)
        box(L, -WB, WB, z, z + 0.86, WB - 0.12, WB)
        box(L, -WB, WB, z, z + 0.10, WB - 0.12, WB + 0.03)
        for s in (-1, 1):
            for i in range(5):
                x = s * (0.56 + 0.385 * i)
                pts = [(x - 0.155, z + 0.12)] + [(x - 0.155 * math.cos(t), z + 0.62 + 0.155 * math.sin(t)) for t in (math.pi * j / 6 for j in range(7))] + [(x + 0.155, z + 0.12)]
                scultura.nastro(S, pts, 0.035, WB - 0.01, WB + 0.035)
                for zz in (z + 0.27, z + 0.575):
                    for ax, az in ((0.052, 0), (-0.052, 0), (0, 0.052), (0, -0.052)):
                        disc(B, x + ax, zz + az, 0.044, WB, WB + 0.008, seg=6)
                    scultura.nastro(S, [(x + 0.118 * math.cos(t), zz + 0.118 * math.sin(t)) for t in (math.pi * j / 4 for j in range(9))], 0.022, WB, WB + 0.02)
        for s in (-1, 1):
            box(L, s * 0.33 - 0.02, s * 0.33 + 0.02, z + 0.1, z + 0.84, WB, WB + 0.04)
        for s in (-1, 1):
            scultura.posa(S, lg("girale", 180), s * 0.15, z + 0.30, WB + 0.01, 0.17, s=s)
        scultura.posa(S, lg("croce_fiorita", 200) if "croce_fiorita" in D else D["fiore"], 0.0, z + 0.58, WB + 0.01, 0.19)
        cyl(S, WB - 0.10, WB - 0.10, z + 1.06, z + 1.30, 0.075, 0.095, seg=8)
    anello(O, WB - 0.12, z - 0.03, z + 0.03)
    for k in range(4):
        lato(k)
        box(L, -WB - 0.0, WB + 0.0, z + 0.86, z + 0.98, WB - 0.14, WB + 0.02)
        box(L, -WB - 0.06, WB + 0.06, z + 0.98, z + 1.08, WB - 0.16, WB + 0.06)
        punte(S, -WB + 0.02, WB - 0.02, z + 0.92, WB + 0.02, 36, 0.034, 0.045)

    # 4. lanterna ottagonale: basamento ad archetti, otto bifore a ghimberga, colonnine a cordone, bestie sugli spigoli
    G8 = math.pi / 8

    def otto(k):
        lato(k / 2)

    def prisma8(mat, ap, z0, z1):
        lato(0, G8)
        cyl(mat, 0.0, 0.0, z0, z1, ap / math.cos(G8), seg=8)

    AB, ZP = 2.10, 31.82
    sol(True)
    prisma8(L, AB, z, ZP - 0.27)
    sol(False)
    prisma8(L, AB + 0.02, ZP - 0.27, ZP - 0.20)
    prisma8(L, 2.165, ZP - 0.20, ZP - 0.08)
    prisma8(L, 2.22, ZP - 0.08, ZP)
    cornice(2.22, ZP - 0.27, ZP, 1, 8, otto)
    AP, ZI, ZA = 1.74, 33.95, 35.16
    HF = AP * math.tan(G8)
    for k in range(8):
        otto(k)
        archetti(AB * math.tan(G8) - 0.02, 4, 30.86, ZP - 0.27, AB, 0.12, (0, 4) if k % 2 else (0, 2, 4))
        # muro con la bifora
        _vano_muro(L, _acuto_pts(0.0, ZI, 0.47, 0.86, 6), -HF, HF, ZA + 0.62, AP - 0.24, AP)
        for s in (-1, 1):
            box(L, *sorted((s * 0.47, s * HF)), ZP, ZI, AP - 0.24, AP)
            box(L, *sorted((s * 0.235, s * 0.48)), ZP, ZI, AP - 0.24, AP - 0.16)
            _vano_muro(L, _acuto_pts(s * 0.122, ZI + 0.02, 0.088, 0.20, 3), s * 0.122 - 0.13, s * 0.122 + 0.13, ZI + 0.80, AP - 0.24, AP - 0.16)
            box(B, *sorted((s * 0.235, s * HF * 0.84)), ZP, ZI + 0.9, AP - 0.30, AP - 0.242)
            x, d = s * 0.385, AP - 0.09
            cordone(S, [(x, ZP + 0.14, d), (x, ZI - 0.14, d)], 0.066, 0.14, seg=5)
            base(x, d, ZP, 0.055, 0.15)
            capitello(x, d, ZI - 0.15, 0.055, 0.17)
            x, d = s * 0.545, AP + 0.045
            cordone(S, [(x, ZP + 0.14, d), (x, ZI + 0.02, d)], 0.066, 0.14, seg=5)
            base(x, d, ZP, 0.055, 0.15)
            capitello(x, d, ZI + 0.01, 0.055, 0.17)
            cordone(S, [(s * 0.555, ZI + 0.22, AP + 0.05), (0.0, ZA - 0.02, AP + 0.05)], 0.062, 0.10, seg=5)
        cordone(S, [(x, zz, AP - 0.07) for x, zz in _acuto_pts(0.0, ZI + 0.02, 0.40, 0.72, 6)], 0.050, 0.10, seg=5)
        cyl(L, 0.0, AP - 0.17, ZP + 0.13, ZI - 0.17, 0.050, 0.046, seg=8)
        base(0.0, AP - 0.17, ZP, 0.055, 0.15)
        scultura.posa(S, lg("capitello_foglie", 160), 0.0, ZI - 0.18, AP - 0.17, 0.145, kz=0.18)
        scultura.nastro(S, [(0.105 * math.cos(t), ZI + 0.40 + 0.135 * math.sin(t)) for t in (math.pi * j / 6 for j in range(13))], 0.032, AP - 0.17, AP - 0.125)
        disc(B, 0.0, ZI + 0.40, 0.09, AP - 0.17, AP - 0.152, seg=8)
        scultura.posa(S, lg("fiore", 40), 0.0, ZI + 0.40, AP - 0.155, 0.075)
        archetti(HF + 0.02, 3, ZA, 35.78, AP, 0.14)
        otto(k + 0.5)                                                              # spigolo
        x, d = 0.0, AP / math.cos(G8) - 0.0
        cordone(S, [(x, ZP + 0.18, d), (x, ZI - 0.14, d)], 0.105, 0.17, seg=7)
        base(x, d, ZP, 0.092, 0.2)
        capitello(x, d, ZI - 0.16, 0.092, 0.22)
        scultura.posa(S, lg(("leone", "grifone", "drago", "pantera")[k % 4], 420), x, ZI + 0.06, d + 0.05, 0.52)
        cyl(S, 0.0, 2.10, 36.06, 36.22, 0.075, 0.09, seg=6)
    prisma8(B, AP - 0.32, ZP - 0.02, ZP + 0.03)
    prisma8(B, AP - 0.25, ZI + 0.92, ZI + 0.97)
    sol(True)
    scultura._COLL["on"] = True
    prisma8(L, AP, ZA + 0.55, 35.86)
    sol(False)
    prisma8(L, 1.93, 35.78, 35.86)
    prisma8(L, 1.945, 35.86, 35.98)
    prisma8(L, 2.00, 35.98, 36.08)
    cornice(2.00, 35.78, 36.08, 1, 8, otto)

    # 5. cupola a sesto acuto: spicchi a zig-zag bianco, verde, rosso e ocra, costoloni, sfera e parafulmine
    prof = [(36.42, 1.60), (36.80, 1.575), (37.15, 1.54), (37.5, 1.46), (37.9, 1.33), (38.35, 1.12), (38.8, 0.84), (39.10, 0.56), (39.28, 0.34)]
    prisma8(L, 1.58, 36.08, 36.30)
    prisma8(S, 1.52, 36.30, 36.44)

    def raggio(q):
        q = min(max(q, prof[0][0]), prof[-1][0])
        for (a, ra), (b, rb) in zip(prof, prof[1:]):
            if q <= b:
                return ra + (rb - ra) * (q - a) / (b - a)
        return prof[-1][1]

    fasce, q = [], 35.79
    while q < 39.4:                                                                # dal basso: ocra, rosso, verde, bianco
        for mat, h in (("sol_ocra", 0.20), ("sol_rossa", 0.22), ("sol_verde", 0.19), ("sol_bianca", 0.17)):
            fasce.append((mat, q, q + h))
            q += h
    for k in range(8):
        otto(k)
        for mat, a, b in fasce:
            for s in (-1, 1):
                for i in range(3):
                    v = []
                    for e, zz in ((i, a), (i + 1, a), (i + 1, b), (i, b)):
                        t = e / 3
                        h = min(max(zz + 0.44 * t * raggio(zz) / 1.54, prof[0][0]), prof[-1][0])
                        r = raggio(h)
                        v.append(kit.P(s * t * r * math.sin(G8), h, r * math.cos(G8)))
                    if max(p[2] for p in v) - min(p[2] for p in v) > 0.02 and abs(v[0][2] - v[3][2]) + abs(v[1][2] - v[2][2]) > 0.01:
                        kit.add(mat, v, [[0, 1, 2, 3][::s]])                       # fogli singoli: il verso lo decidiamo noi
        otto(k + 0.5)
        cordone(L, [(0.0, h, r + 0.01) for h, r in prof], 0.052, 0, seg=6)
    lato(0)
    cyl(L, 0.0, 0.0, 39.16, 39.30, 0.40, 0.33, seg=12)
    lathe("sol_sfera", 0.0, 0.0, 39.22, [(0.45 * (1 - math.cos(t)), max(0.01, 0.45 * math.sin(t))) for t in (math.pi * i / 10 for i in range(11))], seg=18)
    tube("sol_ferro", (0.0, 40.08, 0.0), (0.0, 43.03, 0.0), 0.030, 0.014, seg=5)

    ob = kit.build("soleto_guglia")
    bm = bmesh.new()                                                               # le maioliche diventano un guscio solo: a pezzetti, da lontano verrebbero scartate
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    maioliche = [i for i, q in enumerate(ob.data.materials) if q.name in kit.FLAT_SHEETS]
    bmesh.ops.remove_doubles(bm, verts=list({v for f in bm.faces if f.material_index in maioliche for v in f.verts}), dist=0.001)
    bm.to_mesh(ob.data)
    bm.free()
    ob["lod1_min"] = 0.40
    ob["lod1_fermi"] = "sol_bianca,sol_verde,sol_rossa,sol_ocra,sol_base,sol_carparo,sol_sfera"
    if "bozza" not in sys.argv:                                                    # "-- bozza": salta la pulizia nei giri di prova
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    _collisioni_fine("soleto_guglia_collisioni")
    spec = {"sol_carparo": ("conci", 256, 10, 6, 0.045, 1.16, 0.08), "sol_base": ("conci", 256, 7, 4, 0.05, 0.86, 0.10),
            "sol_leccese": ("conci", 256, 8, 3, 0.025, 0.95, 0.06), "sol_scolpito": ("rumore", 128, 0.05, 0.02)}
    spec.update({m: ("conci", 128, 8, 8, 0.10, 0.62, 0.05) for m in ("sol_bianca", "sol_verde", "sol_rossa", "sol_ocra")})
    scultura.vesti(ob, _pietre_texture("soleto_", 1397, spec))


# ---- Piazza Salandra (Nardò) -------------------------------------------------------
# Pianta da OSM (piazza way 1088768948, guglia way 417662337, San Trifone way 417669855, Palazzo di Città way 417666940);
# alzati dalle foto Wikimedia Commons elencate in Tools/sorgenti/nardo_piazza/LEGGIMI.md.
NAR_PZ = [(15.2, -14.5), (21.8, -9.1), (46.7, 1.8), (44.5, 6.0), (14.7, 11.2), (14.6, 10.2), (7.8, 13.4), (-2.3, 20.7),
          (-6.2, 21.3), (-12.4, 27.2), (-17.9, 22.6), (-11.7, 16.1), (-20.4, 7.6), (-12.7, 2.9), (-25.5, -11.6),
          (-21.7, -14.7), (-18.8, -11.5), (-10.4, -17.7), (-6.9, -12.7), (-2.6, -16.1), (-6.4, -20.7), (-1.0, -24.7)]
NAR_TRIFONE = [(-11.2, -17.1), (-19.4, -27.7), (-27.1, -21.5), (-21.7, -14.7), (-18.8, -11.5)]
NAR_BAR = [(-6.4, -20.7), (-10.4, -17.7), (-6.9, -12.7), (-2.6, -16.1)]
NAR_G = (7.6, -3.3)                                   # centro della guglia
NAR_SED = (-18.66, -3.85), (-12.7, 2.9)               # fronte del Sedile (9 m)

kit.COLORS.update({
    "nar_calce": (0.93, 0.91, 0.86), "nar_giallo": (0.91, 0.79, 0.47), "nar_rosso": (0.74, 0.38, 0.32),
    "nar_crema": (0.90, 0.85, 0.72), "nar_carparo": (0.76, 0.63, 0.42), "nar_pietra": (0.89, 0.83, 0.69),
    "nar_basolato": (0.74, 0.70, 0.62), "nar_zoccolo": (0.66, 0.62, 0.55), "nar_buio": (0.11, 0.10, 0.09),
    "nar_vetro": (0.17, 0.21, 0.25), "nar_ferro": (0.10, 0.10, 0.11), "nar_legno": (0.34, 0.23, 0.14),
    "nar_verde": (0.15, 0.30, 0.21), "nar_intaglio": (0.80, 0.67, 0.45), "nar_sfera": (0.70, 0.70, 0.69), "nar_tenda": (0.60, 0.10, 0.10), "nar_bianco": (0.95, 0.95, 0.93),
})
kit.TILE.update({"nar_calce": 5.0, "nar_giallo": 5.0, "nar_rosso": 5.0, "nar_crema": 5.0, "nar_carparo": 2.6,
                 "nar_pietra": 2.8, "nar_basolato": 4.0, "nar_zoccolo": 3.0, "nar_intaglio": 0.8})


def _intaglio_texture(nome, file):
    """texture ripetibile di pietra scolpita ad arabeschi (girali specchiati, stelo, rosetta) in rilievo chiaro su fondo scuro."""
    import numpy as np
    n = 128
    yy, xx = np.mgrid[0:n, 0:n] / n
    pts = []

    def girale(cx, cy, r, giri, s, fase):
        for t in np.linspace(0, 1, 70):
            a = fase + s * 2 * np.pi * giri * t
            rr = r * (1 - 0.78 * t)
            for mx in (cx + rr * np.cos(a), 1 - cx - rr * np.cos(a)):
                pts.append((mx, cy + rr * np.sin(a)))

    girale(0.27, 0.25, 0.20, 1.5, 1, np.pi / 2)
    girale(0.27, 0.75, 0.20, 1.5, -1, -np.pi / 2)
    for t in np.linspace(0, 1, 40):
        pts.append((0.5, t))
        pts.append((0.5 + 0.09 * np.cos(2 * np.pi * t), 0.5 + 0.09 * np.sin(2 * np.pi * t)))
        pts.append((0.5 + 0.07 * np.cos(2 * np.pi * t), 0.0 + 0.07 * np.sin(2 * np.pi * t)))
        for s in (-1, 1):
            pts.append((0.5 + s * 0.23 * t, 0.5 + 0.10 * np.sin(np.pi * t)))
            pts.append((0.5 + s * 0.23 * t, 0.0 + 0.10 * np.sin(np.pi * t)))
    d = np.full((n, n), 9.0)
    for px, py in pts:
        dx = np.abs(xx - px % 1.0)
        dy = np.abs(yy - py % 1.0)
        d = np.minimum(d, np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)))
    h = np.clip(1.25 - d / 0.035, 0, 1)
    luce = h - np.roll(np.roll(h, 2, 0), -2, 1)
    rng = np.random.default_rng(1769)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (0.66 + 0.40 * h + 0.35 * luce + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", file)
    img.file_format = "PNG"
    img.save()
    return img


def nardo_piazza():
    W, GI, RO, CR, KC, PT = "nar_calce", "nar_giallo", "nar_rosso", "nar_crema", "nar_carparo", "nar_pietra"
    B, V, FE, LG, VE, Z = "nar_buio", "nar_vetro", "nar_ferro", "nar_legno", "nar_verde", "nar_zoccolo"
    IN = "nar_intaglio"
    FD = 0.25                                         # i fronti stanno 25 cm davanti al filo OSM (coprono le case del gioco)
    sol = _collisioni_inizio()

    def mondo():
        kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

    # 1. Selciato
    sol(True)
    slab("nar_basolato", NAR_PZ, 0.0, 0.08)
    sol(False)

    def finestra(x, z0, z1, hw, fd, cornice, buio, chiusa=None):
        """finestra con cornice, più l'infisso: vetri con traversi bianchi oppure persiane verdi chiuse."""
        _finestra(x, z0, z1, hw, fd, cornice, buio)
        if chiusa is None:
            chiusa = int(abs(x * 7.3 + z0 * 3.1 + kit.frame[0])) % 3 == 0
        if chiusa:
            box(VE, x - hw, x + hw, z0, z1, fd + 0.04, fd + 0.07)
            box(B, x - 0.012, x + 0.012, z0, z1, fd + 0.07, fd + 0.076)
            n = max(3, int((z1 - z0) / 0.5))
            for k in range(1, n):
                zk = z0 + (z1 - z0) * k / n
                box(B, x - hw + 0.05, x + hw - 0.05, zk - 0.012, zk + 0.012, fd + 0.07, fd + 0.076)
        else:
            box(V, x - hw, x + hw, z0, z1, fd + 0.04, fd + 0.05)
            box("nar_bianco", x - 0.03, x + 0.03, z0, z1, fd + 0.05, fd + 0.075)
            for zk in (z0 + (z1 - z0) * 0.36, z0 + (z1 - z0) * 0.7):
                box("nar_bianco", x - hw, x + hw, zk - 0.02, zk + 0.02, fd + 0.05, fd + 0.07)
            for s in (-1, 1):
                box("nar_bianco", *sorted((x + s * hw, x + s * (hw - 0.05))), z0, z1, fd + 0.05, fd + 0.07)

    def portone(x, hw, zt, fd, arco, cornice, legno):
        """portone a due ante con specchiature in rilievo, battuta e pomelli."""
        _portone(x, hw, zt, fd, arco, cornice, legno)
        zs = zt - hw if arco else zt
        box(B, x - 0.014, x + 0.014, 0.02, zs, fd + 0.05, fd + 0.058)
        for s in (-1, 1):
            xc = x + s * hw * 0.5
            for za, zb in ((0.22, zs * 0.4), (zs * 0.47, zs - 0.18)):
                box(legno, xc - hw * 0.34, xc + hw * 0.34, za, zb, fd + 0.05, fd + 0.085)
                box(legno, xc - hw * 0.22, xc + hw * 0.22, za + 0.12, zb - 0.12, fd + 0.085, fd + 0.105)
            ball(FE, x + s * 0.09, zs * 0.44, fd + 0.08, 0.035, seg=5)

    def dentelli(mat, x0, x1, z0, z1, d0, d1, passo=0.5):
        passo *= 1.5
        n = max(1, int((x1 - x0) / passo))
        for k in range(n):
            xk = x0 + (x1 - x0) * (k + 0.5) / n
            box(mat, xk - passo * 0.2, xk + passo * 0.2, z0, z1, d0, d1)

    def balcone(x, z, hw, fd, sporto=0.85, mat=CR):
        box(mat, x - hw, x + hw, z - 0.16, z, fd - 0.02, fd + sporto)
        for s in (-0.7, 0.0, 0.7):
            box(mat, x + s * hw - 0.08, x + s * hw + 0.08, z - 0.5, z - 0.16, fd - 0.02, fd + sporto * 0.7)
        box(FE, x - hw, x + hw, z + 0.95, z + 1.0, fd + sporto - 0.05, fd + sporto)
        for s in (-1, 1):
            box(FE, x + s * hw - 0.02, x + s * hw + 0.02, z + 0.95, z + 1.0, fd, fd + sporto)
            box(FE, x + s * hw - 0.02, x + s * hw + 0.02, z, z + 0.95, fd + sporto - 0.05, fd + sporto - 0.01)
        n = max(2, int(2 * hw / 0.24))
        for i in range(1, n):
            xi = x - hw + 2 * hw * i / n
            box(FE, xi - 0.012, xi + 0.012, z, z + 0.95, fd + sporto - 0.04, fd + sporto - 0.016)

    def frontone(x, z, hw, fd, mat=CR):
        """timpano spezzato a volute sopra una finestra."""
        prism(mat, [(x - hw - 0.3, z), (x - hw - 0.3, z + 0.14), (x - 0.25, z + 0.55), (x - 0.25, z + 0.38)], fd - 0.02, fd + 0.22)
        prism(mat, [(x + hw + 0.3, z), (x + 0.25, z + 0.38), (x + 0.25, z + 0.55), (x + hw + 0.3, z + 0.14)], fd - 0.02, fd + 0.22)
        ball(mat, x, z + 0.42, fd + 0.1, 0.16, seg=6)

    def elementi(xc, el, fd, cornice=CR):
        for e in el:
            t, x = e[0], xc + e[1]
            if t == "porta":                          # x, mezza larghezza, colmo, ad arco, materiale
                portone(x, e[2], e[3], fd, e[4] if len(e) > 4 else False, cornice, e[5] if len(e) > 5 else LG)
            elif t == "fin":                          # x, z0, z1, mezza larghezza, timpano
                hw = e[4] if len(e) > 4 else 0.5
                finestra(x, e[2], e[3], hw, fd, cornice, B)
                if len(e) > 5 and e[5]:
                    frontone(x, e[3] + 0.36, hw, fd, cornice)
            elif t == "arco":                         # x, z0, imposta, mezza larghezza
                _finestra_arco(x, e[2], e[3], e[4], fd, cornice, B)
                box(V, x - e[4], x + e[4], e[2], e[3], fd + 0.04, fd + 0.05)
                half_disc(V, x, e[3], e[4], fd + 0.04, fd + 0.05, seg=8)
                box("nar_bianco", x - 0.03, x + 0.03, e[2], e[3] + e[4], fd + 0.05, fd + 0.075)
                box("nar_bianco", x - e[4], x + e[4], e[3] - 0.02, e[3] + 0.02, fd + 0.05, fd + 0.07)
            elif t == "balc":                         # x, z, mezza larghezza del balcone, [x delle portefinestre]
                balcone(x, e[2], e[3], fd, mat=cornice)
                for dx in (e[4] if len(e) > 4 else (0.0,)):
                    finestra(x + dx, e[2] + 0.02, e[2] + 2.5, 0.55, fd, cornice, B, False)
                    frontone(x + dx, e[2] + 2.86, 0.55, fd, cornice)
            elif t == "vetrina":                      # x, mezza larghezza, colmo
                box(V, x - e[2], x + e[2], 0.35, e[3], fd - 0.03, fd + 0.03)
                box(cornice, x - e[2] - 0.15, x + e[2] + 0.15, e[3], e[3] + 0.2, fd - 0.02, fd + 0.12)
                for s in (-1, 1):
                    box(cornice, x + s * e[2] - 0.08 + s * 0.08, x + s * e[2] + 0.08 + s * 0.08, 0.0, e[3], fd - 0.02, fd + 0.1)
                box(FE, x - 0.03, x + 0.03, 0.35, e[3], fd + 0.03, fd + 0.06)
            elif t == "lume":                         # x, quota: braccio di ferro a ricciolo con due globi
                tube(FE, (x, e[2], fd), (x, e[2] + 0.3, fd + 0.85), 0.03, seg=4)
                tube(FE, (x, e[2] - 0.35, fd), (x, e[2] + 0.1, fd + 0.45), 0.02, seg=4)
                tube(FE, (x - 0.24, e[2] + 0.3, fd + 0.85), (x + 0.24, e[2] + 0.3, fd + 0.85), 0.02, seg=4)
                for s in (-1, 1):
                    ball("nar_bianco", x + s * 0.24, e[2] + 0.5, fd + 0.85, 0.16, seg=8)
            elif t == "tenda":                        # x, mezza larghezza, quota
                wedge("nar_tenda", x - e[2], x + e[2], [(fd, e[3]), (fd + 1.5, e[3] - 0.6), (fd + 1.5, e[3] - 0.8), (fd, e[3] - 0.12)])
            elif t == "loggia":                       # x, z0, imposta, mezza larghezza: arcone vetrato con balaustra
                hw = e[4]
                box(V, x - hw, x + hw, e[2], e[3], fd - 0.04, fd + 0.03)
                half_disc(V, x, e[3], hw, fd - 0.04, fd + 0.03, seg=10)
                for s in (-1, 1):
                    box(cornice, x + s * hw - 0.14 + s * 0.14, x + s * hw + 0.14 + s * 0.14, e[2], e[3], fd - 0.02, fd + 0.18)
                arch_band(cornice, x, e[3], hw + 0.28, hw + 0.28, 0.28, fd - 0.02, fd + 0.18, 10)
                box(cornice, x - 0.16, x + 0.16, e[3] + hw + 0.05, e[3] + hw + 0.55, fd - 0.02, fd + 0.26)
                for i in range(-1, 2):
                    box(FE, x + i * hw * 0.5 - 0.025, x + i * hw * 0.5 + 0.025, e[2], e[3] + hw * 0.85, fd + 0.03, fd + 0.06)
                box(FE, x - hw, x + hw, e[3] - 0.03, e[3] + 0.03, fd + 0.03, fd + 0.06)
                box(cornice, x - hw - 0.35, x + hw + 0.35, e[2] - 0.2, e[2], fd - 0.02, fd + 0.45)
                box(cornice, x - hw - 0.3, x + hw + 0.3, e[2] + 0.85, e[2] + 0.97, fd + 0.2, fd + 0.42)
                n = int(2 * hw / 0.3) + 2
                for i in range(n + 1):
                    xi = x - hw - 0.25 + (2 * hw + 0.5) * i / n
                    cyl(cornice, xi, fd + 0.31, e[2], e[2] + 0.85, 0.06, seg=5)

    def casa(x0, x1, h, mat, el, prof=7.0, fasce=(), fd=FD, cornice=CR, vasi=(), tavoli=()):
        """casa del perimetro nel lato corrente: volume, zoccolo, cornicione, attico e gli elementi di facciata."""
        sol(True)
        box(mat, x0, x1, 0.0, h, -prof, fd)
        sol(False)
        box(cornice, x0 - 0.04, x1 + 0.04, h, h + 0.3, -prof, fd + 0.35)
        box(mat, x0, x1, h + 0.3, h + 0.8, -prof, fd - 0.2)
        box(Z, x0, x1, 0.0, 0.8, fd, fd + 0.05)
        for z in fasce:
            box(cornice, x0, x1, z, z + 0.18, fd, fd + 0.1)
        elementi((x0 + x1) / 2, el, fd, cornice)
        dentelli(cornice, x0 + 0.1, x1 - 0.1, h - 0.2, h, fd, fd + 0.2, 0.55)
        tube(Z, (x1 - 0.22, 0.3, fd + 0.08), (x1 - 0.22, h, fd + 0.08), 0.05, seg=5)
        tube(Z, (x1 - 0.22, h - 0.05, fd + 0.08), (x1 - 0.22, h + 0.12, fd + 0.3), 0.05, seg=5)
        xk = x0 + (x1 - x0) * 0.3
        box(mat, xk - 0.4, xk + 0.4, h + 0.8, h + 1.5, -prof * 0.55, -prof * 0.55 + 0.7)
        box(cornice, xk - 0.48, xk + 0.48, h + 1.5, h + 1.6, -prof * 0.55 - 0.08, -prof * 0.55 + 0.78)
        for xv in vasi:
            _arredo("potted_plant_01", 250, (x0 + x1) / 2 + xv, 0.08, fd + 0.55, 1.2)
        for xv in tavoli:
            _arredo("outdoor_table_chair_set_01", 600, (x0 + x1) / 2 + xv, 0.08, fd + 2.4)

    # 2. Palazzo di Città: loggiato a sette arcate su colonne, piano nobile con l'arcone centrale e l'orologio
    hl = kit.set_frame((46.7, 1.8), (21.8, -9.1))
    n = 7
    bay = 2 * hl / n
    xs = [-hl + bay * (i + 0.5) for i in range(n)]
    ZS, RA, Z1, Z2 = 4.55, bay / 2 - 0.42, 6.7, 12.4
    PL = 4.0                                          # profondità del loggiato
    sol(True)
    box(W, -hl, hl, 0.0, Z1, -8.0, FD - PL)
    box(W, -hl, hl, Z1 + 0.3, Z2, -8.0, FD - 0.8)
    for s in (-1, 1):
        box(W, *sorted((s * hl, s * (hl - 0.55))), 0.0, Z1, FD - PL, FD - 0.7)
    sol(False)
    for xc in xs:
        _arco_muro(W, xc, ZS, RA, xc - bay / 2, xc + bay / 2, Z1, FD - 0.7, FD)
        arch_band(W, xc, ZS, RA + 0.17, RA + 0.17, 0.17, FD, FD + 0.07, 8)
        box(W, xc - 0.14, xc + 0.14, ZS + RA, ZS + RA + 0.4, FD, FD + 0.14)
        tube(FE, (xc, ZS + RA - 0.03, FD - 0.35), (xc, ZS + 0.3, FD - 0.35), 0.012, seg=4)
        ball("nar_bianco", xc, ZS + 0.12, FD - 0.35, 0.2, seg=8)
    for i in range(n + 1):
        x = max(-hl + 0.45, min(hl - 0.45, -hl + bay * i))
        sol(True)
        cyl(W, x, FD - 0.35, 0.5, ZS - 0.32, 0.33, seg=10)
        sol(False)
        box(W, x - 0.45, x + 0.45, 0.0, 0.5, FD - 0.8, FD + 0.1)
        box(W, x - 0.43, x + 0.43, ZS - 0.32, ZS, FD - 0.78, FD + 0.08)
        cyl(W, x, FD - 0.35, ZS - 0.44, ZS - 0.32, 0.38, seg=10)
    box(W, -hl, hl, Z1 - 0.12, Z1, FD - PL, FD - 0.7)                              # soffitto del loggiato
    for xc in (xs[1], xs[3], xs[5]):                                               # porte sotto il loggiato
        portone(xc, 0.8, 3.1, FD - PL, False, CR, LG)
    for xc in (xs[0], xs[2], xs[4], xs[6]):
        finestra(xc, 1.4, 2.9, 0.5, FD - PL, CR, B)
    box(W, -hl - 0.1, hl + 0.1, Z1, Z1 + 0.3, FD - PL, FD + 0.4)                   # cornice marcapiano
    for i in range(n):
        x0, x1, xc = xs[i] - bay / 2, xs[i] + bay / 2, xs[i]
        if i == 3:                                                                 # arcone mistilineo del balcone centrale
            box(W, x0, xc - 1.35, Z1 + 0.3, 10.2, FD - 0.8, FD - 0.05)
            box(W, xc + 1.35, x1, Z1 + 0.3, 10.2, FD - 0.8, FD - 0.05)
            _arco_muro(W, xc, 10.2, 1.35, x0, x1, Z2, FD - 0.8, FD - 0.05, 10)
            for s in (-1, 1):
                box(W, *sorted((xc + s * 1.35, xc + s * 1.02)), 9.85, 10.2, FD - 0.8, FD - 0.05)
                box(W, *sorted((xc + s * 1.75, xc + s * 1.35)), Z1 + 0.3, 10.3, FD - 0.05, FD + 0.1)
            arch_band(W, xc, 10.2, 1.62, 1.62, 0.27, FD - 0.05, FD + 0.12, 10)
            box(W, xc - 1.35, xc + 1.35, Z1 + 0.3, 7.9, FD - 0.25, FD - 0.05)
            box(B, xc - 0.55, xc + 0.55, Z1 + 0.3, 9.4, FD - 0.82, FD - 0.77)
            prism(W, [(xc - 1.5, Z2 + 0.9), (xc - 1.2, Z2 + 1.7), (xc - 0.5, Z2 + 1.95), (xc, Z2 + 2.6), (xc + 0.5, Z2 + 1.95),
                      (xc + 1.2, Z2 + 1.7), (xc + 1.5, Z2 + 0.9)], FD - 0.45, FD - 0.1)
            box(CR, xc - 0.5, xc + 0.5, Z2 + 1.0, Z2 + 1.8, FD - 0.1, FD - 0.02)   # stemma
        else:
            box(W, x0, x1, Z1 + 0.3, Z2, FD - 0.8, FD - 0.05)
            if i < 6:
                finestra(xc, 8.2, 10.5, 0.6, FD - 0.05, W, B)
                frontone(xc, 10.86, 0.6, FD - 0.05, W)
                box(W, xc - 1.0, xc + 1.0, 7.7, 7.9, FD - 0.05, FD + 0.45)
                for k in range(6):
                    cyl(W, xc - 0.85 + 0.34 * k, FD + 0.33, 7.9, 8.55, 0.07, seg=5)
                box(W, xc - 1.0, xc + 1.0, 8.55, 8.66, FD + 0.2, FD + 0.45)
                ball(W, xc, 7.5, FD + 0.12, 0.2, seg=6)
            else:                                                                  # orologio
                disc(W, xc, 9.6, 0.78, FD - 0.05, FD + 0.1, seg=16)
                disc("nar_bianco", xc, 9.6, 0.62, FD + 0.1, FD + 0.13, seg=16)
                box(FE, xc - 0.02, xc + 0.02, 9.6, 10.05, FD + 0.13, FD + 0.15)
                prism(FE, [(xc, 9.58), (xc + 0.32, 9.74), (xc + 0.33, 9.78), (xc, 9.62)], FD + 0.13, FD + 0.15)
                box(W, xc - 0.9, xc + 0.9, 8.4, 8.6, FD - 0.05, FD + 0.2)
    for i in range(n + 1):                                                         # lesene con capitello
        x = max(-hl + 0.32, min(hl - 0.32, -hl + bay * i))
        box(W, x - 0.3, x + 0.3, Z1 + 0.3, Z2 - 0.5, FD - 0.05, FD + 0.1)
        box(W, x - 0.38, x + 0.38, Z2 - 0.95, Z2 - 0.5, FD - 0.05, FD + 0.18)
        ball(W, x, Z2 - 1.15, FD + 0.12, 0.16, seg=5)
    box(W, -hl - 0.3, hl + 0.3, Z2 - 0.5, Z2, FD - 0.05, FD + 0.16)
    box(W, -hl - 0.3, hl + 0.3, Z2, Z2 + 0.35, -8.0, FD + 0.45)
    dentelli(W, -hl, hl, Z2 - 0.18, Z2, FD + 0.16, FD + 0.36, 0.5)
    dentelli(W, -hl, hl, Z1 - 0.16, Z1, FD, FD + 0.22, 0.5)
    for i in range(n + 1):
        if i not in (3, 4, 6, 7):
            lathe(W, max(-hl + 0.32, min(hl - 0.32, -hl + bay * i)), FD - 0.35, Z2 + 0.9,
                  [(0.0, 0.14), (0.08, 0.2), (0.25, 0.26), (0.42, 0.14), (0.5, 0.2), (0.56, 0.06)], seg=6)
    for xc in (xs[1], xs[5]):                                                      # targhe di marmo sotto il loggiato
        box("nar_bianco", xc + 1.25, xc + 1.95, 1.5, 2.4, FD - PL, FD - PL + 0.04)
    box(W, -hl, hl, Z2 + 0.35, Z2 + 0.9, -8.0, FD - 0.1)
    # torretta con la campana sopra l'orologio
    xt = xs[6]
    box(W, xt - 0.9, xt + 0.9, Z2 + 0.9, Z2 + 2.3, FD - 2.2, FD - 0.5)
    box(W, xt - 1.0, xt + 1.0, Z2 + 2.3, Z2 + 2.45, FD - 2.3, FD - 0.4)
    for s in (-1, 1):
        tube(FE, (xt + s * 0.5, Z2 + 2.45, FD - 1.35), (xt, Z2 + 3.9, FD - 1.35), 0.03, seg=4)
    tube(FE, (xt - 0.3, Z2 + 3.3, FD - 1.35), (xt + 0.3, Z2 + 3.3, FD - 1.35), 0.025, seg=4)
    lathe(FE, xt, FD - 1.35, Z2 + 2.75, [(0.0, 0.2), (0.25, 0.14), (0.45, 0.06)], seg=6)

    # ala gialla accanto al palazzo (verso Piazza San Domenico)
    hl = kit.set_frame((21.8, -9.1), (15.2, -14.5))
    casa(-hl, hl, 13.2, GI, [("porta", -1.2, 0.75, 2.7, False, VE), ("fin", 1.9, 1.5, 2.9, 0.45),
                             ("fin", -1.2, 4.6, 6.1, 0.5), ("balc", 0.9, 7.6, 1.3), ("fin", -2.6, 8.4, 10.1, 0.45), ("lume", 2.9, 3.9)],
         prof=9.0, fasce=(3.6, 7.1), cornice=W)
    for s in (-1, 1):
        box(W, *sorted((s * hl, s * (hl - 0.5))), 0.8, 13.2, FD, FD + 0.08)

    # 3. Lato nord: tre case con balconi (colori e numero dei piani dalle foto, aperture verosimili)
    hl = kit.set_frame((14.7, 11.2), (44.5, 6.0))
    casa(-hl, -5.0, 11.6, CR, [("porta", -3.2, 0.65, 2.6), ("porta", 0.0, 0.95, 3.3, True), ("vetrina", 3.1, 1.1, 2.7),
                               ("balc", 0.0, 4.5, 1.5), ("fin", -3.2, 5.3, 7.0, 0.5, True), ("fin", 3.2, 5.3, 7.0, 0.5, True),
                               ("fin", -3.2, 8.7, 10.2), ("fin", 0.0, 8.7, 10.2), ("fin", 3.2, 8.7, 10.2), ("lume", -1.6, 3.4)], fasce=(4.0, 8.0), vasi=(-1.5, 1.5))
    casa(-5.0, 6.0, 10.3, W, [("porta", -3.6, 0.7, 2.7), ("vetrina", 0.0, 1.3, 2.8), ("porta", 3.6, 0.9, 3.2, True),
                              ("balc", -2.7, 5.2, 1.3), ("balc", 2.7, 5.2, 1.3), ("lume", 1.9, 3.7)], fasce=(4.6,))
    casa(6.0, hl, 10.0, RO, [("vetrina", -2.2, 1.2, 2.8), ("porta", 2.2, 0.8, 2.8), ("tenda", -2.2, 1.6, 3.5),
                             ("balc", 0.0, 5.0, 3.4, (-2.0, 2.0))], fasce=(4.4,), cornice=W, tavoli=(-3.2, -0.6))

    # palazzo con gli arconi vetrati e la balaustra (angolo nord-ovest)
    hl = kit.set_frame((7.8, 13.4), (14.6, 10.2))
    casa(-hl, hl, 10.6, CR, [("porta", 0.0, 0.85, 3.0, True), ("loggia", 0.0, 5.4, 7.2, 1.55)], fasce=(4.7,))
    hl = kit.set_frame((-2.3, 20.7), (7.8, 13.4))
    casa(-hl, hl, 10.65, CR, [("porta", -3.2, 0.7, 2.7), ("vetrina", 3.1, 1.1, 2.7), ("loggia", -3.0, 5.4, 7.2, 1.55),
                             ("loggia", 3.0, 5.4, 7.2, 1.55), ("lume", 0.0, 3.9)], fasce=(4.7,))
    hl = kit.set_frame((-12.4, 27.2), (-6.2, 21.3))
    casa(-hl, hl, 10.3, W, [("porta", -1.6, 0.8, 3.0, True), ("fin", 2.0, 1.5, 2.9), ("balc", 0.0, 5.0, 1.4)], fasce=(4.4,))
    hl = kit.set_frame((-11.7, 16.1), (-17.9, 22.6))
    casa(-hl, hl, 9.95, CR, [("porta", 1.5, 0.7, 2.7), ("fin", -1.8, 1.5, 2.9), ("fin", -1.8, 5.6, 7.3, 0.5, True),
                            ("fin", 1.5, 5.6, 7.3, 0.5, True)], fasce=(4.4,))
    hl = kit.set_frame((-20.4, 7.6), (-11.7, 16.1))
    casa(-hl, hl, 9.6, W, [("porta", -3.0, 0.9, 3.2, True), ("vetrina", 1.5, 1.4, 2.8), ("balc", -3.0, 5.0, 1.3),
                           ("balc", 2.0, 5.0, 1.3), ("lume", -0.7, 3.6)], fasce=(4.4,), vasi=(-4.4,))

    # casa bianca tra il Sedile e San Trifone, con il bar
    hl = kit.set_frame((-25.5, -11.6), NAR_SED[0])
    casa(-hl, hl, 9.0, W, [("porta", -3.3, 0.7, 2.8), ("porta", 0.0, 0.95, 3.3, True), ("vetrina", 3.3, 1.0, 2.7),
                           ("balc", 0.0, 5.0, 1.6), ("arco", -3.3, 5.5, 6.9, 0.5), ("arco", 3.3, 5.5, 6.9, 0.5), ("lume", 1.65, 3.6)], fasce=(4.4,), vasi=(-1.4, 1.4))

    # 4. Sedile: cubo di carparo con arconi vetrati su due lati, attico e coronamento con le tre statue
    hs = kit.set_frame(*NAR_SED)
    FS = kit.frame[:]
    HS = 8.4
    sol(True)
    box(KC, -hs, hs - 0.5, 0.0, HS, -9.0, -0.5)
    sol(False)
    box(KC, hs, hs + FD, 0.0, HS, 0.0, FD)

    def sedile_faccia(statue):
        sol(True)
        box(KC, -hs, -2.3, 0.0, 3.3, -0.5, FD)
        box(KC, 2.3, hs, 0.0, 3.3, -0.5, FD)
        sol(False)
        _arco_muro(KC, 0.0, 3.3, 2.3, -hs, hs, HS, -0.5, FD, 12)
        box(V, -2.3, 2.3, 0.08, 3.3, -0.32, -0.28)
        half_disc(V, 0.0, 3.3, 2.3, -0.32, -0.28, seg=12)
        for i in range(-4, 5):                                                     # grata
            zt = 3.3 + math.sqrt(max(0.0, 2.3 ** 2 - (i * 0.5) ** 2))
            box(FE, i * 0.5 - 0.025, i * 0.5 + 0.025, 0.08, zt, -0.27, -0.23)
        for z in (1.1, 2.2, 3.3, 4.4):
            w = 2.3 if z <= 3.3 else math.sqrt(2.3 ** 2 - (z - 3.3) ** 2)
            box(FE, -w, w, z - 0.025, z + 0.025, -0.27, -0.23)
        arch_band(KC, 0.0, 3.3, 2.62, 2.62, 0.32, FD, FD + 0.12, 12)
        box(KC, -0.25, 0.25, 5.75, 6.5, FD, FD + 0.22)
        for s in (-1, 1):
            x0, x1 = sorted((s * (hs - 0.95), s * hs))
            box(KC, x0, x1, 1.4, 7.0, FD, FD + 0.16)
            box(KC, x0 - 0.08, x1 + 0.08, 0.0, 1.4, FD, FD + 0.26)
            box(KC, x0 - 0.08, x1 + 0.08, 7.0, 7.4, FD, FD + 0.24)
            box(KC, *sorted((s * 2.62, s * 2.3)), 0.0, 3.3, FD, FD + 0.1)
        box(KC, -hs, hs, 7.4, 7.6, FD, FD + 0.2)
        box(KC, -hs, hs, 8.1, 8.4, FD, FD + 0.42)
        dentelli(KC, -hs, hs, 7.9, 8.1, FD, FD + 0.3, 0.45)
        box(KC, -hs, hs, 7.6, 7.66, FD, FD + 0.12)
        for s in (-1, 1):                                                          # cancello a due ante dentro la grata
            box(FE, *sorted((s * 0.75, s * 0.69)), 0.08, 2.5, -0.23, -0.19)
            ball(KC, s * (hs - 0.95), 7.2, FD + 0.2, 0.13, seg=5)
            ball(KC, s * hs, 7.2, FD + 0.2, 0.13, seg=5)
        box(FE, -0.75, 0.75, 2.47, 2.53, -0.23, -0.19)
        for z in (2.0, 3.0, 4.0, 5.0, 6.0):                                        # ricorsi delle paraste
            for s in (-1, 1):
                box(KC, *sorted((s * (hs - 0.98), s * (hs + 0.0))), z, z + 0.08, FD + 0.16, FD + 0.19)
        # attico con riquadri e stemma
        for x in (-2.7, 2.7):
            box(KC, x - 1.0, x + 1.0, 8.75, 9.4, FD - 0.1, FD - 0.02)
            box(IN, x - 0.88, x + 0.88, 8.83, 9.32, FD - 0.02, FD)
        box(KC, -0.6, 0.6, 8.6, 9.6, FD - 0.1, FD + 0.06)
        ball(KC, 0.0, 9.1, FD + 0.06, 0.3, seg=6)
        # coronamento: pinnacoli, volute e statue
        for x in (-hs + 0.35, hs - 0.35):
            lathe(KC, x, FD - 0.45, 9.9, [(0.0, 0.26), (0.2, 0.28), (0.35, 0.12), (0.6, 0.24), (0.85, 0.12), (1.15, 0.04)], seg=6)
        if statue:
            box(KC, -0.5, 0.5, 9.9, 10.8, FD - 0.9, FD - 0.1)
            box(KC, -0.6, 0.6, 10.8, 10.95, FD - 1.0, FD)
            kit.statue(0.0, 10.95, FD - 0.5, 2.1)
            for s in (-1, 1):
                kit.spiral(KC, s * 1.05, 10.3, 0.42, FD - 0.6, FD - 0.35, s=s)
                lathe(KC, s * 1.95, FD - 0.45, 9.9, [(0.0, 0.24), (0.25, 0.3), (0.45, 0.14), (0.75, 0.3), (1.0, 0.2), (1.2, 0.05)], seg=6)
                box(KC, s * 3.0 - 0.35, s * 3.0 + 0.35, 9.9, 10.4, FD - 0.8, FD - 0.1)
                kit.statue(s * 3.0, 10.4, FD - 0.45, 1.7)

    sedile_faccia(True)
    box(KC, -hs - 0.4, hs + 0.4, HS, HS + 0.02, -9.4, FD + 0.4)
    box(KC, -hs, hs + FD - 0.1, HS + 0.02, 9.7, -9.0, FD - 0.1)
    box(KC, -hs - 0.15, hs + FD + 0.05, 9.7, 9.9, -9.15, FD + 0.05)
    # fianco verso nord: stesso arcone
    kit.frame[:] = [FS[0] + FS[2] * hs - FS[4] * hs, FS[1] + FS[3] * hs - FS[5] * hs, -FS[4], -FS[5], FS[2], FS[3]]
    sedile_faccia(False)

    # 5. San Trifone: volume sulla sagoma OSM, facciata a due ordini con fastigio
    sol(True)
    slab(PT, NAR_TRIFONE, 0.0, 12.2)
    sol(False)
    ht = kit.set_frame((-11.2, -17.1), (-18.8, -11.5))
    box(Z, -ht, ht, 0.0, 1.0, 0.0, 0.12)
    for x in (-ht + 0.4, -2.1, 2.1, ht - 0.4):
        for z0, z1 in ((1.0, 6.4), (7.25, 11.5)):
            box(PT, x - 0.32, x + 0.32, z0, z1, 0.0, 0.16)
            box(PT, x - 0.4, x + 0.4, z0, z0 + 0.3, 0.0, 0.22)
            box(PT, x - 0.42, x + 0.42, z1 - 0.45, z1, 0.0, 0.24)
    for z, p in ((6.4, 0.2), (6.95, 0.42), (11.5, 0.2), (11.95, 0.45)):
        box(PT, -ht - p + 0.15, ht + p - 0.15, z, z + 0.3, 0.0, p)
    portone(0.0, 1.05, 3.6, 0.0, False, PT, LG)
    box(LG, -0.02, 0.02, 0.02, 3.6, 0.05, 0.07)
    frontone(0.0, 3.9, 1.05, 0.0, PT)
    box(PT, -0.5, 0.5, 4.7, 5.6, 0.0, 0.1)
    ball(PT, 0.0, 5.15, 0.1, 0.28, seg=6)
    for s in (-1, 1):
        x = s * (ht + 2.1 - 0.4) / 2
        box(PT, x - 0.7, x + 0.7, 2.0, 4.9, 0.0, 0.06)
        box("nar_zoccolo", x - 0.5, x + 0.5, 2.25, 4.65, 0.06, 0.08)
        box(PT, x - 0.65, x + 0.65, 8.3, 10.4, 0.0, 0.06)
        ball(PT, x, 9.35, 0.08, 0.3, seg=6)
    _finestra_arco(0.0, 8.2, 9.8, 0.75, 0.0, PT, B)
    for xk in (-0.38, 0.0, 0.38):
        box(FE, xk - 0.02, xk + 0.02, 8.2, 9.8 + math.sqrt(0.75 ** 2 - xk ** 2), 0.04, 0.07)
    for zk in (8.7, 9.25, 9.8):
        box(FE, -0.75, 0.75, zk - 0.02, zk + 0.02, 0.04, 0.07)
    dentelli(PT, -ht + 0.1, ht - 0.1, 6.78, 6.95, 0.0, 0.3, 0.42)
    dentelli(PT, -ht + 0.1, ht - 0.1, 11.78, 11.95, 0.0, 0.32, 0.42)
    box(PT, -1.9, 1.9, 0.08, 0.2, 0.0, 0.95)
    box(PT, -1.6, 1.6, 0.2, 0.32, 0.0, 0.55)
    box(FE, -0.035, 0.035, 15.3, 16.25, -0.305, -0.235)
    box(FE, -0.3, 0.3, 15.85, 15.92, -0.305, -0.235)
    for s in (-1, 1):                                                              # capitelli a ricciolo
        for x in (-ht + 0.4, -2.1, 2.1, ht - 0.4):
            ball(PT, x + s * 0.3, 6.12, 0.2, 0.1, seg=5)
            ball(PT, x + s * 0.3, 11.22, 0.2, 0.1, seg=5)
    box(PT, -1.3, 1.3, 7.95, 8.1, 0.0, 0.3)
    # fastigio
    prism(PT, [(-2.4, 12.25), (-2.4, 13.0), (-1.5, 13.3), (-0.9, 14.2), (0.0, 14.9), (0.9, 14.2), (1.5, 13.3), (2.4, 13.0),
               (2.4, 12.25)], -0.5, -0.05)
    box(PT, -0.45, 0.45, 13.0, 13.9, -0.05, 0.03)
    ball(PT, 0.0, 15.1, -0.27, 0.22, seg=6)
    for x in (-ht + 0.45, -2.6, 2.6, ht - 0.45):
        lathe(PT, x, -0.3, 12.25, [(0.0, 0.26), (0.25, 0.3), (0.45, 0.13), (0.8, 0.28), (1.1, 0.16), (1.5, 0.04)], seg=6)
    for s in (-1, 1):
        kit.spiral(PT, s * 3.3, 12.7, 0.4, -0.4, -0.15, s=s)

    # 6. Casetta del bar, isolata tra San Trifone e Piazza San Domenico
    sol(True)
    slab(CR, NAR_BAR, 0.0, 7.4)
    sol(False)
    mondo()
    slab(W, [(-6.4 - 0.2, -20.7 - 0.2), (-10.4 - 0.25, -17.7), (-6.9, -12.7 + 0.25), (-2.6 + 0.25, -16.1)], 7.4, 7.65)
    hb = kit.set_frame((-2.6, -16.1), (-6.9, -12.7))
    elementi(0.0, [("vetrina", 0.0, 1.5, 2.8), ("tenda", 0.0, 2.0, 3.5), ("balc", 0.0, 4.6, 1.2)], 0.0, W)
    kit.inscription("BAR", -0.9, 0.9, 3.85, 0.4, 0.03, "lettere")
    hb = kit.set_frame((-6.9, -12.7), (-10.4, -17.7))
    elementi(0.0, [("fin", 0.0, 1.5, 2.9), ("fin", 0.0, 5.0, 6.5)], 0.0, W)
    hb = kit.set_frame((-6.4, -20.7), (-2.6, -16.1))
    elementi(0.0, [("porta", 0.0, 0.7, 2.6), ("fin", 0.0, 5.0, 6.5)], 0.0, W)

    # 7. Guglia dell'Immacolata (1769), a pianta ottagonale: gradini tondi, corpo basso con stemmi e mensoloni a voluta,
    #    festone, quattro statue, corpo alto a pannelli scolpiti, cornice con volute e pinnacoli, cuspide a piani, sfera, statua
    GA = math.atan2(10.9, 24.9)
    R2 = math.sqrt(2)

    def gf(giro=0.0):
        a = GA + giro
        kit.frame[:] = [NAR_G[0], NAR_G[1], math.cos(a), math.sin(a), math.sin(a), -math.cos(a)]

    def ott(mat, A, m, z0, z1):
        """ottagono a lati alterni: facce principali a distanza A larghe 2m, smussi sulle diagonali."""
        pts = []
        for k in range(4):
            gf(-k * math.pi / 2)
            pts += [kit.P(-m, 0.0, A)[:2], kit.P(m, 0.0, A)[:2]]
        pts.sort(key=lambda q: math.atan2(q[1] - NAR_G[1], q[0] - NAR_G[0]))
        slab(mat, pts, z0, z1)

    def tornito(mat, z, prof):
        gf(math.pi / 8)
        lathe(mat, 0.0, 0.0, z, prof, seg=8)

    A1, M1 = 1.62, 1.0
    D1 = (A1 + M1) / R2
    A2, M2 = 1.30, 0.72
    D2 = (A2 + M2) / R2
    gf()
    sol(True)
    cyl(PT, 0.0, 0.0, 0.0, 0.24, 2.65, seg=24)
    cyl(PT, 0.0, 0.0, 0.24, 0.30, 2.58, seg=24)
    cyl(PT, 0.0, 0.0, 0.30, 0.52, 2.40, seg=24)
    cyl(PT, 0.0, 0.0, 0.52, 0.58, 2.33, seg=24)
    ott(KC, A1, M1, 0.58, 4.2)
    sol(False)
    ott(KC, A1 + 0.1, M1 + 0.04, 0.58, 1.0)
    ott(KC, A1 + 0.05, M1 + 0.02, 1.0, 1.1)
    ott(KC, A1 + 0.10, M1 + 0.04, 4.2, 4.34)                                       # festone a toro
    ott(KC, A1 + 0.26, M1 + 0.10, 4.34, 4.6)
    ott(KC, A1 + 0.10, M1 + 0.04, 4.6, 4.74)
    ott(KC, A2, M2, 4.74, 7.9)
    ott(KC, A2 + 0.06, M2 + 0.03, 4.74, 5.0)
    ott(KC, A2 + 0.08, M2 + 0.03, 7.9, 8.04)                                       # cornice
    ott(KC, A2 + 0.26, M2 + 0.11, 8.04, 8.28)
    ott(KC, A2 + 0.40, M2 + 0.17, 8.28, 8.44)
    tornito(KC, 8.44, [(0.0, 1.22), (0.22, 1.08), (0.9, 0.97), (1.7, 0.90), (2.3, 0.87)])
    tornito(KC, 10.74, [(0.0, 0.93), (0.12, 1.04), (0.22, 1.12), (0.36, 1.12)])
    tornito(KC, 11.10, [(0.0, 0.82), (0.3, 0.67), (1.2, 0.59), (2.2, 0.53), (2.5, 0.51)])
    tornito(KC, 13.60, [(0.0, 0.56), (0.1, 0.68), (0.22, 0.76), (0.35, 0.76)])
    tornito(KC, 13.95, [(0.0, 0.53), (0.2, 0.43), (1.0, 0.37), (1.35, 0.37)])
    tornito(KC, 15.30, [(0.0, 0.37), (0.1, 0.50), (0.25, 0.57), (0.33, 0.43), (0.47, 0.30)])
    gf()
    ball("nar_sfera", 0.0, 16.27, 0.0, 0.55, seg=12)
    # statua dell'Immacolata: veste a pieghe, manto, mani giunte, velo, aureola di stelle
    ZI, KI, BI = 16.78, 1.25, "nar_bianco"
    lathe(BI, 0.0, 0.0, ZI, [(0.0, 0.33), (0.08, 0.35), (0.4, 0.29), (0.75, 0.24), (0.98, 0.25), (1.14, 0.29), (1.24, 0.22),
                             (1.31, 0.10), (1.36, 0.08)], KI, 14, 0.75, (8, 0.10, 1.0))
    lathe(BI, 0.0, 0.04, ZI, [(1.33, 0.08), (1.40, 0.125), (1.49, 0.135), (1.57, 0.10), (1.62, 0.04)], KI, 10, 0.95)
    lathe(BI, 0.0, -0.05, ZI, [(0.95, 0.30), (1.2, 0.27), (1.42, 0.17), (1.6, 0.14), (1.66, 0.06)], KI, 10, 0.8)   # velo e manto dietro
    for s in (-1, 1):
        tube(BI, (s * 0.27 * KI, ZI + 1.12 * KI, 0.0), (s * 0.20 * KI, ZI + 0.92 * KI, 0.20 * KI), 0.075 * KI, 0.06 * KI, seg=6)
        tube(BI, (s * 0.20 * KI, ZI + 0.92 * KI, 0.20 * KI), (0.0, ZI + 1.10 * KI, 0.27 * KI), 0.06 * KI, 0.04 * KI, seg=6)
    ball(BI, 0.0, ZI + 1.12 * KI, 0.29 * KI, 0.05 * KI, seg=5)
    zh = ZI + 1.52 * KI
    arch_band(FE, 0.0, zh, 0.34, 0.34, 0.016, -0.14, -0.125, 16, 0.0, 2 * math.pi)
    for i in range(12):
        a = 2 * math.pi * i / 12
        box(FE, 0.34 * math.cos(a) - 0.03, 0.34 * math.cos(a) + 0.03, zh + 0.34 * math.sin(a) - 0.03,
            zh + 0.34 * math.sin(a) + 0.03, -0.15, -0.115)
    tube(FE, (0.0, zh - 0.1, -0.08), (0.0, zh - 0.34, -0.13), 0.012, seg=4)

    for k in range(4):
        gf(k * math.pi / 2)
        # facce principali: stemma a scudo con cartiglio, pannelli scolpiti, conchiglia sulla cornice
        box(KC, -0.62, 0.62, 1.45, 3.75, A1, A1 + 0.07)
        prism(KC, [(-0.46, 3.3), (0.46, 3.3), (0.46, 2.3), (0.3, 1.85), (0.0, 1.62), (-0.3, 1.85), (-0.46, 2.3)], A1 + 0.07, A1 + 0.17)
        box(IN, -0.34, 0.34, 2.05, 3.15, A1 + 0.17, A1 + 0.19)
        tube(KC, (-0.4, 3.5, A1 + 0.14), (0.4, 3.5, A1 + 0.14), 0.08, seg=5)
        for s in (-1, 1):
            ball(KC, s * 0.44, 3.5, A1 + 0.14, 0.12, seg=5)
            ball(KC, s * 0.3, 1.7, A1 + 0.13, 0.09, seg=5)
        for i in range(-2, 3):                                                     # festone: borchie tra le foglie
            ball(KC, i * 0.42, 4.47, A1 + 0.25, 0.13, seg=5)
        box(KC, -0.6, 0.6, 5.12, 7.62, A2, A2 + 0.05)
        box(IN, -0.5, 0.5, 5.22, 7.52, A2 + 0.05, A2 + 0.09)
        half_disc(KC, 0.0, 8.44, 0.34, A2 + 0.02, A2 + 0.2, seg=6)
        ball(KC, 0.0, 8.5, A2 + 0.24, 0.14, seg=5)
        ball(KC, 0.0, 7.78, A2 + 0.1, 0.16, seg=5)
        # cuspide: strisce scolpite, cartigli e fiocchi
        box(IN, -0.26, 0.26, 8.95, 10.5, 0.80, 0.92)
        ball(KC, 0.0, 10.62, 0.95, 0.19, seg=6)
        ball(KC, 0.0, 8.75, 1.06, 0.17, seg=5)
        box(IN, -0.17, 0.17, 11.55, 13.4, 0.46, 0.60)
        ball(KC, 0.0, 13.5, 0.6, 0.13, seg=5)
        ball(KC, 0.0, 11.4, 0.72, 0.14, seg=5)
        box(IN, -0.12, 0.12, 14.2, 15.2, 0.3, 0.375)
        ball(KC, 0.0, 15.52, 0.5, 0.1, seg=5)

        # smussi: mensolone a voluta con mascherone, piedistallo, statua, pannello stretto
        gf(k * math.pi / 2 + math.pi / 4)
        box(KC, -0.27, 0.27, 1.1, 2.75, D1, D1 + 0.1)
        wedge(KC, -0.31, 0.31, [(D1, 2.55), (D1 + 0.14, 2.6), (D1 + 0.22, 3.1), (D1 + 0.52, 3.6), (D1 + 0.62, 4.2), (D1, 4.2)])
        ball(KC, 0.0, 3.55, D1 + 0.47, 0.2, seg=6)
        for s in (-1, 1):
            ball(KC, s * 0.3, 3.9, D1 + 0.45, 0.14, seg=5)
            ball(KC, s * 0.2, 1.3, D1 + 0.1, 0.11, seg=5)
        tube(KC, (0.0, 3.3, D1 + 0.3), (0.0, 2.8, D1 + 0.16), 0.1, 0.05, seg=5)
        box(KC, -0.42, 0.42, 4.2, 4.82, D1 - 0.1, D1 + 0.68)
        box(KC, -0.46, 0.46, 4.74, 4.84, D1 - 0.1, D1 + 0.72)
        kit.statue(0.0, 4.84, D1 + 0.3, 1.6)
        box(KC, -0.33, 0.33, 5.12, 7.62, D2, D2 + 0.05)
        box(IN, -0.25, 0.25, 5.22, 7.52, D2 + 0.05, D2 + 0.09)
        # volute della cornice, pinnacolo su vaso, contrafforti a ricciolo della cuspide (in un piano radiale)
        gf(k * math.pi / 2 + math.pi / 4 - math.pi / 2)
        kit.spiral(KC, D2 + 0.34, 7.72, 0.3, -0.13, 0.13, s=1, turns=1.2)
        kit.spiral(KC, 1.36, 8.84, 0.40, -0.13, 0.13, s=-1, turns=1.2)
        kit.spiral(KC, 0.90, 11.38, 0.27, -0.09, 0.09, s=-1, turns=1.1)
        kit.spiral(KC, 0.6, 14.2, 0.2, -0.07, 0.07, s=-1, turns=1.1)
        ball(KC, 0.5, 15.55, 0.0, 0.1, seg=5)
        gf(k * math.pi / 2 + math.pi / 4)
        lathe(KC, 0.0, D2 + 0.62, 8.44, [(0.0, 0.17), (0.1, 0.25), (0.3, 0.27), (0.44, 0.12), (0.58, 0.2), (0.74, 0.25),
                                         (0.9, 0.14), (1.0, 0.1), (1.95, 0.035)], seg=6)
        ball(KC, 0.0, 10.46, D2 + 0.62, 0.085, seg=5)

    # 8. Arredi: panchine, lampioni, tavolini e vasi davanti al bar
    mondo()
    for x, y, vx, vy in ((2.6, -6.6, 1, 0.4), (12.6, -7.0, 1, -0.4), (3.0, 1.6, 1, -0.4), (12.4, 2.0, 1, 0.4),
                         (-6.0, 9.0, 0.7, -0.7), (25.0, 3.4, 1, -0.17)):
        _arredo("painted_wooden_bench", 320, x, 0.08, -y, verso=(vx, vy))
    for x, y in ((-8.5, -3.0), (20.0, 5.5), (-3.0, 14.5), (17.5, -6.0)):
        _arredo("street_lamp_01", 340, x, 0.08, -y, 1.25)
    for x, y in ((-3.5, -10.5), (-0.8, -12.6)):
        _arredo("outdoor_table_chair_set_01", 600, x, 0.08, -y)
    for x, y in ((-6.0, -9.6), (0.6, -15.4), (-14.5, -6.0), (-10.6, -1.0)):
        _arredo("potted_plant_02", 300, x, 0.08, -y, 1.3)

    ob = kit.build("nardo_piazza")
    _collisioni_fine("nardo_piazza_collisioni")
    _posa_arredi()
    spec = {"nar_calce": ("rumore", 256, 0.02, 0.004), "nar_giallo": ("rumore", 256, 0.025, 0.005),
            "nar_rosso": ("rumore", 256, 0.03, 0.006), "nar_crema": ("rumore", 256, 0.025, 0.005),
            "nar_carparo": ("conci", 256, 9, 4, 0.07, 0.84, 0.12), "nar_pietra": ("conci", 256, 8, 3, 0.035, 0.92, 0.06),
            "nar_basolato": ("conci", 256, 7, 4, 0.07, 0.84, 0.08), "nar_zoccolo": ("conci", 256, 6, 3, 0.05, 0.86, 0.10)}
    immagini = _pietre_texture("nardo_", 1769, spec)
    immagini["nar_intaglio"] = _intaglio_texture("nar_intaglio", "nardo_intaglio.png")
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Nardò, Piazza Salandra: Guglia dell'Immacolata ------------------------------------
# NON registrata: "nardo_piazza" è la piazza intera (qui sopra). Questa è solo la guglia, più dettagliata:
# da innestare nella piazza al posto della sua guglia.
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


def nardo_guglia_immacolata():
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

    ob = kit.build("nardo_guglia_immacolata")
    _collisioni_fine("nardo_guglia_immacolata_collisioni")
    spec = {"ngu_carparo": ("conci", 256, 10, 4, 0.10, 0.74, 0.22), "ngu_chiaro": ("rumore", 256, 0.10, 0.07),
            "ngu_scuro": ("rumore", 256, 0.10, 0.08), "ngu_statua": ("rumore", 256, 0.07, 0.05),
            "ngu_bianco": ("rumore", 256, 0.03, 0.02), "ngu_piazza": ("conci", 256, 6, 5, 0.10, 0.80, 0.10)}
    for nome, img in _pietre_texture("nardo_", 1769, spec).items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---------------------------------------------------------------------------------------------------------------------
# Castello di Gallipoli col Rivellino: pianta da OpenStreetMap (relazione 6344776), alzati dalle foto (vedi
# Tools/sorgenti/gallipoli_castello/LEGGIMI.md). Origine: lat 40.05561, lon 17.97883; x = est, y = nord.
GAL_TNE, GAL_TNW, GAL_RT = (15.2, 18.0), (-25.95, 4.3), 8.6
GAL_CORTE = [(12.5, 8.7), (-11.6, 0.6), (-3.5, -21.9), (17.1, -14.6), (22.3, -14.9)]
GAL_TORRIONE = [(17.6, -28.7), (27.5, -39.1), (39.0, -40.8), (49.1, -35.7), (53.6, -26.2), (51.4, -16.1), (40.6, -5.2),
                (30.4, -7.3)]                          # la punta di nord è quella della Carta Tecnica: in OSM è mozzata
GAL_SALA = [(29.6, -8.5), (40.0, -6.35), (43.6, -14.7), (32.6, -17.6)]      # edificio sulla terrazza (foto aeree 2016-2023)
GAL_SALA_BASSA = [(32.6, -17.6), (43.6, -14.7), (45.3, -19.3), (34.6, -23.2)]   # la parte più bassa, davanti
GAL_RIV = [(38.5, 19.1), (42.4, 10.2), (53.7, -1.8), (78.1, 6.4), (83.3, 6.9), (86.4, 7.4), (89.0, 8.1), (90.9, 9.4),
           (92.8, 10.5), (93.8, 12.0), (94.9, 14.6), (96.0, 18.3), (95.9, 21.9), (95.3, 24.4), (94.3, 27.1), (93.5, 28.7),
           (90.8, 30.9), (87.5, 32.0), (83.3, 32.5), (80.2, 31.6), (76.3, 29.4), (73.7, 26.3), (68.1, 25.0)]
GAL_RIV_RECINTO = [(60.9, 4.2), (77.0, 9.6), (82.6, 10.6), (86.0, 11.9), (89.4, 13.6), (90.0, 16.0), (87.3, 27.2), (84.3, 27.4),
                   (79.5, 26.3), (75.2, 24.3), (68.7, 22.1), (55.7, 19.5)]      # il vuoto in mezzo (way 1373005547 e foto aeree)
GAL_MERC_N = [(-44.01, -31.09), (-56.3, 9.4), (-53.5, 14.8), (-39.6, 19.9), (-37.9, 19.4), (-36.8, 17.8), (-32.8, 8.0), (-37.2, 3.0),
              (-33.5, -6.0), (-28.5, -10.9), (-23.8, -25.0), (-20.6, -24.0)]    # a nord-est tocca la torre tonda, come nelle foto
GAL_MERC_S = [(-42.79, -35.11), (-19.2, -28.1), (-21.2, -28.9), (-19.2, -35.3), (-15.6, -34.5), (-13.2, -44.3),
              (-16.5, -47.5), (-35.3, -52.5), (-38.2, -50.2)]
# Due livelli (z = 0 è a 1,5 m s.l.m.): la banchina del Seno del Canneto in basso; via, passaggio, cortile e piazza in alto. Fuori
# dal cortile il suolo di sopra lo fa il gioco (Tools/sorgenti/terrapieni.json): qui ci sono le quote a cui sta.
GAL_BANCHINA, GAL_PASSO, GAL_CORTILE = -0.85, 6.1, 5.85
GAL_MOLO = [(-35.0, -50.0), (-35.4, -53.3), (-33.4, -61.3), (-32.8, -63.5), (-30.0, -73.9), (-23.2, -100.1), (-18.0, -102.6), (-26.4, -64.7),
            (28.5, -46.25), (27.5, -39.1), (17.6, -28.0), (-6.6, -36.5), (-12.0, -34.0), (-18.0, -37.0), (-18.5, -46.0)]

kit.COLORS.update({
    "gal_carparo": (0.76, 0.66, 0.48), "gal_scarpa": (0.69, 0.61, 0.46), "gal_cordone": (0.72, 0.63, 0.47),
    "gal_intonaco": (0.88, 0.79, 0.60), "gal_mercato": (0.92, 0.86, 0.69), "gal_bianco": (0.95, 0.94, 0.90),
    "gal_buio": (0.10, 0.09, 0.08), "gal_vetro": (0.16, 0.20, 0.24), "gal_legno": (0.33, 0.22, 0.13),
    "gal_erba": (0.48, 0.44, 0.27), "gal_ferro": (0.10, 0.10, 0.11), "gal_basolato": (0.72, 0.68, 0.60),
    "gal_persiana": (0.16, 0.38, 0.42), "gal_cappero": (0.21, 0.31, 0.14), "gal_rete": (0.15, 0.30, 0.55),
    "gal_giunto": (0.78, 0.71, 0.54), "gal_scoglio": (0.45, 0.43, 0.40), "gal_riccio": (0.13, 0.11, 0.15), "gal_azzurro": (0.20, 0.45, 0.70), "gal_verde": (0.0, 0.45, 0.25), "gal_rosso": (0.78, 0.10, 0.13),
})
kit.TILE.update({"gal_carparo": 3.2, "gal_scarpa": 3.2, "gal_cordone": 2.0, "gal_intonaco": 5.0, "gal_mercato": 5.0,
                 "gal_erba": 6.0, "gal_basolato": 4.0})


def gallipoli_castello():
    sol = _collisioni_inizio()
    C, S, K, IN, M, W = "gal_carparo", "gal_scarpa", "gal_cordone", "gal_intonaco", "gal_mercato", "gal_bianco"
    BU, V, LE, ER, FE, PS = "gal_buio", "gal_vetro", "gal_legno", "gal_erba", "gal_ferro", "gal_persiana"
    RT = GAL_RT
    RS = RT - 1.0                                     # raggio delle torri sopra la scarpa
    Z_COR, Z_ARC, Z_TER, Z_PAR = 7.6, 12.4, 13.2, 14.4   # cordone, archetti, terrazzo, cima del parapetto delle mura

    def mondo():
        kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

    def xloc(p):
        return (p[0] - kit.frame[0]) * kit.frame[2] + (p[1] - kit.frame[1]) * kit.frame[3]

    def archetto(x0, x1, z0, z1, fd=0.0, sporto=0.42):
        """una campata della fascia di archetti pensili: piedritti, archetto e beccatello."""
        xm, r = (x0 + x1) / 2, (x1 - x0) * 0.31
        zs = z0 + 0.3
        out = [(x0, z0), (xm - r, z0), (xm - r, zs)]
        out += [(xm + r * math.cos(math.pi * (1 - j / 4)), zs + r * math.sin(math.pi * (1 - j / 4))) for j in (1, 2, 3)]
        out += [(xm + r, zs), (xm + r, z0), (x1, z0), (x1, z1), (x0, z1)]
        prism(K, out, fd - 0.03, fd + sporto)
        wedge(K, x0 - 0.1, x0 + 0.1, [(fd, z0 - 0.45), (fd + 0.3, z0), (fd, z0)])

    def archetti_lato(h, z0, z1, salta=lambda p: False):
        n = max(1, int(round(2 * h / 0.9)))
        for k in range(n):
            x0, x1 = -h + 2 * h * k / n, -h + 2 * h * (k + 1) / n
            if not salta(kit.P((x0 + x1) / 2, 0, 0)[:2]):
                archetto(x0, x1, z0, z1)

    def buco(x, z0, z1, hw, fd=0.0, cornice=True, mat=BU):
        box(mat, x - hw, x + hw, z0, z1, fd - 0.05, fd + 0.03)
        if cornice:
            box(K, x - hw - 0.15, x + hw + 0.15, z0 - 0.15, z0, fd, fd + 0.1)
            box(K, x - hw - 0.15, x + hw + 0.15, z1, z1 + 0.15, fd, fd + 0.1)

    def finestra(x, z0, z1, hw, fd, cornice=K, persiana=False):
        _finestra(x, z0, z1, hw, fd, cornice, BU)
        if persiana:
            box(PS, x - hw, x + hw, z0, z1, fd + 0.04, fd + 0.07)
            box(BU, x - 0.012, x + 0.012, z0, z1, fd + 0.07, fd + 0.076)
        else:
            box(V, x - hw, x + hw, z0, z1, fd + 0.04, fd + 0.05)
            box(W, x - 0.03, x + 0.03, z0, z1, fd + 0.05, fd + 0.07)
            box(W, x - hw, x + hw, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02, fd + 0.05, fd + 0.07)

    # corpo del castello: gli spigoli di nord-est e nord-ovest stanno dentro le torri tonde
    NWc = _incrocio((-17.2, 7.0), (7.1, 15.4), (-12.7, -31.7), (-22.5, -3.5))
    NEc = _incrocio((-17.2, 7.0), (7.1, 15.4), (30.4, -7.3), (20.6, 12.3))
    B0 = [NWc, NEc, (30.4, -7.3), (17.6, -28.7), (-6.6, -37.5), (-9.0, -36.9), (-11.1, -35.0), (-12.7, -31.7)]
    B1 = poly_offset(B0, -1.2)                         # filo del muro sopra la scarpa
    P0 = kit.P

    def alza(dz):
        """da qui in poi le quote dei pezzi disegnati su un lato partono da dz (0 = come prima)."""
        kit.P = (lambda x, z, d: P0(x, z + dz, d)) if dz else P0

    in_torre = lambda p: math.dist(p, GAL_TNE) < RS + 0.2 or math.dist(p, GAL_TNW) < RS + 0.2

    # 1. Lastricati: la banchina a sud, in basso, e il cortile, alla quota della via
    sol(True)
    _tappo("gal_basolato", GAL_MOLO, [], GAL_BANCHINA - 0.11, GAL_BANCHINA)
    _tappo("gal_basolato", poly_offset(GAL_CORTE, 0.4), [], GAL_CORTILE - 0.3, GAL_CORTILE)

    # 2. Mura: scarpa, cordone, muro dritto, parapetto; terrazzo e pareti del cortile
    _anello(S, B0, 0.0, -1.2, 0.0, Z_COR, dentro=-3.2)
    _anello(K, B0, -1.0, -1.0, Z_COR, Z_COR + 0.3, dentro=-3.2)
    _anello(C, B0, -1.2, -1.2, Z_COR + 0.3, Z_TER, dentro=-3.2)
    _anello(C, B0, -1.2, -1.2, Z_TER, Z_PAR, dentro=-1.9, salta=(0, 1, 2))   # verso il torrione la terrazza continua
    _anello(C, B0, -0.78, -0.78, Z_TER, Z_PAR, dentro=-1.9, salta=(2, 3, 4, 5, 6, 7))   # sopra gli archetti sporge
    _tappo("gal_basolato", poly_offset(B0, -1.8), [poly_offset(GAL_CORTE, 0.5)], Z_TER - 0.3, Z_TER + 0.03)
    for i in range(len(GAL_CORTE)):
        h = _lato(GAL_CORTE, i, interno=True)
        box(IN, -h - 0.5, h + 0.5, GAL_CORTILE - 0.3, Z_TER + 0.9, -0.6, 0.0)
        box(K, -h - 0.5, h + 0.5, Z_TER + 0.9, Z_TER + 1.0, -0.66, 0.06)
        sol(False)
        box(K, -h, h, 9.55, 9.75, 0.0, 0.08)
        n = max(1, int(2 * h / 5.0))
        for k in range(n):
            x = -h + 2 * h * (k + 0.5) / n
            alza(GAL_CORTILE)
            if (i + k) % 3 == 0:
                _portone(x, 0.9, 3.0, 0.0, True, K, LE)
            else:
                box(K, x - 0.8, x + 0.8, 0.0, 2.5, 0.0, 0.06)
                box(PS, x - 0.65, x + 0.65, 0.0, 2.35, 0.06, 0.1)
            alza(0)
            finestra(x, 10.6, 12.2, 0.55, 0.0, persiana=(i + k) % 2 == 0)
        sol(True)
    sol(False)
    mondo()
    box(K, 3.2, 5.2, GAL_CORTILE, GAL_CORTILE + 0.9, 6.2, 8.2)             # vera del pozzo
    box(BU, 3.5, 4.9, GAL_CORTILE + 0.85, GAL_CORTILE + 0.92, 6.5, 7.9)

    # archetti pensili sulle cortine di nord e di est, finestre e feritoie
    for i in (0, 1):
        h = _lato(B1, i)
        archetti_lato(h, Z_ARC, Z_TER, in_torre)
        for x in (-h * 0.35, h * 0.3):
            if not in_torre(kit.P(x, 0, 0)[:2]):
                buco(x, 9.0, 10.3, 0.4)
                box(FE, x - 0.02, x + 0.02, 9.0, 10.3, 0.03, 0.06)
    h = _lato(B1, 3)                                   # cortina sud, verso il Seno del Canneto: finestre in fila
    for k in range(7):
        x = -h + 2.5 + (2 * h - 5.0) * k / 6
        finestra(x, 10.6, 12.2, 0.5, 0.0)
        if k in (1, 4):
            buco(x + 1.6, 8.6, 9.6, 0.4)
    sol(True)                                          # piano alto arretrato, sopra l'ala sud
    box(IN, -h + 1.0, h - 5.0, Z_TER, 17.3, -11.0, -2.4)
    box(K, -h + 0.9, h - 4.9, 17.3, 17.5, -11.1, -2.3)
    box(C, -h + 1.0, -h + 7.5, Z_TER, 18.6, -9.0, -1.9)
    sol(False)
    for k in range(6):
        x = -h + 9.5 + (2 * h - 17.0) * k / 5
        finestra(x, 14.6, 16.2, 0.5, -2.4, persiana=k % 2 == 1)
    for x in (-h + 2.8, -h + 5.6):
        finestra(x, 15.2, 16.9, 0.5, -1.9)
    # fronte ovest, sul passaggio: muro dritto più alto della terrazza, arcate cieche, finestroni murati con la cimasa, risalto col
    # portale e la scritta. Il suolo del passaggio è a GAL_PASSO
    h = _lato(B0, 7)
    xp, G = xloc((-15.2, -24.4)), GAL_PASSO
    xt = xloc(GAL_TNW)
    x0, x1 = (-h - 0.1, xt - RS + 0.4) if xt > 0 else (xt + RS - 0.4, h + 0.1)
    sol(True)
    box(C, x0, x1, 0.0, 15.9, -1.7, 0.02)
    box(C, xp - 2.75, xp + 2.75, 0.0, 16.6, -1.6, 0.3)
    n = 7
    for k in range(n):                                 # la cima è consumata: conci che mancano
        a0, a1 = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        box(C, a0, a1, 15.9, 16.2 + (0.0, 0.35, 0.15, 0.4, 0.05, 0.3, 0.2)[k], -1.7, 0.02)
    sol(False)
    box(K, xp - 2.85, xp + 2.85, 16.6, 16.75, -1.6, 0.4)
    lati = [(x0 + 0.3, xp - 2.75), (xp + 2.75, x1 - 0.3)]
    for a0, a1 in lati:
        n = max(1, int(round((a1 - a0) / 4.6)))
        for k in range(n):
            x, w = a0 + (a1 - a0) * (k + 0.5) / n, min(2.0, (a1 - a0) / n / 2 - 0.25)
            if a1 - a0 < 2.5:
                continue
            box(IN, x - w, x + w, G - 0.2, G + 3.2, 0.02, 0.05)
            half_disc(IN, x, G + 3.2, w, 0.02, 0.05, seg=10)
            arch_band(K, x, G + 3.2, w + 0.22, w + 0.22, 0.24, 0.02, 0.12, n=10)
            box(K, x - 0.75, x + 0.75, G + 5.9, G + 8.3, 0.02, 0.09)
            box(IN if k % 2 else C, x - 0.6, x + 0.6, G + 6.0, G + 8.2, 0.09, 0.12)
            wedge(K, x - 0.95, x + 0.95, [(0.02, G + 8.3), (0.32, G + 8.45), (0.32, G + 8.55), (0.02, G + 8.55)])
        box(K, a0, a1, G + 5.45, G + 5.6, 0.02, 0.08)
    alza(G)
    # la mostra: piedritti e arco a spezzata, come nelle foto; dentro il portone tondo con i conci
    box(IN, xp - 1.55, xp + 1.55, -0.2, 5.2, 0.3, 0.33)
    for s in (-1, 1):
        box(K, xp + s * 1.75 - 0.2, xp + s * 1.75 + 0.2, -0.3, 4.75, 0.3, 0.62)
        box(K, xp + s * 1.75 - 0.27, xp + s * 1.75 + 0.27, -0.3, 0.45, 0.3, 0.7)
    sp = [(-1.95, 4.75), (-1.0, 5.75), (1.0, 5.75), (1.95, 4.75), (1.55, 4.75), (0.82, 5.38), (-0.82, 5.38), (-1.55, 4.75)]
    for q in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
        prism(K, [(xp + sp[j][0], sp[j][1]) for j in q], 0.3, 0.62)
    prism(IN, [(xp + a, b) for a, b in ((-1.55, 4.7), (-0.85, 5.4), (0.85, 5.4), (1.55, 4.7))], 0.3, 0.33)
    _portone(xp, 1.15, 3.75, 0.36, True, C, LE)
    box(BU, xp - 0.012, xp + 0.012, 0.02, 2.55, 0.41, 0.42)
    kit.inscription("CASTELLO", xp - 1.2, xp + 1.2, 4.5, 0.34, 0.37, "gal_buio", res=3)
    box(K, xp - 0.85, xp + 0.85, 6.4, 8.6, 0.3, 0.37)    # finestrone murato sopra il portale
    box(C, xp - 0.7, xp + 0.7, 6.5, 8.5, 0.37, 0.4)
    wedge(K, xp - 1.05, xp + 1.05, [(0.3, 8.6), (0.65, 8.78), (0.65, 8.9), (0.3, 8.9)])
    for xg in (xp - 2.5, xp + 2.5):                    # ringhiere ai lati del portale
        for dd in (0.6, 1.5, 2.4):
            tube(FE, (xg, -0.1, dd), (xg, 1.0, dd), 0.025, seg=4)
        tube(FE, (xg, 1.0, 0.4), (xg, 1.0, 2.5), 0.025, seg=4)
        tube(FE, (xg, 0.5, 0.4), (xg, 0.5, 2.5), 0.02, seg=4)
    alza(0)

    # 3. Torri tonde di nord-est e nord-ovest
    for (cx, cy), bandiera in ((GAL_TNE, True), (GAL_TNW, False)):
        T_COR, T_ARC, T_PAR = (8.2, 13.6, 15.8) if bandiera else (8.4, 12.6, 16.7)     # a nord-ovest il tamburo sopra gli archetti è più alto
        mondo()
        sol(True)
        lathe(S, cx, -cy, 0.0, [(0.0, RT), (T_COR, RS)], seg=32)
        lathe(C, cx, -cy, 0.0, [(T_COR, RS), (T_ARC + 0.8, RS)], seg=32)
        lathe(C, cx, -cy, 0.0, [(T_ARC + 0.8, RS), (T_ARC + 0.8, RS + 0.42), (T_PAR, RS + 0.42), (T_PAR, RS - 0.35),
                                (T_PAR - 1.1, RS - 0.35), (T_PAR - 1.1, 0.0)], seg=32)
        sol(False)
        lathe(K, cx, -cy, 0.0, [(T_COR - 0.05, RS), (T_COR, RS + 0.2), (T_COR + 0.2, RS + 0.26), (T_COR + 0.4, RS + 0.2),
                                (T_COR + 0.45, RS)], seg=32)
        lathe(K, cx, -cy, 0.0, [(T_PAR, RS + 0.46), (T_PAR + 0.12, RS + 0.46), (T_PAR + 0.12, RS - 0.38)], seg=32)
        n = 56
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            A = (cx + RS * math.cos(a0), cy + RS * math.sin(a0))
            Bp = (cx + RS * math.cos(a1), cy + RS * math.sin(a1))
            hh = kit.set_frame(A, Bp)
            if _dentro(B1, kit.P(0, 0, 0)[:2]):
                continue
            archetto(-hh, hh, T_ARC, T_ARC + 0.8, 0.0)
            if k % 9 == 4:                             # troniere e feritoie
                buco(0.0, 5.0, 5.9, 0.55, 0.36, cornice=False)
                buco(0.0, 10.2, 11.2, 0.3, 0.0, cornice=False)
        if bandiera:
            mondo()
            tube(FE, (cx, T_PAR - 1.1, -cy), (cx, T_PAR + 7.0, -cy), 0.07, seg=6)
            for j, m in enumerate(("gal_verde", "gal_bianco", "gal_rosso")):
                box(m, cx + 0.07 + 0.85 * j, cx + 0.07 + 0.85 * (j + 1), T_PAR + 5.2, T_PAR + 6.9, -cy - 0.015, -cy + 0.015)

    # 4. Torrione poligonale di sud-est: terrazza di pietra alla quota di quella del castello (14,7 m s.l.m. nella Carta
    #    Tecnica), parapetto da cannoni largo 4 m che scende verso fuori, edificio alto a nord con la parte bassa davanti
    TP = GAL_TORRIONE
    T_C1, T_C2, T_ORLO, T_CRESTA = 6.9, 10.6, 12.2, 14.4    # i due cordoni, orlo esterno e cresta interna del parapetto

    def rientro(poly, dist):
        """come poly_offset, ma con una distanza per lato."""
        n, q = len(poly), []
        for i, (a, b) in enumerate(zip(poly, poly[1:] + poly[:1])):
            l = math.dist(a, b)
            nx, ny = (b[1] - a[1]) / l * dist[i], -(b[0] - a[0]) / l * dist[i]
            q.append(((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)))
        return [_incrocio(*q[i - 1], *q[i]) for i in range(n)]

    sol(True)
    _anello(S, TP, 0.0, -1.0, 0.0, T_C1, dentro=-3.0)
    _anello(C, TP, -1.0, -1.0, T_C1, T_ORLO, dentro=-3.0)
    _anello(S, TP, -1.0, -4.7, T_ORLO, T_CRESTA, dentro=-5.2, salta=(6, 7))
    _anello(C, TP, -1.0, -1.0, T_ORLO, Z_TER, dentro=-3.0, salta=(0, 1, 2, 3, 4, 5, 7))
    _tappo("gal_basolato", rientro(TP, [-5.0] * 6 + [-1.1, 1.6]), [], Z_TER - 0.3, Z_TER + 0.02)
    for poly, cima in ((GAL_SALA, 17.6), (GAL_SALA_BASSA, 16.2)):
        _tappo(IN, poly, [], Z_TER, cima)
        _anello(K, poly, 0.1, 0.1, cima, cima + 0.35, dentro=-0.3)
        _tappo("gal_basolato", poly_offset(poly, -0.2), [], cima - 0.1, cima + 0.12)
    kit.set_frame((20.6, -23.5), (33.4, -19.7))        # muretto fra la terrazza del castello e quella del torrione
    hm = math.dist((20.6, -23.5), (33.4, -19.7)) / 2
    box(C, -hm, hm, Z_TER, Z_TER + 0.9, -0.2, 0.2)
    sol(False)
    box(K, -hm, hm, Z_TER + 0.9, Z_TER + 1.0, -0.26, 0.26)
    _anello(K, TP, -0.82, -0.82, T_C1, T_C1 + 0.3, dentro=-2.0)
    _anello(K, TP, -0.86, -0.86, T_C2, T_C2 + 0.25, dentro=-2.0)
    _anello(K, TP, -0.9, -0.9, T_ORLO, T_ORLO + 0.12, dentro=-1.4, salta=(6, 7))
    T1 = poly_offset(TP, -1.0)
    for i in range(6):
        h = _lato(T1, i)
        if i in (1, 3):                                # arconi ciechi al piede (sulle foto ce ne sono due verso il porto)
            _lato(poly_offset(TP, -0.25), i)
            arch_band(K, 0.0, 1.2, 1.7, 1.7, 0.3, -0.3, 0.12, n=8)
            _lato(T1, i)
        buco(0.0, 8.7, 9.6, 0.4)
        if i % 2 == 0:
            buco(h * 0.5, 7.8, 8.5, 0.35, cornice=False)
    h = _lato(GAL_SALA, 0)                             # finestre: verso il fossato, verso il porto, sulla terrazza
    for x in (-h * 0.5, 0.0, h * 0.5):
        finestra(x, 14.7, 16.3, 0.5, 0.0)
    h = _lato(GAL_SALA, 1)
    for x in (-h * 0.35, h * 0.4):
        finestra(x, 15.0, 16.5, 0.45, 0.0)
    h = _lato(GAL_SALA_BASSA, 2)
    box(LE, -0.65, 0.65, Z_TER, Z_TER + 2.25, 0.0, 0.05)
    box(K, -0.85, 0.85, Z_TER + 2.25, Z_TER + 2.45, 0.0, 0.1)
    for x in (-h * 0.6, h * 0.6):
        finestra(x, Z_TER + 0.9, Z_TER + 2.2, 0.45, 0.0)

    # 5. Rivellino: fuori la scarpa, gli archetti e il parapetto; dentro è vuoto. A ovest una terrazza di pietra con la casetta e
    #    sotto l'androne, in mezzo il recinto basso (fu un cinema all'aperto: in fondo c'è il muro dello schermo), a est la testa
    #    tonda con la casamatta diroccata. Quote della Carta Tecnica: recinto 3,0 m s.l.m., terrazze 8,3 e 8,5.
    RV, RC = GAL_RIV, GAL_RIV_RECINTO
    R1 = poly_offset(RV, -0.8)
    R_COR, R_ARC, R_ORLO, R_CIMA = 3.8, 5.8, 6.6, 7.6        # cordone, archetti, piede e cima del parapetto
    R_FONDO, R_TER, R_TESTA = 1.5, 6.8, 7.0                  # recinto, terrazza di ovest, terrazza della testa tonda
    YA, YB = 11.7, 14.3                                      # androne, dritto verso est, sul lato dove arriva la passerella

    def taglia(poly, p, q):
        """la parte di poligono a sinistra della retta p -> q."""
        lato = lambda a: (q[0] - p[0]) * (a[1] - p[1]) - (q[1] - p[1]) * (a[0] - p[0])
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if lato(a) >= 0:
                out.append(a)
            if (lato(a) >= 0) != (lato(b) >= 0):
                out.append(_incrocio(a, b, p, q))
        return out

    def x_fronte(off, y):
        a, b = poly_offset(RV, off)[:2] if off else RV[:2]
        return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])

    def x_recinto(y):
        return RC[0][0] + (RC[-1][0] - RC[0][0]) * (y - RC[0][1]) / (RC[-1][1] - RC[0][1])

    pf = lambda off, y: (x_fronte(off, y), y)
    corpo = poly_offset(RV, -1.2)
    ovest = taglia(corpo, RC[0], RC[-1])
    est = taglia(corpo, RC[-1], RC[0])
    sul_filo = lambda p: abs(p[0] - x_recinto(p[1])) < 0.01
    k = next(i for i in range(len(est)) if sul_filo(est[i]) and not sul_filo(est[i - 1]))      # il punto di nord sul filo
    est = est[k + 1:] + est[:k + 1]                          # dal punto di sud, attorno alla testa, fino a quello di nord
    sud, nord = est[0], est[-1]

    sol(True)
    _anello(S, RV, 0.0, -0.8, 0.0, R_COR, dentro=-1.7, salta=(0,))
    for a, b in ((0, YB), (YA, 1)):                          # il lato dell'ingresso, col vano dell'androne
        q = [pf(o, a) if a == YA else (RV if not o else poly_offset(RV, o))[a] for o in (0, -0.8, -1.7)]
        r = [pf(o, b) if b == YB else (RV if not o else poly_offset(RV, o))[b] for o in (0, -0.8, -1.7)]
        _cassa(S, q[0], r[0], q[1], r[1], q[2], r[2], q[2], r[2], 0.0, R_COR)
    _anello(C, RV, -0.8, -0.8, R_COR, R_ORLO, dentro=-1.7)
    _anello(C, RV, -0.38, -0.38, R_ORLO, R_CIMA, dentro=-1.4)
    for pezzo in (taglia(ovest, (0, YB), (1, YB)), taglia(ovest, (0, YA), (-1, YA))):
        _tappo(C, pezzo, [], 0.0, R_TER - 0.3)
    _tappo("gal_basolato", ovest, [], R_TER - 0.3, R_TER)
    # androne: volta a botte e pavimento che salgono piano verso il recinto
    ym, ra = (YA + YB) / 2, (YB - YA) / 2
    volta = [(ym - ra * math.cos(math.pi * j / 10), 1.9 + 1.15 * math.sin(math.pi * j / 10)) for j in range(11)]
    for x0, x1, cima, su in ((0.0, 2.0, R_COR, 0.0), (1.0, None, R_TER - 0.3, 1.0)):
        sez = volta + [(YB, cima), (YA, cima)]
        kit._extrude(C, [(x_fronte(-0.8 * z / R_COR if x0 == 0 else 0, y) + x0, y, z) for y, z in sez],
                     [(x_recinto(y) if x1 is None else x_fronte(0, y) + x1, y, z + (su if z < cima else 0)) for y, z in sez])
    piano = [(YA, -0.3), (YB, -0.3), (YB, 0.1), (YA, 0.1)]
    kit._extrude("gal_basolato", [(x_fronte(0, y) - 0.1, y, z) for y, z in piano],
                 [(x_recinto(y), y, R_FONDO if z > 0 else z) for y, z in piano])
    # mura attorno al recinto, testa tonda, fondo del recinto
    _tappo(C, est + RC[::-1], [], 0.0, R_TESTA)
    _tappo(C, [sud, corpo[3], RC[1], RC[0]], [], R_TESTA, R_CIMA)
    _tappo(C, [RC[-1], RC[-2], corpo[-1], nord], [], R_TESTA, R_CIMA)
    _tappo(C, [corpo[2], sud, RC[0], (54.2, 1.9)], [], R_TER, R_CIMA)
    _tappo(ER, poly_offset(RC, 0.15), [], 0.8, R_FONDO)
    _anello(C, RV, -3.2, -3.2, R_TER, R_CIMA, dentro=-3.6, salta=range(2, len(RV)), buchi={0: [(0.42, 0.56)], 1: [(0.24, 0.32), (0.6, 0.68)]})
    # muretto fra terrazza e recinto, con il varco della scala; la scala sale lungo il muro di nord
    h = kit.set_frame(RC[0], RC[-1])
    box(C, -h, h - 1.7, R_TER, R_TER + 0.9, -0.5, 0.0)
    h = kit.set_frame(RC[-1], RC[-2])
    box(C, -h, -h + 1.2, R_FONDO, R_TER, 0.0, 1.5)
    for j in range(20):
        x = -h + 1.2 + 0.42 * j
        box(C if j % 2 else K, x, x + 0.42, R_FONDO, R_TER - (R_TER - R_FONDO) / 20 * (j + 1) + 0.001, 0.0, 1.5)
    # casetta sulla terrazza (dà sul recinto, davanti allo schermo), casamatta diroccata sulla testa
    ux, uy = 0.949, 0.316
    casetta = [(54.4 + a * ux - b * uy, 12.7 + a * uy + b * ux) for a, b in ((-2.5, -1.65), (2.5, -1.65), (2.5, 1.65), (-2.5, 1.65))]
    casamatta = [(89.4, 22.9), (92.8, 24.2), (91.6, 28.4), (88.0, 27.6)]
    _tappo(IN, casetta, [], R_TER, 9.0)
    _tappo("gal_basolato", poly_offset(casetta, 0.15), [], 9.0, 9.15)
    _tappo(C, casamatta, [], R_TESTA, 9.8)
    h = _lato(casamatta, 0)
    box(C, -h, -h + 1.3, 9.8, 10.6, -3.6, 0.0)               # sommità consumata
    box(C, h - 0.9, h, 9.8, 10.2, -2.6, 0.0)
    # il muro dello schermo, con il palco basso davanti
    hs = kit.set_frame(RC[-6], RC[5])
    box(IN, -hs, hs, R_FONDO, 11.0, -0.7, 0.06)
    box("gal_basolato", -hs + 0.7, hs - 0.7, R_FONDO, R_FONDO + 0.28, 0.0, 3.2)
    sol(False)
    box(BU, -4.75, 4.75, 4.05, 9.35, 0.06, 0.08)
    box(W, -4.6, 4.6, 4.2, 9.2, 0.08, 0.1)
    box(K, -hs - 0.05, hs + 0.05, 11.0, 11.1, -0.75, 0.11)
    _anello(K, RV, -0.62, -0.62, R_COR, R_COR + 0.3, dentro=-1.7)
    _anello(K, RV, -0.34, -0.34, R_CIMA, R_CIMA + 0.1, dentro=-1.44)
    for i in range(len(R1)):
        h = _lato(R1, i)
        archetti_lato(h, R_ARC, R_ORLO)
        if h > 6:
            for x in (-h * 0.5, h * 0.5):
                buco(x, 4.6, 5.3, 0.45, cornice=False)
    h = _lato(RV, 0)                                         # portale: stipiti, arco e catene del ponte
    xm, w = _x_lato(pf(0, ym)), ra * math.dist(RV[0], RV[1]) / (RV[0][1] - RV[1][1])
    for s in (-1, 1):
        wedge(K, xm + s * (w + 0.17) - 0.17, xm + s * (w + 0.17) + 0.17, [(-0.9, 0.0), (0.12, 0.0), (-0.25, 1.9), (-0.9, 1.9)])
    arch_band(K, xm, 1.9, w + 0.34, 1.15 + 0.34, 0.34, -0.9, -0.25, n=10)
    h = _lato(casamatta, 0)
    for x in (-h * 0.55, 0.1, h * 0.6):
        buco(x, 8.1, 9.3, 0.4, cornice=False)
    h = _lato(casamatta, 1)
    for x in (-h * 0.45, h * 0.45):
        buco(x, 8.1, 9.3, 0.4, cornice=False)
    h = _lato(casetta, 1)                                    # finestrelle verso lo schermo, porta a sud
    for x in (-0.7, 0.7):
        buco(x, 8.0, 8.4, 0.25)
    h = _lato(casetta, 0)
    box(LE, -1.6, -0.7, R_TER, R_TER + 1.95, 0.0, 0.05)
    finestra(1.0, 7.8, 8.6, 0.4, 0.0)
    for i in (0, 10):                                        # buche delle travi e scolature nei muri del recinto
        h = _lato(RC, i, interno=True)
        for j in range(int(2 * h / 2.7)):
            x = -h + 2.7 * (j + 0.5)
            box(BU, x - 0.12, x + 0.12, 4.9, 5.15, -0.02, 0.02)
    # fondo: riquadro di cemento, chiazze chiare di vecchio pavimento, erba secca sulla testa tonda
    for j, (m, q) in enumerate((
            ("gal_basolato", [(61.4, 5.4), (68.5, 7.8), (66.3, 14.4), (59.2, 12.0)]),
            (K, [(64.0, 15.2), (66.5, 14.7), (68.6, 15.9), (68.3, 18.2), (65.8, 19.0), (63.4, 17.6)]),
            ("gal_basolato", [(70.3, 11.6), (72.9, 11.0), (75.2, 12.8), (74.8, 16.5), (73.4, 19.6), (71.1, 18.4), (71.6, 15.0)]),
            (K, [(68.9, 17.6), (70.7, 18.6), (73.0, 20.2), (72.6, 21.9), (69.6, 21.2)]),
            ("gal_basolato", [(76.7, 13.8), (79.2, 14.4), (80.0, 18.4), (78.6, 22.2), (76.3, 20.4)]))):
        slab(m, q, R_FONDO - 0.05, R_FONDO + 0.03 + 0.004 * j)
    slab(ER, [(90.7, 22.6), (93.6, 23.2), (94.3, 19.5), (93.0, 14.8), (90.6, 11.4), (86.3, 9.0), (82.6, 8.4), (82.8, 9.9), (86.3, 11.2),
              (89.9, 13.2), (90.9, 16.4)], R_TESTA - 0.1, R_TESTA + 0.05)
    slab(ER, [(76.9, 27.7), (79.3, 27.0), (84.0, 28.2), (87.2, 28.2), (87.4, 30.0), (83.5, 30.7), (80.4, 29.7)], R_TESTA - 0.1, R_TESTA + 0.05)

    # 6. Ponte levatoio di legno tra la banchina del castello e l'ingresso del rivellino
    kit.set_frame((26.5, 2.5), (41.3, 13.1))
    hp = math.dist((26.5, 2.5), (41.3, 13.1)) / 2
    sol(True)
    box(LE, -hp, hp, 0.13, 0.28, -1.2, 1.2)
    sol(False)
    x0, x1 = -hp + 2.2, hp - 1.6
    for k in range(7):
        x = x0 + (x1 - x0) * k / 6
        for dd in (-1.15, 1.15):
            box(LE, x - 0.07, x + 0.07, -1.0, 1.25, dd - 0.07, dd + 0.07)
    for dd in (-1.15, 1.15):
        box(LE, x0, x1, 1.17, 1.27, dd - 0.05, dd + 0.05)
        box(LE, x0, x1, 0.72, 0.79, dd - 0.04, dd + 0.04)
        tube(FE, (hp - 0.1, 3.0, dd), (hp - 3.6, 0.3, dd), 0.03, seg=4)       # catena

    # 7. Ex mercato coperto addossato al lato di città: due corpi e il passaggio verso il portale. Sulla via e sulla piazza è a livello
    #    di strada, sulla banchina scende di un piano. Gronda a 14,2 m s.l.m. (altezze della Regione)
    ZG, ZT = 12.0, 12.75                               # sotto e sopra il cornicione

    def suolo(x, y):
        """la quota della via, del passaggio e della piazza accanto al mercato (dal rilievo del gioco)."""
        if y > 9.4:
            return 5.85 - 0.8 * min(1.0, max(0.0, (x + 56.3) / 15.0))
        return 5.95 - 0.0125 * (y - 5.0) if x < -36.0 else 6.05

    def giunti(h, z0, z1, zitti=()):
        """bugnato liscio: le fughe orizzontali dell'intonaco."""
        for j in range(int((z1 - z0) / 0.55)):
            z = z0 + 0.55 * (j + 1)
            if z < z1 - 0.1 and not any(a < z < b for a, b in zitti):
                box("gal_giunto", -h, h, z - 0.02, z + 0.02, 0.0, 0.012)

    def quadrata(x, z0, z1, hw):
        box(W, x - hw - 0.14, x + hw + 0.14, z0 - 0.14, z1 + 0.14, 0.0, 0.07)
        box(V, x - hw, x + hw, z0, z1, 0.07, 0.09)
        box(W, x - 0.03, x + 0.03, z0, z1, 0.09, 0.11)

    def fronte(poly, i, ordine):
        h = _lato(poly, i)
        g = lambda x: GAL_BANCHINA if ordine == "banchina" else suolo(*P0(x, 0, 0)[:2])
        if ordine == "banchina":                       # due ordini di finestroni ad arco sopra la banchina
            n, basso, fascia = max(1, int(round(2 * h / 3.7))), g(0), 6.3
            giunti(h, basso, ZG)
            for k in range(n):
                x = -h + 2 * h * (k + 0.5) / n
                _finestra_arco(x, basso + 0.05, 2.6, 1.15, 0.0, W, V)
                for s in (-0.4, 0.4):
                    box(FE, x + s - 0.03, x + s + 0.03, basso + 0.05, 3.4, 0.05, 0.08)
                for z in (basso + 1.9, 2.6):
                    box(FE, x - 1.15, x + 1.15, z - 0.03, z + 0.03, 0.05, 0.08)
                _finestra_arco(x, 7.6, 9.6, 0.75, 0.0, W, V)
                box(W, x - 0.03, x + 0.03, 7.6, 10.3, 0.05, 0.08)
                box(W, x - 0.75, x + 0.75, 9.55, 9.62, 0.05, 0.08)
        elif ordine == "via":                          # sulla via un ordine solo di arconi alti
            n, fascia = max(1, int(round(2 * h / 4.4))), 11.0
            for k in range(n + 1):
                x = min(h - 0.28, max(-h + 0.28, -h + 2 * h * k / n))
                box(W, x - 0.28, x + 0.28, g(x) - 0.8, fascia, 0.0, 0.14)
                box(W, x - 0.34, x + 0.34, fascia - 0.3, fascia, 0.0, 0.2)     # capitello della lesena
            for k in range(n):
                x = -h + 2 * h * (k + 0.5) / n
                z, porta = g(x), k % 4 == 1
                box("gal_basolato", x - h / n, x + h / n, z - 0.8, z + 0.55, 0.0, 0.1)
                _finestra_arco(x, z - 0.1 if porta else z + 0.9, 8.9, 1.2, 0.02, W, V)
                if porta:
                    for sx in (-0.58, 0.58):
                        box(LE, x + sx - 0.4, x + sx + 0.4, z, z + 2.5, 0.06, 0.1)
                for s in (-0.4, 0.4):
                    box(W, x + s - 0.03, x + s + 0.03, z + (2.6 if porta else 0.9), 9.9, 0.06, 0.09)
                box(W, x - 1.2, x + 1.2, 8.86, 8.94, 0.06, 0.09)
                wedge(W, x - 0.16, x + 0.16, [(0.0, 10.05), (0.2, 10.3), (0.2, 10.7), (0.0, 10.7)])   # chiave dell'arcone
        else:                                          # piazza: portale in mezzo, finestre quadrate, sopra una finestra ad arco nella nicchia
            n, fascia = max(1, 2 * int(round(2 * h / 8.6)) + 1), 8.4
            giunti(h, min(g(-h), g(h)), ZG)
            for k in range(n):
                x = -h + 2 * h * (k + 0.5) / n
                z = g(x)
                if k % 2 == 0 or n == 1:
                    quadrata(x, z + 1.3, z + 2.6, 0.45)
                    quadrata(x, 9.2, 10.8, 0.5)
                    continue
                _finestra_arco(x, z - 0.1, z + 2.0, 1.05, 0.0, M, V)
                box(FE, x - 1.0, x + 1.0, z + 1.95, z + 2.03, 0.05, 0.08)
                for j in range(9):
                    box(FE, x - 0.92 + 0.23 * j - 0.015, x - 0.92 + 0.23 * j + 0.015, z - 0.1, z + 2.0, 0.05, 0.07)
                box(W, x - 1.0, x + 1.0, 9.0, 10.6, 0.0, 0.05)
                half_disc(W, x, 10.6, 1.0, 0.0, 0.05, seg=10)
                _finestra_arco(x, 9.2, 10.4, 0.55, 0.05, W, V)
        box(W, -h, h, fascia, fascia + 0.22, 0.0, 0.16)
        box("gal_giunto", -h, h, ZG - 0.55, ZG - 0.45, 0.0, 0.05)
        if ordine != "banchina":
            for x in (-h * 0.62, h * 0.62):            # lumi
                if h > 5:
                    tube(FE, (x, fascia - 0.5, 0.0), (x, fascia - 0.3, 0.55), 0.02, seg=4)
                    ball(W, x, fascia - 0.45, 0.55, 0.17, seg=6)

    sol(True)
    for poly, piede in ((GAL_MERC_N, 3.0), (GAL_MERC_S, GAL_BANCHINA)):
        _tappo(M, poly, [], piede, ZG)
        _tappo(W, poly_offset(poly, 0.3), [], ZG, ZG + 0.3)
        _tappo(M, poly_offset(poly, 0.05), [], ZG + 0.3, ZT)
    PASS = [GAL_MERC_S[0], GAL_MERC_N[0], GAL_MERC_N[-1], GAL_MERC_S[1]]
    _tappo(M, PASS, [], 11.2, ZG)
    _tappo(W, poly_offset(PASS, 0.3), [], ZG, ZG + 0.3)
    _tappo(M, poly_offset(PASS, 0.05), [], ZG + 0.3, ZT)
    sol(False)
    for i, ordine in ((0, "via"), (1, "piazza"), (2, "piazza"), (5, "piazza")):
        fronte(GAL_MERC_N, i, ordine)
    for i, ordine in ((4, "banchina"), (5, "banchina"), (6, "banchina"), (8, "via")):
        fronte(GAL_MERC_S, i, ordine)
    for i in (7, 8, 9):                                # verso il passaggio e il castello: arcate bianche
        h = _lato(GAL_MERC_N, i)
        n = max(1, int(round(2 * h / 4.3)))
        for k in range(n):
            _finestra_arco(-h + 2 * h * (k + 0.5) / n, GAL_PASSO - 0.3, 9.0, 1.45, 0.0, W, "gal_intonaco")
    for a, b, d in ((GAL_MERC_S[0], GAL_MERC_N[0], 1), (GAL_MERC_N[-1], GAL_MERC_S[1], 1)):       # archi ai due capi del passaggio
        hq = kit.set_frame(a, b)
        zi = 8.5
        _vano = [(-hq, ZG), (-hq, zi)] + [(hq * math.cos(math.pi * (1 - j / 8)), zi + hq * 0.95 * math.sin(math.pi * (1 - j / 8)))
                                          for j in range(1, 8)] + [(hq, zi), (hq, ZG)]
        prism(M, _vano, -0.6, 0.0)
        arch_band(W, 0.0, zi, hq + 0.3, hq * 0.95 + 0.3, 0.3, 0.0, 0.14, n=10)
        if a == GAL_MERC_S[0]:
            for s in (-1, 1):
                _arredo("potted_plant_02", 300, s * (hq + 1.2), 6.55, 0.9, 1.3)
    _lato(B0, 3)
    for x in (-8.0, 6.0):
        _arredo("potted_plant_01", 250, x, GAL_BANCHINA, 2.6, 1.2)

    # 8. Piede sott'acqua (il mare del gioco sta a -0,6 m): scarpa che scende al fondale, muro di sponda della banchina
    sol(True)
    _anello(S, B0, 0.5, 0.0, -3.6, 0.0, dentro=-3.2)
    _anello(S, TP, 0.5, 0.0, -3.6, 0.0, dentro=-3.0)
    _anello(S, RV, 0.5, 0.0, -3.6, 0.0, dentro=-3.0)
    mondo()
    for cx, cy in (GAL_TNE, GAL_TNW):
        lathe(S, cx, -cy, 0.0, [(-3.6, RT + 0.5), (0.0, RT)], seg=32)
    _tappo("gal_basolato", GAL_MOLO, [], -3.6, GAL_BANCHINA - 0.11)
    sol(False)

    # 9. Capperi e cespugli sulle scarpe e in cima, buche pontaie, doccioni
    import random
    rnd = random.Random(40)
    CA = "gal_cappero"

    def cespugli(poly, lati, n, zc, off, zmax):
        for _ in range(n):
            h = _lato(poly, rnd.choice(lati))
            x, z, r = rnd.uniform(-h * 0.9, h * 0.9), rnd.uniform(0.8, zmax), rnd.uniform(0.25, 0.5)
            if in_torre(kit.P(x, 0, 0)[:2]):
                continue
            d = -off * min(1.0, z / zc)
            ball(CA, x, z, d + r * 0.3, r, seg=5)
            ball(CA, x + r * 0.7, z - r * 0.35, d + r * 0.2, r * 0.7, seg=5)

    def macchia(poly, n, z, r0, r1):
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        mondo()
        k = 0
        while k < n:
            x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
            if _dentro(poly, (x, y)):
                r = rnd.uniform(r0, r1)
                ball(CA, x, z + r * 0.6, -y, r, seg=5)
                k += 1

    cespugli(B0, [3, 3, 1, 0], 26, Z_COR, 1.2, 11.0)
    cespugli(TP, [0, 1, 2, 3, 4, 5], 22, T_C1, 1.0, 10.8)
    cespugli(RV, [1, 2, 2, 3, 6, 10, 14, 18, 21, 22, 22], 28, R_COR, 0.8, 5.4)
    mondo()
    for x, y, r in ((58.6, 16.6, 0.7), (59.8, 15.9, 0.5), (69.6, 21.3, 0.8), (71.2, 21.6, 0.6), (76.2, 11.3, 0.5), (82.8, 24.6, 0.8),
                    (84.2, 23.6, 0.55), (92.2, 20.6, 0.7), (93.1, 18.9, 0.5), (79.6, 28.6, 0.5)):      # cespugli verdi visti dall'alto
        ball(CA, x, (R_TESTA if x > 91 or y > 27.5 else R_FONDO) + r * 0.6, -y, r, seg=5)
    for k in range(46):                                # ciuffi secchi: nel recinto, sul muro di sud e sulla testa tonda
        if k < 22:
            x, y, z = rnd.uniform(62.0, 84.0), rnd.uniform(11.5, 21.0), R_FONDO
        elif k < 34:
            t, y0 = rnd.uniform(0.05, 0.95), rnd.uniform(-0.5, 0.8)
            x, y, z = 56.0 + 20.5 * t - 0.32 * y0, 1.3 + 6.9 * t + y0 * 0.95, R_CIMA
        else:
            a, d = math.radians(rnd.uniform(-75, 25)), rnd.uniform(9.6, 11.2)
            x, y, z = 83.0 + d * math.cos(a), 19.5 + d * math.sin(a), R_TESTA
        r = rnd.uniform(0.15, 0.36)
        ball(ER, x, z + r * 0.4, -y, r, seg=5)
    for k in range(26):                                # ciuffi secchi sul parapetto del torrione, un cespuglio verde a sud
        h = _lato(TP, rnd.choice((0, 1, 1, 2, 2, 3, 3, 4, 5)))
        x, d, r = rnd.uniform(-h * 0.6, h * 0.6), rnd.uniform(1.9, 4.3), rnd.uniform(0.16, 0.38)
        ball(ER, x, T_ORLO + (d - 1.0) * (T_CRESTA - T_ORLO) / 3.7, -d, r, seg=5)
    mondo()
    ball(CA, 43.4, T_ORLO + 1.3, 36.2, 0.8, seg=6)
    ball(CA, 42.5, T_ORLO + 1.2, 36.6, 0.55, seg=5)
    for i in (0, 1, 3):
        h = _lato(B1, i)
        n = int(2 * h / 2.6)
        for k in range(n):
            x = -h + 2 * h * (k + 0.5) / n
            if in_torre(kit.P(x, 0, 0)[:2]):
                continue
            box(BU, x - 0.1, x + 0.1, 8.6, 8.8, -0.02, 0.02)
            box(BU, x + 1.2, x + 1.4, 9.9 if i == 3 else 11.0, 10.1 if i == 3 else 11.2, -0.02, 0.02)
            if i < 2 and k % 2 == 0:
                box(K, x - 0.13, x + 0.13, Z_ARC - 0.8, Z_ARC - 0.6, 0.0, 0.7)
    for cx, cy in (GAL_TNE, GAL_TNW):
        for k in range(56):
            if k % 4 not in (1, 3):
                continue
            a0, a1 = 2 * math.pi * k / 56, 2 * math.pi * (k + 1) / 56
            kit.set_frame((cx + RS * math.cos(a0), cy + RS * math.sin(a0)), (cx + RS * math.cos(a1), cy + RS * math.sin(a1)))
            if _dentro(B1, kit.P(0, 0, 0)[:2]):
                continue
            zz = 9.6 if k % 4 == 1 else 12.0
            box(BU, -0.1, 0.1, zz, zz + 0.2, -0.03, 0.03)
    # camini e cornice del piano alto
    h = _lato(B1, 3)
    for x in (-h + 12.0, -h + 20.0, h - 8.0):
        box(IN, x - 0.45, x + 0.45, 17.5, 18.5, -7.0, -6.2)
        box(K, x - 0.52, x + 0.52, 18.5, 18.6, -7.07, -6.13)

    # 10. Ringhiera attorno alla torre di nord-est (sul filo della piazza), muretto lungo la cortina di nord, passerella e portali di travi
    mondo()
    cx, cy = GAL_TNE
    arco = [(cx + (RT + 1.6) * math.cos(math.radians(a)), cy + (RT + 1.6) * math.sin(math.radians(a))) for a in range(148, 205, 8)]
    for j, (x, y) in enumerate(arco):
        tube(FE, (x, 2.5, -y), (x, 3.95, -y), 0.03, seg=4)
        if j:
            x0, y0 = arco[j - 1]
            tube(FE, (x0, 3.95, -y0), (x, 3.95, -y), 0.025, seg=4)
            tube(FE, (x0, 3.45, -y0), (x, 3.45, -y), 0.02, seg=4)
    piazza = [4.56, 4.46, 4.35, 4.23, 4.12, 3.96, 3.59, 3.19, 2.78]     # quote della piazza lungo il muretto, da ovest a est
    muretto = [(-17.9 + 24.3 * k / 8, 8.9 + 8.4 * k / 8) for k in range(9)]
    sol(True)
    for k in range(8):
        (xa, ya), (xb, yb), za, zb = muretto[k], muretto[k + 1], piazza[k], piazza[k + 1]
        if min(math.dist(q, c) for q in (muretto[k], muretto[k + 1]) for c in (GAL_TNE, GAL_TNW)) < RT + 0.3:
            continue
        ux, uy = (xb - xa) / math.dist((xa, ya), (xb, yb)), (yb - ya) / math.dist((xa, ya), (xb, yb))
        a, b, c, d = (xa, ya), (xb, yb), (xa - uy * 0.4, ya + ux * 0.4), (xb - uy * 0.4, yb + ux * 0.4)
        v = [(*a, za - 1.5), (*b, zb - 1.5), (*d, zb - 1.5), (*c, za - 1.5), (*a, za + 0.55), (*b, zb + 0.55), (*d, zb + 0.55), (*c, za + 0.55)]
        kit.add(K, v, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    sol(False)
    h = _lato(B0, 7)
    alza(GAL_PASSO)
    box(LE, xp - 1.7, xp + 1.7, 0.02, 0.12, 0.7, 5.2)
    for dd in (1.3, 2.9, 4.5):
        for sx in (-1.6, 1.6):
            box(LE, xp + sx - 0.11, xp + sx + 0.11, 0.05, 3.3, dd - 0.11, dd + 0.11)
        box(LE, xp - 1.85, xp + 1.85, 3.3, 3.55, dd - 0.11, dd + 0.11)
    for sx in (-1.6, 1.6):
        box(LE, xp + sx - 0.08, xp + sx + 0.08, 3.55, 3.7, 1.1, 4.7)
    alza(GAL_CORTILE)
    # scala esterna nel cortile, panchine
    h = _lato(GAL_CORTE, 0, interno=True)
    prism(IN, [(h - 8.0, 0.0), (h - 1.5, 0.0), (h - 1.5, 3.8), (h - 2.9, 3.8)], 0.0, 1.3)
    box(K, h - 2.9, h - 1.5, 3.8, 3.9, 0.0, 1.4)
    prism(IN, [(h - 8.0, 0.0), (h - 2.9, 3.8), (h - 2.9, 4.7), (h - 8.0, 0.9)], 1.2, 1.38)
    _arredo("painted_wooden_bench", 320, -h + 5.0, 0.0, 0.6)
    _arredo("potted_plant_02", 300, -h + 8.0, 0.0, 0.7, 1.2)
    alza(0)

    # 11. Banchina a sud: bitte, lampioni, panchine, reti ammucchiate e le barche ormeggiate
    def barca(x, L, col, cabina=False):
        Wd = L * 0.19
        pt = lambda a, b: kit.P(x + b, 0, 0.7 + L / 2 + a)[:2]
        st = [(-0.5, 0.55), (-0.42, 0.85), (-0.2, 1.0), (0.1, 0.95), (0.3, 0.7), (0.42, 0.4), (0.5, 0.0)]

        def sagoma(k, kl=1.0):
            return [pt(t * L * kl, w * Wd * k) for t, w in st] + [pt(t * L * kl, -w * Wd * k) for t, w in st[-2::-1]]

        quad = lambda a0, a1, b0, b1: [pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1)]
        m = -1.5                                       # il mare del gioco sta a z -2,1
        slab(W, sagoma(1.0), m - 0.95, m - 0.28)
        slab(col, sagoma(1.06, 1.02), m - 0.28, m - 0.17)
        slab("gal_intonaco", sagoma(0.84, 0.94), m - 0.17, m - 0.14)
        for a in (-0.22, 0.12):
            slab(LE, quad(a * L, a * L + 0.25, -Wd * 0.8, Wd * 0.8), m - 0.14, m - 0.08)
        if cabina:
            slab(W, quad(-0.12 * L, 0.14 * L, -Wd * 0.6, Wd * 0.6), m - 0.14, m + 0.95)
            slab(col, quad(-0.15 * L, 0.17 * L, -Wd * 0.7, Wd * 0.7), m + 0.95, m + 1.03)
            slab(V, quad(0.14 * L, 0.14 * L + 0.03, -Wd * 0.45, Wd * 0.45), m + 0.4, m + 0.85)

    hq = kit.set_frame((-26.4, -64.7), (28.5, -46.25))
    alza(GAL_BANCHINA - 0.05)
    for k in range(10):
        x = -hq + 2.0 + (2 * hq - 4.0) * k / 9
        cyl(FE, x, -0.5, 0.05, 0.45, 0.15, 0.11, seg=6)
        lathe(FE, x, -0.5, 0.0, [(0.45, 0.2), (0.55, 0.2)], seg=6)
    for x in (-20.0, 0.0, 20.0):
        _arredo("street_lamp_01", 340, x, 0.05, -3.0)
    for x in (-10.0, 10.0):
        _arredo("painted_wooden_bench", 320, x, 0.05, -3.5)
    for x, dd, m, r in ((-15.0, -2.2, "gal_rete", 0.9), (-13.6, -2.8, "gal_rosso", 0.6), (4.0, -2.0, "gal_rete", 0.8),
                        (14.0, -2.5, "gal_rosso", 0.8), (15.3, -2.0, "gal_verde", 0.6), (-24.0, -2.4, "gal_rete", 0.7)):
        lathe(m, x, dd, 0.05, [(0.0, r), (0.22, r * 0.7), (0.38, 0.0)], seg=7)
    alza(0)
    for x, L, col, cab in ((-23.0, 4.6, "gal_azzurro", False), (-19.0, 5.2, "gal_rosso", False), (-15.2, 4.4, "gal_verde", False),
                           (-9.0, 6.4, "gal_azzurro", True), (-3.0, 4.8, "gal_bianco", False), (1.0, 4.6, "gal_azzurro", False),
                           (7.5, 6.8, "gal_rosso", True), (13.0, 4.5, "gal_azzurro", False), (17.0, 5.0, "gal_verde", False)):
        barca(x, L, col, cab)

    # 12. Lingua d'erba e scogli al piede del rivellino, con la scultura del riccio di mare
    slab(ER, [(46.0, -9.0), (53.2, -13.0), (55.7, -12.1), (54.5, -7.0), (60.0, -3.5), (55.0, -1.0), (47.0, 3.0)], -3.6, 0.15)
    mondo()
    for x, y, r in ((58.5, -11.0, 1.3), (61.0, -8.0, 0.9), (44.5, -6.0, 0.8), (63.5, -3.0, 0.7)):
        ball("gal_scoglio", x, -0.9 + r * 0.3, -y, r, seg=6)
    rx, ry, rz = 58.5, -11.0, 1.5
    ball("gal_riccio", rx, rz, -ry, 0.75, seg=8)
    for j in range(44):
        t, f = math.acos(1 - 1.5 * (j + 0.5) / 44), j * 2.39996
        vx, vy, vz = math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t)
        tube("gal_riccio", (rx + vx * 0.6, rz + vz * 0.6, -(ry + vy * 0.6)), (rx + vx * 1.9, rz + vz * 1.9, -(ry + vy * 1.9)), 0.045, 0.005, seg=3)

    # lampioni e panchine davanti all'ex mercato
    h = _lato(GAL_MERC_N, 0)
    for x in (-h + 5.0, -h + 17.0, -h + 29.0):
        _arredo("street_lamp_01", 340, x, suolo(*P0(x, 0, 3.5)[:2]), 3.5)
        _arredo("painted_wooden_bench", 320, x + 6.0, suolo(*P0(x + 6.0, 0, 2.0)[:2]), 2.0)

    ob = kit.build("gallipoli_castello")
    _collisioni_fine("gallipoli_castello_collisioni")
    _posa_arredi()
    immagini = _pietre_texture("gallipoli_", 2231, {
        "gal_carparo": ("conci", 256, 12, 5, 0.07, 0.84, 0.10), "gal_scarpa": ("conci", 256, 12, 5, 0.08, 0.80, 0.13),
        "gal_cordone": ("conci", 256, 4, 6, 0.05, 0.86, 0.06), "gal_basolato": ("conci", 256, 7, 4, 0.07, 0.84, 0.08),
        "gal_intonaco": ("rumore", 256, 0.05, 0.012), "gal_mercato": ("rumore", 256, 0.02, 0.004),
        "gal_erba": ("rumore", 256, 0.12, 0.10)})
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---------------------------------------------------------------------------------------------------------------------
# Cattedrale di Otranto con la Torre Campanaria: pianta da OpenStreetMap (way 425021540), alzati dalle foto (vedi
# Tools/sorgenti/otranto_cattedrale/LEGGIMI.md). Origine: lat 40.14585, lon 18.49105; x = est, y = nord.
OTR_FN, OTR_FS = (-30.1, -0.2), (-14.5, -22.7)        # spigoli nord e sud della facciata (27,4 m)
OTR_EN, OTR_ES = (12.4, 29.4), (29.9, 9.0)            # spigoli di fondo
OTR_TORRE = [(-5.6, 24.1), (-0.6, 31.1), (-7.6, 36.1), (-12.6, 29.1)]   # posizione stimata (isolato a nord, via Basilica)
OTR_TORRE_GIU = 5.85                                   # la strada ai piedi della torre (8,3 m) sta più in basso della porta della chiesa (14,15)
OTR_PIEDE = 6.4                                         # di quanto scendono i muri della chiesa sotto il pavimento

kit.COLORS.update({
    "otr_pietra": (0.80, 0.72, 0.56), "otr_portale": (0.88, 0.82, 0.67), "otr_tetto": (0.66, 0.62, 0.55),
    "otr_buio": (0.09, 0.08, 0.08), "otr_vetro": (0.13, 0.16, 0.20), "otr_ferro": (0.10, 0.10, 0.11),
    "otr_porta": (0.17, 0.14, 0.11), "otr_basolato": (0.70, 0.66, 0.58), "otr_bronzo": (0.25, 0.38, 0.30),
    "otr_intonaco": (0.93, 0.91, 0.86), "otr_marmo": (0.90, 0.89, 0.87), "otr_rosa": (0.78, 0.60, 0.55),
    "otr_luce": (0.90, 0.94, 1.0), "otr_colonna": (0.62, 0.62, 0.60), "otr_legno": (0.42, 0.20, 0.12),
    "otr_teschi": (0.70, 0.67, 0.58), "otr_osso": (0.80, 0.77, 0.67), "otr_oro": (0.83, 0.62, 0.18),
    "otr_rosso": (0.45, 0.12, 0.08), "otr_crema": (0.90, 0.87, 0.74), "otr_mosaico": (0.80, 0.74, 0.62),
    "otr_soffitto": (0.80, 0.62, 0.22), "otr_bardiglio": (0.40, 0.42, 0.47), "otr_broccato": (0.60, 0.31, 0.24),
    "otr_albero": (0.80, 0.75, 0.63), "otr_foglia": (0.20, 0.40, 0.17), "otr_fiore": (0.80, 0.10, 0.10), "otr_coro": (0.20, 0.12, 0.08),
})
kit.TILE.update({"otr_pietra": 3.0, "otr_portale": 2.6, "otr_tetto": 4.0, "otr_basolato": 4.0, "otr_intonaco": 5.0,
                 "otr_marmo": 4.0, "otr_bardiglio": 2.0, "otr_broccato": 2.0, "otr_teschi": 1.4, "otr_mosaico": 3.2, "otr_soffitto": 1.7})


def _otr_texture(nome, file, tipo):
    """texture generate per l'interno: "teschi" (ammasso di teschi e ossa), "mosaico" (tessere con medaglioni e figure
    stilizzate), "cassettoni" (ottagoni dorati su fondo scuro). Tutte ripetibili."""
    import numpy as np
    n = 256
    rng = np.random.default_rng(1480)
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    col = np.array(kit.COLORS[nome])

    def dist(cx, cy, ax=1.0, ay=1.0):
        dx, dy = np.abs(xx - cx % n), np.abs(yy - cy % n)
        return np.hypot(np.minimum(dx, n - dx) / ax, np.minimum(dy, n - dy) / ay)

    if tipo == "teschi":
        t = np.ones((n, n, 3)) * np.array([0.09, 0.08, 0.07])
        for _ in range(150):                           # ossa lunghe di traverso, sotto ai teschi
            cx, cy, a = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, np.pi)
            for k in np.linspace(-9, 9, 19):
                m = dist(cx + k * np.cos(a), cy + k * np.sin(a)) < (2.6 if abs(k) < 8 else 3.6)
                t[m] = col * 0.62
        for i in range(8):
            for j in range(8):
                cx, cy = i * 32 + 16 + rng.uniform(-5, 5) + (j % 2) * 16, j * 32 + 16 + rng.uniform(-5, 5)
                sh = rng.uniform(0.75, 1.05)
                t[dist(cx, cy - 6, 0.75, 0.9) < 9] = col * sh * 0.9                  # mascella (sotto, y cresce in su)
                cr = dist(cx, cy + 3, 1.0, 1.08)
                t[cr < 12] = col * sh
                t[(cr < 12) & (cr > 9.5)] = col * sh * 0.8
                for sx in (-1, 1):
                    t[dist(cx + sx * 4.6, cy + 1.5, 1.0, 1.1) < 3.3] = (0.05, 0.04, 0.04)   # orbite
                t[dist(cx, cy - 4.5, 0.6, 1.0) < 2.2] = (0.07, 0.06, 0.05)                  # naso
                for k in (-4, -2, 0, 2, 4):
                    t[dist(cx + k, cy - 9.5, 0.3, 1.0) < 1.6] = col * sh * 0.55             # denti
        t *= (1 + rng.uniform(-0.06, 0.06, (n, n)))[..., None]
    elif tipo == "mosaico":
        t = np.ones((n, n, 3)) * col * (1 + rng.uniform(-0.07, 0.07, (n // 4, n // 4)).repeat(4, 0).repeat(4, 1))[..., None]
        scuro, rosso, verde = np.array([0.22, 0.20, 0.19]), np.array([0.55, 0.27, 0.20]), np.array([0.33, 0.40, 0.30])
        for cx, cy, fig in ((64, 64, 0), (192, 64, 1), (64, 192, 1), (192, 192, 0)):
            r = dist(cx, cy)
            t[(r < 56) & (r > 51)] = scuro
            t[(r < 49) & (r > 47)] = rosso
            t[dist(cx - 4, cy, 1.9, 1.0) < 14.5] = scuro
            t[dist(cx + 22, cy + 12) < 9.5] = scuro
            t[dist(cx - 4, cy, 1.9, 1.0) < 12] = rosso if fig else verde             # corpo dell'animale
            t[dist(cx + 22, cy + 12) < 7] = rosso if fig else verde                  # testa
            for k in (-22, -12, 6, 16):
                t[dist(cx + k, cy - 20, 0.35, 1.3) < 8] = scuro                      # zampe
            t[dist(cx - 32, cy + 10, 1.6, 0.4) < 7] = scuro                          # coda
            t[dist(cx + 25, cy + 13) < 2] = scuro                                    # occhio
        for cx, cy in ((0, 0), (128, 0), (0, 128), (128, 128)):
            t[dist(cx, cy, 1.0, 2.2) < 6] = verde
            t[dist(cx, cy, 2.2, 1.0) < 6] = verde
        for k in (0, 128):                                                           # tralci sinuosi tra i tondi
            t[np.abs(xx - k - 9 * np.sin(yy * np.pi / 32)) < 1.6] = scuro
            t[np.abs(xx - k - 256 - 9 * np.sin(yy * np.pi / 32)) < 1.6] = scuro
            t[np.abs(yy - k - 9 * np.sin(xx * np.pi / 32)) < 1.6] = scuro
            t[np.abs(yy - k - 256 - 9 * np.sin(xx * np.pi / 32)) < 1.6] = scuro
        t[(xx % 4 < 1) | (yy % 4 < 1)] *= 0.86                                       # fughe delle tessere
    else:
        t = np.ones((n, n, 3)) * np.array([0.10, 0.13, 0.22])
        for cx, cy in ((64, 64), (192, 64), (64, 192), (192, 192)):
            o = np.maximum(np.maximum(np.abs(xx - cx), np.abs(yy - cy)), (np.abs(xx - cx) + np.abs(yy - cy)) * 0.7071)
            t[(o < 58) & (o > 44)] = col
            t[(o < 46) & (o > 43)] = col * 0.6
            t[(o < 60) & (o >= 58)] = col * 0.6
            r = dist(cx, cy)
            t[r < 20] = (0.93, 0.90, 0.82)
            t[r < 9] = col
            ang = np.arctan2(yy - cy, xx - cx)
            t[(r < 30) & (r > 20) & (np.cos(ang * 8) > 0.3)] = (0.93, 0.90, 0.82)
        for cx, cy in ((0, 0), (128, 0), (0, 128), (128, 128), (128, 64), (64, 128), (0, 64), (64, 0)):
            t[dist(cx, cy) < 7] = col
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", file)
    img.file_format = "PNG"
    img.save()
    return img


def _otr_albero(nome, file):
    """mosaico della navata: Albero della Vita stilizzato (tronco al centro, rami, animali contornati di scuro).
    Disegnato dallo script, non copia le figure vere; si ripete in lunghezza (il tronco continua)."""
    import numpy as np
    n = 512
    rng = np.random.default_rng(1163)
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    fondo, scuro = np.array(kit.COLORS[nome]), np.array([0.20, 0.18, 0.17])
    tinte = [np.array(c) for c in ((0.58, 0.27, 0.20), (0.33, 0.42, 0.31), (0.50, 0.50, 0.48), (0.70, 0.55, 0.30))]
    ocra = tinte[3]
    t = np.ones((n, n, 3)) * fondo

    def ell(cx, cy, ax, ay, rot=0.0):
        c, s = np.cos(rot), np.sin(rot)
        dx, dy = xx - cx, yy - cy
        return np.hypot((dx * c + dy * s) / ax, (-dx * s + dy * c) / ay)

    def ov(cx, cy, ax, ay, col, rot=0.0):
        t[ell(cx, cy, ax + 2, ay + 2, rot) < 1] = scuro
        t[ell(cx, cy, ax, ay, rot) < 1] = col

    def tratto(pts, w, col, bordo=2.0):
        d = np.full((n, n), 1e9)
        for (px, py), (qx, qy) in zip(pts, pts[1:]):
            vx, vy = qx - px, qy - py
            u = np.clip(((xx - px) * vx + (yy - py) * vy) / (vx * vx + vy * vy), 0, 1)
            d = np.minimum(d, np.hypot(xx - px - u * vx, yy - py - u * vy))
        if bordo:
            t[d < w + bordo] = scuro
        t[d < w] = col

    def bestia(cx, cy, k, col, v, tipo):
        if tipo == 0:                                  # quadrupede
            for lx in (-16, -8, 8, 16):
                tratto([(cx + lx * k, cy - 6 * k), (cx + lx * k, cy - 20 * k)], 1.6 * k, scuro, 0)
            tratto([(cx - v * 19 * k, cy + 3 * k), (cx - v * 30 * k, cy + 12 * k)], 1.3 * k, scuro, 0)
            ov(cx, cy, 20 * k, 10 * k, col)
            ov(cx + v * 22 * k, cy + 9 * k, 8 * k, 6 * k, col)
            t[ell(cx + v * 25 * k, cy + 10 * k, 1.7, 1.7) < 1] = scuro
        elif tipo == 1:                                # uccello
            for lx in (-4, 4):
                tratto([(cx + lx * k, cy - 6 * k), (cx + lx * k, cy - 17 * k)], 1.3 * k, scuro, 0)
            tratto([(cx - v * 12 * k, cy + 2 * k), (cx - v * 26 * k, cy + 8 * k)], 3 * k, col)
            tratto([(cx + v * 10 * k, cy + 5 * k), (cx + v * 16 * k, cy + 16 * k)], 3 * k, col)
            ov(cx, cy, 15 * k, 9 * k, col, 0.3 * v)
            ov(cx + v * 17 * k, cy + 18 * k, 5 * k, 4.5 * k, col)
            tratto([(cx + v * 21 * k, cy + 18 * k), (cx + v * 28 * k, cy + 16 * k)], 1.2 * k, scuro, 0)
        elif tipo == 2:                                # pesce
            tratto([(cx - v * 20 * k, cy), (cx - v * 30 * k, cy + 9 * k), (cx - v * 30 * k, cy - 9 * k), (cx - v * 20 * k, cy)], 2 * k, col)
            ov(cx, cy, 22 * k, 8 * k, col)
            t[ell(cx + v * 14 * k, cy + 2 * k, 1.7, 1.7) < 1] = scuro
        else:                                          # elefante
            for lx in (-14, -5, 7, 15):
                tratto([(cx + lx * k, cy - 8 * k), (cx + lx * k, cy - 24 * k)], 3 * k, col)
            tratto([(cx + v * 31 * k, cy + 2 * k), (cx + v * 35 * k, cy - 12 * k), (cx + v * 40 * k, cy - 14 * k)], 2.5 * k, col)
            ov(cx, cy, 24 * k, 14 * k, col)
            ov(cx + v * 24 * k, cy + 6 * k, 10 * k, 10 * k, col)
            t[ell(cx + v * 26 * k, cy + 9 * k, 1.7, 1.7) < 1] = scuro

    for x0 in (8, 18):                                 # doppia riga di bordo sui due lati
        t[(np.abs(xx - x0) < 1.6) | (np.abs(xx - (n - 1 - x0)) < 1.6)] = scuro
    q = 0
    for r, y0 in enumerate((8, 136, 264, 392)):
        for sgn in (-1, 1):
            ramo = [(256 + sgn * (6 + s * 190), y0 + 55 * np.sin(s * np.pi / 2)) for s in np.linspace(0, 1, 9)]
            tratto(ramo, 3.0, ocra)
            tratto([ramo[4], (ramo[4][0] + sgn * 14, ramo[4][1] + 26)], 2.0, ocra)
            ov(ramo[4][0] + sgn * 16, ramo[4][1] + 32, 9, 5, tinte[1], 0.9 * sgn)
            ov(ramo[8][0] + sgn * 8, ramo[8][1] + 6, 10, 5.5, tinte[1], 0.4 * sgn)
            for j, xf in enumerate((72, 165)):
                bestia(256 + sgn * xf + rng.uniform(-6, 6), y0 + 84 + rng.uniform(-6, 6) + 8 * j, rng.uniform(0.95, 1.2),
                       tinte[(q + r) % 3], -sgn if j else sgn, (q + r + (sgn > 0)) % 4)
                q += 1
    tratto([(256 + 6 * np.sin(2 * np.pi * y / n), y) for y in range(-8, n + 9, 8)], 6.0, ocra)   # tronco
    t *= (1 + rng.uniform(-0.07, 0.07, (n // 3 + 1, n // 3 + 1)).repeat(3, 0).repeat(3, 1)[:n, :n])[..., None]
    t[(xx % 3 < 1) | (yy % 3 < 1)] *= 0.9             # fughe delle tessere
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", file)
    img.file_format = "PNG"
    img.save()
    return img


def otranto_cattedrale():
    sol = _collisioni_inizio()
    C, PT, TE, BU, V, FE, DO = "otr_pietra", "otr_portale", "otr_tetto", "otr_buio", "otr_vetro", "otr_ferro", "otr_porta"
    HW, HN = 13.7, 6.85                                # mezza facciata, mezza navata centrale
    Z_NAV, Z_COL, Z_AL0, Z_AL1 = 18.5, 20.7, 10.2, 13.8   # gronda e colmo della navata, gronda e attacco delle navatelle

    def facciata():
        return kit.set_frame(OTR_FN, OTR_FS)           # x: da nord (-13,7) a sud (+13,7); d > 0 verso la piazza

    def fondo(x):
        return -(51.8 + (x + HW) / (2 * HW) * 2.8)     # il muro di fondo è in sbieco

    def estruso(mat, outline, d0):
        kit._extrude(mat, [kit.P(x, z, d0) for x, z in outline], [kit.P(x, z, fondo(x)) for x, z in outline])

    def monofora(x, z0, z1, hw, fd=0.0):
        _finestra_arco(x, z0, z1, hw, fd, PT, BU)
        for k in (-1, 0, 1):
            box(FE, x + k * hw * 0.5 - 0.02, x + k * hw * 0.5 + 0.02, z0, z1 + hw * 0.8, fd + 0.04, fd + 0.07)
        for zz in (z0 + (z1 - z0) * 0.33, z0 + (z1 - z0) * 0.66, z1):
            box(FE, x - hw, x + hw, zz - 0.02, zz + 0.02, fd + 0.04, fd + 0.07)

    # 1. Il sagrato non c'è: la piazza vera sale di quattro metri da nord a sud e la fa il terreno del gioco. Sotto i muri, dove la
    #    strada scende verso il fondo, c'è lo strato "cattedrale" di Tools/sorgenti/terrapieni.json
    sol(True)

    @contextlib.contextmanager
    def alla_strada():
        """i pezzi della torre si scrivono con la strada a zero e vanno giù tutti insieme"""
        prima = kit.add
        kit.add = lambda mat, verts, faces: prima(mat, [(x, y, z - OTR_TORRE_GIU) for x, y, z in verts], faces)
        yield
        kit.add = prima

    # 2. Corpo a tre navate, tetti a falde, muro di facciata più alto dei tetti
    IN, MA, LU, LE, MO = "otr_intonaco", "otr_marmo", "otr_luce", "otr_legno", "otr_mosaico"
    D_IN, D_FO, ZP = -0.9, -51.0, 0.18                 # filo interno della facciata e del fondo, quota del pavimento
    PROF = [(-HW, 0.0), (HW, 0.0), (HW, Z_AL0), (HN, Z_AL1), (HN, Z_NAV), (0.0, Z_COL), (-HN, Z_NAV), (-HN, Z_AL1), (-HW, Z_AL0)]

    def rif(xa, da, xb, db):
        """riferimento lungo un tratto dato nelle coordinate della facciata; il davanti (d > 0) è a sinistra andando."""
        facciata()
        return kit.set_frame(kit.P(xa, 0, da)[:2], kit.P(xb, 0, db)[:2])

    # guscio: muri dei fianchi, testata di fondo piena, muri alti della navata, pavimento e soffitto
    for a, b in ((OTR_EN, OTR_FN), (OTR_FS, OTR_ES)):
        h = kit.set_frame(a, b)
        box(C, -h, h, 0.0, Z_AL0, -0.85, 0.0)
        box(IN, -h, h, 0.0, Z_AL0, -0.9, -0.85)
    for a, b in ((OTR_FN, OTR_FS), (OTR_FS, OTR_ES), (OTR_ES, OTR_EN), (OTR_EN, OTR_FN)):   # piede dei muri: sul fondo la via è 5,4 m più giù
        h = kit.set_frame(a, b)
        box(C, -h, h, -OTR_PIEDE, 0.0, -0.85, 0.0)
    facciata()
    estruso(C, PROF, D_FO)
    prism(IN, PROF, D_FO, D_FO + 0.05)
    box(MO, -HW + 0.9, HW - 0.9, 0.0, ZP, D_FO, D_IN)
    box(MO, -1.6, 1.6, 0.0, ZP, D_IN, 0.0)
    box("otr_albero", -6.4, 6.4, ZP, ZP + 0.012, -39.3, D_IN)             # Albero della Vita lungo la navata
    FR = list(kit.frame)
    box("otr_soffitto", -HN + 0.8, HN - 0.8, 17.45, 17.6, D_FO, D_IN)
    for s in (-1, 1):
        box(IN, *sorted((s * (HN - 0.8), s * (HN - 0.05))), 8.6, Z_NAV, D_FO, D_IN)
        box(IN, *sorted((s * (HN - 0.05), s * HN)), 8.6, Z_AL1 + 0.1, D_FO, D_IN)
        box(C, *sorted((s * (HN - 0.05), s * HN)), Z_AL1 + 0.1, Z_NAV, D_FO, D_IN)
        box(IN, *sorted((s * (HN - 0.8), s * HN)), ZP, 8.6, D_FO, -38.5)
    prism(IN, [(-HW, 0.0), (-1.6, 0.0), (-1.6, 6.0), (1.6, 6.0), (1.6, 0.0)] + PROF[1:], -0.95, -0.9)
    facciata()
    for s in (-1, 1):
        estruso(TE, [(s * HW, Z_AL0), (s * (HW + 0.25), Z_AL0 + 0.02), (s * (HW + 0.25), Z_AL0 + 0.17), (s * HN, Z_AL1 + 0.15),
                     (s * HN, Z_AL1)][::s], -0.9)
        estruso(TE, [(s * HN, Z_NAV), (s * (HN + 0.25), Z_NAV + 0.02), (s * (HN + 0.25), Z_NAV + 0.17), (0.0, Z_COL + 0.15),
                     (0.0, Z_COL)][::s], -0.9)
    FAC = [(-HW, 0.0), (-1.6, 0.0), (-1.6, 6.0), (1.6, 6.0), (1.6, 0.0), (HW, 0.0), (HW, 10.7), (7.5, 14.0), (7.5, 18.9), (6.2, 18.9), (0.0, 21.2), (-6.2, 18.9), (-7.5, 18.9),
           (-7.5, 14.0), (-HW, 10.7)]
    prism(C, FAC, -0.9, 0.0)
    sol(False)
    for s in (-1, 1):                                  # cornici lungo gli spioventi, zoccolo
        prism(PT, [(s * HW, 10.7), (s * 7.5, 14.0), (s * 7.5, 13.72), (s * HW, 10.42)][::s], 0.0, 0.14)
        prism(PT, [(s * 6.2, 18.9), (0.0, 21.2), (0.0, 20.92), (s * 6.2, 18.62)][::s], 0.0, 0.14)
        box(PT, *sorted((s * 6.2, s * 7.65)), 18.62, 18.9, 0.0, 0.14)
        box(PT, *sorted((s * 7.36, s * 7.5)), 14.0, 18.62, 0.0, 0.08)
        box(PT, *sorted((s * 6.5, s * 7.3)), 18.9, 19.5, -0.7, -0.1)      # piedistalli e statue sulle spalle
        kit.statue(s * 6.9, 19.5, -0.4, 1.5)
        monofora(s * 9.7, 7.6, 9.6, 0.62)
    box(C, -HW, -2.15, 0.0, 0.7, 0.0, 0.1)
    box(C, 2.15, HW, 0.0, 0.7, 0.0, 0.1)
    box(PT, -0.3, 0.3, 21.2, 21.6, -0.6, -0.1)         # croce di ferro sul colmo
    box(FE, -0.04, 0.04, 21.6, 23.3, -0.39, -0.31)
    box(FE, -0.45, 0.45, 22.6, 22.68, -0.39, -0.31)

    # 3. Rosone a sedici raggi
    RX, RZ = 0.0, 14.3
    kit.disc(V, RX, RZ, 2.45, 0.0, 0.03, seg=32)
    for r, t, d1 in ((3.05, 0.2, 0.3), (2.85, 0.22, 0.2), (2.63, 0.2, 0.32)):
        arch_band(PT, RX, RZ, r, r, t, 0.0, d1, n=32, t0=0.0, t1=2 * math.pi)
    for k in range(16):                                # tondi scolpiti nella fascia
        a = 2 * math.pi * (k + 0.5) / 16
        kit.disc(PT, RX + 2.74 * math.cos(a), RZ + 2.74 * math.sin(a), 0.09, 0.2, 0.25, seg=6)
    arch_band(PT, RX, RZ, 1.82, 1.82, 0.1, 0.03, 0.2, n=32, t0=0.0, t1=2 * math.pi)
    arch_band(PT, RX, RZ, 0.5, 0.5, 0.14, 0.03, 0.24, n=16, t0=0.0, t1=2 * math.pi)
    kit.disc(PT, RX, RZ, 0.2, 0.03, 0.2, seg=8)
    for k in range(16):
        a = 2 * math.pi * k / 16
        ca, sa = math.cos(a), math.sin(a)
        q = lambda r, w: (RX + r * ca - w * sa, RZ + r * sa + w * ca)
        prism(PT, [q(0.45, -0.045), q(1.78, -0.045), q(1.78, 0.045), q(0.45, 0.045)], 0.03, 0.2)       # raggio (colonnina)
        prism(PT, [q(1.9, -0.035), q(2.45, -0.035), q(2.45, 0.035), q(1.9, 0.035)], 0.03, 0.17)
        am = a + math.pi / 16
        cx, cz = RX + 1.62 * math.cos(am), RZ + 1.62 * math.sin(am)
        arch_band(PT, cx, cz, 0.3, 0.3, 0.07, 0.03, 0.17, n=6, t0=am - math.pi / 2, t1=am + math.pi / 2)   # archetto tra i raggi
        cx, cz = RX + 2.14 * math.cos(am), RZ + 2.14 * math.sin(am)
        arch_band(PT, cx, cz, 0.3, 0.3, 0.06, 0.03, 0.15, n=8, t0=0.0, t1=2 * math.pi)                    # traforo esterno

    # 4. Portale barocco: colonne binate su piedistalli, trabeazione, stemma tra due angeli, obelischi e pigne
    box(PT, -5.0, 5.0, -1.5, 0.18, 0.0, 1.7)          # la piazza è in salita: a nord il gradino è più alto, a sud sparisce
    for s in (-1, 1):
        sol(True)
        box(PT, *sorted((s * 2.2, s * 4.35)), 0.18, 1.9, 0.0, 1.0)
        sol(False)
        box(PT, *sorted((s * 2.15, s * 4.4)), 1.75, 1.93, 0.0, 1.06)
        box(PT, *sorted((s * 2.45, s * 4.1)), 0.5, 1.5, 1.0, 1.04)
        box(PT, *sorted((s * 2.3, s * 4.25)), 1.9, 7.0, 0.0, 0.22)
        for xc in (2.72, 3.83):
            lathe(PT, s * xc, 0.58, 1.9, [(0.0, 0.36), (0.14, 0.36), (0.22, 0.28), (1.5, 0.29), (4.35, 0.24), (4.42, 0.3),
                                          (4.5, 0.26), (4.7, 0.3), (4.95, 0.4), (5.1, 0.42)], seg=10)
            box(PT, s * xc - 0.42, s * xc + 0.42, 6.9, 7.0, 0.16, 1.0)
            for sx in (-1, 1):
                ball(PT, s * xc + sx * 0.34, 6.72, 0.9, 0.1, seg=5)
        box(PT, *sorted((s * 2.15, s * 4.4)), 7.0, 7.45, 0.0, 1.0)
        box(PT, *sorted((s * 2.2, s * 4.35)), 7.45, 7.9, 0.0, 0.92)
        box(PT, *sorted((s * 2.05, s * 4.5)), 7.9, 8.05, 0.0, 1.1)
        box(PT, *sorted((s * 1.95, s * 4.6)), 8.05, 8.2, 0.0, 1.2)
        box(PT, *sorted((s * 1.6, s * 2.15)), 0.18, 6.3, 0.0, 0.32)      # stipiti
        box(PT, *sorted((s * 1.6, s * 1.75)), 0.18, 6.0, 0.32, 0.38)
        # sopra la cornice: pigna (fuori) e obelisco (dentro) su piedistalli
        box(PT, *sorted((s * 3.5, s * 4.2)), 8.2, 9.0, 0.25, 0.95)
        box(PT, *sorted((s * 3.42, s * 4.28)), 9.0, 9.1, 0.18, 1.02)
        lathe(PT, s * 3.85, 0.6, 9.1, [(0.0, 0.14), (0.12, 0.3), (0.4, 0.4), (0.7, 0.33), (0.95, 0.12), (1.0, 0.0)], seg=8)
        box(PT, *sorted((s * 2.3, s * 2.9)), 8.2, 9.0, 0.25, 0.85)
        box(PT, *sorted((s * 2.24, s * 2.96)), 9.0, 9.1, 0.2, 0.9)
        lathe(PT, s * 2.6, 0.55, 9.1, [(0.0, 0.24), (1.3, 0.07), (1.34, 0.0)], seg=4)
        ball(PT, s * 2.6, 10.52, 0.55, 0.1, seg=5)
        kit.statue(s * 1.55, 8.5, 0.5, 1.75)                              # angeli ai lati dello stemma
        ball(PT, s * 1.1, 8.75, 0.5, 0.3, seg=6)                          # volute
        ball(PT, s * 0.85, 10.35, 0.45, 0.16, seg=5)
    box(PT, -2.15, 2.15, 6.0, 6.3, 0.0, 0.32)
    box(PT, -2.15, 2.15, 6.3, 8.05, 0.0, 0.3)
    box(PT, -2.05, 2.05, 8.05, 8.2, 0.0, 0.5)
    box(PT, -1.9, 1.9, 8.2, 8.5, 0.1, 0.8)
    kit.disc(PT, 0.0, 7.1, 0.5, 0.3, 0.42, seg=12)                          # cartiglio sopra la porta
    arch_band(PT, 0.0, 7.1, 0.68, 0.68, 0.1, 0.3, 0.46, n=12, t0=0.0, t1=2 * math.pi)
    for s in (-1, 1):
        ball(PT, s * 1.0, 7.1, 0.34, 0.2, seg=5)
    prism(PT, [(-0.85, 10.4), (-0.95, 9.3), (-0.6, 8.75), (0.0, 8.5), (0.6, 8.75), (0.95, 9.3), (0.85, 10.4)], 0.3, 0.55)   # scudo
    prism(C, [(-0.6, 10.2), (-0.68, 9.35), (-0.4, 8.95), (0.0, 8.78), (0.4, 8.95), (0.68, 9.35), (0.6, 10.2)], 0.55, 0.6)
    box(PT, -0.22, 0.22, 9.2, 9.9, 0.6, 0.66)                              # torre dello stemma
    box(PT, -0.7, 0.7, 10.4, 10.62, 0.3, 0.6)                              # corona
    for k in range(5):
        ball(PT, -0.56 + 0.28 * k, 10.72, 0.45, 0.1, seg=5)
    for s in (-1, 1):                                  # porta aperta: le due ante girate verso l'interno, a formelle
        box(DO, *sorted((s * 1.5, s * 1.6)), 0.18, 6.0, -2.5, -0.9)
        for i in range(2):
            for j in range(8):
                da = -2.42 + 0.78 * i
                box(DO, *sorted((s * 1.46, s * 1.5)), 0.4 + 0.69 * j, 0.96 + 0.69 * j, da, da + 0.64)

    # 5. Fianchi: monofore delle navatelle e della navata centrale
    for a, b in ((OTR_EN, OTR_FN), (OTR_FS, OTR_ES)):
        h = kit.set_frame(a, b)
        box(C, -h, h, 0.0, 0.7, 0.0, 0.1)
        for k in range(6):
            x = -h + 5.0 + (2 * h - 10.0) * k / 5
            monofora(x, 6.2, 8.0, 0.5)
            monofora(x, 15.0, 16.5, 0.45, -HN)
        box(PT, -h, h, Z_AL0 - 0.25, Z_AL0, 0.0, 0.12)
        box(PT, -h, h, Z_NAV - 0.25, Z_NAV, -HN, -HN + 0.12)

    # 6. Torre Campanaria: due ordini, arconi delle campane, mensole sotto il coronamento e vela in cima
    with alla_strada():
        TW = OTR_TORRE
        sol(True)
        _anello(C, TW, 0.25, 0.0, -0.8, 8.0, dentro=-4.3)
        _anello(C, TW, 0.0, 0.0, 8.0, 19.5, dentro=-4.3)
        _anello(C, TW, 0.3, 0.3, 19.5, 20.7, dentro=-0.4)
        _tappo("otr_basolato", poly_offset(TW, -0.3), [], 19.4, 19.7)
        sol(False)
        _anello(PT, TW, 0.2, 0.2, 8.0, 8.3, dentro=-0.5)
        _anello(PT, TW, 0.15, 0.15, 14.6, 14.85, dentro=-0.5)
        _anello(PT, TW, 0.38, 0.38, 20.7, 20.85, dentro=-0.48)
        for i in range(4):
            h = _lato(TW, i)
            n = 9
            for k in range(n):                             # mensole
                x = -h + 2 * h * (k + 0.5) / n
                wedge(PT, x - 0.14, x + 0.14, [(0.0, 18.9), (0.3, 19.5), (0.0, 19.5)])
            _finestra_arco(0.0, 10.4, 12.3, 1.05, 0.0, PT, BU)
            _finestra_arco(0.0, 15.8, 17.2, 0.7, 0.0, PT, BU)
            box(FE, -1.05, 1.05, 11.0, 11.06, 0.04, 0.08)
            lathe("otr_bronzo", 0.0, 0.25, 10.7, [(0.0, 0.5), (0.1, 0.46), (0.6, 0.3), (0.85, 0.2), (0.95, 0.0)], seg=8, squash=0.5)
            for x in (-h * 0.55, h * 0.55):
                box(BU, x - 0.08, x + 0.08, 4.0, 4.9, -0.02, 0.03)
        # vela: muro con due fornici sotto e uno sopra, sul lato verso la cattedrale
        h = _lato(TW, 0)
        sol(True)
        for x0, x1 in ((-2.6, -1.75), (-0.42, 0.42), (1.75, 2.6)):
            box(C, x0, x1, 19.7, 22.6, -1.5, -0.5)
        box(C, -2.6, 2.6, 22.6, 23.3, -1.5, -0.5)
        for x0, x1 in ((-1.5, -0.65), (0.65, 1.5)):
            box(C, x0, x1, 23.3, 25.2, -1.5, -0.5)
        sol(False)
        for xc in (-1.085, 1.085):
            arch_band(C, xc, 22.0, 0.665, 0.665, 0.0, -1.5, -0.5, n=1)
            prism(C, [(xc - 0.665, 22.0), (xc - 0.665, 22.6), (xc + 0.665, 22.6), (xc + 0.665, 22.0)] +
                  [(xc + 0.665 * math.cos(math.pi * j / 6), 22.0 + 0.6 * math.sin(math.pi * j / 6)) for j in range(1, 6)], -1.5, -0.5)
            tube(FE, (xc, 22.5, -1.0), (xc, 22.1, -1.0), 0.03, seg=4)
            lathe("otr_bronzo", xc, -1.0, 21.2, [(0.0, 0.4), (0.1, 0.36), (0.55, 0.24), (0.8, 0.16), (0.9, 0.0)], seg=8)
        prism(C, [(-0.65, 25.2), (-0.65, 25.9), (0.0, 26.5), (0.65, 25.9), (0.65, 25.2)] +
              [(0.65 * math.cos(math.pi * j / 6), 25.2 + 0.55 * math.sin(math.pi * j / 6)) for j in range(1, 6)], -1.5, -0.5)
        prism(C, [(-1.5, 25.2), (-1.5, 25.6), (-0.65, 25.9), (-0.65, 25.2)], -1.5, -0.5)
        prism(C, [(0.65, 25.2), (0.65, 25.9), (1.5, 25.6), (1.5, 25.2)], -1.5, -0.5)
        box(PT, -2.75, 2.75, 23.3, 23.42, -1.56, -0.44)
        lathe("otr_bronzo", 0.0, -1.0, 24.2, [(0.0, 0.34), (0.1, 0.3), (0.45, 0.2), (0.65, 0.13), (0.75, 0.0)], seg=8)

    # 7. Dettagli della facciata: scanalature e capitelli delle colonne, dentelli, formelle, rosone più ricco
    facciata()
    for s in (-1, 1):
        for xc in (2.72, 3.83):
            for k in range(10):                        # scanalature nei due terzi alti del fusto
                a = 2 * math.pi * k / 10
                x, d = s * xc + 0.262 * math.cos(a), 0.58 + 0.262 * math.sin(a)
                tube(PT, (x, 3.75, d), (x, 6.2, d), 0.036, 0.032, seg=3)
            lathe(PT, s * xc, 0.58, 3.5, [(0.0, 0.3), (0.06, 0.34), (0.16, 0.34), (0.22, 0.3)], seg=10)   # fascia a ghirlanda
            for k in range(8):                         # foglie del capitello
                a = 2 * math.pi * (k + 0.5) / 8
                ball(PT, s * xc + 0.33 * math.cos(a), 6.62, 0.58 + 0.33 * math.sin(a), 0.085, seg=4)
                ball(PT, s * xc + 0.29 * math.cos(a + 0.39), 6.45, 0.58 + 0.29 * math.sin(a + 0.39), 0.07, seg=4)
        for k in range(9):                             # dentelli sotto la cornice
            x = s * (2.3 + 0.24 * k)
            box(PT, x - 0.07, x + 0.07, 7.74, 7.9, 0.92, 1.03)
        kit.disc(PT, s * 3.275, 1.0, 0.3, 1.04, 1.09, seg=8)                 # rosetta sul piedistallo
        box(PT, *sorted((s * 2.5, s * 4.05)), 7.52, 7.84, 0.92, 0.95)        # specchiatura del fregio
        prism(PT, [(s * 1.95, 8.9), (s * 2.25, 9.9), (s * 2.0, 10.3), (s * 1.75, 9.6)][::s], 0.3, 0.36)   # ali degli angeli
        prism(PT, [(s * 1.15, 8.9), (s * 0.95, 9.8), (s * 1.15, 10.15), (s * 1.38, 9.6)][::s], 0.3, 0.36)
        box(PT, *sorted((s * 1.75, s * 1.9)), 0.18, 6.15, 0.38, 0.44)        # seconda battuta dello stipite
        arch_band(PT, s * 9.7, 9.6, 1.05, 1.05, 0.12, 0.0, 0.22, n=8)        # cappello delle monofore
        for sx in (-1, 1):
            wedge(PT, s * 9.7 + sx * 0.7 - 0.1, s * 9.7 + sx * 0.7 + 0.1, [(0.0, 7.1), (0.2, 7.46), (0.0, 7.46)])
        box(PT, *sorted((s * 6.42, s * 7.38)), 19.5, 19.6, -0.78, -0.02)     # cimasa dei piedistalli delle statue
    for k in range(15):
        box(PT, -1.82 + 0.26 * k - 0.07, -1.82 + 0.26 * k + 0.07, 7.9, 8.05, 0.3, 0.44)
    box(PT, -0.55, 0.55, 18.0, 18.9, 0.0, 0.08)        # lapide sopra il rosone
    box(C, -0.42, 0.42, 18.12, 18.78, 0.08, 0.1)
    for k in range(32):                                # perline sulla fascia esterna del rosone e rosette
        a = 2 * math.pi * k / 32
        ball(PT, RX + 2.95 * math.cos(a), RZ + 2.95 * math.sin(a), 0.3, 0.06, seg=4)
    for k in range(16):
        a = 2 * math.pi * k / 16
        am = a + math.pi / 16
        cx, cz = RX + 1.12 * math.cos(am), RZ + 1.12 * math.sin(am)
        arch_band(PT, cx, cz, 0.2, 0.2, 0.05, 0.03, 0.15, n=5, t0=am - math.pi / 2, t1=am + math.pi / 2)   # archetti interni
        kit.disc(PT, RX + 2.14 * math.cos(am), RZ + 2.14 * math.sin(am), 0.07, 0.03, 0.15, seg=6)           # bottone nei trafori
        ball(PT, RX + 1.82 * math.cos(a), RZ + 1.82 * math.sin(a), 0.2, 0.08, seg=4)                        # capitello del raggio
    import random
    rnd = random.Random(7)
    for _ in range(46):                                # buche pontaie sparse sul paramento
        x, z = rnd.uniform(-12.8, 12.8), rnd.uniform(1.5, 17.5)
        if abs(x) < 5.2 and z < 11.5 or math.hypot(x, z - RZ) < 3.5 or z > 10.0 - (abs(x) - HW) * 0.5 and abs(x) > 7.3 \
                or abs(abs(x) - 9.7) < 1.4 and 6.8 < z < 11.0:
            continue
        box(BU, x - 0.07, x + 0.07, z, z + 0.14, -0.02, 0.02)

    # 8. Fianchi: lesene e archetti pensili sotto le gronde (ricostruzione plausibile, i fianchi non si vedono nelle foto)
    def archetti(h, z0, z1, fd):
        n = max(1, int(round(2 * h / 0.95)))
        for k in range(n):
            x0, x1 = -h + 2 * h * k / n, -h + 2 * h * (k + 1) / n
            xm, r = (x0 + x1) / 2, (x1 - x0) * 0.33
            out = [(x0, z0), (xm - r, z0), (xm - r, z0 + 0.2)]
            out += [(xm + r * math.cos(math.pi * (1 - j / 4)), z0 + 0.2 + r * math.sin(math.pi * (1 - j / 4))) for j in (1, 2, 3)]
            out += [(xm + r, z0 + 0.2), (xm + r, z0), (x1, z0), (x1, z1), (x0, z1)]
            prism(PT, out, fd, fd + 0.14)

    for a, b in ((OTR_EN, OTR_FN), (OTR_FS, OTR_ES)):
        h = kit.set_frame(a, b)
        archetti(h, Z_AL0 - 0.95, Z_AL0 - 0.25, 0.0)
        archetti(h, Z_NAV - 0.95, Z_NAV - 0.25, -HN)
        for k in range(7):
            x = -h + 0.4 + (2 * h - 0.8) * k / 6
            box(C, x - 0.4, x + 0.4, 0.7, Z_AL0 - 0.95, 0.0, 0.16)
            box(C, x - 0.35, x + 0.35, Z_AL1 + 0.3, Z_NAV - 0.95, -HN, -HN + 0.14)

    # 9. Torre: porta, feritoie, buche sotto il coronamento, doccioni, croce sulla vela
    with alla_strada():
        for i in range(4):
            h = _lato(TW, i)
            for k in range(7):
                x = -h + 2 * h * (k + 0.5) / 7
                box(BU, x - 0.09, x + 0.09, 18.2, 18.4, -0.02, 0.03)
            for x in (-h + 0.25, h - 0.25):
                box(PT, x - 0.05, x + 0.05, 19.0, 19.15, 0.0, 0.75)
            box(BU, -0.12, 0.12, 6.0, 7.0, 0.04, 0.08)
            box(PT, -0.3, 0.3, 5.85, 6.0, 0.03, 0.12)
        h = _lato(TW, 3)
        _portone(0.0, 0.8, 2.9, 0.22, True, PT, DO)
        h = _lato(TW, 0)
        box(FE, -0.03, 0.03, 26.5, 27.6, -1.03, -0.97)
        box(FE, -0.3, 0.3, 27.15, 27.21, -1.03, -0.97)

    # 11. Interno: finestre viste da dentro, arcate su colonne, arco trionfale, presbiterio, banchi
    OS, OR, RO2, CRM, TS = "otr_osso", "otr_oro", "otr_rosso", "otr_crema", "otr_teschi"
    for a, b in ((OTR_EN, OTR_FN), (OTR_FS, OTR_ES)):
        h = kit.set_frame(a, b)
        for k in range(6):
            x = -h + 5.0 + (2 * h - 10.0) * k / 5
            box(LU, x - 0.5, x + 0.5, 6.2, 8.0, -0.93, -0.9)
            half_disc(LU, x, 8.0, 0.5, -0.93, -0.9, seg=8)
    facciata()
    kit.disc(LU, 0.0, 14.3, 2.45, -0.98, -0.95, seg=24)
    arch_band(IN, 0.0, 14.3, 2.75, 2.75, 0.3, -1.05, -0.95, n=24, t0=0.0, t1=2 * math.pi)
    for k in range(8):
        a = math.pi * k / 8
        prism(IN, [(-2.45 * math.cos(a) - 0.04 * math.sin(a), 14.3 - 2.45 * math.sin(a) + 0.04 * math.cos(a)),
                   (-2.45 * math.cos(a) + 0.04 * math.sin(a), 14.3 - 2.45 * math.sin(a) - 0.04 * math.cos(a)),
                   (2.45 * math.cos(a) + 0.04 * math.sin(a), 14.3 + 2.45 * math.sin(a) - 0.04 * math.cos(a)),
                   (2.45 * math.cos(a) - 0.04 * math.sin(a), 14.3 + 2.45 * math.sin(a) + 0.04 * math.cos(a))], -1.0, -0.98)
    for s in (-1, 1):
        for k in range(6):
            dd = -5.0 - 8.2 * k
            box(LU, *sorted((s * (HN - 0.83), s * (HN - 0.8))), 15.0, 16.6, dd - 0.45, dd + 0.45)
        box(LU, *sorted((s * 9.08, s * 10.32)), 7.6, 10.2, -0.98, -0.95)
    NB, ZS = 8, 6.3
    for s in (-1, 1):
        h = rif(s * (HN - 0.4), D_IN, s * (HN - 0.4), -38.5)
        bay = 2 * h / NB
        sol(True)
        for k in range(NB):
            x0, x1 = -h + bay * k, -h + bay * (k + 1)
            xm, r = (x0 + x1) / 2, bay / 2 - 0.45
            out = [(x0, ZS), (xm - r, ZS)] + [(xm - r * math.cos(math.pi * j / 8), ZS + r * math.sin(math.pi * j / 8)) for j in range(1, 8)]
            prism(IN, out + [(xm + r, ZS), (x1, ZS), (x1, 8.6), (x0, 8.6)], -0.4, 0.4)
            sol(False)
            for da, db in ((-0.46, -0.4), (0.4, 0.46)):   # ghiera in rilievo sulle due facce
                arch_band(MA, xm, ZS, r + 0.3, r + 0.3, 0.14, da, db, n=8)
            sol(True)
            if k:
                box(MA, x0 - 0.56, x0 + 0.56, ZP, ZP + 0.12, -0.56, 0.56)
                lathe("otr_colonna", x0, 0.0, ZP, [(0.0, 0.5), (0.2, 0.5), (0.26, 0.42), (0.36, 0.36), (4.72, 0.31), (4.8, 0.36)], seg=10)
                lathe(IN, x0, 0.0, ZP, [(4.8, 0.34), (4.95, 0.36), (5.2, 0.5), (5.3, 0.57), (5.42, 0.57)], seg=8)
                box(IN, x0 - 0.5, x0 + 0.5, ZP + 5.42, ZS, -0.45, 0.45)
        box(IN, -h, -h + 0.45, ZP, ZS, -0.4, 0.4)
        box(IN, h - 0.45, h, ZP, ZS, -0.4, 0.4)
        sol(False)
        for k in range(1, NB):                         # foglie dei capitelli
            x0 = -h + bay * k
            for j in range(8):
                a = 2 * math.pi * j / 8
                ball(IN, x0 + 0.5 * math.cos(a), ZP + 5.12, 0.5 * math.sin(a), 0.11, seg=4)
    facciata()
    sol(True)
    AT = [(-HN + 0.8, ZP), (-5.0, ZP), (-5.0, 9.5)] + [(-5.0 * math.cos(math.pi * j / 12), 9.5 + 5.0 * math.sin(math.pi * j / 12)) for j in range(1, 12)]
    prism(IN, AT + [(5.0, 9.5), (5.0, ZP), (HN - 0.8, ZP), (HN - 0.8, 17.45), (-HN + 0.8, 17.45)], -39.0, -38.2)
    box(MA, -5.0, 5.0, ZP, ZP + 0.2, -40.0, -39.0)     # gradini e piano del presbiterio
    box(MA, -5.0, 5.0, ZP, ZP + 0.4, -40.6, -40.0)
    box(MA, -HN + 0.8, HN - 0.8, ZP, ZP + 0.6, D_FO, -40.6)
    box(MA, -1.5, 1.5, ZP + 0.6, ZP + 1.65, -46.0, -45.0)                # altare
    sol(False)
    box(MA, -1.7, 1.7, ZP + 1.65, ZP + 1.75, -46.1, -44.9)
    box("otr_rosa", -1.2, 1.2, ZP + 0.8, ZP + 1.5, -45.0, -44.97)
    box(LE, -0.05, 0.05, ZP + 1.75, ZP + 3.3, -45.55, -45.45)            # crocifisso
    box(LE, -0.45, 0.45, ZP + 2.75, ZP + 2.85, -45.55, -45.45)
    box(CRM, -4.4, 4.4, ZP + 0.6, 5.2, D_FO + 0.05, D_FO + 0.09)         # arcone dell'abside (accennato) e finestra
    half_disc(CRM, 0.0, 5.2, 4.4, D_FO + 0.05, D_FO + 0.09, seg=14)
    arch_band(MA, 0.0, 5.2, 4.8, 4.8, 0.4, D_FO + 0.05, D_FO + 0.22, n=14)
    for s in (-1, 1):
        box(MA, *sorted((s * 4.4, s * 4.8)), ZP + 0.6, 5.2, D_FO + 0.05, D_FO + 0.22)
    box(LU, -0.5, 0.5, 10.5, 12.3, D_FO + 0.05, D_FO + 0.08)
    half_disc(LU, 0.0, 12.3, 0.5, D_FO + 0.05, D_FO + 0.08, seg=8)
    for k in range(22):                                # banchi
        dd = -5.0 - 1.45 * k
        for s in (-1, 1):
            sol(True)
            box(LE, *sorted((s * 1.3, s * 5.3)), ZP + 0.4, ZP + 0.45, dd - 0.2, dd + 0.2)
            sol(False)
            box(LE, *sorted((s * 1.3, s * 5.3)), ZP + 0.55, ZP + 0.92, dd + 0.2, dd + 0.24)
            for xe in (1.3, 5.26):
                box(LE, *sorted((s * xe, s * (xe + 0.04))), ZP, ZP + 0.92, dd - 0.22, dd + 0.24)
    # arco trionfale di marmo, secondo soffitto sul presbiterio, coro, cattedra, cero, pulpito e statua (generici)
    CO = "otr_coro"
    for s in (-1, 1):
        box(MA, *sorted((s * 5.0, s * 5.7)), ZP, 9.2, -38.2, -38.02)
        box(MA, *sorted((s * 4.9, s * 5.8)), 9.2, 9.5, -38.2, -37.95)
        box(MA, *sorted((s * 4.9, s * 5.8)), ZP, ZP + 0.5, -38.2, -37.95)
    arch_band(MA, 0.0, 9.5, 5.7, 5.7, 0.7, -38.2, -38.05, n=12)
    arch_band(MA, 0.0, 9.5, 5.85, 5.85, 0.15, -38.2, -37.96, n=12)
    box("otr_soffitto", -HN + 0.8, HN - 0.8, 15.2, 15.3, D_FO, -39.0)
    sol(True)
    box(CO, -5.6, 5.6, ZP + 0.6, ZP + 2.3, D_FO + 0.1, D_FO + 0.45)       # coro di legno scuro contro il fondo
    box(CO, -5.6, 5.6, ZP + 0.6, ZP + 1.05, D_FO + 0.45, D_FO + 0.95)
    sol(False)
    box(CO, -5.7, 5.7, ZP + 2.3, ZP + 2.42, D_FO + 0.1, D_FO + 0.55)
    for k in range(15):
        x = -5.6 + 0.8 * k
        box(CO, x - 0.04, x + 0.04, ZP + 1.05, ZP + 1.5, D_FO + 0.45, D_FO + 0.9)
    box(CO, -0.5, 0.5, ZP + 0.6, ZP + 3.0, D_FO + 0.45, D_FO + 0.6)       # cattedra
    half_disc(CO, 0.0, ZP + 3.0, 0.5, D_FO + 0.45, D_FO + 0.6, seg=8)
    box("otr_broccato", -0.35, 0.35, ZP + 1.2, ZP + 2.7, D_FO + 0.6, D_FO + 0.63)
    lathe(OR, -2.6, -40.3, ZP + 0.4, [(0.0, 0.2), (0.08, 0.2), (0.15, 0.06), (0.7, 0.08), (0.78, 0.04), (1.3, 0.05), (1.38, 0.11)], seg=6)
    tube(CRM, (-2.6, ZP + 1.78, -40.3), (-2.6, ZP + 2.7, -40.3), 0.04, seg=5)                 # cero pasquale
    lathe(MA, 5.25, -37.5, ZP, [(0.0, 0.3), (0.1, 0.3), (0.18, 0.16), (2.3, 0.14), (2.42, 0.2)], seg=8)
    lathe(OR, 5.25, -37.5, 2.6, [(0.0, 0.16), (0.5, 0.72), (0.62, 0.8), (0.7, 0.74), (1.55, 0.74), (1.62, 0.82), (1.7, 0.82)], seg=6)
    lathe(OR, 5.25, -37.5, 5.6, [(0.0, 0.85), (0.12, 0.85), (0.3, 0.3), (0.4, 0.0)], seg=6)     # pulpito dorato col baldacchino
    box(OR, 5.75, 6.06, 3.2, 5.7, -38.0, -37.0)        # schienale che lo lega al pilastro
    box(MA, -5.75, -5.05, ZP, ZP + 1.0, -37.75, -37.05)
    kit.statue(-5.4, ZP + 1.0, -37.4, 1.6)
    for s in (-1, 1):                                  # acquasantiere all'ingresso
        lathe(MA, s * 3.0, -2.2, ZP, [(0.0, 0.22), (0.08, 0.22), (0.14, 0.08), (0.8, 0.07), (0.9, 0.3), (1.0, 0.33)], seg=8)

    # 12. Cappella dei Martiri in fondo alla navatella destra: marmi, sette teche piene di teschi e ossa con le ante
    #     color crema aperte, lapidi ad arco (senza testo), stemma con l'aquila, altare con la Madonna dorata
    import random
    rnd = random.Random(1480)
    GR, BR = "otr_bardiglio", "otr_broccato"
    CX0 = HN
    kit.set_frame(OTR_ES, OTR_FS)                      # il fianco sud è obliquo: filo interno vero del muro, in pianta
    W_FO, W_CD = kit.P(0.0, 0, 0.93)[:2], kit.P(10.0, 0, 0.93)[:2]
    facciata()

    def loc(q):                                        # coordinate (x, d) nel riferimento corrente di un punto in pianta
        cx, cy, ux, uy, nx, ny = kit.frame
        return ((q[0] - cx) * ux + (q[1] - cy) * uy, (q[0] - cx) * nx + (q[1] - cy) * ny)

    (xa_, da_), (xb_, db_) = loc(W_FO), loc(W_CD)
    CX1 = min(xa_ + (xb_ - xa_) * (dq - da_) / (db_ - da_) for dq in (D_FO, -45.0))
    # pianta a ottagono (dalla foto della volta): sette lati con le teche e uno con l'arco d'ingresso
    CM = (CX0 + CX1) / 2
    AP = (CX1 - CX0) / 2 - 0.08                        # apotema
    DC = D_FO + 0.15 + AP                              # centro; il lato di fondo è a D_FO + 0.15
    CD, FDT = DC + AP, DC - AP                         # lato d'ingresso e lato di fondo
    CR = 0.95

    def ott(ap, mondo=True):
        r = ap / math.cos(math.pi / 8)
        v = [(CM + r * math.cos(math.pi / 8 + math.pi / 4 * k), DC + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
        return [kit.P(x, 0, d)[:2] for x, d in v] if mondo else v

    O = ott(AP, False)                                 # O[1]-O[2] è il lato d'ingresso (verso la facciata)
    Z_CAP = 9.25
    sol(True)
    U = [(CX0, CD), (CX0, D_FO), (CX1 + 0.3, D_FO), (CX1 + 0.3, CD)] + [O[k % 8] for k in (1, 0, 7, 6, 5, 4, 3, 2)]
    kit.slab(MA, [kit.P(x, 0, d)[:2] for x, d in U], ZP, Z_CAP + 1.05)   # pieno di marmo tra l'ottagono e i muri
    AC = [(CX0, ZP), (CM - CR, ZP), (CM - CR, 3.6)] + [(CM - CR * math.cos(math.pi * j / 8), 3.6 + CR * math.sin(math.pi * j / 8)) for j in range(1, 8)]
    prism(MA, AC + [(CM + CR, 3.6), (CM + CR, ZP), (CX1 + 0.3, ZP), (CX1 + 0.3, 10.9), (CX0, 13.7)], CD, CD + 0.4)
    sol(False)
    # arco d'ingresso dorato verso la navatella: colonne, trabeazione e stemma (forme semplici), balaustra ai lati
    DE = CD + 0.4
    arch_band(OR, CM, 3.6, CR + 0.28, CR + 0.28, 0.28, DE, DE + 0.12, n=10)
    for sgn in (-1, 1):
        box(OR, *sorted((CM + sgn * CR, CM + sgn * (CR + 0.28))), ZP, 3.6, DE, DE + 0.12)
        box(OR, CM + sgn * 1.5 - 0.3, CM + sgn * 1.5 + 0.3, ZP, 1.1, DE, DE + 0.6)
        lathe(OR, CM + sgn * 1.5, DE + 0.3, 1.1, [(0.0, 0.26), (0.12, 0.26), (0.2, 0.2), (1.3, 0.21), (1.36, 0.17), (3.3, 0.15),
                                                  (3.4, 0.2), (3.7, 0.27), (3.8, 0.3)], seg=8)
        lathe(OR, CM + sgn * 1.5, DE + 0.3, 5.5, [(0.0, 0.22), (0.2, 0.28), (0.45, 0.14), (0.6, 0.2), (0.75, 0.0)], seg=6)
        box(OR, *sorted((CM + sgn * 0.5, CM + sgn * (CR + 0.02))), ZP, ZP + 0.95, DE + 0.02, DE + 0.14)   # balaustra
    box(OR, CM - 1.9, CM + 1.9, 4.9, 5.25, DE, DE + 0.65)
    box(OR, CM - 2.0, CM + 2.0, 5.25, 5.5, DE, DE + 0.75)
    prism(OR, [(CM - 0.4, 5.5), (CM + 0.4, 5.5), (CM + 0.45, 6.2), (CM, 6.75), (CM - 0.45, 6.2)], DE, DE + 0.2)
    prism(BR, [(CM - 0.26, 5.65), (CM + 0.26, 5.65), (CM + 0.28, 6.15), (CM, 6.45), (CM - 0.28, 6.15)], DE + 0.2, DE + 0.22)
    # pavimento di marmo a ottagoni, tamburo con le finestre, volta a gradoni e lanterna
    _tappo(MA, ott(AP + 0.03), [], ZP, ZP + 0.03)
    _tappo(GR, ott(1.75), [ott(1.45)], ZP + 0.03, ZP + 0.04)
    _tappo("otr_rosa", ott(0.75), [], ZP + 0.03, ZP + 0.04)
    _tappo(IN, ott(AP + 0.3), [ott(AP * 0.74)], Z_CAP + 1.05, Z_CAP + 1.2)
    _tappo(IN, ott(AP * 0.74 + 0.2), [ott(AP * 0.5)], Z_CAP + 1.2, Z_CAP + 1.35)
    _tappo(IN, ott(AP * 0.5 + 0.2), [ott(AP * 0.3)], Z_CAP + 1.35, Z_CAP + 1.5)
    _tappo(OR, ott(AP * 0.3 + 0.06), [ott(AP * 0.3)], Z_CAP + 1.3, Z_CAP + 1.36)
    _tappo(LU, ott(AP * 0.3 + 0.1), [], Z_CAP + 1.5, Z_CAP + 1.55)

    def teschio(x, z, d, k=1.0):
        """teschio: calotta tonda, mascellare che si stringe in basso, orbite rotonde, naso e fila dei denti."""
        lathe(OS, x, d - 0.012 * k, z + 0.035 * k, [(0.0, 0.055), (0.035, 0.092), (0.09, 0.106), (0.15, 0.094), (0.19, 0.055),
                                                    (0.205, 0.0)], k, 6, 1.12)
        prism(OS, [(x - 0.046 * k, z), (x + 0.046 * k, z), (x + 0.07 * k, z + 0.1 * k), (x - 0.07 * k, z + 0.1 * k)], d + 0.01 * k, d + 0.108 * k)
        for sx in (-0.04, 0.04):
            kit.disc(BU, x + sx * k, z + 0.12 * k, 0.027 * k, d + 0.07 * k, d + 0.114 * k, seg=6)
        prism(BU, [(x, z + 0.094 * k), (x - 0.016 * k, z + 0.052 * k), (x + 0.016 * k, z + 0.052 * k)], d + 0.09 * k, d + 0.113 * k)
        box(BU, x - 0.04 * k, x + 0.04 * k, z + 0.02 * k, z + 0.031 * k, d + 0.09 * k, d + 0.112 * k)

    def teca(xc, w, fd, z0=1.45, z1=5.6, salta=0.0):
        """teca a muro: cornice di legno rosso, fondo fitto di teschi e ossa, teschi veri ammucchiati fino in cima e
        ante color crema aperte ai lati. salta = altezza sotto la quale non mette i teschi (coperti dall'altare)."""
        box(TS, xc - w / 2, xc + w / 2, z0, z1, fd, fd + 0.04)
        for xa, xb in ((xc - w / 2 - 0.09, xc - w / 2), (xc + w / 2, xc + w / 2 + 0.09)):
            box(RO2, xa, xb, z0 - 0.09, z1 + 0.09, fd, fd + 0.3)
        box(RO2, xc - w / 2, xc + w / 2, z0 - 0.09, z0, fd, fd + 0.3)
        box(RO2, xc - w / 2, xc + w / 2, z1, z1 + 0.09, fd, fd + 0.3)
        n = max(2, int(w / 0.27))
        righe = int((z1 - z0) / 0.285)
        for j in range(righe):
            zr = z0 + 0.01 + (z1 - z0 - 0.3) * j / (righe - 1)
            if zr < salta:
                continue
            m = n - (j % 2)
            for i in range(m):
                x = xc - w / 2 + w * (i + 0.5 + 0.5 * (j % 2)) / n + rnd.uniform(-0.025, 0.025)
                k = rnd.uniform(0.86, 1.06)
                teschio(x, zr + rnd.uniform(-0.02, 0.02), fd + 0.06 + rnd.uniform(0.0, 0.07), k)
                a = rnd.uniform(0.0, math.pi)              # un osso lungo di traverso sotto ogni teschio
                xo, zo = x + rnd.uniform(-0.08, 0.08), zr - 0.03
                dx, dz = 0.15 * math.cos(a), 0.06 * math.sin(a)
                xa, xb = max(xc - w / 2 + 0.02, xo - dx), min(xc + w / 2 - 0.02, xo + dx)
                pa, pb = (xa, max(z0 + 0.03, zo - dz), fd + 0.07), (xb, max(z0 + 0.04, zo + dz), fd + 0.09)
                tube(OS, pa, pb, 0.019, seg=4)
                for e0, e1 in ((pa, pb), (pb, pa)):        # teste dell'osso
                    tube(OS, e0, tuple(u + (v - u) * 0.12 for u, v in zip(e0, e1)), 0.034, 0.024, seg=4)
        for sgn in (-1, 1):                            # ante aperte, girate in fuori
            xa = xc + sgn * (w / 2 + 0.09)
            kit.slab(CRM, [kit.P(xa, 0, fd + 0.3)[:2], kit.P(xa + sgn * 0.4, 0, fd + 0.14)[:2],
                           kit.P(xa + sgn * 0.385, 0, fd + 0.1)[:2], kit.P(xa - sgn * 0.015, 0, fd + 0.26)[:2]], z0 - 0.09, z1 + 0.09)

    def lapide(c, fd):
        """lapide ad arco sopra la teca: le righe sono solo un segno, senza testo."""
        box("otr_rosa", c - 0.9, c + 0.9, 6.0, 7.75, fd, fd + 0.03)
        arch_band(MA, c, 6.6, 0.8, 0.8, 0.14, fd, fd + 0.13, n=8)
        box(MA, c - 0.8, c + 0.8, 6.46, 6.6, fd, fd + 0.13)
        half_disc(CRM, c, 6.6, 0.66, fd, fd + 0.06, seg=8)
        for sx in (-1, 1):
            kit.disc(MA, c + sx * 0.72, 7.5, 0.11, fd + 0.03, fd + 0.07, seg=8)
            kit.disc("otr_rosa", c + sx * 0.72, 7.5, 0.05, fd + 0.07, fd + 0.08, seg=6)
        for j in range(4):
            hw = 0.5 - 0.1 * j
            box(GR, c - hw, c + hw, 6.68 + 0.12 * j, 6.71 + 0.12 * j, fd + 0.06, fd + 0.068)

    def parasta(c, fd):
        box(MA, c - 0.17, c + 0.17, 5.9, 7.6, fd, fd + 0.12)
        for j in (-1, 0, 1):
            box(GR, c + 0.09 * j - 0.018, c + 0.09 * j + 0.018, 6.05, 7.45, fd + 0.12, fd + 0.126)
        box(MA, c - 0.24, c + 0.24, 7.6, 7.9, fd, fd + 0.2)
        for sx in (-1, 1):
            kit.disc(MA, c + sx * 0.2, 7.76, 0.085, fd + 0.2, fd + 0.25, seg=8)
            kit.disc(GR, c + sx * 0.2, 7.76, 0.035, fd + 0.25, fd + 0.26, seg=6)
        box(MA, c - 0.2, c + 0.2, 5.9, 6.02, fd, fd + 0.16)

    def parete(xa, xb, fd, centri, w, mezzo=None):
        """un lato della cappella: zoccolo, teche, lapidi e paraste nella fascia alta, trabeazione e fascia grigia."""
        box(MA, xa, xb, ZP, 1.1, fd, fd + 0.08)
        box(GR, xa, xb, ZP, ZP + 0.3, fd + 0.08, fd + 0.1)
        for q in range(int((xb - xa) / 1.3)):
            xq = xa + (xb - xa) * (q + 0.5) / int((xb - xa) / 1.3)
            box("otr_rosa", xq - 0.45, xq + 0.45, ZP + 0.42, 1.0, fd + 0.08, fd + 0.095)
        box(MA, xa, xb, 1.1, 1.24, fd, fd + 0.16)
        box(MA, xa, xb, 5.76, 5.9, fd, fd + 0.16)
        box(MA, xa, xb, 7.9, 8.2, fd, fd + 0.22)
        box(GR, xa, xb, 8.2, 9.0, fd, fd + 0.05)
        box(MA, xa, xb, 9.0, 9.25, fd, fd + 0.28)
        box(IN, xa, xb, 9.25, 10.3, fd, fd + 0.02)
        for c in centri:
            if c == mezzo:
                teca(c, w, fd, salta=3.0)
            else:
                teca(c, w, fd)
                lapide(c, fd)
        for a, b in zip(centri, centri[1:]):
            parasta((a + b) / 2, fd)

    centro = kit.P(CM, 0, DC)[:2]
    OW = ott(AP)
    for k in range(8):
        if k == 1:
            continue
        a, b = OW[k], OW[(k + 1) % 8]
        h = kit.set_frame(a, b)
        if loc(centro)[1] < 0:                         # il davanti deve guardare dentro la cappella
            h = kit.set_frame(b, a)
        parete(-h, h, 0.0, [0.0], 1.0, mezzo=0.0 if k == 5 else None)
        for sgn in (-1, 1):
            parasta(sgn * (h - 0.2), 0.0)
        box(LU, -0.5, 0.5, Z_CAP + 0.2, Z_CAP + 0.85, 0.0, 0.03)          # finestre del tamburo
        half_disc(LU, 0.0, Z_CAP + 0.85, 0.5, 0.0, 0.03, seg=6)
    facciata()
    # stemma con l'aquila sopra la teca di mezzo (forme semplici, senza i particolari araldici)
    prism(OR, [(CM - 0.3, 7.0), (CM + 0.3, 7.0), (CM + 0.32, 6.55), (CM, 6.15), (CM - 0.32, 6.55)], FDT, FDT + 0.16)
    prism(BR, [(CM - 0.21, 6.92), (CM + 0.21, 6.92), (CM + 0.22, 6.58), (CM, 6.3), (CM - 0.22, 6.58)], FDT + 0.16, FDT + 0.18)
    box(OR, CM - 0.02, CM + 0.02, 6.4, 6.9, FDT + 0.18, FDT + 0.19)
    box(OR, CM - 0.18, CM + 0.18, 6.68, 6.72, FDT + 0.18, FDT + 0.19)
    for sgn in (-1, 1):
        for j in range(5):                             # penne delle ali, a ventaglio
            a = math.radians(8 + 24 * j)
            x0, z0 = CM + sgn * 0.3, 6.62 + 0.07 * j
            x1, z1 = x0 + sgn * (0.52 + 0.05 * j) * math.cos(a), z0 + (0.52 + 0.05 * j) * math.sin(a)
            nx_, nz_ = -math.sin(a) * 0.055, math.cos(a) * 0.055
            prism(OR, [(x0 + sgn * nx_, z0 - nz_), (x1, z1), (x0 - sgn * nx_, z0 + nz_)][::sgn], FDT, FDT + 0.07 + 0.012 * j)
        prism(OR, [(CM + sgn * 0.08, 6.2), (CM + sgn * 0.3, 5.98), (CM + sgn * 0.12, 6.0)][::sgn], FDT, FDT + 0.08)   # coda
        tube(OR, (CM + sgn * 0.2, 6.3, FDT + 0.08), (CM + sgn * 0.42, 6.12, FDT + 0.1), 0.035, 0.02, seg=4)          # zampe
    lathe(OR, CM, FDT + 0.1, 7.0, [(0.0, 0.1), (0.1, 0.085), (0.2, 0.1), (0.28, 0.07), (0.33, 0.0)], seg=6, squash=0.7)   # collo e testa
    tube(OR, (CM, 7.24, FDT + 0.15), (CM + 0.12, 7.2, FDT + 0.2), 0.035, 0.0, seg=4)                                      # becco
    lathe(OR, CM, FDT + 0.1, 7.36, [(0.0, 0.11), (0.05, 0.12), (0.16, 0.15), (0.17, 0.13)], seg=8, squash=0.7)            # corona
    for j in range(5):
        ball(OR, CM + 0.13 * math.cos(math.pi * j / 4), 7.56, FDT + 0.1 + 0.07 * math.sin(math.pi * j / 4), 0.028, seg=4)
    # altare: gradino di legno, mensa di marmo con specchiature rosse e volute, tovaglia, tempietto
    DA = FDT + 0.75
    sol(True)
    box(LE, CM - 2.0, CM + 2.0, ZP, ZP + 0.14, DA + 0.8, DA + 1.7)
    box(MA, CM - 1.4, CM + 1.4, ZP, 1.26, DA, DA + 0.8)
    sol(False)
    box(MA, CM - 1.62, CM + 1.62, 1.26, 1.4, DA - 0.05, DA + 0.88)
    box(CRM, CM - 1.64, CM + 1.64, 1.4, 1.415, DA - 0.05, DA + 0.9)       # tovaglia con la balza davanti
    box(CRM, CM - 1.64, CM + 1.64, 1.22, 1.4, DA + 0.88, DA + 0.895)
    box(MA, CM - 1.45, CM + 1.45, ZP, ZP + 0.22, DA + 0.8, DA + 0.86)
    for xa in (-0.9, 0.0, 0.9):
        box(BR, CM + xa - 0.36, CM + xa + 0.36, 0.48, 1.1, DA + 0.8, DA + 0.83)
        arch_band(MA, CM + xa, 0.79, 0.2, 0.2, 0.035, DA + 0.83, DA + 0.85, n=10, t0=0.0, t1=2 * math.pi)
        kit.disc(OR, CM + xa, 0.79, 0.07, DA + 0.83, DA + 0.86, seg=8)
    for xa in (-0.45, 0.45):
        box(MA, CM + xa - 0.07, CM + xa + 0.07, ZP + 0.22, 1.22, DA + 0.8, DA + 0.87)
    for sgn in (-1, 1):                                # mensole a voluta ai lati
        kit.disc(MA, CM + sgn * 1.52, 1.04, 0.2, DA + 0.2, DA + 0.62, seg=10)
        kit.disc(MA, CM + sgn * 1.47, 0.66, 0.13, DA + 0.25, DA + 0.57, seg=8)
        kit.disc(GR, CM + sgn * 1.52, 1.04, 0.08, DA + 0.62, DA + 0.63, seg=8)
        box(MA, *sorted((CM + sgn * 1.4, CM + sgn * 1.5)), 0.5, 1.0, DA + 0.25, DA + 0.57)
    box(MA, CM - 0.42, CM + 0.42, 1.415, 2.25, DA + 0.05, DA + 0.6)       # tempietto sotto la statua
    for sgn in (-1, 1):
        lathe(MA, CM + sgn * 0.34, DA + 0.62, 1.415, [(0.0, 0.06), (0.05, 0.06), (0.08, 0.04), (0.7, 0.035), (0.76, 0.06), (0.82, 0.06)], seg=6)
    box(BR, CM - 0.2, CM + 0.2, 1.5, 2.0, DA + 0.6, DA + 0.62)
    half_disc(BR, CM, 2.0, 0.2, DA + 0.6, DA + 0.62, seg=8)
    arch_band(OR, CM, 2.0, 0.24, 0.24, 0.04, DA + 0.6, DA + 0.64, n=8)
    box(OR, CM - 0.012, CM + 0.012, 1.62, 1.95, DA + 0.62, DA + 0.635)   # croce sulla porticina
    box(OR, CM - 0.09, CM + 0.09, 1.82, 1.845, DA + 0.62, DA + 0.635)
    prism(OR, [(CM - 0.5, 2.25), (CM + 0.5, 2.25), (CM, 2.5)], DA + 0.02, DA + 0.7)
    box(MA, CM - 0.5, CM + 0.5, 2.5, 2.6, DA - 0.02, DA + 0.7)
    # Madonna dorata seduta in trono, a mani giunte (dalla foto; forme semplici)
    ZM, DM = 2.6, DA + 0.3
    box(OR, CM - 0.36, CM + 0.36, ZM, ZM + 1.1, DM - 0.3, DM - 0.23)      # trono
    half_disc(OR, CM, ZM + 1.1, 0.36, DM - 0.3, DM - 0.23, seg=10)
    box(OR, CM - 0.38, CM + 0.38, ZM, ZM + 0.4, DM - 0.24, DM + 0.1)
    for sgn in (-1, 1):
        lathe(OR, CM + sgn * 0.36, DM - 0.26, ZM + 1.1, [(0.0, 0.05), (0.08, 0.06), (0.14, 0.0)], seg=6)
    lathe(OR, CM, DM + 0.08, ZM, [(0.0, 0.33), (0.05, 0.34), (0.3, 0.3), (0.42, 0.27), (0.5, 0.2), (0.54, 0.1)],
          seg=12, squash=0.85, folds=(8, 0.07, 0.42))                     # veste sulle gambe
    lathe(OR, CM, DM - 0.02, ZM, [(0.44, 0.2), (0.6, 0.19), (0.78, 0.215), (0.88, 0.2), (0.95, 0.11), (1.0, 0.065)],
          seg=10, squash=0.72)                                            # busto e spalle
    for sgn in (-1, 1):
        ball(OR, CM + sgn * 0.13, ZM + 0.45, DM + 0.26, 0.115, seg=6)     # ginocchia
        gom = (CM + sgn * 0.25, ZM + 0.62, DM + 0.1)
        tube(OR, (CM + sgn * 0.2, ZM + 0.87, DM - 0.02), gom, 0.065, 0.055, seg=6)
        tube(OR, gom, (CM + sgn * 0.02, ZM + 0.8, DM + 0.2), 0.05, 0.035, seg=6)
    box(OR, CM - 0.03, CM + 0.03, ZM + 0.76, ZM + 0.9, DM + 0.17, DM + 0.23)   # mani giunte
    lathe(OR, CM, DM, ZM, [(0.98, 0.06), (1.03, 0.085), (1.1, 0.095), (1.17, 0.085), (1.22, 0.045)], seg=8)     # testa
    box(OR, CM - 0.012, CM + 0.012, ZM + 1.07, ZM + 1.11, DM + 0.09, DM + 0.105)
    for sgn in (-1, 1):                                # occhi appena segnati
        box(BU, CM + sgn * 0.035 - 0.012, CM + sgn * 0.035 + 0.012, ZM + 1.115, ZM + 1.125, DM + 0.085, DM + 0.093)
    lathe(OR, CM, DM - 0.085, ZM, [(0.84, 0.23), (0.98, 0.15), (1.08, 0.12), (1.18, 0.115), (1.25, 0.07), (1.27, 0.0)],
          seg=10, squash=0.85, folds=(6, 0.05, 0.9))                      # velo
    lathe(OR, CM, DM - 0.02, ZM + 1.24, [(0.0, 0.075), (0.02, 0.085), (0.09, 0.105), (0.095, 0.09)], seg=8)   # corona
    for xa in (-1.35, -0.95, -0.62, 0.62, 0.95, 1.35):                    # candelieri torniti con le candele
        lathe(OR, CM + xa, DA + 0.3, 1.415, [(0.0, 0.15), (0.04, 0.15), (0.08, 0.07), (0.14, 0.1), (0.2, 0.045), (0.34, 0.03),
                                             (0.4, 0.075), (0.46, 0.03), (0.72, 0.028), (0.78, 0.065), (0.84, 0.028),
                                             (1.02, 0.03), (1.06, 0.085), (1.1, 0.09)], seg=8)
        hc = 1.3 - 0.35 * abs(xa)
        tube(CRM, (CM + xa, 2.515, DA + 0.3), (CM + xa, 2.515 + hc, DA + 0.3), 0.024, seg=6)
        tube(BU, (CM + xa, 2.515 + hc, DA + 0.3), (CM + xa, 2.545 + hc, DA + 0.3), 0.004, seg=3)
    for xa, zz, dd in ((-1.15, 1.415, 0.62), (-0.75, 1.415, 0.68), (0.75, 1.415, 0.68), (1.15, 1.415, 0.62),
                       (-1.75, ZP + 0.14, 1.1), (1.75, ZP + 0.14, 1.1)):  # vasi bianchi con le stelle di Natale
        lathe(MA, CM + xa, DA + dd, zz, [(0.0, 0.06), (0.03, 0.07), (0.15, 0.1), (0.18, 0.105), (0.19, 0.09)], seg=8)
        ball("otr_foglia", CM + xa, zz + 0.27, DA + dd, 0.1, seg=6)
        for q in range(6):
            a = 1.05 * q
            pf = (CM + xa + 0.17 * math.cos(a), zz + 0.3 + 0.05 * (q % 2), DA + dd + 0.17 * math.sin(a))
            tube("otr_foglia", (CM + xa, zz + 0.24, DA + dd), pf, 0.045, 0.008, seg=4)       # foglie
        for q in range(4):
            a = 0.5 + 1.57 * q
            cf = (CM + xa + 0.08 * math.cos(a), zz + 0.4, DA + dd + 0.08 * math.sin(a))
            for w in range(5):                         # brattee rosse a stella
                b = 1.257 * w + q
                tube("otr_fiore", cf, (cf[0] + 0.07 * math.cos(b), cf[1] - 0.015, cf[2] + 0.07 * math.sin(b)), 0.02, 0.003, seg=3)

    ob = kit.build("otranto_cattedrale")
    _collisioni_fine("otranto_cattedrale_collisioni")
    _posa_arredi()
    immagini = _pietre_texture("otranto_", 1163, {
        "otr_pietra": ("conci", 256, 12, 5, 0.07, 0.86, 0.05), "otr_portale": ("conci", 256, 6, 2, 0.03, 0.93, 0.05),
        "otr_tetto": ("conci", 256, 8, 4, 0.05, 0.86, 0.08), "otr_basolato": ("conci", 256, 7, 4, 0.07, 0.84, 0.08),
        "otr_intonaco": ("rumore", 256, 0.02, 0.003), "otr_marmo": ("rumore", 256, 0.05, 0.01),
        "otr_bardiglio": ("rumore", 256, 0.12, 0.03), "otr_broccato": ("rumore", 256, 0.12, 0.03)})
    immagini["otr_teschi"] = _otr_texture("otr_teschi", "otranto_teschi.png", "teschi")
    immagini["otr_mosaico"] = _otr_texture("otr_mosaico", "otranto_mosaico.png", "mosaico")
    immagini["otr_albero"] = _otr_albero("otr_albero", "otranto_albero.png")
    mi, uvl = ob.data.materials.find("otr_albero"), ob.data.uv_layers.active.data
    for pol in ob.data.polygons:                       # UV proprie: l'albero segue la navata, 12,8 m per ripetizione
        if pol.material_index == mi:
            for li in pol.loop_indices:
                co = ob.data.vertices[ob.data.loops[li].vertex_index].co
                xl = (co.x - FR[0]) * FR[2] + (co.y - FR[1]) * FR[3]
                dl = (co.x - FR[0]) * FR[4] + (co.y - FR[1]) * FR[5]
                uvl[li].uv = ((xl + 6.4) / 12.8, (-0.9 - dl) / 12.8)
    immagini["otr_soffitto"] = _otr_texture("otr_soffitto", "otranto_soffitto.png", "cassettoni")
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# ---- Lecce, Piazza Duomo: Duomo con la facciata nord, campanile, Episcopio, Seminario, palazzi dell'ingresso -------
LDU_DUOMO = [(7.2, 20.8), (2.8, 34.7), (3.6, 35.0), (0.9, 43.6), (7.4, 45.6), (7.0, 46.8), (23.9, 52.1), (24.3, 50.8),
             (29.1, 52.3), (25.0, 64.3), (34.1, 67.6), (30.7, 76.9), (33.6, 78.3), (34.6, 75.0), (45.1, 79.4), (47.7, 72.0),
             (46.1, 71.5), (49.4, 61.2), (43.6, 59.3), (45.2, 54.2), (51.0, 56.1), (53.3, 48.7), (59.4, 50.6), (63.0, 39.1),
             (57.1, 37.2), (59.2, 30.4), (52.9, 28.5), (54.3, 24.2), (39.6, 19.5), (38.9, 21.7), (28.1, 18.2), (22.1, 16.3),
             (21.5, 18.4), (10.5, 15.0), (8.6, 21.2)]
LDU_TORRE = [(25.0, 64.3), (34.1, 67.6), (30.7, 76.9), (21.6, 73.6)]
LDU_PIAZZA = [(25.0, 64.3), (21.6, 73.6), (20.4, 77.2), (18.2, 76.2), (10.9, 98.3), (-1.0, 95.1), (-3.5, 104.5), (-16.7, 99.9),
              (-14.5, 91.2), (-34.5, 86.1), (-33.0, 78.6), (-27.9, 61.2), (-22.7, 43.6), (-17.8, 16.8), (7.2, 20.8), (2.8, 34.7),
              (3.6, 35.0), (0.9, 43.6), (7.4, 45.6), (7.0, 46.8), (23.9, 52.1), (24.3, 50.8), (29.1, 52.3)]
LDU_SEMINARIO = [(-68.4, 25.0), (-42.2, 32.9), (-34.1, 35.4), (-35.3, 39.8), (-22.7, 43.6), (-27.9, 61.2), (-33.0, 78.6),
                 (-68.9, 69.1), (-75.9, 67.0), (-75.0, 64.0), (-84.4, 60.9), (-84.1, 60.1), (-75.3, 29.7), (-74.9, 28.4), (-69.8, 29.7)]
kit.COLORS.update({
    "ldu_pietra": (0.85, 0.77, 0.58), "ldu_chiara": (0.92, 0.86, 0.70), "ldu_bugnato": (0.79, 0.70, 0.52),
    "ldu_intonaco": (0.90, 0.80, 0.56), "ldu_tetto": (0.72, 0.50, 0.36), "ldu_buio": (0.08, 0.07, 0.07),
    "ldu_vetro": (0.14, 0.17, 0.21), "ldu_verde": (0.12, 0.20, 0.16), "ldu_porta": (0.22, 0.15, 0.10),
    "ldu_basolato": (0.63, 0.61, 0.57), "ldu_ferro": (0.10, 0.10, 0.11), "ldu_bronzo": (0.25, 0.38, 0.30),
    "ldu_orologio": (0.94, 0.93, 0.90), "ldu_maiolica": (0.55, 0.62, 0.50), "ldu_porta2": (0.31, 0.21, 0.14),
    "ldu_verde2": (0.09, 0.15, 0.12), "ldu_luce": (1.0, 0.86, 0.5), "ldu_fuga": (0.52, 0.45, 0.32),
    "ldu_guida": (0.71, 0.68, 0.62), "ldu_terrazzo": (0.80, 0.77, 0.70)})
LDU_GUIDA = ((-7.7, 96.5), (-5.4, 20.2))               # asse della guida chiara del lastricato (stimato dalle foto)
kit.TILE.update({"ldu_terrazzo": 6.0, "ldu_guida": 4.0, "ldu_pietra": 3.0, "ldu_bugnato": 2.4, "ldu_intonaco": 5.0, "ldu_tetto": 4.0, "ldu_basolato": 4.0,
                 "ldu_chiara": 3.0})


def lecce_duomo():
    C, K, BG, IN, TE, BU, V = "ldu_pietra", "ldu_chiara", "ldu_bugnato", "ldu_intonaco", "ldu_tetto", "ldu_buio", "ldu_vetro"
    VE, PO, BA, FE = "ldu_verde", "ldu_porta", "ldu_basolato", "ldu_ferro"
    TZ = "ldu_terrazzo"
    sol = _collisioni_inizio()
    sol(False)
    PC = (-3.0, 60.0)

    def fr(a, b, verso=PC):
        """riferimento lungo a-b col davanti (d > 0) verso il punto dato; rende la mezza lunghezza."""
        h = kit.set_frame(a, b)
        cx, cy, ux, uy, nx, ny = kit.frame
        if (verso[0] - cx) * nx + (verso[1] - cy) * ny < 0:
            h = kit.set_frame(b, a)
        return h

    def mondo():
        kit.frame = [0, 0, 1, 0, 0, -1]

    def balaustra(x0, x1, z, d0, d1, passo=0.5):
        box(K, x0, x1, z, z + 0.14, d0, d1)
        box(K, x0, x1, z + 0.86, z + 1.0, d0, d1)
        n = max(1, int((x1 - x0) / passo))
        dm = (d0 + d1) / 2
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            box(K, x - 0.07, x + 0.07, z + 0.14, z + 0.86, dm - 0.07, dm + 0.07)

    def colonna(x, d, z0, h, r, mat=K, seg=12):
        lathe(mat, x, d, z0, [(0.0, 1.35 * r), (0.5 * r, 1.35 * r), (0.8 * r, 1.05 * r), (h - 1.7 * r, 0.88 * r), (h - 1.5 * r, 1.0 * r),
                              (h - 0.5 * r, 1.3 * r), (h, 1.38 * r)], seg=seg, folds=(seg // 2, 0.05, 1e6) if seg >= 10 else None)

    def nicchia(x, z0, hw, hh, d, hs=None, bella=False):
        box(BU, x - hw, x + hw, z0, z0 + hh, d - 0.05, d + 0.03)
        half_disc(BU, x, z0 + hh, hw, d - 0.05, d + 0.03, seg=8)
        box(K, x - hw - 0.15, x - hw, z0, z0 + hh, d, d + 0.1)
        box(K, x + hw, x + hw + 0.15, z0, z0 + hh, d, d + 0.1)
        arch_band(K, x, z0 + hh, hw + 0.15, hw + 0.15, 0.15, d, d + 0.1, 8)
        box(K, x - hw - 0.25, x + hw + 0.25, z0 - 0.2, z0, d, d + 0.42)
        for j in range(1, 6):                          # conchiglia nel catino
            a = math.pi * j / 6
            prism(K, [(x, z0 + hh), (x + hw * math.cos(a - 0.1), z0 + hh + hw * math.sin(a - 0.1)),
                      (x + hw * math.cos(a + 0.1), z0 + hh + hw * math.sin(a + 0.1))], d + 0.03, d + 0.05)
        if bella:
            kit.statue(x, z0, d + 0.22, hs or (hh + hw * 0.6))
        else:
            _statuetta(x, z0, d + 0.2, hs or (hh + hw * 0.6), "statua")

    def urna(x, d, z, k=1.0):
        lathe(K, x, d, z, [(0.0, 0.16), (0.1, 0.16), (0.16, 0.08), (0.3, 0.26), (0.5, 0.3), (0.62, 0.14), (0.72, 0.18), (0.9, 0.0)], k, 6)

    def fin_ricca(x, z0, z1, hw, d, persiane=False):
        """finestra con mostra, timpano e mensola sotto il davanzale."""
        _finestra(x, z0, z1, hw, d, K, V)
        prism(K, [(x - hw - 0.35, z1 + 0.36), (x + hw + 0.35, z1 + 0.36), (x, z1 + 0.85)], d - 0.02, d + 0.2)
        prism(K, [(x - hw * 0.7, z0 - 0.16), (x + hw * 0.7, z0 - 0.16), (x, z0 - 0.7)], d - 0.02, d + 0.12)
        for sx in (-1, 1):
            kit.disc(K, x + sx * (hw + 0.3), z1 + 0.05, 0.15, d, d + 0.16, seg=8)
            kit.disc(K, x + sx * (hw + 0.26), z0 + 0.1, 0.11, d, d + 0.14, seg=6)
        prism(K, [(x - 0.12, z1 + 0.2), (x + 0.12, z1 + 0.2), (x + 0.08, z1 + 0.5), (x - 0.08, z1 + 0.5)], d + 0.2, d + 0.26)
        if persiane:
            for sx in (-1, 1):
                box(VE, *sorted((x + sx * 0.02, x + sx * hw)), z0, z1, d + 0.04, d + 0.07)

    def porta(x, hw, zt, d, arco, cornice, legno):
        _portone(x, hw, zt, d, arco, cornice, legno)
        zs = zt - hw if arco else zt
        box(BU, x - 0.02, x + 0.02, 0.02, zs, d + 0.05, d + 0.07)
        for sx in (-1, 1):
            for q in range(2):
                za = 0.3 + (zs - 0.5) * q / 2
                box("ldu_porta2" if legno == PO else "ldu_verde2", *sorted((x + sx * 0.12, x + sx * (hw - 0.12))), za, za + (zs - 0.5) / 2 - 0.2,
                    d + 0.05, d + 0.075)
        if arco:
            box(cornice, x - hw, x + hw, zs - 0.06, zs + 0.06, d + 0.05, d + 0.09)
            prism(cornice, [(x - 0.16, zt + 0.02), (x + 0.16, zt + 0.02), (x + 0.11, zt + 0.42), (x - 0.11, zt + 0.42)], d + 0.16, d + 0.24)

    # 1. Lastricato della piazza
    (gx0, gy0), (gx1, gy1) = LDU_GUIDA                  # due metà divise dalla guida: le lastre cambiano verso sull'asse
    for lato in (1, -1):
        def dist(p):
            return lato * ((p[0] - gx0) * (gy1 - gy0) - (p[1] - gy0) * (gx1 - gx0))
        meta = []
        for i, p in enumerate(LDU_PIAZZA):
            q = LDU_PIAZZA[(i + 1) % len(LDU_PIAZZA)]
            dp, dq = dist(p), dist(q)
            if dp >= 0:
                meta.append(p)
            if dp * dq < 0:
                k = dp / (dp - dq)
                meta.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        _tappo(BA, meta, [], -0.05, 0.03)

    # 2. Duomo: corpo sulla pianta di OpenStreetMap, navata più alta col tetto a falde
    sol(True)
    # tra la facciata nord e il campanile il muro è più basso (dalle foto): sopra, il corpo alto è arretrato di 3 m
    alto = [{(29.1, 52.3): (31.9, 53.3), (25.0, 64.3): (27.8, 65.3)}.get(p, p) for p in LDU_DUOMO]
    _tappo(C, LDU_DUOMO, [], 0.0, 11.5)
    _tappo(C, alto, [], 11.5, 18.0)
    sol(False)
    _tappo(K, poly_offset(alto, 0.25), [], 17.5, 18.0)
    _tappo(TE, poly_offset(alto, -0.5), [], 18.0, 18.3)
    _tappo(TZ, poly_offset([(29.1, 52.3), (25.0, 64.3), (27.8, 65.3), (31.9, 53.3)], -0.3), [], 11.5, 11.54)
    hB = fr((29.1, 52.3), (25.0, 64.3), (10.0, 60.0))
    box(K, -hB, hB, 0.0, 0.9, 0.0, 0.12)               # zoccolo, cornice in cima e parapetto del terrazzo
    box(K, -hB, hB, 11.1, 11.5, 0.0, 0.3)
    box(C, -hB, hB, 11.5, 12.1, -0.3, 0.0)
    box(K, -hB, hB, 12.1, 12.22, -0.36, 0.06)
    for x, z in ((-2.6, 7.4), (2.4, 7.4), (-3.6, 3.4), (3.2, 3.6)):     # finestrelle con la grata
        _finestra(x, z, z + 1.2, 0.4, 0.0, K, V)
        for q in (-0.2, 0.0, 0.2):
            box(FE, x + q - 0.02, x + q + 0.02, z, z + 1.2, 0.05, 0.08)
        box(FE, x - 0.4, x + 0.4, z + 0.58, z + 0.62, 0.05, 0.08)
    tube(FE, (-hB + 0.35, 0.3, 0.12), (-hB + 0.35, 11.1, 0.12), 0.07, seg=6)        # pluviale all'attacco col campanile
    box(K, hB - 2.6, hB - 1.4, 0.0, 2.5, 0.0, 0.1)     # porticina di servizio verso la facciata (plausibile)
    box(PO, hB - 2.45, hB - 1.55, 0.0, 2.3, 0.08, 0.13)
    fr((31.9, 53.3), (27.8, 65.3), (10.0, 60.0))
    for x in (-3.0, 2.6):
        _finestra(x, 13.6, 15.0, 0.45, 0.0, K, V)
    WA, WB = (7.2, 20.8), (0.9, 43.6)
    hW = fr(WA, WB, (-10.0, 30.0))
    box(C, -5.6, 5.6, 18.0, 21.4, -52.0, -0.3)
    prism(TE, [(-6.1, 21.4), (6.1, 21.4), (0.0, 24.0)], -52.3, -0.2)
    for dd in range(6):                                # finestre alte della navata
        for sgn in (-1, 1):
            box(V, *sorted((sgn * 5.6, sgn * 5.63)), 19.0, 20.6, -8.0 - 7.5 * dd, -6.8 - 7.5 * dd)
    # facciata principale a ovest (sobria): lesene, portale, nicchie, finestroni, timpano e campaniletto a vela.
    # Di questa non ho una foto di fronte: l'impianto è plausibile.
    FD = 0.65
    sol(True)
    box(C, -hW, hW, 0.0, 18.0, 0.0, FD)
    sol(False)
    prism(C, [(-6.2, 18.0), (6.2, 18.0), (6.2, 21.2), (0.0, 24.4), (-6.2, 21.2)], FD - 0.4, FD)
    prism(K, [(-6.5, 21.2), (0.0, 24.6), (6.5, 21.2), (6.5, 21.6), (0.0, 25.0), (-6.5, 21.6)], FD - 0.45, FD + 0.25)
    box(K, -hW, hW, 0.0, 1.2, FD, FD + 0.2)
    for x in (-hW + 0.5, -6.2, -3.0, 3.0, 6.2, hW - 0.5):
        box(K, x - 0.45, x + 0.45, 1.2, 11.2, FD, FD + 0.25)
        box(K, x - 0.55, x + 0.55, 10.5, 11.2, FD, FD + 0.35)
        box(K, x - 0.4, x + 0.4, 12.4, 17.5, FD, FD + 0.2)
    box(K, -hW - 0.1, hW + 0.1, 11.2, 12.4, FD, FD + 0.5)
    box(K, -hW - 0.2, hW + 0.2, 12.2, 12.4, FD, FD + 0.8)
    _portone(0.0, 1.5, 6.2, FD, True, K, PO)
    for sgn in (-1, 1):
        colonna(sgn * 2.3, FD + 0.45, 1.2, 6.0, 0.3)
    box(K, -2.8, 2.8, 7.2, 7.7, FD, FD + 0.85)
    prism(K, [(-2.8, 7.7), (2.8, 7.7), (0.0, 8.9)], FD, FD + 0.6)
    nicchia(0.0, 13.2, 0.7, 1.9, FD)
    for sgn in (-1, 1):
        nicchia(sgn * 4.6, 4.2, 0.6, 1.8, FD)
        _finestra_arco(sgn * 4.6, 13.2, 15.6, 0.8, FD, K, V)
        _finestra_arco(sgn * 9.0, 13.2, 15.6, 0.8, FD, K, V)
        _finestra(sgn * 9.0, 5.0, 7.2, 0.6, FD, K, V)
        urna(sgn * 6.3, FD - 0.1, 21.6, 1.3)
    box(K, -1.0, 1.0, 24.4, 26.6, FD - 0.4, FD)        # campaniletto a vela
    box(BU, -0.45, 0.45, 24.9, 26.0, FD - 0.42, FD + 0.02)
    prism(K, [(-1.2, 26.6), (1.2, 26.6), (0.0, 27.4)], FD - 0.45, FD + 0.05)
    for i in range(3):
        box(K, -3.4 + 0.0, 3.4, 0.14 * i, 0.14 * (i + 1), FD, FD + 1.7 - 0.4 * i)

    # 3. Facciata ricca a nord, verso l'ingresso della piazza (dalle foto)
    NA, NB = (7.0, 46.8), (23.9, 52.1)
    hN = fr(NA, NB, (10.0, 80.0))
    FD = 0.6
    sol(True)
    box(C, -hN, -1.6, 0.0, 10.0, 0.0, FD)
    box(C, 1.6, hN, 0.0, 10.0, 0.0, FD)
    for i in range(4):
        box(K, -4.8, 4.8, 0.16 * i, 0.16 * (i + 1), FD, FD + 2.3 - 0.45 * i)
    sol(False)
    box(C, -1.6, 1.6, 6.6, 10.0, 0.0, FD)
    box(K, -hN, -1.9, 0.0, 1.3, FD, FD + 0.25)
    box(K, 1.9, hN, 0.0, 1.3, FD, FD + 0.25)
    _portone(0.0, 1.45, 6.4, FD, True, K, PO)
    arch_band(K, 0.0, 7.0, 2.5, 1.0, 0.28, FD, FD + 0.5, n=10)
    box(K, -2.5, 2.5, 6.9, 7.15, FD, FD + 0.55)
    kit.disc(K, 0.0, 7.55, 0.38, FD, FD + 0.3, seg=8)
    for sgn in (-1, 1):
        for xc in (2.75, 6.3):                         # colonne scanalate su piedistallo
            x = sgn * xc
            box(K, x - 0.6, x + 0.6, 0.0, 2.3, FD, FD + 1.15)
            box(K, x - 0.68, x + 0.68, 2.1, 2.3, FD, FD + 1.23)
            colonna(x, FD + 0.62, 2.3, 7.7, 0.4, K, 16)
            box(K, x - 0.62, x + 0.62, 10.0, 11.4, FD, FD + 1.2)
            box(K, x - 0.75, x + 0.75, 11.15, 11.4, FD, FD + 1.36)
        box(K, sgn * 8.2 - 0.45, sgn * 8.2 + 0.45, 1.3, 10.0, FD, FD + 0.28)
        nicchia(sgn * 4.5, 3.9, 0.72, 2.2, FD, bella=True)
        box(K, sgn * 4.5 - 0.8, sgn * 4.5 + 0.8, 7.6, 8.9, FD, FD + 0.08)        # specchiature sopra e sotto le nicchie
        kit.disc(K, sgn * 4.5, 8.25, 0.4, FD + 0.08, FD + 0.16, seg=8)
        box(K, sgn * 4.5 - 0.7, sgn * 4.5 + 0.7, 1.7, 3.2, FD, FD + 0.08)
        box(K, sgn * 7.25 - 0.3, sgn * 7.25 + 0.3, 3.0, 8.6, FD, FD + 0.08)
    box(K, -hN - 0.1, hN + 0.1, 10.0, 10.5, FD, FD + 0.45)
    box(C, -hN - 0.1, hN + 0.1, 10.5, 11.0, FD, FD + 0.35)
    box(K, -hN - 0.2, hN + 0.2, 11.0, 11.4, FD, FD + 0.95)
    for k in range(34):
        x = -hN + 0.3 + (2 * hN - 0.6) * k / 33
        box(K, x - 0.09, x + 0.09, 10.82, 11.0, FD + 0.35, FD + 0.62)             # dentelli
    for a, b in ((-hN, -3.7), (3.7, hN)):
        balaustra(a, b, 11.4, FD + 0.55, FD + 0.8)
    for sgn in (-1, 1):
        for xc in (3.7, 6.3, 8.4):
            box(K, sgn * xc - 0.3, sgn * xc + 0.3, 11.4, 12.6, FD + 0.4, FD + 0.95)
        kit.statue(sgn * 6.3, 12.6, FD + 0.68, 2.1)
        urna(sgn * 8.4, FD + 0.68, 12.6, 1.1)
        _finestra_arco(sgn * 6.4, 13.4, 15.6, 0.8, 0.0, K, V)
        prism(K, [(sgn * 3.3, 12.6), (sgn * 5.4, 12.6), (sgn * 5.0, 13.4), (sgn * 4.0, 13.9), (sgn * 3.7, 15.6), (sgn * 3.3, 16.2)][::sgn],
              FD + 0.1, FD + 0.5)                      # volute ai lati dell'edicola
        kit.disc(K, sgn * 4.7, 13.2, 0.5, FD + 0.5, FD + 0.62, seg=10)
    box(C, -3.3, 3.3, 11.4, 19.0, 0.0, FD + 0.1)       # edicola di Sant'Oronzo
    for sgn in (-1, 1):
        box(K, sgn * 2.9 - 0.3, sgn * 2.9 + 0.3, 11.6, 18.0, FD + 0.1, FD + 0.3)
        box(K, sgn * 2.15 - 0.4, sgn * 2.15 + 0.4, 11.4, 12.5, FD + 0.1, FD + 0.9)
        colonna(sgn * 2.15, FD + 0.5, 12.5, 5.5, 0.28)
        box(K, sgn * 2.15 - 0.42, sgn * 2.15 + 0.42, 18.0, 19.0, FD + 0.1, FD + 0.95)
    box(BU, -1.35, 1.35, 12.5, 16.0, FD + 0.1, FD + 0.14)
    half_disc(BU, 0.0, 16.0, 1.35, FD + 0.1, FD + 0.14, seg=10)
    arch_band(K, 0.0, 16.0, 1.6, 1.6, 0.25, FD + 0.1, FD + 0.3, n=10)
    box(K, -1.6, -1.35, 12.5, 16.0, FD + 0.1, FD + 0.3)
    box(K, 1.35, 1.6, 12.5, 16.0, FD + 0.1, FD + 0.3)
    box(K, -1.7, 1.7, 12.2, 12.5, FD + 0.1, FD + 0.75)
    kit.statue(0.0, 12.5, FD + 0.45, 2.9)              # Sant'Oronzo (figura generica)
    box(K, -3.5, 3.5, 18.0, 18.4, FD, FD + 0.5)
    box(K, -3.7, 3.7, 18.7, 19.0, FD, FD + 0.8)
    prism(K, [(-3.5, 19.0), (3.5, 19.0), (3.2, 19.8), (2.0, 20.1), (1.4, 21.5), (0.0, 22.2), (-1.4, 21.5), (-2.0, 20.1), (-3.2, 19.8)],
          FD - 0.2, FD + 0.3)
    kit.disc(K, 0.0, 20.5, 0.8, FD + 0.3, FD + 0.42, seg=12)
    kit.disc(C, 0.0, 20.5, 0.55, FD + 0.42, FD + 0.46, seg=10)
    for sgn in (-1, 1):
        urna(sgn * 3.2, FD + 0.05, 19.8, 1.1)
        urna(sgn * 1.7, FD + 0.05, 20.9, 1.0)
    _statuetta(0.0, 22.2, FD + 0.05, 1.5, "statua")

    # 4. Campanile: cinque piani che si stringono, balaustre, monofore, pinnacoli, cupolino a maioliche (70 m)
    cxT, cyT = sum(p[0] for p in LDU_TORRE) / 4, sum(p[1] for p in LDU_TORRE) / 4
    piani = [(4.85, 0.0, 22.0), (4.3, 22.0, 37.0), (3.7, 37.0, 49.5), (3.1, 49.5, 59.5)]
    for ip, (w, z0, z1) in enumerate(piani):
        TW = poly_offset(LDU_TORRE, -(4.85 - w)) if w < 4.85 else LDU_TORRE
        mondo()
        sol(True)
        kit.slab(C, TW, z0, z1)
        sol(False)
        kit.slab(K, poly_offset(TW, 0.45), z1 - 0.45, z1)
        kit.slab(K, poly_offset(TW, 0.22), z1 - 0.9, z1 - 0.45)
        for i in range(4):
            a, b = TW[i], TW[(i + 1) % 4]
            h = kit.set_frame(a, b)
            cx, cy, ux, uy, nx, ny = kit.frame
            if (cxT - cx) * nx + (cyT - cy) * ny > 0:  # il davanti guarda fuori
                h = kit.set_frame(b, a)
            cx, cy, ux, uy, nx, ny = kit.frame
            verso_piazza = (PC[0] - cx) * nx + (PC[1] - cy) * ny > 0
            for sgn in (-1, 1):
                box(K, *sorted((sgn * (h - 0.75), sgn * h)), z0, z1 - 0.9, 0.0, 0.16)
                box(BG, *sorted((sgn * (h - 1.75), sgn * (h - 1.15))), z0 + 1.2, z1 - 1.8, 0.0, 0.07)
            balaustra(-h - 0.3, h + 0.3, z1, 0.12, 0.36)
            for q in range(int((2 * h - 0.4) / 0.55) + 1):                     # mensole sotto il cornicione
                xq = -h + 0.3 + 0.55 * q
                box(K, xq - 0.11, xq + 0.11, z1 - 1.14, z1 - 0.9, 0.0, 0.2)
            for sgn in (-1, 1):
                box(K, *sorted((sgn * (h - 0.85), sgn * (h + 0.02))), z1 - 1.75, z1 - 1.3, 0.0, 0.24)   # capitelli e basi
                box(K, *sorted((sgn * (h - 0.82), sgn * h)), z0, z0 + 0.5, 0.0, 0.22)
                if ip < 2:
                    urna(sgn * (h + 0.2), 0.24, z1 + 1.15, 0.8)
            for sgn in (-1, 1):
                box(K, sgn * (h + 0.2) - 0.22, sgn * (h + 0.2) + 0.22, z1, z1 + 1.15, 0.02, 0.46)
            zc = z0 + (z1 - z0) * (0.36 if ip else 0.3)
            if ip == 0:
                if verso_piazza and i in (2, 3):
                    _portone(0.0, 0.75, 3.3, 0.0, False, K, PO)
                    prism(K, [(-1.3, 3.6), (1.3, 3.6), (0.0, 4.4)], 0.0, 0.25)
                box(K, -1.9, 1.9, 5.5, 5.75, 0.0, 0.1)                           # grande specchiatura di bugne
                box(BG, -1.7, 1.7, 5.75, 11.5, 0.0, 0.06)
                box(K, -1.9, 1.9, 11.5, 11.75, 0.0, 0.1)
                box(K, -hN * 0 - 2.0, 2.0, 13.6, 13.8, 0.0, 0.12)                # lapide (senza testo) con cornice
                box(K, -2.0, 2.0, 16.2, 16.4, 0.0, 0.12)
                box(K, -2.0, -1.8, 13.8, 16.2, 0.0, 0.12)
                box(K, 1.8, 2.0, 13.8, 16.2, 0.0, 0.12)
                for sgn in (-1, 1):
                    box(BU, sgn * 3.3 - 0.18, sgn * 3.3 + 0.18, 17.6, 18.3, 0.0, 0.03)
                    for zz in (13.7, 16.3):            # rosette agli angoli della lapide
                        kit.disc(K, sgn * 2.0, zz, 0.2, 0.0, 0.16, seg=8)
                kit.disc(K, 0.0, 12.6, 0.45, 0.0, 0.12, seg=10)
                box(K, -h, h, 4.7, 5.0, 0.0, 0.14)
                box(K, -h, h, 12.2, 12.5, 0.0, 0.14)
            else:
                _finestra_arco(0.0, zc - 1.4, zc + 1.3, 0.8, 0.02, K, BU)       # monofora con la campana
                box(K, -1.5, 1.5, zc - 1.75, zc - 1.55, 0.0, 0.5)
                balaustra(-1.2, 1.2, zc - 1.55, 0.28, 0.44, 0.4)
                prism(K, [(-1.5, zc + 2.45), (1.5, zc + 2.45), (0.0, zc + 3.2)], 0.0, 0.25)
                prism(K, [(-0.16, zc + 1.95), (0.16, zc + 1.95), (0.1, zc + 2.4), (-0.1, zc + 2.4)], 0.14, 0.24)
                for sgn in (-1, 1):                    # lesene e volute ai lati della monofora
                    box(K, *sorted((sgn * 1.15, sgn * 1.45)), zc - 1.55, zc + 2.2, 0.0, 0.14)
                    kit.disc(K, sgn * 1.75, zc - 1.1, 0.32, 0.0, 0.14, seg=8)
                    kit.disc(K, sgn * 1.62, zc + 1.9, 0.2, 0.0, 0.14, seg=8)
                    for q in range(2):                 # mensole del balconcino
                        box(K, sgn * (0.4 + 0.7 * q) - 0.1, sgn * (0.4 + 0.7 * q) + 0.1, zc - 2.15, zc - 1.75, 0.0, 0.38)
                lathe("ldu_bronzo", 0.0, 0.08, zc - 0.9, [(0.0, 0.42), (0.1, 0.38), (0.6, 0.26), (0.85, 0.16), (0.95, 0.0)], seg=6, squash=0.4)
                if z1 - zc > 6.5:                      # lapide in alto
                    for za, zb in ((z1 - 4.1, z1 - 3.95), (z1 - 2.3, z1 - 2.15)):
                        box(K, -1.6, 1.6, za, zb, 0.0, 0.1)
                    for sgn in (-1, 1):
                        box(K, *sorted((sgn * 1.45, sgn * 1.6)), z1 - 3.95, z1 - 2.3, 0.0, 0.1)
                        for zz in (z1 - 4.02, z1 - 2.22):
                            kit.disc(K, sgn * 1.6, zz, 0.17, 0.0, 0.15, seg=8)
        if ip >= 2:                                    # pinnacoli a piramide sugli spigoli
            mondo()
            for px, py in poly_offset(TW, 0.05):
                lathe(K, px, -py, z1 + 1.0, [(0.0, 0.42), (0.25, 0.42), (0.3, 0.3), (2.6, 0.06), (2.8, 0.14), (3.0, 0.0)], seg=4)
                ball(K, px, z1 + 4.05, -py, 0.12, seg=4)
    mondo()
    sol(True)
    lathe(C, cxT, -cyT, 59.5, [(0.0, 2.55), (4.6, 2.55)], seg=8)
    sol(False)
    lathe(K, cxT, -cyT, 59.5, [(4.2, 2.6), (4.35, 2.95), (4.75, 2.95), (4.85, 2.4)], seg=8)
    lathe("ldu_maiolica", cxT, -cyT, 64.3, [(0.0, 2.35), (0.9, 2.2), (1.9, 1.7), (2.7, 0.95), (3.1, 0.3), (3.5, 0.22), (3.7, 0.0)], seg=8)
    for k in range(8):                                 # otto finestrelle del tamburo
        a0, a1 = math.pi / 8 + math.pi / 4 * k, math.pi / 8 + math.pi / 4 * (k + 1)
        pa = (cxT + 2.55 * math.cos(a0), cyT + 2.55 * math.sin(a0))
        pb = (cxT + 2.55 * math.cos(a1), cyT + 2.55 * math.sin(a1))
        fr(pa, pb, (cxT + 9 * math.cos((a0 + a1) / 2), cyT + 9 * math.sin((a0 + a1) / 2)))
        _finestra_arco(0.0, 60.6, 62.4, 0.42, -0.18, K, BU)
    mondo()
    ball(K, cxT, 68.3, -cyT, 0.3, seg=6)
    tube(FE, (cxT, 68.4, -cyT), (cxT, 70.0, -cyT), 0.04, seg=4)
    box(FE, cxT - 0.35, cxT + 0.35, 69.4, 69.46, -cyT - 0.03, -cyT + 0.03)

    # 5. Episcopio: due ali a L col pianterreno a bugne, il loggiato ad archi, l'attico e l'edicola dell'orologio
    def ala(a, b, orologio):
        h = fr(a, b)
        nb = max(3, int(round(2 * h / 3.5)))
        bay = 2 * h / nb
        sol(True)
        box(IN, -h, h, 0.0, 15.0, -10.0, -2.6)
        box(BG, -h, h, 0.0, 5.2, -2.6, 0.0)
        sol(False)
        box(K, -h, h, 4.9, 5.2, 0.0, 0.2)
        box(K, -h, h, 10.4, 11.0, -2.6, 0.25)
        box(K, -h, h, 14.7, 15.0, -2.75, -2.35)
        zt = 15.04 if orologio else 15.07                # terrazzo col parapetto (plausibile)
        box(TZ, -h, h, 15.0, zt, -9.7, -2.9)
        box(IN, -h, h, 15.0, 15.5, -2.9, -2.6)
        box(IN, -h, h, 15.0, 15.5, -10.0, -9.7)
        for xc in (-h * 0.5, h * 0.45):
            box(IN, xc - 0.45, xc + 0.45, 15.0, 16.3, -8.6, -7.7)       # comignoli
            box(K, xc - 0.55, xc + 0.55, 16.3, 16.45, -8.7, -7.6)
        balaustra(-h, h, 11.0, -0.32, -0.08)
        for k in range(nb + 1):
            xb = -h + bay * k
            box(K, xb - 0.38, xb + 0.38, 5.2, 10.4, -0.6, 0.0)
            box(K, xb - 0.46, xb + 0.46, 8.0, 8.25, -0.66, 0.08)
            box(K, xb - 0.3, xb + 0.3, 11.0, 12.15, -0.45, 0.05)
            urna(xb, -0.2, 12.15, 0.75)
            lathe(K, xb, 0.04, 5.34, [(0.0, 0.24), (0.12, 0.24), (0.18, 0.17), (2.35, 0.15), (2.42, 0.2), (2.6, 0.26), (2.66, 0.26)], seg=8)
            if k % 2 == 0 and 0 < k < nb:              # lanterne di ferro sui pilastri
                box(FE, xb - 0.03, xb + 0.03, 3.9, 3.96, 0.0, 0.5)
                box("ldu_luce", xb - 0.12, xb + 0.12, 3.5, 3.86, 0.38, 0.62)
                box(FE, xb - 0.15, xb + 0.15, 3.86, 3.92, 0.35, 0.65)
        for k in range(nb):
            x0, x1 = -h + bay * k, -h + bay * (k + 1)
            xm, r = (x0 + x1) / 2, bay / 2 - 0.38
            out = [(x0, 8.25), (xm - r, 8.25)] + [(xm - r * math.cos(math.pi * j / 8), 8.25 + r * math.sin(math.pi * j / 8)) for j in range(1, 8)]
            prism(K, out + [(xm + r, 8.25), (x1, 8.25), (x1, 10.4), (x0, 10.4)], -0.6, 0.0)
            balaustra(x0 + 0.38, x1 - 0.38, 5.2, -0.36, -0.12)
            prism(K, [(xm - 0.18, 8.25 + r - 0.05), (xm + 0.18, 8.25 + r - 0.05), (xm + 0.12, 8.25 + r + 0.45), (xm - 0.12, 8.25 + r + 0.45)], -0.1, 0.1)
            porta(xm, 0.7, 3.5, 0.0, True, K, VE)
            if k % 2 == 0:
                box(VE, xm - 0.6, xm + 0.6, 5.2, 7.7, -2.6, -2.56)
                box(K, xm - 0.8, xm + 0.8, 7.7, 7.95, -2.6, -2.45)
            else:
                _finestra(xm, 6.3, 7.9, 0.5, -2.6, K, V)
            fin_ricca(xm, 12.1, 13.5, 0.5, -2.6)
        if orologio:
            box(IN, -4.6, 4.6, 11.0, 16.2, -2.6, -0.5)
            box(K, -4.8, 4.8, 16.2, 16.6, -2.7, -0.3)
            for xc in (-3.0, 0.0, 3.0):
                nicchia(xc, 12.3, 0.5, 1.5, -0.5)
            for sgn in (-1, 1):
                box(K, sgn * 1.5 - 0.2, sgn * 1.5 + 0.2, 11.0, 16.2, -0.5, -0.38)
                box(K, sgn * 4.4 - 0.2, sgn * 4.4 + 0.2, 11.0, 16.2, -0.5, -0.38)
            prism(IN, [(-4.6, 16.6), (4.6, 16.6), (3.3, 17.3), (2.3, 19.3), (-2.3, 19.3), (-3.3, 17.3)], -1.6, -0.7)
            box(K, -2.5, 2.5, 19.3, 19.55, -1.7, -0.6)
            kit.disc("ldu_orologio", 0.0, 18.0, 0.85, -0.7, -0.62, seg=16)
            arch_band(K, 0.0, 18.0, 1.0, 1.0, 0.15, -0.7, -0.58, n=16, t0=0.0, t1=2 * math.pi)
            box(BU, -0.03, 0.03, 18.0, 18.6, -0.62, -0.6)
            box(BU, 0.0, 0.42, 17.97, 18.03, -0.62, -0.6)
            for q in range(12):                        # tacche delle ore
                a = math.pi / 6 * q
                tube(BU, (0.62 * math.cos(a), 18.0 + 0.62 * math.sin(a), -0.61), (0.76 * math.cos(a), 18.0 + 0.76 * math.sin(a), -0.61), 0.025, seg=3)
            for sgn in (-1, 1):
                kit.disc(K, sgn * 3.7, 17.25, 0.55, -1.5, -0.62, seg=10)
                urna(sgn * 4.4, -1.4, 16.6, 0.9)
                urna(sgn * 2.3, -1.15, 19.55, 0.7)
            box(K, -1.1, 1.1, 19.55, 21.5, -1.5, -0.9)                           # campaniletto a due fornici
            for sgn in (-1, 1):
                box(BU, sgn * 0.5 - 0.3, sgn * 0.5 + 0.3, 19.9, 20.9, -1.52, -0.88)
                lathe("ldu_bronzo", sgn * 0.5, -1.2, 20.1, [(0.0, 0.22), (0.3, 0.14), (0.45, 0.08), (0.5, 0.0)], seg=6)
            prism(K, [(-1.3, 21.5), (1.3, 21.5), (0.0, 22.2)], -1.55, -0.85)
            sol(True)
            for i in range(4):                         # scalinata davanti all'ingresso
                box(K, -3.2, 3.2, 0.15 * i, 0.15 * (i + 1), 0.0, 2.0 - 0.4 * i)
            sol(False)

    E1, E2, E3 = (-22.7, 43.6), (-17.8, 16.8), (7.2, 20.8)
    ala(E2, E3, True)
    ala(E1, E2, False)

    # 6. Seminario: pianta di OpenStreetMap, facciata a bugne con l'ordine gigante, finestre ricche, portale col
    #    balcone e la trifora, balaustra e attico arretrato
    sol(True)
    # cortile interno (c'è davvero, col pozzo barocco; posto e misure stimati: da qui non ho una pianta)
    cu, cn, cc = (0.282, -0.959), (-0.959, -0.282), (-47.0, 54.0)
    CORT = [(cc[0] + a * 9.0 * cu[0] + b * 8.0 * cn[0], cc[1] + a * 9.0 * cu[1] + b * 8.0 * cn[1])
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    _tappo(C, LDU_SEMINARIO, [CORT], 0.0, 19.4)
    _tappo(C, poly_offset(LDU_SEMINARIO, -3.0), [poly_offset(CORT, 0.5)], 19.4, 24.4)
    sol(False)
    _tappo(BA, CORT, [], 0.0, 0.03)
    _tappo(K, poly_offset(LDU_SEMINARIO, -2.7), [poly_offset(CORT, 0.3)], 23.9, 24.3)
    _tappo(TZ, poly_offset(LDU_SEMINARIO, -3.4), [poly_offset(CORT, 0.9)], 24.4, 24.45)
    _tappo(C, poly_offset(LDU_SEMINARIO, -3.0), [poly_offset(LDU_SEMINARIO, -3.4)], 24.4, 24.9)     # parapetti del tetto
    _tappo(C, poly_offset(CORT, 0.9), [poly_offset(CORT, 0.5)], 24.4, 24.9)
    _tappo(TZ, poly_offset(LDU_SEMINARIO, -0.6), [poly_offset(LDU_SEMINARIO, -2.9)], 19.4, 19.45)
    _tappo(K, poly_offset(CORT, 0.0), [poly_offset(CORT, -0.25)], 9.6, 9.9)                         # marcapiano del cortile
    for i in range(4):
        hc = _lato(CORT, i, interno=True)
        for k in range(4):
            xk = -hc + 2 * hc * (k + 0.5) / 4
            _finestra_arco(xk, 0.0, 4.6, 1.3, 0.0, K, BU)
            _finestra(xk, 11.4, 13.4, 0.55, 0.0, K, V)
            _finestra(xk, 15.6, 17.4, 0.55, 0.0, K, V)
    mondo()                                            # pozzo al centro del cortile (sagoma)
    lathe(K, cc[0], -cc[1], 0.03, [(0.0, 1.5), (0.25, 1.5), (0.3, 1.15), (1.0, 1.05), (1.1, 1.25), (1.2, 1.25)], seg=10)
    for a in range(4):
        px, pd = cc[0] + 0.95 * math.cos(0.785 + 1.571 * a), -cc[1] + 0.95 * math.sin(0.785 + 1.571 * a)
        tube(K, (px, 1.23, pd), (px, 3.3, pd), 0.13, seg=6)
    lathe(K, cc[0], -cc[1], 3.3, [(0.0, 1.3), (0.25, 1.3), (0.3, 0.9), (0.9, 0.35), (1.0, 0.0)], seg=10)
    for (qx, qy), (wx, wy) in (((-58.0, 40.0), (2.2, 1.8)), ((-60.0, 62.0), (1.8, 2.2)), ((-36.0, 50.0), (1.8, 1.8))):
        box(C, qx - wx, qx + wx, 24.45, 26.9, -qy - wy, -qy + wy)       # torrini delle scale e comignoli (plausibili)
        box(K, qx - wx - 0.15, qx + wx + 0.15, 26.9, 27.05, -qy - wy - 0.15, -qy + wy + 0.15)
    for qx, qy in ((-50.0, 38.5), (-66.0, 50.0), (-52.0, 66.5), (-34.0, 62.0), (-64.0, 34.0)):
        box(C, qx - 0.45, qx + 0.45, 24.45, 25.8, -qy - 0.45, -qy + 0.45)
        box(K, qx - 0.55, qx + 0.55, 25.8, 25.95, -qy - 0.55, -qy + 0.55)
    hS = fr((-33.0, 78.6), (-22.7, 43.6))
    bay = 2 * hS / 9
    box(K, -hS, hS, 0.0, 0.9, 0.0, 0.25)
    box(K, -hS - 0.1, hS + 0.1, 17.4, 18.0, 0.0, 0.4)
    box(C, -hS - 0.1, hS + 0.1, 18.0, 18.7, 0.0, 0.3)
    box(K, -hS - 0.2, hS + 0.2, 18.7, 19.4, 0.0, 0.9)
    balaustra(-hS, hS, 19.4, 0.45, 0.7)
    for q in range(int(2 * hS / 0.7)):                 # mensole del cornicione
        xq = -hS + 0.35 + 0.7 * q
        box(K, xq - 0.12, xq + 0.12, 18.42, 18.7, 0.3, 0.75)
    for k in range(10):
        xp = -hS + bay * k
        xp = max(-hS + 0.5, min(hS - 0.5, xp))
        box(BG, xp - 0.5, xp + 0.5, 0.9, 16.6, 0.0, 0.3)
        box(K, xp - 0.62, xp + 0.62, 16.6, 17.4, 0.0, 0.42)
        box(K, xp - 0.6, xp + 0.6, 17.4, 19.4, 0.0, 0.5)
        box(K, xp - 0.28, xp + 0.28, 19.4, 20.55, 0.38, 0.78)
        urna(xp, 0.58, 20.55, 0.8)
        for q in range(1, 26):                         # fughe delle bugne
            box("ldu_fuga", xp - 0.5, xp + 0.5, 0.9 + 0.6 * q - 0.025, 0.9 + 0.6 * q + 0.025, 0.3, 0.306)
        for sx in (-1, 1):                             # capitello a mensola con le volute
            kit.disc(K, xp + sx * 0.5, 16.95, 0.2, 0.3, 0.5, seg=8)
        prism(K, [(xp - 0.3, 16.6), (xp + 0.3, 16.6), (xp, 16.0)], 0.3, 0.4)
    for k in range(9):
        xm = -hS + bay * (k + 0.5)
        _finestra(xm, 21.0, 22.4, 0.45, -3.0, K, V)
        if k == 4:
            porta(xm, 1.5, 6.4, 0.0, True, K, VE)
            box(K, xm - 2.3, xm + 2.3, 7.6, 8.0, 0.0, 1.3)                       # balcone su mensole
            for sx in (-1.6, 0.0, 1.6):
                prism(K, [(xm + sx - 0.2, 7.6), (xm + sx + 0.2, 7.6), (xm + sx + 0.2, 6.9), (xm + sx - 0.2, 6.9)], 0.0, 0.9)
            balaustra(xm - 2.3, xm + 2.3, 8.0, 1.0, 1.25)
            for sx in (-1.0, 0.0, 1.0):                # trifora
                box(V, xm + sx - 0.4, xm + sx + 0.4, 8.2, 11.4, 0.0, 0.04)
                half_disc(V, xm + sx, 11.4, 0.4, 0.0, 0.04, seg=8)
                arch_band(K, xm + sx, 11.4, 0.52, 0.52, 0.12, 0.0, 0.16, n=8)
            for sx in (-1.5, -0.5, 0.5, 1.5):
                colonna(xm + sx, 0.12, 8.0, 3.4, 0.1, K, 6)
            box(K, xm - 1.9, xm + 1.9, 12.3, 12.6, 0.0, 0.4)
            arch_band(BG, xm, 4.9, 2.15, 2.15, 0.6, 0.0, 0.22, n=10)            # bugne a raggiera del portale
            for sx in (-1, 1):
                box(BG, *sorted((xm + sx * 1.55, xm + sx * 2.15)), 0.9, 4.9, 0.0, 0.22)
                kit.disc(K, xm + sx * 2.0, 7.2, 0.32, 0.0, 0.7, seg=8)
            prism(K, [(xm - 0.45, 7.55), (xm + 0.45, 7.55), (xm + 0.5, 6.95), (xm, 6.45), (xm - 0.5, 6.95)], 0.22, 0.42)   # stemma
            prism(C, [(xm - 0.3, 7.45), (xm + 0.3, 7.45), (xm + 0.33, 7.0), (xm, 6.65), (xm - 0.33, 7.0)], 0.42, 0.45)
        else:
            fin_ricca(xm, 2.4, 5.2, 0.62, 0.0)
            box(FE, xm - 0.62, xm + 0.62, 2.4, 5.2, 0.04, 0.06)
            fin_ricca(xm, 9.2, 12.4, 0.65, 0.0)
            kit.disc(K, xm, 14.6, 0.45, 0.0, 0.1, seg=8)                         # cartiglio sopra la finestra
            kit.disc(C, xm, 14.6, 0.28, 0.1, 0.13, seg=8)

    # 7. Palazzi gemelli dell'ingresso e propilei con le statue; casa bassa accanto al campanile
    def palazzo(a, b, hmax=10.5):
        h = fr(a, b)
        nb = max(2, int(round(2 * h / 4.2)))
        bay = 2 * h / nb
        box(K, -h, h, 5.3, 5.6, 0.0, 0.3)
        box(K, -h - 0.1, h + 0.1, hmax - 1.3, hmax - 0.9, 0.0, 0.5)
        box(BG, -h, h, 0.0, 5.3, 0.0, 0.12)
        for k in range(nb):
            xm = -h + bay * (k + 0.5)
            porta(xm, 1.15, 4.3, 0.12, True, K, VE)
            fin_ricca(xm, 6.6, 8.4, 0.55, 0.0, True)
            kit.disc(K, xm, hmax - 0.45, 0.3, 0.0, 0.08, seg=8)                  # occhi ovali del parapetto
            kit.disc(BU, xm, hmax - 0.45, 0.18, 0.08, 0.1, seg=8)

    PW = [(-34.5, 86.1), (-14.5, 91.2), (-16.7, 99.9), (-36.7, 94.8)]
    PE = [(-1.0, 95.1), (10.9, 98.3), (18.2, 76.2), (27.0, 79.5), (19.5, 102.5), (-3.5, 104.5)]
    CB = [(18.2, 76.2), (20.4, 77.2), (21.6, 73.6), (30.7, 76.9), (29.5, 80.4), (27.0, 79.5)]
    mondo()
    sol(True)
    PS = [(-33.0, 78.6), (-34.5, 86.1), (-36.7, 94.8), (-45.0, 92.5), (-42.0, 76.2)]   # casa d'angolo col Seminario
    for pol, hh in ((PW, 10.5), (PE, 10.5), (CB, 8.5), (PS, 10.5)):
        _tappo(IN, pol, [], 0.0, hh)
    sol(False)
    for pol, hh in ((PW, 10.5), (PE, 10.5), (CB, 8.5), (PS, 10.5)):    # terrazzi col parapetto, torrini (plausibili)
        _tappo(IN, pol, [poly_offset(pol, -0.35)], hh, hh + 0.45)
        _tappo(TZ, poly_offset(pol, -0.35), [], hh, hh + 0.04)
    for (qx, qy), hh in (((-25.6, 93.2), 10.5), ((14.5, 99.5), 10.5), ((22.0, 84.0), 10.5), ((-39.5, 85.0), 10.5)):
        box(IN, qx - 1.6, qx + 1.6, hh + 0.04, hh + 2.5, -qy - 1.4, -qy + 1.4)
        box(K, qx - 1.75, qx + 1.75, hh + 2.5, hh + 2.65, -qy - 1.55, -qy + 1.55)
        box(PO, qx - 0.45, qx + 0.45, hh + 0.04, hh + 2.0, -qy + 1.4, -qy + 1.44)
    palazzo(PW[0], PW[1])
    palazzo(PE[0], PE[1])
    palazzo(PE[1], PE[2])
    palazzo(PW[1], PW[2])
    palazzo(PE[5], PE[0], 10.5)
    palazzo(PS[0], PS[1])
    h = fr(CB[0], CB[1])
    _finestra(0.0, 5.2, 6.8, 0.5, 0.0, K, V)
    h = fr(CB[1], CB[2])
    _portone(0.0, 0.9, 3.4, 0.0, True, BG, VE)
    _finestra(0.0, 5.2, 6.8, 0.5, 0.0, K, V)
    mondo()
    for px, py in ((-13.2, 90.2), (-2.2, 93.6)):       # pilastri dei propilei con le statue
        sol(True)
        box(K, px - 0.7, px + 0.7, 0.0, 4.6, -py - 0.7, -py + 0.7)
        sol(False)
        box(K, px - 0.85, px + 0.85, 4.6, 4.9, -py - 0.85, -py + 0.85)
        box(K, px - 0.85, px + 0.85, 0.0, 0.7, -py - 0.85, -py + 0.85)
        _statuetta(px, 4.9, -py, 2.2, "statua")

    # 8. Dettagli: capitelli e fregi della facciata nord, muri lisci ai lati, cupolino, fasce del lastricato, lampioni
    def capitello(x, d, z, r):
        box(K, x - 1.5 * r, x + 1.5 * r, z - 0.12, z + 0.02, d - 1.5 * r, d + 1.5 * r)
        for j in range(8):
            a = math.pi / 8 + math.pi / 4 * j
            ball(K, x + 1.25 * r * math.cos(a), z - 0.42, d + 1.25 * r * math.sin(a), 0.42 * r, seg=4)
            ball(K, x + 1.1 * r * math.cos(a + 0.39), z - 0.75, d + 1.1 * r * math.sin(a + 0.39), 0.36 * r, seg=4)

    hN = fr(NA, NB, (10.0, 80.0))
    FD = 0.6
    for sgn in (-1, 1):
        for xc in (2.75, 6.3):
            capitello(sgn * xc, FD + 0.62, 10.0, 0.4)
        capitello(sgn * 2.15, FD + 0.5, 18.0, 0.28)
        for q in range(3):                             # specchiature della porta
            box("ldu_porta2", *sorted((sgn * 0.2, sgn * 1.25)), 0.8 + 1.5 * q, 2.0 + 1.5 * q, FD + 0.05, FD + 0.09)
        prism(K, [(sgn * 4.5 - 0.42, 2.45), (sgn * 4.5, 2.95), (sgn * 4.5 + 0.42, 2.45), (sgn * 4.5, 1.95)], FD + 0.08, FD + 0.14)
        kit.disc(K, sgn * 7.25, 5.8, 0.24, FD + 0.08, FD + 0.15, seg=8)
        kit.disc(K, sgn * 1.9, 20.25, 0.3, FD + 0.3, FD + 0.4, seg=8)             # riccioli del coronamento
        tube(K, (sgn * 3.6, 12.75, FD + 0.6), (sgn * 5.2, 13.05, FD + 0.6), 0.2, 0.14, seg=6)   # figure sdraiate sulle volute
        ball(K, sgn * 3.5, 13.05, FD + 0.6, 0.2, seg=6)
    box(BU, -0.02, 0.02, 0.66, 4.95, FD + 0.05, FD + 0.1)
    prism(K, [(-0.28, 7.95), (0.28, 7.95), (0.18, 8.55), (-0.18, 8.55)], FD + 0.3, FD + 0.6)   # chiave dell'arco
    for k in range(13):
        x = -hN + 0.9 + (2 * hN - 1.8) * k / 12
        kit.disc(K, x, 10.75, 0.15, FD + 0.35, FD + 0.42, seg=8)                # rosette del fregio
    kit.disc(K, 0.0, 17.25, 0.3, FD + 0.3, FD + 0.42, seg=8)
    for a, b, v in (((0.9, 43.6), (7.4, 45.6), (0.0, 70.0)), ((24.3, 50.8), (29.1, 52.3), (20.0, 80.0))):
        h = fr(a, b, v)                                # muri lisci ai lati della facciata: zoccolo, fascia, finestra
        box(K, -h, h, 0.0, 1.3, 0.0, 0.2)
        box(K, -h, h, 11.0, 11.4, 0.0, 0.3)
        _finestra(0.0, 13.2, 15.6, 0.7, 0.0, K, V)
        kit.disc(V, 0.0, 6.5, 0.55, 0.0, 0.04, seg=10)
        arch_band(K, 0.0, 6.5, 0.72, 0.72, 0.17, 0.0, 0.14, n=12, t0=0.0, t1=2 * math.pi)
    hW = fr(WA, WB, (-10.0, 30.0))
    for sgn in (-1, 1):
        capitello(sgn * 2.3, 0.65 + 0.45, 7.2, 0.3)
        for q in range(3):
            box("ldu_porta2", *sorted((sgn * 0.2, sgn * 1.3)), 0.7 + 1.45 * q, 1.85 + 1.45 * q, 0.7, 0.74)
    mondo()
    for k in range(8):                                 # cupolino: lesene, urne e costoloni
        a = math.pi / 8 + math.pi / 4 * k
        ca, sa = math.cos(a), math.sin(a)
        tube(K, (cxT + 2.62 * ca, 59.6, -cyT - 2.62 * sa), (cxT + 2.62 * ca, 63.7, -cyT - 2.62 * sa), 0.2, seg=4)
        urna(cxT + 2.75 * ca, -cyT - 2.75 * sa, 64.35, 0.8)
        pts = [(2.38, 64.3), (2.24, 65.2), (1.74, 66.2), (0.98, 67.0), (0.32, 67.4)]
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            tube(K, (cxT + r0 * ca, z0, -cyT - r0 * sa), (cxT + r1 * ca, z1, -cyT - r1 * sa), 0.09, seg=3)
    _statuetta(cxT, 68.5, -cyT, 1.3, FE)
    for px, py in ((-13.2, 90.2), (-2.2, 93.6)):
        kit.statue(px, 4.9, -py, 2.3)
        for sx, sy in ((-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6)):
            ball(K, px + sx, 5.05, -py - sy, 0.16, seg=4)
    hG = kit.set_frame(LDU_GUIDA[0], LDU_GUIDA[1])     # guida chiara sull'asse dall'ingresso all'Episcopio
    box("ldu_guida", -hG, hG, 0.03, 0.036, -0.75, 0.75)
    hS = fr((-33.0, 78.6), (-22.7, 43.6))
    for x in (-15.0, 15.0):
        _arredo("street_lamp_01", 340, x, 0.05, 2.6)
    h = fr((10.9, 98.3), (18.2, 76.2))
    for x in (-7.0, 7.0):
        _arredo("street_lamp_01", 340, x, 0.05, 2.2)

    ob = kit.build("lecce_duomo")
    _collisioni_fine("lecce_duomo_collisioni")
    _posa_arredi()
    immagini = _pietre_texture("lecce_duomo_", 1659, {
        "ldu_pietra": ("conci", 256, 12, 5, 0.06, 0.88, 0.05), "ldu_chiara": ("conci", 256, 6, 2, 0.03, 0.94, 0.04),
        "ldu_bugnato": ("conci", 256, 8, 3, 0.07, 0.72, 0.05), "ldu_tetto": ("conci", 256, 16, 8, 0.08, 0.82, 0.06),
        "ldu_basolato": ("conci", 256, 8, 5, 0.05, 0.80, 0.06, 0.06), "ldu_guida": ("conci", 128, 4, 1, 0.04, 0.88, 0.04, 0, False),
        "ldu_intonaco": ("rumore", 256, 0.03, 0.004), "ldu_terrazzo": ("conci", 128, 6, 3, 0.03, 0.93, 0.07)})
    # UV proprie del lastricato: corsi di lastre a 45 gradi, specchiati ai due lati della guida (a spina di pesce)
    (ax, ay), (bx, by) = LDU_GUIDA
    lg = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / lg, (by - ay) / lg
    mb, mg, uvl = ob.data.materials.find("ldu_basolato"), ob.data.materials.find("ldu_guida"), ob.data.uv_layers.active.data
    for pol in ob.data.polygons:
        if pol.material_index in (mb, mg) and pol.normal.z > 0.9 and pol.center.z < 0.1:
            for li in pol.loop_indices:
                co = ob.data.vertices[ob.data.loops[li].vertex_index].co
                sl = (co.x - ax) * ux + (co.y - ay) * uy
                tl = abs(-(co.x - ax) * uy + (co.y - ay) * ux)
                if pol.material_index == mg:
                    uvl[li].uv = (0.5, sl / 4.8)
                else:
                    uvl[li].uv = ((sl + tl) * 0.7071 / 8.0, (sl - tl) * 0.7071 / 8.0)
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


# Palazzo dei Celestini (Lecce): pianta da OpenStreetMap (relazione 3985405), metri rispetto al luogo lecce_celestini
_LCE = lambda pts: [(round(x + 10.0, 2), round(y - 45.0, 2)) for x, y in pts]
LCE_FUORI = _LCE([(-34.0, 66.5), (-34.1, 72.4), (-10.7, 75.1), (-11.3, 81.5), (-12.0, 90.0), (-13.1, 100.4), (-2.8, 101.2), (-1.0, 82.2),
                  (11.1, 83.5), (9.7, 98.4), (5.3, 98.2), (5.1, 101.5), (18.5, 102.4), (23.0, 102.7), (23.2, 100.5), (32.9, 101.2),
                  (37.7, 54.7), (38.9, 54.8), (40.0, 43.6), (41.0, 32.2), (39.9, 32.1), (42.2, 8.9), (32.1, 8.1), (31.6, 12.1),
                  (29.9, 11.9), (29.4, 17.6), (0.1, 15.2), (0.4, 11.6), (-18.5, 10.0), (-18.8, 13.4), (-30.1, 12.4), (-30.4, 17.0),
                  (-31.3, 17.0), (-32.8, 36.8), (-34.3, 56.5), (-34.1, 63.1)])
LCE_CHIOSTRO = _LCE([(-17.0, 56.3), (19.2, 59.9), (21.0, 41.9), (22.9, 23.4), (-13.3, 19.8), (-15.2, 38.8)])
LCE_A, LCE_B, LCE_C = _LCE([(-30.95, 12.4), (-34.3, 56.5), (-34.1, 72.4)])
kit.COLORS.update({
    "lce_pietra": (0.85, 0.76, 0.60), "lce_chiara": (0.87, 0.80, 0.69), "lce_bugnato": (0.83, 0.75, 0.63),
    "lce_intonaco": (0.88, 0.82, 0.62), "lce_buio": (0.08, 0.07, 0.06), "lce_vetro": (0.16, 0.17, 0.20),
    "lce_porta": (0.24, 0.15, 0.10), "lce_basolato": (0.66, 0.63, 0.57), "lce_terrazzo": (0.80, 0.77, 0.70),
    "lce_ferro": (0.10, 0.10, 0.11), "lce_persiana": (0.36, 0.24, 0.17)})
kit.TILE.update({"lce_pietra": 3.0, "lce_chiara": 3.0, "lce_bugnato": 2.2, "lce_intonaco": 5.0, "lce_basolato": 5.0, "lce_terrazzo": 6.0})


def lecce_celestini():
    """Palazzo dei Celestini a Lecce (oggi Provincia e Prefettura), accanto a Santa Croce: facciata a due ordini di
    paraste bugnate con le finestre ricche e il portale (dalle foto), corpo e chiostro sulla pianta di OpenStreetMap."""
    C, K, BG, IN, BU, V = "lce_pietra", "lce_chiara", "lce_bugnato", "lce_intonaco", "lce_buio", "lce_vetro"
    PO, BA, TZ, FE, PE = "lce_porta", "lce_basolato", "lce_terrazzo", "lce_ferro", "lce_persiana"
    sol = _collisioni_inizio()
    ZT = 18.0
    ZS = 0.84                                          # le quote sotto sono scritte per 18 m; il palazzo vero è più basso:
    #                                                    il cornicione arriva alla balconata di Santa Croce (dalle foto)

    def fr(a, b, verso):
        h = kit.set_frame(a, b)
        cx, cy, ux, uy, nx, ny = kit.frame
        if (verso[0] - cx) * nx + (verso[1] - cy) * ny < 0:
            h = kit.set_frame(b, a)
        return h

    # 1. Corpo sulla pianta vera, col chiostro aperto; terrazzo e parapetti (plausibili)
    sol(True)
    _tappo(C, LCE_FUORI, [LCE_CHIOSTRO], 0.0, ZT)
    sol(False)
    _tappo(BA, LCE_CHIOSTRO, [], 0.0, 0.03)
    _tappo(TZ, poly_offset(LCE_FUORI, -0.4), [poly_offset(LCE_CHIOSTRO, 0.4)], ZT, ZT + 0.05)
    _tappo(C, LCE_FUORI, [poly_offset(LCE_FUORI, -0.4)], ZT, ZT + 0.6)
    _tappo(C, poly_offset(LCE_CHIOSTRO, 0.4), [LCE_CHIOSTRO], ZT, ZT + 0.6)
    kit.frame = [0, 0, 1, 0, 0, -1]
    for qx, qy in ((-8.0, 33.0), (38.0, 20.0), (40.0, -20.0), (-12.0, -24.0)):       # torrini delle scale
        box(C, qx - 2.0, qx + 2.0, ZT + 0.05, ZT + 2.6, -qy - 1.7, -qy + 1.7)
        box(K, qx - 2.15, qx + 2.15, ZT + 2.6, ZT + 2.75, -qy - 1.85, -qy + 1.85)

    # 2. Facciata ricca a ovest (dalle foto), fino a toccare la chiesa: undici campate, il portale nella quinta
    #    partendo dalla chiesa
    h = fr(LCE_A, LCE_B, (-80.0, -10.0))
    cx, cy, ux, uy = kit.frame[:4]
    s = -1.0 if (LCE_A[0] - cx) * ux + (LCE_A[1] - cy) * uy < 0 else 1.0     # da che parte sta la chiesa
    N = 11
    bay = 2 * h / N
    xp = s * (h - bay * 4.5)
    box(C, *sorted((s * h, s * (h - 4.8))), 0.0, ZT + 0.6, -0.95, 0.0)     # chiude lo scarto della pianta verso la chiesa                           # asse del portale
    box(BG, -h, h, 2.4, ZT, 0.0, 0.1)
    for a, b in ((-h, xp - 1.8), (xp + 1.8, h)):       # zoccolo a specchiature
        box(K, a, b, 0.0, 2.4, 0.0, 0.3)
        box(K, a, b, 0.0, 0.35, 0.3, 0.42)
        box(K, a, b, 2.22, 2.45, 0.3, 0.42)
    for k in range(N):
        xm = -h + bay * (k + 0.5)
        if abs(xm - xp) > 0.5:
            box(BG, xm - bay / 2 + 0.75, xm + bay / 2 - 0.75, 0.65, 1.95, 0.3, 0.34)
    for z0, z1 in ((2.45, 8.5), (10.0, 16.3)):         # paraste bugnate coi capitelli
        nb = int((z1 - z0 - 0.75) / 0.56)
        for k in range(N + 1):
            x = max(-h + 0.5, min(h - 0.5, -h + bay * k))
            for j in range(nb):
                w, dd = (0.47, 0.36) if j % 2 == 0 else (0.4, 0.3)
                box(K, x - w, x + w, z0 + 0.56 * j, z0 + 0.56 * j + 0.53, 0.1, dd)
            zc = z0 + 0.56 * nb
            box(K, x - 0.4, x + 0.4, zc, z1 - 0.12, 0.1, 0.3)
            for sg in (-1, 1):
                disc(K, x + sg * 0.42, z1 - 0.3, 0.17, 0.3, 0.42, seg=8)
            ball(K, x, z1 - 0.42, 0.36, 0.14, seg=5)
            box(K, x - 0.58, x + 0.58, z1 - 0.12, z1, 0.1, 0.46)
            box(K, x - 0.5, x + 0.5, z1, z1 + 1.1, 0.1, 0.44)       # risalto della trabeazione
        box(K, -h, h, z1, z1 + 0.45, 0.1, 0.32)        # architrave, fregio, cornice
        box(BG, -h, h, z1 + 0.45, z1 + 1.05, 0.1, 0.24)
        box(K, -h, h, z1 + 1.05, z1 + 1.22, 0.1, 0.5)
        box(K, -h - 0.1, h + 0.1, z1 + 1.22, z1 + 1.5, 0.1, 0.78)
        for k in range(N):
            for q in (-0.28, 0.0, 0.28):
                disc(K, -h + bay * (k + 0.5 + q), z1 + 0.75, 0.17, 0.24, 0.31, seg=8)
    box(K, -h, h, 17.8, ZT + 0.6, 0.0, 0.14)
    for k in range(N + 1):                             # doccioni
        x = max(-h + 0.5, min(h - 0.5, -h + bay * k))
        tube(K, (x, 17.62, 0.7), (x, 17.5, 1.25), 0.11, 0.07, seg=5)

    def vetri(x, z0, z1):
        box(V, x - 0.62, x + 0.62, z0, z1, 0.02, 0.14)
        box(PO, x - 0.04, x + 0.04, z0, z1, 0.14, 0.17)
        for q in (0.33, 0.66):
            box(PO, x - 0.62, x + 0.62, z0 + (z1 - z0) * q - 0.03, z0 + (z1 - z0) * q + 0.03, 0.14, 0.17)
        for sg in (-1, 1):
            box(K, *sorted((x + sg * 0.62, x + sg * 0.86)), z0, z1, 0.1, 0.34)

    def fin_bassa(x):
        vetri(x, 4.0, 6.7)
        box(K, x - 1.02, x + 1.02, 3.76, 4.0, 0.1, 0.44)                   # davanzale e grembiule a volute
        prism(K, [(x - 0.8, 3.76), (x + 0.8, 3.76), (x + 0.5, 3.05), (x - 0.5, 3.05)], 0.1, 0.22)
        for sg in (-1, 1):
            disc(K, x + sg * 0.72, 3.38, 0.2, 0.1, 0.28, seg=8)
            disc(K, x + sg * 1.0, 6.25, 0.17, 0.1, 0.26, seg=8)          # orecchie della mostra
            disc(K, x + sg * 1.0, 4.5, 0.14, 0.1, 0.26, seg=8)
            box(K, *sorted((x + sg * 0.86, x + sg * 1.0)), 4.5, 6.25, 0.1, 0.2)
        ball(K, x, 3.2, 0.24, 0.16, seg=5)
        box(K, x - 0.95, x + 0.95, 6.7, 6.95, 0.1, 0.36)
        box(BG, x - 0.86, x + 0.86, 6.95, 7.18, 0.1, 0.26)
        box(K, x - 1.05, x + 1.05, 7.18, 7.32, 0.1, 0.46)
        arch_band(K, x, 7.32, 1.05, 0.62, 0.17, 0.1, 0.42, n=4, t0=0.0, t1=1.15)        # timpano curvo spezzato
        arch_band(K, x, 7.32, 1.05, 0.62, 0.17, 0.1, 0.42, n=4, t0=math.pi - 1.15, t1=math.pi)
        lathe(K, x, 0.28, 7.32, [(0.0, 0.16), (0.12, 0.16), (0.2, 0.08), (0.34, 0.2), (0.5, 0.17), (0.6, 0.06), (0.74, 0.0)], seg=6)

    def fin_alta(x):
        vetri(x, 11.7, 14.3)
        box(K, x - 1.0, x + 1.0, 11.46, 11.7, 0.1, 0.42)
        prism(K, [(x - 0.85, 11.46), (x + 0.85, 11.46), (x + 0.45, 10.75), (x - 0.45, 10.75)], 0.1, 0.22)
        for sg in (-1, 1):
            disc(K, x + sg * 0.7, 11.05, 0.2, 0.1, 0.28, seg=8)
            disc(K, x + sg * 1.0, 13.7, 0.2, 0.1, 0.26, seg=8)
            disc(K, x + sg * 0.98, 12.2, 0.14, 0.1, 0.26, seg=8)
            box(K, *sorted((x + sg * 0.86, x + sg * 1.0)), 12.2, 13.7, 0.1, 0.2)
            disc(K, x + sg * 0.62, 15.0, 0.3, 0.1, 0.32, seg=8)          # volute del coronamento
            disc(K, x + sg * 0.62, 15.0, 0.14, 0.32, 0.38, seg=6)
        box(K, x - 0.95, x + 0.95, 14.3, 14.58, 0.1, 0.36)
        box(K, x - 1.05, x + 1.05, 14.58, 14.7, 0.1, 0.44)
        half_disc(K, x, 14.7, 0.42, 0.1, 0.3, seg=8)                     # conchiglia
        ball(K, x, 15.3, 0.26, 0.17, seg=5)
        ball(K, x, 10.9, 0.24, 0.15, seg=5)

    for k in range(N):
        xm = -h + bay * (k + 0.5)
        fin_alta(xm)
        if abs(xm - xp) > 0.5:
            fin_bassa(xm)
    # portale: stipiti, architrave con la tabella (senza scritta), timpano curvo con lo stemma (sagoma)
    box(BU, xp - 1.25, xp + 1.25, 0.0, 4.9, 0.0, 0.08)
    for sg in (-1, 1):
        box(PO, *sorted((xp + sg * 0.03, xp + sg * 1.25)), 0.0, 4.9, 0.08, 0.16)
        for q in range(4):
            box(PE, *sorted((xp + sg * 0.2, xp + sg * 1.08)), 0.35 + 1.13 * q, 1.25 + 1.13 * q, 0.16, 0.2)
        box(K, *sorted((xp + sg * 1.25, xp + sg * 1.8)), 0.0, 4.9, 0.0, 0.5)
        box(K, *sorted((xp + sg * 1.2, xp + sg * 1.9)), 0.0, 0.5, 0.0, 0.6)
        box(K, *sorted((xp + sg * 1.2, xp + sg * 1.9)), 4.55, 4.9, 0.0, 0.6)
        ped = xp + sg * 2.7                            # lampioni sui piedistalli ai lati del portale
        box(K, ped - 0.32, ped + 0.32, 0.0, 0.9, 1.3, 1.94)
        _arredo("street_lamp_01", 340, ped, 0.9 * ZS, 1.62, 0.8)
    box(K, xp - 1.95, xp + 1.95, 4.9, 5.25, 0.0, 0.6)
    box(K, xp - 1.85, xp + 1.85, 5.25, 5.85, 0.0, 0.5)
    box(BU, xp - 1.3, xp + 1.3, 5.33, 5.77, 0.5, 0.53)
    box(K, xp - 2.1, xp + 2.1, 5.85, 6.05, 0.0, 0.72)
    arch_band(K, xp, 6.05, 2.1, 1.0, 0.24, 0.0, 0.7, n=10)
    prism(BG, arc_pts(xp, 6.05, 1.86, 0.76, 0, math.pi, 10), 0.0, 0.2)
    prism(K, [(xp - 0.36, 6.72), (xp + 0.36, 6.72), (xp + 0.36, 6.4), (xp, 6.12), (xp - 0.36, 6.4)], 0.2, 0.34)
    ball(K, xp, 7.25, 0.4, 0.22, seg=6)

    # 3. Ala intonacata a nord della facciata (volume vero; aperture e balcone plausibili, dall'unica foto di scorcio)
    h = fr(LCE_B, LCE_C, (-80.0, 20.0))
    box(IN, -h, h, 0.0, ZT, 0.0, 0.08)
    box(K, -h, h, 0.0, 1.0, 0.08, 0.16)
    box(K, -h, h, 17.4, ZT, 0.0, 0.35)
    box(K, -h, h, 11.6, 11.8, 0.08, 0.2)
    _portone(0.0, 0.9, 3.6, 0.08, False, K, PO)
    prism(K, [(-1.4, 3.95), (1.4, 3.95), (0.0, 4.6)], 0.08, 0.3)
    box(K, -3.2, 3.2, 6.0, 6.2, 0.08, 1.1)             # balcone
    for q in range(13):
        box(K, -3.1 + 0.5 * q, -2.96 + 0.5 * q, 6.2, 7.0, 0.95, 1.07)
    box(K, -3.2, 3.2, 7.0, 7.12, 0.92, 1.1)
    for x in (-4.6, -1.6, 1.6, 4.6):
        _finestra(x, 6.25 if abs(x) < 2 else 7.0, 9.3, 0.55, 0.08, K, PE)
        _finestra(x, 13.0, 14.6, 0.5, 0.08, K, V)
        if abs(x) > 2:
            _finestra(x, 1.9, 3.5, 0.5, 0.08, K, V)

    # 4. Altri lati sulla strada: finestre semplici in due file, marcapiano, cornicione (plausibili)
    n = len(LCE_FUORI)
    for i in range(n):
        a, b = LCE_FUORI[i], LCE_FUORI[(i + 1) % n]
        if math.dist(a, b) < 7.0 or max(a[1], b[1]) < -26.5 or (max(a[0], b[0]) < -18.0 and min(a[1], b[1]) > -29.0 and max(a[1], b[1]) < 28.0):
            continue                                   # lati corti, lati contro la chiesa, facciata e ala già fatte
        h = _lato(LCE_FUORI, i)
        box(K, -h, h, 0.0, 1.0, 0.0, 0.1)
        box(K, -h, h, 9.4, 9.7, 0.0, 0.16)
        box(K, -h, h, 17.5, ZT, 0.0, 0.3)
        m = max(1, int(2 * h / 4.6))
        for k in range(m):
            x = -h + 2 * h * (k + 0.5) / m
            _finestra(x, 3.4, 5.4, 0.55, 0.0, K, V)
            _finestra(x, 11.6, 13.8, 0.55, 0.0, K, V)

    # 5. Chiostro: portici ad archi e finestre sopra (c'è davvero; numero e misura degli archi stimati)
    for i in range(len(LCE_CHIOSTRO)):
        h = _lato(LCE_CHIOSTRO, i, interno=True)
        box(K, -h, h, 8.6, 8.9, 0.0, 0.2)
        box(K, -h, h, 17.5, ZT, 0.0, 0.25)
        m = max(1, int(round(2 * h / 4.5)))
        for k in range(m):
            x = -h + 2 * h * (k + 0.5) / m
            _finestra_arco(x, 0.0, 4.2, 1.55, 0.0, K, BU)
            _finestra(x, 11.2, 13.4, 0.6, 0.0, K, V)
        for k in range(m + 1):
            x = max(-h + 0.3, min(h - 0.3, -h + 2 * h * k / m))
            box(K, x - 0.3, x + 0.3, 0.0, 8.6, 0.0, 0.22)

    ob = kit.build("lecce_celestini")
    _collisioni_fine("lecce_celestini_collisioni")
    for me in (ob.data, bpy.data.meshes["lecce_celestini_collisioni"]):
        for v in me.vertices:
            v.co.z *= ZS
    _posa_arredi()
    immagini = _pietre_texture("lecce_celestini_", 1695, {
        "lce_pietra": ("conci", 256, 12, 5, 0.06, 0.88, 0.05), "lce_chiara": ("conci", 256, 6, 2, 0.03, 0.94, 0.04),
        "lce_bugnato": ("conci", 256, 8, 4, 0.06, 0.74, 0.05), "lce_basolato": ("conci", 256, 8, 5, 0.05, 0.82, 0.06),
        "lce_intonaco": ("rumore", 256, 0.03, 0.004), "lce_terrazzo": ("conci", 128, 6, 3, 0.03, 0.93, 0.07)})
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

TRI_PAL = [(17.7, 32.5), (-33.7, 0.8), (-43.7, 19.4), (-9.4, 47.8), (7.7, 61.8), (19.9, 44.5)]
TRI_CORTE = [(5.3, 37.3), (-4.0, 49.9), (-16.5, 39.8), (-9.3, 27.8)]
TRI_TORRE = [(20.6, 29.0), (31.1, 36.2), (23.6, 47.2), (13.1, 40.0)]
TRI_PIAZZA = [(7.5, 10.3), (5.8, 8.2), (5.0, 5.6), (4.7, 3.2), (5.3, 0.7), (12.2, -10.6), (14.3, -11.9), (17.3, -12.2), (20.4, -12.2),
              (41.8, 0.9), (44.2, 2.5), (45.6, 4.7), (46.4, 7.1), (46.0, 10.0), (37.2, 23.6), (35.5, 24.9), (32.8, 25.1), (30.0, 24.4)]
TRI_STRISCIA = [(-33.7, 0.8), (17.7, 32.5), (20.6, 29.0), (22.1, 26.7), (-30.3, -4.7)]
kit.COLORS.update({
    "tri_carparo": (0.83, 0.71, 0.52), "tri_rustico": (0.72, 0.66, 0.55), "tri_chiara": (0.90, 0.86, 0.76),
    "tri_intonaco": (0.93, 0.88, 0.72), "tri_buio": (0.08, 0.07, 0.06), "tri_vetro": (0.15, 0.18, 0.22),
    "tri_infisso": (0.20, 0.17, 0.15), "tri_ferro": (0.10, 0.10, 0.11), "tri_basolato": (0.68, 0.65, 0.59),
    "tri_terrazzo": (0.80, 0.77, 0.70), "tri_marmo": (0.88, 0.87, 0.84), "tri_bronzo": (0.22, 0.27, 0.22),
    "tri_verde": (0.10, 0.50, 0.25),
    "tri_rame": (0.36, 0.30, 0.26), "tri_bianco": (0.93, 0.93, 0.92), "tri_rosso": (0.78, 0.13, 0.15), "tri_blu": (0.10, 0.20, 0.60), "tri_legno": (0.30, 0.19, 0.12)})
kit.TILE.update({"tri_carparo": 3.0, "tri_rustico": 3.0, "tri_chiara": 3.0, "tri_intonaco": 5.0, "tri_basolato": 5.0,
                 "tri_terrazzo": 6.0, "tri_marmo": 4.0})


def tricase_palazzo_gallone():
    """Palazzo Gallone a Tricase con Piazza Pisanelli: pianta di OpenStreetMap; facciata sulla piazza, torrione a scarpa,
    portale e monumento a Pisanelli dalle foto. Lati sul retro e corte: plausibili."""
    C, R, K, IN, BU, V = "tri_carparo", "tri_rustico", "tri_chiara", "tri_intonaco", "tri_buio", "tri_vetro"
    NF, FE, BA, TZ, MA, BR = "tri_infisso", "tri_ferro", "tri_basolato", "tri_terrazzo", "tri_marmo", "tri_bronzo"
    sol = _collisioni_inizio()
    ZP, ZA = 16.5, 5.6                                 # cornicione del palazzo, soffitto dell'androne

    def fr(a, b, verso):
        h = kit.set_frame(a, b)
        cx, cy, ux, uy, nx, ny = kit.frame
        if (verso[0] - cx) * nx + (verso[1] - cy) * ny < 0:
            h = kit.set_frame(b, a)
        return h

    def mondo(cx=0.0, cy=0.0, ux=1.0, uy=0.0):
        kit.frame[:] = [cx, cy, ux, uy, uy, -ux]

    def finestra(x, z0, z1, hw, ricca=True, d=0.0):
        box(V, x - hw, x + hw, z0, z1, d - 0.05, d + 0.03)
        box(NF, x - 0.04, x + 0.04, z0, z1, d + 0.03, d + 0.06)
        box(NF, x - hw, x + hw, z0 + (z1 - z0) * 0.62, z0 + (z1 - z0) * 0.62 + 0.06, d + 0.03, d + 0.06)
        for sg in (-1, 1):
            box(K, *sorted((x + sg * hw, x + sg * (hw + 0.24))), z0, z1, d, d + 0.12)
        box(K, x - hw - 0.24, x + hw + 0.24, z1, z1 + 0.24, d, d + 0.12)
        box(K, x - hw - 0.4, x + hw + 0.4, z0 - 0.2, z0, d, d + 0.3)                 # davanzale
        box(K, x - hw - 0.34, x + hw + 0.34, z0 - 0.26, z0 - 0.2, d, d + 0.2)      # sottodavanzale
        for sg in (-1, 1):                             # battuta interna della mostra
            box(K, *sorted((x + sg * (hw - 0.05), x + sg * hw)), z0, z1, d + 0.03, d + 0.09)
        box(K, x - hw, x + hw, z1 - 0.05, z1, d + 0.03, d + 0.09)
        if ricca:
            for sg in (-1, 1):                         # orecchie della mostra
                box(K, *sorted((x + sg * (hw + 0.24), x + sg * (hw + 0.34))), z1 - 0.22, z1 + 0.24, d, d + 0.12)
            box(K, x - hw - 0.24, x + hw + 0.24, z1 + 0.24, z1 + 0.5, d, d + 0.08)   # fregio e cornice
            box(K, x - hw - 0.34, x + hw + 0.34, z1 + 0.44, z1 + 0.5, d, d + 0.2)
            box(K, x - hw - 0.42, x + hw + 0.42, z1 + 0.5, z1 + 0.6, d, d + 0.3)
            box(K, x - hw - 0.48, x + hw + 0.48, z1 + 0.6, z1 + 0.68, d, d + 0.38)
            for sg in (-1, 1):
                box(K, *sorted((x + sg * (hw + 0.02), x + sg * (hw + 0.22))), z0 - 0.5, z0 - 0.2, d, d + 0.2)

    def grata(x, z0, z1, hw, d=0.0):
        box(BU, x - hw, x + hw, z0, z1, d - 0.05, d + 0.02)
        for sg in (-1, 1):
            box(K, *sorted((x + sg * hw, x + sg * (hw + 0.14))), z0 - 0.14, z1 + 0.14, d, d + 0.08)
        for z in (z0 - 0.14, z1):
            box(K, x - hw, x + hw, z, z + 0.14, d, d + 0.08)
        for q in range(1, 4):
            box(FE, x - hw + 2 * hw * q / 4 - 0.02, x - hw + 2 * hw * q / 4 + 0.02, z0, z1, d + 0.04, d + 0.07)
        for q in range(1, 3):
            box(FE, x - hw, x + hw, z0 + (z1 - z0) * q / 3 - 0.02, z0 + (z1 - z0) * q / 3 + 0.02, d + 0.04, d + 0.07)

    def porticina(x, hw=0.55, zt=2.2, d=0.0):
        box("tri_legno", x - hw, x + hw, 0.0, zt, d - 0.05, d + 0.03)
        for sg in (-1, 1):
            box(K, *sorted((x + sg * hw, x + sg * (hw + 0.16))), 0.0, zt + 0.16, d, d + 0.08)
        box(K, x - hw, x + hw, zt, zt + 0.16, d, d + 0.08)

    def cornicione(h, dentelli=True):
        box(K, -h, h, ZP - 1.3, ZP - 1.14, 0.0, 0.1)
        box(K, -h, h, ZP - 0.55, ZP - 0.2, 0.0, 0.42)
        box(K, -h, h, ZP - 0.2, ZP + 0.6, 0.0, 0.14)
        if dentelli:
            n = int(2 * h / 0.56)
            for k in range(n):
                x = -h + 2 * h * (k + 0.5) / n
                box(K, x - 0.13, x + 0.13, ZP - 0.82, ZP - 0.55, 0.0, 0.26)

    def figura(mat, cx, cy, z0, hf, verso, braccia, cappotto, barba=False):
        """statua di bronzo in piedi (figura in posa, non un ritratto): corpo da uno scheletro, poi abito modellato sopra
        (maniche, calzoni, giacca o cappotto con risvolti, bottoni e tasche), mani con le dita, testa con il viso.
        verso = direzione in cui guarda; braccia = {lato: (gomito, polso, mano)} in metri (x a destra della figura,
        y in avanti, z dai piedi) per una figura di 1,75 m."""
        k = hf / 1.75
        ln = math.hypot(*verso)
        fx, fy = verso[0] / ln, verso[1] / ln
        rx, ry = fy, -fx

        def M(x, y, z):
            return (cx + (rx * x + fx * y) * k, cy + (ry * x + fy * y) * k, z0 + z * k)

        def R(r):
            return tuple(q * k for q in r) if isinstance(r, tuple) else r * k

        def T(q):                                      # punto della figura -> (x, z, d) del riferimento
            return (q[0] * k, z0 + q[2] * k, -q[1] * k)

        def tb(a, b, r0, r1=None, seg=8):
            tube(mat, T(a), T(b), r0 * k, (r0 if r1 is None else r1) * k, seg=seg)

        def pl(x, y, z, r, seg=6):
            ball(mat, x * k, z0 + z * k, -y * k, r * k, seg=seg)

        def bx(x0, x1, zz0, zz1, y0, y1):
            box(mat, x0 * k, x1 * k, z0 + zz0 * k, z0 + zz1 * k, -y1 * k, -y0 * k)
        L = {"bacino": (0.0, 0.0, 0.95, (0.17, 0.12)), "vita": (0.0, 0.0, 1.1, (0.15, 0.11)), "petto": (0.0, 0.0, 1.34, (0.19, 0.125)),
             "collo": (0.0, 0.0, 1.5, 0.055), "testa": (0.0, 0.01, 1.56, 0.07)}
        bones = [("bacino", "vita"), ("vita", "petto"), ("petto", "collo"), ("collo", "testa")]
        for lato, sg in (("d", 1), ("s", -1)):
            g, po, ma = braccia[lato]
            L.update({"anca_" + lato: (sg * 0.1, 0.0, 0.9, 0.1), "ginocchio_" + lato: (sg * 0.115, 0.02 + 0.03 * sg, 0.5, 0.078),
                      "caviglia_" + lato: (sg * 0.125, 0.03 * sg, 0.1, 0.058), "piede_" + lato: (sg * 0.14, 0.15 + 0.03 * sg, 0.045, (0.05, 0.04)),
                      "spalla_" + lato: (sg * 0.215, 0.0, 1.43, 0.072), "gomito_" + lato: (*g, 0.055),
                      "polso_" + lato: (*po, 0.04), "mano_" + lato: (*ma, (0.05, 0.028))})
            bones += [("bacino", "anca_" + lato), ("anca_" + lato, "ginocchio_" + lato), ("ginocchio_" + lato, "caviglia_" + lato),
                      ("caviglia_" + lato, "piede_" + lato), ("petto", "spalla_" + lato), ("spalla_" + lato, "gomito_" + lato),
                      ("gomito_" + lato, "polso_" + lato), ("polso_" + lato, "mano_" + lato)]
        kit.skin_body(mat, {n: (*M(*v[:3]), R(v[3])) for n, v in L.items()}, bones, "bacino", subdiv=2, ratio=0.5)
        vecchio = list(kit.frame)
        kit.frame[:] = [cx, cy, rx, ry, -fx, -fy]      # d = dietro la figura

        # abito: giacca o cappotto, con le pieghe in basso
        zc = 0.56 if cappotto else 0.84
        prof = [(zc, 0.2 + (1.1 - zc) * 0.07), (zc + 0.02, 0.21 + (1.1 - zc) * 0.07), (0.95, 0.215), (1.1, 0.2), (1.24, 0.235),
                (1.34, 0.25), (1.44, 0.2), (1.5, 0.08)]
        SQ = 0.62

        def davanti(z):                                # quanto sporge l'abito davanti, a quota z
            for (za, ra), (zb, rb) in zip(prof, prof[1:]):
                if za <= z <= zb:
                    return (ra + (rb - ra) * (z - za) / (zb - za)) * SQ
            return prof[-1][1] * SQ
        lathe(mat, 0.0, 0.0, z0, prof, k, 16, SQ, (8, 0.06, zc + 0.4) if cappotto else (6, 0.03, zc + 0.15))
        lathe(mat, 0.0, 0.0, z0, [(zc - 0.004, 0.19 + (1.1 - zc) * 0.07), (zc + 0.02, 0.215 + (1.1 - zc) * 0.07)], k, 16, SQ)   # orlo
        zb0 = zc + 0.04
        bx(0.012, 0.05, zb0, 1.2, davanti(1.0) - 0.02, davanti(1.0) + 0.012)               # sormonto del davanti
        for q in range(4 if cappotto else 2):          # bottoni in due file
            zq = 1.14 - 0.12 * q
            for xq in (0.075, -0.035):
                pl(xq, davanti(zq) - 0.004, zq, 0.014, seg=6)
        for sg in (-1, 1):                             # risvolti, bavero, tasche con la patta
            prism(mat, [(sg * 0.015 * k, z0 + 1.2 * k), (sg * 0.135 * k, z0 + 1.4 * k), (sg * 0.1 * k, z0 + 1.45 * k), (sg * 0.03 * k, z0 + 1.47 * k)],
                  -(davanti(1.34) + 0.025) * k, -(davanti(1.34) - 0.03) * k)
            prism(mat, [(sg * 0.045 * k, z0 + 1.455 * k), (sg * 0.125 * k, z0 + 1.43 * k), (sg * 0.13 * k, z0 + 1.5 * k), (sg * 0.06 * k, z0 + 1.52 * k)],
                  -0.115 * k, -0.07 * k)
            zt = 0.9 if cappotto else 0.98
            bx(*sorted((sg * 0.075, sg * 0.185)), zt, zt + 0.045, davanti(zt) - 0.04, davanti(zt) + 0.006)
            bx(*sorted((sg * 0.08, sg * 0.18)), zt - 0.012, zt, davanti(zt) - 0.04, davanti(zt) + 0.002)
        bx(-0.1, 0.1, 1.455, 1.53, -0.105, -0.07)                                          # bavero dietro il collo
        lathe(mat, 0.0, 0.0, z0 + 1.45 * k, [(0.0, 0.07), (0.05, 0.066), (0.07, 0.06)], k, 10, 1.0)   # colletto della camicia
        if cappotto:                                   # fiocco della cravatta, martingala e spacco dietro
            for sg in (-1, 1):
                prism(mat, [(0.0, z0 + 1.44 * k), (sg * 0.06 * k, z0 + 1.465 * k), (sg * 0.06 * k, z0 + 1.415 * k)], -0.105 * k, -0.085 * k)
            pl(0.0, 0.098, 1.44, 0.014)
            bx(-0.12, 0.12, 1.06, 1.1, -davanti(1.08) - 0.008, -davanti(1.08) + 0.03)
            for xq in (-0.1, 0.1):
                pl(xq, -davanti(1.08) - 0.006, 1.08, 0.013)
            bx(-0.006, 0.006, zc + 0.02, 0.98, -davanti(0.8) - 0.012, -davanti(0.8) + 0.03)
        else:                                          # croce sul petto (dalla foto)
            bx(-0.012, 0.012, 1.2, 1.31, 0.1, davanti(1.25) + 0.012)
            bx(-0.04, 0.04, 1.265, 1.285, 0.1, davanti(1.25) + 0.012)

        # maniche con il polsino, mani con le dita; calzoni e scarpe col tacco
        for lato, sg in (("d", 1), ("s", -1)):
            g, po, ma = braccia[lato]
            sp = (sg * 0.2, 0.0, 1.385)
            pl(sg * 0.195, 0.0, 1.385, 0.074, seg=8)
            tb(sp, g, 0.073, 0.066)
            pl(*g, 0.067, seg=8)
            tb(g, po, 0.066, 0.052)
            v = [po[q] - g[q] for q in range(3)]
            lv = math.sqrt(sum(c * c for c in v)) or 1.0
            v = [c / lv for c in v]
            tb([po[q] - v[q] * 0.045 for q in range(3)], po, 0.058, 0.058)                 # polsino
            tb(po, [po[q] + v[q] * 0.012 for q in range(3)], 0.045, 0.04)
            w = [ma[q] - po[q] for q in range(3)]
            lw = math.sqrt(sum(c * c for c in w)) or 1.0
            w = [c / lw for c in w]
            lat = [w[1] * 1.0 - w[2] * 0.0, w[2] * 0.0 - w[0] * 1.0, 0.0]                  # di fianco al palmo
            ll = math.hypot(lat[0], lat[1]) or 1.0
            lat = [c / ll for c in lat]
            if abs(w[2]) > 0.8:                        # mano che pende: le dita stanno una accanto all'altra in avanti
                lat = [0.0, 1.0, 0.0]
            tb(po, ma, 0.036, 0.044)
            for q in (-1.5, -0.5, 0.5, 1.5):           # dita
                a = [ma[c] + lat[c] * 0.017 * q for c in range(3)]
                m2 = [a[c] + w[c] * 0.045 + lat[c] * 0.004 * q for c in range(3)]
                b = [m2[c] + w[c] * 0.035 - (0.012 if abs(w[2]) < 0.8 else 0.0) * (c == 2) for c in range(3)]
                tb(a, m2, 0.0105, 0.0095, seg=5)
                tb(m2, b, 0.0095, 0.008, seg=5)
            a = [po[c] + w[c] * 0.03 + lat[c] * 0.035 * sg for c in range(3)]              # pollice
            tb(a, [a[c] + w[c] * 0.05 + lat[c] * 0.03 * sg for c in range(3)], 0.013, 0.01, seg=5)
            an, gi, ca = (sg * 0.1, 0.0, 0.92), (sg * 0.115, 0.02 + 0.03 * sg, 0.5), (sg * 0.125, 0.03 * sg, 0.09)
            tb(an, gi, 0.105, 0.088)
            pl(*gi, 0.089, seg=8)
            tb(gi, ca, 0.088, 0.076)
            tb(ca, (ca[0], ca[1], ca[2] - 0.03), 0.08, 0.08)                              # risvolto dei calzoni
            lathe(mat, sg * 0.127 * k, -(0.055 + 0.03 * sg) * k, z0, [(0.0, 0.06), (0.025, 0.064), (0.06, 0.058), (0.09, 0.04), (0.1, 0.0)], k, 10, 2.15)
            bx(sg * 0.127 - 0.05, sg * 0.127 + 0.05, 0.0, 0.03, 0.03 * sg - 0.085, 0.03 * sg - 0.01)      # tacco

        # testa: cranio, mascella, zigomi, arcate, occhi con le palpebre, naso, labbra, orecchie
        lathe(mat, 0.0, -0.012 * k, z0 + 1.49 * k, [(0.0, 0.05), (0.03, 0.068), (0.07, 0.084), (0.12, 0.096), (0.17, 0.1), (0.21, 0.09),
                                                    (0.24, 0.062), (0.255, 0.03), (0.26, 0.0)], k, 14, 1.18)
        lathe(mat, 0.0, -0.05 * k, z0 + 1.5 * k, [(0.0, 0.03), (0.02, 0.05), (0.06, 0.066), (0.1, 0.07)], k, 10, 1.0)     # mascella e mento
        tb((0.0, 0.108, 1.672), (0.0, 0.135, 1.612), 0.011, 0.016, seg=6)                  # dorso del naso
        pl(0.0, 0.136, 1.606, 0.019)
        for sg in (-1, 1):
            pl(sg * 0.016, 0.127, 1.6, 0.012, seg=5)                                       # narici
            pl(sg * 0.056, 0.088, 1.622, 0.02)                                             # zigomi
            pl(sg * 0.036, 0.107, 1.652, 0.014)                                            # occhi
            tb((sg * 0.014, 0.112, 1.668), (sg * 0.07, 0.097, 1.672), 0.011, 0.008, seg=5)  # sopracciglia
            tb((sg * 0.018, 0.108, 1.659), (sg * 0.056, 0.1, 1.657), 0.006, 0.005, seg=4)   # palpebre
            bx(*sorted((sg * 0.094, sg * 0.108)), 1.59, 1.665, -0.03, 0.012)               # orecchie
            bx(*sorted((sg * 0.1, sg * 0.114)), 1.61, 1.655, -0.038, -0.01)
        tb((-0.03, 0.118, 1.572), (0.03, 0.118, 1.572), 0.008, seg=5)                      # labbra
        tb((-0.024, 0.116, 1.56), (0.024, 0.116, 1.56), 0.009, seg=5)
        if barba:                                      # calvo in cima, capelli ai lati e dietro; barba piena, baffi, basette
            for q in range(9):
                a = math.radians(75 + 26.25 * q)
                pl(0.09 * math.sin(a), 0.102 * math.cos(a) - 0.012, 1.615 + 0.015 * math.sin(q * 1.9), 0.032)
                pl(0.086 * math.sin(a), 0.098 * math.cos(a) - 0.012, 1.66, 0.027)
            lathe(mat, 0.0, -0.08 * k, z0 + 1.4 * k, [(0.0, 0.012), (0.03, 0.04), (0.07, 0.064), (0.11, 0.076), (0.14, 0.07), (0.155, 0.045)],
                  k, 10, 0.8, (7, 0.08, 0.11))
            for sg in (-1, 1):
                tb((0.0, 0.132, 1.588), (sg * 0.062, 0.112, 1.572), 0.017, 0.008, seg=5)
                bx(*sorted((sg * 0.082, sg * 0.099)), 1.545, 1.625, 0.02, 0.065)
        else:                                          # capelli corti con la riga, basette
            lathe(mat, 0.0, 0.0, z0 + 1.66 * k, [(0.0, 0.104), (0.04, 0.1), (0.075, 0.075), (0.095, 0.04), (0.1, 0.0)], k, 12, 1.15)
            bx(-0.085, 0.085, 1.69, 1.715, 0.07, 0.112)
            for sg in (-1, 1):
                bx(*sorted((sg * 0.088, sg * 0.102)), 1.63, 1.67, 0.0, 0.05)
        kit.frame[:] = vecchio

    # 1. Corpo del palazzo sulla pianta vera, con la corte; sotto, l'androne passante dal portale alla corte
    hF = kit.set_frame(TRI_PAL[1], TRI_PAL[0])         # facciata sulla piazza: x da ovest (-) a est (+, verso il torrione)
    XP = 9.0                                           # asse del portale (stimato: è coperto dal monumento nella foto)
    FR = list(kit.frame)
    e0, e1, w1, w0 = (kit.P(XP + 2.0, 0, 0)[:2], kit.P(XP + 2.0, 0, -10.8)[:2], kit.P(XP - 2.0, 0, -10.6)[:2], kit.P(XP - 2.0, 0, 0)[:2])
    basso = [TRI_PAL[0], e0, e1] + TRI_CORTE + [w1, w0] + TRI_PAL[1:]
    sol(True)
    _tappo(C, basso, [], 0.0, ZA)
    _tappo(C, TRI_PAL, [TRI_CORTE], ZA, ZP)
    sol(False)
    _tappo(TZ, poly_offset(TRI_PAL, -0.4), [poly_offset(TRI_CORTE, 0.4)], ZP, ZP + 0.05)
    _tappo(C, TRI_PAL, [poly_offset(TRI_PAL, -0.4)], ZP, ZP + 0.6)
    _tappo(C, poly_offset(TRI_CORTE, 0.4), [TRI_CORTE], ZP, ZP + 0.6)
    _tappo(BA, TRI_CORTE, [], 0.0, 0.03)
    _tappo(BA, [w0, w1, e1, e0], [], 0.0, 0.03)
    _tappo(K, poly_offset(TRI_PAL, 0.05), [poly_offset(TRI_PAL, -0.45)], ZP + 0.6, ZP + 0.68)     # copertina del parapetto
    mondo()
    for qx, qy in ((-22.0, 12.0), (-8.0, 20.0), (-28.0, 22.0), (-12.0, 38.0), (12.0, 34.0), (6.0, 52.0)):     # comignoli (plausibili)
        box(C, qx - 0.45, qx + 0.45, ZP + 0.05, ZP + 1.5, -qy - 0.35, -qy + 0.35)
        box(K, qx - 0.55, qx + 0.55, ZP + 1.5, ZP + 1.6, -qy - 0.45, -qy + 0.45)
        box(K, qx - 0.4, qx + 0.4, ZP + 1.75, ZP + 1.85, -qy - 0.3, -qy + 0.3)
        for sx, sy in ((-0.36, -0.26), (0.36, -0.26), (-0.36, 0.26), (0.36, 0.26)):
            box(C, qx + sx - 0.05, qx + sx + 0.05, ZP + 1.6, ZP + 1.75, -qy - sy - 0.05, -qy - sy + 0.05)
    for qx, qy in ((-30.0, 14.0), (-2.0, 52.0)):         # torrini delle scale sul terrazzo (plausibili)
        box(C, qx - 1.8, qx + 1.8, ZP + 0.05, ZP + 2.5, -qy - 1.6, -qy + 1.6)
        box(K, qx - 1.95, qx + 1.95, ZP + 2.5, ZP + 2.65, -qy - 1.75, -qy + 1.75)

    # 2. Facciata sulla piazza (dalle foto): finestre irregolari su tre file, portale ad arco, cornicione a dentelli
    kit.frame[:] = FR
    h = hF
    box(BA, -h, h, 0.0, 0.16, 0.0, 0.9)                # gradino lungo il muro
    cornicione(h)
    for x in (29.0, 21.7, 16.1, XP, 2.0, -5.0, -12.0, -19.0, -26.0):
        finestra(x, 7.2 if x < 28 else 6.6, 9.8 if x < 28 else 9.2, 0.75)
    for x in (21.7, 16.1, XP):
        finestra(x, 12.5, 14.1, 0.6, ricca=False)
    for sg in (-1, 1):
        finestra(25.6 + sg * 0.55, 7.7, 9.1, 0.36, ricca=False)       # finestrella doppia
    disc(K, 21.7, 11.3, 0.42, 0.0, 0.1, seg=10)        # oculo
    disc(BU, 21.7, 11.3, 0.26, 0.1, 0.12, seg=10)
    finestra(29.0, 3.2, 5.4, 0.7)
    finestra(21.7, 4.7, 5.7, 0.5, ricca=False)
    finestra(16.1, 4.2, 5.1, 0.45, ricca=False)
    for x in (-1.5, -15.5):
        grata(x, 3.7, 4.5, 0.4)
    for x in (-8.5, -22.0):
        porticina(x)
    # portale: piedritti a conci, imposte, arco a cunei con la chiave, cancello di ferro aperto, androne a botte
    for sg in (-1, 1):
        for q in range(8):                             # conci dei piedritti, alterni
            dd = 0.14 if q % 2 == 0 else 0.19
            box(K, *sorted((XP + sg * 2.0, XP + sg * (2.6 if q % 2 == 0 else 2.72))), 0.4 * q, 0.4 * q + 0.385, -0.6, dd)
        box(K, *sorted((XP + sg * 1.95, XP + sg * 2.78)), 3.2, 3.3, -0.6, 0.22)
        box(K, *sorted((XP + sg * 1.92, XP + sg * 2.84)), 3.3, 3.4, -0.6, 0.28)
        box(K, *sorted((XP + sg * 1.98, XP + sg * 2.7)), 0.0, 0.3, -0.6, 0.24)       # basi
        xa = XP + sg * 1.93                            # anta aperta contro il muro dell'androne
        for z in (0.12, 1.6, 3.1):
            box(FE, xa - 0.03, xa + 0.03, z, z + 0.07, -2.6, -0.7)
        for q in range(11):
            dq = -0.7 - 0.19 * q
            box(FE, xa - 0.018, xa + 0.018, 0.12, 3.45, dq - 0.018, dq + 0.018)
            prism(FE, [(xa - 0.035, 3.45), (xa + 0.035, 3.45), (xa, 3.62)], dq - 0.012, dq + 0.012)
        for q in range(5):                             # riccioli tra le traverse
            disc(FE, xa, 1.42, 0.085, -0.9 - 0.38 * q, -0.88 - 0.38 * q, seg=6)
        # porte dell'androne con la mostra chiara e l'arco cieco sopra (dalla foto)
        xw = XP + sg * 2.0
        box("tri_legno", *sorted((xw, xw - sg * 0.03)), 0.3, 2.6, -6.3, -5.0)
        box(K, *sorted((xw, xw - sg * 0.1)), 0.3, 2.82, -6.52, -6.3)
        box(K, *sorted((xw, xw - sg * 0.1)), 0.3, 2.82, -5.0, -4.78)
        box(K, *sorted((xw, xw - sg * 0.1)), 2.6, 2.82, -6.3, -5.0)
        box(K, *sorted((xw, xw - sg * 0.16)), 0.1, 0.3, -6.4, -4.9)
        box(K, *sorted((xw, xw - sg * 0.07)), 3.3, 3.42, -9.8, -0.6)          # cornice d'imposta della volta
    arch_band(C, XP, 3.4, 3.2, 3.2, 1.2, -0.5, 0.0, n=12)
    for q in range(13):                                # cunei dell'arco, alterni
        t0, t1 = math.pi * q / 13, math.pi * (q + 1) / 13
        arch_band(K, XP, 3.4, 2.6 if q % 2 else 2.72, 2.6 if q % 2 else 2.72, 0.6 if q % 2 else 0.72, -0.6, 0.14 if q % 2 else 0.19,
                  n=1, t0=t0 + 0.006, t1=t1 - 0.006)
    prism(K, [(XP - 0.2, 5.3), (XP + 0.2, 5.3), (XP + 0.3, 6.0), (XP - 0.3, 6.0)], 0.0, 0.3)       # chiave
    arch_band(IN, XP, 3.4, 2.25, 2.25, 0.25, -10.0, -0.6, n=10)                                   # volta a botte
    for q in (-3.4, -6.9):                             # arconi della volta
        arch_band(K, XP, 3.4, 2.02, 2.02, 0.12, q - 0.25, q + 0.25, n=10)
    box(K, XP - 1.0, XP + 1.0, 6.0, 6.08, 0.0, 0.16)
    tube(FE, (XP + 2.9, 3.6, 0.05), (XP + 2.9, 3.6, 0.5), 0.02, seg=4)          # targa tonda su braccio
    disc("tri_bianco", XP + 2.9, 3.35, 0.24, 0.48, 0.5, seg=10)
    # cartello su palo e bacheca accanto al portale (senza scritte)
    tube(FE, (XP - 3.3, 0.0, 0.9), (XP - 3.3, 1.5, 0.9), 0.025, seg=5)
    box(FE, XP - 3.62, XP - 2.98, 1.5, 2.45, 0.87, 0.93)
    box("tri_bianco", XP - 3.57, XP - 3.03, 1.55, 2.4, 0.93, 0.94)
    for x in (-10.0, -23.4):                           # insegne azzurre a centina vicino alle porticine
        tube(FE, (x, 0.0, 0.5), (x, 1.2, 0.5), 0.03, seg=5)
        box("tri_blu", x - 0.32, x + 0.32, 1.2, 2.3, 0.47, 0.53)
        half_disc("tri_blu", x, 2.3, 0.32, 0.47, 0.53, seg=8)
        box("tri_bianco", x - 0.25, x + 0.25, 1.3, 2.25, 0.53, 0.54)
    for x in (-29.3, 12.6, 27.4):                      # pluviali
        tube("tri_rame", (x, 0.3, 0.12), (x, ZP - 0.6, 0.12), 0.06, seg=6)
        for z in (2.0, 6.0, 10.0, 14.0):
            box(FE, x - 0.09, x + 0.09, z, z + 0.05, 0.0, 0.2)
    for x in (-16.0, 4.0, 23.9):                       # lanterne a muro
        _lanterna(x, 5.0)
    n = 9
    for k in range(n):                                 # doccioni sotto il cornicione
        x = -h + 2 * h * (k + 0.5) / n
        tube(K, (x, ZP - 1.0, 0.0), (x, ZP - 1.1, 0.75), 0.09, 0.06, seg=5)
    box(K, XP - 0.75, XP + 0.75, 6.05, 6.5, 0.0, 0.08)
    for sg, cols in ((-1, ("tri_verde", "tri_bianco", "tri_rosso")), (1, ("tri_blu", "tri_blu", "tri_blu"))):
        x0 = XP - 3.6
        tube(FE, (x0, 4.0, 0.1), (x0 + sg * 0.45, 5.7, 1.5), 0.025, seg=4)
        for q, cc in enumerate(cols):
            a = 0.62 + 0.12 * q
            b = a + 0.12
            box(cc, *sorted((x0 + sg * 0.45 * a + sg * 0.02, x0 + sg * 0.45 * b + sg * 0.02)), 4.0 + 1.7 * a - 0.75, 4.0 + 1.7 * b,
                0.1 + 1.4 * a, 0.12 + 1.4 * a)
    # verso la corte: arco dell'androne
    arch_band(C, XP, 3.4, 3.2, 3.2, 1.2, -10.5, -10.0, n=12)

    # 3. Torrione a sud-est (dalla foto): scarpa, due cordoni, beccatelli, parapetto, garitta d'angolo
    sol(True)
    b0 = poly_offset(TRI_TORRE, 1.7)
    kit.add(R, [(x, y, 0.0) for x, y in b0] + [(x, y, 4.8) for x, y in TRI_TORRE],
            [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    _tappo(R, TRI_TORRE, [], 4.8, 16.6)
    sol(False)
    import random
    rnd = random.Random(1406)
    _tappo(R, poly_offset(TRI_TORRE, 0.4), [poly_offset(TRI_TORRE, -0.45)], 16.6, 18.5)
    _tappo(TZ, TRI_TORRE, [], 16.6, 16.7)
    for i in range(4):
        a, b = TRI_TORRE[i], TRI_TORRE[(i + 1) % 4]
        ht = kit.set_frame(a, b)
        n = int(2 * ht / 0.8)
        for k in range(n):                             # beccatelli
            x = -ht + 2 * ht * (k + 0.5) / n
            box(R, x - 0.16, x + 0.16, 15.9, 16.6, 0.0, 0.4)
            box(R, x - 0.16, x + 0.16, 15.55, 15.9, 0.0, 0.22)
        for z in (4.85, 10.5):                         # cordoni tondi
            tube(R, (-ht - 0.1, z, 0.03), (ht + 0.1, z, 0.03), 0.17, seg=6)
            ball(R, ht, z, 0.03, 0.2, seg=6)
        for k in range(n - 1):                         # archetti tra i beccatelli
            x = -ht + 2 * ht * (k + 1.0) / n
            half_disc(BU, x, 15.9, 0.22, 0.0, 0.03, seg=6)
        x = -ht + 0.2
        while x < ht - 1.0:                            # resti dei merli, consumati
            w = rnd.uniform(0.9, 1.3)
            if rnd.random() < 0.72 and not (i == 0 and x < -ht + 3.6):
                box(R, x, x + w, 18.5, 18.5 + rnd.uniform(0.25, 0.95), -0.45, 0.4)
            x += w + rnd.uniform(0.7, 1.0)
        box(K, -ht - 0.4, ht + 0.4, 18.42, 18.5, -0.5, 0.45)
        if i != 0:                                     # feritoie sugli altri lati (plausibili)
            for xq, zq in ((-ht * 0.4, 8.0), (ht * 0.35, 12.6), (0.0, 14.2)):
                box(BU, xq - 0.1, xq + 0.1, zq, zq + 0.8, 0.0, 0.03)
                box(K, xq - 0.22, xq + 0.22, zq - 0.12, zq, 0.0, 0.05)
        if i == 0:                                     # fronte sulla piazza
            box(R, -ht - 0.5, -ht + 3.4, 20.6, 20.8, -3.4, 0.5)                # cimasa della garitta
            box(R, -ht - 0.4, -ht + 3.3, 16.45, 16.6, 0.4, 0.5)
            arch_band(K, 1.3, 1.5, 0.75, 0.75, 0.2, 1.75, 1.82, n=8)           # mostra della porticina
            for sg in (-1, 1):
                box(K, *sorted((1.3 + sg * 0.55, 1.3 + sg * 0.75)), 0.0, 1.5, 1.75, 1.82)
            box(R, -ht - 0.4, -ht + 3.3, 16.6, 20.6, -3.3, 0.4)                # garitta sull'angolo verso il palazzo
            half_disc(BU, -ht + 1.45, 19.2, 0.8, 0.4, 0.42, seg=8)
            box(BU, -ht + 0.65, -ht + 2.25, 18.2, 19.2, 0.4, 0.42)
            finestra(3.4, 11.8, 13.2, 0.5, ricca=False)
            box(BU, 4.3, 4.7, 9.2, 9.7, 0.0, 0.03)
            box(BU, -0.3, 0.3, 14.0, 14.5, 0.0, 0.03)
            box(BU, 1.0, 1.3, 7.2, 8.0, 0.0, 0.03)
            box(R, 0.2, 2.4, 0.0, 2.7, 0.0, 1.75)      # porticina ad arco al piede della scarpa
            box(BU, 0.75, 1.85, 0.0, 1.5, 1.75, 1.78)
            half_disc(BU, 1.3, 1.5, 0.55, 1.75, 1.78, seg=8)

    # 4. Lato est verso Piazza Don Tonino Bello: finestre dalla foto vicino al torrione; loggia in alto solo dal testo
    h = fr(TRI_PAL[4], TRI_PAL[5], (40.0, 60.0))
    cx, cy, ux, uy = kit.frame[:4]
    s = 1.0 if (TRI_PAL[5][0] - cx) * ux + (TRI_PAL[5][1] - cy) * uy > 0 else -1.0     # da che parte sta il torrione
    cornicione(h, dentelli=False)
    for q in (3.2, 8.2, 13.2, 18.0):
        x = s * (h - q)
        grata(x, 2.3, 3.3, 0.6)
        finestra(x, 5.8, 8.0, 0.65)
    for q in (-3.2, 0.0, 3.2):                         # loggia a tre archi (forma plausibile)
        _finestra_arco(q, 11.2, 13.0, 1.15, 0.0, K, BU)
    box(K, -5.2, 5.2, 10.9, 11.2, 0.0, 0.3)
    for q in range(21):
        box(K, -5.0 + 0.5 * q - 0.07, -5.0 + 0.5 * q + 0.07, 11.2, 11.95, 0.12, 0.26)
    box(K, -5.2, 5.2, 11.95, 12.07, 0.08, 0.3)
    xs, ds = s * (h - 9.5), 5.5                        # statua di don Tonino Bello (sagoma) sulla sua lastra
    box(MA, xs - 1.5, xs + 1.5, 0.0, 0.12, ds - 1.2, ds + 1.2)
    box(MA, xs - 1.0, xs + 1.0, 0.12, 0.26, ds - 0.8, ds + 0.8)
    box("tri_bianco", xs - 0.12, xs + 0.12, 0.26, 0.36, ds + 0.45, ds + 0.6)      # targhetta ai piedi (senza scritta)
    _lanterna(s * (h - 5.7), 5.0)
    tube("tri_rame", (-s * (h - 0.6), 0.3, 0.12), (-s * (h - 0.6), ZP - 0.6, 0.12), 0.06, seg=6)
    px, py, _ = kit.P(xs, 0.0, ds)                     # braccio destro teso in fuori, a mano aperta (dalla foto)
    figura(BR, px, py, 0.26, 1.85, kit.frame[4:6], {"d": ((0.42, 0.1, 1.3), (0.62, 0.22, 1.27), (0.74, 0.27, 1.29)),
                                                    "s": ((-0.27, 0.0, 1.14), (-0.27, 0.07, 0.9), (-0.27, 0.09, 0.8))}, False)

    # 5. Altri lati e corte: finestre semplici (plausibili)
    for i in (1, 2, 3):
        a, b = TRI_PAL[i], TRI_PAL[i + 1]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        h = fr(a, b, (m[0] * 3 - 0.0, m[1] * 3 - 60.0))
        cornicione(h, dentelli=False)
        if i == 1:
            for k in range(3):
                x = -h + 2 * h * (k + 0.5) / 3
                finestra(x, 7.2, 9.8, 0.75)
                grata(x, 3.7, 4.5, 0.4)
    for i in range(4):
        h = _lato(TRI_CORTE, i, interno=True)
        box(K, -h, h, ZP - 0.5, ZP + 0.6, 0.0, 0.2)
        box(K, -h, h, 5.9, 6.1, 0.0, 0.14)
        m = max(1, int(2 * h / 4.5))
        for k in range(m):
            x = -h + 2 * h * (k + 0.5) / m
            if i == 3 and abs(x) < 6.5:
                continue                               # sopra l'androne
            finestra(x, 7.2, 9.6, 0.65, ricca=False)
            if i != 3 and not (i == 1 and abs(x) < 6.2) and abs(x) < h - 1.5:
                porticina(x, 0.7, 2.5)
        if i == 1:                                     # parete chiara col portale in fondo alla corte (dalla foto dell'androne)
            box(IN, -5.0, 5.0, 0.0, 6.0, 0.0, 0.06)
            box(BU, -1.1, 1.1, 0.0, 2.9, 0.06, 0.1)
            half_disc(BU, 0.0, 2.9, 1.1, 0.06, 0.1, seg=8)
            for sg in (-1, 1):
                box(K, *sorted((sg * 1.1, sg * 1.6)), 0.0, 3.3, 0.06, 0.34)
            box(K, -1.8, 1.8, 3.3 + 0.9, 3.3 + 1.2, 0.06, 0.44)
            arch_band(K, 0.0, 2.9, 1.6, 1.6, 0.5, 0.06, 0.3, n=8)
            arch_band(K, 0.0, 4.5, 1.5, 0.8, 0.2, 0.06, 0.34, n=8)
            for sg in (-1, 1):                         # lesene, volute e vasi ai lati (dalla foto dell'androne)
                box(K, *sorted((sg * 1.7, sg * 2.05)), 0.0, 4.2, 0.06, 0.24)
                box(K, *sorted((sg * 1.62, sg * 2.13)), 3.9, 4.2, 0.06, 0.32)
                box(K, *sorted((sg * 1.62, sg * 2.13)), 0.0, 0.4, 0.06, 0.32)
                disc(K, sg * 1.75, 4.75, 0.3, 0.06, 0.26, seg=8)
                disc(K, sg * 1.75, 4.75, 0.12, 0.26, 0.32, seg=6)
                _arredo("potted_plant_01", 800, sg * 2.9, 0.03, 0.9, 1.5)
            prism(K, [(-0.4, 4.6), (0.4, 4.6), (0.46, 5.2), (0.0, 5.5), (-0.46, 5.2)], 0.06, 0.3)     # stemma (sagoma)
            box(K, -1.3, 1.3, 0.0, 0.16, 0.06, 0.9)
            box(K, -1.1, 1.1, 0.16, 0.32, 0.06, 0.6)
            tube(FE, (-4.2, 0.0, 0.5), (-4.2, 5.2, 0.5), 0.03, seg=5)           # asta con la bandiera
            for q, cc in enumerate(("tri_verde", "tri_bianco", "tri_rosso")):
                box(cc, -4.17 + 0.4 * q, -3.77 + 0.4 * q, 4.3, 5.1, 0.49, 0.51)

    # 6. Piazza Pisanelli: aiuola lastricata, monumento a Giuseppe Pisanelli (dalla foto), lampioni, panchine
    _tappo(BA, TRI_STRISCIA, [], 0.0, 0.05)
    sol(True)
    _tappo(BA, TRI_PIAZZA, [], 0.0, 0.14)
    sol(False)
    _tappo(K, poly_offset(TRI_PIAZZA, 0.25), [TRI_PIAZZA], 0.0, 0.16)
    mondo(28.65, 8.95, FR[2], FR[3])
    sol(True)
    for k, (hw, z0, z1) in enumerate(((2.8, 0.14, 0.42), (2.35, 0.42, 0.7), (1.9, 0.7, 1.0))):
        box(MA, -hw, hw, z0, z1, -hw, hw)
    box(MA, -1.45, 1.45, 1.0, 1.7, -1.45, 1.45)
    sol(False)
    box(MA, -1.55, 1.55, 1.7, 1.86, -1.55, 1.55)
    prism(MA, [(-1.25, 1.86), (1.25, 1.86), (1.0, 4.3), (-1.0, 4.3)], -1.2, 1.2)
    box(MA, -1.5, 1.5, 1.86, 1.98, -1.42, 1.42)        # modanature al piede e in cima al fusto
    box(MA, -1.36, 1.36, 1.98, 2.08, -1.3, 1.3)
    box(MA, -1.12, 1.12, 4.14, 4.3, -1.3, 1.3)
    for sg in (-1, 1):                                 # specchiature sulle due facce larghe (senza scritta)
        box(MA, -0.78, 0.78, 2.4, 2.46, *sorted((sg * 1.2, sg * 1.23)))
        box(MA, -0.78, 0.78, 3.7, 3.76, *sorted((sg * 1.2, sg * 1.23)))
        for q in (-0.78, 0.72):
            box(MA, q, q + 0.06, 2.4, 3.76, *sorted((sg * 1.2, sg * 1.23)))
    box(MA, -1.25, 1.25, 4.3, 4.5, -1.25, 1.25)
    box(MA, -1.4, 1.4, 4.5, 4.68, -1.4, 1.4)
    box(BR, -0.7, 0.7, 4.68, 4.8, -0.6, 0.6)
    # Pisanelli in piedi col cappotto lungo: mano destra al petto, la sinistra regge un rotolo (posa letta dalla foto)
    figura(BR, 28.65, 8.95, 4.8, 3.0, FR[4:6], {"d": ((0.28, 0.03, 1.15), (0.14, 0.17, 1.22), (0.06, 0.19, 1.27)),
                                                "s": ((-0.27, 0.0, 1.14), (-0.26, 0.1, 0.92), (-0.25, 0.14, 0.83))}, True, barba=True)
    tube(BR, (-0.25 * 3.0 / 1.75, 4.8 + 0.72 * 3.0 / 1.75, -0.2 * 3.0 / 1.75), (-0.25 * 3.0 / 1.75, 4.8 + 0.94 * 3.0 / 1.75, -0.3 * 3.0 / 1.75), 0.05, seg=6)
    mondo()
    n = len(TRI_PIAZZA)
    dentro = poly_offset(TRI_PIAZZA, -2.2)
    # i lecci non sono nel modello: sono leccio_1 e leccio_2 della libreria del gioco (campo "arredi" in world.json)
    for i in (1, 5, 8, 10, 14, 17):
        x, y = dentro[i]
        kit.frame[:] = [x, y, FR[2], FR[3], FR[4], FR[5]]
        _arredo("street_lamp_01", 340, 0.0, 0.14, 0.0, 0.85)
    for i in (3, 7, 12, 16):
        x, y = poly_offset(TRI_PIAZZA, -1.2)[i]
        kit.frame[:] = [x, y, FR[2], FR[3], FR[4], FR[5]]
        _arredo("metal_trash_can", 200, 0.0, 0.14, 0.0, 0.75)
    for i in (0, 3, 7, 9, 12, 13, 16):
        x, y = poly_offset(TRI_PIAZZA, -4.0)[i]
        v = (28.65 - x, 8.95 - y)
        ln = math.hypot(*v)
        kit.frame[:] = [x, y, -v[1] / ln, v[0] / ln, -v[0] / ln, -v[1] / ln]
        _arredo("painted_wooden_bench", 320, 0.0, 0.14, 0.0)

    ob = kit.build("tricase_palazzo_gallone")
    _collisioni_fine("tricase_palazzo_gallone_collisioni")
    _posa_arredi()
    immagini = _pietre_texture("tricase_palazzo_gallone_", 7339, {
        "tri_carparo": ("conci", 256, 12, 5, 0.09, 0.86, 0.09, 0.04), "tri_rustico": ("conci", 256, 14, 5, 0.15, 0.72, 0.13, 0.08),
        "tri_chiara": ("conci", 256, 6, 2, 0.03, 0.94, 0.04), "tri_basolato": ("conci", 256, 8, 5, 0.05, 0.82, 0.06),
        "tri_intonaco": ("rumore", 256, 0.03, 0.004), "tri_terrazzo": ("conci", 128, 6, 3, 0.03, 0.93, 0.07),
        "tri_marmo": ("rumore", 128, 0.02, 0.002)})
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

PCE_Q = [(4.0, -11.9), (12.2, 3.7), (-3.9, 12.1), (-12.1, -3.6)]       # sud, est, nord, ovest: il lato 0 guarda la piazza
PCE_O = (0.05, 0.08)
PCE_BASSO1 = [(-16.2, -9.5), (-14.0, -5.3), (-4.9, -10.0), (-7.1, -14.2)]
PCE_BASSO2 = [(-5.8, -11.9), (-3.7, -13.0), (-1.6, -9.0), (-3.7, -7.9)]
kit.COLORS.update({
    "pce_intonaco": (0.74, 0.70, 0.62), "pce_base": (0.52, 0.49, 0.44), "pce_pietra": (0.70, 0.66, 0.57),
    "pce_bianco": (0.93, 0.92, 0.88), "pce_buio": (0.07, 0.06, 0.06), "pce_scuro": (0.30, 0.13, 0.10),
    "pce_legno": (0.36, 0.22, 0.13), "pce_ferro": (0.12, 0.12, 0.13), "pce_piazza": (0.80, 0.78, 0.72),
    "pce_terrazzo": (0.62, 0.60, 0.55), "pce_panca": (0.16, 0.30, 0.62), "pce_luce": (0.95, 0.93, 0.85),
    "pce_prato": (0.33, 0.45, 0.20), "pce_marmo": (0.90, 0.89, 0.85), "pce_roccia": (0.62, 0.56, 0.48), "pce_acqua": (0.30, 0.45, 0.50),
    "pce_bronzo": (0.25, 0.50, 0.45), "pce_azzurro": (0.25, 0.45, 0.62), "pce_tubo": (0.80, 0.79, 0.76)})
kit.TILE.update({"pce_intonaco": 6.0, "pce_base": 4.0, "pce_pietra": 3.0, "pce_bianco": 5.0, "pce_piazza": 5.0, "pce_terrazzo": 6.0, "pce_marmo": 4.0, "pce_roccia": 2.0,
                 "pce_prato": 3.0})


def portocesareo_torre():
    """Torre Cesarea a Porto Cesareo: torre costiera quadrata (pianta di OpenStreetMap, alta 16 m) con i tre cordoni,
    il coronamento a beccatelli e le caditoie, dalle foto dei lati sulla piazza. Lati verso terra: plausibili."""
    I, BS, PT, W, BU, SC = "pce_intonaco", "pce_base", "pce_pietra", "pce_bianco", "pce_buio", "pce_scuro"
    LG, FE, PZ, TZ = "pce_legno", "pce_ferro", "pce_piazza", "pce_terrazzo"
    sol = _collisioni_inizio()
    Z1, Z2, Z3, ZB, ZC, ZT = 3.9, 7.0, 10.3, 13.6, 14.3, 16.0      # cordoni, beccatelli, piano del terrazzo, cima
    S0, S1, ST = 1.0, 0.965, 0.93                      # la torre si restringe salendo

    def sc(z):
        return S0 + (S1 - S0) * z / Z1 if z < Z1 else S1 + (ST - S1) * (z - Z1) / (ZC - Z1)

    def q(k):
        return [(PCE_O[0] + (x - PCE_O[0]) * k, PCE_O[1] + (y - PCE_O[1]) * k) for x, y in PCE_Q]
    HL = math.dist(PCE_Q[0], PCE_Q[1]) / 2             # mezzo lato a terra

    def off(z):                                        # sporgenza del muro rispetto al filo in cima
        return (sc(z) - ST) * HL

    # 1. Fusto: fascia scura al piede, tre tronchi tra i cordoni
    sol(True)
    quote = [0.0, 1.5, Z1, Z2, Z3, ZC]
    for j in range(len(quote) - 1):
        a, b = q(sc(quote[j])), q(sc(quote[j + 1]))
        kit.add(BS if j == 0 else I, [(x, y, quote[j]) for x, y in a] + [(x, y, quote[j + 1]) for x, y in b],
                [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    sol(False)
    top = q(ST)
    _tappo(TZ, top, [], ZC, ZC + 0.06)
    _tappo(I, poly_offset(top, 0.38), [poly_offset(top, -0.3)], ZC, ZT)             # parapetto in aggetto
    _tappo(PT, poly_offset(top, 0.44), [poly_offset(top, -0.34)], ZT, ZT + 0.1)
    _tappo(PT, poly_offset(top, 0.42), [top], ZC - 0.12, ZC)
    import random
    rnd = random.Random(1568)

    def finestra(x, z0, z1, hw=0.36, scuri=True):
        d = off((z0 + z1) / 2)
        box(BU, x - hw, x + hw, z0, z1, d - 0.2, d + 0.02)
        for sg in (-1, 1):
            box(PT, *sorted((x + sg * hw, x + sg * (hw + 0.1))), z0, z1 + 0.1, d - 0.02, d + 0.06)
        box(PT, x - hw, x + hw, z1, z1 + 0.1, d - 0.02, d + 0.06)
        box(PT, x - hw - 0.16, x + hw + 0.16, z0 - 0.1, z0, d - 0.02, d + 0.14)
        if scuri:
            for sg in (-1, 1):
                box(SC, *sorted((x + sg * 0.02, x + sg * hw)), z0, z1, d + 0.02, d + 0.045)

    for i in range(4):
        h = kit.set_frame(top[i], top[(i + 1) % 4])
        for z in (Z1, Z2, Z3):                         # cordoni tondi
            hz = h + off(z)
            tube(PT, (-hz - 0.05, z, off(z) + 0.02), (hz + 0.05, z, off(z) + 0.02), 0.13, seg=6)
        n = int(2 * h / 0.62)
        for k in range(n):                             # beccatelli e archetti
            x = -h + 2 * h * (k + 0.5) / n
            box(PT, x - 0.11, x + 0.11, ZB + 0.3, ZC - 0.12, 0.0, 0.38)
            box(PT, x - 0.11, x + 0.11, ZB, ZB + 0.3, 0.0, 0.2)
            if k:
                half_disc(BU, x - h / n, ZB + 0.38, 0.19, 0.0, 0.03, seg=6)
        cad = (-0.42, 0.02, 0.46) if i == 3 else (-0.3, 0.3)
        for f in cad:                                  # caditoie: cassetta in aggetto su due mensole, più alta del parapetto
            x = f * h * 2 * 0.5 * 2 / 2
            box(I, x - 0.75, x + 0.75, ZB + 0.25, ZT + 0.45, 0.3, 1.0)
            box(PT, x - 0.8, x + 0.8, ZT + 0.45, ZT + 0.55, 0.25, 1.05)
            box(BU, x - 0.3, x + 0.3, ZC + 0.55, ZC + 1.15, 1.0, 1.02)
            for sg in (-1, 1):
                prism(PT, [(x + sg * 0.5 - 0.12, ZB + 0.25), (x + sg * 0.5 + 0.12, ZB + 0.25), (x + sg * 0.5 + 0.12, ZB - 0.75),
                           (x + sg * 0.5 - 0.12, ZB - 0.75)], 0.0, 0.32)
                box(PT, x + sg * 0.5 - 0.12, x + sg * 0.5 + 0.12, ZB - 0.2, ZB + 0.25, 0.3, 0.95)
        x = -h + 0.6
        while x < h - 1.4:                             # qualche resto di merlo sul parapetto
            w = rnd.uniform(1.0, 1.6)
            if rnd.random() < 0.35:
                box(I, x, x + w, ZT + 0.1, ZT + rnd.uniform(0.25, 0.45), -0.3, 0.38)
            x += w + rnd.uniform(1.2, 2.2)
        if i == 0:                                     # lato sulla piazza (dalle foto): due finestre sotto, una sopra
            finestra(-0.32 * h, Z2 + 0.1, Z2 + 1.8)
            finestra(0.32 * h, Z2 + 0.1, Z2 + 1.8)
            finestra(0.32 * h, Z3 + 0.1, Z3 + 1.9)
            box(PT, 0.75 * h - 0.25, 0.75 * h + 0.25, 3.0, 3.35, off(3.2), off(3.2) + 0.03)     # targhetta (senza scritta)
        elif i == 3:                                   # lato verso il mare (dalla foto di scorcio): finestrelle in alto, pluviale, scala
            finestra(0.1 * h, Z3 + 0.5, Z3 + 1.7, 0.28)
            finestra(-0.3 * h, Z3 + 0.5, Z3 + 1.7, 0.28)
            finestra(0.1 * h, Z2 + 0.6, Z2 + 1.5, 0.25, scuri=False)
            tube("pce_tubo", (-0.55 * h, 3.0, off(3.0) + 0.1), (-0.55 * h, ZB, 0.1), 0.06, seg=6)
            sol(True)
            box(I, 2.6, 5.4, 0.0, 3.0, 0.0, off(0) + 2.3)                           # pianerottolo della scala esterna (plausibile)
            sol(False)
            for g in range(12):
                box(I, 5.4 + 0.3 * g, 5.7 + 0.3 * g, 0.0, 3.0 - 0.25 * (g + 1), off(0) + 0.9, off(0) + 2.3)
            box(LG, 3.4, 4.5, 3.0, 5.1, off(4.0) - 0.05, off(4.0) + 0.04)
            for sg in (-1, 1):
                box(PT, *sorted((3.95 + sg * 0.55, 3.95 + sg * 0.7)), 3.0, 5.25, off(4.0), off(4.0) + 0.08)
            box(PT, 3.25, 4.65, 5.1, 5.25, off(4.0), off(4.0) + 0.08)
        else:                                          # lati verso terra (non fotografati): finestre plausibili
            finestra(0.0, Z2 + 0.1, Z2 + 1.8)
            finestra(-0.3 * h if i == 1 else 0.3 * h, Z3 + 0.1, Z3 + 1.9)

    # 2. Sul terrazzo: casotto della scala e antenna (plausibili; l'antenna si vede nella foto)
    mondo = [PCE_O[0], PCE_O[1], 1.0, 0.0, 0.0, -1.0]
    kit.frame[:] = mondo
    box(I, -3.6, -0.8, ZC, ZC + 2.3, -1.4, 1.4)
    box(PT, -3.7, -0.7, ZC + 2.3, ZC + 2.4, -1.5, 1.5)
    tube(FE, (1.5, ZC, 0.5), (1.5, ZC + 4.6, 0.5), 0.03, seg=4)

    # 3. Corpi bassi bianchi verso il mare (pianta vera, altezze stimate), comignolo, cancello di legno del cortile
    sol(True)
    _tappo(W, PCE_BASSO1, [], 0.0, 3.3)
    _tappo(W, PCE_BASSO2, [], 0.0, 2.9)
    sol(False)
    _tappo(W, poly_offset(PCE_BASSO1, 0.06), [poly_offset(PCE_BASSO1, -0.25)], 3.3, 3.55)
    for i in range(4):
        h = _lato(PCE_BASSO1, i)
        if h > 3.0:
            for x in (-h * 0.5, h * 0.45):
                box(BU, x - 0.4, x + 0.4, 1.3, 2.3, -0.02, 0.03)
                box("pce_azzurro", x - 0.4, x + 0.4, 1.3, 2.3, 0.03, 0.06)
            box("pce_azzurro", -0.45, 0.45, 0.0, 2.1, 0.0, 0.05)
    kit.frame[:] = [-12.0, -9.0, 1.0, 0.0, 0.0, -1.0]
    box(W, -0.35, 0.35, 3.3, 4.7, -0.35, 0.35)
    box(W, -0.45, 0.45, 4.7, 4.8, -0.45, 0.45)
    h = kit.set_frame((-1.6, -15.0), (2.6, -12.9))     # cancello a doghe tra i corpi bassi e la torre
    for k in range(int(2 * h / 0.14)):
        box(LG, -h + 0.14 * k, -h + 0.14 * k + 0.1, 0.1, 1.9, 0.0, 0.04)
    for z in (0.4, 1.6):
        box(LG, -h, h, z, z + 0.08, -0.04, 0.0)
    for sg in (-1, 1):
        box(W, *sorted((sg * h, sg * (h + 0.35))), 0.0, 2.1, -0.15, 0.2)

    # 4. Lastricato chiaro intorno, panchine azzurre e lampioni moderni; le palme le mette il gioco (campo "arredi")
    _tappo(PZ, [(-22.0, -20.0), (2.0, -40.0), (50.0, -16.0), (40.0, 22.0), (-8.0, 30.0), (-24.0, 4.0)], [], 0.0, 0.04)
    h = kit.set_frame(top[0], top[1])
    FRP = list(kit.frame)

    def panchina(x, d):                                # panchina di metallo azzurra (dalla foto)
        AZ = "pce_panca"
        for sg in (-1, 1):
            tube(FE, (x + sg * 0.75, 0.04, d - 0.2), (x + sg * 0.75, 0.45, d - 0.2), 0.025, seg=4)
            tube(FE, (x + sg * 0.75, 0.04, d + 0.2), (x + sg * 0.75, 0.45, d + 0.2), 0.025, seg=4)
            tube(FE, (x + sg * 0.75, 0.45, d + 0.22), (x + sg * 0.75, 0.9, d + 0.3), 0.025, seg=4)
            box(FE, *sorted((x + sg * 0.73, x + sg * 0.77)), 0.6, 0.63, d - 0.2, d + 0.24)          # bracciolo
            tube(FE, (x + sg * 0.75, 0.45, d - 0.2), (x + sg * 0.75, 0.62, d - 0.2), 0.02, seg=4)
        for g in range(5):                             # doghe del sedile e dello schienale
            box(AZ, x - 0.85, x + 0.85, 0.45, 0.48, d - 0.22 + 0.09 * g, d - 0.15 + 0.09 * g)
        for g in range(3):
            box(AZ, x - 0.85, x + 0.85, 0.6 + 0.11 * g, 0.68 + 0.11 * g, d + 0.25 + 0.016 * g, d + 0.28 + 0.016 * g)

    def lampione(x, d):                                # lampione moderno a due dischi sfalsati (dalla foto)
        tube(FE, (x, 0.04, d), (x, 0.9, d), 0.1, 0.07, seg=8)
        tube(FE, (x, 0.9, d), (x, 8.2, d), 0.07, 0.045, seg=8)
        for zq, lq, sg in ((8.2, 0.7, 1), (6.9, 0.55, -1)):
            tube(FE, (x, zq - 0.5, d), (x + sg * lq * 0.5, zq + 0.25, d), 0.03, seg=5)
            tube(FE, (x + sg * lq * 0.5, zq + 0.25, d), (x + sg * lq, zq + 0.35, d), 0.03, seg=5)
            lathe(FE, x + sg * lq, d, zq + 0.2, [(0.0, 0.1), (0.1, 0.34), (0.14, 0.36), (0.17, 0.3), (0.2, 0.05)], seg=10)
            lathe("pce_luce", x + sg * lq, d, zq + 0.17, [(0.0, 0.05), (0.03, 0.26)], seg=10)

    for x in (-6.0, 5.0):
        panchina(x, 7.0)
    lampione(-h - 4.5, 8.5)
    lampione(h + 2.5, 9.5)
    box("pce_prato", -h - 2.0, h - 1.0, 0.04, 0.07, 5.2, 9.2)            # aiuola a prato davanti alla torre (dalla foto)

    # 5. Fontana con la scultura di bronzo a est della torre (dalla foto di scorcio: posizione e misure stimate)
    cx, cy = kit.P(h + 14.0, 0.0, 6.0)[:2]
    kit.frame[:] = [cx, cy] + FRP[2:]
    MB, RC, AQ, BR = "pce_marmo", "pce_roccia", "pce_acqua", "pce_bronzo"
    sol(True)
    box(MB, 0.6, 7.5, 0.0, 1.05, -4.0, 1.5)             # ripiano grande
    box(MB, -5.5, -1.0, 0.0, 0.45, -1.0, 2.0)          # ripiani bassi a sinistra
    box(MB, -3.5, -1.0, 0.0, 0.95, -2.5, 0.5)
    box(MB, -1.6, -0.4, 0.0, 1.3, -3.6, -2.4)
    sol(False)
    for g in range(3):                                 # gradini
        box(MB, 3.6, 7.5, 0.0, 1.05 - 0.35 * (g + 1) + 0.0, 1.5 + 0.45 * g, 1.95 + 0.45 * g)
    box(BU, 1.0, 2.4, 0.12, 0.8, 1.5, 1.52)            # griglia del vano tecnico
    for g in range(6):
        box(MB, 1.0, 2.4, 0.2 + 0.1 * g, 0.23 + 0.1 * g, 1.52, 1.54)
    box(PT, 1.4, 7.3, 1.05, 1.5, -1.3, -0.85)          # muretto di pietra a opera incerta, con la copertina
    box(MB, 1.35, 7.35, 1.5, 1.58, -1.38, -0.77)
    box(AQ, -1.0, 0.6, 0.0, 0.22, -2.4, 1.0)           # vasca
    box(MB, -1.0, 0.6, 0.0, 0.4, 1.0, 1.25)
    rr = random.Random(73010)
    for g in range(16):                                # scogliera con la cascata
        px, pd, pz = rr.uniform(-1.2, 2.6), rr.uniform(-4.0, -2.2), rr.uniform(0.3, 1.5)
        ball(RC, px, pz, pd, rr.uniform(0.5, 0.85), seg=5)
    for g in range(7):
        ball(RC, -0.8 + 0.55 * g, 1.75 + 0.1 * math.sin(g * 2.1), -3.1 + 0.2 * math.cos(g * 1.7), 0.5, seg=5)
    prism(AQ, [(-0.7, 0.2), (0.4, 0.2), (0.25, 1.75), (-0.5, 1.75)], -2.45, -2.38)
    # scultura: figura velata distesa (solo la sagoma del panneggio e del capo; non è una copia dell'opera)
    zs = 2.05
    lathe(BR, 1.2, -3.1, zs, [(0.0, 1.15), (0.12, 1.1), (0.3, 0.85), (0.45, 0.5), (0.52, 0.0)], 1.0, 14, 0.5, (9, 0.1, 0.5))
    lathe(BR, 0.4, -3.1, zs, [(0.0, 0.9), (0.2, 0.85), (0.5, 0.62), (0.72, 0.36), (0.8, 0.0)], 1.0, 12, 0.55, (7, 0.1, 0.8))
    lathe(BR, -0.2, -3.1, zs + 0.4, [(0.0, 0.42), (0.3, 0.4), (0.55, 0.3), (0.72, 0.24), (0.9, 0.2), (1.0, 0.1), (1.03, 0.0)], 1.0, 10, 0.8)
    ball(BR, -0.2, zs + 1.2, -2.93, 0.14, seg=6)       # volto sotto il velo
    tube(BR, (0.3, zs + 0.75, -2.8), (1.3, zs + 0.5, -2.7), 0.1, 0.07, seg=6)        # braccio sotto il panneggio

    ob = kit.build("portocesareo_torre")
    _collisioni_fine("portocesareo_torre_collisioni")
    _posa_arredi()
    immagini = _pietre_texture("portocesareo_torre_", 1568, {
        "pce_intonaco": ("rumore", 256, 0.07, 0.02), "pce_base": ("rumore", 256, 0.09, 0.03),
        "pce_pietra": ("conci", 128, 4, 3, 0.06, 0.85, 0.08), "pce_bianco": ("rumore", 128, 0.02, 0.003),
        "pce_piazza": ("conci", 256, 8, 4, 0.03, 0.9, 0.04), "pce_marmo": ("rumore", 128, 0.02, 0.002),
        "pce_roccia": ("rumore", 128, 0.1, 0.04), "pce_prato": ("rumore", 128, 0.08, 0.03), "pce_terrazzo": ("conci", 128, 6, 3, 0.03, 0.93, 0.07)})
    for nome, img in immagini.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

TSG_C, TSG_R, TSG_A0 = (-1.1, -3.4), 7.3, 3.0          # centro, raggio a terra e rotazione dell'ottagono (da OpenStreetMap)
kit.COLORS.update({
    "tsg_bianco": (0.95, 0.95, 0.93), "tsg_nero": (0.06, 0.06, 0.08), "tsg_buio": (0.07, 0.07, 0.07),
    "tsg_ferro": (0.11, 0.11, 0.12), "tsg_verde": (0.16, 0.42, 0.36), "tsg_rosso": (0.70, 0.12, 0.10),
    "tsg_vetro": (0.55, 0.68, 0.72), "tsg_piazza": (0.78, 0.76, 0.70), "tsg_terrazzo": (0.72, 0.70, 0.66),
    "tsg_legno": (0.42, 0.26, 0.17), "tsg_piastra": (0.93, 0.93, 0.92), "tsg_lapide": (0.62, 0.52, 0.40)})
kit.TILE.update({"tsg_bianco": 6.0, "tsg_piazza": 5.0, "tsg_terrazzo": 6.0, "tsg_nero": 2.2, "tsg_piastra": 2.2})


def torresangiovanni_faro():
    """Faro di Torre San Giovanni (Ugento): torre costiera ottagonale a scarpa, a scacchi bianchi e neri verso il mare,
    con la casa e la torretta del faro sul terrazzo. Pianta da OpenStreetMap, forme dalle foto, altezze stimate."""
    B, N, BU, FE, VE, RO = "tsg_bianco", "tsg_nero", "tsg_buio", "tsg_ferro", "tsg_verde", "tsg_rosso"
    PI = "tsg_piastra"
    sol = _collisioni_inizio()
    ZK, ZB, ZT, ZP = 5.2, 9.6, 10.0, 10.9              # cordone, beccatelli, terrazzo, cima del parapetto
    RS = 6.75                                          # raggio del fusto sopra la scarpa
    QS = 2.2                                           # altezza di uno scacco

    def ott(r):
        return [(TSG_C[0] + r * math.cos(math.radians(TSG_A0 + 45 * k)), TSG_C[1] + r * math.sin(math.radians(TSG_A0 + 45 * k)))
                for k in range(8)]
    MARE = (5, 6, 7)                                   # lati a scacchi (più l'ultima colonna del lato 4, che gira lo spigolo)

    def scacco(i, c, r):                               # colore del riquadro: tre colonne per lato, alternate di seguito
        if i in MARE or (i == 4 and c == 2):           # anche girando gli spigoli (dalla foto ravvicinata dal mare)
            return N if (3 * i + c + r) % 2 == 1 else PI
        return None

    # 1. Torre: scarpa, cordone, fusto, beccatelli con una caditoia per lato, parapetto e ringhiera
    sol(True)
    b0, b1 = ott(TSG_R), ott(RS)
    kit.add(B, [(x, y, 0.0) for x, y in b0] + [(x, y, ZK) for x, y in b1], [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)])
    _tappo(B, b1, [], ZK, ZT)
    sol(False)
    _tappo(B, ott(TSG_R + 0.3), [ott(TSG_R - 0.1)], 0.0, 0.28)                 # cordolo al piede
    _tappo("tsg_terrazzo", b1, [], ZT, ZT + 0.05)
    _tappo(B, poly_offset(b1, 0.36), [poly_offset(b1, -0.3)], ZT, ZP)
    _tappo(B, poly_offset(b1, 0.36), [b1], ZB + 0.25, ZT)
    for i in range(8):
        h = kit.set_frame(b1[i], b1[(i + 1) % 8])
        tube(B, (-h - 0.08, ZK, 0.02), (h + 0.08, ZK, 0.02), 0.16, seg=6)                  # cordone
        for k in range(9):                             # beccatelli: tre per colonna, del colore della terza fila
            x = -h + 2 * h * (k + 0.5) / 9
            if abs(x) < 0.5:
                continue
            c = scacco(i, k // 3, 2) or B
            box(c, x - 0.14, x + 0.14, ZB - 0.35, ZB + 0.25, 0.0, 0.36)
            box(c, x - 0.14, x + 0.14, ZB - 0.6, ZB - 0.35, 0.0, 0.2)
        cm = N if scacco(i, 1, 2) == N else B          # la caditoia sta nella colonna di mezzo e ne prende il colore
        box(cm, -0.6, 0.6, ZB - 0.1, ZP + 0.2, 0.3, 0.9)                                   # caditoia
        box(cm, -0.68, 0.68, ZP + 0.2, ZP + 0.3, 0.25, 0.97)
        box(cm, -0.6, 0.6, ZP + 0.3, ZP + 0.38, 0.3, 0.9)
        box(cm, -0.68, 0.68, ZB - 0.1, ZB, 0.3, 0.95)
        box(BU, -0.36, 0.36, ZT + 0.2, ZT + 0.8, 0.9, 0.91)                                # nicchia con il fondo inclinato
        kit.add(B, [kit.P(-0.36, ZT + 0.2, 0.98), kit.P(0.36, ZT + 0.2, 0.98), kit.P(0.36, ZT + 0.55, 0.905), kit.P(-0.36, ZT + 0.55, 0.905)],
                [[0, 1, 2, 3]])
        box(B, -0.44, 0.44, ZT + 0.12, ZT + 0.2, 0.9, 1.0)
        for sg in (-1, 1):                             # mensole a tre gradini sotto la caditoia
            for g in range(3):
                box(cm, sg * 0.45 - 0.13, sg * 0.45 + 0.13, ZB - 0.1 - 0.3 * (g + 1), ZB - 0.1 - 0.3 * g, 0.0, 0.75 - 0.22 * g)
        he = h + 0.36 * math.tan(math.radians(22.5))
        for c in range(3):                             # scacchi: due file sul fusto, la terza è la fascia dei beccatelli col parapetto
            xa, xb = -h + 2 * h * c / 3, -h + 2 * h * (c + 1) / 3
            for r in range(2):
                if scacco(i, c, r):
                    box(scacco(i, c, r), xa, xb, ZK + 0.2 + QS * r, ZK + 0.2 + QS * (r + 1), 0.0, 0.025)
            if scacco(i, c, 2):
                box(scacco(i, c, 2), xa, xb, ZK + 0.2 + 2 * QS, ZB + 0.25, 0.0, 0.025)
                box(scacco(i, c, 2), -he if c == 0 else xa, he if c == 2 else xb, ZB + 0.25, ZP, 0.36, 0.385)
        if i in MARE:
            if i in (5, 7):                            # pluviale nero dal terrazzo al piede (dalla foto)
                tube(N, (0.0, ZB - 1.0, 0.1), (0.0, ZK + 0.1, 0.1), 0.07, seg=6)
                tube(B, (0.0, ZK + 0.1, 0.12), (0.0, 0.4, 0.62), 0.07, seg=6)
                tube(N, (0.0, ZB - 1.0, 0.1), (0.0, ZB - 0.75, 0.1), 0.1, seg=6)
            if i == 6:                                 # lapide di pietra sotto il cordone che le gira sopra ad arco (senza scritta)
                box("tsg_lapide", -0.55, 0.55, 3.75, 4.95, 0.0, 0.2)
                box(B, -0.62, 0.62, 3.65, 3.75, 0.0, 0.26)
                arco = [(-0.85, ZK), (-0.7, ZK + 0.12), (-0.45, ZK + 0.27), (0.0, ZK + 0.34), (0.45, ZK + 0.27), (0.7, ZK + 0.12), (0.85, ZK)]
                for (xa, za), (xb, zb) in zip(arco, arco[1:]):
                    tube(B, (xa, za, 0.04), (xb, zb, 0.04), 0.16, seg=6)
                    box(B, min(xa, xb), max(xa, xb), ZK, max(za, zb), 0.0, 0.03)
        else:                                          # lati verso terra: finestrella con lo scuro, pluviale
            if i in (0, 2, 3):
                box(BU, -0.35, 0.35, 6.3, 7.4, -0.05, 0.02)
                box(B, -0.33, 0.33, 6.32, 7.38, 0.02, 0.05)
                box(B, -0.5, 0.5, 6.18, 6.3, 0.0, 0.12)
            tube(B, (h - 0.5, ZK + 0.1, 0.1), (h - 0.5, ZB - 0.6, 0.1), 0.06, seg=6)
            tube(B, (h - 0.5, ZK + 0.1, 0.12), (h - 0.5, 0.4, 0.62), 0.06, seg=6)
            for z in (6.4, 8.2):
                box(B, h - 0.6, h - 0.4, z, z + 0.06, 0.0, 0.18)
        hp = h + 0.36 * math.tan(math.radians(22.5))
        for z in (ZP + 0.5, ZP + 1.0):                 # ringhiera di ferro sul parapetto
            tube(FE, (-hp, z, 0.2), (hp, z, 0.2), 0.02, seg=4)
        for k in range(13):
            x = -hp + 2 * hp * k / 12
            tube(FE, (x, ZP, 0.2), (x, ZP + 1.0, 0.2), 0.014, seg=4)
        if i == 1:                                     # porta al piede, sul lato verso il paese (posizione plausibile)
            box(B, -0.9, 0.9, 0.0, 2.6, 0.0, 0.55 * 1.0 + 0.3)
            box("tsg_legno", -0.55, 0.55, 0.0, 2.1, 0.85, 0.88)
            box(BU, -0.55, 0.55, 2.1, 2.3, 0.85, 0.87)

    # 2. Sul terrazzo: torretta quadrata a filo del lato 6 e casa del faro dietro, verso terra (dalla foto dal mare)
    t = math.radians(TSG_A0 + 22.5)
    kit.frame[:] = [TSG_C[0], TSG_C[1], math.cos(t), math.sin(t), math.sin(t), -math.cos(t)]      # +d guarda il lato 6
    ZC, ZF = ZT + 2 * QS, 22.6
    TX0, TX1, TD0, TD1 = -3.0, 0.4, 1.6, 5.0           # torretta
    HX0, HX1, HD0, HD1 = -3.4, 3.6, -4.6, 1.6          # casa
    sol(True)
    box(B, HX0, HX1, ZT, ZC, HD0, HD1)
    box(B, TX0, TX1, ZT, ZF, TD0, TD1)
    sol(False)
    box(B, HX0 - 0.1, HX1 + 0.1, ZC, ZC + 0.35, HD0 - 0.1, HD1 + 0.1)          # parapetto del tetto della casa
    box("tsg_terrazzo", HX0, HX1, ZC + 0.35, ZC + 0.37, HD0, HD1)
    box(B, 2.6, 3.2, ZC, ZC + 1.5, -3.8, -3.2)         # comignolo
    box(B, 2.5, 3.3, ZC + 1.5, ZC + 1.62, -3.9, -3.1)
    for r in range(3):                                 # scacchi della torretta: tre file, due colonne per lato
        for c in range(2):
            m = N if (r + c) % 2 == 0 else PI
            box(m, TX0 + 1.7 * c, TX0 + 1.7 * (c + 1), ZT + QS * r, ZT + QS * (r + 1), TD1, TD1 + 0.025)
            box(m, TX0 - 0.025, TX0, ZT + QS * r, ZT + QS * (r + 1), TD0 + 1.7 * c, TD0 + 1.7 * (c + 1))
    lc = (HD1 - HD0) / 3
    for r in range(2):                                 # scacchi della casa: due file, tre colonne, sul lato verso il mare
        for c in range(3):
            box(N if (r + c) % 2 == 1 else PI, HX0 - 0.025, HX0, ZT + QS * r, ZT + QS * (r + 1), HD0 + lc * c, HD0 + lc * (c + 1))

    def fin_d(x, z, w, hh):                            # finestra della torretta: telaio bianco, vetro, traversa
        box(B, x - w / 2 - 0.1, x + w / 2 + 0.1, z - 0.1, z + hh + 0.1, TD1, TD1 + 0.07)
        box(BU, x - w / 2, x + w / 2, z, z + hh, TD1 + 0.07, TD1 + 0.08)
        box("tsg_vetro", x - w / 2 + 0.05, x + w / 2 - 0.05, z + 0.05, z + hh - 0.05, TD1 + 0.08, TD1 + 0.085)
        box(B, x - 0.025, x + 0.025, z, z + hh, TD1 + 0.08, TD1 + 0.1)
        box(B, x - w / 2 - 0.16, x + w / 2 + 0.16, z - 0.18, z - 0.1, TD1, TD1 + 0.14)
    fin_d(-0.9, 20.3, 0.8, 0.8)
    fin_d(-0.9, 17.5, 0.8, 0.8)
    fin_d(-2.15, 12.5, 0.7, 1.6)
    box(B, TX0 - 0.09, TX0 - 0.02, 12.9, 13.9, 2.9, 3.7)                        # finestrella sul fianco
    box(BU, TX0 - 0.1, TX0 - 0.09, 13.0, 13.8, 3.0, 3.6)
    box("tsg_legno", HX0 - 0.06, HX0 - 0.02, ZT + 0.05, ZT + 2.05, -1.5, -0.6)  # porta della casa sul terrazzo (plausibile)
    # lampione nero a braccio sullo spigolo della casa, palo con gli strumenti, antenna, asta della bandiera
    tube(FE, (HX1, ZC - 0.5, HD0), (HX1 + 0.8, ZC - 0.4, HD0 - 0.7), 0.035, seg=5)
    box(FE, HX1 + 0.6, HX1 + 1.1, ZC - 0.48, ZC - 0.36, HD0 - 1.0, HD0 - 0.55)
    tube(FE, (2.2, ZT, 3.0), (2.2, ZT + 3.4, 3.0), 0.03, seg=5)
    box(B, 2.08, 2.32, ZT + 2.7, ZT + 3.1, 2.9, 3.1)
    tube(FE, (1.9, ZT + 3.3, 3.0), (2.5, ZT + 3.3, 3.0), 0.015, seg=4)
    tube(FE, (3.0, ZC + 0.35, 0.8), (3.0, ZC + 2.4, 0.8), 0.02, seg=4)
    for z in (ZC + 1.9, ZC + 2.2):
        tube(FE, (2.6, z, 0.8), (3.4, z, 0.8), 0.012, seg=4)
    tube(FE, (1.0, ZC + 0.35, -3.0), (1.0, ZC + 3.4, -3.0), 0.03, seg=4)        # asta (senza bandiera)
    # finestre della casa verso terra con gli scuri verdi (plausibili)
    for x in (-1.6, 1.6):
        box(BU, x - 0.45, x + 0.45, 11.3, 12.8, HD0 - 0.03, HD0 + 0.03)
        box(VE, x - 0.45, x + 0.45, 11.3, 12.8, HD0 - 0.06, HD0 - 0.03)
        box(B, x - 0.6, x + 0.6, 11.18, 11.3, HD0 - 0.14, HD0)
    for d in (-3.0, -0.4):
        box(BU, HX1 - 0.03, HX1 + 0.03, 11.3, 12.8, d - 0.45, d + 0.45)
        box(VE, HX1 + 0.03, HX1 + 0.06, 11.3, 12.8, d - 0.45, d + 0.45)
        box(B, HX1, HX1 + 0.14, 11.18, 11.3, d - 0.6, d + 0.6)
    # cima della torretta: cornice, parapetto basso, lanterna nera con la fascia rossa
    box(B, TX0 - 0.1, TX1 + 0.1, ZF, ZF + 0.15, TD0 - 0.1, TD1 + 0.1)
    for x0, x1, d0, d1 in ((TX0 - 0.1, TX1 + 0.1, TD0 - 0.1, TD0 + 0.08), (TX0 - 0.1, TX1 + 0.1, TD1 - 0.08, TD1 + 0.1),
                           (TX0 - 0.1, TX0 + 0.08, TD0 + 0.08, TD1 - 0.08), (TX1 - 0.08, TX1 + 0.1, TD0 + 0.08, TD1 - 0.08)):
        box(B, x0, x1, ZF + 0.15, ZF + 0.4, d0, d1)
    LX, LD = (TX0 + TX1) / 2, (TD0 + TD1) / 2
    kit.cyl(N, LX, LD, ZF + 0.15, ZF + 0.55, 0.62, seg=12)
    kit.cyl(RO, LX, LD, ZF + 0.55, ZF + 0.75, 0.64, seg=12)
    kit.cyl("tsg_vetro", LX, LD, ZF + 0.75, ZF + 1.15, 0.5, seg=12)
    lathe(N, LX, LD, ZF + 1.15, [(0.0, 0.66), (0.06, 0.66), (0.2, 0.5), (0.34, 0.25), (0.42, 0.06), (0.6, 0.04), (0.62, 0.0)], seg=12)
    tube(FE, (TX1 - 0.3, ZF + 0.15, TD0 + 0.3), (TX1 - 0.3, ZF + 3.0, TD0 + 0.3), 0.02, seg=4)        # antenna

    # 3. Corpo basso bianco a nord (pianta vera, altezza stimata) e lastricato intorno (generico)
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
    sol(True)
    _tappo(B, [(-0.8, 3.0), (-0.3, 6.7), (4.3, 5.3), (3.8, 2.0)], [], 0.0, 3.2)
    sol(False)
    _tappo("tsg_piazza", ott(TSG_R + 5.0), [], 0.0, 0.04)
    rec = ott(TSG_R + 2.6)
    for i in (4, 5, 6, 7):                             # recinzione leggera di pali e fili verso il mare (dalla foto)
        h = kit.set_frame(rec[i], rec[(i + 1) % 8])
        for k in range(5):
            x = -h + 2 * h * k / 4
            tube(B, (x, 0.0, 0.0), (x, 1.5, 0.0), 0.03, seg=4)
        for z in (0.25, 0.6, 0.95, 1.3, 1.48):
            tube(FE, (-h, z, 0.0), (h, z, 0.0), 0.008, seg=3)
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

    ob = kit.build("torresangiovanni_faro")
    _collisioni_fine("torresangiovanni_faro_collisioni")
    _posa_arredi()
    immagini = _pietre_texture("torresangiovanni_faro_", 1565, {
        "tsg_bianco": ("rumore", 256, 0.025, 0.004), "tsg_nero": ("conci", 128, 10, 10, 0.05, 1.9, 0.0),
        "tsg_piastra": ("conci", 128, 10, 10, 0.0, 0.94, 0.0), "tsg_piazza": ("conci", 256, 8, 4, 0.03, 0.9, 0.04),
        "tsg_terrazzo": ("conci", 128, 6, 3, 0.03, 0.93, 0.07)})
    for nome, img in immagini.items():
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


# ---- Santa Maria di Leuca, Basilica De Finibus Terrae ----------------------------------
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
    H1, H2, HA, GIU = 7.0, 13.5, 14.3, -6.5
    # 1. Volumi: fronte basso di pietra, corpo alto della facciata, chiesa e convento dietro a intonaco. Dietro la terra scende di
    # qualche metro: i muri vanno sotto il pavimento (GIU) e poggiano su uno zoccolo di pietra che segue il filo della chiesa
    box(PI, -10.1, 10.1, 0.0, H1, -6.0, 0.0)
    box(PI, -7.0, 7.0, H1, H2, -14.0, 0.0)
    box(PI, -6.75, 6.75, H2, HA, -13.75, -0.25)            # attico
    box(IN, -13.0, 15.0, 0.0, 9.6, -37.0, -6.0)
    box(PI, -13.12, 15.12, GIU, 0.25, -37.12, -5.9)
    box(PI, -10.1, 15.12, GIU, 0.0, -5.9, -1.4)
    box(PI, -10.1, 10.1, GIU, 0.0, -1.4, 0.0)
    box(IN, -9.5, -7.0, 9.6, 12.6, -13.5, -11.0)           # campaniletto a vela dietro
    box(IN, 10.1, 15.0, 0.0, 5.6, -6.0, -1.5)              # corpo basso a sinistra, verso il convento
    # 2. Gradini davanti alla facciata. Il muro ad archi verso il mare è un luogo a parte (leuca_porticato, Tools/modelli/leuca_monumenti.py)
    for i in range(3):
        box("lbs_gradino", -10.1, 3.0 + 0.45 * i, 0.0, 0.42 - 0.14 * i, 0.0, 1.6 + 0.9 * i)
    sol(False)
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
    # La colonna con la statua della Madonna, nel piazzale, è un luogo a parte (leuca_colonna, Tools/modelli/leuca_monumenti.py)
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


# Torre dell'Orologio (Galatina, 1861): lotto all'angolo fra Via Vittorio Emanuele (fronte, a nord) e Via Umberto I, nel
# riferimento del luogo. Misure da sei foto con le camere risolte: Tools/sorgenti/galatina_torre_orologio/{LEGGIMI.md,misure.json}.
GTO_Q = [(4.8, -0.95), (-4.1, -0.95), (-5.12, 0.0), (-5.7, 7.44), (4.1, 7.48)]            # corpo dietro (dalla sagoma DBT)
GTO_F = (0.92, -1.6)                                   # mezzeria della facciata, filo del muro
GTO_S = 0.97                                           # metri per unità delle misure prese sulle foto

kit.COLORS.update({
    "gto_muro": (0.82, 0.71, 0.53), "gto_lesena": (0.84, 0.765, 0.61), "gto_membri": (0.76, 0.67, 0.51), "gto_alto": (0.79, 0.72, 0.59),
    "gto_cornice": (0.55, 0.49, 0.38), "gto_nero": (0.36, 0.33, 0.28), "gto_muschio": (0.50, 0.48, 0.38), "gto_zoccolo": (0.70, 0.58, 0.40),
    "gto_conci": (0.55, 0.50, 0.41), "gto_grezzo": (0.68, 0.60, 0.47), "gto_calce": (0.90, 0.87, 0.79), "gto_lapide": (0.84, 0.79, 0.68),
    "gto_riquadro": (0.80, 0.75, 0.67), "gto_stemma": (0.63, 0.55, 0.45), "gto_savoia": (0.74, 0.65, 0.50), "gto_trofeo": (0.62, 0.53, 0.43), "gto_fronde": (0.40, 0.36, 0.30),
    "gto_marmo": (0.71, 0.61, 0.53), "gto_legno": (0.018, 0.018, 0.022), "gto_legno2": (0.034, 0.034, 0.041), "gto_quadrante": (0.19, 0.235, 0.28),
    "gto_ferro": (0.10, 0.09, 0.09), "gto_bronzo": (0.15, 0.145, 0.12), "gto_buio": (0.10, 0.09, 0.08), "gto_targa": (0.86, 0.88, 0.90),
    "gto_segni": (0.35, 0.31, 0.26), "gto_ore": (0.015, 0.015, 0.022), "gto_blu": (0.10, 0.14, 0.30), "gto_blu2": (0.12, 0.17, 0.36), "gto_terrazzo": (0.66, 0.60, 0.50),
})
kit.TILE.update({"gto_muro": 2.4, "gto_lesena": 2.4, "gto_alto": 2.4, "gto_zoccolo": 2.0, "gto_conci": 2.0, "gto_grezzo": 2.2, "gto_terrazzo": 4.0})
kit.TILE.update({f"gto_{n}": 1.6 for n in ("membri", "cornice", "nero", "muschio", "calce", "lapide", "riquadro", "stemma", "savoia", "trofeo", "fronde", "marmo")})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + ("gto_segni", "gto_ore", "gto_blu")


def _gto_sculture():
    """sculture della torre: civetta con le chiavi, scudo sabaudo con le bandiere, trofeo d'armi, ghirlanda, capitello ionico."""
    cs, sn, pi, f = math.cos, math.sin, math.pi, scultura.scolpisci
    # civetta dello stemma (alta 0,24; origine ai piedi)
    q = [("u", (0, 0.095, 0.02), (0.070, 0.095, 0.05)), ("u", (0, 0.19, 0.035), (0.066, 0.052, 0.048)), ("b", (0, 0.0, 0.03), (0.05, 0.012, 0.03)), ("t", (0, 0.182, 0.07), (0, 0.165, 0.10), 0.014, 0.004)]
    for l in (-1, 1):
        q += [("t", (l * 0.028, 0.196, 0.06), (l * 0.028, 0.196, 0.092), 0.026, 0.024), ("c", (l * 0.045, 0.225, 0.03), (l * 0.062, 0.255, 0.025), 0.016, 0.006), ("u", (l * 0.062, 0.095, 0.035), (0.028, 0.078, 0.035), l * 0.15)]
    civetta = f("gto_civetta", q, 0.0055, 700, 1)
    # scudo sabaudo coronato fra due bandiere raccolte, con le aste incrociate e il nodo (largo 1,1, alto 0,95; origine alla base)
    q = [("b", (0, 0.50, 0.03), (0.155, 0.13, 0.045)), ("u", (0, 0.38, 0.03), (0.15, 0.17, 0.05)), ("b", (0, 0.44, 0.075), (0.03, 0.185, 0.02)), ("b", (0, 0.49, 0.075), (0.145, 0.03, 0.02))]
    q += [("u", (0, 0.71, 0.05), (0.15, 0.05, 0.07))] + [("u", (0.15 * sn(a), 0.78 + 0.01 * cs(a), 0.03 + 0.08 * cs(a)), (0.036, 0.055, 0.03)) for a in (-1.3, -0.65, 0.0, 0.65, 1.3)]
    q += [("u", (0, 0.86, 0.04), (0.035, 0.035, 0.03))]
    for l in (-1, 1):
        q += [("c", (l * 0.50, 0.97, 0.015), (l * -0.40, 0.03, 0.03), 0.014, 0.014), ("u", (l * 0.515, 0.985, 0.015), (0.03, 0.045, 0.02), l * 0.75)]
        for k in range(5):                                 # pieghe del panno: dall'asta scendono e girano verso il nodo
            a = k / 4
            p = [(0.45 - 0.22 * a, 0.88 - 0.20 * a, 0.03), (0.47 - 0.24 * a, 0.52 - 0.02 * a, 0.055 + 0.012 * (k % 2)), (0.37 - 0.18 * a, 0.27 + 0.04 * a, 0.07 + 0.012 * (k % 2)), (0.10, 0.14 + 0.03 * a, 0.06)]
            q += [("c", (l * u[0], *u[1:]), (l * v[0], *v[1:]), 0.040, 0.036) for u, v in zip(p, p[1:])]
        q += [("c", (0, 0.12, 0.09), (l * 0.09, 0.165, 0.10), 0.02, 0.034), ("c", (0, 0.11, 0.09), (l * 0.12, 0.02, 0.07), 0.018, 0.026)]
    q += [("u", (0, 0.12, 0.10), (0.032, 0.032, 0.028))]
    savoia = f("gto_savoia", q, 0.011, 3000, 1)
    # trofeo d'armi sul pilastro (largo 1,75, alto 2): dietro la raggiera di fronde coi panneggi, davanti corazza, elmo e scudo
    q = [("u", (0, 0.72, -0.12), (0.72, 0.80, 0.16)), ("u", (0, 0.40, -0.10), (0.80, 0.46, 0.15)), ("b", (0, 0.05, 0.0), (0.74, 0.06, 0.24))]
    for k in range(15):
        a, r = pi * (0.02 + 0.96 * k / 14), 1.16 if k % 2 == 0 else 1.05
        q += [("c", (0.55 * cs(a), 0.72 + 0.55 * sn(a), -0.10), (0.80 * cs(a), 0.72 + (r - 0.12) * sn(a), -0.10), 0.095, 0.075), ("c", (0.80 * cs(a), 0.72 + (r - 0.12) * sn(a), -0.10), (0.86 * cs(a), 0.72 + (r + 0.06) * sn(a), -0.06), 0.065, 0.018)]
    for l in (-1, 1):
        for k in range(5):
            x = 0.82 - 0.085 * k
            q += [("c", (l * (x - 0.02), 1.02 + 0.07 * k, 0.01 + 0.02 * k), (l * (x + 0.02), 0.50, 0.03 + 0.03 * k), 0.050, 0.050), ("c", (l * (x + 0.02), 0.50, 0.03 + 0.03 * k), (l * (x - 0.10), 0.14, 0.05), 0.050, 0.045)]
    fronde = f("gto_fronde", q, 0.0165, 4200, 1)
    q = [("u", (0, 0.72, 0.12), (0.25, 0.20, 0.16)), ("u", (0, 0.54, 0.12), (0.19, 0.17, 0.14)), ("u", (-0.11, 0.76, 0.20), (0.12, 0.10, 0.08)), ("u", (0.11, 0.76, 0.20), (0.12, 0.10, 0.08)), ("t", (0, 0.86, 0.10), (0, 0.98, 0.09), 0.12, 0.10)]
    q += [("c", (0.20 * sn(a), 0.45, 0.10 + 0.15 * cs(a)), (0.20 * sn(a + 0.4), 0.45, 0.10 + 0.15 * cs(a + 0.4)), 0.03, 0.03) for a in (-1.6 + 0.4 * i for i in range(8))]        # cinta
    q += [("c", (0.20 * sn(a), 0.42, 0.10 + 0.15 * cs(a)), (0.26 * sn(a), 0.24, 0.10 + 0.19 * cs(a)), 0.034, 0.040) for a in (-1.35, -0.9, -0.45, 0.0, 0.45, 0.9, 1.35)]                  # falde
    q += [("c", (l * 0.20, 0.88, 0.05), (l * 0.17, 0.70, 0.26), 0.04, 0.035) for l in (-1, 1)] + [("u", (l * 0.27, 0.80, 0.08), (0.09, 0.11, 0.10)) for l in (-1, 1)]
    q += [("u", (0.36, 1.12, 0.12), (0.15, 0.15, 0.17)), ("t", (0.36, 1.045, 0.12), (0.36, 1.02, 0.12), 0.185, 0.215)] + [("c", (0.36, 1.26 - 0.02 * i, 0.24 - 0.10 * i), (0.36, 1.37 - 0.045 * i, 0.27 - 0.12 * i), 0.034, 0.045) for i in range(5)]   # elmo
    q += [("t", (-0.47, 0.98, 0.02), (-0.42, 0.93, 0.16), 0.25, 0.25), ("t", (-0.42, 0.93, 0.15), (-0.405, 0.915, 0.19), 0.20, 0.17), ("u", (-0.40, 0.905, 0.19), (0.07, 0.07, 0.05))]   # scudo tondo
    trofeo = f("gto_trofeo", q, 0.0125, 4200, 1)
    # ghirlanda appesa nel cavo della voluta: foglie e frutti che ingrossano verso il basso (alta 1,5)
    q = [("c", (0.0, 1.50, 0.02), (0.05, 0.75, 0.03), 0.028, 0.05), ("c", (0.05, 0.75, 0.03), (0.16, 0.0, 0.03), 0.05, 0.06)]
    for k in range(17):
        z = 1.44 - 0.088 * k
        w, x = 0.06 + 0.10 * k / 16, 0.05 * (1.5 - z) / 0.75 if z > 0.75 else 0.05 + 0.11 * (0.75 - z) / 0.75
        q += [("u", (x + (w * 0.9 if k % 2 else -w * 0.9), z, 0.045), (w * 0.75, 0.05, 0.035), 0.6 if k % 2 else -0.6), ("u", (x, z - 0.03, 0.075), (0.042, 0.042, 0.035))]
    ghirlanda = f("gto_ghirlanda", q, 0.0125, 1500, 1)
    # capitello della cella: abaco, due volute e il festone fra l'una e l'altra (largo 0,56, alto 0,42; origine alla base)
    q = [("b", (0, 0.385, 0.03), (0.27, 0.035, 0.09)), ("b", (0, 0.30, 0.02), (0.21, 0.06, 0.07)), ("b", (0, 0.02, 0.02), (0.21, 0.02, 0.07))]
    for l in (-1, 1):
        q += [("t", (l * 0.205, 0.26, -0.02), (l * 0.205, 0.26, 0.115), 0.085, 0.085), ("t", (l * 0.205, 0.26, 0.11), (l * 0.205, 0.26, 0.15), 0.04, 0.03)]
        q += [("u", (l * 0.13, 0.17, 0.09), (0.045, 0.045, 0.035)), ("u", (l * 0.07, 0.125, 0.10), (0.045, 0.045, 0.04))]
    q += [("u", (0, 0.11, 0.105), (0.05, 0.05, 0.045)), ("u", (0, 0.29, 0.11), (0.05, 0.055, 0.04))]
    ionico = f("gto_ionico", q, 0.0135, 620, 1)
    return civetta, savoia, (fronde, trofeo), ghirlanda, ionico


def _gto_stemma(z0, civetta):
    """stemma di Galatina: cartoccio coi riccioli, scudo bombato con le chiavi in croce e la civetta, corona a palle con la croce."""
    T, D = "gto_stemma", 0.015
    mezzo = [(0.0, 0.015), (0.10, 0.075), (0.18, 0.035), (0.275, 0.10), (0.27, 0.215), (0.37, 0.27), (0.385, 0.38), (0.30, 0.48), (0.325, 0.62), (0.40, 0.72), (0.38, 0.85), (0.27, 0.87), (0.16, 0.80)]
    mezzo = scultura.curva(mezzo, 3)
    fondo = [(x, z0 + z) for x, z in mezzo] + [(-x, z0 + z) for x, z in reversed(mezzo[1:])]
    c = (0.0, z0 + 0.50)
    fascia = lambda p, da, db: kit.add(T, [kit.P(x, z, d) for d in (da, db) for x, z in p] + [kit.P(*c, db)],
                                       [[i, (i + 1) % len(p), len(p) + (i + 1) % len(p), len(p) + i] for i in range(len(p))] + [[len(p) + i, len(p) + (i + 1) % len(p), 2 * len(p)] for i in range(len(p))])
    fascia(fondo, D - 0.02, D + 0.045)
    for s in (-1, 1):
        scultura.nastro(T, [(s * x * 0.97, z0 + 0.01 + z * 0.98) for x, z in mezzo], 0.040, D, D + 0.095)
        for x, z, r, v in ((0.335, 0.785, 0.105, -1), (0.325, 0.335, 0.085, 1), (0.205, 0.105, 0.075, 1)):
            disc(T, s * x, z0 + z, r * 0.95, D, D + 0.07, seg=14)
            scultura.chiocciola(T, s * x, z0 + z, r, D + 0.02, D + 0.125, s * v, 1.3, 0.34)
            ball(T, s * x, z0 + z, D + 0.08, r * 0.30, seg=6)
    scudo = [(0.0, 0.15), (0.13, 0.235), (0.235, 0.37), (0.265, 0.56), (0.245, 0.745), (0.13, 0.80), (0.0, 0.775)]
    scudo = scultura.curva(scudo, 3)
    giro = [(x, z) for x, z in scudo] + [(-x, z) for x, z in reversed(scudo[1:-1])]
    n, anelli = len(giro), ((1.0, 0.04), (0.97, 0.105), (0.80, 0.135), (0.5, 0.155))        # scudo bombato, ad anelli
    v = [kit.P(x * k, z0 + 0.50 + (z - 0.50) * k, D + h) for k, h in anelli for x, z in giro] + [kit.P(0.0, z0 + 0.50, D + 0.162)]
    kit.add(T, v, [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(3) for i in range(n)] + [[3 * n + i, 3 * n + (i + 1) % n, 4 * n] for i in range(n)])
    scultura.nastro(T, [(x, z0 + z) for x, z in giro + giro[:1]], 0.036, D + 0.04, D + 0.150)
    for s in (-1, 1):                                      # chiavi: anello in alto, asta, ingegno in basso
        kit.tube(T, (s * 0.115, z0 + 0.655, D + 0.165), (-s * 0.105, z0 + 0.455, D + 0.165), 0.018, 0.018, seg=6)
        scultura.tornito(T, s * 0.140, z0 + 0.680, [(0.042, D + 0.13), (0.042, D + 0.165), (0.020, D + 0.165), (0.020, D + 0.13)], seg=10)
        kit.tube(T, (-s * 0.105, z0 + 0.462, D + 0.148), (-s * 0.140, z0 + 0.500, D + 0.148), 0.018, 0.018, seg=4)
    scultura.posa(T, civetta, 0.0, z0 + 0.265, D + 0.115, 1.0)
    # corona: cerchio, giro di palle, foglie, globo e croce
    lathe(T, 0.0, D + 0.03, z0 + 0.835, [(0.0, 0.17), (0.02, 0.205), (0.045, 0.21), (0.06, 0.19), (0.10, 0.205), (0.13, 0.235), (0.15, 0.20), (0.19, 0.12), (0.21, 0.0)], 1.0, 20, squash=0.72)
    for k in range(9):
        a = -math.pi / 2 + math.pi * k / 8
        ball(T, 0.235 * math.sin(a), z0 + 0.985 + 0.018 * (k % 2), D + 0.03 + 0.165 * math.cos(a), 0.042, seg=8)
        if k < 8:
            b = a + math.pi / 16
            ball(T, 0.185 * math.sin(b), z0 + 1.045, D + 0.03 + 0.125 * math.cos(b), 0.034, seg=6)
    ball(T, 0.0, z0 + 1.09, D + 0.07, 0.045, seg=8)
    kit.tube(T, (0.0, z0 + 1.10, D + 0.07), (0.0, z0 + 1.245, D + 0.07), 0.016, 0.020, seg=6)
    kit.tube(T, (-0.048, z0 + 1.19, D + 0.07), (0.048, z0 + 1.19, D + 0.07), 0.018, 0.018, seg=6)


def _gto_ordine(sol):
    """primo ordine: bugnato a corsi alterni, due coppie di lesene, portone ad arco con i cunei, stemma, trabeazione."""
    M, L, K, ZO, LG, L2 = "gto_muro", "gto_lesena", "gto_membri", "gto_zoccolo", "gto_legno", "gto_legno2"
    ZI, R, H, TOP = 3.0, 1.35, 0.683, 6.20                 # imposta e raggio dell'arco, passo dei corsi, sotto l'architrave
    lati = lambda s, a, b: tuple(sorted((s * a, s * b)))
    sol(True)
    for s in (-1, 1):
        box(M, *lati(s, R, 4.14), 0.0, 7.25, -1.0, 0.0)
    scultura.arco_muro(M, 0.0, ZI, R, -R, R, 7.25, -0.62, 0.0, 14)
    box(LG, -R, R, 0.0, ZI + R, -0.40, -0.30)
    sol(False)
    # cunei dell'arco: giunti letti sulla foto (punto sull'arco, gomito, quota del corso); un corso sì e uno no sporge
    G = [((1.32, 3.29), (1.40, 3.49)), ((1.20, 3.62), (1.33, 3.83)), ((1.00, 3.905), (1.22, 4.173)), ((0.76, 4.116), (0.95, 4.515)), ((0.47, 4.266), (0.65, 4.857)), ((0.16, 4.34), (0.20, 4.857))]
    corsi = [(5.54 - H * k, 5.54 - H * k + H / 2) for k in range(0, 7)]                       # corsi sporgenti
    for s in (-1, 1):
        for z0, z1 in corsi:
            for xa, xb, dd in ((3.60, 4.14, 0.075), (2.48, 2.87, 0.05)):                      # cantonale e fra le due lesene
                box(M, *lati(s, xa, xb), z0, z1, -0.02, dd)
            if z0 > 4.80:                                  # accanto allo stemma
                box(M, *lati(s, 0.65, 1.75), z0, z1, -0.02, 0.05)
            elif z0 < 3.0:
                box(M, *lati(s, R - 0.012, 1.75), z0, min(z1, 3.15), -0.05, 0.05)
        for i in (0, 2):                                   # corsi che si piegano nei cunei
            (a, ga), (b, gb) = G[i], G[i + 1]
            for p in ([a, ga, gb, b], [ga, (1.75, ga[1]), (1.75, gb[1]), gb]):
                prism(M, [(s * x, z) for x, z in p], -0.25, 0.05)
        for i in (3, 4):                                   # cunei vicino alla chiave: giunti sottili
            (a, ga), (b, gb) = G[i], G[i + 1]
            u = 0.008
            prism(M, [(s * (a[0] - u), a[1]), (s * (ga[0] - u), min(ga[1], 4.85)), (s * (gb[0] + u), 4.85), (s * (b[0] + u), b[1])], -0.02, 0.016 + 0.016 * (i == 4))
        # lesene: zoccolo, fusto, collarino e capitello a gole; sopra il dado dell'architrave
        for xa, xb in ((1.75, 2.48), (2.87, 3.60)):
            box(L, *lati(s, xa, xb), 1.0, TOP, -0.02, 0.115)
            for z0, z1, a in ((5.83, 5.86, 0.035), (5.89, 5.92, 0.025), (6.00, 6.05, 0.035), (6.05, 6.09, 0.065), (6.09, 6.13, 0.095), (6.13, 6.20, 0.125)):
                box(K, *lati(s, xa - a, xb + a), z0, z1, -0.02, 0.115 + a)
            box(K, *lati(s, xa - 0.05, xb + 0.05), 6.20, 6.42, -0.02, 0.165)
        box(ZO, *lati(s, 1.70, 3.65), 0.0, 0.96, -0.02, 0.15)
        box(K, *lati(s, 1.70, 3.65), 0.96, 1.02, -0.02, 0.165)
        box(ZO, *lati(s, 3.62, 4.18), 0.0, 1.0, -0.02, 0.10)
        box(ZO, *lati(s, R - 0.005, 1.72), 0.0, 1.0, -0.25, 0.07)
    box(K, -0.65, 0.65, 4.857, 4.865, -0.02, 0.02)
    prism(M, [(-0.152, 4.34), (-0.192, 4.85), (0.192, 4.85), (0.152, 4.34)], -0.02, 0.032)    # chiave
    # portone nero: due battenti a riquadri, traversa, lunetta a raggi con la mezza ruota
    prism(LG, [(-R, 2.93), (R, 2.93), (R, 3.16), (-R, 3.16)], -0.31, -0.25)
    box(L2, -R, R, 3.13, 3.17, -0.30, -0.235)
    box("gto_buio", -0.012, 0.012, 0.0, 2.93, -0.31, -0.262)
    for s in (-1, 1):
        for c in (0.09, 0.71):
            for z0, z1 in ((0.10, 0.58), (0.66, 1.16), (1.24, 1.74), (1.82, 2.26), (2.34, 2.82)):
                x0, x1 = lati(s, c, c + 0.54)
                for r in ((x0, x1, z0, z0 + 0.05), (x0, x1, z1 - 0.05, z1), (x0, x0 + 0.05, z0, z1), (x1 - 0.05, x1, z0, z1)):
                    box(L2, *r, -0.31, -0.265)
                box(L2, x0 + 0.11, x1 - 0.11, z0 + 0.11, z1 - 0.11, -0.31, -0.28)
        scultura.nastro("gto_bronzo", [(s * 0.055, 1.40), (s * 0.075, 1.32), (s * 0.055, 1.24)], 0.025, -0.31, -0.22)
    half_disc(LG, 0.0, 3.16, 0.36, -0.31, -0.24, seg=12)
    for k in range(1, 10):
        a = math.pi * k / 10
        kit.tube(L2, (0.36 * math.cos(a), 3.16 + 0.36 * math.sin(a), -0.285), (1.36 * math.cos(a), 3.10 + 1.25 * math.sin(a), -0.285), 0.022, 0.022, seg=4)
    box("gto_terrazzo", -R, R, 0.0, 0.07, -0.30, 0.16)     # soglia
    # riquadro chiaro dello stemma
    box("gto_riquadro", -0.65, 0.65, 4.865, 6.20, -0.02, 0.015)
    # architrave, fregio con gli avancorpi, cornicione dal soffitto a lacunari
    for x0, x1, a in ((-4.14, -1.68, 0.05), (-1.68, 1.68, 0.0), (1.68, 4.14, 0.05)):
        box(M, x0, x1, 6.20, 6.42, -0.02, 0.045 + a)
        box(K, x0 - a, x1 + a, 6.42, 6.47, -0.02, 0.085 + a)
        box(K, x0 - a, x1 + a, 6.47, 6.52, -0.02, 0.12 + a)
        box(M, x0, x1, 6.52, 7.18, -0.02, 0.03 + a)
    for z0, z1, a in ((7.12, 7.18, 0.10), (7.18, 7.24, 0.17)):
        box(K, -4.14 - a, 4.14 + a, z0, z1, -0.95, a)
    for z0, z1, a, mt in ((7.24, 7.40, 0.46, "gto_cornice"), (7.40, 7.47, 0.50, "gto_cornice"), (7.47, 7.54, 0.55, "gto_nero"), (7.54, 7.59, 0.58, "gto_nero")):
        box(mt, -4.14 - a, 4.14 + a, z0, z1, -0.95, a)
        for x0, x1 in ((-4.14 - a - 0.05, -1.62), (1.62, 4.14 + a + 0.05)):
            box(mt, x0, x1, z0, z1, -0.2, a + 0.05)
    for x in (-3.4, -1.15, 1.15, 3.4):                                     # lacunari: cornicetta in rilievo sotto la soletta
        for r in ((x - 0.40, x + 0.40, 0.18, 0.21), (x - 0.40, x + 0.40, 0.40, 0.43), (x - 0.40, x - 0.36, 0.21, 0.40), (x + 0.36, x + 0.40, 0.21, 0.40)):
            box(K, r[0], r[1], 7.225, 7.25, r[2], r[3])
    # targa della via e numero civico
    box("gto_blu2", -3.515, -2.965, 2.825, 3.135, 0.11, 0.124)
    box("gto_targa", -3.50, -2.98, 2.84, 3.12, 0.11, 0.128)
    kit.inscription("VIA", -3.4, -3.08, 3.045, 0.06, 0.13, mat="gto_blu")
    kit.inscription("VITTORIO EMANUELE II", -3.46, -3.02, 2.93, 0.07, 0.13, mat="gto_blu")
    box("gto_targa", -1.66, -1.52, 2.72, 2.84, 0.0, 0.062)
    kit.inscription("35", -1.64, -1.54, 2.78, 0.07, 0.064, mat="gto_blu")


def _gto_pilastro(sol, trofeo):
    """a sinistra della facciata: la fascia intonacata e il pilastro smussato d'angolo, con la lapide e il trofeo d'armi."""
    M, K, CO, NE = "gto_muro", "gto_membri", "gto_cornice", "gto_nero"
    P = [(-4.68, -2.6), (-4.68, 0.0), (-4.95, 0.0), (-6.12, -1.31), (-6.16, -2.6)]             # pianta (x, d)
    cx, cd = -4.8, -2.2

    def giro(mat, z0, z1, a):
        """la pianta del pilastro allargata di a sui lati verso la strada."""
        scultura.lastra(mat, [(-4.68 + a, -2.6), (-4.68 + a, a), (-4.95 - 0.42 * a, a), (-6.12 - a, -1.31 + 0.42 * a), (-6.16 - a, -2.6)], z0, z1)

    sol(True)
    scultura.lastra(M, P, 0.0, 5.80)
    box("gto_calce", -4.70, -4.12, 0.0, 5.75, -1.2, -0.28)
    box(M, -4.70, -4.12, 5.75, 7.20, -1.2, -0.24)
    sol(False)
    for k in range(15):                                    # corsi con la fuga incisa
        z = 0.76 + 0.3415 * k
        if z < 5.7:
            giro(M, z + 0.02, min(z + 0.3215, 5.80), 0.03)
    giro("gto_zoccolo", 0.0, 0.76, 0.06)
    for z0, z1, a, mt in ((5.80, 5.86, 0.06, K), (5.86, 5.92, 0.12, K), (5.92, 6.02, 0.22, K), (6.02, 6.09, 0.27, CO), (6.09, 6.16, 0.31, NE)):
        giro(mt, z0, z1, a)
    sol(True)
    giro(M, 6.16, 6.76, 0.02)
    sol(False)
    giro(K, 6.76, 6.82, 0.07)
    giro(NE, 6.82, 6.95, 0.12)
    # sullo smusso: lapide con le righe consumate, fiamma e fronda, lampada di bronzo; sopra, il trofeo
    ang = math.hypot(6.12 - 4.95, 1.31)
    ux, ud = (4.95 - 6.12) / ang, -1.31 / ang              # lungo lo smusso, verso l'angolo
    mx, md = (-4.95 - 6.12) / 2, -1.31 / 2
    vecchio = list(kit.frame)
    o = kit.P(mx, 0.0, md)
    kit.frame[:] = [o[0], o[1], -ux, ud, ud, ux]           # x cresce verso la facciata (a destra per chi guarda), d verso la strada
    T = "gto_marmo"
    box(T, -0.70, 0.50, 2.20, 3.86, 0.0, 0.10)
    box(T, -0.76, 0.56, 2.12, 2.20, 0.0, 0.14)
    for k in range(9):
        w = (0.40, 0.48, 0.36, 0.46, 0.34, 0.47, 0.42, 0.45, 0.25)[k]
        _gto_riga(-0.10 - w, w - 0.10, 3.32 - 0.125 * k, 0.06, 0.103, k)
    for x, z, h in ((-0.17, 3.60, 0.10), (-0.12, 3.62, 0.17), (-0.05, 3.62, 0.12), (-0.22, 3.62, 0.13)):
        kit.tube("gto_stemma", (x - 0.1, z, 0.12), (x - 0.05, z + h, 0.13), 0.045, 0.008, seg=5)
    ball("gto_stemma", -0.23, 3.53, 0.11, 0.075, seg=8)
    B = "gto_bronzo"                                       # lampada votiva: mensola, vaso, uccello ad ali chiuse
    kit.tube(B, (0.32, 4.02, 0.0), (0.24, 4.12, 0.20), 0.03, 0.045, seg=6)
    lathe(B, 0.22, 0.24, 4.10, [(0.0, 0.03), (0.08, 0.11), (0.22, 0.13), (0.30, 0.09), (0.32, 0.0)], seg=8)
    ball(B, 0.22, 4.50, 0.25, 0.08, seg=8)
    kit.tube(B, (0.22, 4.48, 0.27), (0.20, 4.62, 0.24), 0.05, 0.03, seg=6)
    ball(B, 0.20, 4.65, 0.26, 0.045, seg=6)
    box(CO, -0.80, 0.80, 6.95, 7.02, -0.52, 0.04)
    scultura.posa("gto_fronde", trofeo[0], 0.0, 7.00, -0.30, 1.0, kz=1.05)
    scultura.posa("gto_trofeo", trofeo[1], 0.0, 7.00, -0.24, 1.0, kz=1.05)
    TR = "gto_trofeo"
    for (xa, za, da), (xb, zb, db) in (((-0.80, 7.12, 0.02), (0.42, 7.66, -0.10)), ((0.78, 7.18, 0.06), (-0.50, 7.36, -0.14))):    # cannoni in croce: bocca, fasce, culatta
        q = lambda t: (xa + (xb - xa) * t, za + (zb - za) * t, da + (db - da) * t)
        for t0, t1, r0, r1 in ((0.0, 0.05, 0.115, 0.105), (0.05, 0.12, 0.085, 0.082), (0.12, 0.15, 0.105, 0.105), (0.15, 0.52, 0.086, 0.105), (0.52, 0.56, 0.125, 0.125),
                               (0.56, 0.90, 0.112, 0.125), (0.90, 0.95, 0.145, 0.145), (0.95, 1.0, 0.10, 0.05)):
            kit.tube(TR, q(t0), q(t1), r0, r1, seg=12)
        kit.tube("gto_buio", q(-0.004), q(0.02), 0.060, 0.060, seg=10)
    for x, z, dd, rr in ((-0.50, 7.10, 0.02, 0.095), (-0.32, 7.09, 0.05, 0.09), (-0.41, 7.24, 0.0, 0.09), (0.14, 7.09, 0.08, 0.09), (0.32, 7.09, 0.06, 0.085), (0.23, 7.23, 0.03, 0.085)):
        ball(TR, x, z, dd, rr, seg=9)
    kit.frame[:] = vecchio


def _gto_riga(x0, x1, z, h, d, seme):
    """riga di iscrizione che non si legge: trattini alti come le lettere (il testo vero non si inventa)."""
    r, x = np.random.default_rng(seme * 7 + 3), x0
    while x < x1 - 0.02:
        w = float(r.uniform(0.35, 0.75)) * h
        if r.random() > 0.16:
            zb, zt = z - h / 2, z + h / 2
            kit.add("gto_segni", [kit.P(a, b, d) for a, b in ((x, zb), (x + w * 0.45, zb), (x + w * 0.45, zt), (x, zt))], [[0, 1, 2, 3]])
        x += w + 0.25 * h


def _gto_attico(sol, savoia):
    """attico: la lapide a Vittorio Emanuele II fra due formelle con lo scudo sabaudo, cornice e dado delle volute."""
    A, K, CO, NE, MU = "gto_alto", "gto_membri", "gto_cornice", "gto_nero", "gto_muschio"
    D = -0.17
    sol(True)
    box(A, -3.85, 3.85, 7.59, 9.40, -1.5, D)
    sol(False)
    box(MU, -3.98, 3.98, 7.59, 7.98, -1.55, -0.02)
    for s in (-1, 1):
        lati = lambda a, b: tuple(sorted((s * a, s * b)))
        box(A, *lati(1.86, 3.42), 7.98, 9.40, D - 0.02, D + 0.07)
        x0, x1 = lati(2.06, 3.22)
        for r in ((x0, x1, 8.36, 8.40), (x0, x1, 9.30, 9.34), (x0, x0 + 0.04, 8.40, 9.30), (x1 - 0.04, x1, 8.40, 9.30)):
            box(K, *r, D, D + 0.10)
        scultura.posa("gto_savoia", savoia, s * 2.64, 8.37, D + 0.065, 0.97)
        x0, x1 = lati(3.50, 3.78)
        for r in ((x0, x1, 8.38, 8.41), (x0, x1, 9.29, 9.32), (x0, x0 + 0.03, 8.41, 9.29), (x1 - 0.03, x1, 8.41, 9.29)):
            box(K, *r, D, D + 0.03)
    box("gto_lapide", -1.65, 1.65, 8.34, 9.26, D - 0.02, D + 0.03)
    for r in ((-1.70, 1.70, 8.29, 8.34), (-1.70, 1.70, 9.26, 9.31), (-1.70, -1.65, 8.34, 9.26), (1.65, 1.70, 8.34, 9.26)):
        box(K, *r, D - 0.02, D + 0.05)
    d = D + 0.034
    kit.inscription("VITTORIO EMANUELE II RE D'ITALIA", -1.52, 1.52, 9.02, 0.12, d, mat="gto_segni", res=3)
    _gto_riga(-0.42, 0.42, 9.17, 0.075, d, 11)             # le altre righe nelle foto si leggono solo a pezzi
    for k, w in enumerate((1.15, 1.30, 0.62, 1.25, 0.80, 0.30)):
        _gto_riga(-w, w, 8.885 - 0.092 * k, 0.062, d, 20 + k)
    for z0, z1, a, mt in ((9.36, 9.42, 0.06, K), (9.42, 9.48, 0.13, K), (9.48, 9.60, 0.24, CO), (9.60, 9.66, 0.28, NE), (9.66, 9.72, 0.33, NE)):
        box(mt, -3.85 - a, 3.85 + a, z0, z1, -1.5 - a, D + a)
        for s in (-1, 1):
            box(mt, *sorted((s * (1.80 - 0.4 * a), s * (3.48 + 0.4 * a))), z0, z1, D - 0.1, D + a + 0.07)
    box(MU, -3.70, 3.70, 9.72, 10.16, -1.45, -0.14)


def _gto_orologio(sol, ghirlanda):
    """ordine dell'orologio: riquadro inciso, quadrante con le ore romane, le due volute col rullo, la ghirlanda e la chiocciola."""
    A, K, CO, NE, MU = "gto_alto", "gto_membri", "gto_cornice", "gto_nero", "gto_muschio"
    D, ZC = -0.25, 12.14
    sol(True)
    box(A, -1.93, 1.93, 10.16, 13.92, -1.40, D)
    sol(False)
    box(MU, -1.99, 1.99, 10.16, 10.42, -1.44, D + 0.05)
    # riquadro: quattro angoli con l'ipotenusa curva, concentrica al quadrante
    for sx in (-1, 1):
        for sz in (-1, 1):
            e, z0 = 1.53, 12.18
            arco = [(1.60 * math.cos(t), 1.60 * math.sin(t)) for t in (0.37 + (math.pi / 2 - 0.74) * i / 8 for i in range(9))]
            giro = [(e, e)] + [(min(e, x), min(e, z)) for x, z in arco] + [(e, e)]
            scultura.nastro(K, [(sx * x, z0 + sz * z) for x, z in giro], 0.05, D - 0.02, D + 0.045)
            dentro = [(e - 0.12, e - 0.12)] + [(min(e - 0.12, x * 1.09), min(e - 0.12, z * 1.09)) for x, z in arco[1:-1]]
            prism(A, [(sx * x, z0 + sz * z) for x, z in dentro], D - 0.02, D + 0.022)
    # ghiera tornita, quadrante, ore romane, lancette all'una e cinque
    scultura.tornito(K, 0.0, ZC, [(1.18, D - 0.02), (1.18, D + 0.06), (1.12, D + 0.13), (1.04, D + 0.15), (0.98, D + 0.11), (0.95, D + 0.05), (0.89, D + 0.05), (0.86, D + 0.08), (0.82, D + 0.05), (0.82, D - 0.02)], seg=48)
    disc("gto_quadrante", 0.0, ZC, 0.83, D - 0.02, D + 0.02, seg=40)
    d = D + 0.024
    for h, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        a = math.radians(30 * h)
        _gto_ora(t, a, ZC, 0.48, 0.74, d)
    for a, ln, t in ((math.radians(32.5), 0.36, 0.045), (math.radians(30 + 1.5), 0.62, 0.030)):
        ca, sa = math.cos(a), math.sin(a)
        prism("gto_ore", [(x * ca + y * sa, ZC - x * sa + y * ca) for x, y in ((-t * 0.6, -0.13), (t * 0.6, -0.13), (t, ln * 0.72), (0.0, ln), (-t, ln * 0.72))], d, d + 0.02)
    disc("gto_ore", 0.0, ZC, 0.055, d, d + 0.03, seg=10)
    # volute: fuori il bordo segue la foto, dentro il muro; dietro fanno da contrafforte
    bordo = [(2.03, 13.42), (2.07, 13.05), (2.12, 12.60), (2.21, 12.20), (2.36, 11.86), (2.58, 11.58), (2.82, 11.36), (3.00, 11.14), (3.10, 10.88), (3.08, 10.60), (2.95, 10.38), (2.74, 10.22), (2.45, 10.16)]
    morbido = scultura.curva(bordo, 3)
    for s in (-1, 1):
        sol(True)
        for (xa, za), (xb, zb) in zip(morbido, morbido[1:28]):
            prism(A, [(s * 1.90, za), (s * xa, za), (s * xb, zb), (s * 1.90, zb)], -1.32, D - 0.06)
        x9, z9 = morbido[27]
        prism(A, [(s * 1.90, 10.16)] + [(s * x, z) for x, z in reversed(morbido[27:])] + [(s * 1.90, z9)], -1.32, D - 0.06)
        sol(False)
        scultura.nastro(K, [(s * (x - 0.07), z) for x, z in morbido], [0.10 + 0.05 * min(1.0, i / 20) for i in range(len(morbido))], D - 0.10, D + 0.06)
        kit.spiral(K, s * 2.44, 10.80, 0.62, D - 0.08, D + 0.05, s=s, turns=1.55, t=0.15)
        disc(K, s * 2.44, 10.80, 0.50, D - 0.08, D + 0.0, seg=20)
        _gto_rosetta(s * 2.44, 10.80, D)
        scultura.posa("gto_savoia", ghirlanda, s * 2.00, 11.52, D - 0.02, 1.0, s)
        # rullo in cima, passante, con la chiocciola davanti
        n, r = 14, 0.21
        v = [kit.P(s * (2.17 + rr * math.cos(2 * math.pi * i / n)), 13.52 + rr * math.sin(2 * math.pi * i / n), dd) for rr, dd in ((r, D + 0.06), (r * 0.86, -0.75), (r, -1.38)) for i in range(n)]
        kit.add(CO, v, [list(range(n)), list(range(2 * n, 3 * n))[::-1]] + [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)])
        kit.spiral(K, s * 2.17, 13.52, 0.20, D + 0.05, D + 0.085, s=-s, turns=1.2, t=0.06)
    # cornice
    for z0, z1, a, mt in ((13.90, 13.96, 0.05, K), (13.96, 14.03, 0.11, "gto_stemma"), (14.03, 14.12, 0.18, K), (14.12, 14.22, 0.25, CO), (14.22, 14.33, 0.30, NE)):
        box(mt, -1.93 - a, 1.93 + a, z0, z1, -1.40 - a, D + a)


def _gto_rosetta(x, z, d):
    """fiore a due giri di petali nell'occhio della voluta."""
    for n, r, k, h in ((8, 0.27, 0.11, 0.035), (6, 0.13, 0.075, 0.065)):
        for i in range(n):
            a = 2 * math.pi * i / n + 0.2 * (n == 6)
            pt = [(x + r * math.cos(a) + k * (math.cos(t) * math.cos(a) * 1.15 - math.sin(t) * math.sin(a) * 0.8),
                   z + r * math.sin(a) + k * (math.cos(t) * math.sin(a) * 1.15 + math.sin(t) * math.cos(a) * 0.8)) for t in (math.pi * j / 4 for j in range(8))]
            v = [kit.P(px, pz, d - 0.01) for px, pz in pt] + [kit.P(x + r * math.cos(a), z + r * math.sin(a), d + h + 0.03)]
            kit.add("gto_savoia", v, [[j, (j + 1) % 8, 8] for j in range(8)] + [list(range(8))[::-1]])
    ball("gto_savoia", x, z, d + 0.07, 0.055, seg=8)


def _gto_ora(testo, a, zc, r0, r1, d):
    """numero romano disposto a raggio, col piede verso il centro: aste piatte."""
    segni = {"I": 0.05, "V": 0.11, "X": 0.11}
    largo = sum(segni[c] for c in testo) + 0.012 * (len(testo) - 1)
    x, pezzi = -largo / 2, []
    for c in testo:
        w = segni[c]
        if c == "I":
            pezzi.append(((x + 0.007, 0), (x + 0.043, 0), (x + 0.043, 1), (x + 0.007, 1)))
        elif c == "V":
            pezzi += [((x + 0.040, 0), (x + 0.070, 0), (x + 0.036, 1), (x, 1)), ((x + 0.045, 0), (x + 0.062, 0), (x + w, 1), (x + w - 0.018, 1))]
        else:
            pezzi += [((x + w - 0.036, 0), (x + w, 0), (x + 0.036, 1), (x, 1)), ((x, 0), (x + 0.018, 0), (x + w, 1), (x + w - 0.018, 1))]
        x += w + 0.012
    ca, sa = math.cos(a), math.sin(a)
    for p in pezzi:
        kit.add("gto_ore", [kit.P(px * ca + (r0 + t * (r1 - r0)) * sa, zc - px * sa + (r0 + t * (r1 - r0)) * ca, d) for px, t in p], [[0, 1, 2, 3]])


def _gto_cella(sol, ionico):
    """cella campanaria: fornice passante, lesene binate in conci scuri, capitelli col festone, timpano, due campane, banderuola."""
    A, C, K, CO, NE, MU = "gto_alto", "gto_conci", "gto_membri", "gto_cornice", "gto_nero", "gto_muschio"
    D1, D0, W, R, ZS = -0.42, -1.42, 1.87, 0.74, 17.54
    sol(True)
    box(MU, -2.00, 2.00, 14.33, 14.95, D0 - 0.12, D1 + 0.13)
    for s in (-1, 1):
        box(A, *sorted((s * R, s * W)), 14.95, 18.42, D0, D1)
    sol(False)
    scultura.arco_muro(A, 0.0, ZS, R, -R, R, 18.42, D0, D1, 14)
    for dd, v in ((D1, 1), (D0, -1)):                      # davanti e dietro
        for s in (-1, 1):
            lati = lambda a, b: tuple(sorted((s * a, s * b)))
            f = lambda a: tuple(sorted((dd - 0.03 * v, dd + a * v)))
            for xa, xb in ((0.86, 1.26), (1.45, 1.87)):
                box(A, *lati(xa, xb), 14.95, 15.16, *f(0.075))
                box(C, *lati(xa + 0.02, xb - 0.02), 15.16, 17.42, *f(0.055))
                box(A, *lati(xa + 0.02, xb - 0.02), 17.42, 18.02, *f(0.055))
            box(C, *lati(1.26, 1.45), 15.0, 17.42, *f(0.012))
            box(K, *lati(R, 0.86), 17.44, 17.56, *f(0.035))
            box(K, *lati(1.24, 1.47), 17.44, 17.56, *f(0.045))
            for c in (1.06, 1.66):
                if v > 0:
                    scultura.posa(K, ionico, s * c, 18.00, D1 + 0.03, 0.98)
                else:
                    box(K, *lati(c - 0.24, c + 0.24), 18.20, 18.42, *f(0.12))
    scultura.arco(K, 0.0, ZS, R + 0.09, R + 0.09, 0.09, D1 - 0.02, D1 + 0.035, n=14)
    for s in (-1, 1):                                      # fianchi: conci scuri e cornicetta all'imposta
        x0, x1 = sorted((s * (W - 0.02), s * (W + 0.02)))
        box(C, x0, x1, 15.0, 17.44, D0 + 0.05, D1 - 0.05)
        box(K, *sorted((s * (W - 0.02), s * (W + 0.05))), 17.44, 17.50, D0 - 0.05, D1 + 0.05)
        box(K, *sorted((s * (W - 0.02), s * (W + 0.09))), 17.50, 17.57, D0 - 0.09, D1 + 0.09)
    # trabeazione, timpano, tetto a due falde
    for z0, z1, a, mt in ((18.42, 18.56, 0.07, K), (18.56, 18.60, 0.10, K), (18.60, 18.92, 0.06, A), (18.92, 18.98, 0.13, K), (18.98, 19.06, 0.24, K), (19.06, 19.13, 0.33, CO), (19.13, 19.19, 0.38, CO)):
        box(mt, -W - a, W + a, z0, z1, D0 - a, D1 + a)
    we, zc = W + 0.40, 20.22
    prism(A, [(-W, 19.15), (W, 19.15), (0.0, 19.15 + 0.90 * W / we)], D0 - 0.06, D1 + 0.06)
    for s in (-1, 1):
        for h0, h1, a, mt in ((0.13, 0.24, 0.16, K), (0.07, 0.13, 0.28, K), (0.0, 0.07, 0.40, CO)):   # cornice inclinata: tre gole
            p = [(s * we, 19.19 + 0.10 - h1), (s * we, 19.19 + 0.10 - h0), (0.0, zc - h0), (0.0, zc - h1)]
            if h1 > 0.10:
                p[0] = (s * we * (1 - (h1 - 0.10) / 0.93), 19.19)
                if h0 > 0.10:
                    p[1] = (s * we * (1 - (h0 - 0.10) / 0.93), 19.19)
            prism(mt, p, D0 - a, D1 + a)
        prism(NE, [(s * (we + 0.01), 19.28), (s * (we + 0.01), 19.30), (0.0, zc + 0.02), (0.0, zc)], D0 - 0.41, D1 + 0.41)
    # campane una sull'altra, travi di legno con le staffe, martelli
    DM = (D0 + D1) / 2
    for zb, k, zt in ((15.18, 1.12, 16.10), (16.42, 0.74, 17.12)):
        lathe("gto_bronzo", 0.0, DM, zb, [(0.02, 0.36), (0.0, 0.46), (0.05, 0.455), (0.10, 0.40), (0.22, 0.33), (0.40, 0.285), (0.56, 0.265), (0.64, 0.20), (0.68, 0.0)], k, 18)
        kit.tube("gto_legno", (-R - 0.1, zt, DM), (R + 0.1, zt, DM), 0.115, 0.115, seg=8)
        for x in (-0.16, 0.0, 0.16):
            box("gto_ferro", x - 0.02, x + 0.02, zb + 0.62 * k, zt + 0.13, DM - 0.13, DM + 0.13)
        kit.tube("gto_ferro", (-0.50, zt - 0.05, DM + 0.20), (-0.40 * k - 0.08, zb + 0.14, DM + 0.28), 0.018, 0.018, seg=5)
        ball("gto_ferro", -0.40 * k - 0.06, zb + 0.12, DM + 0.28, 0.055, seg=6)
    # sfera, asta, croce dei venti e banderuola
    ball(A, 0.0, zc + 0.14, DM, 0.17, seg=10)
    F = "gto_ferro"
    kit.tube(F, (0.0, zc + 0.25, DM), (0.0, 22.35, DM), 0.028, 0.018, seg=6)
    kit.tube(F, (-0.32, 21.72, DM), (0.32, 21.72, DM), 0.014, 0.014, seg=5)
    prism(F, [(0.02, 21.88), (0.50, 21.94), (0.36, 21.76), (0.50, 21.58), (0.02, 21.62)], DM - 0.01, DM + 0.01)


def galatina_torre_orologio():
    """Torre dell'Orologio di Galatina: primo ordine bugnato col portone ad arco e lo stemma della città, attico con la lapide a
    Vittorio Emanuele II, quadrante fra due volute, cella con le due campane; a sinistra il pilastro d'angolo col trofeo d'armi.
    Pianta dal DBT, alzato da sei foto (camere risolte); retro e fianco su Via Umberto I sono plausibili."""
    M, K, CO, NE = "gto_muro", "gto_membri", "gto_cornice", "gto_nero"
    civetta, savoia, trofeo, ghirlanda, ionico = _gto_sculture()
    kit.frame[:] = [GTO_F[0], GTO_F[1], 1, 0, 0, -1]       # x lungo la facciata, d verso la strada
    sol = _collisioni_inizio()

    # 1. Corpo dietro la facciata (plausibile): pietra liscia, cornice, terrazzo; fianco su Via Umberto I
    sol(True)
    slab(M, GTO_Q, 0.0, 6.6)
    sol(False)
    slab("gto_zoccolo", poly_offset(GTO_Q, 0.05), 0.0, 0.76)
    slab(K, poly_offset(GTO_Q, 0.10), 6.6, 6.72)
    slab(CO, poly_offset(GTO_Q, 0.20), 6.72, 6.84)
    _tappo(M, GTO_Q, [poly_offset(GTO_Q, -0.3)], 6.84, 7.45)
    _tappo(NE, poly_offset(GTO_Q, 0.04), [poly_offset(GTO_Q, -0.34)], 7.45, 7.53)
    slab("gto_terrazzo", poly_offset(GTO_Q, -0.25), 6.8, 6.9)
    hl = kit.set_frame(GTO_Q[3], GTO_Q[2])                 # fianco libero, su Via Umberto I
    for z in np.arange(0.76, 6.3, 0.683):
        for x in (-hl + 0.3, hl - 0.9):
            box(M, x - 0.3, x + 0.3, z + 0.02, min(z + 0.663, 6.58), -0.02, 0.05)
    for x in (-2.0, 1.0):
        box("gto_buio", x - 0.5, x + 0.5, 2.6, 4.5, 0.0, 0.02)
        for a, b in ((-0.70, -0.5), (0.5, 0.70)):
            box(K, x + a, x + b, 2.6, 4.5, 0.0, 0.10)
        box(K, x - 0.70, x + 0.70, 4.5, 4.70, 0.0, 0.10)
        box(K, x - 0.80, x + 0.80, 4.70, 4.80, 0.0, 0.20)
        box(K, x - 0.78, x + 0.78, 2.44, 2.6, 0.0, 0.16)
        for k in (-0.25, 0.0, 0.25):
            box("gto_ferro", x + k - 0.015, x + k + 0.015, 2.6, 4.5, 0.03, 0.06)
        for z in (3.1, 3.55, 4.0):
            box("gto_ferro", x - 0.5, x + 0.5, z - 0.015, z + 0.015, 0.03, 0.06)

    # 2. Facciata e torre, nelle unità delle foto (GTO_S metri l'una, attorno al centro della facciata)
    kit.frame[:] = [GTO_F[0], GTO_F[1], 1, 0, 0, -1]
    diretto = kit.add
    kit.add = lambda mat, v, f: diretto(mat, [(GTO_F[0] + (x - GTO_F[0]) * GTO_S, GTO_F[1] + (y - GTO_F[1]) * GTO_S, z * GTO_S) for x, y, z in v], f)
    _gto_ordine(sol)
    _gto_stemma(4.89, civetta)
    _gto_pilastro(sol, trofeo)
    _gto_attico(sol, savoia)
    _gto_orologio(sol, ghirlanda)
    _gto_cella(sol, ionico)
    # dietro l'orologio: vano della scala in pietra grezza (se ne vede uno spigolo a destra)
    sol(True)
    box("gto_grezzo", 0.7, 2.50, 6.9, 12.45, -2.8, -1.30)
    sol(False)
    prism("gto_grezzo", [(0.7, 12.45), (2.50, 12.45), (1.70, 13.0), (0.7, 13.0)], -2.8, -1.30)
    box("gto_buio", 1.2, 1.95, 6.9, 8.9, -2.83, -2.78)    # porticina sul terrazzo
    kit.add = diretto

    ob = kit.build("galatina_torre_orologio")
    ob["lod1_min"] = 0.12
    ob["lod1_fermi"] = "gto_ore,gto_quadrante,gto_conci,gto_alto,gto_lesena,gto_muro,gto_targa,gto_blu2"
    if "bozza" not in sys.argv:                            # "-- bozza": salta la pulizia nei giri di prova
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    _collisioni_fine("galatina_torre_orologio_collisioni")
    spec = {"gto_muro": ("conci", 256, 7, 3, 0.045, 0.97, 0.07), "gto_lesena": ("conci", 256, 5, 3, 0.025, 0.97, 0.045), "gto_alto": ("conci", 256, 6, 3, 0.03, 0.96, 0.09),
            "gto_zoccolo": ("rumore", 256, 0.16, 0.05), "gto_conci": ("conci", 256, 7, 4, 0.10, 1.42, 0.12), "gto_grezzo": ("conci", 256, 13, 8, 0.07, 0.82, 0.12),
            "gto_membri": ("rumore", 128, 0.09, 0.004), "gto_cornice": ("rumore", 128, 0.22, 0.01), "gto_nero": ("rumore", 128, 0.24, 0.01),
            "gto_muschio": ("rumore", 128, 0.26, 0.02), "gto_calce": ("rumore", 128, 0.07, 0.004), "gto_lapide": ("rumore", 128, 0.06, 0.004),
            "gto_riquadro": ("rumore", 128, 0.08, 0.004), "gto_stemma": ("rumore", 128, 0.12, 0.004), "gto_savoia": ("rumore", 128, 0.12, 0.004),
            "gto_trofeo": ("rumore", 128, 0.22, 0.01), "gto_fronde": ("rumore", 128, 0.22, 0.01), "gto_marmo": ("rumore", 128, 0.12, 0.01), "gto_terrazzo": ("conci", 128, 5, 5, 0.05, 0.85, 0.08)}
    scultura.vesti(ob, _pietre_texture("galatina_torre_", 1861, spec))


# ---- Nardò, chiesa di San Domenico ------------------------------------------------------
# Origine (punto del luogo): 1 m dentro la facciata, sul suo asse; la facciata guarda a sud-ovest (heading 59.3).
# Misure: prospetto raddrizzato da una foto frontale con una fotocamera ricostruita (posa, focale, sporgenze), asse e
# larghezza controllati sull'ortofoto. Nelle "unità di foto" 1 = 1.25 m: la sagoma OSM della facciata (13.7 m) è stretta,
# quella vera è larga 17.2 m ed è spostata di 2.3 m verso la Fontana del Toro. Vedi Tools/sorgenti/nardo_san_domenico/.
kit.COLORS.update({
    "nsd_muro": (0.83, 0.72, 0.56), "nsd_alto": (0.82, 0.74, 0.61), "nsd_zoccolo": (0.90, 0.84, 0.75), "nsd_membri": (0.77, 0.66, 0.50),
    "nsd_colonna": (0.80, 0.69, 0.53), "nsd_fregio": (0.81, 0.70, 0.54), "nsd_dentelli": (0.77, 0.63, 0.46),
    "nsd_cornice": (0.50, 0.43, 0.34), "nsd_chiaro": (0.90, 0.81, 0.67), "nsd_calce": (0.93, 0.92, 0.88),
    "nsd_fondo": (0.88, 0.80, 0.70), "nsd_figure": (0.76, 0.65, 0.49), "nsd_statua": (0.86, 0.79, 0.67),
    "nsd_gradino": (0.90, 0.88, 0.83), "nsd_tetto": (0.63, 0.57, 0.46), "nsd_buio": (0.10, 0.09, 0.08),
    "nsd_vetro": (0.22, 0.29, 0.38), "nsd_ombra": (0.36, 0.30, 0.23), "nsd_grata": (0.45, 0.26, 0.17), "nsd_porta": (0.40, 0.17, 0.11),
})
kit.TILE.update({"nsd_muro": 3.0, "nsd_zoccolo": 4.0, "nsd_membri": 2.0, "nsd_colonna": 0.62, "nsd_fregio": 1.5, "nsd_alto": 3.0, "nsd_statua": 1.0, "nsd_porta": 1.0, "nsd_grata": 1.0,
                 "nsd_dentelli": 1.2, "nsd_cornice": 2.0, "nsd_chiaro": 2.0, "nsd_calce": 5.0, "nsd_fondo": 3.0,
                 "nsd_figure": 1.0, "nsd_gradino": 3.0, "nsd_tetto": 4.0})


def _nsd_trab(x0, x1, d, l=1, r=1):
    """un tratto della trabeazione bassa (unità di foto) che sporge di d: architrave, fregio scolpito, dentelli, cornicione.
    l, r = 1 se da quel lato la cornice gira l'angolo."""
    for mat, z0, z1, s in (("nsd_membri", 7.14, 7.32, 0.0), ("nsd_membri", 7.32, 7.50, 0.04), ("nsd_fregio", 7.50, 7.92, -0.02),
                           ("nsd_membri", 7.92, 7.99, 0.08), ("nsd_dentelli", 7.99, 8.13, 0.13), ("nsd_membri", 8.13, 8.30, 0.24),
                           ("nsd_cornice", 8.30, 8.42, 0.34), ("nsd_cornice", 8.42, 8.57, 0.42)):
        box(mat, x0 - s * l, x1 + s * r, z0, z1, -0.45, d + s)


def _nsd_podio(x0, x1, d):
    """un tratto del basamento: scarpa bassa, muro sbiancato, cimasa."""
    box("nsd_alto", x0 - 0.05, x1 + 0.05, 0.0, 1.0, -0.4, d + 0.05)
    box("nsd_zoccolo", x0, x1, 1.0, 2.60, -0.4, d)
    box("nsd_membri", x0 - 0.05, x1 + 0.05, 2.60, 2.70, -0.4, d + 0.05)
    box("nsd_membri", x0 - 0.10, x1 + 0.10, 2.70, 2.80, -0.4, d + 0.10)


def _nsd_colonna(D, x, d, seg=16):
    """colonna su dado: fusto scanalato in due rocchi con l'anello a un terzo, capitello corinzio."""
    box("nsd_membri", x - 0.29, x + 0.29, 2.80, 3.02, d - 0.28, d + 0.24)
    lathe("nsd_membri", x, d, 3.02, [(0.0, 0.28), (0.02, 0.295), (0.05, 0.28), (0.07, 0.255), (0.10, 0.25)], seg=seg)
    lathe("nsd_colonna", x, d, 3.12, [(0.0, 0.25), (1.02, 0.245)], seg=seg)
    lathe("nsd_membri", x, d, 4.14, [(0.0, 0.25), (0.03, 0.285), (0.08, 0.29), (0.11, 0.26), (0.13, 0.27), (0.16, 0.225)], seg=seg)
    lathe("nsd_colonna", x, d, 4.30, [(0.0, 0.22), (1.2, 0.215), (2.40, 0.195)], seg=seg)
    lathe("nsd_membri", x, d, 6.68, [(0.0, 0.20), (0.025, 0.22), (0.05, 0.20)], seg=seg)
    scultura.posa("nsd_figure", D["capitello"], x, 6.70, d, 1.0)
    box("nsd_membri", x - 0.28, x + 0.28, 7.10, 7.14, d - 0.25, d + 0.27)


def _nsd_erma(D, x, d, sopra="mani", s=1, k=1.0):
    """erma tra le colonne: piede a ricciolo, busto barbuto, dado e figurina in cima (seduta, oppure nuda in piedi)."""
    F = "nsd_figure"
    scultura.posa(F, D["piede"], x, 3.02, d, k, s, 1.0)
    scultura.posa(F, D["erma"], x, 4.20, d, k, s, 1.0)
    box("nsd_membri", x - 0.19 * k, x + 0.19 * k, 5.54, 5.64, d - 0.14, d + 0.22 * k)
    scultura.posa(F, D[sopra], x, 5.64, d + 0.02, 1.08, s)


def _nsd_medaglione(x, z, d, r=0.37):
    """rosone tondo del basamento."""
    m = "nsd_zoccolo"
    disc(m, x, z, r, d, d + 0.025, seg=24)
    scultura.arco(m, x, z, r, r, 0.07, d, d + 0.06, n=24, t1=2 * math.pi)
    for k in range(6):
        a = math.pi * k / 3
        kit.prism(m, [(x + q * math.cos(a + g), z + q * math.sin(a + g)) for q, g in ((0.05, 0.0), (0.16, -0.45), (0.24, -0.25), (0.27, 0.0), (0.24, 0.25), (0.16, 0.45))], d, d + 0.055)
    ball(m, x, z, d + 0.03, 0.08, seg=10)


def nardo_san_domenico():
    M, ZO, K, FR, CO, CH, CA, BU = "nsd_muro", "nsd_zoccolo", "nsd_membri", "nsd_fregio", "nsd_cornice", "nsd_chiaro", "nsd_calce", "nsd_buio"
    S, YF = 1.25, -0.625                                   # scala delle unità di foto; y del filo del muro di facciata
    sol = _collisioni_inizio()
    diretto = kit.add

    def scalato(mat, verts, faces):
        diretto(mat, [(x * S, (y - YF) * S + YF, z * S) for x, y, z in verts], faces)

    def davanti():
        kit.frame[:] = [0.0, YF, 1.0, 0.0, 0.0, -1.0]

    # ======== parte in unità di foto: facciata e fianchi ========
    D = scultura.figure()
    kit.add = scalato
    davanti()
    sol(False)
    # 1. Basamento: tratti rientrati, dadi sotto le coppie di colonne, zoccolo scolpito
    for s in (-1, 1):
        def X(a, b):
            return (s * a, s * b) if s > 0 else (s * b, s * a)
        sol(True)
        _nsd_podio(*X(0.98, 6.60), 0.12)
        _nsd_podio(*X(2.52, 3.92), 0.46)
        _nsd_podio(*X(5.36, 6.92), 0.46)
        sol(False)
        box(K, *X(0.98, 6.60), 2.80, 3.02, -0.4, 0.08)
        _nsd_medaglione(s * 3.22, 1.78, 0.46)
        _nsd_medaglione(s * 6.15, 1.78, 0.46)
        # 2. Muro del primo ordine con la nicchia ad arco, oculo dalla ghirlanda e cherubino
        sol(True)
        box(M, *X(0.80, 4.12), 3.02, 7.14, -0.45, 0.0)
        box(M, *X(5.28, 6.50), 3.02, 7.14, -0.45, 0.0)
        sol(False)
        box(M, *X(4.12, 5.28), 3.02, 7.14, -0.45, -0.14)
        _arco_muro(M, s * 4.70, 6.36, 0.58, *X(4.12, 5.28), 7.14, -0.45, 0.0, 10)
        scultura.arco(K, s * 4.70, 6.36, 0.70, 0.70, 0.12, -0.02, 0.07, n=10)
        ball("nsd_figure", s * 4.70, 7.04, 0.08, 0.11, seg=10)
        disc("nsd_fondo", s * 4.70, 5.79, 0.38, -0.15, -0.10, seg=14)
        scultura.arco("nsd_figure", s * 4.70, 5.79, 0.54, 0.54, 0.12, -0.15, 0.06, n=14, t1=2 * math.pi)
        scultura.arco(K, s * 4.70, 5.79, 0.43, 0.43, 0.08, -0.15, 0.0, n=14, t1=2 * math.pi)
        scultura.posa("nsd_figure", D["cherubino"], s * 4.70, 5.15, -0.06, 1.0, s)
        # 3. Colonne binate ed erme
        for cx in (2.86, 3.56, 5.68, 6.34):
            _nsd_colonna(D, s * cx, 0.24)
        for i, cx in enumerate((2.50, 3.21, 3.93, 5.31, 6.01)):
            _nsd_erma(D, s * cx, 0.10, ("mani", "libro", "palla", "mani", "palla")[i], s)
        # erma grande accanto al portale: maschera, busto, figura nuda che regge il capitello
        box(K, *X(1.62, 2.10), 3.02, 6.86, 0.0, 0.10)
        _nsd_erma(D, s * 1.86, 0.16, "nudo", s, 1.25)
        lathe("nsd_figure", s * 1.86, 0.16, 6.76, [(0.0, 0.16), (0.12, 0.20), (0.24, 0.29), (0.30, 0.24)], seg=8)
        box(K, *X(1.60, 2.12), 7.05, 7.14, -0.1, 0.36)
        # 4. Trabeazione: dadi sopra colonne ed erme, tratti rientrati
        _nsd_trab(*X(2.06, 6.60), 0.10, 0, 0)
        _nsd_trab(*X(1.62, 2.10), 0.30)
        _nsd_trab(*X(2.60, 3.84), 0.46)
        _nsd_trab(*X(5.42, 6.92), 0.46)
    # angoli: erma grande in diagonale con lo stemma traforato
    for s in (-1, 1):
        kit.frame[:] = [s * 6.62, YF - 0.12, 0.7071, s * 0.7071, s * 0.7071, -0.7071]
        box(K, -0.24, 0.24, 2.80, 3.02, -0.35, 0.22)
        scultura.posa("nsd_figure", D["piede"], 0.0, 3.02, 0.0, 1.6, s, 1.0)
        scultura.posa("nsd_figure", D["erma"], 0.0, 4.20, 0.02, 1.6, s, 1.07)
        box(K, -0.24, 0.24, 5.62, 5.74, -0.2, 0.28)
        scultura.posa("nsd_figure", D["stemma"], 0.0, 6.26, 0.10, 0.95, s)
        lathe("nsd_figure", 0.0, 0.0, 6.72, [(0.0, 0.18), (0.16, 0.24), (0.34, 0.32)], seg=8)
    davanti()
    _nsd_trab(-1.66, 1.66, 0.12, 0, 0)
    # 5. Portale: gradini, piedistalli, colonne, trabeazione, lunetta con stemmi e angeli
    sol(True)
    box("nsd_gradino", -2.10, 2.10, 0.0, 0.17, -0.1, 1.58)
    box("nsd_gradino", -1.60, 1.60, 0.17, 0.33, -0.1, 1.24)
    box("nsd_gradino", -0.82, 0.82, 0.33, 0.48, -0.3, 0.92)
    box("nsd_gradino", -0.82, 0.82, 0.48, 0.62, -0.4, 0.62)
    box(M, -0.98, 0.98, 3.72, 7.14, -0.45, 0.0)
    for s in (-1, 1):
        box(CH, s * 1.20 - 0.31, s * 1.20 + 0.31, 0.33, 1.72, 0.22, 0.86)
    box("nsd_porta", -0.80, 0.80, 0.60, 3.74, -0.30, -0.20)
    sol(False)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.80, s * 1.02))
        box(FR, x0, x1, 0.62, 3.94, -0.35, 0.18)           # stipiti scolpiti
        c = s * 1.20
        box(CH, c - 0.37, c + 0.37, 0.33, 0.50, 0.16, 0.92)
        box(CH, c - 0.37, c + 0.37, 1.72, 1.84, 0.16, 0.92)
        box(K, c - 0.20, c + 0.20, 0.66, 1.56, 0.86, 0.88)
        lathe(CH, c, 0.54, 1.84, [(0.0, 0.29), (0.07, 0.29), (0.12, 0.23), (0.17, 0.27), (0.23, 0.215)], seg=10)
        lathe(FR, c, 0.54, 2.07, [(0.0, 0.215), (0.70, 0.205)], seg=10)
        lathe("nsd_colonna", c, 0.54, 2.77, [(0.0, 0.205), (0.05, 0.19), (1.28, 0.175)], seg=10)
        scultura.posa(CH, D["capitello"], c, 3.98, 0.54, 0.92)
        box(CH, c - 0.29, c + 0.29, 4.32, 4.40, 0.25, 0.83)
        box(CH, c - 0.27, c + 0.27, 4.40, 4.78, 0.0, 0.30)    # architrave di fianco, dal muro alla colonna
        box(K, *sorted((s * 0.86, s * 1.14)), 0.62, 4.40, 0.0, 0.14)
        for z in (0.98, 1.72, 2.46, 3.20):                 # specchiature e borchie della porta
            box("nsd_porta", *sorted((s * 0.10, s * 0.70)), z - 0.30, z + 0.30, -0.20, -0.17)
            disc("nsd_figure", s * 0.40, z, 0.10, -0.17, -0.13, seg=8)
    box(BU, -0.015, 0.015, 0.62, 3.72, -0.20, -0.16)
    box(FR, -1.02, 1.02, 3.72, 3.94, -0.35, 0.18)
    box(CH, -1.50, 1.50, 4.40, 4.58, 0.0, 0.80)
    box(CH, -1.54, 1.54, 4.58, 4.70, 0.0, 0.84)
    box(FR, -1.48, 1.48, 4.70, 5.02, 0.0, 0.78)
    box("nsd_dentelli", -1.52, 1.52, 5.02, 5.14, 0.0, 0.86)
    box(K, -1.66, 1.66, 5.14, 5.28, 0.0, 0.94)
    box(CO, -1.76, 1.76, 5.28, 5.40, 0.0, 1.02)
    box("nsd_fondo", -1.10, 1.10, 5.40, 5.62, 0.0, 0.03)
    kit.prism("nsd_fondo", arc_pts(0.0, 5.62, 0.98, 0.95, n=10), 0.0, 0.03)
    scultura.arco(K, 0.0, 5.62, 1.24, 1.20, 0.13, 0.0, 0.30, n=14)
    scultura.arco("nsd_figure", 0.0, 5.62, 1.11, 1.07, 0.15, 0.0, 0.20, n=14)
    for k in range(9):                                     # riccioli sotto l'arco
        a = math.pi * (k + 0.5) / 9
        ball("nsd_figure", 1.01 * math.cos(a), 5.62 + 0.98 * math.sin(a), 0.20, 0.09, seg=8)
    lathe(K, 0.0, 0.32, 5.40, [(0.0, 0.40), (0.14, 0.34), (0.20, 0.38), (0.30, 0.20)], seg=8, squash=0.6)
    for s in (-1, 1):
        scultura.posa(CH, D["stemma"], s * 1.32, 6.02, 0.30, 0.74, s)
        kit.prism(CH, [(s * 1.32 - 0.32, 5.40), (s * 1.32 + 0.32, 5.40), (s * 1.32 + 0.20, 5.64), (s * 1.32 - 0.20, 5.64)], 0.05, 0.44)
        scultura.posa("nsd_figure", D["angelo"], s * 1.36, 6.42, 0.16, 0.95, s)
    box(K, -0.75, 0.75, 6.86, 6.93, 0.0, 0.16)
    box(CH, -0.30, 0.30, 6.92, 7.10, 0.0, 0.40)            # cartiglio con il nome di Maria
    kit.inscription("S·M", -0.2, 0.2, 7.01, 0.12, 0.41, "lettere")

    # 6. Ordine alto: muro con finestrone, nicchie dei santi e nicchione in alto
    sol(True)
    box("nsd_alto", -4.05, 4.05, 8.40, 9.85, -1.05, 0.0)
    box("nsd_alto", -4.05, 4.05, 9.85, 16.10, -1.05, -0.52)
    sol(False)
    for s in (-1, 1):
        def X(a, b):
            return (s * a, s * b) if s > 0 else (s * b, s * a)
        box("nsd_alto", *X(0.65, 1.35), 9.85, 11.45, -0.52, 0.0)
        box("nsd_alto", *X(1.35, 2.85), 9.85, 10.60, -0.52, 0.0)
        box("nsd_alto", *X(1.35, 1.74), 10.60, 12.00, -0.52, 0.0)
        box("nsd_alto", *X(2.40, 2.85), 10.60, 12.00, -0.52, 0.0)
        _arco_muro("nsd_alto", s * 2.07, 12.00, 0.33, *X(1.35, 2.85), 13.00, -0.52, 0.0, 8)
        box("nsd_alto", *X(2.85, 4.05), 9.85, 16.00, -0.52, 0.0)
        box("nsd_alto", *X(0.80, 2.85), 13.00, 16.00, -0.52, 0.0)
        box("nsd_fondo", *X(1.70, 2.44), 10.60, 12.40, -0.52, -0.30)
        for k in range(7):                                 # conchiglia della nicchia
            a = math.pi * (k + 0.5) / 7
            tube(K, (s * 2.07, 12.02, -0.24), (s * 2.07 + 0.36 * math.cos(a), 12.02 + 0.38 * math.sin(a), 0.03), 0.02, 0.055, seg=4)
        scultura.posa("nsd_statua", D["santo" if s < 0 else "santa"], s * 2.07, 10.60, -0.02, 0.92, s)
        # ali a voluta con il bordo, ricciolo e vaso
        curva = [(4.72, 10.60), (4.80, 10.20), (5.00, 9.80), (5.32, 9.45), (5.75, 9.20), (6.25, 9.08)]
        sol(True)
        box("nsd_alto", *X(4.05, 4.72), 8.40, 12.48, -0.95, -0.02)
        sol(False)
        for (xa, za), (xb, zb) in zip(curva, curva[1:]):
            kit.prism("nsd_alto", [(s * xa, 8.40), (s * xb, 8.40), (s * xb, zb), (s * xa, za)][::s], -0.80, -0.02)
            kit.prism(K, [(s * xa, za - 0.10), (s * xb, zb - 0.10), (s * xb, zb + 0.03), (s * xa, za + 0.03)][::s], -0.82, 0.05)
        for (xa, za), (xb, zb) in zip([(4.05, 13.05), (4.12, 12.78), (4.28, 12.58), (4.50, 12.48)], [(4.12, 12.78), (4.28, 12.58), (4.50, 12.48)]):
            kit.prism("nsd_alto", [(s * xa, 12.45), (s * xb, 12.45), (s * xb, zb), (s * xa, za)][::s], -0.80, -0.02)
        box(K, *X(4.64, 4.78), 10.60, 12.50, -0.97, 0.05)
        disc(K, s * 4.66, 12.52, 0.13, -0.97, 0.10, seg=10)
        disc("nsd_alto", s * 6.02, 9.52, 0.60, -0.62, 0.06, seg=18)
        kit.spiral(K, s * 6.02, 9.52, 0.60, 0.06, 0.12, s=-s, turns=1.5, t=0.13)
        lathe(K, s * 6.08, -0.20, 10.04, [(0.0, 0.27), (0.14, 0.20), (0.22, 0.17), (0.32, 0.28), (0.50, 0.37), (0.68, 0.34), (0.86, 0.18),
                                          (0.95, 0.09), (1.16, 0.07), (1.24, 0.16), (1.36, 0.12), (1.62, 0.03)], seg=8)
        # 7. Lesene giganti binate con fascia, stemmi al posto dei capitelli e volute
        for a, b in ((2.86, 3.36), (3.47, 4.02)):
            box("nsd_alto", *X(a, b), 8.57, 14.16, 0.0, 0.12)
            box("nsd_alto", *X(a + 0.09, b - 0.09), 10.62, 13.98, 0.12, 0.145)
            box(K, *X(a - 0.04, b + 0.04), 8.57, 8.80, 0.0, 0.18)
            box(K, *X(a - 0.04, b + 0.04), 10.40, 10.50, 0.0, 0.18)
        box(BU, *X(3.36, 3.47), 10.50, 13.62, 0.0, 0.012)
        box(K, *X(2.80, 4.08), 14.14, 14.28, 0.0, 0.22)
        box("nsd_alto", *X(2.88, 4.02), 14.28, 15.55, 0.0, 0.12)
        scultura.posa("nsd_figure", D["stemma"], s * 3.45, 14.90, 0.10, 1.05, s)
        for q in (-1, 1):
            xv = s * 3.45 + q * 0.47
            disc(K, xv, 15.52, 0.15, 0.0, 0.34, seg=10)
            disc("nsd_figure", xv, 15.52, 0.07, 0.34, 0.38, seg=6)
            tube("nsd_figure", (xv, 15.35, 0.16), (s * 3.45 + q * 0.42, 14.45, 0.14), 0.07, 0.03, seg=5)
        box(K, *X(2.84, 4.06), 15.60, 15.72, 0.0, 0.32)
        disc(K, s * 4.20, 15.22, 0.17, -0.75, -0.05, seg=16)   # mensolone sul fianco
        box(K, *X(4.05, 4.30), 15.22, 15.72, -0.75, -0.05)
        # 8. Riquadri, lesene del nicchione, cornicione a sbalzo con le mensole
        for a, b, c, e in ((1.50, 2.44, 13.80, 13.88), (1.50, 2.44, 14.86, 14.94), (1.50, 1.58, 13.88, 14.86), (2.36, 2.44, 13.88, 14.86)):
            box(K, *X(a, b), c, e, 0.0, 0.06)
        box(FR, *X(1.88, 2.06), 14.05, 14.70, 0.0, 0.05)
        box(K, *X(1.90, 2.18), 15.36, 15.74, 0.0, 0.24)
        box(K, *X(0.88, 1.22), 13.66, 15.42, 0.0, 0.10)
        lathe("nsd_figure", s * 1.05, 0.02, 15.42, [(0.0, 0.17), (0.14, 0.20), (0.28, 0.27)], seg=8, squash=0.8)
        box(FR, *X(1.24, 2.84), 15.56, 15.74, 0.0, 0.05)
        # lastra sottile retta da mensole alte: la punta sporge 0.9 (tre foto incrociate), il muro sotto resta indietro
        for mat, x0, x1, z0, z1, d in ((K, 0.86, 4.10, 15.60, 15.71, 0.16), (K, 0.84, 4.13, 15.71, 15.84, 0.21), (K, 0.80, 4.18, 15.84, 15.92, 0.30),
                                       (FR, 0.82, 4.14, 15.92, 16.40, 0.22), ("nsd_ombra", 0.36, 4.38, 16.40, 16.46, 0.72), (K, 0.26, 4.44, 16.46, 16.56, 0.80),
                                       (CO, 0.13, 4.52, 16.56, 16.74, 0.88)):
            box(mat, *X(x0, x1), z0, z1, -1.12, d)
        for k in range(6):                                 # mensole a ricciolo: alte contro il muro, sottili in punta
            c = 1.00 + 0.60 * k
            wedge("nsd_alto", *X(c - 0.12, c + 0.12), [(0.0, 15.93), (0.36, 15.95), (0.44, 16.04), (0.46, 16.14), (0.62, 16.22), (0.64, 16.41), (0.0, 16.41)])
        for y in (-0.15, -0.60, -1.0):                     # e sul fianco
            box("nsd_alto", *X(4.12, 4.34), 16.08, 16.41, y - 0.10, y + 0.10)
        # 9. Ordine attorno al finestrone: lesene scolpite, colonnine delle nicchie, trabeazioni, davanzali
        box(FR, *X(0.93, 1.21), 9.92, 12.56, 0.0, 0.14)
        lathe("nsd_figure", s * 1.07, 0.06, 12.56, [(0.0, 0.15), (0.14, 0.18), (0.30, 0.25)], seg=8, squash=0.8)
        for a, b in ((1.44, 1.66), (2.50, 2.74)):
            box(FR, *X(a, b), 10.60, 12.28, 0.0, 0.10)
            box("nsd_figure", *X(a - 0.05, b + 0.05), 12.28, 12.54, 0.0, 0.17)
        box(K, *X(1.36, 2.80), 12.54, 12.68, 0.0, 0.13)
        box(FR, *X(1.36, 2.80), 12.68, 12.90, 0.0, 0.10)
        box("nsd_dentelli", *X(1.36, 2.84), 12.90, 12.98, 0.0, 0.18)
        box(CO, *X(1.36, 2.92), 12.98, 13.12, 0.0, 0.28)
        for a, b in ((1.36, 1.72), (2.46, 2.82)):
            box(CO, *X(a, b + 0.08), 12.98, 13.14, 0.0, 0.38)
        box(K, *X(0.90, 1.24), 12.86, 13.30, 0.0, 0.26)
        box(CO, *X(0.82, 1.36), 13.40, 13.66, 0.0, 0.48)
        box(K, *X(1.36, 2.90), 10.44, 10.60, 0.0, 0.34)    # mensola del santo, coi peducci
        box("nsd_dentelli", *X(1.50, 2.76), 10.16, 10.44, 0.0, 0.12)
        for c in (1.55, 2.62):
            lathe("nsd_figure", s * c, 0.06, 10.02, [(0.0, 0.03), (0.14, 0.10), (0.42, 0.15)], seg=6)
        lathe("nsd_figure", s * 1.10, 0.10, 9.12, [(0.0, 0.03), (0.16, 0.12), (0.50, 0.20)], seg=7)
        box(K, *X(0.84, 1.42), 9.62, 9.92, 0.0, 0.42)
        box(K, *X(0.66, 0.82), 9.88, 11.45, 0.0, 0.08)
    # parti sull'asse
    _arco_muro("nsd_alto", 0.0, 11.45, 0.65, -1.35, 1.35, 13.00, -0.52, 0.0, 12)
    scultura.arco(K, 0.0, 11.45, 0.82, 0.82, 0.16, 0.0, 0.10, n=12)
    scultura.arco(FR, 0.0, 11.45, 0.90, 0.90, 0.09, 0.0, 0.15, n=12)
    box("nsd_vetro", -0.66, 0.66, 9.85, 11.45, -0.30, -0.26)
    half_disc("nsd_vetro", 0.0, 11.45, 0.66, -0.30, -0.26, seg=12)
    for k in range(6):                                     # grata del finestrone
        x = -0.55 + 0.22 * k
        box("nsd_grata", x - 0.016, x + 0.016, 9.85, 11.45 + math.sqrt(0.65 ** 2 - x * x), -0.26, -0.22)
    for k in range(8):
        z = 10.05 + 0.26 * k
        w = 0.65 if z < 11.45 else math.sqrt(max(0.0, 0.65 ** 2 - (z - 11.45) ** 2))
        box("nsd_grata", -w, w, z - 0.016, z + 0.016, -0.26, -0.22)
    box(K, -0.90, 0.90, 9.68, 9.85, -0.3, 0.30)
    box("nsd_dentelli", -0.72, 0.72, 9.22, 9.60, 0.0, 0.14)
    box(K, -0.10, 0.10, 9.16, 9.64, 0.0, 0.20)
    ball("nsd_figure", 0.0, 9.08, 0.12, 0.09, seg=6)
    box(K, -0.92, 0.92, 9.60, 9.68, 0.0, 0.26)
    box(K, -0.90, 0.90, 12.66, 12.84, 0.0, 0.12)
    box(FR, -0.92, 0.92, 12.90, 13.18, 0.0, 0.14)
    box("nsd_dentelli", -0.90, 0.90, 13.18, 13.32, 0.0, 0.22)
    box(CO, -0.86, 0.86, 13.38, 13.60, 0.0, 0.32)
    box("nsd_alto", -0.80, 0.80, 13.00, 13.68, -0.52, 0.0)
    _arco_muro("nsd_alto", 0.0, 15.10, 0.80, -0.80, 0.80, 16.00, -0.52, 0.0, 12)
    scultura.arco(K, 0.0, 15.10, 0.86, 0.86, 0.08, 0.0, 0.05, n=12)
    box(FR, -0.80, 0.80, 13.68, 15.10, -0.52, -0.46)       # fondo a rosette del nicchione e finestrella
    half_disc(FR, 0.0, 15.10, 0.80, -0.52, -0.46, seg=12)
    box(BU, -0.27, 0.27, 13.68, 14.82, -0.46, -0.44)
    half_disc(BU, 0.0, 14.82, 0.27, -0.46, -0.44, seg=8)
    scultura.arco(CH, 0.0, 14.82, 0.42, 0.42, 0.15, -0.46, -0.30, n=8)
    for s in (-1, 1):
        box(CH, *sorted((s * 0.27, s * 0.42)), 13.68, 14.82, -0.46, -0.30)
    box(K, -0.86, 0.86, 16.00, 16.30, -1.05, -0.05)
    box(CO, -0.60, 0.60, 16.30, 16.44, -1.05, 0.10)

    # 10. Fianco sinistro: basamento, campi di calce tra le colonne binate, finestrelle, trabeazione
    LF = 12.3
    kit.frame[:] = [-6.50, YF + LF / 2, 0.0, -1.0, -1.0, 0.0]      # x locale = verso la facciata

    def T(p):
        return LF / 2 - p                                  # p = distanza dalla facciata
    sol(True)
    _nsd_podio(T(LF), T(-0.10), 0.10)
    _nsd_podio(T(1.72), T(-0.42), 0.40)
    box(CA, T(LF), T(0.46), 2.80, 8.0, -0.45, 0.0)
    for c in (5.0, 9.2):
        _nsd_podio(T(c + 0.72), T(c - 0.72), 0.40)
    sol(False)
    for mat, z0, z1, d in (("nsd_membri", 7.95, 8.02, 0.10), ("nsd_dentelli", 8.02, 8.14, 0.16), ("nsd_membri", 8.14, 8.30, 0.28),
                           ("nsd_cornice", 8.30, 8.42, 0.38), ("nsd_cornice", 8.42, 8.57, 0.46)):
        box(mat, T(LF), T(0.4), z0, z1, -0.45, d)
    _nsd_trab(T(1.66), T(-0.44), 0.62, 1, 0)
    for c in (0.72, 1.36, 4.67, 5.33, 8.87, 9.53):
        _nsd_colonna(D, T(c), 0.18)
    for c in (5.0, 9.2):
        _nsd_trab(T(c + 0.66), T(c - 0.66), 0.40)
        _nsd_medaglione(T(c), 1.70, 0.40)
    _nsd_medaglione(T(0.9), 1.70, 0.40)
    for c in (1.95, 4.02, 5.98, 8.22, 10.18):               # finestre strette e strombate sotto il cornicione
        scultura.arco("nsd_calce", T(c), 7.45, 0.27, 0.27, 0.07, 0.0, 0.05, n=10)
        for q in (-1, 1):
            box("nsd_calce", *sorted((T(c) + q * 0.20, T(c) + q * 0.27)), 6.10, 7.45, 0.0, 0.05)
        kit.add("nsd_calce", [kit.P(T(c) - 0.27, 5.85, 0.0), kit.P(T(c) + 0.27, 5.85, 0.0), kit.P(T(c) + 0.27, 6.12, 0.05), kit.P(T(c) - 0.27, 6.12, 0.05)], [[0, 1, 2, 3]])
        box("nsd_fondo", T(c) - 0.20, T(c) + 0.20, 6.10, 7.45, 0.0, 0.01)
        half_disc("nsd_fondo", T(c), 7.45, 0.20, 0.0, 0.01, seg=10)
        box(BU, T(c) - 0.11, T(c) + 0.11, 6.42, 7.42, 0.01, 0.02)
        half_disc(BU, T(c), 7.42, 0.11, 0.01, 0.02, seg=8)
    for c in (3.0, 7.1, 11.0):                             # pezzo di fregio in mezzo alla campata
        box(K, T(c + 0.62), T(c - 0.62), 7.34, 7.50, 0.0, 0.12)
        box(FR, T(c + 0.58), T(c - 0.58), 7.50, 7.95, 0.0, 0.08)
    # fianco destro, contro il convento: solo muro e cornice
    kit.frame[:] = [6.50, YF + LF / 2, 0.0, 1.0, 1.0, 0.0]
    sol(True)
    box(M, -LF / 2 + 0.05, LF / 2, 0.0, 8.0, -0.45, 0.0)
    sol(False)
    box(K, -LF / 2 + 0.4, LF / 2, 8.0, 8.30, -0.45, 0.10)
    box(CO, -LF / 2 + 0.4, LF / 2, 8.30, 8.56, -0.45, 0.25)

    # ======== corpo della chiesa, in metri veri ========
    kit.add = diretto
    davanti()
    ZC = 8.57 * S                                          # filo del cornicione basso
    YB, YT = YF + LF * S, 18.9                             # fine del fianco; muro del transetto
    sol(True)
    slab("nsd_tetto", [(-8.05, 0.2), (8.05, 0.2), (8.05, YT), (-8.05, YT)], ZC - 0.5, ZC - 0.12)     # terrazze delle cappelle
    slab(M, [(-5.55, 0.5), (5.55, 0.5), (5.55, YT + 0.2), (-5.55, YT + 0.2)], ZC - 0.4, 15.2)
    sol(False)

    def tetto(frame, x0, x1, half, zg, zc):
        """tetto a due falde: colmo lungo x locale, d dal colmo."""
        kit.frame[:] = frame
        wedge("nsd_tetto", x0, x1, [(-half, zg), (half, zg), (half, zg + 0.12), (0.0, zc), (-half, zg + 0.12)])

    for s in (-1, 1):                                      # navata alta: finestre a lunetta, mensole, cornice
        kit.frame[:] = [s * 5.55, 9.5, 0.0, float(s), float(s), 0.0]
        for k in range(4):
            c = -6.6 + 4.1 * k
            half_disc(BU, c, 11.25, 0.95, 0.0, 0.03, seg=10)
            scultura.arco(K, c, 11.25, 1.15, 1.15, 0.2, 0.0, 0.12, n=10)
        box(K, -9.0, 9.4, 14.05, 14.2, 0.0, 0.10)
        for k in range(15):
            box(K, -8.7 + 1.25 * k - 0.16, -8.7 + 1.25 * k + 0.16, 14.72, 15.05, 0.0, 0.34)
        box(CO, -9.0, 9.4, 15.05, 15.3, 0.0, 0.45)
    tetto([0.0, 9.6, 0.0, 1.0, 1.0, 0.0], -9.2, 13.6, 5.95, 15.2, 16.6)
    # transetto (testata sinistra dietro la Fontana del Toro, inclinata come nella sagoma OSM)
    TA, TB = (-11.05, YT), (-11.94, 29.9)
    trans = [TA, (11.4, YT), (11.4, 29.9), TB]
    sol(True)
    slab(M, trans, 0.0, 15.2)
    sol(False)
    slab(CO, scultura.allarga([(-10.6, YT), (11.4, YT), (11.4, 29.9), (-11.5, 29.9)], 0.35), 15.05, 15.3)
    tetto([0.0, 24.4, 1.0, 0.0, 0.0, 1.0], -11.2, 11.7, 5.85, 15.2, 16.6)
    L = kit.set_frame(TB, TA)
    sol(True)
    kit.prism(M, [(-L, 14.9), (L, 14.9), (L, 17.2), (3.9, 17.25), (3.55, 18.1), (2.55, 18.35), (1.9, 19.2), (0.95, 19.45), (0.0, 19.85), (-0.95, 19.45),
                  (-1.9, 19.2), (-2.55, 18.35), (-3.55, 18.1), (-3.9, 17.25), (-L, 17.2)], -0.7, 0.0)
    sol(False)
    box(CA, -L, L, 0.0, 9.0, -0.3, 0.03)                   # intonaco bianco attorno alla fontana
    prof = [(L, 17.2), (3.9, 17.25), (3.78, 17.75), (3.55, 18.1), (3.1, 18.2), (2.55, 18.35), (2.3, 18.85), (1.9, 19.2), (0.95, 19.45), (0.0, 19.85)]
    for s in (-1, 1):                                      # bordo mistilineo del fastigio, riccioli, statue
        for (xa, za), (xb, zb) in zip(prof, prof[1:]):
            kit.prism(K, [(s * xa, za - 0.02), (s * xb, zb - 0.02), (s * xb, zb + 0.18), (s * xa, za + 0.18)][::s], -0.8, 0.16)
        for x, z, rr in ((3.84, 17.52, 0.30), (2.5, 18.62, 0.28)):
            disc(K, s * x, z, rr, -0.45, 0.22, seg=16)
            disc(FR, s * x, z, rr * 0.45, 0.22, 0.30, seg=10)
        for x, z, chi in ((L - 0.38, 17.36, "santo"), (2.95, 18.34, "santa")):
            box(K, s * x - 0.24, s * x + 0.24, z, z + 0.32, -0.55, -0.05)
            scultura.posa("nsd_figure", D[chi + "_lontano"], s * x, z + 0.32, -0.30, 0.66, s)
        lathe(K, s * (L - 0.45), 0.0, 16.0, [(0.0, 0.05), (0.35, 0.22), (0.95, 0.34)], seg=10)
        box(K, *sorted((s * (L + 0.02), s * (L - 0.92))), 16.95, 17.2, 0.0, 0.42)
        # cornice orizzontale che si alza ad arco sopra il finestrone
        box(K, *sorted((s * 1.98, s * L)), 15.45, 15.62, 0.0, 0.16)
        box(CO, *sorted((s * 1.98, s * (L + 0.1))), 15.62, 15.78, 0.0, 0.26)
    box(K, -0.26, 0.26, 19.9, 20.25, -0.55, -0.05)
    scultura.posa("nsd_figure", D["santo_lontano"], 0.0, 20.25, -0.30, 0.74)
    for q0, q1, dd, mat in ((2.02, 0.17, 0.16, K), (2.16, 0.14, 0.26, CO)):
        scultura.arco(mat, 0.0, 14.55, q0, q0 * 0.92, q1, 0.0, dd, n=20)
        for s in (-1, 1):
            box(mat, *sorted((s * (q0 - q1), s * q0)), 14.55, 15.7, 0.0, dd)
    # finestrone incassato: strombo profondo finto con l'ombra, mostra larga, grata
    scultura.arco(K, 0.0, 13.35, 1.62, 1.62, 0.30, 0.0, 0.14, n=20)
    scultura.arco("nsd_fondo", 0.0, 13.35, 1.34, 1.34, 0.32, 0.0, 0.03, n=20)
    box("nsd_vetro", -1.02, 1.02, 11.9, 13.35, 0.0, 0.02)
    half_disc("nsd_vetro", 0.0, 13.35, 1.02, 0.0, 0.02, seg=18)
    for s in (-1, 1):
        box(K, *sorted((s * 1.32, s * 1.62)), 11.7, 13.35, 0.0, 0.14)
        box("nsd_fondo", *sorted((s * 1.02, s * 1.34)), 11.7, 13.35, 0.0, 0.03)
    box("nsd_fondo", -1.34, 1.34, 11.6, 11.9, 0.0, 0.10)
    box(K, -1.75, 1.75, 11.38, 11.6, 0.0, 0.26)
    for k in range(7):
        x = -0.75 + 0.25 * k
        box("nsd_grata", x - 0.02, x + 0.02, 11.9, 13.35 + math.sqrt(1.02 ** 2 - x * x), 0.02, 0.05)
    for k in range(8):
        z = 12.15 + 0.29 * k
        w = 1.02 if z <= 13.35 else math.sqrt(1.02 ** 2 - (z - 13.35) ** 2)
        box("nsd_grata", -w, w, z - 0.02, z + 0.02, 0.02, 0.05)
    disc(BU, 0.0, 17.4, 0.44, 0.0, 0.03, seg=18)
    scultura.arco(K, 0.0, 17.4, 0.64, 0.64, 0.20, 0.0, 0.14, n=20, t1=2 * math.pi)
    for ya, yb, x, verso in ((YT, 29.9, 11.4, 1.0),):      # testata destra, sul cortile del convento
        kit.frame[:] = [x, (ya + yb) / 2, 0.0, verso, verso, 0.0]
        wedge(M, -5.5, 5.5, [(-0.4, 15.0), (0.0, 15.0), (0.0, 15.3), (-0.4, 15.3)])
        half_disc(BU, 0.0, 12.4, 1.0, 0.0, 0.03, seg=14)
        scultura.arco(K, 0.0, 12.4, 1.25, 1.25, 0.25, 0.0, 0.12, n=16)
    # cappella d'angolo coi pilastri ionici, tra il fianco e il transetto
    cap = [(-9.75, 14.8), (-6.6, 14.8), (-6.6, 20.4), (-13.3, 20.5), (-13.2, 16.45)]
    sol(True)
    slab("nsd_alto", scultura.allarga(cap, 0.17), 0.0, 1.0 * S)
    slab(ZO, scultura.allarga(cap, 0.12), 1.0 * S, 2.60 * S)
    slab(CA, cap, 2.60 * S, 7.14 * S)
    slab(M, scultura.allarga(cap, -0.1), ZC, 13.0)
    sol(False)
    slab(K, scultura.allarga(cap, 0.22), 2.60 * S, 2.80 * S)
    for z0, z1, r, mat in ((7.14, 7.50, 0.10, K), (7.50, 7.92, 0.08, FR), (7.92, 8.13, 0.22, "nsd_dentelli"), (8.13, 8.34, 0.36, K), (8.34, 8.57, 0.5, CO)):
        slab(mat, scultura.allarga(cap, r), z0 * S, z1 * S)
    slab(CO, scultura.allarga(cap, 0.12), 13.0, 13.25)
    for a, b in ((cap[4], cap[0]), (cap[3], cap[4])):
        h = kit.set_frame(a, b)
        for s in (-1, 1):
            c = s * (h - 0.52)
            box(K, c - 0.45, c + 0.45, 2.80 * S, 7.14 * S, 0.0, 0.14)
            box("nsd_figure", c - 0.52, c + 0.52, 6.72 * S, 7.10 * S, 0.0, 0.24)
        box("nsd_fondo", -0.36, 0.36, 7.3, 8.3, 0.0, 0.02)
        half_disc("nsd_fondo", 0.0, 8.3, 0.36, 0.0, 0.02, seg=8)
        box(BU, -0.24, 0.24, 7.4, 8.3, 0.02, 0.035)
        half_disc(BU, 0.0, 8.3, 0.24, 0.02, 0.035, seg=8)
    # coro
    coro = [(-5.3, 29.8), (4.4, 29.8), (4.4, 38.4), (3.2, 39.7), (-4.1, 39.7), (-5.3, 38.4)]
    sol(True)
    slab(M, coro, 0.0, 13.2)
    sol(False)
    slab(CO, scultura.allarga(coro, 0.3), 13.0, 13.25)
    tetto([-0.45, 34.7, 0.0, 1.0, 1.0, 0.0], -4.9, 5.0, 4.85, 13.2, 14.4)
    # campanile nell'angolo tra coro e transetto: fusto, balaustra, cella campanaria ottagonale
    cx, cy, q = 6.35, 31.75, 1.95
    quad = [(cx - q, cy - q), (cx + q, cy - q), (cx + q, cy + q), (cx - q, cy + q)]
    sol(True)
    slab(M, quad, 0.0, 19.6)
    sol(False)
    slab(K, scultura.allarga(quad, 0.12), 17.0, 17.2)
    slab(K, scultura.allarga(quad, 0.16), 19.2, 19.35)
    slab(K, scultura.allarga(quad, 0.40), 19.75, 19.88)
    slab(CO, scultura.allarga(quad, 0.48), 19.88, 20.02)
    e, g, w = 1.62, 1.12, 0.62                             # mezzo lato, inizio dello smusso, mezza larghezza del campo centrale

    def pianta(o):
        """cella a quattro facce con gli angoli smussati e i pilastri che risaltano (o = sporgenza)."""
        k = [(w + 0.12, -e + 0.12 - o), (w + 0.12, -e - o), (g, -e - o), (e + o, -g), (e + o, -w - 0.12), (e - 0.12 + o, -w - 0.12)]
        giro = []
        for n in range(4):
            giro += [(cx + x * [1, 0, -1, 0][n] - y * [0, 1, 0, -1][n], cy + x * [0, 1, 0, -1][n] + y * [1, 0, -1, 0][n]) for x, y in k]
        return giro
    slab(M, pianta(0.0), 20.0, 26.0)
    slab(K, pianta(0.09), 20.0, 21.35)
    for o, z0, z1, mat in ((0.07, 24.35, 24.47, K), (0.05, 25.45, 25.6, K), (0.14, 25.6, 25.78, K), (0.26, 25.78, 25.92, K), (0.36, 25.92, 26.12, CO)):
        slab(mat, pianta(o), z0, z1)
    kit.set_origin(cx, cy)
    lathe(CO, 0.0, 0.0, 26.1, [(0.0, 1.45), (0.22, 1.30), (0.45, 0.98), (0.62, 0.55), (0.70, 0.22)], seg=20)
    box(K, -0.16, 0.16, 26.7, 27.55, -0.16, 0.16)
    box(CO, -0.20, 0.20, 27.55, 27.65, -0.20, 0.20)
    ff = e - 0.12
    for ux, uy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        kit.frame[:] = [cx, cy, ux, uy, uy, -ux]
        for k in range(8):                                 # mensoline sotto il ballatoio
            box(CH, -1.92 + 0.549 * k - 0.09, -1.92 + 0.549 * k + 0.09, 19.35, 19.75, q, q + 0.34)
        for s in (-1, 1):                                  # ballatoio: pilastrini d'angolo pieni e balaustrini al centro
            box(M, *sorted((s * 1.20, s * 2.28)), 20.02, 20.80, 2.02, 2.28)
        for k in range(7):
            lathe(K, -1.02 + 0.34 * k, 2.15, 20.02, [(0.0, 0.09), (0.08, 0.05), (0.26, 0.11), (0.44, 0.05), (0.62, 0.06), (0.78, 0.10)], seg=8)
        box(K, -2.34, 2.34, 20.80, 20.95, 1.96, 2.34)
        # apertura con la campana, cartiglio, ovale, conchiglia
        box(BU, -0.40, 0.40, 20.2, 22.55, ff, ff + 0.03)
        half_disc(BU, 0.0, 22.55, 0.40, ff, ff + 0.03, seg=12)
        scultura.arco(K, 0.0, 22.55, 0.54, 0.54, 0.14, ff, ff + 0.12)
        for s in (-1, 1):
            box(K, *sorted((s * 0.40, s * 0.54)), 20.2, 22.55, ff, ff + 0.12)
        scultura.posa("nsd_figure", D["stemma"], 0.0, 23.42, ff, 0.92)
        v = [kit.P(0.44 * math.cos(math.pi * k / 10), 24.42 + 0.33 * math.sin(math.pi * k / 10), ff + 0.03) for k in range(20)]
        kit.add(BU, v, [list(range(20))])
        for k in range(20):                                # cornice dell'ovale
            t0, t1 = math.pi * k / 10, math.pi * (k + 1) / 10
            tube(K, (0.52 * math.cos(t0), 24.42 + 0.41 * math.sin(t0), ff + 0.05), (0.52 * math.cos(t1), 24.42 + 0.41 * math.sin(t1), ff + 0.05), 0.085, 0.085, seg=5)
        for k in range(9):
            t = math.pi * (k + 0.5) / 9
            tube(K, (0.0, 25.02, ff + 0.05), (0.42 * math.cos(t), 25.02 + 0.42 * math.sin(t), ff + 0.12), 0.03, 0.08, seg=5)
        for s in (-1, 1):                                  # capitelli a festoni sui pilastri
            for xx in (0.80, 1.02):
                ball("nsd_figure", s * xx, 25.28, e + 0.10, 0.14, seg=8)
                tube("nsd_figure", (s * xx, 25.2, e + 0.08), (s * xx, 24.72, e + 0.05), 0.10, 0.05, seg=6)
        lathe("bronzo", 0.0, ff + 0.05, 21.35, [(0.0, 0.27), (0.05, 0.25), (0.18, 0.19), (0.36, 0.155), (0.46, 0.06)], seg=14)
        tube("nsd_grata", (-0.38, 21.88, ff + 0.05), (0.38, 21.88, ff + 0.05), 0.05, 0.05, seg=6)
        kit.frame[:] = [cx, cy, 0.7071 * (ux - uy), 0.7071 * (uy + ux), 0.7071 * (uy + ux), 0.7071 * (uy - ux)]
        dg = (e + g) * 0.7071
        for xx in (-0.2, 0.0, 0.2):
            ball("nsd_figure", xx, 25.28, dg + 0.08, 0.13, seg=8)
            tube("nsd_figure", (xx, 25.2, dg + 0.06), (xx, 24.70 - 0.12 * (xx == 0), dg + 0.03), 0.10, 0.05, seg=6)

    ob = kit.build("nardo_san_domenico")
    print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    _collisioni_fine("nardo_san_domenico_collisioni")
    spec = {"nsd_muro": ("conci", 256, 11, 5, 0.05, 0.86, 0.06), "nsd_alto": ("conci", 256, 11, 5, 0.05, 0.86, 0.09), "nsd_zoccolo": ("conci", 256, 9, 4, 0.04, 0.90, 0.10),
            "nsd_membri": ("rumore", 128, 0.10, 0.004), "nsd_cornice": ("rumore", 128, 0.22, 0.004), "nsd_chiaro": ("rumore", 128, 0.05, 0.004),
            "nsd_calce": ("rumore", 128, 0.04, 0.004), "nsd_fondo": ("rumore", 128, 0.06, 0.004), "nsd_figure": ("rumore", 128, 0.12, 0.004),
            "nsd_statua": ("rumore", 128, 0.04, 0.0), "nsd_porta": ("rumore", 128, 0.08, 0.01), "nsd_grata": ("rumore", 128, 0.08, 0.0),
            "nsd_gradino": ("rumore", 128, 0.05, 0.004), "nsd_tetto": ("rumore", 128, 0.10, 0.004),
            "nsd_colonna": ("rumore", 128, 0.06, 0.004), "nsd_dentelli": ("rumore", 128, 0.05, 0.004)}
    img = _pietre_texture("nardo_sd_", 1743, spec)
    for nome, righe, buio in (("nsd_colonna", 8, 0.72), ("nsd_dentelli", 8, 0.45)):     # scanalature e dentelli: righe verticali
        scultura.righe(img[nome], righe, buio)
    img["nsd_fregio"] = scultura.girali("nsd_fregio", "nardo_sd_fregio.png")
    for nome, im in img.items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = im
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


WHAT = {
    "nardo_san_domenico": nardo_san_domenico,
    "galatina_torre_orologio": galatina_torre_orologio,
    "torresangiovanni_faro": torresangiovanni_faro,
    "portocesareo_torre": portocesareo_torre,
    "tricase_palazzo_gallone": tricase_palazzo_gallone,
    "lecce_celestini": lecce_celestini,
    "lecce_duomo": lecce_duomo,
    "otranto_cattedrale": otranto_cattedrale,
    "gallipoli_castello": gallipoli_castello,
    "nardo_piazza": nardo_piazza,
    "soleto_guglia": soleto_guglia,
    "galatina_stazione": galatina_stazione,
    "lecce_santa_croce": lecce_santa_croce,
    "corigliano_castello": corigliano_castello,
    "melpignano_convento": melpignano_convento,
    "copertino_castello": copertino_castello,
    "castro_castello": castro_castello,
    "castro_cattedrale": castro_cattedrale,
    "castro_torrione": castro_torrione,
    "castro_porto_vecchio": castro_porto_vecchio,
    "castro_zinzulusa": castro_zinzulusa,
    "gallipoli_fontana_greca": gallipoli_fontana_greca,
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
