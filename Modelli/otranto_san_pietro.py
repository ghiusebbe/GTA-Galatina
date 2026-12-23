"""
Basilica di San Pietro, Otranto: chiesetta bizantina a croce greca dentro un quadrato (IX-X secolo). Quattro bracci a capanna, quattro baie
basse agli angoli, tamburo tondo in mezzo, tre absidi a est, campaniletto a vela a sud.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/otranto_san_pietro.blend --python Modelli/otranto_san_pietro.py [-- bozza]
    blender -b Modelli/otranto_san_pietro.blend --python Tools/blender_landmark.py -- esporta

Misure: sei foto risolte insieme (Tools/sorgenti/otranto_san_pietro/misure.json), scala dall'ortofoto; fonti e stime: LEGGIMI.md lì accanto.
Unità: metri. Ogni muro si lavora nel suo piano (vai("O"), "S", "E", "N"): x da sinistra a destra di chi lo guarda, 0 in mezzo; d sporgenza dal
filo del muro; z dalla soglia della porta (la strada sta ALZA più in basso: ci pensa kit.P).
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, lathe, prism, tube  # noqa: E402
from scultura import arco  # noqa: E402

ID = "otranto_san_pietro"
ALZA = 0.60                                                # soglia sopra la strada: tre gradini da 20 cm
L = 4.80                                                   # mezzo lato del quadrato
H = 2.40                                                   # mezza larghezza dei bracci della croce
GIU = -2.0                                                 # i muri scendono sotto terra: la strada vera è in pendenza
NOMI = ("conci", "dorato", "calce", "avorio", "rosa", "tufo", "nuovo", "pietrame", "scuro", "muffa", "nero", "cornice", "coppi", "coppi_bordo", "coppi_chiari", "lastre", "legno",
        "ferro", "bronzo", "buio", "gradini", "carta", "chiari")
CN, DO, CA, AV, RS, TU, NU, PM, SC, MU, NE, CO, TE, TB, TC, LA, LG, FE, BR, BU, GR, FO, CH = ("osp_" + n for n in NOMI)
kit.COLORS.update({
    CN: (0.80, 0.67, 0.48), DO: (0.80, 0.67, 0.47), CA: (0.88, 0.80, 0.67), AV: (0.82, 0.75, 0.61), RS: (0.88, 0.75, 0.62), TU: (0.75, 0.63, 0.45), NU: (0.76, 0.65, 0.46), PM: (0.69, 0.58, 0.42),
    SC: (0.65, 0.54, 0.39), MU: (0.56, 0.49, 0.34), NE: (0.57, 0.49, 0.37), CO: (0.86, 0.78, 0.64), TE: (0.72, 0.43, 0.28), TB: (0.57, 0.28, 0.19), TC: (0.74, 0.65, 0.52), LA: (0.74, 0.67, 0.53),
    LG: (0.29, 0.16, 0.10), FE: (0.13, 0.11, 0.10), BR: (0.33, 0.37, 0.31), BU: (0.07, 0.06, 0.06), GR: (0.76, 0.69, 0.57), FO: (0.86, 0.84, 0.78), CH: (0.82, 0.73, 0.57)})
kit.TILE.update({CN: 2.6, DO: 2.6, CA: 3.2, AV: 3.2, RS: 3.2, TU: 1.6, NU: 2.2, PM: 1.5, SC: 1.5, MU: 1.2, NE: 1.0, CO: 1.6, TE: 1.5, TB: 1.0, TC: 1.5, LA: 1.2, LG: 1.4, FE: 1.0, BR: 1.0, BU: 1.0, GR: 1.6, FO: 0.8, CH: 2.2})

_P = kit.P
kit.P = lambda x, z, d: (lambda p: (p[0], p[1], p[2] + ALZA))(_P(x, z, d))
FACCE = {"O": ((-L, -L), (L, -L)), "S": ((L, -L), (L, L)), "E": ((L, L), (-L, L)), "N": ((-L, L), (-L, -L))}

# gronda sinistra, colmo, gronda destra di ogni braccio; gronda (verso nord o sud) e cima (contro la croce) di ogni baia d'angolo
BRACCI = {"O": (5.50, 6.04, 5.38), "S": (5.42, 5.93, 5.36), "E": (5.34, 5.78, 5.22), "N": (5.46, 6.10, 5.64)}
BAIE = {"NO": (4.08, 4.46), "SO": (3.88, 4.32), "SE": (3.76, 4.31), "NE": (3.82, 4.30)}
# archi ciechi: centro, imposta, raggio
GRANDE = {"O": (0.01, 4.00, 1.63), "S": (0.13, 4.10, 1.47), "N": (0.05, 4.18, 1.58)}
BASSO = {"S": (0.10, 2.33, 0.65), "N": (0.07, 2.35, 0.72)}
LATI = {"S": ((-2.98, 2.14, 0.87), (3.12, 2.10, 0.75)), "N": ((-3.05, 2.14, 0.82), (3.14, 2.34, 0.79)), "O": ((-3.09, 3.18, 0.77), (3.20, 3.12, 0.71))}
FINESTRA = {"O": (0.05, 4.92, 0.35, 3.96), "S": (0.17, 4.90, 0.32, 4.00), "N": (0.02, 5.06, 0.34, 4.13)}
PORTA = (0.03, 2.29, 0.75)
F1, F2, F3 = -0.24, -0.34, -0.70                           # fondo dell'arco grande, fondo dell'arco basso, dietro


def vai(lato):
    kit.set_frame(*FACCE[lato])


def muro(mat, tratti, archi, z0, d0, d1, n=14):
    """muro a strisce: tratti = [(xa, za, xb, zb)] della cima, archi = [(centro, imposta, raggio, base)] dei vani a tutto sesto."""
    for xa, za, xb, zb in tratti:
        tagli = {xa, xb}
        for xc, zs, r, zg in archi:
            tagli |= {xc - r * math.cos(math.pi * i / n) for i in range(n + 1)}
        tagli = sorted(t for t in tagli if xa - 1e-6 <= t <= xb + 1e-6)
        tagli = [t for i, t in enumerate(tagli) if i == 0 or t - tagli[i - 1] > 1e-5]
        cima = lambda x: za + (zb - za) * (x - xa) / (xb - xa)
        for a, b in zip(tagli, tagli[1:]):
            m, da, db = (a + b) / 2, z0, z0
            for xc, zs, r, zg in sorted((q for q in archi if abs(m - q[0]) < q[2]), key=lambda q: q[3]):
                if zg > max(da, db) + 1e-4:
                    prism(mat, [(a, da), (b, db), (b, zg), (a, zg)], d0, d1)
                da, db = (zs + math.sqrt(max(0.0, r * r - (t - xc) ** 2)) for t in (a, b))
            prism(mat, [(a, da), (b, db), (b, cima(b)), (a, cima(a))], d0, d1)


def rappezzo(mat, x0, x1, z0, z1, seme, d=0.0, corso=0.30, gioco=0.16, archi=(), spesso=0.010, lati=(1, 1)):
    """macchia di conci o d'intonaco coi bordi a dente, un corso sì e uno no; si ferma da sola contro gli archi."""
    rnd, n = random.Random(seme), max(1, round((z1 - z0) / corso))
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        xa, xb = x0 + lati[0] * rnd.uniform(0, gioco), x1 - lati[1] * rnd.uniform(0, gioco)
        for xc, zs, r in archi:
            w = r if a <= zs else math.sqrt(max(0.0, r * r - (a - zs) ** 2))
            if w > 0 and xa < xc + w and xb > xc - w:
                if xc - w - xa > xb - xc - w:
                    xb = xc - w - 0.004
                else:
                    xa = xc + w + 0.004
        if xb - xa > 0.05:
            box(mat, xa, xb, a, b, d - 0.02, d + spesso)


def cunei(mat, xc, zs, r, largo, d, seme, gioco=0.05, giu=0.0, da=0.0, a=math.pi, n=11):
    """ghiera di conci attorno a un arco: ogni cuneo lungo a modo suo; giu = quanto scende dritta sugli stipiti."""
    rnd = random.Random(seme)
    for i in range(n):
        t0, t1, q = da + (a - da) * i / n, da + (a - da) * (i + 1) / n, r + largo + rnd.uniform(-gioco, gioco)
        prism(mat, [(xc + r * math.cos(t), zs + r * math.sin(t)) for t in (t0, t1)] + [(xc + q * math.cos(t), zs + q * math.sin(t)) for t in (t1, t0)], d - 0.02, d + 0.012)
    if giu > 0:
        k = max(1, round(giu / 0.30))
        for s in (-1, 1):
            for i in range(k):
                q = largo * (1.35 if i % 2 else 0.95) + rnd.uniform(-gioco, gioco)
                z = zs - giu * (i + 1) / k
                box(mat, *sorted((xc + s * r, xc + s * (r + q))), z, z + giu / k, d - 0.02, d + 0.012)


def coppo(x0, z0, d0, x1, z1, d1, r0=0.078, r1=0.068, mat=None):
    """fila di coppi dal colmo alla gronda: mezza canna schiacciata, chiusa in fondo; la bocca sulla gronda è più scura."""
    ax, az, ad = x1 - x0, z1 - z0, d1 - d0
    ln = math.sqrt(ax * ax + az * az + ad * ad)
    ax, az, ad = ax / ln, az / ln, ad / ln
    g = math.hypot(ax, ad)
    lx, ld = -ad / g, ax / g                                # di traverso, in piano
    ux, uz, ud = -az * ax / g, g, -az * ad / g              # in su, ad angolo retto con la fila
    v = []
    for (x, z, d), r in (((x0, z0, d0), r1), ((x1, z1, d1), r0)):
        for t in (0, 45, 90, 135, 180):
            c, s = r * math.cos(math.radians(t)), r * math.sin(math.radians(t))
            v.append(kit.P(x + lx * c + ux * s, z + uz * s, d + ld * c + ud * s))
    kit.add(mat or TE, v, [[i, i + 1, i + 6, i + 5] for i in range(4)] + [[0, 5, 9, 4], [4, 3, 2, 1, 0]])
    kit.add(TB, [kit.P(x1 + lx * r0 * 1.12 * c + ux * r0 * 1.15 * s + ax * e, z1 + uz * r0 * 1.15 * s + az * e, d1 + ld * r0 * 1.12 * c + ud * r0 * 1.15 * s + ad * e)
                 for e in (-0.10, 0.02) for c, s in ((1, -0.12), (0.71, 0.71), (0, 1), (-0.71, 0.71), (-1, -0.12))],
            [[i, i + 1, i + 6, i + 5] for i in range(4)] + [[0, 5, 9, 4], [4, 3, 2, 1, 0], [5, 6, 7, 8, 9]])


def falda(a, b, c, e, passo=0.185, sporge=0.10, mat=None, sotto=0.10):
    """falda di coppi: a-b il colmo, c-e la gronda (punti x, z, d); le file vanno da a-b a c-e e la gronda sporge."""
    def oltre(p, q, s):
        ln = math.dist(p, q)
        return tuple(v + (v - u) * s / ln for u, v in zip(p, q))
    c, e = oltre(a, c, sporge), oltre(b, e, sporge)
    giu = lambda p: (p[0], p[1] - sotto, p[2])
    alto, basso = (a, b, e, c), tuple(giu(p) for p in (a, b, e, c))
    kit.add(mat or TE, [kit.P(*p) for p in alto + basso], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    n = max(1, round(math.dist(c, e) / passo))
    for i in range(n):
        t = (i + 0.5) / n
        p, q = (tuple(u + (v - u) * t for u, v in zip(k, w)) for k, w in ((a, b), (c, e)))
        coppo(*p, *q, mat=mat)


def grata(xc, zs, r, zb, d, colonne, righe, traverso=None):
    """inferriata di un vano ad arco."""
    for i in range(1, colonne):
        x = xc - r + 2 * r * i / colonne
        z1 = zs + math.sqrt(max(0.0, r * r - (x - xc) ** 2))
        box(FE, x - 0.012, x + 0.012, zb, z1, d - 0.012, d + 0.012)
    for i in range(1, righe + 1):
        z = zb + (zs + r - zb) * i / (righe + 1)
        w = r if z <= zs else math.sqrt(max(0.0, r * r - (z - zs) ** 2))
        box(FE, xc - w, xc + w, z - 0.012, z + 0.012, d - 0.015, d + 0.009)
    if traverso:
        box(LG, xc - r, xc + r, traverso - 0.05, traverso + 0.05, d - 0.05, d + 0.03)


# ---- i muri dritti ------------------------------------------------------------------------------------------------------
def braccio(lato, mat, alto):
    """il muro col frontone di un braccio: arco grande cieco, dentro la finestra e sotto un secondo arco murato (a ovest la porta)."""
    vai(lato)
    zl, zc, zr = BRACCI[lato]
    tratti = [(-H, zl, 0.0, zc), (0.0, zc, H, zr)]
    if lato == "E":
        muro(mat, tratti, [], GIU, F3, 0.006)
        return
    xg, zg, rg = GRANDE[lato]
    muro(mat, tratti, [(xg, zg, rg, GIU)], GIU, F1, 0.0, 18)
    fx, fs, fr, fb = FINESTRA[lato]
    bx, bs, br = BASSO.get(lato) or PORTA
    base = GIU if lato != "O" else 0.0
    dentro = [(-H, zl - 0.25, 0.0, zc - 0.25), (0.0, zc - 0.25, H, zr - 0.25)]
    muro(alto, dentro, [(bx, bs, br, base), (fx, fs, fr, fb)], GIU, F2, F1, 12)
    vani = [(fx, fs, fr, fb)] + ([(bx, bs, br, base)] if lato == "O" else [])
    muro(alto, dentro, vani, GIU, F3, F2, 12)
    box(BU, fx - fr - 0.1, fx + fr + 0.1, fb - 0.1, fs + fr + 0.05, F3 - 0.05, F3 + 0.02)
    grata(fx, fs, fr, fb, F1 - 0.05, 5 if lato != "S" else 5, 7, fs - 0.02 if lato == "N" else None)
    arco(LG, fx, fs, fr, fr, 0.035, F1 - 0.09, F1 - 0.04, 12)
    for s in (-1, 1):
        box(LG, *sorted((fx + s * fr, fx + s * (fr - 0.035))), fb, fs, F1 - 0.09, F1 - 0.04)


def baia(lato, mat, tratto, arco_, fondo, incasso):
    xc, zs, r = arco_
    muro(mat, [tratto], [(xc, zs, r, GIU)], GIU, -incasso, 0.0, 14)
    muro(fondo, [(tratto[0], tratto[1] - 0.2, tratto[2], tratto[3] - 0.2)], [], GIU, F3, -incasso)


Q = L + F3                                                 # filo interno dei muri nord e sud, che tengono gli spigoli


def quota(zg, za, x):
    """cima del muro ovest o est di una baia: sale dalla gronda (in L) alla croce (in H)."""
    return zg + (za - zg) * (L - x) / (L - H)


def rampa(mat, a, b, zg, za):
    """muro di una baia a est, con la cima che sale verso la croce; allo spigolo c'è già quello nord o sud."""
    q = a * Q / L
    t = (q, quota(zg, za, Q), b, za)
    muro(mat, [t if q < b else (t[2], t[3], t[0], t[1])], [], GIU, F3, 0.006)
    t = (a, zg, q, quota(zg, za, Q))
    muro(mat, [t if q < b else (t[2], t[3], t[0], t[1])], [], GIU, -0.1, 0.006)


def muri():
    braccio("O", DO, CA)
    braccio("S", CA, CA)
    braccio("N", CN, CN)
    braccio("E", AV, AV)
    vai("N")
    baia("N", CN, (-L, BAIE["NE"][0], -H, BAIE["NE"][0] + 0.06), LATI["N"][0], CA, 0.14)
    baia("N", CN, (H, BAIE["NO"][0], L, BAIE["NO"][0]), LATI["N"][1], PM, 0.16)
    vai("S")
    baia("S", CN, (-L, BAIE["SO"][0], -H, BAIE["SO"][0] + 0.06), LATI["S"][0], CA, 0.16)
    baia("S", CA, (H, BAIE["SE"][0] + 0.04, L, BAIE["SE"][0]), LATI["S"][1], CA, 0.14)
    vai("E")                                                # a est niente archi: ci sono le absidi
    rampa(AV, -L, -H, *BAIE["SE"])
    rampa(AV, L, H, *BAIE["NE"])
    vai("O")                                                # a ovest l'arco delle baie è doppio: dentro il primo ce n'è un altro più basso, murato
    for a, b, (zg, za) in ((-L, -H, BAIE["NO"]), (L, H, BAIE["SO"])):
        kit.wedge(CN, *sorted((a, a * Q / L)), [(0.0, zg - 0.12), (-0.3, zg - 0.12), (-0.3, zg), (0.0, zg)])
        prism(CN, [(a, zg - 0.12), (a * Q / L, zg - 0.12), (a * Q / L, quota(zg, za, Q))][::1 if a < 0 else -1], -0.3, 0.0)
    for s, t in (("NO", (-Q, quota(*BAIE["NO"], Q), -H, BAIE["NO"][1])), ("SO", (H, BAIE["SO"][1], Q, quota(*BAIE["SO"], Q)))):
        xc, zs, r = LATI["O"][0 if s == "NO" else 1]
        muro(DO if s == "NO" else CN, [t], [(xc, zs, r, GIU)], GIU, F1, 0.0, 14)
        u = (t[0], t[1] - 0.12, t[2], t[3] - 0.12)
        xi, zi, ri = xc + (0.02 if s == "SO" else -0.02), 2.20, 0.60
        muro(DO if s == "NO" else CN, [u], [(xi, zi, ri, GIU)], GIU, F2, F1, 12)
        muro(CA, [u], [], GIU, F3, F2)


# ---- pelle dei muri: conci, intonaci, rappezzi, pietrame, letti sulle foto raddrizzate --------------------------------------
def pelle_nord():
    vai("N")
    g, b, (s0, s1) = GRANDE["N"], BASSO["N"], LATI["N"]
    fuori = (g, s0, s1)
    cunei(TU, *s1, 0.24, 0.0, 3, da=0.45, a=2.7, n=9)
    cunei(TU, *g, 0.26, 0.0, 4, da=1.25, a=2.55, n=7, gioco=0.08)
    rappezzo(CA, -1.62, 1.55, 5.38, 5.64, 5, archi=(g,), corso=0.13, gioco=0.4)
    rappezzo(CA, 1.45, 2.40, 4.35, 5.55, 6, archi=fuori, corso=0.15, gioco=0.28, lati=(1, 0))
    rappezzo(TU, -2.40, -1.62, 3.95, 5.35, 7, archi=fuori, lati=(0, 1))
    rappezzo(PM, 1.62, 2.10, 2.35, 4.30, 8, archi=fuori, gioco=0.10)
    rappezzo(CA, -4.18, -2.30, 2.95, 3.62, 9, archi=fuori)
    rappezzo(CA, -2.18, -1.55, 1.90, 3.70, 10, archi=fuori, corso=0.15, gioco=0.22)
    rappezzo(PM, -4.78, -4.18, 1.95, 3.62, 11, archi=fuori, corso=0.17, gioco=0.10, lati=(0, 1))
    rappezzo(TU, -4.80, -3.92, 0.85, 1.95, 12, archi=fuori, corso=0.55, gioco=0.05, lati=(0, 1), spesso=0.014)
    rappezzo(CH, -2.20, -1.56, 1.02, 1.62, 13, archi=fuori, corso=0.6, gioco=0.04)
    rappezzo(TU, 2.42, 4.78, 3.30, 3.98, 14, archi=fuori, corso=0.34)
    rappezzo(CN, 3.96, 4.80, 0.90, 2.90, 15, archi=fuori, corso=0.5, gioco=0.12, lati=(1, 0), spesso=0.016)
    rappezzo(SC, 3.96, 4.80, -0.62, 0.90, 16, archi=fuori, corso=0.22, gioco=0.12, lati=(1, 0))
    rappezzo(CH, 1.98, 2.32, 1.55, 2.05, 17, archi=fuori, corso=0.5, gioco=0.03)
    # dentro l'arco grande: conci nuovi e lisci fra la finestra e l'arco basso, il resto a pezzi vecchi
    cunei(NU, *b, 0.26, F1, 18, giu=0.0, n=13, gioco=0.03)
    rappezzo(NU, -0.95, 0.90, 3.05, 4.05, 19, d=F1, archi=(b,), corso=0.33, gioco=0.10)
    rappezzo(PM, -1.52, -0.85, 2.85, 3.90, 20, d=F1, archi=(b,), corso=0.2)
    rappezzo(PM, 0.92, 1.60, 1.10, 2.75, 21, d=F1, archi=(b,), corso=0.2)
    rappezzo(TU, 0.55, 1.45, 4.25, 5.00, 22, d=F1, corso=0.25)
    rappezzo(CH, -1.45, -0.66, 4.20, 4.55, 23, d=F1, corso=0.35)
    rappezzo(CH, -1.42, -0.72, 1.60, 2.30, 24, d=F1, archi=(b,), corso=0.7, gioco=0.05)
    rappezzo(SC, -1.50, -0.90, 0.92, 1.50, 25, d=F1, archi=(b,), corso=0.2)
    rappezzo(PM, -1.50, -0.70, -0.60, 0.42, 26, d=F1, archi=(b,), corso=0.25)
    rappezzo(PM, 0.85, 1.62, -0.60, 0.50, 27, d=F1, archi=(b,), corso=0.2)
    # fondi dei tre archi bassi
    box(NU, b[0] - b[2] - 0.05, b[0] + b[2] + 0.05, GIU, b[1] + b[2] + 0.03, F2 - 0.05, F2 + 0.006)
    rappezzo(TU, s0[0] - 0.42, s0[0] + 0.80, 0.62, 0.95, 28, d=-0.14, corso=0.33, gioco=0.05)
    rappezzo(MU, s0[0] - 0.80, s0[0] + 0.80, -0.62, 0.05, 29, d=-0.14, corso=0.2, gioco=0.10)
    rappezzo(SC, s1[0] - 0.78, s1[0] + 0.78, -0.62, 0.55, 30, d=-0.16, corso=0.2, gioco=0.05)
    rappezzo(TU, s1[0] - 0.66, s1[0] + 0.66, 1.55, 2.75, 31, d=-0.16, corso=0.24, gioco=0.12)
    # zoccolo di pietrame che esce dal muro, con la muffa
    rnd, x = random.Random(33), -4.84
    while x < 4.80:
        w = min(rnd.uniform(0.28, 0.62), 4.84 - x)
        box(MU if x < -1.8 or rnd.random() < 0.25 else PM, x, x + w - 0.015, -1.4, rnd.uniform(-0.28, -0.12), -0.3, rnd.uniform(0.05, 0.13))
        x += w


def pelle_sud():
    vai("S")
    g, b, (s0, s1) = GRANDE["S"], BASSO["S"], LATI["S"]
    fuori = (g, s0, s1)
    rappezzo(NE, -2.12, -1.80, -0.35, 1.75, 40, archi=fuori, corso=0.13, gioco=0.20, spesso=0.014, lati=(0, 1))
    rappezzo(CN, -4.80, -3.86, 0.62, 1.52, 41, archi=fuori, corso=0.9, gioco=0.02, lati=(0, 1), spesso=0.016)
    rappezzo(PM, -4.80, -3.86, -0.62, 0.62, 42, archi=fuori, corso=0.40, gioco=0.05, lati=(0, 1), spesso=0.024)
    rappezzo(CH, -3.98, -3.76, 3.40, 3.62, 43, corso=0.22, gioco=0.0)
    cunei(CH, *s0, 0.17, 0.0, 44, gioco=0.03, n=9)
    rappezzo(PM, -1.92, -1.44, -0.62, 0.92, 45, archi=fuori, corso=0.2, gioco=0.10)
    rappezzo(CH, 1.60, 1.74, 0.10, 2.15, 46, archi=fuori, corso=0.4, gioco=0.04)
    rappezzo(PM, 1.62, 2.34, -0.62, 0.58, 47, archi=fuori, corso=0.2, gioco=0.14)
    rappezzo(CH, 3.88, 4.80, -0.62, 0.05, 48, archi=fuori, corso=0.33, gioco=0.16, lati=(1, 0))
    # dentro l'arco grande: la ghiera di tufo attorno all'arco basso, a denti sugli stipiti
    cunei(CH, *b, 0.20, F1, 50, giu=2.75, gioco=0.05)
    rappezzo(CH, 0.70, 1.25, 1.98, 2.18, 51, d=F1, archi=(b,), corso=0.2, gioco=0.0)
    rappezzo(CH, -0.42, 0.70, 3.05, 3.85, 52, d=F1, archi=(b,), corso=0.27, gioco=0.22)
    rappezzo(CH, 0.52, 0.72, 3.95, 5.05, 53, d=F1, corso=0.3, gioco=0.05)
    rappezzo(CH, 1.05, 1.26, 3.28, 3.52, 54, d=F1, corso=0.3, gioco=0.0)
    rappezzo(PM, -1.32, -0.62, -0.62, 0.05, 55, d=F1, archi=(b,), corso=0.2)
    rappezzo(PM, 0.80, 1.55, -0.62, -0.20, 56, d=F1, archi=(b,), corso=0.2)
    rappezzo(CH, s1[0] - 0.72, s1[0] + 0.72, -0.62, 0.0, 57, d=-0.14, corso=0.3, gioco=0.2)
    rnd, x = random.Random(58), -1.95                       # pietrame smosso al piede
    while x < 2.3:
        w = rnd.uniform(0.22, 0.50)
        box(PM, x, x + w - 0.02, -1.4, rnd.uniform(-0.48, -0.36), -0.3, rnd.uniform(0.04, 0.12))
        x += w


def pelle_ovest():
    vai("O")
    g, (s0, s1) = GRANDE["O"], LATI["O"]
    fuori = (g, s0, s1)
    rappezzo(PM, -4.80, -3.86, 1.95, 3.90, 60, archi=fuori, corso=0.32, gioco=0.12, lati=(0, 1), spesso=0.022)
    rappezzo(CN, -4.80, -3.88, 0.75, 1.92, 61, archi=fuori, corso=0.58, gioco=0.04, lati=(0, 1), spesso=0.014)
    rappezzo(CH, -4.80, -3.88, -0.62, 0.10, 62, archi=fuori, corso=0.72, gioco=0.02, lati=(0, 1))
    rappezzo(PM, -2.32, -1.62, -0.62, 2.60, 63, archi=fuori, corso=0.28, gioco=0.12, spesso=0.018)
    rappezzo(CA, -2.36, -1.62, 2.75, 3.60, 64, archi=fuori, corso=0.14, gioco=0.24)
    rappezzo(CA, 1.66, 2.48, 0.05, 2.30, 65, archi=fuori, corso=0.16, gioco=0.22)
    rappezzo(CA, -1.62, 1.50, 5.28, 5.60, 66, archi=(g,), corso=0.16, gioco=0.4)
    rappezzo(CA, 1.45, 2.38, 4.40, 5.35, 67, archi=fuori, corso=0.15, gioco=0.28, lati=(1, 0))
    rappezzo(TU, 1.68, 2.45, 2.45, 3.40, 68, archi=fuori, corso=0.27, gioco=0.2)
    rappezzo(CN, 3.94, 4.80, 1.52, 3.75, 69, archi=fuori, corso=0.32, gioco=0.05, lati=(1, 0), spesso=0.016)
    rappezzo(PM, 3.94, 4.80, -0.62, 1.50, 70, archi=fuori, corso=0.36, gioco=0.05, lati=(1, 0), spesso=0.024)
    rappezzo(PM, 1.68, 2.46, -0.62, 0.05, 71, archi=fuori, corso=0.2, gioco=0.05)
    p = (PORTA[0], PORTA[1], PORTA[2])
    cunei(DO, *p, 0.24, F1, 72, gioco=0.05, giu=2.2)
    rappezzo(DO, -1.60, -0.80, 0.0, 2.2, 73, d=F1, archi=(p,), corso=0.35, gioco=0.15, lati=(0, 1))
    rappezzo(DO, 1.02, 1.62, -0.6, 0.55, 74, d=F1, archi=(p,), corso=0.25, gioco=0.2, lati=(1, 0))
    rappezzo(DO, 0.70, 1.55, 3.10, 4.60, 75, d=F1, corso=0.33, gioco=0.25)
    rappezzo(DO, s0[0] - 0.76, s0[0] + 0.76, 2.85, 3.10, 76, d=F1, corso=0.25, gioco=0.05)
    # la mancanza nel cantone di nord-ovest: un blocco consumato
    box(SC, -4.62, -4.28, 2.15, 2.62, -0.05, 0.026)


# ---- tetti --------------------------------------------------------------------------------------------------------------
def cappello(pti, d0, d1, alto=0.09):
    """copertina di pietra liscia che segue la cima di un muro."""
    prism(CO, pti + [(x, z + alto) for x, z in reversed(pti)], d0, d1)


def tetti():
    for lato, (zl, zc, zr) in BRACCI.items():
        vai(lato)
        dietro = -(L - 2.0)
        prism(RS, [(-H, 3.4), (H, 3.4), (H, zr - 0.06), (0.0, zc - 0.06), (-H, zl - 0.06)], dietro - 0.4, F3 - 0.04)     # fianchi rosa del braccio
        for s, zg in ((-1, zl), (1, zr)):
            falda((0.0, zc + 0.03, dietro), (0.0, zc + 0.03, -0.20), (s * H, zg + 0.03, dietro), (s * H, zg + 0.03, -0.20), sporge=0.12)
            box(RS, *sorted((s * (H - 0.05), s * (H + 0.006))), 3.4, zg - 0.05, F3 - 0.1, -0.004)
            box(CO, *sorted((s * H, s * (H + 0.05))), zg - 0.13, zg - 0.05, dietro, -0.02)                                 # listello sotto la gronda
        for i in range(8):
            a = -0.2 + (dietro + 0.2) * i / 8
            coppo(0.0, zc + 0.06, a + (dietro + 0.2) / 8 - 0.03, 0.0, zc + 0.07, a, 0.10, 0.085)
        k = 0.055                                           # copertina del frontone: due spioventi sottili appena fuori dal muro
        for (xa, za), (xb, zb) in (((-H - k, zl - 0.02), (0.0, zc)), ((0.0, zc), (H + k, zr - 0.02))):
            cappello([(xa, za - 0.02), (xb, zb - 0.02)], -0.24, k)
    # baie d'angolo: una falda sola che scende verso nord o verso sud, col bordo di pietra a ovest e a est
    for nome, lato, x0, x1 in (("NO", "N", H, L), ("NE", "N", -L, -H), ("SO", "S", -L, -H), ("SE", "S", H, L)):
        vai(lato)
        zg, za = BAIE[nome]
        s = 1 if x1 == L else -1                            # il fianco libero (ovest o est)
        lib = s * L
        interno = s * H
        falda((x0 + (0.18 if s < 0 else 0), za + 0.02, -(L - H)), (x1 - (0.18 if s > 0 else 0), za + 0.02, -(L - H)), (x0 + (0.18 if s < 0 else 0), zg + 0.03, 0.0), (x1 - (0.18 if s > 0 else 0), zg + 0.03, 0.0), sporge=0.12)
        box(CO, min(interno, lib + s * 0.05), max(interno, lib + s * 0.05), zg - 0.10, zg - 0.01, -0.1, 0.05)
        v = [(d, z) for d, z in ((0.055, zg - 0.02), (-(L - H), za - 0.02), (-(L - H), za + 0.08), (0.055, zg + 0.08))]
        kit.wedge(CO, min(lib - s * 0.22, lib + s * 0.05), max(lib - s * 0.22, lib + s * 0.05), v)


def tamburo():
    kit.set_origin(0.0, 0.0)
    m = 2.05                                                # dado quadrato sotto il tamburo: ne spuntano i quattro angoli, col loro tettuccio
    for lato in ("N", "S"):
        vai(lato)
        box(RS, -m, m, 5.0, 6.10, -L, -L + m)
        for s in (-1, 1):
            falda((s * m, 6.33, -L + 0.9), (s * (m - 1.1), 6.33, -L + 0.9), (s * m, 6.20, -L + m), (s * (m - 1.1), 6.20, -L + m), sporge=0.08, sotto=0.08)
            kit.wedge(CO, min(s * m, s * (m + 0.05)), max(s * m, s * (m + 0.05)), [(-L + m + 0.03, 6.10), (-L + 0.9, 6.23), (-L + 0.9, 6.33), (-L + m + 0.03, 6.20)])
    kit.set_origin(0.0, 0.0)
    r, zt, n = 2.07, 7.62, 56
    W = {0, 55, 13, 14, 27, 28, 41, 42}                                     # quattro finestrelle sugli assi, metà nascoste dai colmi
    zb, zf = 6.24, 7.16
    q = lambda a, z, ra: kit.P(ra * math.cos(a), z, ra * math.sin(a))
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for z0, z1 in (((5.6, zb), (zf, zt)) if i in W else ((5.6, zt),)):
            kit.add(RS, [q(a, z, ra) for z in (z0, z1) for a, ra in ((a0, r - 0.3), (a0, r), (a1, r), (a1, r - 0.3))],
                    [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        if i in W:
            kit.add(BU, [q(a, z, ra) for z in (zb, zf) for a, ra in ((a0, r - 0.34), (a0, r - 0.22), (a1, r - 0.22), (a1, r - 0.34))],
                    [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
            for z in (6.42, 6.61, 6.80, 6.99):
                kit.add(FE, [q(a, z + e, ra) for e in (-0.012, 0.012) for a, ra in ((a0, r - 0.215), (a0, r - 0.195), (a1, r - 0.195), (a1, r - 0.215))],
                        [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    lathe(RS, 0, 0, zt - 0.10, [(0.0, 2.02), (0.0, 2.09), (0.10, 2.13), (0.12, 2.02)], seg=48)
    zc = zt + 0.86                                          # cono basso di coppi, sbiancati dal sole
    lathe(TB, 0, 0, zt, [(0.0, 2.12), (0.04, 2.165), (0.10, 1.98)], seg=40)
    lathe(TC, 0, 0, zt + 0.02, [(0.0, 2.10), (0.03, 2.10), (0.84, 0.03)], seg=24)
    for i in range(56):
        a = 2 * math.pi * (i + 0.5) / 56
        coppo(0.42 * math.cos(a), zc - 0.13, 0.42 * math.sin(a), 2.20 * math.cos(a), zt + 0.045, 2.20 * math.sin(a), 0.092, 0.024, mat=TC)
    lathe(TC, 0, 0, zc - 0.20, [(0.0, 0.52), (0.08, 0.50), (0.22, 0.24), (0.30, 0.10)], seg=12)
    lathe(RS, 0, 0, zc, [(0.0, 0.17), (0.22, 0.13), (0.27, 0.18), (0.36, 0.18), (0.46, 0.13), (0.60, 0.03)], seg=8)


# ---- absidi -------------------------------------------------------------------------------------------------------------
def spicchio(mat, x, d, a0, a1, r0, r1, za, zb, zc=None, ze=None):
    """pezzo di muro tondo fra due angoli (0 = verso chi guarda); la cima (zb a sinistra, ze a destra) e la base (za, zc) possono essere storte."""
    zc, ze = za if zc is None else zc, zb if ze is None else ze
    p = lambda a, r, z: kit.P(x + r * math.sin(a), z, d + r * math.cos(a))
    kit.add(mat, [p(a0, r0, za), p(a0, r1, za), p(a1, r1, zc), p(a1, r0, zc), p(a0, r0, zb), p(a0, r1, zb), p(a1, r1, ze), p(a1, r0, ze)],
            [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def abside(x, d, r, zt, vani, tacche, seme, piatti, base):
    """muro tondo: vani = [(angolo, mezza larghezza, base, imposta, incasso, materiale del fondo)] in gradi e metri."""
    lim, giri = 96, set(range(-96, 97, tacche))
    for a, w, *_ in vani:
        m = math.degrees(w / r)
        giri = {g for g in giri if abs(g - a) > m + 1.0} | {a - m * math.cos(math.pi * i / 8) for i in range(9)}
    giri = sorted(giri)
    rad = math.radians
    for a0, a1 in zip(giri, giri[1:]):
        v = next((q for q in vani if abs((a0 + a1) / 2 - q[0]) * rad(1) * r < q[1]), None)
        if not v:
            spicchio(AV, x, d, rad(a0), rad(a1), r - 0.5, r, GIU, zt)
            continue
        a, w, zb, zs, inc, fondo = v
        h = [zs + math.sqrt(max(0.0, w * w - ((g - a) * rad(1) * r) ** 2)) for g in (a0, a1)]
        spicchio(AV, x, d, rad(a0), rad(a1), r - 0.5, r, GIU, zb)
        spicchio(AV, x, d, rad(a0), rad(a1), r - 0.5, r, h[0], zt, h[1], zt)
        spicchio(fondo, x, d, rad(a0), rad(a1), r - inc - 0.2, r - inc, zb - 0.05, max(h) + 0.05)
    rnd = random.Random(seme)                               # l'intonaco finisce prima di terra: sotto si vedono i conci
    for i in range(-94, 94, 12):
        spicchio(PM, x, d, rad(i), rad(i + 12), r - 0.1, r + 0.016, GIU, base + rnd.uniform(-0.14, 0.14))
        for z0, z1 in ((0.25, 0.55), (0.55, 0.85)):
            if rnd.random() < (0.4 if z0 < 0.5 else 0.0) and base > 0:
                spicchio(PM, x, d, rad(i), rad(i + 12), r - 0.1, r + 0.010, z0, z1)
    # tetto a lastre: cornice tonda che sporge, poi gradini sempre più stretti contro il muro
    lathe(CO, x, d, zt - 0.02, [(0.0, r + 0.02), (0.03, r + 0.11), (0.08, r + 0.17), (0.14, r + 0.17), (0.17, r + 0.10)], seg=32)
    n = piatti
    for i in range(n):
        q, giu = (r + 0.05) * (1 - 0.84 * i / n), (r + 0.05) * 0.84 / n
        z = zt + 0.13 + 0.135 * i
        lathe(LA if i % 2 else CO, x, d, z, [(-0.02, q - 0.11), (0.055, q - 0.11), (0.06, q), (0.120, q - 0.012), (0.15, q - giu)], seg=30 - 3 * i)


def absidi():
    vai("E")
    d, r = 4.24 - L, 1.57
    g = lambda w: w
    vani = [(-36.0, 0.235, 1.25, 2.72, 0.16, AV), (36.0, 0.235, 1.25, 2.72, 0.16, AV), (0.0, 0.36, 1.25, 2.50, 0.20, AV)]
    abside(0.0, d, r, 4.00, vani, 8, 80, 6, 0.15)
    rad = math.radians
    for s in (-1, 1):                                       # le due finestre strette ai lati, con la mostra di pietre rotte
        prima = scultura.volto((r - 0.16) * math.sin(rad(s * 36)), d + (r - 0.16) * math.cos(rad(s * 36)), rad(s * 36))
        muro(BU, [(-0.13, 2.68, 0.13, 2.68)], [], 1.27, -0.02, 0.015)
        kit.half_disc(BU, 0.0, 2.68, 0.13, -0.02, 0.015, 10)
        grata(0.0, 2.68, 0.13, 1.27, 0.03, 3, 9)
        kit.frame[:] = prima
        prima = scultura.volto(r * math.sin(rad(s * 36)), d + r * math.cos(rad(s * 36)), rad(s * 36))
        cunei(PM, 0.0, 2.72, 0.235, 0.085, -0.005, 90 + s, gioco=0.02, giu=1.45, n=9)
        kit.frame[:] = prima
    prima = scultura.volto(0.0, d + r - 0.20, 0.0)           # in mezzo la nicchia rotta: pilastrino, feritoia e il dischetto che prende il sole all'alba
    box(TU, -0.16, 0.16, 1.24, 2.28, -0.03, 0.10)
    box(BU, -0.055, 0.055, 1.62, 1.98, 0.09, 0.104)
    kit.disc(BU, 0.0, 2.52, 0.075, -0.02, 0.012, 12)
    scultura.arco(PM, 0.0, 2.52, 0.125, 0.125, 0.05, -0.02, 0.03, 16, 2 * math.pi)
    kit.frame[:] = prima
    prima = scultura.volto(0.0, d + r, 0.0)
    cunei(PM, 0.0, 2.50, 0.36, 0.06, -0.012, 95, gioco=0.02, giu=1.2, n=9)
    kit.frame[:] = prima
    box(PM, -1.16, 1.16, 1.17, 1.25, d, d + 1.25)            # davanzale unico, sbrecciato
    for s in (-1, 1):
        xc, rl = s * 3.08, 1.12
        abside(xc, 4.10 - L, rl, 2.83, [(-s * 8.0, 0.21, 1.30, 1.97, 0.10, BU)], 8, 82 + s, 5, GIU if s < 0 else 0.45)
        prima = scultura.volto(xc + rl * math.sin(rad(-s * 8)), 4.10 - L + rl * math.cos(rad(-s * 8)), rad(-s * 8))
        grata(0.0, 1.97, 0.205, 1.30, -0.086, 5, 6)
        kit.frame[:] = prima
    vai("E")
    rappezzo(TU, -4.80, -4.06, -0.62, 0.05, 86, corso=0.34, gioco=0.05, lati=(0, 1))
    rappezzo(PM, 4.02, 4.80, -0.62, 1.10, 87, corso=0.28, gioco=0.12, lati=(1, 0))
    rappezzo(AV, -4.10, -2.60, 4.02, 4.10, 88, corso=0.1, gioco=0.0)


# ---- campaniletto, porta, gradini, cartello --------------------------------------------------------------------------------
def campanile():
    """vela sul frontone sud, poco a destra del colmo."""
    vai("S")
    x0, x1, d0, d1 = 0.25, 1.42, -0.62, -0.20
    xm, zg, zt = 0.835, 6.95, 7.33
    muro(CA, [(x0, zg, xm, zt), (xm, zt, x1, zg)], [(0.845, 6.82, 0.19, 5.98)], 5.2, d0, d1, 10)
    for s, xa in ((-1, x0), (1, x1)):
        kit.prism(CO, [(xa + s * 0.05, zg - 0.03), (xm, zt), (xm, zt + 0.06), (xa + s * 0.05, zg + 0.03)][::s], d0 - 0.02, d1 + 0.02)
        for d in (d0 + 0.07, (d0 + d1) / 2, d1 - 0.07):
            coppo(xa - s * 0.16, zg + 0.10, d, xa + s * 0.09, zg + 0.0, d, 0.06, 0.05)
    box(LG, 0.655, 1.035, 6.62, 6.71, -0.47, -0.35)
    lathe(BR, 0.845, -0.41, 6.30, [(0.0, 0.135), (0.03, 0.125), (0.12, 0.092), (0.24, 0.080), (0.29, 0.045), (0.33, 0.02)], seg=12)
    tube(FE, (0.845, 6.36, -0.41), (0.845, 6.24, -0.41), 0.018, 0.028, seg=6)
    tube(FE, (0.845, 6.24, -0.41), (0.845, 6.0, -0.40), 0.007, seg=4)


def porta():
    vai("O")
    xc, zs, r = PORTA
    d = F1 - 0.12
    box(BU, xc - r - 0.05, xc + r + 0.05, 0.0, zs + r + 0.05, F3 - 0.05, d - 0.05)
    box(LG, xc - r, xc + r, 0.0, 0.10, d - 0.06, d)
    box(LG, xc - r, xc + r, zs - 0.06, zs + 0.06, d - 0.06, d + 0.03)
    arco(LG, xc, zs, r, r, 0.07, d - 0.06, d + 0.02, 14)
    for s in (-1, 1):                                       # due battenti: sotto a specchi, sopra a griglia
        a, b = sorted((xc + s * 0.012, xc + s * (r - 0.005)))
        box(LG, a, a + 0.09, 0.1, zs - 0.06, d - 0.05, d + 0.012)
        box(LG, b - 0.09, b, 0.1, zs - 0.06, d - 0.05, d + 0.012)
        for z0, z1 in ((0.10, 0.22), (1.18, 1.32), (zs - 0.16, zs - 0.06)):
            box(LG, a + 0.09, b - 0.09, z0, z1, d - 0.05, d + 0.012)
        box(LG, a + 0.09, b - 0.09, 0.22, 1.18, d - 0.05, d - 0.012)
        box(LG, a + 0.17, b - 0.17, 0.32, 1.08, d - 0.02, d + 0.004)
        for i in range(1, 6):
            x = a + 0.09 + (b - a - 0.18) * i / 6
            box(LG, x - 0.012, x + 0.012, 1.32, zs - 0.16, d - 0.035, d - 0.005)
        for i in range(1, 8):
            z = 1.32 + (zs - 0.16 - 1.32) * i / 8
            box(LG, a + 0.09, b - 0.09, z - 0.012, z + 0.012, d - 0.03, d + 0.0)
    for i in range(1, 6):                                   # raggi della lunetta
        t = math.pi * i / 6
        tube(FE, (xc + 0.10 * math.cos(t), zs + 0.06 + 0.10 * math.sin(t), d - 0.02), (xc + (r - 0.06) * math.cos(t), zs + (r - 0.06) * math.sin(t), d - 0.02), 0.012, seg=4)
    arco(FE, xc, zs + 0.06, 0.40, 0.40, 0.025, d - 0.03, d - 0.01, 12)


def gradini(sol):
    vai("O")
    sol(True)
    box(GR, PORTA[0] - PORTA[2], PORTA[0] + PORTA[2], -0.25, 0.0, F1 - 0.12, 0.02)
    for x0, x1, z, d in ((-1.00, 1.10, 0.0, 0.32), (-1.20, 1.35, -0.20, 0.66), (-1.40, 1.65, -0.40, 1.00)):
        box(GR, x0, x1, z - 0.20 if z > -0.4 else -1.0, z, F1 - 0.05, d)
    sol(False)


def cartello():
    """il leggio con la storia della chiesa, vicino al cantone di nord-ovest."""
    vai("O")
    x, d = -4.05, 0.62
    lathe(LG, x, d, -0.62, [(0.0, 0.14), (0.04, 0.13), (0.10, 0.05), (0.75, 0.035), (0.80, 0.05), (0.84, 0.03)], seg=8)
    prima = scultura.volto(x, d, -0.45)
    box(LG, -0.31, 0.31, 0.22, 1.30, -0.03, 0.03)
    box(FO, -0.265, 0.265, 0.28, 1.25, 0.02, 0.036)
    for i in range(2):
        for j in range(2):
            box(TU, -0.22 + 0.235 * i, -0.02 + 0.235 * i, 0.62 + 0.27 * j, 0.80 + 0.27 * j, 0.03, 0.040)
    box(CO, -0.22, 0.215, 0.36, 0.52, 0.03, 0.040)
    kit.frame[:] = prima


def masse(sol):
    """collisioni: solo i volumi grossi."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    vai("O")
    box(CN, -L, L, GIU, 3.9, -2 * L, -0.10)
    for lato, (zl, zc, zr) in BRACCI.items():
        vai(lato)
        prism(CN, [(-H, 3.8), (H, 3.8), (H, zr), (0.0, zc), (-H, zl)], -L, 0.0)
        if lato in GRANDE:
            for s in (-1, 1):
                box(CN, *sorted((s * 1.63, s * H)), GIU, 4.2, -0.3, 0.0)
        for s in (-1, 1):
            box(CN, *sorted((s * 3.95, s * L)), GIU, 3.8, -0.3, 0.0)
    kit.set_origin(0.0, 0.0)
    lathe(RS, 0, 0, 5.4, [(0.0, 2.1), (2.3, 2.1), (3.1, 0.1)], seg=12)
    vai("E")
    lathe(AV, 0.0, 4.24 - L, GIU, [(0.0, 1.60), (4.15 - GIU, 1.70), (4.9 - GIU, 0.2)], seg=14)
    for s in (-1, 1):
        lathe(AV, s * 3.08, 4.10 - L, GIU, [(0.0, 1.14), (2.95 - GIU, 1.2), (3.45 - GIU, 0.2)], seg=12)
    vai("S")
    box(CA, 0.25, 1.42, 5.2, 7.2, -0.62, -0.2)
    vai("O")
    box(FE, -4.35, -3.75, -0.7, 1.3, 0.50, 0.74)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    muri()
    pelle_nord()
    pelle_sud()
    pelle_ovest()
    tetti()
    tamburo()
    absidi()
    campanile()
    porta()
    gradini(sol)
    cartello()
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.40, ",".join((CN, DO, CA, AV, RS, LA, GR, BU, LG, FO))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.0012: ("rumore", 128, v, p)
    img = scultura.pietre_texture("otranto_san_pietro_", 906, {
        CN: ("conci", 256, 9, 5, 0.075, 0.84, 0.090), DO: ("conci", 256, 9, 5, 0.075, 0.84, 0.090), TU: ("conci", 128, 5, 3, 0.080, 0.82, 0.09), NU: ("conci", 128, 8, 4, 0.030, 0.90, 0.04),
        PM: ("conci", 128, 8, 3, 0.115, 0.76, 0.12), SC: ("conci", 128, 8, 3, 0.130, 0.72, 0.14), CH: ("conci", 128, 6, 3, 0.05, 0.86, 0.06), CA: r(0.045, 0.002), AV: r(0.055, 0.002), RS: r(0.045, 0.002), MU: r(0.13, 0.02), NE: r(0.16, 0.02), CO: r(0.06, 0.003),
        TE: r(0.13, 0.008), TB: r(0.12, 0.0), TC: r(0.16, 0.015), LA: r(0.11, 0.008), LG: ("colature", 128, 0.14, (0.33, 0.20, 0.13)), FE: r(0.05, 0.0), BR: ("colature", 128, 0.25, (0.43, 0.50, 0.44)), BU: r(0.05, 0.0),
        GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.10), FO: r(0.03, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
