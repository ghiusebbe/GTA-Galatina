#!/usr/bin/env python3
"""
Uso del suolo vero del Salento nelle coordinate di gioco: campi, incolti, pinete, macchia, spiagge, scogliere.

  Assets/Salento/Resources/Salento/suolo.bytes   una classe per nodo, sulla stessa griglia di rilievo.bytes
  Docs/Salento/suolo_anteprima.png               anteprima a colori (controllo a occhio)

I dati vengono dal DBT della Regione Puglia (SIT Puglia, servizio ArcGIS pubblico, lo stesso di altezze_dbt.py):
strati "coltura agricola", "pascolo o incolto", "bosco" (conifere = pinete), "forma naturale del terreno"
(spiaggia, roccia). Il servizio disegna ogni strato come immagine: una richiesta per riquadro e per classe,
tenute in Tools/suolo_cache/ (si scaricano una volta sola).

Ogni nodo della griglia di gioco viene riportato al suo punto vero come in genera_rilievo.py:
dentro un paese scala 1:1 dal centro del paese, fuori la scala della mappa.

Attorno ai luoghi in PINETE il bosco è messo a mano: nella mappa accorciata la pineta vera finisce altrove o sparisce.

Uso:  python3 Tools/genera_suolo.py      (rilanciarlo dopo aver cambiato costa o paesi in world.json; poi Tools/punte.py)
      python3 Tools/genera_suolo.py --solo-pinete      solo i boschi di PINETE, sul file che c'è già (non scarica niente)
      python3 Tools/genera_suolo.py --tieni            la mappa è stata allungata: calcola solo i nodi che il file non ha ancora
Richiede numpy e pillow.
"""
import json
import math
import os
import sys
import struct
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import partial

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from proiezione import LARGHI, LUNGHI, Piega, Proiezione  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
CACHE = os.path.join(QUI, "suolo_cache")
ANTEPRIMA = os.path.join(QUI, "..", "Docs", "Salento", "suolo_anteprima.png")
SERVIZIO = "http://webapps.sit.puglia.it/arcgis/rest/services/Operationals/DBTICoperturaTopologica/MapServer/export"

CELLA, MARGINE = 25.0, 400.0     # come genera_rilievo.py: stessa griglia
M_LAT, M_LON = 110574.0, 111320.0
RIQUADRO = 0.25                  # gradi per richiesta
PX = 1800                        # pixel per lato del riquadro (circa 15 m veri in latitudine, 12 in longitudine)

# classe -> (nome, strato del DBT, filtro, colore dell'anteprima, allargamento in pixel). Le ultime vincono sulle prime.
# Spiagge e scogliere sono strisce di 20-40 m veri: fra i paesi (scala 0,35) sparirebbero sotto il passo della
# griglia, quindi si allargano di qualche pixel prima di campionarle (la spiaggia di 7: con 4 un quarto della sabbia vera diventava scoglio).
CLASSI = [
    (1, "coltura", 20, None, (214, 196, 92), 0),
    (2, "incolto", 21, None, (176, 168, 120), 0),
    (4, "macchia", 24, "BOSCO_TY<>'02'", (96, 128, 70), 0),
    (3, "pineta", 24, "BOSCO_TY='02'", (30, 92, 48), 1),
    (6, "roccia", 27, "F_NTER_TY='01'", (150, 140, 130), 2),
    (5, "spiaggia", 27, "F_NTER_TY='16'", (240, 222, 170), 7),
]


# boschi messi a mano: luogo di world.json, metri attorno. Prendono terra, incolto e macchia; mai campi, spiagge, scogli e paesi
PINETE = [("portoselvaggio", 330.0)]


def pinete(mondo, pro, suolo, X, Z):
    luoghi = {p["id"]: p for p in mondo["pois"]}
    costa = np.array([pro.gioco(p["lat"], p["lon"])[:2] for p in mondo["coastline"]], float)
    for id_, raggio in PINETE:
        x, z = pro.gioco(luoghi[id_]["lat"], luoghi[id_]["lon"])[:2]
        a = np.arctan2(Z - z, X - x)
        qui = np.hypot(X - x, Z - z) < raggio * (1 + 0.10 * np.sin(3 * a + 1) + 0.07 * np.sin(7 * a))      # orlo irregolare
        for t in mondo["towns"]:
            cx, cz = pro.gioco(t["lat"], t["lon"])[:2]
            if math.hypot(cx - x, cz - z) < raggio * 1.2 + t["radius"] + 1000:
                qui &= zona.fuori({"radius": t["radius"], "lobi": t.get("lobi")}, X - cx, Z - cz) > 20
        qui &= np.isin(suolo, (0, 2, 4))
        px, pz, terra = X[qui], Z[qui], np.zeros(int(qui.sum()), bool)       # il mare ha la stessa classe della terra: va tolto a parte
        for (ax, az), (bx, bz) in zip(costa, np.roll(costa, -1, 0)):
            if az != bz:
                terra ^= ((az > pz) != (bz > pz)) & (px < (bx - ax) * (pz - az) / (bz - az) + ax)
        qui[qui] = terra
        suolo[qui] = 3
        print(f"pineta di {id_}: {int(qui.sum())} nodi")


def solo_pinete():
    file = os.path.join(RES, "suolo.bytes")
    with open(file, "rb") as f:
        b = f.read()
    nx, nz, x0, z0, cella = struct.unpack("<iifff", b[4:24])
    suolo = np.frombuffer(b[24:], np.uint8).reshape(nz, nx).copy()
    with open(os.path.join(RES, "world.json"), encoding="utf-8") as f:
        mondo = json.load(f)
    pinete(mondo, Proiezione(mondo), suolo, *np.meshgrid(x0 + np.arange(nx) * cella, z0 + np.arange(nz) * cella))
    with open(file, "wb") as f:
        f.write(b[:24] + suolo.tobytes())
    anteprima(suolo)


def allarga(m, n):
    """Maschera allargata di n pixel in ogni direzione."""
    for _ in range(n):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g
    return m


def riquadro(strato, filtro, nome, lat, lon):
    """Maschera (PX x PX, True = classe presente) del riquadro che parte da (lat, lon) in basso a sinistra.

    L'immagine deve avere le stesse proporzioni del riquadro in gradi (qui quadrata), anche se in metri non lo è: se no il
    servizio allarga da solo la latitudine o la longitudine, e tutto finisce fuori posto di qualche chilometro."""
    f = os.path.join(CACHE, f"{nome}_{lat:.2f}_{lon:.2f}.png")
    if not os.path.exists(f) or Image.open(f).size != (PX, PX):      # le immagini vecchie (1384 x 1800) erano sbagliate
        q = {"bbox": f"{lon},{lat},{lon + RIQUADRO},{lat + RIQUADRO}", "bboxSR": 4326, "imageSR": 4326,
             "size": f"{PX},{PX}", "dpi": 8,     # dpi basso: gli strati si vedono solo sotto la scala 1:10.000
             "format": "png32", "transparent": "true", "layers": f"show:{strato}", "f": "image"}
        if filtro:
            q["layerDefs"] = json.dumps({str(strato): filtro})
        print("  scarico", os.path.basename(f))
        with urllib.request.urlopen(SERVIZIO + "?" + urllib.parse.urlencode(q), timeout=300) as r:
            dati = r.read()
        if not dati.startswith(b"\x89PNG"):
            raise SystemExit("il servizio non ha risposto con un'immagine: " + dati[:200].decode("utf-8", "replace"))
        with open(f, "wb") as o:
            o.write(dati)
    return np.array(Image.open(f).convert("RGBA"))[..., 3] > 0


def main():
    if "--solo-pinete" in sys.argv:
        return solo_pinete()
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    lat0 = mondo["origin"]["lat"]
    cos0 = math.cos(math.radians(lat0))

    pro = Proiezione(mondo)
    gioco = pro.gioco

    costa = [gioco(p["lat"], p["lon"]) for p in mondo["coastline"]]
    xs, zs = [p[0] for p in costa], [p[1] for p in costa]
    x0 = math.floor((min(xs) - MARGINE) / 200.0) * 200.0
    z0 = math.floor((min(zs) - MARGINE) / 200.0) * 200.0
    nx = int(math.ceil((max(xs) + MARGINE - x0) / CELLA)) + 1
    nz = int(math.ceil((max(zs) + MARGINE - z0) / CELLA)) + 1
    print(f"griglia {nx} x {nz} nodi da {CELLA:g} m, da ({x0:g}, {z0:g})")
    X, Z = np.meshgrid(x0 + np.arange(nx) * CELLA, z0 + np.arange(nz) * CELLA)

    # punto vero di ogni nodo: scala della mappa piegata attorno ai paesi di mare (come la costa e il rilievo), e 1:1 dentro i paesi
    paesi = []
    for t in mondo["towns"]:
        f = os.path.join(RES, "towns", t["id"] + ".json")
        osm = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        paesi.append((t, osm.get("radius") or t["radius"], bool(osm.get("maskRuns")) and t["id"] not in LUNGHI))
    vx, vz = Piega(pro, [(pro.metri(t["lat"], t["lon"]), partial(zona.raggio, {"radius": r, "lobi": t.get("lobi")}) if t["id"] in LARGHI else r)
                         for t, r, mare in paesi if mare]).vero(X, Z)
    LAT, LON = lat0 + vz / M_LAT, mondo["origin"]["lon"] + vx / (M_LON * cos0)
    for t, r, _ in paesi:
        cx, cz = gioco(t["lat"], t["lon"])
        qui = zona.fuori({"radius": r, "lobi": t.get("lobi")}, X - cx, Z - cz) < r * 0.15
        LAT[qui] = t["lat"] + (Z[qui] - cz) / M_LAT
        LON[qui] = t["lon"] + (X[qui] - cx) / (M_LON * cos0)

    la0 = math.floor(LAT.min() / RIQUADRO) * RIQUADRO
    lo0 = math.floor(LON.min() / RIQUADRO) * RIQUADRO
    nla = int(math.ceil((LAT.max() - la0) / RIQUADRO))
    nlo = int(math.ceil((LON.max() - lo0) / RIQUADRO))
    print(f"{nla} x {nlo} riquadri da {RIQUADRO}°, {PX} x {PX} px")
    os.makedirs(CACHE, exist_ok=True)

    suolo = np.zeros((nz, nx), np.uint8)
    for classe, nome, strato, filtro, _, largo in CLASSI:
        mosaico = np.zeros((nla * PX, nlo * PX), bool)     # riga 0 = nord
        posti = [(i, j) for i in range(nla) for j in range(nlo)]
        with ThreadPoolExecutor(4) as gruppo:
            for (i, j), m in zip(posti, gruppo.map(lambda p: riquadro(strato, filtro, nome, la0 + p[0] * RIQUADRO, lo0 + p[1] * RIQUADRO), posti)):
                mosaico[(nla - 1 - i) * PX:(nla - i) * PX, j * PX:(j + 1) * PX] = m
        mosaico = allarga(mosaico, largo)
        riga = np.clip(((la0 + nla * RIQUADRO - LAT) / RIQUADRO * PX).astype(int), 0, nla * PX - 1)
        col = np.clip(((LON - lo0) / RIQUADRO * PX).astype(int), 0, nlo * PX - 1)
        qui = mosaico[riga, col]
        suolo[qui] = classe
        print(f"{nome}: {100.0 * qui.mean():.1f}% dei nodi")

    pinete(mondo, pro, suolo, X, Z)
    if "--tieni" in sys.argv:
        with open(os.path.join(RES, "suolo.bytes"), "rb") as f:
            b = f.read()
        ax, az, a0, b0, c = struct.unpack("<iifff", b[4:24])
        i, j = (a0 - x0) / CELLA, (b0 - z0) / CELLA
        assert c == CELLA and i == int(i) >= 0 and j == int(j) >= 0, "la griglia di prima non combacia con la nuova"
        i, j = int(i), int(j)
        prima = np.frombuffer(b[24:], np.uint8).reshape(az, ax)[:nz - j, :nx - i]
        suolo[j:j + prima.shape[0], i:i + prima.shape[1]] = prima
        print(f"tenuti {prima.size} nodi di prima, nuovi {suolo.size - prima.size}")
    with open(os.path.join(RES, "suolo.bytes"), "wb") as f:
        f.write(b"SUO1")
        f.write(struct.pack("<iifff", nx, nz, x0, z0, CELLA))
        f.write(suolo.tobytes())      # righe da sud a nord, colonne da ovest a est
    print("scritto suolo.bytes", os.path.getsize(os.path.join(RES, "suolo.bytes")) // 1024, "KB")
    anteprima(suolo)


def anteprima(suolo):
    colori = np.zeros((7, 3), np.uint8)
    colori[0] = (190, 96, 60)
    for classe, _, _, _, c, _ in CLASSI:
        colori[classe] = c
    Image.fromarray(colori[suolo][::-1]).save(ANTEPRIMA)
    print("anteprima", ANTEPRIMA)


if __name__ == "__main__":
    main()
