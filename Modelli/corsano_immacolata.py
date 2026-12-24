"""
Chiesa dell'Immacolata a Corsano, detta "la Congrega" (Settecento): facciata di pietra leccese a due ordini con le campate laterali che piegano indietro,
lesene rosate, portale con l'ovale della Madonna, i due santi nelle nicchie, finestrone a campana, fastigio a volute col campanile a vela.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/corsano_immacolata.blend --python Modelli/corsano_immacolata.py [-- bozza]
    blender -b Modelli/corsano_immacolata.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme, fianchi dalle ortofoto (Tools/sorgenti/corsano_immacolata/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), d sporgenza verso chi guarda (0 = muro della campata di mezzo), z dal sagrato.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import GH, lontana, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, lastra, nastro, posa, scolpisci, solido, su_faccia, viso  # noqa: E402

ID = "corsano_immacolata"
P_ = "coim_"
PB, PA, PN, MO, SC, RS, ST, SA, TT, SG, MU, LE, VE, FE, BU = (P_ + n for n in (
    "pietra_bassa", "pietra_alta", "pietra_fianchi", "modanature", "cornice_scura", "lesene", "sculture", "santi", "lastrico", "sagrato", "muretto", "portone", "vetro", "ferro", "buio"))
kit.COLORS.update({
    PB: (0.83, 0.755, 0.61), PA: (0.735, 0.68, 0.565), PN: (0.72, 0.665, 0.565), MO: (0.82, 0.735, 0.57), SC: (0.47, 0.43, 0.36), RS: (0.745, 0.63, 0.545), ST: (0.79, 0.725, 0.59),
    SA: (0.90, 0.735, 0.50), TT: (0.66, 0.62, 0.54), SG: (0.63, 0.53, 0.34), MU: (0.62, 0.575, 0.475), LE: (0.155, 0.125, 0.165), VE: (0.10, 0.20, 0.27), FE: (0.13, 0.125, 0.13), BU: (0.06, 0.055, 0.05)})
kit.TILE.update({PB: 3.0, PA: 3.0, PN: 3.0, MO: 3.0, SC: 2.0, RS: 1.5, ST: 1.5, SA: 1.5, TT: 3.0, SG: 2.2, MU: 2.5, LE: 1.0, VE: 1.0, FE: 1.0, BU: 1.0})
A, B_ = (-4.40, -8.0), (4.40, -8.0)                        # il punto del luogo sta 8 m dietro la facciata

FONDO = -0.05
RIS = -1.45                                                # retro del corpo di facciata
ZM, ZT = 6.50, 10.69                                       # cornicione di mezzo e cornicione alto
XF = 4.33                                                  # filo dei fianchi
DN, DS = -15.0, -20.1                                      # fine della navata e della sagrestia
XN, ZN = 3.12, 9.15                                        # muro alto della navata
ZL = 6.05                                                  # muro basso dei fianchi
CONTRAFFORTI = ((-4.55, -5.65), (-8.85, -10.10), (-13.30, -15.0))
# piante a destra dell'asse: muro, lesena interna, campata che piega indietro, lesena d'angolo, fianco
BASSO = [(1.50, 0.0), (1.50, 0.09), (2.20, 0.09), (2.20, 0.0), (3.75, -0.55), (3.75, -0.45), (4.40, -0.45), (4.40, RIS)]
ALTO = [(1.60, 0.0), (1.60, 0.07), (2.15, 0.07), (2.15, 0.018), (3.90, -0.603), (3.90, -0.49), (4.40, -0.49), (4.40, RIS)]


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def piano(d):
    """sposta il piano di lavoro a sporgenza d. Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, ux, uy, nx, ny]
    return prima


def spec(s, pl):
    """linea in pianta specchiata a sinistra, sempre percorsa da sinistra a destra di chi la guarda da fuori."""
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def tutta(destra):
    """pianta simmetrica da metà destra (dall'asse verso fuori)."""
    return [(-x, d) for x, d in destra[::-1]] + destra


def riquadro(mat, x0, x1, z0, z1, d, largo=0.06, alto=0.04):
    """specchio con la cornicetta in rilievo."""
    anello(mat, rett(x0 + largo, x1 - largo, z0 + largo, z1 - largo), rett(x0, x1, z0, z1), [(0, d - 0.02), (0, d + 0.4 * alto), (0.5, d + alto), (1, d + alto), (1, d - 0.02)])


def tronco(mat, x, d, z0, z1, a0, b0, a1, b1, d1=None):
    """tronco di piramide: mezze misure (a in x, b in d) sotto e sopra."""
    d1 = d if d1 is None else d1
    v = [kit.P(x + q * a, z, e0 + e * b) for z, a, b, e0 in ((z0, a0, b0, d), (z1, a1, b1, d1)) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def gobba(mat, pts, d0, d1, dentro=0.45):
    """sagoma da lontano smussata verso il centro: prende luce e ombra anche contro un muro dello stesso colore."""
    n = len(pts)
    cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    v = [kit.P(cx + (x - cx) * k, cz + (z - cz) * k, d) for k, d in ((dentro, d1), (1.0, d0)) for x, z in pts]
    scultura.lontano(mat, v, [list(range(n))] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)], 1)


def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def dritto(giro, passo=0.02):
    """toglie i punti doppi da un contorno."""
    out = []
    for p in giro:
        if not out or math.dist(p, out[-1]) > passo:
            out.append(p)
    return out[:-1] if math.dist(out[0], out[-1]) < passo else out


def specchio(mezzo):
    """contorno chiuso da metà destra, dal punto alto sull'asse a quello basso sull'asse: antiorario visto da davanti."""
    return dritto([(-x, z) for x, z in mezzo] + mezzo[::-1])


# ---- sculture --------------------------------------------------------------------------------------------------------------
def sculture():
    D = {}
    def frate(extra, testa):
        """saio lungo a pieghe col cordone, spalle, collo e testa: figura alta 1,72."""
        q = [("b", (0, 0.03, 0.0), (0.27, 0.03, 0.20)), ("t", (0, 0.05, 0), (0, 0.98, 0), 0.245, 0.175), ("u", (0, 1.12, 0.0), (0.205, 0.26, 0.150)), ("c", (-0.15, 1.31, 0), (0.15, 1.31, 0), 0.085, 0.085),
             ("c", (0, 1.30, 0.01), (0, 1.44, 0.03), 0.075, 0.062), ("c", (-0.17, 1.00, 0.085), (0.0, 0.985, 0.165), 0.022, 0.022), ("c", (0.0, 0.985, 0.165), (0.17, 1.00, 0.085), 0.022, 0.022)]
        q += [("c", (0.245 * math.cos(t), 0.08, 0.245 * math.sin(t)), (0.165 * math.cos(t), 0.96, 0.165 * math.sin(t)), 0.034, 0.020) for t in (0.2, 0.65, 1.05, 1.45, 1.85, 2.3, 2.75, 3.1)]
        q += [("u", (x, 0.075, 0.24), (0.052, 0.036, 0.075)) for x in (-0.09, 0.09)]
        return q + testa + extra
    # Sant'Antonio di Padova: tonsura, il Bambino in piedi sul libro (a sinistra di chi guarda), il giglio nell'altra mano
    q = [("u", (0.0, 1.36, 0.02), (0.150, 0.045, 0.125))]
    q += [("c", (-0.20, 1.29, 0.0), (-0.285, 1.07, 0.05), 0.080, 0.075), ("c", (-0.285, 1.07, 0.05), (-0.31, 1.02, 0.17), 0.075, 0.055), ("b", (-0.33, 1.035, 0.19), (0.125, 0.026, 0.095)), ("c", (-0.28, 1.03, 0.06), (-0.26, 0.80, 0.05), 0.060, 0.040)]
    q += [("c", (-0.375, 1.06, 0.20), (-0.355, 1.22, 0.20), 0.032, 0.044), ("c", (-0.30, 1.06, 0.20), (-0.325, 1.22, 0.20), 0.032, 0.044), ("u", (-0.34, 1.31, 0.20), (0.076, 0.110, 0.066)), ("u", (-0.33, 1.475, 0.21), (0.062, 0.072, 0.064)),
          ("c", (-0.29, 1.37, 0.22), (-0.20, 1.31, 0.21), 0.030, 0.024), ("c", (-0.39, 1.37, 0.22), (-0.41, 1.26, 0.27), 0.030, 0.024)]
    q += [("c", (0.20, 1.29, 0.0), (0.315, 1.05, 0.04), 0.080, 0.078), ("c", (0.315, 1.05, 0.04), (0.36, 0.89, 0.16), 0.078, 0.055), ("u", (0.37, 0.87, 0.19), (0.075, 0.050, 0.060)), ("c", (0.32, 1.02, 0.06), (0.29, 0.80, 0.06), 0.060, 0.040)]
    q += [("c", (0.37, 0.88, 0.21), (0.32, 1.20, 0.19), 0.022, 0.022)] + [("c", (0.32, 1.18, 0.19), (0.32 + x, 1.20 + y, 0.20), 0.020, 0.024) for x, y in ((-0.10, 0.13), (-0.03, 0.20), (0.05, 0.17), (0.09, 0.08), (-0.10, 0.03))]
    testa = viso(0.0, 1.555, 0.045, 0.128, capelli=0) + [("c", (0.112 * math.cos(t), 1.615, 0.03 + 0.105 * math.sin(t)), (0.112 * math.cos(t + 0.64), 1.615, 0.03 + 0.105 * math.sin(t + 0.64)), 0.026, 0.026) for t in (math.pi * 2 * k / 10 for k in range(10))]
    D["antonio"] = scolpisci("corsano_antonio2", frate(q, testa), 0.0105, 3600, 1)
    # San Francesco di Paola, girato di tre quarti: cappuccio, barba lunga, le mani incrociate sul bastone
    q = [("u", (0.0, 1.625, -0.030), (0.155, 0.150, 0.130)), ("c", (-0.125, 1.60, 0.02), (-0.145, 1.42, 0.03), 0.046, 0.060), ("c", (0.125, 1.60, 0.02), (0.145, 1.42, 0.03), 0.046, 0.060), ("u", (0.0, 1.37, 0.02), (0.215, 0.075, 0.150))]
    q += [("c", (x, 1.30, 0.0), (x * 1.32, 1.06, 0.07), 0.082, 0.080) for x in (-0.20, 0.20)] + [("c", (-0.265, 1.06, 0.07), (-0.05, 1.10, 0.25), 0.078, 0.050), ("c", (0.265, 1.06, 0.07), (0.05, 1.02, 0.25), 0.078, 0.050), ("u", (0.0, 1.07, 0.275), (0.060, 0.075, 0.045))]
    q += [("c", (x, 1.02, 0.10), (x * 0.9, 0.74, 0.12), 0.066, 0.040) for x in (-0.24, 0.24)] + [("c", (0.0, 0.06, 0.32), (0.0, 1.46, 0.29), 0.022, 0.022), ("c", (0.0, 1.40, 0.29), (0.0, 1.50, 0.29), 0.036, 0.030), ("b", (0.0, 0.03, 0.17), (0.16, 0.03, 0.19))]
    v, fc = scolpisci("corsano_francesco2", frate(q, viso(0.0, 1.555, 0.060, 0.118, barba=0.22, capelli=0)), 0.0105, 3400, 1)
    c, e = math.cos(0.72), math.sin(0.72)
    D["francesco"] = ([(x * c - d * e, z, x * e + d * c) for x, z, d in v], fc)
    # la Madonna nell'ovale: busto col velo e l'aureola, testa china, mani al petto, sulle nuvole
    q = [("c", (0.03 + 0.128 * math.cos(t), 0.135 + 0.128 * math.sin(t), 0.018), (0.03 + 0.128 * math.cos(t + 0.42), 0.135 + 0.128 * math.sin(t + 0.42), 0.018), 0.012, 0.012) for t in (2 * math.pi * k / 15 for k in range(15))]
    q += [("u", (0.02, 0.125, 0.045), (0.070, 0.082, 0.060)), ("u", (0.045, 0.140, 0.030), (0.088, 0.095, 0.055)), ("c", (0.09, 0.10, 0.03), (0.10, 0.0, 0.035), 0.040, 0.030), ("c", (-0.02, 0.105, 0.085), (-0.022, 0.085, 0.092), 0.012, 0.014)]
    q += [("u", (0.0, -0.045, 0.040), (0.125, 0.085, 0.060)), ("c", (-0.12, -0.03, 0.05), (0.02, -0.105, 0.085), 0.036, 0.030), ("c", (0.13, -0.03, 0.05), (-0.01, -0.095, 0.095), 0.036, 0.030), ("u", (0.0, -0.075, 0.105), (0.035, 0.030, 0.022))]
    q += [("u", (a, b, 0.022), (r, r * 0.7, 0.036)) for a, b, r in ((-0.11, -0.145, 0.055), (-0.03, -0.165, 0.060), (0.06, -0.16, 0.060), (0.135, -0.13, 0.050), (0.02, -0.215, 0.040))]
    D["madonna"] = scolpisci("corsano_madonna", q, 0.0075, 1700, 1)
    # ciuffo di foglie sulle spalle del fastigio (origine in basso, si piega verso destra)
    q = [("c", (0.0, 0.0, 0.0), (0.04, 0.20, 0.0), 0.095, 0.080), ("c", (0.04, 0.18, 0.0), (0.13, 0.36, 0.0), 0.065, 0.028), ("c", (0.03, 0.18, 0.0), (0.0, 0.42, 0.0), 0.060, 0.028), ("c", (0.0, 0.14, 0.0), (-0.12, 0.33, 0.0), 0.055, 0.026), ("c", (-0.12, 0.33, 0.0), (-0.155, 0.27, 0.0), 0.030, 0.022)]
    q += [("c", (0.02, 0.05, e * 0.09), (0.03, 0.30, e * 0.12), 0.055, 0.025) for e in (-1, 1)]
    D["foglie"] = scolpisci("corsano_foglie", q, 0.0135, 620, 1)
    # corona di foglie in cima alle guglie
    q = [("u", (0, 0.03, 0), (0.085, 0.06, 0.085)), ("c", (0, 0.03, 0), (0, 0.40, 0), 0.095, 0.018)]
    for k in range(4):
        t = math.pi / 2 * k
        a, b = math.cos(t), math.sin(t)
        q += [("c", (0.05 * a, 0.02, 0.05 * b), (0.165 * a, 0.06, 0.165 * b), 0.065, 0.050), ("c", (0.165 * a, 0.06, 0.165 * b), (0.215 * a, 0.17, 0.215 * b), 0.050, 0.020), ("c", (0.05 * a, 0.10, 0.05 * b), (0.085 * a, 0.27, 0.085 * b), 0.050, 0.022)]
    D["corona"] = scolpisci("corsano_corona2", q, 0.0125, 620, 1)
    # conchiglia a ventaglio sopra il finestrone
    q = [("c", (0, -0.02, 0.03), (0, 0.06, 0.04), 0.034, 0.030), ("c", (0, 0.05, 0.04), (0, 0.13, 0.045), 0.020, 0.014)]
    for l in (-1, 1):
        q += [("c", (l * 0.02, 0.03, 0.035), (l * 0.105, 0.13, 0.04), 0.024, 0.026), ("c", (l * 0.105, 0.13, 0.04), (l * 0.115, 0.23, 0.04), 0.026, 0.024), ("c", (l * 0.115, 0.23, 0.04), (l * 0.175, 0.255, 0.04), 0.024, 0.015), ("u", (l * 0.045, 0.165, 0.05), (0.028, 0.030, 0.026))]
    D["ventaglio"] = scolpisci("corsano_ventaglio2", q, 0.0075, 760, 1)
    # fiore di foglie ai lati del finestrone (verso destra) e rosetta sotto
    q = [("u", (0.0, 0.0, 0.03), (0.055, 0.045, 0.035))] + [("c", (0.0, 0.0, 0.03), (0.135 * math.cos(t), 0.135 * math.sin(t), 0.035), 0.030, 0.022) for t in (1.25, 0.55, -0.15, -0.85)]
    q += [("u", (0.135 * math.cos(t), 0.135 * math.sin(t), 0.045), (0.034, 0.030, 0.026)) for t in (1.25, 0.55, -0.15, -0.85)]
    D["fiore"] = scolpisci("corsano_fiore", q, 0.0095, 520, 1)
    q = [("u", (0, 0, 0.055), (0.030, 0.030, 0.026))] + [("c", (0.066 * math.cos(t), 0.066 * math.sin(t), 0.03), (0.066 * math.cos(t + 0.7), 0.066 * math.sin(t + 0.7), 0.03), 0.021, 0.021) for t in (2 * math.pi * k / 9 for k in range(9))]
    q += [("c", (l * 0.06, 0.0, 0.025), (l * 0.165, 0.115, 0.03), 0.030, 0.018) for l in (-1, 1)] + [("c", (x, -0.05, 0.025), (x * 1.5, -0.155, 0.03), 0.030, 0.018) for x in (-0.045, 0.0, 0.045)]
    D["rosetta"] = scolpisci("corsano_rosetta2", q, 0.0075, 760, 1)
    # foglia a ventaglio sulle volute basse del portale
    q = [("c", (0, 0.0, 0.03), (a, b, 0.045), 0.030, r) for a, b, r in ((-0.03, 0.36, 0.024), (0.04, 0.33, 0.026), (0.10, 0.27, 0.026), (0.135, 0.18, 0.022))]
    D["palma"] = scolpisci("corsano_palma", q, 0.0095, 420, 1)
    return D


# ---- ordini ------------------------------------------------------------------------------------------------------------------
def muri(mat, pl, z0, z1, foro, nicchie=None):
    """le tre campate: quella di mezzo col suo foro, le laterali piegate (con la nicchia nell'ordine basso)."""
    m = pl[0][0]
    solido(mat, rett(-m - 0.03, m + 0.03, z0, z1), [(foro, None)], -0.55, 0.0)
    for s in (-1, 1):
        w, base = su_faccia(pl[3], pl[4], s)
        solido(mat, rett(-w - 0.02, w + 0.02, z0, z1), [(nicchie, None)] if nicchie else [], -0.55, 0.0)
        kit.frame[:] = base
        for (xa, da), (xb, db) in ((pl[1], pl[2]), (pl[5], pl[6])):
            box(RS, *X(s, xa, xb), z0, z1, (-0.6 if da > -0.2 else RIS), da)


def lesene(pl):
    """le piante delle quattro lesene, per capitelli, basi e zoccoli."""
    for s in (-1, 1):
        yield s, spec(s, [(pl[1][0], pl[1][1] - 0.12), pl[1], pl[2], (pl[2][0], pl[2][1] - 0.12)]), (pl[1][0] + pl[2][0]) / 2, pl[1][1], (pl[2][0] - pl[1][0]) / 2
        yield s, spec(s, [(pl[5][0], pl[5][1] - 0.12), pl[5], pl[6], pl[7]]), (pl[5][0] + pl[6][0]) / 2, pl[5][1], (pl[6][0] - pl[5][0]) / 2


def ordine_basso(D):
    muri(PB, BASSO, FONDO - 0.02, ZM, rett(-0.74, 0.74, FONDO, 3.26), rett(-0.29, 0.29, 2.75, 3.89))
    pl = tutta(BASSO)
    meta = [[(-4.40, RIS), (-4.40, -0.45), (-3.75, -0.45), (-3.75, -0.55), (-2.20, 0.0), (-1.0, 0.0)], [(1.0, 0.0), (2.20, 0.0), (3.75, -0.55), (3.75, -0.45), (4.40, -0.45), (4.40, RIS)]]
    for m in meta:                                         # zoccolo delle campate
        corsa(PB, m, [(0.05, FONDO), (0.05, 0.74), (0.07, 0.76), (0.07, 0.80), (0.0, 0.83)], -0.1)
    for s, l, xc, d, h in lesene(BASSO):
        corsa(PB, l, [(0.09, FONDO), (0.09, 0.78), (0.07, 0.80)], -0.1)
        corsa(MO, l, [(0.07, 0.795), (0.085, 0.82), (0.085, 0.87), (0.05, 0.90), (0.045, 0.93), (0.065, 0.95), (0.065, 0.98), (0.02, 1.00), (0.02, 1.03), (0.0, 1.05)], -0.1)
        corsa(MO, l, [(0.0, 5.24), (0.03, 5.26), (0.03, 5.30), (0.01, 5.32), (0.01, 5.40), (0.04, 5.42), (0.045, 5.46), (0.085, 5.51), (0.085, 5.56), (0.0, 5.58)], -0.1)
        # triglifo coi tre listelli e le gocce
        x = s * xc
        box(MO, x - h - 0.01, x + h + 0.01, 5.56, 6.16, d - 0.1, d + 0.006)
        for k in (-1, 0, 1):
            box(MO, x + k * 0.092 - 0.027, x + k * 0.092 + 0.027, 5.80, 6.08, d - 0.02, d + 0.045)
            tronco(MO, x + k * 0.092, d, 5.665, 5.745, 0.038, 0.04, 0.026, 0.03)
    # architrave sottile, fregio, cornicione con l'orlo rosato e il bordo nero di licheni
    corsa(MO, pl, [(0.0, 5.61), (0.02, 5.62), (0.02, 5.67), (0.04, 5.69), (0.045, 5.73), (0.045, 5.765), (0.0, 5.78)], -0.1)
    corsa(MO, pl, [(0.0, 6.13), (0.04, 6.15), (0.05, 6.19), (0.10, 6.24), (0.18, 6.29), (0.20, 6.32), (0.20, 6.345), (0.28, 6.355), (0.28, 6.375)], -0.3)
    corsa(RS, pl, [(0.28, 6.37), (0.315, 6.38), (0.33, 6.45), (0.33, 6.465)], -0.3)
    corsa(SC, pl, [(0.33, 6.46), (0.35, 6.465), (0.35, 6.495), (-0.35, 6.56)], -0.35)
    for s, x in ((-1, -1), (1, 1)):                        # nicchie coi santi
        w, base = su_faccia(BASSO[3], BASSO[4], s)
        f, v = rett(-0.405, 0.405, 2.61, 4.04), rett(-0.286, 0.286, 2.754, 3.886)
        anello(MO, v, f, [(0, -0.20), (0, 0.03), (0.35, 0.03), (0.40, 0.045), (0.80, 0.045), (0.85, 0.06), (1, 0.06), (1, -0.02)])
        corsa(SC, [(-0.40, -0.02), (-0.40, 0.03), (0.40, 0.03), (0.40, -0.02)], [(0.03, 4.02), (0.06, 4.05), (0.06, 4.08), (0.0, 4.10)], -0.06)
        corsa(MO, [(-0.286, -0.2), (-0.285, -0.2), (0.285, -0.2), (0.286, -0.2)], [(0.0, 3.80), (0.05, 3.83), (0.10, 3.89)], -0.05)
        box(SA, -0.32, 0.32, 2.70, 3.95, -0.56, -0.29)
        box(SA, -0.20, 0.20, 2.74, 2.795, -0.32, 0.03)
        m = D["francesco" if s < 0 else "antonio"]
        posa(SA, m, 0.03 if s < 0 else 0.0, 2.785, -0.105, 0.625)
        lontana(SA, [(-0.12, 2.77), (0.13, 2.77), (0.15, 3.45), (0.07, 3.60), (0.05, 3.79), (-0.05, 3.79), (-0.07, 3.60), (-0.16, 3.45)], -0.27, -0.05)
        kit.frame[:] = base
    portale(D)


def capitello_ionico(s, xc, d, h):
    """capitello con le due volute, il collarino e gli ovoli."""
    x = s * xc
    box(MO, x - h - 0.005, x + h + 0.005, 9.64, 9.93, d - 0.1, d + 0.035)
    for k in range(3):
        box(ST, x + (k - 1) * 0.12 - 0.042, x + (k - 1) * 0.12 + 0.042, 9.755, 9.86, d, d + 0.07)
    box(ST, x - 0.19, x + 0.19, 9.855, 9.885, d, d + 0.085)
    for l in (-1, 1):
        chiocciola(ST, x + l * (h + 0.005), 9.81, 0.095, d - 0.12, d + 0.10, l, 1.35, 0.36)
        kit.disc(ST, x + l * (h + 0.005), 9.81, 0.038, d - 0.12, d + 0.115, 8)
        lontana(ST, rett(x + l * (h + 0.005) - 0.09, x + l * (h + 0.005) + 0.09, 9.72, 9.90), d - 0.1, d + 0.09)


FIN = [(0.0, 8.60), (0.13, 8.575), (0.25, 8.50), (0.33, 8.38), (0.36, 8.25), (0.40, 8.15), (0.50, 8.05), (0.575, 7.92), (0.59, 7.78), (0.54, 7.66), (0.44, 7.585), (0.43, 7.49), (0.0, 7.49)]      # vano del finestrone
FIF = [(0.0, 9.03), (0.20, 9.00), (0.40, 8.90), (0.50, 8.81), (0.64, 8.80), (0.64, 8.27), (0.74, 8.17), (0.82, 8.02), (0.835, 7.80), (0.76, 7.60), (0.64, 7.50), (0.64, 7.27), (0.0, 7.27)]


def ordine_alto(D):
    muri(PA, ALTO, ZM - 0.05, ZT - 0.05, specchio(FIN))
    pl = tutta(ALTO)
    for s, l, xc, d, h in lesene(ALTO):
        corsa(PA, l, [(0.035, 6.50), (0.035, 7.12)], -0.1)
        corsa(MO, l, [(0.035, 7.11), (0.07, 7.14), (0.07, 7.17), (0.04, 7.20), (0.04, 7.23), (0.0, 7.26)], -0.1)
        corsa(MO, l, [(0.0, 9.58), (0.025, 9.60), (0.025, 9.64), (0.0, 9.65)], -0.1)
        corsa(MO, l, [(0.03, 9.905), (0.06, 9.92), (0.06, 9.965), (0.0, 9.99)], -0.1)
        capitello_ionico(s, xc, d, h)
        box(MO, *X(s, xc - h, xc + h), 9.96, 10.42, d - 0.1, d + 0.004)
    corsa(MO, pl, [(0.0, 9.93), (0.02, 9.94), (0.02, 9.985), (0.04, 10.0), (0.06, 10.05), (0.06, 10.085), (0.0, 10.10)], -0.1)
    corsa(MO, pl, [(0.0, 10.35), (0.04, 10.37), (0.05, 10.41), (0.09, 10.46), (0.15, 10.50), (0.17, 10.525), (0.17, 10.545), (0.22, 10.555), (0.23, 10.61)], -0.3)
    corsa(SC, pl, [(0.23, 10.605), (0.25, 10.61), (0.25, 10.65), (-0.30, 10.71)], -0.3)
    finestrone(D)
    # corpo dietro la facciata
    for m, z0, z1 in ((PN, FONDO, ZM), (PN, ZM, ZT - 0.08)):
        for s in (-1, 1):
            box(m, *X(s, 3.6, XF), z0, z1, RIS, -0.62)
        box(m, -3.65, 3.65, z0 if z0 > 1 else 3.6, z1, RIS, -0.95)
    lastra(TT, [(-4.36, RIS + 0.02), (-4.36, -0.60), (-3.9, -0.62), (-2.15, -0.02), (2.15, -0.02), (3.9, -0.62), (4.36, -0.60), (4.36, RIS + 0.02)], 10.45, 10.70)


def finestrone(D):
    va, fu = specchio(FIN), specchio(FIF)
    anello(MO, [(x * 0.985, 8.05 + (z - 8.05) * 0.985) for x, z in va], fu, [(0, -0.34), (0, -0.10), (0.10, -0.08), (0.14, 0.0), (0.22, 0.05), (0.64, 0.055), (0.66, 0.0), (0.80, 0.0), (0.82, 0.085), (1, 0.075), (1, -0.02)])
    prisma(VE, [(x * 1.03, z) for x, z in va], -0.40, -0.33)
    prisma(BU, [(x * 1.06, z) for x, z in va], -0.56, -0.41)
    anello(ST, [(x * 0.88, 8.03 + (z - 8.03) * 0.88) for x, z in va], [(x * 0.99, 8.03 + (z - 8.03) * 0.99) for x, z in va], [(0, -0.35), (0, -0.27), (1, -0.27), (1, -0.35)])
    posa(ST, D["ventaglio"], 0.0, 9.13, 0.0, 1.15)
    posa(ST, D["rosetta"], 0.0, 7.08, 0.0, 1.0)
    for s in (-1, 1):
        posa(ST, D["fiore"], s * 0.90, 7.97, 0.0, 1.0, s)
        chiocciola(ST, s * 0.44, 8.96, 0.075, 0.0, 0.07, -s, 1.2, 0.36)
        chiocciola(ST, s * 0.72, 8.72, 0.060, 0.0, 0.06, s, 1.2, 0.36)


# ---- portale ------------------------------------------------------------------------------------------------------------------
def fusto(mat, punti, largo, s, d1=0.07):
    """ramo a riccioli del portale: nastro morbido specchiabile."""
    p = curva(punti, 4)
    n, largo = len(p), largo * 1.35
    nastro(mat, [(s * x, z) for x, z in p], [largo * (0.55 + 0.75 * math.sin(math.pi * k / (n - 1))) for k in range(n)], -0.02, d1)


def portale(D):
    d = -0.33
    box(BU, -0.9, 0.9, FONDO, 3.4, d - 0.45, d - 0.08)
    for s in (-1, 1):                                      # battenti di doghe
        box(LE, *X(s, 0.008, 0.80), 0.06, 3.27, d - 0.08, d)
        for k in range(4):
            box(LE, *X(s, 0.030 + 0.178 * k, 0.030 + 0.178 * k + 0.168), 0.09, 3.27, d - 0.02, d + 0.012)
        box(LE, *X(s, 0.0, 0.78), 2.24, 2.31, d - 0.02, d + 0.028)
    box(LE, -0.035, 0.035, 0.08, 3.27, d - 0.02, d + 0.04)
    ball(FE, 0.10, 1.12, d + 0.05, 0.028, 7)
    box(MO, -0.80, 0.80, FONDO, 0.075, -0.60, 0.06)        # soglia
    # mostra: stipiti piatti, architrave, dado in basso
    for s in (-1, 1):
        box(ST, *X(s, 0.74, 0.985), 0.78, 3.50, -0.34, 0.055)
        box(ST, *X(s, 0.735, 1.02), FONDO, 0.74, -0.34, 0.075)
        corsa(ST, spec(s, [(0.74, -0.30), (0.74, 0.055), (1.0, 0.055), (1.0, -0.02)]), [(0.02, 0.73), (0.035, 0.75), (0.035, 0.79), (0.0, 0.82)], -0.1)
    box(ST, -0.76, 0.76, 3.26, 3.50, -0.34, 0.055)
    corsa(MO, [(-0.99, -0.02), (-0.99, 0.05), (0.99, 0.05), (0.99, -0.02)], [(0.0, 3.48), (0.025, 3.49), (0.025, 3.52), (0.0, 3.54)], -0.06)
    # campo sopra la porta e cornice a cappello
    arco = curva([(-0.86, 4.56), (-0.70, 4.61), (-0.50, 4.72), (-0.26, 4.84), (0.0, 4.875), (0.26, 4.84), (0.50, 4.72), (0.70, 4.61), (0.86, 4.56)], 3)
    prisma(PB, [(-0.90, 3.52), (0.90, 3.52), (0.86, 4.0), (0.86, 4.58)] + arco[::-1] + [(-0.86, 4.0)], -0.05, 0.03)
    for largo, su, e0, e1 in ((0.07, -0.02, -0.02, 0.07), (0.07, 0.04, -0.02, 0.13), (0.075, 0.10, -0.02, 0.20)):
        giro = [(-1.0 - e1 * 0.6, 4.56 + su), (-0.88, 4.56 + su)] + [(x, z + su) for x, z in arco] + [(0.88, 4.56 + su), (1.0 + e1 * 0.6, 4.56 + su)]
        nastro(MO if su < 0.09 else SC, dritto(giro), largo, e0, e1)
    # ovale della Madonna
    ov = lambda a, b: [(a * math.cos(t), 4.175 + b * math.sin(t)) for t in (2 * math.pi * k / 36 for k in range(36))]
    anello(ST, ov(0.285, 0.405), ov(0.425, 0.545), [(0, 0.0), (0, 0.05), (0.25, 0.11), (0.5, 0.135), (0.75, 0.115), (1, 0.05), (1, 0.0)])
    prisma(ST, ov(0.30, 0.42), 0.0, 0.036)
    posa(ST, D["madonna"], -0.01, 4.21, 0.03, 1.12)
    gobba(ST, [(-0.10, 4.02), (0.12, 4.02), (0.13, 4.20), (0.10, 4.40), (-0.05, 4.40), (-0.12, 4.18)], 0.03, 0.11)
    lontana(ST, ov(0.42, 0.54)[::3], 0.0, 0.05)
    for s in (-1, 1):
        # riccioli di fianco: dal cappello fino a metà stipite
        chiocciola(ST, s * 0.93, 4.42, 0.085, -0.02, 0.085, s, 1.3, 0.36)
        fusto(ST, [(0.86, 4.40), (0.855, 4.24), (0.90, 4.08), (1.00, 3.99), (1.10, 4.00), (1.145, 4.08)], 0.075, s)
        chiocciola(ST, s * 1.085, 4.075, 0.075, -0.02, 0.085, -s, 1.2, 0.36)
        fusto(ST, [(1.10, 4.10), (1.17, 4.13), (1.235, 4.11)], 0.055, s)
        fusto(ST, [(1.05, 3.90), (1.15, 3.88), (1.225, 3.74), (1.20, 3.56), (1.09, 3.42), (1.05, 3.28), (1.10, 3.17), (1.20, 3.17), (1.235, 3.24)], 0.085, s)
        chiocciola(ST, s * 1.095, 3.80, 0.075, -0.02, 0.085, s, 1.2, 0.36)
        fusto(ST, [(1.06, 3.16), (1.05, 3.04), (1.11, 2.90), (1.16, 2.86)], 0.075, s)
        fusto(ST, [(1.08, 2.96), (1.05, 2.84), (1.06, 2.75)], 0.055, s)
        lontana(ST, [(s * x, z) for x, z in ((1.02, 3.30), (1.10, 3.17), (1.22, 3.55), (1.20, 3.80), (1.06, 3.90), (0.98, 3.70))][::s], 0, 0.05)
        # volute basse con la palma
        fusto(ST, [(1.02, 1.33), (1.14, 1.30), (1.245, 1.17), (1.255, 1.02), (1.19, 0.90)], 0.10, s, 0.07)
        chiocciola(ST, s * 1.125, 0.985, 0.150, -0.02, 0.10, -s, 1.6, 0.36)
        for k in range(3):
            fusto(ST, [(1.02, 1.24 - 0.05 * k), (1.09, 1.22 - 0.05 * k), (1.14, 1.15 - 0.04 * k)], 0.035, s, 0.075)
        posa(ST, D["palma"], s * 1.02, 1.36, 0.0, 0.95, s)
        lontana(ST, [(s * x, z) for x, z in ((1.0, 0.84), (1.20, 0.86), (1.28, 1.05), (1.18, 1.30), (1.06, 1.66), (1.0, 1.60))][::s], 0, 0.06)


# ---- fastigio -------------------------------------------------------------------------------------------------------------------
GOLA = [(0.0, 13.02), (0.16, 13.02), (0.31, 12.97), (0.47, 12.86), (0.585, 12.80), (0.62, 12.62), (0.72, 12.44), (0.88, 12.27), (1.08, 12.14), (1.30, 12.06), (1.50, 12.05), (1.64, 12.10)]
VELA = [(0.0, 12.30), (0.12, 12.275), (0.215, 12.19), (0.245, 12.06), (0.345, 11.98), (0.345, 11.08), (0.0, 11.08)]      # vano della campana


def fastigio(D):
    d0, d1 = -0.62, -0.08
    solido(PA, specchio(GOLA + [(1.66, 11.40), (1.66, 10.60), (0.0, 10.60)]), [(specchio(VELA), None)], d0, d1)
    # orlo modanato
    for largo, giu, e in ((0.075, 0.02, 0.045), (0.085, -0.055, 0.10)):
        linea = [(-x, z - giu) for x, z in GOLA[::-1]] + [(x, z - giu) for x, z in GOLA[1:]]
        nastro(MO if giu > 0 else SC, linea, largo, d0 - e, d1 + e)
    box(MO, -1.66, 1.66, 10.66, 10.80, d0 - 0.02, d1 + 0.02)
    for s in (-1, 1):
        box(MO, *X(s, 0.345, 1.67), 11.31, 11.37, d0 - 0.03, d1 + 0.035)
        lastra(PA, spec(s, [(1.64, d0 - 0.04), (1.64, d1 + 0.06), (2.20, d1 + 0.06), (2.20, d0 - 0.04)]), 10.60, 11.37)
        corsa(MO, spec(s, [(1.64, d0 + 0.2), (1.64, d1 + 0.06), (2.20, d1 + 0.06), (2.20, d0 - 0.04)]), [(0.0, 11.33), (0.03, 11.36), (0.06, 11.38), (0.06, 11.42), (-0.1, 11.45)], -0.2)
        box(MO, *X(s, 1.62, 2.22), 11.36, 11.44, d0 - 0.05, d1 + 0.08)
        chiocciola(ST, s * 1.93, 11.71, 0.29, d0 + 0.02, d1 + 0.08, s, 1.45, 0.42)
        fusto(ST, [(1.66, 11.42), (1.67, 11.60), (1.66, 11.75), (1.70, 11.90)], 0.12, s, d1 + 0.02)
        kit.disc(PA, s * 1.93, 11.71, 0.27, d0 + 0.05, d1 + 0.02, 18)
        posa(ST, D["foglie"], s * 1.68, 12.03, (d0 + d1) / 2, 1.22, s, giro=0.0)
        gobba(ST, [(s * 1.93 + 0.27 * math.cos(t), 11.71 + 0.27 * math.sin(t)) for t in (math.pi / 4 * k for k in range(8))], -0.5, 0.0, 0.7)
        gobba(ST, [(s * x, z) for x, z in ((1.60, 12.0), (1.82, 12.0), (1.84, 12.38), (1.70, 12.45), (1.56, 12.35))][::s], -0.45, -0.25, 0.5)
        guglia(D, s)
    # testina consumata sotto l'apice
    ball(ST, 0.0, 12.66, d1 + 0.01, 0.06, 8)
    # croce con le punte allargate
    dc = (d0 + d1) / 2
    box(ST, -0.07, 0.07, 13.06, 13.16, dc - 0.07, dc + 0.07)
    box(ST, -0.045, 0.045, 13.14, 13.76, dc - 0.045, dc + 0.045)
    box(ST, -0.20, 0.20, 13.545, 13.635, dc - 0.045, dc + 0.045)
    for q in ((-0.065, 0.065, 13.72, 13.78), (-0.215, -0.175, 13.525, 13.655), (0.175, 0.215, 13.525, 13.655)):
        box(ST, *q, dc - 0.05, dc + 0.05)
    lontana(ST, rett(-0.045, 0.045, 13.1, 13.78), dc - 0.045, dc + 0.045)
    lontana(ST, rett(-0.21, 0.21, 13.545, 13.635), dc - 0.045, dc + 0.045)
    # campana col ceppo di ferro
    lathe(FE, 0.0, dc, 11.22, [(0.0, 0.190), (0.03, 0.195), (0.08, 0.165), (0.20, 0.130), (0.30, 0.115), (0.35, 0.085), (0.38, 0.03)], seg=14)
    box(FE, -0.36, 0.36, 11.62, 11.70, dc - 0.045, dc + 0.045)
    tube(FE, (0.0, 11.58, dc), (0.0, 11.98, dc), 0.022, seg=6)
    for s in (-1, 1):
        tube(FE, (s * 0.20, 11.70, dc), (0.0, 11.95, dc), 0.016, seg=5)
    lontana(FE, [(-0.19, 11.22), (0.19, 11.22), (0.11, 11.56), (-0.11, 11.56)], dc - 0.1, dc + 0.1)
    lontana(FE, rett(-0.35, 0.35, 11.62, 11.70), dc - 0.04, dc + 0.04)


def guglia(D, s):
    x, d = s * 4.14, -0.76
    a = 0.225
    box(PA, x - a, x + a, 10.62, 11.36, d - a, d + a)
    corsa(MO, [(x, d + a), (x + a, d + a), (x + a, d - a), (x - a, d - a), (x - a, d + a), (x, d + a)], [(0.0, 11.32), (0.03, 11.34), (0.065, 11.38), (0.065, 11.43), (0.02, 11.45), (-0.05, 11.50)], -0.1)
    tronco(ST, x, d, 11.44, 11.97, 0.19, 0.19, 0.105, 0.105)
    tronco(ST, x, d, 11.96, 12.0, 0.115, 0.115, 0.115, 0.115)
    posa(ST, D["corona"], x, 11.98, d, 1.0)
    v = [kit.P(x + p * 0.175, 11.44, d + q * 0.175) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(x, 12.38, d)]
    scultura.lontano(ST, v, [[2, 3, 4], [1, 2, 4], [0, 1, 4], [3, 0, 4]], 1)


# ---- fianchi, contrafforti, sagrestia -------------------------------------------------------------------------------------------
def fianchi():
    box(PN, -XN, XN, FONDO, ZN, DN, RIS + 0.05)
    corsa(SC, [(-XN, RIS), (-XN, DN), (XN, DN), (XN, RIS)][::-1], [(0.0, ZN - 0.14), (0.05, ZN - 0.10), (0.05, ZN - 0.02), (-0.3, ZN + 0.02)], -0.3)
    lastra(TT, [(-XN + 0.25, DN + 0.25), (-XN + 0.25, RIS), (XN - 0.25, RIS), (XN - 0.25, DN + 0.25)], ZN - 0.05, ZN + 0.10)
    for s in (-1, 1):
        prima = RIS
        for d1, d0 in CONTRAFFORTI:
            # muro basso fra i contrafforti, col filo che cala ad arco, e il suo tetto in pendenza
            w, base = su_faccia((XF, d1), (XF, prima), 1) if s < 0 else su_faccia((XF, prima), (XF, d1), 1)
            kit.frame[:] = base
            n = 7
            for k in range(n):
                a, b = prima + (d1 - prima) * k / n, prima + (d1 - prima) * (k + 1) / n
                h = lambda t: ZL - 0.16 * math.sin(math.pi * t) + 0.05
                za, zb = h(k / n), h((k + 1) / n)
                pezzo(s, a, b, za, zb)
            # contrafforte con la testa appena inclinata
            v = []
            for d in (d0, d1):
                v += [kit.P(s * x, z, d) for x, z in ((XN - 0.1, FONDO), (XF + 0.06, FONDO), (XF + 0.06, 8.94), (XF - 0.16, 9.06), (XN - 0.1, 9.10))]
            f = [[4, 3, 2, 1, 0], [5, 6, 7, 8, 9]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)]
            kit.add(PN, v, f if s > 0 else [q[::-1] for q in f])
            dm = (d0 + d1) / 2                             # doccione
            box(PN, *X(s, XF, XF + 0.62), 8.62, 8.75, dm - 0.09, dm + 0.09)
            box(BU, *X(s, XF + 0.35, XF + 0.625), 8.70, 8.755, dm - 0.045, dm + 0.045)
            prima = d0
        corsa(PN, spec(s, [(XF, RIS), (XF, DS)]), [(0.05, FONDO), (0.05, 0.62), (0.0, 0.70)], -0.1)
        # finestre a lunetta della navata, fra i contrafforti
        for a, b in ((-1.45, -4.55), (-5.65, -8.85), (-10.10, -13.30)):
            w, base = su_faccia((XN, b), (XN, a)) if s > 0 else su_faccia((-XN, a), (-XN, b))
            kit.frame[:] = base
            c = (a + b) / 2
            luce(s, c)
    # sagrestia, più bassa, larga quanto i contrafforti
    giro = [(XF, DN + 0.02), (XF, DS), (-XF, DS), (-XF, DN + 0.02)]
    lastra(PN, giro, FONDO, 4.20)
    corsa(PN, giro, [(0.0, 4.10), (0.0, 4.42)], -0.28)
    corsa(SC, giro, [(0.0, 4.41), (0.03, 4.42), (0.03, 4.46), (-0.31, 4.48)], -0.31)
    lastra(TT, [(XF - 0.2, DN), (XF - 0.2, DS + 0.2), (-XF + 0.2, DS + 0.2), (-XF + 0.2, DN)], 4.15, 4.28)
    w, base = su_faccia((-XF, DN), (-XF, DS))              # porta della sagrestia sul campo e finestra
    kit.frame[:] = base


def pezzo(s, a, b, za, zb):
    """un tratto di muro basso (da XN a XF) fra le sporgenze a > b, con la testa in pendenza verso fuori."""
    v = [kit.P(s * x, z, d) for d, h in ((b, zb), (a, za)) for x, z in ((XN - 0.05, FONDO), (XF, FONDO), (XF, h), (XN - 0.05, h + 0.62))]
    f = [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]
    kit.add(PN, v, f if s > 0 else [q[::-1] for q in f])


def luce(s, c):
    """finestra rettangolare alta della navata (stimata), sul muro sopra i tetti bassi."""
    z0, z1, h = 7.25, 8.45, 0.45
    x = s * XN
    v = lambda e, a, b, p, q: box(e, *sorted((x, x + s * b)), p, q, c - a, c + a)
    v(MO, h + 0.14, 0.04, z0 - 0.14, z1 + 0.14)
    v(VE, h, 0.055, z0, z1)
    for k in (-1, 0, 1):
        box(FE, *sorted((x, x + s * 0.075)), z0, z1, c + k * 0.22 - 0.012, c + k * 0.22 + 0.012)


# ---- sagrato --------------------------------------------------------------------------------------------------------------------
def sagrato():
    """piazzaletto di basole strette davanti alla facciata, col cordolo sulla via e il muretto a sinistra."""
    lastra(SG, [(-4.05, -0.60), (-4.05, 12.0), (4.68, 12.0), (4.68, -0.60)], -0.25, 0.045)
    box(MU, 4.66, 4.86, -0.25, 0.075, -0.75, 12.0)
    n = 6
    for k in range(n):                                     # muretto di pietre, con la testa consumata
        a, b = -0.55 + 12.55 * k / n, -0.55 + 12.55 * (k + 1) / n
        h = (1.52, 1.47, 1.50, 1.42, 1.48, 1.44)[k]
        v = [kit.P(x, z, d) for d in (a, b) for x, z in ((-4.45, -0.25), (-4.05, -0.25), (-4.05, h - 0.08), (-4.13, h), (-4.37, h), (-4.45, h - 0.08))]
        kit.add(MU, v, [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)])


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(PB, -2.2, 2.2, FONDO, ZT, RIS, 0.02)
        for s in (-1, 1):
            box(PB, *X(s, 1.45, 2.25), FONDO, 0.8, -0.3, 0.17)
            w, base = su_faccia(BASSO[3], BASSO[4], s)
            box(PB, -w, w, FONDO, ZT, -0.7, 0.03)
            kit.frame[:] = base
            box(PB, *X(s, 3.72, 4.42), FONDO, ZT, RIS, -0.43)
            for a, b in CONTRAFFORTI:
                box(PN, *X(s, XN, XF + 0.06), FONDO, 9.0, b, a)
            box(PN, *X(s, XN, XF), FONDO, 6.2, DN, RIS)
        box(PB, -4.7, 4.7, ZM - 0.15, ZM + 0.03, RIS, -0.2)
        box(PB, -1.95, 1.95, ZT, 12.1, -0.62, -0.08)
        box(PB, -0.6, 0.6, 12.1, 13.0, -0.62, -0.08)
        box(PN, -XN, XN, FONDO, ZN, DN, RIS)
        box(PN, -XF, XF, FONDO, 4.4, DS, DN)
        box(SG, -4.45, 4.86, -0.25, 0.045, -0.6, 12.0)
        box(MU, -4.45, -4.05, -0.25, 1.48, -0.6, 12.0)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    ordine_basso(D)
    ordine_alto(D)
    fastigio(D)
    fianchi()
    sagrato()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.50
    ob["lod1_fermi"] = ",".join((PB, PA, PN, TT, SG, MU, VE, BU, SC))
    ob["lod1_via"] = ",".join((ST, SA, FE, GH))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("corsano_im_", 1777, {
        PB: ("conci", 256, 11, 5, 0.065, 0.89, 0.10), PA: ("conci", 256, 11, 5, 0.075, 0.88, 0.13), PN: ("conci", 256, 11, 6, 0.060, 0.89, 0.07), MO: rumore(0.08, 0.012), SC: rumore(0.20, 0.03),
        RS: ("conci", 128, 5, 2, 0.08, 0.90, 0.18), ST: rumore(0.09, 0.012), SA: rumore(0.06, 0.003), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), SG: ("conci", 256, 16, 10, 0.13, 0.70, 0.12),
        MU: ("conci", 256, 8, 6, 0.12, 0.80, 0.12), LE: rumore(0.10, 0.0), VE: rumore(0.10, 0.0), FE: rumore(0.08, 0.0), BU: rumore(0.05, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
