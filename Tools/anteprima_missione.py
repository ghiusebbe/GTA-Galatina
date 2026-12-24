#!/usr/bin/env python3
"""
Anteprima di una missione senza aprire Unity: distanze, tempi e una mappa dei punti dove compaiono
personaggi, veicoli e obiettivi.

Uso:
  python3 Tools/anteprima_missione.py <id missione> [immagine.png]   # tappe, timer e mappa dei luoghi
  python3 Tools/anteprima_missione.py --distanza <luogo A> <luogo B> [model veicolo]

Le posizioni sono calcolate come in SalentoWorld: paesi e luoghi fuori paese in scala ridotta (proiezione.py),
luoghi dentro un paese a 1:1 dal centro del paese. I porti vengono poi agganciati alla riva come fa il gioco
(aggancia_porti): 5 m dentro terra dal mare più vicino. La maschera qui è a quadretti da 4 m, il gioco vicino alla
riva segue la linea vera: un porto può differire di 2-3 m.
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
    aggancia_porti(w, pro, pos, paese, locale)
    nomi = {t["id"]: t["name"] for t in w["towns"]}
    nomi.update({p["id"]: p.get("name", p["id"]) for p in luoghi})
    return w, pos, paese, locale, nomi


class Maschera:
    """Terra e mare di un paese di mare, come World/TownLandMask.cs ma senza la riva fine: a quadretti."""

    def __init__(self, centro, dati, raggio):
        self.c = centro
        self.raggio, self.lobi = dati.get("radius") or raggio, dati.get("lobi") or []
        self.meta, self.cella, self.n = dati.get("maskHalf") or self.raggio, dati.get("maskCell") or 4.0, dati["maskSize"]
        self.terra = [bytearray(self.n) for _ in range(self.n)]
        tratti, i = dati["maskRuns"], 0
        for riga in range(self.n):
            if i >= len(tratti):
                break
            quanti = tratti[i]; i += 1
            for _ in range(quanti):
                da, lungo = tratti[i], tratti[i + 1]; i += 2
                for c in range(da, min(da + lungo, self.n)):
                    self.terra[riga][c] = 1

    def copre(self, p):
        x, y = p[0] - self.c[0], p[1] - self.c[1]
        f = math.hypot(x, y) - self.raggio
        for i in range(0, len(self.lobi) - 2, 3):
            f = min(f, math.hypot(x - self.lobi[i], y - self.lobi[i + 1]) - self.lobi[i + 2])
        return f < 0

    def _cella(self, p):
        return math.floor((p[1] - self.c[1] + self.meta) / self.cella), math.floor((p[0] - self.c[0] + self.meta) / self.cella)

    def e_terra(self, p):
        r, c = self._cella(p)
        return 0 <= r < self.n and 0 <= c < self.n and self.terra[r][c] == 1

    def mare_vicino(self, p, lontano=400.0):
        r0, c0 = self._cella(p)
        if not (0 <= r0 < self.n and 0 <= c0 < self.n):
            return None
        m, meglio, dove = math.ceil(lontano / self.cella), None, None
        for dr in range(-m, m + 1):
            r = r0 + dr
            if not 0 <= r < self.n:
                continue
            for dc in range(-m, m + 1):
                c = c0 + dc
                if 0 <= c < self.n and not self.terra[r][c] and (meglio is None or dr * dr + dc * dc < meglio):
                    meglio, dove = dr * dr + dc * dc, (r, c)
        if dove is None:
            return None
        return (self.c[0] - self.meta + (dove[1] + 0.5) * self.cella, self.c[1] - self.meta + (dove[0] + 0.5) * self.cella)


_TERRA = {}


def terraferma(w, pro, pos):
    """La funzione "questo punto è su terra?" del gioco (SalentoWorld.IsOnLand) e le maschere dei paesi di mare."""
    if "f" not in _TERRA:
        maschere = []
        for t in w["towns"]:
            tp = os.path.join(RES, "towns", t["id"] + ".json")
            if os.path.exists(tp):
                dati = json.load(open(tp, encoding="utf-8"))
                if dati.get("maskSize") and dati.get("maskRuns"):
                    maschere.append(Maschera(pos[t["id"]], dati, t["radius"]))
        costa = [tuple(float(v) for v in pro.gioco(q["lat"], q["lon"])) for q in w.get("coastline", [])]

        def su_terra(p):
            for m in maschere:
                if m.copre(p):
                    return m.e_terra(p)
            return _dentro(costa, p[0], p[1]) if costa else True

        _TERRA["f"] = (su_terra, maschere, costa)
    return _TERRA["f"]


def aggancia_porti(w, pro, pos, paese, locale):
    """I luoghi "porto" il gioco li porta sulla riva (SalentoWorld, dove riempie m_poiPositions): qui lo stesso."""
    su_terra, maschere, costa = terraferma(w, pro, pos)

    def terra_vicina(p, m):
        r = m.cella
        while r < 300:
            for i in range(16):
                a = math.radians(i * 22.5)
                q = (p[0] + math.sin(a) * r, p[1] + math.cos(a) * r)
                if su_terra(q):
                    return q
            r += m.cella
        return p

    for poi in w["pois"]:
        if poi.get("landmark") != "porto" or poi["id"] not in pos:
            continue
        p = pos[poi["id"]]
        m = next((x for x in maschere if x.copre(p)), None)
        if m:
            if not su_terra(p):
                p = terra_vicina(p, m)
            mare = m.mare_vicino(p)
            if mare:
                d = math.hypot(mare[0] - p[0], mare[1] - p[1]) or 1.0
                verso = ((mare[0] - p[0]) / d, (mare[1] - p[1]) / d)
                cand = (mare[0] - verso[0] * 5, mare[1] - verso[1] * 5)
                p = cand if su_terra(cand) else terra_vicina(cand, m)
        elif len(costa) > 2:
            area = sum(costa[i - 1][0] * costa[i][1] - costa[i][0] * costa[i - 1][1] for i in range(len(costa)))
            meglio = None
            for i in range(len(costa)):
                a, b = costa[i - 1], costa[i]
                dx, dy = b[0] - a[0], b[1] - a[1]
                lung = dx * dx + dy * dy
                k = 0 if lung == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / lung))
                c = (a[0] + k * dx, a[1] + k * dy)
                dist2 = (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2
                if lung and (meglio is None or dist2 < meglio[0]):
                    e = (dx / math.sqrt(lung), dy / math.sqrt(lung))
                    meglio = (dist2, c, (-e[1], e[0]) if area > 0 else (e[1], -e[0]))
            _, bordo, dentro = meglio
            cand = (bordo[0] + dentro[0] * 4, bordo[1] + dentro[1] * 4)
            p = cand if su_terra(cand) else (bordo[0] + dentro[0] * 2, bordo[1] + dentro[1] * 2)
        if poi["id"] in locale:
            cx, cy = pos[paese[poi["id"]]]
            locale[poi["id"]] = (p[0] - cx, p[1] - cy)
        pos[poi["id"]] = p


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

    def sposta(poi, off):
        return pos[poi][0] + (off or {}).get("x", 0), pos[poi][1] + (off or {}).get("y", 0)

    qui_off, qui_passo = m.get("startOffset"), 0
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
            elif qui in pos and dist(sposta(qui, qui_off), sposta(qui, s.get("offset"))) > 60:   # tappe nello stesso paese, scritte dallo stesso luogo
                testo, sec = riga_distanza(w, {**pos, "qui": sposta(qui, qui_off), "li": sposta(qui, s.get("offset"))},
                                           {"qui": f"passo {qui_passo}", "li": f"passo {i}"}, "qui", "li", vel, mezzo)
                somma += sec
                print(f"  passo {i} ({t}): {testo}")
            qui, qui_off, qui_passo = s["poi"], s.get("offset"), i
        elif t in ("goto", "deliver", "escape", "protect") and s.get("poi"):
            print(f"  passo {i} ({t}): il luogo '{s['poi']}' non si trova: questo tragitto non è contato")
    if timer:
        print(f"  TIMER del passo {timer[0]}: {timer[1]} s, mai spento")
    avvisa_dentro_le_case(w, punti, paese, locale, pos, terraferma(w, Proiezione(w), pos)[0])
    if out:
        disegna(w, punti, pos, paese, locale, nomi, m.get("title", mid), out)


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


def posto_libero(case, x, y, mezzo=1.0, lontano=40.0, terra=None):
    """Dove FindFreeSpot (SalentoWorld.cs) mette un punto: lì se è libero, sennò a spirale da nord in senso orario,
    a passi di 1,5 m. Guarda le case della pianta e, con terra(x, y), il mare. None se entro 40 m non c'è posto."""
    def in_casa(px, py):
        return any(b[0] <= px <= b[2] and b[1] <= py <= b[3] and _dentro(xy, px, py) for b, xy in case)

    def libero(px, py):
        return (terra is None or terra(px, py)) and not any(in_casa(px + dx, py + dy) for dx in (-mezzo, 0, mezzo) for dy in (-mezzo, 0, mezzo))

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


def avvisa_dentro_le_case(w, punti, paese, locale, pos, su_terra):
    """Punti che il gioco sposta: dentro una casa della pianta, o in mare (anche fuori paese)."""
    for poi, lista in punti.items():
        if poi not in pos:
            continue
        case = (case_del_paese(w, paese.get(poi), locale) if poi in locale else None) or []
        cx, cy = (pos[paese[poi]] if poi in locale else pos[poi])      # da dove si contano i metri della pianta
        lx, ly = locale.get(poi, (0.0, 0.0))
        for ox, oy, etichetta, _, _ in lista:
            x, y = lx + ox, ly + oy
            bagnato = not su_terra((cx + x, cy + y))
            q = posto_libero(case, x, y, terra=lambda px, py: su_terra((cx + px, cy + py)))
            perche = "cade in mare" if bagnato else "cade dentro una casa"
            if q is None:
                print(f"  ATTENZIONE «{etichetta}» ({ox:g}, {oy:g}) da {poi}: {perche}, e nessun posto libero entro 40 m")
            elif math.hypot(q[0] - x, q[1] - y) > 5:
                print(f"  ATTENZIONE «{etichetta}» ({ox:g}, {oy:g}) da {poi}: {perche}, il gioco lo sposta di "
                      f"{math.hypot(q[0] - x, q[1] - y):.0f} m, a ({q[0] - lx:.0f}, {q[1] - ly:.0f})")


def disegna(w, punti, pos, paese, locale, nomi, titolo, out):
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
            # fuori paese: almeno il mare, dalla linea di costa in scala (a quadretti da 3 m)
            su_terra = terraferma(w, Proiezione(w), pos)[0]
            wx, wy = pos[poi]
            for i in range(40):
                for j in range(40):
                    ax, ay = -R + i * R / 20, -R + j * R / 20
                    if not su_terra((wx + ax + R / 40, wy + ay + R / 40)):
                        d.rectangle([px(lx + ax, ly + ay + R / 20), px(lx + ax + R / 20, ly + ay)], fill=(22, 110, 140))
            d.text((x0 + 12, y0 + S - 30), "fuori paese: nessuna pianta, solo mare, terra e punti", fill=(255, 255, 255), font=font)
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
