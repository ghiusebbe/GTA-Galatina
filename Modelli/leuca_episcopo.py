"""
Villa Episcopo a Santa Maria di Leuca, detta "la Pagoda" (leuca_episcopo, 1881): blocco crema a due piani con davanti una torre a otto lati dal doppio
tetto cinese di tegole blu coi draghi sugli spigoli, i fregi ad anelli, il terrazzo curvo e due scale a tenaglia che scendono nel giardino rialzato.

    blender -b Modelli/leuca_episcopo.blend --python Modelli/leuca_episcopo.py [-- bozza]

x = verso destra di chi guarda la facciata (est), -y = verso di lui, z = 0 sulla strada davanti ai gradini; l'origine è l'asse della torre. Il giardino e la
base della casa stanno a G. L'ottagono non è regolare: i lati dritti sono lunghi il doppio di quelli in diagonale (cinque anelli contro tre).
Fonti, misure e cose stimate: Tools/sorgenti/leuca_episcopo/.
"""
import math
import os
import random
import sys

import bpy
import bmesh  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura
from scultura import nastro, solido

ID = "leuca_episcopo"
CR, BI, BL, BS, OC, DR, FE, LE, PE, VT, CA, GH, PI, MU, TE, VE, TR = ("epi_" + n for n in (
    "crema", "bianco", "blu", "bluscuro", "ocra", "draghi", "ferro", "legno", "persiane", "vetri", "canne", "cotto", "gradini", "muro", "terra", "foglie", "tronco"))
kit.COLORS.update({
    CR: (0.89, 0.815, 0.655), BI: (0.92, 0.885, 0.80), BL: (0.25, 0.37, 0.70), BS: (0.17, 0.26, 0.56), OC: (0.66, 0.52, 0.32), DR: (0.80, 0.74, 0.60),
    FE: (0.13, 0.13, 0.14), LE: (0.80, 0.76, 0.64), PE: (0.78, 0.73, 0.58), VT: (0.20, 0.25, 0.30), CA: (0.55, 0.38, 0.22), GH: (0.68, 0.45, 0.32), PI: (0.60, 0.54, 0.46),
    MU: (0.72, 0.62, 0.50), TE: (0.40, 0.31, 0.22), VE: (0.20, 0.30, 0.13), TR: (0.24, 0.19, 0.14)})
kit.TILE.update({CR: 3.0, BI: 2.4, BL: 1.6, BS: 1.6, OC: 1.0, DR: 1.0, FE: 1.0, LE: 1.0, PE: 0.7, VT: 1.0, CA: 1.0, GH: 2.4, PI: 2.0, MU: 3.0, TE: 2.0, VE: 1.0, TR: 1.0})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (GH, VE)

# ---- misure (metri dalla strada; da tre foto, dalla foto aerea e dalla Carta Tecnica) -----------------------------------------
G, F, ZT = 0.90, 4.86, 9.10                                          # giardino, terrazzo, tetto del blocco
W, H = 3.72, 2.09                                                    # torre: distanza dei lati dritti dall'asse, mezza lunghezza
T = math.tan(math.pi / 8)
XS, XD, YS, YD, YR = -8.20, 8.35, 1.43, 0.15, 14.95                  # blocco: fianchi, filo dell'ala sinistra e destra, retro (y del modello)
FUORI = dict(y=4.70, x1=5.60, r=2.70)                                # parapetto esterno delle scale: tratto dritto fino a x1, poi arco
DENTRO = dict(y=3.40, x1=4.90, r=1.55)                               # muro del terrazzo
SOL = None


def lato(nx, ny, cx=0.0, cy=0.0):
    kit.frame[:] = [cx, cy, -ny, nx, nx, ny]


def metti(mat, v, f, r):
    """facce girate verso r(centro della faccia)."""
    out = []
    for q in f:
        n = [0.0, 0.0, 0.0]
        for i in range(len(q)):
            a, b = v[q[i]], v[q[(i + 1) % len(q)]]
            for j, (p, s) in enumerate(((1, 2), (2, 0), (0, 1))):
                n[j] += (a[p] - b[p]) * (a[s] + b[s])
        d = r(tuple(sum(v[i][k] for i in q) / len(q) for k in range(3))) if callable(r) else r
        out.append(list(q) if sum(x * y for x, y in zip(n, d)) >= 0 else list(q)[::-1])
    kit.add(mat, v, out)


def urta(pianta, z0, z1, cima=None):
    """prisma o tronco solo per le collisioni; z0 e z1 possono essere elenchi di quote (piani inclinati)."""
    c, n = scultura._COLL, len(pianta)
    q = lambda z, i: z[i] if isinstance(z, (list, tuple)) else z
    o = len(c["v"])
    c["v"].extend([(*p, q(z0, i)) for i, p in enumerate(pianta)] + [(*p, q(z1, i)) for i, p in enumerate(cima or pianta)])
    c["f"].extend([[o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i] for i in range(n)] + [[o + i for i in range(n)][::-1], [o + n + i for i in range(n)]])


# ---- ottagono ---------------------------------------------------------------------------------------------------------------
def facce():
    """(numero, direzione, distanza dall'asse, mezza lunghezza) degli otto lati: 0 davanti, poi in senso antiorario."""
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4
        yield (i, a, W, H) if i % 2 == 0 else (i, a, (W + H) / math.sqrt(2), (W - H) / math.sqrt(2))


def pianta(e=0.0):
    """gli otto spigoli allargati di e, in senso antiorario."""
    p = []
    for _, a, d, h in facce():
        c, s, x = math.cos(a), math.sin(a), h + e * T
        p.append(((d + e) * c + x * -s, (d + e) * s + x * c))
    return p


def fascia(mat, prof, quali=range(8)):
    """modanatura attorno alla torre, tagliata a quartabuono: prof = [(sporgenza, z)], contorno chiuso."""
    for i, a, d, h in facce():
        if i not in quali:
            continue
        lato(math.cos(a), math.sin(a))
        v = [kit.P(s * (h + e * T), z, d + e) for s in (-1, 1) for e, z in prof]
        n = len(prof)
        kit.add(mat, v, [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))])


SOPRA = (3, 4, 5)                                                    # lati della torre che danno sul tetto del blocco


def torre():
    kit.slab(CR, pianta(), 4.86, 10.3)
    kit.slab(CR, pianta(-0.30), 0.0, 4.9)
    urta(pianta(0.05), -0.2, 10.4)
    for i, a, d, h in facce():
        lato(math.cos(a), math.sin(a))
        dietro = i in SOPRA
        zb = 5.0 if not dietro else ZT
        # lesene sugli spigoli, collarino, mensoline del capitello
        for s in (-1, 1):
            w = 0.30 if i % 2 == 0 else 0.13
            x0, x1 = sorted((s * (h + 0.03), s * (h - w)))
            kit.box(BI, x0, x1, zb, 10.05, d - 0.05, d + 0.05)
            q0, q1 = sorted((s * (h + 0.02), s * (h - w - 0.14)))
            kit.box(BL, q0, q1, 9.30, 9.42, d, d + 0.115)
            kit.wedge(BI, x0 + 0.03, x1 - 0.02, [(d, 8.62), (d + 0.06, 8.66), (d + 0.10, 9.02), (d + 0.10, 9.30), (d, 9.30)])
            kit.disc(BL, s * (h - w - 0.10), 9.27 if i % 2 == 0 else 9.22, 0.06, d, d + 0.055, 10)
        kit.wedge(BI, -h, h, [(d, 8.30), (d + 0.045, 8.30), (d + 0.045, 8.38), (d + 0.09, 8.41), (d + 0.09, 8.46), (d, 8.48)])
        # anelli blu in catena
        n, r = (5, 0.295) if i % 2 == 0 else (3, 0.275)
        largo = 1.36 if i % 2 == 0 else 0.66
        c = [-largo + 2 * largo * k / (n - 1) for k in range(n)]
        for x in c:
            scultura.arco(BL, x, 8.88, r, r, 0.095, d - 0.01, d + 0.065, 18, 2 * math.pi)
        for x, y in zip(c, c[1:]):
            kit.box(BL, x + r - 0.03, y - r + 0.03, 8.835, 8.925, d - 0.01, d + 0.055)
        b = h - (0.30 if i % 2 == 0 else 0.13) - 0.22
        kit.box(BL, -b, b, 9.24, 9.38, d - 0.01, d + 0.06)
        # riquadri incassati sotto la gronda, col trattino
        m = 4 if i % 2 == 0 else 2
        g = h - (0.30 if i % 2 == 0 else 0.13) - 0.06
        p = 2 * g / m
        solido(BI, [(-g, 9.44), (g, 9.44), (g, 9.86), (-g, 9.86)], [([(-g + p * (k + u), z) for u, z in ((0.12, 9.52), (0.88, 9.52), (0.88, 9.79), (0.12, 9.79))], d + 0.01) for k in range(m)], d - 0.02, d + 0.055)
        for k in range(m):
            x = -g + p * (k + 0.5)
            kit.box(CR, x - p * 0.375, x + p * 0.375, 9.522, 9.788, d, d + 0.016)
            kit.box(BI, x - 0.12, x + 0.12, 9.665, 9.70, d, d + 0.03)
            kit.box(BI, x - 0.12, x - 0.09, 9.62, 9.70, d, d + 0.03)
    gronda()
    tetto_alto()
    for i in range(8):
        drago(i)


def gronda():
    """il tetto grande: tre file di tegole sovrapposte che sporgono sempre più, la frangia di gocce blu, la falda fino al tetto piccolo."""
    fascia(BS, [(0.0, 9.86), (0.12, 9.86), (0.16, 10.02), (0.0, 10.10)])
    fascia(BS, [(0.0, 10.02), (0.24, 10.04), (0.26, 10.16), (0.0, 10.20)])
    fascia(BL, [(-0.2, 10.14), (0.30, 10.16), (0.32, 10.27), (-0.2, 10.32)])
    fascia(BL, [(-1.17, 10.60), (-1.17, 11.14), (0.38, 10.36), (0.38, 10.28), (-0.2, 10.26)])
    for i, a, d, h in facce():
        lato(math.cos(a), math.sin(a))
        n = 12 if i % 2 == 0 else 6
        p = 2 * h / n
        for k in range(n):                                           # gocce
            x = -h + p * (k + 0.5)
            kit.prism(BL, [(x - p * 0.36, 10.02), (x - p * 0.36, 9.90), (x - p * 0.20, 9.83), (x, 9.70), (x + p * 0.20, 9.83), (x + p * 0.36, 9.90), (x + p * 0.36, 10.02)], d + 0.10, d + 0.19)
        for fila, (e, z, r) in enumerate(((0.225, 10.10, 0.075), (0.29, 10.23, 0.08))):       # tegole di sotto: si vede solo la testa color ocra
            m = n + fila
            q = 2 * (h + e * T) / m
            for k in range(m):
                x = -(h + e * T) + q * (k + 0.5)
                kit.half_disc(OC, x, z - 0.045, r, d + e - 0.10, d + e + 0.055, 6)
        # coppi della falda: tubi mezzi tondi dal tetto piccolo alla gronda
        m = n + 1
        for k in range(m):
            u = -1 + 2 * (k + 0.5) / m
            x0, x1 = u * (h - 1.17 * T), u * (h + 0.38 * T)
            v = []
            for x, z, dd, r in ((x0, 11.12, d - 1.17, 0.075), (x1, 10.355, d + 0.41, 0.085)):
                v += [kit.P(x + r * math.cos(t), z + r * 1.1 * math.sin(t), dd) for t in (math.pi * j / 5 for j in range(6))]
            kit.add(BL, v, [[j, j + 1, 7 + j, 6 + j] for j in range(5)] + [list(range(6))[::-1], list(range(6, 12)), [5, 0, 6, 11]])
            kit.half_disc(OC, x1, 10.365, 0.062, d + 0.34, d + 0.422, 6)


def tetto_alto():
    """il tetto piccolo: tamburo a riquadri, orlo a conchiglie con le punte all'insù, falda bassa a spicchi, palla in cima."""
    e = -1.24
    p = pianta(e)
    kit.slab(BI, p, 10.9, 11.86)
    fascia(BI, [(e, 11.12), (e + 0.07, 11.12), (e + 0.07, 11.22), (e + 0.03, 11.27), (e, 11.27)])
    fascia(BI, [(e, 11.74), (e + 0.06, 11.76), (e + 0.10, 11.86), (e, 11.88)])
    urta(p, 10.4, 12.0)
    for i, a, d, h in facce():
        lato(math.cos(a), math.sin(a))
        d, h = d + e, h + e * T
        m = 3 if i % 2 == 0 else 1
        s = 2 * (h - 0.06) / m
        solido(BI, [(-h, 11.30), (h, 11.30), (h, 11.74), (-h, 11.74)], [([(-h + 0.06 + s * (k + u), z) for u, z in ((0.09, 11.37), (0.91, 11.37), (0.91, 11.67), (0.09, 11.67))], d + 0.005) for k in range(m)], d - 0.02, d + 0.035)
        for k in range(m):
            kit.box(CR, -h + 0.06 + s * (k + 0.095), -h + 0.06 + s * (k + 0.905), 11.373, 11.667, d - 0.01, d + 0.012)
        # orlo: sezione curva che si alza alle punte (conchiglie)
        n = 3 if i % 2 == 0 else 1
        g = 9 if i % 2 == 0 else 5
        righe = []
        for o, z in ((0.05, 11.86), (0.16, 11.82), (0.26, 11.89), (0.30, 12.00), (0.24, 12.04), (-0.5, 12.34), (-d + 0.25, 12.96)):
            r = []
            for j in range(n * g // (1 if n == 1 else 1) + 1):
                u = j / (n * g)
                w = abs(((u * n) % 1.0) - 0.5) * 2 if 0 < j < n * g else 1.0
                su = (w ** 5) * (0.17 if j in (0, n * g) else 0.12)
                x = (-1 + 2 * u) * max(0.0, h + o * T) if d + o > 0.3 else (-1 + 2 * u) * (0.25 * h / d)
                piu = 1.0 if o > 0.25 else 0.25 if o > -0.4 and z > 12.0 else 0.0
                r.append(kit.P(x, z + su * piu, d + o + su * 0.35 * piu))
            righe.append(r)
        m = len(righe[0])
        v = [q for r in righe for q in r]
        fc = [[y * m + j, y * m + j + 1, (y + 1) * m + j + 1, (y + 1) * m + j] for y in range(len(righe) - 1) for j in range(m - 1)]
        metti(BL2, v, fc, lambda c: (c[0], c[1], (c[2] - 11.95) * 8))
    lato(0, -1)
    kit.lathe(BL, 0, 0, 0, [(12.86, 0.34), (12.98, 0.30), (13.04, 0.12), (13.18, 0.10), (13.22, 0.17), (13.27, 0.10)], seg=12)
    kit.lathe(BL, 0, 0, 0, [(13.24 + 0.25 * (1 - math.cos(t)), 0.25 * math.sin(t)) for t in (math.pi * k / 8 for k in range(8))] + [(13.74, 0.01)], seg=14)


BL2 = "epi_tegole"
kit.COLORS[BL2], kit.TILE[BL2] = (0.26, 0.385, 0.72), 1.6
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (BL2,)


def tubo(mat, punti, raggi, seg=8, schiaccia=1.0):
    """budello che segue i punti (d, z) del piano x = 0, con raggio che cambia."""
    v, n = [], len(punti)
    for i, ((d, z), r) in enumerate(zip(punti, raggi)):
        (da, za), (db, zb) = punti[max(0, i - 1)], punti[min(n - 1, i + 1)]
        l = math.hypot(db - da, zb - za) or 1
        nd, nz = -(zb - za) / l, (db - da) / l
        v += [kit.P(r * schiaccia * math.cos(t), z + nz * r * math.sin(t), d + nd * r * math.sin(t)) for t in (2 * math.pi * k / seg for k in range(seg))]
    kit.add(mat, v, [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(n - 1) for k in range(seg)] + [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))])


def drago(i):
    """il drago di terracotta sullo spigolo della gronda: collo a esse col ricciolo, ala e coda arrotolata."""
    x, y = pianta(0.34)[i]
    l = math.hypot(x, y)
    lato(x / l, y / l, x, y)
    z = 10.42
    s = scultura.curva([(-0.42, z + 0.05), (-0.15, z + 0.03), (0.10, z + 0.04), (0.27, z + 0.14), (0.27, z + 0.29), (0.20, z + 0.41), (0.23, z + 0.54), (0.36, z + 0.58), (0.45, z + 0.50), (0.42, z + 0.41), (0.36, z + 0.42)], 3)
    s, n = [(0.8 * d, z + 0.8 * (q - z)) for d, q in s], len(s)
    tubo(DR, s, [0.038 + 0.042 * min(1, 4 * k / n) - 0.026 * max(0, (k / n - 0.55) / 0.45) for k in range(n)])
    coda = scultura.curva([(-0.35, z + 0.05), (-0.45, z + 0.13), (-0.43, z + 0.25), (-0.32, z + 0.27), (-0.28, z + 0.19), (-0.34, z + 0.17)], 2)
    coda = [(0.8 * d, z + 0.8 * (q - z)) for d, q in coda]
    tubo(DR, coda, [0.05 - 0.02 * k / len(coda) for k in range(len(coda))], 6)
    for q in (-1, 1):
        kit.prism(DR, [(0, 0)] * 0 or [(q * 0.02, z + 0.08), (q * 0.09, z + 0.10), (q * 0.11, z + 0.34), (q * 0.03, z + 0.30)], -0.26, 0.08)


# ---- blocco dietro ------------------------------------------------------------------------------------------------------------
def finestra(c, d, z0, z1, w=0.55, fasce=True):
    """persiane chiuse color crema con la mostra bianca."""
    if fasce:
        kit.box(BI, c - w - 0.62, c + w + 0.62, z1 - 0.55, z1 + 0.20, d - 0.02, d + 0.03)
    kit.box(BI, c - w - 0.12, c + w + 0.12, z0 - (0.0 if z0 < F + 0.1 else 0.14), z1 + 0.12, d - 0.02, d + 0.05)
    kit.box(VT, c - w, c + w, z0, z1, d, d + 0.053)
    for s in (-1, 1):
        a, b = sorted((c + s * 0.02, c + s * (w - 0.02)))
        kit.box(PE, a, b, z0 + 0.03, z1 - 0.03, d + 0.02, d + 0.085)
        for x0, x1, y0, y1 in ((a, a + 0.06, z0 + 0.03, z1 - 0.03), (b - 0.06, b, z0 + 0.03, z1 - 0.03), (a, b, z0 + 0.03, z0 + 0.12), (a, b, z1 - 0.12, z1 - 0.03), (a, b, (z0 + z1) / 2 - 0.04, (z0 + z1) / 2 + 0.04)):
            kit.box(LE, x0, x1, y0, y1, d + 0.03, d + 0.10)
    if z0 > F + 0.1 or z0 < G + 1.2 and z0 > G + 0.3:
        kit.box(BI, c - w - 0.18, c + w + 0.18, z0 - 0.14, z0 - 0.04, d, d + 0.13)


def blocco():
    p = [(XS, YS), (0.0, YS), (0.0, YD), (XD, YD), (XD, YR), (XS, YR)]
    for x0, x1, y in ((XS, 0.0, YS), (0.0, XD, YD)):
        kit.slab(CR, [(x0, y), (x1, y), (x1, YR), (x0, YR)], -0.3, ZT - 0.10)
    orlo = lambda e: [(XS - e, YS - e), (0.0 - e, YS - e), (0.0 - e, YD - e), (XD + e, YD - e), (XD + e, YR + e), (XS - e, YR + e)]
    for (a, b), (c, d) in zip(zip(orlo(0.05), orlo(0.05)[1:] + orlo(0.05)[:1]), zip(orlo(-0.25), orlo(-0.25)[1:] + orlo(-0.25)[:1])):
        v = [(*a, ZT - 0.13), (*b, ZT - 0.13), (*d, ZT - 0.13), (*c, ZT - 0.13), (*a, ZT + 0.03), (*b, ZT + 0.03), (*d, ZT + 0.03), (*c, ZT + 0.03)]
        kit.add(BL, v, [[0, 1, 5, 4], [2, 3, 7, 6], [4, 5, 6, 7], [3, 2, 1, 0], [1, 2, 6, 5], [3, 0, 4, 7]])
    urta(p, -0.3, ZT + 0.03)
    # torrino e cappe sul tetto (foto aerea)
    lato(0, -1)
    kit.box(BI, 2.6, 4.3, ZT - 0.2, ZT + 0.35, -12.4, -10.5)
    kit.box(VT, 2.7, 4.2, ZT + 0.35, ZT + 0.42, -12.3, -10.6)
    for x, d in ((2.3, -8.6), (-5.6, -4.8), (-6.2, -13.0)):
        kit.box(BI, x - 0.22, x + 0.22, ZT - 0.2, ZT + 0.75, d - 0.22, d + 0.22)
        kit.box(CR, x - 0.30, x + 0.30, ZT + 0.75, ZT + 0.83, d - 0.30, d + 0.30)
    # spigoli bianchi e porte sul terrazzo
    kit.box(BI, XS - 0.02, XS + 0.30, G, ZT - 0.13, -YS - 0.3, -YS + 0.03)
    kit.box(BI, XD - 0.30, XD + 0.02, G, ZT - 0.13, -YD - 0.3, -YD + 0.03)
    finestra(-5.95, -YS, F + 0.02, 6.95)
    finestra(5.95, -YD, F + 0.02, 7.05)
    lanterna(4.75, 6.75, -YD)
    # fianchi e retro: finestre semplici (nessuna foto: stimate)
    for nx, c0, d in ((-1, (YS + YR) / 2, -XS), (1, (YD + YR) / 2, XD)):
        lato(nx, 0, 0, 0)
        for k in range(4):
            x = -nx * (c0 + (k - 1.5) * 3.3) * -1
            finestra(x, d, 6.0, 7.55, 0.50, False)
            if nx > 0 and k == 2:
                finestra(x, d, 0.05, 2.35, 0.55, False)
            else:
                finestra(x, d, 1.95, 3.35, 0.50, False)
    lato(0, 1)
    for x in (-6.0, -2.0, 2.0, 6.0):
        finestra(x, YR, 6.0, 7.55, 0.50, False)
        finestra(x, YR, 0.05 if x == -2.0 else 1.95, 2.35 if x == -2.0 else 3.35, 0.55, False)
    for nx, ny, d, w0, w1 in ((-1, 0, -XS, -YR, -YS), (1, 0, XD, YD, YR), (0, 1, YR, -XD, -XS)):      # fascia bianca fra i piani
        lato(nx, ny)
        kit.box(BI, w0, w1, F - 0.30, F - 0.12, d - 0.05, d + 0.04)


def lanterna(x, z, d):
    kit.box(FE, x - 0.02, x + 0.02, z + 0.20, z + 0.24, d, d + 0.24)
    kit.lathe(FE, x, d + 0.20, z - 0.28, [(0.0, 0.05), (0.03, 0.09), (0.05, 0.09)], seg=6)
    kit.lathe(LE, x, d + 0.20, z - 0.23, [(0.0, 0.075), (0.28, 0.115)], seg=6)
    kit.lathe(FE, x, d + 0.20, z + 0.05, [(0.0, 0.15), (0.12, 0.04), (0.18, 0.015)], seg=6)


# ---- terrazzo e scale a tenaglia -------------------------------------------------------------------------------------------------
def corsia(m, s, fine, inizio=1.35, n=9):
    """linea in pianta di un muro curvo (y del modello): tratto dritto, quarto di giro, tratto lungo il fianco fino a y = -fine. s = lato."""
    y, x1, r = m["y"], m["x1"], m["r"]
    p = [(inizio + (x1 - inizio) * i / 8, -y) for i in range(9)]
    p += [(x1 + r * math.sin(math.pi / 2 * i / n), -(y - r) - r * math.cos(math.pi / 2 * i / n)) for i in range(1, n + 1)]
    p += [(x1 + r, -(y - r) + ((y - r) - fine) * i / 3) for i in range(1, 4)]
    return [(s * a, b) for a, b in p]


def lungo(p):
    q = [0.0]
    for a, b in zip(p, p[1:]):
        q.append(q[-1] + math.dist(a, b))
    return q


def scosta(p, e, s):
    """linea spostata di e verso fuori (dal lato opposto alla casa)."""
    out = []
    for i in range(len(p)):
        a, b = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]
        l = math.dist(a, b)
        out.append((p[i][0] + e * s * (b[1] - a[1]) / l, p[i][1] - e * s * (b[0] - a[0]) / l))
    return out


def muro(p, s, base, cima, fascia_, spesso=0.18, coste=True):
    """muro intonacato che segue p, col parapetto bianco a coste e la copertina blu; cima e fascia_ = quote punto per punto."""
    n = len(p)
    d = scosta(p, -spesso, s)
    b0, b1 = scosta(p, 0.035, s), scosta(d, -0.02, s)
    c0, c1 = scosta(p, 0.09, s), scosta(d, -0.07, s)

    def striscia(mat, sez):
        m = len(sez)
        v = [(*sez[k][0][i], sez[k][1][i]) for i in range(n) for k in range(m)]
        kit.add(mat, v, [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)] + [list(range(m)), list(range((n - 1) * m, n * m))[::-1]])
    piu = lambda z, q: [a + q for a in z]
    striscia(CR, [(p, [base] * n), (p, piu(fascia_, 0.02)), (d, piu(fascia_, 0.02)), (d, [base] * n)])
    striscia(BI, [(b0, fascia_), (b0, piu(cima, -0.09)), (b1, piu(cima, -0.09)), (b1, fascia_)])
    striscia(BI, [(scosta(p, 0.065, s), piu(fascia_, -0.03)), (scosta(p, 0.075, s), piu(fascia_, 0.03)), (p, piu(fascia_, 0.06)), (p, piu(fascia_, -0.03))])
    striscia(BL, [(c0, piu(cima, -0.10)), (c0, cima), (c1, cima), (c1, piu(cima, -0.10))])
    if coste:
        q = lungo(p)
        m = int(q[-1] / 0.34)
        for k in range(m):
            t = (k + 0.5) * q[-1] / m
            i = next(j for j in range(n - 1) if q[j + 1] >= t)
            u = (t - q[i]) / (q[i + 1] - q[i])
            a, b = b0[i], b0[i + 1]
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            zf, zc = fascia_[i] + (fascia_[i + 1] - fascia_[i]) * u, cima[i] + (cima[i + 1] - cima[i]) * u
            l = math.dist(a, b)
            lato(s * (b[1] - a[1]) / l, -s * (b[0] - a[0]) / l, x, y)
            kit.box(BI, -0.028, 0.028, zf + 0.09, zc - 0.13, -0.02, 0.022)
    for i in range(n - 1):
        urta([p[i], p[i + 1], d[i + 1], d[i]] if s > 0 else [d[i], d[i + 1], p[i + 1], p[i]], base - 0.2, [cima[i], cima[i + 1], cima[i + 1], cima[i]] if s > 0 else [cima[i], cima[i + 1], cima[i + 1], cima[i]])


def scala(s):
    fuori, dentro = corsia(FUORI, s, -YS + 0.02 if s < 0 else -YD + 0.02), corsia(DENTRO, s, 0.35 if s < 0 else 1.25, 1.95)          # in fondo si passa sul terrazzo
    q = lungo(fuori)
    arrivo = q[17]                                                   # in fondo alla curva si è al piano del terrazzo
    alt = lambda t: G + 0.03 + (F - G - 0.03) * min(1.0, max(0.0, t / arrivo)) ** 0.97
    cima = [min(alt(t) + 0.74, 5.52) if t < arrivo else 5.52 for t in q]
    muro(fuori, s, 0.0, cima, [c - 0.70 for c in cima])
    qd = lungo(dentro)
    # il parapetto del terrazzo è piano e sale a esse accanto alla torre
    esse = lambda x: 5.96 if x < 2.2 else 5.50 + 0.46 * (0.5 + 0.5 * math.cos(math.pi * (x - 2.2) / 0.75)) if x < 2.95 else 5.50
    fitti = []
    for a, b in zip(dentro, dentro[1:]):
        m = 4 if abs(a[0]) < 3.2 else 1
        fitti += [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for k in range(m)]
    fitti.append(dentro[-1])
    muro(fitti, s, 0.0, [esse(abs(x)) if y < -3 else 5.50 - 0.05 * min(1, abs(x) - 4.9) for x, y in fitti], [F + 0.03] * len(fitti))
    # gradini: ogni pedata va dal muro del terrazzo a quello di fuori
    interno = corsia(DENTRO, s, 0.35)
    qi = lungo(interno)

    def punto(p, qq, t):
        t = min(max(t, 0.0), qq[-1])
        i = next(j for j in range(len(p) - 1) if qq[j + 1] >= t - 1e-9)
        u = (t - qq[i]) / (qq[i + 1] - qq[i])
        return (p[i][0] + (p[i + 1][0] - p[i][0]) * u, p[i][1] + (p[i + 1][1] - p[i][1]) * u)

    def coppia(t):
        """stessa posizione sui due muri: tratto dritto con tratto dritto, curva con curva."""
        k = t / q[8] * qi[8] if t < q[8] else qi[8] + (t - q[8]) / (arrivo - q[8]) * (qi[17] - qi[8])
        return punto(interno, qi, k), punto(fuori, q, t)
    n = 23
    for i in range(n):
        t0, t1, z = arrivo * i / n, arrivo * (i + 1) / n, G + (F - G) * (i + 1) / n
        (a, b), (c, d) = coppia(t0), coppia(t1)
        metti(PI, [(*a, z), (*b, z), (*d, z), (*c, z), (*a, z - 0.20), (*b, z - 0.20)], [[0, 1, 2, 3]], (0, 0, 1))
        metti(PI, [(*a, z), (*b, z), (*a, z - 0.20), (*b, z - 0.20)], [[0, 1, 3, 2]], (a[0] - c[0], a[1] - c[1], 0))
    for i in range(12):                                              # collisioni: rampa liscia
        t0, t1 = arrivo * i / 12, arrivo * (i + 1) / 12
        (a, b), (c, d) = coppia(t0), coppia(t1)
        z0, z1 = G + (F - G) * i / 12, G + (F - G) * (i + 1) / 12
        urta([a, b, d, c] if s > 0 else [c, d, b, a], G - 0.6, [z0, z0, z1, z1] if s > 0 else [z1, z1, z0, z0])
    # piano del terrazzo
    fondo = YS if s < 0 else YD
    pav = [p for p in dentro] + [(fuori[-1][0], dentro[-1][1]), (fuori[-1][0], fondo + 0.05), (0.0, fondo + 0.05), (0.0, -3.4)]
    pav[-4:-4] = []
    pav = pav if s > 0 else pav[::-1]
    k = len(pav)
    metti(GH, [(*p, F) for p in pav], [list(t) for t in _triangoli(pav)], (0, 0, 1))
    urta(pav, F - 0.4, F)
    sc = [coppia(arrivo)[0], coppia(arrivo)[1], fuori[-1], dentro[-1]]         # pianerottolo in cima alla scala
    metti(GH, [(*p, F) for p in sc], [[0, 1, 2, 3]], (0, 0, 1))
    urta(sc if s > 0 else sc[::-1], F - 0.4, F)
    _ = k, qd
    # pergola di travi scure e canne
    lato(0, -1)
    zp, dv = 7.80, 2.15
    x0, x1 = sorted((s * 3.75, s * 8.6))
    kit.box(FE, x0, x1, zp - 0.06, zp + 0.06, dv - 0.05, dv + 0.05)
    for x, d, z0 in ((8.18, 1.95, 5.5), (6.36, 1.90, 5.4)):
        kit.box(FE, s * x - 0.045, s * x + 0.045, z0 - 0.1, zp, dv - 0.05, dv + 0.05)
    fd = -YS if s < 0 else -YD
    for i in range(5):
        x = s * (4.1 + 1.05 * i)
        kit.wedge(FE, x - 0.04, x + 0.04, [(fd, zp - 0.28), (dv + 0.45, zp + 0.08), (dv + 0.45, zp + 0.18), (fd, zp - 0.18)])
    a, b = sorted((s * 3.85, s * 8.45))
    kit.wedge(CA, a, b, [(fd, zp - 0.175), (dv + 0.40, zp + 0.185), (dv + 0.40, zp + 0.215), (fd, zp - 0.145)])


def _triangoli(p):
    from mathutils.geometry import tessellate_polygon
    return tessellate_polygon([[(x, y, 0) for x, y in p]])


def balcone():
    """davanti alla torre: portafinestra, balcone di ferro blu su mensole a scaletta, porta del pianterreno, due lampade."""
    lato(0, -1)
    d = W
    kit.box(CR, -2.02, 2.02, 0.0, 4.9, d - 0.6, d - 0.12)
    for s in (-1, 1):                                                # piede delle lesene: triangolo blu
        kit.box(BI, s * 1.93 - 0.17, s * 1.93 + 0.17, 4.92, 6.0, d - 0.1, d + 0.06)
        kit.prism(BL, [(s * 1.93 - 0.14, 4.93), (s * 1.93, 4.68), (s * 1.93 + 0.14, 4.93)], d - 0.15, d + 0.05)
    kit.box(BI, -1.66, 1.66, 4.95, 5.07, d - 0.1, d + 0.80)
    kit.box(BI, -1.60, 1.60, 4.88, 4.95, d - 0.1, d + 0.72)
    for x in (-1.25, 1.25):
        for k in range(4):
            kit.box(CR, x - 0.24 + 0.05 * k, x + 0.24 - 0.05 * k, 4.88 - 0.13 * (k + 1), 4.88 - 0.13 * k, d - 0.2, d + 0.62 - 0.17 * k)
    # ringhiera a ovali intrecciati
    z0, z1, dr = 5.13, 6.03, d + 0.74
    lati = [((-1.60, dr), (1.60, dr)), ((-1.60, d), (-1.60, dr)), ((1.60, d), (1.60, dr))]
    for (xa, da), (xb, db) in lati:
        l = math.hypot(xb - xa, db - da)
        for z, r in ((z1, 0.022), (z1 - 0.10, 0.010), (z0, 0.014)):
            kit.tube(BS, (xa, z, da), (xb, z, db), r, seg=5)
        n = round(l / 0.16)
        for i in range(n):
            u = (i + 0.5) / n
            for v in (-1, 1):                                        # due fili a fuso per ogni maglia
                pts = [(z0 + (z1 - 0.10 - z0) * k / 6, v * 0.11 * math.sin(math.pi * k / 6)) for k in range(7)]
                P = [(xa + (xb - xa) * (u + w / l), z, da + (db - da) * (u + w / l)) for z, w in pts]
                scultura.cordone(BS, P, 0.0075, 0, seg=3)
    for x, dd in ((-1.6, dr), (1.6, dr)):
        kit.tube(BS, (x, 5.07, dd), (x, 6.10, dd), 0.020, seg=6)
    kit.box(FE, -1.6, 1.6, 0.0, 0.01, 0.0, 0.01)
    # portafinestra con i graticci blu ai lati
    kit.box(BI, -1.42, 1.42, 5.07, 8.05, d - 0.05, d + 0.03)
    kit.box(VT, -0.95, 0.95, 5.10, 7.95, d, d + 0.045)
    for x in (-0.95, -0.02, 0.91):
        kit.box(BI, x, x + 0.06, 5.10, 7.95, d, d + 0.075)
    for z in (5.10, 5.85, 6.60, 7.25, 7.89):
        kit.box(BI, -0.95, 0.95, z, z + 0.06, d, d + 0.07)
    for s in (-1, 1):
        a, b = sorted((s * 0.99, s * 1.38))
        for x in (a, b - 0.03):
            kit.box(BS, x, x + 0.03, 5.10, 7.95, d, d + 0.06)
        for k in range(12):
            z = 5.12 + 0.236 * k
            nastro(BS, [(a + 0.02, z), (b - 0.02, z + 0.23)], 0.022, d + 0.02, d + 0.052)
            nastro(BS, [(b - 0.02, z), (a + 0.02, z + 0.23)], 0.022, d + 0.02, d + 0.047)
    # porta del pianterreno
    e = d - 0.12
    kit.box(BI, -0.72, 0.72, G, 3.30, e - 0.05, e + 0.05)
    kit.box(LE, -0.58, 0.58, G + 0.02, 3.14, e, e + 0.07)
    for s in (-1, 1):
        for a, b in ((1.05, 1.75), (1.88, 3.0)):
            x0, x1 = sorted((s * 0.09, s * 0.50))
            kit.box(PE, x0, x1, a, b, e, e + 0.095)
    for x in (-1.60, 1.60):
        lanterna(x, 3.0, e)


# ---- giardino rialzato -------------------------------------------------------------------------------------------------------------
MURO = [(1.55, 12.55), (3.2, 12.60), (5.0, 12.15), (6.8, 11.10), (8.4, 9.55), (9.5, 7.6), (10.0, 5.4), (10.05, 3.2), (9.6, 1.6), (8.36, 0.9)]


def giardino(rng):
    """ripiano davanti alla casa con il muro di pietra a secco, sei gradoni, l'aiuola delle cicadi."""
    lato(0, -1)
    p = scultura.curva(MURO, 3)
    giro = [(x, -d) for x, d in p[::-1]] + [(-x, -d) for x, d in p]               # da destra a sinistra passando davanti: orario
    giro = giro[::-1]
    # orlo irregolare di sassi
    metti(GH, [(x, y, G) for x, y in giro], [list(t) for t in _triangoli(giro)], (0, 0, 1))
    urta(giro, -0.3, G)
    for s in (-1, 1):
        m = scultura.curva(MURO, 5)
        righe = []
        for i, (x, d) in enumerate(m):
            a, b = m[max(0, i - 1)], m[min(len(m) - 1, i + 1)]
            l = math.dist(a, b)
            nx, nd = (b[1] - a[1]) / l * -1, (b[0] - a[0]) / l
            j = lambda k: rng.uniform(-k, k)
            r = []
            for o, z in ((0.10, -0.3), (0.06, 0.35), (0.02, 0.80), (0.0, G + 0.10), (-0.18, G + 0.20), (-0.40, G + 0.13), (-0.46, G - 0.05)):
                r.append((s * (x + nx * (o + j(0.035))), -(d + nd * (o + j(0.035))), z + (j(0.07) if z > 0.5 and z != G - 0.05 else 0)))
            righe.append(r)
        k = len(righe[0])
        v = [q for r in righe for q in r]
        kit.add(MU, v, [[i * k + a, i * k + a + 1, (i + 1) * k + a + 1, (i + 1) * k + a] for i in range(len(righe) - 1) for a in range(k - 1)] + [list(range(k)), list(range((len(righe) - 1) * k, len(righe) * k))[::-1]])
        for i in range(0, len(m) - 1, 2):
            (xa, da), (xb, db) = m[i], m[min(i + 2, len(m) - 1)]
            l = math.dist((xa, da), (xb, db))
            nx, nd = -(db - da) / l * 0.42, (xb - xa) / l * 0.42
            q = [(s * xa, -da), (s * xb, -db), (s * (xb - nx), -(db - nd)), (s * (xa - nx), -(da - nd))]
            urta(q if s > 0 else q[::-1], -0.3, G + 0.16)
        # muretto a vela col pinnacolo
        pts = [(5.4, 8.1), (6.2, 8.35), (7.0, 8.45), (7.9, 8.4), (8.75, 8.2)]
        z = [1.62, 1.50, 1.58, 1.86, 2.42]
        v = []
        for (x, d), zz in zip(pts, z):
            v += [(s * x, -d - 0.12, G - 0.1), (s * x, -d - 0.12, zz), (s * x, -d + 0.12, zz), (s * x, -d + 0.12, G - 0.1)]
        kit.add(BI, v, [[4 * i + a, 4 * i + (a + 1) % 4, 4 * i + 4 + (a + 1) % 4, 4 * i + 4 + a] for i in range(4) for a in range(4)] + [[0, 1, 2, 3], [19, 18, 17, 16]])
        kit.box(BI, s * 8.75 - 0.18, s * 8.75 + 0.18, G - 0.1, 2.45, 8.02, 8.38)
        kit.lathe(BI, s * 8.75, 8.2, 2.45, [(0.0, 0.27), (0.06, 0.27), (0.10, 0.20), (0.24, 0.06), (0.34, 0.01)], seg=4)
        for ((xa, da), za), ((xb, db), zb) in zip(zip(pts, z), zip(pts[1:], z[1:])):
            urta([(s * u, -d) for u, d in ((xa, da - 0.12), (xb, db - 0.12), (xb, db + 0.12), (xa, da + 0.12))][::-s], G - 0.1, (za + zb) / 2)
        urta([(s * u, -d) for u, d in ((8.57, 8.02), (8.93, 8.02), (8.93, 8.38), (8.57, 8.38))][::-s], G - 0.1, 2.5)
    # gradoni davanti
    for i in range(6):
        w = (1.42, 1.48, 1.58, 1.85, 1.95, 2.45)[i]
        z, a, b = G - 0.15 * i, 12.45 + 0.33 * i, 12.45 + 0.33 * (i + 1)
        kit.box(PI, -w, w, -0.3, z - 0.0, a - 0.6 if i else 12.0, b)
    rampa = [(-1.6, -14.45), (1.6, -14.45), (1.6, -12.4), (-1.6, -12.4)]
    urta(rampa, -0.3, [-0.02, -0.02, G, G])
    # aiuola tonda con le cicadi
    c = (0.0, 9.3)
    kit.lathe(TE, c[0], c[1], 0.0, [(G - 0.1, 1.55), (G + 0.12, 1.50), (G + 0.20, 0.9), (G + 0.24, 0.05)], seg=18)
    for k in range(26):
        a = 2 * math.pi * k / 26 + rng.uniform(-0.05, 0.05)
        r = rng.uniform(0.10, 0.17)
        kit.lathe(MU, c[0] + 1.55 * math.cos(a), c[1] + 1.55 * math.sin(a), G - 0.05, [(0.0, r), (r * 0.9, r * 0.95), (r * 1.6, r * 0.45)], seg=6)
    for x, d, z, n, l, q in ((0.0, 0.0, 5.75, 48, 1.55, 0.21), (0.05, 0.0, 4.35, 30, 1.25, 0.21), (0.30, 0.15, 3.35, 42, 1.50, 0.19), (-0.32, 0.1, 2.35, 38, 1.45, 0.19), (0.1, 0.40, 1.45, 40, 1.45, 0.17)):
        cicade(c[0] + x, c[1] + d, z, n, l, q, rng)
    urta([(0.35 * math.cos(math.pi * i / 3), -c[1] + 0.35 * math.sin(math.pi * i / 3)) for i in range(6)], G, 5.0)
    # vasi accanto ai gradoni
    for x in (-1.95, 1.95):
        kit.lathe(BI, x, 11.6, G, [(0.0, 0.17), (0.10, 0.20), (0.42, 0.32), (0.48, 0.37), (0.54, 0.37), (0.54, 0.30), (0.46, 0.28)], seg=12)
        urta([(x + 0.33 * u, -11.6 + 0.33 * w) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))], G, G + 0.54)


def cicade(x, d, z, n, lung, tr, rng):
    """palma nana (Cycas): fusto e corona di foglie a pettine che si piegano in fuori."""
    kit.lathe(TR, x, d, 0.0, [(G, tr * 1.25), (G + (z - G) * 0.5, tr * 0.95), (z, tr * 1.05), (z + 0.12, tr * 0.5)], seg=8)
    for k in range(n):
        a = 2.399 * k + rng.uniform(-0.1, 0.1)
        su = 1.15 - 1.45 * (k + 0.5) / n                             # le interne puntano in alto, le esterne ricadono
        l = lung * rng.uniform(0.85, 1.05)
        ca, sa = math.cos(a), math.sin(a)
        r0, z0, pt = 0.0, z + 0.05, []
        ang = su
        for i in range(6):
            pt.append((r0, z0))
            r0 += l / 5 * math.cos(ang)
            z0 += l / 5 * math.sin(ang)
            ang -= 0.26
        w = [0.02, 0.085, 0.115, 0.11, 0.08, 0.01]
        v = []
        for (r, zz), ww in zip(pt, w):
            for q, giu in ((-1, -0.35), (0, 0.0), (1, -0.35)):
                v.append(kit.P(x + r * ca - q * ww * sa, zz + giu * ww, d + r * sa + q * ww * ca))
        f = [[3 * i + j, 3 * i + j + 1, 3 * i + 4 + j, 3 * i + 3 + j] for i in range(5) for j in (0, 1)]
        metti(VE, v, f, (0, 0, 1))
        metti(VE, [(p[0], p[1], p[2] - 0.012) for p in v], f, (0, 0, -1))


def main():
    global SOL
    bozza = "bozza" in sys.argv
    kit.start()
    SOL = scultura.collisioni_inizio()
    SOL(False)
    rng = random.Random(1881)
    torre()
    blocco()
    for s in (-1, 1):
        scala(s)
    balcone()
    giardino(rng)
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        occhi = [(x, y, F + 1.6) for x, y in ((-5, -1.8), (5, -1.8), (-7.3, -1.2), (7.3, -1.2))] + [(x, -6.0, G + 1.6) for x in (-5, 0, 5)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((CR, GH, BL2, MU))
    ob["lod1_via"] = ",".join((LE, OC, DR))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.002, l=128: ("rumore", l, v, p)
    img = scultura.pietre_texture("leuca_epi_", 1881, {
        CR: r(0.03, 0.001, 256), BI: r(0.05), BL: r(0.08), BS: r(0.10), BL2: r(0.08), OC: r(0.10), DR: r(0.12, 0.03), FE: r(0.08, 0.0), LE: r(0.05, 0.0), PE: ("conci", 128, 10, 1, 0.02, 0.62, 0.02, 0.04, False),
        VT: r(0.10, 0.0), CA: ("colature", 128, 0.45, (0.30, 0.19, 0.10)), GH: ("conci", 256, 8, 8, 0.08, 0.80, 0.10), PI: r(0.16, 0.05), MU: r(0.11, 0.10, 256),
        TE: r(0.16, 0.05), VE: r(0.20, 0.03), TR: ("squame", 128, 8, 8)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
