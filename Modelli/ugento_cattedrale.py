"""
Cattedrale di Santa Maria Assunta, Ugento (chiesa aperta nel 1745, campanile 1843, facciata e pronao 1855): tempio neoclassico in carparo con
quattro colonne bianche, due frontoni uno dietro l'altro, campanile sul retro e un muro alto trenta metri sulla strada di sotto.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/ugento_cattedrale.blend --python Modelli/ugento_cattedrale.py [-- bozza]
    blender -b Modelli/ugento_cattedrale.blend --python Tools/blender_landmark.py -- esporta

Misure: rilievo pubblicato dall'impresa del restauro (pianta, coperture, tre prospetti, sezione), controllato su sei foto; fonti e stime in
Tools/sorgenti/ugento_cattedrale/. Unità: metri; x dall'asse (destra di chi guarda la facciata), y = quanto si va indietro dal muro della facciata,
z dalla piazza.
Dietro il terreno scende: i muri arrivano a -SOTTO e il gioco spiana solo sotto la pianta (livello "cattedrale" in Tools/sorgenti/terrapieni.json).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import arc_pts, ball, box, disc, lathe, prism, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, chiocciola, corsa, lastra, nastro, posa, su_faccia, volto  # noqa: E402

ID = "ugento_cattedrale"
SOTTO = 8.0                                                # quanto scendono i muri: dietro il terreno del gioco è 5 m più basso (il vero anche 10)
DENTRO = 8.0                                               # il punto del luogo sta tanto così dietro la facciata, dentro il palazzo
M, CO, OM, WH, SO, MF, MT, IN, TT, GR = ("ugc_" + n for n in ("carparo", "cornice", "ombra", "colonna", "soffitto", "fianco", "campanile", "intonaco", "terrazza", "gradini"))
BR, BO, LG, FE, VE, LE, RA, ST, BU, LU, AR = ("ugc_" + n for n in ("bronzo", "borchie", "legno", "ferro", "vetro", "lettere", "rame", "stemma", "buio", "lampione", "arconi"))
kit.COLORS.update({
    M: (0.80, 0.59, 0.39), CO: (0.85, 0.74, 0.58), OM: (0.64, 0.51, 0.36), WH: (0.86, 0.84, 0.80), SO: (0.87, 0.82, 0.73), MF: (0.76, 0.63, 0.45), MT: (0.70, 0.62, 0.49),
    IN: (0.86, 0.83, 0.76), TT: (0.70, 0.66, 0.57), GR: (0.75, 0.71, 0.64), BR: (0.45, 0.45, 0.38), BO: (0.19, 0.21, 0.20), LG: (0.33, 0.17, 0.09), FE: (0.13, 0.14, 0.14),
    VE: (0.30, 0.35, 0.37), LE: (0.40, 0.31, 0.21), RA: (0.52, 0.31, 0.20), ST: (0.84, 0.72, 0.54), BU: (0.07, 0.06, 0.06), LU: (0.90, 0.86, 0.72), AR: (0.74, 0.55, 0.37)})
kit.TILE.update({M: 4.0, CO: 2.4, OM: 1.5, WH: 2.0, SO: 3.0, MF: 4.0, MT: 4.0, IN: 4.0, TT: 4.0, GR: 2.4, BR: 1.2, BO: 1.0, LG: 1.5, FE: 1.0, VE: 1.5, LE: 1.0, RA: 1.0, ST: 1.5,
                 BU: 1.0, LU: 1.0, AR: 4.0})
kit.FLAT_SHEETS = kit.FLAT_SHEETS + (LE,)

# pianta
F, SP = 8.53, 1.75                                         # facciata: mezza larghezza e spessore
ND, NS, NF = 7.50, -7.40, 27.0                             # navata: filo destro, sinistro, fine
TD, TS, TF = 13.80, -13.90, 41.1                           # transetto
CD, CS, CF = 7.10, -6.94, 50.1                             # coro
LD, LM = 17.0, 39.9                                        # corpi bassi a destra: filo e cambio d'altezza
ZT = 19.60                                                 # terrazze
# ordine del pronao
PX, PY, COL = 5.13, 3.63, ((-4.67, 3.18), (-1.96, 3.18), (1.96, 3.18), (4.67, 3.18))
ZP, ZC, ZE = 0.57, 9.47, 11.36                             # pavimento, sotto l'architrave, cima della trabeazione


# ---- attrezzi -----------------------------------------------------------------------------------------------------------
def solo_urto(f):
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def lato(nome, filo):
    """porta il lavoro sul filo di un muro, d verso fuori: "fronte" x = x, "destra" x = y, "sinistra" x = -y, "dietro" x = -x. Rende il piano di prima."""
    return {"fronte": lambda: volto(0, -filo, 0), "destra": lambda: volto(filo, 0, math.pi / 2), "sinistra": lambda: volto(filo, 0, -math.pi / 2),
            "dietro": lambda: volto(0, -filo, math.pi)}[nome]()


def torna(prima):
    kit.frame[:] = prima


def muro(mat, x0, x1, z0, z1, vani=(), sp=0.45):
    """muro col filo a d = 0 e i vani veri [(centro, mezza luce, z sotto, imposta, arco?)]."""
    x = x0
    for c, r, a, b, ad in sorted(vani):
        if c - r > x:
            box(mat, x, c - r, z0, z1, -sp, 0.0)
        if a > z0:
            box(mat, c - r, c + r, z0, a, -sp, 0.0)
        if ad:
            arco_muro(mat, c, b, r, c - r, c + r, z1, -sp, 0.0, n=12)
        else:
            box(mat, c - r, c + r, b, z1, -sp, 0.0)
        x = c + r
    if x1 > x:
        box(mat, x, x1, z0, z1, -sp, 0.0)


def sagoma_arco(c, r, a, b, n=12):
    return [(c - r, a), (c + r, a)] + arc_pts(c, b, r, r, 0, math.pi, n)


def strombo(mat, c, r0, a0, r1, a1, b, d1, n=12):
    """sguancio di una finestra ad arco: dal filo del muro (r0) si stringe fino alla grata (r1)."""
    p, q = sagoma_arco(c, r0, a0, b, n), sagoma_arco(c, r1, a1, b, n)
    k = len(p)
    v = [kit.P(x, z, 0.0) for x, z in p] + [kit.P(x, z, d1) for x, z in q] + [kit.P(x, z, d1 - 0.02) for x, z in p]
    f = []
    for i in range(k):
        j = (i + 1) % k
        f += [[i, j, k + j, k + i], [k + i, k + j, 2 * k + j, 2 * k + i], [2 * k + i, 2 * k + j, j, i]]
    kit.add(mat, v, f)


def grata(mat, c, r, a, b, d, passo, w=0.045, z1=None):
    """vetro scuro e grata chiara a quadri, tagliata sull'arco."""
    prism(VE, sagoma_arco(c, r, a, b), d - 0.10, d - 0.04) if b > a + 0.01 else kit.half_disc(VE, c, b, r, d - 0.10, d - 0.04, seg=16)
    cima = lambda x: b + math.sqrt(max(0.0, r * r - x * x))
    n = round(2 * r / passo)
    for i in range(1, n):
        x = -r + 2 * r * i / n
        box(mat, c + x - w / 2, c + x + w / 2, a, cima(x), d - 0.05, d)
    m = round((b + r - a) / passo)
    for j in range(1, m):
        z = a + (b + r - a) * j / m
        h = r if z <= b else math.sqrt(max(0.0, r * r - (z - b) ** 2))
        if h > 0.1:
            box(mat, c - h, c + h, z - w / 2, z + w / 2, d - 0.045, d - 0.005)


def finestrone(c, r=1.32, zc=16.83, za=13.94, r1=1.06):
    strombo(CO, c, r, za, r1, za + 0.22, zc, -0.40)
    grata(IN, c, r1, za + 0.22, zc, -0.38, 0.27)
    box(IN, c - r1, c + r1, zc - 0.07, zc + 0.05, -0.40, -0.35)


def finestrina(c, z0, z1, w, cornice=0.10, mat=CO, fondo=VE, ante=True):
    box(fondo, c - w, c + w, z0, z1, 0.0, 0.02)
    for a, b, p, q in ((c - w - cornice, c - w, z0, z1), (c + w, c + w + cornice, z0, z1), (c - w - cornice, c + w + cornice, z1, z1 + cornice), (c - w - cornice - 0.05, c + w + cornice + 0.05, z0 - 0.12, z0)):
        box(mat, a, b, p, q, 0.0, 0.07)
    if ante:
        for x in (-w + 0.03, 0.0, w - 0.03):
            box(LG, c + x - 0.03, c + x + 0.03, z0, z1, 0.0, 0.05)
        for z in (z0 + 0.03, z1 - 0.03):
            box(LG, c - w, c + w, z - 0.03, z + 0.03, 0.0, 0.045)


def inferriata(c, z0, z1, w):
    finestrina(c, z0, z1, w, ante=False)
    for i in range(1, 5):
        x = -w + 2 * w * i / 5
        box(FE, c + x - 0.015, c + x + 0.015, z0, z1, 0.03, 0.06)
    for i in range(1, 5):
        z = z0 + (z1 - z0) * i / 5
        box(FE, c - w, c + w, z - 0.015, z + 0.015, 0.035, 0.065)


def pluviale(x, z0, z1, d=0.0, mat=RA):
    tube(mat, (x, z0, d + 0.09), (x, z1, d + 0.09), 0.055, seg=6)
    lathe(mat, x, d + 0.13, 0.0, [(z1, 0.06), (z1 + 0.22, 0.17), (z1 + 0.32, 0.17)], seg=8)
    z = z0 + 0.8
    while z < z1:
        box(FE, x - 0.075, x + 0.075, z, z + 0.04, d, d + 0.15)
        z += 2.6


def falda(mat, xh, zh, za, t0, t1, d0, d1):
    """una fascia dei due spioventi di un frontone: fra t0 e t1 sotto la linea di colmo, tagliata sul piano della cornice."""
    k = (za - zh) / xh
    for s in (-1, 1):
        q = [(0.0, za - t1), (s * (za - t1 - zh) / k, zh), (s * (za - t0 - zh) / k, zh), (0.0, za - t0)]
        prism(mat, q if s < 0 else q[::-1], d0, d1)


def lungo(pl, o, passo, f, salta=0.5):
    """ripete f(x) lungo la pianta pl scostata di o, nel piano di ogni faccia."""
    q = scultura.scosta(pl, o)
    for a, b in zip(q, q[1:]):
        lung = math.dist(a, b)
        if lung < salta:
            continue
        n = max(1, round(lung / passo))
        h, prima = su_faccia(a, b)
        for i in range(n):
            f(-h + 2 * h * (i + 0.5) / n)
        torna(prima)


# ---- pronao -------------------------------------------------------------------------------------------------------------
def capitello(D, x, d, mezza=False):
    """ionico coi ricci sugli spigoli: collarino, ovoli, festoncini, quattro volute in diagonale e un fiore per faccia."""
    if not mezza:
        lathe(CO, x, d, 0.0, [(8.86, 0.40), (8.90, 0.45), (8.95, 0.45), (8.98, 0.41), (9.06, 0.43), (9.18, 0.50), (9.26, 0.51), (9.30, 0.44)], seg=24)
    else:
        box(CO, x - 0.47, x + 0.47, 8.88, 8.97, -0.1, d + 0.05)
        box(CO, x - 0.44, x + 0.44, 8.97, 9.30, -0.1, d + 0.06)
    for i in range(18 if not mezza else 6):
        if mezza:
            ball(CO, x - 0.33 + 0.132 * i, 9.13, d + 0.08, 0.062, seg=6)
        else:
            a = 2 * math.pi * i / 18
            ball(CO, x + 0.475 * math.cos(a), 9.13, d + 0.475 * math.sin(a), 0.068, seg=6)
    # abaco a lati incavati
    e, m, p = 0.62, 0.47, []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        p += [(e * math.sqrt(2) * c * 0.99 + 0.07 * s, e * math.sqrt(2) * s * 0.99 - 0.07 * c), (e * math.sqrt(2) * c * 0.99 - 0.07 * s, e * math.sqrt(2) * s * 0.99 + 0.07 * c)]
        for t in (0.25, 0.5, 0.75):
            b = a + math.pi / 2 * t
            r = m / max(abs(math.cos(b)), abs(math.sin(b))) if t != 0.5 else m
            p.append((r * 1.03 * math.cos(b), r * 1.03 * math.sin(b)))
    if mezza:
        p = [(u, max(v, -0.05)) for u, v in p]
        d0 = d - 0.36
    else:
        d0 = d
    for o, z0, z1 in ((0.95, 9.33, 9.40), (1.0, 9.40, ZC + 0.01)):
        lastra(CO, [(x + u * o, d0 + v * o) for u, v in p], z0, z1)
    for k in range(4):
        az = math.pi / 4 + k * math.pi / 2
        if mezza and math.cos(az) < 0:
            continue
        for g in (1, -1):                                  # il riccio si vede uguale dalle due facce
            prima = volto(x, d0, az + g * math.pi / 2)
            q = -g                                         # da che parte sta "fuori"
            if g > 0:
                prism(CO, [(q * 0.30, 9.20), (q * 0.52, 9.10), (q * 0.86, 9.30), (q * 0.86, 9.36), (q * 0.30, 9.36)][::1 if q > 0 else -1], -0.10, 0.10)
                disc(CO, q * 0.70, 9.08, 0.19, -0.13, 0.13, seg=16)
            chiocciola(CO, q * 0.70, 9.08, 0.205, 0.10, 0.17, g, 1.7, 0.30)
            ball(CO, q * 0.70, 9.08, 0.14, 0.05, seg=6)
            torna(prima)
        prima = volto(x, d0, az - math.pi / 4)              # fiore in mezzo alla faccia
        if not mezza or k == 0:
            posa(CO, D["fiore"], 0.0, 9.37, 0.50, 0.30)
            for s in (-1, 1):
                for i in range(4):
                    ball(CO, s * (0.13 + 0.085 * i), 9.29 - 0.018 * i, 0.47 + 0.03 * i, 0.045 - 0.004 * i, seg=5)
        torna(prima)


def base_attica(x, d, r=0.49):
    box(CO, x - 0.71, x + 0.71, ZP, 0.86, d - 0.71, d + 0.71)
    lathe(CO, x, d, 0.0, [(0.86, r + 0.13), (0.90, r + 0.19), (0.97, r + 0.205), (1.03, r + 0.18), (1.06, r + 0.10), (1.08, r + 0.07), (1.13, r + 0.06), (1.16, r + 0.09),
                          (1.20, r + 0.115), (1.25, r + 0.09), (1.28, r + 0.03), (1.31, r)], seg=28)


def colonne(D):
    for x, d in COL:
        base_attica(x, d)
        p = []
        for i in range(9):                                  # fusto con l'entasi
            t = i / 8
            p.append((1.29 + (8.90 - 1.29) * t, 0.49 - 0.085 * max(0.0, t - 0.25) ** 1.5 / 0.75 ** 1.5))
        lathe(WH, x, d, 0.0, p, seg=28)
        capitello(D, x, d)
    for x in (-4.67, 4.67):                                 # lesene sul muro
        box(M, x - 0.42, x + 0.42, 1.28, 8.90, -0.1, 0.22)
        box(CO, x - 0.58, x + 0.58, ZP, 0.86, -0.1, 0.38)
        for a, b, o in ((0.86, 1.03, 0.13), (1.03, 1.13, 0.05), (1.13, 1.27, 0.09)):
            box(CO, x - 0.42 - o, x + 0.42 + o, a, b, -0.1, 0.22 + o)
        capitello(D, x, 0.22, True)


def scritta(testo, x0, x1, z, alto, d):
    preso, P, add = [], kit.P, kit.add
    kit.P, kit.add = (lambda x, zz, dd: (x, zz, dd)), (lambda m, v, f: preso.append((v, f)))
    kit.inscription(testo, x0, x1, 0.0, 99.0, d, LE, 2)
    kit.P, kit.add = P, add
    (v, f), = preso
    h = max(p[1] for p in v) - min(p[1] for p in v)
    kit.add(LE, [kit.P(x, z + zz * alto / h, dd) for x, zz, dd in v], f)


def trabeazione():
    pl = [(-F, -SP), (-F, 0.0), (-PX, 0.0), (-PX, PY), (PX, PY), (PX, 0.0), (F, 0.0), (F, -SP)]
    corsa(CO, pl, [(0.0, ZC), (0.0, 9.68), (0.035, 9.69), (0.035, 9.90), (0.07, 9.92), (0.12, 10.02), (0.12, 10.08), (0.0, 10.09)], -0.85)
    corsa(M, pl[:4], [(0.0, 10.08), (0.0, 10.45)], -0.5)
    corsa(M, pl[4:], [(0.0, 10.08), (0.0, 10.45)], -0.5)
    box(M, -PX, PX, 10.08, 10.45, PY - 0.5, PY)
    corsa(CO, pl, [(0.0, 10.44), (0.05, 10.50), (0.07, 10.58), (0.16, 10.70), (0.22, 10.75), (0.22, 10.80)], -0.5)
    corsa(OM, pl, [(0.22, 10.79), (0.22, 11.05)], -0.5)
    corsa(OM, pl, [(0.20, 11.025), (0.66, 11.025), (0.66, 11.065)], -0.5)                     # fondo in ombra fra le mensoline
    corsa(CO, pl, [(0.24, 11.06), (0.70, 11.06), (0.70, 11.19), (0.74, 11.21), (0.86, 11.32), (0.86, ZE)], -0.6)

    def mensola(x):
        wedge(CO, x - 0.10, x + 0.10, [(-0.02, 10.80), (0.10, 10.77), (0.22, 10.79), (0.30, 10.86), (0.40, 10.89), (0.46, 10.95), (0.46, 11.06), (-0.02, 11.06)])
    lungo(pl, 0.22, 0.43, mensola)
    scritta("TEMPLI HVIVS TVRRIS A.D. MDCCCXLIII FRONS PRONAVMQ. A.D. MDCCCLV CONSTRVEBANTVR", -4.75, 2.05, 10.27, 0.17, PY + 0.004)
    scritta("FRANCISCO BRVNI EPO", 2.75, 4.75, 10.27, 0.17, PY + 0.004)
    # soffitto del pronao
    box(SO, -PX + 0.8, PX - 0.8, 9.86, 9.95, -0.1, PY - 0.8)
    box(CO, -PX + 0.8, PX - 0.8, 9.22, 9.47, -0.05, 0.05)


def frontoncino(D):
    """frontone del pronao con le mensoline e lo stemma piccolo."""
    zh, za, xh, d = ZE, 13.55, 5.99, PY
    k = (za - zh) / xh
    for t0, t1, d1, m in ((0.0, 0.17, 0.86, CO), (0.17, 0.33, 0.72, CO), (0.32, 0.36, 0.68, OM), (0.33, 0.55, 0.22, OM), (0.55, 0.66, 0.16, CO), (0.66, 0.76, 0.07, CO)):
        falda(m, xh, zh, za, t0, t1, d - 0.4, d + d1)
    a = (za - 0.70 - zh) / k
    prism(M, [(-a, zh), (a, zh), (0.0, za - 0.70)], d - 0.4, d)
    for s in (-1, 1):
        for i in range(1, 12):
            x = 0.43 * i
            if za - k * x - 0.56 < zh + 0.02:
                continue
            z = lambda q, t: za - k * q - t
            p, q = x - 0.10, x + 0.10
            prisma([(s * p, z(p, 0.56)), (s * q, z(q, 0.56)), (s * q, z(q, 0.32)), (s * p, z(p, 0.32))], d + 0.05, d + 0.60)
    posa(CO, D["testina_piccola"], 0.0, za - 0.50, d + 0.42, 0.85)
    prism(TT, [(-xh + 0.1, zh - 0.05), (xh - 0.1, zh - 0.05), (0.0, za - 0.25)], -0.05, d - 0.35)          # tettino dietro
    stemmino(0.0, 12.12, d)


def prisma(pts, d0, d1, mat=CO):
    area = sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]))
    prism(mat, pts if area > 0 else pts[::-1], d0, d1)


def fiocchi(mat, x, z, d, s, k, file=3):
    """nappe del cappello vescovile: cordone e fiocchi a piramide."""
    for j in range(file):
        for i in range(j + 1):
            u, w = x + s * k * 0.16 * (i - j / 2), z - k * 0.26 * j
            lathe(mat, u, d, w, [(-0.20 * k, 0.055 * k), (-0.06 * k, 0.04 * k), (0.0, 0.045 * k), (0.04 * k, 0.012 * k)], seg=6)


def stemmino(x, z, d):
    """stemma ovale col cappello, lo scudo e il cartiglio."""
    prism(ST, [(x + 0.42 * math.cos(t), z + 0.60 * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(24))], d - 0.02, d + 0.08)
    d += 0.08
    lathe(ST, x, d, z + 0.47, [(0.0, 0.26), (0.03, 0.27), (0.05, 0.13), (0.13, 0.11), (0.16, 0.05)], seg=12, squash=0.45)
    prisma([(x - 0.20, z + 0.20), (x + 0.20, z + 0.20), (x + 0.20, z - 0.10), (x + 0.12, z - 0.27), (x, z - 0.35), (x - 0.12, z - 0.27), (x - 0.20, z - 0.10)], d - 0.01, d + 0.05, ST)
    box(ST, x - 0.018, x + 0.018, z + 0.20, z + 0.46, d - 0.01, d + 0.04)
    box(ST, x - 0.08, x + 0.08, z + 0.36, z + 0.39, d - 0.01, d + 0.04)
    box(CO, x - 0.13, x + 0.13, z - 0.14, z + 0.02, d + 0.04, d + 0.075)
    for q in (-0.10, 0.0, 0.10):
        box(CO, x + q - 0.03, x + q + 0.03, z + 0.02, z + 0.07, d + 0.04, d + 0.075)
    for s in (-1, 1):
        nastro(ST, [(x + s * 0.12, z + 0.47), (x + s * 0.25, z + 0.42), (x + s * 0.31, z + 0.32), (x + s * 0.30, z + 0.20)], 0.035, d - 0.01, d + 0.03)
        fiocchi(ST, x + s * 0.30, z + 0.17, d, s, 0.62)
    nastro(ST, [(x - 0.46, z - 0.42), (x - 0.30, z - 0.38), (x, z - 0.42), (x + 0.30, z - 0.38), (x + 0.46, z - 0.42)], 0.12, d - 0.03, d + 0.05)


def gradinata():
    for z, x, y in ((0.19, 6.63, 5.14), (0.38, 6.20, 4.73), (ZP, 5.78, 4.30)):
        box(GR, -x, x, z - 0.19 if z > 0.2 else -1.5, z - 0.035, -0.05, y - 0.03)
        box(GR, -x - 0.02, x + 0.02, z - 0.035, z, -0.05, y)
    # rampa a sinistra col corrimano
    wedge(GR, -8.25, -6.68, [(-0.05, -1.5), (4.90, -1.5), (4.90, 0.01), (1.30, ZP), (-0.05, ZP)])
    box(GR, -6.70, -5.75, -0.5, ZP, -0.05, 1.30)
    z = lambda y: ZP if y < 1.3 else ZP * (4.9 - y) / 3.6
    for x in (-8.18, -6.75):
        passi = (0.2, 1.3, 2.5, 3.7, 4.8) if x < -8 else (1.4, 2.5, 3.7, 4.8)
        for y in passi:
            tube(FE, (x, z(y) - 0.02, y), (x, z(y) + 0.95, y), 0.022, seg=6)
        for h in (0.50, 0.95):
            for a, b in zip(passi, passi[1:]):
                tube(FE, (x, z(a) + h, a), (x, z(b) + h, b), 0.020, seg=6)


# ---- porta --------------------------------------------------------------------------------------------------------------
def porta():
    L, H = 1.46, 5.86
    prism(BU, [(-L, ZP), (L, ZP), (L, H), (-L, H)], -0.75, -0.55)
    d = -0.46
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.015, s * L))
        box(BR, x0, x1, ZP + 0.02, H, -0.56, d)
        for z0, z1 in ((1.29, 2.90), (2.98, 3.93), (4.05, 5.68)):
            a, b, c, m = s * 0.17, s * 1.31, s * 0.74, (z0 + z1) / 2
            lo, hi = min(a, b), max(a, b)
            for p, q, r, t in ((lo, hi, z0, z0 + 0.06), (lo, hi, z1 - 0.06, z1), (lo, lo + 0.06, z0, z1), (hi - 0.06, hi, z0, z1)):
                box(BR, p, q, r, t, d - 0.01, d + 0.035)
            w, h = 0.47, (z1 - z0) / 2 - 0.10
            romb = [(c - w, m), (c, m - h), (c + w, m), (c, m + h), (c - w, m)]
            nastro(BO, romb, 0.030, d - 0.01, d + 0.03)
            for (xa, za), (xb, zb) in zip(romb, romb[1:]):
                n = max(5, round(math.dist((xa, za), (xb, zb)) / 0.095))
                for i in range(n):
                    t = (i + 0.5) / n
                    borchia(xa + (xb - xa) * t, za + (zb - za) * t, d + 0.03, 0.028)
            n = round((z1 - z0) / 0.10)
            for i in range(1, n):
                for x in (lo + 0.03, hi - 0.03):
                    borchia(x, z0 + (z1 - z0) * i / n, d + 0.03, 0.026)
            n = round((hi - lo) / 0.10)
            for i in range(1, n):
                for z in (z0 + 0.03, z1 - 0.03):
                    borchia(lo + (hi - lo) * i / n, z, d + 0.03, 0.026)
            borchia(c, m, d, 0.085)
            e = min(1.0, h / 0.5)
            for i in range(4):                              # fiore a quattro petali
                t = math.pi / 2 * i
                r = 0.27 if i % 2 == 0 else 0.33 * e
                u, v = math.cos(t), math.sin(t)
                petalo = [(c + u * r * a_ - v * b_, m + v * r * a_ + u * b_) for a_, b_ in ((0.32, 0.0), (0.60, 0.085 * e), (1.0, 0.0), (0.60, -0.085 * e))]
                nastro(BO, petalo + petalo[:1], 0.022, d - 0.01, d + 0.035)
            for u in (-1, 1):
                for v in (-1, 1):
                    borchia(c + u * 0.41, m + v * (h - 0.05), d, 0.045)
    box(RA, -0.03, 0.03, ZP + 0.02, H, -0.50, d + 0.04)
    box(RA, -L, L, ZP, ZP + 0.13, -0.50, d + 0.02)
    # mostra a orecchie, tabella, cornice su mensole e arco cieco
    for s in (-1, 1):
        for a, b, e in ((0.0, 0.14, 0.09), (0.14, 0.28, 0.13), (0.28, 0.40, 0.17)):
            box(CO, *sorted((s * (L + a), s * (L + b))), ZP, H + a, -0.70 if a == 0 else -0.05, e)
        box(CO, *sorted((s * (L + 0.40), s * (L + 0.55))), 1.9, 2.35, -0.05, 0.12)
        box(CO, *sorted((s * (L + 0.40), s * (L + 0.55))), 5.35, 6.42, -0.05, 0.12)
        prima = volto(s * 2.08, 0.0, 0.0)
        wedge(CO, -0.14, 0.14, [(-0.05, 6.00), (0.09, 6.00), (0.13, 6.20), (0.13, 6.55), (0.24, 6.80), (0.34, 6.98), (0.34, 7.04), (-0.05, 7.04)])
        torna(prima)
        prima = volto(s * 2.08, 0.0, s * math.pi / 2)
        disc(CO, -s * 0.22, 6.90, 0.12, 0.10, 0.17, seg=12)
        disc(CO, -s * 0.08, 6.12, 0.08, 0.10, 0.17, seg=10)
        torna(prima)
    for a, b, e in ((0.0, 0.14, 0.09), (0.14, 0.28, 0.13), (0.28, 0.40, 0.17), (0.40, 0.56, 0.20)):
        box(CO, -L - b, L + b, H + a, H + b, -0.70 if a == 0 else -0.05, e)
    box(M, -L - 0.40, L + 0.40, 6.42, 7.02, -0.05, 0.06)
    scritta("D. O. M.", -0.24, 0.24, 6.90, 0.09, 0.064)
    scritta("MARIAE VIRGINI IN COELUM ASSUMPTAE", -0.95, 0.95, 6.75, 0.08, 0.064)
    scritta("DIVOQUE VINCENTIO LEVITAE MARTYRI", -0.85, 0.85, 6.62, 0.08, 0.064)
    corsa(CO, [(-2.22, -0.05), (-2.22, 0.10), (2.22, 0.10), (2.22, -0.05)], [(0.0, 7.00), (0.05, 7.06), (0.10, 7.13), (0.24, 7.16), (0.24, 7.27), (0.27, 7.30), (0.33, 7.42), (0.33, 7.47)], -0.25)
    zc, r = 7.47 - 1.10, 1.92
    t = math.asin((7.47 - zc) / r)
    fetta = arc_pts(0.0, zc, r, r, t, math.pi - t, 18)
    nastro(CO, fetta, 0.10, -0.05, 0.07)


def borchia(x, z, d, r):
    v = [kit.P(x + r * math.cos(t), z + r * math.sin(t), d) for t in (math.pi / 3 * i for i in range(6))] + [kit.P(x, z, d + r * 0.8)]
    kit.add(BO, v, [[i, (i + 1) % 6, 6] for i in range(6)] + [[5, 4, 3, 2, 1, 0]])


# ---- facciata -----------------------------------------------------------------------------------------------------------
def lunettone():
    zc = 13.80
    prism(BU, arc_pts(0.0, zc, 2.05, 2.05, 0, math.pi, 20), -0.75, -0.70)
    grata(SO, 0.0, 2.05, zc, zc, -0.42, 0.29, 0.075)
    box(SO, -2.05, 2.05, zc, zc + 0.09, -0.50, -0.40)
    for r0, r1, d0, e in ((2.05, 2.12, -0.70, 0.02), (2.12, 2.24, -0.05, 0.07), (2.24, 2.34, -0.05, 0.11), (2.34, 2.41, -0.05, 0.16)):
        arco(CO, 0.0, zc, r1, r1, r1 - r0, d0, e, n=24)
    corsa(CO, [(-2.45, -0.02), (-2.45, 0.10), (2.45, 0.10), (2.45, -0.02)], [(0.0, 13.56), (0.10, 13.62), (0.16, 13.66), (0.16, 13.76), (0.12, 13.80)], -0.12)
    box(CO, -2.41, 2.41, 13.70, 13.80, -0.70, 0.10)


def facciata(D):
    box(M, -F, -1.86, -1.5, ZC + 0.05, -0.75, 0.0)
    box(M, 1.86, F, -1.5, ZC + 0.05, -0.75, 0.0)
    box(M, -1.87, 1.87, 6.10, ZC + 0.05, -0.75, 0.0)
    box(M, -F, F, ZC, 13.75, -0.75, 0.0)
    for s in (-1, 1):
        box(M, *sorted((s * 2.05, s * F)), 13.75, 16.70, -0.75, 0.0)
        box(M, *sorted((s * (F - 0.6), s * F)), -SOTTO, 16.70, -SP, -0.70)                       # risvolto
        box(M, *sorted((s * 5.6, s * F)), 18.0, ZT, -SP, -0.72)                                   # blocchi dietro il frontone
        box(CO, *sorted((s * 5.6, s * (F + 0.03))), ZT, ZT + 0.07, -SP - 0.02, -0.69)
    arco_muro(M, 0.0, 13.80, 2.05, -2.05, 2.05, 16.70, -0.75, 0.0, n=20)
    pl = [(-F, -SP), (-F, 0.0), (F, 0.0), (F, -SP)]
    corsa(CO, pl, [(0.0, 16.62), (0.05, 16.66), (0.05, 16.84), (0.12, 16.93), (0.12, 17.00), (0.0, 17.03)], -0.4)
    corsa(M, pl, [(0.0, 17.02), (0.0, 17.42)], -0.4)
    corsa(CO, pl, [(0.0, 17.41), (0.05, 17.45), (0.10, 17.53)], -0.4)
    corsa(OM, pl, [(0.10, 17.52), (0.10, 17.66)], -0.4)
    corsa(CO, pl, [(0.12, 17.655), (0.24, 17.70), (0.68, 17.72), (0.68, 17.84), (0.72, 17.86), (0.85, 17.97), (0.85, 18.02)], -0.5)
    lungo(pl, 0.10, 0.205, lambda x: box(CO, x - 0.062, x + 0.062, 17.53, 17.66, -0.02, 0.11))
    # frontone grande
    zh, za, xh = 18.02, 21.32, F + 0.88
    k = (za - zh) / xh
    for t0, t1, e, m in ((0.0, 0.18, 0.85, CO), (0.18, 0.36, 0.68, CO), (0.36, 0.41, 0.24, CO), (0.41, 0.56, 0.10, OM), (0.56, 0.72, 0.08, CO)):
        falda(m, xh, zh, za, t0, t1, -SP if t0 == 0 else -0.5, e)
    a = (za - 0.66 - zh) / k
    prism(M, [(-a, zh), (a, zh), (0.0, za - 0.66)], -0.5, 0.0)
    prism(TT, [(-a - 0.6, zh - 0.1), (a + 0.6, zh - 0.1), (0.0, za - 0.15)], -SP + 0.02, -0.45)
    for s in (-1, 1):
        for i in range(44):
            x = 0.10 + 0.205 * i
            z = lambda q, t: za - k * q - t
            p, q = x - 0.062, x + 0.062
            if z(q, 0.56) > zh:
                prisma([(s * p, z(p, 0.55)), (s * q, z(q, 0.55)), (s * q, z(q, 0.40)), (s * p, z(p, 0.40))], 0.05, 0.21)
    stemma(D, 0.0, 19.17, 0.0)


def stemma(D, x, z, d):
    """stemma del vescovo: cappello, corona, scudo partito nel cartoccio, nappe e due teste d'angelo in basso."""
    nastro(ST, [(x - 0.34, z + 0.86), (x - 0.34, z + 0.98), (x, z + 1.02), (x + 0.34, z + 0.98), (x + 0.34, z + 0.86)], 0.10, d - 0.01, d + 0.16)
    lathe(ST, x, d + 0.02, z + 0.97, [(0.0, 0.40), (0.04, 0.43), (0.10, 0.40), (0.13, 0.22), (0.22, 0.18), (0.25, 0.08)], seg=14, squash=0.5)
    for i in range(5):                                      # corona
        u = -0.17 + 0.085 * i
        lathe(ST, x + u, d + 0.10 - 0.5 * abs(u) * 0.3, z + 0.62, [(0.0, 0.05), (0.09, 0.035), (0.13, 0.05), (0.17, 0.02)], seg=6)
    box(ST, x - 0.21, x + 0.21, z + 0.55, z + 0.63, d - 0.01, d + 0.13)
    prisma([(x - 0.38, z + 0.50), (x + 0.38, z + 0.50), (x + 0.36, z + 0.10), (x + 0.38, z - 0.25), (x + 0.20, z - 0.45), (x, z - 0.52), (x - 0.20, z - 0.45), (x - 0.38, z - 0.25), (x - 0.36, z + 0.10)], d - 0.01, d + 0.09, ST)
    box(ST, x - 0.012, x + 0.012, z - 0.50, z + 0.50, d + 0.08, d + 0.11)
    nastro(ST, [(x + 0.04, z + 0.42), (x + 0.34, z - 0.02)], 0.05, d + 0.08, d + 0.11)
    nastro(ST, [(x + 0.04, z + 0.05), (x + 0.30, z - 0.32)], 0.05, d + 0.08, d + 0.11)
    for u, v in ((0.12, 0.10), (0.25, 0.28), (0.22, -0.02)):
        ball(ST, x + u, z + v, d + 0.10, 0.035, seg=6)
    lathe(ST, x - 0.19, d + 0.09, z - 0.36, [(0.0, 0.10), (0.05, 0.10), (0.08, 0.05), (0.30, 0.045), (0.36, 0.09), (0.46, 0.08), (0.62, 0.05), (0.70, 0.07), (0.78, 0.02)], seg=8, squash=0.5)
    for s in (-1, 1):
        for cx, cz, r, g in ((0.46, 0.44, 0.13, 1), (0.52, 0.02, 0.11, -1), (0.47, -0.30, 0.13, 1)):
            chiocciola(ST, x + s * cx, z + cz, r, d - 0.01, d + 0.08, s * g, 1.4, 0.30)
        nastro(ST, [(x + s * 0.42, z + 0.34), (x + s * 0.50, z + 0.20), (x + s * 0.43, z + 0.08), (x + s * 0.50, z - 0.12), (x + s * 0.40, z - 0.26)], 0.07, d - 0.01, d + 0.07)
        nastro(ST, [(x + s * 0.20, z + 0.92), (x + s * 0.32, z + 0.76), (x + s * 0.50, z + 0.68), (x + s * 0.68, z + 0.74), (x + s * 0.80, z + 0.68), (x + s * 0.72, z + 0.60), (x + s * 0.76, z + 0.46)], 0.045, d - 0.01, d + 0.06)
        fiocchi(ST, x + s * 0.76, z + 0.42, d + 0.02, s, 1.15, 3)
        posa(ST, D["testina"], x + s * 0.25, z - 0.62, d + 0.10, 0.82, s)
        for i in range(5):                                  # ala aperta
            nastro(ST, [(x + s * 0.42, z - 0.66 - 0.035 * i), (x + s * (0.70 - 0.03 * i), z - 0.70 - 0.045 * i), (x + s * (1.02 - 0.07 * i), z - 0.55 - 0.075 * i)], [0.06, 0.07, 0.03], d - 0.01, d + 0.07 + 0.008 * i)


def scaletta(pezzo):
    """scala della porta laterale: il vicolo del gioco sta più in basso del vero, quindi pianerottolo e una rampa lungo il muro verso la piazza."""
    c = 24.62
    pezzo(c - 1.50, c + 1.50, -4.0, 0.58, 0.20, 1.75)
    for i in range(17):
        pezzo(c - 1.50 - 0.30 * (i + 1), c - 1.50 - 0.30 * i, -4.0, 0.58 - 0.175 * (i + 1), 0.20, 1.60)


# ---- navata, transetto, coro ----------------------------------------------------------------------------------------------
def bordo(pts, z, e=0.10, h=0.13, mat=CO):
    """filo di pietra in cima ai muri: pts (x, y) in senso orario visto dall'alto partendo da sinistra della facciata."""
    corsa(mat, [(x, -y) for x, y in pts], [(0.0, z - h), (e, z - h + 0.03), (e, z), (0.0, z + 0.01)], -0.45)


def navata():
    # fianco destro: quattro riquadri fra lesene
    pr = lato("destra", ND - 0.25)
    fin = [(5.26, 1.32), (11.70, 1.32), (18.20, 1.32), (24.62, 1.20)]
    zc = lambda r: 16.83 if r > 1.25 else 16.50
    vani = [(c, r, 13.94, zc(r), True) for c, r in fin]
    muro(MF, SP - 0.2, 21.5, 0.58, ZT, vani[:3])
    # nicchia della porta laterale
    muro(MF, 21.5, NF + 0.3, 0.58, 13.0, [(24.62, 1.40, 0.58, 3.05, True)], 0.9)
    muro(MF, 21.5, NF + 0.3, 13.0, ZT, vani[3:])
    box(MF, SP - 0.2, NF + 0.3, -SOTTO, 0.58, -0.9, 0.25)
    for c, r in fin:
        finestrone(c, r, zc(r), r1=r * 0.80)
    for a, b in ((SP - 0.1, 2.75), (7.68, 9.42), (14.12, 15.90), (20.60, 22.36), (25.88, NF + 0.1)):
        box(MF, a, b, 0.58, ZT, -0.05, 0.25)
        box(MF, a, b, 0.58, 1.27, 0.0, 0.31)
        wedge(CO, a, b, [(0.2, 1.27), (0.31, 1.27), (0.25, 1.33), (0.2, 1.33)])
    # porta laterale
    c = 24.62
    prism(MF, sagoma_arco(c, 1.42, 0.5, 3.05), -1.0, -0.62)
    arco(CO, c, 3.05, 1.40, 1.40, 0.14, -0.62, 0.03, n=16)
    for s in (-1, 1):
        box(CO, *sorted((c + s * 1.26, c + s * 1.40)), 0.58, 3.05, -0.62, 0.03)
        box(CO, *sorted((c + s * 0.82, c + s * 1.12)), 0.58, 3.40, -0.65, -0.48)
        chiocciola(CO, c + s * 0.72, 3.78, 0.20, -0.62, -0.46, s, 1.5, 0.30)
        nastro(CO, [(c + s * 0.95, 3.66), (c + s * 0.60, 3.98), (c + s * 0.20, 3.92)], 0.09, -0.62, -0.46)
    box(CO, c - 1.12, c + 1.12, 3.32, 3.50, -0.65, -0.44)
    box(CO, c - 1.18, c + 1.18, 3.50, 3.60, -0.65, -0.36)
    lathe(CO, c, -0.52, 3.60, [(0.0, 0.14), (0.10, 0.18), (0.24, 0.10), (0.30, 0.16), (0.42, 0.10), (0.55, 0.03)], seg=10)
    box(LG, c - 0.82, c + 0.82, 0.58, 3.34, -0.66, -0.58)
    for s in (-1, 1):
        for i in range(4):
            box(LG, *sorted((c + s * 0.10, c + s * 0.70)), 0.72 + 0.65 * i, 1.24 + 0.65 * i, -0.59, -0.545)
    scaletta(lambda *a: box(GR, *a))
    pluviale(15.85, 0.9, 18.2, 0.25)
    torna(pr)
    # fianco sinistro: quattro arconi ciechi
    ps = lato("sinistra", NS)
    muro(MF, -NF - 0.3, -SP + 0.2, 0.8, ZT, [(-c, 1.62, 0.8, 16.80, True) for c in (5.35, 11.75, 18.10, 24.45)], 0.42)
    box(AR, -NF, -SP, 0.8, 18.8, -0.60, -0.40)
    box(MF, -NF - 0.3, -SP + 0.2, -SOTTO, 0.8, -0.95, 0.0)
    torna(ps)


def corpo():
    # transetto
    p = lato("fronte", NF)
    vt = lambda x: [(x, 1.30, 13.94, 16.55, True)]
    muro(MF, 7.0, TD, -SOTTO, ZT, vt(9.02))
    muro(MF, TS, -7.0, -SOTTO, ZT, vt(-9.02))
    for x in (9.02, -9.02):
        finestrone(x, 1.30, 16.55)
    torna(p)
    p = lato("destra", TD)
    muro(MF, NF, TF, -SOTTO, ZT, [(34.0, 1.30, 13.94, 17.10, True)])
    finestrone(34.0, 1.30, 17.10)
    for i, (y, z) in enumerate(((40.25, 9.55), (40.25, 10.05), (40.25, 10.55), (40.25, 11.05), (40.25, 11.75), (40.95, 9.85), (40.95, 10.80), (40.95, 11.95))):
        box(MF, y - 0.14, y + 0.14, z, z + 0.24, -0.05, 0.22 + 0.05 * (i % 3))                    # ammorsature rimaste fuori
    torna(p)
    p = lato("sinistra", TS)
    muro(MF, -TF, -NF, -SOTTO, ZT, [(-34.0, 1.30, 13.94, 17.10, True)])
    finestrone(-34.0, 1.30, 17.10)
    torna(p)
    p = lato("dietro", TF)
    muro(MF, -TD, -CD + 0.1, -SOTTO, ZT, [(-9.20, 1.17, 13.94, 17.10, True)])
    finestrone(-9.20, 1.17, 17.10, r1=0.94)
    box(MF, 12.0, -TS, -SOTTO, ZT, -0.45, 0.0)
    torna(p)
    # coro
    p = lato("destra", CD)
    muro(MF, TF - 0.3, CF, 5.0, ZT, [(44.2, 1.20, 13.94, 16.50, True)])
    finestrone(44.2, 1.20, 16.50, r1=0.96)
    pluviale(46.1, 9.5, 18.4)
    torna(p)
    p = lato("sinistra", CS)
    box(MF, -CF, -46.0, -SOTTO, ZT, -0.45, 0.0)
    torna(p)
    retro()
    bassi()
    # terrazze, coi bordi di pietra
    box(TT, NS + 0.1, ND - 0.3, ZT - 0.12, ZT - 0.02, -NF - 0.5, -SP + 0.05)
    box(TT, TS + 0.1, TD - 0.1, ZT - 0.12, ZT - 0.02, -TF + 0.1, -NF - 0.1)
    box(TT, CS + 0.1, CD - 0.1, ZT - 0.12, ZT - 0.02, -CF + 0.1, -TF + 0.2)
    bordo([(ND, SP), (ND, NF), (TD, NF), (TD, TF), (CD, TF), (CD, CF), (CS, CF), (CS, 46.8)], ZT + 0.02)
    bordo([(-12.7, TF), (TS, TF), (TS, NF), (NS, NF), (NS, SP)], ZT + 0.02)
    # tiburio della crociera: muri a capanna sui quattro lati e volta coperta di cocciopesto
    X, Y0, Y1 = 5.78, 28.4, 40.0
    cy, H = (Y0 + Y1) / 2, (Y1 - Y0) / 2
    for nome, filo, c, w in (("fronte", Y0, 0.0, X), ("dietro", Y1, 0.0, X), ("destra", X, cy, H), ("sinistra", -X, -cy, H)):
        p = lato(nome, filo)
        muro(IN, c - w, c + w, ZT - 0.1, 20.95, (), 0.5)
        prism(IN, [(c - w, 20.95), (c + w, 20.95), (c, 21.80)], -0.5, 0.0)
        kit.half_disc(BU, c, 20.02, 0.80, 0.0, 0.015, seg=14)
        for i in range(-2, 3):
            box(SO, c + 0.27 * i - 0.025, c + 0.27 * i + 0.025, 20.02, 20.02 + math.sqrt(0.64 - (0.27 * i) ** 2), 0.01, 0.05)
        for z in (20.30, 20.56):
            h = math.sqrt(0.64 - (z - 20.02) ** 2)
            box(SO, c - h, c + h, z - 0.02, z + 0.02, 0.01, 0.045)
        arco(CO, c, 20.02, 0.95, 0.95, 0.15, -0.05, 0.08, n=14)
        torna(p)
    for x in (-X, X):
        for y in (Y0, Y1):
            u, w = x - math.copysign(0.18, x), y + (0.18 if y == Y0 else -0.18)
            box(CO, u - 0.20, u + 0.20, 20.80, 21.79, -w - 0.20, -w + 0.20)
    b = [(-X - 0.06, 21.02, -Y0 + 0.06), (0.0, 21.86, -Y0 + 0.06), (X + 0.06, 21.02, -Y0 + 0.06), (X + 0.06, 21.86, -cy), (X + 0.06, 21.02, -Y1 - 0.06), (0.0, 21.86, -Y1 - 0.06), (-X - 0.06, 21.02, -Y1 - 0.06), (-X - 0.06, 21.86, -cy)]
    v = [kit.P(*q) for q in b] + [kit.P(q[0], q[1] + 0.60, q[2]) for q in b] + [kit.P(0.0, 22.51, -cy), kit.P(0.0, 21.5, -cy)]
    f = [[8 + i, 8 + (i + 1) % 8, 16] for i in range(8)] + [[(i + 1) % 8, i, 17] for i in range(8)] + [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)]
    kit.add(TT, v, f)
    for s in (-1, 1):
        p = lato("fronte", Y0)
        pluviale(s * 5.35, 19.7, 20.6)
        torna(p)


def retro():
    """il muro sulla strada di sotto: tutto un piano, dal corpo basso a destra fino al coro."""
    p = lato("dietro", CF)
    muro(MF, -CD, -CS, -SOTTO, ZT, [(0.0, 1.30, 13.94, 17.15, True)])
    finestrone(0.0, 1.30, 17.15)
    box(MF, -LD, -CD, -SOTTO, 9.25, -0.45, 0.0)
    for x in (-2.03, 2.03):                                 # finestre con la cornice bugnata
        finestrina(x, 6.05, 8.30, 0.74, 0.22)
        box(CO, x - 1.05, x + 1.05, 5.72, 5.93, 0.0, 0.20)
    for x in (-12.1, -9.1):
        finestrina(x, 1.55, 3.55, 0.58, 0.10)
        box(CO, x - 0.85, x + 0.85, 1.25, 1.43, 0.0, 0.18)
        arco(CO, x, 3.75, 0.85, 0.42, 0.10, 0.0, 0.05, n=10, t1=math.pi)
    for x, z0, z1, w in ((-16.1, 4.35, 5.15, 0.27), (0.0, 11.75, 12.15, 0.24), (-10.65, -1.95, -0.65, 0.45)):
        finestrina(x, z0, z1, w, 0.08, ante=w > 0.4)
    inferriata(-2.34, -2.0, -0.7, 0.46)
    inferriata(2.75, -3.05, -1.75, 0.48)
    wedge(CO, -LD - 0.05, -CS, [(-0.05, -4.32), (0.10, -4.28), (0.14, -4.16), (0.05, -4.10), (-0.05, -4.10)])
    # scaletta a gradoni che sale dalla terrazza bassa verso il coro
    for i in range(12):
        x = -12.0 + 0.30 * i
        box(MF, x, -CD, 9.2 + 0.255 * i, 9.2 + 0.255 * (i + 1), -1.5, 0.0)
        box(CO, x - 0.04, x + 0.30, 9.2 + 0.255 * (i + 1) - 0.05, 9.2 + 0.255 * (i + 1), -1.54, 0.03)
    torna(p)


def bassi():
    """corpi bassi del fianco destro: sagrestia intonacata e casa di tre piani sulla scalinata."""
    p = lato("destra", LD)
    box(IN, 27.7, 35.9, -SOTTO, 4.76, -0.45, 0.0)
    box(MF, 35.9, LM, -SOTTO, 4.76, -0.45, 0.0)
    box(MF, LM, CF, -SOTTO, 9.25, -0.45, 0.0)
    for y in (30.8, 34.6):
        disc(VE, y, 3.84, 0.27, 0.0, 0.02, seg=14)
        arco(CO, y, 3.84, 0.34, 0.34, 0.08, 0.0, 0.06, n=16, t1=2 * math.pi)
    finestrina(38.0, 2.36, 3.32, 0.33, 0.07)
    finestrina(36.95, -0.55, -0.32, 0.22, 0.05, ante=False)
    finestrina(39.0, -1.30, -0.80, 0.15, 0.05, ante=False)
    finestrina(43.3, 1.27, 3.39, 0.52, 0.08)
    finestrina(44.7, -2.02, -0.66, 0.47, 0.08)
    wedge(CO, LM, CF + 0.05, [(-0.05, -4.32), (0.10, -4.28), (0.14, -4.16), (0.05, -4.10), (-0.05, -4.10)])
    pluviale(33.0, -1.0, 4.0)
    pluviale(35.75, -1.6, 4.0)
    torna(p)
    p = lato("fronte", 27.7)
    box(IN, ND, LD, -SOTTO, 4.76, -0.45, 0.0)
    torna(p)
    p = lato("fronte", LM)
    box(MF, TD - 0.2, LD, 4.0, 9.25, -0.45, 0.0)
    torna(p)
    box(TT, TD - 0.1, LD - 0.1, 4.55, 4.66, -LM - 0.1, -27.8)
    box(TT, CD - 0.1, LD - 0.1, 9.0, 9.10, -CF + 0.1, -LM - 0.1)
    bordo([(ND + 0.1, 27.7), (LD, 27.7), (LD, LM + 0.1)], 4.78, 0.06)
    bordo([(TD, LM), (LD, LM), (LD, CF), (CD + 4.8, CF)], 9.30, 0.06)


# ---- campanile ----------------------------------------------------------------------------------------------------------
def campanile():
    X, Y = -9.08, 43.25
    pr = volto(X, -Y, 0.0)
    box(MT, -3.67, 3.18, -SOTTO, ZT + 0.02, -3.60, 3.60)
    q = [(-3.67, 3.6), (3.18, 3.6), (3.18, -3.6), (-3.67, -3.6), (-3.67, 3.6)]
    q = [(-3.67, 0.0)] + q[0:4] + [(-3.67, 0.0)]
    corsa(CO, q, [(0.0, 8.75), (0.08, 8.80), (0.12, 8.95), (0.0, 9.02)], -0.4)
    corsa(CO, q, [(0.0, ZT - 0.15), (0.22, ZT - 0.05), (0.22, ZT + 0.12), (0.0, ZT + 0.16)], -0.4)
    box(CO, -3.42, 3.22, ZT, 19.92, -3.40, 3.40)
    box(MT, -3.18, 3.18, 19.9, 21.35, -3.18, 3.18)
    R, S = 2.37, 0.57                                       # fusto a spigoli smussati
    otto = lambda r, s: [(-r, r - s), (-r + s, r), (r - s, r), (r, r - s), (r, -r + s), (r - s, -r), (-r + s, -r), (-r, -r + s)]
    prof = [(3.18, 0.05, 21.30), (3.18, 0.05, 21.37), (2.92, 0.30, 21.45), (2.72, 0.42, 21.70), (2.62, 0.50, 22.05), (2.62, 0.52, 22.12), (2.55, 0.55, 22.12), (2.55, 0.55, 22.22), (2.60, 0.56, 22.27), (2.60, 0.56, 22.38), (R, S, 22.44)]
    v = [kit.P(x, z, d) for r, s, z in prof for x, d in otto(r, s)]
    m = len(prof)
    f = [[8 * j + i, 8 * j + (i + 1) % 8, 8 * (j + 1) + (i + 1) % 8, 8 * (j + 1) + i] for j in range(m - 1) for i in range(8)]
    kit.add(CO, v, f + [list(range(8))[::-1], [8 * (m - 1) + i for i in range(8)]])
    lastra(BU, otto(R - 0.75, 0.3), 22.4, 23.40)
    lastra(SO, otto(R - 0.65, 0.4), 28.0, 29.2)
    for k in range(4):                                      # quattro facce uguali: riquadro incavato, arco, campana, balaustra
        p = volto(0.0, 0.0, k * math.pi / 2)
        a = R - S
        for s in (-1, 1):
            box(MT, *sorted((s * 1.25, s * a)), 22.40, 29.10, R - 0.7, R)
            lastra(MT, [(s * a, R), (s * R, R - S), (s * (R - 0.6), R - S - 0.4), (s * (a - 0.3), R - 0.6)][::s], 22.40, 29.10)
        box(MT, -1.25, 1.25, 28.30, 29.10, R - 0.7, R)
        prima = volto(0.0, R - 0.12, 0.0)
        muro(MT, -1.26, 1.26, 22.40, 28.31, [(0.0, 0.66, 23.45, 26.68, True)], 0.62)
        torna(prima)
        box(CO, -0.70, 0.70, 23.40, 23.48, R - 0.75, R - 0.08)
        box(CO, -0.66, 0.66, 24.20, 24.36, R - 0.45, R - 0.16)
        for x in (-0.44, -0.15, 0.15, 0.44):
            lathe(CO, x, R - 0.30, 23.48, [(0.0, 0.08), (0.08, 0.08), (0.12, 0.045), (0.26, 0.085), (0.42, 0.045), (0.62, 0.04), (0.66, 0.075), (0.72, 0.08)], seg=8)
        d = R - 0.55
        lathe(BR, 0.0, d, 25.30, [(0.0, 0.33), (0.04, 0.33), (0.10, 0.27), (0.28, 0.20), (0.50, 0.17), (0.58, 0.12), (0.62, 0.04)], seg=16)
        box(LG, -0.42, 0.42, 25.96, 26.22, d - 0.12, d + 0.12)
        prism(LG, [(-0.42, 26.22), (0.42, 26.22), (0.36, 26.42), (0.15, 26.50), (-0.15, 26.50), (-0.36, 26.42)], d - 0.12, d + 0.12)
        for x in (-0.12, 0.12):
            box(FE, x - 0.02, x + 0.02, 25.85, 26.35, d - 0.13, d + 0.13)
        tube(FE, (-0.72, 25.93, d), (0.72, 25.93, d), 0.035, seg=6)
        torna(p)
    o = otto(R, S)
    o = [((o[0][0] + o[7][0]) / 2, 0.0)] + o + [((o[0][0] + o[7][0]) / 2, 0.0)]
    corsa(CO, o, [(0.0, 28.92), (0.05, 28.95), (0.08, 29.05), (0.22, 29.18), (0.24, 29.24), (0.42, 29.27), (0.42, 29.36), (0.47, 29.41), (0.0, 29.46)], -0.5)
    lastra(MT, otto(R, S), 29.38, 30.41)
    w = otto(R + 0.02, S)
    v = [kit.P(x, 30.38, d) for x, d in w] + [kit.P(x, 30.43, d) for x, d in w] + [kit.P(0.13 * math.cos(math.radians(157.5 - 45 * i)), 31.14, 0.13 * math.sin(math.radians(157.5 - 45 * i))) for i in range(8)]
    kit.add(CO, v, [[8 * j + i, 8 * j + (i + 1) % 8, 8 * (j + 1) + (i + 1) % 8, 8 * (j + 1) + i] for j in range(2) for i in range(8)] + [list(range(8))[::-1], list(range(16, 24))])
    lathe(CO, 0.0, 0.0, 31.05, [(0.0, 0.24), (0.10, 0.27), (0.16, 0.16), (0.24, 0.20), (0.38, 0.27), (0.52, 0.20), (0.62, 0.09), (0.68, 0.05)], seg=12)
    box(FE, -0.035, 0.035, 31.68, 32.33, -0.035, 0.035)
    box(FE, -0.24, 0.24, 32.02, 32.09, -0.035, 0.035)
    for x, z in ((-0.24, 32.055), (0.24, 32.055), (0.0, 32.33)):
        ball(FE, x, z, 0.0, 0.055, seg=6)
    torna(pr)
    # scaletta coperta che sale al campanile e casotto
    box(IN, -7.0, -3.85, ZT - 0.05, 21.40, -48.8, -46.0)
    box(TT, -7.05, -3.80, 21.40, 21.50, -48.85, -45.95)
    box(IN, -6.0, -4.85, ZT - 0.05, 22.20, -46.1, -42.4)
    wedge(TT, -6.05, -4.80, [(-46.1, 22.15), (-46.1, 22.28), (-42.35, 22.75), (-42.35, 22.15)])
    p = lato("destra", -3.85)
    box(LG, 46.6, 47.3, ZT, 21.0, 0.0, 0.03)
    torna(p)


# ---- piazza ---------------------------------------------------------------------------------------------------------------
def lampioni():
    for x, d in ((-6.95, 5.45), (6.75, 5.75)):
        lathe(FE, x, d, 0.0, [(-0.3, 0.24), (0.10, 0.24), (0.14, 0.19), (0.50, 0.17), (0.56, 0.20), (0.62, 0.13), (1.20, 0.10), (1.26, 0.14), (1.32, 0.09), (2.60, 0.07), (2.66, 0.10), (2.72, 0.065),
                              (4.20, 0.055), (4.26, 0.10), (4.36, 0.10), (4.42, 0.05), (4.95, 0.04)], seg=10)
        lanterna(x, 4.95, d)
        for k in range(3):
            p = volto(x, d, 2 * math.pi * k / 3 + math.pi / 6)
            q = [(0.0, 4.30, 0.0), (0.0, 4.10, 0.20), (0.0, 4.05, 0.42), (0.0, 4.18, 0.60), (0.0, 4.36, 0.62)]
            for a, b in zip(q, q[1:]):
                tube(FE, a, b, 0.024, seg=6)
            tube(FE, (0.0, 4.22, 0.16), (0.0, 4.32, 0.34), 0.016, seg=5)
            lanterna(0.0, 4.36, 0.62)
            torna(p)


def lanterna(x, z, d):
    lathe(FE, x, d, z, [(0.0, 0.03), (0.06, 0.09), (0.09, 0.10)], seg=6)
    lathe(LU, x, d, z, [(0.09, 0.085), (0.40, 0.155)], seg=6)
    lathe(FE, x, d, z, [(0.39, 0.185), (0.43, 0.185), (0.55, 0.085), (0.62, 0.08), (0.64, 0.03), (0.72, 0.012)], seg=6)
    for k in range(6):
        a = 2 * math.pi * k / 6
        tube(FE, (x + 0.09 * math.cos(a), z + 0.09, d + 0.09 * math.sin(a)), (x + 0.165 * math.cos(a), z + 0.40, d + 0.165 * math.sin(a)), 0.011, seg=4)


def masse():
    def f():
        box(M, -F, F, -SOTTO, 18.1, -SP, 0.0)
        prism(M, [(-F - 0.85, 18.0), (F + 0.85, 18.0), (0.0, 21.3)], -SP, 0.8)
        box(M, NS, ND, -SOTTO, ZT, -NF, -SP)
        box(M, TS, TD, -SOTTO, ZT, -TF, -NF)
        box(M, CS, CD, -SOTTO, ZT, -CF, -TF)
        box(M, -5.8, 5.8, ZT, 21.6, -40.0, -28.4)
        box(M, TD, LD, -SOTTO, 4.7, -LM, -27.7)
        box(M, CD, LD, -SOTTO, 9.2, -CF, -LM)
        box(M, -12.75, -5.9, -SOTTO, 21.4, -46.85, -39.65)
        box(M, -11.45, -6.71, 21.4, 30.4, -45.62, -40.88)
        box(M, -7.0, -3.85, ZT, 21.5, -48.8, -42.4)
        box(M, -PX - 0.8, PX + 0.8, ZC, ZE, 0.0, PY + 0.8)
        prism(M, [(-PX - 0.85, ZE), (PX + 0.85, ZE), (0.0, 13.55)], 0.0, PY + 0.8)
        for x, d in COL:
            box(M, x - 0.70, x + 0.70, ZP, 1.0, d - 0.70, d + 0.70)
            box(M, x - 0.42, x + 0.42, 1.0, ZC, d - 0.42, d + 0.42)
        for z, x, y in ((0.19, 6.63, 5.14), (0.38, 6.20, 4.73), (ZP, 5.78, 4.30)):
            box(M, -x, x, -1.0, z, 0.0, y)
        wedge(M, -8.25, -6.68, [(0.0, -1.0), (4.90, -1.0), (4.90, 0.01), (1.30, ZP), (0.0, ZP)])
        box(M, -6.70, -5.75, -0.5, ZP, 0.0, 1.30)
        for x, d in ((-6.95, 5.45), (6.75, 5.75)):
            box(M, x - 0.14, x + 0.14, -0.3, 4.9, d - 0.14, d + 0.14)
        p = lato("destra", ND)
        scaletta(lambda *a: box(M, *a))
        torna(p)
    solo_urto(f)


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-F, -DENTRO), (F, -DENTRO))
    scultura.collisioni_inizio()(False)
    D = {**scultura.santi(), **scultura.bestiario()}
    facciata(D)
    lunettone()
    porta()
    gradinata()
    colonne(D)
    trabeazione()
    frontoncino(D)
    navata()
    corpo()
    campanile()
    lampioni()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.9, ",".join((M, MF, MT, IN, WH, GR, TT, OM, AR, SO, VE, BU))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-SOTTO))
    scultura.collisioni_fine(ID + "_collisioni")
    r = lambda v, p=0.0012: ("rumore", 128, v, p)
    img = scultura.pietre_texture("ugento_cattedrale_", 1855, {
        M: ("conci", 256, 13, 6, 0.050, 0.90, 0.040), MF: ("conci", 256, 13, 6, 0.060, 0.89, 0.045), MT: ("conci", 256, 13, 6, 0.060, 0.89, 0.045), AR: ("conci", 256, 13, 6, 0.060, 0.90, 0.06),
        CO: r(0.028, 0.002), OM: r(0.05, 0.0), SO: r(0.03, 0.0), IN: r(0.05), TT: ("conci", 128, 5, 5, 0.06, 0.86, 0.06), GR: ("conci", 128, 3, 2, 0.05, 0.86, 0.05),
        BR: ("colature", 128, 0.35, (0.51, 0.52, 0.43)), BO: r(0.06, 0.0), LG: r(0.10, 0.0), FE: r(0.05, 0.0), VE: r(0.10, 0.0), LE: r(0.05, 0.0), RA: r(0.08, 0.0), ST: r(0.05), BU: r(0.05, 0.0), LU: r(0.03, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
