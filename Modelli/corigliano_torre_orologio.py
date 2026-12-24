"""
Torre dell'Orologio di Corigliano d'Otranto, all'angolo fra piazza San Nicola e via Dante: tre ordini di lesene, la lapide di D.O.M., il quadrante
bianco con le quattro testine alate, lo stemma coronato e il cartiglio sul fianco, il vecchio quadrante dipinto, il campanile a vela con le due campane.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/corigliano_torre_orologio.blend --python Modelli/corigliano_torre_orologio.py [-- bozza]
    blender -b Modelli/corigliano_torre_orologio.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto con le macchine ricostruite, la pianta di OpenStreetMap, l'ortofoto e la Carta Tecnica (Tools/sorgenti/corigliano_torre_orologio/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = asse del quadrante, positivo a destra di chi guarda, verso via Dante), d verso la piazza (0 = filo delle lesene), z dalla strada.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
import soleto_assunta as soleto  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from lecce_carmine import balla, dente, fila, fogliolina, giro, lungo, perla  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, chiocciola, corsa, curva, nastro, posa, scolpisci, solido, specchia, viso  # noqa: E402
from soleto_assunta import faccia  # noqa: E402

ID = "corigliano_torre_orologio"
N, FILE = "cto_", "corigliano_to_"
PI, LE, CO, CF, SC, MU, RU, CN, VE, VC, SP, LC, IN, SB, SR, QU, NE, BZ, FE, BU, ME = (N + n for n in (
    "pietra", "lesene", "cornici", "cornici_fini", "scolpito", "muro", "rustico", "cantonali", "vela", "vela_cornici", "sporco", "licheni", "intonaco", "sbiadito", "scritte", "quadrante", "nero", "bronzo", "ferro", "buio", "lamiera"))
kit.COLORS.update({
    PI: (0.815, 0.755, 0.645), LE: (0.835, 0.775, 0.665), CO: (0.775, 0.715, 0.605), CF: (0.785, 0.725, 0.615), SC: (0.785, 0.72, 0.60), MU: (0.775, 0.72, 0.615), RU: (0.625, 0.59, 0.525), CN: (0.76, 0.675, 0.555), VE: (0.63, 0.60, 0.53),
    VC: (0.585, 0.55, 0.475), SP: (0.445, 0.42, 0.355), LC: (0.62, 0.53, 0.27), IN: (0.875, 0.85, 0.785), SB: (0.60, 0.585, 0.545), SR: (0.60, 0.545, 0.45), QU: (0.92, 0.93, 0.945), NE: (0.055, 0.055, 0.06), BZ: (0.185, 0.19, 0.165),
    FE: (0.135, 0.13, 0.13), BU: (0.085, 0.075, 0.065), ME: (0.60, 0.61, 0.61)})
kit.TILE.update({PI: 3.0, LE: 3.0, CO: 2.0, CF: 2.0, SC: 1.4, MU: 3.6, RU: 3.0, CN: 2.0, VE: 2.6, VC: 1.6, SP: 1.6, LC: 1.2, IN: 1.6, SB: 1.0, SR: 1.0, QU: 1.0, NE: 1.0, BZ: 1.0, FE: 1.0, BU: 1.0, ME: 1.0})
A, B = (-1.2, -2.5), (1.2, -2.5)
LAT = (1, -1)

W, LI, RI = 1.20, 0.43, 0.05                               # mezza larghezza, lesena, quanto rientra lo specchio
P1, P3, P4 = -2.25, -5.05, -4.65                           # fine della parte ornata su via Dante, fondo della torre in basso e sopra i tetti
W3, F3, L3 = 1.10, -0.05, 0.33                             # terzo ordine, un palmo più stretto
Z1, Z2, Z3 = 3.80, 7.28, 10.42                             # sotto la prima cornice, sopra i capitelli del secondo ordine, collarino del terzo
CQ, RQ = 9.22, 0.56                                        # quadrante
FL = -1.10                                                 # mezzo del fianco ornato


def pianta(w, f, l, fine, est=-0.45, r=RI):
    """giro dei tre lati in vista, coi risalti sulle lesene: da est, facciata, via Dante."""
    return [(-w, est), (-w, f), (-w + l, f), (-w + l, f - r), (w - l, f - r), (w - l, f), (w, f), (w, f - l), (w - r, f - l), (w - r, fine + l), (w, fine + l), (w, fine), (w - 0.3, fine)]


G12 = pianta(W, 0.0, LI, P1)
G3 = pianta(W3, F3, L3, -2.15)
G1 = [(-W, -0.45), (-W, 0.0), (W, 0.0), (W, P1), (W - 0.3, P1)]


def via_dante(z=0.0):
    """piano di lavoro sul fianco ornato: x = 0 in mezzo, a sinistra lo spigolo della piazza; d = 0 sul filo delle lesene del terzo ordine."""
    return faccia((W3, FL + 1.05), (W3, FL - 1.05))


# ---- sculture ------------------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    q = viso(0, 0.0, 0.05, 0.13)                           # testina con le ali
    for l in (-1, 1):
        for k in range(8):                                 # penne lunghe a ventaglio, fitte, e sopra le corte
            an, ln = 0.95 - 0.21 * k, 0.40 - 0.004 * (k - 2) ** 2 - 0.012 * k
            q.append(("c", (l * 0.07, -0.02, 0.005), (l * (0.08 + ln * math.cos(an)), -0.02 + ln * math.sin(an), 0.0), 0.030, 0.036))
            if k < 7:
                q.append(("c", (l * 0.07, -0.02, 0.03), (l * (0.08 + 0.58 * ln * math.cos(an - 0.1)), -0.02 + 0.58 * ln * math.sin(an - 0.1), 0.032), 0.030, 0.028))
    D["alata"] = scolpisci("cto_alata", q, 0.0085, 3000, 1)
    q = viso(0, 0.0, 0.05, 0.13) + [("u", (l * (0.125 + 0.012 * (k % 2)), 0.03 - 0.085 * k, 0.03), (0.050, 0.055, 0.065)) for l in LAT for k in range(4)] + [("c", (0, -0.24, 0.0), (0, -0.05, 0.03), 0.11, 0.06), ("u", (0, 0.15, 0.03), (0.11, 0.05, 0.09))]
    D["testa"] = scolpisci("cto_testa", q, 0.0095, 2000, 2)
    # rosone dei dadi: otto petali accartocciati
    q = [("u", (0, 0, 0.045), (0.032, 0.032, 0.035))]
    for k in range(8):
        a = 2 * math.pi * (k + 0.3) / 8
        q += [("c", (0.03 * math.cos(a), 0.03 * math.sin(a), 0.03), (0.105 * math.cos(a + 0.25), 0.105 * math.sin(a + 0.25), 0.045), 0.018, 0.026)]
    D["rosone"] = scolpisci("cto_rosone", q, 0.0095, 620, 1)
    # corona dello stemma: cerchio e cinque fioroni
    q = [("c", (0.20 * math.cos(a), 0.0, 0.10 * math.sin(a)), (0.20 * math.cos(a + 0.4), 0.0, 0.10 * math.sin(a + 0.4)), 0.032, 0.032) for a in (0.4 * k - 0.1 for k in range(9))]
    for k in range(5):
        a = math.pi * (k + 0.0) / 4
        x, d = 0.20 * math.cos(a), 0.10 * math.sin(a)
        q += [("c", (x, 0.0, d), (x * 1.25, 0.13, d * 1.15), 0.026, 0.020), ("u", (x * 1.30, 0.155, d * 1.2), (0.040, 0.036, 0.036))]
    q += [("u", (0, 0.045, 0.02), (0.17, 0.05, 0.06))]
    D["corona"] = scolpisci("cto_corona", q, 0.0105, 900, 1)
    return D


# ---- pezzi ripetuti ------------------------------------------------------------------------------------------------------------------------
def righe_scritte(x0, x1, z0, z1, righe, d, seme, mat=SR, centro=True):
    """lapide consumata: aste e trattini in fila che da vicino sembrano capitali illeggibili."""
    rnd = random.Random(seme)
    p = (z1 - z0) / righe
    h = p * 0.52
    for r in range(righe):
        zc = z1 - p * (r + 0.5)
        lun = (x1 - x0) * rnd.uniform(0.86, 1.0) * (0.45 if centro and r in (righe - 1, righe - 5) else 1.0)
        a = (x0 + x1 - lun) / 2
        x = a
        while x < a + lun:
            if rnd.random() < 0.16:
                x += h * 0.62
                continue
            w = h * rnd.uniform(0.45, 0.75)
            v, f = [], []

            def asta(xa, za, xb, zb, g=h * 0.12):
                o = len(v)
                n = math.hypot(xb - xa, zb - za) or 1
                ex, ez = -(zb - za) / n * g / 2, (xb - xa) / n * g / 2
                v.extend(kit.P(*q, d) for q in ((xa + ex, za + ez), (xa - ex, za - ez), (xb - ex, zb - ez), (xb + ex, zb + ez)))
                f.append([o, o + 1, o + 2, o + 3])
            t = rnd.randrange(5)
            b, c = zc - h / 2, zc + h / 2
            if t in (0, 1, 2):
                asta(x, b, x, c)
            if t == 0:
                asta(x, c, x + w * 0.8, c)
                asta(x, zc, x + w * 0.6, zc)
            elif t == 1:
                asta(x + w * 0.8, b, x + w * 0.8, c)
            elif t == 2:
                asta(x, c, x + w, b)
            elif t == 3:
                asta(x, b, x + w / 2, c)
                asta(x + w / 2, c, x + w, b)
            else:
                asta(x, c, x + w / 2, b)
                asta(x + w / 2, b, x + w, c)
            kit.add(mat, v, [q if _guarda(v, q) else q[::-1] for q in f])
            x += w + h * 0.30


def _guarda(v, q):
    """vero se la faccia guarda fuori dal piano di lavoro."""
    a, b, c = (np.array(v[i]) for i in q[:3])
    return float(np.dot(np.cross(b - a, c - a), np.array(kit.P(0, 0, 1)) - np.array(kit.P(0, 0, 0)))) > 0


def capitello_corinzio(D, c, w, d, z0, z1):
    """tre foglie in basso, due dietro, volute agli spigoli, abaco coi corni."""
    H = z1 - z0
    zt = z1 - 0.13 * H
    prisma(SP, [(c - w / 2 + 0.01, z0), (c + w / 2 - 0.01, z0), (c + w / 2 + 0.035, zt), (c - w / 2 - 0.035, zt)], d - 0.12, d + 0.008)
    for e, k in ((-0.32, 0.55), (0.0, 0.60), (0.32, 0.55)):
        posa(SC, D["foglia"], c + e * w, z0 + 0.02 * H, d, 0.135, 1, kz=k * H)
    for e in (-0.16, 0.16):
        posa(SC, D["foglia"], c + e * w, z0 + 0.34 * H, d, 0.12, 1, kz=0.50 * H)
    for s in LAT:
        chiocciola(SC, c + s * (w / 2 + 0.012), zt - 0.17 * H, 0.17 * H, d - 0.05, d + 0.085, s, 1.4, 0.38)
        nastro(SC, curva([(c + s * 0.03, z0 + 0.52 * H), (c + s * 0.05, z0 + 0.72 * H), (c + s * 0.10, zt - 0.04 * H)], 3), 0.030, d, d + 0.06)
    prisma(CF, [(c - w / 2 - 0.065, zt), (c + w / 2 + 0.065, zt), (c + w / 2 + 0.075, z1), (c - w / 2 - 0.075, z1)], d - 0.12, d + 0.075)
    balla(SC, c, zt + 0.06 * H, d + 0.085, 0.035, 6)
    lontana(CO, [(c - w / 2, z0), (c + w / 2, z0), (c + w / 2 + 0.07, z1), (c - w / 2 - 0.07, z1)], d - 0.12, d + 0.07)


def ovoli(mat, pl, z0, z1, sp, passo):
    fila(pl, 0.0, passo, fogliolina(mat, z1, z0, sp * 0.35, sp, 0.86, 0.012))


# ---- primo e secondo ordine ----------------------------------------------------------------------------------------------------------------
def ordini_bassi(D):
    # nocciolo, muro liscio dietro e spalletta contro la casa accanto
    box(PI, -W + RI, W - RI, -0.6, 8.2, P1, -RI)
    box(MU, -W + RI, W - 0.03, -0.6, 8.2, P3, P1)
    box(SP, -W + RI - 0.01, W - 0.02, 8.19, 8.215, P3 - 0.01, P4 + 0.1)
    box(MU, -1.50, -W + 0.06, -0.6, 7.86, P3, -0.12)
    lati = [(-W, -W + LI, -0.45, 0.0), (W - LI, W, -LI, 0.0), (W - 0.30, W, P1, P1 + LI)]
    for x0, x1, d0, d1 in lati:
        for z0, z1 in ((0.6, Z1 + 0.05), (4.08, Z2 + 0.6)):
            box(LE, x0, x1, z0, z1, d0, d1)
    # zoccolo
    corsa(MU, [(-W, -0.45), (-W, 0.0), (W, 0.0), (W, P3), (W - 0.3, P3)], [(0.055, -0.6), (0.055, 0.70), (0.03, 0.735), (0.0, 0.75)], -0.2)
    # cornice liscia fra primo e secondo ordine
    corsa(CO, G1, [(0.0, 3.80), (0.035, 3.82), (0.035, 3.85), (0.055, 3.885), (0.10, 3.925), (0.115, 3.955), (0.155, 3.965), (0.16, 4.03), (0.145, 4.055), (0.0, 4.09)], -0.12)
    corsa(SP, G1, [(0.148, 4.045), (0.15, 4.062), (0.0, 4.125)], -0.06)
    # sportelli di lamiera
    for z0, z1, d in ((3.45, 3.67, -RI), (6.76, 6.97, -RI)):
        box(ME, -0.115, 0.115, z0, z1, d - 0.03, d + 0.012)
        anello(CF, rett(-0.115, 0.115, z0, z1), rett(-0.135, 0.135, z0 - 0.02, z1 + 0.02), [(0, d - 0.01), (0, d + 0.02), (1, d + 0.02), (1, d - 0.01)])
    # lapide
    kit.inscription("D · O · M", -0.27, 0.29, 6.625, 0.105, -RI + 0.012, SR, 3)
    box(CF, -0.68, 0.66, 6.485, 6.502, -RI - 0.01, -RI + 0.014)
    righe_scritte(-0.63, 0.62, 5.24, 6.46, 14, -RI + 0.010, 3)
    prisma(SR, giro(0.0, 5.12, 0.035, 0.05, 4), -RI - 0.01, -RI + 0.012)
    # capitelli: collarino, fascia, ovolo con i riccioli
    for pl in ([(-W, -0.45), (-W, 0.0), (-W + LI, 0.0), (-W + LI, -RI)], [(W - LI, -RI), (W - LI, 0.0), (W, 0.0), (W, -LI), (W - RI, -LI)], [(W - RI, P1 + LI), (W, P1 + LI), (W, P1), (W - 0.2, P1)]):
        corsa(CF, pl, [(0.0, 6.985), (0.022, 6.995), (0.022, 7.02), (0.0, 7.03)], -0.03)
        corsa(CF, pl, [(0.0, 7.10), (0.022, 7.105), (0.028, 7.125), (0.062, 7.20), (0.068, 7.235), (0.0, 7.24)], -0.03)
        corsa(CF, pl, [(0.0, 7.235), (0.045, 7.236), (0.045, 7.278), (0.0, 7.28)], -0.03)
        fila(pl, 0.030, 0.075, fogliolina(SC, 7.215, 7.115, 0.005, 0.036, 0.84, 0.012), 0.10)
    for x, d, az in ((-W, 0.0, 0), (-W + LI, 0.0, 0), (W - LI, 0.0, 0), (W, 0.0, 0)):
        chiocciola(SC, x + (0.005 if x in (-W, W - LI) else -0.005), 7.175, 0.062, d + 0.0, d + 0.088, -1 if x in (-W, W - LI) else 1, 1.2, 0.42)
    with faccia((W, 0.0), (W, P1)) as h:
        for x, s in ((-h, -1), (-h + LI, 1), (h - LI, -1), (h, 1)):
            chiocciola(SC, x - 0.005 * s, 7.175, 0.062, 0.0, 0.088, s, 1.2, 0.42)
    # architrave a tre fasce, fregio con la scritta, cornice con gli ovoli
    corsa(CO, G12, [(0.0, 7.275), (0.012, 7.28), (0.012, 7.335), (0.028, 7.345), (0.028, 7.405), (0.046, 7.415), (0.046, 7.435), (0.072, 7.468), (0.076, 7.495), (0.0, 7.505)], -0.10)
    fila(G12, 0.028, 0.036, perla(CF, 7.408, 0.011), 0.12)
    corsa(PI, G12, [(0.0, 7.49), (0.0, 7.85)], -0.10)
    righe_scritte(-0.68, 0.68, 7.54, 7.78, 2, -RI + 0.012, 8, centro=False)
    for x in (-W + LI / 2, W - LI / 2):
        posa(SC, D["rosone"], x, 7.66, 0.0, 1.12)
    with faccia((W, 0.0), (W, P1)) as h:
        for x in (-h + LI / 2, h - LI / 2):
            posa(SC, D["rosone"], x, 7.66, 0.0, 1.12)
    corsa(CO, G12, [(0.0, 7.80), (0.02, 7.805), (0.02, 7.83), (0.05, 7.86), (0.09, 7.93), (0.10, 7.955), (0.225, 7.965), (0.23, 8.03), (0.25, 8.04), (0.285, 8.09), (0.285, 8.105), (0.0, 8.15)], -0.10)
    fila(G12, 0.028, 0.095, fogliolina(CF, 7.94, 7.835, 0.02, 0.075, 0.84, 0.018), 0.12)
    fila(G12, 0.225, 0.055, perla(SP, 8.065, 0.016), 0.12)
    corsa(SP, G12, [(0.275, 8.095), (0.287, 8.12), (0.0, 8.24)], -0.05)
    # riccioli sugli spigoli della cornice, neri di muffa
    for s in LAT:
        x = s * 1.33
        box(SP, *sorted((x + s * 0.13, x - s * 0.20)), 8.06, 8.285, -0.06, 0.235)
        chiocciola(SP, x, 8.415, 0.135, -0.015, 0.215, s, 1.5, 0.42)
        lathe_piano(SP, x, 8.415, 0.105, 0.0, 0.185)


def lathe_piano(mat, x, z, r, d0, d1, n=12):
    """tamburo coricato, con l'asse verso chi guarda."""
    prisma(mat, giro(x, z, r, r, n), d0, d1)


# ---- terzo ordine: quadrante, stemma ---------------------------------------------------------------------------------------------------------
def ordine_alto(D):
    e = 2.15
    solido(PI, rett(-W3 + RI, W3 - RI, 8.05, 11.66), [(giro(0.0, CQ, RQ + 0.10, RQ + 0.10, 40), None)], -0.40, F3 - RI)
    box(PI, -W3 + RI, W3 - RI, 8.05, 11.66, -e, -0.38)
    for x0, x1, d0, d1 in ((-W3, -W3 + L3, -0.42, F3), (W3 - L3, W3, F3 - L3, F3), (W3 - 0.30, W3, -e, -e + L3)):
        box(LE, x0, x1, 8.2, Z3, d0, d1)
        box(CO, x0, x1, Z3 - 0.1, 11.7, d0, d1)
    zoc = [(0.03, 8.2), (0.03, 8.30), (0.012, 8.325), (0.0, 8.335)]
    corsa(SP, G3, zoc, -0.08)
    for pl in ([(-W3, -0.42), (-W3, F3), (-W3 + L3, F3), (-W3 + L3, F3 - RI)], [(W3 - L3, F3 - RI), (W3 - L3, F3), (W3, F3), (W3, F3 - L3), (W3 - RI, F3 - L3)], [(W3 - RI, -e + L3), (W3, -e + L3), (W3, -e), (W3 - 0.2, -e)]):
        corsa(CF, pl, [(0.0, Z3 - 0.022), (0.020, Z3 - 0.012), (0.020, Z3 + 0.012), (0.0, Z3 + 0.022)], -0.03)
    for x in (-W3 + L3 / 2, W3 - L3 / 2):
        capitello_corinzio(D, x, L3, F3, Z3 + 0.02, 10.73)
    with via_dante() as h:
        for x in (-h + L3 / 2, h - L3 / 2):
            capitello_corinzio(D, x, L3, 0.0, Z3 + 0.02, 10.73)
    with faccia((-W3, -0.42), (-W3, F3)) as h:
        capitello_corinzio(D, 0.02, L3, 0.0, Z3 + 0.02, 10.73)
    quadrante(D)
    fiocco(0.0, 10.53, F3 - RI)
    fianco(D)
    # trabeazione: dentellini, ovoli, fregio con le testine, dentelli, cornice
    corsa(CO, G3, [(0.0, 10.725), (0.014, 10.73), (0.014, 10.79), (0.03, 10.80), (0.03, 10.885), (0.045, 10.895), (0.07, 10.945), (0.085, 10.985), (0.085, 11.005), (0.0, 11.02)], -0.10)
    fila(G3, 0.0, 0.042, dente(CF, 10.755, 10.795, 0.034, 0.6), 0.10)
    fila(G3, 0.04, 0.072, fogliolina(SC, 10.985, 10.90, 0.012, 0.055, 0.86, 0.016), 0.10)
    corsa(PI, G3, [(0.0, 11.0), (0.0, 11.42)], -0.10)
    posa(SC, D["alata"], 0.0, 11.185, F3 - RI - 0.01, 0.80)
    for x in (-W3 + L3 / 2, W3 - L3 / 2):
        posa(SC, D["testa"], x, 11.215, F3 - 0.01, 0.92)
    with via_dante() as h:
        posa(SC, D["alata"], 0.0, 11.185, -RI - 0.01, 0.80)
        for x in (-h + L3 / 2, h - L3 / 2):
            posa(SC, D["testa"], x, 11.215, -0.01, 0.92)
    corsa(CO, G3, [(0.0, 11.36), (0.03, 11.365), (0.03, 11.455), (0.075, 11.465), (0.105, 11.505), (0.115, 11.53), (0.215, 11.54), (0.22, 11.60), (0.245, 11.615), (0.27, 11.66), (0.27, 11.672), (0.0, 11.70)], -0.10)
    fila(G3, 0.03, 0.066, dente(CF, 11.37, 11.45, 0.052, 0.58), 0.10)
    corsa(SP, G3, [(0.262, 11.662), (0.272, 11.69), (0.0, 11.755)], -0.05)
    # copertina sul muro rustico e tetto
    box(SP, -W3 - 0.05, -W3 + 0.30, 11.60, 11.70, P4 - 0.05, -0.40)
    box(SP, W3 - 0.36, W3 + 0.02, 11.60, 11.70, P4 - 0.05, -e + 0.02)
    box(SP, W3 - 0.40, W3 + 0.09, 11.68, 11.765, P4 - 0.10, -3.80)
    box(SP, -W3 - 0.03, W3 + 0.02, 11.60, 11.70, P4 - 0.05, P4 + 0.30)
    box(MU, -W3 + 0.2, W3 - 0.2, 11.45, 11.62, P4 + 0.2, -0.30)


def fiocco(x, z, d):
    """drappo a due mezzelune con le pieghe, annodato in mezzo e coi capi arricciati."""
    for s in LAT:
        for r, w, a in ((0.135, 0.036, 0.075), (0.100, 0.034, 0.095), (0.066, 0.034, 0.080)):
            pt = [(x + s * (0.158 + r * math.cos(t)), z + 0.045 + 1.12 * r * math.sin(t)) for t in (math.pi + math.pi * (0.04 + 0.92 * k / 10) for k in range(11))]
            nastro(SC, pt, [w * (0.55 + 0.45 * math.sin(math.pi * k / 10)) for k in range(11)], d - 0.01, d + a)
        chiocciola(SC, x + s * 0.285, z + 0.072, 0.036, d - 0.01, d + 0.085, -s, 1.2, 0.45)
        nastro(SC, curva([(x + s * 0.02, z + 0.05), (x + s * 0.07, z + 0.115), (x + s * 0.13, z + 0.095)], 3), 0.036, d - 0.01, d + 0.07)
        nastro(SC, curva([(x + s * 0.012, z + 0.02), (x + s * 0.045, z - 0.05), (x + s * 0.02, z - 0.105)], 3), [0.036, 0.036, 0.034, 0.030, 0.026, 0.018, 0.010], d - 0.01, d + 0.065)
    ball(SC, x, z + 0.045, d + 0.055, 0.042, 9)
    lontana(SC, [(x - 0.30, z + 0.07), (x - 0.16, z - 0.10), (x + 0.16, z - 0.10), (x + 0.30, z + 0.07)], d, d + 0.06)


def cifre(testo, x0, x1, z, h, d):
    """numeri a bastone, come quelli del quadrante vero."""
    prima = kit._font
    path = next((f for f in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(f)), None)
    if path:
        kit._font = bpy.data.fonts.load(path, check_existing=True)
    kit.inscription(testo, x0, x1, z, h, d, NE, 3)
    kit._font = prima


def quadrante(D):
    f = F3 - RI
    prof = [(0, f - 0.10), (0, f + 0.005), (0.10, f + 0.025), (0.42, f + 0.030), (0.48, f + 0.055), (0.62, f + 0.075), (0.90, f + 0.060), (0.96, f + 0.035), (1, f + 0.030), (1, f - 0.02)]
    anello(CO, giro(0, CQ, RQ, RQ, 40), giro(0, CQ, RQ + 0.205, RQ + 0.205, 40), prof)
    lungo(SC, giro(0, CQ, RQ + 0.152, RQ + 0.152, 40) + [(RQ + 0.152, CQ)], 0.082, 0.066, 0.085, f + 0.050, 0.030)
    solido(QU, giro(0, CQ, RQ + 0.02, RQ + 0.02, 40), [], f - 0.12, f - 0.045)
    q = f - 0.045
    anello(NE, giro(0, CQ, RQ - 0.012, RQ - 0.012, 40), giro(0, CQ, RQ + 0.004, RQ + 0.004, 40), [(0, q - 0.01), (0, q + 0.012), (1, q + 0.012), (1, q - 0.01)])
    for k in range(1, 13):
        t = math.pi / 2 - math.pi / 6 * k
        x, z = 0.405 * math.cos(t), CQ + 0.405 * math.sin(t)
        cifre(str(k), x - 0.085, x + 0.085, z, 0.125, q + 0.008)
        prisma(NE, giro(0.505 * math.cos(t), CQ + 0.505 * math.sin(t), 0.013, 0.013, 6), q, q + 0.008)
    for t, l, w in ((math.pi / 2 - math.radians(122), 0.31, 0.030), (math.pi / 2 - math.radians(26), 0.47, 0.022)):       # le quattro e poco più, come nella foto
        p = lambda r, o: (r * math.cos(t) - o * math.sin(t), CQ + r * math.sin(t) + o * math.cos(t))
        prisma(NE, [p(-0.11, w * 0.9), p(-0.11, -w * 0.9), p(l, -w * 0.55), p(l, w * 0.55)], q + 0.016, q + 0.030)
    prisma(NE, giro(0, CQ, 0.042, 0.042, 10), q, q + 0.040)
    for s in LAT:
        for su in LAT:
            posa(SC, D["alata"], s * 0.625, CQ + su * 0.640, f - 0.005, 0.60, giro=-s * su * math.pi / 4)
    lontana(QU, giro(0, CQ, RQ, RQ, 12), q - 0.05, q + 0.014, False)


def fianco(D):
    """via Dante: stemma coronato, cartiglio con la dedica, nastri dai capitelli, cassetta di pietra coi licheni."""
    with via_dante():
        f = -RI
        # scudo ovale inclinato appena, fra due cartocci
        zc = 9.84
        scudo = [(x, zc + z) for x, z in curva([(-0.23, 0.30), (-0.245, 0.10), (-0.215, -0.10), (-0.13, -0.27), (0.0, -0.345), (0.13, -0.27), (0.215, -0.10), (0.245, 0.10), (0.23, 0.30), (0.10, 0.265), (0.0, 0.29), (-0.10, 0.265)], 3)]
        prisma(CO, [(x * 1.32, zc + (z - zc) * 1.22) for x, z in scudo], f - 0.02, f + 0.045)
        prisma(PI, scudo, f, f + 0.095)
        n = len(scudo)
        kit.add(PI, [kit.P(x, z, f + 0.094) for x, z in scudo] + [kit.P(0.0, zc, f + 0.135)], [[(k + 1) % n, k, n] for k in range(n)])
        nastro(SB, [(-0.15, zc + 0.20), (0.0, zc - 0.02), (0.13, zc - 0.22)], 0.030, f + 0.09, f + 0.140)
        for x, z, r, s in ((-0.115, zc - 0.05, 0.055, 1), (0.115, zc + 0.06, 0.050, -1), (0.02, zc - 0.235, 0.036, 1)):
            nastro(SB, [(x + s * r * math.cos(t), z + r * math.sin(t)) for t in (0.6 + 0.55 * k for k in range(8))], 0.013, f + 0.08, f + 0.128)
        for s in LAT:
            for a, r, g in ((0.62, 0.105, -1), (0.12, 0.095, 1), (-0.35, 0.090, -1), (-0.80, 0.085, 1), (-1.15, 0.070, -1)):
                x, z = s * 0.335 * math.cos(a), zc + 0.40 * math.sin(a)
                chiocciola(SC, x, z, r, f, f + 0.125, s * g, 1.4, 0.42)
                balla(SC, x, z, f + 0.11, r * 0.34, 6)
            nastro(SC, curva([(s * 0.29, zc + 0.36), (s * 0.40, zc + 0.20), (s * 0.35, zc + 0.02), (s * 0.40, zc - 0.14), (s * 0.27, zc - 0.34), (s * 0.08, zc - 0.43)], 3), 0.075, f, f + 0.10)
        posa(SC, D["corona"], 0.0, zc + 0.39, f + 0.03, 1.12)
        lontana(CO, [(1.45 * x, zc + 1.35 * (z - zc)) for x, z in scudo[::3]], f, f + 0.10)
        # cartiglio: lastra dai fianchi rientranti, riccioli in alto e in basso, bastone sotto
        m = curva([(0.0, 9.30), (0.20, 9.30), (0.40, 9.35), (0.42, 9.24), (0.355, 9.14), (0.38, 9.05), (0.42, 9.02), (0.395, 8.93), (0.42, 8.80), (0.36, 8.66), (0.30, 8.58), (0.30, 8.47), (0.20, 8.44), (0.0, 8.44)], 2)
        carta = specchia(m)
        prisma(PI, carta, f - 0.02, f + 0.060)
        righe_scritte(-0.27, 0.27, 8.55, 9.23, 9, f + 0.067, 21)
        for s in LAT:
            nastro(SC, curva([(s * 0.41, 9.36), (s * 0.435, 9.23), (s * 0.37, 9.13), (s * 0.41, 9.03)], 3), 0.030, f, f + 0.115)
            nastro(SC, curva([(s * 0.41, 9.02), (s * 0.44, 8.80), (s * 0.37, 8.65), (s * 0.30, 8.56)], 3), 0.036, f, f + 0.115)
            chiocciola(SC, s * 0.31, 8.505, 0.060, f, f + 0.13, s, 1.3, 0.42)
        with faccia((-0.36, f + 0.05), (0.36, f + 0.05)):
            tube(SC, (-0.33, 8.415, 0.0), (0.33, 8.415, 0.0), 0.038, seg=8)
        lontana(PI, [(-0.42, 8.40), (0.42, 8.40), (0.42, 9.32), (-0.42, 9.32)], f - 0.02, f + 0.06)
        # nastri frangiati che pendono dai capitelli allo stemma
        for s, pt in ((-1, [(-0.735, 10.36), (-0.70, 10.20), (-0.60, 10.09), (-0.50, 10.07), (-0.41, 10.12)]), (1, [(0.41, 10.12), (0.47, 10.00), (0.58, 9.90), (0.68, 9.90), (0.735, 10.00)])):
            c = curva(pt, 4)
            nastro(SC, c, [0.055 + 0.055 * math.sin(math.pi * k / (len(c) - 1)) for k in range(len(c))], f, f + 0.055)
            lungo(SC, c, 0.045, 0.075, 0.050, f + 0.045, 0.028)
        # cassetta di pietra davanti alla lesena di fondo, sulle sue mensoline
        x0, x1, dd = 0.53, 1.07, 0.30
        prisma_lato(VE, x0, x1, [(-0.02, 8.62), (dd, 8.62), (dd, 9.66), (-0.02, 9.88)])
        prisma_lato(LC, x0 - 0.004, x1 + 0.004, [(dd - 0.03, 8.655), (dd + 0.008, 8.655), (dd + 0.008, 9.665), (-0.01, 9.89), (-0.01, 9.86), (dd - 0.03, 9.63)])
        prisma_lato(CO, x0 - 0.01, x1 + 0.02, [(-0.02, 8.50), (dd - 0.10, 8.56), (dd + 0.02, 8.62), (dd + 0.02, 8.66), (-0.02, 8.66)])
        for x in (x0 + 0.08, x1 - 0.10):
            prisma_lato(LE, x - 0.05, x + 0.05, [(-0.02, 8.34), (0.08, 8.36), (0.16, 8.54), (-0.02, 8.54)])


def prisma_lato(mat, x0, x1, profilo):
    """profilo (d, z) estruso fra x0 e x1, con le facce girate in fuori."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(profilo, profilo[1:] + profilo[:1]))
    kit.wedge(mat, x0, x1, profilo if a > 0 else profilo[::-1])


def rustico():
    """la metà di dietro: muratura nuda annerita, cantonali più chiari, il quadrante di una volta dipinto sull'intonaco."""
    x = W3 - 0.02
    # muro forato su via Dante (finestrella), pieno sugli altri lati
    with faccia((x, -2.13), (x, P4)) as h:
        solido(RU, rett(-h, h, 8.05, 11.62), [(rett(-h + 0.68, -h + 0.95, 9.92, 10.16), -0.35)], -0.5, 0.0)
        box(BU, -h + 0.66, -h + 0.97, 9.90, 10.18, -0.52, -0.28)
        rnd = random.Random(4)
        for k in range(10):                                # cantonale di fondo
            w = 0.62 if k % 2 else 0.36
            box(CN, h - w - rnd.uniform(0, 0.08), h + 0.012, 8.08 + 0.352 * k, 8.08 + 0.352 * (k + 1) - 0.012, -0.2, 0.014 + rnd.uniform(0, 0.01))
        # intonaco col quadrante antico: due cerchi, le ore, la stella dei venti quasi sparita
        c, z, r = 0.30 - h, 9.27, 0.53
        prisma(IN, [(-h + 0.0, 8.10), (-h + 0.93, 8.10), (-h + 0.90, 8.62), (-h + 0.95, 9.25), (-h + 0.80, 9.72), (-h + 0.40, 9.98), (-h + 0.0, 9.94)], -0.05, 0.010)
        d0, d1 = 0.0, 0.016
        for a, g in ((r, 0.022), (r * 0.70, 0.012), (r * 0.40, 0.010)):
            m = 36
            for k in range(m):
                t0, t1 = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
                p = [(c + q * math.cos(t), z + q * math.sin(t)) for q, t in ((a - g / 2, t0), (a + g / 2, t0), (a + g / 2, t1), (a - g / 2, t1))]
                if min(u for u, _ in p) > -h + 0.01 and rnd.random() < 0.90:
                    kit.add(SB, [kit.P(u, v, d1) for u, v in p], [[0, 1, 2, 3]])
        for k in range(12):
            t = math.pi / 2 - math.pi / 6 * k
            for e in {0: (-0.05, 0, 0.05), 3: (-0.05, 0, 0.05), 4: (-0.06, -0.02, 0.02, 0.06), 5: (-0.03, 0.03), 6: (-0.04, 0.0, 0.04)}.get(k, (-0.03, 0.03)):
                p = [(c + q * math.cos(t + e / 0.45 + w), z + q * math.sin(t + e / 0.45 + w)) for q, w in ((r * 0.75, -0.014), (r * 0.93, -0.014), (r * 0.93, 0.014), (r * 0.75, 0.014))]
                if min(u for u, _ in p) > -h + 0.01:
                    kit.add(SB, [kit.P(u, v, d1) for u, v in p], [[0, 1, 2, 3]])
        for k in range(8):
            t = math.pi / 4 * k
            p = [(c + 0.03 * math.cos(t + 1.57), z + 0.03 * math.sin(t + 1.57)), (c - 0.03 * math.cos(t + 1.57), z - 0.03 * math.sin(t + 1.57)), (c + r * 0.38 * math.cos(t), z + r * 0.38 * math.sin(t))]
            if min(u for u, _ in p) > -h + 0.01:
                kit.add(SB, [kit.P(u, v, d1) for u, v in p], [[0, 1, 2]])
    with faccia((-x, P4), (-x, -0.40)) as h:
        box(RU, -h, h, 7.95, 11.62, -0.5, 0.0)
        rnd = random.Random(9)
        for k in range(10):
            w = 0.16 + 0.22 * (k % 2) + rnd.uniform(0, 0.08)
            box(CN, h - w, h + 0.005, 7.98 + 0.355 * k, 7.98 + 0.355 * (k + 1) - 0.014, -0.2, 0.012)
    with faccia((x, P4), (-x, P4)) as h:
        box(RU, -h + 0.01, h - 0.01, 7.95, 11.62, -0.4, 0.0)


# ---- campanile a vela ------------------------------------------------------------------------------------------------------------------------
DV0, DV1 = -0.51, -0.13
MEZZA = [(0.0, 14.98), (0.10, 14.96), (0.12, 14.83), (0.25, 14.72), (0.35, 14.66), (0.45, 14.48), (0.58, 14.36), (0.66, 14.20), (0.70, 14.02), (0.82, 13.90), (0.89, 13.72), (1.02, 13.62), (1.15, 13.50), (1.16, 13.30), (1.17, 11.68), (0, 11.68)]
RICCI = ((0.40, 14.60, 0.085), (0.645, 14.30, 0.100), (0.875, 13.86, 0.110), (1.06, 13.585, 0.120))


def vela(D):
    vano = [(-0.33, 12.50), (0.37, 12.50), (0.37, 14.18), (0.30, 14.30), (-0.26, 14.30), (-0.33, 14.18)]
    solido(VE, specchia(MEZZA, 0.02), [(vano, None)], DV0, DV1)
    for s in LAT:
        x0, x1 = sorted((s * 0.66, s * 1.16))
        for d0, d1 in ((DV1 - 0.1, DV1 + 0.055), (DV0 - 0.04, DV0 + 0.1)):
            box(VE, x0 + 0.02, x1 + 0.02, 11.68, 13.28, d0, d1)
            box(VC, x0 + 0.0, x1 + 0.04, 13.26, 13.31, d0, d1 + (0.02 if d1 > -0.3 else 0))
        for x, z, r in RICCI:                              # riccioli dei gradoni, passano da parte a parte
            c = 0.02 + s * x
            lathe_piano(VC, c, z, r * 0.88, DV0 - 0.03, DV1 + 0.03, 10)
            chiocciola(VC, c, z, r, DV1 - 0.02, DV1 + 0.075, s, 1.4, 0.40)
            chiocciola(VC, c, z, r, DV0 - 0.06, DV0 + 0.02, s, 1.4, 0.40)
        for (xa, za, ra), (xb, zb, rb) in zip(RICCI, RICCI[1:]):       # il gambo di ogni ricciolo scende al successivo
            nastro(VC, curva([(0.02 + s * (xa + ra * 0.55), za - ra * 0.6), (0.02 + s * (xa + ra * 0.62), zb + rb * 1.05), (0.02 + s * (xb - rb * 0.1), zb + rb * 0.98)], 3), 0.060, DV1 - 0.02, DV1 + 0.05)
        # stipite ricamato attorno alle campane
        a, b = sorted((0.02 + s * 0.375, 0.02 + s * 0.50))
        box(VC, a, b, 12.45, 14.26, DV1 - 0.05, DV1 + 0.030)
        lungo(VC, [((a + b) / 2, 12.50), ((a + b) / 2, 14.24)], 0.085, 0.075, 0.075, DV1 + 0.022, 0.030)
    box(VC, -0.50, 0.54, 14.24, 14.36, DV1 - 0.05, DV1 + 0.045)
    prisma(VC, curva([(-0.30, 14.36), (-0.20, 14.60), (0.02, 14.68), (0.24, 14.60), (0.34, 14.36)], 3), DV1 - 0.05, DV1 + 0.030)
    box(VC, -0.10, 0.14, 14.92, 15.02, DV0 + 0.06, DV1 - 0.02)
    # davanzale: lastra chiara, orlo pieno di muschio
    box(PI, -0.68, 0.72, 11.68, 12.27, DV1 - 0.1, DV1 + 0.020)
    prisma_lato(SP, -0.68, 0.72, [(DV1 - 0.05, 12.25), (DV1 + 0.055, 12.26), (DV1 + 0.055, 12.31), (DV1 - 0.05, 12.52)])
    prisma_lato(LC, -0.32, 0.36, [(DV0 + 0.02, 12.48), (DV1 - 0.04, 12.48), (DV1 - 0.04, 12.525), (DV0 + 0.02, 12.525)])
    campane()
    # croce di ferro con la banderuola
    m = (DV0 + DV1) / 2
    tube(FE, (0.02, 14.95, m), (0.02, 15.66, m), 0.013, seg=6)
    tube(FE, (-0.10, 15.50, m), (0.14, 15.50, m), 0.010, seg=5)
    for x, z in ((-0.10, 15.50), (0.14, 15.50), (0.02, 15.66)):
        ball(FE, x, z, m, 0.018, 6)
    kit.add(FE, [kit.P(x, z, m + e) for e in (0.004, -0.004) for x, z in ((0.03, 15.12), (0.15, 15.22), (0.13, 15.30), (0.03, 15.24))], [[0, 1, 2, 3], [7, 6, 5, 4]])


def campane():
    m = (DV0 + DV1) / 2
    for z, k, h in ((12.70, 0.262, 0.60), (13.47, 0.205, 0.47)):
        p = [(0.0, 1.0), (0.045, 1.0), (0.10, 0.90), (0.24, 0.72), (0.50, 0.60), (0.74, 0.56), (0.86, 0.50), (0.94, 0.34), (1.0, 0.10)]
        lathe(BZ, 0.02, m, z, [(a * h, r * k) for a, r in p], seg=18)
        lathe(BZ, 0.02, m, z, [(0.60 * h, 0.605 * k), (0.63 * h, 0.605 * k)], seg=18)
        lathe(FE, 0.02, m, z - 0.09, [(0.0, 0.018), (0.03, 0.038), (0.07, 0.030), (0.10, 0.012), (0.20, 0.012)], seg=6)
        for e in (-0.05, 0.0, 0.05):
            tube(FE, (0.02 + e, z + h - 0.02, m), (0.02 + e * 0.7, z + h + 0.075, m), 0.014, seg=5)
        tube(FE, (-0.36, z + h + 0.085, m), (0.40, z + h + 0.085, m), 0.024, seg=6)
        lontano_tornito(BZ, 0.02, m, [(z, k), (z + 0.24 * h, 0.72 * k), (z + 0.86 * h, 0.5 * k), (z + h, 0.1 * k)], 6)
    tube(FE, (-0.27, 12.62, m + 0.10), (-0.22, 13.45, m + 0.12), 0.010, seg=5)


def masse():
    def f():
        box(PI, -1.50, W + 0.055, -0.5, 0.75, P3, 0.055)
        box(PI, -1.50, W, 0.7, 7.86, P3, 0.0)
        box(CO, -1.45, 1.45, 7.86, 8.24, -2.4, 0.25)
        box(PI, -W3, W3, 8.0, 11.7, P4, F3)
        box(CO, -1.35, 1.35, 11.5, 11.74, -2.3, 0.20)
        box(VE, -1.15, 1.19, 11.7, 13.5, DV0, DV1)
        box(VE, -0.66, 0.70, 13.5, 14.9, DV0, DV1)
    solo_urto(f)


# ---- texture -----------------------------------------------------------------------------------------------------------------------------------
def nebbia(rng, n, dolce=1.7):
    """macchie naturali che si ripetono senza giunte, da 0 a 1; dolce = quanto sono larghe."""
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2
    f[0, 0] = 1
    a = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * f ** (-dolce / 2)))
    r = np.argsort(np.argsort(a.ravel())).reshape(n, n) / (n * n - 1)
    return r


def licheni(nome, seme, n=128):
    """pietra grigia coperta a macchie da licheni gialli."""
    rng = np.random.default_rng(seme)
    m = np.clip((nebbia(rng, n, 1.5) - 0.30) * 3.2, 0, 1)[..., None]
    t = np.array((0.60, 0.565, 0.47)) * (1 - m) + np.array(kit.COLORS[nome]) * m
    t = t * (0.82 + 0.36 * nebbia(rng, n, 1.1))[..., None] * (1 + rng.uniform(-0.06, 0.06, (n, n)))[..., None]
    return salva(nome, np.clip(t, 0, 1), FILE)


def rustica(nome, corsi, seme, n=256):
    """conci squadrati alla buona, anneriti a chiazze e bucherellati dalla salsedine."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    corso = y * corsi // n
    t = np.ones((n, n))
    for c in range(corsi):
        tagli = np.cumsum(rng.integers(20, 46, 24))
        tagli = tagli[tagli < n - 14]
        lim = [0, *tagli.tolist(), n]
        for a, b in zip(lim, lim[1:]):
            q = (corso == c) & (x >= a) & (x < b)
            t[q] = 1 + rng.uniform(-0.10, 0.10)
            t[q & (x == a)] *= 0.80
    t[(y * corsi % n) < corsi * 1.2] *= 0.80
    t *= 1.14 - 0.44 * np.clip((nebbia(rng, n, 1.6) - 0.38) * 2.0, 0, 1)
    t *= 0.90 + 0.20 * nebbia(rng, n, 0.9)
    t *= 1 + rng.uniform(-0.05, 0.05, (n, n))
    t[rng.random((n, n)) < 0.03] *= 0.62
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    ordini_bassi(D)
    ordine_alto(D)
    rustico()
    vela(D)
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.115
    ob["lod1_fermi"] = ",".join((PI, LE, MU, RU, IN, NE, QU, BU, SB))
    ob["lod1_via"] = SR
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1644, {
        CO: r(0.10, 0.006), CF: r(0.08), SC: r(0.09), VC: r(0.20, 0.03), SP: r(0.22, 0.04), IN: r(0.09, 0.006), SB: r(0.14, 0.0), SR: r(0.10, 0.0), QU: r(0.015, 0.0), NE: r(0.03, 0.0), BZ: r(0.16, 0.0), FE: r(0.08, 0.0),
        BU: r(0.05, 0.0), ME: r(0.10, 0.01), CN: r(0.13, 0.02)})
    soleto.FILE = FILE
    for nome, corsi, larghi, var, macchie, buchi, giunto, seme in ((PI, 10, 34, 0.012, 0.035, 60, 0.955, 4), (LE, 10, 44, 0.012, 0.035, 50, 0.96, 6), (MU, 10, 36, 0.020, 0.055, 160, 0.945, 9)):
        img[nome] = soleto.conci(nome, corsi, larghi, var, macchie, buchi, giunto, seme)
    img[RU], img[VE], img[LC] = rustica(RU, 9, 5), rustica(VE, 6, 12), licheni(LC, 7)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
