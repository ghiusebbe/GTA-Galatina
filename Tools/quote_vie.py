#!/usr/bin/env python3
"""
Quote VERE delle vie e dei piedi delle case dal Database Topografico della Regione Puglia (DBT 2006): ogni vertice delle aree
stradali (strati 51, 50 e 48) e delle case (strato 46, già in dbt_cache/<paese>.json) ha la sua quota sul mare.

    python3 Tools/quote_vie.py ugento [altri paesi...]     # poi: python3 Tools/genera_rilievo.py

Scrive Tools/dbt_cache/<paese>_quote.json: [[x, y, quota], ...] in metri dal centro (x = est, y = nord). genera_rilievo.py lo usa,
dove c'è, al posto delle quote al piede delle case della Carta Tecnica: quelle sono prese nell'angolo più basso di ogni isolato, e
in un paese in collina con le vie in cresta (Ugento) il terreno veniva anche quattro metri troppo basso.

    python3 Tools/quote_vie.py --riva santamaria          # solo la riva: spiagge, scogli e opere portuali (strati 27 e 31)

Con --riva scrive Tools/dbt_cache/<paese>_riva.json: le quote dei bordi di spiagge, scogli e moli, sul lato dell'acqua e su quello
della terra. Servono dove il lungomare ha il suo livello ("lungomare" in sorgenti/terrapieni.json).

    python3 Tools/quote_vie.py --carta torrecolimena      # solo le quote confermate dalla Carta Tecnica

Con --carta tiene, delle quote del DBT, solo quelle che la Carta Tecnica 1:5.000 conferma (bordi delle strade, case e punti a terra,
entro CONFERMA metri), e ci aggiunge quelle della carta. Serve a Torre Colimena: lì il DBT mescola due rilievi che si incrociano, uno
storto (un metro e mezzo troppo alto a sud e troppo basso a nord, lo stesso dei piedi delle case) e uno buono. Quello buono concorda
coi punti a terra della campagna attorno e col satellite dove non ci sono tetti.

I bordi delle vie corrono spesso su un muro: il punto si sposta di 35 cm verso la strada (o fuori dalla casa), così si sa di quale
livello è la quota. Ogni lato lungo si divide in pezzi da 8 metri. Per riscaricare cancella il file.
Dati © Regione Puglia - SIT Puglia (DBT Multiscala 2006).
"""
import json
import math
import os
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import altezze_ctr  # noqa: E402
import altezze_dbt  # noqa: E402
import zona  # noqa: E402

VIE = (51, 50, 48)          # circolazione veicolare, pedonale, viabilità mista secondaria
RIVA = (27, 31)             # spiagge e scogli, opere portuali
DENTRO, PASSO = 0.35, 8.0
CARTA_VIE, CARTA_CASE, CARTA_TERRA = ("21630000", "21620000"), ("31110000",), ("67110000",)      # strati della Carta Tecnica con la quota a terra
CARTA_SUOLI = ("31620000", "31630000", "31670000", "87210000", "87340000", "87410000", "87510000")   # ... marciapiedi, cortili, aiuole, incolto: fino alla riva
CONFERMA, VICINO = 0.4, 8.0                 # --carta: quanto può scostarsi una quota del DBT da quelle della carta, entro quanti metri


def lungo(giro, verso, passo):
    """Punti lungo il giro, spostati di DENTRO: verso = 1 all'interno, -1 all'esterno."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(giro, giro[1:]))
    s = DENTRO * verso * (1 if area > 0 else -1)
    for a, b in zip(giro, giro[1:]):
        lato = math.dist(a[:2], b[:2])
        if lato < 0.3 or min(a[2], b[2]) < 0.5:
            continue
        n = max(1, round(lato / passo)) if passo else 1
        for k in range(n):
            u = (k + 0.5) / n
            x, y, z = (a[c] + (b[c] - a[c]) * u for c in range(3))
            yield [round(x - (b[1] - a[1]) / lato * s, 1), round(y + (b[0] - a[0]) / lato * s, 1), round(z, 2)]


def della_carta(t, cos0):
    """Quote a terra della Carta Tecnica attorno a un paese: (vie, suoli e punti a terra; case), in metri dal centro."""
    mezzo = zona.mezzo(t) + 50
    fogli = json.load(open(os.path.join(altezze_ctr.CACHE, t["id"] + ".json"), encoding="utf-8"))["fogli"]
    vie, case = set(), set()

    def metri(v):
        lon, lat = altezze_ctr.da_utm(*v[:2])
        return (lon - t["lon"]) * 111320.0 * cos0, (lat - t["lat"]) * 110574.0, v[2]

    for e in fogli:
        f = altezze_ctr.scarica(f"download/CTR/SHP/{e[:3]}/{e}_ctr.zip", os.path.join(altezze_ctr.CACHE, "fogli", e + "_ctr.zip"))
        if not f:
            continue
        z = zipfile.ZipFile(f)
        for coda, codici, dove in (("_lin", CARTA_VIE, vie), ("_pol", CARTA_CASE, case), ("_pol", CARTA_SUOLI, vie), ("_poi", CARTA_TERRA, vie)):
            for parti, codice in altezze_ctr.leggi_shp(z, coda):
                for parte in parti if codice in codici else ():
                    q = [metri(v) for v in parte]
                    if max(abs(q[0][0]), abs(q[0][1])) > mezzo:
                        continue
                    if len(q) == 1:
                        dove.add(tuple(round(c, 1) for c in q[0][:2]) + (round(q[0][2], 2),))
                    for a, b in zip(q, q[1:]):
                        n = max(1, round(math.dist(a[:2], b[:2]) / PASSO))
                        for k in range(n):
                            x, y, h = (a[c] + (b[c] - a[c]) * (k + 0.5) / n for c in range(3))
                            dove.add((round(x, 1), round(y, 1), round(h, 2)))
    return vie, case


def confermate(t, cos0, punti):
    """Le quote del DBT che la Carta Tecnica conferma, più quelle delle vie, dei suoli e dei punti a terra della carta."""
    vie, case = della_carta(t, cos0)
    celle = {}
    for p in vie | case:
        celle.setdefault((int(p[0] // VICINO), int(p[1] // VICINO)), []).append(p)
    buoni = set(vie)
    for p in punti:
        i, j = int(p[0] // VICINO), int(p[1] // VICINO)
        q = sorted(c[2] for a in (-1, 0, 1) for b in (-1, 0, 1) for c in celle.get((i + a, j + b), ()) if math.dist(c[:2], p[:2]) < VICINO)
        if q and abs(q[len(q) // 2] - p[2]) < CONFERMA:
            buoni.add(tuple(p))
    print(f"{t['id']}: la Carta Tecnica conferma {len(buoni) - len(vie)} quote del DBT su {len(punti)}, e ne aggiunge {len(vie)}")
    return buoni


def riva(argv, paesi, cos0):
    for nome in argv:
        t = paesi[nome]
        f = os.path.join(altezze_dbt.CACHE, nome + "_riva.json")
        if os.path.exists(f):
            print(f"{nome}: c'è già {os.path.relpath(f)}")
            continue
        mezzo = zona.mezzo(t) + 50
        dlat, dlon = mezzo / 110574.0, mezzo / (111320.0 * cos0)
        punti = set()
        for k in RIVA:
            for o in altezze_dbt.interroga(t["lon"] - dlon, t["lat"] - dlat, t["lon"] + dlon, t["lat"] + dlat, strato=k, campi="OBJECTID"):
                for r in o["geometry"]["rings"]:
                    punti |= {(round((p[0] - t["lon"]) * 111320.0 * cos0, 1), round((p[1] - t["lat"]) * 110574.0, 1), round(p[2], 2)) for p in r}
        punti = sorted(p for p in punti if zona.fuori(t, p[0], p[1]) < 50)
        json.dump(punti, open(f, "w"), separators=(",", ":"))
        print(f"{nome}: {len(punti)} quote sulla riva, {os.path.getsize(f) // 1024} KB")


def main(argv):
    mondo = json.load(open(os.path.join(altezze_dbt.RES, "world.json"), encoding="utf-8-sig"))
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
    paesi = {t["id"]: t for t in mondo["towns"]}
    if "--riva" in argv:
        riva([a for a in argv if a != "--riva"], paesi, cos0)
        return
    carta = "--carta" in argv
    for nome in (a for a in argv if a != "--carta"):
        t = paesi[nome]
        f = os.path.join(altezze_dbt.CACHE, nome + "_quote.json")
        if os.path.exists(f):
            print(f"{nome}: c'è già {os.path.relpath(f)}")
            continue
        mezzo = zona.mezzo(t) + 50                          # anche i lobi: il quartiere della stazione di Tuglie
        dlat, dlon = mezzo / 110574.0, mezzo / (111320.0 * cos0)
        locale = lambda giro: [((p[0] - t["lon"]) * 111320.0 * cos0, (p[1] - t["lat"]) * 110574.0, p[2]) for p in giro]
        with ThreadPoolExecutor(3) as gruppo:
            strati = gruppo.map(lambda k: altezze_dbt.interroga(t["lon"] - dlon, t["lat"] - dlat, t["lon"] + dlon, t["lat"] + dlat, strato=k,
                                                                campi="OBJECTID"), VIE)
            vie = {(k, o["attributes"]["OBJECTID"]): o["geometry"]["rings"] for k, s in zip(VIE, strati) for o in s}
        punti = [p for rings in vie.values() for r in rings for p in lungo(locale(r), 1, PASSO)]
        quante = len(punti)
        for casa in altezze_dbt.scarica(nome, t["lat"], t["lon"], t["radius"]):
            punti += [p for r in casa["rings"] for p in lungo(locale(r), -1, 0)]
        if carta:
            punti = confermate(t, cos0, sorted({tuple(p) for p in punti}))
        punti = sorted({tuple(p) for p in punti if zona.fuori(t, p[0], p[1]) < 50})
        json.dump(punti, open(f, "w"), separators=(",", ":"))
        print(f"{nome}: {quante} quote sulle vie, {len(punti)} in tutto, {os.path.getsize(f) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
