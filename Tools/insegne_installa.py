#!/usr/bin/env python3
"""Mette nel gioco le insegne disegnate da Tools/insegne_galatina.py e Tools/insegne_paesi.py.

Uso:  python3 Tools/insegne_installa.py <cartella> [id...]

Per ogni PNG della cartella: lo copia in Tools/grafiche_ia/insegne/ (così genera_negozi.py lo tiene al posto del pannello semplice) e in
Assets/Salento/Resources/Salento/Insegne/, col suo .meta. Quelle a bandiera scendono a 400 px al metro, la misura che legge il gioco.
Non sostituisce quelle già presenti in Tools/grafiche_ia/insegne, a meno di scriverne l'id: possono essere fatte a mano.
Serve: pip install pillow
"""
import glob
import json
import os
import re
import sys
import unicodedata
import uuid

from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
SORGENTI = os.path.join(QUI, "grafiche_ia", "insegne")
GIOCO = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Insegne")
MODELLO = os.path.join(GIOCO, "real_scalone.png.meta")


def main(cartella, *quali):
    negozi = set()
    for f in glob.glob(os.path.join(QUI, "negozi_*.json")):
        with open(f, encoding="utf-8") as fp:
            negozi |= {n["id"] for n in json.load(fp)["negozi"]}
    with open(os.path.join(GIOCO, "..", "negozi.json"), encoding="utf-8") as fp:
        in_mappa = json.dumps(json.load(fp), ensure_ascii=False)
    for f in sorted(glob.glob(os.path.join(cartella, "*.png"))):
        nome = unicodedata.normalize("NFC", os.path.basename(f)[:-4])
        negozio = nome.removesuffix("_bandiera")
        if quali and nome not in quali:
            continue
        if negozio not in negozi:
            print("salto, non è un negozio:", nome)
            continue
        if os.path.exists(os.path.join(SORGENTI, nome + ".png")) and nome not in quali:
            print("salto, c'è già:", nome)
            continue
        im = Image.open(f).convert("RGBA")
        if nome.endswith("_bandiera"):
            im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        # 64 livelli per colore invece di 256: Unity comprime comunque di più, e il file pesa la metà
        r, g, b, a = im.split()
        im = Image.merge("RGBA", [c.point(lambda v: min(255, (v + 2) // 4 * 4)) for c in (r, g, b)] + [a])
        im.save(os.path.join(SORGENTI, nome + ".png"), optimize=True)
        if f'"{negozio}"' not in in_mappa:
            print("solo sorgente, il negozio non è sulla mappa:", nome)
            continue
        im.save(os.path.join(GIOCO, nome + ".png"), optimize=True)
        meta = os.path.join(GIOCO, nome + ".png.meta")
        if not os.path.exists(meta):
            with open(MODELLO, encoding="utf-8") as fp:
                testo = re.sub(r"guid: \w+", "guid: " + uuid.uuid4().hex, fp.read(), count=1)
            with open(meta, "w", encoding="utf-8") as fp:
                fp.write(testo)
        print("ok", nome, im.size, os.path.getsize(os.path.join(GIOCO, nome + ".png")) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:])
