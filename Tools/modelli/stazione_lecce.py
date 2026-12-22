"""La stazione di Lecce: fabbricato vero, atrio attraversabile, pensiline. Senza Blender: solo numpy e pillow.

    python3 Tools/modelli/stazione_lecce.py

Scrive Props/stazione_lecce.json (la carica PropLibrary, la mette LandmarkBuilder nel luogo con "modello": "stazione_lecce")
e i disegni Textures/props/stazione_*.png. Fonti, misure e cosa è stimato: Tools/sorgenti/lecce_stazione/LEGGIMI.md.

Qui x = a destra guardando la facciata, y = in alto, z = verso i binari; origine a terra, in mezzo al filo della facciata.
Le parti "deco_" non hanno collisioni. Le pensiline delle banchine a isola seguono le banchine di Tools/sorgenti/ferrovia.json.
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from binario import Pezzo  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
DISEGNI = os.path.join(RES, "Textures", "props")
SPOSTA = (8.8, -13.1)                                # origine del modello rispetto al punto del luogo (che sta nell'atrio)

ASSI = [-15.35, -11.15, -7.7, -4.1, 0.0, 4.1, 7.7, 11.15, 15.35]        # i nove archi, e le nove finestre sopra
MEZZO, AVANTI, FONDO = 17.88, 7.2, 18.8                                 # mezza larghezza, spessore del corpo davanti, retro
SIN, DES = -99.5, 59.9                                                  # fine delle due ali
RAGGIO, IMPOSTA = 0.88, 3.25                                            # archi: mezza luce, altezza da cui curvano
PIANO = 0.30                                                            # pavimento dell'atrio (banchina a 0,28)
ATRIO, SOFFITTO = 10.0, 4.75

MATERIALI = {                                                           # disegno, tinta, (ritaglio)
    "staz_giallo": ("intonaco", (0.95, 0.88, 0.69)), "staz_crema": ("intonaco", (0.93, 0.90, 0.81)),
    "deco_staz_crema": ("intonaco", (0.93, 0.90, 0.81)), "staz_zoccolo": ("intonaco", (0.76, 0.71, 0.62)),
    "staz_mattoni": ("mattoni", (1, 1, 1)), "staz_tetto": ("intonaco", (0.70, 0.67, 0.60)),
    "staz_bianco": ("intonaco", (0.88, 0.86, 0.80)), "staz_rivestito": ("intonaco", (0.72, 0.69, 0.62)),
    "staz_pavimento": ("pavimento", (1, 1, 1)), "staz_atlante": ("atlante", (1, 1, 1)), "deco_staz_atlante": ("atlante", (1, 1, 1)),
    "deco_staz_doghe": ("doghe", (1, 1, 1)), "deco_staz_traliccio": ("traliccio", (1, 1, 1), True),
    "staz_corten": ("intonaco", (0.31, 0.17, 0.15)), "staz_ferro": (None, (0.13, 0.14, 0.15)), "deco_staz_ferro": (None, (0.13, 0.14, 0.15)),
    "deco_staz_grigio": (None, (0.33, 0.36, 0.39)), "staz_grigio": (None, (0.33, 0.36, 0.39)), "deco_staz_volta": (None, (0.42, 0.56, 0.74)),
    "deco_lanterna_staz": (None, (1, 0.97, 0.88)),
}
PASSO_UV = {"intonaco": 3.0, "mattoni": 1.2, "pavimento": 2.4, "doghe": 0.8, None: 1.0}

# ------------------------------------------------------------------ disegni

ATL = 512
POSTI = {                                                               # rettangoli dell'atlante: x, y, larghezza, altezza
    "arco": (0, 0, 104, 244), "finestra": (108, 0, 60, 92), "orologio": (108, 96, 120, 120), "insegna": (172, 0, 336, 52),
    "tabellone": (232, 56, 240, 92), "lecce": (232, 152, 132, 56), "biglietteria": (368, 152, 60, 120), "macchina": (432, 152, 60, 120),
    "uscita": (0, 248, 176, 60), "vietato": (180, 220, 180, 36), "bar": (180, 260, 80, 36), "numeri": (264, 260, 100, 25),
    "sportello": (0, 312, 200, 110), "manifesto": (204, 300, 78, 110), "vetrata": (286, 300, 120, 110),
}


def carattere(alto, grosso=True):
    for n in (("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf") if grosso else ("DejaVuSans.ttf", "LiberationSans-Regular.ttf")):
        try:
            return ImageFont.truetype(n, alto)
        except OSError:
            pass
    return ImageFont.load_default()


def rumore(n, celle, seme):
    g = np.random.default_rng(seme).random((celle, celle)).astype(np.float32)
    i = Image.fromarray(np.tile(g, (3, 3))).resize((n * 3, n * 3), Image.BICUBIC)
    return np.asarray(i)[n:2 * n, n:2 * n]


def salva(a, nome):
    im = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im.save(os.path.join(DISEGNI, "stazione_" + nome + ".png"), optimize=True)


def intonaco():
    k = 0.45 * rumore(128, 4, 1) + 0.3 * rumore(128, 11, 2) + 0.25 * np.random.default_rng(3).random((128, 128))
    salva(np.repeat((214 + 48 * k)[..., None], 3, 2) * (1.0, 0.995, 0.985), "intonaco")


def mattoni():
    r = random.Random(5)
    im = Image.new("RGB", (256, 256), (176, 158, 138))
    d = ImageDraw.Draw(im)
    for f in range(16):
        for k in range(-1, 5):
            q = r.uniform(.95, 1.04)
            c = tuple(int(v * q) for v in r.choice(((214, 166, 136), (218, 172, 143), (208, 158, 129), (221, 178, 149))))
            x = k * 64 + (f % 2) * 32
            for v in (-256, 0, 256):
                d.rectangle((x + v + 1, f * 16 + 1, x + v + 62, f * 16 + 14), fill=c)
    a = np.asarray(im, float)
    a += np.random.default_rng(6).normal(0, 5, (256, 256, 1))
    salva(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS), "mattoni")


def pavimento():
    r = random.Random(8)
    im = Image.new("RGB", (256, 256), (70, 71, 73))
    d = ImageDraw.Draw(im)
    for x in range(4):
        for y in range(4):
            g = r.randint(98, 114)
            d.rectangle((x * 64 + 1, y * 64 + 1, x * 64 + 62, y * 64 + 62), fill=(g, g + 1, g + 4))
    a = np.asarray(im, float) + 14 * (rumore(256, 9, 4)[..., None] - .5) + np.random.default_rng(6).normal(0, 3, (256, 256, 1))
    salva(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS), "pavimento")


def doghe():
    a = np.zeros((64, 64, 3))
    for k in range(8):
        a[k * 8:k * 8 + 7] = np.array((84, 50, 38)) * (0.86 + 0.05 * (k * 5 % 7))
        a[k * 8 + 7] = (30, 19, 16)
    salva(a + 8 * (rumore(64, 5, 9)[..., None] - .5), "doghe")


def traliccio():
    """Mezzo metro d'altezza per due di lunghezza: due correnti e le croci, col resto trasparente."""
    im = Image.new("RGBA", (512, 128), (34, 36, 39, 0))
    d = ImageDraw.Draw(im)
    nero, luce = (34, 36, 39, 255), (62, 65, 69, 255)
    for k in range(4):
        x = k * 128
        for p in (((x, 8), (x + 128, 120)), ((x, 120), (x + 128, 8))):
            d.line(p, fill=nero, width=9)
            d.line([(a, b - 3) for a, b in p], fill=luce, width=2)
        d.rectangle((x - 5, 0, x + 5, 127), fill=nero)
        d.ellipse((x + 55, 55, x + 73, 73), fill=nero)
    d.rectangle((0, 0, 511, 15), fill=nero)
    d.rectangle((0, 113, 511, 127), fill=nero)
    d.line((0, 3, 511, 3), fill=luce, width=3)
    d.line((0, 115, 511, 115), fill=luce, width=3)
    salva(im.resize((256, 64), Image.BOX), "traliccio")


def atlante():
    S = 4
    im = Image.new("RGB", (ATL * S, ATL * S), (90, 94, 96))
    d = ImageDraw.Draw(im)

    def foglio(nome, fondo):
        x, y, w, h = POSTI[nome]
        i = Image.new("RGB", (w * S, h * S), fondo)
        return i, ImageDraw.Draw(i), w * S, h * S

    def metti(nome, i):
        im.paste(i, (POSTI[nome][0] * S, POSTI[nome][1] * S))

    def scritta(dd, xy, testo, alto, colore, ancora="mm", grosso=True):
        dd.text(xy, testo, font=carattere(alto, grosso), fill=colore, anchor=ancora)

    def vetro(w, h, chiaro=1.0):
        """Vetro scuro: cielo riflesso in alto, l'interno in penombra sotto."""
        t = np.linspace(0, 1, h)[:, None, None]
        a = np.array((104, 124, 138)) * (1 - t) + np.array((40, 47, 52)) * t
        a = np.repeat(a, w, 1) * chiaro
        xx, yy = np.meshgrid(np.arange(w), np.arange(h))
        riflesso = np.clip(np.sin((xx * 1.0 + yy * .55) / w * 5.2) - .55, 0, 1)[..., None]
        return Image.fromarray(np.clip(a + riflesso * 40, 0, 255).astype(np.uint8))

    # porta-finestra ad arco: due ante col pannello pieno sotto, lunetta a raggi
    i, dd, w, h = foglio("arco", 0)
    i.paste(vetro(w, h), (0, 0))
    tel, tl = (92, 97, 98), (120, 125, 126)
    y_t = h * (1 - 3.0 / 4.13)                       # traversa sotto la lunetta
    y_p = h * (1 - 1.0 / 4.13)                       # pannello pieno
    dd.rectangle((0, y_p, w, h), fill=(100, 105, 106))
    for k in (0, 1):
        x0 = k * w / 2
        dd.rectangle((x0 + 22, y_p + 26, x0 + w / 2 - 22, h - 26), outline=(74, 78, 80), width=5)
        dd.line((x0 + w / 4, y_t, x0 + w / 4, y_p), fill=tel, width=8)
        for q in (1, 2):
            yy = y_t + (y_p - y_t) * q / 3
            dd.line((x0, yy, x0 + w / 2, yy), fill=tel, width=8)
    for a in (55, 90, 125):
        dd.line((w / 2, y_t, w / 2 + math.cos(math.radians(a)) * w, y_t - math.sin(math.radians(a)) * w), fill=tel, width=9)
    for x, l in ((0, 18), (w / 2 - 10, 20), (w - 18, 18)):
        dd.rectangle((x, y_t, x + l, h), fill=tel)
        dd.line((x + 2, y_t, x + 2, h), fill=tl, width=2)
    dd.rectangle((0, y_t - 12, w, y_t + 10), fill=tel)
    dd.line((0, y_t - 11, w, y_t - 11), fill=tl, width=3)
    dd.arc((3, 3, w - 3, w - 3), 180, 360, fill=tel, width=18)
    dd.rectangle((0, y_p - 10, w, y_p + 4), fill=tel)
    dd.rectangle((w / 2 + 16, y_p - 60, w / 2 + 22, y_p - 20), fill=(188, 190, 188))
    metti("arco", i)

    i, dd, w, h = foglio("finestra", 0)
    i.paste(vetro(w, h, 1.12), (0, 0))
    dd.rectangle((0, 0, w - 1, h - 1), outline=(74, 80, 84), width=14)
    dd.rectangle((w / 2 - 9, 0, w / 2 + 9, h), fill=(74, 80, 84))
    metti("finestra", i)

    i, dd, w, h = foglio("orologio", (214, 196, 148))
    c = w / 2
    dd.ellipse((4, 4, w - 4, h - 4), fill=(178, 158, 112))
    dd.ellipse((20, 20, w - 20, h - 20), fill=(234, 236, 232))
    for k in range(12):
        a = math.radians(k * 30 - 90)
        x, y = c + math.cos(a) * c * .74, c + math.sin(a) * c * .74
        dd.rectangle((x - 7, y - 7, x + 7, y + 7), fill=(40, 42, 44))
        scritta(dd, (c + math.cos(a) * c * .55, c + math.sin(a) * c * .55), str(k or 12), 46, (40, 42, 44))
    for a, l, s in ((-90 + 10.75 * 30, .42, 17), (-90 + 45 * 6, .66, 12)):
        a = math.radians(a)
        dd.line((c - math.cos(a) * c * .1, c - math.sin(a) * c * .1, c + math.cos(a) * c * l, c + math.sin(a) * c * l), fill=(34, 36, 38), width=s)
    metti("orologio", i)

    marca = Image.open(os.path.join(RES, "Marche", "ferrovie_del_sud_estremo.png")).convert("RGBA")
    i, dd, w, h = foglio("insegna", (166, 170, 174))
    dd.rectangle((0, 0, w, 10), fill=(186, 190, 193))
    scritta(dd, (60 + 4, h / 2 + 6), "Stazione", 168, (30, 52, 100), "lm")
    scritta(dd, (60, h / 2), "Stazione", 168, (44, 74, 140), "lm")
    m = marca.resize((h - 16, h - 16), Image.LANCZOS)
    i.paste(m, (w - h - 40, 8), m)
    metti("insegna", i)

    i, dd, w, h = foglio("tabellone", (16, 17, 20))
    dd.rectangle((0, 0, w, 60), fill=(26, 48, 112))
    scritta(dd, (24, 30), "PARTENZE", 42, "white", "lm")
    scritta(dd, (w - 24, 30), "BIN.", 34, "white", "rm")
    ambra = (255, 186, 64)
    for k, (o, dove, b) in enumerate((("10:52", "GALLIPOLI", "6"), ("11:05", "MAGLIE - OTRANTO", "7"), ("11:20", "GALATINA", "5"),
                                      ("11:34", "TRICASE", "7"), ("11:48", "BRINDISI", "1"), ("12:10", "CASARANO", "6"))):
        y = 88 + k * 48
        dd.rectangle((0, y - 22, w, y + 22), fill=(22, 23, 27) if k % 2 else (30, 31, 36))
        scritta(dd, (24, y), o, 34, ambra, "lm")
        scritta(dd, (190, y), dove, 34, ambra, "lm")
        scritta(dd, (w - 40, y), b, 34, ambra, "rm")
    metti("tabellone", i)

    i, dd, w, h = foglio("lecce", (28, 38, 104))
    dd.rectangle((6, 6, w - 7, h - 7), outline=(220, 224, 236), width=5)
    scritta(dd, (w / 2, h / 2 - 4), "Lecce", 138, "white")
    metti("lecce", i)

    i, dd, w, h = foglio("biglietteria", (186, 34, 44))
    m2 = marca.resize((120, 120), Image.LANCZOS)
    i.paste(m2, (int(w / 2 - 60), 24), m2)
    scritta(dd, (w / 2, 200), "Biglietteria", 34, "white")
    scritta(dd, (w / 2, 240), "Ticket office", 26, (240, 210, 210), "mm", False)
    dd.polygon([(60, 340), (120, 290), (120, 322), (190, 322), (190, 358), (120, 358), (120, 390)], fill="white")
    metti("biglietteria", i)

    i, dd, w, h = foglio("macchina", (62, 128, 176))
    dd.rectangle((22, 40, w - 22, 210), fill=(24, 30, 40))
    dd.rectangle((34, 52, w - 34, 198), fill=(150, 196, 220))
    scritta(dd, (w / 2, 104), "Biglietti", 34, (20, 50, 90))
    scritta(dd, (w / 2, 150), "Tickets", 28, (20, 50, 90))
    dd.rectangle((40, 240, 120, 262), fill=(20, 22, 26))
    dd.rectangle((150, 232, 200, 290), fill=(40, 44, 50))
    dd.rectangle((40, 330, w - 40, 400), fill=(30, 34, 40))
    metti("macchina", i)

    i, dd, w, h = foglio("uscita", (242, 200, 36))
    dd.rectangle((0, h * 2 / 3, w, h), fill=(28, 44, 118))
    for k, (t, e, c) in enumerate((("Uscita", "Exit", "black"), ("Sottopassaggio", "Subway", "black"), ("Servizi", "Toilets", "white"))):
        y = h * (k + .5) / 3
        dd.polygon([(20, y), (48, y - 22), (48, y + 22)], fill=c)
        dd.rectangle((46, y - 7, 74, y + 7), fill=c)
        scritta(dd, (96, y), t, 48, c, "lm")
        scritta(dd, (104 + dd.textlength(t, font=carattere(48)), y + 3), e, 38, c, "lm", False)
    dd.line((0, h / 3, w, h / 3), fill=(120, 96, 10), width=4)
    metti("uscita", i)

    i, dd, w, h = foglio("vietato", (232, 226, 206))
    dd.ellipse((16, 16, h - 16, h - 16), outline=(196, 30, 34), width=13)
    dd.rectangle((h / 2 - 7, 46, h / 2 + 7, h - 40), fill="black")
    dd.line((36, h - 36, h - 36, 36), fill=(196, 30, 34), width=11)
    scritta(dd, (h + 6, h / 2), "Vietato attraversare i binari", 33, "black", "lm")
    metti("vietato", i)

    i, dd, w, h = foglio("bar", (30, 30, 32))
    scritta(dd, (w / 2, h / 2 - 3), "BAR", 104, (246, 204, 50))
    metti("bar", i)

    i, dd, w, h = foglio("numeri", (28, 38, 104))
    for k in range(4):
        dd.rectangle((k * h, 0, k * h + h - 1, h - 1), fill=(28, 38, 104), outline=(220, 224, 236), width=4)
        scritta(dd, (k * h + h / 2, h / 2 - 2), str(k + 2), 74, "white")       # binari 2-5
    metti("numeri", i)

    # sportelli della biglietteria: banco, vetri, due impiegati in ombra
    i, dd, w, h = foglio("sportello", (206, 202, 192))
    dd.rectangle((0, 0, w, 78), fill=(186, 34, 44))
    scritta(dd, (w / 2, 38), "BIGLIETTERIA", 52, "white")
    for k in range(3):
        x0, x1 = 24 + k * (w - 24) / 3, (k + 1) * (w - 24) / 3
        dd.rectangle((x0, 100, x1, 300), fill=(58, 70, 76))
        dd.rectangle((x0 + 10, 110, x1 - 10, 290), fill=(96, 112, 116))
        if k != 1:
            cx = (x0 + x1) / 2
            dd.ellipse((cx - 26, 168, cx + 26, 226), fill=(52, 46, 44))
            dd.rectangle((cx - 58, 228, cx + 58, 290), fill=(44, 62, 96))
        dd.line((x0 + 24, 280, x0 + 110, 120), fill=(136, 150, 152), width=8)
    dd.rectangle((0, 300, w, h), fill=(120, 116, 108))
    dd.rectangle((0, 300, w, 318), fill=(226, 222, 212))
    metti("sportello", i)

    i, dd, w, h = foglio("manifesto", (238, 232, 214))
    for k in range(h // 2):
        c = (60 + k // 3, 130 + k // 4, 190)
        dd.line((14, 14 + k, w - 14, 14 + k), fill=tuple(min(255, int(v)) for v in c))
    dd.rectangle((14, h // 2, w - 14, h * .72), fill=(24, 104, 150))
    dd.polygon([(14, h * .72), (90, h * .5), (150, h * .6), (230, h * .46), (w - 14, h * .72)], fill=(214, 178, 116))
    dd.ellipse((w - 110, 50, w - 50, 110), fill=(252, 226, 130))
    scritta(dd, (w / 2, h * .8), "SALENTO", 54, (170, 40, 36))
    scritta(dd, (w / 2, h * .9), "lu sule, lu mare", 28, (60, 60, 60), "mm", False)
    metti("manifesto", i)

    # vetrata interna (sala d'attesa e bar)
    i, dd, w, h = foglio("vetrata", 0)
    a = np.asarray(vetro(w, h), float) * .5 + np.array((150, 128, 84)) * .5 * np.linspace(1.1, .5, h)[:, None, None]
    i.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 0))
    for x in (0, w / 3, 2 * w / 3, w - 12):
        dd.rectangle((x, 0, x + 12, h), fill=(70, 74, 78))
    for y in (0, h * .28, h - 12):
        dd.rectangle((0, y, w, y + 12), fill=(70, 74, 78))
    metti("vetrata", i)

    salva(im.resize((ATL, ATL), Image.LANCZOS), "atlante")


# ------------------------------------------------------------------ geometria

PEZZI = {}


def pz(mat):
    return PEZZI.setdefault(mat, Pezzo())


def poli(mat, punti, verso, uv=None):
    """Faccia piana; senza uv il disegno è steso in metri veri sul piano della faccia."""
    p = [np.asarray(q, float) for q in punti]
    if uv is None:
        t = PASSO_UV[MATERIALI[mat][0]]
        a = np.abs(np.asarray(verso, float))
        if a[1] > a[0] and a[1] > a[2]:
            uv = [(q[0] / t, q[2] / t) for q in p]
        elif a[2] >= a[0]:
            uv = [(q[0] / t, q[1] / t) for q in p]
        else:
            uv = [(q[2] / t, q[1] / t) for q in p]
    pz(mat).faccia(p, uv, np.asarray(verso, float))


def doppia(mat, punti, verso, uv=None):
    poli(mat, punti, verso, uv)
    poli(mat, punti, [-v for v in verso], uv)


def scat(mat, x0, x1, y0, y1, z0, z1, senza=""):
    """Scatola; 'senza' elenca le facce da non fare: d(avanti, -z) r(etro) s(inistra) e(destra) a(lto) b(asso)."""
    f = {"d": ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1)), "r": ([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], (0, 0, 1)),
         "s": ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), "e": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
         "a": ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], (0, 1, 0)), "b": ([(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)], (0, -1, 0))}
    for k, (p, v) in f.items():
        if k not in senza:
            poli(mat, p, v)


def ritaglio(nome, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """Angoli nell'atlante (basso-sinistra, alto-s, alto-d, basso-d) di una parte del disegno; v parte dal basso."""
    x, y, w, h = POSTI[nome]
    m = .6
    U = lambda u: (x + m + u * (w - 2 * m)) / ATL
    V = lambda v: 1 - (y + h - m - v * (h - 2 * m)) / ATL
    return [(U(u0), V(v0)), (U(u0), V(v1)), (U(u1), V(v1)), (U(u1), V(v0))]


class Parete:
    """Parete verticale: s corre verso destra per chi la guarda da fuori, o = quanto sporge."""

    def __init__(self, x, z, n):
        self.x, self.z, self.n, self.d = x, z, n, (-n[1], n[0])

    def p(self, s, y, o=0.0):
        return (self.x + self.d[0] * s + self.n[0] * o, y, self.z + self.d[1] * s + self.n[1] * o)

    def fuori(self):
        return (self.n[0], 0, self.n[1])

    def lato(self, k):
        return (self.d[0] * k, 0, self.d[1] * k)

    def quadro(self, mat, s0, s1, y0, y1, o=0.0, uv=None, dentro=False):
        v = self.fuori()
        poli(mat, [self.p(s0, y0, o), self.p(s0, y1, o), self.p(s1, y1, o), self.p(s1, y0, o)], [-c for c in v] if dentro else v, uv)

    def scatola(self, mat, s0, s1, y0, y1, o0, o1, sopra=True, sotto=True, lati=True):
        self.quadro(mat, s0, s1, y0, y1, o1)
        if sopra:
            poli(mat, [self.p(s0, y1, o0), self.p(s0, y1, o1), self.p(s1, y1, o1), self.p(s1, y1, o0)], (0, 1, 0))
        if sotto:
            poli(mat, [self.p(s0, y0, o0), self.p(s0, y0, o1), self.p(s1, y0, o1), self.p(s1, y0, o0)], (0, -1, 0))
        if lati:
            for s, k in ((s0, -1), (s1, 1)):
                poli(mat, [self.p(s, y0, o0), self.p(s, y1, o0), self.p(s, y1, o1), self.p(s, y0, o1)], self.lato(k))

    def arco(self, a, r, n, y=IMPOSTA):
        return [(a - r * math.cos(math.pi * k / n), y + r * math.sin(math.pi * k / n)) for k in range(n + 1)]

    def muro(self, mat, s0, s1, y0, y1, archi=(), r=RAGGIO, n=10, o=0.0, dentro=False):
        """Muro coi vani ad arco: colonne intere fra un vano e l'altro, e sopra ogni arco una fila di spicchi."""
        v = [-c for c in self.fuori()] if dentro else self.fuori()
        prima = s0
        for a in sorted(archi):
            self.quadro(mat, prima, a - r, y0, y1, o, dentro=dentro)
            c = self.arco(a, r, n)
            for (sa, ya), (sb, yb) in zip(c, c[1:]):
                poli(mat, [self.p(sa, ya, o), self.p(sa, y1, o), self.p(sb, y1, o), self.p(sb, yb, o)], v)
            prima = a + r
        self.quadro(mat, prima, s1, y0, y1, o, dentro=dentro)

    def spalla(self, mat, a, y0, fondo, r=RAGGIO, n=10):
        """Spessore del vano, dal filo del muro in dentro."""
        c = [(a - r, y0)] + self.arco(a, r, n) + [(a + r, y0)]
        t = PASSO_UV[MATERIALI[mat][0]]
        l = 0.0
        for (sa, ya), (sb, yb) in zip(c, c[1:]):
            q = math.hypot(sb - sa, yb - ya)
            mx, my = a - (sa + sb) / 2, IMPOSTA - (ya + yb) / 2
            if ya < IMPOSTA + 1e-6 and yb < IMPOSTA + 1e-6:
                my = 0
            dv = self.lato(1)
            verso = (dv[0] * mx, my, dv[2] * mx)
            poli(mat, [self.p(sa, ya, 0), self.p(sb, yb, 0), self.p(sb, yb, -fondo), self.p(sa, ya, -fondo)], verso,
                 [(0, l / t), (0, (l + q) / t), (fondo / t, (l + q) / t), (fondo / t, l / t)])
            l += q

    def infisso(self, a, y0, o, solo_lunetta=False, r=RAGGIO, n=10, mat="staz_atlante", dentro=False):
        """Il disegno della porta ad arco nel vano (o la sola lunetta, sopra le porte aperte)."""
        x, y, w, h = POSTI["arco"]
        alto = IMPOSTA + RAGGIO
        c = self.arco(a, r, n)
        base = 3.0 if solo_lunetta else y0
        c = [(a - r, base)] + c + [(a + r, base)]
        u = [((x + .6 + (s - a + r) / (2 * r) * (w - 1.2)) / ATL, 1 - (y + h - .6 - max(0, yy) / alto * (h - 1.2)) / ATL) for s, yy in c]
        v = self.fuori()
        for verso in ([v, [-q for q in v]] if solo_lunetta else [v]):
            poli(mat, [self.p(s, yy, o) for s, yy in c], verso, u)

    def ghiera(self, mat, a, r0, r1, o, n=10, y=IMPOSTA):
        """Cornice dell'arco, in rilievo, con la chiave."""
        c0, c1 = self.arco(a, r0, n, y), self.arco(a, r1, n, y)
        for k in range(n):
            poli(mat, [self.p(*c0[k], o), self.p(*c1[k], o), self.p(*c1[k + 1], o), self.p(*c0[k + 1], o)], self.fuori())
            m = math.pi * (k + .5) / n
            dv = self.lato(1)
            su = (-math.cos(m) * dv[0], math.sin(m), -math.cos(m) * dv[2])
            poli(mat, [self.p(*c1[k], 0), self.p(*c1[k], o), self.p(*c1[k + 1], o), self.p(*c1[k + 1], 0)], su)
            poli(mat, [self.p(*c0[k], 0), self.p(*c0[k], o), self.p(*c0[k + 1], o), self.p(*c0[k + 1], 0)], [-q for q in su])
        self.scatola(mat, a - .13, a + .13, y + r0 - .02, y + r1 + .1, 0, o + .07, sotto=True)


def cornice(mat, pianta, profilo, chiusa=False, dentro=None):
    """Profilo (sporgenza, altezza) che gira lungo la pianta [(x, z)...]; fuori = a sinistra di chi la percorre visto dall'alto."""
    n = len(pianta)
    lati = [(pianta[(i + 1) % n][0] - pianta[i][0], pianta[(i + 1) % n][1] - pianta[i][1]) for i in range(n if chiusa else n - 1)]
    lati = [(a / math.hypot(a, b), b / math.hypot(a, b)) for a, b in lati]
    norm = [(b, -a) for a, b in lati]

    def punto(i, s):
        prima = norm[i - 1] if (chiusa or i > 0) else norm[0]
        dopo = norm[i % len(norm)] if (chiusa or i < n - 1) else norm[-1]
        k = 1 + prima[0] * dopo[0] + prima[1] * dopo[1]
        m = ((prima[0] + dopo[0]) / k, (prima[1] + dopo[1]) / k)
        return pianta[i % n][0] + m[0] * s, pianta[i % n][1] + m[1] * s

    t = PASSO_UV[MATERIALI[mat][0]]
    for i in range(len(lati)):
        for (s0, y0), (s1, y1) in zip(profilo, profilo[1:]):
            a, b, c, d = punto(i, s0), punto(i, s1), punto(i + 1, s1), punto(i + 1, s0)
            nx, nz = norm[i]
            verso = (nx * (y1 - y0), -(s1 - s0), nz * (y1 - y0))          # il profilo sale col pieno dalla parte del muro
            if math.hypot(y1 - y0, s1 - s0) < 1e-6:
                continue
            g = lambda q: (q[0] * lati[i][0] + q[1] * lati[i][1]) / t
            l = math.hypot(y1 - y0, s1 - s0) / t
            poli(mat, [(a[0], y0, a[1]), (b[0], y1, b[1]), (c[0], y1, c[1]), (d[0], y0, d[1])], verso,
                 [(g(a), y0 / t), (g(b), y0 / t + l), (g(c), y0 / t + l), (g(d), y0 / t)])


# ------------------------------------------------------------------ il fabbricato

MARCAPIANO = [(0, 4.72), (.07, 4.72), (.07, 4.86), (.14, 4.92), (.26, 5.04), (.32, 5.08), (.32, 5.18), (.05, 5.26)]
CORNICIONE = [(0, 9.55), (.08, 9.55), (.12, 9.66), (.30, 9.78), (.42, 9.82), (.42, 9.95), (.05, 10.03)]


def cimasa(y):
    return [(0, y - .16), (.08, y - .12), (.08, y), (-.30, y)]


def lesena(w, s, y0, y1, largo=.76, capitello=True):
    w.scatola("deco_staz_crema", s - largo / 2, s + largo / 2, y0, y1, 0, .10, sopra=False, sotto=False)
    if capitello:
        w.scatola("deco_staz_crema", s - largo / 2 - .06, s + largo / 2 + .06, y1 - .30, y1 - .22, 0, .16)
        w.scatola("deco_staz_crema", s - largo / 2 - .06, s + largo / 2 + .06, y1 - .10, y1, 0, .17, sopra=False)


def piano_terra(w, s0, s1, archi, lesene, chiusi, n=10, mattoni=False, alto=5.3):
    """Un fronte del piano terra: muro coi vani, spalle, infissi, cornici degli archi, zoccolo e fascia d'imposta."""
    mat = "staz_mattoni" if mattoni else "staz_giallo"
    w.muro(mat, s0, s1, 0, alto, archi, n=n)
    for a in archi:
        if a in chiusi:
            w.spalla(mat, a, 0, .28, n=n)
            w.infisso(a, 0, -.28, n=n)
        if mattoni:
            continue
        w.ghiera("deco_staz_crema", a, 1.08, 1.32, .07, n=n)
    prima = s0
    for a in list(archi) + [None]:                                   # fra un vano e l'altro: zoccolo e imposta
        dopo = a - RAGGIO if a is not None else s1
        if dopo - prima > .05:
            w.scatola("staz_zoccolo", prima, dopo, 0, .9 if mattoni else .75, 0, .07, sotto=False)
            if not mattoni:
                w.scatola("deco_staz_crema", prima, dopo, IMPOSTA - .17, IMPOSTA + .03, 0, .09)
        prima = a + RAGGIO if a is not None else 0
    for s in lesene:
        if mattoni:
            w.scatola("staz_mattoni", s - .33, s + .33, .9, 4.7, 0, .12, sotto=False)
        else:
            lesena(w, s, .75, 4.72)


def fabbricato():
    davanti, ala_s, ala_d = Parete(0, 0, (0, -1)), Parete(0, AVANTI, (0, -1)), Parete(0, AVANTI, (0, -1))
    retro = Parete(0, FONDO, (0, 1))
    aperti = [a for a in ASSI if abs(a) < ATRIO]
    meta = [(a + b) / 2 for a, b in zip(ASSI, ASSI[1:])]
    # corpo davanti, a un piano con la terrazza
    piano_terra(davanti, -MEZZO, MEZZO, ASSI, [-17.45, -13.25, -2.05, 2.05, 13.25, 17.45], [a for a in ASSI if a not in aperti])
    for x, n in ((-MEZZO, (-1, 0)), (MEZZO, (1, 0))):
        w = Parete(x, AVANTI / 2, n)
        piano_terra(w, -AVANTI / 2, AVANTI / 2, [0.0], [-3.17, 3.17], [0.0])
    U = [(-MEZZO, AVANTI), (-MEZZO, 0), (MEZZO, 0), (MEZZO, AVANTI)]
    cornice("deco_staz_crema", U, MARCAPIANO)
    cornice("staz_giallo", U, [(0, 5.2), (0, 6.02)])
    cornice("staz_crema", U, cimasa(6.1))
    cornice("staz_crema", [(-MEZZO + .3, AVANTI), (-MEZZO + .3, .3), (MEZZO - .3, .3), (MEZZO - .3, AVANTI)][::-1], [(0, 5.3), (0, 6.1)])
    poli("staz_tetto", [(-MEZZO, 5.3, 0), (-MEZZO, 5.3, AVANTI), (MEZZO, 5.3, AVANTI), (MEZZO, 5.3, 0)], (0, 1, 0))

    # ali a un piano: archi ogni 4 metri
    assi_s, assi_d = [SIN + 2.8 + 4 * k for k in range(20)], [MEZZO + 3.02 + 4 * k for k in range(10)]
    for w, a0, a1, assi in ((ala_s, SIN, -MEZZO, assi_s), (ala_d, MEZZO, DES, assi_d)):
        piano_terra(w, a0, a1, assi, [a0 + .43] + [a + 2 for a in assi[4:-1:5]] + [a1 - .43], assi, n=8)
        dietro = [-a for a in assi]
        piano_terra(retro, -a1, -a0, dietro[::-1], [s + 2 for s in dietro[1:]], dietro, n=8, mattoni=True)
    for x, n in ((SIN, (-1, 0)), (DES, (1, 0))):
        w = Parete(x, (AVANTI + FONDO) / 2, n)
        piano_terra(w, -5.8, 5.8, [-2.6, 2.6], [-5.37, 0, 5.37], [-2.6, 2.6], n=8)
    for pianta in ([(-MEZZO, FONDO), (SIN, FONDO), (SIN, AVANTI), (-MEZZO, AVANTI)], [(MEZZO, AVANTI), (DES, AVANTI), (DES, FONDO), (MEZZO, FONDO)]):
        cornice("deco_staz_crema", pianta, MARCAPIANO)
        cornice("staz_giallo", pianta, [(0, 5.2), (0, 5.82)])
        cornice("staz_crema", pianta, cimasa(5.9))
        x = [p[0] for p in pianta]
        a, b = min(x), max(x)
        est = a if a == SIN else b                                   # il muretto gira dentro: due lati lunghi e la testata
        segno = 1 if est == SIN else -1
        for z, v in ((AVANTI + .3, 1), (FONDO - .3, -1)):
            poli("staz_crema", [(a, 5.3, z), (a, 5.9, z), (b, 5.9, z), (b, 5.3, z)], (0, 0, v))
        poli("staz_crema", [(est + .3 * segno, 5.3, AVANTI), (est + .3 * segno, 5.9, AVANTI), (est + .3 * segno, 5.9, FONDO), (est + .3 * segno, 5.3, FONDO)], (segno, 0, 0))
        poli("staz_tetto", [(a, 5.3, AVANTI), (a, 5.3, FONDO), (b, 5.3, FONDO), (b, 5.3, AVANTI)], (0, 1, 0))
        for z in (AVANTI + 4.4, AVANTI + 8.2):                       # i cordoli che dall'aereo dividono le terrazze
            scat("staz_crema", a + 2, b - 2, 5.3, 5.55, z - .3, z + .3, "bse")

    # piano di sopra
    for w, verso in ((Parete(0, AVANTI, (0, -1)), 1), (retro, -1)):
        w.quadro("staz_giallo", -MEZZO, MEZZO, 5.2, 10.9)
        for s in (-17.45, -13.25, -2.05, 2.05, 13.25, 17.45):
            lesena(w, s, 5.3, 9.55)
        for s in ASSI:
            finestra(w, s)
        for a, b in zip((-MEZZO, -13.25 + .38, -2.05 + .38, 2.05 + .38, 13.25 + .38), (-13.25 - .38, -2.05 - .38, 2.05 - .38, 13.25 - .38, MEZZO)):
            w.scatola("deco_staz_crema", a, b, 9.10, 9.22, 0, .06, lati=False)
    for x, n in ((-MEZZO, (-1, 0)), (MEZZO, (1, 0))):
        w = Parete(x, (AVANTI + FONDO) / 2, n)
        w.quadro("staz_giallo", -5.8, 5.8, 5.2, 10.9)
        for s in (-5.37, 5.37):
            lesena(w, s, 5.3, 9.55)
        for s in (-2.6, 2.6):
            finestra(w, s)
    giro = [(-MEZZO, AVANTI), (MEZZO, AVANTI), (MEZZO, FONDO), (-MEZZO, FONDO)]
    cornice("deco_staz_crema", giro, CORNICIONE, chiusa=True)
    cornice("staz_crema", giro, cimasa(10.9), chiusa=True)
    d = .3
    cornice("staz_crema", [(-MEZZO + d, AVANTI + d), (-MEZZO + d, FONDO - d), (MEZZO - d, FONDO - d), (MEZZO - d, AVANTI + d)], [(0, 10.45), (0, 10.9)], chiusa=True)
    poli("staz_tetto", [(-MEZZO, 10.45, AVANTI), (-MEZZO, 10.45, FONDO), (MEZZO, 10.45, FONDO), (MEZZO, 10.45, AVANTI)], (0, 1, 0))
    torretta()

    # retro del corpo centrale: mattoni, cinque porte aperte sul binario 1
    piano_terra(retro, -MEZZO, MEZZO, ASSI, [s for s in meta] + [-17.5, 17.5], [a for a in ASSI if a not in aperti], mattoni=True)
    atrio(davanti, retro, aperti)


def finestra(w, s):
    """Finestra del primo piano: cornice di pietra, cappello, vetro."""
    y0, y1 = 6.45, 7.95
    w.quadro("staz_atlante", s - .5, s + .5, y0, y1, .015, ritaglio("finestra"))
    for a, b in ((s - .70, s - .5), (s + .5, s + .70)):
        w.scatola("deco_staz_crema", a, b, y0, y1, 0, .08, sopra=False, sotto=False)
    w.scatola("deco_staz_crema", s - .70, s + .70, y1, y1 + .24, 0, .08, sopra=False)
    w.scatola("deco_staz_crema", s - .76, s + .76, y0 - .16, y0, 0, .14)
    w.scatola("deco_staz_crema", s - .74, s + .74, y1 + .36, y1 + .44, 0, .12, sopra=False)
    w.scatola("deco_staz_crema", s - .86, s + .86, y1 + .44, y1 + .56, 0, .24)


def torretta():
    """L'orologio sopra il cornicione: frontone ad arco ribassato."""
    w = Parete(0, AVANTI - .06, (0, -1))
    L, base, spalla_, corda, sale = 1.70, 10.85, 12.18, 1.20, .62
    R = (corda ** 2 + sale ** 2) / (2 * sale)
    t0 = math.asin(corda / R)
    arco = [(R * math.sin(t), spalla_ + sale - R + R * math.cos(t)) for t in np.linspace(-t0, t0, 11)]
    giro = [(-L, spalla_)] + arco + [(L, spalla_)]
    for (sa, ya), (sb, yb) in zip(giro, giro[1:]):
        poli("staz_giallo", [w.p(sa, base), w.p(sa, ya), w.p(sb, yb), w.p(sb, base)], w.fuori())
        dietro = [w.p(sa, base, -2.7), w.p(sa, ya, -2.7), w.p(sb, yb, -2.7), w.p(sb, base, -2.7)]
        poli("staz_giallo", dietro, [-q for q in w.fuori()])
    for s, k in ((-L, -1), (L, 1)):
        poli("staz_giallo", [w.p(s, base), w.p(s, spalla_), w.p(s, spalla_, -2.7), w.p(s, base, -2.7)], (k, 0, 0))
    # cornice che segue il frontone, e l'attico liscio sopra
    for sp, a, b in ((.24, 0.0, .16), (.10, .16, .34)):
        su = []
        for i, (s, y) in enumerate(giro):
            if 0 < i < len(giro) - 1:
                t = math.asin(max(-1, min(1, s / R)))
                k = min(1, (min(i, len(giro) - 1 - i) - 1) / 3)        # dalle spalle, dritte, si piega poco a poco
                su.append((math.sin(t * k), math.cos(t * k)))
            else:
                su.append((0, 1))
        q = [(s * (1 + (sp / L if abs(s) >= L - 1e-6 else 0)), y, u) for (s, y), u in zip(giro, su)]
        for (sa, ya, ua), (sb, yb, ub) in zip(q, q[1:]):
            A0, A1 = (sa + ua[0] * a, ya + ua[1] * a), (sa + ua[0] * b, ya + ua[1] * b)
            B0, B1 = (sb + ub[0] * a, yb + ub[1] * a), (sb + ub[0] * b, yb + ub[1] * b)
            mu = ((ua[0] + ub[0]) / 2, (ua[1] + ub[1]) / 2)
            mat = "staz_crema"
            poli(mat, [w.p(*A0, sp), w.p(*A1, sp), w.p(*B1, sp), w.p(*B0, sp)], w.fuori())
            poli(mat, [w.p(*A1, sp), w.p(*A1, -2.7), w.p(*B1, -2.7), w.p(*B1, sp)], (mu[0], mu[1], 0))
            poli(mat, [w.p(*A0, sp), w.p(*A0, 0), w.p(*B0, 0), w.p(*B0, sp)], (-mu[0], -mu[1], 0))
        for i, k in ((0, -1), (-1, 1)):
            s, y, _ = q[i]
            poli("staz_crema", [w.p(s, y + a, sp), w.p(s, y + b, sp), w.p(s, y + b, -2.7), w.p(s, y + a, -2.7)], (k, 0, 0))
    for s in (-1.42, 1.42):                                          # le due lesene ai lati del quadrante
        w.scatola("staz_giallo", s - .28, s + .28, base, spalla_, 0, .05, sopra=False, sotto=False)
    x, y, l, h = POSTI["orologio"]
    c = [(math.cos(2 * math.pi * k / 20), math.sin(2 * math.pi * k / 20)) for k in range(20)]
    poli("deco_staz_atlante", [w.p(a * .62, 11.66 + b * .62, .05) for a, b in c], w.fuori(),
         [((x + l / 2 + a * l * .49) / ATL, 1 - (y + h / 2 - b * h * .49) / ATL) for a, b in c])
    for (a0, b0), (a1, b1) in zip(c, c[1:] + c[:1]):
        poli("staz_crema", [w.p(a0 * .62, 11.66 + b0 * .62, 0), w.p(a0 * .62, 11.66 + b0 * .62, .05), w.p(a1 * .62, 11.66 + b1 * .62, .05),
                            w.p(a1 * .62, 11.66 + b1 * .62, 0)], (a0 + a1, b0 + b1, 0))
    scat("staz_tetto", -3.2, 1.6, 10.45, 11.5, AVANTI + 3.0, AVANTI + 7.4, "b")      # il volume basso dietro l'orologio


def atrio(davanti, retro, aperti):
    """Si entra dalle cinque porte sul piazzale e si esce dalle cinque sul binario 1."""
    g = .6                                                           # spessore dei muri attraversati
    for w, mat, mezzi in ((davanti, "staz_giallo", aperti), (retro, "staz_mattoni", [-a for a in aperti])):
        w.muro("staz_bianco", -ATRIO, ATRIO, PIANO, SOFFITTO, mezzi, o=-g, dentro=True)
        for a in mezzi:
            w.spalla(mat, a, 0, g)
            w.infisso(a, 0, -.3, solo_lunetta=True)
            sopra, y0, y1 = 3.0 / (IMPOSTA + RAGGIO), PIANO if w is retro else .16, 3.0
            for k, u in ((-1, (0, .5)), (1, (.5, 1))):               # ante spalancate verso fuori
                s = a + k * (RAGGIO - .02)
                doppia("deco_staz_atlante", [w.p(s, y0, .02), w.p(s, y1, .02), w.p(s, y1, .02 + RAGGIO - .06), w.p(s, y0, .02 + RAGGIO - .06)],
                       w.lato(k), ritaglio("arco", *u, 0, sopra))
    # pavimento (fino al filo esterno dei muri), soffitto, pareti
    poli("staz_pavimento", [(-ATRIO, PIANO, 0), (-ATRIO, PIANO, FONDO), (ATRIO, PIANO, FONDO), (ATRIO, PIANO, 0)], (0, 1, 0))
    poli("staz_pavimento", [(-ATRIO, 0, 0), (-ATRIO, PIANO, 0), (ATRIO, PIANO, 0), (ATRIO, 0, 0)], (0, 0, -1))
    scat("staz_pavimento", -ATRIO, ATRIO, 0, .15, -1.1, 0, "br")     # uno scalino basso davanti alle porte
    poli("staz_bianco", [(-ATRIO, SOFFITTO, g), (-ATRIO, SOFFITTO, FONDO - g), (ATRIO, SOFFITTO, FONDO - g), (ATRIO, SOFFITTO, g)], (0, -1, 0))
    for x, k in ((-ATRIO, 1), (ATRIO, -1)):
        poli("staz_bianco", [(x, PIANO, g), (x, SOFFITTO, g), (x, SOFFITTO, FONDO - g), (x, PIANO, FONDO - g)], (k, 0, 0))
    # sotto la facciata del piano di sopra: pilastri e trave
    for x in (-5.9, -2.05, 2.05, 5.9):
        scat("staz_crema", x - .32, x + .32, PIANO, SOFFITTO - .55, AVANTI - .32, AVANTI + .32, "ab")
        scat("staz_zoccolo", x - .36, x + .36, PIANO, PIANO + .5, AVANTI - .36, AVANTI + .36, "b")
    scat("staz_crema", -ATRIO, ATRIO, SOFFITTO - .55, SOFFITTO, AVANTI - .3, AVANTI + .3, "ase")
    # tabellone, biglietteria a sinistra, macchinette e bar a destra, panche
    poli("deco_staz_atlante", [(-1.75, 2.95, AVANTI - .42), (-1.75, 4.28, AVANTI - .42), (1.75, 4.28, AVANTI - .42), (1.75, 2.95, AVANTI - .42)], (0, 0, -1), ritaglio("tabellone"))
    scat("staz_ferro", -1.8, 1.8, 2.9, 4.33, AVANTI - .41, AVANTI - .32)
    poli("deco_staz_atlante", [(1.75, 2.95, AVANTI + .42), (1.75, 4.28, AVANTI + .42), (-1.75, 4.28, AVANTI + .42), (-1.75, 2.95, AVANTI + .42)], (0, 0, 1), ritaglio("tabellone"))
    scat("staz_ferro", -1.8, 1.8, 2.9, 4.33, AVANTI + .32, AVANTI + .41)
    s = Parete(-ATRIO, 3.9, (1, 0))
    s.quadro("deco_staz_atlante", -2.6, 2.6, PIANO, PIANO + 2.86, .03, ritaglio("sportello"))
    s.scatola("staz_rivestito", -2.6, 2.6, PIANO, PIANO + 1.02, 0, .45, sotto=False)
    s.quadro("deco_staz_atlante", 9.2, 10.6, 1.1, 3.1, .03, ritaglio("manifesto"))
    e = Parete(ATRIO, 13, (-1, 0))
    e.quadro("deco_staz_atlante", -3.4, 3.4, PIANO, 3.5, .03, ritaglio("vetrata"))
    e.scatola("staz_ferro", -.9, .9, 3.55, 4.2, 0, .12)
    e.quadro("deco_staz_atlante", -.85, .85, 3.58, 4.17, .13, ritaglio("bar"))
    for z in (3.0, 4.2):
        scat("staz_grigio", ATRIO - .55, ATRIO, PIANO, PIANO + 1.8, z - .42, z + .42, "be")
        Parete(ATRIO - .55, z, (-1, 0)).quadro("deco_staz_atlante", -.40, .40, PIANO + .05, PIANO + 1.75, .012, ritaglio("macchina"))
    for x in (-5.9, 5.9):
        for z in (10.6, 13.4):
            scat("staz_crema", x - .28, x + .28, PIANO + .36, PIANO + .46, z - 1, z + 1)
            for q in (-.75, .75):
                scat("staz_ferro", x - .22, x + .22, PIANO, PIANO + .36, z + q - .05, z + q + .05, "ab")
    for x in (-5.9, 0, 5.9):
        for z in (3.8, 10.2, 14.6):
            scat("deco_lanterna_staz", x - .09, x + .09, SOFFITTO - .07, SOFFITTO - .01, z - 1.2, z + 1.2, "a")
    totem = Parete(4.1 - 2.05, -.95, (0, -1))                        # il cartello rosso fuori, fra due porte
    totem.scatola("staz_corten", -.32, .32, 0, 1.75, -.12, 0, sotto=False)
    totem.quadro("deco_staz_atlante", -.32, .32, .1, 1.75, .012, ritaglio("biglietteria"))


# ------------------------------------------------------------------ pensiline

def pensilina_piazzale():
    """Quella moderna sopra le porte: lamiera color ruggine, sotto le doghe, sopra l'insegna."""
    x, z, y0, y1 = 10.0, -4.6, 5.14, 5.58
    scat("staz_corten", -x, x, y0, y1, z, -.02, "br")
    poli("deco_staz_doghe", [(-x, y0, z), (-x, y0, 0), (x, y0, 0), (x, y0, z)], (0, -1, 0))
    for k in range(-2, 3):
        scat("deco_lanterna_staz", k * 4 - .8, k * 4 + .8, y0 - .03, y0, -2.1, -1.98, "a")
    w = Parete(0, -2.6, (0, -1))
    w.scatola("staz_grigio", -2.1, 2.1, 5.98, 6.64, -.12, 0)
    poli("staz_grigio", [w.p(-2.1, 5.98, -.12), w.p(-2.1, 6.64, -.12), w.p(2.1, 6.64, -.12), w.p(2.1, 5.98, -.12)], (0, 0, 1))
    w.quadro("deco_staz_atlante", -2.1, 2.1, 5.98, 6.64, .012, ritaglio("insegna"))
    for s in (-1.9, -1.1, 1.1, 1.9):
        scat("deco_staz_ferro", s - .04, s + .04, y1, 5.98, -2.58, -2.5, "ab")


def tondo(mat, x, z, profilo, lati=6):
    """Colonna: profilo di (raggio, altezza), con le facce lisciate."""
    c = [(math.cos(2 * math.pi * (k + .5) / lati), math.sin(2 * math.pi * (k + .5) / lati)) for k in range(lati)]
    p = pz(mat)
    for (r0, y0), (r1, y1) in zip(profilo, profilo[1:]):
        for (ax, az), (bx, bz) in zip(c, c[1:] + c[:1]):
            p.faccia([(x + ax * r0, y0, z + az * r0), (x + ax * r1, y1, z + az * r1), (x + bx * r1, y1, z + bz * r1), (x + bx * r0, y0, z + bz * r0)],
                     [(0, 0), (0, 1), (1, 1), (1, 0)], np.array((ax + bx, 0.0, az + bz)))


def cartello(nome, x, y, z, largo, alto, verso="x", appeso=None):
    """Tabella a due facce: verso 'x' = si legge camminando lungo il binario, 'z' = dal treno."""
    n = (1, 0) if verso == "x" else (0, 1)
    for k in (1, -1):
        w = Parete(x, z, (n[0] * k, n[1] * k))
        w.scatola("deco_staz_ferro", -largo / 2 - .02, largo / 2 + .02, y - .02, y + alto + .02, 0, .035)
        w.quadro("deco_staz_atlante", -largo / 2, largo / 2, y, y + alto, .042, ritaglio(nome))
    if appeso:
        w = Parete(x, z, n)
        for s in (-largo / 2 + .08, largo / 2 - .08):
            q = w.p(s, 0)
            scat("deco_staz_ferro", q[0] - .02, q[0] + .02, y + alto, appeso, q[2] - .02, q[2] + .02, "ab")


def pensilina_ferro():
    """Lato binario 1: colonne di ghisa, trave a traliccio, tetto a farfalla che scarica sulla trave."""
    x0, x1, zc, zf = -60.0, 61.0, 22.35, 23.5
    ym, yc, yf = 4.68, 3.98, 4.28                                    # quota al muro, sulla trave, sul bordo
    for y, k, mat in ((0, -1, "staz_bianco"), (.07, 1, "staz_bianco")):
        poli(mat, [(x0, ym + y, FONDO), (x0, yc + y, zc), (x1, yc + y, zc), (x1, ym + y, FONDO)], (0, k, 0))
        poli(mat, [(x0, yc + y, zc), (x0, yf + y, zf), (x1, yf + y, zf), (x1, yc + y, zc)], (0, k, 0))
    doppia("deco_staz_ferro", [(x0, yf - .14, zf), (x0, yf + .1, zf), (x1, yf + .1, zf), (x1, yf - .14, zf)], (0, 0, 1))
    doppia("deco_staz_traliccio", [(x0, 3.42, zc), (x0, 3.94, zc), (x1, 3.94, zc), (x1, 3.42, zc)], (0, 0, 1),
           [(0, 0), (0, 1), ((x1 - x0) / 2, 1), ((x1 - x0) / 2, 0)])
    n = 24
    for i in range(n + 1):
        x = x0 + .4 + (x1 - x0 - .8) * i / n
        tondo("staz_ferro", x, zc, [(.17, .28), (.17, .62), (.11, .72), (.085, 3.1), (.16, 3.24), (.16, 3.42)])
        for (za, ya), (zb, yb) in (((FONDO, ym), (zc, yc)), ((zc, yc), (zf, yf))):      # puntoni sotto il tetto
            for s, v in ((-.045, (-1, 0, 0)), (.045, (1, 0, 0))):
                poli("deco_staz_ferro", [(x + s, ya - .16, za), (x + s, ya, za), (x + s, yb, zb), (x + s, yb - .16, zb)], v)
            poli("deco_staz_ferro", [(x - .045, ya - .16, za), (x + .045, ya - .16, za), (x + .045, yb - .16, zb), (x - .045, yb - .16, zb)], (0, -1, 0))
        for k, l in ((-1, .85), (1, .6)):                            # mensole ad arco ai lati della colonna
            y1 = yc - .16 + (.7 / (zc - FONDO) if k < 0 else .3 / (zf - zc)) * l
            c = [(zc + k * .08, 3.05), (zc + k * .08, 3.3), (zc + k * l * .5, 3.72), (zc + k * l, y1)]
            d = [(zc + k * l * .32, 3.26), (zc + k * l * .72, y1 - .06)]
            doppia("deco_staz_ferro", [(x, y, z) for z, y in (c[0], c[1], d[0])], (1, 0, 0))
            doppia("deco_staz_ferro", [(x, y, z) for z, y in (c[1], c[2], d[1], d[0])], (1, 0, 0))
            doppia("deco_staz_ferro", [(x, y, z) for z, y in (c[2], c[3], d[1])], (1, 0, 0))
        if i % 3 == 1:
            scat("deco_lanterna_staz", x + 1.6, x + 3.2, 4.08, 4.13, 20.9, 21.0, "a")
    for x in (-46, -21, 21, 44):
        cartello("lecce", x, 2.72, zc + .5, 1.3, .55, "z", 4.1)
    for x in (-14, 14):
        cartello("uscita", x, 2.75, 20.7, 1.9, .65, "x", 4.3)
    cartello("bar", 30.9, 3.0, 19.35, .9, .4, "x")


def tratto(contorno, x):
    """Dove una retta x = costante taglia il contorno di una banchina (coordinate del modello)."""
    z = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(contorno, contorno[1:] + contorno[:1])
         if min(a[0], b[0]) <= x < max(a[0], b[0])]
    return min(z), max(z)


def pensilina_isola(contorno, binari):
    """Cemento bianco: pilastri in fila ogni 9,6 m e una soletta che sporge da due parti."""
    x0, x1, y0, y1 = -66.0, 55.0, 4.72, 5.32
    A, B = tratto(contorno, x0), tratto(contorno, x1)
    m = lambda x, k: A[k] + (B[k] - A[k]) * (x - x0) / (x1 - x0)
    pezzi = [x0 + (x1 - x0) * k / 4 for k in range(5)]
    sporge = .55
    for a, b in zip(pezzi, pezzi[1:]):
        for y, v in ((y0, -1), (y1, 1)):
            poli("staz_bianco", [(a, y, m(a, 0) - sporge), (a, y, m(a, 1) + sporge), (b, y, m(b, 1) + sporge), (b, y, m(b, 0) - sporge)], (0, v, 0))
        for k, s in ((0, -1), (1, 1)):
            poli("staz_bianco", [(a, y0, m(a, k) + s * sporge), (a, y1, m(a, k) + s * sporge), (b, y1, m(b, k) + s * sporge), (b, y0, m(b, k) + s * sporge)], (0, 0, s))
    for x, v in ((x0, -1), (x1, 1)):
        poli("staz_bianco", [(x, y0, m(x, 0) - sporge), (x, y1, m(x, 0) - sporge), (x, y1, m(x, 1) + sporge), (x, y0, m(x, 1) + sporge)], (v, 0, 0))
    c = lambda x: (m(x, 0) + m(x, 1)) / 2
    for i in range(13):
        x = x0 + 2.9 + 9.6 * i
        z = c(x)
        scat("staz_rivestito", x - .37, x + .37, .28, 2.6, z - .37, z + .37, "b")
        scat("staz_bianco", x - .34, x + .34, 2.6, y0, z - .34, z + .34, "ab")
        if i in (2, 6, 10):
            for k, s in ((0, -1), (1, 1)):
                n = binari[k]
                Parete(x, z + s * .345, (0, s)).quadro("deco_staz_atlante", -.2, .2, 2.75, 3.15, .01, ritaglio("numeri", (n - 2) / 4, (n - 1) / 4))
        if i < 12:
            for s in (-1.2, 1.2):
                scat("deco_lanterna_staz", x + 3.6, x + 6.0, y0 - .06, y0, z + s - .06, z + s + .06, "a")
        if i in (1, 5, 9):
            cartello("lecce", x + 4.8, 2.95, c(x + 4.8), 1.3, .55, "z", y0)
        if i in (3, 8):
            cartello("vietato", x + 2.4, 3.1, c(x + 2.4), 1.9, .38, "z", y0)


def pensilina_volta(contorno):
    """Terza banchina: tettoia di metallo a botte, azzurra, su montanti grigi."""
    x0, x1, r = -24.0, 3.0, 1.55
    z = [sum(tratto(contorno, x)) / 2 for x in (x0, x1)]
    c = lambda x: z[0] + (z[1] - z[0]) * (x - x0) / (x1 - x0)
    arco = [(r * math.cos(math.pi * k / 8), 2.95 + .95 * math.sin(math.pi * k / 8)) for k in range(9)]
    for k in range(8):
        (a, ya), (b, yb) = arco[k], arco[k + 1]
        doppia("deco_staz_volta", [(x0, ya, c(x0) + a), (x0, yb, c(x0) + b), (x1, yb, c(x1) + b), (x1, ya, c(x1) + a)], (0, (ya + yb) / 2 - 2.5, a + b))
    for i in range(10):
        x = x0 + .1 + (x1 - x0 - .2) * i / 9
        for s in (-1, 1):
            q = c(x) + s * r
            scat("staz_grigio", x - .05, x + .05, .28, 2.98, q - .05, q + .05, "ab")
        for k in range(8):
            (a, ya), (b, yb) = arco[k], arco[k + 1]
            for e, v in ((-.04, (-1, 0, 0)), (.04, (1, 0, 0))):
                poli("deco_staz_grigio", [(x + e, ya - .1, c(x) + a), (x + e, ya + .015, c(x) + a), (x + e, yb + .015, c(x) + b), (x + e, yb - .1, c(x) + b)], v)
    for s in (-1, 1):
        for a, b in ((x0, x1),):
            poli("deco_staz_grigio", [(a, 2.86, c(a) + s * (r + .02)), (a, 3.02, c(a) + s * (r + .02)), (b, 3.02, c(b) + s * (r + .02)), (b, 2.86, c(b) + s * (r + .02))], (0, 0, s))
            poli("deco_staz_grigio", [(a, 2.86, c(a) + s * (r - .02)), (a, 3.02, c(a) + s * (r - .02)), (b, 3.02, c(b) + s * (r - .02)), (b, 2.86, c(b) + s * (r - .02))], (0, 0, -s))


def banchine():
    """Le banchine di ferrovia.json (metri dal centro di Lecce) nelle coordinate del modello: [binario 1, isole...]."""
    s = json.load(open(os.path.join(QUI, "..", "sorgenti", "ferrovia.json"), encoding="utf-8"))["scali"]["lecce"]["banchine"]
    luogo = next(p for p in json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))["pois"] if p["id"] == "lecce_stazione")
    h, ox, oz = math.radians(luogo["heading"]), luogo["offset"]["x"], luogo["offset"]["y"]
    out = []
    for b in s:
        q = []
        for x, z in zip(b[::2], b[1::2]):
            dx, dz = x - ox, z - oz
            q.append((dx * math.cos(h) - dz * math.sin(h) - SPOSTA[0], dx * math.sin(h) + dz * math.cos(h) - SPOSTA[1]))
        out.append(q)
    return out


def main():
    for f in (intonaco, mattoni, pavimento, doghe, traliccio, atlante):
        f()
    fabbricato()
    pensilina_piazzale()
    pensilina_ferro()
    b = banchine()
    pensilina_isola(b[1], (2, 3))
    pensilina_isola(b[2], (4, 5))
    pensilina_volta(b[3])

    mats, parti, conti = [], [], {}
    for nome, p in PEZZI.items():
        dis, tinta = MATERIALI[nome][:2]
        m = {"name": nome, "color": list(tinta)}
        if dis:
            m["tex"] = "props/stazione_" + dis
        if len(MATERIALI[nome]) > 2:
            m["cutout"] = True
        v = np.array(p.v) + np.array((SPOSTA[0], 0, SPOSTA[1]))
        parti.append({"m": len(mats), "v": [round(float(c), 3) for c in v.ravel()], "n": [round(float(c), 3) for c in np.array(p.n).ravel()],
                      "uv": [round(float(c), 4) for c in np.array(p.uv).ravel()], "t": p.t})
        mats.append(m)
        conti[nome] = len(p.t) // 3
    # punti luce di notte: atrio, pensilina di ferro, isole (x, y, z)
    luci = [(x, 4.6, z) for x in (-5.9, 5.9) for z in (4.5, 13.5)] + [(x, 5.0, -2.2) for x in (-6, 6)] + [(x, 3.9, 21) for x in range(-52, 60, 15)]
    for q in b[1:3]:
        luci += [(x, 4.5, sum(tratto(q, x)) / 2) for x in range(-56, 55, 19)]
    luci += [(x, 3.4, sum(tratto(b[3], x)) / 2) for x in (-18, -3)]
    luci = [round(c, 2) for x, y, z in luci for c in (x + SPOSTA[0], y, z + SPOSTA[1])]
    json.dump({"materials": mats, "parts": parti, "luci": luci}, open(os.path.join(RES, "Props", "stazione_lecce.json"), "w"), separators=(",", ":"))
    solidi = sum(n for m, n in conti.items() if not m.startswith("deco_"))
    print(f"{sum(conti.values())} triangoli ({solidi} con le collisioni), {len(luci) // 3} luci")
    print(", ".join(f"{m} {n}" for m, n in sorted(conti.items(), key=lambda q: -q[1])))


if __name__ == "__main__":
    main()
