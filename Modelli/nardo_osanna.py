"""
Tempietto dell'Osanna, Nardò (nardo_osanna): otto colonne attorno a una centrale, archi a quattro lobi con l'oculo, volute, iscrizione del 1603,
cupola a squame con otto guglie e la lanterna; attorno cinque gradoni a ottagono, l'isola col cordolo, la ringhiera, i cespugli e la passerella.

    blender -b Modelli/nardo_osanna.blend --python Modelli/nardo_osanna.py [-- bozza]

x = est, y = nord, z = 0 sulla strada; l'origine è il centro del tempietto. Le quote si scrivono dal piano delle colonne (come nelle misure) e
ALZA le porta sopra la strada. Ogni faccia e ogni spigolo ha il suo piano: x di lato (verso destra per chi guarda), d = distanza dall'asse.
Fonti, misure e cose stimate: Tools/sorgenti/nardo_osanna/.
"""
import math
import os
import random
import sys

import bpy
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import scultura

ID = "nardo_osanna"
PI, RI, SC, CU, SQ, GR, LE, IN, CO, GH, TE, FE, LG, VE, ER = ("osa_" + n for n in (
    "pietra", "rilievi", "scuro", "cupola", "squame", "gradoni", "lettere", "interno", "cordolo", "ghiaia", "terra", "ferro", "legno", "foglie", "secco"))
kit.COLORS.update({
    PI: (0.83, 0.74, 0.58), RI: (0.86, 0.78, 0.62), SC: (0.45, 0.41, 0.35), CU: (0.47, 0.43, 0.37), SQ: (0.56, 0.52, 0.45), GR: (0.60, 0.55, 0.45),
    LE: (0.36, 0.28, 0.19), IN: (0.74, 0.61, 0.39), CO: (0.62, 0.58, 0.50), GH: (0.66, 0.60, 0.49), TE: (0.41, 0.33, 0.24), FE: (0.17, 0.17, 0.18),
    LG: (0.52, 0.42, 0.33), VE: (0.23, 0.29, 0.15), ER: (0.55, 0.52, 0.30)})
kit.TILE.update({PI: 2.4, RI: 1.6, SC: 1.6, CU: 1.6, SQ: 1.0, GR: 2.2, LE: 1.0, IN: 2.4, CO: 2.0, GH: 3.0, TE: 2.0, FE: 1.0, LG: 1.4, VE: 1.0, ER: 1.0})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (LE, CU, SQ, GR, IN, GH, TE, VE, ER)           # fogli aperti: il verso lo decide la ricetta

# ---- misure (metri, dal piano delle colonne) -----------------------------------------------------------------------------
ALZA = 1.62                                                         # piano delle colonne sopra la strada
FI0 = math.radians(-160.7)                                          # direzione dello spigolo 0 (da est, antiorario)
T = math.tan(math.pi / 8)
RC = 1.98                                                           # raggio del giro delle colonne (assi)
MF, MD = 2.03, 1.68                                                 # muro sopra gli archi: distanza dall'asse, fuori e dentro
ZA, ZP, ZM = 3.51, 4.42, 5.32                                       # cima degli abachi, dei pannelli traforati, del muro
GRADI = [(3.26, 0.0), (3.85, -0.36), (4.44, -0.65), (5.01, -0.94), (5.60, -1.30)]      # raggio agli spigoli e quota
PIEDE = -1.56
COSTA = [(1.93, 5.66), (1.92, 5.90), (1.86, 6.27), (1.73, 6.63), (1.53, 6.95), (1.28, 7.22), (0.99, 7.42), (0.71, 7.54), (0.42, 7.63)]   # cupola, sugli spigoli
ISOLA = (-0.32, 0.58)                                               # centro dell'isola rispetto al tempietto
TESTO = {                                                           # spigolo o faccia -> scritta (le facce stanno prima del loro spigolo)
    "v0": "HO", "f1": "SANNA AD DEI", "v1": "CV", "f2": "LTVM A FVNDA", "v2": "ME", "f3": "NTIS AERE", "v3": "PV", "f4": "BLICO ERIGEN", "v4": "CV",
    "f5": "VERVNT : I", "v5": "OC", "f6": "TAVIVS :", "v6": "TH", "f7": "EOTINVS ET LV", "v7": "P.", "f0": "ANT DIMITRI HOC"}

_P = kit.P
kit.P = lambda x, z, d: (lambda p: (p[0], p[1], p[2] + ALZA))(_P(x, z, d))
SOL = None


def piano(a):
    """piano di lavoro che guarda in direzione a: d = distanza dall'asse del tempietto."""
    c, s = math.cos(a), math.sin(a)
    kit.frame[:] = [0.0, 0.0, -s, c, c, s]


def spigolo(k):
    piano(FI0 + k * math.pi / 4)


def faccia(k):
    piano(FI0 + (k - 0.5) * math.pi / 4)


def verso(v, f, r):
    """gira le facce perché guardino dalla parte di r (vettore, oppure funzione del centro della faccia)."""
    out = []
    for q in f:
        n = [0.0, 0.0, 0.0]
        for i in range(len(q)):
            a, b = v[q[i]], v[q[(i + 1) % len(q)]]
            for j, (p, s) in enumerate(((1, 2), (2, 0), (0, 1))):
                n[j] += (a[p] - b[p]) * (a[s] + b[s])
        d = r(tuple(sum(v[i][k] for i in q) / len(q) for k in range(3))) if callable(r) else r
        out.append(list(q) if sum(x * y for x, y in zip(n, d)) >= 0 else list(q)[::-1])
    return out


def metti(mat, v, f, r):
    kit.add(mat, v, verso(v, f, r))


def rete(mat, righe, r):
    """righe di punti del modello, tutte lunghe uguali -> foglio."""
    m = len(righe[0])
    v = [p for riga in righe for p in riga]
    metti(mat, v, [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(righe) - 1) for j in range(m - 1)], r)


def urta(v, f):
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def tronco(a, z0, b, z1):
    """prisma o tronco di piramide solo per le collisioni (quote sopra la strada)."""
    n = len(a)
    urta([(*p, z0) for p in a] + [(*p, z1) for p in b],
         [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))])


def giro(r, n=8, fase=None, c=(0.0, 0.0)):
    fase = FI0 if fase is None else fase
    return [(c[0] + r * math.cos(fase + 2 * math.pi * i / n), c[1] + r * math.sin(fase + 2 * math.pi * i / n)) for i in range(n)]


def pila(mat, strati, x=0.0):
    """blocco a sezione rettangolare che cambia salendo: strati = (z, mezza larghezza, d davanti); dietro entra nel muro."""
    v = []
    for z, w, d in strati:
        v += [kit.P(x - w, z, 1.88), kit.P(x + w, z, 1.88), kit.P(x + w, z, d), kit.P(x - w, z, d)]
    n = len(strati)
    f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)]
    kit.add(mat, v, f + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


def cornice(mat, profilo):
    """profilo (d, z) lungo tutta la faccia, tagliato a quartabuono sugli spigoli dell'ottagono."""
    v = [kit.P(s * d * T, z, d) for s in (-1, 1) for d, z in profilo]
    n = len(profilo)
    kit.add(mat, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))])


def foglia(mat, punti, larghi, d0, alto):
    """foglia o nastro in rilievo: linea (x, z) con le larghezze; il dorso sporge di `alto`."""
    v, n = [], len(punti)
    for i, (x, z) in enumerate(punti):
        (xa, za), (xb, zb) = punti[max(0, i - 1)], punti[min(n - 1, i + 1)]
        ln = math.hypot(xb - xa, zb - za)
        nx, nz, w = -(zb - za) / ln, (xb - xa) / ln, larghi[i] / 2
        v += [kit.P(x + nx * w, z + nz * w, d0), kit.P(x, z, d0 + alto * (0.35 + 0.65 * min(1, w / 0.03))), kit.P(x - nx * w, z - nz * w, d0)]
    f = [[3 * i + a, 3 * i + b, 3 * i + 3 + b, 3 * i + 3 + a] for i in range(n - 1) for a, b in ((0, 1), (1, 2), (2, 0))]
    kit.add(mat, v, f + [[0, 1, 2], [3 * n - 1, 3 * n - 2, 3 * n - 3]])


# ---- gradoni -------------------------------------------------------------------------------------------------------------
def gradoni(rng):
    """cinque gradoni a ottagono di pietra consumata: conci irregolari, spigolo mangiato, giunti aperti."""
    def punto(t, r, z):
        """t = 0..8 lungo l'ottagono (0 = spigolo 0); r = raggio agli spigoli."""
        k = int(t) % 8
        u = t - int(t)
        a, b = FI0 + k * math.pi / 4, FI0 + (k + 1) * math.pi / 4
        return (r * (math.cos(a) * (1 - u) + math.cos(b) * u), r * (math.sin(a) * (1 - u) + math.sin(b) * u), z + ALZA)

    for i, (r, z) in enumerate(GRADI):
        sotto = GRADI[i + 1][1] - 0.03 if i < 4 else PIEDE
        dentro = GRADI[i - 1][0] - 0.10 if i else 0.0
        col = []                                              # (posizione, quanto è scavato il giunto, sbalzo in fuori, in alto)
        for k in range(8):
            pezzi = 2 if i < 2 else 3
            tagli = sorted(rng.uniform(0.22, 0.78) if pezzi == 2 else (j + rng.uniform(-0.25, 0.25)) / pezzi for j in range(1, pezzi))
            q = 0.012 / (r * 0.765)
            passo = [0.0] + tagli + [1.0]
            for a, b in zip(passo, passo[1:]):
                su, fu = rng.uniform(-0.012, 0.012), rng.uniform(-0.02, 0.02)
                m = max(1, round((b - a) * r * 0.765 / 0.42))
                for j in range(m + 1):
                    u = a + (b - a) * j / m
                    ang = (j == 0 and a == 0) or (j == m and b == 1)
                    u += (q if j == 0 and a > 0 else 0) - (q if j == m and b < 1 else 0)
                    if ang and j == 0:
                        col.append((k + 0.0, 0.0, 0.0, 0.0))
                    elif not ang:
                        col.append((k + u, 0.0, fu + rng.uniform(-0.018, 0.018), su + rng.uniform(-0.008, 0.008)))
                if b < 1:
                    col.append((k + b, 0.045, 0.0, -0.03))
        col.append((8.0,) + col[0][1:])
        righe = []
        for n, (dr, dz) in enumerate(((None, 0.0), (-0.085, 0.0), (-0.025, -0.022), (-0.002, -0.075), (0.012, -0.55), (-0.02, -1.0))):
            riga = []
            for t, giu, fu, su in col:
                if dr is None:
                    riga.append(punto(t, dentro, z + 0.004))
                    continue
                w = rng.uniform(-0.012, 0.012) if n in (2, 4) and fu else 0.0
                zz = z + su + dz if n < 4 else z + (sotto - z) * -dz
                riga.append(punto(t, r + dr + (fu * (0.3 if n == 1 else 1.0) - giu + w) * 1.05, zz - (giu * 0.4 if n in (1, 2) else 0.0)))
            riga[-1] = riga[0]
            righe.append(riga)
        rete(GR, righe, lambda c: (c[0], c[1], 1.6))
    tronco(giro(5.95), 0.06, giro(3.22), ALZA)                # collisioni: un piano inclinato, se no i gradoni sono troppo alti da salire


# ---- colonne -------------------------------------------------------------------------------------------------------------
def fusto(d, k, giri, z1):
    """base attica e fusto della colonna; k = quanto è grossa rispetto a quelle del giro."""
    kit.box(PI, -0.305 * k, 0.305 * k, -0.02, 0.125, d - 0.305 * k, d + 0.305 * k)
    b = [(0.125, 0.285), (0.15, 0.297), (0.19, 0.297), (0.215, 0.283), (0.225, 0.245), (0.255, 0.228), (0.275, 0.240), (0.295, 0.250), (0.33, 0.248), (0.35, 0.226), (0.39, 0.200)]
    kit.lathe(PI, 0.0, d, 0.0, [(z, r * k) for z, r in b], seg=giri)
    f = [(0.39, 0.200), (1.25, 0.198), (2.20, 0.186), (z1, 0.174)]
    kit.lathe(PI, 0.0, d, 0.0, [(z, r * k) for z, r in f], seg=giri)


def colonna(k):
    spigolo(k)
    fusto(RC, 1.0, 16, 3.03)
    kit.lathe(PI, 0.0, RC, 0.0, [(3.02, 0.174), (3.035, 0.200), (3.06, 0.200), (3.075, 0.178), (3.20, 0.176), (3.215, 0.198), (3.24, 0.198), (3.25, 0.19), (3.33, 0.245), (3.40, 0.262)], seg=16)
    for i in range(14):                                       # ovoli
        a = 2 * math.pi * i / 14
        x, d = 0.232 * math.cos(a), RC + 0.232 * math.sin(a)
        kit.tube(RI, (x * 0.99, 3.315, RC + (d - RC) * 0.99), (x * 1.09, 3.382, RC + (d - RC) * 1.09), 0.020, 0.033, seg=6)
    w = 0.255
    pila_abaco = [(3.39, w), (3.43, w + 0.012), (3.445, w + 0.03), (3.47, w + 0.035), (3.51, w + 0.035)]
    for (z0, a), (z1, b) in zip(pila_abaco, pila_abaco[1:]):
        v = [kit.P(sx * q, z, RC + sd * q) for z, q in ((z0, a), (z1, b)) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        kit.add(PI, v, [[0, 1, 2, 3], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    a = FI0 + k * math.pi / 4
    tronco(giro(0.24, 8, 0, (RC * math.cos(a), RC * math.sin(a))), ALZA - 0.1, giro(0.24, 8, 0, (RC * math.cos(a), RC * math.sin(a))), ALZA + 3.5)


def centrale():
    piano(FI0)
    fusto(0.0, 1.66, 24, 4.95)
    kit.lathe(PI, 0.0, 0.0, 0.0, [(4.93, 0.289), (4.95, 0.330), (4.99, 0.330), (5.01, 0.300), (5.10, 0.300), (5.14, 0.350), (5.22, 0.410)], seg=24)
    for z0, z1, w in ((5.21, 5.27, 0.43), (5.27, 5.34, 0.47)):
        kit.box(PI, -w, w, z0, z1, -w, w)
    tronco(giro(0.40, 8), ALZA - 0.1, giro(0.40, 8), ALZA + 5.2)


# ---- pannelli traforati --------------------------------------------------------------------------------------------------
LB, LA, OC = (0.310, 3.665, 0.158), (0.172, 4.020, 0.113), (0.0, 4.278, 0.090)            # lobo basso, lobo alto, oculo: x, z, raggio


def arco(c, a0, a1, n, r=None):
    r = r or c[2]
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def profilo_lobi():
    """mezzo contorno del vuoto (x > 0), dal piede fino al pendente in mezzo."""
    p = [(LB[0] + LB[2], ZA)] + arco(LB, 0, 122, 8)
    p += [(0.186, 3.842), (0.196, 3.868)]                     # la punta fra i due lobi
    p += arco(LA, -48, 205, 13)
    return p + [(0.086, 3.955), (0.0, 3.872)]


def pannello(k):
    """muro della faccia k con l'arco a lobi e l'oculo passanti."""
    faccia(k)
    mezzo = profilo_lobi()
    oc = arco(OC, -90, 90, 8)
    for s in (1, -1):
        orlo = [("t", ZM), ("t", ZA)] + mezzo + oc + [(0.0, ZM)]
        pt = lambda p, d: ((d * T if p[0] == "t" else p[0]) * s, p[1])
        n = len(orlo)
        for d, fuori in ((MF, 1), (MD, -1)):
            q = [pt(p, d) for p in orlo]
            v = [kit.P(x, z, d) for x, z in q]
            tri = [list(t) for t in tessellate_polygon([[(x, z, 0) for x, z in q]])]
            c, sn = kit.frame[4], kit.frame[5]
            metti(MURO if fuori > 0 else IN, v, tri, (c * fuori, sn * fuori, 0))
        a, b = [kit.P(*pt(p, MF), MF) for p in orlo], [kit.P(*pt(p, MD), MD) for p in orlo]
        m = len(mezzo)
        for i0, cx, cz in ((1, 0.26, 3.60), (1 + m, *OC[:2])):                   # imbotte dell'arco e dell'oculo
            for i in range(i0 + 1, i0 + (m if i0 == 1 else len(oc))):
                e, g = orlo[i], orlo[i + 1]
                if i0 == 1:
                    lato = (-(g[1] - e[1]), g[0] - e[0])                      # il vuoto resta a sinistra percorrendo il contorno
                else:
                    lato = (cx - (e[0] + g[0]) / 2, cz - (e[1] + g[1]) / 2)
                ux, uy = kit.frame[2], kit.frame[3]
                metti(IN, [a[i], a[i + 1], b[i + 1], b[i]], [[0, 1, 2, 3]], (lato[0] * s * ux, lato[0] * s * uy, lato[1]))
        metti(IN, [a[1], a[2], b[2], b[1]], [[0, 1, 2, 3]], (0, 0, -1))
        rilievi(s)
    scultura.tornito(RI, 0.0, OC[1], [(0.088, MF - 0.03), (0.092, MF + 0.045), (0.112, MF + 0.055), (0.132, MF + 0.045), (0.138, MF - 0.03)], seg=20)
    foglia(RI, [(0.0, 4.10), (0.0, 4.00), (0.0, 3.955), (0.0, 3.885)], [0.03, 0.09, 0.15, 0.01], MF, 0.045)
    trabeazione(k)


def rilievi(s):
    """ghiera dei lobi, cornice del pannello, foglie nei pennacchi: x, z letti sulla foto (scala 318 punti al metro)."""
    m = lambda u, v: (s * (u - 823) / 318, OC[1] - (v - 471) / 318)
    g = lambda pts: [(s * x, z) for x, z in pts]
    scultura.nastro(RI, g([(LB[0] + LB[2] + 0.038, ZA)] + arco(LB, 0, 112, 9, LB[2] + 0.038)), 0.062, MF - 0.02, MF + 0.045)
    scultura.nastro(RI, g(arco(LA, -38, 188, 13, LA[2] + 0.034)), 0.058, MF - 0.02, MF + 0.045)
    foglia(RI, g([(0.275, 3.848), (0.215, 3.850), (0.176, 3.838)]), [0.09, 0.075, 0.02], MF, 0.05)
    x = 0.655
    scultura.nastro(RI, g([(x, ZA + 0.02), (x, ZP - 0.012)]), 0.030, MF - 0.02, MF + 0.028)
    kit.box(RI, min(0, s * x), max(0, s * x), ZP - 0.027, ZP + 0.012, MF - 0.02, MF + 0.028)
    q = lambda *p: [m(823 + abs(u - 823), v) for u, v in p]
    foglia(RI, scultura.curva(q((640, 440), (655, 480), (662, 520), (688, 545), (722, 538), (750, 505), (782, 462)), 2), [0.03, 0.08, 0.115, 0.135, 0.145, 0.145, 0.14, 0.145, 0.15, 0.145, 0.125, 0.09, 0.01], MF, 0.05)
    foglia(RI, scultura.curva(q((722, 442), (712, 470), (694, 498), (686, 522)), 2), [0.08, 0.115, 0.12, 0.105, 0.085, 0.06, 0.02], MF + 0.012, 0.055)
    foglia(RI, scultura.curva(q((698, 446), (690, 472), (684, 500)), 2), [0.03, 0.07, 0.075, 0.05, 0.015], MF + 0.02, 0.035)
    foglia(RI, scultura.curva(q((646, 632), (650, 600), (672, 586), (712, 592)), 2), [0.05, 0.08, 0.095, 0.10, 0.09, 0.06, 0.01], MF, 0.045)
    foglia(RI, scultura.curva(q((655, 618), (662, 588), (672, 562)), 2), [0.03, 0.07, 0.075, 0.05, 0.01], MF + 0.01, 0.05)


def denti(x0, x1, z0, z1, d0, d1, passo=0.056):
    n = max(1, round((x1 - x0) / passo))
    for i in range(n):
        c = x0 + (i + 0.5) * (x1 - x0) / n
        kit.box(RI, c - 0.017, c + 0.017, z0, z1, d0, d1)


def trabeazione(k):
    """fascia con l'iscrizione, fregio col triglifo in mezzo, dentelli e cornice della faccia."""
    t = TESTO["f%d" % k]
    kit.inscription(t, -0.60, 0.60, 4.562, 0.115, MF + 0.004, LE, res=3)
    cornice(PI, [(MF - 0.2, 4.655), (MF + 0.03, 4.655), (MF + 0.03, 4.675), (MF + 0.055, 4.69), (MF + 0.055, 4.715), (MF - 0.2, 4.73)])
    for i in range(4):
        x = -0.085 + 0.0567 * i
        kit.wedge(RI, x - 0.021, x + 0.021, [(MF - 0.02, 4.72), (MF + 0.032, 4.72), (MF + 0.032, 5.165), (MF - 0.02, 5.165)])
    for i in range(6):
        x = -0.088 + 0.0352 * i
        kit.tube(RI, (x, 4.655, MF + 0.018), (x, 4.622, MF + 0.018), 0.008, 0.014, seg=5)
    cornice(PI, [(MF - 0.2, 5.165), (MF + 0.03, 5.165), (MF + 0.035, 5.20), (MF + 0.07, 5.235), (MF + 0.075, 5.29), (MF + 0.075, 5.40), (MF - 0.2, 5.40)])
    denti(-0.78, 0.78, 5.31, 5.375, MF + 0.05, MF + 0.115)
    cornice(PI, [(MF - 0.2, 5.38), (MF + 0.13, 5.38), (MF + 0.17, 5.42), (MF + 0.27, 5.465), (MF + 0.34, 5.475), (MF - 0.2, 5.55)])
    cornice(SC, [(MF - 0.3, 5.474), (MF + 0.35, 5.470), (MF + 0.375, 5.495), (MF + 0.38, 5.572), (MF + 0.30, 5.598), (MF - 0.3, 5.655)])


# ---- spigoli: mensole a voluta, pilastrini, risalti, guglie ---------------------------------------------------------------
VOLUTA = [(2.215, 3.70), (2.20, 3.76), (2.165, 3.82), (2.14, 3.90), (2.15, 3.965), (2.20, 4.01), (2.28, 4.035), (2.355, 4.07), (2.405, 4.13), (2.43, 4.21),
          (2.42, 4.29), (2.385, 4.355), (2.325, 4.405), (2.25, 4.425)]


def sopra_colonna(k, rng):
    spigolo(k)
    pila(PI, [(3.505, 0.135, 2.20), (3.62, 0.135, 2.20), (3.635, 0.155, 2.225), (3.665, 0.160, 2.235), (3.68, 0.145, 2.215), (3.71, 0.140, 2.205)])
    w = 0.118
    n = len(VOLUTA)
    v = [kit.P(sx * w, z, d) for sx in (-1, 1) for d, z in VOLUTA + [(1.85, 4.425), (1.85, 3.70)]]
    m = n + 2
    kit.add(PI, v, [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)] + [list(range(m))[::-1], list(range(m, 2 * m))])
    ln, righe = VOLUTA + [], []                                               # davanti a tre nervature, un foglio solo che segue la curva
    for i, (d, z) in enumerate(ln):
        (da, za), (db, zb) = ln[max(0, i - 1)], ln[min(n - 1, i + 1)]
        q = math.hypot(db - da, zb - za)
        nd, nz = (zb - za) / q, -(db - da) / q
        righe.append([kit.P(x, z + nz * h, d + nd * h) for x, h in ((-w, 0.002), (-w, 0.016), (-0.082, 0.020), (-0.070, 0.004), (-0.050, 0.004), (-0.034, 0.024), (0.0, 0.034),
                                                                    (0.034, 0.024), (0.050, 0.004), (0.070, 0.004), (0.082, 0.020), (w, 0.016), (w, 0.002))])
    c, sn = kit.frame[4], kit.frame[5]
    cv = kit.P(0, 4.24, 2.22)
    rete(ME, righe, lambda p: (c, sn, 0) if p[2] < ALZA + 4.0 else tuple(p[i] - cv[i] for i in range(3)))
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    for s in (1, -1):                                                           # occhio della voluta sui due fianchi
        kit.frame[:] = [cx + ux * s * w, cy + uy * s * w, nx * -s, ny * -s, ux * s, uy * s]
        f = -s
        scultura.chiocciola(RI, f * 2.295, 4.255, 0.125, -0.01, 0.028, s=f, giri=1.75, spesso=0.30)
        scultura.nastro(RI, [(f * (d - 0.022), z) for d, z in VOLUTA[0:9]], 0.034, -0.01, 0.022)
        kit.disc(RI, f * 2.295, 4.255, 0.024, -0.01, 0.036, seg=8)
    kit.frame[:] = prima
    pila(PI, [(4.415, 0.115, 2.27), (4.43, 0.140, 2.32), (4.455, 0.155, 2.345), (4.485, 0.150, 2.340), (4.49, 0.140, 2.33), (4.655, 0.140, 2.33), (4.66, 0.150, 2.35),
              (4.68, 0.155, 2.36), (4.695, 0.168, 2.38), (4.715, 0.168, 2.38), (4.725, 0.132, 2.32), (5.165, 0.132, 2.32)])
    t = TESTO["v%d" % k]
    if t:
        kit.inscription(t, -0.115, 0.115, 4.572, 0.125, 2.335, LE, res=3)
    for i in range(4):                                                          # scanalature: quattro listelli
        x = -0.1005 + 0.067 * i
        kit.wedge(RI, x - 0.019, x + 0.019, [(2.30, 4.73), (2.343, 4.73), (2.343, 5.16), (2.30, 5.16)])
    pila(PI, [(5.16, 0.145, 2.335), (5.20, 0.150, 2.345), (5.235, 0.185, 2.38), (5.29, 0.190, 2.385), (5.385, 0.190, 2.385), (5.39, 0.235, 2.44), (5.42, 0.26, 2.47),
              (5.455, 0.36, 2.58), (5.475, 0.425, 2.70), (5.49, 0.425, 2.70)])
    denti(-0.19, 0.19, 5.31, 5.375, 2.37, 2.425)
    j = lambda: rng.uniform(-0.012, 0.012)
    pila(SC, [(5.480, 0.43, 2.715), (5.50, 0.45 + j(), 2.745), (5.585 + j() * 0.5, 0.455 + j(), 2.76 + j()), (5.61, 0.41, 2.69), (5.65, 0.30, 2.50), (5.68, 0.25, 1.95)])
    # guglia: tronco di piramide, un po' storta come le vere
    ix, idd = rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.02)
    if k == 5:
        ix = -0.10
    z0, z1, d = 5.60, 6.92 + rng.uniform(-0.03, 0.03), 2.33
    v = []
    for z, q, u in ((z0, 0.165, 0), (z0 + 0.45, 0.128, 0.35), (z1 - 0.05, 0.062, 0.97), (z1, 0.030, 1)):
        v += [kit.P(sx * q + ix * u, z, d + sd * q + idd * u) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(SC, v, [[4 * i + a, 4 * i + (a + 1) % 4, 4 * i + 4 + (a + 1) % 4, 4 * i + 4 + a] for i in range(3) for a in range(4)] + [[0, 1, 2, 3], [12, 13, 14, 15]])


# ---- cupola --------------------------------------------------------------------------------------------------------------
def liscia(p, n):
    return scultura.curva(p, n)


def cupola():
    filo = liscia(COSTA, 2)
    lung = [0.0]
    for a, b in zip(filo, filo[1:]):
        lung.append(lung[-1] + math.dist(a, b))

    def sul_filo(s):
        for i in range(len(filo) - 1):
            if s <= lung[i + 1] or i == len(filo) - 2:
                t = (s - lung[i]) / (lung[i + 1] - lung[i])
                a, b = filo[i], filo[i + 1]
                dr, dz = b[0] - a[0], b[1] - a[1]
                q = math.hypot(dr, dz)
                return a[0] + dr * t, a[1] + dz * t, dz / q, -dr / q
    ap = math.cos(math.pi / 8)
    for k in range(8):
        faccia(k)
        n = (kit.frame[4], kit.frame[5])
        righe = []
        for r, z in filo:
            a = (r - 0.075) * ap
            righe.append([kit.P(x * a * T, z, a) for x in (-1, 0, 1)])
        rete(CU, righe, lambda c: (n[0], n[1], 0.8))
        s, i, fine = 0.10, 0, lung[-1] * 0.735
        passo = (fine - s) / 11
        while s < fine - 0.02:                                  # squame: la punta tonda in basso sporge, la cima entra sotto la fila di sopra
            r, z, nr, nz = sul_filo(s)
            r2, z2, _, _ = sul_filo(s + passo * 1.18)
            a, a2 = (r - 0.075) * ap, (r2 - 0.075) * ap
            m = max(2, round(2 * (a * T - 0.10) / 0.150))
            passo_x = 2 * (a * T - 0.085) / m
            for j in range(m + (i % 2)):
                x = -(a * T - 0.085) + (j + (0.0 if i % 2 else 0.5)) * passo_x
                w = passo_x * 0.47
                lim = a * T - 0.07
                xs = [(-1, 0.62), (-0.72, 0.18), (0.0, 0.0), (0.72, 0.18), (1, 0.62)]
                v = []
                for u, h in xs:
                    q = max(-lim, min(lim, x + u * w))
                    v.append(kit.P(q, z + (z2 - z) * h + 0.034 * nz * 0.9, a + (a2 - a) * h + 0.034 * nr * 0.9))
                kx = a2 / a
                v += [kit.P(max(-lim, min(lim, x - w)) * kx, z2 + 0.006, a2 + 0.006), kit.P(max(-lim, min(lim, x + w)) * kx, z2 + 0.006, a2 + 0.006)]
                v += [kit.P(max(-lim, min(lim, x + u * w)), z + (z2 - z) * h, a + (a2 - a) * h) for u, h in xs]
                kit.add(SQ, v, verso(v, [[0, 1, 2, 3, 4, 6, 5]], (n[0] * nr, n[1] * nr, nz)) + verso(v, [[c, c + 1, c + 8, c + 7] for c in range(4)], (n[0] * nz, n[1] * nz, -nr)))      # dorso e bordo in basso
            s += passo
            i += 1
        kit.wedge(SC, -0.72, 0.72, [(1.70, 5.60), (1.795, 5.60), (1.795, 5.70), (1.775, 5.725), (1.70, 5.725)])
    for k in range(8):                                          # costoloni
        spigolo(k)
        scultura.cordone(SC2, [(0.0, z, r - 0.045) for r, z in filo[:-2]], 0.088, 0, seg=8)
        pila(SC, [(5.62, 0.13, 1.95), (5.73, 0.13, 1.95), (5.75, 0.11, 1.93)])
    for k in range(8):                                          # foglie d'acanto che pendono dalla lanterna, al centro delle facce
        faccia(k)
        for x, l, h, su in ((0.0, 0.135, 0.0, 0.0), (-0.085, 0.10, 0.045, 0.02), (0.085, 0.10, 0.045, 0.02)):
            p = [(0.36, 7.70), (0.47, 7.735), (0.60, 7.70), (0.72, 7.60 + h), (0.775 - su, 7.505 + h), (0.755 - su, 7.47 + h)]
            v = []
            for i, (d, z) in enumerate(p):
                w = l * (0.5, 0.85, 1.0, 0.92, 0.62, 0.15)[i] * (0.62 + 0.4 * d)
                c = x * (0.45 + d * 1.25)
                v += [kit.P(c - w, z - 0.02, d), kit.P(c, z + 0.035, d + 0.02), kit.P(c + w, z - 0.02, d), kit.P(c, z - 0.05, d - 0.02)]
            q = len(p)
            kit.add(SC, v, [[4 * i + a, 4 * i + (a + 1) % 4, 4 * i + 4 + (a + 1) % 4, 4 * i + 4 + a] for i in range(q - 1) for a in range(4)] + [[0, 1, 2, 3], [4 * q - 4, 4 * q - 3, 4 * q - 2, 4 * q - 1]])


def ottagoni(mat, prof, fase=0.0, n=8):
    """solido a ottagoni sovrapposti: prof = (z, raggio agli spigoli)."""
    v = []
    for z, r in prof:
        for x, y in giro(r, n, FI0 + fase):
            v.append((x, y, z + ALZA))
    m = len(prof)
    kit.add(mat, v, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)] + [list(range(n))[::-1], list(range((m - 1) * n, m * n))])


def lanterna():
    ottagoni(PI, [(7.55, 0.42), (7.66, 0.40), (7.78, 0.375), (7.86, 0.385), (7.93, 0.41), (7.96, 0.43), (8.045, 0.43), (8.05, 0.465), (8.075, 0.47), (8.09, 0.40), (8.12, 0.36)])
    ottagoni(PI, [(8.10, 0.35), (8.30, 0.345), (8.48, 0.275), (8.70, 0.265), (8.73, 0.34), (8.755, 0.36), (8.80, 0.37)])
    ottagoni(SC, [(8.79, 0.375), (8.81, 0.44), (8.835, 0.455), (8.86, 0.45), (8.885, 0.38), (8.90, 0.345), (8.95, 0.345), (9.00, 0.315), (9.03, 0.27)])
    ottagoni(PI, [(9.02, 0.268), (9.10, 0.262), (9.17, 0.27), (9.21, 0.305), (9.235, 0.31), (9.275, 0.36), (9.29, 0.365)])
    ottagoni(SC, [(9.285, 0.37), (9.315, 0.395), (9.335, 0.39), (9.355, 0.31), (9.36, 0.28)])
    for k in range(8):
        faccia(k)
        for x in (-0.12, -0.072, -0.024, 0.024, 0.072, 0.12):
            kit.box(RI, x - 0.013, x + 0.013, 7.972, 8.03, 0.38, 0.418)
            kit.box(RI, x * 0.85 - 0.011, x * 0.85 + 0.011, 8.755, 8.79, 0.32, 0.358)
        kit.lathe(PI2, 0.0, 0.405, 0.0, [(8.09, 0.05), (8.14, 0.075), (8.20, 0.080), (8.245, 0.062), (8.26, 0.082), (8.30, 0.088), (8.34, 0.074), (8.355, 0.0)], seg=8)      # boccioli fra due volute
        foglia(PI2, [(0.0, 8.33), (0.0, 8.45), (0.0, 8.60)], [0.12, 0.09, 0.02], 0.25, 0.09)
        spigolo(k)
        prof = [(0.30, 8.09), (0.44, 8.09), (0.505, 8.115), (0.548, 8.165), (0.556, 8.225), (0.535, 8.29), (0.49, 8.34), (0.43, 8.38), (0.375, 8.43), (0.335, 8.50), (0.318, 8.58),
                (0.33, 8.615), (0.365, 8.625), (0.392, 8.655), (0.395, 8.69), (0.37, 8.72), (0.30, 8.73)]
        v = [kit.P(sx * 0.066, z, d) for sx in (-1, 1) for d, z in prof]
        n = len(prof)
        kit.add(SC, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))])
        kit.tube(PI2, (-0.082, 8.672, 0.365), (0.082, 8.672, 0.365), 0.050, seg=9)                  # ricciolo in cima alla mensola
        cx, cy, ux, uy, nx, ny = prima = kit.frame[:]
        for s in (1, -1):
            kit.frame[:] = [cx + ux * s * 0.066, cy + uy * s * 0.066, nx * -s, ny * -s, ux * s, uy * s]
            scultura.tornito(PI2, -s * 0.435, 8.225, [(0.075, -0.01), (0.078, 0.014), (0.098, 0.014), (0.102, -0.01)], seg=10)
            scultura.tornito(PI2, -s * 0.435, 8.225, [(0.0, 0.016), (0.034, 0.014), (0.045, -0.01)], seg=8)
        kit.frame[:] = prima
    # la pigna: otto spicchi con le brattee
    piano(FI0)
    kit.lathe(SC, 0.0, 0.0, 0.0, [(9.35, 0.24), (9.38, 0.262), (9.43, 0.258), (9.50, 0.236), (9.57, 0.196), (9.63, 0.140), (9.68, 0.075), (9.71, 0.012)], seg=16)
    for i in range(3):
        for j in range(8):
            piano(FI0 + (j + 0.5 * (i % 2)) * math.pi / 4)
            r0, z0, r1, z1 = ((0.262, 9.375, 0.243, 9.50), (0.246, 9.475, 0.195, 9.585), (0.202, 9.56, 0.115, 9.655))[i]
            w = 0.085 - 0.02 * i
            v = [kit.P(-w, z0, r0 * 0.96), kit.P(0, z0, r0 + 0.018), kit.P(w, z0, r0 * 0.96), kit.P(w * 0.75, (z0 + z1) / 2, (r0 + r1) / 2 * 0.97), kit.P(0, z1, r1 + 0.022), kit.P(-w * 0.75, (z0 + z1) / 2, (r0 + r1) / 2 * 0.97), kit.P(0, (z0 + z1) / 2, (r0 + r1) / 2 + 0.028),
                 kit.P(0, (z0 + z1) / 2, r1 * 0.6)]
            kit.add(SC, v, [[a, (a + 1) % 6, 6] for a in range(6)] + [[(a + 1) % 6, a, 7] for a in range(6)])


# ---- soffitto ------------------------------------------------------------------------------------------------------------
def soffitto():
    """la volta vista da sotto: cornice a ottagono, sedici spicchi con le nervature e tre rose per spicchio."""
    giu = lambda c: (-c[0] * 0.3, -c[1] * 0.3, -1)
    ap = 1 / math.cos(math.pi / 8)
    o = lambda r, z: [(x, y, z + ALZA) for x, y in giro(r) + giro(r)[:1]]
    rete(IN, [o(MD * ap, 4.76), o(1.60 * ap, 4.76), o(1.57 * ap, 4.80), o(1.50 * ap, 4.82), o(1.44 * ap, 4.88)], giu)
    volta = [(1.44, 4.88), (1.15, 5.03), (0.85, 5.15), (0.40, 5.27)]
    rete(VO, [o(r * ap, z) for r, z in volta], giu)

    def fin(r):
        for (ra, za), (rb, zb) in zip(volta, volta[1:]):
            if r >= rb:
                return za + (zb - za) * (ra - r) / (ra - rb)
        return volta[-1][1]
    for i in range(16):
        piano(FI0 + (i - 0.5) * math.pi / 8 + math.pi / 16)
        kr = ap if i % 2 == 0 else 1.0
        scultura.cordone(IN2, [(0.0, fin(r) - 0.004, r * kr) for r in (1.43, 1.15, 0.85, 0.44)], 0.030, 0, seg=5)
        piano(FI0 + i * math.pi / 8 + math.pi / 16)
        kr = 1 / math.cos(math.pi / 16)
        for r, q in ((1.22, 0.150), (0.93, 0.105), (0.72, 0.075)):
            rosa(r * kr, fin(r), q, (fin(r - 0.05) - fin(r + 0.05)) / 0.1)


def rosa(d, z, q, pend):
    """rosa a sei petali appesa alla volta: d, z = centro; pend = quanto sale la volta andando verso il centro."""
    ln = math.hypot(1, pend)
    p = lambda u, v, h: kit.P(u, z - v * pend / ln - h / ln, d + v / ln - h * pend / ln)
    for giro_, (rr, w, h, n) in enumerate(((0.60, 0.36, 0.30, 6), (0.27, 0.22, 0.42, 5))):
        for i in range(n):
            t = 2 * math.pi * (i + 0.5 * giro_) / n
            c, s = math.cos(t), math.sin(t)
            v = [p(q * (rr * c + a * c - b * s), q * (rr * s + a * s + b * c), q * k) for a, b, k in
                 ((-0.36, 0, 0.10), (0.0, -w, 0.12), (0.34, -w * 0.62, 0.05), (0.40, 0, 0.0), (0.34, w * 0.62, 0.05), (0.0, w, 0.12), (0.05, 0, h), (0.0, 0.0, -0.10))]
            kit.add(IN2, v, [[j, (j + 1) % 6, 6] for j in range(6)] + [[(j + 1) % 6, j, 7] for j in range(6)])
    v = [p(q * 0.13 * math.cos(j * math.pi / 3), q * 0.13 * math.sin(j * math.pi / 3), k) for k in (-0.01, q * 0.48) for j in range(6)]
    kit.add(IN2, v, [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)] + [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]])


# ---- l'isola: cordolo, aiuola, ringhiera, passerella, verde --------------------------------------------------------------
def anello(mat, r0, r1, z0, z1, n=48):
    """anello pieno col centro dell'isola; quote sopra la strada."""
    v = [(ISOLA[0] + r * math.cos(2 * math.pi * i / n), ISOLA[1] + r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r, z in ((r0, z0), (r1, z0), (r1, z1 - 0.03), (r1 - 0.03, z1), (r0, z1))]
    kit.add(mat, v, [[5 * i + a, 5 * ((i + 1) % n) + a, 5 * ((i + 1) % n) + (a + 1) % 5, 5 * i + (a + 1) % 5] for i in range(n) for a in range(5)])


def isola(rng):
    n = 48
    c = lambda r, i: (ISOLA[0] + r * math.cos(2 * math.pi * i / n), ISOLA[1] + r * math.sin(2 * math.pi * i / n))
    anello(CO, 6.90, 7.28, -0.30, 0.21)
    anello(CO, 6.05, 6.20, -0.30, 0.20)
    rete(TE, [[(*c(r, i), z) for i in range(n + 1)] for r, z in ((6.19, 0.15), (6.55, 0.18), (6.91, 0.16))], (0, 0, 1))
    metti(GH, [(*c(6.06, i), 0.075) for i in range(n)], [list(range(n))], (0, 0, 1))
    tronco(giro(7.26, 24, 0, ISOLA), -0.2, giro(7.26, 24, 0, ISOLA), 0.10)
    tronco(giro(7.26, 24, 0, ISOLA), 0.0, giro(7.16, 24, 0, ISOLA), 0.20)
    # ringhiera di tubo, aperta davanti alla passerella
    ap = FI0 + 4.5 * math.pi / 4                               # direzione della faccia con la passerella, vista dal tempietto
    b = -(ISOLA[0] * math.cos(ap) + ISOLA[1] * math.sin(ap))
    t = -b + math.sqrt(b * b - ISOLA[0] ** 2 - ISOLA[1] ** 2 + 6.40 ** 2)
    a0 = math.atan2(t * math.sin(ap) - ISOLA[1], t * math.cos(ap) - ISOLA[0])                  # e dal centro dell'isola, che non è lo stesso
    p = lambda a, z: (ISOLA[0] + 6.40 * math.cos(a), ISOLA[1] + 6.40 * math.sin(a), z)
    varco = 0.125
    N = 44
    ang = [a0 + varco + (2 * math.pi - 2 * varco) * i / N for i in range(N + 1)]
    kit.frame[:] = [0, 0, 1, 0, 0, 1]
    Q = lambda q: (q[0], q[2] - ALZA, q[1])                    # punto del modello -> (x, z, d) del piano neutro
    scultura.cordone(FE, [Q(p(a, 0.93)) for a in ang], 0.031, 0, seg=6)
    for i in range(0, N + 1, 2):
        kit.tube(FE, Q(p(ang[i], 0.10)), Q(p(ang[i], 0.93)), 0.024, seg=6)
    for i in range(0, N, 4):
        (x0, y0, _), (x1, y1, _) = p(ang[i], 0), p(ang[min(N, i + 4)], 0)
        l = math.dist((x0, y0), (x1, y1))
        nx, ny = (y1 - y0) / l * 0.05, -(x1 - x0) / l * 0.05
        tronco([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], 0.0, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], 0.95)
    # passerella di legno
    piano(ap)
    d0, d1, z0, z1, w = 7.38, 4.05, 0.235 - ALZA, -0.90, 0.60
    za = lambda d: z0 + (z1 - z0) * (d0 - d) / (d0 - d1)
    m = 24
    for i in range(m):
        a, b = d0 + (d1 - d0) * i / m, d0 + (d1 - d0) * (i + 0.94) / m
        kit.wedge(LG, -w, w, [(a, za(a) - 0.035), (b, za(b) - 0.035), (b, za(b)), (a, za(a))])
    for x in (-w + 0.05, 0.0, w - 0.05):
        kit.wedge(FE, x - 0.03, x + 0.03, [(d0 - 0.1, za(d0) - 0.045), (d1 + 0.02, za(d1) - 0.12), (d1 + 0.02, za(d1) - 0.034), (d0 - 0.1, za(d0) - 0.034)])
    for s in (-1, 1):
        x = s * (w + 0.02)
        a, b = 6.95, 4.20
        for q in (a, (a + b) / 2, b):
            kit.tube(FE, (x, za(q) - 0.05, q), (x, za(q) + 0.92, q), 0.024, seg=6)
        kit.tube(FE, (x, za(a) + 0.92, a), (x, za(b) + 0.92, b), 0.026, seg=6)
        kit.wedge(LG, x - 0.012, x + 0.012, [(a - 0.05, za(a) + 0.16), (b + 0.05, za(b) + 0.16), (b + 0.05, za(b) + 0.72), (a - 0.05, za(a) + 0.72)])
        v = [kit.P(x + e, z, d) for e in (-0.04, 0.04) for d, z in ((a, za(a) - 0.1), (b, za(b) - 0.1), (b, za(b) + 0.95), (a, za(a) + 0.95))]
        urta(v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    v = [kit.P(x, z, d) for x in (-w, w) for d, z in ((d0, z0 - 0.15), (d1 - 0.3, z0 - 0.15), (d1 - 0.3, za(d1) + 0.05), (d1, za(d1)), (d0, z0))]
    urta(v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5] for i in range(5)])
    # cespugli tondi nell'aiuola (foto del 2022): dal lato della passerella non ce ne sono
    for i in range(21):
        a = a0 + math.radians(38 + 252 * i / 20) + rng.uniform(-0.03, 0.03)
        r = rng.uniform(0.32, 0.48)
        cespuglio(VE, ISOLA[0] + 6.56 * math.cos(a), ISOLA[1] + 6.56 * math.sin(a), 0.14, r, r * rng.uniform(1.15, 1.5), rng)
    for _ in range(16):                                        # erbacce fra i gradoni e il muretto
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(5.2, 5.9)
        x, y = ISOLA[0] + r * math.cos(a), ISOLA[1] + r * math.sin(a)
        if math.hypot(x, y) > 5.75:
            cespuglio(ER, x, y, 0.07, rng.uniform(0.12, 0.22), rng.uniform(0.2, 0.4), rng, nudo=True)


def cespuglio(mat, x, y, z, r, h, rng, nudo=False):
    """ciuffo tondo: un cuore piccolo coperto di foglie larghe, se no sembra un sasso verde. nudo = solo fili (erbacce)."""
    if not nudo:
        m, n, q0, h0 = 9, 5, r * 0.90, h * 0.92
        righe = []
        for i in range(n):
            a = -0.2 + i / (n - 1) * (math.pi / 2 + 0.15)
            riga = []
            for j in range(m):
                b, q = 2 * math.pi * (j + 0.5 * (i % 2)) / m, rng.uniform(0.85, 1.12) if i < n - 1 else 0.98
                riga.append((x + q0 * math.cos(a) * math.cos(b) * q, y + q0 * math.cos(a) * math.sin(b) * q, z + h0 * (0.12 + 0.88 * max(0, math.sin(a))) * q))
            righe.append(riga + riga[:1])
        rete(mat, righe, lambda c: (c[0] - x, c[1] - y, c[2] - z - 0.1))
    for _ in range(12 if nudo else 105):
        a, su = rng.uniform(0, 2 * math.pi), math.asin(rng.uniform(0.05, 1.0))
        c, s, e, f = math.cos(a), math.sin(a), math.cos(su), math.sin(su)
        b = 0.1 if nudo else 0.80
        o = (x + r * b * c * e, y + r * b * s * e, z + h * b * f)
        l, w = (h * 0.9, 0.018) if nudo else (rng.uniform(0.22, 0.34) * r, rng.uniform(0.11, 0.17) * r)
        t = rng.uniform(-0.9, 0.9)
        g = (o[0] + c * l * (e + 0.1) - s * t * w, o[1] + s * l * (e + 0.1) + c * t * w, o[2] + l * (f * 0.9 + (0.8 if nudo else 0.15)))
        k = [(o[i] + g[i]) / 2 for i in range(3)]
        v = [o, (k[0] - s * w, k[1] + c * w, k[2] + 0.01), g, (k[0] + s * w, k[1] - c * w, k[2] - 0.01)]
        kit.add(mat, v + [(p[0], p[1], p[2] - 0.008) for p in v], verso(v, [[0, 1, 2, 3]], (c * e, s * e, f + 0.3)) + [[4 + i for i in q] for q in verso(v, [[0, 1, 2, 3]], (-c * e, -s * e, -f - 0.3))])


VO, MURO, ME, SC2, PI2, IN2 = "osa_volta", "osa_muro", "osa_mensole", "osa_scuro2", "osa_pietra2", "osa_interno2"
for a, b in ((VO, IN), (MURO, PI), (ME, PI), (SC2, SC), (PI2, PI), (IN2, IN)):
    kit.COLORS[a], kit.TILE[a] = kit.COLORS[b], kit.TILE[b]
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (VO, MURO, ME)
kit.COLORS.update({VO: (0.64, 0.54, 0.38), MURO: (0.81, 0.71, 0.54), SC2: (0.54, 0.50, 0.43), PI2: (0.74, 0.67, 0.54), IN2: (0.78, 0.68, 0.50)})


def main():
    global SOL
    bozza = "bozza" in sys.argv
    kit.start()
    SOL = scultura.collisioni_inizio()
    SOL(False)
    rng = random.Random(1603)
    gradoni(rng)
    centrale()
    for k in range(8):
        colonna(k)
        pannello(k)
        sopra_colonna(k, rng)
    tronco(giro(2.20), ALZA + 3.5, giro(2.20), ALZA + 5.6)
    tronco(giro(1.95), ALZA + 5.6, giro(0.6), ALZA + 7.6)
    cupola()
    lanterna()
    soffitto()
    isola(rng)
    if bozza:
        for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
            print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        occhi = [(2.6 * math.cos(a), 2.6 * math.sin(a), z) for a in [math.pi * i / 4 for i in range(8)] for z in (1.8, 3.2)]
        occhi += [(1.1 * math.cos(a), 1.1 * math.sin(a), z) for a in [math.pi * i / 4 + 0.3 for i in range(8)] for z in (1.8, 3.2)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.12, occhi=occhi, gira=False))
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((GR, CU, MURO))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.004, l=128: ("rumore", l, v, p)
    img = scultura.pietre_texture("nardo_osa_", 1603, {
        PI: r(0.09, 0.010, 256), RI: r(0.06, 0.004), SC: r(0.20, 0.03, 256), CU: r(0.16, 0.02), SQ: r(0.18, 0.02), GR: r(0.20, 0.09, 256), IN: r(0.10, 0.008, 256), CO: r(0.10, 0.01),
        GH: r(0.12, 0.05), TE: r(0.16, 0.05), LG: r(0.10, 0.01), VE: r(0.20, 0.04), ER: r(0.16, 0.03), VO: r(0.10, 0.008), MURO: r(0.10, 0.010, 256), SC2: r(0.18, 0.03), PI2: r(0.10, 0.02), IN2: r(0.06, 0.004)})
    img[ME] = img[PI]
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
