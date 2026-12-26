#!/usr/bin/env python3
"""
Crea i locali inventati di un paese a partire da Tools/negozi_<paese>.json:
  1. disegna le insegne originali  -> Assets/Salento/Resources/Salento/Insegne/<id>.png
  2. li sistema al piano terra degli edifici, lungo la via indicata, con la vetrina rivolta alla strada
                                   -> Assets/Salento/Resources/Salento/negozi.json (luoghi aggiunti alla mappa)

Uso:
  python3 Tools/genera_negozi.py                       (tutti i paesi: Tools/negozi_*.json)
  python3 Tools/genera_negozi.py Tools/negozi_lecce.json [--osm lecce.osm]
  python3 Tools/genera_negozi.py --senza-insegne      (solo posizioni, senza pillow: dopo altezze_dbt.py)
  python3 Tools/genera_negozi.py --senza-insegne --fermi   (dopo riempi_isolati.py e altezze_ctr.py: i locali che stanno ancora
                                                       su una facciata col davanti libero restano dove sono, si spostano gli altri)

Le insegne di Galatina sono immagini PNG disegnate qui ("insegne_png": true nel file del paese), oppure
fatte a mano con l'IA in Tools/grafiche_ia/insegne/<id>.png (vedi prepara_grafica.py), che vincono sul disegno;
per gli altri paesi l'insegna è composta dal gioco (pannello colorato, testi e icona da _icone.png),
così 2.600 locali non pesano più di 300 MB di immagini. Fanno eccezione i pochi in vista disegnati dai Tools/insegne_vere*.py.

Un'attività vera appena fuori dal bordo del paese (dove non ci sono case) prende "entro": metri entro cui cercarle una facciata.

Con --osm (o se esiste Tools/osm_cache/<paese>.osm) lo script:
  - evita di mettere un locale inventato a meno di 35 m da un'attività VERA dello stesso tipo;
  - controlla che nessun nome inventato coincida con il nome di un'attività reale.
Richiede pillow (pip install pillow). I paesi devono essere già importati con osm_to_salento.py.
"""
import glob
import json
import math
import os
import random
import shutil
import sys
import xml.etree.ElementTree as ET

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # con --senza-insegne basta riposizionare i locali (es. dopo altezze_dbt.py)
    Image = ImageDraw = ImageFont = None

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")
BOTTEGA = 3.9            # altezza minima di una casa con la vetrina: l'insegna arriva a 3,7 m (la stessa di altezze_ctr.py)
SENZA_BOTTEGHE = {"shed", "hut", "greenhouse", "garage", "school", "kindergarten", "tower", "bell_tower", "castle", "ruins", "pajaru", "trullo",
                  "train_station", "grandstand", "toilets", "government", "farm_auxiliary", "service", "hangar"}


# ------------------------------------------------------------------ insegne

def font(names, size):
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def draw_icon(d, kind, cx, cy, fg, bg):
    s = 1.0
    if kind == "tazza":
        d.rounded_rectangle([cx - 70, cy - 30, cx + 40, cy + 60], radius=22, fill=fg)
        d.arc([cx + 15, cy - 10, cx + 75, cy + 45], -90, 90, fill=fg, width=12)
        d.ellipse([cx - 95, cy + 55, cx + 70, cy + 80], fill=fg)
        for i, x in enumerate((cx - 40, cx - 10, cx + 20)):
            d.arc([x - 10, cy - 95, x + 10, cy - 40], 270 if i % 2 == 0 else 90, 90 if i % 2 == 0 else 270, fill=fg, width=5)
    elif kind == "piatto":
        d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], outline=fg, width=10)
        d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], outline=fg, width=4)
        d.rectangle([cx - 105, cy - 70, cx - 95, cy + 75], fill=fg)
        for k in (-112, -100, -88):
            d.rectangle([cx + k - 2 + 0, cy - 75, cx + k + 2, cy - 40], fill=fg)
        d.polygon([(cx + 92, cy - 75), (cx + 110, cy - 75), (cx + 104, cy + 75), (cx + 96, cy + 75)], fill=fg)
    elif kind == "pozzo":
        d.rectangle([cx - 65, cy + 5, cx + 65, cy + 70], fill=fg)
        d.rectangle([cx - 60, cy - 80, cx - 48, cy + 5], fill=fg)
        d.rectangle([cx + 48, cy - 80, cx + 60, cy + 5], fill=fg)
        d.polygon([(cx - 80, cy - 75), (cx, cy - 115), (cx + 80, cy - 75)], fill=fg)
        d.line([cx, cy - 75, cx, cy - 20], fill=fg, width=4)
        d.rectangle([cx - 14, cy - 25, cx + 14, cy], fill=fg)
    elif kind == "campana":
        d.pieslice([cx - 70, cy - 90, cx + 70, cy + 50], 180, 360, fill=fg)
        d.polygon([(cx - 70, cy - 20), (cx + 70, cy - 20), (cx + 85, cy + 50), (cx - 85, cy + 50)], fill=fg)
        d.ellipse([cx - 18, cy + 45, cx + 18, cy + 80], fill=fg)
        d.rectangle([cx - 10, cy - 115, cx + 10, cy - 85], fill=fg)
    elif kind == "dolce":
        d.polygon([(cx - 85, cy + 60), (cx + 85, cy + 60), (cx + 65, cy - 10), (cx - 65, cy - 10)], fill=fg)
        d.rectangle([cx - 65, cy - 35, cx + 65, cy - 10], fill=fg)
        for x in range(-55, 60, 22):
            d.ellipse([cx + x - 11, cy - 58, cx + x + 11, cy - 34], fill=fg)
        d.ellipse([cx - 14, cy - 92, cx + 14, cy - 64], fill=fg)
    elif kind == "pane":
        d.ellipse([cx - 95, cy - 50, cx + 95, cy + 60], fill=fg)
        for x in (-45, 0, 45):
            d.line([cx + x - 18, cy - 25, cx + x + 18, cy + 25], fill=bg, width=8)
    elif kind == "formaggio":
        d.polygon([(cx - 90, cy + 55), (cx + 90, cy + 55), (cx + 90, cy - 10), (cx - 30, cy - 70), (cx - 90, cy - 10)], fill=fg)
        for (x, y, r) in ((-40, 15, 14), (20, 25, 10), (55, -5, 12), (-5, -20, 8)):
            d.ellipse([cx + x - r, cy + y - r, cx + x + r, cy + y + r], fill=bg)
    elif kind == "bottiglia":
        d.rounded_rectangle([cx - 40, cy - 30, cx + 40, cy + 95], radius=18, fill=fg)
        d.polygon([(cx - 40, cy - 25), (cx - 14, cy - 75), (cx + 14, cy - 75), (cx + 40, cy - 25)], fill=fg)
        d.rectangle([cx - 14, cy - 115, cx + 14, cy - 70], fill=fg)
        d.rectangle([cx - 28, cy + 10, cx + 28, cy + 55], fill=bg)
    elif kind == "cono":
        d.polygon([(cx - 55, cy - 5), (cx + 55, cy - 5), (cx, cy + 105)], fill=fg)
        d.ellipse([cx - 60, cy - 75, cx + 60, cy + 15], fill=fg)
        d.ellipse([cx - 40, cy - 115, cx + 40, cy - 45], fill=fg)
        for x in (-30, 0, 30):
            d.line([cx + x - 20, cy + 5, cx + x + 20, cy + 45], fill=bg, width=4)
    elif kind == "T":
        d.rounded_rectangle([cx - 85, cy - 85, cx + 85, cy + 85], radius=16, outline=fg, width=10)
        d.rectangle([cx - 60, cy - 60, cx + 60, cy - 30], fill=fg)
        d.rectangle([cx - 15, cy - 30, cx + 15, cy + 65], fill=fg)
    elif kind == "giornale":
        d.rectangle([cx - 80, cy - 90, cx + 70, cy + 80], outline=fg, width=8)
        d.rectangle([cx - 60, cy - 70, cx + 50, cy - 40], fill=fg)
        for y in range(-25, 70, 18):
            d.line([cx - 60, cy + y, cx + 50, cy + y], fill=fg, width=6)
    elif kind == "frutta":
        d.ellipse([cx - 85, cy - 45, cx + 15, cy + 60], fill=fg)
        d.ellipse([cx - 15, cy - 30, cx + 85, cy + 75], fill=fg)
        d.line([cx - 30, cy - 45, cx - 20, cy - 85], fill=fg, width=7)
        d.ellipse([cx - 20, cy - 105, cx + 40, cy - 70], fill=fg)
    elif kind == "fiamma":
        d.polygon([(cx, cy - 110), (cx + 60, cy - 10), (cx + 50, cy + 60), (cx, cy + 85), (cx - 50, cy + 60), (cx - 60, cy - 10)], fill=fg)
        d.polygon([(cx, cy - 30), (cx + 28, cy + 25), (cx, cy + 65), (cx - 28, cy + 25)], fill=bg)
    elif kind == "forbici":
        d.ellipse([cx - 85, cy + 20, cx - 25, cy + 80], outline=fg, width=10)
        d.ellipse([cx + 25, cy + 20, cx + 85, cy + 80], outline=fg, width=10)
        d.line([cx - 40, cy + 30, cx + 45, cy - 105], fill=fg, width=14)
        d.line([cx + 40, cy + 30, cx - 45, cy - 105], fill=fg, width=14)
    elif kind == "libro":
        d.polygon([(cx - 95, cy - 70), (cx - 5, cy - 50), (cx - 5, cy + 80), (cx - 95, cy + 60)], fill=fg)
        d.polygon([(cx + 95, cy - 70), (cx + 5, cy - 50), (cx + 5, cy + 80), (cx + 95, cy + 60)], fill=fg)
        for y in (-25, 0, 25):
            d.line([cx - 80, cy + y - 10, cx - 20, cy + y + 2], fill=bg, width=4)
            d.line([cx + 80, cy + y - 10, cx + 20, cy + y + 2], fill=bg, width=4)
    elif kind == "rocchetto":
        d.rectangle([cx - 70, cy - 85, cx + 70, cy - 65], fill=fg)
        d.rectangle([cx - 70, cy + 65, cx + 70, cy + 85], fill=fg)
        d.rectangle([cx - 45, cy - 65, cx + 45, cy + 65], fill=fg)
        for y in range(-55, 60, 14):
            d.line([cx - 45, cy + y, cx + 45, cy + y + 6], fill=bg, width=3)
        d.line([cx + 45, cy + 40, cx + 100, cy + 95], fill=fg, width=4)
    elif kind == "anello":
        d.ellipse([cx - 60, cy - 30, cx + 60, cy + 90], outline=fg, width=14)
        d.polygon([(cx - 30, cy - 45), (cx + 30, cy - 45), (cx + 45, cy - 75), (cx, cy - 105), (cx - 45, cy - 75)], fill=fg)
    elif kind == "maglia":
        d.polygon([(cx - 40, cy - 85), (cx - 95, cy - 50), (cx - 70, cy - 10), (cx - 50, cy - 25), (cx - 50, cy + 85),
                   (cx + 50, cy + 85), (cx + 50, cy - 25), (cx + 70, cy - 10), (cx + 95, cy - 50), (cx + 40, cy - 85),
                   (cx, cy - 60)], fill=fg)
    elif kind == "regalo":
        d.rectangle([cx - 75, cy - 30, cx + 75, cy + 85], fill=fg)
        d.rectangle([cx - 85, cy - 55, cx + 85, cy - 25], fill=fg)
        d.rectangle([cx - 8, cy - 55, cx + 8, cy + 85], fill=bg)
        d.ellipse([cx - 50, cy - 100, cx - 2, cy - 55], outline=fg, width=10)
        d.ellipse([cx + 2, cy - 100, cx + 50, cy - 55], outline=fg, width=10)
    elif kind == "matita":
        d.polygon([(cx - 80, cy + 70), (cx + 50, cy - 60), (cx + 80, cy - 30), (cx - 50, cy + 100)], fill=fg)
        d.polygon([(cx - 80, cy + 70), (cx - 50, cy + 100), (cx - 100, cy + 115)], fill=fg)
        d.line([cx + 35, cy - 45, cx + 65, cy - 15], fill=bg, width=6)
    elif kind == "borsa":
        d.rounded_rectangle([cx - 85, cy - 30, cx + 85, cy + 85], radius=18, fill=fg)
        d.arc([cx - 50, cy - 95, cx + 50, cy + 5], 180, 360, fill=fg, width=12)
        d.rectangle([cx - 15, cy - 5, cx + 15, cy + 20], fill=bg)
    elif kind == "pizza":
        d.polygon([(cx - 85, cy - 75), (cx + 85, cy - 75), (cx, cy + 105)], fill=fg)
        d.rounded_rectangle([cx - 95, cy - 100, cx + 95, cy - 65], radius=16, fill=fg)
        d.line([cx - 95, cy - 66, cx + 95, cy - 66], fill=bg, width=4)
        for (x, y) in ((-35, -40), (25, -35), (-5, 10), (10, 55), (-40, -5) if False else (35, -5)):
            d.ellipse([cx + x - 12, cy + y - 12, cx + x + 12, cy + y + 12], fill=bg)
    elif kind == "telefono":
        d.rounded_rectangle([cx - 50, cy - 100, cx + 50, cy + 100], radius=18, fill=fg)
        d.rectangle([cx - 38, cy - 80, cx + 38, cy + 65], fill=bg)
        d.ellipse([cx - 9, cy + 74, cx + 9, cy + 92], fill=bg)
    elif kind == "boccale":
        d.rectangle([cx - 60, cy - 60, cx + 40, cy + 90], fill=fg)
        d.arc([cx + 10, cy - 30, cx + 90, cy + 50], -90, 90, fill=fg, width=16)
        for x in (-60, -25, 10):
            d.ellipse([cx + x - 5, cy - 95, cx + x + 45, cy - 45], fill=fg)
    elif kind == "casa":
        d.polygon([(cx - 95, cy - 5), (cx, cy - 95), (cx + 95, cy - 5)], fill=fg)
        d.rectangle([cx - 70, cy - 10, cx + 70, cy + 85], fill=fg)
        d.rectangle([cx - 18, cy + 30, cx + 18, cy + 85], fill=bg)
    elif kind == "occhiali":
        d.ellipse([cx - 100, cy - 35, cx - 15, cy + 45], outline=fg, width=12)
        d.ellipse([cx + 15, cy - 35, cx + 100, cy + 45], outline=fg, width=12)
        d.arc([cx - 22, cy - 25, cx + 22, cy + 15], 200, 340, fill=fg, width=10)
    elif kind == "zampa":
        d.ellipse([cx - 50, cy - 5, cx + 50, cy + 80], fill=fg)
        for (x, y) in ((-70, -30), (-28, -70), (28, -70), (70, -30)):
            d.ellipse([cx + x - 22, cy + y - 28, cx + x + 22, cy + y + 28], fill=fg)
    elif kind == "carrello":
        d.line([cx - 105, cy - 80, cx - 75, cy - 80, cx - 45, cy + 40, cx + 80, cy + 40], fill=fg, width=12)
        d.polygon([(cx - 70, cy - 50), (cx + 95, cy - 50), (cx + 80, cy + 20), (cx - 52, cy + 20)], fill=fg)
        d.ellipse([cx - 50, cy + 55, cx - 20, cy + 85], fill=fg)
        d.ellipse([cx + 50, cy + 55, cx + 80, cy + 85], fill=fg)
    elif kind == "goccia":
        d.polygon([(cx, cy - 105), (cx + 62, cy + 10), (cx - 62, cy + 10)], fill=fg)
        d.ellipse([cx - 65, cy - 25, cx + 65, cy + 90], fill=fg)
    elif kind == "auto":
        d.polygon([(cx - 105, cy + 30), (cx - 95, cy - 5), (cx - 55, cy - 15), (cx - 30, cy - 55), (cx + 45, cy - 55),
                   (cx + 75, cy - 15), (cx + 105, cy - 5), (cx + 105, cy + 30)], fill=fg)
        d.polygon([(cx - 20, cy - 45), (cx + 5, cy - 45), (cx + 5, cy - 18), (cx - 40, cy - 18)], fill=bg)
        d.polygon([(cx + 15, cy - 45), (cx + 40, cy - 45), (cx + 62, cy - 18), (cx + 15, cy - 18)], fill=bg)
        for x in (-60, 60):
            d.ellipse([cx + x - 26, cy + 8, cx + x + 26, cy + 60], fill=fg, outline=bg, width=8)
    elif kind == "treno":
        d.rounded_rectangle([cx - 80, cy - 90, cx + 80, cy + 55], radius=24, fill=fg)
        d.rectangle([cx - 58, cy - 70, cx + 58, cy - 15], fill=bg)
        d.ellipse([cx - 55, cy + 10, cx - 30, cy + 35], fill=bg)
        d.ellipse([cx + 30, cy + 10, cx + 55, cy + 35], fill=bg)
        d.line([cx - 60, cy + 55, cx - 90, cy + 100], fill=fg, width=10)
        d.line([cx + 60, cy + 55, cx + 90, cy + 100], fill=fg, width=10)
    else:
        d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=fg)


def draw_sign(n, path):
    W, H = 1024, 320
    bg, fg = hex2rgb(n["sfondo"]), hex2rgb(n["testo"])
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, W - 6, H - 6], radius=34, fill=bg, outline=fg, width=10)
    d.rounded_rectangle([24, 24, W - 24, H - 24], radius=24, outline=fg, width=3)
    draw_icon(d, n["icona"], 165, 165, fg, bg)
    serif_i = ["DejaVuSerif-Italic.ttf", "DejaVuSerif.ttf"]
    bold = ["DejaVuSerif-Bold.ttf", "DejaVuSans-Bold.ttf"]
    d.text((305, 42), n["nome"], font=font(serif_i, 56), fill=fg)
    title = n["titolo"]
    size = 96
    while size > 40 and d.textlength(title, font=font(bold, size)) > W - 340:
        size -= 4
    d.text((302, 108 + (96 - size) // 2), title, font=font(bold, size), fill=fg)
    d.text((306, 236), n["motto"], font=font(["DejaVuSans.ttf"], 32), fill=fg)
    im.save(path)


# ------------------------------------------------------------------ posizionamento

def real_shops(osm_path, lat0, lon0, cos0):
    """Attività vere (tipo, posizione locale in metri, nome) dal file OSM."""
    root = ET.parse(osm_path).getroot()
    nodes = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in root.iter("node")}
    out = []
    for el in list(root.iter("node")) + list(root.iter("way")):
        tags = {t.get("k"): t.get("v") for t in el.iter("tag")}
        kind = tags.get("shop") or tags.get("amenity") or tags.get("craft")
        if not kind or not tags.get("name") and kind not in ("bar", "cafe", "restaurant"):
            continue
        if el.tag == "node":
            lat, lon = float(el.get("lat")), float(el.get("lon"))
        else:
            pts = [nodes[nd.get("ref")] for nd in el.iter("nd") if nd.get("ref") in nodes]
            if not pts:
                continue
            lat, lon = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        out.append((kind, (lon - lon0) * 111320 * cos0, (lat - lat0) * 110574, tags.get("name", "")))
    return out


ICONS = ["tazza", "piatto", "pozzo", "campana", "dolce", "pane", "formaggio", "bottiglia", "cono", "T", "giornale",
         "frutta", "fiamma", "forbici", "libro", "rocchetto", "anello", "maglia", "regalo", "matita", "borsa", "pizza",
         "telefono", "boccale", "casa", "occhiali", "zampa", "carrello", "goccia", "auto", "treno"]


def draw_icon_atlas(path):
    """Tutte le icone, bianche su trasparente, in una griglia 8x4 da 128 px: il gioco le colora."""
    cell = 128
    atlas = Image.new("RGBA", (8 * cell, 4 * cell), (0, 0, 0, 0))
    for i, name in enumerate(ICONS):
        big = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        draw_icon(ImageDraw.Draw(big), name, 128, 128, (255, 255, 255, 255), (0, 0, 0, 0))
        atlas.paste(big.resize((cell, cell), Image.LANCZOS), ((i % 8) * cell, (i // 8) * cell))
    atlas.save(path)


GRAFICHE_IA = os.path.join(HERE, "grafiche_ia", "insegne")


def insegna(n, path):
    """Insegna PNG: quella fatta a mano con l'IA (Tools/grafiche_ia/insegne/<id>.png) vince su quella disegnata qui."""
    a_mano = os.path.join(GRAFICHE_IA, n["id"] + ".png")
    if os.path.exists(a_mano):
        shutil.copyfile(a_mano, path)
    else:
        draw_sign(n, path)
    # insegna a bandiera (solo il pannello: la staffa la fa il gioco): se c'è, il gioco usa questa al posto dell'altra
    bandiera = os.path.join(GRAFICHE_IA, n["id"] + "_bandiera.png")
    if os.path.exists(bandiera):
        shutil.copyfile(bandiera, path[:-4] + "_bandiera.png")


def sign_fields(n):
    """Insegna composta dal gioco (niente PNG): testi, colori e icona."""
    return {"signNome": n["nome"], "signTitolo": n["titolo"], "signMotto": n.get("motto", ""),
            "signTesto": n["testo"], "icon": ICONS.index(n["icona"]) if n["icona"] in ICONS else 0}


def dentro(px, py, g):
    """Il punto è dentro il giro g (chiuso: l'ultimo punto è uguale al primo)?"""
    si = False
    for (ax, ay), (bx, by) in zip(g, g[1:]):
        if (ay > py) != (by > py) and px < (bx - ax) * (py - ay) / (by - ay) + ax:
            si = not si
    return si


def ancora_buono(x, y, heading, case):
    """La vetrina già messa sta ancora sul muro esterno di una casa, rivolta in fuori, e davanti non c'è un'altra casa?"""
    nx, ny = -math.sin(math.radians(heading)), -math.cos(math.radians(heading))
    vicine = [c for c in case if c[0] - 4 < x < c[1] + 4 and c[2] - 4 < y < c[3] + 4]

    for avanti in (0.6, 1.5, 2.5):
        for lato in (-1.2, 0, 1.2):
            if any(dentro(x + nx * avanti - ny * lato, y + ny * avanti + nx * lato, c[4]) for c in vicine):
                return False
    for c in vicine:
        for i, ((ax, ay), (bx, by)) in enumerate(zip(c[4], c[4][1:])):
            L = math.hypot(bx - ax, by - ay)
            if L < 3 or i in c[5]:
                continue
            ux, uy = (bx - ax) / L, (by - ay) / L
            if 1.2 < (x - ax) * ux + (y - ay) * uy < L - 1.2 and abs((x - ax) * uy - (y - ay) * ux) < 0.35 and abs(uy * nx - ux * ny) > 0.97:
                return True
    return False


def process(spec_path, osm_path, out_all):
    spec = json.load(open(spec_path, encoding="utf-8"))
    png = spec.get("insegne_png", False)
    disegna = "--senza-insegne" not in sys.argv
    if osm_path is None:
        cached = os.path.join(HERE, "osm_cache", spec["town"] + ".osm")
        osm_path = cached if os.path.exists(cached) else None
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    town = next(t for t in world["towns"] if t["id"] == spec["town"])
    tdata = json.load(open(os.path.join(RES, "towns", spec["town"] + ".json"), encoding="utf-8"))
    lat0, lon0 = town["lat"], town["lon"]
    cos0 = math.cos(math.radians(world["origin"]["lat"]))

    def to_local(lat, lon):
        return (lon - lon0) * 111320 * cos0, (lat - lat0) * 110574

    # luoghi già esistenti (per non sovrapporsi)
    taken = []
    for p in world["pois"]:
        if p.get("town") == spec["town"]:
            x, y = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
            if p.get("lat"):
                lx, ly = to_local(p["lat"], p["lon"])
                x, y = x + lx, y + ly
            taken.append((x, y))

    reals = real_shops(osm_path, lat0, lon0, cos0) if osm_path else []
    real_names = {r[3].strip().lower() for r in reals if r[3]}

    # edifici che il gioco toglie per far posto ai luoghi della storia (clearRadius): niente vetrine lì
    cleared = []
    for p in world["pois"]:
        if p.get("town") == spec["town"] and p.get("clearRadius", 0) > 0:
            x, y = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
            if p.get("lat"):
                lx, ly = to_local(p["lat"], p["lon"])
                x, y = x + lx, y + ly
            cleared.append((x, y, p["clearRadius"] + 1))

    # dove il gioco non mette la vetrina (SalentoWorld.NegozioSuMonumento): dentro la clearArea di un luogo o a meno di 8 m da un modello
    modelli, aree = [], []
    for p in world["pois"]:
        if p.get("town") != spec["town"]:
            continue
        x, y = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
        if p.get("lat"):
            lx, ly = to_local(p["lat"], p["lon"])
            x, y = x + lx, y + ly
        if os.path.exists(os.path.join(RES, "Landmarks", (p.get("modello") or p["id"]) + ".prefab")):
            modelli.append((x, y))
        if p.get("clearArea"):
            aree.append([(x + float(a), y + float(b)) for a, b in (q.split(",") for q in p["clearArea"].split(";"))])

    def su_monumento(x, y):
        return any(math.hypot(x - a, y - b) < 8.5 for a, b in modelli) or any(dentro(x, y, a + a[:1]) for a in aree)

    # lati degli edifici (OSM e generati): candidati per le vetrine
    edges = []
    for b in tdata["buildings"]:
        if b["kind"] in ("church", "basilica", "chapel", "cathedral"):
            continue
        p = b["points"]
        pts = [(p[i], p[i + 1]) for i in range(0, len(p) - 1, 2)]
        cx = sum(x for x, _ in pts) / len(pts)
        cy = sum(y for _, y in pts) / len(pts)
        # isolati veri del DBT (altezze_dbt.py): lati lunghi decine di metri e centro spesso dentro l'area
        # libera di un luogo, quindi si divide il lato in tratti di ~6 m e l'area libera si controlla per tratto
        isolato = b["kind"] == "dbt"
        # casa troppo bassa per l'insegna, o che non è un posto da bottega: solo se lì attorno non c'è altro
        inadatta = b.get("height", 9) < BOTTEGA or b["kind"] in SENZA_BOTTEGHE
        if not isolato and any(math.hypot(cx - x, cy - y) < r for x, y, r in cleared):
            continue
        # verso della sagoma: la normale esterna non si può ricavare dal centro in un isolato concavo
        orario = sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1)) < 0
        for lato, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
            L = math.hypot(bx - ax, by - ay)
            if L < 5 or lato in b.get("comuni", ()):          # "comuni": muri fra due case (altezze_ctr.py)
                continue
            nx, ny = (by - ay) / L, -(bx - ax) / L   # esterna per una sagoma antioraria
            if isolato and orario:
                nx, ny = -nx, -ny
            pezzi = max(1, int(L // 6)) if isolato else 1
            for k in range(pezzi):
                t = (k + 0.5) / pezzi
                mx, my = ax + (bx - ax) * t, ay + (by - ay) * t
                if isolato:
                    if any(math.hypot(mx - x, my - y) < r for x, y, r in cleared):
                        continue
                elif (mx - cx) * nx + (my - cy) * ny < 0:  # normale verso l'esterno
                    nx, ny = -nx, -ny
                edges.append((mx, my, nx, ny, L / pezzi, inadatta))

    rng = random.Random(7)
    out = []
    sign_dir = os.path.join(RES, "Insegne")
    os.makedirs(sign_dir, exist_ok=True)

    # vie (per capire quali facciate guardano una strada)
    street_lines = []
    for w in tdata["ways"]:
        if w["kind"] == "rail":
            continue
        p = w["points"]
        street_lines.append(([(p[i], p[i + 1]) for i in range(0, len(p) - 1, 2)], w["width"] / 2))

    def near_street(x, y, extra):
        for pts, half in street_lines:
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                vx, vy = bx - ax, by - ay
                L2 = vx * vx + vy * vy or 1e-9
                t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / L2))
                if math.hypot(ax + vx * t - x, ay + vy * t - y) < half + extra:
                    return True
        return False

    muri = [m["points"] for m in tdata.get("muri", ()) if m.get("height", 0) > 0.6]

    def murata(x, y, nx, ny):
        """C'è un muro di cinta nei 3 metri davanti alla facciata?"""
        for p in muri:
            for i in range(0, len(p) - 3, 2):
                ax, ay, bx, by = p[i] - x, p[i + 1] - y, p[i + 2] - x, p[i + 3] - y
                da, db = ax * nx + ay * ny, bx * nx + by * ny            # quanto davanti
                la, lb = -ax * ny + ay * nx, -bx * ny + by * nx          # quanto di lato
                if (la > 0) != (lb > 0) and 0.3 < da + (db - da) * la / (la - lb) < 3:
                    return True
        return False

    def place_at(lx, ly, entro=25, soloBuone=False, sgombra=False):
        """Facciata più vicina al punto reale che guarda una strada (entro 25 m, o i metri scritti in "entro").
        soloBuone: niente ripieghi; sgombra: niente facciate che entrano nella carreggiata."""
        cands = sorted((math.hypot(mx - lx, my - ly), mx, my, nx, ny, no or su_monumento(mx, my) or murata(mx, my, nx, ny)) for (mx, my, nx, ny, L, no) in edges
                       if math.hypot(mx - lx, my - ly) < entro)
        # prima una facciata su strada col davanti libero, poi una col davanti libero, poi le case poco adatte, poi una su strada, poi quel che c'è
        scelte = ((True, True, True), (False, True, True), (True, True, False), (False, True, False), (True, False, False), (False, False, False))
        for strada, libera, adatta in scelte[:2] if soloBuone else scelte:
            for dist, mx, my, nx, ny, no in cands:
                if adatta and no:
                    continue
                if any(math.hypot(mx - x, my - y) < 4.5 for x, y in taken):
                    continue
                if strada and not near_street(mx + nx * 3.5, my + ny * 3.5, 3.0):
                    continue
                if sgombra and near_street(mx, my, -0.4):
                    continue
                if soloBuone and not strada and not any(near_street(mx + nx * m, my + ny * m, 1.0) for m in (6, 10, 14, 18, 22, 26)):
                    continue                                              # lontana dalla via, ma almeno rivolta verso una via
                if entro > 25 and not soloBuone and strada and near_street(mx, my, 1.5):   # si può scegliere: niente vetrine a filo della carreggiata
                    continue
                if libera and case and not ancora_buono(mx, my, math.degrees(math.atan2(-nx, -ny)), case):
                    continue
                return (mx + nx * 0.05, my + ny * 0.05, nx, ny)
        return None

    # --fermi: chi sta ancora bene al suo posto non si muove (e occupa il posto prima degli altri)
    fermi, case = {}, []
    if "--fermi" in sys.argv:
        for b in tdata["buildings"]:
            g = [(b["points"][i], b["points"][i + 1]) for i in range(0, len(b["points"]) - 1, 2)]
            case.append((min(q[0] for q in g), max(q[0] for q in g), min(q[1] for q in g), max(q[1] for q in g), g, b.get("comuni", ())))
        for poi in json.load(open(os.path.join(RES, "negozi.json"), encoding="utf-8"))["pois"]:
            if poi["town"] == spec["town"] and ancora_buono(*to_local(poi["lat"], poi["lon"]), poi["heading"], case):
                fermi[poi["id"]] = poi
                taken.append(to_local(poi["lat"], poi["lon"]))

    for n in spec["negozi"]:
        full_name = f"{n['nome']} {n['titolo'].title()}".replace("'È", "'è")      # C'è, com'è: title() farebbe C'È
        if n["id"] in fermi:
            out.append(fermi[n["id"]])
            continue
        if "lat" in n:
            # locale "ispirato a" un'attività vera: stessa posizione, nome storpiato
            qui, nuovo = to_local(n["lat"], n["lon"]), n.get("fonte") == "overture"     # di quelli di Overture si perde qualcuno, ma nessuno sta male
            best = (place_at(*qui, 25, True, True) or place_at(*qui, 40, True, True) or place_at(*qui, 40, True)) if nuovo else place_at(*qui, n.get("entro", 25))
            if not best:
                print(f"ATTENZIONE: nessuna facciata vicino a '{full_name}'")
                continue
            x, y, nx, ny = best
            taken.append((x, y))
            heading = (math.degrees(math.atan2(-nx, -ny)) + 360) % 360
            poi = {
                "id": n["id"], "name": full_name, "town": spec["town"],
                "lat": round(lat0 + y / 110574, 7), "lon": round(lon0 + x / (111320 * cos0), 7),
                "landmark": "negozio", "clearRadius": 0, "heading": round(heading, 1), "color": n["sfondo"],
            }
            if png:
                if disegna:
                    insegna(n, os.path.join(sign_dir, n["id"] + ".png"))
            else:
                poi.update(sign_fields(n))
            out.append(poi)
            continue
        if full_name.lower() in real_names or n["titolo"].lower() in real_names:
            print(f"ATTENZIONE: '{full_name}' coincide con un'attività reale: cambia nome!")

        # punti lungo la via indicata
        cands = []
        for w in tdata["ways"]:
            if w.get("name") != n["via"]:
                continue
            p = w["points"]
            pts = [(p[i], p[i + 1]) for i in range(0, len(p) - 1, 2)]
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                L = math.hypot(bx - ax, by - ay)
                for k in range(max(1, int(L // 4))):
                    t = (k + 0.5) / max(1, int(L // 4))
                    cands.append((ax + (bx - ax) * t, ay + (by - ay) * t, w["width"] / 2))
        rng.shuffle(cands)

        best = None
        for (sx, sy, half) in cands:
            for (mx, my, nx, ny, L, _) in edges:
                dist = math.hypot(mx - sx, my - sy)
                if dist > half + 7:
                    continue
                if (sx - mx) * nx + (sy - my) * ny < 0.5:  # la vetrina deve guardare la strada
                    continue
                if any(math.hypot(mx - x, my - y) < 18 for x, y in taken):
                    continue
                if any(r[0] == n["kind"] and math.hypot(mx - r[1], my - r[2]) < 35 for r in reals):
                    continue
                best = (mx + nx * 0.05, my + ny * 0.05, nx, ny)
                break
            if best:
                break
        if not best:
            print(f"ATTENZIONE: nessun posto libero per '{full_name}' in {n['via']}")
            continue

        x, y, nx, ny = best
        taken.append((x, y))
        heading = (math.degrees(math.atan2(-nx, -ny)) + 360) % 360
        poi = {
            "id": n["id"], "name": full_name, "town": spec["town"],
            "lat": round(lat0 + y / 110574, 7), "lon": round(lon0 + x / (111320 * cos0), 7),
            "landmark": "negozio", "clearRadius": 0, "heading": round(heading, 1), "color": n["sfondo"],
        }
        if png:
            if disegna:
                insegna(n, os.path.join(sign_dir, n["id"] + ".png"))
        else:
            poi.update(sign_fields(n))
        out.append(poi)

    print(f"{spec['town']:13s} {len(out):4d} locali su {len(spec['negozi'])}" + (f", {len(out) - len(fermi)} spostati" if "--fermi" in sys.argv else ""))
    out_all += out


def main():
    osm_path = sys.argv[sys.argv.index("--osm") + 1] if "--osm" in sys.argv else None
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]   # anche da blender -b --python
    args = [a for a in argv if not a.startswith("--") and a != osm_path]
    specs = args or sorted(glob.glob(os.path.join(HERE, "negozi_*.json")))
    out = []
    for spec_path in specs:
        process(spec_path, osm_path, out)
    os.makedirs(os.path.join(RES, "Insegne"), exist_ok=True)
    if "--senza-insegne" not in sys.argv:
        draw_icon_atlas(os.path.join(RES, "Insegne", "_icone.png"))
    path = os.path.join(RES, "negozi.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"note": "Generato da Tools/genera_negozi.py: non modificare a mano, modifica Tools/negozi_<paese>.json",
                   "pois": out}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"\n{len(out)} locali in tutto -> {path} ({os.path.getsize(path) // 1024} KB)")


if __name__ == "__main__":
    main()
