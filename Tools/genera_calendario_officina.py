"""Disegna il calendario appeso nell'officina (texture props/off_calendario.png, 170 x 256, stile PS2).

Calendario da ricambista di paese, inventato: sopra una veduta di mare con il faro, sotto DICEMBRE 2026 con i
giorni (domeniche e feste in rosso). Nessun marchio vero: il ricambista è "Ricambi Lu Pistone, Galatina".
Serve Pillow:  python3 Tools/genera_calendario_officina.py
"""
import calendar
import os

from PIL import Image, ImageDraw, ImageFont

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USCITA = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props", "off_calendario.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ANNO, MESE = 2026, 12
FESTE = {8, 25, 26}   # Immacolata, Natale, Santo Stefano
K = 3                 # si disegna 3 volte più grande e poi si rimpicciolisce: scritte nette
W, H = 170, 256


def f(px):
    return ImageFont.truetype(FONT, px * K)


def main():
    im = Image.new("RGB", (W * K, H * K), (244, 240, 228))
    d = ImageDraw.Draw(im)
    # testata del ricambista
    d.rectangle((0, 0, W * K, 22 * K), fill=(28, 58, 110))
    d.text((W * K // 2, 8 * K), "RICAMBI LU PISTONE", font=f(11), fill=(255, 212, 0), anchor="mm")
    d.text((W * K // 2, 17 * K), "Galatina · tel. 0836 ...", font=f(6), fill=(230, 230, 230), anchor="mm")
    # la veduta: cielo, mare, scogli e faro
    y0, y1 = 24 * K, 120 * K
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0)
        if t < 0.55:
            c = (int(90 + 120 * t), int(160 + 70 * t), int(230 - 20 * t))
        else:
            u = (t - 0.55) / 0.45
            c = (int(20 + 20 * u), int(110 - 30 * u), int(170 - 40 * u))
        d.line((4 * K, y, (W - 4) * K, y), fill=c)
    d.ellipse((118 * K, 34 * K, 138 * K, 54 * K), fill=(255, 236, 150))          # sole
    for i in range(6):                                                            # onde
        y = (82 + i * 6) * K
        d.line((10 * K + i * 7 * K, y, 40 * K + i * 7 * K, y), fill=(200, 230, 250), width=K)
    d.polygon([(4 * K, 120 * K), (4 * K, 96 * K), (30 * K, 90 * K), (60 * K, 104 * K), (70 * K, 120 * K)], fill=(150, 130, 100))
    d.rectangle((34 * K, 52 * K, 46 * K, 94 * K), fill=(250, 250, 245))         # faro
    for y in (60, 72, 84):
        d.rectangle((34 * K, y * K, 46 * K, (y + 5) * K), fill=(200, 40, 40))
    d.rectangle((32 * K, 46 * K, 48 * K, 52 * K), fill=(60, 60, 60))
    d.polygon([(32 * K, 46 * K), (48 * K, 46 * K), (40 * K, 40 * K)], fill=(200, 40, 40))
    d.rectangle((4 * K, 24 * K, (W - 4) * K, 120 * K), outline=(60, 60, 60), width=K)
    # il mese
    d.text((W * K // 2, 132 * K), f"DICEMBRE {ANNO}", font=f(13), fill=(28, 58, 110), anchor="mm")
    giorni = ["L", "M", "M", "G", "V", "S", "D"]
    cw = (W - 12) / 7
    for i, g in enumerate(giorni):
        d.text(((6 + cw * (i + 0.5)) * K, 146 * K), g, font=f(8), fill=(200, 40, 40) if i == 6 else (60, 60, 60), anchor="mm")
    for r, sett in enumerate(calendar.monthcalendar(ANNO, MESE)):
        for i, n in enumerate(sett):
            if n == 0:
                continue
            rosso = i == 6 or n in FESTE
            d.text(((6 + cw * (i + 0.5)) * K, (160 + r * 18) * K), str(n), font=f(10),
                   fill=(200, 40, 40) if rosso else (30, 30, 30), anchor="mm")
    d.rectangle((0, 0, W * K - 1, H * K - 1), outline=(170, 160, 140), width=2 * K)
    im = im.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(USCITA), exist_ok=True)
    im.save(USCITA)
    print("CALENDARIO", USCITA)


if __name__ == "__main__":
    main()
