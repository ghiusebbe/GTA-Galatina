"""
Chiesa di Sant'Irene dei Teatini, Lecce (1591-1639, Francesco Grimaldi): facciata a due ordini in pietra leccese, statua della santa nella lunetta,
stemma della città (la lupa sotto il leccio) nel frontone spezzato, gradinata a cinque alzate.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_santirene.blend --python Modelli/lecce_santirene.py [-- bozza]
    blender -b Modelli/lecce_santirene.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme (Tools/sorgenti/lecce_santirene/misure.json), scala controllata sulle ortofoto; fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x dall'asse della facciata (destra di chi guarda), d sporgenza dal muro del primo ordine, z dal pavimento della chiesa (la strada sta
ALZA più in basso: ci pensa kit.P). s = -1 a sinistra, 1 a destra: le due metà sono uguali, tranne i trofei e le scritte.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, lathe, tube, wedge  # noqa: E402
from scultura import anello, arco, arco_muro, chiocciola, corsa, curva, lastra, leggera, muro_forato, nastro, posa, sagoma, specchia, su_faccia, volto  # noqa: E402

ID = "lecce_santirene"
ALZA, MEZZA = 1.10, 13.74                                  # pavimento sopra la strada; mezza facciata
M, MA, ME, MB, SO, SA, CO, CA, MU, OM = ("lsi_" + n for n in ("muro", "muro_alto", "membri", "membri_alti", "solco", "solco_alto", "cornice", "cornice_alta", "muschio", "ombra"))
FI, FC, ST, ZO, NI, BR, BO, LG, VE, FE = ("lsi_" + n for n in ("figure", "figure_alte", "statua", "zoccolo", "nicchia", "bronzo", "borchie", "legno", "vetro", "ferro"))
LE, GR, FL, IN, TE, TT, BU, PI, OA, NA = ("lsi_" + n for n in ("lettere", "gradini", "fianco", "intonaco", "coppi", "terrazza", "buio", "colonnini", "ombra_alta", "nicchia_alta"))
kit.COLORS.update({
    M: (0.80, 0.73, 0.64), MA: (0.87, 0.84, 0.77), ME: (0.83, 0.76, 0.67), MB: (0.89, 0.86, 0.79), SO: (0.66, 0.58, 0.49), SA: (0.74, 0.70, 0.62), CO: (0.76, 0.70, 0.61),
    CA: (0.80, 0.76, 0.68), MU: (0.62, 0.59, 0.49), OM: (0.46, 0.39, 0.31), OA: (0.47, 0.42, 0.35), FI: (0.80, 0.73, 0.63), FC: (0.87, 0.83, 0.76), ST: (0.81, 0.74, 0.65), ZO: (0.77, 0.71, 0.62), NA: (0.80, 0.76, 0.69),
    NI: (0.72, 0.66, 0.58), BR: (0.42, 0.53, 0.50), BO: (0.44, 0.39, 0.31), LG: (0.27, 0.11, 0.08), VE: (0.34, 0.36, 0.34), FE: (0.17, 0.17, 0.18), LE: (0.30, 0.25, 0.20),
    GR: (0.72, 0.69, 0.62), FL: (0.78, 0.71, 0.60), IN: (0.86, 0.81, 0.70), TE: (0.62, 0.47, 0.34), TT: (0.70, 0.66, 0.58), BU: (0.08, 0.07, 0.07), PI: (0.80, 0.79, 0.75)})
kit.TILE.update({M: 3.0, MA: 3.0, ME: 2.4, MB: 2.4, SO: 2.0, SA: 2.0, CO: 2.4, CA: 2.4, MU: 2.0, OM: 1.5, OA: 1.5, NA: 3.0, FI: 1.5, FC: 1.5, ST: 1.5, ZO: 3.0, NI: 2.2, BR: 1.5, BO: 1.0, LG: 1.5,
                 VE: 1.5, FE: 1.0, LE: 1.0, GR: 2.0, FL: 4.0, IN: 4.0, TE: 2.4, TT: 4.0, BU: 1.0, PI: 1.5})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (LE,)
A, B = (-MEZZA, -12.0), (MEZZA, -12.0)

_P = kit.P
kit.P = lambda x, z, d: (lambda p: (p[0], p[1], p[2] + ALZA))(_P(x, z, d))

# ---- piante (x, d) di mezza facciata, dall'asse in fuori ----------------------------------------------------------------
XC, XK = 3.43, 3.31                                        # assi delle colonne: sotto e sopra
MEZZO = [(6.94, 0.0), (6.94, 0.30), (7.39, 0.30), (7.39, 0.48), (8.44, 0.48), (8.44, 0.30), (8.94, 0.30), (8.94, 0.12), (9.40, 0.12), (9.40, 0.0)]
ANGOLO = [(11.97, 0.0), (11.97, 0.30), (12.39, 0.30), (12.39, 0.48), (13.32, 0.48), (13.32, 0.30), (MEZZA, 0.30), (MEZZA, -2.3)]
CENTRO = [(3.92, 1.15), (3.92, 0.32), (4.47, 0.32), (4.47, 0.0)]
BASSA = CENTRO + MEZZO + ANGOLO                            # trabeazione del primo ordine
AMURO = -0.10                                              # muro del secondo ordine
FINE = 9.10
ALTA = [(2.88, AMURO), (2.88, 0.72), (3.74, 0.72), (3.74, AMURO), (7.12, AMURO), (7.12, 0.10), (7.47, 0.10), (7.47, 0.24), (8.35, 0.24), (8.35, 0.10), (8.60, 0.10), (8.60, -0.05), (FINE, -0.05), (FINE, -2.3)]
ATTICO = [(2.62, AMURO), (2.62, 0.86), (4.02, 0.86), (4.02, 0.12), (4.30, 0.12), (4.30, AMURO), (7.02, AMURO), (7.02, 0.36), (8.70, 0.36), (8.70, AMURO), (12.05, AMURO), (12.05, 0.36), (13.62, 0.36), (13.62, -2.3)]
Z_FREGIO, Z_CORN, Z_ALTO = 11.63, 13.15, 26.75


def X(s, a, b):
    """tratto da a a b a destra (s = 1) o il suo specchio a sinistra (s = -1)."""
    return (s * a, s * b) if s > 0 else (-b, -a)


def due(pl, s):
    return list(pl) if s > 0 else [(-x, d) for x, d in pl[::-1]]


def intera(mezza):
    return due(mezza, -1) + list(mezza)


def prisma(mat, pts, d0, d1):
    """prism con il verso giusto comunque siano dati i punti."""
    area = sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]))
    kit.prism(mat, pts if area > 0 else pts[::-1], d0, d1)


def ricciolo(mat, x, z, r, d0, d1, s, d=0.04):
    """rotolo di pietra: disco con la spirale sulla faccia; i piccoli con metà delle facce."""
    n = 12 if r > 0.12 else 8
    disc(mat, x, z, r, d0, d1, seg=n)
    k = n if r > 0.12 else 7
    nastro(mat, [(x + s * r * (1 - 0.80 * i / k) * math.cos(2.6 * math.pi * i / k), z - r * (1 - 0.80 * i / k) * math.sin(2.6 * math.pi * i / k)) for i in range(k + 1)],
           [0.27 * r * (1.1 - 0.06 * i) for i in range(k + 1)], d1, d1 + d)


def dentelli(mat, pl, z0, z1, o0, o1, passo=0.19, salta=0.25):
    """dentelli lungo la pianta pl, fra le sporgenze o0 e o1 dal muro."""
    q = scultura.scosta(pl, o0)
    for a, b in zip(q, q[1:]):
        lung = math.dist(a, b)
        if lung < salta:
            continue
        n = max(1, round(lung / passo))
        h, prima = su_faccia(a, b)
        for i in range(n):
            x = -h + 2 * h * (i + 0.5) / n
            box(mat, x - passo * 0.31, x + passo * 0.31, z0, z1, -0.03, o1 - o0)
        kit.frame[:] = prima


def scanalata(mat, solco, x0, x1, d, z0, z1, n, zs):
    """fusto di lesena: anima più scura e listelli in rilievo; sotto zs i solchi sono quasi pieni."""
    w = (x1 - x0) / n
    for a, b, cavo, l in ((z0, zs, 0.022, 0.23), (zs, z1, 0.050, 0.17)):
        if b <= a:
            continue
        box(solco, x0 + 0.02, x1 - 0.02, a, b, -0.35, d - cavo)
        for k in range(n + 1):
            x = x0 + w * k
            box(mat, max(x0, x - w * l), min(x1, x + w * l), a, b, -0.35 if k in (0, n) else d - cavo - 0.02, d)
    box(mat, x0 - 0.004, x1 + 0.004, z1 - 0.10, z1 + 0.02, -0.35, d + 0.004)
    box(mat, x0 - 0.004, x1 + 0.004, z0 - 0.02, z0 + 0.06, -0.35, d + 0.004)


def fusto(mat, solco, x, d, z0, z1, r0, r1, zs, n=24):
    """fusto di colonna scanalata: anima e n listelli che si stringono verso l'alto."""
    r = lambda z: r0 + (r1 - r0) * max(0.0, (z - z0) / (z1 - z0) - 0.25) / 0.75
    zm = (zs + z1) / 2
    lathe(solco, x, d, 0.0, [(z0, r(z0) - 0.018), (zs, r(zs) - 0.018), (zs, r(zs) - 0.05), (zm, r(zm) - 0.05), (z1, r1 - 0.05)], seg=24)
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n
        if math.sin(a) < -0.62:
            continue
        for za, zb, k in ((z0, zs, 0.50), (zs, z1, 0.36)):
            v = []
            for z in (za, zb):
                q, h = r(z), math.pi / n * k
                v += [kit.P(x + p * math.cos(a + e), z, d + p * math.sin(a + e)) for p, e in ((q - 0.07, h), (q, h), (q, -h), (q - 0.07, -h))]
            kit.add(mat, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k_, (k_ + 1) % 4, 4 + (k_ + 1) % 4, 4 + k_][::-1] for k_ in range(4)])
    lathe(mat, x, d, 0.0, [(z1 - 0.12, r1 - 0.06), (z1 - 0.12, r1 + 0.005), (z1, r1 + 0.02), (z1 + 0.03, r1 + 0.07), (z1 + 0.10, r1 + 0.07), (z1 + 0.13, r1)], seg=24)


# ---- sculture nuove -----------------------------------------------------------------------------------------------------
def foglia_acanto():
    """foglia d'acanto alta 1, chiusa: lobi ai bordi, costola in mezzo, cima che si rovescia in fuori. A mano viene pulita, dal volume a cubetti no."""
    lobi = [(0.00, 0.24, 0.07), (0.17, 0.42, 0.13), (0.27, 0.29, 0.13), (0.45, 0.45, 0.20), (0.55, 0.31, 0.20), (0.72, 0.41, 0.29), (0.84, 0.30, 0.36), (0.95, 0.27, 0.48), (0.89, 0.21, 0.60), (0.76, 0.08, 0.60)]
    v, f = [], []
    for k, (z, w, d) in enumerate(lobi):
        e = 0.04 if k % 2 and k < 7 else 0.0               # la punta del lobo si stacca
        for a, su, piu in ((-1, 0.06, e + 0.03), (-0.50, 0.0, -0.05), (0, -0.01, 0.09), (0.50, 0.0, -0.05), (1, 0.06, e + 0.03)):
            v.append((a * w, z + (su if k < 8 else 0.0), d + piu))
    n = len(lobi)
    for k in range(n - 1):
        f += [[5 * k + c, 5 * k + c + 1, 5 * k + c + 6, 5 * k + c + 5] for c in range(4)]
    b = len(v)
    giu = [(0.0, -0.10)] * 6 + [(0.05, -0.07), (0.08, -0.02), (0.05, 0.06), (0.0, 0.06)]
    for (z, w, d), (dz, dd) in zip(lobi, giu):             # il rovescio, una striscia sola: nel ricciolo lo spessore gira con la foglia
        v += [(-0.8 * w, z + dz, d + dd), (0.8 * w, z + dz, d + dd)]
    for k in range(n - 1):
        f += [[b + 2 * k + 1, b + 2 * k, b + 2 * k + 2, b + 2 * k + 3], [5 * k, 5 * k + 5, b + 2 * k + 2, b + 2 * k], [5 * k + 9, 5 * k + 4, b + 2 * k + 1, b + 2 * k + 3]]
    f += [[0, b, b + 1, 4, 3, 2, 1], [5 * n - 5, 5 * n - 4, 5 * n - 3, 5 * n - 2, 5 * n - 1, b + 2 * n - 1, b + 2 * n - 2]]
    return v, f


def figure_nuove(D):
    f = scultura.scolpisci
    D["foglia"] = D["foglia_su"] = foglia_acanto()
    # rosa del capitello e dei pennacchi
    q = [("u", (0.30 * math.cos(t), 0.30 * math.sin(t), 0.03), (0.17, 0.17, 0.09)) for t in (2 * math.pi * k / 5 for k in range(5))] + [("u", (0, 0, 0.10), (0.15, 0.15, 0.10))]
    D["rosa"] = f("lsi_rosa", q, 0.045, 90, 1)
    # Sant'Irene: capo velato e un po' chino, una mano al petto, l'altra che raccoglie il manto; il peso su una gamba; alta 1,72
    vis = scultura.viso(0.03, 1.545, 0.075, 0.108, 0.0, 0)
    vis[2] = ("c", (0.03, 1.565, 0.160), (0.03, 1.530, 0.170), 0.012, 0.018)      # naso piccolo: quello di viso() a questa scala pare un becco
    velo = [("u", (0.03, 1.585, 0.005), (0.128, 0.135, 0.115)), ("u", (0.03, 1.50, -0.045), (0.125, 0.16, 0.085))]
    for l in (-1, 1):
        velo += [("c", (0.03 + l * 0.105, 1.57, 0.03), (0.02 + l * 0.150, 1.36, 0.02), 0.032, 0.045), ("c", (0.02 + l * 0.150, 1.36, 0.02), (0.02 + l * 0.215, 1.10, -0.03), 0.045, 0.045)]
    manto = [("u", (0.02, 0.98, 0.03), (0.185, 0.20, 0.135)), ("c", (-0.16, 1.30, 0.08), (0.10, 1.02, 0.155), 0.030, 0.036), ("c", (-0.18, 1.18, 0.08), (0.06, 0.93, 0.165), 0.030, 0.036), ("c", (0.17, 1.32, 0.07), (0.15, 1.00, 0.13), 0.030, 0.030),
             ("c", (-0.215, 0.98, 0.05), (0.02, 0.80, 0.185), 0.040, 0.050), ("c", (0.02, 0.80, 0.185), (0.235, 0.93, 0.10), 0.050, 0.045),              # il manto raccolto in vita
             ("c", (-0.20, 0.90, 0.06), (0.05, 0.66, 0.190), 0.030, 0.038), ("c", (0.05, 0.66, 0.190), (0.245, 0.84, 0.10), 0.038, 0.035),
             ("c", (-0.18, 0.80, 0.08), (0.08, 0.52, 0.180), 0.022, 0.032), ("c", (0.08, 0.52, 0.180), (0.24, 0.72, 0.10), 0.032, 0.028),
             ("c", (0.255, 0.92, 0.09), (0.290, 0.42, 0.06), 0.050, 0.055), ("c", (0.225, 0.88, 0.14), (0.245, 0.34, 0.12), 0.028, 0.034)]
    D["irene"] = f("lsi_irene", scultura._ritto(((-0.265, 1.02, 0.05), (0.285, 1.00, 0.05)), ((0.03, 1.19, 0.175), (0.20, 0.92, 0.195)), vis, velo + manto, True, 0), 0.0125, 5000, 1)
    # la lupa di Lecce, di profilo, col muso a sinistra di chi guarda; alta 1,2 alla schiena, sotto il leccio
    q = [("u", (0.04, 0.84, 0), (0.54, 0.26, 0.24)), ("u", (-0.34, 0.88, 0), (0.28, 0.33, 0.26)), ("u", (0.44, 0.84, 0), (0.25, 0.29, 0.24)), ("c", (-0.44, 1.02, 0.02), (-0.62, 1.24, 0.06), 0.22, 0.17),
         ("u", (-0.66, 1.27, 0.08), (0.19, 0.175, 0.16)), ("c", (-0.74, 1.22, 0.10), (-0.93, 1.13, 0.14), 0.115, 0.075), ("c", (0.64, 0.92, 0), (0.80, 0.60, 0.05), 0.07, 0.095), ("c", (0.80, 0.60, 0.05), (0.74, 0.30, 0.05), 0.095, 0.045)]
    for d in (-0.05, 0.17):
        q += [("c", (-0.60, 1.40, d), (-0.57, 1.55, d), 0.065, 0.028)]
    for x, d, p in ((-0.42, 0.15, -0.10), (-0.28, -0.13, 0.05), (0.42, 0.15, 0.04), (0.56, -0.13, 0.12)):
        q += [("c", (x, 0.76, d), (x + p * 0.4, 0.42, d), 0.155, 0.095), ("c", (x + p * 0.4, 0.42, d), (x + p, 0.10, d), 0.090, 0.075), ("u", (x + p - 0.06, 0.075, d), (0.13, 0.065, 0.085))]
    q += [("u", (0.02 + 0.14 * k, 0.57, 0.08), (0.06, 0.08, 0.06)) for k in range(3)]
    q += [("b", (0, 0.02, 0), (0.86, 0.035, 0.27))]
    D["lupa"] = f("lsi_lupa", q, 0.016, 2200, 1)
    # testa di montone (trofei delle campate esterne) e uccello (trofeo a destra della porta)
    q = [("u", (0, 0.02, 0.10), (0.17, 0.20, 0.17)), ("c", (0, -0.02, 0.18), (0.02, -0.22, 0.25), 0.11, 0.075)]
    for l in (-1, 1):
        q += [("c", (l * (0.10 + r0 * math.cos(a)), 0.05 + r0 * math.sin(a), 0.12), (l * (0.10 + r1 * math.cos(b)), 0.05 + r1 * math.sin(b), 0.13), 0.05, 0.045)
              for a, b, r0, r1 in ((1.9, 1.0, 0.16, 0.20), (1.0, 0.0, 0.20, 0.21), (0.0, -1.1, 0.21, 0.19), (-1.1, -2.1, 0.19, 0.13))]
    D["montone"] = f("lsi_montone", q, 0.02, 520, 1)
    q = [("u", (0.05, 0.0, 0.06), (0.24, 0.10, 0.09)), ("c", (-0.14, 0.05, 0.08), (-0.24, 0.18, 0.09), 0.065, 0.05), ("u", (-0.27, 0.20, 0.09), (0.07, 0.06, 0.06)), ("c", (-0.31, 0.19, 0.09), (-0.41, 0.15, 0.09), 0.03, 0.012)]
    q += [("c", (0.0, 0.04, 0.10), (0.42, 0.10 + 0.07 * k, 0.10), 0.055, 0.03) for k in (-2, -1, 0, 1, 2)]
    D["uccello"] = f("lsi_uccello", q, 0.018, 420, 1)
    return D


# ---- capitelli ----------------------------------------------------------------------------------------------------------
def capitello(D, mat, x0, x1, d, z0, z1, su=False, lati=(0.0, 0.0), foglia="foglia"):
    """capitello corinzio di lesena: campana, due giri di foglie, volute agli angoli, elici, abaco col fiore. lati = quanto sporge di fianco."""
    H, w, c = z1 - z0, x1 - x0, (x0 + x1) / 2
    zt = z1 - 0.10 * H
    prisma(SO if mat == FI else SA, [(x0 + 0.02, z0), (x1 - 0.02, z0), (x1 + 0.03, zt), (x0 - 0.03, zt)], -0.35, d + 0.02)
    box(mat, x0 - 0.03, x1 + 0.03, z0 - 0.02, z0 + 0.05 * H, -0.35, d + 0.05)
    e = 0.13 * H
    a = [(x0 - e, -0.3), (x0 - e, d + e * 0.95), (x0 - 0.3 * e, d + e * 1.1), (c - w * 0.18, d + e * 0.62), (c + w * 0.18, d + e * 0.62), (x1 + 0.3 * e, d + e * 1.1), (x1 + e, d + e * 0.95), (x1 + e, -0.3)]
    lastra(mat, a, zt, z1)
    grande = w > 0.7 * H
    n = 3 if grande else (2 if w > 0.44 * H else 1)
    p = w / n
    for i in range(n):                                     # primo giro
        posa(mat, D[foglia], x0 + p * (i + 0.5), z0 + 0.04 * H, d - 0.005, min(p * 1.12, 0.50 * H), 1, kz=0.44 * H)
    for i in range(n + 1):                                 # secondo giro, sfalsato
        x = x0 + p * i
        x = min(max(x, x0 + 0.06 * H), x1 - 0.06 * H)
        posa(mat, D[foglia], x, z0 + 0.22 * H, d - 0.03, min(p * 1.10, 0.48 * H), 1, kz=0.50 * H)
    r = 0.135 * H if grande else 0.115 * H
    for q in (-1, 1):
        xv = (x1 if q > 0 else x0) + q * 0.02 * H
        ricciolo(mat, xv, zt - r * 0.95, r, d - 0.05, d + 0.11 * H, -q, 0.03)
        if grande:
            ricciolo(mat, c + q * 0.115 * H, zt - 0.085 * H, 0.085 * H, d - 0.02, d + 0.06 * H, q, 0.02)
            nastro(mat, curva([(c + q * w * 0.27, z0 + 0.60 * H), (c + q * w * 0.33, z0 + 0.72 * H), (xv - q * r * 0.5, zt - 0.02 * H)], 3), 0.05 * H, d, d + 0.09 * H)
        if lati[(q + 1) // 2] > 0.1:                       # la foglia che gira di fianco
            l = lati[(q + 1) // 2]
            prima = volto(x1 if q > 0 else x0, d - l / 2, q * math.pi / 2)
            posa(mat, D["foglia_su"], 0.0, z0 + 0.06 * H, 0.0, min(l * 1.3, 0.40 * H), 1, kz=0.55 * H)
            kit.frame[:] = prima
    posa(mat, D["rosa"], c, z1 - 0.07 * H, d + e * 0.55, 0.27 * H if grande else 0.17 * H)


def capitello_tondo(D, mat, x, d, r, z0, z1, foglia="foglia"):
    """capitello corinzio di colonna: otto foglie, altre otto sfalsate, quattro volute, abaco incavato."""
    H = z1 - z0
    zt = z1 - 0.10 * H
    lathe(SO if mat == FI else SA, x, d, 0.0, [(z0, r), (z0 + 0.55 * H, r * 1.04), (zt - 0.03 * H, r * 1.30), (zt, r * 1.36)], seg=16)
    scultura.abaco(mat, x, d, zt, z1, r * 1.42, 0.17)
    for k, (z, alto, fase) in enumerate(((0.03, 0.44, 0.0), (0.22, 0.50, math.pi / 8))):
        for i in range(8):
            az = 2 * math.pi * i / 8 + fase
            if math.cos(az) < -0.35:
                continue
            prima = volto(x, d, az)
            posa(mat, D[foglia], 0.0, z0 + z * H, r * 0.99, 0.44 * H, 1, kz=alto * H)
            kit.frame[:] = prima
    for az in (-math.pi / 4, math.pi / 4, -3 * math.pi / 4, 3 * math.pi / 4):
        prima = volto(x, d, az)
        for q in (-1, 1):                                  # le due volute gemelle dello spigolo
            p2 = volto(0.0, r * 1.50, q * math.pi / 4)
            ricciolo(mat, -q * 0.13 * H, zt - 0.125 * H, 0.125 * H, -0.10 * H, -0.02 * H, q, 0.025)
            kit.frame[:] = p2
        nastro(mat, [(0.0, z0 + 0.55 * H), (0.0, zt - 0.12 * H)], 0.10 * H, r * 0.95, r * 1.42)
        kit.frame[:] = prima
    for az in (0.0, -math.pi / 2, math.pi / 2):
        prima = volto(x, d, az)
        posa(mat, D["rosa"], 0.0, z1 - 0.07 * H, r * 1.18, 0.27 * H)
        for q in (-1, 1):
            ricciolo(mat, q * 0.105 * H, zt - 0.085 * H, 0.08 * H, r * 1.05, r * 1.20, q, 0.02)
        kit.frame[:] = prima


# ---- ornati ripetuti ----------------------------------------------------------------------------------------------------
def festone(D, mat, xa, xb, z, giu, d, grosso, seg=5, anelli=13):
    """ghirlanda appesa fra xa e xb: un cordone coperto di foglie a scaglie che scendono verso il mezzo, dove c'è un nastro; fiocchi ai capi."""
    c, h = (xa + xb) / 2, (xb - xa) / 2
    v, f = [], []
    n = 2 * anelli

    def sez(t):
        x, zz = c + h * t, z - giu * (1 - abs(t) ** 2.2)
        tz = giu * 2.2 * (abs(t) ** 1.2) * (1 if t > 0 else -1) / h
        l = math.hypot(1, tz)
        r = grosso * (0.55 + 0.45 * (1 - t * t))
        return lambda a, k: (x - tz / l * r * k * math.cos(a), zz + r * k * math.cos(a) / l, d + grosso * 0.5 + r * k * math.sin(a))
    for i in range(anelli + 1):
        g = sez(-1 + 2 * i / anelli)
        v += [kit.P(*g(2 * math.pi * k / 8, 0.80)) for k in range(8)]
    for i in range(anelli):
        f += [[i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k] for k in range(8)]
    f += [list(range(8)), list(range(anelli * 8, (anelli + 1) * 8))[::-1]]
    kit.add(mat, v, f)
    for i in range(n):                                     # scaglie: rombi con la punta staccata, sfalsati
        t0 = -1 + 2 * (i + 0.5) / n
        s = 1 if t0 < 0 else -1                            # verso il mezzo
        p = 2.0 / n
        for k in range(seg):
            a = math.pi * ((k + (0.75 if i % 2 else 0.25)) / seg * 1.24 - 0.12)
            e = math.pi * 0.64 / seg
            g0, g1, g2 = sez(t0 - s * p * 0.95), sez(t0), sez(t0 + s * p * 0.85)
            q = [g0(a, 0.72), g1(a - e, 0.80), g2(a, 1.04), g1(a + e, 0.80), g1(a, 1.10)]
            kit.add(mat, [kit.P(*w) for w in q], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
    for q, x in ((-1, xa), (1, xb)):
        nastro(mat, curva([(x, z), (x + q * grosso * 0.6, z - grosso * 1.6), (x - q * grosso * 0.1, z - grosso * 3.2), (x + q * grosso * 0.5, z - grosso * 4.6)], 3), grosso * 0.55, d - 0.01, d + 0.05)
        ricciolo(mat, x + q * grosso * 0.35, z - grosso * 4.7, grosso * 0.42, d - 0.01, d + 0.07, q, 0.02)


def timpanetto(mat, scuro, c, z, h, alto, sp, spesso, tondo, spezzato=False, d=0.0, dente=0.075):
    """frontoncino triangolare o tondo sopra una cornice: h = mezza luce, z = piede, alto = altezza. spezzato: aperto in cima."""
    if tondo:
        r = (h * h + alto * alto) / (2 * alto)
        a = math.asin(min(1.0, h / r))
        linea = [(c + r * math.sin(t), z + alto - r + r * math.cos(t)) for t in (-a + 2 * a * i / 14 for i in range(15))]
    else:
        linea = [(c - h, z), (c, z + alto), (c + h, z)]
    dentro = [(x, max(z, q - spesso * 0.5)) for x, q in linea]
    if not spezzato:
        prisma(scuro, dentro, d - 0.1, d + sp * 0.10)
    sagoma(mat, linea, [(-spesso, sp * 0.45), (-spesso * 0.55, sp * 0.60), (-spesso * 0.55, sp * 0.86), (-spesso * 0.25, sp), (0.0, sp), (0.012, sp * 0.4)], d, -0.12)
    lung = sum(math.dist(p, q) for p, q in zip(linea, linea[1:]))
    n, s0 = max(6, round(lung / (dente * 1.9))), 0.0
    for p, q in zip(linea, linea[1:]):                     # dentelli sotto la cornice inclinata
        l = math.dist(p, q)
        k = max(1, round(n * l / lung))
        ux, uz = (q[0] - p[0]) / l, (q[1] - p[1]) / l
        for i in range(k):
            t = l * (i + 0.5) / k
            x, zz = p[0] + ux * t + uz * spesso, p[1] + uz * t - ux * spesso
            if zz < z + dente * 0.8:
                continue
            e = dente * 0.5
            prisma(mat, [(x - ux * e + uz * -e, zz - uz * e + ux * e), (x + ux * e + uz * -e, zz + uz * e + ux * e), (x + ux * e + uz * e, zz + uz * e - ux * e), (x - ux * e + uz * e, zz - uz * e - ux * e)], d + sp * 0.05, d + sp * 0.62)


def cornicetta(mat, c, h, z0, z1, sp, d=0.0, dente=0.0):
    """cornice orizzontale di una finestra o di una nicchia, con i fianchi girati."""
    a = z1 - z0
    corsa(mat, [(c - h, d - 0.2), (c - h, d), (c + h, d), (c + h, d - 0.2)], [(0.0, z0), (sp * 0.35, z0 + a * 0.2), (sp * 0.38, z0 + a * 0.45), (sp * 0.9, z0 + a * 0.55), (sp, z0 + a * 0.75), (sp, z1), (0.0, z1 + 0.015)], -0.15)
    if dente:
        n = round(2 * h / (dente * 1.9))
        for i in range(n):
            x = c - h + 2 * h * (i + 0.5) / n
            box(mat, x - dente / 2, x + dente / 2, z0 + a * 0.18, z0 + a * 0.52, d, d + sp * 0.68)


def riquadro(mat, dentro, c, h, z0, z1, d, w=0.07, sp=0.05):
    """specchiatura: cornicetta rilevata e fondo piatto."""
    anello(mat, [(c - h, z0), (c + h, z0), (c + h, z1), (c - h, z1)], [(c - h - w, z0 - w), (c + h + w, z0 - w), (c + h + w, z1 + w), (c - h - w, z1 + w)], [(0, d - 0.05), (0, d + sp * 0.5), (0.5, d + sp), (1, d + sp), (1, d - 0.05)])
    if dentro:
        box(dentro, c - h, c + h, z0, z1, d - 0.05, d + 0.008)


def mensola(mat, x, z0, z1, w, d, sp):
    """mensolina a S vista di fronte: grossa in alto, ricciolo in basso, tre listelli."""
    a = z1 - z0
    wedge(mat, x - w / 2, x + w / 2, [(d - 0.05, z0), (d + sp * 0.35, z0), (d + sp * 0.50, z0 + a * 0.12), (d + sp * 0.38, z0 + a * 0.30), (d + sp * 0.55, z0 + a * 0.55), (d + sp, z0 + a * 0.78), (d + sp, z1), (d - 0.05, z1)])
    for q in (-0.34, 0.0, 0.34):
        wedge(mat, x + q * w - w * 0.08, x + q * w + w * 0.08, [(d + sp * 0.36, z0 + a * 0.32), (d + sp * 0.45, z0 + a * 0.30), (d + sp * 0.62, z0 + a * 0.55), (d + sp + 0.018, z0 + a * 0.76), (d + sp + 0.018, z1), (d + sp * 0.5, z1)])


def conca(mat, raggi, c, r, z0, zs, fondo, davanti=0.0, n=12, m=5):
    """interno curvo di nicchia con la calotta: guscio chiuso, spesso 4 cm; raggi = materiale delle coste della conchiglia."""
    v, righe = [], []
    for e in (0.0, 0.04):
        for z, f in [(z0, 1.0)] + [(zs + (r + e) * math.sin(math.pi / 2 * j / m), math.cos(math.pi / 2 * j / m)) for j in range(m)]:
            righe.append(len(v))
            v += [kit.P(c + (r + e) * math.cos(math.pi * i / n) * f, z, davanti - (fondo + e) * math.sin(math.pi * i / n) * f - e / 4) for i in range(n + 1)]
        v.append(kit.P(c, zs + r + e, davanti - e / 4))
    q, cima = m + 1, [righe[m] + n + 1, righe[2 * m + 1] + n + 1]
    f = []
    for k in (0, 1):
        for a, b in zip(righe[k * q:(k + 1) * q], righe[k * q + 1:(k + 1) * q]):
            f += [[a + i, a + i + 1, b + i + 1, b + i][::1 - 2 * k] for i in range(n)]
        a = righe[k * q + m]
        f += [[a + i, a + i + 1, cima[k]][::1 - 2 * k] for i in range(n)]
    f += [[righe[0] + i, righe[q] + i, righe[q] + i + 1, righe[0] + i + 1] for i in range(n)]
    for i in (0, n):
        o = [r_ + i for r_ in righe[:q]] + [cima[0], cima[1]] + [r_ + i for r_ in righe[q:][::-1]]
        f += [[o[k], o[k + 1], o[-2 - k], o[-1 - k]][::1 if i else -1] for k in range(m + 1)]
    kit.add(mat, v, f)
    if raggi:                                              # la conchiglia: coste che partono dal piede della calotta, sul fondo
        for i in range(1, 14):
            a = math.pi * i / 14                           # punto sull'orlo davanti
            punti = []
            for t in (0.10, 0.45, 0.80, 1.0):
                x, z = r * t * math.cos(a), r * t * math.sin(a)
                giu = math.sqrt(max(0.0, 1 - t * t * 0.97))
                punti.append((c + x * 0.96, zs + 0.02 + z * 0.96, davanti - fondo * 0.93 * giu))
            for p0, p1, r0, r1 in zip(punti, punti[1:], (0.018, 0.03, 0.045), (0.03, 0.045, 0.05)):
                tube(raggi, p0, p1, r0 * r / 0.65, r1 * r / 0.65, seg=4)
        disc(raggi, c, zs + 0.03, 0.10 * r / 0.65, davanti - fondo * 0.99, davanti - fondo * 0.80, seg=8)


# ---- primo ordine -------------------------------------------------------------------------------------------------------
BASE = [(0.055, 0.76), (0.12, 0.78), (0.145, 0.83), (0.12, 0.90), (0.06, 0.92), (0.055, 0.97), (0.09, 1.00), (0.09, 1.04), (0.04, 1.08), (0.0, 1.12)]
CN, CF, ZN = 5.70, 10.69, (2.72, 5.30)                     # assi di nicchie e finestre finte


DC, ZL, RL = 0.25, 7.60, 2.57                               # muro della porta: quanto sta avanti agli altri; centro e luce della lunetta


def primo_ordine(D, S, B_, sol):
    sol(True)
    for s in (-1, 1):
        a, b = X(s, 4.47, 6.94)
        muro_forato(M, a, b, 1.05, 7.4, [(s * CN + x, z) for x, z in [(-0.65, 2.72), (0.65, 2.72)] + kit.arc_pts(0, ZN[1], 0.65, 0.65, 0, math.pi, 12)], -1.0, 0.0)
        box(M, a, b, 7.4, 11.0, -1.0, 0.0)
        a, b = X(s, 9.40, 11.97)
        muro_forato(M, a, b, 1.05, 7.4, [(s * CF - 0.62, 2.72), (s * CF + 0.62, 2.72), (s * CF + 0.62, 5.95), (s * CF - 0.62, 5.95)], -1.0, 0.0)
        box(M, a, b, 7.4, 11.0, -1.0, 0.0)
        box(NI, *X(s, CF - 0.7, CF + 0.7), 2.6, 6.0, -0.6, -0.30)
        for x0, x1 in ((6.94, 9.40), (11.97, MEZZA)):
            box(M, *X(s, x0, x1), 1.05, 11.0, -2.3, 0.0)
        # centro: spalle della porta e muro della lunetta
        box(M, *X(s, 1.46, 2.90), -ALZA, ZL, -1.0, DC)
        box(M, *X(s, 2.90, 4.47), -ALZA, 11.0, -1.0, 0.0)
        # zoccolo: dado sotto i pilastri e parete liscia fra l'uno e l'altro
        for pl in (MEZZO, ANGOLO, [(2.85, -0.1), (2.85, 0.30), (4.47, 0.30), (4.47, 0.0)]):
            corsa(ZO, due(pl, s), [(0.11, -ALZA - 0.1), (0.11, -0.02), (0.06, 0.0), (0.06, 0.78)], -0.4)
        for x0, x1 in ((4.4, 7.0), (9.35, 12.0)):
            corsa(ZO, due([(x0, 0.0), (x1, 0.0)], s), [(0.05, -ALZA - 0.1), (0.05, -0.02), (0.02, 0.0), (0.02, 1.04), (0.06, 1.05), (0.06, 1.10), (0.0, 1.13)], -0.5)
    box(M, -1.47, 1.47, 5.87, ZL, -1.0, DC)
    arco_muro(M, 0.0, ZL, RL - 0.02, -2.90, 2.90, 11.0, -1.0, DC, n=24)
    box(M, -13.7, 13.7, -ALZA, 13.2, -2.3, -0.95)           # il corpo dietro la facciata
    sol(False)
    for s in (-1, 1):
        for pl in (MEZZO, ANGOLO, [(2.85, -0.1), (2.85, 0.30), (4.47, 0.30), (4.47, 0.0)]):
            corsa(ME, due(pl, s), BASE, -0.4)
        for x0, x1, d, n in ((3.90, 4.47, 0.30, 3), (6.94, 7.39, 0.30, 2), (7.39, 8.44, 0.48, 7), (8.44, 8.94, 0.30, 3), (8.94, 9.40, 0.12, 3), (11.97, 12.39, 0.30, 3), (12.39, 13.32, 0.48, 7), (13.32, MEZZA, 0.30, 3)):
            scanalata(ME, SO, *X(s, x0, x1), d, 1.11, 9.70, n, 3.97)
        box(ME, *X(s, 2.85, 3.90), 1.1, 9.9, -0.3, 0.30)
        prima = volto(s * MEZZA, 0.0, s * math.pi / 2)      # il pilastro gira sul fianco
        scanalata(ME, SO, *X(s, -0.30, 0.15), 0.02, 1.11, 9.70, 3, 3.97)
        kit.frame[:] = prima
        for x0, x1, d, l in ((3.95, 4.47, 0.30, (0, 0.3)), (6.94, 7.39, 0.30, (0.3, 0)), (7.39, 8.44, 0.48, (0.18, 0.18)), (8.44, 8.94, 0.30, (0, 0.18)), (8.94, 9.40, 0.12, (0, 0.12)),
                             (11.97, 12.39, 0.30, (0.3, 0)), (12.39, 13.32, 0.48, (0.18, 0.18)), (13.32, MEZZA, 0.30, (0, 0.3))):
            capitello(D, FI, *X(s, x0, x1), d, 9.76, 10.95, lati=l if s > 0 else l[::-1])
        # colonna
        x = s * XC
        sol(True)
        box(ZO, x - 0.74, x + 0.74, -0.05, 0.74, -0.2, 1.43)
        sol(False)
        box(ZO, x - 0.70, x + 0.70, 0.74, 0.79, -0.2, 1.39)
        lathe(ME, x, 0.70, 0.0, [(0.78, 0.70), (0.80, 0.735), (0.87, 0.745), (0.94, 0.71), (0.95, 0.655), (1.02, 0.645), (1.03, 0.675), (1.09, 0.675), (1.11, 0.64), (1.14, 0.61)], seg=24)
        fusto(ME, SO, x, 0.70, 1.12, 9.68, 0.60, 0.52, 3.97)
        capitello_tondo(D, FI, x, 0.70, 0.52, 9.80, 11.0)
        campata_interna(D, S, B_, s)
        campata_esterna(D, B_, s)
        for c, h in ((CN, 1.235), (CF, 1.285)):             # filo e festoni fra i capitelli
            box(ME, *X(s, c - h, c + h), 9.50, 9.58, -0.05, 0.06)
            festone(D, FI, s * c - 0.95, s * c + 0.95, 10.50, 0.60, 0.02, 0.20)
    trofei(D, B_)
    portale(D, S, B_, sol)


def trofei(D, B_):
    """i trofei sopra i festoni: a sinistra della porta la corona con le due fiaccole, a destra l'uccello; nelle campate esterne le teste di montone."""
    c = -CN
    for q in (-1, 1):
        tube(FI, (c - q * 0.78, 10.72, 0.07), (c + q * 0.60, 10.28, 0.09), 0.045, 0.028, seg=6)
        posa(FI, B_["alloro"], c - q * 0.86, 10.75, 0.05, 0.42, 1, giro=math.pi / 2 + q * 1.2)
    arco(FI, c, 10.60, 0.25, 0.19, 0.085, 0.04, 0.17, n=16, t1=2 * math.pi)
    posa(FI, D["uccello"], CN, 10.55, 0.03, 1.15)
    for s in (-1, 1):
        posa(FI, D["montone"], s * CF, 10.52, 0.0, 1.05, s)
        for q in (-1, 1):
            tube(FI, (s * CF + q * 0.18, 10.60, 0.06), (s * CF + q * 0.80, 10.74, 0.05), 0.035, 0.05, seg=5)


def tabella(D, B_, mat, orn, c, z, tondo, k=1.0, d=0.0):
    """lapide liscia fra due orecchie, con la cornicetta e il frontoncino spezzato; z = piede della lapide."""
    h = 0.58 * k
    riquadro(mat, mat, c, h - 0.05, z + 0.06, z + 0.64 * k, d + 0.05, 0.06, 0.05)
    box(mat, c - h - 0.05, c + h + 0.05, z - 0.02, z + 0.76 * k, d - 0.05, d + 0.05)
    for q in (-1, 1):
        ricciolo(orn, c + q * (h + 0.10), z + 0.40 * k, 0.07 * k, d - 0.02, d + 0.10, q, 0.02)
        nastro(orn, [(c + q * (h + 0.09), z + 0.72 * k), (c + q * (h + 0.14), z + 0.45 * k)], 0.06 * k, d - 0.02, d + 0.08)
        lathe(orn, c + q * (h - 0.02), d + 0.05, z - 0.36 * k, [(0.0, 0.03), (0.08 * k, 0.09 * k), (0.16 * k, 0.12 * k), (0.20 * k, 0.08 * k), (0.30 * k, 0.10 * k)], seg=7)
        ricciolo(orn, c + q * 0.26 * k, z - 0.10 * k, 0.09 * k, d - 0.02, d + 0.08, -q, 0.02)
        ricciolo(orn, c + q * 0.11 * k, z - 0.13 * k, 0.07 * k, d - 0.02, d + 0.08, q, 0.02)
    box(orn, c - h, c + h, z - 0.05, z + 0.0, d - 0.03, d + 0.09)
    cornicetta(mat, c, 0.80 * k, z + 0.76 * k, z + 0.98 * k, 0.15, d + 0.02)
    # frontoncino spezzato: due mensoline, i due bracci e in mezzo il dado coi riccioli
    zc, H = z + 1.0 * k, 0.55 * k
    linea = [(-0.92, 0.10), (-0.80, 0.26), (-0.60, 0.42), (-0.32, 0.53), (0.0, 0.56), (0.32, 0.53), (0.60, 0.42), (0.80, 0.26), (0.92, 0.10)] if tondo else [(-0.92, 0.16), (0.0, 0.58), (0.92, 0.16)]
    sagoma(mat, [(c + x * k, zc + q * k) for x, q in linea], [(-0.11 * k, 0.10), (-0.05 * k, 0.17), (0.0, 0.19), (0.01, 0.05)], d, -0.1)
    for q in (-1, 1):
        box(mat, *sorted((c + q * 0.48 * k, c + q * 0.84 * k)), zc, zc + 0.10 * k, d - 0.05, d + 0.11)
        ricciolo(orn, c + q * 0.32 * k, zc + 0.12 * k, 0.075 * k, d - 0.02, d + 0.09, -q, 0.02)
        nastro(orn, curva([(c + q * 0.33 * k, zc + 0.18 * k), (c + q * 0.22 * k, zc + 0.30 * k), (c + q * 0.25 * k, zc + 0.42 * k)], 3), 0.06 * k, d - 0.02, d + 0.08)
    box(mat, c - 0.17 * k, c + 0.17 * k, zc, zc + 0.47 * k, d - 0.05, d + 0.08)


def campata_interna(D, S, B_, s):
    """nicchia a conchiglia fra due paraste con le mensole a testa, festoni e cherubino, frontoncino triangolare."""
    c = s * CN
    conca(NI, None, c, 0.65, 2.72, ZN[1], 0.62)
    conca(FI, FI, c, 0.645, ZN[1] - 0.03, ZN[1], 0.60)
    arco(ME, c, ZN[1], 0.76, 0.76, 0.11, -0.03, 0.05, n=16)
    for i in range(13):                                    # orlo a smerli della conchiglia
        a = math.pi * (i + 0.5) / 13
        ball(ME, c + 0.655 * math.cos(a), ZN[1] + 0.655 * math.sin(a), 0.01, 0.055, seg=5)
    box(ME, c - 1.15, c + 1.15, 1.12, 1.30, -0.05, 0.17)
    box(ME, c - 1.08, c + 1.08, 1.30, 1.42, -0.05, 0.12)
    riquadro(ME, M, c, 0.50, 1.62, 2.38, 0.05, 0.09, 0.05)
    box(M, c - 0.64, c + 0.64, 1.42, 2.52, -0.05, 0.045)
    for q in (-1, 1):
        ricciolo(ME, c + q * 0.86, 1.68, 0.17, -0.02, 0.10, q, 0.035)
        ricciolo(ME, c + q * 0.72, 2.40, 0.07, -0.02, 0.09, -q, 0.03)
        nastro(ME, curva([(c + q * 0.97, 1.78), (c + q * 0.80, 1.98), (c + q * 0.76, 2.20), (c + q * 0.72, 2.45)], 4), 0.075, -0.02, 0.09)
        box(ME, *sorted((c + q * 0.66, c + q * 0.80)), 2.72, 5.22, -0.05, 0.045)          # parasta doppia
        box(ME, *sorted((c + q * 0.80, c + q * 1.02)), 2.72, 5.22, -0.05, 0.10)
        box(ME, *sorted((c + q * 0.72, c + q * 1.06)), 5.20, 5.32, -0.05, 0.15)
        box(ME, *sorted((c + q * 0.76, c + q * 1.06)), 2.72, 2.84, -0.05, 0.14)
        x = c + q * 0.92                                   # mensola con la testa
        mensola(ME, x, 5.32, 6.02, 0.20, 0.05, 0.16)
        posa(FI, B_["testina_piccola"], x, 5.80, 0.16, 0.42)
        posa(FI, D["foglia_su"], x, 5.36, 0.10, 0.26, 1, kz=0.32)
        festone(D, FI, *sorted((c + q * 0.20, c + q * 0.72)), 6.38, 0.16, 0.04, 0.085, seg=3, anelli=4)
    cornicetta(ME, c, 1.12, 2.52, 2.72, 0.13, 0.02)
    box(ME, c - 1.03, c + 1.03, 5.98, 6.50, -0.05, 0.05)
    posa(FI, S["testina"], c, 6.24, 0.05, 0.62)
    box(ME, *X(s, CN - 1.06, CN - 0.80), 6.02, 6.50, -0.05, 0.16)
    box(ME, *X(s, CN + 0.80, CN + 1.06), 6.02, 6.50, -0.05, 0.16)
    cornicetta(ME, c, 1.08, 6.50, 6.74, 0.17, 0.05, 0.05)
    timpanetto(ME, CO, c, 6.74, 1.26, 0.62, 0.24, 0.12, False)
    posa(FI, S["stemma_corona"], c, 6.98, 0.06, 0.36)
    for q in (-1, 1):
        ricciolo(FI, c + q * 0.27, 6.86, 0.07, 0.02, 0.13, q, 0.02)
    tabella(D, B_, ME, FI, c, 7.82, True)


def campata_esterna(D, B_, s):
    """finestra finta con le mensole di fianco, fregio a riccioli, frontoncino tondo con la palmetta."""
    c = s * CF
    d0 = 0.0
    anello(ME, [(c - 0.62, 2.72), (c + 0.62, 2.72), (c + 0.62, 5.95), (c - 0.62, 5.95)], [(c - 0.84, 2.60), (c + 0.84, 2.60), (c + 0.84, 6.12), (c - 0.84, 6.12)],
           [(0, -0.32), (0, 0.05), (0.45, 0.05), (0.50, 0.08), (0.95, 0.12), (1, 0.10), (1, -0.05)])
    box(ME, c - 1.17, c + 1.17, 1.12, 1.28, -0.05, 0.16)
    riquadro(ME, M, c, 0.48, 1.62, 2.30, 0.04, 0.07, 0.04)
    for q in (-1, 1):
        x = c + q * 0.86
        box(ME, x - 0.20, x + 0.20, 1.12, 1.42, -0.05, 0.22)
        box(ME, x - 0.14, x + 0.14, 1.42, 1.92, -0.05, 0.12)
        mensola(ME, x, 1.90, 2.54, 0.25, 0.02, 0.22)
        box(ME, *sorted((c + q * 0.84, c + q * 1.00)), 2.72, 5.45, -0.05, 0.045)
        box(ME, *sorted((c + q * 0.82, c + q * 1.06)), 5.40, 5.48, -0.05, 0.10)
        y = c + q * 0.95                                   # orecchia lunga che scende dalla cornice
        nastro(ME, curva([(y + q * 0.06, 6.12), (y + q * 0.02, 5.90), (y + q * 0.05, 5.70), (y - q * 0.01, 5.50)], 4), [0.15, 0.15, 0.14, 0.13, 0.12, 0.12, 0.11, 0.11, 0.10, 0.10, 0.09, 0.09, 0.08], -0.02, 0.12)
        ricciolo(ME, y + q * 0.02, 6.02, 0.085, -0.02, 0.16, q, 0.025)
        ricciolo(FI, c + q * 0.36, 6.26, 0.115, 0.04, 0.12, -q, 0.03)                     # fregio
        ricciolo(FI, c + q * 0.60, 6.24, 0.075, 0.04, 0.11, q, 0.03)
        nastro(FI, curva([(c + q * 0.27, 6.18), (c + q * 0.18, 6.30), (c + q * 0.24, 6.42)], 3), 0.05, 0.04, 0.11)
    cornicetta(ME, c, 1.12, 2.54, 2.72, 0.16, 0.02)
    box(ME, c - 0.86, c + 0.86, 6.10, 6.48, -0.05, 0.06)
    prisma(FI, [(c - 0.10, 6.14), (c + 0.10, 6.14), (c + 0.13, 6.44), (c - 0.13, 6.44)], 0.04, 0.15)
    cornicetta(ME, c, 1.10, 6.46, 6.68, 0.17, 0.05, 0.05)
    timpanetto(ME, CO, c, 6.68, 1.26, 0.74, 0.24, 0.13, True)
    for i in range(-3, 4):                                 # palmetta a ventaglio
        tube(FI, (c + i * 0.028, 6.70, 0.12), (c + i * 0.070, 7.10 - 0.012 * i * i, 0.16), 0.024, 0.045, seg=5)
    box(FI, c - 0.13, c + 0.13, 6.70, 6.76, 0.0, 0.16)
    tabella(D, B_, ME, FI, c, 7.82, False)


def portale(D, S, B_, sol):
    prima = list(kit.frame)
    kit.set_frame((A[0], A[1] - DC), (B[0], B[1] - DC))
    # lunetta: archivolto a tre fasce coi solchi in ombra, fondo con la nicchia, imposta, chiave
    for r0, l, e in ((RL + 0.32, 0.10, 0.17), (RL + 0.20, 0.11, 0.11), (RL + 0.07, 0.10, 0.06)):
        arco(ME, 0.0, ZL, r0, r0, l, -0.02, e, n=28)
    for r0, l, e in ((RL + 0.225, 0.03, 0.02), (RL + 0.10, 0.035, 0.02)):
        arco(OM, 0.0, ZL, r0, r0, l, -0.05, e, n=28)
    arco(NI, 0.0, ZL, RL - 0.01, RL - 0.01, 0.03, -0.32, -0.01, n=28)
    kn = 9.28
    muro_forato(NI, -2.62, 2.62, 7.2, 10.25, [(-0.70, 7.62), (0.70, 7.62)] + kit.arc_pts(0, kn, 0.70, 0.70, 0, math.pi, 12), -0.75, -0.30)
    conca(NI, None, 0.0, 0.70, 7.62, kn, 0.52, -0.30)
    conca(FI, FI, 0.0, 0.695, kn - 0.03, kn, 0.50, -0.30)
    arco(ME, 0.0, kn, 0.81, 0.81, 0.11, -0.32, -0.20, n=14)
    for i in range(13):                                    # orlo a smerli
        t = math.pi * (i + 0.5) / 13
        ball(ME, 0.69 * math.cos(t), kn + 0.69 * math.sin(t), -0.27, 0.055, seg=5)
    for s in (-1, 1):
        box(ME, *X(s, 2.50, 2.90), 7.42, 7.62, -0.32, 0.17)
        box(ME, *X(s, 2.50, 2.87), 7.32, 7.42, -0.32, 0.12)
        posa(FI, D["rosa"], s * 2.30, 10.33, 0.0, 0.44)
        arco(FI, s * 2.30, 10.33, 0.235, 0.235, 0.035, -0.01, 0.06, n=10, t1=2 * math.pi)
        box(ME, *X(s, 0.70, 0.93), 7.62, 9.22, -0.35, -0.17)                              # stipiti della nicchia
        box(OM, *X(s, 0.93, 0.96), 7.62, 9.16, -0.35, -0.285)
        box(ME, *X(s, 0.68, 0.98), 9.12, 9.27, -0.35, -0.12)
        ricciolo(ME, s * 1.02, 9.56, 0.17, -0.33, -0.08, s, 0.04)                         # cartoccio: riccio grande, collo, riccio piccolo contro la chiave
        nastro(ME, curva([(s * 0.93, 9.34), (s * 0.90, 9.72), (s * 0.82, 9.98), (s * 0.56, 10.10)], 4), [0.20] * 5 + [0.18] * 4 + [0.15] * 4, -0.33, -0.12)
        ricciolo(ME, s * 0.46, 10.09, 0.11, -0.33, -0.08, -s, 0.04)
        nastro(ME, curva([(s * 1.00, 9.28), (s * 1.00, 8.76), (s * 1.10, 8.42), (s * 1.38, 8.32)], 4), 0.07, -0.33, -0.18)
        box(ME, *X(s, 1.42, 1.92), 7.2, 8.42, -0.35, -0.08)                               # dado e vaso
        box(ME, *X(s, 1.37, 1.97), 8.42, 8.53, -0.35, -0.02)
        lathe(FI, s * 1.67, -0.08, 8.51, [(0.0, 0.11), (0.05, 0.07), (0.10, 0.12), (0.22, 0.18), (0.34, 0.15), (0.38, 0.09), (0.42, 0.16), (0.46, 0.11)], seg=10)
        for k in range(-2, 3):
            tube(FI, (s * 1.67 + 0.035 * k, 8.95, -0.05), (s * 1.67 + 0.075 * k, 9.13 - 0.012 * k * k, -0.03), 0.05, 0.03, seg=5)
    wedge(ME, -0.21, 0.21, [(-0.25, 9.96), (0.18, 9.96), (0.26, 10.04), (0.22, 10.28), (0.36, 10.52), (0.36, 10.74), (-0.05, 10.74)])
    for q in (-1, 0, 1):                                   # chiave a voluta: tre costole e i rotoli
        wedge(ME, q * 0.13 - 0.035, q * 0.13 + 0.035, [(0.12, 10.02), (0.30, 10.02), (0.265, 10.28), (0.41, 10.52), (0.41, 10.70), (0.2, 10.70)])
    for q in (-1, 1):
        wedge(SO, q * 0.065 - 0.012, q * 0.065 + 0.012, [(0.12, 10.03), (0.268, 10.05), (0.228, 10.28), (0.368, 10.53), (0.368, 10.70), (0.2, 10.70)])
        tube(ME, (q * 0.19, 10.64, 0.30), (q * 0.27, 10.64, 0.30), 0.12, 0.11, seg=10)
        tube(ME, (q * 0.19, 10.03, 0.20), (q * 0.25, 10.03, 0.20), 0.08, 0.07, seg=8)
    # statua
    sol(True)
    box(ME, -0.42, 0.42, 7.2, 7.62, -0.5, 0.36)
    sol(False)
    box(ME, -0.47, 0.47, 7.58, 7.67, -0.5, 0.41)
    posa(ST, D["irene"], 0.02, 7.65, 0.0, 1.16)
    # stipiti della porta: mostra con le orecchie, colonnine addossate
    ff = 0.12
    anello(ME, [(-1.44, 0.0), (1.44, 0.0), (1.44, 5.85), (-1.44, 5.85)], [(-1.68, 0.0), (1.68, 0.0), (1.68, 6.16), (-1.68, 6.16)], [(0, -0.10), (0, ff), (0.40, ff), (0.45, ff + 0.05), (0.90, ff + 0.07), (1, ff + 0.03), (1, -0.05)])
    for s in (-1, 1):
        box(ME, *X(s, 1.62, 1.76), 5.55, 6.16, -0.05, ff + 0.03)
        box(ME, *X(s, 1.66, 2.62), 0.0, 6.0, -0.05, 0.06)
        x, d = s * 1.97, 0.22
        box(ZO, *X(s, 1.62, 2.38), 0.0, 0.26, -0.05, 0.62)
        lathe(ME, x, d, 0.0, [(0.26, 0.33), (0.34, 0.35), (0.40, 0.30), (0.45, 0.32), (0.50, 0.29)], seg=16)
        fusto(ME, SO, x, d, 0.48, 5.02, 0.275, 0.235, 2.05, n=16)
        capitello_tondo(D, FI, x, d, 0.235, 5.12, 5.84, "foglia_su")
        box(ME, *X(s, 1.62, 2.34), 5.84, 5.98, -0.05, 0.60)
        box(ME, *X(s, 1.62, 2.34), 5.98, 6.18, -0.05, 0.56)
        box(ME, *X(s, 1.62, 2.34), 6.24, 6.86, -0.05, 0.50)
        box(ME, *X(s, 1.62, 2.40), 6.17, 6.25, -0.05, 0.62)
        for q in (1.98, 1.32):
            arco(FI, s * q, 6.54, 0.11, 0.11, 0.03, 0.3, 0.54 if q > 1.5 else 0.25, n=10, t1=2 * math.pi)
            ball(FI, s * q, 6.54, 0.50 if q > 1.5 else 0.21, 0.045, seg=6)
        ricciolo(FI, s * 0.86, 6.51, 0.10, 0.15, 0.27, s, 0.02)
    box(ME, -1.70, 1.70, 6.16, 6.86, -0.05, 0.21)
    box(ME, -1.70, 1.70, 6.14, 6.24, -0.05, 0.29)
    riquadro(ME, ME, 0.0, 0.70, 6.36, 6.66, 0.22, 0.06, 0.05)
    pl = [(-2.36, -0.1), (-2.36, 0.50), (-1.62, 0.50), (-1.62, 0.21), (1.62, 0.21), (1.62, 0.50), (2.36, 0.50), (2.36, -0.1)]
    corsa(ME, pl, [(0.0, 6.76), (0.05, 6.80), (0.05, 6.94), (0.16, 6.97), (0.26, 7.03), (0.26, 7.11), (0.34, 7.19), (0.34, 7.25), (0.0, 7.32)], -0.3)
    dentelli(ME, pl, 6.81, 6.95, 0.05, 0.16, 0.105, 0.1)
    corsa(OM, pl, [(0.055, 6.80), (0.055, 6.95)], -0.3)
    for s in (-1, 1):                                      # frontone spezzato: due bracci a S che finiscono in un rotolo
        k = curva([(s * 2.66, 7.30), (s * 2.24, 7.42), (s * 1.92, 7.66), (s * 1.62, 7.98), (s * 1.30, 8.20), (s * 1.00, 8.29), (s * 0.78, 8.26)], 5)
        prisma(CO, [(x - s * 0.02, z - 0.20) for x, z in k if z > 7.44] + [(s * 0.86, 7.28), (s * 2.10, 7.28)], -0.3, 0.30)
        nastro(ME, [(x, z - 0.14) for x, z in k], 0.09, -0.3, 0.54)
        nastro(ME, [(x, z - 0.045) for x, z in k], 0.11, -0.3, 0.72)
        for (x, z), (x1, z1) in zip(k[4:-3], k[5:-2]):     # dentelli sotto il braccio
            for u in (0.25, 0.75):
                xx, zz = x + (x1 - x) * u, z + (z1 - z) * u
                box(ME, xx - 0.035, xx + 0.035, zz - 0.29, zz - 0.17, 0.2, 0.44)
        disc(ME, s * 0.80, 8.06, 0.22, -0.3, 0.72, seg=16)
        chiocciola(ME, s * 0.80, 8.06, 0.22, 0.72, 0.77, s=-s, giri=1.6, spesso=0.28)
    porta()
    kit.frame[:] = prima


def porta():
    """battenti di legno foderati di rame verde: quattro file di riquadri con la rosa di borchie; sportello aperto sulla bussola rossa."""
    box(BU, -1.46, 1.46, -0.02, 5.9, -0.95, -0.20)
    box(BR, -1.45, 1.45, 2.93, 5.86, -0.25, -0.07)
    for s in (-1, 1):
        box(BR, *X(s, 0.72, 1.45), 0.0, 2.93, -0.25, -0.07)
    box(LG, -0.73, 0.73, 0.0, 2.93, -0.63, -0.18)
    box(LG, -0.02, 0.02, 0.05, 2.9, -0.20, -0.165)
    for q in (-1, 1):
        for z0, z1 in ((0.15, 0.80), (0.95, 2.05), (2.20, 2.80)):
            box(LG, *X(q, 0.10, 0.60), z0, z1, -0.20, -0.16)
    d = -0.07
    righe = [0.0, 0.73, 1.46, 2.20, 2.93, 3.66, 4.39, 5.12, 5.85]
    for j, (z0, z1) in enumerate(zip(righe, righe[1:])):
        for i in range(4):
            x0 = -1.44 + 0.72 * i
            if j < 4 and i in (1, 2):
                continue
            c, z = x0 + 0.36, (z0 + z1) / 2
            punte(x0 + 0.03, x0 + 0.67, z1 - 0.035, d, 8)
            disc(BO, c, z, 0.075, d - 0.01, d + 0.05, seg=8)
            for a in range(8):
                t = 2 * math.pi * (a + 0.5) / 8
                prisma(BO, [(c + 0.10 * math.cos(t - 0.3), z + 0.10 * math.sin(t - 0.3)), (c + 0.17 * math.cos(t), z + 0.17 * math.sin(t)), (c + 0.10 * math.cos(t + 0.3), z + 0.10 * math.sin(t + 0.3))], d - 0.01, d + 0.02)
            for a in range(8):
                t = 2 * math.pi * a / 8
                scultura.punte(BO, c + 0.27 * math.cos(t), c + 0.27 * math.cos(t), z + 0.27 * math.sin(t), d, 1, 0.022, 0.025)
    for x in (-1.41, -0.72, 0.72, 1.41):
        scultura.punte(BO, 0.08, 5.78, x, d, 48, 0.018, 0.022, True)
    scultura.punte(BO, 2.98, 5.78, 0.03, d, 24, 0.018, 0.022, True)
    scultura.punte(BO, 2.98, 5.78, -0.03, d, 24, 0.018, 0.022, True)


def punte(x0, x1, z, d, n):
    scultura.punte(BO, x0, x1, z, d, n, 0.018, 0.022)


# ---- trabeazione del primo ordine ---------------------------------------------------------------------------------------
def trabeazione(pl, z, k, m, fregio, corn, cima, dente, zf, sporto, lung):
    """architrave a due fasce, fregio, dentelli, gocciolatoio e gola: z = piede, zf = fine del fregio, k = altezza dell'architrave."""
    corsa(m, pl, [(0.02, z), (0.02, z + 0.32 * k), (0.045, z + 0.33 * k), (0.045, z + 0.70 * k), (0.07, z + 0.72 * k), (0.13, z + 0.90 * k), (0.13, z + k), (0.0, z + k + 0.02)], -0.4)
    corsa(fregio, pl, [(0.02, z + k), (0.02, zf)], -0.4)
    a = lung                                               # altezza dai dentelli alla cima
    corsa(m, pl, [(0.02, zf), (0.08, zf + 0.10 * a), (0.10, zf + 0.13 * a)], -0.4)
    corsa(OM if m == ME else OA, pl, [(0.09, zf + 0.12 * a), (0.09, zf + 0.45 * a)], -0.4)
    corsa(m, pl, [(0.10, zf + 0.44 * a), (0.25, zf + 0.46 * a), (0.28, zf + 0.52 * a)], -0.4)
    dentelli(m, pl, zf + 0.15 * a, zf + 0.44 * a, 0.09, 0.24, dente)
    corsa(corn, pl, [(0.25, zf + 0.50 * a), (sporto - 0.14, zf + 0.54 * a), (sporto - 0.12, zf + 0.56 * a), (sporto - 0.12, zf + 0.72 * a), (sporto - 0.09, zf + 0.74 * a), (sporto - 0.02, zf + 0.88 * a), (sporto, zf + 0.92 * a), (sporto, zf + a)], -0.4)
    corsa(cima, pl, [(sporto, zf + a - 0.004), (sporto - 0.03, zf + a + 0.02), (0.0, zf + a + 0.12)], -0.4)


def scritta(testo, x0, x1, z, alto, d):
    """capitali incise: occupano da x0 a x1 e sono alte `alto` (kit.inscription tiene la forma del carattere, qui serve quella vera)."""
    preso, P, add = [], kit.P, kit.add
    kit.P, kit.add = (lambda x, zz, dd: (x, zz, dd)), (lambda m, v, f: preso.append((v, f)))
    kit.inscription(testo, x0, x1, 0.0, 99.0, d, LE, 2)
    kit.P, kit.add = P, add
    (v, f), = preso
    h = max(p[1] for p in v) - min(p[1] for p in v)
    kit.add(LE, [kit.P(x, z + zz * alto / h, dd) for x, zz, dd in v], f)


def primo_cornicione(D, B_, sol):
    pl = intera(BASSA)
    sol(True)
    box(CO, -3.9, 3.9, 10.96, 13.0, -0.5, 1.13)
    sol(False)
    trabeazione(pl, 10.95, 0.68, ME, M, CO, MU, 0.19, 12.50, 0.67, 0.65)
    for i in range(7):                                     # soffitto intagliato dell'architrave, fra le due colonne
        posa(FI, B_["foglia_soffitto"], -2.1 + 0.7 * i, 10.96, 0.68, 0.62, 1, inc=math.pi / 2)
    for q in (0.22, 1.08):
        box(ME, -2.72, 2.72, 10.92, 10.97, q - 0.04, q + 0.04)
    scritta("LVPIENSIVM", -CF - 1.12, -CF + 1.12, 12.06, 0.31, 0.028)
    scritta("PATRONÆ", -6.78, -4.72, 12.06, 0.32, 0.028)


# ---- attico e frontone spezzato con lo stemma -----------------------------------------------------------------------------
def attico(D, S, B_, sol):
    pl = intera(ATTICO)
    sol(True)
    box(MA, -13.6, 13.6, 13.1, 16.73, -2.3, AMURO)
    sol(False)
    for s in (-1, 1):
        q = due([(4.40, AMURO)] + ATTICO[6:], s)
        corsa(CA, q, [(0.18, 13.0), (0.18, 13.92), (0.26, 13.98), (0.26, 14.08)], -0.6)
        corsa(MU, q, [(0.26, 14.07), (0.05, 14.34), (0.0, 14.38)], -0.6)
    corsa(MA, pl, [(0.0, 13.9), (0.0, 16.42)], -0.6)
    corsa(MB, pl, [(0.0, 16.36), (0.06, 16.43), (0.14, 16.52), (0.14, 16.64), (0.05, 16.72), (0.0, 16.74)], -0.6)
    for s in (-1, 1):
        for a, b in ((4.60, 6.72), (9.20, 11.55)):
            c = s * (a + b) / 2
            riquadro(MB, MA, c, (b - a) / 2, 14.98, 15.95, AMURO + 0.02, 0.09, 0.05)
        for a, b, d in ((2.78, 3.86, 0.86), (7.20, 8.52, 0.36), (12.22, 13.45, 0.36)):
            box(MB, *X(s, a, b), 14.78, 16.2, d - 0.05, d + 0.03)
        # pilastrini dietro lo stemma e la transenna
        for a, b in ((1.50, 1.72), (1.92, 2.14)):
            box(MB, *X(s, a, b), 14.5, 16.4, -0.2, 0.10)
        c = s * 0.98
        box(SA, *X(s, 0.52, 1.45), 15.18, 16.36, AMURO - 0.02, AMURO + 0.02)
        riquadro(MB, None, c, 0.42, 15.22, 16.32, 0.02, 0.06, 0.05)
        for i in range(2):
            for j in range(4):
                x, z = c - 0.21 + 0.42 * i, 15.36 + 0.275 * j
                arco(MB, x, z, 0.155, 0.155, 0.045, 0.0, 0.05, n=8, t1=2 * math.pi)
    # frontone spezzato, tondo
    R, zc, a0, a1 = 5.79, 9.62, math.asin(4.55 / 5.79), math.asin(1.40 / 5.79)
    for s in (-1, 1):
        ang = [a0 + (a1 - a0) * i / 12 for i in range(13)]
        arc = lambda r: [(s * r * math.sin(t), zc + r * math.cos(t)) for t in ang]
        # da sinistra a destra per sagoma()
        lin = arc(R) if s < 0 else arc(R)[::-1]
        sagoma(CA, lin, [(-0.56, 1.18), (-0.50, 1.24), (-0.27, 1.26), (-0.27, 1.55), (-0.20, 1.58), (-0.16, 1.74), (0.0, 1.80), (0.02, 1.74)], 0.0, 0.10)
        sagoma(OM, lin, [(-0.49, 1.15), (-0.49, 1.27), (-0.28, 1.27), (-0.28, 1.15)], 0.0, 0.10)
        sagoma(MU, lin, [(0.015, 1.76), (0.05, 0.16)], 0.0, 0.10)
        n = 19
        for i in range(n):
            t = a0 + (a1 - a0) * (i + 0.5) / n
            x, z = s * (R - 0.385) * math.sin(t), zc + (R - 0.385) * math.cos(t)
            if z < 13.36:
                continue
            c_, s_ = math.cos(t), math.sin(t) * s
            e, g = 0.075, 0.095
            prisma(CA, [(x + a * c_ + b * s_, z - a * s_ + b * c_) for a, b in ((-e, -g), (e, -g), (e, g), (-e, g))], 1.20, 1.42)
        dentro = [(x, z) for x, z in arc(R - 0.50) if z > 13.14]
        timp = [(s * 0.0, 13.12)] + [(dentro[0][0], 13.12)] + dentro + [(s * 1.18, 13.9), (0.0, 13.9)]
        prisma(CO, timp, 0.1, 0.98)
        cur = curva([(s * 1.55, 13.22), (s * 2.05, 13.55), (s * 2.55, 13.42), (s * 2.72, 13.80), (s * 2.30, 14.02)], 4)   # girali ai lati del cartiglio
        nastro(FC, cur, [0.24 - 0.008 * k for k in range(len(cur))], 0.9, 1.22)
        ricciolo(FC, s * 2.38, 13.78, 0.24, 0.9, 1.26, s, 0.05)
        ricciolo(FC, s * 3.12, 13.42, 0.20, 0.9, 1.20, -s, 0.05)
        nastro(FC, curva([(s * 2.62, 13.36), (s * 3.00, 13.66), (s * 3.45, 13.36), (s * 3.95, 13.24)], 4), 0.13, 0.9, 1.16)
        posa(FC, D["foglia_su"], s * 1.92, 13.85, 0.96, 0.60, s, giro=-s * 0.6)
    # cartiglio a campana sotto lo stemma, coperto di squame, coi rotoli ai piedi
    sol(True)
    box(MB, -0.62, 0.62, 13.1, 14.82, 0.1, 1.05)
    sol(False)
    mezzo = curva([(0.50, 14.80), (0.55, 14.40), (0.72, 13.98), (1.08, 13.60), (1.58, 13.30), (1.62, 13.16)], 4)
    prisma(MB, [(x, z) for x, z in mezzo] + [(-x, z) for x, z in mezzo[::-1]], 0.6, 1.24)
    for q in (-1, 1):
        nastro(FC, [(q * x, z) for x, z in mezzo[:-2]], 0.12, 1.1, 1.40)
        ricciolo(FC, q * 1.42, 13.36, 0.19, 0.95, 1.44, q, 0.05)
        ricciolo(FC, q * 0.42, 14.58, 0.15, 1.0, 1.42, -q, 0.04)
    for j in range(8):                                     # squame
        z = 13.28 + 0.145 * j
        w = min(next((x for x, zz in mezzo if zz <= z), 0.5) - 0.12, 1.22)
        n = max(1, round(2 * w / 0.20))
        for k in range(n):
            x = -w + 2 * w * (k + 0.5) / n
            prisma(FC, [(x - 0.095, z + 0.13), (x - 0.075, z + 0.03), (x, z), (x + 0.075, z + 0.03), (x + 0.095, z + 0.13)], 1.22, 1.275)
    posa(FC, B_["conchiglia"], 0.0, 14.55, 1.25, 0.62)
    corsa(MB, [(-0.62, 0.2), (-0.62, 1.42), (0.62, 1.42), (0.62, 0.2)], [(0.0, 14.72), (0.06, 14.80), (0.16, 14.92), (0.16, 15.02), (0.0, 15.08)], -0.6)
    stemma(D, S, B_)


def stemma(D, S, B_):
    """la lupa sotto il leccio coronato."""
    d = 0.95
    posa(FC, D["lupa"], 0.05, 15.06, d, 0.90)
    for i in range(9):                                     # tronco a fascio, che si apre verso la chioma
        az = 2 * math.pi * i / 9
        c, s_ = math.sin(az), math.cos(az)
        tube(FC, (0.05 + 0.10 * c, 15.95, d - 0.06 + 0.10 * s_), (0.05 + 0.15 * c, 16.30, d + 0.15 * s_), 0.07, 0.065, seg=5)
        tube(FC, (0.05 + 0.15 * c, 16.30, d + 0.15 * s_), (0.05 + 0.42 * c, 16.66, d + 0.42 * s_), 0.065, 0.09, seg=5)
    lathe(FC, 0.05, d, 0.0, [(16.50, 0.28), (16.60, 0.50), (16.78, 0.56), (17.00, 0.50), (17.20, 0.38), (17.38, 0.30)], seg=12)
    for z, q, n, g in ((16.66, 0.52, 11, 0.155), (16.84, 0.54, 11, 0.155), (17.01, 0.47, 10, 0.145), (17.17, 0.39, 9, 0.125)):        # chioma a grosse foglie, come una pigna
        for i in range(n):
            az = 2 * math.pi * (i + 0.5 * (n % 2) + 7 * z) / n
            c, s_ = math.sin(az), math.cos(az)
            tube(FC, (0.05 + q * 0.86 * c, z - 0.07, d + q * 0.86 * s_), (0.05 + (q + 0.07) * c, z + 0.09, d + (q + 0.07) * s_), g, g * 0.30, seg=6)
    lathe(FC, 0.05, d, 0.0, [(17.30, 0.30), (17.36, 0.40), (17.45, 0.42), (17.50, 0.37), (17.60, 0.42), (17.62, 0.30)], seg=12)
    for i in range(8):                                     # corona: fioroni
        az = 2 * math.pi * i / 8
        c, s_ = math.sin(az), math.cos(az)
        tube(FC, (0.05 + 0.40 * c, 17.56, d + 0.40 * s_), (0.05 + 0.46 * c, 17.78, d + 0.46 * s_), 0.07, 0.06, seg=5)
        prima = volto(0.05, d, az)
        posa(FC, D["rosa"], 0.0, 17.84, 0.43, 0.28)
        kit.frame[:] = prima




# ---- secondo ordine -----------------------------------------------------------------------------------------------------
CS, ZF = 5.57, (17.30, 20.20)
RF, ZA = 1.28, 20.80                                       # finestrone: mezza luce e centro dell'arco


def secondo_ordine(D, S, B_, sol):
    sol(True)
    box(MA, -9.0, 9.0, 16.7, 27.0, -2.3, -0.95)
    for s in (-1, 1):
        box(MA, *X(s, RF, 4.0), 16.7, ZA, -1.0, AMURO)
        a, b = X(s, 4.0, 7.12)
        muro_forato(MA, a, b, 16.7, 25.0, [(s * CS - 0.64, ZF[0]), (s * CS + 0.64, ZF[0]), (s * CS + 0.64, ZF[1]), (s * CS - 0.64, ZF[1])], -1.0, AMURO)
        box(MA, *X(s, 7.12, FINE), 16.7, 25.0, -2.3, -0.05)
        box(NA, *X(s, CS - 0.7, CS + 0.7), 17.2, 20.3, -0.6, AMURO - 0.26)
    box(MA, -4.0, 4.0, 16.7, 17.15, -1.0, AMURO)
    arco_muro(MA, 0.0, ZA, RF, -4.0, 4.0, 25.0, -1.0, AMURO, n=16)
    sol(False)
    for s in (-1, 1):
        x = s * XK
        corsa(MB, due([(2.62, AMURO), (2.62, 0.10), (4.01, 0.10), (4.01, AMURO)], s), [(0.05, 16.70), (0.10, 16.76), (0.09, 16.84), (0.04, 16.88), (0.05, 16.95), (0.0, 17.0)], -0.3)
        corsa(MB, due([(7.12, AMURO), (7.12, 0.10), (7.47, 0.10), (7.47, 0.24), (8.35, 0.24), (8.35, 0.10), (8.60, 0.10), (8.60, -0.05)], s), [(0.05, 16.70), (0.10, 16.76), (0.09, 16.84), (0.04, 16.88), (0.05, 16.95), (0.0, 17.0)], -0.3)
        box(MB, *X(s, 2.75, 3.87), 16.70, 16.80, -0.2, 0.92)
        lathe(MB, x, 0.36, 0.0, [(16.78, 0.53), (16.80, 0.555), (16.87, 0.56), (16.91, 0.50), (16.96, 0.51), (17.00, 0.48), (17.02, 0.45)], seg=20)
        fusto(MB, SA, x, 0.36, 16.99, 23.86, 0.44, 0.385, 16.99, n=20)
        capitello_tondo(D, FC, x, 0.36, 0.385, 23.96, 24.95, "foglia_su")
        for x0, x1, d, n in ((2.62, 2.98, 0.10, 3), (3.64, 4.01, 0.10, 3), (7.12, 7.47, 0.10, 3), (7.47, 8.35, 0.24, 6), (8.35, 8.60, 0.10, 2)):
            scanalata(MB, SA, *X(s, x0, x1), d, 17.0, 23.90, n, 17.0)
        for x0, x1, d, l in ((2.62, 2.98, 0.10, (0.2, 0)), (3.64, 4.01, 0.10, (0, 0.2)), (7.12, 7.47, 0.10, (0.2, 0)), (7.47, 8.35, 0.24, (0.14, 0.14)), (8.35, 8.60, 0.10, (0, 0.15))):
            capitello(D, FC, *X(s, x0, x1), d, 23.93, 24.95, lati=l if s > 0 else l[::-1], foglia="foglia_su")
        campata_alta(D, S, B_, s)
        ala(D, s, sol)
    finestrone(D, B_)
    pl = intera(ALTA)
    trabeazione(pl, 24.95, 0.36, MB, MA, CA, MU, 0.18, 25.98, 0.67, 0.70)
    scritta("IRENE", -6.72, -4.58, 25.64, 0.38, AMURO + 0.028)
    scritta("VIRGINI. ET", -2.50, 1.78, 25.64, 0.38, AMURO + 0.028)
    scritta("MARTIRI", 4.16, 6.92, 25.64, 0.38, AMURO + 0.028)


def campata_alta(D, S, B_, s):
    """finestra finta col cappello spezzato e il grembiule; sopra la tabella coi riccioli; in cima la fascia di festoni e cherubini."""
    c, d = s * CS, AMURO
    (z0, z1), h = ZF, 0.64
    anello(MB, [(c - h, z0), (c + h, z0), (c + h, z1), (c - h, z1)], [(c - h - 0.17, z0 - 0.10), (c + h + 0.17, z0 - 0.10), (c + h + 0.17, z1 + 0.16), (c - h - 0.17, z1 + 0.16)], [(0, d - 0.28), (0, d + 0.04), (0.5, d + 0.06), (0.55, d + 0.10), (1, d + 0.10), (1, d - 0.05)])
    cornicetta(MB, c, 0.90, 17.08, 17.22, 0.10, d + 0.03)
    for q in (-1, 1):
        ricciolo(FC, c + q * 0.92, 20.05, 0.12, d - 0.02, d + 0.10, q, 0.03)             # orecchie lunghe
        nastro(FC, curva([(c + q * 0.98, 19.95), (c + q * 0.93, 19.5), (c + q * 0.98, 18.9), (c + q * 0.90, 18.3)], 4), 0.10, d - 0.02, d + 0.07)
        ricciolo(FC, c + q * 0.90, 18.18, 0.09, d - 0.02, d + 0.08, -q, 0.03)
        ricciolo(FC, c + q * 0.62, 16.98, 0.11, d - 0.02, d + 0.08, q, 0.03)             # grembiule
        nastro(FC, curva([(c + q * 0.55, 16.90), (c + q * 0.30, 16.84), (c + q * 0.26, 17.02)], 3), 0.07, d - 0.02, d + 0.07)
        box(MB, *sorted((c + q * 0.62, c + q * 1.16)), 20.56, 20.68, d - 0.05, d + 0.18)  # cappello: due pezzi di cornice
        box(MB, *sorted((c + q * 0.66, c + q * 1.10)), 20.38, 20.56, d - 0.05, d + 0.10)
        ricciolo(FC, c + q * 0.36, 20.62, 0.11, d - 0.02, d + 0.10, -q, 0.03)
    disc(FC, c, 17.02, 0.20, d - 0.02, d + 0.06, seg=10)
    arc = [(c + x, z) for x, z in curva([(-1.20, 20.70), (-0.92, 21.02), (-0.50, 21.28), (0.0, 21.38), (0.50, 21.28), (0.92, 21.02), (1.20, 20.70)], 3)]
    sagoma(MB, arc, [(-0.17, 0.08), (-0.09, 0.12), (-0.09, 0.19), (0.0, 0.24), (0.02, 0.05)], d, -0.1)
    prisma(MB, [(c - 0.16, 20.40), (c + 0.16, 20.40), (c + 0.20, 21.24), (c - 0.20, 21.24)], d - 0.05, d + 0.10)
    # tabella
    riquadro(MB, MB, c, 0.44, 22.16, 22.74, d + 0.04, 0.05, 0.04)
    box(MB, c - 0.52, c + 0.52, 22.06, 22.88, d - 0.05, d + 0.04)
    cornicetta(MB, c, 0.80, 22.88, 23.12, 0.13, d + 0.02)
    for q in (-1, 1):
        ricciolo(FC, c + q * 0.64, 22.52, 0.08, d - 0.02, d + 0.08, q, 0.02)
        nastro(FC, [(c + q * 0.58, 22.86), (c + q * 0.68, 22.60)], 0.06, d - 0.02, d + 0.07)
        ricciolo(FC, c + q * 0.30, 21.92, 0.10, d - 0.02, d + 0.08, -q, 0.02)
        nastro(FC, curva([(c + q * 0.50, 22.05), (c + q * 0.44, 21.80), (c + q * 0.12, 21.74)], 3), 0.06, d - 0.02, d + 0.07)
        ricciolo(FC, c + q * 0.16, 23.24, 0.09, d - 0.02, d + 0.10, q, 0.02)
        ricciolo(FC, c + q * 0.40, 23.19, 0.07, d - 0.02, d + 0.09, -q, 0.02)
        festone(D, FC, *sorted((c + q * 0.24, c + q * 1.30)), 24.46, 0.34, d + 0.02, 0.175, seg=4, anelli=7)
    box(MB, c - 1.50, c + 1.50, 23.76, 23.84, d - 0.05, d + 0.06)
    posa(FC, S["testina"], c, 24.40, d + 0.05, 1.05)


def ala(D, s, sol):
    """ala curva fra il secondo ordine e il pilastrino di testa."""
    cur = curva([(9.15, 23.10), (9.12, 22.0), (9.20, 20.8), (9.50, 19.7), (10.0, 18.45), (10.5, 17.75), (11.0, 17.25), (11.5, 16.95), (12.05, 16.85)], 3)
    pts = [(s * x, z) for x, z in cur]
    poli = [(s * 9.0, 16.7), (s * 9.0, 23.10)] + pts + [(s * 12.05, 16.7)]
    sol(True)
    for (xa, za), (xb, zb) in zip(cur[6:], cur[7:]):       # a fette: il profilo è concavo
        if xb - xa > 0.01:
            prisma(MA, [(s * xa, 16.7), (s * xb, 16.7), (s * xb, zb), (s * xa, za)], -1.1, AMURO)
    sol(False)
    prisma(MA, poli[:2] + pts[:7] + [(s * cur[6][0], 16.7)], -1.1, AMURO)
    nastro(CA, pts, 0.13, -1.14, AMURO + 0.09)
    nastro(MB, [(x - s * 0.13, z - 0.16) for x, z in pts[3:]], 0.09, -0.3, AMURO + 0.05)
    ricciolo(MB, s * 9.22, 23.16, 0.16, -1.1, AMURO + 0.10, s, 0.03)
    # pilastrino di testa
    sol(True)
    box(MA, *X(s, 12.25, 13.42), 16.7, 17.62, -1.3, 0.18)
    sol(False)
    corsa(CA, due([(12.25, -1.3), (12.25, 0.18), (13.42, 0.18), (13.42, -1.3)], s), [(0.0, 17.55), (0.05, 17.60), (0.13, 17.70), (0.13, 17.80), (0.0, 17.88)], -0.55)
    lastra(MU, due([(12.2, -1.35), (12.2, 0.2), (13.47, 0.2), (13.47, -1.35)], s)[::-1], 17.80, 17.89)


def finestrone(D, B_):
    d = AMURO
    box(VE, -RF - 0.05, RF + 0.05, 17.0, 22.2, -0.75, -0.50)
    for x in (-0.64, 0.0, 0.64):              # telaio di ferro: quattro colonne di vetri
        z = ZA + math.sqrt(max(0.0, RF * RF - x * x))
        e = 0.035 if x == 0 else 0.02
        box(PI, x - e, x + e, 17.15, z if x == 0 else ZA, -0.52, -0.46)
    for k in range(7):
        z = 17.15 + (ZA - 17.15) * k / 6
        box(PI if k else FE, -RF, RF, z - 0.022, z + 0.022, -0.52, -0.46)
    for a in (0.55, 1.05, 2.09, 2.59):                     # raggi dell'arco
        tube(PI, (0.0, ZA, -0.48), (RF * math.cos(a), ZA + RF * math.sin(a), -0.48), 0.018, seg=4)
    arco(PI, 0.0, ZA, 0.55, 0.55, 0.03, -0.52, -0.46, n=12)
    arco(PI, 0.0, ZA, RF, RF, 0.06, -0.55, -0.42, n=16)
    for r0, l, e in ((RF + 0.32, 0.17, 0.13), (RF + 0.17, 0.17, 0.08)):
        arco(MB, 0.0, ZA, r0, r0, l, d - 0.03, d + e, n=20)
    cornicetta(MB, 0.0, 2.02, 16.80, 17.02, 0.13, d + 0.05)
    for s in (-1, 1):
        c = s * 1.66
        scanalata(MB, SA, *X(s, 1.36, 1.96), d + 0.16, 17.02, 19.86, 4, 17.02)
        for z, h, e in ((19.86, 0.10, 0.20), (19.96, 0.14, 0.26), (20.76, 0.10, 0.20), (20.86, 0.16, 0.27)):
            box(MB, c - 0.32 - (e - 0.18), c + 0.32 + (e - 0.18), z, z + h, d - 0.05, d + e)
        box(MB, c - 0.27, c + 0.27, 20.10, 20.76, d - 0.05, d + 0.16)
        for q in (-1, 0, 1):
            box(MB, c + q * 0.17 - 0.05, c + q * 0.17 + 0.05, 20.18, 20.70, d + 0.16, d + 0.20)
        mensola(FC, c + s * 0.12, 21.10, 22.50, 0.36, d, 0.42)
        posa(FC, D["foglia_su"], c + s * 0.12, 21.30, d + 0.20, 0.50, 1, kz=0.75)
        posa(FC, B_["testina_piccola"], c + s * 0.12, 22.10, d + 0.32, 0.62)
        box(MB, c + s * 0.12 - 0.27, c + s * 0.12 + 0.27, 22.48, 23.0, d - 0.05, d + 0.40)
        posa(FC, D["rosa"], s * 1.28, 22.20, d, 0.30)
    box(MB, -2.0, 2.0, 22.50, 22.62, d - 0.05, d + 0.14)
    box(MB, -2.0, 2.0, 22.62, 23.0, d - 0.05, d + 0.10)
    mensola(MB, 0.0, 21.98, 23.02, 0.28, d, 0.42)
    cornicetta(MB, 0.0, 2.04, 22.96, 23.26, 0.20, d + 0.30, 0.06)
    timpanetto(MB, CA, 0.0, 23.26, 2.24, 0.96, 0.52, 0.15, False, d=d, dente=0.075)
    prisma(MB, [(-0.17, 23.24), (0.17, 23.24), (0.17, 23.92), (-0.17, 23.92)], d, d + 0.38)
    box(MB, -0.24, 0.24, 23.24, 23.36, d, d + 0.46)
    sagoma(MB, [(-0.42, 24.06), (0.0, 24.25), (0.42, 24.06)], [(-0.15, 0.30), (-0.08, 0.50), (0.0, 0.60), (0.012, 0.3)], d, -0.05)
    for q in (-1, 1):
        ricciolo(FC, q * 0.44, 23.42, 0.13, d + 0.1, d + 0.30, q, 0.03)


# ---- coronamento --------------------------------------------------------------------------------------------------------
CIMA, PEND = 31.0, 0.41


def rampante(mat, x0, x1, prof, piano, dietro, s):
    """pezzo di cornice in pendenza, coi capi a piombo: prof = [(quanto sotto la linea del tetto, sporgenza)] dal basso in alto."""
    giro = list(prof) + [(prof[-1][0], None), (prof[0][0], None)]
    n = len(giro)
    v = [kit.P(s * x, CIMA - PEND * x + h, dietro if e is None else piano + e) for x in (x0, x1) for h, e in giro]
    f = [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)] + [list(range(n)), list(range(n, 2 * n))[::-1]]
    kit.add(mat, v, f if s > 0 else [q[::-1] for q in f])


def coronamento(D, S, B_, sol):
    zl = lambda x: CIMA - PEND * abs(x)
    sol(True)
    prisma(MA, [(-FINE - 0.1, 26.8), (FINE + 0.1, 26.8), (FINE + 0.1, zl(FINE) - 0.3), (0.0, zl(0) - 0.3), (-FINE - 0.1, zl(FINE) - 0.3)], -1.2, AMURO)
    sol(False)
    P1 = [(-0.80, 0.02), (-0.72, 0.09), (-0.68, 0.10), (-0.42, 0.10), (-0.40, 0.26)]
    P2 = [(-0.41, 0.25), (-0.38, 0.50), (-0.24, 0.52), (-0.22, 0.56), (-0.10, 0.66), (-0.06, 0.68), (0.0, 0.68)]
    for s in (-1, 1):
        for x0, x1, piano in ((0.0, 9.80, AMURO), (2.45, 4.54, 0.72)):
            rampante(MB, x0, x1 - (0.42 if x1 > 9 else 0.0), P1, piano, -1.2, s)
            rampante(OA, x0, x1 - (0.42 if x1 > 9 else 0.0), [(-0.67, 0.05), (-0.67, 0.115), (-0.43, 0.115), (-0.43, 0.05)], piano, -1.2, s)
            rampante(CA, x0, x1, P2, piano, -1.2, s)
            rampante(MU, x0, x1 + 0.0, [(-0.004, 0.66), (0.045, 0.10)], piano, -1.2, s)
            n = round((x1 - x0) / 0.19)
            for i in range(n):
                x = x0 + (x1 - x0) * (i + 0.5) / n
                if x > 9.3 or (piano < 0 and 2.2 < x < 4.4):
                    continue
                a, b = x - 0.058, x + 0.058
                prisma(MB, [(s * a, zl(a) - 0.67), (s * b, zl(b) - 0.67), (s * b, zl(b) - 0.43), (s * a, zl(a) - 0.43)], piano + 0.08, piano + 0.22)
        # risalto sopra la colonna, con lo specchio
        prisma(MB, [(s * 2.72, 26.85), (s * 3.90, 26.85), (s * 3.90, zl(3.90) - 0.6), (s * 2.72, zl(2.72) - 0.6)], -0.2, 0.55)
        prisma(MB, [(s * 2.92, 26.85), (s * 3.70, 26.85), (s * 3.70, zl(3.70) - 0.6), (s * 2.92, zl(2.92) - 0.6)], 0.5, 0.72)
        prisma(MA, [(s * 3.05, 27.20), (s * 3.57, 27.20), (s * 3.57, 28.50), (s * 3.05, 28.50)], 0.7, 0.745)
        box(BU, *X(s, 1.47, 1.83), 27.06, 27.44, AMURO - 0.05, AMURO + 0.012)
        riquadro(MB, None, s * 1.65, 0.18, 27.07, 27.43, AMURO, 0.05, 0.03)
        festone(D, FC, *sorted((s * 0.72, s * 2.60)), 28.44, 0.36, AMURO + 0.02, 0.17, seg=4, anelli=10)
        for x, zp, zf, k in ((XK + 0.05, 30.55, 32.95, 1.0), (7.87, 28.35, 30.76, 1.0)):
            sol(True)
            box(MB, s * x - 0.40, s * x + 0.40, zl(x) - 0.4, zp - 0.10, -0.35, 0.45)
            sol(False)
            corsa(CA, [(s * x - 0.40, -0.35), (s * x - 0.40, 0.45), (s * x + 0.40, 0.45), (s * x + 0.40, -0.35)], [(0.0, zp - 0.22), (0.05, zp - 0.16), (0.12, zp - 0.10), (0.12, zp - 0.02), (0.0, zp + 0.02)], -0.4)
            corsa(CA, [(s * x + 0.40, -0.30), (s * x + 0.40, -0.35), (s * x - 0.40, -0.35), (s * x - 0.40, -0.30)], [(0.0, zp - 0.22), (0.05, zp - 0.16), (0.12, zp - 0.10), (0.12, zp - 0.02), (0.0, zp + 0.02)], -0.4)
            pinnacolo(s * x, 0.05, zp, zf - zp)
    # stemma coronato nel timpano
    d = AMURO
    ov = [(0.0, 28.80), (0.30, 28.74), (0.56, 28.80), (0.60, 28.50), (0.55, 28.10), (0.60, 27.80), (0.42, 27.42), (0.0, 27.15)]
    anello(FC, specchia([(x * 0.86, 27.98 + (z - 27.98) * 0.86) for x, z in ov]), specchia([(x * 1.12, 27.98 + (z - 27.98) * 1.10) for x, z in ov]), [(0, d), (0, d + 0.16), (0.5, d + 0.21), (1, d + 0.14), (1, d - 0.02)])
    prisma(FC, specchia([(x * 0.90, 27.98 + (z - 27.98) * 0.90) for x, z in ov]), d - 0.05, d + 0.12)
    for q in (-1, 1):
        ricciolo(FC, q * 0.74, 28.72, 0.17, d - 0.02, d + 0.20, q, 0.04)
        ricciolo(FC, q * 0.72, 27.82, 0.12, d - 0.02, d + 0.16, -q, 0.04)
        nastro(FC, curva([(q * 0.60, 27.55), (q * 0.40, 27.12), (q * 0.75, 27.05), (q * 1.05, 27.12)], 4), 0.09, d - 0.02, d + 0.10)
        ricciolo(FC, q * 1.05, 27.02, 0.09, d - 0.02, d + 0.10, q, 0.03)
        ricciolo(FC, q * 2.62, 28.50, 0.11, d - 0.02, d + 0.14, q, 0.03)
    lathe(FC, 0.0, d + 0.10, 0.0, [(28.98, 0.40), (29.04, 0.52), (29.14, 0.52), (29.18, 0.46), (29.34, 0.55), (29.36, 0.35)], seg=14)
    for i in range(7):
        az = math.pi * (i / 6 - 0.5)
        x, q = 0.54 * math.sin(az), d + 0.10 + 0.50 * math.cos(az)
        posa(FC, D["rosa"], x, 29.52, q - 0.06, 0.24)
        tube(FC, (x, 29.30, q), (x, 29.50, q), 0.05, seg=5)
    # dado in cima, pigna di foglie, croce di ferro
    box(MB, -0.55, 0.55, 30.6, 31.56, -0.75, 0.45)
    corsa(CA, [(-0.55, -0.75), (-0.55, 0.45), (0.55, 0.45), (0.55, -0.75)], [(0.0, 31.42), (0.06, 31.48), (0.17, 31.58), (0.17, 31.68), (0.0, 31.73)], -0.55)
    corsa(CA, [(0.55, -0.70), (0.55, -0.75), (-0.55, -0.75), (-0.55, -0.70)], [(0.0, 31.42), (0.06, 31.48), (0.17, 31.58), (0.17, 31.68), (0.0, 31.73)], -0.55)
    q = -0.15
    lathe(MU, 0.0, q, 0.0, [(31.68, 0.50), (31.90, 0.52), (32.12, 0.47), (32.34, 0.33), (32.48, 0.12)], seg=14)
    for j, (z, r) in enumerate(((31.86, 0.50), (32.04, 0.49), (32.22, 0.41), (32.36, 0.28))):
        n = 12 - 2 * (j // 2)
        for i in range(n):
            prima = volto(0.0, q, 2 * math.pi * (i + 0.5 * (j % 2)) / n)
            scultura.punte(CA, 0.0, 0.0, z, r * 0.96, 1, 0.105, 0.075)
            kit.frame[:] = prima
    croce(q)


def pinnacolo(x, d, z, h):
    """balaustro alto coi giri di foglie e la fiaccola in cima."""
    pr = [(0.0, 0.24), (0.03, 0.27), (0.07, 0.20), (0.10, 0.24), (0.17, 0.25), (0.23, 0.19), (0.27, 0.22), (0.34, 0.19), (0.38, 0.15), (0.42, 0.18), (0.50, 0.14), (0.54, 0.16), (0.62, 0.11), (0.70, 0.10), (0.745, 0.11),
          (0.755, 0.21), (0.79, 0.21), (0.80, 0.12), (0.86, 0.16), (0.92, 0.14), (0.97, 0.07), (1.0, 0.02)]
    lathe(CA, x, d, z, [(t * h, r) for t, r in pr], seg=9)


def croce(d):
    """croce di ferro battuto: due aste per braccio legate da una treccia di losanghe."""
    z0, z1, zb, b = 32.4, 34.9, 34.05, 0.85
    for q in (-1, 1):
        box(FE, q * 0.10 - 0.018, q * 0.10 + 0.018, z0, z1 - 0.12, d - 0.018, d + 0.018)
        box(FE, -b + 0.12, b - 0.12, zb + q * 0.10 - 0.018, zb + q * 0.10 + 0.018, d - 0.018, d + 0.018)
    n = 9
    for i in range(n):
        za, zc = z0 + 0.1 + (z1 - z0 - 0.3) * i / n, z0 + 0.1 + (z1 - z0 - 0.3) * (i + 1) / n
        for q in (-1, 1):
            tube(FE, (q * 0.10, za, d), (-q * 0.10, zc, d), 0.013, seg=4)
    for i in range(6):
        xa, xb = -b + 0.15 + (2 * b - 0.3) * i / 6, -b + 0.15 + (2 * b - 0.3) * (i + 1) / 6
        for q in (-1, 1):
            tube(FE, (xa, zb + q * 0.10, d), (xb, zb - q * 0.10, d), 0.013, seg=4)
    for x, z, dx, dz in ((0.0, z1, 0, 1), (-b, zb, -1, 0), (b, zb, 1, 0)):
        for q in (-1, 1):
            tube(FE, (x - dx * 0.12 + dz * q * 0.10, z - dz * 0.12 + abs(dx) * q * 0.10, d), (x, z, d), 0.018, seg=4)


# ---- gradinata ----------------------------------------------------------------------------------------------------------
GRADI, PEDATA, ALZATA = 5, 0.35, ALZA / 5
FRONTE, LARGO = 4.35, 4.90                                 # ripiano: bordo davanti (d) e mezza larghezza


def sagrato(sol):
    for i in range(GRADI):
        z = -ALZATA * i
        a, f = LARGO + PEDATA * i, FRONTE + PEDATA * i
        lastra(GR, [(-a, -0.1), (a, -0.1), (a, f), (-a, f)], z - ALZATA - (0.12 if i == GRADI - 1 else 0.02), z - 0.055)
        lastra(GR, [(-a - 0.035, -0.1), (a + 0.035, -0.1), (a + 0.035, f + 0.035), (-a - 0.035, f + 0.035)], z - 0.055, z)
    # collisioni: ripiano e tre rampe lisce al posto dei gradini
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    a0, f0, k = LARGO, FRONTE, PEDATA * GRADI
    alto = [kit.P(x, 0.0, d) for x, d in ((-a0, -0.1), (a0, -0.1), (a0, f0), (-a0, f0))]
    basso = [kit.P(x, -ALZA - 0.02, d) for x, d in ((-a0 - k, -0.1), (a0 + k, -0.1), (a0 + k, f0 + k), (-a0 - k, f0 + k))]
    kit.add(GR, alto + basso, [[3, 2, 1, 0][::-1], [0, 3, 7, 4], [3, 2, 6, 7], [2, 1, 5, 6]])
    sol(False)
    scultura._COLL["add"] = vera
    for s in (-1, 1):
        x, d, r = s * 6.42, 5.86, 0.28                    # paracarri a otto lati
        ott = lambda q: [(x + q * r * math.cos(math.pi / 8 + math.pi * i / 4) / math.cos(math.pi / 8), d + q * r * math.sin(math.pi / 8 + math.pi * i / 4) / math.cos(math.pi / 8)) for i in range(8)]
        z = -ALZA
        sol(True)
        lastra(PI, ott(1.16)[::-1], z - 0.1, z + 0.34)
        lastra(PI, ott(1.0)[::-1], z + 0.34, z + 0.98)
        sol(False)
        lastra(PI, ott(1.12)[::-1], z + 0.98, z + 1.13)
        v = [kit.P(a, z + 1.13, b) for a, b in ott(1.12)] + [kit.P(x, z + 1.26, d)]
        kit.add(PI, v, [[i, (i + 1) % 8, 8] for i in range(8)] + [list(range(8))[::-1]])
        # corrimano di ferro al muro
        p = [(s * 4.72, 0.72, 0.16), (s * 4.95, 0.70, 0.16), (s * 6.05, -0.02, 0.16), (s * 6.18, -0.14, 0.16), (s * 6.08, -0.20, 0.16), (s * 6.02, -0.12, 0.16)]
        for a, b in zip(p, p[1:]):
            tube(FE, a, b, 0.018, seg=5)
        for a, b in (((s * 4.72, 0.72, 0.16), (s * 4.66, 0.62, 0.16)), ((s * 4.66, 0.62, 0.16), (s * 4.74, 0.60, 0.16)), ((s * 5.1, 0.60, 0.16), (s * 4.7, 0.20, 0.03)), ((s * 5.95, 0.05, 0.16), (s * 5.95, 0.05, 0.0))):
            tube(FE, a, b, 0.014, seg=4)


# ---- navata, cappelle, transetto, campanile (pianta di OpenStreetMap e ortofoto: dalla strada non si vedono) ------------
GRONDA = 22.30


def cornice_giro(pl, z, e=0.34, mat=CO, chiuso=True):
    """cornicione attorno a un poligono (x, d) in senso orario visto dall'alto."""
    prof = [(0.0, z - 0.62), (0.10, z - 0.55), (0.12, z - 0.30), (e * 0.8, z - 0.16), (e, z - 0.12), (e, z)]
    m = tuple((a + b) / 2 for a, b in zip(pl[-1], pl[0]))
    corsa(mat, [m, *pl, m] if chiuso else pl, prof, -0.4)


def tetto(base, colmo, z, h, fuori=0.30):
    """falde: base = quattro punti (x, d) in senso orario, colmo = due punti."""
    c = (sum(p[0] for p in base) / 4, sum(p[1] for p in base) / 4)
    b = [(x + math.copysign(fuori, x - c[0]), d + math.copysign(fuori, d - c[1])) for x, d in base]
    v = [kit.P(x, z, d) for x, d in b] + [kit.P(x, z + h, d) for x, d in colmo]
    vic = [min(range(2), key=lambda k: math.dist(p, colmo[k])) for p in b]
    f = []
    for i in range(4):
        j = (i + 1) % 4
        f.append([i, j, 4 + vic[j]] + ([4 + vic[i]] if vic[i] != vic[j] else []))
    kit.add(TE, v, f + [[3, 2, 1, 0]])
    for i in range(4):
        (x, d), k = b[i], colmo[vic[i]]
        if min(abs(x - k[0]), abs(d - k[1])) > 0.4:
            tube(TE, (x, z + 0.02, d), (k[0], z + h + 0.02, k[1]), 0.10, seg=5)
    tube(TE, (colmo[0][0], z + h + 0.02, colmo[0][1]), (colmo[1][0], z + h + 0.02, colmo[1][1]), 0.12, seg=5)


def finestra(c, z0, z1, w):
    box(BU, c - w, c + w, z0, z1, 0.0, 0.02)
    for a, b, p, q in ((c - w - 0.18, c - w, z0 - 0.1, z1 + 0.18), (c + w, c + w + 0.18, z0 - 0.1, z1 + 0.18), (c - w, c + w, z1, z1 + 0.18)):
        box(CO, a, b, p, q, 0.0, 0.09)
    box(CO, c - w - 0.28, c + w + 0.28, z0 - 0.24, z0 - 0.08, 0.0, 0.16)
    for x in (-w / 3, w / 3):
        box(FE, c + x - 0.02, c + x + 0.02, z0, z1, 0.02, 0.04)
    for k in range(1, 4):
        z = z0 + (z1 - z0) * k / 4
        box(FE, c - w, c + w, z - 0.02, z + 0.02, 0.02, 0.04)


def corpo(sol):
    N, C, T0, T1, T = 8.75, 13.5, -30.0, -45.5, (-21.3, 21.0)
    sol(True)
    for s in (-1, 1):
        box(FL, *X(s, N - 0.1, C), -ALZA, 12.3, T0, -2.0)                                 # cappelle
    box(FL, -N, N, 10.0, GRONDA, T0, -2.2)                                               # navata
    box(FL, T[0], T[1], -ALZA, GRONDA, T1, T0)                                           # transetto
    box(FL, -21.0, 5.0, -ALZA, 14.0, -55.9, T1)                                          # corpi dietro
    box(FL, 5.0, 24.8, -ALZA, 11.0, -55.9, T1)
    lastra(FL, [(20.9, -40.0), (24.8, T1), (20.9, T1)], -ALZA, 11.0)
    box(FL, 6.1, 10.7, 10.9, 40.0, -50.1, -45.6)                                         # campanile
    sol(False)
    for s in (-1, 1):
        prima = kit.frame[:]
        cx, cy, ux, uy, nx, ny = prima

        def fianco(x):                                     # t = quanto si va indietro dalla facciata, col segno del lato
            kit.frame[:] = [cx + s * x * ux, cy + s * x * uy, -s * nx, -s * ny, s * ux, s * uy]
        t = lambda y: sorted((s * y[0], s * y[1]))
        fianco(C)
        corsa(CO, [(p, 0.0) for p in t((2.0, 29.9))], [(0.0, 11.6), (0.10, 11.7), (0.14, 12.0), (0.30, 12.1), (0.30, 12.3), (0.0, 12.4)], -0.4)
        box(ZO, *t((2.2, 30.0)), -ALZA - 0.1, 0.4, -0.2, 0.06)
        for y in (2.4, 9.0, 15.6, 22.2, 28.9):
            box(FL, *t((y, y + 1.0)), 0.4, 11.65, -0.1, 0.12)
        for y in (6.2, 12.8, 19.4, 26.1):
            finestra(s * y, 7.4, 9.9, 0.70)
        fianco(N)
        corsa(CO, [(p, 0.0) for p in t((2.4, 30.2))], [(0.0, GRONDA - 0.75), (0.10, GRONDA - 0.65), (0.14, GRONDA - 0.35), (0.38, GRONDA - 0.2), (0.38, GRONDA), (0.0, GRONDA + 0.05)], -0.4)
        for y in (6.2, 12.8, 19.4, 26.1):
            finestra(s * y, 15.2, 19.0, 0.80)
        for y in (2.4, 9.1, 15.7, 22.3, 29.0):
            box(FL, *t((y, y + 0.9)), 12.3, GRONDA - 0.7, -0.1, 0.14)
        fianco(T[1] if s > 0 else -T[0])
        for y in (30.0, 44.4):
            box(FL, *t((y, y + 1.1)), -ALZA, GRONDA - 0.6, -0.1, 0.14)
        finestra(s * 37.8, 13.6, 18.2, 1.0)
        kit.frame[:] = prima
        box(TT, *X(s, N, C - 0.05), 12.28, 12.33, T0, -2.3)
        for y, r in ((23.8, 2.6), (15.4, 1.9), (8.6, 1.9)):                              # cupolette ribassate delle cappelle
            lathe(IN, s * 11.1, -y, 12.3, [(0.0, min(r, 2.25)), (0.35, min(r, 2.25)), (0.7, r * 0.72), (1.0, r * 0.38), (1.1, 0.12)], seg=14)
    prima = volto(0.0, T0, 0.0)                             # finestre del transetto verso la facciata
    for s in (-1, 1):
        finestra(s * 17.2, 14.6, 18.6, 0.9)
        for x in ((13.6, 14.6), (19.8, 20.9)):
            box(FL, *X(s, *x), 12.3, GRONDA - 0.6, -0.1, 0.14)
    kit.frame[:] = prima
    tr = [(T[0], T0), (T[1], T0), (T[1], T1), (T[0], T1)]
    cornice_giro(tr, GRONDA, 0.40)
    tetto(tr, [(T[0] + 7.7, (T0 + T1) / 2), (T[1] - 7.7, (T0 + T1) / 2)], GRONDA, 2.6, 0.35)
    v = [kit.P(*p) for p in ((-N - 0.35, GRONDA, -2.3), (N + 0.35, GRONDA, -2.3), (0, GRONDA + 2.6, -2.3), (-N - 0.35, GRONDA, T0 - 0.5), (N + 0.35, GRONDA, T0 - 0.5), (0, GRONDA + 2.6, -37.75), )]
    kit.add(TE, v, [[0, 1, 2], [1, 4, 5, 2], [3, 0, 2, 5], [0, 3, 4, 1], [4, 3, 5]])
    tube(TE, (0, GRONDA + 2.62, -2.3), (0, GRONDA + 2.62, -37.7), 0.12, seg=5)
    for x0, x1, z in ((-21.0, 5.0, 14.0), (5.0, 24.8, 11.0)):
        box(TT, x0 + 0.05, x1 - 0.05, z - 0.02, z + 0.03, -55.8, T1)
        corsa(CO, [(x1, T1 - 0.1), (x1, -55.9), (x0, -55.9), (x0, T1 - 0.1)], [(0.0, z - 0.2), (0.14, z - 0.1), (0.14, z + 0.05), (0.02, z + 0.1), (0.02, z + 0.7)], -0.28)
        prima = kit.frame[:]
        cx, cy, ux, uy, nx, ny = prima
        kit.frame[:] = [cx - 55.9 * nx, cy - 55.9 * ny, -ux, -uy, -nx, -ny]
        for i in range(4 if x1 < 10 else 3):
            finestra(-(x0 + (x1 - x0) * (i + 0.5) / (4 if x1 < 10 else 3)), 3.2, 5.6, 0.65)
            finestra(-(x0 + (x1 - x0) * (i + 0.5) / (4 if x1 < 10 else 3)), 7.6, 9.6, 0.60)
        kit.frame[:] = prima
    # campanile: due finestre ad arco per lato, una sull'altra
    tor = [(6.1, -45.6), (10.7, -45.6), (10.7, -50.1), (6.1, -50.1)]
    cornice_giro(tor, 40.0, 0.36)
    box(TT, 6.2, 10.6, 39.95, 40.05, -50.0, -45.7)
    for p, q in zip(tor, tor[1:] + tor[:1]):
        for z in (26.3, 33.2):
            corsa(CO, [p, q], [(0.0, z - 0.3), (0.14, z - 0.2), (0.18, z), (0.0, z + 0.12)], -0.3)
        h, prima = su_faccia(p, q)
        for u in (-1, 1):
            box(FL, *sorted((u * h, u * (h - 0.7))), 14.0, 39.4, -0.1, 0.10)
        for z0 in (27.6, 34.4):
            box(BU, -0.75, 0.75, z0, z0 + 2.6, 0.0, 0.02)
            kit.half_disc(BU, 0.0, z0 + 2.6, 0.75, 0.0, 0.02, seg=10)
            arco(CO, 0.0, z0 + 2.6, 0.95, 0.95, 0.20, 0.0, 0.10, n=12)
            for u in (-1, 1):
                box(CO, *sorted((u * 0.75, u * 0.95)), z0 - 0.1, z0 + 2.6, 0.0, 0.10)
            box(CO, -1.05, 1.05, z0 - 0.25, z0 - 0.08, 0.0, 0.18)
        kit.frame[:] = prima


def masse(sol):
    """collisioni della parte alta e delle colonne: scatole semplici e invisibili."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for x0, x1, z0, z1, d0, d1 in ((-4.0, -2.85, 0.7, 11.0, 0.0, 1.3), (2.85, 4.0, 0.7, 11.0, 0.0, 1.3), (-2.34, -1.62, 0.0, 7.4, 0.0, 0.62), (1.62, 2.34, 0.0, 7.4, 0.0, 0.62), (-1.42, 1.42, 0.0, 5.9, -0.9, -0.46),
                                   (-14.3, 14.3, 12.8, 13.2, -0.9, 0.9), (-4.4, 4.4, 13.1, 15.0, 0.0, 1.5), (-9.7, 9.7, 24.95, 26.8, -1.0, 0.5), (6.94, 9.4, -ALZA, 10.95, 0.0, 0.40), (-9.4, -6.94, -ALZA, 10.95, 0.0, 0.40),
                                   (11.97, 13.74, -ALZA, 10.95, 0.0, 0.40), (-13.74, -11.97, -ALZA, 10.95, 0.0, 0.40)):
        box(M, x0, x1, z0, z1, d0, d1)
    kit.add(M, *[(lambda v: (v, [[0, 1, 2], [1, 4, 5, 2], [3, 0, 2, 5]]))([kit.P(*p) for p in ((-9.1, GRONDA, -2.3), (9.1, GRONDA, -2.3), (0, GRONDA + 2.6, -2.3), (-9.1, GRONDA, -37), (9.1, GRONDA, -37), (0, GRONDA + 2.6, -37))])][0])
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    S, B_ = dict(scultura.santi()), dict(scultura.bestiario())
    D = figure_nuove({})
    primo_ordine(D, S, B_, sol)
    primo_cornicione(D, B_, sol)
    attico(D, S, B_, sol)
    secondo_ordine(D, S, B_, sol)
    coronamento(D, S, B_, sol)
    sagrato(sol)
    corpo(sol)
    masse(sol)
    ob = kit.build(ID)
    # da lontano muri, cornici e scanalature restano interi: si alleggeriscono solo statue e intagli
    ob["lod1_min"], ob["lod1_fermi"] = 1.45, ",".join(m for m in kit.COLORS if m.startswith("lsi_") and m not in (FI, FC, ST, BO, FE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.0012: ("rumore", 128, v, p)
    img = scultura.pietre_texture("lecce_irene_", 1639, {
        M: ("conci", 256, 11, 5, 0.040, 0.90, 0.045), MA: ("conci", 256, 11, 5, 0.030, 0.93, 0.040), FL: ("conci", 256, 13, 6, 0.045, 0.90, 0.045), ZO: ("conci", 256, 5, 3, 0.05, 0.86, 0.09), NI: ("conci", 256, 9, 4, 0.06, 0.84, 0.05),
        NA: ("conci", 256, 11, 5, 0.04, 0.90, 0.04), ME: r(0.045), MB: r(0.045), SO: r(0.04, 0.0), SA: r(0.04, 0.0), CO: r(0.09, 0.006), CA: r(0.09, 0.006), MU: r(0.13, 0.008), OM: r(0.05, 0.0), OA: r(0.05, 0.0), FI: r(0.05),
        FC: r(0.05), ST: r(0.05, 0.002), BR: ("colature", 128, 0.30, (0.66, 0.68, 0.62)), BO: r(0.10, 0.0), LG: r(0.10, 0.0), VE: r(0.08, 0.0), FE: r(0.05, 0.0), LE: r(0.08, 0.0), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.06),
        IN: r(0.06), TT: r(0.10, 0.006), TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.08), BU: r(0.05, 0.0), PI: r(0.05, 0.003)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
