"""Immagini della HUD: la cornice del radar, le lettere scolpite nel tufo, le icone delle armi.

  python3 Tools/genera_hud.py tamburello   Hud/tamburello.png: l'anello del tamburello, ricomposto dal logo del gioco
  python3 Tools/genera_hud.py scritte      Hud/scritte.png e scritte.json: le lettere di SalentoTufo.ttf col rilievo del logo
  python3 Tools/genera_hud.py armi         Hud/arma_<id>.png, dalle foto dei modelli in Tools/sorgenti/hud/armi (Tools/icone_armi.py)
  python3 Tools/genera_hud.py tutto        i primi tre
  python3 Tools/genera_hud.py pugno <foto.png>   colora la foto del pugno, che è di gesso, e la mette fra le altre

Niente disegni inventati: anello, sonagli e nastri sono quelli del logo, srotolati attorno al centro e ripetuti; le armi
sono modelli 3D di altri (crediti in Resources/Salento/Hud/LEGGIMI.md). Serve: pip install numpy pillow scipy fonttools
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

QUI = os.path.dirname(os.path.abspath(__file__))
HUD = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Hud")

# ---------------------------------------------------------------- tamburello

LOGO = os.path.join(HUD, "logo_salento_stories.png")
CX, CY, R = 509.13, 331.88, 287.99       # il cerchio del legno sul logo (misurato coi minimi quadrati)
R0, R1, PASSO = R - 75, R + 55, 0.5      # la fascia srotolata: dentro, fuori, pixel per riga
GIRO = 2880                              # colonne per un giro intero; la colonna 0 è in basso


def srotola():
    im = np.asarray(Image.open(LOGO).convert("RGBA"), np.float32) / 255
    im = im.copy()
    # l'alone verde rimasto dal ritaglio del logo
    im[..., 1] = np.minimum(im[..., 1], np.maximum(im[..., 0], im[..., 2]) * np.where(im[..., :3].max(-1) < 0.35, 0.9, 1.0))
    im[..., :3] *= im[..., 3:]
    t = np.pi + np.arange(GIRO) * 2 * np.pi / GIRO
    r = np.arange(R1, R0, -PASSO)
    T, RR = np.meshgrid(t, r)
    c = [CY - RR * np.cos(T), CX + RR * np.sin(T)]
    return np.stack([nd.map_coordinates(im[..., k], c, order=1, cval=0) for k in range(4)], -1)


def tamburello(lato=768, sonagli=8):
    p = srotola()
    campata = GIRO // sonagli
    sf = 12                                                   # colonne di sfumatura fra un pezzo e l'altro
    piatto = p[:, 1068:1284].copy()                           # un sonaglio col suo legno, senza nastri
    piatto[int((R1 - (R - 46)) / PASSO):, [i for i in range(216) if abs(i - 112) > 66]] = 0   # sotto il legno resta solo il sonaglio

    def attacca(a, b):
        w = np.linspace(0, 1, sf)[None, :, None]
        return np.concatenate([a[:, :-sf], a[:, -sf:] * (1 - w) + b[:, :sf] * w, b[:, sf:]], 1)

    # il legno fra due sonagli: le strisce pulite ai due lati, allungate lungo la venatura
    def allunga(a, b, n):
        c = np.linspace(a, b, n)
        i = np.floor(c).astype(int)
        return piatto[:, i] * (1 - (c - i))[None, :, None] + piatto[:, i + 1] * (c - i)[None, :, None]

    manca = campata + 2 * sf - piatto.shape[1]
    mezzo = (manca + 40) // 2
    dx, sx = allunga(11, 4, mezzo), allunga(4, 11, manca + 40 - mezzo)
    w = np.linspace(0, 1, 40)[None, :, None]
    legno = np.concatenate([dx[:, :-40], dx[:, -40:] * (1 - w) + sx[:, :40] * w, sx[:, 40:]], 1)
    modulo = attacca(piatto, legno)                           # lungo campata + sf: la coda sfuma nel modulo dopo
    w = np.linspace(0, 1, sf)[None, :, None]
    testa = modulo[:, campata:campata + sf] * (1 - w) + modulo[:, :sf] * w
    modulo = np.concatenate([testa, modulo[:, sf:campata]], 1)
    giro = np.tile(modulo, (1, sonagli, 1))
    centro = 1180 - 1068                                      # il centro del sonaglio dentro il modulo
    giro = np.roll(giro, GIRO // 2 - centro, 1)               # un sonaglio esatto in alto

    # i due nastri del logo, fra un sonaglio e l'altro, in alto a sinistra e in alto a destra
    for a, b, gradi in ((1268, 1342, -22.5), (1004, 1074, 67.5)):
        n = p[:, a:b]
        k = int(GIRO / 2 + gradi / 360 * GIRO - (b - a) / 2)
        w = np.minimum(1, np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / 8)[None, :, None]
        giro[:, k:k + b - a] = giro[:, k:k + b - a] * (1 - w) + n * w

    # di nuovo in tondo, disegnato grande il doppio e rimpicciolito
    n = lato * 2
    k = (R1 - 3) / (n / 2)
    y, x = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    rr = np.hypot(x, y) * k
    col = ((np.arctan2(x, -y) - np.pi) % (2 * np.pi)) / (2 * np.pi) * GIRO
    righe = (R1 - rr) / PASSO
    e = np.stack([nd.map_coordinates(giro[..., c], [righe, col], order=1, mode="grid-wrap") for c in range(4)], -1)
    e[(rr > R1 - 1) | (rr < R0 + 1)] = 0
    e = e.reshape(lato, 2, lato, 2, 4).mean((1, 3))
    isole, _ = nd.label(e[..., 3] > 0.02)                     # via i puntini staccati
    e[isole != np.bincount(isole[isole > 0]).argmax()] = 0
    a = e[..., 3:]
    fuori = np.concatenate([np.where(a > 1e-4, e[..., :3] / np.maximum(a, 1e-4), 0.08), a], -1)
    dentro = (R - 40) / (R1 - 3)                               # il filo interno del legno: fin qui arriva la mappa
    Image.fromarray((np.clip(fuori, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, "tamburello.png"))
    print(f"tamburello.png {lato}x{lato}; la mappa arriva a {dentro:.3f} del raggio dell'immagine")


# ---------------------------------------------------------------- lettere scolpite

CORPO = 132            # pixel per em nel foglio
CONTORNO = 7           # quanto esce il bordo nero, in pixel del foglio
SOPRA = 3              # il foglio si calcola tre volte più grande


def rilievo(m, corpo):
    """Lettera chiara (da tingere) dal suo stampo: smusso con la luce da in alto a sinistra, chiara sopra e più scura sotto."""
    d = nd.distance_transform_edt(m > 0.5) - nd.distance_transform_edt(m <= 0.5)
    d = nd.gaussian_filter(d, corpo * 0.015)                   # senza, i bordi in diagonale vengono a scalini
    smusso = corpo * 0.036
    h = np.clip(d / smusso, 0, 1)
    h = nd.gaussian_filter(h, corpo * 0.004)
    gy, gx = np.gradient(h * smusso)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    luce = (gx * 0.45 + gy * 0.80 + 0.42) * nz / 0.42          # 1 sul piano
    return np.clip(luce, 0.50, 1.55)


def scritte(ttf=None, dove=HUD):
    from fontTools.ttLib import TTFont
    ttf = ttf or os.path.join(HUD, "SalentoTufo.ttf")
    f = TTFont(ttf)
    cmap, em = f.getBestCmap(), f["head"].unitsPerEm
    c0 = CORPO * SOPRA
    font = ImageFont.truetype(ttf, c0, layout_engine=ImageFont.Layout.BASIC)
    alto = 700 / em
    bordo = CONTORNO + 2
    fette = []
    seme = np.random.default_rng(7)
    grana = nd.gaussian_filter(seme.normal(size=(c0 * 2, c0 * 2)), 2.2)
    grana /= grana.std()
    macchie = nd.gaussian_filter(seme.normal(size=(c0 * 2, c0 * 2)), 26)
    macchie /= macchie.std()
    onda = np.interp(np.arange(c0 * 2), np.linspace(0, c0 * 2, 26), seme.uniform(-1, 1, 26))
    for cod in sorted(cmap):
        ch = chr(cod)
        x0, y0, x1, y1 = font.getbbox(ch, anchor="ls")
        largo = f["hmtx"][cmap[cod]][0] / em
        if x1 <= x0 or not ch.strip():
            fette.append((ch, largo, None, 0, 0))
            continue
        b = bordo * SOPRA
        w = -(-(x1 - x0 + 2 * b) // SOPRA) * SOPRA
        h = -(-(y1 - y0 + 2 * b) // SOPRA) * SOPRA
        st = Image.new("L", (w, h))
        ImageDraw.Draw(st).text((b - x0, b - y0), ch, font=font, fill=255, anchor="ls")
        m = np.asarray(st, np.float32) / 255
        yy = (np.arange(h) - (b - y0)) / -c0 / alto            # 0 al piede, 1 in cima alla maiuscola
        yy = np.repeat(yy[:, None], w, 1)
        taglio = 0.47 + 0.030 * onda[(np.arange(w) + cod * 37) % len(onda)][None, :]
        tono = 0.80 + 0.13 * np.clip(yy, 0, 1.2) + 0.085 / (1 + np.exp(-(yy - taglio) * 60))
        ty, tx = (cod * 53) % (c0 // 2), (cod * 97) % (c0 // 2)
        g, mc = grana[ty:ty + h, tx:tx + w], macchie[ty:ty + h, tx:tx + w]
        v = rilievo(m, c0) * tono * (1 + 0.018 * g + 0.028 * mc)
        nero = np.clip((CONTORNO * SOPRA + 0.5 - nd.distance_transform_edt(m < 0.5)), 0, 1)
        rid = lambda q: q.reshape(h // SOPRA, SOPRA, w // SOPRA, SOPRA).mean((1, 3))
        am = rid(m)
        vv = rid(np.clip(v, 0, 1.0) * m) / np.maximum(am, 1e-3)
        # canali: rosso = luce della lettera, verde = lettera, blu = contorno
        fette.append((ch, largo, np.stack([np.where(am > 0, vv, 0.7), am, rid(nero)], -1), (x0 - b) / c0, (-y0 + b) / c0))

    lato, pos, x, y, riga = 1024, {}, 1, 1, 0
    for ch, _, im, _, _ in sorted((q for q in fette if q[2] is not None), key=lambda q: -q[2].shape[0]):
        h, w = im.shape[:2]
        if x + w + 1 > lato: x, y, riga = 1, y + riga + 1, 0
        pos[ch] = (x, y); x += w + 1; riga = max(riga, h)
    alta = 256
    while alta < y + riga + 1: alta += 128
    # due fogli affiancati in altezza: sopra il contorno, sotto la lettera
    tela = np.zeros((alta * 2, lato, 4), np.float32)
    tela[..., :3] = 1
    voci = []
    for ch, largo, im, sx, sy in fette:
        v = {"c": ord(ch), "a": round(largo, 4)}
        if im is not None:
            (px, py), (h, w) = pos[ch], im.shape[:2]
            tela[py:py + h, px:px + w, 3] = im[..., 2]
            tela[alta + py:alta + py + h, px:px + w, :3] = im[..., :1]
            tela[alta + py:alta + py + h, px:px + w, 3] = im[..., 1]
            v.update(x=px, y=py, w=w, h=h, sx=round(sx, 4), sy=round(sy, 4))
        voci.append(v)
    Image.fromarray((np.clip(tela, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(dove, "scritte.png"), optimize=True)
    from genera_carattere import COPPIE
    coppie = []
    for (a, b), v in COPPIE.items():
        for p in sorted({a, a.lower()}):
            for q in sorted({b, b.lower()}):
                if ord(p) in cmap and ord(q) in cmap and v: coppie.append({"c": p + q, "v": round((v if p.isupper() else v * .86) / em, 4)})
    json.dump({"corpo": CORPO, "alto": alto, "larga": lato, "alta": alta, "contorno": CONTORNO / CORPO, "lettere": voci, "coppie": coppie},
              open(os.path.join(dove, "scritte.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, separators=(",", ":"))
    print(f"scritte.png {lato}x{alta * 2}, {len(voci)} caratteri, {len(coppie)} coppie")


# ---------------------------------------------------------------- armi

FOTO = os.path.join(QUI, "sorgenti", "hud", "armi")
ARMI = {0: "pugno", 336: "mazza", 346: "pistola", 350: "doppietta", 352: "mitraglietta", 357: "fucile"}
GRADI = {336: 38, 346: 10, 350: 24, 352: 8, 357: 28}


def pugno(foto):
    """La mano del modello è grigia: girata, tagliata al polso e tinta di pelle tenendo le sue ombre."""
    im = Image.open(foto).convert("RGBA")
    im = im.crop(im.getbbox()).transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).rotate(20, Image.BICUBIC, expand=True)
    im = im.crop(im.getbbox())
    im = im.crop((int(im.width * .10), 0, im.width, int(im.height * .86)))
    a = np.asarray(im, np.float32) / 255
    l, al = a[..., :3] @ np.array([.3, .59, .11]), a[..., 3]
    sfocata = nd.gaussian_filter(l * al, 14) / np.maximum(nd.gaussian_filter(al, 14), 1e-3)
    lo, hi = np.percentile(l[al > .9], [2, 98])
    l, sfocata = (np.clip((q - lo) / (hi - lo), 0, 1) for q in (l, sfocata))
    l = np.clip(l + 1.1 * (l - sfocata), 0, 1)
    pelle = ((.20, .50, .74, .90, 1), (.08, .25, .45, .62, .80), (.05, .14, .28, .44, .62))
    o = np.stack([np.interp(l, (0, .25, .5, .75, 1), c) for c in pelle] + [al], -1)
    Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(os.path.join(FOTO, "pugno.png"))


def armi(cartella=None, lato=256):
    cartella = cartella or FOTO
    for ident, nome in ARMI.items():
        im = Image.open(os.path.join(cartella, nome + ".png")).convert("RGBA")
        p = np.asarray(im, np.float32) / 255
        p[..., :3] *= p[..., 3:]
        im = Image.fromarray((p * 255).astype(np.uint8))
        if ident in GRADI: im = im.rotate(GRADI[ident], Image.BICUBIC, expand=True)
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
        dentro = lato - 26
        k = dentro / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        p = np.zeros((lato, lato, 4), np.float32)
        y, x = (lato - im.height) // 2, (lato - im.width) // 2
        p[y:y + im.height, x:x + im.width] = np.asarray(im, np.float32) / 255
        a = np.clip(p[..., 3], 0, 1)
        rgb = np.where(a[..., None] > 1e-3, p[..., :3] / np.maximum(a[..., None], 1e-3), 0)
        # disegno più netto: ombre alzate, contrasto e colore, come i dipinti del logo
        lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
        l2 = np.clip(lum, 0, 1) ** 0.62 * 0.90 + 0.16 if ident else lum
        l2 = l2 + (0.55 if ident else 0.2) * (l2 - nd.gaussian_filter(l2 * a, 7) / np.maximum(nd.gaussian_filter(a, 7), 1e-3))
        rgb = np.clip((rgb - lum[..., None]) * (1.0 if ident == 0 else 1.12) + lum[..., None], 0, 1) * (l2 / np.maximum(lum, 0.02))[..., None]
        rgb = np.clip(rgb, 0, 1)
        d = nd.distance_transform_edt(a < 0.5)
        nero = np.clip(7.5 - d, 0, 1)
        e = np.zeros_like(p)
        e[..., :3] = rgb * a[..., None] + np.array([0.05, 0.035, 0.03]) * (1 - a[..., None])
        e[..., 3] = np.maximum(nero, a)
        Image.fromarray((np.clip(e, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, f"arma_{ident}.png"), optimize=True)
        print(f"arma_{ident}.png", nome)


if __name__ == "__main__":
    sys.path.insert(0, QUI)
    cosa = sys.argv[1] if len(sys.argv) > 1 else ""
    if cosa in ("tamburello", "tutto"): tamburello()
    if cosa in ("scritte", "tutto"): scritte()
    if cosa in ("armi", "tutto"): armi()
    if cosa == "pugno": pugno(sys.argv[2])
    if cosa not in ("tamburello", "scritte", "armi", "tutto", "pugno"): print(__doc__)
