#!/usr/bin/env python3
"""I loghi delle radio per la ruota: smalto e cromo come gli stemmi delle marche (Tools/stemmi.py), figure in rilievo.

Scrive Assets/Salento/Resources/Salento/Hud/radio_<nome>.png (256 px, sfondo trasparente).
Il tamburello di Radio Norma è quello del logo del gioco; le altre figure vengono da Tools/sorgenti/hud/radio (LEGGIMI.md).

Uso:  python3 Tools/stemmi_radio.py [nome...]                    tutti, o solo quelli scritti (norma grecia teleramo eden spenta)
      python3 Tools/stemmi_radio.py --prova <cartella> [nome...]  a 768 px in un'altra cartella, senza toccare il gioco
Serve: pip install numpy pillow scipy fonttools
"""
import sys

from genera_hud import HUD, _sagoma
from stemmi import *

L, C, CREMA = 1200, 600, (.93, .87, .72)
SCURO = (.085, .070, .065)


def fondo(colore, seme):
    """Cornice di cromo, corona di smalto colorato per il nome, e la sagoma del campo in mezzo."""
    t = Tela(L, L)
    i = cornice(t, t.ovale(C, C, 590, 590), 46, seme)
    t.metti(i, smalto(t, i, colore, seme))
    crepe(t, i, 170, seme + 2)
    return t, t.ovale(C, C, 372, 372)


def campo(t, m, colore, seme):
    pezzo(t, allarga(m, 13), 9, ombra=(0, 6, 8, .4))
    t.metti(m, smalto(t, m, colore, seme, .32, .08), contatto=.25)


def nome(t, sopra, sotto, carattere, corpo=150, colore=CREMA, passo=1.5, peso=None, giu=0):
    """Il nome lungo la corona: sopra dritto, sotto rovesciato perché si legga."""
    def posa(m, seme):
        m = allarga(m, 2)
        t.metti(m, smalto(t, m, colore, seme, .05, .04), (4, 7, 6, .6), .45)
    posa(t.arco(sopra, corpo, C, C, 457, passo, peso, carattere), 5)
    if sotto:
        f = ImageFont.truetype(os.path.join(CARATTERI, carattere), int(corpo * 1.4))
        if peso: f.set_variation_by_axes([peso])
        larghi, alto = [f.getlength(c) * passo * .97 for c in sotto], f.getbbox("E", anchor="ms")
        a, o = sum(larghi) / 2, np.zeros((L, L), np.uint8)
        for c, w in zip(sotto, larghi):
            g = Image.new("L", (L, L))
            ImageDraw.Draw(g).text((C, C + 457 + giu + (alto[3] - alto[1]) / 2), c, font=f, fill=255, anchor="ms")
            o = np.maximum(o, np.asarray(g.rotate(-math.degrees((a - w / 2) / 457), center=(C, C), resample=Image.BICUBIC)))
            a -= w
        posa(o > 127, 6)


def figura(t, quale, lato, cx, cy):
    """Una sagoma di game-icons.net, larga (o alta) `lato`."""
    m = _sagoma(quale, 1024, "radio")
    ys, xs = np.nonzero(m)
    im = Image.fromarray((m[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255).astype(np.uint8))
    k = lato / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    o = Image.new("L", (L, L))
    o.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    return np.asarray(o) > 127


def smaltata(t, m, colore, seme=7, bordo=10):
    """Figura di smalto con l'orlo scuro e un po' di luce sulla gobba."""
    t.metti(allarga(m, bordo), tinta(t, SCURO), (6, 10, 8, .5), .3)
    luce = .26 * np.clip(rilievo(m, "gonfio", 30, .8, 4) @ RIFLESSO, 0, 1)**12
    t.metti(m, smalto(t, m, colore, seme, .12, .05) + luce[..., None])


def norma():
    t, m = fondo((.66, .085, .070), 3)
    nome(t, "RADIO", "NORMA", "AlfaSlabOne.ttf", 126)
    t._ombra(m, 0, 10, 14, .75)
    # il tamburello del logo, con la sua pelle
    pelle = np.asarray(Image.open(os.path.join(HUD, "motivi.png")).convert("RGBA").crop((0, 0, 320, 320)).resize((610, 610), Image.LANCZOS), np.float32) / 255
    anello = np.asarray(Image.open(os.path.join(HUD, "tamburello.png")).convert("RGBA").resize((790, 790), Image.LANCZOS), np.float32) / 255
    for im in (pelle, anello):
        q = C - im.shape[0] // 2
        z = slice(q, q + im.shape[0])
        t.c[z, z] = t.c[z, z] * (1 - im[..., 3:]) + im[..., :3] * im[..., 3:]
    n = t.testo("N", 210, C, C, carattere="Rye.ttf", peso=None)
    t.metti(allarga(n, 9), tinta(t, (.17, .04, .03)), (4, 6, 5, .4))
    t.metti(n, smalto(t, n, (.70, .10, .07), 8, .1, .04))
    return t


def grecia():
    t, m = fondo((.075, .235, .52), 4)
    campo(t, m, (.88, .90, .92), 5)
    raggi = m & (np.cos(np.arctan2(t.Y - C - 30, t.X - C) * 14) > 0)
    t.metti(raggi, smalto(t, m, (.16, .47, .78), 6, .28, .08))
    sole = t.ovale(C, C + 30, 190, 190)
    smaltata(t, sole, (.95, .74, .20), 6, 8)
    smaltata(t, figura(t, "microfono", 540, C, C + 14), (.26, .25, .27), 9, 13)
    nome(t, "RADIO", "GRECÌA", "ArchivoBlack.ttf", 112, passo=1.6, giu=10)
    return t


def teleramo():
    t, m = fondo((.60, .070, .085), 6)
    nome(t, "TELERAMO", "FM", "Oswald.ttf", 122, (.96, .78, .24), 1.45, 700)
    campo(t, m, (.95, .73, .18), 7)
    smaltata(t, figura(t, "ulivo", 560, C + 26, C - 10), (.33, .47, .16), 8, 11)
    palla = t.ovale(C - 62, C + 66, 205, 205)
    t.metti(allarga(palla, 12), tinta(t, SCURO), (6, 10, 9, .55), .4)
    t.metti(palla, smalto(t, palla, (.55, .06, .07), 9, .25, .08))
    toppe = figura(t, "pallone", 398, C - 62, C + 66) & palla
    luce = .20 * np.clip(rilievo(palla, "gonfio", 190, 1., 12) @ RIFLESSO, 0, 1)**10
    t.metti(toppe, smalto(t, palla, (.95, .76, .22), 10, .25, .06) + luce[..., None])
    return t


def eden():
    t, m = fondo((.085, .085, .080), 7)
    nome(t, "RADIO", "EDEN", "Bungee.ttf", 128, (.96, .77, .20))
    campo(t, m, (.95, .74, .16), 8)
    for sopra, colore in ((True, (.14, .47, .20)), (False, (.75, .10, .08))):
        fascia = m & ((t.Y < C - 118) if sopra else (t.Y > C + 118))
        t.metti(fascia, smalto(t, m, colore, 8, .32, .08))
    smaltata(t, figura(t, "palma", 610, C + 6, C + 6), (.11, .10, .095), 9, 9)
    return t


def spenta():
    t, m = fondo((.20, .185, .175), 8)
    nome(t, "SPENTA", None, "Oswald.ttf", 120, (.70, .67, .62), 1.8, 600)
    campo(t, m, (.10, .092, .088), 9)
    smaltata(t, figura(t, "spenta", 500, C, C), (.74, .71, .66), 9, 9)
    return t


LOGHI = {f.__name__: f for f in (norma, grecia, teleramo, eden, spenta)}

if __name__ == "__main__":
    arg, cartella, lato = sys.argv[1:], HUD, 256
    if arg[:1] == ["--prova"]:
        cartella, lato, arg = arg[1], 768, arg[2:]
        os.makedirs(cartella, exist_ok=True)
    for q in arg or LOGHI:
        salva(LOGHI[q](), "radio_" + q, [cartella], lato)
