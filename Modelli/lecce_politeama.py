"""
Teatro Politeama Greco di Lecce (1884) su Viale XXV Luglio: la facciata bassa coi pilastri a bugne fini, l'arcone con la lunetta dipinta, i portoni verdi a
borchie, lo zoccolo verde a buccia rustica, le quattro lanterne di ferro e le bacheche delle locandine; dietro, il frontone del foyer, la sala a ferro di
cavallo con le gallerie e la torre del palcoscenico.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_politeama.blend --python Modelli/lecce_politeama.py [-- bozza]
    blender -b Modelli/lecce_politeama.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto della facciata con le macchine ricostruite insieme, la pianta di OpenStreetMap, la Carta Tecnica, le foto aeree di tre anni
(Tools/sorgenti/lecce_politeama/). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = asse del portone, positivo a destra di chi guarda, verso il castello), d verso il viale (0 = filo del muro), z dal marciapiede.
La facciata è appena concava: oltre X0 i due capi vengono in fuori, e `capo(s)` ci porta il piano di lavoro.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import melpignano_palazzo_marchesale as mpm  # noqa: E402
import scultura  # noqa: E402
from corigliano_torre_orologio import LAT, nebbia  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import box, disc, lathe, prism, tube, wedge  # noqa: E402
from lecce_torre_parco import cespuglio  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, curva, lastra, nastro, posa, sagoma, scolpisci, solido, su_faccia, viso, volto  # noqa: E402

ID = "lecce_politeama"
N, FILE = "lpo_", "lecce_pol_"
IN, CO, IG, IR, VE, VC, BV, BR, FV, FE, VL, BU, GR, LS, TE, LM, OC, OB, OA, MS, CT, FO, FG, M1, M2, M3, M4, GS, CR = (N + n for n in (
    "intonaco", "cornici", "intonaco_foyer", "intonaco_retro", "legno", "legno_chiaro", "zoccolo", "buccia", "ferro_verde", "ferro", "vetro", "buio", "gradini", "lastre", "terrazza", "lamiera",
    "ocra", "bruno", "arancio", "maschera", "vaso", "foglie", "foglie_chiare", "blu", "rosso", "giallo", "bianco", "sporco", "cornici_retro"))
kit.COLORS.update({
    IN: (0.822, 0.710, 0.622), CO: (0.842, 0.727, 0.635), IG: (0.840, 0.780, 0.700), IR: (0.785, 0.725, 0.640), VE: (0.085, 0.150, 0.135), VC: (0.130, 0.215, 0.190), BV: (0.080, 0.150, 0.128), BR: (0.150, 0.255, 0.215),
    FV: (0.080, 0.170, 0.152), FE: (0.085, 0.090, 0.090), VL: (0.600, 0.620, 0.585), BU: (0.050, 0.060, 0.065), GR: (0.790, 0.700, 0.640), LS: (0.850, 0.830, 0.795), TE: (0.640, 0.615, 0.560), LM: (0.710, 0.670, 0.575),
    OC: (0.700, 0.480, 0.290), OB: (0.350, 0.245, 0.165), OA: (0.790, 0.500, 0.240), MS: (0.560, 0.385, 0.240), CT: (0.640, 0.570, 0.490), FO: (0.200, 0.265, 0.115), FG: (0.265, 0.340, 0.145),
    M1: (0.095, 0.150, 0.320), M2: (0.600, 0.110, 0.095), M3: (0.900, 0.700, 0.240), M4: (0.910, 0.900, 0.860), GS: (0.520, 0.480, 0.430), CR: (0.735, 0.680, 0.595)})
kit.TILE.update({IN: 6.0, CO: 2.0, IG: 6.0, IR: 6.0, VE: 1.0, VC: 1.0, BV: 1.4, BR: 1.1, FV: 1.0, FE: 1.0, VL: 1.0, BU: 1.0, GR: 1.6, LS: 2.4, TE: 4.0, LM: 2.0, OC: 1.0, OB: 1.0, OA: 1.0, MS: 1.0, CT: 1.0, FO: 1.0, FG: 1.0, M1: 1.0, M2: 1.0, M3: 1.0, M4: 1.0, GS: 1.6, CR: 2.0})

YF = -3.0                                                  # filo della facciata: il punto del luogo sta tre metri dentro
X0, PEND = 8.25, 0.085                                     # da qui i capi vengono in fuori, di tanto a metro
XE = {-1: 11.35, 1: 11.00}                                 # capi della facciata
ZS, ZA, ZP = 0.33, 4.57, 5.93                              # soglia dei portoni, sotto dell'architrave, cima del parapetto
DP = 0.10                                                  # sporgenza dei pilastri
DV = -0.30                                                 # piano dei portoni in mezzo
PIL = ((1.42, 2.22), (3.60, 4.45))                         # i due pilastri per parte
CA, WA, ZI = 5.62, 0.90, 3.18                              # porte ad arco: asse, mezza luce, imposta
RA, ZC = 1.41, 4.98                                        # arcone: raggio della lunetta e quota del centro
base = lambda x: PEND * max(0.0, abs(x) - X0)


def tra(s, a, b):
    return sorted((s * a, s * b))


def tutto_sesto(c, w, z0, zi, n=16):
    return [(c - w, z0), (c + w, z0)] + [(c + w * math.cos(math.pi * k / n), zi + w * math.sin(math.pi * k / n)) for k in range(n + 1)]


def intonaco(nome, seme, n=256):
    """intonaco dato a mano: macchie larghe, ritocchi più chiari, qualche colatura leggera."""
    from casarano_casaranello import salva
    rng = np.random.default_rng(seme)
    a, b, c = nebbia(rng, n, 1.8), nebbia(rng, n, 1.2), np.repeat(nebbia(rng, n, 1.0)[:1], n, 0)
    t = 0.955 + 0.075 * a + 0.035 * b
    t = t * (1 - 0.05 * np.clip((c * 0.6 + a * 0.4 - 0.58) * 4, 0, 1))
    k = np.stack((t ** 0.75, t, t ** 1.45), -1) * (1 + rng.uniform(-0.018, 0.018, (n, n)))[..., None]
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * k, 0, 1), FILE)


@contextmanager
def girato(x, d, az):
    """piano di lavoro spostato in (x, d) e girato di az."""
    prima = volto(x, d, az)
    yield
    kit.frame[:] = prima


def file_di(fai, x0, x1, passo):
    """chiama fai(x, larghezza del posto) a passo regolare fra x0 e x1."""
    n = max(1, round((x1 - x0) / passo))
    for k in range(n):
        fai(x0 + (x1 - x0) * (k + 0.5) / n, (x1 - x0) / n)


@contextmanager
def capo(s):
    """piano di lavoro sul capo della facciata; rende la funzione che porta le x della facciata nel suo riferimento."""
    a, b = (X0, 0.0), (XE[s], base(XE[s]))
    _, prima = su_faccia(a, b) if s > 0 else su_faccia((-b[0], b[1]), (-a[0], a[1]))
    yield lambda x: x - s * (X0 + XE[s]) / 2
    kit.frame[:] = prima


@contextmanager
def parete(p, q):
    """piano di lavoro sulla parete p -> q della pianta (da sinistra a destra di chi la guarda da fuori); rende mezza larghezza."""
    m, prima = su_faccia(p, q)
    yield m
    kit.frame[:] = prima


# ---- sculture e pezzi ripetuti ------------------------------------------------------------------------------------------------------------------
def catalogo():
    q = [("u", (0, 0.33, 0.0), (0.200, 0.235, 0.085)), ("u", (0, 0.155, 0.02), (0.115, 0.115, 0.070)), ("u", (0, 0.085, 0.045), (0.050, 0.040, 0.040))]
    q += [("c", (0, 0.39, 0.080), (0, 0.285, 0.130), 0.022, 0.036), ("u", (-0.034, 0.272, 0.105), (0.026, 0.022, 0.026)), ("u", (0.034, 0.272, 0.105), (0.026, 0.022, 0.026))]
    for s in LAT:
        l = curva([(s * 0.030, 0.405), (s * 0.085, 0.462), (s * 0.165, 0.425)], 4)      # sopracciglia alte
        q += [("c", (*a, 0.078), (*b, 0.070), 0.019, 0.015) for a, b in zip(l, l[1:])]
        q += [("u", (s * 0.118, 0.262, 0.066), (0.058, 0.050, 0.042))]                  # guance tirate dal riso
        l = curva([(s * 0.165, 0.245), (s * 0.120, 0.160), (s * 0.0, 0.122)], 4)
        q += [("c", (*a, 0.078), (*b, 0.088), 0.013, 0.015) for a, b in zip(l, l[1:])]
        l = curva([(s * 0.195, 0.46), (s * 0.240, 0.36), (s * 0.215, 0.24), (s * 0.255, 0.13)], 4)      # nastro della fronte che ricade
        q += [("c", (*a, 0.020), (*b, 0.020), 0.026, 0.022) for a, b in zip(l, l[1:])]
    q += [("u", (0.185 * math.cos(a), 0.475 + 0.115 * math.sin(a), 0.030), (0.040, 0.036, 0.046)) for a in (math.pi * k / 8 for k in range(9))]
    return {"maschera": scolpisci("maschera_comica", q, 0.011, 1500, 2)}


def buccia(x0, x1, z0, z1, d, seme, alto=0.085, passo=0.036):
    """bugna rustica: superficie a scaglie scalpellate, che muore ai bordi."""
    rng = np.random.default_rng(seme)
    nx, nz = max(4, round((x1 - x0) / passo)), max(4, round((z1 - z0) / passo))
    a = rng.normal(size=(nz + 1, nx + 1))                  # scaglie appena piu' larghe che alte
    for asse, p in ((0, (0.14, 0.72, 0.14)), (1, (0.25, 0.50, 0.25))):
        a = sum(q * np.roll(a, k, asse) for q, k in zip(p, (-1, 0, 1)))
    a = np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size
    v = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            bordo = min(1.0, min(i, nx - i, j, nz - j) / 1.5)
            v.append(kit.P(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, d + alto * bordo * (0.10 + 0.90 * float(a[j, i]))))
    f = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(nz) for i in range(nx)]
    giro = list(range(nx + 1)) + [j * (nx + 1) + nx for j in range(1, nz + 1)] + [nz * (nx + 1) + i for i in range(nx - 1, -1, -1)] + [j * (nx + 1) for j in range(nz - 1, 0, -1)]
    kit.add(BR, v, f + [giro[::-1]])


def zoccolo(x0, x1, z0, d, seme, dietro=DV, z1=1.14):
    box(BV, x0, x1, z0, z1, dietro, d)
    buccia(x0 + 0.005, x1 - 0.005, z0 + 0.005, z1 + 0.012, d - 0.004, seme)


CAPITELLO = [(0.0, 4.25), (0.022, 4.262), (0.022, 4.300), (0.0, 4.312), (0.0, 4.375), (0.018, 4.385), (0.030, 4.41), (0.055, 4.455), (0.055, 4.485), (0.080, 4.500), (0.080, 4.560), (0.070, 4.572)]


def bugne(x0, x1, z0, z1, d, n=15, sp=0.036):
    """riquadro a bugne fini fra due fasce lisce."""
    p = (z1 - z0) / n
    for k in range(n):
        a, b = z0 + p * k, z0 + p * (k + 1)
        wedge(IN, x0, x1, [(d - 0.03, a + 0.004), (d + sp * 0.3, a + 0.006), (d + sp, a + 0.026), (d + sp, b - 0.012), (d + sp * 0.3, b - 0.004), (d - 0.03, b - 0.004)])


def pilastro(x0, x1, seme, dentro, fuori):
    """pilastro fra due vani: fasce lisce, bugne in mezzo e sui fianchi, capitello, zoccolo verde. dentro/fuori = fin dove girano i fianchi (quota d)."""
    box(IN, x0 + 0.03, x1 - 0.03, 0.2, ZA + 0.02, -0.45, DP - 0.045)
    f = 0.19
    for a, b in ((x0, x0 + f), (x1 - f, x1)):
        box(CO, a, b, 1.12, 4.30, DP - 0.10, DP)
    bugne(x0 + f, x1 - f, 1.17, 4.25, DP - 0.045)
    for x, s, giu in ((x0, -1, dentro), (x1, 1, fuori)):
        if giu < -0.1:                                     # il fianco verso il vano: bugne anche lì
            with girato(x, (giu + DP - 0.10) / 2, s * math.pi / 2):
                m = (DP - 0.10 - giu) / 2
                bugne(-m, m, 1.17, 4.25, -0.046)
    corsa(CO, [(x0, dentro), (x0, DP), (x1, DP), (x1, fuori)], CAPITELLO, -0.05)
    zoccolo(x0 - 0.035, x1 + 0.035, 0.22, DP + 0.055, seme, -0.45 if min(dentro, fuori) < -0.1 else -0.02)


def lesena(x0, x1, seme, z0=-0.1, d=DP, zoc=True):
    box(CO, x0, x1, 1.05, 4.30, -0.02, d)
    corsa(CO, [(x0, -0.02), (x0, d), (x1, d), (x1, -0.02)], CAPITELLO, -0.05)
    if zoc:
        zoccolo(x0 - 0.035, x1 + 0.035, z0, d + 0.055, seme, -0.02)


def pannello(c, z0, z1, w, d, borchia=True, m=VE):
    """riquadro in rilievo dell'anta con la borchia tonda."""
    r = rett(c - w, c + w, z0, z1)
    e = 0.034
    anello(m, rett(c - w + e, c + w - e, z0 + e, z1 - e), r, [(1.0, d - 0.01), (1.0, d + 0.016), (0.62, d + 0.030), (0.25, d + 0.026), (0.0, d + 0.006), (0.0, d - 0.01)])
    h = 0.075
    anello(m, rett(c - w + e + h, c + w - e - h, z0 + e + h, z1 - e - h), rett(c - w + e + h * 0.55, c + w - e - h * 0.55, z0 + e + h * 0.55, z1 - e - h * 0.55), [(1.0, d - 0.01), (1.0, d + 0.002), (0.0, d + 0.014), (0.0, d - 0.01)])
    if borchia:
        z = (z0 + z1) / 2
        disc(m, c, z, 0.068, d, d + 0.016, 12)
        disc(VC, c, z, 0.050, d, d + 0.028, 10)
        disc(m, c, z, 0.024, d, d + 0.050, 8)


def ante(x0, x1, z0, z1, d, colonne, righe, alzata=0.27):
    """portone a più ante coi riquadri a borchia: righe = quante per anta."""
    box(VE, x0, x1, z0, z1, d - 0.05, d)
    w = (x1 - x0) / colonne
    p = (z1 - z0 - alzata) / righe
    for k in range(colonne):
        c = x0 + w * (k + 0.5)
        if k:
            box(BU, c - w / 2 - 0.006, c - w / 2 + 0.006, z0, z1, d - 0.02, d + 0.002)
        for r in range(righe):
            a = z0 + alzata + p * r
            pannello(c, a + 0.05, a + p - 0.05, min(w * 0.5 - 0.085, 0.24), d)


def traversa(x0, x1, z0, z1, d):
    wedge(VE, x0, x1, [(d - 0.04, z0), (d + 0.03, z0), (d + 0.045, z0 + 0.03), (d + 0.02, z0 + 0.06), (d + 0.02, z1 - 0.07), (d + 0.06, z1 - 0.04), (d + 0.06, z1 - 0.01), (d - 0.04, z1)])


def grata(x0, x1, z0, z1, d, n):
    """grata a rombi, a fili ondulati, sul vetro buio."""
    box(BU, x0 - 0.40, x1 + 0.40, z0, z1 + 0.05, d - 0.10, d - 0.07)
    for a, b, c, e in ((x0, x1, z0, z0 + 0.045), (x0, x1, z1 - 0.045, z1), (x0, x0 + 0.05, z0, z1), (x1 - 0.05, x1, z0, z1)):
        box(VE, a, b, c, e, d - 0.07, d)
    xa, xb, za, zb = x0 + 0.05, x1 - 0.05, z0 + 0.045, z1 - 0.045
    p = (xb - xa) / n
    h = p * 0.62
    m = math.ceil((zb - za) / h) + n
    for s in LAT:                                          # fili inclinati ritagliati sul telaio
        for k in range(-n, m):
            z = lambda x: za + h * (k + (x - xa) / p if s > 0 else k + (xb - x) / p)
            pt = [(x, z(x)) for x in np.linspace(xa, xb, n * 2 + 1) if za <= z(x) <= zb]
            for zl in (za, zb):
                t = (zl - za) / h - k
                x = xa + t * p if s > 0 else xb - t * p
                if xa <= x <= xb:
                    pt.append((x, zl))
            pt = sorted(set((round(float(a), 4), round(float(b), 4)) for a, b in pt))
            if len(pt) > 1 and pt[-1][0] - pt[0][0] > 0.03:
                nastro(FE, [pt[0], pt[-1]], 0.012, d - 0.040 - 0.006 * s, d - 0.030 - 0.006 * s)


# ---- facciata ----------------------------------------------------------------------------------------------------------------------------------
def muri():
    for s in LAT:
        solido(IN, rett(*tra(s, 4.42, X0), -0.35, 5.45), [(tutto_sesto(s * CA, WA, 0.31, ZI, 18), None)], -0.45, 0.0)
        box(IN, *tra(s, RA, 4.45), ZA - 0.01, 5.45, -0.45, DP - 0.005)
        with capo(s) as X:
            m = (XE[s] - X0) / 2 / math.cos(math.atan(PEND))
            foro = tutto_sesto(X(-9.03), 0.50, 1.17, 3.37, 14) if s < 0 else tutto_sesto(X(9.0), 0.62, 0.16, 3.27, 14)
            solido(IN, rett(-m, m, -0.35, 5.45), [(foro, None)], -0.45, 0.0)
    box(IN, -RA, RA, ZA - 0.01, 4.85, -0.45, DV)
    for a, b in ((-4.45, 4.45),):
        box(IN, a, b, -0.35, 0.22, -0.45, DP - 0.01)


def linea(s=1, dentro=False):
    """pianta della trabeazione dall'asse verso destra (poi si specchia)."""
    e = XE[s]
    b = base
    p = [(RA, DV)] if dentro else []
    return p + [(RA, DP), (4.45, DP), (4.45, 0.0), (6.77, 0.0), (6.77, DP), (X0, DP), (X0, 0.0), (9.86, b(9.86)), (9.86, b(9.86) + DP), (e, b(e) + DP)]


def trabeazione():
    arch = [(0.0, ZA - 0.01), (0.030, ZA), (0.030, ZA + 0.075), (0.052, ZA + 0.085), (0.052, ZA + 0.155), (0.085, ZA + 0.185), (0.095, ZA + 0.215), (0.02, ZA + 0.235)]
    sx = [(-x, d) for x, d in linea(-1, True)[::-1]]
    corsa(CO, sx + linea(1, True), arch, -0.12)
    alto = [(0.012, ZA + 0.22), (0.012, 4.955), (0.045, 4.975), (0.065, 5.015), (0.075, 5.03), (0.150, 5.045), (0.170, 5.075), (0.280, 5.085), (0.300, 5.10), (0.300, 5.150), (0.330, 5.165), (0.365, 5.205), (0.365, 5.225), (0.0, 5.275)]
    corsa(CO, [(-x, d) for x, d in linea(-1)[::-1]], alto, -0.14)
    corsa(CO, linea(1), alto, -0.14)
    # parapetto: zoccolo, specchi rientrati, dadi, copertina
    for s in LAT:
        e = XE[s]
        l = [(1.70, 0.0), (X0, 0.0), (e, base(e))]
        l = l if s > 0 else [(-x, d) for x, d in l[::-1]]
        corsa(CO, l, [(0.05, 5.22), (0.05, 5.455), (0.030, 5.475), (-0.01, 5.49)], -0.34)
        corsa(IN, l, [(-0.02, 5.45), (-0.02, 5.82)], -0.32)
        corsa(CO, l, [(-0.02, 5.785), (0.010, 5.80), (0.035, 5.835), (0.060, 5.845), (0.060, 5.895), (-0.02, ZP)], -0.36)
        dado = [(0.105, 5.22), (0.105, 5.46), (0.085, 5.48), (0.06, 5.495), (0.06, 5.785), (0.075, 5.80), (0.095, 5.835), (0.120, 5.845), (0.120, 5.900), (0.02, ZP + 0.012)]
        for a, b in ((1.74, 2.30), (3.66, 4.49), (6.85, 7.38), (7.80, X0)):
            a, b = tra(s, a, b)
            corsa(CO, [(a, -0.02), (a, 0.0), (b, 0.0), (b, -0.02)] if False else [(a, 0.0), (b, 0.0)], dado, -0.08)
        with capo(s) as X:
            for a, b in ((9.90, 10.40), (10.62 if s > 0 else 10.92, e)):
                a, b = tra(s, a, b)
                corsa(CO, [(X(a), 0.0), (X(b), 0.0)], dado, -0.08)


def settore(mat, r0, r1, a0, a1, d0, d1, n=6, zc=4.94):
    a = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    pt = [(r1 * math.cos(t), zc + r1 * math.sin(t)) for t in a] + [(r0 * math.cos(t), zc + r0 * math.sin(t)) for t in a[::-1]]
    for k in range(n):
        prism(mat, [pt[k], pt[k + 1], pt[2 * n - k], pt[2 * n + 1 - k]], d0, d1)


def arcone(D):
    """l'arco grande che rompe la trabeazione, con la lunetta dipinta a riquadri e la maschera della commedia."""
    d0 = -0.36
    prism(OC, tutto_sesto(0, RA + 0.03, 4.80, ZC, 24), -0.45, d0)
    def giro(mat, r, t, a, b, z=5.215):                    # fascia che posa sulla cornice, alla quota z
        g = math.asin((z - ZC) / r)
        kit.arch_band(mat, 0, ZC, r, r, t, a, b, 28, g, math.pi - g)
    giro(IN, 1.70, 0.29, -0.45, 0.22)
    for r, t in ((1.583, 0.061), (1.527, 0.079)):          # i due piani lisci fra le modanature: facce loro, che l'alleggerimento non toglie
        giro(IN, r, t, 0.21, 0.295)
    for r, t, d in ((1.745, 0.075, 0.365), (1.685, 0.050, 0.342), (1.640, 0.060, 0.325), (1.560, 0.035, 0.315), (1.450, 0.040, 0.315)):
        giro(CO, r, t, -0.44 if r > 1.74 else 0.20, d)
    giro(GS, 1.765, 0.030, -0.46, 0.350, 5.26)
    for s in LAT:                                          # spalle dell'arco dentro la trabeazione
        box(IN, *tra(s, RA - 0.022, 1.70), 4.84, 5.25, -0.45, DP - 0.01)
    k = lambda i: d0 + 0.005 * i                           # la pittura: strati sottili uno sull'altro
    settore(OB, 1.335, 1.40, 0, 180, d0 - 0.01, k(2), 24)
    settore(OB, 1.265, 1.285, 0, 180, d0 - 0.01, k(1), 24)
    settore(OB, 0.695, 0.720, 0, 180, d0 - 0.01, k(1), 20)
    settore(OB, 0.590, 0.655, 0, 180, d0 - 0.01, k(2), 20)
    settore(OA, 0.612, 0.632, 0, 180, d0 - 0.01, k(3), 20)
    for z0, z1, m, i in ((4.855, 4.880, OB, 2), (4.905, 4.920, OB, 2), (4.880, 4.905, OA, 1)):
        box(m, -1.33, 1.33, z0, z1, d0 - 0.01, k(i))
    for g in (18, 54, 90, 126, 162):
        t = math.radians(g)
        for (ra, rb, wa, wb), m, i in (((0.800, 1.200, 0.140, 0.215), OB, 2), ((0.830, 1.170, 0.108, 0.180), OC, 3), ((0.862, 1.138, 0.078, 0.147), OB, 4), ((0.892, 1.108, 0.050, 0.114), OA, 5), ((0.965, 1.035, 0.022, 0.030), OB, 6)):
            p = [(ra, wa), (ra, -wa), (rb, -wb), (rb, wb)]
            prism(m, [(r * math.cos(t) - w * math.sin(t), 4.94 + r * math.sin(t) + w * math.cos(t)) for r, w in p], d0 - 0.01, k(i))
    for g in (36, 72, 108, 144):
        settore(OA, 0.745, 1.250, g - 4.2, g + 4.2, d0 - 0.01, k(2), 1)
        settore(OB, 0.80, 1.20, g - 0.7, g + 0.7, d0 - 0.01, k(3), 1)
    posa(MS, D["maschera"], 0, 4.935, d0 - 0.012, 1.0)
    for s in LAT:
        o = [(s * a, 4.935 + b) for a, b in curva([(0.040, 0.352), (0.085, 0.385), (0.140, 0.355)], 4)] + [(s * a, 4.935 + b) for a, b in curva([(0.132, 0.347), (0.085, 0.358), (0.048, 0.345)], 4)]
        prism(OB, o[::-1] if s > 0 else o, d0, d0 + 0.080)
        for a, b in ((0.33, 4.99), (0.45, 5.06), (0.31, 5.20), (0.42, 5.22)):      # nastri e girali attorno alla maschera
            chiocciola(MS, s * a, b, 0.055, d0 - 0.01, d0 + 0.022, s, 1.2, 0.30)
        nastro(MS, [(s * a, b) for a, b in curva([(0.10, 4.975), (0.26, 4.955), (0.40, 4.99), (0.52, 4.96)], 4)], 0.026, d0 - 0.01, d0 + 0.02)
    b = [(x, 4.935 + z) for x, z in curva([(-0.135, 0.232), (-0.07, 0.205), (0.0, 0.198), (0.07, 0.205), (0.135, 0.232)], 3)] + [(x, 4.935 + z) for x, z in curva([(0.105, 0.172), (0.0, 0.128), (-0.105, 0.172)], 4)]
    prism(OB, b[::-1], d0, d0 + 0.092)                     # la bocca che ride
    lontana(OB, tutto_sesto(0, 0.64, 4.92, 4.94, 8), d0, d0 + 0.012, False)


def mostra(c, zi, w, r, rm, ds=0.0):
    """archivolto a più fasce su due mensole a riccioli: w = luce, r = giro esterno, rm = fin dove sporge il piede."""
    e = r - w
    for a, t, d in ((r, 0.30, 0.095), (r - 0.24 * e, 0.24, 0.078), (r - 0.44 * e, 0.20, 0.060), (r - 0.62 * e, 0.26, 0.045)):
        arco(CO, c, zi, a, a, t * e + 0.004, -0.02, ds + d, 20)
    for s in LAT:
        a, b = tra(s, w + 0.10 * e, rm)
        corsa(CO, [(c + a, -0.02), (c + a, 0.055), (c + b, 0.055), (c + b, -0.02)], [(0.0, zi - 0.10), (0.012, zi - 0.095), (0.030, zi - 0.045), (0.045, zi - 0.03), (0.045, zi + 0.015), (0.0, zi + 0.045)], -0.05)
        x0, x1 = tra(s, w + 0.16 * e, rm - 0.02)
        wedge(CO, c + x0, c + x1, [(-0.02, zi - 0.44), (0.020, zi - 0.44), (0.038, zi - 0.405), (0.030, zi - 0.375), (0.052, zi - 0.32), (0.085, zi - 0.22), (0.100, zi - 0.14), (0.100, zi - 0.095), (-0.02, zi - 0.095)])
        for k in range(3):
            q = c + x0 + (x1 - x0) * (k + 0.5) / 3
            wedge(CO, q - 0.018, q + 0.018, [(0.0, zi - 0.37), (0.045, zi - 0.37), (0.068, zi - 0.32), (0.101, zi - 0.22), (0.113, zi - 0.15), (0.0, zi - 0.15)])


def lunetta_vetro(c, zi, w, z0, d, stecche):
    """sopraluce ad arco: telaio, vetro buio, montante e stecche."""
    prism(BU, tutto_sesto(c, w + 0.02, z0, zi, 16), d - 0.09, d - 0.055)
    arco(VE, c, zi, w + 0.01, w + 0.01, 0.075, d - 0.06, d, 18)
    for s in LAT:
        box(VE, *sorted((c + s * (w - 0.065), c + s * (w + 0.01))), z0, zi, d - 0.06, d)
    for k in range(stecche):
        x = -w + 2 * w * (k + 1) / (stecche + 1)
        q, h = (0.028, 0.0) if 2 * k + 1 == stecche else (0.012, 0.012)
        box(VE, c + x - q, c + x + q, z0, zi + math.sqrt(w * w - x * x) - 0.03, d - 0.055, d - h)


def porte_arco():
    for s in LAT:
        c = s * CA
        mostra(c, ZI, WA, 1.13, 1.285 if s < 0 else 1.27)
        for t in LAT:
            a, b = tra(t, WA, WA + 0.17)
            box(CO, c + a, c + b, ZS - 0.02, ZI - 0.40, -0.02, 0.028)
        d = -0.12
        ante(c - WA, c + WA, ZS - 0.02, 2.95, d, 3, 4)
        traversa(c - WA, c + WA, 2.95, 3.21, d)
        lunetta_vetro(c, ZI, WA, 3.20, d + 0.02, 9)


def porte_centro():
    d = DV
    ante(-RA - 0.03, RA + 0.03, ZS - 0.02, 3.63, d, 4, 5)
    traversa(-RA - 0.03, RA + 0.03, 3.62, 3.82, d)
    grata(-RA - 0.03, 0.0, 3.81, ZA, d + 0.02, 7)
    grata(0.0, RA + 0.03, 3.81, ZA, d + 0.02, 7)
    for s in LAT:
        a, b = tra(s, 2.19, 3.63)
        box(VE, a, b, ZS - 0.02, 2.97, d - 0.05, d)
        w = (b - a) / 2
        for k in range(2):
            c = a + w * (k + 0.5)
            r = rett(c - 0.255, c + 0.255, 1.47, 2.87)     # riquadro alto a doghe
            anello(VE, rett(c - 0.215, c + 0.215, 1.51, 2.83), r, [(1.0, d - 0.01), (1.0, d + 0.02), (0.5, d + 0.034), (0.0, d + 0.012), (0.0, d - 0.01)])
            file_di(lambda x, p: wedge(VE, x - p * 0.33, x + p * 0.33, [(d - 0.01, 1.53), (d + 0.022, 1.55), (d + 0.022, 2.79), (d - 0.01, 2.81)]), c - 0.205, c + 0.205, 0.075)
            pannello(c, 0.60, 1.36, 0.255, d)
        box(BU, a + w - 0.006, a + w + 0.006, ZS, 2.97, d - 0.02, d + 0.002)
        traversa(a, b, 2.96, 3.21, d)
        grata(a, b, 3.20, ZA, d + 0.02, 6)


def pilastri():
    for s in LAT:
        for k, (x0, x1) in enumerate(PIL):
            a, b = tra(s, x0, x1)
            f = -0.02 if k else DV                         # il secondo pilastro ha un vano da una parte sola
            pilastro(a, b, 31 + 7 * k + s, *((DV, f) if s > 0 else (f, DV)))
        for k, (x0, x1) in enumerate(((6.79, 7.25), (7.80, X0 - 0.01))):
            lesena(*tra(s, x0, x1), 51 + 5 * k + s)
        a, b = tra(s, 7.25, 7.80)
        bugne(a, b, 1.17, 4.25, 0.022)
        box(BV, a, b, -0.1, 1.14, -0.02, 0.085)
        corsa(CO, [(a, 0.022), (b, 0.022)], CAPITELLO, -0.05)
    box(M4, -4.17, -3.88, 2.62, 2.98, DP - 0.05, DP + 0.006)       # targhetta sul pilastro
    for z in (2.93, 2.88, 2.80, 2.76, 2.72, 2.67):
        box(FE, -4.14, -3.91, z - 0.008, z + 0.008, DP, DP + 0.009)


def capi():
    """i due capi: a sinistra la finestra ad arco, a destra la porta di servizio; lesene doppie e bacheche grandi."""
    for s in LAT:
        with capo(s) as X:
            c = X(s * 9.03) if s < 0 else X(9.0)
            if s < 0:
                mostra(c, 3.37, 0.50, 0.70, 0.86)
                d = -0.16
                box(BU, c - 0.52, c + 0.52, 1.1, 3.4, d - 0.09, d - 0.055)
                prism(BU, tutto_sesto(c, 0.52, 3.3, 3.37, 12), d - 0.09, d - 0.055)
                arco(VE, c, 3.37, 0.51, 0.51, 0.075, d - 0.06, d, 16)
                for a, b in ((-0.51, -0.435), (0.435, 0.51), (-0.055, 0.055)):
                    box(VE, c + a, c + b, 1.17, 3.37 if abs(a) > 0.2 else 3.84, d - 0.06, d)
                for z0, z1 in ((1.17, 1.30), (2.98, 3.06)):
                    box(VE, c - 0.51, c + 0.51, z0, z1, d - 0.06, d - 0.004)
                box(CO, c - 0.72, c + 0.72, 1.085, 1.17, -0.40, 0.085)
                zoccolo(c - 0.72, c + 0.72, -0.1, 0.035, 91, -0.02, 1.075)
            else:
                mostra(c, 3.27, 0.62, 0.83, 1.0)
                ante(c - 0.62, c + 0.62, 0.16, 3.14, -0.14, 2, 4, 0.30)
                traversa(c - 0.62, c + 0.62, 3.13, 3.30, -0.14)
                prism(VE, tutto_sesto(c, 0.64, 3.28, 3.29, 14), -0.20, -0.145)
                box(GR, c - 0.80, c + 0.80, -0.15, 0.16, -0.40, 0.30)
            for k, (a, b) in enumerate(((9.90, 10.37), (10.62 if s > 0 else 10.92, XE[s] - 0.01))):
                a, b = tra(s, a, b)
                lesena(X(a), X(b), 71 + 5 * k + s)
            a, b = tra(s, 10.37, 10.62 if s > 0 else 10.92)
            box(IN, X(a), X(b), 1.1, 4.4, -0.02, 0.03)
            box(CO, X((a + b) / 2) - 0.05, X((a + b) / 2) + 0.05, 1.1, 4.4, 0.0, 0.055)
            box(BV, X(a), X(b), -0.1, 1.14, -0.02, 0.085)


# ---- bacheche ----------------------------------------------------------------------------------------------------------------------------------
def scritta(t, x0, x1, z, h, d, m):
    kit.inscription(t, x0, x1, z, h, d, m, 2)


def locandina(n, x0, x1, z0, z1, d):
    """manifesti inventati: opera, commedia, notte di pizzica, danza."""
    U, V = lambda a: x0 + a * (x1 - x0), lambda b: z0 + b * (z1 - z0)
    L = x1 - x0
    fondo = (M1, M2, M3, M2)[n]
    box(fondo, x0, x1, z0, z1, d - 0.02, d)
    e = d + 0.004
    tri = lambda m, p, k=1: prism(m, [(U(a), V(b)) for a, b in p], d - 0.005, d + 0.0035 * k)
    if n == 0:
        disc(M3, U(0.72), V(0.66), 0.15 * L, d - 0.005, d + 0.003, 20)
        tri(OA, [(0.0, 0.20), (0.62, 0.20), (0.30, 0.56)], 1)
        tri(OB, [(0.30, 0.56), (0.62, 0.20), (0.42, 0.20)], 2)
        tri(OA, [(0.55, 0.20), (1.0, 0.20), (0.80, 0.43)], 1)
        tri(OB, [(0.80, 0.43), (1.0, 0.20), (0.87, 0.20)], 2)
        scritta("AIDA", U(0.10), U(0.90), V(0.87), 0.17 * (z1 - z0), e, M4)
    elif n == 1:
        for s in LAT:                                      # sipario aperto
            q = lambda a: 0.5 + s * a
            p = [(q(0.5), 0.20), (q(0.5), 0.78), (q(0.06), 0.78), (q(0.22), 0.55), (q(0.30), 0.36), (q(0.27), 0.20)]
            tri(BU, p if s < 0 else p[::-1], 1)
        disc(M4, U(0.5), V(0.44), 0.10 * L, d - 0.005, d + 0.010, 16)
        tri(M4, [(0.36, 0.20), (0.64, 0.20), (0.54, 0.38), (0.46, 0.38)], 3)
        tri(M3, [(0.38, 0.51), (0.62, 0.51), (0.56, 0.60), (0.44, 0.60)], 4)
        scritta("LA LOCANDIERA", U(0.06), U(0.94), V(0.88), 0.09 * (z1 - z0), e, M3)
    elif n == 2:
        disc(M2, U(0.5), V(0.50), 0.31 * L, d - 0.005, d + 0.003, 24)
        disc(M4, U(0.5), V(0.50), 0.25 * L, d - 0.005, d + 0.006, 24)
        for k in range(8):
            a = math.pi * k / 4 + 0.39
            disc(FE, U(0.5) + 0.28 * L * math.cos(a), V(0.50) + 0.28 * L * math.sin(a), 0.026 * L, d - 0.005, d + 0.009, 8)
        for s in LAT:
            tri(M1, [(0.5 + s * 0.02, 0.44), (0.5 + s * 0.13, 0.55), (0.5 + s * 0.09, 0.575)][:: s], 3)
        scritta("NOTTE DI PIZZICA", U(0.05), U(0.95), V(0.90), 0.08 * (z1 - z0), e, M1)
    else:
        cx, cz, r = U(0.5), V(0.30), 0.42 * L
        for k in range(9):                                 # il ventaglio
            a0, a1 = math.radians(20 + 140 * k / 9), math.radians(20 + 140 * (k + 1) / 9)
            prism(BU if k % 2 else M3, [(cx + r * 0.18 * math.cos(a0), cz + r * 0.18 * math.sin(a0)), (cx + r * math.cos(a0), cz + r * math.sin(a0)), (cx + r * math.cos(a1), cz + r * math.sin(a1)), (cx + r * 0.18 * math.cos(a1), cz + r * 0.18 * math.sin(a1))], d - 0.005, d + 0.004)
        scritta("CARMEN", U(0.08), U(0.92), V(0.87), 0.15 * (z1 - z0), e, M4)
    box(M4, U(0.0), U(1.0), V(0.0), V(0.17), d - 0.01, d + 0.005)
    scritta("POLITEAMA GRECO", U(0.05), U(0.95), V(0.118), 0.06 * (z1 - z0), d + 0.008, M1)
    scritta(("15 NOVEMBRE ORE 20.30", "3 DICEMBRE ORE 21", "14 AGOSTO ORE 22", "7 GENNAIO ORE 20.30")[n], U(0.08), U(0.92), V(0.048), 0.05 * (z1 - z0), d + 0.008, M2)


def bacheca(n, x0, x1, z0, z1, d0, d1):
    f = 0.075
    box(VE, x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02, d0, d1 - 0.045)
    anello(VE, rett(x0 + f, x1 - f, z0 + f, z1 - f), rett(x0, x1, z0, z1), [(1.0, d0), (1.0, d1 - 0.02), (0.75, d1), (0.35, d1), (0.0, d1 - 0.03), (0.0, d0)])
    locandina(n, x0 + f - 0.004, x1 - f + 0.004, z0 + f - 0.004, z1 - f + 0.004, d1 - 0.036)


def bacheche():
    bacheca(1, -8.15, -6.95, 1.18, 2.80, 0.08, 0.32)
    bacheca(2, 6.95, 8.12, 1.17, 2.78, 0.08, 0.32)
    for s in LAT:
        with capo(s) as X:
            a, b = tra(s, 9.78, 11.40 if s < 0 else 11.32)
            a, b = X(a), X(b)
            bacheca(0 if s < 0 else 3, a, b, 1.71, 3.90, 0.08, 0.36)
            for z in (4.00, 4.33):                         # la ringhierina dei faretti, sopra
                tube(FE, (a + 0.02, z, 0.42), (b - 0.02, z, 0.42), 0.012, seg=5)
                for x in (a + 0.02, b - 0.02):
                    tube(FE, (x, z, 0.05), (x, z, 0.42), 0.010, seg=4)
            file_di(lambda x, p: tube(FE, (x, 3.98, 0.42), (x, 4.36, 0.42), 0.008, seg=4), a + 0.02, b - 0.02, 0.13)
            for x in (a + 0.35, b - 0.35):
                tube(FE, (x, 4.02, 0.42), (x, 3.96, 0.50), 0.028, 0.04, 6)
            lontana(FE, rett(a, b, 4.31, 4.35), 0.41, 0.43)


# ---- lanterne ------------------------------------------------------------------------------------------------------------------------------------
def lanterna(x, z, d):
    """fanale di ferro verde a sei lati, svasato, con la cresta, le punte agli angoli e i riccioli; z = piede."""
    lathe(FV, x, d, z, [(0.0, 0.02), (0.02, 0.06), (0.04, 0.155), (0.09, 0.160), (0.10, 0.145)], seg=6)
    lathe(VL, x, d, z + 0.08, [(0.0, 0.135), (0.68, 0.270)], seg=6)
    lathe(FV, x, d, z + 0.75, [(0.0, 0.265), (0.0, 0.305), (0.09, 0.320), (0.10, 0.290), (0.14, 0.205), (0.17, 0.185), (0.33, 0.095), (0.35, 0.115), (0.37, 0.085), (0.42, 0.095), (0.43, 0.03)], seg=6)
    for k in range(6):
        a = math.pi / 3 * k
        c, s = math.cos(a), math.sin(a)
        tube(FV, (x + 0.142 * c, z + 0.08, d + 0.142 * s), (x + 0.284 * c, z + 0.77, d + 0.284 * s), 0.013, seg=4)
        l = [(0.305, 0.84), (0.345, 0.90), (0.375, 0.98), (0.425, 1.10)]      # punta che esce dall'angolo
        for (r0, h0), (r1, h1), w in zip(l, l[1:], (0.013, 0.010, 0.006)):
            tube(FV, (x + r0 * c, z + h0, d + r0 * s), (x + r1 * c, z + h1, d + r1 * s), w, w * 0.7, 4)
        l = [(0.30, 0.80), (0.36, 0.78), (0.395, 0.73), (0.375, 0.69), (0.345, 0.715)]
        for (r0, h0), (r1, h1) in zip(l, l[1:]):
            tube(FV, (x + r0 * c, z + h0, d + r0 * s), (x + r1 * c, z + h1, d + r1 * s), 0.010, seg=4)
        l = [(0.13, 0.05), (0.19, 0.0), (0.21, -0.05), (0.18, -0.075), (0.16, -0.045)]
        for (r0, h0), (r1, h1) in zip(l, l[1:]):
            tube(FV, (x + r0 * c, z + h0, d + r0 * s), (x + r1 * c, z + h1, d + r1 * s), 0.008, seg=4)
        with girato(x, d, a + math.pi / 6):                # smerli sul bordo, sopra e sotto
            for q in (-0.105, -0.035, 0.035, 0.105):
                disc(FV, q, z + 0.755, 0.036, 0.262, 0.276, 8)
            for q in (-0.05, 0.0, 0.05):
                disc(FV, q, z + 0.095, 0.026, 0.128, 0.140, 6)
            prism(FV, [(-0.045, z + 1.16), (0.045, z + 1.16), (0.050, z + 1.23), (0.0, z + 1.29), (-0.050, z + 1.23)], 0.074, 0.084)
    kit.ball(M4, x, z + 0.22, d, 0.062, 8)
    lontano_tornito(FV, x, d, [(z, 0.10), (z + 0.09, 0.16)], 6)
    lontano_tornito(VL, x, d, [(z + 0.09, 0.14), (z + 0.76, 0.28)], 6)
    lontano_tornito(FV, x, d, [(z + 0.74, 0.31), (z + 0.86, 0.30), (z + 1.10, 0.10), (z + 1.27, 0.09)], 6)


def lampioni():
    for x in (-7.52, -1.82, 1.82, 7.52):
        zl, dl = 3.10, 0.92
        lanterna(x, zl, dl)
        lathe(FV, x, dl, 2.72, [(0.0, 0.012), (0.02, 0.030), (0.05, 0.012), (0.12, 0.012), (0.15, 0.040), (0.20, 0.048), (0.24, 0.022), (0.40, 0.020)], seg=8)
        box(FV, x - 0.035, x + 0.035, 2.30, 2.72, 0.05, DP + 0.02)
        with girato(x, 0.0, math.pi / 2):                  # la mensola sta di taglio: qui la x guarda verso il muro
            f = -DP
            w = 0.016
            for r, l in ((0.030, [(f, 2.36), (f - 0.10, 2.40), (f - 0.32, 2.62), (f - 0.56, 2.72), (f - 0.72, 2.90)]), (0.022, [(f, 2.68), (f - 0.14, 2.72), (f - 0.30, 2.66), (f - 0.42, 2.70)]), (0.018, [(f - 0.02, 2.44), (f - 0.10, 2.52), (f - 0.18, 2.62)])):
                nastro(FV, curva(l, 4), r, -w, w)
            chiocciola(FV, f - 0.105, 2.555, 0.085, -w, w, 1, 1.4, 0.22)
            chiocciola(FV, f - 0.60, 2.86, 0.070, -w, w, -1, 1.3, 0.24)
            chiocciola(FV, f - 0.36, 2.79, 0.055, -w, w, 1, 1.3, 0.26)
            for a, b, r in ((0.25, 2.60, 0.5), (0.45, 2.71, 0.2), (0.36, 2.58, 0.4)):
                prism(FV, [(f - a, b), (f - a - 0.05, b - 0.02 - 0.03 * r), (f - a - 0.09, b + 0.01), (f - a - 0.05, b + 0.03)], -w * 0.8, w * 0.8)
            lontana(FV, [(f, 2.34), (f, 2.70), (f - 0.40, 2.74), (f - 0.80, 3.08), (f - 0.84, 2.95), (f - 0.45, 2.60)], -0.02, 0.02)


# ---- davanti ------------------------------------------------------------------------------------------------------------------------------------
def gradini():
    """due gradini di pietra rosata col bordo tondo, che girano ai capi."""
    toro = lambda z0, z1: [(0.0, z0), (0.0, z1 - 0.075), (0.012, z1 - 0.072), (0.034, z1 - 0.060), (0.045, z1 - 0.036), (0.034, z1 - 0.012), (0.012, z1), (0.0, z1)]
    for x, d, z0, z1 in ((6.80, 0.36, 0.15, ZS), (7.40, 0.72, -0.15, 0.17)):
        lastra(GR, [(-x + 0.05, -0.40), (x - 0.05, -0.40), (x - 0.05, d - 0.05), (-x + 0.05, d - 0.05)], z0 - 0.05, z1 - 0.001)
        corsa(GR, [(-x, 0.02), (-x, d), (x, d), (x, 0.02)], toro(z0, z1), -0.25)
    for x in (-5.0, -2.45, 0.1, 2.7, 5.2):                 # giunti delle lastre
        box(GS, x - 0.004, x + 0.004, 0.12, 0.172, 0.40, 0.767)
        box(GS, x + 0.70, x + 0.708, ZS - 0.05, ZS + 0.0015, 0.0, 0.40)
    lastra(LS, [(-11.35, base(11.35) - 0.3), (-X0, -0.3), (X0, -0.3), (11.0, base(11.0) - 0.3), (11.0, 1.72), (-11.35, 1.72)], -0.35, 0.02)


def cespuglione(x, d, r, alto, seme):
    """fioriera bassa di cemento con la gola a mezz'altezza e un cespuglio largo, piu' stretto in basso."""
    lathe(CT, x, d, -0.15, [(0.0, 0.52), (0.13, 0.54), (0.17, 0.62), (0.24, 0.67), (0.40, 0.68), (0.42, 0.655), (0.46, 0.655), (0.48, 0.69), (0.68, 0.69), (0.73, 0.65), (0.73, 0.58), (0.66, 0.56)], seg=18)
    lathe(FO, x, d, 0.45, [(0.0, 0.57), (0.06, 0.50), (0.07, 0.10)], seg=10)
    rnd = random.Random(seme)
    m = (alto + 0.72) / 2                                  # mezza altezza della chioma
    palle = [(0.0, 0.0, 0.40, r * 0.60, alto - 0.05), (0.10, 0.05, 0.36, 0.56, m), (-0.16, -0.08, 0.38, 0.52, m - 0.1)]
    for k in range(8):
        a = 6.283 * k / 8 + rnd.uniform(-0.25, 0.25)
        palle.append((r * 0.56 * math.cos(a), r * 0.56 * math.sin(a), 0.60 + rnd.uniform(-0.06, 0.16), r * rnd.uniform(0.38, 0.50), m + rnd.uniform(0.12, 0.44)))
    v, f = [], []
    for k, (a, b, giu, q, su) in enumerate(palle):
        cespuglio(FO, x + a, d + b, giu, q * 0.93, su - giu, seme + k)
        for _ in range(190 if k else 260):                 # foglie sciolte sulla superficie: tetraedri schiacciati
            t, g = math.acos(rnd.uniform(-0.75, 1.0)), rnd.uniform(0, 6.283)
            n = np.array((math.sin(t) * math.cos(g), math.cos(t), math.sin(t) * math.sin(g)))
            c = np.array((x + a, (giu + su) / 2, d + b)) + n * np.array((q, (su - giu) / 2, q)) * rnd.uniform(0.92, 1.12)
            n = n + np.array([rnd.uniform(-0.7, 0.7) for _ in range(3)])
            n /= np.linalg.norm(n)
            u = np.cross(n, [rnd.uniform(-1, 1) for _ in range(3)])
            u /= np.linalg.norm(u)
            w = np.cross(n, u)
            la, lu, o = rnd.uniform(0.024, 0.036), rnd.uniform(0.050, 0.080), len(v)
            v += [kit.P(*(c - u * lu)), kit.P(*(c + w * la + n * 0.012)), kit.P(*(c + u * lu)), kit.P(*(c - w * la + n * 0.012))]
            f += [[o, o + 1, o + 3], [o + 1, o + 2, o + 3], [o, o + 2, o + 1], [o, o + 3, o + 2]]
    kit.add(FG, v, f)


# ---- dietro: terrazza, foyer, sala, palcoscenico ------------------------------------------------------------------------------------------------------
FL, FR, RR, BL = (-4.60, -20.05), (13.55, -14.20), (18.35, -36.20), (4.15, -40.20)       # foyer: i quattro angoli
ZG, ZR = 10.72, 14.10                                      # gronda e colmo del foyer
SC, SR, SD = 18.9, 9.90, -51.8                             # sala: asse, raggio, centro del semicerchio
PS, PD = (11.3, 28.9), (-86.4, -70.4)                      # palcoscenico: x e d
RETRO = [(3.85, -66.4), (-0.15, -82.3), (-1.05, -94.7), (15.2, -98.7), (17.6, -88.1), (17.6, -86.3), (11.4, -86.3), (11.4, -70.3), (7.6, -70.3), (7.2, -67.0)]
ANELLO = [(4.25, -40.0), (18.4, -36.15), (30.35, -36.35), (29.45, -70.5), (7.6, -70.5), (7.2, -67.1), (5.0, -47.0)]
CORTE = [(8.6, -0.42), (10.95, -0.35), (13.50, -14.1), (9.6, -15.4)]
TERR = [(-11.30, -0.25), (-8.3, -0.42), (8.6, -0.42), (9.6, -15.4), (-4.6, -20.0)]


def quota(p, z):
    return (p[0], z, p[1])


def solaio(mat, pt, sp):
    """falda: contorno di punti (x, z, d) visto da sopra, spessa sp."""
    n = len(pt)
    v = [kit.P(*p) for p in pt] + [kit.P(x, z - sp, d) for x, z, d in pt]
    top = [[0, k, k + 1] for k in range(1, n - 1)]
    kit.add(mat, v, top + [[n + i for i in t[::-1]] for t in top] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])


def tra2(p, q, t):
    return tuple(a + (b - a) * t for a, b in zip(p, q))


def allunga(p, q, e):
    """il punto q spinto oltre di e metri sulla retta da p."""
    l = math.dist(p, q)
    return tuple(b + (b - a) / l * e for a, b in zip(p, q))


def finestra(c, z0, z1, w, scuri=True, d=0.0):
    """finestra semplice del retro: vetro o persiane verdi."""
    box(BU, c - w, c + w, z0, z1, d - 0.05, d + 0.012)
    box(CR, c - w - 0.10, c + w + 0.10, z0 - 0.09, z0, d - 0.05, d + 0.09)
    e = 0.055
    anello(VE, rett(c - w + e, c + w - e, z0 + e, z1 - e), rett(c - w, c + w, z0, z1), [(1.0, d), (1.0, d + 0.045), (0.0, d + 0.045), (0.0, d)])
    box(VE, c - 0.035, c + 0.035, z0, z1, d, d + 0.04)
    if scuri:
        n = max(3, round((z1 - z0 - 2 * e) / 0.13))
        for k in range(n):
            z = z0 + e + (z1 - z0 - 2 * e) * (k + 0.5) / n
            wedge(VE, c - w + e, c + w - e, [(d + 0.005, z - 0.02), (d + 0.035, z - 0.05), (d + 0.035, z - 0.035), (d + 0.005, z + 0.05)])
    lontana(VE, rett(c - w, c + w, z0, z1), d, d + 0.05, False)


def foyer():
    lastra(IG, [FL, BL, RR, FR][::-1], -0.3, ZG)
    m = tra2(FL, FR, 0.515), tra2(BL, RR, 0.515)
    for p, q, c in ((FL, FR, m[0]), (RR, BL, m[1])):
        with parete(p, q) as h:
            t = -h + 2 * h * (0.515 if p == FL else 0.485)
            prism(IG, [(-h, ZG - 0.02), (h, ZG - 0.02), (t, ZR - 0.04)], -0.40, 0.0)
            if p == FL:
                sagoma(CR, [(-h - 0.25, ZG - 0.14), (t, ZR - 0.04), (h + 0.25, ZG - 0.14)], [(-0.14, 0.02), (-0.13, 0.06), (-0.04, 0.09), (-0.02, 0.15), (0.03, 0.16)], 0.0, -0.10)
                U = lambda x: (x - (FL[0] + FR[0]) / 2) / 0.952
                finestra(U(4.68), 10.18, 12.15, 1.08)
                finestra(U(9.21), 7.98, 9.12, 0.62, False)
                tube(CR, (h - 0.35, 4.5, 0.09), (h - 0.35, 9.4, 0.09), 0.055, seg=8)
                tube(CR, (h - 0.35, 9.4, 0.09), (h - 0.05, 10.45, 0.09), 0.055, seg=8)
    # tetto a due falde di lamiera, col lucernario sul colmo
    r0, r1 = allunga(m[1], m[0], 0.28), m[1]
    for s, e0, e1 in ((-1, FL, BL), (1, FR, RR)):
        lat = 0.30 * s
        a, b = allunga(e1, e0, 0.28), e1
        a, b = (a[0] + lat, a[1]), (b[0] + lat, b[1])
        q = [quota(a, ZG - 0.02), quota(r0, ZR), quota(r1, ZR), quota(b, ZG - 0.02)]
        solaio(LM, q if s < 0 else q[::-1], 0.12)
    cx = lambda t: tra2(m[0], m[1], t)
    a, b = cx(0.14), cx(0.60)
    for s in LAT:
        g = [(a[0] + s * 0.15, ZR + 0.06, a[1]), (b[0] + s * 0.15, ZR + 0.06, b[1]), (b[0] + s * 1.35, ZR - 0.36, b[1]), (a[0] + s * 1.35, ZR - 0.36, a[1])]
        solaio(VL if s < 0 else LM, g if s > 0 else g[::-1], 0.10)
    # finestre alte sul fianco sinistro, verso il giardino interno (stima)
    with parete(BL, FL) as h:
        for k in range(4):
            finestra(-h + 2 * h * (k + 0.5) / 4, 7.4, 9.2, 0.55)


def davanti_basso():
    """terrazza dietro il parapetto, falda bassa ai piedi del frontone, casotto a sinistra, cortiletto a destra."""
    lastra(IN, TERR[::-1], -0.3, 5.18)
    lastra(TE, [(-11.0, -0.40), (-8.3, -0.44), (8.5, -0.44), (9.5, -15.2), (-4.6, -19.8)][::-1], 5.10, 5.25)
    lastra(IR, CORTE[::-1], -0.3, 3.55)
    lastra(TE, [(8.7, -0.46), (10.8, -0.46), (13.3, -14.0), (9.7, -15.2)][::-1], 3.5, 3.62)
    f = tra2(FL, FR, 0.80)
    solaio(LM, [(-5.05, 6.30, -16.3), (9.15, 6.30, -11.75), (f[0], 7.35, f[1]), (FL[0], 7.35, FL[1])], 0.14)
    lastra(IG, [(-5.0, -16.45), (9.1, -11.95), (f[0], f[1]), (FL[0], FL[1])], 5.0, 6.30)
    lastra(IG, [(-6.25, -13.2), (-3.2, -13.2), (-3.2, -19.4), (-4.4, -19.4)], 5.0, 7.95)
    solaio(LM, [(-6.45, 8.85, -13.0), (-3.0, 8.05, -13.0), (-3.0, 8.05, -19.5), (-4.45, 8.85, -19.5)], 0.14)
    prism(IG, [(-6.25, 7.9), (-3.2, 7.9), (-3.2, 7.98), (-6.25, 8.72)], -13.6, -13.2)


def ferro_cavallo(r, d1=PD[1], n=16, e=0.0):
    """pianta della sala in senso antiorario visto da sopra (x a destra, d verso il viale)."""
    return [(SC + r, d1 - e), (SC + r, SD)] + [(SC + r * math.cos(math.pi * k / n), SD + r * math.sin(math.pi * k / n)) for k in range(1, n)] + [(SC - r, SD), (SC - r, d1 - e)]


def sala():
    # gallerie basse attorno, col parapetto; sala piu' alta; cornice di gronda; tetto col colmo e il ventaglio di spicchi davanti
    lastra(IR, ANELLO, -0.3, 8.62)
    lastra(TE, [(4.6, -40.1), (18.4, -36.45), (30.0, -36.7), (29.15, -70.3), (7.9, -70.3), (7.5, -67.1), (5.3, -47.0)], 8.55, 8.70)
    corsa(CR, [ANELLO[5], ANELLO[6], ANELLO[0]][::1] if False else [ANELLO[4], ANELLO[5], ANELLO[6], ANELLO[0]], [(0.0, 8.35), (0.05, 8.38), (0.12, 8.50), (0.12, 8.58), (0.0, 8.62), (0.0, 9.15), (0.05, 9.17), (0.05, 9.27), (0.0, 9.30)], -0.28)
    corsa(CR, [ANELLO[1], ANELLO[2], ANELLO[3]], [(0.0, 8.35), (0.05, 8.38), (0.12, 8.50), (0.12, 8.58), (0.0, 8.62), (0.0, 9.15), (0.05, 9.17), (0.05, 9.27), (0.0, 9.30)], -0.28)
    h = ferro_cavallo(SR, n=20)
    lastra(IR, h, 8.4, 11.05)
    corsa(CR, h[::-1], [(0.0, 10.62), (0.05, 10.66), (0.07, 10.80), (0.20, 10.90), (0.24, 10.92), (0.24, 11.04), (0.0, 11.10)], -0.30)
    e = ferro_cavallo(SR + 0.18, n=20)
    zc, ze = 13.05, 11.12
    a, b = (SC, zc, PD[1]), (SC, zc, SD + 0.0)
    solaio(LM, [(SC + SR + 0.18, ze, PD[1]), a, b, (SC + SR + 0.18, ze, SD)][::-1], 0.12)
    solaio(LM, [(SC - SR - 0.18, ze, PD[1]), a, b, (SC - SR - 0.18, ze, SD)], 0.12)
    arco_ = e[1:-1]
    for p, q in zip(arco_, arco_[1:]):
        solaio(LM, [b, (q[0], ze, q[1]), (p[0], ze, p[1])], 0.12)
    for k in range(6):                                     # contrafforti leggeri del tamburo, da un occhio all'altro (stima)
        t = math.pi * (0.62 + 0.38 * k / 5)
        x, d = SC + SR * math.cos(t), SD + SR * math.sin(t)
        with girato(x, d, math.pi / 2 - t):
            box(CR, -0.16, 0.16, 8.6, 10.7, -0.05, 0.07)


def torre_scenica():
    x0, x1, d0, d1 = *PS, *PD
    box(IR, x0, x1, -0.3, 15.55, d0, d1)
    giro = [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)]
    corsa(CR, giro, [(0.0, 15.0), (0.05, 15.04), (0.07, 15.18), (0.22, 15.30), (0.27, 15.32), (0.27, 15.46), (0.0, 15.56)], -0.30)
    corsa(CR, giro, [(0.0, 11.7), (0.06, 11.73), (0.09, 11.84), (0.09, 11.92), (0.0, 11.97)], -0.10)
    c, zr = 20.1, 18.0
    for a, s in ((d1, 1), (d0, -1)):
        prism(IR, [(x0, 15.5), (x1, 15.5), (c, zr - 0.05)], min(a, a - 0.4 * s), max(a, a - 0.4 * s))
    solaio(LM, [(x0 - 0.35, 15.50, d0 - 0.25), (c, zr, d0 - 0.25), (c, zr, d1 + 0.25), (x0 - 0.35, 15.50, d1 + 0.25)][::-1], 0.14)
    solaio(LM, [(c, zr, d0 - 0.25), (x1 + 0.35, 15.50, d0 - 0.25), (x1 + 0.35, 15.50, d1 + 0.25), (c, zr, d1 + 0.25)][::-1], 0.14)
    for p, q in (((x0, d0), (x0, d1)), ((x1, d1), (x1, d0)), ((x1, d0), (x0, d0))):       # lesene e finestrelle alte
        with parete(p, q) as h:
            n = round(2 * h / 4.0)
            for k in range(n + 1):
                x = -h + 0.30 + (2 * h - 0.60) * k / n
                box(CR, x - 0.28, x + 0.28, 0.0, 15.05, -0.02, 0.07)
            for k in range(n):
                finestra(-h + 2 * h * (k + 0.5) / n, 12.6, 14.1, 0.50)


def corpo_retro():
    """i corpi bassi verso il Teatro Apollo: camerini, ingresso artisti, portone delle scene (disegno di fantasia sobria: da qui non ci sono foto)."""
    lastra(IR, RETRO, -0.3, 8.55)
    lastra(TE, [(3.6, -66.9), (0.15, -82.3), (-0.75, -94.5), (15.0, -98.4), (17.4, -88.1), (11.3, -86.2), (11.3, -70.5), (7.6, -70.5), (7.0, -67.3)], 8.5, 8.63)
    giro = [RETRO[k] for k in (4, 3, 2, 1, 0)]
    corsa(CR, giro, [(0.0, 8.10), (0.05, 8.13), (0.08, 8.28), (0.22, 8.40), (0.25, 8.42), (0.25, 8.54), (0.0, 8.60), (0.0, 9.05), (0.05, 9.07), (0.05, 9.18), (0.0, 9.21)], -0.28)
    corsa(CR, giro, [(0.0, 4.40), (0.05, 4.43), (0.07, 4.56), (0.0, 4.62)], -0.10)
    corsa(GS, giro, [(0.07, -0.3), (0.07, 0.78), (0.04, 0.84), (0.0, 0.88)], -0.10)
    for p, q, porte in ((RETRO[2], RETRO[1], {2: "scene"}), (RETRO[1], RETRO[0], {1: "artisti"}), (RETRO[3], RETRO[2], {})):
        with parete(p, q) as h:
            n = round(2 * h / 3.2)
            for k in range(n):
                c = -h + 2 * h * (k + 0.5) / n
                finestra(c, 5.45, 7.35, 0.52)
                if porte.get(k) == "scene":
                    box(CR, c - 1.55, c + 1.55, -0.1, 3.95, -0.02, 0.06)
                    box(VE, c - 1.35, c + 1.35, -0.1, 3.75, 0.0, 0.075)
                    for j in range(4):
                        for i in range(4):
                            pannello(c - 1.35 + 2.7 * (i + 0.5) / 4, 0.12 + 0.90 * j, 0.92 + 0.90 * j, 0.27, 0.075, False)
                elif porte.get(k) == "artisti":
                    box(CR, c - 0.85, c + 0.85, -0.1, 2.85, -0.02, 0.06)
                    ante(c - 0.65, c + 0.65, -0.05, 2.65, 0.075, 2, 3, 0.2)
                else:
                    finestra(c, 1.55, 3.35, 0.52)


def dietro():
    davanti_basso()
    foyer()
    sala()
    torre_scenica()
    corpo_retro()


# ---- collisioni ----------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in LAT:
            box(IN, *tra(s, 4.45, X0), -0.35, ZP, -0.45, 0.02)
            box(IN, *tra(s, RA, 4.45), ZA, ZP, -0.45, DP + 0.02)
            box(CO, *tra(s, RA, X0), 4.95, 5.24, 0.0, 0.42)
            box(IN, *tra(s, 6.77, X0), -0.35, 4.6, -0.1, 0.15)
            box(VE, *tra(s, 6.95, 8.13), 1.17, 2.80, 0.1, 0.32)
            for x0, x1 in PIL:
                box(IN, *tra(s, x0, x1), -0.35, 4.6, -0.45, 0.15)
            box(VE, *tra(s, 2.2, 3.62), 0.2, 4.6, -0.45, DV)
            with capo(s) as X:
                m = (XE[s] - X0) / 2
                box(IN, -m, m, -0.35, ZP, -0.45, 0.02)
                box(CO, -m, m, 4.95, 5.24, 0.0, 0.42)
                a, b = tra(s, 9.88, XE[s])
                box(IN, X(a), X(b), -0.35, 4.6, 0.0, 0.13)
                box(VE, X(a), X(b), 1.71, 3.9, 0.1, 0.36)
            for x in (1.82, 7.52):
                lathe(FV, s * x, 0.92, 3.10, [(0.0, 0.15), (0.76, 0.32), (1.27, 0.08)], seg=6)
        box(VE, -1.45, 1.45, 0.2, 4.85, -0.45, DV)
        prism(IN, tutto_sesto(0, 1.76, 4.85, ZC, 8), -0.45, -0.34)
        g = kit.arc_pts(0, ZC, 1.76, 1.76, 0, math.pi, 8)
        i = kit.arc_pts(0, ZC, RA, RA, 0, math.pi, 8)
        for k in range(8):
            prism(IN, [g[k], g[k + 1], i[k + 1], i[k]], -0.4, 0.42)
        box(GR, -6.80, 6.80, -0.15, ZS, -0.4, 0.40)
        box(GR, -7.40, 7.40, -0.15, 0.17, -0.4, 0.76)
        box(GR, 8.2, 9.8, -0.15, 0.16, -0.3, 0.32)
        for x, d, r, alto in VASI:
            lathe(CT, x, d, -0.15, [(0.0, 0.54), (0.73, 0.69)], seg=8)
            lathe(FO, x, d, 0.55, [(0.0, 0.6), (0.45, r * 0.9), (alto - 0.65, r * 0.6)], seg=8)
        lastra(IN, TERR[::-1], -0.3, 5.25)
        lastra(IR, CORTE[::-1], -0.3, 3.6)
        lastra(IG, [(-6.25, -13.2), (-3.2, -13.2), (-3.2, -19.4), (-4.4, -19.4)], 5.0, 8.4)
        t = tra2(FL, FR, 0.80)
        lastra(LM, [(-5.0, -16.45), (9.1, -11.95), t, FL], 5.0, 6.8)
        lastra(IG, [FL, BL, RR, FR][::-1], -0.3, ZG)
        a, b = tra2(FL, FR, 0.515), tra2(BL, RR, 0.515)
        v = [kit.P(*quota(p, z)) for p, z in ((FL, ZG), (FR, ZG), (a, ZR), (BL, ZG), (RR, ZG), (b, ZR))]
        kit.add(LM, v, [[0, 1, 2], [4, 3, 5], [0, 2, 5, 3], [1, 4, 5, 2], [0, 3, 4, 1]])
        lastra(IR, ANELLO, -0.3, 9.0)
        lastra(IR, ferro_cavallo(SR, n=8), 8.8, 11.1)
        lastra(LM, ferro_cavallo(SR * 0.5, n=6), 11.0, 12.6)
        box(IR, *PS, -0.3, 15.55, *PD)
        x0, x1 = PS
        v = [kit.P(*p) for d in PD for p in ((x0, 15.5, d), (x1, 15.5, d), (20.1, 18.0, d))]
        kit.add(LM, v, [[0, 2, 1], [3, 4, 5], [0, 3, 5, 2], [1, 2, 5, 4], [0, 1, 4, 3]])
        lastra(IR, RETRO, -0.3, 9.0)
    solo_urto(f)


VASI = ((-9.10, 5.70, 1.20, 1.62), (9.60, 3.30, 1.45, 1.88))


def lamiera(nome, seme, n=128):
    """pannelli di lamiera chiara: nervature sottili e macchie di pioggia."""
    from casarano_casaranello import salva
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    t = 0.97 + 0.04 * nebbia(rng, n, 1.3) - 0.16 * ((x % 16) < 1.5) + 0.05 * ((x % 16) == 2)
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


def scaglie(nome, seme, n=256):
    """pietra scalpellata e verniciata di verde: fondo scuro nei cavi, creste consumate piu' chiare."""
    from casarano_casaranello import salva
    rng = np.random.default_rng(seme)
    a = np.fft.fft2(rng.normal(size=(n, n)))
    fz, fx = np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]
    h = np.real(np.fft.ifft2(a * np.exp(-2 * (math.pi ** 2) * ((fz * 2.2) ** 2 + (fx * 3.8) ** 2))))
    h = np.argsort(np.argsort(h.ravel())).reshape(n, n) / (n * n - 1)
    k = (0.50 + 0.62 * h + 0.45 * np.clip(h - 0.74, 0, 1) * 2.0 + rng.normal(0, 0.03, (n, n)))[..., None]
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * k, 0, 1), FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, YF), (1.0, YF))
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    muri()
    trabeazione()
    arcone(D)
    pilastri()
    porte_centro()
    porte_arco()
    capi()
    bacheche()
    lampioni()
    gradini()
    for k, (x, d, r, alto) in enumerate(VASI):
        cespuglione(x, d, r, alto, 300 + 20 * k)
    dietro()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.32
    ob["lod1_fermi"] = ",".join((IN, CR, IG, IR, LM, TE, BU, GR, LS, BV, M1))
    ob["lod1_via"] = ",".join((BR, FV, FE, VL, VC, MS, OA, FG, GS))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1884, {
        CO: r(0.07, 0.0), VE: r(0.10, 0.0), VC: r(0.08, 0.0), BV: r(0.20, 0.01), FV: r(0.14, 0.004), FE: r(0.08, 0.0), VL: r(0.05, 0.0), BU: r(0.05, 0.0), GR: r(0.09, 0.004), OC: r(0.14, 0.004), OB: r(0.12, 0.0), OA: r(0.14, 0.0),
        MS: r(0.12, 0.0), CT: r(0.14, 0.02), FO: r(0.30, 0.02), FG: r(0.26, 0.01), M1: r(0.04, 0.0), M2: r(0.04, 0.0), M3: r(0.04, 0.0), M4: r(0.04, 0.0), GS: r(0.18, 0.02), CR: r(0.08, 0.002)})
    mpm.FILE = FILE                             # le funzioni prese dagli altri modelli scrivono col prefisso di questo
    img[IN] = intonaco(IN, 21)
    img[IG] = intonaco(IG, 8)
    img[IR] = intonaco(IR, 35)
    img[TE] = mpm.conci(TE, 9, ((1.0, 1.0, 1.0), (0.94, 0.94, 0.94), (1.05, 1.04, 1.02)), 4, giunto=0.4, malta=0.80, largo=(30, 46), sporco=0.30)
    img[BR] = scaglie(BR, 17)
    img[LS] = mpm.conci(LS, 4, ((1.0, 1.0, 1.0), (0.97, 0.97, 0.97), (1.02, 1.02, 1.01)), 6, giunto=0.5, malta=0.80, largo=(60, 110), macchie=0.10)
    img[LM] = lamiera(LM, 11)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
