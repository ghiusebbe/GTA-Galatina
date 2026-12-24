#!/usr/bin/env python3
"""
Il verde vero dentro un paese: dove ci sono pineta, macchia, prato secco, campi e roccia invece del lastricato, e dove sta
ogni albero. Serve ai paesi con una collina, una pineta o lo scoglio in mezzo (Leuca, le marine): senza, il gioco lastrica tutto il centro.

Scrive in Resources/Salento/towns/<paese>.json (lo legge Scripts/World/Natura.cs):
  natura     griglia di quadretti da 3,5 m attorno al centro: {cella, lato, tratti}; tratti = classe, quanti, classe, quanti...
             per righe da sud a nord. Classi come in Suolo.cs (1 campo, 2 incolto, 3 pineta, 4 macchia, 5 spiaggia, 6 roccia); 0 = paese,
             7 = spiazzo pavimentato (moli, cortili grandi) anche dove il gioco non lastricherebbe; 8 = molo di cemento
             ("piazzali" in sorgenti/porti.json): niente chianche nemmeno in centro; 9 = fondo bianco di una cava (solo da natura_zone.json)
  piante     tipo (0 pino, 1 leccio o lentisco, 2 ulivo), x, y, larghezza della chioma in metri di ogni albero
  sentieri   sentieri, gradini e scalinate di OpenStreetMap che osm_to_salento.py salta: {kind, width, points}; "cascata" = la
             scarpata di massi fra due scalinate monumentali gemelle
  oggetti    i monumenti di OpenStreetMap con la loro forma (statua, croce, colonna, obelisco, scultura, targa)
  ways[]     marciapiede 0 dove la via passa in mezzo al verde

Da dove viene: contorni di campi, incolti, boschi, rocce, cortili pavimentati e strade dal DBT della Regione Puglia
(come dettagli_citta.py); chiome degli alberi e roccia nuda dai colori della foto aerea regionale del 2023, a 50 cm.
La foto serve solo per misurare: resta in Tools/orto_cache/, fuori dal progetto.

Dove i colori non bastano (la ghiaia chiara di uno spiazzo sembra cemento) valgono le zone disegnate a mano sulla foto in
sorgenti/natura_zone.json: {paese: [{classe, zona: [[x, y], ...]}, ...]}, l'ultima vince. "solo": "roccia" cambia soltanto i quadretti
di quella classe; "spoglia": true toglie anche gli alberi lì dentro (scogli in mezzo al mare).

Uso:  python3 Tools/natura_paesi.py <paese> [--anteprima <file.png>]      (per ultimo, dopo viabilita.py; poi terrapieni.py)
      python3 Tools/natura_paesi.py <paese> --solo-zone                   (solo le zone a mano, sul verde già fatto)
      python3 Tools/natura_paesi.py <paese> --solo-cancelli               (solo i varchi di CANCELLI: va bene anche senza verde, dopo dettagli_citta.py)
Richiede numpy e pillow. Rilanciarlo dà lo stesso risultato.
Dati © OpenStreetMap contributors (ODbL), © Regione Puglia - SIT Puglia (DBT 2006, ortofoto 2023).
"""
import io
import json
import math
import os
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altezze_dbt import RES, QUI  # noqa: E402
from dettagli_citta import strato  # noqa: E402
import zona as zone  # noqa: E402
from zona import fuori  # noqa: E402
from proiezione import LARGHI  # noqa: E402

ORTO = ("http://webapps.sit.puglia.it/arcgis/rest/services/BaseMaps/Ortofoto2023/ImageServer/exportImage?")
CACHE = os.path.join(QUI, "orto_cache")
TERRA = 6378137.0
CELLA, PX = 3.5, 0.5                     # m: quadretto della griglia, pixel della foto
CAMPO, INCOLTO, PINETA, MACCHIA, SABBIA, ROCCIA, SPIAZZO, MOLO, CAVA = 1, 2, 3, 4, 5, 6, 7, 8, 9
PINO, ALBERO, ULIVO = 0, 1, 2
NOMI = {"paese": 0, "campo": CAMPO, "incolto": INCOLTO, "pineta": PINETA, "macchia": MACCHIA, "sabbia": SABBIA, "roccia": ROCCIA, "spiazzo": SPIAZZO, "cemento": MOLO, "cava": CAVA}
COLORI = {CAMPO: (190, 96, 60), INCOLTO: (214, 200, 130), PINETA: (30, 110, 50), MACCHIA: (130, 160, 80), SABBIA: (250, 225, 120), ROCCIA: (225, 222, 214), SPIAZZO: (150, 140, 190), CAVA: (255, 250, 235), MOLO: (120, 190, 200)}


class Paese:
    def __init__(self, nome):
        mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
        self.k = 111320.0 * math.cos(math.radians(mondo["origin"]["lat"]))
        self.file = os.path.join(RES, "towns", nome + ".json")
        self.d = json.load(open(self.file, encoding="utf-8"))
        self.nome, self.lat, self.lon = nome, self.d["centerLat"], self.d["centerLon"]
        self.raggio = zone.mezzo(self.d)                             # anche i lobi: il pendio a mare di Castro
        self.mezzo = math.ceil(self.raggio * 1.06 / 14) * 14        # le celle da 14 m di BuildUrbanGround stanno sugli stessi quadretti
        self.px = round(2 * self.mezzo / PX)

    def xy(self, lon, lat):
        return (lon - self.lon) * self.k, (lat - self.lat) * 110574.0

    def foto(self):
        """Foto aerea attorno al centro, 50 cm a pixel, a riquadri."""
        os.makedirs(CACHE, exist_ok=True)
        n = math.ceil(self.px / 1500)
        lato = self.px / n
        o = Image.new("RGB", (self.px, self.px))
        for i in range(n):
            for j in range(n):
                a, b = round(i * lato), round((i + 1) * lato)
                c, e = round(j * lato), round((j + 1) * lato)         # righe dall'alto
                f = os.path.join(CACHE, f"{self.nome}_{self.mezzo}_{i}_{j}.png")
                if not os.path.exists(f):
                    # in Mercatore e con le proporzioni giuste: chiesto in gradi, il servizio allarga il riquadro da solo
                    x0, x1 = (math.radians(self.lon + (q * PX - self.mezzo) / self.k) * TERRA for q in (a, b))
                    y0, y1 = (math.log(math.tan(math.pi / 4 + math.radians(self.lat + (self.mezzo - q * PX) / 110574.0) / 2)) * TERRA for q in (e, c))
                    q = urllib.parse.urlencode({"bbox": f"{x0:.3f},{y0:.3f},{x1:.3f},{y1:.3f}", "bboxSR": 3857, "imageSR": 3857,
                                                "size": f"{b - a},{round((b - a) * (y1 - y0) / (x1 - x0))}", "format": "png", "f": "image"})
                    print("  scarico", os.path.basename(f))
                    dati = urllib.request.urlopen(ORTO + q, timeout=120).read()
                    Image.open(io.BytesIO(dati)).convert("RGB").resize((b - a, e - c)).save(f)
                o.paste(Image.open(f).convert("RGB"), (a, c))
        return np.asarray(o).astype(np.int32)

    def maschera(self, poligoni=(), linee=()):
        """Poligoni (liste di punti in metri) e linee (punti, larghezza) disegnati a 50 cm: True dentro. Righe dall'alto."""
        im = Image.new("L", (self.px, self.px))
        d = ImageDraw.Draw(im)

        def q(p):
            return [((x + self.mezzo) / PX, (self.mezzo - y) / PX) for x, y in p]
        for p in poligoni:
            if len(p) > 2:
                d.polygon(q(p), fill=1)
        for p, largo in linee:
            d.line(q(p), fill=1, width=max(1, round(largo / PX)), joint="curve")
            for x, y in q(p):
                r = largo / PX / 2
                d.ellipse((x - r, y - r, x + r, y + r), fill=1)
        return np.asarray(im) > 0

    def dbt(self, n, campo=None, valori=()):
        """Poligoni di uno strato del DBT, già in metri dal centro. I buchi (anelli in senso contrario) restano buchi."""
        o = np.zeros((self.px, self.px), bool)
        for f in strato(self.nome, n, "*" if n not in (19, 50, 51) else "OBJECTID", self.lat, self.lon, self.raggio * 1.06):
            if campo and f["a"].get(campo) not in valori:
                continue
            anelli = [[self.xy(*p[:2]) for p in g] for g in f["g"]["rings"]]
            m = self.maschera(anelli[:1])
            for g in anelli[1:]:
                m ^= self.maschera([g])
            o |= m
        return o


def terraferma(d, x, y):
    """La maschera terra/mare del paese (Tools/porti.py) nei punti dati: (è terra, è cemento, è sabbia)."""
    if not d.get("maskSize"):
        return np.ones(x.shape, bool), np.zeros(x.shape, bool), np.zeros(x.shape, bool)
    n, mezzo = d["maskSize"], d.get("maskHalf") or d["radius"]

    def leggi(tratti):
        m, i = np.zeros((n, n), bool), 0
        for riga in range(n if tratti else 0):
            quanti, i = tratti[i], i + 1
            for _ in range(quanti):
                m[riga, tratti[i]: tratti[i] + tratti[i + 1]] = True
                i += 2
        return m
    r, c = (((v + mezzo) / d["maskCell"]).astype(int) for v in (y, x))
    fuori_griglia = (r < 0) | (c < 0) | (r >= n) | (c >= n)
    r, c = r.clip(0, n - 1), c.clip(0, n - 1)
    return leggi(d["maskRuns"])[r, c] | fuori_griglia, leggi(d["cemento"])[r, c] & ~fuori_griglia, leggi(d["sabbia"])[r, c] & ~fuori_griglia


def coppie(p):
    return list(zip(p[::2], p[1::2]))


def sfuma(a, n):
    """Media su un quadrato di lato 2n + 1 pixel."""
    a = np.pad(a.astype(np.float64), n + 1, mode="edge").cumsum(0).cumsum(1)
    k = 2 * n + 1
    return ((a[k:, k:] - a[:-k, k:] - a[k:, :-k] + a[:-k, :-k]) / (k * k))[1:, 1:][: a.shape[0] - 2 * n - 2, : a.shape[1] - 2 * n - 2]


def allarga(m, metri):
    n = max(1, round(metri / PX))
    return sfuma(m, n) > 1e-6


def celle(a, lato):
    """Media dei pixel di ogni quadretto, righe da sud a nord."""
    k = round(CELLA / PX)
    return a[: lato * k, : lato * k].reshape(lato, k, lato, k).mean((1, 3))[::-1]


def piante(p, chioma, quanto, lontano, libero, classe, lato):
    """Una pianta su ogni macchia verde: dalla chioma più larga alla più stretta, dove il verde è più pieno."""
    o = []
    resto = chioma & libero
    occupato = np.zeros_like(resto)
    for raggio, pieno, passo in ((4.4, 0.82, 0.92), (3.3, 0.78, 0.95), (2.3, 0.76, 1.0), (1.6, 0.76, 1.2)):
        n = round(raggio / PX)
        fitto = sfuma(resto, n) * resto
        # massimi in ordine: si scorrono i pixel buoni dal più pieno, con un tremolio fisso perché non vengano in fila
        ys, xs = np.nonzero(fitto > pieno)
        if not len(xs):
            continue
        caso = np.random.default_rng(7 + n).random(len(xs)) * 0.12
        ordine = np.argsort(-(fitto[ys, xs] + caso))
        dist = raggio * 2 * passo / PX
        presi = {}
        for i in ordine:
            x, y = int(xs[i]), int(ys[i])
            if occupato[y, x]:
                continue
            c = (int(x // dist), int(y // dist))
            if any((x - a) ** 2 + (y - b) ** 2 < dist * dist for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in presi.get((c[0] + u, c[1] + v), ())):
                continue
            presi.setdefault(c, []).append((x, y))
        for x, y in (q for v in presi.values() for q in v):
            r = min(lato - 1, int((p.px - 1 - y) * PX / CELLA))
            k = min(lato - 1, int(x * PX / CELLA))
            if raggio < 2 and classe[r, k] == PINETA:
                continue                                     # nel bosco fitto sono solo rami fra una chioma e l'altra
            tipo = PINO if raggio > 2 and (quanto[y, x] > 0.45 or classe[r, k] == PINETA) else \
                ULIVO if lontano[y, x] and classe[r, k] not in (PINETA, MACCHIA) else ALBERO
            o.append((tipo, round(x * PX - p.mezzo, 1), round(p.mezzo - y * PX, 1), round(raggio * 2, 1)))
        fatti = p.maschera(linee=[([(x * PX - p.mezzo, p.mezzo - y * PX)], raggio * 1.8) for v in presi.values() for x, y in v])
        occupato |= fatti
        resto &= ~fatti
    return o


def elabora(nome, anteprima=None):
    p = Paese(nome)
    d, f = p.d, p.foto()
    lum, verde = f.sum(2) / 3, 2 * f[..., 1] - f[..., 0] - f[..., 2]
    chioma = (verde > 32) & (lum < 170)
    roccia = (lum > 150) & (f.max(2) - f.min(2) < 45)
    terra = (f[..., 0] - f[..., 2] > 62) & (f[..., 0] > f[..., 1] + 22)
    lato = int(p.px // round(CELLA / PX))

    # dove il DBT dice campi, incolti, boschi, rocce, meno quello che ci hanno costruito: piazze, strade, case
    natura = p.dbt(20) | p.dbt(21) | p.dbt(24) | p.dbt(27, "F_NTER_TY", ("01",))
    giardini = p.dbt(38) | p.dbt(19)                      # pertinenze delle case: orti, uliveti, cortili... lo dice la foto
    mare = (f[..., 2] > f[..., 0] + 12) & (sfuma(lum, 6) < 110)
    if nome == "leuca":           # negli altri paesi le forme dei monumenti le scrive monumenti.py
        monumenti(p)
    cancelli(p)
    case = p.maschera([coppie(b["points"]) for b in d["buildings"]])
    vie = p.maschera(linee=[(coppie(w["points"]), w["width"] + 0.5) for w in d["ways"] if w["kind"] not in ("footway", "track", "rail")])
    via_la_scalinata(p)
    slarghi = p.maschera([coppie(a["points"]) for a in d["areas"] if a["kind"] in ("piazza", "parcheggio", "campo")])
    q = (np.arange(p.px) + 0.5) * PX - p.mezzo
    terra_vera, cemento, sabbia = terraferma(d, *np.meshgrid(q, -q))
    porto = cemento | sabbia
    riva = sfuma(~terra_vera, 40) > 0.02
    # acqua bassa e scogli con le alghe: verdi, ma non sono cespugli (il cemento delle banchine è grigio, i cespugli sono scuri e senza blu)
    alghe = riva & (f[..., 2] > f[..., 0] - 14) & (f[..., 1] > f[..., 0] + 10)
    mare |= alghe
    # oltre il cerchio del paese la mappa è un'altra (accorciata)
    aperto = ~(p.dbt(50) | p.dbt(51) | slarghi | vie | allarga(case, 1.5)) & terra_vera & (fuori(d, *np.meshgrid(q, -q)) < 5)
    aperto_o_scala = terra_vera & ~(slarghi | vie | allarga(case, 1.5))
    giardini &= aperto & ~natura
    natura &= aperto & ~p.dbt(38)

    # una classe per quadretto, dai colori attorno (12 m): così il bordo del bosco non segue ogni singolo ramo
    pini = chioma & (sfuma(lum * chioma, 3) / np.maximum(sfuma(chioma, 3), 1e-3) > 84)
    classe = np.zeros((lato, lato), np.uint8)
    for zona, raggio in ((aperto & ~natura & ~giardini, 6), (giardini, 6), (natura, 12)):
        libero = zona & ~mare
        peso = np.maximum(celle(sfuma(libero, raggio), lato), 1e-3)
        di = lambda m: celle(sfuma(m & libero, raggio), lato) / peso          # noqa: E731
        q_chioma, q_pini, q_roccia, q_terra = di(chioma), di(pini), di(roccia), di(terra)
        dentro = celle(zona, lato) > 0.5
        if zona is natura:
            classe[dentro] = INCOLTO
            classe[dentro & (q_terra > 0.35)] = CAMPO
            classe[dentro & (q_chioma > 0.22)] = MACCHIA
            classe[dentro & (q_roccia > 0.42)] = ROCCIA
            classe[dentro & (q_pini > 0.42)] = PINETA
        else:
            # fuori dal verde del DBT si tiene solo quello che la foto dice chiaro; il resto è paese
            largo = lambda m: celle(sfuma(m, 12), lato)                       # noqa: E731
            classe[dentro & (q_roccia > 0.6) & (largo(~terra_vera | porto | mare) < 0.01) & (largo(chioma) < 0.1)] = SPIAZZO
            if zona is giardini:
                classe[dentro & (q_roccia < 0.2)] = INCOLTO
                classe[dentro & (q_terra > 0.35)] = CAMPO
                classe[dentro & (q_chioma > 0.4)] = MACCHIA
                classe[dentro & (q_pini > 0.5)] = PINETA
    dentro = celle(natura, lato) > 0.5
    # buchi negli spiazzi (ombre dei palazzi, auto parcheggiate): si chiudono se attorno, a 12 m, è quasi tutto pavimento
    for _ in range(3):
        classe[(classe == 0) & (celle(aperto & ~porto, lato) > 0.5) & (sfuma(classe == SPIAZZO, 3) > 0.35)] = SPIAZZO

    d["sentieri"] = da_osm(p, (classe > 0) & (classe < SPIAZZO))
    # attorno ai gradini niente lastricato: c'è la collina
    gradoni = celle(p.maschera(linee=[(coppie(v["points"]), 14) for v in d["sentieri"] if v["kind"] == "scalinata"]) & aperto_o_scala, lato) > 0.5
    classe[gradoni & (classe == 0) & (sfuma(classe > 0, 7) > 0.3)] = INCOLTO
    classe[(classe > 0) & (celle(alghe, lato) > 0.35)] = ROCCIA
    if nome in LARGHI:              # il bordo del paese è sul ciglio: di là scende il dirupo, e il lastricato ci resterebbe steso sopra
        bordo = fuori(d, *np.meshgrid(q, -q))
        classe[(classe % SPIAZZO == 0) & celle(terra_vera & (bordo > -4) & (bordo < 40), lato).astype(bool)] = INCOLTO
    # la spiaggia la stende già il gioco: qui serve a non coprirla di lastricato
    classe[celle(sabbia & aperto_o_scala, lato) > 0.5] = SABBIA
    togli_isole(classe, celle(vie | slarghi | case | ~terra_vera, lato) > 0.02)
    moli = json.load(open(os.path.join(QUI, "sorgenti", "porti.json"), encoding="utf-8")).get(nome, {}).get("piazzali", [])
    if moli:
        classe[celle(p.maschera(moli) & terra_vera, lato) > 0.5] = MOLO
    fuori_piazza = lambda x, y: not slarghi[int((p.mezzo - y) / PX), int((x + p.mezzo) / PX)]                                  # noqa: E731
    for v in d["sentieri"]:
        if v["kind"] == "cascata":          # solo dove c'è il pendio, non sulle due piazze
            q = [(x, y) for x, y, _, _ in lungo(coppie(v["points"]), 1.0) if fuori_piazza(x, y)]
            v["points"] = [round(k, 1) for k in (*q[0], *q[-1])]
    scale = p.maschera(linee=[(coppie(v["points"]), v["width"] + (3 if v["kind"] != "sentiero" else 0.5)) for v in d["sentieri"]])
    classe[dentro & (celle(p.maschera(linee=[(coppie(v["points"]), v["width"]) for v in d["sentieri"] if v["kind"] == "cascata"]), lato) > 0.3)] = ROCCIA

    fitto = sfuma(pini, 16)                         # quanto pino c'è nei 16 m attorno: un pino isolato è raro
    lontano = sfuma(mare, 500) < 0.02               # a più di 250 m dal mare un albero isolato in un campo è un ulivo
    verdi = piante(p, chioma, fitto, lontano, allarga(natura | giardini, 0.5) & ~allarga(case, 1.0) & ~vie & ~scale & ~mare, classe, lato)

    scoglio = celle(riva, lato) * (classe == ROCCIA) > 0.5
    verdi = [q for q in verdi if not scoglio[min(lato - 1, int((q[2] + p.mezzo) / CELLA)), min(lato - 1, int((q[1] + p.mezzo) / CELLA))]]

    d["piante"] = [v for q in verdi for v in q]
    zone_a_mano(nome, classe, d)
    d["natura"] = {"cella": CELLA, "lato": lato, "tratti": in_tratti(classe)}
    scrivi(p)
    conta = {k: round(int((classe == v).sum()) * CELLA ** 2 / 1e4, 1) for k, v in
             (("campi", CAMPO), ("incolto", INCOLTO), ("pineta", PINETA), ("macchia", MACCHIA), ("roccia", ROCCIA), ("spiazzi", SPIAZZO))}
    print(f"{nome}: ettari {conta}; {sum(q[0] == PINO for q in verdi)} pini, {sum(q[0] == ALBERO for q in verdi)} lecci e lentischi, {sum(q[0] == ULIVO for q in verdi)} ulivi; "
          f"{len(d['sentieri'])} sentieri e scalinate")
    if anteprima:
        disegna(p, f, classe, lato, verdi).save(anteprima)


def in_tratti(classe):
    tratti = []
    for v in classe.ravel().tolist():
        if tratti and tratti[-2] == v:
            tratti[-1] += 1
        else:
            tratti += [v, 1]
    return tratti


def zone_a_mano(nome, classe, d):
    """Le zone di sorgenti/natura_zone.json sopra la griglia: conta il centro del quadretto. Dice quanti quadretti ha cambiato."""
    prima, lato = classe.copy(), len(classe)
    q = (np.arange(lato) + 0.5) * CELLA - lato * CELLA / 2
    x, y = np.meshgrid(q, q)
    for z in json.load(open(os.path.join(QUI, "sorgenti", "natura_zone.json"), encoding="utf-8")).get(nome, []):
        dentro = np.zeros(x.shape, bool)
        for (a, b), (c, e) in zip(z["zona"], z["zona"][1:] + z["zona"][:1]):
            if b != e:
                dentro ^= ((b > y) != (e > y)) & (x < (c - a) * (y - b) / (e - b) + a)
        if z.get("spoglia"):
            p = np.array(d["piante"], float).reshape(-1, 4)
            i = [np.clip((p[:, k] / CELLA + lato / 2).astype(int), 0, lato - 1) for k in (2, 1)]
            d["piante"] = [v for a in range(len(p)) if not dentro[i[0][a], i[1][a]] for v in d["piante"][a * 4:a * 4 + 4]]
        if "solo" in z:
            dentro &= classe == NOMI[z["solo"]]
        classe[dentro] = NOMI[z["classe"]]
    return int((classe != prima).sum())


def solo_zone(nome):
    p = Paese(nome)
    n = p.d["natura"]
    classe = np.repeat(n["tratti"][::2], n["tratti"][1::2]).reshape(n["lato"], n["lato"])
    quanti = zone_a_mano(nome, classe, p.d)
    n["tratti"] = in_tratti(classe)
    scrivi(p)
    print(f"{nome}: {quanti} quadretti cambiati a mano")


def pezzi(m):
    """I pezzi staccati di una maschera: per ognuno le righe, le colonne e se tocca il bordo della griglia."""
    n, da_fare = len(m), m.copy()
    for r0, c0 in zip(*np.nonzero(m)):
        if not da_fare[r0, c0]:
            continue
        da_fare[r0, c0] = False
        pezzo, coda, bordo = [], [(r0, c0)], False
        while coda:
            r, c = coda.pop()
            pezzo.append((r, c))
            for u, v in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if not (0 <= u < n and 0 <= v < n):
                    bordo = True
                elif da_fare[u, v]:
                    da_fare[u, v] = False
                    coda.append((u, v))
        yield *np.array(pezzo).T, bordo


def togli_isole(classe, costruito):
    """Fazzoletti di paese in mezzo al verde (senza case, strade o piazze, sotto i 700 m²) diventano incolto: se no il gioco ci
    stende chianche. E le briciole di verde o di spiazzo sotto i 200 m² (di solito ombre di palazzi) prendono quello che c'è attorno."""
    for r, c, bordo in pezzi(classe % SPIAZZO == 0):
        if not bordo and len(r) < 60 and not costruito[r, c].any():
            classe[r, c] = INCOLTO
    for spiazzo in (False, True):
        for r, c, bordo in pezzi(classe == SPIAZZO if spiazzo else classe % SPIAZZO != 0):
            if not bordo and len(r) < 16:
                attorno = np.concatenate([classe[r + a, c + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))])
                attorno = attorno[(attorno != SPIAZZO) if spiazzo else (attorno % SPIAZZO == 0)]
                classe[r, c] = np.bincount(attorno).argmax()


def lungo(q, passo=3.0):
    """Punti ogni pochi metri lungo una linea, con la direzione."""
    for (a, b), (c, e) in zip(q, q[1:]):
        m = math.hypot(c - a, e - b)
        for k in range(max(1, int(m / passo))):
            t = (k + 0.5) / max(1, int(m / passo))
            yield a + (c - a) * t, b + (e - b) * t, (c - a) / max(m, 1e-6), (e - b) / max(m, 1e-6)


def osm(p):
    """Nodi e linee dell'estratto di OpenStreetMap: (tag, punti in metri, è un nodo)."""
    radice = ET.parse(os.path.join(QUI, "osm_cache", p.nome + ".osm")).getroot()
    nodi = {n.get("id"): p.xy(float(n.get("lon")), float(n.get("lat"))) for n in radice.iter("node")}
    for e in list(radice.iter("node")) + list(radice.iter("way")):
        t = {x.get("k"): x.get("v") for x in e.findall("tag")}
        if t:
            yield t, [nodi[e.get("id")]] if e.tag == "node" else [nodi[n.get("ref")] for n in e.findall("nd") if n.get("ref") in nodi], e.tag == "node"


def via_la_scalinata(p):
    """La scalinata è disegnata anche come area pedonale: il gioco la farebbe piazza, coi lampioni sui gradini. Qui è una scala vera."""
    rampe = [coppie(v["points"]) for v in da_osm(p, np.zeros((1, 1), bool)) if v["kind"] == "scalinata"]
    if rampe:
        vicino = p.maschera(linee=[(q, 13) for q in rampe])
        p.d["areas"] = [a for a in p.d["areas"] if a["kind"] != "piazza" or (vicino & (m := p.maschera([coppie(a["points"])]))).sum() < 0.85 * m.sum()]


# cancelli aperti nelle recinzioni e nei muri, dove dal vero si passa: paese -> (genere, x, y, larghezza del varco, altezza vera)
CANCELLI = {"leuca": [("recinzione", 461.6, -104.0, 3.2, 2.2)],             # davanti alla porta del faro
            "casarano": [("muro", -27.1, -460.5, 10.4, 1.9)]}               # il cancello del Castello Pio: pilastri e battenti li fa il modello


def cancelli(p):
    """Apre il varco nella recinzione che passa a meno di un metro dal punto, anche a cavallo di un angolo (rilanciato non fa altro: il varco c'è già)."""
    for genere, x, y, largo, alto in CANCELLI.get(p.nome, ()):
        for m in [m for m in p.d["muri"] if m["kind"] == genere]:
            q = coppie(m["points"])
            passi = [0.0]
            for a, b in zip(q, q[1:]):
                passi.append(passi[-1] + math.dist(a, b))
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(q, q[1:])):
                l = passi[i + 1] - passi[i] or 1
                e = ((x1 - x0) / l, (y1 - y0) / l)
                t = (x - x0) * e[0] + (y - y0) * e[1]
                if not 0 <= t <= l or abs((x - x0) * e[1] - (y - y0) * e[0]) > 1:
                    continue
                s0, s1 = passi[i] + t - largo / 2, passi[i] + t + largo / 2
                if s0 <= 0 or s1 >= passi[-1]:
                    continue
                capi = []
                for s in (s0, s1):
                    j = max(k for k in range(len(q) - 1) if passi[k] <= s)
                    k = (s - passi[j]) / (passi[j + 1] - passi[j])
                    capi.append((j, (round(q[j][0] + (q[j + 1][0] - q[j][0]) * k, 1), round(q[j][1] + (q[j + 1][1] - q[j][1]) * k, 1))))
                (j0, a), (j1, b) = capi
                m["height"] = alto
                m["points"] = [v for c in q[:j0 + 1] + [a] for v in c]
                p.d["muri"].append({**m, "points": [v for c in [b] + q[j1 + 1:] for v in c]})
                break


def solo_cancelli(nome):
    p = Paese(nome)
    prima = len(p.d["muri"])
    cancelli(p)
    scrivi(p)
    print(f"{nome}: {len(p.d['muri']) - prima} varchi aperti")


def monumenti(p):
    """Ogni monumento con la sua forma: dettagli_citta.py li segna tutti uguali."""
    forme = {"statue": "statua", "obelisk": "obelisco", "sculpture": "scultura", "plaque": "targa", "cross": "croce"}
    o = []
    for t, q, _ in sorted(osm(p), key=lambda v: v[0].get("memorial") == "plaque"):      # le targhe per ultime
        if not q or not (t.get("historic") in ("memorial", "wayside_cross", "cross") or t.get("tourism") == "artwork"):
            continue
        x, y = (sum(v[k] for v in q[:-1] or q) / len(q[:-1] or q) for k in (0, 1))
        nome = t.get("name", "").lower()
        forma = "colonna" if "colonna" in nome else "croce" if "cross" in t.get("historic", "") else \
            forme.get(t.get("memorial") or t.get("artwork_type"), "statua")
        if fuori(p.d, x, y) < 0 and not any(math.hypot(x - v["x"], y - v["y"]) < 3 for v in o):
            o.append({"kind": "monumento", "x": round(x, 1), "y": round(y, 1), "forma": forma})
    # la targa ai piedi di una croce non serve disegnarla: resta la croce
    grandi = [v for v in o if v["forma"] != "targa"]
    o = grandi + [v for v in o if v["forma"] == "targa" and not any(math.hypot(v["x"] - g["x"], v["y"] - g["y"]) < 4 for g in grandi)]
    # quelli che hanno il loro modello (luoghi "<paese>_..." con "modello" in world.json) non si fanno due volte; lo stesso i muri e le
    # piazze che stanno tutti dentro la loro clearArea (a Leuca il porticato del piazzale, per OpenStreetMap due muri)
    zone = []
    with open(os.path.join(RES, "world.json"), encoding="utf-8") as f:
        mondo = json.load(f)
    for q in mondo["pois"]:
        if q["id"].startswith(p.nome + "_") and q.get("modello", "").startswith(p.nome + "_") and q.get("clearArea"):
            x, y = ((q["lon"] - p.d["centerLon"]) * 111320 * math.cos(math.radians(mondo["origin"]["lat"])), (q["lat"] - p.d["centerLat"]) * 110574) if q["lat"] else (0, 0)
            x, y = x + q.get("offset", {}).get("x", 0), y + q.get("offset", {}).get("y", 0)
            zone.append(p.maschera([[(x + a, y + b) for a, b in (map(float, v.split(",")) for v in q["clearArea"].split(";"))]]))
            o = [v for v in o if math.hypot(v["x"] - x, v["y"] - y) > 4]
    if zone:
        fatti = p.fatti = np.logical_or.reduce(zone)
        p.d["areas"] = [a for a in p.d["areas"] if a["kind"] != "piazza" or ((r := p.maschera([coppie(a["points"])])) & fatti).sum() <= .8 * r.sum()]
        p.d["muri"] = [m for m in p.d["muri"] if (r := p.maschera(linee=[(coppie(m["points"]), .5)])).sum() == 0 or (r & fatti).sum() < .8 * r.sum()]
    p.d["oggetti"] = [v for v in p.d["oggetti"] if v["kind"] != "monumento"] + o
    # basamenti disegnati come case (una croce non ha porte e finestre)
    p.d["buildings"] = [b for b in p.d["buildings"] if not any(
        max(math.hypot(x - v["x"], y - v["y"]) for x, y in coppie(b["points"])) < 6 for v in o)]


def da_osm(p, verde):
    """Sentieri e scalinate che mancano fra le vie."""
    def nel_verde(x, y):
        r, c = int((y + p.mezzo) / CELLA), int((x + p.mezzo) / CELLA)
        return 0 <= r < len(verde) and 0 <= c < len(verde) and bool(verde[r, c])
    sentieri = []
    for t, pts, nodo in osm(p):
        if nodo or len(pts) < 2 or "highway" not in t or t.get("indoor") == "yes":
            continue
        if t["highway"] not in ("steps", "path"):
            continue
        monumentale = "monumentale" in t.get("name", "").lower()
        # solo la parte dentro il paese; gradini e sentieri solo se stanno nel verde (nei vicoli ci pensa il gioco)
        pts = [q for q in pts if fuori(p.d, *q) < 0]
        dentro = [nel_verde(x, y) for x, y, _, _ in lungo(pts)]
        if len(pts) < 2 or not (monumentale or sum(dentro) > 0.4 * len(dentro)):
            continue
        gradini = t["highway"] == "steps"
        largo = t.get("width", "")
        sentieri.append({"kind": "scalinata" if monumentale else "gradini" if gradini else "sentiero",
                         "width": float(largo) if largo.replace(".", "").isdigit() else 3.0 if monumentale else 1.8 if gradini else 1.4,
                         "points": [round(v, 1) for q in pts for v in q]})
    # la cascata monumentale: massi a metà strada fra le due rampe più lunghe
    rampe = sorted((v for v in sentieri if v["kind"] == "scalinata"), key=lambda v: -math.dist(v["points"][:2], v["points"][-2:]))[:2]
    if len(rampe) == 2:
        a, b = (coppie(v["points"]) for v in rampe)
        if math.dist(a[0], b[0]) > math.dist(a[0], b[-1]):
            b.reverse()
        sentieri.append({"kind": "cascata", "width": 5.5, "points": [round((u + v) / 2, 1) for k in (0, -1) for u, v in zip(a[k], b[k])]})
    for v in sentieri:                      # quelli che fa già il modello di un luogo restano solo per la carta
        r = p.maschera(linee=[(coppie(v["points"]), .5)])
        if getattr(p, "fatti", None) is not None and (r & p.fatti).sum() > .8 * r.sum():
            v["modello"] = True
    for w in p.d["ways"]:
        q = coppie(w["points"])
        if w["kind"] in ("footway", "pedestrian", "track", "rail"):
            continue
        o = w["width"] / 2 + 4.5
        lati = [nel_verde(x - e * o * s, y + c * o * s) for x, y, c, e in lungo(q) for s in (-1, 1)]
        if lati and sum(lati) > 0.55 * len(lati):
            w["marciapiede"] = 0
    return sentieri


def scrivi(p):
    testo = open(p.file, encoding="utf-8").read()
    compatto = '", "' not in testo[:3000]
    with open(p.file, "w", encoding="utf-8", newline="\n") as f:
        json.dump(p.d, f, ensure_ascii=False, separators=(",", ":") if compatto else None)
        if testo.endswith("\n"):
            f.write("\n")


def disegna(p, f, classe, lato, verdi):
    """A sinistra la foto, a destra le classi con le piante."""
    k = round(CELLA / PX)
    g = np.kron(classe[::-1], np.ones((k, k), np.uint8))
    o = f[: lato * k, : lato * k].astype(np.uint8).copy()
    for v, c in COLORI.items():
        o[g == v] = c
    im = Image.fromarray(o)
    d = ImageDraw.Draw(im)
    for t, x, y, largo in verdi:
        a, b, r = (x + p.mezzo) / PX, (p.mezzo - y) / PX, largo / 2 / PX
        d.ellipse((a - r, b - r, a + r, b + r), fill=((10, 80, 30), (70, 100, 60), (150, 170, 130))[t], outline=(0, 40, 0))
    for s in p.d["sentieri"]:
        d.line([((x + p.mezzo) / PX, (p.mezzo - y) / PX) for x, y in coppie(s["points"])], fill=(255, 0, 0), width=3)
    due = Image.new("RGB", (im.width * 2, im.height))
    due.paste(Image.fromarray(f.astype(np.uint8)), (0, 0))
    due.paste(im, (im.width, 0))
    return due


if __name__ == "__main__":
    argomenti = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    dove = argomenti[argomenti.index("--anteprima") + 1] if "--anteprima" in argomenti else None
    if dove:
        del argomenti[argomenti.index("--anteprima"):][:2]
    paesi = [a for a in argomenti if not a.startswith("--") and a != dove]
    if not paesi:
        raise SystemExit(__doc__)
    for paese in paesi:
        solo_zone(paese) if "--solo-zone" in argomenti else solo_cancelli(paese) if "--solo-cancelli" in argomenti else elabora(paese, dove)
