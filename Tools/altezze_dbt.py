#!/usr/bin/env python3
"""
Altezze VERE degli edifici dal Database Topografico della Regione Puglia (DBT 2006, servizio
pubblico ArcGIS del SIT Puglia, layer "INGOMBRI AL SUOLO - EDIFICIO").

Per ogni edificio il DBT dà la sagoma 3D (Z = quota del terreno) e EDIFC_QE (quota della gronda, m s.l.m.):
    altezza = EDIFC_QE - quota minima del terreno sotto la sagoma

Cosa fa su Resources/Salento/towns/<paese>.json (da lanciare DOPO osm_to_salento.py):
  1. ogni edificio OSM prende l'altezza dell'edificio DBT che contiene il suo centro;
  2. le case "procedurale" (inventate dove OSM non ha edifici) vengono sostituite dalle sagome vere del DBT
     che non corrispondono a nessun edificio OSM.

Uso:   python3 Tools/altezze_dbt.py galatina [altri paesi...]      (oppure: --tutti, --solo-pulizia)
       (senza python: blender -b --python Tools/altezze_dbt.py -- galatina)
I dati scaricati restano in Tools/dbt_cache/<paese>.json: per riscaricarli cancella il file.

Dati © Regione Puglia - SIT Puglia (DBT Multiscala 2006): citare la fonte nei crediti.
"""
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
CACHE = os.path.join(QUI, "dbt_cache")
SERVIZIO = ("http://webapps.sit.puglia.it/arcgis/rest/services/Operationals/"
            "DBTICoperturaTopologica/MapServer/{}/query")
ALTEZZA_MIN, ALTEZZA_MAX = 2.5, 50.0

# ingombro a terra (m, est x nord, già ruotato) dei modelli che cadono dentro un isolato DBT, +0.5 m di margine.
# Misure dal log di Unity: "[Salento] Modello '<id>': X x Y x Z m" (Logs/Editor.log). Senza voce: 2 x clearRadius.
INGOMBRI = {
    "galatina_pasticceria": (11.6, 12.8),
    "galatina_casa_nonna": (10.3, 11.9),
    "galatina_cappella": (8.5, 8.0),       # tiene solo libera la porta: il taglio vero, ruotato, è in Tools/sorgenti/galatina_cappella/LEGGIMI.md
}


def interroga(lon0, lat0, lon1, lat1, profondita=0, strato=46, campi="OBJECTID,EDIFC_QE,EDIFC_USO", z=True):
    """Oggetti di uno strato DBT nel riquadro (lon/lat; 46 = edifici). Il servizio ne dà al massimo 1000:
    se pieno, divide in quattro."""
    q = urllib.parse.urlencode({
        "geometry": f"{lon0},{lat0},{lon1},{lat1}", "geometryType": "esriGeometryEnvelope",
        "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects",
        "outFields": campi, "returnZ": "true" if z else "false", "f": "json"})
    req = urllib.request.Request(SERVIZIO.format(strato) + "?" + q, headers={"User-Agent": "salento-map-importer/1.0"})
    for tentativo in range(4):
        try:
            data = json.loads(urllib.request.urlopen(req, timeout=120).read())
            break
        except Exception:
            if tentativo == 3:
                raise
            time.sleep(3 * (tentativo + 1))
    if "error" in data:
        raise RuntimeError(data["error"])
    feats = data.get("features", [])
    if len(feats) >= 1000 and profondita < 6:
        mx, my = (lon0 + lon1) / 2, (lat0 + lat1) / 2
        feats = []
        for a, b, c, d in ((lon0, lat0, mx, my), (mx, lat0, lon1, my), (lon0, my, mx, lat1), (mx, my, lon1, lat1)):
            feats += interroga(a, b, c, d, profondita + 1, strato, campi, z)
    return feats


def scarica(town, lat0, lon0, radius):
    """Edifici DBT attorno al centro del paese, con cache su disco (id unici: i riquadri si sovrappongono)."""
    os.makedirs(CACHE, exist_ok=True)
    percorso = os.path.join(CACHE, town + ".json")
    if os.path.exists(percorso):
        return json.load(open(percorso, encoding="utf-8"))
    dlat = (radius + 50) / 110574
    dlon = (radius + 50) / (111320 * math.cos(math.radians(lat0)))
    feats = interroga(lon0 - dlon, lat0 - dlat, lon0 + dlon, lat0 + dlat)
    unici = {}
    for f in feats:
        unici[f["attributes"]["OBJECTID"]] = {"qe": f["attributes"].get("EDIFC_QE"),
                                              "uso": f["attributes"].get("EDIFC_USO"),
                                              "rings": f["geometry"]["rings"]}
    out = list(unici.values())
    json.dump(out, open(percorso, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"  {town}: scaricati {len(out)} edifici DBT")
    return out


def area(pts):
    return sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1)) / 2


def dentro(p, pts):
    x, y, ok = p[0], p[1], False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            ok = not ok
        j = i
    return ok


def centro(pts):
    n = len(pts) - 1 if pts[0] == pts[-1] else len(pts)
    return sum(p[0] for p in pts[:n]) / n, sum(p[1] for p in pts[:n]) / n


def taglia(pts, nx, ny, c):
    """Sutherland-Hodgman: la parte del poligono (aperto) con nx*x + ny*y <= c."""
    out = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        da, db = nx * a[0] + ny * a[1] - c, nx * b[0] + ny * b[1] - c
        if da <= 0:
            out.append(a)
        if (da < 0) != (db < 0) and da != db:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def sottrai_rettangolo(pts, x0, y0, x1, y1):
    """Poligono chiuso meno il rettangolo: fino a 4 pezzi (sinistra, destra, sotto, sopra il rettangolo)."""
    p = pts[:-1] if pts[0] == pts[-1] else pts
    pezzi = [taglia(p, 1, 0, x0),                                   # a ovest
             taglia(p, -1, 0, -x1)]                                 # a est
    mezzo = taglia(taglia(p, -1, 0, -x0), 1, 0, x1)
    pezzi += [taglia(mezzo, 0, 1, y0), taglia(mezzo, 0, -1, -y1)]   # a sud, a nord
    return [q + [q[0]] for q in pezzi if len(q) >= 3 and abs(area(q + [q[0]])) > 2]


SPECIALI = ("church", "basilica", "cathedral", "chapel", "tower", "bell_tower", "water_tower", "lighthouse", "silo", "chimney")


def ripulisci(edifici):
    """Il DBT dà una quota di gronda sola per isolato: se dentro c'è un campanile, un faro o un condominio, tutte le
    case vicine prendevano la sua altezza (a Leuca tre "grattacieli" accanto al faro, a Lecce case di un piano alte
    49 m). Dove i piani di OSM dicono molto meno, l'altezza si ferma a piani x 4,5 + 1,5 (i piani dei palazzi vecchi
    sono alti); una casa senza piani né nome, alta più di 1,6 volte il suo lato, perde l'altezza (la sceglie il gioco).
    Ritorna quante ne ha corrette."""
    n = 0
    for b in edifici:
        h, piani = b.get("height") or 0, b.get("levels") or 0
        if h <= 0:
            continue
        if piani > 0 and h > piani * 6 + 4:
            b["height"] = piani * 4.5 + 1.5
            n += 1
        elif piani == 0 and not b.get("name") and b.get("kind") not in SPECIALI and h > 14:
            p = b["points"]
            k = len(p) // 2
            a = abs(sum(p[2 * i] * p[2 * ((i + 1) % k) + 1] - p[2 * ((i + 1) % k)] * p[2 * i + 1] for i in range(k))) / 2
            if h > 1.6 * math.sqrt(max(a, 1.0)):
                b["height"] = 0
                n += 1
    return n


def elabora(town_id, world, cos0):
    path = os.path.join(RES, "towns", town_id + ".json")
    data = json.load(open(path, encoding="utf-8"))
    lat0, lon0, radius = data["centerLat"], data["centerLon"], data["radius"]

    def local(lon, lat):
        return round((lon - lon0) * 111320 * cos0, 1), round((lat - lat0) * 110574, 1)

    # luoghi di questo paese con un modello 3D (Resources/Salento/Landmarks/<id>.*): punto e ingombro (est, nord)
    modelli = {f.split(".")[0] for f in os.listdir(os.path.join(RES, "Landmarks")) if not f.endswith(".meta")}
    punti_modelli = []
    for p in world["pois"]:
        if p.get("town") == town_id and p.get("modello", p["id"]) in modelli:
            x, y = local(p["lon"], p["lat"]) if "lon" in p else (0.0, 0.0)   # senza coordinate: centro paese + offset
            off = p.get("offset") or {}
            r = 2 * (p.get("clearRadius") or 6)
            punti_modelli.append(((x + off.get("x", 0), y + off.get("y", 0)), INGOMBRI.get(p["id"], (r, r))))

    # sagome DBT in coordinate locali; in ArcGIS gli anelli esterni girano in senso orario (area < 0)
    dbt = []
    for f in scarica(town_id, lat0, lon0, radius):
        for ring in f["rings"]:
            pts = [local(p[0], p[1]) for p in ring]
            if len(pts) < 4 or area(pts) >= 0:
                continue
            h = (f["qe"] or 0) - min(p[2] for p in ring)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            dbt.append({"pts": pts[::-1], "h": round(h, 1) if ALTEZZA_MIN <= h <= ALTEZZA_MAX else 0.0,
                        "box": (min(xs), min(ys), max(xs), max(ys)), "usato": False})
    if not dbt:
        print(f"  {town_id}: nessun edificio DBT, file lasciato com'è")
        return

    def punti(b):
        return [(b["points"][i], b["points"][i + 1]) for i in range(0, len(b["points"]), 2)]

    # 1. per ogni isolato DBT, gli edifici OSM che ci stanno dentro (col centro) e quanta superficie coprono
    osm = [b for b in data["buildings"] if b["kind"] not in ("procedurale", "dbt")]   # "dbt": giro precedente
    for b in osm:
        p = punti(b)
        b["_c"], b["_a"] = centro(p), abs(area(p))
    for d in dbt:
        x0, y0, x1, y1 = d["box"]
        d["osm"] = [b for b in osm if x0 <= b["_c"][0] <= x1 and y0 <= b["_c"][1] <= y1 and dentro(b["_c"], d["pts"])]

    # OSM copre l'isolato (>= 60%): si tiene OSM. Lo copre solo in parte: l'isolato DBT prende il posto degli
    # edifici OSM generici che contiene, se no resterebbe un buco. Con dentro un edificio speciale (chiesa,
    # scuola, con nome...) si tiene OSM e il resto dell'isolato resta alle case inventate di prima
    via, case_restano = set(), []
    for d in dbt:
        if not d["osm"]:
            continue
        copertura = sum(b["_a"] for b in d["osm"]) / max(1.0, abs(area(d["pts"])))
        speciale = any(b["kind"] not in ("yes", "shed") or b.get("name") for b in d["osm"])
        if copertura >= 0.6:
            d["usato"] = True
        elif not speciale:
            via.update(id(b) for b in d["osm"])
        else:
            d["usato"] = True
            case_restano.append(d)
    osm = [b for b in osm if id(b) not in via]

    # altezze agli edifici OSM rimasti
    con_altezza = 0
    for d in dbt:
        for b in d["osm"]:
            if id(b) not in via and d["h"] > 0 and not b.get("height"):
                b["height"] = d["h"]
                con_altezza += 1

    # isolati il cui centro cade dentro un edificio OSM: stesso edificio disegnato in modo diverso
    osm_pts = [punti(b) for b in osm]
    for d in dbt:
        if not d["usato"]:
            c = centro(d["pts"])
            d["usato"] = any(dentro(c, p) for p in osm_pts)

    # 2. al posto delle case inventate, le sagome DBT senza corrispondente in OSM (tutte dentro il raggio).
    # Se un isolato contiene un luogo con modello 3D, il gioco toglierebbe l'isolato intero: si ritaglia
    # solo l'ingombro del modello e l'isolato resta attorno
    nuovi = []
    for d in dbt:
        if d["usato"] or any(math.hypot(x, y) > radius for x, y in d["pts"]):
            continue
        pezzi = [d["pts"]]
        for (px, py), (lx, ly) in punti_modelli:
            if dentro((px, py), d["pts"]):
                pezzi = [q for p in pezzi for q in sottrai_rettangolo(p, px - lx / 2, py - ly / 2, px + lx / 2, py + ly / 2)]
        for p in pezzi:
            nuovi.append({"levels": 0, "height": d["h"], "kind": "dbt", "name": "",
                          "points": [round(c, 1) for q in p for c in q]})
    restano = [b for b in data["buildings"] if b["kind"] == "procedurale"
               and any(dentro(centro(punti(b)), d["pts"]) for d in case_restano)]
    tolti = sum(1 for b in data["buildings"] if b["kind"] == "procedurale") - len(restano)
    for b in osm:
        del b["_c"], b["_a"]
    data["buildings"] = osm + nuovi + restano
    corrette = ripulisci(data["buildings"])
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"  {town_id}: {corrette} altezze non credibili corrette")
    print(f"  {town_id}: {con_altezza}/{len(osm)} edifici OSM con altezza vera, {len(via)} OSM sostituiti da isolati DBT, "
          f"{tolti} case inventate sostituite da {len(nuovi)} sagome DBT")


def _verifica():
    # quadrato 10x10 meno il rettangolo 4..6 x 4..6 al centro: restano 96 m2 in 4 pezzi
    q = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
    pezzi = sottrai_rettangolo(q, 4, 4, 6, 6)
    assert len(pezzi) == 4 and abs(sum(area(p) for p in pezzi) - 96) < 1e-6, pezzi
    assert not any(dentro((5, 5), p) for p in pezzi)
    casa = lambda **k: dict({"levels": 0, "height": 49.0, "kind": "yes", "name": "", "points": [0, 0, 8, 0, 8, 8, 0, 8]}, **k)
    prova = [casa(), casa(levels=1), casa(levels=13), casa(kind="tower"), casa(height=9.0), casa(points=[0, 0, 40, 0, 40, 40, 0, 40])]
    assert ripulisci(prova) == 2 and [b["height"] for b in prova] == [0, 6.0, 49.0, 49.0, 9.0, 49.0], prova


def main(argv):
    _verifica()
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    cos0 = math.cos(math.radians(world["origin"]["lat"]))
    towns = argv
    if "--tutti" in argv:
        towns = sorted(f[:-5] for f in os.listdir(os.path.join(RES, "towns")) if f.endswith(".json"))
    if "--solo-pulizia" in argv:      # senza scaricare niente: corregge solo le altezze non credibili già nei file
        for t in sorted(f[:-5] for f in os.listdir(os.path.join(RES, "towns")) if f.endswith(".json")):
            path = os.path.join(RES, "towns", t + ".json")
            data = json.load(open(path, encoding="utf-8"))
            n = ripulisci(data["buildings"])
            if n:
                json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
            print(f"  {t}: {n} altezze non credibili corrette")
        return
    if not towns:
        sys.exit(__doc__)
    for t in towns:
        elabora(t, world, cos0)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
