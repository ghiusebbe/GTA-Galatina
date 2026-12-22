#!/usr/bin/env python3
"""
Pianta della base aerea di Galatina (nel gioco: Scuola di volo «Le Cuccuasce»), a grandezza vera, per World/Aeroporto.cs.

  Tools/sorgenti/aeroporto/pianta.json              estratto dei dati veri: recinto, pista, raccordi, piazzali, strade,
                                                    edifici con altezza, alberi (metri veri da LAT, LON: x est, y nord)
  Assets/Salento/Resources/Salento/aeroporto.json   quello che legge il gioco: le stesse cose ripulite, più cancelli,
                                                    garitte, posti di guardia, aerei fermi, fari (metri dal luogo)

Uso:
  python3 Tools/aeroporto.py                        pianta.json -> aeroporto.json, e la sagoma del luogo in world.json
  python3 Tools/aeroporto.py --anteprima <f.png>    in più disegna la base dall'alto
  python3 Tools/aeroporto.py --estrai <base.osm>    rifà pianta.json. Prima serve il file OSM della zona:
        python3 Tools/osm_download.py 18.120 40.225 18.150 40.255 <base.osm>

Dopo averla cambiata: genera_minimappa.py --solo-strade, genera_rilievo.py, bordi_strade.py, genera_minimappa.py,
bordi_strade.py, segnali_strade.py. I modelli li fa Tools/modelli/aeroporto.py (legge aeroporto.json: rilanciarlo se cambiano
hangar e torre). Richiede numpy e pillow.
"""
import json
import math
import os
import random
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
PIANTA = os.path.join(QUI, "sorgenti", "aeroporto", "pianta.json")
USCITA = os.path.join(RES, "aeroporto.json")
MONDO = os.path.join(RES, "world.json")
LUOGO = "galatina_aeroporto"

LAT, LON = 40.2392, 18.1333                # il punto (0, 0) della pianta: sul prato fra la pista e i ricoveri
M_LAT, M_LON = 110574.0, 111320.0
COS0 = math.cos(math.radians(40.17422))    # come GeoProjection: latitudine dell'origine del mondo
U = (0.5655, -0.8247)                      # la pista 14/32, verso sud-est; V guarda i piazzali (nord-est)
V = (0.8247, 0.5655)
RECINTO = ("86832643", "1544543130", "1544920002")   # le tre reti di OSM che messe in fila chiudono la base

# edifici che hanno un modello loro (Tools/modelli/aeroporto.py)
HANGAR = {"425965331": 1, "425965414": 2, "425967597": 3, "743557140": 4, "425965592": 5}
HANGAR_LUNGO, RICOVERI, TORRE, CHIESA = "628611885", "725840240", "425965333", "425968258"
# doppioni o pezzi già dentro un altro edificio, tettoie appoggiate agli hangar, il tetto del cancello (lo fa il modello)
VIA = {"425965191", "425967476", "425966952", "425965842", "425966181", "1544543079"}


# ------------------------------------------------------------------ geometria

def coppie(p):
    return list(zip(p[::2], p[1::2]))


def piatta(p):
    return [round(v, 1) for q in p for v in q]


def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def centro(p):
    return sum(a[0] for a in p) / len(p), sum(a[1] for a in p) / len(p)


def dentro(x, y, p):
    s = False
    j = len(p) - 1
    for i in range(len(p)):
        if (p[i][1] > y) != (p[j][1] > y) and x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]:
            s = not s
        j = i
    return s


def sul_segmento(p, a, b):
    """Distanza di p dal segmento ab e punto più vicino."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9)))
    q = (a[0] + dx * t, a[1] + dy * t)
    return math.dist(p, q), q


def dal_giro(p, giro):
    return min(sul_segmento(p, a, b)[0] for a, b in zip(giro, giro[1:] + giro[:1]))


def su_uv(p):
    """Metri lungo la pista (U) e di traverso (V)."""
    return p[0] * U[0] + p[1] * U[1], p[0] * V[0] + p[1] * V[1]


def da_uv(u, v):
    return u * U[0] + v * V[0], u * U[1] + v * V[1]


def rettangolo(p):
    """Rettangolo allineato alla pista che contiene p: centro, lato lungo U, lato lungo V."""
    q = [su_uv(a) for a in p]
    u0, u1 = min(a[0] for a in q), max(a[0] for a in q)
    v0, v1 = min(a[1] for a in q), max(a[1] for a in q)
    return da_uv((u0 + u1) / 2, (v0 + v1) / 2), u1 - u0, v1 - v0


def corpo(p):
    """Come rettangolo(), ma solo il corpo principale: senza gli annessi bassi che sporgono dai lati di un hangar."""
    q = [su_uv(a) for a in p]
    out = []
    for asse in (0, 1):                      # profondità del palazzo a ogni passo lungo l'asse: si tiene dove è quasi piena
        t0, t1 = min(a[asse] for a in q), max(a[asse] for a in q)
        passi = [t0 + (i + .5) * (t1 - t0) / 200 for i in range(200)]
        lung = []
        for t in passi:
            x = sorted(a[1 - asse] + (b[1 - asse] - a[1 - asse]) * (t - a[asse]) / (b[asse] - a[asse])
                       for a, b in zip(q, q[1:] + q[:1]) if (a[asse] > t) != (b[asse] > t))
            lung.append(sum(b - a for a, b in zip(x[::2], x[1::2])))
        pieni = [t for t, l in zip(passi, lung) if l > .7 * sorted(lung)[150]]
        out.append((pieni[0] - (t1 - t0) / 400, pieni[-1] + (t1 - t0) / 400))
    (u0, u1), (v0, v1) = out
    return da_uv((u0 + u1) / 2, (v0 + v1) / 2), u1 - u0, v1 - v0


def bussola(dx, dy):
    """Angolo di Unity (gradi, orario da nord) del verso (est, nord)."""
    return round(math.degrees(math.atan2(dx, dy)) % 360, 1)


# ------------------------------------------------------------------ estrazione

def estrai(file_osm):
    import io
    import urllib.request
    import xml.etree.ElementTree as ET
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    from PIL import Image
    import altezze_dbt
    from controlla_aerea import SERVIZIO

    radice = ET.parse(file_osm).getroot()
    nodi = {n.get("id"): ((float(n.get("lon")) - LON) * M_LON * COS0, (float(n.get("lat")) - LAT) * M_LAT) for n in radice.iter("node")}
    vie = {}
    for w in radice.iter("way"):
        p = [nodi[n.get("ref")] for n in w.findall("nd") if n.get("ref") in nodi]
        if len(p) > 1:
            vie[w.get("id")] = ({t.get("k"): t.get("v") for t in w.findall("tag")}, p)
    giro = [q for i in RECINTO for q in vie[i][1][:-1]]
    d = {"_nota": "Vedi LEGGIMI.md. Metri veri da (lat, lon): x est, y nord.", "lat": LAT, "lon": LON, "recinto": piatta(giro),
         "aeroway": [], "strade": [], "edifici": [], "alberi": []}

    dlat, dlon = 1400 / M_LAT, 1200 / (M_LON * COS0)
    dbt = []
    for f in altezze_dbt.interroga(LON - dlon, LAT - dlat, LON + dlon, LAT + dlat):
        r = f["geometry"]["rings"][0]
        p = [((a[0] - LON) * M_LON * COS0, (a[1] - LAT) * M_LAT) for a in r]
        if f["attributes"].get("EDIFC_QE") and dentro(*centro(p), giro):
            dbt.append((p, f["attributes"]["EDIFC_QE"] - sum(a[2] for a in r) / len(r)))
    for i, (t, p) in vie.items():
        if "aeroway" in t and t["aeroway"] != "hangar":
            if any(dentro(*q, giro) for q in p):
                d["aeroway"].append({"id": i, "tipo": t["aeroway"], "p": piatta(p)})
        elif "building" in t or t.get("aeroway") == "hangar":
            q = p[:-1] if p[0] == p[-1] else p
            if len(q) < 3 or not dentro(*centro(q), giro):
                continue
            h = [x for r, x in dbt if dentro(*centro(r), q) or dentro(*centro(q), r)]
            d["edifici"].append({"id": i, "tipo": t.get("building", "hangar"), "h": round(max(h), 1) if h else 0, "p": piatta(q)})
        elif t.get("highway") in ("service", "track", "unclassified", "residential"):
            pezzo = []
            for q in p + [None]:
                if q and dentro(*q, giro) and dal_giro(q, giro) > 3:
                    pezzo.append(q)
                    continue
                if len(pezzo) > 1:
                    d["strade"].append({"id": i, "tipo": t["highway"], "p": piatta(pezzo)})
                pezzo = []

    # alberi: le macchie verdi e scure della foto aerea, una pianta ogni 7 m circa
    LATO = 0.6
    x0, x1, y0, y1 = min(q[0] for q in giro), max(q[0] for q in giro), min(q[1] for q in giro), max(q[1] for q in giro)
    R = 6378137.0
    mx = lambda x: math.radians(LON + x / (M_LON * COS0)) * R
    my = lambda y: math.log(math.tan(math.pi / 4 + math.radians(LAT + y / M_LAT) / 2)) * R
    L = 2000 / max((x1 - x0) / LATO, (y1 - y0) / LATO)      # il servizio dà al massimo 2000 px per lato: due file di riquadri
    n = max(1, math.ceil(1 / L))

    def riquadro(ab):
        a, b = ab
        bx = (x0 + (x1 - x0) * a / n, x0 + (x1 - x0) * (a + 1) / n, y0 + (y1 - y0) * b / n, y0 + (y1 - y0) * (b + 1) / n)
        lato = (int((bx[1] - bx[0]) / LATO), int((bx[3] - bx[2]) / LATO))
        u = SERVIZIO.format(2023) + (f"bbox={mx(bx[0])},{my(bx[2])},{mx(bx[1])},{my(bx[3])}&bboxSR=3857&imageSR=3857"
                                    f"&size={lato[0]},{lato[1]}&format=jpgpng&f=image")
        return bx, np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=120).read())).convert("RGB")).astype(float)

    with ThreadPoolExecutor(4) as gruppo:
        foto = list(gruppo.map(riquadro, [(a, b) for a in range(n) for b in range(n)]))
    pieni = [coppie(e["p"]) for e in d["edifici"]]
    linee = [coppie(s["p"]) for s in d["strade"]]
    rng = random.Random(7)
    griglia = {}
    for bx, im in foto:
        righe, col = im.shape[:2]
        verde = (im[..., 1] - im[..., 0] > 2) & (im.sum(2) < 300) & (im[..., 1] - im[..., 2] > 4)
        k = int(7 / LATO)
        for r in range(0, righe - k, k):
            for c in range(0, col - k, k):
                if verde[r:r + k, c:c + k].mean() < 0.45:
                    continue
                x = bx[0] + (c + k * rng.uniform(0.25, 0.75)) * LATO
                y = bx[3] - (r + k * rng.uniform(0.25, 0.75)) * (bx[3] - bx[2]) / righe
                if not dentro(x, y, giro) or dal_giro((x, y), giro) < 5 or any(dentro(x, y, p) for p in pieni):
                    continue
                if min(sul_segmento((x, y), a, b)[0] for p in linee for a, b in zip(p, p[1:])) < 4.5 or \
                        min(sul_segmento((x, y), a, b)[0] for p in pieni for a, b in zip(p, p[1:] + p[:1])) < 2.5:
                    continue
                griglia[round(x / 5), round(y / 5)] = (round(x, 1), round(y, 1))
    d["alberi"] = [v for q in griglia.values() for v in q]
    os.makedirs(os.path.dirname(PIANTA), exist_ok=True)
    righe = ",\n".join(f' "{k}": ' + ("[\n  " + ",\n  ".join(json.dumps(e, separators=(",", ":")) for e in v) + "\n ]" if v and isinstance(v, list) and isinstance(v[0], dict)
                                     else json.dumps(v, separators=(",", ":"), ensure_ascii=False)) for k, v in d.items())
    open(PIANTA, "w", encoding="utf-8").write("{\n" + righe + "\n}\n")
    print(f"pianta.json: {area(giro) / 1e4:.0f} ettari, {len(d['aeroway'])} pezzi di pista e piazzali, {len(d['strade'])} strade, "
          f"{len(d['edifici'])} edifici, {len(d['alberi']) // 2} alberi")


# ------------------------------------------------------------------ dalla pianta vera a quella del gioco

# cancelli: punto sulla rete, verso di chi esce, larghezza del varco. Il principale è quello vero, con la rotonda davanti;
# quello a ovest sta dove dentro parte davvero una stradina per la pista (là nella realtà la rete è chiusa)
CANCELLI = [
    {"nome": "principale", "x": 1025.1, "y": 499.7, "verso": (1.0, 0.02), "largo": 13.0},
    {"nome": "ovest", "x": 131.5, "y": -555.8, "verso": (-V[0], -V[1]), "largo": 11.0},
]
# aerei fermi: (u, v) lungo e di traverso alla pista, verso del muso. Sul piazzale T sono i sei della foto
FILA_T = ((332.0, 338.0), (380.0, 272.0), 6)


def taglia_varchi(giro):
    """La rete senza i varchi dei cancelli: una lista di spezzate."""
    pezzi, qui = [], []
    n = len(giro)
    for i in range(n):
        a, b = giro[i], giro[(i + 1) % n]
        L = math.dist(a, b)
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        varchi = []
        for c in CANCELLI:
            dist, q = sul_segmento((c["x"], c["y"]), a, b)
            if dist < 1.5:
                t = math.dist(a, q)
                varchi.append((t - c["largo"] / 2, t + c["largo"] / 2))
        if not qui:
            qui = [a]
        for t0, t1 in sorted(varchi):
            qui.append((a[0] + d[0] * t0, a[1] + d[1] * t0))
            pezzi.append(qui)
            qui = [(a[0] + d[0] * t1, a[1] + d[1] * t1)]
        qui.append(b)
    if pezzi:
        pezzi[0] = qui[:-1] + pezzi[0]       # il giro ricomincia dal primo punto
    else:
        pezzi = [qui]
    return pezzi


def allargata(giro, m):
    """Il recinto semplificato e allargato di m metri: la zona dove il gioco non mette campi, alberi e muretti."""
    p = []
    for q in giro:
        if not p or math.dist(p[-1], q) > 15:
            p.append(q)
    cambia = True
    while cambia:
        cambia = False
        for i in range(len(p)):
            if sul_segmento(p[i], p[i - 1], p[(i + 1) % len(p)])[0] < 3:
                p.pop(i)
                cambia = True
                break
    orario = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0
    out = []
    for i, q in enumerate(p):
        a, b = p[i - 1], p[(i + 1) % len(p)]
        n = []
        for s, e in ((a, q), (q, b)):
            L = math.dist(s, e)
            dx, dy = (e[0] - s[0]) / L, (e[1] - s[1]) / L
            n.append((-dy, dx) if orario else (dy, -dx))
        bx, by = n[0][0] + n[1][0], n[0][1] + n[1][1]
        L = math.hypot(bx, by) or 1
        k = m / max(0.5, L / 2)
        out.append((q[0] + bx / L * k, q[1] + by / L * k))
    return out


def costruisci():
    s = json.load(open(PIANTA, encoding="utf-8"))
    giro = coppie(s["recinto"])
    rng = random.Random(14)
    d = {"_nota": "Generato da Tools/aeroporto.py: non si tocca a mano. Metri dal luogo galatina_aeroporto (x est, y nord), angoli "
                  "di Unity (0 = nord, orario). Dati: OpenStreetMap contributors (ODbL), Regione Puglia - SIT Puglia (altezze).",
         "recinto": piatta(giro), "sagoma": [], "pista": {}, "raccordi": [], "piazzali": [], "strade": [], "reti": [],
         "cancelli": [], "edifici": [], "modelli": [], "altane": [], "cartelli": [], "aerei": [], "posti": [], "fari": [], "lampioni": [], "alberi": []}

    # --- pista, raccordi, piazzali
    for a in s["aeroway"]:
        p = coppie(a["p"])
        if a["tipo"] == "runway":
            d["pista"] = {"a": piatta([p[0]]), "b": piatta([p[-1]]), "largo": 58.0, "oltre": 85.0}
            if su_uv(p[0])[0] > su_uv(p[-1])[0]:
                d["pista"]["a"], d["pista"]["b"] = d["pista"]["b"], d["pista"]["a"]
        elif a["tipo"] == "taxiway":
            L = sum(math.dist(q, r) for q, r in zip(p, p[1:]))
            d["raccordi"].append({"p": piatta(p), "w": 21.0 if L > 200 else 13.0})
        elif a["tipo"] == "apron":
            d["piazzali"].append({"p": piatta(p[:-1] if p[0] == p[-1] else p)})
    pa, pb = coppie(d["pista"]["a"])[0], coppie(d["pista"]["b"])[0]

    # --- strade
    for v in s["strade"]:
        p = coppie(v["p"])
        if sum(math.dist(q, r) for q, r in zip(p, p[1:])) > 12:
            d["strade"].append({"p": piatta(p), "w": 4.5 if v["tipo"] == "track" else 6.0, "terra": v["tipo"] == "track"})
    interne = [coppie(v["p"]) for v in d["strade"]]
    for c in CANCELLI:
        L = math.hypot(*c["verso"])
        n = (c["verso"][0] / L, c["verso"][1] / L)
        fuori = (c["x"] + n[0] * 30, c["y"] + n[1] * 30)
        entro = (c["x"] - n[0] * 14, c["y"] - n[1] * 14)
        if c["nome"] == "ovest":     # dritta fino alla pista
            fine = da_uv(su_uv(entro)[0], su_uv(pa)[1] - 20)
        else:                        # fino alla strada interna più vicina
            fine = min((sul_segmento(entro, a, b) for p in interne for a, b in zip(p, p[1:])), key=lambda t: t[0])[1]
        d["strade"].append({"p": piatta([fuori, (c["x"], c["y"]), entro, fine]), "w": 9.0, "terra": False})
        d["cancelli"].append({"nome": c["nome"], "x": c["x"], "y": c["y"], "r": bussola(*n), "largo": c["largo"]})
    d["reti"] = [{"p": piatta(p)} for p in taglia_varchi(giro)]

    # --- edifici
    def modello(n, x, y, r, a=0.0, b=0.0, h=0.0):
        """a, b, h: ingombro (lungo x e z del modello, e altezza) per chi ci cammina attorno."""
        d["modelli"].append({"n": n, "x": round(x, 1), "y": round(y, 1), "r": round(r % 360, 1), "a": round(a, 1), "b": round(b, 1), "h": round(h, 1)})

    # I modelli hanno la bocca verso +Y di Blender, cioè verso -Z in Unity: r è l'angolo da dare perché guardi dove si vuole.
    def faccia(dx, dy):
        return bussola(-dx, -dy)

    sud_ovest = faccia(-V[0], -V[1])
    pieni = []
    for e in s["edifici"]:
        p = coppie(e["p"])
        A = area(p)
        if e["id"] in VIA or A < 18 or not all(dentro(*q, giro) for q in p):
            continue
        (cx, cy), lu, lv = corpo(p) if e["id"] in HANGAR else rettangolo(p)
        pieni.append(p)
        h = min(e["h"] or 0, 16.0)
        if e["id"] in HANGAR:        # i grandi hangar: bocca verso i piazzali, a sud-ovest
            modello(f"aer_hangar_{HANGAR[e['id']]}", cx, cy, sud_ovest, lu, lv, e["h"] or 9.0)
        elif e["id"] == HANGAR_LUNGO:
            modello("aer_hangar_lungo", cx, cy, faccia(*V), lu, lv, 7.0)
        elif e["id"] == RICOVERI:
            for i in range(12):
                u, v = su_uv((98.1 + (239.5 - 98.1) * i / 11, 680.3 + (480.2 - 680.3) * i / 11))
                modello("aer_ricovero", *da_uv(u, v), sud_ovest, 19.0, 15.5, 6.4)
        elif e["id"] == TORRE:
            modello("aer_torre", cx, cy, sud_ovest, 22.0, 14.0, 24.0)
        elif e["id"] == CHIESA:
            modello("chiesa_cappella", cx, cy, sud_ovest, 9.0, 14.0, 8.0)
        else:
            tipo = "tettoia" if e["tipo"] in ("roof",) else "capannone" if e["tipo"] in ("industrial", "shed") else "casa"
            if A < 45 and tipo == "casa":
                tipo = "baracca"
            if e["id"] == "425965521":
                h = 10.0             # i 29 m del catasto sono il serbatoio dell'acqua che ha in mezzo
            h = h or {"tettoia": 3.6, "capannone": 5.0, "baracca": 3.0, "casa": 4.2 if A < 260 else 7.4}[tipo]
            d["edifici"].append({"t": tipo, "h": round(max(h, 2.6), 1), "p": piatta(p)})
    for i in range(8):               # la seconda fila di ricoveri, sul piazzale chiaro: in OSM non c'è, si vede nella foto
        modello("aer_ricovero", 238.5 - 22.3 * U[0] * i, 594.9 - 22.3 * U[1] * i, sud_ovest, 19.0, 15.5, 6.4)
    modello("aer_serbatoio", 812.0, 482.0, sud_ovest, 7.0, 7.0, 27.0)
    modello("aer_radar", 716.0, 52.0, sud_ovest, 8.0, 8.0, 17.0)
    for x, y in (da_uv(su_uv(pa)[0] + 250, su_uv(pa)[1] + 75), da_uv(su_uv(pb)[0] - 250, su_uv(pb)[1] + 62)):
        modello("aer_manica", x, y, 0)
    for c in d["cancelli"]:          # la guardiola accanto al varco, a sinistra di chi entra; le sbarre le mette il gioco
        a = math.radians(c["r"])
        n, lato = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        k = c["largo"] / 2 + 3.4
        modello("aer_corpo_guardia", c["x"] - n[0] * 7 + lato[0] * k, c["y"] - n[1] * 7 + lato[1] * k, faccia(*n), 4.2, 6.0, 3.4)

        if c["nome"] == "principale":
            modello("aer_portale", c["x"], c["y"], faccia(*n))
        for i, k in enumerate((-1, 1)):  # new jersey a zig zag prima della sbarra: si arriva piano
            modello("aer_jersey", c["x"] + n[0] * (13 + 7 * i) + lato[0] * k * c["largo"] * 0.30, c["y"] + n[1] * (13 + 7 * i) + lato[1] * k * c["largo"] * 0.30, faccia(*n))
    modello("aer_monumento", 985.0, 470.0, faccia(0.94, 0.34), 5.2, 5.2, 7.0)

    ostacoli = [[(m["x"] + (i * m["a"] / 2) * U[0] + (j * m["b"] / 2) * V[0], m["y"] + (i * m["a"] / 2) * U[1] + (j * m["b"] / 2) * V[1])
                 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for m in d["modelli"] if m["a"] > 0] + pieni
    vie = [coppie(v["p"]) for v in d["strade"]]
    duro = [(coppie(v["p"]), v["w"]) for v in d["raccordi"]]
    piazzali = [coppie(v["p"]) for v in d["piazzali"]]

    def libero(x, y, m, strada=4.0):
        """Lontano almeno m dagli edifici, 'strada' dalle vie, e fuori da pista, raccordi e piazzali."""
        if not dentro(x, y, giro) or any(dentro(x, y, p) or dal_giro((x, y), p) < m for p in ostacoli):
            return False
        if min(sul_segmento((x, y), a, b)[0] for p in vie for a, b in zip(p, p[1:])) < strada:
            return False
        if sul_segmento((x, y), pa, pb)[0] < 34 or any(dentro(x, y, p) for p in piazzali):
            return False
        return min(sul_segmento((x, y), a, b)[0] - w / 2 for p, w in duro for a, b in zip(p, p[1:])) > 3

    # --- altane di guardia lungo la rete: ai due cancelli e agli angoli, a più di 300 m l'una dall'altra
    posti = []
    for c in d["cancelli"]:
        a = math.radians(c["r"])
        n, lato = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        for k in (-1, 1) if c["nome"] == "principale" else (-1,):
            posti.append((c["x"] - n[0] * 9 + lato[0] * k * (c["largo"] / 2 + (9 if k < 0 else 14)), c["y"] - n[1] * 9 + lato[1] * k * (c["largo"] / 2 + (9 if k < 0 else 14))))
    lungo = []
    for a, b in zip(giro, giro[1:] + giro[:1]):
        L = math.dist(a, b)
        for i in range(max(1, int(L // 40))):
            lungo.append((a[0] + (b[0] - a[0]) * i * 40 / L, a[1] + (b[1] - a[1]) * i * 40 / L, i == 0))
    for solo_angoli in (True, False):
        for x, y, angolo in lungo:
            if solo_angoli and not angolo:
                continue
            for g, m in [(g, m) for m in (8, 13) for g in range(0, 360, 30)]:      # 8 m dentro la rete, o 13 oltre la strada perimetrale
                qx, qy = x + m * math.cos(math.radians(g)), y + m * math.sin(math.radians(g))
                if dentro(qx, qy, giro) and dal_giro((qx, qy), giro) > 5.5 and libero(qx, qy, 6, 5) and all(math.dist((qx, qy), q) > (300 if solo_angoli else 420) for q in posti):
                    posti.append((qx, qy))
                    break
    for x, y in posti:
        _, q = min((sul_segmento((x, y), a, b) for a, b in zip(giro, giro[1:] + giro[:1])), key=lambda t: t[0])
        d["altane"].append({"x": round(x, 1), "y": round(y, 1), "r": bussola(q[0] - x, q[1] - y)})

    # --- i cartelli gialli sulla rete, uno ogni 90 m circa, scritti verso fuori
    for r in d["reti"]:
        p = coppie(r["p"])
        fatto = 40.0
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b)
            t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L) if L else (1, 0)
            while fatto < L:
                x, y = a[0] + t[0] * fatto, a[1] + t[1] * fatto
                n = (t[1], -t[0]) if not dentro(x + t[1], y - t[0], giro) else (-t[1], t[0])
                d["cartelli"].append({"x": round(x + n[0] * .06, 2), "y": round(y + n[1] * .06, 2), "r": bussola(-n[0], -n[1])})
                fatto += 90.0
            fatto -= L

    # --- aerei fermi: sei in fila sul piazzale, qualcuno sotto i ricoveri e davanti agli hangar
    def aereo(x, y, dx, dy):
        d["aerei"].append({"x": round(x, 1), "y": round(y, 1), "r": bussola(dx, dy)})
    (x0, y0), (x1, y1), n = FILA_T
    for i in range(n):
        aereo(x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * i / (n - 1), *V)
    ric = [m for m in d["modelli"] if m["n"] == "aer_ricovero"]
    for i in (2, 5, 9, 13, 16):
        aereo(ric[i]["x"] - V[0] * 1.5, ric[i]["y"] - V[1] * 1.5, -V[0], -V[1])
    for m in d["modelli"]:
        if m["n"] in ("aer_hangar_1", "aer_hangar_2", "aer_hangar_3"):
            x, y = m["x"] - V[0] * (m["b"] / 2 + 24), m["y"] - V[1] * (m["b"] / 2 + 24)
            aereo(x + U[0] * 18, y + U[1] * 18, -V[0], -V[1])

    # --- soldati di guardia: in piedi (h = quota del piano dove stanno)
    def posto(x, y, dx, dy, h=0.0):
        d["posti"].append({"x": round(x, 1), "y": round(y, 1), "r": bussola(dx, dy), "h": h})
    for c in d["cancelli"]:
        a = math.radians(c["r"])
        n, lato = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        for avanti, k in ((-3, 1), (-3, -1), (-12, 0.6), (-15, -1.1)):
            posto(c["x"] + n[0] * avanti + lato[0] * k * (c["largo"] / 2 - 0.6), c["y"] + n[1] * avanti + lato[1] * k * (c["largo"] / 2 - 0.6), *n)
    for m in d["modelli"]:
        if m["n"].startswith("aer_hangar_") and m["n"] != "aer_hangar_lungo":
            posto(m["x"] - V[0] * (m["b"] / 2 + 5) - U[0] * m["a"] * 0.3, m["y"] - V[1] * (m["b"] / 2 + 5) - U[1] * m["a"] * 0.3, -V[0], -V[1])
        elif m["n"] == "aer_hangar_lungo":
            for k in (-0.4, 0.0, 0.4):
                posto(m["x"] + V[0] * 16 + U[0] * m["a"] * k, m["y"] + V[1] * 16 + U[1] * m["a"] * k, *V)
        elif m["n"] == "aer_torre":
            posto(m["x"] - V[0] * 12, m["y"] - V[1] * 12, -V[0], -V[1])
    for a in d["aerei"][1:6:2] + d["aerei"][6:11:2]:
        posto(a["x"] + U[0] * 7.5, a["y"] + U[1] * 7.5, *V)

    # --- fari alti attorno ai piazzali grandi, lampioni lungo le strade fra le palazzine
    for p in piazzali:
        if area(p) < 3500:
            continue
        for a, b in zip(p, p[1:] + p[:1]):
            L = math.dist(a, b)
            for i in range(int(L // 85)):
                t = (i + 0.5) / int(L // 85)
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                g = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
                for k in (3.5, -3.5):
                    q = (x + g[0] * k, y + g[1] * k)
                    if libero(*q, 3, 4.5) and all(math.dist(q, (f["x"], f["y"])) > 55 for f in d["fari"]):
                        d["fari"].append({"x": round(q[0], 1), "y": round(q[1], 1), "r": bussola(x - q[0], y - q[1])})
    for v in d["strade"]:
        if v["terra"]:
            continue
        p = coppie(v["p"])
        fatto = 12.0
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b)
            while fatto < L:
                x, y = a[0] + (b[0] - a[0]) * fatto / L, a[1] + (b[1] - a[1]) * fatto / L
                for k in (v["w"] / 2 + 0.9, -v["w"] / 2 - 0.9):
                    q = (x - (b[1] - a[1]) / L * k, y + (b[0] - a[0]) / L * k)
                    if su_uv(q)[1] > su_uv(pa)[1] + 520 and libero(*q, 1.5, v["w"] / 2 + 0.5) and all(math.dist(q, l) > 30 for l in coppie(d["lampioni"])):
                        d["lampioni"] += [round(q[0], 1), round(q[1], 1)]
                        break
                fatto += 34.0
            fatto -= L

    # --- mezzi militari fermi accanto agli hangar e alla caserma
    quanti = 0
    for x, y in [(m["x"] + U[0] * k * m["a"] * 0.42 - V[0] * (m["b"] / 2 + 9), m["y"] + U[1] * k * m["a"] * 0.42 - V[1] * (m["b"] / 2 + 9))
                 for m in d["modelli"] if m["n"] in ("aer_hangar_2", "aer_hangar_3", "aer_hangar_4") for k in (-1, -0.92)]:
        modello("aer_camion", x, y, sud_ovest, 2.6, 7.2, 3.0)
        quanti += 1

    # --- alberi: quelli della foto che non danno fastidio
    fuori = 0
    for x, y in coppie(s["alberi"]):
        if libero(x, y, 2.5, 4.0) and all(math.dist((x, y), l) > 2.5 for l in coppie(d["lampioni"])):
            d["alberi"] += [x, y]
        else:
            fuori += 1

    d["sagoma"] = [round(v) for q in allargata(giro, 13.0) for v in q]
    righe = ",\n".join(f' "{k}": ' + ("[\n  " + ",\n  ".join(json.dumps(e, separators=(",", ":"), ensure_ascii=False) for e in v) + "\n ]" if v and isinstance(v, list) and isinstance(v[0], dict)
                                     else json.dumps(v, separators=(",", ":"), ensure_ascii=False)) for k, v in d.items())
    open(USCITA, "w", encoding="utf-8", newline="\n").write("{\n" + righe + "\n}\n")
    print(f"aeroporto.json: pista {math.dist(pa, pb):.0f} m, {len(d['edifici'])} edifici e {len(d['modelli'])} modelli, {len(d['altane'])} altane, "
          f"{len(d['aerei'])} aerei, {len(d['posti'])} soldati, {len(d['fari'])} fari, {len(d['lampioni']) // 2} lampioni, {len(d['alberi']) // 2} alberi "
          f"({fuori} tolti)")
    return d


def aggiorna_mondo(d):
    """Riscrive la clearArea del luogo in world.json (una riga di testo: il file resta com'è)."""
    testo = open(MONDO, encoding="utf-8").read()
    sagoma = ";".join(f"{x},{y}" for x, y in coppie(d["sagoma"]))
    nuovo, n = re.subn(r'("id": "' + LUOGO + r'".*?"clearArea": ")[^"]*(")', lambda m: m.group(1) + sagoma + m.group(2), testo, count=1, flags=re.S)
    if not n:
        print(f"ATTENZIONE: in world.json manca il luogo {LUOGO} con la sua clearArea")
    elif nuovo != testo:
        open(MONDO, "w", encoding="utf-8", newline="\n").write(nuovo)
        print("world.json: sagoma del luogo aggiornata")


def anteprima(d, f):
    from PIL import Image, ImageDraw
    k, giro = 0.8, coppie(d["recinto"])                # pixel per metro
    x0, y1 = min(q[0] for q in giro) - 60, max(q[1] for q in giro) + 60
    W, H = int((max(q[0] for q in giro) + 60 - x0) * k), int((y1 - min(q[1] for q in giro) + 60) * k)
    P = lambda p: ((p[0] - x0) * k, (y1 - p[1]) * k)
    im = Image.new("RGB", (W, H), (214, 196, 150))
    g = ImageDraw.Draw(im)
    g.polygon([P(q) for q in coppie(d["sagoma"])], fill=(202, 190, 140))
    g.polygon([P(q) for q in giro], fill=(178, 176, 116))
    for v in d["strade"]:
        g.line([P(q) for q in coppie(v["p"])], fill=(190, 172, 132) if v["terra"] else (120, 120, 122), width=max(2, int(v["w"] * k)), joint="curve")
    for v in d["raccordi"]:
        g.line([P(q) for q in coppie(v["p"])], fill=(150, 150, 148), width=int(v["w"] * k), joint="curve")
    for v in d["piazzali"]:
        g.polygon([P(q) for q in coppie(v["p"])], fill=(188, 184, 172))
    a, b = coppie(d["pista"]["a"])[0], coppie(d["pista"]["b"])[0]
    o = d["pista"]["oltre"]
    g.line([P((a[0] - U[0] * o, a[1] - U[1] * o)), P((b[0] + U[0] * o, b[1] + U[1] * o))], fill=(110, 110, 112), width=int(d["pista"]["largo"] * k))
    g.line([P(a), P(b)], fill=(92, 92, 96), width=int(d["pista"]["largo"] * k))
    g.line([P(a), P(b)], fill=(240, 240, 240), width=2)
    for x, y in coppie(d["alberi"]):
        q = P((x, y)); g.ellipse([q[0] - 2.4, q[1] - 2.4, q[0] + 2.4, q[1] + 2.4], fill=(66, 102, 52))
    colori = {"casa": (222, 196, 150), "capannone": (150, 170, 160), "tettoia": (200, 200, 205), "baracca": (190, 150, 110)}
    for e in d["edifici"]:
        g.polygon([P(q) for q in coppie(e["p"])], fill=colori[e["t"]], outline=(70, 60, 50))
    for m in d["modelli"]:
        t = math.radians(m["r"])
        ex, ez = (math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t))
        g.polygon([P((m["x"] + i * m["a"] / 2 * ex[0] + j * m["b"] / 2 * ez[0], m["y"] + i * m["a"] / 2 * ex[1] + j * m["b"] / 2 * ez[1]))
                   for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=(205, 92, 60), outline=(60, 20, 10))
        q = P((m["x"], m["y"])); w = P((m["x"] - ez[0] * (m["b"] / 2 + 4), m["y"] - ez[1] * (m["b"] / 2 + 4)))
        g.line([q, w], fill=(255, 255, 0), width=1)
    for r in d["reti"]:
        g.line([P(q) for q in coppie(r["p"])], fill=(40, 40, 40), width=2)
    for x, y in coppie(d["lampioni"]):
        q = P((x, y)); g.point([q, (q[0] + 1, q[1])], fill=(255, 240, 120))
    for nome, col, r in (("altane", (20, 60, 200), 5), ("aerei", (255, 255, 255), 4), ("posti", (230, 20, 20), 2), ("fari", (255, 220, 60), 3), ("cancelli", (0, 200, 0), 6)):
        for e in d[nome]:
            q = P((e["x"], e["y"])); t = math.radians(e["r"])
            g.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col, outline=(0, 0, 0))
            g.line([q, (q[0] + math.sin(t) * r * 2.4, q[1] - math.cos(t) * r * 2.4)], fill=(0, 0, 0), width=1)
    im.save(f)
    print("anteprima", f, im.size)


def main(argv):
    if "--estrai" in argv:
        estrai(argv[argv.index("--estrai") + 1])
    d = costruisci()
    aggiorna_mondo(d)
    if "--anteprima" in argv:
        anteprima(d, argv[argv.index("--anteprima") + 1])


if __name__ == "__main__":
    main(sys.argv[1:])
