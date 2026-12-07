#!/usr/bin/env python3
"""
Texture disegnate per il gioco (nessuna foto):
  Assets/Salento/Resources/Salento/Textures/muretto.jpg   pietre a secco (muretti e pajare), 512x256 ripetibile:
                                                         2 m di larghezza x 1 m di altezza nel gioco

Uso:  python3 Tools/genera_texture.py
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Textures")


def muretto(path, W=512, H=256, seed=3):
    rng = random.Random(seed)
    img = Image.new("RGB", (W, H), (70, 64, 56))           # fughe scure fra le pietre
    d = ImageDraw.Draw(img)
    y = 0
    while y < H:
        h = rng.randint(24, 44)
        x = rng.randint(-40, 0)
        while x < W:
            w = rng.randint(34, 90)
            # pietra irregolare: rettangolo con gli spigoli spostati, ripetuta ai bordi per la continuità
            j = lambda: rng.randint(-5, 5)
            pts = [(x + 3 + j(), y + 3 + j()), (x + w - 3 + j(), y + 3 + j()),
                   (x + w - 2 + j(), y + h // 2 + j()), (x + w - 3 + j(), y + h - 3 + j()),
                   (x + 3 + j(), y + h - 3 + j()), (x + 2 + j(), y + h // 2 + j())]
            base = rng.randint(150, 200)
            col = (base, int(base * rng.uniform(0.95, 0.98)), int(base * rng.uniform(0.86, 0.92)))
            for dx in (-W, 0, W):
                for dy in (-H, 0, H):
                    d.polygon([(px + dx, py + dy) for px, py in pts], fill=col)
                    # luce in alto a sinistra, ombra in basso
                    d.line([(pts[0][0] + dx, pts[0][1] + dy), (pts[1][0] + dx, pts[1][1] + dy)],
                           fill=tuple(min(255, c + 25) for c in col), width=2)
                    d.line([(pts[3][0] + dx, pts[3][1] + dy), (pts[4][0] + dx, pts[4][1] + dy)],
                           fill=tuple(int(c * 0.7) for c in col), width=2)
            x += w
        y += h
    # grana e licheni
    for _ in range(4000):
        px, py = rng.randrange(W), rng.randrange(H)
        c = img.getpixel((px, py))
        k = rng.uniform(0.8, 1.15)
        img.putpixel((px, py), tuple(max(0, min(255, int(v * k))) for v in c))
    for _ in range(25):
        px, py, r = rng.randrange(W), rng.randrange(H), rng.randint(1, 3)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(165, 162, 120))
    img = img.filter(ImageFilter.SMOOTH)
    img.save(path, quality=88)


def main():
    os.makedirs(OUT, exist_ok=True)
    muretto(os.path.join(OUT, "muretto.jpg"))
    print("texture ->", OUT)


if __name__ == "__main__":
    main()
