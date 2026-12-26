"""
Pezzi comuni alle chiese di cui si conosce bene solo la facciata (una foto diritta, la pianta della carta e la foto aerea): cornici, nicchie, finestre a
grata, scalinate, ringhiere, intonaci e la chiusura del modello. Le ricette: casarano_san_domenico.py e quelle che la importano.

Unità come in monumenti-da-foto.md: x lungo la facciata (0 = asse, positivo a destra di chi guarda), d verso chi guarda (0 = muro), z = 0 al selciato davanti
alla porta. prepara() legge il terreno del gioco e sposta tutto alla quota giusta.
"""
import contextlib
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import galatina_grazia as gzg  # noqa: E402
import gallipoli_immacolata as gim  # noqa: E402
import gallipoli_san_domenico as gsd  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402,F401
from galatina_grazia import due, giro, lato, snello, tra  # noqa: E402,F401
from galatone_crocifisso import prisma  # noqa: E402,F401
from gallipoli_immacolata import lastra  # noqa: E402,F401
from gallipoli_san_domenico import dentelli, disco  # noqa: E402,F401
from kit import box, tube  # noqa: E402
from scultura import anello, corsa, curva, onda, solido  # noqa: E402,F401

LAT = (-1, 1)
FONDO = -1.30                                               # piede dei muri, sotto terra
ID = FILE = ""
ZB = 0.0
GEMELLI, _T = {}, {}


def prepara(ident, file, sigla, colori, gemelli=()):
    """colori = {nome: (tinta, metri per quadretto)}; gemelli = i materiali delle cornici ricche: ognuno ha un doppio "_fini" che da lontano sparisce.
    Restituisce i nomi completi, nell'ordine di colori."""
    global ID, FILE, ZB, GEMELLI, _T
    ID, FILE = ident, file
    for m in (gbt, gzg, gim, gsd, ldn):
        m.FILE = file
    kit.COLORS.update({sigla + n: c for n, (c, _) in colori.items()})
    kit.TILE.update({sigla + n: t for n, (_, t) in colori.items()})
    GEMELLI = {sigla + n + "_fini": sigla + n for n in gemelli}
    for a, b in GEMELLI.items():
        kit.COLORS[a], kit.TILE[a] = kit.COLORS[b], kit.TILE[b]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ident, "terreno.json"), encoding="utf-8") as f:
        _T = json.load(f)
    ZB = round(terra(0.0, 1.2) + 0.012, 3)
    kit.P = _punto
    return [sigla + n for n in colori]


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs), rispetto al punto del luogo."""
    a = math.radians(_T["verso"])
    y = d + 5
    gx, gz = _T["punto"][0] + (x * math.cos(a) - y * math.sin(a)) / _T["passo"], _T["punto"][1] + (-x * math.sin(a) - y * math.cos(a)) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


def _punto(x, z, d):
    """come kit.P, con le quote delle foto portate al terreno del gioco."""
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z + ZB


def fini(mat):
    """il doppio di mat che da lontano sparisce."""
    return mat + "_fini"


@contextlib.contextmanager
def spostato(dx):
    """tutto quello che si costruisce qui dentro sta dx metri più a destra: portali e finestre fuori asse di qualche centimetro."""
    f = kit.frame
    kit.frame = (f[0] + f[2] * dx, f[1] + f[3] * dx, *f[2:])
    try:
        yield
    finally:
        kit.frame = f


# ---- contorni --------------------------------------------------------------------------------------------------------------------------------
def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def arco(c, r, z0, zi, n=14, rz=None):
    """vano ad arco: asse c, mezza luce r, piede z0, imposta zi (rz = freccia, se non è tondo)."""
    return [(c + r, z0)] + giro(c, zi, r, r if rz is None else rz, n, 0.0, math.pi) + [(c - r, z0)]


def orecchie(c, w, z0, z1, o=0.06, h=0.28):
    """cornice con le orecchie agli angoli alti: contorno con 8 punti."""
    return [(c - w, z0), (c + w, z0), (c + w, z1 - h), (c + w + o, z1 - h), (c + w + o, z1), (c - w - o, z1), (c - w - o, z1 - h), (c - w, z1 - h)]


# ---- modanature ------------------------------------------------------------------------------------------------------------------------------
def cornice(mat, pl, prof, dietro=-0.25, tol=0.045):
    """corsa ricca da vicino e lo stesso profilo con pochi punti da lontano."""
    corsa(fini(mat), pl, prof, dietro)
    g = snello(prof, tol)
    g, m = g + [(dietro, g[-1][1]), (dietro, g[0][1])], len(g)
    linee, n = [scultura.scosta(pl, o) for o, _ in g], len(g)
    v = [kit.P(linee[j][i][0], g[j][1], linee[j][i][1]) for i in range(len(pl)) for j in range(n)]
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(pl) - 1) for j in range(n) if j != m]
    scultura._LONTANO.append((mat, v, f + [list(range(n)), list(range((len(pl) - 1) * n, len(pl) * n))[::-1]]))


def linea(rotti, coda, inizio=0.0):
    """pianta della metà destra come funzione della sporgenza o: rotti = [(x, d prima, d dopo)] i gradini delle lesene, coda(o) = come finisce."""
    def f(o):
        p = [(inizio, o)]
        for x, a, b in rotti:
            q = x - o if b > a else x + o
            p += [(q, a + o), (q, b + o)]
        return p + coda(o)
    return f


def tutta(f, o=0.0):
    """pianta intera, da sinistra a destra di chi guarda."""
    p = f(o)[1:]
    return [(-x, d) for x, d in p[::-1]] + p


def modana(mat, f, prof, lati=None, ricca=True, tol=0.03):
    """modanatura lungo una pianta f(o) di linea(), con le risvolte giuste sulle lesene: prof = [(sporgenza, z)] dal basso in alto. lati = None tutta la
    facciata, altrimenti i lati da fare, con f che comincia dal suo inizio. ricca = il doppio "_fini" da vicino e il profilo snellito da lontano."""
    def fa(pr, s):
        linee = [tutta(f, o) if s is None else lato(f(o), s) for o, _ in pr]
        fondo = [(x * 0.985, d - 0.12) for x, d in (tutta(f) if s is None else lato(f(0.0), s))]
        g = [(li, z) for li, (_, z) in zip(linee, pr)] + [(fondo, pr[-1][1]), (fondo, pr[0][1])]
        n, m = len(g), len(fondo)
        v = [kit.P(g[j][0][i][0], g[j][1], g[j][0][i][1]) for i in range(m) for j in range(n)]
        q = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m - 1) for j in range(n)]
        return v, q + [list(range(n)), list(range((m - 1) * n, m * n))[::-1]]
    for s in (None,) if lati is None else lati:
        kit.add(fini(mat) if ricca else mat, *fa(prof, s))
        if ricca:
            scultura._LONTANO.append((mat, *fa(snello(prof, tol), s)))


def centina(mat, prof, f, zc, r, zr, n=20, ricca=True, tol=0.03):
    """cornice orizzontale che in mezzo si alza ad arco (fastigi, cappelli delle finestre): l'arco ha centro (0, zc) e raggio r alla quota zr del profilo, e
    parte da dove incontra il tratto diritto, a ogni altezza al punto suo. f(o) = pianta della metà destra dal primo punto dopo l'arco in poi; l'arco sta alla
    sporgenza del primo punto di f."""
    def fa(pr, n):
        righe = []
        for o, z in list(pr) + [(-0.12, pr[-1][1]), (-0.12, pr[0][1])]:
            q, p = r + z - zr, f(o)
            a0, d = math.asin(max(-1.0, min(1.0, (z - zc) / q))), p[0][1]
            m = [(q * math.cos(a), zc + q * math.sin(a), d) for a in (math.pi / 2 + (a0 - math.pi / 2) * k / n for k in range(n + 1))] + [(x, z, e) for x, e in p]
            righe.append([(-x, h, e) for x, h, e in m[::-1]][:-1] + m)
        k, m = len(righe), len(righe[0])
        v = [kit.P(*righe[j][i]) for i in range(m) for j in range(k)]
        q = [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(m - 1) for j in range(k)]
        return v, q + [list(range(k)), list(range((m - 1) * k, m * k))[::-1]]
    kit.add(fini(mat) if ricca else mat, *fa(prof, n))
    if ricca:
        scultura._LONTANO.append((mat, *fa(snello(prof, tol), max(5, n // 2))))


def dadi_arco(mat, zc, r0, r1, a0, a1, passo, pieno, d0, d1):
    """dentelli lungo un arco di centro (0, zc), fra i raggi r0 e r1 e gli angoli a0 e a1."""
    n = max(1, round((a1 - a0) * (r0 + r1) / 2 / passo))
    for i in range(n):
        a, w = a0 + (a1 - a0) * (i + 0.5) / n, (a1 - a0) / n * pieno / 2
        prisma(mat, [(q * math.cos(b), zc + q * math.sin(b)) for q, b in ((r0, a + w), (r0, a - w), (r1, a - w), (r1, a + w))], d0, d1)


def rilievo(mat, nome, tris, x, z, d, k=1.0, s=1, giro=0.0, inc=0.0, kz=None):
    """scultura vista da vicino (nome = funzione che la fa con scolpisci e le dà il nome sigla + il suo) e la sua copia da circa tris triangoli per il modello
    lontano (0 = da lontano sparisce)."""
    prima = set(scultura._SCULTURE)
    pezzo = nome()
    chiave = _FATTE.setdefault(nome, next(iter(set(scultura._SCULTURE) - prima), None))
    scultura.posa(fini(mat), pezzo, x, z, d, k, s, kz, giro, inc)
    if tris:
        scultura.posa("_lontano", scultura.leggera(chiave, tris), x, z, d, k, s, kz, giro, inc)
        v, q = kit.parts.pop("_lontano")
        scultura._LONTANO.append((mat, v, q if s < 0 else [g[::-1] for g in q]))


def _guscio(nome, davanti, dietro):
    """due reti di punti uguali (righe di (x, z, d)), davanti e dietro, chiuse sugli orli; voltate in fuori e ricordate per nome come fa scolpisci()."""
    m, r, v = len(davanti[0]), 2 * len(davanti[0]), [p for a, b in zip(davanti, dietro) for p in a + b]
    f, b = [], r * (len(davanti) - 1)
    for i in range(0, b, r):
        j = i + r
        f += [[i + k, i + k + 1, j + k + 1, j + k] for k in range(m - 1)] + [[i + m + k + 1, i + m + k, j + m + k, j + m + k + 1] for k in range(m - 1)]
        f += [[i + m, i, j, j + m], [i + m - 1, i + r - 1, j + r - 1, j + m - 1]]
    f += [[k + 1, k, m + k, m + k + 1] for k in range(m - 1)] + [[b + k, b + k + 1, b + m + k + 1, b + m + k] for k in range(m - 1)]
    q = [np.array((x, d, z)) for x, z, d in v]
    if sum(np.dot(q[c[0]], np.cross(q[c[1]], q[c[2]])) + np.dot(q[c[0]], np.cross(q[c[2]], q[c[3]])) for c in f) < 0:
        f = [c[::-1] for c in f]
    scultura._SCULTURE[nome] = (v, f)
    return scultura._SCULTURE[nome]


def acanto(nome, giro, coste=5, alto=0.012, spesso=0.018, cade=0.0):
    """foglia a coste che segue un percorso, per capitelli e mensole: giro = [(z, d, mezza larghezza)] dal gambo alla punta, coste fitte alte `alto`; cade =
    quanto gli orli stanno più bassi del nervo. Pochi triangoli e solchi netti, che con scolpisci() si perdono. Rende (vertici, facce) come scolpisci()."""
    if nome in scultura._SCULTURE:
        return scultura._SCULTURE[nome]
    g, su, giu = [np.array(q[:2], float) for q in giro], [], []
    for i, (z, d, w) in enumerate(giro):
        t = g[min(i + 1, len(g) - 1)] - g[max(i - 1, 0)]
        nz, nd = -t[1] / (np.linalg.norm(t) or 1), t[0] / (np.linalg.norm(t) or 1)
        uu = [(k, -1 + k / coste) for k in range(2 * coste + 1)]
        hh = [(alto if k % 2 else 0.0) - 0.9 * alto * u * u for k, u in uu]
        su.append([(u * w, z + nz * h - cade * u * u, d + nd * h) for (_, u), h in zip(uu, hh)])
        giu.append([(u * w * 0.97, z - nz * (spesso + h) - cade * u * u, d - nd * (spesso + h)) for (_, u), h in zip(uu, hh)])    # le coste anche dietro: è quello che si vede dove si arriccia
    return _guscio(nome, su, giu)


def drappo(nome, sopra, sotto, pieghe=5, alto=0.016, grosso=0.09, passi=12):
    """panno raccolto a festone: sopra e sotto = i due orli [(x, z)] da un capo all'altro, pieghe per il lungo alte `alto`, gonfio in mezzo di `grosso`."""
    if nome in scultura._SCULTURE:
        return scultura._SCULTURE[nome]
    a, b, su, giu = _a_passi(sopra, passi), _a_passi(sotto, passi), [], []
    for i in range(passi + 1):
        g = grosso * (0.45 + 0.55 * math.sin(math.pi * i / passi))
        uu = [(k, k / (2 * pieghe)) for k in range(2 * pieghe + 1)]
        p = [(a[i][0] + (b[i][0] - a[i][0]) * u, a[i][1] + (b[i][1] - a[i][1]) * u) for _, u in uu]
        su.append([(x, z, 0.012 + g * math.sin(math.pi * (0.10 + 0.80 * u)) ** 0.8 + (alto if k % 2 else -0.3 * alto)) for (x, z), (k, u) in zip(p, uu)])
        giu.append([(x, z, -0.02) for x, z in p])
    return _guscio(nome, su, giu)


def _a_passi(p, n):
    """n + 1 punti a passo uguale sulla linea morbida che passa per p."""
    from statue import curva
    q = [np.array(k) for k in curva(p, 0.02)]
    l = np.concatenate([[0], np.cumsum([np.linalg.norm(y - x) for x, y in zip(q, q[1:])])])
    return [tuple(np.interp(l[-1] * i / n, l, [k[j] for k in q]) for j in range(2)) for i in range(n + 1)]


_FATTE = {}


def crosta(mat, dentro, fuori):
    """guscio chiuso fra due griglie uguali di punti (x, z, d)."""
    n, m = len(dentro[0]), len(dentro)
    v = [kit.P(*p) for g in (dentro, fuori) for r in g for p in r]
    q = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]
    bordo = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    k = n * m
    kit.add(mat, v, q + [[a + k for a in p[::-1]] for p in q] + [[a, b, b + k, a + k] for a, b in zip(bordo, bordo[1:] + bordo[:1])])


def fascia(mat, dentro, fuori, prof):
    """mostra aperta in basso (archi, stipiti): dentro e fuori sono due linee con gli stessi punti, prof = [(t, d)] da t = 0 (vano) a 1 (bordo)."""
    g = [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(dentro, fuori)] for t, d in prof]
    crosta(mat, g, [[(x, z, -0.03) for x, z, _ in r] for r in g])


def conca(mat, c, r, z0, zi, prof=0.40, n=12, costole=0):
    """interno di una nicchia tonda in pianta: mezzo cilindro e semicatino, liscio o a conchiglia."""
    G = [math.pi * i / n for i in range(n + 1)]
    crosta(mat, *([[(c + r * k * math.cos(a), z, -0.02 - prof * k * math.sin(a)) for a in G] for z in (z0 - 0.02, (z0 + zi) / 2, zi)] for k in (1.0, 1.10)))
    m = max(n, 2 * costole)
    dentro = []
    for j in range(6):
        b = math.pi / 2 * 0.96 * j / 5
        k = [1 - (0.11 if costole and i % 2 else 0.0) * math.sin(b * 2) ** 0.7 for i in range(m + 1)]
        dentro.append([(c + r * math.cos(math.pi * i / m) * math.cos(b) * k[i], zi + r * math.sin(math.pi * i / m) * math.cos(b) * k[i], -0.02 - prof * math.sin(b)) for i in range(m + 1)])
    crosta(mat, dentro, [[(c + (x - c) * 1.10, zi + (z - zi) * 1.10, d * 1.10 - 0.01) for x, z, d in q] for q in dentro])
    lastra(mat, [(c + r * math.cos(a), -0.02 - prof * math.sin(a)) for a in G] + [(c - r, 0.0), (c + r, 0.0)], z0 - 0.10, z0)


def grata(mat, buio, c, w, z0, z1, col, rig, d=-0.12, asta=0.055, bordo=0.02):
    """finestrella chiusa da una griglia di cemento o pietra: col x rig fori quadrati, il buio dietro."""
    box(buio, c - w, c + w, z0, z1, d - 0.16, d - 0.12)
    passo, alto = (2 * w - 2 * bordo - asta) / col, (z1 - z0 - 2 * bordo - asta) / rig
    fori = []
    for j in range(rig):
        for i in range(col):
            x, z = c - w + bordo + asta + i * passo, z0 + bordo + asta + j * alto
            fori.append((rett(x, x + passo - asta, z, z + alto - asta), None))
    solido(mat, rett(c - w - 0.01, c + w + 0.01, z0 - 0.01, z1 + 0.01), fori, d - 0.08, d)


def scala(mat, gradini, alzata, dietro=-0.02, tondo=0.025):
    """scalinata a piramide: gradini = [(mezza larghezza, sporgenza)] dal basso, alzate uguali."""
    for i, (w, e) in enumerate(gradini):
        z = i * alzata
        corsa(mat, [(-w, dietro), (-w, e), (w, e), (w, dietro)], [(-tondo, FONDO if i == 0 else z - 0.02), (-tondo, z + alzata - 0.045), (0.0, z + alzata - 0.038), (0.0, z + alzata - 0.006), (-0.012, z + alzata)], -0.40)
        box(mat, -w + 0.05, w - 0.05, FONDO if i == 0 else z - 0.02, z + alzata - 0.002, dietro, e - 0.05)


def macchia(mat, x0, x1, z0, z1, seme, d=0.012, denti=0.35, su=True):
    """velo d'umido appoggiato al muro, col bordo in alto (o in basso) frastagliato."""
    rng = np.random.default_rng(seme)
    n = max(6, int((x1 - x0) / 0.16))
    orlo, h = [], 0.6
    for i in range(n + 1):
        h = min(1.0, max(1 - denti * 2, h + rng.uniform(-denti, denti) * 0.6))
        k = math.sin(math.pi * min(1.0, max(0.02, i / n))) ** 0.35
        orlo.append((x0 + (x1 - x0) * i / n, (z0 + (z1 - z0) * h * k) if su else (z1 - (z1 - z0) * h * k)))
    prisma(mat, [(x0, z0), (x1, z0)] + orlo[::-1] if su else orlo + [(x1, z1), (x0, z1)], -0.01, d)


def tetto(mat, x0, x1, d0, d1, z, colmo=0.0, asse="d"):
    """tetto a terrazzo o a due falde bassissime: colmo lungo d oppure lungo x."""
    v = [(x0, z, d0), (x1, z, d0), (x1, z, d1), (x0, z, d1)]
    v += [((x0 + x1) / 2, z + colmo, d0), ((x0 + x1) / 2, z + colmo, d1)] if asse == "d" else [(x0, z + colmo, (d0 + d1) / 2), (x1, z + colmo, (d0 + d1) / 2)]
    f = [[0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]] if asse == "d" else [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]]
    kit.add(mat, [kit.P(*p) for p in v], f)


def gronda(mat, pl, z, sporge, passo=0.17, r=0.062, lungo=0.34, scende=0.05, sfasa=0.0, angoli=True):
    """fila di coppi sull'orlo di una cornice: mezzi tubi che sporgono verso fuori, uno ogni passo, e uno di sbieco su ogni spigolo. pl come in corsa().
    Più file una sull'altra (sfasa=0.5 a giri alterni) fanno la gronda alla romana."""
    def coppo(x, d, nx, nd, e):
        g = []
        for s, h in ((e, 0.0), (e - lungo, scende)):
            g += [(x + nd * r * math.cos(a) + nx * s, z + h + r * math.sin(a), d - nx * r * math.cos(a) + nd * s) for a in (math.pi * j / 6 for j in range(7))]
        f = [[j, j + 1, 7 + j + 1, 7 + j] for j in range(6)] + [list(range(7))[::-1], list(range(7, 14)), [6, 0, 7, 13]]
        kit.add(mat, [kit.P(*p) for p in g], f)

    nn = []
    for (xa, da), (xb, db) in zip(pl, pl[1:]):
        L = math.dist((xa, da), (xb, db))
        ux, ud = (xb - xa) / L, (db - da) / L
        nx, nd = -ud, ux                                    # verso fuori (pl corre da sinistra a destra di chi guarda)
        nn.append((nx, nd, ux, ud))
        n = max(1, round(L / passo))
        for i in range(n):
            t = (i + 0.5 + sfasa) * L / n
            if t < L:
                coppo(xa + ux * t, da + ud * t, nx, nd, sporge)
    for (x, d), a, b in zip(pl[1:-1], nn, nn[1:]) if angoli else ():
        if a[0] * b[2] + a[1] * b[3] < -0.3:                # spigolo che sporge
            q = math.hypot(a[0] + b[0], a[1] + b[1])
            coppo(x, d, (a[0] + b[0]) / q, (a[1] + b[1]) / q, sporge * q * 0.98)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------------
def soffio(rng, n, a, b):
    return ldn.soffio(rng, n, a, b)


def intonaco(nome, seme, chiazze, colature=(), n=256, grana=0.014):
    """intonaco vecchio: chiazze larghe e sfumate [(colore, quanto copre 0-1, forza)] e colature verticali [(colore, soglia, forza)]."""
    rng = np.random.default_rng(seme)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    norma = lambda s: (s - s.mean()) / s.std()              # noqa: E731
    for colore, quota, forza in chiazze:
        s = norma(soffio(rng, n, 20, 16) + 0.55 * soffio(rng, n, 7, 6) + 0.25 * soffio(rng, n, 2, 2))
        q = np.clip((s - np.quantile(s, 1 - quota)) / 1.5 + 0.25, 0, 1)[..., None] * forza
        t = t * (1 - q) + np.array(colore) * q
    for colore, soglia, forza in colature:
        s = norma(0.55 * soffio(rng, n, 2.2, 30) + soffio(rng, n, 16, 26) + 0.25 * soffio(rng, n, 1.2, 14))
        q = np.clip((s - soglia) / 1.4, 0, 1)[..., None] * forza
        t = t * (1 - q) + np.array(colore) * q
    return salva(nome, np.clip(t * (1 + grana * soffio(rng, n, 1.2, 1.2) + rng.uniform(-grana, grana, (n, n)))[..., None], 0, 1), FILE)


def conci(nome, seme, corsi, vario, macchie, buchi=0.0, fuga=0.84, n=256, lunghi=(24, 48)):
    """blocchi di carparo o pietra leccese: tinte vicine, giunti sottili, macchie sfumate [(colore, quota)] e buchi del tempo a gruppi."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    h = n / corsi
    c_ = (y / h).astype(int) % corsi
    tono, giunto = np.ones((n, n)), np.abs(y - (c_ + 0.5) * h) > h / 2 - 0.6
    for c in range(corsi):
        m, a = c_ == c, int(rng.integers(0, 30))
        o = a
        while a < n + o - 14:
            w = int(rng.integers(*lunghi))
            tono[m & (((x - a) % n) < w)] = 1 + rng.uniform(-vario, vario)
            giunto |= m & (((x - a) % n) < 1.2)
            a += w
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    f = lambda a, b: soffio(rng, n, a, b)                   # noqa: E731
    for colore, quota in macchie:
        s = f(1.0, 1.0) + 0.8 * f(4, 4) + 0.7 * f(16, 12)
        s = (s - s.mean()) / s.std()
        q = np.clip((s - np.quantile(s, 1 - quota)) / 1.4 + 0.35, 0, 1)[..., None]
        t = t * (1 - q) + np.array(colore) * q
    t *= (tono * (1 + 0.03 * f(3, 3) + rng.uniform(-0.03, 0.03, (n, n))))[..., None]
    t[giunto] *= fuga
    if buchi:
        a, b = f(1.1, 0.8), f(12, 9)
        a, b = (a - a.mean()) / a.std(), (b - b.mean()) / b.std()
        k = np.clip((a + 0.55 * b - np.quantile(a + 0.55 * b, 1 - buchi)) * 3.0, 0, 1)[..., None]
        t = t * (1 - 0.52 * k)
    return salva(nome, np.clip(t, 0, 1), FILE)


def legno(nome, seme, n=128, vena=0.10):
    """tavole verniciate con la vena verticale e il colore scolorito dal sole."""
    rng = np.random.default_rng(seme)
    t = 1 + vena * soffio(rng, n, 0.8, 22) + 0.07 * soffio(rng, n, 10, 14) + rng.uniform(-0.03, 0.03, (n, n))
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t[..., None], 0, 1), FILE)


def dipinto(nome, seme, cx, cz, w, h, fondo, figure, n=128):
    """pannello dipinto consumato: il centro del pannello (cx, cz) e i suoi lati servono a mettere il disegno al posto giusto nella texture, che ha
    il lato kit.TILE[nome]. figure = [(colore, u, v, raggio u, raggio v, forza)] macchie sfumate, u e v da 0 a 1 dall'angolo basso a sinistra."""
    rng = np.random.default_rng(seme)
    T = kit.TILE[nome]
    y, x = np.mgrid[0:n, 0:n]
    u = (((x + 0.5) / n * T - (cx - w / 2) + 0.05) % T - 0.05) / w
    v = (((y + 0.5) / n * T - (cz + ZB - h / 2) + 0.05) % T - 0.05) / h
    f = lambda a, b: soffio(rng, n, a, b)                   # noqa: E731
    norma = lambda s: (s - s.mean()) / s.std()              # noqa: E731
    du, dv = 0.035 * norma(f(5, 5)), 0.035 * norma(f(5, 5))
    basso, alto = fondo
    k = np.clip(v, 0, 1)[..., None]
    t = np.array(basso) * (1 - k) + np.array(alto) * k
    for colore, a, b, ra, rb, forza in figure:
        q = np.clip(2.2 - 2.0 * np.sqrt(((u + du - a) / ra) ** 2 + ((v + dv - b) / rb) ** 2), 0, 1)[..., None] * forza
        t = t * (1 - q) + np.array(colore) * q
    s = np.clip((norma(f(9, 7) + 0.6 * f(2, 2)) - 0.55) / 1.2, 0, 1)[..., None] * 0.55       # scrostature
    t = t * (1 - s) + np.array((0.66, 0.60, 0.52)) * s
    return salva(nome, np.clip(t * (1 + rng.uniform(-0.03, 0.03, (n, n)))[..., None], 0, 1), FILE)


# ---- chiusura --------------------------------------------------------------------------------------------------------------------------------
def occhi(w, alto, fondo, davanti=18.0, altri=()):
    """punti da cui si guarda il modello: davanti a tutte le quote, sui fianchi, dietro e dall'alto. fondo = d del retro (negativo)."""
    xs = [w * k for k in (-1.7, -1.0, -0.72, -0.45, -0.2, 0.0, 0.2, 0.45, 0.72, 1.0, 1.7)]
    p = [(x, d, 1.6) for x in xs for d in (1.3, 3.0, 6.0, 11.0, davanti)] + [(x, d, alto * h) for x in xs for d in (0.9, 3.0, 8.0) for h in (0.25, 0.42, 0.58, 0.72, 0.85, 0.97, 1.15)]
    p += [(s * (w + e), fondo * k, alto * h) for s in LAT for e in (2.0, 6.0, 14.0) for k in (0.03, 0.2, 0.4, 0.6, 0.8, 1.0) for h in (0.1, 0.45, 0.8, 1.2, 1.6)]
    p += [(x, fondo - 5, alto * h) for x in xs[1::2] for h in (0.12, 0.5, 0.9, 1.4)] + [(x, fondo * k, alto * 1.8) for x in xs[1::2] for k in (0.1, 0.4, 0.7, 1.0)]
    return [(x, -5 - d, z + ZB) for x, d, z in p + list(altri)]


def costruisci(pezzi, masse, fermi, via, texture, vista, tieni=None, semplici=None):
    """pezzi = [funzione]; masse = i pochi blocchi delle collisioni; fermi / via = materiali che da lontano restano com'erano o spariscono;
    texture() = {materiale: immagine}; semplici = {materiale: spec di pietre_texture}; vista = occhi(...); tieni(x, d, z) = facce da non toccare."""
    bozza = "bozza" in sys.argv
    kit.P = _punto
    kit.start()
    kit.set_frame((-12.0, -5.0), (12.0, -5.0))
    sol = scultura.collisioni_inizio()
    sol(False)
    prima = 0
    for f in list(pezzi) + [lambda: solo_urto(masse)]:
        f()
        n = sum(len(q) - 2 for p in kit.parts.values() for q in p[1])
        if bozza:
            print("pezzo", f.__name__, n - prima)
        prima = n
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"], ob["lod1_via"] = 0.10, ",".join(fermi), ",".join([*GEMELLI, *via])
    if not bozza:
        t = (lambda c: tieni(c[0], -5 - c[1], c[2] - ZB)) if tieni else None
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=vista, suolo=-0.3, tieni=t))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    img = scultura.pietre_texture(FILE, 1700 + len(ID), semplici or {})
    img.update(texture())
    img.update({a: img[b] for a, b in GEMELLI.items()})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()
