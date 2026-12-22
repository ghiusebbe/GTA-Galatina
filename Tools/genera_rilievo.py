#!/usr/bin/env python3
"""
Rilievo vero del Salento: quote del terreno nelle coordinate di gioco.

  Assets/Salento/Resources/Salento/rilievo.bytes   griglia delle quote (la legge Scripts/World/Rilievo.cs)
  Docs/Salento/rilievo_anteprima.png               anteprima a colori (controllo a occhio)

Le quote vengono dal modello Copernicus DEM GLO-30 (ESA, 30 m), scaricato una volta in Tools/dem_cache/.
La mappa di gioco ha due scale (vedi GeoProjection.cs): fra i paesi 1 m di gioco = 1/mapScale m veri,
dentro i paesi 1:1. Qui ogni nodo della griglia di gioco viene riportato al suo punto vero:
  - dentro un paese: centro del paese + metri veri (scala 1:1), quindi il paese ha le sue pendenze vere;
  - fuori: scala della mappa; attorno al paese le due quote si raccordano in una fascia.
La quota resta quella vera (Galatina ~75 m, le serre ~150 m): fra i paesi le salite risultano più ripide del vero,
perché le distanze sono accorciate.

Poi:
  - costa: la terra arriva al mare a quota 0 (le celle che toccano il mare sono in piano); dove la costa vera
    è alta, subito dietro la riva sale una scarpata ripida;
  - porti: piano a pelo d'acqua attorno ai luoghi "porto";
  - luoghi con un modello 3D o un monumento: spiazzo in piano sotto il modello;
    (su un pendio ripido il luogo può avere in world.json "spianata": {"quota": m sul mare, "piano": raggio in piano,
    "raccordo": raggio a cui torna la quota vera}, come punta_palascia: niente scarpate a monte del modello);
  - strade fra i paesi: il terreno è spianato di traverso lungo la strada e il profilo è addolcito;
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

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrapieni  # noqa: E402
import zona  # noqa: E402
from proiezione import Proiezione  # noqa: E402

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
PENDENZA_STRADA = 0.10    # pendenza massima lungo le strade fra i paesi
FERMI = {"portoselvaggio"}   # luoghi delle missioni a due passi da un paese (Santa Caterina): il terreno resta il loro
STRETTI = {"tuglie"}         # paesi con una strada o i binari a ridosso: le loro colline si fermano a 150 m dal bordo
LUOGHI_IN_PIANO = {"castello", "palazzo", "piazza", "masseria", "cava", "pineta", "guglia", "frantoio", "fornace",
                   "porta", "quercia", "faro", "pasticceria", "bar", "casa"}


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
    dem_mappa = sfoca(suolo, 2.5)      # fra i paesi: una cella di gioco copre ~70 m veri

    def quota(d, lat, lon):
        return campiona(d, (lat_alto - lat) * 3600.0, (lon - lon_sx) * 3600.0)

    h = quota(dem_mappa, *pro.vero(X, Z))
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
        pesi += w
        resto *= 1.0 - w
    h = (somma + resto * h) / (pesi + resto)
    h = np.maximum(sfoca(h, 0.8), 0.0)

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

    for poi in mondo["pois"]:
        if poi.get("landmark") == "porto":
            continue
        if poi.get("modello", poi["id"]) in modelli or poi.get("landmark") in LUOGHI_IN_PIANO:
            x, z = luogo(poi)
            s = poi.get("spianata")
            if s:                                        # luogo su un pendio: quota e rampa decise a mano in world.json
                spiana(h, x, z, s["piano"], s["raccordo"], s["quota"])
                continue
            # i modelli 3D sono rigidi e larghi (una chiesa è lunga 60 m): spiazzo più grande
            if poi.get("modello", poi["id"]) in modelli:
                r = max(float(poi.get("clearRadius") or 0), 35.0) + 15.0
            else:
                r = max(float(poi.get("clearRadius") or 0), 20.0) + 12.0
            spiana(h, x, z, r, r + 60.0)

    # --- pendenza massima: dove il terreno è troppo ripido si addolcisce (qualche passata)
    for _ in range(60):
        gz, gx = np.gradient(h, CELLA)
        ripido = np.clip((np.hypot(gx, gz) - PENDENZA_MAX * 0.9) / (PENDENZA_MAX * 0.5), 0, 1)
        if ripido.max() <= 0.2:
            break
        ripido = sfoca(ripido.astype(np.float32), 1.0)
        h = h * (1 - ripido) + sfoca(h, 1.5) * ripido

    # --- costa e porti: la terra scende a 0 verso la riva
    h = np.minimum(np.maximum(h, 0.0), PENDENZA_COSTA * np.maximum(0.0, d_terra - LARGO_RIVA))
    for poi in mondo["pois"]:
        if poi.get("landmark") != "porto":
            continue
        x, z = luogo(poi)
        d = np.hypot(X - x, Z - z)
        h = np.minimum(h, 0.25 * np.maximum(0.0, d - 45.0))
    h = np.where(terra_n, h, 0.0)

    # --- strade fra i paesi: profilo addolcito e terreno in piano di traverso (anche a picco sul mare:
    #     lì la strada resta alta e la costa diventa una scogliera)
    forza = np.zeros_like(h)
    strade = os.path.join(RES, "strade.json")
    if os.path.exists(strade):
        larghezze = {r["id"]: r["width"] for r in mondo["roads"]}
        pendenze = {r["id"]: r.get("pendenza", PENDENZA_STRADA) for r in mondo["roads"]}   # qualcuna scende più ripida
        acc_q, acc_w = np.zeros(h.shape, np.float64), np.zeros(h.shape, np.float64)
        d_min = np.full(h.shape, 1e9)
        PASSO = 10.0
        stradine = {r["id"] for r in mondo["roads"] if "da" in r}
        spiazzi = [(*luogo(p), p["spianata"]) for p in mondo["pois"] if p.get("spianata")]
        fatte = []                                 # (vertici, metri lungo la strada, profilo): servono ai bivi
        for s in json.load(open(strade, encoding="utf-8"))["roads"]:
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
                if poi["id"] in FERMI:
                    for capo, metri in ((pts[0], t), (pts[-1], lung[-1] - t)):
                        if math.dist(capo, gioco(poi["lat"], poi["lon"])) < 100:
                            q = np.minimum(q, campiona(h, np.array([(capo[1] - z0) / CELLA]), np.array([(capo[0] - x0) / CELLA]))[0] + sale * metri)
            # bivi: chi si stacca da un'altra strada parte dalla sua quota, e da lì sale o scende con la pendenza giusta
            if not s.get("tipo"):
                for capo, metri in ((pts[0], t), (pts[-1], lung[-1] - t)):
                    for altri, al, at, aq, _ in fatte:
                        nodo = int(np.hypot(*(altri[1:-1] - capo).T).argmin()) + 1 if len(altri) > 2 else 0
                        if nodo and np.hypot(*(altri[nodo] - capo)) < 0.05:
                            quota = np.interp(al[nodo], at, aq)
                            q = np.clip(q, quota - sale * metri, quota + sale * metri)
                # stradine: al passaggio a livello stanno alla quota dei binari, senza salti subito dopo
                for altri, _, at, aq, livelli in fatte if s["id"] in stradine else ():
                    for X_ in livelli:
                        d = np.hypot(px - X_[0], pz - X_[1])
                        if d.min() < PASSO:
                            quota = campiona_linea(altri, at, aq, X_)
                            metri = np.maximum(0, np.abs(t - t[d.argmin()]) - PASSO)
                            q = np.clip(q, quota - sale * metri, quota + sale * metri)
                # luogo su uno spiazzo deciso a mano ("spianata"): la strada che ci passa sta alla sua quota
                for x, z, sp in spiazzi:
                    d = np.hypot(px - x, pz - z)
                    if d.min() < sp["piano"]:
                        metri = np.abs(t[:, None] - t[d < sp["piano"]]).min(axis=1)
                        q = np.clip(q, sp["quota"] - sale * metri, sp["quota"] + sale * metri)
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
            forza *= smoothstep(p["r"] * 0.6, p["r"] * 0.8, zona.fuori(p, X - p["cx"], Z - p["cz"]) + p["r"])
        q_strada = acc_q / np.maximum(acc_w, 1e-300)
        h = h * (1 - forza) + q_strada * forza
    else:
        q_strada = np.zeros_like(h)

    # --- riva: i nodi di ogni cella che tocca il mare stanno a 0 (la terra arriva al mare a quota 0, come le
    #     banchine e le spiagge), tranne sotto le strade a picco sul mare. Così sulla terra nessuna faccia va sotto zero.
    celle_asciutte = terra[:(nz - 1) * k, :(nx - 1) * k].reshape(nz - 1, k, nx - 1, k).all(axis=(1, 3))
    riva = np.zeros(h.shape, bool)
    bagnate = ~celle_asciutte
    riva[:-1, :-1] |= bagnate; riva[1:, :-1] |= bagnate; riva[:-1, 1:] |= bagnate; riva[1:, 1:] |= bagnate
    h = np.where(riva | ~terra_n, forza * q_strada, np.maximum(h, 0.0))

    # --- città chiuse da mura (Gallipoli e Otranto vecchie): due quote, dentro e fuori dal giro
    h = h.astype(np.float64)
    pianori = terrapieni.tutti(h, X, Z, per_id, cos0, riva, terra_n)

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
