"""
Monumento ai Caduti di Gallipoli (viale Giovanni Bovio): gradoni e vasca a quattro lobi, dado con quattro conchiglie da cui scende l'acqua,
fascia di bugnato grezzo, piedistallo con le lastre di marmo, frontoni, festoni d'alloro e obelisco dalla punta tonda.

    blender -b Modelli/gallipoli_caduti.blend --python Modelli/gallipoli_caduti.py [-- bozza]
    blender -b Modelli/gallipoli_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto di visitatori e la foto aerea (Tools/sorgenti/gallipoli_caduti/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Coordinate: origine al centro, davanti = lato della lastra col Bollettino (sud), x verso destra di chi guarda, z da terra, d verso chi guarda, in metri veri.
I quattro lati sono uguali: si modella una faccia e la si gira (lati()). L'acqua la mette il gioco (campo "fontana" in world.json).
I nomi dei caduti e il testo del Bollettino sono righe che non si leggono.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, prism  # noqa: E402
from statue import curva, dipingi, foglia, ingombro, tronco  # noqa: E402

ID = "gallipoli_caduti"
PI, CO, CH, RU, LA, SC, BA, FO, LE, GR = ("gal_pietra", "gal_conci", "gal_chiara", "gal_bugnato", "gal_lastra", "gal_scritte", "gal_bagnata", "gal_fondo", "gal_lettere", "gal_gradoni")
kit.COLORS.update({PI: (0.715, 0.608, 0.485), CO: (0.725, 0.625, 0.500), CH: (0.670, 0.585, 0.470), RU: (0.690, 0.610, 0.500), LA: (0.575, 0.595, 0.600), SC: (0.575, 0.595, 0.600),
                   BA: (0.670, 0.585, 0.470), FO: (0.120, 0.135, 0.105), LE: (0.200, 0.205, 0.210), GR: (0.700, 0.640, 0.540)})
kit.TILE.update({PI: 2.3, CO: 2.5, CH: 1.7, RU: 1.05, LA: 1.6, SC: 1.0, BA: 1.0, FO: 1.5, LE: 1.0, GR: 2.6})
SX = (-1, 1)
WL = 0.62                                                               # mezza larghezza del riquadro con le macchie d'acqua (materiale BA)


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def lati(f, *a):
    """la stessa faccia sui quattro lati: 0 = sud (davanti), 1 = est, 2 = nord, 3 = ovest."""
    for k in range(4):
        c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        kit.frame[:] = [0.0, 0.0, c, s, s, -c]
        f(k, *a)
    kit.set_origin()


def pelle(mat, anelli, chiusa=True):
    """solido che passa per una fila di contorni uguali per numero di punti (x, z, d), dal basso in alto."""
    n, v = len(anelli[0]), [kit.P(*p) for a in anelli for p in a]
    f = [[n * i + k, n * i + (k + 1) % n, n * i + n + (k + 1) % n, n * i + n + k] for i in range(len(anelli) - 1) for k in range(n)]
    if chiusa:
        f += [list(range(n))[::-1], list(range(len(v) - n, len(v)))]
    kit.add(mat, v, f)


def modana(mat, pianta, livelli):
    """modanatura su tutto il giro: pianta(o) = contorno (x, d) allargato di o, livelli = [(z, o)]."""
    pelle(mat, [[(x, z, d) for x, d in pianta(o)] for z, o in livelli])


def quadro(h):
    return lambda o: [(-h - o, -h - o), (h + o, -h - o), (h + o, h + o), (-h - o, h + o)]


def ruota4(q):
    """un quarto di pianta girato quattro volte."""
    out = []
    for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        out += [(x * c - d * s, x * s + d * c) for x, d in q]
    return out


def risalti(o):
    """fusto del piedistallo: il campo di mezzo sporge di più, poi due lesene a scalare fino allo spigolo."""
    a, b, c, e, f = 0.76 + o, 0.90 + o, 1.025 + o, 1.085 + o, 1.150 + o
    return ruota4([(f, a), (e, a), (e, b), (c, b), (c, c), (b, c), (b, e), (a, e), (a, f)])


def lobi(h, c, r, n=14):
    """quadrato di mezzo lato h con un lobo tondo per lato (centro a c dall'asse, raggio r): gradoni e vasca. o allarga tutto."""
    def f(o):
        a, R = h + o, r + o
        x = math.sqrt(max(1e-6, R * R - (a - c) ** 2))
        t0 = math.atan2(a - c, x)
        q = [(a, a)] + [(R * math.cos(t0 + (math.pi - 2 * t0) * i / n), c + R * math.sin(t0 + (math.pi - 2 * t0) * i / n)) for i in range(n + 1)]
        return ruota4(q)
    return f


def rett(mat, a, livelli, dietro):
    """pezzo di trabeazione largo 2a sulla faccia: livelli = [(z, o, d)], con o che allarga ai lati e d la sporgenza."""
    pelle(mat, [[(-a - o, z, dietro), (a + o, z, dietro), (a + o, z, d), (-a - o, z, d)] for z, o, d in livelli])


# ---- gradoni e vasca -----------------------------------------------------------------------------------------------------
GRADO1, GRADO2, VASCA = lobi(3.07, 2.05, 2.88, 18), lobi(3.08, 2.33, 2.33, 18), lobi(2.33, 2.05, 1.47)
ACQUA = 1.20


def urto(anelli, coperchio=True):
    """contorni impilati solo per le collisioni: stessa pianta, molti meno punti."""
    C, n = scultura._COLL, len(anelli[0])
    k = len(C["v"])
    C["v"].extend(kit.P(*p) for a in anelli for p in a)
    C["f"].extend([[k + n * j + i, k + n * j + (i + 1) % n, k + n * j + n + (i + 1) % n, k + n * j + n + i] for j in range(len(anelli) - 1) for i in range(n)])
    if coperchio:
        C["f"].append([k + n * (len(anelli) - 1) + i for i in range(n)])


def gradoni():
    modana(GR, lambda o: [p if max(abs(p[0]), abs(p[1])) > 3.2 else (p[0] * 0.98, p[1] * 0.98) for p in GRADO1(o)], [(-0.12, 0.0), (0.148, 0.0), (0.155, -0.008)])
    g = GRADO2(0)
    alto = [[(x, -0.12, d) for x, d in g], [(x, 0.292, d) for x, d in g], [(x * 0.997, 0.302, d * 0.997) for x, d in g], [(x * 0.80, 0.365, d * 0.80) for x, d in g]]
    pelle(GR, alto)
    for p, z in ((lobi(3.07, 2.05, 2.88, 7), 0.155), (lobi(3.08, 2.33, 2.33, 7), 0.33)):
        urto([[(x, q, d) for x, d in p(0)] for q in (-0.12, z)])


def vasca():
    f = [(0.34, 0.01), (0.555, 0.01), (0.565, -0.005), (0.575, -0.06), (0.61, -0.115), (0.66, -0.145), (0.725, -0.155), (0.74, -0.125), (0.79, -0.06), (0.86, -0.012), (0.94, 0.012),
         (1.02, 0.015), (1.075, -0.004), (1.10, -0.035), (1.105, -0.075), (1.135, -0.075), (1.14, -0.02), (1.165, -0.005), (1.19, -0.02), (1.20, -0.045), (1.215, -0.045), (1.22, 0.022),
         (1.325, 0.022), (1.335, 0.010), (1.335, -0.20), (1.325, -0.215), (0.70, -0.225)]
    a = [[(x, z, d) for x, d in VASCA(o)] for z, o in f]
    pelle(CH, a, chiusa=False)
    n = len(a[0])
    kit.add(FO, [kit.P(x, 0.78, d) for x, d in VASCA(-0.21)], [list(range(n))])                    # fondo sott'acqua
    m = lobi(2.33, 2.05, 1.47, 6)                                       # collisioni: muro della vasca, aperta in cima
    urto([[(x, z, d) for x, d in m(o)] for z, o in ((0.30, 0.0), (1.335, 0.0), (1.335, -0.21), (0.36, -0.21))], False)


# ---- dado con le conchiglie ----------------------------------------------------------------------------------------------
def dado(sol):
    sol(True)
    tronco(CH, [(0.70, 1.575, 1.575), (1.975, 1.560, 1.560)])
    tronco(CH, [(1.975, 1.535, 1.535), (2.150, 1.532, 1.532)])
    sol(False)
    toro = [(2.150 + 0.145 * i / 10, 0.075 * math.sin(math.pi * i / 10)) for i in range(11)]
    modana(PI, quadro(1.525), [(2.150, -0.02)] + toro + [(2.295, -0.02)])
    modana(PI, quadro(1.13), [(2.290, 0.26), (2.330, 0.26), (2.335, 0.155), (2.350, 0.115), (2.385, 0.062), (2.430, 0.026), (2.490, 0.005), (2.515, 0.0)])


def bugnato(sol):
    """fascia di pietra lavorata a vermi: griglia mossa su tutto il giro, buche scure nella texture."""
    h, z0, z1, m, nz = 1.375, 2.510, 3.010, 58, 11
    giro = ruota4([(h, -h + 2 * h * i / m) for i in range(m)])
    anelli = []
    for j in range(nz + 1):
        z, r = z0 + (z1 - z0) * j / nz, []
        for x, d in giro:
            p = Vector((x * 7.5, d * 7.5, z * 7.5))
            s = 0.018 * noise.noise(p) + 0.036 * noise.noise(p * 2.3 + Vector((5, 1, 3))) + 0.004
            s = s * (0.4 if j in (0, nz) else 1.0) - (0.008 if j in (0, nz) else 0.0)
            k = 1 + s / max(abs(x), abs(d))
            r.append((x * k, z, d * k))
        anelli.append(r)
    pelle(RU, anelli)
    sol(True)
    ingombro(-h, h, 2.29, z1, -h, h)
    sol(False)


def conchiglia(k):
    """conchiglia a scodella col labbro che sporge, ghirlanda fasciata attorno con le due punte arricciate e il pomo a spicchi in cima."""
    z0, D = 2.335, 1.56
    # riquadro di muro macchiato dall'acqua, un velo davanti al dado
    v = [kit.P(x, z, 1.5765 - 0.0118 * (z - 0.70)) for x, z in ((-WL, 1.05), (WL, 1.05), (WL, 1.972), (-WL, 1.972))]
    kit.add(BA, v, [[0, 1, 2, 3]])
    nf, per, nt = 11, 6, 9                                              # canne, spicchi per canna, passi dal cardine all'orlo
    tot = nf * per
    A = math.radians(97)

    def orlo(a):
        g = abs(math.degrees(a))
        return float(np.interp(g, [0, 18, 36, 50, 70, 85, 97], [0.690, 0.665, 0.610, 0.545, 0.470, 0.425, 0.385]))

    def sporge(a):
        return float(np.interp(abs(math.degrees(a)), [0, 25, 45, 70, 97], [0.385, 0.345, 0.255, 0.165, 0.130]))

    def punto(i, t):
        a = -A + 2 * A * i / tot
        c = abs(math.sin(math.pi * i / per))                            # 0 sulla costola, 1 in mezzo alla canna
        r = 0.012 + (orlo(a) * (0.965 + 0.055 * c) - 0.012) * t
        fondo = 0.150 - 0.115 * math.sin(math.pi * min(1.0, t * 1.12)) * (1 - 0.35 * (abs(a) / A)) + (sporge(a) - 0.150) * t ** 2.4
        return r * math.sin(a), z0 - r * math.cos(a), D + max(0.022, fondo) - 0.070 * c * t ** 0.7 * (1 - 0.45 * t)
    g = [[punto(i, j / nt) for i in range(tot + 1)] for j in range(nt + 1)]
    lab = [(x * 0.985, z + 0.010, d + 0.020) for x, z, d in g[-1]]                                    # orlo grosso
    lab2 = [(x * 1.030, z0 - (z0 - z) * 1.030, d + 0.010) for x, z, d in g[-1]]
    sotto = [(x * 1.000, z0 - (z0 - z) * 1.005, D + (d - D) * 0.62) for x, z, d in g[-1]]
    muro = [(x * 0.80, z0 - (z0 - z) * 0.88, D) for x, z, d in g[-1]]
    r = g + [lab, lab2, sotto, muro]
    n = tot + 1
    kit.add(BA, [kit.P(*p) for q in r for p in q], [[n * j + i, n * j + i + 1, n * j + n + i + 1, n * j + n + i] for j in range(len(r) - 1) for i in range(tot)])
    # ghirlanda fasciata: due corni che dal basso salgono e si arricciano verso il centro
    for s in SX:
        pts = []
        for i in range(40):                                             # giro esterno, da sotto fin sopra la voluta
            a = math.radians(-80 + 138 * i / 39)
            pts.append((s * 0.487 * math.cos(a), 1.985 + 0.505 * math.sin(a), 1.665 + 0.03 * math.sin(a)))
        cx, cz = s * 0.305, 2.318                                       # occhio della voluta
        for i in range(1, 27):
            a = math.radians(112 + 17.0 * i)
            q = 0.110 - 0.058 * i / 26
            pts.append((cx + s * q * math.cos(a), cz + q * math.sin(a), 1.690 + 0.003 * i))
        fascia(BA, pts, [0.050 + 0.030 * min(1, i / 12) for i in range(40)] + [0.076 - 0.0018 * i for i in range(1, 27)], 0.062, s, 9)
        sfera(BA, pts[-1][0], pts[-1][1], pts[-1][2], 0.030)
    # pomo a sette spicchi e, sotto, le bozze attorno alla bocca
    for i in range(7):
        a = math.radians(-78 + 26 * i)
        x, w = 0.150 * math.sin(a), 0.036
        pt = [(x * (0.80 + 0.20 * math.sin(math.pi * t / 6)), 2.565 - 0.150 * t / 6, 1.60 + (0.12 + 0.17 * math.cos(a)) * (0.35 + 0.65 * math.sin(math.pi * (0.15 + 0.75 * t / 6)))) for t in range(7)]
        kit_filo(CH, pt, w, w * 0.85, 7)
    for i in range(6):
        x = -0.095 + 0.038 * i
        sfera(CH, x, 2.372 - 0.5 * x * x * 6, 1.780, 0.028)
    # raccordo fra pomo e volute
    for s in SX:
        pt = [(s * 0.085, 2.405, 1.76), (s * 0.150, 2.350, 1.745), (s * 0.205, 2.300, 1.725)]
        kit_filo(CH, pt, 0.040, 0.026, 7)


def sfera(mat, x, z, d, r, n=7):
    kit.lathe(mat, x, d, z - r, [(r * (1 - math.cos(t)), r * math.sin(t)) for t in (math.pi * i / 5 for i in range(1, 5))], seg=n)


def bottone(mat, x, z, r, d0, h, seg=16):
    """borchia tonda che guarda avanti: filetto e cupola."""
    scultura.tornito(mat, x, z, [(0.001, d0 - 0.05), (r, d0 - 0.05), (r, d0), (0.90 * r, d0 + 0.18 * h), (0.80 * r, d0 + 0.20 * h), (0.76 * r, d0 + 0.45 * h), (0.55 * r, d0 + 0.82 * h),
                                 (0.28 * r, d0 + h), (0.001, d0 + 1.03 * h)], seg=seg)


def giri(punti):
    """per ogni punto di una linea: posizione e due versi perpendicolari che non si attorcigliano."""
    P = [np.array(p, float) for p in punti]
    T = [P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)] for i in range(len(P))]
    T = [t / np.linalg.norm(t) for t in T]
    u = np.cross(T[0], (0.0, 0.0, 1.0) if abs(T[0][2]) < 0.9 else (1.0, 0.0, 0.0))
    for p, t in zip(P, T):
        u = u - t * (u @ t)
        u = u / np.linalg.norm(u)
        yield p, t, u, np.cross(t, u)


def tubo(mat, punti, raggi, lati_=10, forma=None):
    """tubo chiuso lungo i punti; forma(i, angolo) moltiplica il raggio: fasce, foglie, costole."""
    v, n = [], len(punti)
    for i, (p, t, u, w) in enumerate(giri(punti)):
        for k in range(lati_):
            a = 2 * math.pi * k / lati_
            r = raggi[i] * (forma(i, a) if forma else 1)
            v.append(kit.P(*(p + (u * math.cos(a) + w * math.sin(a)) * r)))
    f = [[i * lati_ + k, i * lati_ + (k + 1) % lati_, (i + 1) * lati_ + (k + 1) % lati_, (i + 1) * lati_ + k] for i in range(n - 1) for k in range(lati_)]
    kit.add(mat, v, f + [list(range(lati_))[::-1], list(range((n - 1) * lati_, n * lati_))])


def kit_filo(mat, punti, r0, r1, n=6):
    m = len(punti) - 1
    tubo(mat, punti, [r0 + (r1 - r0) * i / m for i in range(m + 1)], n)


def fitto(punti, passo):
    """la stessa linea coi punti a passo uguale, ammorbidita."""
    q = [np.array(p, float) for p in punti]
    c = []
    q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    for a, b, e, g in zip(q, q[1:], q[2:], q[3:]):
        c += [0.5 * (2 * b + (e - a) * t + (2 * a - 5 * b + 4 * e - g) * t * t + (3 * b - a - 3 * e + g) * t ** 3) for t in (i / 8 for i in range(8))]
    c.append(q[-2])
    s = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(c, c[1:])])]
    m = max(2, round(s[-1] / passo))
    return [tuple(np.interp(s[-1] * i / m, s, [p[j] for p in c]) for j in range(3)) for i in range(m + 1)]


def fascia(mat, punti, raggi, passo, s=1, lati_=10, fondo=0.15):
    """rotolo fasciato: le pieghe del nastro girano attorno di sbieco."""
    lung, m = [0.0], len(punti)
    for a, b in zip(punti, punti[1:]):
        lung.append(lung[-1] + math.dist(a, b))
    raggi = [float(np.interp(i / (m - 1), np.linspace(0, 1, len(raggi)), raggi)) for i in range(m)]
    tubo(mat, punti, raggi, lati_, lambda i, a: 1.05 - fondo * (1 - abs(math.sin(a * s + math.pi * lung[i] / passo)) ** 0.6))


# ---- piedistallo ---------------------------------------------------------------------------------------------------------
def piedistallo(sol):
    modana(PI, quadro(1.275), [(3.005, 0.0), (3.125, 0.0), (3.130, -0.006)])
    modana(PI, risalti, [(3.120, 0.105), (3.150, 0.105), (3.152, 0.088), (3.182, 0.088), (3.190, 0.082), (3.235, 0.070), (3.275, 0.042), (3.305, 0.022), (3.330, 0.018), (3.332, 0.0),
                         (5.330, 0.0), (5.332, 0.030), (5.365, 0.030), (5.370, 0.050), (5.405, 0.075), (5.420, 0.085), (5.465, 0.085), (5.467, 0.022), (5.555, 0.018), (5.557, 0.030),
                         (5.590, 0.030), (5.605, 0.075), (5.630, 0.075), (5.632, 0.015), (5.690, 0.015), (5.695, 0.060), (5.715, 0.075), (5.740, 0.110), (5.900, 0.110)])
    sol(True)
    ingombro(-1.28, 1.28, 3.0, 3.13, -1.28, 1.28)
    ingombro(-1.10, 1.10, 3.13, 5.90, -1.10, 1.10)
    sol(False)


LASTRA = [(-0.415, 5.140), (-0.415, 4.875), (-0.590, 4.875), (-0.590, 3.520), (-0.440, 3.520), (-0.440, 3.655), (-0.30, 3.634), (-0.15, 3.622), (0.0, 3.618)]


def faccia(k):
    """lastra con la cornice a orecchie, cornicetta a dentelli, mensole, chiavi e frontone."""
    B = 1.150                                                           # filo del campo di mezzo
    dentro = LASTRA + [(-x, z) for x, z in LASTRA[-2::-1]]
    fuori = [(-0.530, 5.245), (-0.530, 4.985), (-0.700, 4.985), (-0.700, 3.390), (-0.325, 3.390), (-0.325, 3.515), (-0.22, 3.480), (-0.11, 3.462), (0.0, 3.456)]
    fuori = fuori + [(-x, z) for x, z in fuori[-2::-1]]
    prism(LA, [(x * 1.02, z) for x, z in dentro], B - 0.05, B + 0.018)
    scultura.anello(PI, dentro, fuori, [(0.0, B - 0.03), (0.0, B + 0.030), (0.16, B + 0.030), (0.18, B + 0.048), (0.42, B + 0.048), (0.46, B + 0.075), (0.60, B + 0.090), (0.64, B + 0.090),
                                        (0.70, B + 0.075), (1.0, B + 0.075), (1.0, B - 0.03)])
    kit.add(SC, [kit.P(x, z, B + 0.0195) for x, z in ((-0.555, 3.73), (0.555, 3.73), (0.555, 4.84), (-0.555, 4.84))], [[0, 1, 2, 3]])
    kit.add(SC, [kit.P(x, z, B + 0.0195) for x, z in ((-0.385, 4.84), (0.385, 4.84), (0.385, 4.965), (-0.385, 4.965))], [[0, 1, 2, 3]])
    data, w = {0: ("IV - XI - MCMXVIII", 0.285), 1: ("XVII - VI - MCMXVIII", 0.335)}.get(k, ("", 0))
    if data:                                                            # le altre due lastre non si vedono in nessuna foto: senza data
        kit.inscription(data, -w, w, 5.045, 0.058, B + 0.0185, LE, 1)
    # cornicetta coi dentelli
    rett(PI, 0.475, [(5.245, 0.0, B + 0.035), (5.268, 0.006, B + 0.050), (5.270, 0.018, B + 0.058), (5.335, 0.018, B + 0.058), (5.340, 0.040, B + 0.100), (5.365, 0.050, B + 0.115), (5.400, 0.075, B + 0.145), (5.430, 0.080, B + 0.150)], B - 0.05)
    for i in range(20):
        x = -0.4655 + 0.049 * i
        box(PI, x - 0.0155, x + 0.0155, 5.285, 5.330, B + 0.03, B + 0.088)
    # mensole che reggono la trabeazione: dado sopra, voluta sotto
    for s in SX:
        x0, x1 = sorted((s * 0.555, s * 0.735))
        kit.wedge(PI, x0, x1, [(B - 0.05, 5.255), (B + 0.140, 5.255), (B + 0.146, 5.262), (B + 0.146, 5.432), (B - 0.05, 5.432)])
        g = [(B - 0.05, 4.965)] + [(B + 0.035 + 0.090 * math.cos(math.radians(a)), 5.045 + 0.082 * math.sin(math.radians(a))) for a in range(-100, 40, 15)] + [(B + 0.122, 5.180), (B + 0.136, 5.256), (B - 0.05, 5.256)]
        kit.wedge(PI, x0 + 0.004, x1 - 0.004, g)
        for e in (x0 + 0.004, x1 - 0.004):                              # occhio della voluta sul fianco
            q = 1 if e > (x0 + x1) / 2 else -1
            kit.tube(PI, (e - q * 0.01, 5.050, B + 0.045), (e + q * 0.012, 5.050, B + 0.045), 0.050, 0.042, 10)
    # trabeazione del campo di mezzo, tre chiavi a cuneo
    rett(PI, 0.755, [(5.430, 0.0, 1.250), (5.485, 0.0, 1.250), (5.487, 0.012, 1.262), (5.550, 0.012, 1.262), (5.555, 0.030, 1.280), (5.590, 0.050, 1.300), (5.615, 0.050, 1.300), (5.620, 0.0, 1.250),
                     (5.800, 0.0, 1.250), (5.805, 0.025, 1.275), (5.835, 0.030, 1.280), (5.870, 0.070, 1.320), (5.900, 0.075, 1.325), (5.912, 0.090, 1.340), (5.935, 0.090, 1.340)], 1.0)
    for v, d in (([(-0.088, 5.438), (0.088, 5.438), (0.128, 5.930), (-0.128, 5.930)], 1.375), ([(-0.275, 5.445), (-0.125, 5.445), (-0.155, 5.868), (-0.375, 5.868)], 1.330), ([(0.125, 5.445), (0.275, 5.445), (0.375, 5.868), (0.155, 5.868)], 1.335)):
        cunei(v, d)
    # frontone: cornice orizzontale, due spioventi a gradini, timpano incassato con dentro un frontoncino
    rett(PI, 0.985, [(5.925, 0.0, 1.420), (5.930, 0.015, 1.462), (6.000, 0.015, 1.462), (6.005, 0.030, 1.482), (6.022, 0.038, 1.505), (6.045, 0.048, 1.530), (6.052, 0.048, 1.530)], 0.95)
    spioventi(PI, 1.038, 6.610, 6.050, 0.048, 1.530)
    spioventi(PI, 0.955, 6.565, 6.050, 0.085, 1.500)
    spioventi(PI, 0.790, 6.482, 6.050, 0.110, 1.425)
    prism(CH, [(-0.62, 6.050), (0.62, 6.050), (0.0, 6.395)], 0.95, 1.270)
    spioventi(PI, 0.440, 6.290, 6.050, 0.050, 1.360)
    prism(CH, [(-0.36, 6.050), (0.36, 6.050), (0.0, 6.250)], 1.20, 1.320)


def cunei(v, d):
    a, b, c, e = v
    k = 0.010
    z0, z1 = a[1], c[1]
    m = [(a[0] + k, z0 + k), (b[0] - k, z0 + k), (c[0] - k, z1 - k), (e[0] + k, z1 - k)]
    kit.add(CH, [kit.P(x, z, q) for w, q in ((v, 1.2), (v, d - k), (m, d)) for x, z in w],
            [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(2) for j in range(4)] + [[3, 2, 1, 0], [8, 9, 10, 11]])


def spioventi(mat, w, apice, base, h, d):
    """i due spioventi di un frontone in un pezzo solo, spessi h (misurati in verticale)."""
    q = w - h * w / (apice - base)
    o, i = [(-w, base), (0.0, apice), (w, base)], [(-q, base), (0.0, apice - h), (q, base)]
    v = [kit.P(x, z, e) for e in (0.95, d) for x, z in o + i]
    f = []
    for b in (0, 6):
        f += [[b + 0, b + 1, b + 4, b + 3], [b + 1, b + 2, b + 5, b + 4]]
    f += [[0, 1, 7, 6], [1, 2, 8, 7], [3, 4, 10, 9], [4, 5, 11, 10], [0, 3, 9, 6], [2, 5, 11, 8]]
    kit.add(mat, v, f)


def angoli(k):
    """agli spigoli la cornice sporge meno e gira l'angolo: un dado per spigolo."""
    l = [(5.735, 1.330), (5.740, 1.410), (5.850, 1.410), (5.855, 1.425), (5.880, 1.435), (5.910, 1.458), (5.930, 1.470), (5.955, 1.473)]
    a = 1.115                                                           # fra qui e il frontone passa il capo del festone
    pelle(PI, [[(a, z, a), (h, z, a), (h, z, h), (a, z, h)] for z, h in l] + [[(a, 6.000, a), (1.20, 6.000, a), (1.20, 6.000, 1.20), (a, 6.000, 1.20)]])


# ---- festoni -------------------------------------------------------------------------------------------------------------
def alloro(punti, r, verso, passo=0.058, giro=8, salta=None):
    """rotolo di foglie d'alloro a squame lungo i punti; le foglie verso il muro non si fanno."""
    p = fitto(punti, passo)
    tubo(CH, p, [r * 0.88] * len(p), 8)
    m, rng = np.array(verso, float), random.Random(len(p))
    for i, (c, t, u, w) in enumerate(giri(p)):
        if i == len(p) - 1:
            break
        for k in range(giro):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / giro
            f = u * math.cos(a) + w * math.sin(a)
            if f @ m < -0.45:
                continue
            l = np.cross(t, f)
            scaglia(c + f * r * 0.86, c + t * passo * rng.uniform(1.6, 2.0) + f * r * rng.uniform(1.03, 1.12) + l * r * rng.uniform(-0.12, 0.12), f, l, r * rng.uniform(0.32, 0.38))


def scaglia(a, b, su, lato, w):
    """una foglia a squama: piramide bassa chiusa, sei facce."""
    m = a + (b - a) * 0.50
    v = [a, m - lato * w, b, m + lato * w, m + su * 0.012, m - su * 0.02]
    kit.add(CH, [kit.P(*q) for q in v], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]])


def festone(k):
    """rotolo d'alloro che dalle borchie si gonfia in avanti sopra il frontone, posato su un piano inclinato; ai lati ricade fin sulla cornice."""
    c = [(0.0, 6.770, 1.375), (0.12, 6.774, 1.370), (0.24, 6.785, 1.345), (0.40, 6.835, 1.270), (0.55, 6.905, 1.180), (0.64, 6.955, 1.125)]
    for s in SX:
        q = [(s * x, z, d) for x, z, d in c]
        alloro(q[:1:-1], 0.108, (0, 0.2, 1))
        fascia(CH, fitto([q[2], q[1], (s * 0.006, 6.770, 1.375)], 0.019), [0.106, 0.118, 0.116, 0.110], 0.076, s, 14, 0.24)
        # sopra la borchia il rotolo è fasciato e gira in giù
        fascia(CH, fitto([q[4], (s * 0.655, 6.965, 1.115), (s * 0.755, 6.985, 1.100), (s * 0.838, 6.925, 1.100), (s * 0.862, 6.840, 1.100)], 0.019), [0.102, 0.096], 0.076, -s, 14, 0.24)
        bottone(CH, s * 0.725, 6.825, 0.100, 1.135, 0.085)
        alloro([(s * 0.862, 6.850, 1.100), (s * 0.862, 6.62, 1.105), (s * 0.866, 6.44, 1.125), (s * 0.880, 6.28, 1.175), (s * 0.915, 6.15, 1.260)], 0.090, (0, 0.3, 1))
        scultura.chiocciola(CH, s * 0.540, 6.735, 0.066, 1.02, 1.130, -s, 1.4, 0.34)
        scultura.chiocciola(CH, s * 0.632, 6.705, 0.038, 1.02, 1.110, s, 1.2, 0.36)
        nappa(s)
    v = [kit.P(x, z, d) for x, z, d in ((-0.72, 6.05, 0.98), (0.72, 6.05, 0.98), (0.64, 6.70, 0.98), (-0.64, 6.70, 0.98), (-0.72, 6.05, 1.36), (0.72, 6.05, 1.36), (0.64, 6.70, 1.060), (-0.64, 6.70, 1.060))]
    kit.add(PI, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def nappa(s):
    """capo del festone che scavalca la cornice e pende sotto con un ricciolo: anello, pieghe, voluta."""
    fascia(CH, fitto([(s * 0.905, 6.175, 1.235), (s * 0.985, 6.085, 1.340), (s * 1.050, 5.990, 1.435), (s * 1.068, 5.880, 1.440)], 0.020), [0.092, 0.062], 0.076, s, 12, 0.24)
    p = [(1.115, 5.90), (1.005, 5.90), (0.985, 5.78), (0.945, 5.67), (0.865, 5.60), (0.845, 5.52), (0.870, 5.435), (0.930, 5.400), (1.010, 5.420), (1.085, 5.500), (1.125, 5.620), (1.130, 5.760)]
    prism(CH, [(s * x, z) for x, z in p], 1.05, 1.350)
    for a, b, c, e in ((1.095, 1.108, 1.075, 0.985), (1.062, 1.068, 1.030, 0.955), (1.028, 1.026, 0.975, 0.905)):
        kit_filo(CH, fitto([(s * a, 5.92, 1.450), (s * b, 5.76, 1.385), (s * c, 5.585, 1.358), (s * e, 5.475 - 0.02 * (a - 1), 1.350)], 0.07), 0.020, 0.013, 6)
    scultura.chiocciola(CH, s * 0.925, 5.500, 0.072, 1.28, 1.385, -s, 1.5, 0.30)
    bottone(CH, s * 0.925, 5.500, 0.020, 1.378, 0.018, 8)


# ---- parte alta ----------------------------------------------------------------------------------------------------------
def alto(sol):
    sol(True)
    tronco(PI, [(5.90, 1.01, 1.01), (7.135, 1.005, 1.005), (7.142, 0.998, 0.998)])
    sol(False)
    tronco(PI, [(7.135, 0.862, 0.862), (7.355, 0.862, 0.862), (7.360, 0.856, 0.856)])
    tronco(PI, [(7.355, 0.782, 0.782), (7.475, 0.782, 0.782), (7.480, 0.776, 0.776)])
    tronco(PI, [(7.475, 0.725, 0.725), (7.500, 0.722, 0.722), (7.545, 0.692, 0.692), (7.610, 0.660, 0.660), (7.700, 0.636, 0.636), (7.800, 0.624, 0.624), (7.930, 0.622, 0.622)])
    tronco(PI, [(7.925, 0.632, 0.632), (7.940, 0.632, 0.632), (7.945, 0.645, 0.645), (7.965, 0.668, 0.668), (7.970, 0.680, 0.680), (8.030, 0.684, 0.684), (8.035, 0.694, 0.694), (8.070, 0.700, 0.700), (8.072, 0.655, 0.655), (8.105, 0.650, 0.650)])
    sol(True)
    ingombro(-0.86, 0.86, 7.13, 7.48, -0.86, 0.86)
    ingombro(-0.68, 0.68, 7.48, 8.10, -0.68, 0.68)
    sol(False)


def capitello(k):
    """coppa con due volute per faccia, e il risalto in mezzo alla tavola di sopra."""
    c = [(0.0, 7.535), (0.16, 7.545), (0.30, 7.590), (0.405, 7.665), (0.480, 7.745), (0.522, 7.825)]
    c = [(p[0], p[1]) for p in scultura.curva(c, 4)]
    pieno = [(-x, z) for x, z in c[::-1]] + c[1:] + [(0.47, 7.80), (0.36, 7.86), (0.21, 7.93), (-0.21, 7.93), (-0.36, 7.86), (-0.47, 7.80)]
    n = len(pieno)
    f = lambda z: float(np.interp(z, [7.5, 7.545, 7.61, 7.70, 7.80, 7.93], [0.722, 0.692, 0.660, 0.636, 0.624, 0.622]))
    kit.add(PI, [kit.P(x, z, f(z) + q) for q in (-0.05, 0.022) for x, z in pieno], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    for s in SX:
        kit_filo(PI, [(s * x, z, f(z) + 0.022) for x, z in c], 0.017, 0.020, 6)
        scultura.chiocciola(PI, s * 0.452, 7.815, 0.078, 0.60, 0.688, s, 1.25, 0.36)
        bottone(PI, s * 0.452, 7.815, 0.034, 0.690, 0.034, 12)
    rett(PI, 0.205, [(7.925, 0.0, 0.662), (7.945, 0.0, 0.672), (7.965, 0.020, 0.695), (8.030, 0.022, 0.708), (8.035, 0.030, 0.718), (8.072, 0.032, 0.724)], 0.55)


def H(z):
    """mezza larghezza dell'obelisco alla quota z: rastremato dritto, poi la punta tonda."""
    a = 0.600 + (0.430 - 0.600) * (z - 8.10) / (14.02 - 8.10)
    return a if z <= 14.02 else 0.430 * math.sqrt(max(0.0, 1 - ((z - 14.02) / 0.985) ** 2.15))


def obelisco(sol):
    base, cima = 8.10, 13.72
    tronco(CO, [(z, H(z) - 0.022, H(z) - 0.022) for z in (base, cima)])
    liv = [13.72, 14.02, 14.20, 14.38, 14.55, 14.70, 14.82, 14.91, 14.97, 14.998]
    n = 5
    anelli = []                                                         # punta: quadrata sotto, spigoli sempre più tondi
    for z in liv:
        h, t = H(z) - (0.022 if z <= 14.02 else 0.010), max(0.0, (z - 14.02) / 0.98)
        r = []
        for q in range(4):
            for i in range(n):
                a = math.radians(-45 + 90 * i / n + 90 * q)
                k = (1 - t * 0.55) / max(abs(math.cos(a)), abs(math.sin(a))) + t * 0.55 * 1.10
                r.append((max(0.012, h) * k * math.cos(a), z, max(0.012, h) * k * math.sin(a)))
        anelli.append(r)
    pelle(CO, anelli)
    # strisce agli spigoli, un filo più in fuori del pannello
    for sx in SX:
        for sd in SX:
            for z0, z1 in [(base, cima)] + [(13.750 + 0.062 * i, 13.784 + 0.062 * i) for i in range(4)]:
                w0, w1 = 0.170 - 0.020 * (z0 - base) / 5.6, 0.170 - 0.020 * (z1 - base) / 5.6
                pelle(CO, [[(sx * (H(z) - a), z, sd * (H(z) - b)) for a, b in ((0, 0), (0, w), (0.10, w), (0.10, 0.10), (w, 0.10), (w, 0))] for z, w in ((z0, w0), (z1, w1))])
            # fronde lungo gli spigoli della punta, col capo che pende
            pt = []
            for i in range(12):
                z = 14.045 + 0.74 * (i / 11) ** 0.9
                t = max(0.0, (z - 14.02) / 0.98)
                h = H(z) * ((1 - t * 0.55) * 1.0 + t * 0.55 * 0.78) - 0.018
                pt.append((sx * h, z, sd * h))
            pt = fitto(pt, 0.030)
            tubo(CH, pt, [0.058 - 0.046 * (i / len(pt)) ** 2 for i in range(len(pt))], 7, lambda i, a: 1.08 if i % 3 else 0.80)
    sol(True)
    v = scultura._COLL
    q = len(v["v"])
    v["v"].extend(kit.P(sx * h, z, sd * h) for z, h in ((8.1, 0.60), (14.05, 0.43), (14.95, 0.12)) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
    v["f"].extend([[q + 4 * i + j, q + 4 * i + (j + 1) % 4, q + 4 * i + 4 + (j + 1) % 4, q + 4 * i + 4 + j] for i in range(2) for j in range(4)] + [[q + 8, q + 9, q + 10, q + 11]])
    sol(False)


def piede_obelisco(k):
    """riga di dentelli col quadretto in mezzo, al piede di ogni faccia."""
    d = H(8.2)
    box(CH, -0.445, 0.445, 8.225, 8.275, d - 0.08, d + 0.012)
    box(CH, -0.445, 0.445, 8.120, 8.150, d - 0.08, d + 0.006)
    for i in range(7):
        for s in SX:
            x = s * (0.205 + 0.036 * i)
            box(CH, x - 0.012, x + 0.012, 8.148, 8.230, d - 0.08, d + 0.004)
    box(CH, -0.175, 0.175, 8.115, 8.300, d - 0.08, d + 0.028)


# ---- colori --------------------------------------------------------------------------------------------------------------
def macchie(ob):
    """conchiglia, ghirlanda e muro attorno: la texture è una sola tavola larga 2 WL, così il nero dell'acqua cade dove cade l'acqua."""
    me, k = ob.data, ob.data.materials.find(BA)
    uv = me.uv_layers[0].data
    for p in me.polygons:
        if p.material_index != k:
            continue
        c = p.center
        q = abs(c.y) > abs(c.x)
        s = (1 if c.y < 0 else -1) if q else (1 if c.x > 0 else -1)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            x = s * (v.x if q else v.y)
            uv[li].uv = ((x + 0.66) / 1.32, (v.z - 1.04) / 1.56)


def texture():
    rng = np.random.default_rng(1924)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        B = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (B(0, 0) * (1 - fx) + B(1, 0) * fx) * (1 - fy) + (B(0, 1) * (1 - fx) + B(1, 1) * fx) * fy

    n = 256
    base = lambda nome, a: np.array(kit.COLORS[nome]) * (1 + morbido(n, 5, 4) * a + morbido(n, 26, 6) * a * 0.8 + morbido(n, 50, 50) * a * 0.6 + rng.uniform(-0.025, 0.025, (n, n)))[..., None]

    def pietra(nome, a, ruggine=0.0, grigio=0.0, giunte=()):
        """tinta calda con chiazze ocra, colature grigie e, se servono, i giunti dei conci."""
        def f(u, v):
            t = base(nome, a)
            o = np.clip(morbido(n, 6, 7) + 0.5 * morbido(n, 20, 12) - 0.35, 0, 0.7)[..., None] * ruggine
            g = np.clip(morbido(n, 24, 4) + morbido(n, 8, 5) * 0.6 - 0.45, 0, 0.6)[..., None] * grigio
            t = t * (1 - o) + np.array((0.660, 0.440, 0.255)) * o
            t = t * (1 - g) + np.array((0.390, 0.360, 0.300)) * g
            for z in giunte:
                t = t * (1 - 0.30 * np.exp(-((v - z) * n / 0.75) ** 2) * (0.75 + 0.5 * morbido(n, 9, 3)))[..., None]
            return t
        return f

    def vermi(u, v):
        """bugnato: buche allungate scure con l'orlo chiaro."""
        t = base(RU, 0.05)
        q = morbido(n, 44, 52) + 0.55 * morbido(n, 80, 90)
        b, c = np.clip((q - 0.30) * 2.4, 0, 1)[..., None], np.clip((-q - 0.25) * 1.8, 0, 1)[..., None]
        return t * (1 - 0.12 * b) * (1 + 0.06 * c)

    def righe(u, v):
        """testo fitto a righe piene: nessuna parola vera."""
        t = np.array(kit.COLORS[SC]) * (1 + morbido(n, 6, 5) * 0.06 + morbido(n, 30, 9) * 0.05 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
        px, py = np.meshgrid(np.arange(n), np.arange(n))
        largo = rng.uniform(0.0, 1.0, (n // 8 + 1, n // 3 + 1))
        scritto = (py % 8 > 2) & (py % 8 < 7) & (largo[py // 8, px // 3] > 0.14)
        tratto = rng.random((n, n)) < 0.62
        return np.where((scritto & tratto)[..., None], t * 0.60, t)

    def bagnata(u, v):
        """tavola larga 1,32 m e alta 1,56: canne nere dove l'acqua scende dal cardine al labbro, grigie ai lati, pietra chiara in alto; nastri sulla
        ghirlanda; sotto, muschio e la striscia nera giù per il muro."""
        t = base(BA, 0.06)
        x, z = u * 1.32 - 0.66, v * 1.56 + 1.04
        m = 0.06 * morbido(n, 9, 7) + 0.04 * morbido(n, 26, 10)
        g, r = np.degrees(np.arctan2(np.abs(x), 2.335 - z)), np.hypot(x, 2.335 - z)
        q = np.hypot(x, z - 1.985)                                      # distanza dal centro della ghirlanda
        canna = 97 * 2 / 11
        k = np.abs(((g + canna / 2) % canna) / canna - 0.5) * 2         # 1 sulle costole, 0 in mezzo alla canna
        dentro = r < np.interp(g, [0, 18, 36, 50, 70, 85, 97], [0.72, 0.70, 0.645, 0.58, 0.505, 0.455, 0.41])
        scuro = np.interp(g + 110 * m, [0, 22, 34, 48, 64], [1.0, 0.94, 0.64, 0.26, 0.0]) * np.clip((r + 0.02) / 0.04, 0, 1)
        scuro = scuro * (1 - 0.22 * np.clip((k - 0.72) / 0.28, 0, 1)) + 0.10 * np.clip((r - 0.36) / 0.1, 0, 1) * (g < 60)
        # fuori dalla conchiglia: nero sotto il labbro, poi la striscia sul muro che si allarga
        meta = np.interp(z, [1.04, 1.18, 1.32, 1.46, 1.60, 1.74], [0.50, 0.42, 0.33, 0.30, 0.37, 0.40])
        sotto = np.clip((meta + 1.3 * m - np.abs(x)) / 0.07, 0, 1) * np.clip((1.86 - z) / 0.16, 0, 1) * 0.92
        orlo = np.clip((meta + 0.16 + 2 * m - np.abs(x)) / 0.16, 0, 1) * np.clip((1.74 - z) / 0.22, 0, 1) * 0.45
        s = np.clip(np.where(dentro, scuro, np.maximum(sotto, orlo)), 0, 1)[..., None]
        # nastri di sbieco sulla ghirlanda, colature ruggine
        a = np.arctan2(z - 1.985, np.abs(x))
        nastro = np.abs(np.sin(a * 15 + q * 34 + 1.2 * np.sin(a * 5)))
        anello = (np.clip((q - 0.40) / 0.03, 0, 1) * np.clip((0.575 - q) / 0.02, 0, 1) * ~dentro * np.clip((z - 1.46) / 0.14, 0, 1))[..., None]
        t = t * (1 - anello + anello * (0.70 + 0.36 * nastro ** 0.5)[..., None])
        rug = (np.clip(morbido(n, 14, 8) + 0.6 * morbido(n, 30, 12) - 0.10, 0, 0.6) * (q > 0.40))[..., None]
        t = t * (1 - rug) + np.array((0.560, 0.400, 0.265)) * rug
        t = np.where(dentro[..., None], t * (1 - 0.16 * np.clip((k - 0.8) / 0.2, 0, 1)[..., None]), t)
        mus = np.clip(morbido(n, 16, 16) + 0.5 * morbido(n, 40, 40), 0, 1)[..., None] * (z < 1.95)[..., None]
        nero = np.array((0.085, 0.084, 0.078)) * (1 - mus) + np.array((0.150, 0.155, 0.085)) * mus
        return t * (1 - s) + nero * s

    fai = lambda nome, f: dipingi(nome, n, f, "gallipoli_cad_" + nome.split("_", 1)[1])
    unita = lambda nome, a: (lambda u, v: base(nome, a))
    return {PI: fai(PI, pietra(PI, 0.045, 0.45, 0.25)), CO: fai(CO, pietra(CO, 0.035, 0.25, 0.16, (0.10, 0.35, 0.60, 0.85))), CH: fai(CH, pietra(CH, 0.055, 0.40, 0.30)), RU: fai(RU, vermi), LA: fai(LA, unita(LA, 0.07)),
            SC: fai(SC, righe), BA: fai(BA, bagnata), FO: fai(FO, unita(FO, 0.15)), LE: fai(LE, unita(LE, 0.03)), GR: fai(GR, pietra(GR, 0.05, 0.25, 0.35))}


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    gradoni()
    vasca()
    dado(sol)
    lati(conchiglia)
    bugnato(sol)
    piedistallo(sol)
    lati(faccia)
    lati(angoli)
    alto(sol)
    lati(festone)
    lati(capitello)
    obelisco(sol)
    lati(piede_obelisco)
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    macchie(ob)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.05
    ob["lod1_fermi"] = ",".join((SC, LA, CO, GR))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
