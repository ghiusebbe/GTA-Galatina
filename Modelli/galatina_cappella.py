"""
Cappella di San Paolo (la chiesetta delle tarantate), Galatina: una stanza al piano terra di Palazzo Tondi-Vignola, corso Garibaldi 5-9.
Rifatta a dicembre 2026 dalle foto (.claude/skills/salento-modelli-3d/monumenti-da-foto.md): la chiesetta isolata di prima non esiste.

    blender -b Modelli/galatina_cappella.blend --python Modelli/galatina_cappella.py          ("-- bozza" salta la pulizia finale)
    blender -b Modelli/galatina_cappella.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto della facciata incrociate con Tools/fotocamera_foto.py (scarto medio 1-3,5 pixel), scala dalla larghezza sull'ortofoto
(14,8 m). Fonti e parti stimate: Tools/sorgenti/galatina_cappella/LEGGIMI.md. Unità: metri; x dall'asse del portone, z dalla soglia,
d sporgenza dal muro. La cappella è la porta di destra (civico 5): si entra; dall'androne si passa nella corte, col pozzo di San Paolo.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, half_disc, lathe, prism, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, chiocciola, curva, nastro, posa  # noqa: E402

ID = "galatina_cappella"
TERRA = 0.10                                               # la soglia è un gradino sopra la strada
ASSE_X, FILO = -4.42, 1.0                                  # asse del portone e filo del muro nel .blend: il luogo è 1 m davanti alla porta della cappella
CAMP = 4.42                                                # asse delle campate laterali (porta, ovale, finestra)
MEZZA, TESTA = 7.40, 6.32                                  # mezza facciata; da dove cominciano le testate bugnate
FONDO = -22.5                                              # il lotto finisce qui; la corte sta prima
M, ME, CO, OM, FI, RU, ZO = "gsp_muro", "gsp_membri", "gsp_cornice", "gsp_ombra", "gsp_figure", "gsp_ruvido", "gsp_zoccolo"
SC, SO, BU, GI, FE, LE, VE, LU, CA, TE = "gsp_scritte", "gsp_sporco", "gsp_buio", "gsp_giunti", "gsp_ferro", "gsp_legno", "gsp_vetro", "gsp_lume", "gsp_calce", "gsp_tetto"
IN, UM, CT, CH, TU, TO, OR, SP, PZ, CC, FO = ("gsp_intonaco", "gsp_umido", "gsp_cotto", "gsp_chianche", "gsp_turchese", "gsp_tovaglia", "gsp_tenda",
                                              "gsp_tela", "gsp_affresco", "gsp_coccio", "gsp_foglie")
kit.COLORS.update({
    M: (0.88, 0.79, 0.66), ME: (0.85, 0.76, 0.63), SO: (0.63, 0.55, 0.44), SC: (0.22, 0.18, 0.14), CO: (0.56, 0.51, 0.43), OM: (0.40, 0.33, 0.26), FI: (0.82, 0.75, 0.62), RU: (0.78, 0.69, 0.55),
    ZO: (0.73, 0.65, 0.53), BU: (0.07, 0.065, 0.07), GI: (0.38, 0.32, 0.25), FE: (0.10, 0.10, 0.11), LE: (0.34, 0.24, 0.16), VE: (0.17, 0.20, 0.23),
    LU: (0.95, 0.90, 0.74), CA: (0.88, 0.83, 0.73), TE: (0.74, 0.69, 0.60), IN: (0.93, 0.89, 0.80), UM: (0.76, 0.70, 0.60), CT: (0.66, 0.36, 0.24),
    CH: (0.72, 0.68, 0.59), TU: (0.03, 0.52, 0.66), TO: (0.95, 0.95, 0.93), OR: (0.83, 0.65, 0.25), SP: (0.5, 0.3, 0.2), PZ: (0.4, 0.4, 0.6),
    CC: (0.58, 0.36, 0.25), FO: (0.27, 0.42, 0.18),
})
kit.TILE.update({M: 3.4, ME: 2.4, CO: 3.0, SC: 1.0, SO: 2.4, OM: 2.0, FI: 1.5, RU: 1.5, ZO: 2.2, BU: 1.0, GI: 1.0, FE: 1.0, LE: 1.2, VE: 1.0, LU: 1.0, CA: 4.0, TE: 4.0, IN: 4.0, UM: 2.0,
                 CT: 1.6, CH: 2.4, TU: 1.6, TO: 1.0, OR: 0.5, SP: 1.0, PZ: 1.0, CC: 1.0, FO: 0.6})
kit.FLAT_SHEETS += (SC,)                                     # lettere piatte: il verso delle facce non va ricalcolato


def X(s, a, b):
    return (s * a, s * b) if s > 0 else (-b, -a)


# ---- muri con le aperture -----------------------------------------------------------------------------------------------
def muro_ovale(mat, x0, x1, z0, z1, cx, cz, a, b, d0, d1, n=32):
    """pezzo di muro con un foro ovale passante."""
    ang = sorted({round(2 * math.pi * i / n, 6) for i in range(n)} | {round(math.atan2(z - cz, x - cx) % (2 * math.pi), 6) for x in (x0, x1) for z in (z0, z1)})
    v = []
    for t in ang:
        c, s = math.cos(t), math.sin(t)
        k = min(((x1 if c > 0 else x0) - cx) / c if abs(c) > 1e-6 else 1e9, ((z1 if s > 0 else z0) - cz) / s if abs(s) > 1e-6 else 1e9)
        r = 1 / math.hypot(c / a, s / b)                   # stesso raggio per i due bordi: niente facce storte
        v += [kit.P(cx + r * c, cz + r * s, d0), kit.P(cx + r * c, cz + r * s, d1), kit.P(cx + k * c, cz + k * s, d1), kit.P(cx + k * c, cz + k * s, d0)]
    m = len(ang)
    kit.add(mat, v, [[4 * i + k, 4 * ((i + 1) % m) + k, 4 * ((i + 1) % m) + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(m) for k in range(4)])


def ribassato(cx, w, zs, f, n=8):
    """punti di un arco ribassato di mezza luce w, imposta zs e freccia f, da destra a sinistra."""
    r = (w * w + f * f) / (2 * f)
    t = math.asin(w / r)
    return [(cx + r * math.sin(t - 2 * t * i / n), zs + f - r + r * math.cos(t - 2 * t * i / n)) for i in range(n + 1)]


def sopra_arco(mat, punti, zt, d0, d1):
    """muro sopra una linea ad arco, fino a zt."""
    for (xa, za), (xb, zb) in zip(punti, punti[1:]):
        prism(mat, [(xa, za), (xa, zt), (xb, zt), (xb, zb)], d0, d1)


def anello(mat, cx, cz, a, b, largo, d0, d1, n=32):
    nastro(mat, [(cx + a * math.cos(2 * math.pi * i / n), cz + b * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], largo, d0, d1)


def bugne(x0, x1, z0, z1, d, passo=0.236, alterne=True, fondo=0.045, lato=0.0):
    """bugnato a fasce: corsi interi alternati a corsi divisi in due, coi solchi scuri."""
    box(GI, x0 + 0.02, x1 - 0.02, z0, z1, -0.05, d - fondo)
    n = max(1, round((z1 - z0) / passo))
    h = (z1 - z0) / n
    for i in range(n):
        a, b = z0 + i * h + 0.02, z0 + (i + 1) * h - 0.02
        m = (x0 + x1) / 2
        for p, q in (((x0, m - 0.016), (m + 0.016, x1)) if alterne and i % 2 else ((x0, x1),)):
            box(ME if z0 + i * h > 1.6 else RU, p, q, a, b, -0.05, d)


def modanatura(x0, x1, strati, giro=1.0, dietro=0.3, d=0.0):
    """cornice a gradini: strati = [(materiale, z0, z1, sporto)]; gira sui due fianchi."""
    for mat, z0, z1, s in strati:
        box(mat, x0 - s * giro, x1 + s * giro, z0, z1, d - dietro, d + s)


# ---- facciata: piano terra ------------------------------------------------------------------------------------------------
LUCE, IMP, FRE = 0.68, 2.62, 0.23                          # porta laterale: mezza luce, imposta, freccia
OA, OB, OZ = 0.65, 0.55, 4.43                              # ovale: semiassi e centro
RP, ZP = 1.31, 3.37                                        # portone: raggio e imposta


def piano_terra(D, S, sol):
    sol(True)
    for s in (-1, 1):
        a, b = X(s, 2.60, TESTA)
        c = s * CAMP
        for q0, q1 in ((a, c - LUCE), (c + LUCE, b)):
            box(M, q0, q1, 0.0, 3.45, -0.9, 0.0)
        box(M, *X(s, TESTA, MEZZA), 0.0, 6.0, -0.9, 0.05)
        box(M, *X(s, RP, 2.60), 0.0, ZP, -0.9, 0.0)
    sol(False)
    arco_muro(M, 0.0, ZP, RP, -2.60, 2.60, 6.0, -0.9, 0.0, 14)
    for s in (-1, 1):
        a, b = X(s, 2.60, TESTA)
        c = s * CAMP
        sopra_arco(M, ribassato(c, LUCE, IMP, FRE), 3.45, -0.9, 0.0)
        muro_ovale(M, a, b, 3.45, 6.0, c, OZ, OA, OB, -0.9, 0.0)
        campata(D, S, s, c)
        testata(s)
    portale(D, S, sol)


def campata(D, S, s, c):
    """porta ad arco ribassato, ovale con la cartella, riquadro del muro, peducci del balcone."""
    # riquadro: il campo di muro è un filo più basso della cornice che gli gira attorno
    a, b = X(s, 2.72, 6.20)
    for q0, q1, z0, z1 in ((a, a + 0.10, 1.02, 5.62), (b - 0.10, b, 1.02, 5.62), (a, b, 5.52, 5.62)):
        box(ME, q0, q1, z0, z1, 0.0, 0.03)
    box(SO, *X(s, 2.72, 6.20), 5.62, 5.96, 0.0, 0.012)                                 # muro annerito sotto il balcone
    box(ZO, *X(s, 2.62, 3.44), 0.0, 1.0, 0.0, 0.035)
    box(ZO, *X(s, 5.40, TESTA), 0.0, 1.0, 0.0, 0.035)
    rng = np.random.default_rng(40 + s)                    # la fascia corrosa dal salnitro: conci sfrangiati, accanto al portone e in basso
    for i in range(10):
        z0 = 1.02 + 0.262 * i
        fine = min(3.44, 2.95 + 0.5 * rng.random()) if z0 < 3.1 else 2.95 + 1.3 * rng.random()
        x = 2.72
        while x < fine:
            y = min(fine, x + rng.uniform(0.28, 0.55))
            box(RU, *X(s, x, y - 0.006), z0, z0 + 0.256, 0.0, rng.uniform(0.006, 0.016))
            x = y
        if i < 3:
            box(RU, *X(s, 5.45, 5.60 + 0.5 * rng.random()), z0, z0 + 0.256, 0.0, 0.011)
    # cornice della porta, con gli orecchi
    w = LUCE
    arc = ribassato(c, w, IMP, FRE, 12)
    for q in (-1, 1):
        box(ME, *sorted((c + q * (w - 0.012), c + q * (w + 0.20))), 0.0, IMP, -0.12, 0.06)
    nastro(ME, [(x + (x - c) / w * 0.10, z + 0.085) for x, z in arc], 0.215, -0.12, 0.06)
    for q in (-1, 1):
        giro = [(c + q * (w + 0.22), 1.02), (c + q * (w + 0.22), 2.12), (c + q * (w + 0.29), 2.20), (c + q * (w + 0.29), 2.73)]
        giro += [(c + q * (w + 0.29) * (1 - t) + q * 0.36 * t, 2.73 + 0.27 * math.sin(t * math.pi / 2)) for t in (0.33, 0.66, 1.0)] + [(c + q * 0.30, 3.06), (c, 3.09)]
        nastro(ME, giro, 0.05, 0.0, 0.10)
        box(M, *sorted((c + q * (w + 0.18), c + q * (w + 0.27))), 2.15, 2.72, 0.0, 0.055)
    box(ZO, c - w - 0.05, c + w + 0.05, -TERRA, 0.015, -0.9, 0.06)                     # soglia consumata
    # ovale: svaso, cornice liscia bordata, cartella in cima
    anello(ME, c, OZ, OA + 0.085, OB + 0.085, 0.17, -0.05, 0.07)
    anello(ME, c, OZ, OA + 0.175, OB + 0.175, 0.035, -0.05, 0.10)
    posa(FI, D["stemma"], c, OZ + OB + 0.20, 0.06, 0.40)
    # peducci sotto il balcone
    for x in (3.58, 5.08):
        x *= s
        wedge(FI, x - 0.09, x + 0.09, [(0.0, 5.50), (0.07, 5.52), (0.12, 5.62), (0.10, 5.74), (0.22, 5.84), (0.34, 5.96), (0.0, 5.96)])
        tube(FI, (x - 0.10, 5.60, 0.08), (x + 0.10, 5.60, 0.08), 0.065, seg=8)
        box(ME, x - 0.12, x + 0.12, 5.90, 5.97, 0.0, 0.38)
    if s > 0:
        # la cappella: ante turchesi aperte verso l'interno, scuri dell'ovale, cartello della chiesa
        for q in (-1, 1):
            xa = c + q * (w - 0.03)
            box(TU, *sorted((xa, xa + q * 0.05)), 0.02, IMP + 0.03, -1.52, -0.86)
            for z0, z1 in ((0.15, 0.80), (0.95, 1.55), (1.70, 2.50)):
                box(TU, *sorted((xa, xa - q * 0.025)), z0, z1, -1.44, -0.94)
        for q in (-1, 1):
            box(LE, *sorted((c + q * 0.015, c + q * OA)), OZ - OB, OZ + OB, -0.32, -0.28)
        box(BU, c - 0.015, c + 0.015, OZ - OB, OZ + OB, -0.32, -0.275)
    else:
        # l'altra porta: vetrata con la griglia a rombi; ovale con la rete
        cancello(c, w)
        disc_ovale(BU, c, OZ, OA + 0.02, OB + 0.02, -0.34, -0.30)
        for k in range(-3, 4):
            for v in (-1, 1):
                p, q0 = taglio_ovale(c + 0.22 * k, OZ, v, c, OZ, OA, OB)
                if p:
                    tube(FE, (*p, -0.27), (*q0, -0.27), 0.008, seg=4)


def disc_ovale(mat, cx, cz, a, b, d0, d1, n=28):
    prism(mat, kit.arc_pts(cx, cz, a, b, 0, 2 * math.pi, n)[:-1], d0, d1)


def taglio_ovale(x, z, v, cx, cz, a, b):
    """estremi della diagonale (inclinata di 45°, verso v) che passa per (x, z) dentro l'ovale."""
    A, B, C = 1 / a ** 2 + 1 / b ** 2, 2 * ((x - cx) / a ** 2 + v * (z - cz) / b ** 2), ((x - cx) / a) ** 2 + ((z - cz) / b) ** 2 - 1
    q = B * B - 4 * A * C
    if q <= 0.05:
        return None, None
    t0, t1 = (-B - math.sqrt(q)) / (2 * A), (-B + math.sqrt(q)) / (2 * A)
    return (x + t0, z + v * t0), (x + t1, z + v * t1)


def cancello(c, w):
    box(BU, c - w, c + w, 0.0, IMP + FRE, -0.40, -0.36)
    for q in (-1, 1):
        box(VE, *sorted((c + q * 0.36, c + q * (w - 0.05))), 0.10, 2.20, -0.35, -0.33)
        for x in (0.33, w - 0.03):
            box(FE, *sorted((c + q * (x - 0.025), c + q * (x + 0.025))), 0.0, 2.24, -0.33, -0.28)
        for z in (0.45, 0.90, 1.35, 1.80):
            box(FE, *sorted((c + q * 0.33, c + q * (w - 0.02))), z - 0.015, z + 0.015, -0.33, -0.29)
    box(FE, c - w, c + w, 2.20, 2.27, -0.34, -0.27)
    for x in (-0.33, 0.0, 0.33):
        box(FE, c + x - 0.012, c + x + 0.012, 2.27, IMP + FRE * (1 - (x / w) ** 2), -0.32, -0.29)
    box(FE, c - w, c + w, 2.50, 2.53, -0.32, -0.29)
    for z in np.arange(-0.6, 2.2, 0.22):                   # rombi
        for v in (-1, 1):
            z0, z1 = z, z + 0.60 * 1.45
            a, b = max(0.04, z0), min(2.20, z1)
            if b > a:
                f = lambda zz: c + v * (-0.30 + 0.60 * (zz - z0) / (z1 - z0))
                tube(FE, (f(a), a, -0.30), (f(b), b, -0.30), 0.010, seg=4)
    box(ME, c - 0.36, c + 0.36, 2.86, 3.045, -0.05, 0.075)
    kit.inscription("A.D. MDCCXCV", c - 0.31, c + 0.31, 2.955, 0.10, 0.077, SC, res=2)


def testata(s):
    """testata bugnata, più in fuori del muro: zoccolo, corsi, cornice alla quota del balcone, finestrella, cantonale."""
    a, b = X(s, TESTA, MEZZA)
    d = 0.17
    box(ZO, a - 0.03, b + 0.03, -TERRA, 0.78, -0.3, d + 0.03)
    box(ME, a - 0.05, b + 0.05, 0.78, 0.86, -0.3, d + 0.06)
    box(ME, a - 0.02, b + 0.02, 0.86, 1.00, -0.3, d + 0.03)
    bugne(a, b, 1.00, 5.72, d)
    modanatura(a, b, [(ME, 5.72, 5.84, 0.05), (ME, 5.84, 5.95, 0.14), (OM, 5.95, 5.99, 0.17), (CO, 5.99, 6.12, 0.24), (CO, 6.12, 6.28, 0.32)], d=d)
    bugne(a + 0.03, b - 0.03, 6.28, 6.98, d - 0.02, 0.233)
    modanatura(a, b, [(ME, 6.98, 7.06, 0.03), (CO, 7.06, 7.16, 0.10)], d=d)
    # finestrella col suo timpano curvo
    c, w = (a + b) / 2, 0.36
    box(M, a + 0.03, c - w, 7.16, 8.62, -0.5, d - 0.03)
    box(M, c + w, b - 0.03, 7.16, 8.62, -0.5, d - 0.03)
    box(M, a + 0.03, b - 0.03, 8.62, 9.02, -0.5, d - 0.03)
    infisso(c, w, 7.16, 8.62, -0.10, 2)
    for q in (-1, 1):
        box(ME, *sorted((c + q * w, c + q * (w + 0.10))), 7.16, 8.72, -0.05, d + 0.03)
        wedge(FI, *sorted((c + q * 0.36, c + q * 0.53)), [(0.05, 8.72), (d + 0.05, 8.72), (d + 0.12, 8.88), (d + 0.12, 9.02), (0.05, 9.02)])
    box(ME, c - w - 0.10, c + w + 0.10, 8.62, 8.72, -0.05, d + 0.03)
    timpano(c, 0.80, 9.02, 0.46, d - 0.05, 0.75, 0)
    # cantonale: corsi alternati fino al cornicione
    box(M, a, b, 9.02, 13.3, -0.9, 0.05)
    bugne(a + 0.16, b - 0.04, 9.30, 13.10, d - 0.03, 0.27)
    box(ME, a + 0.10, b, 13.10, 13.20, -0.3, d + 0.02)
    box(ME, a + 0.06, b + 0.02, 13.20, 13.32, -0.3, d + 0.07)


def foglie_anello():
    """fascia di foglie d'acqua che cinge la colonna (alta 0,36, per un fusto di raggio 0,235)."""
    q = [("t", (0, 0.0, 0), (0, 0.33, 0), 0.245, 0.27), ("t", (0, 0.32, 0), (0, 0.38, 0), 0.30, 0.30)]
    for e in range(12):
        t = 2 * math.pi * e / 12
        x, y = math.cos(t), math.sin(t)
        q += [("c", (x * 0.255, 0.03, y * 0.255), (x * 0.285, 0.24, y * 0.285), 0.034, 0.050), ("u", (x * 0.315, 0.28, y * 0.315), (0.045, 0.035, 0.045))]
    return scultura.scolpisci("foglie_anello", q, 0.014, 1500, 1)


def portale(D, S, sol):
    """portone ad arco fra due colonne su alti piedistalli, bugnato, stemma coronato in chiave."""
    fascia = foglie_anello()
    ra, xb = RP + 0.24, 2.62
    for s in (-1, 1):
        # spalla del portone con la sua imposta
        box(ME, *X(s, RP - 0.012, RP + 0.24), 0.0, ZP - 0.22, -0.36, 0.17)
        for z0, z1, e in ((ZP - 0.22, ZP - 0.15, 0.02), (ZP - 0.15, ZP - 0.04, 0.05), (ZP - 0.04, ZP, 0.09)):
            box(ME, *X(s, RP - e, RP + 0.30 + e), z0, z1, -0.36, 0.17 + e)
            box(ME, *X(s, 2.30, xb + e), z0, z1, -0.05, 0.13 + e)
        # bugnato dietro la colonna: corsi piani sotto l'imposta, tagliati a cerchio sopra
        bugne(*X(s, RP + 0.24, xb), 1.02, ZP - 0.22, 0.13, 0.236, False)
        h = 0.236
        box(GI, *X(s, ra + 0.35, xb - 0.02), ZP, 5.0, -0.05, 0.09)
        for i in range(4):
            z0, z1 = ZP + i * h + 0.02, ZP + (i + 1) * h - 0.02
            f = lambda z: math.sqrt(ra ** 2 - (z - ZP) ** 2)
            pt = [(f(z0), z0), (xb, z0), (xb, z1), (f(z1), z1), (f((z0 + z1) / 2), (z0 + z1) / 2)]
            prism(ME, [(s * x, z) for x, z in pt], -0.05, 0.13)
        t0 = math.asin(4 * h / ra)
        for i in range(4, 7):
            z0, z1 = ZP + i * h + 0.02, min(5.0, ZP + (i + 1) * h - 0.02)
            prism(ME, [(s * x, z) for x, z in ((0.04 + (z0 - ZP) / math.tan(t0), z0), (xb, z0), (xb, z1), (0.04 + (z1 - ZP) / math.tan(t0), z1))], -0.05, 0.13)
        n = 4
        for i in range(n):                                 # conci a raggiera fino allo stemma
            a, b = t0 + (1.42 - t0) * i / n + 0.012, t0 + (1.42 - t0) * (i + 1) / n - 0.012
            alto = 5.0
            r = lambda t: (alto - ZP) / math.sin(t)
            pt = [(ra * math.cos(a), ZP + ra * math.sin(a)), (r(a) * math.cos(a), ZP + r(a) * math.sin(a))]
            pt += [(r(b) * math.cos(b), ZP + r(b) * math.sin(b)), (ra * math.cos(b), ZP + ra * math.sin(b)), (ra * math.cos((a + b) / 2), ZP + ra * math.sin((a + b) / 2))]
            prism(ME, [(s * x, z) for x, z in pt], -0.05, 0.13)
        box(GI, *X(s, 0.0, 1.70), ZP + ra - 0.02, 5.0, -0.05, 0.08)
        # piedistallo panciuto e colonna
        c, d = s * 2.05, 0.38
        sol(True)
        box(ZO, *X(s, 1.62, 2.50), -TERRA, 0.86, -0.1, 0.80)
        sol(False)
        box(ZO, *X(s, 1.42, 2.74), -TERRA, 0.84, -0.1, 0.26)
        prism(ZO, [(c - 0.48, -TERRA), (c + 0.48, -TERRA), (c + 0.47, 0.45), (c + 0.42, 0.84), (c - 0.42, 0.84), (c - 0.47, 0.45)], 0.0, 0.84)
        box(ME, c - 0.47, c + 0.47, 0.86, 0.93, 0.0, 0.86)
        box(ME, *X(s, 1.40, 2.76), 0.84, 1.02, -0.05, 0.30)
        box(ME, c - 0.40, c + 0.40, 0.93, 1.02, 0.0, 0.78)
        lathe(ME, c, d, 1.02, [(0.0, 0.31), (0.05, 0.325), (0.10, 0.27)], seg=20)
        lathe(RU, c, d, 1.12, [(0.0, 0.262), (0.70, 0.25)], seg=20)
        lathe(ME, c, d, 1.82, [(0.0, 0.252), (0.13, 0.248)], seg=20)
        posa(FI, fascia, c, 1.95, d, 1.0)
        lathe(RU, c, d, 2.33, [(0.0, 0.246), (1.30, 0.238)], seg=20)
        lathe(ME, c, d, 3.63, [(0.0, 0.238), (0.70, 0.228), (1.34, 0.212)], seg=20)
        lathe(ME, c, d, 4.97, [(0.0, 0.212), (0.03, 0.245), (0.06, 0.212), (0.22, 0.216), (0.25, 0.25), (0.32, 0.30)], seg=20)
        for t in range(8):                                 # rosette sul collarino
            q = 2 * math.pi * (t + 0.5) / 8
            ball(FI, c + 0.222 * math.cos(q), 5.11, d + 0.222 * math.sin(q), 0.036, seg=6)
        box(ME, c - 0.32, c + 0.32, 5.29, 5.36, 0.0, d + 0.32)
        # dado con le gocce e i triglifi, fino alla lastra del balcone
        box(ME, c - 0.36, c + 0.36, 5.36, 5.42, 0.0, d + 0.36)
        box(ME, c - 0.26, c + 0.26, 5.42, 5.96, 0.0, d + 0.24)
        triglifo(c, 0.23, 5.55, 5.94, d + 0.24)
        # capitello del bugnato, dietro
        box(ME, *X(s, 1.50, xb + 0.06), 5.00, 5.10, -0.05, 0.20)
        box(ME, *X(s, 1.50, xb + 0.12), 5.10, 5.28, -0.05, 0.27)
        box(ME, *X(s, 1.50, xb + 0.02), 5.28, 5.96, -0.05, 0.16)
        triglifo(s * 2.50, 0.10, 5.55, 5.94, 0.16)
        triglifo(s * 1.12, 0.24, 5.50, 5.88, 0.10)
    box(SO, -1.6, 1.6, 5.0, 5.96, -0.05, 0.10)
    # ghiera, ghirlanda, stemma
    arco(ME, 0.0, ZP, RP + 0.24, RP + 0.24, 0.255, -0.36, 0.17, n=28)
    arco(ME, 0.0, ZP, RP + 0.28, RP + 0.28, 0.06, 0.0, 0.21, n=28)
    for s in (-1, 1):
        posa(FI, ramo(), 0.0, ZP + RP + 0.29, 0.17, 1.0, s)
    posa(FI, stemma_palazzo(), 0.0, 5.28, 0.13, 1.0)
    # portone: lunetta fissa col traverso e il fregio di legno, battenti aperti verso l'androne
    half_disc(LE, 0.0, ZP, RP, -0.46, -0.38, seg=20)
    box(LE, -RP, RP, ZP - 0.12, ZP + 0.02, -0.50, -0.30)
    box(LE, -RP, RP, ZP + 0.02, ZP + 0.07, -0.50, -0.34)
    posa(LE, D["stemma"], 0.0, ZP + 0.28, -0.38, 0.50)
    for s in (-1, 1):
        chiocciola(LE, s * 0.32, ZP + 0.18, 0.13, -0.39, -0.33, s=s, giri=1.4, spesso=0.4)
        a = s * (RP - 0.02)
        box(LE, *sorted((a, a + s * 0.07)), 0.03, ZP - 0.12, -2.16, -0.88)
        for z0, z1 in ((0.15, 0.95), (1.10, 2.05), (2.20, 3.10)):
            for d0 in (-2.06, -1.48):
                box(LE, *sorted((a, a - s * 0.03)), z0, z1, d0, d0 + 0.50)


def filo(punti, r0, r1, d=0.05, n=4):
    """cordone morbido lungo una curva (x, z), da r0 a r1: pezzi per scolpisci()."""
    c = curva(punti, n)
    m = len(c) - 1
    return [("c", (*c[i], d), (*c[i + 1], d), r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * (i + 1) / m) for i in range(m)]


def stemma_palazzo():
    """stemma in chiave del portone: scudo ovale fra cartocci a C, corona alta coi fioroni, mascherone di volute sotto; alto 1,34, origine al centro."""
    q = [("u", (0, -0.06, 0.02), (0.23, 0.30, 0.11))]
    q += filo([(0.245 * math.cos(t), -0.06 + 0.32 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)], 0.026, 0.026, 0.07, 2)
    q += [("u", (x, z, 0.12), (rx, rz, 0.03), i) for x, z, rx, rz, i in ((-0.08, 0.02, 0.035, 0.13, 0.2), (0.08, 0.02, 0.035, 0.13, -0.2), (0, -0.20, 0.08, 0.05, 0))]
    for s in (-1, 1):
        q += filo([(s * 0.20, -0.40), (s * 0.36, -0.30), (s * 0.33, -0.12), (s * 0.29, 0.02), (s * 0.38, 0.16), (s * 0.50, 0.12), (s * 0.47, 0.03), (s * 0.41, 0.07)], 0.055, 0.030, 0.05)
        q += filo([(s * 0.28, 0.20), (s * 0.40, 0.30), (s * 0.47, 0.42), (s * 0.40, 0.46)], 0.050, 0.024, 0.04)
        q += filo([(s * 0.30, -0.18), (s * 0.44, -0.14), (s * 0.47, -0.05)], 0.036, 0.016, 0.03)
        q += filo([(s * 0.40, -0.32), (s * 0.31, -0.46), (s * 0.16, -0.50), (s * 0.13, -0.42)], 0.045, 0.028, 0.05)
        q += filo([(s * 0.04, -0.62), (s * 0.15, -0.64), (s * 0.20, -0.56), (s * 0.12, -0.54)], 0.040, 0.026, 0.07)
    q += [("u", (0, -0.52, 0.06), (0.10, 0.10, 0.07)), ("u", (0, 0.31, 0.03), (0.20, 0.10, 0.08))]
    q += [("t", (0, 0.38, 0.02), (0, 0.43, 0.02), 0.24, 0.25), ("t", (0, 0.43, 0.02), (0, 0.54, 0.02), 0.22, 0.27)]
    for k in range(9):                                     # fioroni sul giro della corona
        a = math.pi * (k + 0.5) / 9
        x, d = 0.28 * math.cos(a), 0.02 + 0.28 * math.sin(a)
        q += [("c", (x, 0.52, d), (x * 1.07, 0.63, d * 1.05), 0.024, 0.020), ("u", (x * 1.07, 0.65, d * 1.05), (0.040, 0.026, 0.030))]
    return scultura.scolpisci("stemma_palazzo", q, 0.0125, 5200, 1)


def ramo():
    """tralcio di foglie e bacche che scende lungo la ghiera, dal mezzo verso destra (origine all'attacco, lungo 0,95)."""
    q, R = [], RP + 0.29
    for i in range(10):
        a = 0.16 + 0.056 * i
        x, z = R * math.sin(a), R * (math.cos(a) - 1)
        k = 1 - 0.05 * i
        q.append(("c", (x - 0.05, z, 0.03), (x + 0.05, z - 0.02, 0.03), 0.028 * k, 0.024 * k))
        q.append(("u", (x + 0.02, z + 0.075 * k, 0.045), (0.036 * k, 0.085 * k, 0.03), 0.7 + a if i % 2 else a - 0.2))
        q.append(("u", (x + 0.03, z - 0.05 * k, 0.055), (0.032 * k, 0.062 * k, 0.03), 2.2 + a))
        if i % 3 == 1:
            q.append(("u", (x, z + 0.02, 0.09), (0.036, 0.036, 0.036)))
    return scultura.scolpisci("ramo_ghiera", q, 0.012, 1500, 1)


def triglifo(c, w, z0, z1, d):
    """tre barrette con le gocce sotto."""
    for k in (-1, 0, 1):
        box(ME, c + k * w * 0.68 - w * 0.24, c + k * w * 0.68 + w * 0.24, z0, z1, d - 0.02, d + 0.035)
    box(ME, c - w, c + w, z0 - 0.05, z0 - 0.02, d - 0.02, d + 0.045)
    for k in range(5):
        x = c + (k - 2) * w * 0.42
        box(ME, x - w * 0.12, x + w * 0.12, z0 - 0.09, z0 - 0.05, d - 0.02, d + 0.035)


# ---- balcone -------------------------------------------------------------------------------------------------------------
def ringhiera(p, q, z, alto):
    """tratto di ringhiera di ghisa da p a q (x, d): asole verticali con i riccioli, come nella foto da vicino."""
    ln = math.dist(p, q)
    n = max(1, round(ln / 0.37))
    vecchio = kit.frame[:]
    a, b = kit.P(p[0], 0, p[1]), kit.P(q[0], 0, q[1])
    kit.set_frame(a[:2], b[:2])
    h, m = ln / 2, ln / n
    box(FE, -h, h, z + alto - 0.045, z + alto, -0.028, 0.028)
    box(FE, -h, h, z + 0.05, z + 0.08, -0.018, 0.018)
    for x in (-h, h):
        box(FE, x - 0.030, x + 0.030, z, z + alto, -0.030, 0.030)
    z0, z1 = z + 0.08, z + alto - 0.045
    for i in range(n):
        c = -h + (i + 0.5) * m
        for s in (-1, 1):
            box(FE, c + s * 0.062 - 0.012, c + s * 0.062 + 0.012, z0 + 0.20, z1 - 0.18, -0.009, 0.009)
            for zc, v in ((z0 + 0.10, 1), (z1 - 0.09, -1)):
                nastro(FE, curva([(c + s * 0.062, zc + v * 0.10), (c + s * 0.075, zc + v * 0.02), (c + s * 0.12, zc - v * 0.05), (c + s * 0.165, zc - v * 0.01),
                                  (c + s * 0.15, zc + v * 0.05), (c + s * 0.115, zc + v * 0.025)], 2), 0.027, -0.007, 0.007)
            nastro(FE, [(c + s * 0.062, z0 + 0.30), (c + s * 0.12, z0 + 0.27), (c + s * 0.17, z0 + 0.33), (c + s * m / 2, (z0 + z1) / 2 - 0.05)], 0.026, -0.007, 0.007)
            nastro(FE, [(c + s * 0.062, z1 - 0.28), (c + s * 0.12, z1 - 0.25), (c + s * 0.17, z1 - 0.31), (c + s * m / 2, (z0 + z1) / 2 + 0.05)], 0.026, -0.007, 0.007)
        nastro(FE, [(c - 0.062, z1 - 0.18), (c, z1 - 0.125), (c + 0.062, z1 - 0.18)], 0.018, -0.009, 0.009)
        nastro(FE, [(c - 0.062, z0 + 0.20), (c, z0 + 0.145), (c + 0.062, z0 + 0.20)], 0.018, -0.009, 0.009)
        if i:
            anello(FE, c - m / 2, (z0 + z1) / 2, 0.050, 0.060, 0.022, -0.009, 0.009, n=8)
    kit.frame[:] = vecchio


def balcone():
    zb, fuori, centro, xc, xl = 6.28, 0.82, 1.08, 2.74, 6.00
    for mat, z0, z1, e in ((SO, 5.94, 6.02, 0.46), (OM, 6.02, 6.05, 0.24), (SO, 6.05, 6.13, 0.16), (CO, 6.13, zb, 0.0)):
        box(mat, -xl + e, xl - e, z0, z1, -0.1, fuori - e)
        box(mat, -xc + e * 0.6, xc - e * 0.6, z0, z1, -0.1, centro - e)
    r, rc = fuori - 0.09, centro - 0.09
    alto = 1.02
    for s in (-1, 1):
        lati = [((s * (xl - 0.09), 0.0), (s * (xl - 0.09), r)), ((s * (xl - 0.09), r), (s * (xc - 0.09), r)), ((s * (xc - 0.09), r), (s * (xc - 0.09), rc))]
        for p, q in lati:
            ringhiera(*((p, q) if s < 0 else (q, p)), zb, alto)
    ringhiera((-xc + 0.09, rc), (xc - 0.09, rc), zb, alto + 0.05)
    for x, d, v in ((-5.3, r, 1), (-4.1, r, 0), (-3.2, r, 1), (-1.9, rc, 0), (0.35, rc, 1), (1.8, rc, 1), (3.6, r, 0), (5.0, r, 1)):
        box(CC, x - 0.24, x + 0.24, zb + 0.84, zb + 1.03, d + 0.03, d + 0.21)
        pianta(x, zb + 1.02, d + 0.12, 0.30 if v else 0.18, 14 if v else 8, seme=int(x * 10) + 90)


def pianta(x, z, d, r, n, seme=1):
    """ciuffo di foglie arcuate."""
    rng = np.random.default_rng(seme)
    for i in range(n):
        t, k = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3), rng.uniform(0.7, 1.15)
        c, s = math.cos(t), math.sin(t)
        w = 0.10 * r * k + 0.012
        pts = [(0.0, 0.0, 0.4), (0.45, 0.45, 1.0), (0.85, 0.42, 0.9), (1.05, 0.05, 0.1)]
        v = []
        for a, b, m in pts:
            for q in (-1, 1):
                v.append(kit.P(x + r * k * a * c - q * w * m * s, z + r * k * b, d + r * k * a * s + q * w * m * c))
        o = len(v)
        v += [(a, b, c2 - 0.012) for a, b, c2 in v]
        f = [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(3)]
        kit.add(FO, v, f + [[o + q for q in g[::-1]] for g in f] + [[0, o, o + 1, 1], [6, 7, o + 7, o + 6]]
                + [[2 * j, 2 * j + 2, o + 2 * j + 2, o + 2 * j] for j in range(3)] + [[2 * j + 1, o + 2 * j + 1, o + 2 * j + 3, 2 * j + 3] for j in range(3)])


# ---- piano nobile --------------------------------------------------------------------------------------------------------
def infisso(c, w, z0, z1, d, righe):
    """finestra a due ante coi vetri scuri."""
    box(VE, c - w, c + w, z0, z1, d - 0.06, d - 0.02)
    m = (c - w, c - w + 0.075, c - 0.05, c + 0.05, c + w - 0.075, c + w)
    for a, b in zip(m[::2], m[1::2]):
        box(LE, a, b, z0, z1, d - 0.02, d + 0.03)
    for i in range(righe + 1):
        z = z0 + (z1 - z0) * i / righe
        h = 0.05 if i in (0, righe) else 0.018
        box(LE, c - w, c + w, max(z0, z - h), min(z1, z + h), d - 0.02, d + (0.03 if h > 0.03 else 0.01))


def timpano(c, w, z, alto, d, k=1.0, dent=11):
    """timpano curvo: lastra, dentelli, arco a tre modanature; w = mezza larghezza della lastra, z = sua base."""
    s = 0.31 * k
    box(ME, c - w + 0.16 * k, c + w - 0.16 * k, z, z + 0.05 * k, d - 0.2, d + s - 0.10 * k)
    box(ME, c - w + 0.05 * k, c + w - 0.05 * k, z + 0.05 * k, z + 0.10 * k, d - 0.2, d + s - 0.05 * k)
    box(CO, c - w, c + w, z + 0.10 * k, z + 0.16 * k, d - 0.2, d + s)
    zb = z + 0.16 * k
    arc = ribassato(c, w - 0.03, zb, alto - 0.16 * k - 0.05 * k, 18)
    giu = lambda q: [(c + (x - c) * (1 - q * 0.55), zz - q * (alto * 0.62) * (0.35 + 0.65 * (1 - ((x - c) / w) ** 2))) for x, zz in arc]
    nastro(CO, arc, 0.10 * k, d - 0.2, d + s)
    nastro(ME, giu(0.17), 0.09 * k, d - 0.2, d + s - 0.05 * k)
    nastro(OM, giu(0.30), 0.08 * k, d - 0.2, d + s - 0.15 * k)
    nastro(ME, giu(0.44), 0.07 * k, d - 0.2, d + s - 0.18 * k)
    pt = ribassato(c, w - 0.05, zb - 0.02, alto - 0.2 * k, 12)
    prism(ME, pt + [(c - w + 0.05, zb - 0.03), (c + w - 0.05, zb - 0.03)], d - 0.2, d + 0.05 * k)
    if dent:
        for i in range(2 * dent):                          # dentelli che seguono l'arco
            t = (i + 0.5) / (2 * dent)
            q = giu(0.30)
            f = t * (len(q) - 1)
            j = int(f)
            x, zz = (q[j][m] + (q[j + 1][m] - q[j][m]) * (f - j) for m in (0, 1))
            box(ME, x - 0.022, x + 0.022, zz - 0.035, zz + 0.03, d, d + s - 0.10 * k)


def finestrone(c, w, wt):
    """porta-finestra del balcone: infisso, piedritti con la mensola scanalata, fregio a specchi, dentelli, timpano curvo."""
    z0, z1 = 6.28, 9.70
    infisso(c, w, z0, z1, -0.26, 4)
    box(ME, c - w - 0.10, c + w + 0.10, z1, z1 + 0.12, -0.26, 0.05)
    box(ME, c - w - 0.12, c + w + 0.12, 9.86, 9.93, -0.05, 0.09)
    box(ME, c - w - 0.12, c + w + 0.12, 9.93, 9.98, -0.05, 0.12)
    box(M, c - w - 0.15, c + w + 0.15, 9.98, 10.28, -0.05, 0.04)
    for a, b in ((-0.95, -0.22), (-0.16, 0.16), (0.22, 0.95)):                         # specchi del fregio
        a, b = c + a * w, c + b * w
        nastro(ME, [(a, 10.13), (a + 0.05, 10.20), (b - 0.05, 10.20), (b, 10.13), (b - 0.05, 10.06), (a + 0.05, 10.06), (a, 10.13)], 0.014, 0.03, 0.055)
    for q in (-1, 1):
        box(LE, *sorted((c + q * (w - 0.015), c + q * (w + 0.07))), z0, z1 + 0.05, -0.27, 0.02)
        box(ME, *sorted((c + q * (w + 0.07), c + q * (w + 0.16))), z0, z1 + 0.12, -0.05, 0.06)
        a, b = sorted((c + q * (w + 0.18), c + q * (w + 0.45)))
        m = (a + b) / 2
        box(ME, a, b, z0, 9.20, 0.0, 0.09)
        box(M, a + 0.05, b - 0.05, z0 + 0.25, 9.10, 0.09, 0.105)
        half_disc(FI, m, 9.20, 0.085, 0.09, 0.13, seg=8)
        box(ME, a - 0.02, b + 0.02, 9.30, 9.35, 0.0, 0.16)
        for k in range(5):
            x = a + (k + 0.5) * (b - a) / 5
            box(FI, x - 0.018, x + 0.018, 9.35, 9.40, 0.0, 0.15)
        wedge(FI, a, b, [(0.0, 9.40), (0.11, 9.40), (0.19, 9.80), (0.0, 9.80)])
        for k in (-1, 0, 1):
            wedge(ME, m + k * 0.075 - 0.022, m + k * 0.075 + 0.022, [(0.05, 9.42), (0.135, 9.42), (0.215, 9.78), (0.05, 9.78)])
        box(ME, a, b, 9.80, 9.90, 0.0, 0.17)
        box(ME, a - 0.04, b + 0.04, 9.90, 9.98, 0.0, 0.24)
        box(ME, a, b, 9.98, 10.30, 0.0, 0.16)
        anello(FI, m, 10.14, 0.075, 0.10, 0.018, 0.15, 0.18, n=8)
    n = round(2 * (w + 0.45) / 0.085)
    box(ME, c - w - 0.48, c + w + 0.48, 10.28, 10.34, -0.05, 0.18)
    for i in range(n):
        x = c - w - 0.45 + (i + 0.5) * 2 * (w + 0.45) / n
        box(ME, x - 0.024, x + 0.024, 10.34, 10.41, 0.0, 0.22)
    box(OM, c - w - 0.45, c + w + 0.45, 10.34, 10.41, -0.05, 0.16)
    timpano(c, wt, 10.41, 0.98, 0.05)


def piano_nobile(D):
    z0, zt = 6.0, 13.30
    for c, w in ((-CAMP, 0.71), (0.0, 0.78), (CAMP, 0.71)):
        a, b = {-CAMP: (-TESTA, -2.6), 0.0: (-2.6, 2.6), CAMP: (2.6, TESTA)}[c]
        box(M, a, c - w, z0, 9.70, -0.9, 0.0)
        box(M, c + w, b, z0, 9.70, -0.9, 0.0)
        box(M, a, b, 9.70, 11.9, -0.9, 0.0)
        muro_ovale(M, a, b, 11.9, zt, c, 12.62, 0.60, 0.47, -0.9, 0.0)
        disc_ovale(M, c, 12.62, 0.62, 0.49, -0.20, -0.11)
        anello(ME, c, 12.62, 0.66, 0.53, 0.14, -0.05, 0.055)
        anello(ME, c, 12.62, 0.745, 0.615, 0.035, -0.05, 0.085)
        posa(FI, D["stemma"], c, 13.18, 0.05, 0.27)
        finestrone(c, w, 1.52 if c else 1.62)
    for s in (-1, 1):
        box(ME, *X(s, 6.14, TESTA), z0 + 0.3, 13.3, -0.1, 0.045)
    box(ME, -6.14, 6.14, 13.18, 13.30, -0.1, 0.045)
    # cornicione: architrave, fregio liscio, gola e gocciolatoio; sulle testate avanza
    strati = [(ME, 13.30, 13.42, 0.07), (M, 13.42, 13.86, 0.02), (ME, 13.86, 13.94, 0.10), (ME, 13.94, 14.04, 0.20), (OM, 14.04, 14.09, 0.33),
              (ME, 14.09, 14.22, 0.44), (CO, 14.22, 14.32, 0.50), (CO, 14.32, 14.46, 0.58)]
    for mat, a, b, e in strati:
        box(mat, -MEZZA, MEZZA, a, b, -0.9, e)
        for s in (-1, 1):
            box(mat, *X(s, TESTA - e * 0.4, MEZZA + e), a, b + 0.002, -0.9 if e < 0.5 else -0.6, e + 0.14)
    box(M, -MEZZA + 0.15, MEZZA - 0.15, 14.46, 14.86, -0.55, -0.05)
    box(CO, -MEZZA + 0.10, MEZZA - 0.10, 14.86, 14.95, -0.62, 0.02)
    for s in (-1, 1):
        tube(CC, (s * (MEZZA - 0.35), 14.0, 0.2), (s * (MEZZA - 0.35), 13.92, 1.05), 0.055, seg=8)


# ---- palazzo dietro, androne, corte -----------------------------------------------------------------------------------------
AND = 1.75                                                 # mezza larghezza dell'androne
CX0, CX1, CD0, CD1 = 2.72, 6.30, -7.60, -0.90              # stanza della cappella
BX0, BX1, BD0, BD1 = 2.30, 6.60, -13.50, -8.15             # campata del pozzo
KX0, KX1, KD0, KD1 = -2.60, 6.95, -21.90, -13.50           # corte


def crociera(mat, x0, x1, d0, d1, zs, zt, alto, n=12):
    """volta a crociera in un pezzo solo: sotto le due botti incrociate, sopra piano a quota zt."""
    v, f, m = [], [], n + 1
    for j in range(m):
        for i in range(m):
            a, b = 2 * i / n - 1, 2 * j / n - 1
            z = zs + alto * max(math.sqrt(max(0, 1 - a * a)), math.sqrt(max(0, 1 - b * b)))
            v.append(kit.P(x0 + (x1 - x0) * i / n, z, d0 + (d1 - d0) * j / n))
    f = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(n) for i in range(n)]
    bordo = [i for i in range(n)] + [j * m + n for j in range(n)] + [n * m + i for i in range(n, 0, -1)] + [j * m for j in range(n, 0, -1)]
    o = len(v)
    v += [(v[i][0], v[i][1], zt) for i in bordo]
    k = len(bordo)
    f += [[bordo[i], bordo[(i + 1) % k], o + (i + 1) % k, o + i] for i in range(k)] + [list(range(o, o + k))]
    kit.add(mat, v, f)


def palazzo(sol):
    """masse: muri portanti, solai, tetti a terrazza; l'altezza del retro è stimata."""
    zt = 14.40
    sol(True)
    box(CA, -MEZZA, -AND, 0.0, zt, KD1, -0.9)                                          # corpo a sinistra dell'androne
    box(CA, AND, CX0, 0.0, 5.6, BD1 - 0.05, -0.9)                                      # muro fra androne e cappella
    box(CA, CX1, MEZZA, 0.0, 5.9, BD1 - 0.05, -0.9)
    box(CA, BX1, MEZZA, 0.0, 5.9, BD0, BD1 - 0.05)
    box(CA, CX0, CX1, 0.0, 5.9, -8.15, CD0)                                            # dietro l'altare: dall'altra parte c'è il pozzo
    for d0, d1 in ((BD0, BD0 + 0.65), (BD1 - 0.70, BD1)):                              # pilastri fra androne e pozzo
        box(CA, AND, BX0, 0.0, 5.6, d0, d1)
    sol(False)
    box(CA, -AND, MEZZA, 5.88, zt, KD1, -0.9)
    vecchio = kit.frame[:]                                 # arco fra androne e campata del pozzo
    a, b = kit.P(AND, 0, BD1 - 0.70), kit.P(AND, 0, BD0 + 0.65)
    h = kit.set_frame(a[:2], b[:2])
    arco_muro(CA, 0.0, 2.75, h, -h, h, 5.6, -(BX0 - AND), 0.0, 12)
    kit.frame[:] = vecchio
    # volta a botte dell'androne
    zs, r = 3.55, AND
    v = [(r * math.cos(math.pi * i / 14), zs + 1.55 * math.sin(math.pi * i / 14)) for i in range(15)]
    for (xa, za), (xb, zb) in zip(v, v[1:]):
        prism(IN, [(xa, za), (xa, 5.9), (xb, 5.9), (xb, zb)], KD1, -0.9)
    for s in (-1, 1):
        box(IN, *X(s, AND - 0.015, AND + 0.005), 0.9, zs, BD1 - 0.70 if s > 0 else KD1, -0.9)
        box(UM, *X(s, AND - 0.02, AND + 0.005), 0.0, 0.9, BD1 - 0.70 if s > 0 else KD1, -0.9)
        box(ME, *X(s, AND - 0.07, AND + 0.005), zs - 0.12, zs, KD1, -0.9)
    # pavimenti
    sol(True)
    box(CH, -AND, AND, -TERRA, 0.0, KD1, 0.0)
    box(CH, AND, BX1, -TERRA, 0.0, BD0, BD1)
    box(CH, KX0, KX1, -TERRA, 0.0, KD0, KD1)
    box(CT, CX0, CX1, -TERRA, 0.0, CD0, CD1)
    box(ZO, CAMP - LUCE, CAMP + LUCE, -TERRA, 0.0, CD1, 0.0)
    # corte: corpi bassi attorno
    box(CA, -MEZZA, KX0, 0.0, 10.6, FONDO, KD1)
    box(CA, KX1, MEZZA, 0.0, 9.2, FONDO, KD1)
    box(CA, KX0, KX1, 0.0, 9.2, FONDO, KD0)
    sol(False)
    box(TE, -MEZZA + 0.35, MEZZA - 0.35, zt, zt + 0.05, KD1 + 0.35, -0.9)
    for x0, x1, d0, d1 in ((-MEZZA, MEZZA, KD1, KD1 + 0.3), (-MEZZA, -MEZZA + 0.3, KD1, -0.9), (MEZZA - 0.3, MEZZA, KD1, -0.9)):
        box(CA, x0, x1, zt, zt + 0.75, d0, d1)
        box(CO, x0 - 0.03, x1 + 0.03, zt + 0.75, zt + 0.83, d0 - 0.03, d1 + 0.03)
    for x0, x1, z, d0, d1 in ((-MEZZA, KX0, 10.6, FONDO, KD1), (KX1, MEZZA, 9.2, FONDO, KD1), (KX0, KX1, 9.2, FONDO, KD0)):
        box(TE, x0, x1, z, z + 0.05, d0, d1)
        box(CO, x0 - 0.06, x1 + 0.06, z + 0.05, z + 0.20, d0, d1 + (0.06 if x0 == KX0 else 0))
        box(TE, x0 + 0.25, x1 - 0.25, z + 0.19, z + 0.21, d0 + 0.12, d1 - 0.12)
    box(IN, 2.5, 5.2, zt, zt + 2.4, -11.0, -8.0)                                       # torretta della scala sul terrazzo
    box(CO, 2.42, 5.28, zt + 2.4, zt + 2.55, -11.08, -7.92)


def corte():
    """prospetti sulla corte (stimati): archi del pozzo e dell'androne, finestre, porte."""
    vecchio = kit.frame[:]
    a, b = kit.P(MEZZA, 0, KD1), kit.P(-MEZZA, 0, KD1)      # facciata che guarda la corte: x cambia verso
    kit.set_frame(a[:2], b[:2])
    for c, r, zs in ((-(BX0 + BX1) / 2, 1.95, 3.45),):
        for q in (-1, 1):
            box(M, *sorted((c + q * r, c + q * 2.20)), 0.0, zs, -0.60, 0.04)
            box(ME, *sorted((c + q * (r - 0.05), c + q * 2.24)), zs - 0.14, zs, -0.62, 0.09)
        arco_muro(M, c, zs, r, c - 2.2, c + 2.2, 5.9, -0.60, 0.02, 14)
        arco(ME, c, zs, r + 0.22, r + 0.22, 0.22, 0.0, 0.07, n=20)
    arco(ME, 0.0, 3.55, AND + 0.20, 1.75, 0.20, 0.0, 0.07, n=20)
    for x in (-5.6, -2.7, 0.2, 3.1, 5.8):
        finestra_corte(x, 7.6, 0.55, 2.1)
    for x in (-5.6, -2.7, 0.2, 3.1, 5.8):
        finestra_corte(x, 11.2, 0.45, 1.3)
    box(ME, -MEZZA, MEZZA, 6.05, 6.22, 0.0, 0.10)
    box(CO, -MEZZA, MEZZA, 14.1, 14.4, 0.0, 0.22)
    kit.frame[:] = vecchio
    for p, q, zf in (((KX0, KD0), (KX1, KD0), 5.9), ((KX0, KD1), (KX0, KD0), 6.2), ((KX1, KD0), (KX1, KD1), 5.9)):
        a, b = kit.P(p[0], 0, p[1]), kit.P(q[0], 0, q[1])
        h = kit.set_frame(a[:2], b[:2])
        box(UM, -h, h, 0.0, 0.85, -0.02, 0.02)
        box(ME, -h, h, 4.5, 4.62, 0.0, 0.08)
        for k in (-1, 0, 1):
            x = k * h * 0.62
            finestra_corte(x, zf, 0.50, 1.7)
            box(ME, x - 0.68, x + 0.68, 0.0, 2.75, 0.0, 0.06)
            box(LE, x - 0.52, x + 0.52, 0.0, 2.55, 0.05, 0.09)
            for m in (-1, 1):
                for z0, z1 in ((0.2, 1.1), (1.25, 2.35)):
                    box(LE, *sorted((x + m * 0.07, x + m * 0.45)), z0, z1, 0.08, 0.115)
        kit.frame[:] = vecchio
    for x, d in ((KX0 + 0.8, KD0 + 0.8), (KX1 - 0.8, KD0 + 0.9), (KX1 - 0.75, KD1 - 1.2)):
        lathe(CC, x, d, 0.0, [(0.0, 0.22), (0.05, 0.24), (0.40, 0.34), (0.50, 0.36), (0.50, 0.30), (0.44, 0.28)], seg=14)
        pianta(x, 0.46, d, 0.95, 16, seme=int(10 * abs(x)))


def finestra_corte(c, z, w, h):
    box(ME, c - w - 0.13, c + w + 0.13, z - 0.02, z + h + 0.13, 0.0, 0.05)
    box(VE, c - w, c + w, z, z + h, 0.05, 0.06)
    for x in (-w + 0.04, 0.0, w - 0.04):
        box(LE, c + x - 0.04, c + x + 0.04, z, z + h, 0.05, 0.09)
    for t in (0.0, 0.5, 1.0):
        box(LE, c - w, c + w, z + h * t - 0.03, z + h * t + 0.03, 0.05, 0.08)
    box(CO, c - w - 0.20, c + w + 0.20, z - 0.14, z - 0.02, 0.0, 0.16)


# ---- cappella e pozzo -------------------------------------------------------------------------------------------------------
def cappella(D, S, sol):
    """la stanza: volta a crociera su quattro lesene, altare con la tela, tende gialle, sedie, leggio col racconto."""
    c, zs = (CX0 + CX1) / 2, 3.72
    crociera(IN, CX0, CX1, CD0, CD1, zs, 5.89, 1.75, 14)
    for x0, x1 in ((CX0 - 0.005, CX0 + 0.012), (CX1 - 0.012, CX1 + 0.005)):
        box(IN, x0, x1, 0.75, 5.6, CD0, CD1)
        box(UM, x0 - 0.002, x1 + 0.002, 0.0, 0.78, CD0, CD1)
    box(IN, CX0, CX1, 0.75, 5.6, CD0 - 0.005, CD0 + 0.012)
    box(UM, CX0, CX1, 0.0, 0.78, CD0 - 0.005, CD0 + 0.014)
    for q0, q1 in ((CX0, CAMP - LUCE - 0.02), (CAMP + LUCE + 0.02, CX1)):               # controfacciata
        box(IN, q0, q1, 0.0, 3.6, CD1 - 0.015, CD1 + 0.01)
    for x in (CX0, CX1):                                   # lesene d'angolo con la cimasa
        s = 1 if x == CX0 else -1
        for d0, d1 in ((CD0, CD0 + 0.26), (CD1 - 0.26, CD1)):
            box(IN, *sorted((x, x + s * 0.26)), 0.0, zs - 0.16, d0, d1)
            for z0, z1, e in ((zs - 0.16, zs - 0.10, 0.02), (zs - 0.10, zs - 0.03, 0.05), (zs - 0.03, zs + 0.02, 0.08)):
                box(ME, *sorted((x, x + s * (0.26 + e))), z0, z1, d0 - (e if d0 > CD0 else 0), d1 + (e if d0 == CD0 else 0))
    # nicchione a sinistra e porticina bianca
    vecchio = kit.frame[:]
    a, b = kit.P(CX0, 0, CD1), kit.P(CX0, 0, CD0)
    kit.set_frame(a[:2], b[:2])
    giro = [(-1.55, 0.0), (-1.55, 2.25)] + [(p[0], p[1]) for p in reversed(ribassato(-0.75, 0.80, 2.25, 0.22))] + [(0.05, 0.0)]
    nastro(ME, giro, 0.06, 0.0, 0.05)
    box(TO, 1.35, 1.95, 0.75, 2.05, 0.0, 0.05)
    box(ME, 1.42, 1.88, 1.45, 1.95, 0.05, 0.065)
    kit.frame[:] = vecchio

    d = CD0 + 0.55
    sol(True)
    box(ME, c - 0.92, c + 0.92, 0.0, 0.14, CD0, d + 0.95)                              # predella
    box(ME, c - 0.78, c + 0.78, 0.14, 1.02, CD0, d + 0.45)
    sol(False)
    for x0, x1, z0, z1 in ((-0.70, -0.30, 0.28, 0.80), (-0.22, 0.22, 0.28, 0.80), (0.30, 0.70, 0.28, 0.80)):
        nastro(FI, [(c + x0, z0), (c + x1, z0), (c + x1, z1), (c + x0, z1), (c + x0, z0)], 0.05, d + 0.44, d + 0.475)
    posa(FI, D["cherubino"], c, 0.60, d + 0.44, 0.36)
    box(ME, c - 0.86, c + 0.86, 0.98, 1.06, CD0, d + 0.52)
    box(TO, c - 0.90, c + 0.90, 1.06, 1.08, CD0 + 0.3, d + 0.56)                       # tovaglia che ricade
    box(TO, c - 0.90, c + 0.90, 0.88, 1.08, d + 0.54, d + 0.565)
    for i in range(18):
        prism(TO, [(c - 0.90 + 0.1 * i, 0.88), (c - 0.80 + 0.1 * i, 0.88), (c - 0.85 + 0.1 * i, 0.83)], d + 0.54, d + 0.565)
    # alzata, tabernacolo, candelieri
    box(ME, c - 0.95, c + 0.95, 1.08, 1.42, CD0, CD0 + 0.42)
    box(ME, c - 1.00, c + 1.00, 1.42, 1.50, CD0, CD0 + 0.47)
    box(ME, c - 0.20, c + 0.20, 1.08, 1.56, CD0, CD0 + 0.56)
    box(OR, c - 0.12, c + 0.12, 1.16, 1.46, CD0, CD0 + 0.575)
    for x in (-0.72, -0.45, 0.45, 0.72):
        lathe(OR, c + x, CD0 + 0.33, 1.50, [(0.0, 0.055), (0.03, 0.05), (0.06, 0.018), (0.26, 0.022), (0.30, 0.045), (0.32, 0.015)], seg=8)
        lathe(TO, c + x, CD0 + 0.33, 1.82, [(0.0, 0.014), (0.22, 0.012)], seg=6)
    # tela nella cornice mistilinea, con volute, foglie e testine
    z0, z1, w = 1.72, 3.40, 0.56
    box(SP, c - w, c + w, z0, z1 + 0.30, CD0, CD0 + 0.09)
    for q in (-1, 1):
        spalla = [(c + q * w, z0 - 0.06), (c + q * w, z1 - 0.10), (c + q * (w + 0.09), z1), (c + q * (w - 0.02), z1 + 0.16), (c + q * 0.36, z1 + 0.26), (c + q * 0.20, z1 + 0.40), (c, z1 + 0.42)]
        nastro(ME, [(x + q * 0.055 if k < 4 else x, z) for k, (x, z) in enumerate(spalla)], 0.13, CD0, CD0 + 0.20)
        nastro(OR, [(x + q * 0.0 if k < 4 else x, z - (0.05 if k > 3 else 0)) for k, (x, z) in enumerate(spalla)], 0.03, CD0, CD0 + 0.215)
        est = curva([(c + q * 0.98, z0 - 0.10), (c + q * 0.90, z0 + 0.35), (c + q * 0.80, z0 + 0.90), (c + q * 0.92, z1 - 0.25), (c + q * 0.98, z1 + 0.10), (c + q * 0.70, z1 + 0.50), (c + q * 0.35, z1 + 0.62), (c, z1 + 0.80)], 4)
        nastro(ME, est, 0.17, CD0, CD0 + 0.15)
        nastro(FI, est, 0.05, CD0, CD0 + 0.19)
        for x, z, r in ((1.02, z0 + 0.02, 0.17), (0.99, z1 + 0.02, 0.18), (0.46, z1 + 0.60, 0.14)):
            disc(ME, c + q * x, z, r, CD0, CD0 + 0.16, seg=12)
            chiocciola(FI, c + q * x, z, r, CD0 + 0.16, CD0 + 0.21, s=q, giri=1.4, spesso=0.32)
        posa(FI, S["testina"], c + q * 0.80, z1 + 0.32, CD0 + 0.14, 0.34)
        for k in range(5):
            ball(FI, c + q * (0.82 + 0.02 * k), z0 + 0.45 + 0.22 * k, CD0 + 0.14, 0.055, seg=6)
        # tende gialle ai lati dell'altare
        for k in range(5):
            x = c + q * (1.12 + 0.105 * k)
            lathe(OR, x, CD0 + 0.10, 0.03, [(0.0, 0.062), (0.9, 0.052), (1.62, 0.045)], seg=8)
        box(OR, *sorted((c + q * 1.04, c + q * 1.62)), 1.62, 1.72, CD0, CD0 + 0.19)
    posa(FI, D["cherubino"], c, z1 + 0.62, CD0 + 0.16, 0.42)
    # inginocchiatoio, sedie pieghevoli lungo il muro, leggio
    for dd in (-3.9, -3.0):
        panca(c + 0.05, dd)
    for i, dd in enumerate((-1.75, -2.35, -4.55, -5.15)):
        sedia(CX0 + 0.33, dd, 1)
    x, dd = CX1 - 0.62, CD0 + 1.35
    for q in (-1, 1):
        tube(LE, (x + q * 0.30, 0.0, dd + 0.08), (x + q * 0.07, 1.72, dd - 0.06), 0.022, seg=6)
    tube(LE, (x, 0.0, dd - 0.45), (x, 1.62, dd - 0.10), 0.02, seg=6)
    box(FE, x - 0.42, x + 0.42, 0.82, 1.42, dd + 0.02, dd + 0.05)
    box(TO, x - 0.37, x + 0.37, 0.87, 1.37, dd + 0.05, dd + 0.056)
    kit.inscription("LEGGENDA DI SAN PAOLO", x - 0.30, x + 0.30, 1.30, 0.04, dd + 0.058, SC, res=3)
    for k in range(7):
        box(UM, x - 0.31, x + 0.31 - 0.05 * (k % 3), 1.20 - 0.045 * k, 1.212 - 0.045 * k, dd + 0.05, dd + 0.0575)


def panca(x, d):
    box(LE, x - 0.75, x + 0.75, 0.42, 0.46, d - 0.16, d + 0.16)
    for q in (-1, 1):
        box(LE, x + q * 0.62 - 0.025, x + q * 0.62 + 0.025, 0.0, 0.42, d - 0.14, d + 0.14)
    box(LE, x - 0.62, x + 0.62, 0.14, 0.19, d - 0.02, d + 0.02)


def sedia(x, d, s):
    box(LE, x - 0.20, x + 0.20, 0.42, 0.45, d - 0.20, d + 0.20)
    for q in (-1, 1):
        tube(LE, (x + s * 0.20, 0.0, d + q * 0.17), (x - s * 0.22, 0.86, d + q * 0.17), 0.016, seg=5)
        tube(LE, (x - s * 0.20, 0.0, d + q * 0.15), (x + s * 0.18, 0.43, d + q * 0.15), 0.016, seg=5)
    box(LE, *sorted((x - s * 0.24, x - s * 0.21)), 0.66, 0.86, d - 0.19, d + 0.19)


def pozzo(D, sol):
    """campata aperta sulla corte: San Paolo affrescato nella nicchia, il pozzo murato col coperchio di ferro."""
    crociera(IN, BX0, BX1, BD0 + 0.6, BD1, 3.45, 5.89, 1.95, 14)
    vecchio = kit.frame[:]
    a, b = kit.P(BX1, 0, BD1), kit.P(BX0, 0, BD1)           # parete vista dalla corte: x cresce verso l'androne
    h = kit.set_frame(a[:2], b[:2])
    c, w, zi = -0.35, 0.36, 2.50
    fuori = 0.16
    for q0, q1 in ((-h, c - w), (c + w, h)):
        box(IN, q0, q1, 0.55, 3.30, 0.0, fuori)
        box(UM, q0, q1, 0.0, 0.58, 0.0, fuori + 0.004)
    box(UM, c - w, c + w, 0.0, 0.80, 0.0, fuori)
    arco_muro(IN, c, zi, w, c - w - 0.02, c + w + 0.02, 3.30, 0.0, fuori, 12)
    box(ME, -h, h, 3.30, 3.40, 0.0, fuori + 0.07)
    box(IN, -h, h, 3.40, 5.7, 0.0, 0.02)
    box(BU, c - 0.02, c + 1.25, 3.75, 5.05, 0.02, 0.05)                                # finestra scura sopra il cornicione
    for q0, q1, z0, z1 in ((c - 0.12, c + 1.35, 5.05, 5.15), (c - 0.12, c - 0.02, 3.75, 5.05), (c + 1.25, c + 1.35, 3.75, 5.05)):
        box(ME, q0, q1, z0, z1, 0.02, 0.09)
    prism(PZ, [(c - w, 0.80), (c + w, 0.80)] + kit.arc_pts(c, zi, w, w, 0, math.pi, 14), 0.02, 0.045)
    for q in (-1, 1):                                      # cornice dipinta rossa e gialla
        box(CC, *sorted((c + q * w, c + q * (w + 0.11))), 1.30, zi, fuori - 0.02, fuori + 0.012)
        box(OR, *sorted((c + q * (w + 0.11), c + q * (w + 0.135))), 1.45, zi, fuori - 0.02, fuori + 0.014)
    arco(CC, c, zi, w + 0.11, w + 0.11, 0.11, fuori - 0.02, fuori + 0.012, n=14)
    arco(OR, c, zi, w + 0.135, w + 0.135, 0.025, fuori - 0.02, fuori + 0.014, n=14)
    sol(True)
    ott = [(-0.42, fuori), (-0.42, 0.52), (-0.24, 0.72), (0.24, 0.72), (0.42, 0.52), (0.42, fuori)]
    scultura_poligono(RU, [(c + x, d) for x, d in ott], 0.0, 0.70)
    sol(False)
    scultura_poligono(ZO, [(c + x * 1.12, d if d == fuori else d + 0.05) for x, d in ott], 0.70, 0.76)
    scultura_poligono(FE, [(c + x * 1.16, d if d == fuori else d + 0.07) for x, d in ott], 0.76, 0.80)
    box(FE, c - 0.015, c + 0.015, 0.80, 0.815, fuori, 0.76)
    box(FE, c - 0.46, c + 0.46, 0.80, 0.815, 0.44, 0.47)
    lathe(BU, c - 0.56, fuori, 0.86, [(0.0, 0.02), (0.05, 0.05), (0.09, 0.02)], seg=8)
    kit.frame[:] = vecchio
    # porta murata con la cornice di pietra e la fotografia-racconto, sulla parete di destra
    a, b = kit.P(BX1, 0, BD0), kit.P(BX1, 0, BD1)
    h = kit.set_frame(a[:2], b[:2])
    box(IN, -h, h, 0.0, 5.7, -0.01, 0.015)
    c = 1.35
    for q in (-1, 1):
        box(RU, *sorted((c + q * 0.62, c + q * 0.90)), 0.0, 2.75, 0.0, 0.10)
    box(RU, c - 0.90, c + 0.90, 2.45, 2.75, 0.0, 0.10)
    box(TO, c - 0.60, c + 0.60, 0.55, 2.43, 0.01, 0.04)
    box(BU, c - 0.40, c + 0.40, 1.15, 2.20, 0.04, 0.046)
    kit.frame[:] = vecchio
    lathe(CC, BX1 - 0.65, BD1 - 1.35, 0.0, [(0.0, 0.20), (0.05, 0.22), (0.36, 0.30), (0.46, 0.33), (0.46, 0.27), (0.40, 0.25)], seg=14)
    pianta(BX1 - 0.65, 0.42, BD1 - 1.35, 0.72, 20, seme=5)


def scultura_poligono(mat, pt, z0, z1):
    """poligono in pianta dato in coordinate di parete (x, d)."""
    kit.slab(mat, [kit.P(x, 0, d)[:2] for x, d in pt], z0, z1)


# ---- arredo della strada -----------------------------------------------------------------------------------------------------
def arredo():
    # lanterna sul braccio di ferro battuto, a sinistra
    x, z = -5.52, 5.02
    disc(FE, x, z - 0.32, 0.07, 0.0, 0.03, seg=8)
    tube(FE, (x, z - 0.02, 0.0), (x, z - 0.02, 0.92), 0.018, seg=6)
    vecchio = kit.frame[:]
    a, b = kit.P(x, 0, 0.0), kit.P(x, 0, 1.0)
    kit.set_frame(a[:2], b[:2])
    chiocciola(FE, -0.30, z - 0.17, 0.13, -0.012, 0.012, s=1, giri=1.6, spesso=0.22)
    chiocciola(FE, -0.02, z - 0.12, 0.09, -0.012, 0.012, s=-1, giri=1.6, spesso=0.24)
    nastro(FE, curva([(-0.50, z - 0.36), (-0.36, z - 0.33), (-0.10, z - 0.22), (0.16, z - 0.13), (0.40, z - 0.03)], 4), 0.028, -0.012, 0.012)
    kit.frame[:] = vecchio
    d = 0.92
    lathe(FE, x, d, z - 0.03, [(0.0, 0.03), (0.06, 0.05), (0.10, 0.12), (0.12, 0.12)], seg=8)
    lathe(LU, x, d, z + 0.10, [(0.0, 0.105), (0.40, 0.185)], seg=4)
    for t in range(4):
        q = math.pi / 2 * t
        tube(FE, (x + 0.11 * math.cos(q), z + 0.10, d + 0.11 * math.sin(q)), (x + 0.195 * math.cos(q), z + 0.51, d + 0.195 * math.sin(q)), 0.012, seg=4)
    lathe(FE, x, d, z + 0.50, [(0.0, 0.235), (0.03, 0.235), (0.17, 0.09), (0.19, 0.10), (0.25, 0.08), (0.27, 0.03), (0.34, 0.035), (0.37, 0.01)], seg=8)
    # numeri civici, cartello della cappella, vasi
    for x, n in ((CAMP - 1.36, "5"), (-CAMP - 1.22, "9")):
        box(TO, x - 0.095, x + 0.095, 2.58, 2.71, 0.0, 0.035)
        kit.inscription(n, x - 0.05, x + 0.05, 2.645, 0.085, 0.037, SC, res=2)
    x, d = CAMP + 1.42, 0.46
    tube(FE, (x, -TERRA, d), (x, 0.86, d), 0.030, seg=8)
    box(FE, x - 0.36, x + 0.36, 0.86, 2.34, d - 0.04, d + 0.03)
    box(TO, x - 0.32, x + 0.32, 0.92, 2.28, d + 0.03, d + 0.036)
    for k, t in enumerate(("CAPPELLA", "DI SAN PAOLO")):
        kit.inscription(t, x - 0.27, x + 0.27, 2.14 - 0.12 * k, 0.09, d + 0.038, SC, res=3)
    box(BU, x - 0.13, x + 0.13, 1.50, 1.88, d + 0.036, d + 0.039)
    for k in range(9):
        box(UM, x - 0.26, x + 0.26 - 0.06 * (k % 3), 1.40 - 0.045 * k, 1.412 - 0.045 * k, d + 0.036, d + 0.0385)
    for x, l in ((CAMP - 1.12, 0.36), (CAMP + 1.02, 0.34)):
        box(CC, x - l, x + l, -TERRA + 0.03, 0.24, 0.10, 0.42)
        for k in range(3):
            pianta(x + (k - 1) * l * 0.6, 0.22, 0.26, 0.30, 12, seme=int(20 * abs(x)) + k)
    lathe(ZO, 2.55, 1.02, -TERRA, [(0.0, 0.27), (0.12, 0.27), (0.25, 0.20), (0.32, 0.09), (0.34, 0.02)], seg=12)                       # paracarro di pietra
    lathe(ZO, -2.55, 1.02, -TERRA, [(0.0, 0.27), (0.12, 0.27), (0.25, 0.20), (0.32, 0.09), (0.34, 0.02)], seg=12)


# ---- pitture (disegnate da noi: niente foto) -----------------------------------------------------------------------------------
def pittura(nome, file, fondo, disegno, larga, alta):
    """dipinge su una tela numpy: forma (poligono morbido), ovale, linea; coordinate 0-1, y verso il basso."""
    k = 3
    W, H = larga * k, alta * k
    yy, xx = np.mgrid[0:H, 0:W]
    xx, yy = (xx + 0.5) / W, (yy + 0.5) / H
    q = np.array([f[0] for f in fondo])
    im = np.stack([np.interp(yy, q, [f[1][c] for f in fondo]) for c in range(3)], axis=2)

    def forma(col, pts, liscio=True):
        if liscio:
            pts = curva(list(pts) + [pts[0]], 6)
        m = np.zeros((H, W), bool)
        for (xa, ya), (xb, yb) in zip(pts, list(pts[1:]) + [pts[0]]):
            if ya != yb:
                m ^= ((ya > yy) != (yb > yy)) & (xx < (xb - xa) * (yy - ya) / (yb - ya) + xa)
        im[m] = col

    def ovale(col, x, y, a, b):
        im[((xx - x) / a) ** 2 + ((yy - y) / b) ** 2 < 1] = col

    def linea(col, pts, w):
        r, m = H / W, np.zeros((H, W), bool)
        c = curva(pts, 6)
        for (xa, ya), (xb, yb) in zip(c, c[1:]):
            dx, dy = xb - xa, (yb - ya) * r
            s = np.clip(((xx - xa) * dx + (yy - ya) * r * dy) / max(1e-9, dx * dx + dy * dy), 0, 1)
            m |= np.hypot(xx - xa - s * dx, (yy - ya) * r - s * dy) < w / 2
        im[m] = col

    disegno(forma, ovale, linea)
    for _ in range(3):                                     # pennellate morbide
        im = (im + np.roll(im, 1, 0) + np.roll(im, -1, 0) + np.roll(im, 1, 1) + np.roll(im, -1, 1)) / 5
    t = im.reshape(alta, k, larga, k, 3).mean((1, 3))
    rng = np.random.default_rng(len(file))
    grana = np.kron(rng.uniform(-0.06, 0.06, (alta // 4, larga // 4)), np.ones((4, 4))) + rng.uniform(-0.03, 0.03, (alta, larga))
    t = np.clip(t * (1 + grana[..., None]), 0, 1)[::-1]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, larga, alta)
    img.pixels[:] = np.concatenate([t, np.ones((alta, larga, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", file)
    img.file_format = "PNG"
    img.save()
    return img


def tela(forma, ovale, linea):
    """San Paolo in rosso col libro, il serpente ai piedi, due donne dietro, il mare di Malta."""
    forma((0.16, 0.20, 0.25), [(0, 0.60), (0.35, 0.57), (0.7, 0.60), (1, 0.57), (1, 0.70), (0, 0.70)])
    forma((0.20, 0.13, 0.08), [(0, 0.78), (0.4, 0.74), (1, 0.80), (1, 1.05), (0, 1.05)])
    for x, v in ((0.20, (0.28, 0.30, 0.42)), (0.82, (0.40, 0.33, 0.20))):              # le due donne
        forma(v, [(x - 0.12, 0.90), (x - 0.13, 0.62), (x - 0.06, 0.50), (x + 0.06, 0.50), (x + 0.12, 0.62), (x + 0.11, 0.90)])
        ovale((0.62, 0.50, 0.38), x, 0.46, 0.055, 0.040)
        linea((0.52, 0.45, 0.36), [(x - 0.065, 0.52), (x - 0.065, 0.45), (x, 0.415), (x + 0.065, 0.45), (x + 0.065, 0.52)], 0.045)
    forma((0.55, 0.12, 0.09), [(0.30, 0.93), (0.31, 0.62), (0.37, 0.40), (0.47, 0.34), (0.58, 0.35), (0.68, 0.45), (0.72, 0.68), (0.71, 0.93), (0.5, 0.96)])
    forma((0.18, 0.24, 0.36), [(0.30, 0.90), (0.36, 0.60), (0.55, 0.52), (0.71, 0.58), (0.66, 0.68), (0.48, 0.74), (0.40, 0.92)])
    for a, b in (((0.42, 0.42), (0.38, 0.88)), ((0.52, 0.45), (0.52, 0.90)), ((0.62, 0.50), (0.65, 0.90))):
        linea((0.36, 0.07, 0.06), [a, ((a[0] + b[0]) / 2 + 0.02, (a[1] + b[1]) / 2), b], 0.018)
    ovale((0.85, 0.70, 0.36), 0.52, 0.265, 0.115, 0.080)
    ovale((0.30, 0.20, 0.12), 0.52, 0.270, 0.078, 0.062)
    ovale((0.78, 0.60, 0.44), 0.52, 0.272, 0.055, 0.046)
    forma((0.32, 0.22, 0.15), [(0.47, 0.295), (0.57, 0.295), (0.55, 0.37), (0.52, 0.395), (0.49, 0.37)])
    linea((0.74, 0.56, 0.41), [(0.38, 0.47), (0.42, 0.55), (0.55, 0.55)], 0.05)
    forma((0.80, 0.74, 0.58), [(0.54, 0.49), (0.76, 0.52), (0.74, 0.62), (0.53, 0.59)], False)
    linea((0.40, 0.30, 0.2), [(0.645, 0.505), (0.635, 0.605)], 0.012)
    linea((0.36, 0.44, 0.16), [(0.24, 0.95), (0.36, 0.90), (0.46, 0.95), (0.58, 0.91), (0.70, 0.95), (0.80, 0.90)], 0.028)
    for x, y in ((0.2, 0.12), (0.82, 0.13), (0.32, 0.07)):                              # angioletti fra le nuvole
        ovale((0.48, 0.42, 0.36), x, y + 0.02, 0.13, 0.05)
        ovale((0.76, 0.60, 0.46), x, y, 0.045, 0.033)


def affresco(forma, ovale, linea):
    """San Paolo benedicente, tunica verde e manto rosso, libro; in basso il colore è caduto."""
    forma((0.80, 0.62, 0.46), [(-0.1, 0.50), (0.3, 0.44), (0.7, 0.47), (1.1, 0.43), (1.1, 0.62), (-0.1, 0.62)])
    forma((0.24, 0.36, 0.20), [(0.32, 0.86), (0.30, 0.48), (0.38, 0.33), (0.55, 0.30), (0.72, 0.36), (0.74, 0.60), (0.70, 0.86)])
    linea((0.22, 0.34, 0.19), [(0.40, 0.36), (0.22, 0.37), (0.20, 0.23)], 0.15)
    ovale((0.80, 0.62, 0.48), 0.20, 0.185, 0.06, 0.032)
    linea((0.80, 0.62, 0.48), [(0.18, 0.18), (0.17, 0.135)], 0.030)
    linea((0.80, 0.62, 0.48), [(0.225, 0.18), (0.235, 0.135)], 0.030)
    forma((0.66, 0.20, 0.14), [(0.60, 0.31), (0.82, 0.36), (0.92, 0.60), (0.88, 0.88), (0.62, 0.86), (0.50, 0.66), (0.34, 0.60), (0.44, 0.50), (0.62, 0.46)])
    for a in ((0.70, 0.40, 0.80, 0.82), (0.58, 0.52, 0.70, 0.84)):
        linea((0.46, 0.12, 0.09), [a[:2], ((a[0] + a[2]) / 2 + 0.03, (a[1] + a[3]) / 2), a[2:]], 0.022)
    ovale((0.93, 0.78, 0.30), 0.55, 0.185, 0.20, 0.085)
    ovale((0.98, 0.87, 0.50), 0.55, 0.185, 0.165, 0.068)
    ovale((0.34, 0.20, 0.11), 0.55, 0.190, 0.125, 0.066)
    ovale((0.82, 0.62, 0.47), 0.55, 0.192, 0.085, 0.050)
    forma((0.38, 0.23, 0.13), [(0.47, 0.215), (0.63, 0.215), (0.61, 0.27), (0.55, 0.305), (0.49, 0.27)])
    linea((0.24, 0.14, 0.09), [(0.51, 0.182), (0.53, 0.180)], 0.016)
    linea((0.24, 0.14, 0.09), [(0.57, 0.180), (0.59, 0.182)], 0.016)
    forma((0.90, 0.80, 0.58), [(0.42, 0.42), (0.68, 0.40), (0.70, 0.50), (0.44, 0.52)], False)
    linea((0.55, 0.42, 0.30), [(0.55, 0.41), (0.57, 0.51)], 0.014)
    rng = np.random.default_rng(29)
    for _ in range(26):                                    # intonaco caduto
        x, y = rng.uniform(0, 1), 1.0 - 0.34 * rng.random() ** 1.6
        r = rng.uniform(0.04, 0.15)
        forma((0.90, 0.80, 0.66) if rng.random() < 0.6 else (0.76, 0.52, 0.40), [(x + r * rng.uniform(0.6, 1.2) * math.cos(t), y + r * 0.35 * rng.uniform(0.6, 1.2) * math.sin(t)) for t in np.linspace(0, 5.5, 7)])


def stendi(ob, nome):
    """la pittura prende tutta l'altezza e la larghezza del suo pezzo, invece di ripetersi."""
    me = ob.data
    k = me.materials.find(nome)
    facce = [p for p in me.polygons if p.material_index == k]
    v = [me.vertices[i].co for p in facce for i in p.vertices]
    x0, x1, z0, z1 = min(c.x for c in v), max(c.x for c in v), min(c.z for c in v), max(c.z for c in v)
    verso = 1 if nome == SP else -1                        # l'affresco si guarda dalla corte, dall'altra parte
    uv = me.uv_layers["UVMap"].data
    for p in facce:
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            u = (c.x - x0) / (x1 - x0)
            uv[li].uv = (0.01 + 0.98 * (u if verso > 0 else 1 - u), 0.01 + 0.98 * (c.z - z0) / (z1 - z0))


def main():
    kit.start()
    kit.set_origin(ASSE_X, FILO)
    sol = scultura.collisioni_inizio()
    diretto = kit.add
    kit.add = lambda mat, v, f: diretto(mat, [(x, y, z + TERRA) for x, y, z in v], f)
    sol(False)
    D, S = scultura.figure(), scultura.santi()
    piano_terra(D, S, sol)
    balcone()
    piano_nobile(D)
    palazzo(sol)
    corte()
    cappella(D, S, sol)
    pozzo(D, sol)
    arredo()
    kit.add = diretto

    ob = kit.build(ID)
    ob["lod1_min"] = 0.45                                  # anche da lontano restano i conci del bugnato e le aste della ringhiera
    if "bozza" not in sys.argv:
        def dentro(c):
            """cappella, androne, pozzo e corte: ci si entra, quindi non si tocca niente."""
            x, d, z = c.x - ASSE_X, FILO - c.y, c.z - TERRA
            return z < 5.75 and ((CX0 - 0.05 < x < CX1 + 0.05 and CD0 - 0.05 < d < -0.3) or (-AND - 0.05 < x < AND + 0.05 and KD0 < d < -0.3)
                                 or (AND - 0.05 < x < BX1 + 0.05 and KD0 < d < BD1 + 0.35))
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, tieni=dentro))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda n, f, p: ("rumore", n, f, p)
    img = scultura.pietre_texture("galatina_sp_", 1795, {
        M: ("conci", 256, 13, 5, 0.030, 0.93, 0.08), ME: r(128, 0.10, 0.004), CO: r(128, 0.22, 0.010), SO: r(128, 0.16, 0.02), SC: r(64, 0.04, 0.0), OM: r(64, 0.10, 0.0), FI: r(128, 0.10, 0.004), RU: r(128, 0.16, 0.16),
        ZO: r(128, 0.18, 0.05), BU: r(64, 0.05, 0.0), GI: r(64, 0.08, 0.0), FE: r(64, 0.05, 0.0), LE: r(128, 0.12, 0.010), VE: r(64, 0.20, 0.0), LU: r(64, 0.04, 0.0),
        CA: r(256, 0.04, 0.002), TE: r(128, 0.14, 0.006), IN: r(256, 0.035, 0.002), UM: r(128, 0.20, 0.03), CT: ("conci", 128, 8, 8, 0.10, 0.80, 0.08),
        CH: ("conci", 256, 6, 4, 0.08, 0.76, 0.12), TU: r(128, 0.09, 0.004), TO: r(64, 0.03, 0.0), OR: r(64, 0.12, 0.0), CC: r(64, 0.12, 0.01), FO: r(64, 0.22, 0.0)})
    img[SP] = pittura(SP, "galatina_sp_tela.png", [(0.0, (0.30, 0.24, 0.20)), (0.35, (0.24, 0.24, 0.28)), (0.6, (0.42, 0.36, 0.30)), (1.0, (0.16, 0.10, 0.07))], tela, 128, 256)
    img[PZ] = pittura(PZ, "galatina_sp_affresco.png", [(0.0, (0.24, 0.42, 0.78)), (0.30, (0.42, 0.56, 0.84)), (0.48, (0.86, 0.66, 0.52)), (0.8, (0.78, 0.50, 0.38)), (1.0, (0.88, 0.76, 0.62))], affresco, 128, 256)
    for n in (SP, PZ):
        stendi(ob, n)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


main()
