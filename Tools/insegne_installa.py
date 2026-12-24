#!/usr/bin/env python3
"""Mette nel gioco le insegne disegnate da Tools/insegne_galatina.py e Tools/insegne_paesi.py.

Uso:  python3 Tools/insegne_installa.py <cartella> [id...]
      python3 Tools/insegne_installa.py --catene          solo le catene

Per ogni PNG della cartella: lo copia in Tools/grafiche_ia/insegne/ (così genera_negozi.py lo tiene al posto del pannello semplice) e in
Assets/Salento/Resources/Salento/Insegne/, col suo .meta. Quelle a bandiera scendono a 400 px al metro, la misura che legge il gioco.
Se arriva <id>_bandiera.png e c'era <id>.png, la vecchia viene tolta. Le catene (CATENE in insegne_elenco.py: stesso nome e stesso mestiere in più paesi) hanno un'insegna sola, copiata in tutti i loro negozi.
Alla fine riscrive l'elenco di quelle fatte (Tools/insegne_elenco.py). Non sostituisce quelle già presenti in Tools/grafiche_ia/insegne, a meno di scriverne l'id: possono essere fatte a mano.
Serve: pip install pillow
"""
import glob
import json
import os
import re
import shutil
import sys
import unicodedata
import uuid

from PIL import Image

import insegne_elenco

QUI = os.path.dirname(os.path.abspath(__file__))
SORGENTI = os.path.join(QUI, "grafiche_ia", "insegne")
GIOCO = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Insegne")
MODELLO = os.path.join(GIOCO, "real_scalone.png.meta")


def fai_meta(nome):
    meta = os.path.join(GIOCO, nome + ".png.meta")
    if not os.path.exists(meta):
        with open(MODELLO, encoding="utf-8") as fp:
            testo = re.sub(r"guid: \w+", "guid: " + uuid.uuid4().hex, fp.read(), count=1)
        with open(meta, "w", encoding="utf-8") as fp:
            fp.write(testo)


def catene():
    """L'insegna di una catena in tutti i suoi negozi: quella disegnata è la sorgente, le altre sono copie."""
    _, elenco, _ = insegne_elenco.carica()
    negozi = [n for v in elenco.values() for n in v if n["scheda"].get("titolo") in insegne_elenco.CATENE]
    tipo = lambda n: (n["scheda"]["titolo"], n["scheda"]["nome"])
    vere = {tipo(n): n["file"] for n in negozi if n["file"] and not n["file"].endswith("_bandiera") and os.path.exists(os.path.join(SORGENTI, n["file"] + ".png"))}
    for n in negozi:
        vera = vere.get(tipo(n))
        if vera and vera != n["id"] and (not n["file"] or n["file"] == n["id"]):
            shutil.copyfile(os.path.join(GIOCO, vera + ".png"), os.path.join(GIOCO, n["id"] + ".png"))
            fai_meta(n["id"])
            print("catena", n["id"], "come", vera)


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
        if nome.endswith("_bandiera"):                        # prima stava piatta sul muro: la vecchia se ne va
            for vecchia in (os.path.join(SORGENTI, negozio + ".png"), os.path.join(GIOCO, negozio + ".png"), os.path.join(GIOCO, negozio + ".png.meta")):
                if os.path.exists(vecchia):
                    os.remove(vecchia)
        # 64 livelli per colore invece di 256: Unity comprime comunque di più, e il file pesa la metà
        r, g, b, a = im.split()
        im = Image.merge("RGBA", [c.point(lambda v: min(255, (v + 2) // 4 * 4)) for c in (r, g, b)] + [a])
        im.save(os.path.join(SORGENTI, nome + ".png"), optimize=True)
        if f'"{negozio}"' not in in_mappa:
            print("solo sorgente, il negozio non è sulla mappa:", nome)
            continue
        im.save(os.path.join(GIOCO, nome + ".png"), optimize=True)
        fai_meta(nome)
        print("ok", nome, im.size, os.path.getsize(os.path.join(GIOCO, nome + ".png")) // 1024, "KB")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] != "--catene":
        main(*sys.argv[1:])
    catene()
    insegne_elenco.main()
