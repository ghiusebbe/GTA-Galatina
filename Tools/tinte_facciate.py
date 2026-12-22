"""
Colore vero del muro di ogni stile di facciata, per legare fra loro i pezzi della stessa casa.
Aggiunge a Resources/Salento/facciate.json, per ogni stile:
  "tinta": colore mediano della texture dei piani sopra / colore mediano dell'intonaco liscio dello stile;
           moltiplica l'intonaco liscio (lati corti, fascia sopra il piano terra, parapetto, logge),
           che altrimenti è più chiaro e pulito della facciata
  "muro": quel colore così com'è, per gli stili con la vernice che si sfoglia (shader Salento/Facciata)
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
        if "vecchie" in s:
            s["muro"] = [round(float(m), 3) for m in muro]
        if s["intonaco"] != "pietra":
            s["tinta"] = [round(float(min(1.25, m / max(i, 0.05))), 3) for m, i in zip(muro, mediana(s["intonaco"]))]
    json.dump(dati, open(percorso, "w", encoding="utf-8"), indent=0)
    print("TINTE", len(dati["stili"]), "stili")


if __name__ == "__main__":
    aggiorna()
