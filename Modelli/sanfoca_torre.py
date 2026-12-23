"""
Torre di San Foca (Melendugno): torre costiera del 1568 a base quadrata, liscia e tutta a scarpa, intonacata, con tre nicchie ad arco per faccia
(quella di mezzo ha la finestra) e il terrazzo con l'antenna della Capitaneria.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/sanfoca_torre.blend --python Modelli/sanfoca_torre.py [-- bozza]
    blender -b Modelli/sanfoca_torre.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme (Tools/sorgenti/sanfoca_torre/misure.json), piazzola e muretti dalle foto aeree. Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; 0 = centro della torre, z = 0 è la soglia della porta (alla fine tutto sale di ALZA: nel gioco il terreno verso il porto è più basso).
La "facciata" è quella con la porta, verso la strada (sud-ovest): x a destra di chi la guarda (= sud-est), d verso chi guarda.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, geometry, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import prisma, quattro  # noqa: E402
from kit import box, tube  # noqa: E402
from scultura import lastra  # noqa: E402

ID = "sanfoca_torre"
P_ = "sfoca_"
IC, IV, IM, IT, IS, IN, OR, LA, PV, MU, CP, LE, BU, FE, TG, FA, BR = (P_ + n for n in (
    "intonaco_chiaro", "intonaco_velato", "intonaco_macchia", "intonaco_sporco", "intonaco_scuro", "intonaco_nicchie", "orlo", "lastrico", "piazzola", "muretto", "copertina", "legno", "buio", "ferro", "targa",
    "faro", "cartello"))
kit.COLORS.update({
    IC: (0.84, 0.755, 0.655), IV: (0.81, 0.715, 0.612), IM: (0.768, 0.668, 0.56), IT: (0.715, 0.61, 0.502), IS: (0.66, 0.55, 0.442), IN: (0.665, 0.545, 0.425), OR: (0.81, 0.715, 0.61), LA: (0.62, 0.61, 0.57), PV: (0.745, 0.715, 0.655),
    MU: (0.795, 0.745, 0.655), CP: (0.835, 0.795, 0.715), LE: (0.24, 0.17, 0.13), BU: (0.09, 0.08, 0.075), FE: (0.55, 0.55, 0.54), TG: (0.88, 0.87, 0.84), FA: (0.17, 0.17, 0.18),
    BR: (0.37, 0.27, 0.18)})
kit.TILE.update({IC: 3.0, IV: 3.0, IM: 3.0, IT: 3.0, IS: 3.0, IN: 3.0, OR: 3.0, LA: 3.0, PV: 3.0, MU: 2.0, CP: 2.0, LE: 1.0, BU: 1.0, FE: 1.0, TG: 1.0, FA: 1.0, BR: 1.0})
kit.COLORS[OR + "_n"] = kit.COLORS[OR]                    # gemello per i solidi chiusi: il verso lo ricalcola kit.build
kit.TILE[OR + "_n"] = 3.0
INTONACI = (IC, IV, IM, IT, IS)
PELLE = INTONACI + (IN, OR)
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + PELLE           # la pelle dei muri è aperta: il verso delle facce lo decide pelle()

ALZA = 0.85                                                # la soglia sopra il terreno del gioco al centro della torre
FONDO = -2.6                                               # il terreno verso il porto cala: i muri scendono sotto
H = 10.44                                                  # orlo del terrazzo
HX, HY = 4.00, 3.88                                        # mezzi lati in cima
SCARPA = 0.0926                                            # quanto si allarga per metro, scendendo
SMUSSO = 0.10                                              # spigoli arrotondati
ZT = 9.92                                                  # piano del terrazzo
ZN, ZI, ZA = 6.10, 7.93, 8.19                              # nicchie: punta in basso, imposta, colmo dell'arco
FONDA = 0.43 / (ZI - ZN)                                   # quanto rientra il fondo della nicchia per metro sopra la punta
CASO = random.Random(1568)

esce = lambda z: SCARPA * (H - z)
rientro = lambda z: max(0.0, FONDA * (min(z, ZI + 0.1) - ZN))

# (cima sinistra, cima destra, punta sinistra, punta destra), da sinistra a destra di chi guarda la faccia; 0 porta (SO), 1 SE, 2 porto (NE), 3 NO
NICCHIE = {0: ((-3.15, -2.09, -3.42, -1.82), (-0.55, 0.45, -0.80, 0.70), (1.94, 2.98, 1.70, 3.16)),
           1: ((-2.93, -2.03, -3.37, -1.74), (-0.46, 0.52, -0.79, 0.80), (2.12, 2.95, 1.69, 3.24)),
           2: ((-3.34, -2.10, -3.58, -1.94), (-0.95, 0.38, -1.16, 0.58), (1.93, 3.11, 1.70, 3.33)),
           3: ((-2.99, -2.03, -3.38, -1.75), (-0.62, 0.47, -0.92, 0.77), (2.04, 3.09, 1.65, 3.38))}
FINESTRE = {0: (-0.49, 0.44, 5.73, 7.26), 1: (-0.46, 0.42, 5.88, 7.38), 2: (-0.93, 0.10, 5.87, 6.82), 3: (-0.28, 0.44, 6.64, 7.48)}
PORTA = (-0.54, 0.84, 0.0, 2.57)


# ---- pelle -----------------------------------------------------------------------------------------------------------------
def pelle(mat, pts, verso, vicino=True, lontano=True):
    """una faccia piana, punti (x, z, d) nel piano di lavoro, girata verso la direzione data (x, z, d). Gli intonaci da lontano (LOD1) si rifanno
    a parte: l'esportatore butta via i pezzi piccoli e fra una macchia e l'altra si vedrebbe attraverso."""
    n, o = Vector(), Vector(pts[0])
    for a, b in zip(pts[1:], pts[2:]):
        n += (Vector(a) - o).cross(Vector(b) - o)
    if n.length < 1e-9:
        return
    if n.dot(Vector(verso)) < 0:                           # (x, z, d) è una terna destra come (x, y, z) di Blender girata: il verso si conserva
        pts = pts[::-1]
    if vicino:
        kit.add(mat, [kit.P(*p) for p in pts], [list(range(len(pts)))])
    if lontano and mat in INTONACI:
        scultura.lontano(mat, [kit.P(*p) for p in pts], [list(range(len(pts)))])


def macchia(k, x, z):
    """la macchia, che sotto le nicchie sfuma nel colore del loro fondo."""
    m, fine = sporco(k, x, z), (0.17 if k > 1 else -0.25)
    for a, b, pa, pb in NICCHIE[k]:
        u = max(0.0, 1 - max(0.0, pa - x, x - pb) / 0.35) * max(0.0, 1 - max(0.0, z - ZN - 0.1, ZN - 0.25 - z) / 0.8)
        m += (fine - m) * min(1.0, u * 1.3)
    return m


def sporco(k, x, z):
    """quanto è macchiato l'intonaco in quel punto: sotto -0.1 è chiaro, sopra 0.44 è scuro (guardando le foto del 2008 e del 2022)."""
    n = 1.15 * noise.fractal(Vector((x * 0.42 + 7.3 * k, z * 0.30, 3.1 * k)), 0.8, 2.2, 3) + 0.45 * noise.noise(Vector((x * 1.9, z * 1.3 + 5 * k, 9.0)))
    campana = lambda cx, cz, rx, rz: math.exp(-((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2)
    if k == 0:                                             # porta: chiara, sporca in basso a destra e allo spigolo
        return n - 0.64 + 0.55 * campana(4.2, 1.5, 1.6, 2.2) + 0.35 * campana(-4.0, 2.8, 0.8, 2.5) + 0.25 * campana(0, 0.2, 6, 0.8)
    if k == 1:                                             # lato del sole: chiara, scrostata verso lo spigolo del porto
        return n - 0.48 + 0.50 * campana(2.6, 8.0, 1.6, 2.6) + 0.35 * campana(2.0, 5.0, 1.4, 1.2) + 0.22 * campana(-3.4, 9.6, 1.6, 0.8)
    if k == 2:                                             # porto: macchiata, scura a destra
        return n - 0.06 + 0.50 * campana(3.4, 3.4, 2.2, 3.2) + 0.40 * campana(-2.0, 5.2, 1.8, 0.8) - 0.45 * campana(-2.6, 9.2, 2.0, 1.2) - 0.35 * campana(-2.5, 1.5, 2.0, 1.6)
    return n - 0.02 + 0.62 * campana(0.6, 2.0, 4.2, 1.9) + 0.30 * campana(3.2, 7.6, 1.2, 2.6) - 0.62 * campana(-0.7, 5.2, 1.0, 1.4) - 0.30 * campana(-3.2, 7.0, 1.3, 2.2)


SOGLIE = (-0.10, 0.08, 0.26, 0.44)


def tinta(k, x, z):
    m = macchia(k, x, z)
    return INTONACI[sum(m >= s for s in SOGLIE)]


def contorni(k, w, passo=0.22, soglie=SOGLIE):
    """linee dove l'intonaco cambia colore (quadretti marcianti), come segmenti (x, z)."""
    nx, nz = int(2 * w(FONDO) / passo) + 2, int((H + 1.3) / passo) + 1
    X, Z = [-(nx - 1) * passo / 2 + passo * i for i in range(nx)], [-1.0 + passo * j for j in range(nz)]
    f = [[macchia(k, x, z) for x in X] for z in Z]
    out = []

    def letta(x, z):                                       # la macchia letta fra i nodi: gli stessi confini delle linee
        u, v = (x - X[0]) / passo, (z - Z[0]) / passo
        i, j = max(0, min(nx - 2, int(u))), max(0, min(nz - 2, int(v)))
        u, v = u - i, v - j
        m = (f[j][i] * (1 - u) + f[j][i + 1] * u) * (1 - v) + (f[j + 1][i] * (1 - u) + f[j + 1][i + 1] * u) * v
        return INTONACI[sum(m >= s for s in SOGLIE)]
    for s in soglie:
        for j in range(nz - 1):
            for i in range(nx - 1):
                q = [(X[i], Z[j], f[j][i]), (X[i + 1], Z[j], f[j][i + 1]), (X[i + 1], Z[j + 1], f[j + 1][i + 1]), (X[i], Z[j + 1], f[j + 1][i])]
                t = []
                for (xa, za, fa), (xb, zb, fb) in zip(q, q[1:] + q[:1]):
                    if (fa < s) != (fb < s):
                        r = (s - fa) / (fb - fa)
                        t.append((round(xa + (xb - xa) * r, 3), round(za + (zb - za) * r, 3)))
                for a, b in zip(t[::2], t[1::2]):
                    if a != b:
                        out.append((a, b))
    return out, letta


def nicchia(xa, xb, pa, pb, n=6):
    """contorno sul muro, dalla punta sinistra in senso antiorario: (x, z)."""
    c, r = (xa + xb) / 2, (xb - xa) / 2
    return [(pa, ZN), (pb, ZN)] + [(c + r * math.cos(t), ZI + (ZA - ZI) * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))]


def dentro_poligono(x, z, q):
    c = False
    for (xa, za), (xb, zb) in zip(q, q[1:] + q[:1]):
        if (za > z) != (zb > z) and x < xa + (z - za) * (xb - xa) / (zb - za):
            c = not c
    return c


def onda(k, i):
    """l'orlo del terrazzo non è a filo: pochi centimetri di su e giù."""
    return 0.035 * math.sin(k * 2.1 + i * 1.3) + 0.02 * math.sin(k * 5 + i * 2.7)


def triangola(poligoni, segmenti):
    """triangoli (di punti x, z) che rispettano tutti i bordi dati."""
    v, e = [], []
    for q in poligoni:
        o = len(v)
        v += q
        e += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]
    for a, b in segmenti:
        v += [a, b]
        e.append((len(v) - 2, len(v) - 1))
    pv, _, pf, *_ = geometry.delaunay_2d_cdt([Vector(p) for p in v], e, [], 0, 0.004)
    return [[tuple(pv[i]) for i in f] for f in pf]


def faccia(k):
    kit.set_origin()
    telaio, h = quattro(0.0, 0.0, HX, HY)[k]
    kit.frame[:] = telaio
    w = lambda z: h + esce(z) - SMUSSO
    cima = [(w(H - 0.07) * (2 * i / 8 - 1), H - 0.07 + onda(k, i)) for i in range(9)]
    pelo = [(-w(FONDO), FONDO), (w(FONDO), FONDO)] + cima[::-1]
    nic = [nicchia(*q) for q in NICCHIE[k]]
    x0, x1, z0, z1 = FINESTRE[k]
    vuoti = nic[:]
    if z0 < ZN:                                            # la finestra scende sotto la punta della nicchia
        vuoti.append([(x0, z0), (x1, z0), (x1, ZN), (x0, ZN)])
    if k == 0:
        a, b, c, d = PORTA
        vuoti.append([(a, c), (b, c), (b, d), (a, d)])
    for vicino, passo, soglie in ((True, 0.22, SOGLIE), (False, 0.44, SOGLIE[1::2])):
        linee, letta = contorni(k, w, passo, soglie)
        for t in triangola([pelo] + vuoti, linee):
            x, z = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
            if dentro_poligono(x, z, pelo) and not any(dentro_poligono(x, z, q) for q in vuoti):
                mat = letta(x, z)
                pelle(mat if vicino else {IV: IC, IT: IM}.get(mat, mat), [(a, b, esce(b)) for a, b in t], (0, 0, 1), vicino, not vicino)
    # nicchie: fondo inclinato, spalle a triangolo, sottarco
    for i, q in enumerate(nic):
        cx = (NICCHIE[k][i][0] + NICCHIE[k][i][1]) / 2
        d = lambda z: esce(z) - rientro(z)
        fin = [(x0, max(z0, ZN)), (x1, max(z0, ZN)), (x1, z1), (x0, z1)]
        for t in triangola([q] + ([fin] if i == 1 else []), [((q[0][0] - 0.2, 6.9), (q[1][0] + 0.2, 6.9))]):
            x, z = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
            if dentro_poligono(x, z, q) and not (i == 1 and dentro_poligono(x, z, fin)):
                pelle((IT if z > 6.9 else IM) if k > 1 else (IV if z > 6.9 else IC), [(a, b, d(b)) for a, b in t], (0, 0, 1))
        for (xa, za), (xb, zb) in zip(q[1:], q[2:] + q[:1]):
            pelle(IN, [(xa, za, esce(za)), (xb, zb, esce(zb)), (xb, zb, d(zb)), (xa, za, d(za))], (cx - (xa + xb) / 2, ZI - 1.2 - (za + zb) / 2 if min(za, zb) >= ZI else 0, 0))
    # finestra: vano profondo, telaio scuro
    muro = lambda z: esce(z) - rientro(z)
    dp = esce(z1) - rientro(z1) - (0.25 if k > 1 else 0.62)
    zz = sorted({z0, z1} | ({ZN} if z0 < ZN < z1 else set()))
    vano(x0, x1, z0, z1, zz, muro, dp, IN)
    box(BU, x0 - 0.02, x1 + 0.02, z0 - 0.02, z1 + 0.02, dp - 0.10, dp - 0.04)
    t = 0.06
    for a, b, c, e in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0, x1, z1 - t, z1), (x0, x1, z0, z0 + t), ((x0 + x1) / 2 - 0.025, (x0 + x1) / 2 + 0.025, z0, z1)):
        box(LE, a, b, c, e, dp - 0.05, dp + 0.01)
    if k == 2:                                             # il faretto sul davanzale
        f = -0.35
        box(FA, f - 0.21, f + 0.21, z0 + 0.12, z0 + 0.44, esce(z0) - 0.34, esce(z0) - 0.18)
        box(TG, f - 0.17, f + 0.17, z0 + 0.16, z0 + 0.40, esce(z0) - 0.19, esce(z0) - 0.17)
        box(FA, f - 0.23, f + 0.23, z0, z0 + 0.05, esce(z0) - 0.30, esce(z0) - 0.22)


def vano(x0, x1, z0, z1, zz, muro, dp, mat):
    """spalle, davanzale e architrave di un foro: dal filo del muro (muro(z)) fino al piano dp."""
    prof = [(muro(z), z) for z in zz]
    for x, v in ((x0, 1), (x1, -1)):
        pelle(mat, [(x, z, d) for d, z in prof] + [(x, z1, dp), (x, z0, dp)], (v, 0, 0))
    pelle(mat, [(x0, z0, muro(z0)), (x1, z0, muro(z0)), (x1, z0, dp), (x0, z0, dp)], (0, 1, 0))
    pelle(mat, [(x0, z1, muro(z1)), (x1, z1, muro(z1)), (x1, z1, dp), (x0, z1, dp)], (0, -1, 0))


def porta():
    kit.set_origin()
    kit.frame[:] = quattro(0.0, 0.0, HX, HY)[0][0]
    x0, x1, z0, z1 = PORTA
    dp = esce(0) - 0.50
    vano(x0, x1, z0, z1, [z0, z1], esce, dp, IN)
    # secondo squarcio, più stretto e più basso; in fondo il battente di legno scuro
    a, b, c, dq = x0 + 0.02, x1 - 0.17, 2.30, dp - 0.45
    pelle(IN, [(a, c, dp), (b, c, dp), (b, z1, dp), (a, z1, dp)], (0, 0, 1))
    pelle(IN, [(b, 0, dp), (x1, 0, dp), (x1, z1, dp), (b, z1, dp)], (0, 0, 1))
    pelle(IN, [(x0, 0, dp), (a, 0, dp), (a, z1, dp), (x0, z1, dp)], (0, 0, 1))
    vano(a, b, 0.0, c, [0.0, c], lambda z: dp, dq, IN)
    box(LE, a, b, 0.0, c, dq - 0.06, dq)
    m = (a + b) / 2
    for u, v in ((a + 0.07, m - 0.05), (m + 0.05, b - 0.07)):       # due ante con le specchiature
        for p, q in ((0.14, 0.95), (1.07, 2.16)):
            box(LE, u, v, p, q, dq - 0.02, dq + 0.022)
    box(FE, m + 0.06, m + 0.09, 1.0, 1.14, dq, dq + 0.05)
    box(CP, x0 - 0.06, x1 + 0.06, -0.13, 0.012, esce(0) - 0.9, esce(0) + 0.07)       # soglia
    box(TG, 1.04, 1.56, 2.17, 2.55, esce(2.4) - 0.03, esce(2.4) + 0.045)          # targa
    for p, q, r in ((1.27, 1.33, 2.44), (1.12, 1.48, 2.36), (1.17, 1.43, 2.29)):
        box(LE, p, q, r, r + (0.07 if r > 2.4 else 0.022), esce(2.4) + 0.04, esce(2.4) + 0.049)


def spigoli():
    """i quattro spigoli arrotondati e l'orlo largo del terrazzo."""
    kit.set_origin()
    F = quattro(0.0, 0.0, HX, HY)
    n = 18
    zz = [FONDO] + [(H - 0.07) * i / n for i in range(n + 1)]
    orlo = []                                              # punti dell'orlo, in pianta, in senso antiorario visti dall'alto
    for k in range(4):
        (ta, ha), (tb, hb) = F[k], F[(k + 1) % 4]
        p = {}
        for lato, t, s, h, q, i in (("a", ta, 1, ha, k, 8), ("b", tb, -1, hb, (k + 1) % 4, 0)):
            kit.frame[:] = t
            for j, z in enumerate(zz):
                zv = H - 0.07 + onda(q, i) if j == len(zz) - 1 else z
                p[lato, j] = kit.P(s * (h + esce(z) - SMUSSO), zv, esce(zv))
                u = 0.293 * SMUSSO                         # punto di mezzo del quarto di tondo
                p[lato + "m", j] = kit.P(s * (h + esce(z) - u), zv, esce(z) - u)
            if lato == "a":
                orlo += [kit.P((h + esce(H - 0.07) - SMUSSO) * (2 * m / 8 - 1), H - 0.07 + onda(q, m), esce(H - 0.07)) for m in range(9)]
        kit.frame[:] = ta
        fuori = Vector(kit.P(1, 0, 1)) - Vector(kit.P(0, 0, 0))
        for j in range(len(zz) - 1):
            z = (zz[j] + zz[j + 1]) / 2
            mat = tinta(k, ha + esce(z) - 0.3, z)
            for u, v in ((p["a", j], p["am", j]), (p["am", j], p["b", j])):
                u2, v2 = {id(p["a", j]): p["a", j + 1], id(p["am", j]): p["am", j + 1]}[id(u)], {id(p["am", j]): p["am", j + 1], id(p["b", j]): p["b", j + 1]}[id(v)]
                q = [u, v, v2, u2]
                nn = (Vector(v) - Vector(u)).cross(Vector(u2) - Vector(u))
                q = q if nn.dot(fuori) > 0 else q[::-1]
                kit.add(mat, q, [[0, 1, 2, 3]])
                scultura.lontano(mat, q, [[0, 1, 2, 3]])
    kit.set_origin()
    m = len(orlo)
    giri = [orlo]
    for dentro, su in ((0.03, 0.05), (0.10, 0.07), (0.72, 0.05), (0.76, None)):
        giri.append([(x * (1 - dentro / 4), y * (1 - dentro / 4), z + su if su is not None else ZT) for x, y, z in orlo])
    for a, b in zip(giri, giri[1:]):
        for i in range(m):
            q = [a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]]
            nn = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[0]))
            c = Vector((0, 0, 1)) if b is not giri[-1] else Vector((-q[0][0], -q[0][1], 0))
            kit.add(OR, q if nn.dot(c) > 0 else q[::-1], [[0, 1, 2, 3]])


def terrazzo():
    kit.set_origin()
    box(LA, -3.4, 3.4, ZT - 0.10, ZT, -3.3, 3.3)
    box(OR + "_n", 2.95, 3.66, ZT - 0.05, 11.30, -2.06, -1.22)    # comignolo quadrato presso l'orlo di sud-est
    # antenna: palo in tubo e stilo bianco
    x, d = 0.12, -0.06
    box(OR + "_n", x - 0.22, x + 0.22, ZT, ZT + 0.18, d - 0.22, d + 0.22)
    tube(FE, (x, ZT, d), (x, 17.0, d), 0.045, 0.032, seg=6)
    tube(TG, (x + 0.05, 16.75, d), (x + 0.03, 18.9, d), 0.030, 0.012, seg=5)
    for z in (12.6, 16.2, 16.75):
        box(FA, x - 0.05, x + 0.08, z, z + 0.07, d - 0.05, d + 0.05)
    tube(FE, (-3.45, H - 0.3, -0.9), (-3.45, 11.25, -0.9), 0.022, seg=5)
    for px, pd in ((-1.6, 2.7), (0.3, 2.75), (1.7, 2.65)):                        # cassette dietro il muretto (foto aeree)
        box(TG, px - 0.22, px + 0.22, ZT, ZT + 0.34, pd - 0.14, pd + 0.14)


# ---- piazzola --------------------------------------------------------------------------------------------------------------
MURETTI = (([(-7.75, 4.95), (-8.25, -4.4), (-5.9, -6.95), (5.2, -6.95)], -0.12), ([(7.45, -5.0), (7.0, 4.75)], -0.25))
ZS, ZG = -0.05, -0.37                                      # piano davanti alla porta, piano verso lo spigolo ovest
XG, DF = -3.25, 8.7                                        # gradino fra i due; fine della piazzola verso la strada


def muretto(linea, cima, sp=0.40, base=FONDO):
    pl = [Vector(p) for p in linea]
    lati = []
    for i, p in enumerate(pl):
        a = (p - pl[i - 1]).normalized() if i else (pl[1] - p).normalized()
        b = (pl[i + 1] - p).normalized() if i < len(pl) - 1 else a
        n = Vector((-(a + b).y, (a + b).x)).normalized()
        c = sp / 2 / max(0.5, n.dot(Vector((-a.y, a.x))))
        lati.append((n, c, p))
    pianta = lambda e, i, j: [tuple(lati[m][2] + lati[m][0] * s * (lati[m][1] + e)) for m, s in ((i, 1), (i, -1), (j, -1), (j, 1))]
    for i in range(len(pl) - 1):
        for mat, e, z0, z1 in ((MU, 0.0, base, cima - 0.07), (CP, 0.025, cima - 0.075, cima)):
            q = pianta(e, i, i + 1)
            if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])) < 0:
                q = q[::-1]
            lastra(mat, q, z0, z1)


def piazzola(semplice=False):
    kit.set_origin()
    # lastricato: due piani, poi scende dolce verso la strada (sotto il terreno del gioco, che lì sale)
    giro = [(XG, DF), (XG, -6.8), (5.3, -6.8), (7.3, -5.0), (6.95, 4.9), (7.4, DF)]
    basso = [(-8.1, DF), (-7.75, 4.9), (-8.2, -4.4), (-5.85, -6.8), (XG, -6.8), (XG, DF)]
    for q, z in ((giro, ZS), (basso, ZG)):
        if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])) < 0:
            q = q[::-1]
        lastra(MU, q, FONDO, z - 0.14)
        lastra(PV, q, z - 0.14, z)
    for x0, x1, z in ((XG, 7.4, ZS), (-8.1, XG, ZG)):
        kit.wedge(PV, x0, x1, [(DF, FONDO), (DF, z), (DF + 3.4, z - 0.92), (DF + 3.4, FONDO)])
    if semplice:
        return
    box(CP, XG - 0.03, XG + 0.30, ZG - 0.1, ZS + 0.004, 4.4, DF)                   # cordolo del gradino
    kit.wedge(CP, XG - 0.03, XG + 0.30, [(DF, FONDO), (DF, ZS + 0.004), (DF + 3.41, ZS - 0.916), (DF + 3.41, FONDO)])
    # cartello marrone sul palo
    tube(FE, (4.55, ZS, 7.9), (4.55, 2.0, 7.9), 0.03, seg=6)
    box(BR, 4.05, 5.05, 1.68, 2.12, 7.93, 7.96)
    for r in (1.98, 1.88, 1.78):
        box(TG, 4.2, 4.9, r, r + 0.035, 7.95, 7.965)


# ---- collisioni ------------------------------------------------------------------------------------------------------------
def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def masse():
    def f():
        kit.set_origin()
        r = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        v = [kit.P(s * (HX + esce(z)), z, t * (HY + esce(z))) for z in (FONDO, H) for s, t in r]
        kit.add(PV, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        box(PV, 2.95, 3.66, H - 0.1, 11.30, -2.06, -1.22)
        piazzola(True)
        # il gradino di 32 cm si sale: scivolo invisibile
        kit.prism(PV, [(XG - 0.9, ZG - 0.02), (XG + 0.02, ZG - 0.02), (XG + 0.02, ZS)], 4.4, DF + 0.0)
        for linea, cima in MURETTI:
            muretto(linea, cima)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    for k in range(4):
        faccia(k)
    porta()
    spigoli()
    terrazzo()
    piazzola()
    for linea, cima in MURETTI:
        muretto(linea, cima)
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.45
    ob["lod1_fermi"] = ",".join((IN, OR, LA, PV, MU, CP, BU, OR + "_n"))
    ob["lod1_via"] = ",".join(INTONACI + (FA,))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006, n=128: ("rumore", n, v, r)
    img = scultura.pietre_texture("sanfoca_", 1568, {
        IC: rumore(0.055, 0.006, 256), IV: rumore(0.065, 0.008, 256), IM: rumore(0.075, 0.010, 256), IT: rumore(0.085, 0.012, 256), IS: rumore(0.09, 0.014, 256), IN: rumore(0.075, 0.008), OR: rumore(0.08, 0.010), OR + "_n": rumore(0.08, 0.01),
        LA: rumore(0.07, 0.01), PV: ("conci", 256, 5, 5, 0.03, 0.88, 0.05), MU: ("conci", 256, 11, 7, 0.075, 0.74, 0.05), CP: ("conci", 128, 4, 4, 0.04, 0.86, 0.04),
        LE: rumore(0.12, 0.0), BU: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), TG: rumore(0.03, 0.0), FA: rumore(0.05, 0.0), BR: rumore(0.05, 0.0)})
    scultura.vesti(ob, img)
    fatti = set()
    for nome in ("Modello", "Lontano", "Collider"):        # la soglia sale di ALZA sul terreno del gioco
        for o in (bpy.data.collections[nome].objects if nome in bpy.data.collections else ()):
            if o.type == "MESH" and o.data.name not in fatti:
                o.data.transform(Matrix.Translation((0, 0, ALZA)))
                fatti.add(o.data.name)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
