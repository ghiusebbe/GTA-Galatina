"""
Torre dell'orologio di Noha (1861) in Piazza San Michele, com'è dopo il restauro del 2025: torretta rossa e azzurra col blasone, l'aquila di pietra
che regge il quadrante, la cella con le due campane; attaccata a sinistra la casa a due piani col balcone.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/noha_orologio.blend --python Modelli/noha_orologio.py [-- bozza]
    blender -b Modelli/noha_orologio.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme, pianta dalle ortofoto (Tools/sorgenti/noha_orologio/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x da metà di casa più torre (a destra di chi guarda), d sporgenza verso chi guarda (0 = muro della casa), z dalla piazza.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import dritto, gobba, piano, riquadro, solo_urto, spec  # noqa: E402
from galatone_crocifisso import X, dentelli, prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, corsa, curva, lastra, nastro, posa, scolpisci, solido, su_faccia  # noqa: E402

ID = "noha_orologio"
P_ = "noor_"
RO, AZ, PI, MO, ST, VD, BI, PN, TT, LE, CH, FE, BZ, QU, VE, BU = (P_ + n for n in (
    "rosso", "azzurro", "lesene", "modanature", "sculture", "verdino", "bianco", "retro", "lastrico", "persiane", "legno_chiaro", "ferro", "campane", "quadrante", "vetro", "buio"))
kit.COLORS.update({
    RO: (0.665, 0.475, 0.45), AZ: (0.60, 0.665, 0.72), PI: (0.845, 0.80, 0.705), MO: (0.80, 0.745, 0.63), ST: (0.845, 0.80, 0.69), VD: (0.80, 0.82, 0.735), BI: (0.86, 0.855, 0.83), PN: (0.74, 0.69, 0.59),
    TT: (0.70, 0.665, 0.59), LE: (0.17, 0.165, 0.18), CH: (0.37, 0.36, 0.35), FE: (0.115, 0.11, 0.115), BZ: (0.155, 0.15, 0.145), QU: (0.90, 0.915, 0.93), VE: (0.24, 0.28, 0.31), BU: (0.05, 0.045, 0.045)})
kit.TILE.update({RO: 3.0, AZ: 3.0, PI: 2.4, MO: 3.0, ST: 1.5, VD: 3.0, BI: 3.0, PN: 3.0, TT: 3.0, LE: 1.0, CH: 1.0, FE: 1.0, BZ: 1.0, QU: 1.0, VE: 1.0, BU: 1.0})
A, B_ = (-4.45, -8.0), (4.45, -8.0)                        # il punto del luogo sta 8 m dietro la facciata

FONDO = -0.05
SX, SM, DX = -4.45, 2.46, 4.45                             # spigolo della casa, attacco della torre, fianco destro
TC, TH, TD = 3.455, 0.995, 0.15                            # torre: asse, mezza larghezza, filo davanti
TR = TD - 2 * TH                                           # retro della torre
CD = TD - TH                                               # asse della torre in profondità
LAST = 10.95                                               # terrazza dietro il parapetto


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def giro(h, d0=TD):
    """le quattro facce della torre (h = mezza larghezza): linea chiusa che parte da metà dietro, percorsa vista da fuori."""
    f, r = CD + h, CD - h
    return [(TC, r), (TC - h, r), (TC - h, f), (TC + h, f), (TC + h, r), (TC, r)]


def facce(quali=range(4)):
    """porta il piano di lavoro sulle facce della torre: x = 0 in mezzo, d = 0 sull'asse della torre."""
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    ox, oy = cx + ux * TC + nx * CD, cy + uy * TC + ny * CD
    for k in quali:
        c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        kit.frame[:] = [ox, oy, ux * c + nx * s, uy * c + ny * s, nx * c - ux * s, ny * c - uy * s]
        yield k
    kit.frame[:] = base


def segno(mat, p, q, w0, w1, d):
    """tratto piatto dipinto fra due punti, largo w0 e w1 ai capi."""
    ln = math.dist(p, q)
    a, b = -(q[1] - p[1]) / ln / 2, (q[0] - p[0]) / ln / 2
    kit.add(mat, [kit.P(p[0] + a * w0, p[1] + b * w0, d), kit.P(p[0] - a * w0, p[1] - b * w0, d), kit.P(q[0] - a * w1, q[1] - b * w1, d), kit.P(q[0] + a * w1, q[1] + b * w1, d)], [[0, 1, 2, 3]])


def ferro(punti, w=0.013, n=3, d=0.0):
    """bacchetta curva della ringhiera."""
    nastro(FE, curva(punti, n) if n else punti, w, d - w * 0.45, d + w * 0.45)


def ad_arco(xc, r, z0, zs, n=12):
    return [(xc - r, z0), (xc + r, z0)] + [(xc + r * math.cos(t), zs + r * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]


# ---- sculture --------------------------------------------------------------------------------------------------------------
def sculture():
    D = {}
    # aquila: origine al centro del quadrante. Ali aperte che scendono ai lati, collo e testa in cima, zampe piumate, artigli sul cordolo
    q = [("c", (-0.02, 0.62, 0.01), (-0.045, 0.98, 0.07), 0.20, 0.115), ("b", (-0.06, 1.095, 0.09), (0.150, 0.055, 0.085)), ("c", (-0.05, 1.03, 0.14), (-0.03, 0.93, 0.18), 0.040, 0.020), ("u", (0.0, 0.0, 0.0), (0.66, 0.66, 0.12))]
    q += [("c", (l * 0.10, 0.66, 0.05), (l * 0.62, 0.56, 0.05), 0.115, 0.085) for l in (-1, 1)] + [("c", (-0.03, 0.82, 0.05), (l * 0.40, 0.52, 0.06), 0.13, 0.12) for l in (-1, 1)]
    for l in (-1, 1):
        q += [("u", (l * 0.800, 0.685, 0.10), (0.185, 0.155, 0.115)), ("u", (l * 0.80, 0.60, 0.10), (0.190, 0.085, 0.125))]
        for k, (xa, x, z) in enumerate(((0.935, 0.940, -0.86), (0.865, 0.850, -0.66), (0.795, 0.755, -0.54), (0.725, 0.665, -0.42), (0.655, 0.575, -0.32))):
            q += [("c", (l * xa, 0.58, 0.075 - 0.004 * k), (l * x, z, 0.055 - 0.004 * k), 0.046, 0.044), ("c", (l * xa, 0.10, 0.108), (l * x, z + 0.07, 0.092), 0.010, 0.010)]
        for k, (xa, x, z) in enumerate(((0.940, 0.945, 0.03), (0.870, 0.860, 0.09), (0.800, 0.775, 0.16), (0.730, 0.690, 0.22), (0.660, 0.610, 0.28))):
            q += [("c", (l * xa, 0.56, 0.125), (l * x, z, 0.115), 0.042, 0.040), ("c", (l * xa, 0.52, 0.166), (l * x, z + 0.05, 0.154), 0.009, 0.009)]
        q += [("c", (l * 0.42, -0.56, 0.04), (l * 0.53, -0.84, 0.08), 0.20, 0.185), ("c", (l * 0.50, -0.80, 0.09), (l * 0.62, -1.06, 0.08), 0.13, 0.075)]
        for r in range(5):                                                                                 # ciuffi delle cosce, a cinque giri sfalsati
            for k in range(4 + r % 2):
                x, z = 0.255 + 0.045 * r + 0.095 * k - 0.045 * (r % 2), -0.50 - 0.095 * r
                e = 0.262 - 2.2 * (x - 0.425 - 0.028 * r) ** 2
                q += [("c", (l * x, z + 0.03, e - 0.01), (l * (x + 0.03), z - 0.075, e + 0.012), 0.050, 0.020)]
        for x in (0.50, 0.64, 0.78):                                                                       # dita grosse e unghie che abbracciano il cordolo
            q += [("c", (l * 0.62, -1.04, 0.05), (l * x, -1.05, 0.17), 0.065, 0.066), ("u", (l * x, -1.075, 0.20), (0.062, 0.070, 0.062)), ("c", (l * x, -1.11, 0.235), (l * (x + 0.010), -1.19, 0.215), 0.046, 0.024)]
    for z, xs in ((0.92, (-0.12, -0.03, 0.05)), (0.80, (-0.15, -0.07, 0.02, 0.10)), (0.68, (-0.24, -0.13, 0.13, 0.23)), (0.62, (-0.42, -0.33, 0.33, 0.42))):      # piume del collo e delle spalle
        q += [("c", (x, z + 0.05, 0.165 + 0.03 * (0.9 - z)), (x * 1.18, z - 0.065, 0.175 + 0.03 * (0.9 - z)), 0.032, 0.013) for x in xs]
    D["aquila"] = scolpisci("noha_aquila5", q, 0.0115, 7000, 1)
    q = [("c", (x, 0.12, 0.0), (x + e, -0.10, 0.0), 0.022, 0.012) for x, e in ((-0.10, -0.03), (-0.03, -0.06), (0.03, 0.05), (0.09, 0.02))] + [("c", (-0.12, 0.02, 0.0), (0.10, 0.09, 0.0), 0.018, 0.014)]
    D["coda"] = scolpisci("noha_coda1", q, 0.0095, 260, 1)
    # stemma Congedo: scudo col pino, le tre stelle e il toro, corona in cima (origine al centro dello scudo)
    q = [("u", (x, 0.30 + 0.02 * (abs(x) < 0.05), 0.06), (0.050, 0.055, 0.045)) for x in (-0.13, -0.045, 0.045, 0.13)] + [("c", (-0.16, 0.235, 0.05), (0.16, 0.235, 0.05), 0.030, 0.030)]
    q += [("c", (0, -0.03, 0.055), (0, 0.06, 0.06), 0.016, 0.014), ("u", (0, 0.095, 0.055), (0.068, 0.042, 0.026)), ("u", (0, -0.095, 0.055), (0.090, 0.040, 0.028)), ("c", (0.075, -0.080, 0.055), (0.125, -0.045, 0.055), 0.024, 0.020)]
    q += [("c", (x, -0.11, 0.055), (x * 0.9, -0.165, 0.05), 0.014, 0.012) for x in (-0.065, -0.02, 0.025, 0.065)] + [("u", (x, z, 0.055), (0.024, 0.024, 0.018)) for x, z in ((-0.14, 0.06), (0.14, 0.06), (-0.08, 0.145), (0.08, 0.145))]
    q += [("b", (0, 0.05, 0.022), (0.20, 0.14, 0.022)), ("c", (0, -0.02, 0.022), (0, -0.19, 0.022), 0.14, 0.05)]
    D["stemma"] = scolpisci("noha_stemma2", q, 0.0078, 1100, 1)
    return D


# ---- casa ---------------------------------------------------------------------------------------------------------------------
PORTA, FINESTRA = (-1.92, 0.66), (0.59, 0.66)              # aperture ad arco del pianterreno: asse e mezza luce


def casa():
    zt, zs = 4.10, 2.35
    solido(VD, rett(SX, SM + 0.1, FONDO, zt), [(ad_arco(PORTA[0], PORTA[1], FONDO, zs), None), (ad_arco(FINESTRA[0], FINESTRA[1], 0.85, zs), None)], -0.45, 0.0)
    for xc, r in (PORTA, FINESTRA):
        n = 12
        dentro = [(xc + r, FONDO if xc < 0 else 0.85)] + [(xc + r * math.cos(t), zs + r * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))] + [(xc - r, FONDO if xc < 0 else 0.85)]
        R = r + 0.19
        fuori = [(xc + R, dentro[0][1])] + [(xc + R * math.cos(t), zs + R * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))] + [(xc - R, dentro[0][1])]
        for i in range(len(dentro) - 1):                   # mostra a due fasce
            for t0, t1, e in ((0.0, 0.62, 0.03), (0.62, 1.0, 0.05)):
                m = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                prisma(VD if e < 0.04 else MO, [m(dentro[i], fuori[i], t0), m(dentro[i], fuori[i], t1), m(dentro[i + 1], fuori[i + 1], t1), m(dentro[i + 1], fuori[i + 1], t0)][::1], -0.02, e)
        prisma(MO, [(xc - 0.07, zs + r - 0.02), (xc + 0.07, zs + r - 0.02), (xc + 0.10, zs + r + 0.33), (xc - 0.10, zs + r + 0.33)], -0.02, 0.075)
    # portone a due battenti con la lunetta di vetro
    xc, r = PORTA
    box(LE, xc - r - 0.02, xc + r + 0.02, FONDO, zs, -0.36, -0.28)
    for s in (-1, 1):
        riquadro(LE, xc + (0.06 if s > 0 else -r + 0.05), xc + (r - 0.05 if s > 0 else -0.06), 0.18, 0.95, -0.28, 0.05, 0.03)
        box(VE, xc + (0.10 if s > 0 else -r + 0.09), xc + (r - 0.09 if s > 0 else -0.10), 1.12, 2.18, -0.30, -0.268)
    box(CH, xc - r - 0.01, xc + r + 0.01, zs - 0.05, zs + 0.05, -0.36, -0.22)
    prisma(VE, ad_arco(xc, r + 0.02, zs, zs, 10), -0.40, -0.33)
    # finestra con l'inferriata a ventaglio
    xc, r = FINESTRA
    prisma(VE, ad_arco(xc, r + 0.02, 0.83, zs, 10), -0.42, -0.34)
    box(CH, xc - r - 0.01, xc + r + 0.01, zs - 0.05, zs + 0.06, -0.36, -0.10)
    box(MO, xc - r - 0.22, xc + r + 0.22, 0.74, 0.86, -0.42, 0.09)
    box(CH, xc - 0.025, xc + 0.025, 0.86, zs + r, -0.36, -0.30)
    for k in range(9):
        x = xc - r + 2 * r * (k + 0.5) / 9
        box(FE, x - 0.010, x + 0.010, 0.86, zs, -0.115, -0.095)
        t = math.pi * (k + 0.5) / 9
        segno(FE, (xc + 0.12 * math.cos(t), zs + 0.05 + 0.12 * math.sin(t)), (xc + r * math.cos(t), zs + r * math.sin(t)), 0.022, 0.022, -0.10)
    for z in (1.35, 1.85):
        box(FE, xc - r, xc + r, z - 0.012, z + 0.012, -0.12, -0.09)
    for q in (0.36, 0.52):
        ferro([(xc + q * math.cos(t), zs + 0.03 + q * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))], 0.022, 0, -0.10)
    # piano nobile: fondo rosso, lesene e fregio di pietra
    solido(RO, rett(SX, SM + 0.1, zt, LAST), [(rett(-1.55, -0.24, 4.20, 7.78), None)], -0.45, 0.0)
    for x0, x1 in ((-4.01, -3.35), (1.35, 2.00)):
        box(PI, x0, x1, 4.20, 9.50, -0.05, 0.05)
    box(PI, -4.01, 2.00, 9.48, 10.02, -0.05, 0.05)
    box(PI, -3.36, -1.70, 4.20, 4.65, -0.05, 0.03)
    box(PI, -0.10, 1.36, 4.20, 4.65, -0.05, 0.03)
    corn = [(-4.05, -0.05), (-4.05, 0.05), (2.04, 0.05), (2.04, -0.05)]
    corsa(MO, corn, [(0.0, 9.97), (0.03, 9.99), (0.03, 10.03), (0.0, 10.04)], -0.1)
    for a in range(58):
        x = -4.03 + (6.05 - 0.055) * a / 57
        box(MO, x, x + 0.055, 10.03, 10.125, 0.0, 0.10)
    corsa(MO, corn, [(0.05, 10.12), (0.11, 10.13), (0.13, 10.18), (0.20, 10.215), (0.27, 10.23), (0.28, 10.29), (0.32, 10.33), (0.33, 10.36), (-0.1, 10.39)], -0.14)
    # parapetto rosso con la cimasa
    box(RO, SX, SM, LAST - 0.05, 11.30, -0.30, 0.0)
    corsa(MO, [(SX, -4.2), (SX, 0.0), (SM, 0.0)], [(0.0, 11.27), (0.045, 11.30), (0.045, 11.40), (0.0, 11.42)], -0.32)
    box(RO, SX, SX + 0.30, LAST - 0.05, 11.30, -4.2, -0.28)
    box(RO, SX, DX, LAST - 0.05, 11.20, -4.5, -4.2)
    box(RO, DX - 0.30, DX, LAST - 0.05, 11.20, -4.25, TR + 0.05)
    lastra(TT, [(SX + 0.1, -4.3), (SX + 0.1, -0.2), (DX - 0.1, -0.2), (DX - 0.1, -4.3)][::-1], LAST - 0.15, LAST)
    # fianchi e corpi dietro
    box(RO, SX, SX + 0.4, FONDO, LAST, -4.5, -0.4)
    box(RO, DX - 0.4, DX, FONDO, LAST, -4.5, TR + 0.05)
    box(PN, SX + 0.10, DX, FONDO, 10.25, -7.7, -4.5)
    box(PN, -3.75, 2.75, FONDO, 9.85, -15.2, -7.7)
    lastra(TT, [(SX + 0.4, -7.5), (SX + 0.4, -4.55), (DX - 0.3, -4.55), (DX - 0.3, -7.5)][::-1], 10.2, 10.30)
    lastra(TT, [(-3.45, -14.9), (-3.45, -7.75), (2.45, -7.75), (2.45, -14.9)][::-1], 9.8, 9.90)
    # fari sul parapetto
    for x in (-3.86, 1.22):
        box(FE, x - 0.18, x + 0.18, 11.56, 11.90, -0.24, -0.04)
        box(QU, x - 0.14, x + 0.14, 11.60, 11.86, -0.05, -0.03)
        box(FE, x - 0.03, x + 0.03, 11.40, 11.60, -0.18, -0.12)


def finestra_grande():
    a, b = -1.55, -0.24
    c = (a + b) / 2
    box(BU, a - 0.05, b + 0.05, 4.2, 7.85, -0.60, -0.36)
    for s in (-1, 1):                                      # persiane scolorite dal sole in alto
        x0, x1 = (c + 0.03, b - 0.05) if s > 0 else (a + 0.05, c - 0.03)
        box(LE, x0 - 0.015, x1 + 0.015, 4.22, 7.64, -0.36, -0.28)
        for z0, z1, m in ((7.02, 7.52, CH), (6.66, 6.86, LE), (5.72, 6.56, LE), (5.42, 5.60, LE), (4.42, 5.30, LE)):
            riquadro(m, x0 + 0.05, x1 - 0.05, z0, z1, -0.28, 0.05, 0.03)
            if m == CH:
                box(CH, x0 + 0.09, x1 - 0.09, z0 + 0.04, z1 - 0.04, -0.29, -0.272)
    box(LE, a, b, 7.62, 7.80, -0.38, -0.24)
    box(LE, c - 0.035, c + 0.035, 4.22, 7.64, -0.30, -0.24)
    # mostra a tre fasce, fregio e cappello
    for x0, x1, e in ((0.0, 0.13, 0.055), (0.13, 0.22, 0.075), (0.22, 0.30, 0.10)):
        box(MO, a - x1, a - x0, 4.20, 8.07, -0.36 if x0 == 0 else -0.05, e)
        box(MO, b + x0, b + x1, 4.20, 8.07, -0.36 if x0 == 0 else -0.05, e)
        box(MO, a - x1 + 0.001, b + x1 - 0.001, 7.78 + x0, 7.78 + x1, -0.36 if x0 == 0 else -0.05, e - 0.001)
    box(PI, a - 0.26, b + 0.26, 8.05, 8.54, -0.05, 0.05)
    corsa(MO, [(a - 0.27, -0.05), (a - 0.27, 0.05), (b + 0.27, 0.05), (b + 0.27, -0.05)], [(0.0, 8.48), (0.04, 8.50), (0.05, 8.55), (0.13, 8.60), (0.16, 8.65), (0.24, 8.70), (0.26, 8.76), (-0.05, 8.79)], -0.1)


# ---- balcone -------------------------------------------------------------------------------------------------------------------
def lira(x, z0, z1):
    """disegno a cuore rovescio e ogiva fra due ventagli della ringhiera."""
    h = z1 - z0
    box(FE, x - 0.007, x + 0.007, z0, z1, -0.007, 0.007)
    for s in (-1, 1):
        p = lambda *q: [(x + s * a, z0 + b * h) for a, b in q]
        ferro(p((0.0, 0.62), (0.13, 0.55), (0.24, 0.36), (0.255, 0.16), (0.17, 0.04), (0.05, 0.05), (0.0, 0.13)))
        ferro(p((0.0, 0.42), (0.07, 0.33), (0.13, 0.20), (0.15, 0.13), (0.09, 0.15)))
        ferro(p((0.0, 0.54), (0.042, 0.49), (0.0, 0.43)), n=2)


def ventaglio(x, z0, z1, lati=(-1, 1)):
    h = z1 - z0
    box(FE, x - 0.012, x + 0.012, z0, z1, -0.012, 0.012)
    for s in lati:
        p = lambda *q: [(x + s * a, z0 + b * h) for a, b in q]
        ferro(p((0.0, 0.03), (0.05, 0.35), (0.15, 0.62), (0.32, 0.82), (0.17, 0.83), (0.26, 0.99)))
        ferro(p((0.01, 0.06), (0.09, 0.32), (0.24, 0.55), (0.43, 0.65)))


def ringhiera(x0, x1, n, z0, z1):
    passo = (x1 - x0) / n
    box(FE, x0 - 0.01, x1 + 0.01, z1 - 0.012, z1 + 0.012, -0.022, 0.022)
    box(FE, x0, x1, z0 - 0.010, z0 + 0.010, -0.014, 0.014)
    for k in range(n):
        lira(x0 + passo * (k + 0.5), z0, z1)
    for k in range(n + 1):
        ventaglio(x0 + passo * k, z0, z1, ((1,) if k == 0 else (-1,) if k == n else (-1, 1)))


def balcone():
    x0, x1, e = -3.22, 1.70, 1.06
    pl = [(x0 + 0.08, 0.0), (x0 + 0.08, e - 0.08), (x1 - 0.08, e - 0.08), (x1 - 0.08, 0.0)]
    corsa(PI, pl, [(0.0, 4.02), (0.03, 4.04), (0.05, 4.09), (0.08, 4.11), (0.08, 4.20), (0.06, 4.215)], -0.3)
    box(PI, x0 + 0.3, x1 - 0.3, 4.03, 4.21, -0.02, e - 0.3)
    # guscia sotto la lastra
    prof = [(3.34, 0.0), (3.38, 0.05), (3.46, 0.07), (3.60, 0.17), (3.76, 0.36), (3.90, 0.62), (3.99, 0.86), (4.03, 0.90)]
    v = []
    for z, d in prof:
        v += [kit.P(x0 + 0.10, z, d), kit.P(x1 - 0.10, z, d)]
    n = len(prof)
    v += [kit.P(x0 + 0.10, 4.03, -0.02), kit.P(x1 - 0.10, 4.03, -0.02), kit.P(x0 + 0.10, 3.34, -0.02), kit.P(x1 - 0.10, 3.34, -0.02)]
    m = n + 2
    kit.add(MO, v, [[2 * i, 2 * i + 1, 2 * ((i + 1) % m) + 1, 2 * ((i + 1) % m)] for i in range(m)] + [[2 * i for i in range(m)], [2 * i + 1 for i in range(m)][::-1]])
    # marcapiano ai lati
    for a, b in ((SX, x0 + 0.08), (x1 - 0.08, SM)):
        corsa(PI, [(a, 0.0), (b, 0.0)], [(0.0, 3.92), (0.05, 3.95), (0.05, 4.00), (0.10, 4.04), (0.10, 4.13), (0.0, 4.19)], -0.05)
    z0, z1, xa, xb, f = 4.27, 5.32, x0 + 0.06, x1 - 0.10, 1.00
    prima = piano(f)
    ringhiera(xa, xb, 5, z0, z1)
    for x in (xa, xb):
        ball(FE, x, z1 + 0.05, 0.0, 0.035, 6)
    lontana(FE, rett(xa, xb, z1 - 0.03, z1 + 0.02), -0.02, 0.02)
    kit.frame[:] = prima
    for p, q in (((xa, 0.0), (xa, f)), ((xb, f), (xb, 0.0))):
        w, base = su_faccia(p, q)
        ringhiera(-w, w, 1, z0, z1)
        lontana(FE, rett(-w, w, z1 - 0.03, z1 + 0.02), -0.02, 0.02)
        kit.frame[:] = base


# ---- torre ---------------------------------------------------------------------------------------------------------------------
def torre(D):
    a, b = TC - TH, TC + TH
    solido(RO, rett(a, b, FONDO, 7.70), [(rett(2.83, 4.11, 1.05, 7.38), None)], TD - 0.40, TD)
    box(AZ, 2.80, 4.14, 1.0, 7.42, TD - 0.3, TD - 0.075)
    box(RO, a, b, FONDO, 7.70, TR, TD - 0.28)
    corsa(MO, [(a, -0.02), (a, TD), (b, TD), (b, TR)], [(0.045, FONDO), (0.045, 0.52), (0.0, 0.57)], -0.1)
    g = lambda h, pr, m, die=-0.3: corsa(m, giro(h), pr, die)
    g(TH, [(0.0, 7.62), (0.03, 7.66), (0.09, 7.71), (0.115, 7.76), (0.115, 7.795), (0.0, 7.82)], MO)
    g(TH, [(0.0, 7.80), (0.0, 8.20)], PI)
    g(TH, [(0.0, 8.13), (0.03, 8.15), (0.04, 8.20), (0.10, 8.25), (0.13, 8.30), (0.21, 8.335), (0.235, 8.41), (0.235, 8.44), (0.0, 8.47)], MO)
    g(TH, [(0.0, 8.42), (0.0, 8.93)], RO)
    g(TH, [(0.0, 8.93), (0.0, 11.40)], AZ)
    g(TH, [(0.0, 11.40), (0.015, 11.40), (0.015, 11.76)], RO)
    g(TH, [(0.0, 11.68), (0.04, 11.71), (0.05, 11.77), (0.13, 11.83), (0.15, 11.88), (0.235, 11.93), (0.27, 12.0), (0.27, 12.05), (0.0, 12.09)], MO)
    lastra(MO, [(TC - 0.98, CD - 0.98), (TC - 0.98, CD + 0.98), (TC + 0.98, CD + 0.98), (TC + 0.98, CD - 0.98)][::-1], 12.02, 12.12)
    # quadrante retto dall'aquila
    zc = 10.06
    posa(ST, D["aquila"], TC, zc, TD, 1.0)
    f = TD + 0.24
    tondo = lambda r, n=32: [(TC + r * math.cos(t), zc + r * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))]
    anello(ST, tondo(0.53), tondo(0.585), [(0, TD), (0, f + 0.015), (0.5, f + 0.035), (1, f - 0.01), (1, TD)])
    anello(FE, tondo(0.488), tondo(0.535), [(0, f - 0.06), (0, f + 0.012), (1, f + 0.022), (1, f - 0.06)])
    prisma(QU, tondo(0.49), TD, f - 0.012)
    prisma(FE, tondo(0.035, 8), f - 0.02, f + 0.045)
    pol = lambda t, r, s=0.0: (TC + r * math.sin(t) + s * math.cos(t), zc + r * math.cos(t) - s * math.sin(t))
    ROMANI = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    e = f - 0.008
    for k, n in enumerate(ROMANI):
        t = math.pi / 6 * k
        lar = {"I": 0.038, "V": 0.072, "X": 0.072}
        x = -sum(lar[c] for c in n) / 2
        for c in n:                                        # numeri col piede verso il centro
            m, h = x + lar[c] / 2, lar[c] / 2 - 0.008
            if c == "I":
                segno(FE, pol(t, 0.292, m), pol(t, 0.418, m), 0.026, 0.026, e)
            elif c == "V":
                segno(FE, pol(t, 0.292, m), pol(t, 0.418, m - h), 0.026, 0.030, e)
                segno(FE, pol(t, 0.292, m), pol(t, 0.418, m + h), 0.012, 0.012, e)
            else:
                segno(FE, pol(t, 0.292, m + h), pol(t, 0.418, m - h), 0.028, 0.028, e)
                segno(FE, pol(t, 0.292, m - h), pol(t, 0.418, m + h), 0.012, 0.012, e)
            x += lar[c]
    for k in range(60):
        t = math.pi / 30 * k
        segno(FE, pol(t, 0.425), pol(t, 0.448), 0.012 if k % 5 == 0 else 0.006, 0.012 if k % 5 == 0 else 0.006, e)
    for ora, lung, w in ((1 + 10 / 60, 0.36, 0.050), (2.0, 0.42, 0.036)):      # l'una e dieci, come nella foto del 2025
        t = math.pi / 6 * ora
        segno(FE, pol(t, -0.09), pol(t, lung * 0.75), w * 0.7, w, f + 0.03)
        segno(FE, pol(t, lung * 0.75), pol(t, lung), w * 1.3, 0.004, f + 0.03)
    lontana(QU, tondo(0.47, 10), TD, f)
    gobba(ST, [(TC + x, zc + z) for x, z in ((-0.85, -0.80), (-0.35, -1.20), (0.35, -1.20), (0.85, -0.80), (0.88, 0.70), (0.55, 0.80), (0.15, 0.60), (0.12, 1.08), (-0.12, 1.08), (-0.15, 0.60), (-0.55, 0.80), (-0.88, 0.70))], TD, TD + 0.12, 0.6)
    # stemma e lapide
    scudo = [(-0.19, 0.205), (-0.10, 0.180), (0.0, 0.205), (0.10, 0.180), (0.19, 0.205), (0.27, 0.235), (0.255, 0.06), (0.22, -0.09), (0.13, -0.20), (0.0, -0.285), (-0.13, -0.20), (-0.22, -0.09), (-0.255, 0.06), (-0.27, 0.235)]
    sc = lambda k: [(3.47 + x * k, 4.24 + z * k) for x, z in scudo][::-1]
    anello(ST, sc(0.86), sc(1.0), [(0, TD - 0.09), (0, TD - 0.01), (0.4, TD + 0.03), (1, TD), (1, TD - 0.09)])
    prisma(ST, sc(0.90), TD - 0.09, TD - 0.035)
    posa(ST, D["stemma"], 3.47, 4.24, TD - 0.055, 1.0)
    posa(RO, D["coda"], 3.44, 8.70, TD - 0.005, 1.15)
    prisma(PI, [(3.17, 9.45), (3.73, 9.45), (3.84, 9.05), (3.88, 8.92), (3.02, 8.92), (3.06, 9.05)], TD - 0.02, TD + 0.085)
    gobba(ST, [(3.22, 4.42), (3.24, 4.10), (3.47, 3.97), (3.70, 4.10), (3.72, 4.42), (3.47, 4.52)], TD - 0.07, TD + 0.05, 0.6)
    box(PI, 2.98, 3.98, 1.72, 2.71, TD - 0.12, TD - 0.030)
    riquadro(PI, 2.96, 4.00, 1.70, 2.73, TD - 0.032, 0.05, 0.03)
    for k, (tx, h) in enumerate((("NOHA", 0.095), ("FRAZIONE DEL COMUNE DI GALATINA", 0.048), ("CIRCONDARIO DI GALATINA", 0.048), ("COLLEGIO ELETTORALE DI MAGLIE", 0.048), ("DISTRETTO DI LECCE", 0.048), ("PROVINCIA DI TERRA D'OTRANTO", 0.048), ("1861", 0.075))):
        kit.inscription(tx, 3.06, 3.90, (2.58, 2.44, 2.33, 2.22, 2.11, 2.00, 1.85)[k], h, TD - 0.026, FE, 2)
    cella()


def tetto_cella(h):
    """volta della cella: gli archivolti delle quattro facce salgono sopra le spalle."""
    def arco_(t):
        t = abs(t)
        return 14.36 + math.sqrt(max(0, 0.65 ** 2 - t * t)) if t < 0.53 else 14.735 - (t - 0.53) * 0.16
    q = [-h, -0.72, -0.53, -0.36, -0.18, 0.0, 0.18, 0.36, 0.53, 0.72, h]
    n = len(q)
    v = [kit.P(x, max(arco_(x), arco_(d)) + 0.50 * (1 - (x / h) ** 2) * (1 - (d / h) ** 2), d) for d in q for x in q]
    f = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(n - 1) for i in range(n - 1)]
    kit.add(MO, v, f)


def cella():
    h, s, r = 0.945, 0.40, 0.40
    zi = 14.36
    for k in facce():
        # arco della faccia, dall'imposta al tetto
        n = 10
        su = [(x, 14.36 + math.sqrt(max(0, 0.65 ** 2 - x * x)) if abs(x) < 0.53 else 14.735 - (abs(x) - 0.53) * 0.16) for x in (h, 0.72, 0.53, 0.36, 0.18, 0.0, -0.18, -0.36, -0.53, -0.72, -h)]
        solido(PI, [(-h, zi - 0.05), (h, zi - 0.05)] + su, [([(-r, zi - 0.1)] + [(r, zi - 0.1)] + [(r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))], None)], h - 0.30, h)
        for a0, a1, e in ((r, 0.50, 0.03), (0.50, 0.60, 0.055)):
            est, inn = ([(q * math.cos(t), zi + q * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))] for q in (a1, a0))
            for i in range(n):
                prisma(MO, [inn[i], est[i], est[i + 1], inn[i + 1]], h - 0.05, h + e)
    kf = next(facce([0]))
    lastra(MO, [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)], 12.08, 12.40)
    for i in (-1, 1):
        for j in (-1, 1):
            x, d, w = i * (h + s) / 2, j * (h + s) / 2, (h - s) / 2
            box(PI, x - w, x + w, 12.38, 13.96, d - w, d + w)
            corsa(MO, [(x, d - w), (x - w, d - w), (x - w, d + w), (x + w, d + w), (x + w, d - w), (x, d - w)], [(0.0, 13.90), (0.012, 13.95), (0.03, 14.02), (0.03, 14.08), (0.05, 14.16), (0.065, 14.27), (0.065, 14.33), (0.0, 14.36)], -0.15)
            box(PI, x - w + 0.01, x + w - 0.01, 13.9, 14.40, d - w + 0.01, d + w - 0.01)
    tetto_cella(h)
    lathe(MO, 0.0, 0.0, 15.48, [(0.0, 0.13), (0.10, 0.14), (0.19, 0.12), (0.25, 0.06), (0.27, 0.02)], seg=10)
    # banderuola di ferro
    tube(FE, (0, 15.78, 0), (0, 17.48, 0), 0.014, seg=5)
    ball(FE, 0, 17.38, 0, 0.055, 6)
    ball(FE, 0, 17.50, 0, 0.03, 5)
    prisma(FE, [(-0.03, 16.86), (-0.03, 17.10), (-0.15, 17.24), (-0.27, 17.34), (-0.24, 17.18), (-0.13, 17.02)], -0.008, 0.008)
    lontana(FE, rett(-0.02, 0.02, 15.78, 17.48), -0.02, 0.02)
    # due campane una sopra l'altra, sul telaio di ferro
    for z, R in ((13.98, 0.21), (13.02, 0.25)):
        k = R / 0.25
        lathe(BZ, 0.0, 0.0, z, [(0.0, R), (0.03 * k, R * 1.02), (0.09 * k, R * 0.80), (0.22 * k, R * 0.60), (0.40 * k, R * 0.50), (0.50 * k, R * 0.40), (0.56 * k, R * 0.14)], seg=12)
        lontana(BZ, [(-R, z), (R, z), (R * 0.5, z + 0.5 * k), (-R * 0.5, z + 0.5 * k)], -R * 0.7, R * 0.7)
    box(FE, -0.022, 0.022, 12.38, 14.70, -0.022, 0.022)
    for z in (13.84, 14.66):
        box(FE, -0.62, 0.02, z - 0.03, z + 0.03, -0.03, 0.03)
    for z in (13.20, 14.12):                               # martelli
        box(FE, -0.42, -0.30, z, z + 0.14, -0.05, 0.05)
    kit.frame[:] = BASE


# ---- casetta bianca a destra -----------------------------------------------------------------------------------------------------
def casetta():
    a, b = DX - 0.02, 6.14
    box(BI, a, b, FONDO, 5.10, -7.7, 0.0)
    corsa(BI, [(a, 0.0), (b, 0.0)], [(0.0, 4.16), (0.05, 4.20), (0.06, 4.28), (0.14, 4.36), (0.16, 4.46), (0.16, 4.50), (0.0, 4.55)], -0.05)
    corsa(TT, [(a, 0.0), (b, 0.0)], [(0.0, 5.07), (0.03, 5.09), (0.03, 5.15), (-0.2, 5.17)], -0.2)
    lastra(TT, [(a, -7.6), (a, -0.15), (b, -0.15), (b, -7.6)][::-1], 5.05, 5.115)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(RO, SX, SM, FONDO, 11.42, -4.5, 0.05)
        box(RO, SM, DX, FONDO, 11.2, -4.5, TR)
        box(RO, SM, DX, FONDO, 12.1, TR, TD)
        box(MO, TC - 1.24, TC + 1.24, 8.2, 8.45, TR - 0.24, TD + 0.24)
        box(MO, TC - 0.94, TC + 0.94, 12.1, 15.0, CD - 0.94, CD + 0.94)
        box(PN, SX + 0.1, DX, FONDO, 10.25, -7.7, -4.5)
        box(PN, -3.75, 2.75, FONDO, 9.85, -15.2, -7.7)
        box(BI, DX, 6.14, FONDO, 5.15, -7.7, 0.0)
        box(PI, -3.22, 1.70, 3.9, 4.21, 0.0, 1.06)
        box(PI, -3.16, 1.60, 4.21, 5.32, 0.95, 1.02)
    solo_urto(f)


BASE = None


def main():
    global BASE
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    BASE = kit.frame[:]
    sol = scultura.collisioni_inizio()
    sol(False)
    D = sculture()
    casa()
    finestra_grande()
    balcone()
    torre(D)
    casetta()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.50
    ob["lod1_fermi"] = ",".join((RO, AZ, PI, VD, BI, PN, TT, VE, BU))
    ob["lod1_via"] = ",".join((ST, FE, BZ, QU))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("noha_or_", 1861, {
        RO: rumore(0.07, 0.0), AZ: rumore(0.06, 0.0), PI: ("conci", 128, 6, 3, 0.045, 0.90, 0.06), MO: rumore(0.07, 0.0), ST: rumore(0.07, 0.0), VD: rumore(0.05, 0.0), BI: rumore(0.05, 0.0),
        PN: ("conci", 256, 11, 6, 0.060, 0.89, 0.07), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), LE: rumore(0.16, 0.0), CH: rumore(0.16, 0.02), FE: rumore(0.06, 0.0), BZ: rumore(0.08, 0.0), QU: rumore(0.02, 0.0), VE: rumore(0.10, 0.0), BU: rumore(0.05, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
