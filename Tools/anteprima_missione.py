#!/usr/bin/env python3
"""
Anteprima di una missione senza aprire Unity: distanze, tempi e una mappa dei punti dove compaiono
personaggi, veicoli e obiettivi.

Uso:
  python3 Tools/anteprima_missione.py <id missione> [immagine.png]   # tappe, timer e mappa dei luoghi
  python3 Tools/anteprima_missione.py --distanza <luogo A> <luogo B> [model veicolo]

Le posizioni sono calcolate come in SalentoWorld: paesi e luoghi fuori paese in scala ridotta (proiezione.py),
luoghi dentro un paese a 1:1 dal centro del paese. I porti in gioco vengono poi agganciati alla costa: qui no.
Un punto che cade dentro una casa della pianta il gioco lo sposta al primo posto libero (FindFreeSpot): qui lo dice,
perché "davanti alla chiesa" può diventare "sul fianco". Vale per la pianta: i modelli dei luoghi possono sporgere di più.
In auto la distanza è quella vera sulle strade del gioco e il tempo conta le vie di paese alla loro velocità
(tempi_strada.py). A piedi, o dove la rete non arriva, è una stima: linea d'aria x 1,4 al 70% della velocità.
"""
import heapq
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proiezione import Proiezione  # noqa: E402
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")
A_PIEDI = 5.5          # runSpeed in Core/Ped.cs
QUOTA_VELOCITA = 0.7   # un timer si fa al 70% della velocità massima
GIRO = 1.4             # strada rispetto alla linea d'aria


def carica():
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    pro = Proiezione(w)
    cos0 = pro.cos0

    def metri(lat_a, lon_a, lat_b, lon_b):
        return (lon_b - lon_a) * 111320 * cos0, (lat_b - lat_a) * 110574

    def mondo(lat, lon):
        return tuple(float(v) for v in pro.gioco(lat, lon))

    towns = {t["id"]: t for t in w["towns"]}
    pos = {t["id"]: mondo(t["lat"], t["lon"]) for t in w["towns"]}
    paese = {t["id"]: t["id"] for t in w["towns"]}
    locale = {t["id"]: (0.0, 0.0) for t in w["towns"]}   # metri dal centro del paese
    luoghi = list(w["pois"])
    negozi = os.path.join(RES, "negozi.json")      # i locali sono luoghi anche loro: una consegna può finire lì
    if os.path.exists(negozi):
        luoghi += json.load(open(negozi, encoding="utf-8"))["pois"]
    for p in luoghi:
        ox, oy = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
        if p.get("town") in towns:
            t = towns[p["town"]]
            if p.get("lat"):
                dx, dy = metri(t["lat"], t["lon"], p["lat"], p["lon"])
                ox, oy = ox + dx, oy + dy
            cx, cy = pos[p["town"]]
            pos[p["id"]] = (cx + ox, cy + oy)
            paese[p["id"]] = p["town"]
            locale[p["id"]] = (ox, oy)
        elif p.get("lat"):
            x, y = mondo(p["lat"], p["lon"])
            pos[p["id"]] = (x + ox, y + oy)
    nomi = {t["id"]: t["name"] for t in w["towns"]}
    nomi.update({p["id"]: p.get("name", p["id"]) for p in luoghi})
    return w, pos, paese, locale, nomi


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def su_strada(w, pos, a, b):
    """Stima della distanza su strada tra due luoghi."""
    diretta = dist(pos[a], pos[b]) * GIRO
    grafo = {}
    for r in w["roads"]:
        tappe = [s for s in r.get("towns", []) if s in pos]
        for u, v in zip(tappe, tappe[1:]):
            d = dist(pos[u], pos[v]) * 1.15
            grafo.setdefault(u, []).append((v, d))
            grafo.setdefault(v, []).append((u, d))
    if not grafo:
        return diretta
    na = min(grafo, key=lambda n: dist(pos[n], pos[a]))
    nb = min(grafo, key=lambda n: dist(pos[n], pos[b]))
    if na == nb:
        return diretta
    best, coda = {na: 0.0}, [(0.0, na)]
    while coda:
        d, u = heapq.heappop(coda)
        if u == nb:
            break
        if d > best.get(u, 1e18):
            continue
        for v, l in grafo[u]:
            if d + l < best.get(v, 1e18):
                best[v] = d + l
                heapq.heappush(coda, (d + l, v))
    if nb not in best:
        return diretta
    giro = dist(pos[a], pos[na]) * GIRO + best[nb] + dist(pos[nb], pos[b]) * GIRO
    return max(dist(pos[a], pos[b]) * 1.15, min(diretta, giro)) if giro < diretta else diretta


def veicoli():
    v = json.load(open(os.path.join(RES, "veicoli.json"), encoding="utf-8"))
    classi = {c["id"]: c for c in v["classi"]}
    # la velocità scritta sul singolo veicolo vince su quella della classe, come in Car.cs
    return {x["model"]: (f"{x.get('marca', '')} {x.get('modello', '')}".strip(),
                         x.get("maxSpeed") or classi.get(x.get("classe"), {}).get("maxSpeed"))
            for x in v["veicoli"]}


_rete = None


def riga_distanza(w, pos, nomi, a, b, vel, mezzo):
    global _rete
    aria = dist(pos[a], pos[b])
    if vel > A_PIEDI and aria > 60:      # in auto: le strade vere, con le vie di paese alla loro velocità
        if _rete is None:
            from tempi_strada import Rete
            _rete = Rete()
        v = _rete.viaggio(pos[a], pos[b], vel)
        if v:
            strada, in_paese, t = v
            return (f"{nomi[a]} → {nomi[b]}: {aria:.0f} m in linea d'aria, {strada:.0f} m su strada ({in_paese:.0f} in paese); "
                    f"{mezzo} ({vel:g} m/s) al 70%, in paese a 50-80 km/h: circa {t:.0f} s"), t
    strada = su_strada(w, pos, a, b)
    t = strada / (vel * QUOTA_VELOCITA)
    return (f"{nomi[a]} → {nomi[b]}: {aria:.0f} m in linea d'aria, circa {strada:.0f} m su strada; "
            f"{mezzo} ({vel:g} m/s) al 70%: circa {t:.0f} s"), t


def missione(mid, out):
    w, pos, paese, locale, nomi = carica()
    path = os.path.join(RES, "missions", mid + ".json")
    if not os.path.exists(path):
        sys.exit(f"missione '{mid}' non trovata in {os.path.dirname(path)}")
    m = json.load(open(path, encoding="utf-8"))
    cat = veicoli()
    print(f"{m.get('title', mid)}  ({mid})")
    qui = m.get("startPoi")
    mezzo, vel = "a piedi", A_PIEDI
    tag_veicolo, punti = {}, {}      # punti: luogo -> [(x, y, etichetta, colore)]
    timer, somma = None, 0.0

    def segna(poi, off, etichetta, colore, raggio=0):
        punti.setdefault(poi, []).append(((off or {}).get("x", 0), (off or {}).get("y", 0), etichetta, colore, raggio))

    segna(qui, m.get("startOffset"), "partenza", (60, 200, 90), 3)
    for i, s in enumerate(m.get("steps", []), 1):
        t = s.get("type")
        if t == "spawnVehicle":
            tag_veicolo[s.get("tag")] = s.get("model")
            segna(s.get("poi") or qui, s.get("offset"), f"{i}. {cat.get(s.get('model'), ('veicolo',))[0]}", (70, 140, 255))
        elif t == "spawnPeds":
            segna(s.get("poi") or qui, s.get("offset"), f"{i}. {s.get('tag')} x{s.get('count', 1)}",
                  (230, 60, 60) if s.get("behaviour") == "hostile" else (255, 205, 30))
        elif t == "enterVehicle":
            nome, vmax = cat.get(tag_veicolo.get(s.get("tag")), (None, None))
            if vmax:
                mezzo, vel = nome, vmax
        elif t == "timer":
            timer, somma = (i, s.get("seconds", 0)), 0.0
        elif t == "clearTimer" and timer:
            esito = ("non misurato" if somma <= 0 else
                     "largo" if timer[1] > somma * 1.5 else "stretto" if timer[1] < somma else "giusto")
            nota = "" if mezzo != "a piedi" else " (nessun veicolo preso nella missione: calcolato di corsa)"
            print(f"  TIMER del passo {timer[0]}: {timer[1]} s dati, circa {somma:.0f} s di solo tragitto → {esito}{nota}")
            timer = None
        elif t in ("goto", "deliver", "escape", "protect") and s.get("poi") in pos:
            segna(s["poi"], s.get("offset"), f"{i}. {t}", (60, 200, 90), s.get("radius", 0))
            if qui in pos and s["poi"] != qui:
                testo, sec = riga_distanza(w, pos, nomi, qui, s["poi"], vel, mezzo)
                somma += sec
                print(f"  passo {i} ({t}): {testo}")
            qui = s["poi"]
        elif t in ("goto", "deliver", "escape", "protect") and s.get("poi"):
            print(f"  passo {i} ({t}): il luogo '{s['poi']}' non si trova: questo tragitto non è contato")
    if timer:
        print(f"  TIMER del passo {timer[0]}: {timer[1]} s, mai spento")
    avvisa_dentro_le_case(w, punti, paese, locale)
    if out:
        disegna(punti, pos, paese, locale, nomi, m.get("title", mid), out)


def _dentro(poly, x, y):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def case_del_paese(w, town, locale):
    """Le case della pianta che il gioco costruisce davvero: come OsmTownBuilder, salta quelle col centro
    dentro lo spazio di un luogo (clearRadius o clearArea). Ognuna: (riquadro, punti)."""
    tp = os.path.join(RES, "towns", str(town) + ".json")
    if not os.path.exists(tp):
        return None
    cerchi, sagome = [], []
    for poi in w.get("pois", []):
        if poi.get("town") != town or poi["id"] not in locale:
            continue
        lx, ly = locale[poi["id"]]
        if poi.get("clearRadius", 0) > 0:
            cerchi.append((lx, ly, poi["clearRadius"]))
        if poi.get("clearArea"):
            sagome.append([(lx + float(a), ly + float(b)) for a, b in (q.split(",") for q in poi["clearArea"].split(";"))])
    case = []
    for b in json.load(open(tp, encoding="utf-8")).get("buildings", []):
        f = b["points"]
        xy = [(f[i], f[i + 1]) for i in range(0, len(f) - 1, 2)]
        if len(xy) < 3:
            continue
        cx, cy = sum(q[0] for q in xy) / len(xy), sum(q[1] for q in xy) / len(xy)
        if any(math.hypot(cx - x, cy - y) < r for x, y, r in cerchi) or any(_dentro(s, cx, cy) for s in sagome):
            continue
        case.append(((min(q[0] for q in xy), min(q[1] for q in xy), max(q[0] for q in xy), max(q[1] for q in xy)), xy))
    return case


def posto_libero(case, x, y, mezzo=1.0, lontano=40.0):
    """Dove FindFreeSpot (SalentoWorld.cs) mette un punto: lì se è libero, sennò a spirale da nord in senso orario,
    a passi di 1,5 m. Guarda solo le case della pianta. None se entro 40 m non c'è posto."""
    def in_casa(px, py):
        return any(b[0] <= px <= b[2] and b[1] <= py <= b[3] and _dentro(xy, px, py) for b, xy in case)

    def libero(px, py):
        return not any(in_casa(px + dx, py + dy) for dx in (-mezzo, 0, mezzo) for dy in (-mezzo, 0, mezzo))

    if libero(x, y):
        return x, y
    r = 1.5
    while r <= lontano:
        n = max(8, round(r * 2))
        for i in range(n):
            a = math.radians(i * 360 / n)
            q = (x + math.sin(a) * r, y + math.cos(a) * r)
            if libero(*q):
                return q
        r += 1.5
    return None


def avvisa_dentro_le_case(w, punti, paese, locale):
    for poi, lista in punti.items():
        case = case_del_paese(w, paese.get(poi), locale) if poi in locale else None
        if not case:
            continue
        lx, ly = locale[poi]
        for ox, oy, etichetta, _, _ in lista:
            q = posto_libero(case, lx + ox, ly + oy)
            if q is None:
                print(f"  ATTENZIONE «{etichetta}» ({ox:g}, {oy:g}) da {poi}: dentro le case, e nessun posto libero entro 40 m")
            elif math.hypot(q[0] - lx - ox, q[1] - ly - oy) > 5:
                print(f"  ATTENZIONE «{etichetta}» ({ox:g}, {oy:g}) da {poi}: cade dentro una casa, il gioco lo sposta di "
                      f"{math.hypot(q[0] - lx - ox, q[1] - ly - oy):.0f} m, a ({q[0] - lx:.0f}, {q[1] - ly:.0f})")


def disegna(punti, pos, paese, locale, nomi, titolo, out):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 15)
        grande = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    except OSError:
        font = grande = ImageFont.load_default()
    luoghi = [p for p in punti if p in pos]
    S, R = 800, 60.0     # riquadro in pixel, metri dal centro al bordo
    k = S / (2 * R)
    img = Image.new("RGB", (S * len(luoghi), S + 40), (30, 30, 32))
    ImageDraw.Draw(img).text((12, 8), f"{titolo} — riquadri di {2 * R:.0f} m, nord in alto", fill=(255, 255, 255), font=grande)
    for n, poi in enumerate(luoghi):
        riq = Image.new("RGB", (S, S), (150, 80, 50))   # un riquadro per luogo, così niente esce dai bordi
        d = ImageDraw.Draw(riq)
        x0, y0 = 0, 0
        lx, ly = locale.get(poi, (0, 0))

        def px(x, y):
            return (x0 + S / 2 + (x - lx) * k, y0 + S / 2 - (y - ly) * k)

        fuori = False
        tp = os.path.join(RES, "towns", str(paese.get(poi)) + ".json")
        if os.path.exists(tp):
            town = json.load(open(tp, encoding="utf-8"))
            pairs = lambda f: [px(f[i], f[i + 1]) for i in range(0, len(f) - 1, 2)]
            vicino = lambda f: any(abs(f[i] - lx) < R * 1.6 and abs(f[i + 1] - ly) < R * 1.6 for i in range(0, len(f) - 1, 2))
            if town.get("maskRuns"):   # paese di mare: azzurro dove non c'è terra
                cell, nn, runs, TR = town["maskCell"], town["maskSize"], town["maskRuns"], town.get("maskHalf") or town["radius"]
                d.rectangle([px(-TR, TR), px(TR, -TR)], fill=(22, 110, 140))   # solo dove la pianta del paese arriva
                if abs(lx) > TR or abs(ly) > TR:
                    fuori = True
                i = 0
                for row in range(nn):
                    cnt = runs[i]; i += 1
                    for _ in range(cnt):
                        st, ln = runs[i], runs[i + 1]; i += 2
                        ya, yb = -TR + row * cell, -TR + (row + 1) * cell
                        xa, xb = -TR + st * cell, -TR + (st + ln) * cell
                        if yb < ly - R or ya > ly + R or xb < lx - R or xa > lx + R:
                            continue
                        (ax, ay), (bx, by) = px(max(xa, lx - R), min(yb, ly + R)), px(min(xb, lx + R), max(ya, ly - R))
                        d.rectangle([ax, ay, bx, by], fill=(150, 80, 50))
            for a in town.get("areas", []):
                if vicino(a["points"]):
                    d.polygon(pairs(a["points"]), fill=(205, 190, 160))
            for wy in town.get("ways", []):
                if vicino(wy["points"]):
                    d.line(pairs(wy["points"]), fill=(55, 55, 58), width=max(1, int(wy.get("width", 5) * k)), joint="curve")
            for b in town.get("buildings", []):
                if vicino(b["points"]):
                    d.polygon(pairs(b["points"]), fill=(238, 234, 224), outline=(120, 110, 95))
        else:
            d.text((x0 + 12, y0 + S - 30), "fuori paese: nessuna pianta, solo i punti", fill=(255, 255, 255), font=font)
        if fuori:
            d.text((x0 + 12, y0 + S - 30), "fuori dalla pianta del paese: mare e terra qui non sono affidabili", fill=(255, 255, 255), font=font)
        cx, cy = px(lx, ly)
        d.line([cx - 10, cy, cx + 10, cy], fill=(0, 0, 0), width=2)
        d.line([cx, cy - 10, cx, cy + 10], fill=(0, 0, 0), width=2)
        for j, (ox, oy, etichetta, colore, raggio) in enumerate(punti[poi]):
            qx, qy = px(lx + ox, ly + oy)
            if raggio:
                d.ellipse([qx - raggio * k, qy - raggio * k, qx + raggio * k, qy + raggio * k], outline=colore, width=2)
            d.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=colore, outline=(0, 0, 0), width=2)
            d.text((qx + 11, qy - 9 + (j % 3) * 4), etichetta, fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
        d.rectangle([x0, y0, x0 + S - 1, y0 + 30], fill=(0, 0, 0))
        d.text((x0 + 10, y0 + 5), nomi.get(poi, poi), fill=(255, 255, 255), font=font)
        d.line([x0 + 16, y0 + S - 50, x0 + 16 + 20 * k, y0 + S - 50], fill=(255, 255, 255), width=4)
        d.text((x0 + 16, y0 + S - 74), "20 m", fill=(255, 255, 255), font=font)
        d.rectangle([0, 0, S - 1, S - 1], outline=(0, 0, 0))
        img.paste(riq, (n * S, 40))
    img.save(out)
    print("Salvata:", out)


def main(argv):
    if len(argv) >= 3 and argv[0] == "--distanza":
        w, pos, _, _, nomi = carica()
        for x in argv[1:3]:
            if x not in pos:
                sys.exit(f"luogo '{x}' non trovato in world.json")
        print(riga_distanza(w, pos, nomi, argv[1], argv[2], A_PIEDI, "di corsa")[0])
        cat = veicoli()
        for mod in ([int(argv[3])] if len(argv) > 3 else []):
            nome, vmax = cat.get(mod, (None, None))
            if not vmax:
                sys.exit(f"veicolo {mod} non trovato in veicoli.json")
            print(riga_distanza(w, pos, nomi, argv[1], argv[2], vmax, nome)[0])
        return
    if not argv:
        sys.exit(__doc__)
    missione(argv[0], argv[1] if len(argv) > 1 else None)


if __name__ == "__main__":
    main(sys.argv[1:])
