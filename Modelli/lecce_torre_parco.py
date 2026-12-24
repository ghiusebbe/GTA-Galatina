"""
Torre del Parco a Lecce (1419, Giovanni Antonio Orsini del Balzo): torre tonda merlata nel suo fossato, ponte di legno, passaggio ad arco verso la terrazza
del "palazzo" e, sotto la terrazza, i due archi del Viale Torre del Parco con le insegne imperiali.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_torre_parco.blend --python Modelli/lecce_torre_parco.py [-- bozza]
    blender -b Modelli/lecce_torre_parco.blend --python Tools/blender_landmark.py -- esporta

Misure: sei foto con la macchina ricostruita insieme, piante di OpenStreetMap, ortofoto di più anni e Carta Tecnica (Tools/sorgenti/lecce_torre_parco/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo il lato ovest della terrazza (0 = spigolo verso la torre, positivo verso sud), d verso chi arriva dal viale (0 = filo della terrazza),
z dalla strada. L'origine del modello è l'asse della torre. Il fossato è vero (campo `scavo` in world.json): sotto zero ci si scende con la scaletta.
Sulla torre si lavora "srotolati": u = metri lungo il muro (raggio RM), z quota, d fuori dal muro; TH() porta l'azimut della bussola in u.
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
import soleto_assunta as soleto  # noqa: E402
from casarano_casaranello import tondo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, corsa, curva, lastra, nastro, posa, solido  # noqa: E402
from soleto_assunta import arco_vano, faccia, nord, striscia  # noqa: E402

ID = "lecce_torre_parco"
P_, FILE = "ltp_", "lecce_tp_"
TO, TK, TN, CH, TI, FA, CO, BA, VO, MU, PV, LA, RO, PS, VE, FO, FI, LG, LP, VT, FE, SB, BU, TE, MD, LI, CT = (P_ + n for n in (
    "torre", "consunta", "consunta_lieve", "chiara", "zoccolo", "facciata", "cornici", "balaustri", "volta", "muretti", "chianche", "lastrico", "roccia", "selciato", "prato", "fogliame", "fiori",
    "legno_ponte", "legno_porta", "vetro", "ferro", "sbarre", "buio", "tende", "macchie", "licheni", "terracotta"))
kit.COLORS.update({
    TO: (0.85, 0.79, 0.665), TK: (0.735, 0.645, 0.485), TN: (0.80, 0.73, 0.59), CH: (0.895, 0.85, 0.745), TI: (0.84, 0.775, 0.67), FA: (0.795, 0.705, 0.55), CO: (0.80, 0.725, 0.585), BA: (0.80, 0.725, 0.585), VO: (0.815, 0.725, 0.56), MU: (0.735, 0.655, 0.51),
    PV: (0.73, 0.68, 0.58), LA: (0.66, 0.625, 0.55), RO: (0.70, 0.62, 0.48), PS: (0.665, 0.60, 0.485), VE: (0.33, 0.40, 0.19), FO: (0.20, 0.285, 0.115), FI: (0.70, 0.16, 0.36), LG: (0.27, 0.155, 0.10), LP: (0.30, 0.185, 0.115),
    VT: (0.30, 0.345, 0.37), FE: (0.115, 0.115, 0.12), SB: (0.115, 0.115, 0.12), BU: (0.05, 0.045, 0.04), TE: (0.86, 0.80, 0.665), MD: (0.715, 0.65, 0.53), LI: (0.50, 0.46, 0.375), CT: (0.60, 0.335, 0.215)})
kit.TILE.update({TO: 3.86, TK: 3.86, TN: 3.86, CH: 2.0, TI: 3.0, FA: 4.0, CO: 2.0, BA: 2.0, VO: 4.0, MU: 3.0, PV: 3.0, LA: 3.0, RO: 3.0, PS: 2.4, VE: 3.0, FO: 1.2, FI: 0.8, LG: 1.4, LP: 1.4, VT: 1.0, FE: 1.0, SB: 1.0, BU: 1.0, TE: 1.6, MD: 1.2, LI: 1.2, CT: 1.0})
A, B = (6.49, -4.07), (26.49, -4.07)                       # l'origine è l'asse della torre
TX, TD = -16.49, -4.07
LAT = (1, -1)

RM = 8.6                                                   # raggio con cui si srotola il muro
FF = -4.30                                                 # fondo del fossato
ZM, ZT, ZR = 18.25, 19.20, 17.0                            # piede dei merli, cima, piano del tetto
AZ = 294.3                                                 # azimut della direzione +d
NM = 26                                                    # merli
LX, LD = 28.6, -21.5                                       # terrazza: lato lungo, profondità
ARCHI, RA, IMP = (5.5, 13.0), 3.2, 3.75                    # archi del viale: centri, raggio, imposta
PT = 7.55                                                  # pavimento della terrazza
SP, RI = 0.87, 0.22                                        # spessore dell'arco di testa, rientro della volta dietro
RF = 16.75                                                 # raggio dell'orlo del fossato
F0, F1 = 75.8, -202.8                                      # l'orlo gira da ovest verso nord (gradi, 0 = +d)
PONTE = (-15.95, -12.95), (-16.93, -21.05)
VARCO = (-181.9, -174.9)                                   # apertura del muretto davanti al ponte
PIL_S, PIL_N = (17.5, 5.0), (-1.3, 5.7)                    # pilastri d'ingresso del viale
SCALA = (21.0, 23.8)                                       # scala del giardino: da x a x
S1, SP1, S2 = 10.5, 2.6, 7.6                               # prima rampa, pianerottolo, seconda rampa (lunghezze)
ZP = 3.50                                                  # quota del pianerottolo
CANC = [(-14.5, 13.35), (-23.3, 14.1), (-38.9, 15.2), (-40.4, 11.8), (-40.95, -22.5), (-18.4, -22.5)], [(-15.4, -22.5), (0.15, -22.5), (0.15, -21.5)]


# ---- strumenti -------------------------------------------------------------------------------------------------------------------------------------------
def TH(az):
    return math.radians((AZ - az + 180) % 360 - 180) * RM


def raggio(z):
    return 8.9 - 0.64 * z / ZT if z > 0 else 8.9 - 0.075 * z


@contextmanager
def torre():
    """piano di lavoro avvolto sulla torre: x = u, metri lungo il muro visti da fuori, da sinistra a destra."""
    prima = kit.P

    def P(u, z, d):
        r, f = raggio(z) + d, u / RM
        return prima(TX + r * math.sin(f), z, TD + r * math.cos(f))
    kit.P = P
    try:
        yield
    finally:
        kit.P = prima


def cerchio(r, a, b, n, cx=TX, cd=TD):
    """punti in pianta su un arco di cerchio attorno alla torre, gradi (0 = +d, positivi verso +x)."""
    return [(cx + r * math.sin(math.radians(a + (b - a) * k / n)), cd + r * math.cos(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]


ORLO = cerchio(RF, F0, F1, 40)
SCAVO = ORLO + [(-9.1, -19.0), (-3.7, -19.3), (1.3, -19.3), (1.3, 0.0), (0.0, 0.0)]     # un po' sotto la terrazza: le sue arcate rientrano


def muro_tondo(mat, z0, z1, buchi=()):
    """muro della torre con vani veri. buchi = [(us, basso(u), alto(u))]: us = ascisse da sinistra a destra. Una pelle sola, senza fessure."""
    giro = 2 * math.pi * RM
    n = NM * 3
    us = [giro * (k / n - 0.5) for k in range(n)] + [u for b in buchi for u in b[0]]
    us = sorted(set(round(u, 5) for u in us))
    buoni = [us[0]]
    griglia = {round(giro * (k / n - 0.5), 5) for k in range(n)}
    vani = {round(u, 5) for b in buchi for u in b[0]}
    for u in us[1:]:                                       # niente strisce sottili: vince il vano
        if u - buoni[-1] < 0.09 and (u in griglia and u not in vani):
            continue
        if u - buoni[-1] < 0.09 and buoni[-1] in griglia and buoni[-1] not in vani and len(buoni) > 1:
            buoni.pop()
        buoni.append(u)
    us = buoni
    tagli = {u: {z0, z1} for u in us}
    for ub, lo, hi in buchi:
        for u in us:
            if ub[0] - 1e-4 <= u <= ub[-1] + 1e-4:
                tagli[u] |= {round(lo(u), 5), round(hi(u), 5)}
    ind, v, f = {}, [], []

    def p(u, z):
        k = (u, round(z, 5))
        if k not in ind:
            ind[k] = len(v)
            v.append(kit.P(u, z, 0.0))
        return ind[k]

    for a, b in zip(us, us[1:] + us[:1]):
        m = (a + b) / 2 if b > a else a + 1e-3
        cur = (z0, z0)
        dentro = sorted(((lo(a), lo(b)), (hi(a), hi(b))) for ub, lo, hi in buchi if ub[0] < m < ub[-1])
        for lo, hi in dentro + [((z1, z1), None)]:
            if lo[0] - cur[0] > 1e-4 or lo[1] - cur[1] > 1e-4:
                sx = [z for z in sorted(tagli[a]) if cur[0] - 1e-4 <= z <= lo[0] + 1e-4]
                dx = [z for z in sorted(tagli[b]) if cur[1] - 1e-4 <= z <= lo[1] + 1e-4]
                q = [p(b, z) for z in dx] + [p(a, z) for z in sx[::-1]]
                q = [i for k, i in enumerate(q) if i != q[k - 1]]
                if len(q) > 2:
                    f.append(q)
            cur = hi
    kit.add(mat, v, f)


def vano_arco(c, z0, zi, r, n=10):
    """vano ad arco per muro_tondo e per i pezzi che lo riempiono."""
    us = [c - r * math.cos(math.pi * k / n) for k in range(n + 1)]
    return (us, lambda u: z0, lambda u: zi + math.sqrt(max(0.0, r * r - (u - c) ** 2))), arco_vano(c, z0, zi, r, n)


def vano_retto(a, b, z0, z1):
    return ([a, b], lambda u: z0, lambda u: z1), rett(a, b, z0, z1)


def sguincio(mat, dentro, fuori, prof, d=0.0):
    """spalle svasate fra il vano sul filo del muro e quello piccolo in fondo."""
    anello(mat, dentro, fuori, [(0, d - prof), (1, d), (1, d - prof)])


def blocco_tondo(mat, u0, u1, z0, z1, d0, d1, n=2, cima=None):
    """blocco che segue la curva del muro."""
    pl = [(u0 + (u1 - u0) * k / n, d1) for k in range(n + 1)] + [(u1 - (u1 - u0) * k / n, d0) for k in range(n + 1)]
    v = [kit.P(u, z, d) for z in (z0, z1) for u, d in pl]
    m = len(pl)
    kit.add(mat, v, [list(range(m))[::-1]] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)] + ([list(range(m, 2 * m))] if not cima else []))
    if cima:
        kit.add(cima, v[m:], [list(range(m))])


def toppa(a0, a1, z0, z1, seme, pieno=0.75, d=0.016):
    """muratura consumata: conci scavati dal vento, fitti in mezzo e sparsi ai bordi, sui corsi della texture. a0, a1 = azimut da sinistra a destra."""
    rnd = random.Random(seme)
    u0, u1, h = TH(a0), TH(a1), kit.TILE[TO] / 14
    c, zc = (u0 + u1) / 2, (z0 + z1) / 2
    for j in range(math.floor(z0 / h), math.ceil(z1 / h)):
        x = u0 + rnd.uniform(0.0, 0.5)
        while x < u1 - 0.2:
            y = min(u1, x + rnd.choice((0.30, 0.42, 0.42, 0.55, 0.75)))
            r = math.hypot(((x + y) / 2 - c) / (u1 - u0) * 2, ((j + 0.5) * h - zc) / (z1 - z0) * 2) + rnd.uniform(-0.42, 0.42)
            if r < 1.1 and rnd.random() < pieno:
                n = max(1, round((y - x) / 0.6))
                v = [kit.P(x + (y - x) * k / n, z, d) for z in (j * h + 0.012, (j + 1) * h - 0.012) for k in range(n + 1)]
                kit.add(TK if r < 0.62 else TN, v, [[k, k + 1, n + 2 + k, n + 1 + k] for k in range(n)])
            x = y + 0.015


def rappezzo(a0, a1, z0, cima, seme):
    """intonaco steso a mano sul muro, col bordo alto a scalini morbidi: cima = [(quanto lungo, quota)]."""
    rnd = random.Random(seme)
    u0, u1 = TH(a0), TH(a1)
    n = max(2, round((u1 - u0) / 0.55))
    def alto(t):
        for (ta, za), (tb, zb) in zip(cima, cima[1:]):
            if ta <= t <= tb:
                return za + (zb - za) * (t - ta) / (tb - ta or 1) + rnd.uniform(-0.09, 0.09)
        return cima[-1][1]
    v = []
    for k in range(n + 1):
        u, z = u0 + (u1 - u0) * k / n, alto(k / n)
        v += [kit.P(u, z0, 0.012), kit.P(u, z, 0.012), kit.P(u, z + 0.03, 0.0)]
    kit.add(TI, v, [[3 * k, 3 * k + 3, 3 * k + 4, 3 * k + 1] for k in range(n)] + [[3 * k + 1, 3 * k + 4, 3 * k + 5, 3 * k + 2] for k in range(n)])


def piano(mat, bordo, buchi, z):
    """pavimento in pianta (x, d) con i buchi, visto da sopra."""
    v, f = scultura.taglia(bordo, buchi)
    q = [kit.P(x, z, d) for x, d in v]
    out = []
    for t in f:
        a, b, c = (q[i] for i in t[:3])
        su = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
        out.append(list(t) if su else list(t)[::-1])
    kit.add(mat, q, out)


def barra(mat, x, d, z0, z1, w=0.011):
    v = [kit.P(x + a * w, z, d + b * w) for z in (z0, z1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(mat, v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def ringhiera(pl, z0, h, passo=0.13, punte=False):
    """inferriata di sbarre dritte lungo una linea di pianta: due correnti, un paletto più grosso ogni due metri."""
    lung = 0.0
    for (xa, da), (xb, db) in zip(pl, pl[1:]):
        l = math.dist((xa, da), (xb, db))
        n = max(1, round(l / passo))
        for z, s in ((z0 + 0.10, 0.016), (z0 + h - (0.14 if punte else 0.0), 0.022)):
            tube(FE, (xa, z, da), (xb, z, db), s, seg=4)
            scultura.lontano(FE, [kit.P(x, q, d) for x, d in ((xa, da), (xb, db)) for q in (z - s, z + s)], [[0, 2, 3, 1]])
        for k in range(n):
            t = k / n
            x, d = xa + (xb - xa) * t, da + (db - da) * t
            grosso = int((lung + l * t) / 2.0) != int((lung + l * (t - 1 / n)) / 2.0) or k == 0
            barra(FE if grosso else SB, x, d, z0, z0 + h, 0.022 if grosso else 0.009)
            if k % 4 == 2:
                e = 0.02 / (l or 1)
                scultura.lontano(FE, [kit.P(x + (xb - xa) * a * e, q, d + (db - da) * a * e) for a in LAT for q in (z0, z0 + h)], [[0, 2, 3, 1]])
        lung += l


def cespuglio(mat, x, d, z, r, alto, seme, fiori=0):
    """massa di foglie a facce larghe, un po' storta."""
    rnd = random.Random(seme)
    n, m = 9, 5
    v = [kit.P(x, z, d)]
    for j in range(1, m):
        t = math.pi * j / m
        for k in range(n):
            a, q = 2 * math.pi * (k + 0.5 * (j % 2)) / n, rnd.uniform(0.80, 1.14)
            v.append(kit.P(x + r * q * math.sin(t) * math.cos(a), z + alto * (1 - math.cos(t)) / 2 * rnd.uniform(0.92, 1.06), d + r * q * math.sin(t) * math.sin(a)))
    v.append(kit.P(x, z + alto, d))
    f = [[0, 1 + (k + 1) % n, 1 + k] for k in range(n)] + [[1 + (j - 1) * n + k, 1 + (j - 1) * n + (k + 1) % n, 1 + j * n + (k + 1) % n, 1 + j * n + k] for j in range(1, m - 1) for k in range(n)]
    kit.add(mat, v, f + [[1 + (m - 2) * n + k, 1 + (m - 2) * n + (k + 1) % n, len(v) - 1] for k in range(n)])
    for _ in range(fiori * 5):                             # fiori: ottaedri piccoli appoggiati sulle foglie
        t, a, q = rnd.uniform(0.5, 2.1), rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.10)
        c = (x + r * math.sin(t) * math.cos(a), z + alto * (1 + math.cos(t)) / 2, d + r * math.sin(t) * math.sin(a))
        w = [kit.P(c[0] + e[0] * q, c[1] + e[1] * q, c[2] + e[2] * q) for e in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 0.8, 0), (0, -0.8, 0))]
        kit.add(FI, w, [[k, (k + 1) % 4, 4] for k in range(4)] + [[(k + 1) % 4, k, 5] for k in range(4)])


def siepe(mat, xa, da, xb, db, z, w, alto, seme, fiori=0):
    """siepe lungo una linea: palle di foglie accostate."""
    l = math.dist((xa, da), (xb, db))
    n = max(1, round(l / (w * 1.15)))
    for k in range(n):
        t = (k + 0.5) / n
        cespuglio(mat, xa + (xb - xa) * t, da + (db - da) * t, z, w * 0.78, alto * random.Random(seme + k).uniform(0.85, 1.12), seme + k, fiori)


# ---- torre -----------------------------------------------------------------------------------------------------------------------------------------------
def finestra_arco():
    """finestrone sopra il ponte: strombo profondo, davanzale curvo, mostra ad arco."""
    c, r = TH(121.7), 1.20
    buco, fuori = vano_arco(c, 8.97, 10.72, r, 12)
    ci = c + 0.02
    dentro = arco_vano(ci, 9.10, 10.42, 0.80, 12)
    sguincio(CH, dentro, fuori, 0.95)
    anello(CH, fuori, arco_vano(c, 8.90, 10.72, r + 0.13, 12), [(0, -0.05), (0, 0.035), (0.6, 0.075), (1, 0.05), (1, -0.05)])
    solido(VT, dentro, [], -0.99, -0.93)
    anello(FE, arco_vano(ci, 9.17, 10.42, 0.73, 12), dentro, [(0, -0.95), (0, -0.87), (1, -0.87), (1, -0.95)])
    box(FE, ci - 0.80, ci + 0.80, 10.38, 10.45, -0.94, -0.87)
    blocco_tondo(CH, c - 1.42, c + 1.42, 8.80, 8.97, -0.55, 0.15, 6)
    return buco


def finestra_alta(az, z0, z1, ringhierina):
    """finestra rettangolare strombata col davanzale: quella sopra il ponte ha la ringhierina."""
    c, l = TH(az), 0.68
    buco, fuori = vano_retto(c - l, c + l, z0, z1)
    a, b = c - 0.55, c + 0.52
    dentro = rett(a, b, z0 + 0.03, z1 - 0.55)
    sguincio(CH, dentro, fuori, 0.80)
    solido(VT, dentro, [], -0.84, -0.79)
    anello(FE, rett(a + 0.07, b - 0.07, z0 + 0.09, z1 - 0.62), dentro, [(0, -0.80), (0, -0.73), (1, -0.73), (1, -0.80)])
    anello(CH, fuori, rett(c - l - 0.14, c + l + 0.14, z0 - 0.02, z1 + 0.14), [(0, -0.04), (0, 0.022), (1, 0.022), (1, -0.04)])
    blocco_tondo(CH, c - 0.90, c + 0.90, z0 - 0.14, z0, -0.35, 0.13, 4)
    if ringhierina:
        for k in range(9):
            tube(FE, (a + (b - a) * k / 8, z0, -0.42), (a + (b - a) * k / 8, z0 + 0.92, -0.42), 0.012, seg=4)
        tube(FE, (a - 0.12, z0 + 0.92, -0.42), (b + 0.12, z0 + 0.92, -0.42), 0.02, seg=4)
    return buco


def finestrella(az, zc, l, h):
    c = TH(az)
    buco, fuori = vano_retto(c - l, c + l, zc - h, zc + h)
    dentro = rett(c - l + 0.06, c + l - 0.06, zc - h + 0.06, zc + h - 0.05)
    sguincio(CH, dentro, fuori, 0.32)
    solido(VT, dentro, [], -0.36, -0.31)
    anello(FE, rett(c - l + 0.12, c + l - 0.12, zc - h + 0.12, zc + h - 0.11), dentro, [(0, -0.33), (0, -0.26), (1, -0.26), (1, -0.33)])
    return buco


def arcatella(az, z0, zi, r, fondo, prof=0.55, mostra=0.16):
    """apertura ad arco piccola: porticine e finestre a feritoia del lato nord."""
    c = TH(az)
    buco, fuori = vano_arco(c, z0, zi, r, 8)
    dentro = arco_vano(c, z0 + 0.02, zi, r * 0.86, 8)
    sguincio(CH, dentro, fuori, prof)
    solido(fondo, dentro, [], -prof - 0.05, -prof + 0.01)
    anello(CH, fuori, arco_vano(c, z0 - 0.02, zi, r + mostra, 8), [(0, -0.05), (0, 0.02), (1, 0.02), (1, -0.05)])
    return buco


def finestra_nord():
    """finestra quadrata in alto a nord, con la cornicetta su due mensole."""
    c = TH(28.0)
    buco, fuori = vano_retto(c - 0.50, c + 0.50, 15.20, 16.85)
    dentro = rett(c - 0.42, c + 0.42, 15.24, 16.75)
    sguincio(CH, dentro, fuori, 0.45)
    solido(VT, dentro, [], -0.50, -0.44)
    box(FE, c - 0.03, c + 0.03, 15.24, 16.75, -0.46, -0.39)
    anello(CH, fuori, rett(c - 0.68, c + 0.68, 15.05, 17.0), [(0, -0.04), (0, 0.045), (1, 0.045), (1, -0.04)])
    box(CH, c - 0.86, c + 0.86, 17.08, 17.22, -0.1, 0.30)
    box(CH, c - 0.80, c + 0.80, 14.92, 15.05, -0.1, 0.16)
    for s in LAT:
        box(CH, c + s * 0.74 - 0.08, c + s * 0.74 + 0.08, 16.84, 17.08, -0.1, 0.24)
    return buco


def porta_ponte():
    c = TH(118.6)
    buco, fuori = vano_arco(c, 0.03, 1.42, 0.60, 10)
    anello(CH, fuori, arco_vano(c, 0.0, 1.42, 0.82, 10), [(0, -0.05), (0, 0.03), (1, 0.03), (1, -0.05)])
    sguincio(CH, arco_vano(c, 0.03, 1.42, 0.56, 10), fuori, 0.55)
    solido(LP, arco_vano(c, 0.03, 1.42, 0.57, 10), [], -0.62, -0.52)
    for x in (-0.28, 0.0, 0.28):
        box(LG, c + x - 0.012, c + x + 0.012, 0.05, 1.90, -0.525, -0.505)
    for z in (0.45, 1.25):
        box(FE, c - 0.52, c + 0.52, z, z + 0.07, -0.525, -0.50)
    for s in LAT:                                          # due bracci di ferro battuto con la torcia
        x = c + s * 1.12
        tube(FE, (x, 1.05, 0.02), (x, 1.75, 0.02), 0.02, seg=4)
        nastro_ = curva([(0.02, 1.15), (0.22, 1.28), (0.42, 1.52), (0.48, 1.62)], 3)
        for (da, za), (db, zb) in zip(nastro_, nastro_[1:]):
            tube(FE, (x, za, da), (x, zb, db), 0.016, seg=4)
        tube(FE, (x, 1.62, 0.0), (x, 1.62, 0.50), 0.016, seg=4)
        lathe(FE, x, 0.48, 1.62, [(0.0, 0.05), (0.05, 0.13), (0.14, 0.15), (0.16, 0.12)], seg=7)
    return buco


def porta_passaggio():
    c = TH(201.8)
    buco, fuori = vano_retto(c - 0.55, c + 0.55, 7.25, 9.30)
    sguincio(CH, rett(c - 0.50, c + 0.50, 7.25, 9.24), fuori, 0.55)
    solido(BU, rett(c - 0.50, c + 0.50, 7.25, 9.24), [], -0.60, -0.54)
    for x in (-0.50, 0.42):
        box(LP, c + x, c + x + 0.08, 7.25, 9.24, -0.56, -0.44)
    box(LP, c - 0.50, c + 0.50, 9.14, 9.24, -0.56, -0.44)
    n, r = 9, 1.05                                         # arco di scarico sopra l'architrave
    pts = [(c + r * math.sin(t), 9.02 + (r - 0.15) * math.cos(t) * 0.98) for t in (math.radians(-55 + 110 * k / n) for k in range(n + 1))]
    nastro(CH, pts, 0.17, -0.04, 0.035)
    box(CH, c - 0.72, c + 0.72, 9.30, 9.47, -0.05, 0.03)
    return buco


def feritoie():
    """croci di mira, buchi delle bombarde e forellini."""
    for az, z0, z1, w in ((190.0, 11.75, 12.85, 0.05), (172.0, 16.55, 17.15, 0.12), (186.0, 6.95, 7.60, 0.13), (186.0, 3.65, 4.30, 0.19), (166.0, 17.75, 18.13, 0.26), (62.0, 7.0, 7.65, 0.12), (62.0, 3.7, 4.35, 0.17), (330.0, 7.0, 7.65, 0.12), (330.0, 3.7, 4.35, 0.17),
                          (250.0, 6.6, 7.2, 0.12), (250.0, 3.6, 4.2, 0.17), (20.0, 11.7, 12.8, 0.05), (310.0, 11.7, 12.8, 0.05), (20.0, 5.0, 5.6, 0.15)):
        box(BU, TH(az) - w / 2, TH(az) + w / 2, z0, z1, -0.05, 0.006)
        if w > 0.15:                                       # le bombardiere si stringono verso il basso
            prisma(BU, [(TH(az) - w * 0.9, z1), (TH(az) + w * 0.9, z1), (TH(az) + w * 0.42, z0), (TH(az) - w * 0.42, z0)], -0.05, 0.010)
            box(CH, TH(az) - w * 1.15, TH(az) + w * 1.15, z1, z1 + 0.16, -0.05, 0.012)
    for az, z, r in ((201.4, 13.40, 0.10), (190.0, 11.21, 0.13), (185.5, 9.95, 0.07), (185.5, 9.55, 0.09), (179.0, 17.60, 0.09), (151.5, 18.02, 0.09), (110.0, 17.2, 0.07), (212.0, 17.0, 0.07), (238.0, 16.6, 0.08), (222.0, 14.8, 0.06), (243.0, 12.2, 0.06), (20.0, 11.2, 0.13), (310.0, 11.2, 0.13)):
        prisma(BU, tondo(TH(az), z, r, 8), -0.05, 0.006)


def doccioni():
    """gronde di pietra e i due sporti a mensole da cui si buttava giù."""
    for az, z, l in ((138.5, 17.75, 0.60), (74.7, 17.75, 0.62), (196.0, 17.70, 0.50), (226.0, 17.65, 0.36), (231.2, 17.62, 0.55), (246.2, 17.15, 0.40), (295.5, 17.85, 0.62), (298.0, 17.10, 0.45), (40.0, 17.70, 0.60), (8.0, 17.55, 0.5), (335.0, 17.75, 0.58), (178.8, 17.75, 0.42)):
        c = TH(az)
        v = [kit.P(c + x, z + h, d) for d, q in ((-0.2, 1.0), (l, 0.86)) for x, h in ((-0.13 * q, 0.0), (0.13 * q, 0.0), (0.13 * q, 0.22), (0.065, 0.22), (0.065, 0.10), (-0.065, 0.10), (-0.065, 0.22), (-0.13 * q, 0.22))]
        kit.add(CH, v, [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] + [[8, 9, 10, 11, 12, 13, 14, 15]])
        prisma(CH, [(c - 0.10, z - 0.20), (c + 0.10, z - 0.20), (c + 0.13, z + 0.01), (c - 0.13, z + 0.01)], -0.1, 0.20)
    for az in (98.7, 257.8):
        c = TH(az)
        fianco = [(-0.1, 17.62), (0.06, 17.62), (0.44, 18.10), (0.44, 18.86), (0.0, 19.16), (-0.1, 19.16)]
        for s in LAT:
            a, b = sorted((c + s * 0.40, c + s * 0.60))
            wedge(CH, a, b, fianco)
        wedge(CH, c - 0.60, c + 0.60, [(0.26, 18.30), (0.44, 18.30), (0.44, 18.86), (0.0, 19.16), (-0.1, 19.16), (-0.1, 19.02), (0.26, 18.80)])
        box(BU, c - 0.40, c + 0.40, 17.95, 18.95, -0.05, 0.008)


def corpo_torre():
    rnd = random.Random(1419)
    with torre():
        buchi = [finestra_arco(), finestra_alta(95.6, 7.98, 10.50, True), finestra_alta(281.5, 8.28, 10.55, False), finestrella(201.3, 14.68, 0.42, 0.60), finestrella(224.6, 8.93, 0.40, 0.42), porta_ponte(), porta_passaggio(), finestra_nord(),
                 arcatella(216.0, 3.08, 4.55, 0.56, BU), arcatella(14.0, 2.0, 4.0, 0.36, BU, 0.4, 0.12)]
        muro_tondo(TO, 0.0, ZM, buchi)
        muro_tondo(TI, FF - 0.1, 0.0, [arcatella(30.0, -2.0, -0.75, 0.45, LP)])
        # merli: tagliati nel muro, larghi uguali; qualcuno ha la sua feritoia
        for k in range(NM):
            a = TH(130.2 + 360 / NM * k)
            a0, a1 = a + 0.28, a + 2 * math.pi * RM / NM - 0.28
            z = ZT + rnd.uniform(-0.05, 0.05)
            blocco_tondo(TO, a0, a1, ZM - 0.02, z, -0.55, 0.0, 2, cima=LI)
            if k % 2 == 0:
                box(BU, (a0 + a1) / 2 - 0.035, (a0 + a1) / 2 + 0.035, ZM + 0.02, z - 0.28, -0.05, 0.006)
        feritoie()
        doccioni()
        # leone di pietra consumato sopra la porta del passaggio
        lathe(CH, TH(202.0), -0.12, 10.92, [(0.0, 0.05), (0.08, 0.20), (0.25, 0.26), (0.42, 0.22), (0.52, 0.10), (0.55, 0.0)], seg=8)
        for q in ((199, 157, -0.1, 1.5, 1, 0.92), (188, 176, 2.7, 4.6, 2, 0.35), (172, 156, 2.6, 4.1, 3, 0.85), (150, 136, 2.3, 4.0, 4, 0.8), (166, 150, 1.5, 2.6, 5, 0.3), (148, 138, 0.6, 1.2, 6, 0.6), (101, 84, 5.0, 7.7, 7, 0.7), (112, 104, 7.4, 8.4, 8, 0.6),
                  (72, 44, -0.1, 3.4, 9, 0.8), (66, 48, 3.8, 7.6, 10, 0.55), (46, 36, 8.5, 12.5, 11, 0.4), (236, 222, 4.6, 8.0, 12, 0.6), (246, 238, 5.0, 12.0, 13, 0.45), (262, 246, 0.6, 4.6, 14, 0.5), (300, 270, -0.1, 2.8, 15, 0.8), (344, 312, -0.1, 3.0, 16, 0.75),
                  (330, 318, 6.0, 12.0, 17, 0.4), (10, 350, 0.4, 4.6, 18, 0.6), (222, 208, 9.9, 11.8, 19, 0.35), (152, 143, 13.4, 15.8, 20, 0.7), (246, 228, 14.6, 16.6, 21, 0.4), (300, 284, 11.5, 14.5, 22, 0.4), (80, 66, 12.5, 15.5, 23, 0.45)):
            toppa(q[0], q[1], q[2], q[3], q[4], q[5])
        rappezzo(158.0, 124.6, 0.0, [(0.0, 0.4), (0.12, 1.5), (0.35, 1.9), (0.62, 2.35), (1.0, 2.5)], 31)
        rappezzo(112.4, 92.0, 0.0, [(0.0, 2.3), (0.5, 1.6), (1.0, 0.5)], 32)
        rappezzo(208.0, 192.0, 2.2, [(0.0, 3.0), (0.6, 3.3), (1.0, 2.9)], 33)
        for az in (74.7, 231.2, 295.5, 40.0, 335.0):
            striscia(MD, TH(az) + 0.1, rnd.uniform(11.0, 14.5), 17.5, 0.62, rnd, 0.02)
    # dentro il parapetto e tetto a terrazza, torretta della scala, tettoia
    r = raggio(ZM) - 0.55
    for za, zb in ((ZR, ZM),):
        pl = cerchio(r, 0, 360, 52)
        v = [kit.P(x, z, d) for z in (za, zb) for x, d in pl[:-1]]
        kit.add(TO, v, [[(i + 1) % 52, i, 52 + i, 52 + (i + 1) % 52] for i in range(52)])
        ve = [kit.P(x, zb, d) for q in (r, r + 0.56) for x, d in cerchio(q, 0, 360, 52)[:-1]]
        kit.add(LI, ve, [[i, (i + 1) % 52, 52 + (i + 1) % 52, 52 + i] for i in range(52)])
    piano(LA, cerchio(r + 0.02, 0, 360, 52)[:-1], [], ZR)
    a = math.radians(AZ - 192)
    lathe(TO, TX + 6.55 * math.sin(a), TD + 6.55 * math.cos(a), ZR, [(0.0, 1.05), (2.2, 1.05), (2.45, 0.92), (2.62, 0.55), (2.68, 0.0)], seg=16)
    q = AZ - 104                                           # tettoia di legno sul lato del ponte: un segmento di cerchio
    seg = cerchio(r - 0.02, q - 62, q + 62, 18)
    alto = lambda x, d: 19.35 - 0.10 * ((x - TX) * math.sin(math.radians(q)) + (d - TD) * math.cos(math.radians(q)))
    v = [kit.P(x, alto(x, d) + h, d) for h in (0.0, 0.14) for x, d in seg]
    n = len(seg)
    kit.add(LG, v, [list(range(n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    kit.add(CT, v[n:], [list(range(n))])
    for t in (0.06, 0.35, 0.65, 0.94):
        x, d = seg[0][0] + (seg[-1][0] - seg[0][0]) * t, seg[0][1] + (seg[-1][1] - seg[0][1]) * t
        tube(LG, (x, ZR, d), (x, alto(x, d), d), 0.07, seg=6)


# ---- passaggio e ponte ----------------------------------------------------------------------------------------------------------------------------------------
def passaggio():
    """camminamento di pietra fra la terrazza e la torre, su un arco solo."""
    d0, d1 = -5.56, -3.36
    c, r, zi = -3.94, 3.95, 2.65
    arco = [(c - r * math.cos(math.pi * k / 18), zi + r * math.sin(math.pi * k / 18)) for k in range(19)]
    prisma(FA, [(-8.6, zi - 0.35), (c - r, zi - 0.35)] + arco + [(c + r, zi - 0.35), (0.25, zi - 0.35), (0.25, 7.25), (-8.6, 7.25)], d0, d1)
    for a, b in ((d0, d0 + 0.32), (d1 - 0.32, d1)):
        box(FA, -7.95, 0.0, 7.2, 8.10, a, b)
        box(CO, -7.92, 0.0, 8.10, 8.22, a - 0.05, b + 0.05)
    box(PV, -8.0, 0.3, 7.2, 7.262, d0 + 0.3, d1 - 0.3)
    for k in range(16):                                    # ghiera
        t0, t1 = math.pi * (k + 0.05) / 16, math.pi * (k + 0.95) / 16
        for a, b in ((d1 - 0.05, d1 + 0.014), (d0 - 0.014, d0 + 0.05)):
            prisma(FA, [(c - q * math.cos(t), zi + q * math.sin(t)) for q, t in ((r, t0), (r + 0.38, t0), (r + 0.38, t1), (r, t1))], a, b)


def ponte():
    """ponte di legno scuro: due travi, tavolato, parapetti a croci di Sant'Andrea coi listelli."""
    (xa, da), (xb, db) = PONTE
    with faccia((xa, da), (xb, db)) as w:
        n = round(2 * w / 0.24)
        for k in range(n):
            x = -w + 2 * w * k / n
            box(LG, x + 0.012, x + 2 * w / n - 0.012, -0.10, 0.0, -0.98, 0.98)
        for s in LAT:
            box(LG, -w - 0.1, w + 0.35, -0.72, -0.34, s * 0.92 - 0.12, s * 0.92 + 0.12)
            box(LG, -w, w + 0.30, 0.93, 1.09, s * 0.98 - 0.13, s * 0.98 + 0.13)
            box(LG, -w, w + 0.20, -0.02, 0.10, s * 0.98 - 0.06, s * 0.98 + 0.06)
            m = 4
            for k in range(m + 1):
                x = -w + 0.10 + (2 * w - 0.1) * k / m
                box(LG, x - 0.08, x + 0.08, -0.72, 0.95, s * 0.98 - 0.08, s * 0.98 + 0.08)
                if k == m:
                    break
                y = x + (2 * w - 0.1) / m
                for za, zb in ((0.12, 0.90), (0.90, 0.12)):
                    v = [kit.P(q, z + h, s * 0.98 + e) for e in (-0.035, 0.035) for q, z, h in ((x, za, -0.06), (y, zb, -0.06), (y, zb, 0.06), (x, za, 0.06))]
                    kit.add(LG, v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [3, 2, 6, 7]])
                for j in range(1, 10):
                    q = x + (y - x) * j / 10
                    box(LG, q - 0.028, q + 0.028, 0.08, 0.94, s * 0.98 - 0.022, s * 0.98 - 0.004)
        box(MU, w - 0.35, w + 0.5, FF, -0.12, -1.35, 1.35)     # spalla di pietra sull'orlo


# ---- terrazza ----------------------------------------------------------------------------------------------------------------------------------------------
def testa(m):
    """faccia forata dai due archi, da x = 0 (spigolo verso la torre) a LX; m(x) porta x sull'ascissa della faccia."""
    q = [(0.0, -0.5)]
    for c in ARCHI:
        q += [(c - RA, -0.5)] + [(c - RA * math.cos(math.pi * k / 20), IMP + RA * math.sin(math.pi * k / 20)) for k in range(21)] + [(c + RA, -0.5)]
    q += [(LX, -0.5), (LX, PT), (0.0, PT)]
    prisma(FA, [(m(x), z) for x, z in q], -SP, 0.0)
    for c in ARCHI:
        for k in range(19):
            t0, t1 = math.pi * (k + 0.03) / 19, math.pi * (k + 0.97) / 19
            e = 0.52 if k % 2 else 0.44
            prisma(FA, [(m(c - a * math.cos(t)), IMP + a * math.sin(t)) for a, t in ((RA, t0), (RA + e, t0), (RA + e, t1), (RA, t1))], -0.1, 0.014)
        for s in LAT:                                      # cornicetta d'imposta che gira dentro l'arco
            x = c + s * RA
            for z0, z1, e in ((IMP - 0.20, IMP - 0.12, 0.05), (IMP - 0.12, IMP - 0.02, 0.10)):
                a, b = sorted((m(x - s * e), m(x + s * 0.3)))
                box(CO, a, b, z0, z1, -SP - 0.05, 0.02 + e * 0.5)
        for s in LAT:
            x = c + s * RA                                 # paracarro d'angolo
            lathe(CO, m(x + s * 0.12), 0.06, 0.0, [(0.0, 0.24), (0.55, 0.20), (0.72, 0.13), (0.78, 0.0)], seg=8)


def volte():
    r = RA + RI
    for i, c in enumerate(ARCHI):
        a = [(c - r * math.cos(math.pi * k / 18), IMP + r * math.sin(math.pi * k / 18)) for k in range(19)]
        v = [kit.P(x, z, d) for d in (LD + SP - 0.02, -SP + 0.02) for x, z in a]
        kit.add(VO, v, [[k, k + 1, 20 + k, 19 + k] for k in range(18)])
        for s in LAT:
            x = c + s * r
            y = {(0, -1): 1.2, (0, 1): (ARCHI[0] + ARCHI[1]) / 2, (1, -1): (ARCHI[0] + ARCHI[1]) / 2, (1, 1): x + 1.0}[(i, s)]
            box(VO, min(x, y), max(x, y), -0.5, IMP, LD + SP - 0.02, -SP + 0.02)
            for z0, z1, e in ((IMP - 0.20, IMP - 0.12, 0.05), (IMP - 0.12, IMP - 0.02, 0.10)):
                box(CO, min(x - s * e, x + s * 0.1), max(x - s * e, x + s * 0.1), z0, z1, LD + SP - 0.05, -SP + 0.05)
            box(PV, min(x, x - s * 0.62), max(x, x - s * 0.62), -0.3, 0.13, LD - 0.4, 0.4)
        for d in (-7.0, -14.5):                            # lampade appese in chiave
            tube(FE, (c, IMP + r, d), (c, IMP + r - 0.8, d), 0.012, seg=4)
            lathe(FE, c, d, IMP + r - 1.15, [(0.0, 0.10), (0.05, 0.16), (0.30, 0.13), (0.36, 0.02)], seg=7)


def balaustro(x, d, z0, z1):
    h = z1 - z0
    lathe(BA, x, d, z0, [(0.0, 0.085), (0.05 * h, 0.085), (0.10 * h, 0.05), (0.30 * h, 0.085), (0.44 * h, 0.045), (0.50 * h, 0.075), (0.56 * h, 0.045), (0.70 * h, 0.085), (0.90 * h, 0.05), (0.95 * h, 0.085), (h, 0.085)], seg=7)


def balaustrata(a, b, d=-0.20, passo=2.6):
    """balaustra a colonnine con un dado ogni due metri e mezzo, nel piano di lavoro corrente."""
    n = max(1, round((b - a) / passo))
    z0, z1 = PT + 0.16, PT + 0.74
    box(CO, a, b, PT - 0.02, z0, d - 0.17, d + 0.17)
    box(CO, a, b, z1, z1 + 0.09, d - 0.14, d + 0.14)
    box(CO, a, b, z1 + 0.09, z1 + 0.17, d - 0.20, d + 0.20)
    for k in range(n + 1):
        x = a + (b - a) * k / n
        x0, x1 = max(a, x - 0.15), min(b, x + 0.15)
        box(CO, x0, x1, z0 - 0.01, z1 + 0.01, d - 0.13, d + 0.13)
        if k < n:
            m = 8
            for j in range(m):
                y = x + 0.15 + ((b - a) / n - 0.30) * (j + 0.5) / m
                balaustro(y, d, z0, z1)
                if j % 2:
                    lontana(CO, rett(y - 0.11, y + 0.11, z0, z1), d - 0.05, d + 0.05)


def aquila(c, z, k=0.86):
    """insegne imperiali del 1582 sopra il pilone in mezzo ai due archi: aquila a due teste coronata con lo scudo sul petto."""
    q = lambda pts, s=1: [(c + s * x * k, z + y * k) for x, y in pts]
    nastro(CO, q([(0.0, 0.62), (0.0, 0.25), (0.0, -0.30), (0.0, -0.72)]), [0.34 * k, 0.86 * k, 0.80 * k, 0.24 * k], 0.0, 0.11)
    posa(CO, scultura.santi()["stemma_corona"], c, z - 0.02, 0.10, 0.50 * k)
    for s in LAT:
        for i, (l, g) in enumerate(((0.70, 62), (0.92, 82), (1.00, 101), (0.96, 119), (0.84, 137), (0.66, 155))):
            t = math.radians(g)                            # penne delle ali: aperte e piegate in giu
            pts = [(0.24 + l * u * math.sin(t), 0.30 + l * u * math.cos(t) - 0.12 * u * u + 0.16 * math.sin(math.pi * u)) for u in (0.0, 0.3, 0.6, 0.85, 1.0)]
            nastro(CO, q(pts, s), [w * k for w in (0.16, 0.22, 0.20, 0.15, 0.05)], 0.0, 0.135 - 0.012 * i)
        collo = curva(q([(0.10, 0.44), (0.21, 0.68), (0.27, 0.88), (0.42, 0.97)], s), 3)
        nastro(CO, collo, [(0.20 - 0.008 * i) * k for i in range(len(collo))], 0.0, 0.17)
        ball(CO, c + s * 0.41 * k, z + 0.97 * k, 0.09, 0.115 * k, seg=8)
        prisma(CO, q([(0.47, 1.04), (0.72, 0.90), (0.47, 0.90)], s), 0.02, 0.15)
        nastro(CO, q([(0.14, -0.50), (0.34, -0.74), (0.44, -0.92)], s), [0.15 * k, 0.11 * k, 0.05 * k], 0.0, 0.14)
        for a in (-0.11, 0.0, 0.11):
            nastro(CO, q([(0.43, -0.88), (0.45 + a, -1.04)], s), [0.06 * k, 0.03 * k], 0.0, 0.13)
    for i in range(5):
        x = (i - 2) * 0.13
        nastro(CO, q([(x * 0.4, -0.62), (x, -0.98), (x * 1.5, -1.26)]), [0.10 * k, 0.15 * k, 0.05 * k], 0.0, 0.12 - 0.012 * abs(i - 2))
    prisma(CO, q([(-0.17, 1.10), (0.17, 1.10), (0.25, 1.34), (0.14, 1.24), (0.08, 1.40), (0.0, 1.25), (-0.08, 1.40), (-0.14, 1.24), (-0.25, 1.34)]), 0.0, 0.16)
    box(CO, c - 1.05, c + 1.05, 7.60, 7.74, -0.3, 0.30)
    box(CO, c - 0.95, c + 0.95, 7.74, 8.40, -0.3, 0.02)
    box(CO, c - 1.05, c + 1.05, 8.40, 8.52, -0.45, 0.10)


def terrazza():
    testa(lambda x: x)
    with faccia((LX, LD), (0.0, LD)):
        m = lambda x: LX / 2 - x
        testa(m)
        aquila(m(sum(ARCHI) / 2), 6.02)
        # porta e finestra del corpo a sud
        c = m(22.4)
        box(LP, c - 0.72, c + 0.72, 0.0, 2.75, -0.1, 0.02)
        for k in (-0.36, 0.36):
            for z0, z1 in ((0.25, 1.05), (1.25, 2.55)):
                box(LG, c + k - 0.24, c + k + 0.24, z0, z1, 0.0, 0.035)
        anello(CO, rett(c - 0.72, c + 0.72, -0.02, 2.75), rett(c - 0.98, c + 0.98, -0.02, 3.0), [(0, -0.05), (0, 0.07), (0.5, 0.11), (1, 0.08), (1, -0.05)])
        corsa(CO, [(c - 1.02, 0.0), (c + 1.02, 0.0)], [(0.06, 3.05), (0.10, 3.10), (0.24, 3.22), (0.26, 3.32), (0.0, 3.40)], -0.1)
        c = m(26.2)
        box(VT, c - 0.42, c + 0.42, 3.55, 4.75, -0.1, 0.012)
        anello(CO, rett(c - 0.42, c + 0.42, 3.55, 4.75), rett(c - 0.60, c + 0.60, 3.38, 4.93), [(0, -0.05), (0, 0.05), (1, 0.05), (1, -0.05)])
        for k in (-0.21, 0.0, 0.21):
            tube(FE, (c + k, 3.55, 0.05), (c + k, 4.75, 0.05), 0.012, seg=4)
        for z in (3.9, 4.3):
            tube(FE, (c - 0.42, z, 0.05), (c + 0.42, z, 0.05), 0.012, seg=4)
    # faccia verso la torre, giù fino al fondo del fossato
    with nord(0.0, LD, 0.0) as u:
        vani = []
        for c, z0, zi, r in ((-17.2, 0.25, 3.0, 1.70), (-10.2, -1.70, 3.15, 1.95)):
            v = arco_vano(u(c), z0, zi, r, 14)
            vani.append((v, -1.1))
            anello(FA, v, arco_vano(u(c), z0 - 0.02, zi, r + 0.34, 14), [(0, -0.05), (0, 0.016), (1, 0.016), (1, -0.05)])
            solido(VO, arco_vano(u(c), z0, zi, r - 0.01, 14), [], -1.15, -1.085)
            box(LP, u(c) - 0.75, u(c) + 0.75, z0, z0 + 2.7, -1.12, -1.04)
            box(VT, u(c) - 0.62, u(c) + 0.62, z0 + 0.35, z0 + 2.55, -1.10, -1.02)
            box(LP, u(c) - 0.03, u(c) + 0.03, z0 + 0.2, z0 + 2.6, -1.10, -1.0)
            anello(CO, rett(u(c) - 0.75, u(c) + 0.75, z0, z0 + 2.7), rett(u(c) - 0.95, u(c) + 0.95, z0 - 0.02, z0 + 2.92), [(0, -1.15), (0, -1.0), (1, -1.0), (1, -1.15)])
            box(CO, u(c) - r - 0.1, u(c) + r + 0.1, z0 - 0.16, z0, -1.0, 0.10)
        solido(FA, rett(u(LD), u(0.0), FF - 0.1, PT), vani, -1.25, 0.0)
        w = u(0.0)
        balaustrata(u(-3.30), w)
        for a, b in ((u(LD), u(-5.6)),):
            box(FA, a, b, PT - 0.02, PT + 0.62, -0.40, -0.06)
            box(CO, a, b, PT + 0.62, PT + 0.72, -0.45, 0.0)
    corsa(CO, [(LX, LD), (0.0, LD), (0.0, 0.0), (LX, 0.0)], [(0.0, 7.24), (0.05, 7.29), (0.05, 7.36), (0.13, 7.45), (0.17, 7.50), (0.17, 7.57), (0.0, 7.60)], -0.3)
    balaustrata(0.0, SCALA[0] - 0.30)
    balaustrata(SCALA[1] + 0.30, LX - 0.02, passo=2.2)
    box(FA, LX - 0.05, LX + 0.15, -0.5, PT, LD, 0.0)
    with faccia((LX, LD), (0.0, LD)) as w:
        box(FA, -w, w, PT - 0.02, PT + 0.62, -0.40, -0.06)
        box(CO, -w, w, PT + 0.62, PT + 0.72, -0.45, 0.0)
    piano(PV, [(0.0, 0.0), (LX, 0.0), (LX, LD), (0.0, LD)], [], PT)
    arredo_terrazza()


def tenda(x0, x1, d0, d1, lungo_x=True):
    """pergola di ferro bruno coi teli chiari a onde."""
    z = PT + 2.55
    for x in (x0, x1):
        for d in (d0, d1):
            box(FE, x - 0.04, x + 0.04, PT, z, d - 0.04, d + 0.04)
    for x in (x0, x1):
        box(FE, x - 0.04, x + 0.04, z, z + 0.09, d0, d1)
    for d in (d0, d1):
        box(FE, x0, x1, z, z + 0.09, d - 0.04, d + 0.04)
    n = 6
    a, b = (x0, x1) if lungo_x else (d0, d1)
    for k in range(n):
        p = [(a + (b - a) * (k + t) / n, z + 0.05 - 0.16 * math.sin(math.pi * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        for h in (0.0, -0.025):
            v = [kit.P(q, y + h, e) if lungo_x else kit.P(e, y + h, q) for e in ((d0, d1) if lungo_x else (x0, x1)) for q, y in p]
            kit.add(TE, v, [[i, i + 1, 6 + i, 5 + i] for i in range(4)])


def vaso(x, d, k, seme, pianta=True):
    lathe(CT, x, d, PT, [(0.0, 0.18), (0.06, 0.20), (0.35, 0.33), (0.52, 0.34), (0.58, 0.30), (0.62, 0.35), (0.68, 0.34), (0.68, 0.27)], k, seg=10)
    if pianta:
        cespuglio(FO, x, d, PT + 0.62 * k, 0.45 * k, 0.85 * k, seme)


def arredo_terrazza():
    for x, d in ((1.0, -5.9), (6.4, -5.9), (11.8, -5.9), (17.2, -5.9)):      # fioriere lunghe che separano il passeggio dai tavoli
        for k in range(3):
            q = x + 1.35 * k
            lathe(CO, q + 0.45, d - 0.30, PT, [(0.0, 0.36), (0.04, 0.38), (0.46, 0.52), (0.50, 0.56), (0.58, 0.56), (0.58, 0.44)], seg=4 if k % 2 else 8)
            cespuglio(FO, q + 0.45, d - 0.30, PT + 0.45, 0.48, 0.62 + 0.22 * ((k + int(x)) % 3), int(x * 7) + k, 2 if k == 1 else 0)
    for q in ((0.9, 5.2, -11.6, -7.0), (0.9, 5.2, -16.4, -12.0), (0.9, 5.2, -20.8, -16.8), (5.6, 10.0, -20.8, -15.8), (10.4, 15.0, -20.8, -15.8), (15.4, 20.0, -20.8, -15.8), (15.4, 20.0, -13.0, -7.4), (20.8, 27.6, -13.4, -7.4), (20.8, 27.6, -20.6, -14.6)):
        tenda(*q)
    lathe(FA, 10.4, -11.0, PT, [(0.0, 1.45), (0.45, 1.45), (0.50, 1.50), (0.58, 1.50), (0.58, 1.25)], seg=18)
    cespuglio(FO, 10.4, -11.0, PT + 0.4, 1.35, 1.7, 77, 4)
    for x in (2.6, 8.0, 13.0, 18.4):                       # siepi in cassetta sul parapetto verso est e verso la torre
        siepe(FO, x - 1.9, LD + 0.32, x + 1.9, LD + 0.32, PT + 0.55, 0.42, 0.55, int(200 + x))
    siepe(FO, 0.30, -20.6, 0.30, -7.0, PT + 0.55, 0.42, 0.55, 300)
    box(FA, 27.7, 28.3, PT, PT + 2.7, -6.4, -5.8)          # pilastrino con la palla in fondo alla terrazza
    box(CO, 27.62, 28.38, PT + 2.7, PT + 2.84, -6.48, -5.72)
    lathe(CO, 28.0, -6.1, PT + 2.84, [(0.0, 0.24), (0.10, 0.12), (0.16, 0.12), (0.24, 0.20), (0.38, 0.23), (0.52, 0.17), (0.60, 0.0)], seg=10)
    for x, d, k, s in ((0.8, -1.0, 1.15, 401), (20.3, -0.95, 1.15, 402), (24.8, -0.95, 1.15, 403), (0.9, -6.6, 1.0, 404)):
        vaso(x, d, k, s)
    for x, d in ((3.0, -9.3), (3.0, -14.2), (7.8, -18.3), (12.7, -18.3), (17.7, -18.3), (17.7, -10.2), (24.0, -10.4), (24.0, -17.6)):
        lathe(LG, x, d, PT, [(0.0, 0.28), (0.03, 0.28), (0.05, 0.04), (0.70, 0.04), (0.71, 0.55), (0.75, 0.55), (0.75, 0.0)], seg=10)
        for s in LAT:
            box(LG, x + s * 0.95 - 0.22, x + s * 0.95 + 0.22, PT + 0.40, PT + 0.45, d - 0.22, d + 0.22)
            box(LG, x + s * 1.15 - 0.03, x + s * 1.15 + 0.03, PT + 0.40, PT + 0.92, d - 0.22, d + 0.22)
            for a in LAT:
                box(LG, x + s * 0.95 + a * 0.19 - 0.02, x + s * 0.95 + a * 0.19 + 0.02, PT, PT + 0.40, d - 0.20, d + 0.20)


def rampa(d, z, lungo, giu, n):
    """profilo a gradini (d, z) che scende verso chi guarda."""
    p, h = lungo / n, giu / n
    return [q for k in range(n) for q in ((d + p * k, z - h * k), (d + p * (k + 1), z - h * k))]


def scala_giardino():
    """scalone scoperto: venticinque gradini dalla terrazza a un pianerottolo, poi il resto fino a terra; parapetti pieni e, sul fianco, due arcate cieche."""
    x0, x1 = SCALA
    d2, d3 = S1 + SP1, S1 + SP1 + S2
    prof = rampa(0.0, PT, S1, PT - ZP, 25) + [(S1, ZP), (d2, ZP)] + rampa(d2, ZP, S2, ZP, 21) + [(d3, 0.0), (d3, -0.4), (0.0, -0.4)]
    puliti = [q for k, q in enumerate(prof) if math.dist(q, prof[k - 1]) > 1e-4]
    wedge(PV, x0 - 0.02, x1 + 0.02, puliti)
    cima = [(0.0, PT + 0.74), (0.5, PT + 0.74), (1.2, PT + 0.34), (S1, ZP + 0.86), (d2, ZP + 0.82), (d3 - 0.1, 0.92), (d3 + 0.45, 0.82)]
    for a, b in ((x0 - 0.32, x0), (x1, x1 + 0.32)):
        if a > x0:
            wedge(FA, a, b, [(0.0, -0.4)] + cima + [(d3 + 0.45, -0.4)])
        wedge(CO, a - 0.05, b + 0.05, cima + [(d, z + 0.10) for d, z in cima[::-1]])
        for d, z in ((S1 + 0.1, ZP + 0.92), (d3 + 0.2, 0.90)):
            box(CO, a - 0.07, b + 0.07, z - 0.05, z + 0.16, d - 0.24, d + 0.24)
    with nord(x0 - 0.32, 0.0, d3 + 0.45) as u:             # fianco verso il viale
        vani = []
        for c, zi, r in ((2.75, 3.35, 1.55), (6.75, 2.35, 1.25)):
            v = arco_vano(u(c), 0.0, zi, r, 12)
            vani.append((v, -0.29))
            anello(FA, v, arco_vano(u(c), -0.02, zi, r + 0.32, 12), [(0, -0.05), (0, 0.016), (1, 0.016), (1, -0.05)])
        solido(FA, [(u(0.0), -0.4)] + [(u(d), z) for d, z in cima] + [(u(d3 + 0.45), -0.4)], vani, -0.31, 0.0)


# ---- ingresso del viale -----------------------------------------------------------------------------------------------------------------------------------------
def pilastro(x, d, urna):
    """pilastro bugnato dell'ingresso monumentale; quello verso il giardino ha ancora l'urna."""
    z = 0.0
    box(FA, x - 0.62, x + 0.62, -0.4, 0.45, d - 0.62, d + 0.62)
    z = 0.45
    for k in range(6):
        box(FA, x - 0.53, x + 0.53, z + 0.03, z + 0.66, d - 0.53, d + 0.53)
        box(FA, x - 0.47, x + 0.47, z - 0.01, z + 0.04, d - 0.47, d + 0.47)
        z += 0.66
    giro = [(x - 0.53, d - 0.53), (x - 0.53, d + 0.53), (x + 0.53, d + 0.53), (x + 0.53, d - 0.53), (x - 0.53, d - 0.53)]
    if not urna:
        box(FA, x - 0.50, x + 0.44, z, z + 0.45, d - 0.50, d + 0.50)
        lathe(FE, x - 0.75, d + 0.2, 3.2, [(0.0, 0.03), (0.05, 0.11), (0.38, 0.17), (0.42, 0.20), (0.58, 0.04), (0.64, 0.0)], seg=6)
        tube(FE, (x - 0.5, 3.35, d + 0.2), (x - 0.75, 3.22, d + 0.2), 0.02, seg=4)
        return
    lastre = [(0.0, z), (0.05, z + 0.03), (0.05, z + 0.12), (0.14, z + 0.22), (0.20, z + 0.30), (0.20, z + 0.42), (0.0, z + 0.48)]
    for q in range(4):
        a, b = giro[q], giro[q + 1]
        with faccia(a, b) as w:
            corsa(CO, [(-w, 0.0), (w, 0.0)], lastre, -0.5)
    for q in giro[:4]:
        s, t = (1 if q[0] > x else -1), (1 if q[1] > d else -1)
        box(CO, min(q[0], q[0] + s * 0.20), max(q[0], q[0] + s * 0.20), z + 0.30, z + 0.42, min(q[1], q[1] + t * 0.20), max(q[1], q[1] + t * 0.20))
    z += 0.46
    box(CO, x - 0.42, x + 0.42, z, z + 0.16, d - 0.42, d + 0.42)
    lathe(CO, x, d, z + 0.16, [(0.0, 0.40), (0.05, 0.41), (0.12, 0.33), (0.20, 0.20), (0.24, 0.18), (0.29, 0.20), (0.40, 0.33), (0.54, 0.415), (0.62, 0.43), (0.64, 0.41), (0.86, 0.455), (1.02, 0.465), (1.04, 0.485), (1.18, 0.485), (1.20, 0.455),
                               (1.25, 0.44), (1.34, 0.27), (1.40, 0.155), (1.52, 0.125), (1.54, 0.155), (1.59, 0.15), (1.60, 0.10), (1.65, 0.145), (1.73, 0.165), (1.82, 0.125), (1.87, 0.0)], seg=20)
    b = z + 0.16
    for k in range(20):                                    # baccellature della coppa e greca sul collo
        t = 2 * math.pi * k / 20
        for z0, z1, r0, r1 in ((0.30, 0.44, 0.215, 0.355), (0.44, 0.62, 0.355, 0.425)):
            tube(CO, (x + r0 * math.cos(t), b + z0, d + r0 * math.sin(t)), (x + r1 * math.cos(t), b + z1, d + r1 * math.sin(t)), 0.032, 0.05, seg=5)
        ball(CO, x + 0.43 * math.cos(t), b + 0.625, d + 0.43 * math.sin(t), 0.05, seg=5)
        with attorno(x, d, t):
            prisma(CO, [(-0.05, b + 1.06), (0.05, b + 1.06), (0.05, b + 1.12), (-0.05, b + 1.12)] if k % 2 else [(-0.05, b + 1.10), (0.05, b + 1.10), (0.05, b + 1.16), (-0.05, b + 1.16)], 0.47, 0.505)


@contextmanager
def attorno(x, d, a):
    """piano di lavoro centrato su (x, d) e girato di a: per ripetere un pezzo attorno a un asse."""
    prima = scultura.volto(x, d, a)
    try:
        yield
    finally:
        kit.frame[:] = prima


def ingresso():
    pilastro(*PIL_S, True)
    pilastro(*PIL_N, False)
    with faccia((16.60, 0.05), (17.35, 4.4)) as w:         # muro del giardino col cancelletto lasciato aperto
        for a, b in ((-w, -0.75), (0.75, w)):
            box(MU, a, b, -0.4, 2.35, -0.2, 0.2)
            box(CO, a, b, 2.35, 2.46, -0.26, 0.26)
    with faccia((17.10, 1.42), (18.5, 1.10)) as w:
        for k in range(10):
            barra(FE, -w + 2 * w * k / 9, 0.0, 0.08, 2.05, 0.012)
        for z in (0.15, 1.1, 2.0):
            tube(FE, (-w, z, 0.0), (w, z, 0.0), 0.018, seg=4)
    es = esedra()
    corsa(MU, es, [(0.0, -0.4), (0.0, 3.05)], -0.40)
    corsa(CO, es, [(0.07, 3.05), (0.07, 3.18)], -0.47)
    q = [(0.05, 3.10), (0.62, 3.10), (0.50, 3.30), (0.33, 3.70), (0.18, 4.25), (0.05, 4.40)]     # voluta contro il pilastro
    x, d = PIL_S
    with faccia((x + 0.45, d + 0.30), (x + 1.45, d + 0.42)) as w:
        prisma(FA, [(-w + a, z) for a, z in q], -0.22, 0.18)
        nastro(CO, [(-w + a, z) for a, z in q[1:]], 0.13, -0.27, 0.23)
    # cortiletto fra il muro, l'esedra e la scala: chianche e verde
    x0 = SCALA[0] - 0.32
    piano(PV, [(16.6, 0.0), (x0, 0.0), (x0, es[-1][1])] + es[::-1][1:] + [(17.35, 4.4)], [], 0.03)
    siepe(FO, 17.5, 0.55, 19.6, 0.55, 0.0, 0.9, 1.5, 560, 2)
    for x, d, r, h, k in ((19.6, 3.3, 0.9, 2.6, 571), (18.7, 4.6, 0.8, 3.3, 572), (19.9, 5.6, 0.8, 3.6, 573), (19.4, 0.9, 1.0, 3.9, 574)):
        cespuglio(FO, x, d, 0.0, r, h, k, 9)
    siepe(FO, 24.9, 1.2, 24.9, 9.6, 0.0, 1.2, 3.4, 580, 3)     # dall'altra parte della scala
    siepe(FO, 24.8, 11.0, 24.8, 20.0, 0.0, 0.9, 1.5, 590, 1)


def esedra():
    """muro curvo dal pilastro alla scala: un quarto di cerchio che accompagna il marciapiede."""
    x0, x, d = SCALA[0] - 0.32, PIL_S[0] + 0.35, PIL_S[1] + 0.40
    r = x0 - x
    return [(x + r * math.sin(t), d + r * (1 - math.cos(t))) for t in (math.pi / 2 * k / 10 for k in range(11))][::-1]


# ---- fossato e giardino -----------------------------------------------------------------------------------------------------------------------------------------
def fossato():
    rnd = random.Random(41)
    # pareti: roccia tagliata, irregolare in basso; sopra, muretto
    pl = [(0.12, 0.04)] + cerchio(RF, F0, F1, 62) + [(-9.1, -19.0), (-7.3, -19.1), (-5.5, -19.2), (-3.55, -19.3)]
    dentro = lambda x, d, o: (x + (TX - x) * o / RF, d + (TD - d) * o / RF)
    quote = [FF - 0.1, -3.5, -2.7, -1.9, -1.1, -0.45, 0.0]
    v = []
    for i, (x, d) in enumerate(pl):
        for j, z in enumerate(quote):
            o = 0.0 if j == len(quote) - 1 or i in (0, len(pl) - 1) else rnd.uniform(-0.02, 0.34) * (1.0 if j < 5 else 0.4)
            q = dentro(x, d, o)
            v.append(kit.P(q[0], z + (rnd.uniform(-0.15, 0.15) if 0 < j < 6 else 0), q[1]))
    m = len(quote)
    kit.add(RO, v, [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(len(pl) - 1) for j in range(m - 1)])
    alto, basso = 1.45, 0.40
    tratti = [(cerchio(RF, F0, 46.0, 5), 0.45), (cerchio(RF, 46.0, 0.0, 8), alto), (cerchio(RF, 0.0, VARCO[1], 28), basso), (cerchio(RF, VARCO[0], F1, 5) + [(-9.1, -19.0), (-3.55, -19.3)], basso)]
    for q, h in tratti:
        corsa(MU, q, [(0.0, -0.35), (0.0, h)], -0.42)
        corsa(CO, q, [(0.05, h), (0.05, h + 0.10)], -0.47)
        if h < 1:
            meta = [(x + (x - TX) / RF * 0.21, d + (d - TD) / RF * 0.21) for x, d in q]
            ringhiera(meta, h + 0.10, 1.25 if h > 0.42 else 0.90)
    # fondo: prato e selciato attorno alla torre
    piano(VE, SCAVO, [], FF)
    piano(PS, cerchio(11.35, 0, 360, 40)[:-1], [cerchio(8.7, 0, 360, 30)[:-1]], FF + 0.03)
    piano(PS, [(-3.4, -12.8), (-0.05, -12.8), (-0.05, -7.6), (-6.0, -7.6), (-7.6, -10.6)], [], FF + 0.035)
    # scaletta fra la terrazza e il fossato
    n, d0, d1 = 23, -19.3, -12.7
    p, h = (d1 - d0) / n, FF / n
    prof = [(d0 - 0.05, FF - 0.1), (d0 - 0.05, 0.0)]
    for k in range(n):
        prof += [(d0 + p * (k + 1), h * k), (d0 + p * (k + 1), h * (k + 1))]
    wedge(PV, -3.22, -0.02, prof[:-1] + [(d1, FF - 0.1)])
    wedge(MU, -3.56, -3.20, [(d0, FF - 0.1), (d0, 0.95), (d0 + 0.8, 0.95), (d1 - 0.2, -3.30), (d1 + 0.2, -3.30), (d1 + 0.2, FF - 0.1)])
    wedge(CO, -3.61, -3.15, [(d0, 0.95), (d0 + 0.82, 0.95), (d1 - 0.18, -3.30), (d1 + 0.25, -3.30), (d1 + 0.25, -3.20), (d1 - 0.16, -3.20), (d0 + 0.86, 1.05), (d0, 1.05)])
    # rampicanti sul muro verso il viale e sotto la terrazza
    for k in range(11):
        a = 70 - 6.6 * k
        x, d = cerchio(RF - 0.95, a, a, 1)[0]
        cespuglio(FO, x, d, FF - 0.1, 0.62, rnd.uniform(3.4, 4.4), 620 + k)
        cespuglio(FO, x, d, rnd.uniform(-1.5, -0.9), rnd.uniform(0.70, 0.82), rnd.uniform(3.0, 4.1), 600 + k, 6 if k % 3 != 1 else 0)
    for k in range(5):
        cespuglio(FO, rnd.uniform(-1.2, -0.7), -0.9 - 1.6 * k, FF, 0.75, rnd.uniform(1.0, 1.9), 640 + k)
    for a, r, k in ((-60, 14.6, 1.0), (-95, 14.9, 1.3), (-128, 14.4, 0.9), (-150, 13.6, 1.1), (20, 14.2, 1.0), (-20, 14.8, 1.2)):
        x, d = cerchio(r, a, a, 1)[0]
        cespuglio(FO, x, d, FF - 0.1, 0.85 * k, 1.25 * k, 660 + int(a))


def giardino():
    # pavimento attorno allo scavo: nasconde lo scalino del terreno del gioco
    giro = [(3.35, 3.2)] + [q for q in cerchio(20.25, 66.0, -218.0, 48) if q[0] < 3.0] + [(3.35, -22.9)]
    piano(PV, giro, [SCAVO], 0.024)
    prato = CANC[0][:-1] + [(-20.8, -22.5)] + cerchio(RF + 0.44, -164.8, 6.5, 34)
    piano(VE, prato, [], 0.05)
    for pl in CANC:
        corsa(MU, pl if pl is CANC[1] else pl, [(0.17, -0.3), (0.17, 0.42)], -0.17)
        corsa(CO, pl, [(0.21, 0.42), (0.21, 0.50)], -0.21)
        ringhiera(pl, 0.50, 1.25, 0.14)
    for x, s in ((-18.4, -1), (-15.4, 1)):                 # cancello davanti al ponte, aperto contro l'inferriata
        box(FE, x - 0.05, x + 0.05, 0.0, 1.85, -22.55, -22.45)
        for k in range(1, 10):
            barra(FE, x + s * 0.15 * k, -22.28, 0.06, 1.70, 0.010)
        for z in (0.12, 0.90, 1.66):
            tube(FE, (x, z, -22.28), (x + s * 1.40, z, -22.28), 0.017, seg=4)
    siepe(FO, -39.4, -21.6, -21.5, -21.6, 0.0, 0.9, 1.35, 700)
    siepe(FO, -39.9, -20.4, -39.6, 10.4, 0.0, 0.9, 1.35, 740)
    siepe(FO, -38.0, 14.2, -24.4, 13.4, 0.0, 0.8, 1.25, 790)
    siepe(FO, -13.6, -22.0, -1.4, -22.0, 0.0, 0.5, 0.85, 830, 1)


# ---- collisioni -------------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def fascia(pl, z0, z1, a, b):
        """muro sottile lungo una linea: a, b = scostamenti (dentro positivo)."""
        s0, s1 = scultura.scosta(pl, a), scultura.scosta(pl, b)
        for i in range(len(pl) - 1):
            lastra(MU, [s0[i], s0[i + 1], s1[i + 1], s1[i]], z0, z1)

    def f():
        n = 22
        giri = [(FF, raggio(FF)), (0.0, raggio(0.0)), (ZM, raggio(ZM))]
        v = [kit.P(x, z, d) for z, r in giri for x, d in cerchio(r, 0, 360, n)[:-1]]
        kit.add(TO, v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [list(range(2 * n, 3 * n))])
        # terreno attorno allo scavo, fondo, pareti
        giro = [(3.35, 3.2)] + [q for q in cerchio(20.25, 66.0, -218.0, 26) if q[0] < 3.0] + [(3.35, -22.9)]
        buco = cerchio(RF, F0, F1, 22) + SCAVO[-5:]
        piano(PV, giro, [buco], 0.0)
        piano(VE, buco, [], FF)
        tratti = [([(0.1, 0.04)] + cerchio(RF, F0, 0.0, 6), 1.5), (cerchio(RF, 0.0, VARCO[1], 14), 1.4), (cerchio(RF, VARCO[0], F1, 3) + [(-9.1, -19.0), (-3.55, -19.3)], 1.4)]
        for q, h in tratti:
            fascia(q, FF, h, 0.0, -0.42)
        q = cerchio(RF, VARCO[1], VARCO[0], 1)
        fascia(q, FF, 0.0, 0.0, -0.5)
        for pl in CANC:
            for p0, p1 in zip(pl, pl[1:]):
                with faccia(p0, p1) as w:
                    box(MU, -w, w, -0.3, 1.75, -0.17, 0.17)
        # ponte
        with faccia(*PONTE) as w:
            box(LG, -w - 0.4, w + 0.5, -0.3, 0.0, -1.1, 1.1)
            for s in LAT:
                box(LG, -w - 0.2, w + 0.3, 0.0, 1.09, s * 0.98 - 0.12, s * 0.98 + 0.12)
        # passaggio
        c, r, zi, k_ = -3.94, 3.95, 2.65, 8
        for k in range(k_):
            x0, x1 = c - r + 2 * r * k / k_, c - r + 2 * r * (k + 1) / k_
            e = max(abs(x0 - c), abs(x1 - c))
            box(FA, x0 - (0.7 if k == 0 else 0), x1 + (0.2 if k == k_ - 1 else 0), zi + math.sqrt(max(0.0, r * r - min(e, r * 0.99) ** 2)), 7.262, -5.56, -3.36)
        for a, b in ((-5.56, -5.24), (-3.68, -3.36)):
            box(FA, -8.0, 0.0, 7.2, 8.22, a, b)
        # terrazza: piloni, volte a spicchi, pavimento, parapetti
        for x0, x1, z0 in ((0.0, ARCHI[0] - RA, FF), (ARCHI[0] + RA, ARCHI[1] - RA, -0.5), (ARCHI[1] + RA, LX, -0.5)):
            box(FA, x0, x1, z0, PT, LD, 0.0)
        for c in ARCHI:
            for k in range(8):
                x0, x1 = c - RA + 2 * RA * k / 8, c - RA + 2 * RA * (k + 1) / 8
                e = max(abs(x0 - c), abs(x1 - c)) / RA
                box(FA, x0, x1, IMP + RA * math.sqrt(max(0.0, 1 - min(e, 0.995) ** 2)), PT, LD, 0.0)
        for x0, x1, d0, d1 in ((0.0, SCALA[0], -0.40, 0.0), (SCALA[1], LX, -0.40, 0.0), (0.0, LX, LD, LD + 0.45), (0.0, 0.42, LD, -5.55), (0.0, 0.42, -3.37, 0.0)):
            box(CO, x0, x1, PT, PT + 0.95, d0, d1)
        for x in (1.0, 6.4, 11.8, 17.2):
            box(CT, x, x + 3.6, PT, PT + 1.0, -6.45, -5.9)
        box(FA, 9.1, 11.7, PT, PT + 0.6, -12.3, -9.7)
        # scale: piani inclinati fra i parapetti
        (x0, x1), d2, d3 = SCALA, S1 + SP1, S1 + SP1 + S2
        wedge(PV, x0, x1, [(-0.3, -0.4), (-0.3, PT), (0.4, PT), (S1 + 0.1, ZP), (d2 + 0.35, ZP), (d3 + 0.1, 0.0), (d3 + 0.1, -0.4)])
        for a, b in ((x0 - 0.32, x0), (x1, x1 + 0.32)):
            wedge(FA, a, b, [(0.0, -0.4), (0.0, PT + 0.9), (0.5, PT + 0.9), (S1, ZP + 1.0), (d2, ZP + 0.95), (d3 + 0.45, 0.95), (d3 + 0.45, -0.4)])
        es = esedra()[::2] + esedra()[-1:]
        fascia([p for k, p in enumerate(es) if k == 0 or p != es[k - 1]], -0.4, 3.1, 0.0, -0.4)
        wedge(PV, -3.22, -0.02, [(-19.6, FF), (-19.6, 0.0), (-19.2, 0.0), (-12.55, FF)])
        wedge(MU, -3.56, -3.20, [(-19.3, FF), (-19.3, 1.05), (-18.5, 1.05), (-12.6, -3.2), (-12.5, FF)])
        # pilastri, muro del giardino
        for (x, d), z in ((PIL_S, 7.0), (PIL_N, 4.9)):
            box(FA, x - 0.6, x + 0.6, -0.4, z, d - 0.6, d + 0.6)
        with faccia((16.60, 0.05), (17.35, 4.4)) as w:
            for a, b in ((-w, -0.75), (0.75, w)):
                box(MU, a, b, -0.4, 2.4, -0.2, 0.2)
    solo_urto(f)


def srotola(ob, nomi):
    """texture della muratura tonda: i corsi girano attorno alla torre senza salti (proiettata per assi, ai lati si stirerebbe)."""
    me = ob.data
    uv = me.uv_layers["UVMap"].data
    quali = {i for i, m in enumerate(me.materials) if m.name in nomi}
    giri = 14                                              # ripetizioni sul giro intero
    for p in me.polygons:
        if p.material_index not in quali or abs(p.normal.z) > 0.7:
            continue
        a0 = math.atan2(p.center.y, p.center.x)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a = math.atan2(co.y, co.x)
            a += 2 * math.pi * round((a0 - a) / (2 * math.pi))
            uv[li].uv = (a / (2 * math.pi) * giri, co.z / kit.TILE[TO])


def parete(c):
    """la roccia del fossato: dietro ha la terra, che nel modello non c'è, quindi il filtro delle facce nascoste non la giudica."""
    return c[2] < -0.02 and 15.9 < math.hypot(c[0], c[1]) < 17.3


def verso_dentro(ob):
    """la parete del fossato è una pelle sola: guarda sempre verso la torre."""
    m = ob.data.materials.find(RO)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.material_index == m and f.normal.x * f.calc_center_median().x + f.normal.y * f.calc_center_median().y > 0])
    bm.to_mesh(ob.data)
    bm.free()


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    corpo_torre()
    passaggio()
    ponte()
    terrazza()
    volte()
    scala_giardino()
    ingresso()
    fossato()
    giardino()
    masse()
    ob = kit.build(ID)
    srotola(ob, (TO, TK, TN))
    ob["lod1_min"] = 0.5
    ob["lod1_fermi"] = ",".join((TO, TI, TK, TN, FA, VO, PV, LA, RO, VE, MU))
    ob["lod1_via"] = ",".join((BA, SB, FI, MD))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9, tieni=parete))
    verso_dentro(ob)
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1419, {
        CO: rumore(0.10, 0.02), CH: rumore(0.05, 0.01), BA: rumore(0.08, 0.0), LA: rumore(0.08, 0.02), RO: rumore(0.22, 0.05), VE: rumore(0.16, 0.05), FO: rumore(0.34, 0.12), FI: rumore(0.18, 0.05), VT: rumore(0.05, 0.0), FE: rumore(0.06, 0.0), SB: rumore(0.02, 0.0),
        BU: rumore(0.02, 0.0), TE: rumore(0.03, 0.0), MD: rumore(0.12, 0.03), LI: rumore(0.16, 0.03), CT: rumore(0.07, 0.01)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, corsi, lungo, var, macchie, buchi, giunto, seme in ((TO, 14, 34, 0.022, 0.045, 260, 1.055, 5), (TK, 14, 34, 0.09, 0.14, 5200, 1.22, 6), (TN, 14, 34, 0.06, 0.12, 2600, 1.10, 12), (FA, 15, 40, 0.026, 0.075, 260, 0.90, 7), (VO, 15, 38, 0.036, 0.070, 220, 0.88, 8),
                                                                (MU, 11, 34, 0.050, 0.090, 420, 0.84, 9), (PV, 7, 62, 0.030, 0.050, 120, 0.84, 10), (PS, 8, 34, 0.070, 0.080, 260, 0.74, 11)):
        img[nome] = soleto.conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme)
    img[TI] = soleto.calce(TI, 0.075, 0.03)
    img[LG] = soleto.tavole(LG)
    img[LP] = soleto.tavole(LP)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
