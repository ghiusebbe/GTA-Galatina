"""
Villa Daniele a Santa Maria di Leuca, lungomare Cristoforo Colombo (1880, ing. Achille Rossi): villa neomoresca color albicocca a fasce bianche, con la loggia
a tre archi a ferro di cavallo, i due fianchi curvi, le ali merlate a trafori e la torretta a sei lati con le scale a sbalzo; dietro la facciata curva col
portale e le stelle, il cortile a raggiera; davanti la terrazza, il giardino in discesa e il recinto traforato col cancello.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_daniele.blend --python Modelli/leuca_daniele.py [-- bozza]
    blender -b Modelli/leuca_daniele.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto con le macchine ricostruite insieme, pianta dalle ortofoto (Tools/sorgenti/leuca_daniele/misure.json). Fonti e stime: LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dal mare), d verso il mare (0 = muro della loggia), z = 0 al pavimento della
loggia, che è il piano nobile; GIU porta queste quote al terreno del gioco.
"""
import json
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import galatina_grazia as gzg  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from galatina_grazia import striscia, tra  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from gallipoli_immacolata import soffio  # noqa: E402
from gallipoli_san_domenico import disco  # noqa: E402
from kit import box, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, lastra, nastro, onda, solido, tornito  # noqa: E402

ID = "leuca_daniele"
N, FILE = "lda_", "leuca_da_"
LAT = (-1, 1)

RO, RS, BI, ST, SF, SU, CA, CB, RP, PI, CI, CJ, GH, LA, TE, VE, VL, TD, BL, BQ, LG, OC, PV, BU, FE, GL, SM, OM, RT, RQ, RC, NE, SP, RF, BF, BE = (N + n for n in (
    "rosa", "rosa_scuro", "bianco", "stucco", "stucco_fine", "stucco_ombra", "carparo", "carparo_cornici", "roccia", "gradini", "lastre", "lastre_scure",
    "ghiaia", "lastrico", "terra", "vetri", "lunette", "tende", "ringhiera", "infissi", "battenti", "ocra", "pavimento", "buio", "ferro", "globi", "stemma",
    "ombra", "trafori_ala", "trafori", "recinto", "nero", "punte", "rosa_fasce", "bianco_fasce", "ringhiera_fine"))
GEMELLI = {SF: ST, RT: RO, RQ: RC, SP: RC, RF: RO, BF: BI, BE: BL}                   # spariscono da lontano: li sostituiscono pezzi semplici
kit.COLORS.update({
    RO: (0.858, 0.735, 0.640), RS: (0.655, 0.500, 0.410), BI: (0.850, 0.842, 0.818), ST: (0.868, 0.838, 0.780), SU: (0.765, 0.728, 0.662), CA: (0.560, 0.465, 0.335),
    CB: (0.625, 0.530, 0.395), RP: (0.520, 0.490, 0.425), PI: (0.660, 0.600, 0.505), CI: (0.700, 0.650, 0.565), CJ: (0.625, 0.575, 0.490), GH: (0.640, 0.590, 0.495),
    LA: (0.660, 0.625, 0.560), TE: (0.330, 0.255, 0.180), VE: (0.135, 0.180, 0.200), VL: (0.260, 0.310, 0.385), TD: (0.480, 0.560, 0.545), BL: (0.085, 0.165, 0.320),
    BQ: (0.090, 0.120, 0.270), LG: (0.420, 0.430, 0.420), OC: (0.690, 0.510, 0.330), PV: (0.560, 0.430, 0.330), BU: (0.045, 0.040, 0.040), FE: (0.090, 0.090, 0.095),
    GL: (0.905, 0.800, 0.520), SM: (0.560, 0.470, 0.350), OM: (0.330, 0.260, 0.200), RC: (0.800, 0.765, 0.705), NE: (0.100, 0.095, 0.080)})
kit.TILE.update({RO: 5.0, RS: 1.0, BI: 5.0, ST: 3.0, SU: 1.0, CA: 4.2, CB: 2.4, RP: 4.0, PI: 2.4, CI: 3.0, CJ: 3.0, GH: 2.4, LA: 4.0, TE: 2.0, VE: 1.6, VL: 1.6, TD: 0.8, BL: 1.0,
                 BQ: 1.0, LG: 1.2, OC: 3.0, PV: 1.6, BU: 1.0, FE: 1.0, GL: 1.0, SM: 1.2, OM: 1.0, RC: 4.0, NE: 1.0})
for _a, _b in GEMELLI.items():
    kit.COLORS[_a], kit.TILE[_a] = kit.COLORS[_b], kit.TILE[_b]
A, B = (-12.0, -5.0), (12.0, -5.0)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def _suolo(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


GIU = -3.15                                                 # il piano nobile sta 3,15 m sopra il terreno nel punto del luogo


def _punto(x, z, d):
    """come kit.P, ma con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z - GIU


kit.P = _punto


def terra(x, d):
    """quota del terreno del gioco, nelle misure delle foto."""
    return _suolo(x, d) + GIU


# ---- pianta --------------------------------------------------------------------------------------------------------------------------------
A0, R, C0, TE_ = 5.206, 7.516, -0.107, 0.975                # mezza facciata piatta; raggio e attacco dei fianchi curvi, e dove finiscono
XI, DW = A0 + R * math.sin(TE_), C0 - R * (1 - math.cos(TE_))   # spigolo rientrante fra curva e ala
XW, DR = 18.05, -15.10                                      # ali: spigolo di fuori e muro dietro
RR, CR = 10.0, -19.85                                       # facciata curva sul cortile: raggio e centro
XR = math.sqrt(RR * RR - (DR - CR) ** 2)
PU, PD = 1.93, -10.04                                       # portale: mezza larghezza e filo
TF, TL, TB = (2.484, -4.234), (4.802, -6.997), (2.65, -10.06)   # torretta: spigolo davanti, punta larga, spigolo dietro
Z1, Z2, Z3, Z4 = -0.455, -0.11, 0.70, 4.03                  # fascia rosa bassa, fascia bianca, riquadri
FA = ((2.84, 3.33), (3.78, 4.28))                           # fasce bianche alte
LASTRICO = 4.60
MERLI = [0.059 + 0.0640 * k for k in range(15)]             # fessure bianche nel parapetto curvo
BIF = ((0.060, 0.292), (0.732, 0.964))                      # riquadri delle bifore sulla curva (angoli)
PORTA = (0.775, 0.905)


def cu(s, t, o=0.0):
    """punto del fianco curvo: s = lato, t = angolo dal piatto, o = sporgenza."""
    return s * (A0 + (R + o) * math.sin(t)), C0 - R + (R + o) * math.cos(t)


def curva(s, ta, tb, passo=0.062):
    n = max(1, round((tb - ta) / passo))
    p = [cu(s, ta + (tb - ta) * i / n) for i in range(n + 1)]
    return p if s > 0 else p[::-1]


def retro(xa, xb, n=14):
    """facciata curva sul cortile, da xa a xb (x che cala: sinistra e destra di chi la guarda)."""
    a, b = math.asin(xa / RR), math.asin(xb / RR)
    return [(RR * math.sin(a + (b - a) * i / n), CR + RR * math.cos(a + (b - a) * i / n)) for i in range(n + 1)]


def verso(s, pl):
    """linea pensata per il lato destro (x > 0): per quello sinistro si specchia e si gira."""
    return list(pl) if s > 0 else [(-x, d) for x, d in pl[::-1]]


@contextmanager
def lato(p, q):
    """piano di lavoro sulla faccia p -> q (da sinistra a destra di chi la guarda): x = 0 in mezzo, d = 0 sul filo."""
    m, prima = scultura.su_faccia(p, q)
    yield m
    kit.frame[:] = prima


@contextmanager
def fianco(s, p, q):
    """come lato(), data la faccia del lato destro."""
    a, b = verso(s, (p, q))
    with lato(a, b) as m:
        yield m


# ---- mattoncini ----------------------------------------------------------------------------------------------------------------------------
def corso(mat, pl, z0, z1, giu=1, su=1, o=0.0, dietro=-0.35):
    """fascia d'intonaco lungo la pianta pl: dove giu/su e' 1 lo spigolo e' smussato, e fra due fasce resta un solco."""
    s, c = 0.010, 0.016
    if mat in (RO, BI):                                     # da lontano: la sola faccia, e per i parapetti anche cima e dietro
        k, n = 2 if z1 < 5.2 else 4, len(pl)
        linee = [(scultura.scosta(pl, q), z) for q, z in ((o, z0), (o, z1), (dietro, z1), (dietro, max(LASTRICO, z0)))[:k]]
        v = [kit.P(l[i][0], z, l[i][1]) for i in range(n) for l, z in linee]
        f = [[i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1] for i in range(n - 1) for j in range(k - 1)]
        if k == 4:
            f += [[0, 1, 2, 3], [(n - 1) * 4 + j for j in (3, 2, 1, 0)]]
        scultura._LONTANO.append((mat, v, f))
        mat = {RO: RF, BI: BF}[mat]
    corsa(mat, pl, ([(o - c, z0), (o, z0 + s)] if giu else [(o, z0)]) + ([(o, z1 - s), (o - c, z1)] if su else [(o, z1)]), dietro)


def fasce(pl, dove, dietro=-0.35):
    for mat, z0, z1 in dove:
        corso(mat, pl, z0, z1, dietro=dietro)


def meta(lista):
    """ogni fascia divisa in due corsi."""
    return [(m, a, b) for m, z0, z1 in lista for a, b in ((z0, (z0 + z1) / 2), ((z0 + z1) / 2, z1))]


ALTE = [(RO, Z3, FA[0][0])] + meta([(BI, *FA[0]), (RO, FA[0][1], FA[1][0])])     # poi la seconda bianca, spezzata a Z4 dai riquadri


def trapasso(mat, x, d, sez, seg=16, schiaccia=1.0):
    """capitelli e abachi: sezioni [(z, mezzo lato, quadrato 0-1)] dal tondo al quadrato."""
    v = []
    for z, r, q in sez:
        for i in range(seg):
            a = 2 * math.pi * (i + 0.5) / seg
            c, s = math.cos(a), math.sin(a)
            k = r * (1 - q + q / max(abs(c), abs(s)))
            v.append(kit.P(x + k * c, z, d + k * s * schiaccia))
    n = len(sez)
    kit.add(mat, v, [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
            + [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(n - 1) for i in range(seg)])


def ferro_cavallo(c, zc, r, zi, n=18):
    """arco a ferro di cavallo da destra a sinistra, dall'imposta zi all'imposta."""
    a0 = math.asin((zi - zc) / r)
    return [(c + r * math.cos(a), zc + r * math.sin(a)) for a in (a0 + (math.pi - 2 * a0) * i / n for i in range(n + 1))]


def trilobo(c, zi=7.68):
    """arco a tre lobi della torretta, da destra a sinistra."""
    def giro(x, z, r, a, b, n):
        return [(x + r * math.cos(math.radians(a + (b - a) * i / n)), z + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    dx = [(0.40, zi)] + giro(0.32, 7.98, 0.17, -48, 125, 8)
    su = giro(0.0, 8.30, 0.22, -40, 220, 12)
    return [(c + x, z) for x, z in dx + su + [(-x, z) for x, z in dx[::-1]]]


def arcate(x0, x1, zb, zi, centri, forma):
    """contorno di piu' arcate sopra un vano unico."""
    return [(x0, zb), (x1, zb), (x1, zi)] + [p for c in sorted(centri, reverse=True) for p in forma(c)] + [(x0, zi)]


def piana(mat, pl, d, fori=()):
    """solo per lontano: una figura piatta rivolta verso chi guarda."""
    v, f = scultura.taglia(pl, list(fori))
    f = [q if (v[q[1]][0] - v[q[0]][0]) * (v[q[2]][1] - v[q[0]][1]) - (v[q[2]][0] - v[q[0]][0]) * (v[q[1]][1] - v[q[0]][1]) > 0 else q[::-1] for q in f]
    scultura._LONTANO.append((mat, [kit.P(x, z, d) for x, z in v], f))


def scatola(mat, x0, x1, z0, z1, d0, d1, retro_=False):
    """solo per lontano: davanti, sotto, sopra e fianchi di un blocco (e il retro, per i parapetti)."""
    v = [kit.P(x, z, d) for d in (d0, d1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    scultura._LONTANO.append((mat, v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7], [2, 3, 7, 6]] + ([[3, 2, 1, 0]] if retro_ else [])))


def spezza(pl, passo):
    """linea chiusa con punti almeno ogni passo."""
    out = []
    for a, b in zip(pl, pl[1:] + pl[:1]):
        n = max(1, math.ceil(math.dist(a, b) / passo))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out


def pavimento(bordo, zf, sotto, mat, passo=1.6, buchi=(), linee=(), dove=None):
    """suolo che segue zf(x, d) dentro un contorno in pianta: solidi chiusi, uno per materiale (dove(x, d) sceglie fra i materiali di mat)."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    giri = [spezza(list(g), passo) for g in (bordo, *buchi)]
    pt, lati = [], []
    for g in giri:
        o = len(pt)
        pt += [Vector(p) for p in g]
        lati += [(o + i, o + (i + 1) % len(g)) for i in range(len(g))]
    for a, b in linee:
        o = len(pt)
        pt += [Vector(a), Vector(b)]
        lati.append((o, o + 1))
    xs, ds = [p[0] for p in giri[0]], [p[1] for p in giri[0]]
    if not linee:
        for i in range(int((max(xs) - min(xs)) / passo)):
            for j in range(int((max(ds) - min(ds)) / passo)):
                p = (min(xs) + (i + 0.5) * passo, min(ds) + (j + 0.5) * passo)
                if scultura._dentro(p, giri[0]) and min(math.dist(p, q) for g in giri for q in g) > passo * 0.45:
                    pt.append(Vector(p))
    v, _, f, _, _, _ = delaunay_2d_cdt(pt, lati, [], 0, 1e-5)
    v = [tuple(p) for p in v]
    parti = {}
    for t in f:
        c = (sum(v[i][0] for i in t) / 3, sum(v[i][1] for i in t) / 3)
        if scultura._dentro(c, giri[0]) and not any(scultura._dentro(c, g) for g in giri[1:]):
            parti.setdefault(mat if dove is None else mat[dove(*c)], []).append(list(t))
    for m, tri in parti.items():
        usati = sorted({i for t in tri for i in t})
        ix = {i: k for k, i in enumerate(usati)}
        n = len(usati)
        w = [kit.P(v[i][0], zf(*v[i]), v[i][1]) for i in usati] + [kit.P(v[i][0], zf(*v[i]) - sotto, v[i][1]) for i in usati]
        orli = {(a, b) for t in tri for a, b in zip(t, t[1:] + t[:1])}
        kit.add(m, w, [[ix[i] for i in t] for t in tri] + [[ix[i] + n for i in t[::-1]] for t in tri]
                + [[ix[b], ix[a], ix[a] + n, ix[b] + n] for a, b in orli if (b, a) not in orli])


# ---- bifore --------------------------------------------------------------------------------------------------------------------------------
def colonnina(x, d, z0, z1, r):
    """colonnina con base, collarino, capitello e abaco: z1 = sopra l'abaco."""
    h = z1 - z0
    scatola(ST, x - r, x + r, z0, z1 - 0.13, d - r, d + r), scatola(ST, x - 2.2 * r, x + 2.2 * r, z1 - 0.13, z1, d - 2 * r, d + 2.2 * r)
    box(SF, x - 1.7 * r, x + 1.7 * r, z0, z0 + 0.06, d - 1.7 * r, d + 1.7 * r)
    kit.lathe(SF, x, d, z0 + 0.06, [(0.0, 1.55 * r), (0.035, 1.6 * r), (0.055, 1.2 * r), (0.09, r), (h - 0.42, 0.94 * r), (h - 0.41, 1.25 * r), (h - 0.385, 1.25 * r), (h - 0.375, 0.98 * r)], seg=10)
    trapasso(SF, x, d, [(z1 - 0.32, r, 0), (z1 - 0.24, 1.25 * r, 0.1), (z1 - 0.13, 1.75 * r, 0.6), (z1 - 0.09, 1.9 * r, 0.9), (z1 - 0.085, 2.25 * r, 1), (z1, 2.35 * r, 1)], seg=12)


def bifora(w, d0, z1=Z4, x=0.0):
    """riquadro incassato con le due finestre strette, tre colonnine, due archetti ciechi a ferro di cavallo, l'occhio e la chiglia incisa."""
    fondo, zt = d0 - 0.28, 2.66
    arch = [ferro_cavallo(x + s * 0.40, 2.93, 0.30, 2.71, 14) for s in LAT]
    oc = [(x + 0.16 * math.cos(2 * math.pi * k / 14), 3.46 + 0.16 * math.sin(2 * math.pi * k / 14)) for k in range(14)]
    solido(RO, rett(x - w, x + w, Z3, z1), [(rett(x - 0.845, x + 0.845, 0.76, zt), fondo), (arch[0], d0 - 0.17), (arch[1], d0 - 0.17), (oc, d0 - 0.15)], d0 - 0.36, d0)
    for a in arch:
        prisma(ST, a, d0 - 0.175, d0 - 0.165)
    prisma(OM, oc, d0 - 0.155, d0 - 0.145)
    for s in LAT:                                           # finestre: telaio blu, vetro scuro, la tenda da fuori
        a, b = tra(s, 0.05, 0.80)
        giro = [(a, 0.76), (b, 0.76), (b, zt - 0.10), (b - 0.10, zt), (a + 0.10, zt), (a, zt - 0.10)]
        dentro = [(a + 0.045, 0.82), (b - 0.045, 0.82), (b - 0.045, zt - 0.13), (b - 0.12, zt - 0.05), (a + 0.12, zt - 0.05), (a + 0.045, zt - 0.13)]
        solido(BQ, [(x + p, z) for p, z in giro], [([(x + p, z) for p, z in dentro], None)], fondo, fondo + 0.05)
        prisma(VE, [(x + p, z) for p, z in giro], fondo, fondo + 0.015)
        a, b = tra(s, 0.44, 0.755)
        prisma(TD, [(x + a, 0.82), (x + b, 0.82), (x + b, 2.53), (x + (a if s > 0 else b), 2.61) if s < 0 else (x + b - 0.08, 2.61), (x + a, 2.61)], fondo + 0.015, fondo + 0.022)
    for c in (-0.775, 0.0, 0.775):
        colonnina(x + c, d0 - 0.115, 0.76, zt, 0.056)
    for s in LAT:
        p = [(0.86, 2.68), (0.855, 2.95), (0.80, 3.18), (0.68, 3.40), (0.50, 3.57), (0.30, 3.67), (0.13, 3.77), (0.045, 3.87), (0.0, 3.99)]
        nastro(RS, [(x + s * a, z) for a, z in p], 0.020, d0 - 0.01, d0 + 0.004)


# ---- corpo: davanti ------------------------------------------------------------------------------------------------------------------------
def corno(mat, pl, z0, zp, alza, dietro=-0.25):
    """parapetto che a ogni spigolo sale a punta: pl = tre punti, quello in mezzo e' lo spigolo."""
    onda(mat, pl, [(0.0, z0, 0.0), (0.0, zp, 1.0)], [0.0, alza, 0.0], dietro)


def fronte():
    bianca = meta([(BI, *FA[1])])
    for s in LAT:
        # facciata piatta di fianco alla loggia
        pl = [tuple(p) for p in verso(s, [(2.85, 0.0), (A0, 0.0)])]
        fasce(pl, [(RO, Z1, Z2), (BI, Z2, Z3)])
        corso(RO, pl, Z3, 2.77, su=0)
        pl = verso(s, [(3.02, 0.0), (A0, 0.0)])
        corso(RO, pl, 2.77, FA[0][0], giu=0)
        fasce(pl, ALTE[1:] + bianca)
        # fianco curvo: sotto e sopra i riquadri gira intero
        tutto = curva(s, 0.0, TE_)
        fasce(tutto, [(RO, Z1, Z2), (BI, Z2, Z3)])
        corso(BI, tutto, Z4, FA[1][1], giu=0)
        corso(RO, tutto, FA[1][1], 4.70, su=0)
        for ta, tb in ((BIF[0][1], BIF[1][0]), (BIF[1][1], TE_)):
            fasce(curva(s, ta, tb), ALTE)
            corso(BI, curva(s, ta, tb), FA[1][0], Z4, su=0)
        # lesena bianca a righe rosa dove il piatto finisce
        corso(BI, curva(s, 0.0, BIF[0][0]), Z3, Z4, su=0)
        with fianco(s, cu(1, 0.0), cu(1, BIF[0][0])):
            for c in (-0.12, 0.09):
                box(RO, c - 0.035, c + 0.035, Z3 + 0.02, 4.68, -0.05, 0.010)
        for ta, tb in BIF:
            with fianco(s, cu(1, ta), cu(1, tb)) as m:
                bifora(m, -0.06)
        # merli del parapetto curvo
        corso(BI, tutto, 4.70, 5.27, giu=0, su=0, o=-0.05, dietro=-0.28)
        giri = [0.0] + MERLI + [TE_]
        for k, (ta, tb) in enumerate(zip(giri, giri[1:])):
            a, b = ta + (0.0085 if k else 0.0), tb - (0.0085 if k < len(MERLI) else 0.0)
            corso(RO, curva(s, a, b), 4.70, 5.325, giu=0, dietro=-0.28)
    pl = [(-A0, 0.0), (A0, 0.0)]
    fasce([(-2.85, 0.0), (2.85, 0.0)], [(RO, Z1, Z2)])
    corso(RO, pl, 4.75, 5.40, giu=0, dietro=-0.30)
    for s in LAT:
        corso(RO, verso(s, [(3.02, 0.0), (A0, 0.0)]), FA[1][1], 4.75, su=0)


LOBI = [(2.85, 2.77), (2.70, 3.20), (2.60, 3.50), (2.44, 3.77), (2.24, 4.0), (2.0, 4.2), (1.77, 4.37), (1.49, 4.48), (1.19, 4.55), (0.89, 4.57), (0.0, 4.57)]


def lungo_arco(punti, n):
    """n punti a passo uguale lungo una spezzata: (x, z, direzione, passo)."""
    lun = [0.0]
    for a, b in zip(punti, punti[1:]):
        lun.append(lun[-1] + math.dist(a, b))
    out = []
    for k in range(n):
        q = lun[-1] * (k + 0.5) / n
        i = min(len(punti) - 2, max(j for j in range(len(lun)) if lun[j] <= q))
        t = (q - lun[i]) / (lun[i + 1] - lun[i])
        (xa, za), (xb, zb) = punti[i], punti[i + 1]
        out.append((xa + (xb - xa) * t, za + (zb - za) * t, math.atan2(zb - za, xb - xa), lun[-1] / n))
    return out


LC, LRG, LZ, LI_ = (-1.564, 0.0, 1.564), 0.65, 3.31, 2.81    # loggia: centri, raggio, quota dei centri, imposta
LD = -0.16                                                  # piano degli archi


def loggia():
    # bordo a ventisei lobi, che sporge sull'incasso bianco
    filo = LOBI + [(-x, z) for x, z in LOBI[-2::-1]]
    onde = []
    for x, z, a, p in lungo_arco(filo, 26):
        r = p * 0.46
        ca, sa = math.cos(a), math.sin(a)                   # si va da destra a sinistra: dentro e' a sinistra
        onde += [(x - ca * r * math.cos(t) - sa * r * 0.95 * math.sin(t), z - sa * r * math.cos(t) + ca * r * 0.95 * math.sin(t)) for t in (math.pi * k / 6 for k in range(7))]
    prisma(RO, [(3.02, 2.77), (2.85, 2.77)] + onde + [(-2.85, 2.77), (-3.02, 2.77), (-3.02, 4.75), (3.02, 4.75)], -0.30, 0.0)
    # lastra bianca con i tre archi
    forma = lambda c: ferro_cavallo(c, LZ, LRG, LI_, 20)
    solido(ST, rett(-2.90, 2.90, Z2, 4.72), [(arcate(-2.33, 2.33, 0.0, LI_, LC, forma), None)], -0.76, LD)
    rilievi_loggia()
    for c in (-0.782, 0.782):
        d = -0.46
        box(SF, c - 0.17, c + 0.17, 0.0, 0.07, d - 0.17, d + 0.17)
        kit.lathe(SF, c, d, 0.07, [(0.0, 0.165), (0.04, 0.17), (0.075, 0.15), (0.09, 0.125), (0.12, 0.135), (0.15, 0.118), (1.0, 0.115), (1.86, 0.108), (1.87, 0.135), (1.90, 0.14), (1.925, 0.125)], seg=20)
        kit.cyl(SF, c, d, 1.98, 2.28, 0.122, 0.128, seg=20)
        trapasso(SF, c, d, [(2.27, 0.128, 0), (2.30, 0.145, 0), (2.36, 0.150, 0.2), (2.47, 0.185, 0.75), (2.60, 0.192, 0.95), (2.64, 0.192, 1)], seg=20)
        trapasso(SF, c, d, [(2.63, 0.200, 1), (2.67, 0.215, 1), (2.70, 0.250, 1), (2.725, 0.335, 1), (2.81, 0.340, 1)], seg=20)
        capitello_fine(c, d)
        scatola(ST, c - 0.115, c + 0.115, 0.0, 2.30, d - 0.115, d + 0.115), scatola(ST, c - 0.18, c + 0.18, 2.30, 2.66, d - 0.18, d + 0.18), scatola(ST, c - 0.32, c + 0.32, 2.66, 2.81, d - 0.30, d + 0.32)
    for s in LAT:                                           # mensole pensili ai lati
        trapasso(SF, s * 2.33, -0.46, [(2.26, 0.02, 0.4), (2.31, 0.07, 0.6), (2.36, 0.08, 1), (2.365, 0.12, 1), (2.44, 0.13, 1), (2.445, 0.175, 1), (2.64, 0.192, 1), (2.67, 0.215, 1), (2.70, 0.250, 1), (2.725, 0.335, 1),
                                               (2.81, 0.340, 1)], seg=16)
        scatola(ST, *sorted((s * 2.33 - 0.17, s * 2.33 + 0.17)), 2.40, 2.68, -0.63, -0.30), scatola(ST, *sorted((s * 2.33 - 0.32, s * 2.33 + 0.32)), 2.68, 2.81, -0.70, -0.16)
    # vetri delle lunette, traversa, ringhiera, stanza
    for c in LC:
        prisma(VL, ferro_cavallo(c, LZ, LRG + 0.03, LI_ - 0.02, 16), -0.73, -0.70)
    box(BQ, -2.33, 2.33, 2.73, 2.84, -0.745, -0.665)
    piana(BQ, rett(-2.33, 2.33, 2.73, 2.84), -0.665)
    ringhiera()
    box(PV, -2.36, 2.36, -0.15, 0.0, -4.2, -0.02)
    solido(OC, rett(-2.45, 2.45, -0.1, 4.3), [([(-0.72, 0.0), (0.72, 0.0), (0.72, 1.85)] + [(0.72 * math.cos(t), 1.85 + 0.42 * math.sin(t)) for t in (math.pi * k / 10 for k in range(1, 10))] + [(-0.72, 1.85)], None)], -4.25, -4.05)
    box(BU, -0.9, 0.9, -0.05, 2.5, -4.35, -4.27)
    box(VL, -0.16, 0.10, 0.55, 1.75, -4.27, -4.262)
    box(OC, -2.45, 2.45, 4.25, 4.35, -4.2, -0.7)
    for s in LAT:
        box(OC, *tra(s, 2.33, 2.45), -0.1, 4.3, -4.2, -0.75)
        box(BU, *tra(s, 2.322, 2.335), 0.0, 2.10, -2.95, -2.10)
        box(OM, *tra(s, 2.316, 2.335), 0.0, 2.18, -3.03, -2.95), box(OM, *tra(s, 2.316, 2.335), 0.0, 2.18, -2.10, -2.02), box(OM, *tra(s, 2.316, 2.335), 2.10, 2.18, -3.0, -2.05)
    box(VL, -2.335, -2.322, 1.20, 1.85, -1.55, -1.25)


def capitello_fine(c, d):
    """rete sul collarino e foglioline sul capitello."""
    for k in range(9):
        for v in LAT:
            a = 2 * math.pi * k / 9
            pt = [(a + v * 0.70 * t, 1.99 + 0.28 * t) for t in (0.0, 0.5, 1.0)]
            for (p, zp), (q, zq) in zip(pt, pt[1:]):
                tube(SF, (c + 0.126 * math.cos(p), zp, d + 0.126 * math.sin(p)), (c + 0.126 * math.cos(q), zq, d + 0.126 * math.sin(q)), 0.009, seg=4)
    for i in range(4):
        co, si = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2)
        for u, z, r in ((-0.10, 2.545, 0.040), (0.0, 2.565, 0.040), (0.10, 2.545, 0.040), (-0.05, 2.44, 0.036), (0.05, 2.44, 0.036)):
            f = 0.186 if z > 2.5 else 0.166
            x, y = c + f * co - u * si, d + f * si + u * co
            kit.lathe(SF, x, y, z - r, [(r * (1 - math.cos(t)), r * math.sin(t)) for t in (math.pi * j / 4 for j in range(1, 4))], seg=6)


def rilievi_loggia():
    """ghiere intrecciate con sette borchie per arco, stelle nei pennacchi, losanghe sulle spalle."""
    a, b = LD - 0.02, LD + 0.022
    for i, c in enumerate(LC):
        lo, hi = (-38 if i == 2 else 24), (218 if i == 0 else 156)
        ang = lambda g, r: (c + r * math.cos(math.radians(g)), LZ + r * math.sin(math.radians(g)))
        n = 30
        nastro(SF, [ang(lo + (hi - lo) * k / n, LRG + 0.028) for k in range(n + 1)], 0.030, a, b)
        nastro(SF, [ang(lo + (hi - lo) * k / n, LRG + 0.205 + 0.012 * (k % 2)) for k in range(n + 1)], 0.026, a, b)
        m = round((hi - lo) / 7.5)
        for f in LAT:
            nastro(SF, [ang(lo + (hi - lo) * k / m, LRG + 0.117 + f * 0.068 * (1 if k % 2 else -1)) for k in range(m + 1)], 0.026, a, b + (0.006 if f > 0 else 0.0))
        for g in range(0, 181, 30):
            if (g == 0 and i < 2) or (g == 180 and i == 0) or 0 < g < 180 or (g == 0 and i == 2):
                x, z = ang(g, LRG + (0.132 if g in (0, 180) else 0.117))
                tornito(SF, x, z, [(0.0, LD - 0.02), (0.075, LD - 0.02), (0.075, LD + 0.02), (0.060, LD + 0.055), (0.030, LD + 0.075), (0.0, LD + 0.080)], seg=12)
    for c in (-0.782, 0.782):                               # pennacchi: rete a losanghe
        for s in LAT:
            nastro(SF, [(c + s * 0.29, LI_ + 0.02), (c + s * 0.17, LI_ + 0.17), (c + s * 0.12, LI_ + 0.36)], 0.028, a, b)
            nastro(SF, [(c + s * 0.27, LI_ + 0.03), (c, LI_ + 0.22), (c - s * 0.11, LI_ + 0.36)], 0.026, a, b + 0.004)
            nastro(SF, [(c + s * 0.13, LI_ + 0.03), (c - s * 0.10, LI_ + 0.24)], 0.024, a, b + 0.002)
            nastro(SF, [(c + s * 0.10, LI_ + 0.62), (c, LI_ + 0.80), (c + s * 0.05, LI_ + 0.98)], 0.024, a, b)
    for s in LAT:                                           # losanghe incise sulle spalle dell'incasso
        x0, x1 = 2.42, 2.78
        for z0, z1, m in ((0.20, 1.00, 2), (1.12, 2.62, 4)):
            for x in (x0, x1):
                nastro(SU, [(s * x, z0), (s * x, z1)], 0.012, a, LD + 0.004)
            for k in range(m):
                h = (z1 - z0) / m
                nastro(SU, [(s * x0, z0 + h * (k + 0.5)), (s * (x0 + x1) / 2, z0 + h * k), (s * x1, z0 + h * (k + 0.5)), (s * (x0 + x1) / 2, z0 + h * (k + 1)), (s * x0, z0 + h * (k + 0.5))], 0.012, a, LD + 0.004)


def ringhiera():
    """nove pannelli di ferro blu: due fregi a losanghe e le bacchette in mezzo."""
    d, n, w = -0.235, 9, 4.62
    box(BL, -2.33, 2.33, 0.915, 0.955, d - 0.028, d + 0.028)
    box(BL, -2.33, 2.33, 0.045, 0.075, d - 0.015, d + 0.015)
    p = w / n
    for k in range(n + 1):
        x = -w / 2 + p * k
        box(BL, x - 0.017, x + 0.017, 0.0, 0.92, d - 0.017, d + 0.017)
    for k in range(n):
        c = -w / 2 + p * (k + 0.5)
        for z0, z1 in ((0.735, 0.905), (0.085, 0.255)):
            box(BE, c - 0.20, c + 0.20, z0 - 0.007, z0 + 0.007, d - 0.008, d + 0.008), box(BE, c - 0.20, c + 0.20, z1 - 0.007, z1 + 0.007, d - 0.008, d + 0.008)
            for q in (-0.10, 0.10):
                zc = (z0 + z1) / 2
                nastro(BE, [(c + q - 0.095, zc), (c + q, z1), (c + q + 0.095, zc), (c + q, z0), (c + q - 0.095, zc)], 0.018, d - 0.007, d + 0.007)
                nastro(BE, [(c + q - 0.045, zc), (c + q, zc + 0.045), (c + q + 0.045, zc), (c + q, zc - 0.045), (c + q - 0.045, zc)], 0.014, d - 0.007, d + 0.007)
        for q in (-0.20, -0.10, 0.0, 0.10, 0.20):
            zs = (0.0, 0.92) if abs(q) > 0.15 else (0.25, 0.74)
            box(BE, c + q - 0.008, c + q + 0.008, *zs, d - 0.008, d + 0.008)
            piana(BL, rett(c + q - 0.010, c + q + 0.010, 0.06, 0.92), d)


# ---- ali -----------------------------------------------------------------------------------------------------------------------------------
TRI = [(0.028, 5.20), (0.028, 4.94), (0.050, 4.90), (0.100, 4.875), (0.165, 4.885), (0.185, 4.83), (0.155, 4.78), (0.095, 4.755), (0.050, 4.70), (0.0, 4.645)]
FES = [(0.0, 5.225), (0.040, 5.205), (0.048, 5.165), (0.036, 5.13), (0.017, 5.115), (0.017, 4.71), (0.030, 4.69), (0.0, 4.655)]


def traforo(x, mezzo):
    return [(x + a, z) for a, z in mezzo] + [(x - a, z) for a, z in mezzo[::-1] if a > 1e-6]


def fregio(x0, x1, n):
    """parapetto rosa con n trafori a trifoglio e in mezzo le feritoie con la pallina: si vede il cielo."""
    p = 0.852
    c = [(x0 + x1) / 2 + p * (k - (n - 1) / 2) for k in range(n)]
    fori = [traforo(x, TRI) for x in c] + [traforo(x + p / 2, FES) for x in c[:-1]]
    solido(RT, rett(x0, x1, 4.58, 5.28), [(f, None) for f in fori], -0.20, -0.02)
    scatola(RO, x0, x1, 4.58, 5.28, -0.20, -0.02, True)
    for f, m in [(x, TRI) for x in c] + [(x + p / 2, FES) for x in c[:-1]]:
        q = [m[0], m[3], m[5], m[-1]] if m is TRI else [m[2], m[-2]]
        piana(OM, [(f + a, z) for a, z in q] + [(f - a, z) for a, z in q[::-1] if a > 1e-6], -0.012)


def ali():
    for s in LAT:
        basso = verso(s, [(XI, DW), (XW, DW), (XW, DR)])
        fasce(basso, [(RO, Z1, Z2), (BI, Z2, Z3)])
        corso(BI, basso, Z4 - 0.03, 4.58, giu=0, su=0)
        # davanti: lesene bianche e pannello rosa incassato con la bifora
        q0, q1, xb = 12.35, 17.35, 14.85
        corso(BI, verso(s, [(XI, DW), (q0, DW)]), Z3, 4.0, su=0)
        corso(BI, verso(s, [(q1, DW), (XW, DW), (XW, DW - 0.72)]), Z3, 4.0, su=0)
        with fianco(s, (XI, DW), (XW, DW)):
            c = (XI + XW) / 2
            m = 0.875
            box(RO, *tra(s, q0 - c - 0.05, xb - m - c), Z3 - 0.02, 4.02, -0.40, -0.05)
            box(RO, *tra(s, xb + m - c, q1 - c + 0.05), Z3 - 0.02, 4.02, -0.40, -0.05)
            bifora(m, -0.10, 4.0, s * (xb - c))
            fregio(*tra(s, q0 - c, q1 - c), 6)
        # fianco: due bifore (stimato)
        corso(BI, verso(s, [(XW, DR + 0.72), (XW, DR), (XW - 0.72, DR)]), Z3, 4.0, su=0)
        with fianco(s, (XW, DW), (XW, DR)) as h:
            m = 0.875
            x0 = -h + 0.72
            for a, b in ((x0 - 0.05, -2.45 - m), (-2.45 + m, 2.45 - m), (2.45 + m, -x0 + 0.05)):
                box(RO, a, b, Z3 - 0.02, 4.02, -0.40, -0.05)
            for x in (-2.45, 2.45):
                bifora(m, -0.10, 4.0, x)
            fregio(x0, -x0, 12)
        # corni agli spigoli del parapetto
        corno(BI, verso(s, [(q1, DW), (XW, DW), (XW, DW - 0.72)]), 4.58, 5.30, 0.24)
        corno(BI, verso(s, [(XW, DR + 0.72), (XW, DR), (XW - 0.72, DR)]), 4.58, 5.30, 0.24)
        corno(BI, verso(s, [cu(1, TE_ - 0.055), (XI, DW), (q0, DW)]), 4.58, 5.30, 0.20)
        # dietro
        pl = verso(s, [(XW - 0.02, DR), (XR, DR)])
        fasce(pl, [(RO, -1.35, -0.31), (BI, -0.31, Z3)])
        corso(BI, verso(s, [(XW - 0.72, DR), (XW - 2.6, DR)]), Z3, 4.0, su=0), corso(BI, verso(s, [(XR + 2.6, DR), (XR, DR)]), Z3, 4.0, su=0)
        with fianco(s, (XW, DR), (XR, DR)) as h:
            m = 0.875
            a, b = tra(s, -h + 2.6, h - 2.6)
            c = (a + b) / 2
            box(BI, a - 0.02, c - m, Z3, 4.0, -0.35, 0.0), box(BI, c + m, b + 0.02, Z3, 4.0, -0.35, 0.0)
            bifora(m, -0.06, 4.0, c)
        corso(BI, pl, 4.0, 5.30, giu=0, dietro=-0.25)
    davanti = [(-XW + 0.1, DW - 0.1), (-XI, DW - 0.1)] + [cu(-1, 0.03 + (TE_ - 0.08) * k / 9, -0.18) for k in range(9, -1, -1)] + [(-A0, -0.2), (A0, -0.2)] + [cu(1, 0.03 + (TE_ - 0.08) * k / 9, -0.18) for k in range(10)] + [(XI, DW - 0.1), (XW - 0.1, DW - 0.1)]
    dietro = [(XW - 0.1, DR + 0.1), (XR, DR + 0.1)] + [(x, d + 0.12) for x, d in retro(XR, -XR, 18)] + [(-XR, DR + 0.1), (-XW + 0.1, DR + 0.1)]
    lastra(LA, davanti + dietro, LASTRICO - 0.25, LASTRICO)
    for s in LAT:                                           # cordoli bassi sul lastrico, come nelle foto aeree
        box(LA, *tra(s, 5.2, XW - 0.3), LASTRICO, LASTRICO + 0.12, -8.15, -7.90)


# ---- torretta ------------------------------------------------------------------------------------------------------------------------------
TX = (-1.23, 0.0, 1.23)


def trifora(x0, zb, giu=4.62):
    """tre archi trilobati su quattro colonnine, vetri dietro, ghiera di conci chiari; x0 = mezza larghezza del campo rosa."""
    fuori = lambda c: [(c + 0.605 * math.cos(a), 8.03 + 0.605 * math.sin(a)) for a in (math.radians(-35 + 250 * k / 18) for k in range(19))]
    solido(RO, rett(-x0, x0, giu, 8.755), [(arcate(-1.90, 1.90, zb, 7.68, TX, fuori), None)], -0.42, -0.02)
    for c in TX:
        prisma(ST, fuori(c) + trilobo(c)[::-1], -0.40, 0.012)
        for g in (-14, 14, 42, 68, 112, 138, 166, 194):     # giunti dei conci
            a = math.radians(g)
            r0 = 0.52 if g < 30 or g > 150 else 0.47 if g < 60 or g > 120 else 0.53
            nastro(SU, [(c + r0 * math.cos(a), 8.03 + r0 * math.sin(a)), (c + 0.60 * math.cos(a), 8.03 + 0.60 * math.sin(a))], 0.012, 0.0, 0.016)
    box(BU, -1.95, 1.95, zb - 0.05, 8.60, -0.50, -0.44)
    box(VE, -1.92, 1.92, zb, 8.58, -0.44, -0.36)
    box(BQ, -1.92, 1.92, 7.42, 7.60, -0.37, -0.30)
    piana(BQ, rett(-1.92, 1.92, 7.42, 7.60), -0.30)
    for c in TX:
        for x in (c - 0.55, c + 0.55, c + 0.02):
            box(BQ, x - 0.022, x + 0.022, zb, 7.45, -0.37, -0.32)
        for a, b in ((c - 0.52, c - 0.14), (c + 0.24, c + 0.52)):
            box(TD, a, b, zb + 0.05, 7.42, -0.365, -0.352)
    for x in (-1.845, -0.615, 0.615, 1.845):
        colonnina(x, -0.13, zb, 7.69, 0.078)


def merli_torre(x0):
    """parapetto con le fessure moresche: larghe in cima, a gradini, e un buco tondo in fondo."""
    c = [0.506 * (k - 3.5) for k in range(8)]
    pt = [(-x0, 9.34), (x0, 9.34), (x0, 9.98)]
    for x in c[::-1]:
        pt += [(x + 0.085, 9.98), (x + 0.085, 9.86), (x + 0.060, 9.84), (x + 0.060, 9.72), (x + 0.036, 9.70), (x + 0.036, 9.535), (x + 0.055, 9.505), (x + 0.040, 9.455), (x, 9.44),
               (x - 0.040, 9.455), (x - 0.055, 9.505), (x - 0.036, 9.535), (x - 0.036, 9.70), (x - 0.060, 9.72), (x - 0.060, 9.84), (x - 0.085, 9.86), (x - 0.085, 9.98)]
    prisma(RT, pt + [(-x0, 9.98)], -0.24, -0.02)
    scatola(RO, -x0, x0, 9.34, 9.60, -0.24, -0.02, True)
    for a, b in zip([-x0 - 0.085] + c, c + [x0 + 0.085]):
        scatola(RO, a + 0.085, b - 0.085, 9.60, 9.98, -0.24, -0.02, True)


def lungo(p, q, t):
    n = math.dist(p, q)
    return p[0] + (q[0] - p[0]) * t / n, p[1] + (q[1] - p[1]) * t / n


def torretta():
    x0 = 1.90
    F, G, H = TF, TL, TB
    spec = lambda p: (-p[0], p[1])
    esa = [spec(H), spec(G), spec(F), F, G, H]              # da sinistra a destra girando davanti
    for m, z0, z1, o in ((BI, 8.755, 9.34, 0.0),):
        for a, b in zip(esa, esa[1:] + esa[:1]):
            corso(m, [a, b], z0, z1, giu=0, su=0, o=o, dietro=-0.3)
    for a, b, giu in ((spec(F), F, 4.62), (H, spec(H), 5.70)):      # davanti e dietro
        with lato(a, b):
            trifora(x0, 5.72, giu)
            merli_torre(x0)
            for s in LAT:
                box(BI, *tra(s, 2.10, 2.26), max(4.7, giu - 0.32), 9.34, -0.1, 0.035)
    for s in LAT:
        for (a, b, c), z1, giu in ((((x0, F[1]), F, lungo(F, G, 0.42)), 0.26, 4.4), ((lungo(G, F, 0.45), G, lungo(G, H, 0.45)), 0.10, 4.4), ((lungo(H, G, 0.45), H, (x0, H[1])), 0.24, 5.36)):
            pl = verso(s, (a, b, c))
            corso(BI, pl, giu, 8.755, giu=0, su=0, dietro=-0.35)
            corno(BI, pl, 9.34, 9.98, z1, -0.26)
        # lato obliquo davanti: campo rosa sotto la scala e un altro sopra, parapetto col varco del pianerottolo
        corso(BI, verso(s, (lungo(F, G, 0.42), lungo(G, F, 0.45))), 4.4, 8.755, giu=0, su=0, o=-0.004)
        corso(RO, verso(s, (lungo(F, G, 0.80), lungo(G, F, 0.45))), 9.34, 9.95, giu=0, o=-0.02, dietro=-0.24)
        with fianco(s, F, G) as h:
            q = lambda l: [(s * (a - h), z) for a, z in l]
            prisma(RO, q([(0.50, 4.6), (3.12, 4.6), (3.12, 6.85), (0.82, 8.50), (0.50, 8.50)]), -0.05, 0.010)
            prisma(RO, q([(1.50, 8.60), (3.12, 8.52), (3.12, 7.44)]), -0.05, 0.010)
            scalini(q, h)
        # lato obliquo dietro
        corso(BI, verso(s, (lungo(G, H, 0.45), lungo(H, G, 0.45))), 4.4, 8.755, giu=0, su=0, o=-0.004)
        corso(RO, verso(s, (lungo(G, H, 0.45), lungo(H, G, 0.45))), 9.34, 9.95, giu=0, o=-0.02, dietro=-0.24)
        with fianco(s, G, H) as h:
            q = lambda l: [(s * (a - h), z) for a, z in l]
            prisma(RO, q([(0.55, 6.62), (0.55, 8.50), (3.25, 8.50), (3.25, 4.75)]), -0.05, 0.010)
            seconda(q, h)
    lastra(LA, [(x * 0.95, -7.0 + (d + 7.0) * 0.95) for x, d in esa], 9.05, 9.25)


SCALA = (0.80, 0.247, 9.08, 0.174)                          # dove comincia la scala lungo il muro, pedata, quota del pianerottolo, alzata
SBALZO = 0.62


def scalini(q, h):
    """prima rampa: pianerottolo accanto allo spigolo davanti e gradini di pietra infissi nel muro, col sottoscala a denti."""
    x0, p, z, a = SCALA
    blocco = lambda u, v, z0, z1: prisma(BI, q([(u, z0), (v, z0), (v, z1), (u, z1)]), -0.05, SBALZO)
    blocco(-0.03, x0, z - 0.30, z)
    for k in range(1, 12):
        blocco(x0 + p * (k - 1) - 0.02, x0 + p * k + 0.05, z - a * k - 0.20, z - a * k)


def seconda(q, h):
    """seconda rampa sul lato dietro, fino al lastrico (stimata: nelle foto se ne vede solo la cima)."""
    x0, p, z, a = SCALA
    z -= a * 12
    prisma(BI, q([(-0.32, z - 0.22), (0.25, z - 0.22), (0.25, z), (-0.32, z)]), -0.05, SBALZO)
    for k in range(1, 14):
        if z - a * k > LASTRICO + 0.05:
            prisma(BI, q([(0.25 + p * (k - 1) - 0.02, z - a * k - 0.20), (0.25 + p * k + 0.05, z - a * k - 0.20), (0.25 + p * k + 0.05, z - a * k), (0.25 + p * (k - 1) - 0.02, z - a * k)]), -0.05, SBALZO)


# ---- facciata sul cortile ------------------------------------------------------------------------------------------------------------------
FRET = [(BI, -1.35, 0.10), (BI, 0.10, 0.66), (RO, 0.66, 2.41)] + meta([(BI, 2.41, 3.06), (RO, 3.06, 3.65), (BI, 3.65, 4.24), (RO, 4.24, 4.82)]) + [(BI, 4.82, 5.40)]
PR, PQ_, PZ, PI_ = 1.093, 1.566, 2.93, 2.38                 # arco del portale: raggi, quota del centro, imposta


def cortile_facciata():
    for s in LAT:
        pl = retro(XR, PU, 14) if s > 0 else retro(-PU, -XR, 14)
        fasce(pl, FRET[:-1], dietro=-0.30)
        corso(BI, pl, 4.82, 5.40, su=0, dietro=-0.30)
        # lesena rosa accanto allo spigolo, e i giunti verticali del campo rosa
        with lato(*((retro(XR - 0.05, XR - 0.45, 1)) if s > 0 else retro(-XR + 0.45, -XR + 0.05, 1))) as m:
            box(RO, -m, m, 0.66, 5.38, -0.1, 0.03)
        for x in np.linspace(2.7, 8.0, 8):
            d = CR + math.sqrt(RR * RR - x * x)
            with lato((s * x + 0.05, d + 0.05 * s * x / (d - CR) * -1), (s * x - 0.05, d + 0.05 * s * x / (d - CR))):
                box(RS, -0.006, 0.006, 0.67, 2.40, -0.05, 0.004)
        lampada(s)
    corso(BI, [(2.62, PD - 0.02), (PU - 0.05, PD - 0.02)], 4.8, 5.40, giu=0, su=0), corso(BI, [(-PU + 0.05, PD - 0.02), (-2.62, PD - 0.02)], 4.8, 5.40, giu=0, su=0)
    with lato((PU, PD), (-PU, PD)):
        portale()
        # campo rosa sopra il portale, coi tre riquadri fra i pilastrini
        solido(RO, rett(-PU, PU, 4.515, 5.72), [(rett(c - 0.44, c + 0.44, 4.74, 5.62), -0.07) for c in TX], -0.30, 0.0)
        for c in TX:
            box(BI, c - 0.445, c + 0.445, 4.735, 5.625, -0.10, -0.064)
        box(RO, -PU - 0.02, PU + 0.02, 4.50, 4.56, -0.1, 0.055)
        box(BI, -PU, PU, 5.68, 5.74, -0.1, 0.045)


def portale():
    # campo rosa attorno all'arco
    forma = ferro_cavallo(0.0, PZ, PQ_, PI_, 28)
    prisma(RO, [(PU, PI_)] + [(PU, 4.52), (-PU, 4.52), (-PU, PI_)] + forma[::-1], -0.30, 0.0)
    # ghiera di quindici conci
    a0 = math.degrees(math.asin((PI_ - PZ) / PR))
    b0 = math.degrees(math.asin((PI_ - PZ) / PQ_))
    n = 15
    g = lambda k, e: math.radians(e + (180 - 2 * e) * k / n)
    pt = lambda r, a: (r * math.cos(a), PZ + r * math.sin(a))
    prisma(BI, ferro_cavallo(0.0, PZ, PQ_, PI_, 28) + ferro_cavallo(0.0, PZ, PR, PI_, 28)[::-1], -0.55, -0.014)
    for k in range(n):
        f = 0.007
        i0, i1, e0, e1 = g(k, a0) + f / PR, g(k + 1, a0) - f / PR, g(k, b0) + f / PQ_, g(k + 1, b0) - f / PQ_
        prisma(BI, [pt(PQ_, e0 + (e1 - e0) * j / 3) for j in range(4)] + [pt(PR, i1 + (i0 - i1) * j / 3) for j in range(4)], -0.1, 0.012)
    # stipiti a conci, con lo smusso sotto l'arco
    i = PR * math.cos(math.radians(a0))
    for s in LAT:
        alt = [PI_ - 0.335 * k for k in range(9)] + [-0.60]
        for za, zb in zip(alt, alt[1:]):
            u = lambda z: 1.13 if z < 2.03 else 1.13 + (i - 1.13) * (z - 2.03) / (PI_ - 2.03)
            f = 0.007
            pl = [(u(zb + f), zb + f), (PU, zb + f), (PU, za - f), (u(za - f), za - f)]
            if zb < 2.03 < za - f:
                pl.append((1.13, 2.03))
            prisma(BI, [(s * x, z) for x, z in pl], -0.55, 0.012)
            prisma(BI, [(s * (u(z) + 0.012), z) for z in (zb, za)] + [(s * PU, za), (s * PU, zb)], -0.55, -0.004)
    # in fondo: parete rosa, porta, lunetta
    solido(RO, rett(-1.20, 1.20, -0.60, PI_), [(rett(-0.663, 0.663, -0.45, 2.017), None)], -0.75, -0.55)
    box(RO, -1.12, 1.12, PI_ - 0.05, PI_ + 0.03, -0.75, -0.50)
    giro = ferro_cavallo(0.0, PZ, PR + 0.02, PI_ + 0.02, 24)
    solido(BQ, giro, [(ferro_cavallo(0.0, PZ, PR - 0.085, PI_ + 0.10, 24), None)], -0.66, -0.56)
    prisma(TD, giro, -0.70, -0.63)
    box(BQ, -0.663, -0.585, -0.45, 2.017, -0.72, -0.60), box(BQ, 0.585, 0.663, -0.45, 2.017, -0.72, -0.60), box(BQ, -0.66, 0.66, 1.93, 2.017, -0.72, -0.60), box(BQ, -0.03, 0.03, -0.45, 1.95, -0.70, -0.60)
    box(LG, -0.60, 0.60, -0.45, 1.95, -0.72, -0.66)
    for s in LAT:
        for z0, z1 in ((-0.35, 0.30), (0.40, 1.15), (1.25, 1.85)):
            a, b = tra(s, 0.09, 0.53)
            nastro(LG, [(a, z0), (b, z0), (b, z1), (a, z1), (a, z0)], 0.03, -0.67, -0.645)
    box(PI, -1.20, 1.20, -0.60, -0.44, -0.75, 0.05)
    box(PI, -1.70, 1.70, -0.90, -0.44, -0.02, 0.42)
    # stelle a otto petali e linee incise
    for s in LAT:
        cx, cz = s * 1.515, 4.161
        disco(RS, cx, cz, 0.048, -0.01, 0.006, 10)
        for k in range(8):
            a = math.pi * k / 4
            q = lambda r, t: (cx + r * math.cos(a + t), cz + r * math.sin(a + t))
            prisma(RS, [q(0.075, 0), q(0.15, 0.24), q(0.27, 0), q(0.15, -0.24)], -0.01, 0.005)
        stella = [(cx + (0.34 if k % 2 == 0 else 0.245) * math.cos(math.pi * k / 8), cz + (0.34 if k % 2 == 0 else 0.245) * math.sin(math.pi * k / 8)) for k in range(17)]
        nastro(RS, stella, 0.012, -0.01, 0.004)
        for pl in ([(s * 1.62, 3.80), (s * 1.74, 3.62), (s * 1.77, 3.30), (s * 1.77, 2.55), (s * 1.66, 2.55), (s * 1.70, 3.10), (s * 1.60, 3.62), (s * 1.44, 3.86)], [(s * 1.12, 4.24), (s * 0.95, 4.40), (s * 0.50, 4.47), (s * 0.92, 4.32), (s * 1.17, 4.08)]):
            nastro(RS, pl, 0.012, -0.01, 0.004)
    # stemma sulla chiave dell'arco: scudo, cartoccio e corona, senza figure che si leggano
    prisma(SM, [(-0.135, 4.00), (0.135, 4.00), (0.175, 4.90), (-0.175, 4.90)], -0.30, 0.13)
    box(SM, -0.20, 0.20, 4.90, 4.97, -0.05, 0.20)
    prisma(SM, [(-0.105, 4.62), (0.105, 4.62), (0.105, 4.38), (0.07, 4.25), (0.0, 4.18), (-0.07, 4.25), (-0.105, 4.38)], 0.1, 0.175)
    nastro(SM, [(0.0, 4.60), (0.0, 4.22)], 0.02, 0.1, 0.19), nastro(SM, [(-0.10, 4.45), (0.10, 4.45)], 0.02, 0.1, 0.19)
    prisma(SM, [(-0.085, 4.68), (0.085, 4.68), (0.115, 4.80), (0.06, 4.765), (0.035, 4.84), (0.0, 4.775), (-0.035, 4.84), (-0.06, 4.765), (-0.115, 4.80)], 0.1, 0.18)
    for s in LAT:
        nastro(SM, [(s * 0.095, 4.66), (s * 0.140, 4.58), (s * 0.115, 4.44), (s * 0.128, 4.30), (s * 0.07, 4.17), (s * 0.02, 4.10)], 0.035, 0.1, 0.165)


def lampada(s):
    """lampione a braccio col globo giallo."""
    x = 3.0
    d = CR + math.sqrt(RR * RR - x * x)
    with lato((s * x + 0.3, d), (s * x - 0.3, d)):
        disco(FE, 0.0, 1.95, 0.07, -0.1, 0.03, 10)
        pt = [(1.95, 0.02), (1.75, 0.10), (1.73, 0.28), (1.85, 0.42), (2.05, 0.46)]
        for (za, a), (zb, b) in zip(pt, pt[1:]):
            tube(FE, (0.0, za, a), (0.0, zb, b), 0.017, seg=6)
        kit.cyl(FE, 0.0, 0.46, 2.03, 2.09, 0.07, 0.09, seg=10)
        kit.ball(GL, 0.0, 2.23, 0.46, 0.155, seg=12)


# ---- piano di sotto ------------------------------------------------------------------------------------------------------------------------
def arcone(c, fondo):
    """portone cieco del piano inferiore: riquadro di carparo, arco ribassato a lobi, tre finestrelle dentro."""
    n, a, b, zi = 11, 1.24, 0.74, -1.74
    filo = [(a * math.cos(math.pi * k / 40), zi + b * math.sin(math.pi * k / 40)) for k in range(41)]
    lobi = []
    for x, z, t, p in lungo_arco(filo, n):
        r = p * 0.5
        ca, sa = math.cos(t), math.sin(t)                   # lobi incavati: la gobba va in fuori
        lobi += [(x - ca * r * math.cos(g) + sa * r * 0.62 * math.sin(g), z - sa * r * math.cos(g) - ca * r * 0.62 * math.sin(g)) for g in (math.pi * j / 5 for j in range(6))]
    q = lambda l: [(c + x, z) for x, z in l]
    solido(CB, q(rett(-1.72, 1.72, fondo, -0.50)), [(q([(-1.24, fondo + 0.1), (1.24, fondo + 0.1)] + [(1.24, zi)] + lobi[1:-1] + [(-1.24, zi)]), None)], -0.45, 0.03)
    nastro(CB, q([(1.50 * math.cos(math.pi * k / 24), zi + 0.05 + 0.93 * math.sin(math.pi * k / 24)) for k in range(25)]), 0.085, 0.0, 0.10)
    prisma(CB, q([(-0.09, -0.72), (0.09, -0.72), (0.06, -0.98), (-0.06, -0.98)]), 0.0, 0.12)
    box(CB, c - 1.76, c + 1.76, -0.62, -0.50, -0.1, 0.11)
    for s in LAT:
        box(CB, *sorted((c + s * 1.62, c + s * 1.72)), fondo, -0.6, -0.1, 0.075)
    foro = [(-0.47, fondo + 0.12), (0.47, fondo + 0.12)] + [(x + 0.150 * math.cos(g), -1.30 + 0.150 * math.sin(g)) for x in (0.315, 0.0, -0.315) for g in (math.pi * k / 7 for k in range(8))]
    solido(CB, q(rett(-1.26, 1.26, fondo + 0.05, -0.90)), [(q(foro), None)], -0.44, -0.30)
    box(NE, c - 0.60, c + 0.60, fondo + 0.05, -1.0, -0.62, -0.56)
    for x in (-0.1575, 0.1575):
        box(CB, c + x - 0.022, c + x + 0.022, fondo + 0.1, -1.28, -0.42, -0.34)


def zoccolo():
    for s in LAT:
        corso(CA, verso(s, [(1.70, 0.0), (A0, 0.0)]), -5.0, Z1, 0, 0, o=-0.03)
        corso(CA, curva(s, 0.0, PORTA[0]), -5.0, Z1, 0, 0, o=-0.03)
        corso(CA, curva(s, PORTA[1], TE_), -5.0, Z1, 0, 0, o=-0.03)
        with fianco(s, cu(1, PORTA[0]), cu(1, PORTA[1])) as m:
            arco = lambda r: [(r * math.cos(math.pi * k / 10), -1.60 + r * math.sin(math.pi * k / 10)) for k in range(11)]
            solido(CA, rett(-m - 0.01, m + 0.01, -4.95, Z1), [([(-0.36, -4.85), (0.36, -4.85)] + arco(0.36), -0.33)], -0.4, -0.03)
            nastro(CB, [(0.43, -4.85)] + arco(0.43) + [(-0.43, -4.85)], 0.14, -0.05, 0.03)
            prisma(LG, [(-0.36, -4.85), (0.36, -4.85)] + arco(0.36), -0.35, -0.30)
            box(NE, -0.008, 0.008, -4.8, -1.25, -0.31, -0.294)
        c = 14.95
        corso(CA, verso(s, [(XI, DW), (c - 1.70, DW)]), -4.6, Z1, 0, 0, o=-0.03)
        corso(CA, verso(s, [(c + 1.70, DW), (XW, DW), (XW, DR), (XW - 0.4, DR)]), -4.6, Z1, 0, 0, o=-0.03)
        with fianco(s, (XI, DW), (XW, DW)):
            arcone(s * (c - (XI + XW) / 2), -4.6)
    with lato((-1.0, 0.0), (1.0, 0.0)):
        arcone(0.0, -5.0)


# ---- terrazza, muro di roccia, scala, vialetto -----------------------------------------------------------------------------------------------
def zt(x, d):
    """quota della terrazza: scende appena verso il mare, e dove il terreno e' piu' alto lo segue."""
    return max(-3.45 - 0.042 * max(0.0, d), terra(x, d) + 0.03)


ORLO1 = [(-19.9, -3.2), (-19.9, 6.5), (-14.2, 6.5), (-14.2, 13.2), (-4.4, 13.2), (-3.6, 12.2), (4.0, 12.2)]
ORLO2 = [(4.0, 13.65), (5.4, 13.65), (5.6, 12.2), (7.2, 10.0), (9.5, 8.4), (19.9, 8.4), (19.9, -3.2)]
SC0, SC1, PASSO = 4.0, 0.30, 0.295                          # scala del giardino: da x 4 va verso sinistra


def roccia(pl, alto, seme):
    """muro di sostegno di pietre e roccia, mosso, dalla terrazza fin dentro la terra."""
    rng = random.Random(seme)
    p = []
    for a, b in zip(pl, pl[1:]):
        n = max(1, round(math.dist(a, b) / 0.42))
        p += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    p.append(pl[-1])
    H = 8
    conc = [min(1.0, 0.30 + 0.35 * min(math.dist(q, w) for w in pl[1:-1])) for q in p]        # negli spigoli la roccia e' meno mossa
    of = [[0.0 if j == H - 1 else rng.uniform(0.0, 0.30) + 0.12 * (1 - j / (H - 1)) for j in range(H)] for _ in p]
    of = [[v * k for v in r] for r, k in zip(of, conc)]
    linee = [scultura.scosta(p, 0.0), scultura.scosta(p, 1.0), scultura.scosta(p, -0.45)]
    v = []
    for i, (x, d) in enumerate(p):
        nx, nd = linee[1][i][0] - x, linee[1][i][1] - d
        z1, z0 = alto(x, d), min(terra(x, d), terra(x + nx * 0.4, d + nd * 0.4)) - 0.35
        z0 = min(z0, z1 - 0.3)
        v += [kit.P(x + nx * of[i][j], z0 + (z1 - z0) * j / (H - 1) + (0.0 if j in (0, H - 1) else rng.uniform(-0.09, 0.09)), d + nd * of[i][j]) for j in range(H)]
        bx, bd = linee[2][i]
        v += [kit.P(bx, z1, bd), kit.P(bx, z0, bd)]
    m = H + 2
    kit.add(RP, v, [[i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(len(p) - 1) for j in range(m)] + [list(range(m)), list(range((len(p) - 1) * m, len(p) * m))[::-1]])
    corda = [(x, d) for x, d in p]
    onda(PI, corda, [(0.05, -0.05), (0.07, 0.07), (0.03, 0.11)], [alto(x, d) + rng.uniform(-0.015, 0.03) for x, d in corda], -0.30)


def terrazza():
    casa = [(19.9, -3.2), (XI + 0.2, -3.2)] + [(x, d - 0.12) for x, d in curva(1, 0.0, TE_, 0.12)[::-1]] + [(x, d - 0.12) for x, d in curva(-1, 0.0, TE_, 0.12)[::-1]] + [(-XI - 0.2, -3.2)]
    pavimento(ORLO1 + ORLO2 + casa[1:], zt, 0.25, CI, 1.9)
    roccia(ORLO1, zt, 11), roccia(ORLO2, zt, 12)
    # vasca a mezzaluna con la spalliera rosa vista dal mare
    c, d = 0.22, 9.45
    z = zt(c, d)
    prisma(RO, [(c - 1.38, z - 0.1), (c + 1.38, z - 0.1), (c + 1.38, -3.14), (c + 0.90, -3.13), (c + 0.62, -3.02), (c + 0.33, -2.89), (c + 0.0, -2.845), (c - 0.33, -2.89), (c - 0.62, -3.02), (c - 0.90, -3.13), (c - 1.38, -3.14)], d, d + 0.24)
    mezza = lambda r: [(c + r * math.cos(t), d - r * math.sin(t)) for t in (math.pi * k / 14 for k in range(15))]
    z0 = z - 0.15
    lastra(PI, mezza(1.36) + mezza(1.10)[::-1], z0, z + 0.36)
    lastra(TE, mezza(1.12), z0, z + 0.24)
    # scala lungo il muro, dalla terrazza al vialetto
    alto, basso = zt(SC0, 13.0), terra(-1.2, 13.0) + 0.04
    n = max(12, round((alto - basso) / 0.165))
    a = (alto - basso) / n
    for k in range(n - 1):
        x, zg = SC0 - PASSO * k, alto - a * (k + 1)
        box(PI, x - PASSO - 0.03, x, min(basso, zg) - 0.4, zg, 12.0, 13.68)
    xf = SC0 - PASSO * (n - 1)
    m = 9                                                   # muretto verso il giardino
    riga = [(xf - 0.3 + (SC0 + 0.05 - xf + 0.3) * i / m, min(alto, basso + a + (alto - basso) * max(0.0, (SC0 + 0.05 - xf + 0.3) * i / m - 0.3) / (SC0 - xf)) + 0.40) for i in range(m + 1)]
    striscia(CA, [[(x, z, d_) for x, z in riga] for d_ in (13.92, 13.66)], 1.35)
    onda(PI, [(x, 13.92) for x, _ in riga], [(0.03, -0.02), (0.05, 0.05), (0.02, 0.08)], [z for _, z in riga], -0.31)
    global SCALA_G
    SCALA_G = (xf, basso, alto)
    pavimento([(xf + 0.35, 12.0), (xf + 0.35, 14.1), (2.2, 16.6), (4.3, 19.6), (4.2, 22.6), (1.7, 24.45), (-1.7, 24.45), (-4.6, 22.6), (-4.6, 19.0), (-3.2, 15.4), (xf - 2.4, 13.4), (xf - 1.7, 12.0)], lambda x, d_: terra(x, d_) + 0.04, 0.22, GH, 1.7)
    for s in LAT:                                           # lampioni della terrazza
        x, d_ = s * 8.0, 9.6
        z = zt(x, d_) if s < 0 else zt(x, 7.4)
        d_ = d_ if s < 0 else 7.4
        kit.lathe(FE, x, d_, z, [(0.0, 0.12), (0.12, 0.11), (0.16, 0.06), (0.35, 0.045), (1.95, 0.030), (2.0, 0.06), (2.05, 0.075)], seg=10)
        kit.ball(GL, x, z + 2.24, d_, 0.20, seg=14)


# ---- recinto e cancello --------------------------------------------------------------------------------------------------------------------
def filo_r(x):
    return 24.71 - 0.0143 * x


def cima_r(x):
    """cima del muro: la linea delle foto (davanti e da est), mai sotto 1,22 m dal terreno e mai sopra 2,10."""
    linea = float(np.interp(x, (-34, -20, 0, 24, 44), (-3.69, -3.80, -4.23, -3.09, -2.85))) + GIU
    t = terra(x, filo_r(x))
    return min(max(linea, t + 1.22), t + 2.10)


def _fiore():
    """mezzo contorno della palmetta: gambo con la punta tonda, due lobi per parte e uno in fondo."""
    cerchi = ((0.0, -0.50, 0.125), (0.165, -0.432, 0.068), (0.118, -0.552, 0.068), (0.0, -0.628, 0.072))
    p = [(0.030, -0.092), (0.060, -0.115), (0.068, -0.160), (0.052, -0.215), (0.052, -0.378)]
    for k in range(17):
        a = math.radians(62 - 152 * k / 16)
        ca, sa, r = math.cos(a), math.sin(a), 0.0
        for x, z, q in cerchi:
            b = x * ca + (z + 0.50) * sa
            f = b * b - x * x - (z + 0.50) ** 2 + q * q
            r = max(r, b + math.sqrt(f)) if f >= 0 else r
        p.append((max(0.0, r * ca), -0.50 + r * sa))
    p[-1] = (0.0, p[-1][1])
    return p


FIORE = _fiore()
STELO = [(0.0, -0.085), (0.045, -0.103), (0.070, -0.150), (0.056, -0.195), (0.038, -0.225), (0.038, -0.590), (0.058, -0.630), (0.046, -0.680), (0.0, -0.700)]


def recinto():
    p = 0.852
    for s, x0, x1 in ((-1, 2.02, 33.9), (1, 2.02, 43.2)):
        n = round((x1 - x0) / p)
        p = (x1 - x0) / n
        i = 0
        while i < n:
            k = min(6, n - i)
            a, b = x0 + p * i, x0 + p * (i + k)
            dove = lambda u, h, d: kit.P(s * u, h + cima_r(s * u), filo_r(s * u) + d)
            cx = [a + p * (j + 0.5) for j in range(k)]
            fori = [traforo(x, FIORE) for x in cx] + [traforo(x + p / 2, STELO) for x in cx[:-1]]
            if i + k < n:                                   # la feritoia a cavallo di due pezzi: mezzo pezzo ciascuno non si puo' forare, si fa intera in un pezzo stretto
                b2 = b - 0.10
            else:
                b2 = b
            a2 = a + (0.10 if i else 0.0)
            solido(RQ, rett(a2, b2, -2.35, -0.02), [(f, None) for f in fori], -0.12, 0.12, dove)
            if i + k < n:
                solido(RQ, rett(b2, b + 0.10, -2.35, -0.02), [(traforo(b, STELO), None)], -0.12, 0.12, dove)
            for q in range(2):                              # da lontano: muro pieno coi trafori scuri
                h = (0.13, -0.13)[q]
                v = [dove(u, z, h) for u, z in ((a, -2.3), (b, -2.3), (b, 0.0), (a, 0.0))]
                scultura._LONTANO.append((RC, v, [[0, 1, 2, 3] if (q == 0) == (s > 0) else [3, 2, 1, 0]]))
                for x, m in [(c, [FIORE[1], FIORE[4], FIORE[8], FIORE[14], FIORE[-1]]) for c in cx] + [(c + p / 2, [STELO[1], STELO[7]]) for c in cx[:-1]]:
                    f = [(x + e, z) for e, z in m] + [(x - e, z) for e, z in m[::-1] if e > 1e-6]
                    v = [dove(u, z, h + (0.012 if q == 0 else -0.012)) for u, z in f]
                    giro = list(range(len(f)))
                    # m scende: il contorno gira in senso orario visto da fuori
                    scultura._LONTANO.append((NE, v, [giro[::-1] if (q == 0) == (s > 0) else giro]))
            i += k
        pt = [(s * (x0 + (x1 - x0) * j / 24), filo_r(s * (x0 + (x1 - x0) * j / 24))) for j in range(25)]
        pt = pt if s > 0 else pt[::-1]
        onda(RC, pt, [(0.12, -0.05), (0.17, -0.03), (0.17, 0.035), (0.14, 0.05)], [cima_r(x) for x, _ in pt], -0.17)
    for s in LAT:
        pilastro(s * 1.695)
    cancello()


def pilastro(c):
    d = filo_r(c)
    q = lambda z, r: [kit.P(c + a * r, z, d + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    base = terra(c, d) - 0.3
    alt = [-7.04 - 0.36 * k for k in range(5)] + [base]
    box(RC, c - 0.35, c + 0.35, base, -7.05, d - 0.35, d + 0.35)
    for k, (a, b) in enumerate(zip(alt, alt[1:])):          # corsi alterni bianchi e rosa
        box(RC, c - 0.368, c + 0.368, b + 0.012, a - 0.012, d - 0.368, d + 0.368)

    def pila(mat, sez):
        v = [p for z, r in sez for p in q(z, r)]
        n = len(sez)
        kit.add(mat, v, [[0, 1, 2, 3], list(range(4 * n - 4, 4 * n))[::-1]] + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(n - 1) for i in range(4)])
    pila(RC, [(-7.06, 0.36), (-7.05, 0.42), (-6.99, 0.43), (-6.98, 0.37), (-6.96, 0.355), (-6.84, 0.40), (-6.78, 0.47), (-6.77, 0.60), (-6.71, 0.61), (-6.70, 0.56), (-6.56, 0.44), (-6.44, 0.27), (-6.39, 0.16), (-6.39, 0.01)])
    for j, (z, r) in enumerate(((-6.665, 0.53), (-6.60, 0.475), (-6.53, 0.40), (-6.47, 0.315))):        # punte del cappello
        n = 6 - j
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for i in range(n):
                u = r * 0.86 * (2 * (i + 0.5) / n - 1)
                x, y = a * r + (0 if a else u), b * r + (0 if b else u)
                w = 0.036
                cen = (c + x * 1.02, z + 0.018, d + y * 1.02)
                pu = (c + x * 1.10, z + 0.075, d + y * 1.10)
                t = (0, 1) if a else (1, 0)
                v = [kit.P(cen[0] + e * w * t[0], cen[1] + h, cen[2] + e * w * t[1]) for e, h in ((-1, -0.03), (1, -0.03), (1, 0.035), (-1, 0.035))] + [kit.P(*pu)]
                kit.add(SP, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])


def cancello():
    """due ante di ferro blu con la cima che scende verso il mezzo; quella di destra e' aperta."""
    d0 = filo_r(0.0) - 0.05
    z0 = terra(0.0, d0) + 0.07
    larga = 1.30
    for s in LAT:
        cerniera = (s * 1.32, d0)
        g = math.radians(0 if s < 0 else 82)
        t = lambda u: (cerniera[0] - s * u * math.cos(g), cerniera[1] - u * math.sin(g))      # u = distanza dalla cerniera
        alto = lambda u: -7.46 - 0.26 * math.sin(math.pi / 2 * u / larga)
        n = 11
        for k in range(n + 1):
            u = 0.02 + (larga - 0.04) * k / n
            x, d = t(u)
            w = 0.022 if k in (0, n) else 0.010
            box(BL, x - w, x + w, z0, alto(u) + (0.10 if k not in (0, n) else 0.02), d - w, d + w)
        for f in (lambda u: alto(u), lambda u: z0 + 0.12, lambda u: z0 + 0.55):
            pt = [t(larga * k / 6) for k in range(7)]
            for k in range(6):
                tube(BL, (pt[k][0], f(larga * k / 6), pt[k][1]), (pt[k + 1][0], f(larga * (k + 1) / 6), pt[k + 1][1]), 0.017, seg=5)


# ---- cortile -------------------------------------------------------------------------------------------------------------------------------
ORLO_C = [(9.15, DR + 0.1), (8.1, -16.45), (7.9, -18.4), (8.3, -20.5), (8.9, -25.2)]      # bordo della pedana verso i lati


def dentro_c(x, d):
    for (xa, da), (xb, db) in zip(ORLO_C, ORLO_C[1:]):
        if db <= d <= da:
            return abs(x) < xa + (xb - xa) * (d - da) / (db - da)
    return abs(x) < 8.9


def zc(x, d, sopra=None):
    """pavimento del cortile: scende piano dal portale; oltre l'orlo e' un gradino piu' basso; dietro segue il terreno, che sale."""
    z = -0.45 - 0.55 * (1 - math.exp(-math.hypot(x, d + 10.05) / 5.0))
    if not (dentro_c(x, d) if sopra is None else sopra):
        z -= 0.17
    return max(z, terra(x, d) + 0.03)


AIUOLE = [(-5.5, -16.0, 1.15, 1.85), (5.5, -16.0, 1.15, 1.85), (0.0, -16.0, 2.9, 2.0), (-3.8, -20.4, 1.35, 1.35), (3.4, -20.4, 1.35, 1.35), (-7.9, -18.6, 1.8, 2.1), (7.9, -18.5, 1.7, 2.1)]

TONDE = [(-4.0, 4.7, 1.25, 1.25), (4.5, 4.7, 1.0, 1.0)]     # sulla terrazza, con le palme basse


def BORDI_C():
    """contorni del pavimento: pedana e i due lati."""
    muro = [(x, d + 0.10) for x, d in retro(XR, -XR, 20)][1:-1]
    fuori = [(18.3, -21.6), (12.0, -23.4)]
    out = [([ORLO_C[0], (XR + 0.05, DR + 0.1)] + muro + [(-XR - 0.05, DR + 0.1)] + [(-x, d) for x, d in ORLO_C] + [(-5.2, -27.0), (5.2, -27.0)] + ORLO_C[:0:-1], True)]
    for s in LAT:
        out.append(([(s * x, d) for x, d in [(18.3, DR + 0.1)] + ORLO_C + fuori[::-1]], False))
    return out


def cortile():
    c = (0.0, -17.5)
    raggi = []
    for k in range(48):                                     # pavimento a raggiera
        a = 2 * math.pi * k / 48 + 0.03
        raggi.append(((c[0] + 0.8 * math.cos(a), c[1] + 0.8 * math.sin(a)), (c[0] + 24 * math.cos(a), c[1] + 24 * math.sin(a))))
    fetta = lambda x, d: int((math.atan2(d - c[1], x - c[0]) - 0.03) % (2 * math.pi) / (2 * math.pi) * 48) % 2
    for giro, sopra in BORDI_C():
        pavimento(giro, lambda x, d: zc(x, d, sopra), 0.45, (CI, CJ), 1.6, linee=raggi, dove=fetta)
    for s in LAT:                                           # orlo tondo della pedana
        pl = verso(-s, [(-x, d) for x, d in ORLO_C[:-1]][::-1])
        pl = [p for a, b in zip(pl, pl[1:]) for p in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))] + [pl[-1]]
        onda(PI, pl, [(0.02, -0.13), (0.06, -0.10), (0.07, -0.05), (0.04, 0.0), (0.0, 0.012)], [zc(x, d, True) for x, d in pl], -0.22)
    for x, d, a, b in AIUOLE + TONDE:
        z = zc(x, d) if d < 0 else zt(x, d)
        el = lambda k: [(x + (a + k) * math.cos(t), d + (b + k) * math.sin(t)) for t in (2 * math.pi * i / 22 for i in range(22))]
        n = 22
        sez = [(0.0, z - 0.1), (0.02, z + 0.24), (-0.03, z + 0.31), (-0.17, z + 0.31), (-0.21, z + 0.25), (-0.21, z - 0.1)]
        v = [kit.P(px, h, pd) for k, h in sez for px, pd in el(k)]
        kit.add(PI, v, [[j * n + i, j * n + (i + 1) % n, ((j + 1) % 6) * n + (i + 1) % n, ((j + 1) % 6) * n + i] for j in range(6) for i in range(n)])
        lastra(TE, el(-0.19), z - 0.1, z + 0.22)
    for s in LAT:                                           # muretti ai lati, dove il cortile sta piu' alto del terreno, e la rampa (stimata)
        x = 18.3
        for d0, d1, su in ((DR + 0.15, -19.55, 0.48), (-21.35, -22.1, 0.40)):
            z = min(terra(s * x, d) for d in (d0, d1)) - 0.4
            box(CA, *tra(s, x - 0.02, x + 0.30), z, zc(s * x, d0) + su, d1, d0)
            box(CB, *tra(s, x - 0.06, x + 0.34), zc(s * x, d0) + su, zc(s * x, d0) + su + 0.08, d1 - 0.03, d0 + 0.03)
        fine = -11.0
        zr = lambda x_, d: zc(x_, -19.6) + (terra(x_, fine) + 0.03 - zc(x_, -19.6)) * min(1.0, max(0.0, (d + 19.6) / (fine + 19.6)))
        ds = (-21.35, -19.6, -17.0, -14.0, fine)
        striscia(CI, [[(xx, zr(xx, d), d) for xx in tra(s, 18.25, 19.95)] for d in ds], 0.9)
    for s in LAT:                                           # panchine di ghisa ai lati del portale
        a = math.radians(26)
        with lato((s * 3.35 + 0.75, -10.95 - (0.32 if s > 0 else -0.32) * -1), (s * 3.35 - 0.75, -10.95 + (0.32 if s > 0 else -0.32) * -1)):
            panchina()


def panchina():
    z = zc(3.35, -10.6)
    for x in (-0.62, 0.62):
        for pl in ([(z, 0.40), (z + 0.22, 0.30), (z + 0.42, 0.42)], [(z, 0.02), (z + 0.22, 0.12), (z + 0.42, 0.04), (z + 0.84, -0.08)], [(z + 0.42, 0.42), (z + 0.40, 0.04)], [(z + 0.62, 0.42), (z + 0.66, 0.20), (z + 0.62, -0.02)], [(z + 0.42, 0.42), (z + 0.62, 0.42)]):
            for (za, a), (zb, b) in zip(pl, pl[1:]):
                tube(FE, (x, za, a), (x, zb, b), 0.016, seg=5)
    for d in (0.10, 0.19, 0.28, 0.37):
        box(LG, -0.70, 0.70, z + 0.425, z + 0.45, d - 0.035, d + 0.035)
    for h, d in ((0.58, 0.0), (0.70, -0.035), (0.82, -0.07)):
        box(LG, -0.70, 0.70, z + h - 0.035, z + h + 0.035, d - 0.0, d + 0.022)


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        xf, basso, alto = SCALA_G
        davanti = [(-XW, DW), (-XI, DW)] + curva(-1, 0.0, TE_, 0.25)[1:] + [(-A0, 0.0), (A0, 0.0)] + curva(1, 0.0, TE_, 0.25)[:-1] + [(XI, DW), (XW, DW)]
        dietro = [(XW, DR)] + retro(XR, PU, 6) + [(PU, PD), (-PU, PD)] + retro(-PU, -XR, 6) + [(-XW, DR)]
        lastra(BI, davanti + dietro, -4.9, 5.35)
        esa = [(-TB[0], TB[1]), (-TL[0], TL[1]), (-TF[0], TF[1]), TF, TL, TB]
        lastra(BI, esa, 5.3, 9.98)
        casa = [(19.9, -3.2), (XI + 0.2, -3.2)] + [(x, d - 0.12) for x, d in curva(1, 0.0, TE_, 0.3)[::-1]] + [(x, d - 0.12) for x, d in curva(-1, 0.0, TE_, 0.3)[::-1]] + [(-XI - 0.2, -3.2)]
        pavimento(ORLO1 + ORLO2 + casa[1:], zt, 2.9, CI, 6.0)
        c, d = 0.22, 9.45
        z = zt(c, d)
        box(RO, c - 1.38, c + 1.38, z - 0.1, -3.0, d, d + 0.24)
        lastra(PI, [(c + 1.36 * math.cos(math.pi * k / 7), d - 1.36 * math.sin(math.pi * k / 7)) for k in range(8)], z - 0.1, z + 0.36)
        striscia(PI, [[(xf - PASSO, basso, d), (SC0, alto, d)] for d in (13.68, 12.0)], 0.8)
        striscia(CB, [[(xf - 0.3, basso + 0.55, d), (SC0 + 0.05, alto + 0.42, d)] for d in (13.92, 13.64)], 1.4)
        pavimento([(xf + 0.35, 12.0), (xf + 0.35, 14.1), (4.3, 19.6), (4.2, 22.6), (1.7, 24.45), (-1.7, 24.45), (-4.6, 22.6), (-4.6, 19.0), (xf - 2.4, 13.4), (xf - 1.7, 12.0)], lambda x, d_: terra(x, d_) + 0.04, 0.3, GH, 6.0)
        for s, x1 in ((-1, 33.9), (1, 43.2)):
            nodi = [2.0 + (x1 - 2.0) * k / 5 for k in range(6)]
            for a, b in zip(nodi, nodi[1:]):
                xs = sorted((s * a, s * b))
                striscia(RC, [[(x, cima_r(x) + 0.05, filo_r(x) + e) for x in xs] for e in (0.14, -0.14)], 2.35)
            x, d = s * 1.695, filo_r(s * 1.695)
            box(RC, x - 0.4, x + 0.4, terra(x, d) - 0.3, -6.4, d - 0.4, d + 0.4)
            d0 = filo_r(0.0) - 0.05
            z0 = terra(0.0, d0)
            if s < 0:
                box(BL, -1.33, -0.01, z0, -7.5, d0 - 0.05, d0 + 0.05)
            else:
                box(BL, 1.13, 1.34, z0, -7.5, d0 - 1.32, d0 + 0.02)
        for giro, sopra in BORDI_C():
            pavimento(giro, lambda x, d: zc(x, d, sopra), 1.2, CI, 3.2)
        for x, d, a, b in AIUOLE + TONDE:
            z = zc(x, d) if d < 0 else zt(x, d)
            lastra(PI, [(x + a * math.cos(t), d + b * math.sin(t)) for t in (2 * math.pi * i / 10 for i in range(10))], z - 0.1, z + 0.30)
        for s in LAT:
            for d0, d1, su in ((DR + 0.15, -19.55, 0.56), (-21.35, -22.1, 0.48)):
                box(CA, *tra(s, 18.28, 18.62), terra(s * 18.3, d0) - 0.4, zc(s * 18.3, d0) + su, d1, d0)
            fine = -11.0
            zr = lambda x_, d: zc(x_, -19.6) + (terra(x_, fine) + 0.03 - zc(x_, -19.6)) * min(1.0, max(0.0, (d + 19.6) / (fine + 19.6)))
            striscia(CI, [[(xx, zr(xx, d), d) for xx in tra(s, 18.25, 19.95)] for d in (-21.35, -19.6, fine)], 0.9)
        box(PI, -1.70, 1.70, -0.80, -0.44, -10.5, -9.9)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
def carparo(nome, seme, sotto, quota, n=256, corsi=14, scuro=(0.62, 0.52, 0.40)):
    """conci di carparo a vista, uno diverso dall'altro, con la crosta scura che ne copre una parte."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    corso_ = (y / h).astype(int) % corsi
    tono, coperto = np.ones((n, n)), np.zeros((n, n))
    fuga = np.abs(y - (corso_ + 0.5) * h) > h / 2 - 0.9
    for c in range(corsi):
        m, a = corso_ == c, int(rng.integers(0, 30))
        inizio = a
        while a < n + inizio - 12:
            w = int(rng.integers(26, 46))
            g = m & (((x - a) % n) < w)
            tono[g] = 1 + rng.uniform(-0.11, 0.09)
            coperto[g] = rng.normal(0, 0.45)
            fuga |= m & (((x - a) % n) < 1.6)
            a += w
    s = 0.9 * soffio(rng, n, 0.8, 0.9) + 0.6 * soffio(rng, n, 3, 3) + 0.5 * soffio(rng, n, 14, 20) + coperto
    s = (s - s.mean()) / s.std()
    m = np.clip((s - np.quantile(s, 1 - quota)) / 1.2 + 0.5, 0, 1)[..., None]
    t = (np.array(sotto) * (1 - m) + np.array(kit.COLORS[nome]) * np.array(scuro) / 0.60 * m) * (tono * (1 + 0.04 * soffio(rng, n, 6, 6) + rng.uniform(-0.04, 0.04, (n, n))))[..., None]
    t[fuga] *= 0.74
    return salva(nome, np.clip(t, 0, 1), FILE)


def rupe(nome, seme, n=256):
    """roccia viva: chiara di licheni dove sporge, bruna nei vuoti."""
    rng = np.random.default_rng(seme)
    norma = lambda q: (q - q.mean()) / q.std()
    alto = norma(soffio(rng, n, 11, 6) + 0.75 * soffio(rng, n, 4.5, 2.8) + 0.45 * soffio(rng, n, 1.8, 1.3) + 0.2 * soffio(rng, n, 0.8, 0.7))
    luce = norma(np.roll(alto, 1, 0) - np.roll(alto, -1, 0) + 0.4 * (np.roll(alto, 1, 1) - np.roll(alto, -1, 1)))      # sporgenze rischiarate dall'alto
    f = lambda q, a, b: np.clip((q - a) / (b - a), 0, 1)[..., None]
    t = np.array(kit.COLORS[nome]) * (1 + 0.06 * soffio(rng, n, 24, 24))[..., None]
    t = t + (np.array((0.680, 0.655, 0.585)) - t) * f(alto + 0.5 * norma(soffio(rng, n, 9, 9)), 0.0, 2.2) * 0.7      # licheni
    t = t + (np.array((0.300, 0.255, 0.195)) - t) * (1 - f(alto, -2.1, -0.7)) * 0.75                                  # terra nei vuoti
    t = t * (1 + 0.115 * np.clip(luce, -2.2, 2.2))[..., None]
    return salva(nome, np.clip(t * (1 + rng.uniform(-0.05, 0.05, (n, n)))[..., None], 0, 1), FILE)


FERMI = (RO, BI, ST, CA, CI, CJ, LA, VE, VL, TD, BL, LG, OC, PV, BU, OM, RC, NE)
VIA = (*GEMELLI, SU, RS, BQ)                                 # righe incise e telai: da lontano non si vedono


def main():
    bozza = "bozza" in sys.argv
    kit.P = _punto
    gzg.FILE = gbt.FILE = FILE
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 1500})
            prec[0] = tot
    for f in (fronte, loggia, ali, torretta, cortile_facciata, zoccolo, terrazza, recinto, cortile, masse):
        f()
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-6.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1880, {
        VE: r(0.12, 0.0), VL: r(0.12, 0.0), BL: r(0.10, 0.01), BQ: r(0.10, 0.0), FE: r(0.12, 0.01), GL: r(0.05, 0.0), BU: r(0.06, 0.0), NE: r(0.10, 0.0), OM: r(0.10, 0.0), RS: r(0.05, 0.0), SU: r(0.05, 0.0),
        TD: ("colature", 128, 0.35, (0.330, 0.400, 0.390)), PV: ("conci", 128, 8, 4, 0.10, 0.80, 0.06), CI: ("conci", 256, 7, 5, 0.075, 0.80, 0.07), CJ: ("conci", 256, 7, 5, 0.075, 0.80, 0.07), LA: ("conci", 128, 10, 5, 0.06, 0.86, 0.08)})
    img[RO] = pietra(RO, 21, 0.016, (((0.892, 0.782, 0.695), 0.30), ((0.780, 0.650, 0.555), 0.22)), 0.0, n=256)
    img[BI] = pietra(BI, 22, 0.014, (((0.900, 0.892, 0.872), 0.30), ((0.750, 0.735, 0.700), 0.20)), 0.0, n=256)
    img[ST] = pietra(ST, 23, 0.018, (((0.905, 0.882, 0.835), 0.30), ((0.760, 0.715, 0.640), 0.24)), 0.002)
    img[RC] = pietra(RC, 24, 0.024, (((0.870, 0.850, 0.805), 0.35), ((0.620, 0.560, 0.475), 0.34)), 0.006, n=256)
    img[OC] = pietra(OC, 25, 0.030, (((0.760, 0.590, 0.400), 0.30), ((0.590, 0.410, 0.250), 0.28)), 0.0)
    img[CB] = pietra(CB, 26, 0.050, (((0.705, 0.615, 0.475), 0.35), ((0.410, 0.335, 0.235), 0.36)), 0.02)
    img[PI] = pietra(PI, 27, 0.040, (((0.740, 0.680, 0.580), 0.35), ((0.480, 0.425, 0.345), 0.34)), 0.02)
    img[SM] = pietra(SM, 28, 0.050, (((0.660, 0.570, 0.440), 0.35), ((0.390, 0.320, 0.235), 0.36)), 0.02)
    img[TE] = pietra(TE, 29, 0.080, (((0.420, 0.350, 0.240), 0.35), ((0.250, 0.200, 0.140), 0.35)), 0.06)
    img[GH] = pietra(GH, 30, 0.055, (((0.720, 0.675, 0.580), 0.35), ((0.530, 0.470, 0.375), 0.30)), 0.10)
    img[LG] = pietra(LG, 31, 0.030, (((0.500, 0.505, 0.490), 0.30),), 0.0)
    img[CA] = carparo(CA, 32, (0.625, 0.530, 0.400), 0.45, scuro=(0.54, 0.51, 0.47))
    img[RP] = rupe(RP, 33)
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-30, -20, -10, 0, 10, 20, 30, 40) for d in (27.5, 40)]
    p += [(x, d, zt(x, d) + 1.6) for x in (-18, -14, -8, 0, 8, 14, 18) for d in (1.5, 5.0)] + [(x, d, terra(x, d) + 1.6) for x, d in ((0, 20), (-8, 18), (8, 18), (0, 15.5), (-2, 13), (20, 14), (-20, 14))]
    p += [(x, d, zc(x, d) + 1.7) for x, d in ((0, -12.6), (-3, -11.8), (3, -11.8), (0, -18.3), (-6, -13), (6, -13), (-12, -17), (12, -17), (-17, -18), (17, -18), (0, -25), (0, -11.2), (19.2, -12), (-19.2, -12), (19.2, -6), (-19.2, -6))]
    p += [(0, 6, 3), (0, 3, 1.5), (-2.5, 2, 3), (2.5, 2, 3), (0, 1.2, 3.4), (0, 0.8, 2.4), (-7, 6, 4), (7, 6, 4), (-10, 4, 3), (10, 4, 3), (-15, 3, 3), (15, 3, 3), (24, -9, 3), (-24, -9, 3), (0, 10, 12), (0, 20, 25), (-20, 10, 14), (20, 10, 14), (-20, -25, 14), (20, -25, 14),
          (0, -20, 8), (0, -13, 7), (0, -4, 25), (6, -1, 8), (-6, -1, 8), (8, -8, 8), (-8, -8, 8), (0, -1.5, 8), (-1, -2.6, 1.7), (1, -2.6, 1.7), (0, 26.3, -6.0), (-10, 26, -6.5), (10, 26, -6.5), (0, 23, -6.2), (-14, 23, -6), (14, 23, -6), (30, 23, -5.5), (-30, 23, -5.5)]
    return [(x, -5 - d, z - GIU) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
