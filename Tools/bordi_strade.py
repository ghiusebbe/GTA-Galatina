#!/usr/bin/env python3
"""
Che cosa c'è ai lati delle strade fra i paesi: muretto a secco, guard rail o niente (si esce nei campi).

    python3 Tools/bordi_strade.py                        # scrive "bordi" in Resources/Salento/strade.json
    python3 Tools/bordi_strade.py --mappa <uscita.png>   # disegna anche la mappa di controllo (pillow)

Da rilanciare dopo genera_minimappa.py (che riscrive strade.json) e genera_rilievo.py. Rilanciarlo dà lo stesso risultato.

  bordi: [lato, tipo, da, a, ...]  lato -1 = sinistra, 1 = destra nel verso dei punti; tipo 1 = muretto, 2 = guard rail;
                                   da, a = metri dall'inizio del tratto. Dove non c'è niente il bordo è libero.

Regole:
  - prima di tutto quelli veri: Tools/sorgenti/bordi_veri.json (Tools/bordi_veri.py, da OpenStreetMap e dalla carta della
    Regione) dice lato e posizione lungo la strada vera, qui riportati in proporzione. Le mappe però ne segnano solo una
    parte, quindi il resto si completa con le regole qui sotto.
  - guard rail solo dove serve: lato esterno delle curve strette prese in velocità, scarpate, strada a picco sul mare,
    ingresso dei cavalcavia. Mai sulle sterrate. Le superstrade hanno già il loro (Superstrada.cs).
  - guard rail a tratti anche sulle statali (RAIL_IN_PIU).
  - muretto senza un ritmo: la strada attraversa zone murate più o meno fitte, a volte da un lato solo, e zone di campi; pezzi da 8 a 300 m, varchi per entrare nei campi, buchi lunghi. In media la quota di bordo murato è
    MURETTI, oppure il campo "muretti" (0-1) della strada in world.json. Con 0 la strada resta tutta aperta.
  - niente vicino a incroci, paesi, luoghi e mare, né dove la strada attraversa il confine della mappa (lì c'è il cantiere).
  - varchi voluti: "varchi" della strada in world.json = [lat, lon, metri, ...]. Il punto è quello a cui si scende (una spiaggia): il
    bordo si apre lì davanti, dal suo lato, per tanti metri (almeno 13: i buchi più corti si richiudono).
"""
import json
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from proiezione import Proiezione  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
MURETTI = {"statale": 0.15, "litoranea": 0.45, "sterrata": 0.65, "provinciale": 0.6}   # quota di bordo con muretto
RAIL_IN_PIU = {"statale": 0.25}   # quota di bordo con guard rail anche dove non è obbligatorio
MURETTO, RAIL = 1, 2
PASSO = 5.0                   # m fra un controllo e l'altro lungo la strada
FUORI = {MURETTO: 2.5, RAIL: 1.3}   # m dal bordo dell'asfalto (gli stessi di CountrysideGenerator.cs e Superstrada.cs)
CURVA = 130.0                 # m: raggio sotto il quale la curva vuole il guard rail all'esterno
SALTO = 2.2                   # m di dislivello nei 14 m oltre il bordo: è una scarpata
MIN_RAIL, UNISCI = 30.0, 35.0   # guard rail più corti si allungano, buchi più corti si chiudono


class Rilievo:
    """Quote di rilievo.bytes, come Rilievo.Quota nel gioco (qui bilineare: basta per trovare le scarpate)."""
    def __init__(self):
        b = open(os.path.join(RES, "rilievo.bytes"), "rb").read()
        assert b[:4] == b"RLV1"
        self.nx, self.nz, self.x0, self.z0, self.c = struct.unpack("<iifff", b[4:24])
        self.h = memoryview(b[24:24 + self.nx * self.nz * 2]).cast("h")

    def __call__(self, x, z):
        gx, gz = (x - self.x0) / self.c, (z - self.z0) / self.c
        ix, iz = min(max(int(gx), 0), self.nx - 2), min(max(int(gz), 0), self.nz - 2)
        fx, fz, i = min(max(gx - ix, 0), 1), min(max(gz - iz, 0), 1), iz * self.nx + ix
        h = self.h
        return max(0.0, ((h[i] * (1 - fx) + h[i + 1] * fx) * (1 - fz) + (h[i + self.nx] * (1 - fx) + h[i + self.nx + 1] * fx) * fz) / 100)


def coppie(p):
    return list(zip(p[::2], p[1::2]))


def campiona(pts, passo=PASSO):
    """[(x, z, dx, dz, s)] ogni 'passo' metri circa."""
    out, s = [], 0.0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az)
        if L < 1e-6:
            continue
        n = max(1, round(L / passo))
        out += [(ax + (bx - ax) * (k + .5) / n, az + (bz - az) * (k + .5) / n, (bx - ax) / L, (bz - az) / L, s + L * (k + .5) / n) for k in range(n)]
        s += L
    return out, s


def curva(camp, i, braccio=5):
    """Raggio con segno nel punto i (positivo = gira a sinistra), dalla svolta sui 50 m attorno."""
    a, b = camp[max(0, i - braccio)], camp[min(len(camp) - 1, i + braccio)]
    ang = math.atan2(a[2] * b[3] - a[3] * b[2], a[2] * b[2] + a[3] * b[3])
    return (b[4] - a[4]) / ang if abs(ang) > 1e-3 else 1e9


def dentro(p, poly):
    ok = False
    for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
        if (az > p[1]) != (bz > p[1]) and p[0] < (bx - ax) * (p[1] - az) / (bz - az) + ax:
            ok = not ok
    return ok


def tratti(si, camp, passo_min, unisci):
    """Dai punti segnati agli intervalli [da, a] in metri: chiude i buchi corti e allunga i pezzi corti."""
    out = []
    for i, ok in enumerate(si):
        if ok:
            s = camp[i][4]
            if out and s - out[-1][1] <= unisci:
                out[-1][1] = s
            else:
                out.append([s, s])
    for t in out:
        manca = max(PASSO, passo_min - (t[1] - t[0])) / 2
        t[0], t[1] = t[0] - manca, t[1] + manca
    return out


def togli(intervalli, buchi):
    """Gli intervalli senza le parti che cadono nei buchi (tutti [da, a])."""
    for x, y in buchi:
        nuovi = []
        for a, b in intervalli:
            if y <= a or x >= b:
                nuovi.append([a, b])
                continue
            if a < x:
                nuovi.append([a, x])
            if b > y:
                nuovi.append([y, b])
        intervalli = nuovi
    return intervalli


class Mondo:
    def __init__(self):
        self.w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
        self.g = Proiezione(self.w).gioco
        self.strade = json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))
        self.veri = json.load(open(os.path.join(QUI, "sorgenti", "bordi_veri.json"), encoding="utf-8"))
        self.tappe, viste = {}, set()       # coppie di paesi di ogni strada; quelle in comune fra due strade il gioco le fa una volta
        for r in self.w["roads"]:
            if r["kind"] not in ("ferrovia", "superstrada"):
                self.tappe[r["id"]] = [t for t in zip(r["towns"], r["towns"][1:]) if frozenset(t) not in viste]
                viste |= {frozenset(t) for t in self.tappe[r["id"]]}
        self.q = Rilievo()
        self.aperti = set()                # varchi voluti già trovati lungo una strada
        self.dati = {r["id"]: r for r in self.w["roads"]}
        self.centri = {t["id"]: (*self.g(t["lat"], t["lon"]), t["radius"]) for t in self.w["towns"]}
        self.cerchi = [(self.centri[t["id"]][0] + a, self.centri[t["id"]][1] + b, r) for t in self.w["towns"] for a, b, r in zona.cerchi(t)]
        self.costa = [self.g(c["lat"], c["lon"]) for c in self.w["coastline"]]
        cos0 = math.cos(math.radians(self.w["origin"]["lat"]))
        citta = {t["id"]: t for t in self.w["towns"]}
        self.luoghi = []
        for p in self.w["pois"]:
            ox, oz = p.get("offset", {}).get("x", 0), p.get("offset", {}).get("y", 0)
            if p.get("town"):
                cx, cz, _ = self.centri[p["town"]]
                if p.get("lat"):
                    ox += (p["lon"] - citta[p["town"]]["lon"]) * 111320 * cos0
                    oz += (p["lat"] - citta[p["town"]]["lat"]) * 110574
            else:
                cx, cz = self.g(p["lat"], p["lon"])
            raggio = p.get("clearRadius", 0)
            if p["id"] in {r.get("luogo") for r in self.w["roads"]}:    # una stradina ci passa accanto: 32 m aperti, per accostare
                raggio = max(raggio, 18)
            self.luoghi.append((cx + ox, cz + oz, raggio))
        # griglia dei punti delle strade, per trovare gli incroci
        self.punti = {}
        for i, r in enumerate(self.strade["roads"]):
            for x, z, *_ in campiona(coppie(r["points"]), 8.0)[0]:
                self.punti.setdefault((int(x // 40), int(z // 40)), []).append((x, z, i))
        self.riva, self.celle = {}, {}
        for (ax, az), (bx, bz) in zip(self.costa, self.costa[1:] + self.costa[:1]):
            n = max(1, int(math.hypot(bx - ax, bz - az) // 20))
            for k in range(n):
                x, z = ax + (bx - ax) * k / n, az + (bz - az) * k / n
                self.riva.setdefault((int(x // 40), int(z // 40)), []).append((x, z))
        # quadretti da 30 m a meno di 60-90 m dal confine della mappa: il cartellone del cantiere sta 13 m prima, e la linea va a zig
        # zag di altri 13. Un parallelo in gioco è una curva: si segue a passi corti
        c = self.w.get("confine", [])
        linea = [self.g(a["lat"] + (b["lat"] - a["lat"]) * k / 900, a["lon"] + (b["lon"] - a["lon"]) * k / 900) for a, b in zip(c, c[1:]) for k in range(901)]
        self.cantiere = {(int(x // 30) + u, int(z // 30) + v) for x, z in linea for u in range(-2, 3) for v in range(-2, 3)}

    def larga(self, r):
        return 6.0 if r.get("tipo") == "rampa" else 9.0 if r.get("tipo") == "raccordo" else self.dati[r["id"]]["width"]

    def altra_strada(self, x, z, i, m):
        """C'è un'altra strada (o i binari) entro m metri?"""
        a, b = int(x // 40), int(z // 40)
        return any(j != i and math.hypot(px - x, pz - z) < m for u in (-1, 0, 1) for v in (-1, 0, 1) for px, pz, j in self.punti.get((a + u, b + v), ()))

    def vicino_mare(self, x, z, m):
        a, b = int(x // 40), int(z // 40)
        return any(math.hypot(px - x, pz - z) < m for u in (-1, 0, 1) for v in (-1, 0, 1) for px, pz in self.riva.get((a + u, b + v), ()))

    def terra(self, x, z):
        """Sulla terra? Lontano dalla riva la risposta vale per tutta la cella da 40 m."""
        a, b = int(x // 40), int(z // 40)
        if any((a + u, b + v) in self.riva for u in (-1, 0, 1) for v in (-1, 0, 1)):
            return dentro((x, z), self.costa)
        if (a, b) not in self.celle:
            self.celle[a, b] = dentro((a * 40 + 20, b * 40 + 20), self.costa)
        return self.celle[a, b]

    def libero(self, x, z):
        """Lontano da paesi, luoghi e confine della mappa."""
        return ((int(x // 30), int(z // 30)) not in self.cantiere
                and all(math.hypot(x - cx, z - cz) > R + 10 for cx, cz, R in self.cerchi)
                and all(math.hypot(x - cx, z - cz) > R + 14 for cx, cz, R in self.luoghi))


def muri_a_caso(rng, lunga, quota):
    """Dove mettere i muretti, per i due lati: {-1: [[da, a], ...], 1: [...]}. Zone aperte e zone murate, senza ritmo."""
    out = {-1: [], 1: []}
    vuote = 0.5 * (1 - quota) ** 1.5                                    # quante zone sono tutte campi aperti
    resta = (1 - vuote) * (quota + (1 - quota) * 0.55)                  # tolte quelle e i lati saltati: così la quota torna
    s = -rng.uniform(0, 400)
    while quota > 0 and s < lunga:
        fine = s + min(1500, rng.lognormvariate(6.0, 0.6))              # zona: di solito 200-800 m
        aperta = rng.random() < vuote
        lati = [1.0, 1.0] if rng.random() < quota else rng.sample([1.0, rng.choice((0.0, 0.0, 0.3))], 2)
        for lato, k in zip((-1, 1), lati):
            fitto = 0 if aperta else min(0.95, k * quota / resta * rng.uniform(0.6, 1.4))
            t = s
            while fitto > 0.02 and t < fine:
                t += rng.expovariate(1) * 75 * (1 - fitto) / fitto      # campo aperto
                for _ in range(rng.choice((1, 1, 1, 2, 3))):            # uno o più pezzi, con in mezzo solo un varco
                    L = min(300, max(8, rng.lognormvariate(3.6, 0.8)))
                    if t < fine:
                        out[lato].append([t, t + L])
                    t += L + rng.uniform(3.5, 8)
        s = fine
    return {k: togli(sorted(v), [[-1e9, 0], [lunga, 1e9]]) for k, v in out.items()}


def veri(m, i, lunga):
    """Muretti e guard rail veri di questo tratto, in metri del gioco: {(lato, tipo): [[da, a], ...]}."""
    r, out = m.strade["roads"][i], {(l, t): [] for l in (-1, 1) for t in (MURETTO, RAIL)}
    if r.get("tipo") or m.dati[r["id"]]["kind"] in ("sterrata", "superstrada", "ferrovia") or "da" in m.dati[r["id"]]:   # le stradine: solo regole
        return out
    fratelli = [k for k, x in enumerate(m.strade["roads"]) if x["id"] == r["id"] and not x.get("tipo")]
    tappe = m.tappe[r["id"]]
    assert len(fratelli) == len(tappe), r["id"]             # un tratto per ogni coppia di paesi, nello stesso ordine
    v = m.veri["|".join((r["id"], *tappe[fratelli.index(i)]))]
    scala = lunga / v["lunga"]
    for lato, tipo, da, a in zip(*[iter(v["bordi"])] * 4):
        lista, da, a = out[lato, tipo], da * scala, a * scala
        if a - da < 8:                                      # la strada del gioco è più corta: sotto gli 8 m non si vedrebbe
            da, a = (da + a) / 2 - 4, (da + a) / 2 + 4
        if lista and da - lista[-1][1] < 4:
            lista[-1][1] = max(a, lista[-1][1])
        else:
            lista.append([da, a])
    return out


def varchi(m, i, camp):
    """[(lato, da, a)] dei varchi voluti che cadono su questo tratto di strada."""
    out = []
    for la, lo, metri in zip(*[iter(m.dati[m.strade["roads"][i]["id"]].get("varchi", []))] * 3):
        x, z = m.g(la, lo)
        c = min(camp, key=lambda c: math.hypot(c[0] - x, c[1] - z))
        if math.hypot(c[0] - x, c[1] - z) < 60:                 # se no è su un altro tratto della stessa strada
            assert metri >= 13, (la, lo, metri)
            out.append((1 if (x - c[0]) * c[3] - (z - c[1]) * c[2] > 0 else -1, c[4] - metri / 2, c[4] + metri / 2))
            m.aperti.add((la, lo))
    return out


def bordi(m, i):
    r = m.strade["roads"][i]
    d = m.dati[r["id"]]
    kind = "provinciale" if r.get("tipo") == "raccordo" else d["kind"]
    if r["id"] == "ferrovia" or r.get("tipo") == "rampa" or kind == "superstrada":
        return []
    pts, mezza = coppie(r["points"]), m.larga(r) / 2
    camp, lunga = campiona(pts)
    rng = random.Random(f"{r['id']} {i} bordi")
    quota = d.get("muretti", MURETTI.get(kind, MURETTI["provinciale"]))
    # i cavalcavia hanno i loro muri: la salita è lunga al massimo 100 m più mezza luce (Superstrada.Salita)
    ponti = [(s, h + max(0.0, min(100.0, min(s, lunga - s) - h - 2))) for s, h in coppie(r.get("ponti", []))]
    dai_ponti = [[s - l, s + l] for s, l in ponti]
    noti = veri(m, i, lunga)
    aperti = varchi(m, i, camp)
    quanto = lambda tipo: sum(b - a for l in (-1, 1) for a, b in noti[l, tipo]) / 2 / lunga
    fuori = []
    caso = muri_a_caso(rng, lunga, max(0, quota - quanto(MURETTO)))
    rail_caso = muri_a_caso(rng, lunga, max(0, RAIL_IN_PIU.get(kind, 0) - quanto(RAIL)))
    for lato in (-1, 1):
        def punto(c, dist):     # destra del verso di marcia = (dz, -dx), come 'side' nel gioco
            return c[0] + c[3] * dist * lato, c[1] - c[2] * dist * lato

        chiuso = []             # qui non va messo niente: incroci, paesi, luoghi, mare
        serve = []              # qui serve il guard rail
        for k, c in enumerate(camp):
            x, z = punto(c, mezza + 2.0)
            chiuso.append(m.altra_strada(x, z, i, 9.0 + mezza) or not m.libero(x, z) or not m.terra(x, z))
            if kind == "sterrata":
                serve.append(False)
                continue
            R = curva(camp, k)
            esterna = abs(R) < CURVA and (R > 0) == (lato > 0)      # gira a sinistra: l'esterno è a destra
            qui = m.q(*punto(c, mezza + 1.0))
            scarpata = qui - min(m.q(*punto(c, mezza + 8)), m.q(*punto(c, mezza + 14))) > SALTO
            mare = kind == "litoranea" and m.vicino_mare(*punto(c, mezza + 25), 30.0)
            serve.append(esterna or scarpata or mare)
        rail = tratti([a and not b for a, b in zip(serve, chiuso)], camp, MIN_RAIL, UNISCI)
        if kind != "sterrata":      # 24 m prima e dopo ogni cavalcavia: accompagna l'auto fra i muri del ponte
            rail += [t for a, b in dai_ponti for t in ([a - 24, a], [b, b + 24])]
        muri_veri = [[a - 4, b + 4] for a, b in noti[lato, MURETTO]]
        rail += [t for t in togli(rail_caso[lato], muri_veri) if t[1] - t[0] > MIN_RAIL]
        rail += [[min(a, (a + b) / 2 - 8), max(b, (a + b) / 2 + 8)] for a, b in noti[lato, RAIL]]
        buchi = [[c[4] - PASSO, c[4] + PASSO] for c, no in zip(camp, chiuso) if no] + dai_ponti + [[-1e9, 0], [lunga, 1e9]]
        buchi += [[a, b] for l, a, b in aperti if l == lato]
        rail = [t for t in togli(sorted(rail), buchi) if t[1] - t[0] >= 12]
        rail.sort()
        uniti = []
        for t in rail:
            if uniti and t[0] <= uniti[-1][1] + 12:
                uniti[-1][1] = max(uniti[-1][1], t[1])
            else:
                uniti.append(list(t))
        muri = []
        niente = buchi + [[a - 6, b + 6] for a, b in uniti]
        for t in sorted(togli(noti[lato, MURETTO], niente) + togli(caso[lato], niente + muri_veri)):    # niente sovrapposizioni
            if muri and t[0] < muri[-1][1] + 3:
                t[0] = muri[-1][1] + 3
            if t[1] - t[0] >= 6:
                muri.append(t)
        for tipo, lista in ((MURETTO, muri), (RAIL, uniti)):
            for a, b in sorted(lista):
                fuori += [lato, tipo, round(a, 1), round(b, 1)]
    return fuori


def mappa(m, uscita):
    from PIL import Image, ImageDraw, ImageFont
    xs, zs = zip(*m.costa)
    x0, z1, N = min(xs) - 200, max(zs) + 200, 2400
    k = N / (max(max(xs) - min(xs), max(zs) - min(zs)) + 400)
    px = lambda x, z: ((x - x0) * k, (z1 - z) * k)
    im = Image.new("RGB", (N, N), (176, 208, 222))
    dr = ImageDraw.Draw(im)
    dr.polygon([px(*c) for c in m.costa], fill=(236, 226, 200))
    for cx, cz, R in m.cerchi:
        dr.ellipse((*px(cx - R, cz + R), *px(cx + R, cz - R)), fill=(214, 204, 188))
    for r in m.strade["roads"]:
        doppia = m.dati[r["id"]]["kind"] == "superstrada" and not r.get("tipo")      # hanno già il loro guard rail
        dr.line([px(*p) for p in coppie(r["points"])], fill=(214, 24, 40) if doppia else (130, 130, 136) if r["id"] != "ferrovia" else (200, 190, 176), width=7 if doppia else 2)
    for r in m.strade["roads"]:
        b, mezza = r.get("bordi", []), m.larga(r) / 2
        camp = campiona(coppie(r["points"]))[0]
        for lato, tipo, da, a in zip(b[::4], b[1::4], b[2::4], b[3::4]):
            l = [px(c[0] + c[3] * lato * (mezza + 18), c[1] - c[2] * lato * (mezza + 18)) for c in camp if da <= c[4] <= a]
            if len(l) > 1:
                dr.line(l, fill=(150, 84, 30) if tipo == MURETTO else (214, 24, 40), width=5)
    f = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    for t in m.w["towns"]:
        dr.text(px(*m.centri[t["id"]][:2]), t["name"], font=f, fill=(40, 40, 50), anchor="mm", stroke_width=3, stroke_fill=(250, 246, 236))
    for j, (testo, col) in enumerate((("muretto a secco", (150, 84, 30)), ("guard rail", (214, 24, 40)), ("bordo libero", (130, 130, 136)))):
        dr.line((40, N - 170 + j * 48, 110, N - 170 + j * 48), fill=col, width=10)
        dr.text((126, N - 170 + j * 48), testo, font=f, fill=(40, 40, 50), anchor="lm")
    im.save(uscita)


def _verifica():
    assert togli([[0, 100]], [[20, 30], [90, 120]]) == [[0, 20], [30, 90]]
    giro = [(100 * math.cos(a / 10), 100 * math.sin(a / 10)) for a in range(16)]     # antiorario: gira a sinistra
    camp, _ = campiona(giro)
    assert 85 < curva(camp, len(camp) // 2) < 115
    assert curva(campiona([(0, 0), (0, 200)])[0], 10) > 1e6
    for q in (0.25, 0.6):                                    # su una strada lunghissima la quota deve tornare
        for v in muri_a_caso(random.Random(1), 400000, q).values():
            assert abs(sum(b - a for a, b in v) / 400000 - q) < 0.12, (q, sum(b - a for a, b in v) / 400000)


def main():
    _verifica()
    m = Mondo()
    tot = {}
    for i, r in enumerate(m.strade["roads"]):
        r.pop("bordi", None)
        b = bordi(m, i)
        if b:
            r["bordi"] = b
        kind = m.dati[r["id"]]["kind"]
        if r["id"] == "ferrovia" or r.get("tipo") or kind == "superstrada":
            continue
        t = tot.setdefault(r["id"], [kind, 0.0, 0.0, 0.0])
        t[1] += 2 * campiona(coppie(r["points"]))[1]
        for tipo, da, a in zip(b[1::4], b[2::4], b[3::4]):
            t[1 + tipo] += a - da
    for d in m.w["roads"]:
        for la, lo in zip(d.get("varchi", [])[::3], d.get("varchi", [])[1::3]):
            if (la, lo) not in m.aperti:
                print(f"ATTENZIONE: {d['id']}, varco in {la}, {lo}: la strada passa a più di 60 m")
    json.dump(m.strade, open(os.path.join(RES, "strade.json"), "w", encoding="utf-8"), separators=(",", ":"))
    for k, (kind, L, mu, ra) in tot.items():
        print(f"  {k:22} {kind:12} {L / 2000:5.1f} km   muretto {100 * mu / L:3.0f}%   guard rail {100 * ra / L:3.0f}%   libero {100 - 100 * (mu + ra) / L:3.0f}%")
    L, mu, ra = (sum(t[j] for t in tot.values()) for j in (1, 2, 3))
    print(f"  in tutto: muretto {mu / 1000:.1f} km, guard rail {ra / 1000:.1f} km, bordo libero {100 - 100 * (mu + ra) / L:.0f}%")
    if "--mappa" in sys.argv:
        mappa(m, sys.argv[sys.argv.index("--mappa") + 1])


if __name__ == "__main__":
    main()
