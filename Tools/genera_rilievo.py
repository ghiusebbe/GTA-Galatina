#!/usr/bin/env python3
"""
Rilievo vero del Salento: quote del terreno nelle coordinate di gioco.

  Assets/Salento/Resources/Salento/rilievo.bytes   griglia delle quote (la legge Scripts/World/Rilievo.cs)
  Docs/Salento/rilievo_anteprima.png               anteprima a colori (controllo a occhio)

Le quote vengono dal modello Copernicus DEM GLO-30 (ESA, 30 m), scaricato una volta in Tools/dem_cache/.
La mappa di gioco ha due scale (vedi GeoProjection.cs): fra i paesi 1 m di gioco = 1/mapScale m veri,
dentro i paesi 1:1. Qui ogni nodo della griglia di gioco viene riportato al suo punto vero:
  - dentro un paese: centro del paese + metri veri (scala 1:1), quindi il paese ha le sue pendenze vere;
  - fuori: scala della mappa, piegata come la costa attorno ai paesi di mare (proiezione.Piega); attorno al paese le due quote si raccordano in una fascia.
La quota resta quella vera (Galatina ~75 m, le serre ~150 m): fra i paesi le salite risultano più ripide del vero,
perché le distanze sono accorciate.

Poi:
  - paesi in MISURATI: il terreno passa per le quote al piede delle case della Carta Tecnica Regionale (Tools/ctr_cache/) o, meglio,
    per quelle di vie e case del Database Topografico (Tools/dbt_cache/<paese>_quote.json, le scarica Tools/quote_vie.py), meno
    quelle scartate in sorgenti/terrapieni.json; i binari dentro il paese seguono la media delle misure attorno (quote_binari).
    Il satellite ha un punto ogni 30 m e comprende i tetti: resta 2-4 m più alto, fa gobbe che non ci sono e liscia i gradini
    delle colline (a Tuglie la salita dietro piazza Garibaldi, 10 m in 60, era quasi sparita). Lì i monumenti stanno alla quota
    vera della strada (castelli col fossato: quella attorno allo scavo) e le strade fra i paesi entrano alla quota della via;
  - costa: su spiagge, banchine e rive basse la terra arriva al mare a quota 0; dove la costa vera è di roccia e a
    picco resta alta fino all'orlo (fino a ALTA_MAX, vedi scogliere()) e la parete la costruisce Scripts/World/Riva.cs;
  - porti: piano a pelo d'acqua attorno ai luoghi "porto";
  - luoghi con un modello 3D o un monumento: spiazzo in piano sotto il modello;
    (su un pendio ripido il luogo può avere in world.json "spianata": {"quota": m sul mare, "piano": raggio in piano,
    "raccordo": raggio a cui torna la quota vera}, come punta_palascia: niente scarpate a monte del modello;
    con "netta": true lo spiazzo resta in piano anche se attorno è ripido; con "giro": "x,y;x,y;..." (metri dal luogo) al posto dei
    due raggi vanno in piano solo i nodi della griglia dentro quel giro, gli altri restano veri: il piazzale e il faro di Leuca;
    con "vero": raggio in cui il pendio è quello misurato, a grandezza vera, dalle quote di sorgenti/<id>/quote.json, e "raccordo": un edificio
    sull'orlo di una collina fuori dai paesi, come taviano_castelforte);
  - strade fra i paesi: il terreno è spianato di traverso lungo la strada e il profilo è addolcito; dove una spiaggia è a ridosso
    dell'asfalto la strada scende al livello della marina e risale (RIDOSSO, QUOTA_MARINA), se no la sabbia resterebbe in cima a una parete;
  - pendenza massima limitata (auto e pedoni devono poter salire ovunque).

Uso:  python3 Tools/genera_rilievo.py        (rilanciarlo dopo aver cambiato in world.json costa, paesi, luoghi
                                              o strade, o dopo genera_minimappa.py che rifà strade.json)
Richiede numpy e pillow (pip install numpy pillow).
"""
import json
import math
import os
import struct
import sys
import urllib.request
from functools import partial

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrapieni  # noqa: E402
import zona  # noqa: E402
from proiezione import LARGHI, LUNGHI, Piega, Proiezione  # noqa: E402

Image.MAX_IMAGE_PIXELS = None

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
CACHE = os.path.join(QUI, "dem_cache")
ANTEPRIMA = os.path.join(QUI, "..", "Docs", "Salento", "rilievo_anteprima.png")
DEM_URL = "https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif"

CELLA = 25.0          # passo della griglia di gioco (m)
FINE = 5.0            # passo della maschera terra/mare (m): CELLA deve esserne un multiplo
MARGINE = 400.0       # bordo attorno alla costa (m)
M_LAT = 110574.0
M_LON = 111320.0

LARGO_RIVA = 20.0         # i primi metri dalla riva: in piano a quota 0 (spiagge, banchine)
PENDENZA_COSTA = 0.5      # poi la terra può salire al massimo così (scarpata delle coste alte)
PENDENZA_MAX = 0.30       # pendenza massima del terreno lontano dalla costa
PENDENZA_VERA = 0.90      # ... e dentro i paesi misurati, dove il pendio è quello vero (Via Falco a Santa Maria scendeva di 6 metri)
ALTA_MAX = 26.0           # m: parete più alta a picco sul mare (il resto della salita è il pendio dietro)
PENDENZA_STRADA = 0.10    # pendenza massima lungo le strade fra i paesi
FASE = 2.2317817686       # m: a che punto dei 5 cade quello più a sud (così le quote sono rimaste quelle di prima del cambio). Vedi scogliere()
RIDOSSO, QUOTA_MARINA = 32.0, 1.2   # m: una strada con una spiaggia a meno di RIDOSSO dal bordo lì passa a QUOTA_MARINA, non più in alto
# paesi a picco sul mare: pendenza che si lascia com'è, salita massima dietro la riva e larghezza della riva (gli altri: i tre numeri sopra)
RIPIDI = {"castro": (0.9, 1.5, 8.0), "leuca": (1.1, 2.5, 6.0), "otranto": (1.1, 2.5, 6.0)}
# paesi con curve di livello e quote misurate fino in riva: sugli scogli vale il pendio vero. Il satellite 30 m più in là faceva una parete di 20 metri
# dove a Castro e a Leuca, a levante, si scende fino all'acqua
RIVA_MISURATA = {"castro", "leuca"}
# dove si ferma la scarpata delle strade fra i paesi, in metri dal bordo del paese (negativi = dentro): fuori, se no storta le ultime vie. A Santa
# Maria un po' dentro: la litoranea ci gira attorno a un pendio, e fermandosi prima penderebbe di lato anche del 38%. A San Foca e a Gallipoli
# del tutto dentro: appena fuori il terreno cala verso il mare accorciato, e porterebbe giù anche la via principale
SCARPATE = {"santamaria": (-25.0, 15.0), "sanfoca": (-50.0, 0.0), "gallipoli": (-50.0, 0.0)}
SCARPATA = (0.0, 40.0)
FERMI = {"portoselvaggio"}   # luoghi delle missioni a due passi da un paese (Santa Caterina): il terreno resta il loro
STRETTI = {"tuglie"}         # paesi con una strada o i binari a ridosso: le loro colline si fermano a 150 m dal bordo
# paesi col terreno corretto sulle quote misurate della Carta Tecnica (vedi quote_misurate()): tutti
MISURATI = {"galatina", "noha", "soleto", "sogliano", "cutrofiano", "corigliano", "melpignano", "maglie", "lecce", "copertino",
            "nardo", "galatone", "ugento", "casarano", "corsano", "tricase", "salice", "aradeo", "tuglie", "gallipoli", "otranto",
            "castro", "leuca", "portocesareo", "sancataldo", "torrecolimena", "torresangiovanni", "santamaria", "sanfoca", "squinzano", "frigole", "sanpancrazio"}
LUOGHI_IN_PIANO = {"castello", "palazzo", "piazza", "masseria", "cava", "pineta", "guglia", "frantoio", "fornace",
                   "porta", "faro", "pasticceria", "bar", "casa"}


# ---------------------------------------------------------------------------------------------- DEM

def carica_dem(lat0, lat1, lon0, lon1):
    """Mosaico delle tessere da 1 grado che coprono il riquadro. Ritorna (quote, lat in alto, lon a sinistra)."""
    os.makedirs(CACHE, exist_ok=True)
    la0, la1, lo0, lo1 = math.floor(lat0), math.floor(lat1), math.floor(lon0), math.floor(lon1)
    righe = []
    for la in range(la1, la0 - 1, -1):
        riga = []
        for lo in range(lo0, lo1 + 1):
            nome = f"N{la:02d}_00_E{lo:03d}"
            file = os.path.join(CACHE, nome + ".tif")
            if not os.path.exists(file):
                n = f"Copernicus_DSM_COG_10_{nome}_00_DEM"
                print("scarico", n)
                try:
                    req = urllib.request.Request(DEM_URL.format(n=n), headers={"User-Agent": "salento-map-importer/1.0"})
                    with urllib.request.urlopen(req, timeout=300) as r, open(file, "wb") as f:
                        f.write(r.read())
                except Exception as e:   # tessera tutta di mare: non esiste
                    print("  manca (mare?):", e)
            if os.path.exists(file):
                a = np.asarray(Image.open(file), dtype=np.float32)
                if a.shape != (3600, 3600):
                    a = np.asarray(Image.fromarray(a).resize((3600, 3600), Image.BILINEAR), dtype=np.float32)
            else:
                a = np.zeros((3600, 3600), np.float32)
            riga.append(a)
        righe.append(np.hstack(riga))
    return np.vstack(righe), la1 + 1.0, float(lo0)


def sfoca(a, sigma):
    """Sfocatura gaussiana separabile (bordi ripetuti)."""
    if sigma <= 0:
        return a
    r = max(1, int(math.ceil(sigma * 3)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    for asse in (0, 1):
        p = np.pad(a, [(r, r) if i == asse else (0, 0) for i in (0, 1)], mode="edge")
        out = np.zeros_like(a, dtype=np.float64)
        for i, w in enumerate(k):
            out += w * (p[i:i + a.shape[0], :] if asse == 0 else p[:, i:i + a.shape[1]])
        a = out.astype(np.float32)
    return a


def filtro(a, n, fn):
    """Minimo o massimo su una finestra n x n."""
    r = n // 2
    for asse in (0, 1):
        p = np.pad(a, [(r, r) if i == asse else (0, 0) for i in (0, 1)], mode="edge")
        out = a.copy()
        for i in range(n):
            out = fn(out, p[i:i + a.shape[0], :] if asse == 0 else p[:, i:i + a.shape[1]])
        a = out
    return a


def campiona(a, r, c):
    """Bilineare su indici frazionari (riga, colonna)."""
    r = np.clip(r, 0, a.shape[0] - 1.001)
    c = np.clip(c, 0, a.shape[1] - 1.001)
    r0 = np.floor(r).astype(np.int64)
    c0 = np.floor(c).astype(np.int64)
    fr = (r - r0).astype(np.float32)
    fc = (c - c0).astype(np.float32)
    return (a[r0, c0] * (1 - fr) * (1 - fc) + a[r0, c0 + 1] * (1 - fr) * fc
            + a[r0 + 1, c0] * fr * (1 - fc) + a[r0 + 1, c0 + 1] * fr * fc)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def distanza(dentro, passo, massimo):
    """Distanza (m) dal bordo per le celle 'dentro', a passi di dilatazione (metrica a ottagono), fino a 'massimo'."""
    d = np.full(dentro.shape, massimo, np.float32)
    fuori = ~dentro
    d[fuori] = 0
    fronte = fuori.copy()
    n = int(massimo / passo)
    for i in range(1, n + 1):
        p = np.pad(fronte, 1, mode="edge")
        if i % 2:   # croce
            nuovo = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        else:       # quadrato
            nuovo = (p[:-2, :-2] | p[:-2, 1:-1] | p[:-2, 2:] | p[1:-1, :-2] | p[1:-1, 2:]
                     | p[2:, :-2] | p[2:, 1:-1] | p[2:, 2:])
        nuovo &= ~fronte
        if not nuovo.any():
            break
        d[nuovo] = (i - 0.5) * passo * 1.1   # 1.1: la metrica a ottagono sottostima le diagonali
        fronte |= nuovo
    return d


# ---------------------------------------------------------------------------------------------- mondo

def sulla_riva(costa, x, z):
    """Il punto della linea di costa più vicino."""
    A = np.array(costa, np.float64)
    D = np.roll(A, -1, axis=0) - A
    t = np.clip(((np.array((x, z)) - A) * D).sum(1) / np.maximum((D ** 2).sum(1), 1e-9), 0, 1)
    P = A + t[:, None] * D
    return tuple(P[np.hypot(P[:, 0] - x, P[:, 1] - z).argmin()])


def pareti_date(mondo, pro):
    """Le punte di Tools/sorgenti/punte.json con "parete" (metri, uno per ogni punto di "giro"): [(riva in coordinate di gioco, altezze)]."""
    with open(os.path.join(QUI, "sorgenti", "punte.json"), encoding="utf-8") as f:
        punte = [p for p in json.load(f)["punte"] if "parete" in p]
    ris = []
    for p in punte:
        gx, gz = (float(v) for v in pro.gioco(p["lat"], p["lon"]))
        ris.append((np.array(p["giro"], np.float64) + (gx, gz), np.array(p["parete"], np.float64)))
    return ris


def vicino_alla(linea, valori, x, z):
    """Distanza dei punti (x, z) dalla linea, e il valore della linea (uno per vertice) nel punto più vicino."""
    meglio, preso = np.full(len(x), 1e9), np.zeros(len(x))
    for a, b, va, vb in zip(linea, linea[1:], valori, valori[1:]):
        u = b - a
        t = np.clip(((x - a[0]) * u[0] + (z - a[1]) * u[1]) / max(float(u @ u), 1e-9), 0, 1)
        d = np.hypot(x - a[0] - t * u[0], z - a[1] - t * u[1])
        preso = np.where(d < meglio, va + (vb - va) * t, preso)
        meglio = np.minimum(meglio, d)
    return meglio, preso


def scogliere(mondo, pro, vero, paesi, costa, quota, X, Z):
    """Quanto è alta la terra a picco sul mare, per ogni nodo vicino alla costa: 0 = riva bassa, se no la quota vera a una
    trentina di metri (veri) dall'acqua. Solo dove la riva è di roccia: mai su spiagge, banchine, porti e mura.
    Restituisce anche i punti (x, z) delle spiagge fuori dai paesi, uno ogni 5 m di costa."""
    dati = open(os.path.join(RES, "suolo.bytes"), "rb").read()
    sx, sz, a0, b0, sc = struct.unpack("<iifff", dati[4:24])
    classe = np.frombuffer(dati[24:24 + sx * sz], np.uint8).reshape(sz, sx)

    tratti = []                                      # (punti di gioco con la terra a sinistra, metri veri per metro di gioco, roccia?)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(costa, costa[1:] + costa[:1]))
    giro = costa if area > 0 else costa[::-1]
    tratti.append((giro + giro[:1], None, None))
    mare = [p for p in paesi if (p["osm"] or {}).get("costa")]
    for p in mare:
        for t in p["osm"]["costa"]:
            pts = t["points"]
            tratti.append(([(p["cx"] + pts[i], p["cz"] + pts[i + 1]) for i in range(0, len(pts) - 1, 2)], p, t["kind"] == "scoglio"))

    s_x, s_z, s_h, s_ferma, spiagge = [], [], [], [], []
    for pts, paese, roccia in tratti:
        P = np.array(pts, np.float64)
        seg = np.hypot(*np.diff(P, axis=0).T)
        lung = np.concatenate([[0], np.cumsum(seg)])
        if lung[-1] < 1:
            continue
        # la costa si misura ogni 5 m a partire dal suo punto più a sud, che non si muove mai: dall'angolo della mappa, allungandola
        # si spostavano tutte le misure fino a Leuca, e con loro qualche scogliera
        s = np.arange((lung[P[:, 1].argmin()] - FASE) % 5.0 if paese is None else 0.0, lung[-1], 5.0)
        lato = seg[np.minimum(np.searchsorted(lung, s, side="right") - 1, len(seg) - 1)]
        x, z = np.interp(s, lung, P[:, 0]), np.interp(s, lung, P[:, 1])
        dx = np.interp(s + 12, lung, P[:, 0]) - np.interp(s - 12, lung, P[:, 0])
        dz = np.interp(s + 12, lung, P[:, 1]) - np.interp(s - 12, lung, P[:, 1])
        n = np.maximum(np.hypot(dx, dz), 1e-6)
        nx_, nz_ = -dz / n, dx / n                   # verso terra
        cosl = math.cos(math.radians(mondo["origin"]["lat"]))
        if paese is None:
            la, lo = vero(x, z)
        else:
            la, lo = paese["lat"] + (z - paese["cz"]) / M_LAT, paese["lon"] + (x - paese["cx"]) / (M_LON * cosl)
        dentro = lambda metri: quota(la + nz_ * metri / M_LAT, lo + nx_ * metri / (M_LON * cosl))
        # la linea di costa è semplificata (80 m veri): si entra finché non comincia la terra, poi si guarda 25-40 m più in là
        inizio = np.full(len(s), 120.0)
        for metri in np.arange(105.0, -1.0, -15.0):
            inizio[dentro(metri) > 0.3] = metri
        v = 0.5 * dentro(inizio + 25.0) + 0.5 * dentro(inizio + 40.0)
        if len(v) > 9:                                # niente dente di sega fra un punto e l'altro
            v = np.convolve(np.pad(v, 4, mode="edge"), np.array([1, 2, 3, 4, 4, 4, 3, 2, 1]) / 24.0, mode="valid")
        # sotto i 3 metri è riva bassa; il tetto è l'altezza di una bella parete, il resto del salto lo fa il pendio dietro
        alt = np.minimum(v * 0.85, ALTA_MAX) * smoothstep(3.0, 6.5, v)
        if paese is None:
            for riva, alte in pareti_date(mondo, pro):   # punte con l'altezza della parete scritta a mano (Torre dell'Alto)
                d, q = vicino_alla(riva, alte, x, z)
                alt = np.where(d < 1.0, q, alt)
            r, c = np.round((z - b0) / sc).astype(int), np.round((x - a0) / sc).astype(int)
            ok = (r >= 0) & (c >= 0) & (r < sz) & (c < sx)
            alt[~ok] = 0
            sabbia = np.zeros(len(s), bool)
            sabbia[ok] = classe[r[ok], c[ok]] == 5
            alt[sabbia] = 0
            fuori = lato < 1500                        # i lati lunghissimi sono il bordo della mappa, non mare
            alt[~fuori] = 0
            for p in mare:
                fuori &= zona.fuori(p, x - p["cx"], z - p["cz"]) > 0
            x, z, alt, sabbia = x[fuori], z[fuori], alt[fuori], sabbia[fuori]
            spiagge.append(np.column_stack((x[sabbia], z[sabbia])))
        elif not roccia:
            alt[:] = 0
        s_x.append(x); s_z.append(z); s_h.append(alt)
        s_ferma.append(sabbia if paese is None else np.full(len(x), not roccia))
    s_x, s_z, s_h, s_ferma = (np.concatenate(v) for v in (s_x, s_z, s_h, s_ferma))

    # giù fino a zero prima di spiagge, porti e mura: a 1 m di quota ogni 1,2 m di costa
    basse = [(x, z, 12.0) for x, z in zip(s_x[s_ferma][::2], s_z[s_ferma][::2])]
    for poi in mondo["pois"]:
        if poi.get("landmark") == "porto" and not poi.get("town"):
            x, z = pro.gioco(poi["lat"], poi["lon"])
            basse.append((*sulla_riva(costa, x + poi.get("offset", {}).get("x", 0.0), z + poi.get("offset", {}).get("y", 0.0)), 45.0))
    B = np.array(basse)
    for i in range(0, len(s_x), 512):
        d = np.hypot(s_x[i:i + 512, None] - B[None, :, 0], s_z[i:i + 512, None] - B[None, :, 1]) - B[None, :, 2]
        s_h[i:i + 512] = np.minimum(s_h[i:i + 512], np.maximum(0.0, d.min(axis=1)) / 1.2)

    # dai punti della costa ai nodi della griglia: media pesata con la distanza
    somma, pesi = np.zeros(X.shape), np.zeros(X.shape)
    raggio = 4
    ci, ri = np.round((s_x - X[0, 0]) / CELLA).astype(int), np.round((s_z - Z[0, 0]) / CELLA).astype(int)
    for dr in range(-raggio, raggio + 1):
        for dc in range(-raggio, raggio + 1):
            r, c = ri + dr, ci + dc
            ok = (r >= 0) & (c >= 0) & (r < X.shape[0]) & (c < X.shape[1])
            w = np.exp(-((X[r[ok], c[ok]] - s_x[ok]) ** 2 + (Z[r[ok], c[ok]] - s_z[ok]) ** 2) / (2 * 18.0 ** 2))
            np.add.at(somma, (r[ok], c[ok]), w * s_h[ok])
            np.add.at(pesi, (r[ok], c[ok]), w)
    alta = np.where(pesi > 1e-4, somma / np.maximum(pesi, 1e-9), 0.0)
    alta[alta < 0.4] = 0.0
    km = lambda m: (s_h > m).sum() * 5.0 / 1000
    print(f"costa a picco: {km(3):.1f} km sopra i 3 m, {km(10):.1f} sopra i 10, {km(20):.1f} sopra i 20 (massimo {s_h.max():.0f} m)")
    return alta, np.concatenate(spiagge)


def riva_misurata(p, h, alta, X, Z):
    """L'orlo della costa (vedi scogliere()) di un paese di RIVA_MISURATA: attorno agli scogli è il terreno misurato, che verso il mare
    scende quanto scende davvero. Vicino a spiagge, banchine e massi, e fuori dal paese, resta quello di prima."""
    x, y = X - p["cx"], Z - p["cz"]
    i, j = np.where(zona.fuori(p, x, y) < CELLA)
    d = {}
    for scoglio in (True, False):
        riva = np.array([q for t in p["osm"]["costa"] if (t["kind"] == "scoglio") == scoglio
                         for a, b in zip(terrapieni.coppie(t["points"]), terrapieni.coppie(t["points"])[1:])
                         for q in np.linspace(a, b, max(2, int(math.dist(a, b) / 4)))])
        d[scoglio] = np.hypot(x[i, j, None] - riva[:, 0], y[i, j, None] - riva[:, 1]).min(axis=1)
    w = (1.0 - smoothstep(50.0, 75.0, d[True])) * smoothstep(20.0, 45.0, d[False]) * (1.0 - smoothstep(-20.0, 10.0, zona.fuori(p, x[i, j], y[i, j])))
    alta = alta.copy()
    alta[i, j] += (np.maximum(h[i, j], 0.0) - alta[i, j]) * w
    print(f"{p['id']}, scogli alla quota misurata: {(w > 0.5).sum()} nodi, fino a {alta[i, j][w > 0.5].max():.0f} m")
    return alta


def quote_binari(p, P, scarto, terreno):
    """La quota dei binari dentro un paese: la media delle misure attorno, lisciata su un centinaio di metri. Le misure prese vicino ai
    binari sono spesso ponti, rampe, sottopassi e marciapiedi: seguendole una per una la ferrovia farebbe le montagne russe.
    P = quote buone, scarto = quanto stanno sopra il terreno di partenza, terreno(x, y) = la sua quota. Restituisce [x, y, quota]."""
    s = {}
    for w in p["osm"]["ways"]:
        v = np.array(w["points"], np.float64).reshape(-1, 2) if w["kind"] == "rail" else ()
        for a, b in zip(v[:-1], v[1:]):
            for u in np.linspace(0, 1, max(2, int(math.dist(a, b) / 8) + 1)):
                x, y = a + (b - a) * u
                s[round(x / 6), round(y / 6)] = (x, y)
    s = np.array(list(s.values())).reshape(-1, 2)
    if not len(s):
        return np.zeros((0, 3))
    fila = np.argsort(P[:, 0])
    da, a_ = np.searchsorted(P[fila, 0], s[:, 0] - 40), np.searchsorted(P[fila, 0], s[:, 0] + 40)
    q = np.full(len(s), np.nan)
    for i, (x, y) in enumerate(s):
        v = fila[da[i]:a_[i]]
        d = np.hypot(P[v, 0] - x, P[v, 1] - y)
        v, d = v[d < 40], d[d < 40]
        if len(v) > 3:
            q[i] = np.median(scarto[v]) if len(v) < 8 else np.average(np.clip(scarto[v], *np.percentile(scarto[v], (25, 75))), weights=np.exp(-(d / 20) ** 2) + 1e-6)
    noto = ~np.isnan(q)
    q = q[noto] + terreno(s[noto, 0], s[noto, 1])
    out = []
    for x, y in s:
        w = np.exp(-(np.hypot(s[noto, 0] - x, s[noto, 1] - y) / 60) ** 2)
        if w.sum() > 0.05:
            out.append((x, y, (w * q).sum() / w.sum()))
    return np.array(out).reshape(-1, 3)


def quote_misurate(h, x0, z0, X, Z, p, peso, scavi=()):
    """Corregge il terreno di un paese con le quote al piede delle case (Carta Tecnica Regionale 1:5.000, Regione Puglia) oppure,
    dove c'è dbt_cache/<paese>_quote.json (Tools/quote_vie.py), con le quote dei bordi delle vie e di tutti gli angoli delle case.

    Si sommano al terreno gli scarti dai punti misurati, in tre giri con un raggio sempre più stretto: dove non ci sono punti
    resta lo scarto medio del paese. peso = 1 dentro il paese, 0 fuori. scavi = giri dei fossati: le quote prese sul loro
    fondo non contano (il fondo lo fa il modello del castello, il terreno deve restare alla quota della strada)."""
    f = os.path.join(QUI, "dbt_cache", p["id"] + "_quote.json")
    fitte = os.path.exists(f)
    P = (terrapieni.quote_vie(p["id"]) if fitte else
         np.array(json.load(open(os.path.join(QUI, "ctr_cache", p["id"] + ".json"), encoding="utf-8"))["piedi"], np.float64))
    curve = terrapieni.quote_curve(p["id"])              # pendii e canaloni senza vie né case
    case = np.arange(len(P) + len(curve)) < len(P)
    P = np.concatenate([P, curve])
    px, pz, q = p["cx"] + P[:, 0], p["cz"] + P[:, 1], P[:, 2]
    r, c = (pz - z0) / CELLA, (px - x0) / CELLA
    buoni = (q > 0.5) & (campiona(peso, r, c) > 0.5)     # solo dentro il paese: fuori la mappa è in scala ridotta
    for giro in scavi:
        buoni &= ~terrapieni.dentro(giro, px, pz)
    if fitte:                                            # quello che sta su un livello rialzato lo sistemano i suoi nodi (terrapieni.json)
        for t in terrapieni.sorgenti().get(p["id"], {}).get("strati", []):
            giro = t.get("giro") or t["sinistra"] + t["destra"][::-1]                    # un ponte ha solo i due bordi
            buoni &= ~terrapieni.dentro([q[:2] for q in giro], P[:, 0], P[:, 1])
        if "lungomare" in terrapieni.sorgenti().get(p["id"], {}):      # sotto il muro del lungomare c'è la riva: la fa terrapieni.lungomare
            livelli = terrapieni.giri_lungomare(terrapieni.sorgenti()[p["id"]])
            su = np.any([terrapieni.dentro(t["giro"], P[:, 0], P[:, 1]) for t in livelli], axis=0)
            buoni &= su | (terrapieni.distanza([l for t in livelli for l in t["seg"] if l[2] != terrapieni.PORTA], P[:, 0], P[:, 1]) > 70)
    scarto = q - campiona(h, r, c)
    attorno, stona = (20, 1.8) if fitte else (45, 5.0)
    fila = np.argsort(np.where(case, px, np.inf))[:case.sum()]      # in fila da ponente a levante: si guardano solo i punti vicini
    da, a_ = np.searchsorted(px[fila], px - attorno), np.searchsorted(px[fila], px + attorno, side="right")
    for i in np.flatnonzero(case):                       # una quota letta male non fa una buca: via chi stona coi vicini
        v = fila[da[i]:a_[i]]
        v = v[(np.hypot(px[v] - px[i], pz[v] - pz[i]) < attorno) & buoni[v]]
        buoni[i] &= len(v) < 4 or abs(scarto[i] - np.median(scarto[v])) < stona
    conta = np.where(case, 1.0, 1.5)                     # le curve hanno un punto ogni 8 metri, le vie molti di più
    cortili = terrapieni.sorgenti().get(p["id"], {}).get("pesoCortili", 1.0)
    if fitte and cortili < 1.0:                          # dove le case stanno più in basso della via, comanda la via: se no viene storta
        conta[case & ~terrapieni.lungo_vie(p["id"], P[:, 0], P[:, 1])] = cortili
    px, pz, q, r, c, conta = px[buoni], pz[buoni], q[buoni], r[buoni], c[buoni], conta[buoni]
    s = terrapieni.sorgenti().get(p["id"], {})
    if fitte and p["osm"] and not {"strati", "lungomare"} & set(s):      # dove ci sono i livelli le vie accanto ai binari sono già a posto
        dalle_vie = conta < 1.5
        terreno = lambda x, y: campiona(h, (y + p["cz"] - z0) / CELLA, (x + p["cx"] - x0) / CELLA)
        B = quote_binari(p, np.stack([px - p["cx"], pz - p["cz"]], 1)[dalle_vie], (q - campiona(h, r, c))[dalle_vie], terreno)
        if len(B):
            tieni = np.array([np.abs(B[:, 0] + p["cx"] - x).min() > 25 or np.hypot(B[:, 0] + p["cx"] - x, B[:, 1] + p["cz"] - z).min() > (12 if v else 25)
                              for x, z, v in zip(px, pz, dalle_vie)])
            px, pz = np.append(px[tieni], B[:, 0] + p["cx"]), np.append(pz[tieni], B[:, 1] + p["cz"])
            q, conta = np.append(q[tieni], B[:, 2]), np.append(conta[tieni], np.full(len(B), 3.0))
            r, c = (pz - z0) / CELLA, (px - x0) / CELLA
    qui = np.argwhere(peso > 0)
    a0, b0 = qui.min(axis=0)
    a1, b1 = qui.max(axis=0) + 1
    zona_ = (slice(a0, a1), slice(b0, b1))
    prima = q - campiona(h, r, c)
    medio = float(np.median(prima))
    nuovo = h.astype(np.float64)
    nuovo[zona_] += medio
    for raggio in (70.0, 32.0, 18.0) + ((13.0, 13.0, 13.0) if fitte else ()):
        s = q - campiona(nuovo, r, c)
        wx = np.exp(-(X[a0, b0:b1][:, None] - px) ** 2 / (2 * raggio * raggio))      # la campana si divide in x e z: molto più svelto
        wz = np.exp(-(Z[a0:a1, b0][:, None] - pz) ** 2 / (2 * raggio * raggio)) * conta
        nuovo[zona_] += (wz * s) @ wx.T / (wz @ wx.T + 0.4)
    dopo = q - campiona(nuovo, r, c)
    print(f"{p['id']}: terreno corretto su {len(q)} quote misurate; scarto medio {-medio:+.1f} m, attorno alla media 90% entro "
          f"{np.percentile(np.abs(prima - medio), 90):.1f} m -> ora 90% entro {np.percentile(np.abs(dopo), 90):.1f} m")
    return h * (1 - peso) + nuovo * peso


def main():
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    lat0 = mondo["origin"]["lat"]
    cos0 = math.cos(math.radians(lat0))

    pro = Proiezione(mondo)
    gioco = pro.gioco

    costa = [gioco(p["lat"], p["lon"]) for p in mondo["coastline"]]
    xs, zs = [p[0] for p in costa], [p[1] for p in costa]
    # origine su multipli di 200 m: le celle stanno intere dentro quelle da 200 m di SalentoWorld.IsOnLand
    x0 = math.floor((min(xs) - MARGINE) / 200.0) * 200.0
    z0 = math.floor((min(zs) - MARGINE) / 200.0) * 200.0
    nx = int(math.ceil((max(xs) + MARGINE - x0) / CELLA)) + 1
    nz = int(math.ceil((max(zs) + MARGINE - z0) / CELLA)) + 1
    print(f"griglia {nx} x {nz} nodi da {CELLA:g} m, da ({x0:g}, {z0:g})")
    X, Z = np.meshgrid(x0 + np.arange(nx) * CELLA, z0 + np.arange(nz) * CELLA)   # [riga z, colonna x]

    paesi = []
    for t in mondo["towns"]:
        cx, cz = gioco(t["lat"], t["lon"])
        osm = None
        f = os.path.join(RES, "towns", t["id"] + ".json")
        if os.path.exists(f):
            osm = json.load(open(f, encoding="utf-8"))
        r = (osm or {}).get("radius") or t["radius"]
        paesi.append({"id": t["id"], "lat": t["lat"], "lon": t["lon"], "cx": cx, "cz": cz, "r": float(r), "osm": osm,
                      "radius": float(r), "lobi": (osm or t).get("lobi")})
    per_id = {p["id"]: p for p in paesi}

    # --- quote vere
    lats = [p["lat"] for p in mondo["coastline"]]
    lons = [p["lon"] for p in mondo["coastline"]]
    dem, lat_alto, lon_sx = carica_dem(min(lats) - 0.03, max(lats) + 0.03, min(lons) - 0.03, max(lons) + 0.03)
    # il modello Copernicus è "di superficie" (tetti e chiome comprese): un'apertura toglie i rialzi stretti
    suolo = filtro(filtro(dem, 3, np.minimum), 3, np.maximum)
    dem_paese = sfoca(suolo, 1.2)      # dentro i paesi (1:1)
    dem_costa = sfoca(suolo, 0.5)      # l'orlo delle scogliere
    dem_mappa = sfoca(suolo, 2.5)      # fra i paesi: una cella di gioco copre ~70 m veri

    def quota(d, lat, lon):
        return campiona(d, (lat_alto - lat) * 3600.0, (lon - lon_sx) * 3600.0)

    # fuori dai paesi la mappa è piegata come la costa (costa_osm.py): attorno a Otranto il mare vero starebbe sulla terra
    piega = Piega(pro, [(pro.metri(p["lat"], p["lon"]), partial(zona.raggio, p) if p["id"] in LARGHI else p["r"]) for p in paesi if (p["osm"] or {}).get("maskRuns") and p["id"] not in LUNGHI])
    rx, rz = piega.vero(X[::4, ::4], Z[::4, ::4])     # liscia: basta un punto ogni 100 m

    def vero(x, z):
        r, c = (z - z0) / (4 * CELLA), (x - x0) / (4 * CELLA)
        return lat0 + campiona(rz, r, c) / M_LAT, mondo["origin"]["lon"] + campiona(rx, r, c) / (M_LON * cos0)

    h = quota(dem_mappa, *vero(X, Z))
    somma, pesi = np.zeros_like(h), np.zeros_like(h)
    resto = np.ones_like(h)
    lontano = np.ones_like(h)            # 0 attorno ai FERMI: lì non arrivano le colline del paese accanto
    for poi in mondo["pois"]:
        if poi["id"] in FERMI:
            x, z = gioco(poi["lat"], poi["lon"])
            lontano = np.minimum(lontano, smoothstep(150.0, 300.0, np.hypot(X - x, Z - z)))
    for p in paesi:
        d = zona.fuori(p, X - p["cx"], Z - p["cz"]) + p["r"]
        r_in, r_out = p["r"] * 1.15, p["r"] * 1.15 + max(250.0, p["r"] * 0.5)
        if p["id"] in STRETTI:
            r_in, r_out = p["r"], p["r"] + 150.0
        qui = d < r_out
        if not qui.any():
            continue
        w = np.zeros_like(h)
        w[qui] = (1.0 - smoothstep(r_in, r_out, d[qui])) * np.maximum(lontano[qui], 1.0 - smoothstep(0.0, 60.0, d[qui] - p["r"]))
        hp = quota(dem_paese, p["lat"] + (Z[qui] - p["cz"]) / M_LAT, p["lon"] + (X[qui] - p["cx"]) / (M_LON * cos0))
        somma[qui] += w[qui] * hp
        p["peso"] = w
        pesi += w
        resto *= 1.0 - w
    h = (somma + resto * h) / (pesi + resto)
    h = np.maximum(sfoca(h, 0.8), 0.0)
    scavi = {}                                           # luogo -> giro del suo fossato
    for poi in mondo["pois"]:
        if poi.get("scavo") and poi.get("town"):         # fuori dai paesi (Grotta della Poesia) il buco lo fa solo il gioco
            p, o = per_id[poi["town"]], poi.get("offset") or {}
            x = p["cx"] + (poi.get("lon", p["lon"]) - p["lon"]) * M_LON * cos0 + o.get("x", 0)      # luogo inventato: solo offset
            z = p["cz"] + (poi.get("lat", p["lat"]) - p["lat"]) * M_LAT + o.get("y", 0)
            scavi[poi["id"]] = [(x + float(a), z + float(b)) for a, b in (v.split(",") for v in poi["scavo"].split(";"))]
    for p in paesi:
        if p["id"] in MISURATI:
            h = np.maximum(quote_misurate(h, x0, z0, X, Z, p, p["peso"], scavi.values()), 0.0)

    # --- terra e mare a passo fine: costa in scala, costa vera (maschera) nei paesi di mare
    k = int(round(CELLA / FINE))
    fx, fz = (nx - 1) * k + 1, (nz - 1) * k + 1
    img = Image.new("1", (fx, fz), 0)
    ImageDraw.Draw(img).polygon([((x - x0) / FINE, (z - z0) / FINE) for x, z in costa], fill=1)
    terra = np.array(img, dtype=bool)
    for p in paesi:
        osm = p["osm"]
        if not osm or not osm.get("maskSize") or not osm.get("maskRuns"):
            continue
        n, cella, runs = osm["maskSize"], osm.get("maskCell") or 4.0, osm["maskRuns"]
        m = np.zeros((n, n), bool)
        i = 0
        for riga in range(n):
            if i >= len(runs):
                break
            quanti = runs[i]; i += 1
            for _ in range(quanti):
                if i + 1 >= len(runs):
                    break
                m[riga, runs[i]:runs[i] + runs[i + 1]] = True
                i += 2
        meta = zona.mezzo(p)
        c0 = max(0, int((p["cx"] - meta - x0) / FINE)); c1 = min(fx, int((p["cx"] + meta - x0) / FINE) + 2)
        r0 = max(0, int((p["cz"] - meta - z0) / FINE)); r1 = min(fz, int((p["cz"] + meta - z0) / FINE) + 2)
        px, pz = np.meshgrid(x0 + np.arange(c0, c1) * FINE, z0 + np.arange(r0, r1) * FINE)
        dentro = zona.fuori(p, px - p["cx"], pz - p["cz"]) < 0
        col = np.floor((px - p["cx"] + meta) / cella).astype(int)
        rig = np.floor((pz - p["cz"] + meta) / cella).astype(int)
        ok = (col >= 0) & (rig >= 0) & (col < n) & (rig < n)
        val = np.zeros(px.shape, bool)
        val[ok] = m[rig[ok], col[ok]]
        pezzo = terra[r0:r1, c0:c1]
        pezzo[dentro] = val[dentro]
    d_terra = distanza(terra, FINE, 600.0)[::k, ::k]     # m dalla riva, per i nodi di terra
    terra_n = terra[::k, ::k]

    # --- luoghi: posizione di gioco (come SalentoWorld.ResolvePois, senza gli aggiustamenti sulla costa)
    def luogo(poi):
        ox, oz = poi.get("offset", {}).get("x", 0.0), poi.get("offset", {}).get("y", 0.0)
        t = per_id.get(poi.get("town") or "")
        if t:
            if poi.get("lat") or poi.get("lon"):
                ox += (poi["lon"] - t["lon"]) * M_LON * cos0
                oz += (poi["lat"] - t["lat"]) * M_LAT
            return t["cx"] + ox, t["cz"] + oz
        x, z = gioco(poi["lat"], poi["lon"])
        if poi.get("landmark") == "porto":            # il gioco lo porta sulla riva (SalentoWorld)
            return sulla_riva(costa, x + ox, z + oz)
        return x + ox, z + oz

    modelli = set(os.path.splitext(f)[0] for f in os.listdir(os.path.join(RES, "Landmarks")) if not f.endswith(".meta"))

    def campiona_linea(pts, t, q, p):
        """Quota del profilo (t, q) della linea pts nel punto più vicino a p."""
        seg = np.hypot(*np.diff(pts, axis=0).T)
        fatto, meglio = 0.0, (1e18, 0.0)
        for a, b, L in zip(pts, pts[1:], seg):
            f = min(1.0, max(0.0, float(np.dot(p - a, b - a)) / max(L * L, 1e-9)))
            meglio = min(meglio, (float(np.hypot(*(a + (b - a) * f - p))), fatto + L * f))
            fatto += L
        return float(np.interp(meglio[1], t, q))

    def spiana(h, x, z, r_piano, r_fine, quota_fissa=None):
        d = np.hypot(X - x, Z - z)
        zona = d < r_fine
        if not zona.any():
            return
        dentro = (d < max(r_piano, CELLA)) & terra_n
        q = quota_fissa if quota_fissa is not None else (float(h[dentro].mean()) if dentro.any() else 0.0)
        w = 1.0 - smoothstep(r_piano, r_fine, d[zona])
        h[zona] = h[zona] * (1 - w) + q * w

    def spiazzo(h, x, z, s):                             # in piano solo i nodi dentro il giro
        giro = [(x + float(a), z + float(b)) for a, b in (v.split(",") for v in s["giro"].split(";"))]
        h[terrapieni.dentro(giro, X, Z)] = s["quota"]

    def pendio(h, x, z, s, id_):
        """Il pendio vero attorno a un luogo: i nodi della griglia che meglio ripassano per le quote misurate (con gli stessi triangoli di
        Rilievo.cs), lisci dove le misure mancano; oltre "vero" metri si torna piano al terreno che c'era, fino a "raccordo"."""
        with open(os.path.join(QUI, "sorgenti", id_, "quote.json"), encoding="utf-8") as f:
            p = np.array(json.load(f)["punti"], np.float64)
        p = p[np.hypot(p[:, 0], p[:, 1]) < s["vero"] + 30.0]
        n = 2 * int(math.ceil(s["raccordo"] / CELLA)) + 3
        i0, j0 = int(round((x - x0) / CELLA)) - n // 2, int(round((z - z0) / CELLA)) - n // 2
        qui = np.s_[j0:j0 + n, i0:i0 + n]
        era = h[qui].astype(np.float64)
        fx, fz = (p[:, 0] + x - x0) / CELLA - i0, (p[:, 1] + z - z0) / CELLA - j0
        i, j = np.floor(fx).astype(int), np.floor(fz).astype(int)
        u, v, peso, k = fx - i, fz - j, np.sqrt(p[:, 3]), np.arange(len(p))
        A = np.zeros((len(p), n * n))
        for a, b, w in ((i, j, 1 - np.maximum(u, v)), (np.where(u >= v, i + 1, i), np.where(u >= v, j, j + 1), np.abs(u - v)), (i + 1, j + 1, np.minimum(u, v))):
            A[k, b * n + a] += w
        curva = []                                           # poca curvatura, e un filo di quello che c'era
        for a in range(n):
            for b in range(1, n - 1):
                for m, passo in ((a * n + b, 1), (b * n + a, n)):
                    r = np.zeros(n * n)
                    r[[m - passo, m, m + passo]] = -0.15, 0.30, -0.15
                    curva.append(r)
        q = np.linalg.lstsq(np.vstack([A * peso[:, None], curva, np.eye(n * n) * 0.02]),
                            np.concatenate([p[:, 2] * peso, np.zeros(len(curva)), era.ravel() * 0.02]), rcond=None)[0]
        w = 1.0 - smoothstep(s["vero"], s["raccordo"], np.hypot(X[qui] - x, Z[qui] - z))
        h[qui] = era * (1 - w) + q.reshape(n, n) * w
        return float(np.sqrt(np.average((A @ q - p[:, 2]) ** 2, weights=p[:, 3])))

    for poi in mondo["pois"]:
        if poi.get("landmark") == "porto":
            continue
        if poi.get("modello", poi["id"]) in modelli or poi.get("landmark") in LUOGHI_IN_PIANO or poi.get("spianata"):
            x, z = luogo(poi)
            s = poi.get("spianata")
            if s and "vero" in s:
                print(f"{poi['id']}: pendio vero, scarto medio dalle quote misurate {pendio(h, x, z, s, poi['id']):.2f} m")
                continue
            if s and "giro" in s:
                spiazzo(h, x, z, s)
                continue
            if s:                                        # luogo su un pendio: quota e rampa decise a mano in world.json
                spiana(h, x, z, s["piano"], s["raccordo"], s["quota"])
                continue
            giro = scavi.get(poi["id"])
            if giro and poi.get("town") in MISURATI and np.ptp(np.array(giro), axis=0).min() > 40:
                # castello col fossato: tutto in piano, fossato compreso, alla quota vera della strada che ha attorno
                d = np.where(terrapieni.dentro(giro, X, Z), 0.0, terrapieni.distanza(list(zip(giro, giro[1:] + giro[:1])), X, Z))
                q = float(np.median(h[(d > 0) & (d < 30) & terra_n]))
                w = 1.0 - smoothstep(35.0, 85.0, d)
                h[:] = h * (1 - w) + q * w
                print(f"{poi['id']}: in piano a {q:.1f} m, la quota attorno al fossato")
                continue
            # i modelli 3D sono rigidi e larghi (una chiesa è lunga 60 m): spiazzo più grande
            if poi.get("modello", poi["id"]) in modelli and not (poi.get("terrenoVero") and not poi.get("town")):      # (la pineta di
                r = max(float(poi.get("clearRadius") or 0), 35.0) + 15.0                    # Porto Selvaggio segue il pendio che c'è)
            else:
                r = max(float(poi.get("clearRadius") or 0), 20.0) + 12.0
            if poi.get("terrenoVero") and poi.get("town") in MISURATI:      # e qui il modello segue il pendio: niente spianata
                continue
            if poi.get("town") in MISURATI:              # qui il terreno è quello vero: il minimo, che il resto lo spiana il gioco
                r = float(poi.get("clearRadius") or 0) if poi.get("modello", poi["id"]) in modelli else r - 12.0      # (Rilievo.Spiana)
                r = max(12.0, min(r, 40.0))
                spiana(h, x, z, r, r + 30.0)
                continue
            spiana(h, x, z, r, r + 60.0)

    # --- aeroporto: tutta la base in piano a una quota sola, come quella vera (46-47 m da un capo all'altro della pista).
    #     Prima delle strade, così ci arrivano già alla quota giusta, e di nuovo dopo: dentro non resta un centimetro di dislivello
    campi_volo = []
    for poi in mondo["pois"]:
        if poi.get("landmark") in ("aeroporto", "pista"):       # e la pista di guerra di San Pancrazio, col raccordo corto: il paese è vicino
            x, z = luogo(poi)
            giro = [(x + float(a), z + float(b)) for a, b in (v.split(",") for v in poi["clearArea"].split(";"))]
            d = np.full(h.shape, 1e9)
            for (ax, az), (bx, bz) in zip(giro, giro[1:] + giro[:1]):
                t = np.clip(((X - ax) * (bx - ax) + (Z - az) * (bz - az)) / max((bx - ax) ** 2 + (bz - az) ** 2, 1e-9), 0, 1)
                d = np.minimum(d, np.hypot(X - ax - t * (bx - ax), Z - az - t * (bz - az)))
            im = Image.new("1", (nx, nz), 0)
            ImageDraw.Draw(im).polygon([((a - x0) / CELLA, (b - z0) / CELLA) for a, b in giro], fill=1)
            d = np.where(np.array(im, dtype=bool), 0.0, d)
            q = round(float(np.median(h[d == 0])), 1)
            print(f"{poi['id']}: in piano a {q:.1f} m (prima da {h[d == 0].min():.1f} a {h[d == 0].max():.1f})")
            campi_volo.append((d, q, 190.0 if poi["landmark"] == "aeroporto" else 120.0))

    def spiana_basi(h, sfuma):
        for d, q, largo in campi_volo:
            w = 1.0 - smoothstep(38.0, min(sfuma, largo), d)        # 38 m: tutte le celle da 25 m che toccano la base
            h = h * (1 - w) + q * w
        return h

    h = spiana_basi(h, 190.0)

    # --- pendenza massima: dove il terreno è troppo ripido si addolcisce (qualche passata)
    pendenza, scesa, riva = (np.full(h.shape, v) for v in (PENDENZA_MAX, PENDENZA_COSTA, LARGO_RIVA))
    for p in paesi:
        if p["id"] in MISURATI:                          # il pendio vero, misurato casa per casa: non si addolcisce
            w = 1.0 - smoothstep(0.0, 60.0, zona.fuori(p, X - p["cx"], Z - p["cz"]))
            for m, v in zip((pendenza, scesa, riva), RIPIDI.get(p["id"], (PENDENZA_VERA, PENDENZA_COSTA, LARGO_RIVA))):
                m += (v - m) * w
    for _ in range(60):
        gz, gx = np.gradient(h, CELLA)
        ripido = np.clip((np.hypot(gx, gz) - pendenza * 0.9) / (pendenza * 0.5), 0, 1)
        if ripido.max() <= 0.2:
            break
        ripido = sfoca(ripido.astype(np.float32), 1.0)
        h = h * (1 - ripido) + sfoca(h, 1.5) * ripido

    # --- costa e porti: verso la riva la terra scende a 0, o all'orlo della scogliera dove la costa vera è a picco
    prima_della_costa = h.copy()                             # il terreno misurato fino in riva: serve ai lungomare (terrapieni.py)
    alta, spiagge = scogliere(mondo, pro, vero, paesi, costa, lambda la, lo: quota(dem_costa, la, lo), X, Z)
    for p in paesi:
        if p["id"] in RIVA_MISURATA:
            alta = riva_misurata(p, h, alta, X, Z)
    h = np.minimum(np.maximum(h, 0.0), alta + scesa * np.maximum(0.0, d_terra - riva))
    h = np.maximum(h, alta * (1.0 - smoothstep(20.0, 90.0, d_terra)))
    for poi in mondo["pois"]:
        if poi.get("landmark") != "porto" or poi.get("declivio") == 0:      # 0: la banchina e la salita sono già misurate
            continue
        x, z = luogo(poi)
        d = np.hypot(X - x, Z - z)
        cono = poi.get("declivio", 0.25) * np.maximum(0.0, d - 45.0)
        for p in paesi:
            if p["id"] in RIPIDI and not poi.get("town"):                   # l'approdo accanto al paese non lo tira giù
                cono = cono + 200.0 * (1.0 - smoothstep(0.0, 40.0, zona.fuori(p, X - p["cx"], Z - p["cz"])))
        h = np.minimum(h, cono)
    h = np.where(terra_n, h, alta)

    # --- strade fra i paesi: profilo addolcito e terreno in piano di traverso (anche a picco sul mare:
    #     lì la strada resta alta e la costa diventa una scogliera)
    forza = np.zeros_like(h)
    marine = []                                              # le spiagge a cui la strada è scesa: [punti (x, z)]
    strade = os.path.join(RES, "strade.json")
    if os.path.exists(strade):
        larghezze = {r["id"]: r["width"] for r in mondo["roads"]}
        pendenze = {r["id"]: r.get("pendenza", PENDENZA_STRADA) for r in mondo["roads"]}   # qualcuna scende più ripida
        acc_q, acc_w = np.zeros(h.shape, np.float64), np.zeros(h.shape, np.float64)
        d_min = np.full(h.shape, 1e9)
        PASSO = 10.0
        stradine = {r["id"] for r in mondo["roads"] if "da" in r}
        su_gomma = {r["id"] for r in mondo["roads"] if r.get("kind") not in ("ferrovia", "superstrada")}
        porti = {p["id"] for p in mondo["pois"] if p.get("landmark") == "porto"}
        approdi = {r["id"]: r["luogo"] for r in mondo["roads"] if r.get("luogo") in porti}      # la strada arriva al pelo dell'acqua
        spiazzi = [(*luogo(p), p["spianata"]) for p in mondo["pois"] if "piano" in p.get("spianata", {})]
        fatte = []                                 # (vertici, metri lungo la strada, profilo): servono ai bivi
        # prima strade principali e binari, poi le stradine: ai bivi e ai passaggi a livello sono loro ad adattarsi
        for s in sorted(json.load(open(strade, encoding="utf-8"))["roads"], key=lambda s: s["id"] in stradine):
            sale = pendenze.get(s["id"], PENDENZA_STRADA)
            pts = np.array(s["points"], np.float64).reshape(-1, 2)
            seg = np.hypot(*np.diff(pts, axis=0).T)
            lung = np.concatenate([[0], np.cumsum(seg)])
            t = np.arange(0, lung[-1], PASSO)
            px, pz = np.interp(t, lung, pts[:, 0]), np.interp(t, lung, pts[:, 1])
            q = campiona(h, (pz - z0) / CELLA, (px - x0) / CELLA).astype(np.float64)
            # profilo: media mobile su ~200 m, poi pendenza limitata (avanti e indietro)
            n = 21
            q = np.convolve(np.pad(q, n // 2, mode="edge"), np.ones(n) / n, mode="valid")[:len(t)]
            for i in range(1, len(q)):
                q[i] = min(q[i], q[i - 1] + sale * PASSO)
            for i in range(len(q) - 2, -1, -1):
                q[i] = min(q[i], q[i + 1] + sale * PASSO)
            # chi finisce davanti a un luogo dei FERMI ci arriva alla quota sua: la media lo alzerebbe, e il luogo con lui
            for poi in mondo["pois"] if not s.get("tipo") else ():
                if poi["id"] in FERMI or poi["id"] == approdi.get(s["id"]):
                    for capo, metri in ((pts[0], t), (pts[-1], lung[-1] - t)):
                        if math.dist(capo, gioco(poi["lat"], poi["lon"])) < 100:
                            q = np.minimum(q, campiona(h, np.array([(capo[1] - z0) / CELLA]), np.array([(capo[0] - x0) / CELLA]))[0] + sale * metri)
            # una spiaggia a ridosso della strada: qui sotto il terreno accanto all'asfalto va in piano alla quota della strada, e la
            # sabbia finirebbe in cima a una parete. Allora è la strada a scendere fino alla marina e a risalire (Tricase Porto)
            if s["id"] in su_gomma and not s.get("tipo"):
                vicina = np.array([np.hypot(*(spiagge - v).T).min() for v in np.column_stack((px, pz))]) < RIDOSSO + larghezze[s["id"]] * 0.5
                if vicina.any():
                    bassa = np.minimum(q, QUOTA_MARINA + sale * np.abs(t[:, None] - t[vicina]).min(axis=1))
                    i = int((q - bassa).argmax())
                    if q[i] - bassa[i] > 2.0:                    # le strade già basse accanto alla sabbia restano come sono (Frigole)
                        print(f"{s['id']}: scende alla spiaggia in ({px[i]:.0f}, {pz[i]:.0f}), da {q[i]:.1f} a {bassa[i]:.1f} m")
                        q = bassa
                        marine.append(spiagge[[np.hypot(px[vicina] - a, pz[vicina] - b).min() < RIDOSSO + CELLA for a, b in spiagge]])
            # bivi: chi si stacca da un'altra strada parte dalla sua quota, e da lì sale o scende con la pendenza giusta
            if not s.get("tipo"):
                fissi = []                               # (metri lungo la strada, quota) che non si possono spostare
                for capo, metri in ((pts[0], t), (pts[-1], lung[-1] - t)):
                    for altri, al, at, aq, _ in fatte:
                        nodo = int(np.hypot(*(altri[1:-1] - capo).T).argmin()) + 1 if len(altri) > 2 else 0
                        if nodo and np.hypot(*(altri[nodo] - capo)) < 0.05:
                            quota = np.interp(al[nodo], at, aq)
                            fissi.append((t[metri.argmin()], quota))
                            q = np.clip(q, quota - sale * metri, quota + sale * metri)
                # stradine: al passaggio a livello stanno alla quota dei binari, senza salti subito dopo
                for altri, _, at, aq, livelli in fatte if s["id"] in stradine else ():
                    for X_ in livelli:
                        d = np.hypot(px - X_[0], pz - X_[1])
                        if d.min() < PASSO:
                            quota = campiona_linea(altri, at, aq, X_)
                            fissi.append((t[d.argmin()], quota))
                            metri = np.maximum(0, np.abs(t - t[d.argmin()]) - PASSO)
                            q = np.clip(q, quota - sale * metri, quota + sale * metri)
                # luogo su uno spiazzo deciso a mano ("spianata"): la strada che ci passa sta alla sua quota
                for x, z, sp in spiazzi:
                    d = np.hypot(px - x, pz - z)
                    if d.min() < sp["piano"]:
                        metri = np.abs(t[:, None] - t[d < sp["piano"]]).min(axis=1)
                        q = np.clip(q, sp["quota"] - sale * metri, sp["quota"] + sale * metri)
                # ai paesi misurati ci si attacca alla quota vera della via in cui si entra, non a quella media dei dintorni.
                # Se da lì a un bivio o a un passaggio a livello il 10% non basta, la salita si fa su tutto il tratto: non in un punto
                for capo, metri in ((pts[0], t), (pts[-1], lung[-1] - t)):
                    if any(abs(float(zona.fuori(p, *(capo - (p["cx"], p["cz"])).tolist()))) < 5 for p in paesi if p["id"] in MISURATI):
                        quota = float(campiona(h, np.array([(capo[1] - z0) / CELLA]), np.array([(capo[0] - x0) / CELLA]))[0])
                        qui = t[metri.argmin()]
                        ripida = min(0.2, max([sale] + [abs(b - quota) / abs(a - qui) for a, b in fissi if abs(a - qui) > PASSO]))
                        q = np.clip(q, quota - ripida * metri, quota + ripida * metri)
                inc = s.get("incroci", [])
                fatte.append((pts, lung, t, q, [(inc[i], inc[i + 1]) for i in range(0, len(inc), 7) if inc[i + 6] == 2]))
            mezza = {"rampa": 6, "raccordo": 9}.get(s.get("tipo"), larghezze.get(s["id"], 9)) * 0.5
            r_piano, r_fine = mezza + 32.0, mezza + 110.0
            rc = int(math.ceil(r_fine / CELLA))
            for x, z, qq in zip(px, pz, q):
                ci, ri = int(round((x - x0) / CELLA)), int(round((z - z0) / CELLA))
                a0, a1, b0, b1 = max(0, ri - rc), min(nz, ri + rc + 1), max(0, ci - rc), min(nx, ci + rc + 1)
                d = np.hypot(X[a0:a1, b0:b1] - x, Z[a0:a1, b0:b1] - z)
                w = np.exp(-(d / 15.0) ** 2)      # in pratica: la quota dei punti più vicini della strada
                acc_q[a0:a1, b0:b1] += w * qq
                acc_w[a0:a1, b0:b1] += w
                d_min[a0:a1, b0:b1] = np.minimum(d_min[a0:a1, b0:b1], d - mezza)
        forza = (1.0 - smoothstep(32.0, 110.0, d_min)) * (acc_w > 0)
        # dentro i paesi le strade fra i paesi non ci sono (ci sono le vie vere): niente spianata
        for p in paesi:
            da, a = SCARPATE.get(p["id"], SCARPATA) if p["id"] in MISURATI else (-p["r"] * 0.4, -p["r"] * 0.2)
            forza *= smoothstep(da, a, zona.fuori(p, X - p["cx"], Z - p["cz"]))
        q_strada = acc_q / np.maximum(acc_w, 1e-300)
        h = h * (1 - forza) + q_strada * forza
    else:
        q_strada = np.zeros_like(h)
    h = spiana_basi(h, 60.0)
    for poi in mondo["pois"]:                               # spiazzi veri sull'orlo di un pendio: non si addolciscono
        s = poi.get("spianata")
        if s and "vero" in s:
            pendio(h, *luogo(poi), s, poi["id"])
        elif s and "giro" in s:
            spiazzo(h, *luogo(poi), s)
        elif s and s.get("netta"):
            spiana(h, *luogo(poi), s["piano"], s["raccordo"], s["quota"])

    # --- riva: i nodi di ogni cella che tocca il mare stanno a 0 (la terra arriva al mare a quota 0, come le
    #     banchine e le spiagge), tranne sulle scogliere e sotto le strade a picco sul mare. Così sulla terra nessuna faccia va sotto zero.
    celle_asciutte = terra[:(nz - 1) * k, :(nx - 1) * k].reshape(nz - 1, k, nx - 1, k).all(axis=(1, 3))
    riva = np.zeros(h.shape, bool)
    bagnate = ~celle_asciutte
    riva[:-1, :-1] |= bagnate; riva[1:, :-1] |= bagnate; riva[:-1, 1:] |= bagnate; riva[1:, 1:] |= bagnate
    h = np.where(riva | ~terra_n, forza * q_strada + (1.0 - forza) * alta, np.maximum(h, 0.0))
    for m in marine:                                         # la sabbia entra in acqua in discesa, non con un gradino alto come la strada
        d = np.min([np.hypot(X - a, Z - b) for a, b in m], axis=0)
        h[riva & (d < CELLA) & (d_min > 14.0)] = 0.0         # non sotto l'asfalto: lì il terreno resta in piano

    # --- città chiuse da mura (Gallipoli e Otranto vecchie): due quote, dentro e fuori dal giro
    h = h.astype(np.float64)
    pianori = terrapieni.tutti(h, X, Z, per_id, cos0, riva, terra_n, prima_della_costa)

    # --- controlli e scrittura
    gz, gx = np.gradient(np.maximum(h, 0), CELLA)
    pend = np.hypot(gx, gz)[terra_n]
    print(f"quota massima {h.max():.1f} m; pendenza: media {pend.mean() * 100:.1f}%, 99° percentile "
          f"{np.percentile(pend, 99) * 100:.1f}%, massima {pend.max() * 100:.1f}%")
    for p in paesi:
        dentro = (zona.fuori(p, X - p["cx"], Z - p["cz"]) < 0) & terra_n
        centro = h[int(round((p["cz"] - z0) / CELLA)), int(round((p["cx"] - x0) / CELLA))]
        print(f"  {p['id']:14s} centro {centro:6.1f} m   nel paese da {h[dentro].min():6.1f} a {h[dentro].max():6.1f} m"
              f"   pendenza media {np.hypot(gx, gz)[dentro].mean() * 100:4.1f}%, massima {np.hypot(gx, gz)[dentro].max() * 100:4.1f}%")

    cm = np.clip(np.round(h * 100.0), -32000, 32000).astype("<i2")
    out = os.path.join(RES, "rilievo.bytes")
    with open(out, "wb") as f:
        f.write(b"RLV1")
        f.write(struct.pack("<iifff", nx, nz, x0, z0, CELLA))
        f.write(cm.tobytes())    # righe da sud a nord, colonne da ovest a est, centimetri
        terrapieni.scrivi(f, pianori)
    print("scritto", os.path.relpath(out), f"({os.path.getsize(out) / 1e6:.1f} MB)")

    # anteprima: tinte altimetriche + ombreggiatura
    q = np.maximum(h, 0)[::-1]
    gz, gx = np.gradient(q, CELLA)
    ombra = np.clip(0.75 + 3.0 * (gx - gz), 0.35, 1.25)
    t = np.clip(q / 180.0, 0, 1)[..., None]
    basso, alto = np.array([150, 190, 120.0]), np.array([150, 105, 70.0])
    medio = np.array([225, 210, 150.0])
    col = np.where(t < 0.5, basso + (medio - basso) * (t * 2), medio + (alto - medio) * (t * 2 - 1)) * ombra[..., None]
    col[~terra_n[::-1]] = (52, 108, 140)
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(ANTEPRIMA)
    print("anteprima", os.path.relpath(ANTEPRIMA))


if __name__ == "__main__":
    sys.exit(main())
