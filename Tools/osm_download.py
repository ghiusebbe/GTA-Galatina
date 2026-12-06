#!/usr/bin/env python3
"""
Scarica un'area da OpenStreetMap (API ufficiale) e la salva in un unico file .osm.
L'API restituisce al massimo 50.000 nodi per richiesta: se l'area è troppo densa
lo script la divide da solo in quattro riquadri, e così via.

Uso:  python3 Tools/osm_download.py <lon_min> <lat_min> <lon_max> <lat_max> <uscita.osm>
Es.:  python3 Tools/osm_download.py 18.150 40.160 18.190 40.188 galatina.osm

Oppure, per un paese di world.json (area attorno al centro):
      python3 Tools/osm_download.py --town galatina [--km 1.3] <uscita.osm>

Rispetta le regole d'uso dell'API OSM: scarica solo ciò che serve e non ripetere il download inutilmente.
"""
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

API = "https://api.openstreetmap.org/api/0.6/map?bbox={:.5f},{:.5f},{:.5f},{:.5f}"
HERE = os.path.dirname(os.path.abspath(__file__))


def fetch(a, b, c, d, seen, depth=0):
    req = urllib.request.Request(API.format(a, b, c, d), headers={"User-Agent": "salento-map-importer/1.0"})
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(req, timeout=180).read()
            break
        except urllib.error.HTTPError as e:
            data = e.read()
            break
        except Exception as e:  # rete instabile: riprova
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    time.sleep(1)
    if not data.lstrip().startswith(b"<?xml"):
        if depth > 5:
            sys.exit(f"Errore dall'API: {data[:200]!r}")
        mx, my = (a + c) / 2, (b + d) / 2
        for box in ((a, b, mx, my), (mx, b, c, my), (a, my, mx, d), (mx, my, c, d)):
            fetch(*box, seen, depth + 1)
        return
    for el in ET.fromstring(data):
        if el.tag in seen:
            seen[el.tag].setdefault(el.get("id"), el)
    print(f"  riquadro {a:.4f},{b:.4f} ok ({len(seen['node'])} nodi finora)")


def download(lon0, lat0, lon1, lat1, out):
    seen = {"node": {}, "way": {}, "relation": {}}
    fetch(lon0, lat0, lon1, lat1, seen)
    root = ET.Element("osm", version="0.6")
    for k in ("node", "way", "relation"):
        for el in seen[k].values():
            root.append(el)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    print(f"{out}: {len(seen['node'])} nodi, {len(seen['way'])} vie/edifici")


def main():
    if "--town" in sys.argv:
        tid = sys.argv[sys.argv.index("--town") + 1]
        km = float(sys.argv[sys.argv.index("--km") + 1]) if "--km" in sys.argv else 1.3
        out = sys.argv[-1]
        world = json.load(open(os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "world.json"), encoding="utf-8"))
        t = next(t for t in world["towns"] if t["id"] == tid)
        dlat = km * 1000 / 110574
        dlon = km * 1000 / (111320 * math.cos(math.radians(t["lat"])))
        download(t["lon"] - dlon, t["lat"] - dlat, t["lon"] + dlon, t["lat"] + dlat, out)
        return
    if len(sys.argv) < 6:
        print(__doc__)
        sys.exit(1)
    lon0, lat0, lon1, lat1 = map(float, sys.argv[1:5])
    download(lon0, lat0, lon1, lat1, sys.argv[5])


if __name__ == "__main__":
    main()
