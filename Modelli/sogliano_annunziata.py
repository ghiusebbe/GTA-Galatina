"""
Chiesa di Maria Santissima Annunziata a Sogliano Cavour (1660) e, attaccata a destra, la facciata del Municipio, ex convento degli Agostiniani:
facciata di pietra dorata a un solo ordine gigante, senza frontone, col finestrone datato, lo stemma dei Filomarino, il portale corinzio con la Vergine
fra le volute spezzate e due nicchie a conchiglia coi santi agostiniani senza testa.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/sogliano_annunziata.blend --python Modelli/sogliano_annunziata.py [-- bozza]
    blender -b Modelli/sogliano_annunziata.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme, scala dalle ortofoto (Tools/sorgenti/sogliano_annunziata/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata (a destra di chi guarda), d sporgenza verso chi guarda (0 = fronte delle paraste d'angolo), z dalla piazza.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import GH, contorno_arco, lontana, rett  # noqa: E402
from scultura import _ritto, anello, chiocciola, corsa, curva, fusto_strigilato, lastra, leggera, nastro, posa, scolpisci, solido, su_faccia, viso  # noqa: E402

ID = "sogliano_annunziata"
P_ = "saan_"
PF, PB, PN, MO, SC, ST, CO, IN, ZO, TT, LE, LM, VE, FE, BU, LT, TA, VB, BI, RO, BL, OR = (P_ + n for n in (
    "pietra_facciata", "pietra_bassa", "pietra_fianchi", "modanature", "cornice_scura", "sculture", "colonne", "intonaco", "zoccolo", "lastrico", "portone", "legno_municipio", "vetro", "ferro",
    "buio", "lettere", "targhe", "verde", "bianco", "rosso", "blu", "stelle"))
kit.COLORS.update({
    PF: (0.885, 0.785, 0.58), PB: (0.855, 0.735, 0.515), PN: (0.80, 0.71, 0.54), MO: (0.89, 0.785, 0.575), SC: (0.715, 0.64, 0.485), ST: (0.87, 0.765, 0.555), CO: (0.80, 0.735, 0.575), IN: (0.93, 0.895, 0.79),
    ZO: (0.80, 0.665, 0.43), TT: (0.80, 0.75, 0.64), LE: (0.50, 0.325, 0.15), LM: (0.20, 0.115, 0.075), VE: (0.17, 0.20, 0.22), FE: (0.36, 0.27, 0.16), BU: (0.07, 0.06, 0.055),
    LT: (0.60, 0.50, 0.33), TA: (0.70, 0.655, 0.55), VB: (0.05, 0.36, 0.17), BI: (0.90, 0.89, 0.86), RO: (0.72, 0.09, 0.10), BL: (0.07, 0.13, 0.42), OR: (0.90, 0.75, 0.15)})
kit.TILE.update({PF: 3.0, PB: 3.0, PN: 3.0, MO: 3.0, SC: 2.0, ST: 1.5, CO: 1.5, IN: 4.0, ZO: 2.0, TT: 3.0, LE: 0.8, LM: 1.0, VE: 1.0, FE: 1.0, BU: 1.0, LT: 1.0, TA: 1.0, VB: 1.0, BI: 1.0, RO: 1.0, BL: 1.0, OR: 1.0})
A, B_ = (-5.23, -8.0), (5.23, -8.0)                        # il punto del luogo sta 8 m dietro la facciata

FONDO = -0.05
XE, XI = 5.23, 3.55                                        # mezza facciata, spigolo interno delle paraste
W = -0.12                                                  # filo del muro di mezzo (e del Municipio)
RIS = -2.50                                                # fin dove il cornicione gira sui fianchi
ZB = 4.80                                                  # sotto, i conci sono più bruni e macchiati
ZT = 15.05                                                 # cima del cornicione
XN, ZN, DN = 5.13, 13.90, -16.3                            # navata: mezza larghezza, tetto, fondo
XP0, XP1, ZP, DP = -4.45, 4.90, 12.80, -24.2               # presbiterio
TX, TD, TH = 3.68, -20.3, 1.20                             # torretta delle campane
XM, DM, ZM = 19.50, -4.45, 9.64                            # Municipio: spigolo destro, retro del corpo davanti, cima
NX, NR, NZ0, NZS = 4.41, 0.395, 2.25, 3.72                 # nicchie


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def piano(d):
    """sposta il piano di lavoro a sporgenza d. Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + d * nx, cy + d * ny, ux, uy, nx, ny]
    return prima


def spec(s, pl):
    """linea in pianta specchiata a sinistra, sempre percorsa da sinistra a destra di chi la guarda da fuori."""
    return pl if s > 0 else [(-x, d) for x, d in pl[::-1]]


def tutta(destra):
    """pianta simmetrica da metà destra (dall'asse verso fuori)."""
    return [(-x, d) for x, d in destra[::-1]] + destra


def lungo(pl, passo, fai, salta=0.10):
    """chiama fai(x) a passo regolare su ogni lato della pianta, col piano di lavoro girato su quel lato."""
    for p, q in zip(pl, pl[1:]):
        w, base = su_faccia(p, q)
        if 2 * w > salta:
            n = max(1, round(2 * w / passo))
            for i in range(n):
                fai(-w + 2 * w * (i + 0.5) / n)
        kit.frame[:] = base


def dentelli(pl, z0, z1, passo, sporge, pieno=0.58, mat=MO, lod=True):
    lungo(pl, passo, lambda x: box(mat, x - passo * pieno / 2, x + passo * pieno / 2, z0, z1, -0.02, sporge))
    for p, q in zip(pl, pl[1:]) if lod else ():
        w, base = su_faccia(p, q)
        if w > 0.4:
            lontana(mat, rett(-w, w, z0, z1), 0, sporge * 0.8, False)
        kit.frame[:] = base


def riquadro(mat, x0, x1, z0, z1, d, largo=0.06, alto=0.04):
    """specchio con la cornicetta in rilievo."""
    anello(mat, rett(x0 + largo, x1 - largo, z0 + largo, z1 - largo), rett(x0, x1, z0, z1), [(0, d - 0.02), (0, d + 0.4 * alto), (0.5, d + alto), (1, d + alto), (1, d - 0.02)])


def tronco(mat, x, d, z0, z1, a0, b0, a1, b1, d1=None):
    """tronco di piramide: mezze misure (a in x, b in d) sotto e sopra."""
    d1 = d if d1 is None else d1
    v = [kit.P(x + q * a, z, e0 + e * b) for z, a, b, e0 in ((z0, a0, b0, d), (z1, a1, b1, d1)) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def gobba(mat, pts, d0, d1, dentro=0.45):
    """sagoma da lontano smussata verso il centro: prende luce e ombra anche contro un muro dello stesso colore."""
    n = len(pts)
    cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    v = [kit.P(cx + (x - cx) * k, cz + (z - cz) * k, d) for k, d in ((dentro, d1), (1.0, d0)) for x, z in pts]
    scultura.lontano(mat, v, [list(range(n))] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)], 1)


# ---- sculture --------------------------------------------------------------------------------------------------------------
def sculture():
    D = {}
    # l'Annunziata sul portale: velo, corona di stelle, una mano bassa e l'altra avanti
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.105, 1.54, -0.04), (0.02 + l * 0.16, 1.24, -0.04), 0.045, 0.060) for l in (-1, 1)]
    velo += [("c", (-0.24, 1.18, -0.02), (-0.30, 0.55, 0.0), 0.055, 0.085), ("c", (0.24, 1.18, -0.02), (0.26, 0.40, 0.0), 0.055, 0.085)]
    D["vergine"] = scolpisci("sogliano_vergine", _ritto(((-0.32, 1.00, 0.06), (0.33, 1.02, 0.08)), ((-0.42, 0.72, 0.16), (0.37, 1.20, 0.22)), viso(0.02, 1.535, 0.045, 0.120), velo), 0.0115, 3000, 2)
    # i due agostiniani nelle nicchie: consumati, senza testa e senza mani, con la mozzetta, la cinta lunga e le maniche larghe
    def frate(nome, storto, gomiti, mani):
        q = [("u", (0.02, 1.36, 0.0), (0.21, 0.10, 0.15)), ("u", (0.02, 1.24, 0.02), (0.27, 0.12, 0.155)), ("u", (0.02, 1.43, 0.02), (0.075, 0.035, 0.07))]
        q += [("c", (-0.17, 0.97, 0.10), (0.21, 0.97, 0.10), 0.032, 0.032), ("b", (0.03 + storto, 0.55, 0.185), (0.030, 0.42, 0.018))]
        for l, g, m in zip((-1, 1), gomiti, mani):         # la bocca larga delle maniche
            q += [("c", m, (m[0] + l * 0.015, m[1] - 0.30, m[2] - 0.05), 0.075, 0.040), ("c", g, (g[0] - l * 0.02, g[1] - 0.26, g[2]), 0.075, 0.045)]
        q += [("c", (0.24 * math.cos(t), 0.08, 0.21 * math.sin(t)), (0.02 + 0.17 * math.cos(t), 0.90, 0.14 * math.sin(t)), 0.034, 0.022) for t in (0.45, 0.95, 1.4, 1.85, 2.3, 2.75)]
        return scolpisci(nome, _ritto(gomiti, mani, [], q, manto=0), 0.012, 2400, 3)
    D["agostino"] = frate("sogliano_agostino", 0.0, ((-0.37, 1.02, 0.05), (0.40, 1.04, 0.05)), ((-0.30, 0.98, 0.17), (0.36, 1.02, 0.16)))
    D["nicola"] = frate("sogliano_nicola", 0.03, ((-0.33, 1.04, 0.07), (0.40, 1.10, 0.04)), ((-0.20, 1.02, 0.19), (0.38, 1.24, 0.16)))
    # stemma dei Filomarino: fogliame a pennacchi attorno allo scudo (che è a parte), origine al centro dello scudo
    q = []
    for l in (-1, 1):
        for x, z, a, b in ((0.36, 0.38, 0.11, 0.055), (0.47, 0.44, 0.07, 0.06), (0.52, 0.28, 0.06, 0.09), (0.60, 0.13, 0.055, 0.12), (0.58, -0.04, 0.06, 0.07), (0.43, 0.20, 0.07, 0.09), (0.40, 0.02, 0.06, 0.11), (0.41, -0.18, 0.07, 0.09), (0.36, -0.33, 0.075, 0.07), (0.46, -0.30, 0.04, 0.05), (0.24, 0.40, 0.09, 0.06)):
            q.append(("u", (l * x, z, 0.055), (a, b, 0.055)))
        for (x0, z0), (x1, z1), r in (((0.30, 0.36), (0.50, 0.38), 0.030), ((0.50, 0.38), (0.60, 0.20), 0.028), ((0.60, 0.20), (0.57, -0.05), 0.024), ((0.36, 0.28), (0.40, -0.05), 0.032), ((0.40, -0.05), (0.36, -0.34), 0.030)):
            q.append(("c", (l * x0, z0, 0.03), (l * x1, z1, 0.03), r, r * 0.8))
    D["fogliame"] = scolpisci("sogliano_fogliame", q, 0.0135, 2600, 1)
    # corona marchionale sopra lo scudo
    q = [("t", (0, 0.0, 0.05), (0, 0.10, 0.05), 0.175, 0.20)]
    for k in range(9):
        t = math.pi * k / 8
        q += [("u", (0.235 * math.cos(t), 0.165, 0.05 + 0.18 * math.sin(t)), (0.040, 0.070, 0.035)), ("u", (0.255 * math.cos(t), 0.235, 0.05 + 0.20 * math.sin(t)), (0.028, 0.030, 0.026))]
    D["corona"] = scolpisci("sogliano_corona", q, 0.0115, 1300, 1)
    # conchiglia sul fregio del finestrone
    q = [("u", (0, 0.02, 0.03), (0.08, 0.05, 0.05))]
    for k in range(9):
        t = math.pi * (k + 0.5) / 9
        q += [("c", (0.04 * math.cos(t), 0.03, 0.03), (0.225 * math.cos(t), 0.05 + 0.24 * math.sin(t), 0.075), 0.016, 0.034)]
    D["conchiglia"] = scolpisci("sogliano_conchiglia", q, 0.0105, 900, 1)
    # cartiglio al centro del fregio del portale: accartocci e foglie
    q = [("u", (0, 0, 0.04), (0.095, 0.070, 0.055))]
    for l in (-1, 1):
        for e in (-1, 1):
            q += [("c", (l * 0.08, e * 0.03, 0.03), (l * 0.17, e * 0.095, 0.045), 0.026, 0.022), ("u", (l * 0.20, e * 0.085, 0.04), (0.035, 0.030, 0.035)), ("u", (l * 0.12, e * 0.115, 0.03), (0.045, 0.022, 0.03)), ("u", (l * 0.27, e * 0.045, 0.03), (0.040, 0.030, 0.030))]
        q += [("c", (l * 0.10, 0, 0.03), (l * 0.31, 0, 0.03), 0.028, 0.012)]
    q += [("u", (0, e * 0.105, 0.03), (0.05, 0.030, 0.035)) for e in (-1, 1)]
    D["cartiglio"] = scolpisci("sogliano_cartiglio", q, 0.0095, 1200, 1)
    # rosetta di foglie sui dadi del fregio
    q = [("u", (0, 0, 0.035), (0.026, 0.026, 0.026))]
    for k in range(4):
        t = math.pi / 4 + math.pi / 2 * k
        q += [("u", (0.060 * math.cos(t), 0.065 * math.sin(t), 0.02), (0.040, 0.044, 0.026)), ("u", (0.085 * math.cos(t + 0.78), 0.105 * math.sin(t + 0.78), 0.015), (0.022, 0.026, 0.02))]
    D["rosetta"] = scolpisci("sogliano_rosetta", q, 0.0085, 420, 1)
    # foglia d'acanto accartocciata sulle volute (alta 0,5, appoggiata sull'arco)
    q = []
    for k in range(7):
        t = k / 6
        q += [("u", (-0.30 + 0.60 * t, 0.02 + 0.07 * math.sin(math.pi * t), 0.0), (0.075, 0.060, 0.15)), ("u", (-0.30 + 0.60 * t, 0.10 + 0.06 * math.sin(math.pi * t) + 0.02 * (k % 2), 0.06), (0.045, 0.045, 0.09))]
    D["foglia"] = scolpisci("sogliano_foglia", q, 0.0125, 700, 1)
    # mensola del finestrone con la goccia di foglie sotto (origine in alto sul muro)
    q = [("u", (0, -0.10, 0.10), (0.115, 0.095, 0.12)), ("c", (0, -0.14, 0.12), (0, -0.40, 0.05), 0.095, 0.075), ("u", (0, -0.44, 0.06), (0.085, 0.060, 0.065))]
    q += [("u", (0, -0.58, 0.03), (0.070, 0.085, 0.045)), ("u", (0, -0.72, 0.03), (0.080, 0.085, 0.045)), ("u", (0, -0.84, 0.025), (0.055, 0.065, 0.035)), ("u", (0, -0.92, 0.02), (0.026, 0.035, 0.025))]
    D["mensola"] = scolpisci("sogliano_mensola", q, 0.0115, 800, 1)
    scultura.figure()
    D["capitello"] = leggera("capitello", 2600)
    return D


def statua(m, x, z, d, k, alta=1.70, mat=ST, lod=None):
    posa(mat, m, x, z, d, k)
    h = alta * k
    gobba(mat, [(x - 0.24 * k, z), (x + 0.26 * k, z), (x + 0.33 * k, z + 0.72 * h), (x + 0.10 * k, z + 0.86 * h), (x + 0.07 * k, z + h), (x - 0.05 * k, z + h), (x - 0.08 * k, z + 0.86 * h), (x - 0.31 * k, z + 0.72 * h)],
          *(lod or (d - 0.12 * k, d + 0.20 * k)))


# ---- facciata --------------------------------------------------------------------------------------------------------------
ORD = [(XI, W), (XI, 0.0), (XE, 0.0), (XE, RIS)]            # parasta d'angolo e il suo fianco


def facciata(D):
    solido(PB, rett(-XI - 0.03, XI + 0.03, FONDO - 0.02, ZB), [(rett(-1.10, 1.10, FONDO, 4.46), None)], -0.62, W)
    solido(PF, rett(-XI - 0.03, XI + 0.03, ZB, 14.40), [(rett(-0.68, 0.68, 8.28, 11.10), None)], -0.62, W)
    for s in (-1, 1):
        c = s * NX
        foro = contorno_arco(c, NR, NZ0 - 0.13, NZS, 16)
        solido(PB, rett(*X(s, XI, XE), FONDO - 0.02, ZB), [(foro, None)], -0.50, 0.0)
        box(PF, *X(s, XI, XE), ZB, 14.40, -0.50, 0.0)
        for m, z0, z1 in ((PB, FONDO, ZB), (PF, ZB, 14.40)):
            box(m, *X(s, XI, XE), z0, z1, -1.0, -0.49)
        box(PN, *X(s, XE - 0.6, XE), FONDO, 14.40, RIS, -0.95)
        nicchia(D["agostino" if s < 0 else "nicola"], c)
        # zoccolo che sporge, con la cimasa a scivolo
        for pl in ([(2.02, W), (XI, W)] + ORD[1:],):
            corsa(PB, spec(s, pl), [(0.23, FONDO), (0.23, 1.07), (0.19, 1.10), (0.12, 1.20), (0.0, 1.24)], -0.2)
        # capitello dorico della parasta
        corsa(MO, spec(s, ORD), [(0.0, 12.87), (0.03, 12.90), (0.03, 13.04), (0.055, 13.06), (0.055, 13.11), (0.075, 13.15), (0.125, 13.24), (0.14, 13.26), (0.14, 13.34), (0.0, 13.37)], -0.1)
    # trabeazione: architrave a due fasce, fregio liscio, dentelli, gocciolatoio
    pl = tutta(ORD)
    for s in (-1, 1):
        box(PF, *X(s, XE - 0.6, XE), 14.35, 15.03, RIS, 0.0)
        box(PF, *X(s, XI, XE), 14.35, 15.03, -1.0, 0.0)
    box(PF, -XI - 0.05, XI + 0.05, 14.35, 15.03, -1.0, W)
    corsa(MO, pl, [(0.0, 13.36), (0.025, 13.37), (0.025, 13.56), (0.05, 13.575), (0.05, 13.71), (0.08, 13.74), (0.125, 13.79), (0.135, 13.80), (0.135, 13.86), (0.0, 13.885)], -0.1)
    corsa(MO, pl, [(0.0, 14.34), (0.03, 14.36), (0.05, 14.39), (0.05, 14.66)], -0.2)
    dentelli(pl, 14.42, 14.625, 0.137, 0.175, 0.55)
    corsa(MO, pl, [(0.185, 14.64), (0.21, 14.68), (0.55, 14.70), (0.55, 14.83), (0.575, 14.84), (0.60, 14.86), (0.66, 14.93), (0.70, 14.97), (0.70, 15.0)], -0.6)
    corsa(SC, pl, [(0.70, 14.995), (0.715, 15.0), (0.715, ZT), (-0.9, ZT + 0.05)], -0.9)
    finestrone(D)
    stemma(D)
    portale(D)
    for x, z in ((-3.05, 9.95), (-1.55, 9.75), (1.75, 9.75), (3.75, 10.75), (-2.70, 7.90), (1.80, 7.85), (3.75, 5.75)):      # buche pontaie
        d = 0.0 if abs(x) > XI else W
        box(BU, x - 0.04, x + 0.04, z - 0.07, z + 0.07, d - 0.1, d + 0.004)


def nicchia(santo, c):
    """nicchia col guscio a conchiglia, il davanzale, il dado e il santo consumato."""
    base = piano(-0.004)
    from galatone_crocifisso import conca
    conca(PB, c, NR + 0.004, NZ0 - 0.13, NZS, 0.42)
    n = 11
    for k in range(n):                                     # le coste si aprono dal basso verso l'orlo smerlato
        t = math.pi * (k + 0.5) / n
        a, b = math.cos(t), math.sin(t)
        q = [(c + a * NR * u, NZS + 0.03 + b * NR * v, -0.42 * w) for u, v, w in ((0.06, 0.05, 0.90), (0.50, 0.50, 0.84), (0.80, 0.80, 0.56), (0.965, 0.94, 0.08))]
        for (p, e), (r0, r1) in zip(zip(q, q[1:]), ((0.013, 0.026), (0.026, 0.038), (0.038, 0.052))):
            tube(ST, p, e, r0, r1, 6)
    ball(ST, c, NZS + 0.03, -0.36, 0.055, 8)
    box(MO, c - NR, c + NR, NZS - 0.03, NZS + 0.02, -0.40, -0.33)
    kit.frame[:] = base
    corsa(MO, [(c - NR - 0.02, -0.02), (c - NR - 0.02, 0.0), (c + NR + 0.02, 0.0), (c + NR + 0.02, -0.02)], [(0.0, NZ0 - 0.14), (0.04, NZ0 - 0.12), (0.05, NZ0 - 0.07), (0.05, NZ0 - 0.02), (0.02, NZ0)], -0.40)
    box(ST, c - 0.31, c + 0.31, NZ0 - 0.02, NZ0 + 0.27, -0.36, -0.03)
    statua(santo, c - 0.01, NZ0 + 0.265, -0.18, 0.73, 1.46, lod=(0.0, 0.11))
    lontana(SC, contorno_arco(c, NR, NZ0, NZS, 6), W, 0.004, False)


def finestrone(D):
    base = piano(W)
    foro = rett(-0.68, 0.68, 8.28, 11.10)
    # mostra: fascia interna a gola e stipite scolpito
    anello(MO, rett(-0.675, 0.675, 8.285, 11.095), rett(-0.86, 0.86, 8.10, 11.28), [(0, -0.30), (0, 0.03), (0.35, 0.03), (0.40, 0.055), (0.80, 0.055), (0.86, 0.085), (1, 0.085), (1, -0.02)])
    for s in (-1, 1):
        a, b = X(s, 0.88, 1.12)
        box(MO, a, b, 8.12, 11.52, -0.03, 0.05)
        for k in range(9):                                 # il tralcio dello stipite, a bottoni
            ball(ST, s * 1.0, 8.42 + 0.235 * k, 0.045, 0.042 if k % 2 else 0.032, 6)
        posa(ST, D["mensola"], s * 1.0, 11.52, 0.03, 1.0)
        box(MO, a - 0.02, b + 0.02, 11.47, 11.55, -0.03, 0.20)
    corsa(MO, [(-0.87, 0.0), (0.87, 0.0)], [(0.04, 11.26), (0.04, 11.34), (0.07, 11.36), (0.07, 11.44), (0.12, 11.49), (0.12, 11.53), (0.0, 11.55)], -0.05)
    # fregio con la data 16-60 e la conchiglia, dentelli, cornice spezzata
    pl = tutta([(0.87, 0.06), (0.87, 0.20), (1.13, 0.20), (1.13, -0.02)])
    lastra(MO, [(-1.13, -0.03)] + pl + [(1.13, -0.03)], 11.53, 11.98)
    kit.inscription("1  6", -0.72, -0.40, 11.68, 0.15, 0.066, LT, 1)
    kit.inscription("6  0", 0.40, 0.72, 11.68, 0.15, 0.066, LT, 1)
    posa(ST, D["conchiglia"], 0.0, 11.55, 0.05, 1.0)
    for s in (-1, 1):
        posa(ST, D["rosetta"], s * 1.0, 11.69, 0.19, 0.62)
    dentelli(pl, 11.855, 11.915, 0.075, 0.055, lod=False)
    corsa(MO, pl, [(0.0, 11.80), (0.03, 11.82), (0.03, 11.92), (0.07, 11.94), (0.17, 11.96), (0.17, 12.01)], -0.1)
    corsa(MO, pl, [(0.17, 12.005), (0.23, 12.05), (0.23, 12.09), (-0.15, 12.13)], -0.15)
    lontana(MO, rett(-1.33, 1.33, 11.95, 12.09), 0, 0.35)
    # davanzale sulle due mensole a goccia
    pl = [(-1.13, -0.02), (-1.13, 0.05), (1.13, 0.05), (1.13, -0.02)]
    corsa(MO, pl, [(0.0, 7.97), (0.03, 7.99), (0.03, 8.08), (0.07, 8.12), (0.07, 8.18), (0.0, 8.21)], -0.1)
    for s in (-1, 1):
        x = s * 0.83
        box(MO, x - 0.20, x + 0.20, 8.10, 8.19, -0.03, 0.20)
        tronco(ST, x, 0.0, 7.86, 8.11, 0.10, 0.09, 0.18, 0.16)
        tronco(ST, x, 0.0, 7.74, 7.87, 0.045, 0.05, 0.075, 0.07)
        ball(ST, x, 7.72, 0.02, 0.055, 7)
    kit.frame[:] = base
    # vetri a tre pannelli e grata di ferro
    box(BU, -0.75, 0.75, 8.2, 11.2, -0.95, -0.58)
    box(VE, -0.70, 0.70, 8.26, 11.12, -0.58, -0.50)
    for z0, z1 in ((8.28, 9.18), (9.20, 10.10), (10.12, 11.10)):
        for q in ((-0.68, -0.61, z0, z1), (0.61, 0.68, z0, z1), (-0.68, 0.68, z0, z0 + 0.055), (-0.68, 0.68, z1 - 0.055, z1), (-0.025, 0.025, z0, z1)):
            box(LM, *q, -0.51, -0.45)
    for k in range(5):
        x = -0.68 + 1.36 * (k + 1) / 6
        box(FE, x - 0.012, x + 0.012, 8.28, 11.10, -0.36, -0.335)
    for k in range(11):
        z = 8.28 + 2.82 * (k + 0.5) / 11
        box(FE, -0.68, 0.68, z - 0.012, z + 0.012, -0.37, -0.345)


def stemma(D):
    base = piano(W)
    zc = 12.55
    mezzo = [(0.0, 0.36), (0.14, 0.32), (0.28, 0.36), (0.33, 0.28), (0.29, 0.12), (0.31, -0.06), (0.30, -0.24), (0.20, -0.33), (0.0, -0.40)]
    scudo = [(x, zc + z) for x, z in mezzo] + [(-x, zc + z) for x, z in mezzo[-2:0:-1]]
    prisma(ST, scudo, -0.03, 0.055)
    anello(ST, [(x * 0.84, zc + (z - zc) * 0.86) for x, z in scudo], scudo, [(0, 0.03), (0.1, 0.08), (0.6, 0.095), (1, 0.05)])
    # inquartato: due quarti a bande, due con la croce di sant'Andrea
    box(ST, -0.26, 0.26, zc - 0.035, zc - 0.012, 0.03, 0.072)
    box(ST, -0.012, 0.012, zc - 0.33, zc + 0.29, 0.03, 0.072)
    for l, e in ((-1, 1), (1, -1)):
        for k in range(3):
            x, z = l * (0.06 + 0.075 * k), zc + (0.12 if e > 0 else -0.17)
            nastro(ST, [(x - 0.05, z + 0.10), (x + 0.05, z - 0.10)], 0.026, 0.03, 0.078)
        c, z = -l * 0.13, zc + (0.12 if e > 0 else -0.17)
        nastro(ST, [(c - 0.10, z + 0.09), (c + 0.10, z - 0.09)], 0.026, 0.03, 0.074)
        nastro(ST, [(c - 0.10, z - 0.09), (c + 0.10, z + 0.09)], 0.026, 0.03, 0.074)
    posa(ST, D["fogliame"], 0.0, zc, 0.0, 1.0)
    posa(ST, D["corona"], 0.0, zc + 0.44, 0.0, 1.12)
    gobba(ST, scudo, 0, 0.12, 0.7)
    gobba(ST, [(-0.20, zc + 0.44), (0.20, zc + 0.44), (0.29, zc + 0.75), (-0.29, zc + 0.75)], 0, 0.22)
    for l in (-1, 1):
        gobba(ST, [(l * 0.30, zc - 0.36), (l * 0.46, zc - 0.34), (l * 0.64, zc + 0.05), (l * 0.55, zc + 0.44), (l * 0.32, zc + 0.36)][::l], 0, 0.11, 0.3)
    kit.frame[:] = base


# ---- portale ------------------------------------------------------------------------------------------------------------------
CX, CD, CR = 1.64, 0.185, 0.182                            # colonne


def portone():
    """due battenti di legno a riquadri, quattro file di specchi e il pannello a ginocchio in mezzo."""
    d = -0.36
    box(BU, -1.15, 1.15, FONDO, 4.5, d - 0.4, d - 0.08)
    for s in (-1, 1):
        box(LE, *X(s, 0.006, 1.12), 0.08, 4.38, d - 0.09, d)
        for z0, z1 in ((3.68, 4.30), (2.94, 3.60), (2.13, 2.84), (1.23, 2.05), (0.24, 1.13)):
            riquadro(LE, *X(s, 0.73, 1.06), z0, z1, d)
        for z0, z1 in ((3.68, 4.30), (1.23, 2.05), (0.24, 1.13)):
            riquadro(LE, *X(s, 0.07, 0.61), z0, z1, d)
        box(LE, *X(s, 0.655, 0.695), 0.08, 4.38, d - 0.02, d + 0.022)
        # specchi di mezzo: uno sopra l'altro, divisi dall'arco a ginocchio
        prisma_ = [(0.07, 3.60), (0.61, 3.60), (0.61, 2.80), (0.52, 2.84), (0.44, 2.95), (0.30, 3.06), (0.07, 3.10)]
        sotto = [(0.07, 2.13), (0.61, 2.13), (0.61, 2.60), (0.52, 2.68), (0.42, 2.80), (0.28, 2.90), (0.07, 2.94)]
        for giro in (prisma_, sotto):
            cx, cz = sum(p[0] for p in giro) / len(giro), sum(p[1] for p in giro) / len(giro)
            f = [(s * x, z) for x, z in giro]
            t = [(s * (cx + (x - cx) * 0.80), cz + (z - cz) * 0.86) for x, z in giro]
            anello(LE, t, f, [(0, d - 0.02), (0, d + 0.012), (0.5, d + 0.03), (1, d + 0.03), (1, d - 0.02)])
        arco = curva([(0.0, 3.04), (0.28, 2.985), (0.44, 2.86), (0.54, 2.74), (0.64, 2.68)], 3)
        nastro(LE, [(s * x, z) for x, z in arco], 0.065, d - 0.01, d + 0.055)
        box(LE, *X(s, 0.0, 1.10), 0.08, 0.20, d - 0.02, d + 0.03)
    box(LE, -0.03, 0.03, 0.08, 4.38, d - 0.02, d + 0.045)
    ball(FE, 0.12, 1.18, d + 0.05, 0.035, 7)


def portale(D):
    portone()
    box(MO, -1.12, 1.12, FONDO, 0.09, -0.62, 0.02)          # soglia
    base = piano(W)
    # mostra della porta: tre fasce, con le orecchie a scalini nell'architrave
    for t0, t1, e in ((0.0, 0.09, 0.05), (0.08, 0.19, 0.08), (0.18, 0.27, 0.13)):
        box(MO, *X(-1, 1.10 + t0, 1.10 + t1), FONDO, 4.46 + t1, -0.35, e)
        box(MO, *X(1, 1.10 + t0, 1.10 + t1), FONDO, 4.46 + t1, -0.35, e)
        box(MO, -1.10 - t0, 1.10 + t0, 4.46 + t0, 4.46 + t1, -0.35, e)
    for h, z0, z1, e in ((0.62, 4.545, 4.66, 0.10), (0.50, 4.63, 4.76, 0.155)):
        box(MO, -h, h, z0, z1, 0.0, e)
    # muro del portale dietro le colonne
    for s in (-1, 1):
        box(PF, *X(s, 1.36, 2.03), FONDO, 5.6, -0.05, 0.14)
    box(PF, -1.40, 1.40, 4.70, 5.6, -0.05, 0.10)
    kit.frame[:] = base
    r = 0.02
    for s in (-1, 1):
        x = s * CX
        # piedistallo in due risalti
        pl = spec(s, [(1.33, W), (1.33, r), (1.39, r), (1.39, 0.40), (1.90, 0.40), (1.90, r + 0.03), (2.06, r + 0.03), (2.06, W)])
        lastra(PF, pl, FONDO, 1.24)
        corsa(PF, pl, [(0.05, FONDO), (0.05, 0.16), (0.0, 0.21)], -0.05)
        corsa(MO, pl, [(0.0, 1.13), (0.03, 1.16), (0.05, 1.21), (0.09, 1.25), (0.11, 1.26), (0.11, 1.33), (0.0, 1.36)], -0.05)
        # controparasta con base e capitello
        corsa(MO, spec(s, [(1.36, W), (1.36, r), (2.03, r), (2.03, W)]), [(0.05, 1.34), (0.06, 1.38), (0.05, 1.43), (0.02, 1.46), (0.02, 1.49), (0.0, 1.53)], -0.05)
        box(MO, x - 0.255, x + 0.255, 1.345, 1.405, 0.0, CD + 0.25)
        lathe(MO, x, CD, 1.40, [(0.0, 0.235), (0.025, 0.247), (0.05, 0.235), (0.065, 0.205), (0.085, 0.202), (0.10, 0.218), (0.12, 0.215), (0.135, 0.19), (0.15, CR)], seg=22)
        fusto_strigilato(CO, x, CD, 1.545, 4.27, CR, 0.160, 20, 0.0, 0.017, 1)
        lathe(MO, x, CD, 4.255, [(0.0, 0.160), (0.015, 0.180), (0.04, 0.180), (0.055, 0.162)], seg=22)
        posa(ST, D["capitello"], x, 4.30, CD, 0.90, kz=0.49 / 0.44)
        lontana(ST, [(x - 0.17, 4.30), (x + 0.17, 4.30), (x + 0.27, 4.79), (x - 0.27, 4.79)], 0, CD + 0.24)
        b2 = piano(r - 0.20)
        posa(ST, D["capitello"], s * 1.99, 4.30, 0.02, 0.62, kz=0.49 / 0.44)
        kit.frame[:] = b2
    # trabeazione a risalti sopra le colonne
    pl = tutta([(1.46, -0.02), (1.46, 0.33), (1.82, 0.33), (1.82, 0.05), (1.99, 0.05), (1.99, W)])
    lastra(PF, [(-1.99, W - 0.05)] + pl + [(1.99, W - 0.05)], 4.79, 5.72)
    corsa(MO, pl, [(0.0, 4.79), (0.015, 4.795), (0.015, 4.87), (0.03, 4.88), (0.03, 4.95), (0.07, 4.99), (0.08, 5.0), (0.08, 5.05), (0.0, 5.065)], -0.05)
    kit.inscription("DEIPARAE  SEM", -1.30, -0.42, 5.19, 0.125, -0.012, LT, 1)
    kit.inscription("PER  VIRGINI", 0.42, 1.30, 5.19, 0.125, -0.012, LT, 1)
    posa(ST, D["cartiglio"], 0.0, 5.19, -0.02, 1.0)
    gobba(ST, [(-0.32, 5.10), (0.32, 5.10), (0.32, 5.28), (-0.32, 5.28)], -0.05, 0.06, 0.6)
    for s in (-1, 1):
        posa(ST, D["rosetta"], s * CX, 5.205, 0.33, 1.08)
    corsa(MO, pl, [(0.0, 5.34), (0.03, 5.36), (0.04, 5.38), (0.04, 5.53)], -0.1)
    dentelli(pl, 5.40, 5.495, 0.078, 0.085)
    corsa(MO, pl, [(0.09, 5.515), (0.12, 5.55), (0.27, 5.565), (0.27, 5.65), (0.29, 5.66)], -0.15)
    corsa(SC, pl, [(0.29, 5.655), (0.36, 5.74), (0.36, 5.785), (-0.2, 5.82)], -0.2)
    fastigio(D)


def fastigio(D):
    """volute spezzate, la Vergine sul piedistallo a gradoni e le due guglie con la fiamma."""
    z0 = 5.80
    for s in (-1, 1):
        d0, d1 = -0.05, 0.50
        arco = curva([(2.06, 5.93), (2.05, 6.07), (1.95, 6.19), (1.83, 6.27), (1.74, 6.40), (1.62, 6.53), (1.42, 6.61), (1.22, 6.58), (1.08, 6.46), (1.05, 6.32)], 3)
        n = len(arco)
        nastro(ST, [(s * x, z) for x, z in arco], [0.12 + 0.12 * math.sin(math.pi * k / (n - 1)) for k in range(n)], d0, d1)
        nastro(ST, [(s * (x - 0.02), z - 0.10) for x, z in arco[3:-4]], 0.06, d0, d1 + 0.03)
        chiocciola(ST, s * 1.93, 5.95, 0.15, d0, d1 + 0.04, s, 1.5, 0.34)
        chiocciola(ST, s * 1.18, 6.33, 0.155, d0, d1 + 0.05, -s, 1.6, 0.34)
        kit.disc(ST, s * 1.18, 6.33, 0.07, d0, d1 + 0.02, 10)
        kit.disc(ST, s * 1.93, 5.95, 0.07, d0, d1 + 0.02, 10)
        # il timpano arretrato sotto l'arco, coi tre anelli e gli ovoli
        prisma(ST, [(s * x, z) for x, z in [(1.36, z0 - 0.02), (2.0, z0 - 0.02), (1.95, 6.05), (1.72, 6.28), (1.52, 6.46), (1.36, 6.46)]], d0, 0.27)
        for r, e in ((0.46, 0.33), (0.34, 0.36)):
            nastro(ST, [(s * (1.38 + r * math.cos(t)), z0 + 0.06 + r * 1.2 * math.sin(t)) for t in (math.pi / 2 * k / 7 for k in range(8))], 0.05, 0.2, e)
        for k in range(5):
            t = math.pi / 2 * (k + 0.5) / 5
            ball(ST, s * (1.38 + 0.225 * math.cos(t)), z0 + 0.06 + 0.27 * math.sin(t), 0.29, 0.034, 6)
        posa(ST, D["foglia"], s * 1.40, 6.62, 0.26, 0.75, giro=s * -0.12)
        posa(ST, D["foglia"], s * 1.70, 6.44, 0.28, 0.80, giro=s * -0.85)
        posa(ST, D["foglia"], s * 1.98, 6.16, 0.28, 0.55, giro=s * -0.75)
        for x, z, k in ((1.30, 6.44, 0.50), (1.60, 6.38, 0.55), (1.84, 6.14, 0.45)):      # foglie sul davanti del nastro
            posa(ST, D["foglia"], s * x, z, d1 - 0.02, k, giro=s * (-0.9 if x > 1.5 else -0.1))
        for giro in ([(1.03, 6.18), (1.34, 6.18), (1.62, 6.36), (1.60, 6.60), (1.40, 6.68), (1.15, 6.60), (1.02, 6.40)], [(1.70, z0), (2.09, z0), (2.07, 6.10), (1.84, 6.34), (1.60, 6.58), (1.52, 6.32), (1.66, 6.12)]):
            gobba(ST, [(s * x, z) for x, z in giro][::s], 0, d1 + 0.05, 0.65)
        lontana(SC, [(s * x, z) for x, z in ((1.38, z0), (1.72, z0), (1.68, 6.12), (1.38, 6.24))][::s], 0, 0.22)
        # guglia
        x, d = s * 0.755, 0.20
        box(ST, x - 0.215, x + 0.215, z0 - 0.02, 5.86, d - 0.21, d + 0.21)
        box(ST, x - 0.185, x + 0.185, 5.85, 5.98, d - 0.18, d + 0.18)
        box(ST, x - 0.205, x + 0.205, 5.97, 6.03, d - 0.20, d + 0.20)
        tronco(ST, x, d, 6.03, 6.70, 0.135, 0.135, 0.072, 0.072)
        lathe(ST, x, d, 6.69, [(0.0, 0.085), (0.03, 0.085), (0.05, 0.06), (0.09, 0.10), (0.15, 0.118), (0.21, 0.095), (0.26, 0.05), (0.32, 0.03), (0.37, 0.008)], seg=12)
        lontana(ST, rett(x - 0.2, x + 0.2, z0, 6.02), 0, d + 0.2)
        gobba(ST, [(x - 0.14, 6.02), (x + 0.14, 6.02), (x + 0.08, 6.72), (x + 0.11, 6.84), (x, 7.05), (x - 0.11, 6.84), (x - 0.08, 6.72)], d - 0.1, d + 0.13, 0.4)
    box(ST, -0.48, 0.48, z0 - 0.02, 5.94, -0.08, 0.50)
    lontana(ST, [(-0.48, z0), (0.48, z0), (0.48, 5.94), (0.27, 5.98), (0.27, 6.18), (-0.27, 6.18), (-0.27, 5.98), (-0.48, 5.94)], 0, 0.45)
    box(ST, -0.33, 0.33, 5.93, 6.03, -0.04, 0.45)
    corsa(ST, [(-0.245, -0.02), (-0.245, 0.42), (0.245, 0.42), (0.245, -0.02)], [(0.03, 6.02), (0.0, 6.06), (0.0, 6.12), (0.035, 6.15), (0.035, 6.18), (0.0, 6.19)], -0.2)
    lastra(ST, [(-0.24, -0.02), (-0.24, 0.41), (0.24, 0.41), (0.24, -0.02)], 6.0, 6.185)
    statua(D["vergine"], -0.02, 6.18, 0.20, 0.755)
    for k in range(12):                                    # la corona di stelle
        t = 2 * math.pi * k / 12
        ball(MO, -0.005 + 0.135 * math.cos(t), 6.18 + 1.565 * 0.755 + 0.145 * math.sin(t), 0.19, 0.016, 5)


# ---- Municipio ------------------------------------------------------------------------------------------------------------------
FIN = [(6.635, 0.615, 5.10, 7.94, 0.185, 0.20), (10.03, 0.37, 6.01, 7.53, 0.28, 0.21), (14.0, 0.37, 6.01, 7.53, 0.28, 0.21), (17.9, 0.37, 6.01, 7.53, 0.28, 0.21)]
AX, AR, AZ = 6.645, 0.805, 2.72                            # androne


def municipio():
    base = piano(W)
    x0 = XE - 0.03
    arco = contorno_arco(AX, AR + 0.03, FONDO, AZ, 18)
    solido(IN, rett(x0, XM, FONDO - 0.02, 9.50), [(arco, None)] + [(rett(c - w, c + w, a, b), None) for c, w, a, b, _, _ in FIN], -0.50, 0.0)
    corsa(ZO, [(AX + AR + 0.40, 0.0), (XM, 0.0), (XM, -0.6)], [(0.025, FONDO), (0.025, 1.08), (0.0, 1.10)], -0.05)
    pl = [(x0, 0.0), (XM, 0.0), (XM, DM - W)]
    corsa(MO, pl, [(0.0, 9.40), (0.03, 9.42), (0.03, 9.47), (0.08, 9.52), (0.13, 9.55), (0.13, 9.60)], -0.3)
    corsa(SC, pl, [(0.13, 9.595), (0.17, 9.62), (0.17, 9.66), (-0.3, 9.69)], -0.3)
    # corpo: fianco, retro e lastrico
    box(IN, XM - 0.4, XM, FONDO, 9.50, DM - W, -0.45)
    box(IN, XE - 0.1, XM, FONDO, 9.50, DM - W, DM - W + 0.35)
    box(TT, XE - 0.1, XM - 0.1, 9.2, 9.45, DM - W + 0.1, -0.1)
    for a, b, e0, e1 in ((XE - 0.1, XM, DM - W, DM - W + 0.35),):
        box(SC, a, b, 9.49, 9.68, e0, e1)
    for i, (c, w, a, b, tl, th) in enumerate(FIN):
        anello(MO, rett(c - w + 0.004, c + w - 0.004, a + 0.004, b - 0.004), rett(c - w - tl, c + w + tl, a - (0.0 if i == 0 else 0.21), b + th), [(0, -0.20), (0, 0.025), (0.8, 0.025), (0.86, 0.045), (1, 0.045), (1, -0.02)])
        box(BU, c - w - 0.05, c + w + 0.05, a - 0.05, b + 0.05, -0.80, -0.32)
        box(VE, c - w, c + w, a, b, -0.33, -0.27)
        for q in ((c - w, c - w + 0.07, a, b), (c + w - 0.07, c + w, a, b), (c - w, c + w, b - 0.07, b), (c - w, c + w, a, a + (0.55 if i == 0 else 0.09)), (c - 0.055, c + 0.055, a, b)):
            box(LM, *q, -0.28, -0.20)
    # balconcino di ferro della finestra delle bandiere
    c, w = FIN[0][0], FIN[0][1]
    for z in (5.16, 5.42, 5.93, 6.0):
        box(LM, c - w, c + w, z - 0.012, z + 0.012, -0.07, -0.045)
    for k in range(9):
        x = c - w + 2 * w * k / 8
        box(LM, x - 0.009, x + 0.009, 5.42, 5.98, -0.067, -0.048)
    for s in (-1, 1):
        chiocciola(LM, c + s * 0.16, 5.70, 0.13, -0.07, -0.045, s, 1.3, 0.13)
        chiocciola(LM, c + s * 0.42, 5.68, 0.11, -0.07, -0.045, -s, 1.3, 0.13)
    lontana(LM, rett(c - w, c + w, 5.1, 6.0), 0, -0.06, False)
    androne()
    # targhe e pluviale
    box(TA, 7.88, 8.69, 1.98, 2.47, 0.0, 0.035)
    kit.inscription("MUNICIPIO", 7.98, 8.60, 2.12, 0.13, 0.038, BU, 2)
    box(TA, 8.03, 8.56, 1.68, 1.965, 0.0, 0.03)
    kit.inscription("POLIZIA MUNICIPALE", 8.08, 8.51, 1.82, 0.06, 0.033, BU, 1)
    lontana(TA, rett(7.88, 8.69, 1.98, 2.47), 0, 0.035)
    tube(IN, (5.33, 1.25, 0.06), (5.33, 5.0, 0.06), 0.035, seg=8)
    box(FE, 5.27, 5.42, 4.98, 5.10, 0.0, 0.10)
    kit.frame[:] = base
    bandiera((6.02, 5.16, W + 0.02), (5.66, 7.84, W + 0.62), (VB, BI, RO), 1)
    bandiera((7.20, 5.16, W + 0.02), (7.60, 7.86, W + 0.62), (BL, BL, BL), -1)


def androne():
    """portone ad arco: ghiera larga di conci, piedritti con l'imposta, un battente chiuso e l'altro aperto sul buio."""
    n = 11
    for k in range(n):
        a, b = math.pi * k / n + 0.004, math.pi * (k + 1) / n - 0.004
        m = [(AX + r * math.cos(t), AZ + 0.02 + r * math.sin(t)) for r, seq in ((AR + 0.395, (a, (a + b) / 2, b)), (AR, (b, (a + b) / 2, a))) for t in seq]
        prisma(ZO, m, -0.505, 0.04)
        prisma(BU, m, -1.0, -0.51)
    for k in range(8):
        lontana(ZO, [(AX + r * math.cos(t), AZ + r * math.sin(t)) for r, t in ((1.2, math.pi * k / 8), (1.2, math.pi * (k + 1) / 8), (AR, math.pi * (k + 1) / 8), (AR, math.pi * k / 8))], 0, 0.04, False)
    for s in (-1, 1):
        a, b = X(1, *sorted((AX + s * AR, AX + s * (AR + 0.40))))
        box(MO, a, b, FONDO, AZ - 0.13, -0.505, 0.05)
        corsa(MO, [(a, -0.50), (a, 0.05), (b, 0.05), (b, -0.02)] if s > 0 else [(a, -0.02), (a, 0.05), (b, 0.05), (b, -0.50)],
              [(0.0, AZ - 0.16), (0.03, AZ - 0.14), (0.03, AZ - 0.09), (0.07, AZ - 0.04), (0.07, AZ + 0.02), (0.0, AZ + 0.03)], -0.1)
    box(BU, AX - 0.92, AX + 0.92, FONDO, AZ + 0.95, -1.62, -1.5)
    for a, b in ((AX - AR - 0.1, AX - AR), (AX + AR, AX + AR + 0.1)):
        box(BU, a, b, FONDO, AZ + 0.9, -1.6, -0.48)
    box(BU, AX - 0.9, AX + 0.9, AZ + 0.75, AZ + 0.9, -1.6, -0.48)
    box(ZO, AX - AR, AX + AR, FONDO, 0.04, -1.55, 0.02)
    # battente sinistro, socchiuso
    x0, x1, d = AX - AR, AX - 0.08, -0.42
    box(LM, x0, x1, 0.05, AZ, d - 0.06, d)
    for z0, z1 in ((0.15, 0.85), (1.0, 2.55)):
        riquadro(LM, x0 + 0.10, x1 - 0.08, z0, z1, d, 0.06, 0.03)
    # lunetta di ferro a riccioli sopra il battente
    q = [(AX - 0.08, AZ)] + [(AX + AR * math.cos(t), AZ + AR * math.sin(t)) for t in (math.pi / 2 + 0.1 + (math.pi / 2 - 0.1) * k / 8 for k in range(9))]
    nastro(LM, q + [q[0]], 0.07, d - 0.05, d + 0.005)
    for x, z, r, s in ((AX - 0.26, AZ + 0.24, 0.15, 1), (AX - 0.50, AZ + 0.19, 0.12, -1), (AX - 0.22, AZ + 0.52, 0.11, -1)):
        chiocciola(LM, x, z, r, d - 0.03, d, s, 1.4, 0.16)


def bandiera(p0, p1, colori, verso):
    """bandiera floscia appesa alla metà alta dell'asta: tre teli, con le stelle su quella europea."""
    tube(LM, p0, p1, 0.022, 0.016, 6)
    ball(LM, p1[0], p1[1] + 0.03, p1[2], 0.035, 6)
    n, m = 8, 5
    asta = lambda u: tuple(a + (b - a) * (0.50 + 0.48 * u) for a, b in zip(p0, p1))

    def punto(u, t):
        """u lungo l'asta (1 = punta), t verso il lembo che cade."""
        x, z, d = asta(u)
        cade = 1.35 * t * (0.72 + 0.28 * u)
        piega = 0.055 * math.sin(3.4 * math.pi * u + 2.2 * t) * (0.25 + t)
        return kit.P(x - verso * (0.40 * t - 0.12 * t * u) + piega * 0.6, z - cade, d - 0.10 * t + 0.10 * math.cos(3.4 * math.pi * u) * t * 0.55 + 0.02)

    for k, mat in enumerate(colori):
        t0, t1 = k / 3, (k + 1) / 3
        v, r = [], 2
        for i in range(n + 1):
            for j in range(r + 1):
                v.append(punto(i / n, t0 + (t1 - t0) * j / r))
        f = [[i * (r + 1) + j, (i + 1) * (r + 1) + j, (i + 1) * (r + 1) + j + 1, i * (r + 1) + j + 1] for i in range(n) for j in range(r)]
        o = len(v)
        v2 = [(p[0] + 0.006 * kit.frame[4] * -1, p[1] + 0.006 * kit.frame[5] * -1, p[2]) for p in v]
        kit.add(mat, v + v2, f + [[o + i for i in q[::-1]] for q in f])
        a, b, c, e = (punto(u, t) for u, t in ((0, t0), (1, t0), (1, t1), (0, t1)))
        scultura.lontano(mat, [a, b, c, e], [[0, 1, 2, 3]], 1)
        scultura.lontano(mat, [a, b, c, e], [[3, 2, 1, 0]], 1)
    if colori[0] == BL:
        for k in range(12):
            t = 2 * math.pi * k / 12
            p = punto(0.5 + 0.26 * math.cos(t), 0.48 + 0.24 * math.sin(t))
            r = 0.035
            fx, fy, nx, ny = kit.frame[2], kit.frame[3], kit.frame[4], kit.frame[5]
            s = [(p[0] + fx * r * q * math.cos(h) + nx * 0.03, p[1] + fy * r * q * math.cos(h) + ny * 0.03, p[2] + r * q * math.sin(h)) for h, q in ((math.pi / 2 + math.pi * i / 5, 1.0 if i % 2 == 0 else 0.45) for i in range(10))]
            kit.add(OR, s, [list(range(10))])


# ---- navata, presbiterio, torretta ----------------------------------------------------------------------------------------------
def fascia_tetto(pl, z, muro):
    corsa(muro, pl, [(0.0, z - 0.42), (0.05, z - 0.38), (0.05, z - 0.30), (0.11, z - 0.22), (0.14, z - 0.20), (0.14, z - 0.13), (0.0, z - 0.10)], -0.2)


def navata():
    # fianco sinistro: tre campate con la finestra alta fra le lesene
    w, base = su_faccia((-XN, DN), (-XN, RIS + 0.05))
    t = lambda d: (d - (DN + RIS + 0.05) / 2)              # dalla sporgenza d alla coordinata lungo il muro
    fin = [t(d) for d in (-4.0, -8.5, -13.0)]
    solido(PN, rett(-w, w, FONDO - 0.02, ZN + 0.30), [(rett(c - 0.55, c + 0.55, 10.60, 12.75), None) for c in fin], -0.60, 0.0)
    for c in fin:
        anello(MO, rett(c - 0.545, c + 0.545, 10.605, 12.745), rett(c - 0.72, c + 0.72, 10.43, 12.92), [(0, -0.3), (0, 0.03), (0.8, 0.03), (0.85, 0.06), (1, 0.06), (1, -0.02)])
        box(VE, c - 0.56, c + 0.56, 10.58, 12.78, -0.42, -0.34)
        box(BU, c - 0.60, c + 0.60, 10.5, 12.8, -0.75, -0.55)
        for x in (-0.18, 0.18):
            box(FE, c + x - 0.015, c + x + 0.015, 10.6, 12.75, -0.35, -0.31)
        for z in (11.14, 11.68, 12.21):
            box(FE, c - 0.55, c + 0.55, z - 0.015, z + 0.015, -0.35, -0.31)
    for d in (-6.25, -10.75, -15.95):
        box(PN, t(d) - 0.35, t(d) + 0.35, FONDO, ZN - 0.35, -0.1, 0.10)
    kit.frame[:] = base
    corsa(PN, [(-XN, DN), (-XN, RIS)], [(0.14, FONDO), (0.14, 1.05), (0.0, 1.16)], -0.1)
    fascia_tetto([(-XN, DN), (-XN, RIS)], ZN, MO)
    fascia_tetto([(XN, RIS), (XN, DN)], ZN, MO)
    # resto della scatola: fianco destro (sopra il Municipio), testata e tetto
    box(PN, XN - 0.5, XN, FONDO, ZN + 0.30, DN, RIS + 0.05)
    box(PN, -XN, XN, 11.5, ZN + 0.30, DN, DN + 0.5)
    box(PN, -XN, XP0 + 0.1, FONDO, ZN, DN, DN + 0.5)
    box(PN, XP1 - 0.1, XN, FONDO, ZN, DN, DN + 0.5)
    box(TT, -XN + 0.3, XN - 0.3, ZN - 0.3, ZN, DN + 0.3, -0.6)
    corsa(SC, [(-XN, DN), (-XN, RIS)], [(0.0, ZN + 0.29), (0.04, ZN + 0.30), (0.04, ZN + 0.36), (-0.45, ZN + 0.40)], -0.45)
    corsa(SC, [(XN, RIS), (XN, DN), (-XN, DN)], [(0.0, ZN + 0.29), (0.04, ZN + 0.30), (0.04, ZN + 0.36), (-0.45, ZN + 0.40)], -0.45)
    # presbiterio, più stretto e più basso
    giro = [(XP1, DN + 0.02), (XP1, DP), (XP0, DP), (XP0, DN + 0.02)]
    lastra(PN, giro, FONDO, ZP)
    corsa(PN, giro, [(0.12, FONDO), (0.12, 1.05), (0.0, 1.16)], -0.1)
    fascia_tetto(giro, ZP + 0.15, MO)
    corsa(PN, giro, [(0.0, ZP - 0.05), (0.0, ZP + 0.30)], -0.30)
    corsa(SC, giro, [(0.0, ZP + 0.29), (0.04, ZP + 0.30), (0.04, ZP + 0.36), (-0.34, ZP + 0.39)], -0.34)
    lastra(TT, [(XP1 - 0.25, DN), (XP1 - 0.25, DP + 0.25), (XP0 + 0.25, DP + 0.25), (XP0 + 0.25, DN)], ZP - 0.1, ZP + 0.05)
    for p, q in (((XP1, DP), (XP0, DP)), ((XP0, DP), (XP0, DN))):          # una finestra dietro e una sul fianco
        w, base = su_faccia(p, q)
        box(VE, -0.50, 0.50, 9.6, 11.3, -0.03, 0.012)
        anello(MO, rett(-0.48, 0.48, 9.62, 11.28), rett(-0.66, 0.66, 9.44, 11.46), [(0, -0.02), (0, 0.04), (0.85, 0.04), (0.9, 0.065), (1, 0.065), (1, -0.02)])
        kit.frame[:] = base


def torretta():
    """campaniletto quadrato sul fianco destro del presbiterio: la forma viene dalle ombre nelle foto aeree."""
    z0, z1, z2 = ZP, 16.55, 18.0
    h = TH
    q = lambda a: [(TX + a, TD + a), (TX + a, TD - a), (TX - a, TD - a), (TX - a, TD + a), (TX + a, TD + a)]
    for a, b in zip(q(h), q(h)[1:]):
        w, base = su_faccia(a, b)
        foro = contorno_arco(0.0, 0.42, z0 + 1.35, 15.25, 12)
        solido(PN, rett(-w, w, z0 - 0.1, z1), [(foro, None)], -0.38, 0.0)
        anello(MO, contorno_arco(0.0, 0.415, z0 + 1.355, 15.25, 12), contorno_arco(0.0, 0.56, z0 + 1.21, 15.25, 12), [(0, -0.1), (0, 0.03), (1, 0.03), (1, -0.02)])
        for s in (-1, 1):
            box(MO, *X(s, 0.56, w + 0.01), 15.18, 15.28, -0.03, 0.045)
        lontana(BU, contorno_arco(0.0, 0.42, z0 + 1.35, 15.25, 5), 0, 0.01, False)
        kit.frame[:] = base
    giro = lambda a: [(TX, TD + a), (TX + a, TD + a), (TX + a, TD - a), (TX - a, TD - a), (TX - a, TD + a), (TX, TD + a)]
    corsa(MO, giro(h), [(0.0, z0 + 1.02), (0.05, z0 + 1.05), (0.05, z0 + 1.15), (0.0, z0 + 1.18)], -0.1)
    corsa(MO, giro(h), [(0.0, z1 - 0.42), (0.04, z1 - 0.38), (0.04, z1 - 0.28), (0.10, z1 - 0.20), (0.18, z1 - 0.12), (0.18, z1 - 0.04)], -0.3)
    corsa(SC, giro(h), [(0.18, z1 - 0.045), (0.22, z1), (0.22, z1 + 0.05), (-0.4, z1 + 0.12)], -0.4)
    box(PN, TX - h + 0.1, TX + h - 0.1, z1 - 0.3, z1 + 0.05, TD - h + 0.1, TD + h - 0.1)
    box(PN, TX - h + 0.1, TX + h - 0.1, z0 - 0.1, z0 + 0.6, TD - h + 0.1, TD + h - 0.1)
    # attico più stretto e cupolino
    a = 0.80
    box(PN, TX - a, TX + a, z1, z2, TD - a, TD + a)
    corsa(MO, giro(a), [(0.0, z2 - 0.18), (0.05, z2 - 0.13), (0.10, z2 - 0.06), (0.10, z2), (-0.2, z2 + 0.05)], -0.2)
    for sx in (-1, 1):
        for sd in (-1, 1):
            lathe(MO, TX + sx * 0.98, TD + sd * 0.98, z1 + 0.05, [(0.0, 0.15), (0.05, 0.15), (0.10, 0.08), (0.18, 0.12), (0.28, 0.13), (0.40, 0.07), (0.52, 0.02)], seg=8)
    lathe(PN, TX, TD, z2 + 0.02, [(0.0, 0.76), (0.16, 0.74), (0.34, 0.64), (0.50, 0.47), (0.62, 0.26), (0.68, 0.10)], seg=14)
    ball(MO, TX, z2 + 0.76, TD, 0.09, 8)
    tube(FE, (TX, z2 + 0.8, TD), (TX, z2 + 1.55, TD), 0.018, 0.014, 5)
    box(FE, TX - 0.20, TX + 0.20, z2 + 1.24, z2 + 1.27, TD - 0.012, TD + 0.012)
    lathe(FE, TX, TD, 14.55, [(0.0, 0.36), (0.05, 0.37), (0.15, 0.31), (0.36, 0.245), (0.62, 0.21), (0.74, 0.17), (0.80, 0.06)], seg=14)          # la campana
    box(LM, TX - h + 0.2, TX + h - 0.2, 15.36, 15.48, TD - 0.05, TD + 0.05)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def masse():
    def f():
        box(PF, -XI, XI, FONDO, ZT, -1.0, W)
        for s in (-1, 1):
            box(PF, *X(s, XI, XE), FONDO, ZT, RIS, 0.0)
            box(PF, *X(s, XI, XE + 0.2), FONDO, 1.15, RIS, 0.2)
            box(PF, *X(s, 2.02, XI), FONDO, 1.15, W, W + 0.2)
            box(PF, *X(s, 1.39, 1.90), FONDO, 5.8, W, 0.40)
        box(PF, -2.2, 2.2, 4.8, 5.8, W, 0.45)
        box(PF, -XE - 0.65, XE + 0.65, 14.6, ZT, -0.9, 0.65)
        box(PN, -XN, XN, FONDO, ZN + 0.3, DN, -0.9)
        box(PN, XP0, XP1, FONDO, ZP + 0.3, DP, DN)
        box(PN, TX - TH, TX + TH, ZP, 18.5, TD - TH, TD + TH)
        # Municipio, con l'androne aperto per un metro e mezzo
        a, b = AX - AR, AX + AR
        box(IN, XE, a, FONDO, 9.65, DM, W)
        box(IN, b, XM, FONDO, 9.65, DM, W)
        box(IN, a, b, AZ + 0.6, 9.65, DM, W)
        box(IN, a, b, FONDO, 3.4, DM, W - 1.5)
        box(LM, a, AX - 0.08, FONDO, AZ, W - 0.48, W - 0.42)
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
    D = sculture()
    facciata(D)
    municipio()
    navata()
    torretta()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join((PF, PB, PN, TT, VE, BU, IN, SC, ZO))
    ob["lod1_via"] = ",".join((ST, FE, GH, LT, OR, VB, BI, RO, BL, TA))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("sogliano_an_", 1660, {
        PF: ("conci", 256, 12, 5, 0.04, 0.95, 0.05), PB: ("conci", 256, 12, 5, 0.085, 0.94, 0.10), PN: ("conci", 256, 10, 5, 0.05, 0.93, 0.06), MO: rumore(0.045, 0.002), SC: rumore(0.15, 0.03), ST: rumore(0.06, 0.004), CO: rumore(0.09, 0.01),
        IN: rumore(0.03, 0.0), ZO: ("conci", 256, 6, 4, 0.06, 0.93, 0.07), TT: ("conci", 128, 5, 4, 0.05, 0.90, 0.05), LE: ("colature", 128, 0.30, (0.30, 0.17, 0.08)), LM: rumore(0.10, 0.0), VE: rumore(0.10, 0.0), FE: rumore(0.08, 0.0),
        BU: rumore(0.05, 0.0), LT: rumore(0.04, 0.0), TA: rumore(0.05, 0.0), VB: rumore(0.04, 0.0), BI: rumore(0.03, 0.0), RO: rumore(0.04, 0.0), BL: rumore(0.04, 0.0), OR: rumore(0.03, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
