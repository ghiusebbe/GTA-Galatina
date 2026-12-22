"""
Strade nuove fra i paesi, aggiunte a quelle già tracciate senza spostarle. Lo usa genera_minimappa.py: chi è in world.json
ma non ancora in strade.json passa di qui.

Il percorso va dall'uscita vera di un paese a quella dell'altro, gira attorno a case, luoghi e mare, taglia le altre strade
di traverso e sta lontano da svincoli, ponti e passaggi a livello che ci sono già. Le litoranee seguono la riva.
Dove incrocia:
  - una superstrada: cavalcavia ("ponti");
  - la ferrovia: passaggio a livello o cavalcavia, come l'incrocio vero più vicino;
  - un'altra strada: incrocio a raso, con un vertice in comune (così traffico e navigatore possono svoltare).
Con "svincolo": "<id superstrada>" la strada parte dalla bretella del primo paese, dall'altra parte della superstrada.
Con "bivio": "<id strada>", "bivioDopo": metri si stacca da una strada che esce dal primo paese, almeno a quei metri dal paese (serve dove
l'uscita più vicina sta in fondo a una scarpata, come a Castro).
Un paesino vero che nel gioco non c'è si può indicare in world.json con "passa": [lat, lon, ...] (solo strade a un tratto).

Stradine (o strade nuove qualsiasi): al posto delle tappe, "towns": [] e
  "da", "a": un paese (dalla sua uscita) o l'id di una strada (ci si stacca con un bivio, nel punto più comodo per proseguire;
             "verso": [lat, lon] dice dove, per "a"). Senza "a" la stradina finisce sull'ultimo punto di "passa" (una spiaggia).
  "passa":   [lat, lon, ...] dei paesini veri attraversati.
  "luogo":   id di un luogo a cui ci si accosta, a meno di 20 m: lì ci sono le missioni (che contano arrivati entro 20-30 m).
Queste scelgono anche le salite più dolci (rilievo.bytes). L'ordine conta: una stradina si stacca solo da strade scritte prima.

"esce": {"<paese>": "<pezzo del nome della via>|..."} fa uscire da quella via, quando da sola la strada ne sceglierebbe un'altra.

Se l'uscita del paese è già occupata, o la tappa è un luogo, ci si stacca con un bivio dalla strada che c'è.
"""
import heapq
import math
import os
import struct

import numpy as np
from PIL import Image, ImageDraw

from costa_osm import semplifica
from genera_rilievo import distanza

PX = 10.0          # m per pixel delle maschere
CELLA = 2          # pixel per cella della ricerca del percorso
PASSO = 15.0       # m fra i punti della curva
RIVA = 170.0       # m dal mare a cui corre una litoranea
ACCOSTO = 19.0     # m dal luogo a cui si accosta una stradina
RAGGIO = 45.0      # m: curve più strette si segnalano
TRENO = 135.0      # m: i binari si attraversano solo così lontano da una superstrada, se no la salita del cavalcavia ci finisce sopra


class Mappa:
    """Maschere del territorio: dove si può passare e quanto costa."""

    def __init__(self, m, raggiunti=()):
        self.m = m
        xs, zs = [p[0] for p in m.coast], [p[1] for p in m.coast]
        self.x0, self.z0 = min(xs) - 200, min(zs) - 200
        self.misura = (int((max(xs) - self.x0 + 200) / PX), int((max(zs) - self.z0 + 200) / PX))
        terra = Image.new("L", self.misura)
        ImageDraw.Draw(terra).polygon([self.px(p) for p in m.coast], fill=255)
        a = np.asarray(terra) > 0
        self.riva = distanza(a, PX, 1500.0)
        chiuso = Image.fromarray(np.where(self.riva < 45, 255, 0).astype(np.uint8))
        d = ImageDraw.Draw(chiuso)
        for x, z, r in m.tondi:                                  # paesi e luoghi con un modello
            self.tondo(d, (x, z), r + 15)
        for x, z in m.luoghi:                                    # luoghi fuori dai paesi: lì ci sono le missioni
            self.tondo(d, (x, z), 10 if (x, z) in raggiunti else 60)
        for x0, z0, im, _ in m.ostacoli:                         # case e muri appena fuori dal cerchio del paese (2 m per pixel)
            k = int(PX / 2)
            h, l = im.shape[0] // k * k, im.shape[1] // k * k
            piccola = im[:h, :l].reshape(h // k, k, l // k, k).any(axis=(1, 3))
            chiuso.paste(255, tuple(round(v) for v in self.px((x0, z0))), Image.fromarray(np.where(piccola, 255, 0).astype(np.uint8)))
        self.chiuso, self.fascia = chiuso, Image.new("L", self.misura)
        b = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento", "rilievo.bytes"), "rb").read()
        nx, nz, x0, z0, passo = struct.unpack("<iifff", b[4:24])
        h = np.frombuffer(b, "<i2", offset=24, count=nx * nz).reshape(nz, nx) / 100
        lato = PX * CELLA
        c = np.clip(((np.arange(self.misura[0] // CELLA) + 0.5) * lato + self.x0 - x0) / passo, 0, nx - 1).round().astype(int)
        i = np.clip(((np.arange(self.misura[1] // CELLA) + 0.5) * lato + self.z0 - z0) / passo, 0, nz - 1).round().astype(int)
        self.quote = h[np.ix_(i, c)]                             # una quota per cella della ricerca

    def px(self, p):
        return (p[0] - self.x0) / PX, (p[1] - self.z0) / PX

    def tondo(self, d, p, r):
        (x, z), r = self.px(p), r / PX
        d.ellipse((x - r, z - r, x + r, z + r), fill=255)

    def segna(self, s, kind):
        """Una strada già tracciata: accanto non si corre, e vicino a ponti, rampe e incroci non ci si passa."""
        m, line = self.m, s["line"]
        ImageDraw.Draw(self.fascia).line([self.px(p) for p in line], fill=255, width=int((90 if kind == "superstrada" else 70) / PX))
        d = ImageDraw.Draw(self.chiuso)
        if s.get("tipo") == "rampa":
            for p in line:
                self.tondo(d, p, 110)
        for luci, salita in ((s.get("ponti", []), 105), (s.get("rialzi", []), 125)):
            for c, mezza in zip(luci[::2], luci[1::2]):
                for k in range(int(c - mezza - salita), int(c + mezza + salita), 15):
                    if 0 < k < m.lunga(line):
                        self.tondo(d, m.punto(line, k)[0], 45)
        for x, z in zip(s.get("incroci", [])[::7], s.get("incroci", [])[1::7]):
            self.tondo(d, (x, z), 80)

    def pronta(self, litoranea):
        """Griglie per la ricerca: (chiuso, costo di ogni cella)."""
        self.no = np.asarray(self.chiuso) > 0
        accanto = np.asarray(self.fascia) > 0
        h, l = (v // CELLA * CELLA for v in self.no.shape)
        r, c = np.mgrid[0:h, 0:l] * PX
        # campagna più o meno comoda: la strada ci gira attorno e non viene dritta come un righello
        onda = np.sin(c / 310 + 1.3 * np.sin(r / 470)) * np.sin(r / 260 + 0.7 + 1.1 * np.sin(c / 390))
        costo = 1.25 + 0.25 * onda + 7.0 * accanto[:h, :l]
        if litoranea:
            costo += 1.6 * np.minimum(1, np.abs(self.riva[:h, :l] - RIVA) / 450)
        cella = lambda a, f: f(a[:h, :l].reshape(h // CELLA, CELLA, l // CELLA, CELLA), axis=(1, 3))
        return cella(self.no, np.any), cella(costo, np.mean)

    def bloccato(self, p):
        x, z = (int(v) for v in self.px(p))
        return not (0 <= z < self.no.shape[0] and 0 <= x < self.no.shape[1]) or bool(self.no[z, x])


def cerca(mappa, a, b, litoranea, salite=False):
    """A* da a a b; None se non si passa. Con salite=True costa di più salire e scendere oltre il 4%."""
    no, costo = mappa.pronta(litoranea)
    no, costo = no.tolist(), costo.tolist()
    lato = PX * CELLA
    q = mappa.quote.tolist() if salite else None
    cella = lambda p: (int((p[0] - mappa.x0) / lato), int((p[1] - mappa.z0) / lato))

    def libera(c0):                                              # l'uscita del paese può cadere accanto a un muro
        for r in range(10):
            giro = [(c0[0] + i, c0[1] + j) for i in range(-r, r + 1) for j in range(-r, r + 1) if max(abs(i), abs(j)) == r]
            giro = [c for c in giro if not no[c[1]][c[0]]]
            if giro:
                return min(giro, key=lambda c: math.dist(c, c0))
        return None

    s, g = libera(cella(a)), libera(cella(b))
    if not s or not g:
        return None
    coda, da, fatto = [(0.0, s)], {s: None}, {s: 0.0}
    mosse = [(i, j, math.hypot(i, j)) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) if math.gcd(i, j) == 1]
    chiuse = set()
    while coda:
        c = heapq.heappop(coda)[1]
        if c == g:
            break
        if c in chiuse:
            continue
        chiuse.add(c)
        for i, j, L in mosse:
            n = (c[0] + i, c[1] + j)
            if no[n[1]][n[0]] or L > 2 and no[c[1] + round(j / 2)][c[0] + round(i / 2)]:
                continue
            nc = fatto[c] + L * costo[n[1]][n[0]]
            if q:
                nc += 12 * L * max(0.0, abs(q[n[1]][n[0]] - q[c[1]][c[0]]) / (L * lato) - 0.04)
            if nc < fatto.get(n, 1e18):
                fatto[n], da[n] = nc, c
                heapq.heappush(coda, (nc + math.dist(n, g), n))
    if g not in da:
        return None
    via, c = [], g
    while c:
        via.append((mappa.x0 + (c[0] + 0.5) * lato, mappa.z0 + (c[1] + 0.5) * lato))
        c = da[c]
    return via[::-1]


def curva(mappa, m, line, rigida):
    """La linea come un righello elastico: resta vicina al percorso trovato ma senza spigoli, e i capi non si muovono."""
    tot = m.lunga(line)
    n = max(8, int(tot / PASSO) + 1)
    passo = tot / (n - 1)
    p0 = np.array([m.punto(line, tot * i / (n - 1))[0] for i in range(n)])
    D = np.diff(np.eye(n), 2, axis=0)
    peso = np.ones(n)
    peso[[0, 1, 2, -3, -2, -1]] = 1e6                            # si esce dritti dal paese
    for _ in range(14):
        p = np.linalg.solve(np.diag(peso) + rigida * D.T @ D, peso[:, None] * p0)
        male = [i for i in range(3, n - 3) if mappa.bloccato(p[i]) and not mappa.bloccato(p0[i])]
        if not male:
            break
        for i in male:
            peso[max(3, i - 3):min(n - 3, i + 4)] *= 1.6
    a, b, c = p[:-2], p[1:-1], p[2:]
    area = np.abs((b - a)[:, 0] * (c - b)[:, 1] - (b - a)[:, 1] * (c - b)[:, 0])
    raggi = passo ** 3 / np.maximum(area, 1e-6)
    return [line[0]] + [tuple(map(float, q)) for q in p[1:-1]] + [line[-1]], float(raggi.min()), b[raggi.argmin()]


def vertice(m, s, x, dove):
    """Mette il punto x (a 'dove' metri) fra i vertici della strada; se ce n'è già uno vicinissimo usa quello."""
    vicino = min(s["line"], key=lambda q: math.dist(q, x))
    if math.dist(vicino, x) < 2:
        return vicino
    fatto = 0.0
    for i, (a, b) in enumerate(zip(s["line"], s["line"][1:])):
        L = math.dist(a, b)
        if fatto + L >= dove:
            s["line"] = s["line"][:i + 1] + [x] + s["line"][i + 1:]
            return x
        fatto += L
    return vicino


def incrocio(m, a, b, sa, sb):
    """Vertice in comune fra due strade che si incrociano a raso."""
    x = tuple(round(v, 2) for v in m.punto(b["line"], sb)[0])
    y = vertice(m, b, x, sb)
    if vertice(m, a, y, sa) != y:                                # a aveva già un vertice lì accanto: lo si porta sull'incrocio
        i = min(range(len(a["line"])), key=lambda i: math.dist(a["line"][i], y))
        a["line"][i] = y


def bivio(mappa, m, tutte, capo, verso, da=80):
    """Da un capo di strada già occupato non se ne fa partire un'altra sopra: ci si stacca poco più avanti, con un bivio.
    Ritorna (punto sul bivio, primo punto della strada nuova, strada da cui ci si stacca) o None."""
    prove = []
    for s in tutte:
        for line in (s["line"], s["line"][::-1]):
            if math.dist(line[0], capo) > 2 or m.strade[s["id"]]["kind"] == "ferrovia" or s.get("tipo") == "rampa":
                continue
            for k in range(da, int(min(da + 340, m.lunga(line) / 2)), 20):
                X, (ux, uz) = m.punto(line, k)
                for lato in (-1, 1):
                    for taglio in (0.0, 0.5):                    # di traverso, o un po' in avanti
                        dx, dz = -uz * lato + ux * taglio, ux * lato + uz * taglio
                        L = math.hypot(dx, dz)
                        e = (X[0] + dx / L * 60, X[1] + dz / L * 60)
                        if all(not mappa.bloccato((X[0] + dx / L * q, X[1] + dz / L * q)) for q in (30, 45, 60)):
                            D = math.dist(e, verso) or 1
                            piega = (dx * (verso[0] - e[0]) + dz * (verso[1] - e[1])) / L / D
                            prove.append((k + 250 * (1 - piega), X, e, s))
    return min(prove, key=lambda q: q[0])[1:] if prove else None


def innesto(mappa, m, nome, tutte, verso, poi, occupati):
    """Il punto migliore per staccarsi dalla strada "nome": vicino a "verso" e senza piegare troppo per andare a "poi",
    lontano da altri incroci, ponti e passaggi a livello. Ritorna come bivio()."""
    prove = []
    for s in tutte:
        if s["id"] != nome or s.get("tipo"):
            continue
        for k in range(90, int(m.lunga(s["line"])) - 90, 15):
            X, (ux, uz) = m.punto(s["line"], k)
            if mappa.bloccato(X) or any(math.dist(X, o) < 90 for o in occupati):
                continue
            for lato in (-1, 1):
                for taglio in (-0.5, 0.0, 0.5):
                    dx, dz = -uz * lato + ux * taglio, ux * lato + uz * taglio
                    L = math.hypot(dx, dz)
                    e = (X[0] + dx / L * 60, X[1] + dz / L * 60)
                    if all(not mappa.bloccato((X[0] + dx / L * q, X[1] + dz / L * q)) for q in (30, 45, 60)):
                        D = math.dist(e, poi) or 1
                        piega = (dx * (poi[0] - e[0]) + dz * (poi[1] - e[1])) / L / D
                        prove.append((math.dist(X, verso) + 250 * (1 - piega) + 20 * abs(taglio), X, e, s))
    if not prove:
        raise SystemExit(f"sulla {nome} non c'è posto per un bivio")
    b = min(prove, key=lambda q: q[0])[1:]
    print(f"    bivio da {nome} a {[round(v) for v in b[0]]}")
    return b


def stradina(mappa, m, r, tutte, capi):
    """Capi e punti di passaggio di una strada descritta con "da" e "a": (capo, punti in mezzo, capo), i capi come bivio()."""
    coppie = lambda q: [tuple(map(float, m.gioco(*p))) for p in zip(q[::2], q[1::2])]
    passa, visti = coppie(r.get("passa", [])), {}
    for s in tutte:
        for p in set(s["line"]):
            visti[p] = visti.get(p, 0) + 1
    occupati = capi + [p for p, n in visti.items() if n > 1]
    meta = coppie(r["verso"])[0] if r.get("verso") else None

    def dove(t, altro):                                          # un paese, o il punto di una strada più vicino a "altro"
        if t in m.tc:
            return m.tc[t]
        return min((m.punto(s["line"], k)[0] for s in tutte if s["id"] == t and not s.get("tipo") for k in range(0, int(m.lunga(s["line"])), 40)),
                   key=lambda p: math.dist(p, altro))
    luogo = m.pois[r["luogo"]] if r.get("luogo") else None
    mezzo = passa + [luogo] * bool(luogo)
    primo = mezzo[0] if mezzo else meta or dove(r["a"], m.tc.get(r["da"]))
    ultimo = mezzo[-1] if mezzo else dove(r["da"], primo)

    def capo(t, poi, verso):
        if t not in m.osm:
            return innesto(mappa, m, t, tutte, verso, poi, occupati)
        p, e = m.uscita(t, poi, r.get("esce", {}).get(t, "?"))
        if e and min(math.dist(p, q) for q in capi) > 2:
            return p, e, None
        b = bivio(mappa, m, tutte, p, poi)                       # uscite finite: ci si stacca dalla strada che esce di lì
        if not b:
            raise SystemExit(f"{r['id']}: da {t} non c'è posto per un bivio")
        print(f"    bivio da {b[2]['id']} a {[round(v) for v in b[0]]}")
        return b

    inizio = capo(r["da"], primo, primo)
    if not r.get("a"):                                           # finisce lì: il punto libero più vicino
        x, z = ultimo
        g = min(((x + i * PX, z + j * PX) for i in range(-30, 31) for j in range(-30, 31) if not mappa.bloccato((x + i * PX, z + j * PX))),
                key=lambda p: math.dist(p, ultimo))
        return inizio, passa[:-1], (g, None, None)
    fine = capo(r["a"], ultimo, meta or ultimo)
    if luogo:                                                    # si passa accanto al luogo, dal lato da cui si arriva e si riparte
        prima, dopo = passa[-1] if passa else inizio[1], fine[1]
        versi = [((p[0] - luogo[0]) / math.dist(p, luogo), (p[1] - luogo[1]) / math.dist(p, luogo)) for p in (prima, dopo)]
        ux, uz = versi[0][0] + versi[1][0], versi[0][1] + versi[1][1]
        L = math.hypot(ux, uz)
        ux, uz = ux / L, uz / L
        g = (luogo[0] + ux * ACCOSTO, luogo[1] + uz * ACCOSTO)
        lato = 1 if -uz * versi[0][0] + ux * versi[0][1] > 0 else -1
        mezzo = passa + [[(g[0] - uz * lato * k, g[1] + ux * lato * k) for k in (60, 30, 0, -30, -60)]]
    return inizio, mezzo, fine


def aggiungi(m, vecchie, nuove):
    """Ritorna tutte le strade: le vecchie com'erano (più i vertici degli incroci nuovi) e in fondo le nuove."""
    kind = lambda s: m.strade[s["id"]]["kind"]
    normale = lambda s: kind(s) != "ferrovia" and s.get("tipo") != "rampa" and (kind(s) != "superstrada" or s.get("tipo") == "raccordo")
    for i, a in enumerate(vecchie):                              # incroci vecchi rimasti senza vertice in comune
        for b in vecchie[i + 1:]:
            if normale(a) and normale(b):
                for sa, sb, _ in m.incroci(a["line"], b["line"]):
                    if min(math.dist(p, m.punto(a["line"], sa)[0]) for p in set(a["line"]) & set(b["line"]) | {(1e9, 1e9)}) > 5:
                        incrocio(m, a, b, sa, sb)
                        print(f"  incrocio {a['id']} x {b['id']}: aggiunto il vertice in comune")
    mappa = Mappa(m, [m.pois[r["luogo"]] for r in nuove if r.get("luogo")])
    for s in vecchie:
        mappa.segna(s, kind(s))
    binari, doppie = Image.new("L", mappa.misura), Image.new("L", mappa.misura, 255)
    for s in vecchie:
        if kind(s) == "ferrovia":
            ImageDraw.Draw(binari).line([mappa.px(p) for p in s["line"]], fill=255, width=4)
        elif kind(s) == "superstrada" and not s.get("tipo"):
            ImageDraw.Draw(doppie).line([mappa.px(p) for p in s["line"]], fill=0, width=2)
    vicine = (np.asarray(binari) > 0) & (distanza(np.asarray(doppie) > 0, PX, TRENO + 50) < TRENO)
    mappa.chiuso.paste(255, (0, 0), Image.fromarray(np.where(vicine, 255, 0).astype(np.uint8)))
    capi = [p for s in vecchie if kind(s) != "ferrovia" and s.get("tipo") != "rampa" for p in (s["line"][0], s["line"][-1])]
    tutte = list(vecchie)
    for r in nuove:
        tappe = r["towns"]
        for ta, tb in [(r["da"], r.get("a", "fine"))] if "da" in r else zip(tappe, tappe[1:]):
            mappa.no = np.asarray(mappa.chiuso) > 0

            def capo(t, altro):
                verso = m.tc.get(altro) or m.pois[altro]
                if r.get("svincolo") and t == tappe[0]:          # si continua la bretella, che finisce subito dopo il ponte
                    asse = next(s["line"] for s in vecchie if s["id"] == r["svincolo"] and not s.get("tipo"))
                    for s in vecchie:
                        if s["id"] == r["svincolo"] and s.get("tipo") == "raccordo" and m.incroci(asse, s["line"]):
                            l = s["line"] if math.dist(s["line"][0], m.tc[t]) < math.dist(s["line"][-1], m.tc[t]) else s["line"][::-1]
                            if math.dist(l[0], m.tc[t]) < m.osm[t]["radius"] + 60:
                                L = math.dist(l[-2], l[-1])
                                return l[-1], tuple(b + (b - a) / L * 150 for a, b in zip(l[-2], l[-1])), None
                    raise SystemExit(f"{r['id']}: a {t} non c'è una bretella della {r['svincolo']}")
                if r.get("bivio") and t == tappe[0]:             # ci si stacca da quella strada, a tanti metri dal paese
                    nome, da = r["bivio"], r.get("bivioDopo", 80)
                    vicini = [(math.dist(p, m.tc[t]), p) for s in tutte if s["id"] == nome and not s.get("tipo") for p in (s["line"][0], s["line"][-1])]
                    b = bivio(mappa, m, [s for s in tutte if s["id"] == nome], min(vicini)[1], verso, da)
                    if not b:
                        raise SystemExit(f"{r['id']}: sulla {nome} non c'è posto per un bivio")
                    print(f"    bivio da {nome} a {[round(v) for v in b[0]]}")
                    return b
                if t in m.osm:
                    p, e = m.uscita(t, verso, r.get("esce", {}).get(t) or m.nome(altro))
                    if min(math.dist(p, q) for q in capi) > 2:
                        return p, e, None
                else:                                            # un luogo: ci arriva già una strada, ci si stacca da quella
                    p = min(capi, key=lambda p: math.dist(p, m.pois[t]))
                    if math.dist(p, m.pois[t]) > 250:
                        raise SystemExit(f"{r['id']}: a {t} non arriva nessuna strada")
                b = bivio(mappa, m, tutte, p, verso)
                if not b:
                    raise SystemExit(f"{r['id']}: da {t} non c'è posto per un bivio")
                print(f"    bivio da {b[2]['id']} a {[round(v) for v in b[0]]}")
                return b
            if "da" in r:
                (ga, ea, da_a), mezzo, (gb, eb, da_b) = stradina(mappa, m, r, tutte, capi)
            else:
                (ga, ea, da_a), (gb, eb, da_b) = capo(ta, tb), capo(tb, ta)
                mezzo = [m.gioco(*p) for p in zip(r.get("passa", [])[::2], r.get("passa", [])[1::2])]
            ga, gb = (tuple(round(v, 2) for v in g) for g in (ga, gb))
            lito = r["kind"] == "litoranea"
            punti = [[ea or ga]] + [p if isinstance(p, list) else [p] for p in mezzo] + [[eb or gb]]     # un elenco è un tratto già deciso
            pezzi = [cerca(mappa, a[-1], b[0], lito, "da" in r) for a, b in zip(punti, punti[1:])]
            via = None
            if None not in pezzi:
                via = [p for q, fissi in zip(pezzi, punti[1:]) for p in (q[:-1] + fissi if len(fissi) > 1 else q)]
            if via is None:
                print(f"  ATTENZIONE: {r['id']} {ta}-{tb} senza percorso")
                continue
            line = [ga] + [ea] * bool(ea) + via[1:-1] + [eb] * bool(eb) + [gb]
            for rigida in (60, 25, 10):
                p, raggio, dove = curva(mappa, m, line, rigida)
                male = [q for q in p if mappa.bloccato(q) and min(math.dist(q, ga), math.dist(q, gb)) > 155]
                if not male:
                    break
            s = {"id": r["id"], "line": [tuple(round(v, 2) for v in q) for q in semplifica(p, p, lambda i: 0.25)]}
            print(f"  {r['id']} {ta}-{tb}: {m.lunga(s['line']):.0f} m, curva più stretta raggio {raggio:.0f} m a {[round(float(v)) for v in dove]}")
            if r.get("luogo"):
                d = min(math.dist(m.punto(s["line"], k)[0], m.pois[r["luogo"]]) for k in range(int(m.lunga(s["line"]))))
                print(f"    passa a {d:.0f} m da {r['luogo']}")
            if male or raggio < (28 if "da" in r else RAGGIO):
                print(f"    ATTENZIONE: {len(male)} punti ingombri {[tuple(round(v) for v in q) for q in male[:3]]}, raggio {raggio:.0f} m")
            for g, o in ((ga, da_a), (gb, da_b)):
                if o:
                    sb = min(range(int(m.lunga(o["line"]))), key=lambda k: math.dist(m.punto(o["line"], k)[0], g))
                    v = vertice(m, o, g, sb)
                    s["line"] = [v if q == g else q for q in s["line"]]
            incrocia(m, s, r, tutte, kind)
            for p, q in zip(s["line"], s["line"][1:]):
                if not m.tratto_ok(p, q, 1):
                    print(f"    ATTENZIONE: non è libera fra {p} e {q}")
            tutte.append(s)
            capi += [s["line"][0], s["line"][-1]]
            mappa.segna(s, r["kind"])
    return tutte


def incrocia(m, s, r, tutte, kind):
    """Ponti, passaggi a livello e incroci a raso della strada nuova s."""
    a_raso, tot = [], m.lunga(s["line"])
    for o in tutte:
        for sa, sb, sen in m.incroci(s["line"], o["line"]):
            if min(sa, tot - sa) < 6:                            # è il bivio da cui si stacca
                continue
            X, (ux, uz) = m.punto(s["line"], sa)
            qui, gradi = [round(v) for v in X], round(math.degrees(math.asin(min(1, sen))))
            k = "rampa" if o.get("tipo") == "rampa" else "raso" if o.get("tipo") else {"superstrada": "sopra", "ferrovia": "treno"}.get(kind(o), "raso")
            if k == "rampa":
                print(f"    ATTENZIONE: taglia uno svincolo a {qui}")
                continue
            if k == "treno":
                k = m.vero(*X)                                   # come l'incrocio vero più vicino fra strada e binari
            larga = r["width"] / 2 * math.sqrt(max(0, 1 - sen * sen))
            mezza = (11 + larga) / sen if kind(o) == "superstrada" else (5 + larga) / max(sen, 0.3)
            posto = min(sa, tot - sa) - mezza
            stretto = posto < 105 or any(abs(sa - c) < 330 for c in s.get("ponti", [])[::2])
            if k == "sopra" and stretto and kind(o) == "ferrovia":
                k = "livello"
            if k == "sopra":
                if sen < 0.5 or stretto:
                    print(f"    ATTENZIONE: il cavalcavia su {o['id']} a {qui} non ci sta ({gradi} gradi, {posto:.0f} m)")
                s.setdefault("ponti", []).extend([round(sa, 1), round(mezza, 1)])
            elif k == "livello":
                o["incroci"] += [round(X[0], 2), round(X[1], 2), round(ux, 3), round(uz, 3), r["width"], round(max(sen, 0.35), 2), 2]
            else:
                a_raso.append((o, sa, sb))
            if gradi < 35:
                print(f"    ATTENZIONE: incrocio troppo di sbieco a {qui}")
            print(f"    x {o['id']}: {k}, {gradi} gradi a {qui}")
    for o, sa, sb in a_raso:
        incrocio(m, s, o, sa, sb)
