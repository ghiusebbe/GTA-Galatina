"""
Cattedrale di Sant'Agata, Gallipoli. Facciata in carparo a due ordini (prima pietra 1629, data 1696 sul coronamento), campanile con l'orologio.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_cattedrale.blend --python Modelli/gallipoli_cattedrale.py [-- bozza]
    blender -b Modelli/gallipoli_cattedrale.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto incrociate con Tools/fotocamera_foto.py (Tools/sorgenti/gallipoli_cattedrale/misure.json); la scala viene dalla larghezza della
facciata su OpenStreetMap, 25 m. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z da terra, d sporgenza dal muro. La soglia delle porte sta a 0,50.
Le quote della facciata sono quelle lette sulle foto raddrizzate con le prime camere, troppo alte del 12-13%: Quota le riporta a quelle
vere mentre si costruisce, con la tabella VERE. Fianchi, corpo e torre sono già in quote vere.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, cyl, disc, half_disc, lathe, prism, slab, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, chiocciola, curva, nastro, posa  # noqa: E402

ID = "gallipoli_cattedrale"
MEZZA = 12.5
SOGLIA = 0.50
M, ME, CO, OM, FR, FI, ST = "gct_muro", "gct_membri", "gct_cornice", "gct_ombra", "gct_fregio", "gct_figure", "gct_statua"
ZO, DE, PO, BU, FE, FL = "gct_zoccolo", "gct_dentelli", "gct_porta", "gct_buio", "gct_ferro", "gct_fianco"
CA, CB, PC, TE, GI, SO = "gct_calce", "gct_calce_grigia", "gct_pietra_chiara", "gct_coppi", "gct_gradino", "gct_solco"
kit.COLORS.update({
    M: (0.86, 0.69, 0.50), ME: (0.84, 0.67, 0.48), CO: (0.62, 0.48, 0.34), OM: (0.40, 0.29, 0.19), FR: (0.85, 0.68, 0.49), FI: (0.87, 0.71, 0.53),
    ST: (0.88, 0.80, 0.67), ZO: (0.74, 0.59, 0.42), DE: (0.70, 0.55, 0.37), PO: (0.24, 0.17, 0.11), BU: (0.08, 0.07, 0.06), FE: (0.13, 0.13, 0.14),
    FL: (0.80, 0.64, 0.45), CA: (0.90, 0.88, 0.84), CB: (0.80, 0.78, 0.74), PC: (0.84, 0.76, 0.62), TE: (0.80, 0.60, 0.46), GI: (0.78, 0.72, 0.62), SO: (0.62, 0.48, 0.32),
})
kit.TILE.update({M: 3.6, ME: 2.4, CO: 3.0, OM: 2.0, FR: 1.0, FI: 1.5, ST: 1.5, ZO: 3.0, DE: 1.0, PO: 1.5, BU: 1.0, FE: 1.0, FL: 4.4, CA: 4.0, CB: 4.0, PC: 3.0,
                 TE: 2.4, GI: 2.0, SO: 1.5})
A, B = (-12.49, -11.99), (12.49, -12.00)                   # lato della facciata nella pianta (coordinate del .blend)



class Quota:
    """traduce le quote lette sulla facciata in quote vere; ciò che è tondo o scolpito si sposta senza schiacciarsi."""
    K, attiva, centro = 0.878, False, None
    VERE = ((0.0, 0.0), (0.5, 0.5), (13.88, 12.26), (18.40, 16.15), (21.78, 18.75), (25.12, 21.45), (28.0, 23.75))
    punto = staticmethod(kit.P)

    @classmethod
    def vera(cls, z):
        return z if not cls.attiva else float(np.interp(z, *zip(*cls.VERE)))

    @classmethod
    def P(cls, x, z, d):
        return cls.punto(x, cls.vera(z) if cls.centro is None else cls.vera(cls.centro) + z - cls.centro, d)

    @classmethod
    def tondo(cls, f, i):
        def g(*a, **k):
            prima, cls.centro = cls.centro, a[i] if cls.centro is None else cls.centro
            try:
                return f(*a, **k)
            finally:
                cls.centro = prima
        return g


kit.P = Quota.P
ball, disc = Quota.tondo(ball, 2), Quota.tondo(disc, 2)
chiocciola, _posa = Quota.tondo(chiocciola, 2), Quota.tondo(posa, 3)


def posa(mat, scultura_, x, z, d, k=1.0, s=1, kz=None, giro=0.0, inc=0.0):
    q = Quota.K if Quota.attiva else 1.0
    _posa(mat, scultura_, x, z, d, k * q, s, kz and kz * q, giro, inc)


PORTA, NICCHIA = 8.33, 4.70                                # assi delle campate
# lesene giganti di ogni metà: da, a, sporgenza, quante scanalature
LESENE = ((2.85, 3.65, 0.42, 8), (5.80, 6.55, 0.42, 7), (6.55, 7.10, 0.22, 4), (10.05, 10.90, 0.42, 8), (10.98, 12.50, 0.26, 14))
ALTE = ((2.90, 3.60, 0.36, 7), (5.85, 6.55, 0.36, 7), (6.60, 7.10, 0.18, 4))


def X(s, a, b):
    """tratto da a a b a destra (s = 1) o il suo specchio a sinistra (s = -1)."""
    return (s * a, s * b) if s > 0 else (-b, -a)


def fascia(mat, tratti, z0, z1, sporto, dietro=0.4, capi=(1, 1)):
    """fascia orizzontale che segue le risalite: tratti = [(x0, x1, d)]; gira di fianco nei tratti in fuori e ai capi liberi."""
    base = min(t[2] for t in tratti)
    a, b = min(t[0] for t in tratti), max(t[1] for t in tratti)
    for x0, x1, d in tratti:
        e0 = sporto if d > base + 0.01 or (x0 == a and capi[0]) else 0.0
        e1 = sporto if d > base + 0.01 or (x1 == b and capi[1]) else 0.0
        box(mat, x0 - e0, x1 + e1, z0, z1, d - dietro, d + sporto)


def lesena(x0, x1, d, z0, z1, n, s, dietro=0.4, terzo=None):
    """lesena scanalata: corpo, listelli in rilievo e solchi più scuri; sotto `terzo` le scanalature sono riempite (rudentate)."""
    a, b = X(s, x0, x1)
    box(ME, a, b, z0, z1, d - dietro, d)
    w = (b - a - 0.06) / n
    for k in range(n):
        x = a + 0.03 + w * (k + 0.5)
        box(SO, x - w * 0.30, x + w * 0.30, z0 + 0.12, z1 - 0.16, d, d + 0.004)
        if terzo:
            tube(ME, (x, z0 + 0.10, d - 0.012), (x, terzo, d - 0.012), w * 0.32, seg=6)
    for k in range(n + 1):
        x = a + 0.03 + w * k
        box(ME, max(a, x - w * 0.20), min(b, x + w * 0.20), z0 + 0.06, z1 - 0.06, d, d + 0.045)
    box(ME, a, b, z0, z0 + 0.10, d, d + 0.045)
    box(ME, a, b, z1 - 0.10, z1, d, d + 0.045)


def arco_ribassato(x, z, mezza, freccia, n=12):
    """punti di un arco ribassato largo 2 x mezza e alto `freccia`, da sinistra a destra."""
    r = (mezza * mezza + freccia * freccia) / (2 * freccia)
    t = math.asin(min(1.0, mezza / r))
    return [(x + r * math.sin(-t + 2 * t * i / n), z + freccia - r + r * math.cos(-t + 2 * t * i / n)) for i in range(n + 1)]


def goccia(x, z, r, alto, d, s=1):
    """foro a goccia della balaustra dell'attico, visto come fondo scuro."""
    pts = [(x, z + s * alto)] + [(x + s * r * math.cos(t), z + s * r * math.sin(t)) for t in (0.5, -0.4, -1.57, -2.74, -3.64)]
    prism(BU, pts[::-1], d, d + 0.006)


def balaustra(x0, x1, z0, z1, d, passo=0.31):
    """fascia traforata dell'attico: due file di colonnine panciute con i fori a goccia, divise da una modanatura."""
    n = max(1, round((x1 - x0) / passo))
    p, zm = (x1 - x0) / n, (z0 + z1) / 2 - 0.02
    box(FR, x0, x1, z0, z1, d - 0.2, d)
    box(ME, x0, x1, zm - 0.05, zm + 0.05, d, d + 0.09)
    box(DE, x0, x1, zm - 0.10, zm - 0.05, d, d + 0.06)
    h = z1 - zm - 0.05
    for i in range(n):
        c = x0 + p * (i + 0.5)
        goccia(c, zm + 0.05 + h * 0.56, p * 0.27, h * 0.40, d, -1)
        goccia(c, z0 + h * 0.44, p * 0.24, h * 0.36, d, 1)
        goccia(c, z0 + h * 0.42, p * 0.20, h * 0.34, d + 0.002, -1)
    for i in range(n + 1):
        c = x0 + p * i
        for zb, g in ((zm + 0.05, 1), (z0, 0)):
            prof = [(0.0, 0.055), (0.06, 0.03), (h * 0.30, 0.035), (h * 0.62, 0.085), (h * 0.80, 0.05), (h, 0.075)]
            lathe(FI, c, d + 0.01, zb, prof if g else [(h - z, r) for z, r in reversed(prof)], seg=6)


def rosone(D, B_, x, z, hx, hz, d, k=1.0):
    """pannello scolpito: rosetta al centro e quattro girali."""
    box(FR, x - hx, x + hx, z - hz, z + hz, d - 0.1, d + 0.015)
    if hx > 0.28:
        posa(FI, B_["fiore"], x, z, d + 0.02, 0.62 * k)
    for sx in (-1, 1):
        for sz in (-1, 1):
            if hx > 0.28 or sx > 0:
                posa(FI, B_["girale"], x + (sx * hx * 0.52 if hx > 0.28 else 0), z + sz * hz * 0.56, d + 0.01, 0.42 * k, sx * sz, giro=0.0 if sz > 0 else math.pi)


def vaso(x, d, z, h, mat=FI, largo=1.0):
    """pinnacolo: piede, coppa baccellata, collo e fiamma di foglie."""
    k, g = h / 1.5, h / 1.5 * largo
    lathe(mat, x, d, z, [(0.0, 0.20 * g), (0.12 * k, 0.20 * g), (0.16 * k, 0.11 * g), (0.26 * k, 0.13 * g), (0.42 * k, 0.28 * g), (0.58 * k, 0.33 * g), (0.70 * k, 0.30 * g),
                         (0.80 * k, 0.15 * g), (0.88 * k, 0.12 * g), (0.94 * k, 0.20 * g), (1.00 * k, 0.18 * g), (1.18 * k, 0.21 * g), (1.36 * k, 0.12 * g), (1.50 * k, 0.03 * g)],
          seg=12, folds=(6, 0.05, 1.5 * k))
    for j in range(6):
        t = 2 * math.pi * j / 6
        ball(mat, x + 0.27 * g * math.cos(t), z + 0.62 * k, d + 0.27 * g * math.sin(t), 0.085 * g, seg=5)
        ball(mat, x + 0.16 * g * math.cos(t + 0.5), z + 1.10 * k, d + 0.16 * g * math.sin(t + 0.5), 0.075 * g, seg=5)


def ricciolo(mat, x, z, r, d0, d1, s, d=0.05):
    """rotolo di pietra: disco spesso con la spirale sulla faccia."""
    disc(mat, x, z, r, d0, d1, seg=14)
    chiocciola(mat, x, z, r, d1, d1 + d, s=s, giri=1.5 if r > 0.19 else 1.0, spesso=0.28)


def tralcio(B_, x, z0, z1, d, largo, denso=0.50):
    """festone verticale: ciocche d'alloro alternate, rivolte in su, con le bacche in mezzo."""
    n = max(2, round((z1 - z0) * (Quota.K if Quota.attiva else 1.0) / (largo * denso)))
    for i in range(n):
        z, q = z0 + (z1 - z0) * (i + 0.5) / n, 1 if i % 2 else -1
        posa(FI, B_["alloro"], x + q * largo * 0.20, z, d - 0.02, largo * 2.5, 1, giro=math.pi / 2 - q * 0.75)
        if i % 3 == 0:
            ball(FI, x - q * largo * 0.18, z, d + largo * 0.10, largo * 0.21, seg=5)


def mensola_s(c, q, z0, z1, d, largo=0.18, sotto=0.14):
    """mensola a S vista di fronte, con i due rotoli di profilo: regge le nicchie e gli architravi."""
    h = z1 - z0
    prof = [(0.0, z0), (d * 0.45, z0), (d * 0.55, z0 + 0.10 * h), (d * 0.38, z0 + 0.28 * h), (d * 0.40, z0 + 0.50 * h), (d * 0.75, z0 + 0.68 * h), (d, z0 + 0.82 * h), (d, z1), (0.0, z1)]
    wedge(ME, c - largo / 2, c + largo / 2, prof)
    for e in (-1, 1):
        box(FI, c + e * largo * 0.36 - 0.02, c + e * largo * 0.36 + 0.02, z0 + 0.04, z1 - 0.12 * h, d * 0.35, d * 0.62)


# ---- ordine basso --------------------------------------------------------------------------------------------------------
Z_BASE, Z_FUSTO, Z_CAP = 1.45, 9.35, 10.00                 # cima della base, cima del fusto, cima del capitello


def ordine_basso(D, S, B_, sol):
    sol(True)
    for s in (-1, 1):
        c = s * PORTA
        a, b = X(s, 7.10, 10.05)                           # campata della porta laterale: porta e finestra
        for q0, q1 in ((a, c - 0.72), (c + 0.72, b)):
            box(M, q0, q1, 0.0, 3.75, -1.0, 0.0)
        box(M, a, b, 3.75, 6.35, -1.0, 0.0)
        for q0, q1 in ((a, c - 0.64), (c + 0.64, b)):
            box(M, q0, q1, 6.35, 7.57, -1.0, 0.0)
        box(M, a, b, 7.57, Z_CAP + 0.02, -1.0, 0.0)
        c = s * NICCHIA                                    # campata della nicchia
        a, b = X(s, 3.65, 5.80)
        box(M, a, b, 0.0, 2.95, -1.0, 0.0)
        for q0, q1 in ((a, c - 0.56), (c + 0.56, b)):
            box(M, q0, q1, 2.95, 5.55, -1.0, 0.0)
        box(M, a, b, 5.55, Z_CAP + 0.02, -1.0, 0.0)
        box(M, *X(s, 1.25, 2.85), 0.0, 9.60, -1.0, 0.0)
        box(M, *X(s, 0.52, 2.85), 9.60, 12.0, -1.0, 0.0)
        box(BU, *X(s, 3.65, 10.0), 0.0, 9.6, -1.2, -0.95)
        for x0, x1, d, n in LESENE:
            box(ME, *X(s, x0, x1), 0.0, Z_CAP, -1.0, d - 0.02)
    box(M, -1.25, 1.25, 6.10, 9.60, -1.0, 0.0)
    sol(False)

    for s in (-1, 1):
        for x0, x1, d, n in LESENE:
            lesena(x0, x1, d, Z_BASE, Z_FUSTO, n, s, terzo=3.95)
            stretta = x1 - x0 > 0.6
            e = 0.10 if stretta else 0.0
            f = 0.10 if x1 > 12 else e
            fuori = x0 > 9
            # zoccolo, cimasa e toro
            box(ZO, *X(s, x0 - e, x1 + f), 0.0, 1.12, -0.65, d + 0.16)
            box(ME, *X(s, x0 - e * 0.7, x1 + f * 0.7), 1.12, 1.22, -0.65, d + 0.13)
            box(ME, *X(s, x0 - e * 0.9, x1 + f * 0.9), 1.22, 1.33, -0.65, d + 0.15)
            box(ME, *X(s, x0 - e * 0.4, x1 + f * 0.4), 1.33, Z_BASE, -0.65, d + 0.07)
            # capitello dorico modanato
            for z0, z1, sp in ((9.35, 9.42, 0.07), (9.42, 9.62, 0.03), (9.62, 9.69, 0.09), (9.69, 9.79, 0.16), (9.79, 9.92, 0.23), (9.92, Z_CAP, 0.27)):
                k = sp if stretta else 0.0
                box(ME, *X(s, x0 - k, x1 + (sp if x1 > 12 else k)), z0, z1, -0.65, d + sp)
            if fuori and x1 > 12:                          # la lesena d'angolo gira sul fianco con le sue scanalature
                for j in range(4):
                    box(ME, *sorted((s * 12.5, s * 12.545)), Z_BASE + 0.06, Z_FUSTO - 0.06, -0.58 + 0.21 * j, -0.50 + 0.21 * j)
        for x0, x1 in ((7.10, 7.40), (9.30, 10.05), (3.65, 5.80)):
            box(ZO, *X(s, x0, x1), 0.0, 1.12, -0.2, 0.12)
            box(ME, *X(s, x0, x1), 1.12, 1.24, -0.2, 0.15)
            box(ME, *X(s, x0, x1), 1.24, 1.40, -0.2, 0.06)

    # trabeazione dorica: architrave, triglifi e metope scolpite, dentelli, foglie, gocciolatoio annerito
    lati = []
    for s in (-1, 1):
        t = [(*X(s, 1.30, MEZZA), 0.02)] + [(*X(s, x0, x1), d - 0.03) for x0, x1, d, n in LESENE]
        lati.append((s, t))
    for s, t in lati:
        capi = (1, 0) if s < 0 else (0, 1)
        fascia(ME, t, 10.00, 10.20, 0.02, 0.7, capi)
        fascia(ME, t, 10.20, 10.38, 0.06, 0.7, capi)
        fascia(ME, t, 10.46, 11.08, 0.02, 0.7, capi)
        fascia(DE, t, 10.34, 10.40, 0.10, 0.4, capi)
        fascia(ME, t, 10.38, 10.46, 0.13, 0.7, capi)
        fascia(ME, t, 11.08, 11.16, 0.10, 0.7, capi)
        fascia(DE, t, 11.16, 11.34, 0.19, 0.7, capi)
        fascia(FR, t, 11.34, 11.50, 0.28, 0.7, capi)
        fascia(OM, t, 11.50, 11.54, 0.36, 0.7, capi)
        fascia(ME, t, 11.54, 11.68, 0.40, 0.7, capi)
        fascia(CO, t, 11.68, 11.95, 0.47, 0.7, capi)
        for x0, x1, d in t[1:]:                            # dentelli veri sotto la cornice
            pass
        for a, b, d in ((*X(s, 1.42, 2.85), 0.02), (*X(s, 3.65, 5.80), 0.02), (*X(s, 7.10, 10.05), 0.02), *[q for q in t[1:]]):
            n = max(1, round((b - a) / 0.155))
            for i in range(n):
                x = a + (b - a) * (i + 0.5) / n
                box(ME, x - 0.045, x + 0.045, 11.17, 11.33, d + 0.12, d + 0.265)
            m = max(1, round((b - a) / 0.86))              # triglifo + metopa
            p = (b - a) / m
            for i in range(m):
                x = a + p * (i + 0.25)
                if p > 0.7:
                    for j in range(4):
                        box(ME, x - 0.19 + 0.10 * j, x - 0.13 + 0.10 * j, 10.50, 11.04, d, d + 0.075)
                    x = a + p * (i + 0.75)
                box(FR, x - 0.20, x + 0.20, 10.52, 11.02, d, d + 0.032)
                k = (i + (3 if s > 0 else 0)) % 4
                nome, q = (("fiore", 0.62), ("vaso_fregio", 0.46), ("testina_piccola", 0.62), ("girale", 0.44))[k]
                posa(FI, B_[nome], x, 10.54 if nome == "vaso_fregio" else 10.77, d + 0.03, q, 1 if i % 2 else -1)
        porta_laterale(D, S, B_, s * PORTA, s)
        nicchia_bassa(D, S, s * NICCHIA, s)


def ante(c, w, z0, z1, d, colonne, righe):
    """portone di legno a riquadri."""
    box(PO, c - w, c + w, z0, z1, d - 0.08, d)
    p, h = w / colonne, (z1 - z0 - 0.08) / righe
    for i in range(colonne * 2):
        for j in range(righe):
            x0, z = c - w + i * p, z0 + 0.06 + j * h
            box(PO, x0 + 0.04, x0 + p - 0.04, z + 0.04, z + h - 0.04, d, d + 0.04)
            box(PO, x0 + 0.09, x0 + p - 0.09, z + 0.09, z + h - 0.09, d + 0.04, d + 0.065)
    box(BU, c - 0.012, c + 0.012, z0, z1, d, d + 0.045)


def porta_laterale(D, S, B_, c, s):
    ante(c, 0.72, SOGLIA, 3.75, -0.62, 2, 8)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.72, c + q * 0.79)), SOGLIA, 3.86, 0.0, 0.10)
        box(ME, *sorted((c + q * 0.79, c + q * 0.92)), SOGLIA, 3.90, 0.0, 0.06)
        cc = c + q * 1.08                                  # paraste sottili con peduccio e mensola
        box(ME, cc - 0.12, cc + 0.12, SOGLIA, 3.55, 0.0, 0.10)
        box(M, cc - 0.07, cc + 0.07, 0.75, 3.30, 0.10, 0.13)
        box(ME, cc - 0.14, cc + 0.14, 3.55, 3.62, 0.0, 0.16)
        for j in range(3):
            box(ME, cc - 0.10 + 0.075 * j, cc - 0.05 + 0.075 * j, 3.62, 3.92, 0.10, 0.15)
        box(ME, cc - 0.16, cc + 0.16, 3.92, 4.00, 0.0, 0.19)
        mensola_s(cc, q, 4.00, 4.48, 0.22, 0.22)
        ricciolo(ME, cc, 4.34, 0.115, 0.12, 0.25, -q)
        # mezzo timpano spezzato, concavo
        linea = curva([(c + q * 1.68, 4.80), (c + q * 1.30, 4.87), (c + q * 0.95, 5.02), (c + q * 0.66, 5.30)], 4)
        pts = [(c + q * 1.68, 4.72), (c + q * 0.66, 4.72)] + linea[::-1]
        prism(ME, pts if q < 0 else pts[::-1], 0.0, 0.27)
        nastro(CO, linea, 0.10, 0.0, 0.36)
        nastro(ME, [(x, z - 0.10) for x, z in linea], 0.10, 0.0, 0.31)
        ricciolo(FI, c + q * 0.34, 5.52, 0.13, 0.10, 0.26, q)
        nastro(FI, curva([(c + q * 0.06, 5.10), (c + q * 0.20, 5.30), (c + q * 0.40, 5.38)]), 0.07, 0.08, 0.24)
    box(ME, c - 0.72, c + 0.72, 3.75, 3.86, -0.62, 0.10)
    box(ME, c - 0.92, c + 0.92, 3.86, 3.98, 0.0, 0.07)
    box(FR, c - 0.90, c + 0.90, 4.04, 4.42, 0.0, 0.06)
    box(ME, c - 1.52, c + 1.52, 4.48, 4.56, 0.0, 0.25)
    box(OM, c - 1.56, c + 1.56, 4.56, 4.60, 0.0, 0.28)
    box(CO, c - 1.68, c + 1.68, 4.60, 4.74, 0.0, 0.34)
    ogiva = curva([(c - 0.42, 4.74), (c - 0.30, 5.00), (c - 0.10, 5.25), (c, 5.50)], 4)
    ogiva += [(2 * c - x, z) for x, z in ogiva[::-1][1:]]
    prism(ME, [(c + 0.42, 4.74)] + [(c - 0.42, 4.74)] + ogiva[1:-1], 0.0, 0.22)
    nastro(FI, ogiva, 0.075, 0.0, 0.29)
    posa(FI, S["testina"], c, 4.98, 0.22, 0.34)
    box(FI, c - 0.045, c + 0.045, 5.46, 6.02, 0.08, 0.19)  # crocetta col giglio
    box(FI, c - 0.15, c + 0.15, 5.74, 5.83, 0.08, 0.19)
    ball(FI, c, 5.52, 0.15, 0.09, seg=8)
    # finestrella con la grata, mostra a orecchie e coda di volute
    w, z0, z1 = 0.64, 6.35, 7.57
    box(BU, c - w, c + w, z0, z1, -0.62, -0.55)
    for k in range(-6, 7):                                 # grata a rombi, tagliata sul bordo del vano
        for g in (-1, 1):
            p0, p1 = c + k * 0.22 - g * 0.61, c + k * 0.22 + g * 0.61
            t0 = max(0.0, min(1.0, ((c - w) - p0) / (p1 - p0))) if g > 0 else max(0.0, min(1.0, ((c + w) - p0) / (p1 - p0)))
            t1 = max(0.0, min(1.0, ((c + w) - p0) / (p1 - p0))) if g > 0 else max(0.0, min(1.0, ((c - w) - p0) / (p1 - p0)))
            if t1 - t0 > 0.03:
                tube(FE, (p0 + (p1 - p0) * t0, z0 + 1.22 * t0, -0.42), (p0 + (p1 - p0) * t1, z0 + 1.22 * t1, -0.42), 0.012, seg=4)
    for q in (-1, 1):
        box(ME, *sorted((c + q * w, c + q * 0.92)), 6.02, 7.90, 0.0, 0.035)
        box(ME, *sorted((c + q * 0.92, c + q * 1.10)), 7.06, 7.24, 0.0, 0.05)
        ricciolo(ME, c + q * 1.10, 7.06, 0.115, 0.0, 0.05, -q, 0.04)
        nastro(FI, curva([(c + q * 0.03, 6.18), (c + q * 0.16, 6.30), (c + q * 0.30, 6.20), (c + q * 0.44, 6.10), (c + q * 0.60, 6.16), (c + q * 0.70, 6.02)]), 0.05, 0.03, 0.08)
        # cimasa: architrave, mensoline a ricciolo, frontone curvo spezzato
        box(ME, *sorted((c + q * 0.16, c + q * 0.30)), 8.14, 8.66, 0.0, 0.16)
        ricciolo(ME, c + q * 0.42, 8.24, 0.12, 0.0, 0.12, q)
        nastro(ME, curva([(c + q * 0.32, 8.62), (c + q * 0.36, 8.45), (c + q * 0.50, 8.32)]), 0.06, 0.0, 0.12)
        box(ME, *sorted((c + q * 0.76, c + q * 1.32)), 8.62, 8.74, 0.0, 0.20)
        box(ME, *sorted((c + q * 0.76, c + q * 0.88)), 8.14, 8.62, 0.0, 0.07)
        box(ME, *sorted((c + q * 1.16, c + q * 1.24)), 7.96, 8.62, 0.0, 0.05)
        meta = [p for p in arco_ribassato(c, 8.76, 1.42, 0.58, 16) if q * (p[0] - c) >= 0.17]
        nastro(ME, meta, 0.17, 0.0, 0.27)
        nastro(CO, [(x, z + 0.10) for x, z in meta], 0.07, 0.0, 0.34)
    box(ME, c - w, c + w, 6.24, 6.35, -0.55, 0.05)
    box(ME, c - 1.24, c + 1.24, 8.06, 8.14, 0.0, 0.12)
    box(ME, c - 1.18, c + 1.18, 8.00, 8.06, 0.0, 0.07)
    posa(FI, B_["conchiglia"], c, 9.42, 0.10, 0.50)


def nicchia_bassa(D, S, c, s):
    box(ME, c - 0.56, c + 0.56, 2.95, 5.55, -0.74, -0.68)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.56, c + q * 0.72)), 2.95, 5.62, -0.68, 0.10)
        box(ME, *sorted((c + q * 0.72, c + q * 0.86)), 2.95, 5.48, 0.0, 0.06)
        cc = c + q * 0.84
        mensola_s(cc, q, 5.42, 5.98, 0.30, 0.20)
        ricciolo(ME, cc + q * 0.02, 5.84, 0.12, 0.10, 0.32, -q)
        cc = c + q * 0.70                                  # mensole a S sotto il davanzale
        linea = curva([(cc + q * 0.12, 2.62), (cc + q * 0.20, 2.45), (cc + q * 0.06, 2.22), (cc - q * 0.02, 1.95), (cc + q * 0.06, 1.62)], 3)
        nastro(ME, linea, [0.20 - 0.006 * i for i in range(len(linea))], 0.0, 0.30)
        ricciolo(ME, cc + q * 0.10, 2.60, 0.14, 0.0, 0.40, q)
        box(ME, *sorted((c + q * 0.24, c + q * 0.40)), 6.15, 6.48, 0.0, 0.32)
        box(ME, *sorted((c + q * 0.80, c + q * 0.98)), 6.15, 6.48, 0.0, 0.34)
    box(ME, c - 0.92, c + 0.92, 2.74, 2.82, 0.0, 0.46)
    box(CO, c - 0.98, c + 0.98, 2.82, 2.95, -0.68, 0.54)
    box(ME, c - 0.72, c + 0.72, 5.55, 5.62, -0.68, 0.10)
    box(ME, c - 0.90, c + 0.90, 5.66, 5.98, 0.0, 0.14)
    for z0, z1, sp in ((5.98, 6.06, 0.24), (6.06, 6.15, 0.30)):
        box(ME, c - 0.70 - sp, c + 0.70 + sp, z0, z1, 0.0, sp)
    box(M, c - 0.86, c + 0.86, 6.15, 6.48, 0.0, 0.16)
    box(ME, c - 1.06, c + 1.06, 6.48, 6.60, 0.0, 0.30)
    prism(ME, [(c - 1.0, 6.60), (c + 1.0, 6.60), (c, 7.06)], 0.0, 0.22)
    for q in (-1, 1):
        nastro(ME, [(c + q * 1.10, 6.64), (c, 7.08)], 0.10, 0.0, 0.32)
        nastro(CO, [(c + q * 1.16, 6.70), (c, 7.17)], 0.07, 0.0, 0.37)
    # base della statua e statua
    box(ST, c - 0.42, c + 0.42, 2.95, 3.03, -0.55, 0.10)
    lathe(ST, c, -0.22, 3.03, [(0.0, 0.40), (0.06, 0.40), (0.12, 0.30), (0.22, 0.34), (0.30, 0.42), (0.36, 0.42)], seg=12)
    for q in (-1, 1):
        ricciolo(ST, c + q * 0.42, 3.10, 0.09, -0.02, 0.06, q)
    if s < 0:
        posa(ST, S["prete"], c, 3.38, -0.22, 1.10)
    else:
        posa(ST, S["sebastiano"], c, 3.38, -0.24, 1.86)
    # riquadro liscio, ripiano e riccioli sopra il timpano
    for z0, z1, a, b in ((7.62, 7.67, -0.72, 0.72), (8.45, 8.50, -0.72, 0.72)):
        box(ME, c + a, c + b, z0, z1, 0.0, 0.05)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.67, c + q * 0.72)), 7.62, 8.50, 0.0, 0.05)
        nastro(FI, curva([(c + q * 0.04, 7.62), (c + q * 0.18, 7.74), (c + q * 0.38, 7.62), (c + q * 0.62, 7.55)]), 0.05, 0.0, 0.10)
        nastro(FI, curva([(c + q * 0.03, 9.10), (c + q * 0.20, 9.34), (c + q * 0.42, 9.20), (c + q * 0.62, 9.12), (c + q * 0.86, 9.30)]), 0.06, 0.0, 0.10)
        ricciolo(FI, c + q * 0.17, 9.24, 0.085, 0.0, 0.08, q)
    box(ME, c - 0.98, c + 0.98, 8.88, 8.96, 0.0, 0.14)
    box(CO, c - 1.04, c + 1.04, 8.96, 9.04, 0.0, 0.20)


def portale(D, S, B_, sol):
    ante(0.0, 1.25, SOGLIA, 6.10, -0.66, 3, 9)
    sol(True)
    box(PO, -1.25, 1.25, SOGLIA, 6.10, -0.8, -0.72)
    sol(False)
    for s in (-1, 1):
        prism(ST, [(s * 0.60 + 0.21 * math.cos(t), 5.02 + 0.33 * math.sin(t)) for t in [2 * math.pi * k / 14 for k in range(14)]], -0.62, -0.55)
        box("gct_scudo", s * 0.60 - 0.09, s * 0.60 + 0.09, 4.90, 5.12, -0.55, -0.535)
        # stipite e parasta scolpita col capitello
        box(ME, *X(s, 1.25, 1.36), SOGLIA, 6.24, -0.66, 0.16)
        box(ME, *X(s, 1.36, 1.55), SOGLIA, 6.32, 0.0, 0.11)
        cc = s * 1.86
        box(ZO, cc - 0.30, cc + 0.30, 0.0, 1.10, 0.0, 0.40)
        box(ME, cc - 0.33, cc + 0.33, 1.10, 1.24, 0.0, 0.44)
        box(ME, cc - 0.25, cc + 0.25, 1.24, 5.55, 0.0, 0.26)
        box(FR, cc - 0.17, cc + 0.17, 1.42, 5.30, 0.26, 0.29)
        box(ME, *X(s, 2.16, 2.40), 0.0, 6.55, 0.0, 0.14)
        box(ME, cc - 0.29, cc + 0.29, 5.55, 5.63, 0.0, 0.33)
        posa(FI, D["erma"], cc, 5.63, 0.20, 0.66, s)
        box(ME, cc - 0.33, cc + 0.33, 6.42, 6.55, 0.0, 0.46)
        # trabeazione che risalta sulle paraste, col rotolo ionico sotto la cornice
        box(ME, *X(s, 1.56, 2.18), 6.55, 6.68, 0.0, 0.46)
        box(FR, *X(s, 1.58, 2.16), 6.68, 7.28, 0.0, 0.36)
        ricciolo(ME, s * 1.44, 7.05, 0.24, 0.10, 0.62, -s, 0.05)
        box(FR, *X(s, 1.28, 1.60), 6.70, 6.84, 0.0, 0.42)
        box(DE, *X(s, 1.52, 2.24), 7.28, 7.36, 0.0, 0.48)
        for j in range(5):
            box(ME, *X(s, 1.56 + 0.145 * j, 1.64 + 0.145 * j), 7.36, 7.54, 0.0, 0.60)
        box(ME, *X(s, 1.48, 2.30), 7.54, 7.64, 0.0, 0.66)
        box(OM, *X(s, 1.46, 2.36), 7.64, 7.68, 0.0, 0.74)
        box(ME, *X(s, 1.44, 2.42), 7.68, 7.82, 0.0, 0.80)
        box(CO, *X(s, 1.40, 2.55), 7.82, 8.02, 0.0, 0.92)
        # frontone spezzato: due grandi rotoli in fuga
        linea = curva([(s * 2.42, 8.08), (s * 2.20, 8.30), (s * 1.92, 8.62), (s * 1.55, 8.86), (s * 1.24, 8.92)], 4)
        nastro(FI, linea, [0.16 + 0.012 * i for i in range(len(linea))], 0.05, 0.80)
        ricciolo(FI, s * 1.22, 8.78, 0.25, 0.05, 0.86, -s)
        ricciolo(FI, s * 2.30, 8.20, 0.18, 0.05, 0.86, s)
        nastro(FI, [(x, z - 0.18) for x, z in linea], 0.12, 0.05, 0.70)
        # cartoccio sotto la santa
        nastro(FI, curva([(s * 0.98, 8.06), (s * 1.02, 8.32), (s * 0.80, 8.50), (s * 0.62, 8.74), (s * 0.80, 9.02), (s * 0.70, 9.36), (s * 0.44, 9.46)], 4), 0.15, 0.20, 0.66)
        ricciolo(FI, s * 0.86, 8.24, 0.20, 0.20, 0.70, s)
        ricciolo(FI, s * 0.60, 9.22, 0.19, 0.20, 0.64, -s)
        posa(FI, B_["girale"], s * 0.42, 8.62, 0.56, 0.62, s)
    box(ME, -1.25, 1.25, 6.10, 6.24, -0.66, 0.16)
    box(ME, -1.56, 1.56, 6.24, 6.36, 0.0, 0.12)
    box(ME, -1.56, 1.56, 6.44, 6.60, 0.0, 0.24)
    box(CO, -1.56, 1.56, 6.60, 6.68, 0.0, 0.32)
    box(ME, -1.56, 1.56, 6.68, 7.28, 0.0, 0.16)
    posa(FI, D["stemma"], 0.0, 6.98, 0.16, 0.52)
    for s in (-1, 1):
        posa(FI, B_["fiore"], s * 0.82, 6.98, 0.17, 0.66)
    box(DE, -1.52, 1.52, 7.28, 7.36, 0.0, 0.30)
    for j in range(20):
        x = -1.46 + 2.92 * (j + 0.5) / 20
        box(ME, x - 0.045, x + 0.045, 7.36, 7.54, 0.0, 0.42)
    box(ME, -1.48, 1.48, 7.54, 7.64, 0.0, 0.48)
    box(OM, -1.46, 1.46, 7.64, 7.68, 0.0, 0.56)
    box(ME, -1.44, 1.44, 7.68, 7.82, 0.0, 0.62)
    box(CO, -1.40, 1.40, 7.82, 8.02, 0.0, 0.74)
    prism(FR, [(-0.92, 8.02), (0.92, 8.02), (0.72, 8.70), (0.74, 9.30), (0.5, 9.56), (-0.5, 9.56), (-0.74, 9.30), (-0.72, 8.70)], 0.0, 0.50)
    posa(FI, S["stemma_corona"], 0.0, 8.76, 0.50, 1.02)

    # edicola di Sant'Agata: nicchia ad arco fra due tralci, cherubino, blocco di cornice in fuori
    sol(True)
    arco_muro(M, 0.0, 11.42, 0.52, -0.52, 0.52, 12.0, -1.0, 0.0, 10)
    box(M, -1.37, 1.37, 12.0, 13.05, -1.0, 0.44)
    sol(False)
    n = 10
    pianta = [(0.52 * math.cos(math.pi * i / n), -0.62 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (xa, da), (xb, db) in zip(pianta, pianta[1:]):
        kit.add(ME, [kit.P(xa, 9.6, da), kit.P(xb, 9.6, db), kit.P(xb, 11.42, db), kit.P(xa, 11.42, da)], [[3, 2, 1, 0]])
    for i in range(n):
        t = math.pi * (i + 0.5) / n
        tube(FI, (0.0, 11.44, -0.50), (0.48 * math.cos(t), 11.42 + 0.48 * math.sin(t), -0.04), 0.015, 0.08, seg=5)
    half_disc(ME, 0.0, 11.42, 0.54, -0.66, -0.60, seg=10)
    for s in (-1, 1):
        box(ME, *X(s, 0.52, 0.60), 9.60, 11.42, -0.02, 0.24)
        box(FR, *X(s, 0.60, 0.88), 9.56, 12.0, 0.0, 0.22)
        tralcio(B_, s * 0.74, 9.60, 11.96, 0.22, 0.25)
        box(ME, *X(s, 0.88, 1.00), 9.56, 12.0, 0.0, 0.30)
        box(ME, *X(s, 1.00, 1.30), 9.60, 12.0, 0.0, 0.10)
        chiocciola(FI, s * 1.16, 9.86, 0.20, 0.10, 0.20, s=s, giri=1.4)
        nastro(FI, curva([(s * 1.06, 10.04), (s * 1.18, 10.4), (s * 1.08, 10.9), (s * 1.20, 11.4), (s * 1.08, 11.9)]), 0.13, 0.10, 0.20)
    arco(FI, 0.0, 11.42, 0.64, 0.64, 0.12, -0.02, 0.26, n=12)
    box(FR, -0.88, 0.88, 11.98, 12.38, 0.0, 0.50)
    posa(FI, S["testina"], 0.0, 12.14, 0.46, 0.66)
    box(ME, -1.0, 1.0, 12.38, 12.48, 0.0, 0.58)
    box(FR, -1.30, 1.30, 12.48, 12.92, 0.0, 0.50)
    for s in (-1, 1):
        posa(FI, B_["girale"], s * 0.62, 12.70, 0.50, 0.44, s)
    box(DE, -1.37, 1.37, 13.0, 13.08, 0.0, 0.52)
    for j in range(17):
        x = -1.34 + 2.68 * (j + 0.5) / 17
        box(ME, x - 0.05, x + 0.05, 13.08, 13.26, 0.0, 0.64)
    box(ME, -1.40, 1.40, 13.26, 13.40, -0.6, 0.70)
    box(OM, -1.44, 1.44, 13.40, 13.44, -0.6, 0.76)
    sol(True)
    box(ME, -1.46, 1.46, 13.44, 13.62, -0.9, 0.80)
    box(CO, -1.54, 1.54, 13.62, 13.86, -0.9, 0.88)
    sol(False)
    posa(ST, S["palma"], 0.0, 9.86, -0.06, 1.06)
    box(ST, -0.40, 0.40, 9.60, 9.87, -0.45, 0.30)


# ---- attico e ordine alto ------------------------------------------------------------------------------------------------
VOLUTA = [(7.12, 17.05), (7.20, 16.55), (7.30, 16.0), (7.52, 15.42), (7.90, 14.94), (8.42, 14.64), (9.00, 14.55), (9.60, 14.66), (10.05, 14.92)]


def attico(D, S, B_, sol):
    for s in (-1, 1):
        capi = (1, 0) if s < 0 else (0, 1)
        t = [(*X(s, 1.28, 12.36), 0.10)] + [(*X(s, a, b), d) for a, b, d in ((2.85, 3.65, 0.40), (5.80, 6.55, 0.40), (6.55, 7.10, 0.24), (10.05, 10.90, 0.38), (11.20, 11.98, 0.32))]
        sol(True)
        fascia(M, t, 11.95, 13.42, 0.0, 1.0, capi)
        sol(False)
        fascia(ME, t, 11.95, 12.18, 0.12, 1.0, capi)
        fascia(ME, t, 12.18, 12.30, 0.06, 1.0, capi)
        fascia(ME, t, 13.36, 13.46, 0.07, 1.0, capi)
        fascia(DE, t, 13.46, 13.54, 0.13, 1.0, capi)
        fascia(ME, t, 13.54, 13.68, 0.17, 1.0, capi)
        sol(True)
        fascia(CO, t, 13.68, 13.86, 0.24, 1.0, capi)
        fascia(ME, t, 13.86, 14.06, 0.12, 1.0, capi)
        sol(False)
        for a, b in ((7.14, 10.0), (3.70, 5.75)):
            balaustra(*X(s, a, b), 12.34, 13.34, 0.14)
        balaustra(*X(s, 1.62, 2.80), 12.34, 13.34, 0.14)
        for x, w, d in ((3.25, 0.36, 0.40), (6.175, 0.34, 0.40), (6.83, 0.20, 0.24), (10.475, 0.38, 0.38), (11.59, 0.35, 0.32), (12.18, 0.14, 0.10)):
            rosone(D, B_, s * x, 12.83, w, 0.47, d, 1.0 if w > 0.3 else 0.8)
        # fianco dell'attico: due formelle anche lì
        fronte = kit.frame[:]
        cx, cy, ux, uy, nx, ny = fronte
        kit.frame[:] = [cx + s * 12.36 * ux - 0.45 * nx, cy + s * 12.36 * uy - 0.45 * ny, -s * nx, -s * ny, s * ux, s * uy]
        rosone(D, B_, 0.0, 12.83, 0.38, 0.47, 0.0)
        kit.frame[:] = fronte

        # voluta grande con le foglie rampanti
        linea = curva([(s * x, z) for x, z in VOLUTA], 4)
        sol(True)
        for (xa, za), (xb, zb) in zip(linea, linea[1:]):
            q = [(xa, 14.0), (xb, 14.0), (xb, zb), (xa, za)]
            prism(M, q if s > 0 else q[::-1], -0.75, 0.10)
        sol(False)
        nastro(ME, linea, 0.15, -0.80, 0.22)
        for i in range(2, len(linea) - 1, 2):              # ogni foglia è un rotolino piegato verso l'esterno
            (xa, za), (xb, zb) = linea[i - 1], linea[i + 1]
            l = math.hypot(xb - xa, zb - za)
            nx_, nz_ = -(zb - za) / l * s, (xb - xa) / l * s
            r = 0.15 + 0.05 * math.sin(i)
            x, z = linea[i][0] + nx_ * r * 0.9, linea[i][1] + nz_ * r * 0.9
            disc(FI, x, z, r, -0.45, 0.20, seg=9)
            chiocciola(FI, x, z, r, 0.20, 0.26, s=-s, giri=1.3, spesso=0.3)
            ball(FI, x - nx_ * 0.05, z - nz_ * 0.06, 0.18, r * 0.62, seg=6)
        posa(FI, B_["girale"], s * 7.62, 14.36, 0.12, 0.72, s)
        ricciolo(FI, s * 7.16, 17.02, 0.22, -0.55, 0.22, s)

        # piedistallo e statua del vescovo
        c = s * 10.62
        sol(True)
        box(M, c - 0.44, c + 0.44, 14.06, 15.55, -0.55, 0.34)
        sol(False)
        for j in range(5):
            box(ME, c - 0.30 + 0.135 * j, c - 0.24 + 0.135 * j, 14.14, 14.85, 0.34, 0.39)
        for q in (-1, 1):
            ricciolo(FI, c + q * 0.42, 15.14, 0.29, -0.40, 0.44, -q, 0.06)
            nastro(FI, curva([(c + q * 0.46, 14.95), (c + q * 0.34, 14.72), (c + q * 0.44, 14.45), (c + q * 0.62, 14.20)]), 0.13, -0.3, 0.42)
            ball(FI, c + q * 0.36, 14.80, 0.38, 0.14, seg=7)
        posa(FI, S["testina"], c, 15.18, 0.42, 0.52)
        box(FR, c - 0.52, c + 0.52, 15.45, 15.58, -0.58, 0.46)
        box(CO, c - 0.62, c + 0.62, 15.58, 15.72, -0.64, 0.54)
        slab_(ST, c, -0.02, 0.50, 0.46, 15.72, 16.04)
        posa(ST, S["prete"], c, 15.98, -0.02, 1.46, s)
        # pinnacolo accanto e riccioli dello spigolo
        c = s * 11.58
        box(ME, c - 0.30, c + 0.30, 14.06, 14.24, -0.42, 0.34)
        box(FR, c - 0.20, c + 0.20, 14.24, 15.15, -0.30, 0.22)
        for q in (-1, 1):
            ricciolo(FI, c + q * 0.24, 14.62, 0.24, -0.20, 0.30, q)
            nastro(FI, curva([(c + q * 0.40, 14.80), (c + q * 0.26, 15.05), (c + q * 0.22, 15.25)]), 0.10, -0.15, 0.26)
        box(CO, c - 0.32, c + 0.32, 15.15, 15.30, -0.38, 0.32)
        vaso(c, -0.02, 15.30, 1.95, largo=0.72)
        for q in (-1, 1):
            nastro(FI, curva([(c + q * 0.28, 15.32), (c + q * 0.40, 15.62), (c + q * 0.22, 15.90)]), 0.10, -0.12, 0.10)
        for j, (dd, r) in enumerate(((0.10, 0.26), (-0.55, 0.22))):
            ricciolo(FI, s * 12.12, 14.30 - 0.04 * j, r, dd - 0.35, dd, s)
            ball(FI, s * 12.05, 14.62 - 0.06 * j, dd - 0.18, 0.17, seg=7)


def slab_(mat, x, d, hx, hd, z0, z1):
    """zolla ovale su cui poggia la statua."""
    scultura.lastra(mat, [(x + hx * math.cos(t), d + hd * math.sin(t)) for t in [2 * math.pi * k / 12 for k in range(12)]], z0, z1)


def ordine_alto(D, S, B_, sol):
    Z0, Z1, ZC = 14.06, 19.72, 20.12                       # piano, cima del fusto, cima del capitello
    sol(True)
    for s in (-1, 1):
        c = s * NICCHIA
        a, b = X(s, 3.60, 5.85)
        box(M, a, b, Z0, 15.38, -0.9, 0.0)
        for q0, q1 in ((a, c - 0.52), (c + 0.52, b)):
            box(M, q0, q1, 15.38, 17.40, -0.9, 0.0)
        arco_muro(M, c, 17.40, 0.52, a, b, 18.10, -0.9, 0.0, 10)
        box(M, a, b, 18.10, 21.2, -0.9, 0.0)
        box(M, *X(s, 0.76, 2.90), Z0, 20.6, -0.9, 0.0)
        box(M, *X(s, 1.9, 2.90), 20.6, 21.2, -0.9, 0.0)
        for x0, x1, d, n in ALTE:
            box(ME, *X(s, x0, x1), Z0, 21.2, -0.9, d - 0.02)
        box(CA, *X(s, 1.95, 7.05), Z0, 21.9, -1.6, -0.9)
    box(M, -0.76, 0.76, 19.05, 20.6, -0.9, 0.0)
    box(M, -0.76, 0.76, Z0, 15.05, -0.9, 0.0)
    sol(False)
    for s in (-1, 1):
        for x0, x1, d, n in ALTE:
            lesena(x0, x1, d, 14.40, Z1, n, s, terzo=16.05)
            e = 0.08 if x1 - x0 > 0.6 else 0.0
            box(ME, *X(s, x0 - e, x1 + e), Z0, 14.20, -0.4, d + 0.12)
            box(ME, *X(s, x0 - e * 0.5, x1 + e * 0.5), 14.20, 14.40, -0.4, d + 0.06)
            # capitello ionico: collarino, ovoli, due volute, abaco
            box(DE, *X(s, x0, x1), Z1, 19.82, -0.2, d + 0.06)
            box(ME, *X(s, x0 - e * 0.4, x1 + e * 0.4), 19.82, 20.04, -0.2, d + 0.09)
            box(ME, *X(s, x0 - e, x1 + e), 20.04, ZC, -0.2, d + 0.14)
            for x, q in ((x0 + 0.02, -1), (x1 - 0.02, 1)):
                ricciolo(ME, s * x, 19.88, 0.145 if e else 0.115, d - 0.05, d + 0.10, -s * q, 0.05)
        # trabeazione dell'ordine alto
        t = [(*X(s, 1.95, 7.10), 0.02)] + [(*X(s, x0, x1), d - 0.03) for x0, x1, d, n in ALTE]
        sol(True)
        fascia(ME, t, 20.12, 20.38, 0.04, 0.9)
        fascia(FR, t, 20.38, 20.84, 0.02, 0.9)
        sol(False)
        fascia(ME, t, 20.34, 20.40, 0.10, 0.9)
        fascia(ME, t, 20.84, 20.92, 0.10, 0.9)
        fascia(DE, t, 20.92, 21.08, 0.10, 0.9)
        fascia(FR, t, 21.08, 21.34, 0.18, 0.9)
        fascia(OM, t, 21.34, 21.38, 0.22, 0.9)
        sol(True)
        fascia(ME, t, 21.38, 21.54, 0.25, 0.9)
        fascia(CO, t, 21.54, 21.78, 0.31, 0.9)
        sol(False)
        for a, b, d in ((*X(s, 3.6, 5.85), 0.02), *t[1:]):
            n = max(1, round((b - a) / 0.155))
            for i in range(n):
                x = a + (b - a) * (i + 0.5) / n
                box(ME, x - 0.045, x + 0.045, 20.92, 21.08, d + 0.05, d + 0.16)
        for x in (4.10, 5.30):
            posa(FI, B_["girale"], s * x, 20.61, 0.04, 0.40, 1 if x < NICCHIA else -1)
        posa(FI, S["testina"], s * NICCHIA, 20.62, 0.05, 0.46)
        nicchia_alta(D, S, B_, s * NICCHIA, s)
        # colonna di frutti, erma e voluta fra la nicchia e il finestrone
        c = s * 2.30
        box(ME, c - 0.36, c + 0.36, Z0, 14.24, 0.0, 0.42)
        ricciolo(FI, c + s * 0.06, 14.72, 0.36, 0.0, 0.40, s, 0.08)
        nastro(FI, curva([(c - s * 0.24, 14.80), (c - s * 0.36, 15.3), (c - s * 0.30, 15.9)]), 0.13, 0.0, 0.36)
        lathe(FI, c, 0.14, 15.06, [(0.0, 0.16), (0.10, 0.30), (0.22, 0.36), (0.36, 0.34), (0.44, 0.24), (0.52, 0.30), (0.60, 0.26)], seg=12)
        posa(FI, S["grappolo_leggero"], c, 16.35, 0.14, 0.60, s, 1.02)
        posa(FI, B_["girale"], c - 0.22, 17.02, 0.12, 0.62, -1)
        posa(FI, B_["girale"], c + 0.22, 17.02, 0.12, 0.62, 1)
        posa(FI, D["erma"], c, 17.05, 0.12, 0.98, s)
        posa(FI, S["grappolo_leggero"], c, 18.72, 0.14, 0.52, -s, 0.86)
        nastro(FI, curva([(c - 0.34, 17.6), (c - 0.42, 18.0), (c - 0.26, 18.4)]), 0.09, 0.0, 0.16)
        nastro(FI, curva([(c + 0.34, 17.6), (c + 0.42, 18.0), (c + 0.26, 18.4)]), 0.09, 0.0, 0.16)
        lathe(FI, c, 0.12, 19.20, [(0.0, 0.14), (0.10, 0.24), (0.24, 0.30), (0.36, 0.20)], seg=10)
        box(ME, c - 0.36, c + 0.36, 19.56, 19.74, 0.0, 0.44)
        # fianco esterno: erma di profilo con vaso di frutta
        fronte = kit.frame[:]
        cx, cy, ux, uy, nx, ny = fronte
        kit.frame[:] = [cx + s * 7.10 * ux - 0.20 * nx, cy + s * 7.10 * uy - 0.20 * ny, -s * nx, -s * ny, s * ux, s * uy]
        posa(FI, D["piede"], 0.0, 17.05, 0.05, 0.72)
        posa(FI, D["erma"], 0.0, 17.75, 0.08, 0.96)
        posa(FI, S["grappolo_leggero"], 0.0, 19.48, 0.08, 0.50, 1, 0.74)
        kit.frame[:] = fronte
        frontone(D, S, B_, s, sol)
    finestrone(D, S, B_, sol)


def nicchia_alta(D, S, B_, c, s):
    n = 10
    pianta = [(c + 0.52 * math.cos(math.pi * i / n), -0.60 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (xa, da), (xb, db) in zip(pianta, pianta[1:]):
        kit.add(ME, [kit.P(xa, 15.38, da), kit.P(xb, 15.38, db), kit.P(xb, 17.40, db), kit.P(xa, 17.40, da)], [[3, 2, 1, 0]])
    for i in range(n):
        t = math.pi * (i + 0.5) / n
        tube(FI, (c, 17.42, -0.48), (c + 0.48 * math.cos(t), 17.40 + 0.48 * math.sin(t), -0.04), 0.015, 0.08, seg=5)
    half_disc(ME, c, 17.40, 0.54, -0.66, -0.58, seg=10)
    arco(FI, c, 17.40, 0.63, 0.63, 0.11, -0.02, 0.10, n=12)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.52, c + q * 0.63)), 15.38, 17.40, -0.02, 0.10)
        box(FR, *sorted((c + q * 0.63, c + q * 0.90)), 15.20, 18.10, 0.0, 0.09)
        box(FR, *sorted((c + q * 0.30, c + q * 0.63)), 17.95, 18.12, 0.0, 0.09)
        tralcio(B_, c + q * 0.77, 15.25, 18.05, 0.09, 0.23)
        mensola_s(c + q * 0.82, q, 18.12, 18.50, 0.36, 0.20)
        nastro(FI, curva([(c + q * 0.94, 15.10), (c + q * 0.98, 14.80), (c + q * 0.78, 14.62), (c + q * 0.60, 14.34)]), 0.12, 0.0, 0.18)
        ricciolo(FI, c + q * 0.88, 14.42, 0.16, 0.0, 0.16, q)
        posa(FI, B_["girale"], c + q * 0.40, 14.76, 0.22, 0.62, q)
    box(FR, c - 0.76, c + 0.76, 18.12, 18.50, 0.0, 0.20)
    posa(FI, S["testina"], c, 18.28, 0.20, 0.50)
    for z0, z1, sp, m in ((18.50, 18.58, 0.36, ME), (18.58, 18.70, 0.42, DE), (18.70, 18.86, 0.50, ME), (18.86, 18.98, 0.58, CO)):
        box(m, c - 0.70 - sp, c + 0.70 + sp, z0, z1, 0.0, sp)
    box(ME, c - 0.66, c + 0.66, 15.20, 15.38, -0.5, 0.34)
    prism(FR, [(c - 0.72, 14.10), (c + 0.72, 14.10), (c + 0.86, 14.80), (c + 0.66, 15.20), (c - 0.66, 15.20), (c - 0.86, 14.80)], 0.0, 0.20)
    posa(FI, D["cherubino"], c, 14.86, 0.18, 0.60)
    box(ST, c - 0.40, c + 0.40, 15.38, 15.66, -0.45, 0.24)
    posa(ST, S["immacolata"] if s < 0 else D["santa"], c, 15.62, -0.06, 1.10)


def finestrone(D, S, B_, sol):
    # vano profondo con la grata di pietra
    box(BU, -0.76, 0.76, 15.05, 19.05, -0.62, -0.58)
    for i in range(5):
        x = -0.76 + 1.52 * i / 4
        box(CB, x - 0.045, x + 0.045, 15.05, 19.05, -0.50, -0.38)
    for j in range(12):
        z = 15.05 + 4.0 * j / 11
        box(CB, -0.76, 0.76, z - 0.045, z + 0.045, -0.50, -0.385)
    for s in (-1, 1):
        # tralcio d'angolo, fascia liscia in ombra, colonnina scolpita
        box(ME, *X(s, 0.76, 0.84), 15.05, 19.05, -0.5, 0.05)
        tralcio(B_, s * 0.92, 15.10, 19.0, 0.04, 0.17)
        cc = s * 1.24
        box(ME, cc - 0.20, cc + 0.20, 15.05, 19.05, 0.0, 0.20)
        tralcio(B_, cc, 15.10, 19.0, 0.20, 0.36, 0.42)
        box(FR, *X(s, 1.46, 1.86), 15.05, 20.6, 0.0, 0.06)
        # zoccolo scolpito sotto la colonnina
        box(ME, cc - 0.26, cc + 0.26, 13.86, 14.04, 0.0, 0.62)
        box(FR, cc - 0.22, cc + 0.22, 14.04, 14.84, 0.0, 0.52)
        posa(FI, B_["girale"], cc, 14.62, 0.52, 0.44, s)
        posa(FI, B_["girale"], cc, 14.26, 0.52, 0.44, -s, giro=math.pi)
        # cimasa sopra la finestra: mensola a foglia, pilastrino, cornice con le volute
        ricciolo(FI, cc, 19.24, 0.20, 0.0, 0.42, s, 0.06)
        box(FR, *X(s, 0.42, 1.10), 19.42, 20.10, 0.0, 0.26)
        box(ME, *X(s, 1.02, 1.44), 19.42, 20.10, 0.0, 0.36)
        posa(FI, D["cherubino"], s * 0.98, 19.80, 0.34, 0.34)
        box(ME, *X(s, 0.36, 1.50), 20.10, 20.20, 0.0, 0.42)
        for j in range(8):
            box(ME, *X(s, 0.40 + 0.14 * j, 0.49 + 0.14 * j), 20.20, 20.36, 0.0, 0.52)
        box(FR, *X(s, 0.36, 1.54), 20.36, 20.52, 0.0, 0.60)
        box(CO, *X(s, 0.34, 1.62), 20.52, 20.72, 0.0, 0.74)
        linea = curva([(s * 1.56, 20.78), (s * 1.30, 20.92), (s * 1.04, 21.22), (s * 0.70, 21.42), (s * 0.44, 21.36)], 4)
        nastro(FI, linea, 0.20, 0.0, 0.62)
        ricciolo(FI, s * 0.50, 21.20, 0.22, 0.0, 0.68, -s, 0.06)
        ricciolo(FI, s * 1.44, 20.90, 0.17, 0.0, 0.68, s, 0.06)
    box(ME, -1.50, 1.50, 14.84, 14.94, 0.0, 0.60)
    box(CO, -1.60, 1.60, 14.94, 15.08, -0.5, 0.70)
    balaustra(-0.98, 0.98, 14.06, 14.84, 0.40, 0.30)
    box(ME, -1.10, 1.10, 13.86, 14.06, 0.0, 0.52)
    box(ME, -0.84, 0.84, 19.05, 19.16, -0.5, 0.12)
    box(FR, -1.06, 1.06, 19.16, 19.34, 0.0, 0.20)
    box(ME, -1.46, 1.46, 19.34, 19.42, 0.0, 0.40)
    posa(FI, B_["conchiglia"], 0.0, 19.26, 0.20, 0.42)
    box(CA, -0.42, 0.42, 19.42, 20.10, 0.0, 0.16)
    posa(FI, S["testina"], 0.0, 20.30, 0.24, 0.86)

    # fornice alto: fondo liscio, pilastrini, archivolti, cornice che s'incurva
    sol(True)
    for s in (-1, 1):
        box(M, *X(s, 1.32, 2.12), 20.6, 23.0, -1.0, 0.0)
    corpo = [(-2.12, 22.6)] + [(2.12, 22.6), (2.12, 24.7)] + [(x, z) for x, z in arco_ribassato(0.0, 24.7, 1.75, 0.85, 14)[::-1]] + [(-2.12, 24.7)]
    prism(M, corpo, -1.0, -0.30)
    box(CA, -1.40, 1.40, 20.6, 22.7, -0.42, -0.24)
    sol(False)
    n = 14                                                 # muro sopra l'arco, a spicchi
    dentro = [(1.32 * math.cos(math.pi * i / n), 22.86 + 0.80 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    fuori = [(1.75 * math.cos(math.pi * i / n), 24.72) for i in range(n + 1)]
    for i in range(n):
        prism(M, [dentro[i], fuori[i], fuori[i + 1], dentro[i + 1]], -0.32, 0.0)
    prism(CA, [(-1.36, 22.6), (1.36, 22.6)] + [(x * 1.02, z) for x, z in dentro], -0.31, -0.24)
    for s in (-1, 1):
        box(M, *X(s, 1.32, 2.12), 22.86, 24.74, -0.32, 0.0)
        box(ME, *X(s, 1.32, 1.42), 20.72, 22.86, -0.24, 0.10)
        box(FR, *X(s, 1.46, 1.92), 20.72, 22.80, 0.0, 0.12)
        box(ME, *X(s, 1.94, 2.12), 20.72, 23.9, 0.0, 0.08)
        box(ME, *X(s, 1.30, 2.18), 22.80, 22.94, -0.24, 0.20)
    arco(ME, 0.0, 22.90, 1.46, 0.93, 0.14, -0.24, 0.14, n=18)
    arco(ME, 0.0, 22.90, 1.64, 1.10, 0.13, 0.0, 0.20, n=18)
    arco(FR, 0.0, 22.90, 1.94, 1.40, 0.30, 0.0, 0.14, n=18)
    for j in range(13):
        t = math.pi * (j + 0.5) / 13
        posa(FI, B_["fiore"], 1.79 * math.cos(t), 22.90 + 1.25 * math.sin(t), 0.14, 0.40)
    cima = [(-2.62, 24.86), (-2.02, 24.86)] + arco_ribassato(0.0, 24.90, 1.86, 0.80, 16) + [(2.02, 24.86), (2.62, 24.86)]
    muove = lambda k, dz: [(max(-k, min(k, x)), z + dz) for x, z in cima]
    nastro(FR, muove(2.14, -0.40), 0.26, -0.9, 0.12)
    nastro(DE, muove(2.24, -0.22), 0.16, -0.9, 0.20)
    for (xa, za), (xb, zb) in zip(muove(2.24, -0.22), muove(2.24, -0.22)[1:]):
        k = max(1, round(math.hypot(xb - xa, zb - za) / 0.16))
        for j in range(k):
            x, z = xa + (xb - xa) * (j + 0.5) / k, za + (zb - za) * (j + 0.5) / k
            box(ME, x - 0.045, x + 0.045, z - 0.08, z + 0.08, 0.1, 0.30)
    nastro(FR, muove(2.34, -0.04), 0.20, -0.9, 0.36)
    nastro(ME, muove(2.46, 0.12), 0.14, -0.9, 0.44)
    nastro(CO, muove(2.58, 0.26), 0.16, -0.95, 0.52)
    vaso(-2.24, 0.05, 25.18, 1.45)
    vaso(-1.72, -0.35, 25.30, 1.25)
    vaso(2.24, 0.05, 25.18, 1.20)
    for x, h in ((-1.15, 0.62), (0.0, 0.78), (1.15, 0.62)):    # creste di foglie sull'arco
        zc = 25.98 - 0.20 * x * x
        posa(FI, S["grappolo_leggero"], x, zc + h * 0.55, 0.15, 0.42, 1, h)
        for q in (-1, 1):
            ricciolo(FI, x + q * 0.34, zc + 0.10, 0.17, -0.1, 0.40, q)
    posa(FI, S["grappolo_leggero"], -2.35, 25.6, -0.45, 0.55)


def frontone(D, S, B_, s, sol):
    """coronamento di una campata alta: vaso, timpano spezzato, dado con la data. Le due campate sono uguali, non specchiate (così nelle foto)."""
    a, b = X(s, 1.95, 7.10)
    a, b = a - 0.28, b + 0.28
    c = s * NICCHIA
    z = 21.78
    for xa, xb, verso in ((a + 0.62, c - 0.98, 1), (b - 0.05, c + 0.98, -1)):
        za, zb = z + 0.02, z + 1.30
        pts = [(xa, z), (xb, z), (xb, zb)]
        prism(ME, pts if verso > 0 else pts[::-1], -0.8, 0.34)
        nastro(ME, [(xa, za + 0.10), (xb, zb + 0.10)], 0.20, -0.85, 0.46)
        nastro(CO, [(xa - verso * 0.05, za + 0.22), (xb, zb + 0.25)], 0.12, -0.9, 0.54)
        nastro(DE, [(xa + verso * 0.25, za + 0.10), (xb, zb - 0.06)], 0.12, 0.3, 0.40)
        posa(FI, S["grappolo_leggero"], xb - verso * 0.10, zb + 0.72, 0.30, 0.44, verso, 0.62)
        ricciolo(FI, xb - verso * 0.42, zb + 0.24, 0.20, 0.0, 0.50, -verso)
        posa(FI, B_["girale"], xa + verso * 0.95, za + 0.62, 0.36, 0.50, verso)
    vaso(a + 0.32, 0.15, z, 1.60)
    vaso(b - 0.30, 0.20, z + 0.10, 1.35)
    posa(FI, S["grappolo_leggero"], a + 0.36, z + 0.55, -0.35, 0.80, 1, 0.80)
    box(ME, c - 0.50, c + 0.50, z, z + 1.02, -0.6, 0.42)
    box(ME, c - 0.60, c + 0.60, z + 1.02, z + 1.12, -0.7, 0.52)
    box(CO, c - 0.66, c + 0.66, z + 1.12, z + 1.24, -0.7, 0.58)
    kit.inscription("A · D" if s < 0 else "1696", c - 0.40, c + 0.40, z + 0.52, 0.40, 0.426, mat="gct_lettere", res=2)
    for q in (-1, 1):
        ricciolo(FI, c + q * 0.36, z + 1.46, 0.23, -0.1, 0.36, q)
    posa(FI, S["grappolo_leggero"], c, z + 1.72, 0.10, 0.52, 1, 0.75)


# ---- gradini, fianchi, corpo, campanile ----------------------------------------------------------------------------------
def sagrato(sol):
    """tre gradini; i paletti con la catena che ci stanno davanti non si fanno: in mappa cadono dentro via Duomo."""
    sol(True)
    for j, d in enumerate((1.55, 1.25, 0.95)):
        box(GI, -9.85 - 0.35 * (2 - j), 12.9, 0.0, SOGLIA * (j + 1) / 3 - 0.004 * (2 - j), -0.8, d)
    sol(False)


def lato(s, x, d):
    """porta il piano di facciata sul fianco: x = distanza dall'asse, d = quota dello zero lungo il fianco. Rende il piano di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + s * x * ux + d * nx, cy + s * x * uy + d * ny, -s * nx, -s * ny, s * ux, s * uy]
    return prima


def corpo(sol):
    ZF = 9.95
    sol(True)
    box(FL, -12.32, 12.32, 0.0, ZF, -16.6, -0.95)                                       # navate laterali
    box(FL, -12.32, 8.6, 0.0, ZF, -20.65, -16.6)                                         # campata fra navate e transetto
    box(CA, -5.62, 5.62, ZF, 18.40, -22.3, -1.5)                                           # navata maggiore
    box(CA, -6.22, 6.22, ZF, 21.45, -35.0, -22.3)                                           # crociera
    box(FL, -16.2, 15.2, 0.0, ZF + 0.6, -35.0, -20.6)                                    # transetto
    box(CA, -6.6, 3.9, 0.0, 15.2, -49.0, -35.0)                                          # coro
    box(CA, 3.9, 10.6, 0.0, 8.4, -38.4, -35.0)
    box(CA, 3.9, 7.6, 0.0, 8.4, -45.4, -38.4)
    sol(False)
    # tetto a padiglione della crociera, falde e cordoli
    box(CB, -6.8, 6.8, 21.45, 21.65, -35.2, -22.1)
    P = kit.P
    v = [P(-6.9, 21.65, -22.0), P(6.9, 21.65, -22.0), P(6.9, 21.65, -35.3), P(-6.9, 21.65, -35.3), P(0.0, 24.1, -28.65)]
    kit.add(TE, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 3, 2, 1]])
    # navata: due falde di coppi col colmo al centro (ortofoto); terrazze chiare sulle navate laterali
    v = [P(x, z, d) for d in (-1.45, -22.3) for x, z in ((-6.3, 18.62), (6.3, 18.62), (0.0, 20.35))]
    kit.add(TE, v, [[0, 1, 2], [3, 5, 4], [1, 4, 5, 2], [0, 2, 5, 3], [0, 3, 4, 1]])
    box(CB, -12.0, -6.0, ZF - 0.1, ZF + 0.03, -20.65, -0.95)
    box(CB, 6.0, 12.0, ZF - 0.1, ZF + 0.03, -16.6, -0.95)
    box(CB, 6.0, 8.6, ZF - 0.1, ZF + 0.03, -20.65, -16.6)
    box(CB, -6.15, 6.15, 18.40, 18.62, -22.3, -1.4)
    box(CB, -6.75, 4.05, 15.2, 15.38, -49.15, -35.0)
    for s in (-1, 1):
        # bracci del transetto: volta ribassata bianca con la finestra a lunetta
        c, w = s * (11.35 if s < 0 else 10.85), 4.70 if s < 0 else 4.25
        volta = arco_ribassato(c, 14.1, w, 2.3, 12)
        sol(True)
        prism(CA, [(c - w, ZF + 0.6), (c + w, ZF + 0.6)] + volta[::-1], -34.8, -21.4)
        sol(False)
        nastro(CB, volta, 0.22, -35.0, -21.2)
        half_disc(BU, c, 13.2, 1.7, -21.45, -21.36, seg=14)
        arco(CB, c, 13.2, 1.95, 1.95, 0.24, -21.4, -21.24, n=14)
        for k in range(-2, 3):
            box(PO, c + k * 0.55 - 0.05, c + k * 0.55 + 0.05, 13.2, 13.2 + math.sqrt(max(0.1, 2.8 - (k * 0.55) ** 2)), -21.36, -21.30)
        box(PO, c - 1.6, c + 1.6, 13.95, 14.05, -21.36, -21.29)
        box(CB, c - 1.95, c + 1.95, 13.06, 13.2, -21.4, -21.18)

        # fianco delle navate laterali
        prima = lato(s, 12.32, -9.0)
        a, b = (-8.4, 8.1) if s < 0 else (-8.1, 8.4)                                      # da dietro la facciata al campanile, nel verso del piano
        box(ZO, a, b, 0.0, 1.42, -0.2, 0.16)
        wedge(ZO, a, b, [(0.0, 1.42), (0.16, 1.42), (0.0, 1.66)])
        for q in (-1.25, 5.0):                                                           # paraste col peduccio
            t = -q * s * -1 if s < 0 else q
            t = -t if s < 0 else t
            box(FL, t - 0.62, t + 0.62, 1.42, 9.60, -0.1, 0.20)
            box(ME, t - 0.68, t + 0.68, 9.40, 9.52, -0.1, 0.27)
            box(CO, t - 0.76, t + 0.76, 9.52, 9.80, -0.1, 0.36)
        box(ME, a, b, 9.72, 9.90, -0.3, 0.10)
        box(CO, a, b, 9.90, 10.36, -0.5, 0.20)
        box(CO, a, b, 10.36, 10.50, -0.6, 0.12)
        kit.frame[:] = prima
        # navata: grandi arconi ciechi fra paraste sottili, col pluviale e la sua vaschetta
        prima, n = lato(s, 6.0, 0.0), -s                                                  # nel piano x = n * d
        for a, b, c in ((-1.5, -6.3, -3.75), (-6.3, -11.85, -9.2), (-11.85, -17.5, -14.7), (-17.5, -22.3, -20.0)):
            x0, x1 = sorted((n * a, n * b))
            box(CA, x0, n * c - 1.45, ZF, 15.95, -0.45, 0.0)
            box(CA, n * c + 1.45, x1, ZF, 15.95, -0.45, 0.0)
            box(CA, n * c - 1.45, n * c + 1.45, ZF, 12.6, -0.45, 0.0)
            arco_muro(CA, n * c, 15.95, 1.45, x0, x1, 18.40, -0.45, 0.0, 12)
        for c in (-3.75, -9.2, -14.7, -20.0):
            box(BU, n * c - 0.70, n * c + 0.70, 13.6, 16.0, -0.40, -0.36)
            for q in (-0.35, 0.0, 0.35):
                box(PO, n * c + q - 0.03, n * c + q + 0.03, 13.6, 16.0, -0.36, -0.32)
            box(CB, n * c - 0.85, n * c + 0.85, 13.42, 13.6, -0.42, -0.22)
        for c in (-6.3, -11.85, -17.5):
            box(CA, n * c - 0.55, n * c + 0.55, ZF, 18.06, -0.1, 0.16)
            tube(CB, (n * c - 0.20 * n, ZF, 0.25), (n * c - 0.20 * n, 17.45, 0.25), 0.07, seg=6)
            lathe(CB, n * c - 0.20 * n, 0.25, 17.40, [(0.0, 0.07), (0.16, 0.12), (0.34, 0.17), (0.40, 0.17)], seg=8)
        box(CB, *sorted((n * -1.5, n * -22.3)), 18.06, 18.18, -0.1, 0.24)
        kit.frame[:] = prima
        # crociera: nicchioni ad arco sopra la fascia
        prima = lato(s, 6.6, 0.0)
        box(CA, *sorted((n * -22.3, n * -35.0)), ZF, 19.60, -0.45, 0.0)
        giro = (-22.3, -26.65, -29.3, -31.95, -35.0)
        for a, b, c in zip(giro, giro[1:], (-25.25, -27.97, -30.6, -33.3)):
            x0, x1 = sorted((n * a, n * b))
            box(CA, x0, n * c - 0.95, 19.60, 20.30, -0.45, 0.0)
            box(CA, n * c + 0.95, x1, 19.60, 20.30, -0.45, 0.0)
            arco_muro(CA, n * c, 20.30, 0.95, x0, x1, 21.45, -0.45, 0.0, 10)
        for c in giro[1:-1]:
            tube(CB, (n * c, 19.1, 0.10), (n * c, 21.2, 0.10), 0.06, seg=6)
        box(CB, *sorted((n * -22.2, n * -35.0)), 18.84, 19.02, -0.1, 0.14)
        box(CB, *sorted((n * -22.2, n * -35.0)), 21.28, 21.45, -0.1, 0.14)
        kit.frame[:] = prima
        # testata del transetto: zoccolo, cornice, finestre strette
        prima = lato(s, 16.2 if s < 0 else 15.2, -28.0)
        box(ZO, -7.0, 7.0, 0.0, 1.42, -0.2, 0.12)
        box(CO, -7.0, 7.0, ZF + 0.3, ZF + 0.62, -0.4, 0.20)
        for t in (-4.0, 0.0, 4.0):
            box(FL, t - 0.55, t + 0.55, 1.42, ZF + 0.3, -0.1, 0.14)
        for t in (-2.0, 2.0):
            box(BU, t - 0.35, t + 0.35, 6.6, 8.6, 0.0, 0.03)
            for q in (-1, 1):
                box(ME, *sorted((t + q * 0.35, t + q * 0.50)), 6.45, 8.75, 0.0, 0.08)
            box(ME, t - 0.50, t + 0.50, 8.60, 8.75, 0.0, 0.10)
        kit.frame[:] = prima


def quattro(x, d, hx, hd):
    """le quattro facce della torre: rende (piano, mezza larghezza) da usare con kit.frame."""
    cx, cy, ux, uy, nx, ny = kit.frame
    ox, oy = cx + x * ux + d * nx, cy + x * uy + d * ny
    return [([ox + hd * nx, oy + hd * ny, ux, uy, nx, ny], hx), ([ox + hx * ux, oy + hx * uy, -nx, -ny, ux, uy], hd),
            ([ox - hd * nx, oy - hd * ny, -ux, -uy, -nx, -ny], hx), ([ox - hx * ux, oy - hx * uy, nx, ny, -ux, -uy], hd)]


def campanile(D, S, B_, sol):
    """la torre dell'orologio: tre corpi, due ballatoi a balaustrini, orologio, meridiana e campanile a vela a due piani."""
    x, d, hx, hd = -14.15, -18.70, 2.18, 2.05              # la faccia verso la piazza sta a d = -16.65
    base = kit.frame[:]

    def faccia(k=0, dietro=0.0):
        kit.frame[:] = base
        kit.frame[:] = quattro(x, d - dietro, hx, hd)[k][0]
    livelli = ((0.0, 9.35), (10.25, 15.30), (16.45, 20.0))
    sol(True)
    box(CA, x - hx, x + hx, 0.0, 20.0, d - hd, d + hd)
    sol(False)
    for i, (z0, z1) in enumerate(livelli):
        for k in range(4):
            faccia(k)
            h = hx if k % 2 == 0 else hd
            for q in (-1, 1):                              # cantonali di pietra chiara
                box(PC, *X(q, h - 0.76, h + 0.05), z0, z1, -0.1, 0.05)
            if i == 0:
                box(ZO, -h - 0.10, h + 0.10, 0.0, 1.30, -0.1, 0.12)
                wedge(ZO, -h - 0.10, h + 0.10, [(0.0, 1.30), (0.12, 1.30), (0.05, 1.42), (0.0, 1.42)])
                box(PC, -h - 0.10, h + 0.10, 4.82, 4.98, -0.1, 0.14)
                box(PC, -h, h, 4.98, 5.20, -0.1, 0.05)
            if i < 2:                                      # ballatoio: mensoline, architrave, balaustrini a rilievo, cimasa
                n = 6
                for j in range(n):
                    t = -h + 0.1 + (2 * h - 0.2) * j / (n - 1)
                    wedge(PC, t - 0.10, t + 0.10, [(0.0, z1 - 0.34), (0.12, z1 - 0.34), (0.22, z1 - 0.12), (0.22, z1 + 0.02), (0.0, z1 + 0.02)])
                box(PC, -h - 0.26, h + 0.26, z1, z1 + 0.14, -0.3, 0.26)
                box(PC, -h - 0.12, h + 0.12, z1 + 0.14, z1 + 0.86, -0.3, 0.12)
                n = 11
                for j in range(n + 1):
                    t = -h + (2 * h) * j / n
                    if j in (0, n) or j == n // 2:
                        box(PC, t - 0.11, t + 0.11, z1 + 0.14, z1 + 0.86, 0.0, 0.20)
                    else:
                        lathe(PC, t, 0.13, z1 + 0.16, [(0.0, 0.09), (0.12, 0.05), (0.24, 0.11), (0.42, 0.05), (0.54, 0.11), (0.68, 0.06)], seg=6)
                box(PC, -h - 0.24, h + 0.24, z1 + 0.86, z1 + 0.98, -0.4, 0.24)
                box(CO, -h - 0.32, h + 0.32, z1 + 0.98, z1 + 1.08, -0.4, 0.32)
            else:                                          # fregio a scanalature e cornice
                for q in (-1, 1):
                    box(PC, *X(q, h - 0.80, h + 0.09), 19.02, 19.12, -0.1, 0.09)
                    for j in range(4):
                        box(CB, *X(q, h - 0.68 + 0.17 * j, h - 0.58 + 0.17 * j), 19.22, 19.62, 0.05, 0.056)
                box(PC, -h - 0.10, h + 0.10, 19.74, 19.86, -0.2, 0.12)
                box(CO, -h - 0.22, h + 0.22, 19.86, 20.02, -0.4, 0.24)
    # verso la piazza: porta con la lunetta, stemma col gallo coronato
    faccia()
    c = 0.10
    ante(c, 0.66, 0.0, 2.89, 0.045, 1, 5)
    half_disc(BU, c, 3.32, 0.90, 0.0, 0.05, seg=14)
    for k in range(1, 8):
        t = math.pi * k / 8
        tube(FE, (c, 3.32, 0.06), (c + 0.88 * math.cos(t), 3.32 + 0.88 * math.sin(t), 0.06), 0.014, seg=4)
    arco(FE, c, 3.32, 0.34, 0.34, 0.03, 0.05, 0.075, n=10)
    arco(PC, c, 3.32, 1.03, 1.03, 0.26, 0.0, 0.10, n=16)
    arco(PC, c, 3.32, 1.15, 1.15, 0.08, 0.10, 0.15, n=16)
    box(PC, c - 1.18, c + 1.18, 3.12, 3.32, 0.0, 0.15)
    for q in (-1, 1):
        nastro(PC, curva([(c + q * 0.16, 8.42), (c + q * 0.52, 8.36), (c + q * 0.88, 8.12), (c + q * 0.92, 7.70), (c + q * 0.66, 7.30), (c + q * 0.62, 6.86), (c + q * 0.30, 6.56), (c, 6.30)], 4), 0.26, 0.0, 0.16)
        ricciolo(PC, c + q * 0.80, 8.10, 0.20, 0.0, 0.22, q)
        ricciolo(PC, c + q * 0.44, 6.74, 0.15, 0.0, 0.20, -q)
    scudo = [(c + 0.50 * math.cos(t), 7.46 + 0.74 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))]
    prism(PC, scudo, 0.0, 0.12)
    nastro(CB, scudo + scudo[:1], 0.06, 0.10, 0.18)
    posa(PC, B_["conchiglia"], c, 8.52, 0.10, 0.62)
    posa(ST, S["gallo"], c - 0.02, 7.06, 0.11, 0.82)
    # orologio
    r, z = 1.11, 13.50
    box(CA, -1.42, 1.42, 10.5, 15.0, 0.0, 0.02)
    arco(PC, 0.0, z, r + 0.17, r + 0.17, 0.18, 0.0, 0.14, t1=2 * math.pi, n=32)
    disc(CA, 0.0, z, r, 0.0, 0.06, seg=32)
    for k in range(12):
        t = math.pi / 2 - 2 * math.pi * k / 12
        for q in ((-0.055, 0.0, 0.055) if k % 3 else (-0.08, -0.027, 0.027, 0.08)):
            e = (math.sin(t) * q, -math.cos(t) * q)
            tube(FE, (0.66 * r * math.cos(t) + e[0], z + 0.66 * r * math.sin(t) + e[1], 0.066), (0.86 * r * math.cos(t) + e[0], z + 0.86 * r * math.sin(t) + e[1], 0.066), 0.015, seg=4)
    arco(FE, 0.0, z, 0.985 * r, 0.985 * r, 0.035, 0.05, 0.070, t1=2 * math.pi, n=32)
    for t, l, w in ((math.radians(47), 0.52, 0.045), (math.radians(40), 0.80, 0.030)):
        tube(FE, (-0.15 * math.cos(t), z - 0.15 * math.sin(t), 0.09), (l * r * math.cos(t), z + l * r * math.sin(t), 0.09), w, w * 0.4, seg=4)
    disc(FE, 0.0, z, 0.06, 0.06, 0.11, seg=10)
    # meridiana: tre linee delle ore, lo stilo, il festone sopra e la mensola di foglie sotto
    r, z = 1.13, 18.48
    arco(PC, 0.0, z, r + 0.10, r + 0.10, 0.15, 0.0, 0.14, t1=2 * math.pi, n=32)
    disc(CA, 0.0, z, r, 0.0, 0.05, seg=32)
    for linea in ([(-0.85, 0.02), (-0.30, 0.10), (0.05, 0.38), (0.25, 0.86)], [(-0.62, -0.42), (0.0, 0.0), (0.72, 0.42)], [(-0.12, -0.92), (0.10, -0.36), (0.42, -0.12), (0.98, 0.0)]):
        pti = curva([(a, z + b) for a, b in linea], 4)
        for u, v in zip(pti, pti[1:]):
            tube(FE, (*u, 0.052), (*v, 0.052), 0.008, seg=3)
    tube(FE, (0.0, z + 0.12, 0.05), (0.06, z - 0.14, 0.34), 0.012, seg=4)
    for q in (-1, 1):
        nastro(PC, curva([(0.0, z + 1.42), (q * 0.45, z + 1.36), (q * 0.85, z + 1.14), (q * 1.20, z + 0.92), (q * 1.36, z + 0.50)], 4), 0.24, 0.0, 0.12)
        for a, b, k in ((0.34, 1.42, 0.62), (0.86, 1.18, 0.66), (1.22, 0.86, 0.60), (1.36, 0.44, 0.46)):
            posa(PC, B_["girale"], q * a, z + b, 0.10, k, q)
        nastro(PC, curva([(0.0, z - 1.62), (q * 0.35, z - 1.52), (q * 0.62, z - 1.28), (q * 1.02, z - 0.98), (q * 1.24, z - 0.52)], 4), 0.24, 0.0, 0.09)
        ricciolo(PC, q * 1.14, z - 0.78, 0.13, 0.0, 0.12, q)
        ricciolo(PC, q * 1.98, 20.22, 0.22, -0.45, 0.10, q)
        box(PC, *X(q, 1.70, 2.12), 20.0, 20.30, -0.45, 0.05)
    # campanile a vela a due piani, arretrato di un metro
    faccia(0, 1.0)
    z = 20.0
    sol(True)
    box(PC, -1.55, 1.55, z, z + 0.35, -1.05, 0.05)
    for q in (-1, 1):
        box(CA, *X(q, 0.50, 1.24), z + 0.35, z + 2.20, -0.95, 0.0)
        box(CA, *X(q, 0.36, 0.92), z + 2.95, z + 4.22, -0.85, -0.10)
    arco_muro(CA, 0.0, z + 2.20, 0.50, -1.24, 1.24, z + 2.95, -0.95, 0.0, 12)
    arco_muro(CA, 0.0, z + 4.22, 0.36, -0.92, 0.92, z + 4.85, -0.85, -0.10, 12)
    sol(False)
    arco(PC, 0.0, z + 2.20, 0.60, 0.60, 0.13, -0.05, 0.08, n=12)
    arco(PC, 0.0, z + 4.22, 0.45, 0.45, 0.11, -0.15, -0.02, n=12)
    for q in (-1, 1):
        box(PC, *X(q, 0.78, 1.30), z + 0.35, z + 2.36, -1.0, 0.09)
        for z0, z1, sp in ((2.36, 2.46, 0.10), (2.62, 2.74, 0.14), (2.74, 2.84, 0.22)):
            box(PC, *X(q, 0.66 - sp, 1.30 + sp), z + z0, z + z1, -1.05, 0.10 + sp)
        box(CA, *X(q, 0.70, 1.28), z + 2.46, z + 2.62, -0.95, 0.06)
        box(CO, *X(q, 0.42, 1.58), z + 2.84, z + 2.96, -1.1, 0.36)
        box(PC, *X(q, 0.52, 0.98), z + 2.96, z + 3.72, -0.9, 0.0)
        for z0, z1, sp in ((3.72, 3.80, 0.07), (3.92, 4.02, 0.14)):
            box(PC, *X(q, 0.52 - sp, 0.98 + sp), z + z0, z + z1, -0.95, sp)
        box(CO, *X(q, 0.34, 1.20), z + 4.02, z + 4.14, -1.0, 0.22)
        # fianchi a voluta dei due piani
        nastro(PC, curva([(q * 1.80, z + 0.30), (q * 1.66, z + 0.72), (q * 1.42, z + 0.98), (q * 1.36, z + 1.50), (q * 1.46, z + 1.90)], 4), 0.20, -0.75, -0.05)
        ricciolo(PC, q * 1.72, z + 0.46, 0.22, -0.75, 0.0, q)
        ricciolo(PC, q * 1.46, z + 1.84, 0.15, -0.75, 0.0, -q)
        nastro(PC, curva([(q * 1.36, z + 3.00), (q * 1.18, z + 3.16), (q * 1.06, z + 3.50)], 4), 0.15, -0.70, -0.08)
        nastro(PC, curva([(q * 1.02, z + 4.20), (q * 0.90, z + 4.52), (q * 0.62, z + 4.66), (q * 0.44, z + 4.94), (0.0, z + 5.08)], 4), 0.20, -0.85, 0.02)
        ricciolo(PC, q * 0.92, z + 4.40, 0.18, -0.7, 0.05, q)
        ricciolo(PC, q * 0.36, z + 5.00, 0.13, -0.7, 0.05, -q)
    posa(PC, B_["conchiglia"], 0.0, z + 5.06, -0.10, 0.60)
    tube(FE, (0.0, z + 5.0, -0.4), (0.0, z + 6.0, -0.4), 0.02, seg=5)
    tube(FE, (-0.20, z + 5.70, -0.4), (0.20, z + 5.70, -0.4), 0.016, seg=5)
    for zc, k in ((z + 2.28, 1.30), (z + 4.30, 0.90)):
        lathe("bronzo_patina", 0.0, -0.48, zc - 0.78 * k, [(0.0, 0.33 * k), (0.05 * k, 0.32 * k), (0.18 * k, 0.24 * k), (0.42 * k, 0.19 * k), (0.56 * k, 0.17 * k), (0.62 * k, 0.12 * k), (0.66 * k, 0.03 * k)], seg=14)
        box(PO, -0.40 * k, 0.40 * k, zc - 0.13 * k, zc - 0.01, -0.55, -0.41)
    kit.frame[:] = base


def statue_nuove(D, S):
    """San Sebastiano (nudo, braccia legate dietro il capo) e il prete con la cotta e il libro della nicchia di sinistra."""
    S["sebastiano"] = scultura.scolpisci("sebastiano", scultura._uomo(
        (0.02, 0.905, 0.06), (0.0, 0.70, 0.02), (0.02, 0.47, 0.02), ((-0.20, 0.90, 0.02), (0.20, 0.90, 0.02)), ((-0.07, 0.99, -0.03), (0.08, 0.99, -0.03)),
        ((-0.05, 0.25, 0.06), (0.09, 0.26, 0.02)), ((-0.05, 0.02, 0.05), (0.10, 0.02, 0.0)),
        extra=(("u", (0.02, 0.47, 0.06), (0.125, 0.055, 0.075)), ("c", (0.12, 0.48, 0.05), (0.16, 0.34, 0.03), 0.030, 0.018),
               ("t", (0.02, -0.01, -0.02), (0.02, 0.02, -0.02), 0.17, 0.16), ("c", (-0.12, 0.0, -0.07), (-0.10, 0.62, -0.10), 0.05, 0.04))), 0.0085, 2600, 1)
    S["prete"] = scultura.scolpisci("prete", scultura._ritto(
        ((-0.29, 0.97, 0.05), (0.29, 0.97, 0.05)), ((-0.16, 0.96, 0.22), (0.20, 1.02, 0.21)), scultura.viso(0.02, 1.535, 0.045, 0.120, 0.03),
        [("b", (0.13, 1.06, 0.215), (0.10, 0.125, 0.032)), ("t", (0.02, 0.44, 0.0), (0.02, 0.62, 0.0), 0.245, 0.205)], manto=0), 0.0105, 3000, 1)
    # il gallo coronato dello stemma di Gallipoli: guarda a sinistra (alto 0,85)
    S["gallo"] = scultura.scolpisci("gallo", [
        ("u", (0.02, 0.38, 0.05), (0.20, 0.13, 0.08), -0.35), ("c", (-0.12, 0.44, 0.06), (-0.17, 0.62, 0.06), 0.085, 0.055), ("u", (-0.19, 0.67, 0.07), (0.075, 0.065, 0.055)),
        ("c", (-0.25, 0.67, 0.07), (-0.33, 0.64, 0.07), 0.028, 0.010), ("u", (-0.23, 0.58, 0.08), (0.025, 0.045, 0.03)), ("t", (-0.18, 0.73, 0.06), (-0.17, 0.82, 0.06), 0.055, 0.080),
        *[("c", (0.14, 0.42 + 0.02 * n, 0.05), (0.32 - 0.03 * n, 0.44 + 0.12 * n, 0.05), 0.045, 0.028) for n in range(4)], ("u", (0.04, 0.38, 0.12), (0.13, 0.07, 0.04), -0.3),
        *[("c", (0.02 + 0.09 * n, 0.28, 0.05), (0.00 + 0.10 * n, 0.04, 0.05), 0.032, 0.022) for n in (0, 1)], *[("c", (0.00 + 0.10 * n, 0.03, 0.05), (-0.08 + 0.10 * n, 0.01, 0.06), 0.022, 0.016) for n in (0, 1)]],
        0.0095, 1100, 1)
    # figure ripetute o lontane dalla strada: bastano meno triangoli
    S["testina"], D["cherubino"], D["erma"], D["piede"] = (scultura.leggera(n, t) for n, t in (("testina", 420), ("cherubino", 560), ("erma", 1000), ("piede", 380)))
    S["grappolo_leggero"] = scultura.leggera("grappolo", 700)


def masse_alte(sol):
    """collisioni della parte alta: scatole semplici e invisibili al posto di cornici, archi e volute."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for x0, x1, z0, z1, d0, d1 in ((-12.95, 12.95, 9.0, 10.55, -1.0, 0.55), (-12.4, 12.4, 10.55, 12.42, -1.0, 0.35), (-7.1, 7.1, 12.42, 18.75, -1.6, 0.1),
                                   (-7.3, -1.95, 18.75, 19.80, -0.8, 0.4), (1.95, 7.3, 18.75, 19.80, -0.8, 0.4), (-2.12, 2.12, 18.75, 22.1, -1.0, 0.1),
                                   (-10.2, -7.1, 12.42, 13.2, -0.75, 0.1), (7.1, 10.2, 12.42, 13.2, -0.75, 0.1), (-11.2, -10.1, 12.42, 15.9, -0.6, 0.5), (10.1, 11.2, 12.42, 15.9, -0.6, 0.5),
                                   (-6.0, 6.0, 9.95, 18.55, -22.3, -1.6), (-6.6, 6.6, 9.95, 21.6, -35.0, -22.3),
                                   (-16.33, -11.97, 0.0, 20.0, -20.75, -16.65), (-15.4, -12.9, 20.0, 24.9, -18.6, -17.65)):
        box(M, x0, x1, z0, z1, d0, d1)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.COLORS["gct_scudo"], kit.COLORS["gct_lettere"] = (0.20, 0.30, 0.52), (0.36, 0.26, 0.16)
    kit.FLAT_SHEETS += ("gct_lettere",)
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    D, S, B_ = scultura.figure(), scultura.santi(), scultura.bestiario()
    statue_nuove(D, S)
    Quota.attiva = True
    ordine_basso(D, S, B_, sol)
    portale(D, S, B_, sol)
    muto = lambda v: None                                  # in alto le collisioni le fa masse_alte
    attico(D, S, B_, muto)
    ordine_alto(D, S, B_, muto)
    Quota.attiva = False
    sagrato(sol)
    corpo(sol)
    campanile(D, S, B_, muto)
    masse_alte(sol)
    ob = kit.build(ID)
    # da lontano muri, cornici e scanalature restano interi: si alleggeriscono solo statue e intagli
    ob["lod1_min"], ob["lod1_fermi"] = 0.85, ",".join(m for m in kit.COLORS if m.startswith("gct_") and m not in (FI, ST))
    if not bozza:                                          # "-- bozza": salta la pulizia (un minuto) nei giri di prova
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("gallipoli_ct_", 1629, {
        M: ("conci", 256, 11, 5, 0.045, 0.90, 0.10), FL: ("conci", 256, 14, 6, 0.060, 0.88, 0.09), ZO: ("conci", 256, 6, 3, 0.06, 0.84, 0.18),
        ME: ("rumore", 128, 0.10, 0.012), CO: ("rumore", 128, 0.24, 0.010), OM: ("rumore", 64, 0.10, 0.0), FI: ("rumore", 128, 0.10, 0.006), ST: ("rumore", 128, 0.07, 0.002),
        DE: ("rumore", 128, 0.06, 0.004), PO: ("rumore", 128, 0.10, 0.010), BU: ("rumore", 64, 0.05, 0.0), FE: ("rumore", 64, 0.05, 0.0), SO: ("rumore", 64, 0.08, 0.0),
        CA: ("rumore", 128, 0.030, 0.002), CB: ("rumore", 128, 0.045, 0.003), PC: ("conci", 256, 9, 4, 0.03, 0.92, 0.07), TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.10),
        GI: ("conci", 128, 3, 2, 0.05, 0.88, 0.08)})
    img[FR] = scultura.girali(FR, "gallipoli_ct_fregio.png", forza=0.8)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
