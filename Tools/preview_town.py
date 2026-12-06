#!/usr/bin/env python3
"""
Disegna dall'alto un paese importato da OpenStreetMap (Resources/Salento/towns/<id>.json)
con edifici, vie, piazze e i luoghi di world.json.

Uso:  python3 Tools/preview_town.py galatina [uscita.png]
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")


def main(town_id, out):
    town = json.load(open(os.path.join(RES, "towns", town_id + ".json"), encoding="utf-8"))
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    shops_path = os.path.join(RES, "negozi.json")
    if os.path.exists(shops_path):
        world["pois"] += json.load(open(shops_path, encoding="utf-8"))["pois"]
    tdef = next(t for t in world["towns"] if t["id"] == town_id)
    cos0 = math.cos(math.radians(world["origin"]["lat"]))
    R = town["radius"]
    W = 1600
    k = W / (2 * R + 80)

    def px(x, y):
        return (W / 2 + x * k, W / 2 - y * k)

    def pairs(flat):
        return [px(flat[i], flat[i + 1]) for i in range(0, len(flat) - 1, 2)]

    img = Image.new("RGB", (W, W), (150, 80, 50))
    d = ImageDraw.Draw(img)
    if town.get("maskRuns"):
        # paese di mare: disegna il mare vero (celle senza terra)
        cell, n, runs = town["maskCell"], town["maskSize"], town["maskRuns"]
        d.rectangle([0, 0, W, W], fill=(22, 110, 140))
        i = 0
        for row in range(n):
            cnt = runs[i]; i += 1
            for _ in range(cnt):
                start, length = runs[i], runs[i + 1]; i += 2
                x0, y0 = px(-R + start * cell, -R + (row + 1) * cell)
                x1, y1 = px(-R + (start + length) * cell, -R + row * cell)
                d.rectangle([x0, y0, x1, y1], fill=(150, 80, 50))
    d.ellipse([px(-R, R), px(R, -R)], outline=(255, 255, 255), width=2)

    colors = {"piazza": (205, 190, 160), "parco": (100, 125, 65), "campo": (110, 140, 70), "parcheggio": (70, 70, 72)}
    for a in town["areas"]:
        d.polygon(pairs(a["points"]), fill=colors.get(a["kind"], (180, 180, 180)))
    for w in town["ways"]:
        if w["kind"] == "rail":
            d.line(pairs(w["points"]), fill=(60, 60, 60), width=3)
            continue
        col = (210, 195, 165) if w["kind"] in ("pedestrian", "footway", "living_street") else (55, 55, 58)
        d.line(pairs(w["points"]), fill=col, width=max(1, int(w["width"] * k)), joint="curve")
    for b in town["buildings"]:
        church = b["kind"] in ("church", "basilica", "chapel", "cathedral")
        d.polygon(pairs(b["points"]), fill=(226, 190, 128) if church else (238, 234, 224), outline=(120, 110, 95))

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 14)
        title = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    except OSError:
        font = title = ImageFont.load_default()

    for p in world["pois"]:
        if p.get("town") != town_id:
            continue
        x, y = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
        if p.get("lat"):
            x += (p["lon"] - tdef["lon"]) * 111320 * cos0
            y += (p["lat"] - tdef["lat"]) * 110574
        cx, cy = px(x, y)
        if p.get("landmark") == "negozio":
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(230, 60, 60))
            continue
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 205, 30), outline=(0, 0, 0), width=2)
        d.text((cx + 9, cy - 8), p["name"], fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))

    d.text((16, 14), f"{tdef['name']} — dati reali OpenStreetMap ({len(town['buildings'])} edifici, {len(town['ways'])} vie)",
           fill=(255, 255, 255), font=title, stroke_width=2, stroke_fill=(0, 0, 0))
    d.line([(16, W - 24), (16 + 100 * k, W - 24)], fill=(255, 255, 255), width=4)
    d.text((16, W - 46), "100 m", fill=(255, 255, 255), font=font)
    d.text((W - 330, W - 30), "© OpenStreetMap contributors (ODbL)", fill=(255, 255, 255), font=font)
    img.save(out)
    print("Salvata:", out)


if __name__ == "__main__":
    tid = sys.argv[1] if len(sys.argv) > 1 else "galatina"
    main(tid, sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "Docs", "Salento", f"{tid}_anteprima.png"))
