"""
Torre Colimena (Manduria): torre costiera del 1568 a base quadrata, della "serie di Nardò", con il piede a scarpa, il cordone, le mensole, le
caditoie in aggetto, le stanze aggiunte sul terrazzo nell'Ottocento e la scala monumentale su tre archi.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/torrecolimena_torre.blend --python Modelli/torrecolimena_torre.py [-- bozza]
    blender -b Modelli/torrecolimena_torre.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme (Tools/sorgenti/torrecolimena_torre/misure.json), pianta dalle foto aeree. Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; 0 = centro della torre; la "facciata" è quella nord, con la scala: x a destra di chi la guarda (= ovest), d verso chi guarda (= nord).
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import prisma, quattro  # noqa: E402
from kit import ball, box, tube, wedge  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import corsa, lastra  # noqa: E402

ID = "torrecolimena_torre"
P_ = "tcol_"
PO, PE, PI, PN, PM, PB, PR, MO, SC, SL, LA, TE, SG, FE, BU, VI, VF, CO = (P_ + n for n in (
    "conci_chiari", "conci_consumati", "intonaco", "conci_grigi", "patina_scura", "conci_nuovi", "parapetti", "cordoni", "scala", "gradini", "lastrico", "telai", "scuri", "ferro", "buio",
    "edera", "edera_foglie", "cotto"))
kit.COLORS.update({
    PO: (0.80, 0.715, 0.565), PE: (0.785, 0.68, 0.475), PI: (0.80, 0.735, 0.62), PN: (0.69, 0.62, 0.50), PM: (0.56, 0.505, 0.41), PB: (0.815, 0.745, 0.60), PR: (0.735, 0.665, 0.525),
    MO: (0.70, 0.63, 0.49), SC: (0.825, 0.75, 0.585), SL: (0.71, 0.665, 0.565), LA: (0.72, 0.68, 0.585), TE: (0.33, 0.20, 0.14), SG: (0.46, 0.45, 0.42), FE: (0.40, 0.40, 0.39),
    BU: (0.10, 0.09, 0.08), VI: (0.16, 0.25, 0.10), VF: (0.24, 0.37, 0.13), CO: (0.60, 0.29, 0.18)})
kit.COLORS.update({PO + "_n": (0.755, 0.685, 0.54), PI + "_n": kit.COLORS[PI]})     # gemelli per i solidi chiusi: il verso lo ricalcola kit.build
kit.TILE.update({PO + "_n": 2.0, PI + "_n": 4.0, PO: 2.0, PE: 2.0, PI: 4.0, PN: 2.0, PM: 2.0, PB: 2.0, PR: 2.0, MO: 2.0, SC: 2.0, SL: 2.0, LA: 3.0, TE: 1.0, SG: 1.0, FE: 1.0, BU: 1.0, VI: 1.0, VF: 1.0, CO: 1.0})
MURI = (PO, PE, PI, PN, PM, PB)
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + MURI            # la pelle dei muri è aperta: il verso delle facce lo decide parete()

FONDO = -1.0                                               # il terreno verso il mare cala: i muri scendono sotto
HX, HY = 6.10, 6.00                                        # mezzi lati sopra il cordone basso
SCARPA = 0.35                                              # quanto sporge il piede a terra
ZT, ZC, ZP = 5.92, 12.88, 12.95                            # cordone basso, cordone alto, piano del terrazzo
OP, OQ = 0.19, 0.63                                        # aggetto del parapetto e delle caditoie
ZA, ZD, ZK, ZB1, ZB2, ZE, ZJ = 20.38, 19.64, 18.96, 18.08, 16.30, 16.29, 16.70    # cime delle stanze sul terrazzo
SW, SE = 1.16, -0.90                                       # fianchi della scala
CASO = random.Random(1568)

esce = lambda z: SCARPA * (1 - z / ZT) if z < ZT else 0.0


# ---- muri ------------------------------------------------------------------------------------------------------------------
def parete(k, scegli, vani):
    """pelle di una faccia della torre, corso per corso: ogni concio prende il materiale da scegli(x, z); vani = [(x0, x1, z0, z1, fondo)].
    k: 0 nord, 1 ovest, 2 sud, 3 est; x corre verso destra per chi guarda quella faccia."""
    telaio, h = quattro(0.0, 0.0, HX, HY)[k]
    prima = kit.frame[:]
    kit.frame[:] = telaio
    zz = sorted({round(ZT - 0.2867 * i, 4) for i in range(0, 25) if ZT - 0.2867 * i > FONDO} | {FONDO} | {round(ZT + (ZC - 0.1 - ZT) * i / 24, 4) for i in range(25)} | {q for v in vani for q in v[2:4]})
    zz = [z for i, z in enumerate(zz) if i == 0 or z - zz[i - 1] > 0.004]
    for r, (za, zb) in enumerate(zip(zz, zz[1:])):
        wa, wb, zm = h + esce(za), h + esce(zb), (za + zb) / 2
        tagli = [x for v in vani if v[2] < zm < v[3] for x in v[:2]]
        xs = sorted({-9.0, 9.0} | {round(-6.75 + 0.5 * i + 0.25 * (r % 2), 3) for i in range(28)} | set(tagli))
        xs = [x for x in xs if abs(x) < wb - 0.05]
        xs = [x for x in xs if x in tagli or all(abs(x - t) > 0.12 for t in tagli)]
        giro, uno = [None] + xs + [None], []
        for a, b in zip(giro, giro[1:]):
            m = ((a if a is not None else -wb) + (b if b is not None else wb)) / 2
            if any(v[0] < m < v[1] and v[2] < zm < v[3] for v in vani):
                uno.append((a, b, None))
                continue
            mat = scegli(m, zm)
            if uno and uno[-1][2] == mat and uno[-1][1] == a:
                uno[-1] = (uno[-1][0], b, mat)
            else:
                uno.append((a, b, mat))
        for a, b, mat in uno:
            if mat:
                g = lambda x, z, w, s: kit.P(s * w if x is None else x, z, esce(z))
                kit.add(mat, [g(a, za, wa, -1), g(b, za, wa, 1), g(b, zb, wb, 1), g(a, zb, wb, -1)], [[0, 1, 2, 3]])
                if mat == PE:                              # conci rosi: qualcuno è rimasto in fuori
                    x, fine = (a if a is not None else -wb + 0.02), (b if b is not None else wb - 0.02)
                    while x < fine - 0.3:
                        lungo = min(CASO.uniform(0.3, 0.6), fine - x)
                        if CASO.random() < 0.34:
                            concio(PE, x + 0.01, x + lungo - 0.01, za + 0.012, zb - CASO.choice((0.012, 0.012, 0.10)), CASO.uniform(0.018, 0.045))
                        x += lungo
    for x0, x1, z0, z1, fondo in vani:                     # spalle dei vani
        for a, b, c, d in ((x0 - 0.02, x0, z0, z1), (x1, x1 + 0.02, z0, z1), (x0, x1, z1, z1 + 0.02), (x0, x1, z0 - 0.02, z0)):
            box(MO, a, b, c, d, fondo - 0.05, esce((z0 + z1) / 2) - 0.004)
    kit.frame[:] = prima
    return telaio


def fondo_lontano(k, vani, basso, alto):
    """solo da lontano: un telo liscio dietro la pelle, perché lì le pietre piccole spariscono e si vedrebbe attraverso."""
    telaio, h = quattro(0.0, 0.0, HX, HY)[k]
    prima = kit.frame[:]
    kit.frame[:] = telaio
    zz = sorted({FONDO, ZT, ZC - 0.1} | {q for v in vani for q in v[2:4]})
    for za, zb in zip(zz, zz[1:]):
        fori = sorted(v[:2] for v in vani if v[2] < (za + zb) / 2 < v[3])
        orli = [None] + [q for v in fori for q in v] + [None]
        for a, b in zip(orli[::2], orli[1::2]):
            q = []
            for x, z, s in ((a, za, -1), (b, za, 1), (b, zb, 1), (a, zb, -1)):
                q.append(kit.P(s * (h + esce(z) - 0.012) if x is None else x, z, esce(z) - 0.012))
            scultura.lontano(basso if zb <= ZT else alto, q, [[0, 1, 2, 3]])
    for x0, x1, z0, z1, _ in vani:
        if (x1 - x0) * (z1 - z0) < 0.5:
            lontana(BU, rett(x0, x1, z0, z1), 0, -0.012, False)
    kit.frame[:] = prima


def concio(mat, x0, x1, z0, z1, s):
    """un concio che sporge s dal muro, a scarpa sotto il cordone; smussato sull'orlo."""
    e = 0.012
    v = [kit.P(x, z, esce(z) - 0.01) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    v += [kit.P(x, z, esce(z) + s) for x, z in ((x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e))]
    kit.add(mat, v, [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def orlo(x, z, passo, forza):
    """un po' di disordine nei confini fra una pietra e l'altra, sempre uguale a sé stesso."""
    return forza * math.sin(z * 5.1 + passo) + forza * 0.7 * math.sin(z * 11.3 + x * 0.7 + passo * 2)


def nord(x, z):
    if 3.80 + orlo(x, z, 1, 0.16) < x < 4.45 + orlo(x, z, 3, 0.18) and z > 2.2:
        return PM                                          # la colata nera sotto il parapetto rotto
    if z < 5.4 and 1.9 < x < 4.9 + orlo(x, z, 2, 0.5) and (z < 3.4 + orlo(z, x, 5, 0.8) or CASO.random() < 0.08):
        return PM
    if z > ZT and -1.9 < x < 2.75 + orlo(x, z, 4, 0.18) and z < 11.2 + orlo(z, x, 3, 0.3):
        return PI if CASO.random() < 0.97 else PN
    if x < -2.1 and z > ZT:
        return PM if CASO.random() < 0.05 else PN
    if z > ZT and x > 4.45:
        return PN if CASO.random() < 0.5 else PO
    return PN if CASO.random() < 0.96 else PO


def ovest(x, z):
    if z < 1.95 + 0.55 * (x > -1.0) and x < 1.2 or z < 2.5 and x > 2.4:
        return PB
    if z < ZT:
        return PE if CASO.random() < 0.9 else PO
    if x < -4.6 + orlo(x, z, 2, 0.35):
        return PE if z < 11.0 and CASO.random() < 0.55 else PO
    if z < 8.9 + orlo(z, x, 1, 0.5) - 0.28 * max(0.0, x + 2.0):
        return PE if CASO.random() < 0.8 else PO
    if x > 5.2 and z < 8.5:
        return PE
    return PI if CASO.random() < 0.86 else PO


def mare(x, z):
    if z < ZT:
        return PE if CASO.random() < 0.85 else PO
    chiazza = math.sin(x * 0.9 + 1.3 * math.sin(z * 0.8)) + math.sin(z * 1.1 + 0.8 * x)
    if z > 7.5 and chiazza > 0.75:
        return PI
    return PE if chiazza < -1.0 or CASO.random() < 0.10 else PO


FINESTRE = {0: [(-0.27, 0.75, 6.20, 8.24, -0.24), (0.02, 0.42, 9.12, 9.62, -0.24), (-2.34, -2.05, 7.23, 8.31, -0.30)],
            1: [(-5.18, -4.56, 11.02, 11.97, -0.20), (-2.00, -1.21, 7.03, 8.34, -0.20)],
            2: [], 3: [(1.45, 2.18, 7.35, 8.75, -0.20)]}


def torre():
    for k, f in enumerate((nord, ovest, mare, mare)):
        telaio = parete(k, f, FINESTRE[k])
        fondo_lontano(k, FINESTRE[k], (PN, PE, PE, PE)[k], (PN, PI, PO, PO)[k])
        prima = kit.frame[:]
        kit.frame[:] = telaio
        for i, (x0, x1, z0, z1, fondo) in enumerate(FINESTRE[k]):
            if k == 0 and i == 2:
                box(BU, x0, x1, z0, z1, fondo - 0.04, fondo)
                continue
            t = 0.055
            box(BU, x0, x1, z0, z1, fondo - 0.05, fondo)
            for a, b, c, d in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0 + t, x1 - t, z1 - t, z1), (x0 + t, x1 - t, z0, z0 + t)):
                box(TE, a, b, c, d, fondo - 0.02, fondo + 0.07)
            box(SG, x0 + t, x1 - t, z0 + t, z1 - t, fondo - 0.02, fondo + 0.025)
            if k or i == 0:                                # stecche degli scuri
                m = (x0 + x1) / 2
                box(TE, m - 0.02, m + 0.02, z0 + t, z1 - t, fondo, fondo + 0.045)
            if k == 1 and i == 1 or k == 3:                # architrave e davanzale rosi
                box(PO + "_n", x0 - 0.22, x1 + 0.14, z1 + 0.05, z1 + 0.20, -0.05, 0.05)
                box(PO + "_n", x0 - 0.08, x1 + 0.10, z0 - 0.12, z0 - 0.02, -0.05, 0.045)
        kit.frame[:] = prima
    # la porta: riquadro di pietra liscia (forse la sede del ponte levatoio) e targa
    for x0, x1, z0, z1 in ((-0.60, -0.30, 6.2, 9.68), (0.78, 0.90, 6.2, 9.68), (-0.30, 0.78, 9.66, 9.80), (-0.30, 0.78, 8.27, 9.08)):
        box(PI + "_n", x0, x1, z0, z1, HY - 0.05, HY + (0.02 if z1 < 9.7 else 0.05))
    box(FE, 1.12, 1.48, 7.88, 8.10, HY - 0.01, HY + 0.03)
    giro = [(s * HX, t * HY) for s, t in ((0, 1), (-1, 1), (-1, -1), (1, -1), (1, 1), (0, 1))]
    tondo = lambda c, z, r, n=8: [(c + r * math.sin(math.pi * i / n), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    corsa(MO, giro, tondo(0.02, ZT, 0.125, 6), -0.1)       # cordone basso
    box(PR, -HX + 0.3, HX - 0.3, ZC - 0.35, ZP - 0.02, -HY + 0.3, HY - 0.3)
    lastra(LA, [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)], ZP - 0.1, ZP)
    corona(tondo)


# ---- coronamento -----------------------------------------------------------------------------------------------------------
def mensola(x, w, z0, z1, sp, mat=PR):
    """mensola coi quarti di tondo: x = asse, w = mezza larghezza, sp = sporgenza."""
    pr = [(-0.05, z0 - 0.10)] + [(sp * math.sin(t), z0 + 0.20 - 0.24 * math.cos(t)) for t in (math.pi / 2 * i / 4 for i in range(1, 5))] + [(sp, z1), (-0.05, z1)]
    wedge(mat, x - w, x + w, pr)


CADITOIE = {0: [(2.86, 3.90, 14.53), (-0.46, 0.76, 14.53)], 1: [(-2.23, -0.92, 14.47), (0.95, 2.30, 14.44)], 2: [(-1.85, -0.55, 14.30), (0.10, 1.35, 14.30)], 3: [(-2.55, -1.25, 14.30), (1.10, 2.40, 14.30)]}
PERSE = {0: [(-3.95, -2.80)]}                              # qui restano le mensole grandi ma la caditoia non c'è più


def merlo(x0, x1, z0, cima, d0, d1, mat=PR):
    """pezzo di parapetto con la cima consumata: cima = quota o elenco di quote da sinistra a destra."""
    if not isinstance(cima, (list, tuple)):
        cima = [cima + CASO.uniform(-0.035, 0.035) for _ in range(max(2, round((x1 - x0) / 0.7) + 1))]
    n = len(cima) - 1
    prisma(mat, [(x0, z0), (x1, z0)] + [(x0 + (x1 - x0) * i / n, cima[i]) for i in range(n, -1, -1)], d0, d1)


def davanzale(x0, x1, z, largo=0.95):
    """fondo di una cannoniera, che scende verso fuori."""
    wedge(PR, x0, x1, [(OP, ZC), (OP, z), (OP - largo, z + 0.20), (OP - largo, ZC)])


def corona(tondo):
    for k, (telaio, h) in enumerate(quattro(0.0, 0.0, HX, HY)):
        prima = kit.frame[:]
        kit.frame[:] = telaio
        grandi = CADITOIE[k] + PERSE.get(k, [])
        # lastra sulle mensole e cordone alto, che gira attorno alle caditoie
        wedge(PR, -h - (OP if k % 2 == 0 else -0.02), h + (OP if k % 2 == 0 else -0.02), [(-0.1, ZC - 0.16), (OP - 0.02, ZC - 0.16), (OP - 0.02, ZC + 0.03), (-0.1, ZC + 0.03)])
        pl, sotto = [(-h - OP, OP)], []
        for x0, x1, _ in sorted(CADITOIE[k]):
            pl += [(x0, OP), (x0, OQ), (x1, OQ), (x1, OP)]
        pl.append((h + OP, OP))
        capi = scultura.scosta(pl, 0.0)
        corsa(MO, capi, tondo(0.0, ZC, 0.125, 6), -0.12)
        for s in (-1, 1):                                  # gomito del cordone agli spigoli
            ball(MO, s * (h + OP), ZC, OP, 0.128, 8)
        x, passo = -h + 0.04, 0.545
        n = round((2 * h - 0.08) / passo)
        for i in range(n + 1):
            x = -h + 0.04 + (2 * h - 0.08) * i / n
            if any(a - 0.24 < x < b + 0.24 for a, b, _ in ((*g[:2], 0) for g in grandi)) and not any(a + 0.30 < x < b - 0.30 for a, b in PERSE.get(k, [])):
                continue
            mensola(x + CASO.uniform(-0.03, 0.03), 0.105, 12.42, ZC - 0.14, 0.26)
        for x0, x1, *_ in grandi:
            for c in (x0 + 0.13, x1 - 0.13):               # mensoloni a due gradini
                mensola(c, 0.155, 12.02, 12.50, 0.30)
                mensola(c, 0.155, 12.42, ZC - 0.10, OQ if len(_) else 0.36)
        for x0, x1, cima in CADITOIE[k]:
            box(PR, x0, x1, ZC + 0.02, cima - 0.13, OQ - 0.24, OQ)
            for a, b in ((x0, x0 + 0.24), (x1 - 0.24, x1)):
                box(PR, a, b, ZC + 0.02, cima - 0.13, -0.05, OQ - 0.24)
            box(PR, x0 + 0.24, x1 - 0.24, cima - 0.33, cima - 0.13, -0.05, OQ - 0.24)
            corsa(MO, [(x0, -0.05), (x0, OQ), (x1, OQ), (x1, -0.05)], [(0.0, cima - 0.17), (0.035, cima - 0.14), (0.035, cima - 0.09), (0.085, cima - 0.05), (0.085, cima)], -0.4)
            box(PR, x0 + 0.2, x1 - 0.2, cima - 0.12, cima - 0.02, -0.5, OQ - 0.2)
            m = (x0 + x1) / 2
            box(BU, m - 0.03, m + 0.03, 13.55, 13.95, OQ - 0.02, OQ + 0.004)
        kit.frame[:] = prima
    z = ZC + 0.02
    F = quattro(0.0, 0.0, HX, HY)
    base = kit.frame[:]
    # nord
    kit.frame[:], h = F[0]
    merlo(5.33, h + OP, z, [13.62, 14.02, 14.12, 14.10], OP - 0.78, OP)
    merlo(3.88, 5.35, z, [13.50, 13.40, 13.46, 13.52, 13.66], OP - 0.60, OP)
    for x0, x1 in ((2.20, 2.88), (0.74, 1.15), (-0.95, -0.44), (-2.83, -2.10)):
        merlo(x0, x1, z, [14.50, 14.50], OP - 0.75, OP)
    for x0, x1, a, b in ((1.13, 2.22, 13.60, 14.27), (-2.12, -0.93, 13.62, 14.36)):      # cannoniere chiuse da un lastrone
        box(PR, x0, x1, z, a, OP - 0.75, OP)
        box(PR, x0, x1, b, 14.50, OP - 0.75, OP + 0.02)
    merlo(1.0, 2.9, 14.48, [14.56, 14.58, 14.55], OP - 0.8, OP + 0.05)
    merlo(-2.1, -0.4, 14.48, [14.54, 14.57, 14.55], OP - 0.8, OP + 0.05)
    merlo(-3.35, -2.81, z, [13.12, 13.30, 13.95, 14.25], OP - 0.6, OP)
    merlo(-h - OP, -3.33, z, [13.80, 13.78, 13.80, 13.76, 13.12], OP - 0.55, OP)
    # ovest
    kit.frame[:], h = F[1]
    merlo(-h - OP + 0.02, -4.33, z, [14.10, 14.13, 14.06, 14.03], OP - 0.72, OP)
    davanzale(-4.35, -2.80, 13.50)
    merlo(-2.82, -2.21, z, [14.52, 14.54], OP - 1.05, OP)
    davanzale(-0.94, 0.42, 13.46)
    merlo(0.40, 0.97, z, [14.46, 14.49], OP - 1.05, OP)
    davanzale(2.28, 4.26, 13.50, 0.75)
    merlo(4.24, h + OP - 0.02, z, [13.80, 13.86, 13.80, 13.74], OP - 0.72, OP)
    # sud ed est: non fotografati da vicino, parapetto basso
    for k in (2, 3):
        kit.frame[:], h = F[k]
        e = 0.0 if k == 2 else 0.02
        bordi = [-h - OP + e] + [q for c in CADITOIE[k] for q in c[:2]] + [h + OP - e]
        for x0, x1 in zip(bordi[::2], bordi[1::2]):
            merlo(x0 - (0.02 if x0 > -h else 0), x1 + (0.02 if x1 < h else 0), z, 13.76, OP - 0.42, OP)
    kit.frame[:] = base


# ---- stanze sul terrazzo ---------------------------------------------------------------------------------------------------
def stanza(x0, x1, d0, d1, cima, mat, cornice=0.07, parapetto=0.16):
    """corpo con il tetto piano incassato dentro un muretto; cornice = quanto sporge l'ultimo corso."""
    box(mat, x0, x1, ZP - 0.05, cima - parapetto, d0, d1)
    g, c = 0.24, cornice
    for a, b, e, f in ((x0 - c, x1 + c, d1 - g, d1 + c), (x0 - c, x1 + c, d0 - c, d0 + g), (x0 - c, x0 + g, d0 + g, d1 - g), (x1 - g, x1 + c, d0 + g, d1 - g)):
        box(MO if c else mat, a, b, cima - parapetto - (0 if c else 0.01), cima, e, f)
    lastra(LA, [(x0 + g - 0.02, d0 + g - 0.02), (x1 - g + 0.02, d0 + g - 0.02), (x1 - g + 0.02, d1 - g + 0.02), (x0 + g - 0.02, d1 - g + 0.02)], cima - parapetto - 0.01, cima - parapetto + 0.02)


def vano(x0, x1, z0, z1, d, telaio=True):
    """finestra scura sul piano d (di pochi centimetri in fuori dal muro, con la mostra)."""
    box(BU, x0, x1, z0, z1, d - 0.05, d + 0.006)
    if telaio:
        for a, b, c, e in ((x0 - 0.12, x0, z0, z1), (x1, x1 + 0.12, z0, z1), (x0 - 0.12, x1 + 0.12, z1, z1 + 0.14), (x0 - 0.14, x1 + 0.14, z0 - 0.10, z0)):
            box(MO, a, b, c, e, d - 0.05, d + 0.045)


def stanze():
    A, K = (-1.58, 2.91, -0.66, 4.57), (-5.75, 3.54, -5.62, -0.45)
    stanza(*A, ZA, PO + "_n")
    stanza(*K, ZK, PO + "_n", 0.0, 0.22)
    box(PO + "_n", -5.75, -1.60, ZP, ZK - 0.02, -0.5, 0.25)                               # il muro verso il terrazzino di levante è più avanti
    box(PR, 2.90, 3.52, ZP, ZD, -0.60, -0.33)                                              # testata del muro che sale fra le due stanze
    # vano della scala interna: tetto piano, poi in discesa verso il corpo basso
    base = kit.frame[:]
    prisma_x(PR, [(3.54, ZP), (3.54, ZB1), (1.90, ZB1 - 0.02), (1.45, ZB1 - 0.27), (-0.05, ZB2 - 0.05), (-0.05, ZP)], 2.90, 3.83)
    box(PO + "_n", 2.90, 5.48, ZP, ZB2, -3.10, 3.57)
    box(PR, 2.90, 5.54, ZB2 - 0.02, ZB2 + 0.05, -3.12, 3.62)
    box(PO + "_n", 5.0, 6.66, 14.30, ZE - 0.05, -2.20, -1.01)                              # stanzino a sbalzo sulla caditoia
    box(PR, 4.95, 6.70, ZE - 0.06, ZE + 0.02, -2.24, -0.97)
    box(PO + "_n", -2.75, -1.57, ZP, ZJ, 1.0, 4.2)
    box(PR, -2.80, -1.57, ZJ - 0.02, ZJ + 0.05, 0.95, 4.25)
    tube(MO, (-2.70, ZJ + 0.17, 3.9), (-1.6, ZJ + 0.17, 3.9), 0.10, seg=8)                 # tubo di terracotta fra camino e stanza alta
    # aperture
    vano(0.66, 0.86, 17.30, 17.65, 4.57, False)
    box(PI + "_n", 0.02, 0.64, 16.75, 17.20, 4.5, 4.585)
    box(BU, 4.72, 4.95, ZP + 0.05, 16.0, 3.50, 3.576)
    F = quattro(0.0, 0.0, 0.0, 0.0)
    kit.frame[:] = F[1][0]                                 # verso ovest: x = -d, piano = x
    box(BU, 1.46, 1.70, 14.55, 15.0, 6.60, 6.668)
    tube(FE, (-3.80, 13.2, 3.02), (-3.80, 19.0, 3.02), 0.055, seg=6)                       # pluviale con l'imbuto
    tube(FE, (-3.80, 19.0, 3.02), (-3.80, 19.32, 3.04), 0.06, 0.15, seg=8)
    vano(3.0, 3.18, 18.25, 18.42, 3.54, False)
    kit.frame[:] = F[3][0]                                 # verso est: x = d
    vano(2.75, 3.60, 17.05, 18.10, 1.58)
    vano(2.80, 3.55, 14.05, 15.20, 2.75)
    vano(-2.60, -1.65, 14.45, 16.45, 5.75)
    kit.frame[:] = base
    camino()


def prisma_x(mat, pts, x0, x1):
    """profilo (d, z) estruso lungo x, col verso giusto comunque siano dati i punti."""
    kit.wedge(mat, x0, x1, pts)


def camino():
    """la canna del grande camino, a obelisco, piantata sul parapetto."""
    cx, cd = -2.28, 5.41

    def tronco(mat, z0, z1, r0, r1):
        v = [kit.P(cx + a * r, z, cd + b * r) for z, r in ((z0, r0), (z1, r1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    tronco(PR, ZP, 16.36, 0.49, 0.485)
    tronco(MO, 16.36, 16.46, 0.535, 0.515)
    tronco(PR, 16.46, 18.62, 0.47, 0.265)
    tronco(MO, 18.62, 18.70, 0.33, 0.31)
    tronco(PR, 18.70, 19.72, 0.225, 0.215)


# ---- scala -----------------------------------------------------------------------------------------------------------------
ARCHI = ((7.34, 1.08, 4.28), (12.785, 1.115, 3.02), (17.70, 1.00, 1.70))       # centro (d), raggio, imposta
RAMPE = ((11.32, 6.20, 13.62, 4.80, 8), (14.90, 4.80, 17.16, 3.08, 9), (18.58, 3.08, 21.10, 0.90, 11))
CRESTA = [(5.95, 7.03), (11.47, 7.14), (13.61, 5.69), (14.88, 5.73), (17.13, 4.00), (18.57, 3.99), (20.75, 2.24)]


def pancia(archi, n, da=5.95, a=21.12):
    """bordo di sotto della scala: a terra fra un arco e l'altro, da d grande a d piccolo."""
    q = [(a, FONDO)]
    for c, r, zi in archi[::-1]:
        q += [(c + r, FONDO)] + [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))] + ([(c - r, FONDO)] if c - r > 6.3 else [])
    if q[-1][0] > 6.3:
        q.append((da, FONDO))
    else:                                                  # l'ultimo arco si appoggia alla torre
        q.append((da, q[-1][1]))
    return q


def gradoni(liscia=False):
    q = [(5.95, 6.20)]
    for d0, z0, d1, z1, n in RAMPE:
        if liscia:
            q += [(d0, z0), (d1, z1)]
            continue
        a, p = (z0 - z1) / n, (d1 - d0) / (n - 1)
        for i in range(n):
            q += [(d0 + p * i, z0 - a * i), (d0 + p * i, z0 - a * (i + 1))]
    return q + [(21.12, 0.90)]


def scala():
    n = 14
    kit.wedge(SL, SE + 0.24, SW - 0.24, gradoni() + pancia(ARCHI, n))
    for x0, x1, archi in ((SW - 0.24, SW, ARCHI), (SE, SE + 0.24, ARCHI[:2])):
        kit.wedge(SC, x0, x1, CRESTA + [(20.95, 1.10), (21.0, FONDO)] + pancia(archi, n, a=20.99)[1:])
        # copertina consumata dei parapetti
        for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:]):
            kit.wedge(PR, x0 - 0.025, x1 + 0.025, [(da, za - 0.10), (db, zb - 0.10), (db, zb + 0.03), (da, za + 0.03)])
    # ghiere degli archi
    F = quattro(0.0, 0.0, 0.0, 0.0)
    base = kit.frame[:]
    for k, piano, s in ((1, SW, -1), (3, -SE, 1)):
        kit.frame[:] = F[k][0]
        for c, r, zi in ARCHI[:3 if k == 1 else 2]:
            giro = [(s * c + rr * math.cos(t), zi + rr * math.sin(t)) for rr in (r + 0.004, r + 0.30) for t in (math.pi * i / 14 for i in range(15))]
            m = len(giro) // 2
            for i in range(0, 14):
                if s * (s * c + r * math.cos(math.pi * (i + 0.5) / 14)) < 6.1:
                    continue
                q = [giro[i], giro[m + i], giro[m + i + 1], giro[i + 1]]
                prisma(PO + "_n" if i % 2 else SC, q, piano - 0.02, piano + 0.022)
    # conci rimasti in fuori sui fianchi consumati
    for k, piano, s in ((1, SW, -1), (3, -SE, 1)):
        kit.frame[:] = F[k][0]
        for r in range(2, 25):
            z, d = 0.285 * r - 0.28, 6.4 + 0.25 * (r % 2)
            while d < 20.1:
                lungo = CASO.uniform(0.32, 0.62)
                alto = next(za + (zb - za) * (d + lungo - da) / (db - da) for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:]) if da <= d + lungo <= db)
                libero = all(abs(d + lungo / 2 - c) > q + 0.62 or z > zi + q + 0.42 for c, q, zi in ARCHI)
                if libero and z + 0.42 < alto and CASO.random() < 0.20:
                    a, b = sorted((s * (d + 0.01), s * (d + lungo - 0.01)))
                    box(SC, a, b, z + 0.012, z + 0.273, piano - 0.03, piano + CASO.uniform(0.015, 0.035))
                d += lungo
    # cancelletto dell'ultimo arco, chiuso in fondo dal muro di levante
    kit.frame[:] = F[1][0]
    c, r, _ = ARCHI[2]
    for z in (0.12, 1.28):
        box(FE, -c - r, -c + r, z, z + 0.04, SW - 0.20, SW - 0.16)
    for i in range(1, 16):
        x = -c - r + 2 * r * i / 16
        box(FE, x - 0.011, x + 0.011, 0.02, 1.42, SW - 0.19, SW - 0.168)
    kit.frame[:] = base
    # pianerottolo in basso: si sale da ponente con cinque gradini, poi si gira
    box(SL, SE, 1.35, FONDO, 0.90, 21.08, 23.02)
    for i in range(1, 5):
        box(SL, 1.30, 1.35 + 0.34 * i, FONDO, 0.90 - 0.18 * i, 21.10, 23.02 - 0.001 * i)
    prisma(SC, [(-2.75, FONDO), (3.15, FONDO), (3.15, 0.92), (1.95, 1.62), (1.0, 1.65), (-2.75, 1.58)], 23.0, 23.30)
    prisma(PR, [(3.18, 0.92), (3.18, 1.00), (1.96, 1.70), (1.0, 1.73), (-2.78, 1.66), (-2.78, 1.57), (1.0, 1.64), (1.95, 1.61)], 22.97, 23.33)
    # cassone di pietra della bouganville
    for x0, x1, d0, d1 in ((-2.75, -0.88, 20.95, 21.25), (-2.75, -0.88, 17.30, 17.60), (-2.75, -2.45, 17.60, 20.95)):
        box(SC, x0, x1, FONDO, 2.12, d0, d1)
        box(PR, x0 - 0.03, x1 + 0.03, 2.10, 2.19, d0 - 0.03, d1 + 0.03)
    box(BU, -2.46, -0.89, FONDO, 1.62, 17.59, 20.96)
    for z in (1.05, 1.45):                                 # stanga di legno sul lato di levante
        tube(TE, (-0.95, z, 21.2), (-0.95, z, 23.05), 0.045, seg=6)
    # cassette di cotto sui gradini, addossate al parapetto
    for d, z in ((20.45, 1.70), (19.55, 2.48), (18.0, 3.08), (15.7, 4.42), (14.3, 4.80)):
        box(CO, -0.62, -0.34, z, z + 0.20, d - 0.32, d + 0.32)
        for t in (-0.2, 0.0, 0.2):
            ball(VF, -0.48, z + 0.27, d + t, 0.13, 5)


# ---- rampicante ------------------------------------------------------------------------------------------------------------
EDERE = (([(0.05, 1.85, 0.75), (2.0, 1.80, 0.62), (4.5, 1.72, 0.60), (6.3, 1.72, 0.62), (8.6, 1.70, 0.68), (10.2, 1.72, 0.66), (11.4, 1.74, 0.50), (12.45, 1.76, 0.34)], 1100),
         ([(0.05, -2.05, 0.60), (1.8, -2.10, 0.42), (3.6, -2.25, 0.34), (5.2, -2.45, 0.32), (6.2, -2.55, 0.22)], 420))


def edera():
    """due rampicanti sul lato ovest (foto 2015-2026): un fondo scuro e tante foglie a punta."""
    base = kit.frame[:]
    kit.frame[:] = quattro(0.0, 0.0, HX, HY)[1][0]
    for linea, quante in EDERE:
        def dove(z):
            for (za, xa, wa), (zb, xb, wb) in zip(linea, linea[1:]):
                if z <= zb:
                    t = (z - za) / (zb - za)
                    return xa + (xb - xa) * t, (wa + (wb - wa) * t)
            return linea[-1][1:]
        zz = [linea[0][0] + (linea[-1][0] - linea[0][0]) * i / 26 for i in range(27)]
        giri = []
        for z in zz:
            x, w = dove(z)
            w *= 0.86
            giri.append([kit.P(x - w * CASO.uniform(0.8, 1.0), z, esce(z) - 0.01), kit.P(x - w * 0.6, z, esce(z) + 0.10), kit.P(x + w * 0.6, z, esce(z) + 0.11), kit.P(x + w * CASO.uniform(0.8, 1.0), z, esce(z) - 0.01)])
        m = len(giri)
        kit.add(VI, [p for g in giri for p in g], [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(m - 1) for j in range(4)] + [[3, 2, 1, 0], [4 * m - 4, 4 * m - 3, 4 * m - 2, 4 * m - 1]])
        for _ in range(quante):
            z = CASO.uniform(linea[0][0], linea[-1][0] + 0.1)
            x, w = dove(z)
            u = max(-1.25, min(1.25, CASO.gauss(0, 0.55)))
            r, d = CASO.uniform(0.11, 0.20), esce(z) + 0.02 + 0.12 * (1 - min(1.0, u * u)) + CASO.uniform(0.0, 0.05)
            a = CASO.uniform(-0.6, 0.6)
            p = [(-r * 0.75, 0.25 * r), (r * 0.75, 0.25 * r), (0.0, -r)]
            v = [kit.P(x + u * w + c * math.cos(a) - e * math.sin(a), z + c * math.sin(a) + e * math.cos(a), d + (0.05 if e < 0 else 0.0)) for c, e in p] + [kit.P(x + u * w, z, d - 0.05)]
            kit.add(VF, v, [[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]])
    kit.frame[:] = base


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def masse():
    def f():
        a, b, r = HX + esce(FONDO), HY + esce(FONDO), ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for (xa, da, za), (xb, db, zb) in (((a, b, FONDO), (HX, HY, ZT)), ((HX, HY, ZT), (HX, HY, 12.4)), ((HX + 0.3, HY + 0.3, 12.4), (HX + 0.3, HY + 0.3, 13.7))):
            v = [kit.P(s * x, z, t * d) for x, d, z in ((xa, da, za), (xb, db, zb)) for s, t in r]
            kit.add(PO, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        for x0, x1, d0, d1, z in ((-1.58, 2.91, -0.66, 4.57, ZA), (-5.75, 3.54, -5.62, 0.0, ZK), (2.9, 5.48, -3.1, 3.57, ZB2), (-2.75, -1.57, 1.0, 4.2, ZJ), (-2.75, -1.8, 4.95, 5.9, 19.6)):
            box(PO, x0, x1, 13.6, z, d0, d1)
        kit.wedge(SL, SE + 0.22, SW - 0.22, gradoni(True) + pancia(ARCHI, 6))
        for x0, x1, archi in ((SW - 0.24, SW, ARCHI), (SE, SE + 0.24, ARCHI[:2])):
            kit.wedge(SC, x0, x1, CRESTA + [(20.95, 1.10), (21.0, FONDO)] + pancia(archi, 6, a=20.99)[1:])
        c, q, _ = ARCHI[2]
        box(FE, SW - 0.22, SW - 0.14, FONDO, 1.45, c - q, c + q)
        box(SL, SE, 1.35, FONDO, 0.90, 21.08, 23.02)
        prisma(SL, [(1.35, FONDO), (3.43, FONDO), (3.43, -0.20), (1.35, 0.90)], 21.10, 23.0)
        prisma(SC, [(-2.75, FONDO), (3.15, FONDO), (3.15, 0.95), (1.95, 1.70), (-2.75, 1.70)], 23.0, 23.30)
        box(TE, -1.0, -0.9, FONDO, 1.5, 21.2, 23.05)
        box(SC, -2.75, -0.89, FONDO, 2.19, 17.30, 21.25)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    stanze()
    scala()
    edera()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join(MURI + (PO + "_n", LA, VI, BU, SC, SL, SG))
    ob["lod1_via"] = ",".join((VF, FE, CO))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    conci = lambda v, fuga, m: ("conci", 256, 7, 4, v, fuga, m)
    img = scultura.pietre_texture("torrecolimena_", 1568, {
        PO: conci(0.045, 0.90, 0.05), PE: conci(0.085, 0.80, 0.08), PI: rumore(0.055, 0.004), PN: conci(0.055, 0.92, 0.07), PM: conci(0.07, 0.95, 0.10), PB: conci(0.035, 0.90, 0.03),
        PO + "_n": conci(0.045, 0.92, 0.06), PI + "_n": rumore(0.055, 0.004), PR: rumore(0.075, 0.015), MO: rumore(0.12, 0.02), SC: conci(0.05, 0.90, 0.06), SL: rumore(0.08, 0.01), LA: ("conci", 128, 5, 4, 0.05, 0.90, 0.05),
        TE: rumore(0.10, 0.0), SG: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), BU: rumore(0.05, 0.0), VI: rumore(0.20, 0.05), VF: rumore(0.18, 0.0), CO: rumore(0.08, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
