"""
Torre Santa Caterina (marina di Nardò): torre costiera della "serie di Nardò", in cima alla pineta sopra Santa Caterina. Corpo quadrato col piede a
scarpa, cordone, mensole e caditoie, torretta di guardia sull'angolo, scalone su tre archi con il muro di testa a trapezio. È com'è oggi, dopo il restauro.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md. Parente stretta: Modelli/torrecolimena_torre.py.

    blender -b Modelli/santacaterina_torre.blend --python Modelli/santacaterina_torre.py [-- bozza]
    blender -b Modelli/santacaterina_torre.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme (Tools/sorgenti/santacaterina_torre/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; la facciata è quella est, con la scala: x a destra di chi la guarda (= nord), d verso chi guarda (= est), 0 = centro della torre.
Il punto del luogo (0 del file) sta 5 m davanti al centro, dove il terreno è in piano: dietro la collina scende e i muri scendono con lei.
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

ID = "santacaterina_torre"
P_ = "scat_"
PO, PE, PI, PN, PR, MO, SC, SN, CI, SL, LA, LB, LI, FE, BU, VI, VF, RO, SD = (P_ + n for n in (
    "conci", "conci_consumati", "conci_lisci", "conci_grigi", "parapetti", "cordoni", "fianchi_scala", "conci_nuovi", "cimasa", "gradini", "lastrico", "piazzola",
    "licheni", "ferro", "buio", "edera", "edera_foglie", "roccia", "passaggi"))
kit.COLORS.update({
    PO: (0.795, 0.705, 0.585), PE: (0.785, 0.675, 0.525), PI: (0.80, 0.735, 0.635), PN: (0.70, 0.635, 0.54), PR: (0.715, 0.645, 0.54), MO: (0.67, 0.60, 0.49), SC: (0.825, 0.73, 0.58),
    SN: (0.77, 0.64, 0.47), CI: (0.735, 0.68, 0.575), SL: (0.70, 0.625, 0.515), LA: (0.70, 0.65, 0.555), LB: (0.86, 0.835, 0.77), LI: (0.72, 0.52, 0.20), FE: (0.24, 0.19, 0.16),
    BU: (0.10, 0.09, 0.08), VI: (0.16, 0.25, 0.10), VF: (0.24, 0.37, 0.13), RO: (0.74, 0.70, 0.62), SD: (0.60, 0.525, 0.415)})
kit.COLORS.update({PO + "_n": kit.COLORS[PO], PI + "_n": kit.COLORS[PI]})               # gemelli per i solidi chiusi: il verso lo ricalcola kit.build
kit.TILE.update({m: 2.0 for m in (PO, PE, PI, PN, PR, MO, SC, SD, SN, CI, SL, PO + "_n", PI + "_n")})
kit.TILE.update({LA: 3.0, LB: 3.0, LI: 1.0, FE: 1.0, BU: 1.0, VI: 1.0, VF: 1.0, RO: 3.0})
MURI = (PO, PE, PI, PN)
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + MURI            # la pelle dei muri è aperta: il verso delle facce lo decide parete()

AVANTI = 5.0                                               # dal centro della torre al punto del luogo
FONDO = -3.7                                               # a ponente il terreno cala di tre metri
H = 6.41                                                   # mezzo lato sopra il cordone
SCARPA = 0.45                                              # quanto sporge il piede a terra
ZT, ZC, ZP = 6.68, 13.0, 12.86                             # cordone, cornice, piano del terrazzo
OP, OQ = 0.16, 0.54                                        # aggetto del parapetto e delle caditoie
CORSO = 0.25                                               # altezza dei conci
CASO = random.Random(1565)
QUADRO = [0.0, AVANTI, 1.0, 0.0, 0.0, -1.0]                # centro della torre, assi dritti
G = 0.021                                                  # lo scalone non è in squadra: va un po' verso nord
OBLIQUO = [0.07 - 12 * G, AVANTI, 1.0, 0.0, G, -1.0]       # x = 0 sull'asse dello scalone

esce = lambda z: SCARPA * (1 - z / ZT) if z < ZT else 0.0


# ---- muri ------------------------------------------------------------------------------------------------------------------
def parete(k, scegli, vani):
    """pelle di una faccia della torre, corso per corso: ogni concio prende il materiale da scegli(x, z); vani = [(x0, x1, z0, z1, fondo)].
    k: 0 est (scala), 1 nord, 2 ovest (mare), 3 sud; x corre verso destra per chi guarda quella faccia."""
    telaio, h = quattro(0.0, 0.0, H, H)[k]
    prima = kit.frame[:]
    kit.frame[:] = telaio
    zz = sorted({round(ZT - CORSO * i, 4) for i in range(0, 60) if ZT - CORSO * i > FONDO + 0.05} | {FONDO} | {round(ZT + (ZC - 0.1 - ZT) * i / 25, 4) for i in range(26)} | {q for v in vani for q in v[2:4]})
    zz = [z for i, z in enumerate(zz) if i == 0 or z - zz[i - 1] > 0.004]
    for r, (za, zb) in enumerate(zip(zz, zz[1:])):
        wa, wb, zm = h + esce(za), h + esce(zb), (za + zb) / 2
        tagli = [x for v in vani if v[2] < zm < v[3] for x in v[:2]]
        xs = sorted({round(-7.25 + 0.5 * i + 0.25 * (r % 2), 3) for i in range(30)} | set(tagli))
        xs = [x for x in xs if abs(x) < wb - 0.12]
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
                quanti = {PE: 0.26, PO: 0.05, PN: 0.12}.get(mat, 0.0)
                x, fine = (a if a is not None else -wb + 0.02), (b if b is not None else wb - 0.02)
                while x < fine - 0.3:                      # conci rosi: qualcuno è rimasto in fuori
                    lungo = min(CASO.uniform(0.38, 0.62), fine - x)
                    if zb > -2.6 and CASO.random() < quanti:
                        concio(mat, x + 0.01, x + lungo - 0.01, za + 0.012, zb - CASO.choice((0.012, 0.012, 0.09)), CASO.uniform(0.014, 0.034))
                    x += lungo
    for x0, x1, z0, z1, fondo in vani:                     # spalle dei vani
        for a, b, c, d in ((x0 - 0.02, x0, z0, z1), (x1, x1 + 0.02, z0, z1), (x0, x1, z1, z1 + 0.02), (x0, x1, z0 - 0.02, z0)):
            box(MO, a, b, c, d, fondo - 0.05, esce((z0 + z1) / 2) - 0.004)
        box(BU, x0, x1, z0, z1, fondo - 0.05, fondo)
    kit.frame[:] = prima
    return telaio


def fondo_lontano(k, vani, basso, alto):
    """solo da lontano: un telo liscio dietro la pelle, perché lì le pietre piccole spariscono e si vedrebbe attraverso."""
    telaio, h = quattro(0.0, 0.0, H, H)[k]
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
        if (x1 - x0) * (z1 - z0) < 2.0:
            lontana(BU, rett(x0, x1, z0, z1), 0, esce(z1) - 0.012, False)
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


def est(x, z):
    if z > ZT:
        if -1.9 + orlo(x, z, 1, 0.3) < x < 4.6 + orlo(x, z, 3, 0.5) and z < 11.3 + orlo(z, x, 2, 0.25):
            return PI if CASO.random() < 0.95 else PO      # attorno alla porta la pietra è più chiara e liscia
        return PN if CASO.random() < 0.06 else PO
    if x > 2.0 + orlo(x, z, 4, 0.6) and z < 4.6 + orlo(z, x, 5, 0.6):
        return PN if CASO.random() < 0.55 else PO
    return PE if CASO.random() < 0.82 else PO


def altri(x, z):
    chiazza = math.sin(x * 0.9 + 1.3 * math.sin(z * 0.8)) + math.sin(z * 1.1 + 0.8 * x)
    if z < ZT:
        return PN if CASO.random() < 0.05 + max(0.0, chiazza - 0.6) * 0.45 else PE if CASO.random() < 0.8 else PO
    return PN if CASO.random() < 0.05 + max(0.0, chiazza - 0.7) * 0.4 else PE if CASO.random() < max(0.0, -chiazza - 0.9) else PO


PORTA, PORTINA = (-0.69, 0.65, 7.18, 10.19, -0.62), (-2.85, -1.80, -0.02, 1.65, -0.55)
FINESTRE = {0: [PORTA, PORTINA, (4.87, 5.13, 12.03, 12.37, -0.35)], 1: [(-2.55, -1.75, 7.65, 8.80, -0.35)], 2: [(0.35, 1.10, 7.65, 8.80, -0.35)],
            3: [(-2.12, -1.72, 7.55, 8.60, -0.35), (1.90, 2.72, 7.65, 8.80, -0.35)]}


def inferriata(x0, x1, z0, z1, d, n, traverse):
    for i in range(1, n + 1):
        x = x0 + (x1 - x0) * i / (n + 1)
        box(FE, x - 0.014, x + 0.014, z0, z1, d - 0.014, d + 0.014)
    for z in traverse:
        box(FE, x0, x1, z - 0.02, z + 0.02, d - 0.018, d + 0.018)


def torre():
    for k, f in enumerate((est, altri, altri, altri)):
        telaio = parete(k, f, FINESTRE[k])
        fondo_lontano(k, FINESTRE[k], PE, PO)
        if k == 0:
            continue
        prima = kit.frame[:]
        kit.frame[:] = telaio
        for x0, x1, z0, z1, _ in FINESTRE[k]:              # davanzale e architrave, inferriata
            box(PI + "_n", x0 - 0.10, x1 + 0.10, z0 - 0.14, z0, -0.05, 0.03)
            box(PI + "_n", x0 - 0.16, x1 + 0.16, z1, z1 + 0.24, -0.05, 0.02)
            inferriata(x0, x1, z0, z1, -0.12, 2 if x1 - x0 < 0.5 else 4, (z0 + 0.4, z1 - 0.35))
        kit.frame[:] = prima
    # la porta in cima alla scala: riquadro incassato (la sede del ponte levatoio), architrave, grata; l'arco di scarico appena segnato
    x0, x1, z0, z1, _ = PORTA
    box(PI + "_n", x0, x1, 9.24, z1, H - 0.60, H - 0.10)
    box(PI + "_n", x0, x1, z1 - 0.17, z1, H - 0.12, H - 0.03)
    for a, b in ((x0, -0.58), (0.53, x1)):
        box(PI + "_n", a, b, z0, 9.24, H - 0.60, H - 0.10)
    inferriata(-0.58, 0.53, z0, 9.24, H - 0.20, 7, (7.60, 8.60, 9.18))
    r, c = 1.15, 9.57
    arco = [(-0.02 + r * math.sin(t), c + r * math.cos(t)) for t in (-0.62 + 1.24 * i / 10 for i in range(11))]
    for (xa, za), (xb, zb) in zip(arco, arco[1:]):
        prisma(PN, [(xa, za), (xb, zb), (xb, zb + 0.05), (xa, za + 0.05)], H - 0.02, H + 0.025)
    # la porticina delle stalle: mostra di pietra chiara e grata
    x0, x1, z0, z1, _ = PORTINA
    for a, b, za, zb in ((x0 - 0.25, x0, -0.4, z1), (x1, x1 + 0.32, -0.4, z1), (x0 - 0.25, x1 + 0.32, z1, z1 + 0.12)):
        wedge(PI + "_n", a, b, [(H + esce(za) - 0.25, za), (H + esce(za) + 0.035, za), (H + esce(zb) + 0.035, zb), (H + esce(zb) - 0.25, zb)])
    inferriata(x0, x1, z0, z1, H + 0.12, 7, (0.35, 1.25))
    giro = [(s * H, t * H) for s, t in ((0, 1), (-1, 1), (-1, -1), (1, -1), (1, 1), (0, 1))]
    corsa(MO, giro, tondo(0.02, ZT, 0.115, 6), -0.1)
    box(PR, -H + 0.3, H - 0.3, ZC - 0.35, ZP - 0.02, -H + 0.3, H - 0.3)
    lastra(LA, [(-H, -H), (H, -H), (H, H), (-H, H)], ZP - 0.1, ZP)
    corona()
    torretta()
    licheni()


def tondo(c, z, r, n=8):
    return [(c + r * math.sin(math.pi * i / n), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)]


# ---- coronamento -----------------------------------------------------------------------------------------------------------
def mensola(x, w, z0, z1, sp, mat=PR):
    """mensola coi quarti di tondo: x = asse, w = mezza larghezza, sp = sporgenza."""
    pr = [(-0.05, z0 - 0.08)] + [(sp * math.sin(t), z0 + 0.18 - 0.20 * math.cos(t)) for t in (math.pi / 2 * i / 4 for i in range(1, 5))] + [(sp, z1), (-0.05, z1)]
    wedge(mat, x - w, x + w, pr)


CADITOIE = ((-2.86, -1.73, 13.93), (-0.55, 0.54, 13.92), (1.77, 2.88, 13.94))
MENSOLINE = (-5.88, -5.30, -4.65, -4.06, -3.44, -1.17, 1.16, 3.38, 3.98, 4.56, 5.20, 5.86)


def merlo(x0, x1, z0, cima, d0, d1, mat=PR):
    """pezzo di parapetto con la cima consumata: cima = quota o elenco di quote da sinistra a destra."""
    if not isinstance(cima, (list, tuple)):
        cima = [cima + CASO.uniform(-0.035, 0.035) for _ in range(max(2, round((x1 - x0) / 0.7) + 1))]
    n = len(cima) - 1
    prisma(mat, [(x0, z0), (x1, z0)] + [(x0 + (x1 - x0) * i / n, cima[i]) for i in range(n, -1, -1)], d0, d1)


def corona():
    z = ZC - 0.02
    for k, (telaio, h) in enumerate(quattro(0.0, 0.0, H, H)):
        prima = kit.frame[:]
        kit.frame[:] = telaio
        e = OP if k % 2 == 0 else -0.02
        wedge(PR, -h - e, h + e, [(-0.1, ZC - 0.17), (OP - 0.02, ZC - 0.17), (OP - 0.02, ZC + 0.03), (-0.1, ZC + 0.03)])
        pl = [(-h - OP, OP)]
        for x0, x1, _ in CADITOIE:
            pl += [(x0, OP), (x0, OQ), (x1, OQ), (x1, OP)]
        pl.append((h + OP, OP))
        corsa(MO, scultura.scosta(pl, 0.0), tondo(-0.02, ZC, 0.115, 6), -0.12)
        ball(MO, h + OP - 0.02, ZC, OP - 0.02, 0.118, 8)   # gomito della cornice allo spigolo
        for x in MENSOLINE + ((h + 0.02,) if k % 2 == 0 else ()):
            mensola(x + CASO.uniform(-0.02, 0.02), 0.115, 12.68, ZC - 0.15, 0.17)
        for x0, x1, cima in CADITOIE:
            for c in (x0 + 0.06, x1 - 0.06):               # mensoloni a due lobi
                mensola(c, 0.13, 12.16, 12.58, 0.26)
                mensola(c, 0.13, 12.50, ZC - 0.08, OQ - 0.03)
            box(PR, x0, x1, ZC + 0.02, cima, OQ - 0.24, OQ)
            for a, b in ((x0, x0 + 0.24), (x1 - 0.24, x1)):
                box(PR, a, b, ZC + 0.02, cima, -0.05, OQ - 0.24)
        # parapetto basso, merli consumati, spigolo pieno a sinistra
        dietro = OP - 0.46
        torretta_qui = (2.5 if k == 0 else h + OP) if k != 1 else None
        if k == 1:                                         # a nord comincia dove finisce la torretta
            merlo(-2.92, h + OP - (0.02 if k % 2 else 0), z, 13.74, dietro, OP)
        else:
            merlo(-h - OP + (0.02 if k % 2 else 0), torretta_qui - (0.02 if k % 2 else 0), z, 13.74, dietro, OP)
        if k != 1:
            merlo(-h - OP + (0.02 if k % 2 else 0), -4.46, z, [14.24, 14.26, 14.27, 14.25], dietro - 0.02, OP + 0.004)
            merlo(-4.46, -4.30, z, [14.10, 13.95], dietro - 0.02, OP + 0.004)
        sposta = 0.0 if k == 0 else CASO.uniform(-0.15, 0.15)
        merli = [(-3.73, -3.10, [14.23, 14.28]), (-3.10, -2.62, [14.48, 14.47]), (-1.96, -1.32, [14.46, 14.47, 14.30]), (-0.93, -0.80, [14.13, 14.20]), (-0.80, -0.35, [14.46, 14.44]), (1.32, 1.52, [14.17, 14.2]), (1.52, 1.95, [14.46, 14.45])]
        if k == 0:                                         # il pezzo di pilastrino rotto accanto al merlo di mezzo
            merlo(0.32, 0.90, z, [14.62, 14.66, 14.64], dietro - 0.03, OP - 0.002)
            merlo(0.38, 0.62, 14.5, [15.05, 15.36, 14.98], dietro + 0.05, OP - 0.10)
        else:
            merli += [(0.35, 0.95, [14.46, 14.45, 14.2]), (3.05, 3.60, [14.44, 14.47])] + ([(4.95, h + OP - 0.02, [14.2, 14.26, 14.24])] if k == 1 else [])
        for a, b, cima in merli:
            if k == 1 and a < -2.9:
                continue
            merlo(a + sposta, b + sposta, z, [q + (CASO.uniform(-0.22, 0.03) if k else 0) for q in cima], dietro - 0.03, OP - 0.002)
        kit.frame[:] = prima


# ---- torretta di guardia ---------------------------------------------------------------------------------------------------
TX0, TX1, TD0, TD1, TZ = 2.58, H + OP, 2.90, H + OP, 17.37


def torretta():
    x0, x1, z0, z1 = 4.33, 4.77, 14.47, 15.01             # finestrella verso levante
    d, base = 0.45, ZC - 0.02
    for a, b, c, e in ((TX0, x0, base, TZ), (x1, TX1, base, TZ), (x0, x1, base, z0), (x0, x1, z1, TZ)):
        box(PR, a, b, c, e, TD1 - d, TD1)
    box(BU, x0, x1, z0, z1, TD1 - d - 0.02, TD1 - d + 0.02)
    box(PR, TX0, TX1, base, TZ - 0.12, TD0, TD1 - d)
    for a, b, c, e in ((TX0, TX1, TD0, TD0 + 0.3), (TX0, TX0 + 0.3, TD0 + 0.3, TD1 - d), (TX1 - 0.3, TX1, TD0 + 0.3, TD1 - d)):
        box(PR, a, b, TZ - 0.13, TZ + CASO.uniform(-0.03, 0.02), c, e)
    lastra(LA, [(TX0 + 0.28, TD0 + 0.28), (TX1 - 0.28, TD0 + 0.28), (TX1 - 0.28, TD1 - d + 0.02), (TX0 + 0.28, TD1 - d + 0.02)], TZ - 0.14, TZ - 0.09)
    lastra(PR, [(TX0 - 0.10, TD1 - 0.75), (TX0 + 0.1, TD1 - 0.75), (TX0 + 0.1, TD1 - 0.50), (TX0 - 0.10, TD1 - 0.50)], 15.78, 15.92)      # doccione
    prima = kit.frame[:]
    kit.frame[:] = quattro(0.0, 0.0, 0.0, 0.0)[3][0]       # porta sul terrazzo, verso sud: x = d
    box(BU, 4.05, 4.75, ZP, 14.80, -TX0 - 0.02, -TX0 + 0.012)
    for a, b, c, e in ((3.90, 4.05, ZP, 14.95), (4.75, 4.90, ZP, 14.95), (4.05, 4.75, 14.80, 14.95)):
        box(MO, a, b, c, e, -TX0 - 0.02, -TX0 + 0.04)
    kit.frame[:] = prima
    caso = random.Random(7)                                # conci rimasti in fuori sulla faccia davanti e su quella a nord
    for telaio, a, b in ((QUADRO, TX0, TX1), (None, -TD1, -TD0)):
        kit.frame[:] = telaio or quattro(0.0, 0.0, 0.0, 0.0)[1][0]
        for r in range(17):
            zc, x = 13.15 + CORSO * r - 0.02, a + 0.25 * (r % 2)
            while x < b - 0.4:
                if caso.random() < 0.14 and not (x0 - 0.5 < x < x1 and z0 - 0.3 < zc < z1 + 0.05 and telaio):
                    box(PR, x + 0.01, x + 0.48, zc, zc + 0.235, TD1 - 0.03, TD1 + caso.uniform(0.012, 0.028))
                x += 0.5
    kit.frame[:] = prima


def licheni():
    """le macchie arancio sulla cornice e sul cordone, dal lato della torretta (foto 2008 e 2023)."""
    caso = random.Random(11)
    for d, z, tratti in ((H + OP + 0.075, ZC + 0.055, ((3.1, 6.45),)), (H + 0.115, ZT + 0.06, ((1.6, 2.2), (3.2, 6.35), (-6.2, -5.4)))):
        for a, b in tratti:
            x = a
            while x < b - 0.1:
                lungo = min(caso.uniform(0.15, 0.6), b - x)
                if caso.random() < 0.75:
                    s = caso.uniform(0.025, 0.045)
                    prisma(LI, [(x, z - s), (x + lungo * 0.3, z - s * 1.5), (x + lungo, z - s * 0.6), (x + lungo * 0.9, z + s), (x + lungo * 0.4, z + s * 1.4)], d - 0.06, d + 0.004)
                x += lungo


# ---- scalone ---------------------------------------------------------------------------------------------------------------
D0, D1, ALTO, BASSO, ALZATE = 14.85, 21.8, 6.60, 1.95, 19  # prima e ultima pedata, quote del pianerottolo e della lastra in basso
SOGLIA = 7.18
ARCHI = ((8.50, 1.30, 5.10), (13.15, 0.75, 2.74), (17.20, 0.80, 2.69))          # centro (d), raggio, imposta: sui fianchi
DENTRO = ((8.50, 1.30, 5.10), (13.28, 0.52, 1.88), (17.33, 0.55, 1.88))         # il passaggio sotto la scala è più stretto
DA, FINE = 6.30, 23.10                                     # contro la torre, contro il muro di testa
IN, FU = 0.84, 1.06                                        # parapetto: filo interno ed esterno
CRESTA = [(DA, 8.05), (10.2, 7.74), (14.90, 7.74), (18.30, 5.50), (21.85, 3.30)]


def pancia(archi, n, a):
    """bordo di sotto della scala: a terra fra un arco e l'altro, da d grande a d piccolo; il primo arco si appoggia alla torre."""
    q = [(a, FONDO + 2.0)]
    for c, r, zi in archi[::-1]:
        q += [(c + r, FONDO + 2.0)] + [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))]
        if c > 9:
            q.append((c - r, FONDO + 2.0))
    return q + [(DA, ARCHI[0][2] - 0.1)]


def gradoni(liscia=False):
    q = [(DA, SOGLIA), (D0, ALTO)]
    if liscia:
        return q + [(D1, BASSO), (FINE, BASSO)]
    a, p = (ALTO - BASSO) / ALZATE, (D1 - D0) / (ALZATE - 1)
    for i in range(ALZATE):
        q += [(D0 + p * i, ALTO - a * i), (D0 + p * i, ALTO - a * (i + 1))]
    return q + [(FINE, BASSO)]


def cimasa(x0, x1, linea, palle=True):
    """copertina tonda dei parapetti: linea = [(d, z)] del filo in alto."""
    r, m = (x1 - x0) / 2 + 0.015, (x0 + x1) / 2
    for (da, za), (db, zb) in zip(linea, linea[1:]):
        tube(CI, (m, za - r, da), (m, zb - r, db), r, seg=8)
    if palle:
        for d, z in linea[1:]:
            ball(CI, m, z - r, d, r, 8)


def scala():
    kit.frame[:] = OBLIQUO
    n = 12
    kit.wedge(SL, -IN - 0.01, IN + 0.01, gradoni() + [(FINE, BASSO - 0.5), (D1, BASSO - 0.5), (D0 - 0.2, ALTO - 0.5), (DA, SOGLIA - 0.45)])
    kit.wedge(SD, -IN - 0.02, IN + 0.02, [(DA, SOGLIA - 0.40), (D0 - 0.2, ALTO - 0.45), (D1, BASSO - 0.45), (D1, FONDO + 2.0)] + pancia(DENTRO, n, D1)[1:])
    a, p = (ALTO - BASSO) / ALZATE, (D1 - D0) / (ALZATE - 1)
    for i in range(ALZATE):                                # cordolo consumato di ogni pedata
        z = ALTO - a * i
        box(CI, -IN, IN, z - 0.055, z + 0.008, D0 + p * i - 0.16, D0 + p * i + 0.028)
    for s in (-1, 1):
        x0, x1 = sorted((s * IN, s * FU))
        y0, y1 = sorted((s * (IN + 0.07), s * (FU + 0.09)))            # il tratto in basso è un palmo più in fuori
        sotto = pancia(ARCHI, n, D1 + 0.05)
        kit.wedge(SC, x0, x1, [(d, z - 0.12) for d, z in CRESTA] + [(D1 + 0.05, 1.0)] + sotto)
        kit.wedge(SC, y0, y1, [(18.25, 5.42), (D1 + 0.05, 3.25), (D1 + 0.05, FONDO + 2.0), (18.25, FONDO + 2.0)])
        cimasa(x0, x1, CRESTA[:4])
        cimasa(y0, y1, [(18.32, 5.60), (D1 + 0.02, 3.42)], False)
        ball(CI, (y0 + y1) / 2, 5.60 - 0.13, 18.32, 0.13, 8)
    # testata del parapetto in basso: concio tondo
    # conci rimasti in fuori e pietre nuove sui fianchi; ghiere degli archi appena segnate
    F = quattro(0.0, 0.0, 0.0, 0.0)
    base = kit.frame[:]
    caso = random.Random(3)
    for k, s in ((1, -1), (3, 1)):
        cx, cy, ux, uy, nx, ny = base
        kit.frame[:] = [cx, cy, *((-nx, -ny) if k == 1 else (nx, ny)), *((ux, uy) if k == 1 else (-ux, -uy))]
        for r in range(1, 30):
            z, d = CORSO * r - 0.24, 6.9 + 0.25 * (r % 2)
            while d < 21.6:
                lungo = caso.uniform(0.32, 0.6)
                alto = next((za + (zb - za) * (d + lungo - da) / (db - da) for (da, za), (db, zb) in zip(CRESTA, CRESTA[1:]) if da <= d + lungo <= db), 0.0)
                libero = all(abs(d + lungo / 2 - c) > q + 0.36 or z > zi + q + 0.12 for c, q, zi in ARCHI)
                nuovo = 13.95 < d and d + lungo < 16.35 and z < 1.9
                piano = FU + (0.09 if d > 18.25 else 0.0)
                if libero and z + 0.5 < alto and not (d < 18.25 < d + lungo) and caso.random() < (0.55 if nuovo else 0.17):
                    a, b = sorted((s * (d + 0.01), s * (d + lungo - 0.01)))
                    box(PN if nuovo else SC, a, b, z + 0.012, z + 0.238, piano - 0.03, piano + (0.012 if nuovo else caso.uniform(0.012, 0.03)))
                d += lungo
        for c, r, zi in ARCHI[1:]:
            for i in range(9):
                t0, t1 = math.pi * i / 9, math.pi * (i + 1) / 9
                p = [(s * c + q * math.cos(t), zi + q * math.sin(t)) for q, t in ((r, t0), (r + 0.26, t0), (r + 0.26, t1), (r, t1))]
                prisma(SC, p, FU - 0.02, FU + (0.016 if i % 2 else 0.008))
    kit.frame[:] = QUADRO
    rampe()


XS, XD = [-0.45 - 0.365 * i for i in range(9)], [1.13 + 0.365 * i for i in range(8)]    # alzate delle due rampe di fianco, dal pianerottolo in giù
R0, R1, M0, M1 = 21.30, 23.12, 23.08, 23.38                # fondo delle rampe, muro di testa


def rampe():
    """pianerottolo in basso, due rampe di fianco, spallette dietro e muro di testa a trapezio."""
    a = BASSO / 8
    box(SL, -0.47, 1.16, -0.4, BASSO + 0.004, R0, R1)
    for i in range(1, 8):
        z = BASSO - a * i
        box(SL, XS[i], -0.44, -0.4, z, R0 + 0.002 * i, R1 - 0.002 * i)
        box(SL, 1.10, XD[i], -0.4, z, R0 + 0.002 * i, R1 - 0.002 * i)
        for x0, x1 in ((XS[i] - 0.03, XS[i] + 0.2), (XD[i] - 0.2, XD[i] + 0.03)):       # cordolo delle pedate
            box(CI, x0, x1, z - 0.07, z + 0.012, R0 + 0.01, R1 - 0.02)
    box(SL, XS[8] - 0.75, XS[7] + 0.05, -0.4, 0.05, R0, R1)
    box(SL, XD[7] - 0.05, 4.65, -0.4, 0.05, R0, R1)
    # spallette dietro le rampe
    prisma(SC, [(-0.80, -0.4), (-2.22, -0.4), (-2.22, 1.60), (-0.80, 2.72)], R0 - 0.32, R0)
    prisma(SC, [(1.30, -0.4), (3.22, -0.4), (3.22, 1.42), (1.92, 2.36), (1.30, 2.36)], R0 - 0.32, R0)
    copri([(-2.26, 1.60), (-0.80, 2.75)], R0 - 0.34, R0 + 0.02, 0.10)
    copri([(1.30, 2.36), (1.94, 2.36), (3.26, 1.40)], R0 - 0.34, R0 + 0.02, 0.10)
    # muro di testa, col suo foro ad arco
    x0, x1, f0, f1, zi = -3.44, 4.07, 0.34, 0.92, 0.70
    arco = [((f0 + f1) / 2 - (f1 - f0) / 2 * math.cos(t), zi + 0.17 * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))]
    prisma(SN, [(x0, -0.6), (f0, -0.6), (f0, 0.50)] + [(f0, 0.50)][:0] + [(f0, zi)] + arco[1:-1] + [(f1, zi), (f1, -0.6), (x1, -0.6), (x1, 1.08), (1.95, 2.86), (-1.18, 2.86), (x0, 0.94)], M0, M1)
    box(SN, f0 - 0.02, f1 + 0.02, -0.6, 0.52, M0, M1 - 0.015)
    box(BU, f0 - 0.05, f1 + 0.05, 0.4, 1.0, M0 - 0.02, M0 + 0.03)
    copri([(x0 - 0.03, 0.94), (-1.18, 2.86), (1.95, 2.86), (x1 + 0.03, 1.08)], M0 - 0.03, M1 + 0.04, 0.12)
    # conci del muro di testa: corsi da 25 cm, qualcuno roso
    caso = random.Random(21)
    for r in range(11):
        z, x = CORSO * r + 0.01, x0 + 0.05 + 0.25 * (r % 2)
        while x < x1 - 0.3:
            lungo = caso.uniform(0.35, 0.75)
            cima = lambda q: 0.94 + (q - x0) * 0.8496 if q < -1.18 else 2.86 if q < 1.95 else 2.86 - (q - 1.95) * 0.8396
            if min(cima(x), cima(x + lungo)) > z + 0.36 and x + lungo < x1 and not (x < f1 + 0.05 and x + lungo > f0 - 0.05 and z < 1.0) and caso.random() < 0.42:
                box(caso.choice((SN, SN, PE + "_n")), x + 0.008, x + lungo - 0.008, z, z + 0.234, M1 - 0.03, M1 + caso.uniform(0.008, 0.024))
            x += lungo
    # muretti bassi in fondo alla rampa di sinistra
    box(SN, -5.0, x0 + 0.02, -0.5, 0.42, M0 - 0.05, M1 - 0.12)
    box(CI, -5.03, x0, 0.42, 0.50, M0 - 0.08, M1 - 0.09)
    box(SN, -5.15, -3.75, -0.5, 0.70, R0 - 0.32, R0 - 0.02)
    box(CI, -5.18, -3.72, 0.70, 0.78, R0 - 0.35, R0 + 0.01)
    # la piazzola chiara davanti e a destra
    lastra(LB, [(-1.0, M1 - 0.02), (4.07, M1 - 0.02), (4.07, R0), (4.65, R0), (4.65, 18.2), (6.9, 18.0), (7.2, 25.4), (3.0, 25.7), (2.9, 24.5), (-1.0, 24.7)], -0.4, 0.028)


def copri(linea, d0, d1, alto):
    """copertina tonda di un muro visto di fronte: linea = [(x, z)] della cima."""
    m, r = (d0 + d1) / 2, (d1 - d0) / 2
    prof = [(d0, 0.0), (d1, 0.0)] + [(m + r * math.cos(t), alto * math.sin(t)) for t in (math.pi * i / 6 for i in range(1, 6))]
    v, k = [], len(prof)
    for x, z in linea:
        v += [kit.P(x, z + h, d) for d, h in prof]
    f = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(len(linea) - 1) for j in range(k)]
    kit.add(CI, v, f + [list(range(k))[::-1], [(len(linea) - 1) * k + j for j in range(k)]])


# ---- rocce ed edera ----------------------------------------------------------------------------------------------------------
def rocce():
    """il gradone di roccia chiara su cui poggia la torre verso il mare."""
    caso = random.Random(5)
    for x, d, z, r in ((-7.0, -7.4, -2.85, 1.7), (-4.4, -8.2, -3.0, 1.9), (-1.4, -7.7, -2.95, 1.6), (1.2, -8.3, -3.0, 2.0), (4.2, -7.7, -2.8, 1.6), (7.0, -7.2, -2.6, 1.7), (-8.1, -4.7, -2.75, 1.7), (-7.7, -1.9, -2.2, 1.3), (8.0, -4.2, -2.35, 1.4), (-7.4, 0.8, -1.35, 0.9)):
        giri, m, giro = [], 10, caso.uniform(0, 3)
        for f, h in ((1.15, -0.7), (1.0, 0.0), (0.80, 0.17), (0.45, 0.26)):
            giri += [kit.P(x + r * f * caso.uniform(0.72, 1.12) * math.cos(giro + 2 * math.pi * i / m), z + r * (h + caso.uniform(-0.05, 0.05)), d + r * 0.7 * f * caso.uniform(0.72, 1.12) * math.sin(giro + 2 * math.pi * i / m)) for i in range(m)]
        kit.add(RO, giri, [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(3) for i in range(m)] + [list(range(3 * m, 4 * m)), list(range(m))[::-1]])


def edera():
    """il rampicante sul fianco a sud della scala e il cespo davanti al foro del muro di testa."""
    caso = random.Random(9)
    cx, cy, ux, uy, nx, ny = OBLIQUO
    kit.frame[:] = [cx, cy, nx, ny, -ux, -uy]
    chiazze = [(9.9, 5.3, 0.55, 0.9), (10.4, 4.2, 0.6, 0.9), (10.9, 6.0, 0.7, 0.6), (11.3, 5.0, 0.5, 0.7), (10.2, 3.1, 0.35, 0.6)]
    foglie(chiazze, FU, caso, 520)
    lontana(VI, [(9.95, 2.6), (10.5, 2.9), (11.2, 4.3), (11.75, 5.2), (11.3, 6.4), (10.5, 6.5), (9.5, 5.9), (9.5, 4.6)], FU - 0.02, FU + 0.06)
    kit.frame[:] = QUADRO
    foglie([(1.0, 0.18, 0.75, 0.22), (0.55, 0.42, 0.35, 0.18), (1.7, 0.10, 0.4, 0.12)], M1, caso, 150, 0.16)
    lontana(VI, [(0.3, 0.0), (1.9, 0.0), (1.7, 0.2), (0.9, 0.42), (0.45, 0.5)], M1 - 0.02, M1 + 0.12)


def foglie(chiazze, piano, caso, quante, spesso=0.10):
    for x, z, a, b in chiazze:
        giro = [(x + a * 0.62 * caso.uniform(0.75, 1.0) * math.cos(t), z + b * 0.62 * caso.uniform(0.75, 1.0) * math.sin(t)) for t in (2 * math.pi * i / 9 for i in range(9))]
        v = [kit.P(p, q, piano - 0.02) for p, q in giro] + [kit.P(x + (p - x) * 0.7, z + (q - z) * 0.7, piano + spesso * 0.8) for p, q in giro]
        kit.add(VI, v, [list(range(9, 18)), list(range(9))[::-1]] + [[i, (i + 1) % 9, 9 + (i + 1) % 9, 9 + i] for i in range(9)])
    tot = sum(a * b for *_, a, b in chiazze)
    for x, z, a, b in chiazze:
        for _ in range(int(quante * a * b / tot)):
            t, u = caso.uniform(0, 2 * math.pi), caso.random() ** 0.75 * 1.05
            px, pz, r, g = x + a * u * math.cos(t), z + b * u * math.sin(t), caso.uniform(0.07, 0.13), caso.uniform(-0.6, 0.6)
            d = piano + 0.02 + spesso * (1 - u * u * 0.8) + caso.uniform(0, 0.04)
            p = [(-r * 0.75, 0.25 * r), (r * 0.75, 0.25 * r), (0.0, -r)]
            v = [kit.P(px + c * math.cos(g) - e * math.sin(g), pz + c * math.sin(g) + e * math.cos(g), d + (0.04 if e < 0 else 0.0)) for c, e in p] + [kit.P(px, pz, d - 0.05)]
            kit.add(VF, v, [[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]])


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def masse():
    def f():
        r = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for (a, za), (b, zb) in (((H + esce(FONDO), FONDO), (H, ZT)), ((H, ZT), (H, 12.7)), ((H + 0.3, 12.7), (H + 0.3, 13.8))):
            v = [kit.P(s * w, z, t * w) for w, z in ((a, za), (b, zb)) for s, t in r]
            kit.add(PO, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        box(PR, TX0, TX1, 13.6, TZ, TD0, TD1)
        kit.frame[:] = OBLIQUO
        kit.wedge(SL, -IN - 0.02, IN + 0.02, gradoni(True) + pancia(DENTRO, 6, FINE))
        for s in (-1, 1):
            x0, x1 = sorted((s * IN, s * (FU + 0.04)))
            kit.wedge(SC, x0, x1, CRESTA + [(D1 + 0.05, 1.0)] + pancia(ARCHI, 6, D1 + 0.05))
        kit.frame[:] = QUADRO
        box(SL, -0.47, 1.16, -0.4, BASSO, R0, R1)
        prisma(SL, [(-0.47, -0.4), (-0.47, BASSO), (XS[8], 0.0), (XS[8], -0.4)], R0, R1)
        prisma(SL, [(1.16, -0.4), (1.16, BASSO), (1.13 + 0.365 * 8, 0.0), (1.13 + 0.365 * 8, -0.4)], R0, R1)
        prisma(SC, [(-0.80, -0.4), (-2.24, -0.4), (-2.24, 1.70), (-0.80, 2.84)], R0 - 0.32, R0)
        prisma(SC, [(1.30, -0.4), (3.24, -0.4), (3.24, 1.50), (1.92, 2.45), (1.30, 2.45)], R0 - 0.32, R0)
        prisma(SN, [(-3.46, -0.6), (4.09, -0.6), (4.09, 1.18), (1.95, 2.97), (-1.18, 2.97), (-3.46, 1.04)], M0, M1)
        box(SN, -5.0, -3.42, -0.5, 0.50, M0 - 0.05, M1 - 0.12)
        box(SN, -5.15, -3.75, -0.5, 0.78, R0 - 0.32, R0 - 0.02)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = QUADRO
    kit.COLORS[PE + "_n"] = kit.COLORS[PE]
    kit.TILE[PE + "_n"] = 2.0
    sol = scultura.collisioni_inizio()
    sol(False)
    torre()
    scala()
    rocce()
    edera()
    kit.frame[:] = QUADRO
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join(MURI + (PO + "_n", LA, LB, BU, SC, SD, SL, SN))
    ob["lod1_via"] = ",".join((VF, VI, FE, LI))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-3.4))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    conci = lambda v, fuga, m: ("conci", 256, 8, 4, v, fuga, m)                         # 8 corsi in 2 metri = 25 cm
    img = scultura.pietre_texture("santacaterina_", 1565, {
        PO: conci(0.05, 0.89, 0.07), PE: conci(0.085, 0.80, 0.09), PI: conci(0.035, 0.94, 0.05), PN: conci(0.06, 0.90, 0.08), PO + "_n": conci(0.05, 0.89, 0.07), PE + "_n": conci(0.085, 0.80, 0.09),
        PI + "_n": rumore(0.05, 0.004), PR: conci(0.07, 0.84, 0.10), MO: rumore(0.12, 0.02), SC: conci(0.06, 0.86, 0.08), SD: conci(0.06, 0.86, 0.10), SN: conci(0.075, 0.84, 0.08), CI: rumore(0.10, 0.02), SL: rumore(0.09, 0.01),
        LA: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), LB: rumore(0.03, 0.004), LI: rumore(0.16, 0.02), FE: rumore(0.06, 0.0), BU: rumore(0.05, 0.0), VI: rumore(0.20, 0.05), VF: rumore(0.18, 0.0), RO: rumore(0.10, 0.02)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
