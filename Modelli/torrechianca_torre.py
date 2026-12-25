"""
Torre Chianca, o Torre di Santo Stefano (Porto Cesareo): torre costiera quadrata del Cinquecento sulla punta bassa di Scala di Furno. Piede a scarpa e
cordone come Torre Lapillo, ma niente scalone: parapetto alto e liscio segnato da tre cordoni tondi, tre caditoie per lato alte quanto il parapetto,
porta larga a terra, finestrina e, a nord, una finestra alta mezza murata. Attorno la staccionata di legno, le panchine e il pannello.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md. Pezzi comuni con Torre Lapillo: Modelli/torri_cesareo.py.

    blender -b Modelli/torrechianca_torre.blend --python Modelli/torrechianca_torre.py [-- bozza]
    blender -b Modelli/torrechianca_torre.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme (Tools/sorgenti/torrechianca_torre/misure.json) e foto aeree. Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; la facciata è quella con la porta (a ovest): x a destra di chi la guarda (= sud), d verso chi guarda (= ovest), 0 = centro della torre.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, wedge  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torrechianca_torre"
m = tc.materiali("chianca_", {
    "PO": (0.865, 0.765, 0.615), "PE": (0.853, 0.735, 0.58), "PI": (0.875, 0.785, 0.645), "PN": (0.675, 0.58, 0.46), "PC": (0.605, 0.51, 0.40), "PR": (0.82, 0.725, 0.57),
    "MO": (0.70, 0.62, 0.48), "SC": (0.845, 0.70, 0.54), "CI": (0.78, 0.655, 0.505), "SL": (0.60, 0.51, 0.40), "LA": (0.76, 0.71, 0.61), "SE": (0.53, 0.48, 0.41),
    "BU": (0.10, 0.09, 0.08), "LE": (0.60, 0.585, 0.55), "FE": (0.27, 0.25, 0.22), "VI": (0.17, 0.21, 0.10), "VF": (0.33, 0.39, 0.17), "RO": (0.74, 0.68, 0.57),
    "CE": (0.72, 0.68, 0.60), "BI": (0.89, 0.83, 0.71), "SD": (0.735, 0.64, 0.51), "GH": (0.665, 0.575, 0.45)})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (m.SC, m.SD)       # tinte in più per la pelle dei muri

QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
H, SCARPA, ZT = 7.012, 1.062, 8.016                        # mezzo lato sopra il cordone, sporgenza del piede, cordone
Z1, Z2, Z3, ZP = 14.79, 16.11, 17.50, 16.45                # i tre cordoni del parapetto (il terzo è la cima) e il terrazzo
OP, OQ = 0.254, 0.646                                      # aggetto del parapetto e delle caditoie
T = tc.Torre(m, H, SCARPA, ZT, Z1, 1569, fondo=-1.2)
T.quanti = {m.PE: 0.05, m.PN: 0.04, m.PC: 0.04}            # muri lisci: pochi conci in fuori
esce = T.esce


# ---- muri ------------------------------------------------------------------------------------------------------------------
def ponente(x, z):
    """la facciata: crema chiara, rosata in basso e ai lati della finestrina."""
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.42, 0.55, 1.2) + 0.5 * tc.macchie(x, z, 1.2, 1.5, 0.3)
    rosa = 0.12 + 0.42 * s + 0.22 * q + max(0.0, 1.7 - z) * 0.34 + (0.10 if z < ZT else 0.0) + max(0.0, z - 13.6) * 0.18
    return m.SC if rosa > 0.80 else m.PE if rosa > 0.36 else m.PO if rosa > -0.38 else m.PI


def tramontana(x, z):
    """il lato nord, in ombra: bruno sopra il cordone, più chiaro sotto."""
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.4, 0.6, 2.2) + 0.5 * tc.macchie(x, z, 1.1, 1.6, 0.7)
    buio = (0.62 if z > ZT else 0.30) + 0.30 * s + 0.22 * q + max(0.0, 1.0 - z) * 0.3
    return m.PC if buio > 0.60 else m.PN if buio > 0.22 else m.SD


def altri(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.45, 0.6, 3.4) + 0.5 * tc.macchie(x, z, 1.3, 1.6, 1.8)
    buio = 0.08 + 0.40 * s + 0.22 * q + max(0.0, 1.4 - z) * 0.25
    return m.SC if buio > 0.72 else m.PE if buio > 0.24 else m.PO if buio > -0.40 else m.PI


PORTA, FIN, ALTA = (-2.20, -0.08, 0.0, 1.98, 0.42), (-2.76, -1.95, 9.25, 10.57, -0.42), (-0.60, 0.64, 8.16, 11.82, -0.55)
VANI = {0: [PORTA, FIN], 1: [], 2: [], 3: [ALTA]}


def torre():
    for k, f in enumerate((ponente, altri, altri, tramontana)):
        T.parete(k, f, VANI[k])
        T.fondo_lontano(k, VANI[k], m.PN if k == 3 else m.PO, m.PC if k == 3 else m.PO)
    # porta: anta di lamiera grigia nel suo telaio, architrave chiaro più largo del vano, soglia
    x0, x1, _, z1, _ = PORTA
    f = H + 0.50
    box(m.LE, x0 - 0.02, x1 + 0.02, -0.3, z1 + 0.02, f - 0.1, f)
    for a, b, p, q in ((x0, x0 + 0.17, 0.0, z1), (x1 - 0.16, x1, 0.0, z1), (x0 + 0.17, x1 - 0.16, z1 - 0.10, z1)):
        box(m.LE, a, b, p, q, f - 0.02, f + 0.035)
    for x in (x0 + 0.175, x1 - 0.165):
        box(m.BU, x - 0.006, x + 0.006, 0.03, z1 - 0.10, f - 0.02, f + 0.006)
    box(m.FE, x0 + 0.33, x0 + 0.45, 0.98, 1.02, f, f + 0.05)
    box(m.FE, x0 + 0.32, x0 + 0.37, 0.90, 1.06, f, f + 0.02)
    wedge(m.BI, -2.62, 0.30, [(H + 0.3, z1), (H + esce(z1) + 0.035, z1), (H + esce(z1 + 0.35) + 0.035, z1 + 0.35), (H + 0.3, z1 + 0.35)])
    box(m.BI, x0 - 0.05, x1 + 0.05, -0.4, 0.035, 0.42 + H, H + SCARPA + 0.10)
    # finestrina: controtelaio chiaro e vetro scuro
    x0, x1, z0, z1, _ = FIN
    for a, b, p, q in ((x0, x0 + 0.13, z0, z1), (x0 + 0.13, x1, z1 - 0.12, z1), (x1 - 0.05, x1, z0, z1 - 0.12), (x0 + 0.13, x1 - 0.05, z0, z0 + 0.06)):
        box(m.BI, a, b, p, q, H - 0.42, H - 0.10)
    box(m.PIn, x0 - 0.05, x1 + 0.05, z0 - 0.09, z0, H - 0.2, H + 0.03)
    box(m.BU, -2.42, -2.05, 10.98, 11.07, H - 0.05, H + 0.012)
    box(m.PIn, -2.46, -2.02, 11.07, 11.13, H - 0.05, H + 0.04)
    for k, h in T.quattro():
        if k == 3:                                         # la finestra alta di tramontana: sopra murata, sotto un vano più stretto
            box(m.CI, ALTA[0], ALTA[1], 10.40, 11.82, -0.5, -0.17)
            box(m.PNn, ALTA[0], -0.36, 8.16, 10.40, -0.5, -0.12)
            box(m.BU, -0.05, 0.35, 11.02, 11.10, -0.2, -0.155)
            box(m.SL, -0.36, ALTA[1], 9.22, 9.30, -0.5, -0.40)
            box(m.BI, ALTA[0] - 0.1, ALTA[1] + 0.1, 11.80, 12.02, -0.2, 0.02)
        a = -h - SCARPA - 0.05                             # zoccolo roso, più scuro
        while a < h + SCARPA:
            b = min(a + T.caso.uniform(0.7, 1.8), h + SCARPA + 0.05)
            alto = T.caso.uniform(0.18, 0.5)
            if k or not (a < -0.05 and b > -2.25):
                wedge(m.PNn if k == 3 else m.CI, a, b, [(SCARPA - 0.4, -1.2), (SCARPA + 0.20, -1.2), (esce(alto) + T.caso.uniform(0.015, 0.04), alto), (esce(alto) - 0.3, alto)])
            a = b
    corsa(m.MO, T.giro(), tc.tondo(0.02, ZT, 0.115, 6), -0.1)
    box(m.PR, -H + 0.4, H - 0.4, Z1 - 0.25, ZP - 0.03, -H + 0.4, H - 0.4)
    lastra(m.LA, [(-H + 0.5, -H + 0.5), (H - 0.5, -H + 0.5), (H - 0.5, H - 0.5), (-H + 0.5, H - 0.5)], ZP - 0.1, ZP)
    corona()
    casotto()


# ---- coronamento -----------------------------------------------------------------------------------------------------------
W = 0.653                                                  # mezza larghezza delle caditoie
CAD = {0: (-2.369, -0.025, 2.377), 1: (-2.65, -0.40, 1.80), 2: (-2.50, -0.10, 2.30), 3: (-3.624, 0.044, 3.823)}
BECC = {0: (-6.54, -5.93, -5.25, -4.50, -3.85, -1.22, 1.35, 3.45, 4.11, 4.79, 5.48, 6.18), 3: (-6.41, -5.80, -5.20, -4.62, -2.55, -1.95, -1.25, 1.22, 1.76, 2.40, 4.92, 5.73, 6.42)}


def corona():
    for k, h in T.quattro():
        cad = [(c - W, c + W) for c in CAD[k]]
        becc = BECC.get(k) or [x for x in (-6.55 + 0.655 * i for i in range(21)) if all(not a - 0.22 < x < b + 0.22 for a, b in cad)]
        e, pr = OP - (0.02 if k % 2 == 0 else 0.03), m.GH if k == 3 else m.PR      # a tramontana la pietra è più scura
        # la fascia del parapetto e i corpi delle caditoie, a tutta altezza
        orli = [-h - e] + [q for c in cad for q in c] + [h + e]
        for a, b in zip(orli[::2], orli[1::2]):
            box(pr, a, b, Z1 - 0.02, Z3, -0.62, OP)
        for a, b in cad:
            for p, q in ((a, a + 0.24), (b - 0.24, b)):
                box(pr, p, q, Z1 - 0.02, Z3, -0.02, OQ - 0.26)
            box(pr, a, b, Z1 - 0.02, Z3, OQ - 0.26, OQ)
            box(pr, a + 0.24, b - 0.24, 16.2, Z3, -0.62, OQ - 0.26)
            box(pr, a - 0.01, b + 0.01, 15.9, Z3 - 0.01, -0.62, -0.015)
            box(m.BU, a + 0.25, b - 0.25, Z1 + 0.30, 16.2, -0.05, 0.0)
            c = (a + b) / 2                                # feritoia a T
            box(m.BU, c - 0.13, c + 0.13, 15.44, 15.50, OQ - 0.02, OQ + 0.004)
            box(m.BU, c - 0.025, c + 0.025, 15.26, 15.44, OQ - 0.02, OQ + 0.004)
            for x in (a + 0.17, b - 0.17):                 # mensoloni a due lobi
                T.mensola(x, 0.165, 13.78, 14.28, 0.30, pr)
                T.mensola(x, 0.165, 14.20, Z1 - 0.06, OQ - 0.04, pr)
        for x in becc:
            T.mensola(x + T.caso.uniform(-0.015, 0.015), 0.135, 14.34, Z1 - 0.05, OP - 0.03, pr)
        # i cordoni girano attorno alle caditoie; la cima ha sopra uno strato di malta consumata
        linea = T.linea(h, OP, OQ, cad)
        for z, r, dentro in ((Z1, 0.085, -0.05), (Z2, 0.08, -0.05), (Z3, 0.085, -0.05)):
            corsa(m.MO, linea, tc.tondo(-0.02, z, r, 6), dentro)
            ball(m.MO, h + OP - 0.015, z, OP - 0.015, r + 0.004, 8)
        x = -h - OP + 0.02
        while x < h + OP - 0.05:
            y = min(x + T.caso.uniform(0.35, 0.8), h + OP - 0.02)
            box(m.MO, x, y - 0.012, Z3 - 0.02, Z3 + 0.085 + T.caso.uniform(-0.03, 0.025), -0.60, OP - 0.005)
            x = y
        for a, b in cad:
            box(m.MO, a + 0.01, b - 0.01, Z3 - 0.02, Z3 + 0.09, OP - 0.005, OQ - 0.005)
    # mensola d'angolo, di sbieco
    for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        a = H - 0.05
        v = [kit.P(s * (a + p), z, t * (a + q)) for z, r in ((14.30, 0.10), (14.44, 0.22), (14.60, 0.28), (Z1 - 0.05, 0.29)) for p, q in ((0, 0), (r, 0), (r, r), (0, r))]
        kit.add(m.PR, v, [[3, 2, 1, 0], [12, 13, 14, 15]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(3) for i in range(4)])


def casotto():
    """il riparo basso della scaletta che sbuca sul terrazzo, dalle foto aeree: muri a triangolo e tetto in pendenza."""
    x0, x1, d0, d1 = 0.7, 3.5, -5.9, -4.2
    for d in (d0, d1 - 0.22):
        prisma(m.PR, [(x0, ZP - 0.05), (x1, ZP - 0.05), (x1, ZP + 1.02), (x0, ZP + 0.25)], d, d + 0.22)
    prisma(m.LA, [(x0 - 0.06, ZP + 0.24), (x1 + 0.10, ZP + 1.05), (x1 + 0.10, ZP + 1.15), (x0 - 0.06, ZP + 0.34)], d0 - 0.05, d1 + 0.05)
    box(m.BU, x1 - 0.5, x1 - 0.45, ZP, ZP + 0.9, d0 + 0.22, d1 - 0.22)


# ---- attorno ---------------------------------------------------------------------------------------------------------------
ter = tc.terreno(ID)
RECINTO = [[(-31.0, -1.8), (-29.5, 5.6), (-22.7, 9.9), (-11.6, 17.8), (-9.0, 18.6), (-2.1, 18.5)], [(-0.3, 18.6), (5.9, 18.8), (10.8, 15.1), (16.2, 9.5), (17.5, 4.7)],
           [(17.4, 3.1), (17.7, -6.6), (8.5, -16.4), (6.1, -22.0)], [(5.4, -23.4), (3.5, -26.7)]]


def pali(p, passo=2.05):
    """i pali di un tratto di staccionata: su ogni vertice e circa ogni due metri."""
    v = []
    for (xa, da), (xb, db) in zip(p, p[1:]):
        n = max(1, round(math.hypot(xb - xa, db - da) / passo))
        v += [(xa + (xb - xa) * i / n, da + (db - da) * i / n) for i in range(n)]
    return v + [p[-1]]


def legno(a, b, r, mat=None):
    """palo tondo appena storto fra due punti (x, z, d)."""
    kit.tube(mat or m.SE, a, b, r, seg=6)


def attorno():
    caso = random.Random(12)
    for p in RECINTO:                                      # staccionata di pali a croce di Sant'Andrea
        v = [(x, ter(x, d) + caso.uniform(-0.03, 0.03), d) for x, d in pali(p)]
        for x, z, d in v:
            legno((x, z - 0.5, d), (x + caso.uniform(-0.03, 0.03), z + 0.80, d + caso.uniform(-0.03, 0.03)), 0.062)
        for (xa, za, da), (xb, zb, db) in zip(v, v[1:]):
            L = math.hypot(xb - xa, db - da)
            ux, ud = (xb - xa) / L, (db - da) / L
            nx, nd = -ud * 0.045, ux * 0.045
            legno((xa - ux * 0.09, za + 0.86, da - ud * 0.09), (xb + ux * 0.09, zb + 0.86, db + ud * 0.09), 0.06)
            legno((xa + nx, za + 0.74, da + nd), (xb + nx, zb + 0.10, db + nd), 0.045)
            legno((xa - nx, za + 0.10, da - nd), (xb - nx, zb + 0.74, db - nd), 0.045)
    # pannello coi due piedi, panchine a doghe, cubi di pietra
    for x in (1.92, 2.98):
        box(m.FE, x - 0.025, x + 0.025, -0.3, 1.88, 9.28, 9.33)
    box(m.FE, 1.92, 2.98, 1.02, 1.90, 9.30, 9.335)
    box(m.BI, 1.97, 2.93, 1.07, 1.85, 9.33, 9.345)
    for z, a, b in ((1.72, 2.05, 2.30), (1.60, 2.05, 2.30), (1.45, 2.05, 2.85), (1.38, 2.05, 2.80), (1.31, 2.05, 2.86), (1.24, 2.05, 2.55)):
        box(m.FE, a, b, z - 0.015, z + 0.015, 9.34, 9.35)
    for x0, x1, d in ((-7.65, -6.15, 11.5), (0.10, 1.60, 11.5)):       # panchine rivolte al mare aperto
        for i in range(4):
            box(m.SE, x0, x1, 0.40, 0.43, d + 0.03 + 0.11 * i, d + 0.12 + 0.11 * i)
        for i in range(3):
            box(m.SE, x0, x1, 0.52 + 0.12 * i, 0.61 + 0.12 * i, d - 0.03 - 0.025 * i, d - 0.025 * i)
        for x in (x0 + 0.18, x1 - 0.18):
            box(m.FE, x - 0.025, x + 0.025, -0.2, 0.40, d + 0.03, d + 0.07)
            box(m.FE, x - 0.025, x + 0.025, -0.2, 0.40, d + 0.39, d + 0.43)
            box(m.FE, x - 0.025, x + 0.025, 0.36, 0.40, d + 0.07, d + 0.39)
            wedge(m.FE, x - 0.025, x + 0.025, [(d - 0.045, 0.40), (d - 0.005, 0.40), (d - 0.075, 0.86), (d - 0.115, 0.86)])
    for x, d in ((-8.25, 11.4), (-0.62, 11.4)):
        box(m.BI, x - 0.25, x + 0.25, -0.3, 0.45, d - 0.25, d + 0.25)
    # erba e cespugli al piede, soprattutto a tramontana, e qualche pietra affiorante
    for i, (x, d, r, h) in enumerate(((-3.4, 8.55, 0.45, 0.42), (0.75, 8.6, 0.62, 0.50), (2.55, 8.75, 0.35, 0.50), (5.6, 8.6, 0.42, 0.38), (-8.7, 6.4, 0.75, 0.70), (-8.9, 4.4, 0.95, 0.85), (-8.75, 2.2, 0.8, 0.6),
                                      (-8.8, -0.6, 0.7, 0.75), (-8.95, -3.1, 1.0, 0.9), (-8.8, -5.8, 0.75, 0.6), (8.7, -5.0, 0.5, 0.4), (3.0, -8.7, 0.6, 0.45), (-22.0, -21.0, 1.1, 1.3))):
        tc.cespo(m, x, d, r, h, 90 + i, int(90 + 130 * r), z0=ter(x, d))
    for i, (x, d, r) in enumerate(((12.6, 13.6, 0.8), (14.2, 11.6, 0.5), (19.6, 6.5, 0.9), (20.5, 1.0, 0.7), (-14.0, 19.0, 0.6), (13.5, -14.6, 0.7))):
        tc.masso(m.RO, x, d, ter(x, d) - 0.08, r, 30 + i, 0.40)


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        tc.tronco(m.PO, H + esce(-1.0), -1.0, H, ZT)
        tc.tronco(m.PO, H, ZT, H, ZP)
        for k, h in T.quattro():
            e = OP if k % 2 == 0 else -0.62
            box(m.PR, -h - e, h + e, Z1 - 0.1, Z3 + 0.05, -0.62, OP)
            for c in CAD[k]:
                box(m.PR, c - W, c + W, Z1 - 0.1, Z3 + 0.05, OP, OQ)
        prisma(m.PR, [(0.7, ZP), (3.5, ZP), (3.5, ZP + 1.1), (0.7, ZP + 0.3)], -5.9, -4.2)
        for p in RECINTO:
            for (xa, da), (xb, db) in zip(p, p[1:]):
                L = math.hypot(xb - xa, db - da)
                nx, nd = -(db - da) / L * 0.07, (xb - xa) / L * 0.07
                za, zb = ter(xa, da), ter(xb, db)
                v = [kit.P(x, z + q, d) for q in (-0.5, 0.9) for x, z, d in ((xa + nx, za, da + nd), (xb + nx, zb, db + nd), (xb - nx, zb, db - nd), (xa - nx, za, da - nd))]
                kit.add(m.SE, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        for x0, x1 in ((-7.65, -6.15), (0.10, 1.60)):
            box(m.SE, x0, x1, -0.2, 0.45, 11.45, 11.95)
        for x in (-8.25, -0.62):
            box(m.BI, x - 0.25, x + 0.25, -0.3, 0.45, 11.15, 11.65)
        box(m.FE, 1.90, 3.0, -0.3, 1.9, 9.27, 9.36)
    tc.solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = QUADRO
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    attorno()
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_spigoli"] = 0.60, True
    ob["lod1_fermi"] = ",".join(m.MURI + (m.LA, m.BU, m.LE, m.BI, m.PR, m.GH, m.SC, m.SD))
    ob["lod1_via"] = ",".join((m.VF, m.FE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-0.45))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture("chianca_", 1569))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture(prefisso, seme):
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    conci = lambda v, fuga, macchia: ("conci", 256, 8, 4, v, fuga, macchia)             # 8 corsi in 2 metri = 25 cm
    return scultura.pietre_texture(prefisso, seme, {
        m.PO: conci(0.018, 0.965, 0.06), m.PE: conci(0.025, 0.95, 0.07), m.PI: conci(0.018, 0.975, 0.05), m.PN: conci(0.045, 0.90, 0.09), m.PC: conci(0.05, 0.90, 0.10),
        m.SC: conci(0.035, 0.93, 0.08), m.SD: conci(0.04, 0.92, 0.09), m.GH: conci(0.09, 0.82, 0.12), m.PIn: rumore(0.05, 0.004), m.PNn: conci(0.06, 0.92, 0.10), m.CI: rumore(0.10, 0.02), m.SL: rumore(0.08, 0.01),
        m.PR: conci(0.055, 0.86, 0.07), m.MO: rumore(0.15, 0.05), m.LA: ("conci", 256, 7, 4, 0.05, 0.92, 0.08), m.SE: rumore(0.13, 0.02), m.BU: rumore(0.05, 0.0),
        m.LE: rumore(0.05, 0.0), m.FE: rumore(0.06, 0.0), m.VI: rumore(0.20, 0.05), m.VF: rumore(0.18, 0.0), m.RO: rumore(0.10, 0.02), m.BI: rumore(0.05, 0.004)})


if __name__ == "__main__":
    main()
