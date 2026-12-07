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


# ------------------------------------------------------------------ affreschi (Basilica di Santa Caterina, in stile)

LAPIS = (38, 62, 120)
OCRA = (196, 150, 82)
ROSSO = (150, 48, 38)
ORO = (214, 170, 70)
VERDE = (70, 105, 70)
CARNE = (222, 186, 150)


def _patina(img, rng, crepe=40):
    d = ImageDraw.Draw(img)
    W, H = img.size
    for _ in range(9000):
        x, y = rng.randrange(W), rng.randrange(H)
        c = img.getpixel((x, y))
        k = rng.uniform(0.85, 1.08)
        img.putpixel((x, y), tuple(max(0, min(255, int(v * k))) for v in c))
    for _ in range(crepe):  # crepe e cadute di colore
        x, y = rng.randrange(W), rng.randrange(H)
        pts = [(x, y)]
        for _ in range(rng.randint(3, 8)):
            x += rng.randint(-25, 25); y += rng.randint(-25, 25)
            pts.append((x, y))
        d.line(pts, fill=(120, 105, 85), width=1)
    for _ in range(12):
        x, y, r = rng.randrange(W), rng.randrange(H), rng.randint(6, 22)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(205, 190, 160))  # intonaco scoperto
    return img.filter(ImageFilter.SMOOTH)


def _figura(d, x, base, h, veste, rng, aureola=True):
    """Santo/personaggio stilizzato: veste, mantello, volto, aureola."""
    w = h * 0.32
    d.polygon([(x - w, base), (x + w, base), (x + w * 0.55, base - h * 0.78), (x - w * 0.55, base - h * 0.78)], fill=veste)
    manto = tuple(int(c * 0.72) for c in veste)
    d.polygon([(x - w * 0.55, base - h * 0.78), (x - w * 1.05, base - h * 0.1), (x - w * 0.2, base - h * 0.2)], fill=manto)
    r = h * 0.11
    if aureola:
        d.ellipse([x - r * 1.7, base - h - r * 0.7, x + r * 1.7, base - h + r * 2.6], fill=ORO, outline=(150, 110, 40), width=2)
    d.ellipse([x - r, base - h, x + r, base - h + r * 2.1], fill=CARNE)
    d.line([(x - r * 0.4, base - h + r * 0.9), (x - r * 0.15, base - h + r * 0.9)], fill=(80, 50, 40), width=2)
    d.line([(x + r * 0.15, base - h + r * 0.9), (x + r * 0.4, base - h + r * 0.9)], fill=(80, 50, 40), width=2)
    # braccio che indica o benedice
    side = rng.choice((-1, 1))
    d.line([(x + side * w * 0.4, base - h * 0.62), (x + side * w * 1.1, base - h * 0.78)], fill=veste, width=int(w * 0.35))


def affreschi_pareti(path, S=1024, seed=11):
    """6 m x 6 m di parete: velario in basso (0-1.5 m) e tre registri di scene sopra."""
    rng = random.Random(seed)
    img = Image.new("RGB", (S, S), (226, 210, 178))
    d = ImageDraw.Draw(img)
    px_m = S / 6.0
    # velario (finto tendaggio) da 0 a 1.4 m
    y_vel = S - int(1.4 * px_m)
    d.rectangle([0, y_vel, S, S], fill=(200, 185, 150))
    for x in range(0, S, 40):
        d.line([(x, y_vel), (x + 20, S)], fill=(170, 150, 115), width=6)
        d.arc([x - 20, y_vel - 25, x + 20, y_vel + 25], 0, 180, fill=ROSSO, width=4)
    d.rectangle([0, y_vel - 14, S, y_vel], fill=ROSSO)
    # tre registri di scene
    reg_h = (y_vel - 14) // 3
    vesti = [ROSSO, LAPIS, VERDE, OCRA, (120, 60, 110), (230, 220, 200)]
    for r in range(3):
        top = r * reg_h
        d.rectangle([0, top, S, top + reg_h], fill=(120, 40, 32))              # cornice rossa
        x = 10
        while x < S:
            pw = rng.randint(220, 330)
            pw = min(pw, S - x)
            if pw < 120:
                break
            x0, y0, x1, y1 = x + 10, top + 14, x + pw - 10, top + reg_h - 14
            # cielo blu in alto, terreno ocra in basso
            d.rectangle([x0, y0, x1, y1], fill=LAPIS)
            terra = y0 + int((y1 - y0) * 0.72)
            d.rectangle([x0, terra, x1, y1], fill=OCRA)
            # architettura o alberi sullo sfondo
            if rng.random() < 0.5:
                bx = rng.randint(x0 + 10, max(x0 + 11, x1 - 80))
                d.rectangle([bx, terra - 90, bx + 60, terra], fill=(220, 200, 170))
                d.polygon([(bx - 6, terra - 90), (bx + 66, terra - 90), (bx + 30, terra - 125)], fill=ROSSO)
                d.rectangle([bx + 22, terra - 50, bx + 38, terra], fill=(90, 70, 60))
            else:
                for _ in range(2):
                    tx = rng.randint(x0 + 20, max(x0 + 21, x1 - 20))
                    d.rectangle([tx - 3, terra - 60, tx + 3, terra], fill=(100, 70, 45))
                    d.ellipse([tx - 22, terra - 100, tx + 22, terra - 50], fill=VERDE)
            # 2-4 personaggi
            n = rng.randint(2, 4)
            for k in range(n):
                fx = x0 + (k + 0.6) * (x1 - x0) / (n + 0.2)
                _figura(d, fx, y1 - 10, (y1 - y0) * rng.uniform(0.62, 0.78), rng.choice(vesti), rng)
            # cartiglio con scritta (finta, in caratteri gotici stilizzati)
            d.rectangle([x0, y0, x1, y0 + 16], fill=(235, 225, 200))
            for cx in range(x0 + 6, x1 - 6, 9):
                d.line([(cx, y0 + 4), (cx, y0 + 12)], fill=(60, 40, 30), width=2)
            x += pw
    _patina(img, rng).save(path, quality=86)


def affreschi_volta(path, S=1024, seed=12):
    """Volte: cielo blu stellato, costoloni decorati, medaglioni con figure."""
    rng = random.Random(seed)
    img = Image.new("RGB", (S, S), LAPIS)
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y, r = rng.randrange(S), rng.randrange(S), rng.randint(3, 6)
        d.polygon([(x, y - r), (x + r * 0.3, y - r * 0.3), (x + r, y), (x + r * 0.3, y + r * 0.3),
                   (x, y + r), (x - r * 0.3, y + r * 0.3), (x - r, y), (x - r * 0.3, y - r * 0.3)], fill=ORO)
    # costoloni (fasce decorate) sui bordi e in diagonale
    for (a, b) in (((0, 0), (S, S)), ((S, 0), (0, S))):
        d.line([a, b], fill=(160, 60, 40), width=26)
        d.line([a, b], fill=ORO, width=8)
    for edge in (0, S - 30):
        d.rectangle([0, edge, S, edge + 30], fill=(160, 60, 40))
        d.rectangle([edge, 0, edge + 30, S], fill=(160, 60, 40))
        for k in range(0, S, 40):
            d.ellipse([k + 10, edge + 8, k + 24, edge + 22], fill=ORO)
            d.ellipse([edge + 8, k + 10, edge + 22, k + 24], fill=ORO)
    # medaglioni con figure (evangelisti, angeli)
    for (cx, cy) in ((S // 2, S // 4), (S // 4, S // 2), (3 * S // 4, S // 2), (S // 2, 3 * S // 4)):
        r = 110
        d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(160, 60, 40))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(222, 205, 160))
        _figura(d, cx, cy + r * 0.8, r * 1.4, rng.choice([ROSSO, VERDE, (120, 60, 110)]), rng)
        # ali d'angelo
        for sx in (-1, 1):
            d.polygon([(cx + sx * 20, cy - 10), (cx + sx * 95, cy - 70), (cx + sx * 80, cy + 30)], fill=(235, 230, 215))
    _patina(img, rng, crepe=25).save(path, quality=86)


def pavimento(path, S=512, seed=13):
    """Lastre di pietra chiara alternate (2 m x 2 m per texture)."""
    rng = random.Random(seed)
    img = Image.new("RGB", (S, S), (150, 140, 120))
    d = ImageDraw.Draw(img)
    n = 4
    c = S // n
    for i in range(n):
        for j in range(n):
            base = rng.randint(200, 228) if (i + j) % 2 == 0 else rng.randint(170, 190)
            d.rectangle([i * c + 2, j * c + 2, (i + 1) * c - 2, (j + 1) * c - 2], fill=(base, int(base * 0.95), int(base * 0.86)))
    _patina(img, rng, crepe=10).save(path, quality=88)


def main():
    os.makedirs(OUT, exist_ok=True)
    muretto(os.path.join(OUT, "muretto.jpg"))
    # gli affreschi servono ai modelli di Blender (finiscono dentro l'FBX della basilica)
    mod = os.path.join(HERE, "modelli", "texture")
    os.makedirs(mod, exist_ok=True)
    affreschi_pareti(os.path.join(mod, "affreschi_pareti.jpg"))
    affreschi_volta(os.path.join(mod, "affreschi_volta.jpg"))
    pavimento(os.path.join(mod, "pavimento_chiesa.jpg"))
    print("texture ->", OUT)


if __name__ == "__main__":
    main()
