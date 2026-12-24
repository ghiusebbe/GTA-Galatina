"""
Basilica di Santa Maria ad Nives, la chiesa madre di Copertino: il fianco sul sagrato con la porta dei leoni, la navata alta coi contrafforti, i finestroni a
trifoglio e il tetto di coppi, il campanile di Giovan Maria Tarantino (1588-1603) con la cella a colonne anellate, il corpo basso ai suoi piedi, la facciata a
capanna su via Margherita di Savoia col portale maggiore e la porta di bronzo, la porta di Sant'Anna, l'abside a cinque lati; sul sagrato i vasi.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/copertino_basilica.blend --python Modelli/copertino_basilica.py [-- bozza]
    blender -b Modelli/copertino_basilica.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto con le macchine ricostruite insieme, le schede del Catalogo (portali e leoni), la Carta Tecnica, le foto aeree di tre anni
(Tools/sorgenti/copertino_basilica/). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo il fianco sul sagrato (0 = asse della porta dei leoni, positivo a destra di chi guarda, cioè a ovest), d verso il sagrato (0 = filo della
navatella), z dal lastricato. La facciata principale è l'estremo destro: `ovest()` ci porta il piano di lavoro (u = -d, da sinistra a destra di chi la guarda).
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import casarano_annunziata as caa  # noqa: E402
import copertino_san_giuseppe as cog  # noqa: E402
import corigliano_torre_orologio as cto  # noqa: E402
import kit  # noqa: E402
import melpignano_palazzo_marchesale as mpm  # noqa: E402
import scultura  # noqa: E402
from casarano_annunziata import lato, tra, tutto_sesto  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from copertino_san_giuseppe import anello_pianta  # noqa: E402
from corigliano_torre_orologio import LAT, lathe_piano, nebbia, righe_scritte  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_carmine import balla  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, arco_muro, chiocciola, cordone, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido, specchia, tornito, viso, volto  # noqa: E402

ID = "copertino_basilica"
N, FILE = "cob_", "copertino_bas_"
IN, PI, CO, SC, LI, NI, CM, CG, DE, GR, CP, TE, LE, LP, BU, FE, BZ, AN, LA, LT, ER, GN, SG, LN, BF = (N + n for n in (
    "intonaco", "pietra", "cornici", "scultura", "licheni", "nicchie", "conci_campanile", "cornici_campanile", "dentelli", "contrafforti", "coppi", "terrazza", "legno", "legno_chiaro",
    "buio", "ferro", "bronzo", "zoccolo", "lapidi", "lettere", "erba", "gradino", "scultura_campanile", "leoni", "bronzo_figure"))
kit.COLORS.update({
    IN: (0.850, 0.800, 0.680), PI: (0.790, 0.735, 0.610), CO: (0.725, 0.670, 0.550), SC: (0.760, 0.705, 0.580), LI: (0.560, 0.480, 0.300), NI: (0.790, 0.725, 0.580), CM: (0.775, 0.645, 0.450), CG: (0.735, 0.610, 0.430),
    DE: (0.700, 0.590, 0.420), GR: (0.620, 0.590, 0.505), CP: (0.575, 0.460, 0.345), TE: (0.440, 0.435, 0.415), LE: (0.105, 0.110, 0.105), LP: (0.150, 0.155, 0.145), BU: (0.055, 0.055, 0.060), FE: (0.090, 0.085, 0.080),
    BZ: (0.120, 0.120, 0.112), AN: (0.610, 0.560, 0.465), LA: (0.820, 0.790, 0.710), LT: (0.380, 0.350, 0.300), ER: (0.300, 0.370, 0.170), GN: (0.560, 0.545, 0.510), SG: (0.745, 0.640, 0.465), LN: (0.520, 0.500, 0.440), BF: (0.310, 0.295, 0.255)})
kit.TILE.update({IN: 6.5, PI: 2.4, CO: 2.0, SC: 1.4, LI: 1.8, NI: 2.4, CM: 4.2, CG: 2.0, DE: 1.6, GR: 2.4, CP: 2.2, TE: 3.6, LE: 1.0, LP: 1.0, BU: 1.0, FE: 1.0, BZ: 1.0, AN: 2.2, LA: 1.0, LT: 1.0, ER: 1.0, GN: 2.0, SG: 1.4, LN: 1.2, BF: 1.0})
caa.NI, caa.CO, caa.SC, caa.PI = NI, CO, SC, PI            # nicchie a conchiglia e capitelli della Chiesa Madre di Casarano, coi colori di qui

YF = -3.0                                                  # filo della navatella: il punto del luogo sta tre metri dentro
XE, XW = -10.30, 12.85                                     # capi della navatella
DN, DS, DF = -6.10, -17.00, -21.60                         # muri della navata (nord e sud), fondo della navatella sud
ZN, ZG, ZC = 8.90, 15.05, 18.42                            # navatella, gronda della navata, colmo
XB = -18.50                                                # fondo della navata, dove comincia l'abside
TX, TD, TH, TC = -22.48, 0.25, 4.20, 3.85                  # campanile: centro, mezzo lato, mezzo lato della cella
CORPO, ZP = 4.13, 10.82                                    # corpo basso accanto al campanile: filo e altezza
CONTR = [-11.70 + 4.65 * k for k in range(6)]              # contrafforti


@contextmanager
def ovest():
    """la facciata su via Margherita di Savoia: x = metri dallo spigolo nord, d in fuori verso ovest."""
    prima = volto(XW, 0.0, math.pi / 2)
    yield
    kit.frame[:] = prima


@contextmanager
def girato(x, d, az):
    prima = volto(x, d, az)
    yield
    kit.frame[:] = prima


def tondo(x, z, r, n=24, rz=None):
    return [(x + r * math.cos(2 * math.pi * k / n), z + (rz or r) * math.sin(2 * math.pi * k / n)) for k in range(n)]


def file_di(fai, x0, x1, passo):
    """chiama fai(x, larghezza del posto) a passo regolare fra x0 e x1."""
    n = max(1, round((x1 - x0) / passo))
    for k in range(n):
        fai(x0 + (x1 - x0) * (k + 0.5) / n, (x1 - x0) / n)


def dentelli(mat, x0, x1, z0, z1, d0, d1, passo=0.12, pieno=0.55):
    file_di(lambda x, w: box(mat, x - w * pieno / 2, x + w * pieno / 2, z0, z1, d0, d1), x0, x1, passo)


# ---- sculture --------------------------------------------------------------------------------------------------------------------------------
def cartoccio(z=0.0, rx=0.26, rz=0.33, n=20):
    q = [("u", (0, z, 0.02), (rx, rz, 0.10))]
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        q.append(("c", (rx * 1.12 * math.cos(a), z + rz * 1.10 * math.sin(a), 0.04), (rx * 1.12 * math.cos(b), z + rz * 1.10 * math.sin(b), 0.04), 0.036, 0.036))
    return q


def ricciolo(x, z, r, g, giri, s, d=0.04, w=0.036):
    p = lambda i: (x + s * r * (1 - 0.10 * i) * math.cos(g + 0.8 * i), z + r * (1 - 0.10 * i) * math.sin(g + 0.8 * i), d + 0.006 * i)
    return [("c", p(k), p(k + 1), w, w * 0.96) for k in range(giri)]


def sposta(q, x, z, k, s=1, inc=0.0, kd=0.75, d=0.0):
    """pezzi di una scultura rimpiccioliti di k, specchiati (s), piegati di inc nel piano e schiacciati in rilievo (kd), coi piedi in (x, z)."""
    c, n = math.cos(inc), math.sin(inc)
    P = lambda p: (x + s * k * (p[0] * c + p[1] * n), z + k * (p[1] * c - p[0] * n), d + k * kd * p[2])
    out = []
    for t, *a in q:
        if t == "u":
            out.append((t, P(a[0]), tuple(k * r for r in a[1][:2]) + (k * a[1][2] * 0.8,), s * (inc + (a[2] if len(a) > 2 else 0.0))))
        elif t == "b":
            out.append((t, P(a[0]), tuple(k * r for r in a[1])))
        else:
            out.append((t, P(a[0]), P(a[1]), k * a[2], k * a[3]))
    return out


def fuso(q):
    """gli stessi pezzi di scolpisci() già fatti in un colpo solo: con centinaia di pezzi la fusione parte subito."""
    V, F = [], []
    m = 8
    giro_ = [2 * math.pi * k / m for k in range(m)]

    def anelli(ps, u, w):                                  # ps = [(centro, raggio lungo u, raggio lungo w)], chiuso alle punte
        o = len(V)
        for c, a, b in ps:
            V.extend(tuple(c[i] + a * math.cos(g) * u[i] + b * math.sin(g) * w[i] for i in range(3)) for g in giro_)
        F.extend([o + j * m + k, o + j * m + (k + 1) % m, o + (j + 1) * m + (k + 1) % m, o + (j + 1) * m + k] for j in range(len(ps) - 1) for k in range(m))
        F.extend([[o + k for k in range(m)][::-1], [o + (len(ps) - 1) * m + k for k in range(m)]])
    for t, *a in q:
        if t == "b":
            o = len(V)
            V.extend((a[0][0] + i * a[1][0], a[0][1] + j * a[1][1], a[0][2] + k * a[1][2]) for i in LAT for j in LAT for k in LAT)
            F.extend([o + i for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
        elif t == "u":
            (x, z, d), (rx, rz, rd), inc = a[0], a[1], (a[2] if len(a) > 2 else 0.0)
            asse, u = (math.sin(inc), math.cos(inc), 0.0), (math.cos(inc), -math.sin(inc), 0.0)
            anelli([(tuple(c + rz * math.sin(e) * s for c, s in zip((x, z, d), asse)), rx * math.cos(e), rd * math.cos(e)) for e in (-1.35, -0.85, -0.3, 0.3, 0.85, 1.35)], u, (0.0, 0.0, 1.0))
        else:
            p0, p1 = np.array(a[0], float), np.array(a[1], float)
            v = p1 - p0
            n = v / max(1e-6, np.linalg.norm(v))
            u = np.cross(n, (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0))
            u /= np.linalg.norm(u)
            w = np.cross(n, u)
            r0, r1 = a[2], a[3]
            punte = [(p0 - n * r0 * 0.94, r0 * 0.34, r0 * 0.34), (p0 - n * r0 * 0.6, r0 * 0.8, r0 * 0.8)] if t == "c" else []
            coda = [(p1 + n * r1 * 0.6, r1 * 0.8, r1 * 0.8), (p1 + n * r1 * 0.94, r1 * 0.34, r1 * 0.34)] if t == "c" else []
            anelli(punte + [(p0, r0, r0), (p1, r1, r1)] + coda, u, w)
    return [("m", V, F)]


def gente(gesto, barba=0.0, veste=True, manto=1):
    """figura in piedi senza base: gesto = posizione delle due mani."""
    pose = {"giu": ((-0.29, 0.97, 0.05), (-0.20, 0.72, 0.14)), "petto": ((-0.29, 0.97, 0.05), (-0.04, 1.08, 0.20)), "su": ((-0.36, 1.20, 0.10), (-0.40, 1.52, 0.18)), "avanti": ((-0.33, 1.05, 0.12), (-0.52, 1.06, 0.26))}
    a, b = pose[gesto[0]], pose[gesto[1]]
    m = lambda p: (-p[0], p[1], p[2])
    return scultura._ritto((a[0], m(b[0])), (a[1], m(b[1])), viso(0.02, 1.535, 0.045, 0.124, barba), gonna=veste, manto=manto)[1:]


def ala(x, z, k, s, a0, a1, n=6):
    """ala a ventaglio dalla spalla (x, z), penne lunghe k fra gli angoli a0 e a1."""
    q = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        l = k * (1 - 0.35 * i / (n - 1))
        q += [("c", (x, z, 0.02), (x + s * l * 0.55 * math.cos(a), z + l * 0.55 * math.sin(a), 0.045), 0.030, 0.036), ("c", (x + s * l * 0.55 * math.cos(a), z + l * 0.55 * math.sin(a), 0.045), (x + s * l * math.cos(a - 0.18), z + l * math.sin(a - 0.18), 0.02), 0.036, 0.018)]
    return q


def panno(punti, r=0.022, n=3, passo=0.045):
    """pieghe di stoffa: la stessa curva ripetuta di fianco."""
    q = []
    for i in range(n):
        l = curva([(x + 0.3 * passo * i, z - passo * i) for x, z in punti], 3)
        q += [("c", (*a, 0.03), (*b, 0.03), r * (1 - 0.15 * i), r * (1 - 0.15 * i)) for a, b in zip(l, l[1:])]
    return q


def anta_popolo():
    q = sposta(gente(("petto", "giu"), 0.10), -0.36, 0.48, 0.80, 1, 0.03, d=0.02) + sposta(gente(("avanti", "petto")), 0.03, 0.46, 0.83, -1, -0.04, d=0.02) + sposta(gente(("giu", "avanti"), 0.0, False, 0), 0.38, 0.47, 0.82, -1, 0.02, d=0.02)
    q += sposta(gente(("su", "petto")), -0.17, 0.46, 0.50, 1, 0.05, d=0.07)
    for x, k, s, g in ((-0.42, 0.74, 1, ("petto", "su")), (-0.14, 0.76, -1, ("petto", "petto")), (0.20, 0.74, 1, ("petto", "giu")), (0.45, 0.72, -1, ("petto", "petto"))):
        q += sposta(gente(g, 0.08 if s > 0 else 0.0), x, 1.02, k, s, 0.02 * s, d=-0.03)
    q += [("u", (0.10, 2.52, 0.02), (0.23, 0.21, 0.035))] + [("c", (0.10 + 0.24 * math.cos(a), 2.52 + 0.22 * math.sin(a), 0.03), (0.10 + 0.24 * math.cos(b), 2.52 + 0.22 * math.sin(b), 0.03), 0.018, 0.018) for a, b in ((math.pi * k / 7, math.pi * (k + 1) / 7) for k in range(14))]
    q += [("c", (-0.50, 1.95, 0.02), (-0.38, 2.88, 0.02), 0.016, 0.014), ("c", (0.46, 2.0, 0.02), (0.36, 2.86, 0.02), 0.016, 0.014)]
    q += panno([(-0.44, 2.72), (-0.30, 2.80), (-0.18, 2.68), (-0.05, 2.76), (0.02, 2.84)], n=5) + panno([(0.40, 2.80), (0.44, 2.66), (0.50, 2.55), (0.48, 2.42)], n=3)
    q += sposta(gente(("avanti", "petto")), 0.10, 2.74, 0.74, -1, 0.28, d=0.03) + ala(-0.22, 3.62, 0.34, -1, 0.95, -0.95, 7)      # l'angelo grande, chino
    q += sposta(gente(("petto", "avanti")), 0.33, 2.95, 0.58, 1, 0.02, d=0.0) + ala(0.38, 3.68, 0.19, 1, 1.1, -0.9, 5)
    return q + [("b", (-0.40, 4.02, 0.02), (0.085, 0.12, 0.022)), ("c", (-0.40, 3.90, 0.04), (-0.40, 4.14, 0.04), 0.014, 0.014)] + raggi(1)


def anta_papa(testa, extra):
    q = sposta(gente(("petto", "petto")), -0.40, 0.48, 0.62, 1, 0.0, d=0.03) + sposta(gente(("avanti", "giu"), 0.11), 0.02, 0.92, 0.84, -1, 0.10, d=0.04) + sposta(gente(("avanti", "petto"), 0.09, False, 0), 0.34, 0.46, 0.66, 1, 0.28, d=0.05)
    q += [("b", (0.00, 0.72, 0.02), (0.17, 0.24, 0.05)), ("b", (0.00, 0.97, 0.03), (0.21, 0.025, 0.065)), ("b", (0.12, 0.50, 0.02), (0.30, 0.03, 0.06))]
    q += sposta(gente(("petto", "giu"), 0.0), 0.43, 1.06, 0.80, -1, 0.02, d=-0.01) + sposta(gente(("petto", "su"), 0.09), -0.40, 1.12, 0.76, 1, 0.03, d=-0.02) + sposta(gente(("giu", "petto")), 0.22, 1.20, 0.72, 1, 0.0, d=-0.04)
    # facciata della chiesa, scale e vessilli
    q += [("b", (-0.33, 2.72, 0.0), (0.17, 0.19, 0.020)), ("b", (-0.33, 2.93, 0.01), (0.19, 0.018, 0.030)), ("b", (-0.33, 2.62, 0.02), (0.045, 0.09, 0.020)), ("b", (-0.10, 2.62, 0.0), (0.05, 0.12, 0.018)), ("b", (0.0, 2.68, 0.0), (0.05, 0.18, 0.018))]
    q += panno([(0.50, 2.75), (0.38, 2.70), (0.30, 2.55), (0.18, 2.50), (0.10, 2.38)], n=5) + [("c", (0.30, 2.0, 0.02), (0.52, 2.86, 0.02), 0.015, 0.013)]
    # Madonna seduta col Bambino, il nimbo e il manto che scende
    q += [("u", (0.10, 4.02 - 0.22, 0.0), (0.21, 0.21, 0.022))] + sposta(scultura._ritto(((-0.30, 1.02, 0.05), (0.31, 0.98, 0.06)), ((-0.20, 1.02, 0.20), (0.30, 1.06, 0.22)), testa, extra)[1:], 0.10, 2.86, 0.60, 1, 0.0, d=0.04)
    q += panno([(-0.20, 3.35), (-0.16, 3.10), (-0.02, 2.95), (0.12, 2.92)], n=4) + panno([(0.42, 3.50), (0.44, 3.22), (0.36, 3.02), (0.22, 2.94)], n=4)
    return q + [("u", (0.40, 4.05, 0.02), (0.10, 0.13, 0.03)), ("c", (0.32, 4.17, 0.04), (0.48, 4.17, 0.04), 0.022, 0.022)] + raggi(-1)


def raggi(s):
    """i raggi della croce che scendono sulle figure."""
    c = (s * 0.50, 3.50)
    return [("c", (c[0], c[1], 0.0), (c[0] - s * 0.95 * math.cos(a), c[1] - 0.95 * math.sin(a), -0.004), 0.013, 0.020) for a in (0.55, 0.85, 1.15, 1.40)]


def foglina():
    """foglia da cornice, alta 1: bordo a lobi, costola rialzata, dietro aperta perché sta sempre appoggiata."""
    m = [(0.30, 0.02, 0.05), (0.44, 0.26, 0.09), (0.29, 0.40, 0.09), (0.40, 0.62, 0.15), (0.24, 0.78, 0.20)]
    b = [(-x, z, d) for x, z, d in m] + [(0.0, 1.0, 0.24)] + m[::-1]
    c = [(0.0, 0.02, 0.16), (0.0, 0.45, 0.22), (0.0, 0.80, 0.34)]
    v, n = b + c + [(x, z, -0.12) for x, z, _ in b], len(b)
    f = [[0, n, n + 1, 1], [1, n + 1, 2], [2, n + 1, n + 2, 3], [3, n + 2, 4], [4, n + 2, 5]]
    f += [[n - 1 - i if i < n else i for i in q][::-1] for q in f]
    f += [[i, i + 1, n + 3 + i + 1, n + 3 + i] for i in range(n - 1)]
    return v, f


def catalogo(fine):
    D = {"foglia": foglia_acanto(), "foglina": foglina()}
    q = [("u", (0, 0, 0.045), (0.036, 0.036, 0.034))]
    for k in range(7):
        a = 2 * math.pi * k / 7
        q += [("c", (0.04 * math.cos(a), 0.04 * math.sin(a), 0.03), (0.11 * math.cos(a), 0.11 * math.sin(a), 0.030), 0.018, 0.036)]
    D["rosa"] = scolpisci("cob_rosa", q, 0.0095, 380, 1)
    # leone accovacciato, consumato: criniera a cappuccio fin sulle spalle, zampe davanti dritte, la preda fra le zampe
    q = [("u", (0, 0.27, -0.33), (0.27, 0.27, 0.30)), ("c", (0, 0.32, -0.28), (0, 0.66, 0.02), 0.235, 0.215), ("u", (0, 0.66, 0.06), (0.235, 0.27, 0.215)), ("u", (0, 0.93, 0.12), (0.205, 0.235, 0.215)),
         ("u", (0, 0.99, 0.25), (0.125, 0.115, 0.13)), ("u", (0, 0.915, 0.34), (0.088, 0.070, 0.085)), ("c", (0, 1.02, 0.34), (0, 0.945, 0.41), 0.034, 0.045), ("u", (0, 1.12, 0.10), (0.155, 0.10, 0.16))]
    for l in LAT:
        q += [("c", (l * 0.135, 0.60, 0.13), (l * 0.145, 0.30, 0.20), 0.095, 0.070), ("c", (l * 0.145, 0.30, 0.20), (l * 0.150, 0.06, 0.205), 0.070, 0.066), ("u", (l * 0.150, 0.050, 0.29), (0.078, 0.052, 0.11)),
              ("u", (l * 0.245, 0.24, -0.12), (0.105, 0.20, 0.24)), ("u", (l * 0.265, 0.055, 0.05), (0.070, 0.052, 0.15)), ("u", (l * 0.050, 1.025, 0.355), (0.026, 0.018, 0.020)), ("u", (l * 0.13, 1.08, 0.13), (0.040, 0.045, 0.035)),
              ("c", (l * 0.05, 0.90, 0.40), (l * 0.07, 0.88, 0.37), 0.032, 0.030)]
        q += [("c", (l * 0.150 + 0.035 * n, 0.045, 0.33), (l * 0.150 + 0.038 * n, 0.026, 0.405), 0.024, 0.018) for n in (-1, 0, 1)]
    q += scultura._squame(0, 0.74, 0.03, 0.215, 0.40, 0.225, 7, 8, 0.050)
    q += [("u", (-0.02, 0.12, 0.34), (0.115, 0.085, 0.10)), ("u", (0.07, 0.17, 0.42), (0.060, 0.065, 0.060)), ("c", (0.26, 0.10, -0.48), (0.31, 0.12, -0.10), 0.040, 0.034), ("u", (0.32, 0.13, -0.04), (0.055, 0.055, 0.075))]
    D["leone"] = scolpisci("cob_leone", q, 0.0135, 3400 if fine else 2600, 2)
    # Madonna della Neve: il Bambino sul braccio a sinistra di chi guarda, corona, velo e manto
    V = viso(0.02, 1.535, 0.045, 0.120)
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.115, 1.54, -0.02), (0.02 + l * 0.165, 1.20, 0.02), 0.045, 0.055) for l in LAT]
    corona = [("u", (0.02 + 0.095 * math.cos(t), 1.70, 0.02 + 0.095 * math.sin(t)), (0.024, 0.052, 0.024)) for t in (math.pi * k / 4 for k in range(8))]
    bimbo = [("u", (-0.25, 1.21, 0.12), (0.085, 0.12, 0.08)), ("u", (-0.25, 1.10, 0.13), (0.09, 0.07, 0.09)), ("c", (-0.21, 1.10, 0.17), (-0.17, 0.96, 0.25), 0.042, 0.028), ("c", (-0.30, 1.10, 0.17), (-0.29, 0.94, 0.25), 0.042, 0.028),
             ("c", (-0.19, 1.27, 0.14), (-0.07, 1.33, 0.15), 0.032, 0.024), ("c", (-0.32, 1.27, 0.12), (-0.40, 1.18, 0.19), 0.032, 0.024)] + viso(-0.255, 1.41, 0.13, 0.075)
    D["madonna"] = scolpisci("cob_madonna", scultura._ritto(((-0.30, 1.02, 0.05), (0.31, 0.98, 0.06)), ((-0.20, 1.02, 0.20), (0.33, 0.93, 0.29)), V + corona, velo + bimbo), 0.0105, 3800 if fine else 2400, 2)
    # stemmi: quello piccolo accanto all'occhio, quello grande coronato sul portale maggiore
    D["stemma"] = scolpisci("cob_stemma", cartoccio() + [p for l in LAT for p in ricciolo(l * 0.27, 0.36, 0.085, 0.4, 6, l) + ricciolo(l * 0.27, -0.33, 0.080, -1.4, 6, l) + ricciolo(l * 0.36, 0.0, 0.070, 0.0, 5, l)]
                            + [("u", (0, 0.42, 0.06), (0.14, 0.075, 0.075)), ("u", (0, 0.06, 0.12), (0.10, 0.12, 0.05)), ("c", (-0.12, -0.12, 0.10), (0.12, -0.12, 0.10), 0.030, 0.030)], 0.0120, 1500, 1)
    q = cartoccio(0.0, 0.25, 0.34) + [p for l in LAT for p in ricciolo(l * 0.27, 0.28, 0.105, 0.3, 7, l, 0.05, 0.044) + ricciolo(l * 0.28, -0.24, 0.100, -1.2, 7, l, 0.05, 0.044)]
    q += [("c", (0, -0.36, 0.05), (0, -0.62, 0.04), 0.13, 0.085), ("u", (0, -0.58, 0.06), (0.16, 0.055, 0.09))] + [("u", (l * 0.13, -0.42, 0.10), (0.085, 0.075, 0.07)) for l in LAT]
    q += [("c", (l * 0.20 * k / 3, 0.44, 0.09), (l * 0.25 * k / 3, 0.62 - 0.03 * k, 0.09), 0.050, 0.040) for l in LAT for k in range(4)] + [("c", (-0.24, 0.43, 0.08), (0.24, 0.43, 0.08), 0.055, 0.055), ("c", (-0.02, 0.18, 0.13), (0.02, -0.20, 0.13), 0.060, 0.045),
          ("c", (0, 0.05, 0.13), (-0.16, 0.16, 0.12), 0.045, 0.030), ("c", (0, 0.05, 0.13), (0.16, 0.16, 0.12), 0.045, 0.030)]
    D["stemmone"] = scolpisci("cob_stemmone", q, 0.0130, 2600, 1)
    # girale dei fregi: un tralcio che si arriccia con la foglia
    q = ricciolo(0.0, 0.0, 0.125, 2.6, 9, 1, 0.02, 0.032) + [("c", (-0.24, -0.09, 0.015), (-0.10, 0.075, 0.02), 0.030, 0.034), ("c", (0.09, -0.10, 0.02), (0.24, -0.07, 0.015), 0.034, 0.028), ("u", (0, 0, 0.03), (0.042, 0.042, 0.035)),
         ("u", (0.17, 0.075, 0.02), (0.075, 0.038, 0.030), 0.7), ("u", (-0.17, -0.085, 0.02), (0.070, 0.036, 0.030), 0.6), ("u", (0.19, -0.015, 0.02), (0.05, 0.03, 0.028), -0.5)]
    D["girale"] = scolpisci("cob_girale", q, 0.0105, 320, 1)
    # palmetta da candelabra: due riccioli che partono da uno stelo
    q = [("c", (0, -0.20, 0.015), (0, 0.20, 0.015), 0.022, 0.018), ("u", (0, 0.03, 0.02), (0.036, 0.055, 0.032))]
    for l in LAT:
        q += [("c", (0, -0.12, 0.015), (l * 0.075, -0.05, 0.02), 0.020, 0.024), ("c", (l * 0.075, -0.05, 0.02), (l * 0.105, 0.03, 0.02), 0.024, 0.024), ("c", (l * 0.105, 0.03, 0.02), (l * 0.060, 0.075, 0.02), 0.024, 0.022), ("u", (l * 0.045, 0.035, 0.02), (0.024, 0.024, 0.024)),
              ("c", (0, 0.10, 0.015), (l * 0.075, 0.155, 0.015), 0.020, 0.014), ("c", (0, -0.17, 0.015), (l * 0.085, -0.155, 0.015), 0.018, 0.012)]
    D["palmetta"] = scolpisci("cob_palmetta", q, 0.0095, 250, 1)
    # conchiglia del campanile, volta in su
    D["conchiglia"] = scolpisci("cob_conchiglia", [("c", (0, -0.10, 0.02), (0.30 * math.cos(a), -0.10 + 0.30 * math.sin(a), 0.06), 0.024, 0.052) for a in (math.pi * (0.06 + 0.88 * k / 8) for k in range(9))] + [("u", (0, -0.11, 0.05), (0.075, 0.050, 0.050))], 0.0135, 520, 1)
    # capitello composito tondo per un fusto di raggio 0,27: due giri di foglie e quattro volute
    q = [("t", (0, 0.0, 0), (0, 0.55, 0), 0.25, 0.30)]
    for g, z, h, r0, r1, n in ((0.0, 0.02, 0.26, 0.255, 0.355, 8), (0.5, 0.20, 0.27, 0.285, 0.390, 8)):
        for k in range(n):
            a = 2 * math.pi * (k + g) / n
            q += [("c", (r0 * math.cos(a), z, r0 * math.sin(a)), ((r0 + 0.03) * math.cos(a), z + h * 0.75, (r0 + 0.03) * math.sin(a)), 0.060, 0.062), ("c", ((r0 + 0.03) * math.cos(a), z + h * 0.75, (r0 + 0.03) * math.sin(a)), (r1 * math.cos(a), z + h * 0.92, r1 * math.sin(a)), 0.058, 0.040)]
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        q += [("u", (0.40 * math.cos(a), 0.545, 0.40 * math.sin(a)), (0.095, 0.095, 0.095)), ("c", (0.27 * math.cos(a), 0.38, 0.27 * math.sin(a)), (0.41 * math.cos(a), 0.56, 0.41 * math.sin(a)), 0.045, 0.060)]
        b = math.pi / 2 * k
        q.append(("u", (0.335 * math.cos(b), 0.60, 0.335 * math.sin(b)), (0.060, 0.060, 0.060)))
    D["capitello"] = scolpisci("cob_capitello", q, 0.0165, 1000 if fine else 800, 1)
    # porta di bronzo: a sinistra il popolo coi vessilli e gli angeli, a destra il Papa che fonda la chiesa sulla neve e la Madonna col Bambino
    for nome, q in (("bronzo_s", anta_popolo()), ("bronzo_d", anta_papa(V + corona, velo + bimbo))):
        D[nome] = scolpisci("cob_" + nome, fuso(q), 0.0125 if fine else 0.016, 11000 if fine else 3200, 1)
    q = viso(0, 0.0, 0.10, 0.155)                          # testina con le ali a ventaglio
    for l in LAT:
        for ln, an, r in ((0.40, 0.95, 0.050), (0.42, 0.70, 0.052), (0.39, 0.45, 0.050), (0.32, 0.18, 0.046), (0.22, -0.12, 0.040)):
            q.append(("c", (l * 0.08, -0.03, 0.03), (l * (0.08 + ln * math.cos(an)), 0.02 + ln * math.sin(an), 0.035), r * 0.8, r))
    D["testina"] = scolpisci("cob_testina", q, 0.0130, 700, 1)
    # cespuglio dei vasi
    q = [("u", (0.26 * math.cos(2.4 * k) * (k / 11) ** 0.5, 0.38 + 0.30 * math.sin(1.7 * k) + 0.02 * k, 0.26 * math.sin(2.4 * k) * (k / 11) ** 0.5), (0.20, 0.17, 0.20)) for k in range(12)]
    D["cespuglio"] = scolpisci("cob_cespuglio", q, 0.045, 260, 0)
    return D


def capitello_piatto(D, c, w, d, z0, z1):
    """capitello di lesena: foglie sotto, due volute agli spigoli, rosetta, abaco."""
    H = z1 - z0
    pl = [(c - w, -0.03), (c - w, d), (c + w, d), (c + w, -0.03)]
    corsa(PI, pl, [(0.0, z0), (0.02, z0 + 0.03), (0.0, z0 + 0.06), (0.01, z0 + 0.5 * H), (0.035, z0 + 0.8 * H), (0.0, z0 + 0.84 * H)], -0.03)
    for x in (-0.62 * w, 0.0, 0.62 * w):
        posa(SC, D["foglia"], c + x, z0 + 0.07, d + 0.005, w * 0.80, 1, kz=0.50 * H)
    for e in LAT:
        chiocciola(SC, c + e * (w + 0.01), z0 + 0.70 * H, 0.23 * H, d - 0.06, d + 0.075, e, 1.4, 0.38)
        nastro(SC, curva([(c + e * 0.25 * w, z0 + 0.45 * H), (c + e * 0.5 * w, z0 + 0.72 * H), (c + e * w * 0.95, z0 + 0.88 * H)], 3), 0.10 * H, d - 0.02, d + 0.055)
    corsa(CO, pl, [(0.0, z0 + 0.84 * H), (0.045, z0 + 0.86 * H), (0.045, z1), (0.0, z1 + 0.01)], -0.03)
    posa(SC, D["rosa"], c, z0 + 0.88 * H, d + 0.02, 0.24 * H / 0.11)
    lontana(PI, [(c - w, z0), (c + w, z0), (c + w + 0.05, z1), (c - w - 0.05, z1)], d - 0.02, d + 0.05)


# ---- navatella nord e porta dei leoni ----------------------------------------------------------------------------------------------------------
def navatella():
    fori = [(rett(-2.88, 2.88, -0.2, 4.35), None), (rett(-1.25, 1.25, 5.45, 7.25), None)]
    solido(IN, rett(XE, XW, -0.35, ZN - 0.05), fori, -0.65, 0.0)
    box(IN, XE, XW - 0.64, 5.0, ZN - 0.10, DN - 0.1, -0.60)
    box(TE, XE + 0.05, XW - 0.45, ZN - 0.12, ZN + 0.01, DN - 0.05, -0.40)
    for x0, x1 in ((XE, -4.75), (4.60, XW)):               # striscia scura dell'umido al piede
        box(AN, x0, x1 + 0.02, -0.35, 0.42, -0.1, 0.022)
    # fascia e cornice girano sul fianco e sulla facciata
    for g in ([(XE, 0.0), (XW, 0.0), (XW, DN + 0.02)], [(XW, DS), (XW, DF)]):
        corsa(CO, g, [(0.0, 7.78), (0.05, 7.80), (0.05, 7.88), (0.09, 7.92), (0.12, 7.99), (0.16, 8.02), (0.16, 8.07), (0.0, 8.10)], -0.05)
        corsa(CO, g, [(0.0, 8.56), (0.04, 8.58), (0.06, 8.65), (0.14, 8.72), (0.24, 8.76), (0.26, 8.84), (0.31, 8.87), (0.32, 8.93), (0.0, 8.97)], -0.35)
        corsa(LI, g, [(0.30, 8.925), (0.31, 8.945), (0.10, 9.00), (-0.32, 9.03)], -0.36)
    # le due lapidi murate
    box(LA, 7.17, 8.00, 3.14, 3.85, -0.02, 0.035)
    righe_scritte(7.24, 7.93, 3.20, 3.80, 8, 0.037, 7, LT)
    box(AN, 10.16, 10.62, 3.35, 3.48, -0.02, 0.025)


def tavolato(x0, x1, z0, z1, f, n):
    """ante di tavole orizzontali, con la fessura fra l'una e l'altra."""
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        for s in LAT:
            box(LP, *tra(s, 0.012, x1), a + 0.012, b - 0.012, f - 0.02, f + 0.022)


PZ = [(1.24, -0.3), (1.24, 0.60), (1.82, 0.60), (1.82, 0.42), (2.98, 0.42), (2.98, -0.05)]       # pianta del piedistallo
PT = [(1.33, 0.05), (1.33, 0.40), (1.79, 0.40), (1.79, 0.07), (2.59, 0.07), (2.59, 0.14), (2.95, 0.14), (2.95, -0.05)]       # e della trabeazione


def porta_leoni(D):
    f = -0.33
    archi = [(tutto_sesto(s * 2.145, 0.425, 1.50, 3.08, 16), None) for s in LAT]
    solido(PI, rett(-2.95, 2.95, -0.30, 4.42), [(rett(-0.95, 0.95, 0.02, 3.76), None)] + archi, -0.62, 0.05)
    box(LE, -1.0, 1.0, 0.0, 3.80, f - 0.12, f)
    tavolato(0, 0.95, 0.06, 3.74, f, 13)
    for z in (2.62,):
        box(LE, -0.94, 0.94, z, z + 0.09, f, f + 0.045)
    lontana(LE, rett(-0.94, 0.94, 0.05, 3.75), f - 0.05, f + 0.02, False)
    box(GN, -1.24, 1.24, -0.3, 0.09, f - 0.1, 0.30)
    # mostra della porta: fasce, perle, architrave con la scritta
    mostra = [(0.0, -0.30), (0.0, 0.05), (0.06, 0.085), (0.16, 0.085), (0.18, 0.11), (0.30, 0.11), (0.32, 0.14), (0.38, 0.14)]
    for s in LAT:
        for (a, da), (b, db) in zip(mostra, mostra[1:]):
            if b > a:
                box(PI, *tra(s, 0.94 + a, 0.94 + b), 0.05, 3.80, -0.02, max(da, db))
    box(PI, -1.32, 1.32, 3.76, 4.43, -0.05, 0.085)
    cordone(SC, [(-0.95, 3.815, 0.10), (0.95, 3.815, 0.10)], 0.032, 0.16, 5)
    kit.inscription("D.MARIAE AD NIVES DICATVM", -0.92, 0.92, 4.05, 0.115, 0.089, LT, 3)
    corsa(CO, [(-1.32, -0.02), (-1.32, 0.09), (1.32, 0.09), (1.32, -0.02)], [(0.0, 4.15), (0.03, 4.17), (0.03, 4.24), (0.055, 4.27), (0.055, 4.36), (0.08, 4.38), (0.08, 4.43), (0.0, 4.44)], -0.05)
    for s in LAT:
        c = s * 2.145
        # piedistallo: base, dado, cimasa; sul risalto il rilievo della candelabra
        g = lato(s, PZ)
        lastra(PI, g, -0.30, 1.40)
        corsa(PI, g, [(0.09, -0.30), (0.09, 0.13), (0.07, 0.17), (0.075, 0.21), (0.03, 0.25), (0.0, 0.28)], -0.15)
        corsa(CO, g, [(0.0, 1.17), (0.025, 1.18), (0.04, 1.23), (0.085, 1.27), (0.095, 1.34), (0.11, 1.36), (0.11, 1.42), (0.04, 1.47), (0.0, 1.49)], -0.30)
        for a, b, d in ((1.32, 1.74, 0.60), (1.92, 2.48, 0.42), (2.60, 2.90, 0.42)):
            anello(PI, rett(*[q + e * 0.05 for q, e in zip(tra(s, a, b), (1, -1))], 0.38, 1.07), rett(*tra(s, a, b), 0.33, 1.12), [(0, d - 0.01), (0, d + 0.012), (1, d + 0.022), (1, d - 0.01)])
        for z in (0.55, 0.88):
            posa(SC, D["palmetta"], s * 1.53, z, 0.60, 0.95)
        # nicchia con la conchiglia
        prima = volto(c, 0.05, 0.0)
        caa.nicchia(0.0, 0.425, 1.50, 3.08, 0.32, 9)
        lontana(NI, tutto_sesto(0.0, 0.45, 1.47, 3.08, 6), -0.22, -0.15, False)
        anello(CO, tutto_sesto(0.0, 0.425, 1.50, 3.08, 16), tutto_sesto(0.0, 0.47, 1.50, 3.08, 16), [(0, 0.0), (0, 0.03), (1, 0.03), (1, 0.0)])
        kit.frame[:] = prima
        box(CO, *tra(s, 1.74, 2.58), 3.60, 3.68, 0.03, 0.10)
        box(CO, *tra(s, 1.72, 2.60), 1.44, 1.52, 0.03, 0.12)
        # cartella con la scritta spezzata: N GLOVIS DEI ... GLOVIS SOLI DEO
        ov = [(c + 0.36 * math.cos(t), 3.98 + 0.20 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))]
        prisma(PI, ov, 0.03, 0.105)
        for e in LAT:
            for zz in (3.80, 4.16):
                chiocciola(SC, c + e * 0.37, zz, 0.070, 0.04, 0.115, e, 1.3, 0.42)
        for t, z in zip(("NGLOVIS", "DEI") if s < 0 else ("GLOVIS", "SOLI DEO"), (4.04, 3.91)):
            w = 0.036 * len(t)
            kit.inscription(t, c - w, c + w, z, 0.095, 0.108, LT, 3)
        # lesena esterna con la candelabra
        g = lato(s, [(2.61, 0.0), (2.61, 0.13), (2.93, 0.13), (2.93, 0.0)])
        corsa(PI, g, [(0.05, 1.46), (0.05, 1.54), (0.02, 1.60), (0.0, 1.64), (0.0, 3.80)], -0.03)
        for z in (1.92, 2.36, 2.80, 3.24):
            posa(SC, D["palmetta"], s * 2.77, z, 0.13, 1.05)
        capitello_piatto(D, s * 2.77, 0.16, 0.13, 3.76, 4.21)
        # colonna scanalata su una lesena, col capitello corinzio
        x, d = s * 1.56, 0.235
        box(PI, *tra(s, 1.35, 1.77), 1.46, 4.21, 0.0, 0.10)
        lathe(PI, x, d, 1.46, [(0.0, 0.215), (0.07, 0.215), (0.09, 0.19), (0.12, 0.205), (0.16, 0.175), (0.19, 0.170)], seg=16)
        caa.baccellato(PI, x, d, [(1.64, 0.170, 0.10), (2.6, 0.170, 0.10), (3.74, 0.148, 0.10)], 14, 3)
        lathe(PI, x, d, 3.72, [(0.0, 0.15), (0.02, 0.172), (0.05, 0.172), (0.07, 0.15)], seg=16)
        posa(SC, D["capitello"], x, 3.78, d, 0.58, 1, kz=0.60)
        scultura.abaco(CO, x, d, 4.13, 4.21, 0.245, 0.18)
        lontano_tornito(PI, x, d, [(1.5, 0.19), (3.8, 0.16), (4.0, 0.19), (4.2, 0.26)], 6)
    # trabeazione: architrave, fregio a girali, dentelli, cornice coi risalti sopra le colonne
    g = caa.specchio([p for p in PT])
    corsa(CO, g, [(0.0, 4.20), (0.015, 4.21), (0.015, 4.30), (0.035, 4.31), (0.035, 4.39), (0.06, 4.41), (0.06, 4.45), (0.0, 4.47)], -0.12)
    corsa(PI, g, [(0.0, 4.44), (0.0, 4.80)], -0.12)
    for k in range(6):
        posa(SC, D["girale"], -1.10 + 0.44 * k, 4.62, 0.05, 0.95, 1 if k < 3 else -1)
    for s in LAT:
        for x, m in ((1.98, 1), (2.36, -1)):
            posa(SC, D["girale"], s * x, 4.62, 0.07, 0.72, s * m)
        posa(SC, D["rosa"], s * 1.56, 4.62, 0.40, 1.0)
        posa(SC, D["rosa"], s * 2.77, 4.62, 0.14, 0.95)
    for x0, x1, d in ((-1.30, 1.30, 0.05), *[(*tra(s, a, b), d) for s in LAT for a, b, d in ((1.35, 1.77, 0.40), (1.83, 2.56, 0.07), (2.62, 2.93, 0.14))]):
        dentelli(SC, x0, x1, 4.80, 4.88, d - 0.03, d + 0.075, 0.095)
    corsa(CO, g, [(0.0, 4.77), (0.03, 4.78), (0.03, 4.885), (0.09, 4.895), (0.12, 4.93), (0.21, 4.945), (0.215, 5.005), (0.245, 5.03), (0.265, 5.07), (0.27, 5.11), (0.0, 5.13)], -0.12)
    corsa(LI, g, [(0.255, 5.10), (0.26, 5.12), (0.10, 5.155), (0.0, 5.165)], -0.15)
    # secondo ordine: base con la scritta, due lesene, l'occhio dai bordi smerlati
    c, r, R = 6.33, 0.69, 0.92
    solido(PI, rett(-1.40, 1.40, 5.10, 7.66), [(tondo(0.0, c, r, 28), None)], -0.62, 0.05)
    box(BU, -0.8, 0.8, 5.55, 7.10, -0.55, -0.40)
    for q in (-0.21, 0.21):
        tube(FE, (q, 5.72, -0.38), (q, 6.92, -0.38), 0.013, seg=4)
        tube(FE, (-0.62, c + q, -0.38), (0.62, c + q, -0.38), 0.013, seg=4)
    lontana(BU, tondo(0.0, c, r + 0.02, 12), -0.1, -0.05, False)
    tornito(CO, 0.0, c, [(r - 0.02, -0.40), (r - 0.02, -0.02), (r + 0.03, 0.04), (r + 0.05, 0.10), (r + 0.09, 0.115), (r + 0.12, 0.085), (R - 0.06, 0.10), (R - 0.02, 0.135), (R + 0.03, 0.125), (R + 0.04, 0.0)], 36)
    for k in range(20):                                    # smerli che entrano nel vano e ghirlanda di foglie in giro
        a = 2 * math.pi * k / 20
        lathe_piano(CO, (r - 0.005) * math.cos(a), c + (r - 0.005) * math.sin(a), 0.078, -0.06, 0.055, 7)
        for g, q, z in ((0.0, 0.115, 0.17), (math.pi / 20, 0.150, 0.13)):
            posa(SC, D["foglina"], (r + q - 0.06) * math.cos(a + g), c + (r + q - 0.06) * math.sin(a + g), 0.082, 0.21, 1, kz=z, giro=a + g - math.pi / 2)
    corsa(PI, [(-1.72, -0.05), (-1.72, 0.12), (1.72, 0.12), (1.72, -0.05)], [(0.04, 5.10), (0.04, 5.19), (0.0, 5.22), (0.0, 5.43), (0.03, 5.45), (0.045, 5.49), (0.0, 5.52)], -0.10)
    kit.inscription("STIPENDIAROM PECCATI C.6", -0.80, 0.80, 5.33, 0.10, 0.123, LT, 3)
    for s in LAT:
        g = lato(s, [(1.38, 0.03), (1.38, 0.17), (1.67, 0.17), (1.67, -0.05)])
        corsa(PI, g, [(0.045, 5.48), (0.045, 5.55), (0.015, 5.62), (0.0, 5.66), (0.0, 7.30)], -0.03)
        for z in (5.94, 6.36, 6.78):
            posa(SC, D["palmetta"], s * 1.525, z, 0.17, 1.0)
            posa(SC, D["palmetta"], s * 1.215, z + 0.02, 0.05, 0.92)
        capitello_piatto(D, s * 1.525, 0.145, 0.17, 7.27, 7.62)
        for zz, e in ((5.62, -1), (7.02, 1)):              # foglie negli angoli attorno all'occhio
            posa(SC, D["foglia"], s * 0.92, zz, 0.05, 0.20, 1, kz=0.20, giro=-s * e * 0.8 + (math.pi if e < 0 else 0))
        # volute che scendono sulla cornice
        S = lambda *p: [(s * x, z) for x, z in p]
        l = curva(S((1.70, 6.62), (1.76, 6.42), (1.90, 6.18), (2.14, 6.00), (2.36, 5.88), (2.47, 5.66), (2.62, 5.42), (2.88, 5.28)), 3)
        prisma(PI, S((1.66, 5.12), (2.92, 5.12)) + l[::-1] + S((1.66, 6.62)), -0.05, 0.05)
        nastro(CO, l, 0.085, -0.05, 0.155)
        chiocciola(CO, s * 1.93, 6.45, 0.155, -0.03, 0.16, s, 1.7, 0.36)
        chiocciola(CO, s * 1.83, 6.76, 0.105, -0.03, 0.14, -s, 1.4, 0.40)
        chiocciola(CO, s * 2.94, 5.33, 0.165, -0.05, 0.17, s, 1.7, 0.36)
        posa(SC, D["stemma"], s * 2.02, 5.57, 0.05, 0.80)
        balla(SC, s * 1.55, 5.33, 0.17, 0.085, 8)
        lontana(PI, [(s * 2.02 + a, 5.57 + b) for a, b in ((-0.24, -0.34), (0.24, -0.34), (0.28, 0.1), (0.12, 0.38), (-0.12, 0.38), (-0.28, 0.1))], 0.04, 0.13)
        # frontone spezzato
        sagoma(CO, S((1.94, 7.90), (0.50, 8.76)) if s < 0 else S((0.50, 8.76), (1.94, 7.90)), [(-0.12, 0.10), (-0.10, 0.22), (-0.03, 0.25), (-0.01, 0.40), (0.06, 0.42), (0.10, 0.50), (0.12, 0.0)], 0.0, -0.05)
        prisma(PI, S((0.50, 7.88), (1.88, 7.88), (0.50, 8.70)), -0.05, 0.12)
        sagoma(LI, S((1.94, 7.90), (0.50, 8.76)) if s < 0 else S((0.50, 8.76), (1.94, 7.90)), [(0.11, 0.48), (0.135, 0.49), (0.15, 0.0)], 0.0, -0.05)
    g = caa.specchio([(1.36, 0.05), (1.36, 0.19), (1.70, 0.19), (1.70, -0.05)])
    corsa(CO, g, [(0.0, 7.60), (0.02, 7.61), (0.03, 7.66), (0.07, 7.70), (0.09, 7.73), (0.22, 7.745), (0.225, 7.81), (0.255, 7.84), (0.28, 7.89), (0.0, 7.91)], -0.10)
    dentelli(SC, -1.32, 1.32, 7.655, 7.715, 0.04, 0.115, 0.11)
    for z, o in ((7.18, 0.030), (7.26, 0.050), (7.34, 0.075)):
        box(CO, -1.36, 1.36, z, z + 0.075, 0.03, 0.05 + o)
    posa(SC, D["stemma"], 0.0, 7.45, 0.09, 0.34)
    # la Madonna della Neve sul suo dado, nel vuoto del frontone
    box(PI, -0.30, 0.30, 7.88, 8.22, -0.05, 0.36)
    posa(SC, D["madonna"], 0.0, 8.19, 0.17, 1.06)
    lontano_tornito(SC, 0.0, 0.16, [(8.2, 0.26), (9.0, 0.24), (9.5, 0.27), (9.75, 0.14), (9.95, 0.08)], 6)


LEONI = ((-3.52, 0.66), (3.70, 0.66))


def leoni(D):
    for x, d in LEONI:
        with girato(x, d, 0.0):
            rozzo = [(-0.50, -0.62), (-0.46, 0.46), (0.02, 0.51), (0.48, 0.44), (0.51, -0.62)]
            corsa(LN, rozzo, [(0.05, -0.3), (0.06, 0.08), (0.02, 0.20), (0.0, 0.40), (-0.05, 0.50), (-0.12, 0.55)], -0.34)
            lastra(LN, scultura.scosta(rozzo, -0.12), 0.3, 0.55)
            box(LN, -0.35, 0.35, 0.52, 0.64, -0.60, 0.34)
            posa(LN, D["leone"], 0.0, 0.62, -0.06, 0.92, 1 if x < 0 else -1)
            lontano_tornito(LN, 0.0, -0.05, [(0.55, 0.40), (1.1, 0.28), (1.5, 0.22), (1.68, 0.08)], 5)


VASI = ((-8.6, 8.7), (-4.6, 8.7), (4.5, 8.8), (9.9, 8.4), (8.9, 3.9))


def vasi(D):
    for k, (x, d) in enumerate(VASI):
        lathe(GN, x, d, -0.05, [(0.0, 0.42), (0.10, 0.44), (0.42, 0.56), (0.50, 0.60), (0.56, 0.60), (0.56, 0.52), (0.50, 0.50)], seg=14)
        with girato(x, d, 1.3 * k):
            posa(ER, D["cespuglio"], 0.0, 0.42, 0.0, 1.05 + 0.10 * (k % 2))


# ---- navata alta -----------------------------------------------------------------------------------------------------------------------------
def ogiva(c, w, z0, zi, zt, n=7):
    """vano a punta: mezza larghezza, piede, imposta, colmo."""
    h = zt - zi
    r = (w * w + h * h) / (2 * w)
    a = math.asin(min(1.0, h / r))
    su = [(c + w - r + r * math.cos(a * k / n), zi + r * math.sin(a * k / n)) for k in range(n + 1)]
    return [(c - w, z0), (c + w, z0)] + su + [(2 * c - x, z) for x, z in su[-2::-1]]


def trifoglio(c, w, z0, zi, zt):
    """vano con due lobi tondi ai lati e la punta in mezzo."""
    r = w * 0.52
    lob = [(c + w - r + r * math.cos(a), zi + r * math.sin(a)) for a in (math.radians(g) for g in (-35, -10, 15, 40, 65, 95))]
    zn = lob[-1][1]
    su = [(c + 0.60 * w, zn + 0.05), (c + 0.62 * w, zn + 0.40 * (zt - zn)), (c + 0.42 * w, zn + 0.74 * (zt - zn)), (c, zt)]
    d = [(c + w * 0.93, z0), (c + w * 0.93, zi - r * 0.62)] + lob + su
    return [(2 * c - d[0][0], z0)] + d + [(2 * c - x, z) for x, z in d[-2:0:-1]]


def finestra_navata(c, w, z0, zi, zt, f):
    """finestra a punta sul fondo della nicchia: grata a quadretti e fiorellino in cima."""
    o = trifoglio(c, w, z0, zi, zt)
    prisma(BU, o, f - 0.02, f + 0.008)
    for k in range(1, 4):
        x = c - w + 2 * w * k / 4
        tube(FE, (x, z0, f + 0.03), (x, zi + (zt - zi) * (0.48 if k != 2 else 0.97), f + 0.03), 0.016, seg=4)
    for z in np.arange(z0 + 0.36, zt - 0.25, 0.36):
        q = w * (0.92 if z < zi + 0.3 else 0.55)
        tube(FE, (c - q, z, f + 0.03), (c + q, z, f + 0.03), 0.016, seg=4)
    anello(IN, o, trifoglio(c, w + 0.075, z0 - 0.075, zi, zt + 0.10), [(0, f - 0.05), (0, f + 0.075), (1, f + 0.075), (1, f - 0.05)])
    posa(SC, _D["rosa"], c, zt + 0.17, f + 0.02, 0.95)


def fianco(s):
    """muro alto della navata visto da fuori (x già girata dalla parte di chi guarda), filo a d = 0."""
    cs = [s * c for c in CONTR]
    fori, bays = [], []
    for a, b in zip(sorted(cs), sorted(cs)[1:]):
        c = (a + b) / 2
        fori.append((caa.seg(1.05, 9.25, 13.92, 14.32, 10, c), -0.42))
        bays.append(c)
    cm = s * -15.05
    mezza = [(cm - 1.13, 11.15), (cm + 1.13, 11.15), (cm + 1.13, 12.65)] + [(cm + 1.13 * math.cos(math.pi * k / 12), 12.65 + 1.25 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(cm - 1.13, 12.65)]
    fori.append((mezza, -0.42))
    x0, x1 = tra(s, XB, XW)
    solido(IN, rett(x0, x1, 8.3, ZG - 0.05), fori, -0.70, 0.0)
    for c in bays:
        finestra_navata(c, 0.80, 11.55, 12.62, 13.50, -0.42)
    vetro = tutto_sesto(cm, 0.86, 11.35, 12.55, 12)
    prisma(BU, vetro, -0.44, -0.410)
    anello(IN, vetro, tutto_sesto(cm, 0.95, 11.26, 12.55, 12), [(0, -0.45), (0, -0.35), (1, -0.35), (1, -0.45)])
    for k in range(-2, 3):
        tube(FE, (cm + 0.29 * k, 11.35, -0.385), (cm + 0.29 * k, 12.55 + math.sqrt(0.74 - (0.29 * k) ** 2), -0.385), 0.015, seg=4)
    # contrafforti: pietra chiazzata, la testa scavata che risale al muro e il ricciolo davanti
    for c in cs:
        testa = [(0.73 * (1 - t) ** 1.7, 14.08 + 0.76 * t ** 1.25) for t in (k / 6 for k in range(7))]
        cto.prisma_lato(GR, c - 0.53, c + 0.53, [(-0.1, 8.7), (0.73, 8.7)] + testa + [(-0.1, 14.84)])
        tube(GR, (c - 0.55, 14.02, 0.72), (c + 0.55, 14.02, 0.72), 0.135, seg=9)
        cto.prisma_lato(GR, c - 0.58, c + 0.58, [(0.0, 8.8), (0.80, 8.8), (0.80, 9.12), (0.73, 9.25), (0.0, 9.25)])
    # cornice sotto la gronda e testate dei coppi
    corsa(CO, [(x0, 0.0), (x1, 0.0)], [(0.0, 14.70), (0.04, 14.72), (0.05, 14.80), (0.15, 14.90), (0.24, 14.96), (0.25, 15.06), (0.30, 15.10), (0.31, 15.18), (0.0, 15.20)], -0.30)
    file_di(lambda x, w: tube(CP, (x, 15.36, 0.0), (x, 15.235, 0.41), 0.085, 0.092, seg=6), x0, x1, 0.26)


def navata():
    with girato(0.0, DN, 0.0):
        fianco(1)
    with girato(0.0, DS, math.pi):
        fianco(-1)
    box(IN, XB, XE - 0.1, -0.35, 8.4, DS, DN)
    # tetto a coppi
    m, e = (DN + DS) / 2, 0.36
    for a, b in ((DN + e, 1), (DS - e, -1)):
        v = [kit.P(x, z, d) for x in (XB + 0.1, XW + 0.05) for d, z in ((a, ZG + 0.18), (m, ZC + 0.10), (m, ZC - 0.15), (a, ZG + 0.02))]
        f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0], [4, 5, 6, 7]]
        kit.add(CP, v, f if b < 0 else [q[::-1] for q in f])
    tube(CP, (XB, ZC + 0.10, m), (XW + 0.05, ZC + 0.10, m), 0.13, seg=7)
    # muro in fondo, coi conci in vista: più alto delle gronde, il timpano dietro
    solido(CM, [(DS - 0.45, 14.4), (DN + 0.70, 14.4), (DN + 0.70, 16.72), (DS - 0.45, 16.72)], [], -0.30, 0.30, lambda x, z, d: kit.P(XB + 0.05 + d, z, x))
    solido(IN, [(DS + 0.3, 16.5), (DN - 0.3, 16.5), (m, ZC + 0.05)], [], -0.15, 0.15, lambda x, z, d: kit.P(XB + 0.05 + d, z, x))
    box(LI, XB - 0.28, XB + 0.38, 16.70, 16.80, DS - 0.48, DN + 0.73)


def abside():
    pl = [(-25.0, -5.80), (XB + 0.2, -5.80), (XB + 0.2, -17.30), (-25.0, -17.30), (-29.2, -11.55)]
    lastra(IN, pl, -0.35, 15.0)
    anello_pianta(CO, pl, [(0.0, 14.55), (0.05, 14.58), (0.07, 14.68), (0.20, 14.80), (0.22, 14.92), (0.30, 14.97), (0.31, 15.05), (0.0, 15.08)], -0.3)
    anello_pianta(IN, pl, [(-0.05, 15.0), (-0.05, 15.80), (-0.30, 15.80)], -0.35)
    anello_pianta(LI, pl, [(0.0, 15.78), (0.0, 15.86), (-0.35, 15.88)], -0.36)
    lastra(TE, scultura.scosta(pl + pl[:1], -0.25)[:-1], 15.0, 15.30)
    anello_pianta(AN, pl, [(0.02, -0.35), (0.02, 0.5), (0.0, 0.52)], -0.1)
    # lesene agli spigoli e una finestra ad arco sui due lati di fondo
    for p, q in ((pl[3], pl[4]), (pl[4], pl[0]), (pl[0], pl[1]), (pl[2], pl[3])):
        w, base = scultura.su_faccia(p, q)
        for x0, x1 in ((-w + 0.02, -w + 0.62), (w - 0.62, w - 0.02)):
            box(IN, x0, x1, -0.35, 14.6, -0.1, 0.10)
        if w > 3.2 and p[0] < XB - 1 and q[0] < XB - 1:
            c = tutto_sesto(0.0, 0.70, 8.6, 11.4, 12)
            anello(CO, c, tutto_sesto(0.0, 0.95, 8.35, 11.4, 12), [(0, -0.05), (0, 0.06), (0.4, 0.11), (1, 0.11), (1, -0.05)])
            prisma(BU, c, -0.02, 0.02)
            for k in (-1, 0, 1):
                tube(FE, (0.35 * k, 8.6, 0.04), (0.35 * k, 12.0, 0.04), 0.015, seg=4)
        kit.frame[:] = base
    box(IN, -26.4, XB, -0.35, 8.0, -5.9, -3.8)              # passaggio coperto fra abside e campanile
    box(TE, -26.4, XB, 7.9, 8.12, -5.85, -3.9)


# ---- corpo basso ai piedi del campanile ----------------------------------------------------------------------------------------------------------
def corpo_basso():
    solido(IN, rett(XB, XE, -0.35, ZP - 0.10), [(tutto_sesto(-14.88, 0.575, 6.0, 8.90, 12), CORPO - 0.30)], CORPO - 0.7, CORPO)
    box(CO, -15.50, -14.26, 5.92, 6.02, CORPO - 0.3, CORPO + 0.05)
    prima = volto(XE, 0.0, math.pi / 2)                    # faccia verso la porta dei leoni: u = -d
    solido(IN, rett(-CORPO + 0.70, 0.6, -0.35, ZP - 0.10), [(caa.seg(0.90, 5.42, 8.75, 9.30, 10, -1.80), None)], -0.55, 0.0)
    box(BU, -2.8, -0.8, 5.3, 9.4, -0.62, -0.50)
    for k in range(-2, 3):
        tube(FE, (-1.80 + 0.30 * k, 5.4, -0.46), (-1.80 + 0.30 * k, 9.25, -0.46), 0.016, seg=4)
    for z in (6.2, 7.0, 7.8, 8.6):
        tube(FE, (-2.7, z, -0.46), (-0.9, z, -0.46), 0.016, seg=4)
    box(CO, -2.80, -0.80, 5.30, 5.42, -0.5, 0.05)
    lontana(BU, caa.seg(0.90, 5.42, 8.75, 9.30, 3, -1.80), -0.05, 0.005, False)
    kit.frame[:] = prima
    box(TE, XB + 0.05, XE - 0.4, 9.9, ZP - 0.25, DN - 0.05, CORPO - 0.45)
    box(IN, XB + 0.1, XE - 0.62, -0.3, 10.0, DN - 0.05, CORPO - 0.72)
    for x0, x1, d0, d1 in ((XE - 0.40, XE, -0.9, 0.0), (XE - 0.40, XE, DN, -0.9)):
        box(IN, x0, x1, 8.8, ZP - 0.10, d0, d1)
    g = [(XB - 0.02, CORPO), (XE, CORPO), (XE, DN + 0.02)]
    corsa(CO, g, [(0.0, 10.28), (0.04, 10.30), (0.06, 10.40), (0.16, 10.50), (0.24, 10.54), (0.25, 10.63), (0.30, 10.66), (0.31, 10.74), (0.0, 10.78)], -0.40)
    corsa(LI, g, [(0.29, 10.735), (0.30, 10.76), (0.08, 10.82), (-0.40, 10.85)], -0.42)
    corsa(AN, [(XB, CORPO), (XE, CORPO), (XE, 0.0)], [(0.022, -0.35), (0.022, 0.42), (0.0, 0.44)], -0.1)
    pluviale(-10.72, CORPO, 0.0, 10.3)
    # il dado con la palla dorata sullo spigolo
    box(CO, XE - 0.42, XE + 0.16, 10.80, 11.02, -1.10, -0.52)
    lathe(CO, XE - 0.13, -0.81, 11.0, [(0.0, 0.17), (0.07, 0.10), (0.12, 0.11)], seg=8)
    lathe(LI, XE - 0.13, -0.81, 11.10, [(0.0, 0.10), (0.08, 0.20), (0.18, 0.235), (0.28, 0.19), (0.36, 0.08), (0.44, 0.02)], seg=10)


def pluviale(x, d, z0, z1):
    tube(FE, (x, z0, d + 0.10), (x, z1, d + 0.10), 0.055, seg=7)
    for z in np.arange(z0 + 1.2, z1, 2.4):
        box(FE, x - 0.075, x + 0.075, z, z + 0.045, d, d + 0.165)


# ---- campanile -------------------------------------------------------------------------------------------------------------------------------
def quattro(linea):
    """giro intero della torre dalla sola linea di un lato [(x, d)], da sinistra a destra (l'ultimo punto lo mette il lato dopo)."""
    out, l = [], linea
    for _ in range(4):
        out += l
        l = [(d, -x) for x, d in l]
    return [(TX + x, TD + d) for x, d in out]


def quadro(h):
    return quattro([(-h, h)])


def intagliato(h, c, r):
    """quadrato di mezzo lato h col mezzo di ogni lato (largo 2c) rientrato di r."""
    return quattro([(-h, h), (-c, h), (-c, h - r), (c, h - r), (c, h)])


def risaltato(h, cs, w, r):
    return quattro([(-h, h)] + [p for c in cs for p in ((c - w, h), (c - w, h + r), (c + w, h + r), (c + w, h))])


COL = (-3.05, -1.25, 1.25, 3.05)                           # colonne di ogni lato della cella


def archetti(h):
    """archetti pensili a punta sulle mensole, un giro intero."""
    n, sp = 7, 0.30
    w = 2 * (h + sp) / n
    a = w / 2 - 0.10
    for k in range(n):
        c = -(h + sp) + w * (k + 0.5)
        su = ogiva(c, a, 13.80, 13.80, 14.52, 5)[1:]
        prisma(CG, [(c - w / 2, 13.80)] + su[::-1] + [(c + w / 2, 13.80), (c + w / 2, 14.72), (c - w / 2, 14.72)], h - 0.05, h + sp)
        sagoma(CG, su[1:][::-1] if su[1][0] > c else su[1:], [(0.0, 0.0), (0.0, 0.04), (0.07, 0.04), (0.07, 0.0)], h + sp, -0.02)
    for k in range(n + 1):
        c = max(-(h + 0.10), min(h + 0.10, -(h + sp) + w * k))
        for z0, z1, d, m in ((13.62, 13.82, sp + 0.02, 0.13), (13.42, 13.63, 0.20, 0.11), (13.20, 13.43, 0.10, 0.09)):
            box(CG, c - m, c + m, z0, z1, h - 0.05, h + d)


def colonna_cella(D, x, d):
    """semicolonna: base, fusto grosso fino all'anello, fusto più sottile, capitello."""
    lathe(CG, x, d, 22.74, [(0.0, 0.44), (0.10, 0.46), (0.17, 0.43), (0.21, 0.36), (0.28, 0.39), (0.34, 0.37), (0.38, 0.325)], seg=14)
    lathe(CG, x, d, 23.10, [(0.0, 0.322), (1.35, 0.318)], seg=14)
    lathe(CG, x, d, 24.42, [(0.0, 0.32), (0.05, 0.38), (0.11, 0.40), (0.14, 0.45), (0.25, 0.46), (0.31, 0.42), (0.36, 0.44), (0.42, 0.42), (0.48, 0.30)], seg=14)
    for k in range(9):
        a = math.pi * (k - 4) / 9
        balla(DE, x + 0.41 * math.sin(a), 24.50, d + 0.41 * math.cos(a), 0.050, 5)
    lathe(CG, x, d, 24.86, [(0.0, 0.300), (2.0, 0.297), (4.12, 0.262)], seg=14)
    lathe(CG, x, d, 28.94, [(0.0, 0.265), (0.04, 0.315), (0.09, 0.315), (0.12, 0.27)], seg=14)
    posa(SG, D["capitello"], x, 29.05, d, 0.98, 1, kz=1.48)
    scultura.abaco(CG, x, d, 29.92, 30.06, 0.43, 0.16)
    lontano_tornito(CG, x, d, [(29.0, 0.27), (29.5, 0.34), (30.0, 0.46)], 6)


def campanile(D):
    h = 4.20
    lastra(CM, quadro(h), -0.35, 14.8)
    anello_pianta(AN, quadro(h), [(0.022, -0.35), (0.022, 0.42), (0.0, 0.44)], -0.1)
    for k in range(4):
        with girato(TX, TD, k * math.pi / 2):
            archetti(h)
    # riquadro inciso sul fronte, con lo stemma
    with girato(TX, TD + h, 0.0):
        anello(CG, rett(-1.95, 2.60, 2.78, 7.57), rett(-2.10, 2.75, 2.63, 7.72), [(0, -0.02), (0, 0.05), (0.3, 0.09), (0.8, 0.08), (1, 0.04), (1, -0.02)])
        box(LA, -0.28, 0.62, 4.98, 6.12, -0.02, 0.05)
        posa(SG, D["stemma"], 0.17, 5.56, 0.04, 1.10)
    q = quadro(h)
    anello_pianta(CG, q, [(0.27, 14.66), (0.32, 14.68), (0.34, 14.76), (0.41, 14.80), (0.42, 14.88), (0.0, 14.92)], -0.4)
    anello_pianta(LI, q, [(0.40, 14.87), (0.41, 14.90), (0.15, 14.99), (-0.02, 15.06)], -0.3)
    # tratto liscio a conci, cordone, cornicione a gola coi dentelli in cima
    lastra(CM, q, 14.8, 18.5)
    anello_pianta(CG, q, [(0.0, 17.33), (0.09, 17.36), (0.14, 17.44), (0.14, 17.51), (0.09, 17.58), (0.0, 17.60)], -0.2)
    anello_pianta(CG, q, [(0.0, 17.66), (0.05, 17.68), (0.05, 17.78), (0.10, 17.80), (0.10, 17.95), (0.16, 18.06), (0.27, 18.16), (0.34, 18.20), (0.35, 18.30), (0.40, 18.33), (0.40, 18.46), (0.0, 18.47)], -0.4)
    anello_pianta(LI, q, [(0.52, 18.58), (0.53, 18.62), (0.20, 18.72), (-0.30, 18.80)], -0.4)
    anello_pianta(CG, q, [(0.44, 18.45), (0.44, 18.58), (-0.1, 18.59)], -0.4)
    # piedistalli, col mezzo rientrato e l'occhio
    c0 = 0.66
    pp = intagliato(4.02, c0, 0.36)
    lastra(CM, pp, 18.5, 22.1)
    anello_pianta(CG, pp, [(0.10, 18.62), (0.10, 19.20), (0.06, 19.28), (0.03, 19.42), (0.0, 19.46)], -0.2)
    anello_pianta(LI, pp, [(0.11, 19.18), (0.10, 19.215), (0.05, 19.30), (0.02, 19.33)], -0.1)
    anello_pianta(CG, pp, [(0.0, 21.62), (0.03, 21.64), (0.03, 21.72), (0.07, 21.76), (0.08, 21.84), (0.0, 21.86)], -0.2)
    anello_pianta(CG, pp, [(0.0, 21.98), (0.05, 22.0), (0.09, 22.10), (0.20, 22.17), (0.22, 22.27), (0.28, 22.31), (0.29, 22.39), (0.0, 22.41)], -0.35)
    anello_pianta(LI, pp, [(0.27, 22.385), (0.28, 22.41), (0.05, 22.47), (-0.30, 22.50)], -0.35)
    ped = intagliato(4.12, 0.72, 0.45)
    lastra(CG, ped, 22.36, 22.74)
    # cella: muri forati, colonne, conchiglie, dischi
    for k in range(4):
        with girato(TX, TD, k * math.pi / 2):
            for s in LAT:
                x0, x1 = tra(s, 0.98, 3.72)
                est, inn = rett(x0, x1, 19.72, 21.36), rett(x0 + 0.17, x1 - 0.17, 19.89, 21.19)
                anello(CG, inn, est, [(0, 3.97), (0, 4.05), (0.35, 4.075), (0.8, 4.06), (1, 4.04), (1, 3.97)])
                for z in (19.96, 21.12):
                    dentelli(DE, x0 + 0.2, x1 - 0.2, z - 0.05, z + 0.05, 4.0, 4.05, 0.20)
                for x in (x0 + 0.24, x1 - 0.24):
                    for i in range(6):
                        box(DE, x - 0.05, x + 0.05, 20.10 + 0.17 * i, 20.20 + 0.17 * i, 4.0, 4.05)
            f = 4.02 - 0.36
            dentelli(DE, -c0 + 0.02, c0 - 0.02, 20.90, 21.0, f, f + 0.06, 0.11)
            for s in LAT:
                for i in range(12):
                    box(DE, *tra(s, c0 - 0.11, c0 - 0.03), 19.62 + 0.105 * i, 19.68 + 0.105 * i, f, f + 0.05)
            prisma(BU, tondo(0.0, 20.14, 0.42, 20), f - 0.02, f + 0.012)
            tornito(CG, 0.0, 20.14, [(0.41, f - 0.02), (0.41, f + 0.05), (0.45, f + 0.09), (0.50, f + 0.09), (0.55, f + 0.05), (0.55, f - 0.02)], 20)
            for i in range(20):
                a = 2 * math.pi * i / 20
                balla(DE, 0.505 * math.cos(a), 20.14 + 0.505 * math.sin(a), f + 0.08, 0.045, 5)
            dentelli(DE, -h - 0.40, h + 0.40, 18.47, 18.585, h + 0.38, h + 0.525, 0.20, 0.52)
            dentelli(DE, 0.70, 4.05, 21.86, 21.97, 3.98, 4.085, 0.16)
            dentelli(DE, -4.05, -0.70, 21.86, 21.97, 3.98, 4.085, 0.16)
            cella_lato(D)
    lastra(CG, quadro(TC - 0.4), 24.3, 24.9)
    lastra(BU, quadro(TC - 0.4), 30.0, 30.2)
    for z, ho in ((24.30, 0.05), (24.38, 0.08)):
        anello_pianta(CG, quadro(TC), [(0.0, z - 0.02), (ho, z), (ho, z + 0.07), (0.0, z + 0.09)], -0.1)
    # trabeazione coi risalti sopra le colonne
    r1 = risaltato(TC + 0.06, COL, 0.36, 0.32)
    anello_pianta(CG, r1, [(0.0, 30.04), (0.0, 30.17), (0.03, 30.19), (0.03, 30.30), (0.06, 30.33), (0.08, 30.41), (0.10, 30.42), (0.10, 30.47), (0.0, 30.49)], -0.35)
    lastra(CM, risaltato(TC, COL, 0.33, 0.30), 30.05, 31.20)
    anello_pianta(CG, r1, [(0.0, 31.02), (0.04, 31.04), (0.05, 31.10), (0.10, 31.13), (0.10, 31.19), (0.0, 31.21)], -0.35)
    c = quadro(TC)
    anello_pianta(CG, c, [(0.30, 31.18), (0.34, 31.20), (0.34, 31.36), (0.42, 31.40), (0.46, 31.52), (0.50, 31.54), (0.50, 31.72), (0.0, 31.73)], -0.4)
    anello_pianta(CG, c, [(0.0, 31.70), (0.58, 31.72), (0.60, 31.80), (0.72, 31.90), (0.74, 32.00), (0.80, 32.03), (0.81, 32.12), (0.0, 32.14)], -0.4)
    anello_pianta(LI, c, [(0.79, 32.11), (0.80, 32.145), (0.55, 32.28), (0.10, 32.42), (-0.6, 32.48)], -0.6)
    lastra(CG, quadro(TC + 0.05), 31.1, 32.36)
    for k in range(4):
        with girato(TX, TD, k * math.pi / 2):
            for z, d0, p in ((31.21, 0.34, 0.17), (31.55, 0.50, 0.20)):
                dentelli(DE, -TC - d0, TC + d0, z, z + 0.14, TC + d0 - 0.05, TC + d0 + 0.075, p)
            for x in COL:                                  # rilievo sul risalto e pilastrino smozzicato in cima
                posa(SG, D["palmetta"], x, 30.76, TC + 0.30, 1.35)
    attico()


def cella_lato(D):
    zi, r = 28.35, 0.71
    vano = tutto_sesto(0.0, r, 24.95, zi, 12)
    solido(CM, rett(-TC + 0.07, TC - 0.07, 22.4, 30.1), [(vano, None)], TC - 0.55, TC - 0.07)
    w = TC - 0.07
    box(CG, -0.86, 0.86, 22.6, 24.86, w - 0.1, w + 0.06)
    box(CM, -0.55, 0.55, 23.15, 24.0, w, w + 0.10)
    box(CG, -0.80, 0.80, 24.80, 24.97, w - 0.45, w + 0.12)
    for s in LAT:
        box(CG, *tra(s, r, r + 0.17), 24.95, zi - 0.13, w - 0.1, w + 0.05)
        box(CG, *tra(s, r - 0.03, r + 0.24), zi - 0.14, zi, w - 0.4, w + 0.09)
    a = tutto_sesto(0.0, r, zi, zi, 14)[2:]
    sagoma(CG, a[::-1], [(0.0, 0.05), (0.06, 0.05), (0.07, 0.10), (0.16, 0.12), (0.20, 0.17), (0.28, 0.18), (0.28, 0.0)], w, -0.3)
    for i in range(13):
        t = math.pi * (i + 0.5) / 13
        balla(DE, (r + 0.115) * math.cos(t), zi + (r + 0.115) * math.sin(t), w + 0.12, 0.048, 5)
    for x in COL:
        colonna_cella(D, x, TC + 0.03)
    for s in LAT:
        c = s * 2.15
        lathe_piano(CG, c, 28.28, 0.47, w - 0.02, w + 0.075, 20)
        lathe_piano(CM, c, 28.28, 0.37, w + 0.05, w + 0.095, 18)
        posa(SG, D["rosa"], c, 28.28, w + 0.085, 2.0)
        for i in range(18):
            t = 2 * math.pi * i / 18
            balla(DE, c + 0.42 * math.cos(t), 28.28 + 0.42 * math.sin(t), w + 0.08, 0.045, 5)
        box(CG, c - 0.56, c + 0.56, 27.44, 27.55, w - 0.02, w + 0.13)
        g = [(c + 0.45 * math.cos(math.pi * i / 12), 27.46 - 0.55 * math.sin(math.pi * i / 12)) for i in range(13)]
        prisma(CG, g, w - 0.02, w + 0.06)
        posa(SG, D["conchiglia"], c, 26.12, w - 0.01, 1.35)
        box(CG, c - 0.53, c + 0.53, 23.28, 24.12, w - 0.02, w + 0.07)
        posa(SG, D["girale"], c - 0.25, 23.70, w + 0.065, 1.15, 1)
        posa(SG, D["girale"], c + 0.25, 23.70, w + 0.065, 1.15, -1)
        lontana(CG, tondo(c, 28.28, 0.46, 8), w, w + 0.08)
    # campana appesa nel vano
    caa.BZ, caa.FE = BZ, FE
    caa.campana(0.0, w - 0.95, 25.45, 0.50, 1.15)
    tube(LE, (-0.75, 26.80, w - 0.95), (0.75, 26.80, w - 0.95), 0.085, seg=6)
    box(LE, -0.12, 0.12, 26.55, 26.90, w - 1.03, w - 0.87)


def attico():
    """quel che resta dell'attico: blocchi larghi smozzicati sopra le colonne, un gradone dietro, macerie e ciuffi d'erba, il casottino bianco della scala."""
    rnd = random.Random(1603)
    lastra(CM, quadro(3.10), 32.3, 33.10)
    lathe(LI, TX, TD, 33.0, [(0.0, 4.2), (0.18, 3.9), (0.34, 2.4), (0.40, 0.2)], seg=8)
    for k in range(4):
        with girato(TX, TD, k * math.pi / 2):
            for x in COL:
                a, z = rnd.uniform(0.52, 0.68), rnd.uniform(33.25, 34.05) + (0.9 if k == 2 and x > 2 else 0.0)
                q = [(x - a, 32.30), (x + a, 32.30), (x + a - 0.03, z - rnd.uniform(0.1, 0.4)), (x + rnd.uniform(0.0, 0.3), z), (x - 0.25, z - rnd.uniform(0.0, 0.15)), (x - a + 0.03, z - rnd.uniform(0.1, 0.4))]
                prisma(CM, q, 2.95, 3.52)
                prisma(LI, [(u, v + 0.03) for u, v in q[2:]] + [(u, v - 0.10) for u, v in q[:1:-1]], 2.92, 3.55)
            for i in range(4):
                posa(ER, _D["cespuglio"], rnd.uniform(-3.4, 3.4), 32.28, rnd.uniform(3.85, 4.25), rnd.uniform(0.28, 0.55))
    box(IN, TX - 0.55, TX + 0.45, 33.1, 34.75, TD - 1.7, TD - 0.7)
    box(TE, TX - 0.62, TX + 0.52, 34.72, 34.82, TD - 1.77, TD - 0.63)
    tube(FE, (TX - 0.6, 33.2, TD + 1.2), (TX - 0.6, 35.9, TD + 1.2), 0.03, seg=5)


# ---- facciata su via Margherita di Savoia ----------------------------------------------------------------------------------------------------------
AX, AN_X, FN = 11.55, 19.35, 0.12                          # assi del portale maggiore e di Sant'Anna; sporgenza della navata sulle navatelle


def facciata(D):
    with ovest():
        # navatella nord col tondo
        solido(IN, rett(0.64, 6.12, -0.35, ZN - 0.05), [(tondo(4.05, 6.36, 0.64, 28), None)], -0.65, 0.0)
        occhio(4.05, 6.36, 0.64)
        box(AN, 0.0, 6.7, -0.35, 0.42, -0.1, 0.022)
        pluviale(0.78, 0.0, 0.0, 7.76)
        # navata a capanna
        fori = [(rett(AX - 1.16, AX + 1.16, -0.02, 4.32), None), (tutto_sesto(AX, 0.62, 10.30, 13.72, 14), None), (tondo(AX, 16.72, 0.40, 20, 0.50), None)]
        solido(IN, [(-DN - 0.05, -0.35), (-DS + 0.05, -0.35), (-DS + 0.05, 15.1), (AX, 18.32), (-DN - 0.05, 15.1)], fori, -0.75, FN)
        for z0, z1, w in ((9.9, 14.8, 1.0), (15.8, 17.5, 0.95)):
            box(BU, AX - w, AX + w, z0, z1, -0.45, -0.36)
        for k in (-1, 0, 1):
            tube(FE, (AX + 0.31 * k, 10.3, -0.33), (AX + 0.31 * k, 14.3, -0.33), 0.016, seg=4)
        for z in np.arange(10.8, 14.2, 0.55):
            tube(FE, (AX - 0.62, z, -0.33), (AX + 0.62, z, -0.33), 0.016, seg=4)
        lontana(BU, tutto_sesto(AX, 0.62, 10.30, 13.72, 5), 0.0, FN + 0.01, False)
        lontana(BU, tondo(AX, 16.72, 0.40, 8, 0.50), 0.0, FN + 0.01, False)
        anello(CO, tondo(AX, 16.72, 0.40, 20, 0.50), tondo(AX, 16.72, 0.56, 20, 0.67), [(0, FN - 0.05), (0, FN + 0.04), (0.3, FN + 0.08), (0.8, FN + 0.06), (1, FN), (1, FN - 0.05)])
        finestrone(D)
        # cornice spezzata alla base del timpano e cornici inclinate
        for a, b in ((-DN - 0.05, AX - 1.05), (AX + 1.05, -DS + 0.05)):
            corsa(CO, [(a, -0.2), (a, FN), (b, FN), (b, -0.2)], [(0.0, 14.92), (0.04, 14.94), (0.06, 15.04), (0.16, 15.12), (0.18, 15.22), (0.24, 15.25), (0.25, 15.33), (0.0, 15.36)], -0.2)
        l = [(-DN - 0.32, 15.24), (AX, 18.32), (-DS + 0.32, 15.24)]
        sagoma(CO, l, [(-0.10, 0.0), (-0.09, 0.07), (0.02, 0.10), (0.05, 0.20), (0.14, 0.23), (0.16, 0.30), (0.24, 0.31), (0.25, 0.0)], FN, -0.35)
        sagoma(CP, l, [(0.24, 0.30), (0.30, 0.31), (0.33, 0.0)], FN, -0.35)
        for s in LAT:                                      # guglie sulle falde e croce in cima
            x, z = AX + s * 3.95, 16.25
            box(CO, x - 0.17, x + 0.17, z - 0.35, z + 0.25, -0.35, 0.0)
            lathe(CO, x, -0.17, z + 0.24, [(0.0, 0.18), (0.06, 0.13), (0.14, 0.15), (0.40, 0.09), (0.68, 0.02)], seg=8)
        box(CO, AX - 0.14, AX + 0.14, 18.4, 18.72, -0.30, 0.0)
        tube(FE, (AX, 18.6, -0.15), (AX, 19.50, -0.15), 0.026, seg=5)
        tube(FE, (AX - 0.24, 19.18, -0.15), (AX + 0.24, 19.18, -0.15), 0.024, seg=5)
        # avanzi della chiesa più antica: archetti che salgono con la falda e una lesena
        sagoma(CO, [(6.60, 9.78), (8.45, 11.42)], [(0.0, 0.0), (0.0, 0.09), (0.11, 0.11), (0.13, 0.0)], FN, -0.02)
        for k in range(6):
            x, z = 6.72 + 0.32 * k, 9.80 + 0.284 * k
            box(CO, x - 0.055, x + 0.055, z - 0.24, z + 0.08, FN - 0.02, FN + 0.085)
            box(CO, x - 0.095, x + 0.095, z - 0.04, z + 0.10, FN - 0.02, FN + 0.095)
        box(IN, 9.10, 9.42, 2.3, 10.3, FN - 0.05, FN + 0.055)
        # capitelli-mensola che reggono gli spigoli
        for s, x in ((-1, -DN), (1, -DS)):
            pl = [(x - 0.42, -0.72), (x - 0.42, FN + 0.10), (x + 0.42, FN + 0.10), (x + 0.42, -0.72)]
            lastra(IN, pl, 11.95, 14.98)
            corsa(CO, pl, [(-0.34, 11.10), (-0.30, 11.20), (-0.22, 11.36), (-0.10, 11.56), (-0.05, 11.66), (-0.03, 11.70), (0.02, 11.72), (0.05, 11.80), (0.05, 11.92), (0.0, 11.98)], -0.5)
            for i in (-1, 0, 1):
                posa(SC, D["foglia"], x + 0.24 * i, 11.22, FN - 0.12, 0.26, 1, kz=0.42, inc=-0.35)
            box(CO, x - 0.20, x + 0.20, 9.0, 9.50, -0.5, FN + 0.10)
        # stemma sopra il portale
        box(PI, AX - 0.13, AX + 0.13, 6.4, 7.20, FN - 0.02, FN + 0.10)
        posa(SC, D["stemmone"], AX, 7.76, FN - 0.01, 0.95)
        lontana(PI, [(AX + a, 7.76 + b) for a, b in ((-0.12, -0.58), (0.12, -0.58), (0.34, -0.1), (0.34, 0.3), (0.2, 0.58), (-0.2, 0.58), (-0.34, 0.3), (-0.34, -0.1))], FN, FN + 0.12)
        # muro a scarpa ai lati del portale, col cordolo tondo
        for a, b in ((6.75, AX - 1.96), (AX + 1.96, 17.72)):
            pl = [(a, -0.1), (a, 0.36), (b, 0.36), (b, -0.1)]
            corsa(IN, pl, [(0.05, -0.35), (0.05, 0.5), (0.0, 2.10)], -0.4)
            corsa(CO, pl, [(0.0, 2.08), (0.05, 2.10), (0.10, 2.18), (0.10, 2.27), (0.05, 2.35), (-0.10, 2.42), (-0.24, 2.52)], -0.45)
            corsa(AN, pl, [(0.07, -0.35), (0.07, 0.55), (0.03, 0.57)], -0.2)
            if b - a < 3.5:
                anello(IN, rett(a + 0.45, b - 0.25, 0.75, 1.85), rett(a + 0.37, b - 0.17, 0.67, 1.93), [(0, 0.36), (0, 0.425), (1, 0.425), (1, 0.36)])
        with girato(AX, FN, 0.0):
            portale_maggiore(D)
        # navatella sud con la porta di Sant'Anna
        fori = [(rett(AN_X - 0.75, AN_X + 0.75, -0.02, 3.32), None), (tutto_sesto(AN_X, 0.95, 4.38, 4.42, 14), -0.28), (tondo(AN_X, 6.42, 0.58, 28), None)]
        solido(IN, rett(-DS - 0.05, -DF, -0.35, ZN - 0.05), fori, -0.65, 0.0)
        for a, b in ((17.6, AN_X - 1.1), (AN_X + 1.1, -DF + 0.02)):
            box(AN, a, b, -0.35, 0.60, -0.1, 0.022)
        box(CO, AN_X + 1.55, -DF + 0.02, 0.98, 1.05, -0.1, 0.03)
        occhio(AN_X, 6.42, 0.58, True, D)
        with girato(AN_X, 0.0, 0.0):
            porta_anna(D)
    # dietro: navatella sud chiusa fino in fondo, e il corpo dove attaccano le case
    box(IN, XE, XW - 0.64, -0.35, ZN - 0.05, DF, DS + 0.1)
    box(TE, XE, XW - 0.4, ZN - 0.10, ZN + 0.02, DF + 0.3, DS + 0.1)
    corsa(IN, [(XW, DF), (XE, DF)], [(0.0, ZN - 0.1), (0.0, ZN + 0.45), (-0.02, ZN + 0.46)], -0.25)


def occhio(x, z, r, ricco=False, D=None):
    box(BU, x - r - 0.1, x + r + 0.1, z - r - 0.1, z + r + 0.1, -0.48, -0.40)
    for q in (-0.2, 0.2):
        tube(FE, (x + q, z - r, -0.37), (x + q, z + r, -0.37), 0.014, seg=4)
        tube(FE, (x - r, z + q, -0.37), (x + r, z + q, -0.37), 0.014, seg=4)
    lontana(BU, tondo(x, z, r, 10), -0.05, 0.005, False)
    if not ricco:
        tornito(CO, x, z, [(r - 0.02, -0.36), (r - 0.02, -0.15), (r + 0.10, -0.02), (r + 0.12, 0.035), (r + 0.18, 0.055), (r + 0.26, 0.05), (r + 0.30, 0.025), (r + 0.31, -0.02)], 30)
        return
    tornito(PI, x, z, [(r - 0.02, -0.36), (r - 0.02, -0.12), (r + 0.03, -0.08), (r + 0.07, -0.02), (r + 0.10, 0.03), (r + 0.14, 0.05), (r + 0.20, 0.06), (r + 0.22, 0.05), (r + 0.32, 0.045), (r + 0.33, -0.02)], 34)
    for giro_, n, rr, d in ((0, 34, r + 0.035, -0.02), (1, 44, r + 0.165, 0.075)):
        for k in range(n):
            a = 2 * math.pi * k / n
            w = 0.26 * 2 * math.pi * rr / n
            cx, cz, ux, uz = x + rr * math.cos(a), z + rr * math.sin(a), -math.sin(a) * w, math.cos(a) * w
            vx, vz = math.cos(a) * 0.028, math.sin(a) * 0.028
            prisma(SC, [(cx - ux - vx, cz - uz - vz), (cx + ux - vx, cz + uz - vz), (cx + ux + vx, cz + uz + vz), (cx - ux + vx, cz - uz + vz)], d - 0.05, d + 0.02)
    for k in range(34):
        a = 2 * math.pi * k / 34
        posa(SC, D["foglina"], x + (r + 0.20) * math.cos(a), z + (r + 0.20) * math.sin(a), 0.045, 0.21, 1, kz=0.135, giro=a - math.pi / 2)


def finestrone(D):
    """finestra alta della facciata: fascia scolpita, davanzale su due mensole pendenti, in cima il cartoccio fra due testine."""
    v, w = tutto_sesto(AX, 0.62, 10.30, 13.72, 14), tutto_sesto(AX, 0.95, 10.30, 13.72, 14)
    anello(CO, v, w, [(0, FN - 0.05), (0, FN + 0.05), (0.12, FN + 0.09), (0.30, FN + 0.05), (0.72, FN + 0.05), (0.85, FN + 0.12), (1, FN + 0.12), (1, FN - 0.05)])
    for s in LAT:
        for k in range(13):
            posa(SC, D["foglina"], AX + s * 0.785, 10.36 + 0.26 * k, FN + 0.05, 0.20, 1, kz=0.25)
        x = AX + s * 0.78                                  # mensola pendente
        cto.prisma_lato(CO, x - 0.14, x + 0.14, [(FN - 0.03, 9.16), (FN + 0.07, 9.18), (FN + 0.10, 9.42), (FN + 0.20, 9.72), (FN + 0.26, 9.98), (FN - 0.03, 9.98)])
        posa(SC, D["foglia"], x, 9.70, FN + 0.10, 0.30, 1, kz=0.52, giro=math.pi)
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        posa(SC, D["foglina"], AX + 0.785 * math.cos(a), 13.72 + 0.785 * math.sin(a), FN + 0.05, 0.22, 1, kz=0.22, giro=a - math.pi / 2)
    corsa(CO, [(AX - 1.02, -0.1), (AX - 1.02, FN), (AX + 1.02, FN), (AX + 1.02, -0.1)], [(0.0, 9.96), (0.10, 9.98), (0.14, 10.05), (0.22, 10.09), (0.24, 10.18), (0.28, 10.21), (0.28, 10.28), (0.0, 10.31)], -0.1)
    posa(SC, D["stemma"], AX, 15.02, FN + 0.02, 1.25)
    for s in LAT:
        posa(SC, D["testina"], AX + s * 0.72, 14.98, FN + 0.02, 0.95)
        posa(SC, D["testina"], AX + s * 0.50, 15.62, FN + 0.02, 0.80)
        chiocciola(CO, AX + s * 1.04, 15.42, 0.20, FN - 0.02, FN + 0.20, s, 1.5, 0.34)
    lontana(CO, [(AX - 0.9, 14.7), (AX + 0.9, 14.7), (AX + 1.1, 15.4), (AX + 0.5, 15.9), (AX - 0.5, 15.9), (AX - 1.1, 15.4)], FN, FN + 0.12)


def perle(x, d, z0, z1, r=0.052, passo=0.115):
    n = round((z1 - z0) / passo)
    p = (z1 - z0) / n
    lathe(SC, x, d, z0, [q for k in range(n) for q in ((p * k, r * 0.45), (p * (k + 0.28), r), (p * (k + 0.72), r))] + [(z1 - z0, r * 0.45)], seg=6)


def portale_maggiore(D):
    """porta di bronzo fra due lesene a candelabra; la cornice si alza ad arco sull'ovale con la scritta (filo del muro a d = 0)."""
    f = -0.32
    box(BZ, -1.2, 1.2, 0.0, 4.36, f - 0.10, f)
    for s, nome in ((-1, "bronzo_s"), (1, "bronzo_d")):
        box(BZ, *tra(s, 0.012, 1.13), 0.03, 0.42, f, f + 0.035)
        anello(BZ, rett(*[q + e * 0.03 for q, e in zip(tra(s, 0.012, 1.14), (1, -1))], 0.46, 4.27), rett(*tra(s, 0.012, 1.14), 0.43, 4.30), [(0, f), (0, f + 0.05), (1, f + 0.05), (1, f)])
        posa(BF, D[nome], s * 0.577, 0.0, f, 1.0)
    prisma(BF, rett(-0.05, 0.05, 2.35, 4.25), f, f + 0.075)
    prisma(BF, rett(-0.52, 0.52, 3.52, 3.60), f, f + 0.07)
    lontana(BZ, rett(-1.16, 1.16, 0.0, 4.32), f, f + 0.06, False)
    box(GN, -1.16, 1.16, -0.3, 0.03, f - 0.1, 0.14)
    for s in LAT:
        # zoccolo, stipite di perle, lesena con la candelabra, controlesena
        g = lato(s, [(1.17, -0.3), (1.17, 0.27), (1.95, 0.27), (1.95, -0.05)])
        corsa(PI, g, [(0.0, -0.30), (0.0, 0.43), (-0.02, 0.47), (-0.02, 0.53), (-0.05, 0.60), (-0.09, 0.66)], -0.42)
        box(PI, *tra(s, 1.16, 1.28), 0.5, 4.36, -0.40, 0.04)
        perle(s * 1.225, 0.065, 0.68, 4.33)
        box(PI, *tra(s, 1.72, 1.86), 0.5, 4.95, -0.05, 0.07)
        box(PI, *tra(s, 1.29, 1.73), 0.5, 4.1, -0.05, 0.135)
        x0, x1 = tra(s, 1.29, 1.73)
        anello(PI, rett(x0 + 0.055, x1 - 0.055, 0.78, 3.96), rett(x0 + 0.01, x1 - 0.01, 0.70, 4.04), [(0, 0.13), (0, 0.165), (1, 0.165), (1, 0.13)])
        for k in range(7):
            posa(SC, D["palmetta"], s * 1.51, 1.02 + 0.445 * k, 0.135, 1.13)
        capitello_piatto(D, s * 1.51, 0.23, 0.15, 4.05, 4.54)
        lontana(PI, rett(x0, x1, 0.6, 4.1), 0.0, 0.14)
    # architrave a fasce fra due file di foglie
    prisma(PI, [(-1.86, 4.93), (-1.86, 5.34), (-1.0, 5.34)] + [(-0.82 * math.cos(math.pi * k / 14), 5.32 + 0.82 * math.sin(math.pi * k / 14)) for k in range(15)] + [(1.0, 5.34), (1.86, 5.34), (1.86, 4.93)], -0.05, 0.06)
    box(PI, -1.30, 1.30, 4.32, 4.56, -0.40, 0.07)
    box(PI, -1.84, 1.84, 4.53, 4.96, -0.05, 0.10)
    box(PI, -1.85, 1.85, 4.66, 4.78, -0.02, 0.125)
    box(PI, -1.86, 1.86, 4.78, 4.86, -0.02, 0.150)
    file_di(lambda x, w: posa(SC, D["foglina"], x, 4.34, 0.055, w * 1.05, 1, kz=0.17, inc=0.15), -1.26, 1.26, 0.125)
    file_di(lambda x, w: posa(SC, D["foglina"], x, 4.86, 0.12, w * 1.05, 1, kz=0.14, inc=0.15), -1.86, 1.86, 0.125)
    box(PI, -1.88, 1.88, 4.975, 5.01, -0.02, 0.15)
    # ovale con la scritta
    o = [(0.55 * math.cos(2 * math.pi * k / 24), 5.41 + 0.33 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    prisma(LA, o, 0.03, 0.085)
    righe_scritte(-0.40, 0.40, 5.19, 5.63, 7, 0.087, 17, LT)
    cordone(SC, [(x * 1.06, 5.41 + (z - 5.41) * 1.09, 0.085) for x, z in o + o[:1]], 0.036, 0.15, 5)
    lontana(LA, o[::4], 0.0, 0.10)
    # cornice coi dentelli: dritta ai lati, ad arco in mezzo
    pr = [(0.0, 0.04), (0.02, 0.075), (0.07, 0.08), (0.075, 0.13), (0.20, 0.14), (0.21, 0.27), (0.27, 0.33), (0.33, 0.35), (0.36, 0.44), (0.43, 0.47), (0.45, 0.50), (0.48, 0.50), (0.49, 0.0)]
    zc, ra = 5.30, 0.70
    arco_ = [(-ra * math.cos(math.pi * k / 22), zc + ra * math.sin(math.pi * k / 22)) for k in range(23)]
    linea = [(-1.70, zc)] + arco_ + [(1.70, zc)]
    sagoma(CO, linea, pr, 0.0, -0.05)
    sagoma(LI, linea, [(0.475, 0.485), (0.50, 0.49), (0.52, 0.0)], 0.0, -0.05)
    for s in LAT:
        g = lato(s, [(1.69, 0.0), (1.86, 0.0), (1.86, -0.05)])
        corsa(CO, g, [(d, zc + h) for h, d in pr], -0.04)
        corsa(LI, g, [(0.485, zc + 0.475), (0.49, zc + 0.50), (0.0, zc + 0.53)], -0.04)
        dentelli(SC, *tra(s, 1.16, 1.98), zc + 0.085, zc + 0.185, 0.10, 0.195, 0.095)
        dentelli(SC, *tra(s, 1.18, 2.12), zc + 0.275, zc + 0.325, 0.30, 0.375, 0.11)
    for rr, d, n, a in ((ra + 0.135, 0.195, 27, 0.05), (ra + 0.30, 0.375, 28, 0.025)):
        for k in range(n):
            t = math.pi * (k + 0.5) / n
            w = 0.27 * math.pi * rr / n
            cx, cz, ux, uz, vx, vz = rr * math.cos(t), zc + rr * math.sin(t), -math.sin(t) * w, math.cos(t) * w, math.cos(t) * a, math.sin(t) * a
            prisma(SC, [(cx - ux - vx, cz - uz - vz), (cx + ux - vx, cz + uz - vz), (cx + ux + vx, cz + uz + vz), (cx - ux + vx, cz - uz + vz)], d - 0.09, d)


def porta_anna(D):
    """porta di Sant'Anna: colonne scanalate con l'anello su piedistalli scolpiti, fregio a girali, lunetta."""
    f = -0.34
    box(LE, -0.80, 0.80, 0.0, 3.36, f - 0.10, f)
    tavolato(0, 0.74, 0.05, 3.28, f, 10)
    lontana(LE, rett(-0.74, 0.74, 0.0, 3.3), f, f + 0.02, False)
    box(GN, -0.75, 0.75, -0.3, 0.03, f - 0.1, 0.16)
    for s in LAT:
        box(PI, *tra(s, 0.75, 0.95), 0.0, 3.52, -0.30, 0.055)
        for k in range(8):
            posa(SC, D["palmetta"], s * 0.845, 0.32 + 0.40 * k, 0.052, 0.86)
        x, d = s * 1.09, 0.175
        # piedistallo scolpito
        box(PI, x - 0.23, x + 0.23, -0.3, 0.92, -0.05, 0.40)
        pl = [(x - 0.23, -0.02), (x - 0.23, 0.40), (x + 0.23, 0.40), (x + 0.23, -0.02)]
        corsa(PI, pl, [(0.09, -0.3), (0.09, 0.06), (0.06, 0.09), (0.05, 0.15), (0.0, 0.20)], -0.1)
        corsa(CO, pl, [(0.0, 0.80), (0.03, 0.81), (0.05, 0.86), (0.09, 0.88), (0.10, 0.94), (0.0, 0.96)], -0.1)
        posa(SC, D["girale"], x, 0.62, 0.40, 0.72, s)
        posa(SC, D["girale"], x, 0.38, 0.40, 0.72, -s)
        lathe(PI, x, d, 0.93, [(0.0, 0.20), (0.05, 0.205), (0.08, 0.17), (0.12, 0.19), (0.16, 0.15)], seg=14)
        lathe(PI, x, d, 1.08, [(0.0, 0.145), (0.75, 0.140)], seg=14)
        for k in range(3):
            posa(SC, D["palmetta"], x, 1.24 + 0.24 * k, d + 0.13, 0.62)
        lathe(CO, x, d, 1.81, [(0.0, 0.14), (0.02, 0.17), (0.07, 0.17), (0.09, 0.14)], seg=14)
        caa.baccellato(PI, x, d, [(1.89, 0.135, 0.10), (3.27, 0.115, 0.10)], 14, 3)
        lathe(PI, x, d, 3.26, [(0.0, 0.115), (0.02, 0.138), (0.045, 0.138), (0.06, 0.115)], seg=14)
        posa(SC, D["capitello"], x, 3.30, d, 0.43, 1, kz=0.52)
        scultura.abaco(CO, x, d, 3.60, 3.66, 0.19, 0.16)
        lontano_tornito(PI, x, d, [(3.28, 0.12), (3.45, 0.15), (3.65, 0.2)], 6)
        # scudetto liscio sul risalto
        ob = [(x + a, z) for a, z in ((0.0, 3.96), (0.09, 4.03), (0.115, 4.12), (0.115, 4.29), (0.0, 4.32), (-0.115, 4.29), (-0.115, 4.12), (-0.09, 4.03))]
        prisma(PI, ob, 0.30, 0.365)
    g = caa.specchio([(0.88, 0.09), (0.88, 0.32), (1.30, 0.32), (1.30, -0.03)])
    box(PI, -0.96, 0.96, 3.31, 3.56, -0.30, 0.06)
    for k in (-3, -2, 2, 3):
        posa(SC, D["girale"], 0.235 * k, 3.43, 0.06, 0.58, 1 if k < 0 else -1)
    posa(SC, D["testina"], 0.0, 3.44, 0.045, 0.56)
    corsa(PI, g, [(0.0, 3.55), (0.02, 3.56), (0.02, 3.63), (0.0, 3.65), (0.0, 3.83), (0.02, 3.84), (0.03, 3.89), (0.05, 3.90), (0.05, 3.95), (0.0, 3.96)], -0.12)
    kit.inscription("NEC MISSA MINVIT ITER NEC ELEMOSINA OPES", -0.83, 0.83, 3.74, 0.095, 0.094, LT, 3)
    corsa(PI, g, [(0.0, 3.94), (0.0, 4.20)], -0.12)
    for k in range(4):
        posa(SC, D["girale"], -0.63 + 0.42 * k, 4.055, 0.088, 0.88, 1 if k < 2 else -1)
    for x0, x1, d in ((-0.86, 0.86, 0.09), (-1.30, -0.88, 0.32), (0.88, 1.30, 0.32)):
        dentelli(SC, x0, x1, 4.20, 4.265, d - 0.02, d + 0.06, 0.075)
    corsa(CO, g, [(0.0, 4.17), (0.025, 4.18), (0.025, 4.27), (0.07, 4.28), (0.10, 4.31), (0.18, 4.33), (0.185, 4.40), (0.215, 4.42), (0.235, 4.47), (0.0, 4.49)], -0.12)
    corsa(LI, g, [(0.225, 4.465), (0.23, 4.49), (0.0, 4.53)], -0.14)
    lontana(PI, rett(-1.28, 1.28, 3.40, 4.46), 0.0, 0.10)
    # lunetta con la fascia a girali
    a = tutto_sesto(0.0, 0.95, 4.42, 4.42, 20)[2:]
    sagoma(PI, a[::-1], [(0.0, 0.0), (0.0, 0.05), (0.03, 0.06), (0.05, 0.03), (0.15, 0.03), (0.17, 0.07), (0.21, 0.065), (0.21, 0.0)], 0.0, -0.05)
    for k in range(13):
        t = math.pi * (k + 0.5) / 13
        posa(SC, D["girale"], 1.05 * math.cos(t), 4.42 + 1.05 * math.sin(t), 0.028, 0.46, 1 if k % 2 else -1, giro=t - math.pi / 2)


# ---- collisioni ----------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(IN, XE, XW, -0.35, 9.0, DF, 0.0)
        box(IN, XB, XW + FN, 8.9, 15.2, DS, DN)
        for c in CONTR:
            for s, d in ((1, DN), (-1, DS)):
                box(GR, c - 0.53, c + 0.53, 8.9, 14.1, *sorted((d - 0.1 * s, d + 0.73 * s)))
        m = (DN + DS) / 2
        v = [kit.P(x, z, d) for x in (XB, XW + 0.3) for d, z in ((DN + 0.36, 15.1), (m, ZC + 0.1), (DS - 0.36, 15.1))]
        kit.add(CP, v, [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])
        box(IN, XB, XE, -0.35, 10.8, DN - 0.05, CORPO)
        lastra(IN, [(-25.0, -5.80), (XB + 0.2, -5.80), (XB + 0.2, -17.30), (-25.0, -17.30), (-29.2, -11.55)], -0.35, 15.8)
        box(IN, -26.4, XB, -0.35, 8.1, -5.9, -3.8)
        lastra(CM, quadro(4.20), -0.35, 18.6)
        lastra(CM, quadro(4.6), 18.4, 18.7)
        lastra(CM, quadro(4.05), 18.6, 31.2)
        lastra(CM, quadro(4.55), 31.2, 32.4)
        lastra(CM, quadro(3.6), 32.4, 33.3)
        # porta dei leoni, leoni, vasi
        box(LE, -1.0, 1.0, -0.1, 3.8, -0.1, 0.02)
        for s in LAT:
            box(PI, *tra(s, 1.24, 1.84), -0.35, 1.47, 0.0, 0.62)
            box(PI, *tra(s, 1.84, 3.0), -0.35, 1.47, 0.0, 0.48)
            box(PI, *tra(s, 1.33, 1.79), 1.47, 4.5, 0.0, 0.42)
            box(PI, *tra(s, 1.79, 2.95), 1.47, 4.5, 0.0, 0.15)
        box(PI, -3.0, 3.0, 4.2, 5.12, 0.0, 0.35)
        box(PI, -1.7, 1.7, 5.1, 7.9, 0.0, 0.2)
        for x, d in VASI:
            box(GR, x - 0.45, x + 0.45, -0.35, 0.60, d - 0.45, d + 0.45)
        for x, d in LEONI:
            box(GR, x - 0.50, x + 0.50, -0.35, 0.58, d - 0.6, d + 0.48)
            box(GR, x - 0.28, x + 0.28, 0.58, 1.65, d - 0.45, d + 0.32)
        for x, d in ((-8.6, 8.6), (-3.8, 8.7), (4.45, 8.75), (9.9, 8.4)):
            lathe(GN, x, d, -0.05, [(0.0, 0.5), (0.55, 0.60)], seg=8)
        with ovest():
            for a, b in ((6.75, AX - 1.96), (AX + 1.96, 17.72)):
                box(IN, a, b, -0.35, 2.4, 0.0, 0.45)
            for s in LAT:
                box(PI, AX + min(s * 1.17, s * 1.95), AX + max(s * 1.17, s * 1.95), -0.35, 4.6, 0.0, 0.36)
                box(PI, AN_X + min(s * 0.85, s * 1.35), AN_X + max(s * 0.85, s * 1.35), -0.35, 4.4, 0.0, 0.42)
            box(PI, AX - 1.9, AX + 1.9, 4.5, 5.8, 0.0, 0.45)
    solo_urto(f)


def intonaco_steso(nome, seme):
    """intonaco a calce: chiaro e quasi uguale, con le colature grigie sotto le cornici e qualche rattoppo."""
    caa.FILE = FILE
    return caa.intonaco(nome, seme)


_D = {}


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, YF), (1.0, YF))
    sol = scultura.collisioni_inizio()
    sol(False)
    _D.update(catalogo(not bozza))
    D = _D
    navatella()
    porta_leoni(D)
    leoni(D)
    vasi(D)
    navata()
    abside()
    corpo_basso()
    campanile(D)
    facciata(D)
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.32
    ob["lod1_fermi"] = ",".join((IN, TE, CP, BU, GN, LE, LI, GR))
    ob["lod1_via"] = ",".join((SC, SG, LP, LT, FE, NI, DE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1588, {
        CO: r(0.12, 0.010), SC: r(0.10, 0.006), SG: r(0.11, 0.008), NI: r(0.07, 0.002), CG: r(0.13, 0.012), DE: r(0.10, 0.004), LE: r(0.12, 0.0), LP: r(0.14, 0.0), BU: r(0.05, 0.0), FE: r(0.08, 0.0), BZ: r(0.12, 0.004), LA: r(0.05, 0.0), LT: r(0.05, 0.0),
        AN: r(0.14, 0.012), LN: r(0.24, 0.05), BF: r(0.12, 0.004), ER: r(0.20, 0.02)})
    mpm.FILE = cog.FILE = FILE                             # le funzioni prese dagli altri modelli scrivono col prefisso di questo
    img[IN] = intonaco_steso(IN, 21)
    img[CM] = cog.pietra_vecchia(CM, 15, 33, (24, 46), licheni=0.16)
    img[PI] = cog.pietra_vecchia(PI, 9, 12, (34, 76), licheni=0.24)
    img[GR] = cog.pietra_vecchia(GR, 8, 71, (30, 60), licheni=0.55)
    img[LI] = cog.licheni(LI, 5)
    img[CP] = mpm.coppi(CP, False, 9)
    img[TE] = mpm.lastre(TE, 4)
    img[GN] = mpm.lastre(GN, 6)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
