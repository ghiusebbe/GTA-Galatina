#!/usr/bin/env python3
"""
Disegna i cartelloni pubblicitari da Tools/pubblicita.json in
Assets/Salento/Resources/Salento/Pubblicita/<id>.jpg (1536x768). Il gioco li mette lungo le strade.

Ogni manifesto = scena di sfondo (tramonto, mare, campagna con ulivi e pajare, barocco leccese,
notte della pizzica, studio, stadio) + prodotto illustrato a destra + testi a sinistra.
I disegni sono originali (niente loghi veri).

Uso:  python3 Tools/genera_pubblicita.py
Se esiste Tools/grafiche_ia/pubblicita/<id>.jpg (fatto a mano con l'IA, vedi prepara_grafica.py) si usa quello.
Richiede pillow (pip install pillow).
"""
import json
import math
import os
import random
import shutil
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from genera_negozi import font as _font, hex2rgb  # noqa: E402


def font(names, size):
    """Come genera_negozi.font, ma con caratteri di riserva (il corsivo non c'è su tutti i sistemi)."""
    return _font(list(names) + ["DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"], size)

GRAFICHE_IA = os.path.join(HERE, "grafiche_ia", "pubblicita")
OUT = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Pubblicita")
SS = 2                     # supersampling
W, H = 1536 * SS, 768 * SS


def S(v):
    return int(v * SS)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(im, top, bottom, y0=0, y1=None):
    d = ImageDraw.Draw(im)
    y1 = y1 or im.height
    for y in range(y0, y1):
        d.line([(0, y), (im.width, y)], fill=lerp(top, bottom, (y - y0) / max(1, y1 - y0)))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


# ------------------------------------------------------------------ elementi di scena

def olive_tree(d, x, y, s, rng, dead=False):
    trunk = (92, 74, 56)
    d.polygon([(x - S(10) * s, y), (x - S(4) * s, y - S(55) * s), (x + S(6) * s, y - S(60) * s), (x + S(14) * s, y)], fill=trunk)
    d.line([x, y - S(50) * s, x - S(30) * s, y - S(80) * s], fill=trunk, width=int(S(8) * s))
    d.line([x, y - S(50) * s, x + S(28) * s, y - S(85) * s], fill=trunk, width=int(S(8) * s))
    if dead:
        for dx in (-40, -20, 20, 45):
            d.line([x, y - S(70) * s, x + S(dx) * s, y - S(110) * s], fill=(130, 120, 105), width=int(S(4) * s))
        return
    for _ in range(14):
        cx = x + rng.uniform(-60, 60) * SS * s
        cy = y - rng.uniform(70, 125) * SS * s
        r = rng.uniform(18, 32) * SS * s
        col = (int(rng.uniform(95, 125)), int(rng.uniform(115, 140)), int(rng.uniform(70, 90)))
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=col)


def pajara(d, x, y, s):
    stone = (176, 166, 146)
    for i, (w, h) in enumerate(((90, 40), (70, 30), (48, 24))):
        top = y - S(sum(hh for _, hh in ((90, 40), (70, 30), (48, 24))[:i + 1])) * s
        d.polygon([(x - S(w) * s, top + S(h) * s), (x + S(w) * s, top + S(h) * s),
                   (x + S(w - 8) * s, top), (x - S(w - 8) * s, top)], fill=shade(stone, 1 - i * 0.06), outline=(140, 130, 112))
    d.rectangle([x - S(12) * s, y - S(38) * s, x + S(12) * s, y], fill=(70, 60, 50))


def dry_wall(d, y, color=(170, 160, 140)):
    rng = random.Random(5)
    x = 0
    while x < W:
        w = rng.randint(S(20), S(46))
        d.rounded_rectangle([x, y, x + w, y + S(22)], radius=S(6), fill=shade(color, rng.uniform(0.85, 1.1)), outline=(120, 110, 95))
        x += w + S(2)


def baroque_facade(d, x, y, w, h, col):
    """Facciata barocca stilizzata: colonne, timpano, rosone, nicchie."""
    dark = shade(col, 0.78)
    light = shade(col, 1.1)
    d.rectangle([x, y, x + w, y + h], fill=col)
    for i in range(5):
        cx = x + w * (0.08 + 0.21 * i)
        d.rectangle([cx - S(10), y + h * 0.25, cx + S(10), y + h], fill=light, outline=dark)
        d.rectangle([cx - S(16), y + h * 0.22, cx + S(16), y + h * 0.26], fill=dark)
    d.polygon([(x - S(10), y), (x + w / 2, y - h * 0.32), (x + w + S(10), y)], fill=light, outline=dark)
    d.ellipse([x + w / 2 - S(46), y + h * 0.08, x + w / 2 + S(46), y + h * 0.08 + S(92)], fill=dark)
    for k in range(12):
        a = k * math.pi / 6
        d.line([x + w / 2, y + h * 0.08 + S(46), x + w / 2 + math.cos(a) * S(40), y + h * 0.08 + S(46) + math.sin(a) * S(40)], fill=light, width=S(3))
    d.rounded_rectangle([x + w / 2 - S(40), y + h * 0.55, x + w / 2 + S(40), y + h], radius=S(40), fill=shade(col, 0.45))
    for side in (0.28, 0.72):
        d.rounded_rectangle([x + w * side - S(22), y + h * 0.35, x + w * side + S(22), y + h * 0.6], radius=S(22), fill=dark)


def sun(d, cx, cy, r, col=(255, 214, 120)):
    for k in range(6, 0, -1):
        rr = r * (1 + k * 0.25)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=lerp(col, (255, 170, 90), k / 7))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def scene(im, kind):
    d = ImageDraw.Draw(im)
    rng = random.Random(hash(kind) & 0xffff)
    if kind == "tramonto":
        gradient(im, (255, 150, 90), (255, 220, 160), 0, int(H * 0.62))
        sun(d, W * 0.7, H * 0.52, S(80))
        gradient(im, (40, 110, 150), (20, 70, 110), int(H * 0.62), H)
        for i in range(30):
            y = H * 0.64 + i * S(10)
            d.line([W * 0.55 + rng.uniform(-200, 200) * SS, y, W * 0.85 + rng.uniform(-200, 200) * SS, y], fill=(255, 200, 140), width=S(2))
    elif kind == "mare":
        gradient(im, (120, 190, 235), (200, 235, 250), 0, int(H * 0.55))
        gradient(im, (20, 140, 170), (10, 80, 120), int(H * 0.55), int(H * 0.8))
        gradient(im, (240, 225, 190), (225, 205, 165), int(H * 0.8), H)
        sun(d, W * 0.85, H * 0.18, S(55), (255, 245, 200))
        for i in range(25):
            x = rng.uniform(0, W)
            y = rng.uniform(H * 0.57, H * 0.78)
            d.arc([x, y, x + S(60), y + S(14)], 200, 340, fill=(200, 240, 250), width=S(2))
    elif kind == "campagna":
        gradient(im, (130, 195, 240), (215, 236, 250), 0, int(H * 0.6))
        sun(d, W * 0.82, H * 0.17, S(50), (255, 244, 200))
        gradient(im, (165, 85, 52), (130, 64, 40), int(H * 0.6), H)       # terra rossa
        for i in range(9):
            olive_tree(d, W * 0.4 + i * S(130) + rng.uniform(-30, 30) * SS, H * 0.66 + (i % 2) * S(12), 0.75, rng, dead=(i % 4 == 3))
        pajara(d, W * 0.93, H * 0.72, 0.8)
        dry_wall(d, int(H * 0.86))
    elif kind == "barocco":
        gradient(im, (110, 175, 230), (225, 238, 250), 0, H)
        baroque_facade(d, W * 0.42, H * 0.28, W * 0.5, H * 0.72, (226, 190, 128))
        d.rectangle([0, H * 0.94, W, H], fill=(206, 190, 160))
    elif kind == "notte":
        gradient(im, (10, 10, 40), (60, 25, 70), 0, H)
        for _ in range(160):
            x, y = rng.uniform(0, W), rng.uniform(0, H * 0.6)
            r = rng.uniform(0.6, 2.2) * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230))
        d.ellipse([W * 0.85 - S(40), H * 0.12, W * 0.85 + S(40), H * 0.12 + S(80)], fill=(250, 245, 220))
        glow = Image.new("RGB", im.size, (0, 0, 0))
        ImageDraw.Draw(glow).ellipse([W * 0.45, H * 0.6, W * 1.05, H * 1.4], fill=(255, 120, 40))
        im.paste(Image.blend(im, glow.filter(ImageFilter.GaussianBlur(S(80))), 0.45))
        d = ImageDraw.Draw(im)
        for i in range(14):   # folla che balla
            x = W * 0.42 + i * S(75)
            y = H * 0.98
            h = rng.uniform(150, 210) * SS
            col = (25, 15, 30)
            d.ellipse([x - S(18), y - h - S(36), x + S(18), y - h], fill=col)
            d.polygon([(x - S(30), y), (x - S(22), y - h), (x + S(22), y - h), (x + S(30), y)], fill=col)
            d.line([x - S(20), y - h + S(20), x - S(55), y - h - S(40) * (i % 2)], fill=col, width=S(12))
            d.line([x + S(20), y - h + S(20), x + S(55), y - h - S(40) * ((i + 1) % 2)], fill=col, width=S(12))
    elif kind == "stadio":
        gradient(im, (40, 60, 110), (90, 120, 170), 0, int(H * 0.45))
        for i in range(12):
            d.rectangle([i * W / 12, H * 0.45, (i + 1) * W / 12, H], fill=(200, 16, 46) if i % 2 == 0 else (255, 212, 0))
        for i in range(4):
            x = W * (0.15 + 0.25 * i)
            d.line([x, H * 0.05, x, H * 0.4], fill=(220, 220, 220), width=S(8))
            d.rectangle([x - S(40), H * 0.03, x + S(40), H * 0.08], fill=(255, 255, 230))
    else:  # studio
        gradient(im, (60, 60, 70), (25, 25, 30), 0, H)
        light = Image.new("RGB", im.size, (0, 0, 0))
        ImageDraw.Draw(light).ellipse([W * 0.45, H * 0.05, W * 1.05, H * 1.0], fill=(255, 240, 210))
        im.paste(Image.blend(im, light.filter(ImageFilter.GaussianBlur(S(120))), 0.35))


# ------------------------------------------------------------------ prodotti

def product(im, kind, accent, label_text):
    d = ImageDraw.Draw(im)
    cx, base = W * 0.72, H * 0.9
    white = (250, 250, 245)
    if kind == "caffe":
        # pacco di caffè con etichetta + tazzina fumante
        d.polygon([(cx - S(150), base), (cx - S(140), base - S(420)), (cx + S(40), base - S(420)), (cx + S(50), base)], fill=accent)
        d.polygon([(cx - S(140), base - S(420)), (cx - S(120), base - S(460)), (cx + S(20), base - S(460)), (cx + S(40), base - S(420))], fill=shade(accent, 0.7))
        d.rounded_rectangle([cx - S(125), base - S(330), cx + S(25), base - S(150)], radius=S(14), fill=(245, 228, 190))
        size = S(30)
        while size > S(12) and d.textlength(label_text[:12], font=font(["DejaVuSerif-Bold.ttf"], size)) > S(135):
            size -= S(1)
        d.text((cx - S(118), base - S(300)), label_text[:12], font=font(["DejaVuSerif-Bold.ttf"], size), fill=accent)
        d.text((cx - S(115), base - S(250)), "miscela", font=font(["DejaVuSerif-Italic.ttf"], S(24)), fill=accent)
        for i in range(8):
            d.ellipse([cx - S(110) + i * S(16), base - S(200), cx - S(96) + i * S(16), base - S(180)], fill=(100, 55, 25))
        tx = cx + S(170)
        d.ellipse([tx - S(120), base - S(30), tx + S(120), base + S(10)], fill=white)
        d.chord([tx - S(85), base - S(190), tx + S(85), base - S(10)], 0, 180, fill=white)
        d.ellipse([tx - S(85), base - S(130), tx + S(85), base - S(90)], fill=(90, 45, 20))
        d.arc([tx + S(55), base - S(120), tx + S(115), base - S(60)], -90, 90, fill=white, width=S(14))
        for k in range(3):
            x = tx - S(40) + k * S(40)
            d.arc([x - S(15), base - S(300), x + S(15), base - S(150)], 260 if k % 2 else 80, 100 if k % 2 else 280, fill=(255, 255, 255), width=S(6))
    elif kind in ("birra", "birra2", "olio"):
        glass = kind != "olio"
        body = (120, 70, 20) if kind == "birra" else (40, 110, 40) if kind == "birra2" else (95, 120, 30)
        x = cx - S(60)
        d.rounded_rectangle([x - S(70), base - S(380), x + S(70), base], radius=S(30), fill=body)
        d.polygon([(x - S(70), base - S(360)), (x - S(25), base - S(480)), (x + S(25), base - S(480)), (x + S(70), base - S(360))], fill=body)
        d.rectangle([x - S(25), base - S(560), x + S(25), base - S(470)], fill=body)
        d.rectangle([x - S(28), base - S(580), x + S(28), base - S(550)], fill=(220, 190, 60))
        d.rounded_rectangle([x - S(62), base - S(280), x + S(62), base - S(110)], radius=S(10), fill=(250, 240, 215))
        lab = label_text[:9]
        size = S(26)
        while size > S(12) and d.textlength(lab, font=font(["DejaVuSans-Bold.ttf"], size)) > S(110):
            size -= S(1)
        d.text((x - d.textlength(lab, font=font(["DejaVuSans-Bold.ttf"], size)) / 2, base - S(240)), lab, font=font(["DejaVuSans-Bold.ttf"], size), fill=accent)
        d.line([x - S(45), base - S(360), x - S(45), base - S(60)], fill=shade(body, 1.6), width=S(8))   # riflesso
        if glass:
            gx = cx + S(170)
            d.polygon([(gx - S(90), base - S(330)), (gx + S(90), base - S(330)), (gx + S(65), base), (gx - S(65), base)], fill=(240, 180, 40))
            d.ellipse([gx - S(95), base - S(380), gx + S(95), base - S(300)], fill=(255, 252, 240))
            for i in range(20):
                bx = gx + random.uniform(-50, 50) * SS
                by = base - random.uniform(30, 290) * SS
                d.ellipse([bx - S(4), by - S(4), bx + S(4), by + S(4)], fill=(255, 225, 120))
        else:
            # ramoscello d'ulivo
            bx, by = cx + S(160), base - S(200)
            d.line([bx - S(120), by + S(120), bx + S(120), by - S(140)], fill=(90, 70, 40), width=S(8))
            for i in range(7):
                t = i / 6
                px, py = bx - S(100) + t * S(210), by + S(100) - t * S(230)
                for sgn in (-1, 1):
                    d.ellipse([px + sgn * S(18) - S(30), py - S(10), px + sgn * S(18) + S(30), py + S(10)], fill=(110, 140, 80))
                if i % 2 == 0:
                    d.ellipse([px - S(14), py + S(6), px + S(14), py + S(40)], fill=(60, 70, 30))
    elif kind == "giornale":
        x0, y0 = cx - S(260), base - S(560)
        d.polygon([(x0 + S(30), y0 + S(30)), (x0 + S(560), y0), (x0 + S(590), y0 + S(560)), (x0 + S(40), y0 + S(590))], fill=(30, 30, 30))
        d.rectangle([x0, y0, x0 + S(520), y0 + S(560)], fill=(245, 243, 235))
        d.text((x0 + S(20), y0 + S(15)), label_text[:22], font=font(["DejaVuSerif-Bold.ttf"], S(30)), fill=(20, 20, 20))
        d.line([x0 + S(20), y0 + S(60), x0 + S(500), y0 + S(60)], fill=(20, 20, 20), width=S(3))
        d.rectangle([x0 + S(20), y0 + S(80), x0 + S(500), y0 + S(130)], fill=(20, 20, 20))
        d.rectangle([x0 + S(20), y0 + S(150), x0 + S(250), y0 + S(320)], fill=(170, 160, 140))
        for row in range(14):
            for col in (0, 1):
                xx = x0 + S(270) + col * 0 if row < 9 else x0 + S(20) + col * S(250)
                if row < 9 and col == 1:
                    continue
                y = y0 + S(160) + row * S(26)
                d.line([xx, y, xx + S(230), y], fill=(120, 120, 120), width=S(6))
    elif kind == "tv":
        x0, y0 = cx - S(250), base - S(470)
        d.rounded_rectangle([x0, y0, x0 + S(500), y0 + S(360)], radius=S(30), fill=(40, 40, 45))
        d.rounded_rectangle([x0 + S(25), y0 + S(25), x0 + S(475), y0 + S(335)], radius=S(20), fill=(250, 180, 70))
        for i in range(4):   # ballerini di pizzica
            x = x0 + S(90) + i * S(110)
            y = y0 + S(320)
            d.ellipse([x - S(14), y - S(170), x + S(14), y - S(142)], fill=(60, 20, 30))
            d.polygon([(x - S(40), y), (x - S(14), y - S(140)), (x + S(14), y - S(140)), (x + S(40), y)], fill=(200, 30, 50) if i % 2 else (60, 20, 30))
        d.rectangle([x0 + S(220), y0 + S(360), x0 + S(280), y0 + S(420)], fill=(40, 40, 45))
        d.rectangle([x0 + S(140), y0 + S(420), x0 + S(360), y0 + S(440)], fill=(40, 40, 45))
    elif kind == "radio":
        x0, y0 = cx - S(250), base - S(330)
        d.rounded_rectangle([x0, y0, x0 + S(460), y0 + S(300)], radius=S(40), fill=(60, 40, 30))
        d.ellipse([x0 + S(40), y0 + S(50), x0 + S(240), y0 + S(250)], fill=(30, 25, 20))
        for r in range(20, 100, 18):
            d.ellipse([x0 + S(140) - S(r), y0 + S(150) - S(r), x0 + S(140) + S(r), y0 + S(150) + S(r)], outline=(90, 80, 70), width=S(3))
        d.rectangle([x0 + S(280), y0 + S(70), x0 + S(420), y0 + S(130)], fill=(230, 210, 150))
        d.ellipse([x0 + S(300), y0 + S(170), x0 + S(360), y0 + S(230)], fill=(200, 190, 170))
        d.line([x0 + S(380), y0, x0 + S(460), y0 - S(150)], fill=(180, 180, 180), width=S(6))
        for k in range(1, 4):
            d.arc([x0 + S(460) - S(60) * k, y0 - S(150) - S(60) * k, x0 + S(460) + S(60) * k, y0 - S(150) + S(60) * k], 290, 340, fill=white, width=S(8))
    elif kind == "banca":
        x0, y0 = cx - S(280), base - S(480)
        col = (235, 225, 205)
        d.polygon([(x0 - S(20), y0 + S(90)), (x0 + S(280), y0), (x0 + S(580), y0 + S(90))], fill=col, outline=(150, 140, 120))
        d.rectangle([x0, y0 + S(90), x0 + S(560), y0 + S(130)], fill=shade(col, 0.9))
        for i in range(6):
            x = x0 + S(40) + i * S(95)
            d.rectangle([x, y0 + S(130), x + S(40), y0 + S(430)], fill=col, outline=(160, 150, 130))
        d.rectangle([x0 - S(20), y0 + S(430), x0 + S(580), y0 + S(480)], fill=shade(col, 0.85))
    elif kind == "treno":
        x0, y0 = W * 0.42, base - S(260)
        d.rectangle([0, base - S(20), W, base - S(10)], fill=(80, 80, 85))
        for k in range(0, int(W), S(40)):
            d.rectangle([k, base - S(14), k + S(20), base], fill=(100, 80, 60))
        for car in range(2):
            x = x0 + car * S(470)
            d.rounded_rectangle([x, y0, x + S(450), y0 + S(220)], radius=S(26), fill=(30, 90, 160) if car == 0 else (230, 230, 225))
            d.rectangle([x, y0 + S(150), x + S(450), y0 + S(180)], fill=(220, 40, 40))
            for wnd in range(5):
                d.rounded_rectangle([x + S(30) + wnd * S(82), y0 + S(40), x + S(90) + wnd * S(82), y0 + S(110)], radius=S(8), fill=(190, 220, 240))
            for wx in (S(80), S(370)):
                d.ellipse([x + wx - S(30), y0 + S(200), x + wx + S(30), y0 + S(260)], fill=(30, 30, 30))
    elif kind == "tamburello":
        tx, ty, r = cx + S(60), H * 0.45, S(190)
        d.ellipse([tx - r - S(20), ty - r - S(20), tx + r + S(20), ty + r + S(20)], fill=(150, 90, 40))
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(245, 230, 200))
        for k in range(10):
            a = k * math.pi / 5
            jx, jy = tx + math.cos(a) * (r + S(10)), ty + math.sin(a) * (r + S(10))
            d.ellipse([jx - S(16), jy - S(16), jx + S(16), jy + S(16)], fill=(230, 210, 120), outline=(120, 100, 40))
        for k, colr in enumerate(((220, 30, 40), (30, 110, 200), (40, 160, 60), (240, 200, 0))):   # nastri colorati
            d.line([tx + r * 0.6, ty + r * 0.6, tx + r * 0.6 + S(60) + k * S(30), ty + r * 0.6 + S(220)], fill=colr, width=S(10))
        d.text((tx - S(95), ty - S(30)), "PIZZICA", font=font(["DejaVuSerif-BoldItalic.ttf"], S(44)), fill=(160, 40, 40))
    elif kind in ("auto", "ape"):
        x0, y0 = cx - S(260), base - S(250)
        col = (200, 20, 40) if kind == "auto" else (40, 110, 60)
        if kind == "auto":
            d.polygon([(x0, y0 + S(170)), (x0 + S(10), y0 + S(100)), (x0 + S(110), y0 + S(85)), (x0 + S(170), y0),
                       (x0 + S(400), y0), (x0 + S(460), y0 + S(85)), (x0 + S(540), y0 + S(100)), (x0 + S(540), y0 + S(170))], fill=col)
            d.polygon([(x0 + S(185), y0 + S(18)), (x0 + S(280), y0 + S(18)), (x0 + S(280), y0 + S(85)), (x0 + S(135), y0 + S(85))], fill=(190, 220, 240))
            d.polygon([(x0 + S(295), y0 + S(18)), (x0 + S(390), y0 + S(18)), (x0 + S(440), y0 + S(85)), (x0 + S(295), y0 + S(85))], fill=(190, 220, 240))
            wheels = (S(110), S(430))
        else:
            d.rounded_rectangle([x0, y0, x0 + S(200), y0 + S(170)], radius=S(40), fill=col)
            d.rounded_rectangle([x0 + S(30), y0 + S(20), x0 + S(170), y0 + S(80)], radius=S(16), fill=(190, 220, 240))
            d.rectangle([x0 + S(200), y0 + S(70), x0 + S(540), y0 + S(170)], fill=shade(col, 0.8))
            for i in range(4):   # cassette di olive
                d.rectangle([x0 + S(215) + i * S(80), y0 + S(10), x0 + S(285) + i * S(80), y0 + S(70)], fill=(170, 120, 70), outline=(110, 80, 40))
                for j in range(4):
                    d.ellipse([x0 + S(222) + i * S(80) + j * S(14), y0 + S(2), x0 + S(240) + i * S(80) + j * S(14), y0 + S(20)], fill=(50, 60, 30))
            wheels = (S(100), S(470))
        for wx in wheels:
            d.ellipse([x0 + wx - S(55), y0 + S(130), x0 + wx + S(55), y0 + S(240)], fill=(25, 25, 25))
            d.ellipse([x0 + wx - S(25), y0 + S(160), x0 + wx + S(25), y0 + S(210)], fill=(180, 180, 180))
    elif kind == "pasticciotto":
        px, py = cx + S(20), base - S(150)
        d.ellipse([px - S(300), py, px + S(300), py + S(110)], fill=(250, 250, 245), outline=(200, 200, 190), width=S(4))
        for k, dx in enumerate((-150, 0, 150)):
            x = px + S(dx)
            d.ellipse([x - S(95), py - S(40), x + S(95), py + S(70)], fill=(200, 130, 50))
            d.ellipse([x - S(80), py - S(95), x + S(80), py + S(35)], fill=(222, 160, 70))
            d.arc([x - S(50), py - S(85), x + S(10), py - S(30)], 200, 300, fill=(255, 225, 150), width=S(6))
        d.chord([px - S(40) - S(150), py - S(60), px + S(40) - S(150), py + S(10)], 180, 360, fill=(255, 230, 140))  # crema
    elif kind == "villa":
        x0, y0 = cx - S(250), base - S(330)
        d.rectangle([x0, y0 + S(80), x0 + S(520), y0 + S(300)], fill=(250, 250, 248))
        d.rectangle([x0 + S(260), y0, x0 + S(520), y0 + S(80)], fill=(245, 245, 240))
        for i in range(5):
            d.rectangle([x0 + S(30) + i * S(100), y0 + S(140), x0 + S(90) + i * S(100), y0 + S(260)], fill=(120, 190, 220))
        d.rectangle([x0 - S(80), y0 + S(300), x0 + S(600), y0 + S(330)], fill=(60, 170, 200))   # piscina
        for px in (x0 - S(60), x0 + S(600)):  # palme
            d.line([px, base, px + S(20), y0 - S(40)], fill=(120, 90, 50), width=S(16))
            for a in range(0, 360, 45):
                d.line([px + S(20), y0 - S(40), px + S(20) + math.cos(math.radians(a)) * S(110), y0 - S(40) + math.sin(math.radians(a)) * S(50)], fill=(40, 120, 50), width=S(14))
        d.rectangle([x0 + S(120), y0 - S(130), x0 + S(400), y0 - S(60)], fill=(255, 200, 0))
        d.text((x0 + S(140), y0 - S(120)), "IN VENDITA", font=font(["DejaVuSans-Bold.ttf"], S(40)), fill=(30, 30, 30))
    elif kind == "lupo":
        lx, ly = cx + S(40), H * 0.5
        col = (40, 40, 45)
        d.polygon([(lx - S(150), ly - S(60)), (lx - S(110), ly - S(250)), (lx - S(40), ly - S(110)), (lx + S(40), ly - S(110)),
                   (lx + S(110), ly - S(250)), (lx + S(150), ly - S(60)), (lx + S(120), ly + S(80)), (lx + S(30), ly + S(200)),
                   (lx - S(30), ly + S(200)), (lx - S(120), ly + S(80))], fill=col)
        for sx in (-1, 1):
            d.polygon([(lx + sx * S(70), ly - S(20)), (lx + sx * S(25), ly - S(5)), (lx + sx * S(65), ly + S(15))], fill=(255, 212, 0))
        d.polygon([(lx - S(30), ly + S(150)), (lx + S(30), ly + S(150)), (lx, ly + S(185))], fill=(15, 15, 15))


def poster(m, path):
    im = Image.new("RGB", (W, H))
    scene(im, m["scena"])
    accent = hex2rgb(m["colore"])
    product(im, m["prodotto"], accent[:3], m["titolo"].split()[-1])
    d = ImageDraw.Draw(im, "RGBA")
    # fascia del testo, semitrasparente, a sinistra
    panel = (*accent[:3], 225)
    d.polygon([(0, 0), (W * 0.47, 0), (W * 0.40, H), (0, H)], fill=panel)
    fg = hex2rgb(m["testo"])[:3]
    max_w = W * 0.36
    tx = S(60)

    def fit(text, names, start):
        size = start
        while size > S(18) and d.textlength(text, font=font(names, size)) > max_w:
            size -= S(2)
        return font(names, size)

    # titolo su più righe se lungo
    words, lines, cur = m["titolo"].split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font(["DejaVuSans-Bold.ttf"], S(86))) > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    y = S(70)
    for line in lines[:3]:
        f = fit(line, ["DejaVuSans-Bold.ttf"], S(86))
        d.text((tx + S(4), y + S(4)), line, font=f, fill=(0, 0, 0, 120))
        d.text((tx, y), line, font=f, fill=fg)
        y += S(100)
    d.line([tx, y + S(10), tx + S(200), y + S(10)], fill=fg, width=S(6))
    f2 = fit(m["slogan"], ["DejaVuSerif-BoldItalic.ttf", "DejaVuSerif-Bold.ttf"], S(54))
    d.text((tx, y + S(40)), m["slogan"], font=f2, fill=fg)
    f3 = fit(m["sotto"], ["DejaVuSans.ttf"], S(34))
    d.text((tx, H - S(90)), m["sotto"], font=f3, fill=(*fg, 230))
    # carta: grana leggera e vignettatura
    noise = Image.effect_noise((W // 4, H // 4), 18).resize((W, H)).convert("RGB")
    im = Image.blend(im, noise, 0.04)
    vign = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vign).ellipse([-W * 0.2, -H * 0.3, W * 1.2, H * 1.3], fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(S(120)))
    im = Image.composite(im, Image.new("RGB", (W, H), (0, 0, 0)), vign.point(lambda v: 170 + v * 85 // 255))
    im = im.resize((W // SS, H // SS), Image.LANCZOS)
    im.save(path, quality=88, optimize=True)


def main():
    spec = json.load(open(os.path.join(HERE, "pubblicita.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):          # via i vecchi manifesti
        if f.endswith((".png", ".jpg")):
            os.remove(os.path.join(OUT, f))
    random.seed(1)
    for m in spec["manifesti"]:
        a_mano = os.path.join(GRAFICHE_IA, m["id"] + ".jpg")   # fatto a mano con l'IA: vince sul disegno
        if os.path.exists(a_mano):
            shutil.copyfile(a_mano, os.path.join(OUT, m["id"] + ".jpg"))
        else:
            poster(m, os.path.join(OUT, m["id"] + ".jpg"))
    print(f"{len(spec['manifesti'])} cartelloni -> {OUT}")


if __name__ == "__main__":
    main()
