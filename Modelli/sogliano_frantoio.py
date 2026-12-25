"""
Frantoio ipogeo di Sogliano (inventato), quello di "Le buste": dalla via si entra in auto nel cortile per il portale di pietra; in mezzo
all'aia una scala scoperta scende nel frantoio vero e proprio, scavato nella roccia a quasi cinque metri sotto terra: la macina con la vasca, i
torchi di legno, le sciave delle olive, la stalla del mulo, il focolare. Nella volta c'e' il lucernario, che dal cortile sembra un pozzo.

    blender -b Modelli/sogliano_frantoio.blend --python Modelli/sogliano_frantoio.py [-- bozza]
    blender -b Modelli/sogliano_frantoio.blend --python Tools/blender_landmark.py -- esporta

Coordinate: x a destra di chi guarda il portale dalla via (verso ponente), d verso la via (tramontana), z da terra, in metri.
Il punto del luogo e' nel varco fra le due case: est = -0.8701 x - 0.4929 d, nord = -0.4929 x + 0.8701 d.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
from cava_tufo import qui  # noqa: E402
from corigliano_torre_orologio import nebbia  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import arc_pts, box, cyl, lathe, prism, tube, wedge  # noqa: E402

ID, FILE = "sogliano_frantoio", "frantoio_"
RO, RU, FG, FU, PV, PO, CA, CO, CM, CH, LE, LS, MA, FI, PA, OL, OI, CC, FE, RA, PG, JU, FM, BR, VE, LT, VN, CN, BU = (FILE + n for n in (
    "roccia", "umida", "fumochiaro", "fumo", "pavimento", "terra", "calce", "conci", "cornici", "chianche", "legno", "legnoscuro", "macina", "fiscoli", "pasta", "olive", "olio", "creta",
    "ferro", "rame", "paglia", "juta", "fiamma", "brace", "verde", "lettere", "vimini", "coperta", "buio"))
kit.COLORS.update({RO: (0.760, 0.640, 0.450), RU: (0.620, 0.510, 0.350), FG: (0.500, 0.415, 0.300), FU: (0.270, 0.220, 0.170), PV: (0.545, 0.460, 0.340), PO: (0.400, 0.315, 0.220), CA: (0.900, 0.870, 0.800),
                   CO: (0.800, 0.690, 0.500), CM: (0.875, 0.790, 0.620), CH: (0.710, 0.645, 0.530), LE: (0.400, 0.275, 0.170), LS: (0.260, 0.175, 0.110), MA: (0.640, 0.605, 0.530),
                   FI: (0.470, 0.365, 0.200), PA: (0.190, 0.125, 0.095), OL: (0.235, 0.205, 0.130), OI: (0.560, 0.470, 0.080), CC: (0.680, 0.420, 0.270), FE: (0.150, 0.145, 0.145),
                   RA: (0.560, 0.300, 0.180), PG: (0.740, 0.610, 0.310), JU: (0.620, 0.505, 0.340), FM: (1.000, 0.800, 0.380), BR: (0.850, 0.300, 0.080), VE: (0.235, 0.340, 0.260),
                   LT: (0.260, 0.205, 0.150), VN: (0.600, 0.450, 0.250), CN: (0.450, 0.170, 0.130), BU: (0.060, 0.050, 0.045)})
kit.TILE.update({RO: 3.0, RU: 3.0, FG: 3.0, FU: 3.0, PV: 3.0, PO: 2.0, CA: 3.0, CO: 2.4, CM: 2.0, CH: 3.2, LE: 0.9, LS: 0.9, MA: 1.6, FI: 0.5, PA: 0.8, OL: 0.6, OI: 1.0, CC: 0.9, FE: 0.6, RA: 0.6, PG: 0.6,
                 JU: 0.5, FM: 0.3, BR: 0.4, VE: 0.9, LT: 1.0, VN: 0.4, CN: 0.6, BU: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (RO, RU, FG, FU, LT)             # la roccia e' una pelle aperta: il verso lo decide il volume

AIA, HF = 0.05, -4.85                                                  # lastrico del cortile, pavimento del frantoio
XS, SW, DS, NS, PD = 9.5, 0.90, -5.20, 25, 0.30                        # scala: asse, mezza larghezza, primo gradino, alzate, pedata
AL = (AIA - HF) / NS
DB, DF = DS - (NS - 1) * PD, -13.40                                    # ultimo gradino, muro in fondo alla scala
MX, MD, RL = 9.5, -18.0, 0.56                                          # macina e lucernario
XP, RP, ZP, ALTO = 0.40, 2.20, 2.30, 5.30                              # portale: asse, mezza luce, imposta, cima del muro
P0, P1 = 0.95, 1.60                                                    # spessore del muro del portale
CX0, CX1, CD0, CD1, CZ = 12.95, 17.05, -7.00, -2.62, 3.30              # casotto
LUMI = ((7.05, -16.0), (11.9, -19.9), (1.7, -17.6), (16.8, -17.6))     # lumiere a olio appese
RND = random.Random(1718)


# ---- la roccia --------------------------------------------------------------------------------------------------------
def stanza(X, D, Z, cx, cd, hx, hd, r, alto, spalla, giro):
    """quanto si e' dentro (positivo) una sala a pianta quasi quadrata col soffitto a schiena d'asino, che scende verso i muri."""
    qx, qd = np.abs(X - cx) - (hx - r), np.abs(D - cd) - (hd - r)
    d2 = r - (np.hypot(np.maximum(qx, 0), np.maximum(qd, 0)) + np.minimum(np.maximum(qx, qd), 0))
    k = np.clip(d2 / giro, 0, 1)
    return np.minimum(d2, HF + spalla + (alto - spalla) * np.sqrt(1 - (1 - k) ** 2) - Z)


def galleria(U, Z, A, w, spalla, a0, a1):
    """passaggio con la volta tonda lungo A, da a0 a a1; U = distanza dall'asse."""
    zi = HF + spalla
    s = np.where(Z < zi, w - np.abs(U), w - np.hypot(U, Z - zi))
    return np.minimum(s, np.minimum(A - a0, a1 - A))


def vuoto(X, D, Z, mosso=1.0):
    """dove c'e' aria sotto terra: valori positivi, circa in metri dalla parete."""
    pezzi = [stanza(X, D, Z, 9.5, -18.0, 4.0, 3.9, 1.3, 3.50, 2.5, 2.6), stanza(X, D, Z, 1.3, -18.2, 3.2, 3.3, 1.0, 3.05, 2.35, 1.8), stanza(X, D, Z, 17.0, -18.0, 2.6, 3.3, 0.9, 2.75, 2.1, 1.6),
             galleria(D + 18.0, Z, X, 1.35, 1.25, 3.6, 6.4), galleria(D + 17.6, Z, X, 1.05, 1.30, 12.6, 15.2), galleria(X - XS, Z, D, 0.80, 1.55, -15.2, -12.5)]
    pezzi += [galleria(D - k, Z, X, 1.12, 1.55, -3.35, -0.5) for k in (-16.65, -19.65)]                          # nicchie dei torchi
    pezzi.append(galleria(X - 1.6, Z, D, 1.15, 1.55, -22.9, -20.5))
    pezzi += [galleria(X - k, Z, D, 0.78, 1.15, -23.25, -20.5) for k in (7.3, 9.5, 11.7)]                       # sciave
    pezzi.append(galleria(X - 17.0, Z, D, 0.90, 0.95, -22.2, -20.5))                                            # focolare
    pezzi.append(np.minimum(galleria(X - 17.0, Z, D, 1.15, 0.55, -15.6, -13.75), Z - HF + 0.55))                # giaciglio
    pezzi.append(np.minimum(RL - np.hypot(X - MX, D - MD), Z - HF - 2.0))                                       # lucernario
    pezzi.append(np.minimum(SW - np.abs(X - XS), np.minimum(DS - D, D - DF)))                                   # scala, aperta in alto
    k = 0.10                                                                                                    # spigoli mangiati
    a = k * np.log(sum(np.exp(np.clip(p, -2.5, 2.5) / k) for p in pezzi))
    a = np.minimum(a, Z - HF + 0.45)
    if mosso:
        r1, r2 = roccia.Rumore(5), roccia.Rumore(9)
        q = np.clip((Z + 1.2) / -0.8, 0.25, 1)                         # su per la scala la roccia e' tagliata piu' dritta
        a = a + mosso * q * (0.075 * r1(X * 1.1, D * 1.1, Z * 1.1) + 0.045 * r2(X * 2.7, D * 2.7, Z * 2.7))
    return a


def cave(passo, tris, mosso):
    x0, d0, z0 = -3.9, -23.9, -5.5
    nx, nd, nz = int(24.2 / passo) + 1, int(19.2 / passo) + 1, int(5.5 / passo) + 1
    hz = 5.5 / (nz - 1)
    X, Y, Z = np.meshgrid(x0 + np.arange(nx) * passo, -d0 - np.arange(nd)[::-1] * passo, z0 + np.arange(nz) * hz, indexing="ij")
    v, f = roccia.superficie(-vuoto(X, -Y, Z, mosso).astype(np.float32), x0, float(Y[0, 0, 0]), z0, passo, hz)
    return roccia.alleggerisci(v, f, tris)


def in_scala(p):
    return p[1] > DF - 0.05


def rocce():
    v, t = cave(0.125, 15000, 1.0)
    n1 = roccia.Rumore(21)
    macchia = lambda v: 0.55 * n1(v[:, 0] * 0.9, v[:, 1] * 0.9, v[:, 2] * 0.9) + 0.25 * n1(v[:, 0] * 2.6, v[:, 1] * 2.6, v[:, 2] * 2.6 + 7)

    def nero(v):
        """fuliggine: il fondo del focolare e la striscia che sale sulla volta."""
        s = 1.35 - np.hypot(np.hypot((v[:, 0] - 17.0) * 1.1, v[:, 1] - 22.2), np.maximum(0, np.abs(v[:, 2] - HF - 1.5) - 0.55))
        return s + 0.45 * macchia(v)

    def grigio(v):
        return nero(v) + 0.75

    def umido(v):
        return HF + 0.42 + 0.55 * macchia(v) - v[:, 2]
    for s in (umido, grigio, nero):
        v, t = roccia.taglia_su(v, t, s(v))
    c = v[t].mean(1)
    k = np.where(nero(c) > 0, 3, np.where(grigio(c) > 0, 2, np.where(umido(c) > 0, 1, 0)))
    for i, m in enumerate((RO, RU, FG, FU)):
        q = t[k == i]
        usati, inv = np.unique(q, return_inverse=True)
        kit.add(m, [tuple(p) for p in v[usati]], inv.reshape(-1, 3).tolist())
    box(PV, -3.7, 20.1, HF - 0.2, HF, -23.7, DB + 0.05)                 # il pavimento, uno solo sotto tutte le sale


def giro(mat, x, d, prof, seg=16, a0=0.0):
    """anello attorno a un asse verticale: profilo chiuso [(raggio, z)], vuoto in mezzo."""
    n, v = len(prof), []
    for i in range(seg):
        a = a0 + 2 * math.pi * i / seg
        v += [kit.P(x + r * math.cos(a), z, d + r * math.sin(a)) for r, z in prof]
    kit.add(mat, v, [[i * n + k, ((i + 1) % seg) * n + k, ((i + 1) % seg) * n + (k + 1) % n, i * n + (k + 1) % n] for i in range(seg) for k in range(n)])


def cumulo(mat, x, d, rx, rd, z0, h, seme=0, nx=9, nd=7, piatto=0.6, muro=None):
    """mucchio basso di olive, paglia, brace; muro = lato (0, 1) contro cui e' ammassato: li' resta alto."""
    rng = np.random.default_rng(seme)
    v, f = [], []
    for j in range(nd):
        for i in range(nx):
            u, w = 2 * i / (nx - 1) - 1, 2 * j / (nd - 1) - 1
            q = max(abs(u), abs(w) if muro is None else max(0.0, w * muro)) ** 2 if muro is not None else u * u + w * w
            z = h * max(0.0, 1 - q) ** piatto * rng.uniform(0.86, 1.10)
            k = 1.0 if muro is not None else 1 / max(1.0, math.hypot(u, w) / max(abs(u), abs(w), 1e-6))
            v.append(kit.P(x + u * rx * k, z0 + z - (0.03 if q >= 1 else 0), d + w * rd * k))
    f += [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(nd - 1) for i in range(nx - 1)]
    o = len(v)
    v += [(p[0], p[1], kit.P(0, z0 - 0.06, 0)[2]) for p in v]
    f += [[o + q for q in r[::-1]] for r in list(f)]
    bordo = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, nd)] + [(nd - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(nd - 2, 0, -1)]
    f += [[a, b, b + o, a + o] for a, b in zip(bordo, bordo[1:] + bordo[:1])]
    kit.add(mat, v, f)


# ---- macina -----------------------------------------------------------------------------------------------------------
def macina():
    giro(PO, MX, MD, [(1.40, HF - 0.05), (2.95, HF - 0.05), (2.80, HF + 0.018), (1.40, HF + 0.018)], 30)            # la pista battuta dal mulo
    giro(CO, MX, MD, [(0.30, HF - 0.05), (1.50, HF - 0.05), (1.47, HF + 0.52), (0.30, HF + 0.52)], 26)
    giro(MA, MX, MD, [(0.10, HF + 0.48), (1.56, HF + 0.50), (1.58, HF + 0.55), (1.55, HF + 0.72), (1.50, HF + 0.75), (1.34, HF + 0.74), (1.24, HF + 0.58), (0.20, HF + 0.60)], 28)
    giro(PA, MX, MD, [(0.30, HF + 0.55), (1.27, HF + 0.55), (1.18, HF + 0.645), (0.95, HF + 0.665), (0.62, HF + 0.64), (0.34, HF + 0.67)], 22)
    box(LS, MX - 0.12, MX + 0.12, HF + 0.55, HF + 2.72, MD - 0.12, MD + 0.12)                                       # l'albero
    for z in (0.95, 1.85, 2.45):
        box(FE, MX - 0.135, MX + 0.135, HF + z, HF + z + 0.05, MD - 0.135, MD + 0.135)
    box(LS, MX - 4.3, MX + 4.3, HF + 2.70, HF + 2.98, MD - 0.15, MD + 0.15)                                          # la trave murata nella roccia
    with qui(MX, MD, 28):
        z, r, s = HF + 0.62 + 0.80, 0.80, 0.20
        for a, b, ra, rb in ((-s, -s + 0.05, r - 0.06, r), (-s + 0.05, s - 0.05, r, r), (s - 0.05, s, r, r - 0.06)):
            tube(MA, (0.80 + a, z, 0), (0.80 + b, z, 0), ra, rb, seg=30)
        for a in (-s - 0.012, s + 0.012):
            tube(MA, (0.80 + a, z, 0), (0.80 + a * 0.9, z, 0), 0.30, seg=16)
        box(LS, 0.42, 1.18, z - 0.09, z + 0.09, -0.09, 0.09)
        tube(LE, (-0.45, z, 0), (2.62, z - 0.12, 0), 0.055, 0.045, seg=8)                                           # la stanga del mulo
        tube(LE, (2.48, z - 0.115, -0.42), (2.48, z - 0.115, 0.42), 0.035, seg=8)
        for a in (-0.38, 0.38):
            tube(JU, (2.48, z - 0.12, a), (2.60, z - 0.62, a * 0.8), 0.014, seg=5)
        tube(LE, (0.55, z - 0.62, -0.10), (1.05, z - 0.68, -0.62), 0.03, seg=6)                                     # la raschia che rimette la pasta sotto
        box(LE, 0.95, 1.18, z - 0.80, z - 0.62, -0.72, -0.68)


def vite(x, d, z0, z1, r):
    """vite di legno: filetti veri, uno ogni 7 cm."""
    prof, z = [], z0
    while z < z1 - 0.03:
        prof += [(z, r * 0.72), (z + 0.035, r)]
        z += 0.07
    lathe(LE, x, d, 0.0, prof + [(z1, r * 0.72)], seg=9)


def fiscoli(x, d, z, n, seme, r=0.34):
    rnd = random.Random(seme)
    for k in range(n):
        q = r * rnd.uniform(0.95, 1.03)
        lathe(FI, x + rnd.uniform(-0.02, 0.02), d + rnd.uniform(-0.02, 0.02), z + k * 0.07, [(0, q * 0.86), (0.02, q), (0.05, q), (0.072, q * 0.86)], seg=14)
    return z + n * 0.07


def pozzetto(x, d):
    """il pozzetto dove l'olio viene a galla sull'acqua."""
    giro(MA, x, d, [(0.27, HF - 0.05), (0.40, HF - 0.05), (0.38, HF + 0.085), (0.29, HF + 0.085)], 16)
    lathe(OI, x, d, HF, [(-0.03, 0.28), (0.035, 0.28)], seg=16)


def torchio(x, d, gradi, due=True, seme=1):
    """torchio alla calabrese (due viti ferme e la trave che scende) o alla genovese (una vite sola che gira)."""
    with qui(x, d, gradi):
        box(CO, -1.00, 1.00, HF - 0.05, HF + 0.40, -0.48, 0.48)
        box(MA, -0.55, 0.55, HF + 0.40, HF + 0.54, -0.50, 0.56)
        giro(PA, 0, 0, [(0.41, HF + 0.53), (0.475, HF + 0.53), (0.475, HF + 0.545), (0.41, HF + 0.545)], 20)
        box(MA, -0.09, 0.09, HF + 0.34, HF + 0.43, 0.48, 0.74)                                                      # il beccuccio
        box(PA, -0.045, 0.045, HF + 0.43, HF + 0.436, 0.40, 0.735)
        cima = fiscoli(0, 0, HF + 0.545, 9 if due else 11, seme)
        lathe(LS, 0, 0, cima, [(0, 0.36), (0.07, 0.36)], seg=14)
        if due:
            for s in (-1, 1):
                box(LS, s * 0.80 - 0.13, s * 0.80 + 0.13, HF + 0.40, HF + 0.72, -0.13, 0.13)
                vite(s * 0.80, 0, HF + 0.72, HF + 2.40, 0.095)
                lathe(LS, s * 0.80, 0, cima + 0.46, [(0, 0.17), (0.02, 0.19), (0.17, 0.19), (0.19, 0.15)], seg=8)      # la madrevite
            tube(LE, (0.80 - 0.60, cima + 0.55, 0.32), (0.80 + 0.45, cima + 0.55, -0.24), 0.03, seg=6)              # la leva infilata
            box(LE, -1.06, 1.06, cima + 0.16, cima + 0.46, -0.17, 0.17)
            box(LS, -0.22, 0.22, cima + 0.07, cima + 0.16, -0.17, 0.17)
        else:
            for s in (-1, 1):
                box(LS, s * 0.84 - 0.12, s * 0.84 + 0.12, HF + 0.38, HF + 2.45, -0.14, 0.14)
                box(FE, s * 0.84 - 0.13, s * 0.84 + 0.13, HF + 2.05, HF + 2.11, -0.15, 0.15)
            box(LE, -1.06, 1.06, HF + 2.12, HF + 2.42, -0.19, 0.19)
            vite(0, 0, cima + 0.32, HF + 2.62, 0.115)
            lathe(LS, 0, 0, cima + 0.07, [(0, 0.20), (0.03, 0.23), (0.25, 0.23), (0.27, 0.16)], seg=8)
            for a in (0.4, 1.97):
                tube(LE, (-0.75 * math.cos(a), cima + 0.20, -0.75 * math.sin(a)), (0.75 * math.cos(a), cima + 0.20, 0.75 * math.sin(a)), 0.032, seg=6)
        pozzetto(0, 1.02)


def torchi():
    torchio(-2.15, -16.65, 90, True, 1)
    torchio(-2.15, -19.65, 90, True, 2)
    torchio(1.6, -21.80, 0, False, 3)
    z = fiscoli(3.75, -16.0, HF, 7, 8)
    fiscoli(3.98, -16.75, HF, 4, 9)
    lathe(CC, 3.75, -16.0, z, [(0, 0.10), (0.10, 0.15), (0.22, 0.12), (0.27, 0.07), (0.30, 0.09)], seg=12)


# ---- olive, olio, giare -----------------------------------------------------------------------------------------------
def cesta(x, d, z, r, h, pieno=None, manici=True):
    lathe(VN, x, d, z, [(0, r * 0.74), (h * 0.5, r * 0.90), (h * 0.93, r), (h, r * 1.05), (h, r * 0.93), (h * 0.80, r * 0.88)], seg=14)
    if pieno:
        lathe(pieno, x, d, z + h * 0.80, [(0, r * 0.88), (h * 0.12, r * 0.66), (h * 0.18, r * 0.2)], seg=12)
    if manici:
        for s in (-1, 1):
            pts = [(x + s * r * 1.0, z + h * 0.9 + 0.11 * math.sin(t), d + 0.10 * math.cos(t)) for t in (math.pi * k / 4 for k in range(5))]
            for a, b in zip(pts, pts[1:]):
                tube(VN, a, b, 0.012, seg=5)


def sacco(x, d, z, seme, h=0.62):
    rnd = random.Random(seme)
    g = rnd.uniform(0, 180)
    with qui(x, d, g):
        lathe(JU, 0, 0, z, [(0, 0.20), (0.06, 0.27), (h * 0.55, 0.28), (h * 0.86, 0.20), (h * 0.93, 0.07), (h, 0.12), (h + 0.03, 0.10)], seg=12, squash=0.72)
        lathe(LE, 0, 0, z + h * 0.915, [(0, 0.085), (0.02, 0.085)], seg=8, squash=0.72)


def sciave():
    """le celle dove ogni padrone teneva le sue olive, col muretto davanti."""
    for k, (x, h) in enumerate(((7.3, 0.62), (9.5, 0.90), (11.7, 0.35))):
        box(CO, x - 0.95, x + 0.95, HF - 0.05, HF + 0.62, -22.12, -21.90)
        box(CM, x - 0.95, x + 0.95, HF + 0.62, HF + 0.69, -22.15, -21.87)
        cumulo(OL, x, -22.75, 0.86, 0.72, HF, h, 30 + k, 9, 7, 0.45, muro=1)
    cumulo(OL, 8.45, -21.15, 0.62, 0.48, HF, 0.24, 41, 11, 9)
    with qui(8.95, -20.95, 20):
        tube(LE, (0.0, HF + 0.06, 0.55), (0.30, HF + 0.86, -0.90), 0.018, seg=6)                                    # la pala di legno
        box(LE, -0.16, 0.16, HF + 0.02, HF + 0.05, 0.50, 0.92)
    cesta(10.55, -21.25, HF, 0.27, 0.34, OL)
    cesta(10.95, -20.75, HF, 0.25, 0.32, None)
    for x, d, s in ((12.55, -21.0, 1), (12.95, -20.5, 2), (12.62, -20.35, 3)):
        sacco(x, d, HF, s)


GIARA = [(0, 0.19), (0.05, 0.22), (0.30, 0.36), (0.58, 0.43), (0.84, 0.39), (1.02, 0.27), (1.08, 0.24), (1.12, 0.29), (1.18, 0.29), (1.18, 0.21), (1.00, 0.20)]


def giara(x, d, k=1.0, az=0.0, tappo=True):
    lathe(CC, x, d, HF - 0.02, GIARA, k=k, seg=18)
    lathe(PA, x, d, HF + 1.0 * k, [(0, 0.21 * k), (0.03 * k, 0.21 * k)], seg=10)
    if tappo:
        lathe(LE, x, d, HF - 0.02 + 1.18 * k, [(0, 0.31 * k), (0.035, 0.31 * k)], seg=14)
        box(LE, x - 0.05, x + 0.05, HF + 1.19 * k + 0.02, HF + 1.19 * k + 0.07, d - 0.13, d + 0.13)
    with qui(x, d, az):
        for s in (-1, 1):
            pts = [(s * k * (0.36 + 0.13 * math.sin(t)), HF + k * (0.86 + 0.13 * math.cos(t)), 0) for t in (0.2 + 2.6 * i / 5 for i in range(6))]
            for a, b in zip(pts, pts[1:]):
                tube(CC, a, b, 0.025 * k, seg=6)


def pila(x0, x1, d0, d1, h, liquido, z=0.12):
    """vasca di pietra scavata in un pezzo solo."""
    s = 0.13
    box(MA, x0, x1, HF - 0.05, HF + z, d0, d1)
    for a, b, c, e in ((x0, x1, d0, d0 + s), (x0, x1, d1 - s, d1), (x0, x0 + s, d0 + s, d1 - s), (x1 - s, x1, d0 + s, d1 - s)):
        box(MA, a, b, HF + z, HF + h, c, e)
    box(liquido, x0 + s, x1 - s, HF + z, HF + h - 0.17, d0 + s, d1 - s)


def olio():
    for k, (x, s) in enumerate(((-1.15, 1.0), (-0.15, 0.94), (0.85, 1.02), (1.80, 0.90))):
        giara(x, -15.42 - 0.05 * (k % 2), s, 20 * k - 25)
    pila(2.55, 4.05, -15.62, -15.00, 0.72, OI)
    cyl(RA, 2.95, -15.30, HF + 0.42, HF + 0.80, 0.075, 0.075, seg=10)                                              # il misurino che galleggia
    tube(RA, (3.02, HF + 0.78, -15.30), (3.14, HF + 1.02, -15.30), 0.012, seg=5)
    for x, d, k in ((4.25, -20.75, 0.62), (3.75, -21.15, 0.70)):
        giara(x, d, k, 40, False)
    for x, d in ((5.98, -15.25), (6.35, -14.98)):                                                                  # barilotti per portarlo via col mulo
        lathe(LE, x, d, HF, [(0, 0.20), (0.14, 0.235), (0.32, 0.25), (0.50, 0.235), (0.64, 0.20)], seg=14)
        for z in (0.10, 0.50):
            giro(FE, x, d, [(0.21, HF + z), (0.243, HF + z), (0.243, HF + z + 0.035), (0.21, HF + z + 0.035)], 14)


# ---- mulo, fuoco, giaciglio -------------------------------------------------------------------------------------------
def stalla():
    x0, x1, d0, d1 = 18.75, 19.65, -19.9, -16.6
    box(CO, x0, x1, HF - 0.05, HF + 0.50, d0, d1)                                                                  # la mangiatoia
    box(CM, x0, x0 + 0.16, HF + 0.50, HF + 0.84, d0, d1)
    for d in (d0, (d0 + d1) / 2 - 0.08, d1 - 0.16):
        box(CM, x0 + 0.16, x1, HF + 0.50, HF + 0.84, d, d + 0.16)
    cumulo(PG, 19.2, -17.45, 0.42, 0.70, HF + 0.48, 0.42, 51)
    cumulo(PG, 19.2, -19.05, 0.42, 0.70, HF + 0.48, 0.22, 52)
    cumulo(PG, 17.6, -18.2, 1.25, 1.35, HF, 0.09, 53, 11, 11, 0.8)                                                 # la lettiera
    for d in (-17.4, -19.1):
        pts = [(x0 - 0.03 - 0.075 * math.sin(t), HF + 0.66 + 0.075 * math.cos(t) - 0.05, d) for t in (2 * math.pi * k / 8 for k in range(9))]
        for a, b in zip(pts, pts[1:]):
            tube(FE, a, b, 0.010, seg=5)
    # il secchio
    lathe(LE, 18.35, -20.35, HF, [(0, 0.13), (0.28, 0.165), (0.28, 0.145), (0.20, 0.14)], seg=12)
    lathe(BU, 18.35, -20.35, HF + 0.19, [(0, 0.142), (0.01, 0.142)], seg=12)
    pts = [(18.35 + 0.165 * math.cos(t), HF + 0.28 + 0.17 * math.sin(t), -20.35) for t in (math.pi * k / 6 for k in range(7))]
    for a, b in zip(pts, pts[1:]):
        tube(FE, a, b, 0.008, seg=5)


def focolare():
    box(CO, 16.05, 17.95, HF - 0.05, HF + 0.36, -22.35, -20.95)
    box(CM, 16.0, 18.0, HF + 0.36, HF + 0.43, -22.35, -20.90)
    cumulo(FU, 17.0, -21.45, 0.52, 0.38, HF + 0.42, 0.10, 61)
    cumulo(BR, 17.0, -21.45, 0.26, 0.20, HF + 0.49, 0.06, 62, 7, 5)
    for a, b in (((16.62, HF + 0.52, -21.25), (17.20, HF + 0.58, -21.60)), ((17.42, HF + 0.52, -21.30), (16.80, HF + 0.60, -21.62)), ((16.92, HF + 0.55, -21.12), (17.10, HF + 0.62, -21.72))):
        tube(LS, a, b, 0.045, 0.035, seg=7)
    for k in range(3):                                                                                             # lingue di fuoco
        x, d, h = 16.90 + 0.10 * k, -21.48 + 0.05 * (k % 2), (0.24, 0.34, 0.20)[k]
        lathe(FM, x, d, HF + 0.55, [(0, 0.035), (h * 0.3, 0.065), (h * 0.7, 0.03), (h, 0.004)], seg=6)
    z = HF + 0.98                                                                                                  # la caldaia sul treppiede
    lathe(RA, 17.0, -21.45, z, [(0, 0.10), (0.05, 0.22), (0.18, 0.28), (0.34, 0.27), (0.38, 0.30), (0.40, 0.30), (0.40, 0.27), (0.30, 0.26)], seg=16)
    lathe(BU, 17.0, -21.45, z + 0.29, [(0, 0.262), (0.01, 0.262)], seg=14)
    giro(FE, 17.0, -21.45, [(0.27, z + 0.10), (0.30, z + 0.10), (0.30, z + 0.13), (0.27, z + 0.13)], 14)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        tube(FE, (17.0 + 0.28 * math.cos(a), z + 0.12, -21.45 + 0.28 * math.sin(a)), (17.0 + 0.36 * math.cos(a), HF + 0.43, -21.45 + 0.36 * math.sin(a)), 0.013, seg=5)
    for k in range(5):                                                                                             # legna
        tube(LS if k % 2 else LE, (15.25 + 0.03 * k, HF + 0.07 + 0.11 * (k // 3), -20.75 + 0.15 * (k % 3)), (15.95 - 0.02 * k, HF + 0.07 + 0.11 * (k // 3), -20.80 + 0.15 * (k % 3)), 0.06, seg=7)


def giaciglio():
    """la cuccia nella roccia: i frantoiani restavano giu' da ottobre a maggio."""
    box(CO, 15.95, 18.05, HF - 0.05, HF + 0.42, -14.95, -13.85)
    lathe(JU, 17.0, -14.40, HF + 0.42, [(0, 0.88), (0.05, 0.93), (0.13, 0.93), (0.18, 0.86)], seg=20, squash=0.50)
    box(JU, 16.05, 16.42, HF + 0.58, HF + 0.70, -14.72, -14.08)
    with qui(17.45, -14.42, 0):
        prism(CN, [(-0.45, HF + 0.59), (0.38, HF + 0.59), (0.42, HF + 0.64), (0.38, HF + 0.655), (-0.42, HF + 0.655), (-0.48, HF + 0.62)], -0.47, 0.45)
        box(CN, -0.45, 0.40, HF + 0.20, HF + 0.645, -0.52, -0.485)
    # tavolino e sgabelli
    x, d = 15.45, -19.35
    box(LE, x - 0.32, x + 0.32, HF + 0.70, HF + 0.745, d - 0.45, d + 0.45)
    for a in (-0.26, 0.26):
        for b in (-0.38, 0.38):
            box(LS, x + a - 0.03, x + a + 0.03, HF, HF + 0.70, d + b - 0.03, d + b + 0.03)
    lathe(CC, x + 0.10, d + 0.18, HF + 0.745, [(0, 0.055), (0.08, 0.085), (0.17, 0.05), (0.22, 0.045), (0.24, 0.058)], seg=10)
    lathe(CC, x - 0.12, d - 0.10, HF + 0.745, [(0, 0.05), (0.03, 0.12), (0.045, 0.13), (0.035, 0.10)], seg=12)
    lathe(PG, x + 0.12, d - 0.26, HF + 0.745, [(0, 0.10), (0.04, 0.125), (0.08, 0.09), (0.095, 0.03)], seg=10)      # la frisa
    for a, b in ((-0.02, 0.80), (-0.05, -0.82)):
        cyl(LE, x + a, d + b, HF + 0.40, HF + 0.44, 0.17, seg=10)
        for k in range(3):
            t = math.radians(30 + 120 * k)
            tube(LS, (x + a + 0.09 * math.cos(t), HF + 0.41, d + b + 0.09 * math.sin(t)), (x + a + 0.15 * math.cos(t), HF, d + b + 0.15 * math.sin(t)), 0.017, seg=5)


def lucerna(x, d, z, alto):
    """lumiera di ferro appesa alla volta, con la fiammella a olio."""
    tube(FE, (x, z + 0.20, d), (x, alto, d), 0.008, seg=5)
    lathe(FE, x, d, z, [(0, 0.05), (0.02, 0.11), (0.055, 0.13), (0.06, 0.115), (0.03, 0.08)], seg=10)
    for k in range(3):
        a = 2 * math.pi * k / 3
        tube(FE, (x + 0.12 * math.cos(a), z + 0.055, d + 0.12 * math.sin(a)), (x, z + 0.24, d), 0.006, seg=4)
    lathe(FM, x, d, z + 0.045, [(0, 0.018), (0.035, 0.034), (0.075, 0.018), (0.12, 0.003)], seg=7)


def lumi():
    for (x, d), h in zip(LUMI, (3.40, 3.30, 3.05, 2.75)):
        lucerna(x, d, HF + 2.12, HF + h)
    # la croce e l'anno, sulla pietra lisciata sopra l'uscita
    with qui(XS, -14.02, 180):
        box(CM, -0.42, 0.42, HF + 2.42, HF + 2.92, -0.35, 0.20)
        kit.inscription("+ 1718 +", -0.34, 0.34, HF + 2.67, 0.15, 0.206, LT, 2)


# ---- scala ------------------------------------------------------------------------------------------------------------
def scala():
    for k in range(1, NS):
        z, d = AIA - k * AL, DS - (k - 1) * PD
        box(CO if k < 5 else PV, XS - SW - 0.14, XS + SW + 0.14, max(HF - 0.1, z - 0.55), z, d - PD - (0.03 if k < NS - 1 else 0.0), d)
    # muro in fondo, con l'arco che entra nella roccia
    x0, x1, r, zi = XS - SW - 0.10, XS + SW + 0.10, 0.74, HF + 1.52
    for a, b in ((x0, XS - r), (XS + r, x1)):
        box(CO, a, b, HF - 0.05, zi, DF - 0.12, DF + 0.05)
    scultura.arco_muro(CO, XS, zi, r, x0, x1, 0.0, DF - 0.12, DF + 0.05, 12)
    kit.arch_band(CM, XS, zi, r + 0.20, r + 0.20, 0.20, DF + 0.05, DF + 0.11, 11)
    for s in (-1, 1):
        for k in range(4):
            w = 0.24 if k % 2 else 0.17
            box(CM, *sorted((XS + s * r, XS + s * min(r + w, SW + 0.05))), HF + 0.38 * k, HF + 0.38 * (k + 1) - 0.012, DF + 0.05, DF + 0.11)
    # corrimano di ferro sul lato della roccia
    a, b = (XS + SW - 0.13, AIA + 0.90, DS - 0.25), (XS + SW - 0.13, HF + 0.95, DB - 0.10)
    tube(FE, a, b, 0.017, seg=6)
    for t in (0.03, 0.27, 0.51, 0.75, 0.98):
        q = [m + (n - m) * t for m, n in zip(a, b)]
        tube(FE, (q[0], q[1], q[2]), (XS + SW + 0.12, q[1] - 0.05, q[2]), 0.011, seg=5)


def parapetti():
    g, c = 0.32, AIA + 0.86
    for x0, x1, d0, d1 in ((XS - SW - g, XS - SW + 0.02, DF - 0.05, DS + 0.30), (XS + SW - 0.02, XS + SW + g, DF - 0.05, DS + 0.30), (XS - SW - g, XS + SW + g, DF - g, DF - 0.02)):
        box(CO, x0, x1, -0.35, c, d0, d1)
        box(CM, x0 - 0.05, x1 + 0.05, c, c + 0.10, d0 - 0.05, d1 + 0.05)
    # l'arco di testa, con la scritta
    d0, d1, r, zi, zt = DS + 0.30, DS + 0.78, SW - 0.02, 2.12, 3.42
    x0, x1 = XS - SW - 0.52, XS + SW + 0.52
    for a, b in ((x0, XS - r), (XS + r, x1)):
        box(CO, a, b, -0.35, zi, d0, d1)
        box(CM, a - (0.05 if a == x0 else 0.015), b + (0.05 if b == x1 else 0.015), zi - 0.14, zi, d0 - 0.05, d1 + 0.05)
        box(CM, a - (0.06 if a == x0 else 0.015), b + (0.06 if b == x1 else 0.015), AIA - 0.02, AIA + 0.32, d0 - 0.06, d1 + 0.06)
    scultura.arco_muro(CO, XS, zi, r, x0, x1, zt, d0, d1, 14)
    for d in ((d1, d1 + 0.05), (d0 - 0.05, d0)):
        kit.arch_band(CM, XS, zi, r + 0.19, r + 0.19, 0.19, *d, 13)
        box(CM, XS - 0.11, XS + 0.11, zi + r - 0.03, zi + r + 0.30, d[0] - 0.02 * (d[0] < d0), d[1] + 0.03 * (d[0] >= d1))
    wedge(CM, x0 - 0.12, x1 + 0.12, [(d0 - 0.14, zt + 0.08), (d0 - 0.03, zt - 0.04), (d1 + 0.03, zt - 0.04), (d1 + 0.14, zt + 0.08), (d1 + 0.14, zt + 0.15), (d0 - 0.14, zt + 0.15)])
    prism(CM, [(XS - 1.10, zt + 0.15), (XS + 1.10, zt + 0.15), (XS, zt + 0.62)], d0 + 0.06, d1 - 0.06)
    for x in (x0 + 0.16, x1 - 0.16):
        lathe(CM, x, (d0 + d1) / 2, zt + 0.15, [(0, 0.10), (0.06, 0.07), (0.10, 0.07), (0.20, 0.13), (0.30, 0.10), (0.38, 0.03)], seg=10)
    tube(FE, (XS, zt + 0.55, (d0 + d1) / 2), (XS, zt + 1.10, (d0 + d1) / 2), 0.018, seg=6)
    tube(FE, (XS - 0.15, zt + 0.92, (d0 + d1) / 2), (XS + 0.15, zt + 0.92, (d0 + d1) / 2), 0.015, seg=6)


def lucernario():
    """la vera sopra la macina: di fuori sembra un pozzo, con la grata."""
    n = 22
    giro(CM, MX, MD, [(RL, -0.45), (RL + 0.30, -0.45), (RL + 0.30, AIA + 0.62), (RL, AIA + 0.62)], n)
    giro(CM, MX, MD, [(RL - 0.03, AIA + 0.62), (RL + 0.36, AIA + 0.62), (RL + 0.38, AIA + 0.67), (RL + 0.36, AIA + 0.76), (RL - 0.01, AIA + 0.76), (RL - 0.04, AIA + 0.71)], n)
    giro(CM, MX, MD, [(RL + 0.28, AIA - 0.02), (RL + 0.44, AIA - 0.02), (RL + 0.44, AIA + 0.10), (RL + 0.28, AIA + 0.13)], n)
    z = AIA + 0.72
    for k in range(-3, 4):
        w = math.sqrt(max(0.0, (RL + 0.02) ** 2 - (k * 0.155) ** 2))
        tube(FE, (MX - w, z, MD + k * 0.155), (MX + w, z, MD + k * 0.155), 0.012, seg=5)
        tube(FE, (MX + k * 0.155, z - 0.018, MD - w), (MX + k * 0.155, z - 0.018, MD + w), 0.012, seg=5)


# ---- cortile ----------------------------------------------------------------------------------------------------------
GIU = lambda x, d, h: (x, -d, h)
AIAP = [(4.85, -2.45), (17.30, -2.45), (17.30, -13.30), (15.20, -14.20), (14.80, -15.40), (14.80, -21.80), (14.40, -22.20), (5.25, -22.20), (4.85, -21.80)]


def tondo(r, n=20):
    return [(MX + r * math.cos(2 * math.pi * k / n), MD + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def lastrico():
    """sopra la scala il terreno non c'e': l'aia la porta il modello. Il resto del cortile e' solo dipinto, il terreno sotto c'e'."""
    buco = [(XS - SW - 0.05, DS), (XS + SW + 0.05, DS), (XS + SW + 0.05, DF - 0.05), (XS - SW - 0.05, DF - 0.05)]
    scultura.solido(CH, AIAP, [(buco, None), (tondo(RL + 0.02), None)], -0.40, AIA, GIU)
    corte = [(-3.95, P0 + 0.02), (4.85, P0 + 0.02), (4.85, -14.3), (3.0, -15.0), (-2.6, -15.0), (-4.9, -14.0)]
    scultura.solido(CH, corte, [], -0.30, 0.035, GIU)
    box(CM, XP - RP, XP + RP, -0.30, 0.045, P0 - 0.10, P1 + 0.45)                                                  # la soglia
    for x in (XP - 0.95, XP + 0.95):                                                                               # le guide dei carri
        box(MA, x - 0.17, x + 0.17, -0.30, 0.042, -13.6, P0 - 0.10)


def ombra():
    """una lastra nascosta nella roccia sopra le sale: fa ombra al sole anche dove il terreno non la fa."""
    scultura.solido(BU, [(-3.7, -14.0), (8.4, -14.0), (8.4, -5.0), (10.6, -5.0), (10.6, -14.0), (20.1, -14.0), (20.1, -23.6), (-3.7, -23.6)],
                    [([(XS - SW - 0.06, DS - 0.02), (XS + SW + 0.06, DS - 0.02), (XS + SW + 0.06, DF - 0.02), (XS - SW - 0.06, DF - 0.02)], None), (tondo(RL + 0.06), None)], -0.76, -0.70, GIU)


def portale():
    x0, x1 = -4.25, 4.98
    for a, b in ((x0, XP - RP), (XP + RP, x1)):
        box(CO, a, b, -0.40, ZP, P0, P1)
    scultura.arco_muro(CO, XP, ZP, RP, x0, x1, ALTO, P0, P1, 20)
    # bugne: spalle e ghiera a conci alterni
    for s in (-1, 1):
        for k in range(6):
            w, h = (0.62, 0.44)[k % 2], (ZP - 0.10) / 6
            a = sorted((XP + s * RP, XP + s * (RP + w)))
            box(CM, a[0], a[1], 0.02 + h * k, 0.02 + h * (k + 1) - 0.022, P1 - 0.01, P1 + (0.10, 0.07)[k % 2])
        a = sorted((XP + s * (RP - 0.02), XP + s * (RP + 0.70)))
        box(CM, a[0], a[1], ZP - 0.12, ZP + 0.03, P1 - 0.01, P1 + 0.15)
        lathe(MA, XP + s * (RP + 0.24), P1 + 0.27, -0.05, [(0, 0.20), (0.55, 0.17), (0.72, 0.11), (0.78, 0.04)], seg=12)      # paracarri
    n = 15
    for k in range(n):
        if k == n // 2:
            continue
        t0, t1 = math.pi * k / n + 0.006, math.pi * (k + 1) / n - 0.006
        R = RP + (0.60 if k % 2 == 0 else 0.46)
        pt = [(XP + R * math.cos(t), ZP + 0.03 + R * math.sin(t)) for t in (t0, (t0 + t1) / 2, t1)] + [(XP + RP * math.cos(t), ZP + RP * math.sin(t)) for t in (t1, (t0 + t1) / 2, t0)]
        prism(CM, pt, P1 - 0.01, P1 + (0.10 if k % 2 == 0 else 0.07))
    z = ZP + RP                                                                                                    # chiave con l'anno
    prism(CM, [(XP - 0.20, z - 0.05), (XP + 0.20, z - 0.05), (XP + 0.29, z + 0.70), (XP - 0.29, z + 0.70)], P1 - 0.01, P1 + 0.17)
    kit.inscription("1718", XP - 0.17, XP + 0.17, z + 0.36, 0.14, P1 + 0.176, LT, 2)
    # cornice, fastigio con la scritta, pigne
    wedge(CM, x0, x1, [(P0 - 0.10, ALTO + 0.02), (P0, ALTO - 0.08), (P1, ALTO - 0.08), (P1 + 0.14, ALTO + 0.02), (P1 + 0.18, ALTO + 0.12), (P0 - 0.12, ALTO + 0.12)])
    a, b = P0 + 0.12, P1 - 0.10
    prism(CO, [(XP - 1.75, ALTO + 0.12), (XP + 1.75, ALTO + 0.12), (XP + 1.55, ALTO + 0.80), (XP + 0.95, ALTO + 1.00), (XP, ALTO + 1.12), (XP - 0.95, ALTO + 1.00), (XP - 1.55, ALTO + 0.80)], a, b)
    for q, w in (((-1.75, 0.12), (-1.55, 0.80)), ((-1.55, 0.80), (-0.95, 1.00)), ((-0.95, 1.00), (0, 1.12)), ((0, 1.12), (0.95, 1.00)), ((0.95, 1.00), (1.55, 0.80)), ((1.55, 0.80), (1.75, 0.12))):
        g = [(XP + q[0], ALTO + q[1]), (XP + w[0], ALTO + w[1])]
        dx, dz = g[1][0] - g[0][0], g[1][1] - g[0][1]
        ln = math.hypot(dx, dz)
        o = (-dz / ln * 0.09, dx / ln * 0.09)
        prism(CM, [g[0], g[1], (g[1][0] + o[0], g[1][1] + o[1]), (g[0][0] + o[0], g[0][1] + o[1])], a - 0.05, b + 0.07)
    box(CM, XP - 1.22, XP + 1.22, ALTO + 0.27, ALTO + 0.74, b - 0.01, b + 0.035)
    kit.inscription("FRANTOIO IPOGEO", XP - 1.12, XP + 1.12, ALTO + 0.505, 0.20, b + 0.041, LT, 3)
    for x in (-3.55, 4.30):
        box(CM, x - 0.19, x + 0.19, ALTO + 0.12, ALTO + 0.30, (P0 + P1) / 2 - 0.19, (P0 + P1) / 2 + 0.19)
        lathe(CM, x, (P0 + P1) / 2, ALTO + 0.30, [(0, 0.11), (0.05, 0.08), (0.10, 0.08), (0.18, 0.19), (0.32, 0.20), (0.48, 0.13), (0.60, 0.03)], seg=12)
    # i battenti, aperti contro il muro
    for s in (-1, 1):
        fuori, dentro_ = XP + s * (RP + 2.05), XP + s * (RP + 0.02)
        a, b = sorted((fuori, dentro_))
        curva = [(XP + s * (RP + 0.02 + RP * (1 - math.cos(t)) * 0.98 * 0.95), ZP + RP * 0.95 * math.sin(t)) for t in (math.pi / 2 * k / 7 for k in range(8))]
        pt = [(a, 0.10), (b, 0.10)] + (curva[::-1] if s > 0 else curva)
        prism(LE, pt, P0 - 0.17, P0 - 0.10)
        for z in (0.45, 1.45, 2.45):
            box(LS, a + 0.03, b - 0.03, z, z + 0.16, P0 - 0.22, P0 - 0.17)
            for k in range(5):
                x = a + 0.18 + k * (b - a - 0.36) / 4
                box(FE, x - 0.025, x + 0.025, z + 0.055, z + 0.105, P0 - 0.235, P0 - 0.22)


def casotto():
    x0, x1, d0, d1 = CX0, CX1, CD0, CD1
    dm, w = (d0 + d1) / 2, (d1 - d0) / 2
    with qui(x0, dm, -90):                                              # la facciata guarda il pozzo della scala; x va verso la via
        porta = [(-1.42, 0.06), (-0.38, 0.06), (-0.38, 2.02)] + arc_pts(-0.90, 2.02, 0.52, 0.52, 0, math.pi, 9)[1:-1] + [(-1.42, 2.02)]
        fin = [(0.62, 1.10), (1.32, 1.10), (1.32, 2.05), (0.62, 2.05)]
        scultura.solido(CA, [(-w, -0.30), (w, -0.30), (w, CZ), (-w, CZ)], [(porta, -0.22), (fin, -0.20)], -0.30, 0.0)
        prism(VE, [(x * 0.985 - 0.0135, z) for x, z in porta], -0.23, -0.17)
        for x in (-1.16, -0.64):
            for a, b in ((0.22, 1.00), (1.14, 1.92)):
                box(VE, x - 0.18, x + 0.18, a, b, -0.18, -0.145)
        box(BU, -0.915, -0.885, 0.06, 2.5, -0.18, -0.164)
        box(FE, -0.80, -0.75, 1.02, 1.10, -0.18, -0.12)
        box(BU, 0.62, 1.32, 1.10, 2.05, -0.21, -0.185)
        for x in (0.79, 0.97, 1.15):
            tube(FE, (x, 1.08, -0.09), (x, 2.07, -0.09), 0.012, seg=5)
        for z in (1.40, 1.74):
            tube(FE, (0.60, z, -0.09), (1.34, z, -0.09), 0.012, seg=5)
        for s in (-1, 1):
            box(CM, *sorted((-0.90 + s * 0.52, -0.90 + s * 0.72)), 0.05, 2.02, -0.02, 0.05)
        kit.arch_band(CM, -0.90, 2.02, 0.72, 0.72, 0.20, -0.02, 0.05, 10)
        box(CM, 0.50, 1.44, 0.98, 1.10, -0.02, 0.09)
        box(CM, 0.52, 1.42, 2.05, 2.21, -0.02, 0.05)
        box(CH, -1.60, -0.20, 0.0, 0.14, -0.10, 0.42)
        # panca di pietra sotto la finestra
        box(CM, 0.30, 1.95, 0.40, 0.50, 0.0, 0.42)
        for x in (0.45, 1.65):
            box(CO, x, x + 0.18, 0.0, 0.40, 0.02, 0.36)
    box(CA, x0 + 0.30, x1, -0.30, CZ, d0, d1)
    box(CO, x0 - 0.035, x1 + 0.02, -0.30, 0.42, d0 - 0.035, d1)                                                    # zoccolo
    b, h = 0.24, 0.42
    for a in ((x0, x1, d0, d0 + b), (x0, x1, d1 - b, d1), (x0, x0 + b, d0 + b, d1 - b)):
        if a[2] == d0:
            a = (x0, x1 - 1.05, d0, d0 + b)                             # dalla parte della scala resta aperto
        box(CA, a[0], a[1], CZ, CZ + h, a[2], a[3])
        box(CM, a[0] - 0.05, a[1] + 0.05, CZ + h, CZ + h + 0.07, a[2] - 0.05, a[3] + 0.05)
    wedge(CM, x0 - 0.10, x1, [(d0 - 0.10, CZ - 0.02), (d0, CZ - 0.12), (d0, CZ + 0.05), (d0 - 0.10, CZ + 0.05)])
    with qui(x0, dm, -90):
        wedge(CM, -w - 0.10, w, [(0.10, CZ - 0.02), (0.0, CZ - 0.12), (0.0, CZ + 0.05), (0.10, CZ + 0.05)])
        lathe(CC, 1.55, 0.06, CZ - 0.32, [(0, 0.05), (0.02, 0.06), (0.10, 0.06), (0.12, 0.04)], seg=8)
    # la scala per il terrazzo
    n = 17
    for k in range(n):
        a = 12.60 + 0.265 * k
        box(CO if k else CM, a, 17.10, -0.05 if k == 0 else 0.05 + (k - 0) * (CZ - 0.05) / n - 0.02, 0.05 + (k + 1) * (CZ - 0.05) / n, d0 - 1.0, d0 - 0.03)
    # il fumaiolo del focolare, in mezzo all'erba
    x, d = 17.0, -22.7
    box(CO, x - 0.38, x + 0.38, -0.40, 1.35, d - 0.38, d + 0.38)
    box(CM, x - 0.46, x + 0.46, 1.35, 1.45, d - 0.46, d + 0.46)
    for a in (-1, 1):
        for c in (-1, 1):
            box(CO, *sorted((x + a * 0.36, x + a * 0.18)), 1.45, 1.80, *sorted((d + c * 0.36, d + c * 0.18)))
    box(FU, x - 0.17, x + 0.17, 1.44, 1.80, d - 0.17, d + 0.17)
    prism(CM, [(x - 0.48, 1.80), (x + 0.48, 1.80), (x + 0.44, 1.88), (x, 2.12), (x - 0.44, 1.88)], d - 0.46, d + 0.46)


def pietra(x, d, z, gradi, inc, r=0.72, s=0.17):
    """una macina a riposo: ruota col buco quadrato, appoggiata a un muro (inc = gradi di pendenza)."""
    with qui(x, d, gradi):
        c, q = math.cos(math.radians(inc)), math.sin(math.radians(inc))
        asse = lambda t, u=0.0: (0.0 + 0 * u, z + r * c + t * q + u * c, t * c - u * q)
        for a, b, ra, rb in ((-s, -s + 0.04, r - 0.05, r), (-s + 0.04, s - 0.04, r, r), (s - 0.04, s, r, r - 0.05)):
            tube(MA, asse(a), asse(b), ra, rb, seg=26)
        tube(BU, asse(s - 0.02), asse(s + 0.004), 0.13, seg=4)


def fuori():
    pietra(6.35, -3.02, AIA, 180, 12)
    pietra(7.75, -2.98, AIA, 180, 10, 0.66, 0.16)
    # un'altra fa da tavolo
    lathe(MA, 15.9, -10.6, AIA, [(0, 0.30), (0.52, 0.27)], seg=12)
    lathe(MA, 15.9, -10.6, AIA + 0.52, [(0, 0.70), (0.04, 0.76), (0.24, 0.76), (0.28, 0.71)], seg=26)
    for a in (35, 145, 250):
        lathe(CO, 15.9 + 1.18 * math.cos(math.radians(a)), -10.6 + 1.18 * math.sin(math.radians(a)), AIA, [(0, 0.24), (0.42, 0.21), (0.46, 0.18)], seg=8)
    # l'abbeveratoio contro la casa di levante
    x0, x1, d0, d1, s = -4.20, -3.55, -10.6, -8.8, 0.10
    box(CM, x0, x1, 0.0, 0.32, d0, d1)
    for a in ((x0, x1, d0, d0 + s), (x0, x1, d1 - s, d1), (x0, x0 + s, d0 + s, d1 - s), (x1 - s, x1, d0 + s, d1 - s)):
        box(CM, a[0], a[1], 0.32, 0.66, a[2], a[3])
    box(BU, x0 + s, x1 - s, 0.30, 0.55, d0 + s, d1 - s)
    cesta(6.95, -4.15, AIA, 0.28, 0.36, OL)
    cesta(7.62, -4.05, AIA, 0.25, 0.33, None)


# ---- collisioni -------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *a: box(CO, *a)
    buco = [(XS - SW - 0.05, DS), (XS + SW + 0.05, DS), (XS + SW + 0.05, DF - 0.05), (XS - SW - 0.05, DF - 0.05)]
    scultura.solido(CO, AIAP, [(buco, None)], -0.40, AIA, GIU)
    b(-3.7, 20.1, HF - 0.3, HF, -23.7, DB + 0.05)
    for k in range(1, NS):
        z, d = AIA - k * AL, DS - (k - 1) * PD
        b(XS - SW - 0.10, XS + SW + 0.10, max(HF - 0.1, z - 0.40), z, d - PD - 0.02, d)
    # scala: arco in fondo, parapetti, arco di testa
    for s in (-1, 1):
        b(*sorted((XS + s * 0.74, XS + s * (SW + 0.1))), HF, HF + 2.3, DF - 0.12, DF + 0.05)
        b(*sorted((XS + s * (SW - 0.02), XS + s * (SW + 0.32))), -0.35, AIA + 0.96, DF - 0.05, DS + 0.30)
        b(*sorted((XS + s * (SW - 0.02), XS + s * (SW + 0.52))), -0.35, 2.8, DS + 0.30, DS + 0.78)
    b(XS - SW - 0.52, XS + SW + 0.52, 2.95, 3.6, DS + 0.30, DS + 0.78)
    b(XS - SW - 0.32, XS + SW + 0.32, -0.35, AIA + 0.96, DF - 0.32, DF - 0.02)
    b(XS - SW - 0.05, XS + SW + 0.05, HF + 2.28, -0.30, DF - 0.12, DF + 0.05)
    cyl(CO, MX, MD, -0.10, AIA + 0.76, RL + 0.36, seg=12)
    # portale
    x0, x1 = -4.25, 4.98
    for a, c in ((x0, XP - RP), (XP + RP, x1)):
        b(a, c, -0.40, ZP, P0 - 0.22, P1 + 0.08)
    scultura.arco_muro(CO, XP, ZP, RP, x0, x1, ALTO + 0.2, P0, P1, 6)
    b(XP - 1.6, XP + 1.6, ALTO, ALTO + 1.0, P0, P1)
    for s in (-1, 1):
        cyl(CO, XP + s * (RP + 0.24), P1 + 0.27, -0.05, 0.75, 0.19, seg=6)
    # casotto, scala del terrazzo, fumaiolo
    b(CX0, CX1, -0.30, CZ, CD0, CD1)
    for a in ((CX0, CX1 - 1.05, CD0, CD0 + 0.24), (CX0, CX1, CD1 - 0.24, CD1), (CX0, CX0 + 0.24, CD0, CD1)):
        b(a[0], a[1], CZ, CZ + 0.49, a[2], a[3])
    n = 17
    for k in range(n):
        b(12.60 + 0.265 * k, 17.10, -0.05, 0.05 + (k + 1) * (CZ - 0.05) / n, CD0 - 1.0, CD0 + 0.02)
    b(CX0 - 0.42, CX0, 0.0, 0.50, -4.51, -2.86)
    b(16.55, 17.45, -0.40, 2.0, -23.15, -22.25)
    # cose nel cortile
    b(5.55, 8.45, 0.0, 1.35, -3.35, -2.5)
    cyl(CO, 15.9, -10.6, 0.0, AIA + 0.80, 0.74, seg=10)
    b(-4.25, -3.55, 0.0, 0.66, -10.6, -8.8)
    # sotto: macina, torchi, sciave, giare, mangiatoia, focolare
    cyl(CO, MX, MD, HF - 0.05, HF + 0.75, 1.55, seg=14)
    cyl(CO, MX, MD, HF + 0.70, HF + 2.2, 0.95, seg=8)
    for x, d, g in ((-2.15, -16.65, 90), (-2.15, -19.65, 90), (1.6, -21.80, 0)):
        with qui(x, d, g):
            b(-1.0, 1.0, HF - 0.05, HF + 2.4, -0.50, 0.56)
    for x in (7.3, 9.5, 11.7):
        b(x - 0.95, x + 0.95, HF - 0.05, HF + 1.0, -22.6, -21.88)
    b(-1.6, 2.2, HF, HF + 1.2, -15.85, -14.9)
    b(2.55, 4.05, HF, HF + 0.72, -15.62, -14.9)
    b(3.4, 4.3, HF, HF + 0.6, -17.1, -15.65)
    b(12.3, 13.3, HF, HF + 0.6, -21.4, -20.05)
    b(5.7, 6.6, HF, HF + 0.62, -15.5, -14.6)
    b(18.75, 19.8, HF, HF + 0.84, -19.9, -16.6)
    b(16.0, 18.0, HF, HF + 1.35, -22.4, -20.9)
    b(15.95, 18.05, HF, HF + 0.62, -14.95, -13.7)
    b(15.13, 15.77, HF, HF + 0.75, -19.80, -18.90)
    b(3.4, 4.6, HF, HF + 0.75, -21.5, -20.4)
    b(15.2, 16.0, HF, HF + 0.3, -20.95, -20.4)


def urti_fine(nome):
    """collisioni: i pezzi chiusi si girano in fuori da soli, la pelle della roccia ha gia' il verso giusto."""
    scultura.collisioni_fine(nome)
    ob = bpy.data.objects[nome]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    v, t = cave(0.25, 1150, 0.0)
    vv = [bm.verts.new(p) for p in v]
    for q in t:
        bm.faces.new([vv[i] for i in q])
    bm.to_mesh(ob.data)
    bm.free()
    ob["versi_giusti"] = True


# ---- texture ----------------------------------------------------------------------------------------------------------
def scavata(nome, seme, forza=1.0, n=256):
    """roccia tagliata a mano: colpi di piccone corti e obliqui, a file, su una pietra a grana grossa con conchiglie e venature."""
    rng = np.random.default_rng(seme)
    k = 1 + 0.16 * (nebbia(rng, n, 1.7) - 0.5) + 0.10 * (nebbia(rng, n, 1.0) - 0.5) + rng.normal(0, 0.022, (n, n))
    y, x = np.mgrid[0:n, 0:n].astype(float)
    segni = np.zeros((n, n))
    for riga in range(11):
        for _ in range(26):
            cx, cy = rng.uniform(0, n), (riga + rng.uniform(0.15, 0.85)) * n / 11
            a, l = math.radians(rng.uniform(52, 74)), rng.uniform(7, 15)
            dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2
            u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            m = np.clip(1 - np.abs(u) / l, 0, 1) ** 0.5
            segni += m * (np.exp(-(w / 1.1) ** 2) * -1.0 + np.exp(-((w - 2.2) / 1.3) ** 2) * 0.65) * rng.uniform(0.5, 1.0)
    k = k + 0.13 * forza * np.clip(segni, -1.4, 1.2)
    k = k * (1 - 0.20 * np.clip((nebbia(rng, n, 0.8) - 0.955) / 0.03, 0, 1))
    t = np.array(kit.COLORS[nome]) * k[..., None]
    m = np.clip((nebbia(rng, n, 2.0) - 0.62) / 0.3, 0, 1)[..., None] * 0.30
    return t * (1 - m) + np.array(kit.COLORS[nome]) * np.array((0.80, 0.74, 0.62)) * m


def chianche(nome, n=256):
    """lastre di pietra a correre, di misure diverse, lisce e macchiate."""
    rng = np.random.default_rng(77)
    y, x = np.mgrid[0:n, 0:n]
    t, righe = np.zeros((n, n)), [0, 30, 68, 98, 140, 172, 214, n]
    fuga = np.zeros((n, n), bool)
    for a, b in zip(righe, righe[1:]):
        c, o = [0], int(rng.integers(0, n))
        while c[-1] < n - 60:
            c.append(c[-1] + int(rng.integers(34, 62)))
        c.append(n)
        for p, q in zip(c, c[1:]):
            m = (y >= a) & (y < b) & (((x + o) % n) >= p) & (((x + o) % n) < q)
            t[m] = rng.uniform(-0.09, 0.08)
            fuga |= m & (((x + o) % n) < p + 2)
        fuga |= (y >= a) & (y < a + 2)
    k = 1 + t + 0.12 * (nebbia(rng, n, 1.6) - 0.5) + rng.normal(0, 0.016, (n, n))
    k = np.where(fuga, k * 0.66, k)
    return np.array(kit.COLORS[nome]) * k[..., None]


def punti(nome, seme, chiari, n=128, quanti=420, r=(3.0, 4.6)):
    """olive: tante palline ovali con la luce sopra."""
    rng = np.random.default_rng(seme)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * 0.45
    y, x = np.mgrid[0:n, 0:n].astype(float)
    for _ in range(quanti):
        cx, cy, a, q = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, math.pi), rng.uniform(*r)
        dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2
        u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        s = 1 - (u / (q * 1.35)) ** 2 - (w / q) ** 2
        m = s > 0
        c = np.array(chiari[int(rng.integers(len(chiari)))])
        t[m] = (c * (0.62 + 0.55 * s[..., None] + 0.05 * dy[..., None] / q))[m]
    return t


def intreccio(nome, seme, passo=8, n=64):
    y, x = np.mgrid[0:n, 0:n]
    rng = np.random.default_rng(seme)
    s = np.where((x // passo + y // passo) % 2 == 0, np.sin((x % passo + 0.5) / passo * math.pi), np.sin((y % passo + 0.5) / passo * math.pi))
    return np.array(kit.COLORS[nome]) * (0.60 + 0.58 * s + rng.normal(0, 0.05, (n, n)))[..., None]


def texture():
    r = lambda v, p=0.006, n=64: ("rumore", n, v, p)
    leg = lambda f, c: ("colature", 64, f, c)
    im = scultura.pietre_texture(FILE, 18, {
        PV: ("rumore", 256, 0.10, 0.010), PO: ("rumore", 128, 0.14, 0.03), CA: ("rumore", 128, 0.030, 0.0006), CO: ("conci", 256, 8, 4, 0.085, 0.72, 0.10, 0.02), CM: ("rumore", 128, 0.055, 0.003),
        LE: leg(0.32, (0.24, 0.155, 0.095)), LS: leg(0.32, (0.15, 0.10, 0.065)), MA: ("rumore", 128, 0.085, 0.030), PA: r(.16, .03), OI: r(.05, .0), CC: r(.09, .008), FE: r(.12), RA: r(.16, .03),
        PG: ("colature", 64, .40, (0.52, 0.40, 0.17)), FM: r(.02, 0), BR: r(.35, .12), VE: leg(0.26, (0.33, 0.42, 0.33)), LT: r(.05, 0), CN: r(.10, .02), BU: r(.05, 0)})
    dip = lambda m, t: roccia.immagine(m, t, os.path.join(kit.HERE, "textures"))
    for m, seme, forza in ((RO, 3, 1.0), (RU, 4, 0.9), (FG, 3, 0.9), (FU, 5, 0.9)):
        im[m] = dip(m, scavata(m, seme, forza))
    im[CH] = dip(CH, chianche(CH))
    im[OL] = dip(OL, punti(OL, 6, ((0.27, 0.27, 0.12), (0.20, 0.13, 0.13), (0.13, 0.095, 0.11), (0.36, 0.36, 0.16))))
    im[FI], im[JU], im[VN] = dip(FI, intreccio(FI, 1, 8)), dip(JU, intreccio(JU, 2, 4)), dip(VN, intreccio(VN, 3, 16))
    return im


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    for f in (rocce, macina, torchi, sciave, olio, stalla, focolare, giaciglio, lumi, scala, parapetti, lucernario, lastrico, ombra, portale, casotto, fuori):
        f()
    solo_urto(urti)
    # da lontano sotto terra non si vede niente: un tappo scuro nella scala e nel lucernario
    for q in ([(XS - SW - 0.1, DS), (XS + SW + 0.1, DS), (XS + SW + 0.1, DF - 0.05), (XS - SW - 0.1, DF - 0.05)], tondo(RL + 0.04, 10)):
        scultura.lontano(BU, [(x, -d, -0.55) for x, d in q], [list(range(len(q)))])
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_sotto"], ob["lod1_via"] = 0.12, -0.5, ",".join((OL, OI))
    ob["lod1_fermi"] = ",".join((CO, CA, CH, CM, LT, VE, BU))
    for _, v, f in scultura._LONTANO:                                   # i tappi guardano in su
        a, b, c = (np.array(v[i]) for i in f[0][:3])
        if np.cross(b - a, c - a)[2] < 0:
            f[:] = [q[::-1] for q in f]
    scultura.lontano_fine(ob, ID + "_lontano")
    if not bozza:
        occhi = [(x, -d, HF + z) for x, d in ((9.5, -14.8), (7.0, -15.2), (12.2, -15.6), (6.3, -18.6), (12.8, -18.0), (8.4, -20.6), (10.6, -20.4), (5.0, -18.0), (2.9, -17.2), (0.4, -17.4), (0.6, -19.6),
                                              (3.0, -19.8), (13.9, -17.6), (15.4, -17.2), (16.9, -16.0), (17.4, -19.0), (16.0, -20.3), (-0.6, -18.2), (12.0, -21.0)) for z in (0.6, 1.7, 2.3)]
        occhi += [(XS, -d, z) for d, z in ((-6.0, 1.6), (-8.0, 0.0), (-10.0, -1.4), (-12.6, -3.2), (-13.0, -4.0), (-14.0, -3.6))]
        occhi += [(XS, -DF - 0.2, 1.0), (XS, -DS - 0.3, 2.2), (0.4, 5.0, 2.0), (0.4, -4.0, 1.6), (11.6, 9.0, 1.7), (15.0, 9.5, 1.7), (15.0, 4.8, 5.0), (7.0, 5.0, 1.5)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi, suolo=-9, tieni=lambda c: -0.77 < c.z < -0.69, gira=False))
    urti_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
