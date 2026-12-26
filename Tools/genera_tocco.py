"""I pulsanti dei comandi a tocco (Core/Tocco.cs): Resources/Salento/Hud/tocco.png.

    python3 Tools/genera_tocco.py

Un foglio di caselle da 128 punti, 8 per riga, bianche da tingere: prima il disco, l'anello e il pomello della leva,
poi un simbolo per pulsante. L'ordine è quello di ICONE, lo stesso dell'elenco Icona in Tocco.cs: se ne aggiungi uno,
mettilo in fondo in tutti e due. I simboli sono di Phosphor Icons (MIT), versione piena: Tools/sorgenti/tocco/icone.
"""
import os

import numpy as np
from PIL import Image

import genera_telefono as tel

LATO, COLONNE = 128, 8
ICONE = ["crosshair", "hand-fist", "target", "arrow-fat-line-up", "person-simple-run", "arrow-fat-line-down", "sign-in", "sign-out",
         "arrow-fat-up", "arrow-fat-down", "hand-palm", "megaphone-simple", "video-camera", "radio", "device-mobile", "pause",
         "hand-tap", "fast-forward", "parachute", "x", "map-trifold"]


def cerchio(raggio, spesso=None):
    """Un disco pieno, o un anello spesso 'spesso', col bordo morbido. Misure in parti della casella."""
    q = LATO * 4
    y, x = (np.mgrid[0:q, 0:q] + .5) / q - .5
    d = np.hypot(x, y)
    m = np.clip((raggio - d) * q / 4 + .5, 0, 1)
    if spesso: m *= np.clip((d - raggio + spesso) * q / 4 + .5, 0, 1)
    return Image.fromarray((m * 255).astype(np.uint8)).resize((LATO, LATO), Image.LANCZOS)


def foglio():
    tel.SORGENTI = os.path.join(tel.QUI, "sorgenti", "tocco")
    pezzi = [cerchio(.47), cerchio(.47, .035), cerchio(.40)]
    for nome in ICONE:
        casella = Image.new("L", (LATO, LATO))
        lato = round(LATO * .56)                       # il simbolo sta dentro il disco, con aria attorno
        casella.paste(tel.simbolo(nome, lato), ((LATO - lato) // 2, (LATO - lato) // 2))
        pezzi.append(casella)
    righe = -(-len(pezzi) // COLONNE)
    alfa = Image.new("L", (LATO * COLONNE, LATO * righe))
    for i, p in enumerate(pezzi):
        alfa.paste(p, (i % COLONNE * LATO, i // COLONNE * LATO))
    im = Image.new("RGBA", alfa.size, (255, 255, 255, 0))
    im.putalpha(alfa)
    tel.salva(im, "tocco.png", "tasti.png")
    print("tocco.png", im.width, "x", im.height, "-", len(pezzi), "caselle")


if __name__ == "__main__":
    foglio()
