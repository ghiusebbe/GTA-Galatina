"""
Colore vero del muro di ogni stile di facciata, per legare fra loro i pezzi della stessa casa.
Aggiunge a Resources/Salento/facciate.json, per ogni stile:
  "muro":  colore mediano della texture dei piani sopra (0-1): le logge si tingono così
  "tinta": muro / colore mediano dell'intonaco liscio dello stile: moltiplica l'intonaco dei lati corti,
           della fascia sopra il piano terra e del parapetto, che altrimenti è più chiaro e pulito della facciata
Lo lancia genera_texture_citta.py alla fine; da solo:
    blender -b --python Tools/tinte_facciate.py
"""
import json
import os

import bpy
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
TEX = os.path.join(RES, "Textures")


def mediana(nome, cache={}):
    if nome not in cache:
        im = bpy.data.images.load(os.path.join(TEX, nome + ".png"))
        a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
        cache[nome] = np.median(a, axis=0)       # le finestre sono la minoranza: resta il muro
        bpy.data.images.remove(im)
    return cache[nome]


def aggiorna():
    percorso = os.path.join(RES, "facciate.json")
    dati = json.load(open(percorso, encoding="utf-8"))
    for s in dati["stili"]:
        muro = mediana("facciata_" + s["id"])
        s["muro"] = [round(float(x), 3) for x in muro]
        if s["intonaco"] != "pietra":
            s["tinta"] = [round(float(min(1.25, m / max(i, 0.05))), 3) for m, i in zip(muro, mediana(s["intonaco"]))]
    json.dump(dati, open(percorso, "w", encoding="utf-8"), indent=0)
    print("TINTE", len(dati["stili"]), "stili")


if __name__ == "__main__":
    aggiorna()
