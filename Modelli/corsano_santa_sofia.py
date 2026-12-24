"""
Chiesa di Santa Sofia a Corsano, la chiesa madre (1934-1939): facciata romanica di pietra dorata coi due torrini, frontone con gli archetti e la
loggetta a gradoni, rosone a dodici petali, portale strombato, navate laterali coi contrafforti rampanti, transetto alto e tetto a croce di lamiera.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/corsano_santa_sofia.blend --python Modelli/corsano_santa_sofia.py [-- bozza]
    blender -b Modelli/corsano_santa_sofia.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto risolte insieme, scala da ortofoto e Carta Tecnica (Tools/sorgenti/corsano_santa_sofia/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), d sporgenza verso chi guarda (0 = muro del frontone), z dalla strada.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import riquadro, solo_urto, spec  # noqa: E402
from galatone_crocifisso import X, prisma  # noqa: E402
from kit import box, cyl, tube  # noqa: E402
from nardo_teatro import GH, lontana, rett  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, lastra, sagoma, solido, su_faccia  # noqa: E402

ID = "corsano_santa_sofia"
P_ = "coso_"
PI, PL, MO, AR, IN, TO, BA, TT, LM, LS, LE, VE, AZ, FE, BU = (P_ + n for n in (
    "pietra", "pietra_liscia", "modanature", "archetti", "zoccolo", "toro", "basolato", "cotto", "lamiera", "lastrico", "portone", "vetro", "vetro_chiaro", "ferro", "buio"))
kit.COLORS.update({
    PI: (0.825, 0.700, 0.505), PL: (0.820, 0.705, 0.520), MO: (0.840, 0.725, 0.545), AR: (0.830, 0.715, 0.535), IN: (0.790, 0.635, 0.515), TO: (0.830, 0.790, 0.720), BA: (0.620, 0.580, 0.500), TT: (0.690, 0.520, 0.390),
    LM: (0.500, 0.545, 0.535), LS: (0.690, 0.650, 0.560), LE: (0.235, 0.135, 0.085), VE: (0.085, 0.115, 0.120), AZ: (0.360, 0.540, 0.700), FE: (0.110, 0.115, 0.125), BU: (0.055, 0.050, 0.045)})
kit.TILE.update({PI: 4.0, PL: 3.0, MO: 3.0, AR: 3.0, IN: 3.0, TO: 2.0, BA: 3.0, TT: 3.0, LM: 1.6, LS: 3.0, LE: 1.0, VE: 1.0, AZ: 1.0, FE: 1.0, BU: 1.0})

A0, A1, A2 = 9.45, 8.60, 7.79                              # filo dei fianchi, spigoli della lesena d'angolo
B1, B2 = 4.44, 3.59                                        # torrini
DP, DN, DT, DM = 0.29, 0.08, 0.45, -0.10                   # sporgenze: lesena d'angolo, spigolo, torrino, muro delle navatelle
ZA, ZT, ZG = 11.54, 18.10, 20.35                           # cornice bassa, torrini, colmo del frontone
SG = 0.60                                                  # pendenza del frontone
A, B_ = (-A0, -8.0), (A0, -8.0)                            # il punto del luogo sta 8 m dietro la facciata
FONDO = -0.05
FA = -13.15                                                # fine delle navatelle
CONTRAFFORTI = ((-1.15, -2.10), (-5.10, -6.15), (-9.10, -10.20))
XC = 4.45                                                  # muro alto della navata
DTR, DFI = -13.5, -31.7                                    # inizio del transetto, retro
XT0, XT1, XT = 8.85, 9.12, 9.0                             # transetto: spigolo rientrante, lesene, muro
ZH = 17.75                                                 # cornice alta
LESENE_T = ((-14.4, -15.5), (-22.2, -23.3))


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def tondo(xc, z0, zs, r, n=12):
    """vano con l'arco a tutto sesto: antiorario, dal basso a sinistra."""
    return [(xc - r, z0), (xc + r, z0)] + [(xc + r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def cerchio(z, r, n=48):
    return [(r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def fianco(s, x, d0, d1):
    """piano di lavoro sul fianco x = costante fra le sporgenze d0 (davanti) e d1 (dietro). Rende la posizione per una d, mezza lunghezza e piano di prima."""
    w, base = su_faccia((x, d0), (x, d1), s)
    return (lambda d: s * (d0 - d - w)), w, base


def archetti(x0, x1, n, cima, alto, d, sp=0.085, stretto=0.70):
    """archetti pensili su mensoline, a doppia ghiera; cima = quota (numero o funzione di x) a cui si attaccano sotto la cornice."""
    f = cima if callable(cima) else (lambda x: cima)
    h = (x1 - x0) / (2 * n)
    r = h * stretto
    for i in range(n):
        a, c, b = x0 + 2 * h * i, x0 + h * (2 * i + 1), x0 + 2 * h * (i + 1)
        za, zb = f(a) - alto, f(b) - alto
        zs = min(f(a), f(b)) - r - 0.045
        e = 0.3 * (h - r)
        giro = [(c + r * math.cos(math.pi * k / 6), zs + r * math.sin(math.pi * k / 6)) for k in range(7)]
        prisma(AR, [(b, f(b)), (a, f(a)), (a, za), (a + e, za), (c - r, za + 0.05)] + giro[::-1] + [(c + r, zb + 0.05), (b - e, zb), (b, zb)], d - 0.03, d + sp)
        arco(AR, c, zs, r + 0.01, r + 0.01, 0.30 * r, d - 0.03, d + 0.55 * sp, 6)
    m = 0.72 * alto
    lontana(AR, [(x0, f(x0) - m), (x1, f(x1) - m), (x1, f(x1)), (x0, f(x0))], d, d + sp, False)


def dentelli(x0, x1, cima, d, passo=0.165, alto=0.10, sp=0.09):
    f = cima if callable(cima) else (lambda x: cima)
    n = max(1, round((x1 - x0) / passo))
    for i in range(n):
        c = x0 + (x1 - x0) * (i + 0.5) / n
        a, b = c - 0.045, c + 0.045
        prisma(AR, [(a, f(a) - alto), (b, f(b) - alto), (b, f(b)), (a, f(a))], d - 0.02, d + sp)


BASSA = [(0.0, -0.52), (0.09, -0.50), (0.09, -0.44), (0.11, -0.42), (0.11, -0.31), (0.23, -0.29), (0.25, -0.21), (0.34, -0.16), (0.37, -0.12), (0.37, 0.0)]


def cornice_bassa(pl, z, dietro=-0.35):
    corsa(MO, pl, [(o, z + h) for o, h in BASSA] + [(dietro, z + 0.05)], dietro)


def lati(pl, z, passo_a=0.40, denti=True, alto=0.47, su=-0.50, lungo=0.55):
    """archetti (e dentelli) su tutte le facce della pianta pl larghe almeno `lungo`."""
    for p, q in zip(pl, pl[1:]):
        if math.dist(p, q) < lungo:
            continue
        w, base = su_faccia(p, q)
        archetti(-w, w, max(2, round(2 * w / passo_a)), z + su, alto, 0.0)
        if denti:
            dentelli(-w, w, z - 0.31, 0.11)
        kit.frame[:] = base


def tronco_x(mat, xa, xb, za, zb, h, d0, d1):
    """copertina in pendenza lungo x: spessa h, da (xa, za) a (xb, zb) (quote di sopra)."""
    prisma(mat, [(xa, za - h), (xb, zb - h), (xb, zb), (xa, za)], d0, d1)


# ---- facciata: corpo di mezzo ------------------------------------------------------------------------------------------------
LOGGIA = [(0.66 * k, 18.62 - 0.44 * abs(k)) for k in range(-4, 5)]
SOGLIA = lambda x: 17.42 - 0.674 * abs(x)


def frontone(lontano=False):
    giro = [(-3.65, FONDO), (3.65, FONDO), (3.65, ZG - 0.35 - SG * 3.65), (0.0, ZG - 0.35), (-3.65, ZG - 0.35 - SG * 3.65)]
    fori = [(tondo(0.0, 0.40, 6.30, 1.95, 20), None), (cerchio(12.46, 1.95), None)]
    for x, zt in LOGGIA:
        fori.append((tondo(x, SOGLIA(abs(x) + 0.18) - 0.01, zt - 0.18, 0.18, 8), None))
    solido(PI, giro, fori, -0.95, 0.0)
    lat = lambda x: ZG - SG * abs(x)
    # cornice del frontone
    sagoma(MO, [(-3.66, lat(3.66)), (0.0, ZG), (3.66, lat(3.66))],
           [(-0.62, 0.0), (-0.60, 0.07), (-0.54, 0.07), (-0.50, 0.11), (-0.42, 0.11), (-0.38, 0.17), (-0.30, 0.19), (-0.20, 0.27), (-0.16, 0.35), (0.0, 0.35)], 0.0, -1.05)
    for s in (-1, 1):
        x0, x1 = X(s, 0.23, 3.52)
        archetti(x0, x1, 7, lambda x: lat(x) - 0.70, 0.62, 0.0, 0.09, 0.72)
    archetti(-0.235, 0.235, 1, ZG - 0.86, 0.62, 0.0, 0.09, 0.72)
    prisma(BU, [(-3.0, 15.5), (3.0, 15.5), (3.0, 17.0), (0.0, 18.8), (-3.0, 17.0)], -0.66, -0.60)   # buio dietro la loggetta
    # loggetta: soglia in pendenza, capitelli e pilastrini
    sagoma(MO, [(-3.12, SOGLIA(3.12)), (0.0, 17.42), (3.12, SOGLIA(3.12))], [(-0.13, 0.0), (-0.10, 0.07), (-0.04, 0.12), (0.0, 0.14), (0.05, 0.03)], 0.0, -0.94)
    for k in range(5):
        z = 18.62 - 0.44 * (k + 1) - 0.18
        for s in (-1, 1):
            xa, xb = X(s, 0.66 * k + 0.17, 0.66 * (k + 1) - 0.17 if k < 4 else 3.10)
            box(MO, xa - 0.03, xb + 0.03, z + 0.05, z + 0.11, -0.5, 0.055)
            box(MO, xa - 0.015, xb + 0.015, z - 0.02, z + 0.05, -0.5, 0.03)
    for s in (-1, 1):
        box(FE, *X(s, 3.12, 3.145), 15.32, 16.24, -0.02, 0.03)
    rosone()
    portale()


def rosone():
    z, n = 12.46, 48
    r0, r1 = 1.04, 2.03
    t = lambda r: (r - r0) / (r1 - r0)
    anello(MO, cerchio(z, r0), cerchio(z, r1), [(t(r), d) for r, d in (
        (1.04, -0.75), (1.04, -0.54), (1.08, -0.49), (1.13, -0.50), (1.20, -0.53), (1.23, -0.38), (1.27, -0.34), (1.35, -0.36), (1.42, -0.39), (1.45, -0.24), (1.49, -0.20), (1.57, -0.21), (1.64, -0.24), (1.67, -0.10), (1.71, -0.06), (1.77, -0.08), (1.82, -0.10), (1.85, 0.03), (1.89, 0.10), (1.97, 0.11), (2.03, 0.05), (2.03, -0.03))])
    prisma(AZ, cerchio(z, 1.06, 24), -0.72, -0.66)
    prisma(BU, cerchio(z, 1.3, 16), -1.2, -1.1)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        c, s = math.cos(a), math.sin(a)
        g = lambda r, o: (r * c - o * s, z + r * s + o * c)
        petalo = [(0.24, 0.0), (0.45, 0.095), (0.70, 0.17), (0.84, 0.185), (0.95, 0.13), (1.0, 0.0)]
        prisma(VE, [g(r, o) for r, o in petalo] + [g(r, -o) for r, o in petalo[1:-1][::-1]], -0.67, -0.640)
        b = 2 * math.pi * k / 12
        tube(MO, (0.20 * math.cos(b), z + 0.20 * math.sin(b), -0.635), (1.04 * math.cos(b), z + 1.04 * math.sin(b), -0.635), 0.018, seg=5)
        q = [g(r, o) for r, o in petalo[2:]] + [g(r, -o) for r, o in petalo[2:-1][::-1]]
        for p0, p1 in zip(q, q[1:]):
            tube(MO, (*p0, -0.635), (*p1, -0.635), 0.013, seg=4)
    arco(MO, 0.0, z, 0.23, 0.23, 0.035, -0.67, -0.61, 16, 2 * math.pi)
    arco(MO, 0.0, z, 0.07, 0.07, 0.030, -0.67, -0.61, 12, 2 * math.pi)


def portale():
    zs, d = 6.30, -0.72
    r0, r1 = 1.22, 2.12
    t = lambda r: (r - r0) / (r1 - r0)
    # strombatura: tre ghiere che scendono come stipiti
    anello(MO, tondo(0, 0.42, zs, r0, 20), tondo(0, 0.42, zs, r1, 20), [(t(r), e) for r, e in (
        (1.22, -1.00), (1.22, d), (1.37, d), (1.38, -0.50), (1.42, -0.44), (1.48, -0.44), (1.51, -0.49), (1.55, -0.50), (1.59, -0.47), (1.60, -0.24), (1.64, -0.18), (1.72, -0.18), (1.75, -0.24), (1.83, -0.24), (1.85, 0.03), (1.89, 0.11), (1.98, 0.13), (2.07, 0.09), (2.12, 0.02), (2.12, -0.03))])
    prisma(PI, [(1.5 * math.cos(math.pi * k / 16), zs - 0.02 + 1.5 * math.sin(math.pi * k / 16)) for k in range(17)], -0.99, -0.80)
    # trabeazione che segue la strombatura, coi capitelli ai capi
    pl = [(-2.24, -0.02), (-2.24, 0.12), (-1.90, 0.12), (-1.26, -0.58), (1.26, -0.58), (1.90, 0.12), (2.24, 0.12), (2.24, -0.02)]
    corsa(MO, pl, [(0.0, 5.62), (0.03, 5.64), (0.03, 5.88), (0.06, 5.90), (0.06, 5.96), (0.09, 6.00), (0.12, 6.08), (0.17, 6.12), (0.17, 6.17), (0.20, 6.20), (0.20, 6.27), (0.0, 6.32)], -0.42)
    dentelli(-1.22, 1.22, 5.97, -0.55, 0.11, 0.06, 0.05)
    for s in (-1, 1):
        for x in (1.96, 2.07, 2.18):                       # foglie dei capitelli
            prisma(AR, [(s * x - 0.045, 5.66), (s * x + 0.045, 5.66), (s * x + 0.06, 5.84), (s * x, 5.90), (s * x - 0.06, 5.84)], 0.10, 0.185)
        box(MO, *X(s, 0.98, 1.24), 5.30, 5.63, -0.95, -0.74)   # mensole della porta
        box(MO, *X(s, 1.08, 1.24), 5.14, 5.32, -0.95, -0.74)
        # dadi rosa ai piedi degli stipiti
        lastra(IN, spec(s, [(1.24, -0.95), (1.24, -0.50), (1.52, 0.30), (2.30, 0.30), (2.30, -0.05)]), 0.0, 1.66)
        lastra(IN, spec(s, [(1.24, -0.95), (1.24, -0.45), (1.46, 0.42), (2.40, 0.42), (2.40, -0.05)]), FONDO, 1.22)
    porta()
    # gradini
    for k in range(5):
        z = 0.82 - 0.164 * k
        w, e = (1.44, 0.42) if k == 0 else (1.40 + 0.34 * k, 0.46 + 0.34 * k)
        c = 0.0 if k == 0 else 0.34 + 0.08 * k
        lastra(BA, [(-w, -1.0), (-w, e - c), (-w + 0.3 * c, e - 0.3 * c), (-w + c, e), (w - c, e), (w - 0.3 * c, e - 0.3 * c), (w, e - c), (w, -1.0)], FONDO, z)


def porta():
    """portone di legno intagliato: due battenti fra due fasce fisse, con l'architrave ad archetti."""
    d = -0.94
    box(LE, -1.25, 1.25, 0.80, 5.66, d - 0.08, d)
    for k in range(9):                                     # archetti in cima
        c = -1.08 + 0.27 * k
        arco(LE, c, 5.36, 0.115, 0.115, 0.035, d, d + 0.05, 6)
        box(LE, c - 0.115, c - 0.085, 5.16, 5.36, d, d + 0.05)
        box(LE, c + 0.085, c + 0.115, 5.16, 5.36, d, d + 0.05)
    for z, h, e in ((5.08, 0.08, 0.07), (4.62, 0.10, 0.09), (1.62, 0.06, 0.05)):
        box(LE, -1.22, 1.22, z, z + h, d, d + e)
    riquadro(LE, -1.10, 1.10, 4.74, 5.04, d, 0.05, 0.03)
    for s in (-1, 1):
        for k in range(7):
            riquadro(LE, *X(s, 0.88, 1.16), 1.74 + 0.41 * k, 2.10 + 0.41 * k, d, 0.05, 0.035)
        riquadro(LE, *X(s, 0.10, 0.76), 4.02, 4.52, d, 0.07, 0.04)
        for a in (0.12, 0.45):
            riquadro(LE, *X(s, a, a + 0.29), 1.78, 3.42, d, 0.05, 0.04)
        arco(LE, s * 0.43, 3.60, 0.25, 0.25, 0.07, d, d + 0.07, 10)
        box(LE, *X(s, 0.16, 0.70), 3.50, 3.60, d, d + 0.06)
        for a in (0.12, 0.45, 0.88):
            riquadro(LE, *X(s, a, a + 0.28), 0.94, 1.56, d, 0.05, 0.035)
            scultura.punte(LE, s * (a + 0.14), s * (a + 0.14) + 0.001, 1.25, d, 1, 0.07, 0.05)
        box(LE, *X(s, 0.80, 0.85), 0.84, 4.64, d, d + 0.05)
        box(LE, *X(s, 0.0, 0.05), 0.84, 4.64, d, d + 0.06)


# ---- torrini -------------------------------------------------------------------------------------------------------------------
def torrino(s):
    box(PL, *X(s, B2, B1), FONDO, ZT - 0.4, -2.05, DT)
    box(PL, *X(s, B1 - 0.1, 4.83), 9.0, ZT - 0.4, -2.05, -1.14)
    pl = spec(s, [(B2, -0.10), (B2, DT), (B1, DT), (B1, -1.14), (4.83, -1.14), (4.83, -2.05), (4.2, -2.05)])
    corsa(MO, pl, [(0.0, 17.50), (0.06, 17.52), (0.06, 17.60), (0.11, 17.62), (0.11, 17.68), (0.17, 17.72), (0.19, 17.81), (0.28, 17.90), (0.32, 17.94), (0.32, ZT), (-0.30, ZT + 0.05)], -0.30)
    lastra(LS, spec(s, [(B2 + 0.1, -1.9), (B2 + 0.1, DT - 0.1), (B1 - 0.1, DT - 0.1), (B1 - 0.1, -1.9)]), ZT - 0.2, ZT + 0.04)
    c = s * (B1 + B2) / 2
    archetti(c - 0.425, c + 0.425, 2, 17.52, 0.52, DT, 0.075, 0.66)
    giro = spec(s, [(B2, -0.02), (B2, DT), (B1, DT), (B1, -1.14)])
    for z in (16.55, 15.35):
        corsa(MO, giro, [(0.0, z - 0.07), (0.03, z - 0.05), (0.06, z), (0.06, z + 0.05), (0.0, z + 0.08)], -0.08)
    rombo = lambda r: [(c + r * math.cos(math.pi / 2 * k), 16.0 + 1.15 * r * math.sin(math.pi / 2 * k)) for k in range(4)]
    anello(AR, rombo(0.20), rombo(0.28), [(0, DT - 0.02), (0, DT + 0.05), (1, DT + 0.05), (1, DT - 0.02)])
    box(AR, c - 0.03, c + 0.03, 15.88, 16.12, DT - 0.01, DT + 0.05)
    box(AR, c - 0.11, c + 0.11, 15.97, 16.03, DT - 0.01, DT + 0.05)
    box(FE, c - 0.235, c + 0.235, 13.22, 14.14, DT - 0.02, DT + 0.035)   # piastra del tirante
    box(FE, c - 0.235, c + 0.235, 13.44, 13.46, DT, DT + 0.045)
    for a, b in ((0.22, 0.17), (0.22, -0.17)):
        tube(FE, (c - a, 13.68 - b, DT + 0.05), (c + a, 13.68 + b, DT + 0.05), 0.016, seg=4)
    dove, w, base = fianco(s, B1, DT, -1.14)               # fianco del torrino
    archetti(-w, w, 4, 17.52, 0.52, 0.0, 0.075, 0.66)
    kit.frame[:] = base
    dove, w, base = fianco(s, 4.83, -1.14, -2.05)          # specchio intagliato
    riquadro(AR, -0.24, 0.24, 15.85, 17.20, 0.0, 0.05, 0.05)
    for k in range(3):
        for l in (-1, 1):
            chiocciola(AR, l * 0.085, 16.12 + 0.40 * k, 0.085, 0.0, 0.035, l, 1.1, 0.34)
    kit.frame[:] = base


# ---- navatelle -------------------------------------------------------------------------------------------------------------------
RAMPA = lambda x: ZA + 0.06 + 0.53 * (A2 - 0.35 - abs(x))


def finestra(xc, z0, zs, r, dv, grata):
    """vetrata arretrata a sporgenza dv, con la grata: riquadri e, se grata = "croce", la croce di ferro intrecciata."""
    prisma(VE, tondo(xc, z0 - 0.02, zs, r + 0.02, 10), dv - 0.03, dv)
    e = dv + 0.045
    top = lambda x: zs + math.sqrt(max(0.0, r * r - (x - xc) ** 2))
    for k in range(1, 5):
        x = xc - r + 2 * r * k / 5
        if grata == "croce" and k in (2, 3):
            continue
        box(FE, x - 0.011, x + 0.011, z0, (zs if grata == "croce" else top(x)), e, e + 0.022)
    n = round((zs - z0) / 0.27)
    for k in range(1, n + 1):
        z = z0 + (zs - z0) * k / n
        box(FE, xc - r, xc + r, z - 0.011, z + 0.011, e, e + 0.022)
    if grata != "croce":
        return
    for x in (xc - 0.085, xc + 0.085):
        box(FE, x - 0.013, x + 0.013, z0 + 0.52, top(x) - 0.01, e, e + 0.035)
    for z in (zs - 0.26, zs - 0.09):
        box(FE, xc - r, xc + r, z - 0.013, z + 0.013, e, e + 0.035)
    z, a = z0 + 0.52, 0.17
    while z + a < zs + r - 0.05:
        for l in (-1, 1):
            tube(FE, (xc - l * 0.08, z, e + 0.02), (xc + l * 0.08, z + a, e + 0.02), 0.009, seg=3)
        z += a
    for l in (-1, 1):
        x = l * 0.16
        while x + l * a * 0.99 < r and x - l * a > -r and abs(x) + a <= r + 0.02:
            for q in (-1, 1):
                tube(FE, (xc + x, zs - 0.175 - q * 0.08, e + 0.02), (xc + x + l * a, zs - 0.175 + q * 0.08, e + 0.02), 0.009, seg=3)
            x += l * a
        arco(FE, xc + l * 0.05, zs, 0.40, 0.40, 0.022, e, e + 0.022, 5, math.pi)


def fronte_navatella(s):
    xw, zs = s * 6.15, 7.48
    giro = [(s * x, z) for x, z in ((4.30, FONDO), (7.95, FONDO), (7.95, RAMPA(7.95) - 0.3), (4.30, RAMPA(4.30) - 0.3))][::s]
    solido(PI, giro, [(tondo(xw, 5.10, zs, 0.80, 14), None)], -0.95, DM)
    # mostra della finestra: listello, cordone, davanzale su mensoline
    anello(MO, tondo(xw, 5.10, zs, 0.71, 14), tondo(xw, 5.10, zs, 0.98, 14), [(0, -0.60), (0, DM + 0.02), (0.30, DM + 0.04), (0.36, DM + 0.02), (1, DM + 0.02), (1, DM - 0.05)])
    p = [(xw - 0.92, 5.12, DM + 0.03)] + [(x, z, DM + 0.03) for x, z in tondo(xw, 5.1, zs, 0.92, 14)[2:][::-1]] + [(xw + 0.92, 5.12, DM + 0.03)]
    scultura.cordone(AR, p, 0.062, 0.34, 6, 0.40, 2)
    lontana(AR, tondo(xw, 5.1, zs, 0.97, 8), DM, DM + 0.055, False)
    lontana(VE, tondo(xw, 5.28, zs, 0.70, 8), DM, DM + 0.075, False)          # da lontano il buio della finestra sta sopra la cornice piatta
    box(MO, xw - 0.82, xw + 0.82, 5.02, 5.11, -0.6, DM + 0.16)
    box(MO, xw - 1.02, xw + 1.02, 4.86, 5.03, -0.6, DM + 0.10)
    for k in range(9):
        c = xw - 0.80 + 0.20 * k
        arco(AR, c, 4.80, 0.085, 0.085, 0.035, DM, DM + 0.075, 5)
    for l in (-1, 1):
        box(MO, xw + l * 0.92 - 0.09, xw + l * 0.92 + 0.09, 4.72, 4.87, -0.4, DM + 0.12)
    finestra(xw, 5.11, zs, 0.71, DM - 0.27, "croce")
    prisma(BU, tondo(xw, 5.0, zs, 0.9, 8), -1.05, -0.96)
    # lesena d'angolo e spigolo
    box(PL, *X(s, A2, A1), FONDO, ZA - 0.3, -0.95, DP)
    box(PL, *X(s, A1 - 0.1, A0), FONDO, ZA - 0.3, -0.95, DN)
    # cornice in salita, con dentelli e archetti
    linea = [(s * x, RAMPA(x)) for x in (7.70, B1 - 0.03)][::-s]
    sagoma(MO, linea, [(h, o) for o, h in BASSA] + [(0.05, -0.30)], DM, -0.5)
    x0, x1 = X(s, B1, A2)
    archetti(x0, x1, 9, lambda x: RAMPA(x) - 0.57, 0.47, DM)
    dentelli(x0, x1, lambda x: RAMPA(x) - 0.35, DM + 0.11)


def navatella(s):
    fronte_navatella(s)
    pl = spec(s, [(A2, DM - 0.05), (A2, DP), (A1, DP), (A1, DN), (A0, DN), (A0, FA), (A0 - 0.7, FA)])
    cornice_bassa(pl, ZA)
    # archetti e dentelli della lesena, dello spigolo e del fianco
    for a, b, d in ((A2, A1, DP), (A1, A0, DN)):
        archetti(*X(s, a, b), 2, ZA - 0.50, 0.47, d)
        dentelli(*X(s, a, b), ZA - 0.31, d + 0.11)
    g, w, base = fianco(s, A0, DN, FA)
    archetti(-w, w, 34, ZA - 0.50, 0.47, 0.0)
    dentelli(-w, w, ZA - 0.31, 0.11, 0.21)
    # muro del fianco: porta e due finestre
    fin = [g(-7.15), g(-11.05)]
    xp = g(-3.40)
    vani = [(tondo(x, 5.25, 7.92, 0.80, 12), None) for x in fin] + [(tondo(xp, 0.36, 4.10, 1.02, 14), None)]
    solido(PI, rett(-w, w, FONDO, ZA - 0.3), vani, -0.95, -0.02)
    box(PL, *sorted((g(DN), g(-0.75))), FONDO, ZA - 0.3, -0.5, 0.0)
    for x in fin:
        anello(MO, tondo(x, 5.32, 7.92, 0.56, 12), tondo(x, 5.25, 7.92, 0.80, 12), [(0, -0.9), (0, -0.72), (1, -0.03), (1, -0.9)])
        finestra(x, 5.32, 7.92, 0.56, -0.76, "")
        prisma(BU, tondo(x, 5.2, 7.92, 0.7, 8), -1.0, -0.94)
        box(MO, x - 0.86, x + 0.86, 5.17, 5.26, -0.3, 0.03)
    # porta laterale
    r0, r1, zs = 0.78, 1.20, 4.10
    anello(MO, tondo(xp, 0.36, zs, r0, 14), tondo(xp, 0.36, zs, r1, 14), [(0, -0.50), (0, -0.30), (0.25, -0.28), (0.30, -0.14), (0.52, -0.12), (0.56, 0.0), (0.62, 0.07), (0.92, 0.09), (1, 0.04), (1, -0.06)])
    prisma(PI, [(xp + 0.8 * math.cos(math.pi * k / 10), zs - 0.02 + 0.8 * math.sin(math.pi * k / 10)) for k in range(11)], -0.6, -0.40)
    box(MO, xp - 0.80, xp + 0.80, 3.86, 4.12, -0.6, -0.26)
    for l in (-1, 1):
        prisma(MO, [(xp + l * 0.79, 3.62), (xp + l * 0.66, 3.66), (xp + l * 0.58, 3.80), (xp + l * 0.56, 3.88), (xp + l * 0.79, 3.88)], -0.6, -0.30)
        lastra(IN, [(xp + l * 1.02 - 0.24, -0.4), (xp + l * 1.02 - 0.24, 0.15), (xp + l * 1.02 + 0.24, 0.15), (xp + l * 1.02 + 0.24, -0.4)], FONDO, 1.05)
    box(LE, xp - 0.80, xp + 0.80, 0.36, 3.90, -0.62, -0.52)
    for k in range(6):
        box(LE, xp - 0.76 + 0.256 * k, xp - 0.76 + 0.256 * k + 0.235, 0.38, 3.88, -0.53, -0.495)
    box(BA, xp - 0.82, xp + 0.82, FONDO, 0.36, -0.7, 0.10)
    box(BA, xp - 1.0, xp + 1.0, FONDO, 0.20, -0.1, 0.42)
    # pluviali: quello a Y e quello in fondo
    x = g(-5.30)
    for l, b in ((-1, g(-4.50)), (1, g(-6.15))):
        cyl(FE, b, 0.10, 10.20, 10.46, 0.09, 0.17, 8)
        tube(FE, (b, 10.22, 0.10), (b + (x - b) * 0.08, 9.98, 0.10), 0.055, seg=7)
        tube(FE, (b + (x - b) * 0.08, 9.98, 0.10), (x, 9.46, 0.10), 0.055, seg=7)
    for q, zt in ((x, 9.50), (g(-12.10), 10.40)):
        cyl(FE, q, 0.10, 1.66, zt, 0.065, None, 8)
        cyl(FE, q, 0.10, zt - 0.14, zt + 0.06, 0.075, 0.13, 8)
        tube(FE, (q, 1.68, 0.10), (q, 1.46, 0.30), 0.065, seg=7)
        cyl(FE, q, 0.30, 0.20, 1.48, 0.065, None, 8)
    if s > 0:                                              # lanterna
        q = g(-0.95)
        kit.lathe(FE, q, 0.22, 2.86, [(0.0, 0.05), (0.10, 0.12), (0.48, 0.15), (0.60, 0.05)], seg=6)
        box(FE, q - 0.02, q + 0.02, 3.36, 3.42, 0.0, 0.24)
    kit.frame[:] = base
    # tetto a una falda
    prisma(LS, [(s * 4.35, 12.50), (s * 4.35, 12.72), (s * 9.35, ZA - 0.10), (s * 9.35, ZA - 0.32)], FA + 0.05, -0.55)
    box(PI, *X(s, 4.4, A0 - 0.02), FONDO, ZA - 0.32, FA, FA + 0.4)
    prisma(PI, [(s * 4.35, FONDO), (s * 8.80, FONDO), (s * 8.80, ZA - 0.25), (s * 4.35, 12.4)], DTR - 0.1, FA + 0.01)
    # contrafforti
    for k, (d1, d0) in enumerate(CONTRAFFORTI):
        xi = 4.40
        prisma(PI, [(s * xi, 10.5), (s * 9.08, 10.5), (s * 9.08, 13.35), (s * xi, 15.42)], d0, d1)
        tronco_x(MO, s * xi, s * 9.19, 15.55, 13.44, 0.15, d0 - 0.08, d1 + 0.08)
        tronco_x(MO, s * xi, s * 9.30, 15.68, 13.52, 0.14, d0 - 0.16, d1 + 0.16)


def zoccoli():
    for s in (-1, 1):
        pl = spec(s, [(2.34, 0.0), (B2, 0.0), (B2, DT), (B1, DT), (B1, DM), (A2 + 0.02, DM)])
        corsa(IN, pl, [(0.20, FONDO), (0.20, 1.20), (0.10, 1.25), (0.10, 1.48)], -0.05)
        corsa(TO, pl, [(0.10, 1.47), (0.15, 1.49), (0.17, 1.53), (0.15, 1.58), (0.06, 1.61), (0.0, 1.65)], -0.05)
        lastra(IN, spec(s, [(A2 - 0.03, DM - 0.1), (A2 - 0.03, DP + 0.05), (A1 + 0.03, DP + 0.05), (A1 + 0.03, DN + 0.05), (A0 + 0.05, DN + 0.05), (A0 + 0.05, -0.75), (A0 - 0.3, -0.75)]), FONDO, 1.66)
        for a, b in ((-0.75, -2.15), (-4.63, FA)):
            q = spec(s, [(A0, a), (A0, b)])
            corsa(BA, q, [(0.20, FONDO), (0.20, 1.10), (0.10, 1.14), (0.10, 1.42), (0.14, 1.45), (0.12, 1.53), (0.0, 1.62)], -0.05)
        # marciapiede di pietra lungo il fianco
        lastra(BA, spec(s, [(2.6, -0.2), (2.6, 1.0), (A0 + 0.5, 1.0), (A0 + 0.9, 0.6), (A0 + 0.9, FA), (A0 - 0.2, FA)]), FONDO - 0.2, 0.14)


# ---- navata alta e transetto ---------------------------------------------------------------------------------------------------
ALTA = [(0.0, -0.55), (0.08, -0.53), (0.08, -0.45), (0.13, -0.43), (0.13, -0.33), (0.22, -0.28), (0.26, -0.20), (0.32, -0.14), (0.34, -0.10), (0.34, 0.0)]


def cornice_alta(pl, z=ZH, piu=0.0, dietro=-0.35):
    corsa(MO, pl, [(o + piu, z + h) for o, h in ALTA] + [(dietro, z + 0.04)], dietro)


def bifora(xc, z0, alto, r, d=0.0):
    """finestra a due luci dentro un arco: vetro giallo e azzurro nella chiesa vera, da fuori scuro."""
    zs = z0 + alto
    for l in (-1, 1):
        c = xc + l * (r + 0.09)
        prisma(VE, tondo(c, z0, zs, r, 8), d - 0.05, d + 0.012)
        arco(MO, c, zs, r + 0.09, r + 0.09, 0.09, d - 0.05, d + 0.07, 8)
        box(MO, c + l * r, c + l * (r + 0.09), z0, zs, d - 0.05, d + 0.07) if l > 0 else box(MO, c - r - 0.09, c - r, z0, zs, d - 0.05, d + 0.07)
        for k in range(1, 6):
            z = z0 + alto * k / 5.5
            box(FE, c - r, c + r, z - 0.01, z + 0.01, d, d + 0.025)
    box(MO, xc - 0.09, xc + 0.09, z0, zs, d - 0.05, d + 0.07)
    box(MO, xc - 2 * r - 0.25, xc + 2 * r + 0.25, z0 - 0.12, z0, d - 0.05, d + 0.10)


def navata():
    for s in (-1, 1):
        box(PI, *X(s, XC - 0.6, XC), 10.5, ZH - 0.05, DTR - 0.2, -2.0)
        pl = [(XC, -2.05)]
        for d1, d0 in CONTRAFFORTI[1:]:
            pl += [(XC, d1), (XC + 0.33, d1), (XC + 0.33, d0), (XC, d0)]
            box(PI, *X(s, XC - 0.1, XC + 0.33), 10.5, ZH, d0, d1)
            cornice_alta(spec(s, [(XC - 0.1, d1), (XC + 0.33, d1), (XC + 0.33, d0), (XC - 0.1, d0)]), ZH + 0.28, 0.03, -0.30)
        cornice_alta(spec(s, [(XC, -2.05), (XC, DTR)]))
        for a, b in ((-2.05, -5.10), (-6.15, -9.10), (-10.20, DTR)):
            g, w, base = fianco(s, XC, a, b)
            archetti(-w, w, round(2 * w / 0.43), ZH - 0.53, 0.50, 0.0)
            bifora(0.0, 13.9, 1.75, 0.27)
            kit.frame[:] = base


def transetto():
    mezzo = [(XC - 0.2, DTR), (XT0, DTR), (XT0, -14.4), (XT, -14.4), (XT, DFI)]
    pl = mezzo + [(-x, d) for x, d in mezzo[::-1]]
    cornice_alta(pl)
    lati(pl, ZH, 0.45, False, 0.50, -0.53)
    corsa(BA, pl, [(0.18, FONDO), (0.18, 1.10), (0.10, 1.14), (0.10, 1.45), (0.0, 1.60)], -0.05)
    for s in (-1, 1):
        box(PI, *X(s, XC - 0.3, XT0), FONDO, ZH - 0.05, DTR - 0.6, DTR)
        box(PL, *X(s, XT0 - 0.6, XT0), FONDO, ZH - 0.05, -14.5, DTR)
        g, w, base = fianco(s, XT, -14.4, DFI)
        xw, xq = g(-18.85), g(-21.45)
        solido(PI, rett(-w, w, FONDO, ZH - 0.05), [(tondo(xw, 11.30, 14.10, 0.90, 12), None), (rett(xq - 0.2, xq + 0.2, 12.9, 13.8), None)], -0.8, 0.0)
        anello(MO, tondo(xw, 11.40, 14.10, 0.55, 12), tondo(xw, 11.30, 14.10, 0.90, 12), [(0, -0.8), (0, -0.62), (1, -0.01), (1, -0.8)])
        finestra(xw, 11.40, 14.10, 0.55, -0.66, "")
        box(MO, xw - 0.98, xw + 0.98, 11.20, 11.31, -0.3, 0.04)
        box(BU, xw - 0.7, xw + 0.7, 11.2, 15.0, -0.95, -0.85)
        box(BU, xq - 0.25, xq + 0.25, 12.8, 13.9, -0.5, -0.35)
        box(FE, g(-16.05) - 0.03, g(-16.05) + 0.03, 13.1, 14.0, 0.0, 0.06)
        kit.frame[:] = base
        for d1, d0 in LESENE_T:
            box(PL, *X(s, XT - 0.1, XT1), FONDO, ZH, d0, d1)
            q = spec(s, [(XT - 0.1, d1), (XT1, d1), (XT1, d0), (XT - 0.1, d0)])
            cornice_alta(q, ZH + 0.28, 0.03, -0.30)
            corsa(BA, q, [(0.18, FONDO), (0.18, 1.10), (0.10, 1.14), (0.10, 1.45), (0.0, 1.60)], -0.05)
        cornice_alta(spec(s, [(XT0 - 0.9, DTR), (XT0, DTR), (XT0, -14.4), (XT0 - 0.9, -14.4)]), ZH + 0.28, 0.03, -0.30)
    w, base = su_faccia((XT, DFI), (-XT, DFI))             # retro
    box(PI, -w, w, FONDO, ZH - 0.05, -0.8, 0.0)
    bifora(0.0, 9.4, 1.9, 0.33)
    for x in (-5.0, 5.0):
        box(PL, x - 0.45, x + 0.45, 1.44, ZH - 0.5, -0.1, 0.09)
    kit.frame[:] = base


def tetti():
    # terrazza di cotto a croce, tetti di lamiera, i due lastrici bassi dietro il transetto
    croce = [(-XC, -0.9), (XC, -0.9), (XC, DTR - 0.1), (8.7, DTR - 0.1), (8.7, -22.7), (5.5, -22.7), (5.5, DFI + 0.2), (-5.5, DFI + 0.2), (-5.5, -22.7), (-8.7, -22.7), (-8.7, DTR - 0.1), (-XC, DTR - 0.1)]
    lastra(TT, croce[::-1], 17.10, 17.48)
    kit.prism(LM, [(-2.45, 17.40), (2.45, 17.40), (2.45, 17.66), (0.0, 18.55), (-2.45, 17.66)], -30.2, -2.7)
    c, h = -18.1, 2.35
    kit.wedge(LM, -7.3, 7.3, [(c - h, 17.40), (c + h, 17.40), (c + h, 17.66), (c, 18.545), (c - h, 17.66)])
    for s in (-1, 1):
        box(LS, *X(s, 5.4, 8.7), 16.30, 16.50, DFI + 0.2, -22.6)
        box(MO, *X(s, 5.4, 5.65), 16.3, 17.62, DFI + 0.2, -22.6)
        box(MO, *X(s, 5.4, 8.7), 16.3, 17.62, -22.9, -22.6)
        box(BU, *X(s, B2 - 0.2, B2), 11.0, 17.4, -1.1, -1.0)
    box(BU, -3.6, 3.6, 14.6, 17.35, -1.12, -1.0)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for s in (-1, 1):
            box(PI, *X(s, 1.24, 3.6), FONDO, ZG - 2.2, -0.95, 0.0)
            box(PI, *X(s, 1.24, 2.4), FONDO, 1.66, -0.95, 0.40)
            box(PI, *X(s, 2.3, B2), FONDO, 1.6, -0.2, 0.18)
            box(PI, *X(s, B2, B1), FONDO, ZT, -2.05, DT + 0.08)
            box(PI, *X(s, B1, A2), FONDO, 12.0, -0.95, DM + 0.08)
            box(PI, *X(s, A2, A1), FONDO, ZA, -0.95, DP + 0.04)
            box(PI, *X(s, A1, A0), FONDO, ZA, FA, DN + 0.04)
            box(PI, *X(s, 4.3, A0 - 0.8), 11.0, 12.2, FA, -0.9)
            box(PI, *X(s, 4.3, 8.82), FONDO, 11.5, DTR, FA)
            box(PI, *X(s, A0, A0 + 0.14), FONDO, 1.5, FA, -4.6)
            box(PI, *X(s, XC - 0.6, XC), 11.0, ZH, DTR, -0.9)
            for d1, d0 in CONTRAFFORTI:
                prisma(PI, [(s * 4.4, 11.0), (s * 9.2, 11.0), (s * 9.2, 13.5), (s * 4.4, 15.6)], d0, d1)
            lastra(BA, spec(s, [(2.6, -0.2), (2.6, 1.0), (A0 + 0.5, 1.0), (A0 + 0.9, 0.6), (A0 + 0.9, FA), (A0 - 0.2, FA)]), FONDO - 0.2, 0.14)
        prisma(PI, [(-3.6, 8.2), (3.6, 8.2), (3.6, 18.2), (0.0, ZG), (-3.6, 18.2)], -0.95, 0.0)
        box(LE, -1.3, 1.3, FONDO, 8.3, -1.0, -0.90)
        box(PI, -XT1, XT1, FONDO, ZH, DFI, DTR)
        box(LM, -XC, XC, 17.0, 17.6, DTR, -0.9)
        for k in range(5):
            w, e = (1.44, 0.42) if k == 0 else (1.40 + 0.34 * k, 0.46 + 0.34 * k)
            box(BA, -w, w, FONDO, 0.82 - 0.164 * k, -1.0, e)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    frontone()
    for s in (-1, 1):
        torrino(s)
        navatella(s)
    zoccoli()
    navata()
    transetto()
    tetti()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((PI, PL, TT, LS, LM, BA, IN, AZ, BU, VE))
    ob["lod1_via"] = ",".join((AR, FE, GH))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("corsano_so_", 1934, {
        PI: ("conci", 256, 13, 8, 0.085, 0.93, 0.07), PL: ("conci", 256, 10, 4, 0.055, 0.92, 0.07), MO: rumore(0.08, 0.003), AR: rumore(0.07, 0.003), IN: rumore(0.06, 0.004), TO: rumore(0.06, 0.004), BA: ("conci", 128, 5, 3, 0.08, 0.85, 0.12),
        TT: ("conci", 128, 10, 10, 0.06, 0.88, 0.08), LM: rumore(0.04, 0.0), LS: ("conci", 128, 5, 4, 0.05, 0.90, 0.08), LE: rumore(0.12, 0.0), VE: rumore(0.12, 0.0), AZ: rumore(0.06, 0.0), FE: rumore(0.08, 0.0), BU: rumore(0.05, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
