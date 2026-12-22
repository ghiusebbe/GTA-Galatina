"""
Faro di Punta Palascìa (Capo d'Otranto, 1867): il punto più a est d'Italia. Modello nuovo di dicembre 2026, fatto col metodo di
.claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/punta_palascia.blend --python Modelli/punta_palascia.py [-- bozza]
    blender -b Modelli/punta_palascia.blend --python Tools/blender_landmark.py -- esporta

Misure: sette foto incrociate con l'orizzonte del mare e l'ortofoto della Regione Puglia (Tools/sorgenti/punta_palascia/, scarto medio
0,5-1,4 pixel). Dal pavimento alla punta 32,6 m: le guide dicono 32. Fonti e stime: LEGGIMI.md nella stessa cartella.

Unità: metri. x = lungo la facciata del cortile (verso sud), d = verso terra (ovest), z = dal pavimento del cortile, che sta TERRA metri
sopra il piano del gioco. Lo zero della facciata è a metà del muro ovest; il punto del luogo è sul piazzale, in (PX, PD).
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
import scultura  # noqa: E402
from kit import box, lathe, prism, tube, wedge  # noqa: E402

ID = "punta_palascia"
TERRA = 1.2
PX, PD = 17.0, 14.0
L, D = 9.25, 10.2                                          # mezza lunghezza e profondità dell'edificio
A1, A2, AR = -2.8, 2.75, 0.36                              # avancorpo davanti alla torre
ZC, ZP, ZR = 8.46, 9.41, 8.62                              # cornicione, parapetto, terrazzo
TD = -2.2                                                  # asse della torre
E1, E2, F1, F2, ZD = -11.05, -1.1, 7.9, 17.8, 9.79         # deposito
G1, G2, H1, H2, ZK = 6.58, 11.17, 5.86, 9.62, 4.58         # casotto
B, BD, CO, SC, CT, PS, BU, PO = "pal_bianco", "pal_calce", "pal_carparo", "pal_scrostato", "pal_cotto", "pal_persiana", "pal_buio", "pal_legno"
FU, GI, FE, LE, FA, TR, SA, MA, PA, RI = ("pal_fusto", "pal_giunto", "pal_ferro", "pal_lente", "pal_roccia", "pal_terreno", "pal_scoglio",
                                          "pal_macchia", "pal_palo", "pal_ghiaia")
kit.COLORS.update({
    B: (0.92, 0.895, 0.84), BD: (0.89, 0.865, 0.80), CO: (0.63, 0.545, 0.44), SC: (0.67, 0.575, 0.46), CT: (0.77, 0.67, 0.53), PS: (0.38, 0.39, 0.385),
    BU: (0.09, 0.09, 0.09), PO: (0.33, 0.25, 0.18), FU: (0.92, 0.885, 0.815), GI: (0.71, 0.655, 0.57), FE: (0.36, 0.40, 0.39), LE: (0.98, 0.86, 0.52),
    FA: (0.76, 0.73, 0.66), TR: (0.61, 0.54, 0.39), SA: (0.77, 0.745, 0.69), MA: (0.36, 0.39, 0.22), PA: (0.52, 0.36, 0.22), RI: (0.80, 0.73, 0.60),
})
kit.TILE.update({B: 5.0, BD: 4.0, CO: 2.0, SC: 2.0, CT: 2.4, PS: 1.0, BU: 1.0, PO: 1.2, FU: 5.0, GI: 1.0, FE: 1.0, LE: 1.0, FA: 3.0, TR: 6.0, SA: 2.2,
                 MA: 1.2, PA: 1.0, RI: 3.0})


# ---- riferimenti ----------------------------------------------------------------
def XY(x, d):
    return (x - PX, PD - d)


def piano():
    """piano della facciata del cortile: x verso sud, d verso ovest."""
    kit.frame[:] = [-PX, PD, 1.0, 0.0, 0.0, -1.0]


def lato(a, b):
    """facciata da a a b (x, d), con l'esterno a destra; rende la mezza lunghezza."""
    return kit.set_frame(XY(*a), XY(*b))


def giro(mat, pianta, profilo):
    """cornice che gira attorno a una pianta (x, d) con gli angoli a 45 gradi: profilo chiuso [(sporgenza, z)]."""
    p = [XY(*q) for q in pianta]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0:
        p = p[::-1]
    n, m, v = len(p), len(profilo), []
    for s, z in profilo:
        v += [(x, y, z) for x, y in scultura.allarga(p, s)]
    kit.add(mat, v, [[j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i] for j in range(m) for i in range(n)])


def solo_urto(f):
    """aggiunge un pezzo alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    prima, scultura._COLL["on"] = scultura._COLL["on"], True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, prima


# ---- pezzi ripetuti -------------------------------------------------------------
def parete(mat, x0, x1, z0, z1, vani, sp=0.32):
    """muro spesso sp col filo esterno a d = 0 e le aperture vere: vani = [(x0, x1, z0, z1)]."""
    tagli = sorted({x0, x1} | {q for v in vani for q in v[:2]})
    for a, b in zip(tagli, tagli[1:]):
        z = z0
        for v in sorted((v for v in vani if v[0] <= a + 1e-6 and v[1] >= b - 1e-6), key=lambda v: v[2]):
            if v[2] > z + 1e-6:
                box(mat, a, b, z, v[2], -sp, 0.0)
            z = v[3]
        box(mat, a, b, z, z1, -sp, 0.0)


def persiana(x0, x1, z0, z1, d=-0.10, davanzale=True):
    """due ante a stecche dentro il vano, col davanzale di pietra."""
    box(BU, x0, x1, z0, z1, -0.33, -0.30)
    m = (x0 + x1) / 2
    for a, b in ((x0 + 0.01, m - 0.008), (m + 0.008, x1 - 0.01)):
        t = 0.07
        box(PS, a, a + t, z0 + 0.02, z1 - 0.02, d - 0.05, d)
        box(PS, b - t, b, z0 + 0.02, z1 - 0.02, d - 0.05, d)
        meta = z0 + (z1 - z0) * 0.42
        for za, zb in ((z0 + 0.02, z0 + 0.13), (meta - 0.05, meta + 0.05), (z1 - 0.11, z1 - 0.02)):
            box(PS, a + t, b - t, za, zb, d - 0.05, d)
        for za, zb in ((z0 + 0.13, meta - 0.05), (meta + 0.05, z1 - 0.11)):
            n = max(2, round((zb - za) / 0.105))
            for i in range(n):
                z = za + (zb - za) * i / n
                wedge(PS, a + t, b - t, [(d, z), (d, z + 0.02), (d - 0.05, z + 0.10), (d - 0.05, z + 0.08)])
    if davanzale:
        box(B, x0 - 0.10, x1 + 0.10, z0 - 0.09, z0, -0.2, 0.09)


def porta(x0, x1, z0, z1, d=-0.18):
    box(PO, x0, x1, z0, z1, d - 0.05, d)
    n = 5
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        box(BU, x - 0.012, x + 0.012, z0 + 0.02, z1 - 0.02, d, d + 0.006)
    for z in (z0 + 0.35, (z0 + z1) / 2, z1 - 0.3):
        box(PO, x0 + 0.03, x1 - 0.03, z, z + 0.12, d, d + 0.03)


def scrostato(x, z, w, h, seme, d=0.0):
    """intonaco caduto: chiazza frastagliata e sottile che lascia vedere la malta sotto (w, h = ingombro)."""
    r = random.Random(seme)
    n = 34
    onde = [(k, r.uniform(0, 6.28), 0.16 / k ** 0.55) for k in (2, 3, 5, 7, 9, 12)]
    v = [kit.P(x, z, d + 0.012)]
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 0.80 + sum(m * math.sin(q * a + f) for q, f, m in onde) * 0.62 + r.uniform(-0.05, 0.05)
        k = max(0.45, min(1.0, k)) / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.55
        v.append(kit.P(x + max(-w / 2, min(w / 2, w / 2 * k * math.cos(a))), z + max(-h / 2, min(h / 2, h / 2 * k * math.sin(a))), d + 0.012))
    m = len(v)
    v += [kit.P(x, z, d - 0.03)]
    for i in range(n):
        a, b, c = v[1 + i]
        nx, ny = kit.frame[4], kit.frame[5]
        v.append((a - nx * 0.042, b - ny * 0.042, c))
    f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[m, m + 1 + (i + 1) % n, m + 1 + i] for i in range(n)]
    f += [[1 + i, m + 1 + i, m + 1 + (i + 1) % n, 1 + (i + 1) % n] for i in range(n)]
    kit.add(SC, v, f)


def risalita(x0, x1, z0, h, seme, d=0.0):
    """intonaco mangiato dal basso (umido e salsedine): fascia col bordo alto frastagliato, alta in media h."""
    r = random.Random(seme)
    n = max(5, round((x1 - x0) / 0.16))
    onde = [(k, r.uniform(0, 6.28), 0.30 / k ** 0.6) for k in (1, 2, 3, 5, 8)]
    alto = []
    for i in range(n + 1):
        t = i / n
        k = 1 + (sum(m * math.sin(q * 2.6 * t * (x1 - x0) / 3 + p) for q, p, m in onde) * 0.8 + r.uniform(-0.06, 0.06)) * min(1.0, 0.95 / h)
        alto.append(z0 + h * max(0.12, min(1.45, k)))
    v = []
    for i, z in enumerate(alto):
        x = x0 + (x1 - x0) * i / n
        v += [kit.P(x, z0, d + 0.012), kit.P(x, z, d + 0.012), kit.P(x, z, d - 0.03), kit.P(x, z0, d - 0.03)]
    q = [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n) for k in range(4)]
    kit.add(SC, v, q + [[0, 1, 2, 3], [4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n]])


def pluviale(x, z0, z1, d=0.0):
    tube(B, (x, z0, d + 0.09), (x, z1, d + 0.09), 0.055, seg=6)
    for z in np.arange(z0 + 0.6, z1, 1.9):
        box(CO, x - 0.085, x + 0.085, z, z + 0.05, d, d + 0.16)


# ---- edificio dei fanalisti -----------------------------------------------------
def edificio():
    pianta = [(-L, 0.0), (A1, 0.0), (A1, AR), (A2, AR), (A2, 0.0), (L, 0.0), (L, -D), (-L, -D)]
    retta = [(-L, 0.0), (L, 0.0), (L, -D), (-L, -D)]
    piano()
    box(B, -L + 0.3, L - 0.3, 0.0, ZR - 0.05, -D + 0.3, -0.3)                      # nucleo
    solo_urto(lambda: (box(B, -L, L, -TERRA, ZP, -D, 0.0), box(B, A1, A2, -TERRA, ZP, 0.0, AR)))
    su, giu = (5.18, 7.22), (1.20, 3.20)

    # ovest, verso il cortile
    piano()
    vani = [(-5.95, -4.95, *su), (-6.0, -5.05, 0.02, 2.62)]
    parete(B, -L, A1, 0.0, ZC - 0.3, vani)
    persiana(*vani[0])
    porta(*vani[1])
    vani = [(5.15, 6.25, *su), (5.15, 6.25, 0.27, 2.75)]
    parete(B, A2, L, 0.0, ZC - 0.3, vani)
    persiana(*vani[0])
    persiana(*vani[1])
    kit.frame[:] = [-PX, PD - AR, 1.0, 0.0, 0.0, -1.0]                              # avancorpo
    v = (-0.45, 0.85, 5.40, 7.30)
    parete(B, A1, A2, 0.0, ZC - 0.3, [v], sp=0.5)
    persiana(*v)
    pluviale(A1 + 0.12, 0.0, ZC - 0.35)
    risalita(A1 + 0.22, A2 - 0.02, 0.10, 2.5, 5)
    scrostato(0.5, 4.55, 2.6, 0.55, 6)
    piano()
    risalita(-L + 0.02, -6.02, 0.10, 2.9, 7)
    risalita(-5.03, A1 - 0.02, 0.10, 2.4, 8)
    risalita(-8.9, -4.6, 4.37, 0.5, 9)
    risalita(A2 + 0.02, 5.03, 0.10, 2.3, 1)
    risalita(6.38, L - 0.02, 0.10, 1.7, 2)
    risalita(2.9, 5.0, 4.37, 0.45, 4)
    scrostato(7.9, 3.35, 1.5, 0.8, 3)
    piano()

    # nord
    h = lato((-L, -D), (-L, 0.0))
    cx = [(-8.45 + D / 2, -7.45 + D / 2), (-2.95 + D / 2, -1.95 + D / 2)]
    parete(B, -h, h, 0.0, ZC - 0.3, [(a, b, *q) for a, b in cx for q in (su, giu)])
    for a, b in cx:
        persiana(a, b, *su)
        persiana(a, b, *giu)
    for z in (2.45, 6.5):                                                          # feritoie
        box(BU, -0.09, 0.05, z - 0.2, z + 0.2, 0.0, 0.012)
        box(CO, -0.14, 0.10, z - 0.26, z - 0.2, 0.0, 0.05)
    risalita(-h + 0.02, h - 0.5, 0.10, 0.55, 11)
    risalita(1.0, 2.2, 1.0, 1.3, 12)
    pluviale(h - 0.35, 0.0, ZC - 0.35)

    # sud
    h = lato((L, 0.0), (L, -D))
    cx = [(2.1 - D / 2, 3.05 - D / 2), (7.5 - D / 2, 8.45 - D / 2)]
    parete(B, -h, h, 0.0, ZC - 0.3, [(a, b, *q) for a, b in cx for q in (su, giu)])
    for a, b in cx:
        persiana(a, b, *su)
        persiana(a, b, *giu)
    risalita(-h + 0.02, -0.55, 0.10, 0.45, 21)
    risalita(-0.3, h - 0.02, 0.10, 0.40, 22)
    pluviale(-0.42, 0.0, ZC - 0.35)

    # est, verso il mare: nessuna foto, finestre come sugli altri lati
    h = lato((L, -D), (-L, -D))
    cx = [(-6.1, -5.1), (-0.5, 0.5), (5.1, 6.1)]
    parete(B, -h, h, 0.0, ZC - 0.3, [(a, b, *q) for a, b in cx for q in (su, giu)])
    for a, b in cx:
        persiana(a, b, *su)
        persiana(a, b, *giu)
    risalita(-h + 0.02, -3.1, 0.10, 0.6, 31)
    risalita(-2.9, 2.9, 0.10, 0.4, 32)
    risalita(3.1, h - 0.02, 0.10, 0.65, 33)
    pluviale(-3.0, 0.0, ZC - 0.35)
    pluviale(3.0, 0.0, ZC - 0.35)

    # scarpa alla base, fino al piano del gioco, e cordone che la chiude
    piano()
    giro(B, retta, [(0.03, 0.0), (0.16, -0.35), (0.42, -TERRA), (-0.4, -TERRA), (-0.4, 0.0)])
    giro(CO, retta, [(-0.1, 0.10), (0.03, 0.10), (0.09, 0.05), (0.09, -0.04), (0.03, -0.09), (-0.1, -0.09)])
    # marcapiano: gocciolatoio, toro, listello (l'avancorpo sporge di più e lo interrompe, come nelle foto)
    giro(CO, retta, [(-0.1, 4.37), (0.02, 4.37), (0.15, 4.33), (0.16, 4.28), (0.13, 4.20), (0.07, 4.16), (0.07, 4.06), (0.03, 4.02), (-0.1, 4.02)])
    # cornicione: lastra, gola, sottocornice, fregio e listello
    giro(CO, pianta, [(-0.3, ZC + 0.03), (0.0, ZC + 0.03), (0.37, ZC - 0.02), (0.38, ZC - 0.12), (0.33, ZC - 0.15), (0.31, ZC - 0.22), (0.24, ZC - 0.30),
                      (0.20, ZC - 0.37), (0.10, ZC - 0.40), (0.08, ZC - 0.50), (0.02, ZC - 0.53), (-0.3, ZC - 0.53)])
    giro(B, pianta, [(-0.2, ZC - 0.5), (0.014, ZC - 0.5), (0.014, ZC - 0.92), (-0.2, ZC - 0.92)])
    giro(CO, pianta, [(-0.1, ZC - 0.90), (0.03, ZC - 0.90), (0.05, ZC - 0.93), (0.05, ZC - 0.97), (0.0, ZC - 0.99), (-0.1, ZC - 0.99)])
    # parapetto con la copertina, terrazzo di cotto
    giro(B, pianta, [(0.0, ZC), (0.0, ZP - 0.05), (-0.32, ZP - 0.05), (-0.32, ZC)])
    giro(BD, pianta, [(0.03, ZP - 0.06), (0.03, ZP), (-0.35, ZP), (-0.35, ZP - 0.06)])
    box(CT, -L + 0.2, L - 0.2, ZR - 0.05, ZR, -D + 0.2, AR - 0.2)
    box(B, -3.25, -3.0, ZR, ZP - 0.02, -D + 0.3, -3.6)                              # muretto che separa la parte nord del terrazzo
    box(B, -3.25, -3.0, ZR, ZP + 0.35, -2.1, -0.2)
    box(B, 3.9, 4.6, ZR, ZR + 0.42, -5.2, -4.7)                                     # sfiato con due bocche
    box(BD, 3.82, 4.68, ZR + 0.42, ZR + 0.5, -5.28, -4.62)
    for x in (4.0, 4.32):
        box(BU, x, x + 0.18, ZR + 0.08, ZR + 0.32, -4.7, -4.69)
    for x in (-6.2, 6.6):                                                           # bocchette dell'acqua piovana
        box(BU, x - 0.12, x + 0.12, ZR, ZR + 0.12, -0.325, -0.315)


# ---- torre e lanterna -----------------------------------------------------------
def raggio(z):
    q = [(8.4, 2.62), (11.2, 2.545), (18.9, 2.315), (26.7, 2.075), (27.4, 2.06)]
    for (za, ra), (zb, rb) in zip(q, q[1:]):
        if z <= zb:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return q[-1][1]


def torre():
    piano()
    xt, seg = -0.06, 32
    lathe(FU, xt, TD, 0.0, [(z, raggio(z)) for z in (8.4, 11.2, 15.0, 18.9, 22.8, 26.7, 27.4)], seg=seg)
    solo_urto(lambda: kit.cyl(FU, xt, TD, 8.4, 28.4, 2.5, 2.1, seg=10))
    for z in (11.2, 18.9, 26.7):                                                    # anelli
        r = raggio(z)
        lathe(GI, xt, TD, 0.0, [(z - 0.03, r - 0.1), (z - 0.028, r + 0.012), (z + 0.026, r + 0.011), (z + 0.03, r - 0.1)], seg=seg)
    for k in range(8):                                                              # giunti verticali, uno ogni 45 gradi
        a = math.radians(22.5 + 45 * k)
        c, s = math.cos(a), math.sin(a)
        v = []
        for z in (8.6, 11.2, 18.9, 26.7, 27.4):
            r = raggio(z)
            v += [kit.P(xt + rr * s + w * c, z, TD + rr * c - w * s) for rr, w in ((r - 0.05, -0.02), (r + 0.008, -0.02), (r + 0.008, 0.02), (r - 0.05, 0.02))]
        kit.add(GI, v, [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(4) for j in range(4)] + [[3, 2, 1, 0], [16, 17, 18, 19]])

    def vano(az, z0, z1, w, mat, cornice=True):
        a, r = math.radians(az), raggio(z0)
        c, s = math.cos(a), math.sin(a)
        cx, cy = XY(xt + (r - 0.06) * s, TD + (r - 0.06) * c)
        kit.frame[:] = [cx, cy, c, s, s, -c]
        if cornice:
            for x0, x1, za, zb in ((-w / 2 - 0.12, -w / 2, z0, z1 + 0.12), (w / 2, w / 2 + 0.12, z0, z1 + 0.12), (-w / 2 - 0.12, w / 2 + 0.12, z1, z1 + 0.14)):
                box(BD, x0, x1, za, zb, -0.25, 0.13)
        box(mat, -w / 2, w / 2, z0, z1, -0.2, 0.075)
        piano()

    vano(-90, ZR, ZR + 1.95, 0.95, PO)                                              # porticina sul terrazzo, a nord
    for az in (-90, 90):
        vano(az, 25.85, 26.45, 0.42, BU)                                            # finestrini sotto il ballatoio
    for az, z in ((90, 14.6), (-90, 17.2), (90, 21.6)):                             # feritoie della scala a chiocciola (stimate)
        vano(az, z, z + 0.7, 0.24, BU, cornice=False)

    # ballatoio, tamburo, lanterna
    lathe(CO, xt, TD, 0.0, [(27.28, 2.0), (27.30, 2.14), (27.42, 2.20), (27.50, 2.31), (27.58, 2.42), (27.64, 2.43), (27.66, 2.0)], seg=seg)
    lathe(FU, xt, TD, 0.0, [(27.60, 2.0), (27.62, 2.45), (27.66, 2.47), (28.30, 2.47), (28.36, 2.52), (28.46, 2.52),
                            (28.50, 2.44), (28.52, 1.9)], seg=seg)
    lathe(FU, xt, TD, 0.0, [(28.45, 1.97), (29.50, 1.96), (29.53, 2.01), (29.63, 2.01), (29.64, 1.74), (28.95, 1.72), (28.94, 0.02)], seg=seg)
    lathe(GI, xt, TD, 0.0, [(28.80, 1.90), (28.81, 1.984), (28.85, 1.984), (28.86, 1.90)], seg=seg)
    n = 12
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        x, d = xt + 1.27 * math.sin(a), TD + 1.27 * math.cos(a)
        tube(FE, (x, 28.95, d), (x, 31.0, d), 0.036, seg=5)
        b = 2 * math.pi * (i + 1.5) / n
        for z, r in ((29.72, 0.03), (30.9, 0.045)):
            tube(FE, (x, z, d), (xt + 1.27 * math.sin(b), z, TD + 1.27 * math.cos(b)), r, seg=5)
    lathe(FE, xt, TD, 0.0, [(28.95, 1.31), (29.35, 1.31), (29.40, 1.22), (29.40, 0.4)], seg=24)                    # basamento della lanterna
    lathe(FE, xt, TD, 0.0, [(29.35, 0.36), (29.75, 0.36), (29.80, 0.46), (29.86, 0.46)], seg=16)
    prof = []
    for i in range(9):                                                              # lente di Fresnel ad anelli
        z = 29.86 + 0.1 * i
        r = 0.36 + 0.13 * math.sin(math.pi * (i + 0.5) / 9)
        prof += [(z, r - 0.04), (z + 0.05, r + 0.03), (z + 0.095, r - 0.04)]
    lathe(LE, xt, TD, 0.0, prof, seg=16)
    lathe(FE, xt, TD, 0.0, [(30.76, 0.42), (30.84, 0.42), (30.92, 0.12), (31.0, 0.1)], seg=16)
    lathe(FE, xt, TD, 0.0, [(30.94, 1.1), (30.95, 1.40), (31.0, 1.46), (31.08, 1.46), (31.12, 1.36), (31.32, 1.24), (31.52, 1.04), (31.70, 0.78), (31.83, 0.50),
                            (31.90, 0.26), (31.95, 0.16), (32.03, 0.14), (32.08, 0.21), (32.18, 0.26), (32.29, 0.23), (32.37, 0.11), (32.42, 0.05), (32.95, 0.015)], seg=24)
    for i in range(n):                                                              # costoloni della cupola
        a = 2 * math.pi * (i + 0.5) / n
        pts = [(xt + r * math.sin(a), z, TD + r * math.cos(a)) for z, r in ((31.12, 1.38), (31.32, 1.26), (31.52, 1.06), (31.70, 0.80), (31.90, 0.28))]
        for p, q in zip(pts, pts[1:]):
            tube(FE, p, q, 0.032, seg=4)


# ---- deposito con la scala esterna, casotto, cortile -----------------------------
def scalini(asse, a0, a1, z0, z1, l0, l1, n, base):
    """rampa di n scalini pieni lungo d (asse = "d") o lungo x; l0, l1 = larghezza."""
    for i in range(n):
        p, q = a0 + (a1 - a0) * i / n, a1
        z = z0 + (z1 - z0) * (i + 1) / n
        zz = z - (z1 - z0) / n
        lo, hi = min(p, q), max(p, q)
        if asse == "d":
            box(BD, l0, l1, zz if i else base, z, lo, hi)
        else:
            box(BD, lo, hi, zz if i else base, z, l0, l1)
    alza = [(a0, z0), (a1, z1), (a1, base), (a0, base)]
    if asse == "d":
        solo_urto(lambda: wedge(BD, l0, l1, alza))
    else:
        solo_urto(lambda: prism(BD, alza, l0, l1))


def deposito(sol):
    piano()
    box(BD, E1 + 0.3, E2 - 0.3, -TERRA, ZD - 0.62, F1 + 0.3, F2 - 0.3)
    solo_urto(lambda: box(BD, E1, E2, -TERRA, ZD - 0.6, F1, F2))
    kit.frame[:] = [-PX, PD - F2, 1.0, 0.0, 0.0, -1.0]                              # ovest
    v = (-7.45, -6.75, 6.40, 7.95)
    parete(BD, E1, E2, 3.0, ZD - 0.6, [v])
    persiana(*v)
    h = lato((E2, F2), (E2, F1))                                                    # sud: due finestre gemelle
    m = (F1 + F2) / 2
    vani = [(m - 14.8, m - 13.8, 5.6, 7.92), (m - 12.35, m - 11.35, 5.6, 7.92)]
    parete(BD, -h, h, -TERRA, ZD - 0.6, vani)
    for v in vani:
        persiana(*v)
    h = lato((E1, F1), (E1, F2))                                                    # nord: porta sul primo pianerottolo
    v = (11.85 - m, 12.8 - m, 5.45, 7.92)
    parete(BD, -h, h, 1.0, ZD - 0.6, [v])
    porta(*v)
    box(BU, 13.6 - m, 13.9 - m, 7.3, 7.65, 0.0, 0.02)
    h = lato((E2, F1), (E1, F1))                                                    # est: il muro alto sul cortile (visto solo dall'alto, stimato)
    vani = [(-3.2, -2.1, 0.02, 2.45), (1.6, 2.6, 5.6, 7.6), (-3.1, -2.1, 5.6, 7.6)]
    parete(BD, -h, h, -TERRA, ZD - 0.6, vani)
    porta(*vani[0])
    persiana(*vani[1])
    persiana(*vani[2])
    risalita(-2.05, h - 0.02, 0.02, 1.6, 45)
    piano()
    varco = (-8.45, -7.35)                                                          # da qui la scala sbocca sul terrazzo
    for x0, x1, d0, d1 in ((E1, varco[0], F2 - 0.32, F2), (varco[1], E2, F2 - 0.32, F2), (E1, E2, F1, F1 + 0.32), (E1, E1 + 0.32, F1 + 0.32, F2 - 0.32),
                           (E2 - 0.32, E2, F1 + 0.32, F2 - 0.32)):
        sol(True)
        box(BD, x0, x1, ZD - 0.6, ZD - 0.05, d0, d1)
        sol(False)
        box(B, x0 - 0.02, x1 + 0.02, ZD - 0.05, ZD, d0 - 0.02, d1 + 0.02)
    box(CT, E1 + 0.3, E2 - 0.3, ZD - 0.62, ZD - 0.59, F1 + 0.3, F2)
    box(BD, -4.4, -3.7, ZD - 0.6, ZD + 0.25, 9.2, 9.8)                              # comignolo
    box(CO, -4.5, -3.6, ZD + 0.25, ZD + 0.33, 9.1, 9.9)

    # scala: sale verso ovest lungo il lato nord, gira e sbocca sul terrazzo
    X0, X1 = E1 - 1.32, E1
    scalini("d", 5.4, 11.4, 2.55, 5.4, X0 + 0.2, X1, 15, 0.6)
    box(BD, X0 + 0.2, X1, 0.6, 5.4, 11.4, 13.0)
    scalini("d", 13.0, 17.4, 5.4, 7.65, X0 + 0.2, X1, 12, 0.6)
    box(BD, X0 + 0.2, X1, 0.6, 7.65, 17.4, F2 + 1.4)
    solo_urto(lambda: (box(BD, X0 + 0.2, X1, 0.6, 5.4, 11.4, 13.0), box(BD, X0 + 0.2, X1, 0.6, 7.65, 17.4, F2 + 1.4)))
    scalini("x", E1, varco[0], 7.65, ZD - 0.6, F2, F2 + 1.4, 8, 3.0)
    box(BD, varco[0], varco[1], 3.0, ZD - 0.6, F2, F2 + 1.4)
    solo_urto(lambda: box(BD, varco[0], varco[1], 3.0, ZD - 0.6, F2, F2 + 1.4))
    sol(True)
    wedge(BD, X0, X0 + 0.2, [(5.0, 0.0), (5.0, 3.45), (8.4, 4.85), (11.4, 6.25), (13.0, 6.3), (17.2, 8.5), (F2 + 1.6, 8.58), (F2 + 1.6, 0.0)])
    alto = [(X0, 2.0), (X0, 8.58), (E1 - 0.5, 8.68), (varco[0] - 0.9, 9.7), (varco[1] + 0.2, 9.74), (varco[1] + 0.2, 2.0)]
    prism(BD, alto, F2 + 1.4, F2 + 1.6)
    box(BD, varco[1], varco[1] + 0.2, 3.0, 9.74, F2, F2 + 1.4)
    sol(False)
    for (da, za), (db, zb) in zip([(5.0, 3.45), (8.4, 4.85), (11.4, 6.25), (13.0, 6.3), (17.2, 8.5)], [(8.4, 4.85), (11.4, 6.25), (13.0, 6.3), (17.2, 8.5), (F2 + 1.62, 8.58)]):
        wedge(B, X0 - 0.03, X0 + 0.23, [(da, za - 0.02), (da, za + 0.05), (db, zb + 0.05), (db, zb - 0.02)])        # copertina bianca
    for (xa, za), (xb, zb) in zip(alto[1:], alto[2:5]):
        prism(B, [(xa, za - 0.02), (xb, zb - 0.02), (xb, zb + 0.05), (xa, za + 0.05)], F2 + 1.37, F2 + 1.63)


def casotto(sol):
    piano()
    box(B, G1 + 0.25, G2 - 0.25, -TERRA, ZK - 0.32, H1 + 0.25, H2 - 0.25)
    solo_urto(lambda: box(B, G1, G2, -TERRA, ZK, H1, H2))
    kit.frame[:] = [-PX, PD - H2, 1.0, 0.0, 0.0, -1.0]
    v = (8.62, 9.10, 2.30, 2.95)
    parete(B, G1, G2, -TERRA, ZK - 0.05, [v], sp=0.27)
    box(BU, *v, -0.27, -0.2)
    risalita(G1 + 0.02, G2 - 0.02, -TERRA + 1.0, 0.5, 51)
    h = lato((G1, H1), (G1, H2))
    v = (7.1 - (H1 + H2) / 2, 8.1 - (H1 + H2) / 2, 0.12, 2.85)
    parete(B, -h, h, -TERRA, ZK - 0.05, [v], sp=0.27)
    porta(*v, d=-0.15)
    h = lato((G2, H2), (G2, H1))
    parete(B, -h, h, -TERRA, ZK - 0.05, [], sp=0.27)
    h = lato((G2, H1), (G1, H1))
    v = (0.2, 0.9, 1.7, 2.8)
    parete(B, -h, h, -TERRA, ZK - 0.05, [v], sp=0.27)
    persiana(*v)
    piano()
    giro(BD, [(G1, H1), (G2, H1), (G2, H2), (G1, H2)], [(0.03, ZK - 0.06), (0.03, ZK), (-0.27, ZK), (-0.27, ZK - 0.3), (-0.1, ZK - 0.3), (-0.1, ZK - 0.06)])
    box(CT, G1 + 0.2, G2 - 0.2, ZK - 0.33, ZK - 0.28, H1 + 0.2, H2 - 0.2)


def cortile(sol):
    piano()
    sol(True)
    box(FA, -9.2, 8.75, -TERRA, 0.0, -0.1, 8.0)                                     # lastricato
    box(BD, -9.6, -9.2, -TERRA, 2.5, 0.0, F1)                                       # muro di contenimento a nord
    box(B, 8.75, 9.05, -TERRA, 0.95, 0.42, H1)                                      # parapetto a sud, verso il mare aperto
    box(B, L + 0.3, L + 2.3, -TERRA, -0.55, -D + 1.4, H1)                           # banchina bianca lungo il lato sud
    sol(False)
    box(BD, -9.65, -9.15, 2.5, 2.57, 0.0, F1)
    box(BD, 8.71, 9.09, 0.95, 1.02, 0.42, H1)
    box(CO, -6.3, -4.75, 0.0, 0.10, 0.0, 0.55)                                      # soglia della porta
    box(FA, 0.7, 1.9, 0.0, 0.42, 7.0, 7.6)                                          # panca di pietra contro il deposito
    # a est, verso il mare: recinto basso che si vede dall'alto
    for x0, x1, d0, d1 in ((-1.4, 2.6, -D - 3.3, -D - 3.0), (-1.4, -1.1, -D - 3.0, -D - 0.4), (2.3, 2.6, -D - 3.0, -D - 0.4)):
        sol(True)
        box(BD, x0, x1, -TERRA - 0.2, -0.3, d0, d1)
        sol(False)


# ---- la punta: roccia bianca, macchia, sterrato -----------------------------------
XS = (-27.0, -20.0, -13.6, -6.0, -0.9, 1.6, 4.0, 7.5, 10.5, 12.3)
DS = (-22.0, -14.0, -6.0, 0.0, 6.0, 9.0, 11.0, 14.5, 18.5, 21.5, 28.0, 35.0)
HH = (                                                     # quote sul piano del gioco (0) ai nodi XS x DS, dalle foto da nord, ovest e sud
    (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    (0, 0, 0.3, 0.9, 1.6, 2.2, 2.6, 3.2, 3.6, 3.4, 1.4, 0),
    (0, 0, 0.9, 1.9, 3.3, 4.2, 4.7, 5.7, 6.4, 6.4, 3.2, 0),
    (0, 0, 0.6, 1.3, 3.3, 4.4, 5.0, 6.0, 6.6, 6.5, 3.4, 0),
    (0, 0, 0, 0.6, 2.4, 4.7, 5.2, 6.1, 6.5, 6.3, 3.0, 0),
    (0, 0, 0, 0, 0.8, 2.9, 3.7, 4.8, 5.1, 4.6, 1.8, 0),
    (0, 0, 0, 0, 0.8, 1.25, 1.75, 2.3, 2.8, 2.5, 0.9, 0),
    (0, 0, 0, 0, 0.6, 1.3, 1.5, 1.0, 0.6, 0.2, 0, 0),
    (0, 0, 0, 0, 0.3, 0.8, 1.0, 0.5, 0.1, 0, 0, 0),
    (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
)


def quota(x, d):
    """altezza della roccia (sul piano del gioco) in un punto della pianta: interpolazione morbida fra i nodi."""
    if not (XS[0] < x < XS[-1] and DS[0] < d < DS[-1]):
        return 0.0
    i = max(k for k in range(len(XS) - 1) if XS[k] <= x)
    j = max(k for k in range(len(DS) - 1) if DS[k] <= d)
    u, w = (x - XS[i]) / (XS[i + 1] - XS[i]), (d - DS[j]) / (DS[j + 1] - DS[j])
    a = HH[i][j] * (1 - u) + HH[i + 1][j] * u
    b = HH[i][j + 1] * (1 - u) + HH[i + 1][j + 1] * u
    g = math.atan2(d - 6.5, x + 7.3)                       # contorno tondo e irregolare: niente spigoli della griglia
    e = (abs(x + 7.3) / 19.6) ** 2.6 + (abs(d - 6.5) / 28.4) ** 2.6 + 0.07 * math.sin(3 * g + 1) + 0.05 * math.sin(7 * g)
    e = max(0.0, min(1.0, (1.0 - e) / 0.5))
    return (a * (1 - w) + b * w) * e * e * (3 - 2 * e)


PISTA = [(5.0, 7.0), (5.0, 9.6), (6.6, 13.4), (9.6, 18.0), (13.0, 19.6), (17.0, 19.0)]       # lo sterrato, dal cortile al piazzale


def dalla_pista(x, d):
    m = 99.0
    for (a, b), (c, e) in zip(PISTA, PISTA[1:]):
        t = max(0.0, min(1.0, ((x - a) * (c - a) + (d - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2)))
        m = min(m, math.hypot(x - a - t * (c - a), d - b - t * (e - b)))
    return m


def occupato(x, d, r):
    """dentro un edificio, il cortile, la scala o lo sterrato (più r metri)?"""
    for a, b, c, e in ((-L, L, -D, AR), (E1 - 1.4, E2, F1, F2 + 1.6), (E1 - 1.4, E1, 5.0, F2), (G1, G2, H1, H2), (-9.6, 9.0, 0.0, 8.0), (L, L + 2.4, -D + 1.4, H1),
                       (-1.4, 2.6, -D - 3.3, -D)):
        if a - r < x < b + r and c - r < d < e + r:
            return True
    return dalla_pista(x, d) < 1.7 + r or math.hypot(x - PX, d - PD) < 10.5 + r or math.hypot(x - 9.4, d - 20.5) < 3.2 + r


def sasso(rng, x, d, z, r, mat=SA, n=13, k=None):
    """blocco di calcare a facce piane: l'involucro di pochi punti a caso su un ellissoide schiacciato. k = mezze misure (x, d, z)."""
    from mathutils import Vector
    ax, ad, az = k or (r * rng.uniform(0.75, 1.3), r * rng.uniform(0.75, 1.3), r * rng.uniform(0.45, 0.85))
    bm = bmesh.new()
    for i in range(n):
        h = 1 - 1.5 * (i + 0.5) / n
        a, q = 2.4 * i + rng.uniform(-0.5, 0.5), math.sqrt(1 - h * h) * rng.uniform(0.82, 1.12)
        bm.verts.new(Vector(kit.P(x + ax * q * math.cos(a), z + az * h * rng.uniform(0.85, 1.1), d + ad * q * math.sin(a))))
    fuori = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({v for v in fuori["geom_interior"] + fuori["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
    bm.verts.index_update()
    kit.add(mat, [tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
    bm.free()


def cespuglio(rng, x, d, z, r):
    """macchia bassa: tre ciuffi tondeggianti uno dentro l'altro."""
    for q, o in ((1.0, 0.0), (0.72, 0.65), (0.6, -0.6)):
        g = rng.uniform(0, 6.28)
        sasso(rng, x + o * r * math.cos(g), d + o * r * math.sin(g), z, r * q, MA, 22, (r * q, r * q * rng.uniform(0.8, 1.1), r * q * rng.uniform(0.5, 0.75)))


def punta():
    piano()
    rng = random.Random(1867)
    passo = 1.45
    nx, nd = round((XS[-1] - XS[0]) / passo), round((DS[-1] - DS[0]) / passo)
    v, q = [], {}
    for i in range(nx + 1):
        for j in range(nd + 1):
            x, d = XS[0] + (XS[-1] - XS[0]) * i / nx, DS[0] + (DS[-1] - DS[0]) * j / nd
            h = quota(x, d)
            if h > 0.05 and dalla_pista(x, d) > 1.8:
                h += rng.uniform(-0.22, 0.26) * min(1.0, h)
            if -9.4 < x < 9.2 and -0.6 < d < 7.9:                                  # sotto il lastricato
                h = min(h, 0.5)
            if -L < x < L and -D < d < 0:
                h = min(h, 0.3)
            if math.hypot(x - 9.4, d - 20.5) < 3.6:                                 # qui la missione dell'Apetta la fa comparire: in piano
                h = 0.0
            q[i, j] = h if h > 0.05 else -0.25
            v.append(kit.P(x, q[i, j] - TERRA, d))
    f = []
    for i in range(nx):
        for j in range(nd):
            if max(q[i, j], q[i + 1, j], q[i + 1, j + 1], q[i, j + 1]) > 0:
                a = i * (nd + 1) + j
                f.append([a, a + nd + 1, a + nd + 2, a + 1])
    chiusa(TR, v, f, min(p[2] for p in v) - 0.3)
    solo_urto(lambda: kit.add(TR, v, f))

    def sopra(x, d):                                                                # quota della rete vera, non della formula
        a, b = (x - XS[0]) / (XS[-1] - XS[0]) * nx, (d - DS[0]) / (DS[-1] - DS[0]) * nd
        if not (0 <= a < nx and 0 <= b < nd):
            return 0.0
        i, j = int(a), int(b)
        u, w = a - i, b - j                                                         # stessa diagonale con cui chiusa() divide i quadrati
        z, o = q[i, j], q[i + 1, j + 1]
        return max(0.0, z + (q[i + 1, j] - z) * u + (o - q[i + 1, j]) * w if u >= w else z + (o - q[i, j + 1]) * u + (q[i, j + 1] - z) * w)

    # sterrato: nastro morbido posato sulla roccia, dal cortile al piazzale
    linea = scultura.curva(PISTA, 7)
    v, m = [], 7
    for k, (x, d) in enumerate(linea):
        (xa, da), (xb, db) = linea[max(0, k - 1)], linea[min(len(linea) - 1, k + 1)]
        ln = math.hypot(xb - xa, db - da)
        largo = 1.55 + 0.18 * math.sin(1.7 * k) + rng.uniform(-0.08, 0.08)
        for w in range(m):
            t = (2 * w / (m - 1) - 1) * largo
            px, pd = x - (db - da) / ln * t, d + (xb - xa) / ln * t
            v.append(kit.P(px, sopra(px, pd) - TERRA + (0.16 if 0 < w < m - 1 else -0.02), pd))
    chiusa(RI, v, [[k * m + w, k * m + w + 1, (k + 1) * m + w + 1, (k + 1) * m + w] for k in range(len(linea) - 1) for w in range(m - 1)], -TERRA - 0.4)

    # sterrato e piazzale, a filo del piano del gioco
    n, vs = 26, []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = rng.uniform(0.9, 1.08)
        vs.append((PX + 0.5 + 9.6 * r * math.cos(a), PD + 2.0 + 8.0 * r * math.sin(a)))
    scultura.lastra(RI, vs, -TERRA - 0.2, -TERRA + 0.03)

    # muretto a secco davanti al deposito (dalle foto da ovest): due corsi di pietre
    for corso in range(2):
        x = -9.6 + 0.2 * corso
        while x < 3.6 - 0.4 * corso:
            largo = rng.uniform(0.22, 0.42)
            x += largo
            sasso(rng, x, 23.0 + rng.uniform(-0.05, 0.05), quota(x, 23.0) - TERRA + 0.12 + 0.27 * corso, 0, FA, 11, (largo * 1.12, 0.26, 0.20))
            x += largo

    # massi, scogli verso il mare, cespugli bassi di macchia
    fatti = []

    def libero(x, d, r):
        if occupato(x, d, r * 0.7) or any(math.hypot(x - a, d - b) < (r + c) * 0.62 for a, b, c in fatti):
            return False
        fatti.append((x, d, r))
        return True

    quanti = 0
    while quanti < 120:
        x, d, r = rng.uniform(-25, 12), rng.uniform(-13, 33), rng.choice((0.35, 0.45, 0.6, 0.8, 1.05))
        if quota(x, d) > 0.25 and libero(x, d, r):
            sasso(rng, x, d, min(quota(x + a * r, d + b * r) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) - TERRA + 0.12 * r, r)
            quanti += 1
    for quanti, grande in ((12, 1.0), (34, 0.62), (40, 0.36)):                      # scogli bianchi a sud-est, dietro il casotto: prima i grandi
        fatte, prove = 0, 0
        while fatte < quanti and prove < 900:
            prove += 1
            a, k = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * (1.05 if grande < 0.9 else 0.7)
            x, d = 17.2 + 7.4 * k * math.cos(a), -6.0 + 7.0 * k * math.sin(a)
            r = grande * rng.uniform(1.3, 1.9)
            if d < 1.2 and libero(x, d, r * 0.8):
                sasso(rng, x, d, -TERRA + 0.9 * (1 - k * k), r)
                fatte += 1
    quanti = 0
    while quanti < 44:
        x, d, r = rng.uniform(-26, 24), rng.uniform(-15, 34), rng.uniform(0.45, 1.0)
        if libero(x, d, r):
            z = quota(x, d) - TERRA
            cespuglio(rng, x, d, z, r)
            quanti += 1

    # staccionata di pali di castagno fra il piazzale e la scogliera
    linea = [(12.6, 3.0), (15.0, 2.6), (17.4, 2.4), (19.8, 2.6), (22.2, 3.2), (24.4, 4.4), (26.2, 6.2)]
    for k, (x, d) in enumerate(linea):
        tube(PA, (x, -TERRA - 0.3, d), (x, -TERRA + 1.12, d), 0.075, seg=6)
        if k:
            a, b = linea[k - 1]
            for z in (0.55, 1.02):
                tube(PA, (a, -TERRA + z, b), (x, -TERRA + z, d), 0.055, seg=6)
            solo_urto(lambda: tube(PA, (a, -TERRA + 0.55, b), (x, -TERRA + 0.55, d), 0.5, seg=4))


def chiusa(mat, v, facce, fondo):
    """superficie aperta chiusa sotto con un fondo piatto, così le normali restano giuste. I quadrati sono divisi in triangoli:
    una faccia non piana ha il centro sotto la propria piega e togli_nascoste la scambia per nascosta (buchi nel terreno)."""
    facce = [t for f in facce for t in ([f[:3], [f[0], f[2], f[3]]] if len(f) == 4 else [f])]
    usati = sorted({i for f in facce for i in f})
    n = {i: k for k, i in enumerate(usati)}
    vv = [v[i] for i in usati]
    m = len(vv)
    vv += [(x, y, fondo) for x, y, _ in vv]
    su = [[n[i] for i in f] for f in facce]
    lati = {}
    for f in su:
        for a, b in zip(f, f[1:] + f[:1]):
            lati[a, b] = True
    bordo = [(a, b) for a, b in lati if (b, a) not in lati]
    kit.add(mat, vv, su + [[i + m for i in f[::-1]] for f in su] + [[b, a, a + m, b + m] for a, b in bordo])


def terreno():
    """calcare bianco che affiora fra erba secca e terra bruna: 256 px, senza giunte."""
    n = 256
    rng = np.random.default_rng(1867)
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2

    def nuvole(k):
        a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-f * k)).real
        return (a - a.mean()) / a.std()
    sasso_ = nuvole(900) + 0.45 * nuvole(120)
    erba = nuvole(2500)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[TR])
    t = np.where((erba > 0.7)[..., None], np.array((0.53, 0.51, 0.33)), t)
    t = np.where((erba < -0.8)[..., None], np.array((0.60, 0.51, 0.38)), t)
    t *= (1 + 0.05 * nuvole(60) + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    bordo = (sasso_ > 0.95) & (np.roll(sasso_, 3, 0) <= 0.95)
    t = np.where((sasso_ > 0.95)[..., None], np.array((0.74, 0.71, 0.63)) * (1 + 0.05 * nuvole(20))[..., None], t)
    t[bordo] *= 0.82
    if TR in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[TR])
    img = bpy.data.images.new(TR, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "punta_palascia_terreno.png")
    img.file_format = "PNG"
    img.save()
    return img


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    diretto = kit.add
    kit.add = lambda mat, v, f: diretto(mat, [(x, y, z + TERRA) for x, y, z in v], f)
    sol(False)
    edificio()
    torre()
    deposito(sol)
    casotto(sol)
    cortile(sol)
    punta()
    kit.add = diretto
    ob = kit.build(ID)
    if "bozza" not in sys.argv:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture(ID + "_", 1867, {
        B: ("rumore", 256, 0.010, 0.001), BD: ("rumore", 256, 0.022, 0.002), CO: ("rumore", 128, 0.05, 0.010), SC: ("rumore", 128, 0.05, 0.006),
        CT: ("conci", 128, 12, 6, 0.06, 0.88, 0.10), PS: ("rumore", 64, 0.05, 0.0), BU: ("rumore", 64, 0.05, 0.0), PO: ("rumore", 64, 0.06, 0.0),
        FU: ("rumore", 256, 0.016, 0.002), GI: ("rumore", 64, 0.08, 0.0), FE: ("rumore", 64, 0.06, 0.0), LE: ("rumore", 64, 0.03, 0.0),
        FA: ("conci", 256, 8, 5, 0.05, 0.86, 0.10), SA: ("rumore", 128, 0.05, 0.03), MA: ("rumore", 64, 0.16, 0.20), PA: ("rumore", 64, 0.10, 0.02),
        RI: ("rumore", 128, 0.03, 0.03)})
    img[TR] = terreno()
    scultura.vesti(ob, img)
    ob["lod1_min"], ob["lod1_fermi"] = 0.30, ",".join((PS, BU))                    # da lontano le persiane restano intere
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for o in bpy.data.collections['Collider'].objects for p in o.data.polygons)}")
    kit.save()


main()
