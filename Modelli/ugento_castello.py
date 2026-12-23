"""
Castello di Ugento (Via Castello): torre angioina tonda, torre quadrata coi pinnacoli, bastione di levante con le due grandi logge del palazzo d'Amore,
cortile con la balconata sulle arcate bugnate, portone su Via Castello. Nel cortile si entra.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/ugento_castello.blend --python Modelli/ugento_castello.py [-- bozza]
    blender -b Modelli/ugento_castello.blend --python Tools/blender_landmark.py -- esporta

Misure: nove foto risolte con la pianta e le quote della Regione (Tools/sorgenti/ugento_castello/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri. Qui i punti in pianta sono (est, nord) dal centro di Ugento, come nel file del paese; z è la quota vera meno Q0 (il lastricato del cortile).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube  # noqa: E402
from nardo_teatro import contorno_arco, lontana, rett  # noqa: E402
from scultura import arco, muro_forato  # noqa: E402

ID = "ugento_castello"
XP, YP = -33.0, 117.0                                      # il punto del luogo, in pianta
Q0 = 103.4
FONDO = -6.0                                               # i muri scendono sotto le vie più basse
P_ = "ugca_"
CA, CR, CV, IG, IN, MO, TE, TR, LA, VE, FE, LG, BU, BL, BG, AI, FO, VS, TA, TN = (P_ + n for n in (
    "conci", "pietrame", "conci_vecchi", "intonaco_giallo", "intonaco", "modanature", "coppi", "terrazza", "lastre", "vetro", "ferro", "legno", "buio", "balaustri", "bugne",
    "aiuola", "foglie", "vaso", "cotto", "coppi_nuovi"))
kit.COLORS.update({
    CA: (0.82, 0.725, 0.555), CR: (0.75, 0.655, 0.49), CV: (0.50, 0.44, 0.35), IG: (0.89, 0.78, 0.60), IN: (0.86, 0.77, 0.62), MO: (0.86, 0.775, 0.62), TE: (0.58, 0.42, 0.32), TN: (0.76, 0.49, 0.36),
    TR: (0.76, 0.71, 0.61), LA: (0.82, 0.78, 0.70), VE: (0.20, 0.24, 0.27), FE: (0.20, 0.20, 0.21), LG: (0.25, 0.155, 0.10), BU: (0.07, 0.06, 0.05), BL: (0.85, 0.77, 0.62),
    BG: (0.78, 0.68, 0.51), AI: (0.33, 0.25, 0.18), FO: (0.40, 0.46, 0.28), VS: (0.30, 0.17, 0.12), TA: (0.62, 0.37, 0.26)})
kit.TILE.update({CA: 2.4, CR: 2.6, CV: 2.4, IG: 4.0, IN: 4.0, MO: 3.0, TE: 2.0, TN: 2.0, TR: 4.0, LA: 3.0, VE: 1.0, FE: 1.0, LG: 1.0, BU: 1.0, BL: 1.5, BG: 1.5, AI: 2.0, FO: 1.0, VS: 1.0, TA: 1.0})

# ---- punti misurati (est, nord) --------------------------------------------------------------------------------------------
T1, T2, T3, T4 = (-24.53, 105.68), (-24.55, 112.90), (-28.39, 112.99), (-28.40, 105.80)          # torre di levante
W, D, E, F, G = (-25.92, 112.92), (-26.21, 128.38), (-27.37, 129.74), (-32.93, 136.16), (-34.60, 136.55)   # muro delle logge e bastione
Q1, Q2, Q3, Q4 = (-81.82, 123.33), (-75.30, 123.40), (-75.15, 130.00), (-81.66, 130.61)          # torre quadrata
TT = (-83.65, 137.38)                                                                             # torre angioina
CA0, CC, CE = (-77.0, 84.3), (-81.8, 103.7), (-49.4, 107.4)                                       # cortile: capo sud, angolo, capo est
G0, G1, Y1 = (-51.98, 89.96), (-45.95, 92.27), (-33.70, 96.41)                                    # portone e casa gialla
G0I, G1I = (-54.18, 95.72), (-48.15, 98.03)                                                       # fondo dell'andito
R1, R2, R3, R4, R5 = (-20.6, 100.9), (-19.2, 101.9), (-18.7, 103.4), (-21.1, 107.3), (-24.54, 108.5)       # avancorpo di pietra
Z = lambda q: q - Q0
MURO, TORRE, QUAD, BAST, CORT = Z(119.4), Z(123.46), Z(122.8), Z(113.36), Z(116.6)
SC, MS = Z(110.5), 0.37                                    # dove comincia la scarpa e quanto esce per ogni metro
BALC = Z(108.86)                                           # piano della balconata


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def B(p):
    """dalla pianta del paese al piano di Blender: la facciata a levante guarda verso -y."""
    return (p[1] - YP, -(p[0] - XP))


def filo(p, q):
    """piano di lavoro sul muro p -> q (fuori è a destra andando da p a q): x si misura da p. Rende la lunghezza."""
    a, b = B(p), B(q)
    ln = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    kit.frame[:] = [a[0], a[1], ux, uy, uy, -ux]
    return ln


def sul(p, q, s, o=0.0):
    """punto della pianta a s metri da p verso q, spostato in fuori di o."""
    ln = math.dist(p, q)
    ex, ey = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln
    return (p[0] + ex * s + ey * o, p[1] + ey * s - ex * o)


def rientra(pianta, m):
    """contorno antiorario stretto di m metri: tetti e terrazze non arrivano a filo dei muri."""
    n, out = len(pianta), []
    for i in range(n):
        a, b, c = pianta[i - 1], pianta[i], pianta[(i + 1) % n]
        d1, d2 = math.dist(a, b), math.dist(b, c)
        n1, n2 = (-(b[1] - a[1]) / d1, (b[0] - a[0]) / d1), (-(c[1] - b[1]) / d2, (c[0] - b[0]) / d2)
        k = m / max(0.35, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
    return out


def piastra(mat, pianta, z0, z1):
    if mat == TR:
        pianta = rientra(antiorario(pianta), 0.2)
    kit.slab(mat, [B(p) for p in pianta], z0, z1)


def antiorario(p):
    return p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]


def foro(x0, x1, z0, z1, tondo=False):
    """vano rettangolare, o con l'arco a tutto sesto in cima se tondo."""
    if tondo:
        r = (x1 - x0) / 2
        return {"x": (x0, x1), "z": (z0, z1), "giro": contorno_arco((x0 + x1) / 2, r, z0, z1 - r, 10)}
    return {"x": (x0, x1), "z": (z0, z1), "giro": rett(x0, x1, z0, z1)}


def parete(mat, p, q, z0, z1, fori=(), sp=0.45):
    """muro con i vani veri. I vani uno sopra l'altro stanno nella stessa colonna. Lascia il piano di lavoro su p -> q."""
    ln, colonne = filo(p, q), []
    for f in sorted(fori, key=lambda f: f["x"][0]):
        a, b = f["x"]
        if colonne and a < colonne[-1][1]:
            colonne[-1][1] = max(b, colonne[-1][1])
            colonne[-1][2].append(f)
        else:
            colonne.append([a, b, [f]])
    estremi = [0.0] + [v for c in colonne for v in c[:2]] + [ln]
    for i, c in enumerate(colonne):                        # un margine di muro attorno al vano, senza toccare la colonna accanto
        c[0], c[1] = c[0] - min(0.25, (c[0] - estremi[2 * i]) / 2), c[1] + min(0.25, (estremi[2 * i + 3] - c[1]) / 2)
    x = 0.0
    for a, b, ff in colonne:
        a, b = max(a, 0.0), min(b, ln)
        if a > x + 1e-3:
            box(mat, x, a, z0, z1, -sp, 0.0)
        ff = sorted(ff, key=lambda f: f["z"][0])
        tagli = [z0] + [(f["z"][1] + g["z"][0]) / 2 for f, g in zip(ff, ff[1:])] + [z1]
        for f, za, zb in zip(ff, tagli, tagli[1:]):
            muro_forato(mat, a, b, za, zb, f["giro"], -sp, 0.0)
        x = b
    if x < ln - 1e-3:
        box(mat, x, ln, z0, z1, -sp, 0.0)
    return ln


def infisso(f, d=-0.28, ante=2, traverse=(0.62,), telaio=LG):
    """vetro scuro e telaio dentro un vano."""
    (x0, x1), (z0, z1) = f["x"], f["z"]
    prisma(VE, f["giro"], d - 0.06, d)
    t = 0.05
    for i in range(ante + 1):
        x = x0 + (x1 - x0) * i / ante
        x = min(max(x, x0 + t), x1 - t)
        box(telaio, x - t, x + t, z0, z1 if len(f["giro"]) == 4 or 0 < i < ante else z1 - (x1 - x0) / 2, d, d + 0.05)
    for k in (0.0, *traverse, 1.0):
        z = min(max(z0 + (z1 - z0) * k, z0 + t), z1 - t)
        if k < 1.0 or len(f["giro"]) == 4:
            box(telaio, x0, x1, z - t, z + t, d, d + 0.045)


def cornicetta(mat, x0, x1, z0, z1, t=0.16, e=0.05, soglia=True):
    """riquadro di pietra attorno a una finestra."""
    box(mat, x0 - t, x0, z0, z1 + t, -0.05, e)
    box(mat, x1, x1 + t, z0, z1 + t, -0.05, e)
    box(mat, x0, x1, z1, z1 + t, -0.05, e)
    if soglia:
        box(mat, x0 - t - 0.06, x1 + t + 0.06, z0 - 0.12, z0, -0.05, e + 0.08)


def edicola(x0, x1, z0, z1, cima, largo, d=0.0):
    """finestra del palazzo: stipiti doppi, fregio liscio e cornice sporgente retta da due mensole a voluta."""
    c = (x0 + x1) / 2
    t = min(0.42, (largo / 2 - (x1 - x0) / 2) * 0.55)
    for s in (-1, 1):
        a, b = sorted((c + s * (x1 - x0) / 2, c + s * ((x1 - x0) / 2 + t)))
        box(MO, a, b, z0, z1 + t, d - 0.05, d + 0.07)
        a, b = sorted((c + s * ((x1 - x0) / 2 + t * 0.55), c + s * ((x1 - x0) / 2 + t)))
        box(MO, a, b, z0, z1 + t, d, d + 0.12)
        m = c + s * ((x1 - x0) / 2 + t + 0.13)
        prof = [(d, cima - 0.95), (d + 0.10, cima - 0.92), (d + 0.12, cima - 0.70), (d + 0.24, cima - 0.42), (d + 0.27, cima - 0.24), (d, cima - 0.24)]
        kit.wedge(MO, m - 0.13, m + 0.13, prof)
    box(MO, x0, x1, z1, z1 + t, d - 0.05, d + 0.07)
    box(MO, x0 - t, x1 + t, z1 + t, cima - 0.24, d - 0.05, d + 0.04)
    for k, (h, e) in enumerate(((0.24, 0.16), (0.16, 0.26), (0.08, 0.34))):
        w = largo / 2 - 0.08 * (2 - k)
        box(MO, c - w, c + w, cima - h, cima - h + 0.081, d - 0.05, d + e)
    lontana(MO, rett(c - largo / 2, c + largo / 2, cima - 0.24, cima), d - 0.05, d + 0.32)


def fascia(mat, x0, x1, z, h=0.16, e=0.12):
    """cordolo che gira sul muro: tondo sopra un listello."""
    prof = [(-0.05, z - h), (e * 0.55, z - h), (e, z - h * 0.65), (e, z - h * 0.25), (e * 0.6, z), (-0.05, z)]
    kit.wedge(mat, x0, x1, prof)


def coronamento(mat, p, q, z, a=0.0, b=0.0, e=0.09, h=0.16, dietro=-0.5):
    """lastra di pietra in cima a un muro."""
    ln = filo(p, q)
    box(mat, -a, ln + b, z, z + h, dietro, e)


def balaustrata(x0, x1, z, d, alta=1.05, passo=0.27, capi=(True, True)):
    """zoccolo, balaustri a doppio bulbo, cimasa e pilastrini ai capi."""
    box(MO, x0, x1, z, z + 0.13, d - 0.13, d + 0.13)
    box(MO, x0, x1, z + alta - 0.17, z + alta, d - 0.17, d + 0.17)
    a, b = x0 + (0.26 if capi[0] else 0.0), x1 - (0.26 if capi[1] else 0.0)
    for c, x in ((capi[0], x0 + 0.13), (capi[1], x1 - 0.13)):
        if c:
            box(MO, x - 0.13, x + 0.13, z + 0.13, z + alta - 0.17, d - 0.12, d + 0.12)
    n, h = max(1, round((b - a) / passo)), alta - 0.30
    for i in range(n):
        x = a + (b - a) * (i + 0.5) / n
        lathe(BL, x, d, z + 0.13, [(0.0, 0.075), (0.07 * h, 0.075), (0.14 * h, 0.045), (0.36 * h, 0.092), (0.56 * h, 0.042), (0.78 * h, 0.075), (0.92 * h, 0.05), (h, 0.075)], seg=6)
        lontana(BL, rett(x - 0.065, x + 0.065, z + 0.13, z + alta - 0.17), d - 0.02, d + 0.02, fianchi=False)


def padiglione(x0, x1, y0, y1, z0, zc, mat=TE):
    """tetto a padiglione di coppi, colmo sul lato lungo."""
    dx, dy = x1 - x0, y1 - y0
    m = min(dx, dy) / 2 * 0.98
    a, b = ((x0 + dx / 2, y0 + m), (x0 + dx / 2, y1 - m)) if dy >= dx else ((x0 + m, y0 + dy / 2), (x1 - m, y0 + dy / 2))
    v = [(*B(p), z0) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] + [(*B(a), zc), (*B(b), zc)]
    if dy >= dx:
        f = [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]]
    else:
        f = [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]]
    kit.add(mat, v, f + [[3, 2, 1, 0]])


def giro_muri(mat, pianta, z0, z1, fori=None, salta=(), cima=MO, sp=0.45):
    """muri lungo un contorno antiorario: fori = {lato: [vani]}; salta = lati senza muro (contro un altro corpo)."""
    n = len(pianta)
    for i in range(n):
        if i in salta:
            continue
        p, q = pianta[i], pianta[(i + 1) % n]
        parete(mat, p, q, z0, z1, (fori or {}).get(i, ()), sp)
        for f in (fori or {}).get(i, ()):
            infisso(f)
            if len(f["giro"]) == 4:
                cornicetta(MO, *f["x"], *f["z"], t=0.13, e=0.04)
        if cima:
            coronamento(cima, p, q, z1, e=0.08, h=0.13)


# ---- levante: torre, logge, bastione -----------------------------------------------------------------------------------------
def torre_levante():
    alta, bassa = foro(3.05, 3.98, Z(119.2), Z(120.95)), foro(2.54, 3.40, Z(114.0), Z(115.05))
    feri = foro(4.50, 4.68, Z(108.7), Z(109.45), True)
    parete(CA, T1, T2, FONDO, TORRE, (alta, bassa, feri))
    infisso(alta), infisso(bassa, traverse=())
    prisma(BU, feri["giro"], -0.40, -0.30)
    # finestra di sopra: stipiti a bugne, tettuccio e davanzale su tre mensole
    for x in (2.62, 4.18):
        box(MO, x, x + 0.22, Z(119.2), Z(121.55), -0.05, 0.09)
        for k in range(6):
            box(MO, x - 0.03, x + 0.25, Z(119.28) + 0.38 * k, Z(119.28) + 0.38 * k + 0.24, 0.0, 0.13)
    box(MO, 2.84, 4.18, Z(120.95), Z(121.15), -0.05, 0.08)
    box(MO, 2.55, 4.48, Z(121.55), Z(121.95), -0.05, 0.07)
    for k, (e, h) in enumerate(((0.16, 0.12), (0.28, 0.12), (0.38, 0.12))):
        box(MO, 3.32 - 1.05 - 0.05 * k, 3.32 + 1.12 + 0.05 * k, Z(121.95) + 0.12 * k, Z(121.95) + 0.12 * k + h, -0.05, e)
    box(MO, 1.95, 4.68, Z(118.86), Z(119.0), -0.05, 0.62)
    box(MO, 2.02, 4.61, Z(118.72), Z(118.87), -0.05, 0.54)
    for x in (2.42, 3.32, 4.22):
        kit.wedge(MO, x - 0.14, x + 0.14, [(0.0, Z(117.95)), (0.12, Z(117.98)), (0.18, Z(118.25)), (0.38, Z(118.42)), (0.46, Z(118.73)), (0.0, Z(118.73))])
    tube(FE, (3.05, Z(119.75), -0.05), (3.98, Z(119.75), -0.05), 0.02, seg=4)
    for k in range(7):
        x = 3.12 + 0.13 * k
        tube(FE, (x, Z(119.2), -0.05), (x, Z(119.75), -0.05), 0.012, seg=4)
    # arco murato attorno alla finestra di sotto
    arco(MO, 2.86, Z(115.62), 1.24, 1.24, 0.20, -0.05, 0.10, n=14)
    arco(MO, 2.86, Z(115.62), 1.02, 1.02, 0.12, -0.05, 0.05, n=14)
    for x in (1.62, 3.90):
        box(MO, x, x + 0.20, Z(115.50), Z(115.62), -0.05, 0.13)
    box(MO, 1.70, 1.84, Z(114.2), Z(115.5), -0.05, 0.05)
    cornicetta(MO, *bassa["x"], *bassa["z"], t=0.10, e=0.03)
    nord = foro(0.95, 1.65, Z(119.7), Z(120.9))
    parete(CA, T2, T3, FONDO, TORRE, (nord,))
    infisso(nord, traverse=())
    parete(CA, T3, T4, Z(112.0), TORRE)
    sud = foro(1.52, 2.24, Z(120.16), Z(121.25))
    parete(CA, T4, T1, FONDO, TORRE, (sud,))
    infisso(sud, ante=1, traverse=())
    cornicetta(MO, *sud["x"], *sud["z"])
    piastra(TR, (T1, T2, T3, T4), TORRE - 0.4, TORRE - 0.25)
    for a, b in ((T1, T2), (T2, T3), (T3, T4), (T4, T1)):
        coronamento(MO, a, b, TORRE, e=0.05, h=0.10)


def scarpa(p, q, s0, s1, vani, fondo=FONDO):
    """faccia inclinata sotto il muro p -> q: s0(h), s1(h) = estremi a h metri sotto l'inizio; vani = [(x0, x1, z)] tagliati a piombo fino a z."""
    filo(p, q)
    h = SC - fondo
    pt = lambda s, z: kit.P(s, z, MS * (SC - z))
    if not vani:
        kit.add(CR, [pt(s0(0), SC), pt(s1(0), SC), pt(s1(h), fondo), pt(s0(h), fondo)], [[3, 2, 1, 0]])
        return
    (a, b, z), = vani
    g = SC - z
    v = [pt(s0(0), SC), pt(a, SC), pt(b, SC), pt(s1(0), SC), pt(s0(g), z), pt(a, z), pt(b, z), pt(s1(g), z), pt(s0(h), fondo), pt(s1(h), fondo)]
    kit.add(CR, v, [[4, 5, 1, 0], [6, 7, 3, 2], [8, 9, 7, 6, 5, 4]])
    v = [kit.P(a, SC, 0), kit.P(a, z, 0), pt(a, z), kit.P(b, SC, 0), kit.P(b, z, 0), pt(b, z)]
    kit.add(CR, v, [[0, 2, 1], [3, 4, 5], [1, 2, 5, 4]])


def levante():
    """muro delle due logge, bastione e scarpa."""
    zs = Z(111.95)
    logge = [foro(1.67, 6.55, zs, Z(115.35) + 2.44, True), foro(9.41, 14.27, zs, Z(115.31) + 2.43, True)]
    fin, finestrone = foro(2.70, 3.85, Z(110.5), Z(111.47), True), foro(10.72, 11.95, Z(107.3), Z(111.2), True)
    ln = filo(W, D)
    # le logge sono profonde 1,30: il muro sopra il cordolo è spesso quanto loro
    parete(CA, W, D, zs, MURO, logge, sp=1.30)
    parete(CA, W, D, FONDO, zs, (fin, finestrone), sp=0.6)
    prisma(BU, fin["giro"], -0.60, -0.50)
    infisso(foro(10.72, 11.95, Z(107.3), Z(109.75)), d=-0.45, traverse=(0.0,))
    box(CA, 10.72, 11.95, Z(109.75), Z(111.2), -0.60, -0.45)
    porte = ((3.32, 4.90, Z(115.45), 3.15), (11.05, 12.55, Z(115.12), 2.62))
    for (x0, x1, zt, largo), f in zip(porte, logge):
        a, b = f["x"]
        v = foro(x0, x1, Z(112.05), zt)
        muro_forato(CA, a - 0.2, b + 0.2, zs - 0.1, f["z"][1] + 0.2, v["giro"], -1.75, -1.30)
        infisso(v, d=-1.55, traverse=(0.66,))
        edicola(x0, x1, Z(112.05), zt, zt + 1.05, largo + 0.2, d=-1.30)
        box(TR, a, b, zs - 0.3, zs + 0.02, -1.4, -0.02)
        balaustrata(a, b, zs + 0.02, -0.16, alta=0.86, capi=(False, False))
        c, r = (a + b) / 2, (b - a) / 2
        arco(MO, c, f["z"][1] - r, r + 0.17, r + 0.17, 0.17, -0.05, 0.07, n=20)
        for x in (a, b):
            box(MO, x - 0.22, x + 0.16 if x == b else x + 0.05, f["z"][1] - r - 0.20, f["z"][1] - r, -1.2, 0.13)
    filo(W, D)
    fascia(MO, 0.0, ln + 0.05, zs)
    coronamento(MO, W, D, MURO, b=0.05, h=0.16, dietro=-1.0)
    lu = parete(CA, D, E, FONDO, MURO, sp=0.75)
    coronamento(MO, D, E, MURO, h=0.16, dietro=-0.8)
    parete(CA, E, sul(D, E, lu - 0.1, -1.6), Z(112.0), MURO - 0.2)
    # bastione: il lato lungo è sulla stessa linea dello smusso
    lf = math.dist(E, F)
    v = foro(3.15, 3.92, Z(109.3), Z(110.45))
    parete(CA, E, F, FONDO, BAST, (v,), sp=0.7)
    prisma(BU, v["giro"], -0.7, -0.6)
    infisso(v, d=-0.5, ante=1, traverse=())
    fascia(MO, -lu, lf + 0.06, zs)
    coronamento(MO, E, F, BAST, b=0.05, e=0.10)
    lg = parete(CA, F, G, FONDO, BAST, sp=0.7)
    fascia(MO, 0.0, lg, zs)
    coronamento(MO, F, G, BAST, e=0.10)
    parete(CA, G, sul(F, G, lg, -3.0), Z(111.0), BAST)
    # scarpa: gli spigoli stanno sull'incontro dei due piani inclinati
    def spigolo(p, q, r):
        """quanto avanza lungo p -> q lo spigolo in q, per ogni metro di sporgenza, quando il muro gira verso r."""
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        b = math.atan2(r[1] - q[1], r[0] - q[0])
        return math.tan(((b - a + math.pi) % (2 * math.pi) - math.pi) / 2)
    kd, kf = spigolo(W, D, E), spigolo(D, F, G)
    ld = math.dist(D, F)
    scarpa(W, D, lambda h: 1.58 - 0.30 * h, lambda h: ln + kd * MS * h, [(10.72, 11.95, Z(107.3))])
    scarpa(D, F, lambda h: -kd * MS * h, lambda h: ld + kf * MS * h, [(lu + 3.15, lu + 3.92, Z(109.3))])
    scarpa(F, G, lambda h: -kf * MS * h, lambda h: lg, [])
    for p, q, s in ((W, D, lambda h: 1.58 - 0.30 * h), (F, G, lambda h: lg)):          # le due testate
        filo(p, q)
        h = SC - FONDO
        kit.add(CR, [kit.P(s(0), SC, 0), kit.P(s(h), FONDO, 0), kit.P(s(h), FONDO, MS * h)], [[0, 1, 2]])


# ---- tramontana e giardino ---------------------------------------------------------------------------------------------------
N1, N2, N3, N4, N5 = (-39.2, 137.4), (-44.8, 140.3), (-52.9, 140.4), (-64.7, 139.7), (-69.1, 137.35)
N6, N8, N9 = (-75.5, 135.75), (-75.6, 137.2), (-81.40, 136.05)
M1, M2, M3, M4, M5, M6, M7, M8 = (-28.3, 129.0), (-36.9, 129.3), (-45.2, 129.4), (-49.1, 129.2), (-49.3, 132.7), (-63.5, 132.9), (-64.0, 131.7), (-69.1, 131.1)


def tramontana():
    """ala bassa sul fossato, i due corpi verso la torre tonda e l'arco rampante."""
    zt = Z(112.35)
    lunghi = lambda *c: [foro(x - 0.5, x + 0.5, Z(106.3), Z(108.5)) for x in c]
    giro_muri(CA, [G, N1, N2, N3, N4, N5], FONDO, zt, {1: lunghi(1.6, 4.6), 2: lunghi(2.0, 5.4), 3: lunghi(2.5, 6.0, 9.4)}, salta=(5,))
    for p, q in ((G, N1), (N1, N2), (N2, N3), (N3, N4)):
        ln = filo(p, q)
        fascia(MO, 0.0, ln, Z(108.95), h=0.14, e=0.10)
    piastra(TR, [E, F, G, N1, N2, N3, N4, N5, M8, M7, M6, M5, M4, M3, M2, M1], zt - 0.55, zt - 0.4)
    # corpo con la finestra sopra l'arcone
    v, av = foro(1.95, 2.78, Z(113.15), Z(114.80)), foro(2.55, 6.0, Z(103.5), Z(110.6), True)
    giro_muri(CA, [N5, N6, (-75.4, 131.0), M8], FONDO, Z(117.5), {0: [v]}, salta=(2,))
    ln = filo(N5, N6)
    prisma(CR, av["giro"], -0.02, 0.012)
    arco(MO, 4.275, Z(110.6) - 1.725, 1.93, 1.93, 0.2, -0.05, 0.05, n=16)
    fascia(MO, 0.0, ln, Z(111.65), h=0.14, e=0.09)
    piastra(TR, [N5, N6, (-75.4, 131.0), M8], Z(117.0), Z(117.1))
    # corpo intonacato sulla terrazza
    b = [(-66.6, 133.0), (-63.4, 133.0), (-63.4, 138.2), (-66.6, 138.2)]
    giro_muri(IN, b, Z(111.5), Z(114.3), {2: [foro(1.3, 1.75, Z(113.2), Z(113.75))], 3: [foro(1.5, 1.95, Z(113.1), Z(113.8))]}, salta=(0,))
    piastra(TR, b, Z(114.0), Z(114.1))
    # corpo sopra la torre tonda
    v = foro(1.70, 2.62, Z(113.2), Z(114.9))
    giro_muri(CA, [N8, N9, Q4, Q3], FONDO, Z(118.5), {1: [v]}, salta=(2, 3))
    piastra(TR, [N8, N9, Q4, Q3], Z(118.0), Z(118.1))
    # arco rampante sopra il fossato
    filo(sul(N3, N4, 11.0), sul(N3, N4, 11.0, 9.0))
    sotto = [(6.4 * (1 - math.cos(math.pi / 2 * k / 8)), Z(104.6) + 4.6 * math.cos(math.pi / 2 * k / 8) ** 0.8) for k in range(9)]
    sotto = [(6.4 * math.sin(math.pi / 2 * k / 8), Z(105.0) + 4.3 * math.cos(math.pi / 2 * k / 8)) for k in range(9)]
    sopra = [(9.0, Z(106.9)), (7.9, Z(107.3)), (3.0, Z(110.9)), (0.0, Z(111.1))]
    pts = sotto + [(6.4, FONDO), (9.0, FONDO)] + sopra
    prisma(CR, pts, -0.7, 0.7)
    for (xa, za), (xb, zb) in zip(sopra, sopra[1:]):
        prisma(MO, [(xb, zb), (xa, za), (xa, za + 0.12), (xb, zb + 0.12)], -0.76, 0.76)


def torre_angioina():
    kit.set_origin()
    x, d = B(TT)[0], -B(TT)[1]
    r0, rs, r1 = 3.95 + 0.21 * (Z(108.3) - FONDO), 3.95, 3.82
    n = 40
    lathe(CR, x, d, FONDO, [(0.0, r0), (Z(108.25) - FONDO, rs), (Z(111.75) - FONDO, r1), (Z(112.0) - FONDO, r1)], seg=n)
    lathe(MO, x, d, Z(108.2), [(0.0, rs - 0.1), (0.02, rs + 0.10), (0.10, rs + 0.14), (0.18, rs + 0.10), (0.22, rs - 0.1)], seg=n)
    lathe(CA, x, d, Z(112.0), [(0.0, r1 - 0.2), (0.0, r1 + 0.24), (0.92, r1 + 0.24), (0.92, r1 - 0.25), (0.35, r1 - 0.25), (0.35, 0.0)], seg=n)
    lathe(MO, x, d, Z(112.92), [(0.0, r1 - 0.28), (0.0, r1 + 0.31), (0.09, r1 + 0.34), (0.18, r1 + 0.30), (0.18, r1 - 0.28)], seg=n)
    prima = kit.frame[:]
    for k in range(52):                                    # beccatelli
        a = 2 * math.pi * k / 52
        c, s = math.cos(a), math.sin(a)
        ox, oy = kit.P(x, 0, d)[:2]
        kit.frame[:] = [ox + c * (r1 - 0.1), oy + s * (r1 - 0.1), -s, c, c, s]
        kit.wedge(MO, -0.11, 0.11, [(0.0, Z(111.62)), (0.16, Z(111.66)), (0.22, Z(111.80)), (0.33, Z(111.86)), (0.34, Z(112.01)), (0.0, Z(112.01))])
        kit.frame[:] = prima


def pinnacolo(p, z, alto):
    x, y = B(p)
    kit.set_origin()
    h = 0.32 * alto
    v = [(x + a * r, y + b * r, z + k) for k, r in ((0.0, h), (0.22 * alto, h), (0.42 * alto, 0.55 * h), (0.75 * alto, 0.24 * h), (alto, 0.02)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(4) for k in range(4)]
    kit.add(MO, v, f + [[3, 2, 1, 0], [16, 17, 18, 19]])


def torre_quadrata():
    lati = [(Q1, Q2, ()), (Q2, Q3, ()), (Q3, Q4, ())]
    fov = foro(2.22, 3.14, Z(119.45), Z(120.95))
    fob = foro(2.2, 2.7, Z(109.0), Z(109.6))
    for p, q, ff in lati:
        parete(CA, p, q, Z(112.0), QUAD, ff)
    parete(CA, Q4, Q1, FONDO, QUAD, (fov, fob))
    infisso(fov, ante=1), infisso(fob, ante=1, traverse=())
    for p, q in ((Q1, Q2), (Q2, Q3), (Q3, Q4), (Q4, Q1)):
        ln = filo(p, q)
        n = round(ln / 0.42)
        for i in range(n):                                 # due file sfalsate di dadi sotto la cornice
            x = ln * (i + 0.5) / n
            box(MO, x - 0.10, x + 0.10, Z(122.05), Z(122.27), -0.05, 0.10)
            box(MO, x + 0.11, min(ln, x + 0.31), Z(122.27), Z(122.49), -0.05, 0.16)
        lontana(MO, rett(0, ln, Z(122.05), Z(122.49)), -0.05, 0.10)
        box(MO, -0.18, ln + 0.18, Z(122.49), Z(122.66), -0.5, 0.18)
        box(MO, -0.24, ln + 0.24, Z(122.66), QUAD, -0.5, 0.24)
    piastra(TR, (Q1, Q2, Q3, Q4), QUAD - 0.6, QUAD - 0.45)
    for p, h in ((Q4, 1.35), (Q1, 0.95), (Q3, 0.95), (Q2, 0.95)):
        pinnacolo(p, QUAD, h)


def giardino():
    """lato di ponente: muro alto a gradoni, portico sul giardino col corpo in testa, testata con la finestra a tettuccio."""
    a, b, c = Q1, (-81.5, 112.0), (-84.27, 123.21)
    alta = foro(4.7, 5.7, Z(113.4), Z(115.6))
    parete(CA, a, b, FONDO, MURO + 0.3, (alta,))
    infisso(alta)
    coronamento(MO, a, b, MURO + 0.3)
    # testata dell'ala: guarda a tramontana
    e = (-87.4, 112.0)
    v = foro(2.62, 3.66, Z(112.85), Z(114.85))
    parete(CA, b, e, FONDO, Z(118.9), (v,))
    infisso(v)
    edicola(2.62, 3.66, Z(112.85), Z(114.85), Z(115.9), 2.75)
    balaustrata(2.45, 3.85, Z(112.5), 0.22, alta=0.75)
    box(MO, 2.35, 3.95, Z(112.36), Z(112.5), -0.05, 0.42)
    coronamento(MO, b, e, Z(118.9))
    # portico
    f = (-84.27, 112.02)
    ln = math.dist(c, f)
    archi = [foro(x - 1.12, x + 1.12, Z(105.7), Z(111.55), True) for x in (1.85, 4.55, 7.25, 9.75)]
    archi[3] = foro(8.80, 10.75, Z(105.7), Z(111.45), True)
    parete(CA, c, f, FONDO, Z(112.95), archi, sp=0.6)
    for q in archi:
        (x0, x1), zc = q["x"], q["z"][1]
        r = (x1 - x0) / 2
        arco(MO, (x0 + x1) / 2, zc - r, r + 0.13, r + 0.13, 0.13, -0.05, 0.05, n=14)
        for x in (x0, x1):
            box(MO, x - 0.13, x + 0.13, zc - r - 0.16, zc - r, -0.5, 0.08)
    n = round(ln / 0.38)
    for i in range(n):
        x = ln * (i + 0.5) / n
        box(MO, x - 0.09, x + 0.09, Z(112.28), Z(112.52), -0.05, 0.14)
    lontana(MO, rett(0, ln, Z(112.28), Z(112.52)), -0.05, 0.12)
    box(MO, 0.0, ln, Z(112.52), Z(112.68), -0.05, 0.20)
    coronamento(MO, c, f, Z(112.95), e=0.12, h=0.12)
    piastra(TR, [a, c, f, b], Z(112.2), Z(112.35))
    piastra(LA, [a, (-84.1, 123.1), (-84.1, 112.02), b], 0.0, Z(105.7))
    # corpo in testa al portico, più alto
    nord = [Q1, c]
    lp = parete(CA, *nord, FONDO, Z(116.35))
    fascia(MO, 0.0, lp + 0.1, Z(111.2), h=0.18, e=0.10)
    coronamento(MO, *nord, Z(116.35), b=0.1)
    fin = [foro(0.45, 0.92, Z(113.15), Z(114.15)), foro(1.75, 2.22, Z(113.15), Z(114.15))]
    g = (-84.27, 123.21 - 3.55)
    parete(CA, c, g, Z(112.95), Z(116.35), fin)
    for q in fin:
        infisso(q, ante=1, traverse=())
    coronamento(MO, c, g, Z(116.35))
    parete(CA, g, (-81.75, 119.66), Z(112.3), Z(116.35))
    coronamento(MO, g, (-81.75, 119.66), Z(116.35))
    piastra(TR, [Q1, c, g, (-81.75, 119.66)], Z(115.9), Z(116.0))
    pinnacolo(c, Z(116.45), 0.85)
    pinnacolo(g, Z(116.45), 0.75)


# ---- cortile -----------------------------------------------------------------------------------------------------------------
def pilastro(x, z1, largo=0.62, d0=0.0, d1=0.52):
    """pilastro bugnato delle arcate: zoccolo liscio, bugne a coppie, capitello a fasce."""
    m = largo / 2
    box(CA, x - m, x + m, -0.2, z1 - 0.3, d0 - 0.05, d1)
    box(MO, x - m - 0.09, x + m + 0.09, -0.2, 0.86, d0, d1 + 0.09)
    box(MO, x - m - 0.13, x + m + 0.13, 0.86, 0.98, d0, d1 + 0.13)
    z = 1.08
    while z + 0.22 < z1 - 0.34:
        box(BG, x - m - 0.045, x + m + 0.045, z, z + 0.19, d0, d1 + 0.055)
        z += 0.285
    for h, e in ((0.30, 0.05), (0.20, 0.10), (0.09, 0.16)):
        box(MO, x - m - e, x + m + e, z1 - h, z1 - h + 0.115, d0, d1 + e)


def arcate(p, q, x0, passo, n, porte, dal, al):
    """arcate cieche davanti al muro p -> q, con la balconata su mensole."""
    zs, r = Z(106.88), passo / 2 - 0.31
    filo(p, q)
    for k in range(n + 1):
        pilastro(x0 + passo * k, zs)
    for k in range(n):
        c = x0 + passo * (k + 0.5)
        scultura.arco_muro(CA, c, zs, r, c - passo / 2, c + passo / 2, Z(108.62), 0.0, 0.52, n=12)
        arco(MO, c, zs, r + 0.18, r + 0.18, 0.18, 0.45, 0.58, n=14)
    m = round((al - dal) / 0.62)
    for i in range(m):
        x = dal + (al - dal) * (i + 0.5) / m
        kit.wedge(MO, x - 0.13, x + 0.13, [(0.5, Z(108.18)), (0.70, Z(108.22)), (0.82, Z(108.40)), (1.12, Z(108.46)), (1.22, Z(108.63)), (0.5, Z(108.63))])
    lontana(MO, rett(dal, al, Z(108.25), Z(108.62)), 0.5, 1.0)
    box(MO, dal, al, Z(108.62), Z(108.75), -0.1, 1.34)
    box(MO, dal, al, Z(108.75), BALC, -0.1, 1.44)


def vani_terra(x0, passo, quali):
    """porta e finestrino sopra, in mezzo all'arcata k."""
    out = []
    for k in quali:
        c = x0 + passo * (k + 0.5)
        out += [foro(c - 0.52, c + 0.52, 0.08, Z(106.05)), foro(c - 0.40, c + 0.40, Z(106.62), Z(107.35))]
    return out


def cortile():
    # ala di ponente (guarda a levante): sette arcate, tre finestre col tettuccio
    lw = math.dist(CA0, CC)
    sopra = [foro(x - 0.72, x + 0.72, BALC + 0.02, Z(112.15)) for x in (4.53, 9.88, 15.2)]
    sotto = vani_terra(0.26, 2.7, (1, 3, 5))
    parete(CA, CA0, CC, BALC, CORT, sopra)
    parete(CA, CA0, CC, FONDO, BALC, sotto)
    for f in sopra + sotto:
        infisso(f, telaio=FE)
    for f in sopra:
        edicola(*f["x"], *f["z"], Z(113.36), 3.55)
    arcate(CA0, CC, 0.26, 2.7, 7, (), 0.0, lw - 1.2)
    balaustrata(0.0, lw - 1.2, BALC, 1.22, alta=1.14, capi=(True, False))
    coronamento(MO, CA0, CC, CORT, e=0.12)
    # ala di tramontana (guarda a mezzogiorno): dieci arcate e il portale
    ln = math.dist(CC, CE)
    xp, rp = 29.75, 1.28                                   # asse e raggio del portale
    ax = 0.45 + 2.7 * 10
    fin = [foro(x - 0.55, x + 0.55, BALC + 0.02, Z(112.25)) for x in (2.9, 6.6, 10.4, 14.2, 18.0, 21.8, 25.6)]
    giu = vani_terra(0.45, 2.7, (1, 3, 6, 8))
    portale = foro(xp - rp, xp + rp, 0.02, Z(105.42) + rp, True)
    parete(CA, CC, CE, BALC, MURO, fin)
    parete(CA, CC, CE, FONDO, BALC, giu + [portale], sp=0.6)
    for f in fin + giu:
        infisso(f, telaio=FE)
    # andito chiuso da un portone di legno
    for a, b in ((xp - rp - 0.1, xp - rp), (xp + rp, xp + rp + 0.1)):
        box(IN, a, b, -0.1, 3.4, -4.0, -0.6)
    prisma(IN, portale["giro"], -4.1, -4.0)
    box(IN, xp - rp - 0.1, xp + rp + 0.1, Z(105.42) + rp, Z(105.42) + rp + 0.1, -4.0, -0.6)
    v = foro(xp - 0.95, xp + 0.95, 0.05, 2.9, True)
    prisma(LG, v["giro"], -4.0, -3.92)
    arco(MO, xp, 2.9 - 0.95, 1.13, 1.13, 0.18, -4.0, -3.86, n=12)
    box(LA, xp - rp, xp + rp, -0.2, 0.06, -4.0, 0.1)
    arcate(CC, CE, 0.45, 2.7, 10, (), 1.2, ax + 0.35)
    # portale: arco con stemma, due colonne tuscaniche, trabeazione
    arco(MO, xp, Z(105.42), rp + 0.27, rp + 0.27, 0.27, -0.05, 0.10, n=18)
    for s in (-1, 1):
        x = xp + s * (rp + 0.17)
        box(CA, x - 0.17, x + 0.17, 0.0, Z(105.2), -0.05, 0.10)
        for k in range(6):
            box(BG, x - 0.20, x + 0.20, 0.15 + 0.29 * k, 0.34 + 0.29 * k, -0.05, 0.15)
        box(MO, x - 0.24, x + 0.24, Z(105.2), Z(105.42), -0.05, 0.18)
        x = xp + s * 1.97
        box(MO, x - 0.42, x + 0.42, -0.2, 0.50, 0.0, 1.02)
        lathe(MO, x, 0.62, 0.50, [(0.0, 0.38), (0.10, 0.40), (0.16, 0.36), (0.22, 0.33), (0.28, 0.35), (0.33, 0.29)], seg=16)
        lathe(CA, x, 0.62, 0.83, [(0.0, 0.285), (1.2, 0.285), (3.38, 0.245)], seg=16)
        lathe(MO, x, 0.62, 4.21, [(0.0, 0.245), (0.03, 0.29), (0.07, 0.25), (0.18, 0.25), (0.27, 0.36), (0.31, 0.37)], seg=16)
        box(MO, x - 0.40, x + 0.40, 4.52, 4.66, 0.0, 1.02)
        box(CA, x - 0.32, x + 0.32, 4.66, Z(108.62), 0.0, 0.94)
    box(CA, xp - 2.6, xp + 2.6, Z(108.1), Z(108.45), 0.0, 0.35)
    ball(MO, xp, Z(107.15), 0.10, 0.20, seg=8)
    for a in range(5):
        u = math.pi * a / 4
        ball(MO, xp + 0.27 * math.cos(u), Z(107.13) + 0.24 * math.sin(u), 0.06, 0.10, seg=6)
    box(MO, ax + 0.35, ln, Z(108.45), Z(108.62), -0.1, 1.10)
    box(MO, ax + 0.35, ln, Z(108.62), BALC, -0.1, 1.44)
    balaustrata(1.25, ln, BALC, 1.22, alta=1.14, capi=(True, False))
    coronamento(MO, CC, CE, MURO, e=0.12)


S1, S2, S3 = (-72.7, 80.2), (-64.8, 85.1), (-55.55, 88.55)
S4, S5, S6 = (-55.0, 95.37), (-67.9, 89.86), (-77.4, 85.8)
K1, K2 = (-55.62, 90.15), (-52.55, 91.46)                  # fondo del corpo alto accanto al portone

def bassi():
    """ala dei coppi su Via Castello, portone, case e avancorpo di pietra."""
    zt, zi = Z(111.2), Z(109.75)
    strada = {0: [foro(3.2, 4.1, Z(108.6), Z(110.1)), foro(6.6, 7.5, Z(108.6), Z(110.1))], 1: [foro(2.2, 3.1, Z(108.6), Z(110.1)), foro(6.0, 6.9, Z(108.6), Z(110.1))]}
    giro_muri(IN, [S1, S2, S3], FONDO, zt, strada, salta=(2,))
    for p, q in ((S1, S2), (S2, S3)):
        ln = filo(p, q)
        fascia(MO, 0.0, ln, Z(107.2), h=0.2, e=0.09)
    dentro = [foro(4.05, 4.9, Z(105.0), Z(107.05)), foro(7.7, 8.5, Z(104.5), Z(106.45)), foro(11.85, 12.65, Z(103.6), Z(105.75))]
    ln = parete(IN, S4, S5, FONDO, zi, dentro)
    for f in dentro:
        infisso(f, d=-0.14, telaio=FE)
        box(MO, f["x"][0] - 0.06, f["x"][1] + 0.06, f["z"][0] - 0.1, f["z"][0], -0.3, 0.05)
    coronamento(MO, S4, S5, zi, h=0.12)
    filo(S4, S5)
    lathe(TA, 1.35, 0.13, 0.05, [(0.0, 0.11)] + [(0.78 * k + j, 0.10 + 0.02 * (j > 0.7)) for k in range(8) for j in (0.0, 0.70, 0.78)], seg=8)
    box(IN, ln - 0.62, ln, zi - 0.5, zi + 0.95, -0.45, 0.14)       # comignolo a capanna
    for s in (-1, 1):
        prisma(CV, [(ln - 0.31 + s * 0.40, zi + 0.95), (ln - 0.31 + s * 0.30, zi + 0.95), (ln - 0.31 - s * 0.03, zi + 1.42), (ln - 0.31 + s * 0.03, zi + 1.48)][::s], -0.5, 0.18)
    parete(IN, S5, S6, FONDO, Z(108.9), (foro(2.2, 3.1, 0.1, Z(105.9)), foro(5.4, 6.3, 0.1, Z(105.9))))
    for x in (2.2, 5.4):
        infisso(foro(x, x + 0.9, 0.1, Z(105.9)), telaio=FE)
    coronamento(MO, S5, S6, Z(108.9), h=0.12)
    # tetto di coppi a una falda, dal muro della strada alla gronda sul cortile
    v = []
    for s, i, zg in zip((S1, S2, S3), (S6, S5, S4), (108.75, 109.45, 109.6)):
        v += [(*B(s), Z(111.05)), (*B(i), Z(zg))]
    kit.add(TE, v, [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in (0, 1)])
    # corpo alto accanto al portone, più basso verso il cortile
    dado = [S3, G0, K2, K1]
    v = foro(2.2, 2.92, Z(110.95), Z(112.3))
    giro_muri(IN, dado, FONDO, Z(113.6), {0: [v]})
    piastra(TR, dado, Z(113.2), Z(113.3))
    v = foro(0.15, 0.75, Z(105.3), Z(107.5))
    parete(IN, G0I, S4, FONDO, Z(111.45), (v,))
    infisso(v, telaio=FE)
    coronamento(MO, G0I, S4, Z(111.45), h=0.14)
    parete(IN, S4, K1, Z(109.0), Z(111.45))
    coronamento(MO, S4, K1, Z(111.45), h=0.14)
    piastra(TR, [K1, K2, G0I, S4], Z(111.0), Z(111.15))
    # andito del portone: un blocco passante
    ln, lp = filo(G0, G1), math.dist(G0, G0I)
    zg, r = Z(109.27), 1.64
    muro_forato(CA, 0.0, ln, -0.4, Z(111.45), foro(2.47 - r, 2.47 + r, -0.4, zg, True)["giro"], -lp, 0.0)
    muro_forato(IN, 0.0, ln, 0.0, Z(111.45), foro(2.47 - r, 2.47 + r, 0.0, zg, True)["giro"], -lp - 0.03, -lp + 0.02)
    box(LA, 2.47 - r, 2.47 + r, -0.4, 0.05, -lp - 0.3, 0.12)
    for d in (0.0, -lp - 0.06):
        arco(MO, 2.47, zg - r, r + 0.13, r + 0.13, 0.13, d - 0.02, d + 0.04, n=20)
    box(MO, 0.0, ln, Z(110.0), Z(110.12), -0.05, 0.10)
    for h, e in ((0.0, 0.10), (0.10, 0.18), (0.20, 0.26)):
        box(MO, -0.05, ln + e, Z(111.45) + h, Z(111.45) + h + 0.11, -lp - 0.05, e)
    # cancello: ventaglio fisso con la ruota, ante aperte dentro l'andito
    c, zv = 2.47, zg - r
    box(FE, c - r, c + r, zv - 0.10, zv, -0.42, -0.34)
    for k in range(1, 18):
        u = math.pi * k / 18
        tube(FE, (c + 0.36 * math.cos(u), zv + 0.12 + 0.36 * math.sin(u), -0.38), (c + (r - 0.02) * math.cos(u), zv + (r - 0.02) * math.sin(u), -0.38), 0.016, seg=4)
    arco(FE, c, zv + 0.12, 0.38, 0.38, 0.06, -0.41, -0.35, n=16, t1=2 * math.pi)
    for k in range(4):
        u = math.pi * k / 4
        tube(FE, (c - 0.33 * math.cos(u), zv + 0.12 - 0.33 * math.sin(u), -0.38), (c + 0.33 * math.cos(u), zv + 0.12 + 0.33 * math.sin(u), -0.38), 0.014, seg=4)
    prima = kit.frame[:]
    for s in (-1, 1):
        ox, oy = kit.P(c + s * (r - 0.07), 0, -0.42)[:2]
        kit.frame[:] = [ox, oy, -prima[4], -prima[5], -s * prima[2], -s * prima[3]]
        box(FE, 0.0, 1.55, 0.12, 2.55, -0.02, 0.02)
        for z in (0.12, 1.30, 2.55, zv - 0.14):
            box(FE, 0.0, 1.55, z - 0.04, z + 0.04, -0.035, 0.035)
        for k in range(11):
            box(FE, 0.0 + 0.15 * k, 0.03 + 0.15 * k, 2.55, zv - 0.14, -0.015, 0.015)
        kit.frame[:] = prima
    for x in (0.15, 4.85):                                 # vasi coi fichi d'India
        lathe(VS, x, 0.62, 0.0, [(0.0, 0.0), (0.0, 0.20), (1.15, 0.33), (1.15, 0.27), (1.05, 0.0)], seg=10)
        for q, z, w, i in ((0.0, 1.30, 0.13, 0.0), (0.16, 1.58, 0.12, 0.5), (-0.13, 1.62, 0.11, -0.4), (0.03, 1.86, 0.11, 0.1), (0.24, 1.86, 0.09, 0.7)):
            pt = [(x + q + w * math.cos(u) * math.cos(i) + 0.21 * math.sin(u) * math.sin(i), z - w * math.cos(u) * math.sin(i) + 0.21 * math.sin(u) * math.cos(i)) for u in [2 * math.pi * j / 9 for j in range(9)]]
            prisma(FO, pt, 0.58, 0.66)
    # muro di pietrame a destra di chi entra
    m0, m1 = (-49.35, 107.4), (-49.0, 98.6)
    parete(CR, m0, m1, FONDO, Z(110.6))
    parete(CR, m1, G1I, FONDO, Z(110.6))
    coronamento(MO, m0, m1, Z(110.6)), coronamento(MO, m1, G1I, Z(110.6))
    # casa gialla
    r0, r1 = (-37.0, 106.4), (-35.6, 102.3)
    porta = foro(6.44, 7.66, Z(103.3), Z(106.35))
    fg = [foro(3.25, 4.63, Z(104.65), Z(106.2)), porta, foro(9.52, 10.85, Z(104.65), Z(106.2))]
    giro_muri(IG, [G1, Y1, r1, (-47.0, 98.6)], FONDO, Z(109.35), {0: fg}, salta=(1, 2, 3))
    piastra(TR, [G1, Y1, r1, m1, G1I], Z(108.85), Z(108.95))
    filo(G1, Y1)
    fascia(MO, 0.0, 12.9, Z(108.32), h=0.12, e=0.06)
    box(MO, 4.65, 10.1, Z(108.72), Z(108.95), -0.05, 0.75)
    for x in (5.0, 6.2, 7.4, 8.6, 9.8):
        kit.wedge(MO, x - 0.13, x + 0.13, [(0.0, Z(108.3)), (0.25, Z(108.33)), (0.55, Z(108.72)), (0.0, Z(108.72))])
    for z in (0.12, 1.0):
        for a, b in (((4.72, z, 0.0), (4.72, z, 0.68)), ((4.72, z, 0.68), (10.03, z, 0.68)), ((10.03, z, 0.68), (10.03, z, 0.0))):
            tube(FE, (a[0], Z(108.95) + a[1], a[2]), (b[0], Z(108.95) + b[1], b[2]), 0.018, seg=4)
    for k in range(37):
        x = 4.72 + 5.31 * k / 36
        tube(FE, (x, Z(109.07), 0.68), (x, Z(109.95), 0.68 + 0.0), 0.011, seg=3)
    m2 = (-46.9, 98.9)                                     # terrazza alta dietro la casa
    for p, q in ((m1, m2), (m2, r1), (r1, r0)):
        parete(IG, p, q, Z(108.0), Z(110.6))
        coronamento(MO, p, q, Z(110.6))
    piastra(TR, [m1, m2, r1, r0, m0], Z(110.0), Z(110.15))
    # avancorpo di pietra
    zp = Z(112.75)
    pianta = [Y1, R1, R2, R3, R4, R5, T4, r0]
    fin = {0: [foro(2.19, 3.01, Z(110.0), Z(111.4)), foro(2.72, 3.75, Z(103.7), Z(106.45)), foro(7.96, 8.76, Z(110.0), Z(111.3)), foro(8.45, 9.32, Z(103.7), Z(106.45)), foro(11.5, 12.3, Z(103.2), Z(106.45))],
           4: [foro(1.35, 1.95, Z(109.35), Z(110.5), True)]}
    lm = math.dist(R3, R4)
    fin[3] = [foro(lm / 2 - 0.85, lm / 2 + 0.75, Z(108.75), Z(111.5), True)]
    for i, (p, q) in enumerate(zip(pianta, pianta[1:] + pianta[:1])):
        if i in (5, 6):
            continue
        mat = CV if i else CA
        if i == 7:
            mat = IN
        parete(CV if i in (1, 2, 3, 4) else mat, p, q, FONDO, zp, fin.get(i, ()))
        for f in fin.get(i, ()):
            infisso(f, telaio=LG)
        coronamento(MO if i in (0, 7) else CV, p, q, zp, h=0.12)
        if i in (0, 7):                                    # verso la via il parapetto è più alto
            parete(mat, p, q, zp, Z(114.0))
            coronamento(MO, p, q, Z(114.0), h=0.12)
    piastra(TR, pianta, zp - 0.45, zp - 0.3)
    ln = filo(Y1, R1)
    box(MO, 0.0, ln, Z(107.22), Z(107.40), -0.05, 0.13)
    for f in fin[0]:
        cornicetta(MO, *f["x"], *f["z"], t=0.14, e=0.05, soglia=f["z"][0] > 2)
    filo(R3, R4)
    arco(MO, lm / 2 - 0.05, Z(110.7), 1.0, 1.0, 0.2, -0.05, 0.05, n=12)
    # sotto il cordolo lo spigolo è tondo
    kit.set_origin()
    cx, cy = -21.2, 103.3
    giro = [R1] + [(cx + 2.55 * math.cos(a), cy + 2.55 * math.sin(a)) for a in [math.radians(t) for t in range(-75, 46, 15)]] + [R4]
    for p, q in zip(giro, giro[1:]):
        parete(CV, p, q, FONDO, Z(108.7), sp=0.3)
        kit.wedge(MO, -0.02, math.dist(p, q) + 0.02, [(-0.3, Z(108.55)), (0.10, Z(108.55)), (0.14, Z(108.65)), (0.10, Z(108.75)), (-0.3, Z(108.75))])
    piastra(CV, giro, Z(108.5), Z(108.72))


def corpi():
    """il resto del palazzo: muri alti verso l'interno, tetti e pavimenti."""
    s1, s2 = (-37.0, 106.6), T4
    f = foro(8.6, 9.8, Z(113.7), Z(114.7))
    parete(CA, CE, s1, Z(108.0), Z(117.9), (f,))
    infisso(f, traverse=())
    fascia(MO, 0.0, math.dist(CE, s1), Z(115.6))
    coronamento(MO, CE, s1, Z(117.9))
    ln = parete(CA, s1, s2, Z(108.0), MURO)
    fascia(MO, 0.0, ln, Z(116.3))
    coronamento(MO, s1, s2, MURO)
    parete(CA, (-37.0, 112.0), s1, Z(117.0), MURO)
    vv = {1: [foro(x - 0.55, x + 0.55, Z(112.4), Z(114.8)) for x in (2.4, 5.8)], 0: [foro(4.6, 5.7, Z(112.4), Z(114.8))]}
    x3, basso = -45.6, Z(116.9)
    k1, k2, k3 = (x3, 129.4), (x3, 117.2), (-81.6, 117.2)
    giro_muri(CA, [M1, M2, M3, k1, k2, k3], Z(111.5), Z(118.6), vv, salta=(5,))
    giro_muri(CA, [k1, M4, M5, M6, M7, M8, Q3], Z(111.5), basso, {3: [foro(x - 0.55, x + 0.55, Z(112.4), Z(114.8)) for x in (2.4, 6.9)]}, salta=(6,))
    filo(M5, M6)
    fascia(MO, 0.0, math.dist(M5, M6), Z(115.3))
    parete(CA, sul(D, E, math.dist(D, E), -1.6), M1, Z(111.5), Z(118.6))
    piastra(TR, [W, D, E, M1, M2, M3, k1, k2, k3, (-81.5, 112.0), CC, CE, s1, s2, T3], Z(118.0), Z(118.15))
    piastra(TR, [k1, M4, M5, M6, M7, M8, Q3, Q2, Q1, k3, k2], Z(116.3), Z(116.45))
    zt = Z(118.15)
    for x0, x1, y0, y1 in ((-73.2, -63.5, 123.7, 129.9), (-67.5, -62.2, 117.6, 123.4), (-79.7, -74.2, 105.0, 116.8), (-73.8, -67.7, 105.6, 116.8), (-67.4, -61.6, 106.4, 116.8), (-61.2, -54.4, 107.1, 116.8),
                           (-54.2, -48.6, 108.4, 116.8), (-44.6, -36.8, 117.4, 127.7), (-36.4, -29.2, 107.4, 118.7)):
        z = zt if x0 > -45 or y0 < 117 else Z(116.45)
        padiglione(x0, x1, y0, y1, z, z + 1.75, TE if -80 < x0 < -67 and y0 < 110 else TN)
    for x0, x1, y0, y1 in ((-54.9, -48.4, 117.6, 128.0), (-73.0, -68.6, 118.0, 123.4)):     # bocche dei cortiletti
        pt = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        zt = Z(116.45)
        piastra(BU, pt, zt, zt + 0.03)
        for p, q in zip(pt, pt[1:] + pt[:1]):
            filo(p, q)
            box(CA, 0.0, math.dist(p, q), zt, zt + 0.75, -0.3, 0.0)
    # ala di ponente
    n1, n2, p1, p2 = (-87.4, 112.0), (-87.3, 103.7), (-87.2, 103.7), (-82.6, 83.5)
    ff = [foro(x - 0.5, x + 0.5, Z(110.2), Z(112.0)) for x in (3.5, 8.0, 12.5, 17.0)]
    parete(CA, n1, n2, FONDO, Z(118.9)), coronamento(MO, n1, n2, Z(118.9))
    parete(CA, n2, CC, CORT - 0.5, Z(118.9)), coronamento(MO, n2, CC, Z(118.9))
    piastra(TR, [(-81.5, 112.0), n1, n2, CC], Z(118.0), Z(118.1))
    padiglione(-87.0, -82.0, 104.1, 111.6, Z(118.1), Z(119.6))
    parete(IN, p1, p2, FONDO, Z(115.6), ff)
    for f in ff:
        infisso(f)
    coronamento(MO, p1, p2, Z(115.6))
    parete(CA, p2, CA0, FONDO, CORT), coronamento(MO, p2, CA0, CORT)
    a = [sul(CA0, CC, 0.4, -0.5), sul(CA0, CC, 19.6, -0.5)]
    b = [p2, p1]
    v = [(*B(a[0]), Z(116.2)), (*B(a[1]), Z(116.2)), (*B(b[1]), Z(115.3)), (*B(b[0]), Z(115.3))]
    m0, m1 = [((q[0] + w[0]) / 2, (q[1] + w[1]) / 2) for q, w in zip(a, b)]
    v += [(*B(m0), Z(117.3)), (*B(m1), Z(117.3))]
    kit.add(TE, v, [[0, 1, 5, 4], [4, 5, 2, 3], [0, 4, 3], [1, 2, 5]])
    # corpi bassi all'angolo di mezzogiorno
    ang = [(-90.1, 74.6), (-85.8, 77.9), (-82.7, 73.3), (-76.9, 77.0), S1, S6, CA0, p2, (-83.1, 86.1), (-89.4, 84.5), (-94.0, 80.5)]
    giro_muri(IN, ang, FONDO, Z(108.6), {3: [foro(1.6, 2.6, Z(105.0), Z(107.3))], 2: [foro(2.4, 3.4, Z(105.6), Z(107.0))]}, salta=(4, 5, 6))
    piastra(TR, ang, Z(108.1), Z(108.2))


def corte():
    """lastricato, aiuola e piante del cortile."""
    giro = [CA0, S6, S5, S4, G0I, G1I, (-49.0, 98.6), (-49.35, 107.4), CC]
    piastra(LA, giro, -0.5, 0.05)
    for a, z in AIUOLE:
        piastra(AI, rientra(a, 0.12), 0.0, z - 0.08)
        for i, (p, q) in enumerate(zip(a, a[1:] + a[:1])):
            filo(p, q)
            box(MO, 0.0, math.dist(p, q), -0.2, z, -0.24, 0.0)
    kit.set_origin()
    import random
    caso = random.Random(1643)
    mescola = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    for i in range(46):                                    # cespi bassi lungo le due aiuole
        alta = i % 2
        t, u = (i + caso.random()) / 46, caso.uniform(0.18, 0.82)
        a = mescola((-60.0, 94.0), (-66.6, 93.0), t) if alta else mescola((-58.2, 96.0), (-67.6, 98.35), t)
        b = mescola((-60.6, 95.6), (-67.7, 97.8), t) if alta else mescola((-58.0, 99.0), (-67.6, 98.6), t)
        cespo(*mescola(a, b, u), AIUOLE[0][1] - 0.1 if alta else AIUOLE[1][1] - 0.1, caso.uniform(0.2, 0.62 if alta else 0.42), caso)
    for x, y, z, r in ((-63.0, 94.6, 0.8, 1.0), (-66.9, 95.9, 0.8, 0.9), (-59.2, 97.6, 0.3, 0.75)):    # ulivi giovani
        bx, by = B((x, y))
        tube(LG, (bx, z, -by), (bx + 0.1, z + 1.3, -by), 0.06, 0.04, seg=6)
        for _ in range(9):
            cespo(x + caso.uniform(-0.6, 0.6) * r, y + caso.uniform(-0.6, 0.6) * r, z + 1.2 + caso.uniform(-0.2, 0.8) * r, r * caso.uniform(0.36, 0.52), caso)


AIUOLE = (([(-59.45, 93.55), (-59.95, 95.75), (-67.9, 98.1), (-68.3, 96.0), (-64.7, 91.35)], 0.9), ([(-57.6, 95.0), (-57.4, 99.3), (-69.0, 98.75), (-68.0, 98.2), (-60.1, 95.9), (-59.55, 94.2)], 0.4))


def cespo(x, y, z, r, caso):
    """cuscino di foglie irregolare."""
    bx, by = B((x, y))
    anelli, n = ((-0.35, 0.72), (0.15, 1.0), (0.62, 0.72)), 7
    v = [(bx + r * k * caso.uniform(0.82, 1.15) * math.cos(2 * math.pi * (i + 0.5 * j) / n), by + r * k * caso.uniform(0.82, 1.15) * math.sin(2 * math.pi * (i + 0.5 * j) / n), z + r * (0.35 + h) + caso.uniform(-0.06, 0.06))
         for j, (h, k) in enumerate(anelli) for i in range(n)] + [(bx, by, z + r * 1.25)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]
    kit.add(FO, v, f + [list(range(n))[::-1]])


# ---- insieme -----------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni: corpi pieni in pianta; il cortile e l'andito restano aperti."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    s1 = (-37.0, 106.6)
    pieni = [([T1, T2, T3, T4], TORRE), ([Q1, Q2, Q3, Q4], QUAD), ([E, F, G, N1, N2, N3, N4, N5, M8, M7, M6, M5, M4, M3, M2, M1], Z(112.0)), ([N5, N6, (-75.4, 131.0), M8], Z(117.5)), ([N8, N9, Q4, Q3], Z(118.5)),
             ([(-66.6, 133.0), (-63.4, 133.0), (-63.4, 138.2), (-66.6, 138.2)], Z(114.3)), ([(-81.5, 112.0), (-87.4, 112.0), (-87.2, 103.7), CC], Z(118.9)), ([(-87.2, 103.7), (-82.6, 83.5), CA0, CC], CORT),
             ([S1, S2, S3, S4, S5, S6], Z(110.2)), ([S3, G0, K2, K1], Z(113.6)), ([K1, K2, G0I, S4], Z(111.45)), ([G1, Y1, (-35.6, 102.3), (-49.0, 98.6), G1I], Z(109.35)), ([(-49.0, 98.6), (-35.6, 102.3), s1, (-49.35, 107.4)], Z(110.6)),
             ([Y1, R1, R2, R3, R4, R5, T4, s1], Z(112.75)),
             ([(-90.1, 74.6), (-85.8, 77.9), (-82.7, 73.3), (-76.9, 77.0), S1, S6, CA0, (-82.6, 83.5), (-83.1, 86.1), (-89.4, 84.5), (-94.0, 80.5)], Z(108.6)),
             ([W, D, E, M1, M2, M3, M4, M5, M6, M7, M8, Q3, Q2, Q1, (-81.5, 112.0), CC, sul(CC, CE, 28.4), sul(CC, CE, 28.4, -4.0), sul(CC, CE, 31.1, -4.0), sul(CC, CE, 31.1), CE, s1, T4, T3], MURO)]
    for pianta, z in pieni:
        piastra(CA, pianta, FONDO, z)
    h = SC - FONDO
    o = MS * h
    piede = [sul(W, D, 0.0, o), sul(W, D, 15.46 + 0.36 * o, o), sul(D, F, math.dist(D, F) + 0.3 * o, o), G]
    alto = [sul(W, D, 0.8), D, F, G]
    v = [(*B(p), FONDO) for p in piede] + [(*B(p), SC) for p in alto]
    kit.add(CR, v, [[k, k + 1, k + 5, k + 4] for k in range(3)] + [[4, 5, 6, 7], [3, 2, 1, 0], [0, 4, 7, 3]])
    kit.set_origin()
    x, d = B(TT)[0], -B(TT)[1]
    lathe(CR, x, d, FONDO, [(0.0, 7.0), (Z(108.25) - FONDO, 3.95), (Z(113.1) - FONDO, 4.05), (Z(113.1) - FONDO, 0.0)], seg=12)
    filo(G0, G1)                                           # andito
    lp = math.dist(G0, G0I)
    box(CA, 0.0, 0.83, FONDO, Z(111.6), -lp, 0.0), box(CA, 4.11, 6.45, FONDO, Z(111.6), -lp, 0.0), box(CA, 0.83, 4.11, Z(108.8), Z(111.6), -lp, 0.0)
    c = (-84.27, 123.21)
    for k in (0.0, 3.2, 5.9, 8.55, 11.0):                  # portico
        filo(c, (-84.27, 112.02))
        box(CA, max(0.0, k - 0.23), k + 0.23, FONDO, Z(111.0), -0.6, 0.0)
    filo(c, (-84.27, 112.02))
    box(CA, 0.0, 11.19, FONDO, Z(105.7), -2.6, 0.0), box(CA, 0.0, 11.19, Z(111.0), Z(112.95), -2.6, 0.0), box(CA, 0.0, 3.55, Z(112.9), Z(116.35), -2.5, 0.0)
    for p, q, x0, n in ((CA0, CC, 0.26, 7), (CC, CE, 0.45, 10)):
        filo(p, q)
        for k in range(n + 1):
            box(CA, x0 + 2.7 * k - 0.35, x0 + 2.7 * k + 0.35, 0.0, 3.5, 0.0, 0.6)
        box(CA, 0.0, math.dist(p, q), Z(108.2), BALC + 1.1, 0.0, 1.35)
    for x in (27.78, 31.72):
        box(CA, x - 0.4, x + 0.4, 0.0, 5.0, 0.0, 1.0)
    piastra(LA, [CA0, S6, S5, S4, G0I, G0, G1, G1I, (-49.0, 98.6), (-49.35, 107.4), CC], -0.5, 0.05)
    for a, z in AIUOLE:
        piastra(AI, a, 0.0, z)
    filo(sul(N3, N4, 11.0), sul(N3, N4, 11.0, 9.0))        # arco rampante
    box(CR, 6.4, 9.0, FONDO, Z(106.9), -0.7, 0.7)
    prisma(CR, [(0.0, Z(109.3)), (3.0, Z(109.0)), (6.4, Z(106.0)), (6.4, Z(108.3)), (3.0, Z(110.9)), (0.0, Z(111.1))], -0.7, 0.7)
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
    for parte in (torre_levante, levante, tramontana, torre_angioina, torre_quadrata, giardino, cortile, bassi, corpi, corte):
        parte()
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.9
    ob["lod1_fermi"] = ",".join((CA, CR, CV, IG, IN, TE, TN, TR, LA, VE, BU))
    ob["lod1_via"] = ",".join((BL, BG, FE, FO, VS, AI))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("ugento_cas_", 1643, {
        CA: ("conci", 256, 9, 4, 0.075, 0.93, 0.05), CR: ("conci", 256, 11, 5, 0.08, 0.89, 0.06), CV: ("conci", 256, 9, 4, 0.12, 0.90, 0.12),
        IG: rumore(0.07, 0.004), IN: rumore(0.08, 0.004), MO: rumore(0.08), TE: ("squame", 256, 7, 9), TN: ("squame", 256, 7, 9), TR: rumore(0.10, 0.01), LA: ("conci", 256, 6, 4, 0.10, 0.82, 0.07),
        VE: rumore(0.08, 0.0), FE: rumore(0.05, 0.0), LG: rumore(0.10, 0.0), BU: rumore(0.05, 0.0), BL: rumore(0.06, 0.0), BG: rumore(0.08), AI: rumore(0.18, 0.02),
        FO: rumore(0.30, 0.10), VS: rumore(0.06, 0.0), TA: rumore(0.08, 0.0)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
