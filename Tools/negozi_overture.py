#!/usr/bin/env python3
"""
Aggiunge a Tools/negozi_<paese>.json i locali veri che OpenStreetMap non ha, presi da Overture Maps (tema "places", licenza
CDLA-Permissive 2.0): dove si mangia e si beve (bar, caffè, pizzerie, ristoranti, pub, gelaterie, pasticcerie, panifici) e, con
--negozi, le altre botteghe (alimentari, tabacchi, abbigliamento, parrucchieri, ferramenta...). Poi genera_negozi.py
--senza-insegne --fermi li mette sulle facciate.

Uso:
  python3 Tools/negozi_overture.py --scarica [2026-12-16.0]      (serve pyarrow; 1,5 MB in Tools/overture_cache/, non in git)
  python3 Tools/negozi_overture.py <paese> [paese...] [--negozi] [--sicuro 0.9] [--prova]   (--prova: elenca soltanto)

Scarta: i chiusi, quelli poco sicuri (confidence sotto 0,7, o il numero dopo --sicuro), quelli con l'indirizzo in un altro comune o lontano dalla loro via, i
doppioni fra loro e con quelli che il paese ha già, e i nomi in "scartati" nel file del paese (non sono locali, o non sono lì).
I nomi storpiati sono automatici (negozi_auto.py): vanno riletti e corretti a mano. Le voci già presenti non si toccano.
"""
import difflib
import json
import math
import os
import re
import sys
import zlib

import zona
from negozi_auto import CATEGORY_WORDS, HERE, KINDS, PALETTE, RES, parody, split_category, strip_accents, tweak_word

CACHE = os.path.join(HERE, "overture_cache", "salento.json")
AREA = (17.60, 39.75, 18.55, 40.50)          # lon min, lat min, lon max, lat max
BUCKET = "https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/"
SICURO = 0.7
NOTA = ("Attività vere (OpenStreetMap, o Overture Maps dove c'è 'fonte') nella loro posizione, con nome storpiato e insegna disegnata da zero. "
        "'ispirato_a' = nome reale, solo per riferimento. 'scartati' = nomi di Overture da non prendere. Poi: python3 Tools/genera_negozi.py")

# categoria di Overture -> tipo di negozi_auto.KINDS; quello che non c'è (cantine, salumerie, camion...) non si prende
TIPI = {
    "bar": "bar", "cocktail_bar": "bar", "lounge": "bar", "dive_bar": "bar", "bar_tabac": "bar", "hookah_bar": "bar", "tiki_bar": "bar",
    "champagne_bar": "bar", "wine_bar": "wine", "cafe": "cafe", "coffee_shop": "cafe", "tea_room": "cafe", "internet_cafe": "cafe",
    "pub": "pub", "irish_pub": "pub", "beer_bar": "pub", "gastropub": "pub", "brewery": "pub", "beer_garden": "pub",
    "fast_food_restaurant": "fast_food", "sandwich_shop": "fast_food", "burger_restaurant": "fast_food", "doner_kebab_restaurant": "fast_food",
    "piadina_restaurant": "fast_food", "chicken_restaurant": "fast_food", "poke_restaurant": "fast_food", "diner": "fast_food",
    "ice_cream_shop": "ice_cream", "gelato_shop": "ice_cream", "frozen_yogurt_shop": "ice_cream",
    "bakery": "bakery", "dessert_shop": "pastry", "cupcake_shop": "pastry", "chocolatier": "pastry",
    "bistro": "restaurant", "tapas_bar": "restaurant", "steakhouse": "restaurant", "cafeteria": "restaurant",
}
# con --negozi: le botteghe. Restano fuori uffici, banche, medici, magazzini edili, concessionarie e i "shopping" senza un mestiere
BOTTEGHE = {
    "clothing_store": "clothes", "womens_clothing_store": "clothes", "mens_clothing_store": "clothes", "childrens_clothing_store": "clothes",
    "fashion_and_apparel_store": "clothes", "lingerie_store": "clothes", "swimwear_store": "clothes", "bridal_shop": "clothes",
    "fashion_boutique": "boutique", "fabric_store": "clothes", "sewing_and_alterations": "clothes", "shoe_store": "shoes",
    "fashion_accessories_store": "bag", "luggage_store": "bag", "jewelry_store": "jewelry", "eyewear_store": "optician",
    "grocery_store": "convenience", "food_and_beverage_store": "convenience", "specialty_foods_store": "deli", "health_food_store": "deli",
    "cheese_shop": "deli", "delicatessen": "deli", "butcher_shop": "butcher", "fishmonger": "seafood", "produce_store": "greengrocer",
    "liquor_store": "wine", "tobacco_shop": "tobacco", "smoke_and_vape_store": "tobacco", "newspaper_and_magazines_store": "newsagent",
    "bookstore": "books", "office_supply_store": "stationery", "arts_crafts_and_hobby_store": "stationery", "printing_service": "copyshop",
    "toy_store": "toys", "gift_shop": "gift", "flowers_and_gifts_store": "florist", "florist": "florist", "nursery_and_gardening_store": "florist",
    "furniture_store": "furniture", "mattress_store": "furniture", "lighting_store": "furniture", "home_goods_store": "variety_store",
    "department_store": "variety_store", "hardware_store": "hardware", "home_improvement_store": "hardware", "electronics_store": "electronics",
    "computer_store": "electronics", "appliance_store": "electronics", "mobile_phone_store": "mobile_phone",
    "beauty_supply_store": "cosmetics", "cosmetics_and_fragrance_store": "cosmetics", "drugstore": "cosmetics", "pet_store": "pet",
    "pet_groomer": "pet", "sporting_goods_store": "sports", "sportswear_store": "sports", "bike_store": "sports", "hunting_and_fishing_store": "sports",
    "musical_instrument_store": "music", "camera_and_photography_store": "photo", "event_photography_service": "photo", "photography_service": "photo",
    "hair_salon": "hairdresser", "barber": "hairdresser", "beauty_salon": "beauty", "laundromat": "laundry", "dry_cleaning": "laundry",
    "laundry_service": "laundry",
}
# il comune scritto nell'indirizzo, dove non è il nome del paese
COMUNI = {"noha": "galatina", "torrecolimena": "manduria", "santamaria": "nardo", "sanfoca": "melendugno", "torresangiovanni": "ugento",
          "sancataldo": "lecce", "frigole": "lecce", "leuca": "castrignano del capo"}


def scarica(versione):
    """Legge dai file pubblici solo i pezzi che toccano il Salento (richieste HTTP a intervalli)."""
    import io
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor

    import pyarrow.parquet as pq

    def prendi(url, da=None, a=None):
        r = urllib.request.Request(url, headers={"User-Agent": "salento-map-importer/1.0", **({"Range": f"bytes={da}-{a}"} if da is not None else {})})
        for volta in range(4):
            try:
                return urllib.request.urlopen(r, timeout=90).read()
            except OSError:
                if volta == 3:
                    raise

    class Remoto(io.RawIOBase):
        def __init__(self, nome, lungo):
            self.url, self.lungo, self.qui = BUCKET + nome, lungo, 0

        def seekable(self):
            return True

        def readable(self):
            return True

        def tell(self):
            return self.qui

        def seek(self, o, da=0):
            self.qui = (0, self.qui, self.lungo)[da] + o
            return self.qui

        def read(self, n=-1):
            n = self.lungo - self.qui if n < 0 else n
            d = prendi(self.url, self.qui, self.qui + n - 1) if n else b""
            self.qui += len(d)
            return d

        def readinto(self, b):
            d = self.read(len(b))
            b[:len(d)] = d
            return len(d)

    if not versione:
        versione = sorted(re.findall(r"release/([^/<]+)/", prendi(BUCKET + "?list-type=2&prefix=release/&delimiter=/").decode()))[-1]
    elenco = prendi(f"{BUCKET}?list-type=2&prefix=release/{versione}/theme=places/type=place/").decode()
    file = list(zip(re.findall(r"<Key>([^<]+)", elenco), map(int, re.findall(r"<Size>(\d+)", elenco))))
    x0, y0, x1, y1 = AREA

    def gruppi(f):
        md = pq.ParquetFile(Remoto(*f)).metadata
        nomi = [md.row_group(0).column(j).path_in_schema for j in range(md.num_columns)]
        col = [nomi.index("bbox." + c) for c in ("xmin", "xmax", "ymin", "ymax")]
        st = [[md.row_group(g).column(j).statistics for j in col] for g in range(md.num_row_groups)]
        return [(f, md, g) for g, (a, b, c, d) in enumerate(st) if a.min <= x1 and b.max >= x0 and c.min <= y1 and d.max >= y0]

    def leggi(q):
        f, md, g = q
        righe = pq.ParquetFile(Remoto(*f), metadata=md).read_row_group(g, columns=["names", "taxonomy", "confidence", "bbox", "operating_status", "addresses"])
        out = []
        for r in righe.to_pylist():
            lon, lat, t = r["bbox"]["xmin"], r["bbox"]["ymin"], r["taxonomy"] or {}
            if x0 <= lon <= x1 and y0 <= lat <= y1 and ((t.get("hierarchy") or [""])[0] == "food_and_drink" or t.get("primary") in BOTTEGHE) and (r["names"] or {}).get("primary"):
                via = (r["addresses"] or [{}])[0]
                out.append({"nome": r["names"]["primary"], "tipo": t["primary"], "sicuro": round(r["confidence"], 3), "stato": r["operating_status"],
                            "lat": round(lat, 6), "lon": round(lon, 6), "via": via.get("freeform") or "", "comune": via.get("locality") or ""})
        return out

    with ThreadPoolExecutor(8) as ex:
        pezzi = [q for l in ex.map(gruppi, file) for q in l]
        posti = [p for l in ex.map(leggi, pezzi) for p in l]
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump({"versione": versione, "posti": posti}, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"Overture {versione}: {len(posti)} locali e botteghe -> {CACHE}")


def parole(nome):
    """Le parole proprie di un nome, senza categoria, articoli e società: per riconoscere i doppioni."""
    p = re.findall(r"[a-z0-9]+", strip_accents(nome.lower().replace("’", "'")))
    vuote = {strip_accents(c) for c in CATEGORY_WORDS} | {"di", "da", "de", "del", "della", "dei", "la", "il", "lo", "le", "i", "e", "l", "srl", "srls", "s", "r", "snc", "sas"}
    return [q for q in p if q not in vuote] or p


def simili(a, b):
    a, b = parole(a), parole(b)
    return bool(a and b) and (set(a) <= set(b) or set(b) <= set(a) or difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio() > 0.8)


def distanza(x, y, punti):
    meglio = 1e9
    for i in range(0, len(punti) - 3, 2):
        ax, ay, bx, by = punti[i:i + 4]
        q = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
        t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / q))
        meglio = min(meglio, math.hypot(ax + (bx - ax) * t - x, ay + (by - ay) * t - y))
    return meglio


def dalla_via(x, y, via, vie):
    """Metri dalla via scritta nell'indirizzo, None se nel paese non c'è (si confronta l'ultima parola del nome)."""
    p = [q for q in re.findall(r"[a-z]+", strip_accents(via.lower())) if len(q) > 3 and q not in ("viale", "piazza", "largo", "corso", "vico", "strada", "angolo")]
    d = [distanza(x, y, w["points"]) for w in vie if w.get("name") and p and strip_accents(w["name"].lower()).split()[-1] in p]
    return min(d) if d else None


def candidati(paese, mondo, posti, spec, negozi=False, sicuro=SICURO):
    d = next(t for t in mondo["towns"] if t["id"] == paese)
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
    vie = json.load(open(os.path.join(RES, "towns", paese + ".json"), encoding="utf-8"))["ways"]
    comune = COMUNI.get(paese, strip_accents(d["name"].lower()))
    qui = lambda lat, lon: ((lon - d["lon"]) * 111320 * cos0, (lat - d["lat"]) * 110574)
    del_paese = {comune.split()[0], paese}
    presi = [(n["ispirato_a"], *qui(n["lat"], n["lon"])) for n in spec["negozi"] if "lat" in n and n.get("ispirato_a")]
    out = []
    for p in sorted(posti, key=lambda p: -p["sicuro"]):
        tipo = BOTTEGHE.get(p["tipo"]) if negozi else TIPI.get(p["tipo"], "restaurant" if p["tipo"].endswith("restaurant") else None)
        if not tipo or p["stato"] == "permanently_closed" or p["sicuro"] < sicuro or p["nome"] in spec.get("scartati", ()):
            continue
        x, y = qui(p["lat"], p["lon"])
        if zona.fuori(d, x, y) > 0:
            continue
        scritto = strip_accents(p["comune"].lower())
        if scritto and not (comune.split()[0] in scritto or paese in scritto.replace(" ", "")):
            continue
        lontano = dalla_via(x, y, p["via"], vie)
        if lontano is not None and lontano > 90:
            continue
        # stesso nome (tolti "bar", "pizzeria", il paese...) = stesso locale, dovunque sia il punto; nomi solo simili: se sono vicini
        suo = set(parole(p["nome"])) - del_paese
        if any((suo and suo == set(parole(n)) - del_paese) or math.hypot(x - a, y - b) < 250 and simili(p["nome"], n) for n, a, b in presi):
            continue
        presi.append((p["nome"], x, y))
        out.append({**p, "kind": tipo, "lontano": lontano})
    return out


def scrivi(spec, percorso):
    """Il file del paese, coi rientri che aveva (non sono uguali dappertutto)."""
    riga = open(percorso, encoding="utf-8").read().split("\n")[1] if os.path.exists(percorso) else " "
    with open(percorso, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=len(riga) - len(riga.lstrip()) or 1)
        f.write("\n")


def main():
    arg = [a for a, prima in zip(sys.argv[1:], sys.argv) if not a.startswith("--") and prima != "--sicuro"]
    sicuro = float(sys.argv[sys.argv.index("--sicuro") + 1]) if "--sicuro" in sys.argv else SICURO
    if "--scarica" in sys.argv:
        return scarica(arg[0] if arg else None)
    if not arg:
        sys.exit(__doc__)
    posti = json.load(open(CACHE, encoding="utf-8"))["posti"]
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    for paese in arg:
        percorso = os.path.join(HERE, f"negozi_{paese}.json")
        spec = json.load(open(percorso, encoding="utf-8")) if os.path.exists(percorso) else {"town": paese, "note": NOTA, "negozi": []}
        nuovi, usati = candidati(paese, mondo, posti, spec, "--negozi" in sys.argv, sicuro), {n["id"] for n in spec["negozi"]}
        print(f"{paese}: {len(nuovi)} locali nuovi, {len(spec['negozi'])} già presenti")
        for p in nuovi:
            if "--prova" in sys.argv:
                print(f"  {p['sicuro']:.2f} {p['kind']:10} {p['nome']} | {p['via']}" + (f" ({p['lontano']:.0f} m)" if p["lontano"] is not None else ""))
                continue
            parola, icona, motto = KINDS[p["kind"]]
            if p["tipo"] == "pizza_restaurant":
                parola, icona, motto = "Pizzeria", "pizza", "pizze · rustici · panzerotti"
            cat, resto = split_category(p["nome"], parola)
            nuovo = parody(resto)
            if nuovo.strip().lower() == resto.strip().lower():
                nuovo = tweak_word(nuovo)
            sid = f"{paese}_" + re.sub(r"[^a-z0-9]+", "_", strip_accents(nuovo.lower())).strip("_")[:28]
            while sid in usati:
                sid += "_2"
            usati.add(sid)
            sfondo, testo = PALETTE[zlib.crc32(nuovo.encode()) % len(PALETTE)]
            spec["negozi"].append({"id": sid, "kind": p["kind"], "nome": cat, "titolo": nuovo.upper(), "motto": motto, "icona": icona, "sfondo": sfondo,
                                   "testo": testo, "lat": p["lat"], "lon": p["lon"], "ispirato_a": p["nome"], "fonte": "overture"})
        if "--prova" not in sys.argv and nuovi:
            scrivi(spec, percorso)


if __name__ == "__main__":
    main()
