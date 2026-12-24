"""
Chiesa del Gesù (o del Buon Consiglio) a Lecce: facciata a due ordini con le lesene a festoni, le edicole vuote, il portale con gli angeli
e l'ovale raggiato, il fregio coi simboli della Passione e il pellicano coi piccoli in cima; dietro, navata, tiburio e transetto.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_gesu.blend --python Modelli/lecce_gesu.py [-- bozza]
    blender -b Modelli/lecce_gesu.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con la macchina ricostruita insieme, pianta del DBT e ortofoto di due anni (Tools/sorgenti/lecce_gesu/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo verso nord, a destra di chi guarda), d verso chi guarda (0 = filo delle lesene), z dalla strada.
L'origine del modello è sull'asse, 5 m dietro la facciata.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import soleto_assunta as soleto  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, disc, lathe, tube  # noqa: E402
from lecce_santirene import festone, foglia_acanto, ricciolo  # noqa: E402
from lecce_teatro_apollo import uovo  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, curva, lastra, leggera, nastro, posa, sagoma, scolpisci, solido, viso, volto  # noqa: E402
from soleto_assunta import arco_vano, faccia  # noqa: E402

kit.P = _P                                                 # Sant'Irene, importata per foglie e riccioli, alza di 1,1 m tutto quello che si disegna
ID = "lecce_gesu"
P_, FILE = "lge_", "lecce_ge_"
FB, LE, FH, CB, CH, SC, SB, FR, ZO, SP, LA, LK, TE, GR, PO, VT, FE, OM, BU, CU = (P_ + n for n in (
    "basso", "lesene", "alto", "cornici_basse", "cornici", "scolpito", "scolpito_basso", "fregio", "zoccolo", "sporco", "fianchi", "fianchi_scuri", "chianche", "gradini", "porta", "vetro", "ferro", "ombra", "buio", "cupola"))
kit.COLORS.update({
    FB: (0.70, 0.60, 0.435), LE: (0.80, 0.715, 0.56), FH: (0.85, 0.775, 0.64), CB: (0.715, 0.62, 0.46), CH: (0.80, 0.725, 0.585), SC: (0.82, 0.75, 0.61), SB: (0.745, 0.66, 0.505), FR: (0.69, 0.59, 0.435), ZO: (0.62, 0.525, 0.38), SP: (0.41, 0.375, 0.31),
    LA: (0.74, 0.65, 0.50), LK: (0.63, 0.575, 0.48), TE: (0.63, 0.60, 0.535), GR: (0.75, 0.72, 0.65), PO: (0.115, 0.125, 0.11), VT: (0.215, 0.22, 0.22), FE: (0.10, 0.085, 0.075), OM: (0.40, 0.33, 0.225), BU: (0.05, 0.045, 0.04),
    CU: (0.72, 0.735, 0.725)})
kit.TILE.update({FB: 4.0, LE: 4.0, FH: 4.0, CB: 2.0, CH: 2.0, SC: 1.6, SB: 1.6, FR: 5.0, ZO: 2.6, SP: 2.4, LA: 4.0, LK: 5.0, TE: 3.0, GR: 2.4, PO: 1.0, VT: 1.0, FE: 1.0, OM: 1.2, BU: 1.0, CU: 2.4})
A, B = (-10.0, -5.0), (10.0, -5.0)
LAT = (1, -1)

O1, I1, O2, I2, O3, I3 = 11.0, 10.22, 7.60, 6.81, 4.19, 3.43  # lesene basse: fili esterni e interni, uguali dai due lati
UO, UI, VO, VI = 7.58, 6.80, 4.16, 3.40                    # lesene alte
BASSE, ALTE = (10.61, 7.205, 3.81), (7.19, 3.78)           # assi
WB, WP, WH = -0.12, -0.18, -0.14                           # muro in basso, specchiature, muro in alto
SO, ZZ, ZL = 0.67, 2.60, 11.64                             # soglia, cima dello zoccolo, dove comincia il capitello
AR, FG, CO, CZ = 12.47, 12.88, 13.45, 14.40                # architrave, fregio, cornicione, cima
AL, AH, FA, FZ, TZ = 15.36, 22.19, 22.85, 23.88, 24.60     # basi alte, capitelli, architrave, cima del fregio, cima del cornicione
XM = 7.85                                                  # spigolo del muro alto
EDI = (8.82, 5.46)                                         # assi delle edicole


def curvo(pts, n=4):
    return curva(pts, n)


def spec(s, pts):
    """punti (x, z) specchiati se s = -1, sempre da sinistra a destra come erano dati."""
    return [(s * x, z) for x, z in pts]


def tra(s, a, b):
    return sorted((s * a, s * b))


def perle(mat, x0, x1, z, d, passo, r):
    """fila di perline: piramidi a quattro facce."""
    n = max(1, round((x1 - x0) / passo))
    p = (x1 - x0) / n
    for k in range(n):
        c = x0 + (k + 0.5) * p
        kit.add(mat, [kit.P(c - r, z, d), kit.P(c, z - r, d), kit.P(c + r, z, d), kit.P(c, z + r, d), kit.P(c, z, d + r)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])


def dentini(mat, x0, x1, z0, z1, d0, d1, passo, pieno=0.55):
    n = max(1, round((x1 - x0) / passo))
    p = (x1 - x0) / n
    for k in range(n):
        c = x0 + (k + 0.5) * p
        box(mat, c - p * pieno / 2, c + p * pieno / 2, z0, z1, d0, d1)


# ---- scaglie: foglie e penne a scudetto su un fondo scuro, così i solchi si leggono anche da lontano --------------------------------------------------------
def squama(mat, c, n, giu, w, h, alto):
    """scudetto a punta tonda: centro c, normale n e verso della punta giu (terne x, z, d), largo w, lungo h, spesso alto in mezzo."""
    lat = (n[1] * giu[2] - n[2] * giu[1], n[2] * giu[0] - n[0] * giu[2], n[0] * giu[1] - n[1] * giu[0])
    q = lambda u, v, e: kit.P(*(c[k] + lat[k] * u * w + giu[k] * v * h + n[k] * e for k in range(3)))
    b = [(-0.46, -0.45), (0.46, -0.45), (0.50, 0.10), (0.30, 0.42), (0.0, 0.55), (-0.30, 0.42), (-0.50, 0.10)]
    v = [q(u, t, alto * (0.10 + 0.55 * (t + 0.45))) for u, t in b] + [q(u, t, -0.02) for u, t in b] + [q(0.0, 0.12, alto * 1.35)]
    m = len(b)
    kit.add(mat, v, [[k, (k + 1) % m, 2 * m] for k in range(m)] + [[k, m + k, m + (k + 1) % m, (k + 1) % m] for k in range(m)] + [list(range(m, 2 * m))[::-1]])


def ghianda(mat, fondo, linea, raggi, giri, per, d, alto=0.018, piatto=0.9):
    """tubo di scaglie lungo la linea (x, z): raggi = raggio lungo il tubo (funzione di t da 0 a 1); la metà verso il muro resta vuota. Le punte vanno verso la fine."""
    lun = [0.0]
    for (xa, za), (xb, zb) in zip(linea, linea[1:]):
        lun.append(lun[-1] + math.hypot(xb - xa, zb - za))

    def su(t):
        g = min(max(t, 0.0), 1.0) * lun[-1]
        k = min(max(0, next((i for i, a in enumerate(lun) if a >= g), len(lun) - 1) - 1), len(linea) - 2)
        u = (g - lun[k]) / (lun[k + 1] - lun[k])
        (xa, za), (xb, zb) = linea[k], linea[k + 1]
        ln = lun[k + 1] - lun[k]
        return xa + (xb - xa) * u, za + (zb - za) * u, (xb - xa) / ln, (zb - za) / ln

    m, k7 = 8, 7
    v = []
    for i in range(m + 1):
        x, z, tx, tz = su(i / m)
        r = raggi(i / m) * 0.94
        for k in range(k7):
            a = math.pi * (-0.12 + 1.24 * k / (k7 - 1))
            v.append(kit.P(x - tz * r * math.cos(a), z + tx * r * math.cos(a), d + piatto * r * math.sin(a)))
    kit.add(fondo, v, [[i * k7 + k, i * k7 + (k + 1) % k7, (i + 1) * k7 + (k + 1) % k7, (i + 1) * k7 + k] for i in range(m) for k in range(k7)] + [list(range(k7)), list(range(m * k7, (m + 1) * k7))[::-1]])
    passo = lun[-1] / giri
    for i in range(giri):
        t = (i + 0.5) / giri
        x, z, tx, tz = su(t)
        r = raggi(t)
        for k in range(per + i % 2):
            a = math.pi * (k + 0.5 - 0.5 * (i % 2)) / per
            n = (-tz * math.cos(a), tx * math.cos(a), math.sin(a))
            squama(mat, (x + n[0] * r, z + n[1] * r, d + piatto * n[2] * r), n, (tx, tz, 0.0), math.pi * r / per * 0.89, passo * 1.24, alto)


def penne(mat, c, raggi, righe, per, b0, b1, k=1.0, alto=0.022, inc=0.0):
    """scaglie di penne sulla metà davanti di un uovo inclinato: c = centro (x, z, d), raggi (x, z, d), latitudini da b0 a b1."""
    ci, si = math.cos(inc), math.sin(inc)
    gira = lambda a: (a[0] * ci + a[1] * si, -a[0] * si + a[1] * ci, a[2])
    for j in range(righe):
        b = b1 + (b0 - b1) * (j + 0.5) / righe
        for i in range(per + j % 2):
            t = math.pi * (i + 0.5 - 0.5 * (j % 2)) / per
            u = (math.cos(b) * math.cos(t), math.sin(b), math.cos(b) * math.sin(t))
            p = tuple(r * a for r, a in zip(raggi, u))
            n = tuple(a / r for r, a in zip(raggi, u))
            g = tuple(-r * a for r, a in zip(raggi, (-math.sin(b) * math.cos(t), math.cos(b), -math.sin(b) * math.sin(t))))
            ln, lg = math.sqrt(sum(a * a for a in n)), math.sqrt(sum(a * a for a in g))
            q = gira(p)
            squama(mat, tuple(k_ + a for k_, a in zip(c, q)), gira(tuple(a / ln for a in n)), gira(tuple(a / lg for a in g)),
                   math.pi / per * math.cos(b) * (raggi[0] + raggi[2]) / 2 * 0.98 * k, (b1 - b0) / righe * lg * 1.40 * k, alto)


# ---- sculture --------------------------------------------------------------------------------------------------------------------------------------------
def testa_cesto():
    """erma di fronte, alta 1,5: collo, viso, riccioli ai lati, cesto di frutta stretto e alto in testa."""
    q = viso(0, 0.60, 0.02, 0.27, capelli=0) + [("c", (0, -0.05, -0.06), (0, 0.45, -0.02), 0.19, 0.13), ("u", (0, 0.0, -0.04), (0.27, 0.10, 0.18))]
    for l in (-1, 1):
        q += [("u", (l * 0.105, 0.665, 0.235), (0.055, 0.028, 0.03)), ("c", (l * 0.22, 0.88, 0.06), (l * 0.25, 0.42, 0.0), 0.055, 0.075)]
        q += [("u", (l * (0.245 + 0.018 * (k % 2)), 0.36 + 0.115 * k, 0.06 - 0.02 * k), (0.060, 0.062, 0.085)) for k in range(5)]
        q += [("u", (l * (0.045 + 0.065 * k), 0.865 - 0.018 * k, 0.215 - 0.035 * k), (0.045, 0.045, 0.055)) for k in range(4)]
    q += [("c", (-0.075, 0.445, 0.245), (0.075, 0.445, 0.245), 0.022, 0.022), ("t", (0, 0.86, 0), (0, 0.97, 0), 0.235, 0.215), ("t", (0, 0.96, 0), (0, 1.36, 0), 0.185, 0.165)]
    for z, r, n, g in ((1.03, 0.185, 10, 0.066), (1.15, 0.195, 10, 0.070), (1.27, 0.180, 9, 0.070), (1.385, 0.10, 5, 0.075)):
        q += [("u", (r * math.cos(2 * math.pi * (k + (round(z * 10) % 2) * 0.5) / n), z, r * math.sin(2 * math.pi * (k + (round(z * 10) % 2) * 0.5) / n)), (g, g * 1.1, g)) for k in range(n)]
    return scolpisci("lge_erma", q, 0.0135, 2200, 1)


def testa_ricci():
    """testa delle erme della finestra, alta 0,80: capelli tirati indietro a ciocche, collo lungo."""
    q = viso(0, 0.40, 0.05, 0.20, capelli=0) + [("c", (0, -0.05, -0.02), (0, 0.28, 0.0), 0.15, 0.095), ("c", (-0.055, 0.280, 0.222), (0.055, 0.280, 0.222), 0.017, 0.017), ("u", (0, 0.50, -0.06), (0.20, 0.22, 0.16))]
    for l in (-1, 1):
        q += [("u", (l * 0.078, 0.440, 0.215), (0.042, 0.022, 0.026))]
        q += [("c", (l * 0.02 * k, 0.60, 0.13 - 0.01 * k), (l * (0.10 + 0.035 * k), 0.69 - 0.045 * k, -0.02), 0.030, 0.036) for k in range(4)]
        q += [("c", (l * (0.185 + 0.03 * k), 0.52 - 0.03 * k, 0.05 - 0.05 * k), (l * (0.20 + 0.025 * k), 0.12, 0.03 - 0.05 * k), 0.040, 0.034) for k in range(2)]
    return scolpisci("lge_ricci", q, 0.0095, 1800, 1)


def angelo():
    """angelo inginocchiato a mani giunte, di profilo verso destra, alto 1,85; origine sotto il corpo. Punti letti sulla foto."""
    q = [("u", (0.205, 1.655, 0.12), (0.115, 0.140, 0.105)), ("u", (0.255, 1.605, 0.12), (0.070, 0.085, 0.075)), ("c", (0.318, 1.665, 0.12), (0.338, 1.625, 0.12), 0.014, 0.020), ("u", (0.300, 1.560, 0.12), (0.030, 0.014, 0.030)),
         ("u", (0.285, 1.520, 0.12), (0.040, 0.036, 0.042)), ("c", (0.302, 1.700, 0.08), (0.302, 1.700, 0.16), 0.022, 0.022), ("c", (0.09, 1.38, 0.09), (0.16, 1.55, 0.11), 0.080, 0.065)]
    for r, z0, n, g in ((0.125, 0.0, 9, 0.040), (0.105, 0.0, 8, 0.046)):          # capelli a riccioli
        for k in range(n):
            t = math.radians(28 + 24 * k)
            q += [("u", (0.185 + r * math.cos(t), 1.670 + (r + 0.02) * math.sin(t), 0.12 + e), (g, g, g)) for e in ((-0.085, -0.02, 0.05) if n == 9 else (0.095,))]
    q += [("u", (0.055 + 0.02 * k, 1.585 - 0.045 * k, 0.12 + e), (0.042, 0.040, 0.045)) for k in range(4) for e in (-0.05, 0.05)]
    q += [("c", (0.01, 1.08, 0.08), (0.05, 1.32, 0.08), 0.150, 0.150), ("u", (0.05, 1.36, 0.08), (0.165, 0.105, 0.155))]
    # lo scollo arrotolato attorno alla spalla nuda, il braccio, le mani giunte
    giro = [(0.115, 1.50), (0.0, 1.455), (-0.075, 1.36), (-0.065, 1.255), (0.02, 1.185)]
    for a, b in zip(giro, giro[1:]):
        q += [("c", (a[0] + e, a[1] + e * 0.6, 0.235 - 0.6 * e), (b[0] + e, b[1] + e * 0.6, 0.235 - 0.6 * e), 0.026, 0.026) for e in (-0.028, 0.028)]
    q += [("c", (0.065, 1.375, 0.20), (0.110, 1.170, 0.255), 0.066, 0.052), ("c", (0.110, 1.170, 0.255), (0.330, 1.205, 0.175), 0.050, 0.033), ("c", (0.12, 1.17, -0.01), (0.330, 1.200, 0.075), 0.048, 0.033)]
    q += [("c", (0.330, 1.205, e), (0.385, 1.245, 0.125 + (e - 0.125) * 0.7), 0.033, 0.026) for e in (0.155, 0.095)] + [("c", (0.385, 1.245, 0.125 + e), (0.455 - 0.02 * abs(k), 1.300 - 0.022 * k, 0.125 + e * 0.6), 0.017, 0.010) for e in (0.022, -0.022) for k in range(3)]
    # due balze increspate sotto la cintura
    for z0, z1, r0, r1, n, xb in ((1.015, 1.12, 0.215, 0.165, 16, 0.02), (0.735, 1.06, 0.300, 0.185, 20, -0.015)):
        q.append(("t", (xb, z0 + 0.01, 0.08), (0.02, z1, 0.08), r0 * 0.90, r1 * 0.93))
        for k in range(n):
            t = 2 * math.pi * k / n
            zb = z0 + 0.05 * math.cos(t) * (n == 20)
            q += [("c", (xb + r0 * math.cos(t), zb, 0.08 + r0 * 0.80 * math.sin(t)), (0.02 + r1 * math.cos(t), z1, 0.08 + r1 * 0.80 * math.sin(t)), 0.030, 0.014)]
    # gonna: ginocchio avanti a destra, gamba distesa indietro col piede nudo
    q += [("t", (0.0, 0.80, 0.08), (0.06, 0.36, 0.09), 0.175, 0.225), ("c", (0.03, 0.75, 0.10), (0.225, 0.42, 0.13), 0.155, 0.150), ("c", (0.225, 0.42, 0.12), (0.10, 0.06, 0.09), 0.150, 0.160),
          ("c", (0.02, 0.45, 0.10), (-0.33, 0.17, 0.12), 0.170, 0.100), ("c", (-0.30, 0.17, 0.12), (-0.53, 0.05, 0.10), 0.100, 0.050), ("u", (-0.12, 0.05, 0.09), (0.44, 0.05, 0.17)), ("u", (-0.40, 0.115, 0.23), (0.075, 0.075, 0.035))]
    for x0, z0, x1, z1, x2, z2 in ((0.19, 0.76, 0.345, 0.43, 0.20, 0.06), (0.13, 0.74, 0.27, 0.42, 0.13, 0.05), (0.07, 0.73, 0.18, 0.40, 0.07, 0.05), (0.01, 0.72, 0.07, 0.42, 0.0, 0.05), (-0.05, 0.71, -0.06, 0.44, -0.12, 0.05), (-0.11, 0.70, -0.17, 0.42, -0.28, 0.05), (-0.17, 0.70, -0.26, 0.36, -0.46, 0.05)):
        f0, f1, f2 = (0.08 + 0.78 * math.sqrt(max(0.0, r * r - (x - c) ** 2)) for x, c, r in ((x0, 0.0, 0.215), (x1, 0.07, 0.30), (x2, -0.10, 0.40)))
        q += [("c", (x0, z0, f0), (x1, z1, f1 + 0.015), 0.016, 0.027), ("c", (x1, z1, f1 + 0.015), (x2, z2, f2 * 0.92), 0.027, 0.034)]
    return scolpisci("lge_angelo", q, 0.0108, 4200, 1)


def pellicano():
    """pellicano che si apre il petto col becco, coi tre piccoli attorno: il corpo liscio e scuro, le penne le mette pellicano_ali(). Alto 2,30; origine fra le zampe."""
    q = [("u", (0, 0.86, 0.0), (0.40, 0.62, 0.32)), ("c", (0.02, 1.20, 0.03), (0.13, 1.72, 0.05), 0.30, 0.185), ("c", (0.13, 1.72, 0.05), (0.06, 2.02, 0.12), 0.185, 0.165), ("u", (-0.10, 2.08, 0.20), (0.205, 0.185, 0.185))]
    for l in (-1, 1):
        q += [("u", (l * 0.68, 0.48, 0.10), (0.29, 0.40, 0.24), l * 0.45), ("c", (l * 0.56, 0.74, 0.18), (l * 0.40, 1.02, 0.27), 0.135, 0.095)]
    q += [("c", (0, 0.30, 0.34), (0, 0.72, 0.36), 0.20, 0.155)]
    return scolpisci("lge_pellicano", q, 0.026, 900, 1)


def becchi():
    """le parti chiare del gruppo: becco e testa del pellicano, zampe, teste dei piccoli."""
    q = [("c", (-0.17, 2.02, 0.32), (-0.08, 1.60, 0.42), 0.095, 0.035), ("c", (-0.20, 1.98, 0.28), (-0.12, 1.66, 0.38), 0.085, 0.030), ("u", (-0.10, 2.06, 0.26), (0.175, 0.150, 0.155)), ("u", (-0.02, 2.10, 0.38), (0.035, 0.035, 0.03)), ("u", (-0.22, 2.10, 0.35), (0.035, 0.035, 0.03))]
    for l in (-1, 1):
        q += [("c", (l * 0.29, 0.52, 0.16), (l * 0.31, 0.12, 0.17), 0.10, 0.06)] + [("c", (l * 0.31 + 0.095 * n, 0.14, 0.18), (l * 0.31 + 0.12 * n, 0.045, 0.38), 0.062, 0.045) for n in (-1, 0, 1)]
        q += [("u", (l * 0.37, 1.08, 0.31), (0.105, 0.10, 0.10)), ("c", (l * 0.32, 1.11, 0.35), (l * 0.20, 1.22, 0.37), 0.048, 0.018)]
    q += [("u", (0.0, 0.86, 0.38), (0.12, 0.12, 0.11))]
    return scolpisci("lge_becchi", q, 0.0165, 1500, 1)


def cherubino():
    """testina con le ali ripiegate in giù, larga 0,62 e alta 0,46; origine al centro del viso."""
    q = viso(0, 0.0, 0.03, 0.135, capelli=0) + [("c", (-0.045, -0.085, 0.14), (0.045, -0.085, 0.14), 0.012, 0.012)]
    q += [("u", (0.115 * math.cos(math.radians(a)), 0.025 + 0.125 * math.sin(math.radians(a)), 0.05), (0.036, 0.036, 0.055)) for a in range(0, 181, 30)]
    for l in (-1, 1):
        q += [("u", (l * 0.045, 0.030, 0.142), (0.024, 0.013, 0.014)), ("c", (l * 0.13, 0.03, 0.0), (l * 0.20, 0.125, 0.02), 0.045, 0.055), ("c", (l * 0.20, 0.125, 0.02), (l * 0.265, 0.075, 0.0), 0.055, 0.040)]
        q += [("c", (l * (0.155 + 0.040 * k), 0.09, 0.02), (l * (0.125 + 0.060 * k), -0.225 + 0.012 * k, -0.005 + 0.008 * (k % 2)), 0.023, 0.017) for k in range(4)]
    return scolpisci("lge_cherubino", q, 0.0095, 1300, 1)


def bambino():
    """Bambino benedicente col globo, alto 1."""
    q = viso(0, 0.84, 0.03, 0.105) + [("c", (0, 0.68, 0.0), (0, 0.76, 0.02), 0.06, 0.05), ("t", (0, 0.03, 0), (0, 0.68, 0), 0.18, 0.105), ("u", (0, 0.66, 0), (0.145, 0.065, 0.08)),
                                                     ("c", (-0.13, 0.64, 0.02), (-0.24, 0.48, 0.08), 0.055, 0.045), ("c", (-0.24, 0.48, 0.08), (-0.27, 0.70, 0.12), 0.042, 0.026), ("c", (-0.27, 0.70, 0.12), (-0.28, 0.80, 0.12), 0.022, 0.014),
                                                     ("c", (0.13, 0.64, 0.02), (0.22, 0.48, 0.08), 0.055, 0.045), ("c", (0.22, 0.48, 0.08), (0.27, 0.55, 0.14), 0.042, 0.03), ("u", (0.30, 0.62, 0.14), (0.085, 0.085, 0.085))]
    for k in range(9):
        t = math.pi * (k + 0.5) / 9
        q.append(("c", (0.185 * math.cos(t), 0.03, 0.175 * math.sin(t)), (0.095 * math.cos(t), 0.60, 0.085 * math.sin(t)), 0.026, 0.014))
    return scolpisci("lge_bambino", q, 0.012, 700, 1)


def fiocco():
    """pigna che pende fra capitello e ghirlanda, alta 0,45; origine in cima."""
    q = [("u", (0, -0.24, 0.06), (0.10, 0.17, 0.09)), ("c", (0, 0.0, 0.05), (0, -0.10, 0.05), 0.03, 0.05)]
    for z, r, n, g in ((-0.12, 0.080, 6, 0.050), (-0.20, 0.110, 7, 0.056), (-0.29, 0.100, 6, 0.056), (-0.37, 0.055, 4, 0.050), (-0.42, 0.0, 1, 0.042)):
        q += [("u", (r * math.cos(2 * math.pi * k / n + z * 9), z, 0.06 + 0.8 * r * math.sin(2 * math.pi * k / n + z * 9)), (g, g * 1.15, g)) for k in range(n)]
    return scolpisci("lge_fiocco", q, 0.012, 380, 1)


# ---- capitelli e festoni -----------------------------------------------------------------------------------------------------------------------------------
def capitello_lontano(mat, c, z0, z1, r, xv, foglie):
    """da lontano: corpo svasato, due volute tonde e le foglie come tre scudi."""
    lontana(mat, [(c - 0.38, z0), (c + 0.38, z0), (c + 0.40, z1 - 2 * r), (c + 0.44, z1), (c - 0.44, z1), (c - 0.40, z1 - 2 * r)], 0.0, 0.055)
    for s in LAT:
        lontana(mat, [(c + s * xv + r * math.cos(math.pi * (k + 0.5) / 4), z1 - r + r * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)], 0.0, 0.16)
    for q, w, h in foglie:
        lontana(mat, [(c + q - w, z0), (c + q + w, z0), (c + q + w * 1.15, z0 + h * 0.7), (c + q, z0 + h), (c + q - w * 1.15, z0 + h * 0.7)], 0.05, 0.125)


def capitello_basso(S, c):
    """composito: foglie d'acanto, due steli che portano le volute, fiore alto in mezzo, abaco coi corni."""
    z = ZL
    capitello_lontano(SB, c, z + 0.05, 12.37, 0.152, 0.435, ((-0.27, 0.10, 0.36), (0.0, 0.11, 0.40), (0.27, 0.10, 0.36)))
    corsa(SB, [(c - 0.39, -0.3), (c - 0.39, 0.0), (c + 0.39, 0.0), (c + 0.39, -0.3)], [(0.0, z - 0.02), (0.05, z), (0.065, z + 0.03), (0.065, z + 0.06), (0.02, z + 0.09)], -0.2)
    box(OM, c - 0.38, c + 0.38, z + 0.05, 12.36, -0.3, 0.02)
    for q, w in ((-0.30, 0.21), (0.0, 0.25), (0.30, 0.21)):
        posa(SB, S, c + q, z + 0.09, 0.02, w, 1, kz=0.27)
    for s in LAT:
        nastro(SB, curvo([(c + s * 0.16, z + 0.12), (c + s * 0.15, z + 0.34), (c + s * 0.20, z + 0.52), (c + s * 0.33, z + 0.68)], 3), 0.055, 0.0, 0.10)
        lathe(SB, c + s * 0.17, 0.08, z + 0.33, [(0.0, 0.03), (0.035, 0.09), (0.06, 0.13), (0.075, 0.13), (0.085, 0.05)], seg=8)
        nastro(SB, curvo([(c + s * 0.42, z + 0.10), (c + s * 0.44, z + 0.24), (c + s * 0.40, z + 0.38)], 2), [0.13, 0.12, 0.12, 0.09, 0.04], 0.0, 0.07)
        ricciolo(SB, c + s * 0.435, 12.215, 0.152, -0.02, 0.16, s, 0.035)
        ricciolo(SB, c + s * 0.115, 12.225, 0.092, 0.0, 0.10, -s, 0.025)
        nastro(SB, curvo([(c + s * 0.20, 12.10), (c + s * 0.23, 12.24), (c + s * 0.34, 12.35)], 2), 0.05, 0.0, 0.13)
    for q, w in ((-0.05, 0.05), (0.05, 0.05), (0.0, 0.07)):
        nastro(SB, [(c + q * 0.5, 12.16), (c + q * 1.6, 12.33), (c + q * 1.9, 12.46)], [w, w * 1.3, w * 0.8], 0.02, 0.22 if q == 0 else 0.18)
    disc(SB, c, 12.44, 0.055, 0.12, 0.27, 8)
    for z0, z1, g in ((12.35, 12.405, 0.94), (12.40, AR, 1.0)):
        a = 0.655 * g
        lastra(SB, [(c - a, -0.1), (c + a, -0.1), (c + a, 0.20 * g), (c + a - 0.07, 0.27 * g), (c + 0.30, 0.165 * g), (c, 0.135 * g), (c - 0.30, 0.165 * g), (c - a + 0.07, 0.27 * g), (c - a, 0.20 * g)], z0, z1)


def capitello_alto(S, c):
    """ionico composito: due grossi girali con le foglie in basso, volute agli angoli e un gran fiore in mezzo."""
    z = AH
    capitello_lontano(SC, c, z + 0.12, 22.785, 0.160, 0.475, ((-0.175, 0.13, 0.30), (0.175, 0.13, 0.30)))
    corsa(SC, [(c - 0.39, -0.3), (c - 0.39, 0.0), (c + 0.39, 0.0), (c + 0.39, -0.3)], [(0.0, z), (0.02, z + 0.02), (0.02, z + 0.06), (0.06, z + 0.08), (0.07, z + 0.12), (0.03, z + 0.14)], -0.2)
    box(CH, c - 0.38, c + 0.38, z + 0.10, 22.80, -0.3, 0.02)
    box(OM, c - 0.36, c + 0.36, z + 0.135, 22.76, 0.0, 0.026)
    for s in LAT:
        chiocciola(SC, c + s * 0.175, z + 0.295, 0.150, 0.02, 0.105, -s, 1.5, 0.27)
        nastro(SC, curvo([(c + s * 0.02, z + 0.16), (c + s * 0.12, z + 0.145), (c + s * 0.27, z + 0.165), (c + s * 0.355, z + 0.24)], 2), [0.05, 0.06, 0.07, 0.07, 0.07, 0.06, 0.05], 0.0, 0.09)
        posa(SC, S, c + s * 0.385, z + 0.15, 0.02, 0.15, 1, kz=0.24)
        nastro(SC, [(c + s * 0.02, z + 0.17), (c + s * 0.015, z + 0.30), (c + s * 0.06, z + 0.42)], [0.04, 0.05, 0.07], 0.02, 0.12)
        ricciolo(SC, c + s * 0.475, 22.625, 0.160, -0.02, 0.18, s, 0.042)
        nastro(SC, curvo([(c + s * 0.12, 22.62), (c + s * 0.28, 22.64), (c + s * 0.42, 22.75), (c + s * 0.58, 22.76)], 3), 0.075, 0.0, 0.15)
    for k in range(6):
        t = math.pi * (k / 3 + 0.5)
        nastro(SC, [(c + 0.04 * math.cos(t), 22.69 + 0.04 * math.sin(t)), (c + 0.12 * math.cos(t), 22.69 + 0.11 * math.sin(t)), (c + 0.20 * math.cos(t), 22.69 + 0.17 * math.sin(t))], [0.06, 0.15, 0.06], 0.10, 0.23)
    ball(SC, c, 22.69, 0.21, 0.06, seg=8)
    a = 0.665
    lastra(SC, [(c - a, -0.1), (c + a, -0.1), (c + a, 0.18), (c + a - 0.07, 0.25), (c + 0.30, 0.16), (c, 0.14), (c - 0.30, 0.16), (c - a + 0.07, 0.25), (c - a, 0.18)], 22.77, FA + 0.01)


def ghirlanda(mat, a, b, z, d):
    """fra due lesene: la ghirlanda in mezzo e ai capi una pigna appesa a un nastro che esce dal capitello; z = attacco dei nastri."""
    F, m = fiocco(), (a + b) / 2
    su = [(m + 0.87 * u, z - 0.20 - 0.25 * (1 - u * u)) for u in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)]
    lontana(mat, [(x, h - 0.10 - 0.08 * (1 - ((x - m) / 0.87) ** 2)) for x, h in su] + [(x, h + 0.10 + 0.08 * (1 - ((x - m) / 0.87) ** 2)) for x, h in su[::-1]], d - 0.05, d + 0.14)
    for s, x in ((1, a), (-1, b)):
        linea = [(m - s * 0.87 * (1 - t), z - 0.20 - 0.25 * (1 - (1 - t) ** 2)) for t in (k / 7 for k in range(8))]
        ghianda(mat, OM, linea, lambda t: 0.105 + 0.095 * math.sin(math.pi / 2 * min(1.0, t * 1.15)), 8, 4, d, 0.030)
        nastro(mat, curvo([(x + s * 0.20, z + 0.04), (x + s * 0.34, z + 0.05), (x + s * 0.42, z - 0.02), (x + s * 0.43, z - 0.16)], 3), 0.06, d - 0.02, d + 0.08)
        posa(mat, F, x + s * 0.43, z - 0.12, d, 1.0)
        nastro(mat, curvo([(m - s * 0.84, z - 0.20), (m - s * 1.00, z - 0.12), (m - s * 1.12, z - 0.08)], 3), 0.05, d - 0.02, d + 0.05)


# ---- ordine basso ------------------------------------------------------------------------------------------------------------------------------------------
def pianta_bassa(s):
    """filo dello zoccolo da una parte del portale."""
    pl = [(-O1, -1.4), (-O1, 0.0), (-I1, 0.0), (-I1, WB), (-O2, WB), (-O2, 0.0), (-I2, 0.0), (-I2, WB), (-O3, WB), (-O3, 0.0), (-I3, 0.0), (-I3, WB), (-2.30, WB)]
    return pl if s < 0 else [(-x, d) for x, d in pl[::-1]]


def orecchie(c, w, z0, z1, e, g):
    """contorno della formella con gli angoli a cresta: mezza larghezza w, rientro e, tacca g."""
    m = []
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        x, z = c + sx * w, (z1 if sz > 0 else z0)
        q = [(x - sx * e, z - sz * (g + e)), (x, z - sz * g), (x, z), (x - sx * g, z), (x - sx * (g + e), z - sz * e)]
        m += q if sx * sz > 0 else q[::-1]
    return m


def muro_basso():
    vani = [rett(s * c - 1.24, s * c + 1.24, 3.32, 11.40) for c in EDI for s in LAT]
    solido(FB, rett(-O1, O1, -0.4, AR + 0.1), [(v, None) for v in vani] + [(rett(-1.50, 1.50, -0.2, 6.38), None)], -0.65, WB)
    for v in vani:                                         # specchiatura incassata, con un bordo a gola
        c = (v[0][0] + v[1][0]) / 2
        solido(FB, rett(c - 1.27, c + 1.27, 3.30, 11.42), [(arco_vano(c, 5.87, 7.87, 0.60, 14), None)], -0.60, WP)
        anello(CB, rett(c - 1.17, c + 1.17, 3.39, 11.33), rett(c - 1.25, c + 1.25, 3.31, 11.41), [(0, WP - 0.02), (0, WP + 0.012), (0.5, WP + 0.045), (1, WB + 0.015), (1, WP - 0.02)])
        nicchia(c)
        edicola(c, abs(c) > 7)
    # filetti accanto alle lesene e riquadro ai lati del portale
    for s in LAT:
        for x in (I1 - 0.07, O2 + 0.07, I2 - 0.07, O3 + 0.07, I3 - 0.07):
            box(FB, s * x - 0.07, s * x + 0.07, 3.18, ZL - 0.05, WB - 0.1, WB + 0.05)
        for x0, x1, z0, z1 in ((2.62, 3.30, 3.40, 3.46), (3.24, 3.30, 3.40, 11.42)):
            box(CB, *tra(s, x0, x1), z0, z1, WB - 0.05, WB + 0.02)
    corsa(CB, [(-I3, WB), (I3, WB)], [(0.0, 11.40), (0.02, 11.42), (0.05, 11.46), (0.05, 11.52), (0.0, 11.54)], -0.1)
    corsa(CB, [(-I3, WB), (I3, WB)], [(0.0, 12.02), (0.03, 12.04), (0.06, 12.10), (0.06, 12.15), (0.0, 12.17)], -0.1)
    for s in LAT:                                          # listello sotto i festoni
        for a, b in ((O2, I1), (O3, I2)):
            corsa(CB, [(tra(s, a, b)[0], WB), (tra(s, a, b)[1], WB)], [(0.0, 11.60), (0.02, 11.61), (0.05, 11.66), (0.05, 11.71), (0.0, 11.73)], -0.1)


def nicchia(c):
    """nicchia curva col catino a spicchi, guscio chiuso."""
    n, m, r, pr = 12, 5, 0.60, 0.46
    giri = []
    for k in (1.0, 1.10):
        righe = [[(c - r * k * math.cos(math.pi * i / n), z, WP - 0.01 - pr * k * math.sin(math.pi * i / n)) for i in range(n + 1)] for z in (5.87, 7.87)]
        for j in range(1, m + 1):
            e = math.pi / 2 * j / m
            righe.append([(c - r * k * math.cos(math.pi * i / n) * math.cos(e), 7.87 + r * k * math.sin(e), WP - 0.01 - pr * k * math.sin(math.pi * i / n) * math.cos(e)) for i in range(n + 1)])
        giri.append(righe)
    nr, w = len(giri[0]), n + 1
    v = [kit.P(*q) for g in giri for riga in g for q in riga]
    f = []
    for g in (0, 1):
        o = g * nr * w
        f += [[o + j * w + i, o + j * w + i + 1, o + (j + 1) * w + i + 1, o + (j + 1) * w + i] for j in range(nr - 1) for i in range(n)]
    o = nr * w
    for i in range(n):                                     # fondo in basso
        f.append([i, i + 1, o + i + 1, o + i])
    for j in range(nr - 1):                                # bordo davanti
        for i in (0, n):
            f.append([j * w + i, (j + 1) * w + i, o + (j + 1) * w + i, o + j * w + i])
    v, f = scultura._salda(v, [q for q in f])
    kit.add(FB, v, [q for q in f if len(set(q)) > 2])
    box(FB, c - 0.62, c + 0.62, 5.70, 5.87, -0.75, WP - 0.02)


def edicola(c, tonda):
    """cornice della nicchia: lesenine scanalate, triglifi, timpano curvo o a punta col nastro, davanzale su mensole, formelle sopra e sotto."""
    W0 = WP
    # formella ovale in alto
    anello(CB, rett(c - 0.78, c + 0.78, 10.43, 10.97), rett(c - 0.91, c + 0.91, 10.30, 11.10), [(0, W0 - 0.02), (0, W0 + 0.015), (0.3, W0 + 0.04), (0.4, W0 + 0.02), (0.5, W0 + 0.02), (0.6, W0 + 0.055), (1, W0 + 0.065), (1, W0 - 0.02)])
    st = lambda k: [(c + q * (0.37 + (0.22 - k) * math.cos(t)), 10.71 + (0.22 - k) * math.sin(t)) for q, a in ((1, 0), (-1, 0)) for t in ([math.pi * (i / 8 - 0.5) for i in range(9)] if q > 0 else [math.pi * (0.5 - i / 8) for i in range(9)])]
    prisma(FB, st(0.0), W0 - 0.02, W0 + 0.03)
    prisma(CB, st(0.035), W0 + 0.02, W0 + 0.055)
    # riquadro attorno alla nicchia
    anello(CB, rett(c - 0.645, c + 0.645, 5.80, 8.50), rett(c - 0.71, c + 0.71, 5.80, 8.565), [(0, W0 - 0.02), (0, W0 + 0.02), (1, W0 + 0.045), (1, W0 - 0.02)])
    for s in LAT:
        x = c + s * 0.82
        box(CB, x - 0.11, x + 0.11, 5.86, 8.20, W0 - 0.05, W0 + 0.09)
        for e in (-0.06, 0.0, 0.06):
            box(CB, x + e - 0.018, x + e + 0.018, 5.95, 8.12, W0 + 0.05, W0 + 0.115)
        corsa(SB, [(x - 0.11, W0 - 0.05), (x - 0.11, W0 + 0.09), (x + 0.11, W0 + 0.09), (x + 0.11, W0 - 0.05)], [(0.0, 8.18), (0.03, 8.20), (0.03, 8.24), (0.0, 8.25), (0.0, 8.27), (0.035, 8.29), (0.035, 8.33), (0.0, 8.34)], -0.05)
        box(CB, x - 0.10, x + 0.10, 8.33, 8.82, W0 - 0.05, W0 + 0.09)
        for e in (-0.06, 0.0, 0.06):
            box(SB, x + e - 0.02, x + e + 0.02, 8.37, 8.80, W0 + 0.05, W0 + 0.125)
    # trabeazione che sporge sopra i triglifi
    pl = [(c - 0.93, W0), (c - 0.93, W0 + 0.12), (c - 0.71, W0 + 0.12), (c - 0.71, W0 + 0.02), (c + 0.71, W0 + 0.02), (c + 0.71, W0 + 0.12), (c + 0.93, W0 + 0.12), (c + 0.93, W0)]
    corsa(CB, pl, [(0.0, 8.79), (0.02, 8.81), (0.03, 8.86), (0.07, 8.90), (0.08, 8.95), (0.13, 8.98), (0.13, 9.03), (0.17, 9.06), (0.19, 9.09), (0.0, 9.10)], -0.15)
    # timpano
    if tonda:
        h, a = 0.78, 1.15
        r = (a * a + h * h) / (2 * h)
        f0 = math.asin(a / r)
        linea = [(c + (r - 0.24) * math.sin(-f0 + 2 * f0 * k / 14), 9.10 + h - r + (r - 0.24) * math.cos(-f0 + 2 * f0 * k / 14)) for k in range(15)]
    else:
        linea = [(c - 0.98, 8.97), (c, 9.60), (c + 0.98, 8.97)]
    sagoma(CB, linea, [(0.0, 0.07), (0.05, 0.09), (0.07, 0.16), (0.12, 0.17), (0.13, 0.22), (0.18, 0.23), (0.23, 0.30), (0.25, 0.30)], W0, -0.05)
    prisma(FB, [(c - 0.95, 9.05), (c + 0.95, 9.05)] + [(x, z + 0.04) for x, z in linea[::-1] if z > 9.06], W0 - 0.05, W0 + 0.05)
    lontana(CB, [(c - 1.13, 9.10), (c + 1.13, 9.10)] + ([(c + 1.12 * q, 9.10 + 0.78 * (1 - q * q)) for q in (0.66, 0.0, -0.66)] if tonda else [(c, 9.88)]), W0, W0 + 0.24)
    # nastro di foglie
    zc, giu, lato = (9.62, 0.17, 0.52) if tonda else (9.44, 0.17, 0.40)
    for s in LAT:
        g = 1.12 if tonda else 0.90
        linea = [(c + s * g * (0.05 + 0.45 * t), zc - 0.02 - g * 0.245 * math.sin(math.pi * 0.62 * t)) for t in (k / 6 for k in range(7))]
        ghianda(SB, OM, linea, lambda t: g * (0.028 + 0.055 * math.sin(math.pi * min(1.0, 0.12 + 0.95 * t))), 6, 3, W0 + 0.05, 0.016)
        nastro(SB, curvo([(c + s * 0.05, zc - 0.05), (c + s * 0.10, zc - 0.22), (c + s * 0.05, zc - 0.30)], 2), 0.035, W0 + 0.03, W0 + 0.13)
    box(SB, c - 0.08, c + 0.08, zc - 0.10, zc + 0.10, W0 + 0.03, W0 + 0.18)
    # davanzale su due mensole a foglia
    pl = [(c - 0.98, W0), (c - 0.98, W0 + 0.16), (c - 0.70, W0 + 0.16), (c - 0.70, W0 + 0.09), (c + 0.70, W0 + 0.09), (c + 0.70, W0 + 0.16), (c + 0.98, W0 + 0.16), (c + 0.98, W0)]
    corsa(CB, pl, [(0.0, 5.60), (0.02, 5.62), (0.06, 5.68), (0.07, 5.72), (0.12, 5.75), (0.12, 5.81), (0.15, 5.84), (0.15, 5.875), (0.0, 5.88)], -0.15)
    for s in LAT:
        mensolina(SB, c + s * 0.835, 5.24, 5.61, 0.27, 0.20, W0)
    # formella con le orecchie
    n1, n2 = orecchie(c, 0.90, 3.80, 4.93, 0.07, 0.20), orecchie(c, 0.80, 3.90, 4.83, 0.07, 0.17)
    n3 = [(min(max(x, c - 0.72), c + 0.72), min(max(z, 3.99), 4.74)) for x, z in n2]
    anello(CB, n2, n1, [(0, W0 - 0.02), (0, W0 + 0.05), (0.5, W0 + 0.085), (1, W0 + 0.05), (1, W0 - 0.02)])
    anello(CB, [((x - c) * 0.97 + c, (z - 4.365) * 0.96 + 4.365) for x, z in n3], n2, [(0, W0 - 0.02), (0, W0 + 0.02), (0.5, W0 + 0.05), (1, W0 + 0.055), (1, W0 - 0.02)])


def mensolina(mat, x, z0, z1, w, k, d):
    """mensola a voluta con la foglia davanti."""
    h = z1 - z0
    kit.wedge(mat, x - w / 2, x + w / 2, [(d - 0.05, z1), (d - 0.05, z0 + 0.16 * h), (d + 0.35 * k, z0 + 0.16 * h), (d + 0.50 * k, z0 + 0.40 * h), (d + 0.80 * k, z0 + 0.62 * h), (d + k, z0 + 0.80 * h), (d + k, z1)])
    box(mat, x - w * 0.42, x + w * 0.42, z0, z0 + 0.18 * h, d - 0.05, d + 0.46 * k)
    for e in (-0.30, 0.0, 0.30):
        nastro(mat, [(x + e * w * 0.7, z0 + 0.22 * h), (x + e * w * 1.1, z0 + 0.45 * h), (x + e * w * 1.25, z0 + 0.72 * h)], [0.10 * w, 0.24 * w, 0.20 * w], d, d + (0.72 if e else 0.80) * k)
    for s in LAT:
        box(mat, *sorted((x + s * w * 0.44, x + s * w * 0.52)), z0 + 0.62 * h, z1 - 0.02, d - 0.05, d + k * 1.05)


def ordine_basso(S):
    for s in LAT:
        # zoccolo a due riprese con la sua cornice, basi, lesene
        pl = pianta_bassa(s)
        corsa(ZO, pl, [(0.13, -0.4), (0.13, 1.00), (0.09, 1.08), (0.09, 2.30)], -0.4)
        corsa(ZO, pl, [(0.09, 2.27), (0.11, 2.30), (0.11, 2.36), (0.17, 2.42), (0.18, 2.46), (0.24, 2.50), (0.25, 2.55), (0.22, ZZ)], -0.4)
        for x in BASSE:
            c = s * x
            corsa(CB, [(c - 0.39, -0.4), (c - 0.39, 0.0), (c + 0.39, 0.0), (c + 0.39, -0.4)],
                  [(0.13, ZZ - 0.02), (0.13, 2.74), (0.11, 2.75), (0.135, 2.79), (0.135, 2.84), (0.11, 2.88), (0.07, 2.90), (0.055, 2.94), (0.07, 2.98), (0.09, 3.00), (0.09, 3.06), (0.05, 3.09), (0.03, 3.12), (0.0, 3.16)], -0.3)
            box(LE, c - 0.39, c + 0.39, 3.10, ZL + 0.05, -0.4, 0.0)
            capitello_basso(S, c)
        for a, b in ((O2, I1), (O3, I2), (2.30, I3)):      # fascia di base fra le lesene
            p, q = tra(s, a, b)
            corsa(CB, [(p, WB), (q, WB)], [(0.03, ZZ - 0.02), (0.03, 3.02), (0.06, 3.05), (0.06, 3.10), (0.02, 3.16), (0.0, 3.18)], -0.2)
        for a, b in ((O2, I1), (O3, I2)):
            p, q = tra(s, a, b)
            ghirlanda(SB, p, q, 12.35, WB + 0.02)
    # risvolti sui fianchi
    for s in LAT:
        box(FB, *tra(s, O1 - 0.5, O1), 2.5, AR + 0.1, -1.3, -0.02)


def trabeazione_bassa():
    pl = [(-O1, -1.25), (-O1, 0.0), (O1, 0.0), (O1, -1.25)]
    corsa(CB, pl, [(0.0, AR), (0.02, AR + 0.005), (0.02, 12.59), (0.05, 12.61), (0.05, 12.72), (0.08, 12.73), (0.09, 12.77), (0.12, 12.80), (0.13, 12.85), (0.13, 12.875), (0.0, FG)], -0.5)
    corsa(FR, pl, [(0.0, FG - 0.02), (0.0, CO + 0.05)], -0.5)
    box(OM, -O1 - 0.04, O1 + 0.04, 12.632, 12.708, 0.0, 0.054)
    dentini(CB, -O1 - 0.02, O1 + 0.02, 12.635, 12.705, 0.03, 0.10, 0.155)
    perle(CB, -O1 - 0.08, O1 + 0.08, 12.79, 0.10, 0.17, 0.045)
    corsa(CB, pl, [(0.0, CO), (0.03, CO + 0.02), (0.06, CO + 0.05), (0.075, CO + 0.10), (0.06, CO + 0.15), (0.05, 13.62), (0.09, 13.63), (0.09, 13.74), (0.17, 13.75), (0.19, 13.79), (0.24, 13.83), (0.26, 13.86), (0.26, 14.07), (0.50, 14.075),
                   (0.50, 14.22), (0.54, 14.24), (0.55, 14.29), (0.63, 14.33), (0.65, 14.36)], -0.5)
    corsa(SP, pl, [(0.64, 14.355), (0.665, 14.36), (0.66, CZ - 0.01), (0.60, CZ)], -1.0)
    # squame, dentelli, mensole coi fiori fra l'una e l'altra, tagli verticali della corona, perline
    n = 142
    for k in range(n):
        c = -O1 - 0.06 + (k + 0.5) * (2 * O1 + 0.12) / n
        for j, z in enumerate((13.485, 13.545)):
            x = c + (0.078 if j else 0.0)
            kit.add(CB, [kit.P(x - 0.075, z + 0.055, 0.055), kit.P(x + 0.075, z + 0.055, 0.055), kit.P(x, z - 0.02, 0.075), kit.P(x, z + 0.03, 0.115)], [[0, 2, 3], [2, 1, 3], [1, 0, 3]])
    box(OM, -O1 - 0.088, O1 + 0.088, 13.633, 13.738, 0.0, 0.094)
    box(OM, -O1 - 0.255, O1 + 0.255, 13.87, 14.065, 0.0, 0.264)
    dentini(CB, -O1 - 0.12, O1 + 0.12, 13.64, 13.735, 0.08, 0.18, 0.21)
    for k in range(37):
        c = (k - 18) * 0.5911
        kit.wedge(SB, c - 0.10, c + 0.10, [(0.20, 14.08), (0.20, 13.86), (0.30, 13.855), (0.36, 13.91), (0.47, 13.95), (0.485, 14.0), (0.485, 14.08)])
        box(SB, c - 0.115, c + 0.115, 14.02, 14.08, 0.2, 0.50)
        nastro(SB, [(c, 13.86), (c, 13.94), (c, 14.01)], [0.05, 0.12, 0.08], 0.2, 0.515)
        for q in (-0.045, 0.045):
            box(OM, c + q - 0.016, c + q + 0.016, 14.10, 14.205, 0.49, 0.504)
        if k < 36:
            m = c + 0.2955
            uovo(SB, m, 14.035, 0.27, 0.10, 0.06, 0.12)
            for q in LAT:
                nastro(SB, [(m, 14.0), (m + q * 0.10, 14.035), (m + q * 0.155, 14.06)], [0.05, 0.06, 0.02], 0.26, 0.36)
    perle(CB, -O1 - 0.55, O1 + 0.55, 14.265, 0.545, 0.115, 0.035)
    for s in LAT:                                          # sui risvolti le stesse cose, più rade
        with faccia(*(((O1, 0.0), (O1, -1.25)) if s > 0 else ((-O1, -1.25), (-O1, 0.0)))) as w:
            dentini(CB, -w, w, 13.64, 13.735, 0.08, 0.18, 0.21)
            for k in range(2):
                box(SB, (k - 0.5) * 0.59 - 0.10, (k - 0.5) * 0.59 + 0.10, 13.90, 14.08, 0.2, 0.48)
    lontana(SB, rett(-O1 - 0.3, O1 + 0.3, 13.88, 14.07), 0.2, 0.36)


# ---- portale -----------------------------------------------------------------------------------------------------------------------------------------------
def porta():
    d = -0.52
    box(PO, -1.52, 1.52, SO, 6.42, d - 0.08, d)
    col = [(-1.47, -1.20), (-1.13, -0.50), (-0.43, -0.03), (0.03, 0.43), (0.50, 1.13), (1.20, 1.47)]
    righe = [(0.72, 1.10), (1.17, 1.98), (2.05, 2.38), (2.45, 3.28), (3.33, 3.62), (3.76, 4.52), (4.60, 4.92), (5.00, 5.82), (5.90, 6.30)]
    for z0, z1 in righe:
        for x0, x1 in col:
            anello(PO, rett(x0 + 0.045, x1 - 0.045, z0 + 0.045, z1 - 0.045), rett(x0, x1, z0, z1), [(0, d - 0.01), (0, d + 0.012), (1, d + 0.035), (1, d - 0.01)])
            a, b, c, e = x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05
            m = min(b - a, e - c) * 0.42
            v = [kit.P(a, c, d), kit.P(b, c, d), kit.P(b, e, d), kit.P(a, e, d), kit.P(a + m, c + m, d + 0.085), kit.P(b - m, c + m, d + 0.085), kit.P(b - m, e - m, d + 0.085), kit.P(a + m, e - m, d + 0.085)]
            kit.add(PO, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])
    for x in (-1.165, 1.165):
        box(PO, x - 0.03, x + 0.03, SO, 3.70, d, d + 0.05)
    box(PO, -1.5, 1.5, 3.64, 3.73, d, d + 0.06)
    box(PO, -0.03, 0.03, SO, 6.35, d, d + 0.05)
    lontana(PO, rett(-1.51, 1.51, SO, 6.42), 0, d + 0.055, False)
    for k in range(26):                                    # punte di ferro contro i colombi
        tube(FE, (-1.42 + 2.84 * k / 25, 6.36, -0.44), (-1.42 + 2.84 * k / 25, 6.27, -0.40), 0.012, 0.003, seg=3)


def portale():
    d = 0.02
    solido(FB, rett(-2.36, 2.36, 0.3, 7.60), [(rett(-1.50, 1.50, SO - 0.05, 6.38), None)], -0.60, d)
    # stipiti a tre risalti
    fuori = lambda k: rett(-1.50 - k, 1.50 + k, SO, 6.38 + k)
    for a, b, e in ((0.0, 0.17, 0.05), (0.16, 0.34, 0.09), (0.33, 0.44, 0.14), (0.43, 0.50, 0.17)):
        for s in LAT:
            box(CB, *tra(s, 1.50 + a, 1.50 + b), SO, 6.38 + b, -0.3 if a else -0.5, d + e)
        box(CB, -1.50 - a, 1.50 + a, 6.38 + a, 6.38 + b, -0.3 if a else -0.5, d + e)
    for s in LAT:                                          # lesenine e mensoloni
        c = s * 2.20
        box(CB, c - 0.16, c + 0.16, SO, 6.36, -0.2, d + 0.10)
        anello(CB, rett(c - 0.09, c + 0.09, 1.0, 6.18), rett(c - 0.15, c + 0.15, 0.94, 6.24), [(0, d + 0.09), (0, d + 0.11), (1, d + 0.135), (1, d + 0.09)])
        corsa(SB, [(c - 0.16, -0.1), (c - 0.16, d + 0.10), (c + 0.16, d + 0.10), (c + 0.16, -0.1)], [(0.0, 6.33), (0.03, 6.36), (0.03, 6.40), (0.06, 6.43), (0.06, 6.48), (0.0, 6.50)], -0.1)
        pr = [(-0.1, 7.56), (-0.1, 6.47), (d + 0.12, 6.47), (d + 0.17, 6.62), (d + 0.15, 6.80), (d + 0.20, 7.05), (d + 0.33, 7.28), (d + 0.44, 7.42), (d + 0.45, 7.56)]
        kit.wedge(SB, c - 0.145, c + 0.145, pr)
        for q in (-0.085, 0.0, 0.085):                     # foglia lunga coi bordi a dentini
            v = [(d + 0.13, 6.55), (d + 0.20, 6.66), (d + 0.19, 6.86), (d + 0.25, 7.08), (d + 0.375, 7.30), (d + 0.47, 7.46)]
            kit.wedge(SB, c + q - 0.034, c + q + 0.034, v + [(a - 0.05, z) for a, z in v[::-1]])
        for k in range(5):                                 # lobi della foglia che scende
            z = 6.62 + 0.165 * k
            e = d + 0.17 + max(0.0, z - 6.85) * 0.42
            for q in LAT:
                nastro(SB, [(c + q * 0.02, z + 0.12), (c + q * 0.085, z + 0.05), (c + q * 0.125, z - 0.05)], [0.05, 0.085, 0.03], e - 0.06, e + 0.055)
        for q in LAT:
            with faccia((c + 0.145, d + 0.45), (c + 0.145, d)) if q > 0 else faccia((c - 0.145, d), (c - 0.145, d + 0.45)) as w:
                chiocciola(SB, q * -0.06, 7.36, 0.13, 0.0, 0.03, q, 1.3, 0.28)
    # fregio e cornice, più avanti sopra i mensoloni
    x0, x1, k = 2.38, 2.01, 0.13
    pl = [(-x0, WB), (-x0, d + k), (-x1, d + k), (-x1, d), (x1, d), (x1, d + k), (x0, d + k), (x0, WB)]
    corsa(CB, pl, [(0.0, 7.40), (0.03, 7.43), (0.03, 7.49), (0.08, 7.54), (0.10, 7.57), (0.10, 7.70), (0.42, 7.71), (0.44, 7.73), (0.44, 7.80), (0.49, 7.82), (0.49, 7.86), (0.52, 7.87), (0.57, 7.95), (0.63, 8.01), (0.64, 8.03)], -0.3)
    corsa(SP, pl, [(0.63, 8.025), (0.655, 8.03), (0.655, 8.06), (0.60, 8.07)], -0.7)
    for a, b, e in ((-x0 - 0.36, -x1 + 0.30, k), (-x1 + 0.36, x1 - 0.36, 0.0), (x1 - 0.30, x0 + 0.36, k)):
        n = max(3, round((b - a) / 0.29))
        for i in range(n):                                 # mensoline con la foglia, rosette in mezzo
            c = a + (i + 0.5) * (b - a) / n
            box(SB, c - 0.055, c + 0.055, 7.58, 7.71, d + e + 0.08, d + e + 0.41)
            nastro(SB, [(c, 7.57), (c, 7.63), (c, 7.70)], [0.05, 0.13, 0.12], d + e + 0.08, d + e + 0.435)
            if i < n - 1:
                uovo(SB, c + (b - a) / n / 2, 7.66, d + e + 0.12, 0.075, 0.045, 0.20)
    for a, b, e in ((-x0 - 0.52, -x1 + 0.50, k), (-x1 + 0.54, x1 - 0.54, 0.0), (x1 - 0.50, x0 + 0.52, k)):
        archetti(a, b, 7.875, d + e + 0.53, 0.165)
    for s in LAT:                                          # e sui fianchi della cornice
        with faccia(*(((x0, d + k), (x0, WB)) if s > 0 else ((-x0, WB), (-x0, d + k)))) as w:
            box(SB, -0.05, 0.05, 7.58, 7.71, 0.08, 0.41)
    lontana(SB, rett(-x0 - 0.3, x0 + 0.3, 7.59, 7.71), d, d + 0.34)
    timpano_portale(d + 0.02)
    ovale()
    for s in LAT:                                          # angeli su un dado
        box(CB, *tra(s, 1.40, 2.20), 8.6, 9.26, WB, 0.52)
        box(CB, *tra(s, 1.37, 2.23), 9.25, 9.32, WB, 0.55)
        with_ali(s * 1.67, 9.32, 0.26, s)
    porta()


def archetti(a, b, z, d, passo, gira=None):
    """ovoli a foglia: archetto e fogliolina, inclinati con la gola; gira(x) = (x, z, giro) per seguirli su un arco."""
    n = max(1, round((b - a) / passo))
    p = (b - a) / n
    for i in range(n):
        c = a + (i + 0.5) * p
        x0, z0, t = gira(c) if gira else (c, z, 0.0)
        ct, st = math.cos(t), math.sin(t)
        q = lambda u, h, e: kit.P(x0 + u * ct - h * st, z0 + u * st + h * ct, d + e + 0.55 * h)
        v, f = [], []
        for k in range(6):
            g = math.pi * k / 5
            for r in (1.0, 0.70):
                v.append(q(p * 0.47 * r * math.cos(g), 0.02 + 0.125 * r * math.sin(g), 0.012 + 0.018))
        f = [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(5)]
        kit.add(SB, v, f)
        kit.add(SB, [q(0.0, 0.0, 0.0), q(p * 0.17, 0.06, 0.0), q(0.0, 0.10, 0.01), q(-p * 0.17, 0.06, 0.0), q(0.0, 0.055, 0.045)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])


def timpano_portale(d):
    """frontone curvo spezzato: arco di raggio 3,60 col centro a 6,02, tagliato a 0,86 dall'asse; dadi e cartoccio in mezzo."""
    ZC, R = 6.02, 3.60
    a0, a1 = math.acos(2.97 / R), math.acos(0.86 / R)
    n = 9
    for s in LAT:
        an = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        ri = R - 0.62
        linea = [(-ri * math.cos(a), ZC + ri * math.sin(a)) for a in an]
        linea = linea if s < 0 else [(-x, z) for x, z in linea[::-1]]
        sagoma(CB, linea, [(0.0, 0.16), (0.05, 0.18), (0.06, 0.24), (0.12, 0.25), (0.14, 0.30), (0.17, 0.30), (0.30, 0.31), (0.30, 0.56), (0.40, 0.57), (0.41, 0.61), (0.44, 0.62), (0.52, 0.72), (0.58, 0.76)], 0.0, -0.15)
        sagoma(SP, linea, [(0.575, 0.75), (0.585, 0.78), (0.62, 0.78)], 0.0, -0.15)
        for i in range(7):                                 # foglie sotto la corona
            a = a0 + (a1 - a0) * (i + 0.7) / 7
            x, z = -(ri + 0.235) * math.cos(a), ZC + (ri + 0.235) * math.sin(a)
            t = a - math.pi / 2
            for u in (-0.09, 0.09):
                q = [(x + u * math.cos(t) - h * math.sin(t) * -1 * 0, z + 0) for h in (0,)]
            ct, st = math.sin(a), math.cos(a)              # tangente (ct, st) verso l'asse
            g = lambda u, h: (s * -(x + u * ct - h * st * 1.0), z + u * st + h * ct)
            for u in (-0.075, 0.075):
                nastro(SB, [g(u, -0.07), g(u * 1.3, 0.0), g(u, 0.065)], [0.05, 0.13, 0.10], 0.25, 0.52)
            nastro(SB, [g(0.19, -0.02), g(0.19, 0.05)], [0.05, 0.08], 0.25, 0.45)
        ro = ri + 0.435
        gira = lambda u: (s * -(ro * math.cos(a0 + u / ro)), ZC + ro * math.sin(a0 + u / ro), s * -(math.pi / 2 - (a0 + u / ro)))
        archetti(0.05, (a1 - a0) * ro, 0, 0.615, 0.165, gira)
        # fondo del timpano, che si incava verso il dado
        p = [(2.35, 8.0), (2.30, 8.04)] + [(ri * math.cos(a) * 1.005, ZC + ri * math.sin(a) + 0.03) for a in an if ZC + ri * math.sin(a) > 8.1] + [(0.92, 8.86), (1.02, 8.70), (0.93, 8.50), (0.80, 8.42), (0.80, 8.0)]
        solido(FB, p if s > 0 else [(-x, z) for x, z in p[::-1]], [], WB, d + 0.14)
        lontana(CB, [(s * x, z) for x, z in ([(2.97, 8.07), (2.35, 8.75), (1.60, 9.25), (0.88, 9.52), (0.95, 8.95), (2.20, 8.07)])][::s], 0.0, 0.62)
    # dado coi due gradini e cartoccio
    corsa(CB, [(-0.84, WB), (-0.84, 0.30), (0.84, 0.30), (0.84, WB)], [(0.0, 8.05), (0.0, 8.30), (0.02, 8.32), (0.05, 8.35), (0.05, 8.40), (0.0, 8.43)], -0.3)
    box(SP, -0.62, 0.62, 8.06, 8.22, 0.30, 0.312)
    prisma(SB, [(-0.40, 8.43), (0.40, 8.43), (0.32, 8.70), (0.30, 9.08), (-0.30, 9.08), (-0.32, 8.70)], WB, 0.26)
    corsa(SB, [(-0.33, 0.1), (-0.33, 0.26), (0.33, 0.26), (0.33, 0.1)], [(0.0, 9.0), (0.03, 9.02), (0.05, 9.07), (0.05, 9.13), (0.08, 9.15), (0.08, 9.19), (0.0, 9.20)], -0.2)
    dentini(SB, -0.34, 0.34, 9.075, 9.125, 0.28, 0.34, 0.09)
    anello(SB, ell(0.0, 8.75, 0.215, 0.255, 20), ell(0.0, 8.75, 0.255, 0.295, 20), [(0, 0.2), (0, 0.30), (0.5, 0.33), (1, 0.30), (1, 0.2)])
    box(OM, -0.17, 0.17, 8.56, 8.94, 0.2, 0.266)
    posa(SC, cherubino(), 0.0, 8.775, 0.27, 1.05)
    for s in LAT:
        p = curvo(spec(s, [(0.36, 9.08), (0.30, 8.95), (0.36, 8.78), (0.52, 8.62), (0.68, 8.50)]), 4)
        nastro(SB, p, 0.085, WB, 0.36)
        chiocciola(SB, s * 0.445, 9.065, 0.105, 0.0, 0.38, s, 1.5, 0.30)
        chiocciola(SB, s * 0.745, 8.575, 0.120, 0.0, 0.38, s, 1.5, 0.30)
        nastro(SB, curvo(spec(s, [(0.55, 9.06), (0.66, 8.98), (0.50, 8.88), (0.44, 8.80), (0.62, 8.78), (0.70, 8.70)]), 3), 0.05, WB, 0.22)
        nastro(SB, spec(s, [(0.52, 8.55), (0.56, 8.66), (0.62, 8.70)]), [0.03, 0.08, 0.03], 0.1, 0.33)


def with_ali(x, z, d, s):
    """angelo con le ali: s = 1 a destra (guarda a sinistra), -1 a sinistra."""
    v = -s                                                 # la scultura guarda a destra
    posa(SC, angelo(), x, z, d, 1.0, v)
    q = lambda a, b: (x + v * a, z + b)
    # ala: bordo tondo in cima, copritrici a scaglie, penne maestre lunghe
    for k in range(9):
        t = k / 8
        a, b = (-0.585 + 0.36 * t, 1.26 - 0.06 * t), (-0.755 + 0.46 * t, 0.40 + 0.40 * t ** 1.5)
        m = ((a[0] + b[0]) / 2 - 0.030 * (1 - t), (a[1] + b[1]) / 2)
        e = d - 0.10 + 0.012 * k
        nastro(SC, [q(*a), q(*m), q(a[0] * 0.10 + b[0] * 0.90, a[1] * 0.10 + b[1] * 0.90), q(*b)], [0.075, 0.080, 0.070, 0.025], e - 0.08, e + 0.02 * (k % 2))
    for r in range(5):
        for k in range(4 if r % 2 else 5):
            a, b = -0.50 + 0.088 * k + 0.044 * (r % 2) + 0.022 * r, 1.62 - 0.105 * r - 0.012 * k
            if a < -0.10:
                nastro(SC, [q(a, b), q(a - 0.012, b - 0.075), q(a - 0.026, b - 0.150)], [0.075, 0.088, 0.035], d - 0.14, d + 0.045 - 0.013 * r)
    osso = curvo([(-0.09, 1.52), (-0.115, 1.72), (-0.21, 1.81), (-0.35, 1.76), (-0.47, 1.60), (-0.57, 1.38), (-0.63, 1.10)], 3)
    nastro(SC, [q(*p) for p in osso], [0.07 + 0.075 * math.sin(math.pi * min(1.0, 0.12 + 0.95 * k / (len(osso) - 1))) for k in range(len(osso))], d - 0.16, d + 0.05)
    for k in range(9):                                     # penne corte lungo il bordo
        i = 3 + round((len(osso) - 5) * k / 8)
        (xa, za), (xb, zb) = osso[i - 1], osso[i + 1]
        g = math.hypot(xb - xa, zb - za)
        tx, tz = (xb - xa) / g, (zb - za) / g
        cx, cz = osso[i]
        nastro(SC, [q(cx - 0.050 * tz - 0.045 * tx, cz + 0.050 * tx - 0.045 * tz), q(cx + 0.055 * tz + 0.045 * tx, cz - 0.055 * tx + 0.045 * tz)], [0.045, 0.055], d + 0.02, d + 0.072)
    lontana(SC, [q(*p) for p in ((-0.10, 1.45), (-0.13, 1.75), (-0.25, 1.80), (-0.47, 1.58), (-0.63, 1.05), (-0.77, 0.40), (-0.45, 0.55), (-0.28, 0.80))], d - 0.12, d + 0.03)


def ell(c, z, a, b, n, t0=0.0):
    return [(c + a * math.cos(t0 + 2 * math.pi * k / n), z + b * math.sin(t0 + 2 * math.pi * k / n)) for k in range(n)]


def ovale():
    """ovale raggiato col monogramma, cornice a conca coi baccelli e quattro cartocci sul bordo."""
    zc, n = 10.46, 40
    fuori, bordo, fondo = ell(0, zc, 0.92, 1.235, n), ell(0, zc, 0.875, 1.18, n), ell(0, zc, 0.655, 0.905, n)
    anello(SC, bordo, fuori, [(0, 0.0), (0, 0.285), (0.5, 0.315), (1, 0.285), (1, WB - 0.02)])
    anello(FB, fondo, bordo, [(0, 0.0), (0, 0.155), (0.35, 0.165), (0.7, 0.20), (1, 0.275), (1, 0.0)])
    prisma(FB, ell(0, zc, 0.64, 0.89, n), WB, 0.135)
    anello(SC, ell(0, zc, 0.610, 0.855, n), fondo, [(0, 0.1), (0, 0.17), (0.5, 0.20), (1, 0.17), (1, 0.1)])
    for k in range(56):                                    # filo di perle
        t = 2 * math.pi * k / 56
        ball(SC, 0.632 * math.cos(t), zc + 0.880 * math.sin(t), 0.195, 0.022, seg=5)
    for k in range(40):                                    # baccelli della conca, con la punta tonda in fuori, e fra l'uno e l'altro una punta
        t = 2 * math.pi * (k + 0.5) / 40
        c, s_ = math.cos(t), math.sin(t)
        nx, nz = c / 0.77, s_ / 1.05                       # normale all'ellisse
        g = math.hypot(nx, nz)
        nx, nz = nx / g, nz / g
        p = [(c * a, zc + s_ * b, e) for a, b, e in ((0.670, 0.925, 0.170), (0.740, 1.012, 0.200), (0.810, 1.098, 0.245), (0.855, 1.152, 0.280))]
        w = 0.5 * 2 * math.pi / 40 * math.hypot(0.77 * s_, 1.05 * c) * 0.80
        v = []
        for (x, z, e), h in zip(p, (0.72, 0.95, 0.95, 0.45)):
            for u, k_ in ((-1, 0.0), (0, 0.042), (1, 0.0)):
                v.append(kit.P(x - nz * u * w * h, z + nx * u * w * h, e + k_))
        kit.add(SC, v, [[a + i, a + i + 1, a + i + 4, a + i + 3] for a in (0, 3, 6) for i in (0, 1)])
    for k in range(28):                                    # raggi, uno dritto e uno a fiamma
        t = 2 * math.pi * (k + 0.5) / 28
        c, s_ = math.cos(t), math.sin(t)
        o = lambda q, u: (c * (0.35 + 0.255 * q) - s_ * u, zc + s_ * (0.47 + 0.365 * q) + c * u)
        if k % 2:
            nastro(SC, [o(0, 0), o(0.5, 0), o(1.0, 0)], [0.085, 0.050, 0.006], 0.13, 0.20)
        else:
            nastro(SC, [o(0, 0), o(0.3, 0.022), o(0.6, -0.022), o(0.82, 0.016), o(1.0, 0)], [0.060, 0.050, 0.040, 0.028, 0.006], 0.13, 0.19)
    lontana(SC, [((0.36 if k % 2 else 0.60) * math.cos(math.pi * k / 14), zc + (0.47 if k % 2 else 0.83) * math.sin(math.pi * k / 14)) for k in range(28)], 0.12, 0.165)
    dentro = ell(0, zc, 0.375, 0.485, 28)
    prisma(SC, dentro, 0.1, 0.20)
    anello(SC, ell(0, zc, 0.345, 0.45, 28), dentro, [(0, 0.15), (0, 0.215), (1, 0.225), (1, 0.15)])
    e0, e1 = 0.19, 0.245                                   # IHS, croce sulla sbarra, tre chiodi
    for x in (-0.055, 0.075):
        box(SC, x - 0.021, x + 0.021, zc - 0.075, zc + 0.145, e0, e1)
        for z in (zc - 0.075, zc + 0.135):
            box(SC, x - 0.036, x + 0.036, z, z + 0.018, e0, e1)
    box(SC, -0.055, 0.075, zc + 0.02, zc + 0.05, e0, e1)
    box(SC, -0.006, 0.026, zc + 0.03, zc + 0.375, e0, e1)
    box(SC, -0.085, 0.105, zc + 0.265, zc + 0.30, e0, e1)
    nastro(SC, curvo([(-0.215, zc - 0.05), (-0.18, zc - 0.075), (-0.155, zc - 0.03), (-0.155, zc + 0.145)], 3), 0.036, e0, e1)
    box(SC, -0.185, -0.125, zc + 0.13, zc + 0.15, e0, e1)
    nastro(SC, curvo([(0.225, zc + 0.10), (0.185, zc + 0.145), (0.145, zc + 0.10), (0.185, zc + 0.035), (0.225, zc - 0.03), (0.185, zc - 0.075), (0.14, zc - 0.03)], 3), 0.036, e0, e1)
    for x in (-0.15, 0.01, 0.17):
        nastro(SC, [(0.01 + (x - 0.01) * 0.15, zc - 0.33), (0.01 + (x - 0.01) * 0.85, zc - 0.17)], 0.026, e0, e1 - 0.015)
        nastro(SC, [(0.01 + (x - 0.01) * 0.80 - 0.035, zc - 0.185), (0.01 + (x - 0.01) * 0.92, zc - 0.14), (0.01 + (x - 0.01) * 0.80 + 0.035, zc - 0.185)], 0.02, e0, e1 - 0.015)
    # cartocci: in cima, in fondo e ai lati
    for s in LAT:
        nastro(SC, curvo([(-0.24, zc + s * 1.13), (-0.12, zc + s * 1.225), (0.12, zc + s * 1.225), (0.24, zc + s * 1.13)], 3), [0.10, 0.13, 0.15, 0.17, 0.17, 0.17, 0.15, 0.13, 0.12, 0.10], 0.25, 0.38)
        for q in LAT:
            chiocciola(SC, q * 0.29, zc + s * 1.10, 0.085, 0.25, 0.40, q, 1.3, 0.34)
            nastro(SC, [(q * 0.05, zc + s * 1.20), (q * 0.12, zc + s * 1.24), (q * 0.20, zc + s * 1.17)], [0.06, 0.09, 0.03], 0.34, 0.42)
        nastro(SC, curvo([(s * 0.90, zc + 0.27), (s * 0.945, zc + 0.10), (s * 0.945, zc - 0.10), (s * 0.90, zc - 0.27)], 3), [0.09, 0.11, 0.13, 0.13, 0.13, 0.13, 0.13, 0.12, 0.11, 0.09], 0.22, 0.375)
        chiocciola(SC, s * 0.86, zc - 0.32, 0.080, 0.22, 0.40, -s, 1.3, 0.34)
        nastro(SC, [(s * 0.86, zc + 0.31), (s * 0.99, zc + 0.31)], 0.05, 0.22, 0.39)
        nastro(SC, [(s * 0.93, zc + 0.14), (s * 0.90, zc + 0.02), (s * 0.94, zc - 0.10)], [0.05, 0.10, 0.03], 0.32, 0.41)


def gradinata():
    """cinque gradini su tre lati, con la ringhiera a riccio lungo il muro."""
    for k, (x, d) in enumerate(((2.58, 1.45), (3.15, 1.95), (3.72, 2.45), (4.30, 2.95), (5.45, 3.70))):
        z = SO - 0.134 * k
        pl = [(-x, -0.6), (-x, d - 0.12), (-x + 0.12, d), (x - 0.12, d), (x, d - 0.12), (x, -0.6)]
        corsa(GR, pl, [(-0.05, z - 0.40), (-0.05, z - 0.055), (0.0, z - 0.045), (0.015, z - 0.022), (0.0, z)], -0.75 if k else -1.0)
    box(GR, -1.9, 1.9, 0.3, SO, -0.7, 0.8)
    for s in LAT:
        p = [(2.52, 1.62, SO), (3.45, 1.24, 0.40), (4.62, 0.80, 0.13)]
        for (x, z, b) in p:
            tube(FE, (s * x, b - 0.02, 0.42), (s * x, z, 0.42), 0.016, seg=5)
        linea = curvo([(2.30, 1.56), (2.22, 1.64), (2.30, 1.71), (2.40, 1.67), (2.52, 1.62)], 2) + [(3.45, 1.24), (4.62, 0.80)] + curvo([(4.70, 0.76), (4.82, 0.66), (4.76, 0.57), (4.66, 0.62)], 2)
        nastro(FE, spec(s, linea), 0.030, 0.41, 0.43)


# ---- ordine alto ------------------------------------------------------------------------------------------------------------------------------------------
GIRO_A = [(-XM, -1.30), (-XM, WH), (-7.60, WH), (-7.60, 0.0), (7.60, 0.0), (7.60, WH), (XM, WH), (XM, -1.30)]


def ordine_alto(S):
    F = [(rett(-1.17, 1.17, 15.62, 19.97), None)] + [(rett(s * 5.42 - 0.745, s * 5.42 + 0.745, 15.62, 18.70), None) for s in LAT]
    solido(FH, rett(-XM, XM, CZ - 0.2, FA + 0.1), F, -0.70, WH)
    box(FH, -XM, XM, CZ - 0.2, 15.55, -1.3, -0.65)
    for s in LAT:
        for x in ALTE:
            c = s * x
            pl = [(c - 0.39, -0.4), (c - 0.39, 0.0), (c + 0.39, 0.0), (c + 0.39, -0.4)]
            corsa(SP, pl, [(0.14, CZ - 0.05), (0.14, 14.92), (0.12, 14.94)], -0.3)
            corsa(SP, pl, [(0.12, 14.93), (0.145, 14.97), (0.145, 15.03), (0.11, 15.07), (0.07, 15.09), (0.05, 15.14), (0.07, 15.19), (0.10, 15.21), (0.10, 15.29), (0.05, 15.33), (0.02, 15.36)], -0.3)
            box(FH, c - 0.39, c + 0.39, 15.33, AH + 0.05, -0.4, 0.0)
            capitello_alto(S, c)
        p, q = tra(s, VO, UI)
        ghirlanda(SC, p, q, 22.72, WH + 0.02)
        corsa(CH, [(p, WH), (q, WH)], [(0.0, 22.10), (0.02, 22.12), (0.06, 22.16), (0.07, 22.20), (0.0, 22.22)], -0.1)
        finestra_lato(s * 5.42)
        volute(s)
    finestra_grande()
    trabeazione_alta()
    timpano()


def vetrata(c, w, z0, z1, nc, nr, d=-0.50):
    box(VT, c - w - 0.02, c + w + 0.02, z0 - 0.1, z1 + 0.02, d - 0.08, d)
    for k in range(1, nc):
        x = c - w + 2 * w * k / nc
        box(FE, x - 0.016, x + 0.016, z0, z1, d - 0.02, d + 0.03)
    for k in range(1, nr):
        z = z0 + (z1 - z0) * k / nr
        box(FE, c - w, c + w, z - 0.016, z + 0.016, d - 0.02, d + 0.025)


def davanzale(c, w, z=15.62):
    corsa(CH, [(c - w + 0.26, WH), (c - w + 0.26, WH + 0.06), (c + w - 0.26, WH + 0.06), (c + w - 0.26, WH)], [(0.0, z - 0.34), (0.02, z - 0.32), (0.05, z - 0.26), (0.10, z - 0.22), (0.12, z - 0.17), (0.18, z - 0.14), (0.20, z - 0.10)], -0.6)
    corsa(SP, [(c - w + 0.26, WH), (c - w + 0.26, WH + 0.06), (c + w - 0.26, WH + 0.06), (c + w - 0.26, WH)], [(0.20, z - 0.105), (0.24, z - 0.08), (0.26, z - 0.03), (0.24, z)], -0.6)


def finestra_lato(c):
    """finestra con le lesenine scanalate, timpano curvo spezzato e vaso fiammeggiante."""
    d = WH
    vetrata(c, 0.745, 15.62, 18.70, 3, 6)
    davanzale(c, 1.36)
    for a, b, e in ((0.0, 0.07, 0.03), (0.06, 0.13, 0.055)):
        for s in LAT:
            box(CH, *sorted((c + s * (0.745 + a), c + s * (0.745 + b))), 15.6, 18.70 + b, d - 0.3, d + e)
        box(CH, c - 0.745 - a, c + 0.745 + a, 18.70 + a, 18.70 + b, d - 0.3, d + e)
    for s in LAT:
        x = c + s * 0.985
        box(CH, x - 0.12, x + 0.12, 15.6, 18.62, d - 0.05, d + 0.08)
        for q in (-0.07, 0.0, 0.07):
            box(CH, x + q - 0.020, x + q + 0.020, 15.72, 18.54, d + 0.05, d + 0.11)
        corsa(SC, [(x - 0.12, d - 0.05), (x - 0.12, d + 0.08), (x + 0.12, d + 0.08), (x + 0.12, d - 0.05)], [(0.0, 18.60), (0.035, 18.62), (0.035, 18.66), (0.0, 18.67), (0.0, 18.69), (0.04, 18.71), (0.04, 18.76), (0.0, 18.77)], -0.05)
        kit.wedge(CH, x - 0.105, x + 0.105, [(d - 0.05, 19.12), (d - 0.05, 18.76), (d + 0.09, 18.76), (d + 0.10, 18.90), (d + 0.20, 19.00), (d + 0.20, 19.12)])
        for q in (-0.06, 0.0, 0.06):
            box(SC, x + q - 0.018, x + q + 0.018, 18.79, 18.92, d + 0.05, d + 0.125)
        for i in range(3):
            for j in range(2):
                kit.add(SC, [kit.P(x - 0.095 + 0.0633 * i, 18.955 + 0.065 * j, d + 0.205), kit.P(x - 0.095 + 0.0633 * (i + 1), 18.955 + 0.065 * j, d + 0.205), kit.P(x - 0.095 + 0.0633 * (i + 1), 19.02 + 0.065 * j, d + 0.205),
                             kit.P(x - 0.095 + 0.0633 * i, 19.02 + 0.065 * j, d + 0.205), kit.P(x - 0.063 + 0.0633 * i, 18.988 + 0.065 * j, d + 0.24)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    pl = [(c - 1.10, d), (c - 1.10, d + 0.19), (c - 0.86, d + 0.19), (c - 0.86, d + 0.03), (c + 0.86, d + 0.03), (c + 0.86, d + 0.19), (c + 1.10, d + 0.19), (c + 1.10, d)]
    corsa(CH, pl, [(0.0, 19.06), (0.02, 19.08), (0.03, 19.14), (0.08, 19.20), (0.09, 19.25), (0.15, 19.28), (0.15, 19.33), (0.19, 19.36), (0.20, 19.39), (0.0, 19.40)], -0.15)
    # timpano curvo aperto in mezzo
    a, h = 1.29, 0.93
    r = (a * a + h * h) / (2 * h)
    f0, f1 = math.asin(a / r), math.asin(0.37 / r)
    zc = 19.39 + h - r
    for s in LAT:
        li = [(c + s * -(r - 0.26) * math.sin(f0 + (f1 - f0) * k / 7), zc + (r - 0.26) * math.cos(f0 + (f1 - f0) * k / 7)) for k in range(8)]
        li = li if s > 0 else li[::-1]
        sagoma(CH, li, [(0.0, 0.08), (0.05, 0.10), (0.07, 0.17), (0.13, 0.18), (0.14, 0.24), (0.19, 0.25), (0.24, 0.33), (0.26, 0.33)], d, -0.05)
        p = [(c + s * -1.0, 19.35)] + [(x, z + 0.03) for x, z in (li if s > 0 else li[::-1]) if z > 19.40] + [(c + s * -0.42, 19.75), (c + s * -0.34, 19.52), (c + s * -0.20, 19.42), (c + s * -0.20, 19.35)]
        solido(FH, p if s < 0 else p[::-1], [], d - 0.05, d + 0.06)
        lontana(CH, [(c + s * u, z) for u, z in ((1.29, 19.39), (1.0, 19.87), (0.37, 20.27), (0.37, 19.98), (0.85, 19.70), (1.0, 19.39))][::s], d, d + 0.27)
    # vaso
    lathe(SC, c, d + 0.16, 19.39, [(0.0, 0.20), (0.06, 0.20), (0.09, 0.15), (0.13, 0.10), (0.19, 0.095), (0.22, 0.13), (0.30, 0.22), (0.40, 0.285), (0.50, 0.30), (0.60, 0.265), (0.68, 0.17), (0.73, 0.14), (0.76, 0.17), (0.80, 0.235), (0.85, 0.245), (0.88, 0.20), (0.93, 0.18)], seg=14, squash=0.8)
    for k in range(7):                                     # baccelli
        t = math.pi * k / 6
        q = lambda h, r_: (c + r_ * math.cos(t), 19.39 + h, d + 0.16 + 0.8 * r_ * math.sin(t))
        for (h0, r0), (h1, r1) in (((0.25, 0.16), (0.42, 0.30)), ((0.42, 0.30), (0.62, 0.265))):
            tube(SC, q(h0, r0), q(h1, r1), 0.030, 0.038, seg=5)
    for k in range(9):                                     # fiamme
        t = 2 * math.pi * k / 9
        x, y = c + 0.15 * math.cos(t), d + 0.16 + 0.11 * math.sin(t)
        lathe(SC, x, y, 20.28, [(0.0, 0.065), (0.14, 0.055), (0.24 + 0.05 * (k % 3), 0.030), (0.36 + 0.05 * (k % 3), 0.004)], seg=5)
    lathe(SC, c, d + 0.16, 20.28, [(0.0, 0.12), (0.25, 0.10), (0.45, 0.05), (0.62, 0.005)], seg=6)


def finestra_grande():
    d = WH
    vetrata(0.0, 1.17, 15.62, 19.97, 5, 8)
    davanzale(0.0, 2.05)
    for a, b, e in ((0.0, 0.13, 0.03), (0.12, 0.24, 0.07), (0.23, 0.34, 0.12)):
        for s in LAT:
            box(CH, *tra(s, 1.17 + a, 1.17 + b), 15.6, 19.97 + b, d - 0.3, d + e)
        box(CH, -1.17 - a, 1.17 + a, 19.97 + a, 19.97 + b, d - 0.3, d + e)
    box(FH, -1.54, 1.54, 20.28, 20.58, d - 0.05, d + 0.045)
    T = testa_ricci()
    for s in LAT:
        c = s * 1.72
        # dado, piede, stelo, coda di foglie, ricciolo, testa col cesto, triglifo
        box(CH, *tra(s, 1.53, 1.93), 15.6, 15.92, d - 0.05, d + 0.12)
        box(CH, *tra(s, 1.55, 1.86), 15.92, 16.27, d - 0.05, d + 0.12)
        nastro(SC, spec(s, [(1.58, 16.29), (1.70, 16.33), (1.72, 16.42)]), [0.05, 0.10, 0.09], d, d + 0.17)
        nastro(SC, curvo(spec(s, [(1.71, 16.36), (1.68, 16.62), (1.68, 16.78)]), 2), 0.075, d, d + 0.13)
        box(SC, *tra(s, 1.60, 1.77), 16.74, 16.83, d, d + 0.17)
        nastro(SC, curvo(spec(s, [(1.68, 16.82), (1.71, 17.15), (1.76, 17.50)]), 2), [0.07, 0.09, 0.10, 0.11, 0.13], d, d + 0.13)
        ghianda(SC, OM, spec(s, [(1.700, 18.70), (1.705, 18.40), (1.730, 18.10), (1.780, 17.80), (1.850, 17.52)]), lambda t: 0.060 + 0.105 * t, 8, 4, d + 0.05, 0.024)
        ball(SC, s * 1.88, 17.44, d + 0.10, 0.075, seg=7)
        lontana(SC, spec(s, [(1.64, 18.70), (1.76, 18.70), (1.86, 18.10), (2.00, 17.55), (1.85, 17.40), (1.72, 17.60)])[::-s], d, d + 0.15)
        nastro(SC, curvo(spec(s, [(1.74, 18.52), (1.64, 18.66), (1.66, 18.95), (1.80, 19.02)]), 3), [0.10, 0.10, 0.09, 0.09, 0.09, 0.09, 0.09, 0.08, 0.08, 0.07], d, d + 0.15)
        disc(OM, s * 1.745, 18.86, 0.11, d, d + 0.15, 10)
        chiocciola(SC, s * 1.745, 18.86, 0.155, d, d + 0.20, -s, 1.5, 0.27)
        nastro(SC, spec(s, [(1.60, 19.05), (1.74, 19.12), (1.88, 19.02)]), [0.05, 0.16, 0.05], d, d + 0.17)
        prima = volto(c, d + 0.07, math.radians(30 * s))
        posa(SC, T, 0.0, 19.12, 0.0, 0.98)
        kit.frame[:] = prima
        box(CH, c - 0.13, c + 0.13, 19.98, 20.52, d - 0.05, d + 0.11)
        for q in (-0.08, 0.0, 0.08):
            box(SC, c + q - 0.026, c + q + 0.026, 20.02, 20.50, d + 0.05, d + 0.145)
    pl = [(-1.87, d), (-1.87, d + 0.15), (-1.56, d + 0.15), (-1.56, d + 0.05), (1.56, d + 0.05), (1.56, d + 0.15), (1.87, d + 0.15), (1.87, d)]
    corsa(CH, pl, [(0.0, 20.49), (0.02, 20.51), (0.04, 20.57), (0.04, 20.71), (0.13, 20.73), (0.15, 20.78), (0.21, 20.81), (0.21, 20.88), (0.25, 20.92), (0.27, 21.00), (0.27, 21.04), (0.0, 21.05)], -0.15)
    dentini(CH, -1.55, 1.55, 20.60, 20.70, d + 0.07, d + 0.18, 0.215)
    for s in LAT:
        dentini(CH, *tra(s, 1.57, 1.88), 20.60, 20.70, d + 0.17, d + 0.28, 0.18)
        # falda del timpano spezzato
        a, b = (1.86, 21.03), (0.70, 21.70)
        falda(CH, s, a, b, [(0.0, 0.07), (0.03, 0.09), (0.05, 0.17), (0.14, 0.18), (0.16, 0.23), (0.20, 0.24), (0.24, 0.31), (0.27, 0.32)], d, -0.27)
        for k in range(5):
            t = (k + 0.6) / 5
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 0.20
            box(CH, s * x - 0.045, s * x + 0.045, z - 0.045, z + 0.045, d, d + 0.16)
        p = [(1.55, 21.0), (0.62, 21.0), (0.62, 21.52)]
        prisma(FH, spec(s, p), d - 0.05, d + 0.05)
        # colonnina ionica dell'edicola
        x = s * 0.46
        box(CH, x - 0.15, x + 0.15, 21.03, 21.12, d, d + 0.27)
        kit.wedge(SC, x - 0.115, x + 0.115, [(d - 0.05, 21.11), (d + 0.22, 21.11), (d + 0.22, 21.80), (d - 0.05, 21.80)])
        box(SC, x - 0.14, x + 0.14, 21.76, 21.80, d, d + 0.25)
        for q in LAT:
            ricciolo(SC, x + q * 0.115, 21.865, 0.065, d, d + 0.25, q, 0.02)
        box(SC, x - 0.12, x + 0.12, 21.84, 21.93, d, d + 0.24)
        box(SC, x - 0.17, x + 0.17, 21.92, 21.965, d, d + 0.28)
        lontana(CH, spec(s, [(1.92, 21.04), (0.62, 21.78), (0.62, 21.45), (1.40, 21.04)])[::s], d, d + 0.24)
    # nicchia coi raggi, Bambino, cornice e lunetta a grata
    box(OM, -0.34, 0.34, 21.03, 21.96, d - 0.05, d + 0.02)
    for k in range(13):
        t = math.radians(-20 + 220 * k / 12)
        a = min(0.34 / max(0.01, abs(math.cos(t))), 0.52)
        nastro(SC, [(0.10 * math.cos(t), 21.46 + 0.10 * math.sin(t)), (a * math.cos(t), 21.46 + a * math.sin(t))], [0.03, 0.055], d, d + 0.06)
    posa(SC, bambino(), 0.0, 21.05, d + 0.17, 0.90)
    anello(SC, ell(0.0, 21.84, 0.085, 0.085, 12), ell(0.0, 21.84, 0.125, 0.125, 12), [(0, d + 0.1), (0, d + 0.15), (1, d + 0.15), (1, d + 0.1)])
    corsa(CH, [(-0.62, d), (-0.62, d + 0.27), (0.62, d + 0.27), (0.62, d)], [(0.0, 21.95), (0.02, 21.97), (0.03, 22.02), (0.08, 22.06), (0.09, 22.11), (0.14, 22.14), (0.16, 22.18), (0.17, 22.21), (0.0, 22.22)], -0.3)
    li = [(-0.60 * math.cos(math.pi * k / 12), 22.20 + 0.42 * math.sin(math.pi * k / 12)) for k in range(13)]
    sagoma(CH, li, [(0.0, 0.16), (0.04, 0.18), (0.05, 0.24), (0.10, 0.26), (0.15, 0.34), (0.18, 0.35)], d, -0.05)
    prisma(BU, li, d - 0.05, d + 0.03)
    for k in range(9):
        x = -0.48 + 0.12 * k
        box(FE, x - 0.008, x + 0.008, 22.21, 22.20 + 0.42 * math.sqrt(max(0.0, 1 - (x / 0.62) ** 2)), d + 0.02, d + 0.10)
    lontana(CH, [(0.78 * math.cos(math.pi * k / 5), 22.20 + 0.60 * math.sin(math.pi * k / 5)) for k in range(6)], d, d + 0.28)


def falda(mat, s, a, b, prof, d, dz):
    """tratto di cornice in salita tagliato a piombo ai due capi: a = (x, z) in basso, b in alto (x > 0), z = cima; prof = [(h, sporgenza)] dal basso;
    dz = quanto sta sotto il primo punto del profilo."""
    n = len(prof)
    v = []
    for x, z in (a, b):
        for h, sp in prof:
            v.append(kit.P(s * x, z + dz + h, d + sp))
        v += [kit.P(s * x, z + dz + prof[-1][0], d - 0.1), kit.P(s * x, z + dz, d - 0.1)]
    m = n + 2
    kit.add(mat, v, [[j, m + j, m + (j + 1) % m, (j + 1) % m] for j in range(m)] + [list(range(m)), list(range(m, 2 * m))[::-1]])


def volute(s):
    """raccordo laterale: ala concava bordata da una fascia, ricciolo in basso, gancio col ricciolo in alto e l'erma col cesto."""
    d = -0.125
    bordo = curvo([(10.62, 15.52), (10.10, 15.60), (9.44, 15.92), (8.79, 16.43), (8.21, 17.04), (7.80, 17.73), (7.64, 18.45), (7.70, 19.02)], 3)
    p = [(7.4, CZ - 0.1), (10.92, CZ - 0.1), (10.92, 15.05), (10.86, 15.45)] + bordo + [(7.62, 19.3), (7.4, 19.3)]
    solido(FH, spec(s, p)[::s], [], -1.25, d - 0.04)
    nastro(CH, spec(s, bordo[2:]), 0.23, -0.9, d + 0.04)
    nastro(CH, spec(s, [(x - 0.045, z - 0.055) for x, z in bordo[2:]]), 0.10, d, d + 0.10)
    nastro(CH, spec(s, [(x + 0.055, z + 0.065) for x, z in bordo[2:]]), 0.05, d, d + 0.075)
    nastro(SP, spec(s, [(x + 0.072, z + 0.095) for x, z in bordo[:-4]]), 0.05, -1.29, d + 0.02)
    # ricciolo basso: la fascia del bordo passa sotto e si arrotola
    disc(CH, s * 10.48, 16.03, 0.50, -1.12, d + 0.02, 20)
    arco(SP, s * 10.48, 16.03, 0.515, 0.515, 0.03, -1.11, d + 0.01, 20, 2 * math.pi)
    disc(OM, s * 10.48, 16.03, 0.45, d, d + 0.028, 18)
    giro = [(10.48 + r * math.cos(t), 16.03 + r * math.sin(t)) for r, t in ((0.455 - 0.335 * k / 26, -math.pi / 2 + 4.1 * math.pi * k / 26) for k in range(27))]
    nastro(CH, spec(s, [(10.10, 15.565)] + giro), [0.17] + [0.17 - 0.115 * k / 26 for k in range(27)], d, d + 0.12)
    ball(CH, s * 10.48, 16.03, d + 0.04, 0.085, seg=8)
    # gancio in alto: la fascia sale, gira in fuori sotto il ricciolo e ricade con un taglio netto
    fuori = curvo([(7.62, 20.32), (8.00, 20.34), (8.27, 20.12), (8.40, 19.78), (8.43, 19.40)], 3) + [(8.41, 18.90)]
    dentro = [(8.10, 18.94)] + curvo([(8.08, 19.14), (7.98, 19.26), (7.86, 19.20), (7.80, 19.02)], 3) + [(7.60, 19.0)]
    solido(CH, spec(s, fuori + dentro)[::-s], [], d - 0.62, d + 0.02)
    linea = [(7.70, 19.0)] + curvo([(7.74, 19.20), (7.86, 19.37), (8.04, 19.42), (8.20, 19.34), (8.26, 19.16)], 3) + [(8.26, 18.91)]
    nastro(CH, spec(s, [(x - 0.045 * (i < 9) + 0.05 * (i > 9), z) for i, (x, z) in enumerate(linea)]), 0.10, d, d + 0.11)
    disc(OM, s * 7.90, 19.74, 0.27, d, d + 0.032, 14)
    chiocciola(CH, s * 7.90, 19.74, 0.345, d, d + 0.13, s, 1.7, 0.25)
    ball(CH, s * 7.90, 19.74, d + 0.05, 0.07, seg=7)
    nastro(CH, spec(s, fuori[3:]), 0.05, d - 0.60, d + 0.07)
    # foglie sopra il gancio, dado e testa di tre quarti verso fuori
    S = foglia_acanto()
    for x, t, k in ((7.70, 0.15, 0.34), (7.90, 0.0, 0.40), (8.11, -0.45, 0.40), (8.30, -0.95, 0.34), (8.41, -1.35, 0.26)):
        posa(SC, S, s * x, 20.66 - 0.62 * max(0.0, x - 7.85) - 0.25 * max(0.0, x - 8.2), d + 0.02, k, 1, kz=k * 0.95, giro=math.pi + s * t)
    prima = volto(s * 7.86, d + 0.10, math.radians(60 * s))
    posa(SC, testa_cesto(), 0.0, 20.48, 0.0, 0.98)
    kit.frame[:] = prima
    box(FH, *tra(s, 7.55, XM), 20.2, AH, -1.3, WH)
    box(FH, *tra(s, 7.75, 8.12), 20.2, 21.95, -0.92, d - 0.12)


def scolpita(nome):
    return scultura._SCULTURE[nome]


def triglifo(c, z0, z1, d, w=0.555):
    box(CH, c - w / 2, c + w / 2, z0, z1, d - 0.05, d + 0.035)
    for k in range(5):
        x = c - w / 2 + w * (k + 0.5) / 5
        box(SC, x - w * 0.062, x + w * 0.062, z0 + 0.02, z1 - 0.04, d, d + 0.075)
    box(SC, c - w / 2 - 0.02, c + w / 2 + 0.02, z0 - 0.045, z0, d - 0.05, d + 0.085)
    scultura.punte(SC, c - w / 2, c + w / 2, z0 - 0.09, d + 0.02, 5, w / 5.6, 0.05)
    box(SC, c - w / 2, c + w / 2, z1 - 0.04, z1, d - 0.05, d + 0.08)


def trabeazione_alta():
    corsa(CH, GIRO_A, [(0.0, FA - 0.02), (0.02, FA), (0.02, 22.97), (0.045, 22.98), (0.045, 23.08), (0.07, 23.10), (0.09, 23.14), (0.09, 23.17), (0.0, 23.18)], -0.5)
    corsa(CH, GIRO_A, [(0.0, 23.16), (0.0, FZ + 0.05)], -0.5)
    for k in range(13):
        triglifo(-7.32 + 1.22 * k, 23.24, FZ, 0.0)
    for k in range(12):
        metopa(k, -7.32 + 1.22 * (k + 0.5), 23.545)
    for s in LAT:
        with faccia(*(((XM, WH), (XM, -1.30)) if s > 0 else ((-XM, -1.30), (-XM, WH)))) as w:
            triglifo(0.0, 23.24, FZ, 0.0, 0.62)
            dentini(CH, -w, w, 23.95, 24.05, 0.03, 0.14, 0.215)
    corsa(CH, GIRO_A, [(0.0, FZ), (0.02, FZ + 0.02), (0.05, 23.92), (0.05, 24.03), (0.15, 24.035), (0.17, 24.06), (0.22, 24.075), (0.26, 24.10), (0.46, 24.105), (0.48, 24.10), (0.48, 24.29), (0.51, 24.295), (0.52, 24.33), (0.545, 24.34),
                       (0.565, 24.40), (0.61, 24.47), (0.67, 24.52), (0.70, 24.535), (0.71, 24.57)], -0.5)
    corsa(SP, GIRO_A, [(0.705, 24.555), (0.73, 24.56), (0.73, TZ + 0.01), (0.66, TZ + 0.02)], -1.0)
    box(OM, -7.64, 7.64, 23.925, 24.03, 0.0, 0.054)
    dentini(CH, -7.6, 7.6, 23.93, 24.03, 0.03, 0.14, 0.215)
    merletto(-8.06, 8.06, 24.10, 24.29, 0.48, 100)
    for s in LAT:
        with faccia(*(((XM + 0.48, WH + 0.48), (XM + 0.48, -1.30)) if s > 0 else ((-XM - 0.48, -1.30), (-XM - 0.48, WH + 0.48)))) as w:
            merletto(-w, w, 24.10, 24.29, 0.0, max(4, round(2 * w / 0.192)))
    testine([(-8.25 + 1.8333 * k, 24.415, 0.575, 0.0) for k in range(10)], 0.98)


def merletto(x0, x1, z0, z1, d, n, pt=None):
    """fascia traforata: archetti intrecciati su fondo scuro e una fila di gocce; pt(x, z) la porta su una cornice inclinata."""
    pt = pt or (lambda x, z: (x, z))
    h, p = z1 - z0, (x1 - x0) / n
    f = [pt(x0, z0 + 0.22 * h), pt(x1, z0 + 0.22 * h), pt(x1, z1 - 0.10 * h), pt(x0, z1 - 0.10 * h)]
    prisma(LK, f, d - 0.03, d + 0.006)
    for k in range(n):
        c = x0 + (k + 0.5) * p
        for a, b in ((-1, 1), (1, -1)):
            nastro(SC, [pt(c + a * p * 0.52, z0 + 0.26 * h), pt(c, z0 + 0.60 * h), pt(c + b * p * 0.52, z1 - 0.12 * h)], [0.030, 0.022, 0.030], d, d + 0.028)
        q = [pt(c - p * 0.42, z0 + 0.24 * h), pt(c + p * 0.42, z0 + 0.24 * h), pt(c, z0 - 0.10 * h)]
        g = ((q[0][0] + q[1][0] + q[2][0]) / 3, (q[0][1] + q[1][1] + q[2][1]) / 3)
        v = [kit.P(*u, d) for u in q] + [kit.P(*g, d + 0.04)]
        kit.add(SC, v, [[0, 2, 3], [2, 1, 3], [1, 0, 3]])


def testine(dove, k):
    T = cherubino() and leggera("lge_cherubino", 520)
    for x, z, d, g in dove:
        posa(SC, T, x, z, d, k, 1, giro=g, inc=0.50)


def metopa(k, c, z):
    """i dodici simboli della Passione, a figure semplici in rilievo."""
    d0, d1 = -0.02, 0.055
    N = lambda pts, w, e=d1: nastro(SC, [(c + x, z + y) for x, y in pts], w, d0, e)
    D = lambda x, y, r, e=d1, n=10: disc(SC, c + x, z + y, r, d0, e, n)
    if k == 0:                                             # fiaccole
        for x in (-0.14, 0.14):
            N([(x, -0.27), (x, 0.08)], [0.05, 0.08])
            N([(x - 0.06, -0.20), (x + 0.06, -0.20)], 0.03)
            N([(x - 0.07, 0.09), (x + 0.07, 0.09)], 0.06, 0.075)
            for q in (-0.055, 0.0, 0.055):
                N([(x + q, 0.11), (x + q * 1.3, 0.20), (x + q * 0.7, 0.28 - abs(q))], [0.06, 0.05, 0.01], 0.075)
    elif k == 1:                                           # tenaglia, martello, spugna
        N([(-0.25, -0.27), (0.17, 0.10)], 0.045)
        N([(0.02, 0.05), (0.24, 0.27)], 0.17, 0.08)
        for q in (-0.05, 0.03):
            N([(-0.22 + q, 0.27), (-0.22 + q, -0.02)], 0.03)
        N([(-0.27, 0.27), (-0.19, 0.27)], 0.05)
        N(curvo([(0.10, -0.05), (0.26, 0.0), (0.18, -0.14), (0.26, -0.24), (0.14, -0.28)], 3), 0.05)
    elif k == 2:                                           # la mano con la borsa dei denari
        N(curvo([(0.28, 0.18), (0.16, 0.02), (-0.05, -0.02), (-0.22, 0.10)], 3), [0.10, 0.15, 0.20, 0.23, 0.22, 0.20, 0.17, 0.14, 0.12, 0.10], 0.08)
        N([(-0.24, 0.24), (-0.22, 0.05)], [0.07, 0.10], 0.09)
        D(-0.22, -0.16, 0.10, 0.09)
        N([(-0.08, -0.26), (0.18, -0.26)], 0.05)
        arco(SC, c + 0.02, z + 0.24, 0.05, 0.05, 0.02, d0, d1, 8, 2 * math.pi)
    elif k == 3:                                           # il bacio di Giuda
        for s in LAT:
            D(s * 0.155, 0.10, 0.125, 0.08, 12)
            N([(s * 0.05, 0.12), (s * 0.015, 0.05), (s * 0.06, -0.03)], [0.04, 0.05, 0.05], 0.075)
            N(curvo([(s * 0.10, 0.22), (s * 0.24, 0.20), (s * 0.28, 0.02), (s * 0.26, -0.18)], 3), 0.075, 0.09)
            N([(s * 0.13, -0.05), (s * 0.14, -0.24)], [0.13, 0.22], 0.06)
    elif k == 4:                                           # il gallo
        N(curvo([(-0.10, 0.12), (-0.05, -0.02), (0.08, -0.08), (0.18, 0.02)], 3), [0.10, 0.13, 0.17, 0.20, 0.22, 0.22, 0.20, 0.17, 0.14, 0.10], 0.085)
        D(-0.11, 0.18, 0.065, 0.085)
        N([(-0.16, 0.18), (-0.23, 0.16)], [0.05, 0.01])
        for q in range(3):
            D(-0.14 + 0.05 * q, 0.265 - 0.01 * q, 0.028, 0.07, 6)
            N(curvo([(0.16, 0.0), (0.24, 0.10 + 0.05 * q), (0.20 - 0.05 * q, 0.22 + 0.02 * q)], 3), 0.045, 0.06 + 0.008 * q)
        for q in (-0.01, 0.07):
            N([(q, -0.14), (q, -0.25)], 0.028)
        N([(-0.14, -0.27), (0.22, -0.27)], 0.04)
    elif k == 5:                                           # corona di spine sulle canne in croce
        N([(-0.31, 0.29), (0.31, -0.29)], 0.04)
        N([(0.31, 0.29), (-0.31, -0.29)], 0.04)
        arco(SC, c, z - 0.03, 0.165, 0.165, 0.055, d0, 0.085, 16, 2 * math.pi)
        for q in range(8):
            t = 2 * math.pi * q / 8
            N([(0.15 * math.cos(t), -0.03 + 0.15 * math.sin(t)), (0.21 * math.cos(t + 0.3), -0.03 + 0.21 * math.sin(t + 0.3))], [0.03, 0.005], 0.07)
        arco(SC, c, z + 0.25, 0.045, 0.045, 0.02, d0, d1, 8, 2 * math.pi)
    elif k == 6:                                           # la colonna coi flagelli
        N([(-0.18, -0.20), (0.16, 0.22)], 0.11, 0.085)
        N([(-0.26, -0.18), (-0.14, -0.28)], 0.06, 0.085)
        N([(0.10, 0.28), (0.24, 0.17)], 0.06, 0.085)
        for a, b in ((-0.02, 0.0), (0.04, -0.05)):
            N(curvo([(-0.29, 0.24 + a), (-0.18, 0.18 + a), (-0.10, 0.25 + a), (0.0, 0.18 + a)], 3), 0.03)
            N(curvo([(0.10, -0.10 + b), (0.20, -0.02 + b), (0.24, -0.12 + b), (0.16, -0.24 + b)], 3), 0.03)
    elif k == 7:                                           # la tunica senza cuciture
        for q in range(6):
            t = q / 5
            N(curvo([(0.0 + 0.10 * t, 0.24), (-0.06 + 0.16 * t, 0.04), (-0.27 + 0.52 * t, -0.24 + 0.04 * t)], 3), [0.05, 0.055, 0.06, 0.07, 0.08, 0.085, 0.07], 0.06 + 0.02 * (q % 2))
        N([(-0.10, 0.25), (0.14, 0.27)], 0.08, 0.085)
        N([(0.12, 0.25), (0.27, 0.12)], [0.08, 0.06])
    elif k == 8:                                           # la scala, la lancia e la spugna
        for q in (-0.045, 0.045):
            N([(-0.27 + q, -0.19 - q), (0.19 + q, 0.15 - q)], 0.03, 0.08)
        for q in range(7):
            t = (q + 0.5) / 7
            x, y = -0.27 + 0.46 * t, -0.19 + 0.34 * t
            N([(x - 0.045, y + 0.045), (x + 0.045, y - 0.045)], 0.022, 0.075)
        N([(-0.22, 0.26), (0.26, -0.29)], 0.028)
        for x, y in ((-0.08, 0.24), (0.0, 0.20), (0.08, 0.25), (0.03, 0.27)):
            arco(SC, c + x, z + y, 0.04, 0.04, 0.018, d0, 0.065, 7, 2 * math.pi)
    elif k == 9:                                           # il velo della Veronica
        prisma(SC, [(c - 0.24, z + 0.26), (c - 0.30, z - 0.16), (c - 0.14, z - 0.27), (c + 0.14, z - 0.27), (c + 0.30, z - 0.16), (c + 0.24, z + 0.26)], d0, 0.03)
        N([(-0.25, 0.25), (0.25, 0.25)], 0.06)
        posa(SC, leggera("lge_viso", 320), c, z - 0.02, -0.01, 1.45)
    elif k == 10:                                          # la croce e la frusta
        N([(-0.24, -0.27), (0.14, 0.23)], 0.075, 0.08)
        N([(-0.14, 0.18), (0.20, -0.06)], 0.07, 0.085)
        N([(0.0, 0.28), (0.26, -0.24)], 0.05, 0.07)
        N(curvo([(-0.20, 0.10), (-0.10, 0.24), (0.04, 0.12), (0.18, 0.28), (0.26, 0.12)], 3), 0.03)
    else:                                                  # martello, tenaglia e chiodi
        N([(-0.24, 0.24), (0.24, -0.06)], 0.05)
        N([(-0.28, 0.12), (-0.16, 0.29)], 0.09, 0.08)
        N([(0.22, 0.27), (0.02, 0.02)], 0.035, 0.07)
        N([(0.08, 0.27), (0.20, 0.08)], 0.035, 0.07)
        for q in range(6):
            t = math.pi * q / 6
            N([(-0.02 - 0.15 * math.cos(t), -0.14 - 0.14 * math.sin(t)), (-0.02 + 0.15 * math.cos(t), -0.14 + 0.14 * math.sin(t))], [0.045, 0.045], 0.055 + 0.004 * q)


def timpano():
    """spioventi spezzati, sella curva col pellicano, obelischi a palla."""
    q0, q1 = (7.55, 24.95), (3.34, 27.42)
    k = (q1[1] - q0[1]) / (q0[0] - q1[0])
    prof = [(0.0, 0.02), (0.05, 0.04), (0.05, 0.05), (0.17, 0.05), (0.18, 0.15), (0.22, 0.18), (0.25, 0.28), (0.27, 0.46), (0.27, 0.48), (0.49, 0.48), (0.50, 0.51), (0.53, 0.52), (0.54, 0.55), (0.62, 0.58), (0.72, 0.64), (0.78, 0.69), (0.80, 0.71)]
    for s in LAT:
        falda(CH, s, q0, q1, prof, 0.0, -0.86)
        falda(SP, s, (q0[0] + 0.01, q0[1] + 0.02), (q1[0] - 0.01, q1[1] + 0.02), [(0.0, 0.70), (0.02, 0.73), (0.07, 0.73)], 0.0, -0.07)
        su = lambda x, h: q0[1] + (q0[0] - abs(x)) * k - 0.86 + h
        prisma(OM, [(s * x, su(x, h)) for x, h in ((7.0, 0.055), (3.36, 0.055), (3.36, 0.165), (7.0, 0.165))], -0.02, 0.054)
        for i in range(17):                                # dentelli in salita
            x = 6.75 - 3.30 * (i + 0.5) / 17
            v = [kit.P(s * (x + a * 0.055), su(x + a * 0.055, b), e) for e in (0.0, 0.14) for a, b in ((-1, 0.055), (1, 0.055), (1, 0.165), (-1, 0.165))]
            kit.add(CH, v, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        x0, x1 = (3.36, 7.35) if s > 0 else (-7.35, -3.36)
        merletto(x0, x1, 0.27, 0.49, 0.48, 21, lambda x, z: (x, su(x, z)))
        testine([(s * x, su(x, 0.66), 0.60, -s * math.atan(k)) for x in (6.35, 4.98, 3.66)], 0.92)
        # muro del timpano
        solido(FH, spec(s, [(7.3, 24.4), (3.36, 24.4), (3.36, 26.55), (7.3, 24.62)])[::-s], [], -0.75, -0.03)
        # obelisco dietro lo spiovente
        x = s * 7.0
        v = []
        for z, r in ((24.5, 0.29), (27.62, 0.075)):
            v += [kit.P(x + a * r, z, -0.42 + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        kit.add(FH, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]])
        ball(SP, x, 27.78, -0.42, 0.175, seg=12)
        box(SP, x - 0.09, x + 0.09, 27.59, 27.64, -0.51, -0.33)
    mezzo = curvo([(3.38, 25.95), (3.24, 25.78), (2.90, 25.70), (2.45, 25.69), (2.02, 25.86), (1.52, 26.22), (1.12, 26.60), (0.82, 26.88)], 3)
    solido(FH, [(-3.38, 24.4), (3.38, 24.4)] + mezzo + [(-x, z) for x, z in mezzo[::-1]], [], -0.85, -0.12)
    for s in LAT:
        sagoma(SP, spec(s, mezzo)[::-s], [(-0.02, 0.02), (0.045, 0.02)], -0.12, -0.75)
    box(FH, -0.78, 0.78, 26.70, 27.12, -0.80, -0.04)
    box(FH, 0.12, 0.72, 26.40, 26.98, -0.3, -0.05)
    pellicano_ali()


def pellicano_ali():
    x0, z, d = 0.12, 27.12, -0.36
    posa(LK, pellicano(), x0, z, d, 1.0)
    posa(SC, becchi(), x0, z, d, 1.0)
    o = lambda a, b, c: (x0 + a, z + b, d + c)
    penne(SC, o(0.0, 0.90, 0.0), (0.42, 0.62, 0.34), 7, 6, -0.55, 1.15, alto=0.030)
    penne(SC, o(0.075, 1.50, 0.05), (0.285, 0.52, 0.245), 7, 5, -0.80, 1.0, alto=0.026, inc=0.18)
    penne(SC, o(-0.08, 2.07, 0.17), (0.215, 0.20, 0.20), 3, 6, 0.15, 1.35, alto=0.016)
    penne(SC, o(0.11, 1.86, 0.075), (0.195, 0.24, 0.185), 3, 5, -0.7, 0.9, alto=0.020)
    penne(SC, o(0.0, 0.54, 0.33), (0.215, 0.36, 0.215), 5, 4, -0.35, 1.0, alto=0.022)
    for k in range(5):                                     # penne della coda che pende davanti al dado
        nastro(SC, [(x0 + 0.055 * (k - 2), z + 0.42), (x0 + 0.075 * (k - 2), z), (x0 + 0.095 * (k - 2), z - 0.26 + 0.02 * abs(k - 2))], [0.060, 0.085, 0.075], d + 0.30, d + 0.545 - 0.025 * abs(k - 2))
    for s in LAT:
        q = lambda a, b: (x0 + s * a, z + b)
        penne(SC, o(s * 0.68, 0.48, 0.10), (0.305, 0.415, 0.255), 6, 5, -1.0, 1.15, alto=0.022, inc=s * 0.45)
        penne(SC, o(s * 0.49, 0.88, 0.235), (0.14, 0.24, 0.135), 4, 4, -1.0, 0.9, alto=0.016, inc=-s * 0.5)
        for k in range(3):                                 # code dei piccoli
            nastro(SC, [q(0.72 + 0.07 * k, 0.32), q(0.80 + 0.07 * k, -0.02), q(0.86 + 0.075 * k, -0.36 + 0.06 * k)], [0.075, 0.090, 0.060], d + 0.02, d + 0.24 - 0.03 * k)
        for k in range(8):                                 # remiganti
            t = k / 7
            a, b = (1.13 - 0.62 * t, 1.42 - 0.10 * t), (1.315 - 0.58 * t, 0.20 + 0.22 * t)
            m = ((a[0] + b[0]) / 2 + 0.045 * (1 - t), (a[1] + b[1]) / 2)
            e = d - 0.10 + 0.012 * k
            nastro(SC, [q(*a), q(*m), q(a[0] * 0.08 + b[0] * 0.92, a[1] * 0.08 + b[1] * 0.92), q(*b)], [0.115, 0.125, 0.115, 0.050], e - 0.08, e + 0.028 * (k % 2))
        for r in range(5):                                 # copritrici a scaglie
            for k in range(4):
                a, b = 0.50 + 0.155 * k + 0.078 * (r % 2) + 0.014 * r, 1.98 - 0.165 * r - 0.045 * abs(k - 1.4)
                nastro(SC, [q(a, b), q(a + 0.010, b - 0.11), q(a + 0.026, b - 0.20), q(a + 0.032, b - 0.235)], [0.13, 0.155, 0.10, 0.03], d - 0.12, d + 0.095 - 0.022 * r + 0.012 * (k % 2))
        osso = curvo([(0.33, 1.10), (0.40, 1.52), (0.48, 1.88), (0.68, 2.09), (0.88, 2.00), (1.04, 1.70), (1.14, 1.30)], 3)
        nastro(SC, [q(*p) for p in osso], [0.13] * len(osso), d - 0.14, d + 0.135)
        for i in range(2, len(osso) - 1, 2):               # penne corte sul bordo
            (xa, za), (xb, zb), (cx, cz) = osso[i - 1], osso[i + 1], osso[i]
            g = math.hypot(xb - xa, zb - za)
            tx, tz = (xb - xa) / g, (zb - za) / g
            nastro(SC, [q(cx + 0.070 * tz - 0.05 * tx, cz - 0.070 * tx - 0.05 * tz), q(cx - 0.075 * tz + 0.05 * tx, cz + 0.075 * tx + 0.05 * tz)], [0.075, 0.095], d + 0.10, d + 0.165)
        lontana(SC, [q(*p) for p in ((0.28, 1.0), (0.42, 1.75), (0.68, 2.14), (0.95, 1.98), (1.17, 1.30), (1.35, 0.22), (0.72, 0.45))][::s], d - 0.12, d + 0.10)


# ---- dietro -----------------------------------------------------------------------------------------------------------------------------------------------
D0, DN, DT, DW = -1.25, -23.2, -36.3, -48.1                # dietro la facciata, fine della navata, fine del transetto, fondo
XN, ZN, ZC_, ZT, ZW = 7.70, 22.20, 14.0, 17.6, 11.6        # mezza navata; cime: navata, cappelle, transetto, corpo in fondo
CC = -29.75                                                # asse del tiburio


def tetto(x0, x1, d0, d1, z, bordo=0.35, mat=TE):
    """terrazza di chianche col muretto basso."""
    box(mat, x0 + 0.05, x1 - 0.05, z - 0.3, z, d0 + 0.05, d1 - 0.05)


def merlo(pl, z0, z1, sp=0.30):
    """muretto d'orlo lungo una linea."""
    corsa(LA, pl, [(0.0, z0), (0.0, z1 - 0.12)], -sp)
    corsa(SP, pl, [(0.03, z1 - 0.13), (0.05, z1 - 0.10), (0.03, z1)], -sp - 0.04)


def finestra_muro(c, w, z0, z1):
    box(VT, c - w, c + w, z0, z1, -0.30, -0.26)
    for k in (-0.34, 0.34):
        box(FE, c + k * w - 0.015, c + k * w + 0.015, z0, z1, -0.28, -0.23)
    for k in range(1, 4):
        z = z0 + (z1 - z0) * k / 4
        box(FE, c - w, c + w, z - 0.015, z + 0.015, -0.28, -0.235)
    anello(CH, rett(c - w, c + w, z0, z1), rett(c - w - 0.13, c + w + 0.13, z0 - 0.13, z1 + 0.13), [(0, -0.05), (0, 0.035), (1, 0.035), (1, -0.05)])


BAIE = (-4.2, -9.6, -15.0, -20.4)                          # mezzeria delle campate


def dietro():
    # schiena della facciata, lasciata grezza
    box(LK, -XM + 0.02, XM - 0.02, CZ - 0.3, TZ - 0.05, -1.29, -0.62)
    box(LA, -O1 + 0.02, O1 - 0.02, -0.4, CZ - 0.05, -1.29, -0.55)
    # cappelle: muro nord su Via Oronzo Tiso, muro sud (attaccato al palazzo da 4,4 m in poi)
    for s, fine in ((1, DW), (-1, -19.7)):
        x = 11.05
        p, q = ((x, D0), (x, fine)) if s > 0 else ((-x, fine), (-x, D0))
        with faccia(p, q) as w:
            u = lambda d: s * ((D0 + fine) / 2 - d)
            vani = [rett(u(d) - 0.62, u(d) + 0.62, 9.3, 11.3) for d in BAIE] if s > 0 else []
            solido(LA, rett(-w, w, -0.4, ZC_), [(v, -0.32) for v in vani], -0.55, 0.0)
            for v in vani:
                finestra_muro((v[0][0] + v[1][0]) / 2, 0.62, 9.3, 11.3)
            corsa(ZO, [(-w, 0.0), (w, 0.0)], [(0.07, -0.4), (0.07, 1.05), (0.0, 1.12)], -0.1)
            corsa(CB, [(-w, 0.0), (w, 0.0)], [(0.0, 13.45), (0.05, 13.50), (0.05, 13.58), (0.14, 13.66), (0.16, 13.74), (0.0, 13.78)], -0.1)
            rnd = random.Random(11 + s)                    # conci rifatti e consumati
            for _ in range(round(2 * w * 1.6)):
                c, k = rnd.uniform(-w + 0.5, w - 0.5), rnd.randrange(1, 9) if rnd.random() < 0.6 else rnd.randrange(9, 48)
                a = rnd.uniform(0.25, 0.60)
                if not any(v[0][0] - 0.2 < c + a and c - a < v[1][0] + 0.2 and 8.9 < k * 0.28 < 11.7 for v in vani):
                    box(LK if rnd.random() < 0.5 else ZO, c - a, c + a, k * 0.28 + 0.01, k * 0.28 + 0.27, -0.02, 0.012)
    for s in LAT:
        tetto(*tra(s, XN - 0.2, 10.9), DN, D0, ZC_ - 0.05)
    merlo([(11.05, D0), (11.05, DT)], ZC_ - 0.05, ZC_ + 0.40)
    merlo([(-11.05, -19.7), (-11.05, D0)], ZC_ - 0.05, ZC_ + 0.40)
    # navata: fianchi scuriti dalla pioggia, una finestra per campata (stimate), tetto a quattro campate
    for s in LAT:
        p, q = ((XN, D0), (XN, DN)) if s > 0 else ((-XN, DN), (-XN, D0))
        with faccia(p, q) as w:
            u = lambda d: s * ((D0 + DN) / 2 - d)
            vani = [rett(u(d) - 0.85, u(d) + 0.85, 17.0, 19.6) for d in BAIE]
            solido(LK, rett(-w, w, ZC_ - 0.4, ZN + 0.02), [(v, -0.32) for v in vani], -0.6, 0.0)
            for v in vani:
                finestra_muro((v[0][0] + v[1][0]) / 2, 0.85, 17.0, 19.6)
            for d in (-6.9, -12.3, -17.7):                 # contrafforti piatti fra le campate
                box(LK, u(d) - 0.45, u(d) + 0.45, ZC_ - 0.3, ZN - 0.4, -0.1, 0.30)
        merlo([p, q], ZN - 0.05, ZN + 0.42)
    tetto(-XN, XN, DN, D0, ZN)
    for d in (-4.7, -9.7, -15.5):
        box(CU, -XN + 0.3, XN - 0.3, ZN - 0.02, ZN + 0.12, d - 0.38, d + 0.38)
    box(LK, -XN, XN, ZC_, ZN + 0.42, DN - 0.4, DN)
    tiburio()
    # transetto, sagrestie e corpi dietro
    blocco(LA, -11.05, 11.05, DT, DN + 0.1, ZT)
    blocco(LA, -16.25, -10.9, -38.25, -19.7, 9.9)
    blocco(LA, -14.25, 2.8, DW, DT + 0.1, ZW)
    blocco(LK, 2.6, 11.0, DW, DT + 0.1, 8.6, muri="nfd")


def blocco(mat, x0, x1, d0, d1, z, muri="nsfd"):
    """corpo di fabbrica con la terrazza: d0 = dietro."""
    box(mat, x0, x1, -0.4, z - 0.02, d0, d1)
    tetto(x0, x1, d0, d1, z)
    merlo([(x1, d1), (x1, d0), (x0, d0), (x0, d1), (x1, d1)][::1], z - 0.05, z + 0.45)


def tiburio():
    """ottagono con l'orlo praticabile e la volta bassa a spicchi, bucata da file di piccoli rombi."""
    ot = lambda a, k=0.5: [(a / math.cos(math.pi / 8) * math.cos(math.pi * (i + k) / 4), CC + a / math.cos(math.pi / 8) * math.sin(math.pi * (i + k) / 4)) for i in range(8)]
    lastra(LK, ot(6.55), ZT - 1.0, 22.75)
    P8 = ot(6.55)[::-1]
    for (xa, da), (xb, db) in zip(P8, P8[1:] + P8[:1]):
        with faccia((xa, da), (xb, db)) if ((db - da) * -(xa + xb) / 2 + (xb - xa) * ((da + db) / 2 - CC)) > 0 else faccia((xb, db), (xa, da)) as w:
            box(SP, -w - 0.05, w + 0.05, 22.70, 22.86, -0.40, 0.05)
            for x in (-w * 0.42, w * 0.42):                # pilastrini dell'orlo
                box(LA, x - 0.24, x + 0.24, 21.6, 23.05, -0.35, 0.30)
    # volta: spicchi piani dal bordo al colmo
    giri = [(5.75, 22.70), (5.75, 23.0), (4.3, 23.75), (2.4, 24.30), (0.8, 24.48)]
    v = [kit.P(x, z, d) for a, z in giri for x, d in ot(a)] + [kit.P(0.0, 24.50, CC)]
    f = [[j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i] for j in range(len(giri) - 1) for i in range(8)]
    m = (len(giri) - 1) * 8
    f += [[m + i, m + (i + 1) % 8, len(v) - 1] for i in range(8)] + [list(range(8))[::-1]]
    kit.add(CU, v, f)
    alt = lambda r: 23.0 + (24.50 - 23.0) * math.sqrt(max(0.0, 1 - (r / 6.3) ** 2)) * 1.02
    for j, r in enumerate((0.9, 1.6, 2.3, 3.0, 3.6, 4.1)):
        n = (8, 12, 18, 24, 28, 32)[j]
        for k in range(n):
            t = 2 * math.pi * (k + 0.5 * (j % 2)) / n
            e = 0.13 if j < 4 else 0.10
            q = lambda a, b: (lambda x, d: kit.P(x, volta(giri, x, d - CC) + 0.012, d))((r + a) * math.cos(t) - b * math.sin(t), CC + (r + a) * math.sin(t) + b * math.cos(t))
            kit.add(BU, [q(-e, 0), q(0, e * 0.8), q(e, 0), q(0, -e * 0.8)], [[0, 1, 2, 3]])


def volta(giri, x, y):
    """quota della volta a spicchi nel punto (x, y) dal centro."""
    a = max(x * math.cos(math.pi * k / 4) + y * math.sin(math.pi * k / 4) for k in range(8))
    for (a0, z0), (a1, z1) in zip(giri[1:], giri[2:] + [(0.0, 24.50)]):
        if a1 <= a <= a0:
            return z1 + (z0 - z1) * (a - a1) / (a0 - a1)
    return giri[1][1]


# ---- collisioni -------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in LAT:
            box(FB, *tra(s, 1.5, O1 + 0.05), -0.4, CZ, -1.4, 0.0)
            box(ZO, *tra(s, 2.3, O1 + 0.12), -0.4, ZZ, -0.5, 0.12)
        box(FB, -1.6, 1.6, 6.38, CZ, -1.4, 0.0)
        box(PO, -1.6, 1.6, 0.0, 6.5, -1.0, -0.47)
        box(CB, -3.0, 3.0, 7.5, 8.05, -0.1, 0.70)
        box(CB, -O1 - 0.6, O1 + 0.6, 14.07, CZ, -1.0, 0.62)
        box(FH, -XM, XM, CZ - 0.1, TZ, -1.3, 0.0)
        box(LK, -XN, XN, ZC_ - 0.2, ZN + 0.4, DN, D0)
        box(LA, -11.05, 11.05, -0.4, ZC_, DN, D0)
        box(LA, -11.05, 11.05, -0.4, ZT, DT, DN)
        box(LA, -16.25, -11.0, -0.4, 9.9, -38.25, -19.7)
        box(LA, -14.25, 11.0, -0.4, 8.6, DW, DT)
        box(LA, -14.25, 2.8, 8.6, ZW, DW, DT)
        lathe(LK, 0.0, CC, 0.0, [(ZT, 6.9), (22.8, 6.9), (24.4, 1.5)], seg=8)
        for k, (x, d) in enumerate(((2.58, 1.45), (3.15, 1.95), (3.72, 2.45), (4.30, 2.95), (5.45, 3.70))):
            box(GR, -x, x, -0.4, SO - 0.134 * k, -0.6, d)
    solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    S = foglia_acanto()
    scultura.santi()
    testa_cesto()
    scolpisci("lge_viso", viso(0, 0.02, 0.02, 0.115, 0.08), 0.010, 300, 1)
    muro_basso()
    ordine_basso(S)
    trabeazione_bassa()
    portale()
    gradinata()
    ordine_alto(S)
    dietro()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.5
    ob["lod1_fermi"] = ",".join((FB, LE, FH, FR, ZO, LA, LK, TE, GR, VT, CU))
    ob["lod1_via"] = ",".join((PO, BU, OM))                # i fondi scuri senza i loro intagli davanti sarebbero buchi
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1575, {
        SC: rumore(0.07, 0.003), SB: rumore(0.09, 0.004), CB: rumore(0.10, 0.004), CH: rumore(0.08, 0.004), OM: rumore(0.05, 0.0), SP: rumore(0.22, 0.05), TE: ("conci", 128, 6, 6, 0.06, 0.88, 0.08), GR: ("conci", 128, 3, 2, 0.03, 0.86, 0.05),
        PO: rumore(0.10, 0.01), VT: rumore(0.12, 0.0), FE: rumore(0.05, 0.0), BU: rumore(0.02, 0.0), CU: rumore(0.05, 0.004), FR: ("colature", 256, 0.34, (0.53, 0.45, 0.33))})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, lungo, var, macchie, buchi, giunto, seme in ((FB, 14, 34, 0.034, 0.10, 160, 0.90, 4), (LE, 14, 40, 0.024, 0.085, 120, 0.93, 6), (FH, 14, 34, 0.022, 0.055, 120, 0.94, 5), (ZO, 5, 50, 0.055, 0.14, 1500, 0.86, 7), (LA, 14, 34, 0.035, 0.10, 300, 0.90, 9), (LK, 15, 32, 0.05, 0.17, 420, 0.92, 11)):
        img[nome] = soleto.conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
