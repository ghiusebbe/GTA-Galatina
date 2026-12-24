#!/usr/bin/env python3
"""
Vestito da sposa per la missione di Tuglie, dalle texture di folla_donna_08 (Rocketbox f011, MIT):

    python3 Tools/sposa_vestito.py

Scrive Resources/Salento/Personaggi/sposa_tex/ con lo stesso nome della texture di partenza: in gioco il personaggio con
"texture": "Salento/Personaggi/sposa_tex" (personaggi.json) usa quella al posto della sua (CharacterRandomizer), come gli avieri.
Il vestito di lana marrone diventa avorio, la cintura raso, gli stivali bianchi; le pieghe e la pelle restano quelle.
"""
import os
import random
import re

import numpy as np
from PIL import Image

from avieri_divisa import QUI, sfoca

DA, OUT, NOME = os.path.join(QUI, "folla_donna_08_tex"), os.path.join(QUI, "sposa_tex"), "f011_body_color.png"
AVORIO, RASO, STIVALE, FIBBIA = (240, 233, 219), (226, 214, 194), (232, 227, 217), (206, 206, 200)


def scrivi_meta(percorso, testo):
    if os.path.exists(percorso + ".meta"):
        return
    guid = "%032x" % random.Random("sposa/" + os.path.basename(percorso)).getrandbits(128)
    open(percorso + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def main():
    a = np.asarray(Image.open(os.path.join(DA, NOME)).convert("RGB"), float)
    L = a.shape[0]
    y, x = np.mgrid[0:L, 0:L] * 512 / L
    x = np.minimum(x, 511 - x)                                                # la carta dei colori è uguale a destra e a sinistra
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    luce = a.mean(2)
    pelle = (r > 105) & (r - b > 34)
    pelle &= ((y < 142) & (x < 104)) | ((y > 250) & (y < 318) & (x > 230))    # mani e scollo
    gambe = (y > 314) & (y < 440) & (x < 168)
    cintura = (y > 146) & (y < 207) & (x < 172)
    stivali = ((y >= 440) | (y <= 146)) & (x < 170)
    colore = np.where(cintura[..., None], RASO, np.where(stivali[..., None], STIVALE, AVORIO)).astype(float)
    colore[cintura & (r > 95) & (r - b > 28)] = FIBBIA
    pieghe = np.clip((luce + 26) / (sfoca(luce, 10) + 26), .74, 1.1)          # solo le pieghe: il marrone di fondo non conta
    pieghe[cintura] = 1 + (sfoca(luce, 2)[cintura] / (sfoca(luce, 10)[cintura] + 26) - .55) * .12
    grandi = np.clip((sfoca(luce, 10) + 60) / (sfoca(luce, 60) + 60), .86, 1.05)
    out = colore * (pieghe * grandi)[..., None]
    resta = np.asarray(Image.fromarray(((pelle | gambe) * 255).astype(np.uint8)), float)
    k = (sfoca(np.repeat(resta[..., None], 3, 2), 1)[..., :1] / 255)
    out = out * (1 - k) + a * k
    os.makedirs(OUT, exist_ok=True)
    png = os.path.join(OUT, NOME)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(png, optimize=True)
    scrivi_meta(png, open(os.path.join(DA, NOME + ".meta"), encoding="utf-8").read())
    scrivi_meta(OUT, open(DA + ".meta", encoding="utf-8").read())
    print("scritto", os.path.relpath(png))


if __name__ == "__main__":
    main()
