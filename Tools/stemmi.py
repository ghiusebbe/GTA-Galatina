#!/usr/bin/env python3
"""Disegna gli stemmi delle marche senza IA: ogni pezzo è una sagoma con un rilievo, illuminata come cromo, smalto o vernice.

Lo stile è quello degli stemmi già nel gioco (Tools/grafiche_ia/marche): cornice sottile di cromo satinato a due gradini,
smalto lucido con piccole crepe, figure e lettere in rilievo dello stesso metallo.
Scrive Tools/grafiche_ia/marche/<marca>.png (256 px sul lato lungo, sfondo trasparente) e la copia in
Assets/Salento/Resources/Salento/Marche/.

Uso:  python3 Tools/stemmi.py [marca...]            tutte, o solo quelle scritte (ducatti pegio reno gip vulva)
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


STEMMI = {f.__name__: f for f in (ducatti, pegio, reno, vulva, gip)}

if __name__ == "__main__":
    arg, cartelle, lato = sys.argv[1:], USCITE, 256
    if arg[:1] == ["--prova"]:
        cartelle, lato, arg = [arg[1]], 768, arg[2:]
        os.makedirs(cartelle[0], exist_ok=True)
    for nome in arg or STEMMI:
        salva(STEMMI[nome](), nome, cartelle, lato)
