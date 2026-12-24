#!/usr/bin/env python3
"""
Vestiti dei personaggi di Casarano (missione «Due scarpe sinistre»), dalle texture Rocketbox (MIT) che il gioco ha già:

    python3 Tools/casarano_vestiti.py

- bandista_tex, capubanda_tex: divisa da banda (giacca con gli alamari d'oro, guanti bianchi, lira sul berretto), dalla divisa del
  carabiniere (m172). Bandoliera, bande rosse, alamari e fiamma spariscono.
- calzolaio_tore_tex, calzolaio_carminu_tex: i due gemelli hanno lo stesso corpo (m009) e cambiano grembiule e camicia.
In gioco le mette il campo "texture" di personaggi.json, come per gli avieri e la sposa.
"""
import os
import random
import re

import numpy as np
from PIL import Image, ImageDraw

from avieri_divisa import QUI, allarga, pieghe, sfoca

ORO, CAMICIA, GUANTI = (208, 166, 74), (226, 224, 216), (228, 226, 220)
BANDE = {"bandista_tex": ((120, 28, 40), (34, 36, 48)), "capubanda_tex": ((226, 221, 208), (34, 36, 48))}
GEMELLI = {"calzolaio_tore_tex": ((112, 70, 40), (205, 196, 176)), "calzolaio_carminu_tex": ((58, 70, 92), (138, 48, 42))}


def scrivi(cartella, da, nome, a):
    os.makedirs(os.path.join(QUI, cartella), exist_ok=True)
    png = os.path.join(QUI, cartella, nome)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(png, optimize=True)
    for out, modello in ((png, os.path.join(QUI, da, nome)), (os.path.join(QUI, cartella), os.path.join(QUI, da))):
        if not os.path.exists(out + ".meta"):
            guid = "%032x" % random.Random("casarano/" + os.path.relpath(out, QUI)).getrandbits(128)
            testo = open(modello + ".meta", encoding="utf-8").read()
            open(out + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))
    print("scritto", os.path.relpath(png))


def apri(cartella, nome):
    a = np.asarray(Image.open(os.path.join(QUI, cartella, nome)).convert("RGB"), float)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]] * 512 / a.shape[0]
    return a, x, y


def disegno(L, forma):
    im = Image.new("L", (L * 4, L * 4))
    forma(ImageDraw.Draw(im), L * 4 / 512)
    return np.asarray(im.resize((L, L), Image.LANCZOS), float)[..., None] / 255


def oro_corpo(d, k):
    for x0, x1 in ((151, 182), (339, 370)):                                 # controspalline
        d.rectangle([x0 * k, 253 * k, x1 * k, 267 * k], fill=255)
    for y in range(292, 392, 14):                                            # alamari sul petto, coi bottoni
        for x0, x1 in ((226, 247), (273, 294)):
            d.line([x0 * k, y * k, x1 * k, y * k], fill=255, width=int(2.4 * k))
            for x in (x0, x1):
                d.ellipse([(x - 2.4) * k, (y - 2.4) * k, (x + 2.4) * k, (y + 2.4) * k], fill=255)
    for x0, x1 in ((0, 140), (372, 512)):                                    # polsi
        d.rectangle([x0 * k, 404 * k, x1 * k, 408 * k], fill=255)
        d.rectangle([x0 * k, 411 * k, x1 * k, 412.5 * k], fill=255)


def oro_berretto(d, k):
    for y in (471, 493.5):
        d.line([184 * k, y * k, 501 * k, y * k], fill=255, width=int(2.2 * k))
    cx, cy = 259, 409                                                        # la lira
    d.arc([(cx - 11) * k, (cy - 16) * k, (cx + 11) * k, (cy + 13) * k], -30, 210, fill=255, width=int(3 * k))
    d.line([(cx - 10) * k, (cy - 9) * k, (cx + 10) * k, (cy - 9) * k], fill=255, width=int(2 * k))
    d.line([(cx - 8) * k, (cy + 15) * k, (cx + 8) * k, (cy + 15) * k], fill=255, width=int(3 * k))
    for x in (-4, 0, 4):
        d.line([(cx + x) * k, (cy - 9) * k, (cx + x) * k, (cy + 11) * k], fill=255, width=int(1.2 * k))


def visiera(d, k):
    punti = [(1190, 180), (1250, 290), (1330, 360), (1400, 395), (1480, 412), (1560, 405), (1640, 370), (1720, 300), (1790, 200), (1700, 170), (1480, 235), (1250, 170)]
    d.polygon([(((x - 1200) / 3.614 + 180) * k, (y / 3.614 + 280) * k) for x, y in punti], fill=255)


def banda(cartella, giacca, calzoni):
    da = "carabiniere_03_tex"
    a, x, y = apri(da, "m172_body_color.png")
    L = a.shape[0]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    rosso = (r > 80) & (r > 1.6 * g)
    striscia = rosso & (y < 218) & ((x < 150) | (x > 362))
    collo = ((x > 220) & (x < 304) & (y > 200) & (y < 274)) | ((x > 160) & (x < 352) & (y > 394) & (y < 452))
    camicia = collo & ((a.max(2) > 46) | rosso) & ~((x > 284) & (y > 246) & (y < 274))
    cravatta = (x > 246) & (x < 272) & (y > 209) & (y < 295) & ~camicia
    mani = (y > 424) & ((x < 128) | (x > 384))
    scarpe = (y > 436) & (x > 104) & (x < 392) & ~collo
    scarpe |= (y > 370) & (y < 442) & (((x > 124) & (x < 156)) | ((x > 356) & (x < 389)))   # le suole
    gambe = (y < 226) & ((x < 146) | (x > 366))
    ombra = pieghe(a, allarga((a.min(2) > 84) | rosso, 5))[..., None]
    out = np.where(gambe[..., None], calzoni, giacca) * ombra
    out[cravatta | scarpe] = (a * .9 + 6)[cravatta | scarpe]
    luce = np.clip(sfoca(np.where(rosso, 150, a.mean(2)), 3) / 170, .72, 1)[..., None]
    out[camicia] = (np.ones_like(a) * CAMICIA * luce)[camicia]
    out[mani] = (np.ones_like(a) * GUANTI * np.clip((a.mean(2) + 40) / (sfoca(a.mean(2), 6) + 40), .7, 1.12)[..., None])[mani]
    out[striscia] = (np.ones_like(a) * ORO * np.clip(r / 200, .75, 1.1)[..., None])[striscia]
    m = disegno(L, oro_corpo) * ~(camicia | cravatta | mani)[..., None]
    scrivi(cartella, da, "m172_body_color.png", out * (1 - m) + np.asarray(ORO) * m)

    a, x, y = apri(da, "m172_head_color.png")
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pelle = (r > 100) & (r - b > 34) & (g > .5 * r)
    bocca_occhi = ((x < 108) & (y > 300)) | ((x > 98) & (x < 206) & (y > 428))
    stoffa = (y > 262) & ~allarga(pelle, 5) & ~bocca_occhi & ~((y < 335) & (x > 45) & (x < 465) & (y < 268))
    ombra = pieghe(a, allarga(((a.min(2) > 84) | ((r > 80) & (r > 1.6 * g))) & stoffa, 5))[..., None]
    fascia = (y > 466) & (y < 498)
    tinta = np.where(fascia[..., None], np.asarray(calzoni), np.asarray(giacca))
    sotto = ((y > 443) & (y < 466) & (x < 360))                              # soggolo di pelle nera coi bottoni
    k = disegno(a.shape[0], visiera) * stoffa[..., None]
    out = np.where((stoffa & ~sotto)[..., None], tinta * ombra, a)
    out = out * (1 - k) + (a * .8 + 4) * k
    m = disegno(a.shape[0], oro_berretto)
    scrivi(cartella, da, "m172_head_color.png", out * (1 - m) + np.asarray(ORO) * m)


def calzolaio(cartella, grembiule, camicia):
    da = "pescatore_01_tex"
    a, x, y = apri(da, "m009_body_color.png")
    r, g, b, l = a[..., 0], a[..., 1], a[..., 2], a.mean(2)
    pelle_scarpe = (y > 424) & ((x < 220) | (x > 326))
    gilet = (x > 143) & (x < 370) & (y < 392) & (r - b > 26) & (r > 92) & ~pelle_scarpe
    gilet |= (x > 160) & (x < 352) & (y < 384) & (r > g) & (r - b > 16) & (l > 60)
    maglia = (g >= r - 1) & (g > b + 4) & (l > 14) & ~pelle_scarpe
    maniche = ((x < 146) | (x > 366)) & (y > 222) & (y < 426)                 # anche le pieghe scure
    maglia |= allarga(maglia, 9) & maniche & ~gilet
    out = a.copy()
    for zona, colore, medio in ((gilet, grembiule, 168.), (maglia, camicia, 46.)):
        k = np.clip(l / medio, .35, 1.25)[..., None] if zona is gilet else np.clip(.62 + .4 * l / medio, .6, 1.12)[..., None]
        s = sfoca(np.repeat(zona[..., None] * 255., 3, 2), .8)[..., :1] / 255
        out = out * (1 - s) + np.asarray(colore) * k * s
    scrivi(cartella, da, "m009_body_color.png", out)


if __name__ == "__main__":
    for nome, colori in BANDE.items():
        banda(nome, *colori)
    for nome, colori in GEMELLI.items():
        calzolaio(nome, *colori)
