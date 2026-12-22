#!/usr/bin/env python3
"""
Binario della ferrovia a moduli (numpy e pillow, senza Blender):

    python3 Tools/modelli/binario.py

  Textures/binario.png           massicciata con le traversine dipinte (3,2 m x 6 m, dieci traversine): da lontano fa da binario
  Textures/binario_bordo.png     i due bordi sfrangiati della massicciata, sassi sparsi ed erba (ritagliata, 2 x 0,8 m x 6 m)
  Textures/rotaia.png            fianco arrugginito, testa lucida, fianco
  Props/binario_1..8.json        moduli da 3 m, tutti diversi, che si vedono da vicino: cinque traversine, piastre, suola delle
                                 rotaie, sassi in rilievo, ciuffi d'erba; il 7 ha le stecche di giunzione, l'8 è senza erba
  Textures/props/binario_pezzi.png, erba_binario.png   le loro texture

La striscia e le rotaie le stende il gioco (Scripts/World/Ferrovia.cs), che ha le stesse misure: una traversina ogni 60 cm,
la prima a 30 cm dall'inizio della linea, così quelle vere cadono sopra quelle dipinte.
Assi come nel gioco: z lungo il binario, x di traverso, y in alto.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageOps

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
LARGO, LUNGO, PASSO, MODULO = 3.2, 6.0, 0.6, 3.0     # m: massicciata, tratto dipinto, fra due traversine, modulo 3D
GHIAIA, LEGNO, ROTAIA = 0.068, 0.090, 0.130          # m da terra: massicciata, sopra delle traversine, sopra della rotaia
BINARIO = 0.75                                       # m dall'asse al centro di ogni rotaia
TRAVE, TESTA, SUOLA = (2.5, 0.25), 0.07, 0.13        # traversina (lunga, larga), larghezza della testa e della suola della rotaia
PX, S = 80, 3                                        # pixel al metro; si disegna 3 volte più grande e si rimpicciolisce
SASSI = [(168, 161, 148), (150, 143, 130), (186, 178, 162), (134, 126, 114), (160, 146, 126), (176, 172, 164), (142, 128, 110)]
RUGGINE = (92, 66, 50)


# ------------------------------------------------------------------ texture

def tinta(rng, c, forza=0.10):
    k = 1 + rng.uniform(-forza, forza)
    return tuple(int(max(0, min(255, q * k))) for q in c)


def sasso(d, rng, x, y, r, colore, W, H):
    """Un sasso spigoloso con l'ombra sotto e la faccia in luce in alto a sinistra; esce da un lato e rientra dall'altro."""
    n, a0 = rng.randint(5, 7), rng.uniform(0, 6.28)
    p = [(math.cos(a0 + k * 6.283 / n) * r * rng.uniform(.75, 1.1), math.sin(a0 + k * 6.283 / n) * r * rng.uniform(.62, .95)) for k in range(n)]
    scuro, chiaro = tuple(int(c * .74) for c in colore), tuple(int(min(255, c * 1.13)) for c in colore)
    for ox in {0, W if x < r * 2 else 0, -W if x > W - r * 2 else 0}:
        for oy in {0, H if y < r * 2 else 0, -H if y > H - r * 2 else 0}:
            q = lambda dx, dy, k: [(x + ox + dx + a * k, y + oy + dy + b * k) for a, b in p]
            d.polygon(q(r * .22, r * .26, 1.08), fill=(66, 58, 48))
            d.polygon(q(0, 0, 1), fill=scuro)
            d.polygon(q(-r * .12, -r * .14, .74), fill=chiaro)


def traversina(rng, W=256, H=24):
    """Legno vecchio visto da sopra: venature per il lungo, spacchi alle teste, ruggine sotto le piastre."""
    base = np.array(rng.choice([(104, 90, 74), (92, 79, 66), (116, 102, 86), (84, 72, 61), (108, 98, 87)]), float)
    g = np.random.default_rng(rng.randrange(1 << 30))
    fibra = np.asarray(Image.fromarray(g.random((H, 14)).astype(np.float32)).resize((W, H), Image.BICUBIC))
    fine = np.asarray(Image.fromarray(g.random((H, 60)).astype(np.float32)).resize((W, H), Image.BICUBIC))
    im = base * (0.74 + 0.34 * fibra + 0.18 * fine)[..., None]
    x = np.arange(W) / W * TRAVE[0] - TRAVE[0] / 2
    for b in (-BINARIO, BINARIO):
        k = np.clip(1 - abs(x - b) / 0.26, 0, 1)[None, :, None] * 0.55
        im = im * (1 - k) + np.array(RUGGINE) * k
    img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(rng.randint(3, 6)):              # spacchi
        y, x0, l = rng.randint(3, H - 4), rng.choice((0, 0, rng.randint(40, 180))), rng.randint(20, 90)
        if rng.random() < .4:
            x0 = W - l
        d.line([(x0, y), (x0 + l * .5, y + rng.choice((-1, 0, 1))), (x0 + l, y)], fill=(46, 38, 31), width=1)
    d.line([(0, 0), (W, 0)], fill=tuple(int(c * 1.12) for c in base), width=1)
    d.line([(0, H - 1), (W, H - 1)], fill=(48, 40, 33), width=1)
    return img


def massicciata(travi):
    rng = random.Random(3)
    W, H = int(LARGO * PX) * S, 512 * S
    m = H / LUNGO                                    # pixel al metro nel verso del binario (qui è l'asse y)
    mx = W / LARGO
    img = Image.new("RGB", (W, H), (92, 82, 68))
    d = ImageDraw.Draw(img)
    for _ in range(13500):
        sasso(d, rng, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.016, .036) * m, tinta(rng, rng.choice(SASSI)), W, H)
    for k in range(10):
        t = travi[k % len(travi)].resize((int((TRAVE[0] - .05) * mx), int((TRAVE[1] - .02) * m)), Image.BICUBIC).rotate(rng.uniform(-.6, .6), expand=True, fillcolor=(80, 70, 58))
        cx, cy = W / 2 + rng.uniform(-.03, .03) * mx, H - (k + .5) * PASSO * m
        d.rectangle((cx - t.width / 2 - 3, cy - t.height / 2 - 2, cx + t.width / 2 + 5, cy + t.height / 2 + 7), fill=(58, 49, 39))
        img.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)))
        for _ in range(26):                          # sassi rotolati sopra, più spesso alle teste
            x = cx + rng.choice((-1, 1)) * (TRAVE[0] / 2 - abs(rng.gauss(0, .16))) * mx
            sasso(d, rng, x, cy + rng.uniform(-.13, .13) * m, rng.uniform(.012, .026) * m, tinta(rng, rng.choice(SASSI)), W, H)
    grande = img
    img = img.resize((256, 512), Image.LANCZOS)
    a = np.asarray(img, float)
    x = (np.arange(256) + .5) / 256 * LARGO - LARGO / 2
    for b in (-BINARIO, BINARIO):                    # ruggine attorno alle rotaie, unto in mezzo
        k = np.clip(1 - abs(x - b) / 0.30, 0, 1)[None, :, None] * 0.34
        a = a * (1 - k) + np.array(RUGGINE) * k
    a *= (1 - .14 * np.clip(1 - abs(x) / .5, 0, 1))[None, :, None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(RES, "Textures", "binario.png"), optimize=True)
    return grande


def filo(d, rng, x, y, lungo, colore, spesso):
    a = rng.uniform(0, 6.283)
    d.line([(x, y), (x + math.cos(a) * lungo * .6, y + math.sin(a) * lungo * .6), (x + math.cos(a + .3) * lungo, y + math.sin(a + .3) * lungo)], fill=colore + (255,), width=spesso)


ERBA = [(122, 128, 62), (146, 142, 78), (104, 116, 54), (170, 158, 100), (134, 138, 70)]


def bordo(ghiaia):
    """Due bordi in una: a sinistra e a destra la massicciata fitta, in mezzo il vuoto."""
    rng = random.Random(8)
    W, H = 128 * S, 512 * S
    m = H / LUNGO
    img = Image.new("RGBA", (W, H), (128, 118, 98, 0))
    d = ImageDraw.Draw(img)
    fino = [[.35 + .13 * math.sin(y * 6.283 * a + b) + .10 * math.sin(y * 6.283 * c + e) for y in np.linspace(0, 1, H)]
            for a, b, c, e in ((2, 1.0, 5, 2.0), (3, 4.0, 7, .5))]        # quanto arriva in là la ghiaia, a onde (0..0,6 m)
    for lato in (0, 1):                               # la terra fra i sassi, dove la ghiaia è fitta
        for y in range(0, H, 6):
            w = max(4, (fino[lato][y] - .10) * W / 1.6 + rng.uniform(-9, 9))
            d.rectangle((0, y, w, y + 6) if lato == 0 else (W - w, y, W, y + 6), fill=(96, 86, 70, 255))
    for _ in range(9000):
        lato, y = rng.randrange(2), rng.uniform(0, H - 1)
        lim, dist = fino[lato][int(y)], abs(rng.gauss(0, .30))
        if dist > .72 or dist > lim and rng.random() < min(1, .55 + (dist - lim) * 3):
            continue
        x = dist * W / 1.6
        sasso(d, rng, x if lato == 0 else W - x, y, rng.uniform(.014, .034) * m, tinta(rng, rng.choice(SASSI)), 10 ** 6, H)
    maschera = Image.new("L", (W, H))                 # contro la massicciata continuano i suoi stessi sassi: niente riga fra i due disegni
    dm = ImageDraw.Draw(maschera)
    for _ in range(900):
        x, y, r = rng.uniform(0, .11) * W / 1.6, rng.uniform(0, H), rng.uniform(5, 11)
        for v in (-H, 0, H):
            dm.ellipse((x - r, y + v - r, x + r, y + v + r), fill=255)
            dm.ellipse((W - x - r, y + v - r, W - x + r, y + v + r), fill=255)
    dm.rectangle((0, 0, 8, H), fill=255)
    dm.rectangle((W - 9, 0, W, H), fill=255)
    m0 = ImageOps.mirror(ghiaia)                      # specchiata: la colonna 0 è il lato destro della massicciata
    sotto = Image.new("RGB", (W, H))
    sotto.paste(m0.crop((0, 0, W // 2, H)), (0, 0))
    sotto.paste(m0.crop((m0.width - W // 2, 0, m0.width, H)), (W // 2, 0))
    img.paste(sotto.convert("RGBA"), mask=maschera)
    d = ImageDraw.Draw(img)
    for _ in range(46):                               # ciuffi visti dall'alto, sul confine
        lato, y = rng.randrange(2), rng.uniform(.1 * m, H - .1 * m)
        x = max(.05, min(.58, fino[lato][int(y)] + rng.uniform(-.22, .16))) * W / 1.6
        for _ in range(rng.randint(14, 40)):
            filo(d, rng, (x if lato == 0 else W - x) + rng.gauss(0, 7), y + rng.gauss(0, 10), rng.uniform(.03, .10) * m, tinta(rng, rng.choice(ERBA), .15), 3)
    a = np.asarray(img, float)                        # il colore sotto il trasparente: niente orlo chiaro sui ritagli
    rgb = np.where(a[..., 3:] > 0, a[..., :3], np.array((132, 124, 92)))
    al = Image.fromarray(a[..., 3].astype(np.uint8)).resize((128, 512), Image.BOX)
    img = Image.fromarray(rgb.astype(np.uint8)).resize((128, 512), Image.BOX)
    img.putalpha(al)
    img.save(os.path.join(RES, "Textures", "binario_bordo.png"), optimize=True)


def ferro(W, H, seme, scuro=1.0):
    g = np.random.default_rng(seme)
    a = np.asarray(Image.fromarray(g.random((max(2, H // 5), max(2, W // 6))).astype(np.float32)).resize((W, H), Image.BICUBIC))
    b = g.random((H, W))
    k = np.clip(a * .8 + b * .3, 0, 1)[..., None]
    return (np.array((66, 48, 39)) * (1 - k) + np.array((122, 86, 62)) * k) * scuro


def rotaia():
    """In orizzontale: fianco (0-1/4), testa (1/4-3/4), fianco (3/4-1). In verticale: 6 m di binario."""
    a = ferro(64, 256, 5)
    x = (np.arange(64) + .5) / 64
    ombra = np.where(x < .25, .55 + x * 1.8, np.where(x > .75, .55 + (1 - x) * 1.8, 1.0))
    a *= ombra[None, :, None]
    g = np.random.default_rng(6)
    righe = np.asarray(Image.fromarray(g.random((6, 32)).astype(np.float32)).resize((64, 256), Image.BICUBIC))
    lucido = np.clip((.21 - abs(x - .5)) / .045, 0, 1)[None, :, None]
    acciaio = np.array((178, 181, 184)) * (.86 + .22 * righe)[..., None]
    a = a * (1 - lucido) + acciaio * lucido
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(RES, "Textures", "rotaia.png"), optimize=True)


# atlante dei pezzi 3D, 256 x 256: righe in pixel (da, a)
R_TRAVI, R_FIANCO, R_PIASTRE, R_SASSI, R_FERRO = (0, 144), (144, 160), (160, 192), (192, 224), (224, 256)


def atlante(travi):
    rng = random.Random(21)
    im = Image.new("RGB", (256, 256))
    for k, t in enumerate(travi):
        im.paste(t, (0, 24 * k))
    f = np.asarray(travi[1].resize((256, 16)), float) * np.linspace(.78, .42, 16)[:, None, None]
    im.paste(Image.fromarray(f.astype(np.uint8)), (0, 144))
    im.paste(Image.fromarray(np.clip(ferro(256, 32, 9, 1.05), 0, 255).astype(np.uint8)), (0, 160))
    d = ImageDraw.Draw(im)
    for k in range(4):                                # piastra con le due caviglie
        for x, y in ((8, 8), (55, 23)) if k % 2 else ((8, 22), (55, 9)):
            d.ellipse((k * 64 + x - 3, 160 + y - 3, k * 64 + x + 4, 160 + y + 4), fill=(46, 34, 28))
            d.ellipse((k * 64 + x - 3, 160 + y - 4, k * 64 + x + 3, 160 + y + 2), fill=(134, 100, 76))
    y, x = np.mgrid[0:32, 0:32] / 31 * 2 - 1
    for k in range(8):
        g = np.random.default_rng(40 + k)
        a = np.asarray(Image.fromarray(g.random((7, 7)).astype(np.float32)).resize((32, 32), Image.BICUBIC))
        p = np.array(tinta(rng, SASSI[k % len(SASSI)]), float) * (1.12, 1.05, .95) * (.86 + .30 * a)[..., None] * (1.14 - .30 * np.clip(np.hypot(x, y) - .45, 0, 1))[..., None]
        im.paste(Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)), (k * 32, 192))
    im.paste(Image.fromarray(np.clip(ferro(256, 32, 12, .85), 0, 255).astype(np.uint8)), (0, 224))
    im.save(os.path.join(RES, "Textures", "props", "binario_pezzi.png"), optimize=True)


def erba():
    """Quattro ciuffi (2 x 2): erba secca, erba verde, avena con le spighe, erbaccia coi fiori gialli."""
    N = 64 * 6
    fuori = Image.new("RGBA", (128, 128))
    for k in range(4):
        rng = random.Random(60 + k)
        img = Image.new("RGBA", (N, N), ((150, 142, 86), (118, 128, 62), (168, 154, 98), (112, 122, 58))[k] + (0,))
        d = ImageDraw.Draw(img)
        toni = [[(178, 164, 108), (156, 142, 86), (196, 184, 130)], [(112, 128, 58), (134, 146, 72), (92, 108, 48)],
                [(186, 170, 112), (164, 150, 92), (142, 142, 80)], [(104, 120, 54), (124, 136, 66), (88, 102, 46)]][k]
        for _ in range((54, 60, 40, 34)[k]):
            x0, x1 = N / 2 + rng.gauss(0, N * .07), N / 2 + rng.gauss(0, N * .24)
            alto = N * rng.uniform(.35, .93)
            c, w = tinta(rng, rng.choice(toni), .12) + (255,), rng.choice((9, 11, 14))
            pt = [(x0 + (x1 - x0) * t ** 1.7, N - alto * (t - .12 * t * t) / .88) for t in np.linspace(0, 1, 7)]
            for i in range(6):
                d.line([pt[i], pt[i + 1]], fill=c, width=max(5, int(w * (1 - i / 9))))
            x, y = pt[-1]
            if k == 2 and rng.random() < .7:
                for s in range(4):
                    d.ellipse((x - 9 + rng.uniform(-10, 10), y + s * 17 - 9, x + 9 + rng.uniform(-10, 10), y + s * 17 + 14), fill=(206, 190, 138, 255))
            if k == 3 and rng.random() < .55:
                d.ellipse((x - 16, y - 13, x + 16, y + 15), fill=(224, 186, 44, 255))
                d.ellipse((x - 6, y - 5, x + 6, y + 6), fill=(168, 124, 30, 255))
        rgb = Image.new("RGB", (N, N), img.getpixel((0, 0))[:3])
        rgb.paste(img.convert("RGB"), mask=img.getchannel("A"))
        t = rgb.resize((64, 64), Image.BOX)
        t.putalpha(img.getchannel("A").resize((64, 64), Image.BOX))
        fuori.paste(t, (k % 2 * 64, k // 2 * 64))
    fuori.save(os.path.join(RES, "Textures", "props", "erba_binario.png"), optimize=True)


# ------------------------------------------------------------------ geometria

class Pezzo:
    def __init__(self):
        self.v, self.n, self.uv, self.t = [], [], [], []

    def faccia(self, punti, uv, verso, normale=None):
        """Una faccia piana (3 o più punti), girata dalla parte di 'verso' (giro orario di Unity)."""
        p = [np.asarray(q, float) for q in punti]
        n = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
        n = n / np.linalg.norm(n)
        if np.dot(n, verso) < 0:
            p, uv, n = p[::-1], uv[::-1], -n
        i = len(self.v)
        self.v += p
        self.n += [n if normale is None else np.asarray(normale, float)] * len(p)
        self.uv += uv
        for k in range(1, len(p) - 1):
            self.t += [i, i + k, i + k + 1]


def uv(x0, y0, x1, y1, m=.6):
    """Rettangolo dell'atlante in pixel -> i suoi quattro angoli (in basso a sinistra, poi in senso orario)."""
    x0, x1, y0, y1 = (x0 + m) / 256, (x1 - m) / 256, 1 - (y0 + m) / 256, 1 - (y1 - m) / 256
    return [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]


def scatola(p, cx, cz, lx, lz, y0, y1, giro, sopra, fianco, testate=True):
    c, s = math.cos(giro), math.sin(giro)
    P = lambda x, y, z: (cx + x * c + z * s, y, cz - x * s + z * c)
    a, b = lx / 2, lz / 2
    p.faccia([P(-a, y1, -b), P(-a, y1, b), P(a, y1, b), P(a, y1, -b)], sopra, (0, 1, 0))
    p.faccia([P(-a, y0, -b), P(-a, y1, -b), P(a, y1, -b), P(a, y0, -b)], fianco, np.subtract(P(0, 0, -1), P(0, 0, 0)))
    p.faccia([P(-a, y0, b), P(-a, y1, b), P(a, y1, b), P(a, y0, b)], fianco, np.subtract(P(0, 0, 1), P(0, 0, 0)))
    if testate:
        p.faccia([P(-a, y0, -b), P(-a, y1, -b), P(-a, y1, b), P(-a, y0, b)], fianco, np.subtract(P(-1, 0, 0), P(0, 0, 0)))
        p.faccia([P(a, y0, -b), P(a, y1, -b), P(a, y1, b), P(a, y0, b)], fianco, np.subtract(P(1, 0, 0), P(0, 0, 0)))


def modulo(k):
    rng = random.Random(500 + k)
    p, e = Pezzo(), Pezzo()
    for i in range(5):                                # traversine e piastre
        z, giro = -MODULO / 2 + (i + .5) * PASSO + rng.uniform(-.015, .015), rng.uniform(-.022, .022)
        t, alto = rng.randrange(6), LEGNO + rng.uniform(-.004, .003)
        sopra = uv(0, 24 * t, 256, 24 * t + 24)
        if rng.random() < .5:
            sopra = sopra[2:] + sopra[:2]
        x = rng.uniform(-.04, .04)
        scatola(p, x, z, TRAVE[0] + rng.uniform(-.05, .08), TRAVE[1] + rng.uniform(-.015, .02), GHIAIA - .03, alto, giro, sopra, uv(0, *R_FIANCO[:1], 256, R_FIANCO[1]))
        for lato in (-1, 1):
            q = rng.randrange(4) * 64
            scatola(p, lato * BINARIO, z, .34, .17, alto - .01, LEGNO + .010, giro, uv(q, 160, q + 64, 192), uv(q + 20, 178, q + 40, 190), False)
    for lato in (-1, 1):                              # la suola della rotaia, che sporge dai due lati
        for v in (-1, 1):
            x0, x1 = lato * BINARIO + v * SUOLA / 2, lato * BINARIO + v * (TESTA / 2 - .012)
            y0, y1 = LEGNO + .013, LEGNO + .021
            h = MODULO / 2
            p.faccia([(x0, y0, -h), (x0, y0, h), (x1, y1, h), (x1, y1, -h)], [(.0, .01), (1., .01), (1., .06), (.0, .06)], (0, 1, 0))
            p.faccia([(x0, y0 - .022, -h), (x0, y0 - .022, h), (x0, y0, h), (x0, y0, -h)], [(.0, .06), (1., .06), (1., .11), (.0, .11)], (v, 0, 0))
    if k == 7:                                        # le stecche che uniscono due rotaie
        for lato in (-1, 1):
            for v in (-1, 1):
                scatola(p, lato * BINARIO + v * (TESTA / 2 + .008), 0, .024, .56, LEGNO + .012, ROTAIA - .007, 0, uv(64, 226, 128, 236), uv(64, 160, 192, 190))
    for _ in range(30):                               # sassi in rilievo: fra le traversine e ai bordi
        r = rng.uniform(.018, .042)
        if rng.random() < .62:
            x, z = rng.choice((-1, 1)) * (1.30 + abs(rng.gauss(0, .38))), rng.uniform(-1.45, 1.45)
        else:
            x, z = rng.uniform(-1.2, 1.2), -MODULO / 2 + rng.randint(1, 4) * PASSO + rng.uniform(-.12, .12)
        if abs(abs(x) - BINARIO) < .14 or abs(x) > 2.3:
            continue
        y = GHIAIA if abs(x) < LARGO / 2 else GHIAIA - (abs(x) - LARGO / 2) / .8 * .048
        n, a0, c = 5, rng.uniform(0, 6.28), rng.randrange(8)
        U = lambda dx, dy: ((c + .5 + dx * .46) / 8, 1 - (208 + dy * 14.5) / 256)
        basso = [(x + math.cos(a0 + j * 6.283 / n) * r * rng.uniform(.85, 1.2), y - .008, z + math.sin(a0 + j * 6.283 / n) * r * rng.uniform(.75, 1.1)) for j in range(n)]
        h, ix, iz, st = r * rng.uniform(.45, .8), rng.uniform(-.2, .2) * r, rng.uniform(-.2, .2) * r, rng.uniform(.5, .68)
        cima = [(x + (a[0] - x) * st + ix, y + h * rng.uniform(.8, 1.1), z + (a[2] - z) * st + iz) for a in basso]
        for j in range(n):
            a, b = basso[j], basso[(j + 1) % n]
            q = j * 6.283 / n
            fuori = ((a[0] + b[0]) / 2 - x, .02, (a[2] + b[2]) / 2 - z)
            luce = np.array(fuori) / math.hypot(fuori[0], fuori[2]) + (0, 1.1, 0)       # più morbida: fianchi non neri
            p.faccia([a, b, cima[(j + 1) % n], cima[j]], [U(math.cos(q), math.sin(q)), U(math.cos(q + 1.2), math.sin(q + 1.2)), U(.6 * math.cos(q + 1.2), .6 * math.sin(q + 1.2)), U(.6 * math.cos(q), .6 * math.sin(q))], fuori, luce / np.linalg.norm(luce))
        p.faccia(cima, [U(.6 * math.cos(j * 6.283 / n), .6 * math.sin(j * 6.283 / n)) for j in range(n)], (0, 1, 0))
    for _ in range([5, 2, 8, 0, 4, 6, 3, 0][k - 1]):   # ciuffi: quasi tutti ai bordi, qualcuno basso alle teste delle traversine
        dentro = rng.random() < .18
        x, z = rng.choice((-1, 1)) * (rng.uniform(1.30, 1.5) if dentro else rng.uniform(1.62, 2.38)), rng.uniform(-1.4, 1.4)
        alto = rng.uniform(.09, .15) if dentro else rng.uniform(.14, .40)
        y = GHIAIA - max(0, abs(x) - LARGO / 2) / .8 * .055 - .01
        q, a0, w = rng.randrange(4), rng.uniform(0, 3.14), alto * rng.uniform(.55, .75)
        u0, v0 = (q % 2 * 64 + 1) / 128, 1 - (q // 2 * 64 + 1) / 128
        u1, v1 = u0 + 62 / 128, v0 - 62 / 128
        for a in (a0, a0 + 1.57):
            dx, dz = math.cos(a) * w, math.sin(a) * w
            pt, t = [(x - dx, y, z - dz), (x - dx, y + alto, z - dz), (x + dx, y + alto, z + dz), (x + dx, y, z + dz)], [(u0, v1), (u0, v0), (u1, v0), (u1, v1)]
            for v in (1, -1):                         # le due facce, tutte e due con la luce del prato
                e.faccia(pt, t, (dz * v, 0, -dx * v), (0, 1, 0))
    return p, e


def salva(k):
    parti = []
    for m, q in enumerate(modulo(k)):
        if q.v:
            parti.append({"m": m, "v": [round(float(c), 3) for a in q.v for c in a], "n": [round(float(c), 2) for a in q.n for c in a],
                          "uv": [round(float(c), 4) for a in q.uv for c in a], "t": q.t})
    j = {"materials": [{"name": "binario_pezzi", "color": [1, 1, 1], "tex": "props/binario_pezzi"},
                       {"name": "erba_binario", "color": [1, 1, 1], "tex": "props/erba_binario", "cutout": True}], "parts": parti}
    json.dump(j, open(os.path.join(RES, "Props", f"binario_{k}.json"), "w"), separators=(",", ":"))
    print(f"  binario_{k}: {sum(len(q['t']) for q in parti) // 3} triangoli, {sum(len(q['v']) for q in parti) // 3} vertici")


def main():
    rng = random.Random(1)
    travi = [traversina(rng) for _ in range(6)]
    bordo(massicciata(travi))
    rotaia()
    atlante(travi)
    erba()
    for k in range(1, 9):
        salva(k)


if __name__ == "__main__":
    main()
