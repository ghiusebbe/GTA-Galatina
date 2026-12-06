#!/usr/bin/env python3
"""
Disegna un'anteprima 2D della mappa del gioco (come la vedrebbe il giocatore dall'alto),
usando la stessa proiezione di GeoProjection.cs.

Uso:  python3 Tools/preview_map.py [uscita.png]
Richiede Pillow (pip install pillow).
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "world.json")
MISSIONS = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "missions")


def main(out):
    w = json.load(open(WORLD, encoding="utf-8"))
    lat0, lon0, scale = w["origin"]["lat"], w["origin"]["lon"], w["mapScale"]
    cos0 = math.cos(math.radians(lat0))

    def to_world(lat, lon):
        return ((lon - lon0) * 111320 * cos0 * scale, (lat - lat0) * 110574 * scale)

    towns = {t["id"]: t for t in w["towns"]}
    tw = {t["id"]: to_world(t["lat"], t["lon"]) for t in w["towns"]}

    def poi_pos(p):
        if p.get("town"):
            cx, cy = tw[p["town"]]
            return cx + p.get("offset", {}).get("x", 0), cy + p.get("offset", {}).get("y", 0)
        x, y = to_world(p["lat"], p["lon"])
        return x + p.get("offset", {}).get("x", 0), y + p.get("offset", {}).get("y", 0)

    pois = {p["id"]: poi_pos(p) for p in w["pois"]}
    coast = [to_world(c["lat"], c["lon"]) for c in w["coastline"]]

    xs = [c[0] for c in coast]; ys = [c[1] for c in coast]
    minx, maxx, miny, maxy = min(xs) - 800, max(xs) + 800, min(ys) - 800, max(ys) + 800
    W = 1600
    k = W / (maxx - minx)
    H = int((maxy - miny) * k)

    def px(p):
        return ((p[0] - minx) * k, (maxy - p[1]) * k)

    img = Image.new("RGB", (W, H), (22, 110, 140))
    d = ImageDraw.Draw(img)
    d.polygon([px(c) for c in coast], fill=(150, 80, 50), outline=(225, 200, 150))

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 15)
        small = ImageFont.truetype("DejaVuSans.ttf", 11)
        title = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
    except OSError:
        font = small = title = ImageFont.load_default()

    for r in w["roads"]:
        pts = [px(tw[s] if s in tw else pois[s]) for s in r["towns"]]
        width = {"statale": 5, "provinciale": 3, "litoranea": 3, "sterrata": 2}.get(r["kind"], 3)
        color = (240, 210, 80) if r["kind"] == "statale" else (60, 60, 62) if r["kind"] != "sterrata" else (205, 170, 120)
        d.line(pts, fill=color, width=width, joint="curve")

    for tid, t in towns.items():
        x, y = px(tw[tid])
        r = t["radius"] * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=(238, 232, 218), outline=(120, 110, 90))
        d.text((x + r + 3, y - 9), t["name"], fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))

    # luoghi delle missioni
    used = set()
    if os.path.isdir(MISSIONS):
        for fn in sorted(f for f in os.listdir(MISSIONS) if f.endswith(".json")):
            m = json.load(open(os.path.join(MISSIONS, fn), encoding="utf-8"))
            used.add(m["startPoi"])
            for s in m["steps"]:
                if s.get("poi"):
                    used.add(s["poi"])
    for pid, p in pois.items():
        x, y = px(p)
        c = (255, 205, 30) if pid in used else (200, 200, 200)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c, outline=(0, 0, 0))

    start = px(pois[w["startPoi"]])
    d.ellipse([start[0] - 7, start[1] - 7, start[0] + 7, start[1] + 7], outline=(255, 255, 255), width=3)

    d.text((20, 18), "Terra d'Otranto — anteprima della mappa", fill=(255, 255, 255), font=title, stroke_width=2, stroke_fill=(0, 0, 0))
    km = 1000 * k
    d.line([(20, H - 30), (20 + km, H - 30)], fill=(255, 255, 255), width=4)
    d.text((20, H - 52), f"1 km di gioco (= {1 / scale:.0f} km reali)", fill=(255, 255, 255), font=small)
    d.text((W - 420, H - 52), "● giallo = luoghi delle missioni   ◯ = partenza (stazione di Galatina)",
           fill=(255, 255, 255), font=small)

    img.save(out)
    print("Salvata:", out, f"({W}x{H}); mappa di gioco ~{(maxx - minx) / 1000:.1f} x {(maxy - miny) / 1000:.1f} km")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "Docs", "Salento", "mappa_anteprima.png"))
