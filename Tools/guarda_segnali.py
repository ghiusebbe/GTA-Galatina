#!/usr/bin/env python3
"""
Guarda dall'alto la segnaletica di un pezzo di mondo: vernice a terra, cartelli coi loro disegni, targhe, posti auto.

    python3 Tools/guarda_segnali.py <paese> <x> <y> <lato in metri> <file.png> [pixel per metro]     # metri dal centro del paese
    python3 Tools/guarda_segnali.py strade <x> <z> <lato in metri> <file.png> [pixel per metro]      # coordinate di gioco

Serve Pillow. I cartelli stanno sul punto del palo, uno sull'altro come sul palo vero; il trattino rosso è il verso di chi arriva.
Verde: auto parcheggiata. Viola: targa sul muro.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rete_paesi import RES, Paesi  # noqa: E402

LEGGI = lambda f: json.load(open(os.path.join(RES, f), encoding="utf-8"))
COLORI = {"bianco": (245, 245, 245), "giallo": (240, 190, 30), "blu": (40, 110, 220), "nero": (20, 20, 20)}


def strade():
    """Le strade fra i paesi con gli stessi campi di un paese."""
    P, d = Paesi(), LEGGI("segnali_strade.json")
    larga = lambda r: 6 if r.get("tipo") == "rampa" else 9 if r.get("tipo") else P.larga[r["id"]]
    d["ways"] = [{"kind": "rail" if P.genere[r["id"]] == "ferrovia" else "secondary", "width": larga(r), "points": r["points"]} for r in P.strade]
    return {"buildings": [], **d}


def con_la_linea(paese):
    """Il paese più la ferrovia e le strade che ci arrivano da fuori: stanno in strade.json, non nel file del paese."""
    P, d = Paesi(), LEGGI(f"towns/{paese}.json")
    cx, cy = map(float, P.centro[paese])
    for r in P.strade:
        larga = 6 if r.get("tipo") == "rampa" else 9 if r.get("tipo") else P.larga[r["id"]]
        p = [v - (cy if i % 2 else cx) for i, v in enumerate(r["points"])]
        if min(math.hypot(*q) for q in zip(p[::2], p[1::2])) < 3000:
            d["ways"].insert(0, {"kind": "rail" if P.genere[r["id"]] == "ferrovia" else "secondary", "width": larga, "points": p, "fuori": 1})
    return d


def quadro(px, x, y, u, largo, lungo, dx=0.0):
    t = (u[1], -u[0])
    return [px(x + t[0] * (dx + largo / 2 * i) + u[0] * lungo / 2 * j, y + t[1] * (dx + largo / 2 * i) + u[1] * lungo / 2 * j) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]


def disegna(dove, x0, y0, lato, fuori, z=14.0, nomi=True):
    d, S = strade() if dove == "strade" else con_la_linea(dove), LEGGI("segnali.json")
    terra, segni = {t["k"]: t for t in S["terra"]}, {t["k"]: t for t in S["segni"]}
    at, sg = (Image.open(os.path.join(RES, "Textures", f + ".png")).convert("RGBA") for f in ("segnali_terra", "segnali"))
    N = int(lato * z)
    im = Image.new("RGB", (N, N), (200, 190, 170))
    dr = ImageDraw.Draw(im)
    px = lambda x, y: ((x - x0) * z + N / 2, N / 2 - (y - y0) * z)
    vis = lambda x, y: abs(x - x0) < lato / 2 + 5 and abs(y - y0) < lato / 2 + 5
    f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "caratteri", "Overpass.ttf"), 13)
    verso = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)))
    for sopra in (0, 1):
        for w in d["ways"]:
            if w["kind"] in ("footway", "track") or (w["kind"] == "rail" and not sopra):
                continue
            p = [px(*q) for q in zip(w["points"][::2], w["points"][1::2])]
            larga = (w["width"] + (0 if sopra else 3)) * z
            col = (120, 80, 60) if w["kind"] == "rail" else (95, 95, 98) if sopra else (170, 165, 155)
            dr.line(p, fill=col, width=max(1, int(larga)), joint="curve")
            for q in p:
                dr.ellipse((q[0] - larga / 2, q[1] - larga / 2, q[0] + larga / 2, q[1] + larga / 2), fill=col)
    for b in d["buildings"]:
        dr.polygon([px(*q) for q in zip(b["points"][::2], b["points"][1::2])], fill=(150, 120, 95), outline=(90, 70, 50))
    for t in d.get("terra", []):
        for i in range(0, len(t["p"]), 5):
            x, y, a, l, h = t["p"][i:i + 5]
            if not vis(x, y):
                continue
            if t["k"] in COLORI:
                dr.polygon(quadro(px, x, y, verso(a), l, h), fill=COLORI[t["k"]])
            else:
                c = terra[t["k"]]["c"]
                q = at.crop((c % 8 * 256, c // 8 * 256, c % 8 * 256 + 256, c // 8 * 256 + 256)).resize((max(1, int(l * z)), max(1, int(h * z)))).rotate(-a, expand=True)
                X, Y = px(x, y)
                im.paste(q, (int(X - q.width / 2), int(Y - q.height / 2)), q)
    for s in d["segnali"]:
        k = s["k"]
        for i in range(0, len(s["p"]), 5):
            x, y, a, l, h = s["p"][i:i + 5]
            if not vis(x, y):
                continue
            u, A = verso(a), abs(l)
            t = (u[1], -u[0])
            if k == "strisce":
                m = -l / 2 + 0.5
                while m <= l / 2 - 0.4:
                    dr.polygon(quadro(px, x, y, u, 0.5, 3, m), fill=COLORI["bianco"])
                    m += 1
                continue
            if k in ("stop", "precedenza") and l:
                dr.polygon(quadro(px, x, y, u, A - 0.6 if l < 0 else A / 2 - 0.3, 0.5, 0 if l < 0 else A / 4), fill=COLORI["bianco"] if k == "stop" else (255, 170, 170))
            q = px(x + t[0] * (A / 2 + 0.6) * (l != 0), y + t[1] * (A / 2 + 0.6) * (l != 0))
            if k in ("delineatore", "cono"):
                dr.ellipse((q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3), fill=(255, 255, 255) if k == "delineatore" else (240, 110, 20), outline=(0, 0, 0))
                continue
            su = (h - 2.0) * 26
            if k in segni:
                c = segni[k]["c"]
                g = sg.crop((c % 16 * 128, c // 16 * 128, c % 16 * 128 + 128, c // 16 * 128 + 128)).resize((26, 26))
                im.paste(g, (int(q[0] - 13 - u[0] * (4 + su)), int(q[1] - 13 + u[1] * (4 + su))), g)
            elif nomi:
                dr.text((q[0] - u[0] * su, q[1] + u[1] * su), k.split("|")[-1], font=f, fill=(0, 0, 0), anchor="mm", stroke_width=2, stroke_fill=(255, 255, 200))
            dr.line((*q, q[0] - u[0] * 10, q[1] + u[1] * 10), fill=(255, 0, 0), width=2)
    for t in d.get("targhe", []):
        for i in range(0, len(t["p"]), 4):
            if vis(*t["p"][i:i + 2]):
                q = px(*t["p"][i:i + 2])
                dr.ellipse((q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3), fill=(200, 0, 200))
                if nomi:
                    dr.text(q, (t["t"] or t["k"]).replace("|", " "), font=f, fill=(120, 0, 120), anchor="mm", stroke_width=2, stroke_fill=(255, 255, 255))
    for i in range(0, len(d.get("stalli", [])), 3):
        x, y, a = d["stalli"][i:i + 3]
        if vis(x, y):
            u = verso(a)
            q = px(x + u[0] * 1.8, y + u[1] * 1.8)
            dr.ellipse((q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4), fill=(0, 170, 0))
    im.save(fuori)


if __name__ == "__main__":
    a = sys.argv
    disegna(a[1], float(a[2]), float(a[3]), float(a[4]), a[5], float(a[6]) if len(a) > 6 else 14.0)
