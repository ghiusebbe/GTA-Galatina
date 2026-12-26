#!/usr/bin/env python3
"""
Vestito da sposa per la missione di Tuglie, dalle texture di folla_donna_08 (Rocketbox f011, MIT):

    python3 Tools/sposa_vestito.py

Scrive Resources/Salento/Personaggi/sposa_tex/ con lo stesso nome della texture di partenza: in gioco il personaggio con
"texture": "Salento/Personaggi/sposa_tex" (personaggi.json) usa quella al posto della sua (CharacterRandomizer), come gli avieri.
In sposa_rossa_tex/ e sposa_bionda_tex/ mette lo stesso vestito coi capelli di un altro colore: le due spose che prendono il taxi a Lecce.
Il vestito di lana marrone diventa avorio, la cintura raso, gli stivali bianchi; le pieghe e la pelle restano quelle.
"""
import os
import random
import re

import numpy as np
from PIL import Image

from avieri_divisa import QUI, sfoca

DA, OUT, NOME = os.path.join(QUI, "folla_donna_08_tex"), os.path.join(QUI, "sposa_tex"), "f011_body_color.png"
CAPELLI = {"rossa": ((58, 22, 12), (176, 88, 46)), "bionda": ((78, 56, 32), (226, 188, 128))}      # le ombre e le ciocche in luce
AVORIO, RASO, STIVALE, FIBBIA = (240, 233, 219), (226, 214, 194), (232, 227, 217), (206, 206, 200)


def scrivi_meta(percorso, testo):
    if os.path.exists(percorso + ".meta"):
        return
    cartella = os.path.basename(os.path.dirname(percorso))
    seme = "sposa/" + ("" if cartella in ("sposa_tex", "Personaggi") else cartella + "/") + os.path.basename(percorso)
    guid = "%032x" % random.Random(seme).getrandbits(128)
    open(percorso + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def tinti(a, quanto, colore, chiaro):
    """I capelli neri di un altro colore: la luce delle ciocche resta quella."""
    k = np.clip(a.mean(2) / chiaro, 0, 1)[..., None] ** .8
    nuovo = np.array(colore[0], float) * (1 - k) + np.array(colore[1], float) * k
    return a * (1 - quanto[..., None]) + nuovo * quanto[..., None]


def capelli(nome, colore, vestito):
    """La testa e le ciocche di folla_donna_08 tinte, in una cartella col vestito già fatto."""
    out = os.path.join(QUI, f"sposa_{nome}_tex")
    os.makedirs(out, exist_ok=True)
    a = np.asarray(Image.open(os.path.join(DA, "f011_head_color.png")).convert("RGB"), float)
    L = a.shape[0]
    y, x = np.mgrid[0:L, 0:L] * 600 / L
    quanto = np.clip((104 - a.mean(2)) / 44, 0, 1) * np.clip(1 - (a[..., 0] - a[..., 2] - 34) / 22, 0, 1)      # scuri e senza rosso: la pelle no
    viso = ((x - 300) / 88) ** 2 + ((y - 212) / 98) ** 2 < 1
    sopracciglia = viso & (y > 140) & (y < 160)
    bocca = ((x < 78) & (y > 365)) | ((x < 212) & (y > 480) & (x > 60) & (y > 512)) | ((x < 130) & (y > 488))
    quanto[(viso & ~sopracciglia) | bocca] = 0
    quanto = np.asarray(Image.fromarray((quanto * 255).astype(np.uint8)), float) / 255
    quanto = sfoca(np.repeat(quanto[..., None], 3, 2), 1)[..., 0]
    testa = tinti(a, quanto, colore, 74)
    # l'attaccatura: capelli e pelle mescolati nello stesso punto, se no resta un filo nero tutto attorno
    vicino = np.clip(sfoca(np.repeat(quanto[..., None], 3, 2), 12)[..., 0] * 3, 0, 1) * ~viso
    misti = np.clip((158 - a.mean(2)) / 100, 0, 1) * vicino * (1 - quanto)
    testa += misti[..., None] * (np.array(colore, float).mean(0) - (36, 28, 25)) * .8
    salva(out, "f011_head_color.png", Image.fromarray(np.clip(testa, 0, 255).astype(np.uint8)))
    ciocche = Image.open(os.path.join(DA, "f011_opacity_color.png")).convert("RGBA")
    b = np.asarray(ciocche, float)
    ciglia = (x > 230) & (x < 345) & (y > 350) & (y < 565)
    c = np.dstack([tinti(b[..., :3], np.where(ciglia, 0., 1.), colore, 74), b[..., 3]])
    salva(out, "f011_opacity_color.png", Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)))
    salva(out, NOME, vestito)
    scrivi_meta(out, open(DA + ".meta", encoding="utf-8").read())
    print("scritto", os.path.relpath(out))


def salva(cartella, nome, im):
    png = os.path.join(cartella, nome)
    im.save(png, optimize=True)
    scrivi_meta(png, open(os.path.join(DA, nome + ".meta"), encoding="utf-8").read())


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
    vestito = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    salva(OUT, NOME, vestito)
    scrivi_meta(OUT, open(DA + ".meta", encoding="utf-8").read())
    print("scritto", os.path.relpath(OUT))
    for nome, colore in CAPELLI.items():
        capelli(nome, colore, vestito)


if __name__ == "__main__":
    main()
