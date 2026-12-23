"""
Teatro Comunale di Nardò (progetto dell'ing. Quintino Tarantino, fine Ottocento): piano terra a bugnato coi tre archi e la scalinata, piano nobile
con cinque finestre ad arco e balaustre, due colonne corinzie, cornicione a mensole, fianchi a sette campate, tetto della sala e del palco.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/nardo_teatro.blend --python Modelli/nardo_teatro.py [-- bozza]
    blender -b Modelli/nardo_teatro.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto della facciata risolte insieme (Tools/sorgenti/nardo_teatro/misure.json); pianta e altezza dalla carta tecnica regionale 1:5.000,
tetto dalle ortofoto. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, d sporgenza dal muro degli avancorpi (dietro è negativo). Nella ricetta z = 0 è il marciapiede
all'angolo destro, come nelle foto; il terreno del gioco sta ALZA più in basso (la via scende verso sinistra).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, lato, prisma  # noqa: E402
from kit import ball, box, lathe, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, corsa, lastra, muro_forato, nastro, posa, su_faccia  # noqa: E402

ID = "nardo_teatro"
P_ = "ntc_"
MU, MO, BG, ZO, LI, AR, CO, SC, FI, FL = (P_ + n for n in ("muro", "modanature", "bugnato", "zoccolo", "liscia", "architrave", "cornice", "cornice_scura", "ornati", "fianco"))
VE, OC, FE, GH, BU, LE, GR, TT, CU, BA, SU, C1, C2, LT = (P_ + n for n in ("vetro", "vetro_ocra", "infisso", "ghisa", "buio", "legno", "gradino", "tetto", "cupola", "bacheca", "sughero", "carta_rossa", "carta_blu", "lettere"))
CA, LU, DE, FU, OM, AV = (P_ + n for n in ("carta", "lanterna", "dentelli", "fughe", "sottogronda", "archivolti"))
kit.COLORS.update({
    MU: (0.90, 0.85, 0.76), MO: (0.86, 0.79, 0.67), BG: (0.82, 0.70, 0.51), ZO: (0.70, 0.59, 0.43), LI: (0.84, 0.76, 0.63), AR: (0.88, 0.80, 0.62), CO: (0.74, 0.64, 0.48), SC: (0.44, 0.39, 0.32), FI: (0.70, 0.60, 0.46),
    FL: (0.90, 0.82, 0.69), VE: (0.60, 0.62, 0.62), OC: (0.62, 0.43, 0.13), FE: (0.20, 0.25, 0.26), GH: (0.13, 0.14, 0.14), BU: (0.06, 0.05, 0.05), LE: (0.30, 0.17, 0.10), GR: (0.80, 0.73, 0.62), TT: (0.70, 0.66, 0.58),
    CU: (0.55, 0.55, 0.55), BA: (0.12, 0.17, 0.17), SU: (0.72, 0.55, 0.36), C1: (0.66, 0.16, 0.10), C2: (0.16, 0.30, 0.46), CA: (0.90, 0.88, 0.82), LT: (0.16, 0.13, 0.12), LU: (0.86, 0.82, 0.68), DE: (0.82, 0.73, 0.57), FU: (0.66, 0.57, 0.44), OM: (0.47, 0.39, 0.29), AV: (0.86, 0.79, 0.67)})
kit.TILE.update({MU: 7.0, MO: 3.0, BG: 2.4, ZO: 3.0, LI: 3.0, AR: 3.0, CO: 3.0, SC: 3.0, FI: 1.5, FL: 7.0, VE: 2.0, OC: 0.5, FE: 1.0, GH: 1.0, BU: 1.0, LE: 2.4, GR: 2.4, TT: 5.0, CU: 4.0, BA: 1.0, SU: 1.0, C1: 1.0, C2: 1.0, CA: 1.0,
                 LU: 1.0, DE: 3.0, FU: 4.0, OM: 3.0, AV: 3.0})
A, B = (-7.4, -12.0), (7.4, -12.0)                         # il punto del luogo sta 12 m dietro la facciata
ALZA = 0.13

W, WI = 7.40, 4.14                                         # mezza facciata; dove comincia la parte rientrata
RT, RN = -0.42, -0.70                                      # rientro del centro: bugnato a terra, muro del piano nobile
XF = 7.13                                                  # muro dei fianchi fra i due avancorpi
PA, FINE = 2.55, 27.60                                     # profondità degli avancorpi d'angolo e dell'edificio
CAMPATE = [4.30 + 3.20 * k for k in range(7)]
LESENE_F = [5.90 + 3.20 * k for k in range(6)]
Z0, PASSO, CORSI = 0.87, 0.302, 16                         # zoccolo, altezza dei corsi del bugnato, quanti sono
MARCA, IMPOSTA, ARCHITRAVE, CIMA = 5.70, 9.47, 11.45, 12.80
AP, ZA, ASSI = 0.92, 3.96, (-2.75, 0.0, 2.75)              # portali: mezza luce, imposta, assi
zj = lambda j: Z0 + PASSO * j


# ---- versione da lontano: pezzi semplici al posto di quelli fini ----------------------------------------------------------
def lontana(mat, pts, d0, d1, fianchi=True):
    """sagoma (x, z) con la faccia a d1; fianchi = anche lo spessore fino a d0."""
    n = len(pts)
    v = [kit.P(x, z, d1) for x, z in pts] + ([kit.P(x, z, d0) for x, z in pts] if fianchi else [])
    f = [list(range(n))] + ([[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)] if fianchi else [])
    scultura.lontano(mat, v, f, 1)


def lontano_tornito(mat, x, d, anelli, seg=5):
    """fusto o lanterna a poche facce: anelli = [(z, raggio)]."""
    v = [kit.P(x + r * math.sin(2 * math.pi * (i - 0.5) / seg), z, d + r * math.cos(2 * math.pi * (i - 0.5) / seg)) for z, r in anelli for i in range(seg)]
    f = [[k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i] for k in range(len(anelli) - 1) for i in range(seg)]
    scultura.lontano(mat, v, f, 1)


# ---- bugnato -------------------------------------------------------------------------------------------------------------
def rientra(pts, r):
    """contorno (antiorario) stretto di r verso dentro."""
    out, n = [], len(pts)
    for i in range(n):
        (xa, za), (x, z), (xb, zb) = pts[i - 1], pts[i], pts[(i + 1) % n]
        la, lb = math.hypot(x - xa, z - za) or 1, math.hypot(xb - x, zb - z) or 1
        n1, n2 = (-(z - za) / la, (x - xa) / la), (-(zb - z) / lb, (xb - x) / lb)
        k = max(0.35, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((x + r * (n1[0] + n2[0]) / k, z + r * (n1[1] + n2[1]) / k))
    return out


def bugna(mat, pts, d0, d1, fuga=0.012, smusso=0.030, alto=0.034):
    """concio a cuscino: contorno (x, z), faccia a d1, spigoli smussati, fughe tutto intorno."""
    area = sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]))
    pts = pts if area > 0 else pts[::-1]
    a = rientra(pts, fuga)
    b = rientra(pts, fuga + smusso)
    n = len(pts)
    v = [kit.P(x, z, d0) for x, z in a] + [kit.P(x, z, d1 - alto) for x, z in a] + [kit.P(x, z, d1) for x, z in b]
    f = [list(range(n))[::-1], list(range(2 * n, 3 * n))]
    for i in range(n):
        j = (i + 1) % n
        f += [[i, j, n + j, n + i], [n + i, n + j, 2 * n + j, 2 * n + i]]
    kit.add(mat, v, f)
    lontana(mat, rientra(pts, fuga + 0.010), d1 - 0.05, d1 - 0.005)


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def corsi_dritti(tratto, giunti, d0, d1, s=1):
    """corsi di bugne fra due estremi; tratto(j) = tratti pieni del corso j; giunti = posizioni alterne dei giunti verticali."""
    for j in range(CORSI):
        for a, b in tratto(j):
            tagli = [a] + [g for g in giunti[j % len(giunti)] if a + 0.18 < g < b - 0.18] + [b]
            for p, q in zip(tagli, tagli[1:]):
                bugna(BG, rett(*X(s, p, q), zj(j), zj(j + 1)), d0, d1)


GOMITO = {13: math.radians(47), 14: math.radians(62), 15: math.radians(72)}
CHIAVE = math.radians(80)


def centro_bugnato():
    """i tre archi: conci che girano a gomito attorno all'arco, chiave a cuneo, spalle profonde a corsi."""
    re = AP + 0.065                                        # i conci si fermano sul tondino che orla l'arco
    for i, xc in enumerate(ASSI):
        x0 = -WI if i == 0 else (ASSI[i - 1] + xc) / 2
        x1 = WI if i == 2 else (ASSI[i + 1] + xc) / 2
        box(ZO, x0, xc - AP - 0.02, -0.5, zj(0), -1.3, RT)
        box(ZO, xc + AP + 0.02, x1, -0.5, zj(0), -1.3, RT)
        for a, b in ((x0, xc - AP - 0.03), (xc + AP + 0.03, x1)):
            box(ZO, a, b, zj(0) - 0.02, ZA, -1.3, RT - 0.06)
        arco_muro(ZO, xc, ZA, AP + 0.03, x0, x1, 5.72, -1.3, RT - 0.06, 14)
        # tondino sullo spigolo e chiave
        arco(BG, xc, ZA, AP + 0.055, AP + 0.055, 0.055, RT - 0.10, RT - 0.012, n=18)
        for q in (-1, 1):
            box(BG, *sorted((xc + q * AP, xc + q * (AP + 0.055))), zj(0), ZA, RT - 0.10, RT - 0.012)
        t = [CHIAVE + (math.pi - 2 * CHIAVE) * k / 4 for k in range(5)]
        largo = (MARCA - ZA) * math.tan(math.pi / 2 - CHIAVE)
        prisma(BG, [(xc + (AP - 0.012) * math.cos(u), ZA + (AP - 0.012) * math.sin(u)) for u in t] + [(xc - largo, MARCA), (xc + largo, MARCA)], RT - 0.4, RT + 0.05)
        lontana(BG, [(xc + AP * math.cos(u), ZA + AP * math.sin(u)) for u in t[::2]] + [(xc - largo, MARCA), (xc + largo, MARCA)], RT - 0.06, RT + 0.05)
        for q in (-1, 1):
            fuori = (lambda j: x0 if q < 0 else x1) if (i == 0 and q < 0) or (i == 2 and q > 0) else (lambda j: (x0 if q < 0 else x1) + (0.33 if j % 2 else -0.33) * (1 if j >= 13 else 0))
            for j in range(CORSI):
                sotto, sopra = giunto(xc, q, j, re), giunto(xc, q, j + 1, re)
                a0, a1 = angolo(j, re), angolo(j + 1, re)
                pts = [(fuori(j), zj(j)), *sotto]
                if a1 > 0:
                    pts += [(xc + q * re * math.cos(u), ZA + re * math.sin(u)) for u in ((a0 + (a1 - a0) * k / 3 for k in (1, 2)) if a1 - a0 > 0.2 else ())]
                pts += [*sopra[::-1], (fuori(j), zj(j + 1))]
                if 0 < i + (q > 0) < 3 and j < 13:         # pilastro fra due archi: un concio solo
                    if q < 0:
                        continue
                    pts = [(xc + q * dentro(j, re), zj(j)), (ASSI[i + 1] - dentro(j, re), zj(j))]
                    c = [(xc + dentro_z(z, re), z) for z in (zj(j), zj(j) + PASSO / 2, zj(j + 1))]
                    pts = c[::-1] + [(ASSI[i + 1] + xc - x, z) for x, z in c]
                bugna(BG, pts, RT - 0.10, RT)
                # corsi dentro lo sguancio
                if a1 <= 0 or j == 10:
                    box(BG, *sorted((xc + q * AP, xc + q * (AP + 0.06))), zj(j) + 0.012, min(ZA, zj(j + 1) - 0.012), -1.27, RT - 0.11)
                if a1 > 0:
                    arco_concio(xc, max(a0, 0.0) + 0.015, a1 - 0.015, q)
            arco_concio(xc, angolo(16, re) + 0.015, math.pi / 2, q)
        # cancello di ferro battuto davanti al buio dell'atrio
        cancello(xc)


def dentro_z(z, r):
    return r if z <= ZA else math.sqrt(max(0.0, r * r - (z - ZA) ** 2))


def dentro(j, r):
    return dentro_z(zj(j), r)


def angolo(j, r):
    """angolo sull'arco dove arriva il giunto j."""
    if j >= 16:
        return CHIAVE
    if j in GOMITO:
        return GOMITO[j]
    return math.asin(min(1.0, max(0.0, (zj(j) - ZA) / r)))


def giunto(xc, q, j, r):
    """linea del giunto j dal gomito all'arco."""
    u = angolo(j, r)
    if j >= 16:
        return [(xc + q * (MARCA - ZA) * math.tan(math.pi / 2 - CHIAVE), zj(16)), (xc + q * r * math.cos(u), ZA + r * math.sin(u))]
    if j in GOMITO:
        k = (zj(j) - ZA) / math.sin(u)
        return [(xc + q * k * math.cos(u), zj(j)), (xc + q * r * math.cos(u), ZA + r * math.sin(u))]
    return [(xc + q * dentro(j, r), zj(j))]


def arco_concio(xc, a0, a1, q):
    if a1 - a0 < 0.02:
        return
    u = [a0 + (a1 - a0) * k / 2 for k in range(3)]
    prisma(BG, [(xc + q * AP * math.cos(t), ZA + AP * math.sin(t)) for t in u] + [(xc + q * (AP + 0.06) * math.cos(t), ZA + (AP + 0.06) * math.sin(t)) for t in u[::-1]], -1.27, RT - 0.11)


def cancello(xc):
    d = -1.06
    prisma(BU, contorno_arco(xc, 1.0, 0.8, ZA, 12), -1.32, -1.24)
    for q in (-1, 1):                                      # da lontano: lamiera e aste sole
        lontana(GH, rett(*sorted((xc + q * 0.02, xc + q * 0.90)), 0.86, 1.62), 0, d + 0.02, False)
        for k in range(3):
            x = xc + q * (0.17 + 0.29 * k)
            lontana(GH, rett(x - 0.02, x + 0.02, 1.62, ZA), 0, d + 0.015, False)
    for z in (1.62, 2.50, 3.10, ZA):
        lontana(GH, rett(xc - 0.92, xc + 0.92, z - 0.03, z + 0.03), 0, d + 0.02, False)
    for k in range(1, 6):
        u = math.pi * k / 6
        a, b = 0.022 * math.sin(u), 0.022 * math.cos(u)
        lontana(GH, [(xc + 0.9 * math.cos(u) + a, ZA + 0.9 * math.sin(u) - b), (xc + 0.9 * math.cos(u) - a, ZA + 0.9 * math.sin(u) + b), (xc - a, ZA + b), (xc + a, ZA - b)], 0, d + 0.015, False)
    for q in (-1, 1):
        box(GH, *sorted((xc + q * 0.02, xc + q * 0.90)), 0.86, 1.62, d - 0.02, d + 0.02)      # lamiera in basso, col suo riquadro
        box(GH, *sorted((xc + q * 0.12, xc + q * 0.80)), 0.98, 1.50, d + 0.01, d + 0.035)
        prisma(GH, [(xc + q * 0.46 + 0.10 * a, 1.24 + 0.10 * b) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], d + 0.03, d + 0.06)
        for x in (0.02, 0.89):
            box(GH, *sorted((xc + q * x, xc + q * (x + 0.035))), 0.86, ZA, d - 0.02, d + 0.02)
        for k in range(5):
            x = xc + q * (0.17 + 0.145 * k)
            box(GH, x - 0.011, x + 0.011, 1.62, ZA, d - 0.011, d + 0.011)
        for z in (2.20, 2.80, 3.40):                       # riccioli a S fra le aste
            for k in range(3):
                x = xc + q * (0.17 + 0.29 * k)
                pts = [(x + 0.10 * math.sin(t * 1.0) * q, z - 0.24 + 0.48 * t / 6.28) for t in (6.28 * m / 8 for m in range(9))]
                nastro(GH, pts, 0.022, d - 0.012, d + 0.014)
    for z in (1.62, 2.50, 3.10, ZA):
        box(GH, xc - 0.92, xc + 0.92, z - 0.022, z + 0.022, d - 0.02, d + 0.02)
    for k in range(1, 8):                                  # rosta a raggi
        u = math.pi * k / 8
        nastro(GH, [(xc + 0.24 * math.cos(u), ZA + 0.24 * math.sin(u)), (xc + 0.90 * math.cos(u), ZA + 0.90 * math.sin(u))], 0.022, d - 0.012, d + 0.014)
    for r in (0.24, 0.62):
        arco(GH, xc, ZA, r, r, 0.03, d - 0.015, d + 0.018, n=12)


def avancorpi_terra():
    for s in (-1, 1):
        box(ZO, *X(s, WI, W - 0.06), -0.5, MARCA + 0.02, -1.2, 0.0)
        box(ZO, *X(s, WI, W), -0.5, Z0, -1.2, 0.06)
        # facciata: la bacheca occupa nove corsi
        pieno = lambda j: [(WI + 0.03, W - 0.05)] if j < 4 or j > 12 else [(WI + 0.03, 5.24), (6.30, W - 0.05)]
        corsi_dritti(pieno, [[4.72, 5.55, 6.68], [4.98, 5.95, 6.98]], -0.06, 0.06, s)
        bacheca(s)
        for x, d in ((W - 0.045, 0.015), (WI + 0.02, 0.02)):   # tondino sullo spigolo
            lathe(BG, s * x, d, Z0, [(0.0, 0.036), (MARCA - Z0, 0.036)], seg=8)
        # risvolto verso la rientranza
        for j in range(CORSI):
            box(BG, *X(s, WI - 0.022, WI + 0.05), zj(j) + 0.012, zj(j + 1) - 0.012, RT - 0.05, 0.03)
        for y0 in (0.0, FINE - PA - 0.11):                 # fianco: finestra nel primo avancorpo, muro pieno nell'ultimo
            y1 = y0 + PA + 0.11
            base = lato(s, W - 0.06, 0.0)
            box(ZO, *X(s, y0 + (0.05 if y0 == 0 else 0), y1), -0.5, MARCA + 0.02, -0.9, 0.0)
            box(ZO, *X(s, y0 - (0.06 if y0 == 0 else 0), y1), -0.5, Z0, -0.9, 0.06)
            c = 1.25
            pieno = (lambda j: [(0.0, y1)] if j < 4 or j > 12 else [(0.0, c - 0.58), (c + 0.58, y1)]) if y0 == 0 else (lambda j: [(y0, y1)])
            corsi_dritti(pieno, [[y0 + 0.62, y0 + 1.35, y0 + 2.0], [y0 + 0.95, y0 + 1.7]], -0.06, 0.06, s)
            if y0 == 0:
                x = s * c
                box(LI, x - 0.60, x + 0.60, zj(4) - 0.01, zj(13) + 0.01, -0.06, 0.03)
                box(BU, x - 0.36, x + 0.36, 2.25, 4.42, 0.0, 0.035)
                lontana(LE, rett(x - 0.35, x + 0.35, 2.27, 4.40), 0, 0.05, False)
                for q in (-1, 1):
                    box(LI, *sorted((x + q * 0.36, x + q * 0.58)), 2.12, 4.76, 0.0, 0.10)
                    box(LE, *sorted((x + q * 0.015, x + q * 0.35)), 2.27, 4.40, 0.02, 0.05)
                    for k in range(9):
                        box(LE, *sorted((x + q * 0.06, x + q * 0.30)), 2.36 + 0.225 * k, 2.52 + 0.225 * k, 0.04, 0.065)
                box(LI, x - 0.58, x + 0.58, 4.40, 4.76, 0.0, 0.10)
                box(LI, x - 0.64, x + 0.64, 2.05, 2.27, 0.0, 0.14)
                lanterna_muro(s * 1.95)
            kit.frame[:] = base


def bacheca(s):
    a, b = X(s, 5.24, 6.30)
    z0, z1 = zj(4) + 0.03, zj(13) - 0.02
    box(SU, a, b, z0, z1, -0.05, 0.012)
    for x0, x1, y0, y1 in ((a, b, z0, z0 + 0.08), (a, b, z1 - 0.08, z1), (a, a + 0.075, z0, z1), (b - 0.075, b, z0, z1)):
        box(BA, x0, x1, y0, y1, -0.02, 0.075)
    x = a + 0.14                                           # locandine inventate
    box(CA, x, x + 0.60, 3.42, 4.46, 0.0, 0.020)
    box(C1, x + 0.03, x + 0.57, 3.62, 4.26, 0.0, 0.024)
    for m, q, e in ((CA, rett(x, x + 0.60, 3.42, 4.46), 0.022), (C1, rett(x + 0.03, x + 0.57, 3.62, 4.26), 0.034), (CA, rett(x + 0.05, x + 0.62, 2.62, 3.34), 0.022), (C2, rett(x + 0.08, x + 0.59, 2.65, 3.12), 0.034)):
        lontana(m, q, 0, e, False)
    kit.inscription("STAGIONE DI PROSA", x + 0.05, x + 0.55, 4.36, 0.10, 0.021, LT)
    kit.inscription("LA MASCHERA", x + 0.06, x + 0.54, 4.08, 0.11, 0.026, CA)
    kit.inscription("E IL MARE", x + 0.10, x + 0.50, 3.92, 0.11, 0.026, CA)
    kit.inscription("TEATRO COMUNALE", x + 0.05, x + 0.55, 3.52, 0.08, 0.021, LT)
    box(CA, x + 0.05, x + 0.62, 2.62, 3.34, 0.0, 0.020)
    box(C2, x + 0.08, x + 0.59, 2.65, 3.12, 0.0, 0.024)
    kit.inscription("ABBONAMENTI", x + 0.10, x + 0.57, 3.22, 0.08, 0.021, LT)


# ---- marcapiano, trabeazione, parapetto: girano tutto intorno ------------------------------------------------------------
def pianta(av, centro, fianco, xa, corpo=1.2):
    """linea dal centro del retro, su per il fianco sinistro, davanti e giù per il destro."""
    y1, y2 = PA + (xa - 7.36), FINE - PA - (xa - 7.36)
    m = [(xa, av), (xa, -y1), (fianco, -y1), (fianco, -y2), (xa, -y2), (xa, -FINE - 0.03), (4.25, -FINE - 0.03), (4.25, -FINE - corpo), (0.0, -FINE - corpo)]
    f = [(-WI, av), (-WI, centro), (WI, centro), (WI, av)]
    return [(-x, d) for x, d in m[::-1]] + f + m


def segmenti(pl):
    return [(p, q) for p, q in zip(pl, pl[1:]) if math.dist(p, q) > 0.45]


def cornici():
    m = pianta(0.06, RT, XF + 0.02, W)
    corsa(LI, m, [(0.0, 5.69), (0.03, 5.71), (0.03, 5.76), (0.0, 5.78), (0.0, 6.0), (0.04, 6.03), (0.06, 6.08)], -0.3)
    corsa(CO, m, [(0.06, 6.07), (0.12, 6.11), (0.12, 6.18), (0.16, 6.20)], -0.3)
    corsa(SC, m, [(0.16, 6.195), (0.19, 6.24), (0.19, 6.27), (0.05, 6.31), (-0.35, 6.32)], -0.35)
    t = pianta(0.07, -0.45, 7.20, 7.43)
    corsa(AR, t, [(0.0, ARCHITRAVE), (0.0, 11.56), (0.022, 11.57), (0.022, 11.70), (0.045, 11.71), (0.045, 11.82), (0.09, 11.87), (0.09, 11.92), (0.0, 11.94)], -0.30)
    corsa(MU, t, [(0.0, 11.93), (0.0, 12.22)], -0.3)
    corsa(CO, t, [(0.0, 12.20), (0.045, 12.25), (0.05, 12.29), (0.05, 12.44), (0.12, 12.45), (0.14, 12.48)], -0.3)
    corsa(OM, t, [(0.13, 12.475), (0.13, 12.63), (0.37, 12.632)], -0.3)
    corsa(CO, t, [(0.36, 12.625), (0.42, 12.62), (0.42, 12.70), (0.44, 12.71)], -0.3)
    corsa(SC, t, [(0.44, 12.70), (0.47, 12.76), (0.47, 12.80), (-0.30, 12.84)], -0.30)
    for i, (p, q) in enumerate(segmenti(t)):
        h, base = su_faccia(p, q)
        lungo = 2 * h
        dietro = p[1] < -FINE + 0.5 and q[1] < -FINE + 0.5
        n = max(1, round(lungo / 0.41))
        for k in range(n):                                 # mensole a doppio ricciolo
            x = -h + lungo * (k + 0.5) / n
            wedge(CO, x - 0.075, x + 0.075, [(0.12, 12.47), (0.20, 12.455), (0.24, 12.49), (0.28, 12.545), (0.345, 12.53), (0.375, 12.565), (0.36, 12.63), (0.12, 12.63)])
            box(CO, x - 0.095, x + 0.095, 12.595, 12.632, 0.12, 0.392)
            wl = [kit.P(a, z, d) for a in (x - 0.08, x + 0.08) for d, z in ((0.13, 12.45), (0.37, 12.56), (0.37, 12.625))]
            scultura.lontano(CO, wl, [[0, 3, 4, 1], [1, 4, 5, 2], [0, 1, 2], [3, 5, 4]], 2)
        if not dietro:
            n = max(1, round(lungo / 0.115))
            for k in range(n):
                x = -h + lungo * (k + 0.5) / n
                box(DE, x - 0.036, x + 0.036, 12.30, 12.435, 0.04, 0.105)
        kit.frame[:] = base


def parapetti():
    """sopra il cornicione: muretto pieno, più in fuori sugli avancorpi; sui fianchi è più basso."""
    pl = [(-W, -PA), (-W, 0.0), (-WI, 0.0), (-WI, -0.53), (-3.62, -0.53), (-3.62, -0.68), (3.62, -0.68), (3.62, -0.53), (WI, -0.53), (WI, 0.0), (W, 0.0), (W, -PA)]
    corsa(MU, pl, [(0.0, 12.72), (0.0, 13.82)], -0.35)
    corsa(SC, pl, [(0.0, 13.81), (0.035, 13.82), (0.035, 13.88), (-0.38, 13.91)], -0.38)
    for s in (-1, 1):
        box(MU, *X(s, 7.05, W), 12.72, 13.82, -PA - 0.02, -PA + 0.3)
        box(SC, *X(s, 7.0, W + 0.03), 13.81, 13.90, -PA - 0.05, -PA + 0.3)
        box(MU, *X(s, WI, W), 12.72, 13.82, -PA, -PA + 0.25)
        box(SC, *X(s, WI - 0.03, W), 13.81, 13.90, -PA - 0.03, -PA + 0.28)
        box(MU, *X(s, 6.82, XF), 12.72, 13.16, -FINE + 0.1, -PA)
        box(SC, *X(s, 6.79, XF + 0.03), 13.15, 13.22, -FINE + 0.08, -PA - 0.05)
    box(MU, -XF, XF, 12.72, 13.16, -FINE, -FINE + 0.3)
    box(SC, -XF - 0.03, XF + 0.03, 13.15, 13.22, -FINE - 0.03, -FINE + 0.33)


# ---- piano nobile --------------------------------------------------------------------------------------------------------
def contorno_arco(xc, r, z0, zs, n=16):
    return [(xc - r, z0), (xc + r, z0)] + [(xc + r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def archivolto(mat, xc, zs, r, R, d, prof, n=18):
    v, m = [], len(prof)
    for k in range(n + 1):
        u = math.pi * k / n
        v += [kit.P(xc + (r + (R - r) * t) * math.cos(u), zs + (r + (R - r) * t) * math.sin(u), d + e) for t, e in prof]
    f = [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n) for k in range(m)]
    kit.add(mat, v, f + [list(range(m)), list(range(n * m, (n + 1) * m))[::-1]])
    v, semplice, n = [], [(0.42, 0.05), (0.0, 0.05), (0.0, -0.2), (0.44, 0.09), (1.0, 0.11), (1.0, 0.0)], 10
    for k in range(n + 1):
        u = math.pi * k / n
        v += [kit.P(xc + (r + (R - r) * t) * math.cos(u), zs + (r + (R - r) * t) * math.sin(u), d + e) for t, e in semplice]
    f = [[k * 6 + a, k * 6 + b, k * 6 + 6 + b, k * 6 + 6 + a] for a, b in ((0, 1), (1, 2), (4, 3), (5, 4)) for k in range(n)]
    scultura.lontano(mat, v, f, n)


GOLE = [(0.0, -0.24), (0.0, 0.035), (0.10, 0.05), (0.40, 0.05), (0.46, 0.075), (0.72, 0.075), (0.80, 0.11), (1.0, 0.12), (1.0, -0.05)]


def balaustro(mat, x, d, z0, h, r=0.088, seg=8):
    p = [(0.0, 0.85), (0.07, 0.85), (0.085, 0.55), (0.14, 0.62), (0.26, 0.98), (0.36, 1.0), (0.48, 0.72), (0.66, 0.46), (0.80, 0.42), (0.84, 0.62), (0.88, 0.62), (0.90, 0.80), (1.0, 0.80)]
    lathe(mat, x, d, z0, [(a * h, b * r) for a, b in p], seg=seg)


def finestra(xc, d, r=0.78, R=1.08):
    """finestra ad arco: mostra modanata su due pilastrini, balaustra, infisso di ferro col bordo di vetri gialli."""
    zs = IMPOSTA
    archivolto(AV, xc, zs, r, R, d, GOLE)
    for q in (-1, 1):
        box(MU, *sorted((xc + q * r, xc + q * (R - 0.03))), 6.28, zs, d - 0.05, d + 0.035)
        a, b = sorted((xc + q * (r - 0.01), xc + q * R))
        corsa(MO, [(a, d - 0.30), (a, d + 0.035), (b, d + 0.035), (b, d - 0.05)], [(0.0, 9.16), (0.025, 9.17), (0.025, 9.23), (0.01, 9.24), (0.01, 9.31), (0.05, 9.36), (0.05, 9.41), (0.085, 9.44), (0.085, 9.49), (0.0, 9.51)], -0.1)
    # balaustra
    box(MO, xc - R, xc + R, 7.17, 7.23, d - 0.12, d + 0.075)
    box(MO, xc - R - 0.02, xc + R + 0.02, 7.23, 7.33, d - 0.14, d + 0.125)
    box(MO, xc - r, xc + r, 6.28, 6.47, d - 0.16, d + 0.05)
    for k in range(7):
        x = xc + (k - 3) * 0.217
        balaustro(MO, x, d - 0.045, 6.46, 0.72)
        lontana(MO, [(x - 0.055, 6.46), (x + 0.055, 6.46), (x + 0.085, 6.70), (x + 0.04, 7.18), (x - 0.04, 7.18), (x - 0.085, 6.70)], 0, d, False)
    # vetri: bordo giallo e campo chiaro
    e, ri = d - 0.30, r - 0.20
    prisma(OC, contorno_arco(xc, r + 0.02, 6.3, zs), e - 0.06, e - 0.02)
    prisma(VE, contorno_arco(xc, ri, 6.3, zs), e - 0.06, e - 0.012)
    for rr, t in ((r + 0.005, 0.05), (ri + 0.02, 0.045)):
        arco(FE, xc, zs, rr, rr, t, e - 0.03, e + 0.035, n=16)
        for q in (-1, 1):
            box(FE, *sorted((xc + q * rr, xc + q * (rr - t))), 6.3, zs, e - 0.03, e + 0.035)
    for z, t in ((zs - 0.02, 0.055), (zs - 0.28, 0.045), (7.80, 0.045)):
        box(FE, xc - r, xc + r, z - t / 2, z + t / 2, e - 0.03, e + 0.03)
    box(FE, xc - 0.025, xc + 0.025, 6.3, zs, e - 0.02, e + 0.04)
    for q in (-1, 1):
        box(FE, xc + q * 0.29 - 0.014, xc + q * 0.29 + 0.014, 7.80, zs - 0.28, e - 0.02, e + 0.02)
        for k in (0.19, 0.38):
            box(FE, xc + q * k - 0.014, xc + q * k + 0.014, 6.3, 7.80, e - 0.02, e + 0.02)
    arco(FE, xc, zs, 0.10, 0.10, 0.05, e - 0.02, e + 0.03, n=8)
    for k in range(1, 6):
        u = math.pi * k / 6
        nastro(FE, [(xc + 0.08 * math.cos(u), zs + 0.08 * math.sin(u)), (xc + r * math.cos(u), zs + r * math.sin(u))], 0.026, e - 0.02, e + 0.025)


def colonna_corinzia(S, x):
    """mezza colonna addossata al muro, base scura consumata."""
    d, r, z0 = RN - 0.02, 0.30, 6.28
    box(SC, x - 0.40, x + 0.40, z0, 6.52, RN - 0.05, d + 0.40)
    lathe(SC, x, d, 6.52, [(0.0, 0.385), (0.05, 0.40), (0.10, 0.385), (0.13, 0.335), (0.17, 0.335), (0.20, 0.36), (0.24, 0.355), (0.27, r)], seg=18)
    zc = ARCHITRAVE - 0.56
    lathe(MU, x, d, 6.78, [(0.0, r), (1.6, 0.297), (zc - 6.78 - 0.02, 0.262)], seg=18)
    lathe(MO, x, d, zc - 0.05, [(0.0, 0.262), (0.02, 0.295), (0.05, 0.262)], seg=18)
    posa(FI, S["colonna"], x, zc, d, 0.56 / 0.44)


def lesena(S, x0, x1, d0, d1, z0=6.28, mat=MU):
    """lesena liscia con la base e il capitello corinzio schiacciato."""
    a, b = sorted((x0, x1))
    w = b - a
    box(mat, a, b, z0, ARCHITRAVE + 0.02, d0, d1)
    corsa(MO, [(a, d0), (a, d1), (b, d1), (b, d0)], [(0.07, z0), (0.07, 6.50), (0.05, 6.53), (0.06, 6.58), (0.05, 6.63), (0.02, 6.65), (0.0, 6.68)], -0.05)
    corsa(MO, [(a, d0), (a, d1), (b, d1), (b, d0)], [(0.0, 10.83), (0.025, 10.84), (0.025, 10.88), (0.0, 10.89)], -0.05)
    posa(FI, S["lesena"], (a + b) / 2, 10.89, d1 - 0.05, w / LARGO, 1, 0.55 / ALTO)
    box(FI, a - 0.05, b + 0.05, ARCHITRAVE - 0.07, ARCHITRAVE + 0.005, d0, d1 + 0.07)


LARGO, ALTO = 1.6, 1.5                                     # misure del capitello di lesena in scultura.santi()


def piano_nobile(S):
    n = ASSI
    for i, xc in enumerate(n):
        x0 = -WI if i == 0 else (n[i - 1] + xc) / 2
        x1 = WI if i == 2 else (n[i + 1] + xc) / 2
        muro_forato(MU, x0, x1, 6.2, 11.5, contorno_arco(xc, 0.80, 6.29, IMPOSTA), RN - 0.36, RN)
        finestra(xc, RN)
        box(MO, x0 + (0.0 if i == 0 else 0.30), x1 - (0.0 if i == 2 else 0.30), 10.82, 10.87, RN - 0.02, RN + 0.03)
    for s in (-1, 1):
        colonna_corinzia(S, s * 1.375)
        lesena(S, *X(s, 3.68, WI + 0.01), RN - 0.1, -0.47)
        # avancorpo: muro, lesene lisce che inquadrano la finestra, listello in alto
        a, b = X(s, WI, W - 0.04)
        c = s * 5.76
        muro_forato(MU, a, b, 6.2, 11.5, contorno_arco(c, 0.80, 6.29, IMPOSTA), -0.36, 0.0)
        box(MU, a, b, 6.2, 11.5, -1.1, -0.36)
        finestra(c, 0.0)
        box(MU, *X(s, WI, 4.66), 6.29, 11.5, -0.05, 0.04)
        box(MU, *X(s, 6.86, W), 6.29, 11.5, -0.05, 0.04)
        box(MU, *X(s, 4.6, 6.9), 10.88, 11.5, -0.05, 0.04)
        box(MO, *X(s, 4.66, 6.86), 10.83, 10.92, -0.05, 0.065)
        for x0, x1 in ((WI, 4.66), (6.86, W + 0.025)):
            box(MO, *X(s, x0, x1), 10.88, 10.93, -0.05, 0.065)
        for x0, x1 in ((WI, 4.68), (6.84, W + 0.03)):
            box(LI, *X(s, x0, x1), 6.29, 6.56, -0.05, 0.07)


# ---- fianchi -------------------------------------------------------------------------------------------------------------
PORTE = {0: LE, 1: LE, 3: LE, 4: LE}
LUNETTE = (0, 2, 3, 4)


def fianco(S, s):
    # avancorpi d'angolo: specchiatura liscia fra due lesene
    for y0, y1 in ((0.0, PA), (FINE - PA, FINE)):
        base = lato(s, W - 0.04, 0.0)
        box(FL, *X(s, y0 + 0.02, y1), 6.2, 11.5, -0.9, 0.0)
        a = 0.42 if y0 == 0 else 0.55
        f = 0.55 if y0 == 0 else 0.42
        for p, q in ((y0 - (0.04 if y0 == 0 else 0.0), y0 + a), (y1 - f, y1)):
            box(MU, *X(s, p, q), 6.29, 11.5, -0.05, 0.04)
            box(LI, *X(s, p, q + 0.02), 6.29, 6.56, -0.05, 0.07)
        box(MU, *X(s, y0 + a, y1 - f), 10.88, 11.5, -0.05, 0.04)
        box(MO, *X(s, y0 - (0.06 if y0 == 0 else 0.0), y1), 10.85, 10.93, -0.05, 0.065)
        kit.frame[:] = base
    base = lato(s, XF, 0.0)
    inizio, fine = PA - 0.02, FINE - PA + 0.02
    for i, y in enumerate(CAMPATE):
        a = inizio if i == 0 else y - 1.6
        b = fine if i == 6 else y + 1.6
        c = s * y
        p, q = X(s, a, b)
        # piano terra: arco cieco con lunetta e porta
        muro_forato(FU, p, q, -0.5, 5.72, contorno_arco(c, 0.76, -0.45, 4.11, 12), -0.27, 0.0)
        box(FL, p, q, -0.5, 5.72, -0.9, -0.27)
        if i in LUNETTE:
            box(FE, c - 0.56, c + 0.56, 3.84, 3.90, -0.3, -0.21)
            prisma(VE if i else BU, contorno_arco(c, 0.52, 3.88, 3.90, 10), -0.3, -0.255)
            arco(FE, c, 3.90, 0.56, 0.56, 0.05, -0.3, -0.22, n=12)
            box(FE, c - 0.015, c + 0.015, 3.9, 4.44, -0.27, -0.235)
        if i in PORTE:
            box(LI, c - 0.63, c + 0.63, -0.3, 2.80, -0.3, -0.235)
            box(PORTE[i], c - 0.54, c + 0.54, -0.3, 2.72, -0.3, -0.215)
            box(BU, c - 0.008, c + 0.008, -0.3, 2.72, -0.3, -0.211)
            lontana(LE, rett(c - 0.54, c + 0.54, -0.3, 2.72), 0, -0.213, False)
            for k in (-1, 1):
                for z0, z1 in ((0.05, 0.75), (0.87, 1.65), (1.77, 2.60)):
                    box(PORTE[i], *sorted((c + k * 0.10, c + k * 0.46)), z0, z1, -0.3, -0.195)
        # piano di sopra: finestrella col cornicetto, arco con la lunetta
        murata = i not in (0, 1)
        muro_forato(FL, p, q, 6.2, 7.5, rett(c - 0.55, c + 0.55, 6.36, 7.0), -0.25, 0.0)
        muro_forato(FL, p, q, 7.5, 11.5, contorno_arco(c, 0.79, IMPOSTA, IMPOSTA + 0.01, 14), -0.25, 0.0)
        box(FL, p, q, 6.2, 11.5, -0.9, -0.25)
        box(FL if murata else BU, c - 0.56, c + 0.56, 6.35, 7.01, -0.27, -0.10 if murata else -0.2)
        box(MO, c - 1.09, c + 1.09, 7.19, 7.24, -0.02, 0.07)
        box(MO, c - 1.13, c + 1.13, 7.24, 7.33, -0.02, 0.13)
        for k in (-1, 1):
            wedge(MO, c + k * 0.98 - 0.07, c + k * 0.98 + 0.07, [(-0.02, 6.97), (0.03, 6.97), (0.09, 7.12), (0.09, 7.20), (-0.02, 7.20)])
        archivolto(AV, c, IMPOSTA, 0.76, 1.08, 0.0, GOLE)
        corsa(MO, [(c - 1.10, 0.0), (c + 1.10, 0.0)], [(0.0, 9.22), (0.03, 9.24), (0.03, 9.31), (0.06, 9.36), (0.09, 9.40), (0.09, 9.47), (0.0, 9.49)], -0.1)
        if i in LUNETTE:
            prisma(BU if i in (0, 4) else LE, contorno_arco(c, 0.80, IMPOSTA - 0.02, IMPOSTA, 14), -0.27, -0.21)
            arco(FE, c, IMPOSTA, 0.78, 0.78, 0.05, -0.23, -0.17, n=14)
            if i in (2, 3):
                lontana(LE, contorno_arco(c, 0.80, IMPOSTA - 0.02, IMPOSTA, 8), 0, -0.21, False)
            for k in range(1, 6):
                u = math.pi * k / 6
                nastro(FE, [(c + 0.10 * math.cos(u), IMPOSTA + 0.10 * math.sin(u)), (c + 0.76 * math.cos(u), IMPOSTA + 0.76 * math.sin(u))], 0.028, -0.22, -0.18)
        else:
            prisma(FL, contorno_arco(c, 0.80, IMPOSTA - 0.02, IMPOSTA, 14), -0.27, -0.12)
        for k in (-1, 1):                                  # listello fra i capitelli
            box(MO, *sorted((c + k * 0.02, c + k * min(1.30, 1.6))), 10.82, 10.87, -0.02, 0.03)
    # corsi leggeri del bugnato fra un arco e l'altro
    r = 0.76
    dz = lambda z: 0.0 if z >= 4.11 + r else (r if z <= 4.11 else math.sqrt(r * r - (z - 4.11) ** 2))
    capi = [(inizio + 0.05, None)] + [(y, y) for y in CAMPATE] + [(fine - 0.05, None)]
    for j in range(CORSI):
        a, b = zj(j) + 0.009, zj(j + 1) - 0.009
        if a >= 4.11 + r:
            box(FL, *X(s, inizio, fine), a, b, -0.02, 0.022)
            continue
        cima = min(b, 4.11 + r)
        zz = [a, b] if b <= 4.11 else [a + (cima - a) * k / 5 for k in range(6)] + ([b] if b > cima else [])
        for (y0, k0), (y1, k1) in zip(capi, capi[1:]):
            e = lambda z, k: dz(z) if k else 0.0
            pts = [(y0 + e(z, k0), z) for z in zz[::-1]] + [(y1 - e(z, k1), z) for z in zz]
            prisma(FL, [(s * y, z) for y, z in pts], -0.02, 0.022)
    for y0, y1 in zip([inizio] + [y + 0.76 for y in CAMPATE], [y - 0.76 for y in CAMPATE] + [fine]):
        box(LI, *X(s, y0 + 0.01, y1 - 0.01), -0.5, Z0 - 0.01, -0.02, 0.05)
    # lesene corinzie
    for y in LESENE_F:
        lesena(S, s * (y - 0.31), s * (y + 0.31), -0.05, 0.085, mat=FL)
    for y0, y1 in ((inizio, inizio + 0.36), (fine - 0.36, fine)):
        lesena(S, s * y0, s * y1, -0.05, 0.085, mat=FL)
    # pluviale vicino all'angolo
    tube(CO, (s * (inizio + 0.10), 0.3, 0.10), (s * (inizio + 0.10), 5.66, 0.10), 0.05, seg=7)
    lanterna_muro(s * (CAMPATE[4] + 1.6))
    kit.frame[:] = base


def retro():
    """non si vede in nessuna foto: muro liscio, corpo centrale appena sporgente, poche finestre (stimato)."""
    box(FL, -W + 0.05, W - 0.05, -0.5, 12.3, -FINE - 0.02, -FINE + 1.0)
    box(FL, -4.2, 4.2, -0.5, 12.3, -FINE - 1.15, -FINE + 0.2)
    h, base = su_faccia((4.2, -FINE - 1.15), (-4.2, -FINE - 1.15))
    box(LE, -1.3, 1.3, -0.3, 3.6, -0.05, 0.03)             # portone delle scene
    box(LI, -1.5, 1.5, 3.6, 3.85, -0.05, 0.09)
    for x in (-2.9, 0.0, 2.9):
        box(BU, x - 0.5, x + 0.5, 7.6, 9.3, -0.05, 0.015)
        box(MO, x - 0.65, x + 0.65, 7.42, 7.6, -0.05, 0.10)
        box(FE, x - 0.02, x + 0.02, 7.6, 9.3, 0.0, 0.03)
    kit.frame[:] = base


# ---- tetto ---------------------------------------------------------------------------------------------------------------
def tetto():
    """dalle ortofoto: terrazza, corpi bassi sopra il ridotto, copertura tonda della sala, volta del palco. Altezze stimate."""
    box(TT, -6.95, 6.95, 12.5, 12.86, -FINE + 0.2, -0.95)
    box(MU, -3.35, 3.35, 12.8, 14.35, -7.2, -1.9)
    box(TT, -3.42, 3.42, 14.35, 14.45, -7.27, -1.83)
    for s in (-1, 1):
        box(MU, *X(s, 3.6, 6.80), 12.8, 14.10, -6.9, -3.4)
        box(TT, *X(s, 3.55, 6.85), 14.10, 14.19, -6.95, -3.35)
    # sala: massa quadrata, tamburo e cono basso col coperchio del lucernario
    c = -14.4
    box(MU, -4.9, 4.9, 12.8, 13.55, -19.4, -9.6)
    box(TT, -4.95, 4.95, 13.55, 13.62, -19.45, -9.55)
    lathe(CU, 0.0, c, 13.55, [(0.0, 3.75), (0.55, 3.75), (0.60, 3.68), (1.25, 1.85)], seg=28)
    lathe(CU, 0.0, c, 14.75, [(0.0, 1.75), (0.55, 1.75), (0.58, 1.82), (0.95, 0.10)], seg=20)
    # palco: volta a botte lungo l'asse e volumetti di servizio
    n = 12
    arc = [(3.7 * math.cos(math.pi * k / n), 14.9 + 1.25 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    prisma(MU, [(-3.7, 12.8), (3.7, 12.8)] + arc, -26.2, -20.3)
    arc = [(3.85 * math.cos(math.pi * k / n), 14.9 + 1.33 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    prisma(TT, arc + [(x * 0.94, z - 0.1) for x, z in arc[::-1]], -26.3, -20.2)
    for s in (-1, 1):
        box(MU, *X(s, 5.0, 6.3), 12.8, 14.6, -24.4, -21.0)
        box(TT, *X(s, 4.95, 6.35), 14.6, 14.68, -24.45, -20.95)
        lathe(MU, s * 5.6, -1.9 - (0.4 if s > 0 else 0.0), 12.8, [(0.0, 0.2), (0.9, 0.2), (0.92, 0.27), (1.05, 0.27)], seg=4)


# ---- davanti: scalinata, lampioni ----------------------------------------------------------------------------------------
SCALA = [(7.20, 0.84), (6.32, 0.55), (5.42, 0.28), (4.58, 0.09), (WI, -0.18), (WI, -0.47)]


def scalinata():
    alz = (Z0 - 0.01 + ALZA) / 6
    for k, (x, d) in enumerate(SCALA):
        z = -ALZA + alz * (k + 1)
        dietro = -0.3 if k < 4 else -1.3
        e = 0.025 if k < 5 else 0.0
        box(GR, -x + 0.02, x - 0.02, -0.45, z - 0.045, dietro, d - e)
        box(GR, -x, x, z - 0.045, z, dietro, d)
    for xc in ASSI:                                        # soglie dei portali
        box(GR, xc - 0.98, xc + 0.98, 0.70, Z0 - 0.01, -1.3, -0.36)


def lanterna(x, z, d, k=1.0):
    """lanterna a sei facce svasata, col cappello e il pomolo; z = attacco in basso."""
    lontano_tornito(GH, x, d, [(z, 0.03 * k), (z + 0.17 * k, 0.13 * k)])
    lontano_tornito(LU, x, d, [(z + 0.17 * k, 0.125 * k), (z + 0.63 * k, 0.215 * k)])
    lontano_tornito(GH, x, d, [(z + 0.62 * k, 0.26 * k), (z + 0.82 * k, 0.11 * k), (z + 1.02 * k, 0.01)])
    lathe(GH, x, d, z, [(0.0, 0.03), (0.05 * k, 0.07 * k), (0.14 * k, 0.10 * k), (0.17 * k, 0.135 * k)], seg=6)
    lathe(LU, x, d, z + 0.17 * k, [(0.0, 0.12 * k), (0.46 * k, 0.205 * k)], seg=6)
    for i in range(6):
        u = math.pi * i / 3
        tube(GH, (x + 0.125 * k * math.cos(u), z + 0.17 * k, d + 0.125 * k * math.sin(u)), (x + 0.215 * k * math.cos(u), z + 0.64 * k, d + 0.215 * k * math.sin(u)), 0.012, seg=4)
    lathe(GH, x, d, z + 0.62 * k, [(0.0, 0.25 * k), (0.03 * k, 0.26 * k), (0.14 * k, 0.15 * k), (0.20 * k, 0.11 * k), (0.25 * k, 0.05 * k), (0.29 * k, 0.07 * k), (0.34 * k, 0.05 * k), (0.40 * k, 0.01)], seg=6)


def lampione(x, d):
    """lampione di ghisa a tre luci su dado ottagonale."""
    lontano_tornito(GH, x, d, [(-ALZA, 0.42), (0.0, 0.32), (0.68, 0.32), (0.80, 0.36), (0.98, 0.22), (1.25, 0.20), (1.76, 0.085), (3.05, 0.075), (3.60, 0.11), (4.05, 0.045)], 6)
    for q in (-1, 1):
        lontana(GH, [(x + q * a, z) for a, z in ((0.05, 3.44), (0.20, 3.60), (0.36, 3.28), (0.52, 3.50), (0.55, 3.38), (0.44, 3.17), (0.30, 3.25), (0.19, 3.48))], d - 0.03, d + 0.03)
    lathe(GH, x, d, -ALZA, [(0.0, 0.42), (0.10, 0.42), (0.13, 0.36), (0.18, 0.32), (0.78, 0.30), (0.82, 0.36), (0.90, 0.38), (0.94, 0.30)], seg=8)
    lathe(GH, x, d, 0.80, [(0.0, 0.28), (0.18, 0.26), (0.22, 0.17), (0.30, 0.20), (0.42, 0.22), (0.50, 0.14), (0.62, 0.15), (0.78, 0.115), (0.90, 0.13), (0.96, 0.085), (2.20, 0.065), (2.26, 0.12), (2.34, 0.12), (2.40, 0.075), (2.58, 0.11), (2.75, 0.12), (2.90, 0.06), (3.24, 0.045)], seg=10)
    lanterna(x, 4.02, d, 0.98)
    for q in (-1, 1):
        pts = [(x + q * a, z) for a, z in ((0.05, 3.50), (0.17, 3.62), (0.27, 3.55), (0.31, 3.38), (0.39, 3.24), (0.49, 3.26), (0.52, 3.40), (0.52, 3.54))]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            tube(GH, (xa, za, d), (xb, zb, d), 0.026, seg=6)
        nastro(GH, [(x + q * a, z) for a, z in ((0.06, 3.22), (0.16, 3.16), (0.22, 3.24), (0.18, 3.32), (0.12, 3.28))], 0.03, d - 0.015, d + 0.015)
        lanterna(x + q * 0.52, 3.50, d, 0.95)


def lanterna_muro(x):
    """lanterna su mensola di ferro attaccata al muro (nel piano di lavoro del fianco)."""
    lontana(GH, rett(x - 0.03, x + 0.03, 4.24, 4.30), 0.0, 0.82)
    tube(GH, (x, 4.28, 0.0), (x, 4.28, 0.80), 0.022, seg=6)
    tube(GH, (x, 3.95, 0.02), (x, 4.24, 0.42), 0.016, seg=5)
    box(GH, x - 0.05, x + 0.05, 3.85, 4.40, 0.0, 0.03)
    lanterna(x, 4.28, 0.80, 0.90)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni: scatole semplici e invisibili; gli atri dei portali restano aperti fino al cancello."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    box(MU, -XF, XF, -0.5, 13.1, -FINE, -1.1)
    box(MU, -4.2, 4.2, -0.5, 12.8, -FINE - 1.15, -FINE)
    box(MU, -WI, WI, 5.0, 13.8, -1.1, RT)
    for a, b in ((-WI, -3.67), (-1.83, -0.92), (0.92, 1.83), (3.67, WI)):
        box(MU, a, b, -0.5, 5.0, -1.1, RT)
    for s in (-1, 1):
        box(MU, *X(s, WI, W), -0.5, 13.85, -PA, 0.05)
        box(MU, *X(s, XF - 0.3, W), -0.5, 12.8, -FINE, -FINE + PA)
        lathe(GH, s * 6.40, 1.8, -0.4, [(0.0, 0.38), (1.2, 0.36), (1.25, 0.12), (4.4, 0.10)], seg=6)
    for x0, x1, z, d0, d1 in ((-4.9, 4.9, 13.9, -19.4, -9.6), (-3.7, 3.7, 15.6, -26.2, -20.3), (-3.4, 3.4, 14.4, -7.2, -1.9)):
        box(MU, x0, x1, 12.8, z, d0, d1)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    piano = kit.P
    kit.P = lambda x, z, d: piano(x, z + ALZA, d)
    sol = scultura.collisioni_inizio()
    sol(False)
    scultura.figure(), scultura.santi()
    S = {"colonna": scultura.leggera("capitello", 1600), "lesena": scultura.leggera("capitello_lesena", 700)}
    # corpo pieno
    box(FL, -6.6, 6.6, -0.5, 5.9, -FINE + 0.3, -1.6)
    box(FL, -6.6, 6.6, 5.6, 12.6, -FINE + 0.3, RN - 0.40)
    centro_bugnato()
    avancorpi_terra()
    piano_nobile(S)
    for s in (-1, 1):
        fianco(S, s)
        lampione(s * 6.40, 1.80)
    retro()
    cornici()
    parapetti()
    tetto()
    sol(True)
    scalinata()
    sol(False)
    masse(sol)
    kit.P = piano
    ob = kit.build(ID)
    ob["lod1_min"] = 0.80
    ob["lod1_fermi"] = ",".join(m for m in (MU, FL, FU, OM, ZO, LI, AR, SC, OC, VE, BU, TT, CU, GR, SU, BA))
    ob["lod1_via"] = ",".join((LT, DE, BG, GH, LU, LE, AV, CA, C1, C2))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("nardo_tc_", 1909, {
        MU: rumore(0.006, 0.0), AV: rumore(0.025, 0.0), MO: rumore(0.025, 0.0), BG: rumore(0.085, 0.010), ZO: rumore(0.10, 0.014), LI: rumore(0.02, 0.0), AR: rumore(0.03, 0.0), CO: rumore(0.08, 0.005), SC: rumore(0.14, 0.010), FI: rumore(0.07, 0.002),
        FU: rumore(0.03, 0.0), OM: rumore(0.05, 0.0), FL: rumore(0.014, 0.0), VE: rumore(0.08, 0.0), OC: rumore(0.16, 0.0), FE: rumore(0.04, 0.0), GH: rumore(0.05, 0.0), BU: rumore(0.05, 0.0), LE: rumore(0.07, 0.0), GR: ("conci", 128, 3, 2, 0.05, 0.88, 0.10),
        TT: rumore(0.06, 0.006), CU: rumore(0.05, 0.002), BA: rumore(0.04, 0.0), SU: rumore(0.06, 0.004), C1: rumore(0.10, 0.0), C2: rumore(0.08, 0.0), CA: rumore(0.02, 0.0), LU: rumore(0.03, 0.0), DE: rumore(0.06, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
