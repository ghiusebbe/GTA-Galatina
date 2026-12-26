#!/usr/bin/env python3
"""Scarica i legni, le pietre, le lamiere e le stoffe fotografate per Tools/insegne_vere.py in Tools/ref_models/insegne (fuori dal repository, 25 MB).

    python3 Tools/insegne_materiali.py

Vengono da Poly Haven (CC0); l'elenco è in Tools/sorgenti/insegne/materiali.json. Le maschere in grigio (graffi, ruggine, colate...) e il cielo
stanno già nel repository, in Tools/sorgenti/insegne/superfici.
"""
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

QUI = os.path.dirname(os.path.abspath(__file__))
DOVE = os.path.join(QUI, "ref_models", "insegne")


def prendi(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r:
        return r.read()


def superficie(nome):
    if os.path.exists(os.path.join(DOVE, nome + ".jpg")):
        return ""
    try:
        j = json.loads(prendi("https://api.polyhaven.com/files/" + nome))
        for mappa, coda in (("Displacement", "_alto"), ("Diffuse", "")):          # il colore per ultimo: se c'è lui, c'è tutto
            if mappa in j:
                dati = prendi(j[mappa]["1k"]["jpg"]["url"])
                with open(os.path.join(DOVE, nome + coda + ".jpg"), "wb") as f:
                    f.write(dati)
    except Exception as e:                           # una che manca non ferma le altre: si dice alla fine
        return f"{nome}: {e}"
    return ""


if __name__ == "__main__":
    os.makedirs(DOVE, exist_ok=True)
    with open(os.path.join(QUI, "sorgenti", "insegne", "materiali.json"), encoding="utf-8") as f, ThreadPoolExecutor(4) as ex:
        guai = [g for g in ex.map(superficie, json.load(f)["superfici_polyhaven"]) if g]
    print("\n".join(guai) or "c'è tutto")
    raise SystemExit(bool(guai))
