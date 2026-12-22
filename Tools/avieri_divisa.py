#!/usr/bin/env python3
"""
Mimetica degli avieri di guardia all'aeroporto di Galatina, dalle texture del carabiniere (Rocketbox m172, MIT):

    python3 Tools/avieri_divisa.py

Scrive Resources/Salento/Personaggi/aviere_tex/ con gli stessi nomi delle texture di partenza: in gioco il personaggio con
"texture": "Salento/Personaggi/aviere_tex" (personaggi.json) usa quelle al posto delle sue (CharacterRandomizer). Restano le
pieghe del tessuto; spariscono bandoliera, bande rosse, alamari e fiamma. Le mani diventano guanti: vanno bene con ogni viso.
"""
import os
import random
import re

import numpy as np
from PIL import Image, ImageFilter

QUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento", "Personaggi")
DA, OUT = os.path.join(QUI, "carabiniere_01_tex"), os.path.join(QUI, "aviere_tex")
VERDE, MARRONE, SABBIA, SCURO = (84, 89, 62), (92, 72, 48), (148, 134, 92), (46, 50, 36)


def macchie(L, celle, seme):
    r = np.random.default_rng(seme).random((celle, celle))
    a = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((L, L), Image.BICUBIC), float) / 255
    return a


def mimetica(L):
    a = np.ones((L, L, 3)) * VERDE
    for colore, celle, seme, soglia in ((SABBIA, 26, 1, .66), (MARRONE, 22, 2, .62), (SCURO, 34, 3, .72)):
        a[macchie(L, celle, seme) * .7 + macchie(L, celle * 3, seme + 9) * .3 > soglia] = colore
    return a


def sfoca(a, r):
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float)


def allarga(m, n):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(n))) > 127


def pieghe(rgb, disegni):
    """Ombre e luci del tessuto (1 = piatto); dove c'erano disegni colorati si riempie col grigio attorno."""
    l = rgb.mean(2)
    fondo = np.where(disegni, 0, l)
    peso = sfoca((~disegni) * 255.0, 9) / 255
    vicino = sfoca(fondo, 9) / np.maximum(peso, .02)
    l = np.where(disegni, vicino, l)
    return np.clip((l + 14) / (sfoca(l, 14) + 14), .55, 1.5)


def meta(png, modello):
    if os.path.exists(png + ".meta"):
        return
    testo = open(modello + ".meta", encoding="utf-8").read()
    guid = "%032x" % random.Random("aviere/" + os.path.basename(png)).getrandbits(128)
    open(png + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def main():
    os.makedirs(OUT, exist_ok=True)
    for nome in ("m172_body_color.png", "m172_head_color.png"):
        im = Image.open(os.path.join(DA, nome)).convert("RGB")
        L = im.width
        k = L / 512
        a = np.asarray(im, float)
        y, x = np.mgrid[0:L, 0:L] / k
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        chiaro, rosso = a.min(2) > 84, (r > 80) & (r > 1.6 * g)
        pelle = (r > 100) & (r - b > 34) & (g > .5 * r)
        if "body" in nome:
            mani = (y > 424) & ((x < 128) | (x > 384))
            stivali = (y > 436) & (((x > 104) & (x < 220)) | ((x > 326) & (x < 392))) & ~pelle
            stoffa = ~mani & ~stivali
            disegni = allarga((chiaro | rosso) & stoffa, 5)
        else:
            mani = stivali = np.zeros((L, L), bool)
            bocca_occhi = ((x < 108) & (y > 300)) | ((x > 98) & (x < 206) & (y > 428))
            stoffa = (y > 262) & ~allarga(pelle, 5) & ~bocca_occhi & (a.max(2) >= 0)
            stoffa &= ~((y < 335) & (pelle | ((x > 45) & (x < 465) & (y < 268))))
            disegni = allarga((chiaro | rosso) & stoffa, 5)
        ombra = pieghe(a, disegni)[..., None]
        out = a.copy()
        out[stoffa] = (mimetica(L) * ombra)[stoffa]
        guanti = np.ones_like(a) * (38, 40, 34) * np.clip((a.mean(2) + 20) / (sfoca(a.mean(2), 6) + 20), .5, 1.6)[..., None]
        out[mani] = guanti[mani]
        out[stivali] = (a * .9 + 6)[stivali]
        png = os.path.join(OUT, nome)
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(png, optimize=True)
        meta(png, os.path.join(DA, nome))
        print("scritto", os.path.relpath(png))


if __name__ == "__main__":
    main()
