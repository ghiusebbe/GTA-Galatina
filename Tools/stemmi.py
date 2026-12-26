#!/usr/bin/env python3
"""Disegna gli stemmi delle marche senza IA: ogni pezzo è una sagoma con un rilievo, illuminata come cromo, smalto o vernice.

Lo stile è quello degli stemmi già nel gioco (Tools/grafiche_ia/marche): cornice sottile di cromo satinato a due gradini,
smalto lucido con piccole crepe, figure e lettere in rilievo dello stesso metallo.
Scrive Tools/grafiche_ia/marche/<marca>.png (256 px sul lato lungo, sfondo trasparente) e la copia in
Assets/Salento/Resources/Salento/Marche/.

Uso:  python3 Tools/stemmi.py [marca...]            tutte, o solo quelle scritte (ducatti pegio reno gip vulva aprilla cagivo moto_guzzo quaddo gilerra chia)
      python3 Tools/stemmi.py --prova <cartella> [marca...]   a 768 px in un'altra cartella, senza toccare il gioco
Serve: pip install numpy pillow scipy
Uno stemma nuovo è una funzione in fondo al file col nome della marca, aggiunta a STEMMI. Metodo: skill salento-grafiche.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as sfoca, shift as sposta
from scipy.spatial import cKDTree

QUI = os.path.dirname(os.path.abspath(__file__))
CARATTERI = os.path.join(QUI, "caratteri")
SAGOME = os.path.join(QUI, "sorgenti", "stemmi")
USCITE = [os.path.join(QUI, "grafiche_ia", "marche"),
          os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Marche")]

LUCE = np.array([-.48, .62, .62]) / np.linalg.norm([-.48, .62, .62])       # da in alto a sinistra
RIFLESSO = (LUCE + [0, 0, 1]) / np.linalg.norm(LUCE + [0, 0, 1])
# colore del metallo secondo quanto guarda in alto: terra calda, orizzonte scuro, metallo piano, cielo chiaro
QUOTE = [-1.2, -.6, -.25, 0, .16, .36, .55, .72, .95, 1.3]
CROMO = [(.46, .41, .37), (.22, .19, .18), (.12, .115, .125), (.27, .265, .28), (.42, .425, .445),
         (.555, .575, .61), (.76, .81, .87), (1, 1, 1), (.72, .80, .90), (.54, .64, .78)]
ORO = [(.42, .27, .12), (.20, .11, .04), (.15, .08, .02), (.34, .20, .06), (.56, .37, .13),
       (.72, .52, .22), (.92, .73, .40), (1, .95, .74), (.84, .66, .38), (.66, .50, .30)]


def rumore(h, w, scala, seme=0, ottave=4):
    r = np.random.default_rng(seme)
    out, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    for i in range(ottave):
        n = r.random((max(2, int(h / scala * 2**i)) + 2, max(2, int(w / scala * 2**i)) + 2)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
        tot += amp
        amp *= .55
    return out / tot


class Tela:
    """Il disegno: colore e trasparenza. Le sagome sono matrici vere/false grandi come la tela."""

    def __init__(s, w, h):
        s.W, s.H = w, h
        s.c, s.a = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
        s.Y, s.X = np.mgrid[0:h, 0:w].astype(np.float32)

    # --- sagome
    def ovale(s, cx, cy, a, b):
        return ((s.X - cx) / a)**2 + ((s.Y - cy) / b)**2 <= 1

    def rett(s, cx, cy, w, h, r):
        im = Image.new("L", (s.W, s.H))
        ImageDraw.Draw(im).rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), r, fill=255)
        return np.asarray(im) > 127

    def poli(s, punti):
        im = Image.new("L", (s.W, s.H))
        ImageDraw.Draw(im).polygon([tuple(p) for p in punti], fill=255)
        return np.asarray(im) > 127

    def _incolla(s, im, larg, cx, cy):
        im = im.crop(im.getbbox())
        im = im.resize((round(larg), round(im.height * larg / im.width)), Image.LANCZOS)
        o = Image.new("L", (s.W, s.H))
        o.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
        return np.asarray(o) > 127

    def figura(s, nome, larg, cx, cy):
        return s._incolla(Image.open(os.path.join(SAGOME, nome + ".png")).convert("L"), larg, cx, cy)

    def testo(s, t, larg, cx, cy, spazio=0., peso=500, carattere="Oswald.ttf"):
        """Scritta dritta larga `larg`, centrata; `spazio` fra le lettere in parti del corpo."""
        f = ImageFont.truetype(os.path.join(CARATTERI, carattere), 400)
        if peso:
            f.set_variation_by_axes([peso])
        x, xs = 0, []
        for i, ch in enumerate(t):
            xs.append(x)
            x += f.getlength(t[i:i + 2]) - (f.getlength(t[i + 1]) if i + 1 < len(t) else 0) + spazio * 400
        im = Image.new("L", (int(x) + 400, 900))
        for ch, q in zip(t, xs):
            ImageDraw.Draw(im).text((200 + q, 150), ch, font=f, fill=255)
        return s._incolla(im, larg, cx, cy)

    def arco(s, t, corpo, cx, cy, raggio, passo=1.9, peso=500, carattere="Oswald.ttf"):
        """Scritta in alto lungo un cerchio (stemmi tondi, come Autonera)."""
        f = ImageFont.truetype(os.path.join(CARATTERI, carattere), int(corpo * 1.4))
        if peso:
            f.set_variation_by_axes([peso])
        larghi = [f.getlength(c) * passo for c in t]
        alto, a, o = f.getbbox("E", anchor="ms"), -sum(larghi) / 2, np.zeros((s.H, s.W), np.uint8)
        for c, w in zip(t, larghi):
            g = Image.new("L", (s.W, s.H))
            ImageDraw.Draw(g).text((cx, cy - raggio + (alto[3] - alto[1]) / 2), c, font=f, fill=255, anchor="ms")
            o = np.maximum(o, np.asarray(g.rotate(-math.degrees((a + w / 2) / raggio), center=(cx, cy), resample=Image.BICUBIC)))
            a += w
        return o > 127

    # --- pittura
    def _ombra(s, m, dx, dy, raggio, k):
        s.c *= 1 - np.clip(sfoca(sposta(m.astype(np.float32), (dy, dx), order=0), raggio) * k, 0, 1)[..., None]

    def metti(s, m, colore, ombra=None, contatto=0.):
        """Posa un pezzo: ombra portata (dx, dy, sfocatura, forza), scuro di contatto tutto intorno, poi il colore."""
        if ombra:
            s._ombra(m, *ombra)
        if contatto:
            s._ombra(m, 0, 0, 5, contatto)
        a = np.clip(sfoca(m.astype(np.float32), .8), 0, 1)
        s.c = s.c * (1 - a[..., None]) + colore * a[..., None]
        s.a = np.maximum(s.a, a)


def allarga(m, r):
    return edt(~m) <= r


def stringi(m, r):
    return edt(m) > r


def liscia(m, r):
    """Arrotonda gli angoli di una sagoma."""
    return sfoca(m.astype(np.float32), r) > .5


def tinta(t, c):
    return np.ones((t.H, t.W, 1), np.float32) * np.array(c, np.float32)


def rilievo(m, tipo, larg, forza=1., morbido=1.5, grana=None):
    """Normali della sagoma: "tondo" (spigolo a quarto di cerchio), "gonfio" (figure), "scalpello" (facce), "incavo"."""
    p = np.clip(edt(m) / larg, 0, 1)
    h = p * larg if tipo == "scalpello" else larg * np.sqrt(np.clip(1 - (1 - p)**2, 0, 1))
    if tipo == "gonfio":
        h = sfoca(h, larg * .10)
    if tipo == "incavo":
        h = -h
    h = sfoca(h, morbido) * forza + (0 if grana is None else grana)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, gy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def metallo(t, n, tab=CROMO, piano=.34, seme=1, macchie=.15, usura=.22):
    """Metallo che riflette cielo e terra. `piano`: quanto è chiaro dove è piatto; `macchie`: riflessi larghi."""
    u = 2 * n[..., 2] * (n[..., 1] * .74 - n[..., 0] * .26) + piano - .16 * (t.Y / t.H - .5) \
        + macchie * (rumore(t.H, t.W, t.W / 2.6, seme, 2) - .5) * 2
    c = np.dstack([np.interp(u, QUOTE, [q[i] for q in tab]) for i in range(3)]).astype(np.float32)
    c += (.42 * np.clip(n @ RIFLESSO, 0, 1)**34 * (n[..., 2] < .97))[..., None]
    fine = rumore(t.H, t.W, t.W / 110, seme + 9, 3) - .5
    sporco = np.clip(rumore(t.H, t.W, t.W / 12, seme + 4, 6) - .53, 0, 1) * usura
    return c * (1 + .13 * fine - sporco * 1.6)[..., None]


def smalto(t, m, colore, seme=3, bordo=.30, riflessi=.13):
    """Smalto lucido: più scuro contro la cornice, un filo di luce in basso, riflessi larghi del cielo, un po' di sporco."""
    d = edt(m)
    v = 1.02 - .12 * (t.Y / t.H - .4) - bordo * np.exp(-d / 16) + .16 * np.exp(-((d - 24) / 9)**2) * (t.Y / t.H)
    r = np.clip(rumore(t.H, t.W, t.W / 3.2, seme, 3) - .5, 0, 1) * 3 * riflessi * np.clip(1.25 - t.Y / t.H, 0, 1.2)
    s = np.clip(rumore(t.H, t.W, t.W / 6, seme + 7, 6) - .58, 0, 1) * .56
    c = np.array(colore, np.float32) * v[..., None] + r[..., None] * np.array([.72, .88, 1.])
    return c * (1 - s[..., None]) + np.array([.36, .34, .30]) * s[..., None]


def crepe(t, m, passo, seme, forza=.20):
    """Crepe sottili nello smalto, solo a zone."""
    r, q = np.random.default_rng(seme), 4
    p = r.random((int(t.W * t.H / passo**2), 2)) * [t.W, t.H]
    gy, gx = np.mgrid[0:t.H:q, 0:t.W:q].astype(float)
    dx, dy = ((rumore(*gx.shape, 30, seme + i) - .5) * passo * .9 for i in (0, 1))
    d, _ = cKDTree(p).query(np.dstack([gx + dx, gy + dy]).reshape(-1, 2), k=2)
    e = np.asarray(Image.fromarray((d[:, 1] - d[:, 0]).reshape(gx.shape).astype(np.float32)).resize((t.W, t.H), Image.BICUBIC))
    a = np.clip(1 - e / 3.2, 0, 1) * m * np.clip((rumore(t.H, t.W, t.W / 4, seme + 2, 3) - .47) * 7, 0, 1) * forza
    t.c = t.c * (1 - a[..., None]) + np.array([.72, .72, .70]) * a[..., None] * .55


def graffi(t, m, quanti=26, seme=3, forza=.12):
    r, im = np.random.default_rng(seme), Image.new("L", (t.W, t.H))
    for _ in range(quanti):
        x, y, a, l = r.random() * t.W, r.random() * t.H, r.normal(-.5, .5), r.random()**2 * t.W * .12 + 8
        ImageDraw.Draw(im).line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=int(80 + r.random() * 175), width=1 + (r.random() < .2))
    g = (np.asarray(im).astype(np.float32) / 255 * m * forza)[..., None]
    t.c = t.c * (1 - g) + np.array([.86, .87, .88]) * g


def cornice(t, est, larg=58, seme=1):
    """Cornice di cromo: labbro tondo, gola scura, filetto. Restituisce la sagoma del campo interno."""
    t.metti(est, metallo(t, rilievo(est, "tondo", larg * .5, .85, 9), seme=seme))
    t.metti(stringi(est, larg * .58), tinta(t, (.10, .095, .10)))
    b = stringi(est, larg * .68)
    t.metti(b, metallo(t, rilievo(b, "tondo", larg * .13, .9, 4), piano=.42, seme=seme + 1))
    return stringi(est, larg)


def pezzo(t, m, larg, tab=CROMO, forza=.8, tipo="tondo", morbido=2.6, piano=.40, seme=5, ombra=(6, 10, 7, .62)):
    """Un pezzo di metallo in rilievo sopra lo smalto: lettera, figura, contorno."""
    t.metti(m, metallo(t, rilievo(m, tipo, larg, forza, morbido), tab, piano, seme, .14), ombra, .62)


def salva(t, nome, cartelle, lato):
    g = np.random.default_rng(1).normal(0, .016, (t.H // 2 + 1, t.W // 2 + 1)).astype(np.float32)      # grana da foto
    c = np.clip(t.c + np.asarray(Image.fromarray(g).resize((t.W, t.H)))[..., None], 0, 1)
    l = (c @ np.array([.3, .59, .11]))[..., None]
    c = np.clip(((l + (c - l) * .95) - .5) * .96 + .5, 0, 1)
    # ridotta coi colori già moltiplicati per la trasparenza, così il bordo non prende un alone
    ys, xs = np.nonzero(t.a.max(1) > .01)[0], np.nonzero(t.a.max(0) > .01)[0]
    im = Image.fromarray((np.dstack([c * t.a[..., None], t.a]) * 255).round().astype(np.uint8), "RGBA").crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1))
    k = lato / max(im.size)
    im = np.asarray(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)).astype(np.float32) / 255
    rgb = np.where(im[..., 3:] > .003, im[..., :3] / np.maximum(im[..., 3:], .003), 0)
    im = Image.fromarray((np.clip(np.dstack([rgb, im[..., 3]]), 0, 1) * 255).round().astype(np.uint8), "RGBA")
    for d in cartelle:
        im.save(os.path.join(d, nome + ".png"))
    print(nome, im.size)


# ---------------------------------------------------------------- gli stemmi (tele da circa 1500 px)
def ducatti():
    t = Tela(1500, 1060)
    i = cornice(t, t.ovale(750, 530, 740, 520))
    t.metti(i, smalto(t, i, (.075, .075, .082), riflessi=.22))
    crepe(t, i, 190, 3)
    graffi(t, i)
    f = liscia(t.poli([(880, 165), (575, 500), (722, 500), (622, 715), (950, 410), (800, 410)]), 5)
    pezzo(t, allarga(f, 13), 11)
    t.metti(f, smalto(t, f, (.90, .66, .12), 5, .35, .05), contatto=.3)
    crepe(t, f, 120, 8, .25)
    pezzo(t, allarga(t.testo("DUCATTI", 640, 750, 800, .10), 2), 11)
    return t


def pegio():
    t = Tela(1130, 1500)
    cx, a = 565, math.radians(20)
    i = cornice(t, t.ovale(cx, 750, 555, 740))
    t.metti(i, smalto(t, i, (.085, .155, .36)))
    crepe(t, i, 190, 5)
    graffi(t, i)

    def P(u, w):                                    # spiga inclinata: u di traverso, w verso la punta
        return cx - 20 + u * math.cos(a) + w * math.sin(a), 655 + u * math.sin(a) - w * math.cos(a)

    def chicco(u, w, giro, lungo, largo):
        q = []
        for k in range(40):
            z = 2 * math.pi * k / 40
            y, x = lungo * math.cos(z), largo * math.sin(z) * (1 - .30 * math.cos(z))
            q.append(P(u + x * math.cos(giro) + y * math.sin(giro), w - x * math.sin(giro) + y * math.cos(giro)))
        return t.poli(q)

    pezzo(t, t.poli([P(-10, -400), P(10, -400), P(8, 330), P(-8, 330)]), 9)
    T = np.linspace(0, 1, 40)
    for s in (-1, 1):
        c = [(s * (8 + 230 * x**1.15), -330 + 250 * math.sin(x * 1.9) - 60 * x * x) for x in T]
        w = [34 * math.sin(math.pi * min(1, x * .93 + .07))**.8 for x in T]
        foglia = [P(u, v + q) for (u, v), q in zip(c, w)] + [P(u, v - q * .55) for (u, v), q in list(zip(c, w))[::-1]]
        pezzo(t, t.poli(foglia), 20, forza=.7, tipo="scalpello", morbido=4)
        for k in range(6):
            resta = [P(s * (48 + k * 2), 40 + k * 60), P(s * (108 + k * 2), 300 + k * 46), P(s * (113 + k * 2), 300 + k * 46), P(s * (57 + k * 2), 40 + k * 60)]
            pezzo(t, t.poli(resta), 4, ombra=(3, 4, 4, .3))
    for k in range(6):
        for s in (-1, 1):
            pezzo(t, chicco(s * 46, -40 + k * 66, s * .38, 66, 31), 30, forza=.9, tipo="gonfio", morbido=3)
    pezzo(t, chicco(0, 372, 0, 74, 32), 30, forza=.9, tipo="gonfio", morbido=3)
    pezzo(t, allarga(t.testo("PEGIÒ", 470, cx, 1205, .12), 2), 11)
    return t


def reno():
    t = Tela(1300, 1500)
    cx, cy, nero = 650, 750, (.10, .10, .105)
    e = liscia(t.poli([(cx + 706 * math.sin(math.radians(60 * k)), cy - 720 * math.cos(math.radians(60 * k))) for k in range(6)]), 20)
    i = cornice(t, e)
    t.metti(i, smalto(t, i, (.90, .68, .13), 4, .30, .05))
    crepe(t, i, 180, 4, .30)
    graffi(t, i, forza=.15)
    f = t.figura("giglio", 560, cx, 645)
    pezzo(t, allarga(f, 11), 10)
    lucido = .30 * np.clip(rilievo(f, "gonfio", 34, .8, 4) @ RIFLESSO, 0, 1)**14
    t.metti(f, smalto(t, f, nero, 6, .1, .05) + lucido[..., None] * np.array([.8, .88, 1]), contatto=.3)
    x = allarga(t.testo("RENÒ", 430, cx, 1100, .13, 600), 3)
    t.metti(x, smalto(t, x, nero, 7, .1, .10), (2, 3, 3, .35), .25)
    return t


def vulva():
    t = Tela(1300, 1500)
    cx = 650
    fianco = [(cx + 615 * (1 if y < .30 else 1 - ((y - .30) / .70)**2.35) * (1 - .03 * math.sin(math.pi * min(1, y / .6))), 95 + 1375 * y)
              for y in np.linspace(0, 1, 120)]
    cima = [(cx + 615 * u, 95 - 62 * (1 - u * u)) for u in np.linspace(-1, 1, 60)]
    i = cornice(t, liscia(t.poli(cima + fianco + [(2 * cx - x, y) for x, y in fianco[::-1]]), 9))
    t.metti(i, smalto(t, i, (.085, .215, .50)))
    crepe(t, i, 190, 6)
    fascia = i & (t.Y < 300 + 40 * ((t.X - cx) / 560)**2)
    pezzo(t, allarga(fascia, 16) & i, 9, ombra=(0, 6, 6, .35))
    t.metti(fascia, smalto(t, fascia, (.88, .67, .17), 4, .30, .05), contatto=.25)
    crepe(t, fascia, 130, 7, .25)
    graffi(t, i, 30)
    pezzo(t, t.figura("cervo", 760, cx, 730), 24, forza=.9, tipo="gonfio", morbido=4.5)
    x = allarga(t.testo("VULVA", 560, cx, 188, .13, 600), 2)
    t.metti(x, smalto(t, x, (.09, .16, .34), 7, .1, .05), (2, 3, 3, .35), .2)
    return t


def gip():
    t = Tela(1500, 860)
    sabbia = (.74, .62, .42)
    i = cornice(t, t.rett(750, 430, 1480, 840, 80), 34)
    n = rilievo(i, "tondo", 12, .6, 1, (rumore(t.H, t.W, 6, 3, 2) - .5) * 1.6)              # vernice opaca, un po' ruvida
    t.metti(i, smalto(t, i, (.205, .215, .165), 4, .25, .05) * (.62 + .52 * np.clip(n @ LUCE, 0, 1))[..., None], contatto=.3)
    f = t.rett(750, 430, 1300, 665, 40) & ~t.rett(750, 430, 1276, 641, 30)
    t.metti(f, smalto(t, f, sabbia, 6, .05, .02), (2, 3, 3, .3), .1)
    x = allarga(t.testo("GIP", 760, 750, 430, .08, 700), 4)
    n = rilievo(x, "tondo", 16, .9, 3)
    t.metti(x, smalto(t, x, sabbia, 8, 0, .03) * (.50 + .70 * np.clip(n @ LUCE, 0, 1))[..., None], (9, 14, 11, .5), .45)
    nudo = (edt(x) < 10) & x & (rumore(t.H, t.W, 34, 8, 5) > .57)                          # vernice saltata sugli spigoli
    nudo |= (edt(i) < 9) & i & (rumore(t.H, t.W, 34, 9, 5) > .55)
    t.c = np.where(nudo[..., None], np.array([.54, .54, .54]), t.c)
    crepe(t, x, 120, 9, .25)
    graffi(t, i, 60, 9, .16)
    for a in (118, 1382):
        for b in (118, 742):
            pezzo(t, t.ovale(a, b, 46, 46), 18, piano=.30)
            t.metti(t.rett(a, b, 62, 11, 3), tinta(t, (.16, .15, .15)), contatto=.3)
    return t


def aprilla():
    t = Tela(1560, 1000)
    q, b = 150, 36                                                                         # targhetta inclinata, da moto da corsa
    i = cornice(t, liscia(t.poli([(q + 20, b), (1530, b), (1540 - q, 1000 - b), (30, 1000 - b)]), 16), 48)
    t.metti(i, smalto(t, i, (.90, .885, .85), 4, .30, .05))
    crepe(t, i, 180, 4, .28)
    graffi(t, i, forza=.15)
    cx, rosso, nero = 780, (.74, .075, .065), (.085, .085, .09)
    for s in (1, -1):                                                                      # le due ali, dietro alla lettera
        o = np.asarray(Image.fromarray((t.figura("ala", 530, 425, 335) * 255).astype(np.uint8)))[:, ::s] > 127
        pezzo(t, allarga(o, 10), 9)
        t.metti(o, smalto(t, o, nero, 5, .1, .20), contatto=.3)
    a = liscia(t.testo("A", 470, cx, 400, peso=None, carattere="ArchivoBlack.ttf"), 3)
    pezzo(t, allarga(a, 17), 12)
    luce = .22 * np.clip(rilievo(a, "gonfio", 34, .8, 4) @ RIFLESSO, 0, 1)**12
    t.metti(a, smalto(t, a, rosso, 6, .22, .06) + luce[..., None], contatto=.35)
    x = allarga(t.testo("APRILLA", 760, cx - 26, 800, .16, 700), 3)
    t.metti(x, smalto(t, x, nero, 7, .1, .10), (2, 3, 3, .35), .25)
    return t


def cagivo():
    t = Tela(1400, 1400)
    cx, rosso, scuro = 700, (.74, .085, .07), (.13, .035, .03)
    i = cornice(t, np.abs((t.X - cx) / 685)**4 + np.abs((t.Y - 700) / 685)**4 <= 1)        # quadrato morbido
    t.metti(i, smalto(t, i, (.90, .87, .79), 4, .30, .05))
    crepe(t, i, 180, 6, .28)
    graffi(t, i, forza=.15)
    ovale = lambda x, y, a, b: t.ovale(cx + x, y, a, b) | t.ovale(cx - x, y, a, b)
    # l'ippopotamo di fronte: testa, orecchie, il muso largo, narici, occhi, i due denti
    muso = np.abs((t.X - cx) / 372)**2.6 + np.abs((t.Y - 720) / 215)**2.6 <= 1
    testa = liscia(t.poli([(cx - 205, 235), (cx + 205, 235), (cx + 285, 640), (cx - 285, 640)]), 34)
    orecchie = ovale(228, 225, 78, 88)
    tutto = liscia(muso | testa | orecchie, 7)
    pezzo(t, allarga(tutto, 15), 12)

    def rossa(m, larg, seme):
        n = rilievo(m, "gonfio", larg, .85, 5)
        t.metti(m, smalto(t, m, rosso, seme, .30, .05) * (.72 + .40 * np.clip(n @ LUCE, 0, 1))[..., None] + (.24 * np.clip(n @ RIFLESSO, 0, 1)**14)[..., None], contatto=.5)
    rossa(orecchie, 40, 5)
    t.metti(ovale(232, 228, 40, 48), tinta(t, scuro))
    rossa(testa, 70, 6)
    denti = t.rett(cx - 118, 935, 74, 100, 18) | t.rett(cx + 118, 935, 74, 100, 18)
    t.metti(allarga(denti, 9), tinta(t, scuro), contatto=.3)
    t.metti(denti, smalto(t, denti, (.95, .92, .84), 8, .2, .05))
    t.metti(allarga(muso, 9), tinta(t, scuro))
    rossa(muso, 95, 7)
    t.metti(ovale(150, 645, 50, 36), tinta(t, scuro), contatto=.2)
    t.metti(ovale(150, 425, 58, 58), smalto(t, muso, (.95, .93, .87), 8, .0, .0), contatto=.35)
    t.metti(ovale(140, 432, 31, 34), tinta(t, (.05, .04, .04)))
    t.metti(ovale(148, 420, 10, 10), tinta(t, (.95, .95, .95)))
    x = allarga(t.testo("CAGIVO", 690, cx, 1130, .13, 700), 3)
    t.metti(x, smalto(t, x, scuro, 9, .1, .10), (2, 3, 3, .35), .25)
    return t


def moto_guzzo():
    t = Tela(1700, 1130)
    cx = 850
    ali = np.zeros((t.H, t.W), bool)
    for s in (1, -1):
        ali |= (np.asarray(Image.fromarray((t.figura("ala", 700, 432, 372) * 255).astype(np.uint8)))[:, ::s] > 127)
    gufo = allarga(t.figura("gufo", 500, cx, 440), 3)
    dietro = liscia(allarga(gufo, 60), 6) & ~allarga(~allarga(gufo, 60), 42) | allarga(gufo, 16)      # la sagoma piena del gufo
    targa = t.rett(cx, 930, 1230, 235, 46)
    fondo = liscia(allarga(ali, 24) | allarga(dietro, 14) | targa, 9)
    pezzo(t, fondo, 14, ORO, piano=.30)                                                     # bordo d'oro, poi smalto nero, poi le figure
    dentro = stringi(fondo, 13)
    t.metti(dentro, smalto(t, dentro, (.085, .08, .085), 4, .2, .18), contatto=.4)
    crepe(t, dentro, 170, 5)
    pezzo(t, ali, 26, ORO, .85, "gonfio", 4)
    t.metti(dietro, smalto(t, dietro, (.10, .085, .08), 5, .2, .12), (4, 8, 9, .6), .5)
    pezzo(t, gufo, 17, ORO, .85, "tondo", 3)
    occhi = t.ovale(cx - 118, 312, 40, 40) | t.ovale(cx + 118, 312, 40, 40)
    t.metti(occhi, smalto(t, occhi, (.80, .10, .07), 7, .3, .2), contatto=.4)
    pezzo(t, allarga(targa, -1) & stringi(targa, 13), 12, ORO, piano=.44)
    campo = stringi(targa, 28)
    t.metti(campo, smalto(t, campo, (.085, .08, .085), 6, .25, .18), contatto=.4)
    pezzo(t, allarga(t.testo("MOTO GUZZO", 1040, cx, 930, .10, 600), 2), 12, ORO, piano=.52)
    graffi(t, fondo, 30, 6)
    return t


def quaddo():
    t = Tela(1400, 1400)
    c, arancio = 700, (.93, .40, .06)
    i = cornice(t, t.rett(c, c, 1380, 1380, 170), 44)
    t.metti(i, smalto(t, i, (.80, .72, .54), 4, .28, .06))
    crepe(t, i, 180, 7, .28)
    for k, (x, y) in enumerate(((372, 330), (1028, 330), (372, 1070), (1028, 1070))):
        a, r = np.arctan2(t.Y - y, t.X - x), np.hypot(t.X - x, t.Y - y)
        gomma = liscia(r < 236 + 13 * np.clip(np.cos(a * 22 + .3) * 5, -1, 1), 2)            # tasselli da fango
        n = rilievo(gomma & (r > 128), "tondo", 46, .8, 3)
        t.metti(gomma, smalto(t, gomma, (.115, .11, .11), 5 + k, .1, .03) * (.55 + .75 * np.clip(n @ LUCE, 0, 1))[..., None], (7, 11, 9, .5), .5)
        solchi = gomma & (r > 196) & (np.cos(a * 22 + .3) < -.35)
        t.metti(solchi, tinta(t, (.045, .04, .04)))
        cerchio = r < 134
        pezzo(t, cerchio, 16, seme=6 + k, ombra=None)
        for g in range(5):                                                                  # i cinque fori del cerchione
            b = 2 * math.pi * g / 5 - math.pi / 2
            t.metti(t.ovale(x + 78 * math.cos(b), y + 78 * math.sin(b), 27, 27), tinta(t, (.07, .065, .07)), contatto=.3)
        pezzo(t, t.ovale(x, y, 32, 32), 13, seme=9 + k)
    fascia = t.rett(c, c, 1290, 270, 30)
    pezzo(t, allarga(fascia, 11) & i, 9, ombra=(0, 8, 8, .5))
    t.metti(fascia, smalto(t, fascia, (.095, .095, .10), 5, .25, .16), contatto=.3)
    x = allarga(t.testo("QUADDO", 1040, c, c, .05, None, "Bungee.ttf"), 1)
    luce = .20 * np.clip(rilievo(x, "tondo", 16, .9, 3) @ RIFLESSO, 0, 1)**12
    t.metti(x, smalto(t, x, arancio, 8, .16, .05) + luce[..., None], (5, 8, 6, .5), .4)
    graffi(t, i, 60, 7, .16)
    return t


def gilerra():
    t = Tela(1300, 1500)
    cx, rosso = 650, (.62, .065, .055)
    # il ferro di cavallo fa da cornice: un arco largo che si stringe verso i talloni
    y = np.clip((t.Y - 640) / 605, -1, 1)
    fuori = 600 * np.where(y < 0, np.sqrt(np.clip(1 - y * y, 0, 1)), 1 - .20 * y**2)
    grosso = 168 - 26 * np.clip(y, 0, 1)
    dentro_y = np.clip((t.Y - 640) / 440, -1, 9)
    dentro = np.where(y < 0, 432 * np.sqrt(np.clip(1 - dentro_y**2, 0, 1)), fuori - grosso)
    d = np.abs(t.X - cx)
    ferro = liscia((d <= fuori) & (d >= dentro) & (t.Y > 20) & (t.Y < 1240), 7)
    campo = liscia((d < fuori - 20) & (t.Y > 60) & (t.Y < 1230), 5)
    t.metti(campo, smalto(t, campo & ~ferro, rosso, 4, .34, .12))
    crepe(t, campo & ~ferro, 170, 5)
    pezzo(t, ferro, 40, forza=.9, morbido=7, piano=.40)
    solco = allarga(ferro, 0) & stringi(ferro, 52) & (t.Y < 1130)                            # la scanalatura coi buchi dei chiodi
    t.metti(solco, metallo(t, rilievo(solco, "incavo", 12, .8, 3), piano=.20, seme=6))
    for g in (-112, -80, -50, -20, 20, 50, 80, 112):
        a = math.radians(g)
        x0, y0 = (516 * math.sin(a), 640 - 522 * math.cos(a)) if abs(g) < 90 else (math.copysign(508, g), 850)
        buco = liscia(t.rett(cx + x0, y0, 46, 46, 8), 2)
        t.metti(buco, tinta(t, (.05, .045, .05)), contatto=.4)
    g = liscia(t.testo("G", 500, cx - 4, 655, peso=None, carattere="AlfaSlabOne.ttf"), 2)
    pezzo(t, allarga(g, 13), 11)
    t.metti(g, smalto(t, g, (.92, .87, .74), 7, .2, .05), contatto=.3)
    targa = t.rett(cx, 1225, 1230, 300, 56)
    c = cornice(t, targa, 38, 3)
    t._ombra(c, 0, 0, 6, .4)
    t.metti(c, smalto(t, c, rosso, 6, .30, .10))
    crepe(t, c, 150, 8)
    pezzo(t, allarga(t.testo("GILERRA", 930, cx, 1225, .10, 600), 2), 13, piano=.48)
    graffi(t, ferro | targa, 40, 5)
    return t


def chia():
    t = Tela(1500, 960)
    cx = 750
    i = cornice(t, t.ovale(cx, 480, 740, 470), 50)
    t.metti(i, smalto(t, i, (.07, .07, .075), 5, .2, .26))
    graffi(t, i, 34, 4)
    # il seme che germoglia: chicco tondo, gambo, due foglioline
    T = np.linspace(0, 1, 40)
    pezzo(t, t.poli([(cx - 15, 400), (cx + 15, 400), (cx + 11, 235), (cx - 11, 235)]), 13)
    for s, l, g in ((1, 300, 24), (-1, 270, 28)):
        a = math.radians(g)
        su = [(l * u, 104 * math.sin(math.pi * u**.8)) for u in T]
        giu = [(l * u, -52 * math.sin(math.pi * u**.9)) for u in T]
        P = lambda u, v: (cx + s * (u * math.cos(a) - v * math.sin(a)), 262 - u * math.sin(a) - v * math.cos(a))
        pezzo(t, liscia(t.poli([P(*q) for q in su + giu[::-1]]), 2), 34, forza=.8, tipo="scalpello", morbido=4)
    pezzo(t, t.ovale(cx, 452, 128, 112), 100, forza=1., tipo="gonfio", morbido=6)
    pezzo(t, allarga(t.testo("Chia", 560, cx, 716, .03, None, "Comfortaa-Bold.ttf"), 8), 16, piano=.50)
    return t


STEMMI = {f.__name__: f for f in (ducatti, pegio, reno, vulva, gip, aprilla, cagivo, moto_guzzo, quaddo, gilerra, chia)}

if __name__ == "__main__":
    arg, cartelle, lato = sys.argv[1:], USCITE, 256
    if arg[:1] == ["--prova"]:
        cartelle, lato, arg = [arg[1]], 768, arg[2:]
        os.makedirs(cartelle[0], exist_ok=True)
    for nome in arg or STEMMI:
        salva(STEMMI[nome](), nome, cartelle, lato)
