#!/usr/bin/env python3
"""
Dà a ogni monumento dei paesi la sua forma vera (statua, busto, stele, croce, colonna, obelisco, scultura, caduti).

Prima tutto quello che OpenStreetMap chiama "memorial" o "artwork" (busti, targhe, murales...) diventava un monumento ai
caduti, e i monumenti veri disegnati come sagome mancavano. Qui si leggono punti e sagome; quello che sta su un muro
(targhe, murales, statue al primo piano) o dentro un modello già fatto non si mette.
Le eccezioni decise a mano stanno in Tools/sorgenti/monumenti.json.

dettagli_citta.py lo usa da solo quando si importa un paese. Per rifare solo i monumenti, senza toccare il resto:

    python3 Tools/monumenti.py <estratto.json> [paese...]        # si può rilanciare quante volte si vuole

L'estratto si scarica una volta da un server Overpass (dati OpenStreetMap, licenza ODbL) con la richiesta:
    [out:json];(nwr[historic=memorial](39.75,17.9,40.55,18.6);nwr[tourism=artwork](39.75,17.9,40.55,18.6););out center tags;
Leuca non si tocca: le forme le scrive natura_paesi.py.

    python3 Tools/monumenti.py --doppioni <paese> [paese...]     # senza rete: toglie solo i generici che cadono dentro un modello appena fatto

    python3 Tools/monumenti.py --quota <paese> <lat> <lon>       # quota del terreno di gioco lì e attorno, per la "spianata" di un luogo
"""
import json
import math
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import zona  # noqa: E402

RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
FORME = {"statue": "statua", "bust": "busto", "stele": "stele", "stone": "stele", "obelisk": "obelisco", "column": "colonna",
         "cross": "croce", "sculpture": "scultura", "installation": "scultura", "ship": "scultura", "war_memorial": "caduti"}
SUI_MURI = ("plaque", "mural", "mosaic", "graffiti", "relief", "azulejo", "tilework", "street_art")
NEL_NOME = (("caduti", "caduti"), ("obelisco", "obelisco"), ("colonna", "colonna"), ("busto", "busto"), ("statu", "statua"), ("san ", "statua"), ("croce", "croce"))


def forma(tag, codice=""):
    """la forma da disegnare, "" se non va disegnato, None se non è un monumento. codice = "n" o "w" + numero di OSM."""
    if tag.get("historic") != "memorial" and tag.get("tourism") != "artwork":
        return None
    if codice in _a_mano():
        return _a_mano()[codice]
    tipo = tag.get("memorial") or tag.get("artwork_type") or ""
    if tipo in SUI_MURI or tag.get("level", "0") not in ("0", ""):
        return ""
    nome = tag.get("name", "").lower()
    for pezzo, f in NEL_NOME[:3]:                          # il nome dice più del tipo: "Colonna di San Sebastiano" è segnata come statua
        if pezzo in nome and tipo != "stone":
            return f
    if tipo in FORME:
        return FORME[tipo]
    for pezzo, f in NEL_NOME[3:]:
        if nome.startswith(pezzo):
            return f
    return "scultura" if tag.get("tourism") == "artwork" else "stele"


def _a_mano(letto={}):
    if not letto:
        with open(os.path.join(QUI, "sorgenti", "monumenti.json"), encoding="utf-8") as f:
            letto.update({v["osm"]: v["forma"] for v in json.load(f)["eccezioni"]})
    return letto


def _dentro(x, y, p):
    ok = False
    for i in range(0, len(p), 2):
        ax, ay, bx, by = p[i - 2], p[i - 1], p[i], p[i + 1]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            ok = not ok
    return ok


def _modelli(paese, dati, cos0, luoghi):
    """punti e raggi dei luoghi che hanno già un modello: lì il monumento c'è già."""
    out = []
    for p in luoghi:
        if p.get("town") == paese and "lat" in p and os.path.exists(os.path.join(RES, "Landmarks", p["id"] + ".prefab")):
            s = p.get("offset") or {}
            lon, lat = (p["lon"], p["lat"]) if p["lat"] or p["lon"] else (dati["centerLon"], dati["centerLat"])    # 0, 0 = dal centro del paese
            out.append(((lon - dati["centerLon"]) * 111320 * cos0 + s.get("x", 0), (lat - dati["centerLat"]) * 110574 + s.get("y", 0),
                        max(4.0, p.get("clearRadius", 0))))
    return out


def scegli(paese, dati, voci, cos0, luoghi):
    """voci = (tag, codice OSM, x, y). Rende gli oggetti da mettere nel paese."""
    modelli, out = _modelli(paese, dati, cos0, luoghi), []
    for tag, codice, x, y in sorted(voci, key=lambda v: v[1][0] != "w"):     # prima le sagome: se c'è anche il punto, vale la sagoma
        f = forma(tag, codice)
        if not f or zona.fuori(dati, x, y) > 0 or any(math.hypot(x - a, y - b) < r for a, b, r in modelli):
            continue
        if any(math.hypot(x - o["x"], y - o["y"]) < 2 for o in out) or any(_dentro(x, y, b["points"]) for b in dati["buildings"]):
            continue                                       # doppione, oppure dentro una casa: è sulla facciata
        out.append({"kind": "monumento", "x": round(x, 1), "y": round(y, 1), "forma": f})
    return sorted(out, key=lambda o: (o["x"], o["y"]))


def quota(paese, lat, lon):
    """quote di rilievo.bytes nel punto e a 10 e 40 metri, in metri sul mare."""
    from bordi_strade import Rilievo
    from proiezione import Proiezione
    with open(os.path.join(RES, "world.json"), encoding="utf-8") as f:
        mondo = json.load(f)
    t = next((t for t in mondo["towns"] if t["id"] == paese), None)
    if not t:
        sys.exit(f"Paese '{paese}' sconosciuto.")
    x, z = Proiezione(mondo).gioco(t["lat"], t["lon"])
    x += (lon - t["lon"]) * 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
    z += (lat - t["lat"]) * 110574
    r = Rilievo()
    for nome, m in (("qui", 0), ("a 10 m", 10), ("a 40 m", 40)):
        print(f"{nome:7}", "  ".join(f"{v} {r(x + a * m, z + b * m):.2f}" for v, a, b in (("est", 1, 0), ("ovest", -1, 0), ("nord", 0, 1), ("sud", 0, -1))[:4 if m else 1]).replace("est ", "", 0 if m else 1))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if arg[0] == "--quota":
        return quota(arg[1], float(arg[2]), float(arg[3]))
    solo_doppioni = arg[0] == "--doppioni"
    if solo_doppioni and len(arg) < 2:
        sys.exit(__doc__)
    elementi = []
    if not solo_doppioni:
        with open(arg[0], encoding="utf-8") as f:
            elementi = [e for e in json.load(f)["elements"] if e.get("tags") and ("lat" in e or "center" in e)]
    with open(os.path.join(RES, "world.json"), encoding="utf-8") as f:
        mondo = json.load(f)
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
    for nome in arg[1:] or sorted(n[:-5] for n in os.listdir(os.path.join(RES, "towns")) if n.endswith(".json")):
        if nome == "leuca":
            continue
        via = os.path.join(RES, "towns", nome + ".json")
        with open(via, encoding="utf-8", newline="") as f:
            testo = f.read()
        d = json.loads(testo)
        voci = []
        for e in elementi:
            q = e.get("center", e)
            voci.append((e["tags"], e["type"][0] + str(e["id"]), (q["lon"] - d["centerLon"]) * 111320 * cos0, (q["lat"] - d["centerLat"]) * 110574))
        vecchi = [o for o in d.get("oggetti", []) if o["kind"] == "monumento"]
        if solo_doppioni:
            modelli = _modelli(nome, d, cos0, mondo["pois"])
            nuovi = [o for o in vecchi if all(math.hypot(o["x"] - a, o["y"] - b) >= r for a, b, r in modelli)]
        else:
            nuovi = scegli(nome, d, voci, cos0, mondo["pois"])
        if nuovi == vecchi:
            continue
        compatto = json.dumps(d, ensure_ascii=False, separators=(",", ":")) == testo.strip()
        d["oggetti"] = [o for o in d.get("oggetti", []) if o["kind"] != "monumento"] + nuovi
        with open(via, "w", encoding="utf-8", newline="") as f:
            f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":") if compatto else None) + testo[len(testo.rstrip()):])
        conta = {}
        for o in nuovi:
            conta[o["forma"]] = conta.get(o["forma"], 0) + 1
        print(f"  {nome}: {len(vecchi)} -> {len(nuovi)}  {conta}{'' if compatto else '  (file non compatto)'}")


if __name__ == "__main__":
    main()
