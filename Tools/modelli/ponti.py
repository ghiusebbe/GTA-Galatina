"""Disegni per i ponti (Scripts/World/Viadotti.cs): cemento gettato, travi di ferro dei ponti ferroviari, rete di protezione.

    python3 Tools/modelli/ponti.py

Scrive in Assets/Salento/Resources/Salento/Textures/:
  cemento.png      4 m per il lungo, 6,4 dall'alto in basso (tutto il muro, così le colature non ricominciano): pannelli delle casseforme, fori dei tiranti, colature scure che scendono dall'alto
  ponte_ferro.png  2 m per il lungo; dall'alto in basso tutta la trave: vernice verde, ribattini, ruggine
  rete.png         mezzo metro di rete a maglie, col resto trasparente
  cancellata.png   un metro di recinzione a sbarre, alta quanto la recinzione (OsmTownBuilder.Cancellata), col resto trasparente
Solo numpy e pillow, tutto disegnato qui.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Textures")


def macchie(rng, n, celle, w=None):
    """Rumore morbido n x n fra -1 e 1 che si ripete ai bordi."""
    a = rng.standard_normal((celle, celle if w is None else w))
    a = np.tile(a, (3, 3))
    i = Image.fromarray(a.astype("float32"), "F").resize((n * 3, n * 3), Image.BICUBIC)
    a = np.asarray(i)[n:2 * n, n:2 * n]
    return a / max(1e-6, np.abs(a).max())


def cemento():
    n, r, rng = 512, random.Random(4), np.random.default_rng(4)
    a = 164 + 11 * macchie(rng, n, 4) + 8 * macchie(rng, n, 11) + 5 * macchie(rng, n, 60) + rng.normal(0, 3.2, (n, n))
    for x in range(4):                                       # ogni pannello un tono appena diverso
        for y in range(4):
            a[y * 128:y * 128 + 128, x * 128:x * 128 + 128] += r.uniform(-6, 6)
    col = Image.new("L", (n, n), 0)                          # colature: nascono in cima e si perdono scendendo
    d = ImageDraw.Draw(col)
    for _ in range(34):
        x, lungo, w = r.uniform(0, n), r.uniform(60, 420), r.uniform(2, 11)
        for y in range(0, int(lungo), 4):
            k = (1 - y / lungo) ** 1.3
            for v in (-n, 0, n):
                xx = x + v + 2.5 * math.sin(y * .03 + x)
                d.line((xx, y, xx, y + 5), fill=int(150 * k), width=max(1, int(w * (.5 + .5 * k))))
    a -= np.asarray(col.filter(ImageFilter.GaussianBlur(2.2)), float) * .42
    img = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "L")
    d = ImageDraw.Draw(img)
    for k in range(4):                                       # giunti fra i pannelli e fori dei tiranti
        for c, s in ((k * 128, 128), (k * 128 + 2, 184)):
            d.line((0, c, n, c), fill=s, width=2)
            if k % 2 == 0:
                d.line((c, 0, c, n), fill=s, width=2)
        for x in range(4):
            if r.random() < .85:
                cx, cy = x * 128 + 64, k * 128 + 40
                d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=96)
                d.line((cx, cy + 4, cx, cy + r.randint(12, 46)), fill=136, width=3)
    g = np.asarray(img.filter(ImageFilter.GaussianBlur(.6)).resize((256, 256), Image.LANCZOS), float)
    v = np.dstack([g * 1.04, g * 1.0, g * .925])
    verde = np.clip(macchie(rng, 256, 5) - .25, 0, 1)[..., None]          # un velo di licheni
    v = v * (1 - .3 * verde) + np.array([118, 116, 82.]) * .3 * verde
    salva(np.clip(v, 0, 255), "cemento.png")


def ponte_ferro():
    n, r, rng = 256, random.Random(9), np.random.default_rng(9)
    base = np.ones((n, n, 3)) * np.array([88, 104, 92.])
    base *= 1 + .10 * macchie(rng, n, 7)[..., None] + .05 * macchie(rng, n, 40)[..., None] + rng.normal(0, .02, (n, n, 1))
    # ruggine: a chiazze, di più in basso e sotto l'ala di sopra
    y = np.linspace(0, 1, n)[:, None]
    dove = macchie(rng, n, 9) * .6 + macchie(rng, n, 33) * .5 + .55 * np.clip(y - .55, 0, 1) * 1.6 + .35 * np.exp(-((y - .1) / .06) ** 2)
    k = np.clip((dove - .34) * 5, 0, 1)[..., None]
    rug = np.array([116, 66, 38.]) * (1 + .22 * macchie(rng, n, 25)[..., None])
    img = Image.fromarray(np.clip(base * (1 - k) + rug * k, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(img)
    for riga in (26, 230):                                   # angolari in alto e in basso, con i ribattini
        d.line((0, riga + 12, n, riga + 12), fill=(48, 54, 48), width=2)
        for x in range(8, n, 16):
            d.ellipse((x - 4, riga - 4, x + 4, riga + 4), fill=(58, 66, 58))
            d.ellipse((x - 4, riga - 5, x + 2, riga + 1), fill=(120, 134, 122))
    for x in (4, 132):                                       # lamiere affiancate
        d.line((x, 38, x, 222), fill=(60, 68, 60), width=2)
        for yy in range(48, 220, 18):
            d.ellipse((x + 6, yy - 3, x + 12, yy + 3), fill=(62, 70, 62))
    for _ in range(16):                                      # la ruggine cola
        x, a = r.randint(0, n), r.randint(30, 120)
        d.line((x, a, x, a + r.randint(20, 90)), fill=(110, 70, 46), width=1)
    salva(np.asarray(img.resize((128, 128), Image.LANCZOS), float), "ponte_ferro.png")


def rete():
    n, m = 256, 4                                            # quattro maglie a rombo per lato: 12 cm l'una
    a = Image.new("L", (n, n), 0)
    p = n // m
    for v in range(-1, m + 1):
        for s in (1, -1):
            i = Image.new("L", (n, n), 0)
            for x in (v * p - n, v * p, v * p + n):
                ImageDraw.Draw(i).line((x, 0, x + s * n, n), fill=255, width=9)
            a = ImageChops.lighter(a, i)
    alfa = a.resize((64, 64), Image.LANCZOS)
    img = Image.new("RGBA", (64, 64), (150, 158, 160, 0))
    img.putalpha(alfa)
    img.save(os.path.join(USCITA, "rete.png"), optimize=True)


def cancellata():
    img = Image.new("RGBA", (64, 128), (74, 74, 72, 0))
    d = ImageDraw.Draw(img)
    for x in range(2, 64, 8):                                # una sbarra ogni 12,5 cm
        d.rectangle((x, 0, x + 2, 127), fill=(66, 66, 65, 255))
        d.line((x, 0, x, 127), fill=(98, 98, 95, 255))
    for y in (14, 116):                                      # i due correnti
        d.rectangle((0, y, 63, y + 3), fill=(70, 70, 68, 255))
        d.line((0, y, 63, y), fill=(104, 104, 100, 255))
    img.save(os.path.join(USCITA, "cancellata.png"), optimize=True)


def salva(a, nome):
    Image.fromarray(a.astype("uint8")).save(os.path.join(USCITA, nome), optimize=True)


if __name__ == "__main__":
    cemento()
    ponte_ferro()
    rete()
    cancellata()
    for f in ("cemento.png", "ponte_ferro.png", "rete.png", "cancellata.png"):
        print(f, os.path.getsize(os.path.join(USCITA, f)) // 1024, "KB")
