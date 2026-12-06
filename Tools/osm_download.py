#!/usr/bin/env python3
"""
Scarica un'area da OpenStreetMap (API ufficiale) a riquadri e la unisce in un unico file .osm.
L'API restituisce al massimo 50.000 nodi per richiesta: per un paese intero servono più riquadri.

Uso:  python3 Tools/osm_download.py <nome> <lon_min> <lat_min> <lon_max> <lat_max> <uscita.osm> [riquadri_per_lato]
Es.:  python3 Tools/osm_download.py galatina 18.150 40.160 18.190 40.188 galatina.osm 3

Rispetta le regole d'uso dell'API OSM: scarica solo ciò che serve e non ripetere il download inutilmente.
"""
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

API = "https://api.openstreetmap.org/api/0.6/map?bbox={},{},{},{}"


def main():
    if len(sys.argv) < 7:
        print(__doc__)
        sys.exit(1)
    _, lon0, lat0, lon1, lat1 = sys.argv[1], *map(float, sys.argv[2:6])
    out = sys.argv[6]
    n = int(sys.argv[7]) if len(sys.argv) > 7 else 3

    seen = {"node": {}, "way": {}, "relation": {}}
    for i in range(n):
        for j in range(n):
            a = lon0 + (lon1 - lon0) * i / n
            b = lat0 + (lat1 - lat0) * j / n
            c = lon0 + (lon1 - lon0) * (i + 1) / n
            d = lat0 + (lat1 - lat0) * (j + 1) / n
            url = API.format(round(a, 5), round(b, 5), round(c, 5), round(d, 5))
            req = urllib.request.Request(url, headers={"User-Agent": "salento-map-importer/1.0"})
            data = urllib.request.urlopen(req, timeout=120).read()
            if not data.lstrip().startswith(b"<?xml"):
                sys.exit(f"Errore dall'API per il riquadro {i},{j}: {data[:200]!r}\nProva con più riquadri.")
            for el in ET.fromstring(data):
                if el.tag in seen:
                    seen[el.tag].setdefault(el.get("id"), el)
            print(f"riquadro {i * n + j + 1}/{n * n} ok")
            time.sleep(1)

    root = ET.Element("osm", version="0.6")
    for k in ("node", "way", "relation"):
        for el in seen[k].values():
            root.append(el)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    print(f"{out}: {len(seen['node'])} nodi, {len(seen['way'])} vie/edifici")


if __name__ == "__main__":
    main()
