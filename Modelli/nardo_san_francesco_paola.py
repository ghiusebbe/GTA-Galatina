"""
Chiesa di San Francesco da Paola a Nardò, su Via Roma: facciata bianca a due ordini coi capitelli a volute, volute grandi ai lati, timpano a riccioli
con la croce di ferro, finestra mistilinea, portale a timpano spezzato e la scalinata tonda di nove gradini; dietro la navata, il transetto e il campanile.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md; pezzi comuni in facciata.py.

    blender -b Modelli/nardo_san_francesco_paola.blend --python Modelli/nardo_san_francesco_paola.py [-- bozza]
    blender -b Modelli/nardo_san_francesco_paola.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto frontale (Tools/sorgenti/nardo_san_francesco_paola/misure.json), scala dalla foto aerea e dalla carta tecnica. Stime: LEGGIMI.md.
z = 0 è il ripiano davanti alla porta, in cima alla scalinata.
"""
import math
import os
import sys

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facciata as F  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import scultura  # noqa: E402
from facciata import LAT, anello, arco, box, conci, corsa, crosta, disco, fascia, intonaco, lastra, lato, pietra, prisma, rett, snello, solido, tetto, tra, tube  # noqa: E402
from statue import curva, filo  # noqa: E402

MU, MA, CO, TG, ZO, PS, OR, PO, ME, LA, VE, BU, TN, PV, FE, GR, MT, PA, IN, TE = F.prepara("nardo_san_francesco_paola", "nardo_sfp_", "nsf_", {
    "muro": ((0.800, 0.752, 0.682), 6.0), "muro_alto": ((0.745, 0.712, 0.658), 5.0), "cornici": ((0.725, 0.668, 0.580), 2.0), "tegole": ((0.300, 0.250, 0.205), 1.2),
    "zoccolo": ((0.770, 0.702, 0.612), 2.4), "pietra_scura": ((0.450, 0.425, 0.385), 1.6), "ornati": ((0.735, 0.655, 0.555), 1.4), "portale": ((0.795, 0.752, 0.692), 1.6),
    "mensole": ((0.610, 0.590, 0.555), 1.6), "lastra": ((0.560, 0.555, 0.545), 1.4), "vetri": ((0.115, 0.145, 0.190), 1.4), "buio": ((0.060, 0.052, 0.048), 1.0),
    "tenda": ((0.520, 0.110, 0.095), 1.0), "bussola": ((0.215, 0.140, 0.100), 1.0), "ferro": ((0.070, 0.066, 0.068), 0.5), "gradini": ((0.600, 0.580, 0.535), 1.8),
    "muretto": ((0.560, 0.492, 0.415), 2.4), "ripiano": ((0.640, 0.615, 0.565), 2.4), "fianchi": ((0.765, 0.722, 0.655), 6.0), "tetti": ((0.590, 0.580, 0.550), 4.0)}, ("cornici", "portale", "ornati", "pietra_scura"))

# ---- misure (metà destra, z dal ripiano davanti alla porta) ---------------------------------------------------------------------------------------
H, TER = 0.136, -1.163                                      # alzata dei gradini, selciato della piazza
F.ZB = round(F.terra(0.0, 8.0) - TER + 0.012, 3)
F.FONDO = FONDO = -1.95
W, WA, DF = 6.78, 4.35, -1.15                               # mezza larghezza sotto e sopra, dietro della facciata
RB, RA = 0.30, 0.0                                          # spigolo tondo dell'ordine basso
CP = (-1.55, 1.55, 4.60)                                    # apertura nel muretto e suo filo
WD, ZS, ZD = 1.19, 0.152, 4.646                             # porta: mezza luce, soglia, architrave


def _linea(rotti, coda, inizio=0.0):
    """pianta della metà destra spostata di o verso fuori: rotti = [(x, d prima, d dopo)] le sporgenze delle lesene, coda(o) = come finisce."""
    def f(o):
        p = [(inizio, o)]
        for x, a, b in rotti:
            q = x - o if b > a else x + o
            p += [(q, a + o), (q, b + o)]
        return p + coda(o)
    return f


def _coda_bassa(o):
    """spigolo tondo e lesena arretrata in fondo: il punto dove la curva incontra il filo arretrato cambia con la sporgenza."""
    r, c = RB + o, (5.36, -RB)
    t0 = math.asin(max(-0.9, min(1.0, (0.03 + o) / r)))
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in (math.pi / 2 + (t0 - math.pi / 2) * k / 8 for k in range(9))] + [(W + o, -0.27 + o), (W + o, DF)]


LB = [(2.82, 0.0, 0.09), (3.25, 0.09, 0.16), (4.07, 0.16, 0.09), (4.46, 0.09, 0.0)]
LH = [(2.83, 0.0, 0.09), (3.18, 0.09, 0.16), (3.82, 0.16, 0.09), (4.17, 0.09, 0.0)]
_coda_alta = lambda o: [(WA + o, o), (WA + o, DF)]          # noqa: E731
BASSO, ALTO = _linea(LB, _coda_bassa), _linea(LH, _coda_alta)


def _tutta(f, o):
    p = f(o)[1:]
    return [(-x, d) for x, d in p[::-1]] + p


def _specchio(p, s):
    return p if s > 0 else [(-x, d) for x, d in p[::-1]]


def modana(mat, f, prof, lati=None, ricca=True, tol=0.03):
    """modanatura lungo una pianta f(o): lati = None tutta la facciata, altrimenti i lati da fare (con f che comincia dal suo inizio)."""
    def giro(pr, s):
        linee = [_tutta(f, o) if s is None else _specchio(f(o), s) for o, _ in pr]
        fondo = [(x * 0.985, d - 0.12) for x, d in (_tutta(f, 0.0) if s is None else _specchio(f(0.0), s))]
        g = [(li, z) for li, (_, z) in zip(linee, pr)] + [(fondo, pr[-1][1]), (fondo, pr[0][1])]
        n, m = len(g), len(fondo)
        v = [F.kit.P(g[j][0][i][0], g[j][1], g[j][0][i][1]) for i in range(m) for j in range(n)]
        q = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m - 1) for j in range(n)]
        return v, q + [list(range(n)), list(range((m - 1) * n, m * n))[::-1]]
    for s in (None,) if lati is None else lati:
        F.kit.add(F.fini(mat) if ricca else mat, *giro(prof, s))
        if ricca:
            scultura._LONTANO.append((mat, *giro(snello(prof, tol), s)))


def lesena(rotti, s, ordine=0.0):
    """pianta di una lesena doppia (per corsa()), metà destra o sinistra."""
    p = [(rotti[0][0], 0.0)]
    for x, a, b in rotti:
        p += [(x, a), (x, b)] if (x, a) != p[-1] else [(x, b)]
    return lato(p, s)


# ---- muri ------------------------------------------------------------------------------------------------------------------------------------------
FG = [(0, 13.31), (.10, 13.30), (.20, 13.28), (.30, 13.23), (.39, 13.14), (.45, 13.02), (.47, 12.83), (.59, 12.81), (.63, 12.73), (.69, 12.66), (.77, 12.60), (.88, 12.57), (.885, 12.30), (.885, 10.52), (0, 10.52)]
FI = [(0, 13.36), (.11, 13.35), (.22, 13.32), (.33, 13.26), (.43, 13.16), (.50, 13.07), (.566, 12.945), (.686, 12.95), (.70, 12.82), (.753, 12.69), (.86, 12.58), (.96, 12.54), (.98, 12.29), (.98, 10.36), (0, 10.36)]
FO = [(0, 13.516), (.13, 13.50), (.25, 13.476), (.38, 13.41), (.50, 13.32), (.60, 13.21), (.69, 13.10), (.93, 13.11), (.955, 12.93), (1.01, 12.79), (1.10, 12.69), (1.20, 12.63), (1.226, 12.50), (1.226, 9.97), (0, 9.97)]


def al_piano(p, d):
    """punti letti sulla foto come se stessero sul muro, riportati alla loro sporgenza d (macchina a 14,4 m e 0,48 di altezza)."""
    k = (14.4 - d) / 14.4
    return [(x * k, 0.476 + (z - 0.476) * k) for x, z in p]


def rilievo(mat, nome, tris, x, z, d, k=1.0, s=1, giro=0.0, inc=0.0):
    """scultura (nome = funzione che la fa) vista da vicino, e la sua copia da circa tris triangoli per il modello lontano (0 = da lontano sparisce)."""
    scultura.posa(F.fini(mat), nome(), x, z, d, k, s, None, giro, inc)
    if tris:
        scultura.posa("_lontano", scultura.leggera("nsf" + nome.__name__, tris), x, z, d, k, s, None, giro, inc)
        v, q = F.kit.parts.pop("_lontano")
        scultura._LONTANO.append((mat, v, q if s < 0 else [g[::-1] for g in q]))


def specchia(m):
    """contorno chiuso dalla metà destra (dall'alto in basso), antiorario."""
    return [(-x, z) for x, z in m] + [(x, z) for x, z in m[::-1]][1:-1]


def muri():
    for s in LAT:
        p = _specchio([(WD + 0.01, 0.0)] + BASSO(0.0)[1:] + [(WD + 0.01, DF)], s)
        lastra(MU, p, FONDO, 9.02)
        p = _specchio([(2.0, 0.0)] + ALTO(0.0)[1:] + [(2.0, DF)], s)
        lastra(MA, p, 9.0, 15.95)
    box(MU, -WD - 0.02, WD + 0.02, ZD, 9.02, DF, 0.0)
    box(MU, -WD - 0.02, WD + 0.02, FONDO, -0.02, DF, -0.02)
    solido(MA, rett(-2.01, 2.01, 9.0, 15.95), [(specchia([(x + (0.02 if x else 0), z) for x, z in FI]), None)], -0.60, 0.0)
    box(MA, -2.01, 2.01, 9.0, 15.95, DF, -0.70)
    # la cima dei muri bassi, fra le volute e i capi
    for s in LAT:
        box(MU, *tra(s, WA - 0.05, W - 0.05), 8.9, 9.30, DF, -0.33)
    # zoccolo
    z = [(.14, FONDO), (.14, .57), (.115, .59), (.115, .67), (.150, .69), (.165, .75), (.150, .81), (.090, .86), (.090, .90), (.115, .95), (.115, 1.00), (.060, 1.09), (.030, 1.19), (0, 1.23)]
    modana(ZO, _linea(LB, _coda_bassa, 1.77), z, LAT, False)
    # collarino che gira su tutto il muro, sotto i capitelli
    modana(CO, _linea(LB, _coda_bassa, 0.0), [(0, 6.385), (.030, 6.40), (.045, 6.44), (.030, 6.485), (0, 6.50)], None, False)


def trabeazioni():
    modana(CO, BASSO, [(0, 7.44), (.028, 7.45), (.028, 7.545), (.052, 7.555), (.052, 7.76), (.075, 7.775), (.112, 7.835), (.112, 7.905), (0, 7.93)])
    modana(CO, BASSO, [(0, 8.35), (.030, 8.38), (.075, 8.46), (.100, 8.495), (.100, 8.52), (.190, 8.53), (.190, 8.565), (.245, 8.575), (.360, 8.602), (.460, 8.615), (.500, 8.622), (.500, 8.66)], tol=0.05)
    modana(TG, BASSO, [(.49, 8.640), (.525, 8.643), (.525, 8.742), (.545, 8.748), (.545, 8.847), (.565, 8.853), (.565, 8.952), (.585, 8.958), (.585, 9.058), (.02, 9.33)], None, False)
    modana(CO, ALTO, [(0, 15.08), (.028, 15.09), (.028, 15.17), (.050, 15.18), (.050, 15.27), (.075, 15.29), (.100, 15.335), (.100, 15.375), (0, 15.39)])
    modana(CO, ALTO, [(0, 15.665), (.030, 15.685), (.062, 15.725), (.072, 15.742), (.170, 15.750), (.180, 15.765), (.300, 15.773), (.400, 15.780), (.400, 15.80)], tol=0.05)
    modana(TG, ALTO, [(.395, 15.768), (.420, 15.770), (.420, 15.850), (.435, 15.856), (.435, 15.937), (.450, 15.943), (.450, 16.023), (.465, 16.030), (.465, 16.112), (.0, 16.30)], None, False)
    box(TG, -WA, WA, 15.9, 16.28, DF, 0.02)


# ---- capitelli --------------------------------------------------------------------------------------------------------------------------------------
def _foglia():
    """foglia d'acanto larga: cinque coste a ventaglio con le punte arricciate in avanti."""
    q = [("b", (0, 0.13, -0.004), (0.066, 0.13, 0.016)), ("u", (0, 0.27, 0.030), (0.070, 0.055, 0.030))]
    for x, z in ((0.0, 0.335), (-0.042, 0.300), (0.042, 0.300), (-0.080, 0.225), (0.080, 0.225)):
        q += filo([(x * 0.45, 0.0, 0.012), (x * 0.75, z * 0.55, 0.026), (x, z * 0.90, 0.045), (x * 1.08, z, 0.082), (x * 1.10, z - 0.035, 0.100)], 0.019, 0.023)
    return scultura.scolpisci("nsf_foglia", q, 0.0125, 330, 1)


def _fiore():
    """mazzetto in cima al capitello: tre rose fra le foglie, che passano davanti all'abaco."""
    q = [("b", (0, 0.0, -0.02), (0.20, 0.050, 0.035))]
    for x, z, r in ((0.0, 0.085, 0.080), (-0.155, 0.035, 0.066), (0.155, 0.035, 0.066)):
        q += [("u", (x, z, 0.055), (r * 0.75, r * 0.75, 0.050)), ("u", (x, z, 0.105), (r * 0.40, r * 0.40, 0.030))]
        q += [("u", (x + r * 0.78 * math.cos(a), z + r * 0.78 * math.sin(a), 0.060), (r * 0.46, r * 0.46, 0.036)) for a in (math.pi * 0.4 * k + 0.3 for k in range(5))]
    for s in LAT:
        q += filo([(s * 0.05, -0.02, 0.03), (s * 0.11, -0.085, 0.060), (s * 0.20, -0.075, 0.055), (s * 0.235, -0.01, 0.040)], 0.034, 0.018)
    return scultura.scolpisci("nsf_fiore", q + [("u", (0, -0.055, 0.05), (0.055, 0.050, 0.040))], 0.0125, 760, 1)


def _rosa():
    """fiore da solo sul campo del capitello, sotto il mazzetto."""
    q = [("u", (0, 0, 0.03), (0.085, 0.060, 0.045)), ("u", (0, 0.0, 0.075), (0.036, 0.030, 0.026))]
    q += [("u", (0.095 * math.cos(a), 0.060 * math.sin(a), 0.035), (0.046, 0.036, 0.034)) for a in (math.pi / 3 * k for k in range(6))]
    return scultura.scolpisci("nsf_rosa", q, 0.0125, 260, 1)


def _mascherina():
    """testina con le ali di foglie in mezzo ai capitelli alti."""
    q = [("u", (0, 0.0, 0.03), (0.080, 0.105, 0.075)), ("u", (0, 0.075, 0.035), (0.095, 0.060, 0.070)), ("u", (0, -0.005, 0.105), (0.016, 0.030, 0.018)), ("b", (0, 0.03, -0.03), (0.13, 0.06, 0.03))]
    for s in LAT:
        q += [("u", (s * 0.033, 0.018, 0.092), (0.018, 0.011, 0.012)), ("u", (s * 0.040, -0.030, 0.080), (0.028, 0.026, 0.022))]
        q += filo([(s * 0.07, -0.05, 0.03), (s * 0.17, -0.11, 0.05), (s * 0.27, -0.085, 0.05), (s * 0.33, 0.0, 0.035)], 0.036, 0.018) + filo([(s * 0.07, 0.07, 0.02), (s * 0.18, 0.13, 0.04), (s * 0.30, 0.10, 0.03)], 0.034, 0.016)
    return scultura.scolpisci("nsf_mascherina", q + [("u", (0, -0.085, 0.075), (0.030, 0.018, 0.022))], 0.0125, 760, 1)


def _voluta(x, z, r, s, d0, d1):
    o = F.fini(OR)
    scultura.chiocciola(o, x, z, r, d0, d1, s, 1.6, 0.30)
    disco(o, x, z, r * 0.80, d0, d0 + (d1 - d0) * 0.62, 12)
    disco(o, x, z, r * 0.20, d0, d1 + 0.02, 8)
    for q, e in ((1.0, d1 - 0.03), (0.42, d1 + 0.02)):       # da lontano: due dischi
        disco("_lontano", x, z, r * q, d0, e, 10)
    scultura._LONTANO.append((OR, *F.kit.parts.pop("_lontano")))


def capitelli():
    for s in LAT:
        # ordine basso: due file di foglie, quattro volute, il fiore, l'abaco
        p = lesena(LB, s)
        corsa(OR, p, [(.015, 6.50), (.025, 6.95), (.060, 7.20), (.105, 7.33), (.050, 7.35)], -0.05)
        corsa(OR, p, [(.075, 7.335), (.115, 7.35), (.115, 7.395), (.145, 7.405), (.145, 7.445), (0, 7.455)], -0.05)
        for x, d in [(3.25 + 0.103 + k * 0.205, 0.16) for k in range(4)] + [(3.03, 0.09), (4.27, 0.09)]:
            rilievo(OR, _foglia, 26, s * x, 6.505, d + 0.01, 0.98, 1)
        for x, d in [(3.25 + 0.205 * k, 0.17) for k in range(1, 4)] + [(2.90, 0.09), (4.38, 0.09)]:
            rilievo(OR, _foglia, 26, s * x, 6.665, d + 0.005, 0.95, 1)
        rilievo(OR, _rosa, 24, s * 3.66, 6.985, 0.20, 1.0, 1)
        for x, r, v, d in ((2.735, 0.165, 1, 0.09), (3.135, 0.180, 1, 0.16), (4.015, 0.180, -1, 0.16), (4.455, 0.165, -1, 0.09)):
            _voluta(s * x, 7.115, r, s * v, d, d + 0.17)
        rilievo(OR, _fiore, 64, s * 3.66, 7.28, 0.27, 1.05, s)
        # lesena arretrata in fondo
        p = lato([(5.80, -0.32), (5.80, -0.27), (W, -0.27), (W, -1.0)], s)
        corsa(OR, p, [(.012, 6.50), (.025, 6.95), (.060, 7.20), (.100, 7.33), (.050, 7.35)], -0.05)
        corsa(OR, p, [(.075, 7.335), (.115, 7.35), (.115, 7.395), (.145, 7.405), (.145, 7.445), (0, 7.455)], -0.05)
        for k in range(5):
            rilievo(OR, _foglia, 26, s * (5.90 + 0.195 * k), 6.505, -0.26, 0.98, 1)
        for k in range(4):
            rilievo(OR, _foglia, 26, s * (6.0 + 0.195 * k), 6.665, -0.262, 0.95, 1)
        for x, v in ((5.87, 1), (6.74, -1)):
            _voluta(s * x, 7.115, 0.165, s * v, -0.27, -0.10)
        rilievo(OR, _fiore, 64, s * 6.30, 7.28, -0.17, 1.0, s)
        # ordine alto: volute basse e larghe, testina, abaco ondulato
        p = lesena(LH, s)
        corsa(CO, p, [(0, 14.24), (.028, 14.25), (.040, 14.285), (.028, 14.315), (0, 14.33)], -0.05)
        corsa(OR, p, [(.010, 14.33), (.030, 14.42), (.050, 14.60), (.085, 14.78), (.050, 14.80)], -0.05)
        for x, r, v, d in ((2.80, 0.150, 1, 0.09), (3.195, 0.200, 1, 0.16), (3.835, 0.200, -1, 0.16), (4.19, 0.150, -1, 0.09)):
            _voluta(s * x, 14.49 + (r - 0.15) * 0.8, r, s * v, d, d + 0.16)
        for a, b, d in ((2.70, 3.10, 0.09), (3.06, 3.96, 0.16), (3.92, 4.30, 0.09)):          # abaco: labbro scavato fra una voluta e l'altra
            g = [(a + (b - a) * k / 10, 14.93 - 0.075 * math.sin(math.pi * k / 10)) for k in range(11)]
            scultura.nastro(OR, [(s * x, z) for x, z in (g if s < 0 else g[::-1])], 0.085, d - 0.10, d + 0.155)
        corsa(OR, p, [(.050, 14.78), (.085, 14.84), (.110, 14.98), (.110, 15.05), (0, 15.085)], -0.05)
        rilievo(OR, _mascherina, 90, s * 3.50, 14.80, 0.27, 1.0, 1)
        # dadi sotto le lesene alte
        corsa(MA, p, [(.060, 9.0), (.060, 9.79), (0, 9.82)], -0.05)
        corsa(PS, p, [(0, 9.79), (.085, 9.80), (.100, 9.83), (.100, 9.885), (.055, 9.92), (.055, 9.95), (.075, 9.98), (.060, 10.03), (0, 10.06)], -0.05)


# ---- ordine alto: volute, finestra, timpano ----------------------------------------------------------------------------------------------------------
CRE = [(4.60, 13.47), (4.44, 13.49), (4.33, 13.38), (4.27, 13.10), (4.28, 12.64), (4.34, 12.28), (4.48, 11.96), (4.73, 11.71), (5.01, 11.52), (5.30, 11.42), (5.57, 11.27), (5.78, 11.06), (5.87, 10.80), (5.85, 10.58)]


def _ovulo():
    """foglietta doppia del bordo delle volute."""
    q = [("b", (0, 0, -0.02), (0.075, 0.030, 0.02))]
    for s in LAT:
        q += [("u", (s * 0.048, 0.004, 0.0), (0.042, 0.052, 0.040)), ("u", (s * 0.075, -0.020, 0.0), (0.030, 0.034, 0.034))]
    return scultura.scolpisci("nsf_ovulo", q, 0.013, 96, 1)


def volute():
    cre = al_piano(CRE, 0.10)
    c = curva(cre, 0.13)
    (xd, zd), (xr, zr) = (5.12, 10.70), al_piano([(4.605, 13.28)], 0.12)[0]
    for s in LAT:
        campo = [(4.10, 9.0), (5.90, 9.0), (5.90, 10.06), (5.55, 10.10)] + [(x - 0.05, z - 0.05) for x, z in cre[::-1][:9]] + [(4.10, 13.0)]
        prisma(MA, [(s * x, z) for x, z in campo][::s], -0.50, -0.015)
        g = [(s * x, z) for x, z in c]
        scultura.nastro(PS, g if s < 0 else g[::-1], 0.13, -0.50, 0.075)
        scultura.chiocciola(PS, s * xr, zr, 0.215, -0.34, 0.12, s, 1.4, 0.36)
        disco(PS, s * xr, zr, 0.150, -0.32, 0.075, 12)
        b = curva(cre, 0.20)
        for i in range(1, len(b) - 1):                       # fogliette scolpite sul taglio della voluta, scure in basso dove ristagna l'acqua
            (xa, za), (xb, zb) = b[i - 1], b[i + 1]
            rilievo(CO if b[i][1] > 12.0 else PS, _ovulo, 0, s * b[i][0], b[i][1], 0.075, 1.35, 1, s * (math.atan2(zb - za, xb - xa) + math.pi / 2) + math.pi / 2)
        r = 0.612
        disco(MA, s * xd, zd, r, -0.40, 0.095, 28)
        q = [(math.cos(a), math.sin(a)) for a in (2 * math.pi * k / 28 for k in range(28))]
        anello(PS, [(s * xd + r * 0.94 * x, zd + r * 0.94 * z) for x, z in q], [(s * xd + r * x, zd + r * z) for x, z in q], [(0, 0.08), (0, 0.125), (1, 0.125), (1, 0.0)])
        scultura.chiocciola(MA, s * xd, zd + 0.02, 0.465, 0.05, 0.225, s, 1.75, 0.31)
        disco(MA, s * xd, zd + 0.02, 0.095, 0.05, 0.24, 10)


def _peduccio():
    """mensolina di foglie sotto il cappello della finestra."""
    q = [("u", (0, 0.0, 0.03), (0.085, 0.070, 0.060)), ("u", (0, -0.10, 0.02), (0.050, 0.070, 0.045)), ("u", (0, -0.19, 0.01), (0.026, 0.045, 0.028))]
    for s in LAT:
        q += filo([(s * 0.02, -0.10, 0.04), (s * 0.075, -0.05, 0.065), (s * 0.095, 0.035, 0.05)], 0.028, 0.016)
    return scultura.scolpisci("nsf_peduccio", q, 0.0120, 320, 1)


def _conchiglia():
    """palmetta tonda in mezzo al cappello."""
    q = [("u", (0, 0, 0.0), (0.12, 0.11, 0.05)), ("u", (0, -0.10, 0.04), (0.055, 0.045, 0.045))]
    for k in range(7):
        a = math.radians(-6 + 32 * k)
        q += [("c", (0.03 * math.cos(a), -0.06 + 0.03 * math.sin(a), 0.04), (0.165 * math.cos(a), -0.05 + 0.20 * math.sin(a), 0.055), 0.020, 0.030)]
    return scultura.scolpisci("nsf_conchiglia", q, 0.0120, 560, 1)


def _cascata():
    """mazzo di foglie che ricade sotto i riccioli della finestra (parte dalla voluta, z in giù)."""
    q = filo([(0.05, 0.04, 0.03), (0.045, -0.10, 0.045), (0.0, -0.24, 0.050), (-0.035, -0.36, 0.055), (-0.020, -0.50, 0.045), (-0.045, -0.68, 0.020)], 0.075, 0.018)
    for p, a, b in (([(0.075, -0.02, 0.05), (0.095, -0.14, 0.075), (0.060, -0.23, 0.085), (0.020, -0.21, 0.075)], 0.026, 0.020), ([(-0.03, -0.04, 0.06), (-0.075, -0.14, 0.085), (-0.105, -0.25, 0.085), (-0.075, -0.32, 0.085), (-0.045, -0.27, 0.085)], 0.026, 0.020),
                    ([(0.01, -0.30, 0.07), (0.045, -0.39, 0.085), (0.020, -0.47, 0.085), (-0.015, -0.43, 0.08)], 0.024, 0.018), ([(-0.04, -0.38, 0.06), (-0.085, -0.47, 0.075), (-0.070, -0.56, 0.060)], 0.024, 0.014)):
        q += filo(p, a, b)
    return scultura.scolpisci("nsf_cascata", q, 0.0125, 620, 1)


def finestra():
    g, i, o = specchia(FG), specchia(FI), specchia(FO)
    anello(MA, g, i, [(0, -0.42), (0, -0.28), (1, 0.03), (1.05, -0.05)])
    anello(PO, i, o, [(0, -0.10), (0, 0.050), (0.16, 0.075), (0.30, 0.075), (0.36, 0.045), (0.52, 0.050), (0.60, 0.095), (0.86, 0.110), (1.0, 0.085), (1.0, -0.02)])
    prisma(VE, specchia([(x + (0.05 if x else 0), z + (0.04 if z > 12 else -0.04)) for x, z in FG]), -0.36, -0.285)
    for x, z0, z1 in ((0.0, 11.98 + 0.55, 13.30), (-0.385, 10.52, 12.53), (0.385, 10.52, 12.53)):
        box(ME, x - 0.018, x + 0.018, z0, z1, -0.29, -0.262)
    for z in (11.42, 12.53):
        box(ME, -0.88, 0.88, z - 0.018, z + 0.018, -0.29, -0.262)
    corsa(PS, [(-1.12, 0.0), (-1.12, 0.10), (1.12, 0.10), (1.12, 0.0)], [(0, 10.05), (.05, 10.06), (.07, 10.10), (.07, 10.16), (0, 10.20)], -0.05)
    for s in LAT:                                            # fascia rialzata attorno alla mostra
        box(MA, *tra(s, 1.20, 1.505), 10.33, 12.42, -0.05, 0.038)
    # cappello a cuspide, a tre gradini
    su = [(0, 14.555), (.035, 14.50), (.09, 14.44), (.18, 14.365), (.27, 14.295), (.36, 14.23), (.455, 14.165), (.56, 14.115), (.67, 14.075), (.78, 14.05), (.88, 14.04), (1.10, 14.035), (1.31, 14.03)]
    giu = [(0, 14.34), (.05, 14.31), (.10, 14.28), (.19, 14.22), (.26, 14.165), (.33, 14.115), (.41, 14.06), (.50, 14.02), (.62, 13.98), (.72, 13.96), (.83, 13.95), (1.02, 13.945), (1.10, 13.94)]
    su, giu = ([(-x, z) for x, z in m[::-1]] + m[1:] for m in (su, giu))
    for a, b, d, m in ((0.0, 0.42, 0.095, CO), (0.36, 0.72, 0.150, PS), (0.66, 1.0, 0.205, PS)):
        i, e = ([(xa + (xb - xa) * t, za + (zb - za) * t) for (xa, za), (xb, zb) in zip(giu, su)] for t in (a, b))
        crosta(m, [[(x, z, d) for x, z in i], [(x, z, d) for x, z in e]], [[(x, z, -0.03) for x, z in i], [(x, z, -0.03) for x, z in e]])
    prisma(MA, [(-0.62, 13.50), (0.62, 13.50), (0.62, 13.84), (0.20, 13.93), (0.0, 14.02), (-0.20, 13.93), (-0.62, 13.84)], -0.03, 0.022)
    rilievo(PO, _conchiglia, 70, 0.03, 14.00, 0.05)
    for s in LAT:
        box(MA, *tra(s, 0.90, 1.10), 13.62, 13.96, -0.03, 0.05)
        rilievo(PO, _peduccio, 0, s * 0.99, 13.84, 0.05, 1.0, s)
        # ricciolo ai lati: foglia che scende dal cappello, gira nella voluta e ricade in un mazzo di foglie
        g = curva([(0.815, 13.56), (0.955, 13.30), (1.125, 13.15), (1.31, 13.065), (1.47, 12.965)], 0.07)
        w = [0.012 + 0.115 * (k / (len(g) - 1)) ** 0.8 for k in range(len(g))]
        scultura.nastro(PO, [(s * x, z) for x, z in (g if s < 0 else g[::-1])], w[::-s], -0.02, 0.095)
        scultura.nastro(PO, [(s * x, z + 0.02) for x, z in (g if s < 0 else g[::-1])], [q * 0.35 for q in w[::-s]], 0.05, 0.135)
        scultura.chiocciola(PO, s * 1.485, 13.12, 0.190, -0.02, 0.165, s, 1.6, 0.34)
        disco(PO, s * 1.485, 13.12, 0.150, -0.02, 0.09, 14)
        rilievo(PO, _cascata, 80, s * 1.60, 12.98, 0.03, 1.0, s)
    # riquadro: listello doppio con gli angoli scantonati
    m = [(1.51, 10.303), (2.154, 10.303), (2.175, 10.40), (2.245, 10.525), (2.33, 10.65), (2.42, 10.735), (2.57, 10.765), (2.654, 10.814), (2.654, 14.046), (2.53, 14.10), (2.40, 14.215), (2.31, 14.36), (2.285, 14.50), (2.335, 14.585)]
    for s in LAT:
        g = [(s * x, z) for x, z in m] + [(0.0, 14.585)]
        for w, d in ((0.085, 0.022), (0.036, 0.045)):
            scultura.nastro(MA if d < 0.03 else PO, g if s < 0 else g[::-1], w, -0.02, d)


TIM = [(0.46, 18.19), (0.60, 18.08), (0.74, 17.975), (1.035, 17.865), (1.125, 17.77), (1.215, 17.655), (1.37, 17.56), (1.56, 17.47), (1.97, 17.38), (2.13, 17.29), (2.215, 17.16), (2.235, 16.95)]


def _maschera():
    """mascherone consumato sul dado: capelli a riccioli e fogliame."""
    q = [("u", (0, 0.0, 0.02), (0.135, 0.170, 0.10)), ("u", (0, -0.02, 0.115), (0.026, 0.045, 0.030)), ("b", (0, 0.0, -0.05), (0.22, 0.18, 0.04)), ("u", (0, -0.13, 0.05), (0.09, 0.06, 0.06))]
    for s in LAT:
        q += [("u", (s * 0.055, 0.03, 0.095), (0.030, 0.018, 0.018)), ("u", (s * 0.065, -0.045, 0.080), (0.045, 0.040, 0.030))]
        for x, z, r in ((0.05, 0.17, 0.065), (0.14, 0.13, 0.065), (0.195, 0.045, 0.060), (0.215, -0.05, 0.060), (0.185, -0.14, 0.055), (0.24, 0.17, 0.045)):
            q += [("u", (s * x, z, 0.015), (r, r, 0.055))]
    return scultura.scolpisci("nsf_maschera", q, 0.0150, 900, 1)


def timpano():
    dv, dr = -0.05, -0.62
    tim = al_piano(TIM, 0.12)
    prisma(MA, [(-2.08, 16.2), (2.08, 16.2)] + [(x - 0.03, z - 0.04) for x, z in tim[::-1]] + [(-x + 0.03, z - 0.04) for x, z in tim], dr, dv)
    (xr, zr), c = al_piano([(1.86, 16.95)], 0.12)[0], curva(tim, 0.16)
    for s in LAT:
        g = [(s * x, z) for x, z in c]
        scultura.nastro(PS, g if s < 0 else g[::-1], 0.115, dr - 0.05, dv + 0.17)
        g = [(x - s * 0.02, z - 0.085) for x, z in g]
        scultura.nastro(MA, g if s < 0 else g[::-1], 0.070, dr - 0.02, dv + 0.10)
        scultura.chiocciola(PS, s * xr, zr, 0.385, dr, dv + 0.17, s, 1.7, 0.30)
        disco(PS, s * xr, zr, 0.300, dr, dv + 0.09, 18)
        # pinnacoli a obelisco, con la specchiatura su ogni faccia
        x, d = s * 3.45, -0.24
        box(MA, x - 0.375, x + 0.375, 16.05, 16.98, d - 0.375, d + 0.375)
        v = [(0.395, 16.96), (0.400, 17.05), (0.400, 17.17), (0.350, 17.24), (0.300, 17.42), (0.250, 17.48), (0.235, 17.56), (0.088, 18.14), (0.084, 18.19), (0.128, 18.24), (0.132, 18.42), (0.105, 18.49)]
        p = [F.kit.P(x + a * w, z, d + b * w) for w, z in v for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        F.kit.add(PS, p, [[4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k] for j in range(len(v) - 1) for k in range(4)] + [[4 * len(v) - 4 + k for k in range(4)], [3, 2, 1, 0]])
        larga = lambda z: 0.235 + (0.088 - 0.235) * (z - 17.56) / 0.58         # noqa: E731
        q = [(-larga(17.63) * 0.55, 17.63), (larga(17.63) * 0.55, 17.63), (larga(18.02) * 0.55, 18.02), (-larga(18.02) * 0.55, 18.02)]
        F.kit.add(PS, [F.kit.P(x + a, z, d + larga(z) + e) for e in (-0.02, 0.022) for a, z in q], [[4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)])
    box(PS, -0.425, 0.425, 18.00, 18.62, dr + 0.04, dv + 0.13)
    corsa(PS, [(-0.425, dr + 0.04), (-0.425, dv + 0.13), (0.425, dv + 0.13), (0.425, dr + 0.04)], [(0, 18.50), (.025, 18.52), (.040, 18.57), (.040, 18.66), (0, 18.69)], -0.30)
    rilievo(PS, _maschera, 200, 0.0, 18.06, dv + 0.15)
    prisma(PS, [(-0.115, 17.32), (0.115, 17.32), (0.175, 17.50), (0.175, 17.78), (-0.175, 17.78), (-0.175, 17.50)], dv, dv + 0.24)
    box(PS, -0.20, 0.20, 17.72, 17.80, dv, dv + 0.28)
    # palla di pietra e croce di ferro
    n, dz, zp, r = 14, -0.24, 19.27, 0.245
    box(PS, -0.17, 0.17, 18.60, 18.90, dz - 0.17, dz + 0.17)
    v = [F.kit.P(r * math.sin(math.pi * j / 9) * math.cos(a), zp - 0.84 * r * math.cos(math.pi * j / 9), dz + r * math.sin(math.pi * j / 9) * math.sin(a)) for j in range(1, 9) for a in (2 * math.pi * k / n for k in range(n))]
    F.kit.add(PS, v, [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n][::-1] for j in range(7) for k in range(n)] + [list(range(n)), [7 * n + k for k in range(n)][::-1]])
    box(PS, -0.11, 0.11, 18.88, 19.06, dz - 0.11, dz + 0.11)
    tube(FE, (0, 19.42, dz), (0, 20.60, dz), 0.026, 0.018, 6)
    tube(FE, (-0.265, 20.37, dz), (0.265, 20.37, dz), 0.018, 0.018, 6)
    for x, z in ((-0.265, 20.37), (0.265, 20.37), (0.0, 20.60)):
        disco(FE, x, z, 0.030, dz - 0.024, dz + 0.024, 8)


# ---- cartiglio e portale -----------------------------------------------------------------------------------------------------------------------------
def _cartoccio():
    """cornice del cartiglio: bordo gonfio, riccioli negli angoli, valva in cima, festone di foglie in basso; piano di fondo a d = 0."""
    q = []
    m = [(0.0, 0.605, 0.03), (0.54, 0.605, 0.03), (0.62, 0.575, 0.03), (0.86, 0.37, 0.03), (0.895, 0.29, 0.03), (0.895, -0.14, 0.03), (0.86, -0.24, 0.03), (0.72, -0.42, 0.03), (0.63, -0.465, 0.03), (0.0, -0.465, 0.03)]
    for s in LAT:
        q += filo([(s * x, z, d) for x, z, d in m], 0.075, 0.075)
        for p, a, b in (([(0.10, 0.60, 0.07), (0.22, 0.700, 0.10), (0.38, 0.705, 0.11), (0.485, 0.635, 0.11), (0.455, 0.555, 0.11), (0.375, 0.580, 0.11)], 0.040, 0.042), ([(0.55, 0.700, 0.07), (0.66, 0.660, 0.09), (0.76, 0.555, 0.10), (0.72, 0.470, 0.10), (0.65, 0.510, 0.10)], 0.044, 0.040),
                        ([(0.84, 0.47, 0.07), (0.97, 0.455, 0.10), (1.055, 0.340, 0.11), (1.035, 0.215, 0.11), (0.955, 0.235, 0.11)], 0.042, 0.042), ([(1.06, 0.20, 0.07), (1.075, 0.06, 0.08), (1.00, -0.04, 0.08)], 0.040, 0.030), ([(0.90, 0.10, 0.08), (0.945, -0.01, 0.10), (0.90, -0.10, 0.09)], 0.034, 0.028),
                        ([(0.95, -0.02, 0.07), (1.05, -0.09, 0.10), (1.03, -0.22, 0.11), (0.93, -0.235, 0.11), (0.925, -0.155, 0.11)], 0.036, 0.042), ([(0.90, -0.27, 0.07), (0.955, -0.40, 0.10), (0.88, -0.545, 0.11), (0.74, -0.560, 0.11), (0.725, -0.450, 0.11), (0.80, -0.430, 0.11)], 0.044, 0.044),
                        ([(0.74, -0.61, 0.07), (0.60, -0.665, 0.10), (0.485, -0.600, 0.11), (0.515, -0.520, 0.11), (0.585, -0.545, 0.11)], 0.042, 0.038), ([(0.50, -0.665, 0.07), (0.36, -0.705, 0.10), (0.255, -0.630, 0.11), (0.290, -0.550, 0.11), (0.355, -0.580, 0.11)], 0.042, 0.036),
                        ([(0.27, -0.690, 0.07), (0.15, -0.715, 0.10), (0.065, -0.640, 0.11), (0.095, -0.565, 0.11)], 0.040, 0.034)):
            q += filo([(s * x, z, d) for x, z, d in curva(p, 0.06)], a, b)
            xm, zm = (sum(v[i] for v in p) / len(p) for i in (0, 1))
            q += [("u", (s * xm, zm, 0.035), (0.085, 0.075, 0.055))]          # il fondo pieno dentro il ricciolo
        for k in range(4):
            q += [("c", (s * 0.035 * k, 0.56, 0.07), (s * 0.062 * k, 0.695 - 0.012 * k, 0.095), 0.018, 0.027)]
    return scultura.scolpisci("nsf_cartoccio", q, 0.0150, 5600, 1)


def cartiglio():
    zc, pende = 7.93, 0.155                                  # la lastra pende in avanti: in alto copre le modanature della cornice
    piano = lambda z: 0.165 + (z - zc) * math.tan(pende)     # noqa: E731
    m = specchia([(0.0, 8.50), (0.56, 8.50), (0.84, 8.27), (0.84, 7.76), (0.66, 7.54), (0.0, 7.54)])
    n = len(m)
    F.kit.add(LA, [F.kit.P(x, z, piano(z) if k else -0.05) for k in (0, 1) for x, z in m], [list(range(n, 2 * n)), list(range(n))[::-1]] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)])
    rilievo(OR, _cartoccio, 540, 0.0, zc + 0.01, piano(zc) - 0.03, 1.0, inc=pende)
    for z, a, b in ((8.27, -0.10, 0.14), (8.18, -0.62, 0.62), (8.09, -0.40, 0.55), (8.01, -0.38, 0.40), (7.93, -0.58, 0.60), (7.85, -0.30, 0.34), (7.77, -0.42, 0.16)):      # righe della dedica: consumate, non si leggono
        k = max(2, int((b - a) / 0.15))
        for i in range(k):
            x0 = a + (b - a) * i / k
            box(ME, x0, x0 + (b - a) / k * (0.62 + 0.10 * ((i * 5 + k) % 3)), z - 0.011, z + 0.011, piano(z) - 0.02, piano(z) + 0.005)


def _festone():
    """mucchio di fiori e foglie sul portale: largo un metro, a punta nel mezzo."""
    rng = np.random.default_rng(31)
    q = [("b", (0, 0.03, -0.02), (0.44, 0.04, 0.05)), ("u", (0, 0.20, 0), (0.12, 0.17, 0.07)), ("u", (0, 0.42, 0.01), (0.050, 0.075, 0.045))]
    for x, z, r in ((0.0, 0.12, 0.075), (0.0, 0.27, 0.070), (-0.10, 0.36, 0.045), (0.10, 0.36, 0.045), (-0.15, 0.20, 0.070), (0.15, 0.20, 0.070), (-0.27, 0.14, 0.065), (0.27, 0.14, 0.065), (-0.39, 0.085, 0.055), (0.39, 0.085, 0.055), (0.0, 0.50, 0.035), (-0.055, 0.485, 0.030), (0.055, 0.485, 0.030)):
        q += [("u", (x, z, 0.06), (r, r, 0.055)), ("u", (x + rng.uniform(-.012, .012), z, 0.112), (r * 0.42, r * 0.42, 0.028))]
    for s in LAT:
        for p in ([(0.12, 0.08, 0.04), (0.22, 0.24, 0.07), (0.30, 0.25, 0.06)], [(0.28, 0.06, 0.04), (0.38, 0.17, 0.07), (0.46, 0.15, 0.05)], [(0.40, 0.03, 0.04), (0.50, 0.07, 0.06), (0.52, 0.01, 0.05)], [(0.06, 0.32, 0.03), (0.16, 0.42, 0.05), (0.20, 0.38, 0.05)]):
            q += filo([(s * x, z, d) for x, z, d in p], 0.040, 0.020)
    return scultura.scolpisci("nsf_festone", q, 0.0135, 1500, 1)


def _stemma():
    """stemma a cuore vuoto coi riccioli, la corona e i fiori ai lati; lo scudo è liscio."""
    q = []
    for s in LAT:
        for p, a, b in (([(0.02, 0.37, 0.05), (0.16, 0.36, 0.08), (0.30, 0.22, 0.09), (0.36, 0.03, 0.09), (0.31, -0.16, 0.08), (0.17, -0.26, 0.08), (0.02, -0.28, 0.08)], 0.040, 0.042), ([(0.13, 0.42, 0.05), (0.25, 0.44, 0.08), (0.32, 0.53, 0.08), (0.27, 0.60, 0.07), (0.21, 0.55, 0.06)], 0.045, 0.036),
                        ([(0.33, 0.12, 0.06), (0.42, 0.24, 0.08), (0.38, 0.33, 0.08), (0.31, 0.31, 0.06)], 0.045, 0.036), ([(0.36, -0.06, 0.06), (0.47, 0.06, 0.08), (0.54, 0.02, 0.08), (0.52, -0.06, 0.06)], 0.042, 0.034), ([(0.28, -0.23, 0.05), (0.45, -0.20, 0.07), (0.60, -0.25, 0.08), (0.74, -0.20, 0.08)], 0.045, 0.050)):
            q += filo([(s * x, z, d) for x, z, d in p], a, b)
        for x, z, r in ((0.20, 0.33, 0.034), (0.27, 0.245, 0.032), (0.405, 0.13, 0.036), (0.405, -0.02, 0.036), (0.385, -0.12, 0.034), (0.24, -0.285, 0.036), (0.36, -0.275, 0.036), (0.50, -0.30, 0.034), (0.58, -0.17, 0.034), (0.66, -0.29, 0.034), (0.30, 0.40, 0.034), (0.35, 0.47, 0.032), (0.19, 0.49, 0.036), (0.10, 0.45, 0.034), (0.21, 0.665, 0.034)):
            q += [("u", (s * x, z, 0.085), (r, r, r * 1.1))]
        q += [("u", (s * 0.76, -0.20, 0.09), (0.080, 0.080, 0.060)), ("u", (s * 0.76, -0.20, 0.15), (0.032, 0.032, 0.025)), ("u", (s * 0.75, -0.05, 0.07), (0.055, 0.060, 0.050)), ("u", (s * 0.82, -0.31, 0.05), (0.045, 0.045, 0.04))]
        q += [("u", (s * 0.06, 0.66, 0.06), (0.050, 0.035, 0.04)), ("u", (s * 0.15, 0.64, 0.05), (0.045, 0.035, 0.04))]
    q += [("b", (0, 0.50, 0.03), (0.17, 0.10, 0.05)), ("b", (0, 0.63, 0.045), (0.19, 0.028, 0.06)), ("u", (0, 0.42, 0.08), (0.075, 0.050, 0.05)), ("u", (0, -0.31, 0.08), (0.13, 0.040, 0.05)), ("b", (0, 0.05, -0.01), (0.30, 0.28, 0.03))]
    return scultura.scolpisci("nsf_stemma", q, 0.0130, 4600, 1)


def _medaglia():
    """in cima al portale: medaglione con una testina consumata e sopra il pezzo di fogliame."""
    q = [("u", (0, 0, 0.0), (0.165, 0.200, 0.075)), ("u", (0, -0.01, 0.075), (0.080, 0.110, 0.055)), ("u", (0, 0.055, 0.080), (0.095, 0.070, 0.050)), ("u", (0, -0.015, 0.128), (0.016, 0.030, 0.018))]
    ov = [(0.175 * math.cos(t), 0.215 * math.sin(t), 0.045) for t in (2 * math.pi * k / 20 for k in range(21))]
    q += filo(ov, 0.030, 0.030)
    for s in LAT:
        q += [("u", (s * 0.19, 0.17, 0.02), (0.055, 0.050, 0.045)), ("u", (s * 0.14, -0.22, 0.02), (0.06, 0.05, 0.045))]
    q += [("b", (0, 0.40, 0.0), (0.105, 0.15, 0.075)), ("u", (0, 0.57, 0.02), (0.115, 0.055, 0.080)), ("u", (-0.09, 0.30, 0.03), (0.05, 0.07, 0.05)), ("u", (0.10, 0.28, 0.03), (0.05, 0.07, 0.05)), ("u", (0.0, 0.40, 0.07), (0.06, 0.10, 0.04)), ("u", (0.07, 0.47, 0.05), (0.05, 0.05, 0.04)), ("u", (-0.07, 0.48, 0.05), (0.05, 0.05, 0.04))]
    return scultura.scolpisci("nsf_medaglia", q, 0.0135, 1500, 1)


ARX, ARZ = (0.24, 0.33, 0.43, 0.53, 0.635, 0.75, 0.87, 1.0, 1.13, 1.45, 1.90, 1.90), (0.435, 0.42, 0.395, 0.36, 0.31, 0.25, 0.18, 0.09, 0.0, 0.0, 0.0, 0.0)


def _alza(x):
    return float(np.interp(abs(x), ARX[:-1], ARZ[:-1]))


def portale():
    # vano: porta aperta, tende rosse e buio dietro
    box(BU, -WD - 0.01, WD + 0.01, 0.10, ZD + 0.02, DF + 0.10, DF + 0.16)
    box(GR, -WD - 0.01, WD + 0.01, FONDO, ZS, DF + 0.1, 0.06)
    for s in LAT:
        n = 13
        q = [(s * (0.80 + 0.385 * k / (n - 1)), -0.42 + (0.035 if k % 2 else -0.03)) for k in range(n)]
        lastra(TN, _specchio([(abs(x), d) for x, d in q] + [(1.185, -0.52), (0.80, -0.52)], s), 0.92, ZD)
        box(PV, *tra(s, 0.80, 1.185), ZS, 0.93, -0.55, -0.36)
    n = 41
    q = [(-1.185 + 2.37 * k / (n - 1), -0.38 + (0.03 if k % 2 else -0.025)) for k in range(n)]
    lastra(TN, q + [(1.185, -0.50), (-1.185, -0.50)], 4.17, ZD)
    # mostra della porta, stipiti e architrave
    de, fu = [(WD, ZS), (WD, ZD), (-WD, ZD), (-WD, ZS)], [(1.40, ZS), (1.40, 4.865), (-1.40, 4.865), (-1.40, ZS)]
    pr = [(0, -0.30), (0, 0.080), (0.28, 0.085), (0.34, 0.115), (0.70, 0.120), (0.78, 0.150), (1.0, 0.150), (1.0, 0.0)]
    fascia(F.fini(PO), de, fu, pr)
    g = [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(de, fu)] for t, d in ((0, -0.30), (0, 0.08), (1.0, 0.150), (1.0, 0.0))]
    scultura._LONTANO.append((PO, [F.kit.P(*p) for r in g for p in r], [[(j + 1) * 4 + i, (j + 1) * 4 + i + 1, j * 4 + i + 1, j * 4 + i] for j in range(3) for i in range(3)]))
    for s in LAT:
        box(PO, *tra(s, 1.38, 1.745), FONDO, 5.0, -0.02, 0.060)
        box(PO, *tra(s, 1.44, 1.66), 0.48, 4.80, 0.05, 0.085)
        box(ZO, *tra(s, WD, 1.79), FONDO, 0.42, -0.02, 0.18)
    a = [(-1.745, -0.02), (-1.745, 0.06), (1.745, 0.06), (1.745, -0.02)]
    corsa(PO, a, [(0, 4.85), (.095, 4.86), (.095, 4.97), (.055, 4.98), (.055, 5.06), (.070, 5.075), (.105, 5.15), (.120, 5.165), (.120, 5.225), (0, 5.25)], -0.05)
    # fregio con le specchiature, e il campo sotto l'arco
    box(PO, -1.60, 1.60, 5.20, 5.74, -0.02, 0.085)
    prisma(PO, [(-1.16, 5.70), (1.16, 5.70), (0.87, 5.90), (0.635, 6.03), (0.43, 6.11), (0.0, 6.17), (-0.43, 6.11), (-0.635, 6.03), (-0.87, 5.90)], -0.02, 0.085)
    prisma(ME, [(-0.80, 5.27), (0.80, 5.27), (0.62, 5.50), (0.72, 5.68), (0.55, 6.0), (-0.55, 6.0), (-0.72, 5.68), (-0.62, 5.50)], 0.0, 0.092)
    for s in LAT:
        x0, x1 = tra(s, 0.86, 1.50)
        anello(PO, rett(x0 + 0.05, x1 - 0.05, 5.34, 5.65), rett(x0, x1, 5.29, 5.70), [(0, 0.075), (0, 0.115), (1, 0.115), (1, 0.075)])
    # cornice spezzata coi dentelli
    pr = [(0, 5.735), (.035, 5.75), (.055, 5.80), (.055, 5.882), (.125, 5.888), (.140, 5.915), (.160, 5.925), (.265, 5.932), (.270, 5.980), (.295, 5.987), (.320, 6.017), (.320, 6.045), (0, 6.085)]
    for s in LAT:
        pl, dz = [(x, 0.0) for x in ARX[:-1]] + [(1.90, -0.05)], list(ARZ)
        scultura.onda(F.fini(PO), lato(pl, s), pr, dz if s > 0 else dz[::-1], -0.02)
        k = snello(pr, 0.05)
        g, m = len(k) + 2, len(pl)
        li = [scultura.scosta(lato(pl, s), o) for o, _ in k + [(-0.02, 0), (-0.02, 0)]]
        zz = [z for _, z in k] + [k[-1][1], k[0][1]]
        dd = dz if s > 0 else dz[::-1]
        scultura._LONTANO.append((PO, [F.kit.P(li[j][i][0], zz[j] + dd[i], li[j][i][1]) for i in range(m) for j in range(g)],
                                  [[i * g + j, (i + 1) * g + j, (i + 1) * g + (j + 1) % g, i * g + (j + 1) % g] for i in range(m - 1) for j in range(g)] + [list(range(g)), list(range((m - 1) * g, m * g))[::-1]]))
        for k in range(18):
            x = 0.30 + k * 0.096
            z = 5.806 + _alza(x)
            box(F.fini(PO), *tra(s, x - 0.029, x + 0.029), z, z + 0.072, 0.04, 0.118)
        scultura.chiocciola(PO, s * 0.285, 6.405, 0.085, 0.02, 0.40, -s, 1.3, 0.34)
        # mensole a S coi riccioli
        m = curva([(1.60, 5.50), (1.72, 5.43), (1.765, 5.33), (1.765, 5.20), (1.80, 5.05), (1.90, 4.90), (2.02, 4.80), (2.10, 4.68), (2.125, 4.56)], 0.07)
        g = [(s * x, z) for x, z in m]
        scultura.nastro(PO, g if s < 0 else g[::-1], 0.075, -0.02, 0.23)
        prisma(PO, [(s * x, z) for x, z in [(1.70, 4.45), (1.95, 4.40)] + m[::-1][2:] + [(1.60, 5.45)]][::s], -0.02, 0.150)
        for x, z, r, v in ((1.70, 5.60, 0.145, 1), (1.965, 4.565, 0.180, 1)):
            scultura.chiocciola(PO, s * x, z, r, -0.02, 0.27, s * v, 1.6, 0.32)
            disco(PO, s * x, z, r * 0.80, -0.02, 0.21, 14)
        for z in (4.86, 4.98, 5.10):
            rilievo(PO, _peduccio, 0, s * (1.80 + (5.10 - z) * 0.10), z, 0.15, 0.62, s)
        # riccioli e fiori sopra la cornice
        g = curva([(0.93, 6.35), (0.90, 6.50), (0.82, 6.66), (0.70, 6.76), (0.57, 6.78), (0.45, 6.73), (0.39, 6.62)], 0.07)
        scultura.nastro(OR, [(s * x, z) for x, z in (g if s < 0 else g[::-1])], [0.05] * len(g), 0.08, 0.20)
        scultura.chiocciola(OR, s * 0.505, 6.645, 0.095, 0.08, 0.20, -s, 1.2, 0.30)
        scultura.chiocciola(OR, s * 1.045, 6.33, 0.105, 0.08, 0.22, s, 1.3, 0.30)
        prisma(PO, [(s * x, z) for x, z in ((0.42, 6.42), (0.80, 6.24), (0.95, 6.16), (0.92, 6.44), (0.80, 6.62), (0.66, 6.70), (0.50, 6.66))][::s], 0.06, 0.13)
        rilievo(OR, _festone, 190, s * 1.57, 6.085, 0.20, 0.98, s)
    prisma(LA, [(0.31 * math.cos(t), 5.545 + 0.27 * math.sin(t)) for t in (2 * math.pi * k / 18 for k in range(18))], 0.08, 0.145)
    rilievo(OR, _stemma, 420, 0.0, 5.52, 0.10)
    box(PO, -0.20, 0.20, 6.14, 6.74, -0.02, 0.22)
    rilievo(OR, _medaglia, 220, 0.0, 6.52, 0.25)


# ---- scalinata, ripiano, muretti -----------------------------------------------------------------------------------------------------------------------
GRAD = [(5.01, 7.68, .22), (4.53, 7.34, .22), (4.08, 7.00, .22), (3.64, 6.66, .22), (3.20, 6.30, .21), (2.76, 5.93, .20), (2.34, 5.55, .17), (2.14, 5.13, 0.0)]


def _arcata(a, b, off, n=26, e=1.0):
    """mezza ellisse in pianta, dal muretto di sinistra a quello di destra."""
    g = [math.pi - math.pi * k / n for k in range(n + 1)]
    return [(off + a * math.copysign(abs(math.cos(t)) ** e, math.cos(t)), CP[2] - 0.02 + (b - CP[2] + 0.02) * max(0.0, math.sin(t)) ** e) for t in g]


def _quota(x, d):
    """altezza del gradino sotto un punto della scalinata."""
    r = [i for i, (a, b, o) in enumerate(GRAD) if ((x - o) / a) ** 2 + ((d - CP[2]) / (b - CP[2])) ** 2 < 1]
    return -H * (8 - max(r)) if r else TER


def scalinata():
    for i, (a, b, off) in enumerate(GRAD):
        z = -H * (8 - i)
        pl = _arcata(a, b, off, e=0.5 if i == 7 else 1.0)
        corsa(GR, pl, [(-0.02, FONDO if i == 0 else z - H - 0.03), (-0.02, z - 0.042), (0.0, z - 0.036), (0.0, z - 0.007), (-0.012, z)], -0.10)
        lastra(GR, scultura.scosta(pl, -0.05), (FONDO if i == 0 else z - H - 0.03), z - 0.001)
    corsa(GR, [(CP[0], 3.9), (CP[0], CP[2]), (CP[1], CP[2]), (CP[1], 3.9)], [(-0.02, -H - 0.03), (-0.02, -0.042), (0, -0.036), (0, -0.007), (-0.012, 0.0)], -0.40)
    # ripiano e muretto di sostegno
    box(PA, -5.72, 5.72, FONDO, -0.003, -0.20, CP[2] - 0.12)
    for s in LAT:
        x0, x1 = tra(s, 1.55, 5.87)
        box(MT, x0, x1, FONDO, 0.175, CP[2] - 0.36, CP[2])
        box(PS, x0 - 0.02, x1 + 0.02, 0.165, 0.232, CP[2] - 0.39, CP[2] + 0.025)
        x0, x1 = tra(s, 5.51, 5.87)
        box(MT, x0, x1, FONDO, 0.175, -0.20, CP[2] - 0.34)
        box(PS, x0 - 0.02, x1 + 0.02, 0.165, 0.232, -0.05, CP[2] - 0.37)
        # gradino davanti alla porta e ringhiera
        p = [(s * 1.28, 0.825, 4.30), (s * 1.47, 0.825, 4.34), (s * 4.96, -0.303, 4.86)]
        for a, b in zip(p, p[1:]):
            tube(FE, a, b, 0.027, 0.027, 6)
        for t in (0.0, 0.47, 1.0):
            x, z, d = (p[1][k] + (p[2][k] - p[1][k]) * t for k in range(3))
            piede = 0.0 if t == 0 else _quota(x, d)
            tube(FE, (x, piede - 0.02, d), (x, z, d), 0.018, 0.018, 6)
            for h in (0.30, 0.62):
                tube(FE, (x, piede + h, d), (x, piede + h + 0.05, d), 0.030, 0.030, 6)
            for v in LAT:
                q = curva([(x, z - 0.26), (x + v * 0.05, z - 0.15), (x + v * 0.12, z - 0.06 - v * s * 0.04)], 0.06)
                for (xa, za), (xb, zb) in zip(q, q[1:]):
                    tube(FE, (xa, za, d), (xb, zb, d), 0.008, 0.008, 4)
    box(GR, -1.50, 1.50, -0.05, 0.075, -0.1, 0.44)


# ---- corpo della chiesa: pianta della carta, altezze dalla carta tecnica e dalla foto aerea, finestre stimate ----------------------------------------------
NAV, TRA, CORO, TORRE = (-4.40, 4.45, -12.5, DF + 0.1), (-8.53, 9.50, -21.4, -12.35), (-2.40, 5.0, -27.7, -21.3), (-8.05, -2.55, -29.0, -23.45)


def corpo(x0, x1, d0, d1, z, colmo=0.0, asse="d", sporge=0.16):
    """blocco intonacato (d0 = dietro) col cornicione e il tetto a lastre, appena bombato."""
    box(IN, x0, x1, FONDO, z, d0, d1)
    tetto(TE, x0 - 0.05, x1 + 0.05, d0 - 0.05, d1 + 0.05, z + 0.12, colmo, asse)
    corsa(CO, [(x1, d1), (x1, d0), (x0, d0), (x0, d1), (x1, d1)][::-1], [(0.0, z - 0.48), (0.05, z - 0.46), (0.05, z - 0.26), (sporge, z - 0.14), (sporge, z + 0.02), (0.02, z + 0.13)], -0.05)


def finestrone(x, z0, zi, r):
    """finestra ad arco sui fianchi (forma stimata)."""
    g = arco(x, r, z0, zi, 10)
    prisma(VE, g, -0.05, 0.020)
    fascia(MA, g, arco(x, r + 0.18, z0, zi, 10), [(0.0, 0.0), (0.0, 0.07), (1.0, 0.07), (1.0, -0.02)])
    box(MA, x - r - 0.24, x + r + 0.24, z0 - 0.17, z0, -0.05, 0.13)
    box(FE, x - 0.018, x + 0.018, z0, zi + r, 0.0, 0.034)
    for z in (z0 + (zi - z0) * 0.5, zi):
        box(FE, x - r, x + r, z - 0.018, z + 0.018, 0.0, 0.034)


def navata():
    corpo(*NAV, 13.30, 0.55)
    corpo(*TRA, 15.00, 0.50, "x", 0.22)
    corpo(*CORO, 12.40, 0.40)
    box(IN, -8.30, -2.35, FONDO, 4.80, -23.6, -21.3)
    tetto(TE, -8.30, -2.35, -23.6, -21.3, 4.82)
    box(IN, -W + 0.02, NAV[0] + 0.05, FONDO, 5.60, -5.4, DF + 0.05)            # stanza bassa fra la facciata e la casa accanto
    tetto(TE, -W + 0.02, NAV[0] + 0.05, -5.4, DF + 0.05, 5.62)
    with ldn.lato((NAV[1], NAV[3]), (NAV[1], NAV[2])) as m:                     # fianco su Via Roma
        for k in range(3):
            finestrone(-m + 2.3 + k * (2 * m - 4.2) / 2, 8.40, 10.40, 0.62)
        for k in range(4):
            x = -m + 0.55 + k * (2 * m - 1.1) / 3
            box(MA, x - 0.34, x + 0.34, FONDO, 12.80, -0.05, 0.09)
        corsa(ZO, [(-m, 0.0), (m, 0.0)], [(0.10, FONDO), (0.10, -0.35), (0.0, -0.22)], -0.05)
    with ldn.lato((NAV[0], NAV[2]), (NAV[0], NAV[3])) as m:
        for k in range(3):
            finestrone(-m + 1.9 + k * (2 * m - 4.2) / 2, 8.40, 10.40, 0.62)
    with ldn.lato((TRA[1], TRA[3]), (TRA[1], TRA[2])) as m:                     # testata del transetto su Via Roma
        finestrone(0.0, 9.00, 11.60, 0.80)
        for x in (-m + 0.45, m - 0.45):
            box(MA, x - 0.40, x + 0.40, FONDO, 14.45, -0.05, 0.10)
        corsa(ZO, [(-m, 0.0), (m, 0.0)], [(0.11, FONDO), (0.11, -0.35), (0.0, -0.22)], -0.05)
    with ldn.lato((TRA[0], TRA[2]), (TRA[0], TRA[3])) as m:
        finestrone(0.0, 9.00, 11.60, 0.80)
    # campanile quadrato: due ordini, cella con quattro finestroni, terrazza incavata
    x0, x1, d0, d1 = TORRE
    cx, cd, w = (x0 + x1) / 2, (d0 + d1) / 2, (x1 - x0) / 2
    box(IN, x0, x1, FONDO, 14.6, d0, d1)
    pq = lambda k: [(cx - k, cd + k), (cx + k, cd + k), (cx + k, cd - k), (cx - k, cd - k), (cx - k, cd + k)]        # noqa: E731
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4)):
        q = pq(w)
        with ldn.lato(q[a], q[b]) as m:
            solido(IN, rett(-m, m, 14.5, 21.0), [(arco(0.0, 0.85, 15.90, 18.40, 12), None)], -0.60, 0.0)
            fascia(MA, arco(0.0, 0.85, 15.90, 18.40, 12), arco(0.0, 1.08, 15.90, 18.40, 12), [(0.0, -0.02), (0.0, 0.07), (1.0, 0.07), (1.0, -0.02)])
            box(MA, -1.15, 1.15, 15.70, 15.90, -0.62, 0.12)
            for x in (-m + 0.42, m - 0.42):
                box(MA, x - 0.36, x + 0.36, 14.95, 20.90, -0.05, 0.09)
                box(MA, x - 0.36, x + 0.36, FONDO, 14.30, -0.05, 0.09)
    box(BU, x0 + 0.7, x1 - 0.7, 14.5, 14.75, d0 + 0.7, d1 - 0.7)
    box(BU, x0 + 0.5, x1 - 0.5, 20.0, 20.3, d0 + 0.5, d1 - 0.5)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4)):
        q = pq(w)
        with ldn.lato(q[a], q[b]) as m:
            for pr in ([(0, 14.28), (.06, 14.30), (.09, 14.50), (.24, 14.62), (.24, 14.78), (0, 14.93)], [(0, 20.55), (.07, 20.58), (.10, 20.85), (.22, 21.0), (.36, 21.10), (.36, 21.32), (0, 21.50)]):
                n = len(pr)                                  # cornice coi capi a quartabuono
                v = [F.kit.P(e * (m + o), z, o) for e in LAT for o, z in pr] + [F.kit.P(e * m, z, -0.05) for e in LAT for z in (pr[0][1], pr[-1][1])]
                F.kit.add(CO, v, [[j, n + j, n + j + 1, j + 1] for j in range(n - 1)])
    crosta(CO, [[(x0 + e, 21.48, d1 - e) if k == 0 else (x1 - e, 21.48, d1 - e) if k == 1 else (x1 - e, 21.48, d0 + e) if k == 2 else (x0 + e, 21.48, d0 + e) if k == 3 else (x0 + e, 21.48, d1 - e) for k in range(5)] for e in (0.0, 0.62)][::-1],
           [[(x0 + e, 20.4, d1 - e) if k == 0 else (x1 - e, 20.4, d1 - e) if k == 1 else (x1 - e, 20.4, d0 + e) if k == 2 else (x0 + e, 20.4, d0 + e) if k == 3 else (x0 + e, 20.4, d1 - e) for k in range(5)] for e in (0.0, 0.62)][::-1])
    box(TE, x0 + 0.55, x1 - 0.55, 20.25, 20.45, d0 + 0.55, d1 - 0.55)


def masse():
    """pochi blocchi al posto dei pezzi fini."""
    for s in LAT:
        box(MU, *tra(s, WD, 5.60), FONDO, 9.05, DF, 0.06)
        box(MU, *tra(s, 5.60, W), FONDO, 9.05, DF, -0.22)
        box(MU, *tra(s, 2.82, 4.46), FONDO, 8.6, -0.1, 0.16)
        box(PO, *tra(s, WD, 1.79), FONDO, 5.7, -0.1, 0.17)
        box(MT, *tra(s, 1.55, 5.87), FONDO, 0.232, CP[2] - 0.38, CP[2] + 0.02)
        box(MT, *tra(s, 5.51, 5.87), FONDO, 0.232, -0.2, CP[2] - 0.3)
        prisma(MA, [(s * x, z) for x, z in ((4.2, 9.0), (5.92, 9.0), (5.92, 11.0), (4.9, 11.8), (4.35, 13.4), (4.2, 13.4))][::s], -0.55, 0.1)
    box(MU, -WD, WD, ZD, 9.05, DF, 0.06)
    box(BU, -WD, WD, FONDO, ZD, DF, -0.36)
    box(TG, -W - 0.4, W + 0.4, 8.62, 9.1, -0.5, 0.35), box(TG, -5.0, 5.0, 8.62, 9.1, 0.3, 0.70)
    box(MA, -WA, WA, 9.0, 16.2, DF, 0.10), box(TG, -WA - 0.45, WA + 0.45, 15.75, 16.12, -0.9, 0.55)
    prisma(MA, [(-2.2, 16.1), (2.2, 16.1), (0.45, 18.8), (-0.45, 18.8)], -0.6, 0.05)
    box(PO, -2.2, 2.2, 5.75, 6.1, 0.0, 0.40)
    box(PA, -5.72, 5.72, FONDO, 0.0, -0.20, CP[2])
    box(GR, -1.50, 1.50, -0.05, 0.075, -0.1, 0.44), box(GR, -WD, WD, -0.05, ZS, -0.5, 0.06)
    for i, (a, b, off) in enumerate(GRAD):
        lastra(GR, _arcata(a, b, off, 10, 0.5 if i == 7 else 1.0), FONDO if i == 0 else -H * (8 - i) - 0.2, -H * (8 - i))
    for x0, x1, d0, d1, z in ((*NAV, 13.6), (*TRA, 15.3), (*CORO, 12.6), (*TORRE, 21.5), (-8.3, -2.35, -23.6, -21.3, 4.85), (-W, NAV[0], -5.4, DF, 5.65)):
        box(IN, x0, x1, FONDO, z, d0, d1)


def texture():
    chiaro, bruno, grigio, nero = (0.800, 0.735, 0.625), (0.600, 0.485, 0.345), (0.560, 0.530, 0.475), (0.270, 0.245, 0.210)
    return {MU: intonaco(MU, 11, (((0.735, 0.690, 0.628), 0.38, 0.55), ((0.835, 0.775, 0.685), 0.32, 0.60), ((0.770, 0.690, 0.590), 0.16, 0.45)), (((0.640, 0.605, 0.555), 1.00, 0.28),)),
            MA: intonaco(MA, 12, (((0.660, 0.635, 0.590), 0.42, 0.65), ((0.800, 0.765, 0.705), 0.30, 0.65), ((0.545, 0.525, 0.485), 0.14, 0.55)), (((0.500, 0.480, 0.445), 0.95, 0.38),), 256, 0.024),
            IN: intonaco(IN, 13, (((0.690, 0.655, 0.600), 0.40, 0.60), ((0.810, 0.765, 0.695), 0.30, 0.60)), (((0.600, 0.575, 0.530), 0.90, 0.30),)),
            TE: intonaco(TE, 14, (((0.520, 0.510, 0.485), 0.38, 0.60), ((0.665, 0.650, 0.610), 0.28, 0.55)), (), 128),
            LA: intonaco(LA, 15, (((0.500, 0.495, 0.490), 0.35, 0.55), ((0.610, 0.600, 0.580), 0.30, 0.55)), (), 128),
            TN: F.legno(TN, 16, 128, 0.06),
            PV: F.legno(PV, 17),
            CO: pietra(CO, 21, 0.055, ((chiaro, 0.25), (bruno, 0.30), (grigio, 0.20)), 0.010, lungo=2.0), PO: pietra(PO, 22, 0.045, (((0.835, 0.790, 0.722), 0.30), ((0.690, 0.635, 0.560), 0.24)), 0.008),
            OR: pietra(OR, 23, 0.060, ((chiaro, 0.28), (bruno, 0.26), (grigio, 0.16)), 0.012), PS: pietra(PS, 24, 0.090, (((0.600, 0.570, 0.515), 0.34), (nero, 0.30)), 0.030),
            ME: pietra(ME, 25, 0.045, (((0.680, 0.655, 0.610), 0.30), ((0.500, 0.480, 0.445), 0.26)), 0.010), ZO: conci(ZO, 26, 6, 0.045, (((0.815, 0.745, 0.645), 0.30), ((0.640, 0.545, 0.430), 0.22), ((0.600, 0.560, 0.500), 0.16)), 0.010, 0.90),
            GR: conci(GR, 27, 9, 0.055, (((0.680, 0.655, 0.600), 0.32), ((0.470, 0.450, 0.405), 0.24)), 0.004, 0.82, 128, (28, 60)), PA: conci(PA, 28, 8, 0.050, (((0.700, 0.675, 0.620), 0.30), ((0.540, 0.520, 0.475), 0.25)), 0.004, 0.80, 256, (26, 50)),
            MT: intonaco(MT, 29, (((0.640, 0.505, 0.350), 0.36, 0.70), ((0.455, 0.430, 0.395), 0.30, 0.70), ((0.665, 0.610, 0.530), 0.26, 0.70)), (((0.360, 0.335, 0.300), 1.00, 0.45),), 256, 0.045), TG: conci(TG, 30, 12, 0.140, (((0.200, 0.170, 0.145), 0.34), ((0.430, 0.345, 0.265), 0.20), ((0.345, 0.335, 0.300), 0.18)), 0.020, 0.66, 128, (15, 22))}


def _tieni(x, d, z):
    """intradossi di porta e finestra, cella del campanile: si vedono solo di sbieco."""
    return -1.15 < d < 0.02 and (abs(x) < 1.25 and -0.1 < z < 4.7 or abs(x) < 1.1 and 10.3 < z < 13.5) or d < -23.4 and x < -2.5 and 14.5 < z < 21.4


if __name__ == "__main__":
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    F.costruisci([muri, trabeazioni, capitelli, volute, finestra, timpano, cartiglio, portale, scalinata, navata], masse, (MU, MA, CO, TG, ZO, PS, OR, PO, LA, VE, BU, TN, PV, FE, GR, MT, PA, IN, TE), (), texture,
                 F.occhi(W, 18.5, -29.0, 20.0, altri=[(x, d, z) for x in (-3, 0, 3) for d in (4.0, 6.5, 9.0, 13.0) for z in (0.6, 1.7, 3.5)]), _tieni,
                 {FE: r(0.12, 0.01), BU: r(0.08, 0.0), VE: r(0.12, 0.01)})
