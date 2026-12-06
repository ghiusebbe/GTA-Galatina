#!/usr/bin/env python3
"""
Converte un estratto di OpenStreetMap (.osm XML) nel formato letto da OsmTownBuilder.cs,
così un paese viene costruito con le sue VIE e i suoi EDIFICI reali invece della griglia procedurale.

1) Scarica i dati del paese (esempio: centro di Galatina, ~1.2 km di lato) da Overpass:

   curl -o galatina.osm "https://overpass-api.de/api/map?bbox=18.1630,40.1690,18.1770,40.1790"

   oppure, con una query più selettiva (solo strade ed edifici):

   curl -o galatina.osm --data-urlencode 'data=[out:xml][timeout:60];
     (way["highway"](40.1690,18.1630,40.1790,18.1770);
      way["building"](40.1690,18.1630,40.1790,18.1770););
     (._;>;); out body;' https://overpass-api.de/api/interpreter

2) Converti:

   python3 Tools/osm_to_salento.py galatina.osm galatina

   Crea Assets/Salento/Resources/Salento/towns/galatina.json. Il nome (secondo argomento) deve essere
   l'id della città in world.json. Il centro usato è quello della città in world.json.

Dati © OpenStreetMap contributors, licenza ODbL: se pubblichi il gioco, cita la fonte nei crediti.
"""
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")

ROAD_WIDTH = {
    "primary": 11, "secondary": 10, "tertiary": 9, "unclassified": 7, "residential": 7,
    "living_street": 5, "service": 4.5, "pedestrian": 6, "footway": 2.5, "track": 4, "trunk": 13,
}
SKIP_HIGHWAY = {"path", "steps", "cycleway", "bridleway", "construction", "proposed", "platform", "corridor"}


def convert(osm_path, town_id):
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    town = next((t for t in world["towns"] if t["id"] == town_id), None)
    if town is None:
        sys.exit(f"Città '{town_id}' non trovata in world.json")
    lat0, lon0 = town["lat"], town["lon"]
    cos0 = math.cos(math.radians(world["origin"]["lat"]))

    def local(lat, lon):
        return round((lon - lon0) * 111320 * cos0, 2), round((lat - lat0) * 110574, 2)

    root = ET.parse(osm_path).getroot()
    nodes = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in root.iter("node")}

    ways, buildings = [], []
    for w in root.iter("way"):
        tags = {t.get("k"): t.get("v") for t in w.iter("tag")}
        refs = [nd.get("ref") for nd in w.iter("nd")]
        pts = []
        for r in refs:
            if r in nodes:
                pts.extend(local(*nodes[r]))
        if len(pts) < 4:
            continue

        if "building" in tags:
            levels = tags.get("building:levels", "")
            height = tags.get("height", "").replace("m", "").strip()
            b = {"levels": int(float(levels)) if levels.replace(".", "", 1).isdigit() else 1,
                 "height": float(height) if height.replace(".", "", 1).isdigit() else 0.0,
                 "kind": tags.get("building", "yes"),
                 "points": pts}
            if tags.get("amenity") == "place_of_worship":
                b["kind"] = "church"
            buildings.append(b)
        elif "highway" in tags and tags["highway"] not in SKIP_HIGHWAY:
            hw = tags["highway"]
            width = ROAD_WIDTH.get(hw.replace("_link", ""), 6)
            if "width" in tags:
                try:
                    width = float(tags["width"].replace("m", ""))
                except ValueError:
                    pass
            ways.append({"kind": hw, "width": width, "points": pts})

    out = {"town": town_id, "centerLat": lat0, "centerLon": lon0, "ways": ways, "buildings": buildings}
    os.makedirs(os.path.join(RES, "towns"), exist_ok=True)
    out_path = os.path.join(RES, "towns", town_id + ".json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"{out_path}: {len(ways)} strade, {len(buildings)} edifici")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    convert(sys.argv[1], sys.argv[2])
