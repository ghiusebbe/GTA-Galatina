#!/usr/bin/env python3
"""
Confronta chiese e monumenti di un paese con la foto aerea vera (ortofoto della Regione Puglia, SIT).

Serve a vedere gli errori di OpenStreetMap che dai dati non si notano: un palazzo segnato come chiesa, un monumento
dall'altra parte della strada, una facciata girata. Le correzioni vanno in Tools/sorgenti/chiese.json
(Tools/correggi_chiese.py). Per ogni edificio un riquadro: in rosso la sagoma che usa il gioco, in
giallo le case attorno, in verde il lato dove il gioco mette la facciata della chiesa; per i luoghi un punto blu con la
freccia verso cui guarda la facciata. Nel titolo: altezza nei dati > altezza in gioco, uso nel DBT (05 = culto).

Con --modelli guarda i luoghi con un modello 3D: in blu il contorno vero del modello (parte sopra i 2,5 m, letta dall'FBX con
Blender), che deve combaciare col palazzo nella foto; in azzurro i nomi delle vie. Da fare per ogni modello nuovo, rifatto o
spostato: le prove in più (un altro anno, le ombre, una foto da terra) servono se il contorno non torna.

Uso:  python3 Tools/controlla_aerea.py <cartella di uscita> [paese ...] [--anno 2023]
      python3 Tools/controlla_aerea.py <cartella di uscita> --modelli [id ...] [--anno 2023]
Le foto scaricate restano in <cartella>/cache. Non vanno nel repository. Richiede pillow.
"""
import io
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento")
SERVIZIO = "http://webapps.sit.puglia.it/arcgis/rest/services/BaseMaps/Ortofoto{}/ImageServer/exportImage?"
CHIESE = ("church", "chapel", "basilica", "cathedral")
LATO, COLONNE = 480, 4


def dentro(p, pts):
    ok = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax:
            ok = not ok
    return ok


def distanza(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def lati(pts):
    """Lati della sagoma in senso antiorario; quelli quasi in fila (meno di 10 gradi) diventano uno solo."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    buoni = []
    for i, p in enumerate(pts):
        u, v = pts[i - 1], pts[(i + 1) % len(pts)]
        g = math.degrees(math.atan2(p[1] - u[1], p[0] - u[0]) - math.atan2(v[1] - p[1], v[0] - p[0])) % 360
        if min(g, 360 - g) >= 10:
            buoni.append(p)
    return list(zip(buoni, buoni[1:] + buoni[:1])) if len(buoni) > 2 else list(zip(pts, pts[1:] + pts[:1]))


def facciata(pts, altri, vie, piazze, verso=0):
    """Stesso criterio di OsmTownBuilder.LatoFacciata: un lato corto, in prima fila, vicino a una via o a una piazza.
    Con `verso` (gradi come heading, 360 = sud) decide quello: il lato più avanti che guarda da quella parte."""
    tutti = lati(pts)
    migliore, punti = None, 1e9
    misure = []
    for a, b in tutti:
        lung = math.dist(a, b)
        d = ((b[0] - a[0]) / lung, (b[1] - a[1]) / lung)
        n = (d[1], -d[0])
        fronte = [p[0] * n[0] + p[1] * n[1] for p in pts]
        fianco = [p[0] * d[0] + p[1] * d[1] for p in pts]
        misure.append((a, b, lung, n, max(fianco) - min(fianco), max(fronte) - min(fronte),
                       max(fronte) - (a[0] * n[0] + a[1] * n[1])))
    stretto = min(min(m[4], m[5]) for m in misure)
    for a, b, lung, n, largo, fondo, arretra in misure:
        if lung < (3.5 if verso else max(3.5, min(8, 0.45 * stretto))):
            continue
        if verso:
            g = math.radians(verso + 180)
            accordo = n[0] * math.sin(g) + n[1] * math.cos(g)
            if accordo < 0.8:
                continue
            voto = arretra - lung * 0.3 - accordo * 10
        else:
            m, D = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 16
            for k in range(1, 32):
                q = (m[0] + n[0] * k / 2, m[1] + n[1] * k / 2)
                if any(dentro(q, o) for o in altri):
                    D = 60
                    break
                if any(distanza(q, s, e) < w / 2 for s, e, w in vie):
                    D = k / 2
                    break
                if any(dentro(q, z) for z in piazze):
                    D = k / 2 + 5
                    break
            voto = D + arretra * 0.7 + (10 if largo > fondo * 1.25 else 0)
        if voto < punti:
            migliore, punti = (a, b), voto
    return migliore


def altezza(pts, h):
    """Come OsmTownBuilder.AltezzaChiesa: il DBT dà spesso la quota del campanile, o quella della strada."""
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
    tipica = min(18, 4 + 0.5 * math.sqrt(area))
    return h if max(5, 0.4 * tipica) <= h <= 1.4 * tipica or 0 < h < 5 and tipica < 6 else tipica


def foto(cartella, anno, lat, lon, mezzo, k):
    nome = os.path.join(cartella, "cache", f"{anno}_{lat:.6f}_{lon:.6f}_{mezzo:.0f}.jpg")
    if not os.path.exists(nome):
        # in Mercatore, con un riquadro quadrato: chiesta in gradi la foto torna schiacciata di un quarto in verticale
        x, y = lon * 111319.4908, math.degrees(math.log(math.tan(math.radians(45 + lat / 2)))) * 111319.4908
        r = mezzo / k * 111319.4908
        q = urllib.parse.urlencode({"bbox": f"{x - r:.2f},{y - r:.2f},{x + r:.2f},{y + r:.2f}", "bboxSR": 3857, "imageSR": 3857,
                                    "size": f"{LATO},{LATO}", "format": "jpg", "f": "image"})
        dati = urllib.request.urlopen(urllib.request.Request(SERVIZIO.format(anno) + q, headers={"User-Agent": "Mozilla/5.0"}),
                                      timeout=90).read()
        Image.open(io.BytesIO(dati)).verify()
        open(nome, "wb").write(dati)
    return Image.open(nome).convert("RGB").resize((LATO, LATO))


def paese(mondo, t, cartella, anno):
    d = json.load(open(os.path.join(RES, "towns", t["id"] + ".json"), encoding="utf-8"))
    cos0 = 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
    la0, lo0 = d["centerLat"], d["centerLon"]
    coppie = lambda v: list(zip(v[::2], v[1::2]))
    case = [(b, coppie(b["points"])) for b in d["buildings"]]
    case = [(b, p[:-1] if p[0] == p[-1] else p) for b, p in case]
    vie = [(a, b, w["width"]) for w in d["ways"] if w["kind"] not in ("rail", "track")
           for a, b in zip(coppie(w["points"]), coppie(w["points"])[1:])]
    piazze = [coppie(a["points"]) for a in d["areas"] if "pia" in (a.get("name") or "").lower() or a.get("kind") in ("plaza", "square", "pedestrian")]
    modelli = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(RES, "Landmarks")) if not f.endswith(".meta")}
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dbt_cache", t["id"] + ".json")
    dbt = json.load(open(cache, encoding="utf-8")) if os.path.exists(cache) else []
    soggetti = []
    luoghi = []
    for p in mondo["pois"]:
        if p.get("town") != t["id"]:
            continue
        o = p.get("offset") or {}
        q = ((p["lon"] - lo0) * cos0 + o.get("x", 0), (p["lat"] - la0) * 110574 + o.get("y", 0)) if p.get("lat") else \
            (o.get("x", 0), o.get("y", 0))
        luoghi.append((p, q))
        if p["id"] in modelli or p.get("modello"):
            soggetti.append((p["id"], q, next((s for _, s in case if dentro(q, s)), None), None, p.get("heading", 0)))
    for i, (b, s) in enumerate(case):
        if b["kind"] in CHIESE:
            c = (sum(x for x, _ in s) / len(s), sum(y for _, y in s) / len(s))
            if any(dentro(q, s) and p["id"] in modelli for p, q in luoghi):
                continue                                       # al suo posto c'è il modello: già nell'elenco
            vicini = [o for j, (_, o) in enumerate(case) if j != i and math.dist(o[0], c) < 80 and not dentro(c, o)]
            vv = [v for v in vie if distanza(c, v[0], v[1]) < 70]
            uso = next((f["uso"] for f in dbt if dentro((c[0] / cos0 + lo0, c[1] / 110574 + la0), [tuple(q[:2]) for q in f["rings"][0]])), "-")
            soggetti.append((f"#{i} {b['name'] or '(senza nome)'} {b['height']:.0f}>{altezza(s, b['height']):.0f}m uso {uso}", c, s,
                             facciata(s, vicini, vv, piazze, b.get("facciata", 0)), None))
    car = ImageFont.load_default(17)
    foglio = Image.new("RGB", (COLONNE * (LATO + 6), (len(soggetti) + COLONNE - 1) // COLONNE * (LATO + 6)))
    for n, (nome, c, s, fac, verso) in enumerate(soggetti):
        mezzo = max(26, max((max(abs(x - c[0]), abs(y - c[1])) for x, y in s), default=0) + 12) if s else 30
        im = foto(cartella, anno, la0 + c[1] / 110574, lo0 + c[0] / cos0, mezzo, cos0)
        px = lambda q: ((q[0] - c[0] + mezzo) / (2 * mezzo) * LATO, (mezzo - q[1] + c[1]) / (2 * mezzo) * LATO)
        dis = ImageDraw.Draw(im)
        for _, o in case:
            if o is not s and math.dist(o[0], c) < mezzo * 3:
                dis.line([px(q) for q in o + o[:1]], fill=(230, 200, 0), width=1)
        if s:
            dis.line([px(q) for q in s + s[:1]], fill=(255, 40, 40), width=2)
        if fac:
            dis.line([px(q) for q in fac], fill=(0, 255, 60), width=5)
        if verso is not None:
            a = math.radians(verso + 180)
            x, y = px(c)
            dis.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(0, 120, 255))
            dis.line((x, y, x + 60 * math.sin(a), y - 60 * math.cos(a)), fill=(0, 120, 255), width=4)
        dis.text((6, 4), nome, font=car, fill="white", stroke_width=3, stroke_fill="black")
        dis.text((6, LATO - 22), f"{2 * mezzo:.0f} m", font=car, fill="white", stroke_width=3, stroke_fill="black")
        foglio.paste(im, (n % COLONNE * (LATO + 6), n // COLONNE * (LATO + 6)))
    if soggetti:
        foglio.save(os.path.join(cartella, t["id"] + ".jpg"), quality=88)
    print(f"{t['id']:18s}{len(soggetti)} da guardare", flush=True)


def modelli(mondo, ids, cartella, anno):
    """Un riquadro per ogni luogo col modello: contorno del modello sopra la foto aerea."""
    nome = lambda p: p.get("modello") or p["id"]
    luoghi = [p for p in mondo["pois"] if (p.get("town") or p["id"] in ids) and (p.get("lat") or p.get("offset")) and nome(p) != "stazione" and (not ids or p["id"] in ids)
              and any(os.path.exists(os.path.join(RES, "Landmarks", nome(p) + e)) for e in (".prefab", ".fbx"))]
    if not luoghi:
        sys.exit("nessun luogo con un modello fra quelli chiesti")
    blender = os.environ.get("BLENDER") or shutil.which("blender") or "C:/Program Files/Blender Foundation/Blender 4.4/blender.exe"
    uscita = os.path.abspath(os.path.join(cartella, "cache", "piante.json"))
    subprocess.run([blender, "-b", "--python-exit-code", "1", "--python", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "pianta_modelli.py"), "--", uscita] + sorted({nome(p) for p in luoghi}), check=True, stdout=subprocess.DEVNULL)
    piante = json.load(open(uscita))
    cos0 = 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
    car = ImageFont.load_default(15)
    coppie = lambda v: list(zip(v[::2], v[1::2]))
    riquadri = []
    for p in luoghi:
        if not piante.get(nome(p)):
            print(f"{p['id']:28s}senza pianta (FBX mancante o segnaposto LFS)")
            continue
        d = {"centerLat": p.get("lat"), "centerLon": p.get("lon"), "buildings": [], "ways": []}       # fuori dai paesi (solo se chiesto per id)
        if p.get("town"):
            d = json.load(open(os.path.join(RES, "towns", p["town"] + ".json"), encoding="utf-8"))
        o = p.get("offset") or {}
        vero = (p["lat"], p["lon"]) if p.get("lat") else (d["centerLat"], d["centerLon"])      # senza lat/lon: metri dal centro del paese
        q = ((vero[1] - d["centerLon"]) * cos0 + o.get("x", 0), (vero[0] - d["centerLat"]) * 110574 + o.get("y", 0))
        a = math.radians(p.get("heading", 0) + p.get("modelYaw", 0))
        pts = [(q[0] + x * math.cos(a) + y * math.sin(a), q[1] - x * math.sin(a) + y * math.cos(a)) for x, y in piante[nome(p)]]
        (x0, y0), (x1, y1) = (min(v) for v in zip(*pts)), (max(v) for v in zip(*pts))
        c, mezzo = ((x0 + x1) / 2, (y0 + y1) / 2), max(20, max(x1 - x0, y1 - y0) / 2 + 10)
        im = foto(cartella, anno, d["centerLat"] + c[1] / 110574, d["centerLon"] + c[0] / cos0, mezzo, cos0)
        px = lambda v: ((v[0] - c[0] + mezzo) / (2 * mezzo) * LATO, (mezzo - v[1] + c[1]) / (2 * mezzo) * LATO)
        dis = ImageDraw.Draw(im)
        for b in d["buildings"]:
            s = coppie(b["points"])
            if math.dist(s[0], c) < mezzo * 3:
                dis.line([px(v) for v in s], fill=(255, 40, 40) if b["kind"] in CHIESE else (230, 200, 0), width=1)
        macchia = Image.new("L", (LATO, LATO), 0)
        segna, r = ImageDraw.Draw(macchia), LATO / (2 * mezzo) * 0.3 + 0.5
        for v in pts:
            x, y = px(v)
            segna.rectangle((x - r, y - r, x + r, y + r), fill=255)
        bordo = Image.composite(Image.new("L", macchia.size, 0), macchia, macchia.filter(ImageFilter.MinFilter(5)))
        im.paste((0, 90, 255), (0, 0), bordo)
        dis = ImageDraw.Draw(im)
        visti = set()
        for w in d["ways"]:
            s = coppie(w["points"])
            for u, v in zip(s, s[1:]):
                m = ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
                if w.get("name") and w["name"] not in visti and max(abs(m[0] - c[0]), abs(m[1] - c[1])) < mezzo * 0.9:
                    visti.add(w["name"])
                    x, y = px(m)
                    dis.text((min(x, LATO - 120), y), w["name"][:24], font=car, fill=(120, 255, 255), stroke_width=2, stroke_fill="black")
        dis.text((6, 4), f"{p['id']}  {2 * mezzo:.0f} m", font=car, fill="white", stroke_width=3, stroke_fill="black")
        riquadri.append(im)
    for k in range(0, len(riquadri), 12):
        gruppo = riquadri[k:k + 12]
        foglio = Image.new("RGB", (min(COLONNE, len(gruppo)) * (LATO + 6), (len(gruppo) + COLONNE - 1) // COLONNE * (LATO + 6)))
        for n, im in enumerate(gruppo):
            foglio.paste(im, (n % COLONNE * (LATO + 6), n // COLONNE * (LATO + 6)))
        f = os.path.join(cartella, f"modelli_{k // 12 + 1}.jpg")
        foglio.save(f, quality=88)
        print(f)


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    anno = 2023
    if "--anno" in arg:
        i = arg.index("--anno")
        anno = int(arg[i + 1])
        del arg[i:i + 2]
    if not arg:
        sys.exit(__doc__)
    os.makedirs(os.path.join(arg[0], "cache"), exist_ok=True)
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    if "--modelli" in arg:
        arg.remove("--modelli")
        return modelli(mondo, arg[1:], arg[0], anno)
    for t in mondo["towns"]:
        if len(arg) == 1 or t["id"] in arg[1:]:
            paese(mondo, t, arg[0], anno)


if __name__ == "__main__":
    main()
