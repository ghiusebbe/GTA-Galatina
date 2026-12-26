"""
Torre Sant'Isidoro (Nardò, Cinquecento): torre quadrata con la scarpa alta intonacata di rosa, due cordoni, il coronamento a beccatelli e merli bassi, una
torretta sull'angolo e lo scalone su un arco; accanto, la casa bassa. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/torresantisidoro_torre.blend --python Modelli/torresantisidoro_torre.py [-- bozza]
    blender -b Modelli/torresantisidoro_torre.blend --python Tools/blender_landmark.py -- esporta

Misure da una foto risolta, dal prospetto e dalla pianta in scala e dalle foto aeree (Tools/sorgenti/torresantisidoro_torre/); fonti e stime in LEGGIMI.md.
Unità: metri; la facciata è quella dello scalone, a est: x a destra di chi la guarda (= nord), d verso chi guarda (= est), 0 = centro della pianta, a terra.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intonaco as it  # noqa: E402
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from galatone_crocifisso import prisma, quattro  # noqa: E402
from kit import ball, box, tube, wedge  # noqa: E402
from roccia import distanza, liscio  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torresantisidoro_torre"
m = tc.materiali("isid_", {
    "PO": (0.765, 0.645, 0.55), "PE": (0.665, 0.54, 0.455), "PI": (0.645, 0.575, 0.49), "PN": (0.625, 0.56, 0.48), "PC": (0.71, 0.64, 0.55), "PR": (0.595, 0.53, 0.45),
    "MO": (0.52, 0.45, 0.37), "SC": (0.66, 0.58, 0.49), "CI": (0.665, 0.585, 0.49), "SL": (0.66, 0.61, 0.53), "LA": (0.685, 0.635, 0.56), "SE": (0.80, 0.77, 0.71),
    "BU": (0.10, 0.09, 0.08), "LE": (0.33, 0.24, 0.17), "FE": (0.33, 0.33, 0.32), "VI": (0.17, 0.205, 0.115), "VF": (0.315, 0.365, 0.205), "RO": (0.60, 0.56, 0.42),
    "CE": (0.70, 0.675, 0.61), "BI": (0.70, 0.65, 0.57), "SD": (0.705, 0.565, 0.485), "CO": (0.31, 0.255, 0.20), "VE": (0.375, 0.415, 0.215), "GH": (0.765, 0.70, 0.59),
    "TE": (0.725, 0.645, 0.555), "RS": (0.47, 0.47, 0.27), "RF": (0.30, 0.42, 0.36)})
SF = "isid_sfumato"                                        # a mezza strada fra il rosa e il grigio della scarpa
kit.COLORS[SF] = (0.705, 0.61, 0.52)
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (m.SC, m.SD, SF, m.VE, m.GH, m.RO)
kit.TILE.update({k: 3.0 for k in m.MURI + (m.SC, m.SD, m.PR, m.TE, m.BI, SF)})

QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
H = 6.55                                                   # mezzo lato dei muri sopra il primo cordone
Z1, Z2, Z3 = 6.72, 10.85, 14.92                            # i tre cordoni
ZT, ZS, ZM = 15.05, 15.36, 16.16                           # terrazzo, davanzale dei merli, cima dei merli sotto il cordoncino
OP, OQ, W = 0.25, 0.68, 0.64                               # aggetto del parapetto e delle caditoie, mezza caditoia
PENDE, PIEDE = 0.215, 0.45                                 # scarpa per metro, cima dello zoccolo
GIU = -1.3
T = tc.Torre(m, H, 0.0, Z1, Z3, 1569)
caso = random.Random(1569)
FACCE = quattro(0.0, 0.0, H, H)                            # 0 est (scalone), 1 nord, 2 ovest (mare), 3 sud
esce = lambda z: max(0.0, 0.10 + PENDE * (Z1 - 0.10 - z)) if z < Z1 - 0.01 else 0.0

PORTA = (-0.60, 0.72, 6.74, 9.47)                          # (u0, u1, z0, z1) sulla faccia
NICCHIE = {3: (-0.50, 0.63), 1: (-1.15, 0.05), 2: (0.45, 1.55)}
NZ = (6.92, 10.42)
FINESTRE = {0: [(5.63, 6.17, 12.27, 12.80)], 3: [(3.22, 3.70, 8.02, 8.86)], 1: [(3.18, 3.42, 8.00, 8.80), (-5.55, -5.10, 9.40, 10.10)], 2: []}


# ---- muri ------------------------------------------------------------------------------------------------------------------
def muri():
    for k, (telaio, h) in enumerate(FACCE):
        a, b = it.rumore(20 + k, 1.6, 1.3), it.rumore(30 + k, 0.8, 0.5)
        vani = list(FINESTRE[k]) + ([PORTA] if k == 0 else [(*NICCHIE[k], *NZ)])
        # fra i due cordoni: pietra rosata, mangiata a chiazze appena sopra il primo cordone
        rosso = lambda u, z: 0.9 * b(u, z) - 0.15 - 1.1 * np.abs(z - 7.35)
        grigio = lambda u, z: z - 9.7 + 1.7 * a(u, z)
        sotto = [v for v in vani if v[3] < Z2]
        it.pelle(telaio, lambda z: -h, lambda z: h, Z1 - 0.05, Z2, lambda z: 0.0,
                 lambda u, z: np.where(rosso(u, z) > 0, m.PE, np.where(grigio(u, z) > 0, m.PN, m.SC)), (rosso, grigio), sotto, 0.50, seme=40 + k)
        chiaro = lambda u, z: -1.15 + 1.1 * a(u, z) + 0.5 * b(u, z)              # sopra il secondo: grigia, con qualche chiazza rosata
        it.pelle(telaio, lambda z: -h, lambda z: h, Z2, Z3 - 0.02, lambda z: 0.0,
                 lambda u, z: np.where(chiaro(u, z) > 0, m.SC, m.PN), (chiaro,), [v for v in vani if v[2] > Z2], 0.50, seme=50 + k)
        for v in FINESTRE[k]:
            finestrina(telaio, v)
        if k:
            nicchia(telaio, (*NICCHIE[k], *NZ), k)
    # cordoni tondi, consumati
    corsa(m.MO, T.giro(), tc.tondo(0.05, Z1, 0.135, 6), -0.1)
    corsa(m.MO, T.giro(), tc.tondo(0.01, Z2, 0.125, 6), -0.1)


def finestrina(telaio, v):
    it.vano(telaio, *v, lambda z: 0.0, -0.45, m.SC, None)
    kit.frame[:] = telaio
    u0, u1, z0, z1 = v
    box(m.FE, u0 + 0.05, u1 - 0.05, z0 + 0.05, z1 - 0.05, -0.32, -0.30)
    for a, b, p, q in ((u0, u0 + 0.05, z0, z1), (u1 - 0.05, u1, z0, z1), (u0 + 0.05, u1 - 0.05, z0, z0 + 0.05), (u0 + 0.05, u1 - 0.05, z1 - 0.05, z1)):
        box(m.LE, a, b, p, q, -0.34, -0.27)
    box(m.CI, u0 - 0.10, u1 + 0.10, z1 + 0.32, z1 + 0.37, -0.05, 0.015)
    kit.frame[:] = QUADRO


def nicchia(telaio, v, k):
    """il vano alto e stretto in mezzo a ogni lato: murato in alto, con una crepa, e la finestra sotto."""
    u0, u1, z0, z1 = v
    f = -0.40
    it.vano(telaio, u0, u1, z0, z1, lambda z: 0.0, f, m.SC, None)
    kit.frame[:] = telaio
    a, b, p, q = u0 + 0.02, u1 - 0.30, 7.42, 8.52            # la finestra
    for x0, x1, y0, y1, mat in ((u0, u1, q, z1, m.SC), (u0, a, p, q, m.SC), (b, u1, p, q, m.SC), (u0, u1, z0, p, m.PC)):
        it.quadro(mat, (x0, y0, f), (x1, y0, f), (x1, y1, f), (x0, y1, f))
    for x0, x1, y0, y1 in ((a, a, p, q), (b, b, p, q)):
        s = 1 if x0 == a else -1
        r = [(x0, y0, f), (x0, y0, f - 0.25), (x0, y1, f - 0.25), (x0, y1, f)]
        it.quadro(m.PC, *(r if s > 0 else r[::-1]))
    it.quadro(m.PC, (a, p, f), (b, p, f), (b, p, f - 0.25), (a, p, f - 0.25))
    it.quadro(m.PC, (a, q, f - 0.25), (b, q, f - 0.25), (b, q, f), (a, q, f))
    box(m.FE, a, b, p, q, f - 0.27, f - 0.20)
    for x0, x1, y0, y1 in ((a, a + 0.06, p, q), (b - 0.06, b, p, q), (a + 0.06, b - 0.06, p, p + 0.06), (a + 0.06, b - 0.06, q - 0.06, q), (a + 0.06, b - 0.06, (p + q) / 2 - 0.02, (p + q) / 2 + 0.02)):
        box(m.LE, x0, x1, y0, y1, f - 0.21, f - 0.15)
    x, w = (u0 + u1) / 2 - 0.12, (0.02, 0.085, 0.06, 0.075, 0.10, 0.09)
    zz = [z1 - 1.55 + 1.5 * i / 5 for i in range(6)]       # la crepa: un vecchio condotto scoperto
    c = [x + 0.03 * math.sin(i * 1.9 + k) for i in range(6)]
    prisma(m.BU, [(p - q / 2, z) for p, q, z in zip(c, w, zz)][::-1] + [(p + q / 2, z) for p, q, z in zip(c, w, zz)], f - 0.02, f + 0.008)
    kit.frame[:] = QUADRO


def scarpa():
    """il piede a scarpa: intonaco rosa, grigio in alto dove si è consumato, rosso a chiazze dove è caduto, rappezzi di cemento. La faccia di sud è come nella
    foto; le altre hanno le stesse macchie, in posti diversi."""
    for k, (telaio, h) in enumerate(FACCE):
        a, b, c = it.rumore(60 + k, 1.4, 0.9), it.rumore(70 + k, 1.0, 0.8), it.rumore(80 + k, 1.0, 0.7)
        g = random.Random(k * 7 + 5)
        su0, picco, cu, cz = (4.05, 1.3, 1.3, 1.15) if k == 3 else (g.uniform(3.6, 4.6), g.uniform(-0.8, 1.2), g.uniform(-3, 3), g.uniform(0.7, 1.3))
        s = 1 if k == 3 else g.choice((-1, 1))
        grigio = lambda u, z: (z - su0 - picco * np.exp(-((u - 1.2 * s) / 1.1) ** 2)) + 0.75 * a(u, z)
        mezzo = lambda u, z: grigio(u, z) + 0.60 + 0.45 * b(u, z)
        rosso = lambda u, z: np.minimum(2.35 - z, -2.7 - u * s) + 0.45 * a(u, z)
        via = lambda u, z: np.maximum(1 - ((u - cu) / 3.9) ** 2 - ((z - cz) / 2.0) ** 2, 0.9 - ((u + 3.7 * s) / 1.1) ** 2 - ((z - 1.0) / 0.9) ** 2) + 0.6 * b(u, z)
        toppa = lambda u, z: np.minimum(1 - ((u - cu + 0.6) / 3.0) ** 2 - ((z - cz + 0.1) / 1.5) ** 2 + 0.95 * c(u, z), via(u, z) - 0.12)
        filo = lambda u, z: z - 6.30 + 0.12 * b(u, z)      # una striscia chiara sotto il cordone

        def scelta(u, z):
            r = np.full(len(u), m.PO, object)
            r[mezzo(u, z) > 0] = SF
            r[grigio(u, z) > 0] = m.PI
            r[rosso(u, z) > 0] = m.SD
            r[(via(u, z) > 0) & (grigio(u, z) <= 0)] = m.PE
            r[(toppa(u, z) > 0) & (grigio(u, z) <= 0)] = m.PC
            r[filo(u, z) > 0] = m.PO
            return r
        it.pelle(telaio, lambda z: -h - esce(z), lambda z: h + esce(z), GIU, Z1 - 0.05, esce, scelta, (grigio, mezzo, rosso, via, toppa, filo), (), 0.45, onda=0.022, seme=90 + k)
    p = T.giro(esce(PIEDE))
    corsa(m.TE, p, [(0.27 + 0.0, GIU), (0.27, 0.30), (0.22, PIEDE - 0.04), (0.02, PIEDE)], -0.4)


# ---- coronamento -----------------------------------------------------------------------------------------------------------
# merli per faccia (u0, u1, feritoie); sull'angolo di sud-ovest (sud a sinistra, ovest a destra) sale la torretta
TX, TD = -2.30, -2.15                                      # la torretta: da x = -H-OP a TX, da d = -H-OP a TD
MERLI = {0: ((-6.8, -4.02, (-5.4,)), (-3.22, -W, (-1.95,)), (W, 3.18, (1.92,)), (3.95, 6.8, (5.2,))),
         3: ((TD + 0.24, TD + 0.25, ()), (-1.20, -W, ()), (W, 3.40, (1.92,)), (4.04, 6.8, (5.11,))),
         1: ((-6.8, -4.0, (-5.2,)), (-3.3, -W, (-1.95,)), (W, 3.3, (1.95,)), (4.0, 6.8, (5.2,))),
         2: ((-6.8, -4.0, (-5.2,)), (-3.3, -W, (-1.95,)), (W, 1.55, ()))}


def cimasa(u0, u1, z, da, a):
    """il cordoncino sopra i merli: tondo davanti, in pezzi disuguali e consumati."""
    x = u0
    while x < u1 - 0.02:
        y = min(x + caso.uniform(0.45, 0.95), u1)
        if u1 - y < 0.25:
            y = u1
        q, r = caso.uniform(-0.02, 0.015), 0.085 + caso.uniform(-0.012, 0.008)
        wedge(m.MO, x + 0.004, y - 0.004, [(da, z - 0.02), (a, z - 0.02), (a + 0.8 * r, z + 0.02 * r), (a + r, z + r), (a + 0.7 * r, z + 1.7 * r + q), (a - 0.05, z + 2 * r + q), (da, z + 1.9 * r + q)])
        x = y


def corona():
    for k, h in T.quattro():
        e = OP if k % 2 == 0 else OP - 0.01                # i lati si incrociano sugli angoli: due aggetti appena diversi
        torretta_qui = {3: (-7.0, TD), 2: (-TX, 7.0)}.get(k)
        cad = [(-W, W)]
        for a, b in ((-h - e, -W), (W, h + e)):
            box(m.PR, a, b, Z3 - 0.02, ZS, -0.42, e)
        for i in range(16):                                # beccatelli
            x = (W + 0.36 + 0.745 * (i // 2)) * (1 if i % 2 else -1)
            if abs(x) < 6.3:
                T.mensola(x + caso.uniform(-0.02, 0.02), 0.125, 14.42, Z3 - 0.06, e - 0.02, m.CI)
        # caditoia sul mezzo: due mensoloni a tre lobi, la cassa e il cappello più alto dei merli
        box(m.PR, -W, W, Z3 + 0.02, ZM + 0.14, OQ - 0.26, OQ)
        for s in (-1, 1):
            box(m.PR, *sorted((s * W, s * (W - 0.22))), Z3 + 0.02, ZM + 0.14, -0.40, OQ - 0.26)
            for z0, z1, sp in ((13.52, 13.98, 0.26), (13.93, 14.42, 0.46), (14.36, Z3 - 0.05, OQ - 0.03)):
                T.mensola(s * (W - 0.13), 0.13, z0, z1, sp, m.CI)
        box(m.PR, -W + 0.22, W - 0.22, ZS + 0.10, ZM + 0.14, -0.40, OQ - 0.26)
        box(m.BU, -W + 0.26, W - 0.26, 13.90, ZS + 0.10, -0.02, 0.034)
        linea = [(-W - 0.02, -0.40), (-W - 0.02, OQ), (W + 0.02, OQ), (W + 0.02, -0.40)]
        corsa(m.MO, linea, tc.tondo(-0.02, ZM + 0.20, 0.085, 6), -0.05)
        box(m.MO, -W - 0.01, W + 0.01, ZM + 0.13, ZM + 0.275, -0.42, OQ - 0.01)
        # il cordone del parapetto gira attorno alla caditoia
        corsa(m.MO, T.linea(h, e, OQ, cad), tc.tondo(0.0, Z3, 0.10, 6), -0.06)
        ball(m.MO, h + e, Z3, e, 0.104, 8)
        for u0, u1, feri in MERLI[k]:
            if u1 - u0 < 0.3:
                continue
            u0, u1 = max(u0, -h - e), min(u1, h + e)
            orli = [u0] + [q for f in feri for q in (f - 0.05, f + 0.05)] + [u1]
            for a, b in zip(orli[::2], orli[1::2]):
                box(m.PR, a, b, ZS - 0.01, ZM, -0.42, e)
                cimasa(a - (0.02 if a == u0 else 0), b + (0.02 if b == u1 else 0), ZM, -0.44, e + 0.01)
        for a, b in ((-h - e, -W), (W, h + e)):            # il davanzale consumato fra i merli
            x = a
            while x < b - 0.05:
                y = min(x + caso.uniform(0.3, 0.6), b)
                if not any(p - 0.02 < (x + y) / 2 < q + 0.02 for p, q, _ in MERLI[k]) and not (torretta_qui and torretta_qui[0] < (x + y) / 2 < torretta_qui[1]):
                    box(m.PR, x + 0.004, y - 0.004, ZS - 0.02, ZS + caso.uniform(0.015, 0.075), -0.40, e - 0.012)
                x = y
    for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1)):      # mensola d'angolo, di sbieco
        a = H - 0.05
        v = [kit.P(s * (a + p), z, t * (a + q)) for z, r in ((14.38, 0.10), (14.52, 0.22), (14.68, 0.27), (Z3 - 0.06, 0.28)) for p, q in ((0, 0), (r, 0), (r, r), (0, r))]
        kit.add(m.CI, v, [[3, 2, 1, 0], [12, 13, 14, 15]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(3) for i in range(4)])
    box(m.PC, -H + 0.35, H - 0.35, Z3 - 0.5, ZT - 0.04, -H + 0.35, H - 0.35)
    lastra(m.LA, [(-H + 0.40, -H + 0.40), (H - 0.40, -H + 0.40), (H - 0.40, H - 0.40), (-H + 0.40, H - 0.40)], ZT - 0.10, ZT)


def muro(telaio, u0, u1, z0, z1, fori, d0, d1, mat):
    """muro dritto coi suoi vani, a blocchi che non si sovrappongono."""
    kit.frame[:] = telaio
    zz = sorted({z0, z1} | {q for f in fori for q in f[2:4]})
    for a, b in zip(zz, zz[1:]):
        orli = [u0] + sorted(q for f in fori if f[2] < (a + b) / 2 < f[3] for q in f[:2]) + [u1]
        for p, q in zip(orli[::2], orli[1::2]):
            box(mat, p, q, a, b, d0, d1)
    kit.frame[:] = QUADRO


def torretta():
    """la torretta sull'angolo verso il mare: a filo del parapetto, col cordone al piede; una finestra a sud, una porticina verso il terrazzo."""
    o, z0, z1, s = H + OP - 0.07, ZM + 0.13, 19.28, 0.48
    # sotto il cordone il parapetto sale pieno
    for telaio, u0, u1 in ((FACCE[3][0], -H - OP + 0.42, TD), (FACCE[2][0], -TX, H + OP)):
        kit.frame[:] = telaio
        box(m.PR, u0, u1, ZS - 0.01, ZM, -0.42, OP - (0.01 if telaio is FACCE[3][0] else 0.0))
        kit.frame[:] = QUADRO
    corsa(m.MO, [(TX + 0.22, -H - OP), (-H - OP, -H - OP), (-H - OP, TD + 0.24)], tc.tondo(0.0, ZM + 0.07, 0.10, 6), -0.30)
    sud, ovest = [-o, 0.0, 0.0, -1.0, -1.0, 0.0], [0.0, o, -1.0, 0.0, 0.0, 1.0]
    nord, est = [TX, 0.0, 0.0, 1.0, 1.0, 0.0], [0.0, -TD, 1.0, 0.0, 0.0, -1.0]
    fin, porta = (-4.76, -4.22, 16.98, 17.86), (-3.35, -2.95 + 0.42, ZT, ZT + 1.95)
    muro(sud, -o, TD, z0, z1, [fin], -s, 0.0, m.PR)
    muro(ovest, -TX, o - s, z0, z1, [], -s, 0.0, m.PR)
    muro(nord, -TD, o - s, ZT - 0.05, z1, [], -s, 0.0, m.PR)
    muro(est, -o + s, TX - s, ZT - 0.05, z1, [(porta[0] - 0.55, porta[1] - 0.55, porta[2] - 0.05, porta[3])], -s, 0.0, m.PR)
    box(m.BU, -o + s + 0.30, -o + s + 0.34, ZT, z1 - 0.3, -o + s + 0.02, TD - s - 0.02)
    lastra(m.LA, [(-o + 0.03, -o + 0.03), (TX - 0.03, -o + 0.03), (TX - 0.03, TD - 0.03), (-o + 0.03, TD - 0.03)], z1 - 0.12, z1 + 0.045)
    # la buca della scala e un comignolo sul terrazzo
    box(m.PR, 1.9, 2.5, ZT - 0.02, ZT + 0.75, 2.6, 3.1)
    box(m.LA, 1.82, 2.58, ZT + 0.75, ZT + 0.84, 2.52, 3.18)


# ---- scalone ---------------------------------------------------------------------------------------------------------------
SX, SP = 1.13, 0.26                                        # mezza larghezza dello scalone, spessore dei parapetti
FILO = [(6.50, 7.58), (7.92, 7.55), (11.10, 5.20), (12.25, 5.20), (15.00, 3.13), (16.32, 3.13), (19.90, 0.98)]     # cima dei parapetti (d, z)
RAMPE = [(7.92, 11.10, 6.70, 4.35), (12.25, 15.00, 4.35, 2.28), (16.32, 19.86, 2.28, 0.16)]                      # (da d, a d, da z, a z)
ARCO = (13.30, 1.55, 1.08)                                 # centro, raggio e imposta dell'arco


def scala():
    c, r, zi = ARCO
    arco = [(c - r, GIU), (c - r, zi)] + [(c - r * math.cos(math.pi * i / 12), zi + r * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(c + r, zi), (c + r, GIU)]
    kit.frame[:] = [0.0, 0.0, 0.0, -1.0, -1.0, 0.0]        # u = d; il piano guarda a sud: d del piano = -x
    fianco = [(6.50, GIU)] + arco + [(19.90, GIU)] + FILO[::-1]
    for a, b in ((-SX, -SX + SP), (SX - SP, SX)):
        prisma(m.TE, fianco, a, b)
    sotto = [(6.50, 6.45), (7.92, 6.45), (11.10, 4.08), (12.25, 4.08), (15.0, 2.03), (16.32, 2.03), (19.60, 0.05), (19.60, GIU)]
    prisma(m.TE, [(6.50, GIU)] + arco + sotto[::-1], -SX + SP, SX - SP)
    for a, b in ((-SX, -SX + SP), (SX - SP, SX)):          # copertina dei parapetti
        for (d0, z0), (d1, z1) in zip(FILO, FILO[1:]):
            prisma(m.SL, [(d0, z0 - 0.02), (d1 + 0.005, z1 - 0.02), (d1 + 0.005, z1 + 0.055), (d0, z0 + 0.055)], a - 0.025, b + 0.025)
    kit.frame[:] = QUADRO
    w = SX - SP
    for x0, x1, z, d0, d1 in ((-w, w, 6.70, 6.40, 7.92), (-w, w, 4.35, 11.10, 12.25), (-w, w, 2.28, 15.0, 16.32)):
        box(m.SL, x0, x1, z - 0.30, z, d0, d1 + 0.02)
    for d0, d1, z0, z1 in RAMPE:
        n = round((z0 - z1) / 0.17)
        for i in range(1, n):
            z, a, b = z0 - (z0 - z1) * i / n, d0 + (d1 - d0) * (i - 1) / (n - 1), d0 + (d1 - d0) * i / (n - 1)
            box(m.SL, -w, w, z - 0.30, z, a, b + 0.02)
    # la porta: riquadro, due ante di legno chiuse
    telaio = FACCE[0][0]
    it.vano(telaio, *PORTA, lambda z: 0.0, -0.45, m.SC, None)
    kit.frame[:] = telaio
    u0, u1, z0, z1 = PORTA
    for a, b in ((u0 + 0.01, (u0 + u1) / 2 - 0.008), ((u0 + u1) / 2 + 0.008, u1 - 0.01)):
        box(m.LE, a, b, z0, z1 - 0.01, -0.42, -0.34)
        for p, q in ((z0 + 0.12, z0 + 0.95), (z0 + 1.08, z0 + 1.80), (z0 + 1.92, z1 - 0.13)):
            box(m.LE, a + 0.09, b - 0.09, p, q, -0.35, -0.315)
    box(m.BU, u0, u1, z0, z1, -0.45, -0.41)
    box(m.CI, u0 - 0.24, u1 + 0.24, z1 - 0.006, z1 + 0.30, -0.10, 0.02)
    kit.frame[:] = QUADRO


# ---- la casa accanto e il palo ---------------------------------------------------------------------------------------------
CASA, ALA, ZC = [(8.62, 4.1), (8.62, 13.1), (8.62, 18.5), (14.1, 18.5), (14.1, 1.6), (9.95, 1.6)], (4.65, 8.62, 13.1, 18.5), 3.95


def vetrata(telaio, u0, u1, z0, z1, persiana=True):
    """finestra di una casa comune: soglia, telaio, vetro scuro e persiane verdi aperte."""
    kit.frame[:] = telaio
    box(m.BU, u0, u1, z0, z1, -0.06, 0.006)
    for a, b, p, q in ((u0 - 0.03, u0 + 0.05, z0, z1), (u1 - 0.05, u1 + 0.03, z0, z1), (u0 + 0.05, u1 - 0.05, z1 - 0.06, z1 + 0.02), ((u0 + u1) / 2 - 0.03, (u0 + u1) / 2 + 0.03, z0, z1 - 0.06)):
        box(m.CE, a, b, p, q, -0.02, 0.03)
    box(m.SL, u0 - 0.10, u1 + 0.10, z0 - 0.06, z0, -0.02, 0.10)
    if persiana:
        w = (u1 - u0) / 2
        for a, b in ((u0 - 0.04 - w, u0 - 0.04), (u1 + 0.04, u1 + 0.04 + w)):
            box(m.RF, a, b, z0, z1, 0.0, 0.045)
            for i in range(int((z1 - z0) / 0.16)):
                box(m.RF, a + 0.05, b - 0.05, z0 + 0.06 + 0.16 * i, z0 + 0.15 + 0.16 * i, 0.04, 0.058)
    kit.frame[:] = QUADRO


def casa():
    """la casa bassa a nord dello scalone: pianta dalle foto aeree, facciate stimate (nella foto se ne vede solo una finestrella)."""
    lastra(m.BI, [(x, d) for x, d in CASA], GIU, ZC)
    x0, x1, d0, d1 = ALA
    box(m.BI, x0, x1 + 0.02, GIU, ZC - 0.35, d0, d1)
    for p, z in ((CASA + CASA[:1], ZC), ([(x1, d0), (x0, d0), (x0, d1), (x1, d1)][::-1], ZC - 0.35)):        # muretti del tetto
        q = p[::-1]
        corsa(m.BI, q, [(0.0, z - 0.02), (0.035, z), (0.035, z + 0.10), (0.0, z + 0.32)], -0.18)
    lastra(m.LA, [(8.8, 4.3), (8.8, 18.3), (13.9, 18.3), (13.9, 1.8), (10.0, 1.8)], ZC, ZC + 0.05)
    box(m.LA, x0 + 0.15, x1, ZC - 0.36, ZC - 0.30, d0 + 0.15, d1 - 0.15)
    box(m.BI, 7.95, 10.7, GIU, 5.75, 10.4, 13.6)                                 # il corpo della scala, più alto
    box(m.LA, 7.87, 10.78, 5.75, 5.88, 10.32, 13.68)
    box(m.BI, 5.75, 8.0, 2.55, 2.70, 9.3, 10.8)                                   # tettoia davanti alla porta, su due pilastrini
    for d in (9.42, 10.68):
        box(m.BI, 5.80, 6.02, GIU, 2.55, d - 0.11, d + 0.11)
    sud = lambda x: [x, 0.0, 0.0, -1.0, -1.0, 0.0]
    nord = [14.1, 0.0, 0.0, 1.0, 1.0, 0.0]
    est = [0.0, -18.5, 1.0, 0.0, 0.0, -1.0]
    kit.frame[:] = sud(8.62)
    box(m.LE, 9.55, 10.35, -0.05, 2.15, -0.05, 0.03)
    kit.frame[:] = QUADRO
    vetrata(sud(4.65), 16.0, 16.85, 1.0, 1.75, False)                            # quella che si vede sotto l'arco
    vetrata(sud(8.62), 6.3, 7.3, 0.95, 2.25)
    for u in (-16.6, -12.2, -7.4, -3.9):
        vetrata(nord, u, u + 1.1, 0.85, 2.25)
    vetrata(est, 9.6, 10.8, 0.85, 2.25)
    kit.frame[:] = est
    box(m.LE, 12.1, 13.1, -0.2, 2.2, -0.05, 0.03)
    kit.frame[:] = QUADRO
    for x in (8.8, 11.4, 14.0):                            # il pergolato
        for d in (20.4, 22.6):
            box(m.BI, x - 0.09, x + 0.09, GIU, 2.55, d - 0.09, d + 0.09)
    for d in (20.4, 22.6):
        box(m.BI, 8.6, 14.2, 2.55, 2.71, d - 0.07, d + 0.07)
    for i in range(8):
        x = 8.75 + 0.75 * i
        box(m.BI, x - 0.05, x + 0.05, 2.71, 2.84, 18.45, 22.9)


def palo():
    x, d = -9.8, 4.3
    z = suolo(x, d)
    tube(m.CE, (x, z - 0.4, d), (x + 0.04, 8.75, d + 0.03), 0.125, 0.085, 10)
    for h in (8.52, 8.25):
        box(m.FE, x - 0.02, x + 0.16, h - 0.02, h + 0.02, d + 0.02, d + 0.24)
        ball(m.CE, x + 0.10, h + 0.05, d + 0.21, 0.045, 6)
    a, b = (13.9, 25.7), 6.5
    tube(m.CO, (a[0], suolo(*a) - 0.4, a[1]), (a[0], b, a[1]), 0.10, 0.075, 8)
    # il filo fra i due pali, che passa alto sopra lo scalone
    p, q, n = np.array((x + 0.10, 8.58, d + 0.21)), np.array((a[0], b - 0.1, a[1])), 10
    s = [p + (q - p) * i / n - np.array((0, 0.55 * 4 * (i / n) * (1 - i / n) - 0.0, 0)) for i in range(n + 1)]
    for u, v in zip(s, s[1:]):
        tube(m.FE, tuple(u), tuple(v), 0.012, 0.012, 3)


# ---- la terra attorno -------------------------------------------------------------------------------------------------------
N1, N2 = it.rumore(311, 1.0), it.rumore(312, 1.0)
ter = tc.terreno(ID)
SENTIERO = [(5.8, -21.5), (-1.7, -21.3), (-10.0, -18.3), (-15.9, -12.2), (-18.9, -4.2), (-18.6, 5.0), (-15.7, 14.8), (-13.0, 21.0)]
PISTA = [(-9.0, 25.0), (-14.5, 32.5), (-22.5, 41.0), (-31.5, 48.0), (-38.5, 52.3)]          # la stradina sterrata fino alla strada del gioco
X0, X1, D0, D1 = -23.0, 22.0, -23.0, 31.0


def piano(X, D):
    """il piano vero attorno alla torre: quasi in piano; il terreno del gioco invece scende verso il mare, e qui si rialza."""
    return 0.17 - 0.45 * liscio(6.0, 17.0, X)


def quota(X, D, base):
    X, D = np.asarray(X, float), np.asarray(D, float)
    muro = np.maximum(np.maximum(np.abs(X) - 8.2, np.abs(D) - 8.2), 0)
    casa = np.maximum(np.maximum(8.6 - X, X - 14.1), np.maximum(1.5 - D, D - 18.5))
    ds = distanza([[(p, -q) for p, q in SENTIERO]], X, -D, False)
    g = (0.10 * N1(X / 2.6, D / 2.6) + 0.045 * N2(X / 0.9, D / 0.9)) * liscio(0.2, 2.0, muro) * liscio(0.5, 2.2, ds) * liscio(0.0, 1.2, casa)
    g = g * liscio(17.5, 14.0, np.where(np.abs(X) < 4, D, 0.0)) + 0.16 * liscio(-10.0, -13.5, X) * liscio(-22, -17, X)
    fuori = np.maximum(np.maximum(X - 17.5, X0 + 4.0 - X), np.maximum(D0 + 4.0 - D, D - D1 + 4.0)) + 0.7 * N1(X / 3.0, D / 3.0)
    g = g + 0.70 * np.exp(-((D + 2.0) / 6.0) ** 2) * liscio(-17.0, -10.0, X) * liscio(-7.0, -8.0, X)      # il prato sale contro il lato di sud
    alto = np.maximum(piano(X, D) - base, 0.05) * liscio(4.2, 0.0, fuori) + g
    return np.maximum(alto, 0.045) - 0.45 * liscio(3.0, 4.4, fuori)


def suolo(x, d):
    b = ter(x, d)
    return b + max(0.0, float(quota(np.array([x]), np.array([d]), np.array([b]))[0]))


def terra():
    p = 0.66
    x, d = np.arange(X0, X1 + 0.1, p), np.arange(D0, D1 + 0.1, p)
    X, D = np.meshgrid(x, d, indexing="ij")
    base = np.array([[ter(a, b) for b in d] for a in x])
    sopra, n = quota(X, D, base), len(d)
    v = np.stack([X, -D, sopra + base], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(len(x) - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    s = sopra.reshape(-1)
    dentro = ((np.abs(v[:, 0]) < 7.6) & (np.abs(v[:, 1]) < 7.6)) | ((v[:, 0] > 9.4) & (v[:, 0] < 13.4) & (v[:, 1] < -4.6) & (v[:, 1] > -17.8))
    t = t[(s[t].max(1) > -0.02) & ~dentro[t].all(1)]
    pt.solo_urto(*roccia.alleggerisci(v, t, 900))
    ghiaia = lambda x, y: np.maximum(np.maximum(1.35 - distanza([[(a, -b) for a, b in SENTIERO]], x, y, False), -y - 20.3 - np.maximum(0, x - 2) * 0.12),
                                     np.maximum(x - 14.6, 1.6 - distanza([[(a, -b) for a, b in [(-6.0, 22.0)] + PISTA[:2]]], x, y, False))) + 0.5 * N1(x / 1.5, y / 1.5)
    secco = lambda x, y: -np.hypot(x + 9.0, y + 14.0) + 5.2 + 1.6 * N2(x / 2.0, y / 2.0)                    # terra calpestata a sud dello scalone
    fitta = v, t
    for tris, metti in ((6000, pt.posa), (2000, pt.lontano)):
        v, t = roccia.alleggerisci(*fitta, tris)
        for f in (ghiaia, secco):
            v, t = roccia.taglia_su(v, t, f(v[:, 0], v[:, 1]), np.ones(len(t), bool))
        c = v[t].mean(1)
        mat = np.full(len(t), m.VE, object)
        mat[secco(c[:, 0], c[:, 1]) > 0] = m.RO
        mat[ghiaia(c[:, 0], c[:, 1]) > 0] = m.GH
        metti(v, t, mat)
    # la pista fino alla strada del gioco: un nastro appena sopra il terreno, coi bordi interrati
    q = [PISTA[0]] + [tuple(np.array(a) + (np.array(b) - np.array(a)) * k / 4) for a, b in zip(PISTA, PISTA[1:]) for k in range(1, 5)]
    giri = []
    for i, (a, b) in enumerate(q):
        (xa, da), (xb, db) = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
        L = math.hypot(xb - xa, db - da)
        nx, nd = -(db - da) / L, (xb - xa) / L
        l = 1.5 + 0.25 * float(N1(np.array([a / 2.0]), np.array([b / 2.0]))[0])
        giri.append([(a + nx * o, -(b + nd * o), ter(a + nx * o, b + nd * o) + z) for o, z in ((-l - 0.5, -0.12), (-l, 0.035), (0.0, 0.075), (l, 0.035), (l + 0.5, -0.12))])
    v = np.array([p for g in giri for p in g])
    t = np.array([f for i in range(len(giri) - 1) for k in range(4) for f in ([i * 5 + k, i * 5 + k + 1, i * 5 + k + 6], [i * 5 + k, i * 5 + k + 6, i * 5 + k + 5])])
    n = np.cross(v[t[0][1]] - v[t[0][0]], v[t[0][2]] - v[t[0][0]])
    t = t if n[2] > 0 else t[:, ::-1]
    for metti in (pt.posa, pt.lontano):
        metti(v, t, np.full(len(t), m.GH, object))


def libero(x, d, o=0.0):
    if abs(x) < 8.6 + o and abs(d) < 8.6 + o or abs(x) < 1.4 + o and 0 < d < 20.5 + o or x > 4.4 - o and 1.4 - o < d < 23.2 + o:
        return False
    return d < 20.5 and x < 14.4 and float(distanza([[(a, -b) for a, b in SENTIERO]], np.array([[x]]), np.array([[-d]]), False)[0, 0]) > 1.4 + o


def verde(x, d, r, h, seme, foglie):
    """un alberello folto e scuro (pittosporo): una chioma di tanti ciuffi accavallati su due tronchi corti."""
    z, g = suolo(x, d), random.Random(seme)
    for s in (-1, 1):
        tube(m.CO, (x + 0.25 * s, z - 0.3, d), (x + 0.6 * s, z + h * 0.45, d + 0.3 * s), 0.13, 0.09, 7)
    tc.cespo(m, x, d, r * 0.72, h * 0.74, seme, foglie, z + h * 0.17)
    n = max(8, round(4 * r))
    for i in range(n):
        a, su = 2.4 * i + g.uniform(-0.3, 0.3), ((i + 0.5) / n) ** 0.8          # a spirale, dall'orlo basso alla cima
        q, o = r * g.uniform(0.30, 0.42), r * 0.70 * math.sqrt(max(0.0, 1 - (1.02 * su) ** 2.4))
        tc.cespo(m, x + o * math.cos(a), d + o * math.sin(a), q, q * g.uniform(1.25, 1.6), seme + 1 + i, foglie // 3, z + h * (0.12 + 0.62 * su) + g.uniform(-0.1, 0.1))


ALBERI = [(9.3, 26.0, 3.1, 6.4), (4.2, 21.6, 1.5, 2.9)]


def attorno(bozza):
    for i in range(11):                                    # la fila di massi bianchi che chiude il prato verso il piazzale
        x, r = -1.9 - 1.35 * i, caso.uniform(0.32, 0.50)
        d = 18.9 - 0.10 * i + caso.uniform(-0.25, 0.25)
        pt.sasso(caso, x, -d, suolo(x, d) + r * 0.25, r, m.SE, 1.0)
    for _ in range(90 if bozza else 420):
        x, d = caso.uniform(-22, 14), caso.uniform(-22, 20)
        if libero(x, d, 0.1):
            pt.ciuffo(caso, caso.choice((m.RS, m.VF, m.VF)), x, -d, suolo(x, d), caso.uniform(0.14, 0.32), 0.5, 7)
    for _ in range(20 if bozza else 60):
        x, d, r = caso.uniform(-22, 14), caso.uniform(-22, 20), 0.07 + 0.12 * caso.random() ** 2
        if libero(x, d, 0.2):
            pt.sasso(caso, x, -d, suolo(x, d) + r * 0.05, r, m.SE, 0.75)
    s = 8.75                                               # le erbacce verdi ai piedi della scarpa
    for i in range(30 if bozza else 74):
        k, u = i % 4 if i % 2 else 3, caso.uniform(-8.2, 8.2)
        x, d = ((u, s), (s, -u), (-u, -s), (-s, u))[k]
        if (k == 0 and abs(x) < 1.8) or (x > 7 and d > 3):
            continue
        tc.cespo(m, x + caso.uniform(-0.15, 0.15), d + caso.uniform(-0.15, 0.15), caso.uniform(0.30, 0.62), caso.uniform(0.25, 0.50), 200 + i, 35 if bozza else 80, z0=suolo(x, d) - 0.05)
    for i, (x, d, r, h) in enumerate(((3.3, 17.6, 0.9, 1.5), (3.6, 15.2, 0.7, 1.0), (4.9, 19.7, 1.1, 1.8), (6.6, 19.6, 0.9, 1.4), (6.9, 5.2, 0.5, 0.6), (3.0, 11.4, 0.5, 0.6))):
        tc.cespo(m, x, d, r, h, 300 + i, 60 if bozza else 190, z0=suolo(x, d) - 0.05)
    for i, (x, d, r, h) in enumerate(ALBERI):
        verde(x, d, r, h, 400 + 10 * i, 120 if bozza else 420)


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        tc.tronco(m.PO, H + esce(-1.0), -1.0, H + 0.1, Z1)
        tc.tronco(m.PO, H, Z1 - 0.05, H, ZT)
        z = PIEDE
        box(m.TE, -H - esce(0) - 0.27, H + esce(0) + 0.27, -1.0, z, -H - esce(0) - 0.27, H + esce(0) + 0.27)
        for k, h in T.quattro():
            box(m.PR, -h - OP, h + OP, Z3 - 0.1, ZM + 0.1, -0.42, OP)
            box(m.PR, -W, W, 13.5, ZM + 0.2, OP, OQ)
        box(m.PR, -H - OP, TX, ZT, 19.3, -H - OP, TD)
        w = SX - SP
        kit.frame[:] = [0.0, 0.0, 0.0, -1.0, -1.0, 0.0]
        c, r, zi = ARCO
        for a, b in ((-SX, -SX + SP), (SX - SP, SX)):      # parapetti, col passaggio sotto l'arco
            prisma(m.TE, [(6.5, -1.0), (c - r, -1.0), (c - r, zi), (c - 0.7 * r, zi + 0.72 * r), (c, zi + r), (c + 0.7 * r, zi + 0.72 * r), (c + r, zi), (c + r, -1.0), (19.9, -1.0)] + FILO[::-1], a, b)
        prisma(m.TE, [(6.5, -1.0), (c - r, -1.0), (c - r, zi), (c - 0.7 * r, zi + 0.72 * r), (c, zi + r), (12.25, 4.2), (11.1, 4.2), (7.92, 6.55), (6.5, 6.55)], -w, w)
        prisma(m.TE, [(c, zi + r), (c + 0.7 * r, zi + 0.72 * r), (c + r, zi), (c + r, -1.0), (19.6, -1.0), (19.6, 0.0), (16.32, 2.13), (15.0, 2.13), (12.25, 4.2)], -w, w)
        kit.frame[:] = QUADRO
        for z, d0, d1 in ((6.70, 6.40, 7.92), (4.35, 11.10, 12.25), (2.28, 15.0, 16.32)):
            box(m.SL, -w, w, z - 0.15, z, d0, d1)
        for d0, d1, z0, z1 in RAMPE:
            n = round((z0 - z1) / 0.17)
            for i in range(1, n):
                z, a, b = z0 - (z0 - z1) * i / n, d0 + (d1 - d0) * (i - 1) / (n - 1), d0 + (d1 - d0) * i / (n - 1)
                box(m.SL, -w, w, z - 0.15, z, a, b)
        lastra(m.BI, CASA, -1.6, ZC + 0.3)
        x0, x1, d0, d1 = ALA
        box(m.BI, x0, x1, -1.6, ZC, d0, d1)
        box(m.BI, 7.95, 8.7, -1.6, 5.8, 10.4, 13.6)
        box(m.BI, 5.75, 8.7, 2.5, 2.7, 9.3, 10.8)
        for d in (9.42, 10.68):
            box(m.BI, 5.80, 6.02, -1.0, 2.6, d - 0.11, d + 0.11)
        for x in (8.8, 11.4, 14.0):
            for d in (20.4, 22.6):
                box(m.BI, x - 0.1, x + 0.1, -1.6, 2.7, d - 0.1, d + 0.1)
        box(m.CE, -9.92, -9.68, -0.5, 8.7, 4.18, 4.42)
        box(m.CO, 13.8, 14.0, -1.6, 6.5, 25.6, 25.8)
        for x, d, r, h in ALBERI:
            box(m.CO, x - 0.5, x + 0.5, -0.8, 2.2, d - 0.3, d + 0.3)
    tc.solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = QUADRO
    sol = scultura.collisioni_inizio()
    sol(False)
    scarpa()
    muri()
    corona()
    torretta()
    scala()
    casa()
    palo()
    terra()
    attorno(bozza)
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_spigoli"] = 0.02, True        # basso: le macchie piccole dell'intonaco sono pezzi a sé, e senza restano buchi nel muro
    ob["lod1_fermi"] = ",".join(m.MURI + (SF, m.SC, m.SD, m.TE, m.LA, m.BU, m.CI, m.PR, m.MO, m.VI, m.FE, m.LE, m.BI, m.CE, m.SL))
    ob["lod1_via"] = ",".join((m.RS, m.VF, m.SE, m.VE, m.GH, m.RO))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-1.0, gira=False))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture():
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    img = scultura.pietre_texture("isid_", 1569, {
        m.MO: rumore(0.17, 0.05), m.CI: rumore(0.13, 0.03), m.SL: rumore(0.10, 0.015), m.LA: rumore(0.10, 0.02, 256), m.SE: rumore(0.12, 0.03), m.BU: rumore(0.05, 0.0), m.LE: rumore(0.10, 0.0),
        m.FE: rumore(0.07, 0.0), m.VI: rumore(0.20, 0.05), m.VF: rumore(0.18, 0.0), m.RO: rumore(0.12, 0.04, 256), m.CE: rumore(0.07, 0.01), m.CO: rumore(0.16, 0.05),
        m.VE: rumore(0.18, 0.09, 256), m.GH: rumore(0.10, 0.04, 256), m.RS: rumore(0.10, 0.0), m.RF: rumore(0.06, 0.0)})
    calce, malta = (0.70, 0.62, 0.53), (0.60, 0.49, 0.41)
    for k, sotto, quanto, seme, macchie in ((m.PO, malta, 0.010, 1, 0.045), (m.PC, malta, 0.07, 5, 0.05), (m.SD, malta, 0.03, 7, 0.05), (SF, (0.63, 0.565, 0.485), 0.16, 6, 0.05), (m.TE, malta, 0.012, 8, 0.06), (m.BI, calce, 0.006, 9, 0.04)):
        img[k] = it.texture(k, sotto, quanto, seme, macchie=macchie)
    for k, seme, buche, forza, fuga in ((m.PN, 11, 0.24, 0.46, 0.13), (m.SC, 12, 0.26, 0.46, 0.14), (m.PE, 13, 0.30, 0.46, 0.05), (m.PR, 14, 0.25, 0.46, 0.10), (m.PI, 15, 0.18, 0.24, 0.0)):
        img[k] = it.eroso(k, seme, buche=buche, forza=forza, fuga=fuga)
    return img


if __name__ == "__main__":
    main()
