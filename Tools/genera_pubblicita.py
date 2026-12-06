#!/usr/bin/env python3
"""
Disegna i cartelloni pubblicitari da Tools/pubblicita.json in
Assets/Salento/Resources/Salento/Pubblicita/<id>.png (1024x512). Il gioco li mette lungo le strade.

Uso:  python3 Tools/genera_pubblicita.py
Richiede pillow (pip install pillow).
"""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from genera_negozi import draw_icon, font, hex2rgb  # noqa: E402  (stesse icone delle insegne)

OUT = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Pubblicita")


def fit(d, text, names, start, max_w):
    size = start
    while size > 20 and d.textlength(text, font=font(names, size)) > max_w:
        size -= 3
    return font(names, size)


def draw(m, path):
    W, H = 1024, 512
    bg, fg = hex2rgb(m["sfondo"]), hex2rgb(m["testo"])
    im = Image.new("RGB", (W, H), bg[:3])
    d = ImageDraw.Draw(im)
    # fascia decorativa e icona grande a sinistra
    d.rectangle([0, H - 70, W, H], fill=fg[:3])
    d.ellipse([40, 90, 340, 390], outline=fg, width=10)
    draw_icon(d, m["icona"], 190, 240, fg, bg)
    bold = ["DejaVuSans-Bold.ttf"]
    serif = ["DejaVuSerif-BoldItalic.ttf", "DejaVuSerif-Bold.ttf"]
    tx, max_w = 380, W - 410
    f1 = fit(d, m["titolo"], bold, 76, max_w)
    d.text((tx, 95), m["titolo"], font=f1, fill=fg)
    f2 = fit(d, m["slogan"], serif, 50, max_w)
    d.text((tx, 215), m["slogan"], font=f2, fill=fg)
    f3 = fit(d, m["sotto"], ["DejaVuSans.ttf"], 34, W - 60)
    d.text((30, H - 56), m["sotto"], font=f3, fill=bg[:3])
    im.save(path, optimize=True)


def main():
    spec = json.load(open(os.path.join(HERE, "pubblicita.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    for m in spec["manifesti"]:
        draw(m, os.path.join(OUT, m["id"] + ".png"))
    print(f"{len(spec['manifesti'])} cartelloni -> {OUT}")


if __name__ == "__main__":
    main()
