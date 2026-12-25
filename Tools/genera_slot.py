#!/usr/bin/env python3
"""Compone il foglio delle figure della slot "La Taranta d'Oro": rulli, vetro con le luminarie, premi, pancia e display.

Uso:  python3 Tools/genera_slot.py [--prova <file.png>]
Scrive Assets/Salento/Resources/Salento/Textures/props/slot_taranta.png (2048 px). I simboli vengono da Tools/simboli_slot.py (Blender), l'ordine
sui rulli e i premi da Resources/Salento/slot.json: se cambiano lì, questo va rilanciato. Le zone del foglio (ZONE) sono ripetute in
Tools/modelli/slot_taranta.py, che ci appoggia le facce del modello, e in Missions/SlotTaranta.Scena.cs (rulli e cifre).
Serve: pip install numpy pillow scipy
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stemmi import ORO, Tela, allarga, metallo, rilievo  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
RISORSE = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
LATO = 2048
ZONE = {                                    # x, y, larga, alta (dall'alto)
    "rulli": (0, 0, 768, 2048),
    "arco": (784, 0, 1264, 860),
    "premi": (784, 876, 1264, 190),
    "pancia": (784, 1082, 1010, 760),
    "cifre": (1810, 1082, 238, 760),
    "display": (784, 1858, 1264, 190),
}
DATI = json.load(open(os.path.join(RISORSE, "slot.json"), encoding="utf-8"))


def carattere(nome, corpo):
    return ImageFont.truetype(os.path.join(QUI, "caratteri", nome), corpo)


def simbolo(nome, lato):
    """Il simbolo ritagliato, col lato lungo di `lato` pixel."""
    im = Image.open(os.path.join(QUI, "sorgenti", "slot", f"simbolo_{nome}.png")).convert("RGBA")
    a = np.asarray(im)[..., 3] > 8
    ys, xs = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]
    im = im.crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1))
    k = lato / max(im.size)
    # ridotto coi colori già moltiplicati, se no il bordo prende un alone scuro
    v = np.asarray(im).astype(np.float32) / 255
    v = np.dstack([v[..., :3] * v[..., 3:], v[..., 3]])
    misura = (max(1, round(im.width * k)), max(1, round(im.height * k)))
    v = np.dstack([np.asarray(Image.fromarray(v[..., i]).resize(misura, Image.LANCZOS)) for i in range(4)])
    rgb = np.where(v[..., 3:] > .004, v[..., :3] / np.maximum(v[..., 3:], .004), 0)
    return Image.fromarray((np.clip(np.dstack([rgb, v[..., 3]]), 0, 1) * 255).round().astype(np.uint8), "RGBA")


def posa(sotto, im, cx, cy, ombra=(5, 7, 6, .45), contorno=None):
    """Incolla al centro con l'ombra; contorno: (colore, spessore) tutto attorno, per staccarlo da un fondo scuro."""
    x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    a = Image.new("L", sotto.size)
    a.paste(im.getchannel("A"), (x, y))
    if ombra:
        dx, dy, r, f = ombra
        o = Image.new("L", sotto.size)
        o.paste(im.getchannel("A"), (x + dx, y + dy))
        o = o.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * f))
        sotto.paste(Image.new("RGB", sotto.size, (12, 4, 2)), (0, 0), o)
    if contorno:
        c = a.filter(ImageFilter.MaxFilter(contorno[1] * 2 + 1)).filter(ImageFilter.GaussianBlur(1))
        sotto.paste(Image.new("RGB", sotto.size, contorno[0]), (0, 0), c)
    sotto.paste(im, (x, y), im)


def sfondo(w, h, centro, bordo, cx=.5, cy=.5, raggi=0):
    """Vetro stampato illuminato da dietro: chiaro al centro, scuro ai bordi, volendo coi raggi."""
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    dx, dy = (xx / w - cx) * w / h, yy / h - cy
    d = np.hypot(dx, dy)
    k = np.exp(-(d / .55) ** 2)
    if raggi:
        a = np.arctan2(dy, dx)
        k *= 1 + .34 * np.tanh(5 * np.sin(a * raggi)) * np.clip(d * 3, 0, 1)
    c = np.array(bordo, np.float32) + (np.array(centro, np.float32) - np.array(bordo, np.float32)) * np.clip(k, 0, 1.2)[..., None]
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


def lampadine(im, punti, r):
    """punti: (x, y, colore). Lampadine accese, col loro alone."""
    base = np.asarray(im).astype(np.float32)
    alone = Image.new("RGB", im.size)
    d = ImageDraw.Draw(alone)
    for x, y, c in punti:
        d.ellipse((x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5), fill=c)
    a = np.asarray(alone.filter(ImageFilter.GaussianBlur(r * 1.5))).astype(np.float32)
    im = Image.fromarray(np.clip(255 - (255 - base) * (1 - a / 255 * .85), 0, 255).astype(np.uint8))
    s = 3
    x0, y0 = im.size
    su = Image.new("RGBA", (x0 * s, y0 * s))
    d = ImageDraw.Draw(su)
    for x, y, c in punti:
        d.ellipse([(q) * s for q in (x - r, y - r, x + r, y + r)], fill=tuple(int(v * .78) for v in c) + (255,))
        d.ellipse([(q) * s for q in (x - r * .74, y - r * .8, x + r * .74, y + r * .68)], fill=c + (255,))
        d.ellipse([(q) * s for q in (x - r * .42, y - r * .55, x + r * .3, y + r * .15)], fill=tuple(int(v + (255 - v) * .75) for v in c) + (255,))
    su = su.resize(im.size, Image.LANCZOS)
    im.paste(su, (0, 0), su)
    return im


def lettere_oro(im, testo, font, larga, cx, cy, bordo=9, scuro=(50, 6, 8), spazio=0.0):
    """Scritta in oro a rilievo col contorno scuro."""
    t = Tela(*im.size)
    t.c = np.asarray(im).astype(np.float32) / 255
    m = t.testo(testo, larga, cx, cy, spazio, None, font)
    f = allarga(m, bordo)
    t.metti(f, np.ones((t.H, t.W, 1), np.float32) * (np.array(scuro, np.float32) / 255), (6, 10, 8, .6))
    t.metti(m, metallo(t, rilievo(m, "tondo", 11, .9, 2.0), ORO, .56, 5, .12) * 1.16)
    return Image.fromarray((np.clip(t.c, 0, 1) * 255).astype(np.uint8))


# ------------------------------------------------------------------ le zone

GIALLO, ROSSO, VERDE, BLU, BIANCO = (255, 205, 70), (255, 60, 40), (70, 230, 90), (80, 150, 255), (255, 240, 205)


def rulli():
    """Tre strisce di dieci caselle. Una casella è larga 132 mm e alta 104: si disegna in scala e poi si porta nel foglio."""
    k = 2.6
    cw, ch, n = round(132 * k), round(103.7 * k), 10
    striscia = Image.new("RGB", (cw * 3, ch * n))
    # carta avorio, più scura ai bordi, coi due filetti
    x = np.linspace(-1, 1, cw)
    luce = 1 - .20 * np.abs(x) ** 5
    r = np.random.default_rng(4)
    for i, rullo in enumerate(DATI["rulli"]):
        a = np.ones((ch * n, cw, 3), np.float32) * [252, 243, 220] * luce[None, :, None]
        a += r.normal(0, 1.6, (ch * n, cw, 1))
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for s in (9, cw - 13):
            d.rectangle((s, 0, s + 3, ch * n), fill=(196, 40, 34))
        for j, q in enumerate(rullo["giro"]):
            nome = DATI["simboli"][q]["id"]
            lato = {"limone": 88, "campana": 88, "pasticciotto": 96, "tamburello": 92, "taranta": 95, "sette": 86}[nome]
            s = simbolo(nome, round(lato * k))
            if s.height > ch * .95:
                s = simbolo(nome, round(lato * k * ch * .95 / s.height))
            posa(im, s, cw / 2, ch * (j + .5), (4, 6, 5, .38))
        striscia.paste(im, (cw * i, 0))
    return striscia


def arco():
    """Il vetro in cima: un arco di luminarie, come alla festa di Santu Paulu, con la taranta nel mezzo e il nome."""
    w, h = ZONE["arco"][2:]
    im = sfondo(w, h, (214, 26, 30), (34, 2, 12), .5, .42, 12)
    cx, cy = w / 2, 640
    punti = []
    for raggio, passo, colori in ((590, 30, (GIALLO, BIANCO)), (500, 28, (ROSSO, GIALLO, VERDE, GIALLO)), (410, 30, (BLU, BIANCO))):
        n = int(math.pi * raggio / passo)
        for i in range(n + 1):
            a = math.pi * i / n
            punti.append((cx - math.cos(a) * raggio * .985, cy - math.sin(a) * raggio * .985 + 8, colori[i % len(colori)]))
    for i in range(11):                     # i rosoni fra un arco e l'altro
        a = math.pi * (i + .5) / 11
        for raggio, r2, m, c in ((545, 21, 8, VERDE if i % 2 else ROSSO), (455, 19, 7, GIALLO if i % 2 else BLU)):
            x, y = cx - math.cos(a) * raggio * .985, cy - math.sin(a) * raggio * .985 + 8
            punti.append((x, y, BIANCO))
            punti += [(x + math.cos(2 * math.pi * k / m) * r2, y + math.sin(2 * math.pi * k / m) * r2, c) for k in range(m)]
    im = lampadine(im, punti, 7.2)
    s = simbolo("taranta", 420)
    posa(im, s, cx, 428, (8, 14, 12, .7), ((255, 196, 84), 5))
    return lettere_oro(im, "La Taranta d'Oro", "Lobster-Regular.ttf", 1130, cx, 738, 11)


def premi():
    w, h = ZONE["premi"][2:]
    im = sfondo(w, h, (52, 40, 120), (12, 8, 40), .5, .4)
    d = ImageDraw.Draw(im)
    ordine = sorted(DATI["simboli"], key=lambda s: -s["paga"])
    passo = (w - 24) / len(ordine)
    f, f2 = carattere("AlfaSlabOne.ttf", 45), carattere("Poppins-Medium.ttf", 33)
    for i, s in enumerate(ordine):
        x = 12 + passo * i
        d.rounded_rectangle((x + 5, 10, x + passo - 5, 128), 14, fill=(250, 240, 214), outline=(236, 178, 60), width=4)
        posa(im, simbolo(s["id"], 84), x + 53, 69, (3, 4, 4, .35))
        d.text((x + passo - 17, 69), f"x{s['paga']}", font=f, fill=(150, 14, 20), anchor="rm")
    due = f"{DATI['dueUguali']['paga']:g}".replace(".", ",")
    d.text((w / 2, 159), f"Premi per tre uguali.  Due uguali qualsiasi: x{due}", font=f2, fill=(255, 226, 150), anchor="mm")
    return im


def pancia():
    w, h = ZONE["pancia"][2:]
    im = sfondo(w, h, (236, 120, 24), (92, 8, 14), .5, .44, 14)
    punti = []
    for i in range(44):
        punti += [(24 + (w - 48) * i / 43, y, GIALLO if i % 2 else BIANCO) for y in (24, h - 24)]
    for i in range(1, 32):
        punti += [(x, 24 + (h - 48) * i / 32, GIALLO if i % 2 else BIANCO) for x in (24, w - 24)]
    im = lampadine(im, punti, 6.5)
    for nome, lato, x, y in (("limone", 210, 190, 210), ("pasticciotto", 230, w - 196, 214), ("campana", 200, 180, 430), ("sette", 210, w - 176, 440)):
        posa(im, simbolo(nome, lato), x, y, (7, 11, 9, .5))
    posa(im, simbolo("tamburello", 440), w / 2, 286, (10, 16, 14, .6), ((255, 222, 140), 5))
    im = lettere_oro(im, "Pizzica e vinci!", "Lobster-Regular.ttf", 720, w / 2, 598, 9)
    ImageDraw.Draw(im).text((w / 2, 694), "Vietato ai minori di 18 anni. Il gioco può farti male.", font=carattere("Poppins-Medium.ttf", 27), fill=(255, 236, 200), anchor="mm")
    return im


SEGMENTI = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def cifra(n, w, h, acceso, spento, fondo):
    """Una cifra a sette segmenti, un po' inclinata; n = None: tutta spenta."""
    s, m, g = 4, w * .15, h * .085
    im = Image.new("RGB", (w * s, h * s), fondo)
    d = ImageDraw.Draw(im)
    x0, x1, y0, ym, y1 = m + w * .03, w - m - w * .03, m * .8, h / 2, h - m * .8

    def tratto(ax, ay, bx, by, c):
        lungo = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / lungo, (by - ay) / lungo
        q = g * .5
        p = [(ax + ux * 1.5, ay + uy * 1.5), (ax + ux * (q + 1.5) - uy * q, ay + uy * (q + 1.5) + ux * q), (bx - ux * (q + 1.5) - uy * q, by - uy * (q + 1.5) + ux * q),
             (bx - ux * 1.5, by - uy * 1.5), (bx - ux * (q + 1.5) + uy * q, by - uy * (q + 1.5) - ux * q), (ax + ux * (q + 1.5) + uy * q, ay + uy * (q + 1.5) - ux * q)]
        d.polygon([((x + (h / 2 - y) * .08) * s, y * s) for x, y in p], fill=c)
    posti = {"a": (x0, y0, x1, y0), "b": (x1, y0, x1, ym), "c": (x1, ym, x1, y1), "d": (x0, y1, x1, y1), "e": (x0, ym, x0, y1), "f": (x0, y0, x0, ym), "g": (x0, ym, x1, ym)}
    si = SEGMENTI.get(n, "")
    for k, v in posti.items():
        if k not in si:
            tratto(*v, spento)
    for k in si:
        tratto(*posti[k], acceso)
    return im.resize((w, h), Image.LANCZOS)


def cifre():
    """Le dieci cifre dei display, due per riga, più la casella spenta: 0 1 / 2 3 / ... / spenta."""
    w, h = ZONE["cifre"][2:]
    cw, ch = w // 2, 126
    im = Image.new("RGB", (w, h), (16, 3, 3))
    for i in range(11):
        c = cifra(i if i < 10 else None, cw, ch, (255, 58, 30), (52, 10, 8), (16, 3, 3))
        alone = np.asarray(c.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
        c = Image.fromarray(np.clip(np.asarray(c).astype(np.float32) + (alone - [16, 3, 3]) * .45, 0, 255).astype(np.uint8))
        im.paste(c, (i % 2 * cw, i // 2 * ch))
    return im


def display():
    w, h = ZONE["display"][2:]
    im = sfondo(w, h, (58, 50, 66), (20, 16, 26), .5, .2)
    d = ImageDraw.Draw(im)
    f = carattere("Oswald.ttf", 44)
    f.set_variation_by_axes([600])
    for i, t in enumerate(("SOLDI", "PUNTATA", "VINCITA")):
        x = w * (i * 2 + 1) / 6
        d.text((x, 34), t, font=f, fill=(255, 214, 130), anchor="mm")
        d.rounded_rectangle((x - 186, 62, x + 186, 178), 10, fill=(16, 3, 3), outline=(150, 140, 130), width=4)
    return im


def main():
    foglio = Image.new("RGB", (LATO, LATO), (20, 10, 8))
    for nome, (x, y, w, h) in ZONE.items():
        im = globals()[nome]()
        foglio.paste(im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS), (x, y))
    dove = sys.argv[sys.argv.index("--prova") + 1] if "--prova" in sys.argv else os.path.join(RISORSE, "Textures", "props", "slot_taranta.png")
    os.makedirs(os.path.dirname(os.path.abspath(dove)), exist_ok=True)
    foglio.save(dove, optimize=True)
    print(dove, foglio.size)


if __name__ == "__main__":
    main()
