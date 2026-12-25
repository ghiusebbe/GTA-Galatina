#!/usr/bin/env python3
"""
Il foglio delle carte napoletane, delle banconote e del quaderno per il tavolo di briscola (Missions/TavoloBriscola.cs).

    python3 Tools/genera_carte.py            scrive Assets/Salento/Resources/Salento/Carte/carte.png

Le carte sono scansioni di dominio pubblico (Tools/sorgenti/carte/LEGGIMI.md): qui si toglie il marchio del fabbricante, si dà alla
carta il colore della carta vera, usata, e si mettono in fila. Le banconote sono inventate
(Banca Impopolare Pugliese) e non somigliano a quelle vere: monumenti del gioco incisi a tratti su un fondo di righe intrecciate.

Il foglio, 2048 x 2048 (le stesse misure sono in TavoloBriscola.Scena.cs):
    righe 0-3   semi nell'ordine Denari, Coppe, Spade, Bastoni; colonne da asso a re. Ogni casella è 204 x 337
    riga 4      il dorso, poi le banconote (600 x 309 l'una, posti in POSTI): da 5, 10 e 20
    riga 5      il foglio a quadretti del quaderno (512 x 340) e la sua copertina (240 x 340); accanto le banconote da 50 e 100
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
SORGENTI = os.path.join(QUI, "sorgenti", "carte")
CARATTERI = os.path.join(QUI, "caratteri")
USCITA = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Carte", "carte.png")
W, H, LATO = 204, 337, 2048
RNG = np.random.default_rng(7)


def carta(nome):
    return Image.open(os.path.join(SORGENTI, nome + ".jpg")).convert("RGB")


def senza_marchio(im, n):
    """Via il nome del fabbricante: dall'asso di denari, dove al posto suo va quello del gioco, e dai quattro di denari e di coppe."""
    d = ImageDraw.Draw(im)
    if n in (4, 14):
        d.rectangle((165, 300, 335, 455), fill="white")
        return im
    if n != 1:
        return im
    # l'aquila tiene un sole, come sugli assi di una volta; sotto resta il nastro
    d.rectangle((170, 436, 318, 460), fill="white")
    d.rectangle((215, 675, 275, 705), fill="white")
    sole = carta("02")
    a = np.asarray(sole.convert("L")) < 200
    riga = np.where(a.any(1))[0]
    fine = riga[np.where(np.diff(riga) > 20)[0][0]]             # il primo dei due denari
    col = np.where(a[riga[0]:fine + 1].any(0))[0]
    sole = sole.crop((col[0], riga[0], col[-1] + 1, fine + 1)).resize((244, 244), Image.LANCZOS)
    tondo = Image.new("L", (976, 976), 0)
    ImageDraw.Draw(tondo).ellipse((6, 6, 970, 970), fill=255)
    im.paste(sole, (241 - 122, 282 - 122), tondo.resize((244, 244), Image.LANCZOS))
    # il nastro giallo: via la scritta (i segni scuri staccati dal contorno), al suo posto il nome del gioco lungo l'arco
    p = np.asarray(im).astype(int)
    giallo = np.median(p[560:][(p[560:, :, 0] > 220) & (p[560:, :, 1] > 180) & (p[560:, :, 2] < 110)], axis=0)
    cx, cy = 240.0, 590.0
    segni = Image.fromarray((p[..., 0] < 150).astype("uint8") * 255).copy()
    colonna = np.where(np.asarray(segni)[640:, 240])[0] + 640
    for y in (colonna[0], colonna[-1]):                          # il contorno di dentro e quello di fuori
        ImageDraw.floodfill(segni, (240, int(y)), 128)
    yy, xx = np.mgrid[:p.shape[0], :p.shape[1]]
    lettere = np.asarray((segni.point(lambda v: 255 * (v == 255))).filter(ImageFilter.MaxFilter(5))) > 0
    contorno = np.asarray(segni) == 128
    p[lettere & ~contorno & (yy > 600) & (np.hypot(xx - cx, yy - cy) > 122)] = giallo
    im = Image.fromarray(p.astype("uint8"))
    testo, f = "SALENTO STORIES", ImageFont.truetype(os.path.join(CARATTERI, "JosefinSans-SemiBold.ttf"), 21 * 4)
    largo = [f.getlength(c) / 4 + 2.2 for c in testo]
    a0 = 90 + math.degrees(sum(largo) / 2 / 150)
    for c, l in zip(testo, largo):
        a = a0 - math.degrees(l / 2 / 150)
        t = Image.new("L", (160, 160), 0)
        ImageDraw.Draw(t).text((80, 80), c, font=f, fill=255, anchor="mm")
        t = t.rotate(90 - a, Image.BICUBIC).resize((40, 40), Image.LANCZOS)
        x, y = cx + 150 * math.cos(math.radians(a)), cy + 150 * math.sin(math.radians(a))
        im.paste((26, 18, 14), (round(x - 20), round(y - 20)), t)
        a0 -= math.degrees(l / 150)
    return im


def vissuta(im, n):
    """Da scansione bianca a cartoncino usato: panna, un'ombra di sporco ai bordi, inchiostri un po' meno accesi."""
    a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float) / 255
    grigio = a.mean(2, keepdims=True)
    a = grigio + (a - grigio) * .88
    a = .055 + a * .945
    yy, xx = np.mgrid[:H, :W]
    bordo = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    macchie = Image.fromarray((RNG.random((9, 6)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    m = np.asarray(macchie).astype(float) / 255
    k = 1 - .10 * np.exp(-bordo / 5.0) - .035 * m
    a = a * k[..., None] * np.array([.985, .955, .885])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


def dorso():
    """Il dorso coi cubi, blu invece che nero: si riconosce subito dalla faccia anche da lontano."""
    g = np.asarray(carta("retro").convert("L").resize((W, H), Image.LANCZOS)).astype(float) / 255
    scuro, chiaro = np.array([.13, .20, .40]), np.array([.93, .90, .82])
    a = scuro + (chiaro - scuro) * g[..., None]
    a[:6], a[-6:], a[:, :6], a[:, -6:] = chiaro, chiaro, chiaro, chiaro
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


# Banconote: inventate, della Banca Impopolare Pugliese della radio. Il soggetto è una foto di un modello del gioco
# (Tools/soggetti_banconote.py) incisa a tratti. valore: parola, soggetto, didascalia, taglio della foto (x, y, lato) e quanto è grande, inchiostro, i due colori del fondo
NOTE = {
    5: ("cinque", "ulivo", "L'ulivo", (.02, -.10, .96, 1.00), (52, 62, 50), (176, 190, 160), (222, 206, 168)),
    10: ("dieci", "torre", "Torre dell'orologio, Galatina", (.13, -.02, .72, 1.02), (118, 30, 34), (232, 176, 160), (240, 214, 170)),
    20: ("venti", "faro", "Faro di Punta Palascia", (.27, .155, .62, 1.00), (22, 52, 104), (158, 188, 216), (200, 214, 200)),
    50: ("cinquanta", "guglia", "Guglia di Soleto", (.17, .02, .60, 1.02), (124, 62, 14), (240, 200, 136), (236, 176, 150)),
    100: ("cento", "croce", "Santa Croce, Lecce", (.045, .005, .55, 1.00), (20, 78, 50), (164, 204, 170), (214, 214, 160)),
}
NW, NH, S = 600, 309, 3                                          # una banconota nel foglio, e quanto la si disegna più grande


def rampa(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def stampa(a, copre, inchiostro, forza=1.0):
    """Inchiostro sulla carta: `copre` da 0 a 1."""
    c = np.clip(copre, 0, 1)[..., None] * forza
    return a * (1 - c) + a * (np.array(inchiostro) / 255.0) * c * .25 + np.array(inchiostro) / 255.0 * c * .75


def tratti(fase, spesso):
    """Righe parallele: `fase` in giri, `spesso` quanta parte del giro è inchiostro (0-1)."""
    d = np.abs((fase % 1.0) - .5) * 2                            # 1 in mezzo alla riga bianca, 0 in mezzo al tratto... al contrario
    return np.clip((spesso - (1 - d)) * 6 + .5, 0, 1) * (spesso > .02)


def rosone(X, Y, cx, cy, r, petali, giri, spesso=.5):
    """Il fiore di righe intrecciate delle banconote: anelli che respirano, due famiglie sfasate."""
    dx, dy = X - cx, Y - cy
    d, an = np.hypot(dx, dy) / r, np.arctan2(dy, dx)
    fuori = np.zeros_like(d)
    for verso in (1, -1):
        onda = .10 * np.sin(an * petali * verso + d * 5) * d
        t = tratti((d + onda) * giri, spesso * .55 + 0 * d)
        fuori = np.maximum(fuori, t * (d + .06 * np.cos(an * petali) < .97))
    bordo = d + .06 * np.cos(an * petali)
    return fuori, np.clip((1 - bordo) * 30, 0, 1)


def incisione(nome, taglio, lato, X, Y, x0, y0):
    """La foto diventa incisione: righe che seguono un'onda larga, più grosse dove è scuro, incrociate nelle ombre, e un filo di contorno."""
    im = Image.open(os.path.join(SORGENTI, f"soggetto_{nome}.png")).convert("RGBA")
    n = im.width
    im = im.crop([int(v * n) for v in (taglio[0], taglio[1], taglio[0] + taglio[2], taglio[1] + taglio[2])]).resize((lato, lato), Image.LANCZOS)
    r = np.asarray(im).astype(float) / 255
    al, l = r[..., 3], r[..., :3] @ [.3, .59, .11]
    dentro = l[al > .9]
    lo, hi = np.percentile(dentro, 2), np.percentile(dentro, 97)
    l = np.clip((l - lo) / (hi - lo), 0, 1)
    vicino = np.asarray(Image.fromarray((np.where(al > .5, l, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(lato / 90))).astype(float) / 255
    tono = np.clip(1 - l + (vicino - l) * 1.1, 0, 1) ** .9       # i particolari staccano dal loro intorno
    gy, gx = np.gradient(np.where(al > .5, l, 1.25))
    segno = np.clip((np.hypot(gx, gy) - .035) * 14, 0, 1)
    j, i = np.mgrid[0:lato, 0:lato].astype(float)
    p = 7.2
    onda = 9 * np.sin(i / lato * 5.2 + .6)
    ink = tratti((j + onda) / p, .10 + .74 * tono)
    ink = np.maximum(ink, tratti((i * .72 + j * .70) / p, (tono - .50) * 1.25) * (tono > .52))
    ink = np.maximum(ink, segno) * (al > .5)
    A, M = np.zeros_like(X), np.zeros_like(X)
    h, w = X.shape
    a0, b0 = max(0, y0), max(0, x0)
    a1, b1 = min(h, y0 + lato), min(w, x0 + lato)
    A[a0:a1, b0:b1] = ink[a0 - y0:a1 - y0, b0 - x0:b1 - x0]
    M[a0:a1, b0:b1] = al[a0 - y0:a1 - y0, b0 - x0:b1 - x0]
    return A, M


def banconota(v):
    parola, soggetto, nome, taglio, scuro, c1, c2 = NOTE[v]
    w, h = NW * S, NH * S
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    u, t = X / w, Y / h
    carta_ = np.array([.955, .940, .895])
    a = np.ones((h, w, 3)) * carta_
    # il fondo cambia colore da un lato all'altro, e sfuma nel bianco a sinistra dove sta la filigrana
    k = rampa(u, .30, .92)[..., None]
    fondo = (np.array(c1) * (1 - k) + np.array(c2) * k) / 255.0
    pieno = (.30 + .55 * rampa(u, .17, .34) * (1 - .35 * rampa(u, .86, .99)))[..., None]
    a = a * (1 - pieno) + fondo * pieno
    # righe fini intrecciate
    f1 = tratti((Y + 34 * np.sin(X / 95) + 60 * np.sin(X / 330 + 1)) / 13, .30 + 0 * X)
    f2 = tratti((Y - 34 * np.sin(X / 95) - 46 * np.sin(X / 280)) / 13, .30 + 0 * X)
    medio = tuple(int(c * .55 + s * .45) for c, s in zip(c1, scuro))
    a = stampa(a, np.maximum(f1, f2) * rampa(u, .15, .30), medio, .34)
    # il rosone grande dietro al soggetto
    ro, dentro = rosone(X, Y, w * .645, h * .50, h * .60, 16, 26)
    a = stampa(a, ro, medio, .42)

    # il soggetto, con un alone chiaro che lo stacca
    lato, cx = int(h * taglio[3]), w * .645
    x0, y0 = int(cx - lato / 2), int(h * .955 - lato)
    ink, sag = incisione(soggetto, taglio, lato, X, Y, x0, y0)
    giu = (1 - rampa(t, .915, .955)) * rampa(u, .385, .455) * (1 - rampa(u, .84, .90))      # sfuma ai lati: lì stanno scritte e numeri
    if soggetto == "ulivo":                                      # un po' di terra sotto il tronco
        largo = np.exp(-((X - cx) / (w * .115)) ** 2) * np.clip(1 - np.abs(t - .915) / .035, 0, 1)
        ink = np.maximum(ink, tratti((Y + 3 * np.sin(X / 23)) / 8, largo * .8))
    alone = np.asarray(Image.fromarray((sag * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(16))).astype(float) / 255
    a = a + (carta_ - a) * (np.clip(alone * 1.5, 0, 1) * .62 * giu)[..., None]
    a = a + (carta_ - a) * (sag * .55 * giu)[..., None]
    a = stampa(a, ink * giu, scuro, .95)

    # filigrana: la stessa figura in trasparenza, solo un'ombra nella carta
    pic = Image.open(os.path.join(SORGENTI, f"soggetto_{soggetto}.png")).convert("RGBA")
    n = pic.width
    pic = pic.crop([int(q * n) for q in (taglio[0], taglio[1], taglio[0] + taglio[2], taglio[1] + taglio[2])]).resize((int(h * .46),) * 2, Image.LANCZOS)
    pr = np.asarray(pic).astype(float) / 255
    fa, fl = pr[..., 3], pr[..., :3] @ [.3, .59, .11]
    yy, xx = int(h * .40), int(w * .028)
    q = fa.shape[0]
    a[yy:yy + q, xx:xx + q] *= (1 - fa * (.05 + .13 * (1 - fl)))[..., None]

    # striscia argentata coi colori che girano
    sx = (u > .905) & (u < .938)
    luce = .74 + .16 * np.sin(t * 9 + u * 60) + .06 * np.sin(t * 46)
    iride = np.stack([luce + .07 * np.sin(t * 14 + q2) for q2 in (0, 2.1, 4.2)], -1)
    quadri = tratti((X + Y) / 42, .5 + 0 * X) * tratti((X - Y) / 42, .5 + 0 * X)
    a[sx] = (iride * (1 - .12 * quadri[..., None]))[sx]

    # cornicette sopra e sotto: due greche di righe
    for y1, y2 in ((.028, .072), (.928, .972)):
        fascia = (t > y1) & (t < y2) & (u > .012) & (u < .988)
        m = (t - (y1 + y2) / 2) / (y2 - y1) * 2
        g = np.maximum(np.clip(1 - np.abs(m - .75 * np.sin(X / 11)) * 5, 0, 1), np.clip(1 - np.abs(m + .75 * np.sin(X / 11)) * 5, 0, 1))
        a = stampa(a, np.where(fascia, np.maximum(g, np.abs(m) > .90), 0), scuro, .80)

    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    car = lambda nome_, c: ImageFont.truetype(os.path.join(CARATTERI, nome_), int(c * S))
    bianco = tuple(int(c * 255) for c in carta_)

    def scritta(x, y, testo, f, colore=scuro, ancora="ls", alone_=0):
        d.text((x * w, y * h), testo, font=f, fill=colore, anchor=ancora, stroke_width=abs(alone_), stroke_fill=bianco if alone_ > 0 else colore)

    # numeri: grande in basso a sinistra, vestito di righe; piccoli negli angoli
    grande = car("PlayfairDisplay-Bold.ttf", 92 if v < 100 else 74)
    for scosta, colore in ((3, tuple(int(c * .5 + 127) for c in scuro)), (0, scuro)):
        d.text((w * .030 + scosta, h * .335 + scosta), str(v), font=grande, fill=colore, anchor="ls", stroke_width=5, stroke_fill=bianco)
    masch = Image.new("L", (w, h), 0)
    ImageDraw.Draw(masch).text((w * .030, h * .335), str(v), font=grande, fill=255, anchor="ls")
    righe = tratti((Y + 5 * np.sin(X / 16)) / 9, .26 + 0 * X) * (np.asarray(masch.filter(ImageFilter.MinFilter(9))) > 128)
    im = Image.fromarray((np.clip(np.asarray(im) / 255.0 + righe[..., None] * .42, 0, 1) * 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    scritta(.893, .905, str(v), car("PlayfairDisplay-Bold.ttf", 58 if v < 100 else 48), ancora="rs", alone_=7)
    scritta(.893, .215, str(v), car("PlayfairDisplay-Bold.ttf", 34), ancora="rs", alone_=6)

    for k, riga in enumerate(("BANCA", "IMPOPOLARE", "PUGLIESE")):
        scritta(.258, .158 + k * .066, riga, car("Cinzel.ttf", 15), ancora="ls", alone_=-1)
    scritta(.258, .480, parola, car("GreatVibes.ttf", 38 if v != 50 else 29), alone_=-1)
    scritta(.258, .555, "euro", car("GreatVibes.ttf", 20), alone_=-1)
    scritta(.030, .905, nome, car("JosefinSans-SemiBold.ttf", 7.6))
    # matricola in piedi accanto alla striscia, una volta per parte
    serie = Image.new("L", (int(h * .60), 14 * S), 0)
    ImageDraw.Draw(serie).text((serie.width // 2, 12 * S), f"SG {(v * 7919 + 40271) % 900000 + 100000} {'KLMNP'[len(parola) % 5]}", font=car("Overpass.ttf", 12), fill=255, anchor="ms")
    serie = serie.rotate(90, expand=True)
    im.paste((150, 34, 30), (int(w * .951), int(h * .20)), serie)
    # firma del governatore
    firma = Image.new("L", (int(w * .16), int(h * .20)), 0)
    ImageDraw.Draw(firma).text((14 * S, int(h * .14)), "M. Debitu", font=car("GreatVibes.ttf", 19), fill=255, anchor="ls")
    ImageDraw.Draw(firma).line([(10 * S, h * .165), (84 * S, h * .150)], fill=255, width=3)
    firma = firma.rotate(7, resample=Image.BICUBIC)
    im.paste(scuro, (int(w * .245), int(h * .665)), firma)
    scritta = ImageDraw.Draw(im)
    scritta.text((w * .258, h * .905), "il governatore", font=car("JosefinSans-SemiBold.ttf", 7), fill=scuro, anchor="ls")

    # carta usata: due pieghe, angoli stanchi, grana
    im = np.asarray(im.resize((NW, NH), Image.LANCZOS)).astype(float) / 255
    yy, xx = np.mgrid[0:NH, 0:NW].astype(float)
    for px, forza in ((NW * .5, .10), (NW * .25, .045), (NW * .75, .045)):
        dd = xx - px - 1.5 * np.sin(yy / 40 + px)
        im = im * (1 - forza * np.exp(-(dd / 1.3) ** 2) + forza * .6 * np.exp(-((dd - 3) / 1.6) ** 2))[..., None]
    mac = Image.fromarray((RNG.random((9, 16)) * 255).astype("uint8")).resize((NW, NH), Image.BICUBIC)
    im = im * (1 - .055 * np.asarray(mac).astype(float)[..., None] / 255) * (1 + (RNG.random((NH, NW, 1)) - .5) * .035)
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype("uint8"))


# dove sta ognuna nel foglio (le stesse misure sono in Missions/TavoloBriscola.Scena.cs, s_posti)
POSTI = {5: (216, 1348), 10: (824, 1348), 20: (1432, 1348), 50: (780, 1687), 100: (1388, 1687)}


def quaderno():
    """Un foglio a quadretti, col margine rosso e due pieghe d'uso. Le scritte le mette il gioco."""
    w, h = 512, 340
    im = Image.new("RGB", (w, h), (243, 238, 220))
    d = ImageDraw.Draw(im)
    for x in range(8, w, 17):
        d.line((x, 0, x, h), fill=(196, 208, 220))
    for y in range(8, h, 17):
        d.line((0, y, w, y), fill=(196, 208, 220))
    d.line((44, 0, 44, h), fill=(214, 128, 120), width=2)
    m = Image.fromarray((RNG.random((7, 10)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    a = np.asarray(im) * (1 - .07 * np.asarray(m)[..., None] / 255.0)
    return Image.fromarray(a.astype("uint8"))


def copertina():
    w, h = 240, 340
    a = np.ones((h, w, 3)) * [.16, .15, .17]
    a *= 1 + (RNG.random((h, w, 1)) - .5) * .25
    a[:, -16:] = [.45, .10, .10]                                 # il dorso di tela rossa
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


def main():
    foglio = Image.new("RGB", (LATO, LATO), (236, 228, 208))
    for n in range(1, 41):
        im = vissuta(senza_marchio(carta(f"{n:02d}"), n), n)
        foglio.paste(im, ((n - 1) % 10 * W, (n - 1) // 10 * H))
    foglio.paste(dorso(), (0, 4 * H))
    for v, posto in POSTI.items():
        foglio.paste(banconota(v), posto)
    foglio.paste(quaderno(), (0, 5 * H + 2))
    foglio.paste(copertina(), (520, 5 * H + 2))
    os.makedirs(os.path.dirname(USCITA), exist_ok=True)
    foglio.save(USCITA, optimize=True)
    print("scritto", os.path.relpath(USCITA, os.path.join(QUI, "..")), os.path.getsize(USCITA) // 1024, "KB")


if __name__ == "__main__":
    main()
