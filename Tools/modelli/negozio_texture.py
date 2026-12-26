#!/usr/bin/env python3
"""
Le texture dei negozi in cui si entra (Tools/modelli/negozio.py): scaffali, pacchetti, riviste, cartelli, pavimenti.

    python3 Tools/modelli/negozio_texture.py            scrive Assets/Salento/Resources/Salento/Textures/props/negozio_*.png

Tutto inventato e disegnato qui: niente marche vere. I fogli sono da 256 px, a caselle; negozio.py importa le misure da questo file
(CASELLE e CARTELLI), quindi una casella nuova si aggiunge in un posto solo. Serve Pillow (sessioni cloud).
"""
import math
import os
import random

QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Textures", "props")
CARATTERI = os.path.join(QUI, "..", "caratteri")
CARTE = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Carte", "carte.png")
K = 4                       # si disegna quattro volte più grande e poi si riduce

# ---- le caselle dei fogli 4 x 4 (riga, colonna), nell'ordine in cui sono disegnate
SCATOLE = ["orecchiette", "sagne", "taralli", "frise", "caffe", "mustazzoli", "sale", "zucchero",
           "farina", "detersivo", "riso", "cracker", "patatine", "carta", "latte", "caramelle"]
TONDI = ["pelati", "ceci", "tonno", "olio", "birra", "gazzosa", "cola", "acqua",
         "negroamaro", "rosato", "amaro", "succo", "lampascioni", "ulive", "marmellata", "sapone"]

# ---- i cartelli: nome -> (x, y, larghezza, altezza) in un foglio da 256, origine in alto a sinistra
CARTELLI = {
    "credito": (0, 0, 128, 84), "servizi": (128, 0, 128, 84),
    "privato": (0, 84, 80, 30), "aperto": (80, 84, 64, 40), "fumare": (144, 84, 40, 40), "pane": (184, 84, 72, 40),
    "tabacchi": (0, 124, 256, 44), "salumeria": (0, 168, 256, 44),
    "calendario": (0, 212, 44, 44), "scontrino": (44, 212, 60, 44), "prezzi": (104, 212, 76, 44), "orologio": (180, 212, 44, 44), "tasti": (224, 212, 32, 44),
}
# ---- le insegne degli arredi, stesso formato (foglio negozio_insegne)
INSEGNE = {"kola": (0, 0, 256, 56), "gelati": (0, 56, 128, 176), "souvenir": (128, 56, 128, 28), "lotteria": (128, 84, 128, 108), "forata": (128, 192, 64, 64), "foto": (192, 192, 64, 48),
           "gelatino": (0, 232, 128, 24)}


def carattere(nome, misura):
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(CARATTERI, nome + ".ttf"), max(6, int(misura)))
    try:
        f.set_variation_by_axes([700])
    except (OSError, ValueError):
        pass
    return f


def scritta(d, testo, cx, cy, larga, alta, colore, nome="Oswald", contorno=None, spesso=0):
    """La scritta più grande che ci sta, centrata."""
    m = alta
    while m > 5:
        f = carattere(nome, m)
        b = d.multiline_textbbox((0, 0), testo, font=f, align="center", spacing=m * 0.08, stroke_width=spesso)
        if b[2] - b[0] <= larga and b[3] - b[1] <= alta:
            break
        m *= 0.94
    d.multiline_text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), testo, font=f, fill=colore, align="center", spacing=m * 0.08,
                     stroke_width=spesso, stroke_fill=contorno)


def foglio(lato_x, lato_y, fondo):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (lato_x * K, lato_y * K), fondo)
    return im, ImageDraw.Draw(im)


def salva(im, nome, colori=0):
    from PIL import Image
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    os.makedirs(USCITA, exist_ok=True)
    im.save(os.path.join(USCITA, nome + ".png"), optimize=True)
    print(nome, im.size, os.path.getsize(os.path.join(USCITA, nome + ".png")))


def sfuma(d, x, y, w, h, su, giu):
    for i in range(int(h)):
        t = i / max(1, h - 1)
        d.line((x, y + i, x + w - 1, y + i), fill=tuple(int(a + (b - a) * t) for a, b in zip(su, giu)))


# ------------------------------------------------------------------ prodotti

def scatole():
    im, d = foglio(256, 256, (240, 236, 226))
    L = 64 * K
    r = random.Random(4)

    def sacchetto(x, y, colore, bordo, pieno, forma):
        """Un sacchetto con la finestra da cui si vede la pasta."""
        d.rectangle((x, y, x + L, y + L), fill=colore)
        d.rectangle((x, y, x + L, y + L * 0.1), fill=bordo)
        d.rounded_rectangle((x + L * 0.14, y + L * 0.52, x + L * 0.86, y + L * 0.94), L * 0.08, fill=pieno)
        for _ in range(46):
            a, b = x + L * r.uniform(0.18, 0.82), y + L * r.uniform(0.56, 0.90)
            v = r.uniform(0.82, 1.1)
            chiaro = tuple(min(255, int(c * v)) for c in forma)
            if forma[2] < 120:
                d.arc((a - 9, b - 6, a + 9, b + 6), 0, 330, fill=chiaro, width=5)
            else:
                d.ellipse((a - 8, b - 5, a + 8, b + 5), fill=chiaro, outline=tuple(int(c * 0.8) for c in chiaro))

    for i, nome in enumerate(SCATOLE):
        x, y = (i % 4) * L, (i // 4) * L
        cx = x + L / 2
        if nome == "orecchiette":
            sacchetto(x, y, (24, 74, 148), (240, 200, 60), (214, 190, 140), (236, 214, 164))
            scritta(d, "ORECCHIETTE", cx, y + L * 0.22, L * 0.86, L * 0.16, "white")
            scritta(d, "Masseria", cx, y + L * 0.41, L * 0.6, L * 0.14, (240, 200, 60), "Lobster-Regular")
        elif nome == "sagne":
            sacchetto(x, y, (30, 110, 62), (240, 240, 230), (214, 190, 140), (232, 208, 156))
            scritta(d, "SAGNE\nNCANNULATE", cx, y + L * 0.3, L * 0.86, L * 0.32, "white")
        elif nome == "taralli":
            sacchetto(x, y, (232, 190, 70), (176, 60, 30), (214, 160, 90), (222, 170, 88))
            scritta(d, "TARALLI", cx, y + L * 0.3, L * 0.84, L * 0.26, (130, 36, 20), "TitanOne-Regular")
        elif nome == "frise":
            sacchetto(x, y, (206, 176, 128), (120, 80, 44), (190, 140, 86), (200, 146, 80))
            scritta(d, "FRISE\nd'orzo", cx, y + L * 0.31, L * 0.8, L * 0.34, (84, 50, 24), "AlfaSlabOne")
        elif nome == "caffe":
            sfuma(d, x, y, L, L, (170, 26, 24), (108, 12, 14))
            d.ellipse((cx - L * .3, y + L * .1, cx + L * .3, y + L * .7), fill=(238, 200, 96))
            scritta(d, "Quinta", cx, y + L * 0.4, L * 0.5, L * 0.22, (120, 16, 14), "Lobster-Regular")
            scritta(d, "CAFFÈ", cx, y + L * 0.84, L * 0.7, L * 0.16, (238, 200, 96))
        elif nome == "mustazzoli":
            d.rectangle((x, y, x + L, y + L), fill=(92, 50, 28))
            for a in range(3):
                for b in range(2):
                    px, py = x + L * (0.2 + 0.3 * a), y + L * (0.62 + 0.2 * b)
                    d.polygon([(px, py - 24), (px + 34, py), (px, py + 24), (px - 34, py)], fill=(56, 28, 16), outline=(140, 90, 56))
            scritta(d, "MUSTAZZOLI", cx, y + L * 0.26, L * 0.88, L * 0.22, (240, 220, 180), "Lobster-Regular")
        elif nome == "sale":
            sfuma(d, x, y, L, L, (246, 246, 246), (210, 226, 240))
            d.rectangle((x, y + L * .62, x + L, y + L), fill=(30, 104, 176))
            scritta(d, "SALE\nGROSSO", cx, y + L * 0.31, L * 0.8, L * 0.42, (24, 70, 130))
            scritta(d, "1 kg", cx, y + L * 0.8, L * 0.4, L * 0.16, "white")
        elif nome == "zucchero":
            d.rectangle((x, y, x + L, y + L), fill=(250, 250, 250))
            d.polygon([(x, y), (x + L, y), (x + L, y + L * .3), (x, y + L * .5)], fill=(220, 60, 100))
            scritta(d, "ZUCCHERO", cx, y + L * 0.68, L * 0.86, L * 0.24, (190, 30, 76), "Fredoka-SemiBold")
        elif nome == "farina":
            d.rectangle((x, y, x + L, y + L), fill=(244, 234, 206))
            d.rectangle((x, y + L * .14, x + L, y + L * .46), fill=(176, 40, 34))
            scritta(d, "FARINA", cx, y + L * 0.3, L * 0.8, L * 0.22, "white")
            scritta(d, "00", cx, y + L * 0.7, L * 0.5, L * 0.34, (176, 40, 34), "AlfaSlabOne")
        elif nome == "detersivo":
            sfuma(d, x, y, L, L, (255, 150, 30), (240, 90, 20))
            for a in range(14):
                ang = a * math.tau / 14
                g = min(L * .5 / max(1e-6, abs(math.cos(ang))), L * (.58 if math.sin(ang) > 0 else .42) / max(1e-6, abs(math.sin(ang)))) - 8
                d.line((cx, y + L * .42, cx + math.cos(ang) * g, y + L * .42 + math.sin(ang) * g), fill=(255, 190, 70), width=14)
            d.rounded_rectangle((x + L * .06, y + L * .26, x + L * .94, y + L * .6), 20, fill=(20, 60, 160))
            scritta(d, "SCIACQUETTA", cx, y + L * 0.43, L * 0.8, L * 0.22, "white", "TitanOne-Regular")
            scritta(d, "lava e te ne scordi", cx, y + L * 0.8, L * 0.84, L * 0.14, "white", "Fredoka-SemiBold")
        elif nome == "riso":
            d.rectangle((x, y, x + L, y + L), fill=(18, 96, 88))
            d.ellipse((cx - L * .34, y + L * .42, cx + L * .34, y + L * .92), fill=(240, 240, 228))
            scritta(d, "RISO", cx, y + L * 0.22, L * 0.7, L * 0.26, (250, 240, 200), "ArchivoBlack")
        elif nome == "cracker":
            d.rectangle((x, y, x + L, y + L), fill=(246, 206, 60))
            for a in range(3):
                q = x + L * (.1 + .28 * a)
                d.rectangle((q, y + L * .54, q + L * .24, y + L * .86), fill=(226, 170, 90), outline=(180, 120, 50), width=4)
                for u in range(3):
                    for v in range(3):
                        d.ellipse((q + 12 + u * 16, y + L * .59 + v * 20, q + 18 + u * 16, y + L * .59 + v * 20 + 6), fill=(180, 120, 50))
            scritta(d, "SCIOCCHINI", cx, y + L * 0.28, L * 0.88, L * 0.22, (190, 30, 30), "TitanOne-Regular")
        elif nome == "patatine":
            sfuma(d, x, y, L, L, (226, 40, 40), (160, 14, 20))
            for a, b, g in ((.3, .74, 12), (.62, .7, -14), (.46, .84, 4)):
                d.ellipse((x + L * (a - .2), y + L * (b - .1), x + L * (a + .2), y + L * (b + .1)), fill=(248, 210, 90), outline=(220, 160, 50), width=5)
            scritta(d, "CRI CRÀ", cx, y + L * 0.32, L * 0.84, L * 0.3, (255, 226, 60), "TitanOne-Regular")
        elif nome == "carta":
            sfuma(d, x, y, L, L, (200, 226, 246), (240, 248, 255))
            for a in range(2):
                d.ellipse((x + L * (.1 + .42 * a), y + L * .5, x + L * (.48 + .42 * a), y + L * .92), fill="white", outline=(170, 196, 220), width=6)
                d.ellipse((x + L * (.23 + .42 * a), y + L * .64, x + L * (.35 + .42 * a), y + L * .78), fill=(170, 150, 120))
            scritta(d, "Nuvola", cx, y + L * 0.26, L * 0.76, L * 0.3, (40, 110, 180), "Pacifico-Regular")
        elif nome == "latte":
            d.rectangle((x, y, x + L, y + L), fill=(250, 252, 255))
            d.rectangle((x, y + L * .66, x + L, y + L), fill=(70, 160, 80))
            d.rectangle((x, y, x + L, y + L * .14), fill=(30, 100, 190))
            scritta(d, "LATTE", cx, y + L * 0.4, L * 0.84, L * 0.3, (30, 100, 190), "Fredoka-SemiBold")
            scritta(d, "intero", cx, y + L * 0.83, L * 0.6, L * 0.18, "white", "Pacifico-Regular")
        else:
            for a in range(8):
                d.rectangle((x + a * L / 8, y, x + (a + 1) * L / 8, y + L), fill=(250, 240, 240) if a % 2 else (232, 90, 130))
            d.ellipse((x + L * .1, y + L * .24, x + L * .9, y + L * .78), fill="white")
            scritta(d, "ANICINI", cx, y + L * 0.5, L * 0.7, L * 0.22, (190, 30, 80), "Fredoka-SemiBold")
        d.rectangle((x, y, x + L - 1, y + L - 1), outline=(60, 50, 44), width=3)
    salva(im, "negozio_scatole")


def tondi():
    """Lattine, barattoli e bottiglie, srotolati: la fascia della casella gira tutta attorno."""
    im, d = foglio(256, 256, (200, 200, 200))
    L = 64 * K
    dati = {  # vetro o latta, etichetta (da, a), colore, scritta, colore della scritta, carattere
        "pelati": ((200, 40, 34), (.0, 1), (206, 40, 34), "PELATI", (255, 240, 210), "AlfaSlabOne"),
        "ceci": ((214, 180, 96), (.0, 1), (216, 184, 100), "CECI", (90, 50, 16), "AlfaSlabOne"),
        "tonno": ((30, 90, 170), (.0, 1), (32, 96, 176), "TONNO", "white", "ArchivoBlack"),
        "olio": ((210, 190, 60), (.0, 1), (86, 116, 42), "OLIO", (250, 236, 160), "Cinzel"),
        "birra": ((70, 38, 14), (.36, .8), (236, 220, 180), "RUFFO", (160, 24, 20), "Rye"),
        "gazzosa": ((206, 226, 226), (.36, .8), (30, 130, 190), "GAZZOSA", "white", "Yesteryear"),
        "cola": ((40, 18, 12), (.34, .84), (190, 20, 26), "KÒLA", "white", "Lobster-Regular"),
        "acqua": ((180, 216, 236), (.36, .74), (240, 248, 255), "Fonte Chiara", (20, 80, 160), "Playball-Regular"),
        "negroamaro": ((26, 30, 22), (.36, .86), (240, 232, 214), "Negroamaro", (70, 10, 20), "PlayfairDisplay-Bold"),
        "rosato": ((226, 110, 100), (.38, .84), (250, 244, 234), "Rosato", (170, 50, 60), "GreatVibes"),
        "amaro": ((44, 22, 10), (.3, .86), (196, 160, 70), "AMARO", (50, 20, 8), "Metamorphous"),
        "succo": ((236, 140, 30), (.0, 1), (240, 150, 36), "PERCOCA", (130, 30, 20), "TitanOne-Regular"),
        "lampascioni": ((150, 90, 100), (.3, .8), (244, 236, 214), "Lampascioni", (110, 40, 60), "OleoScript-Bold"),
        "ulive": ((84, 96, 40), (.3, .8), (244, 236, 214), "Ulive", (60, 76, 20), "OleoScript-Bold"),
        "marmellata": ((110, 40, 50), (.3, .8), (250, 246, 236), "Fichi", (96, 30, 60), "KaushanScript"),
        "sapone": ((60, 170, 110), (.24, .84), (250, 250, 240), "LIMPIO", (20, 110, 60), "Fredoka-SemiBold"),
    }
    for i, nome in enumerate(TONDI):
        x, y = (i % 4) * L, (i // 4) * L
        base, (a, b), fascia, testo, tinta, car = dati[nome]
        d.rectangle((x, y, x + L, y + L), fill=base)
        chiara = tuple(min(255, c + 34) for c in base)
        for q in (.12, .62):                                    # un riflesso ogni mezzo giro
            d.rectangle((x + L * q, y, x + L * (q + .05), y + L), fill=chiara)
        d.rectangle((x, y + L * a, x + L, y + L * b), fill=fascia)
        d.line((x, y + L * a + 4, x + L, y + L * a + 4), fill=tinta, width=4)
        d.line((x, y + L * b - 6, x + L, y + L * b - 6), fill=tinta, width=4)
        for q in (.25, .75):                                    # la scritta due volte: davanti ce n'è sempre una
            scritta(d, testo, x + L * q, y + L * (a + b) / 2, L * .42, L * .24, tinta, car)
    salva(im, "negozio_tondi")


def sigarette():
    """La parete dei pacchetti: marche inventate coi nomi dei venti e del posto, e l'avviso nero sotto."""
    im, d = foglio(256, 256, (46, 40, 38))
    marche = [("SCIROCCO", (196, 60, 40), "white"), ("TRAMONTANA", (30, 70, 140), "white"), ("CONTRORA", (232, 200, 110), (90, 40, 20)), ("LU FARU", (244, 244, 240), (180, 30, 30)),
              ("GRECALE", (30, 110, 96), "white"), ("BAROCCO", (120, 20, 40), (230, 200, 120)), ("MAESTRALE", (90, 160, 210), "white"), ("NZALORA", (246, 230, 236), (170, 30, 90)),
              ("LIBECCIO", (20, 20, 24), (220, 180, 80)), ("AJERA", (210, 180, 120), (70, 40, 20)), ("SECCHE", (240, 240, 240), (20, 90, 60)), ("JANCA", (250, 250, 250), (60, 60, 70))]
    r = random.Random(9)
    righe, colonne = 5, 10
    H, W = 256 * K / righe, 256 * K / colonne
    for g in range(righe):
        y = g * H
        d.rectangle((0, y + H - 14, 256 * K, y + H), fill=(150, 150, 154))           # il ripiano
        fila = [r.randrange(len(marche)) for _ in range(colonne)]
        for c in range(1, colonne):                                                   # le stesse stanno vicine
            if r.random() < 0.45:
                fila[c] = fila[c - 1]
        for c in range(colonne):
            if r.random() < 0.05:
                continue                                                              # finite
            nome, col, tinta = marche[fila[c]]
            x = c * W + 5
            d.rectangle((x, y + 14, x + W - 10, y + H - 16), fill=col)
            d.rectangle((x, y + 14, x + W - 10, y + 30), fill=tuple(int(v * .7) for v in col))
            scritta(d, nome, x + (W - 10) / 2, y + H * .36, W - 18, H * .2, tinta)
            d.ellipse((x + W * .28, y + H * .46, x + W * .62, y + H * .62), outline=tinta, width=5)
            d.rectangle((x, y + H * .66, x + W - 10, y + H - 16), fill=(236, 236, 232), outline=(10, 10, 10), width=5)
            scritta(d, "NUOCE\nA TIE", x + (W - 10) / 2, y + H * .78, W - 24, H * .16, (10, 10, 10))
    salva(im, "negozio_sigarette")


def gratta():
    """I biglietti da grattare, a file, e sotto le caramelle."""
    im, d = foglio(256, 256, (30, 30, 36))
    carte = [("GRATTA\nE SPERA", (240, 190, 30), (180, 20, 30)), ("SETTE E\nMENZU", (30, 110, 60), (250, 230, 120)), ("MEGA\nNIENTE", (140, 40, 150), "white"), ("TURISTA\nA CASA", (40, 140, 210), "white"),
             ("QUASI\nRICCO", (20, 20, 24), (240, 200, 80)), ("VACCHE\nGRASSE", (240, 240, 240), (200, 40, 40)), ("OTTO\nSCUTI", (210, 70, 30), (255, 240, 180)), ("CRAI\nPAGU", (240, 130, 170), (110, 10, 60))]
    r = random.Random(3)
    W, H = 32 * K, 48 * K
    for g in range(3):
        for c in range(8):
            t, col, tinta = carte[(c + g * 3) % 8]
            x, y = c * W, g * H
            sfuma(d, x + 5, y + 6, W - 10, H - 12, tuple(min(255, v + 26) for v in col), tuple(int(v * .82) for v in col))
            scritta(d, t, x + W / 2, y + H * .33, W - 22, H * .4, tinta, "TitanOne-Regular")
            for q in range(3):
                d.ellipse((x + W * (.14 + .26 * q), y + H * .64, x + W * (.34 + .26 * q), y + H * .78), fill=(196, 196, 200), outline=tinta, width=4)
            scritta(d, f"€{(1, 2, 5, 3)[(c + g) % 4]}", x + W / 2, y + H * .87, W * .5, H * .1, tinta)
    y0 = 3 * H
    for i in range(16):                                         # vaschette di caramelle, gomme, liquirizie
        x = i * 16 * K
        col = [(230, 60, 60), (70, 170, 80), (250, 200, 50), (60, 120, 210), (240, 130, 40), (180, 70, 170), (40, 30, 30), (240, 240, 240)][i % 8]
        for f in range(2):
            y = y0 + 14 + f * 56 * K / 1.9
            d.rectangle((x + 3, y, x + 16 * K - 3, y + 26 * K), fill=tuple(int(v * .5) for v in col))
            for _ in range(26):
                a, b = x + 8 + r.random() * (16 * K - 20), y + 8 + r.random() * (24 * K - 10)
                v = r.uniform(.8, 1.15)
                d.ellipse((a - 5, b - 4, a + 6, b + 5), fill=tuple(min(255, int(q * v)) for q in col))
    salva(im, "negozio_gratta")


def riviste():
    im, d = foglio(256, 256, (240, 240, 236))
    titoli = [("CONTRORA", (190, 30, 30), "Come dormire\nmeglio alle due"), ("ENIGMI", (20, 90, 160), "Le soluzioni\ndel numero 12"), ("MOTORI &\nCICORIE", (30, 30, 34), "Prova: l'Apetta\nin quinta"), ("SAGRE", (230, 120, 20), "Tutto agosto\ngiorno per giorno"),
              ("UNCINETTO", (220, 90, 140), "Il centrino\nda 4 metri"), ("BARCHE", (20, 120, 180), "Comprarla usata\n(e pentirsi)"), ("NOZZE IN\nMASSERIA", (240, 236, 226), "400 invitati:\nsono pochi?"), ("TRATTORI", (40, 120, 50), "Calendario\nin regalo"),
              ("CUCINA\n& NONNA", (196, 50, 40), "La parmigiana\nsenza fretta"), ("OROSCOPO", (90, 50, 150), "Vergine:\nmangia"), ("PESCA A\nRIVA", (30, 140, 140), "Stava così\n(foto finta)"), ("CORNER", (30, 110, 40), "Era rigore"),
              ("LU GIURNALE", (244, 244, 240), "Buca sulla statale\ncompie dieci anni"), ("SALENTO\nVIP", (230, 40, 110), "Chi c'era\nal lido"), ("FUMETTI", (250, 210, 40), "Il ritorno di\nPapa Galeazzo"), ("CASA &\nTUFO", (214, 196, 150), "Umidità:\nconviverci")]
    r = random.Random(6)
    L = 64 * K
    for i, (t, col, sotto) in enumerate(titoli):
        x, y = (i % 4) * L, (i // 4) * L
        chiaro = sum(col) > 560
        sfuma(d, x, y, L, L, col, tuple(int(v * .72) for v in col))
        if t == "LU GIURNALE":
            for g in range(9):
                d.line((x + 12, y + L * .56 + g * 12, x + L * .46, y + L * .56 + g * 12), fill=(130, 130, 130), width=3)
            d.rectangle((x + L * .52, y + L * .54, x + L * .94, y + L * .94), fill=(150, 150, 150))
            d.ellipse((x + L * .6, y + L * .7, x + L * .88, y + L * .84), fill=(70, 70, 70))
        else:                                                   # una figura qualsiasi: cielo, terra e qualcuno in mezzo
            a, b = tuple(min(255, int(v * .5 + 120)) for v in col), (236, 210, 170)
            sfuma(d, x + 14, y + L * .36, L - 28, L * .58, a, b)
            px = x + L * r.uniform(.6, .74)
            d.ellipse((px - 26, y + L * .46, px + 26, y + L * .66), fill=(222, 178, 140))
            d.rounded_rectangle((px - 48, y + L * .66, px + 48, y + L * .94), 20, fill=tuple(r.randrange(40, 230) for _ in range(3)))
        scritta(d, t, x + L / 2, y + L * .19, L * .9, L * .27, (30, 30, 30) if chiaro else "white", "Antonio-Bold")
        if t == "LU GIURNALE":
            scritta(d, sotto, x + L * .5, y + L * .43, L * .86, L * .18, (20, 20, 20))
        else:
            scritta(d, sotto, x + L * .5, y + L * .8, L * .86, L * .25, "white", "Oswald", (20, 20, 20), 5)
        d.rectangle((x, y, x + L - 1, y + L - 1), outline=(40, 40, 40), width=3)
    salva(im, "negozio_riviste")


def cartoline():
    """Sedici cartoline: mare, tramonti, torri, ulivi, luminarie."""
    im, d = foglio(256, 128, (240, 240, 236))
    r = random.Random(11)
    W, H = 32 * K, 32 * K
    for i in range(32):
        x, y = (i % 8) * W, (i // 8) * H
        sera = i % 3 == 0
        sfuma(d, x + 5, y + 5, W - 10, H * .5, (240, 130, 70) if sera else (90, 170, 230), (250, 210, 130) if sera else (190, 224, 240))
        sfuma(d, x + 5, y + H * .5, W - 10, H * .47, (40, 90, 140) if sera else (30, 150, 180), (20, 60, 100) if sera else (90, 200, 200))
        tipo = i % 5
        if tipo == 0:
            d.ellipse((x + W * .4, y + H * .34, x + W * .6, y + H * .54), fill=(255, 240, 190))
        elif tipo == 1:                                         # la torre di guardia
            d.polygon([(x + W * .3, y + H * .72), (x + W * .36, y + H * .26), (x + W * .6, y + H * .26), (x + W * .68, y + H * .72)], fill=(206, 176, 120))
            d.rectangle((x + 5, y + H * .7, x + W * .8, y + H * .8), fill=(170, 140, 90))
        elif tipo == 2:                                         # l'ulivo
            d.rectangle((x + 5, y + H * .62, x + W - 5, y + H - 5), fill=(170, 80, 40))
            d.rectangle((x + W * .46, y + H * .44, x + W * .56, y + H * .74), fill=(90, 66, 44))
            d.ellipse((x + W * .2, y + H * .14, x + W * .82, y + H * .54), fill=(96, 120, 80))
        elif tipo == 3:                                         # le luminarie
            d.rectangle((x + 5, y + 5, x + W - 5, y + H - 5), fill=(20, 20, 50))
            for q in range(3):
                for a in range(0, 181, 20):
                    px, py = x + W / 2 + math.cos(math.radians(a)) * W * (.14 + .13 * q), y + H * .86 - math.sin(math.radians(a)) * H * (.2 + .2 * q)
                    d.ellipse((px - 5, py - 5, px + 5, py + 5), fill=[(255, 90, 60), (255, 220, 80), (90, 230, 140)][q])
        else:                                                   # la barca
            d.polygon([(x + W * .2, y + H * .62), (x + W * .8, y + H * .62), (x + W * .68, y + H * .76), (x + W * .3, y + H * .76)], fill=(230, 230, 230))
            d.polygon([(x + W * .5, y + H * .2), (x + W * .5, y + H * .6), (x + W * .76, y + H * .6)], fill="white")
        if i % 4 == 1:
            scritta(d, "Saluti", x + W * .5, y + H * .86, W * .7, H * .2, "white", "Pacifico-Regular", (40, 40, 60), 4)
        d.rectangle((x, y, x + W - 1, y + H - 1), outline="white", width=6)
    salva(im, "negozio_cartoline")


# ------------------------------------------------------------------ cartelli

def cartelli():
    im, d = foglio(256, 256, (240, 240, 236))

    def posto(nome):
        x, y, w, h = (v * K for v in CARTELLI[nome])
        return x, y, w, h
    x, y, w, h = posto("credito")
    d.rectangle((x, y, x + w, y + h), fill=(252, 240, 190))
    d.rectangle((x + 10, y + 10, x + w - 10, y + h - 10), outline=(170, 30, 30), width=8)
    scritta(d, "OGGI NON SI FA CREDITO", x + w / 2, y + h * .32, w * .84, h * .24, (170, 30, 30), "AlfaSlabOne")
    scritta(d, "domani sì", x + w / 2, y + h * .66, w * .7, h * .32, (40, 40, 50), "CaveatBrush")
    x, y, w, h = posto("servizi")
    d.rectangle((x, y, x + w, y + h), fill=(20, 60, 140))
    for i, t in enumerate(("RICARICHE", "BOLLETTE", "BIGLIETTI", "FOTOCOPIE")):
        scritta(d, t, x + w / 2, y + h * (.16 + .23 * i), w * .8, h * .17, [(255, 220, 60), "white"][i % 2], "Oswald")
    x, y, w, h = posto("privato")
    d.rectangle((x, y, x + w, y + h), fill=(240, 240, 240))
    d.rectangle((x + 6, y + 6, x + w - 6, y + h - 6), outline=(40, 40, 40), width=5)
    scritta(d, "PRIVATO", x + w / 2, y + h / 2, w * .8, h * .56, (180, 30, 30))
    x, y, w, h = posto("aperto")
    d.rectangle((x, y, x + w, y + h), fill=(200, 30, 34))
    scritta(d, "CHIUSO", x + w / 2, y + h / 2, w * .84, h * .56, "white", "ArchivoBlack")      # da dentro si legge il rovescio di APERTO
    x, y, w, h = posto("fumare")
    d.rectangle((x, y, x + w, y + h), fill="white")
    d.rectangle((x + w * .2, y + h * .46, x + w * .8, y + h * .55), fill=(60, 60, 60))
    d.ellipse((x + 10, y + 10, x + w - 10, y + h - 10), outline=(210, 30, 30), width=16)
    d.line((x + w * .2, y + h * .2, x + w * .8, y + h * .8), fill=(210, 30, 30), width=16)
    x, y, w, h = posto("pane")
    d.rectangle((x, y, x + w, y + h), fill=(48, 40, 34))
    scritta(d, "PANE\ncaldo alle 11", x + w / 2, y + h / 2, w * .84, h * .76, (244, 236, 214), "CaveatBrush")
    x, y, w, h = posto("tabacchi")
    sfuma(d, x, y, w, h, (24, 44, 104), (14, 28, 70))
    d.rectangle((x, y + h - 14, x + w, y + h), fill=(220, 180, 80))
    scritta(d, "TABACCHI  ·  VALORI BOLLATI  ·  GIOCHI", x + w / 2, y + h * .46, w * .92, h * .5, "white", "Oswald")
    x, y, w, h = posto("salumeria")
    sfuma(d, x, y, w, h, (128, 26, 24), (92, 14, 16))
    d.rectangle((x, y + h - 14, x + w, y + h), fill=(230, 210, 160))
    scritta(d, "Salumi  -  Formaggi  -  Pane", x + w / 2, y + h * .46, w * .9, h * .62, (250, 236, 200), "Lobster-Regular")
    x, y, w, h = posto("calendario")
    d.rectangle((x, y, x + w, y + h), fill="white")
    sfuma(d, x, y, w, h * .46, (90, 170, 220), (230, 210, 160))
    scritta(d, "AGOSTO", x + w / 2, y + h * .55, w * .7, h * .12, (180, 30, 30))
    for g in range(4):
        for c in range(7):
            q = (170, 30, 30) if c == 6 else (60, 60, 60)
            d.rectangle((x + w * (.1 + .12 * c), y + h * (.67 + .08 * g), x + w * (.16 + .12 * c), y + h * (.71 + .08 * g)), fill=q)
    x, y, w, h = posto("scontrino")
    d.rectangle((x, y, x + w, y + h), fill=(30, 30, 34))
    d.rectangle((x + 12, y + 12, x + w - 12, y + h - 12), fill=(40, 90, 60))
    scritta(d, "€ 1,20", x + w / 2, y + h / 2, w * .7, h * .5, (120, 255, 150), "Overpass")
    x, y, w, h = posto("prezzi")
    d.rectangle((x, y, x + w, y + h), fill=(250, 226, 60))
    scritta(d, "OFFERTA", x + w / 2, y + h * .26, w * .84, h * .3, (200, 20, 20), "ArchivoBlack")
    scritta(d, "3 paghi 4", x + w / 2, y + h * .68, w * .84, h * .4, (30, 30, 30), "CaveatBrush")
    x, y, w, h = posto("orologio")
    d.rectangle((x, y, x + w, y + h), fill=(236, 230, 214))
    d.ellipse((x + 6, y + 6, x + w - 6, y + h - 6), fill="white", outline=(40, 40, 40), width=8)
    for a in range(12):
        ca, sa = math.cos(a * math.tau / 12), math.sin(a * math.tau / 12)
        d.line((x + w / 2 + ca * w * .34, y + h / 2 + sa * h * .34, x + w / 2 + ca * w * .4, y + h / 2 + sa * h * .4), fill=(40, 40, 40), width=6)
    x, y, w, h = posto("tasti")
    d.rectangle((x, y, x + w, y + h), fill=(70, 70, 76))
    for a in range(4):
        for b in range(5):
            c = (210, 60, 50) if (a, b) == (3, 0) else (80, 170, 90) if (a, b) == (3, 4) else (226, 226, 220)
            d.rounded_rectangle((x + 10 + a * 28, y + 10 + b * 32, x + 32 + a * 28, y + 34 + b * 32), 5, fill=c)
    salva(im, "negozio_cartelli")


def insegne():
    """Le insegne sugli arredi: il frigo delle bibite, il cartellone dei gelati, i ricordini, la lotteria."""
    im, d = foglio(256, 256, (240, 240, 236))

    def posto(nome):
        return tuple(v * K for v in INSEGNE[nome])
    x, y, w, h = posto("kola")
    sfuma(d, x, y, w, h, (214, 30, 34), (150, 10, 18))
    for q in range(5):
        d.arc((x + w * (.1 * q - .2), y + h * .3, x + w * (.1 * q + .9), y + h * 2.4), 200, 330, fill=(240, 90, 80), width=5)
    scritta(d, "Kòla", x + w * .36, y + h * .46, w * .5, h * .74, "white", "Lobster-Regular")
    scritta(d, "salentina\ngelata", x + w * .75, y + h * .5, w * .3, h * .56, (255, 226, 150), "Fredoka-SemiBold")
    x, y, w, h = posto("gelati")
    sfuma(d, x, y, w, h, (70, 190, 226), (24, 110, 190))
    scritta(d, "GELATI", x + w / 2, y + h * .09, w * .86, h * .12, (255, 240, 90), "TitanOne-Regular", (20, 60, 130), 6)
    nomi = [("Cuccureddhru", "2,00", 0, (250, 226, 170)), ("Bomba", "1,50", 1, (110, 60, 40)), ("Limunata", "1,00", 2, (250, 230, 90)), ("Squagliato", "1,20", 2, (240, 90, 120)),
            ("Pezzo duro", "2,50", 1, (240, 236, 220)), ("Lu Triccu", "1,80", 0, (250, 170, 190))]
    for i, (n, p, tipo, col) in enumerate(nomi):
        cx, cy = x + w * (.27 + .46 * (i % 2)), y + h * (.29 + .275 * (i // 2))
        d.rounded_rectangle((cx - w * .21, cy - h * .115, cx + w * .21, cy + h * .135), 16, fill=(236, 248, 255))
        scuro = tuple(int(v * .72) for v in col)
        if tipo == 0:                                           # cono
            d.polygon([(cx - 34, cy - 14), (cx + 34, cy - 14), (cx, cy + 58)], fill=(214, 160, 90), outline=(160, 110, 50))
            for a, b, g in ((-20, -26, 26), (20, -26, 26), (0, -50, 26)):
                d.ellipse((cx + a - g, cy + b - g, cx + a + g, cy + b + g), fill=col, outline=scuro, width=4)
        elif tipo == 1:                                         # stecco grosso
            d.rounded_rectangle((cx - 32, cy - 72, cx + 32, cy + 24), 30, fill=col, outline=scuro, width=4)
            d.rectangle((cx - 8, cy + 24, cx + 8, cy + 54), fill=(222, 190, 130))
        else:                                                   # ghiacciolo
            d.rounded_rectangle((cx - 26, cy - 72, cx + 26, cy + 24), 16, fill=col, outline=scuro, width=4)
            for q in (-10, 10):
                d.line((cx + q, cy - 56, cx + q, cy + 12), fill=scuro, width=5)
            d.rectangle((cx - 7, cy + 24, cx + 7, cy + 52), fill=(222, 190, 130))
        scritta(d, n, cx, cy + h * .088, w * .39, h * .044, (20, 60, 130), "Fredoka-SemiBold")
        scritta(d, "€" + p, cx, cy + h * .119, w * .3, h * .034, (200, 30, 40), "ArchivoBlack")
    x, y, w, h = posto("souvenir")
    d.rectangle((x, y, x + w, y + h), fill=(250, 246, 236))
    d.rectangle((x, y + h - 10, x + w, y + h), fill=(200, 60, 40))
    scritta(d, "Ricordi del Salento", x + w / 2, y + h * .42, w * .92, h * .6, (24, 90, 130), "Pacifico-Regular")
    x, y, w, h = posto("lotteria")
    cx, cy = x + w / 2, y + h * .52
    for a in range(24):
        p0, p1 = a * math.tau / 24, (a + 1) * math.tau / 24
        def bordo(q):
            g = min(w / 2 / max(1e-6, abs(math.cos(q))), h * (.48 if math.sin(q) > 0 else .52) / max(1e-6, abs(math.sin(q))))
            return cx + math.cos(q) * g, cy + math.sin(q) * g
        d.polygon([(cx, cy), bordo(p0), bordo(p1)], fill=(250, 200, 40) if a % 2 else (236, 130, 30))
    d.rounded_rectangle((x + w * .08, y + h * .36, x + w * .92, y + h * .66), 24, fill=(170, 16, 40), outline="white", width=8)
    scritta(d, "SUPERNIENTE", x + w / 2, y + h * .2, w * .88, h * .22, (120, 10, 40), "TitanOne-Regular", "white", 8)
    scritta(d, "€ 48.000.000", x + w / 2, y + h * .51, w * .74, h * .2, (255, 236, 90), "ArchivoBlack")
    scritta(d, "stasera tocca a un altro", x + w / 2, y + h * .82, w * .84, h * .16, (90, 10, 40), "Fredoka-SemiBold")
    x, y, w, h = posto("forata")
    d.rectangle((x, y, x + w, y + h), fill=(232, 226, 210))
    for a in range(16):
        for b in range(14):
            q, z = x + (a + .5) * w / 16, y + (b + .5) * h / 14
            d.ellipse((q - 3, z - 3, q + 3, z + 3), fill=(168, 158, 140))
    x, y, w, h = posto("foto")                                  # la bottega nel '62, in bianco e nero
    sfuma(d, x, y, w, h * .5, (190, 184, 168), (214, 208, 190))
    sfuma(d, x, y + h * .5, w, h * .5, (150, 144, 128), (110, 104, 92))
    d.rectangle((x + w * .1, y + h * .16, x + w * .66, y + h * .78), fill=(204, 196, 176), outline=(90, 84, 74), width=4)
    d.rectangle((x + w * .3, y + h * .36, x + w * .48, y + h * .78), fill=(50, 46, 40))
    d.rectangle((x + w * .14, y + h * .2, x + w * .62, y + h * .3), fill=(70, 64, 56))
    for a, g in ((.54, 1.0), (.74, .9), (.84, .62)):
        px, base = x + w * a, y + h * .9
        d.ellipse((px - 11 * g, base - 88 * g, px + 11 * g, base - 66 * g), fill=(196, 186, 166))
        d.rounded_rectangle((px - 16 * g, base - 66 * g, px + 16 * g, base), 8, fill=(56, 52, 46))
    d.rectangle((x, y, x + w - 1, y + h - 1), outline=(236, 230, 214), width=10)
    x, y, w, h = posto("gelatino")
    sfuma(d, x, y, w, h, (70, 190, 226), (24, 110, 190))
    scritta(d, "Lu Friddu", x + w / 2, y + h * .46, w * .8, h * .8, "white", "Lobster-Regular")
    salva(im, "negozio_insegne")


# ------------------------------------------------------------------ pavimenti e pareti

def cementine():
    """Le cementine di una volta: 128 px = 40 cm, quattro mattonelle che fanno un disegno."""
    im, d = foglio(128, 128, (222, 210, 184))
    M = 64 * K
    rosso, verde, crema, nero = (150, 62, 48), (86, 104, 92), (226, 214, 188), (62, 54, 50)
    for a in range(2):
        for b in range(2):
            x, y = a * M, b * M
            cx, cy = x + M / 2, y + M / 2
            d.rectangle((x, y, x + M, y + M), fill=crema)
            for q in range(4):                                  # quarti di cerchio agli angoli
                ax, ay = x + (q % 2) * M, y + (q // 2) * M
                d.ellipse((ax - M * .36, ay - M * .36, ax + M * .36, ay + M * .36), fill=verde)
                d.ellipse((ax - M * .24, ay - M * .24, ax + M * .24, ay + M * .24), fill=rosso)
                d.ellipse((ax - M * .1, ay - M * .1, ax + M * .1, ay + M * .1), fill=crema)
            d.polygon([(cx, cy - M * .3), (cx + M * .1, cy - M * .1), (cx + M * .3, cy), (cx + M * .1, cy + M * .1), (cx, cy + M * .3), (cx - M * .1, cy + M * .1), (cx - M * .3, cy), (cx - M * .1, cy - M * .1)], fill=nero)
            d.ellipse((cx - M * .08, cy - M * .08, cx + M * .08, cy + M * .08), fill=crema)
    for a in range(3):
        d.line((a * M, 0, a * M, 2 * M), fill=(150, 138, 116), width=4)
        d.line((0, a * M, 2 * M, a * M), fill=(150, 138, 116), width=4)
    import numpy as np
    from PIL import Image
    r = np.random.default_rng(5)
    px = np.asarray(im).astype(float)
    macchie = np.kron(r.normal(0, 1, (32, 32)), np.ones((16, 16)))
    px = px * (1 + 0.035 * macchie[..., None])
    salva(Image.fromarray(px.clip(0, 255).astype("uint8")), "negozio_cementine")


def piastrelle():
    """Piastrelle bianche da salumeria, 15 cm: 64 px = quattro per quattro."""
    im, d = foglio(64, 64, (176, 178, 172))
    r = random.Random(2)
    M = 16 * K
    for a in range(4):
        for b in range(4):
            v = r.randrange(-6, 7)
            d.rectangle((a * M + 2, b * M + 2, a * M + M - 3, b * M + M - 3), fill=(240 + v, 240 + v, 232 + v))
            d.line((a * M + 6, b * M + 6, a * M + M * .6, b * M + 6), fill=(252, 252, 250), width=5)
    salva(im, "negozio_piastrelle")


def salumi():
    """Le fette e le forme del banco: mortadella, salame, prosciutto, provolone, e la crosta."""
    im, d = foglio(128, 64, (230, 230, 226))
    L = 32 * K
    r = random.Random(8)
    fondi = [(236, 170, 160), (170, 50, 46), (190, 74, 66), (244, 226, 160), (120, 40, 34), (214, 180, 100), (240, 236, 220), (150, 100, 60)]
    for i, c in enumerate(fondi):
        x, y = (i % 4) * L, (i // 4) * L
        d.rectangle((x, y, x + L, y + L), fill=c)
        for _ in range((16, 60, 10, 5, 30, 12, 6, 30)[i]):
            a, b, g = x + r.random() * L, y + r.random() * L, r.uniform(2, (9, 5, 5, 4, 4, 3, 3, 4)[i])
            bianco = (250, 236, 230) if i in (0, 1, 2) else tuple(int(v * r.uniform(.8, 1.1)) if v < 230 else v for v in c)
            d.ellipse((max(x, a - g), max(y, b - g), min(x + L - 1, a + g), min(y + L - 1, b + g)), fill=bianco)
        if i == 2:
            d.rectangle((x, y, x + L, y + L * .16), fill=(250, 236, 226))
    salva(im, "negozio_salumi")


def banconote():
    """I tagli inventati del tavolo da gioco (Tools/genera_carte.py), rimpiccioliti: per il cassetto e per le mazzette."""
    from PIL import Image
    carte = Image.open(CARTE).convert("RGB")
    posti = [(216, 1348), (824, 1348), (1432, 1348), (780, 1687), (1388, 1687)]
    im = Image.new("RGB", (256 * K, 256 * K), (236, 232, 220))
    for i, (x, y) in enumerate(posti):
        k = carte.crop((x, y, x + 600, y + 309)).resize((128 * K, 66 * K), Image.LANCZOS)
        im.paste(k, ((i % 2) * 128 * K, (i // 2) * 66 * K))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for g in range(14):                                         # il taglio della mazzetta, in fondo al foglio
        d.line((0, 200 * K + g * 14, 256 * K, 200 * K + g * 14), fill=(214, 206, 190) if g % 2 else (246, 242, 230), width=8)
    d.rectangle((0, 230 * K, 256 * K, 256 * K), fill=(196, 60, 44))                       # la fascetta
    salva(im, "negozio_banconote")


if __name__ == "__main__":
    for f in (scatole, tondi, sigarette, gratta, riviste, cartoline, cartelli, insegne, cementine, piastrelle, salumi, banconote):
        f()
