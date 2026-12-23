"""
Castello di Galatone (Palazzo marchesale Belmonte Pignatelli): la torre quattrocentesca a scarpa, il muro col portale bugnato, il palazzo del
Cinquecento sulla piazza del Crocifisso, le due ali attorno al cortile con gli archetti, la scuderia su via Garibaldi e il frantoio.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatone_castello.blend --python Modelli/galatone_castello.py [-- bozza]
    blender -b Modelli/galatone_castello.blend --python Tools/blender_landmark.py -- esporta

Misure: rilievo del piano terra e del primo piano agganciato alla mappa, cinque foto messe in prospettiva insieme, quote della carta tecnica
regionale 1:5.000 (Tools/sorgenti/galatone_castello/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse del portale (a destra di chi guarda dalla piazza), z da terra, d dal filo del muro del portale (dietro è negativo).
Si entra a piedi dal portale: androne in salita, cortile, gradini a ventaglio. Le stanze sono chiuse.
"""
import math
import os
import sys
from contextlib import contextmanager

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_chiesa_madre import fiore, girale, voluta  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import contorno_arco, lontana, lontano_tornito, rett  # noqa: E402
from scultura import anello, arco, corsa, lastra, posa, solido  # noqa: E402

ID = "galatone_castello"
TS, TA, TC, TP, PA, PO, MO, SC, FI, ME, CC, MC, EX, GA, RO, PV, GR, LE, PR, IN, VE, BU, FE, PL, IT, ER = ("gca_" + n for n in (
    "scarpa", "torre", "torre_cima", "intonaco_ocra", "palazzo", "portale", "modanature", "cornice_scura", "ornati", "mensole", "corte", "mostre_corte",
    "ali", "lastrico", "guaina", "chianche", "gradini", "portone", "porta", "infissi", "vetri", "buio", "ferro", "pluviali", "intonaco", "erba"))
kit.COLORS.update({
    TS: (0.43, 0.385, 0.305), TA: (0.60, 0.53, 0.415), TC: (0.58, 0.525, 0.43), TP: (0.68, 0.565, 0.39), PA: (0.70, 0.585, 0.41), PO: (0.58, 0.475, 0.335), MO: (0.71, 0.60, 0.43), SC: (0.44, 0.38, 0.285),
    FI: (0.70, 0.585, 0.415), ME: (0.68, 0.565, 0.40), CC: (0.79, 0.675, 0.55), MC: (0.80, 0.735, 0.63), EX: (0.74, 0.66, 0.53), GA: (0.60, 0.58, 0.54), RO: (0.60, 0.39, 0.31), PV: (0.72, 0.67, 0.58),
    GR: (0.66, 0.61, 0.52), LE: (0.20, 0.145, 0.11), PR: (0.36, 0.205, 0.125), IN: (0.30, 0.175, 0.11), VE: (0.15, 0.18, 0.22), BU: (0.07, 0.06, 0.06), FE: (0.11, 0.10, 0.10), PL: (0.24, 0.13, 0.10),
    IT: (0.84, 0.80, 0.71), ER: (0.29, 0.36, 0.17)})
kit.TILE.update({TS: 2.7, TA: 3.0, TC: 2.9, TP: 3.0, PA: 2.6, PO: 2.4, MO: 3.0, SC: 2.0, FI: 1.5, ME: 3.0, CC: 3.5, MC: 3.0, EX: 2.8, GA: 4.0, RO: 4.0, PV: 3.0, GR: 2.4, LE: 1.5, PR: 1.4, IN: 1.5, VE: 0.5,
                 BU: 1.0, FE: 1.0, PL: 1.0, IT: 3.0, ER: 1.0})
A, B = (-1.0, -20.0), (1.0, -20.0)                         # il punto del luogo sta nel cortile, 20 m dietro il portale

# ---- pianta --------------------------------------------------------------------------------------------------------------
TE, TW, TN, TSU = -21.40, -8.20, 5.0, -8.17                # corpo alto della torre: est, ovest, nord, sud
BE, BW, BN, BS = -23.8, -6.6, 7.1, -10.2                   # base della scarpa
ZT, ZTORO = 17.06, 6.53
PE, PW, PS, ZP = 3.45, 25.3, -7.8, 17.42                   # palazzo: est, ovest, sud, cima
Z1, Z2 = 4.58, 11.35                                       # i due marcapiani
ALI, TETTO = 11.85, 11.55                                  # cornice delle ali, lastrico
CE, CO, CS = -18.6, 10.2, -31.58                           # cortile: est, ovest, sud (sull'asse)
PEND = 0.03                                                # il lato sud del cortile è un po' di sbieco
WE, WO = 25.4, 26.05                                       # filo su via Castello, prima e dopo il gomito
SS, SE_, SO = -46.1, -18.75, 30.7                          # ala sud: filo sud, capi
EE, EN, ES, ZE = -32.5, -10.3, -53.0, 6.65                 # ala est (scuderia)
FRA = [(-32.6, -52.8), (-32.6, -75.6), (-19.6, -75.9), (-16.7, -73.9), (-13.5, -74.5), (-6.6, -75.3), (-5.15, -46.1), (-18.6, -46.1), (-18.6, -52.8)]
ZF = 5.75                                                  # frantoio
PAV = 0.55                                                 # il cortile è più alto della piazza
S = {}


@contextmanager
def piano(x0, d0, tx, td):
    """porta il piano di lavoro su un altro muro: origine (x0, d0), verso (tx, td) da sinistra a destra di chi guarda da fuori."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    q = math.hypot(tx, td)
    tx, td = tx / q, td / q
    kit.frame[:] = [cx + x0 * ux + d0 * nx, cy + x0 * uy + d0 * ny, tx * ux + td * nx, tx * uy + td * ny, -td * ux + tx * nx, -td * uy + tx * ny]
    yield
    kit.frame[:] = prima


est = lambda x: piano(x, 0.0, 0, 1)                        # muro che guarda a sinistra: ascissa locale = d
ovest = lambda x: piano(x, 0.0, 0, -1)                     # muro che guarda a destra: ascissa locale = -d
dietro = lambda d: piano(0.0, d, -1, 0)                    # muro che guarda indietro: ascissa locale = -x


def scatola(mat, x0, x1, z0, z1, d0, d1):
    box(mat, min(x0, x1), max(x0, x1), z0, z1, min(d0, d1), max(d0, d1))


# ---- aperture ------------------------------------------------------------------------------------------------------------
def vano(c, w, z0, z1, arcata=False, n=10):
    return contorno_arco(c, w / 2, z0, z1 - w / 2, n) if arcata else rett(c - w / 2, c + w / 2, z0, z1)


def muro(mat, x0, x1, z0, z1, vani, sp=0.45):
    solido(mat, rett(x0, x1, z0, z1), [(v, None) for v in vani], -sp, 0.0)


def infisso(c, w, z0, z1, d=-0.24, traversa=0.62, bianco=False, vetro=VE):
    """vetro e telaio di legno a due ante."""
    box(vetro, c - w / 2 - 0.03, c + w / 2 + 0.03, z0 - 0.03, z1 + 0.03, d - 0.16, d - 0.05)
    t = 0.065
    for a, b in ((c - w / 2, c - w / 2 + t), (c - 0.05, c + 0.05), (c + w / 2 - t, c + w / 2)):
        box(IN, a, b, z0, z1, d - 0.06, d)
    zz = [z0, z1 - t] + ([z0 + (z1 - z0) * traversa] if traversa else [])
    for z in zz:
        box(IN, c - w / 2, c + w / 2, z, z + t, d - 0.06, d - 0.008)


def mostra(mat, c, w, z0, z1, t=0.17, sp=0.035, davanzale=0.0):
    """cornice liscia di pietra attorno a un vano rettangolare."""
    anello(mat, rett(c - w / 2, c + w / 2, z0, z1), rett(c - w / 2 - t, c + w / 2 + t, z0 - t * 0.6, z1 + t), [(0.0, -0.20), (0.0, sp), (1.0, sp), (1.0, -0.05)])
    if davanzale:
        box(mat, c - w / 2 - t - 0.08, c + w / 2 + t + 0.08, z0 - 0.15, z0 - 0.02, -0.1, davanzale)


def grata(c, w, z0, z1, d, passo=0.2, r=0.013):
    n, m = round(w / passo), round((z1 - z0) / passo)
    for k in range(n + 1):
        x = c - w / 2 + w * k / n
        box(FE, x - r, x + r, z0, z1, d - r, d + r)
    for k in range(m + 1):
        z = z0 + (z1 - z0) * k / m
        box(FE, c - w / 2, c + w / 2, z - r, z + r, d - r - 0.012, d + r - 0.012)


def ringhiera(x0, x1, z, h, sp, d=0.0, passo=0.13):
    """balcone di ferro: tre lati di stecche fra due correnti."""
    for zz in (z + 0.05, z + h * 0.80, z + h):
        q = 0.022 if zz > z + h - 0.01 else 0.013
        box(PL, x0, x1, zz - q, zz + q, sp - 2 * q, sp)
        for x in (x0, x1 - 2 * q):
            box(PL, x, x + 2 * q, zz - q, zz + q, d, sp - 2 * q)
    n = round((x1 - x0) / passo)
    for k in range(n + 1):
        x = x0 + 0.012 + (x1 - x0 - 0.024) * k / n
        box(FE, x - 0.009, x + 0.009, z, z + h, sp - 0.028, sp - 0.010)
    m = round((sp - d) / passo)
    for k in range(1, m):
        for x in (x0 + 0.02, x1 - 0.02):
            box(FE, x - 0.009, x + 0.009, z, z + h, d + (sp - d) * k / m - 0.009, d + (sp - d) * k / m + 0.009)
    for k in range(0, n + 1, 4):                           # da lontano una stecca ogni quattro, più larga
        x = x0 + 0.012 + (x1 - x0 - 0.024) * k / n
        lontana(PL, rett(x - 0.02, x + 0.02, z, z + h), 0, sp - 0.01, False)


# ---- torre ---------------------------------------------------------------------------------------------------------------
def sbieco(sporto):
    """muro a scarpa: la quota d scende verso l'alto, da `sporto` a terra a zero sotto il toro."""
    return lambda x, z, d: kit.P(x, z, d + sporto * (ZTORO - z) / ZTORO)


def scarpa(a, b, sa, sb, sporto, fori=()):
    """faccia inclinata fra a e b in alto; sa, sb = quanto si allarga a terra dalle due parti."""
    k = (ZTORO + 0.6) / ZTORO
    bordo = [(a - sa * k, -0.6), (b + sb * k, -0.6), (b, ZTORO), (a, ZTORO)]
    solido(TS, bordo, list(fori), -0.6, 0.0, dove=sbieco(sporto))


def toro(tratti):
    """cordone tondo in cima alla scarpa: tratti = linee (x, d)."""
    r = 0.15
    prof = [(-0.02, ZTORO - r)] + [(r * math.sin(u) + 0.01, ZTORO - r * math.cos(u)) for u in (math.pi * k / 6 for k in range(1, 6))] + [(-0.02, ZTORO + r)]
    for pl in tratti:
        corsa(TC, pl, prof, -0.25)


def chiazza(sx, dx, seme, fori=(), tacche=(), d=0.012, corso=0.27, denti=0.16):
    """resto d'intonaco: i due bordi (z, x) dal basso in alto, a gradini di una fila di conci come dove l'intonaco si è staccato."""
    import random
    q = random.Random(seme)

    def leggi(linea, z):
        for (z0, x0), (z1, x1) in zip(linea, linea[1:]):
            if z <= z1:
                return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
        return linea[-1][1]
    z0, z1 = sx[0][0], sx[-1][0]
    n = round((z1 - z0) / corso)
    s, t = [], []
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        for linea, out in ((sx, s), (dx, t)):
            x = leggi(linea, (a + b) / 2) + q.uniform(-denti, denti)
            out += [(x, a), (x, b)]
    base = [p for a, b, z in tacche for p in ((a, z0), (a, z), (b, z), (b, z0))]
    solido(TP, s[::-1] + base + t, [(f, None) for f in fori], -0.05, d)


def torre():
    zs = 15.75                                             # sopra, le file di conci rifatte e regolari
    # --- nord: porta sulla piazza, finestra con la grata a gabbia
    cp, wp, zp = -15.10, 2.36, 3.18
    with piano(0.0, TN, 1, 0):
        scarpa(TE, TW, TE - BE, BW - TW, BN - TN, [(rett(cp - wp / 2, cp + wp / 2, 0.06, zp), None)])
        muro(TA, TE, TW, ZTORO, zs, [rett(-18.05, -16.75, 8.10, 9.40)])
        box(TC, TE, TW, zs, ZT, -0.45, 0.0)
        infisso(-17.40, 1.30, 8.10, 9.40, -0.30, 0)
        grata(-17.40, 1.66, 7.88, 9.72, 0.24)
        for z in (7.92, 9.68):
            for x in (-18.18, -16.62):
                box(FE, x - 0.015, x + 0.015, z - 0.015, z + 0.015, -0.02, 0.24)
        solido(BU, contorno_arco(-10.92, 0.14, 15.0, 15.1, 6), [], -0.1, 0.004)
        chiazza([(6.60, -21.2), (7.1, -21.2), (8.25, -20.7)], [(6.60, -18.4), (8.25, -18.6)], 4, corso=0.33)
        for q in (-1, 1):                                  # fianchi del vano, fino alla porta
            wedge(TS, *sorted((cp + q * wp / 2, cp + q * (wp / 2 + 0.3))), [(0.75, -0.3), (2.0, -0.3), (1.95, 0.06), (0.95, 3.19), (0.75, 3.19)])
        # battenti di legno a quadretti, nel vano scavato nella scarpa
        d = 0.93
        box(PR, cp - wp / 2, cp + wp / 2, 0.06, zp, d - 0.12, d - 0.03)
        for i in range(8):
            for j in range(11):
                x, z = cp - wp / 2 + wp * (i + 0.5) / 8, 0.06 + (zp - 0.06) * (j + 0.5) / 11
                box(PR, x - 0.125, x + 0.125, z - 0.12, z + 0.12, d - 0.05, d)
        lontana(PR, rett(cp - wp / 2, cp + wp / 2, 0.06, zp), 0, d - 0.01, False)
        lastra(GR, [(cp - wp / 2 - 0.02, 0.4), (cp + wp / 2 + 0.02, 0.4), (cp + wp / 2 + 0.02, 2.1), (cp + 1.5, 2.1), (cp + 1.5, 2.35), (cp - 1.5, 2.35), (cp - 1.5, 2.1), (cp - wp / 2 - 0.02, 2.1)], -0.3, 0.08)
        box(TP, cp + wp / 2 + 0.42, cp + wp / 2 + 0.95, 2.45, 2.72, 0.9, 1.28)
    # --- est, su via Garibaldi: finestra e due feritoie a cavallo del toro
    fer = (-3.55, -0.12)
    with est(TE):
        s = TE - BE
        scarpa(TSU, TN, TSU - BS, BN - TN, s, [(rett(c - 0.36, c + 0.36, 5.98, ZTORO - 0.0005), None) for c in fer])
        muro(TA, TSU, TN, ZTORO, zs, [rett(-2.52, -1.36, 8.13, 9.55)] + [rett(c - 0.36, c + 0.36, ZTORO + 0.0005, 7.35) for c in fer])
        box(TC, TSU, TN, zs, ZT, -0.45, 0.0)
        infisso(-1.94, 1.16, 8.13, 9.55, -0.30, 0)
        grata(-1.94, 1.52, 7.92, 9.85, 0.24)
        for c in fer:
            prisma_yz(IN, c - 0.37, c + 0.37, [(0.02, 5.95), (-0.34, 7.38), (-0.46, 7.38), (-0.12, 5.95)])
        chiazza([(6.60, -6.2), (8.5, -6.6), (10.5, -6.8), (12.2, -6.4), (13.0, -4.6), (14.1, -4.1), (14.4, -2.0), (14.95, -1.5)],
                [(6.60, 4.0), (7.9, 4.1), (8.6, 3.6), (9.6, 3.8), (10.2, 3.1), (11.4, 3.2), (12.0, 2.4), (13.0, 2.6), (14.3, 2.2), (14.4, 0.6), (14.95, 0.3)], 9,
                [rett(-2.52, -1.36, 8.13, 9.55)], [(c - 0.36, c + 0.36, 7.35) for c in fer])
        tube(PL, (0.55, 5.9, 0.42), (2.1, 0.4, 2.55), 0.055, seg=6)
    # --- ovest, sul cortile: porta del ponte levatoio con le sedi dei bolzoni
    with ovest(TW):
        scarpa(-TN, -TSU, BN - TN, TSU - BS, BW - TW)
        porta = contorno_arco(1.45, 0.52, 6.70, 8.35, 10)
        nicchie = [(rett(0.70, 2.20, 8.92, 10.15), -0.16), (rett(0.78, 0.90, 10.151, 12.25), -0.22), (rett(2.0, 2.12, 10.151, 12.25), -0.22), (rett(1.39, 1.51, 10.151, 13.1), -0.22),
                   (rett(6.45, 6.80, 11.35, 11.95), -0.3), (rett(-1.75, -1.45, 11.2, 11.65), -0.3), (rett(6.35, 6.65, 15.05, 15.35), -0.3)]
        solido(TA, rett(-TN, -TSU, ZTORO, zs), [(porta, None)] + nicchie, -0.45, 0.0)
        box(BU, 0.8, 2.1, 6.5, 9.0, -0.7, -0.4)
        for x, z0, z1, w in ((6.62, 11.35, 11.95, 0.36), (-1.6, 11.2, 11.65, 0.31), (6.5, 15.05, 15.35, 0.31), (0.84, 10.16, 12.25, 0.13), (2.06, 10.16, 12.25, 0.13), (1.45, 10.16, 13.1, 0.13)):
            box(BU, x - w / 2, x + w / 2, z0, z1, -0.4, -0.15)
        box(TC, -TN, -TSU, zs, ZT, -0.45, 0.0)
    # --- sud, sul cortile
    with dietro(TSU):
        foro = rett(10.85, 11.65, 5.52, 6.35)
        scarpa(-TW, -TE, BW - TW, TE - BE, TSU - BS, [(foro, None)])
        muro(TA, -TW, -TE, ZTORO, zs, [rett(9.75, 10.65, 10.85, 11.80), rett(16.93, 17.28, 9.45, 9.95), rett(20.42, 20.90, 9.05, 9.85)])
        box(TC, -TW, -TE, zs, ZT, -0.45, 0.0)
        for c, w, z0, z1 in ((11.25, 0.8, 5.52, 6.35), (10.2, 0.9, 10.85, 11.8), (17.1, 0.35, 9.45, 9.95), (20.66, 0.48, 9.05, 9.85)):
            box(BU, c - w / 2 - 0.05, c + w / 2 + 0.05, z0 - 0.05, z1 + 0.05, -0.65, -0.35)
        grata(10.2, 0.86, 10.87, 11.78, -0.12)
        mostra(MC, 20.66, 0.48, 9.05, 9.85, 0.19, 0.02)
        # rialzo della scala sul parapetto
        prisma(TC, [(11.3, ZT - 0.05), (16.6, ZT - 0.05), (16.6, ZT + 0.55), (12.9, ZT + 0.98), (11.5, ZT + 0.9)], -0.5, 0.0)
    toro([[(TW + 0.05, TSU), (TW, TSU), (TW, TN), (TE, TN), (TE, fer[1] + 0.36)][::-1][:0] or [(TE, fer[1] + 0.36), (TE, TN), (TW, TN), (TW, TSU), (TE, TSU), (TE, fer[0] - 0.36)],
          [(TE, fer[0] + 0.36), (TE, fer[1] - 0.36)]])
    box(GA, TE + 0.4, TW - 0.4, ZT - 1.0, ZT - 0.85, TSU + 0.4, TN - 0.4)
    # torretta della scala
    x0, x1, d0, d1, z = TE, -16.6, TSU, -4.45, 20.15
    with est(x0):
        muro(TC, d0, d1, ZT - 0.02, z, [rett(-6.42, -5.80, ZT + 0.02, 18.70)], 0.3)
        infisso(-6.11, 0.62, ZT + 0.02, 18.70, -0.16, 0)
        grata(-6.11, 0.60, ZT + 0.05, 18.68, -0.05, 0.15, 0.009)
    with dietro(d0):
        muro(TC, -x1, -x0, ZT - 0.02, z, [rett(19.45, 20.0, 18.05, 18.85)], 0.3)
        infisso(19.72, 0.55, 18.05, 18.85, -0.16, 0)
    box(TC, x0 + 0.3, x1, ZT - 0.9, z, d1 - 0.3, d1)
    box(TC, x1 - 0.3, x1, ZT - 0.9, z, d0 + 0.3, d1 - 0.3)
    box(GA, x0 + 0.02, x1 - 0.02, z - 0.25, z - 0.12, d0 + 0.02, d1 - 0.02)
    # fari sugli spigoli
    for x, d in ((TE + 0.5, TN - 0.1), (TW - 1.3, TN - 0.1), (TE + 0.4, -0.8)):
        tube(FE, (x, ZT - 0.05, d), (x, ZT + 0.30, d), 0.03, seg=5)
        box(FE, x - 0.27, x + 0.27, ZT + 0.24, ZT + 0.56, d - 0.14, d + 0.08)


def prisma_yz(mat, x0, x1, prof):
    """profilo (d, z) tirato lungo il muro, col verso giusto."""
    wedge(mat, x0, x1, prof)


# ---- portale e androne ---------------------------------------------------------------------------------------------------
RP, IMP, XP = 1.40, 4.12, 2.42                             # luce dell'arco, imposta, asse delle semicolonne


def lastra_xz(mat, pts, d0, d1):
    """lastra di contorno (x, z) qualsiasi, anche concavo."""
    solido(mat, pts, [], d0, d1)


def semicolonna(x):
    """semicolonna a bugne: cuscini tondi e tratti lisci alternati, capitello ionico."""
    d = 0.10
    box(PO, x - 0.50, x + 0.50, -0.4, 0.62, -0.1, d + 0.42)
    box(PO, x - 0.44, x + 0.44, 0.60, 0.98, -0.1, d + 0.36)
    prof, z = [(0.0, 0.36), (0.09, 0.38), (0.14, 0.31)], 0.24
    while z < 4.30:
        prof += [(z, 0.27), (z + 0.03, 0.36), (z + 0.12, 0.41), (z + 0.38, 0.41), (z + 0.47, 0.36), (z + 0.50, 0.27)]
        z += 0.74
    prof += [(4.52, 0.26), (4.54, 0.31), (4.60, 0.31), (4.62, 0.27), (4.78, 0.29)]
    lathe(PO, x, d, 0.98, prof, seg=14)
    lontano_tornito(PO, x, d, [(0.98, 0.37), (5.7, 0.35)], 8)
    for s in (-1, 1):
        voluta(PO, x + s * 0.26, 5.68, d + 0.38, 0.17, -s, 0.42)
    box(PO, x - 0.30, x + 0.30, 5.60, 5.82, -0.1, d + 0.30)
    box(PO, x - 0.42, x + 0.42, 5.84, 5.96, -0.1, d + 0.42)


def portale():
    # muro con l'arco
    vuoto = contorno_arco(0.0, RP, -0.35, IMP, 18)
    solido(PO, rett(-2.95, 3.05, -0.4, 6.64), [(vuoto, None)], -0.80, 0.0)
    for q in (-1, 1):                                      # piedritti a bugne lisce
        for k in range(6):
            z = 0.05 + 0.68 * k
            box(PO, *sorted((q * RP, q * 1.86)), z + 0.02, z + 0.66, -0.75, 0.07)
        corsa(PO, [(q * 1.88, -0.1), (q * 1.88, 0.07), (q * RP, 0.07), (q * RP, -0.8)] if q < 0 else [(q * RP, -0.8), (q * RP, 0.07), (q * 1.88, 0.07), (q * 1.88, -0.1)],
              [(0.0, IMP - 0.20), (0.04, IMP - 0.17), (0.04, IMP - 0.10), (0.09, IMP - 0.05), (0.09, IMP), (0.0, IMP + 0.01)], -0.05)
        semicolonna(q * XP)
    arco(PO, 0.0, IMP, 1.80, 1.80, 0.40, -0.1, 0.09, n=22)
    arco(PO, 0.0, IMP, 1.90, 1.90, 0.10, -0.1, 0.14, n=22)
    n, xl, zl = 9, XP - 0.44, 6.60                         # conci a raggiera, staccati uno dall'altro, che salgono fin sotto il cornicione
    for k in range(n):
        u0, u1 = (math.radians(12) + math.radians(156) * (k + q) / n for q in (0.05, 0.95))
        cima = lambda u: min((zl - IMP) / math.sin(u), xl / max(0.01, abs(math.cos(u))))
        uu = [u0 + (u1 - u0) * j / 5 for j in range(6)]
        ang = [u for u in (math.atan2(zl - IMP, xl), math.pi - math.atan2(zl - IMP, xl)) if u0 < u < u1]
        fuori = [(cima(u) * math.cos(u), IMP + cima(u) * math.sin(u)) for u in sorted([u0, u1] + ang)]
        dentro = [(1.88 * math.cos(u), IMP + 1.88 * math.sin(u)) for u in uu]
        lastra_xz(PO, fuori + dentro[::-1], -0.05, 0.10 if k % 2 == 0 else 0.07)
    # trabeazione: pezzi alti sopra le colonne, cornicione che gira su tutto
    a, b, s = XP - 0.42, XP + 0.42, 0.44
    for q in (-1, 1):
        x0, x1 = sorted((q * a, q * b))
        corsa(PO, [(x0, -0.3), (x0, s), (x1, s), (x1, -0.3)], [(0.0, 5.95), (0.0, 6.06), (0.03, 6.07), (0.03, 6.18), (0.08, 6.22), (0.08, 6.26), (0.0, 6.27), (0.0, 6.62)], -0.4)
    pl = [(-b, -0.3), (-b, s), (-a, s), (-a, 0.10), (a, 0.10), (a, s), (b, s), (b, -0.3)]
    corsa(PO, pl, [(0.0, 6.58), (0.06, 6.64), (0.06, 6.70), (0.14, 6.76), (0.14, 6.80)], -0.4)
    corsa(SC, pl, [(0.14, 6.79), (0.28, 6.82), (0.28, 6.92), (0.34, 7.00), (0.34, 7.05), (-0.4, 7.10)], -0.5)
    # parapetto coi dadi sopra il cornicione
    box(PO, -2.95, 3.05, 7.0, 7.55, -0.55, -0.05)
    for x, w, z, d in ((0.0, 0.86, 7.86, 0.10), (-XP, 0.60, 7.80, 0.30), (XP, 0.60, 7.80, 0.30)):
        box(PO, x - w, x + w, 7.05, z - 0.10, -0.5, d)
        box(SC, x - w - 0.06, x + w + 0.06, z - 0.10, z, -0.55, d + 0.06)
    for a, b in ((-0.86, -0.62), (0.62, 0.86)):
        box(PO, a, b, 7.06, 7.76, 0.05, 0.17)
    posa(FI, S["stemma"], 0.0, 7.42, 0.10, 0.60)
    # muro verso la torre e raccordo col palazzo
    for x0, x1, dd in ((-8.0, -2.95, -0.04), (3.05, 3.6, -0.04)):
        box(PO, x0, x1, -0.4, 6.40, -0.80, dd)
        corsa(SC, [(x0, dd), (x1, dd)], [(0.0, 6.36), (0.10, 6.42), (0.16, 6.48), (0.16, 6.55), (0.0, 6.62)], -0.3)
        box(TC, x0, x1, 6.40, 7.60, -0.55, dd)
        box(SC, x0, x1, 7.58, 7.66, -0.60, dd + 0.05)
    # architrave di ferro, lunetta a raggi
    box(LE, -RP, RP, IMP - 0.06, IMP + 0.08, -0.66, -0.50)
    petali = []
    n = 13
    for k in range(n):
        u, h = math.pi * (k + 0.5) / n, math.pi / n * 0.36
        petali.append(([(r * math.cos(u + q * h * k1), IMP + 0.08 + r * math.sin(u + q * h * k1)) for r, q, k1 in ((0.48, -1, 0.75), (1.10, -1, 1.0), (1.20, -1, 0.6), (1.24, 0, 0), (1.20, 1, 0.6), (1.10, 1, 1.0), (0.48, 1, 0.75))], None))
    solido(LE, contorno_arco(0.0, RP + 0.02, IMP + 0.05, IMP + 0.051, 18), petali, -0.62, -0.54)


def androne():
    """dietro il portale: blocco della scala a chiocciola, volta, terrazza che va dalla torre al palazzo, arco coi gradini a ventaglio."""
    d0, d1, z1 = -3.40, -0.78, 6.45
    x0, x1 = -1.95, 2.72
    r = (x1 - x0) / 2
    c = (x0 + x1) / 2
    ar, ac = 1.38, -6.02                                   # arco dei gradini: raggio, asse
    with dietro(d0):                                       # muro sul cortile, coi due archi
        solido(CC, rett(-3.6, 8.2, -0.3, z1), [(contorno_arco(-c, r, -0.25, 3.05, 18), None), (contorno_arco(-ac, ar, -0.25, 4.25, 16), None)], -0.45, 0.0)
        arco(MC, -ac, 4.25, ar + 0.30, ar + 0.30, 0.30, -0.1, 0.012, n=16)
        corsa(MC, [(-3.6, 0.0), (7.9, 0.0)], [(0.0, z1 - 0.12), (0.07, z1 - 0.08), (0.07, z1 + 0.02), (0.0, z1 + 0.05)], -0.3)
        box(CC, -3.5, 8.2, z1, 7.05, -0.35, -0.02)
        box(MC, -3.5, 8.2, 7.03, 7.12, -0.40, 0.04)
    box(CC, ac + ar, x0, -0.3, z1 - 0.3, d0 + 0.02, d1)    # blocco pieno della chiocciola
    box(CC, x1, 3.6, -0.3, z1 - 0.3, d0 + 0.02, d1)
    volta(CC, c, r, 3.05, d0 + 0.3, d1, 16)
    volta(CC, ac, ar, 4.25, d0 + 0.3, d1, 14)
    box(CC, ac - ar - 0.4, ac + ar, -0.3, 6.0, d1 - 0.05, d1 + 0.4)
    box(CC, -8.0, ac - ar, 2.6, 4.4, d0 + 0.02, d1)
    box(GA, -8.0, 3.5, z1 - 0.3, z1 + 0.02, d0 + 0.3, -0.5)
    box(PR, ac - 0.7, ac - 0.05, 1.32, 3.3, d1 - 0.12, d1 - 0.02)
    # battenti del portone aperti contro le pareti
    for x in (x0 + 0.03, x1 - 0.13):
        box(LE, x, x + 0.10, 0.18, IMP - 0.10, -2.22, -0.84)
        for k in range(7):
            dd = -2.20 + 0.197 * k
            box(LE, x - 0.02, x + 0.12, 0.20, IMP - 0.12, dd + 0.01, dd + 0.17)
    gradini()


def volta(mat, c, r, zs, d0, d1, n):
    """intradosso di una volta a botte: spicchi pieni fino a un piano."""
    zt = zs + r + 0.10
    p = kit.arc_pts(c, zs, r, r, 0, math.pi, n)
    for (xa, za), (xb, zb) in zip(p, p[1:]):
        prisma(mat, [(xa, za), (xb, zb), (xb, zt), (xa, zt)], d0, d1)


def gradini():
    """cinque gradini a ventaglio attorno allo spigolo della torre, più il ripiano sotto l'arco."""
    cx, cd = -6.75, -3.40
    for k in range(5):
        r, z = 2.62 - 0.36 * k, PAV + 0.16 * (k + 1)
        pl = [(cx - 0.9, cd + 0.2), (cx - 0.9, cd - r)] + [(cx + r * math.sin(u), cd - r * math.cos(u)) for u in (math.pi / 2 * j / 9 for j in range(10))] + [(cx + r, cd + 0.2)]
        if cx + r > -4.62:
            pl[-1] = (cx + r, cd - 0.005)
            pl += [(-4.64, cd - 0.005), (-4.64, cd + 0.2)]
        lastra(GR, pl, -0.2, z)
    box(GR, -8.0, -4.63, -0.2, PAV + 0.80, -3.45, -0.80)


# ---- palazzo -------------------------------------------------------------------------------------------------------------
def finestra_cinquecento(c, w, z0, z1, balcone=False):
    """primo piano: mostra a gradino, fregio liscio, cornicetta sporgente."""
    t = 0.28
    anello(MO, rett(c - w / 2, c + w / 2, z0, z1), rett(c - w / 2 - t, c + w / 2 + t, z0 - (0.0 if balcone else 0.22), z1 + 0.22), [(0.0, -0.24), (0.0, 0.05), (0.45, 0.05), (0.5, 0.085), (1.0, 0.085), (1.0, -0.05)])
    box(MO, c - w / 2 - t + 0.03, c + w / 2 + t - 0.03, z1 + 0.20, z1 + 0.56, -0.05, 0.05)
    pl = [(c - w / 2 - t, -0.05), (c - w / 2 - t, 0.06), (c + w / 2 + t, 0.06), (c + w / 2 + t, -0.05)]
    corsa(MO, pl, [(0.0, z1 + 0.54), (0.05, z1 + 0.57), (0.05, z1 + 0.62), (0.12, z1 + 0.67)], -0.05)
    corsa(SC, pl, [(0.12, z1 + 0.66), (0.24, z1 + 0.69), (0.24, z1 + 0.76), (0.30, z1 + 0.82), (-0.05, z1 + 0.87)], -0.05)
    if not balcone:
        box(MO, c - w / 2 - t - 0.05, c + w / 2 + t + 0.05, z0 - 0.24, z0 - 0.10, -0.05, 0.14)
    infisso(c, w, z0, z1)


def finestra_piana(c, w, z0, z1):
    """secondo piano: mostra liscia larga e davanzale."""
    mostra(MO, c, w, z0, z1, 0.27, 0.05)
    box(MO, c - w / 2 - 0.36, c + w / 2 + 0.36, z0 - 0.29, z0 - 0.17, -0.05, 0.13)
    infisso(c, w, z0, z1, traversa=0)


def finestra_scolpita(c, w, z0, z1):
    """primo piano, verso l'angolo: pilastrini a candelabre, fregio a triglifi e rosette, peduccio con mascherone e volute."""
    e, R = w / 2 + 0.10, w / 2 + 0.47
    anello(MO, rett(c - w / 2, c + w / 2, z0, z1), rett(c - e, c + e, z0 - 0.05, z1 + 0.10), [(0.0, -0.24), (0.0, 0.05), (1.0, 0.09), (1.0, -0.05)])
    for q in (-1, 1):
        a, b = sorted((c + q * e, c + q * R))
        box(MO, a, b, z0 - 0.05, z1 + 0.12, -0.05, 0.10)
        girale(FI, a + 0.05, b - 0.05, (z0 + 0.15, z1 - 0.35), 0.10, 0.09, 0.27)
        lontana(FI, rett(a + 0.08, b - 0.08, z0 + 0.15, z1 - 0.35), 0, 0.125, False)
        box(MO, a - 0.03, b + 0.03, z1 - 0.16, z1 + 0.12, -0.05, 0.13)
        fiore(FI, ((a + b) / 2, z1 - 0.02, 0.13), (0, 0, 1), 0.11)
    pl = [(c - R, -0.05), (c - R, 0.10), (c + R, 0.10), (c + R, -0.05)]
    corsa(MO, pl, [(0.0, z1 + 0.11), (0.04, z1 + 0.13), (0.04, z1 + 0.26), (0.09, z1 + 0.31), (0.09, z1 + 0.35), (0.0, z1 + 0.36), (0.0, z1 + 0.82)], -0.1)
    n = 7
    for k in range(n):                                     # triglifi e rosette
        x = c - R + 0.16 + (2 * R - 0.32) * k / (n - 1)
        if k % 2:
            fiore(FI, (x, z1 + 0.58, 0.10), (0, 0, 1), 0.13)
        else:
            for j in (-1, 0, 1):
                box(FI, x + j * 0.09 - 0.032, x + j * 0.09 + 0.032, z1 + 0.39, z1 + 0.78, 0.05, 0.145)
        lontana(FI, rett(x - 0.12, x + 0.12, z1 + 0.42, z1 + 0.76), 0, 0.12, False)
    corsa(MO, pl, [(0.0, z1 + 0.80), (0.05, z1 + 0.83), (0.05, z1 + 0.90), (0.13, z1 + 0.96)], -0.1)
    corsa(SC, pl, [(0.13, z1 + 0.95), (0.30, z1 + 0.99), (0.30, z1 + 1.08), (0.36, z1 + 1.16), (0.36, z1 + 1.20), (-0.1, z1 + 1.26)], -0.1)
    # davanzale e peduccio
    pl = [(c - R - 0.04, -0.05), (c - R - 0.04, 0.10), (c + R + 0.04, 0.10), (c + R + 0.04, -0.05)]
    corsa(MO, pl, [(0.0, z0 - 0.16), (0.07, z0 - 0.12), (0.07, z0 - 0.04), (0.0, z0 - 0.02)], -0.1)
    z = z0 - 0.98
    prisma(MO, [(c - R + 0.16, z + 0.12), (c - R + 0.34, z), (c + R - 0.34, z), (c + R - 0.16, z + 0.12), (c + R - 0.02, z0 - 0.14), (c - R + 0.02, z0 - 0.14)], -0.05, 0.04)
    for q in (-1, 1):
        voluta(FI, c + q * (R - 0.20), z0 - 0.34, 0.15, 0.17, q, 0.12)
        voluta(FI, c + q * (R - 0.36), z + 0.16, 0.13, 0.13, -q, 0.10)
        scultura.nastro(FI, [(c + q * 0.16, z0 - 0.30), (c + q * 0.36, z0 - 0.58), (c + q * 0.60, z0 - 0.36)], 0.10, 0.02, 0.12)
        fiore(FI, (c + q * 0.44, z0 - 0.72, 0.05), (0, 0, 1), 0.11)
    posa(FI, S["testina"], c, z0 - 0.62, 0.10, 0.34)
    lontana(FI, [(c - 0.9, z0 - 0.2), (c - 0.55, z + 0.05), (c + 0.55, z + 0.05), (c + 0.9, z0 - 0.2)], 0, 0.11, False)
    infisso(c, w, z0, z1)


def porta_scolpita(c, w, z0, z1):
    """secondo piano, verso l'angolo: porta del balcone fra due lesene con mensole a voluta, fregio scolpito e cornicione."""
    R = w / 2 + 0.40
    for q in (-1, 1):
        a, b = sorted((c + q * w / 2, c + q * R))
        box(MO, a, b, z0, z1 - 0.10, -0.24, 0.08)
        box(MO, *sorted((c + q * (w / 2 + 0.09), c + q * (R - 0.06))), z0 + 0.1, z1 - 0.65, 0.05, 0.12)
        box(MO, a - 0.02, b + 0.02, z1 - 0.12, z1 + 0.22, -0.05, 0.13)
        a, b = sorted((c + q * (w / 2 + 0.14), c + q * (R + 0.10)))
        wedge(FI, a, b, [(0.0, z1 - 0.62), (0.10, z1 - 0.62), (0.13, z1 - 0.45), (0.12, z1 - 0.25), (0.26, z1 - 0.05), (0.30, z1 + 0.10), (0.30, z1 + 0.22), (0.0, z1 + 0.22)])
        fiore(FI, ((a + b) / 2, z1 + 0.06, 0.30), (0, 0, 1), 0.11)
    box(MO, c - w / 2, c + w / 2, z1, z1 + 0.22, -0.24, 0.08)
    fiore(FI, (c, z1 + 0.10, 0.09), (0, 0, 1), 0.10)
    e = R + 0.10
    box(MO, c - e, c + e, z1 + 0.20, z1 + 0.82, -0.05, 0.12)
    for k in range(5):
        x = c - e + 0.2 + (2 * e - 0.4) * k / 4
        fiore(FI, (x, z1 + 0.50, 0.12), (0, 0, 1), 0.17, 0.35)
        if k < 4:
            girale(FI, x + 0.14, x + (2 * e - 0.4) / 4 - 0.14, (z1 + 0.27, z1 + 0.73), 0.12, 0.10, 0.23)
    lontana(FI, rett(c - e + 0.1, c + e - 0.1, z1 + 0.32, z1 + 0.68), 0, 0.16, False)
    pl = [(c - e, -0.05), (c - e, 0.12), (c + e, 0.12), (c + e, -0.05)]
    corsa(MO, pl, [(0.0, z1 + 0.80), (0.06, z1 + 0.84), (0.06, z1 + 0.91), (0.16, z1 + 0.98)], -0.1)
    corsa(SC, pl, [(0.16, z1 + 0.97), (0.30, z1 + 1.00), (0.30, z1 + 1.08), (0.36, z1 + 1.15), (-0.1, z1 + 1.21)], -0.1)
    infisso(c, w, z0, z1, traversa=0)


def balcone(c, w, z, sp, n, ricco):
    """soletta di pietra su mensole: a voluta quelle dell'angolo, piccole e semplici quelle del balcone di mezzo."""
    corsa(SC, [(c - w / 2, -0.05), (c - w / 2, sp - 0.05), (c + w / 2, sp - 0.05), (c + w / 2, -0.05)], [(-0.02, z - 0.16), (0.02, z - 0.13), (0.05, z - 0.03), (0.05, z)], -0.12)
    box(SC, c - w / 2 + 0.1, c + w / 2 - 0.1, z - 0.15, z - 0.01, -0.05, sp - 0.1)
    for k in range(n):
        x = c - w / 2 + 0.30 + (w - 0.6) * k / (n - 1)
        if ricco:
            q = 0.17
            wedge(ME, x - q, x + q, [(-0.02, z - 0.86), (0.05, z - 0.92), (0.13, z - 0.86), (0.15, z - 0.72), (0.26, z - 0.60), (0.44, z - 0.52), (0.60, z - 0.44), (0.68, z - 0.30), (0.66, z - 0.16), (-0.02, z - 0.16)])
            for s in (-1, 1):
                with piano(x + s * q, 0.0, 0, -s) if s > 0 else piano(x + s * q, 0.0, 0, 1):
                    kit.disc(ME, -s * 0.50, z - 0.31, 0.12, -0.05, 0.03, 8)
            box(MO, x - q - 0.03, x + q + 0.03, z - 0.24, z - 0.15, -0.02, 0.74)
            lontana(ME, rett(x - q, x + q, z - 0.8, z - 0.16), 0, 0.45)
        else:
            wedge(ME, x - 0.09, x + 0.09, [(-0.02, z - 0.42), (0.10, z - 0.40), (0.34, z - 0.28), (0.62, z - 0.24), (0.66, z - 0.16), (-0.02, z - 0.16)])
            lontana(ME, rett(x - 0.09, x + 0.09, z - 0.4, z - 0.16), 0, 0.4)
    ringhiera(c - w / 2 + 0.04, c + w / 2 - 0.04, z, 0.98, sp - 0.05)


def fronte_palazzo(x0, x1, vani, terra):
    """muro a tre fasce fra x0 e x1: piano terra, primo e secondo piano; `vani` li prende la fascia in cui cadono."""
    for a, b, xa in ((-0.5, Z1, terra), (Z1, Z2, x0), (Z2, ZP - 0.35, x0)):
        muro(PA, xa, x1, a, b, [v for v in vani if a < v[0][1] < b])


def arco_murato(c, w, z0, f):
    """arco dipinto dal tempo: una fila di conci di taglio che spunta appena dal muro."""
    r = (w * w / 4 + f * f) / (2 * f)
    u = math.asin(w / 2 / r)
    n = 13
    for k in range(n):
        a0, a1 = -u + 2 * u * (k + 0.05) / n, -u + 2 * u * (k + 0.95) / n
        zc = z0 + f - r
        prisma(MO, [(c + q * math.sin(a), zc + q * math.cos(a)) for q, a in ((r - 0.28, a0), (r, a0), (r, a1), (r - 0.28, a1))], -0.05, 0.012)


def palazzo():
    xa = 24.70                                             # dove comincia lo smusso dell'angolo
    dn = lambda x: 1.084 + 0.0336 * x                      # filo della facciata, un po' di sbieco
    f1 = [(7.83, 1.26, 5.60, 8.12), (14.78, 1.22, 4.78, 8.11), (21.35, 1.40, 5.72, 8.22)]
    f2 = [(7.73, 1.16, 12.50, 14.61), (14.46, 1.17, 12.50, 14.60), (20.77, 1.26, 11.52, 14.26)]
    with piano(0.0, 1.084, 1.0, 0.0336):
        cp, wp, zp = 13.65, 1.53, 3.62
        vani = [vano(*q) for q in f1 + f2] + [vano(cp, wp, 0.42, zp, True, 12)]
        fronte_palazzo(PE, xa, vani, 2.80)
        finestra_cinquecento(*f1[0])
        finestra_cinquecento(*f1[1], balcone=True)
        finestra_scolpita(*f1[2])
        finestra_piana(*f2[0]), finestra_piana(*f2[1])
        porta_scolpita(*f2[2])
        balcone(14.65, 3.60, 4.74, 1.05, 7, False)
        balcone(20.77, 3.95, 11.50, 0.88, 5, True)
        arco_murato(7.55, 5.1, 14.95, 1.45)
        arco_murato(14.25, 5.2, 15.45, 1.08)
        kit.disc(BU, 5.30, 7.35, 0.25, -0.1, 0.004, 12)
        arco(MO, 5.30, 7.35, 0.33, 0.33, 0.09, -0.05, 0.02, n=14, t1=2 * math.pi)
        # porticina ad arco coi gradini e la cornice consumata che gira in fuori alle imposte
        r = wp / 2
        anello(MO, contorno_arco(cp, r, 0.42, zp - r, 12), contorno_arco(cp, r + 0.24, 0.42, zp - r, 12), [(0.0, -0.24), (0.0, 0.03), (1.0, 0.03), (1.0, -0.05)])
        pts = [(cp - r - 0.72, 2.98), (cp - r - 0.50, 3.04)] + [(cp + (r + 0.46) * math.cos(u), zp - r + 0.10 + (r + 0.46) * math.sin(u)) for u in (math.pi - math.pi * k / 14 for k in range(1, 14))] + [(cp + r + 0.50, 3.04), (cp + r + 0.72, 2.98)]
        scultura.nastro(MO, pts, 0.16, -0.05, 0.09)
        prisma(VE, contorno_arco(cp, r + 0.02, zp - r, zp - r + 0.001, 12), -0.36, -0.26)
        for q in (-1, 1):
            box(IN, *sorted((cp + q * 0.01, cp + q * r)), 0.42, zp - r - 0.05, -0.36, -0.22)
            for z0, z1 in ((0.55, 1.25), (1.38, 2.60)):
                box(IN, *sorted((cp + q * 0.12, cp + q * (r - 0.12))), z0, z1, -0.24, -0.185)
        box(IN, cp - r, cp + r, zp - r - 0.07, zp - r + 0.05, -0.30, -0.17)
        for u in (0.8, 1.57, 2.34):
            tube(FE, (cp, zp - r, -0.24), (cp + r * math.cos(u), zp - r + r * math.sin(u), -0.24), 0.018, seg=4)
        for k in range(3):
            box(GR, cp - 1.05 - 0.22 * k, cp + 1.05 + 0.22 * k, -0.3, 0.42 - 0.14 * k, -0.35 if k == 0 else 0.0, 0.32 + 0.30 * k)
        # giunto dove il piano terra arriva fino al portale
        box(SC, 4.12, 4.17, 0.2, Z1 - 0.1, -0.05, 0.006)
        # zoccolo a scarpa consumato
        corsa(PA, [(2.8, 0.0), (cp - 1.0, 0.0)], [(0.13, -0.5), (0.11, 0.75), (0.05, 0.95), (0.0, 1.0)], -0.2)
        corsa(PA, [(cp + 1.0, 0.0), (xa, 0.0)], [(0.13, -0.5), (0.11, 0.75), (0.05, 0.95), (0.0, 1.0)], -0.2)
    # lato est, cieco
    e = dn(PE)
    with est(PE):
        muro(PA, PS, e, -0.5, ZP - 0.12, [])
        box(SC, PS - 0.05, e - 0.5, ZP - 0.14, ZP - 0.02, -0.5, 0.05)
        kit.disc(BU, -1.0, 8.2, 0.2, -0.1, 0.004, 10)
        tube(PL, (-7.1, 6.9, 0.08), (-7.1, ZP - 0.4, 0.08), 0.06, seg=6)
    box(PA, 2.80, 4.2, -0.5, Z1, -0.8, e - 0.03)           # piano terra che sporge verso il portale
    # lato sul cortile
    with dietro(PS):
        va = [vano(-5.5, 0.62, 12.6, 13.9), vano(-7.6, 1.15, 12.5, 14.5), vano(-5.5, 0.62, 6.6, 8.1), vano(-7.6, 1.15, 6.05, 8.25), vano(-7.7, 1.2, 1.7, 3.2)]
        muro(CC, -10.3, -PE, -0.3, ZP - 0.12, va)
        for q in va:
            (a, z0), (b, _), (_, z1) = q[0], q[1], q[2]
            mostra(MC, (a + b) / 2, b - a, z0, z1, 0.15, 0.03, 0.12)
            infisso((a + b) / 2, b - a, z0, z1)
        box(SC, -25.2, -PE + 0.05, ZP - 0.14, ZP - 0.02, -0.5, 0.05)
    # angolo smussato con la lesena scanalata, il capitello e lo stemma
    d1 = dn(xa)
    p, q = (xa, d1), (PW, d1 - 0.62)
    smusso(p, q)
    # lato su via Castello
    w1, w2 = [(0.75, 1.40, 5.72, 8.22), (6.75, 1.15, 5.60, 8.05)], [(0.75, 1.26, 11.52, 14.26), (6.75, 1.15, 12.5, 14.6)]
    with ovest(PW):
        a = -(d1 - 0.62)
        fronte_palazzo(a, -PS, [vano(*q) for q in w1 + w2] + [vano(3.9, 1.0, 2.0, 3.1)], a)
        finestra_scolpita(*w1[0]), finestra_cinquecento(*w1[1]), porta_scolpita(*w2[0]), finestra_piana(*w2[1])
        balcone(0.95, 3.5, 11.50, 0.88, 5, True)
        mostra(MO, 3.9, 1.0, 2.0, 3.1, 0.14, 0.04)
        infisso(3.9, 1.0, 2.0, 3.1), grata(3.9, 1.0, 2.0, 3.1, -0.06, 0.17)
        corsa(PA, [(a, 0.0), (-PS + 0.1, 0.0)], [(0.13, -0.5), (0.11, 0.75), (0.05, 0.95), (0.0, 1.0)], -0.2)
    box(PA, 9.9, PW - 0.02, TETTO - 0.3, ZP - 0.12, PS, PS + 0.4)
    # marcapiani e cornicione che girano l'angolo
    giro = [(PE, dn(PE)), p, q, (PW, PS)]
    basso = [(2.80, dn(2.8) - 0.4), (2.80, dn(2.8))] + giro[1:]
    ang = (0.42, 0.42)
    for z, pl in ((Z1, basso), (Z2, [(PE, dn(PE) - 0.4)] + giro)):
        for parte in (taglia_linea(pl, p, -0.02), taglia_linea(pl, q, 0.02)):
            corsa(MO, parte, [(0.0, z - 0.42), (0.03, z - 0.40), (0.03, z - 0.20), (0.0, z - 0.18)] if z == Z2 else [(0.0, z - 0.20), (0.04, z - 0.17)], -0.1)
            corsa(SC, parte, [(0.03, z - 0.19), (0.12, z - 0.10), (0.16, z - 0.03), (0.16, z + 0.02), (0.0, z + 0.10)], -0.1)
    pl = [(PE, PS), (PE, dn(PE)), p, q, (PW, PS), (PW - 0.4, PS)][1:-1]
    corsa(MO, pl, [(0.0, 16.42), (0.05, 16.46), (0.05, 16.56), (0.13, 16.68), (0.24, 16.78), (0.24, 16.84)], -0.45)
    corsa(SC, pl, [(0.24, 16.83), (0.36, 16.88), (0.36, 17.02), (0.44, 17.12), (0.54, 17.24), (0.54, 17.32), (-0.45, ZP)], -0.45)
    box(GA, PE + 0.02, PW - 0.02, ZP - 0.55, ZP - 0.13, PS + 0.02, 1.2)


def taglia_linea(pl, p, verso):
    """pezzo della linea prima (verso < 0) o dopo (verso > 0) del punto p, che ne fa parte."""
    i = pl.index(p)
    return pl[:i + 1] if verso < 0 else pl[i:]


def smusso(p, q):
    l, base = scultura.su_faccia(p, q)
    box(PA, -l, l, -0.5, ZP - 0.4, -0.45, 0.0)
    w = l - 0.02
    # zoccolo, base, fusto a sei scanalature
    corsa(MO, [(-w - 0.05, -0.1), (-w - 0.05, 0.16), (w + 0.05, 0.16), (w + 0.05, -0.1)], [(0.10, -0.4), (0.10, 0.85), (0.06, 0.92), (0.07, 1.02), (0.02, 1.08), (0.03, 1.16), (0.0, 1.20)], -0.1)
    box(MO, -w, w, 1.15, 9.05, -0.05, 0.10)
    n = 6
    for k in range(n):
        x = -w + 2 * w * (k + 0.5) / n
        box(MO, x - w / n * 0.62, x + w / n * 0.62, 1.32, 8.90, 0.05, 0.165)
    corsa(MO, [(-w, -0.05), (-w, 0.13), (w, 0.13), (w, -0.05)], [(0.02, 8.95), (0.06, 9.00), (0.06, 9.06), (0.01, 9.08)], -0.05)
    posa(FI, S["lesena"], 0.0, 9.05, 0.05, (2 * w + 0.12) / 1.6, 1, 0.98 / 1.5)
    lontana(FI, [(-w, 9.05), (w, 9.05), (w + 0.22, 10.0), (-w - 0.22, 10.0)], 0, 0.28)
    for s in (-1, 1):
        voluta(FI, s * (w + 0.12), 9.86, 0.34, 0.17, -s, 0.24)
    box(SC, -w - 0.30, w + 0.30, 10.0, 10.12, -0.1, 0.42)
    box(MO, -w - 0.06, w + 0.06, 10.10, 10.40, -0.1, 0.16)
    # stemma e cimasa mancante, col triangolo d'intonaco sopra
    posa(FI, S["stemma"], 0.0, 11.25, 0.02, 1.02, 1, 1.12)
    for s in (-1, 1):
        voluta(FI, s * 0.40, 12.18, 0.16, 0.16, s, 0.14)
        voluta(FI, s * 0.36, 10.72, 0.16, 0.13, -s, 0.14)
    lontana(FI, [(-0.42, 11.0), (0.0, 10.5), (0.42, 11.0), (0.42, 12.2), (-0.42, 12.2)], 0, 0.2)
    prisma(TP, [(-0.40, 12.75), (0.40, 12.75), (0.05, 14.2), (-0.05, 14.2)], -0.05, 0.03)
    box(SC, -0.46, 0.46, 12.66, 12.76, -0.05, 0.10)
    kit.frame[:] = base


# ---- ali e cortile -------------------------------------------------------------------------------------------------------
def archetti(x0, x1, z=8.98, passo=0.50):
    """cornice di archetti pensili su beccatelli a due gradini."""
    n = round((x1 - x0) / passo)
    p = (x1 - x0) / n
    r = p * 0.36
    for k in range(n):
        c = x0 + p * (k + 0.5)
        a = [(c + r * math.cos(u), z + 0.30 + r * math.sin(u)) for u in (math.pi * j / 5 for j in range(6))]
        v = [kit.P(x, h, d) for d in (0.0, 0.13) for x, h in [(c + p / 2, z + 0.30)] + a + [(c - p / 2, z + 0.30), (c - p / 2, z + 0.58), (c + p / 2, z + 0.58)]]
        m = len(v) // 2
        o = m
        f = [[o + 0, o + m - 1, o + 2, o + 1], [o + m - 1, o + 3, o + 2], [o + m - 1, o + m - 2, o + 4, o + 3], [o + m - 2, o + 5, o + 4], [o + m - 2, o + 6, o + 5], [o + m - 2, o + m - 3, o + 6]]
        f += [[i, i + 1, o + i + 1, o + i] for i in range(1, 6)]
        kit.add(MC, v, f)
        box(MC, c + p / 2 - p * 0.14, c + p / 2 + p * 0.14, z + 0.14, z + 0.30, -0.02, 0.12)
        box(MC, c + p / 2 - p * 0.14, c + p / 2 + p * 0.14, z, z + 0.14, -0.02, 0.065)
    box(MC, x0, x1, z + 0.56, z + 0.60, -0.02, 0.135)
    lontana(MC, rett(x0, x1, z + 0.40, z + 0.60), 0, 0.12)


def finestra_corte(c, w, z0, z1, ricca=False):
    mostra(MC, c, w, z0, z1, 0.20, 0.03)
    box(MC, c - w / 2 - 0.30, c + w / 2 + 0.30, z0 - 0.18, z0 - 0.04, -0.05, 0.15)
    if ricca:
        box(MC, c - w / 2 - 0.26, c + w / 2 + 0.26, z1 + 0.18, z1 + 0.58, -0.05, 0.05)
        corsa(MC, [(c - w / 2 - 0.26, -0.05), (c - w / 2 - 0.26, 0.05), (c + w / 2 + 0.26, 0.05), (c + w / 2 + 0.26, -0.05)], [(0.0, z1 + 0.55), (0.10, z1 + 0.62), (0.10, z1 + 0.68), (-0.05, z1 + 0.70)], -0.05)
    infisso(c, w, z0, z1)


def porta_corte(c, w, z1, t=0.20, z0=PAV):
    mostra(MC, c, w, z0 - 0.15, z1, t, 0.03)
    box(IN, c - w / 2 - 0.03, c + w / 2 + 0.03, z0 - 0.1, z1 + 0.03, -0.42, -0.32)
    for q in (-1, 1):
        for a, b in ((0.10, 0.40), (0.46, 0.94)):
            box(IN, *sorted((c + q * 0.07, c + q * (w / 2 - 0.08))), z0 + (z1 - z0) * a, z0 + (z1 - z0) * b, -0.34, -0.29)


def arcata(c, r, zs, legno=False):
    """arco del cortile: vetrata moderna arretrata (o portone)."""
    arco(MC, c, zs, r + 0.30, r + 0.30, 0.30, -0.05, 0.015, n=14)
    m = IN if legno else VE
    prisma(m, contorno_arco(c, r + 0.03, PAV - 0.1, zs, 14), -0.44, -0.36)
    for x in (-r / 3, r / 3) if not legno else (0.0,):
        box(IN, c + x - 0.04, c + x + 0.04, PAV, zs + r * 0.9, -0.38, -0.30)
    box(IN, c - r, c + r, zs - 0.10, zs, -0.38, -0.30)


def pluviale(x, z1, z0=PAV + 0.1):
    tube(PL, (x, z0, 0.10), (x, z1, 0.10), 0.065, seg=6)
    wedge(PL, x - 0.17, x + 0.17, [(0.0, z1 - 0.05), (0.14, z1 - 0.05), (0.26, z1 + 0.32), (0.0, z1 + 0.32)])


def gronda(a, b, z, alto=0.0, sporto=0.12):
    """cornicetta delle ali, con il muretto sopra dove c'è."""
    corsa(MC, [(a, 0.0), (b, 0.0)], [(0.0, z - 0.16), (0.05, z - 0.13), (0.05, z - 0.08), (sporto, z - 0.03), (sporto, z + 0.03), (0.0, z + 0.06)], -0.35)
    if alto:
        box(CC, a, b, z, z + alto, -0.35, -0.02)
        box(SC, a, b, z + alto - 0.01, z + alto + 0.06, -0.40, 0.03)


def ala_sud():
    # --- fronte sul cortile
    with piano(0.0, CS, 1.0, -PEND):
        f = [(-16.05, 1.15, 6.05, 8.28), (-12.95, 1.15, 6.05, 8.28), (-8.22, 1.20, 6.03, 8.30), (-5.25, 1.16, 6.06, 8.31), (-1.33, 1.18, 6.04, 8.28), (6.29, 1.12, 5.98, 8.20)]
        ca, r, zs = -8.52, 1.15, 2.45
        porte = [(-16.2, 1.05, 2.95), (-1.22, 1.16, 3.23), (8.45, 1.00, 3.42)]
        vani = [vano(*q) for q in f] + [contorno_arco(ca, r, PAV - 0.2, zs, 14), vano(-13.0, 1.2, 1.55, 3.0), vano(-5.25, 1.15, 1.41, 3.17), vano(1.97, 0.85, 1.52, 2.76)]
        vani += [vano(c, w, PAV - 0.2, z) for c, w, z in porte]
        muro(CC, CE - 0.1, CO + 0.1, -0.3, ALI, vani)
        for q in f:
            finestra_corte(*q, ricca=q[0] == -8.22)
        arcata(ca, r, zs)
        for c, w, z in porte:
            porta_corte(c, w, z)
        box(MC, 8.45 - 0.75, 8.45 + 0.75, 3.62, 4.55, -0.05, 0.02)
        for c in (-13.0, -5.25):
            mostra(MC, c, 1.17, 1.48, 3.1, 0.10, 0.012)
            infisso(c, 1.17, 1.41, 3.17)
        box(BU, 1.5, 2.45, 1.45, 2.8, -0.40, -0.30)
        for k in range(8):                                 # persiana a stecche
            box(IN, 1.56, 2.38, 1.55 + 0.155 * k, 1.64 + 0.155 * k, -0.22, -0.10)
        box(IN, 1.93, 2.01, 1.52, 2.76, -0.20, -0.07)
        box(MC, 3.12, 4.18, PAV, 2.76, -0.05, 0.015)       # porta murata
        mostra(MC, 3.65, 0.86, PAV, 2.70, 0.11, 0.05)
        solido(BU, contorno_arco(9.55, 0.17, 1.35, 1.75, 6), [], -0.1, 0.004)
        archetti(CE + 0.05, CO - 0.05)
        gronda(CE, CO, ALI)
        pluviale(4.42, 10.4)
    # --- fronte sul cortile dietro: finestre in fila, passaggio, ascensore
    with dietro(SS):
        px2 = lambda v: ((36 + (v - 33) * 1.0218) - 880) * 0.0385
        c1 = [-px2(v) for v in (465, 530, 615, 702, 875, 950, 1037, 1117, 1197, 1275, 1350, 1475, 1575)]
        t = [(-6.75, 1.15), (-11.35, 1.10)]
        vani = [vano(c, 1.05, 6.35, 8.2) for c in c1] + [vano(c, w, 1.6, 3.0) for c, w in t] + [vano(-16.6, 1.55, 0.0, 3.0, True)]
        muro(EX, -SO, -SE_, -0.5, ALI, vani)
        for c in c1:
            finestra_corte(c, 1.05, 6.35, 8.2)
        for c, w in t:
            mostra(MC, c, w, 1.6, 3.0, 0.14, 0.03, 0.10)
            infisso(c, w, 1.6, 3.0)
        arco(MC, -16.6, 2.225, 1.0, 1.0, 0.22, -0.05, 0.03, n=12)
        prisma(IN, contorno_arco(-16.6, 0.80, -0.1, 2.225, 12), -0.44, -0.34)
        gronda(-SO, -SE_, ALI)
        # ascensore di vetro e intonaco
        box(IT, 1.0, 3.25, -0.5, 12.9, -0.1, 2.15)
        box(GA, 0.92, 3.33, 12.88, 13.0, -0.2, 2.23)
        for x in (-8.6, -21.5):
            pluviale(x, 10.6, 0.2)
    # --- testate
    with est(SE_):
        muro(EX, SS, CS + 0.4, 6.0, ALI, [vano(-40.3, 1.1, 7.6, 9.4)])
        finestra_corte(-40.3, 1.1, 7.6, 9.4)
        gronda(SS, CS + 0.4, ALI)
    with ovest(SO):
        muro(EX, 39.5, -SS, -0.5, ALI, [vano(42.95, 2.5, -0.3, 3.45, True, 12)])
        arco(MC, 42.95, 2.2, 1.53, 1.53, 0.28, -0.05, 0.03, n=14)
        prisma(PR, contorno_arco(42.95, 1.28, -0.2, 2.2, 14), -0.44, -0.34)
        for k in range(9):
            box(PR, 41.76 + 0.265 * k, 41.76 + 0.265 * k + 0.24, 0.0, 2.2, -0.36, -0.30)
        gronda(39.5, -SS, ALI)
    with piano(0.0, -39.5, 1, 0):
        muro(EX, WO - 0.1, SO, -0.5, ALI, [vano(28.3, 1.05, 6.35, 8.2)])
        finestra_corte(28.3, 1.05, 6.35, 8.2)
        gronda(WO, SO, ALI)
    # tetti
    box(GA, SE_ + 0.2, WO - 0.2, TETTO - 0.25, TETTO, -39.7, CS - 0.25)
    box(GA, SE_ + 0.2, SO - 0.2, TETTO - 0.25, TETTO, SS + 0.2, -39.7)
    box(MC, SE_ + 0.3, SO - 0.3, TETTO, TETTO + 0.28, -39.95, -39.65)


def ala_ovest():
    zc = ALI
    with est(CO):
        f = [(-28.2, 1.15, 5.98, 8.18), (-22.15, 1.15, 6.05, 8.20), (-17.0, 1.55, 5.15, 8.12), (-12.1, 1.15, 6.05, 8.20)]
        porte = [(-16.85, 1.15, 3.43), (-9.1, 1.05, 3.0)]
        archi = [(-26.62, 1.06, 2.60), (-23.74, 1.10, 2.58)]
        vani = [vano(*q) for q in f] + [contorno_arco(c, r, PAV - 0.2, z, 12) for c, r, z in archi] + [vano(c, w, PAV - 0.2, z) for c, w, z in porte] + [vano(-11.7, 1.2, 1.55, 3.05)]
        muro(CC, CS - 0.35, PS + 0.1, -0.3, zc, vani)
        for q in f:
            finestra_corte(*q, ricca=q[0] == -22.15)
        for c, r, z in archi:
            arcata(c, r, z)
        porta_corte(*porte[0], t=0.42), porta_corte(*porte[1])
        mostra(MC, -11.7, 1.2, 1.55, 3.05, 0.10, 0.012), infisso(-11.7, 1.2, 1.55, 3.05)
        box(IN, -17.75, -16.25, 5.18, 6.05, -0.16, -0.08)  # parapetto di assi
        solido(MC, contorno_arco(-29.95, 0.42, PAV, 2.85, 8), [], -0.05, 0.012)
        solido(MC, [(-20.5, 5.0), (-19.9, 5.0), (-19.7, 7.9), (-19.6, 9.0), (-20.2, 9.7), (-20.6, 9.5), (-20.4, 7.8)], [], -0.05, 0.010)   # rappezzo di malta
        # resto di un arco a denti di sega, accanto alla finestra grande
        for k in range(9):
            u = 0.10 + 0.115 * k
            x, z = -17.0 + 1.62 * math.cos(u) + 0.02, 6.25 + 1.75 * math.sin(u)
            prisma(MC, [(x - 0.09, z - 0.05), (x + 0.15, z + 0.015), (x - 0.09, z + 0.08)], -0.02, 0.075)
        archetti(CS - 0.2, PS - 0.05)
        gronda(CS - 0.3, PS, zc, 0.55)
        pluviale(CS - 0.10, 10.6)
    # --- via Castello: nessuna foto, aperture dal rilievo
    alte = (9.1, 13.4, 20.0, 25.5, 30.8, 36.6)
    for a, b, x in ((-PS, 14.9, WE), (14.9, 39.6, WO)):
        with ovest(x):
            f = [c for c in alte if a < c < b]
            g = [(c, 1.0, 2.1, 3.1) for c in (25.7, 30.8) if a < c < b]
            arcoli = [(c, w) for c, w in ((12.4, 2.3), (20.0, 1.5)) if a < c < b]
            muro(EX, a, b, -0.5, zc, [vano(c, 1.05, 6.05, 8.15) for c in f] + [vano(*q) for q in g] + [vano(c, w, -0.3, 3.2, True, 12) for c, w in arcoli])
            for c in f:
                finestra_corte(c, 1.05, 6.05, 8.15)
            for q in g:
                mostra(MC, *q, 0.12, 0.03), infisso(*q), grata(*q, -0.06, 0.17)
            for c, w in arcoli:
                arco(MC, c, 3.2 - w / 2, w / 2 + 0.25, w / 2 + 0.25, 0.25, -0.05, 0.03, n=12)
                prisma(PR, contorno_arco(c, w / 2 + 0.03, -0.2, 3.2 - w / 2, 12), -0.44, -0.34)
                n = round(w / 0.27)
                for k in range(n):
                    box(PR, c - w / 2 + w * k / n + 0.012, c - w / 2 + w * (k + 1) / n - 0.012, 0.0, 3.2 - w / 2, -0.36, -0.30)
            corsa(MC, [(a, 0.0), (b, 0.0)], [(0.0, 4.95), (0.05, 4.99), (0.05, 5.07), (0.0, 5.10)], -0.1)
            gronda(a, b, zc)
            pluviale(a + (2.75 if x == WE else 1.7), 10.6, 0.2)
    box(EX, WE - 0.3, WO, -0.5, zc, -15.3, -14.9)
    # tetti: verso il cortile la guaina rossa, verso la via il lastrico
    box(RO, CO + 0.3, 17.2, TETTO - 0.25, TETTO + 0.02, CS - 0.3, PS - 0.05)
    box(GA, 17.5, WO - 0.2, TETTO - 0.25, TETTO, -39.5, PS - 0.05)
    box(MC, 17.15, 17.55, TETTO - 0.25, TETTO + 0.32, CS - 0.3, PS)


def lucernario(x, d, z, l):
    box(IT, x - l, x + l, z - 0.05, z + 0.28, d - l, d + l)
    v = [kit.P(x + a * l * 0.92, z + 0.28, d + b * l * 0.92) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [kit.P(x, z + 0.28 + l * 0.5, d)]
    kit.add(IT, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])


def ala_est():
    """scuderia lunga e bassa su via Garibaldi, col tetto rosso e i lucernari."""
    with ovest(CE):
        muro(CC, -EN, -CS + 0.1, -0.3, ZE - 0.05, [vano(23.0, 1.15, PAV - 0.2, 2.9), contorno_arco(19.55, 0.75, PAV - 0.2, 2.5, 12), vano(15.0, 1.0, 3.6, 4.7), vano(27.5, 1.0, 3.6, 4.7)])
        porta_corte(23.0, 1.15, 2.9)
        arcata(19.55, 0.75, 2.5, True)
        for c in (15.0, 27.5):
            mostra(MC, c, 1.0, 3.6, 4.7, 0.14, 0.03), infisso(c, 1.0, 3.6, 4.7)
        gronda(-EN, -CS, ZE - 0.02)
    with est(EE):
        f = [(-40.1, 1.2, 2.5, 3.9), (-29.9, 1.2, 2.5, 3.9)]
        muro(EX, ES, EN, -0.5, ZE - 0.05, [vano(*q) for q in f])
        for q in f:
            mostra(MC, *q, 0.18, 0.03, 0.10), infisso(*q), grata(*q, -0.05, 0.17)
        gronda(ES, EN + 0.1, ZE - 0.02)
        for x in (-48.0, -34.5, -20.5):
            pluviale(x, 5.7, 0.2)
    with piano(0.0, EN, 1, 0):                              # testata che chiude il giardinetto accanto alla torre
        muro(TA, EE, CE, -0.5, 5.35, [])
        box(EX, EE, CE, 5.35, ZE, -0.45, -0.03)
        corsa(SC, [(EE, 0.0), (CE, 0.0)], [(0.0, 5.28), (0.08, 5.34), (0.08, 5.42), (0.0, 5.46)], -0.1)
    box(TA, EE, EE + 2.0, -0.5, ZE, EN - 0.1, -9.25)
    with dietro(ES):
        box(EX, -CE, -EE, ZF - 0.6, ZE, -0.45, 0.0)
        gronda(-CE, -EE, ZE - 0.02)
    with ovest(CE):
        box(EX, -SS - 0.2, -ES, ZF - 0.6, ZE, -0.45, 0.0)
    box(RO, EE + 0.35, CE - 0.35, ZE - 0.75, ZE - 0.45, ES + 0.35, EN - 0.35)
    for v in (863, 1128, 1390, 1670):
        lucernario(-26.55, (v - 2000) * 0.0389, ZE - 0.45, 0.85)


def rientra(pl, s):
    """contorno antiorario ristretto di s metri (orario: s negativo)."""
    out = []
    for (x0, y0), (x1, y1), (x2, y2) in zip(pl[-1:] + pl[:-1], pl, pl[1:] + pl[:1]):
        a, b = math.dist((x0, y0), (x1, y1)), math.dist((x1, y1), (x2, y2))
        n1, n2 = (-(y1 - y0) / a, (x1 - x0) / a), (-(y2 - y1) / b, (x2 - x1) / b)
        k = s / (1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((x1 + k * (n1[0] + n2[0]), y1 + k * (n1[1] + n2[1])))
    return out


def frantoio():
    """frantoio del 1845: muri lisci, tetto rosso a riquadri coi lucernari a piramide."""
    n = len(FRA)
    fori = {0: [(5.0, 1.1, 2.3, 3.4), (12.4, 1.1, 2.3, 3.4)], 5: [(9.0, 1.3, 2.2, 3.4), (22.6, 2.6, -0.2, 3.3), (27.3, 1.1, 1.8, 3.2)]}
    for i in range(6):                                     # i lati che si vedono, girando dalla via verso il cortile
        p, q = FRA[i], FRA[i + 1]
        with piano(*q, p[0] - q[0], p[1] - q[1]) if False else piano(*p, q[0] - p[0], q[1] - p[1]) if False else piano(*q, p[0] - q[0], p[1] - q[1]):
            l = math.dist(p, q)
            vv = [(l - c, w, a, b) for c, w, a, b in fori.get(i, [])] if i == 5 else fori.get(i, [])
            if i == 0:
                vv = [(20.9, 2.7, -0.2, 3.5)] + [(c, w, a, b) for c, w, a, b in vv]
            muro(EX, 0.0, l, -0.5, ZF, [vano(c, w, a, b, a < 0, 12) for c, w, a, b in vv])
            for c, w, a, b in vv:
                if a < 0:
                    arco(MC, c, b - w / 2, w / 2 + 0.28, w / 2 + 0.28, 0.28, -0.05, 0.03, n=14)
                    prisma(PR, contorno_arco(c, w / 2 + 0.03, a, b - w / 2, 12), -0.44, -0.34)
                    m = round(w / 0.27)
                    for k in range(m):
                        box(PR, c - w / 2 + w * k / m + 0.012, c - w / 2 + w * (k + 1) / m - 0.012, 0.0, b - w / 2, -0.36, -0.30)
                else:
                    mostra(MC, c, w, a, b, 0.16, 0.03, 0.10), infisso(c, w, a, b), grata(c, w, a, b, -0.05, 0.17)
            gronda(0.0, l, ZF - 0.02)
    lastra(RO, rientra(FRA[::-1], -0.3), ZF - 0.55, ZF - 0.30)
    t = lambda x, y: ((x - 880) * 0.0385 + 0.05, (y - 2000) * 0.0389)
    for a, b in ((t(75, 360), t(710, 360)), (t(388, 80), t(388, 360)), (t(392, 563), t(722, 563)), (t(392, 563), t(392, 640))):
        x0, x1, d0, d1 = min(a[0], b[0]) - 0.12, max(a[0], b[0]) + 0.12, min(a[1], b[1]) - 0.12, max(a[1], b[1]) + 0.12
        box(MC, x0, x1, ZF - 0.4, ZF - 0.05, d0, d1)
    for x, y in ((233, 183), (368, 183), (573, 323), (232, 323), (350, 310), (230, 459), (363, 459), (570, 459), (299, 595), (437, 610), (570, 610), (437, 750), (572, 750)):
        lucernario(*t(x, y), ZF - 0.30, 0.55)


def cortili():
    # cortile grande, in leggera salita dall'androne
    box(PV, CE - 0.4, CO + 0.4, -0.3, PAV, CS - 0.6, -9.9)
    box(PV, -7.2, CO + 0.2, -0.3, PAV, -9.92, -6.8)
    box(PV, 3.3, CO + 0.2, -0.3, PAV, -7.9, -6.0)
    for x0, x1, a, b in ((-7.2, 3.6, -6.8, -3.38), (-2.1, 2.85, -3.38, -0.80)):
        z = lambda d: 0.05 + (PAV - 0.05) * (-0.8 - d) / 6.0
        wedge(PV, x0, x1, [(a, -0.3), (b, -0.3), (b, z(b)), (a, z(a))])
    box(GR, -RP, RP, -0.3, 0.05, -0.82, 0.10)
    # cortile dietro l'ala sud, chiuso da muri
    lastra(PV, [(-5.6, -60.2), (31.2, -63.4), (31.2, -46.0), (-5.2, -46.0)], -0.3, 0.05)
    for p, q in (((31.35, -63.4), (-5.7, -60.0)), ((31.35, -46.0), (31.35, -63.4))):
        with piano(*q, p[0] - q[0], p[1] - q[1]):
            l = math.dist(p, q)
            box(EX, 0.0, l, -0.5, 3.1, -0.35, 0.0)
            box(MC, 0.0, l, 3.08, 3.2, -0.42, 0.07)
    box(EX, 30.6, 31.35, -0.5, 3.1, -46.35, -46.0)
    for x0, x1 in ((4.7, 14.9), (17.5, 27.9)):
        box(MC, x0 - 0.18, x1 + 0.18, -0.2, 0.32, -53.5, -49.0)
        box(ER, x0, x1, 0.0, 0.40, -53.3, -49.2)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni: scatole semplici e invisibili; il portale e l'arco dei gradini restano aperti."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    z0 = -0.5
    v = [kit.P(x, z, d) for z, x0, x1, a, b in ((z0, BE, BW, BS, BN), (ZTORO, TE, TW, TSU, TN)) for x, d in ((x0, a), (x1, a), (x1, b), (x0, b))]
    kit.add(TS, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    box(TA, TE, TW, ZTORO, ZT, TSU, TN)
    box(TA, TE, -16.6, ZT, 20.15, TSU, -4.45)
    # muro del portale, androne, terrazza
    for a, b in ((-8.0, -RP), (RP, 3.6)):
        box(PO, a, b, z0, 7.6, -0.80, 0.0)
    for s in (-1, 1):
        box(PO, *sorted((s * 1.95, s * 2.88)), z0, 5.9, 0.0, 0.46)
    box(PO, -RP, RP, 4.0, 7.6, -0.80, 0.0)
    box(CC, -4.64, -1.95, z0, 6.45, -3.40, -0.8)
    box(CC, 2.72, 3.6, z0, 6.45, -3.40, -0.8)
    box(CC, -8.0, 2.8, 5.3, 6.45, -3.40, -0.8)
    box(CC, -8.0, 3.5, 6.45, 7.1, -3.40, -3.05)
    # palazzo e ali
    lastra(PA, [(PE, PS), (PW, PS), (PW, 1.30), (24.70, 1.92), (PE, 1.2)], z0, ZP)
    box(PA, 2.80, PE + 0.1, z0, Z1, -0.8, 1.18)
    kit_gradini()
    lastra(EX, [(CO, CS - 0.31), (WO, -39.5), (WO, -14.9), (WE, -14.9), (WE, PS), (CO, PS)], z0, ALI + 0.4)
    lastra(EX, [(SE_, SS), (SO, SS), (SO, -39.5), (WO, -39.5), (CO, CS - 0.31), (SE_, CS + 0.56)], z0, ALI)
    box(EX, EE, CE, z0, ZE, ES, EN)
    box(TA, EE, EE + 2.0, z0, ZE, EN, -9.25)
    lastra(EX, FRA[::-1], z0, ZF)
    box(IT, -3.25, -1.0, z0, 12.9, SS - 2.15, SS)
    # pavimenti, gradini, muri del cortile dietro
    cortili()
    gradini()
    sol(False)
    scultura._COLL["add"] = vera


def kit_gradini():
    """gradini della porticina: una rampa sola, che non fermi chi passa rasente."""
    with piano(0.0, 1.084, 1.0, 0.0336):
        wedge(GR, 12.4, 14.9, [(-0.05, -0.3), (1.0, -0.3), (1.0, 0.0), (0.30, 0.42), (-0.05, 0.42)])


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    scultura.figure(), scultura.santi()
    S.update(lesena=scultura.leggera("capitello_lesena", 1200), stemma=scultura.leggera("stemma", 900), testina=scultura.leggera("testina", 500))
    torre()
    portale()
    androne()
    palazzo()
    ala_sud()
    ala_ovest()
    ala_est()
    frantoio()
    cortili()
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.80
    ob["lod1_fermi"] = ",".join((TS, TA, TC, TP, PA, CC, EX, GA, RO, PV, GR, VE, BU, IT, ER))
    ob["lod1_via"] = ",".join((FI, FE, ME))
    if not bozza:
        occhi = [(x, y, 2.2) for x, y in ((-14, 14), (-14, 0), (-14, -6), (-4, 10), (-4, -2), (0, -10), (0, -14), (7, 9), (7, 0), (7, -9), (0.4, -18), (0.4, -22), (-5.5, -13))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("galatone_ca_", 1450, {
        TS: ("conci", 256, 10, 6, 0.17, 1.28, 0.05), TA: ("conci", 256, 10, 6, 0.13, 1.14, 0.04, 0.05), TC: ("conci", 256, 9, 5, 0.06, 1.16, 0.05), TP: rumore(0.07, 0.003),
        PA: ("conci", 256, 9, 5, 0.045, 1.10, 0.06), PO: ("conci", 256, 7, 4, 0.06, 0.86, 0.12), MO: rumore(0.09, 0.008), SC: rumore(0.18, 0.03), FI: rumore(0.09, 0.004), ME: rumore(0.10, 0.010),
        CC: ("conci", 256, 13, 8, 0.10, 1.07, 0.03, 0.04), MC: rumore(0.07, 0.008), EX: ("conci", 256, 10, 5, 0.06, 1.08, 0.07), GA: ("conci", 128, 5, 5, 0.06, 0.90, 0.10), RO: ("conci", 128, 4, 4, 0.05, 0.92, 0.12),
        PV: ("conci", 128, 5, 4, 0.07, 0.84, 0.08), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.12), LE: rumore(0.10, 0.01), PR: rumore(0.10, 0.01), IN: rumore(0.08, 0.0), VE: rumore(0.10, 0.0),
        BU: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), PL: rumore(0.05, 0.0), IT: rumore(0.05, 0.004), ER: rumore(0.25, 0.05)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
