"""
Torre Squillace (Nardò, Cinquecento): torre quadrata a scarpa mangiata dal vento, col rappezzo d'intonaco, il coronamento a due cordoni, le caditoie, la
torretta senza tetto e lo scalone su due archi zoppi; attorno, il recinto di pietre a secco. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/torresquillace_torre.blend --python Modelli/torresquillace_torre.py [-- bozza]
    blender -b Modelli/torresquillace_torre.blend --python Tools/blender_landmark.py -- esporta

Misure da una foto risolta, dal prospetto e dalla sezione in scala e dalle foto aeree (Tools/sorgenti/torresquillace_torre/); fonti e stime in LEGGIMI.md.
Unità: metri; la facciata è quella dello scalone, a nord-est: x a destra di chi la guarda (= nord-ovest), d verso chi guarda, 0 = centro della pianta, a terra.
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
from kit import ball, box, tube  # noqa: E402
from roccia import distanza, liscio  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torresquillace_torre"
m = tc.materiali("squi_", {
    "PO": (0.725, 0.64, 0.575), "PE": (0.75, 0.665, 0.58), "PI": (0.735, 0.655, 0.575), "PN": (0.70, 0.632, 0.56), "PC": (0.42, 0.385, 0.35), "PR": (0.735, 0.645, 0.555),
    "MO": (0.755, 0.69, 0.60), "SC": (0.655, 0.575, 0.505), "CI": (0.73, 0.655, 0.56), "SL": (0.66, 0.615, 0.545), "LA": (0.665, 0.62, 0.545), "SE": (0.70, 0.645, 0.565),
    "BU": (0.07, 0.062, 0.055), "LE": (0.33, 0.245, 0.185), "FE": (0.33, 0.32, 0.30), "VI": (0.165, 0.195, 0.11), "VF": (0.32, 0.36, 0.205), "RO": (0.745, 0.705, 0.625),
    "CE": (0.60, 0.565, 0.51), "BI": (0.765, 0.72, 0.65), "SD": (0.69, 0.61, 0.55), "CO": (0.72, 0.68, 0.60), "VE": (0.435, 0.425, 0.25), "GH": (0.765, 0.71, 0.61),
    "TE": (0.605, 0.51, 0.44), "RS": (0.60, 0.535, 0.33), "RF": (0.87, 0.86, 0.80)})
MU, S2, FO, OR, SV = ("squi_" + s for s in ("muro_secco", "sassi_scuri", "toppe", "orlo", "spalle"))      # recinto, i suoi sassi scuri, intonaco dello scalone, bordo dei rappezzi, spalle dei vani
kit.COLORS.update({MU: (0.55, 0.50, 0.435), S2: (0.565, 0.51, 0.44), FO: kit.COLORS[m.BI], OR: (0.80, 0.735, 0.65), SV: kit.COLORS[m.SC]})
kit.TILE.update({MU: 2.0, S2: 1.0, FO: 3.0, OR: 2.0, SV: 2.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (m.SC, m.SD, m.VE, m.GH, m.RO, FO, OR, SV)
kit.TILE.update({k: 3.0 for k in m.MURI + (m.SC, m.SD, m.PR, m.TE, m.BI)})

QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
H = 5.79                                                   # mezzo lato dei muri sopra il primo cordone
Z1, Z2, Z3 = 7.56, 13.72, 15.12                            # i tre cordoni
ZT = 15.22                                                 # terrazzo
OP, PENDE, GIU = 0.24, 0.114, -1.3                         # aggetto del parapetto, scarpa per metro
CAD = {0: (0.40, 0.80, 0.92), 1: (0.0, 0.73, 0.68), 2: (0.0, 0.73, 0.68), 3: (0.03, 0.73, 0.68)}      # caditoie: centro, mezza larghezza, aggetto
T = tc.Torre(m, H, 0.0, Z1, Z3, 1567)
caso = random.Random(1567)
FACCE = quattro(0.0, 0.0, H, H)                            # 0 nord-est (scalone), 1 nord-ovest, 2 sud-ovest (mare), 3 sud-est (quella della foto)
esce = lambda z: 0.05 + PENDE * (Z1 - z) if z < Z1 - 0.01 else 0.0
T.esce = esce
FIN = (-0.41, 0.45, 8.76, 9.90)                            # la finestra in mezzo a ogni lato
XS, SX, SP = 0.30, 1.05, 0.25                              # asse dello scalone, mezza larghezza, spessore dei parapetti
PORTA = (XS - 0.52, XS + 0.52, 8.10, 10.30)


def poligono(p):
    """distanza con segno dal bordo di un poligono: positiva dentro. Vettori u, z."""
    a = np.array(p, float)
    b = np.roll(a, -1, 0)

    def f(u, z):
        u, z = np.asarray(u, float), np.asarray(z, float)
        q, dentro = np.full(u.shape, 1e9), np.zeros(u.shape, bool)
        for (x0, y0), (x1, y1) in zip(a, b):
            ex, ey = x1 - x0, y1 - y0
            s = np.clip(((u - x0) * ex + (z - y0) * ey) / (ex * ex + ey * ey), 0, 1)
            q = np.minimum(q, np.hypot(u - x0 - s * ex, z - y0 - s * ey))
            if abs(ey) > 1e-9:
                dentro ^= ((y0 > z) != (y1 > z)) & (u < ex * (z - y0) / ey + x0)
        return np.where(dentro, q, -q)
    return f


# ---- muri ------------------------------------------------------------------------------------------------------------------
# il grande rappezzo d'intonaco sulla scarpa di sud-est, letto sulla foto: a scalini a sinistra, sbrindellato a destra
RAPPEZZO = poligono([(-2.96, 7.13), (-1.81, 7.08), (-1.67, 6.68), (-0.70, 6.18), (0.0, 5.78), (-0.12, 4.89), (0.19, 4.28), (1.07, 4.40), (1.94, 4.53), (3.33, 4.69), (4.99, 4.72), (5.03, 4.06), (4.90, 3.45),
                     (4.29, 3.37), (3.51, 2.59), (3.42, 2.25), (2.38, 2.17), (1.95, 1.74), (0.65, 1.66), (-0.30, 1.93), (-0.73, 1.84), (-0.81, 1.33), (-2.19, 0.9), (-4.95, 0.7), (-5.06, 1.79), (-4.06, 2.13),
                     (-4.04, 2.65), (-4.07, 3.87), (-4.68, 3.88), (-4.68, 3.96), (-4.16, 3.96), (-4.18, 5.01), (-2.01, 5.0), (-2.02, 5.26), (-2.32, 6.24), (-2.95, 6.69)])
SOTTO = poligono([(-0.3, 12.6), (0.15, 11.02), (2.1, 11.02), (1.95, 12.6)])                 # liscio sotto la caditoia


def macchie_scarpa(k):
    a, b = it.rumore(60 + k, 1.3, 0.9), it.rumore(70 + k, 0.35, 0.3)
    if k == 3:
        disco = lambda u, z: 0.62 - np.hypot(u + 4.42, z - 2.13) + 0.03 * b(u, z)
        buchi = lambda u, z: np.maximum.reduce([1 - np.hypot((u - x) / p, (z - y) / q) for x, y, p, q in ((-0.15, 3.52, 0.62, 0.20), (-2.3, 3.67, 0.27, 0.16), (-3.5, 3.95, 0.24, 0.10), (-2.97, 3.35, 0.13, 0.15))]) + 0.25 * b(u, z)
        toppa = lambda u, z: np.minimum(np.minimum(RAPPEZZO(u, z) + (0.012 + 0.13 * liscio(-2.4, -1.2, u)) * b(u, z), -disco(u, z)), -0.3 * buchi(u, z))
        liscia = lambda u, z: np.minimum(z - 4.75 + 0.5 * a(u, z), -1.9 - u + 0.4 * b(u, z))      # in alto a sinistra la pietra è sana
    else:
        g = random.Random(40 + k)
        cu, cz, ru, rz = {2: (3.9, 3.0, 3.0, 3.6)}.get(k, (g.uniform(-2.5, 2.5), g.uniform(2.2, 3.6), 3.4, 2.6))
        toppa = lambda u, z: 1.1 * (1 - np.sqrt(((u - cu) / ru) ** 2 + ((z - cz) / rz) ** 2)) + 0.36 * a(u, z) + 0.10 * b(u, z)
        liscia = lambda u, z: a(u, z) + 0.35 * b(u, z) - 0.35
    grigia = lambda u, z: np.minimum(toppa(u, z) - 0.10, a(u + 3.1, z * 1.3) - 0.15)
    return toppa, liscia, grigia


def conci(k, x0, x1, z0, z1, tieni, quanti, mats):
    """conci rimasti in fuori fra quelli mangiati dal vento, a corsi, con qualche pietra storta."""
    kit.frame[:] = FACCE[k][0]
    z, r = z0, 0
    while z < z1 - 0.2:
        x = x0 + caso.uniform(0, 0.5)
        while x < x1:
            w, alto = caso.uniform(0.30, 0.62), caso.choice((0.27, 0.27, 0.20, 0.13))
            if caso.random() < quanti and all(tieni(p, q) for p in (x, x + w) for q in (z, z + alto)):
                if caso.random() < 0.7:
                    T.concio(caso.choice(mats), x, x + w, z + 0.012, z + alto, caso.uniform(0.015, 0.055))
                else:
                    q = [(x + w * (0.5 + 0.5 * caso.uniform(0.8, 1.05) * math.cos(a)), z + alto * (0.5 + 0.48 * caso.uniform(0.8, 1.05) * math.sin(a))) for a in (math.pi / 3 * i + 0.3 for i in range(6))]
                    s = caso.uniform(0.02, 0.06)
                    v = [kit.P(p, y, esce(y) - 0.02) for p, y in q] + [kit.P(x + w / 2 + (p - x - w / 2) * 0.72, z + alto / 2 + (y - z - alto / 2) * 0.72, esce(y) + s) for p, y in q]
                    kit.add(caso.choice(mats), v, [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)] + [list(range(6, 12))])
            x += w + 0.012
        z, r = z + 0.282, r + 1
    kit.frame[:] = QUADRO


def scarpa():
    for k, (telaio, h) in enumerate(FACCE):
        toppa, liscia, grigia = macchie_scarpa(k)
        orlo = lambda u, z: toppa(u, z) - 0.055 * liscio(-1.5, -2.0, u) - 0.012

        def scelta(u, z):
            r = np.where(liscia(u, z) > 0, m.PI, m.PE).astype(object)
            r[toppa(u, z) > 0] = OR
            r[orlo(u, z) > 0] = m.PO
            r[grigia(u, z) > 0] = m.SD
            return r
        campi = (toppa, orlo, liscia, grigia) if k == 3 else (toppa, liscia, grigia)
        if k != 3:
            orlo = toppa
        it.pelle(telaio, lambda z: -h - esce(z), lambda z: h + esce(z), GIU, Z1 - 0.04, esce, scelta, campi, (), 0.30 if k == 3 else 0.45, onda=0.02, seme=90 + k, lontano=0.85)
        uno = lambda f, x, z: float(f(np.array([x]), np.array([z]))[0])
        conci(k, -h - 0.8, h + 0.8, 0.12, 7.35, lambda x, z: abs(x) < h + esce(z) - 0.06 and max(uno(toppa, x, z), uno(liscia, x, z)) < -0.10, 0.42, (m.PEn, m.PEn, m.PIn))


def muri():
    for k, (telaio, h) in enumerate(FACCE):
        a, b = it.rumore(20 + k, 1.4, 1.1), it.rumore(30 + k, 0.45, 0.35)
        bordo = lambda z: np.interp(z, (7.6, 7.85, 8.7, 9.6, 11.0, 11.2, 12.5), (-0.5, -0.8, -1.95, -2.65, -2.25, -3.95, -2.75))
        s = 1 if k in (3, 1) else -1
        sana = lambda u, z: bordo(z) - u * s + 0.35 * b(u, z) + (0.0 if k == 3 else 1.2 * a(u, z))
        fascia = lambda u, z: np.maximum(z - 12.47 + 0.05 * b(u, z), (SOTTO(u, z) + 0.05 * b(u, z)) if k == 3 else -9.0)
        crosta = lambda u, z: np.minimum(np.minimum(z - 12.50, 13.42 - z), -0.75 - u * s + 0.8 * a(u, z)) + 0.22 * b(u, z)
        vani = [FIN] if k else [PORTA]

        def scelta(u, z):
            r = np.where(sana(u, z) > 0, m.PN, m.PE).astype(object)
            r[fascia(u, z) > 0] = m.SC
            r[crosta(u, z) > 0] = m.PC
            return r
        it.pelle(telaio, lambda z: -h, lambda z: h, Z1 - 0.05, Z2 - 0.05, lambda z: 0.0, scelta, (sana, fascia, crosta), vani, 0.36, onda=0.016, seme=50 + k, lontano=0.95)
        lontano_da = lambda x, z: not any(v[0] - 0.75 < x < v[1] + 0.55 and v[2] - 0.55 < z < v[3] + 0.95 for v in vani)
        uno = lambda f, x, z: float(f(np.array([x]), np.array([z]))[0])
        conci(k, -h, h, 7.72, 12.45, lambda x, z: abs(x) < h - 0.05 and lontano_da(x, z) and max(uno(sana, x, z), uno(fascia, x, z)) < -0.08, 0.42, (m.PEn, m.PEn, m.PIn))
        if k:
            finestra(telaio)
    corsa(m.MO, T.giro(), tc.tondo(0.05, Z1, 0.125, 6), -0.1)
    for i in range(46):                                    # il cordone è rosicchiato: qualche gobba e qualche giunto
        k, u = i % 4, caso.uniform(-H + 0.2, H - 0.2)
        kit.frame[:] = FACCE[k][0]
        w = caso.uniform(0.14, 0.34)
        kit.wedge(m.CI, u - w, u + w, [(p + 0.012, z + 0.004 * caso.choice((-1, 1))) for p, z in tc.tondo(0.05, Z1, 0.127, 6)] + [(0.0, Z1 + 0.10), (0.0, Z1 - 0.10)])
    kit.frame[:] = QUADRO


def finestra(telaio):
    """la finestra in mezzo al lato: riquadro di pietra liscia rimasto in fuori, col davanzale e l'arco di scarico."""
    u0, u1, z0, z1 = FIN
    it.vano(telaio, u0, u1, z0, z1, lambda z: 0.0, -0.95, SV, None)
    kit.frame[:] = telaio
    box(m.BU, u0, u1, z0, z1, -1.0, -0.945)
    s = 0.035
    for a, b, p, q in ((u0 - 0.48, u0 - 0.05, z0 - 0.02, z0 + 0.52), (u0 - 0.30, u0 - 0.05, z0 + 0.53, z1), (u1 + 0.05, u1 + 0.30, z0 - 0.02, z0 + 0.40), (u1 + 0.05, u1 + 0.48, z0 + 0.41, z1),
                       (u0 - 0.71, u1 + 0.24, z0 - 0.45, z0 - 0.05), (u0 - 0.31, u1 + 0.16, z1 + 0.05, z1 + 0.25)):
        box(m.CI, a + 0.005, b - 0.005, p, q, -0.06, s)
    for a, b, p, q in ((u0 - 0.05, u0, z0, z1), (u1, u1 + 0.05, z0, z1), (u0 - 0.05, u1 + 0.05, z1, z1 + 0.05), (u0 - 0.05, u1 + 0.05, z0 - 0.05, z0)):
        box(m.MO, a, b, p, q, -0.05, s + 0.02)             # la cornicetta attorno al vano
    c = (u0 + u1) / 2 - 0.04
    kit.half_disc(m.CI, c, z1 + 0.25, 0.44, -0.06, s - 0.012, 10)
    kit.arch_band(m.CI, c, z1 + 0.25, 0.44, 0.44, 0.17, -0.06, s + 0.015, 9)
    kit.frame[:] = QUADRO


# ---- coronamento -----------------------------------------------------------------------------------------------------------
# cima del parapetto sopra il cordone alto, da sinistra a destra di chi guarda la faccia (u, z)
CIMA = {3: [(-6.02, 16.03), (-4.32, 16.03), (-4.24, 15.50), (-3.66, 15.49), (-3.46, 15.77), (-2.54, 15.76), (-1.88, 15.57), (-0.72, 15.50), (0.78, 15.50), (0.98, 15.73), (2.47, 15.72)],
        0: [(-2.45, 15.72), (-0.45, 15.74), (0.0, 15.62), (1.3, 15.62), (1.5, 15.80), (3.1, 15.80), (3.3, 15.50), (4.1, 15.46), (4.4, 15.95), (6.02, 15.98)],
        1: [(-6.02, 15.98), (-4.6, 15.98), (-4.3, 15.62), (-2.9, 15.58), (-1.1, 15.70), (1.2, 15.66), (2.1, 15.48), (3.6, 15.52), (4.4, 15.78), (6.02, 15.74)],
        2: [(-6.02, 15.74), (-4.6, 15.70), (-3.2, 15.45), (-1.0, 15.42), (0.4, 15.56), (1.6, 15.72), (3.4, 15.75), (4.2, 15.52), (4.45, 16.03), (6.02, 16.03)]}


def corona():
    for k, h in T.quattro():
        telaio = kit.frame[:]
        e, (c, W, OQ) = OP if k % 2 == 0 else OP - 0.01, CAD[k]
        cad = [(c - W, c + W)]
        a, b = it.rumore(120 + k, 1.2, 0.5), it.rumore(130 + k, 0.4, 0.3)
        for x0, x1 in ((-h - e, c - W), (c + W, h + e)):
            box(m.PR, x0 + 0.03, x1 - 0.03, Z2 - 0.05, Z3, -0.42, e - 0.03)
            fumo = lambda u, z: -0.6 - u + 0.6 * a(u, z)                                      # intonaco grigio a sinistra, conci nudi a destra
            grigio = lambda u, z: np.minimum(np.minimum(fumo(u, z), 14.80 - z), z - 13.88) + 0.12 * b(u, z)
            nero = lambda u, z: np.minimum(z - 14.80, fumo(u, z) - 0.5) + 0.10 * b(u, z)
            it.pelle(telaio, lambda z: x0, lambda z: x1, Z2, Z3, lambda z: e, lambda u, z: np.where(nero(u, z) > 0, m.PC, np.where(grigio(u, z) > 0, m.SD, m.PI)), (grigio, nero), (), 0.34, onda=0.006, seme=140 + k, lontano=0.75)
            kit.frame[:] = telaio
        for i in range(16):                                # beccatelli
            x = (1.17 + 0.675 * (i // 2)) * (1 if i % 2 else -1) + (0.03 if k == 3 else 0.0)
            if abs(x) < h + 0.02 and not c - W - 0.13 < x < c + W + 0.13:
                T.mensola(x + caso.uniform(-0.02, 0.02), 0.12, 13.24, Z2 - 0.07, e - 0.02, m.CI)
        # caditoia: mensoloni, cassa, cappello di conci consumati
        box(m.PR, c - W, c + W, Z2 - 0.02, Z3 + 0.05, OQ - 0.24, OQ)
        for s in (-1, 1):
            box(m.PR, *sorted((c + s * W, c + s * (W - 0.22))), Z2 - 0.02, Z3 + 0.05, -0.05, OQ - 0.24)
            lobi = ((12.90, 13.30, 0.38), (13.22, Z2 - 0.06, OQ - 0.03)) if k else ((12.20, 12.72, 0.32), (12.66, 13.22, 0.62), (13.16, Z2 - 0.06, OQ - 0.03))
            for z0, z1, sp in lobi:
                T.mensola(c + s * (W - 0.19), 0.15, z0, z1, sp, m.CI)
        box(m.BU, c - W + 0.34, c + W - 0.34, 13.0, Z2 + 0.4, -0.02, 0.022)
        x = c - W + 0.02
        while x < c + W - 0.05:
            y = min(x + caso.uniform(0.30, 0.50), c + W - 0.02)
            y = c + W - 0.02 if c + W - y < 0.18 else y
            box(m.PR, x + 0.006, y - 0.006, Z3 + 0.04, (15.42 if k else 15.90) + caso.uniform(-0.04, 0.07), -0.30, OQ - 0.03)
            x = y
        for z, r in ((Z2, 0.105), (Z3, 0.10)):             # i due cordoni girano attorno alla caditoia
            corsa(m.MO, T.linea(h, e, OQ, cad), tc.tondo(0.0, z, r, 6), -0.06)
            ball(m.MO, h + e, z, e, r + 0.004, 8)
        p = CIMA[k]                                        # il parapetto rotto sopra il cordone
        for x0, x1, ta, tb in ((-h - e, c - W, 0, 0), (c + W, h + e, 0, 0)):
            x0, x1 = max(x0, p[0][0]), min(x1, p[-1][0])
            if x1 - x0 < 0.2:
                continue
            q = sorted({x0, x1} | {u for u, _ in p if x0 < u < x1})
            alto = [(u, float(np.interp(u, [r[0] for r in p], [r[1] for r in p])) + (caso.uniform(-0.02, 0.02) if x0 < u < x1 else 0)) for u in q]
            prisma(m.PR, [(x0, Z3 - 0.01), (x1, Z3 - 0.01)] + alto[::-1], -0.42 if k % 2 else -0.43, e - 0.015)
    for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1)):      # mensola d'angolo, di sbieco
        a = H - 0.05
        v = [kit.P(s * (a + p), z, t * (a + q)) for z, r in ((13.12, 0.08), (13.28, 0.20), (13.44, 0.26), (Z2 - 0.06, 0.28)) for p, q in ((0, 0), (r, 0), (r, r), (0, r))]
        kit.add(m.CI, v, [[3, 2, 1, 0], [12, 13, 14, 15]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(3) for i in range(4)])
    box(m.PR, -H + 0.35, H - 0.35, Z3 - 0.6, ZT - 0.04, -H + 0.35, H - 0.35)
    lastra(m.LA, [(-H + 0.40, -H + 0.40), (H - 0.40, -H + 0.40), (H - 0.40, H - 0.40), (-H + 0.40, H - 0.40)], ZT - 0.10, ZT)


def muro(telaio, u0, u1, z0, z1, fori, d0, d1, mat, cima=None):
    """muro dritto coi suoi vani; cima = quote della cresta rotta, da u0 a u1."""
    kit.frame[:] = telaio
    zz = sorted({z0, z1} | {q for f in fori for q in f[2:4]})
    for a, b in zip(zz, zz[1:]):
        orli = [u0] + sorted(q for f in fori if f[2] < (a + b) / 2 < f[3] for q in f[:2]) + [u1]
        for p, q in zip(orli[::2], orli[1::2]):
            box(mat, p, q, a, b, d0, d1)
    if cima:
        n = len(cima) - 1
        prisma(mat, [(u0, z1 - 0.002), (u1, z1 - 0.002)] + [(u0 + (u1 - u0) * i / n, cima[i]) for i in range(n, -1, -1)], d0, d1)
    kit.frame[:] = QUADRO


def torretta():
    """la torretta sull'angolo di est, a filo del parapetto: quattro muri senza più il tetto, una finestra a sud-est e la porticina verso il terrazzo."""
    o, xi, di, z0, zc, s = H + OP - 0.045, -2.50, 2.46, Z3 + 0.02, 18.45, 0.46      # filo esterno, lati interni, cima dei muri
    est, nord = [-o, 0.0, 0.0, -1.0, -1.0, 0.0], [0.0, -o, 1.0, 0.0, 0.0, -1.0]
    ovest, mare = [xi, 0.0, 0.0, 1.0, 1.0, 0.0], [0.0, -di, -1.0, 0.0, 0.0, 1.0]
    fin = (3.91, 4.52, 16.07, 17.12)
    muro(est, di, o, z0, zc, [fin], -s, 0.0, m.PR, (18.69, 18.70, 18.68, 18.69, 18.66))
    muro(nord, -o + s, xi, z0, zc, [], -s, 0.0, m.PR, (18.66, 18.60, 18.62, 18.50))
    muro(ovest, -o + s, -di - s, ZT - 0.05, zc, [(-4.75, -3.95, ZT - 0.05, ZT + 1.85)], -s, 0.0, m.PR, (18.50, 18.47, 18.55, 18.49))
    muro(mare, -xi, o - s, ZT - 0.05, zc, [], -s, 0.0, m.PR, (18.49, 18.55, 18.52, 18.69))
    kit.frame[:] = est
    u0, u1, p, q = fin
    for a, b, c, e in ((u0, u0 + 0.05, p, q), (u1 - 0.05, u1, p, q), (u0 + 0.05, u1 - 0.05, p, p + 0.05), (u0 + 0.05, u1 - 0.05, q - 0.05, q)):
        box(m.LE, a, b, c, e, -0.16, -0.08)
    box(m.FE, u0 + 0.05, u1 - 0.05, p + 0.05, q - 0.05, -0.14, -0.12)
    kit.frame[:] = QUADRO
    for i in range(16):                                    # il tetto caduto dentro
        x, d = caso.uniform(-o + s + 0.3, xi - s - 0.3), caso.uniform(di + s + 0.3, o - s - 0.3)
        pt.sasso(caso, x, -d, ZT + 0.04, caso.uniform(0.12, 0.28), caso.choice((m.SE, S2)), 0.8)
    # il casotto della scala: la copertura scende coi gradini
    kit.frame[:] = [0.0, 0.0, 0.0, -1.0, -1.0, 0.0]        # u = d, il piano guarda verso x negativi
    prisma(m.PR, [(-0.35, ZT - 0.03), (4.1, ZT - 0.03), (4.1, 16.15), (0.45, 17.45), (-0.35, 17.45)], -5.05, -3.4)
    prisma(m.LA, [(-0.42, 17.45), (0.48, 17.45), (4.16, 16.14), (4.16, 16.21), (0.50, 17.53), (-0.42, 17.53)], -5.11, -3.34)
    kit.frame[:] = [0.0, 0.35, -1.0, 0.0, 0.0, 1.0]
    box(m.BU, -4.65, -3.8, ZT, ZT + 1.85, -0.03, 0.012)
    kit.frame[:] = QUADRO


# ---- scalone ---------------------------------------------------------------------------------------------------------------
FILO = [(5.70, 8.775), (8.02, 8.775), (14.49, 4.58), (16.08, 4.58), (21.55, 0.94)]                                    # cima dei parapetti (d, z)
ALTO = 0.73                                                # parapetto sopra i gradini
ARCHI = ([(9.385, GIU), (9.385, 4.55), (9.52, 4.86), (9.82, 5.07), (10.16, 5.142), (10.74, 5.04), (11.15, 4.79), (11.50, 4.44), (12.11, 3.63), (12.68, 2.55), (12.93, 1.55), (13.00, 0.5), (13.00, GIU)],
         [(14.313, GIU), (14.313, 2.29), (14.44, 2.63), (14.75, 2.93), (15.15, 3.044), (15.73, 2.98), (16.12, 2.78), (16.49, 2.45), (17.25, 1.55), (17.65, 0.72), (17.82, -0.1), (17.82, GIU)])
_giusto = lambda q: [(1.9 + (d - 1.9) * 1.0094, z if z in (GIU,) else 1.92 + (z - 1.92) * 1.0094) for d, z in q]      # dal piano della foto a quello vero del fianco
FILO, ARCHI = [(5.70, 8.84)] + _giusto(FILO)[1:], tuple(_giusto(a) for a in ARCHI)
RAMPE = [(FILO[1][0], FILO[2][0], FILO[1][1] - ALTO, FILO[2][1] - ALTO), (FILO[3][0], FILO[3][0] + 5.75, FILO[3][1] - ALTO, 0.07)]                 # (da d, a d, da z, a z)
Z_ALTO, Z_MEZZO = RAMPE[0][2], RAMPE[1][2]                 # i due pianerottoli
FIANCO = [(5.70, GIU)] + ARCHI[0] + ARCHI[1] + [(FILO[-1][0], GIU)] + FILO[::-1]


def toppe(x, verso, seme):
    """l'intonaco chiaro rimasto sul fianco dello scalone: un foglio sottile appena in fuori dal muro bruno, strappato lungo macchie; x = piano del fianco."""
    sagoma, alto = poligono(FIANCO), lambda u: np.interp(u, [q[0] for q in FILO], [q[1] for q in FILO])
    r1, r2, r3 = it.rumore(seme, 1.3, 0.50, 11), it.rumore(seme + 1, 0.55, 0.26, 13), it.rumore(seme + 2, 0.26, 0.17, 9)

    def campo(u, w):
        giu = alto(u) - w                                  # quanto sta sotto il filo del parapetto
        base = np.maximum(1.15 - 0.95 * giu, -0.30)        # intero in alto, a brandelli sotto; nudo il pilastro fra gli archi, più chiaro ai due capi
        base = base + 0.42 * liscio(4.6, 3.2, w) * liscio(9.4, 8.0, u) + 0.40 * liscio(17.0, 18.2, u) - 0.55 * liscio(0.95, 0.55, np.abs(u - 13.75)) * liscio(4.4, 3.4, w)
        return base + 0.62 * r1(u, w) + 0.48 * r2(u, w) + 0.22 * r3(u, w)
    umido = lambda u, w: 0.38 - np.abs(u - 6.95 + 0.10 * (w - 1.5)) - 0.12 * np.maximum(w - 1.6, 0) + 0.16 * r2(u, w)      # la striscia nera contro la torre
    bordo = lambda u, w: sagoma(u, w) - 0.025
    for p, metti in ((0.19, pt.posa), (0.34, pt.lontano)):
        d, z = np.arange(5.8, 21.3, p), np.arange(-0.4, 8.9, p)
        D, Z = np.meshgrid(d, z, indexing="ij")
        v, n = np.stack([D, Z, np.zeros_like(D)], 2).reshape(-1, 3), len(z)
        i, j = (a.ravel() for a in np.meshgrid(np.arange(len(d) - 1), np.arange(n - 1), indexing="ij"))
        a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
        t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
        for f in (bordo, campo, umido):
            v, t = roccia.taglia_su(v, t, f(v[:, 0], v[:, 1]), np.ones(len(t), bool))
        v, c = np.asarray(v, float), np.asarray(v, float)[t].mean(1)
        dentro = bordo(c[:, 0], c[:, 1]) > 0
        nero = umido(c[:, 0], c[:, 1]) > 0
        tieni = dentro & ((campo(c[:, 0], c[:, 1]) > 0) | nero)
        mondo = np.stack([np.full(len(v), x), -v[:, 0], v[:, 1]], 1)
        metti(mondo, t[tieni] if verso < 0 else t[tieni][:, ::-1], np.where(nero[tieni], m.PC, FO).astype(object))


def scala():
    kit.frame[:] = [XS, 0.0, 0.0, -1.0, -1.0, 0.0]         # u = d; il piano guarda a sud-est: d del piano = XS - x
    for a, b in ((-SX, -SX + SP), (SX - SP, SX)):
        prisma(m.TE, FIANCO, a, b)
    sotto = [(d, z - ALTO - 0.25) for d, z in FILO[:-1]] + [(21.3, -0.02), (21.3, GIU)]
    prisma(m.TE, [(5.70, GIU)] + ARCHI[0] + ARCHI[1] + sotto[::-1], -SX + SP, SX - SP)
    for a, b in ((-SX, -SX + SP), (SX - SP, SX)):          # la cima dei parapetti, intonacata
        for (d0, z0), (d1, z1) in zip(FILO, FILO[1:]):
            prisma(m.BI, [(d0, z0 - 0.02), (d1 + 0.003, z1 - 0.02), (d1 + 0.003, z1 + 0.035), (d0, z0 + 0.035)], a - 0.012, b + 0.012)
    for a, b in ((-SX + SP - 0.004, -SX + SP + 0.012), (SX - SP - 0.012, SX - SP + 0.004)):      # dentro i parapetti sono intonacati
        for (d0, z0), (d1, z1) in zip(FILO, FILO[1:]):
            prisma(m.BI, [(d0, z0 - 1.0), (d1, z1 - 1.0), (d1, z1 - 0.01), (d0, z0 - 0.01)], a, b)
    for w0, w1, z0, z1 in ((13.39, 14.51, 3.42, 3.50), (13.38, 14.50, 2.69, 2.77)):                                    # due lastre di cemento fra gli archi
        box(m.CE, w0, w1, z0, z1, SX - 0.05, SX + 0.09)
    for a, b in ((SX - 0.05, SX + 0.045), (-SX - 0.045, -SX + 0.05)):
        box(m.TE, 17.86, 21.24, GIU, 0.10, a, b)
    kit.frame[:] = QUADRO
    toppe(XS - SX - 0.022, -1, 501)
    toppe(XS + SX + 0.022, 1, 511)
    w = SX - SP
    for z, d0, d1 in ((Z_ALTO, 5.60, RAMPE[0][0]), (Z_MEZZO, RAMPE[0][1], RAMPE[1][0])):
        box(m.SL, XS - w, XS + w, z - 0.30, z, d0, d1 + 0.02)
    for d0, d1, z0, z1 in RAMPE:
        n = round((z0 - z1) / 0.18)
        for i in range(1, n):
            z, a, b = z0 - (z0 - z1) * i / n, d0 + (d1 - d0) * (i - 1) / (n - 1), d0 + (d1 - d0) * i / (n - 1)
            box(m.SL, XS - w, XS + w, z - 0.30, z, a, b + 0.02)
    telaio = FACCE[0][0]                                   # la porta: due ante di legno chiuse
    it.vano(telaio, *PORTA, lambda z: 0.0, -0.50, SV, None)
    kit.frame[:] = telaio
    u0, u1, z0, z1 = PORTA
    box(m.BU, u0, u1, z0, z1, -0.55, -0.45)
    for a, b in ((u0 + 0.01, (u0 + u1) / 2 - 0.008), ((u0 + u1) / 2 + 0.008, u1 - 0.01)):
        box(m.LE, a, b, z0 + 0.02, z1 - 0.01, -0.44, -0.36)
        for p, q in ((z0 + 0.12, z0 + 0.72), (z0 + 0.84, z0 + 1.44), (z0 + 1.56, z1 - 0.13)):
            box(m.LE, a + 0.08, b - 0.08, p, q, -0.37, -0.335)
    for a, b, p, q in ((u0 - 0.24, u0 - 0.004, z0, z1), (u1 + 0.004, u1 + 0.24, z0, z1), (u0 - 0.24, u1 + 0.24, z1 + 0.004, z1 + 0.28)):
        box(m.CI, a, b, p, q, -0.06, 0.03)
    kit.frame[:] = QUADRO


# ---- la terra attorno -------------------------------------------------------------------------------------------------------
N1, N2 = it.rumore(311, 1.0), it.rumore(312, 1.0)
ter = tc.terreno(ID)
C, S = math.cos(math.radians(2.4)), math.sin(math.radians(2.4))
da_aerea = lambda p: [(x * C - d * S, d * C + x * S) for x, d in p]                          # punti letti sull'ortofoto girata di 41 gradi invece di 38,6
SENTIERI = [da_aerea(q) for q in ([(0.5, 23.2), (5.0, 21.3), (10.5, 17.0), (16.0, 11.0), (19.0, 6.0)],
                                  [(-9.0, 24.0), (-15.0, 19.0), (-19.8, 12.0), (-21.8, 6.0), (-21.2, -2.0), (-20.8, -9.0)],
                                  [(-33.0, 22.0), (-20.0, 21.0), (-9.0, 24.0), (0.5, 23.2)])]
PISTA = [(-3.0, 24.5), (-6.5, 32.0), (-10.0, 42.0), (-12.8, 54.0), (-14.4, 64.0), (-14.8, 73.0)]      # la sterrata fino alla strada del gioco
ROCCE = da_aerea([(-30.0, -13.0), (-22.0, -11.0), (-13.5, -16.0), (-5.0, -19.3), (5.0, -19.0), (11.0, -14.5), (18.0, -11.0), (26.0, -12.0), (26.0, -40.0), (-30.0, -40.0)])
RECINTO = [((-13.6, 13.1), (-13.6, -13.6), 1.36, 1.05, 1.0), ((-13.0, 12.35), (-0.75, 12.15), 0.80, 1.1, 0.8), ((-13.6, -13.6), (5.0, -14.0), 0.95, 1.2, 0.7), ((5.2, -14.0), (5.7, -7.4), 0.85, 1.3, 0.8)]      # da, a, alto, largo, sassi
X0, X1, D0, D1 = -27.0, 21.0, -25.0, 28.0


def quota(X, D):
    X, D = np.asarray(X, float), np.asarray(D, float)
    muro = np.maximum(np.maximum(np.abs(X) - 7.0, np.abs(D) - 7.0), 0)
    ds = np.min([distanza([[(p, -q) for p, q in s]], X, -D, False) for s in SENTIERI], 0)
    g = 0.10 + (0.09 * N1(X / 2.6, D / 2.6) + 0.04 * N2(X / 0.9, D / 0.9)) * liscio(0.2, 2.0, muro) * liscio(0.5, 2.2, ds) * liscio(24.0, 20.0, np.where(np.abs(X - 0.5) < 3, D + 2, 0.0))
    g = g + 0.10 * liscio(0.0, -3.0, D + 16.5) * np.abs(N2(X / 0.7, D / 0.7))                 # la roccia verso il mare è più mossa
    fuori = np.maximum(np.maximum(X - X1 + 4.0, X0 + 4.0 - X), np.maximum(D0 + 4.0 - D, D - D1 + 4.0)) + 0.7 * N1(X / 3.0, D / 3.0)
    return np.maximum(0.045 + g * liscio(4.0, 1.0, fuori), 0.045) - 0.45 * liscio(3.0, 4.4, fuori)


def suolo(x, d):
    return ter(x, d) + max(0.0, float(quota(np.array([x]), np.array([d]))[0]))


def terra():
    p = 0.68
    x, d = np.arange(X0, X1 + 0.1, p), np.arange(D0, D1 + 0.1, p)
    X, D = np.meshgrid(x, d, indexing="ij")
    base = np.array([[ter(a, b) for b in d] for a in x])
    sopra, n = quota(X, D), len(d)
    v = np.stack([X, -D, sopra + base], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(len(x) - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    s = sopra.reshape(-1)
    dentro = (np.abs(v[:, 0]) < 6.2) & (np.abs(v[:, 1]) < 6.2)
    t = t[(s[t].max(1) > -0.02) & ~dentro[t].all(1)]
    pt.solo_urto(*roccia.alleggerisci(v, t, 700))
    sent = lambda x, y: np.max([w - distanza([[(a, -b) for a, b in q]], x, y, False) for q, w in zip(SENTIERI, (1.4, 0.85, 1.0))] + [1.9 - np.hypot(x + 3.0, y + 24.0)], 0)
    ghiaia = lambda x, y: np.maximum(sent(x, y), 5.2 - np.hypot((x - 21.0) / 1.0, (y + 3.5) / 1.7)) + 0.28 * N1(x / 1.5, y / 1.5)
    sasso_ = poligono([(a, -b) for a, b in ROCCE])
    roccioso = lambda x, y: np.maximum(sasso_(x, y) + 1.5 * N2(x / 1.8, y / 1.8), -9.0)
    fitta = v, t
    for tris, metti in ((6000, pt.posa), (3000, pt.lontano)):
        v, t = roccia.alleggerisci(*fitta, tris)
        for f in (ghiaia, roccioso):
            v, t = roccia.taglia_su(v, t, f(v[:, 0], v[:, 1]), np.ones(len(t), bool))
        c = v[t].mean(1)
        mat = np.full(len(t), m.VE, object)
        mat[ghiaia(c[:, 0], c[:, 1]) > 0] = m.GH
        mat[roccioso(c[:, 0], c[:, 1]) > 0] = m.RO
        metti(v, t, mat)
    q = [PISTA[0]] + [tuple(np.array(a) + (np.array(b) - np.array(a)) * k / 4) for a, b in zip(PISTA, PISTA[1:]) for k in range(1, 5)]
    giri = []
    for i, (a, b) in enumerate(q):                         # un nastro appena sopra il terreno, coi bordi interrati
        (xa, da), (xb, db) = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
        L = math.hypot(xb - xa, db - da)
        nx, nd = -(db - da) / L, (xb - xa) / L
        l, su = 1.6 + 0.25 * float(N1(np.array([a / 2.0]), np.array([b / 2.0]))[0]), 0.13 * float(liscio(30.0, 24.0, np.array([b]))[0])
        giri.append([(a + nx * o, -(b + nd * o), ter(a + nx * o, b + nd * o) + z + su) for o, z in ((-l - 0.5, -0.14), (-l, 0.035), (0.0, 0.075), (l, 0.035), (l + 0.5, -0.14))])
    v = np.array([p for g in giri for p in g])
    t = np.array([f for i in range(len(giri) - 1) for k in range(4) for f in ([i * 5 + k, i * 5 + k + 1, i * 5 + k + 6], [i * 5 + k, i * 5 + k + 6, i * 5 + k + 5])])
    n = np.cross(v[t[0][1]] - v[t[0][0]], v[t[0][2]] - v[t[0][0]])
    t = t if n[2] > 0 else t[:, ::-1]
    for metti in (pt.posa, pt.lontano):
        metti(v, t, np.full(len(t), m.GH, object))


def secco(a, b, alto, largo, quante, seme, bozza):
    """muro di pietre a secco: un'anima scura con la sua trama e, davanti, le pietre vere, a corsi storti; la cima sale e scende."""
    g = random.Random(seme)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, ud = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    n = max(3, round(L / 1.1))
    cresta = [alto * g.uniform(0.84, 1.02) * (0.62 if i in (0, n) and quante < 0.95 else 1.0) for i in range(n + 1)]
    cima = lambda s: float(np.interp(s, [L * i / n for i in range(n + 1)], cresta))
    punto = lambda s, o, z: (a[0] + ux * s - ud * o, -(a[1] + ud * s + ux * o), z)
    v, f = [], []
    for i in range(n + 1):
        s, h = L * i / n, cresta[i]
        z = ter(a[0] + ux * s, a[1] + ud * s)
        v += [punto(s, o * largo, z + q) for o, q in ((-0.52, -0.4), (0.52, -0.4), (0.40, h * 0.86), (0.18, h * 0.97), (-0.18, h * 0.97), (-0.40, h * 0.86))]
    for i in range(n):
        f += [[6 * i + k, 6 * i + (k + 1) % 6, 6 * i + 6 + (k + 1) % 6, 6 * i + 6 + k] for k in range(6)]
    f += [list(range(6))[::-1], list(range(6 * n, 6 * n + 6))]
    kit.add(MU, v, f)
    pt.solo_urto([punto(s, o, ter(a[0] + ux * s, a[1] + ud * s) + z) for s in (0.0, L) for o, z in ((-largo / 2, -0.4), (largo / 2, -0.4), (largo * 0.42, alto * 0.93), (-largo * 0.42, alto * 0.93))],
                 [[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7]])
    passo = 0.27 / quante * (2.0 if bozza else 1.0)
    for lato in (-1, 1):
        r_, z0 = 0, 0.02
        while z0 < alto:
            s = g.uniform(0, passo)
            while s < L:
                if z0 < cima(s) * 0.95:
                    r = g.uniform(0.105, 0.185)
                    w = largo * (0.52 - 0.12 * z0 / alto)
                    pt.sasso(g, *punto(s, lato * (w - r * 0.25), ter(a[0] + ux * s, a[1] + ud * s) + z0 + g.uniform(-0.03, 0.05)), r * g.uniform(0.95, 1.2), g.choice((m.SE, m.SE, m.SE, S2)), 1.15)
                s += passo * g.uniform(0.8, 1.2)
            z0 += 0.205
            r_ += 1
    s = 0.0
    while s < L:                                           # la cima
        for o in (-0.3, 0.0, 0.3):
            r = g.uniform(0.13, 0.22)
            pt.sasso(g, *punto(s + g.uniform(-0.1, 0.1), o * largo + g.uniform(-0.05, 0.05), ter(a[0] + ux * s, a[1] + ud * s) + cima(s) * (0.99 if o == 0 else 0.92)), r, g.choice((m.SE, m.SE, S2)), 1.0)
        s += 0.30 / quante * (2.0 if bozza else 1.0)


def libero(x, d, o=0.0):
    if abs(x) < 7.0 + o and abs(d) < 7.0 + o or abs(x - XS) < 1.3 + o and 0 < d < 22.5 + o:
        return False
    if abs(x + 13.6) < 0.8 + o and abs(d) < 14 + o or -14 < x < 0 and abs(d - 12.25) < 0.8 + o or -14 < x < 6 and abs(d + 13.8) < 0.8 + o or abs(x - 5.45) < 0.9 + o and -14 < d < -7:
        return False
    return min(float(distanza([[(a, -b) for a, b in q]], np.array([[x]]), np.array([[-d]]), False)[0, 0]) for q in SENTIERI) > 1.3 + o


def attorno(bozza):
    for i, (a, b, h, w, q) in enumerate(RECINTO):
        secco(a, b, h, w, q, 600 + i, bozza)
    rocce = poligono(ROCCE)
    mucchi = (((-10.2, 7.0), 1.8, 2.4, 70), ((-11.8, 11.0), 1.0, 1.0, 16), ((3.2, -8.9), 1.5, 1.4, 46), ((-13.0, 13.2), 0.9, 0.6, 14), ((4.8, -7.8), 0.8, 0.6, 16))
    for (x, d), rx, rd, n in mucchi:                       # le pietre cadute dentro il recinto
        for _ in range(n // (2 if bozza else 1)):
            a, q = caso.uniform(0, 6.283), math.sqrt(caso.random())
            px, pd, r = x + rx * q * math.cos(a), d + rd * q * math.sin(a), caso.uniform(0.09, 0.24)
            pt.sasso(caso, px, -pd, suolo(px, pd) + r * 0.2 + (0.35 * (1 - q) if n in (46, 16) else 0.0), r, caso.choice((m.SE, m.SE, S2)), 0.95)
    # il pozzo quadrato ai piedi della scarpa
    z = suolo(-7.9, -3.0)
    for x0, x1, d0, d1 in ((-7.75, -7.5, -3.6, -2.4), (-6.75, -6.4, -3.6, -2.4), (-7.5, -6.75, -3.6, -3.35), (-7.5, -6.75, -2.65, -2.4)):
        box(m.PR, x0, x1, z - 0.5, z + 0.78, d0, d1)
    box(m.BU, -7.5, -6.75, z + 0.1, z + 0.42, -3.35, -2.65)
    for _ in range(110 if bozza else 560):
        x, d = caso.uniform(X0 + 4, X1 - 3), caso.uniform(D0 + 5, D1 - 3)
        if libero(x, d, 0.1) and float(rocce(np.array([x]), np.array([d]))[0]) < 0.5:
            pt.ciuffo(caso, caso.choice((m.RS, m.RS, m.VF)), x, -d, suolo(x, d), caso.uniform(0.12, 0.30), 0.5, 7)
    for _ in range(24 if bozza else 80):                   # ciuffi di fiori bianchi
        x, d = caso.uniform(-24, 4), caso.uniform(-10, 24)
        if libero(x, d, 0.2) and float(rocce(np.array([x]), np.array([d]))[0]) < -1:
            z = suolo(x, d)
            pt.ciuffo(caso, m.VF, x, -d, z, 0.17, 0.45, 8)
            for _ in range(6):
                p, q, h = x + caso.uniform(-0.16, 0.16), d + caso.uniform(-0.16, 0.16), z + caso.uniform(0.10, 0.19)
                kit.cyl(m.RF, p, q, h - 0.012, h + 0.014, 0.012, caso.uniform(0.022, 0.036), 5)
    for _ in range(30 if bozza else 110):
        x, d, r = caso.uniform(X0 + 4, X1 - 3), caso.uniform(D0 + 5, D1 - 3), 0.07 + 0.16 * caso.random() ** 2
        if libero(x, d, 0.2):
            pt.sasso(caso, x, -d, suolo(x, d) + r * 0.05, r, m.SE, 0.7)
    for i in range(16):                                    # affioramenti di roccia bianca verso il mare
        x, d = caso.uniform(-22, 16), caso.uniform(-21, -15.5)
        if float(rocce(np.array([x]), np.array([d]))[0]) > 0.3 and libero(x, d, 0.3):
            tc.masso(m.CO, x, d, suolo(x, d) - 0.04, caso.uniform(0.5, 1.2), 700 + i, 0.28)
    lentischi = da_aerea([(-10.5, -17.2), (-8.0, -17.0), (-4.8, -18.0), (-0.5, -17.6), (2.2, -17.3), (4.2, -18.3), (8.0, -18.8), (9.4, -17.0), (7.8, -13.0), (14.5, -18.0), (16.5, -17.0), (-13.9, -14.6), (-15.6, 12.2), (-14.6, 11.2), (-21.9, -15.0), (-16.5, -13.2)])
    for i, (x, d) in enumerate(lentischi):
        r = caso.uniform(0.6, 1.15)
        tc.cespo(m, x, d, r, r * caso.uniform(0.65, 0.95), 200 + i, int((60 if bozza else 150) * r), z0=suolo(x, d) - 0.05)
    for i, (x, d, r) in enumerate(((-4.2, 7.5, 0.55), (-3.0, 7.9, 0.7), (-1.9, 7.3, 0.5), (3.2, 7.4, 0.6), (5.2, 7.3, 0.7), (7.6, 6.2, 0.6), (-2.2, 8.9, 0.45))):      # erbacce verdi contro la scarpa
        tc.cespo(m, x, d, r, r * 0.7, 300 + i, 40 if bozza else 110, z0=suolo(x, d) - 0.05)


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        tc.tronco(m.PO, H + esce(-1.0), -1.0, H + 0.06, Z1)
        tc.tronco(m.PO, H, Z1 - 0.05, H, ZT)
        for k, h in T.quattro():
            c, W, OQ = CAD[k]
            box(m.PR, -h - OP, h + OP, Z2 - 0.05, 15.65, -0.42, OP)
            box(m.PR, c - W, c + W, 13.0, 15.5, OP, OQ)
        o = H + OP - 0.045
        box(m.PR, -o, -2.5, ZT, 18.6, -o * -1 - 3.53, o)
        box(m.PR, 3.4, 5.05, ZT, 17.0, -0.35, 4.1)
        w = SX - SP
        kit.frame[:] = [XS, 0.0, 0.0, -1.0, -1.0, 0.0]
        rado = lambda q: [q[0], q[1], q[4], q[7], q[9], q[-1]]
        A, B = rado(ARCHI[0]), rado(ARCHI[1])
        for a, b in ((-SX, -SX + SP), (SX - SP, SX)):
            prisma(m.TE, [(5.7, GIU)] + A + B + [(FILO[-1][0], GIU)] + FILO[::-1], a, b)
        prisma(m.TE, [(5.7, GIU)] + A + B + [(21.3, GIU), (21.3, 0.0), (16.2, 3.65), (14.6, 3.65), (8.08, 7.9), (5.7, 7.9)], -w, w)
        kit.frame[:] = QUADRO
        for z, d0, d1 in ((Z_ALTO, 5.60, RAMPE[0][0]), (Z_MEZZO, RAMPE[0][1], RAMPE[1][0])):
            box(m.SL, XS - w, XS + w, z - 0.15, z, d0, d1)
        for d0, d1, z0, z1 in RAMPE:
            n = round((z0 - z1) / 0.18)
            for i in range(1, n):
                z, a, b = z0 - (z0 - z1) * i / n, d0 + (d1 - d0) * (i - 1) / (n - 1), d0 + (d1 - d0) * i / (n - 1)
                box(m.SL, XS - w, XS + w, z - 0.15, z, a, b)
        z = suolo(-7.9, -3.0)
        box(m.PR, -7.75, -6.3, z - 0.5, z + 0.78, -3.6, -2.4)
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
    terra()
    attorno(bozza)
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_spigoli"] = 0.02, True        # basso: le macchie piccole dell'intonaco sono pezzi a sé, e senza restano buchi nel muro
    ob["lod1_fermi"] = ",".join((m.TE, m.LA, m.BU, m.CI, m.PR, m.MO, m.VI, m.LE, m.BI, m.SL, m.CO, SV, MU))
    ob["lod1_via"] = ",".join(m.MURI + (m.SC, m.SD, FO, OR, m.RS, m.RF, m.VF, m.SE, S2, m.VE, m.GH, m.RO, m.PEn, m.PIn, m.FE))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-1.0, gira=False))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture():
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    img = scultura.pietre_texture("squi_", 1567, {
        m.MO: rumore(0.19, 0.05), m.CI: rumore(0.13, 0.03), m.SL: rumore(0.10, 0.015), m.LA: rumore(0.10, 0.02, 256), m.SE: rumore(0.14, 0.03), S2: rumore(0.14, 0.03), OR: rumore(0.10, 0.01), SV: rumore(0.12, 0.02),
        m.BU: rumore(0.05, 0.0), m.LE: rumore(0.10, 0.0), m.FE: rumore(0.07, 0.0), m.VI: rumore(0.20, 0.05), m.VF: rumore(0.18, 0.0), m.CE: rumore(0.09, 0.01),
        m.CO: rumore(0.16, 0.05), m.VE: rumore(0.18, 0.09, 256), m.GH: rumore(0.10, 0.04, 256), m.RS: rumore(0.10, 0.0), m.RF: rumore(0.06, 0.0)})
    malta, bruno = (0.64, 0.545, 0.465), (0.60, 0.50, 0.42)
    for k, sotto, quanto, seme, macchie in ((m.PO, malta, 0.012, 1, 0.03), (m.SD, malta, 0.02, 7, 0.03), (m.SC, malta, 0.06, 6, 0.06), (m.BI, bruno, 0.01, 9, 0.05), (FO, bruno, 0.02, 10, 0.07)):
        img[k] = it.texture(k, sotto, quanto, seme, macchie=macchie)
    for k, seme, buche, forza, fuga in ((m.PE, 13, 0.32, 0.54, 0.36), (m.PEn, 13, 0.26, 0.42, 0.0), (m.PI, 15, 0.18, 0.30, 0.24), (m.PIn, 15, 0.20, 0.30, 0.0), (m.PN, 11, 0.18, 0.28, 0.18), (m.PR, 14, 0.16, 0.32, 0.30), (m.TE, 16, 0.14, 0.26, 0.26),
                                        (m.PC, 17, 0.25, 0.40, 0.20)):
        img[k] = it.eroso(k, seme, buche=buche, forza=forza, fuga=fuga, tono={m.TE: 0.07}.get(k, 0.13) if fuga > 0.2 else 0.0, chiaro=0.07)
    img[m.RO] = it.eroso(m.RO, 22, buche=0.17, forza=0.34, fuga=0.0, macchie=0.06, chiaro=0.06)
    img[MU] = pt.texture(MU, corsi=11, per_riga=9, seme=21, fuga=0.30, var=0.16)
    return img


if __name__ == "__main__":
    main()
