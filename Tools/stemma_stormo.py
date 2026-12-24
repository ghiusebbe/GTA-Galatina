#!/usr/bin/env python3
"""Lo stemma del 69° Stormo di Galatina (inventato): il dodo, l'uccello che non vola, con la serietà di un distintivo vero.

Il dodo è la tavola di F. W. Frohawk (1905, pubblico dominio), ritagliata in Tools/sorgenti/stemmi/dodo.png; anello, metallo e
smalti sono quelli di Tools/stemmi.py. Scrive in Tools/sorgenti/aeroporto/:
  stemma_69.png           512 px, con la scritta attorno: torre e monumento
  stemma_69_piccolo.png   256 px, senza scritta e col dodo più grande: dove resta sotto i 60 px (coda del jet, cartelli)
Poi `python3 Tools/modelli/aeroporto.py` li mette sui modelli della base.

Uso:  python3 Tools/stemma_stormo.py [--prova <cartella>]        (circa 10 secondi)
Serve: pip install numpy pillow scipy
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from stemmi import CARATTERI, ORO, SAGOME, Tela, allarga, metallo, pezzo, rilievo, salva, sfoca, smalto, tinta

USCITA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sorgenti", "aeroporto")
L, C = 1000, 500
BLU, SCURO = (.06, .11, .25), (.05, .055, .075)


def tondo(t, r):
    return t.ovale(C, C, r, r)


def giro(t, testo, corpo, raggio, passo=1.0, sotto=False, peso=500):
    """Scritta lungo il cerchio dello stemma, in alto o in basso (sempre dritta per chi legge)."""
    f = ImageFont.truetype(os.path.join(CARATTERI, "Oswald.ttf"), corpo)
    f.set_variation_by_axes([peso])
    larghi = [f.getlength(c) * passo for c in testo]
    q = f.getbbox("E", anchor="ms")
    mezzo, a, o = (q[3] - q[1]) / 2, -sum(larghi) / 2, np.zeros((t.H, t.W), np.uint8)
    for c, w in zip(testo, larghi):
        g = Image.new("L", (t.W, t.H))
        ImageDraw.Draw(g).text((C, C + (raggio if sotto else -raggio) + mezzo), c, font=f, fill=255, anchor="ms")
        gradi = math.degrees((a + w / 2) / raggio) * (1 if sotto else -1)
        o = np.maximum(o, np.asarray(g.rotate(gradi, center=(C, C), resample=Image.BICUBIC)))
        a += w
    return o > 127


def campo(t, r):
    """Il cielo dello stemma: azzurro chiaro, quasi bianco in basso, così il dodo scuro stacca anche da lontano."""
    m = tondo(t, r)
    k = np.clip((t.Y - (C - r)) / (2 * r), 0, 1)[..., None]
    ombra = 1 - .16 * np.exp(-(r - np.hypot(t.X - C, t.Y - C)).clip(0) / 14)[..., None]                      # più scuro contro la cornice
    c = ombra * (np.array([.40, .62, .80]) * (1 - k) + np.array([.86, .91, .92]) * k)
    t.metti(m, c.astype(np.float32), contatto=.3)


def dodo(t, larg, cx, cy, luce=1.0):
    """Il dodo dipinto, con un'ombra leggera e un filo scuro sul contorno. `luce` schiarisce le piume per le misure piccole."""
    im = Image.open(os.path.join(SAGOME, "dodo.png"))
    a = np.asarray(im).astype(np.float32) / 255
    a = Image.fromarray((np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]) * 255).round().astype(np.uint8), "RGBA")     # niente aloni riducendo
    a = a.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    o = Image.new("RGBA", (t.W, t.H))
    o.paste(a, (round(cx - a.width / 2), round(cy - a.height / 2)))
    o = np.asarray(o).astype(np.float32) / 255
    m = o[..., 3] > .5
    t._ombra(m, 5, 9, 9, .38)
    t.metti(allarga(m, larg * .0035), tinta(t, SCURO))
    rgb = o[..., :3]
    fine = rgb - np.dstack([sfoca(rgb[..., i], 2.5) for i in range(3)])
    rgb = np.clip(rgb**(1 / luce) + fine * .5, 0, 1) * (o[..., 3:] > .002)
    t.c = t.c * (1 - o[..., 3:]) + rgb * np.where(luce > 1, o[..., 3:], 1)


def grande():
    t = Tela(L, L)
    t.metti(tondo(t, 494), metallo(t, rilievo(tondo(t, 494), "tondo", 11, .85, 4), ORO, .42))
    t.metti(tondo(t, 479), tinta(t, SCURO))
    t.metti(tondo(t, 475), smalto(t, tondo(t, 475), BLU, 3, .20, .06))
    for q in (giro(t, "69° STORMO", 112, 412, 1.20, peso=600), giro(t, "GALATINA", 98, 412, 1.30, True, 600)):
        pezzo(t, allarga(q, 1), 5, ORO, .8, morbido=1.6, piano=.44, ombra=(2, 4, 3, .5))
    for s in (-1, 1):                                                                  # due stelle fra le scritte
        a = [(C + s * 408 + r * math.sin(k * math.pi / 5), C + 92 - r * math.cos(k * math.pi / 5)) for k in range(10) for r in ((22, 8.8)[k % 2],)]
        pezzo(t, t.poli(a), 9, ORO, .9, "scalpello", 1.0, .44, ombra=(2, 3, 3, .5))
    t.metti(tondo(t, 352), metallo(t, rilievo(tondo(t, 352), "tondo", 8, .85, 3), ORO, .42), (0, 3, 5, .4))
    t.metti(tondo(t, 341), tinta(t, SCURO))
    campo(t, 338)
    dodo(t, 612, C + 6, C + 6, 1.10)
    return t


def piccolo():
    t = Tela(L, L)
    t.metti(tondo(t, 494), smalto(t, tondo(t, 494), (.86, .66, .20), 3, .10, .04))
    t.metti(tondo(t, 446), tinta(t, BLU))
    campo(t, 420)
    dodo(t, 800, C + 8, C + 8, 1.18)
    return t


def fai(quale, nome, dove, lato):
    salva(globals()[quale](), nome, [dove], lato)


if __name__ == "__main__":
    prova = sys.argv[1:2] == ["--prova"]
    dove = sys.argv[2] if prova else USCITA
    os.makedirs(dove, exist_ok=True)
    with Pool(2) as p:
        p.starmap(fai, [("grande", "stemma_69", dove, 1000 if prova else 512), ("piccolo", "stemma_69_piccolo", dove, 1000 if prova else 256)])
