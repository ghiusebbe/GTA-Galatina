"""
Villa Arditi (Casina Cav. Giacomo Arditi) a Santa Maria di Leuca, lungomare Cristoforo Colombo (1857, ing. Giuseppe Magliola), com'è oggi: piano basso
a terrazza mezzo dentro la roccia, corpo alto con l'avancorpo e il cornicione, parapetti di carparo scuro, muro traforato sulla strada.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_arditi.blend --python Modelli/leuca_arditi.py [-- bozza]
    blender -b Modelli/leuca_arditi.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto da angoli opposti con le macchine ricostruite insieme, pianta dalla carta (Tools/sorgenti/leuca_arditi/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dalla strada), d verso la strada (0 = filo dell'avancorpo), z come nelle foto
(il marciapiede davanti alle porte basse sta a -0,92); GIU porta queste quote al terreno del gioco.
"""
import json
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import leuca_colosso as lco  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import leuca_pia as lpi  # noqa: E402
import leuca_sangiovanni as lsg  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from kit import box, lathe, tube, wedge  # noqa: E402
from leuca_daniele import lato, pavimento, piana, scatola  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, lastra, nastro, solido  # noqa: E402

ID = "leuca_arditi"
N, FILE = "lar_", "leuca_ar_"
LAT = (-1, 1)

MU, MB, CO, CA, CC, PE, PS, NE, LA, ST, SC, CI, GH, TA, FE, FF, BI = (N + n for n in (
    "muro", "muro_basso", "cornici", "carparo", "cimasa", "verde", "stecche", "nero", "lastrico", "muretto", "muretto_scuro", "marciapiede", "ghiaia", "terra", "ferro", "ferro_fine", "bianco"))
MBF, STF, PEF = N + "muro_basso_fine", N + "muretto_fine", N + "verde_fine"
GEMELLI = {FF: FE, MBF: MB, STF: ST, PEF: PE}               # spariscono da lontano: li sostituiscono forme semplici
kit.COLORS.update({
    MU: (0.790, 0.700, 0.500), MB: (0.770, 0.680, 0.480), CO: (0.750, 0.650, 0.430), CA: (0.430, 0.330, 0.205), CC: (0.270, 0.220, 0.155), PE: (0.085, 0.145, 0.100), PS: (0.085, 0.145, 0.100),
    NE: (0.030, 0.030, 0.032), LA: (0.700, 0.685, 0.640), ST: (0.540, 0.515, 0.430), SC: (0.330, 0.300, 0.235), CI: (0.600, 0.585, 0.530), GH: (0.640, 0.605, 0.530), TA: (0.330, 0.250, 0.165),
    FE: (0.120, 0.125, 0.125), BI: (0.800, 0.790, 0.750)})
kit.TILE.update({MU: 3.6, MB: 3.6, CO: 2.4, CA: 1.8, CC: 1.6, PE: 1.0, PS: 0.9, NE: 1.0, LA: 4.0, ST: 2.0, SC: 1.6, CI: 1.6, GH: 3.0, TA: 2.0, FE: 1.0, BI: 1.5})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-8.95, -5.0), (8.95, -5.0)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def _suolo(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


GIU = 0.15                                                  # differenza fra le quote delle foto e il terreno nel punto del luogo


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


def terra(x, d):
    """quota del terreno del gioco, nelle misure delle foto."""
    return _suolo(x, d) + GIU


def _prepara():
    """gli altri modelli importati portano le loro quote e i loro materiali: qui valgono questi."""
    kit.P = _punto
    gbt.FILE = ldn.FILE = lco.FILE = lsg.FILE = lpi.FILE = FILE
    lsg.BI, lsg.terra = ST, terra


_prepara()

# ---- misure --------------------------------------------------------------------------------------------------------------------------------
W, AV, DA = 8.95, 3.50, -0.72                               # corpo alto: mezza facciata, mezzo avancorpo, filo delle ali
DR, R0, R1, DN = -14.15, -3.69, 4.33, -11.95                # retro delle ali, rientranza: fianchi e fondo
ZL, ZC, ZT = 9.36, 10.30, 11.28                             # filetto, cornicione, cima dell'attico
P0, P1, DP, DB = -17.20, 17.65, 2.68, -12.60                # piano basso: fianchi, facciata, dietro
ZF, ZB, ZK, ZP = 3.95, 3.66, 4.12, 5.05                     # pavimento della terrazza, fascia di carparo, cornice, cima dei parapetti
ZS = 4.72                                                   # cima dei muri di fianco
ZM = -0.92                                                  # marciapiede davanti alle porte e cortile
FONDO = -4.2
F1, F3, WF, FS, FT = -5.76, 5.98, 0.55, 5.55, 7.70          # finestre delle ali: assi, mezza luce, davanzale, architrave
WC, FC = 0.72, 7.50                                         # portafinestra in mezzo
PORTE, WP, ZQ = (-12.88, -5.68, 0.0, 5.68, 12.98), 0.47, 1.41        # porte basse
LES = ((-17.20, -16.47), (-8.75, -8.05), (-3.30, -2.60), (2.60, 3.30), (8.05, 8.75), (16.92, 17.65))      # lesene del piano basso
BLOCCHI = ((-17.20, -13.60), (-12.15, -8.24), (-3.80, -2.70), (2.70, 3.80), (8.24, 12.15), (13.60, 17.65))
CORPO = [(0.0, DN), (R0, DN), (R0, DR), (-W, DR), (-W, DA), (-AV, DA), (-AV, 0.0), (AV, 0.0), (AV, DA), (W, DA), (W, DR), (R1, DR), (R1, DN), (0.0, DN)]
MURO = [(-36.4, 2.72), (-18.35, 2.90), (-18.10, 3.95), (-17.20, 4.18), (17.50, 3.85), (17.60, 2.60)]      # muro traforato sulla strada


def facce_corpo():
    g = CORPO[1:-1]
    return [(g[i], g[(i + 1) % len(g)]) for i in range(len(g))]


# ---- finestre e porte ------------------------------------------------------------------------------------------------------------------------
def mostra(c, w, z0, z1, l=0.115, d=0.030, sotto=True):
    """cornice piatta attorno a un vano."""
    for s in LAT:
        box(CO, *sorted((c + s * (w - 0.004), c + s * (w + l))), z0, z1, -0.05, d)
    box(CO, c - w - l, c + w + l, z1 - 0.004, z1 + l, -0.05, d)
    if sotto:
        box(CO, c - w - l - 0.03, c + w + l + 0.03, z0 - 0.09, z0, -0.20, 0.055)


def scuri(c, w, z0, z1, d, traverse=()):
    """due ante di persiana verde scuro: telaio in rilievo, stecche nella texture; da lontano una sola figura piatta."""
    for s in LAT:
        a, b = sorted((c + s * 0.006, c + s * (w - 0.006)))
        box(PS, a + 0.01, b - 0.01, z0 + 0.01, z1 - 0.01, d - 0.03, d + 0.012)
        for x0, x1 in ((a, a + 0.07), (b - 0.07, b)):
            box(PEF, x0, x1, z0, z1, d - 0.03, d + 0.030)
        for q0, q1 in [(z0, z0 + 0.14), (z1 - 0.08, z1)] + [(t - 0.04, t + 0.04) for t in traverse]:
            box(PEF, a + 0.06, b - 0.06, q0, q1, d - 0.03, d + 0.028)


def portone(c, w, z0, z1, d):
    """porta di legno verde scuro a doghe, con le bandelle."""
    box(PE, c - w, c + w, z0, z1, d - 0.05, d)
    n = max(4, round(2 * w / 0.16))
    for k in range(n):
        x = c - w + 2 * w * k / n
        box(PEF, x + 0.006, x + 2 * w / n - 0.006, z0 + 0.02, z1 - 0.02, d - 0.01, d + 0.014)
    box(NE, c - 0.007, c + 0.007, z0, z1, d, d + 0.018)
    for s in LAT:
        for z in (z0 + 0.35, z1 - 0.35):
            box(FF, *sorted((c + s * (w - 0.01), c + s * w * 0.35)), z, z + 0.05, d, d + 0.022)
    box(FF, c + 0.05, c + 0.09, (z0 + z1) / 2 - 0.12, (z0 + z1) / 2 + 0.02, d, d + 0.045)


# ---- corpo alto ------------------------------------------------------------------------------------------------------------------------------
def corpo():
    for p, q in facce_corpo():
        with lato(p, q) as m:
            o, dietro = (p[0] + q[0]) / 2, p[1] < -8 and q[1] < -8
            if p[1] == q[1] == 0.0:
                solido(MU, rett(-m, m, 2.0, 10.10), [(rett(-WC, WC, ZF + 0.03, FC), -0.22)], -0.42, 0.0)
                mostra(0.0, WC, ZF + 0.03, FC, sotto=False), scuri(0.0, WC, ZF + 0.03, FC, -0.15, (4.85, 6.55))
                box(CC, -WC - 0.02, WC + 0.02, ZF - 0.1, ZF + 0.035, -0.22, 0.04)
            elif p[1] == q[1] == DA:
                c = (F1 if o < 0 else F3) - o
                solido(MU, rett(-m, m, 2.0, 10.10), [(rett(c - WF, c + WF, FS, FT), -0.22)], -0.42, 0.0)
                mostra(c, WF, FS, FT), scuri(c, WF, FS, FT, -0.15, (6.55,))
                x0, x1 = (-m, -m + 0.60) if o < 0 else (m - 0.60, m)
                box(MU, x0, x1, 2.5, 10.10, -0.05, 0.042)   # lesena d'angolo
            elif p[0] == q[0] == -W:                        # a ponente due luci basse e larghe
                cc = [-(DR + DA) / 2 + d for d in (-10.24, -4.05)]
                solido(MU, rett(-m, m, -1.6, 10.10), [(rett(c - 0.60, c + 0.60, 6.21, 6.60), -0.25) for c in cc], -0.42, 0.0)
                for c in cc:
                    box(PE, c - 0.60, c + 0.60, 6.21, 6.60, -0.24, -0.17), box(NE, c - 0.56, c + 0.56, 6.25, 6.56, -0.18, -0.165)
                    box(PEF, c - 0.02, c + 0.02, 6.21, 6.60, -0.18, -0.15)
                    box(CO, c - 0.72, c + 0.72, 6.60, 6.68, -0.05, 0.045), box(CO, c - 0.66, c + 0.66, 6.14, 6.21, -0.20, 0.03)
                    lathe(NE, c + 0.06, 0.10, 6.78, [(0.0, 0.02), (0.02, 0.075), (0.10, 0.075), (0.13, 0.03)], seg=8)
                    tube(FF, (c + 0.06, 6.88, 0.0), (c + 0.06, 6.88, 0.10), 0.014, seg=4)
                g = -(DR + DA) / 2                          # calate dei fili
                nastro(FF, [(g - 11.20, 10.0), (g - 11.20, 7.25)], 0.022, -0.01, 0.016), nastro(FF, [(g - 10.62, 9.30), (g - 10.24, 9.12), (g - 10.18, 9.0), (g - 10.18, 6.95)], 0.020, -0.01, 0.014)
            elif p[0] == q[0] == W:                         # a levante le due finestre quadrate della foto d'epoca
                cc = [(DR + DA) / 2 - d for d in (-4.13, -10.32)]
                solido(MU, rett(-m, m, -1.6, 10.10), [(rett(c - 0.45, c + 0.45, 6.79, 7.60), -0.22) for c in cc], -0.42, 0.0)
                for c in cc:
                    mostra(c, 0.45, 6.79, 7.60), scuri(c, 0.45, 6.79, 7.60, -0.15)
            elif p[1] == q[1] and dietro and p[1] == DN:    # fondo della rientranza (stimato)
                z = terra(0.3, DN - 0.5) + 0.20
                fori = [(rett(-0.62, 0.62, z, z + 2.35), -0.25)] + [(rett(c - w, c + w, a, b), -0.22) for c, w, a, b in ((0.0, 0.60, 5.05, 7.70), (-2.45, 0.50, FS, FT), (2.45, 0.50, FS, FT))]
                solido(MU, rett(-m, m, -1.6, 10.10), fori, -0.42, 0.0)
                mostra(0.0, 0.62, z, z + 2.35, sotto=False), portone(0.0, 0.62, z, z + 2.35, -0.16)
                for c, w, a, b in ((0.0, 0.60, 5.05, 7.70), (-2.45, 0.50, FS, FT), (2.45, 0.50, FS, FT)):
                    mostra(c, w, a, b), scuri(c, w, a, b, -0.15, (6.55,))
            elif p[1] == q[1]:                              # testate delle ali verso il giardino (stimate)
                solido(MU, rett(-m, m, -1.6, 10.10), [(rett(-WF, WF, FS, FT), -0.22), (rett(-0.38, 0.38, 3.05, 3.65), -0.22)], -0.42, 0.0)
                mostra(0.0, WF, FS, FT), scuri(0.0, WF, FS, FT, -0.15, (6.55,)), mostra(0.0, 0.38, 3.05, 3.65), scuri(0.0, 0.38, 3.05, 3.65, -0.15)
            else:
                solido(MU, rett(-m, m, 2.0 if p[1] > -5 else -1.6, 10.10), [], -0.42, 0.0)


def giro_cornici():
    """pianta del corpo alto coi risalti delle lesene d'angolo della facciata."""
    e, l = 0.042, 0.60
    return [(0.0, DN), (R0, DN), (R0, DR), (-W, DR), (-W, DA + e), (-W + l, DA + e), (-W + l, DA), (-AV, DA), (-AV, 0.0), (AV, 0.0), (AV, DA), (W - l, DA), (W - l, DA + e), (W, DA + e), (W, DR), (R1, DR), (R1, DN), (0.0, DN)]


def cornicione():
    pl = giro_cornici()
    corsa(CO, pl, [(0.0, 9.06), (0.012, 9.07), (0.012, 9.25), (0.030, 9.27), (0.055, 9.31), (0.060, 9.36), (0.0, 9.38)], -0.10)
    corsa(CO, pl, [(0.0, 9.60), (0.030, 9.62), (0.045, 9.70), (0.060, 9.78), (0.110, 9.86), (0.185, 9.93), (0.235, 9.97), (0.235, 10.01), (0.290, 10.03), (0.300, 10.08), (0.300, 10.20)], -0.30)
    corsa(CC, pl, [(0.30, 10.195), (0.325, 10.205), (0.325, 10.25), (0.02, 10.315)], -0.02)
    corsa(MU, pl, [(0.0, 10.10), (0.0, 11.06)], -0.32)
    corsa(CO, pl, [(0.0, 10.93), (0.022, 10.95), (0.030, 11.03), (0.062, 11.10), (0.070, 11.16)], -0.34)
    corsa(CC, pl, [(0.070, 11.155), (0.090, 11.165), (0.090, 11.215), (0.02, 11.28)], -0.36)


def tetti():
    """davanti il lastrico sta piu' alto; lo divide da quello dietro il muretto curvo che si vede dall'aereo."""
    v = [(-W + 0.2, -5.42), (-3.45, -5.42), (-2.9, -5.62), (-2.0, -6.05), (-1.0, -6.28), (0.0, -6.35), (1.0, -6.28), (2.0, -6.05), (2.9, -5.62), (3.45, -5.42), (W - 0.2, -5.42)]
    davanti = v + [(W - 0.2, DA - 0.2), (AV - 0.1, DA - 0.2), (AV - 0.1, -0.2), (-AV + 0.1, -0.2), (-AV + 0.1, DA - 0.2), (-W + 0.2, DA - 0.2)]
    dietro = [(-W + 0.2, DR + 0.2), (R0 - 0.2, DR + 0.2), (R0 - 0.2, DN + 0.2), (R1 + 0.2, DN + 0.2), (R1 + 0.2, DR + 0.2), (W - 0.2, DR + 0.2)] + v[::-1]
    for pl, z in ((davanti, 10.52), (dietro, 9.42)):
        lastra(LA, pl, z - 0.4, z)
    for i, (p, q) in enumerate(zip(v[:-1], v[1:])):
        lsg.muretto(1, p, q, 0.22, 9.3, *((10.62, 10.62) if i == 0 else (10.90, 10.90)), mat=MU)
    box(BI, -8.35, -7.55, 9.4, 10.55, -7.95, -7.05), box(LA, -7.50, -6.15, 9.4, 9.95, -7.85, -6.95), box(NE, -7.42, -6.23, 9.94, 9.965, -7.77, -7.03)     # vasca e lucernario
    # comignolo a ponente, dietro
    x, d = -W + 0.33, -13.28
    box(MU, x - 0.27, x + 0.27, 10.9, 12.20, d - 0.27, d + 0.27)
    corsa(CO, [(x, d - 0.27), (x - 0.27, d - 0.27), (x - 0.27, d + 0.27), (x + 0.27, d + 0.27), (x + 0.27, d - 0.27), (x, d - 0.27)], [(0.0, 12.08), (0.03, 12.10), (0.03, 12.17), (0.0, 12.19)], -0.1)
    for a in LAT:
        for b in LAT:
            box(MU, x + a * 0.21 - 0.06, x + a * 0.21 + 0.06, 12.19, 12.40, d + b * 0.21 - 0.06, d + b * 0.21 + 0.06)
    box(NE, x - 0.18, x + 0.18, 12.19, 12.39, d - 0.18, d + 0.18)
    box(CO, x - 0.40, x + 0.40, 12.38, 12.46, d - 0.40, d + 0.40)
    v = [kit.P(x + a * 0.34, 12.46, d + b * 0.34) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(x, 12.80, d)]
    kit.add(CO, v, [[1, 0, 4], [2, 1, 4], [3, 2, 4], [0, 3, 4]])
    x, d = -7.95, -9.1                                      # antenna
    tube(FE, (x, 9.4, d), (x, 14.1, d), 0.022, seg=5)
    tube(FF, (x - 1.40, 14.0, d), (x + 1.25, 14.0, d), 0.012, seg=4), tube(FF, (x - 0.60, 13.52, d), (x + 0.60, 13.52, d), 0.010, seg=4)
    for u, l in ((-1.35, 0.35), (-0.95, 0.30), (-0.5, 0.28), (0.45, 0.26), (0.85, 0.26), (1.05, 0.24), (1.2, 0.34)):
        tube(FF, (x + u, 14.0, d - l), (x + u, 14.0, d + l), 0.007, seg=3)


# ---- piano basso con la terrazza ---------------------------------------------------------------------------------------------------------------
PW, PZ0, PZ1 = -8.87, -0.75, 1.75                           # portone della scuderia a ponente: asse (d), soglia, cima


def basso():
    with lato((P0, DP), (P1, DP)) as m:
        o = (P0 + P1) / 2
        fori = [(rett(c - o - WP, c - o + WP, ZM + 0.05, ZQ), -0.26) for c in PORTE]
        solido(MB, rett(-m, m, FONDO, ZB + 0.02), fori, -0.45, 0.0)
        for a, b in LES:
            box(MB, a - o, b - o, FONDO, ZB, -0.05, 0.040)
        for c in PORTE:
            mostra(c - o, WP, ZM + 0.05, ZQ, 0.105, 0.030, False), scuri(c - o, WP, ZM + 0.05, ZQ, -0.17, (0.10,))
            box(CC, c - o - WP - 0.05, c - o + WP + 0.05, ZM - 0.2, ZM + 0.055, -0.26, 0.10)
    with lato((P0, DB), (P0, DP)) as m:                     # fianco a ponente, sul cortile
        o = (DB + DP) / 2
        c = -1.74 - o
        arco = [(c - 0.34, 1.72), (c + 0.34, 1.72), (c + 0.34, 3.52), (c + 0.18, 3.60), (c, 3.63), (c - 0.18, 3.60), (c - 0.34, 3.52)]
        g = PW - o
        solido(MB, [(-m, FONDO), (m, FONDO), (m, ZB + 0.02), (m - 0.47, ZB + 0.02), (m - 0.47, ZS), (-m, ZS)], [(arco, -0.30), (rett(g - 1.36, g + 1.36, PZ0, PZ1), -0.30)], -0.30, 0.0)
        box(NE, c - 0.33, c + 0.33, 1.74, 3.62, -0.29, -0.24)
        for k in range(5):                                  # inferriata nella meta' bassa
            x = c - 0.34 + 0.68 * (k + 0.5) / 5
            box(FF, x - 0.008, x + 0.008, 1.73, 2.62, -0.09, -0.074)
        box(FE, c - 0.34, c + 0.34, 2.60, 2.635, -0.10, -0.065), box(CO, c - 0.42, c + 0.42, 1.65, 1.72, -0.28, 0.04)
        mostra(g, 1.36, PZ0, PZ1, 0.12, 0.03, False), portone(g, 1.36, PZ0, PZ1, -0.18)
        box(MB, m - 0.55, m, FONDO, ZB, -0.05, 0.030)
        corsa(CO, [(-m, 0.0), (m - 0.52, 0.0)], [(0.0, ZS - 0.10), (0.035, ZS - 0.09), (0.045, ZS - 0.02), (0.0, ZS + 0.03)], -0.31)
    with lato((P1, DP), (P1, DB)) as m:                     # fianco a levante
        solido(MB, [(-m, FONDO), (m, FONDO), (m, ZS), (-m + 0.47, ZS), (-m + 0.47, ZB + 0.02), (-m, ZB + 0.02)], [], -0.30, 0.0)
        box(MB, -m, -m + 0.55, FONDO, ZB, -0.05, 0.030)
        corsa(CO, [(-m + 0.52, 0.0), (m, 0.0)], [(0.0, ZS - 0.10), (0.035, ZS - 0.09), (0.045, ZS - 0.02), (0.0, ZS + 0.03)], -0.31)
    for x0, x1 in ((P0, -W + 0.02), (W - 0.02, SX - 1.12), (SX + 1.12, P1)):           # verso il giardino: muretto, interrotto dalla scala
        box(MB, x0, x1, FONDO, ZS, DB, DB + 0.30)
        box(CO, x0, x1, ZS - 0.02, ZS + 0.03, DB - 0.03, DB + 0.33)
    box(MB, SX - 1.13, SX + 1.13, FONDO, ZF, DB, DB + 0.30)
    for pl in ([(P0 + 0.25, DB + 0.25), (-W + 0.1, DB + 0.25), (-W + 0.1, DA), (-AV + 0.1, DA), (-AV + 0.1, -0.1), (AV - 0.1, -0.1), (AV - 0.1, DA), (W - 0.1, DA), (W - 0.1, DB + 0.25), (P1 - 0.25, DB + 0.25), (P1 - 0.25, DP - 0.15), (P0 + 0.25, DP - 0.15)],):
        lastra(LA, pl, ZF - 0.35, ZF)


def fascia():
    """fascia e cornice di carparo scuro sul davanti, coi parapetti a blocchi e la ringhiera dietro."""
    g, r = 0.55, 0.50
    pl = [(P0, DP - r), (P0, DP), (LES[0][1], DP), (P1 + LES[0][0] - LES[0][1], DP), (P1, DP), (P1, DP - r)]
    corsa(CA, pl, [(0.045, ZB), (0.050, ZB + 0.01), (0.050, ZB + 0.20), (0.075, ZB + 0.215), (0.085, ZB + 0.25)], -0.40)
    corsa(CC, pl, [(0.085, ZB + 0.245), (0.105, ZB + 0.26), (0.150, ZB + 0.32), (0.200, ZB + 0.36), (0.215, ZB + 0.40), (0.215, ZB + 0.44), (0.0, ZK + 0.02)], -0.40)
    for i, (a, b) in enumerate(BLOCCHI):
        s, piccolo = -1 if a < 0 else 1, b - a < 1.5
        box(CA, a, b, ZK - 0.05, 4.89, DP - 0.36, DP)
        u, v = (a, b) if piccolo else (a + (0.0 if i in (0,) else 0.28), b - (0.0 if i == 5 else 0.28))
        e = 0.055
        corsa(CC, [((u + v) / 2, DP - 0.36), (u, DP - 0.36), (u, DP), (v, DP), (v, DP - 0.36), ((u + v) / 2, DP - 0.36)], [(0.0, 4.87), (0.02, 4.885), (e, 4.93), (e, 5.00), (0.0, ZP)], -0.179)
        if not piccolo:                                     # giunti fra i conci
            n = round((b - a) / 0.75)
            for k in range(1, n):
                x = a + (b - a) * k / n + 0.03 * math.sin(3 * k + i)
                box(CC, x - 0.007, x + 0.007, ZK + 0.02, 4.86, DP - 0.02, DP + 0.004)
    d = 2.16                                                # ringhiera di ferro, continua dietro i blocchi
    for z, q in ((5.06, 0.018), (4.50, 0.012)):
        for k in range(4):
            a, b = [P0 + 0.32 + (P1 - P0 - 0.64) * (k + t) / 4 for t in (0, 1)]
            tube(FE, (a, z, d), (b, z, d), q, seg=5)
    n = 24
    for k in range(n + 1):
        x = P0 + 0.32 + (P1 - P0 - 0.64) * k / n
        box(FF if k % 2 else FE, x - 0.014, x + 0.014, ZF, 5.06, d - 0.014, d + 0.014)


def lampade():
    """due bracci di ferro ai lati della portafinestra."""
    for x in (-2.55, 2.85):
        box(FE, x - 0.07, x + 0.07, 6.00, 6.44, 0.0, 0.035)
        nastro_d(x, [(0.03, 6.12), (0.16, 6.24), (0.32, 6.22), (0.46, 6.12), (0.60, 6.13), (0.68, 6.24)], 0.030)
        nastro_d(x, [(0.03, 6.36), (0.14, 6.38), (0.20, 6.30), (0.14, 6.25), (0.09, 6.29)], 0.022)
        lathe(FE, x, 0.68, 6.24, [(0.0, 0.035), (0.03, 0.085), (0.08, 0.10), (0.15, 0.125), (0.17, 0.06), (0.21, 0.02)], seg=8)


def nastro_d(x, pt, l):
    """ferro piatto curvo che esce dal muro: pt = [(d, z)]."""
    for (d0, z0), (d1, z1) in zip(pt, pt[1:]):
        t = math.hypot(d1 - d0, z1 - z0)
        nd, nz = -(z1 - z0) / t * l / 2, (d1 - d0) / t * l / 2
        kit.add(FF, [kit.P(x + e, z, d) for e in (-0.012, 0.012) for d, z in ((d0 + nd, z0 + nz), (d1 + nd, z1 + nz), (d1 - nd, z1 - nz), (d0 - nd, z0 - nz))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4] for i in range(4)])


SX, NG = 13.75, 9                                           # scala dal giardino alla terrazza (stimata: dall'aereo si vede il varco nel parapetto)


def scalinata():
    """la quota di ogni gradino: [(d di fuori, z)]."""
    d1 = DB - 0.30 * NG
    zt = terra(SX, d1 - 0.2) + 0.04
    return [(DB - 0.30 * (k + 1), ZF - (ZF - zt) * (k + 1) / (NG + 1)) for k in range(NG)]


def scala():
    for d, z in scalinata():
        box(CI, SX - 1.0, SX + 1.0, FONDO, z - 0.04, d + 0.02, DB + 0.02)
        box(LA, SX - 1.0, SX + 1.0, z - 0.045, z, d, DB + 0.02)
    g = scalinata()
    for s in LAT:
        wedge(MB, *sorted((SX + s * 0.98, SX + s * 1.13)), [(DB + 0.02, FONDO), (DB + 0.02, ZS), (g[-1][0], g[-1][1] + 0.72), (g[-1][0] - 0.12, g[-1][1] + 0.72), (g[-1][0] - 0.12, FONDO)])


# ---- strada, cortile, giardino ------------------------------------------------------------------------------------------------------------------
def liscio(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def zc(x, d):
    """pavimento del cortile: piano a ZM accanto alla casa, scende al cancello e segue il terreno piu' in alto."""
    t = terra(x, d) + 0.04
    alto = max(t, ZM)
    return t + (alto - t) * liscio((x + 36.4) / 7.4)


FES = [(0.046 * math.cos(math.pi * k / 4), (-0.348 if k <= 4 else -0.652) + 0.048 * math.sin(math.pi * k / 4)) for k in (0, 1, 2, 3, 4, 4.001, 5, 6, 7, 7.999)]      # fessura del muretto, a capi tondi


def muro_strada():
    for i, (p, q) in enumerate(zip(MURO, MURO[1:])):
        with lato(p, q) as m:
            n = max(1, int((2 * m - 0.24) / 0.25))
            c = [0.25 * (k - (n - 1) / 2) for k in range(n)]
            pezzi = max(1, round(m / 3))                    # a tratti, per non fare lastre troppo lunghe
            for k in range(pezzi):
                a, b = c[len(c) * k // pezzi], c[len(c) * (k + 1) // pezzi - 1]
                x0, x1 = -m if k == 0 else a - 0.125, m if k == pezzi - 1 else b + 0.125
                solido(STF, rett(x0, x1, -0.90, -0.20), [([(x + u, z) for u, z in FES], None) for x in c if a - 0.01 < x < b + 0.01], -0.16, 0.0)
            scatola(ST, -m, m, -0.90, -0.20, -0.16, 0.0, True)
            for k in range(0, n, 2):
                piana(NE, rett(c[k] - 0.05, c[k] + 0.05, -0.69, -0.31), 0.006)
    corsa(ST, MURO, [(0.05, FONDO), (0.05, -1.02), (0.05, -0.94), (0.0, -0.88)], -0.24)
    corsa(SC, MURO, [(0.05, -1.02), (0.085, -1.005), (0.095, -0.97), (0.05, -0.945)], -0.02)
    corsa(SC, MURO, [(0.0, -0.21), (0.045, -0.19), (0.065, -0.15), (0.065, -0.11), (0.0, -0.07)], -0.22)


AIU = [(-35.2, 2.40), (-19.4, 2.52), (-20.2, -1.6), (-22.0, -3.9), (-24.6, -4.75), (-31.6, -4.75), (-33.6, -4.0), (-35.0, -2.4)]          # aiuola curva dell'aerea


def cortile():
    bordo = [(-36.4, 2.6), (-18.35, 2.75), (-18.10, 3.80), (-17.20, 4.02), (17.36, 3.70), (17.45, 2.60), (P0 + 0.05, 2.55), (P0 + 0.05, DB + 0.1), (-19.0, -12.3), (-26.0, -11.8), (-36.4, -12.0)]
    pavimento(bordo, zc, 1.2, CI, 1.8, buchi=[AIU])
    pavimento([(P0 - 0.10, PW + 1.355), (P0 + 0.20, PW + 1.355), (P0 + 0.20, PW - 1.355), (P0 - 0.10, PW - 1.355)], lambda x, d: zc(min(x, P0 - 0.05), d) + 0.004, 0.6, CI, 1.0)          # soglia del portone
    pavimento(AIU, lambda x, d: zc(x, d) + 0.22, 0.8, TA, 1.8)
    a = ldn.spezza(AIU, 2.0)
    for p, q in zip(a, a[1:] + a[:1]):
        h = 0.50 if min(p[1], q[1]) < 2.2 else 0.30
        lsg.muretto(1, p, q, 0.20, FONDO, zc(*p) + h, zc(*q) + h, ST)
    b = [(-0.75, DN + 0.1), (R1 - 0.2, DN + 0.1), (R1 - 0.2, DR), (2.4, DR - 1.4), (1.5, -20.0), (1.5, -23.5), (-0.9, -23.5), (-0.9, -20.0), (-1.8, DR - 1.4), (R0 + 0.2, DR), (R0 + 0.2, DN + 0.1)]          # vialetto del giardino
    pavimento(b[::-1], lambda x, d: terra(x, d) + 0.035 + 0.15 * liscio((d - DR) / 1.8), 0.5, GH, 2.0)
    e = [(SX - 1.6, scalinata()[-1][0] - 0.05), (SX + 1.6, scalinata()[-1][0] - 0.05), (SX + 1.6, -17.3), (SX - 1.0, -17.3), (4.2, -17.6), (1.45, -17.9), (1.4, -16.4), (4.2, -16.1), (SX - 1.6, -15.9)]
    pavimento(e, lambda x, d: terra(x, d) + 0.045, 0.5, GH, 2.0)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        lastra(MU, CORPO[1:-1], FONDO, ZC)
        for p, q in facce_corpo():
            with lato(p, q) as m:
                box(MU, -m, m, 10.0, ZT, -0.34, 0.05)
        lastra(MB, [(P0, DB), (P1, DB), (P1, DP), (P0, DP)], FONDO, ZF)
        box(MB, P0, P0 + 0.3, 3.8, ZS, DB, DP), box(MB, P1 - 0.3, P1, 3.8, ZS, DB, DP)
        for x0, x1 in ((P0, -W), (W, SX - 1.12), (SX + 1.12, P1)):
            box(MB, x0, x1, 3.8, ZS, DB, DB + 0.3)
        for a, b in BLOCCHI:
            box(CA, a, b, 3.8, ZP, DP - 0.38, DP + 0.04)
        box(FE, P0, P1, 3.8, 5.07, 2.13, 2.19), box(CC, P0 - 0.2, P1 + 0.2, 3.85, ZK, DP - 0.3, DP + 0.2)
        for d, z in scalinata():
            box(CI, SX - 1.0, SX + 1.0, FONDO, z, d, DB)
        g = scalinata()
        for s in LAT:
            wedge(MB, *sorted((SX + s * 0.98, SX + s * 1.13)), [(DB, FONDO), (DB, ZS + 0.3), (g[-1][0] - 0.1, g[-1][1] + 1.0), (g[-1][0] - 0.1, FONDO)])
        for p, q in zip(MURO, MURO[1:]):
            n = max(1, round(math.dist(p, q) / 18))
            pt = [tuple(p[i] + (q[i] - p[i]) * k / n for i in (0, 1)) for k in range(n + 1)]
            for a, b in zip(pt, pt[1:]):
                lsg.muretto(1, a, b, 0.34, FONDO, -0.07, -0.07, ST)
        for p, q in zip(AIU, AIU[1:] + AIU[:1]):
            lsg.muretto(1, p, q, 0.20, FONDO, zc(*p) + 0.5, zc(*q) + 0.5, ST)
        c = (-27.5, -1.2)
        for p, q in zip(AIU, AIU[1:] + AIU[:1]):            # terra dell'aiuola
            kit.add(TA, [kit.P(x, zc(x, d) + 0.22, d) for x, d in (c, p, q)], [[0, 1, 2]])
        # pavimenti su cui si cammina: marciapiede davanti alle porte e cortile
        nodi = {}
        xs, ds = (-36.4, -33.8, -31.4, -29.0, -26.0, -23.0, -20.0, P0), (2.75, -1.0, -4.5, -8.0, -12.1)
        for i, x in enumerate(xs):
            for j, d in enumerate(ds):
                nodi[i, j] = kit.P(x, zc(x, d), d)
        for i in range(len(xs) - 1):
            for j in range(len(ds) - 1):
                q = [nodi[i, j], nodi[i + 1, j], nodi[i + 1, j + 1], nodi[i, j + 1]]
                kit.add(CI, q, [[0, 1, 2], [0, 2, 3]])
        box(CI, -18.2, 17.5, FONDO, ZM, 2.6, 3.95)
        box(GH, R0 + 0.1, R1 - 0.1, FONDO, terra(0.3, DN - 0.5) + 0.17, DN - 1.2, DN + 0.05)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
FERMI = (MU, MB, CO, CA, CC, PE, PS, NE, LA, ST, SC, CI, GH, TA, FE)
VIA = tuple(GEMELLI)


def main():
    bozza = "bozza" in sys.argv
    _prepara()
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 800})
            prec[0] = tot
    for f in (corpo, cornicione, tetti, basso, fascia, lampade, scala, muro_strada, cortile, masse):
        f()
        conta(f.__name__)
    if bozza:
        print("pezzo totale", {m[4:]: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()})
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-6.0, tieni=lambda c: abs(c.x - 0.32) < 0.2 and abs(c.y + 5 + DN + 0.16) < 0.03 and c.z < 3.5))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1857, {PE: r(0.12, 0.0), NE: r(0.10, 0.0), FE: r(0.10, 0.01), BI: r(0.05, 0.0)})
    img[MU] = lpi.conci(MU, 81, 14, (0.790, 0.690, 0.460), 1.045, 0.012, (((0.812, 0.716, 0.490), 0.10), ((0.765, 0.663, 0.436), 0.10)))
    img[MB] = lpi.conci(MB, 82, 14, (0.770, 0.665, 0.435), 1.090, 0.016, (((0.795, 0.694, 0.466), 0.10), ((0.737, 0.632, 0.408), 0.12)))
    img[CO] = pietra(CO, 83, 0.030, (((0.820, 0.725, 0.505), 0.30), ((0.640, 0.545, 0.350), 0.20)), 0.004)
    img[CA] = pietra(CA, 84, 0.110, (((0.560, 0.440, 0.285), 0.34), ((0.250, 0.195, 0.130), 0.44)), 0.05, n=256)
    img[CC] = pietra(CC, 85, 0.110, (((0.390, 0.325, 0.235), 0.32), ((0.170, 0.140, 0.100), 0.40)), 0.05)
    img[ST] = pietra(ST, 86, 0.060, (((0.640, 0.615, 0.525), 0.32), ((0.390, 0.370, 0.295), 0.36)), 0.03, n=256)
    img[SC] = pietra(SC, 87, 0.090, (((0.430, 0.400, 0.320), 0.32), ((0.225, 0.205, 0.160), 0.38)), 0.04)
    img[LA] = pietra(LA, 88, 0.040, (((0.770, 0.755, 0.710), 0.34), ((0.560, 0.545, 0.495), 0.26)), 0.004)
    img[CI] = pietra(CI, 89, 0.045, (((0.670, 0.655, 0.600), 0.34), ((0.470, 0.455, 0.400), 0.30)), 0.02)
    img[GH] = pietra(GH, 90, 0.060, (((0.720, 0.690, 0.620), 0.36), ((0.540, 0.500, 0.420), 0.32)), 0.16)
    img[TA] = pietra(TA, 91, 0.120, (((0.430, 0.340, 0.235), 0.36), ((0.220, 0.165, 0.105), 0.40)), 0.12)
    img[PS] = lco.stecche(PS)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-40, -33, -26, -20, -14, -8, -3, 0, 3, 8, 14, 20) for d in (5.5, 9, 14, 19)] + [(x, 3.2, ZM + 1.6) for x in (-17, -13, -9, -6, -3, 0, 3, 6, 9, 13, 17)]
    p += [(x, d, zc(x, d) + 1.6) for x in (-35, -30, -25, -21, -18.6) for d in (2, -2, -6, -9, -11.5)] + [(x, d, terra(x, d) + 1.6) for x in (19, 22) for d in (2, -2, -6, -10, -14)]
    p += [(x, d, terra(x, d) + 1.6) for x in (-16, -11, -6, -2.5, 0.3, 3, 6, 10, 14, 18) for d in (-15.4, -18, -23)] + [(x, -13, terra(x, -13) + 1.6) for x in (-2.5, 0.3, 3)]
    p += [(x, d, ZF + 1.6) for x in (-15.5, -13, -10.5, 10.5, 13, 15.5) for d in (1.2, -3, -7, -11)] + [(x, 1.2, ZF + 1.6) for x in (-6, -3, 0, 3, 6)] + [(x, d, 12.2) for x in (-7, -2, 2, 7) for d in (-2.5, -8, -10.5)]
    for s in LAT:
        p += [(s * 26, 14, 13), (s * 28, -5, 12), (s * 18, -28, 13), (s * 13, 7, 7), (s * 13, -4, 10), (s * 34, 10, 18), (s * 6, 5, 9.2), (s * 11, -16, 8), (s * 7, -18, 6)]
    p += [(0, 6, 3), (0, 8, 9), (0, 12, 13), (0, 24, 16), (0, -5, 34), (0, -20, 12), (0, -16, 6), (-24, -20, 9)]
    return [(x, -5 - d, z - GIU) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
