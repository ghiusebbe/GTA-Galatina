"""Il mercato del pesce di Gallipoli e i pezzi del ponte del Seicento. Senza Blender: solo numpy e pillow.

    python3 Tools/modelli/gallipoli_mercato.py

  Props/gallipoli_mercato.json            le due tettoie curve, le pescherie, i tendoni e i banchi, l'ingresso; e la tettoia bianca
                                          lunga fra il ponte e la ferrovia
  Props/lampione_tre.json                 il lampione nero a tre lanterne della strada del ponte (OsmTownBuilder.AddLamp)
  Textures/props/mercato_*.png            i suoi disegni (insegne inventate)
  Textures/ponte_pietra.png               il fianco del ponte (World/Mura.cs, strade rialzate): 4 x 4 m che si ripetono, corsi da 33 cm

Qui tutto è in metri dal centro di Gallipoli, x = est, y = nord, h = altezza da terra: il punto del luogo si toglie alla fine.
Le parti "deco_" non hanno collisioni. Fonti, misure e cosa è stimato: Tools/sorgenti/gallipoli_mercato/LEGGIMI.md.
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from binario import Pezzo  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")


def nuvole(n, celle, seme, ottave=4):
    """Rumore morbido che si ripete ai bordi, fra 0 e 1."""
    g, tot, f = np.random.default_rng(seme), 0, 1.0
    out = np.zeros((n, n))
    for _ in range(ottave):
        a = g.random((celle, celle)).astype(np.float32)
        out += f * np.asarray(Image.fromarray(np.tile(a, (3, 3))).resize((n * 3, n * 3), Image.BICUBIC))[n:2 * n, n:2 * n]
        tot, f, celle = tot + f, f * .55, celle * 2
    return np.clip(out / tot, 0, 1)


def ponte_pietra():
    """Carparo giallo a filari irregolari, mangiato dal sale: conci di altezze diverse, giunti aperti, alveoli scuri."""
    S, r = 512, random.Random(41)
    im = Image.new("RGB", (S, S), (138, 108, 68))
    d = ImageDraw.Draw(im)
    for f in range(12):
        y0, y1 = round(f * S / 12), round((f + 1) * S / 12) - 1
        x, tagli = r.randint(0, 40), []
        while x < S - 26:
            tagli.append(x)
            x += r.choice((44, 58, 66, 74, 88, 104))
        for i, x in enumerate(tagli):
            fine = tagli[i + 1] if i + 1 < len(tagli) else tagli[0] + S
            k = r.uniform(.86, 1.08)
            c = tuple(int(v * k) for v in r.choice(((216, 178, 112), (208, 166, 98), (220, 188, 128), (202, 166, 108), (192, 156, 104))))
            su, giu = r.randint(1, 4), r.randint(0, 3)
            for s in (0, -S):
                p = [(x + s + r.randint(1, 3), y0 + su), (x + s + (fine - x) // 2, y0 + su + r.randint(-1, 1)), (fine + s - r.randint(2, 4), y0 + su + r.randint(0, 2)),
                     (fine + s - r.randint(2, 4), y1 - giu), (x + s + (fine - x) // 2, y1 - giu + r.randint(-1, 1)), (x + s + r.randint(1, 3), y1 - giu)]
                d.polygon(p, fill=c)
                d.line(p[:3], fill=tuple(min(255, int(v * 1.10)) for v in c), width=2)
    a = np.asarray(im, float)
    n, f, g = nuvole(S, 4, 81), nuvole(S, 30, 91, 3), nuvole(S, 9, 95, 4)
    a *= (.86 + .28 * n)[..., None]
    a *= (1 - .26 * np.clip((.43 - f) / .20, 0, 1))[..., None]                       # alveoli
    a *= (1 - .14 * np.clip((.45 - g) / .2, 0, 1))[..., None]
    grigio = np.clip((nuvole(S, 5, 101, 5) - .52) / .22, 0, 1)[..., None] * .38       # licheni e sporco
    a = a * (1 - grigio) + np.array((122, 112, 92)) * grigio
    a += np.random.default_rng(18).normal(0, 6, (S, S, 1))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS).save(os.path.join(RES, "Textures", "ponte_pietra.png"), optimize=True)


# ------------------------------------------------------------------ disegni del mercato

ATL = 512
POSTI = {                                              # rettangoli dell'atlante: x, y, larghezza, altezza
    "mercato": (0, 0, 372, 66), "giorno": (0, 70, 200, 36), "ricci": (204, 70, 168, 36), "spugne": (0, 110, 200, 36), "gamberi": (204, 110, 168, 36),
    "frittura": (0, 150, 200, 36), "polpi": (204, 150, 168, 36), "serranda": (376, 0, 132, 128), "canne": (376, 132, 132, 60),
    "pesce1": (0, 190, 168, 72), "pesce2": (172, 190, 168, 72), "conchiglie": (344, 196, 164, 72), "spugnetop": (0, 266, 168, 72),
    "cozze": (172, 266, 168, 72), "lavagna": (344, 272, 72, 100), "porta": (420, 272, 60, 118), "finestra": (0, 342, 110, 40), "righe": (114, 342, 110, 48),
    "bianca": (228, 342, 50, 30), "gialla": (282, 342, 50, 30), "blu": (228, 376, 50, 30), "scaffale": (0, 394, 168, 84), "maiolica": (172, 410, 100, 100),
    "ghiaccio": (276, 410, 100, 60),
}


def carattere(alto, grosso=True):
    for n in (("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf") if grosso else ("DejaVuSans.ttf", "LiberationSans-Regular.ttf")):
        try:
            return ImageFont.truetype(n, alto)
        except OSError:
            pass
    return ImageFont.load_default()


def pesciolino(d, x, y, l, giro, c, r):
    """Un pesce visto di fianco: corpo a fuso, coda, occhio, ventre chiaro."""
    co, si = math.cos(giro), math.sin(giro)
    P = lambda u, v: (x + (u * co - v * si) * l, y + (u * si + v * co) * l)
    g = r.uniform(.13, .19)
    fuso = [(-.5, 0), (-.3, -g), (0, -g * 1.15), (.28, -g * .7), (.40, 0), (.28, g * .7), (0, g * 1.15), (-.3, g)]
    d.polygon([P(u + .02, v + .05) for u, v in fuso], fill=(120, 134, 142))
    d.polygon([P(.34, 0), P(.56, -.16), P(.50, 0), P(.56, .16)], fill=tuple(int(v * .8) for v in c))
    d.polygon([P(*q) for q in fuso], fill=c)
    d.polygon([P(-.45, .02), P(-.3, g * .9), P(0, g * 1.05), P(.28, g * .6), (P(.2, .02))], fill=tuple(min(255, int(v * 1.25 + 24)) for v in c))
    e = P(-.36, -.03)
    d.ellipse((e[0] - l * .035, e[1] - l * .035, e[0] + l * .035, e[1] + l * .035), fill=(20, 20, 24))


def atlante():
    K, r = 4, random.Random(12)
    im = Image.new("RGB", (ATL * K, ATL * K), (220, 216, 206))

    def foglio(nome, c):
        _, _, w, h = POSTI[nome]
        i = Image.new("RGB", (w * K, h * K), c)
        return i, ImageDraw.Draw(i), w * K, h * K

    def metti(nome, i):
        x, y, _, _ = POSTI[nome]
        im.paste(i, (x * K, y * K))

    def scritta(d, w, h, t, alto, c, y=.5):
        f = carattere(alto)
        while d.textlength(t, font=f) > w * .92:
            alto -= 4
            f = carattere(alto)
        d.text((w / 2, h * y), t, font=f, fill=c, anchor="mm")

    def scritta_fra(d, w, h, t, alto, c, spazio):       # lascia libero 'spazio' ai due lati
        while d.textlength(t, font=carattere(alto)) > w - 2 * spazio:
            alto -= 4
        d.text((w / 2, h / 2), t, font=carattere(alto), fill=c, anchor="mm")

    i, d, w, h = foglio("mercato", (238, 238, 230))
    for k in range(int(w / 132) + 1):                   # riquadri di maiolica
        d.line((k * 132, 0, k * 132, h), fill=(214, 216, 212), width=4)
    d.line((0, h / 2, w, h / 2), fill=(214, 216, 212), width=4)
    d.rectangle((10, 10, w - 11, h - 11), outline=(30, 74, 150), width=10)
    scritta_fra(d, w, h, "MERCATO DEL PESCE", 150, (24, 66, 146), 176)
    for x, v in ((86, 0), (w - 86, math.pi)):
        pesciolino(d, x, h / 2, 120, v, (40, 96, 170), r)
    metti("mercato", i)
    for nome, t, fondo, c in (("giorno", "PESCE DEL GIORNO", (240, 240, 234), (28, 60, 150)), ("ricci", "RICCI E COZZE", (30, 58, 128), (244, 244, 240)),
                              ("spugne", "SPUGNE E CONCHIGLIE", (236, 214, 150), (110, 60, 26)), ("gamberi", "GAMBERO VIOLA", (232, 232, 236), (120, 40, 110)),
                              ("frittura", "FRITTURA AL CARTOCCIO", (222, 92, 34), (255, 250, 232)), ("polpi", "POLPI E SEPPIE", (240, 240, 234), (170, 36, 40))):
        i, d, w, h = foglio(nome, fondo)
        d.rectangle((6, 6, w - 7, h - 7), outline=c, width=5)
        scritta(d, w, h, t, 88, c)
        metti(nome, i)

    i, d, w, h = foglio("serranda", (168, 170, 170))
    for y in range(0, h, 26):
        d.rectangle((0, y, w, y + 16), fill=(178, 180, 180))
        d.rectangle((0, y + 17, w, y + 21), fill=(120, 122, 124))
        d.rectangle((0, y, w, y + 3), fill=(204, 206, 206))
    d.rectangle((0, h - 34, w, h), fill=(128, 130, 132))
    d.rectangle((w / 2 - 22, h - 60, w / 2 + 22, h - 40), fill=(60, 60, 62))
    metti("serranda", i)

    i, d, w, h = foglio("canne", (150, 108, 56))
    for x in range(0, w, 9):
        c = r.choice(((206, 164, 96), (190, 146, 80), (218, 180, 112), (170, 126, 66)))
        d.rectangle((x, 0, x + 6, h), fill=c)
        d.line((x + 1, 0, x + 1, h), fill=tuple(min(255, v + 22) for v in c), width=2)
        d.line((x, r.randint(0, h), x + 6, r.randint(0, h)), fill=(120, 84, 42), width=3)
    for y in (h * .2, h * .8):
        d.line((0, y, w, y), fill=(96, 70, 40), width=5)
    metti("canne", i)

    def ghiaccio(d, w, h):
        for _ in range(900):
            x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(6, 18)
            v = r.randint(214, 250)
            d.polygon([(x + r.uniform(-s, s), y + r.uniform(-s, s)) for _ in range(4)], fill=(v - 10, v - 2, v))
    for nome, colori in (("pesce1", ((150, 166, 178), (168, 180, 188), (122, 146, 166))), ("pesce2", ((206, 92, 74), (222, 132, 108), (176, 184, 190)))):
        i, d, w, h = foglio(nome, (226, 236, 242))
        ghiaccio(d, w, h)
        for q in range(3):                              # tre cassette accostate
            x0, x1 = q * w / 3 + 14, (q + 1) * w / 3 - 14
            for k in range(9):
                pesciolino(d, r.uniform(x0 + 50, x1 - 50), 34 + k * (h - 68) / 8, r.uniform(110, 158), r.uniform(-.25, .25), r.choice(colori), r)
            d.rectangle((q * w / 3 + 3, 4, (q + 1) * w / 3 - 3, h - 5), outline=(236, 238, 240), width=12)
        metti(nome, i)
    i, d, w, h = foglio("cozze", (214, 226, 232))
    ghiaccio(d, w, h)
    for q, (n, cs, forma) in enumerate(((190, ((34, 32, 44), (46, 44, 62), (24, 24, 32)), 0), (60, ((70, 34, 62), (52, 30, 60), (92, 52, 40)), 1), (120, ((228, 150, 128), (236, 172, 150), (206, 120, 110)), 2))):
        for _ in range(n):
            x, y, c = r.uniform(q * w / 3 + 26, (q + 1) * w / 3 - 26), r.uniform(22, h - 22), r.choice(cs)
            if forma == 0:
                d.ellipse((x - 17, y - 9, x + 17, y + 9), fill=c)
                d.line((x - 11, y - 4, x + 8, y - 4), fill=(96, 98, 124), width=3)
            elif forma == 1:                            # ricci
                for a in range(12):
                    d.line((x, y, x + 24 * math.cos(a * .524), y + 24 * math.sin(a * .524)), fill=tuple(v // 2 for v in c), width=4)
                d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=c)
            else:                                       # gamberi
                a = r.uniform(0, 6.28)
                d.arc((x - 20, y - 20, x + 20, y + 20), math.degrees(a), math.degrees(a) + 190, fill=c, width=11)
        d.rectangle((q * w / 3 + 3, 4, (q + 1) * w / 3 - 3, h - 5), outline=(232, 234, 236), width=12)
    metti("cozze", i)
    i, d, w, h = foglio("conchiglie", (196, 158, 100))
    for _ in range(150):
        x, y, s = r.uniform(20, w - 20), r.uniform(16, h - 16), r.uniform(14, 34)
        c = r.choice(((244, 232, 212), (236, 206, 176), (226, 170, 140), (250, 246, 238), (190, 206, 214)))
        d.pieslice((x - s, y - s, x + s, y + s), 200, 340, fill=c, outline=(130, 96, 70), width=3)
        for a in (220, 250, 280, 310):
            d.line((x, y, x + s * math.cos(math.radians(a)), y + s * math.sin(math.radians(a))), fill=(180, 140, 110), width=2)
    metti("conchiglie", i)
    i, d, w, h = foglio("spugnetop", (150, 112, 62))
    for _ in range(46):
        x, y, s = r.uniform(30, w - 30), r.uniform(24, h - 24), r.uniform(28, 52)
        c = r.choice(((226, 186, 104), (214, 170, 88), (236, 204, 132), (198, 152, 78)))
        d.ellipse((x - s, y - s * .75, x + s, y + s * .75), fill=c, outline=tuple(int(v * .7) for v in c), width=4)
        for _ in range(16):
            a, b = r.uniform(0, 6.28), r.uniform(0, s * .6)
            d.ellipse((x + b * math.cos(a) - 4, y + b * .7 * math.sin(a) - 4, x + b * math.cos(a) + 4, y + b * .7 * math.sin(a) + 4), fill=tuple(int(v * .62) for v in c))
    metti("spugnetop", i)
    i, d, w, h = foglio("lavagna", (120, 78, 42))
    d.rectangle((14, 14, w - 15, h - 15), fill=(34, 40, 38))
    for k, s in enumerate(("OGGI", "Ricci", "Cozze", "Polpo", "Gambero")):
        d.text((w / 2 if k == 0 else 34, 52 + k * 68), s, font=carattere(56 if k == 0 else 44, k == 0), fill=(250, 226, 120) if k == 0 else (232, 236, 230), anchor="mm" if k == 0 else "lm")
    metti("lavagna", i)
    i, d, w, h = foglio("porta", (214, 210, 200))
    d.rectangle((16, 16, w - 17, h), fill=(66, 78, 86))
    for x0, x1 in ((28, w / 2 - 8), (w / 2 + 8, w - 29)):
        d.rectangle((x0, 32, x1, h - 60), fill=(112, 134, 144))
        d.polygon([(x0, h * .6), (x0, h * .4), (x1, 40), (x1, h * .24)], fill=(150, 172, 180))
    metti("porta", i)
    i, d, w, h = foglio("finestra", (92, 76, 62))
    d.rectangle((14, 14, w - 15, h - 15), fill=(52, 62, 70))
    d.polygon([(30, h - 20), (160, 18), (240, 18), (110, h - 20)], fill=(92, 108, 118))
    metti("finestra", i)
    i, d, w, h = foglio("righe", (240, 240, 236))
    for k in range(5):
        d.rectangle((k * w / 5, 0, k * w / 5 + w / 10, h), fill=(88, 142, 188))
    metti("righe", i)
    for nome, c in (("bianca", (240, 242, 242)), ("gialla", (232, 186, 48)), ("blu", (46, 104, 176))):
        i, d, w, h = foglio(nome, c)
        s = tuple(int(v * .8) for v in c)
        for k in range(5):
            d.rectangle((18 + k * w / 5, h * .34, w / 5 * (k + 1) - 12, h * .82), fill=s)
        d.rectangle((0, 0, w, 14), fill=tuple(min(255, int(v * 1.08)) for v in c))
        metti(nome, i)
    i, d, w, h = foglio("scaffale", (74, 62, 52))
    for q in range(3):
        y = (q + 1) * h / 3
        x = 16
        while x < w - 40:
            s, a = r.randint(44, 84), r.randint(34, int(h / 3 - 40))      # conchiglie, spugne e barattoli
            c, g = r.choice(((226, 206, 170), (238, 196, 170), (240, 236, 224), (212, 170, 96), (190, 206, 212), (206, 158, 82))), r.random()
            if g < .4:
                d.ellipse((x, y - 14 - a, x + s, y - 6), fill=c, outline=tuple(int(v * .7) for v in c), width=4)
            elif g < .8:
                d.pieslice((x, y - 14 - a, x + s, y - 14 + a), 180, 360, fill=c, outline=tuple(int(v * .7) for v in c), width=4)
                for k in range(1, 5):
                    d.line((x + s / 2, y - 14, x + s * k / 5, y - 10 - a * .9), fill=tuple(int(v * .8) for v in c), width=3)
            else:
                d.rounded_rectangle((x + 6, y - 14 - a, x + s - 6, y - 14), 10, fill=(176, 200, 206), outline=(120, 140, 150), width=4)
                d.rectangle((x + 10, y - 22 - a, x + s - 10, y - 10 - a), fill=(170, 60, 50))
            x += s + r.randint(6, 18)
        d.rectangle((0, y - 14, w, y), fill=(196, 176, 142))
    metti("scaffale", i)
    i, d, w, h = foglio("maiolica", (236, 238, 234))
    for a in range(2):
        for b in range(2):
            x, y = (a + .5) * w / 2, (b + .5) * h / 2
            for k in range(8):
                g = k * math.pi / 4
                d.line((x, y, x + 78 * math.cos(g), y + 78 * math.sin(g)), fill=(42, 92, 164), width=14 if k % 2 else 26)
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(236, 190, 70))
            d.rectangle((a * w / 2, b * h / 2, (a + 1) * w / 2 - 1, (b + 1) * h / 2 - 1), outline=(190, 200, 206), width=4)
    metti("maiolica", i)
    i, d, w, h = foglio("ghiaccio", (228, 238, 244))
    ghiaccio(d, w, h)
    metti("ghiaccio", i)
    im.resize((ATL, ATL), Image.LANCZOS).save(os.path.join(RES, "Textures", "props", "mercato_atlante.png"), optimize=True)


def piastrelle():
    """Rivestimento beige delle botteghe: lastre 60 x 30 cm; e il tetto: doghe chiare larghe 40 cm."""
    r = random.Random(3)
    im = Image.new("RGB", (256, 256), (186, 164, 128))
    d = ImageDraw.Draw(im)
    for f in range(8):
        for k in range(-1, 5):
            c = tuple(int(v * r.uniform(.96, 1.03)) for v in (224, 204, 168))
            x = k * 64 + (f % 2) * 32
            for v in (-256, 0, 256):
                d.rectangle((x + v + 1, f * 32 + 1, x + v + 62, f * 32 + 30), fill=c)
    a = np.asarray(im, float) * (.95 + .1 * nuvole(256, 6, 5))[..., None] + np.random.default_rng(6).normal(0, 3, (256, 256, 1))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS).save(os.path.join(RES, "Textures", "props", "mercato_piastrelle.png"), optimize=True)
    a = np.zeros((128, 128, 3))
    for k in range(8):
        a[:, k * 16:k * 16 + 15] = np.array((196, 184, 160)) * r.uniform(.94, 1.05)
        a[:, k * 16 + 15] = (138, 126, 106)
    a *= (.9 + .2 * nuvole(128, 4, 7))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(RES, "Textures", "props", "mercato_tetto.png"), optimize=True)


# ------------------------------------------------------------------ geometria

MATERIALI = {                                          # disegno, tinta, metri per giro di disegno
    "merc_bianco": ("stazione_intonaco", (0.96, 0.95, 0.91), 3.0), "merc_piastrelle": ("mercato_piastrelle", (1, 1, 1), 2.4),
    "merc_tetto": ("mercato_tetto", (1, 1, 1), 3.2), "merc_legno": ("stazione_doghe", (0.78, 0.96, 1.0), 0.8), "merc_atlante": ("mercato_atlante", (1, 1, 1), 1.0),
    "merc_arancio": (None, (0.90, 0.36, 0.13), 1.0), "merc_telo": ("stazione_intonaco", (0.97, 0.96, 0.93), 3.0), "merc_ferro": (None, (0.17, 0.18, 0.19), 1.0),
    "merc_grigio": (None, (0.52, 0.55, 0.57), 1.0), "merc_acciaio": (None, (0.72, 0.75, 0.77), 1.0), "merc_plastica": (None, (0.93, 0.93, 0.91), 1.0),
    "merc_buio": (None, (0.10, 0.10, 0.11), 1.0), "lampione_tre": (None, (0.09, 0.10, 0.10), 1.0), "lanterna_tre": (None, (1, 0.97, 0.88), 1.0), "lanterna_merc": (None, (1, 0.97, 0.88), 1.0),
}
PEZZI = {}
RITAGLIATI = set()                                     # materiali col disegno bucato
V = lambda *a: np.array(a, float)


def dis(mat):
    return MATERIALI[mat[5:] if mat.startswith("deco_") else mat]


def poli(mat, punti, verso, uv=None):
    """Faccia piana, punti (x est, y nord, h). Senza uv il disegno è steso in metri veri sul piano della faccia."""
    p = [(q[0], q[2], q[1]) for q in punti]
    n = (verso[0], verso[2], verso[1])
    if uv is None:
        m = dis(mat)[2]
        if abs(n[1]) > .7 * math.hypot(n[0], n[2]):
            a, b = V(1, 0, 0), V(0, 0, 1)
        else:
            l = math.hypot(n[0], n[2])
            a, b = V(n[2] / l, 0, -n[0] / l), V(0, 1, 0)
        uv = [(float(np.dot(q, a)) / m, float(np.dot(q, b)) / m) for q in p]
    PEZZI.setdefault(mat, Pezzo()).faccia(p, list(uv), n)


def doppia(mat, punti, verso, uv=None):
    poli(mat, punti, verso, uv)
    poli(mat, punti, [-v for v in verso], uv)


def ritaglio(nome, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """Angoli nell'atlante (basso-sinistra, alto-s, alto-d, basso-d); v parte dal basso."""
    x, y, w, h = POSTI[nome]
    m = .7
    U = lambda u: (x + m + u * (w - 2 * m)) / ATL
    W = lambda v: 1 - (y + h - m - v * (h - 2 * m)) / ATL
    return [(U(u0), W(v0)), (U(u0), W(v1)), (U(u1), W(v1)), (U(u1), W(v0))]


def unita(v):
    return v / np.linalg.norm(v)


def destra(d):
    """La normale a destra di chi va verso d (pianta: x est, y nord)."""
    return V(d[1], -d[0])


def quadro(mat, a, b, h0, h1, fuori, uv=None, h0b=None, h1b=None, due=False):
    """Parete verticale fra a e b (in pianta); le uv dell'atlante vanno da sinistra a destra per chi la guarda da fuori."""
    a, b = V(*a), V(*b)
    h0b, h1b = h0 if h0b is None else h0b, h1 if h1b is None else h1b
    if np.dot(destra(b - a), fuori) < 0:
        a, b, h0, h0b, h1, h1b = b, a, h0b, h0, h1b, h1
    (doppia if due else poli)(mat, [(*a, h0), (*a, h1), (*b, h1b), (*b, h0b)], (*fuori, 0), uv)


def scatola(mat, c, lungo, l, w, h0, h1, senza="b", sopra=None, fianchi=None, mat_sopra=None):
    """Scatola attorno a c, lunga l verso 'lungo', larga w. senza: a(lto) b(asso) t(estate)."""
    c, d = V(*c), unita(V(*lungo))
    n = destra(d)
    p = lambda s, t: c + d * (l / 2 * s) + n * (w / 2 * t)
    quadro(mat, p(-1, 1), p(1, 1), h0, h1, n, fianchi)
    quadro(mat, p(-1, -1), p(1, -1), h0, h1, -n, fianchi)
    if "t" not in senza:
        quadro(mat, p(-1, -1), p(-1, 1), h0, h1, -d, fianchi)
        quadro(mat, p(1, -1), p(1, 1), h0, h1, d, fianchi)
    if "a" not in senza:
        poli(mat_sopra or mat, [(*p(-1, 1), h1), (*p(-1, -1), h1), (*p(1, -1), h1), (*p(1, 1), h1)], (0, 0, 1), sopra)
    if "b" not in senza:
        poli(mat, [(*p(-1, 1), h0), (*p(-1, -1), h0), (*p(1, -1), h0), (*p(1, 1), h0)], (0, 0, -1))


def trave(mat, a, b, h0, h1, w, senza="", hb=0.0):
    """Trave da a a b in pianta, fra le quote h0 e h1 (la testa b è più alta di hb)."""
    a, b = V(*a), V(*b)
    d = unita(b - a)
    n = destra(d) * (w / 2)
    for s in (1, -1):
        quadro(mat, a + n * s, b + n * s, h0, h1, n * s, h0b=h0 + hb, h1b=h1 + hb)
    if "a" not in senza:
        poli(mat, [(*(a + n), h1), (*(a - n), h1), (*(b - n), h1 + hb), (*(b + n), h1 + hb)], (0, 0, 1))
    if "b" not in senza:
        poli(mat, [(*(a + n), h0), (*(a - n), h0), (*(b - n), h0 + hb), (*(b + n), h0 + hb)], (0, 0, -1))
    if "t" not in senza:
        quadro(mat, a - n, a + n, h0, h1, -d)
        quadro(mat, b - n, b + n, h0 + hb, h1 + hb, d)


def tondo(mat, c, r, h0, h1, n=10, r1=None, cima=False):
    r1 = r if r1 is None else r1
    P = lambda k, q: (c[0] + q * math.cos(2 * math.pi * k / n), c[1] + q * math.sin(2 * math.pi * k / n))
    for k in range(n):
        poli(mat, [(*P(k, r), h0), (*P(k, r1), h1), (*P(k + 1, r1), h1), (*P(k + 1, r), h0)], (math.cos(2 * math.pi * (k + .5) / n), math.sin(2 * math.pi * (k + .5) / n), 0))
        p = PEZZI[mat]                                 # normali morbide
        for j in range(4):
            q = p.v[len(p.v) - 4 + j]
            if math.hypot(q[0] - c[0], q[2] - c[1]) > 1e-6:
                p.n[len(p.n) - 4 + j] = unita(V(q[0] - c[0], 0, q[2] - c[1]))
    if cima:
        poli(mat, [(*P(k, r1), h1) for k in range(n)], (0, 0, 1))


class Curva:
    """Linea per punti, percorsa da 0 a 1 in proporzione alla lunghezza."""

    def __init__(self, punti, morbida=True):
        p = [V(*q) for q in punti]
        if morbida:
            q = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
            p = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                 for a, b, c, d in zip(q, q[1:], q[2:], q[3:]) for t in np.linspace(0, 1, 8, endpoint=False)] + [p[-1]]
        self.p = np.array(p)
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))])
        self.lungo = float(self.s[-1])

    def __call__(self, t):
        return V(np.interp(t * self.lungo, self.s, self.p[:, 0]), np.interp(t * self.lungo, self.s, self.p[:, 1]))


# ------------------------------------------------------------------ pezzi del mercato

LUCI = []


def cassetta(c, lungo, colore="bianca", h=0.0, piena=None):
    if piena:
        scatola("deco_merc_atlante", c, lungo, .58, .38, h, h + .20, "ab", fianchi=ritaglio(colore))
        d, c = unita(V(*lungo)), V(*c)
        n = destra(d)
        p = lambda s, t: (*(c + d * .28 * s + n * .18 * t), h + .17)
        poli("deco_merc_atlante", [p(-1, 1), p(-1, -1), p(1, -1), p(1, 1)], (0, 0, 1), ritaglio(piena, 0, .32))
    else:
        scatola("deco_merc_atlante", c, lungo, .58, .38, h, h + .20, fianchi=ritaglio(colore), sopra=ritaglio(colore, .1, .9, .86, .98))


def pila(c, lungo, n, r, colore=None):
    for k in range(n):
        g = r.uniform(-.1, .1)
        d = unita(V(*lungo))
        cassetta(V(*c), (d[0] - d[1] * g, d[1] + d[0] * g), colore or r.choice(("bianca", "bianca", "gialla", "blu")), .2 * k)


def banco(c, lungo, l, sopra, alto=.88, w=.95, fronte="canne", inclinato=.12):
    """Banco di vendita: davanti le canne (o l'acciaio), sopra il disegno della merce, un po' inclinato verso chi compra (a destra di 'lungo')."""
    c, d = V(*c), unita(V(*lungo))
    n = destra(d)
    p = lambda s, t: c + d * (l / 2 * s) + n * (w / 2 * t)
    m = "merc_atlante" if fronte else "merc_acciaio"
    giri = max(1, round(l / 1.6))
    for k in range(giri):
        a, b = p(-1 + 2 * k / giri, 1), p(-1 + 2 * (k + 1) / giri, 1)
        quadro(m, a, b, 0, alto, n, ritaglio(fronte) if fronte else None)
        a2, b2 = p(-1 + 2 * k / giri, -1), p(-1 + 2 * (k + 1) / giri, -1)
        poli("merc_atlante", [(*a, alto), (*a2, alto + inclinato), (*b2, alto + inclinato), (*b, alto)], (0, 0, 1), ritaglio(sopra))
    quadro("merc_acciaio", p(-1, -1), p(1, -1), 0, alto + inclinato, -n)
    for s in (-1, 1):
        quadro("merc_acciaio", p(s, -1), p(s, 1), 0, alto + (inclinato if np.dot(p(s, -1) - p(s, 1), -n) > 0 else 0), d * s, h1b=alto)


def ombrellone(c, r, h=2.35, mat="deco_merc_telo", lati=8, su=.75, giro=0.2):
    P = lambda k, q, y: (c[0] + q * math.cos(2 * math.pi * k / lati + giro), c[1] + q * math.sin(2 * math.pi * k / lati + giro), y)
    for k in range(lati):
        a, b = P(k, r, h), P(k + 1, r, h)
        m = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1])
        doppia(mat, [a, (c[0], c[1], h + su), b], (*m, 3 * r))
        doppia(mat, [P(k, r, h - .2), a, b, P(k + 1, r, h - .2)], (*m, 0))
    tondo("merc_ferro", c, .035, 0, h + su, 5)
    tondo("deco_merc_grigio", c, .28, 0, .09, 8, cima=True)


def tendone(c, lungo, l, w, h=2.45, su=1.1, mat="deco_merc_telo"):
    """Gazebo a piramide: quattro pali e il telo con la balza."""
    c, d = V(*c), unita(V(*lungo))
    n = destra(d)
    q = [c + d * (l / 2 * s) + n * (w / 2 * t) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        a, b = q[k], q[(k + 1) % 4]
        m = (a + b) / 2 - c
        doppia(mat, [(*a, h), (*c, h + su), (*b, h)], (*m, 3))
        quadro(mat, a, b, h - .28, h, m, due=True)
        scatola("merc_grigio", q[k] + unita(c - q[k]) * .06, d, .06, .06, 0, h, "ab")


def tenda(a, b, fuori, sporge=1.6, h0=2.72, h1=2.15, mat="deco_merc_arancio", uv=None):
    """Tenda da sole sul davanti di una bottega, col bordo che pende."""
    a, b, f = V(*a), V(*b), unita(V(*fuori)) * sporge
    if np.dot(destra(b - a), fuori) < 0:
        a, b = b, a
    doppia(mat, [(*(a + f), h1), (*a, h0), (*b, h0), (*(b + f), h1)], (*fuori, 2), uv)
    quadro(mat, a + f, b + f, h1 - .22, h1, fuori, uv, due=True)


def tavolo(c, giro, r):
    scatola("merc_plastica", c, (math.cos(giro), math.sin(giro)), .85, .85, .68, .72, "")
    tondo("deco_merc_plastica", c, .05, 0, .68, 5)
    for k in range(4):
        if r.random() < .12:
            continue
        a = giro + k * math.pi / 2 + r.uniform(-.25, .25)
        d = V(math.cos(a), math.sin(a))
        s = V(*c) + d * r.uniform(.66, .86)
        scatola("deco_merc_plastica", s, d, .44, .44, .40, .44, "")
        n = destra(d) * .22
        quadro("deco_merc_plastica", s + d * .21 - n, s + d * .25 + n, .44, .84, d, due=True)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = s + d * .19 * i + n * .9 * j
            quadro("deco_merc_plastica", q - n * .1, q + n * .1, 0, .41, d, due=True)


def vano(a, b, c, d, h, tipo, insegna, r, luce=True):
    """Una bottega: a-b davanti (da sinistra a destra per chi guarda da fuori), c dietro a, d dietro b. h = altezza del soffitto."""
    a, b, c, d = V(*a), V(*b), V(*c), V(*d)
    s = unita(b - a)
    fuori = destra(s)
    l = np.linalg.norm(b - a)
    pil, arch = .32, 2.62
    for e, k in ((a, 1), (b, -1)):                     # pilastri rivestiti
        scatola("merc_piastrelle", e + s * (pil / 2 * k) - fuori * .2, s, pil, .4, 0, arch, "ab")
    q0, q1 = a + s * pil, b - s * pil
    quadro("merc_bianco", a, b, arch, h, fuori)
    quadro("merc_bianco", a - fuori * .3, b - fuori * .3, arch, h, -fuori)
    poli("merc_bianco", [(*a, arch), (*(a - fuori * .3), arch), (*(b - fuori * .3), arch), (*b, arch)], (0, 0, -1))
    if insegna:
        _, _, w, ha = POSTI[insegna]
        m, alta = (a + b) / 2 + fuori * .05, .5
        z = s * (alta * w / ha / 2)
        quadro("deco_merc_atlante", m - z, m + z, arch + .06, arch + .06 + alta, fuori, ritaglio(insegna))
    if tipo == "serranda":
        g0, g1 = q0 - fuori * .16, q1 - fuori * .16
        n = max(1, round(np.linalg.norm(g1 - g0) / 2.8))
        for k in range(n):
            quadro("merc_atlante", g0 + (g1 - g0) * k / n, g0 + (g1 - g0) * (k + 1) / n, 0, arch, fuori, ritaglio("serranda"))
        return
    # aperta: tre pareti dentro, soffitto, scaffale, banco davanti
    quadro("merc_piastrelle", c, d, 0, h, fuori)
    quadro("merc_piastrelle", a, c, 0, h, s)
    quadro("merc_piastrelle", b, d, 0, h, -s)
    poli("deco_merc_bianco", [(*a, h - .01), (*c, h - .01), (*d, h - .01), (*b, h - .01)], (0, 0, -1))
    if luce:
        m = (a + b + c + d) / 4
        scatola("deco_lanterna_merc", m, s, 1.3, .1, h - .1, h - .04, "a")
        LUCI.append((*((a + b) / 2 - fuori * .6), h - .3))
    fondo = lambda t: c + (d - c) * t + fuori * .06
    merce, lato = {"pesce": ("pesce1", "ghiaccio"), "rosso": ("pesce2", "ghiaccio"), "ricci": ("cozze", "ghiaccio"), "spugne": ("spugnetop", "conchiglie")}[tipo]
    m = (q0 + q1) / 2
    if tipo == "spugne":
        quadro("deco_merc_atlante", fondo(.12), fondo(.52), .3, 2.3, fuori, ritaglio("scaffale"))
        quadro("deco_merc_atlante", fondo(.54), fondo(.92), .3, 2.3, fuori, ritaglio("scaffale"))
        banco(m + s * -.9 + fuori * .1, s, (l - 1.0) * .52, "conchiglie")
        banco(m + s * (l * .27) + fuori * .1, s, (l - 1.0) * .3, "spugnetop", .7)
        cassetta(m + s * .2 + fuori * .8, s, "blu", 0, "spugnetop")
    else:
        quadro("deco_merc_atlante", fondo(.1), fondo(.38), .9, 2.1, fuori, ritaglio("maiolica"))
        quadro("deco_merc_atlante", fondo(.42), fondo(.62), 1.2, 2.2, fuori, ritaglio("finestra"))
        lb = (l - 1.6) * r.uniform(.72, .86)
        banco(m - s * (l * .07) - fuori * .15, s, lb, merce, fronte=None if tipo != "ricci" else "canne")
        pila(m - s * (l * .5 - .9) - fuori * 1.6, s, r.randint(3, 6), r, "bianca")
        for k in range(r.randint(2, 4)):
            cassetta(m - s * (lb / 2 - .5 - k * .68) + fuori * r.uniform(.62, .72), s, r.choice(("bianca", "gialla")), 0, r.choice((merce, "cozze", "pesce1")))
    quadro("deco_merc_atlante", q1 + fuori * .03 - s * .02, q1 + fuori * .03 + s * .3, 1.3, 1.75, fuori, ritaglio("lavagna"))


def pergola(filo, sporge, colonne, h, passo, da=0.0, a=1.0, dietro=.9):
    """Trave bianca curva su colonne tonde, e i travetti scuri che ci arrivano dal tetto. filo = linea del tetto, sporge(t) = quanto esce."""
    def anello(t):
        d = unita(filo(min(1, t + .01)) - filo(max(0, t - .01)))
        return filo(t) + destra(d) * sporge(t), destra(d)
    n = max(8, round(filo.lungo * (a - da) / 2.2))
    q = [anello(da + (a - da) * k / n)[0] for k in range(n + 1)]
    for u, v in zip(q, q[1:]):
        trave("merc_bianco", u, v, h - .36, h, .26, "t")
    trave("merc_bianco", filo(da), q[0], h - .36, h, .26, "t")
    trave("merc_bianco", filo(a), q[-1], h - .36, h, .26, "t")
    for t in colonne:
        c, _ = anello(t)
        tondo("merc_bianco", c, .19, 0, h - .34, 10)
    m = round(filo.lungo * (a - da) / passo)
    for k in range(m):
        t = da + (a - da) * (k + .5) / m
        c, f = anello(t)
        if sporge(t) < .5:
            continue
        trave("deco_merc_legno", filo(t) - f * dietro, c + f * .45, h + .06, h + .26, .11, "b")
        scatola("deco_merc_bianco", c, f, .16, .13, h, h + .07, "ab")


def tettoia_lunga(r):
    """La tettoia grande, addossata al muro della strada: otto botteghe, tetto a doghe, pergola curva sul davanti."""
    B = Curva([(-198.7, 27.9), (-199.5, 20.0), (-202.8, 9.2), (-207.3, 1.7), (-212.3, -4.0), (-216.9, -7.6)])
    F = Curva([(-205.8, 28.6), (-206.9, 21.5), (-210.6, 12.4), (-213.5, 7.0), (-217.2, 1.9), (-221.2, -2.1)])
    N, SOFF, TETTO = 8, 3.28, 3.62
    S = lambda t: B(t) + (F(t) - B(t)) * .62
    tipi = ("serranda", "pesce", "spugne", "rosso", "ricci", "serranda", "pesce", "serranda")
    nomi = (None, "giorno", "spugne", "gamberi", "ricci", None, "polpi", None)
    for k in range(N):
        t0, t1 = k / N, (k + 1) / N
        vano(S(t0), S(t1), B(t0), B(t1), SOFF, tipi[k], nomi[k], r)       # da nord a sud: per chi guarda da ovest, da sinistra a destra
        if tipi[k] in ("pesce", "rosso"):
            a, b = S(t0 + .012), S(t1 - .012)
            tenda(a, b, destra(b - a), 1.5, 2.6, 2.12)
    n = 24
    q = [k / n for k in range(n + 1)]
    for a, b in zip(q, q[1:]):
        fa = destra(F(b) - F(a))
        # tetto: sopra le doghe (di traverso), sotto l'intonaco; cornice bianca davanti, muro dietro
        poli("merc_tetto", [(*B(a), TETTO), (*F(a), TETTO), (*F(b), TETTO), (*B(b), TETTO)], (0, 0, 1),
             [(a * B.lungo / 3.2, 0), (a * B.lungo / 3.2, 2.2), (b * B.lungo / 3.2, 2.2), (b * B.lungo / 3.2, 0)])
        poli("merc_bianco", [(*S(a), SOFF), (*F(a), SOFF), (*F(b), SOFF), (*S(b), SOFF)], (0, 0, -1))
        quadro("merc_bianco", F(a), F(b), SOFF, TETTO + .08, fa)
        quadro("merc_bianco", F(a) - unita(fa) * .2, F(b) - unita(fa) * .2, TETTO, TETTO + .08, -fa)
        poli("merc_bianco", [(*F(a), TETTO + .08), (*(F(a) - unita(fa) * .2), TETTO + .08), (*(F(b) - unita(fa) * .2), TETTO + .08), (*F(b), TETTO + .08)], (0, 0, 1))
        quadro("merc_bianco", B(a), B(b), 0, TETTO, -fa)
    # le due testate: muro pieno, a sud col nome del mercato (si legge arrivando dalla città)
    for t, v in ((0.0, V(-.2, 1)), (1.0, V(-.8, -.6))):
        quadro("merc_bianco", B(t), F(t), 0 if t else SOFF, TETTO + .08, v)
        if not t:
            quadro("merc_bianco", B(t), S(t), 0, SOFF, v)
        else:
            quadro("merc_bianco", S(t), F(t), 0, SOFF, -v)
            d = F(t) - B(t)
            f = destra(-d) / np.linalg.norm(d) if np.dot(destra(-d), v) > 0 else destra(d) / np.linalg.norm(d)
            m, z = B(t) + d * .5 + f * .05, unita(d) * 2.6
            quadro("deco_merc_atlante", m - z, m + z, 2.2, 2.2 + 5.2 * 66 / 372, f, ritaglio("mercato"))
    gonfia = lambda t: 3.1 * math.sin(math.pi * min(1, max(0, (t - .16) / .70))) ** .8 if .16 < t < .86 else 0.0
    pergola(F, gonfia, (.24, .34, .44, .54, .64, .74), 3.3, .95, .165, .855)
    for t in (.03, .10, .92):
        tondo("merc_bianco", F(t) - unita(F(t) - B(t)) * .3, .19, 0, SOFF, 10)
    for t in (.2, .42, .63, .8):                       # cassette e tinozze davanti alle botteghe
        c = S(t) + unita(F(t) - B(t)) * 2.3
        cassetta(c, F(t + .01) - F(t), r.choice(("bianca", "gialla")), 0, r.choice(("cozze", "pesce1", None)))
        cassetta(c + unita(F(t + .01) - F(t)) * .7, F(t + .02) - F(t), r.choice(("bianca", "blu")))


def poligono(q, h, mat="merc_bianco", tetto="merc_tetto", salta=(), bordo=.3):
    """Muri e tetto col parapetto di una pianta qualsiasi; salta = lati senza muro (sotto l'architrave)."""
    q = [V(*p) for p in q]
    m = sum(q) / len(q)
    for k, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        n = unita(destra(b - a))
        n = n if np.dot(n, (a + b) / 2 - m) > 0 else -n
        quadro(mat, a, b, 3.28 if k in salta else 0, h, n)
        quadro(mat, a - n * .2, b - n * .2, h - bordo, h, -n)
        poli(mat, [(*a, h), (*(a - n * .2), h), (*(b - n * .2), h), (*b, h)], (0, 0, 1))
        trave("deco_merc_bianco", a + n * .04, b + n * .04, h - .12, h + .03, .1, "t")
    tri = [p for p in q]
    while len(tri) > 2:                                # taglio a orecchie: le piante non sono tutte convesse
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(tri, tri[1:] + tri[:1]))
        for i in range(len(tri)):
            a, b, c = tri[i - 1], tri[i], tri[(i + 1) % len(tri)]
            cr = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
            if cr(a, b, c) * area <= 0:
                continue
            if any(all(cr(u, v, p) * area > 0 for u, v in ((a, b), (b, c), (c, a))) for p in tri if not any(p is z for z in (a, b, c))):
                continue
            poli(tetto, [(*a, h - bordo), (*b, h - bordo), (*c, h - bordo)], (0, 0, 1))
            tri.pop(i)
            break
        else:
            break


def pescherie(r):
    """Il corpo basso a ovest: tre pescherie aperte sotto la seconda pergola curva."""
    A, C = V(-233.3, 15.5), V(-239.6, 1.1)
    poligono([A, C, (-243.7, 4.4), (-244.3, 6.6), (-236.4, 16.7)], 4.2, salta=(0,))
    d = unita(C - A)
    f = destra(d)                                      # guarda a ovest: il davanti è dall'altra parte
    fuori = -f
    l, prof = np.linalg.norm(C - A), (2.6, 3.4, 3.4, 2.2)
    q = [A + d * l * k / 3 for k in range(4)]
    for k, (tipo, nome) in enumerate((("ricci", "ricci"), ("pesce", "giorno"), ("rosso", "polpi"))):
        vano(q[k + 1], q[k], q[k + 1] - fuori * prof[k + 1], q[k] - fuori * prof[k], 3.28, tipo, nome, r)
    tenda(q[1] + d * -.3, q[0] + d * .3, fuori, 1.9, 2.62, 2.1)
    filo = Curva([C, A], False)
    pergola(filo, lambda t: 2.9 * math.sin(math.pi * t) ** .7 if 0 < t < 1 else 0.0, (.16, .39, .62, .85), 3.3, .95, .02, .98, .0)
    # il volume sopra il tetto, con la finestra lunga
    c = V(-240.0, 8.6)
    scatola("merc_bianco", c, d, 4.6, 3.0, 3.9, 5.55)
    trave("deco_merc_bianco", c - d * 2.4, c + d * 2.4, 5.5, 5.62, 3.2)
    quadro("deco_merc_atlante", c + fuori * 1.52 - d * 1.1, c + fuori * 1.52 + d * 1.1, 4.45, 5.05, fuori, ritaglio("finestra"))
    for a, b, k in (((-243.7, 4.4), C, .5), ((-236.4, 16.7), (-244.3, 6.6), .3), ((-236.4, 16.7), (-244.3, 6.6), .7)):
        a, b = V(*a), V(*b)
        m, z = a + (b - a) * k, unita(b - a)
        n = destra(z) if np.dot(destra(z), m - V(-239.5, 8.5)) > 0 else -destra(z)
        quadro("deco_merc_atlante", m + n * .03 - z * .6, m + n * .03 + z * .6, 2.3, 2.85, n, ritaglio("finestra"))


def casetta_tonda(r):
    """La bottega con l'angolo curvo a nord del mercato (pianta di OpenStreetMap), con le tende a righe."""
    q = [(-227.6, 30.9), (-227.6, 29.8), (-227.7, 28.0), (-227.8, 27.3), (-229.8, 25.3), (-230.7, 24.4), (-234.1, 25.7), (-233.6, 31.1), (-233.0, 31.1), (-233.0, 33.2), (-227.5, 33.1), (-227.1, 31.5)]
    poligono(q, 3.9, "merc_piastrelle")
    for a, b, nome, w, h in ((q[4], q[5], "porta", 1.15, 2.4), (q[5], q[6], "serranda", 2.7, 2.5), (q[2], q[1], "porta", 1.1, 2.4), (q[7], q[6], "finestra", 1.6, .7)):
        a, b = V(*a), V(*b)
        z = unita(b - a)
        n = destra(z) if np.dot(destra(z), (a + b) / 2 - V(-230.8, 29)) > 0 else -destra(z)
        m = (a + b) / 2 + n * .04
        y = 0 if h > 1 else 1.5
        quadro("deco_merc_atlante", m - z * w / 2, m + z * w / 2, y, y + h, n, ritaglio(nome))
    for a, b, sp in ((q[3], q[5], 1.4), (q[5], q[6], 1.5)):
        a, b = V(*a), V(*b)
        n = destra(b - a) if np.dot(destra(b - a), (a + b) / 2 - V(-230.8, 29)) > 0 else -destra(b - a)
        tenda(a, b, n, sp, 2.95, 2.4, "deco_merc_atlante", ritaglio("righe"))
    a, b = V(*q[5]), V(*q[6])
    m, z, n = (a + b) / 2, unita(b - a), unita(destra(b - a))
    n = n if np.dot(n, m - V(-230.8, 29)) > 0 else -n
    quadro("deco_merc_atlante", m + n * .05 - z * 1.45, m + n * .05 + z * 1.45, 3.1, 3.62, n, ritaglio("frittura"))
    LUCI.append((*(m + n * .8), 2.8))


def piazzetta(r):
    """Ombrelloni, tendoni, banchi all'aperto, pali: posizioni dalla foto aerea del 2023."""
    grandi = [(-224.5, 30.8), (-220.6, 31.0), (-216.7, 31.2), (-218.7, 27.4), (-212.7, 29.0), (-214.6, 25.4), (-219.4, 23.3), (-226.4, 22.6), (-211.6, 21.2)]
    for x, y in grandi:
        ombrellone((x, y), r.uniform(1.75, 1.95), r.uniform(2.3, 2.5), giro=r.uniform(0, .7))
        g = r.uniform(0, 1.5)
        tavolo((x + .75 * math.cos(g), y + .75 * math.sin(g)), g + r.uniform(-.2, .2), r)
    tendone((-222.9, 26.8), (1, .05), 3.6, 3.6)
    tavolo((-222.9, 26.7), .3, r)
    # la fila di ombrelloni bassi coi banchi, davanti alle pescherie
    for k, (x, y) in enumerate(((-231.6, 19.6), (-229.2, 19.2), (-226.8, 18.4), (-224.3, 17.6))):
        ombrellone((x, y), 1.15, 2.15, "deco_merc_telo" if k % 3 else "deco_merc_arancio", su=.45, giro=r.uniform(0, .7))
        banco((x + .1, y - .75), (-1, .22), 1.7, ("cozze", "pesce1", "conchiglie", "spugnetop")[k], .8, .8)
        pila((x + 1.0, y + .35), (1, r.uniform(-.3, .3)), r.randint(1, 4), r)
    # i due tendoni grandi; sotto quello a sud sta il pescivendolo (missione s_gallipoli_pesce: il suo posto resta libero)
    tendone((-227.4, 12.7), (.5, 1), 4.6, 4.2)
    banco((-227.9, 13.0), (-.5, -1), 3.2, "pesce2", fronte=None)
    pila((-226.0, 14.6), (1, .4), 4, r, "bianca")
    pila((-229.4, 11.0), (1, .2), 2, r)
    tendone((-228.9, 6.2), (.12, 1), 4.6, 4.2, mat="deco_merc_arancio")
    banco((-228.5, 4.15), (1, 0), 2.8, "pesce1")                          # davanti a lui: chi compra arriva da sud
    banco((-229.0, 8.0), (-1, .1), 3.2, "conchiglie", fronte=None)
    banco((-230.8, 5.9), (.1, -1), 1.8, "cozze")
    for x, y, v in ((-226.6, 7.5, "cozze"), (-226.5, 8.2, "pesce2"), (-231.0, 3.2, None)):
        cassetta((x, y), (1, r.uniform(-.2, .2)), r.choice(("bianca", "gialla")), 0, v)
    for x, y in ((-221.6, 12.6), (-220.2, 16.9), (-219.8, -1.2), (-234.6, -7.9)):
        tondo("merc_ferro", (x, y), .24, 0, .95, 10, cima=True)
        tondo("merc_ferro", (x, y), .085, .95, 5.4, 8)
        for s in (-1, 1):                              # le due ali della lampada
            doppia("deco_merc_grigio", [(x, y - .16, 5.38), (x, y + .16, 5.38), (x + s * .75, y + .12, 5.62), (x + s * .75, y - .12, 5.62)], (0, 0, 1))
        scatola("deco_lanterna_merc", (x, y), (1, 0), .5, .2, 5.28, 5.35, "a")
        LUCI.append((x, y, 5.2))


def ingresso():
    """Fra la porta di città e il mercato: due pilastri bianchi con la punta, e la recinzione di ferro."""
    for x, y in ((-231.0, -9.6), (-223.9, -7.4)):
        scatola("merc_bianco", (x, y), (1, .3), .62, .62, 0, 2.3)
        scatola("merc_bianco", (x, y), (1, .3), .80, .80, 2.3, 2.42, "")
        d, n = unita(V(1, .3)), destra(V(1, .3)) / math.hypot(1, .3)
        q = [V(x, y) + d * .4 * s + n * .4 * t for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]
            poli("merc_bianco", [(*a, 2.42), (x, y, 2.86), (*b, 2.42)], (*((a + b) / 2 - V(x, y)), .5))
    for a, b in (((-231.4, -9.7), (-238.6, -9.9)), ((-223.6, -7.3), (-221.4, -5.6))):
        a, b = V(*a), V(*b)
        l, z = np.linalg.norm(b - a), unita(b - a)
        quadro("merc_bianco", a - destra(z) * .12, b - destra(z) * .12, 0, .4, -destra(z))
        quadro("merc_bianco", a + destra(z) * .12, b + destra(z) * .12, 0, .4, destra(z))
        poli("merc_bianco", [(*(a - destra(z) * .12), .4), (*(b - destra(z) * .12), .4), (*(b + destra(z) * .12), .4), (*(a + destra(z) * .12), .4)], (0, 0, 1))
        for h in (.55, 1.4):
            trave("merc_grigio", a, b, h, h + .045, .04, "t")
        for k in range(int(l / .24)):
            scatola("deco_merc_grigio", a + z * (.12 + k * .24), z, .022, .022, .4, 1.55, "ab")
    scatola("merc_piastrelle", (-221.7, -8.6), (1, .36), .95, .3, 0, 1.15)          # la targa commemorativa (OpenStreetMap: memorial=plaque)
    quadro("deco_merc_acciaio", V(-221.7, -8.6) - V(.33, .12) + V(.06, -.17), V(-221.7, -8.6) + V(.33, .12) + V(.06, -.17), .5, 1.0, (.36, -1))
    for x, y in ((-232.4, -8.6), (-236.8, -8.8), (-222.6, -5.2)):         # vasi
        tondo("merc_piastrelle", (x, y), .26, 0, .5, 8, .36)
        tondo("deco_merc_buio", (x, y), .33, .44, .45, 8, .33, True)


def tettoia_bianca():
    """La tettoia lunga fra il ponte e la ferrovia: lamiera bianca su pali, aperta. Dall'alto (2019 e 2023) si vede solo il tetto."""
    asse = lambda x: 34.95 - (x + 178) * .0277         # il tetto della foto; il muro del ponte sta 2,6 m più a sud
    n, x0, x1 = 20, -177.0, -78.0
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        S, C, N = (lambda x: (x, asse(x) - 2.35)), (lambda x: (x, asse(x) + .3)), (lambda x: (x, asse(x) + 2.95))
        doppia("deco_merc_telo", [(*S(a), 3.0), (*C(a), 3.55), (*C(b), 3.55), (*S(b), 3.0)], (0, -.2, 1))
        doppia("deco_merc_telo", [(*N(a), 3.0), (*C(a), 3.55), (*C(b), 3.55), (*N(b), 3.0)], (0, .2, 1))
        quadro("deco_merc_telo", S(a), S(b), 2.8, 3.0, (0, -1), due=True)
        quadro("deco_merc_telo", N(a), N(b), 2.8, 3.0, (0, 1), due=True)
    for k in range(n + 1):
        x = x0 + .1 + (x1 - x0 - .2) * k / n
        for y in (asse(x) - 2.25, asse(x) + 2.85):
            scatola("merc_plastica", (x, y), (1, 0), .1, .1, 0, 3.0, "ab")
        trave("deco_merc_plastica", (x, asse(x) - 2.25), (x, asse(x) + 2.85), 2.9, 3.0, .08, "at")
        if k % 4 == 2:
            scatola("deco_lanterna_merc", (x, asse(x) + .3), (1, 0), 1.2, .12, 2.78, 2.84, "a")
            LUCI.append((x, asse(x) + .3, 2.6))


def lampione_tre():
    """Colonnina di ghisa e tre bracci a ricciolo con la lanterna: alto 4,2 m."""
    m = "lampione_tre"
    for r0, r1, h0, h1 in ((.21, .21, 0, .12), (.17, .12, .12, .62), (.14, .14, .62, .70), (.085, .055, .70, 2.55), (.095, .095, 2.55, 2.63), (.05, .04, 2.63, 3.62), (.07, .0, 3.62, 3.95)):
        tondo(m, (0, 0), r0, h0, h1, 8, r1, r1 > 0)
    for k in range(3):
        g = 2 * math.pi * k / 3
        d = V(math.cos(g), math.sin(g))
        arco = [(.03, 2.75), (.22, 2.62), (.42, 2.68), (.55, 2.90), (.55, 3.12)]
        for (a, ya), (b, yb) in zip(arco, arco[1:]):
            l = math.hypot(b - a, yb - ya)             # spessore di traverso al ricciolo
            u, w = -(yb - ya) / l * .02, (b - a) / l * .02
            P = lambda q, y, k, s: (*(d * (q + u * k) + destra(d) * .018 * s), y + w * k)
            for s in (-1, 1):
                poli(m, [P(a, ya, -1, s), P(a, ya, 1, s), P(b, yb, 1, s), P(b, yb, -1, s)], (*(destra(d) * s), 0))
                poli(m, [P(a, ya, s, -1), P(a, ya, s, 1), P(b, yb, s, 1), P(b, yb, s, -1)], (*(d * u * s), w * s))
        c = d * .55
        q = lambda j, r: c + V(math.cos(g + math.pi / 4 + j * math.pi / 2), math.sin(g + math.pi / 4 + j * math.pi / 2)) * r
        for j in range(4):                             # vetri svasati, coppa sotto, cappello e punta
            f = q(j, 1) + q(j + 1, 1) - 2 * c
            poli("lanterna_tre", [(*q(j, .095), 3.16), (*q(j, .175), 3.50), (*q(j + 1, .175), 3.50), (*q(j + 1, .095), 3.16)], (*f, -.2))
            poli(m, [(*q(j, .02), 3.08), (*q(j, .105), 3.16), (*q(j + 1, .105), 3.16), (*q(j + 1, .02), 3.08)], (*f, -1))
            poli(m, [(*q(j, .205), 3.49), (*q(j, .06), 3.66), (*q(j + 1, .06), 3.66), (*q(j + 1, .205), 3.49)], (*f, 1))
            poli(m, [(*q(j, .06), 3.66), (*c, 3.80), (*q(j + 1, .06), 3.66)], (*f, .4))
            poli(m, [(*q(j, .205), 3.49), (*q(j + 1, .205), 3.49), (*c, 3.49)], (0, 0, -1))
            z = q(j, 1) - c
            a0, a1 = q(j, .10), q(j, .182)
            w = destra(z) * .011
            poli(m, [(*(a0 - w), 3.16), (*(a1 - w), 3.50), (*(a1 + w), 3.50), (*(a0 + w), 3.16)], (*z, 0))


def luogo(quale="gallipoli_mercato"):
    """Dove sta il punto del luogo, in metri dal centro di Gallipoli (come GeoProjection.RealMetersBetween)."""
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    p = next(p for p in w["pois"] if p["id"] == quale)
    c = next(t for t in w["towns"] if t["id"] == "gallipoli")
    return (p["lon"] - c["lon"]) * 111320 * math.cos(math.radians(w["origin"]["lat"])), (p["lat"] - c["lat"]) * 110574


def scrivi(file, ox=0.0, oy=0.0):
    mats, parti, conti = [], [], {}
    for nome, p in PEZZI.items():
        disegno, tinta, _ = dis(nome)
        m = {"name": nome, "color": list(tinta)}
        if disegno:
            m["tex"] = disegno[1:] if disegno[0] == "/" else "props/" + disegno
        if nome in RITAGLIATI:
            m["cutout"] = True
        v = np.array(p.v) - np.array((ox, 0, oy))
        parti.append({"m": len(mats), "v": [round(float(c), 3) for c in v.ravel()], "n": [round(float(c), 3) for c in np.array(p.n).ravel()],
                      "uv": [round(float(c), 4) for c in np.array(p.uv).ravel()], "t": p.t})
        mats.append(m)
        conti[nome] = len(p.t) // 3
    d = {"materials": mats, "parts": parti}
    if LUCI:
        d["luci"] = [round(float(c), 2) for x, y, h in LUCI for c in (x - ox, h, y - oy)]
    with open(os.path.join(RES, "Props", file + ".json"), "w") as f:
        json.dump(d, f, separators=(",", ":"))
    solidi = sum(n for m, n in conti.items() if not m.startswith("deco_"))
    print(f"{file}: {sum(conti.values())} triangoli ({solidi} con le collisioni), {len(LUCI)} luci")
    PEZZI.clear()
    LUCI.clear()


def main():
    ponte_pietra()
    atlante()
    piastrelle()
    r = random.Random(7)
    tettoia_lunga(r)
    pescherie(r)
    casetta_tonda(r)
    piazzetta(r)
    ingresso()
    tettoia_bianca()
    scrivi("gallipoli_mercato", *luogo())
    lampione_tre()
    scrivi("lampione_tre")


if __name__ == "__main__":
    main()
