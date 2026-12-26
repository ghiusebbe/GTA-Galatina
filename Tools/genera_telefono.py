"""Le immagini del telefono (Missions/MissionHUD.Telefono.cs), in Resources/Salento/Hud/.

    python3 Tools/genera_telefono.py            tutto, una trentina di secondi
    python3 Tools/genera_telefono.py volti      solo le facce: dopo averne aggiunta una con Tools/ritratti_telefono.py

  telefono_uccio.png, telefono_gino.png   il corpo, coi riflessi e la crepa: lo schermo è trasparente e si disegna sotto
  telefono_app.png       le piastrelle smaltate delle app e i due pulsanti della telefonata, in fila (APP)
  telefono_icone.png     simboli bianchi da tingere, in fila (ICONE)
  telefono_volto_*.png   le facce, tonde, ognuna davanti a un posto suo (VOLTI)
  telefono_sfondo_N.jpg, telefono_sfondo_N_scuro.png   gli sfondi: nitido sulla schermata principale, sfocato nelle altre

Misure in "punti" del telefono: il vetro è 214 x 440, lo schermo 192 x 418. Le stesse sono in MissionHUD.Telefono.cs.
Le facce sono foto dei modelli del gioco (Tools/sorgenti/telefono/facce), i simboli sono di Phosphor Icons (MIT).
"""
import math, os, re, sys, uuid

import numpy as np
import scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
HUD = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Hud")
DOCS = os.path.join(RADICE, "Docs", "Salento")
SORGENTI = os.path.join(QUI, "sorgenti", "telefono")

S = 6                                   # pixel per punto mentre si disegna; si consegna a 3
L, A, ORLO, BORDO = 214, 440, 8, 11     # il vetro, l'aria attorno (i pulsanti di lato), quanto lo schermo sta dentro il vetro
LS, AS = L - 2 * BORDO, A - 2 * BORDO

ICONE = ["phone", "bell-ringing", "vibrate", "bell-slash", "image", "phone-incoming", "phone-outgoing", "map-pin", "check-circle"]
# (simbolo, colore dello smalto, tondo, di quanto gira il simbolo)
APP = [("address-book", (178, 74, 44), False, 0), ("phone", (28, 112, 138), False, 0), ("bell-ringing", (122, 44, 70), False, 0),
       ("phone", (64, 140, 52), True, 0), ("phone", (186, 40, 30), True, -135)]
# chi: (immagine, x0, y0, x1, y1) del posto che ha dietro, in parti dell'immagine
VOLTI = {
    "nonna_tetta": ("modelli/galatina_casa_nonna.png", .2, .2, .8, .9), "gino": ("@caricamento_2.jpg", 0, .45, .3, 1),
    "don_mimmo": ("modelli/logge_dentro.png", .1, .1, .9, .9), "don_toto": ("@caricamento_1.jpg", .55, 0, 1, .8),
    "commissaria": ("anteprime/lecce_santa_croce.jpg", .1, .1, .9, .9), "scarpone": ("modelli/masseria_li_ragni.png", .1, .1, .9, .9),
    "mamma_nzina": ("@caricamento_2.jpg", 0, .45, .3, 1), "ninetta": ("@caricamento_2.jpg", .55, .3, .95, .95),
    "spada": ("@caricamento_2.jpg", 0, .05, .35, .6), "zio_cosimo": ("anteprime/maglie_duomo.jpg", .1, .1, .9, .9),
    "folla_uomo_02": ("anteprime/galatina_torre_orologio.jpg", .1, .1, .9, .9), "pescatore_01": ("@caricamento_3.jpg", .45, .3, .85, .8),
    "parcheggio_pippi": ("anteprime/gallipoli_cattedrale.jpg", .1, .1, .9, .9), "parcheggio_vitu": ("anteprime/gallipoli_cattedrale.jpg", 0, .1, .6, .9),
    "parcheggio_gigi": ("anteprime/gallipoli_cattedrale.jpg", .4, .1, 1, .9),
}
SENZA_FACCIA = {"taxi": ("taxi", (190, 142, 20)), "privato": ("user", (64, 58, 56))}
SFONDI = [("caricamento_2.jpg", .645, 0, .915, .985), ("caricamento_3.jpg", .16, 0, .43, 1), ("caricamento_1.jpg", .62, 0, .89, 1)]


def sdf(w, h, r, dx=0., dy=0., W=None, H=None):
    """Distanza (in punti) dal bordo di un rettangolo smussato: negativa dentro."""
    W, H = W or w, H or h
    y, x = np.mgrid[0:round(H * S), 0:round(W * S)].astype(np.float32)
    x, y = (x + .5) / S - dx - w / 2, (y + .5) / S - dy - h / 2
    qx, qy = np.abs(x) - w / 2 + r, np.abs(y) - h / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def maschera(d):
    return np.clip(.5 - d * S, 0, 1)


def grigia(m):
    return Image.fromarray((np.clip(m, 0, 1) * 255 + .5).astype(np.uint8))


def simbolo(nome, lato, gira=0):
    """Un'icona di Phosphor a tutta casella, in grigio: pieno, buco dentro il pieno, pieno..."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.svgLib.path import parse_path
    q = lato * 4
    with open(os.path.join(SORGENTI, "icone", nome + ".svg"), encoding="utf-8") as f:
        tracciati = re.findall(r'<path d="([^"]+)"', f.read())
    piena = np.zeros((q, q), bool)
    for d in tracciati:
        penna = DecomposingRecordingPen(None)
        parse_path(d, penna)
        anello = []
        for che, p in penna.value + [("endPath", ())]:
            if che in ("moveTo", "closePath", "endPath"):
                if len(anello) > 2:
                    im = Image.new("1", (q, q))
                    ImageDraw.Draw(im).polygon([(x * q / 256, y * q / 256) for x, y in anello], fill=1)
                    piena ^= np.asarray(im)
                anello = [p[0]] if che == "moveTo" else []
            elif che == "lineTo":
                anello.append(p[0])
            else:
                punti = [np.array(v, float) for v in [anello[-1], *p]]
                for t in np.linspace(0, 1, 15)[1:]:
                    v = punti
                    while len(v) > 1: v = [a * (1 - t) + b * t for a, b in zip(v, v[1:])]
                    anello.append(tuple(v[0]))
    im = Image.fromarray((piena * 255).astype(np.uint8))
    if gira: im = im.rotate(gira, Image.BICUBIC)
    return im.resize((lato, lato), Image.LANCZOS)


def ceramica(lato, colore, raggio):
    """Una piastrella smaltata: più scura in basso, spigolo tondo che prende luce, riflesso di finestra. Attorno 3 punti d'aria."""
    aria, spigolo = 3, 5.2
    W = lato + 2 * aria
    d = sdf(lato, lato, raggio, aria, aria, W, W)
    n = d.shape[0]
    alto = np.sqrt(np.clip(1 - (1 - np.clip(-d / spigolo, 0, 1)) ** 2, 0, 1)) * spigolo
    gy, gx = np.gradient(nd.gaussian_filter(alto, .5 * S), 1 / S)
    lungo = np.sqrt(gx ** 2 + gy ** 2 + 1)
    nx, ny, nz = -gx / lungo, -gy / lungo, 1 / lungo
    luce = np.clip(nx * -.35 + ny * -.62 + nz * .70, 0, 1)
    lampo = np.clip(nx * -.30 + ny * -.55 + nz * .78, 0, 1) ** 26
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    chiazze = nd.gaussian_filter(np.random.default_rng(int(sum(colore))).standard_normal((n, n)), 2.6 * S)
    chiazze /= chiazze.std()
    base = np.array(colore, float) / 255 * (1.10 - .34 * y[..., None] + .035 * chiazze[..., None])
    base = base * (.55 + .62 * luce[..., None]) + np.clip(lampo * .75 - .12, 0, 1)[..., None]
    finestra = np.clip(1 - ((x - .40) / .62) ** 2 - ((y - .02) / .46) ** 2, 0, 1) ** .5
    base += (finestra * .16 * (d < -2.2))[..., None]
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    im.putalpha(grigia(maschera(d)))
    return im


def salva(im, nome, modello="quadrante.png"):
    """L'immagine e, se è nuova, il suo .meta con le impostazioni di una già nel gioco."""
    dove = os.path.join(HUD, nome)
    im.save(dove, quality=90) if nome.endswith(".jpg") else im.save(dove, optimize=True)
    if not os.path.exists(dove + ".meta"):
        with open(os.path.join(HUD, modello + ".meta"), encoding="utf-8") as f: m = f.read()
        m = re.sub(r"guid: \w+", "guid: " + uuid.uuid4().hex, m, count=1)
        with open(dove + ".meta", "w", encoding="utf-8", newline="\n") as f: f.write(m.replace("enableMipMap: 0", "enableMipMap: 1"))
    print(nome, *im.size, os.path.getsize(dove) // 1024, "kB")


def crepa(seme=11):
    """Il vetro battuto nell'angolo in alto a destra: raggi spezzati e due giri di ragnatela. Il chiaro e l'ombra."""
    w, h = round(LS * S), round(AS * S)
    chiaro, scuro = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
    dc, ds = ImageDraw.Draw(chiaro), ImageDraw.Draw(scuro)
    c, px, py, raggi = np.random.default_rng(seme), LS - 17, 27, []
    for i, ang in enumerate((8, 40, 74, 97, 121, 146, 171, 203, 236, 268, 304, 338)):
        ang = math.radians(ang + c.uniform(-7, 7))
        lun, p, t, dev = c.uniform(20, 38) * (2.7 if i == 4 else 1.9 if i in (3, 5) else 1), [(px, py)], 0, 0
        while t < lun:
            q = c.uniform(4, 9)
            t += q; dev += c.uniform(-.16, .16)
            p.append((p[-1][0] + math.cos(ang + dev) * q, p[-1][1] + math.sin(ang + dev) * q))
        raggi.append(p)
        for j in range(len(p) - 1):
            f, (a, b) = 1 - j / len(p), [(v[0] * S, v[1] * S) for v in p[j:j + 2]]
            dc.line([a, b], fill=int(90 + 150 * f), width=max(1, round((.35 + .55 * f) * S)))
            ds.line([(a[0] + .7 * S, a[1] + .8 * S), (b[0] + .7 * S, b[1] + .8 * S)], fill=int(150 * f + 40), width=max(1, round((.4 + .5 * f) * S)))
        if i in (4, 5):
            a = p[len(p) // 2]
            b = a[0] - c.uniform(8, 14), a[1] + c.uniform(9, 16)
            dc.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=120, width=round(.45 * S))
    for giro in (1, 2):
        for i in range(len(raggi)):
            if c.random() < (.12 if giro == 1 else .45): continue
            a, b = raggi[i], raggi[(i + 1) % len(raggi)]
            pa, pb = a[min(giro, len(a) - 1)], b[min(giro, len(b) - 1)]
            punti = [(pa[0] * S, pa[1] * S), (pb[0] * S, pb[1] * S)]
            dc.line(punti, fill=150 - 30 * giro, width=round(.45 * S))
            if giro == 1 and c.random() < .5: dc.polygon([(px * S, py * S), *punti], fill=26)
    return (np.asarray(chiaro.filter(ImageFilter.GaussianBlur(.12 * S)), float) / 255,
            np.asarray(scuro.filter(ImageFilter.GaussianBlur(.25 * S)), float) / 255)


def corpo(nome, rotto, cover):
    W, H = L + 2 * ORLO, A + 2 * ORLO
    d = sdf(L, A, 33, ORLO, ORLO, W, H)
    h, w = d.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) / S
    col, alfa = np.zeros((h, w, 3)), np.zeros((h, w))
    for bx, by, bh in ((ORLO + L - 1, ORLO + 96, 30), (ORLO + L - 1, ORLO + 136, 52)):      # accensione e volume
        m = maschera(sdf(4.4, bh, 1.6, bx, by, W, H))
        col = np.where(m[..., None] > 0, np.array([.36, .35, .345]) * (1.2 - .8 * np.clip((x - bx) / 4.4, 0, 1))[..., None], col)
        alfa = np.maximum(alfa, m)
    alfa = np.maximum(alfa, maschera(d))
    giro = np.clip(-d / 4.6, 0, 1)
    verso = .5 + .5 * np.clip((ORLO + A - y) / A * .8 + (ORLO + L - x) / L * .35 - .15, 0, 1)
    metallo = np.array(cover, float) / 255 * (.35 + .95 * np.sin(giro * np.pi) * verso)[..., None] + (np.exp(-((giro - .42) / .13) ** 2) * .42 * verso)[..., None]
    metallo += .072 * nd.gaussian_filter1d(np.random.default_rng(3).standard_normal((h, w)), 3 * S, axis=0)[..., None]
    col = np.where((d < 0)[..., None], metallo, col)
    vetro = d < -4.6
    col = np.where(vetro[..., None], np.array([.030, .029, .031]), col) + (np.exp(-((d + 4.9) / .45) ** 2) * .16)[..., None]

    # lo schermo: un buco nel corpo, e sopra ombra della crepa, crepa, fotocamera e riflesso
    alfa = alfa * (1 - maschera(sdf(LS, AS, 23, ORLO + BORDO, ORLO + BORDO, W, H)))
    pre = np.clip(col, 0, 1) * alfa[..., None]                    # colore già moltiplicato per la copertura

    def sopra(tinta, a):
        nonlocal pre, alfa
        pre = np.array(tinta, float) / 255 * a[..., None] + pre * (1 - a[..., None])
        alfa = a + alfa * (1 - a)
    if rotto:
        for m, tinta, quanto in zip(crepa()[::-1], ((0, 0, 0), (236, 240, 245)), (.45, .72)):
            tutto = np.zeros((h, w))
            o = round((ORLO + BORDO) * S)
            tutto[o:o + m.shape[0], o:o + m.shape[1]] = m * quanto
            sopra(tinta, tutto * vetro)
    sopra((4, 4, 5), maschera(sdf(8.4, 8.4, 4.2, W / 2 - 4.2, ORLO + BORDO + 7, W, H)))
    sopra((26, 34, 58), maschera(sdf(3, 3, 1.5, W / 2 - 1.6, ORLO + BORDO + 9.2, W, H)))
    lungo = (x - ORLO) * .86 + (y - ORLO) * .50
    sopra((255, 255, 255), (np.clip(1 - np.abs(lungo - 150) / 62, 0, 1) ** .8 * .050 + np.clip(1 - np.abs(lungo - 232) / 14, 0, 1) * .030) * vetro)

    def meta(m): return m.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))
    pre, alfa = meta(pre), meta(alfa)
    fuori = np.concatenate([pre / np.maximum(alfa, 1e-4), alfa], -1)
    salva(Image.fromarray((np.clip(fuori, 0, 1) * 255 + .5).astype(np.uint8)), nome)


def corpi():
    corpo("telefono_uccio.png", True, (74, 72, 72))
    corpo("telefono_gino.png", False, (196, 150, 24))


def app():
    lato, casella = 50, 176                                       # il pulsante scelto è di 50 punti, quelli fermi di 45
    foglio = Image.new("RGBA", (casella * len(APP), casella))
    for i, (ic, colore, tondo, gira) in enumerate(APP):
        k = ceramica(lato, colore, lato * (.5 if tondo else .27))
        m = simbolo(ic, round(lato * (.52 if tondo else .60) * S), gira)
        dove = ((k.width - m.width) // 2, (k.height - m.height) // 2)
        ombra = Image.new("L", k.size)
        ombra.paste(m, (dove[0], dove[1] + round(1.2 * S)))
        ombra = ombra.filter(ImageFilter.GaussianBlur(.8 * S)).point(lambda v: int(v * .55))
        alfa = k.split()[3]
        k.paste((0, 0, 0), (0, 0), ombra)
        k.paste(Image.new("RGB", m.size, (255, 248, 232)), dove, m)
        k.putalpha(alfa)
        k = k.resize((k.width // 2, k.height // 2), Image.LANCZOS)
        foglio.paste(k, (i * casella + (casella - k.width) // 2, (casella - k.height) // 2))
    salva(foglio, "telefono_app.png")


def icone():
    lato, casella = 88, 96
    foglio = Image.new("RGBA", (casella * len(ICONE), casella), (255, 255, 255, 0))
    for i, n in enumerate(ICONE):
        m = simbolo(n, lato)
        foglio.paste(Image.merge("RGBA", [Image.new("L", m.size, 255)] * 3 + [m]), (i * casella + 4, 4))
    salva(foglio, "telefono_icone.png")


def ritaglio(che, x0, y0, x1, y1):
    im = Image.open(os.path.join(HUD, che[1:]) if che[0] == "@" else os.path.join(DOCS, che)).convert("RGB")
    return im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))


def volti(lato=256):
    q = lato * 2
    y, x = np.mgrid[0:q, 0:q] + .5
    tondo = grigia(np.clip(q / 2 - 1 - np.hypot(x - q / 2, y - q / 2) + .5, 0, 1))
    def fuori(im, nome):
        im.putalpha(tondo)
        salva(im.resize((lato, lato), Image.LANCZOS), "telefono_volto_" + nome + ".png")
    for nome, posto in VOLTI.items():
        b = ritaglio(*posto)
        k = min(b.size)
        b = b.crop(((b.width - k) // 2, (b.height - k) // 2, (b.width + k) // 2, (b.height + k) // 2)).resize((q, q), Image.BICUBIC).filter(ImageFilter.GaussianBlur(q / 42))
        f = Image.open(os.path.join(SORGENTI, "facce", nome + ".png")).resize((q, q), Image.LANCZOS)
        b.paste(ImageEnhance.Brightness(f.convert("RGB")).enhance(1.12), (0, 0), f.split()[3])
        fuori(b, nome)
    for nome, (ic, colore) in SENZA_FACCIA.items():
        b = Image.new("RGB", (q, q), colore)
        m = simbolo(ic, round(q * .60))
        b.paste((255, 255, 255), ((q - m.width) // 2, (q - m.height) // 2), m)
        fuori(b, nome)


def velo(im, y0, y1, a0, a1):
    """Una sfumatura scura fra due altezze (in parti): le scritte sopra lo sfondo si leggono."""
    h = im.height
    y = (np.arange(h) + .5) / h
    a = np.where((y >= y0) & (y < y1), a0 + (a1 - a0) * (y - y0) / (y1 - y0), 0)
    return Image.composite(Image.new("RGB", im.size, (10, 6, 4)), im, grigia(np.repeat(a[:, None], im.width, 1)))


def sfondi():
    w, h = LS * 3, 1256
    for i, posto in enumerate(SFONDI):
        b = ritaglio("@" + posto[0], *posto[1:])
        k = max(w / b.width, h / b.height)
        b = b.resize((math.ceil(b.width * k), math.ceil(b.height * k)), Image.LANCZOS)
        b = b.crop(((b.width - w) // 2, (b.height - h) // 2, (b.width - w) // 2 + w, (b.height - h) // 2 + h))
        salva(velo(velo(b, 0, .36, .62, 0), .50, 1.001, 0, .80), f"telefono_sfondo_{i + 1}.jpg", "caricamento_2.jpg")
        buio = Image.blend(b.filter(ImageFilter.GaussianBlur(15)), Image.new("RGB", b.size, (26, 16, 11)), .80)
        salva(buio.resize((LS, h // 3 + 1), Image.LANCZOS), f"telefono_sfondo_{i + 1}_scuro.png")


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa not in ("corpi", "app", "icone", "volti", "sfondi", "tutto"): sys.exit(__doc__)
    for nome, fa in (("corpi", corpi), ("app", app), ("icone", icone), ("volti", volti), ("sfondi", sfondi)):
        if cosa in (nome, "tutto"): fa()
