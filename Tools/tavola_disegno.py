"""Leggere un disegno in proiezione ortogonale (tavola con fianco, fronte, dietro, sopra) per l'officina dei veicoli.
Vedi la skill salento-veicolo-da-disegni. Il disegno resta fuori dal repo; nel repo vanno la tavola (calibrazione) e
i risultati in metri. Serve python3 con numpy e pillow (sessione cloud).

Comandi:
  griglia   <disegno> <tavola.json> <vista> <uscita.png> [x0 y0 x1 y1] [passo_px] [largo_px]
            ritaglio ingrandito con la griglia in pixel del disegno: per leggere le coordinate dei punti di guida
  metri     <disegno> <tavola.json> <vista> <uscita.png> u0 v0 u1 v1 [passo_m] [px_per_metro]
            ritaglio ingrandito di una zona (in metri) con la griglia in METRI: per leggere le misure di muso, coda,
            fari, paraurti (quanto sporge ogni cosa dalla lamiera) e da mettere accanto al render della stessa zona
  contorni  <disegno> <tavola.json> <uscita.json> [controllo_prefisso]
            contorni in metri di ogni vista, e un'immagine di controllo per vista col contorno sopra il disegno
            (fianco: sopra e sotto colonna per colonna, muso e coda riga per riga)
  linee     <disegno> <tavola.json> <guide.json> <uscita.json> [controllo_prefisso]
            segue il tratto del disegno fra pochi punti di guida (come il lazo magnetico): una polilinea in metri
            per linea, e le immagini di controllo
  confronta <disegno> <tavola.json> <triangoli.npz> <prefisso> [pezzi da escludere, separati da virgole]
            sagoma del modello (triangoli in metri, da kit.salva_triangoli) contro la sagoma del disegno in ogni
            vista: percentuale di coincidenza e immagine (rosso = solo modello, blu = solo disegno)
            più <prefisso>_tutte.png con le viste insieme (da guardare e da mandare all'utente)
  sovrapponi <disegno> <tavola.json> <linee.json> <prefisso>
            disegna sul disegno linee in metri (tracciate, o i bordi del modello) per confrontarle
  vetri     <disegno> <tavola.json> <semi.json> <uscita.json> [controllo_prefisso]
            poligoni dei vetri (e di ogni zona bianca chiusa: fari, targhe) in metri. semi.json:
            {"parabrezza": ["fronte", px, py], "porta": ["fianco", px, py], ...} con un punto dentro la zona.
            Dà l'inviluppo convesso della zona: volante, poggiatesta e specchietto disegnati dentro il vetro non
            lasciano tacche. Per una zona non convessa (deflettore a punta) aggiungi true: ["fianco", px, py, true]
            Se il tratto spezza il vetro in più zone (tergicristalli che lo attraversano, montantino), più semi:
            ["fronte", [[px, py], [px, py]]] li unisce prima dell'inviluppo
  raccogli  <tavola.json> <contorni.json> <linee.json> <vetri.json> <uscita_disegno.json> [misure.json]
            mette insieme le letture nel file che la ricetta apre (kit.Disegno): fonte, contorni, linee, vetri,
            più le misure scritte a mano in misure.json (ruote, archi, fari, fanali, targhe, maniglie...)
  foglio    <uscita> <colonne> <immagine> [<immagine> ...]
            più immagini in un foglio solo (l'utente vuole un'immagine, non dodici)

tavola.json (pixel del disegno intero; una voce per vista):
  {"fonte": "URL, autore, licenza", "soglia": 200,
   "viste": {
     "fianco": {"box": [x0, y0, x1, y1], "origine": [px, py], "scala": 770.4, "assi": [1, -1],
                "togli": [[x0, y0, x1, y1]], "chiudi": [[[x, y], [x, y]]], "semi": [[px, py]],
                "ruote": [[cx, cy, r]]},
     "sopra":  {..., "ponti": [[px0, px1]]},
     "fronte": {..., "ponti": [[py0, py1]]},
     "dietro": {...}}}
  - coordinate in metri: u = assi[0] * (px - origine_x) / scala, v = assi[1] * (py - origine_y) / scala
    fianco: u = y (muso verso -Y: assi[0] = 1 se il muso è a sinistra), v = z (terra a origine_y, assi[1] = -1)
    sopra:  u = y come nel fianco, v = x (mezzeria a origine_y)
    fronte: u = x (sinistra dell'auto a destra nel disegno: assi[0] = 1), v = z;  dietro: assi[0] = -1
  - "giro" (facoltativo, gradi): se la vista è storta, la pendenza in pixel di una linea che dovrebbe essere
    orizzontale (terra nel fianco, mezzeria da sopra), atan(dy/dx) con y verso il basso; viene raddrizzata
  - "scala" in pixel per metro: si calibra sulle misure vere (passo, diametro delle gomme, altezza) e deve
    venire uguale in tutte le viste (oltre l'1-2% di scarto il disegno non è affidabile). Se una vista è
    disegnata più grande o schiacciata, "scala": [orizzontale, verticale] la riporta alle altre: scrivi nel
    "fonte" quale vista comanda e di quanto hai corretto le altre
  - "togli": rettangoli da cancellare prima di riempire (frecce e rimandi delle quote, scritte, stemmi)
  - "chiudi": spezzate [[x, y], [x, y], ...] da ripassare in nero prima di riempire, dove una linea del
    contorno è disegnata sottile o grigia e la soglia la perde (il filo del parabrezza nel fianco)
  - "semi": punti di sfondo chiusi da linee (sotto l'auto fra le ruote, fra le quote) da riempire anch'essi
  - "lato" (sopra, fronte, dietro): "alto", "basso", "sinistro" o "destro" per leggere la mezza larghezza da un
    bordo solo, quando l'altro è tratteggiato o disegnato peggio (allora la mezzeria in "origine" deve essere
    giusta: misurala su coppie di linee simmetriche); senza, la media dei due bordi
  - "ruote" (fianco): cerchi delle gomme, tolti dal profilo di sotto; "ponti": tratti da scavalcare
    (specchietti: colonne nella vista da sopra, righe in fronte e dietro)

guide.json: {"nome": {"vista": "fianco", "punti": [[px, py], ...]}, ...}  punti ogni 100-150 px lungo la linea,
più fitti dove ci sono incroci o linee doppie vicine; ogni punto viene agganciato al tratto più vicino.
"""
import heapq
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

COLORI = [(230, 0, 0), (0, 150, 0), (0, 0, 230), (200, 0, 200), (0, 160, 160), (230, 120, 0), (120, 60, 0),
          (90, 90, 90)]


def font(n=13):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", n)
    except OSError:
        return ImageFont.load_default()


def scale(V):
    s = V["scala"]
    return (s, s) if isinstance(s, (int, float)) else tuple(s)


def a_metri(V, px, py):
    (ox, oy), (su, sv), (sh, sw) = V["origine"], V["assi"], scale(V)
    g = math.radians(V.get("giro", 0.0))
    dx, dy = px - ox, py - oy
    dx, dy = dx * math.cos(g) + dy * math.sin(g), -dx * math.sin(g) + dy * math.cos(g)
    return su * dx / sh, sv * dy / sw


def a_pixel(V, u, v):
    (ox, oy), (su, sv), (sh, sw) = V["origine"], V["assi"], scale(V)
    g = math.radians(V.get("giro", 0.0))
    dx, dy = u * sh / su, v * sw / sv
    return ox + dx * math.cos(g) - dy * math.sin(g), oy + dx * math.sin(g) + dy * math.cos(g)


# ---- griglia ------------------------------------------------------------------------------------------------
def griglia(src, tj, vista, out, x0=None, y0=None, x1=None, y1=None, passo=10, largo=1600):
    V = json.load(open(tj))["viste"][vista]
    if x0 is None:
        x0, y0, x1, y1 = V["box"]
    x0, y0, x1, y1, passo, largo = map(int, (x0, y0, x1, y1, passo, largo))
    im = Image.open(src).convert("RGB").crop((x0, y0, x1, y1))
    k = largo / (x1 - x0)
    im = im.resize((largo, int((y1 - y0) * k)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = font(12)
    for x in range((x0 // passo + 1) * passo, x1, passo):
        X, forte = (x - x0) * k, x % (passo * 5) == 0
        d.line([(X, 0), (X, im.height)], fill=(255, 0, 0) if forte else (255, 175, 175))
        if forte:
            d.text((X + 2, 2), str(x), fill=(200, 0, 0), font=f)
    for y in range((y0 // passo + 1) * passo, y1, passo):
        Y, forte = (y - y0) * k, y % (passo * 5) == 0
        d.line([(0, Y), (im.width, Y)], fill=(0, 0, 255) if forte else (175, 175, 255))
        if forte:
            d.text((2, Y + 2), str(y), fill=(0, 0, 200), font=f)
    im.save(out)


def metri(src, tj, vista, out, u0, v0, u1, v1, passo=0.05, ppm=2400):
    """Ritaglio della zona (u0, v0)-(u1, v1) in metri, ingrandito a `ppm` pixel per metro, con una riga ogni `passo`
    metri (una sì e una no più scura e col numero)."""
    V = json.load(open(tj))["viste"][vista]
    (u0, u1), (v0, v1) = sorted((u0, u1)), sorted((v0, v1))
    angoli = [a_pixel(V, u, v) for u in (u0, u1) for v in (v0, v1)]
    x0, y0 = int(min(a[0] for a in angoli)), int(min(a[1] for a in angoli))
    x1, y1 = int(max(a[0] for a in angoli)) + 1, int(max(a[1] for a in angoli)) + 1
    kx, ky = (ppm / abs(k) for k in scale(V))
    foglio_ = Image.open(src).convert("RGB")
    im = Image.new("RGB", (x1 - x0, y1 - y0), "white")          # fuori dal disegno resta bianco, non nero
    im.paste(foglio_, (-x0, -y0))
    im = im.resize((max(1, round(im.width * kx)), max(1, round(im.height * ky))), Image.LANCZOS)
    d, f = ImageDraw.Draw(im), font(15)
    qui = lambda u, v: ((a_pixel(V, u, v)[0] - x0) * kx, (a_pixel(V, u, v)[1] - y0) * ky)
    for asse, (a, b), (c, e), colori in ((0, (u0, u1), (v0, v1), ((230, 60, 60), (255, 190, 190), (200, 0, 0))),
                                         (1, (v0, v1), (u0, u1), ((60, 60, 230), (190, 190, 255), (0, 0, 200)))):
        n = math.ceil(a / passo - 1e-9)
        while n * passo <= b + 1e-9:
            t, forte = n * passo, n % 2 == 0
            p, q = (qui(t, c), qui(t, e)) if asse == 0 else (qui(c, t), qui(e, t))
            d.line([p, q], fill=colori[0] if forte else colori[1])
            if forte:
                d.text((min(p[0], q[0]) + 3, min(p[1], q[1]) + 3), f"{t:.2f}", fill=colori[2], font=f)
            n += 1
    im.save(out)
    print(out, im.size)


# ---- contorni -----------------------------------------------------------------------------------------------
def pieno(im, V, soglia):
    """Maschera della vista: tutto quello che lo sfondo non raggiunge."""
    x0, y0, x1, y1 = V["box"]
    c = im.crop((x0, y0, x1, y1)).point(lambda p: 0 if p < soglia else 255).filter(ImageFilter.MinFilter(3))
    d = ImageDraw.Draw(c)
    for t in V.get("togli", []):
        d.rectangle([t[0] - x0, t[1] - y0, t[2] - x0, t[3] - y0], fill=255)
    for sp in V.get("chiudi", []):
        d.line([(px - x0, py - y0) for px, py in sp], fill=0, width=2)
    f = c.convert("RGB")
    for sx, sy in [(x0 + 1, y0 + 1)] + V.get("semi", []):
        ImageDraw.floodfill(f, (int(sx - x0), int(sy - y0)), (255, 0, 0), thresh=10)
    a = np.asarray(f)
    return ~((a[..., 0] == 255) & (a[..., 1] == 0))


def scavalca(pts, tratti):
    """Rimpiazza i punti dentro ogni tratto (a, b) con la retta fra i vicini."""
    pts = sorted(tuple(p) for p in pts)
    for a, b in tratti:
        a, b = sorted((a, b))
        pa = max((p for p in pts if p[0] <= a), default=None)
        pb = min((p for p in pts if p[0] >= b), default=None)
        if pa is None or pb is None:
            continue
        resto = [p for p in pts if p[0] <= a or p[0] >= b]
        dentro = [p for p in pts if a < p[0] < b]
        for p in dentro:
            t = (p[0] - pa[0]) / (pb[0] - pa[0])
            resto.append((p[0], pa[1] + t * (pb[1] - pa[1])))
        pts = sorted(resto)
    return pts


def mezza(V, a, b):
    """Mezza larghezza da un bordo (a: in alto o a sinistra nel disegno) e dall'altro (b)."""
    lato = V.get("lato")
    if lato in ("alto", "sinistro"):
        return abs(a)
    if lato in ("basso", "destro"):
        return abs(b)
    return (abs(a) + abs(b)) / 2


def contorni(src, tj, out, controllo=None):
    T = json.load(open(tj))
    im = Image.open(src).convert("L")
    soglia = T.get("soglia", 200)
    res, chk = {}, {}
    for vista, V in T["viste"].items():
        m = pieno(im, V, soglia)
        x0, y0 = V["box"][:2]
        H, W = m.shape
        passo = 3
        if vista in ("fianco", "sopra"):
            su, giu = [], []
            for c in range(0, W, passo):
                rs = np.nonzero(m[:, c])[0]
                if not len(rs):
                    continue
                px = c + x0
                if vista == "fianco":
                    sotto = None
                    for r in rs[::-1]:                     # il più basso fuori dalle gomme
                        py = r + y0
                        if all((px - cx) ** 2 + (py - cy) ** 2 > (rr + 6) ** 2 for cx, cy, rr in V.get("ruote", [])):
                            sotto = py
                            break
                    su.append(a_metri(V, px, rs.min() + y0))
                    if sotto is not None:
                        giu.append(a_metri(V, px, sotto))
                else:
                    a, b = a_metri(V, px, rs.min() + y0), a_metri(V, px, rs.max() + y0)
                    su.append((a[0], mezza(V, a[1], b[1])))
            if vista == "fianco":
                # sotto le ruote il fondo prosegue dritto
                tratti = []
                for cx, cy, rr in V.get("ruote", []):
                    ua, _ = a_metri(V, cx - rr * 1.25, cy)
                    ub, _ = a_metri(V, cx + rr * 1.25, cy)
                    tratti.append((ua, ub))
                res["fianco_sopra"] = sorted(su)
                res["fianco_sotto"] = scavalca(giu, tratti)
                muso, coda = [], []                       # profilo davanti e dietro riga per riga: (z, y)
                for r in range(0, H, 2):
                    cs = np.nonzero(m[r])[0]
                    if len(cs):
                        a, b = a_metri(V, cs.min() + x0, r + y0), a_metri(V, cs.max() + x0, r + y0)
                        muso.append((a[1], a[0]))
                        coda.append((b[1], b[0]))
                res["fianco_muso"], res["fianco_coda"] = sorted(muso), sorted(coda)
                chk[vista] = {"sopra": res["fianco_sopra"], "sotto": res["fianco_sotto"]}
            else:
                oy = V["origine"][1]
                tratti = [(a_metri(V, a, oy)[0], a_metri(V, b, oy)[0]) for a, b in V.get("ponti", [])]
                res["mezza"] = scavalca(su, tratti)
                chk[vista] = {"mezza": res["mezza"], "mezza_2": [(u, -w) for u, w in res["mezza"]]}
        else:
            righe = []
            for r in range(0, H, passo):
                cs = np.nonzero(m[r])[0]
                if not len(cs):
                    continue
                a, b = a_metri(V, cs.min() + x0, r + y0), a_metri(V, cs.max() + x0, r + y0)
                righe.append((a[1], mezza(V, a[0], b[0])))
            ox = V["origine"][0]
            tratti = [(a_metri(V, ox, a)[1], a_metri(V, ox, b)[1]) for a, b in V.get("ponti", [])]
            res[vista] = scavalca(righe, tratti)          # (z, mezza larghezza)
            chk[vista] = {"destra": [(w, z) for z, w in res[vista]], "sinistra": [(-w, z) for z, w in res[vista]]}
    res = {k: [[round(float(a), 4), round(float(b), 4)] for a, b in v] for k, v in res.items()}
    res["fonte"] = T.get("fonte", "")
    json.dump(res, open(out, "w"))
    if controllo:
        for vista, linee in chk.items():
            disegna(im, T["viste"][vista], linee, f"{controllo}_{vista}.png")
    print({k: len(v) for k, v in res.items() if k != "fonte"})


# ---- confronto col modello ---------------------------------------------------------------------------------
PROIEZIONI = {"fianco": (1, 2), "sopra": (1, 0), "fronte": (0, 2), "dietro": (0, 2)}   # (u, v) dagli assi x y z


def confronta(src, tj, npz, pref, escludi=""):
    T = json.load(open(tj))
    im = Image.open(src).convert("L")
    dati = np.load(npz)
    tri, nomi = dati["tri"], dati["nome"]
    fuori = {n for n in escludi.split(",") if n}
    tri = tri[[not any(str(n).startswith(f) for f in fuori) for n in nomi]]
    esito = {}
    for vista, V in T["viste"].items():
        x0, y0, x1, y1 = V["box"]
        disegno = pieno(im, V, T.get("soglia", 200))
        sag = Image.new("L", (x1 - x0, y1 - y0), 0)
        d = ImageDraw.Draw(sag)
        a, b = PROIEZIONI[vista]
        for t in tri:
            pts = [a_pixel(V, p[a], p[b]) for p in t]
            d.polygon([(px - x0, py - y0) for px, py in pts], fill=255)
        mod = np.asarray(sag) > 0
        inter, unione = (mod & disegno).sum(), (mod | disegno).sum()
        esito[vista] = round(100.0 * inter / max(unione, 1), 1)
        base = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB")).astype(float)
        out = 0.35 * base + 0.65 * 255
        out[mod & ~disegno] = (235, 60, 60)
        out[disegno & ~mod] = (60, 90, 235)
        scuro = np.asarray(im.crop((x0, y0, x1, y1))) < 128
        out[scuro] = out[scuro] * 0.35
        img = Image.fromarray(out.astype(np.uint8))
        if img.width < 1000:
            k = 1000 / img.width
            img = img.resize((1000, int(img.height * k)), Image.LANCZOS)
        ImageDraw.Draw(img).text((8, 8), f"{vista}: {esito[vista]}%", fill=(0, 0, 0), font=font(22))
        img.save(f"{pref}_{vista}.png")
    foglio(f"{pref}_tutte.png", 2, *[f"{pref}_{v}.png" for v in T["viste"]])
    print(esito)
    return esito


# ---- linee col lazo ---------------------------------------------------------------------------------------
def cammino(costo, a, b):
    H, W = costo.shape
    dist = np.full((H, W), np.inf)
    prec = np.full((H, W, 2), -1, dtype=np.int32)
    dist[a] = 0
    coda = [(0.0, a)]
    passi = [(-1, -1, 1.414), (-1, 0, 1), (-1, 1, 1.414), (0, -1, 1), (0, 1, 1), (1, -1, 1.414), (1, 0, 1),
             (1, 1, 1.414)]
    while coda:
        d, (r, c) = heapq.heappop(coda)
        if (r, c) == b:
            break
        if d > dist[r, c]:
            continue
        for dr, dc, w in passi:
            rr, cc = r + dr, c + dc
            if 0 <= rr < H and 0 <= cc < W:
                nd = d + w * costo[rr, cc]
                if nd < dist[rr, cc]:
                    dist[rr, cc] = nd
                    prec[rr, cc] = (r, c)
                    heapq.heappush(coda, (nd, (rr, cc)))
    p = [b]
    while p[-1] != a:
        r, c = prec[p[-1]]
        if r < 0:
            raise RuntimeError("percorso non trovato")
        p.append((int(r), int(c)))
    return p[::-1]


def rdp(p, eps):
    if len(p) < 3:
        return p
    a, b = np.array(p[0], float), np.array(p[-1], float)
    d = b - a
    L = math.hypot(*d)
    q = np.array(p, float)
    if L < eps:  # linea chiusa (fari, vetri): si spezza nel punto più lontano dall'inizio
        dist = np.hypot(q[:, 0] - a[0], q[:, 1] - a[1])
    else:
        dist = np.abs(d[0] * (q[:, 1] - a[1]) - d[1] * (q[:, 0] - a[0])) / L
    i = int(np.argmax(dist))
    if dist[i] > eps:
        return rdp(p[:i + 1], eps)[:-1] + rdp(p[i:], eps)
    return [p[0], p[-1]]


def aggancia(g, p, r=7):
    x, y = int(round(p[0])), int(round(p[1]))
    sub = g[y - r:y + r + 1, x - r:x + r + 1].astype(float)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    i = np.unravel_index(np.argmin(sub + 4.0 * np.hypot(xx, yy)), sub.shape)
    return x + int(xx[i]), y + int(yy[i])


def lazo(g, punti, margine=30):
    punti = [aggancia(g, p) for p in punti]
    out = []
    for (x0, y0), (x1, y1) in zip(punti, punti[1:]):
        bx0, by0 = max(0, min(x0, x1) - margine), max(0, min(y0, y1) - margine)
        bx1, by1 = max(x0, x1) + margine + 1, max(y0, y1) + margine + 1
        sub = g[by0:by1, bx0:bx1].astype(float)
        p = cammino(1.0 + 40.0 * (sub / 255.0) ** 2, (y0 - by0, x0 - bx0), (y1 - by0, x1 - bx0))
        p = [(c + bx0, r + by0) for r, c in p]
        out += p if not out else p[1:]
    return rdp(out, 0.7)


def linee(src, tj, gj, out, controllo=None):
    T = json.load(open(tj))
    G = json.load(open(gj))
    g = np.asarray(Image.open(src).convert("L"))
    res = {}
    for nome, L in G.items():
        V = T["viste"][L["vista"]]
        p = lazo(g, L["punti"])
        res[nome] = {"vista": L["vista"], "punti": [[round(c, 4) for c in a_metri(V, x, y)] for x, y in p]}
    json.dump(res, open(out, "w"))
    if controllo:
        sovrapponi(src, tj, out, controllo, guide=G)
    print(len(res), "linee")


# ---- sovrapporre linee in metri -----------------------------------------------------------------------------
def disegna(im, V, linee, out, guide=None, largo=1800):
    x0, y0, x1, y1 = V["box"]
    c = im.convert("RGB").crop((x0, y0, x1, y1))
    d = ImageDraw.Draw(c)
    f = font(16)
    for i, (nome, pts) in enumerate(linee.items()):
        col = COLORI[i % len(COLORI)]
        q = [(a_pixel(V, u, v)[0] - x0, a_pixel(V, u, v)[1] - y0) for u, v in pts]
        if len(q) > 1:
            d.line(q, fill=col, width=3)
            m = q[len(q) // 2]
            d.text((m[0] + 6, m[1] - 20), nome, fill=col, font=f)
        for gx, gy in (guide or {}).get(nome, []):
            d.ellipse([gx - x0 - 6, gy - y0 - 6, gx - x0 + 6, gy - y0 + 6], outline=col, width=2)
    k = min(1.0, largo / c.width)
    c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS).save(out)


def sovrapponi(src, tj, lj, pref, guide=None):
    T = json.load(open(tj))
    L = json.load(open(lj))
    im = Image.open(src)
    per_vista = {}
    for nome, l in L.items():
        if isinstance(l, dict) and "vista" in l:
            per_vista.setdefault(l["vista"], {})[nome] = l["punti"]
    for vista, lin in per_vista.items():
        g = {n: guide[n]["punti"] for n in lin if guide and n in guide}
        disegna(im, T["viste"][vista], lin, f"{pref}_{vista}.png", g)


# ---- vetri e zone bianche chiuse ------------------------------------------------------------------------------
def _convesso(pts):
    def mezzo(P):
        h = []
        for q in P:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    pts = sorted(set(pts))
    return mezzo(pts)[:-1] + mezzo(pts[::-1])[:-1]


def _bordo(m):
    """Bordo di una zona (maschera) riga per riga: su a sinistra, giù a destra."""
    sx, dx = [], []
    for r in np.nonzero(m.any(1))[0]:
        c = np.nonzero(m[r])[0]
        sx.append((c[0] - 0.5, float(r)))
        dx.append((c[-1] + 0.5, float(r)))
    return sx + dx[::-1]


def vetri(src, tj, sj, out, controllo=None):
    from collections import deque
    T = json.load(open(tj))
    S = json.load(open(sj))
    a = np.asarray(Image.open(src).convert("RGB")).astype(int)
    bianco = a.min(2) > T.get("soglia", 200)
    res = {}
    for nome, seme in S.items():
        vista = seme[0]
        if isinstance(seme[1], (list, tuple)):         # più semi: vetro spezzato in più zone dal tratto
            semi, concava = [(int(x), int(y)) for x, y in seme[1]], len(seme) > 2 and bool(seme[2])
        else:
            semi, concava = [(int(seme[1]), int(seme[2]))], len(seme) > 3 and bool(seme[3])
        V = T["viste"][vista]
        x0, y0, x1, y1 = V["box"]
        vis = np.zeros(bianco.shape, bool)
        for sx, sy in semi:
            if not bianco[sy, sx]:
                raise SystemExit(f"{nome}: il seme ({sx}, {sy}) non è su una zona bianca")
            if vis[sy, sx]:
                continue
            prima = vis.copy()
            coda = deque([(sy, sx)])
            vis[sy, sx] = True
            while coda:
                r, c = coda.popleft()
                for rr, cc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if y0 <= rr < y1 and x0 <= cc < x1 and not vis[rr, cc] and bianco[rr, cc]:
                        vis[rr, cc] = True
                        coda.append((rr, cc))
            if len(semi) > 1:                          # una riga per seme: si vede subito quello finito fuori
                rr, cc = np.nonzero(vis & ~prima)
                print(f"  seme ({sx}, {sy}): {len(rr)} px, x {cc.min()}..{cc.max()}, y {rr.min()}..{rr.max()}")
        if vis[y0, x0:x1].any() or vis[y1 - 1, x0:x1].any() or vis[y0:y1, x0].any() or vis[y0:y1, x1 - 1].any():
            raise SystemExit(f"{nome}: la zona esce dal riquadro della vista (il seme è sullo sfondo, o il vetro "
                             "non è chiuso dal tratto: abbassa \"soglia\" nella tavola)")
        if concava:
            poli = _bordo(vis)
        else:
            rr, cc = np.nonzero(vis)
            poli = _convesso([(c + dc, r + dr) for r, c in zip(rr.tolist(), cc.tolist())
                              for dc in (-0.5, 0.5) for dr in (-0.5, 0.5)])
        poli = rdp(poli + [poli[0]], 0.8)[:-1]
        punti = [[round(c, 4) for c in a_metri(V, x, y)] for x, y in poli]
        res[nome] = {"vista": vista, "pixel": int(vis.sum()), "punti": punti}
        q = np.array(punti)
        print(f"{nome}: {vista}, {len(q)} punti, u {q[:, 0].min():.3f}..{q[:, 0].max():.3f}, "
              f"v {q[:, 1].min():.3f}..{q[:, 1].max():.3f}")
    json.dump(res, open(out, "w"))
    if controllo:
        chiuse = {n: {"vista": v["vista"], "punti": v["punti"] + v["punti"][:1]} for n, v in res.items()}
        json.dump(chiuse, open(out + ".tmp", "w"))
        sovrapponi(src, tj, out + ".tmp", controllo)
        import os
        os.remove(out + ".tmp")


def raccogli(tj, cj, lj, vj, out, mj=None):
    T = json.load(open(tj))
    r4 = lambda pts: [[round(a, 4), round(b, 4)] for a, b in pts]
    D = {"fonte": T.get("fonte", ""),
         "nota": "Misure lette con Tools/tavola_disegno.py dal disegno (che resta fuori dal repo). Metri: y verso la "
                 "coda, z in alto, x a sinistra; 'mezza' = mezza larghezza da sopra; fronte e dietro = [(z, mezza "
                 "larghezza)]; linee e vetri nelle coordinate della loro vista (fianco y z, sopra y x, fronte e "
                 "dietro x z).",
         "contorni": {k: r4(v) for k, v in json.load(open(cj)).items() if isinstance(v, list)},
         "linee": {k: {"vista": v["vista"], "punti": r4(v["punti"])} for k, v in json.load(open(lj)).items()},
         "vetri": {k: {"vista": v["vista"], "punti": r4(v["punti"])} for k, v in json.load(open(vj)).items()}}
    if mj:
        D.update(json.load(open(mj)))
    json.dump(D, open(out, "w"), ensure_ascii=False)
    print(f"{out}: {sum(len(v) for v in D['contorni'].values())} punti di contorno, {len(D['linee'])} linee, "
          f"{len(D['vetri'])} vetri" + (f", misure: {', '.join(json.load(open(mj)))}" if mj else ""))


def foglio(out, colonne, *immagini, largo=1000):
    colonne = int(colonne)
    ims = [Image.open(f).convert("RGB") for f in immagini]
    ims = [im.resize((largo, int(im.height * largo / im.width)), Image.LANCZOS) for im in ims]
    righe = [ims[i:i + colonne] for i in range(0, len(ims), colonne)]
    alt = [max(im.height for im in r) for r in righe]
    f = Image.new("RGB", (largo * colonne, sum(alt)), "white")
    y = 0
    for r, h in zip(righe, alt):
        for i, im in enumerate(r):
            f.paste(im, (i * largo, y))
        y += h
    f.save(out)
    print(out, f.size)


if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2:]
    if cmd == "griglia":
        griglia(*arg[:4], *[float(a) for a in arg[4:]])
    elif cmd == "metri":
        metri(*arg[:4], *[float(a) for a in arg[4:]])
    elif cmd == "contorni":
        contorni(*arg)
    elif cmd == "linee":
        linee(*arg)
    elif cmd == "sovrapponi":
        sovrapponi(*arg)
    elif cmd == "confronta":
        confronta(*arg)
    elif cmd == "vetri":
        vetri(*arg)
    elif cmd == "raccogli":
        raccogli(*arg)
    elif cmd == "foglio":
        foglio(*arg)
    else:
        print(__doc__)
