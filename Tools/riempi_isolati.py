#!/usr/bin/env python3
"""
Rimette le case vere che mancano: gli isolati del DBT (e le parti di isolato) dove nel gioco c'era solo pavimento.

altezze_dbt.py scartava un isolato intero in tre casi: se un angolo usciva dal cerchio del paese; se il suo centro cadeva dentro
un altro edificio (il supermercato in mezzo alla corte); se ci stavano già case inventate ("procedurale"). A Copertino così
mancava quasi tutta la parte attorno alla piazza.

Per ogni isolato del DBT, su Resources/Salento/towns/<paese>.json:
  1. toglie le case inventate che ci stanno dentro: qui la sagoma vera c'è;
  2. dalla sagoma toglie i cortili, gli edifici che ci sono già, le vie, i binari, le strade fra i paesi e i posti liberati per
     i luoghi (clearRadius, clearArea, modelli); al bordo del paese la taglia;
  3. tiene i pezzi grandi almeno come una casa che anche la Carta Tecnica 1:5.000 disegna costruiti (due carte d'accordo; dove
     quella ha un buco vale il DBT) e che OpenStreetMap, più nuovo, non dà per piazza, parco, campo o parcheggio;
  4. segna i muri attaccati a un altro edificio (campo "comuni": niente porte e finestre), e toglie arredi, alberi, muri e
     targhe finiti dentro una casa.
Rilanciarlo non cambia niente.

Uso:   python3 Tools/riempi_isolati.py copertino [altri paesi...]     (oppure: --tutti; con --prova non scrive)
Poi, in quest'ordine: altezze_ctr.py <paesi> (altezze vere e divisione in case), genera_negozi.py --senza-insegne --fermi,
genera_minimappa.py --paesi <paesi>. Va dopo altezze_dbt.py, correggi_chiese.py, dettagli_citta.py e ferrovia.py. Richiede numpy.

Dati © Regione Puglia - SIT Puglia (DBT 2006, CTR 2008, CC BY 4.0).
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from altezze_ctr import QUI, RES, Riquadri, area, carta, coppie, dentro_tutti, distanze, posto, semplice  # noqa: E402
from altezze_dbt import ALTEZZA_MAX, ALTEZZA_MIN, INGOMBRI, allarga, dentro, differenza, scarica  # noqa: E402
from ferrovia import BANCHINA, FABBRICATO  # noqa: E402
from proiezione import Proiezione  # noqa: E402

PASSO = 1.0             # m fra i punti di prova dentro un isolato
AREA_CASA = 40.0        # sotto è un ritaglio, non una casa
SPESSORE = 3.0          # 2 x area / perimetro: una striscia più stretta è solo la differenza fra due carte
CORTILE = 20.0
COSTRUITO = 0.5         # quanta parte del pezzo dev'essere costruita anche per la Carta Tecnica
CARTA_VUOTA = 0.3       # sotto, la Carta Tecnica in quell'isolato non ha dati (46 isolati, tutti veri sulla foto aerea 2019)
APERTI = ("piazza", "parco", "campo", "parcheggio", "banchina")
STRADA_FUORI = 6.0      # mezza larghezza lasciata libera per le strade fra i paesi, col ciglio


def aperto(p):
    """Giro senza il punto ripetuto in fondo, antiorario."""
    g = [tuple(v) for v in p]
    g = g[:-1] if len(g) > 3 and g[0] == g[-1] else g
    return g if area(g + g[:1]) > 0 else g[::-1]


def punti_di(g, passo=PASSO):
    """Punti a griglia dentro un giro."""
    x0, x1, y0, y1 = min(p[0] for p in g), max(p[0] for p in g), min(p[1] for p in g), max(p[1] for p in g)
    xx, yy = np.meshgrid(np.arange(x0 + passo / 2, x1, passo), np.arange(y0 + passo / 2, y1, passo))
    q = np.stack([xx.ravel(), yy.ravel()], 1)
    return q[dentro_tutti(q, g)] if len(q) else q


def in_uno(q, giri):
    """Quali punti cadono in almeno uno dei giri."""
    si = np.zeros(len(q), bool)
    for g in giri:
        if len(g) >= 3 and not si.all():
            si |= dentro_tutti(q, g)
    return si


def meno(pezzi, b, k):
    """I pezzi meno il giro b. Il conto non vuole lati in comune: b si sposta di qualche
    millimetro, e si controlla la superficie; se non torna si riprova con b un po' più largo."""
    out = []
    for p in pezzi:
        if max(v[0] for v in p) < min(v[0] for v in b) or min(v[0] for v in p) > max(v[0] for v in b) or \
                max(v[1] for v in p) < min(v[1] for v in b) or min(v[1] for v in p) > max(v[1] for v in b):
            out.append(p)
            continue
        q = punti_di(p, max(0.5, math.sqrt(area(p + p[:1])) / 40))
        attesa = area(p + p[:1]) * (1 - dentro_tutti(q, b).mean()) if len(q) else 0
        k0 = int(np.argmax(distanze(p, b)))                    # si parte dall'angolo più lontano da b: sul filo, dentro e fuori si scambiano
        p, meglio = p[k0:] + p[:k0], None
        for giro in range(6):
            s = giro * 1.7 + k
            c = [(x + 0.0031 * math.sin(s + i * 1.3), y + 0.0029 * math.cos(s + 2 * i)) for i, (x, y) in enumerate(allarga(b, giro * 0.08) if giro else b)]
            try:
                r = [v for v in differenza(p, c) if len(v) >= 3]
            except (IndexError, KeyError, RecursionError):
                continue
            errore = abs(sum(abs(area(v + v[:1])) for v in r) - attesa)
            if meglio is None or errore < meglio[0]:
                meglio = (errore, r)
            if errore < 4 + 0.03 * attesa:
                break
        if meglio is None or meglio[0] > 15 + 0.1 * attesa:
            raise ValueError("ritaglio non riuscito")
        out += meglio[1]
    return out


def liscia(p):
    """Senza punti doppi, punti in fila e puntine larghe pochi centimetri."""
    p = [(round(x, 1), round(y, 1)) for x, y in p]
    fatto = False
    while not fatto and len(p) >= 3:
        fatto = True
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
            lu, lv = math.hypot(*u), math.hypot(*v)
            if lu < 0.15 or lv < 0.15 or abs(u[0] * v[1] - u[1] * v[0]) < 0.12 * max(lu, lv):
                del p[i]
                fatto = False
                break
    return p


def districa(p):
    """Un giro che si incrocia da solo di pochi centimetri (dopo l'arrotondamento): si toglie il vertice che basta a scioglierlo."""
    prove = [p[:i] + p[i + 1:] for i in range(len(p))]
    buone = [q for q in prove if len(q) >= 3 and semplice(q)]
    return min(buone, key=lambda q: abs(area(q) - area(p))) if buone else p


def senza_code(p):
    """Via le code strette (meno di 1,6 m) rimaste fra due edifici: si taglia dove due lati quasi si toccano e si tiene il pezzo grande."""
    for _ in range(12):
        n, trovato = len(p), None
        if n < 5:
            return p
        for i in range(n):
            a = p[i]
            for j in range(n):
                if j in (i, (i - 1) % n):
                    continue
                b, c = p[j], p[(j + 1) % n]
                l2 = (c[0] - b[0]) ** 2 + (c[1] - b[1]) ** 2 or 1e-9
                t = max(0.0, min(1.0, ((a[0] - b[0]) * (c[0] - b[0]) + (a[1] - b[1]) * (c[1] - b[1])) / l2))
                q = (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)
                if math.dist(a, q) > 1.6 or not dentro(((a[0] + q[0]) / 2, (a[1] + q[1]) / 2), p):
                    continue
                uno = [p[k % n] for k in range(i, (j if j >= i else j + n) + 1)] + [q]
                due = [q] + [p[k % n] for k in range(j + 1, (i if i > j else i + n) + 1)]
                s = sorted((abs(area(v + v[:1])), v) for v in (uno, due) if len(v) >= 3)
                if len(s) == 2 and s[0][0] < 0.35 * s[1][0] and 0.5 < s[0][0] and (trovato is None or s[0][0] > trovato[0]):
                    giro = sum(math.dist(s[0][1][k], s[0][1][k - 1]) for k in range(len(s[0][1])))
                    if 2 * s[0][0] / giro < 1.3:
                        trovato = (s[0][0], s[1][1])
        if not trovato:
            return p
        p = liscia(trovato[1])
    return p


def fascia(a, b, m):
    """Rettangolo attorno al tratto ab, largo m per parte e allungato di m/2 ai capi."""
    l = math.dist(a, b) or 1e-9
    u, v = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    e = m / 2
    return [(a[0] - u * e + v * m, a[1] - v * e - u * m), (b[0] + u * e + v * m, b[1] + v * e - u * m),
            (b[0] + u * e - v * m, b[1] + v * e + u * m), (a[0] - u * e - v * m, a[1] - v * e + u * m)]


def lungo(a, b, passo=1.0):
    n = max(1, int(math.dist(a, b) / passo))
    return [(a[0] + (b[0] - a[0]) * (k + 0.5) / n, a[1] + (b[1] - a[1]) * (k + 0.5) / n) for k in range(n)]


def corridoi(nome, d, mondo):
    """Vie, binari e strade fra i paesi: [(a, b, mezza larghezza)] in metri dal centro."""
    out = []
    for w in d["ways"]:
        p = coppie(w["points"])
        m = 4.0 if w["kind"] == "rail" else w["width"] / 2 + 0.3
        out += [(a, b, m) for a, b in zip(p, p[1:])]
    f = json.load(open(os.path.join(QUI, "sorgenti", "ferrovia.json"), encoding="utf-8"))
    p = coppie(f["binari"].get(nome, {}).get("punti", []))
    out += [(a, b, 5.0) for a, b in zip(p, p[1:])]
    t = next(t for t in mondo["towns"] if t["id"] == nome)
    cx, cz = Proiezione(mondo).gioco(t["lat"], t["lon"])
    r = zona.mezzo(d) + 60
    for s in json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"]:
        p = [(x - cx, z - cz) for x, z in coppie(s["points"])]
        out += [(a, b, STRADA_FUORI) for a, b in zip(p, p[1:]) if min(math.hypot(*a), math.hypot(*b)) < r]
    return out


def liberi(nome, d, mondo, cos0):
    """Posti che il gioco tiene sgombri per i luoghi (IsInsidePoiClearance) e dove c'è un modello: giri antiorari."""
    modelli = {f.split(".")[0] for f in os.listdir(os.path.join(RES, "Landmarks")) if not f.endswith(".meta")}
    out = []
    for p in mondo["pois"]:
        if p.get("town") != nome:
            continue
        x, y = posto(p, cos0, d)
        sagome = [s for s in (p.get("clearArea"), p.get("scavo")) if s]
        for s in sagome:
            g = [tuple(float(c) for c in v.split(",")) for v in s.split(";")]
            out.append(allarga(aperto([(x + a, y + b) for a, b in g]), 0.3))
        r = p.get("clearRadius") or 0
        if not r and p.get("modello", p["id"]) in modelli and not any(dentro((x, y), g) for g in out[-len(sagome):] if sagome):
            r = 2.5 if sagome else 0                           # il gioco toglie la casa che contiene il punto di un modello
        if not r and not sagome and p["landmark"] != "negozio":
            r = max(INGOMBRI.get(p["id"], (12, 12))) / 2 if p.get("modello", p["id"]) in modelli else 4.0   # un luogo non finisce dentro una casa
        if r:
            out.append([(x + (r + 0.5) * math.cos(k * math.pi / 8), y + (r + 0.5) * math.sin(k * math.pi / 8)) for k in range(16)])
    # torri, bastioni e fossati di una città murata (terrapieni.py): il DBT li dà per edifici, ma nel gioco sono mura (Mura.cs)
    f = json.load(open(os.path.join(QUI, "sorgenti", "terrapieni.json"), encoding="utf-8")).get(nome, {})
    out += [allarga(aperto(g["giro"]), 0.5) for g in f.get("strati", []) if g["genere"] in ("torre", "basamento", "fossato", "cava")]
    # stazione e banchina, come le sgombera ferrovia.py (toglierebbe tutta la casa che le tocca)
    f = json.load(open(os.path.join(QUI, "sorgenti", "ferrovia.json"), encoding="utf-8"))["scali"].get(nome, {})
    if f.get("fabbricato"):
        out += [allarga(aperto(coppie(p)), 1.0) for p in (f["fabbricato"], f["banchine"][0])]
    for p in mondo["pois"]:
        if p.get("town") == nome and p["landmark"] == "stazione" and p.get("modello") and not f.get("fabbricato"):
            c, s = math.cos(math.radians(p["heading"])), math.sin(math.radians(p["heading"]))
            for x0, x1, z0, z1 in (FABBRICATO, BANCHINA):
                g = [(x0 - 0.5, z0 - 0.5), (x1 + 0.5, z0 - 0.5), (x1 + 0.5, z1 + 0.5), (x0 - 0.5, z1 + 0.5)]
                out.append(aperto([(p["offset"]["x"] + x * c + z * s, p["offset"]["y"] - x * s + z * c) for x, z in g]))
    return out


def muri_comuni(p, altri):
    """Numeri dei lati di p attaccati (entro 40 cm) a un altro edificio per almeno il 90%."""
    out = []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        l = math.dist(a, b) or 1e-9
        n = ((b[1] - a[1]) / l * 0.4, -(b[0] - a[0]) / l * 0.4)
        q = [(x + n[0], y + n[1]) for x, y in lungo(a, b, 0.5)]
        if in_uno(np.array(q), altri).mean() >= 0.9:
            out.append(i)
    return out


def elabora(nome, mondo, cos0, scrivi=True):
    file = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(file, encoding="utf-8"))
    locale = lambda v: ((v[0] - d["centerLon"]) * 111320 * cos0, (v[1] - d["centerLat"]) * 110574)
    case = [(b, aperto(coppie(b["points"]))) for b in d["buildings"] if len(b["points"]) >= 6]
    vere = Riquadri([g for b, g in case if b["kind"] != "procedurale"], lambda g: g)
    inventate = [(b, g) for b, g in case if b["kind"] == "procedurale"]
    corpi = Riquadri([aperto(coppie(p)) for p in carta(nome, d, cos0)["corpi"]], lambda g: g)
    spiazzi = Riquadri([aperto(coppie(a["points"])) for a in d["areas"] if a["kind"] in APERTI and len(a["points"]) >= 6], lambda g: g)
    vie = Riquadri(corridoi(nome, d, mondo), lambda t: t[:2])
    sgomberi = Riquadri(liberi(nome, d, mondo, cos0), lambda g: g)

    nuovi, via, conto = [], set(), {"isolati": 0, "falliti": 0}
    for f in sorted(scarica(nome, d["centerLat"], d["centerLon"], zona.mezzo(d)), key=lambda f: f["rings"][0][0]):
        anelli = [[(*locale(v), v[2]) for v in r] for r in f["rings"] if len(r) >= 4]
        fuori = [r for r in anelli if area([v[:2] for v in r]) < 0]                     # in ArcGIS i giri esterni sono orari
        buchi = [aperto([v[:2] for v in r]) for r in anelli if area([v[:2] for v in r]) > CORTILE]
        for r in fuori:
            g = aperto([v[:2] for v in r])
            if area(g + g[:1]) < AREA_CASA or all(zona.fuori(d, *v) > 0 for v in g):
                continue
            q = punti_di(g)
            if not len(q):
                continue
            # i punti dove manca una casa: dentro l'isolato, non in un cortile, non già costruiti, non fuori dal paese
            cortili = [b for b in buchi if dentro(b[0], g) or dentro(b[len(b) // 2], g)]
            ci_sono = vere.vicino(g)
            quanti = PASSO * PASSO
            manca = ~in_uno(q, cortili) & ~in_uno(q, ci_sono) & (zona.fuori(d, q[:, 0], q[:, 1]) < 0)
            if manca.sum() * quanti < AREA_CASA:
                continue
            attorno = corpi.vicino(g)
            if attorno and in_uno(q, attorno).mean() < CARTA_VUOTA:
                attorno = []                                                             # qui la Carta Tecnica ha un buco: vale il DBT
            togli = cortili + [allarga(b, 0.15) for b in ci_sono]
            for a, b, m in vie.vicino(g, 8):
                l = math.dist(a, b) or 1e-9
                n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
                fila = np.array(lungo(a, b))
                k = max(0.0, m - 0.8)                                                    # la carreggiata, non il filo del marciapiede
                if any(dentro_tutti(fila + np.array(n) * o, g).sum() >= 2 for o in (-k, 0, k)):
                    togli.append(fascia(a, b, m))
            togli += sgomberi.vicino(g)
            try:
                pezzi = [g]
                centro = (sum(v[0] for v in g) / len(g), sum(v[1] for v in g) / len(g))
                if any(zona.fuori(d, *v) > 0 for v in g):                               # a cavallo del bordo: taglio dritto
                    x, y, raggio = min([(0.0, 0.0, d["radius"])] + zona.lobi(d), key=lambda z: math.dist(centro, z[:2]) - z[2])
                    l = math.dist(centro, (x, y)) or 1e-9
                    u, v = (centro[0] - x) / l, (centro[1] - y) / l
                    a, b, c = u * x + v * y + raggio - 0.5, 3000.0, (-v, u)
                    togli.insert(0, aperto([(u * i + c[0] * j, v * i + c[1] * j) for i, j in ((a, -b), (a + b, -b), (a + b, b), (a, b))]))
                for k, b in enumerate(togli):
                    pezzi = [p for p in meno(pezzi, b, k) if abs(area(p + p[:1])) > 6]
            except ValueError:
                conto["falliti"] += 1
                print(f"    {nome}: isolato di {area(g + g[:1]):.0f} m2 in ({centro[0]:.0f}, {centro[1]:.0f}) non ritagliato: restano vuoti {manca.sum() * quanti:.0f} m2")
                continue
            h = (f["qe"] or 0) - min(v[2] for v in r)
            buoni = []
            for p in pezzi:
                p = liscia(p)
                p = senza_code(p) if len(p) >= 3 else p
                if len(p) < 3:
                    continue
                s, giro = area(p + p[:1]), sum(math.dist(p[i], p[i - 1]) for i in range(len(p)))
                if s < AREA_CASA or 2 * s / giro < SPESSORE:
                    continue
                if not semplice(p):
                    p = districa(p)
                prove = punti_di(p)
                if attorno and in_uno(prove, attorno).mean() < COSTRUITO or in_uno(prove, spiazzi.vicino(p)).mean() > 0.5:
                    continue
                buoni.append(p)
            if not buoni:
                continue
            conto["isolati"] += 1
            for p in buoni:
                nuovi.append(({"levels": 0, "height": round(h, 1) if ALTEZZA_MIN <= h <= ALTEZZA_MAX else 0.0, "kind": "dbt", "name": "",
                               "points": [c for v in p + p[:1] for c in v]}, p))
            for b, k in inventate:
                if id(b) not in via and (dentro(tuple(np.mean(k, 0)), g) or any(in_uno(punti_di(k, 1.5), [p]).any() for p in buoni)):
                    via.add(id(b))

    # case inventate che toccano un isolato vero già presente, o senza niente di vero attorno: restano (qui non c'è di meglio)
    tutte = Riquadri([g for b, g in case if id(b) not in via] + [p for _, p in nuovi], lambda g: g)
    for b, p in nuovi:
        comuni = muri_comuni(p, [g for g in tutte.vicino(p) if g is not p])
        if comuni:
            b["comuni"] = comuni
    sopra = Riquadri([p for _, p in nuovi], lambda g: g)
    in_casa = lambda x, y, m=0.0: any(dentro_tutti([(x, y)], g)[0] or m and distanze([(x, y)], g)[0] < m for g in sopra.vicino([(x, y)], 1))
    prima = {k: len(d.get(k) or []) for k in ("oggetti", "muri", "targhe")}
    if nuovi:
        d["oggetti"] = [o for o in d["oggetti"] if o["kind"] == "paraurti" or not in_casa(o["x"], o["y"], 0.3)]
        d["targhe"] = [t for t in d.get("targhe", []) if not in_casa(*t["p"][:2])] if "targhe" in d else None
        if d["targhe"] is None:
            del d["targhe"]
        muri = []
        for m in d.get("muri", []):
            p, pezzo = coppie(m["points"]), []
            for a, b in zip(p, p[1:]):                                                   # restano i tratti fuori dalle case
                q = lungo(a, b)
                if sum(in_casa(*v, 0.4) for v in q) > 0.5 * len(q):
                    if len(pezzo) > 1:
                        muri.append(dict(m, points=[c for v in pezzo for c in v]))
                    pezzo = []
                else:
                    pezzo = (pezzo or [a]) + [b]
            if len(pezzo) > 1:
                muri.append(dict(m, points=[c for v in pezzo for c in v]))
        if "muri" in d:
            d["muri"] = muri
    d["buildings"] = [b for b in d["buildings"] if id(b) not in via] + [b for b, _ in nuovi]
    if scrivi and (nuovi or via):
        json.dump(d, open(file, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"  {nome}: {len(nuovi)} pezzi in {conto['isolati']} isolati, {sum(area(p + p[:1]) for _, p in nuovi):.0f} m2; via {len(via)} case inventate"
          f" (ne restano {len(inventate) - len(via)}), " + ", ".join(f"{prima[k] - len(d.get(k) or [])} {k}" for k in prima)
          + (f"; {conto['falliti']} isolati NON riusciti" if conto["falliti"] else ""), flush=True)
    return nuovi


def _verifica():
    q = [(0, 0), (20, 0), (20, 10), (0, 10)]
    somma = lambda v: round(sum(area(p + p[:1]) for p in v))
    assert somma(meno([q], [(5, 0), (10, 0), (10, 10), (5, 10)], 0)) == 150                   # stessi lati: non deve perdersi
    assert somma(meno([q], [(5, 3), (10, 3), (10, 7), (5, 7)], 0)) == 180                     # cortile
    assert meno([q], [(-5, -5), (30, -5), (30, 20), (-5, 20)], 0) == []
    giro = liscia([(0, 0), (5, 0), (10, 0), (10, 0.1), (10, 10), (0, 10)])
    assert len(giro) == 4 and abs(area(giro + giro[:1]) - 100) < 1, giro
    coda = [(0, 0), (10, 0), (10, 9), (25, 9), (25, 10), (0, 10)]
    assert abs(area(senza_code(coda) + senza_code(coda)[:1]) - 100) < 2, senza_code(coda)
    assert muri_comuni(q, [[(20, -5), (30, -5), (30, 15), (20, 15)]]) == [1]


def main(argv):
    _verifica()
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
    nomi = [a for a in argv if not a.startswith("--")]
    if "--tutti" in argv:
        nomi = sorted(f[:-5] for f in os.listdir(os.path.join(RES, "towns")) if f.endswith(".json"))
    if not nomi:
        sys.exit(__doc__)
    for n in nomi:
        elabora(n, mondo, cos0, "--prova" not in argv)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
