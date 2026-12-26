"""
Torre Inserraglio, o Critò (Nardò, Cinquecento): la torre bassa e intonacata sulla costa piatta, con la casa a due piani aggiunta verso terra e una
caditoia sola, grande, sul fianco di nord. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/torreinserraglio_torre.blend --python Modelli/torreinserraglio_torre.py [-- bozza]
    blender -b Modelli/torreinserraglio_torre.blend --python Tools/blender_landmark.py -- esporta

Misure da due prospetti in scala e da una foto risolta (Tools/sorgenti/torreinserraglio_torre/); fonti e stime in LEGGIMI.md lì accanto.
Unità: metri; la facciata è quella della casa, verso terra (est-nord-est): x a destra di chi la guarda (= nord-nord-ovest), d verso chi guarda,
0 = centro della pianta. Lo zero delle quote è il piede del fianco di nord: a sud il terreno sta mezzo metro più su.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intonaco as it  # noqa: E402
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, tube, wedge  # noqa: E402
from roccia import distanza, liscio  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torreinserraglio_torre"
m = tc.materiali("inser_", {
    "PO": (0.69, 0.585, 0.48), "PE": (0.68, 0.58, 0.48), "PI": (0.62, 0.56, 0.48), "PN": (0.495, 0.45, 0.385), "PC": (0.645, 0.585, 0.50), "PR": (0.59, 0.535, 0.455),
    "MO": (0.44, 0.395, 0.335), "SC": (0.64, 0.58, 0.495), "CI": (0.69, 0.625, 0.535), "SL": (0.66, 0.61, 0.53), "LA": (0.72, 0.69, 0.63), "SE": (0.70, 0.655, 0.575),
    "BU": (0.10, 0.09, 0.08), "LE": (0.23, 0.19, 0.16), "FE": (0.33, 0.33, 0.32), "VI": (0.215, 0.255, 0.165), "VF": (0.40, 0.455, 0.30), "RO": (0.74, 0.71, 0.645),
    "CE": (0.60, 0.585, 0.55), "BI": (0.36, 0.37, 0.355), "SD": (0.60, 0.525, 0.42), "CO": (0.31, 0.255, 0.20), "VE": (0.425, 0.435, 0.245), "GH": (0.765, 0.70, 0.59),
    "TE": (0.70, 0.43, 0.30), "RS": (0.50, 0.43, 0.29), "RF": (0.60, 0.53, 0.42)})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (m.VE, m.GH, m.RO, m.BU, m.MO)
kit.TILE.update({k: 3.0 for k in m.MURI})
PANNELLO = "inser_pannello"
kit.COLORS[PANNELLO], kit.TILE[PANNELLO] = (0.55, 0.62, 0.66), 4.0

QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
HT = 9.95                                                  # cima dei parapetti
XS, XN, DW, XC, D0, D1 = 4.13, 4.10, 7.55, 4.32, 0.80, 8.00  # torre in cima: sud, nord, mare; casa: mezza larghezza, inizio, facciata
ES, EW, EE = 0.0497, 0.0705, 0.056                         # scarpa per metro: fianchi, lato mare, lato casa
SUD, NORD = [-XS, 0.0, 0.0, -1.0, -1.0, 0.0], [XN, 0.0, 0.0, 1.0, 1.0, 0.0]          # u = d a sud, u = -d a nord
MARE = [0.0, DW, -1.0, 0.0, 0.0, 1.0]
CSUD, CNORD, FRONTE = [-XC, 0.0, 0.0, -1.0, -1.0, 0.0], [XC, 0.0, 0.0, 1.0, 1.0, 0.0], [0.0, -D1, 1.0, 0.0, 0.0, -1.0]
GIU = -0.9
ZF, ZC = (4.66, 4.85), (9.22, 9.44)                        # fascia fra i piani e cornice
CARTELLO = (-6.95, 11.525)                                 # il pannello del parco (x, d)
caso = random.Random(1568)

FIN_T = (-3.80, -3.07, 4.95, 7.14)                         # torre, lato sud
FIN_N = (2.58, 3.53, 5.33, 7.50)                           # torre, lato nord, sotto la caditoia
PORTA_S, FIN_S = (4.27, 5.11, 0.73, 2.85), (1.39, 1.82, 5.81, 6.85)
PORTA_E, FIN_E = (-0.60, 0.50, 0.45, 3.55), (-0.60, 0.50, 4.95, 7.38)
FIN_C, FORO_A, FORO_B = (-5.72, -4.72, 4.95, 7.27), (-2.30, -1.49, 7.30, 8.47), (-2.30, -1.49, 3.14, 6.04)


# ---- muri ------------------------------------------------------------------------------------------------------------------
def scelte(seme, grigio, scuro, stacco):
    """i campi che tagliano una faccia e il materiale di ogni macchia: intonaco ocra, scrostato, grigio consumato, colature nere sotto il bordo."""
    a, b, c = it.rumore(seme, 1.5, 1.2), it.rumore(seme + 1, 1.0, 0.8), it.rumore(seme + 2, 0.55, 1.8)
    su = lambda u, z: (z - grigio(u)) / 1.3 + 0.95 * a(u, z)                  # grigio in alto, ocra in basso
    nero = lambda u, z: z - scuro + 1.05 * c(u, z)
    via = lambda u, z: b(u, z) + stacco(u, z)

    def scelta(u, z):
        r = np.full(len(u), m.PO, object)
        r[su(u, z) > 0] = m.PI
        r[(via(u, z) > 0) & (su(u, z) <= 0)] = m.PE
        r[nero(u, z) > 0] = m.PN
        return r
    return (su, nero, via), scelta


def torre():
    eS, eW = (lambda z: ES * (HT - z)), (lambda z: EW * (HT - z))
    dE = lambda z: D0 + EE * (HT - z)
    r = lambda z: min(0.30, max(0.0, (eS(z) - (XC - XS)) * 0.85))            # lo spigolo tondo dove la scarpa esce dalla casa
    campi, scelta = scelte(11, lambda u: 4.6 + 0.35 * (u + 3), 9.55, lambda u, z: -0.15 - 0.10 * np.abs(z - 3.0))
    it.pelle(SUD, lambda z: -DW - eW(z), lambda z: dE(z) - r(z), GIU, HT - 0.03, eS, scelta, campi, [FIN_T], 0.45, seme=1)
    campi, scelta = scelte(21, lambda u: 5.5 + 0.0 * u, 9.45, lambda u, z: 0.25 - 0.16 * np.abs(z - 2.6))
    it.pelle(NORD, lambda z: -dE(z) + r(z), lambda z: DW + eW(z), GIU, HT - 0.03, eS, scelta, campi, [FIN_N], 0.45, seme=2)
    campi, scelta = scelte(31, lambda u: 3.2 + 0.0 * u, 9.35, lambda u, z: 0.35 - 0.14 * np.abs(z - 1.5))
    it.pelle(MARE, lambda z: -XN - eS(z), lambda z: XS + eS(z), GIU, HT - 0.03, eW, scelta, campi, (), 0.45, seme=3)
    for telaio, s in ((SUD, 1), (NORD, -1)):               # lo spigolo tondo, e il risvolto fino al muro della casa
        kit.frame[:] = telaio
        giu, zz, righe = XC - (XS if s > 0 else XN), [GIU + (6.2 - GIU) * i / 13 for i in range(14)], []
        for z in zz:
            q, e, c = r(z), eS(z), dE(z)
            righe.append([kit.P(s * (c - q + q * math.sin(a)), z, e - q + q * math.cos(a)) for a in (math.pi / 2 * i / 4 for i in range(5))] + [kit.P(s * c, z, min(giu, e) - 0.06)])
        v = [p for g in righe for p in g]
        f = [[i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6][::s] for i in range(13) for j in range(5)]
        kit.add(m.PO, v, f)
        kit.frame[:] = QUADRO
    it.vano(SUD, *FIN_T, eS, -0.75, m.MO, m.BU)
    it.vano(NORD, *FIN_N, eS, -0.75, m.MO, m.BU)


def casa():
    zero = lambda z: 0.0
    liscia = lambda seme, giu: scelte_casa(seme, giu)
    campi, scelta = liscia(41, 0.10)
    it.pelle(CSUD, lambda z: D0, lambda z: D1, GIU, HT - 0.03, zero, scelta, campi, [PORTA_S, FIN_S], seme=4)
    campi, scelta = liscia(51, -0.55)
    it.pelle(FRONTE, lambda z: -XC, lambda z: XC, GIU, HT - 0.03, zero, scelta, campi, [PORTA_E, FIN_E], seme=5)
    campi, scelta = liscia(61, 0.0)
    it.pelle(CNORD, lambda z: -D1, lambda z: -D0, GIU, HT - 0.03, zero, scelta, campi, [FIN_C, FORO_A, FORO_B], seme=6)
    for t, s in ((CSUD, 1), (CNORD, -1)):                  # la testata della casa che sporge dalla torre in alto
        kit.frame[:] = t
        q = [(s * D0, 5.9, -0.45), (s * D0, 5.9, 0.0), (s * D0, HT - 0.03, 0.0), (s * D0, HT - 0.03, -0.45)]
        it.quadro(m.PC, *(q if s > 0 else q[::-1]))
        kit.frame[:] = QUADRO
    it.vano(CSUD, *PORTA_S, zero, -0.30, m.MO, None)
    it.vano(CSUD, *FIN_S, zero, -0.50, m.MO, m.BU)
    it.vano(FRONTE, *PORTA_E, zero, -0.42, m.MO, None)
    it.vano(FRONTE, *FIN_E, zero, -0.50, m.MO, m.BU)
    for v in (FIN_C, FORO_A, FORO_B):
        it.vano(CNORD, *v, zero, -0.50, m.MO, m.BU)
    # fascia e cornice, interrotte dove la fascia incontra il foro di nord
    prof = lambda z0, z1, s: [(0.0, z0 - 0.02), (s, z0 + 0.02), (s, z1 - 0.03), (0.0, z1)]
    corsa(m.CI, [(XC, 2.32), (XC, D1), (-XC, D1), (-XC, D0)], prof(*ZF, 0.055), -0.12)
    corsa(m.CI, [(XC, D0 + 0.02), (XC, 1.47)], prof(*ZF, 0.055), -0.12)
    corsa(m.CI, [(XC, D0), (XC, D1), (-XC, D1), (-XC, D0)], prof(*ZC, 0.075), -0.12)
    kit.frame[:] = FRONTE                                  # zoccolo e lesene d'angolo della facciata
    for x0, x1 in ((-XC - 0.045, -0.92), (0.82, XC + 0.045)):
        wedge(m.SC, x0, x1, [(-0.05, GIU), (0.05, GIU), (0.05, 0.93), (0.0, 0.98), (-0.05, 0.98)])
    for s in (-1, 1):
        for z0, z1 in ((0.98, ZF[0] - 0.02), (ZF[1], ZC[0] - 0.02)):
            box(m.PCn if hasattr(m, "PCn") else m.CI, *sorted((s * XC, s * (XC - 0.52))), z0, z1, -0.06, 0.022)
    kit.frame[:] = CNORD
    wedge(m.SC, -D1 + 0.05, -1.35, [(-0.05, GIU), (0.045, GIU), (0.045, 0.93), (0.0, 0.98), (-0.05, 0.98)])
    kit.frame[:] = QUADRO


def scelte_casa(seme, giu):
    """la casa: intonaco più liscio e più bruno; scrostato a chiazze sotto la fascia e ai piedi, scolature sotto la cornice e la fascia."""
    a, b, c = it.rumore(seme, 1.2, 0.9), it.rumore(seme + 1, 2.2, 1.6), it.rumore(seme + 2, 0.45, 1.5)
    via = lambda u, z: a(u, z) + giu + 0.10 - 0.55 * np.abs(z - 3.7)
    ocra = lambda u, z: b(u, z) - 0.10 + 0.42 * (3.6 - z)
    nero = lambda u, z: z - 9.36                           # la fascia sopra la cornice è annerita

    def scelta(u, z):
        r = np.full(len(u), m.PC, object)
        r[ocra(u, z) > 0] = m.PO
        r[(via(u, z) > 0) & (ocra(u, z) > 0)] = m.PE
        r[(via(u, z) > 0) & (ocra(u, z) <= 0)] = m.PI
        r[nero(u, z) > 0] = m.PN
        return r
    return (ocra, via, nero), scelta


def cornice(telaio, v, w, s, giu=False, mat=None):
    """riquadro piatto attorno a un vano: largo w, sporge s. Entra 6 mm nel vano, se no copre la spalla e le due facce sfarfallano."""
    kit.frame[:] = telaio
    u0, u1, z0, z1 = v[0] + 0.006, v[1] - 0.006, v[2], v[3] - 0.006
    mat = mat or m.CI
    box(mat, u0 - w, u0, z0 - (w if giu else 0), z1, -0.10, s)
    box(mat, u1, u1 + w, z0 - (w if giu else 0), z1, -0.10, s)
    box(mat, u0 - w, u1 + w, z1, z1 + w, -0.10, s)
    if giu:
        box(mat, u0, u1, z0 - w, z0, -0.10, s)
    kit.frame[:] = QUADRO


def infissi():
    cornice(FRONTE, FIN_E, 0.27, 0.035)
    cornice(CNORD, FIN_C, 0.25, 0.035)
    kit.frame[:] = FRONTE
    box(m.CI, FIN_E[0] - 0.32, FIN_E[1] + 0.32, FIN_E[2] - 0.09, FIN_E[2], -0.10, 0.085)     # davanzale
    u0, u1, z0, z1 = FIN_E
    box(m.BI, u0 + 0.01, u1 - 0.01, z0, z0 + 1.08, -0.30, -0.24)                            # lo sportello di sotto è rimasto, quello di sopra no
    box(m.LE, u0 + 0.01, u1 - 0.01, z0 + 1.08, z0 + 1.17, -0.31, -0.22)
    box(m.LE, u0, u0 + 0.06, z0, z1, -0.32, -0.21)
    box(m.LE, u1 - 0.06, u1, z0, z1, -0.32, -0.21)
    u0, u1, z0, z1 = PORTA_E                               # il portone a terra: due ante di lamiera (stimate), due gradini
    box(m.BU, u0, u1, z0, z1, -0.46, -0.36)
    for a, b in ((u0 + 0.01, (u0 + u1) / 2 - 0.012), ((u0 + u1) / 2 + 0.012, u1 - 0.01)):
        box(m.FE, a, b, z0 + 0.03, z1 - 0.75, -0.40, -0.30)
        for z in (z0 + 0.10, z0 + 1.18, z1 - 0.90):
            box(m.FE, a + 0.03, b - 0.03, z, z + 0.07, -0.31, -0.275)
    box(m.FE, u0, u1, z1 - 0.73, z1 - 0.66, -0.40, -0.26)
    for i in range(6):
        x = u0 + (u1 - u0) * (i + 0.5) / 6
        box(m.FE, x - 0.012, x + 0.012, z1 - 0.66, z1, -0.33, -0.306)
    box(m.SL, -2.12, 2.08, GIU, 0.21, -0.02, 0.70)
    box(m.SL, -1.80, 1.80, 0.20, 0.45, -0.02, 0.36)
    kit.frame[:] = CSUD                                    # la porticina di sud: anta scura, riquadro e mensolina
    u0, u1, z0, z1 = PORTA_S
    box(m.LE, u0, u1, z0, z1, -0.33, -0.22)
    for i in range(4):
        x = u0 + (u1 - u0) * (i + 0.5) / 4
        box(m.LE, x - 0.085, x + 0.085, z0 + 0.05, z1 - 0.05, -0.23, -0.195)
    for a, b in ((u0 - 0.17, u0 + 0.006), (u1 - 0.006, u1 + 0.17)):
        box(m.CI, a, b, 0.3, z1 - 0.006, -0.10, 0.02)
    box(m.CI, u0 - 0.17, u1 + 0.17, z1 - 0.006, z1 + 0.18, -0.10, 0.02)
    wedge(m.CI, u0 - 0.10, u1 + 0.10, [(-0.05, z1 + 0.18), (0.07, z1 + 0.22), (0.07, z1 + 0.25), (-0.05, z1 + 0.29)])
    box(m.SL, u0 - 0.05, u1 + 0.05, 0.2, z0, -0.32, 0.10)
    kit.frame[:] = QUADRO


def caditoia():
    """la sola caditoia, sul fianco di nord: due mensoloni, la fronte con l'arco ribassato e il tettuccio inclinato fino in cima al muro."""
    kit.frame[:] = NORD
    f = 0.64
    for a, b in ((1.16, 2.08), (4.13, 4.84)):
        wedge(m.CI, a, b, [(-0.05, 6.40), (0.20, 6.54), (0.36, 6.70), (0.52, 6.98), (f - 0.03, 7.30), (f, 7.46), (-0.05, 7.46)])
    arco = [(2.13, 7.46), (2.24, 8.45), (2.36, 8.78), (2.66, 9.00), (3.03, 9.07), (3.42, 9.00), (3.76, 8.78), (3.90, 8.45), (4.08, 7.46)]
    prisma(m.CI, [(1.08, 7.46)] + arco[:1] + arco[1:-1] + arco[-1:] + [(4.90, 7.46), (4.87, 9.13), (1.10, 9.13)], f - 0.24, f)
    for a, b in ((1.09, 1.34), (4.62, 4.89)):              # le guance ai lati
        box(m.CI, a, b, 7.46, 9.13, -0.05, f - 0.24)
    v = [kit.P(u, z, d) for u, z, d in ((1.04, 9.13, -0.1), (4.93, 9.13, -0.1), (4.93, 9.13, f + 0.04), (1.04, 9.13, f + 0.04), (1.04, 9.20, -0.1), (4.93, 9.20, -0.1), (4.93, 9.20, f + 0.04), (1.04, 9.20, f + 0.04),
                                        (1.34, 9.90, -0.1), (4.57, 9.90, -0.1), (4.57, 9.90, 0.03), (1.34, 9.90, 0.03))]
    kit.add(m.PR, v, [[0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [4, 8, 9, 5], [5, 9, 10, 6], [6, 10, 11, 7], [7, 11, 8, 4], [8, 11, 10, 9]])
    kit.frame[:] = QUADRO


def parapetto(telaio, u0, u1, largo=0.38):
    """il muretto del terrazzo: la cima è consumata."""
    kit.frame[:] = telaio
    n = max(2, round((u1 - u0) / 0.8))
    prisma(m.PR, [(u0, 8.7), (u1, 8.7)] + [(u1 + (u0 - u1) * i / n, HT + caso.uniform(-0.028, 0.022)) for i in range(n + 1)], -largo, -0.004)
    kit.frame[:] = QUADRO


def tetto():
    w = 0.38
    parapetto(SUD, -DW + w, D0)
    parapetto(NORD, -D0, DW - w)
    parapetto(MARE, -XN, XS)
    parapetto(CSUD, D0, D1 - w)
    parapetto(CNORD, -D1 + w, -D0)
    parapetto(FRONTE, -XC, XC)
    lastra(m.LA, [(-XS + w, -DW + w), (XN - w, -DW + w), (XN - w, D0), (-XS + w, D0)][::-1], 8.6, 9.00)
    lastra(m.LA, [(-XC + w, D0), (XC - w, D0), (XC - w, D1 - w), (-XC + w, D1 - w)][::-1], 8.6, 9.06)
    # casottino della scala, basso, coi coppi verso terra; la buca della scala davanti
    kit.frame[:] = [0.0, 0.0, 0.0, -1.0, -1.0, 0.0]        # u = d, per il profilo del casottino
    prisma(m.PR, [(-0.25, 8.9), (2.15, 8.9), (2.15, 9.30), (0.75, 9.86), (-0.25, 9.90)], -2.05, 0.95)
    kit.frame[:] = QUADRO
    box(m.BU, -0.75, 1.85, 8.99, 9.75, -0.29, -0.22)
    box(m.BU, -0.75, 1.85, 9.005, 9.02, -1.35, -0.29)
    for i in range(15):
        x = -0.90 + 0.20 * i
        v = [kit.P(x + a, z + h, d) for d, z in ((0.78, 9.87), (2.24, 9.28)) for a, h in ((-0.095, 0.0), (-0.05, 0.07), (0.05, 0.07), (0.095, 0.0))]
        kit.add(m.TE, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 3, 2, 1], [4, 5, 6, 7]])
    # comignolo sulla facciata, basamento e pali degli apparecchi sul lato di sud
    lastra(m.PR, [(-3.32, 7.62), (-2.64, 7.62), (-2.64, 7.98), (-3.32, 7.98)][::-1], 9.90, 10.06)
    v = [kit.P(-2.98 + a * s, z, 7.80 + b * t) for z, a, b in ((10.06, 0.30, 0.17), (10.27, 0.17, 0.12)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(m.PR, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    box(m.PR, -3.16, -2.80, 10.27, 10.35, 7.66, 7.94)
    box(m.PR, -3.72, -3.20, 8.98, 9.55, -2.35, -1.75)
    tube(m.FE, (-3.55, 8.95, -1.72), (-3.55, 11.30, -1.72), 0.035, 0.030, 6)
    for z, a, d in ((11.05, -0.14, -0.05), (10.55, 0.10, 0.12), (10.32, -0.13, 0.02)):
        box(m.CE, -3.55 + a - 0.07, -3.55 + a + 0.07, z, z + 0.20, -1.72 + d - 0.07, -1.72 + d + 0.07)
    tube(m.FE, (-3.70, 8.95, -5.35), (-3.70, 10.45, -5.35), 0.035, 0.030, 6)


# ---- la terra attorno -------------------------------------------------------------------------------------------------------
N1, N2 = roccia_rumore = (it.rumore(301, 1.0), it.rumore(302, 1.0))
ter = tc.terreno(ID)
mio = lambda e, n: (-0.303 * e + 0.953 * n, 0.953 * e + 0.303 * n)               # da est, nord a (x, d)
STRADA = [mio(*q) for q in ((9.8, 33.0), (5.7, 25.1), (4.9, 18.3), (8.6, 11.0), (11.6, 4.2), (13.3, -2.5), (15.6, -8.0), (21.7, -17.0), (27.4, -31.0))]


def quota(X, D):
    """a sud il terreno sale di mezzo metro contro il muro; piccole gobbe, più forti sulla roccia verso il mare."""
    X, D = np.asarray(X, float), np.asarray(D, float)
    a = 0.55 * liscio(-2.0, -4.1, X) * liscio(-19.0, -9.0, X) * liscio(-14.0, -7.0, D) * liscio(15.0, 8.5, D)
    ds = distanza([[(p, -q) for p, q in STRADA]], X, -D, False)
    muro = np.maximum(np.maximum(np.abs(X) - 4.6, np.abs(D) - 8.2), 0)
    g = (0.10 * N1(X / 2.4, D / 2.4) + 0.05 * N2(X / 0.9, D / 0.9)) * liscio(0.2, 1.8, muro) * liscio(0.6, 2.4, ds)
    mare = liscio(-10.0, -16.0, D)
    g = g + mare * (0.10 * np.abs(N2(X / 0.8, D / 0.8)) + 0.08 * N1(X / 1.6, D / 1.6))
    return np.maximum(a + g + 0.11, 0.035) - 0.45 * liscio(20.0, 23.0, np.maximum(np.abs(X), np.abs(D - 0.5)) + 0.8 * N1(X / 3.0, D / 3.0))


def suolo(x, d):
    return max(ter(x, d), ter(x, d) + float(quota(np.array([x]), np.array([d]))[0]))


def terra():
    p = 0.62
    x, d = np.arange(-23.0, 23.1, p), np.arange(-23.0, 24.1, p)
    X, D = np.meshgrid(x, d, indexing="ij")
    base = np.array([[ter(a, b) for b in d] for a in x])
    sopra, n = quota(X, D), len(d)
    v = np.stack([X, -D, sopra + base], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(len(x) - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    s = sopra.reshape(-1)
    dentro = (np.abs(v[:, 0]) < 3.6) & (v[:, 1] < 7.4) & (v[:, 1] > -7.4)
    t = t[(s[t].max(1) > -0.02) & ~dentro[t].all(1)]
    pt.solo_urto(*roccia.alleggerisci(v, t, 700))
    roccioso = lambda x, y: 1.0 * N1(x / 3.2, y / 3.2) - 0.25 + 0.17 * (y - 13.5)                 # verso il mare
    via = lambda x, y: 1.45 - distanza([[(a, -b) for a, b in STRADA]], x, y, False) + 0.45 * N1(x / 1.4, y / 1.4)
    spiazzo = lambda x, y: 3.4 - np.hypot((x + 6.6) * 0.75, (y + 8.4) * 0.6) + 0.7 * N2(x / 1.3, y / 1.3)                     # terra battuta davanti al lato di sud
    fitta = v, t
    for tris, metti in ((5200, pt.posa), (1800, pt.lontano)):
        v, t = roccia.alleggerisci(*fitta, tris)
        for f in (roccioso, via, spiazzo):
            v, t = roccia.taglia_su(v, t, f(v[:, 0], v[:, 1]), np.ones(len(t), bool))
        c = v[t].mean(1)
        mat = np.full(len(t), m.VE, object)
        mat[roccioso(c[:, 0], c[:, 1]) > 0] = m.RO
        mat[(via(c[:, 0], c[:, 1]) > 0) | (spiazzo(c[:, 0], c[:, 1]) > 0)] = m.GH
        metti(v, t, mat)


def libero(x, d, o=0.0):
    return not (abs(x) < 5.1 + o and abs(d) < 9.0 + o) and float(distanza([[(a, -b) for a, b in STRADA]], np.array([[x]]), np.array([[-d]]), False)[0, 0]) > 1.5 + o


TAMERICI = [(7.4, 18.6, 2.5, 4.4), (-8.0, 17.4, 2.2, 3.9), (18.5, 19.3, 2.0, 3.6), (-13.2, -5.6, 2.4, 4.0)]


def attorno(bozza):
    for i in range(16 if bozza else 34):                   # la fila bassa di pietre davanti al lato di sud
        t = (i + caso.uniform(-0.4, 0.4)) / 34
        x, d, r = -9.3 + caso.uniform(-0.35, 0.35), -1.8 + 9.6 * t, caso.uniform(0.13, 0.30)
        pt.sasso(caso, x, -d, suolo(x, d) + r * 0.15, r, caso.choice((m.SE, m.SE, m.RO)), 0.9)
    for _ in range(80 if bozza else 300):                  # scogli e pietre sparse, fitti verso il mare
        x, d = caso.uniform(-22, 22), caso.uniform(-22, 23)
        if libero(x, d, 0.2) and caso.random() < (1.0 if d < -11 else 0.14):
            r = 0.09 + 0.34 * caso.random() ** 2.2
            pt.sasso(caso, x, -d, suolo(x, d) + r * 0.05, r, caso.choice((m.RO, m.RO, m.SE)), 0.75)
    for _ in range(80 if bozza else 300):
        x, d = caso.uniform(-22, 22), caso.uniform(-22, 23)
        if libero(x, d, 0.1) and N1(np.array([x / 3.0]), np.array([d / 3.0]))[0] > -0.2:
            pt.ciuffo(caso, caso.choice((m.RS, m.RS, m.VF)), x, -d, suolo(x, d), caso.uniform(0.22, 0.48), 0.5, 7)
    for x, d, r, h in TAMERICI:
        it.tamerice(caso, m.CO, m.VI, m.VF, x, -d, suolo(x, d), r, h, 5, 150 if bozza else 420)
    for i, (x, d, r, h) in enumerate(((6.4, 6.9, 0.8, 0.8), (5.6, -9.2, 0.7, 0.55), (-6.2, -10.4, 0.9, 0.6), (15.5, 2.0, 1.1, 0.8), (-16.5, 8.5, 1.2, 0.9))):
        tc.cespo(m, x, d, r, h, 70 + i, 60 if bozza else 130, z0=suolo(x, d) - 0.05)
    # il pannello del parco, davanti allo spigolo di sud-est: due pali e una figura senza scritte
    a, b = (CARTELLO[0] + 0.20, CARTELLO[1] - 0.775), (CARTELLO[0] - 0.20, CARTELLO[1] + 0.775)
    za, zb = suolo(*a), suolo(*b)
    for (x, d), z in ((a, za), (b, zb)):
        tube(m.FE, (x, z - 0.3, d), (x, 3.25, d), 0.04, 0.04, 8)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, ud = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    kit.frame[:] = [(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, ux, -ud, -ud, -ux]
    box(m.CE, -1.62, 1.62, 1.72, 3.32, 0.03, 0.065)
    box(PANNELLO, -1.55, 1.55, 1.79, 3.25, 0.06, 0.075)
    kit.frame[:] = QUADRO


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def tronco(mat, a, za, b, zb):
    """fra due rettangoli (x0, x1, d0, d1)."""
    v = [kit.P(x, z, d) for (x0, x1, d0, d1), z in ((a, za), (b, zb)) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def masse():
    def f():
        g, w = ES * (HT + 1.0), EW * (HT + 1.0)
        tronco(m.PO, (-XS - g, XN + g, -DW - w, D0 + EE * (HT + 1)), -1.0, (-XS, XN, -DW, D0), HT)
        box(m.PC, -XC, XC, -1.0, HT, D0, D1)
        kit.frame[:] = NORD
        box(m.CI, 1.08, 4.90, 7.4, 9.5, -0.1, 0.64)
        kit.frame[:] = FRONTE
        box(m.SL, -2.12, 2.08, -0.6, 0.21, -0.02, 0.70)
        box(m.SL, -1.80, 1.80, 0.0, 0.45, -0.02, 0.36)
        kit.frame[:] = QUADRO
        for x, d, r, h in TAMERICI:
            box(m.CO, x - 0.35, x + 0.35, -0.3, 2.2, d - 0.35, d + 0.35)
        lastra(m.CE, [(-6.70, 10.6), (-6.85, 10.6), (-7.25, 12.45), (-7.10, 12.45)], 0.0, 3.3)
    tc.solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = QUADRO
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    casa()
    infissi()
    caditoia()
    tetto()
    terra()
    attorno(bozza)
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_spigoli"] = 0.02, True       # basso: le macchie piccole dell'intonaco sono pezzi a sé, e senza restano buchi nel muro
    ob["lod1_fermi"] = ",".join(m.MURI + (m.LA, m.BU, m.CI, m.SC, m.SL, m.PR, m.VI, m.FE, m.LE, PANNELLO))
    ob["lod1_via"] = ",".join((m.RS, m.VF, m.SE, m.VE, m.GH, m.RO))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-1.0, gira=False))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def pannello(n=256):
    """il cartello del parco: un tondo verde orlato di nero, il mare, una torre bianca e righe che non si leggono. Il foglio gira ogni 4 metri: la figura
    si disegna attorno al centro del cartello."""
    tile = kit.TILE[PANNELLO]
    q = (np.arange(n) + 0.5) / n * tile
    giro = lambda c: (q - c + tile / 2) % tile - tile / 2
    U, V = np.meshgrid(-giro(-CARTELLO[1]), giro(2.52))
    t = np.ones((n, n, 3)) * np.array((0.42, 0.56, 0.70))
    t[V < -0.42] = (0.20, 0.34, 0.52)
    t[(U < -0.05) & (V < -0.30)] = (0.33, 0.40, 0.28)
    c = np.hypot(U + 0.78, V + 0.02)
    t[c < 0.66] = (0.10, 0.11, 0.11)
    t[c < 0.52] = (0.36, 0.55, 0.38)
    t[(np.abs(U - 0.86) < 0.36) & (V > -0.60) & (V < 0.16)] = (0.88, 0.86, 0.81)
    t[(np.abs(U - 0.86) < 0.42) & (V > 0.16) & (V < 0.24)] = (0.80, 0.77, 0.71)
    for a in (0.70, 1.02):
        t[(np.abs(U - a) < 0.07) & (V > -0.60) & (V < -0.22)] = (0.16, 0.18, 0.22)
    for k, (a, b) in enumerate(((-1.22, -0.42), (-1.22, -0.56), (-1.22, -0.36), (0.45, 1.35))):
        t[(U > a) & (U < b) & (np.abs(V - (0.60 - 0.15 * (k % 3))) < 0.035)] = (0.92, 0.93, 0.92)
    return roccia.immagine(PANNELLO, t, os.path.join(kit.HERE, "textures"))


def texture():
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    img = scultura.pietre_texture("inser_", 1568, {
        m.PR: rumore(0.13, 0.03), m.MO: rumore(0.10, 0.01), m.SC: ("conci", 256, 8, 4, 0.07, 0.84, 0.09), m.CI: rumore(0.09, 0.012), m.SL: rumore(0.10, 0.01),
        m.LA: rumore(0.12, 0.02, 256), m.SE: rumore(0.14, 0.04), m.BU: rumore(0.05, 0.0), m.LE: rumore(0.12, 0.0), m.FE: rumore(0.07, 0.0), m.VI: rumore(0.20, 0.05), m.VF: rumore(0.18, 0.0),
        m.RO: rumore(0.19, 0.06, 256), m.CE: rumore(0.07, 0.01), m.BI: rumore(0.12, 0.02), m.CO: rumore(0.16, 0.05), m.VE: rumore(0.18, 0.09, 256), m.GH: rumore(0.10, 0.04, 256),
        m.TE: rumore(0.12, 0.01), m.RS: rumore(0.10, 0.0), m.RF: rumore(0.10, 0.0)})
    calce, malta = (0.665, 0.625, 0.56), (0.55, 0.50, 0.43)       # quello che resta scoperto: chiaro dove si è staccata la tinta, scuro dove manca l'intonaco
    for k, sotto, quanto, seme, macchie in ((m.PO, malta, 0.010, 1, 0.045), (m.PE, calce, 0.34, 2, 0.045), (m.PI, calce, 0.42, 3, 0.05), (m.PN, (0.42, 0.385, 0.33), 0.30, 4, 0.05), (m.PC, malta, 0.0, 5, 0.06)):
        img[k] = it.texture(k, sotto, quanto, seme, macchie=macchie)
    img[PANNELLO] = pannello()
    return img


if __name__ == "__main__":
    main()
