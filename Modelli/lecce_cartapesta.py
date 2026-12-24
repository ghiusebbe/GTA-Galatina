"""
Bottega della cartapesta di Lecce (inventata), quella delle missioni "Il santo di cartapesta" e "Il Mozart di Galatone": una casa bassa in
pietra leccese col portone ad arco, la vetrina dei santi, l'edicola e l'insegna; dentro, sotto la volta a stella, il bancone, le forme di gesso
e le quattro fasi del lavoro (paglia, carta, gesso, colore). Si entra a piedi dalle due porte.

    blender -b Modelli/lecce_cartapesta.blend --python Modelli/lecce_cartapesta.py [-- bozza]
    blender -b Modelli/lecce_cartapesta.blend --python Tools/blender_landmark.py -- esporta

Coordinate: x a destra di chi guarda la facciata (nel gioco: verso nord), d verso lo spiazzo (levante), z da terra, in metri.
Il punto del luogo sta F metri dietro il filo della facciata, dentro la casa: est = 0.340 x + 0.940 d, nord = 0.940 x - 0.340 d.
Lo spiazzo davanti resta libero da x = -6 a x = 3: lì nascono i personaggi delle missioni; il furgone sta più a destra, sotto la strada.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from cava_tufo import qui  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import P, arc_pts, box, cyl, disc, lathe, prism, slab, tube, wedge  # noqa: E402
from statue import testa  # noqa: E402

ID, FILE = "lecce_cartapesta", "cartapesta_"
MU, CO, ZO, IN, CA, CH, LG, LS, LV, FE, PG, CT, CG, GE, PE, RO, BL, VE, OR, MA, BU, TC, LA, IS, LT, FA = (FILE + n for n in (
    "muro", "cornici", "zoccolo", "intonaco", "calce", "chianche", "legno", "legno_scuro", "infissi", "ferro", "paglia", "carta", "grezza", "gesso", "pelle",
    "rosso", "azzurro", "verde", "oro", "castano", "buio", "terracotta", "latta", "insegna", "lettere", "fascia"))
kit.COLORS.update({MU: (0.858, 0.752, 0.560), CO: (0.885, 0.790, 0.605), ZO: (0.690, 0.615, 0.480), IN: (0.850, 0.785, 0.660), CA: (0.880, 0.845, 0.765), CH: (0.740, 0.680, 0.560),
                   LG: (0.560, 0.415, 0.270), LS: (0.330, 0.230, 0.150), LV: (0.265, 0.370, 0.315), FE: (0.170, 0.165, 0.165), PG: (0.780, 0.640, 0.350), CT: (0.850, 0.800, 0.690),
                   CG: (0.640, 0.520, 0.375), GE: (0.930, 0.915, 0.880), PE: (0.865, 0.665, 0.530), RO: (0.560, 0.205, 0.165), BL: (0.355, 0.480, 0.590), VE: (0.330, 0.420, 0.290),
                   OR: (0.735, 0.575, 0.275), MA: (0.300, 0.200, 0.130), BU: (0.085, 0.070, 0.055), TC: (0.700, 0.390, 0.260), LA: (0.560, 0.560, 0.550), IS: (0.215, 0.245, 0.225),
                   LT: (0.880, 0.770, 0.480), FA: (0.600, 0.640, 0.570)})
kit.TILE.update({MU: 2.0, CO: 2.0, ZO: 2.0, IN: 3.0, CA: 3.0, CH: 2.4, LG: 0.8, LS: 0.8, LV: 0.8, FE: 1.0, PG: 0.5, CT: 0.6, CG: 0.5, GE: 0.6, PE: 0.5, RO: 0.5, BL: 0.5, VE: 0.5, OR: 0.5,
                 MA: 0.4, BU: 1.0, TC: 0.5, LA: 0.6, IS: 1.0, LT: 1.0, FA: 3.0})
F = 0.40                                                               # filo della facciata
L, SP = 6.90, 0.55                                                     # mezza facciata, spessore dei muri
FI, DR = F - SP, -5.60                                                 # faccia interna della facciata, filo del muro dietro
DI, XI = DR + 0.45, L - 0.50                                           # facce interne del muro dietro e dei fianchi
PAV, TETTO, ALTO = 0.12, 4.85, 5.15                                    # pavimento, terrazza, cima del parapetto
XA, RA, XB, RB, ZA = -4.50, 1.15, -1.30, 0.95, 2.15                    # portone, vetrina, imposta degli archi
XC, WC, HC, XD, WD = 2.75, 0.55, 2.45, 5.10, 0.48                      # porta piccola, finestra
XM = 1.05                                                              # l'arco che divide le due volte
RND = random.Random(1857)


# ---- figure -----------------------------------------------------------------------
def tagliata(s, piani):
    """scultura tagliata lungo dei piani (punto, normale): così il confine fra due colori è una riga dritta e non a denti."""
    v, f = s
    bm = bmesh.new()
    vv = [bm.verts.new(p) for p in v]
    for q in f:
        try:
            bm.faces.new([vv[i] for i in q])
        except ValueError:
            pass
    for co, no in piani:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=0.0015, plane_co=co, plane_no=no)
    bm.verts.index_update()
    out = [tuple(p.co) for p in bm.verts], [[p.index for p in q.verts] for q in bm.faces]
    bm.free()
    return out


def metti(mat, s, x, z, d, k=1.0, az=0.0, giu=0.0):
    """posa una scultura girata di `az` gradi attorno alla verticale (> 0 = guarda a destra di chi osserva); mat = un materiale o una regola (x, z, d) -> materiale."""
    v, f = s
    a, b = math.radians(az), math.radians(giu)
    pt = []
    for p, h, e in v:
        h, e = h * math.cos(b) - e * math.sin(b), h * math.sin(b) + e * math.cos(b)
        pt.append(P(x + k * (p * math.cos(a) + e * math.sin(a)), z + k * h, d + k * (e * math.cos(a) - p * math.sin(a))))
    if isinstance(mat, str):
        kit.add(mat, pt, f)
        return
    gruppi = {}
    for q in f:
        gruppi.setdefault(mat(*(sum(v[i][j] for i in q) / len(q) for j in range(3))), []).append(q)
    for m, fs in gruppi.items():
        idx = {i: n for n, i in enumerate(sorted({i for q in fs for i in q}))}
        kit.add(m, [pt[i] for i in idx], [[idx[i] for i in q] for q in fs])


def manto(m):
    """piani di taglio e regola per il mantello di scultura._ritto(): attraversa il petto dalla spalla -m all'anca m, con l'orlo d'oro."""
    n = Vector((0.30 * m, 0.395, 0.0)).normalized()
    su, giu = Vector((-0.18 * m, 1.215, 0.0)), Vector((-0.18 * m, 0.63, 0.0))
    ln = 0.030
    piani = [(su, n), (su - n * ln, n), (giu, n), (giu + n * ln, n), ((0, 0, 0.015), (0, 0, 1)), ((0, 0.075, 0), (0, 1, 0)), ((0, 1.385, 0), (0, 1, 0)), ((0, 1.655, 0), (0, 1, 0)), ((0, 0.335, 0), (0, 1, 0)),
             ((0, 0.305, 0), (0, 1, 0))]

    def dove(x, z, d):
        if z > 1.385:
            return "su"
        if z < 0.075:
            return "base"
        if d < 0.015:
            return "manto" if z > 0.335 else "orlo" if z > 0.305 else "veste"
        a, b = (Vector((x, z, 0)) - su).dot(n), (Vector((x, z, 0)) - giu).dot(n)
        if a > 0 or b < 0:
            return "veste"
        return "orlo" if a > -ln or b < ln else "manto"
    return piani, dove


def colori(m, veste, manto_, capo, base=OR, mani=(), semplice=False):
    piani, dove = manto(m)
    if semplice:                                                       # pupi alti una spanna: niente orlo, la metà dei tagli
        piani, mani = [piani[0], piani[2], piani[4]], ()
    nomi = {"veste": veste, "manto": manto_, "orlo": manto_ if semplice else OR, "base": base}

    def regola(x, z, d):
        if any(math.dist((x, z, d), q) < r for q, r in mani):
            return PE
        z_ = dove(x, z, d)
        return capo(x, z, d) if z_ == "su" else nomi[z_]
    return piani, regola


def viso_piccolo(capelli, corona=False):
    return lambda x, z, d: PE if (d > 0.075 and z < 1.62) or z < 1.44 else OR if corona and z > 1.655 else capelli


def chioma(nome, barba=0.0, donna=False):
    """capelli (e barba) attorno a una testa() alta 0.235 col centro nell'origine."""
    q = [("u", (0, 0.045, -0.030), (0.086, 0.088, 0.094))]
    if not donna:
        q += [("c", (n * 0.078, 0.05, -0.01), (n * 0.092, -0.105, -0.045), 0.030, 0.026) for n in (-1, 1)] + [("c", (n * 0.05, 0.03, -0.09), (n * 0.055, -0.125, -0.075), 0.040, 0.034) for n in (-1, 0, 1)]
    if barba:
        q += [("c", (n * 0.066, -0.030, 0.012), (n * 0.045, -0.098, 0.062), 0.019, 0.026) for n in (-1, 1)] + [("c", (n * 0.030, -0.092, 0.078), (n * 0.016, -0.110 - barba, 0.070), 0.027, 0.011) for n in (-1, 0, 1)]
        q += [("c", (0.004 * n, -0.047, 0.106), (n * 0.036, -0.066, 0.090), 0.010, 0.007) for n in (-1, 1)]
    return scultura.scolpisci(nome, q, 0.0072, 620, 1)


def tratti(s, cx, zo, zb, passo, k=1.0):
    """occhi, sopracciglia e labbra dipinti: macchie posate sul viso, che ne seguono la forma. Rende [(materiale, scultura)]."""
    v, f = s
    bv = BVHTree.FromPolygons([Vector(p) for p in v], f)
    out = []
    for mat, x, z, a, b, inc in ([(q, cx + n * passo, zo + dz, a, b, n * i) for n in (-1, 1) for q, dz, a, b, i in ((GE, 0.0, 0.0165, 0.0075, 0.0), (BU, 0.0, 0.0072, 0.0072, 0.0), (MA, 0.020, 0.020, 0.0032, -0.06))]
                                 + [(RO, cx, zb, 0.021, 0.0062, 0.0)]):
        g = []
        for j in range(9):                                             # l'ultimo punto è il centro
            t = math.pi * j / 4
            u, w = (k * a * math.cos(t), k * b * math.sin(t)) if j < 8 else (0.0, 0.0)
            q = Vector((x + u * math.cos(inc) - w * math.sin(inc), z + u * math.sin(inc) + w * math.cos(inc), 1.0))
            h = bv.ray_cast(q, Vector((0, 0, -1)))[0]
            g.append((q.x, q.y, (h.z if h else 0.0) + (0.0042 if mat == BU else 0.0028)))
        if max(p[2] for p in g) - min(p[2] for p in g) < 0.05:
            out.append((mat, (g + [g[8][:2] + (min(p[2] for p in g) - 0.012,)], [[i, (i + 1) % 8, 8] for i in range(8)] + [[(i + 1) % 8, i, 9] for i in range(8)])))
    return out


def grande(nome, chi, x, z, d, az, pelle=None):
    """i tre santi a grandezza vera: corpo di scultura._ritto senza testa, il viso di un passante e la chioma a parte."""
    R = scultura._ritto
    giu = lambda l: (l * 0.29, 0.97, 0.05)
    velo = [("u", (0.02, 1.572, -0.050), (0.132, 0.152, 0.130)), ("c", (-0.055, 1.465, -0.02), (0.095, 1.465, -0.02), 0.058, 0.058)] + [("c", (0.02 + l * 0.105, 1.55, -0.045), (0.02 + l * 0.165, 1.20, 0.02), 0.042, 0.055) for l in (-1, 1)]
    bimbo = [("u", (0.25, 1.21, 0.12), (0.085, 0.12, 0.08)), ("u", (0.25, 1.10, 0.13), (0.09, 0.07, 0.09)), ("c", (0.21, 1.10, 0.17), (0.17, 0.96, 0.25), 0.042, 0.028),
             ("c", (0.30, 1.10, 0.17), (0.29, 0.94, 0.25), 0.042, 0.028), ("c", (0.19, 1.27, 0.14), (0.09, 1.34, 0.15), 0.032, 0.024), ("c", (0.32, 1.27, 0.12), (0.37, 1.16, 0.20), 0.032, 0.024)]
    bimbo += scultura.viso(0.255, 1.40, 0.135, 0.078)
    chiavi = [("c", (-0.25, 1.10, 0.23), (-0.27, 1.44, 0.21), 0.015, 0.015), ("b", (-0.225, 1.40, 0.21), (0.045, 0.030, 0.012)), ("u", (-0.245, 1.06, 0.23), (0.045, 0.045, 0.015)),
              ("b", (0.27, 0.96, 0.17), (0.075, 0.115, 0.032))]
    mani, extra, m = {"immacolata": (((-0.02, 1.17, 0.215), (0.05, 1.17, 0.215)), velo, 1), "giuseppe": (((-0.275, 0.98, 0.195), (0.20, 1.02, 0.20)), bimbo, 1),
                      "pietro": (((-0.245, 1.14, 0.205), (0.23, 0.87, 0.18)), chiavi, -1)}[chi]
    corpo = scultura.scolpisci("bottega_" + chi, R((giu(-1), giu(1)), mani, [], extra, manto=m), 0.0098, 3700, 2)
    donna = chi == "immacolata"
    capo = testa("folla_donna_03" if donna else "folla_uomo_05" if chi == "giuseppe" else "folla_uomo_02", 0.232, 0, 9, 0, 1150)
    capelli = chioma("chioma_" + chi, 0 if donna else 0.10 if chi == "pietro" else 0.05, donna)
    a = math.radians(az)
    hx, hz, hd = 0.02, 1.548, 0.030
    dove_testa = (x + hx * math.cos(a) + hd * math.sin(a), z + hz, d + hd * math.cos(a) - hx * math.sin(a))
    if pelle:
        for s in (corpo,):
            metti(pelle, s, x, z, d, 1, az)
        for s in (capo, capelli):
            metti(pelle, s, *dove_testa, 1, az)
        return
    piani, regola = colori(m, GE, BL, lambda *q: BL, mani=[((0.015, 1.18, 0.225), 0.062)])
    metti(regola, tagliata(corpo, piani), x, z, d, 1, az)
    metti(PE, capo, *dove_testa, 1, az)
    for q, t in tratti(capo, 0.0, 0.004, -0.060, 0.031):
        metti(q, t, *dove_testa, 1, az)
    metti(MA, capelli, *dove_testa, 1, az)
    for k in range(12):                                                # le dodici stelle, su un cerchietto di fil di ferro
        t = 2 * math.pi * k / 12
        px, pz = 0.185 * math.cos(t), 0.185 * math.sin(t)
        q = lambda r: (dove_testa[0] + (px + r[0]) * math.cos(a) - 0.05 * math.sin(a), dove_testa[1] + 0.05 + pz + r[1], dove_testa[2] - 0.05 * math.cos(a) - (px + r[0]) * math.sin(a))
        g = [(0.024 * (1 if j % 2 == 0 else 0.42) * math.sin(math.pi * j / 5), 0.024 * (1 if j % 2 == 0 else 0.42) * math.cos(math.pi * j / 5)) for j in range(10)]
        u, w = [q(r) for r in g], q((0, 0))
        n = (0.012 * math.sin(a), 0.012 * math.cos(a))
        kit.add(OR, [P(*p) for p in u] + [P(w[0] + n[0], w[1], w[2] + n[1]), P(w[0] - n[0], w[1], w[2] - n[1])],
                [[j, (j + 1) % 10, 10] for j in range(10)] + [[(j + 1) % 10, j, 11] for j in range(10)])


PICCOLI = {}


def santino(chi, x, z, d, k, az, veste=None, mant=None, capelli=MA, tris=420, tinta=None):
    """santo piccolo dal catalogo di scultura.santi(): dipinto, o tutto di una tinta (carta, gesso)."""
    s = scultura.santi() and scultura.leggera("ritto_" + chi, tris)
    if tinta:
        metti(tinta, s, x, z, d, k, az)
        return
    m = -1 if chi in ("pietro", "mano_alzata") else 1
    donna = chi in ("immacolata", "orante")
    piani, regola = colori(m, veste, mant, viso_piccolo(mant if donna else capelli, chi == "immacolata"), semplice=tris < 300, mani=[((-0.26, 1.02, 0.2), 0.07), ((0.21, 0.98, 0.2), 0.06), ((0.02, 1.14, 0.21), 0.07)])
    if (chi, tris) not in PICCOLI:
        PICCOLI[chi, tris] = tagliata(s, piani)
    metti(regola, PICCOLI[chi, tris], x, z, d, k, az)
    if tris >= 640:
        for q, t in tratti(PICCOLI[chi, tris], 0.02, 1.543, 1.468, 0.042, 1.35):
            metti(q, t, x, z, d, k, az)


def fantoccio(x, z, d, az):
    """prima fase: anima di fil di ferro e paglia legata con lo spago, con testa e mani già pronte."""
    paglia = scultura.scolpisci("fantoccio", [
        ("t", (0, 0.10, 0), (0.01, 0.66, 0), 0.165, 0.150), ("u", (0.01, 0.80, 0), (0.135, 0.24, 0.115)), ("u", (0.01, 1.10, 0), (0.175, 0.22, 0.125)), ("u", (0.01, 1.27, -0.01), (0.195, 0.085, 0.100)),
        ("c", (-0.19, 1.25, 0), (-0.28, 0.99, 0.06), 0.060, 0.050), ("c", (0.21, 1.25, 0), (0.33, 1.03, 0.08), 0.060, 0.050), ("c", (-0.28, 0.99, 0.06), (-0.25, 1.05, 0.20), 0.050, 0.036),
        ("c", (0.33, 1.03, 0.08), (0.40, 1.28, 0.16), 0.050, 0.036)] +
        [("c", (0.172 * math.cos(t), 0.09, 0.172 * math.sin(t)), (0.12 * math.cos(t + 0.2), 0.80, 0.11 * math.sin(t + 0.2)), 0.024, 0.016) for t in (2 * math.pi * k / 13 for k in range(13))], 0.0115, 1150, 1)
    metti(PG, paglia, x, z, d, 1, az)
    with qui(x, d, -az):
        box(LG, -0.27, 0.27, z, z + 0.06, -0.20, 0.20)
        for h, r in ((0.24, 0.190), (0.47, 0.176), (0.66, 0.166), (0.93, 0.158), (1.15, 0.184)):      # lo spago
            lathe(CT, 0.01, 0, z + h, [(-0.010, r * 0.95), (-0.006, r + 0.006), (0.006, r + 0.006), (0.010, r * 0.95)], seg=14, squash=0.80 if h > 0.8 else 0.98)
        tube(FE, (0.01, z + 1.30, 0), (0.02, z + 1.47, 0.02), 0.011, seg=5)
        r = random.Random(3)
        for k in range(40):                                            # fili che scappano
            t, h = r.uniform(0, 6.28), r.choice((0.10, 0.12, 0.66, 0.70, 1.0, 1.2))
            q = 0.16 if h < 0.8 else 0.14
            p = (0.01 + q * math.cos(t), z + h, q * 0.85 * math.sin(t))
            tube(PG, p, (p[0] + 0.075 * math.cos(t), p[1] + r.uniform(-0.09, 0.06), p[2] + 0.075 * math.sin(t)), 0.0045, 0.002, 3)
        for a, b in (((-0.25, 1.05, 0.20), (-0.245, 1.115, 0.235)), ((0.40, 1.28, 0.16), (0.42, 1.365, 0.175))):
            s = scultura.scolpisci("mano_bottega", [("u", (0, 0.035, 0), (0.030, 0.045, 0.016))] + [("c", (-0.021 + 0.014 * j, 0.07, 0), (-0.028 + 0.019 * j, 0.135 - 0.008 * abs(j - 1.4), 0.012), 0.0085, 0.0065)
                                                                                         for j in range(4)] + [("c", (0.026, 0.02, 0.004), (0.058, 0.065, 0.016), 0.010, 0.0075)], 0.0045, 420, 1)
            metti(CG, s, a[0], z + a[1] - 0.01, a[2], 1.05, 0, 12)
        metti(CG, testa("folla_uomo_02", 0.225, 0, 4, 0, 800), 0.02, z + 1.545, 0.03)


# ---- muri e volta -------------------------------------------------------------------
def arco_giro(x, r, z0, zi, n=16):
    """contorno di un'apertura ad arco, in senso antiorario."""
    return [(x - r, z0), (x + r, z0)] + arc_pts(x, zi, r, r, 0, math.pi, n)


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def ovale(x, z, a, b, n=16):
    return arc_pts(x, z, a, b, 0, 2 * math.pi, n)[:-1]


VETR, FIN = 0.62, (1.15, 2.60)
FORI = [arco_giro(XA, RA, 0.03, ZA), arco_giro(XB, RB, VETR, ZA), rett(XC - WC, XC + WC, 0.03, HC), ovale(XC, 3.25, 0.34, 0.25), rett(XD - WD, XD + WD, *FIN)]


def facciata():
    ed = arco_giro(0.95, 0.31, 1.95, 2.55, 10)
    scultura.solido(MU, rett(-L, L, -0.35, 4.50), [(c, None) for c in FORI] + [(ed, F - 0.26)], FI + 0.02, F)
    scultura.solido(CA, rett(-XI, XI, PAV, 4.60), [(c, None) for c in [arco_giro(XA, RA, PAV + 0.002, ZA)] + FORI[1:2] + [rett(XC - WC, XC + WC, PAV + 0.002, HC)] + FORI[3:]], FI, FI + 0.02)
    # zoccolo di pietra dura, interrotto dalle porte
    for a, b in ((-L - 0.05, XA - RA - 0.20), (XA + RA + 0.20, XC - WC - 0.17), (XC + WC + 0.17, L + 0.05)):
        wedge(ZO, a, b, [(F - 0.1, -0.35), (F + 0.055, -0.35), (F + 0.055, 0.66), (F + 0.012, 0.72), (F - 0.1, 0.72)])
    # mostre lisce delle aperture
    for x, r, z0, t in ((XA, RA, -0.05, 0.20), (XB, RB, VETR, 0.17)):
        for s in (-1, 1):
            box(CO, min(x + s * r, x + s * (r + t)), max(x + s * r, x + s * (r + t)), z0, ZA, F - 0.05, F + 0.05)
            box(CO, min(x + s * (r - 0.02), x + s * (r + t + 0.05)), max(x + s * (r - 0.02), x + s * (r + t + 0.05)), ZA - 0.07, ZA + 0.05, F - 0.05, F + 0.085)
        kit.arch_band(CO, x, ZA + 0.05, r, r, t, F - 0.05, F + 0.05, 18)
        prism(CO, [(x - 0.09, ZA + r + 0.02), (x + 0.09, ZA + r + 0.02), (x + 0.12, ZA + r + t + 0.09), (x - 0.12, ZA + r + t + 0.09)], F - 0.04, F + 0.10)
    wedge(CO, XB - RB - 0.24, XB + RB + 0.24, [(F - 0.5, VETR - 0.13), (F + 0.11, VETR - 0.13), (F + 0.13, VETR - 0.03), (F + 0.10, VETR), (F - 0.5, VETR + 0.005)])
    for s in (-1, 1):
        box(CO, *sorted((XC + s * WC, XC + s * (WC + 0.17))), -0.05, HC, F - 0.05, F + 0.045)
        box(CO, *sorted((XD + s * WD, XD + s * (WD + 0.13))), FIN[0], FIN[1], F - 0.05, F + 0.04)
    box(CO, XC - WC - 0.17, XC + WC + 0.17, HC, HC + 0.24, F - 0.05, F + 0.055)
    wedge(CO, XC - WC - 0.27, XC + WC + 0.27, [(F - 0.05, HC + 0.24), (F + 0.06, HC + 0.24), (F + 0.16, HC + 0.33), (F + 0.16, HC + 0.37), (F - 0.05, HC + 0.41)])
    kit.arch_band(CO, XC, 3.25, 0.34, 0.25, 0.09, F - 0.05, F + 0.04, 20, 0, 2 * math.pi)
    box(CO, XD - WD - 0.13, XD + WD + 0.13, FIN[1], FIN[1] + 0.17, F - 0.05, F + 0.045)
    wedge(CO, XD - WD - 0.20, XD + WD + 0.20, [(F - 0.4, FIN[0] - 0.12), (F + 0.10, FIN[0] - 0.12), (F + 0.12, FIN[0] - 0.02), (F - 0.4, FIN[0])])
    # cornice, parapetto, doccioni
    wedge(CO, -L - 0.10, L + 0.10, [(F - 0.35, 4.45), (F + 0.03, 4.45), (F + 0.05, 4.55), (F + 0.12, 4.60), (F + 0.17, 4.71), (F + 0.17, 4.78), (F - 0.35, 4.80)])
    box(MU, -L, L, 4.45, ALTO - 0.07, F - 0.28, F)
    box(CO, -L - 0.03, L + 0.03, ALTO - 0.07, ALTO, F - 0.31, F + 0.03)
    for x in (-2.75, 4.05):
        wedge(CO, x - 0.10, x + 0.10, [(F - 0.1, 4.74), (F + 0.52, 4.68), (F + 0.52, 4.84), (F - 0.1, 4.92)])
        wedge(BU, x - 0.045, x + 0.045, [(F + 0.50, 4.75), (F + 0.525, 4.75), (F + 0.525, 4.846), (F + 0.45, 4.856)])
    # soglie
    slab(CO, [(XA - RA - 0.12, -F - 0.42), (XA + RA + 0.12, -F - 0.42), (XA + RA + 0.12, -FI + 0.02), (XA - RA - 0.12, -FI + 0.02)], -0.30, 0.075)
    slab(CO, [(XC - WC - 0.10, -F - 0.32), (XC + WC + 0.10, -F - 0.32), (XC + WC + 0.10, -FI + 0.02), (XC - WC - 0.10, -FI + 0.02)], -0.30, 0.075)


def dietro():
    fin = rett(2.45, 4.45, 2.30, 3.25)
    scultura.solido(IN, rett(-L, L, -0.45, ALTO - 0.07), [(fin, None)], DR, DI - 0.03)
    scultura.solido(CA, rett(-XI, XI, PAV, 4.60), [(fin, None)], DI - 0.03, DI)
    for s in (-1, 1):                                                  # fianchi: intonaco fuori, calce dentro
        box(IN, *sorted((s * L, s * (XI + 0.03))), -0.45, ALTO - 0.07, DR, F - 0.02)
        box(CA, *sorted((s * XI, s * (XI + 0.03))), PAV, 4.60, DI, FI)
        box(CO, *sorted((s * (L + 0.03), s * (L - 0.31))), ALTO - 0.07, ALTO, DR - 0.03, F - 0.31)
    box(CO, -L - 0.03, L + 0.03, ALTO - 0.07, ALTO, DR - 0.03, DR + 0.28)
    for x in (2.45, 3.45, 4.45):
        box(LV, x - 0.03, x + 0.03, 2.30, 3.25, DR + 0.16, DR + 0.21)
    for z in (2.30, 2.78, 3.25):
        box(LV, 2.45, 4.45, z - 0.03, z + 0.03, DR + 0.16, DR + 0.21)
    slab(CH, [(-L + 0.2, -F + 0.25), (L - 0.2, -F + 0.25), (L - 0.2, -DR - 0.2), (-L + 0.2, -DR - 0.2)], TETTO - 0.13, TETTO)
    slab(CH, [(-XI - 0.05, -FI - 0.02), (XI + 0.05, -FI - 0.02), (XI + 0.05, -DI + 0.05), (-XI - 0.05, -DI + 0.05)], -0.30, PAV)
    wedge(CO, -L - 0.04, L + 0.04, [(DR + 0.1, 4.52), (DR - 0.03, 4.52), (DR - 0.10, 4.66), (DR - 0.10, 4.72), (DR + 0.1, 4.74)])
    box(CO, -2.62, -1.38, -0.30, 2.42, DR - 0.05, DR + 0.05)           # la porta vecchia sull'orto, chiusa
    box(LV, -2.46, -1.54, 0.02, 2.26, DR - 0.075, DR - 0.03)
    for z0, z1 in ((0.18, 0.95), (1.10, 2.10)):
        for x in (-2.36, -1.94):
            box(LS, x, x + 0.30, z0, z1, DR - 0.09, DR - 0.05)
    tube(LA, (5.9, 4.55, DR - 0.07), (5.9, -0.1, DR - 0.07), 0.045, seg=7)
    # il camino del braciere e il tubo della stufa
    box(IN, -5.45, -4.85, TETTO - 0.05, 6.05, -4.95, -4.45)
    box(CO, -5.52, -4.78, 6.05, 6.13, -5.02, -4.38)
    for x in (-5.42, -4.98):
        box(IN, x, x + 0.10, 6.13, 6.35, -4.93, -4.47)
    wedge(TC, -5.55, -4.75, [(-5.06, 6.34), (-4.70, 6.52), (-4.34, 6.34), (-4.34, 6.38), (-4.70, 6.57), (-5.06, 6.38)])


def volta(x0, x1, d0, d1, zi, H=1.72, h=1.30, uc=0.90, vt=0.40, n=12):
    """volta a stella leccese: quattro spicchi che dai muri si stringono a punta verso il centro, e in mezzo la stella. Un solido chiuso, piatto sopra."""
    cx, cd, a, b, top = (x0 + x1) / 2, (d0 + d1) / 2, (x1 - x0) / 2, (d1 - d0) / 2, TETTO - 0.12
    vela = lambda u, v: zi + H * (1 - (u * u + v * v) / 2)
    s0 = vela(uc, 1.0) - zi
    muro = lambda u: zi + s0 + (h - s0) * math.sqrt(max(0.0, 1 - (u / uc) ** 2))
    us = [-uc * math.cos(math.pi * i / n) for i in range(n + 1)]
    piega = lambda u: vt + (1 - vt) * abs(u) / uc
    V, C, bordo, filo = [], [], [], []
    q = lambda u, v, z: P(cx + a * u, z, cd + b * v)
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
    kit.add(MU, *scultura._salda(V, C))
    lathe(CO, cx, cd, zi + H - 0.10, [(0.0, 0.05), (0.02, 0.12), (0.05, 0.15), (0.09, 0.24), (0.14, 0.26)], seg=16)        # il fiore in chiave


def arcone():
    """l'arco di pietra fra le due volte, coi pilastri."""
    with qui(XM, (FI + DI) / 2, 90):                                   # qui x corre in profondità
        a = (FI - DI) / 2
        for s in (-1, 1):
            box(CO, *sorted((s * a, s * (a - 0.34))), PAV, 2.55, -0.17, 0.17)
            box(CO, *sorted((s * a, s * (a - 0.40))), 2.50, 2.62, -0.22, 0.22)
            box(ZO, *sorted((s * a, s * (a - 0.37))), PAV, PAV + 0.22, -0.20, 0.20)
        r = a - 0.34
        g = [(r * math.cos(t), 2.62 + 1.42 * math.sin(t)) for t in (math.pi * i / 16 for i in range(17))]
        for (p, z), (q, w) in zip(g, g[1:]):
            prism(CO, [(p, z), (q, w), (q, TETTO - 0.13), (p, TETTO - 0.13)], -0.17, 0.17)
        for s in (-1, 1):
            box(CO, *sorted((s * a, s * r)), 2.62, TETTO - 0.13, -0.17, 0.17)


# ---- porte, vetrina, insegna, edicola ---------------------------------------------------
def anta(x, d, w, z1, gradi, mano):
    """anta a riquadri, coi cardini in (x, d)."""
    with qui(x, d, gradi):
        a, b = sorted((0.0, mano * w))
        box(LV, a, b, 0.10, z1, -0.022, 0.022)
        for z0, z2 in ((0.22, 0.78), (0.90, 1.38), (1.50, z1 - 0.12)):
            for s in (-1, 1):
                prism(LV, rett(a + 0.09, b - 0.09, z0, z2), s * 0.022, s * 0.040)
                box(LS, a + 0.13, b - 0.13, z0 + 0.04, z2 - 0.04, *sorted((s * 0.030, s * 0.050)))
        tube(OR, (mano * (w - 0.06), 1.12, -0.06), (mano * (w - 0.06), 1.12, 0.06), 0.022, seg=8)


def porte():
    d = FI + 0.24
    # portone: sopraluce fisso a raggi, due ante aperte verso dentro
    kit.arch_band(LV, XA, ZA, RA - 0.07, RA - 0.07, 0.08, d - 0.04, d + 0.04, 16)
    box(LV, XA - RA, XA + RA, ZA - 0.05, ZA + 0.05, d - 0.045, d + 0.045)
    for t in (0.2, 0.4, 0.6, 0.8):
        a = math.pi * t
        tube(LV, (XA + 0.26 * math.cos(a), ZA + 0.26 * math.sin(a), d), (XA + (RA - 0.05) * math.cos(a), ZA + (RA - 0.05) * math.sin(a), d), 0.018, seg=5)
    kit.arch_band(LV, XA, ZA, 0.24, 0.24, 0.045, d - 0.03, d + 0.03, 10)
    anta(XA - RA + 0.02, FI - 0.02, RA - 0.03, ZA - 0.06, 80, 1)
    anta(XA + RA - 0.02, FI - 0.02, RA - 0.03, ZA - 0.06, -80, -1)
    # porta piccola: un'anta sola
    box(LV, XC - WC, XC + WC, HC - 0.06, HC, d - 0.05, d + 0.05)
    anta(XC + WC - 0.02, FI - 0.02, 2 * WC - 0.05, HC - 0.07, -84, -1)
    for k in range(-3, 4):                                             # occhio ovale sopra la porta
        x = XC + 0.09 * k
        y = 0.25 * math.sqrt(max(0, 1 - (0.09 * k / 0.34) ** 2))
        tube(FE, (x, 3.25 - y - 0.02, d), (x, 3.25 + y + 0.02, d), 0.010, seg=5)
    # vetrina: telaio di legno a riquadri, col sopraluce
    z1 = ZA
    kit.arch_band(LV, XB, ZA, RB - 0.06, RB - 0.06, 0.07, d - 0.04, d + 0.04, 16)
    for z in (VETR + 0.035, z1):
        box(LV, XB - RB, XB + RB, z - 0.035, z + 0.035, d - 0.04, d + 0.04)
    for x in (XB - RB + 0.035, XB - RB / 3, XB + RB / 3, XB + RB - 0.035):
        box(LV, x - 0.03, x + 0.03, VETR, ZA + (0.86 if abs(x - XB) < 0.5 else 0.0), d - 0.032, d + 0.032)
    # finestra con l'inferriata a pancia
    w = WD
    for x in (XD - w + 0.035, XD, XD + w - 0.035):
        box(LV, x - 0.03, x + 0.03, *FIN, d - 0.03, d + 0.03)
    for z in (FIN[0] + 0.035, 2.05, FIN[1] - 0.035):
        box(LV, XD - w, XD + w, z - 0.03, z + 0.03, d - 0.03, d + 0.03)
    pancia = lambda z: F + 0.06 + 0.17 * max(0.0, math.sin(math.pi * min(1, (z - 1.05) / 0.95))) ** 1.3 if z < 2.0 else F + 0.06
    zz = [1.08, 1.18, 1.32, 1.50, 1.70, 1.88, 2.05, 2.66]
    for k in range(7):
        x = XD - w - 0.02 + k * (2 * w + 0.04) / 6
        for a, b in zip(zz, zz[1:]):
            tube(FE, (x, a, pancia(a)), (x, b, pancia(b)), 0.0105, seg=5)
    for z in (1.18, 1.60, 2.05, 2.55):
        tube(FE, (XD - w - 0.05, z, pancia(z)), (XD + w + 0.05, z, pancia(z)), 0.011, seg=5)
        for s in (-1, 1):
            tube(FE, (XD + s * (w + 0.05), z, F - 0.03), (XD + s * (w + 0.05), z, pancia(z)), 0.010, seg=5)


def insegna():
    x0, x1, z0, z1 = XB - 1.78, XB + 1.78, 3.62, 4.26
    box(IS, x0, x1, z0, z1, F + 0.02, F + 0.065)
    for a, b, c, e in ((x0 - 0.03, x1 + 0.03, z0 - 0.03, z0 + 0.03), (x0 - 0.03, x1 + 0.03, z1 - 0.03, z1 + 0.03), (x0 - 0.03, x0 + 0.03, z0, z1), (x1 - 0.03, x1 + 0.03, z0, z1)):
        box(OR, a, b, c, e, F + 0.02, F + 0.085)
    kit.inscription("CARTAPESTA", x0 + 0.42, x1 - 0.42, 4.00, 0.25, F + 0.073, LT, 2)
    kit.inscription("SANTI  ·  PUPI  ·  RESTAURI", x0 + 0.62, x1 - 0.62, 3.73, 0.105, F + 0.073, LT, 1)
    for s in (-1, 1):                                                  # una testina d'angelo per lato
        scultura.santi()
        metti(lambda x, z, d: PE if abs(x) < 0.13 and d > 0.05 and z < 0.075 else MA if abs(x) < 0.16 and z > 0.0 and d > 0.03 else OR, scultura.leggera("testina", 480),
              XB + s * 1.57, 3.96, F + 0.075, 0.42)
    # l'insegna a bandiera: ferro battuto e un angelo di cartapesta che si vede dal fondo della via
    x, z = -6.35, 3.55
    with qui(x, F, -90):
        tube(FE, (-0.02, z, 0), (0.98, z, 0), 0.016, seg=6)
        tube(FE, (0.0, z - 0.42, 0), (0.62, z - 0.02, 0), 0.012, seg=6)
        kit.spiral(FE, 0.20, z - 0.10, 0.085, -0.009, 0.009, 1, 1.3, 0.022)
        box(FE, -0.02, 0.02, z - 0.50, z + 0.12, -0.04, 0.04)
        for a in (0.45, 0.90):
            tube(FE, (a, z, 0), (a, z - 0.12, 0), 0.007, seg=4)
        prism(IS, ovale(0.675, z - 0.44, 0.36, 0.33, 22), -0.020, 0.020)
        kit.arch_band(OR, 0.675, z - 0.44, 0.335, 0.305, 0.035, -0.028, 0.028, 22, 0, 2 * math.pi)
        for s in (0, 180):
            metti(lambda x, z, d: PE if abs(x) < 0.13 and d > 0.05 and z < 0.075 else MA if abs(x) < 0.16 and z > 0.0 and d > 0.03 else OR, scultura.leggera("testina", 480),
                  0.675, z - 0.45, 0.022 if s == 0 else -0.022, 0.60, s)


def edicola():
    """nicchia votiva fra vetrina e porta, con la Madonna di cartapesta e il lumino."""
    x = 0.95
    kit.arch_band(CO, x, 2.55, 0.31, 0.31, 0.085, F - 0.03, F + 0.045, 14)
    for s in (-1, 1):
        box(CO, *sorted((x + s * 0.31, x + s * 0.395)), 1.95, 2.55, F - 0.03, F + 0.045)
    wedge(CO, x - 0.46, x + 0.46, [(F - 0.03, 1.80), (F + 0.05, 1.80), (F + 0.16, 1.91), (F + 0.16, 1.95), (F - 0.03, 1.955)])
    prism(CO, [(x - 0.17, 1.80), (x + 0.17, 1.80), (x, 1.60)], F - 0.03, F + 0.07)
    wedge(CO, x - 0.44, x + 0.44, [(F - 0.03, 2.96), (F + 0.06, 2.96), (F + 0.12, 3.02), (F - 0.03, 3.06)])
    santino("immacolata", x, 1.955, F - 0.12, 0.44, 0, RO, BL, tris=640)
    for s in (-1, 1):
        lathe(TC, x + s * 0.24, F + 0.06, 1.95, [(0, 0.026), (0.07, 0.034)], seg=8)
        for k in range(5):
            t = 1.256 * k
            kit.ball(RO if (k + s) % 2 else GE, x + s * 0.24 + 0.022 * math.cos(t), 2.065 + 0.012 * (k % 2), F + 0.06 + 0.022 * math.sin(t), 0.018, 5)
    cyl(RO, x, F + 0.09, 1.95, 2.02, 0.022, seg=8)


# ---- dentro --------------------------------------------------------------------------------
def gamba(mat, x, d, z0, z1, r=0.035):
    box(mat, x - r, x + r, z0, z1, d - r, d + r)


def forma(x, z, d, w, h, az, seme):
    """forma di gesso per premere la carta: un blocco sbozzato col cavo di un viso."""
    with qui(x, d, -az):
        g = [(-w, 0), (w, 0), (w * 0.94, h * 0.72), (w * 0.62, h), (-w * 0.60, h), (-w * 0.95, h * 0.70)]
        g = [(a, z + b) for a, b in g]
        scultura.solido(GE, g, [(ovale(0, z + h * 0.52, w * 0.56, h * 0.34, 9), 0.0)], -0.07, 0.05)
        disc(CT, 0, z + h * 0.50, w * 0.34, -0.001, 0.022, 7)
        box(CT, -w * 0.09, w * 0.09, z + h * 0.42, z + h * 0.62, 0.0, 0.035)


def barattolo(mat, dentro, x, z, d, r, h, pennelli=0, seme=0):
    lathe(mat, x, d, z, [(0, r * 0.94), (0.004, r), (h, r), (h, r * 0.90), (h - 0.012, r * 0.88)], seg=10)
    disc_z(dentro, x, z + h - 0.011, d, r * 0.89)
    q = random.Random(seme)
    for k in range(pennelli):
        t, l = 6.283 * k / pennelli + q.uniform(0, 0.6), q.uniform(0.13, 0.20)
        a, b = (x + r * 0.4 * math.cos(t), z + h * 0.3, d + r * 0.4 * math.sin(t)), (x + r * 1.15 * math.cos(t), z + h * 0.3 + l, d + r * 1.15 * math.sin(t))
        tube(LG, a, b, 0.0055, seg=4)
        c = tuple(j + 0.17 * (j - i) for i, j in zip(a, b))
        tube(q.choice((MA, CT, RO, BL)), b, c, 0.010, 0.004, 5)


def disc_z(mat, x, z, d, r, n=10, sp=0.006):
    slab(mat, [(x + r * math.cos(2 * math.pi * i / n), -d + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z - sp, z)


def bancone():
    """il banco lungo in fondo, con le mensole delle teste e delle forme."""
    x0, x1, d0, d1, z = -6.10, -1.55, DI + 0.02, DI + 0.80, 0.98
    box(LG, x0, x1, z - 0.06, z, d0, d1)
    box(LS, x0 + 0.10, x1 - 0.10, z - 0.19, z - 0.06, d1 - 0.12, d1 - 0.09)
    for k in range(5):
        x = x0 + 0.10 + (x1 - x0 - 0.20) * k / 4
        for d in (d0 + 0.08, d1 - 0.09):
            gamba(LG, x, d, PAV, z - 0.06, 0.04)
    box(LG, x0 + 0.08, x1 - 0.08, 0.34, 0.38, d0 + 0.04, d1 - 0.12)
    # sotto: ceste di carta, secchi di colla, forme grosse
    for k, x in enumerate((-5.60, -4.55, -3.45, -2.35)):
        if k % 2:
            lathe(LA, x, d1 - 0.38, 0.38, [(0, 0.105), (0.24, 0.145), (0.245, 0.150), (0.24, 0.128)], seg=12)
            disc_z(CT, x, 0.585, d1 - 0.38, 0.13)
            for j in range(3):
                forma(x + 0.34 + 0.02 * j, 0.38, d1 - 0.40 - 0.10 * j, 0.13, 0.30, 8, j)
        else:
            lathe(PG, x, d1 - 0.36, 0.38, [(0, 0.17), (0.10, 0.21), (0.24, 0.235), (0.25, 0.245), (0.26, 0.21)], seg=12)
            for j in range(7):
                t = 2.4 * j
                with qui(x + 0.09 * math.cos(t), d1 - 0.36 + 0.09 * math.sin(t), 40 * j):
                    wedge(CT, -0.09, 0.09, [(-0.07, 0.60 + 0.012 * j), (0.07, 0.62 + 0.012 * j), (0.07, 0.626 + 0.012 * j), (-0.07, 0.606 + 0.012 * j)])
    # sopra
    fogli = random.Random(8)
    for k in range(5):
        with qui(-5.55 + fogli.uniform(-0.03, 0.03), d1 - 0.33 + fogli.uniform(-0.02, 0.02), fogli.uniform(-14, 14)):
            box(CT if k % 2 else CG, -0.24, 0.24, z + 0.012 * k, z + 0.012 * k + 0.010, -0.17, 0.17)
    lathe(LA, -4.88, d1 - 0.30, z, [(0, 0.13), (0.02, 0.15), (0.17, 0.155), (0.18, 0.165), (0.17, 0.14)], seg=14)          # la pentola della colla
    disc_z(CT, -4.88, z + 0.155, d1 - 0.30, 0.145)
    tube(LG, (-4.83, z + 0.10, d1 - 0.34), (-4.62, z + 0.42, d1 - 0.20), 0.011, seg=5)
    teste = testa("folla_uomo_05", 0.225, 0, 0, 0, 380), testa("folla_uomo_02", 0.225, 0, 0, 0, 520), testa("folla_uomo_02", 0.225, 0, 0, 0, 300)
    for k, (x, m, t, g) in enumerate(((-4.20, GE, 0, 14), (-3.86, CG, 1, -20), (-3.52, PE, 2, 6), (-3.18, GE, 1, 24))):    # teste sul loro stecco
        box(LG, x - 0.055, x + 0.055, z, z + 0.035, d1 - 0.40, d1 - 0.29)
        tube(LG, (x, z + 0.03, d1 - 0.345), (x, z + 0.20, d1 - 0.345), 0.012, seg=5)
        metti(m, teste[t], x, z + 0.285, d1 - 0.345, 0.92, g)
    for k, x in enumerate((-2.88, -2.70, -2.55, -2.42)):
        barattolo((LA, TC, GE, LA)[k], (RO, BL, OR, VE)[k], x, z, d1 - 0.22 - 0.09 * (k % 2), 0.055, 0.11, (3, 5, 0, 4)[k], k)
    santino("giuseppe", -2.02, z, d1 - 0.36, 0.30, -14, VE, OR, tris=440)
    mano = scultura.leggera("mano_bottega", 160)
    for k in range(6):                                                 # mani in fila ad asciugare
        x = -4.35 + 0.17 * k
        box(LG, x - 0.03, x + 0.03, z, z + 0.02, d1 - 0.17, d1 - 0.11)
        metti((CG, GE, PE)[k % 3], mano, x, z + 0.015, d1 - 0.14, 1.0, 30 * (-1) ** k)
    # mensole
    ln = [("t", 0), ("f", 0), ("t", 1), ("s", "pietro"), ("f", 1), ("t", 2), ("s", "palma"), ("f", 2), ("s", "orante"), ("t", 0), ("f", 3), ("t", 1), ("s", "giuseppe"), ("f", 4), ("s", "mano_alzata"), ("t", 2),
          ("f", 5), ("s", "immacolata"), ("f", 6), ("t", 0), ("s", "soldato")]
    for j, h in enumerate((1.52, 1.98)):
        box(LG, x0 + 0.05, x1 + 0.02, h - 0.035, h, DI, DI + 0.30)
        for x in (x0 + 0.25, -4.55, -3.05, x1 - 0.2):
            prism_lato(LS, x, [(DI, h - 0.24), (DI + 0.24, h - 0.035), (DI, h - 0.035)])
        for k in range(11):
            t, q = ln[(k + 11 * j) % len(ln)]
            x = x0 + 0.27 + 0.40 * k
            m = (GE, CG, GE, CG, CT)[(k * 3 + j) % 5]
            if t == "t":
                metti(m, teste[q], x, h + 0.105, DI + 0.15, 0.90, RND.uniform(-25, 25))
            elif t == "f":
                forma(x, h, DI + 0.15, 0.115, RND.uniform(0.24, 0.31), RND.uniform(-12, 12), k)
            else:
                santino(q, x, h, DI + 0.15, RND.uniform(0.19, 0.225), RND.uniform(-16, 16), tris=260, tinta=m)


def prism_lato(mat, x, profilo, sp=0.02):
    wedge(mat, x - sp, x + sp, profilo)


def fasi():
    """le quattro fasi in fila su una pedana: paglia, carta incollata, gesso, colore."""
    d, z = DI + 0.62, PAV + 0.14
    box(LG, 1.35, 5.62, PAV, z, DI + 0.08, DI + 1.12)
    box(LS, 1.33, 5.64, z - 0.03, z + 0.01, DI + 1.10, DI + 1.14)
    fantoccio(1.92, z, d, 8)
    grande("carta", "giuseppe", 2.98, z, d, 4, CG)
    grande("gesso", "pietro", 4.02, z, d, -4, GE)
    grande("colore", "immacolata", 5.06, z, d, -10)
    for k, x in enumerate((1.92, 2.98, 4.02, 5.06)):                   # i cartellini scritti a mano
        with qui(x, DI + 1.15, 0):
            wedge(CT, -0.15, 0.15, [(0.0, PAV + 0.02), (0.006, PAV + 0.02), (0.006, PAV + 0.125), (0.0, PAV + 0.125)])
            kit.inscription(("paglia", "carta", "gesso", "colore")[k], -0.11, 0.11, PAV + 0.072, 0.052, 0.009, LS, 1)


def trespolo():
    """il pezzo su cui si lavora: un San Giuseppe a metà del colore, sul trespolo che gira, con lo sgabello e il braciere dei ferri."""
    x, d = -2.55, -2.85
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.4
        tube(LS, (x + 0.05 * math.cos(t), 0.78, d + 0.05 * math.sin(t)), (x + 0.27 * math.cos(t), PAV, d + 0.27 * math.sin(t)), 0.022, seg=6)
    tube(LS, (x, 0.55, d), (x, 0.88, d), 0.035, seg=8)
    disc_z(LG, x, 0.92, d, 0.24, 16, 0.045)
    piani, regola = colori(-1, VE, RO, lambda x, z, d: PE if (d > 0.075 and z < 1.62) or z < 1.44 else MA, mani=[((-0.33, 1.38, 0.17), 0.07), ((0.30, 0.98, 0.21), 0.06)])
    s = tagliata((scultura.santi() and scultura.leggera("ritto_mano_alzata", 1150)), piani + [((0, 0.86, 0), (0.12, 1, 0))])
    metti(lambda x, z, d: regola(x, z, d) if 0.12 * x + z > 0.86 else GE, s, x, 0.92, d, 0.52, 28)
    for q, t in tratti(s, 0.02, 1.543, 1.468, 0.042, 1.35):
        metti(q, t, x, 0.92, d, 0.52, 28)
    # sgabello con la tavolozza e i colori
    x, d = -3.35, -2.55
    disc_z(LG, x, 0.60, d, 0.17, 14, 0.035)
    for k in range(4):
        t = math.pi * (k / 2 + 0.25)
        tube(LG, (x + 0.10 * math.cos(t), 0.57, d + 0.10 * math.sin(t)), (x + 0.17 * math.cos(t), PAV, d + 0.17 * math.sin(t)), 0.015, seg=5)
    disc_z(LS, x - 0.02, 0.612, d, 0.125, 12, 0.012)
    for k, m in enumerate((RO, BL, OR, GE, VE)):
        disc_z(m, x - 0.02 + 0.08 * math.cos(1.2 * k), 0.618, d + 0.08 * math.sin(1.2 * k), 0.020, 7)
    # braciere coi ferri per focheggiare: si arroventano e fissano le pieghe della veste
    x, d = -0.95, -3.95
    for k in range(3):
        t = 2 * math.pi * k / 3
        tube(FE, (x + 0.15 * math.cos(t), 0.50, d + 0.15 * math.sin(t)), (x + 0.22 * math.cos(t), PAV, d + 0.22 * math.sin(t)), 0.013, seg=5)
    lathe(FE, x, d, 0.46, [(0, 0.10), (0.05, 0.20), (0.13, 0.245), (0.14, 0.27), (0.13, 0.22)], seg=16)
    disc_z(BU, x, 0.575, d, 0.225, 14)
    q = random.Random(5)
    for k in range(13):
        t, r = 2.4 * k, 0.18 * math.sqrt(k / 13)
        kit.ball((BU, RO, BU, OR)[k % 4], x + r * math.cos(t), 0.585, d + r * math.sin(t), q.uniform(0.028, 0.042), 5)
    for k in range(4):
        t = 0.5 + 0.42 * k
        a, b = (x + 0.08 * math.cos(t), 0.61, d + 0.08 * math.sin(t)), (x + 0.44 * math.cos(t), 0.70, d + 0.44 * math.sin(t))
        c = tuple(j + 0.32 * (j - i) for i, j in zip(a, b))
        tube(FE, a, b, 0.008, seg=5)
        tube(LG, b, c, 0.016, seg=6)


def vetrina():
    """il palchetto dietro la vetrina, coi santi finiti, gli angeli e i pupi del presepe."""
    x0, x1 = XB - RB - 0.12, XB + RB + 0.12
    box(LS, x0, x1, PAV, VETR - 0.03, FI - 0.72, FI)
    box(RO, x0, x1, VETR - 0.03, VETR, FI - 0.72, FI + 0.02)
    box(LS, x0 + 0.05, x1 - 0.05, VETR, VETR + 0.24, FI - 0.70, FI - 0.40)
    box(RO, x0 + 0.05, x1 - 0.05, VETR + 0.24, VETR + 0.25, FI - 0.70, FI - 0.39)
    z, d = VETR + 0.25, FI - 0.55
    santino("pietro", XB - 0.63, z, d, 0.43, 10, BL, OR, GE, tris=800)
    santino("immacolata", XB, z, d, 0.50, 0, GE, BL, tris=1000)
    santino("giuseppe", XB + 0.63, z, d, 0.43, -12, VE, OR, tris=800)
    for k, (c, v, m) in enumerate((("giuseppe", MA, VE), ("orante", GE, RO), ("soldato", LG, MA), ("orante", BL, OR), ("mano_alzata", VE, LG), ("orante", RO, BL), ("soldato", BL, MA))):
        santino(c, XB - 0.78 + 0.26 * k, VETR, FI - 0.20 + 0.05 * (k % 2), 0.150, 15 - 5 * k, v, m, tris=230)
    putto(XB, 2.16, FI - 0.42, 0.34, 0)


def putto(x, z, d, k, az, filo=True, tinta=None):
    regola = tinta or (lambda x, z, d: OR if d < -0.055 or (x > 0.19 and z < 0.45 and d > 0.03) else MA if z > 0.80 or (z > 0.70 and d < 0.03) else PE)
    metti(regola, scultura.santi() and scultura.leggera("putto_ala", 640), x, z, d, k, az)
    if filo:
        tube(FE, (x, z + 0.55 * k, d - 0.05 * k), (x, min(4.2, z + 1.8), d - 0.05 * k), 0.004, seg=3)


def pareti():
    """la fascia dipinta a olio fino a un metro e venti, coi quadretti e l'attrezzatura appesa."""
    z = PAV + 1.12
    for a, b in ((-XI, -4.1), (-4.1, XM - 0.2), (XM + 0.2, XI)):
        box(FA, a, b, PAV, z, DI, DI + 0.006)
        box(LS, a, b, z, z + 0.018, DI, DI + 0.009)
    for a, b in ((-XI, XA - RA), (XA + RA, XB - RB), (XB + RB, XC - WC), (XC + WC, XI)):
        box(FA, a, b, PAV, z, FI - 0.006, FI)
        box(LS, a, b, z, z + 0.018, FI - 0.009, FI)
    box(FA, XB - RB, XB + RB, PAV, VETR, FI - 0.006, FI)
    for s in (-1, 1):
        box(FA, *sorted((s * XI, s * (XI - 0.006))), PAV, z, DI, FI)
        box(LS, *sorted((s * XI, s * (XI - 0.009))), z, z + 0.018, DI, FI)
    for x, h, w, a, m in ((-0.62, 1.86, 0.15, 0.20, 0), (-0.16, 1.93, 0.20, 0.27, 1), (0.34, 1.84, 0.14, 0.18, 2)):       # santini incorniciati
        box(LS, x - w, x + w, h - a, h + a, DI, DI + 0.022)
        box(CT, x - w + 0.025, x + w - 0.025, h - a + 0.025, h + a - 0.025, DI + 0.018, DI + 0.026)
        metti(None or (BL, RO, VE)[m], ([(p * 0.9, q, 0.0) for p, q in ((-0.055, -0.12), (0.055, -0.12), (0.04, 0.02), (0.02, 0.05), (-0.02, 0.05), (-0.04, 0.02))], [[0, 1, 2, 3, 4, 5]]), x, h, DI + 0.029, w / 0.17)
        disc(OR, x, h + 0.078 * w / 0.17, 0.040 * w / 0.17, DI + 0.026, DI + 0.029, 10)
        disc(PE, x, h + 0.075 * w / 0.17, 0.025 * w / 0.17, DI + 0.026, DI + 0.032, 8)
    box(LS, -0.17, -0.11, 2.48, 2.98, DI, DI + 0.030)                  # il crocifisso
    box(LS, -0.30, 0.02, 2.78, 2.84, DI, DI + 0.030)
    # rastrelliera delle spatole fra portone e vetrina
    a, b = XA + RA + 0.14, XB - RB - 0.12
    box(LG, a, b, 1.66, 1.73, FI - 0.025, FI)
    for k in range(7):
        x = a + 0.07 + (b - a - 0.14) * k / 6
        tube(LG, (x, 1.70, FI - 0.045), (x, 1.53 - 0.02 * (k % 3), FI - 0.045), 0.011, seg=5)
        tube(LA if k % 2 else FE, (x, 1.53 - 0.02 * (k % 3), FI - 0.045), (x, 1.40 - 0.03 * (k % 2), FI - 0.045), 0.008, 0.013, 5)


def lampada(x, z, d, alto):
    tube(BU, (x, z + 0.18, d), (x, alto, d), 0.008, seg=4)
    lathe(VE, x, d, z, [(0.0, 0.235), (0.015, 0.225), (0.08, 0.13), (0.15, 0.055), (0.19, 0.03)], seg=16)
    lathe(CT, x, d, z - 0.03, [(0, 0.02), (0.02, 0.045), (0.05, 0.05), (0.09, 0.03)], seg=8)


def angoli():
    """paglia, fil di ferro, scaffale delle forme grandi, tavolo dei pupi, fogli stesi, ritagli per terra."""
    r = random.Random(12)
    # balle e covoni di paglia lungo il muro di destra
    for x, d, z, a in ((5.93, -1.55, PAV, 4), (5.95, -2.45, PAV, -5), (5.92, -2.05, PAV + 0.42, 7)):
        with qui(x, d, a + 90):
            box(PG, -0.40, 0.40, z, z + 0.41, -0.26, 0.26)
            for s in (-0.17, 0.17):
                box(CT, s - 0.008, s + 0.008, z - 0.004, z + 0.418, -0.267, 0.267)
            for k in range(22):
                p = (r.uniform(-0.4, 0.4), z + r.uniform(0.05, 0.42), r.choice((-0.26, 0.26)))
                tube(PG, p, (p[0] + r.uniform(-0.08, 0.08), p[1] + r.uniform(-0.05, 0.04), p[2] * 1.22), 0.004, 0.002, 3)
    with qui(XI, 0, 90):                                               # rotoli di fil di ferro ai chiodi (qui x = -d)
        for x, z, q in ((1.35, 1.92, 0.17), (1.80, 2.05, 0.21), (2.30, 1.90, 0.15)):
            kit.arch_band((FE, LA)[int(q > 0.2)], x, z - q, q, q, 0.030, -0.05, -0.022, 14, 0, 2 * math.pi)
            tube(FE, (x, z - 0.01, 0.0), (x, z + 0.01, -0.07), 0.008, seg=4)
        for k in range(4):                                             # fogli di carta incollata stesi ad asciugare
            x = 3.15 + 0.36 * k
            wedge((CT, CG, CT, CG)[k], x - 0.15, x + 0.15, [(-0.20, 2.02), (-0.196, 2.02), (-0.17 - 0.02 * (k % 2), 1.50), (-0.174 - 0.02 * (k % 2), 1.50)])
            for s in (-0.11, 0.11):
                box(LG, x + s - 0.008, x + s + 0.008, 1.985, 2.06, -0.215, -0.183)
        tube(CT, (2.85, 2.035, -0.198), (4.55, 2.035, -0.198), 0.005, seg=4)
        for x in (2.85, 4.55):
            tube(FE, (x, 2.035, 0.0), (x, 2.035, -0.205), 0.007, seg=4)
    # scaffale delle forme grandi, a sinistra
    with qui(-XI, 0, -90):                                             # qui x = d
        a, b = -4.05, -1.75
        for x in (a, (a + b) / 2, b):
            box(LS, x - 0.03, x + 0.03, PAV, 2.20, -0.40, -0.02)
        for j, z in enumerate((0.30, 0.86, 1.40, 1.92)):
            box(LS, a, b, z - 0.035, z, -0.40, -0.01)
    for j, z in enumerate((0.30, 0.86, 1.40)):
        for k in range(5):
            dd = -3.82 + 0.46 * k + 0.02 * j
            if (k + j) % 4 == 3:
                santino(("orante", "pietro", "palma")[j], -XI + 0.20, z, dd, 0.26, 90, tris=260, tinta=(CG, GE, CG)[j])
            else:
                forma(-XI + 0.19, z, dd, 0.17, r.uniform(0.33, 0.45), 90 + r.uniform(-9, 9), k)
    for k in range(3):
        with qui(-XI + 0.20, -3.6 + 0.70 * k, 90 + r.uniform(-6, 6)):
            for j in range(3):
                box((CT, CG, CT)[j], -0.24, 0.24, 1.925 + 0.045 * j, 1.965 + 0.045 * j, -0.15, 0.15)
    # tavolo dei pupi sotto la finestra
    x0, x1, d0, d1, z = 4.35, 5.85, FI - 0.62, FI - 0.06, 0.88
    box(LG, x0, x1, z - 0.045, z, d0, d1)
    for x in (x0 + 0.06, x1 - 0.06):
        for d in (d0 + 0.06, d1 - 0.06):
            gamba(LG, x, d, PAV, z - 0.045, 0.028)
    box(LS, x0 + 0.06, x1 - 0.06, z - 0.12, z - 0.045, d0 + 0.045, d0 + 0.07)
    nomi = (("orante", RO, BL), ("soldato", BL, MA), ("giuseppe", MA, OR), ("orante", VE, CT), ("palma", OR, RO), ("soldato", RO, MA), ("mano_alzata", CT, VE), ("orante", BL, GE))
    for k, (c, v, m) in enumerate(nomi):
        santino(c, x0 + 0.16 + 0.17 * k, z, d0 + 0.13 + 0.20 * (k % 2), 0.155, 180 + r.uniform(-25, 25), v, m, tris=230)
    # ritagli e fili di paglia per terra
    for k in range(46):
        x, d = r.uniform(-5.6, 5.4), r.uniform(-4.0, -1.0)
        with qui(x, d, r.uniform(0, 180)):
            if k % 3:
                w = r.uniform(0.025, 0.06)
                box((CT, CG)[k % 2], -w, w, PAV, PAV + 0.006, -w * 0.7, w * 0.7)
            else:
                box(PG, -0.09, 0.09, PAV, PAV + 0.008, -0.004, 0.004)
    lampada(-2.65, 3.02, -2.55, 4.45)
    lampada(3.75, 3.02, -2.45, 4.45)
    putto(-4.35, 2.95, -2.35, 0.62, 25)
    putto(-0.65, 3.02, -1.75, 0.55, -35, tinta=CG)
    putto(2.35, 2.92, -2.15, 0.60, -15)


# ---- lo spiazzo ---------------------------------------------------------------------------------
def fuori():
    """cavalletti con le statue di carta ad asciugare al sole, la sedia e la paglia accanto al portone."""
    x0, x1, d, z = 4.15, 6.75, 1.95, 0.80
    box(LG, x0, x1, z - 0.04, z, d - 0.31, d - 0.01)
    box(LG, x0 + 0.05, x1 - 0.06, z - 0.04, z, d + 0.01, d + 0.30)
    for x in (x0 + 0.40, x1 - 0.40):
        box(LS, x - 0.035, x + 0.035, z - 0.11, z - 0.04, d - 0.36, d + 0.36)
        for s in (-1, 1):
            for t in (-1, 1):
                tube(LS, (x, z - 0.08, d + s * 0.26), (x + t * 0.13, -0.14, d + s * 0.36), 0.024, seg=5)
    for k, (c, g) in enumerate((("pietro", 8), ("palma", -14), ("orante", 20), ("giuseppe", -6), ("mano_alzata", 12), ("immacolata", -18))):
        santino(c, x0 + 0.24 + 0.42 * k, z, d + 0.03 * (-1) ** k, (0.36, 0.41, 0.34, 0.39, 0.37, 0.42)[k], g, tris=420, tinta=(CG, CG, CT, CG, GE, CG)[k])
    # sedia impagliata
    x, d = -6.30, 1.02
    with qui(x, d, 14):
        for a in (-0.18, 0.18):
            gamba(LG, a, 0.17, -0.04, 0.45, 0.017)
            gamba(LG, a, -0.17, -0.04, 0.92, 0.017)
        for z in (0.20, 0.62, 0.76, 0.88):
            box(LG, -0.18, 0.18, z - 0.02, z + 0.02, -0.182, -0.160)
        for z in (0.16, 0.27):
            box(LG, -0.18, 0.18, z - 0.010, z + 0.010, 0.16, 0.18)
            for a in (-0.18, 0.18):
                box(LG, a - 0.010, a + 0.010, z + 0.02, z + 0.04, -0.17, 0.17)
        box(PG, -0.205, 0.205, 0.44, 0.475, -0.195, 0.195)
        metti(CG, testa("folla_uomo_05", 0.225, 0, 0, 0, 620), 0.02, 0.475 + 0.10, 0.0, 0.92, -10)


def urti():
    """collisioni semplici: muri coi vani delle porte, pavimento, terrazza e i mobili."""
    b = lambda *q: box(MU, *q)
    for x0, x1 in ((-L - 0.05, XA - RA), (XA + RA, XC - WC), (XC + WC, L + 0.05)):
        b(x0, x1, -0.35, ALTO, FI, F + 0.05)
    b(XA - RA, XA + RA, ZA + 0.95, ALTO, FI, F)
    b(XC - WC, XC + WC, HC, ALTO, FI, F)
    b(-L, L, -0.45, ALTO, DR, DI)
    for s in (-1, 1):
        b(*sorted((s * L, s * XI)), -0.45, ALTO, DI, FI)
    b(-XI, XI, -0.35, PAV, DI, FI)
    b(-XI, XI, 4.40, TETTO, DI, FI)
    b(XA - RA, XA + RA, -0.3, 0.075, FI, F + 0.42)
    b(XC - WC, XC + WC, -0.3, 0.075, FI, F + 0.32)
    b(-5.45, -4.85, TETTO, 6.45, -4.95, -4.45)
    for d0, d1 in ((DI, DI + 0.34), (FI - 0.34, FI)):
        b(XM - 0.17, XM + 0.17, PAV, 4.40, d0, d1)
    b(-6.10, -1.55, PAV, 0.98, DI, DI + 0.80)
    b(1.35, 5.62, PAV, 1.95, DI, DI + 1.10)
    b(XB - RB - 0.12, XB + RB + 0.12, PAV, 1.50, FI - 0.72, FI)
    b(-XI, -XI + 0.40, PAV, 2.05, -4.05, -1.75)
    b(4.35, 5.85, PAV, 0.88, FI - 0.62, FI)
    b(5.62, XI, PAV, 0.55, -2.90, -1.10)
    b(4.15, 6.75, -0.3, 0.80, 1.60, 2.30)
    for x, d, r, h in ((-2.55, -2.85, 0.24, 1.75), (-3.35, -2.55, 0.17, 0.60), (-0.95, -3.95, 0.26, 0.62), (-6.30, 1.02, 0.20, 0.60)):
        b(x - r, x + r, -0.1, h, d - r, d + r)


def texture():
    r = lambda v, p=0.006, n=64: ("rumore", n, v, p)
    return scultura.pietre_texture(FILE, 31, {
        MU: ("conci", 256, 8, 4, 0.060, 0.80, 0.075, 0.02), CO: ("rumore", 128, 0.070, 0.010), ZO: ("conci", 128, 4, 2, 0.08, 0.72, 0.10), IN: ("colature", 128, 0.075, (0.70, 0.63, 0.51)),
        CA: ("rumore", 128, 0.030, 0.0004), CH: ("conci", 128, 4, 3, 0.09, 0.68, 0.10), LG: ("colature", 64, 0.30, (0.40, 0.28, 0.17)), LS: ("colature", 64, 0.30, (0.22, 0.15, 0.10)),
        LV: ("colature", 64, 0.30, (0.42, 0.48, 0.42)), FE: r(.12), PG: ("colature", 64, 0.45, (0.60, 0.45, 0.20)), CT: r(.07, .02), CG: r(.17, .05), GE: r(.05, .01), PE: r(.05, 0), RO: r(.09, 0),
        BL: r(.09, 0), VE: r(.09, 0), OR: r(.15, .02), MA: r(.12, .02), BU: r(.06, 0), TC: r(.11, .02), LA: r(.11, .02), IS: r(.07, .01), LT: r(.05, 0), FA: ("colature", 128, 0.12, (0.72, 0.72, 0.64))})


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_origin()
    sol = scultura.collisioni_inizio()
    sol(False)
    facciata()
    dietro()
    volta(-XI, XM - 0.17, DI, FI, 2.62)
    volta(XM + 0.17, XI, DI, FI, 2.62)
    arcone()
    porte()
    insegna()
    edicola()
    bancone_e_altro()
    solo_urto(urti)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.16
    ob["lod1_fermi"] = ",".join((MU, CO, ZO, IN, CA, CH, IS, LT))
    if not bozza:
        occhi = [(x, -d, z) for x in (-5.6, -3.4, -0.6, 2.4, 4.9) for d in (-1.3, -3.3) for z in (1.0, 1.7)] + [(XA, -1.5, 1.6), (XC, -1.5, 1.6)]
        occhi += [(x, -d, z) for x, d in ((6.02, -4.80), (6.02, -4.30), (6.02, -3.50), (6.02, -0.50), (0.60, -4.75), (0.95, -4.40), (-1.20, -4.75), (0.35, -0.55), (1.60, -0.55), (3.95, -0.60), (-2.85, -0.55), (-5.75, -4.10),
                                             (-5.75, -1.30), (-6.10, -0.60), (-3.05, -3.40), (-2.00, -2.30), (-2.55, -3.45)) for z in (0.9, 1.5, 2.1)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def bancone_e_altro():
    scultura.scolpisci("mano_bottega", [("u", (0, 0.035, 0), (0.030, 0.045, 0.016))] + [("c", (-0.021 + 0.014 * j, 0.07, 0), (-0.028 + 0.019 * j, 0.135 - 0.008 * abs(j - 1.4), 0.012), 0.0085, 0.0065)
                                                                             for j in range(4)] + [("c", (0.026, 0.02, 0.004), (0.058, 0.065, 0.016), 0.010, 0.0075)], 0.0045, 420, 1)
    bancone()
    fasi()
    trespolo()
    vetrina()
    angoli()
    pareti()
    fuori()


if __name__ == "__main__":
    main()
