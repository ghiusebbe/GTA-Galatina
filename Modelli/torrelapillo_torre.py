"""
Torre Lapillo, o Torre di San Tommaso (Porto Cesareo): torre costiera quadrata del 1568 sulla punta di scogli bassi. Piede a scarpa, cordone, beccatelli
e tre caditoie per lato, merli bassi e consumati, scalone su tre archi fino alla porta del primo piano. Attorno il piazzale di chianche col muretto di pietrame.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md. Pezzi comuni con Torre Chianca: Modelli/torri_cesareo.py.

    blender -b Modelli/torrelapillo_torre.blend --python Modelli/torrelapillo_torre.py [-- bozza]
    blender -b Modelli/torrelapillo_torre.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme (Tools/sorgenti/torrelapillo_torre/misure.json), rilievi e foto aeree. Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; la facciata è quella nord, con lo scalone: x a destra di chi la guarda (= ovest), d verso chi guarda (= nord), 0 = centro della torre.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from casarano_casaranello import pietrame  # noqa: E402
from galatone_crocifisso import prisma, quattro  # noqa: E402
from kit import ball, box, wedge  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torrelapillo_torre"
m = tc.materiali("lapillo_", {
    "PO": (0.83, 0.72, 0.565), "PE": (0.80, 0.685, 0.525), "PI": (0.85, 0.775, 0.655), "PN": (0.735, 0.64, 0.515), "PC": (0.62, 0.53, 0.425), "PR": (0.69, 0.60, 0.475),
    "MO": (0.67, 0.585, 0.465), "SC": (0.855, 0.735, 0.56), "CI": (0.845, 0.715, 0.52), "SL": (0.73, 0.64, 0.51), "LA": (0.80, 0.755, 0.675), "SE": (0.77, 0.625, 0.455),
    "BU": (0.10, 0.09, 0.08), "LE": (0.30, 0.17, 0.12), "FE": (0.24, 0.19, 0.16), "VI": (0.15, 0.20, 0.09), "VF": (0.27, 0.36, 0.15), "RO": (0.76, 0.67, 0.53),
    "CE": (0.62, 0.60, 0.56), "BI": (0.86, 0.80, 0.70), "SD": (0.66, 0.555, 0.425), "CO": (0.80, 0.70, 0.555), "VE": (0.34, 0.40, 0.18), "GH": (0.66, 0.56, 0.44),
    "TE": (0.60, 0.42, 0.31), "RS": (0.34, 0.13, 0.09), "RF": (0.83, 0.22, 0.17)})

QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
H, SCARPA, ZT, ZC = 7.085, 0.832, 8.09, 15.42              # mezzo lato sopra il cordone, sporgenza del piede, cordone, cornice
ZP, ZB = 15.75, 16.08                                      # terrazzo, parapetto basso fra i merli
OP, OQ = 0.255, 0.52                                       # aggetto del parapetto e delle caditoie
T = tc.Torre(m, H, SCARPA, ZT, ZC, 1568)
esce = T.esce


# ---- muri: dove la pietra è scura di licheni, chiara, consumata (dalle foto) ---------------------------------------------------
def nord(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.45, 0.6, 0.4) + 0.5 * tc.macchie(x, z, 1.3, 1.7, 2.0)
    if z > ZT:                                             # scura a sinistra e in alto, pulita sotto la cornice e a destra della porta
        buio = 0.52 - 0.075 * x + 0.30 * s + 0.20 * q - max(0.0, z - 13.9) * 0.55
    else:                                                  # le colature nere accanto allo scalone
        buio = 0.22 + 0.28 * s + 0.20 * q + max(0.0, 0.75 - abs(x - 1.7) * 0.75) * min(1.0, max(0.0, z - 3.6) / 1.5) + max(0.0, 0.5 - z) * 0.4
    return m.PC if buio > 0.72 else m.PN if buio > 0.30 else m.PE if q < 0.2 else m.PO


def altri(x, z):
    q, s = T.caso.uniform(-1, 1), tc.macchie(x, z, 0.5, 0.65, 3.1) + 0.5 * tc.macchie(x, z, 1.4, 1.8, 1.0)
    buio = 0.05 + 0.38 * s + 0.24 * q + (0.18 if z < ZT else 0.0) + max(0.0, 1.2 - z) * 0.2
    return m.PN if buio > 0.60 else m.PE if buio > 0.16 else m.PO if buio > -0.52 else m.PI


PORTA, OCCHIO, SOTTO = (-0.62, 0.62, ZT + 0.02, 11.66, -0.36), (-3.29, -2.47, 11.21, 12.03, -0.45), (4.32, 5.12, 0.0, 1.78, -0.45)
VANI = {0: [PORTA, OCCHIO, SOTTO], 1: [(-2.24, -1.60, 9.22, 10.62, -0.5)], 2: [(-2.62, -2.38, 3.6, 4.5, -0.5)], 3: [(-3.21, -2.36, 9.10, 10.42, -0.5), (0.97, 1.82, 9.10, 10.42, -0.5), (-3.12, -2.88, 3.6, 4.5, -0.5)]}


def torre():
    for k, f in enumerate((nord, altri, altri, altri)):
        T.parete(k, f, VANI[k])
        T.fondo_lontano(k, VANI[k], m.PN if k == 0 else m.PO, m.PN if k == 0 else m.PO)
    # porta del primo piano: mostra chiara, pannello con lo stemma consunto sopra il vano
    for a, b, z0, z1 in ((-0.89, -0.61, ZT + 0.1, 11.96), (0.61, 0.89, ZT + 0.1, 11.96), (-0.62, 0.62, 11.65, 11.96)):
        box(m.PIn, a, b, z0, z1, H - 0.40, H + 0.035)
    box(m.PIn, -0.94, 0.94, 11.93, 12.05, H - 0.1, H + 0.06)
    box(m.PIn, -0.61, 0.61, 10.34, 11.65, H - 0.45, H - 0.27)
    box(m.BI, -0.61, 0.61, 10.34, 10.55, H - 0.45, H - 0.24)
    tc.scudo(m.BI, 0.0, 11.08, 0.27, 0.38, H - 0.30, H - 0.215)
    prisma(m.PIn, [(-0.05, 10.75), (0.05, 10.75), (0.04, 11.38), (-0.04, 11.38)], H - 0.22, H - 0.195)
    for a, b in ((-0.62, -0.47), (0.47, 0.62)):
        box(m.PIn, a, b, ZT + 0.02, 10.34, H - 0.45, H - 0.27)
    # occhio tondo
    x0, x1, z0, z1, _ = OCCHIO
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    cerchio = [(cx + 0.335 * math.cos(2 * math.pi * i / 16), cz + 0.335 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    scultura.solido(m.PNn, [(x0 - 0.01, z0 - 0.01), (x1 + 0.01, z0 - 0.01), (x1 + 0.01, z1 + 0.01), (x0 - 0.01, z1 + 0.01)], [(cerchio, None)], H - 0.30, H + 0.004)
    # porticina a terra, a destra dello scalone
    x0, x1, z0, z1, _ = SOTTO
    box(m.LE, x0, x1, -0.05, z1 - 0.10, H + SCARPA - 0.42, H + SCARPA - 0.34)
    for i in range(1, 5):
        box(m.BU, x0 + 0.16 * i - 0.006, x0 + 0.16 * i + 0.006, 0.0, z1 - 0.12, H + SCARPA - 0.35, H + SCARPA - 0.336)
    box(m.MO, x0 - 0.12, x1 + 0.12, z1, z1 + 0.20, H + 0.3, H + esce(z1) + 0.012)
    for k, h in T.quattro():                               # davanzali e inferriate semplici sulle altre facce
        for x0, x1, z0, z1, _ in VANI[k]:
            if k and z0 > ZT:
                box(m.PIn, x0 - 0.06, x1 + 0.06, z0 - 0.12, z0, -0.05, 0.025)
        for r, (zc, sp) in enumerate(((0.0, 0.055),)):     # zoccolo rappezzato
            tratti = [(-h - SCARPA - 0.03, h + SCARPA + 0.03)] if k else [(-h - SCARPA - 0.03, -1.0), (1.0, 4.2), (5.24, h + SCARPA + 0.03)]
            for a, b in tratti:
                x = a
                while x < b - 0.05:
                    p = min(T.caso.uniform(0.9, 2.2), b - x)
                    alto = T.caso.uniform(0.22, 0.42)
                    wedge(m.PEn, x, x + p, [(SCARPA - 0.4, -0.5), (SCARPA + sp + 0.05, -0.5), (esce(alto) + sp * T.caso.uniform(0.5, 1.0), alto), (esce(alto) - 0.3, alto)])
                    x += p
    corsa(m.MO, T.giro(), tc.tondo(0.02, ZT, 0.12, 6), -0.1)
    box(m.PR, -H + 0.3, H - 0.3, ZC - 0.35, ZP - 0.03, -H + 0.3, H - 0.3)
    lastra(m.LA, [(-H + 0.6, -H + 0.6), (H - 0.6, -H + 0.6), (H - 0.6, H - 0.6), (-H + 0.6, H - 0.6)], ZP - 0.1, ZP)
    corona()
    casotto()


# ---- coronamento -----------------------------------------------------------------------------------------------------------
CAD = {0: [(-3.45, -2.32), (-0.80, 0.42), (2.17, 3.28)], 1: [(-2.62, -1.50), (-0.07, 1.10), (2.60, 3.76)], 2: [(-3.50, -2.42), (-1.20, -0.10), (1.05, 2.15)], 3: [(-2.95, -1.85), (-0.55, 0.55), (1.95, 3.05)]}
BECC = {0: (-6.66, -6.08, -5.51, -4.93, -4.38, -3.82, -1.80, -1.28, 1.05, 1.66, 3.72, 4.25, 4.81, 5.39, 6.03, 6.64),
        1: (-6.67, -6.05, -5.38, -4.78, -4.13, -3.43, -0.85, 1.55, 2.05, 4.30, 4.80, 5.32, 6.01, 6.60)}
MERLI = {0: [(-H - OP, -5.52, [16.36, 16.40, 16.38, 16.36]), (-4.20, -3.52, [16.42, 16.45]), (-2.28, -1.72, [16.42, 16.62, 16.60]), (0.50, 1.08, [16.48, 16.54]), (1.70, 2.12, [16.24, 16.62]),
             (3.30, 4.15, [16.55, 16.62, 16.60]), (5.48, H + OP, [16.58, 16.61, 16.63, 16.62])],
         1: [(-H - OP, -5.45, [16.62, 16.60, 16.58]), (-4.25, -2.95, [16.52, 16.56, 16.50]), (-1.45, -0.55, [16.30, 16.45]), (1.60, 2.35, [16.40, 16.52]), (3.90, 4.60, [16.48, 16.42]), (5.30, H + OP, [16.48, 16.55, 16.52])]}
CIMA = 16.72                                               # i corpi delle caditoie arrivano un palmo più su


def corona():
    for k, h in T.quattro():
        cad, becc = CAD[k], BECC.get(k) or [x for x in [-6.62 + 0.575 * i for i in range(24)] if x < 6.8 and all(not (a - 0.35 < x < b + 0.35) for a, b in CAD[k])]
        e = OP if k % 2 == 0 else -0.02
        wedge(m.PR, -h - e, h + e, [(-0.1, ZC - 0.17), (OP - 0.02, ZC - 0.17), (OP - 0.02, ZC + 0.03), (-0.1, ZC + 0.03)])
        corsa(m.MO, scultura.scosta(T.linea(h, OP, OQ, cad), 0.0), tc.tondo(-0.02, ZC, 0.115, 6), -0.12)
        ball(m.MO, h + OP - 0.02, ZC, OP - 0.02, 0.118, 8)
        for x in list(becc) + ([h + 0.02] if k % 2 == 0 else []):
            T.mensola(x + T.caso.uniform(-0.02, 0.02), 0.12, 15.00, ZC - 0.15, 0.20)
        for a, b in cad:
            cima = CIMA + T.caso.uniform(-0.05, 0.10)
            for c in (a + 0.13, b - 0.13):                 # mensoloni a due lobi
                T.mensola(c, 0.135, 14.46, 14.93, 0.27)
                T.mensola(c, 0.135, 14.84, ZC - 0.08, OQ - 0.03)
            T.merlo(a, b, ZC + 0.02, [cima + T.caso.uniform(-0.04, 0.03) for _ in range(3)], OQ - 0.26, OQ)
            for p, q in ((a, a + 0.26), (b - 0.26, b)):
                box(m.PR, p, q, ZC + 0.02, cima - 0.02, -0.05, OQ - 0.26)
            box(m.BU, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, 16.22, 16.52, OQ - 0.02, OQ + 0.003)      # feritoia
        di = 0.02 if k % 2 else 0.0                        # agli spigoli le facce 1 e 3 si fermano prima
        T.merlo(-h - OP + di, h + OP - di, ZC - 0.02, ZB, -0.62, OP)
        for a, b, cima in MERLI.get(k) or [(q if abs(q) > 7 else q + T.caso.uniform(-0.1, 0.1), w if abs(w) > 7 else w + T.caso.uniform(-0.1, 0.1), [c + T.caso.uniform(-0.12, 0.05) for c in cc]) for q, w, cc in MERLI[0]]:
            liberi = [(a, b)]
            for p, q in cad:                               # i merli non entrano nelle caditoie
                liberi = [t for u, v in liberi for t in ((u, min(v, p - 0.02)), (max(u, q + 0.02), v)) if t[1] - t[0] > 0.2]
            for u, v in liberi:
                T.merlo(max(u, -h - OP + di), min(v, h + OP - di), ZB - 0.05, cima, -0.60, OP - 0.004)


def casotto():
    """il casottino basso sopra la scala interna, contro il parapetto di levante: si vede solo dall'alto."""
    x0, x1, d0, d1, z = -H - 0.05, -4.40, 2.75, 5.60, 17.30
    for a, b, p, q in ((x0, x0 + 0.3, d0, d1), (x1 - 0.3, x1, d0, d1), (x0 + 0.3, x1 - 0.3, d1 - 0.3, d1)):
        box(m.PR, a, b, ZP - 0.05, z, p, q)
    box(m.PR, x0 + 0.3, x0 + 0.75, ZP - 0.05, z, d0, d0 + 0.3)
    box(m.PR, x1 - 0.75, x1 - 0.3, ZP - 0.05, z, d0, d0 + 0.3)
    box(m.PR, x0 + 0.75, x1 - 0.75, 17.12, z, d0, d0 + 0.3)
    box(m.BU, x0 + 0.3, x1 - 0.3, ZP, 17.2, d0 + 0.45, d0 + 0.5)
    lastra(m.LA, [(x0 - 0.05, d0 - 0.06), (x1 + 0.06, d0 - 0.06), (x1 + 0.06, d1 + 0.06), (x0 - 0.05, d1 + 0.06)], z, z + 0.10)


# ---- scalone ---------------------------------------------------------------------------------------------------------------
FU, IN, DA, FINE = 0.875, 0.60, 6.85, 26.82                # filo esterno e interno dei parapetti, contro la torre, in fondo
ARCHI = ((8.60, 1.25, 6.65), (13.925, 1.015, 3.70), (19.05, 1.11, 2.45))       # centro (d), raggio, imposta
CRESTA = [(DA, 9.08), (10.76, 9.08), (10.78, 8.86), (13.25, 8.92), (15.45, 7.12), (16.80, 7.10), (19.48, 4.94), (20.58, 4.93), (23.02, 2.98), (23.98, 2.98), (26.70, 1.06), (FINE, 1.02)]
RAMPE = [(8.10, 13.60, 15.75, 6.12, 10), (6.12, 17.05, 19.70, 3.96, 11), (3.96, 20.85, 23.25, 2.00, 10), (2.00, 24.20, 26.55, 0.00, 10)]      # quota, prima e ultima alzata, quota, alzate


def pancia(n, a):
    """bordo di sotto dello scalone, da d grande a d piccolo; il primo arco si appoggia alla torre."""
    q = [(a, -0.5)]
    for c, r, zi in ARCHI[::-1]:
        q += [(c + r, -0.5)] + [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))]
        if c > 9:
            q.append((c - r, -0.5))
    return q + [(DA, ARCHI[0][2])]


def gradoni(liscia=False):
    q = [(DA, RAMPE[0][0])]
    for za, da, db, zb, n in RAMPE:
        if liscia:
            q += [(da - 0.05, za), (db, zb)]
            continue
        a, p = (za - zb) / n, (db - da) / (n - 1)
        for i in range(n):
            q += [(da + p * i, za - a * i), (da + p * i, za - a * (i + 1))]
    return q + [(FINE - 0.1, 0.0)]


def alta(d):
    return next((za + (zb - za) * (d - da) / (db - da) for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:]) if da <= d <= db), 0.0)


def scala():
    n = 14
    wedge(m.SL, -IN - 0.01, IN + 0.01, gradoni() + [(FINE - 0.1, -0.5), (25.9, -0.5), (23.6, 1.3), (20.4, 3.2), (16.8, 5.5), (13.4, 7.7), (DA, 7.7)])
    wedge(m.SD, -IN - 0.02, IN + 0.02, [(DA, 7.95), (13.3, 7.95), (15.7, 5.95), (16.9, 5.95), (19.6, 3.80), (20.75, 3.80), (23.1, 1.85), (24.1, 1.85), (26.2, 0.02)] + pancia(n, 26.2))
    for za, da, db, zb, q in RAMPE:                        # cordolo consumato di ogni pedata
        a, p = (za - zb) / q, (db - da) / (q - 1)
        for i in range(q):
            box(m.CI, -IN, IN, za - a * i - 0.05, za - a * i + 0.008, da + p * i - 0.12, da + p * i + 0.022)
    caso = random.Random(3)
    F = quattro(0.0, 0.0, 0.0, 0.0)
    for k, s in ((1, -1), (3, 1)):                         # i due fianchi: x del piano = s * d
        x0, x1 = (IN, FU) if k == 1 else (-FU, -IN)
        wedge(m.SC, x0, x1, [(d, z - 0.03) for d, z in CRESTA] + pancia(n, FINE))
        kit.frame[:] = F[k][0]
        # le lastre calde del parapetto, alte mezzo metro, coi giunti
        for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:-1]):
            if db - da < 0.1:
                continue
            q = max(1, round((db - da) / 0.85))
            for i in range(q):
                a, b = da + (db - da) * i / q + 0.008, da + (db - da) * (i + 1) / q - 0.008
                h = lambda d: za + (zb - za) * (d - da) / (db - da)
                giu = 0.50 if abs(za - zb) < 0.2 else 0.52
                p = [(s * a, h(a) - giu), (s * b, h(b) - giu), (s * b, h(b)), (s * a, h(a))]
                prisma(m.CI, p, IN - 0.012, FU + caso.uniform(0.012, 0.022))
        # conci in fuori, corso per corso, più fitti in basso dove il muro è roso
        for r in range(0, 36):
            z, d = 0.25 * r + 0.01, 8.0 + 0.25 * (r % 2)
            while d < FINE - 0.4:
                lungo = caso.uniform(0.32, 0.6)
                libero = all(abs(d + lungo / 2 - c) > q + 0.62 or z > zi + q + 0.42 for c, q, zi in ARCHI)
                if libero and z + 0.86 < min(alta(d), alta(d + lungo)) and caso.random() < (0.50 if z < 2.6 else 0.26):
                    a, b = sorted((s * (d + 0.01), s * (d + lungo - 0.01)))
                    box(m.SC if caso.random() < 0.72 else m.PEn, a, b, z + 0.012, z + 0.238, FU - 0.03, FU + caso.uniform(0.010, 0.036))
                d += lungo
        for c, r, zi in ARCHI:                             # ghiere degli archi e spalle a conci
            q = 11
            for i in range(q):
                t0, t1 = math.pi * i / q, math.pi * (i + 1) / q
                if c < 9 and t1 > 2.5:
                    continue
                fuori = 0.36 + 0.05 * (i % 2)
                p = [(s * (c + w * math.cos(t)), zi + w * math.sin(t)) for w, t in ((r, t0 + 0.01), (r + fuori, t0 + 0.01), (r + fuori, t1 - 0.01), (r, t1 - 0.01))]
                prisma(m.SC, p, FU - 0.02, FU + (0.022 if i % 2 else 0.012))
            for lato in (1, -1):
                if c < 9 and lato < 0:
                    continue
                for i in range(int(zi / 0.25)):
                    w = 0.52 if i % 2 else 0.30
                    a, b = sorted((s * (c + lato * r), s * (c + lato * (r + w * caso.uniform(0.85, 1.15)))))
                    if caso.random() < 0.8:
                        box(m.SC if caso.random() < 0.7 else m.PEn, a, b, 0.25 * i + 0.008, 0.25 * i + 0.242, FU - 0.03, FU + caso.uniform(0.008, 0.030))
        kit.frame[:] = QUADRO
    porticina()


def porticina():
    """la porticina con la lunetta nel pilone, sotto il secondo arco."""
    d = ARCHI[1][0] - ARCHI[1][1]
    luna = [(0.0 + 0.40 * math.cos(math.pi * i / 10), 1.88 + 0.46 * math.sin(math.pi * i / 10)) for i in range(11)]
    prisma(m.MO, [(x * 1.18, 1.86 + (z - 1.88) * 1.15) for x, z in luna], d - 0.02, d + 0.012)
    prisma(m.BU, luna, d - 0.02, d + 0.018)
    box(m.PIn, -0.50, 0.50, 1.58, 1.86, d - 0.02, d + 0.045)
    for a, b in ((-0.46, -0.34), (0.34, 0.46)):
        box(m.PIn, a, b, -0.3, 1.58, d - 0.02, d + 0.03)
    box(m.LE, -0.34, 0.34, -0.3, 1.58, d - 0.02, d + 0.012)
    for x in (-0.17, 0.0, 0.17):
        box(m.BU, x - 0.006, x + 0.006, 0.0, 1.56, d, d + 0.016)


# ---- piazzale ----------------------------------------------------------------------------------------------------------------
CHIANCHE = [
    [(-8.7, 41.0), (-13.0, 41.0), (-13.7, 35.9), (-16.3, 35.6), (-16.2, 34.4), (-26.2, 34.3), (-26.0, 31.1), (-24.4, 30.5), (-24.5, 28.4), (-22.9, 28.0), (-20.4, 29.3), (-18.9, 29.3), (-17.9, 31.3), (-7.5, 30.8), (-5.4, 28.8), (-0.9, 28.1),
     (-0.9, 26.4), (0.9, 26.4), (0.9, 28.1), (4.6, 27.7), (3.9, 11.2), (12.8, 11.0), (13.2, 12.4), (17.5, 11.3), (17.2, 8.6), (21.2, 8.7), (21.6, 17.4), (22.1, 32.4), (20.1, 33.6), (18.9, 34.9), (12.8, 36.1), (-8.8, 36.5)],
    [(-22.9, 28.0), (-20.4, 29.3), (-20.1, 21.5), (-20.4, 11.5), (-18.2, 10.9), (-18.1, 6.6), (-18.2, -0.3), (-18.5, -6.9), (-16.3, -7.1), (-16.7, -14.6), (-16.5, -16.8), (-20.5, -17.4), (-20.5, 6.9), (-23.2, 7.3), (-23.4, 10.7), (-23.1, 15.7)],
    [(22.2, -16.5), (22.4, -9.4), (20.0, -9.3), (20.1, -14.7), (13.5, -14.2), (13.4, -15.4), (10.8, -14.7), (6.6, -14.3), (6.2, -15.4), (-16.7, -14.6), (-16.5, -16.8), (19.7, -18.5), (19.8, -17.2)],
    [(22.4, -9.4), (23.0, 8.65), (21.2, 8.7), (19.5, 8.5), (21.2, 6.2), (20.0, -9.3)]]
PRATI = [[(25.3, 38.6), (9.0, 39.2), (9.0, 36.25), (12.8, 36.05), (18.9, 34.85), (20.1, 33.55), (22.05, 32.4), (22.0, 30.9), (25.4, 30.9)],
         [(-5.4, 28.7), (-7.5, 30.7), (-17.9, 31.2), (-18.9, 29.2), (-20.3, 29.2), (-20.0, 21.5), (-20.2, 13.0), (-5.5, 14.5), (-5.8, 22.0)]]
GHIAIA = [(25.4, 30.9), (22.0, 30.9), (21.55, 17.4), (21.15, 8.75), (22.95, 8.7), (22.4, -9.4), (22.2, -16.5), (19.8, -17.2), (19.7, -18.5), (19.7, -19.2), (25.5, -19.4)]
MURETTO = [[(-7.7, 40.0), (25.5, 38.8), (25.6, -19.7), (-20.6, -18.4), (-25.8, 7.8), (-25.4, 29.8)], [(-12.7, 40.1), (-25.3, 40.3), (-25.7, 34.9)]]


def piazzale():
    for p in CHIANCHE:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
        lastra(m.LA, p if area > 0 else p[::-1], -0.35, 0.035)
    for mat, p in ((m.VE, PRATI[0]), (m.VE, PRATI[1]), (m.GH, GHIAIA)):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
        lastra(mat, p if area > 0 else p[::-1], -0.35, 0.02)
    for i, p in enumerate(MURETTO):
        tc.muretto(m, p, 1.12, 0.50, 40 + i)
        for (xa, da), (xb, db) in zip(p, p[1:]):           # da lontano basta un muretto liscio
            L = math.hypot(xb - xa, db - da)
            nx, nd = -(db - da) / L * 0.27, (xb - xa) / L * 0.27
            v = [kit.P(x, z, d) for z in (-0.2, 1.13) for x, d in ((xa + nx, da + nd), (xb + nx, db + nd), (xb - nx, db - nd), (xa - nx, da - nd))]
            scultura.lontano(m.SE, v, [[4, 5, 1, 0], [6, 7, 3, 2], [7, 6, 5, 4], [5, 6, 2, 1], [7, 4, 0, 3]])
    # pozzetto col bordo di pietra, panche, roccia che affiora nel prato, cespugli (foto aeree e foto da terra)
    for a, b, p, q in ((14.0, 16.0, 12.55, 12.80), (14.0, 16.0, 14.20, 14.45), (14.0, 14.25, 12.80, 14.20), (15.75, 16.0, 12.80, 14.20)):
        box(m.PIn, a, b, -0.3, 0.32, p, q)
    box(m.CE, 14.25, 15.75, -0.3, 0.12, 12.80, 14.20)
    for x, d, l, w in ((0.5, -13.6, 1.0, 0.26), (-19.0, 21.2, 0.26, 1.0), (-5.8, 37.4, 1.0, 0.26)):
        box(m.PIn, x - l, x + l, 0.36, 0.48, d - w, d + w)
        for s in (-0.7, 0.7):
            box(m.PIn, x - 0.12 + s * (l - 0.26), x + 0.12 + s * (l - 0.26), -0.2, 0.36, d - 0.12 + s * (w - 0.26), d + 0.12 + s * (w - 0.26))
    for x, d, r, seme in ((19.9, 34.1, 0.62, 8), (20.9, 33.5, 0.50, 9), (21.6, 33.0, 0.34, 10)):       # la roccia nell'angolo, davanti all'arbusto
        tc.masso(m.RO, x, d, 0.05, r, seme, 0.85)
    for i, (x, d) in enumerate(((21.8, 28.6), (23.2, 18.1), (23.6, 13.0), (23.6, 4.3))):
        tc.ciotola(m, x, d, 0.55, 80 + i)
    tc.masso(m.RO, -11.7, 21.9, 0.0, 0.85, 5)
    tc.masso(m.RO, -12.5, 22.6, -0.05, 0.45, 6)
    for i, (x, d, r, h, f) in enumerate(((-7.3, 24.9, 1.25, 1.35, 260), (8.95, 3.6, 0.62, 0.95, 170), (1.75, 25.2, 0.55, 0.55, 110), (19.6, 32.9, 0.75, 1.1, 170), (21.6, 37.3, 0.8, 0.9, 170), (10.2, 38.0, 1.1, 1.3, 260), (-15.8, 38.6, 1.2, 1.5, 260), (9.3, -5.2, 0.45, 0.45, 90))):
        tc.cespo(m, x, d, r, h, 60 + i, f)


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        tc.tronco(m.PO, H + esce(-0.5), -0.5, H, ZT)
        tc.tronco(m.PO, H, ZT, H, ZC)
        for k, h in T.quattro():
            e = OP if k % 2 == 0 else -0.38
            box(m.PR, -h - e, h + e, ZC - 0.1, 16.4, -0.62, OP)
        box(m.PR, -H, H, ZC - 0.1, ZP, -H, H)
        box(m.PR, -H - 0.05, -4.4, ZP, 17.4, 2.75, 5.6)
        wedge(m.SL, -IN - 0.02, IN + 0.02, gradoni(True) + pancia(6, FINE - 0.1))
        for s in (-1, 1):
            x0, x1 = sorted((s * IN, s * FU))
            wedge(m.SC, x0, x1, CRESTA + pancia(6, FINE))
        for p in MURETTO:
            for (xa, da), (xb, db) in zip(p, p[1:]):
                L = math.hypot(xb - xa, db - da)
                nx, nd = -(db - da) / L * 0.25, (xb - xa) / L * 0.25
                lastra(m.SE, [(xa + nx, da + nd), (xb + nx, db + nd), (xb - nx, db - nd), (xa - nx, da - nd)], -0.4, 1.18)
        box(m.PI, 14.0, 16.0, -0.3, 0.32, 12.55, 14.45)
        for x, d, l, w in ((0.5, -13.6, 1.0, 0.26), (-19.0, 21.2, 0.26, 1.0), (-5.8, 37.4, 1.0, 0.26)):
            box(m.PI, x - l, x + l, -0.2, 0.48, d - w, d + w)
    tc.solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = QUADRO
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    scala()
    piazzale()
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_spigoli"] = 0.60, True
    ob["lod1_fermi"] = ",".join(m.MURI + (m.LA, m.BU, m.SC, m.SD, m.SL, m.LE, m.VE, m.GH))
    ob["lod1_via"] = ",".join((m.VF, m.RF, m.FE, m.SE, m.CO))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=0.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture("lapillo_", 1568))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture(prefisso, seme):
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    conci = lambda v, fuga, macchia: ("conci", 256, 8, 4, v, fuga, macchia)             # 8 corsi in 2 metri = 25 cm
    img = scultura.pietre_texture(prefisso, seme, {
        m.PO: conci(0.045, 0.88, 0.06), m.PE: conci(0.06, 0.84, 0.075), m.PI: conci(0.04, 0.93, 0.05), m.PN: conci(0.07, 0.93, 0.09), m.PC: conci(0.10, 1.10, 0.12),
        m.POn: conci(0.055, 0.87, 0.075), m.PEn: conci(0.085, 0.80, 0.09), m.PIn: rumore(0.05, 0.004), m.PNn: conci(0.09, 0.93, 0.10),
        m.PR: conci(0.09, 0.84, 0.12), m.MO: rumore(0.14, 0.02), m.SC: conci(0.07, 0.84, 0.085), m.CI: rumore(0.075, 0.012), m.SL: rumore(0.10, 0.01),
        m.LA: ("conci", 256, 9, 4, 0.075, 0.86, 0.06), m.BU: rumore(0.05, 0.0), m.LE: rumore(0.12, 0.0), m.FE: rumore(0.06, 0.0), m.VI: rumore(0.20, 0.05), m.VF: rumore(0.18, 0.0),
        m.RO: rumore(0.10, 0.02), m.CE: rumore(0.07, 0.01), m.BI: rumore(0.05, 0.004),
        m.SD: conci(0.07, 0.84, 0.10), m.CO: rumore(0.16, 0.05), m.VE: rumore(0.12, 0.08), m.GH: rumore(0.14, 0.06), m.TE: rumore(0.06, 0.0), m.RS: rumore(0.15, 0.0), m.RF: rumore(0.15, 0.0)})
    img[m.SE] = pietrame(m.SE, 11, seme, prefisso=prefisso)
    return img


if __name__ == "__main__":
    main()
