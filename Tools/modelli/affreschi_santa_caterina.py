"""
Texture VERE della Basilica di Santa Caterina d'Alessandria (Galatina), da foto di Wikimedia Commons:
facciata (portale maggiore e rosone, portali laterali), pareti affrescate delle tre campate
(Apocalisse, Genesi, Nuovo Testamento), controfacciata, volte, presbiterio (storie di Santa Caterina).

Le foto frontali di una parete intera sono solo ritagliate; dove su Commons ci sono solo le singole scene
la parete è ricomposta con le scene di QUELLA campata, nell'ordine a registri del ciclo.
Escono come sc_<nome>.jpg in Tools/modelli/texture (per Blender) e in Resources/Salento/Textures
(Unity trova le texture dei modelli per nome lì). Autori e licenze: Tools/modelli/texture/LEGGIMI_santa_caterina.md

    blender -b --python Tools/modelli/affreschi_santa_caterina.py
Le foto scaricate restano in Tools/ref_models/santa_caterina/ (non si riscaricano).
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import bpy
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
CACHE = os.path.join(RADICE, "Tools", "ref_models", "santa_caterina")
OUT = [os.path.join(QUI, "texture"), os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures")]
UA = {"User-Agent": "GTA-Galatina-model-tool/1.0 (educational game project)"}
fonti = {}   # titolo -> (autore, licenza)
META = os.path.join(CACHE, "_meta.json")
meta = json.load(open(META, encoding="utf-8")) if os.path.exists(META) else {}


def scarica(url):
    """GET con pausa e nuovi tentativi (Commons risponde 429 se si va troppo veloci)."""
    for prova in range(6):
        try:
            time.sleep(1.5)
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(10 * (prova + 1))
    raise RuntimeError("troppi 429 da Commons: " + url)


# ---------------------------------------------------------------- foto
def foto(titolo):
    """Foto da Commons, larga 1280 px, come array RGB dall'alto in basso (0..1)."""
    os.makedirs(CACHE, exist_ok=True)
    nome = re.sub(r"[^A-Za-z0-9._-]", "_", titolo)
    path = os.path.join(CACHE, nome)
    if titolo not in meta:
        q = "https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1280&format=json&titles=" + urllib.parse.quote("File:" + titolo)
        pag = next(iter(json.loads(scarica(q))["query"]["pages"].values()))
        if "imageinfo" not in pag:
            raise FileNotFoundError(f"File non trovato su Commons: {titolo}")
        info = pag["imageinfo"][0]
        m = info.get("extmetadata", {})
        autore = re.sub(r"<[^>]*>", "", m.get("Artist", {}).get("value", "?")).strip()
        meta[titolo] = [autore, m.get("LicenseShortName", {}).get("value", "?"), info["thumburl"]]
        json.dump(meta, open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    fonti[titolo] = tuple(meta[titolo][:2])
    if not os.path.exists(path):
        print("scarico:", titolo, flush=True)
        dati = scarica(meta[titolo][2])   # prima scarica, poi crea il file (niente file vuoti se fallisce)
        open(path, "wb").write(dati)
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1, :, :3].copy()


def ritaglia(a, x0, y0, x1, y1):
    """Ritaglio in frazioni (y dall'alto)."""
    h, w, _ = a.shape
    return a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]


def ridim(a, w, h):
    """Ridimensiona (bilineare)."""
    H, W, _ = a.shape
    ys, xs = np.linspace(0, H - 1, h), np.linspace(0, W - 1, w)
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    y1, x1 = np.minimum(y0 + 1, H - 1), np.minimum(x0 + 1, W - 1)
    fy, fx = (ys - y0)[:, None, None], (xs - x0)[None, :, None]
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx
    bot = a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx
    return top * (1 - fy) + bot * fy


def riempi(a, w, h):
    """Ritaglio centrale che riempie w x h senza deformare (come object-fit: cover)."""
    H, W, _ = a.shape
    if W / H > w / h:
        nw = int(H * w / h)
        a = a[:, (W - nw) // 2:(W - nw) // 2 + nw]
    else:
        nh = int(W * h / w)
        a = a[(H - nh) // 2:(H - nh) // 2 + nh]
    return ridim(a, w, h)


def salva(nome, a):
    h, w, _ = a.shape
    img = bpy.data.images.new(nome, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(a[::-1], 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.file_format = "JPEG"
    for d in OUT:
        img.filepath_raw = os.path.join(d, nome + ".jpg")
        img.save()
    bpy.data.images.remove(img)
    print("texture", nome, w, "x", h)


# ---------------------------------------------------------------- composizioni
CREMA, ROSSO, BLU = np.array([0.86, 0.80, 0.68]), np.array([0.55, 0.16, 0.12]), np.array([0.10, 0.16, 0.30])


def cornice(t, x0, y0, x1, y1, s=6):
    """Cornice dipinta (crema con filetto rosso) attorno a un riquadro, in pixel."""
    t[y0 - s:y0, x0 - s:x1 + s] = CREMA
    t[y1:y1 + s, x0 - s:x1 + s] = CREMA
    t[y0 - s:y1 + s, x0 - s:x0] = CREMA
    t[y0 - s:y1 + s, x1:x1 + s] = CREMA
    t[y0 - 2:y0, x0:x1] = ROSSO
    t[y1:y1 + 2, x0:x1] = ROSSO


def parete(righe, basso=(), W=1024, H=1792):
    """
    Parete a lunetta ricomposta: righe = lista di (y0, y1, [scene]) in frazioni dall'alto; la finestra centrale
    occupa la prima riga; basso = due scene ai lati dell'arcata (sotto 0.56).
    """
    t = np.zeros((H, W, 3), np.float32) + BLU * 1.4
    rumore = np.random.default_rng(1).uniform(0.9, 1.1, (H, W, 1))
    t *= rumore
    for i, (y0, y1, scene) in enumerate(righe):
        ya, yb = int(y0 * H), int(y1 * H)
        celle = []
        if i == 0 and yb > ya:   # finestra in mezzo
            celle = [(0.05, 0.43), (0.57, 0.95)]
            fx0, fx1 = int(0.45 * W), int(0.55 * W)
            g = np.linspace(1.0, 0.75, yb - ya)[:, None, None]
            t[ya:yb, fx0:fx1] = np.array([0.95, 0.95, 0.9]) * g
            cornice(t, fx0, ya, fx1, yb, 10)
        elif yb <= ya:
            continue
        else:
            n = len(scene)
            celle = [(0.05 + 0.9 * k / n + 0.006, 0.05 + 0.9 * (k + 1) / n - 0.006) for k in range(n)]
        for (x0, x1), s in zip(celle, scene):
            xa, xb = int(x0 * W), int(x1 * W)
            t[ya:yb, xa:xb] = riempi(foto(s), xb - xa, yb - ya)
            cornice(t, xa, ya, xb, yb)
    for (x0, x1), s in zip(((0.03, 0.2), (0.8, 0.97)), basso):
        xa, xb, ya, yb = int(x0 * W), int(x1 * W), int(0.58 * H), int(0.97 * H)
        t[ya:yb, xa:xb] = riempi(foto(s), xb - xa, yb - ya)
        cornice(t, xa, ya, xb, yb)
    return t


def volta_a_spicchi(alto_basso, lati, N=1024):
    """
    Volta a crociera vista da sotto, ricomposta da foto di singole vele (triangoli con la punta in alto
    nella foto): alto_basso per le vele lungo la navata, lati per quelle verso le pareti.
    """
    v = np.zeros((N, N, 3), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    x, y = (xx + 0.5) / N * 2 - 1, (yy + 0.5) / N * 2 - 1     # -1..1, y in giù
    for sorgente, maschera, t, s in (
            (alto_basso, (np.abs(y) >= np.abs(x)) & (y < 0), -y, x),     # vela in alto: base sul bordo alto
            (alto_basso, (np.abs(y) >= np.abs(x)) & (y >= 0), y, -x),
            (lati, (np.abs(x) > np.abs(y)) & (x < 0), -x, -y),
            (lati, (np.abs(x) > np.abs(y)) & (x >= 0), x, y)):
        a = sorgente
        H, W, _ = a.shape
        tt = np.clip(t[maschera], 1e-3, 1)
        # nella foto: punta in alto al centro (W/2, 0.05H), base in basso (0.95H) larga quasi tutta la foto
        py = (0.06 + 0.86 * tt) * (H - 1)
        px = (0.5 + 0.47 * np.clip(s[maschera] / tt, -1, 1) * tt) * (W - 1)
        v[maschera] = a[py.astype(int), px.astype(int)]
    # costoloni dipinti sulle diagonali
    d = np.minimum(np.abs(x - y), np.abs(x + y))
    v[d < 0.025] = CREMA
    v[(d >= 0.025) & (d < 0.04)] = ROSSO
    return v


def cielo_stellato(N=1024):
    rng = np.random.default_rng(7)
    v = np.zeros((N, N, 3), np.float32) + BLU * 1.6
    v *= rng.uniform(0.85, 1.1, (N, N, 1))
    for _ in range(500):
        cy, cx = rng.integers(4, N - 4, 2)
        v[cy - 2:cy + 3, cx - 1:cx + 2] = [0.95, 0.85, 0.5]
        v[cy - 1:cy + 2, cx - 2:cx + 3] = [0.95, 0.85, 0.5]
    yy, xx = np.mgrid[0:N, 0:N]
    x, y = xx / N * 2 - 1, yy / N * 2 - 1
    d = np.minimum(np.abs(x - y), np.abs(x + y))
    v[d < 0.025] = CREMA
    v[(d >= 0.025) & (d < 0.04)] = ROSSO
    return v


# ---------------------------------------------------------------- facciata
P = "Galatina - Santa Caterina d'Alessandria - 01.jpg"
salva("sc_facciata_portale", ridim(foto(P), 1024, 1820))
salva("sc_porta_sx", ridim(ritaglia(foto("03- Santa Caterina d'Alessandria, porta di sinistra -FG.jpg"), 0.27, 0.06, 0.74, 0.81), 512, 1224))
salva("sc_porta_dx", ridim(ritaglia(foto("07- Santa Caterina d'Alessandria, porta di destra -FG.jpg"), 0.17, 0.02, 0.82, 0.94), 512, 1088))
salva("sc_intonaco_facciata", ridim(ritaglia(foto("03- Santa Caterina d'Alessandria, porta di sinistra -FG.jpg"), 0.02, 0.30, 0.22, 0.55), 256, 256))

# ---------------------------------------------------------------- pareti della navata centrale (frontali: solo ritaglio)
salva("sc_parete_c1_d", ridim(ritaglia(foto("Prima campata - Storie dell'Apocalisse, parete destra -FG.jpg"), 0.11, 0.11, 0.89, 0.96), 1024, 1792))
salva("sc_parete_c1_s", ridim(ritaglia(foto("Prima campata - Storie dell'Apocalisse, parete sinistra -FG.jpg"), 0.13, 0.155, 0.92, 0.99), 1024, 1792))
salva("sc_parete_c2_d", ridim(ritaglia(foto("Seconda campata - Storie della Genesi, parete destra -FG.jpg"), 0.04, 0.083, 0.955, 0.99), 1024, 1792))
salva("sc_controfacciata", ridim(ritaglia(foto("Prima campata - Storie dell'Apocalisse, parete di controfacciata -FG.jpg"), 0.055, 0.0, 0.915, 0.93), 1024, 1792))
salva("sc_pilastro", ridim(ritaglia(foto("Prima campata - Storie dell'Apocalisse, parete destra -FG.jpg"), 0.0, 0.47, 0.1, 0.95), 128, 512))

# pareti ricomposte con le scene della stessa campata
G = ". Galatina, Santa Caterina -FG.jpg"
salva("sc_parete_c2_s", parete([
    (0.05, 0.25, ["La creazione delle acque" + G, "La creazione della terra" + G]),
    (0.26, 0.41, ["Caino e Abele" + G, "La punizione di Caino. Galatina, Santa Caterina -FG 05.jpg"]),
    (0.42, 0.55, ["La costruzione dell'arca 1" + G, "Il diluvio universale" + G, "Il sacrificio di Isacco" + G])],
    basso=["La Trinità e angeli" + G, "La creazione degli animali" + G]))
salva("sc_parete_c3_s", parete([
    (0.05, 0.25, ["Annunciazione" + G, "Visitazione" + G]),
    (0.26, 0.41, ["Natività - Adorazione dei magi" + G, "La strage degli innocenti" + G]),
    (0.42, 0.55, ["Presentazione di Gesù al Tempio - Fuga in Egitto" + G, "Gesù tra i Dottori" + G, "Battesimo di Cristo" + G])],
    basso=["Cena in casa del fariseo" + G, "Resurrezione di Lazzaro" + G]))
salva("sc_parete_c3_d", parete([
    (0.05, 0.25, ["Trasfigurazione" + G, "Entrata a Gerusalemme" + G]),
    (0.26, 0.41, ["L'Ultima Cena" + G, "Lavanda dei piedi" + G]),
    (0.42, 0.55, ["Orazione nell'orto" + G, "Il bacio di Giuda" + G, "Flagellazione" + G])],
    basso=["Crocifissione" + G, "Resurrezione" + G]))
PG = ". Galatina, chiesa di Santa Caterina -FG"
DP = "Dipinti del presbiterio di Santa Caterina d'Alessandria a Galatina, con storie di Santa Caterina -FG"
salva("sc_presbiterio_s", parete([
    (0.05, 0.05, []),
    (0.06, 0.40, [DP + "1.jpg"]),
    (0.41, 0.70, ["Disputa di Santa Caterina con i saggi" + PG + " 02.jpg", "Disputa di Santa Caterina con l'imperatore" + PG + ".jpg"]),
    (0.71, 0.97, ["Figure di santi alle pareti del presbiterio di Santa Caterina d'Alessandria a Galatina -FG.jpg"])]))
salva("sc_presbiterio_d", parete([
    (0.05, 0.05, []),
    (0.06, 0.40, [DP + "3.jpg"]),
    (0.41, 0.70, ["Le ruote dentate del martirio distrutte dagli angeli" + PG + " 03.jpg", "Santa Caterina in trono" + PG + " 04.jpg"]),
    (0.71, 0.97, [DP + "2.jpg"])]))

# ---------------------------------------------------------------- volte (vista da sotto)
V = " navata centrale. Basilica di Santa Caterina d'Alessandria, Galatina -FG"
salva("sc_volta_c1", ridim(ritaglia(foto("Campata 1" + V + "1.jpg"), 0.03, 0.0, 0.97, 1.0), 1024, 1024))
salva("sc_volta_c2", ridim(ritaglia(foto("Campata 2" + V + "1.jpg"), 0.1, 0.0, 0.9, 0.72), 1024, 1024))
salva("sc_volta_c3", volta_a_spicchi(foto("Campata 3" + V + "3.jpg"), foto("Campata 3" + V + "2.jpg")))
salva("sc_volta_presbiterio", cielo_stellato())

# ---------------------------------------------------------------- crediti (CC BY-SA: vanno citati)
with open(os.path.join(QUI, "texture", "LEGGIMI_santa_caterina.md"), "w", encoding="utf-8") as f:
    f.write("# Texture di Santa Caterina d'Alessandria (Galatina)\n\n"
            "Ricavate da foto di Wikimedia Commons con `Tools/modelli/affreschi_santa_caterina.py` (ritagli e composizioni).\n"
            "Le texture `sc_*.jpg` sono opere derivate e restano sotto la licenza della foto di partenza (per lo più CC BY-SA 4.0).\n\n"
            "| File su Commons | Autore | Licenza |\n|---|---|---|\n")
    for t, (a, l) in sorted(fonti.items()):
        f.write(f"| [{t}](https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(t.replace(' ', '_'))}) | {a} | {l} |\n")
print("fonti:", len(fonti))
