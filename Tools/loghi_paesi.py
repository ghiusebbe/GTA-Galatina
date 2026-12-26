#!/usr/bin/env python3
"""Disegna i loghi dei paesi (il nome in grande che appare la prima volta che ci si arriva) nello stile di quelli già nel gioco:
lettere scolpite di un materiale del posto, bordo, spessore, contorno scuro, un disegnino per lato.

Uso:  python3 Tools/loghi_paesi.py [paese...]                      scrive in Tools/grafiche_ia/loghi/ e in Resources/Salento/Loghi/
      python3 Tools/loghi_paesi.py --prova <cartella> [paese...]   in un'altra cartella, senza toccare il gioco
I disegnini li fa prima Tools/loghi_figure.py (Blender) in Tools/sorgenti/loghi/. Un logo nuovo è una funzione in fondo al file col nome del
paese (l'id di world.json), segnata con @logo. Misure in pixel su una tela di 2400 x 1100; all'uscita diventa larga 1024.
Serve: pip install numpy pillow scipy fonttools shapely uharfbuzz. Metodo: skill salento-grafiche.
"""
import math
import os
import re
import sys
import uuid

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as sfoca, label
from scipy.spatial import cKDTree

from lettere import contorni
from stemmi import ORO, RIFLESSO, LUCE, Tela, allarga, edt, metallo, rilievo, rumore, stringi

QUI = os.path.dirname(os.path.abspath(__file__))
FIGURE = os.path.join(QUI, "sorgenti", "loghi")
GIOCO = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Loghi")
W, H = 2400, 1100
SCURO = (.075, .050, .045)
LOGHI = {}


def logo(f):
    LOGHI[f.__name__] = f
    return f


def rgb(esa):
    return np.array([int(esa[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


# ---------------------------------------------------------------- sagome
def riempi(anelli):
    """Anelli in pixel -> sagoma (un anello dentro l'altro è un buco), con i bordi netti."""
    o = Image.new("1", (W, H))
    for a in anelli:
        t = Image.new("1", (W, H))
        ImageDraw.Draw(t).polygon([tuple(p) for p in a], fill=1)
        o = ImageChops.logical_xor(o, t)
    return np.asarray(o).copy()


def fitto(a, passo=12):
    """Aggiunge punti sui lati lunghi, così una scritta si può curvare."""
    out = []
    for p, q in zip(a, a[1:] + a[:1]):
        n = max(1, int(math.dist(p, q) / passo))
        out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
    return out


def scritta(t, font, cx, cy, larg, alt=None, spazio=0., peso=None, grasso=0., arco=0., tira=1., storce=None):
    """Scritta centrata in (cx, cy). arco: pixel di cui i capi scendono; tira: lettere più alte di tanto; storce(x, y): spostamento di ogni punto."""
    a = contorni(t, font, larg, spazio=spazio, peso=peso, allarga=grasso, alt=alt, tondo=2.)
    mezza, out = max(abs(x) for r in a for x, _ in r), []
    for r in a:
        q = []
        for x, y in fitto([tuple(p) for p in r]):
            y = y * tira - arco * (x / mezza)**2
            dx, dy = storce(x, y) if storce else (0, 0)
            q.append((cx + x + dx, cy - y - dy))
        out.append(q)
    return riempi(out)


def sotto(m, k):
    """La sagoma strisciata k pixel in giù e un po' a destra: lo spessore delle lettere."""
    o = m.copy()
    for i in range(1, k + 1):
        o |= np.roll(np.roll(m, i, 0), round(i * .28), 1)
    return o


# ---------------------------------------------------------------- luce e materiali
def luce(c, n, amb=.50, dif=.72, lucido=.25, duro=26):
    """Colore dipinto con questo rilievo, illuminato da in alto a sinistra."""
    d = np.clip(n @ LUCE, 0, 1)
    s = np.clip(n @ RIFLESSO, 0, 1)**duro * (n[..., 2] < .985)
    return c * (amb + dif * d)[..., None] + (lucido * s)[..., None]


def sfuma(colori, y0, y1):
    """Colori dall'alto in basso: [(quota da 0 a 1, "#esa")...]"""
    v = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)
    c = np.stack([np.interp(v, [q for q, _ in colori], [rgb(e)[i] for _, e in colori]) for i in range(3)], 1)
    return np.repeat(c[:, None, :], W, 1).astype(np.float32)


def tinto(esa):
    return np.ones((H, W, 1), np.float32) * (rgb(esa) if isinstance(esa, str) else np.array(esa, np.float32))


def corpo(t, m, bordo, spesso, fianco, contorno=9):
    """Tutto quello che sta sotto la faccia delle lettere: contorno scuro e fianco. m: lettere; bordo: quanto sporge la cornice."""
    base = allarga(m, bordo)
    tutto = sotto(base, spesso)
    t.metti(allarga(tutto, contorno), tinto(SCURO))
    ombra = .72 + .28 * np.clip(rumore(H, W, 60, 8, 3) * 1.6 - .3, 0, 1)
    t.metti(tutto, tinto(fianco) * ombra[..., None])
    t.metti(allarga(base, 2.5), tinto(SCURO))
    return base


def disegno(t, nome, x, base, alto, contorno=8, specchio=False, gradi=0., vivo=1.12):
    """Un disegnino di Tools/loghi_figure.py: x del centro, y della base, altezza; col contorno scuro come le lettere."""
    im = Image.open(os.path.join(FIGURE, nome + ".png")).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox())
    if specchio:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if gradi:
        im = im.rotate(gradi, Image.BICUBIC, expand=True)
    im = im.resize((round(im.width * alto / im.height), round(alto)), Image.LANCZOS)
    tela = Image.new("RGBA", (W, H))
    tela.paste(im, (round(x - im.width / 2), round(base - im.height)))
    v = np.asarray(tela).astype(np.float32) / 255
    a, c = v[..., 3], v[..., :3]
    g = (c @ np.array([.3, .59, .11], np.float32))[..., None]
    c = np.clip(((g + (c - g) * vivo) - .5) * 1.08 + .5, 0, 1)
    t.metti(allarga(a > .5, contorno), tinto(SCURO))
    t.c = t.c * (1 - a[..., None]) + c * a[..., None]
    t.a = np.maximum(t.a, a)


def tessere(m, passo, scegli, seme=1, malta=(.30, .25, .20)):
    """Mosaico: file di tessere che seguono il contorno, come quello vero. scegli(fila, caso) -> colore di ogni tessera."""
    from skimage.measure import find_contours
    yy, xx = np.nonzero(m)
    dove = edt(np.pad(m, 1))[1:-1, 1:-1]
    d, qui = dove[yy, xx], np.stack([xx, yy], 1)
    fila, s = np.floor(d / passo).astype(int), np.zeros(len(d))
    for f in range(fila.max() + 1):
        linee = [c[:, ::-1] for c in find_contours(sfoca(dove, 1.), (f + .5) * passo)]   # la linea di mezzo della fila: tessere tutte uguali
        if not linee:
            fila[fila == f] = f - 1                                                      # il cuore del tratto va con la fila prima
            qua = (fila == f - 1) & (s == 0)
        else:
            punti, giro, inizio = [], [], 1.
            for c in linee:
                k = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]) / passo
                giro.append(k * max(1, round(k[-1])) / max(k[-1], 1e-6) + inizio)         # un numero intero di tessere per giro
                punti.append(c)
                inizio += math.ceil(k[-1]) + 3
            punti, giro = cKDTree(np.vstack(punti)), np.concatenate(giro)
            qua = fila == f
        s[qua] = giro[punti.query(qui[qua])[1]]
    lungo = np.floor(s).astype(int)
    r = np.random.default_rng(seme).random((4096, 3))
    k = (lungo * 7919 + fila * 104729) % 4096
    col = scegli(fila, lungo, r[k]) * (.86 + .28 * r[k][:, 2:3])
    fu, fv = s - lungo, d / passo - fila
    orlo = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    pieno = np.clip((orlo - .05) / .09, 0, 1)[:, None]
    alto = .05 * ((1 - fv) + (1 - fu) - 1)[:, None]                                # ogni tessera ha un filo di luce suo
    out = np.zeros((H, W, 3), np.float32)
    out[yy, xx] = np.array(malta, np.float32) * (1 - pieno) + np.clip(col + alto, 0, 1) * pieno
    return out


def pacchia(t, y0, y1):
    """Riflesso largo di vetro o vernice lucida nella metà alta delle lettere."""
    v = np.clip(1 - np.abs((t.Y - y0) / (y1 - y0) - .28) / .24, 0, 1)
    return (v**.6 * (.7 + .6 * (rumore(H, W, 420, 5, 2) - .3)))[..., None]


def salva(t, nome, cartelle, larg=1024):
    c = np.clip(t.c + np.random.default_rng(1).normal(0, .008, (H, W, 1)).astype(np.float32), 0, 1)
    ys, xs = np.nonzero(t.a.max(1) > .02)[0], np.nonzero(t.a.max(0) > .02)[0]
    im = Image.fromarray((np.dstack([c * t.a[..., None], t.a]) * 255).round().astype(np.uint8), "RGBA").crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1))
    im = np.asarray(im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)).astype(np.float32) / 255
    col = np.where(im[..., 3:] > .003, im[..., :3] / np.maximum(im[..., 3:], .003), 0)
    im = Image.fromarray((np.clip(np.dstack([col, im[..., 3]]), 0, 1) * 255).round().astype(np.uint8), "RGBA")
    for d in cartelle:
        os.makedirs(d, exist_ok=True)
        im.save(os.path.join(d, nome + ".png"), optimize=True)
    print(nome, im.size)


# ---------------------------------------------------------------- i loghi
@logo
def santamaria():
    """Cartolina degli anni '80: tramonto dentro le lettere, i quattro torrioni, l'onda."""
    t = Tela(W, H)
    disegno(t, "quattro_colonne", 1200, 405, 262)
    # l'onda, dietro ad "AL BAGNO"
    x = np.arange(300, 2101, 2.)
    v = (x - 1200) / 900
    cima = 792 - 58 * (1 - np.abs(np.sin((x - 300) / 1800 * math.pi * 8)))**1.5 * (1 - .5 * v**2)
    fondo = 800 + 95 * np.sqrt(np.clip(1 - v**2, 0, 1))
    onda = riempi([list(zip(x, cima)) + list(zip(x[::-1], fondo[::-1]))])
    t.metti(allarga(onda, 9), tinto(SCURO))
    mare = sfuma([(0, "#46b9dc"), (.45, "#1f86bd"), (1, "#124f86")], 745, 895)
    t.metti(onda, luce(mare, rilievo(onda, "tondo", 26, .9, 4), .55, .62, .3))
    schiuma = onda & ~np.roll(onda, 13, 0)
    t.metti(schiuma, tinto("#f2fbff"))
    riga = onda & (np.abs(t.Y - np.interp(t.X, x, cima) - 44) < 3.5) & (np.abs(t.X - 1200) < 800) & (np.sin(t.X / 46) > -.35)
    t.metti(riga, tinto("#9fdcef"))
    for testo, cy, larg, arco, b, giu, y0, y1 in (("SANTA MARIA", 520, 1940, 46, 17, 24, 365, 650), ("AL BAGNO", 790, 820, 0, 13, 17, 722, 850)):
        m = scritta(testo, "LilitaOne.ttf", 1200, cy, larg, spazio=.035, arco=arco)
        base = corpo(t, m, b, giu, "#7a1d4e")
        t.metti(base, luce(tinto("#fff0cf"), rilievo(base, "tondo", b * .75, .9, 2), .56, .56, .2))
        t.metti(allarga(m, 3), tinto("#5a1238"))
        c = sfuma([(0, "#ffe352"), (.30, "#ffc02e"), (.52, "#ff7f2a"), (.74, "#f8386f"), (1, "#c61d86")], y0, y1)
        f = luce(c, rilievo(m, "tondo", 24, .85, 2.5), .60, .56, .45, 18)
        t.metti(m, np.clip(f + pacchia(t, y0, y1) * .16, 0, 1))
        lampo = stringi(m, 9) & ~stringi(m, 13) & (np.roll(np.roll(m, 24, 0), 17, 1) == 0)
        t.metti(lampo, tinto("#fffbe6"))
    return t


@logo
def santacaterina():
    """Smalto turchese e oro come le ville Liberty; buganvillea e torre."""
    t = Tela(W, H)
    disegno(t, "torre_scoglio", 2180, 668, 355, specchio=True)
    disegno(t, "buganvillea", 158, 684, 365)
    m = scritta("SANTA CATERINA", "CinzelDecorative-Black.ttf", 1165, 520, 1790, spazio=.022, grasso=5, tira=1.32)
    base = corpo(t, m, 11, 20, "#6d430f")
    t.metti(base, metallo(t, rilievo(base, "tondo", 9, .95, 2), ORO, .46, 3, .10, .10))
    t.metti(allarga(m, 2), tinto((.03, .10, .13)))
    c = sfuma([(0, "#5fd6e2"), (.45, "#1ca2bf"), (1, "#0b5f88")], 400, 645)
    n = rilievo(m, "tondo", 15, .85, 2.2)
    t.metti(m, np.clip(luce(c, n, .58, .56, .55, 20) + pacchia(t, 410, 645) * .15, 0, 1))
    return t


@logo
def aradeo():
    """Lettere di cartapesta, ognuna di un colore, fra una maschera e una trombetta."""
    t = Tela(W, H)
    disegno(t, "maschera", 205, 752, 400, gradi=8)
    disegno(t, "trombetta", 2190, 740, 370)
    f, larghe = "TitanOne-Regular.ttf", []
    for q in "ARADEO":
        a = contorni(q, f, 1000, alt=1000, tondo=2.)
        larghe.append((max(p[0] for r in a for p in r) * 2) / (max(p[1] for r in a for p in r) * 2))
    alt, aria = 306, 12
    x = 1205 - (sum(larghe) * alt + aria * 5) / 2
    colori = ("#e2312a", "#f8bf1d", "#2467c4", "#f27a1c", "#8a3fae", "#2fa9d6")
    lettere = []
    for i, (q, l) in enumerate(zip("ARADEO", larghe)):
        g = math.radians((-6, 4, -3, 5, -4, 6)[i])
        gira = lambda px, py, g=g: (px * math.cos(g) - py * math.sin(g) - px, px * math.sin(g) + py * math.cos(g) - py)
        lettere.append(scritta(q, f, x + l * alt / 2, 560 + (14, -12, 8, -14, 10, -8)[i], l * alt, storce=gira))
        x += l * alt + aria
    tutte = np.any(lettere, 0)
    base = corpo(t, tutte, 13, 26, "#7c3d1c")
    t.metti(base, luce(tinto("#fff1d2"), rilievo(base, "tondo", 11, .9, 2), .56, .56, .1))
    # la carta: strisce incollate una sull'altra, pennellate, bozzi
    r = np.random.default_rng(6)
    strisce, quale = Image.new("L", (W, H)), 0
    for _ in range(900):
        cx, cy, a, l, h = r.uniform(400, 2000), r.uniform(330, 790), r.uniform(0, math.pi), r.uniform(40, 85), r.uniform(16, 30)
        p = [(cx + u * l * math.cos(a) - v * h * math.sin(a), cy + u * l * math.sin(a) + v * h * math.cos(a)) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        ImageDraw.Draw(strisce).polygon(p, fill=int(r.integers(60, 256)))
    carta = np.asarray(strisce).astype(np.float32) / 255
    bozzi = sfoca(carta, 1.4) * 1.3 + rumore(H, W, 110, 3, 2) * 14
    pennello = np.asarray(Image.fromarray(np.random.default_rng(2).random((H // 3, W // 60)).astype(np.float32)).resize((W, H), Image.BICUBIC))
    for m, c in zip(lettere, colori):
        t.metti(allarga(m, 3), tinto(rgb(c) * .35))
        n = rilievo(m, "gonfio", 46, .60, 3, bozzi)
        k = tinto(c) * (.84 + .20 * carta + .14 * (pennello - .5))[..., None]
        t.metti(m, np.clip(luce(k, n, .60, .58, .16, 14), 0, 1))
    vicino = allarga(tutte, 26)
    posti = r.permutation(np.argwhere(stringi(vicino, 6)))
    presi, tinte = [], ("#f8bf1d", "#e2312a", "#2fa9d6", "#ffffff", "#5fb548", "#f27aa8")
    for y, x in posti:                                                                 # coriandoli attaccati alle lettere
        if len(presi) == 26:
            break
        if all((x - a)**2 + (y - b)**2 > 135**2 for a, b in presi) and 350 < y < 780:
            presi.append((x, y))
            a, s = r.uniform(0, 3), r.uniform(13, 17)
            p = t.poli([(x + s * math.cos(a + k * math.pi / 2 + .5), y + s * math.sin(a + k * math.pi / 2 + .5)) for k in range(4)]) if len(presi) % 2 else t.ovale(x, y, s, s * .85)
            t.metti(allarga(p, 4), tinto(SCURO))
            t.metti(p, luce(tinto(tinte[len(presi) % 6]), rilievo(p, "tondo", 5, .8, 1), .62, .5, .1))
    return t


@logo
def casarano():
    """Il cielo stellato della cupola di Casaranello, a mosaico."""
    t = Tela(W, H)
    disegno(t, "chiesetta", 2165, 722, 300)
    notte = np.array([rgb("#1f4aa6"), rgb("#2a62c4"), rgb("#193a86"), rgb("#3d7fd6")])
    oro, rosso = rgb("#f0b93a"), rgb("#b5301f")

    def cielo(fila, lungo, r):
        c = notte[(r[:, 0] * 4).astype(int) % 4]
        c = np.where((r[:, 1] > .955)[:, None], rgb("#f4ecd2"), c)
        return np.where((fila == 0)[:, None], np.where((lungo % 2 == 0)[:, None], oro, rosso), c)
    m = scritta("CASARANO", "AlfaSlabOne.ttf", 1175, 560, 1640, spazio=.045, grasso=3, tira=1.24)
    base = corpo(t, m, 9, 20, "#6b4a20")
    t.metti(base, luce(tinto("#e9d3a2"), rilievo(base, "tondo", 8, .9, 2), .56, .54, .1))
    n = rilievo(m, "tondo", 10, .55, 2.5, rumore(H, W, 14, 3, 2) * 1.8)
    t.metti(m, np.clip(luce(tessere(m, 12.5, cielo), n, .62, .56, .22, 22), 0, 1))
    r, d, posti = np.random.default_rng(3), edt(m), []
    cand = np.argwhere(d > 24)
    for y, x in cand[np.argsort(-d[cand[:, 0], cand[:, 1]] + r.random(len(cand)) * 14)]:                 # le stelle, dove il tratto è largo
        if all((x - a)**2 + (y - b)**2 > 74**2 for a, b in posti):
            posti.append((x, y))
    for i, (x, y) in enumerate(posti):
        s = 21 if i % 3 else 25
        p = t.poli([(x + (s if k % 2 == 0 else s * .40) * math.cos(k * math.pi / 8 + math.pi / 2), y + (s if k % 2 == 0 else s * .40) * math.sin(k * math.pi / 8 + math.pi / 2)) for k in range(16)])
        t.metti(allarga(p, 2.5), tinto((.05, .08, .19)))
        t.metti(p, luce(tinto("#ffd45c" if i % 4 else "#fff6dc"), rilievo(p, "scalpello", 9, .8, 1), .66, .52, .3))
    # la stella grande
    x, y = 225, 560
    p = t.poli([(x + (165 if k % 2 == 0 else 78) * math.sin(k * math.pi / 8), y - (165 if k % 2 == 0 else 78) * math.cos(k * math.pi / 8)) for k in range(16)])
    base = corpo(t, p, 9, 16, "#6b4a20")
    t.metti(base, luce(tinto("#e9d3a2"), rilievo(base, "tondo", 8, .9, 2), .56, .54, .1))
    ori = np.array([rgb("#f7cf55"), rgb("#eab02f"), rgb("#ffe08a"), rgb("#d69520")])
    c = tessere(p, 13, lambda f, l, r: np.where((f == 0)[:, None], rosso, ori[(r[:, 0] * 4).astype(int) % 4]), 5)
    t.metti(p, np.clip(luce(c, rilievo(p, "scalpello", 66, .42, 2, rumore(H, W, 14, 3, 2) * 1.8), .60, .58, .30, 16), 0, 1))
    return t


@logo
def torresangiovanni():
    """Scacchi bianchi e neri come il faro, bordo giallo sole."""
    t = Tela(W, H)
    disegno(t, "ombrellone", 2165, 800, 455)
    disegno(t, "faro_scacchi", 262, 800, 500)
    for testo, cy, larg, b, giu, q, x0, y0 in (("TORRE", 378, 640, 15, 18, 42, 880, 252), ("SAN GIOVANNI", 644, 1590, 17, 24, 56, 500, 504)):
        m = scritta(testo, "LilitaOne.ttf", 1200, cy, larg, spazio=.05, grasso=5, tira=1.16)
        base = corpo(t, m, b, giu, "#a8620c")
        t.metti(base, luce(sfuma([(0, "#ffe04a"), (1, "#ffb012")], cy - 125, cy + 125), rilievo(base, "tondo", b * .8, .95, 2), .58, .58, .4))
        t.metti(allarga(m, 4), tinto((.05, .04, .04)))
        nero = (np.floor((t.X - x0) / q) + np.floor((t.Y - y0) / q)) % 2 == 0
        c = np.where(nero[..., None], rgb("#2b2b33"), rgb("#f8f5ec")) * (.93 + .14 * (rumore(H, W, 40, 4, 4) - .5))[..., None]
        f = luce(c, rilievo(m, "tondo", 14, .9, 2), .60, .56, .40, 20)
        t.metti(m, np.clip(f + pacchia(t, cy - 125, cy + 125) * .07, 0, 1))
    return t


@logo
def corsano():
    """Roccia di scogliera spaccata col sale nelle crepe: la via dei contrabbandieri di sale."""
    t = Tela(W, H)
    disegno(t, "lanterna", 2155, 764, 430)
    disegno(t, "sacco_sale", 268, 764, 335)
    r = np.random.default_rng(9)
    sega = [(rumore(H, W, 46, 20 + i, 3) - .5) * 15 for i in (0, 1)]
    m = scritta("CORSANO", "ArchivoBlack.ttf", 1195, 575, 1560, spazio=.035, grasso=5, tira=1.24,
                storce=lambda x, y: tuple(float(s[int(580 - y) % H, int(1195 + x) % W]) for s in sega))
    base = corpo(t, m, 14, 26, "#0d1d3d")
    t.metti(base, luce(tinto("#24457e"), rilievo(base, "tondo", 11, .95, 2), .52, .62, .25))
    t.metti(allarga(m, 3), tinto((.05, .055, .07)))
    p = r.random((230, 2)) * [W, H * .6] + [0, H * .22]                                  # i massi: ognuno con la sua faccia e il suo grigio
    dx, dy = ((rumore(H, W, 70, 31 + i, 3) - .5) * 46 for i in (0, 1))
    yy, xx = np.nonzero(m)
    d, i = cKDTree(p).query(np.stack([xx + dx[yy, xx], yy + dy[yy, xx]], 1), k=2)
    pend, grigi = r.normal(0, .17, (len(p), 2)), r.uniform(.88, 1.10, len(p))
    n = rilievo(m, "scalpello", 34, .62, 2.2, rumore(H, W, 26, 5, 5) * 9)
    n[yy, xx, :2] += pend[i[:, 0]]
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    c = sfuma([(0, "#b9b5aa"), (.5, "#94938f"), (1, "#6b7078")], 440, 720) * (.80 + .40 * rumore(H, W, 18, 6, 5))[..., None]
    c[yy, xx] *= grigi[i[:, 0]][:, None]
    f = luce(c, n, .46, .74, .06, 14)
    largo = np.zeros((H, W), np.float32)
    largo[yy, xx] = d[:, 1] - d[:, 0]
    apre = 1 + 17 * np.clip(rumore(H, W, 150, 12, 3) - .36, 0, 1)
    crepa = m & (largo < apre)
    f = np.where((m & (largo < apre + 5))[..., None], f * .42, f)
    sale = luce(tinto("#f6fafd") * (.86 + .22 * rumore(H, W, 7, 13, 2))[..., None], rilievo(crepa, "tondo", 5, 1., 1), .66, .46, .2)
    f = np.where(crepa[..., None], sale, f)
    orlo = m & ~np.roll(np.roll(m, 7, 0), 2, 1) & (rumore(H, W, 75, 15, 4) > .53)           # e un po' posato sugli spigoli in alto
    f = np.where(orlo[..., None], tinto("#f4f8fb") * (.88 + .18 * rumore(H, W, 7, 14, 2))[..., None], f)
    t.metti(m, np.clip(f, 0, 1))
    return t


def main(arg):
    cartelle, prova = [os.path.join(QUI, "grafiche_ia", "loghi"), GIOCO], False
    if arg and arg[0] == "--prova":
        cartelle, arg, prova = [arg[1]], arg[2:], True
    for nome in arg or LOGHI:
        salva(LOGHI[nome](), nome, cartelle)
        meta = os.path.join(GIOCO, nome + ".png.meta")
        if not prova and not os.path.exists(meta):
            with open(os.path.join(GIOCO, "castro.png.meta"), encoding="utf-8") as fp:
                testo = re.sub(r"guid: \w+", "guid: " + uuid.uuid4().hex, fp.read(), count=1)
            with open(meta, "w", encoding="utf-8") as fp:
                fp.write(testo)


@logo
def squinzano():
    """Ottone lucido come gli strumenti della sua banda, sul blu della divisa cogli alamari d'oro."""
    t = Tela(W, H)
    disegno(t, "grancassa", 262, 742, 400)
    disegno(t, "cornetta", 2112, 684, 345)
    m = scritta("SQUINZANO", "AbrilFatface.ttf", 1185, 560, 1590, spazio=.035, grasso=7, tira=1.30)
    base = corpo(t, m, 19, 24, "#0c1a44")
    stoffa = sfuma([(0, "#2f55b4"), (1, "#1b3580")], 430, 700) * (.92 + .16 * rumore(H, W, 5, 7, 2))[..., None]
    t.metti(base, luce(stoffa, rilievo(base, "tondo", 13, .9, 2), .56, .56, .12))
    filo = stringi(base, 4) & ~stringi(base, 9)
    t.metti(filo, luce(tinto("#f2c14a"), rilievo(filo, "tondo", 3, .8, 1), .62, .5, .4) * (.80 + .20 * np.sign(np.sin((t.X + t.Y) / 5.)))[..., None])
    t.metti(allarga(m, 3), tinto((.10, .06, .03)))
    n = rilievo(m, "tondo", 17, .85, 2.2)
    f = metallo(t, n, ORO, .44, 3, .08, .06)
    t.metti(m, np.clip(f * 1.10 + pacchia(t, 440, 690) * .16, 0, 1))
    return t


@logo
def frigole():
    """Canne palustri legate con lo spago, sull'acqua verde dei canali: il borgo nato bonificando la palude di Acquatina."""
    t = Tela(W, H)
    disegno(t, "mazzesorde", 330, 770, 480)
    disegno(t, "folaga", 2095, 772, 350, specchio=True)
    r = np.random.default_rng(31)
    m = scritta("FRIGOLE", "LilitaOne.ttf", 1165, 562, 1400, spazio=.045, grasso=6, tira=1.12)
    base = corpo(t, m, 17, 26, "#0b3a3c")
    t.metti(base, luce(sfuma([(0, "#2f8f86"), (1, "#176063")], 420, 710) * (.88 + .24 * rumore(H, W, 26, 41, 3))[..., None], rilievo(base, "tondo", 12, .9, 2), .54, .60, .3))
    t.metti(allarga(m, 3), tinto((.10, .07, .03)))
    passo, onda = 25., (rumore(H, W, 190, 42, 2) - .5) * 26                              # le canne, dritte ma non troppo
    u = (t.X + onda + t.Y * .035) / passo
    quale, dentro = np.floor(u).astype(int), (u % 1) * 2 - 1
    tinte = np.stack([rgb(e) for e in ("#e3c56c", "#d2ad55", "#c9b863", "#ecd488", "#b99a48", "#d9c06a")])[r.integers(0, 6, 400)] * r.uniform(.90, 1.06, 400)[:, None]
    c = tinte[quale % 400] * (.90 + .20 * rumore(H, W, 9, 43, 3))[..., None]
    nodo = np.abs((t.Y + r.uniform(0, 150, 400)[quale % 400]) % 150 - 75) < 3.2          # i nodi, uno ogni tanto su ogni canna
    c = np.where(nodo[..., None], c * .70, c)
    n = rilievo(m, "tondo", 15, .75, 2.)
    n[..., 0] += dentro * .45
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    f = luce(c, n, .56, .66, .20, 18) * (1 - .36 * np.clip(np.abs(dentro) - .72, 0, 1) / .28)[..., None]
    for y in (478, 652):                                                                 # due giri di spago
        v = t.Y - y - 5 * np.sin(t.X / 170.)
        giro = m & (np.abs(v) < 17)
        f = np.where((m & (np.abs(v - 5) < 23))[..., None], f * .55, f)
        ns = np.dstack([np.zeros((H, W)), v / 17 * .7, np.ones((H, W))]).astype(np.float32)
        ns /= np.linalg.norm(ns, axis=2, keepdims=True)
        f = np.where(giro[..., None], luce(tinto("#b5653a"), ns, .50, .62, .1) * (.72 + .28 * np.clip(np.sin((t.X + v * 1.3) / 3.6) * 1.6, -1, 1))[..., None], f)
    t.metti(m, np.clip(f, 0, 1))
    return t


@logo
def sanpancrazio():
    """Lamiera d'aereo coi rivetti, dal campo d'aviazione della guerra: i pannelli, qualcuno verniciato d'oliva e scrostato."""
    t = Tela(W, H)
    disegno(t, "focara", 2128, 812, 452)
    disegno(t, "bombardiere", 520, 500, 335)
    r = np.random.default_rng(23)
    for testo, cy, cx, larg, b, giu, passo, alti in (("SAN", 380, 1180, 520, 15, 20, 128, 118), ("PANCRAZIO", 652, 1085, 1700, 17, 26, 176, 136)):
        m = scritta(testo, "ArchivoBlack.ttf", cx, cy, larg, spazio=.045, grasso=4, tira=1.18)
        base = corpo(t, m, b, giu, "#2c3216")
        t.metti(base, luce(tinto("#7c8544") * (.88 + .24 * rumore(H, W, 40, 51, 3))[..., None], rilievo(base, "tondo", b * .75, .9, 2), .54, .62, .2))
        t.metti(allarga(m, 3), tinto((.06, .065, .05)))
        riga = np.floor((t.Y - cy) / alti + .5).astype(int)                              # i pannelli, a file sfalsate
        u = (t.X + (riga % 2) * passo * .5) / passo
        col, dx, dy = np.floor(u).astype(int), (u % 1) * passo, ((t.Y - cy) / alti + .5) % 1 * alti
        k = (riga * 37 + col * 11) % 97
        tono, piega = r.uniform(.90, 1.05, 97)[k], r.normal(0, .075, 97)[k]
        c = sfuma([(0, "#eef2f4"), (.45, "#c3cbd0"), (.55, "#a9b2b8"), (1, "#d6dcdf")], cy - 130, cy + 130) * tono[..., None]
        c = c * (.95 + .10 * rumore(H, W, 3, 52, 2) * (.6 + .4 * np.sin(t.Y / 1.7)))[..., None]    # la satinatura
        dipinto = (r.random(97)[k] < .17) & (rumore(H, W, 26, 53, 4) > .44)              # vernice oliva, scrostata sugli orli
        c = np.where(dipinto[..., None], rgb("#8b9450") * (.90 + .2 * rumore(H, W, 16, 54, 3))[..., None], c)
        n = rilievo(m, "scalpello", 17, .8, 2.)
        n[..., 1] += piega
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        f = luce(c, n, .52, .60, .42, 20)
        dritto = np.minimum(np.minimum(dx, passo - dx), np.minimum(dy, alti - dy))
        f = np.where((m & (dritto < 2.2))[..., None], f * .48, f)                        # le giunte
        f = np.where((m & (dritto >= 2.2) & (dritto < 4.2))[..., None], np.clip(f * 1.14, 0, 1), f)
        q = 21.                                                                          # i rivetti, in fila lungo le giunte
        vx, vy = np.where(dx < passo / 2, dx, dx - passo), np.where(dy < alti / 2, dy, dy - alti)
        for p, s in ((np.abs(vx) - 12, (dy % q) - q / 2), (np.abs(vy) - 12, (dx % q) - q / 2)):
            d = np.hypot(p, s)
            qui = stringi(m, 7) & (dritto > 6)
            f = np.where((qui & (d < 6.2))[..., None], f * .62, f)
            tondo = np.clip(1.10 - (p + s) * .055, .72, 1.30)
            f = np.where((qui & (d < 4.4))[..., None], c * tondo[..., None], f)
        t.metti(m, np.clip(f, 0, 1))
    return t


if __name__ == "__main__":
    main(sys.argv[1:])
