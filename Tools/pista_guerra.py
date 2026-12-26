"""
La pista di guerra di San Pancrazio Salentino (base dei bombardieri americani B-24, 1943-45), abbandonata: lastre, erba e cespugli.

    python3 Tools/pista_guerra.py                      # lastre.json -> Resources/Salento/pista_guerra.json, clearArea e disegni delle lastre
    python3 Tools/pista_guerra.py --foto <cartella>    # rilegge le ortofoto (nomi: <lat>_<lon>_<mezzo lato in metri>.jpg) e riscrive lastre.json

In grandezza naturale, come la base di Galatina: 1.300 metri per 51, quattordici strisce di cemento larghe 12 piedi (3,66 m). Lo stato di ogni lastra,
i ciuffi e i cespugli vengono dalle ortofoto 2023 della Regione Puglia (SIT Puglia): nel progetto resta solo il conto, non la foto.
Coordinate: v lungo la pista (da nord-ovest a sud-est), u di traverso (verso sud-ovest, dove stanno i raccordi), in metri dal punto del luogo.
In gioco: World/PistaGuerra.cs. Il terreno lo mette in piano Tools/genera_rilievo.py.
"""
import glob
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
SORGENTE = os.path.join(QUI, "sorgenti", "pista_guerra", "lastre.json")
LUOGO, LAT, LON = "sanpancrazio_pista", 40.437933, 17.857257
ROTTA, LATO = 141.86, 3.66                                      # gradi da nord in senso orario; lato di una lastra
RIGHE, COLONNE, V0, U0 = 355, 44, -649.0, -25.62                # la griglia copre la pista e i due raccordi
SENO, COSENO = math.sin(math.radians(ROTTA)), math.cos(math.radians(ROTTA))
LAT_M, LON_M = 110574.0, 111320.0 * math.cos(math.radians(LAT))


RAPPEZZI = ((98, 159), (178, 239), (259, 319))                    # tre rettangoli d'asfalto rifatti in mezzo alla pista (v), u da -16 a 18


def fuori(v, u):
    """(est, nord) dal punto del luogo."""
    return v * SENO + u * COSENO, v * COSENO - u * SENO


def previsto(v, u):
    """dove può esserci cemento: la pista intera e i raccordi, che si stringono allontanandosi."""
    if u < -U0:
        return True
    if -634 < v < -602:
        return u < 78 or (v < -612 and u < 96)
    return 615 < v < 648 and u < 84 + max(0.0, (v - 615) * 1.45)


# ---------------------------------------------------------------- dalla foto

def leggi_foto(cartella):
    """raddrizza le foto in una striscia a 20 cm per punto, poi conta cemento, terra ed erba di ogni lastra."""
    passo = 0.2
    V, U = np.meshgrid(np.arange(V0 - 5, V0 + RIGHE * LATO + 5, passo), np.arange(U0 - 5, U0 + COLONNE * LATO, passo))
    E, N = fuori(V, U)
    img, d = np.zeros(V.shape + (3,), np.float32), np.full(V.shape, 1e9)
    for f in sorted(glob.glob(os.path.join(cartella, "*.jpg"))):
        m = re.match(r"([\d.]+)_([\d.]+)_([\d.]+)\.jpg$", os.path.basename(f))
        if not m:
            continue
        la, lo, mezzo = map(float, m.groups())
        im = np.asarray(Image.open(f).convert("RGB"), np.float32)
        n = im.shape[0]
        x, y = (E - (lo - LON) * LON_M) / mezzo, (N - (la - LAT) * LAT_M) / mezzo
        r = np.maximum(abs(x), abs(y))
        k = (r < 0.99) & (r < d)
        img[k] = im[((1 - y[k]) / 2 * n).astype(int), ((x[k] + 1) / 2 * n).astype(int)]
        d[k] = r[k]
    chiaro = img.mean(2)
    rosso = (img[..., 0] - img[..., 2]) / np.maximum(img.max(2), 1)            # la terra è arancione, il cemento no
    erba = (chiaro < 128) & (d < 1e9)
    terra = ~erba & (rosso > 0.235)
    righe = []
    for i in range(RIGHE):
        riga = ""
        for j in range(COLONNE):
            v, u = V0 + (i + 0.5) * LATO, U0 + (j + 0.5) * LATO
            k = np.s_[int((j * LATO + 5) / passo):int(((j + 1) * LATO + 5) / passo), int((i * LATO + 5) / passo):int(((i + 1) * LATO + 5) / passo)]
            if not previsto(v, u) or (d[k] > 1e8).any():
                riga += "."
                continue
            e, t, c = erba[k].mean(), terra[k].mean(), chiaro[k][~erba[k]].mean() if (~erba[k]).any() else 0
            grigio = any(p < v < q for p, q in RAPPEZZI) and -16 < u < 18
            if t > 0.62 and u > -U0:
                riga += "."                                                    # dei raccordi manca un pezzo; la pista è tutta intera
            elif t > 0.30 and u > -U0 or t > 0.12 and 0 < j < 13:
                riga += "3"                                                    # sbriciolata
            elif u > -U0 and e < 0.10 or grigio and e < 0.10:
                riga += "4" if grigio or c < 188 else "0"                      # asfalto
            else:
                riga += "2" if e > 0.075 or j in (0, 13) and e + t > 0.15 else "1" if e > 0.012 else "0"
        righe.append(riga.rstrip("."))
    # ciuffi: dove l'erba riempie un quadretto di 80 cm; cespugli: dove ne riempie uno di 2 metri
    ciuffi, cespugli = [], []
    n = int(2.0 / passo)
    h, w = erba.shape[0] // n, erba.shape[1] // n
    media = erba[:h * n, :w * n].reshape(h, n, w, n).mean((1, 3))
    for a, b in zip(*np.nonzero(media > 0.55)):
        v, u = V[0, b * n + n // 2], U[a * n + n // 2, 0]
        if previsto(v, u) and -27.5 < u:
            cespugli.append((round(float(v), 1), round(float(u), 1), round(0.55 + float(media[a, b]) * 0.75, 2)))
    n = int(0.8 / passo)
    h, w = erba.shape[0] // n, erba.shape[1] // n
    media = erba[:h * n, :w * n].reshape(h, n, w, n).mean((1, 3))
    for a, b in zip(*np.nonzero(media > 0.45)):
        v, u = V[0, b * n + n // 2], U[a * n + n // 2, 0]
        if previsto(v, u) and -27.0 < u and abs(v) < 652:
            ciuffi.append((round(float(v), 1), round(float(u), 1)))
    os.makedirs(os.path.dirname(SORGENTE), exist_ok=True)
    with open(SORGENTE, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"_nota": "Letto dalle ortofoto 2023 di Regione Puglia - SIT Puglia con Tools/pista_guerra.py --foto. Righe lungo la pista, colonne di traverso: "
                            "0 sana, 1 un po' d'erba, 2 tanta erba, 3 sbriciolata, 4 rappezzo d'asfalto, . niente", "righe": righe, "ciuffi": ciuffi, "cespugli": cespugli}, f)
    print("lastre:", {c: sum(r.count(c) for r in righe) for c in "01234"}, "ciuffi", len(ciuffi), "cespugli", len(cespugli))


# ---------------------------------------------------------------- disegni delle lastre: ogni foglio ha quattro lastre da 128 punti

def macchie(rng, n, celle):
    """rumore liscio che si ripete ai bordi."""
    a = rng.random((celle, celle))
    x = np.arange(n) * celle / n
    i = x.astype(int)
    t = (x - i) ** 2 * (3 - 2 * (x - i))
    r = a[i] * (1 - t)[:, None] + a[(i + 1) % celle] * t[:, None]
    return r[:, i] * (1 - t) + r[:, (i + 1) % celle] * t - 0.5


def crepa(rng, maschera, x, y, giro, passi):
    for _ in range(passi):
        giro += rng.normal(0, 0.35)
        x, y = x + math.cos(giro), y + math.sin(giro)
        if not (1 <= x < 127 and 1 <= y < 127):
            return
        maschera[int(y), int(x)] = 1
        if rng.random() < 0.015:
            crepa(rng, maschera, x, y, giro + rng.choice((-1, 1)) * 1.2, passi // 2)


def lastra(tipo, k):
    """una lastra da 128 x 128: x di traverso (fughe ai due lati), y lungo la pista (giunto in basso solo nella variante 3)."""
    n = 128
    rng = np.random.default_rng(1943 + tipo * 10 + k)
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32)
    fine, medio, largo = rng.random((n, n)) - 0.5, macchie(rng, n, 16), macchie(rng, n, 5)
    base = np.array((156, 153, 146) if tipo == 4 else (177, 169, 151), np.float32) + (-9, 5, -3, 8)[k]
    im = base + (fine * (16 if tipo == 4 else 11) + medio * 20 + largo * 30)[..., None] * (1.0, 1.0, 0.95)
    if tipo != 4:                                                              # scopate della staggia, di traverso
        im += (np.repeat(rng.random(n // 2) - 0.5, 2) * 5)[:, None, None]
        im -= np.clip((macchie(rng, n, 9) + macchie(rng, n, 22) * 0.6 - 0.10) * 3, 0, 1)[..., None] * (24, 23, 19)                    # patina scura di ottant'anni
        bordo = np.clip(1 - np.minimum(X, n - 1 - X) / (6 + 16 * (macchie(rng, n, 12) + 0.5)), 0, 1)[..., None]                    # terra portata dal vento lungo le fughe
        im = im * (1 - bordo * 0.45) + np.array((146, 124, 94), np.float32) * bordo * 0.45
    scuro = np.zeros((n, n), np.float32)
    for _ in range({0: 1 + k % 2, 1: 1 + k % 2, 2: 2, 3: 0, 4: k // 2}[tipo]):
        crepa(rng, scuro, rng.integers(10, 118), rng.integers(0, 2) * 110 + 8, rng.uniform(0, 6.28), int(rng.integers(50, 150)))
    fuga = np.zeros((n, n), np.float32)
    if tipo != 4 or k > 1:
        fuga[:, :2] = fuga[:, -1:] = 1
    if k == 3:
        fuga[-2:] = fuga[:1] = 1
    fuga *= 0.55 + 0.45 * (macchie(rng, n, 24) > -0.15)
    if tipo == 3:                                                              # spaccata: pezzi ad angoli vivi, qualcuno non c'è più e si vede la terra
        punti = np.stack([rng.uniform(0, n, 17), rng.uniform(0, n, 17)], 1)
        storto_x, storto_y = X + macchie(rng, n, 16) * 9, Y + macchie(rng, n, 16) * 9
        d = np.sort(np.hypot(storto_x[..., None] - punti[:, 0], storto_y[..., None] - punti[:, 1]), -1)
        chi = np.hypot(storto_x[..., None] - punti[:, 0], storto_y[..., None] - punti[:, 1]).argmin(-1)
        largo_fuga = 1.6 + 3.2 * rng.random(17)[chi]
        manca = (rng.random(17) < 0.22)[chi] & (X > 5) & (X < n - 5)
        im += ((rng.random(17) - 0.5) * 20)[chi][..., None]
        terra = np.array((150, 122, 88), np.float32) + (fine * 34 + medio * 26)[..., None]
        buco = np.clip(np.maximum(manca * 1.0, (largo_fuga - (d[..., 1] - d[..., 0])) * 0.8), 0, 1)
        im = im * (1 - buco[..., None]) + terra * buco[..., None]
        orlo = np.clip(np.roll(buco, 2, 0) - buco, 0, 1)                       # l'ombra dello spessore del cemento
        im -= orlo[..., None] * 46
        scuro = np.maximum(scuro, (buco > 0.6) * 0.35)
    im -= (np.maximum(fuga * 62, scuro * (0 if tipo == 3 else 52)))[..., None] * (0.92, 1.0, 1.08)
    # i ciuffi nascono nelle fughe, nelle crepe e nella terra scoperta: steli corti che partono a raggiera
    dove = np.argwhere(np.maximum(fuga * {0: 0.5, 1: 1, 2: 1, 3: 0.5, 4: 0.3}[tipo], scuro) > rng.random((n, n)))
    for y, x in dove[rng.integers(0, len(dove), {0: 3, 1: 13, 2: 44, 3: 46, 4: 1}[tipo])] if len(dove) else ():
        r = rng.uniform(2.0, {0: 3, 1: 5, 2: 7.5, 3: 7, 4: 3}[tipo])
        verde = np.array((96, 101, 48), np.float32) if rng.random() < 0.6 else np.array((158, 140, 82), np.float32)      # verde o già secca
        for _ in range(int(r * 7)):
            g, l = rng.uniform(0, 6.283), rng.uniform(0.4, 1.0) * r
            colore = verde * rng.uniform(0.62, 1.25)
            for s in np.linspace(0, l, int(l) + 2):
                i, j = int(y + math.sin(g) * s), int(x + math.cos(g) * s)
                if 0 <= i < n and 0 <= j < n:
                    im[i, j] = im[i, j] * 0.2 + colore * (0.72 + 0.4 * s / r) * 0.8
    return np.clip(im, 0, 255).astype(np.uint8)


def disegni():
    cartella = os.path.join(RES, "Textures", "props")
    esempio = open(os.path.join(cartella, "aer_cemento.png.meta"), encoding="utf-8", newline="").read()
    for tipo in range(5):
        f = os.path.join(cartella, f"pista_lastre_{tipo}.png")
        foglio = np.vstack([np.hstack([lastra(tipo, 2), lastra(tipo, 3)]), np.hstack([lastra(tipo, 0), lastra(tipo, 1)])])      # v = 0 è in basso
        Image.fromarray(foglio).save(f, optimize=True)
        guid = hashlib.md5(f"salento:pista_lastre_{tipo}".encode()).hexdigest()
        with open(f + ".meta", "w", encoding="utf-8", newline="") as g:
            g.write(re.sub(r"guid: \w{32}", "guid: " + guid, esempio, count=1))


# ---------------------------------------------------------------- dati per il gioco

def main():
    if "--foto" in sys.argv:
        leggi_foto(sys.argv[sys.argv.index("--foto") + 1])
    with open(SORGENTE, encoding="utf-8") as f:
        d = json.load(f)
    piatto = lambda gruppi, k: [int(round(x * 10)) if i < 2 else int(round(x * 100)) for g in gruppi for i, x in enumerate(g[:k])]
    fine = V0 + RIGHE * LATO
    esito = {"_nota": "Scritto da Tools/pista_guerra.py: non toccare a mano. Lastre: 0 sana, 1 e 2 con l'erba, 3 sbriciolata, 4 asfalto, . niente. Ciuffi (v, u) e cespugli (v, u, scala) in decimetri e centesimi.",
             "rotta": ROTTA, "lato": LATO, "v0": V0, "u0": U0, "righe": d["righe"], "ciuffi": piatto(d["ciuffi"], 2), "cespugli": piatto(d["cespugli"], 3)}
    with open(os.path.join(RES, "pista_guerra.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(esito, f, ensure_ascii=False, separators=(",", ":"))
    giro = [(V0 - 6, U0 - 8), (fine + 3, U0 - 8), (fine + 3, 126), (630, 126), (606, 92), (606, -U0 + 8), (-594, -U0 + 8), (-594, 84), (-604, 102), (-642, 102), (-642, -U0 + 8), (V0 - 6, -U0 + 8)]
    print("clearArea:", ";".join("%.1f,%.1f" % fuori(*p) for p in giro))
    print("fine della stradina: est %.1f, nord %.1f dal punto" % fuori(645, 130))
    disegni()


if __name__ == "__main__":
    main()
