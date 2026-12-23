"""
Faro di San Cataldo (Lecce, 1897): torre ottagonale bianca sulla casa dei fanalisti, dentro il recinto in riva al mare. Modello nuovo di
dicembre 2026, fatto col metodo di .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/sancataldo_faro.blend --python Modelli/sancataldo_faro.py [-- bozza]
    blender -b Modelli/sancataldo_faro.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme (scarto medio 0,7-1,4 pixel) con la pianta presa dall'ortofoto della Regione Puglia. Fonti, camere e
stime: Tools/sorgenti/sancataldo_faro/.

Unità: metri. x = lungo la facciata (da sinistra a destra per chi la guarda dalla piazza), y = verso il mare, z = dalla strada davanti al
recinto. Il cortile è più alto della strada: sta a CO. Il punto del luogo è (0, 0), dentro la casa.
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
from kit import box, lathe, prism, tube, wedge  # noqa: E402

ID = "sancataldo_faro"
X0, X1, Y0, Y1 = -15.19, 13.36, -1.89, 10.37                # casa: filo dei muri
CO = 0.80                                                  # cortile
ZT, ZC, ZP, ZR = 2.58, 7.61, 8.60, 7.78                     # toro di base, cornicione, parapetto, terrazza
AV0, AV1, AVS = -4.05, 2.10, 0.20                           # avancorpo verso il mare, sotto la torre
SE, SEY, SEB, ZSE, ZBA = 16.86, 1.07, 0.0, 6.55, 4.38       # casotto di sud-est: filo, fronte alto, fronte del balcone, cima, balcone
NO, NOY, ZNO = -16.90, 6.25, 5.00                           # casotto di nord-ovest
TX, TY = -0.97, 7.78                                       # asse della torre
RX0, RX1, RY0, RY1, ZM = -35.29, 32.86, -26.52, 18.61, 2.13  # recinto, filo esterno
ZMD = 2.48                                                 # cima del muro verso la piazza, a destra del cancello
GA0, GA1 = -3.3, 1.5                                       # cancello
SP = 0.45
FO = 2.2                                                   # quanto scende il muro: nel gioco la sabbia verso il mare sta più in basso

B, BM, GC, ST, TO, PS, BU, FE, RU, LE, ZN, TT, RE, CP, CE, TR, GH, PA, VE, RA = (
    "sca_bianco", "sca_macchiato", "sca_cornice", "sca_giunto", "sca_toro", "sca_persiana", "sca_buio", "sca_ferro", "sca_ruggine", "sca_lente",
    "sca_zinco", "sca_terrazza", "sca_recinto", "sca_copertina", "sca_cemento", "sca_terra", "sca_ghiaia", "sca_palma", "sca_verde", "sca_rame")
kit.COLORS.update({
    B: (0.925, 0.905, 0.865), BM: (0.86, 0.85, 0.82), GC: (0.845, 0.82, 0.77), ST: (0.66, 0.65, 0.62), TO: (0.74, 0.66, 0.54), PS: (0.065, 0.145, 0.13),
    BU: (0.07, 0.075, 0.08), FE: (0.24, 0.27, 0.29), RU: (0.36, 0.215, 0.14), LE: (0.80, 0.86, 0.80), ZN: (0.60, 0.62, 0.64), TT: (0.63, 0.655, 0.64),
    RE: (0.80, 0.735, 0.625), CP: (0.68, 0.625, 0.54), CE: (0.74, 0.72, 0.665), TR: (0.52, 0.47, 0.345), GH: (0.60, 0.565, 0.49), PA: (0.45, 0.36, 0.25),
    VE: (0.30, 0.38, 0.20), RA: (0.66, 0.42, 0.24)})
kit.TILE.update({B: 6.0, BM: 8.0, GC: 4.0, ST: 1.0, TO: 2.0, PS: 1.0, BU: 1.0, FE: 1.0, RU: 1.0, LE: 1.0, ZN: 1.5, TT: 5.0, RE: 10.0, CP: 2.0, CE: 6.0,
                 TR: 7.0, GH: 5.0, PA: 1.2, VE: 1.5, RA: 1.0})


# ---- riferimenti ----------------------------------------------------------------
def fronte(lato, filo=None):
    """porta il lavoro sul piano di un muro, con d verso fuori. "piazza": x = x; "mare": x = -x; "no": x = -y; "se": x = y."""
    kit.frame[:] = {"piazza": lambda f: [0.0, f, 1.0, 0.0, 0.0, -1.0], "mare": lambda f: [0.0, f, -1.0, 0.0, 0.0, 1.0],
                    "no": lambda f: [f, 0.0, 0.0, -1.0, -1.0, 0.0], "se": lambda f: [f, 0.0, 0.0, 1.0, 1.0, 0.0]}[lato](
        {"piazza": Y0, "mare": Y1, "no": X0, "se": X1}[lato] if filo is None else filo)


def terra():
    """pianta: x = x, d = y."""
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, 1.0]


def giro(mat, pianta, profilo):
    """cornice attorno a una pianta (x, y) antioraria, angoli a 45 gradi: profilo chiuso [(sporgenza, z)]."""
    n, m, v = len(pianta), len(profilo), []
    for s, z in profilo:
        v += [(x, y, z) for x, y in scultura.allarga(pianta, s)]
    kit.add(mat, v, [[j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i] for j in range(m) for i in range(n)])


def rett(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def solo_urto(f):
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


# ---- pezzi ripetuti -------------------------------------------------------------
def parete(mat, x0, x1, z0, z1, vani=(), sp=0.35):
    """muro spesso sp col filo esterno a d = 0 e le aperture vere: vani = [(x0, x1, z0, z1)]."""
    tagli = sorted({x0, x1} | {q for v in vani for q in v[:2]})
    for a, b in zip(tagli, tagli[1:]):
        z = z0
        for v in sorted((v for v in vani if v[0] <= a + 1e-6 and v[1] >= b - 1e-6), key=lambda v: v[2]):
            if v[2] > z + 1e-6:
                box(mat, a, b, z, v[2], -sp, 0.0)
            z = v[3]
        if z1 > z + 1e-6:
            box(mat, a, b, z, z1, -sp, 0.0)


def persiana(x0, x1, z0, z1, d=-0.05, davanzale=True, ante=2):
    """ante a stecche quasi a filo del muro, col davanzale."""
    box(BU, x0, x1, z0, z1, -0.33, -0.30)
    for i in range(ante):
        a, b = x0 + (x1 - x0) * i / ante + 0.008, x0 + (x1 - x0) * (i + 1) / ante - 0.008
        t = 0.06
        box(PS, a, a + t, z0 + 0.01, z1 - 0.01, d - 0.05, d)
        box(PS, b - t, b, z0 + 0.01, z1 - 0.01, d - 0.05, d)
        alto = z1 - z0 > 1.5
        meta = z0 + (z1 - z0) * 0.45
        for za, zb in ((z0 + 0.01, z0 + 0.11), (z1 - 0.10, z1 - 0.01)) + (((meta - 0.045, meta + 0.045),) if alto else ()):
            box(PS, a + t, b - t, za, zb, d - 0.05, d)
        for za, zb in (((z0 + 0.11, meta - 0.045), (meta + 0.045, z1 - 0.10)) if alto else ((z0 + 0.11, z1 - 0.10),)):
            n = max(2, round((zb - za) / 0.115))
            for k in range(n):
                z = za + (zb - za) * k / n
                wedge(PS, a + t, b - t, [(d - 0.045, z), (d - 0.006, z), (d - 0.03, z + (zb - za) / n), (d - 0.045, z + (zb - za) / n)])
    if davanzale:
        box(GC, x0 - 0.16, x1 + 0.16, z0 - 0.09, z0, -0.2, 0.10)


def faretto(x, z):
    """faretto a led sul braccetto."""
    box(FE, x - 0.03, x + 0.03, z - 0.10, z - 0.04, 0.0, 0.30)
    wedge(FE, x - 0.19, x + 0.19, [(0.24, z - 0.02), (0.30, z + 0.20), (0.37, z + 0.18), (0.31, z - 0.04)])


def filo(x, z0, z1, d=0.0, dx=0.0):
    """cavo o tubicino che scende lungo il muro."""
    a, b = kit.P(x, z0, d), kit.P(x + dx, z1, d)
    tube(ST, (x, z0, d + 0.012), (x + dx, z1, d + 0.012), 0.016, seg=4)
    return a, b


# ---- casa dei fanalisti ----------------------------------------------------------
FIN = (3.46, 5.38)                                          # davanzale e architrave delle finestre
PORTA = (-1.55, -0.20, 2.57, 5.42)


def casa():
    # nucleo e terrazza
    terra()
    box(B, X0 + 0.3, X1 - 0.3, CO - 0.1, ZR - 0.05, Y0 + 0.3, Y1 - 0.3)
    box(TT, X0 + 0.2, X1 - 0.2, ZR - 0.05, ZR, Y0 + 0.2, Y1 - 0.2)

    # verso la piazza
    fronte("piazza")
    fin = [(-11.36, -10.30, *FIN), (-6.52, -5.50, *FIN), (3.60, 4.62, *FIN)]
    por = (8.50, 9.52, 2.57, 5.42)
    parete(B, X0, X1, ZT - 0.1, ZC - 0.3, fin + [PORTA, por])
    for v in fin:
        persiana(*v)
    persiana(PORTA[0], PORTA[1], PORTA[2], 4.72, davanzale=False)
    persiana(PORTA[0], PORTA[1], 4.75, PORTA[3], davanzale=False, ante=1)
    persiana(*por, davanzale=False)
    for x in (-11.75, 0.16, 9.98):
        faretto(x, 5.72)
    for x, dx in ((-14.15, 0.28), (-3.95, 0.12), (1.98, 0.10)):
        filo(x, ZT, ZC - 0.35, 0.0, dx)
    box(GC, 0.44, 1.03, 4.05, 4.40, 0.0, 0.03)                                        # targa
    for x in (-10.65, -5.75):                                                       # sfiati tondi a coppie
        for s in (-0.17, 0.17):
            lathe_muro(x + s, 2.84, 0.13)
    for x in (-3.68, -1.42, 1.18):                                                  # vecchi ferri dell'insegna, arrugginiti
        box(RU, x - 0.025, x + 0.025, 7.55, 8.20, 0.02, 0.07)
        tube(RU, (x, 7.95, 0.05), (x, 7.64, 0.36), 0.022, seg=4)

    # verso il mare: avancorpo sotto la torre
    fronte("mare")
    fin = [(-10.14, -9.04, *FIN), (-5.92, -4.80, *FIN), (6.77, 7.87, *FIN), (11.05, 12.10, *FIN)]
    parete(B, -X1, -AV1, ZT - 0.1, ZC - 0.3, fin[:2])
    parete(B, -AV0, -X0, ZT - 0.1, ZC - 0.3, fin[2:])
    for v in fin:
        persiana(*v)
    for x in (-10.5, 12.45):
        faretto(x, 5.72)
    for x in (4.45, 13.3, -9.9 + 1.7):
        filo(x, ZT, ZC - 0.35, 0.0, -0.12)
    fronte("mare", Y1 + AVS)
    n = (0.66, 1.22, 4.15, 5.10)
    parete(B, -AV1, -AV0, ZT - 0.1, ZC - 0.3, [n], sp=0.5)
    box(ST, *n, -0.20, -0.12)                                                        # finestrella murata
    parete(B, -AV1 - 0.02, -AV0 + 0.02, 6.72, ZC + 0.02, sp=0.3)
    kit.frame[1] += 0.10
    box(B, -AV1 - 0.10, -AV0 + 0.10, 6.72, ZC - 0.01, -0.12, 0.10)                    # fascia liscia che interrompe il cornicione

    # fianchi
    fronte("no")
    v = (-4.77, -3.68, *FIN)
    parete(B, -Y1, -Y0, ZT - 0.1, ZC - 0.3, [v])
    persiana(*v)
    box(BU, -6.18, -5.69, 3.57, 4.08, 0.0, 0.012)
    box(GC, -6.24, -5.63, 3.51, 3.57, 0.0, 0.04)
    fronte("se")
    parete(B, Y0, Y1, ZT - 0.1, ZC - 0.3)
    box(FE, -1.55, -1.45, 6.95, 7.05, 0.0, 0.22)                                      # telecamera
    kit.ball(FE, -1.50, 6.88, 0.20, 0.09, seg=6)

    # base di pietra col toro, cornicione, parapetto
    retta = rett(X0, X1, Y0, Y1)
    giro(TO, retta, [(-0.3, ZT), (0.0, ZT), (0.07, ZT - 0.03), (0.115, ZT - 0.09), (0.12, ZT - 0.15), (0.09, ZT - 0.21), (0.05, ZT - 0.24), (0.05, CO - 0.2), (-0.3, CO - 0.2)])
    giro(TO, rett(AV0, AV1, Y1 - 0.4, Y1 + AVS), [(-0.1, ZT), (0.0, ZT), (0.07, ZT - 0.03), (0.115, ZT - 0.09), (0.12, ZT - 0.15), (0.09, ZT - 0.21), (0.05, ZT - 0.24), (0.05, CO - 0.2), (-0.1, CO - 0.2)])
    giro(GC, retta, [(-0.3, ZC + 0.05), (0.0, ZC + 0.05), (0.42, ZC + 0.01), (0.435, ZC - 0.01), (0.435, ZC - 0.08), (0.38, ZC - 0.10)] + [
        (0.17 + 0.20 * (1 - math.sin(t * math.pi / 8)), ZC - 0.32 + 0.21 * (1 - math.cos((4 - t) * math.pi / 8)) ** 0.8) for t in range(1, 5)] + [
        (0.15, ZC - 0.36), (0.0, ZC - 0.39), (-0.3, ZC - 0.39)])
    giro(B, retta, [(0.0, ZC), (0.0, ZP - 0.06), (-0.34, ZP - 0.06), (-0.34, ZC)])
    giro(GC, retta, [(0.03, ZP - 0.07), (0.03, ZP - 0.01), (0.0, ZP), (-0.34, ZP), (-0.37, ZP - 0.01), (-0.37, ZP - 0.07)])
    giro(ST, retta, [(-0.02, 6.80), (0.006, 6.80), (0.006, 6.82), (-0.02, 6.82)])       # il cavo che gira tutto attorno
    terra()
    for x, y in ((-12.7, 7.9), (12.0, 7.7), (12.1, 10.0 - 0.9)):                        # sfiati sulla terrazza
        lathe(ZN, x, y, ZR - 0.02, [(0.0, 0.10), (0.40, 0.10), (0.42, 0.19), (0.52, 0.17), (0.60, 0.02)], seg=8)


def lathe_muro(x, z, r):
    """bocchetta tonda sul muro."""
    kit.disc(GC, x, z, r, 0.0, 0.05, seg=10)
    kit.disc(BU, x, z, r * 0.62, 0.05, 0.056, seg=8)


# ---- casotti ai due lati ----------------------------------------------------------
def casotti():
    # sud-est: sotto il garage, sopra la loggia col balcone
    terra()
    box(B, X1 - 0.1, SE - 0.3, CO - 0.1, 3.35, SEB + 0.3, Y1 - 0.3)
    box(B, X1 - 0.1, SE - 0.3, 3.35, ZSE - 0.35, SEY + 1.35, Y1 - 0.3)
    box(TT, X1 - 0.1, SE - 0.2, ZSE - 0.36, ZSE - 0.30, SEY + 0.2, Y1 - 0.2)
    fronte("piazza", SEB)
    g = (13.78, 16.36, CO, 3.09)
    parete(B, X1 - 0.05, SE, CO - 0.2, ZBA, [g], sp=0.18)
    box(BU, g[0], g[1], CO, 3.09, -0.32, -0.28)
    for i in range(4):
        a, b = g[0] + (g[1] - g[0]) * i / 4 + 0.01, g[0] + (g[1] - g[0]) * (i + 1) / 4 - 0.01
        box(PS, a, b, CO + 0.02, 3.07, -0.16, -0.12)
        box(PS, a, a + 0.07, CO + 0.02, 3.07, -0.13, -0.09)
        box(PS, b - 0.07, b, CO + 0.02, 3.07, -0.13, -0.09)
        for z in (CO + 0.02, 1.9, 2.97):
            box(PS, a + 0.07, b - 0.07, z, z + 0.10, -0.13, -0.09)
    box(GC, X1 - 0.02, SE + 0.02, ZBA, ZBA + 0.05, -0.20, 0.02)
    faretto(13.62, 3.52)
    terra()
    box(B, SE - 0.18, SE, 3.3, ZBA, SEB + 0.18, SEY)                                 # fianco del balcone
    box(GC, SE - 0.2, SE + 0.02, ZBA, ZBA + 0.05, SEB + 0.2, SEY)
    box(CE, X1 - 0.05, SE - 0.15, 3.30, 3.38, SEB + 0.1, SEY + 1.1)
    fronte("piazza", SEY)
    box(B, 13.2, SE, 6.10, ZSE - 0.05, -0.35, 0.0)                                   # architrave della loggia
    box(B, SE - 0.33, SE, 3.3, 6.10, -0.35, 0.0)
    fronte("piazza", SEY + 1.05)
    v = (14.18, 15.42, 4.47, 5.73)
    parete(B, 13.2, SE, 3.3, 6.15, [v])
    persiana(*v, davanzale=False)
    terra()
    box(B, X1 - 0.05, SE - 0.05, 6.08, 6.16, SEY + 0.3, SEY + 1.4)                   # soffitto della loggia

    fronte("se", SE)
    bas = [(2.62, 3.30, 2.20, 2.86), (8.50, 9.20, 2.20, 2.86)]
    parete(B, SEB + 0.18, Y1, CO - 0.2, 3.32, bas)
    parete(B, SEY, Y1, 3.32, ZSE - 0.05)
    for v in bas:
        persiana(*v, davanzale=False, ante=1)
    tube(RA, (5.92, CO, 0.16), (5.92, 7.45, 0.16), 0.10, seg=8)
    lathe(RA, 5.92, 0.16, 7.40, [(0.0, 0.10), (0.02, 0.155), (0.34, 0.155), (0.38, 0.12), (0.38, 0.02)], seg=8)
    tube(ST, (5.45, CO, 0.07), (5.45, 6.30, 0.07), 0.045, seg=6)
    for z in (1.6, 3.2, 4.8, 6.2):
        box(ZN, 5.38, 6.06, z, z + 0.04, 0.0, 0.18)
    fronte("mare")
    v, w = (-14.97, -14.05, 4.27, 5.60), (-15.52, -14.34, 1.90, 2.86)
    parete(B, -SE, -X1, CO - 0.2, ZSE - 0.05, [v, w])
    persiana(*v)
    persiana(*w, davanzale=False)
    giro(B, rett(X1 - 0.3, SE, SEY, Y1), [(0.0, ZSE - 0.35), (0.0, ZSE - 0.05), (-0.2, ZSE - 0.05), (-0.2, ZSE - 0.35)])
    giro(GC, rett(X1 - 0.3, SE, SEY, Y1), [(0.03, ZSE - 0.06), (0.03, ZSE), (-0.22, ZSE), (-0.22, ZSE - 0.06)])
    fronte("se", SE)                                                                 # il lume a collo d'oca sullo spigolo
    tube(FE, (3.9, ZSE - 0.1, -0.1), (3.9, ZSE + 0.32, -0.02), 0.03, seg=5)
    tube(FE, (3.9, ZSE + 0.32, -0.02), (3.9, ZSE + 0.52, 0.22), 0.045, seg=5)

    # nord-ovest: basso, a filo col muro verso il mare
    terra()
    box(B, NO + 0.3, X0 + 0.1, CO - 0.1, ZNO - 0.3, NOY + 0.3, Y1 - 0.3)
    box(TT, NO + 0.2, X0 + 0.1, ZNO - 0.24, ZNO - 0.18, NOY + 0.2, Y1 - 0.2)
    fronte("mare")
    v = (15.93, 16.68, 3.45, 4.32)
    parete(B, -X0, -NO, CO - 0.2, ZNO - 0.05, [v])
    persiana(*v, ante=1)
    fronte("no", NO)
    p = (-8.6, -7.75, CO + 0.05, 2.85)
    parete(B, -Y1, -NOY, CO - 0.2, ZNO - 0.05, [p])
    persiana(*p, davanzale=False, ante=1)
    fronte("piazza", NOY)
    parete(B, NO, X0, CO - 0.2, ZNO - 0.05)
    giro(B, rett(NO, X0 + 0.3, NOY, Y1), [(0.0, ZNO - 0.25), (0.0, ZNO - 0.05), (-0.18, ZNO - 0.05), (-0.18, ZNO - 0.25)])
    giro(GC, rett(NO, X0 + 0.3, NOY, Y1), [(0.03, ZNO - 0.06), (0.03, ZNO), (-0.2, ZNO), (-0.2, ZNO - 0.06)])
    fronte("no", NO)
    for y in (-10.2, -8.3, -6.45):
        tube(FE, (y, ZNO - 0.02, -0.12), (y, ZNO + 0.38, -0.12), 0.018, seg=4)
    tube(FE, (-10.2, ZNO + 0.38, -0.12), (-6.45, ZNO + 0.38, -0.12), 0.018, seg=4)


# ---- scale ------------------------------------------------------------------------
def scale(sol):
    n = 10
    alz = (PORTA[2] - CO) / n
    # alla porta: rampa dritta fra due parapetti
    a, b, y1, y2 = -2.12, 0.02, -2.95, -6.10
    terra()
    box(CE, a, b, CO - 0.2, PORTA[2] - 0.02, y1, Y0 + 0.02)
    for i in range(1, n):
        box(CE, a, b, CO - 0.2, PORTA[2] - alz * i, y1 + (y2 - y1) * i / (n - 1), y1 + (y2 - y1) * (i - 1) / (n - 1))
    fronte("se", 0.0)
    par = [(Y0 + 0.02, CO - 0.2), (Y0 + 0.02, 3.42), (y1, 3.42), (-6.22, 1.70), (-6.22, CO - 0.2)]
    for x0 in (a - 0.22, b):
        prism(B, par, x0, x0 + 0.22)
        prism(GC, [(Y0 + 0.02, 3.42), (Y0 + 0.02, 3.47), (y1 - 0.01, 3.47), (-6.26, 1.745), (-6.26, 1.69), (y1, 3.41)], x0 - 0.03, x0 + 0.25)
    # alla seconda porta: rampa lungo il muro, parapetto solo fuori
    c0, c1, c2, f = 8.25, 9.80, 13.02, -2.98
    fronte("piazza", 0.0)
    box(CE, c0, c1, CO - 0.2, PORTA[2] - 0.02, -Y0 - 0.02, -f - 0.05)
    for i in range(1, n):
        box(CE, c1 + (c2 - c1) * (i - 1) / (n - 1), c1 + (c2 - c1) * i / (n - 1), CO - 0.2, PORTA[2] - alz * i, -Y0 - 0.02, -f - 0.05)
    prism(B, [(c0 - 0.2, CO - 0.2), (c2 + 0.1, CO - 0.2), (c2 + 0.1, 1.50), (c1 - 0.1, 3.38), (c0 - 0.2, 3.38)], -f - 0.05, -f + 0.15)
    prism(GC, [(c2 + 0.13, 1.48), (c2 + 0.13, 1.535), (c1 - 0.09, 3.43), (c0 - 0.23, 3.43), (c0 - 0.23, 3.37), (c1 - 0.11, 3.37)], -f - 0.08, -f + 0.18)
    box(B, c0 - 0.2, c0, CO - 0.2, 3.38, -Y0 - 0.02, -f - 0.05)
    box(GC, c0 - 0.23, c0 + 0.03, 3.37, 3.43, -Y0 - 0.02, -f - 0.08)

    def urti():
        fronte("se", 0.0)
        prism(CE, [(Y0, CO - 0.2), (Y0, PORTA[2]), (y1, PORTA[2]), (y2, CO), (y2, CO - 0.2)], a, b)
        for x0 in (a - 0.22, b):
            prism(B, par, x0, x0 + 0.22)
        fronte("piazza", 0.0)
        prism(CE, [(c0, CO - 0.2), (c2, CO - 0.2), (c2, CO), (c1, PORTA[2]), (c0, PORTA[2])], -Y0, -f)
        prism(B, [(c0 - 0.2, CO - 0.2), (c2 + 0.1, CO - 0.2), (c2 + 0.1, 1.50), (c1 - 0.1, 3.38), (c0 - 0.2, 3.38)], -f - 0.05, -f + 0.15)
        box(B, c0 - 0.2, c0, CO - 0.2, 3.38, -Y0, -f)
    solo_urto(urti)


# ---- torre ------------------------------------------------------------------------
KA = math.cos(math.pi / 8)                                  # dal raggio allo spigolo a quello a metà faccia


def raggio(z):
    return 2.835 - 0.0450 * (z - 8.0)


def ott(z, r):
    return [(TX + r * math.cos(math.pi / 8 + k * math.pi / 4), TY + r * math.sin(math.pi / 8 + k * math.pi / 4), z) for k in range(8)]


def ottagono(mat, prof):
    """solido ottagonale: prof = [(z, raggio allo spigolo)] dal basso in alto, chiuso sopra e sotto."""
    v = [p for z, r in prof for p in ott(z, r)]
    n = len(prof)
    kit.add(mat, v, [[8 * j + i, 8 * j + (i + 1) % 8, 8 * j + 8 + (i + 1) % 8, 8 * j + 8 + i] for j in range(n - 1) for i in range(8)]
            + [list(range(7, -1, -1)), [8 * (n - 1) + i for i in range(8)]])


def faccia(gradi):
    """piano inclinato di una faccia della torre: rende p(u, z, dentro)."""
    a = math.radians(gradi)
    nx, ny = math.cos(a), math.sin(a)

    def p(u, z, dentro=0.0):
        r = raggio(z) * KA - dentro
        return (TX + nx * r - ny * u, TY + ny * r + nx * u, z)
    return p


def lastra_inclinata(mat, p, u0, u1, z0, z1, d0, d1, bordo=(False, False)):
    """pezzo di muro sul piano inclinato; i bordi segnati arrivano allo spigolo con la faccia accanto."""
    v = []
    for d in (d0, d1):
        for z in (z0, z1):
            h = raggio(z) * math.sin(math.pi / 8)
            h -= d * math.tan(math.pi / 8)                    # verso il centro la faccia si stringe
            a, b = -h if bordo[0] else u0, h if bordo[1] else u1
            v += [p(a, z, d), p(b, z, d)]
    kit.add(mat, v, [[0, 1, 3, 2], [5, 4, 6, 7], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


VANI = [(-0.50, 0.50, ZR, 10.05), (-0.24, 0.24, 12.23, 12.97), (-0.25, 0.25, 15.17, 15.93), (-0.32, 0.32, 16.95, 18.87)]


def torre():
    terra()
    z0, z1, sp = ZR - 0.05, 20.42, 0.35
    for k in range(8):
        g = 45 * k
        mat = BM if g in (90, 135) else B                   # il lato che prende il vento di mare è il più macchiato
        p = faccia(g)
        if g != 270:
            lastra_inclinata(mat, p, 0, 0, z0, z1, 0.0, sp, (True, True))
            continue
        z = z0
        for a, b, za, zb in VANI:                           # faccia verso la piazza, con porticina e tre finestre
            if za > z + 1e-6:
                lastra_inclinata(mat, p, 0, 0, z, za, 0.0, sp, (True, True))
            lastra_inclinata(mat, p, 0, a, za, zb, 0.0, sp, (True, False))
            lastra_inclinata(mat, p, b, 0, za, zb, 0.0, sp, (False, True))
            lastra_inclinata(BU, p, a, b, za, zb, sp - 0.05, sp)
            z = zb
        lastra_inclinata(mat, p, 0, 0, z, z1, 0.0, sp, (True, True))
        a, b, za, zb = VANI[0]
        lastra_inclinata(PS, p, a, b, za, zb - 0.02, 0.20, 0.24)
        for a, b, za, zb in VANI[1:]:                       # infissi scuri; quella alta ha la ringhierina
            m, t = (za + zb) / 2, 0.035
            for u0, u1, w0, w1 in ((a, a + t, za, zb), (b - t, b, za, zb), (-t / 2, t / 2, za, zb), (a, b, zb - t, zb), (a, b, za, za + t)):
                lastra_inclinata(PS, p, u0, u1, w0, w1, 0.24, 0.28)
        a, b, za, zb = VANI[3]
        for i in range(7):
            u = a + (b - a) * i / 6
            lastra_inclinata(FE, p, u - 0.011, u + 0.011, za + 0.04, za + 0.98, 0.05, 0.07)
        for w in (za + 0.06, za + 0.96):
            lastra_inclinata(FE, p, a, b, w, w + 0.025, 0.045, 0.075)

    for z in (10.05, 14.09, 15.92):                         # riprese d'intonaco
        ottagono(ST, [(z - 0.012, raggio(z) + 0.007), (z + 0.012, raggio(z) + 0.007)])
    for g, u in ((315, -0.05), (315, 0.06), (225, 0.02), (135, 0.0), (45, -0.15)):       # cavi del parafulmine
        p = faccia(g)
        lastra_inclinata(ST, p, u - 0.011, u + 0.011, ZR, 20.4, -0.018, 0.02)
    p = faccia(180)                                         # la crepa stuccata in diagonale
    a, b = p(-0.95, 14.6, -0.004), p(0.55, 15.9, -0.004)
    kit.add(FE, [(x + ox, y, z + oz) for x, y, z in (a, b) for ox, oz in ((0, -0.03), (-0.012, 0), (0, 0.03), (0.03, 0))],
            [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0], [4, 5, 6, 7]])

    # capitello: listello, collo, gola, lastrone del ballatoio
    ottagono(GC, [(20.38, 2.0), (20.40, 2.295), (20.44, 2.33), (20.50, 2.335), (20.60, 2.385), (20.66, 2.39), (20.67, 2.0)])
    ottagono(B, [(20.60, 2.0), (20.61, 2.325), (21.33, 2.325), (21.335, 2.0)])
    ottagono(GC, [(21.31, 2.0), (21.32, 2.345), (21.37, 2.35), (21.45, 2.375), (21.54, 2.43), (21.62, 2.51), (21.68, 2.60), (21.72, 2.70), (21.735, 2.76),
                  (21.79, 2.77), (21.80, 2.82), (21.86, 2.83), (21.87, 2.0)])
    ottagono(GC, [(21.84, 2.0), (21.85, 2.86), (21.92, 2.904), (22.40, 2.904), (22.459, 2.87), (22.46, 0.5)])

    # tamburo e lanterna
    lathe(B, TX, TY, 0.0, [(22.40, 1.25), (23.66, 1.25), (23.68, 1.28), (23.74, 1.28), (23.75, 0.3)], seg=24)
    for i in range(24):                                     # bocchette d'aria sotto i vetri
        g = scultura.volto(TX, TY, 2 * math.pi * (i + 0.5) / 24)
        box(BU, -0.10, 0.10, 23.75, 23.90, 1.10, 1.235)
        kit.frame[:] = g
    lathe(ZN, TX, TY, 0.0, [(23.74, 1.18), (23.90, 1.18), (23.905, 1.25), (23.95, 1.25), (23.96, 0.96), (23.97, 0.3)], seg=24)
    g = scultura.volto(TX, TY, math.radians(180 + 48))        # portello
    box(ZN, -0.26, 0.26, 22.62, 23.45, 1.15, 1.275)
    box(FE, 0.14, 0.18, 22.98, 23.08, 1.27, 1.31)
    kit.frame[:] = g
    n = 8
    pt = lambda i, r, z: (TX + r * math.cos(i * 2 * math.pi / n), z, TY + r * math.sin(i * 2 * math.pi / n))
    for i in range(n):
        tube(FE, pt(i, 0.98, 23.94), pt(i, 0.98, 24.88), 0.022, seg=5)
        for z in (23.97, 24.80):
            tube(FE, pt(i, 0.97, z), pt(i + 0.5, 0.97, z), 0.018, seg=4)
            tube(FE, pt(i + 0.5, 0.97, z), pt(i + 1, 0.97, z), 0.018, seg=4)
        tube(FE, pt(i + 0.5, 1.20, 23.92), pt(i + 0.5, 1.17, 24.80), 0.012, seg=4)       # tiranti fuori dai vetri
        tube(FE, pt(i + 0.5, 1.02, 24.92), pt(i + 0.5, 1.02, 25.28), 0.014, seg=4)       # corrimano sul tetto
        tube(FE, pt(i + 0.5, 1.02, 25.20), pt(i + 1.5, 1.02, 25.20), 0.012, seg=4)
        tube(FE, pt(i + 0.5, 1.02, 25.20), pt(i + 0.5, 0.20, 25.62), 0.012, seg=4)
    lathe(FE, TX, TY, 0.0, [(23.96, 0.16), (24.02, 0.24), (24.05, 0.24), (24.06, 0.02)], seg=12)
    prof = []
    for i in range(6):                                      # lente ad anelli
        z, r = 24.06 + 0.095 * i, 0.255 + 0.045 * math.sin(math.pi * (i + 0.5) / 6)
        prof += [(z, r - 0.03), (z + 0.045, r + 0.02), (z + 0.09, r - 0.03)]
    lathe(LE, TX, TY, 0.0, prof, seg=14)
    lathe(FE, TX, TY, 0.0, [(24.62, 0.27), (24.68, 0.27), (24.72, 0.10), (24.90, 0.05)], seg=12)
    lathe(ZN, TX, TY, 0.0, [(24.70, 1.13), (24.70, 1.165), (24.86, 1.185), (24.90, 1.18), (24.90, 0.90), (24.86, 1.12)], seg=24)
    lathe(ZN, TX, TY, 0.0, [(24.86, 1.12), (24.895, 1.17), (25.02, 0.95), (25.16, 0.66), (25.29, 0.36), (25.36, 0.24), (25.38, 0.215), (25.70, 0.215),
                            (25.705, 0.25), (25.75, 0.25), (25.78, 0.02)], seg=24)

    # ringhiera
    r = 2.10
    a = [ott(0, r)[k][:2] for k in range(8)]
    for k in range(8):
        (xa, ya), (xb, yb) = a[k], a[(k + 1) % 8]
        tube(FE, (xa, 22.44, ya), (xa, 23.46, ya), 0.026, seg=5)
        for z in (22.56, 23.45):
            tube(FE, (xa, z, ya), (xb, z, yb), 0.018, seg=4)
        for i in range(1, 12):
            t = i / 12
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            tube(ZN, (x, 22.56, y), (x, 23.45, y), 0.010, seg=4)
    x, y = a[5]                                             # antenna a stilo sullo spigolo verso la piazza
    tube(ZN, (x, 23.0, y), (x, 23.75, y), 0.025, seg=5)
    tube(ZN, (x, 23.75, y), (x, 26.6, y), 0.010, seg=4)


# ---- recinto e cortile --------------------------------------------------------------
def muretto(p, q, seme, cima, varco=None, paletti=5.0):
    """un lato del recinto da p a q (fuori a destra): muro vecchio con la cima un po' ondulata e i paletti arrugginiti."""
    h = kit.set_frame(p, q)
    r = random.Random(seme)
    alta = lambda x: cima[0] + (cima[1] - cima[0]) * ((x + h) / (2 * h) if len(cima) == 2 else float(x > 0))
    pezzi = [(-h, h)] if not varco else [(-h, varco[0]), (varco[1], h)]
    for a, b in pezzi:
        n = max(1, round((b - a) / 2.3))
        xs = [a + (b - a) * i / n for i in range(n + 1)]
        zs = [alta(x) + (r.uniform(-0.04, 0.04) if 0 < i < n else 0.0) for i, x in enumerate(xs)]
        v = []
        for x, z in zip(xs, zs):
            v += [kit.P(x, -FO, 0.04), kit.P(x, z - 0.05, 0.0), kit.P(x, z, -0.07), kit.P(x, z, -SP + 0.07), kit.P(x, z - 0.05, -SP), kit.P(x, -FO, -SP)]
        f = []
        for i in range(n):
            f += [[6 * i + k, 6 * i + 6 + k, 6 * i + 6 + (k + 1) % 6, 6 * i + (k + 1) % 6] for k in range(6)]
        kit.add(RE, v, f + [[0, 1, 2, 3, 4, 5], [6 * n + k for k in range(5, -1, -1)]])
    k = round(2 * h / paletti)
    for i in range(k):
        x = -h + 2 * h * (i + 0.5) / k + r.uniform(-0.15, 0.15)
        if varco and varco[0] - 0.6 < x < varco[1] + 0.6:
            continue
        box(RU, x - 0.02, x + 0.02, alta(x) - 0.1, alta(x) + 0.48, -SP / 2 - 0.02, -SP / 2 + 0.02)
    return h


def recinto(sol):
    # verso il mare: la breccia chiusa da una trave arrugginita, a 7 metri dallo spigolo
    br = -28.0
    xm = (RX0 + RX1) / 2
    muretto((RX0, RY0), (RX1, RY0), 1, (ZM, ZMD, 0), (GA0 - xm, GA1 - xm), 9.0)   # a destra del cancello è più alto
    muretto((RX1, RY0), (RX1, RY1), 2, (ZMD, ZM))
    muretto((RX1, RY1), (RX0, RY1), 3, (ZM, ZM), (-(br + 0.24) + xm, -(br - 0.24) + xm))
    x = -br + xm
    box(RU, x - 0.24, x + 0.24, -FO, ZM - 0.02, -0.26, -0.22)
    for s in (-1, 1):
        box(RU, x + s * 0.20 - 0.03, x + s * 0.20 + 0.03, -FO, ZM + 0.03, -0.24, -0.06)
    box(RE, x - 0.45, x - 0.02, ZM - 0.12, ZM + 0.10, -SP + 0.05, -0.04)
    muretto((RX0, RY1), (RX0, RY0), 4, (ZM, ZM))

    # pilastri del cancello e le due ante aperte verso l'interno
    fronte("piazza", RY0)
    for x0, x1 in ((GA0 - 0.55, GA0 + 0.05), (GA1 - 0.05, GA1 + 0.55)):
        box(RE, x0, x1, -0.9, 2.52, -0.55, 0.06)
        box(CP, x0 - 0.05, x1 + 0.05, 2.52, 2.62, -0.60, 0.11)
    for s, x in ((1, GA0 + 0.10), (-1, GA1 - 0.10)):
        kit.frame[:] = [x, RY0 + 0.45, 0.0, 1.0, float(s), 0.0]
        for u in (0.02, 2.2):
            box(FE, u, u + 0.05, 0.12, 2.0, -0.025, 0.025)
        for z in (0.12, 1.0, 1.95):
            box(FE, 0.07, 2.2, z, z + 0.05, -0.02, 0.02)
        for i in range(1, 15):
            u = 0.05 + 2.15 * i / 15
            tube(FE, (u, 0.17, 0), (u, 1.95, 0), 0.011, seg=4)

    def urti():
        terra()
        i = SP
        for x0, x1, y0, y1 in ((RX0, GA0, RY0, RY0 + i), (GA1, RX1, RY0, RY0 + i), (RX0, RX1, RY1 - i, RY1), (RX0, RX0 + i, RY0 + i, RY1 - i),
                               (RX1 - i, RX1, RY0 + i, RY1 - i)):
            box(RE, x0, x1, -FO, ZMD if y0 == RY0 and x0 == GA1 else ZM, y0, y1)
        for x in (GA0 + 0.10, GA1 - 0.10):
            box(RE, x - 0.04, x + 0.04, 0.0, 2.0, RY0 + 0.45, RY0 + 2.7)
    solo_urto(urti)


def cortile(sol):
    """il piano del cortile, più alto della strada, con la rampa del cancello; aiuole di terra, ghiaia e cemento come nell'ortofoto."""
    i = SP - 0.05
    ax0, ax1, ay0, ay1 = RX0 + i, RX1 - i, RY0 + i, RY1 - i
    fine = -18.0                                            # dove la rampa arriva al piano
    sol(True)
    terra()
    scultura.lastra(CE, [(ax0, ay0), (GA0, ay0), (GA0, fine), (GA1, fine), (GA1, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)], -0.9, CO)
    fronte("se", GA0)
    prism(CE, [(RY0 - 0.9, -0.9), (fine, -0.9), (fine, CO), (RY0 - 0.1, 0.16), (RY0 - 0.9, 0.03)], 0.0, GA1 - GA0)
    sol(False)
    terra()
    h = CO + 0.035
    for mat, p in (
            (TR, [(-20.6, ay0), (GA0 - 0.02, ay0), (GA0 - 0.02, -5.2), (-9.0, -4.6), (-20.6, -8.0)]),          # aiuola a sinistra del vialetto
            (GH, [(ax0, ay0), (-20.7, ay0), (-20.7, -8.1), (-9.0, -4.7), (-4.0, -5.1), (-4.0, -3.2), (-17.2, -3.2), (-17.2, 6.0), (-18.2, 6.2), (-18.2, 12.2), (-23.0, 12.9), (ax0, 12.9)]),
            (TR, [(ax0, 13.0), (8.9, 13.0), (8.9, ay1), (ax0, ay1)]),                                          # striscia verso il mare
            (TR, [(GA1 + 0.02, ay0), (22.0, ay0), (22.0, -9.3), (10.8, -9.3), (10.8, -11.2), (7.8, -11.2), (7.8, -15.2), (GA1 + 0.02, -15.2)]),
            (TR, [(26.0, ay0), (ax1, ay0), (ax1, -20.0), (30.6, -20.6), (28.2, -22.4)])):
        scultura.lastra(mat, p, CO - 0.05, h)
    for x, y, r in ((27.6, -7.6, 2.3), (-16.6, -13.9, 1.0), (14.7, -14.2, 1.0)):                               # aiuole tonde
        c = [(x + r * math.cos(t * math.pi / 8), y + r * math.sin(t * math.pi / 8)) for t in range(16)]
        giro(CP, c, [(0.0, CO), (0.0, h + 0.14), (0.14, h + 0.14), (0.14, CO)])
        scultura.lastra(TR, c, CO, h + 0.06)
    rng = random.Random(1897)
    for x, y, r in ((-16.6, -13.9, 1.5), (27.6, -7.6, 1.1), (14.7, -14.2, 1.3), (-10.6, -9.6, 1.0), (17.4, -15.8, 0.8), (-10.2, -21.4, 0.7), (31.0, -24.2, 1.0), (22.6, -12.6, 0.7)):
        cespuglio(rng, x, y, h, r)
    palma(-4.3, -6.9, CO, 1.75, 30)
    palma(-6.0, -6.3, CO, 0.7, 20)

    # palo dell'antenna con la traversa
    terra()
    tube(ZN, (-2.95, CO, -7.2), (-2.95, 11.45, -7.2), 0.075, 0.045, seg=7)
    tube(ZN, (-4.15, 11.30, -7.45), (-1.75, 11.55, -6.95), 0.028, seg=5)
    for x, z, y in ((-4.15, 11.30, -7.45), (-1.75, 11.55, -6.95)):
        tube(ZN, (x, z, y), (x, z - 0.16, y), 0.022, seg=4)
    solo_urto(lambda: box(ZN, -3.05, -2.85, CO, 4.0, -7.3, -7.1))


def palma(x, y, z, alta, n):
    """palma bassa: fusto corto e foglie ad arco, ognuna un solido sottile (si vede da sopra e da sotto)."""
    rng = random.Random(round(x * 10))
    terra()
    lathe(PA, x, y, z, [(0.0, 0.26), (0.1, 0.24), (alta * 0.5, 0.20), (alta * 0.85, 0.24), (alta, 0.16), (alta + 0.12, 0.03)], seg=8)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n
        lung, su = rng.uniform(1.7, 2.2), rng.uniform(0.35, 1.25)
        c, s, v, m = math.cos(a), math.sin(a), [], 5
        for k in range(m + 1):
            t = k / m
            r, q = lung * t, z + alta + su * 1.5 * t - (su + 0.75) * 1.25 * t * t
            w = 0.15 * math.sin(math.pi * min(1.0, 0.12 + t * 0.95)) + 0.015
            v += [(x + c * r - s * w, y + s * r + c * w, q - w * 0.55), (x + c * r, y + s * r, q), (x + c * r + s * w, y + s * r - c * w, q - w * 0.55), (x + c * r, y + s * r, q - 0.035)]
        kit.add(VE, v, [[4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j] for k in range(m) for j in range(4)] + [[3, 2, 1, 0], [4 * m + j for j in range(4)]])


def cespuglio(rng, x, y, z, r):
    """macchia bassa: ciuffi tondeggianti uno dentro l'altro."""
    for q, o in ((1.0, 0.0), (0.72, 0.7), (0.62, -0.65)):
        g = rng.uniform(0, 6.28)
        cx, cy, rr = x + o * r * math.cos(g), y + o * r * math.sin(g), r * q
        n, v = 9, [(cx, cy, z - rr * 0.4)]
        for zz, k in ((-0.22, 0.85), (0.35, 1.0), (0.75, 0.72)):
            v += [(cx + rr * k * rng.uniform(0.82, 1.15) * math.cos(2 * math.pi * i / n + zz), cy + rr * k * rng.uniform(0.82, 1.15) * math.sin(2 * math.pi * i / n + zz),
                   z + rr * (zz + rng.uniform(-0.06, 0.06))) for i in range(n)]
        v.append((cx, cy, z + rr * 0.98))
        f = [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)] + [[3 * n + 1, 2 * n + 1 + i, 2 * n + 1 + (i + 1) % n] for i in range(n)]
        for j in range(2):
            f += [[1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i] for i in range(n)]
        kit.add(VE, v, [t for q_ in f for t in ([q_] if len(q_) == 3 else [q_[:3], [q_[0], q_[2], q_[3]]])])


def capanno():
    """il casottino di cemento nell'angolo verso il mare: due frontoni bassi e curvi alle estremità."""
    a, b = (-33.25, 18.05), (-34.95, 16.45)                 # testata verso lo spigolo del recinto
    L = 4.95
    h = kit.set_frame(a, b)
    if (kit.frame[4] * (a[0] + 31) + kit.frame[5] * (a[1] - 14)) < 0:
        h = kit.set_frame(b, a)
    h *= 1.18                                               # la larghezza letta nella foto dalla spiaggia
    box(CP, -h, h, CO - 0.2, 2.42, -L, 0.0)
    curva = [(h * u, 2.42 + q) for u, q in ((-1, 0), (-0.86, 0.03), (-0.72, 0.13), (-0.46, 0.37), (0, 0.43), (0.46, 0.37), (0.72, 0.13), (0.86, 0.03), (1, 0))]
    for d0, d1 in ((-0.45, 0.0), (-L, -L + 0.45)):
        prism(CP, curva + [(h, 2.2), (-h, 2.2)], d0, d1)
        prism(CP, [(x * 1.09, z) for x, z in curva] + [(x * 1.09, z + 0.13) for x, z in curva[::-1]], d0 - 0.10, d1 + 0.10)
    box(CP, -h * 1.09, h * 1.09, 2.42, 2.53, -L + 0.4, -0.4)
    box(CP, -0.28, 0.28, 2.5, 2.88, -L / 2 - 0.28, -L / 2 + 0.28)
    box(BU, 0.42, 0.70, 2.12, 2.40, 0.0, 0.012)
    solo_urto(lambda: box(CP, -h, h, CO - 0.2, 2.6, -L, 0.0))
    kit.frame[:] = [kit.frame[0] - kit.frame[4] * L, kit.frame[1] - kit.frame[5] * L, -kit.frame[2], -kit.frame[3], -kit.frame[4], -kit.frame[5]]
    box(PS, -0.42, 0.42, CO, 2.25, 0.0, 0.03)


def masse():
    def f():
        terra()
        box(B, X0, X1, CO - 0.2, ZP, Y0, Y1)
        box(B, AV0, AV1, CO - 0.2, ZC, Y1, Y1 + AVS + 0.1)
        box(B, X1, SE, CO - 0.2, ZBA, SEB, Y1)
        box(B, X1, SE, ZBA, ZSE, SEY, Y1)
        box(B, NO, X0, CO - 0.2, ZNO, NOY, Y1)
        for z0, z1, r in ((ZP, 15.0, 2.7), (15.0, 21.6, 2.4), (21.6, 22.46, 2.9), (22.46, 25.4, 1.2)):
            ottagono(B, [(z0, r), (z1, r)])
    solo_urto(f)


# ---- texture disegnate --------------------------------------------------------------
def nuvole(rng, n, k):
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2
    a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-f * k)).real
    return (a - a.mean()) / a.std()


def immagine(nome, t):
    n = t.shape[0]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", ID + "_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def texture_recinto():
    """intonaco di calce vecchio: scrostature ocra dove si vede il tufo, chiazze grigie di salsedine. 256 px, senza giunte."""
    n, rng = 256, np.random.default_rng(1897)
    y, x = np.mgrid[0:n, 0:n]
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[RE]) * (1 + 0.05 * nuvole(rng, n, 900) + 0.035 * nuvole(rng, n, 40) + rng.uniform(-0.04, 0.04, (n, n)))[..., None]
    g = np.clip(0.5 * nuvole(rng, n, 500) + 0.35 * nuvole(rng, n, 30) - 0.45, 0, 0.55)[..., None]        # salsedine
    t = t * (1 - g) + np.array((0.50, 0.47, 0.42)) * g
    corsi, conci = 28, 14
    c = y * corsi // n
    fuga = ((y * corsi % n) < corsi * 1.2) | (((x + (c % 2) * n // (2 * conci)) * conci % n) < conci * 1.2)
    tufo = np.ones((n, n, 3)) * np.array((0.655, 0.55, 0.41)) * (1 + 0.10 * nuvole(rng, n, 60) + rng.uniform(-0.06, 0.06, (n, n)))[..., None]
    tufo[fuga] *= 0.86
    m = 0.7 * nuvole(rng, n, 420) + 0.6 * nuvole(rng, n, 70) + 0.3 * nuvole(rng, n, 14)
    sotto = m > 1.22
    t[(m > 0.88) & ~sotto] *= np.array((0.95, 0.91, 0.84))                                               # il primo strato, già caduto
    t = np.where(sotto[..., None], tufo, t)
    t[sotto & ~np.roll(sotto, -1, 0)] *= 0.75                # ombra sotto il bordo dell'intonaco
    return immagine(RE, t)


def texture_macchiato():
    """calce bianca annerita dalla salsedine: colature grigie dall'alto."""
    n, rng = 256, np.random.default_rng(23)
    col = nuvole(rng, n, 60)
    righe = np.repeat(nuvole(rng, n, 10)[:1], n, 0)
    s = np.clip(0.10 * nuvole(rng, n, 900) + 0.06 * col + 0.10 * righe + 0.14, 0, 0.55)[..., None]
    t = np.array(kit.COLORS[BM]) * (1 - s) + np.array((0.47, 0.475, 0.47)) * s
    return immagine(BM, t * (1 + rng.uniform(-0.03, 0.03, (n, n)))[..., None])


def texture_terra():
    """terra e erba secca, con chiazze più verdi."""
    n, rng = 256, np.random.default_rng(77)
    a, b = nuvole(rng, n, 1200), nuvole(rng, n, 60)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[TR])
    t = np.where((a + 0.4 * b > 0.6)[..., None], np.array((0.44, 0.45, 0.27)), t)
    t = np.where((a + 0.4 * b < -0.9)[..., None], np.array((0.62, 0.55, 0.42)), t)
    return immagine(TR, t * (1 + 0.06 * b + rng.uniform(-0.09, 0.09, (n, n)))[..., None])


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    casa()
    casotti()
    scale(sol)
    torre()
    recinto(sol)
    cortile(sol)
    capanno()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.30, ",".join((B, BM, GC, PS, BU, RE, CE, TR, GH, CP))
    if "bozza" not in sys.argv:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda n, v, p=0.0: ("rumore", n, v, p)
    img = scultura.pietre_texture(ID + "_", 1897, {
        B: r(256, 0.018, 0.0008), GC: r(128, 0.045, 0.004), ST: r(64, 0.05), TO: r(128, 0.06, 0.012), PS: r(64, 0.06), BU: r(64, 0.04), FE: r(64, 0.05),
        RU: r(64, 0.14, 0.03), LE: r(64, 0.03), ZN: r(64, 0.05), TT: r(128, 0.03, 0.002), CP: r(128, 0.07, 0.01), CE: r(256, 0.045, 0.004),
        GH: r(128, 0.05, 0.006), PA: ("squame", 64, 6, 6), VE: r(64, 0.15, 0.02), RA: r(64, 0.08, 0.01)})
    img[RE], img[BM], img[TR] = texture_recinto(), texture_macchiato(), texture_terra()
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for o in bpy.data.collections['Collider'].objects for p in o.data.polygons)}")
    kit.save()


if __name__ == "__main__":
    main()
