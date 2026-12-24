"""
Castello Acquaviva-Personè di Nardò (nardo_castello): facciata a bugne di De Maglie, quattro torrioni, mastio, fianco di carparo, cortile con la
scala, gradinata e rampe davanti, casa bassa addossata su Via Roma.

    blender -b Modelli/nardo_castello.blend --python Modelli/nardo_castello.py [-- bozza]
    blender -b Modelli/nardo_castello.blend --python Tools/blender_landmark.py -- esporta

Piano di lavoro: origine a metà della facciata, sul filo del muro; x verso destra per chi guarda la facciata, y verso l'interno. Le quote qui dentro
partono dal piazzale davanti al portone: la strada è 1,60 m più in basso (F) e alla fine tutto viene alzato di F.
Fonti e misure: Tools/sorgenti/nardo_castello/.

Si sale dalla gradinata o dalle rampe, si passa sotto il portone e si gira il cortile, scala e ballatoio compresi.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import P, box  # noqa: E402
from scultura import taglia  # noqa: E402

ID = "nardo_castello"
FC, BG, SP, CH, SH, GI, MC, CO, TO, TR, MA, CR, GA, GE, RO, PV, SC, MU, VE, LE, FE, BU, AR, BI, TE, VD, RS, AI, DT, PO = ("cas_" + n for n in (
    "fondo", "bugne", "cornici", "conchiglie", "rilievi", "girali", "merli", "carparo", "torre", "torrealta", "mastio", "cortile", "scala", "tetto",
    "tettorosso", "chianche", "gradini", "muretti", "vetri", "legno", "ferro", "buio", "arancio", "bianco", "terra", "verde", "rosso", "intonaco", "beccatelli", "porte"))
kit.COLORS.update({
    FC: (0.63, 0.515, 0.36), BG: (0.88, 0.755, 0.555), SP: (0.90, 0.785, 0.595), CH: (0.89, 0.765, 0.57), SH: (0.91, 0.795, 0.61), GI: (0.87, 0.745, 0.55), MC: (0.55, 0.49, 0.39),
    CO: (0.76, 0.64, 0.475), TO: (0.62, 0.52, 0.375), TR: (0.775, 0.685, 0.545), MA: (0.70, 0.62, 0.48), CR: (0.875, 0.755, 0.56), GA: (0.89, 0.785, 0.60), GE: (0.66, 0.63, 0.57),
    RO: (0.60, 0.48, 0.38), PV: (0.70, 0.63, 0.52), SC: (0.74, 0.68, 0.565), MU: (0.76, 0.67, 0.50), VE: (0.12, 0.15, 0.19), LE: (0.20, 0.135, 0.10), FE: (0.17, 0.16, 0.16),
    BU: (0.075, 0.065, 0.055), AR: (0.90, 0.69, 0.43), BI: (0.92, 0.905, 0.87), TE: (0.43, 0.33, 0.21), VD: (0.10, 0.42, 0.24), RS: (0.72, 0.12, 0.13), AI: (0.86, 0.73, 0.52), DT: (0.74, 0.645, 0.495), PO: (0.24, 0.16, 0.115)})
kit.TILE.update({FC: 4.16, BG: 3.0, SP: 3.0, CH: 2.0, SH: 1.0, GI: 1.15, MC: 1.6, CO: 5.6, TO: 5.0, TR: 6.0, MA: 4.6, CR: 5.0, GA: 5.0, GE: 5.0, RO: 5.0, PV: 4.4, SC: 3.0, MU: 4.0,
                 VE: 1.6, LE: 1.2, FE: 1.0, BU: 1.0, AR: 5.0, BI: 3.0, TE: 4.0, VD: 1.0, RS: 1.0, AI: 4.0, DT: 1.6, PO: 1.2})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (FC, BG, CH, CO, TO, TR, MA, CR, GE, RO, PV, VE, BU, AR, TE, MU, GA, BI, VD, RS, SC, AI, DT, LE, PO, GI)     # il verso lo decide la ricetta

F = 1.60                                                                       # piazzale sopra la strada
ST = -F - 0.10                                                                 # piede dei muri, appena sotto la strada
X = 22.32                                                                      # mezza facciata
XC, DC = 6.30, 0.35                                                            # avancorpo di mezzo
ZC = 12.97                                                                     # cima del cornicione
CEST, REST = (-30.5, 1.0), 4.25                                                # torrione a levante (a sinistra della facciata)
CNOR, RNOR = (26.4, -0.9), 4.25                                                # torrione a tramontana (a destra)
CPON, RPON = (23.1, 43.1), 6.5                                                 # torrione a ponente
SUD = [(-24.15, 23.9), (-28.3, 24.0), (-28.6, 27.6), (-29.6, 29.3), (-29.9, 31.2), (-29.3, 33.2), (-27.9, 35.0), (-25.6, 36.5), (-23.3, 35.2), (-21.4, 33.0), (-20.4, 30.6), (-19.9, 27.2)][::-1]
FIANCO = [(-24.75, 24.4), (-23.75, 6.40)]                                      # muro di carparo a levante
CORTINA = [(22.05, 31.9), (11.5, 32.6), (-5.8, 30.1), (-18.6, 28.1), (-24.6, 26.0), (-24.75, 24.4)]
CORTE = [(-4.3, 8.5), (9.3, 8.5), (9.3, 22.8), (-4.3, 21.3)]
RA, IA = 1.60, 2.70                                                            # androne: raggio e imposta della volta
LUCI = [(-18.38, 1.02, 0), (-11.27, 2.66, 1), (11.05, 2.64, 1), (18.0, 1.13, 0)]     # finestre delle ali al piano nobile: asse, luce, bifora


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def parete(a, b):
    """piano di lavoro lungo a -> b: x da a, d verso chi sta a destra di chi cammina."""
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    kit.frame[:] = [a[0], a[1], ux, uy, uy, -ux]
    return n


def urta(v, f):
    c = scultura._COLL
    o = len(c["v"])
    c["v"].extend(v)
    c["f"].extend([[i + o for i in q] for q in f])


def urta_box(x0, x1, z0, z1, d0, d1):
    urta([P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def urta_giro(pl, z0, z1):
    """muro sottile lungo la spezzata, da guardare stando a destra di chi cammina."""
    for a, b in zip(pl, pl[1:]):
        urta([(*p, z) for z in (z0, z1) for p in (a, b)], [[0, 1, 3, 2]])


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def ogiva(cx, r, zi, z0, n=10):
    """vano ad arco tondo, in senso antiorario."""
    return [(cx - r, z0), (cx + r, z0)] + kit.arc_pts(cx, zi, r, r, 0, math.pi, n)


def liscio(mat, bordo, fori=(), d=0.0, sp=None):
    """muro piano con vani veri: fori = [(contorno antiorario, quanto rientra, materiale del fondo o None)]."""
    v, f = taglia(bordo, [c for c, _, _ in fori])
    f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) - (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) > 0 else t[::-1] for t in f]
    kit.add(mat, [P(x, z, d) for x, z in v], f)
    for c, r, m in fori:
        n = len(c)
        kit.add(sp or mat, [P(x, z, d) for x, z in c] + [P(x, z, d - r) for x, z in c], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
        if m:
            kit.add(m, [P(x, z, d - r) for x, z in c], [list(range(n))])


def foglio(mat, bordo, z, buchi=(), urto=True, vista=True):
    """piano orizzontale (o a quote diverse: z può essere una funzione di x, y) visto da sopra."""
    v, f = taglia(bordo, list(buchi))
    v = [(x, y, z(x, y) if callable(z) else z) for x, y in v]
    f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) - (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) > 0 else t[::-1] for t in f]
    if vista:
        kit.add(mat, v, f)
    if urto:
        urta(v, f)


def bugna(mat, q, d0, d1, c, fronte=None):
    """concio con gli spigoli smussati: q = quattro punti (x, z) antiorari; c = smusso."""
    cx, cz = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
    s = []
    for i in range(4):
        a, b, e = q[i - 1], q[i], q[(i + 1) % 4]
        l1, l2 = math.dist(a, b), math.dist(b, e)
        u, w = ((a[0] - b[0]) / l1, (a[1] - b[1]) / l1), ((e[0] - b[0]) / l2, (e[1] - b[1]) / l2)
        k = c / max(0.35, abs(u[0] * w[1] - u[1] * w[0]))
        s.append((b[0] + k * (u[0] + w[0]), b[1] + k * (u[1] + w[1])))
    v = [P(x, z, d0) for x, z in q] + [P(x, z, d1) for x, z in s]
    kit.add(mat, v, [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def scatola(mat, x0, x1, z0, z1, d0, d1, facce="fsgdu"):
    """scatola col verso giusto: f fronte, s sotto, g sinistra, d destra, u sopra, r retro."""
    v = [P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    q = {"f": [4, 5, 7, 6], "r": [1, 0, 2, 3], "s": [0, 1, 5, 4], "u": [6, 7, 3, 2], "g": [0, 4, 6, 2], "d": [5, 1, 3, 7]}
    kit.add(mat, v, [q[k] for k in facce])


def asta(mat, a, b, r):
    """tondino a tre facce, senza tappi."""
    import mathutils
    a, b = mathutils.Vector(a), mathutils.Vector(b)
    n = (b - a).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    v = [tuple(p + (u * math.cos(t) + w * math.sin(t)) * r) for p in (a, b) for t in (0, 2.0944, 4.1888)]
    kit.add(mat, v, [[k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k] for k in range(3)])


def ringhiera(a, b, h=0.95, passo=0.14, urto=True):
    """a e b punti (x, y, z): segue anche una scala."""
    L = math.dist(a[:2], b[:2])
    q = lambda t, zz: (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L, a[2] + (b[2] - a[2]) * t / L + zz)
    for zz in (0.12, h):
        asta(FE, q(0, zz), q(L, zz), 0.022)
    n = max(1, round(L / 1.6))
    for i in range(n + 1):
        asta(FE, q(L * i / n, 0), q(L * i / n, h + 0.05), 0.026)
    k = round(L / passo)
    for i in range(1, k):
        asta(FE, q(L * i / k, 0.12), q(L * i / k, h), 0.011)
    if urto:
        urta([q(t, zz) for zz in (0, h) for t in (0, L)], [[0, 1, 3, 2]])


def scosta(pl, o):
    """spezzata in pianta spostata di o verso destra di chi cammina, ad angolo giusto."""
    n = []
    for a, b in zip(pl, pl[1:]):
        l = math.dist(a, b)
        n.append(((b[1] - a[1]) / l, (a[0] - b[0]) / l))
    out = []
    for i, p in enumerate(pl):
        a, b = n[max(0, i - 1)], n[min(len(n) - 1, i)]
        k = max(0.35, 1 + a[0] * b[0] + a[1] * b[1])
        out.append((p[0] + o * (a[0] + b[0]) / k, p[1] + o * (a[1] + b[1]) / k))
    return out


def nastro(mat, pl, prof):
    """superficie lungo una spezzata in pianta: prof = [(sporgenza, z)] dal basso in alto."""
    ll = [scosta(pl, o) for o, _ in prof]
    n = len(prof)
    kit.add(mat, [(*ll[j][i], prof[j][1]) for i in range(len(pl)) for j in range(n)],
            [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(len(pl) - 1) for j in range(n - 1)])


def passi(pl, passo, da=0.0, a=0.0):
    """punti ogni `passo` metri lungo la spezzata: (centro x, y, direzione x, y)."""
    L = [math.dist(p, q) for p, q in zip(pl, pl[1:])]
    n = max(1, round((sum(L) - da - a) / passo))
    out = []
    for i in range(n):
        s = da + (sum(L) - da - a) * (i + 0.5) / n
        for (p, q), l in zip(zip(pl, pl[1:]), L):
            if s <= l + 1e-6:
                break
            s -= l
        out.append((p[0] + (q[0] - p[0]) * s / l, p[1] + (q[1] - p[1]) * s / l, (q[0] - p[0]) / l, (q[1] - p[1]) / l))
    return out


def su(p):
    """piano di lavoro centrato in un punto di passi()."""
    kit.frame[:] = [p[0], p[1], p[2], p[3], p[3], -p[2]]


def corda(mat, pl, z, o, r, passo):
    """cordone attorcigliato lungo una spezzata in pianta, solo la faccia che si vede."""
    pl = scosta(pl, o)
    pt = []
    for a, b in zip(pl, pl[1:]):
        l = math.dist(a, b)
        n = max(1, round(l / passo)) * 2
        pt += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, (b[1] - a[1]) / l, (a[0] - b[0]) / l) for i in range(n)]
    pt.append((*pl[-1], *pt[-1][2:]))
    v = []
    for i, (x, y, nx, ny) in enumerate(pt):
        rr = r if i % 2 else 0.62 * r
        for k, g in enumerate((-1.35, 0.0, 1.35)):
            e = passo * 0.42 * (k - 1)                                          # i fili corrono di sbieco
            c, s = math.cos(g), math.sin(g)
            v.append((x + nx * rr * c - ny * e, y + ny * rr * c + nx * e, z + rr * s))
    kit.add(mat, v, [[3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k] for i in range(len(pt) - 1) for k in range(2)])


def merlo(mat, w, z, p, alto, chiaro=True):
    """un merlo col cappello, nel piano di lavoro corrente centrato su x = 0."""
    if chiaro:
        scatola(SP, -w / 2 - 0.02, w / 2 + 0.02, z, z + 0.16, -p / 2 - 0.02, p / 2 + 0.02, "fgdr")
    scatola(mat, -w / 2, w / 2, z, z + alto - 0.12, -p / 2, p / 2, "fgdr")
    scatola(mat, -w / 2 - 0.08, w / 2 + 0.08, z + alto - 0.12, z + alto, -p / 2 - 0.08, p / 2 + 0.08, "fsgdur")
    lontano_box(mat, -w / 2 - 0.03, w / 2 + 0.03, z, z + alto, -p / 2, p / 2)


def lontano_box(mat, x0, x1, z0, z1, d0, d1):
    v = [P(x, z, d) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
    scultura.lontano(mat, v, [[4, 5, 7, 6], [1, 0, 2, 3], [6, 7, 3, 2], [0, 4, 6, 2], [5, 1, 3, 7]], 1)


def merli(mat, pl, passo, z, alto, w=0.52, p=0.42, o=0.0, chiaro=True):
    for q in passi(scosta(pl, o), passo):
        su(q)
        merlo(mat, w, z, p, alto, chiaro)
    kit.set_origin()


# ---- facciata ------------------------------------------------------------------------------------------------------------
def bugnato(x0, x1, z0, z1, n, vani, lung, corto, spig=(1, 1), sporge=0.075, liscio_ai_vani=False):
    """corsi di bugne fra x0 e x1: ai lati (e attorno ai vani) conci corti e lunghi alternati, in mezzo una bugna lunga."""
    h, prima, da = (z1 - z0) / n, None, z0
    for i in range(n + 1):
        a, b = z0 + h * i + 0.022, z0 + h * (i + 1) - 0.022
        tr = [(x0, x1, spig[0], spig[1])]
        for v0, v1, w0, w1 in vani:
            if min(b, w1) - max(a, w0) < 0.25 * h:
                continue
            nuovi = []
            for s0, s1, e0, e1 in tr:
                if v1 <= s0 or v0 >= s1:
                    nuovi.append((s0, s1, e0, e1))
                    continue
                e = 0 if liscio_ai_vani else 1
                if v0 - s0 > 0.12:
                    nuovi.append((s0, v0, e0, e))
                if s1 - v1 > 0.12:
                    nuovi.append((v1, s1, e, e1))
            tr = nuovi
        if i == n or tr != prima:                                               # da lontano: una lastra liscia per ogni gruppo di corsi uguali
            for s0, s1, _, _ in prima or ():
                scultura.lontano(BG, [P(*q, 0.04) for q in rett(s0, s1, da, z0 + h * i)], [[0, 1, 2, 3]])
            prima, da = tr, z0 + h * i
        if i == n:
            break
        for s0, s1, e0, e1 in tr:
            q = lung if i % 2 else corto
            tagli = [s0]
            if s1 - s0 > 2.6 * lung:
                tagli += ([s0 + q] if e0 else []) + ([s1 - q] if e1 else [])
            elif s1 - s0 > 1.15 and (e0 or e1):
                tagli += [s0 + (s1 - s0) * (0.36 if i % 2 else 0.64)]
            tagli.append(s1)
            for t0, t1 in zip(tagli, tagli[1:]):
                bugna(BG, rett(t0 + 0.018, t1 - 0.018, a, b), 0.0, sporge, 0.05 if h > 0.45 else 0.04)


def telaio(x0, x1, z0, z1, d, trav=0.62, ante=True):
    """infisso scuro: contorno, montante e traversa davanti al vetro."""
    for a, b, c, e in ((x0, x0 + 0.07, z0, z1), (x1 - 0.07, x1, z0, z1), (x0, x1, z1 - 0.07, z1), (x0, x1, z0, z0 + 0.14)) + (((
            (x0 + x1) / 2 - 0.05, (x0 + x1) / 2 + 0.05, z0, z1 - trav),) if ante else ()) + (((x0, x1, z1 - trav - 0.05, z1 - trav + 0.04),) if trav else ()):
        kit.add(LE, [P(a, c, d + 0.04), P(b, c, d + 0.04), P(b, e, d + 0.04), P(a, e, d + 0.04)], [[0, 1, 2, 3]])


def rilievo(x, z, d, w, s=1):
    """trofeo in bassorilievo sotto le finestre: scudo e palme."""
    D = scultura.figure()
    scultura.posa(SH, scultura.leggera("stemma", 70), x, z, d - 0.03, 0.34, giro=0.5 * s)
    for k in (-1, 1):
        q = [(x + k * 0.10, z - 0.13), (x + k * w * 0.42, z - 0.05), (x + k * w * 0.48, z + 0.07), (x + k * w * 0.25, z + 0.10)]
        bugna(SH, q if k > 0 else q[::-1], d, d + 0.05, 0.03)
    return D


def finestra_nobile(cx, w, z0, z1, bif, balcone=False):
    """mostra del piano nobile: stipiti, fregio a riquadri, cimasa sporgente, davanzale col trofeo."""
    x0, x1 = cx - w / 2, cx + w / 2
    for a, b in ((x0 - 0.30, x0), (x1, x1 + 0.30)):
        scatola(SP, a, b, z0, z1, 0, 0.11, "fgd")
        scatola(SP, a + 0.07, b - 0.07, z0 + 0.12, z1 - 0.10, 0.11, 0.135, "fsgdu")
    scatola(SP, x0 - 0.30, x1 + 0.30, z1, z1 + 0.56, 0, 0.12, "fsgd")
    n = 9 if bif else 5
    for i in range(n):
        a = x0 - 0.20 + (w + 0.40) * (i + 0.5) / n
        bugna(CH, rett(a - 0.085, a + 0.085, z1 + 0.10, z1 + 0.36), 0.12, 0.17, 0.035)
    kit.wedge(SP, x0 - 0.42, x1 + 0.42, [(0, z1 + 0.56), (0.15, z1 + 0.56), (0.19, z1 + 0.66), (0.31, z1 + 0.76), (0.38, z1 + 0.82), (0.38, z1 + 0.90), (0, z1 + 1.0)])
    luci = ((x0, cx - 0.13), (cx + 0.13, x1)) if bif else ((x0, x1),)
    if bif:
        scatola(SP, cx - 0.13, cx + 0.13, z0, z1, -0.28, 0.06, "fgd")
        scatola(CH, cx - 0.07, cx + 0.07, z0 + 0.15, z1 - 0.12, 0.06, 0.10, "fsgdu")
    for a, b in luci:
        telaio(a, b, z0, z1, -0.28)
    if not balcone:
        kit.wedge(SP, x0 - 0.36, x1 + 0.36, [(0, z0 - 0.12), (0.14, z0 - 0.12), (0.20, z0 - 0.05), (0.20, z0), (0, z0)])
        for a in (x0 - 0.22, x1 + 0.22) + ((cx,) if bif else ()):
            kit.wedge(SP, a - 0.09, a + 0.09, [(0, z0 - 0.66), (0.08, z0 - 0.62), (0.10, z0 - 0.40), (0.17, z0 - 0.24), (0.17, z0 - 0.12), (0, z0 - 0.12)])
        for a, k in (((cx - w / 4, 1), (cx + w / 4, -1)) if bif else ((cx, 1),)):
            rilievo(a, z0 - 0.39, 0.0, w / 2 if bif else w, k)
    return [(x0 - 0.33, x1 + 0.33, z0 - 0.7, z1 + 0.58), (x0 - 0.45, x1 + 0.45, z1 + 0.56, z1 + 1.0)]


def ventaglio(cx, w, z0, z1, n):
    """conci a raggiera sopra un vano dritto."""
    b, t = w / 2 + 0.14, w / 2 + 0.62
    for i in range(n):
        g = lambda j, q: cx - q + 2 * q * j / n
        bugna(BG, [(g(i, b) + 0.012, z0), (g(i + 1, b) - 0.012, z0), (g(i + 1, t) - 0.018, z1), (g(i, t) + 0.018, z1)], 0, 0.10, 0.035)


def finestra_terra(cx, w, z0, z1, bif, cieca=False):
    x0, x1 = cx - w / 2, cx + w / 2
    for a, b in ((x0 - 0.26, x0), (x1, x1 + 0.26)):
        scatola(SP, a, b, z0, z1 + 0.10, 0, 0.05, "fgd")
    scatola(SP, x0, x1, z1, z1 + 0.10, 0, 0.05, "fs")
    ventaglio(cx, w, z1 + 0.10, 5.16, 12 if bif else 7)
    if bif:
        scatola(SP, cx - 0.14, cx + 0.14, z0, z1, -0.10 if cieca else -0.28, 0.02, "fgd")
    if not cieca:
        for a, b in (((x0, cx - 0.14), (cx + 0.14, x1)) if bif else ((x0, x1),)):
            telaio(a, b, z0, z1, -0.28, 0.72)
    return [(x0 - 0.27, x1 + 0.27, z0 - 0.1, z1 + 0.12), (x0 - 0.62, x1 + 0.62, z1 + 0.12, 5.3)]


def fregio(x0, x1, n):
    """archetti con la conchiglia dentro, sulle testine: da 11,08 a 12,15."""
    p, zi, zt, dd = (x1 - x0) / n, 11.56, 12.15, 0.31
    r = p * 0.40
    for i in range(n):
        c = x0 + p * (i + 0.5)
        k = 8
        arc = [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * j / k for j in range(k + 1))]
        alto = [(c + p / 2, zi), (c + p / 2, zt), (c, zt), (c - p / 2, zt), (c - p / 2, zi)]
        v = [P(x, z, dd) for x, z in arc + alto]
        h = k // 2
        f = [[k + 1, k + 2] + list(range(h, -1, -1)), [k + 2, k + 3, h], [k + 3, k + 4, h], [k + 4, k + 5] + list(range(k, h - 1, -1))]
        kit.add(CH, v, f)
        # ghiera rilevata e conchiglia a spicchi
        g = [(c + 1.17 * (x - c), zi + 1.17 * (z - zi)) for x, z in arc]
        v = [P(x, z, dd + 0.05) for x, z in arc] + [P(x, z, dd + 0.05) for x, z in g] + [P(x, z, dd) for x, z in g] + [P(x, z, 0.24 if j % 2 else 0.10) for j, (x, z) in enumerate(arc)] + [
            P(c, zi + 0.02, 0.07)]
        m = k + 1
        kit.add(CH, v, [[j, m + j, m + j + 1, j + 1] for j in range(k)] + [[m + j, 2 * m + j, 2 * m + j + 1, m + j + 1] for j in range(k)] + [[3 * m + j, j, j + 1, 3 * m + j + 1] for j in range(k)]
                + [[3 * m + j, 3 * m + j + 1, 4 * m] for j in range(k)])
        lontano_box(CH, x0 + p * i + 0.18, x0 + p * (i + 1) - 0.18, zi + 0.05, zi + r, 0.05, 0.12)
    for i in range(n + 1):                                                      # peducci: capitellino e testina
        c = x0 + p * i
        a, b, e, g = 0.09, 0.15, 0.24, 0.33
        v = [P(c - a, 11.38, 0), P(c + a, 11.38, 0), P(c + a, 11.38, 0.16), P(c - a, 11.38, 0.16), P(c - b, 11.56, 0), P(c + b, 11.56, 0), P(c + b, 11.56, g), P(c - b, 11.56, g)]
        kit.add(CH, v, [[3, 2, 6, 7], [2, 1, 5, 6], [0, 3, 7, 4], [0, 1, 2, 3][::-1]])
        v = [P(c, 11.08, 0.10), P(c + 0.10, 11.26, 0.02), P(c + 0.05, 11.26, e - 0.03), P(c - 0.05, 11.26, e - 0.03), P(c - 0.10, 11.26, 0.02), P(c + 0.07, 11.40, 0.04), P(c, 11.40, 0.16),
             P(c - 0.07, 11.40, 0.04)]
        kit.add(SH, v, [[0, 1, 2], [0, 2, 3], [0, 3, 4], [1, 5, 2], [2, 5, 6], [2, 6, 3], [3, 6, 7], [3, 7, 4]])


def facciata():
    """fondo con i vani, bugne, finestre, marcapiano, fregio, cornicione, merli."""
    T0, T1, P0 = 1.13, 5.22, 5.66
    avanti = lambda: kit.frame.__setitem__(slice(None), [0.0, -DC, 1.0, 0.0, 0.0, -1.0])
    kit.set_origin()
    # ali
    for s0, s1 in ((-X, -XC), (XC, X)):
        fori, terra, alto = [], [], []
        for cx, w, bif in LUCI:
            if not s0 < cx < s1:
                continue
            z0, z1 = 6.54, 9.25
            fori += [(rett(a, b, z0, z1), 0.28, VE) for a, b in (((cx - w / 2, cx - 0.13), (cx + 0.13, cx + w / 2)) if bif else ((cx - w / 2, cx + w / 2),))]
            alto += finestra_nobile(cx, w, z0, z1, bif)
            c = {-18.38: -18.20, -11.27: -11.33, 18.0: 17.94}.get(cx, cx)
            if s0 < 0:
                fori += [(rett(a, b, T0, 4.05), 0.28, VE) for a, b in (((c - w / 2, c - 0.14), (c + 0.14, c + w / 2)) if bif else ((c - w / 2, c + w / 2),))]
            else:                                                               # a destra i vani sono murati
                fori += [(rett(a, b, T0, 4.05), 0.10, CR) for a, b in (((c - w / 2, c - 0.14), (c + 0.14, c + w / 2)) if bif else ((c - w / 2, c + w / 2),))]
                if not bif:
                    scatola(BU, c - 0.29, c + 0.29, T0 + 0.12, 3.10, -0.10, -0.085, "f")
            terra += finestra_terra(c, w, T0, 4.05, bif, s0 > 0)
        if s0 > 0:
            for a in (15.45, 21.06):
                fori.append((rett(a - 0.19, a + 0.19, 2.29, 2.69), 0.4, BU))
                terra.append((a - 0.22, a + 0.22, 2.25, 2.73))
        liscio(FC, rett(-26.42 if s0 < 0 else s0, s1, ST, 5.6), [f for f in fori if f[0][0][1] < 5], sp=CR)
        liscio(FC, rett(s0, s1, 5.6, ZC), [f for f in fori if f[0][0][1] > 5], sp=CR)
        bugnato(s0, s1, T0 + 0.03, T1, 8, terra, 0.98, 0.56, (1, 0) if s0 < 0 else (0, 1))
        bugnato(s0, s1, 6.60, 11.10, 12, alto, 0.86, 0.48, (1, 0) if s0 < 0 else (0, 1), 0.05, True)
        fregio(s0, s1, 15)
    bugnato(-26.0, -X, T0 + 0.03, T1, 8, [], 1, 0.5, (0, 0))                    # il raccordo col torrione segue il pianterreno
    # avancorpo
    avanti()
    fori, alto = [], []
    for cx in (-3.56, 0.0, 3.56):
        fori.append((rett(cx - 0.57, cx + 0.57, 5.70, 9.28), 0.28, VE))
        alto += finestra_nobile(cx, 1.14, 5.70, 9.28, 0, True)
    liscio(FC, rett(-XC, XC, 5.4, ZC), fori, sp=CR)
    fori, terra = [], [(-1.95, 1.95, 3.1, 5.3), (-1.17, 1.17, 0, 3.3)]
    for cx in (-3.45, 3.65):
        fori.append((rett(cx - 0.55, cx + 0.55, T0, 4.03), 0.28, VE))
        terra += finestra_terra(cx, 1.10, T0, 4.03, 0)
    liscio(FC, rett(-XC, XC, ST, 5.4), fori + [(ogiva(0, 1.15, 3.12, 0.0), 1.25, None)], sp=CR)
    bugnato(-XC, XC, T0 + 0.03, T1, 8, terra, 0.98, 0.56, sporge=0.10)
    bugnato(-XC, XC, 6.60, 11.10, 12, alto, 0.86, 0.48, sporge=0.05, liscio_ai_vani=True)
    for s in (-1, 1):                                                           # conci del portone, fino a terra sullo zoccolo
        for i in range(2):
            bugna(BG, rett(*sorted((s * 1.17, s * (1.75 if i else 2.05))), 0.12 + 0.52 * i, 0.60 + 0.52 * i), 0.10, 0.20, 0.05)
    n = 9
    for i in range(n):                                                          # raggiera dell'arco
        a, b = math.pi * i / n + 0.012, math.pi * (i + 1) / n - 0.012
        q = []
        for r, t in ((1.17, a), (None, a), (None, b), (1.17, b)):
            rr = r or min(2.15, 2.05 / max(0.01, abs(math.cos(t))), 2.06 / max(0.01, math.sin(t)))
            q.append((rr * math.cos(t), 3.12 + rr * math.sin(t)))
        bugna(BG, q, 0, 0.16, 0.05)
    kit.wedge(SP, -0.22, 0.22, [(0, 4.18), (0.24, 4.22), (0.42, 5.10), (0, 5.10)])     # chiave con la maschera
    scultura.posa(SH, scultura.leggera("cherubino", 130), 0, 4.72, 0.34, 0.42)
    fregio(-XC, XC, 12)
    for s in (-1, 1):                                                           # risvolti dell'avancorpo
        parete(*(((-XC, 0), (-XC, -DC)) if s < 0 else ((XC, -DC), (XC, 0))))
        scatola(CR, 0, DC, ST, ZC, -0.1, 0.0, "f")
        scatola(CH, 0, DC, 11.56, 12.15, 0, 0.31, "fs")
    kit.set_origin()
    # il fianco a levante segue lo stesso disegno, sopra il torrione
    c = parete((-X, 6.42), (-X, 0))
    f = [(rett(c - 3.72 - 0.51, c - 3.72 + 0.51, 6.54, 9.25), 0.28, VE)]
    liscio(FC, rett(0, c, 5.0, ZC), f, sp=CR)
    v = finestra_nobile(c - 3.72, 1.02, 6.54, 9.25, 0)
    bugnato(0, c, 6.60, 11.10, 12, v, 0.86, 0.48, (0, 1), 0.05, True)
    fregio(0, c, 6)
    kit.set_origin()
    for z0, z1, o in ((11.56, 12.15, 0.31),):                                   # spigolo del fregio
        scatola(CH, -X - o, -X, z0, z1, 0, o, "fgs")
    giro = [(-X, 6.42), (-X, 0), (-XC, 0), (-XC, -DC), (XC, -DC), (XC, 0), (X, 0)]
    nastro(SP, giro, [(0.31, 12.15), (0.38, 12.17), (0.38, 12.26), (0.50, 12.38), (0.50, 12.60), (0.66, 12.80), (0.78, 12.86), (0.78, ZC), (-0.25, ZC + 0.03), (-0.25, 12.5)])
    corda(CH, giro, 12.49, 0.50, 0.075, 0.55)
    basso = [(-26.42, 0)] + giro[2:]
    nastro(SP, basso, [(0, 5.20), (0.06, 5.22), (0.10, 5.34), (0.19, 5.44), (0.19, 5.54), (0.02, 5.66)])
    corda(CH, basso, 5.53, 0.17, 0.07, 0.55)
    nastro(SP, giro[1:], [(0, 6.40), (0.07, 6.42), (0.09, 6.50), (0, 6.56)])
    for pl in (basso[:3] + [(-1.45, -DC)], [(1.45, -DC)] + basso[-3:]):         # zoccolo
        nastro(MU, pl, [(0.16, ST), (0.15, 1.0), (0.05, 1.14), (0, 1.15)])
    for s in (-1, 1):
        avanti()
        scatola(MU, *sorted((s * 1.15, s * 1.45)), ST, 1.14, 0, 0.15, "fug" + "d")
    kit.set_origin()
    nastro(SP, giro, [(0.015, 11.03), (0.015, 11.60)])                           # fasce lisce sopra e sotto le bugne
    for pl in (giro[:3], giro[-2:]):
        nastro(SP, pl, [(0.012, 5.64), (0.012, 6.42)])
    # merli: più alti sull'avancorpo
    merli(MC, [(-X - 0.35, 6.2), (-X - 0.35, -0.2)], 0.96, ZC, 0.94)
    merli(MC, [(-X - 0.62, -0.42), (-XC - 0.55, -0.42)], 0.98, ZC, 0.94)
    merli(MC, [(-XC - 0.55, -DC - 0.42), (XC + 0.55, -DC - 0.42)], 0.98, ZC, 1.06)
    merli(MC, [(XC + 0.62, -0.42), (X - 0.1, -0.42)], 0.98, ZC, 0.94)
    # stemma sopra la finestra di mezzo
    avanti()
    scultura.santi()
    scultura.posa(SH, scultura.leggera("stemma_corona", 420), 0, 11.10, 0.24, 1.15)
    for s in (-1, 1):
        scultura.chiocciola(SH, s * 0.72, 10.62, 0.27, 0.10, 0.30, s, 1.1, 0.34)
    kit.set_origin()
    urta_giro([(-26.42, 0), (-1.16, 0)], ST, 9)
    urta_giro([(1.16, 0), (X, 0)], ST, 9)
    urta_box(-XC, -1.16, ST, 9, 0, DC)
    urta_box(1.16, XC, ST, 9, 0, DC)
    urta_box(-1.16, 1.16, 3.6, 9, 0, DC)


def balcone():
    """balcone di parata su otto arpie, col parapetto a girali e i due ovali."""
    D = scultura.figure()
    kit.frame[:] = [0.0, -DC, 1.0, 0.0, 0.0, -1.0]
    L, S = 5.72, 1.02
    pl = [(-L, -DC), (-L, -DC - S), (L, -DC - S), (L, -DC)]
    nastro(SP, pl, [(-0.9, 5.28), (-0.04, 5.28), (0, 5.36), (0.06, 5.42), (0.06, 5.52), (0, 5.60), (-0.06, 5.62)])
    foglio(SP, pl[::-1][::-1], 5.625, urto=False)
    corda(CH, pl, 5.50, 0.06, 0.07, 0.50)
    nastro(GI, pl, [(-0.08, 5.62), (-0.08, 6.36)])
    nastro(SP, pl, [(-0.10, 6.34), (0.01, 6.34), (0.03, 6.42), (0.01, 6.48), (-0.20, 6.48), (-0.20, 5.62)])
    nastro(SP, pl, [(-0.03, 5.62), (-0.03, 5.70), (-0.08, 5.70)])
    for x in (-L + 0.10, -3.15, 3.15, L - 0.10):
        scatola(SP, x - 0.12, x + 0.12, 5.62, 6.40, S - 0.1, S + 0.0, "fgd")
    for s in (-1, 1):
        scultura.arco(SP, s * 1.02, 6.0, 0.92, 0.34, 0.07, S - 0.10, S + 0.02, n=16, t1=2 * math.pi)
        scultura.posa(SH, scultura.leggera("angelo", 260), s * 2.15, 5.78, S + 0.02, 0.62, -s)
    scultura.posa(SH, scultura.leggera("stemma", 90), 0, 5.98, S - 0.02, 0.5)
    for x in (1.42, 2.05, 4.35, 5.38):
        for s in (-1, 1):
            kit.wedge(SP, s * x - 0.15, s * x + 0.15, [(0, 4.42), (0.10, 4.40), (0.22, 4.62), (0.42, 4.86), (0.86, 5.02), (0.90, 5.28), (0, 5.28)])
            scultura.posa(SH, scultura.leggera("erma", 130), s * x, 4.36, 0.50, 0.66, s)
    kit.set_origin()


# ---- torrioni ------------------------------------------------------------------------------------------------------------
def cerchio(c, r, g0, g1, n):
    return [(c[0] + r * math.cos(math.radians(g0 + (g1 - g0) * i / n)), c[1] + r * math.sin(math.radians(g0 + (g1 - g0) * i / n))) for i in range(n + 1)]


def torrione(pl, zb, zt, cima, vani, mura=TR, sotto=TO, toro=True, rng=None, scarpa=0.10, passo=0.62):
    """torrione con beccatelli a zb: sotto pietra viva a scarpa, sopra muro liscio fino a zt, poi parapetto fino a cima. vani = {lato: [(x, z0, z1, larghezza)]}."""
    lo = scosta(pl, -0.27)
    nastro(sotto, lo, [(scarpa, ST), (0.0, zb + 0.02)])
    for i, (a, b) in enumerate(zip(pl, pl[1:])):
        c = parete(a, b)
        fori = [(rett(c * x - w / 2, c * x + w / 2, z0, z1), 0.45, BU) for x, z0, z1, w in vani.get(i, ())]
        if fori:
            liscio(mura, rett(0, c, zb, zt), fori)
            for x, z0, z1, w in vani[i]:
                if w > 0.6:
                    for s in (-1, 1):
                        scatola(DT, c * x + s * (w / 2 + 0.10) - 0.07, c * x + s * (w / 2 + 0.10) + 0.07, z1 - 0.22, z1 + 0.02, 0, 0.20, "fsgdu")
        else:
            liscio(mura, rett(0, c, zb, zt))
    kit.set_origin()
    nastro(mura, pl, [(-0.28, zb), (0, zb)])
    for q in passi(pl, passo):                                                   # beccatelli a due sbalzi
        su(q)
        v = [P(x, z, d) for x in (-0.13, 0.13) for z, d in ((zb, 0.0), (zb - 0.20, 0.0), (zb - 0.26, -0.13), (zb - 0.46, -0.27))]
        kit.add(DT, v, [[1, 5, 4, 0], [2, 6, 5, 1], [3, 7, 6, 2], [0, 3, 2, 1], [4, 5, 6, 7]])
    kit.set_origin()
    if toro:
        nastro(SP, pl, [(0, zt - 0.16), (0.07, zt - 0.10), (0.07, zt), (0.02, zt + 0.02), (0.02, zt + 0.26), (-0.03, zt + 0.28)])
        corda(DT, pl, zt + 0.14, 0.06, 0.155, 0.52)
        z = zt + 0.26
        for q in passi(pl, 2.05):                                                # merloni bassi e lastre traforate
            su(q)
            scatola(DT, -0.62, 0.62, z, cima - 0.13, -0.42, 0.0, "fgdr")
            lontano_box(mura, -0.66, 0.66, z, cima, -0.42, 0.04)
            kit.wedge(DT, -0.68, 0.68, [(-0.46, cima - 0.13), (0.05, cima - 0.13), (0.09, cima - 0.04), (0.05, cima), (-0.46, cima)])
            for s in (-1, 1):
                v = [P(s * x, zz, d) for x, d in ((0.62, -0.12), (1.04, -0.12)) for zz in (z, cima - 0.24)]
                kit.add(GI, v, [[0, 2, 3, 1] if s > 0 else [2, 0, 1, 3]])
                v = [P(s * x, zz, -0.24) for x in (0.62, 1.04) for zz in (z, cima - 0.24)]
                kit.add(mura, v, [[2, 0, 1, 3] if s > 0 else [0, 2, 3, 1]])
                v = [P(s * x, cima - 0.24, d) for x in (0.62, 1.04) for d in (-0.24, -0.12)]
                kit.add(mura, v, [[0, 1, 3, 2]])
    else:
        nastro(mura, pl, [(0, zt), (0, cima - 0.10), (0.06, cima - 0.08), (0.06, cima), (-0.42, cima), (-0.42, zt)])
    kit.set_origin()
    urta_giro(pl, zb - 0.3, cima)
    urta_giro(scosta(pl, -0.27 + scarpa / 2), ST, zb)


def torri():
    # levante: dal fianco di carparo gira fino al filo della facciata
    pl = [(-23.40, 9.25)] + cerchio(CEST, REST, 116.8, 346.4, 15)
    v = {4: [(0.5, 4.78, 5.44, 0.74), (0.5, 2.80, 3.68, 0.86)], 8: [(0.5, 4.72, 5.40, 0.80), (0.5, 2.78, 3.70, 0.96)], 11: [(0.5, 4.78, 5.44, 0.74), (0.5, 2.80, 3.68, 0.86)],
         6: [(0.5, 5.35, 5.62, 0.24), (0.5, 2.7, 3.35, 0.07)], 10: [(0.3, 5.35, 5.62, 0.24), (0.5, 2.05, 2.30, 0.26)], 13: [(0.5, 2.7, 3.35, 0.07)]}
    torrione(pl, 1.72, 5.98, 7.10, v)
    foglio(GE, pl + [(-X, 0), (-X, 6.4), (-23.75, 6.4)], 6.12)
    su((*[(a + b) / 2 for a, b in zip(pl[9], pl[10])], *[(b - a) / math.dist(pl[9], pl[10]) for a, b in zip(pl[9], pl[10])]))
    scatola(BI, -0.40, 0.40, 0.62, 1.12, -0.25, -0.16, "fsgdu")                  # lapide di marmo
    c = parete((-26.3, 0), (-X, 0))                                             # parapetto intagliato sul raccordo
    scatola(SP, 0, c, 5.62, 5.74, -0.36, 0.02, "fur")
    scatola(GI, 0.05, c, 5.74, 6.30, -0.30, -0.06, "fr")
    scatola(SP, 0, c, 6.30, 6.44, -0.38, 0.05, "fsur")
    # tramontana, con la torretta quadrata
    pl = cerchio(CNOR, RNOR, 167.6, 415.0, 16) + [(22.35, 3.95)]
    v = {2: [(0.5, 3.55, 4.35, 0.60)], 5: [(0.5, 3.45, 4.30, 0.80)], 9: [(0.5, 3.45, 4.30, 0.80)], 12: [(0.5, 3.45, 4.30, 0.70)]}
    torrione(pl, 2.45, 5.25, 6.40, v)
    for q in passi(scosta(cerchio(CNOR, RNOR, 222, 300, 9), -0.20), 0.44):      # costole tonde al piede
        su(q)
        c = [(-0.17, 0.0), (-0.09, 0.15), (0.09, 0.15), (0.17, 0.0)]
        kit.add(TR, [P(x, z, d) for z in (ST, 1.85) for x, d in c] + [P(0, 2.02, 0)], [[k, k + 1, 5 + k, 4 + k] for k in range(3)] + [[4 + k, 5 + k, 8] for k in range(3)])
    kit.set_origin()
    foglio(GE, pl[::1], 5.45)
    q = [(X - 0.02, 3.25), (X - 0.02, -0.46), (25.72, -0.46), (25.72, 3.25), (X - 0.02, 3.25)]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        c = parete(a, b)
        fori = [(ogiva(c * 0.52, 0.25, 10.72, 10.05, 6), 0.35, BU)] if i in (1, 2) else []
        liscio(MA, rett(0, c, 5.2, 12.0), fori)
        n = 4
        for k in range(n):                                                       # archetti pensili
            x0, x1 = c * k / n, c * (k + 1) / n
            archetto(DT, x0, x1, 11.62, 12.10, 0.16)
    kit.set_origin()
    nastro(MA, q, [(0.16, 12.10), (0.16, 14.45), (-0.22, 14.45), (-0.22, 13.6)])
    foglio(GE, scosta(q, -0.2)[:4], 13.7, urto=False)
    for a, b in zip(q, q[1:]):
        merli(DT, [a, b], 1.18, 14.45, 1.12, 0.62, 0.36, -0.02, chiaro=False)
    urta_giro(q, 5.2, 15.4)
    kit.set_origin()
    tx, ty = 23.75, 1.50
    kit.lathe(MA, tx, -ty, 0, [(13.6, 0.70), (17.55, 0.70)], seg=10)
    kit.lathe(MA, tx, -ty, 0, [(17.55, 0.72), (17.95, 0.95), (18.88, 0.98), (18.88, 0.80)], seg=10)
    for i in range(6):
        g = math.radians(60 * i + 20)
        kit.frame[:] = [tx + 0.86 * math.cos(g), ty + 0.86 * math.sin(g), -math.sin(g), math.cos(g), math.cos(g), math.sin(g)]
        merlo(DT, 0.46, 18.88, 0.24, 0.55, False)
    kit.set_origin()
    # mezzogiorno: a mandorla, con lo spigolo verso Via Roma
    torrione(SUD, 5.05, 5.90, 6.60, {1: [(0.5, 2.6, 3.4, 0.7)], 5: [(0.5, 2.6, 3.4, 0.7)], 8: [(0.5, 2.4, 3.2, 0.6)]}, CO, CO, False, scarpa=0.35, passo=0.66)
    nastro(DT, scosta(SUD, 0.05), [(-0.02, 0.42), (0.10, 0.50), (0.10, 0.60), (-0.06, 0.68)])
    foglio(GE, SUD, 5.95)
    # ponente, in fondo all'ala bassa
    pl = [(21.6, 34.35)] + cerchio(CPON, RPON, 260.7, 558.8, 18)
    torrione(pl, 5.65, 6.40, 7.35, {i: [(0.5, 2.5, 3.4, 0.8)] for i in (3, 7, 11, 15)}, CO, CO, False, scarpa=0.45, passo=0.70)
    nastro(DT, scosta(pl, 0.05), [(-0.02, 0.42), (0.12, 0.50), (0.12, 0.60), (-0.06, 0.68)])


def archetto(mat, x0, x1, zi, zt, sp, n=6):
    """archetto pensile con il suo peduccio: davanti, intradosso, fianco sotto."""
    c, r = (x0 + x1) / 2, (x1 - x0) * 0.36
    arc = [(c + r * math.cos(math.pi * j / n), zi + r * math.sin(math.pi * j / n)) for j in range(n + 1)]
    o = [(x1, zi), (x1, zt), (x0, zt), (x0, zi)]
    m = n + 1
    v = [P(x, z, sp) for x, z in arc + o] + [P(x, z, 0) for x, z in arc]
    h = n // 2
    kit.add(mat, v, [[m, m + 1] + list(range(h, -1, -1)), [m + 1, m + 2, h], [m + 2, m + 3] + list(range(n, h - 1, -1))]
            + [[j, m + 4 + j, m + 5 + j, j + 1][::-1] for j in range(n)])
    w = (x1 - x0) / 2 - r
    v = [P(x, z, d) for x in (x0 - w, x0 + w) for z, d in ((zi, 0), (zi, sp), (zi - 0.12, sp * 0.8), (zi - 0.28, 0.0))]
    kit.add(mat, v, [[1, 2, 6, 5], [2, 3, 7, 6], [0, 3, 2, 1], [4, 5, 6, 7]])


# ---- fianco, mastio, lati di dietro --------------------------------------------------------------------------------------
def fianco():
    """muro di carparo verso la piazza a levante: finestre a ventaglio, due balconcini, archetti e merli."""
    a, b = FIANCO
    c = parete(a, b)
    x = lambda y: (24.4 - y) * c / 18.0                                         # dalla profondità vera alla distanza lungo il muro
    alte = [(18.75, 6.35, 8.15), (14.75, 5.72, 8.55), (10.95, 5.72, 8.55), (8.0, 6.6, 8.55)]
    basse = [(21.7, 1.75, 2.95, 0.80), (14.3, 1.70, 2.95, 0.95), (22.0, 5.0, 6.05, 0.62), (17.9, 1.75, 2.95, 0.80)]
    fori = [(rett(x(y) - 0.42, x(y) + 0.42, z0, z1), 0.25, VE) for y, z0, z1 in alte] + [(rett(x(y) - w / 2, x(y) + w / 2, z0, z1), 0.25, VE) for y, z0, z1, w in basse]
    liscio(CO, rett(0, c, 0.30, 12.0), fori)
    for y, z0, z1 in alte:
        telaio(x(y) - 0.42, x(y) + 0.42, z0, z1, -0.25, 0.5)
        for i in range(5):                                                       # ventaglio
            g = lambda j, q: x(y) - q + 2 * q * j / 5
            bugna(MA, [(g(i, 0.55), z1 + 0.06), (g(i + 1, 0.55) - 0.02, z1 + 0.06), (g(i + 1, 0.92) - 0.02, z1 + 0.62), (g(i, 0.92), z1 + 0.62)], 0, 0.08, 0.03)
    for y, z0, z1, w in basse:
        telaio(x(y) - w / 2, x(y) + w / 2, z0, z1, -0.25, 0)
        for k in (0.33, 0.67):
            asta(FE, P(x(y) - w / 2 + w * k, z0, -0.03), P(x(y) - w / 2 + w * k, z1, -0.03), 0.014)
    kit.wedge(CO, 0, c, [(0, 0.34), (0.10, 0.26), (0.10, 0.18), (0.06, 0.10), (0.32, ST), (0, ST)])
    for y in (14.75, 10.95):
        m = x(y)
        kit.wedge(MA, m - 0.95, m + 0.95, [(0, 5.44), (0.45, 5.52), (0.62, 5.60), (0.62, 5.72), (0, 5.72)])
        p = [P(m - 0.90, 5.72, 0.02), P(m - 0.90, 5.72, 0.56), P(m + 0.90, 5.72, 0.56), P(m + 0.90, 5.72, 0.02)]
        for q, r in zip(p, p[1:]):
            ringhiera(q, r, 0.92, 0.15, urto=False)
    n = 21
    for i in range(n):
        archetto(DT, c * i / n, c * (i + 1) / n, 11.62, 12.15, 0.26)
    scatola(CO, 0, c, 12.15, ZC - 0.02, 0, 0.26, "f")
    scatola(CO, 0, c, ZC - 0.5, ZC - 0.02, -0.35, 0.26, "ur")
    scatola(CO, -0.02, c + 0.02, 11.3, ZC - 0.02, -0.35, 0.26, "gd")
    scatola(CO, 0, c, 10.8, ZC - 0.4, -0.35, 0.0, "r")
    scatola(MA, 1.05, 1.13, 0.3, 11.5, 0, 0.09, "fgd")                           # pluviale
    kit.set_origin()
    merli(MC, [(a[0] + 0.05, a[1]), (b[0] + 0.05, b[1])], 0.98, ZC - 0.02, 0.92, 0.50, 0.40, 0.05, chiaro=False)
    parete(b, (-X, 6.40))
    scatola(CO, 0, 1.45, 5.6, ZC - 0.02, -0.2, 0.0, "f")
    kit.set_origin()
    urta_giro([a, b, (-X, 6.4)], ST, 13.5)


def mastio():
    x0, x1, y0, y1 = -24.10, -19.35, 15.65, 18.20
    q = [(x0, y1), (x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        c = parete(a, b)
        fori = [(rett(c / 2 - 0.13, c / 2 + 0.13, 16.0, 17.05), 0.4, BU)] if i in (0, 2) else []
        liscio(MA, rett(0, c, 10.5, 18.55), fori)
    kit.set_origin()
    g = scosta(q, 0.26)
    g[0] = g[-1] = (x0 - 0.26, y1 + 0.26)
    nastro(MA, g, [(-0.26, 18.55), (0, 18.55), (0, 19.75), (-0.36, 19.75), (-0.36, 19.0)])
    foglio(GE, g[:4], 19.05, urto=False)
    for a, b in zip(q, q[1:]):
        for p in passi([a, b], 0.62):
            su(p)
            v = [P(x, z, d) for x in (-0.12, 0.12) for z, d in ((18.55, 0.26), (18.36, 0.26), (18.32, 0.13), (18.12, 0.0), (18.55, 0.0))]
            kit.add(DT, v, [[1, 6, 5, 0], [2, 7, 6, 1], [3, 8, 7, 2], [0, 4, 3, 2, 1], [5, 6, 7, 8, 9]])
    for a, b in zip(g, g[1:]):
        merli(DT, [a, b], 0.80, 19.75, 0.86, 0.46, 0.34, -0.18, chiaro=False)
    kit.set_origin()
    asta(FE, (x0 + 1.4, 16.9, 19.0), (x0 + 1.4, 16.9, 24.4), 0.035)               # bandiera
    v = [(x0 + 1.4 - 0.42 * i, 16.9 - 0.10 * math.sin(i * 1.3), z - 0.08 * i) for i in range(4) for z in (23.35, 24.25)]
    for i, m in enumerate((VD, BI, RS)):
        kit.add(m, v[2 * i:2 * i + 4], [[0, 2, 3, 1]])
        kit.add(m, [(x, y + 0.012, z) for x, y, z in v[2 * i:2 * i + 4]], [[1, 3, 2, 0]])
    urta_giro(q, 10, 20)


def finestra_povera(x, z0, z1, w, grata=False):
    telaio(x - w / 2, x + w / 2, z0, z1, -0.25, 0)
    scatola(MA, x - w / 2 - 0.12, x + w / 2 + 0.12, z0 - 0.12, z0, 0, 0.10, "fsgdu")
    if grata:
        for k in (0.25, 0.5, 0.75):
            asta(FE, P(x - w / 2 + w * k, z0, -0.03), P(x - w / 2 + w * k, z1, -0.03), 0.014)


def retro():
    """lato della villa, ala bassa su Via Roma, cortina e casa addossata."""
    a, b = (22.70, 3.25), (22.05, 34.3)
    c = parete(a, b)
    fin = [(x, 6.5, 8.5, 0.95) for x in (5.0, 9.6, 14.2, 18.8, 23.4)] + [(x, 2.2, 3.5, 0.9) for x in (5.0, 14.2, 23.4)]
    liscio(CO, rett(28.8, c, ST, 7.3))
    liscio(CO, rett(0, 28.8, ST, 12.5), [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE) for x, z0, z1, w in fin])
    for x, z0, z1, w in fin:
        finestra_povera(x, z0, z1, w, z0 < 4)
    scatola(MA, 0, 28.7, 12.5, 12.66, -0.45, 0.10, "fsurgd")
    scatola(CO, 0, 28.7, 12.0, 12.5, -0.40, 0.0, "r")
    kit.set_origin()
    urta_giro([a, (22.10, 32.0)], ST, 12.5)
    urta_giro([(22.10, 32.0), b], ST, 7.3)
    # cortina
    for i, (p, q) in enumerate(zip(CORTINA, CORTINA[1:])):
        c = parete(p, q)
        fori = {2: [(rett(4.2, 5.2, 3.1, 4.9), 0.3, VE), (rett(9.4, 10.3, 3.2, 5.0), 0.3, PO)]}.get(i, [])
        liscio(CO, rett(0, c, ST if i > 1 else 6.0, 11.2 if i < 4 else 11.6), fori)
        scatola(MA, 0, c, 11.18, 11.32, -0.40, 0.05, "fsur")
        scatola(CO, 0, c, 9.8, 11.2, -0.35, 0.0, "r")
    k = parete((22.4, 31.95), (9.3, 32.35))                                      # testata dell'ala verso la villa
    scatola(CO, 0, k, 9.8, 12.3, -0.3, 0.0, "frud")
    kit.set_origin()
    urta_giro(CORTINA[2:], ST, 11.2)
    # ala bassa
    p, q = (17.9, 41.02), (-6.04, 40.62)
    c = parete(p, q)
    fin = [(x, 2.9, 4.7, 1.0) for x in (4.0, 9.2, 14.4, 19.6)]
    fori = [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE) for x, z0, z1, w in fin] + [(rett(6.2, 8.4, ST + 0.1, 1.3), 0.25, PO), (rett(17.0, 18.1, ST + 0.1, 0.7), 0.25, PO)]
    liscio(CO, rett(0, c, ST, 7.2), fori)
    for x, z0, z1, w in fin:
        finestra_povera(x, z0, z1, w)
    rng = random.Random(5)
    for i in range(16):
        x = 0.8 + 1.4 * i + rng.uniform(-0.2, 0.2)
        scatola(BU, x, x + 0.18, 5.35, 5.53, 0, 0.004, "f")                      # buche pontaie
    kit.set_origin()
    parete(q, (-6.04, 30.2))
    liscio(CO, rett(0, 10.45, ST, 7.2))
    kit.set_origin()
    nastro(MA, [p, q, (-6.04, 30.2)], [(0, 7.2), (0.07, 7.22), (0.07, 7.36), (-0.36, 7.36), (-0.36, 6.4)])
    foglio(GE, [(22.05, 32.0), (22.05, 34.3)] + cerchio(CPON, RPON - 0.3, 260.7, 558.8, 18) + [(-6.04, 40.62), (-6.04, 30.1), (11.5, 32.6)], 6.45)
    urta_giro([p, q, (-6.04, 30.2)], ST, 7.3)
    # casa bassa arancione
    p, q, r = (-6.04, 40.62), (-16.6, 38.46), (-25.5, 36.64)
    c = parete(p, q)
    liscio(AR, rett(0, c, ST, 2.95), [(rett(2.3, 3.2, 0.0, 1.0), 0.18, BU), (rett(4.6, 7.4, ST + 0.05, 1.15), 0.25, PO), (rett(8.7, 9.35, 0.2, 0.95), 0.18, BU)])
    for x0, x1, z0, z1 in ((2.12, 2.3, -0.18, 1.18), (3.2, 3.38, -0.18, 1.18), (2.3, 3.2, 1.0, 1.18), (2.3, 3.2, -0.18, 0.0), (8.55, 8.7, 0.05, 1.1), (9.35, 9.5, 0.05, 1.1), (8.7, 9.35, 0.95, 1.1), (8.7, 9.35, 0.05, 0.2)):
        scatola(BI, x0, x1, z0, z1, 0, 0.05, "fsgdu")
    scultura.arco(BI, 9.02, 0.6, 0.98, 1.0, 0.16, 0, 0.05, n=10)
    kit.wedge(BI, 4.4, 7.6, [(0.02, 1.85), (0.90, 1.62), (1.25, 1.05), (1.25, 0.82), (1.22, 0.82), (1.20, 1.03), (0.85, 1.56), (0.02, 1.78)])
    kit.wedge(BI, 0, c, [(0, 2.10), (0.10, 2.14), (0.16, 2.24), (0.16, 2.36), (0, 2.38)])
    c2 = parete(q, r)
    liscio(AR, rett(0, c2, ST, 2.75), [(rett(2.2, 3.2, ST + 0.05, 0.85), 0.25, PO), (rett(5.0, 5.9, -0.75, 0.80), 0.18, VE)])
    scatola(BI, 0, c2, 1.55, 2.05, 0, 0.03, "fs")
    for x0, x1, z0, z1 in ((2.0, 2.2, ST, 1.05), (3.2, 3.4, ST, 1.05), (2.2, 3.2, 0.85, 1.05), (4.82, 5.0, -0.95, 1.0), (5.9, 6.08, -0.95, 1.0), (5.0, 5.9, 0.80, 1.0), (5.0, 5.9, -0.95, -0.75)):
        scatola(BI, x0, x1, z0, z1, 0, 0.05, "fsgdu")
    kit.wedge(BI, 0, c2, [(0, 2.05), (0.08, 2.08), (0.12, 2.16), (0.12, 2.24), (0, 2.26)])
    kit.set_origin()
    foglio(GE, [p, (-6.04, 30.1), (-18.6, 28.0), (-20.0, 28.0), (-20.4, 30.6), (-21.4, 33.0), (-23.3, 35.2), r, q], 2.55)
    nastro(AR, [p, q, r], [(0, 2.6), (0, 2.95), (-0.25, 2.95), (-0.25, 2.5)])
    urta_giro([p, q, r], ST, 2.95)


def tetti():
    R = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    foglio(GE, [(-X, 0.05), (-XC, 0.05), (-XC, -DC), (XC, -DC), (XC, 0.05), (6.4, 6.7), (9.3, 6.7), (9.3, 8.5), (-4.3, 8.5), (-X, 8.5)], 12.60)
    foglio(RO, [(XC, 0.05), (X, 0.05), (X, 6.7), (6.4, 6.7)], 12.62)
    foglio(GE, [(9.3, 6.7), (22.6, 6.7), (22.05, 32.0), (9.3, 32.4)], 12.15)
    foglio(GE, [(-23.75, 6.4), (-18.6, 6.4), (-18.6, 15.65), (-24.2, 15.65)], 12.30)
    foglio(GE, [(-24.3, 18.2), (-19.3, 18.2), (-19.3, 15.0), (-4.3, 15.0), (-4.3, 30.2), (-18.6, 28.1), (-24.6, 26.0), (-24.7, 24.4)], 10.95)
    foglio(GE, [(-4.3, 21.3), (9.3, 22.8), (9.3, 32.3), (-5.8, 30.1)], 9.95)
    foglio(BU, R(-18.55, -12.0, 16.6, 19.0), 10.97, urto=False)
    # corpo più alto accanto al cortile e muretti sui tetti
    q = [(-18.6, 16.6), (-18.6, 8.1), (-4.65, 8.1), (-4.65, 16.6), (-18.6, 16.6)]
    nastro(CO, q, [(0, 10.9), (0, 13.25), (-0.25, 13.25), (-0.25, 13.05)])
    foglio(GE, q[:4], 13.05, urto=False)
    for a, b, z0, z1 in (((9.3, 6.75), (22.4, 6.75), 12.1, 12.95), ((-6.3, 0.3), (-6.3, 6.4), 12.6, 12.95), ((9.45, 22.6), (22.2, 22.6), 12.1, 12.35), ((15.0, 22.6), (15.0, 31.6), 12.1, 12.35),
                         ((-12.0, 19.0), (-4.3, 19.0), 10.9, 11.4), ((-23.4, 6.5), (-18.6, 6.5), 12.2, 12.9)):
        c = parete(a, b)
        scatola(MA, 0, c, z0, z1, -0.14, 0.14, "fru")
    kit.set_origin()
    for x, y, z in ((-14.0, 2.2, 12.6), (-12.4, 3.6, 12.6), (12.6, 13.0, 12.15), (19.5, 26.0, 12.15), (-8.0, 22.0, 10.95)):
        scatola(BI, x - 0.55, x + 0.55, z, z + 0.75, -y - 0.4, -y + 0.4, "fgdur")


# ---- cortile -------------------------------------------------------------------------------------------------------------
def cortile():
    """androne, cortile, scala sulle colonne e ballatoio."""
    # androne: pavimento, fianchi, volta a botte
    y0, y1 = 1.25 - DC, 8.5
    foglio(PV, [(-1.6, -0.36), (1.6, -0.36), (1.6, y1), (-1.6, y1)], 0.0)
    parete((-1.15, 0), (1.15, 0))
    kit.frame[:] = [0, y0, 1, 0, 0, -1]
    v = [P(x, z, 0) for x, z in ogiva(0, RA, IA, 0.0)] + [P(x, z, 0) for x, z in ogiva(0, 1.15, 3.12, 0.0)]
    n = len(v) // 2
    kit.add(CR, v, [[i, i + 1, n + i + 1, n + i][::-1] for i in range(1, n - 1)] + [[n - 1, 0, n, 2 * n - 1][::-1]])
    kit.set_origin()
    og = ogiva(0, RA, IA, 0.0)
    v = [(x, y, z) for y in (y0, y1) for x, z in og]
    n = len(og)
    kit.add(CR, v, [[i, i + 1, n + i + 1, n + i] for i in range(1, n - 1)] + [[n - 1, 0, n, 2 * n - 1]])
    for s in (-1, 1):
        parete(*(((-RA, y0), (-RA, y1)) if s < 0 else ((RA, y1), (RA, y0))))
        L = y1 - y0
        scatola(SP, 0, L, IA - 0.10, IA + 0.05, 0, 0.09, "fsugd")
        c = L * (0.62 if s < 0 else 0.38)
        for a, b, z0, z1 in ((c - 0.72, c - 0.55, 0, 2.3), (c + 0.55, c + 0.72, 0, 2.3), (c - 0.55, c + 0.55, 2.13, 2.3)):
            scatola(SP, a, b, z0, z1, 0, 0.07, "fsgdu")
        scatola(PO, c - 0.55, c + 0.55, 0, 2.13, 0, 0.02, "f")
        urta_box(0, L, 0, 4.2, -0.2, 0)
        kit.set_origin()
    for s in (-1, 1):                                                           # cancello aperto contro i fianchi
        for i in range(8):
            asta(FE, (s * 1.50, 1.2 + 0.15 * i, 0.05), (s * 1.50, 1.2 + 0.15 * i, 2.55), 0.014)
        for z in (0.12, 1.2, 2.5):
            asta(FE, (s * 1.50, 1.15, z), (s * 1.50, 2.3, z), 0.02)
    foglio(PV, CORTE, 0.0)
    # muro verso la facciata
    p = [(9.3, 8.5), (-4.3, 8.5), (-4.3, 21.3), (9.3, 22.8), (9.3, 8.5)]
    c = parete(p[0], p[1])
    m = p[0][0]
    alte = [(m - x, 5.75, 7.75, 1.0) for x in (6.6, 2.2, -2.2)]
    liscio(CR, rett(0, c, 0, ZC - 0.05), [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE) for x, z0, z1, w in alte] + [(ogiva(m, RA, IA, 0.0), 0.02, None),
                                                                                                                  (rett(m - 5.6, m - 4.5, 0.01, 2.3), 0.2, PO)])
    for x, z0, z1, w in alte:
        cornicetta(x, z0, z1, w)
    urta_box(0, m - RA, 0, 9, -0.2, 0)
    urta_box(m + RA, c, 0, 9, -0.2, 0)
    urta_box(m - RA, m + RA, 3.7, 9, -0.2, 0)
    # muro a sinistra di chi entra
    c = parete(p[1], p[2])
    alte = [(x, 5.75, 7.75, 1.0) for x in (2.6, 6.4, 10.2)]
    basse = [(4.4, 0.01, 2.35, 1.1), (8.6, 0.01, 2.35, 1.1)]
    liscio(CR, rett(0, c, 0, ZC - 0.05), [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE if z0 > 1 else PO) for x, z0, z1, w in alte + basse])
    for x, z0, z1, w in alte:
        cornicetta(x, z0, z1, w)
    urta_box(0, c, 0, 9, -0.2, 0)
    kit.set_origin()
    merli(MC, [p[0], p[1]], 1.0, ZC - 0.05, 0.90, 0.50, 0.36, -0.2, chiaro=False)
    merli(MC, [p[1], (-4.3, 23.9)], 1.0, ZC - 0.05, 0.90, 0.50, 0.36, -0.2, chiaro=False)
    parete((-4.3, 21.2), (-4.3, 24.2))
    scatola(CR, 0, 3.0, 9.8, ZC - 0.05, -0.4, 0, "frdu")
    for a, b in (((9.3, 8.5), (-4.3, 8.5)), ((-4.3, 8.5), (-4.3, 21.2))):          # il retro dei muri più alti dei tetti
        k = parete(a, b)
        scatola(CR, 0, k, 9.8, ZC - 0.05, -0.4, 0, "rugd")
    kit.set_origin()
    k = parete((9.3, 32.35), (9.3, 22.8))                                       # salto fra il tetto basso e quello verso la villa
    scatola(CO, 0, k, 9.9, 12.24, -0.3, 0.0, "fru")
    # muro della scala
    c = parete(p[2], p[3])
    fin = [(7.6, 3.55, 5.15, 0.85), (11.35, 4.75, 5.45, 0.5)]
    liscio(CR, rett(0, c, 0, 10.3), [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE) for x, z0, z1, w in fin] + [(rett(11.85, 12.70, 3.01, 4.75), 0.2, PO), (rett(1.3, 2.4, 0.01, 2.3), 0.2, PO)])
    x = 7.6
    for a, b, z0, z1 in ((x - 0.62, x - 0.43, 3.45, 5.35), (x + 0.43, x + 0.62, 3.45, 5.35), (x - 0.62, x + 0.62, 5.15, 5.35)):
        scatola(SP, a, b, z0, z1, 0, 0.07, "fsgdu")
    scatola(SP, x - 0.72, x + 0.72, 3.33, 3.47, 0, 0.13, "fsgdu")
    telaio(x - 0.43, x + 0.43, 3.55, 5.15, -0.25, 0)
    scatola(SP, 4.35, 5.05, 3.75, 4.95, 0, 0.09, "fsgdu")                        # stemma della città
    scultura.posa(SH, scultura.leggera("stemma_corona", 160), 4.70, 4.34, 0.08, 0.95)
    lampione(6.35, 4.15)
    scatola(CR, 0, c, 10.3, 10.42, -0.4, 0.04, "fsur")
    scatola(CR, 0, c, 9.8, 10.3, -0.4, 0.0, "r")
    urta_box(0, c, 0, 9, -0.2, 0)
    # muro del ballatoio
    c = parete(p[3], p[4])
    alte = [(x, 5.05, 7.35, 1.05) for x in (4.0, 7.0, 10.2)]
    basse = [(4.4, 0.01, 2.6, 1.25), (8.2, 0.01, 2.6, 1.6), (12.0, 0.01, 2.4, 1.1)]
    liscio(AI, rett(0, c, 0, 4.6), [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE) for x, z0, z1, w in basse])       # intonaco sotto il ballatoio
    liscio(CR, rett(0, c, 4.6, 12.1), [(rett(x - w / 2, x + w / 2, z0, z1), 0.25, VE) for x, z0, z1, w in alte])
    for x, z0, z1, w in alte:
        cornicetta(x, z0, z1, w)
    for x, z0, z1, w in basse:
        telaio(x - w / 2, x + w / 2, z0, z1, -0.25, 0.55, w > 1.3)
    scatola(CR, 0, c, 12.1, 12.24, -0.4, 0.05, "fsur")
    urta_box(0, c, 0, 9, -0.2, 0)
    kit.set_origin()
    scala()
    # panche sotto il ballatoio
    for y in (15.6, 12.7):
        kit.frame[:] = [9.12, y, 0, -1, -1, 0]
        scatola(LE, -0.75, 0.75, 0.42, 0.47, 0.05, 0.50, "fsgdu")
        scatola(LE, -0.75, 0.75, 0.55, 0.90, 0.03, 0.08, "fgdu")
        for a in (-0.65, 0.65):
            scatola(FE, a - 0.03, a + 0.03, 0, 0.62, 0.08, 0.46, "fgdu")
        urta_box(-0.75, 0.75, 0, 0.47, 0.03, 0.5)
    kit.set_origin()


def cornicetta(x, z0, z1, w):
    """mostra semplice con la cimasa, per le finestre del cortile."""
    a, b = x - w / 2, x + w / 2
    for p, q in ((a - 0.18, a), (b, b + 0.18)):
        scatola(SP, p, q, z0, z1, 0, 0.07, "fgd")
    scatola(SP, a - 0.18, b + 0.18, z1, z1 + 0.20, 0, 0.07, "fsgd")
    kit.wedge(SP, a - 0.32, b + 0.32, [(0, z1 + 0.32), (0.10, z1 + 0.34), (0.24, z1 + 0.46), (0.24, z1 + 0.54), (0, z1 + 0.60)])
    telaio(a, b, z0, z1, -0.25, 0.5)


def lampione(x, z):
    """lanterna a muro su mensola di ferro."""
    asta(FE, P(x, z - 0.35, 0), P(x, z - 0.05, 0.55), 0.02)
    asta(FE, P(x, z - 0.05, 0), P(x, z - 0.05, 0.58), 0.02)
    kit.lathe(BI, x, 0.58, z, [(0, 0.10), (0.36, 0.17)], seg=6)
    kit.lathe(FE, x, 0.58, z, [(0.36, 0.21), (0.52, 0.05), (0.60, 0.02)], seg=6)


def gradinata(x0, x1, z, h, n, passo, d0, mat=GA):
    """n gradini nel piano di lavoro che salgono allontanandosi da chi guarda (verso -d) da d0."""
    for i in range(n):
        d = d0 - passo * i
        scatola(mat, x0, x1, z + h * i, z + h * (i + 1), d - passo - 0.02, d, "fu")
        urta([P(x, zz, dd) for x in (x0, x1) for zz, dd in ((z + h * i, d), (z + h * (i + 1), d), (z + h * (i + 1), d - passo))], [[0, 3, 4, 1], [1, 4, 5, 2]])


def scala():
    a = 5.0 / 30
    ym = lambda x: 21.3 + (x + 4.3) * 1.5 / 13.6                                  # filo del muro della scala
    # prima rampa, verso il muro
    x0, x1, y0 = 1.10, 3.30, 17.70
    kit.set_origin()
    gradinata(x0, x1, 0, a, 7, 0.32, -y0)
    z1, y1 = 7 * a, y0 + 7 * 0.32
    foglio(GA, [(x0, y1), (x1, y1), (x1, ym(x1)), (x0, ym(x0))], z1)
    for x, s in ((x0, -1), (x1, 1)):                                             # fianchi pieni
        pr = [(y0 - 0.12, 0), (y1, 0), (y1, z1 + 0.10), (y0 - 0.12, 0.12)]
        for xx, q in ((x + s * 0.10, s), (x - s * 0.02, -s)):
            kit.add(GA, [(xx, y, z) for y, z in pr], [[0, 1, 2, 3] if q > 0 else [3, 2, 1, 0]])
        kit.add(GA, [(x - s * 0.02, *pr[3]), (x + s * 0.10, *pr[3]), (x + s * 0.10, *pr[2]), (x - s * 0.02, *pr[2])], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]])
        kit.add(GA, [(x - s * 0.02, y0 - 0.12, 0), (x + s * 0.10, y0 - 0.12, 0), (x + s * 0.10, y0 - 0.12, 0.12), (x - s * 0.02, y0 - 0.12, 0.12)], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]])
        ringhiera((x + s * 0.04, y0 - 0.05, 0.05), (x + s * 0.04, y1 - 0.02, z1 + 0.05))
        urta([(x, y0, 0), (x, y1, 0), (x, y1, z1), (x, y0, 0.1)], [[0, 1, 2, 3], [3, 2, 1, 0]])
    ringhiera((x0 - 0.04, y1, z1 + 0.05), (x0 - 0.04, ym(x0) - 0.05, z1 + 0.05))
    kit.add(GA, [(x0 - 0.1, y1, 0), (x0 - 0.1, ym(x0), 0), (x0 - 0.1, ym(x0), z1 + 0.1), (x0 - 0.1, y1, z1 + 0.1)], [[3, 2, 1, 0]])
    urta([(x0, y1, 0), (x0, ym(x0), 0), (x0, ym(x0), z1), (x0, y1, z1)], [[3, 2, 1, 0]])
    # seconda rampa, lungo il muro
    xb, n2, p2 = 7.45, 13, (7.45 - x1) / 13
    kit.frame[:] = [x1, 0, 0, -1, -1, 0]                                          # x = -y, d verso ponente
    gradinata(-22.7, -y1, z1, a, n2, p2, 0.0)
    z2 = z1 + a * n2
    kit.set_origin()
    foglio(GA, [(xb, y1), (9.3, y1), (9.3, 22.8), (xb, ym(xb))], z2)
    pr = [(x1, 0), (xb, 0), (xb, z2 + a + 0.02), (x1, z1 + a + 0.02)]
    parete((0, y1), (1, y1))
    kit.add(GA, [P(x, z, 0.10) for x, z in pr], [[0, 1, 2, 3]])
    kit.add(GA, [P(x, z, d) for x, z in pr[2:] for d in (0.10, -0.03)], [[2, 0, 1, 3]])
    kit.add(GA, [P(x, z, -0.03) for x, z in pr], [[3, 2, 1, 0]])
    urta([P(x, z, 0.05) for x, z in pr], [[0, 1, 2, 3], [3, 2, 1, 0]])
    kit.set_origin()
    ringhiera((x1 + 0.04, y1 - 0.04, z1 + 0.1), (xb, y1 - 0.04, z2 + 0.1))
    # terza rampa, sopra le colonne, verso il portone
    n3 = 30 - 7 - n2
    kit.frame[:] = [0, y1, -1, 0, 0, 1]
    gradinata(-9.3, -xb, z2, a, n3, 0.30, 0.0)
    y3, zb, ye = y1 - 0.30 * n3, 5.0, 8.5
    kit.set_origin()
    foglio(GA, [(xb, ye), (9.3, ye), (9.3, y3), (xb, y3)], zb)
    ringhiera((xb + 0.04, y1, z2 + 0.1), (xb + 0.04, y3 + 0.1, zb + 0.1))
    # fronte del ballatoio: tre archi ribassati e parapetto pieno
    c = parete((xb, y1), (xb, ye))
    g = y1 - y3
    col = [g - 0.05, (g + c) / 2 - 0.55, c - 1.5]
    arcs = [(g + 0.17, col[1] - 0.17), (col[1] + 0.17, col[2] - 0.17), (col[2] + 0.17, c - 0.02)]
    zi = 3.42
    giu = [(c, zi)]
    for x0_, x1_ in arcs[::-1]:
        m, r = (x0_ + x1_) / 2, (x1_ - x0_) / 2
        giu += kit.arc_pts(m, zi, r, 0.88, 0, math.pi, 8)
    bordo = [(0, z2 - 0.30), (g - 0.22, zi - 0.0)] + giu[::-1] + [(c, zb + 0.95), (g, zb + 0.95), (g, zb + 0.10), (0, z2 + 0.10)]
    bordo = [q for i, q in enumerate(bordo) if math.dist(q, bordo[i - 1]) > 1e-3]
    liscio(GA, bordo)
    v, f = taglia(bordo, [])
    f = [t if (v[t[1]][0] - v[t[0]][0]) * (v[t[2]][1] - v[t[0]][1]) - (v[t[1]][1] - v[t[0]][1]) * (v[t[2]][0] - v[t[0]][0]) < 0 else t[::-1] for t in f]
    kit.add(GA, [P(x, z, -0.24) for x, z in v], f)
    n = len(bordo)
    kit.add(GA, [P(x, z, d) for d in (0, -0.24) for x, z in bordo], [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])
    scatola(MA, g - 0.04, c, zb + 0.95, zb + 1.05, -0.30, 0.06, "fsur")
    urta([P(x, z, 0) for x, z in ((g, zi + 0.7), (c, zi + 0.7), (c, zb + 1), (g, zb + 1))], [[0, 1, 2, 3], [3, 2, 1, 0]])
    urta([P(x, z, 0) for x, z in ((0, z2), (g, zb), (g, zb + 1), (0, z2 + 1))], [[0, 1, 2, 3], [3, 2, 1, 0]])
    # solaio visto da sotto
    kit.add(CR, [P(g, 4.72, 0), P(c, 4.72, 0), P(c, 4.72, -1.85), P(g, 4.72, -1.85)], [[0, 3, 2, 1][::-1]])
    kit.add(CR, [P(0, z2 - 0.25, 0), P(g, 4.72, 0), P(g, 4.72, -1.85), P(0, z2 - 0.25, -1.85)], [[0, 3, 2, 1][::-1]])
    # sotto il pianerottolo: parete piena
    kit.set_origin()
    parete((xb, y1 + 0.05), (9.3, y1 + 0.05))
    kit.add(CR, [P(x, z, 0) for x, z in rett(0, 9.3 - xb, 0, z2)], [[0, 1, 2, 3]])
    urta_box(0, 9.3 - xb, 0, z2, -0.1, 0)
    parete((xb, y1), (xb, ye))
    for x in col:
        kit.lathe(GA, x, -0.14, 0, [(0, 0.30), (0.08, 0.31), (0.16, 0.24), (0.20, 0.215), (1.4, 0.225), (3.02, 0.19), (3.06, 0.23), (3.10, 0.20), (3.24, 0.24), (3.30, 0.30)], seg=10)
        scatola(GA, x - 0.30, x + 0.30, 3.30, 3.42, -0.44, 0.16, "fsgdur")
        urta_box(x - 0.2, x + 0.2, 0, 3.4, -0.34, 0.06)
    kit.set_origin()


# ---- davanti -------------------------------------------------------------------------------------------------------------
def rampa_sx(x, y):
    return min(0.0, max(-F + 0.02, -(F - 0.02) * (-14.0 - x) / 12.0))


def rampa_dx(x, y):
    """piazzale che scende verso la villa: in piano lungo il muro e fino a x = 15, poi sempre più basso."""
    d = -y
    return -(F - 0.02) * min(1.0, max(0.0, (x - 15) * 0.1 * min(1.0, d / 6)) + max(0.0, d - 6.2) * 0.09)


def muretto(mat, pl, sopra, spesso=0.38, sotto=None, cima=True):
    """muretto lungo la spezzata: sopra = quota per ogni punto."""
    lo = scosta(pl, -spesso)
    n = len(pl)
    b = ST if sotto is None else sotto
    v = [(*p, b) for p in pl] + [(*p, z) for p, z in zip(pl, sopra)] + [(*p, z) for p, z in zip(lo, sopra)] + [(*p, b) for p in lo]
    f = [[k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i] for k in range(3) for i in range(n - 1)] + [[0, n, 2 * n, 3 * n], [n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1]]
    kit.add(mat, v, f)
    urta(v, f)
    if cima:
        a, e = scosta(pl, 0.05), scosta(pl, -spesso - 0.05)
        v = [(*p, z + h) for q, h in ((a, 0.0), (a, 0.09), (e, 0.09), (e, 0.0)) for p, z in zip(q, sopra)]
        kit.add(SC, v, [[k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i] for k in range(3) for i in range(n - 1)] + [[0, n, 2 * n, 3 * n], [n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1]])


def davanti():
    """piazzale rialzato, gradinata, rampe, aiuole, pennoni, muro della villa."""
    XG, YG = 5.75, -11.6
    piano = [(-14.0, 0.05), (-14.0, -7.1), (-XG - 0.1, -7.05), (-XG - 0.1, YG), (XG + 0.1, YG), (XG + 0.1, -7.05), (12.0, -6.9), (12.4, -6.2), (15.0, -6.2), (15.0, 0.05)]
    foglio(PV, piano, 0.0)
    foglio(PV, [(-26.4, 0.05), (-26.0, -8.1), (-21.0, -7.2), (-14.0, -7.1), (-14.0, 0.05)], rampa_sx)
    righe = []                                                                  # rampa verso la villa, a strisce perché non è un piano solo
    for d in (-0.05, 2, 4, 6.2, 8, 10, 12, 14, 16.5, 19.8):
        a = 15.0 if d < 6 else 12.05 + (d - 6.2) * 0.43
        b = 24.2 if d < 6.2 else 24.2 + (d - 6.2) * 0.14
        righe.append([(a + (b - a) * k / 5, -d, rampa_dx(a + (b - a) * k / 5, -d)) for k in range(6)])
    v = [q for riga in righe for q in riga]
    f = [[6 * i + k, 6 * i + 6 + k, 6 * i + 7 + k, 6 * i + 1 + k] for i in range(len(righe) - 1) for k in range(5)]
    kit.add(PV, v, f)
    urta(v, f)
    foglio(PV, [(12.4, -6.2), (13.7, -6.2), (15.0, -6.2), (15.0, -6.1)], 0.0, vista=False)
    # gradinata: dieci alzate da 16 cm
    kit.frame[:] = [0, YG, 1, 0, 0, -1]
    for i in range(10):
        scatola(SC, -XG, XG, -0.16 * (i + 1), -0.16 * i, 0.50 * i - 0.02, 0.50 * i, "f")
        scatola(SC, -XG, XG, -0.16 * (i + 1) - 0.01, -0.16 * (i + 1), 0.50 * i, 0.50 * (i + 1), "u") if i < 9 else None
        urta([P(x, z, d) for x in (-XG, XG) for z, d in ((-0.16 * i, 0.5 * i), (-0.16 * (i + 1), 0.5 * i), (-0.16 * (i + 1), 0.5 * (i + 1)))], [[0, 1, 4, 3], [1, 2, 5, 4]])
    kit.set_origin()
    for s in (-1, 1):
        a, b = (s * (XG + 0.0), YG + 0.3), (s * (XG + 0.0), YG - 5.0)
        pl = [b, a] if s > 0 else [a, b]
        z = [-F + 0.45, 0.42] if s > 0 else [0.42, -F + 0.45]
        muretto(MU, scosta(pl, 0.40), z, 0.40)
        kit.set_origin()
        for y, zt in ((YG + 0.55, 1.12), (YG - 5.25, -0.35)):                     # pilastri in testa e al piede
            scatola(MU, s * (XG + 0.35) - 0.50, s * (XG + 0.35) + 0.50, ST, zt, -y - 0.50, -y + 0.50, "fgdr")
            scatola(SC, s * (XG + 0.35) - 0.57, s * (XG + 0.35) + 0.57, zt, zt + 0.13, -y - 0.57, -y + 0.57, "fsgdur")
            urta_box(s * (XG + 0.35) - 0.50, s * (XG + 0.35) + 0.50, ST, zt, -y - 0.5, -y + 0.5)
    # aiuole alte ai lati: bastioncini a scarpa col cordone, i merletti e un pilastro agli angoli
    A, B = (-21.5, -7.15), (-9.9, -11.65)
    bastioncino([A, B, (-6.25, -11.65)], (0, 1))
    muretto(MU, [(-6.2, -7.05), (-14.0, -7.10), A], [0.22, 0.22, 0.35], 0.35)
    foglio(TE, [(-6.5, -11.3), (-6.5, -7.35), (-20.6, -7.45), (-10.0, -11.3)][::-1], 0.10)
    bastioncino([(6.25, -11.65), (14.35, -11.8), (12.15, -6.95)], (1,))
    muretto(MU, [(12.05, -6.95), (6.2, -7.05)], [0.22, 0.22], 0.35)
    foglio(TE, [(6.5, -7.35), (6.5, -11.3), (13.9, -11.4), (11.9, -7.3)][::-1], 0.10)
    # aiuole basse verso la strada, col cordolo
    for q, m in (([(-6.3, -11.7), (-9.9, -11.7), (-21.3, -7.4), (-20.8, -8.6), (-6.3, -16.3)], [(-22.0, -8.15), (-6.2, -16.55)]),
                 ([(6.3, -11.7), (6.3, -16.6), (17.4, -19.0), (14.4, -11.9)], [(6.2, -16.9), (18.1, -19.5), (14.6, -11.9)])):
        foglio(TE, q, -F + 0.26)
        muretto(MU, m, [-F + 0.34] * len(m), 0.28, cima=False)
    # pennoni
    for i in range(4):
        x = -6.75 - 1.0 * i
        kit.lathe(BI, x, 10.75, 0, [(0.1, 0.055), (8.3, 0.035)], seg=6)
        kit.ball(LE, x, 8.36, 10.75, 0.07, 6)
        scatola(MU, x - 0.2, x + 0.2, 0.1, 0.45, 10.55, 10.95, "fgdru")
    # muro verso la villa comunale
    pl = [(26.1, -19.8), (25.3, -14.0), (24.7, -9.8), (24.15, -5.0)]
    muretto(MU, pl, [rampa_dx(*q) + 0.78 for q in pl], 0.40)
    kit.set_origin()


def bastioncino(pl, pilastri):
    """muro di sostegno dell'aiuola alta."""
    nastro(MU, pl, [(0.34, ST), (0.0, -0.20)])
    nastro(SC, pl, [(0, -0.20), (0.09, -0.17), (0.12, -0.10), (0.09, -0.03), (0, 0.0)])
    muretto(MU, pl, [0.42] * len(pl), 0.36, sotto=-0.05, cima=False)
    for q in passi(pl, 0.95):
        su(q)
        scatola(DT, -0.27, 0.27, 0.42, 0.72, -0.36, 0.0, "fgdr")
        scatola(DT, -0.30, 0.30, 0.72, 0.78, -0.39, 0.03, "fgdru")
    for i in pilastri:
        a, b = pl[i], pl[i + 1]
        u = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
        su((a[0] + u[0] * 0.55, a[1] + u[1] * 0.55, *u))
        scatola(MU, -0.60, 0.60, -0.05, 1.02, -0.80, 0.03, "fgdr")
        scatola(SC, -0.66, 0.66, 1.02, 1.12, -0.86, 0.09, "fsgdur")
        urta_box(-0.6, 0.6, 0, 1.1, -0.8, 0)
    kit.set_origin()
    urta_giro(scosta(pl, 0.17), ST, 0.42)
    urta_giro(pl, 0.0, 0.78)


OCCHI = []


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    prima, tri = 0, 0
    for parte in (facciata, balcone, torri, fianco, mastio, retro, tetti, cortile, davanti):
        kit.set_origin()
        parte()
        u, t = sum(len(f) - 2 for f in scultura._COLL["f"]), sum(len(f) - 2 for _, fs in kit.parts.values() for f in fs)
        print("   %-13s triangoli %6d  urti %5d" % (parte.__name__, t - tri, u - prima))
        prima, tri = u, t
    alza = lambda v: [(x, y, z + F) for x, y, z in v]
    for m in kit.parts:
        kit.parts[m][0][:] = alza(kit.parts[m][0])
    scultura._COLL["v"][:] = alza(scultura._COLL["v"])
    scultura._LONTANO[:] = [(m, alza(v), f) for m, v, f in scultura._LONTANO]
    for m in sorted(kit.parts, key=lambda m: -sum(len(f) - 2 for f in kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    if not bozza:
        OCCHI.extend((x, y, z + 1.6 + F) for x, y, z in ([(x, y, 0) for x in (-3.4, -0.5, 2.0, 5.5) for y in (9.6, 12.5, 15.5)] + [(-3, 19.8, 0), (-0.3, 20.3, 0), (8.3, 10.5, 0), (8.4, 15, 0), (8.4, 18.2, 0),
                     (2.2, 20.6, 1.17), (8.4, 21, 3.3), (8.4, 15, 5), (8.4, 10, 5), (0, 2.5, 0), (0, 6, 0), (0, -2, 0), (-9, -4, 0), (9, -4, 0), (18, -3, 0)]))
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, passo=0.25, tieni=lambda c: False, occhi=OCCHI))
    ob["lod1_min"], ob["lod1_fermi"] = 0.8, ",".join((FC, CO, TO, TR, CR, GE, RO, PV, AR, AI, TE, MA, PO, MU, BI))
    ob["lod1_via"] = ",".join((BG, FE, GI, SH, CH, MC, LE, DT))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_da_lontano")
    rumore = lambda v, r=0.004, l=128: ("rumore", l, v, r)
    conci = lambda n, k, v, f, m, l=256: ("conci", l, n, k, v, f, m)
    img = scultura.pietre_texture("nardo_cas_", 1497, {
        FC: conci(8, 4, 0.04, 0.70, 0.05), BG: rumore(0.08, 0.012, 256), SP: rumore(0.07, 0.010), CH: rumore(0.08, 0.012), SH: rumore(0.06, 0.006), MC: rumore(0.14, 0.05), CO: conci(20, 9, 0.08, 0.83, 0.045),
        TO: conci(16, 10, 0.14, 0.76, 0.14), TR: ("colature", 256, 0.27, (0.50, 0.42, 0.32)), MA: conci(16, 8, 0.09, 0.80, 0.05), CR: conci(20, 9, 0.075, 0.86, 0.045), GA: conci(18, 8, 0.05, 0.90, 0.06), GE: rumore(0.10, 0.01),
        RO: rumore(0.11, 0.03), PV: conci(8, 5, 0.09, 0.80, 0.07), SC: rumore(0.10, 0.02), MU: conci(12, 6, 0.08, 0.84, 0.05), VE: rumore(0.05, 0.0), LE: rumore(0.10, 0.004), AR: rumore(0.05, 0.004),
        DT: rumore(0.14, 0.03), PO: rumore(0.12, 0.004), AI: rumore(0.10, 0.006, 256), BI: rumore(0.04, 0.002), TE: rumore(0.14, 0.07, 256)})
    img[GI] = scultura.girali(GI, "nardo_cas_girali.png")
    scultura.vesti(ob, img)
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    kit.save()


main()
