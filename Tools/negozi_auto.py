#!/usr/bin/env python3
"""
Crea in automatico Tools/negozi_<paese>.json con le attività vere di un paese (da OpenStreetMap)
e un nome "storpiato" per ciascuna (es. "Bar Keys" -> "Bar Chiavi", "Conad" -> "Conat").
I nomi vanno SEMPRE riletti: tweak_word scambia una lettera, e va bene solo per cognomi e marche (Moscara -> Moscarda). Una parola
comune resta scritta giusta, o diventa un'altra parola vera e vicina (La Tipografia -> La Stamperia, non "La Tipoglafia").
Anche i sinonimi vanno controllati: articolo e genere non cambiano da soli (L'Isola -> "Il Scoglio", La Dolce -> "La Zuccherino").
Poi genera_negozi.py disegna le insegne e li mette al loro posto.

Uso:  python3 Tools/negozi_auto.py <paese> <file.osm> [--sovrascrivi]

Se Tools/negozi_<paese>.json esiste già, le voci già presenti (anche corrette a mano) NON vengono toccate:
vengono aggiunte solo le attività nuove. Con --sovrascrivi si riparte da zero.
I nomi automatici sono un punto di partenza: rileggili e correggili a mano dove serve.
"""
import json
import math
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")

# tipi di attività da includere -> (parola sull'insegna, icona, motto)
KINDS = {
    "bar": ("Bar", "tazza", "caffè · aperitivi"), "cafe": ("Caffè", "tazza", "caffè · cornetti · pasticciotti"),
    "pub": ("Pub", "boccale", "birre · panini"), "restaurant": ("Ristorante", "piatto", "cucina salentina"),
    "fast_food": ("Rosticceria", "pizza", "pizze · rustici · panzerotti"), "ice_cream": ("Gelateria", "cono", "gelati · spumoni"),
    "pastry": ("Pasticceria", "dolce", "pasticciotti · dolci salentini"), "bakery": ("Panificio", "pane", "pane · friselle · pizzi"),
    "confectionery": ("Dolciumi", "dolce", "dolci · confetti"), "deli": ("Alimentari", "formaggio", "prodotti tipici"),
    "butcher": ("Macelleria", "fiamma", "carne · fornello"), "seafood": ("Pescheria", "goccia", "pesce fresco"),
    "greengrocer": ("Frutta e verdura", "frutta", "frutta · verdura"), "wine": ("Enoteca", "bottiglia", "vini del Salento"),
    "beverages": ("Bevande", "bottiglia", "bevande · vini"), "alcohol": ("Enoteca", "bottiglia", "vini · liquori"),
    "supermarket": ("Supermercato", "carrello", "spesa di tutti i giorni"), "convenience": ("Market", "carrello", "alimentari · casa"),
    "clothes": ("Abbigliamento", "maglia", "moda donna · uomo"), "shoes": ("Calzature", "borsa", "scarpe · borse"),
    "bag": ("Borse", "borsa", "borse · accessori"), "jewelry": ("Gioielleria", "anello", "oro · argento"),
    "gift": ("Regali", "regalo", "idee regalo"), "books": ("Libreria", "libro", "libri · eventi"),
    "stationery": ("Cartoleria", "matita", "cartoleria · scuola"), "newsagent": ("Edicola", "giornale", "giornali · riviste"),
    "tobacco": ("Tabacchi", "T", "sali e tabacchi"), "mobile_phone": ("Telefonia", "telefono", "smartphone · ricariche"),
    "telecommunication": ("Telefonia", "telefono", "telefonia · internet"), "electronics": ("Elettronica", "telefono", "elettronica · casa"),
    "optician": ("Ottica", "occhiali", "occhiali · lenti"), "hairdresser": ("Parrucchiere", "forbici", "taglio · piega"),
    "beauty": ("Estetica", "goccia", "bellezza · benessere"), "cosmetics": ("Profumeria", "goccia", "cosmesi · profumi"),
    "chemist": ("Profumeria", "goccia", "cosmesi · casa"), "florist": ("Fiori", "frutta", "fiori · piante"),
    "pet": ("Animali", "zampa", "tutto per gli animali"), "hardware": ("Ferramenta", "matita", "ferramenta · casalinghi"),
    "variety_store": ("Bazar", "regalo", "casalinghi · regali"), "furniture": ("Arredamento", "casa", "mobili · arredo"),
    "sports": ("Sport", "maglia", "articoli sportivi"), "toys": ("Giocattoli", "regalo", "giochi · giocattoli"),
    "copyshop": ("Copisteria", "giornale", "stampe · fototessere"), "photo": ("Foto", "occhiali", "foto · stampe"),
    "estate_agent": ("Immobiliare", "casa", "case nel Salento"), "travel_agency": ("Viaggi", "casa", "viaggi · vacanze"),
    "laundry": ("Lavanderia", "goccia", "lavanderia · stireria"), "dry_cleaning": ("Lavanderia", "goccia", "lavanderia · stireria"),
    "boutique": ("Boutique", "maglia", "moda"), "fashion_accessories": ("Accessori", "borsa", "accessori moda"),
    "music": ("Musica", "libro", "dischi · strumenti"), "kiosk": ("Chiosco", "giornale", "giornali · bibite"),
}
CATEGORY_WORDS = {"bar", "caffè", "caffe", "café", "cafe", "pub", "ristorante", "trattoria", "osteria", "pizzeria",
                  "rosticceria", "gelateria", "pasticceria", "panificio", "forno", "macelleria", "pescheria", "enoteca",
                  "salumeria", "alimentari", "supermercato", "market", "libreria", "cartoleria", "edicola", "tabacchi",
                  "tabaccheria", "ottica", "parrucchiere", "barbiere", "profumeria", "ferramenta", "gioielleria",
                  "abbigliamento", "calzature", "boutique", "cremeria", "focacceria", "paninoteca", "braceria", "agenzia",
                  "lavanderia", "fiori", "fioreria", "chiosco", "cantina", "cantine", "frutteria", "macelleria-fornello",
                  "restaurant", "parrucchieri", "parrucchiera", "barbieria", "barberia", "ristoranti", "pizzerie",
                  "bistrot", "bistro", "wine", "cocktail", "caffetteria", "pasticcerie", "panetteria", "pescheria",
                  "salumeria", "gastronomia", "polleria", "pedicure", "manicure", "estetica", "store", "shop", "boutique",
                  "s.r.l.", "srl", "snc", "s.n.c.", "sas"}
STOP = {"di", "del", "della", "dei", "degli", "delle", "da", "dal", "e", "&", "la", "il", "lo", "le", "l'", "i", "gli",
        "the", "of", "and", "a", "al", "alla", "in", "n.", "snc", "srl", "s.r.l.", "sas", "-", "·", "de", "lu", "li"}

# catene e marchi nazionali: storpiatura fissa
CHAINS = {
    "conad": "Conat", "despar": "Desper", "eurospin": "Eurospan", "md": "ME", "lidl": "Lindl", "coop": "Cooop",
    "carrefour": "Carrefur", "famila": "Familia", "dok": "Dak", "pam": "Pum", "tigre": "Leopardo", "sigma": "Omega",
    "ovs": "UVS", "tezenis": "Tezenys", "calzedonia": "Calzetonia", "intimissimi": "Intimissimo", "yamamay": "Yamamai",
    "kiko": "Kika", "tim": "Tum", "vodafone": "Vodafon", "wind": "Vento", "wind tre": "Vento Quattro", "windtre": "Vento Quattro",
    "iliad": "Iliade", "unieuro": "Uniaureo", "euronics": "Euronix", "expert": "Esperto", "acqua & sapone": "Acqua & Shampoo",
    "acqua e sapone": "Acqua & Shampoo", "tigotà": "Tigotò", "benetton": "Benettone", "piazza italia": "Piazza Italica",
    "pittarello": "Pittarella", "original marines": "Original Marinai", "bata": "Beta", "carpisa": "Carapace",
    "celio": "Cielo", "mcdonald's": "McRonald's", "burger king": "Burger Re", "kfc": "KFP", "zara": "Zaro",
    "h&m": "H&N", "primark": "Primarc", "decathlon": "Pentathlon", "mondadori": "Mondadoro", "feltrinelli": "Feltrinello",
    "giunti al punto": "Giunti al Puntino", "acqua&sapone": "Acqua & Shampoo", "sisley": "Sisly", "kasanova": "Casanova",
    "flying tiger": "Flying Lion", "pandora": "Pandoro", "swarovski": "Swarowsky", "geox": "Geix", "nike": "Nika",
    "adidas": "Adidos", "foot locker": "Foot Docker", "terranova": "Terraveccia", "alcott": "Alcot", "bershka": "Berska",
    "stroili": "Stroilo", "brico": "Bricco", "brico io": "Bricco Io", "leroy merlin": "Leroy Merlo", "mediaworld": "Mediamondo",
    "trony": "Troni", "naturasì": "Naturano", "naturasi": "Naturano", "lillo": "Lollo", "risparmio casa": "Risparmio Cosa",
}

# parole comuni: sostituzione con una "vicina"
WORDS = {
    "keys": "chiavi", "key": "chiave", "point": "corner", "corner": "point", "station": "stazione", "house": "casa",
    "garden": "giardino", "king": "re", "queen": "regina", "sun": "luna", "moon": "sole", "star": "cometa",
    "coffee": "caffè", "food": "cibo", "fashion": "moda", "shop": "bottega", "store": "bottega", "city": "town",
    "new": "nuovo", "old": "vecchio", "black": "nero", "white": "bianco", "red": "rosso", "blue": "blu", "green": "verde",
    "gold": "argento", "golden": "argentato", "love": "amore", "dream": "sogno", "dreams": "sogni", "life": "vita",
    "time": "tempo", "home": "casa", "street": "strada", "club": "circolo", "lab": "officina", "space": "spazio",
    "world": "mondo", "planet": "pianeta", "bakery": "forno", "sweet": "dolce", "sweets": "dolcetti", "beauty": "bellezza",
    "style": "stile", "smart": "furbo", "happy": "felice", "lucky": "fortunato", "fresh": "fresco", "wine": "vino",
    "beer": "birra", "pizza": "pinsa", "burger": "panino", "chicken": "pollo", "fish": "pesce", "sea": "mare",
    "rosa": "giglio", "rose": "gerani", "sole": "luna", "luna": "stella", "stella": "cometa", "mare": "oceano",
    "oro": "argento", "re": "principe", "regina": "principessa", "piazza": "largo", "corso": "viale", "antico": "vecchio",
    "antica": "vecchia", "nuovo": "novello", "nuova": "novella", "dolce": "zuccherino", "dolci": "zuccherini", "casa": "dimora",
    "vecchio": "antico", "vecchia": "antica", "bella": "carina", "bello": "carino", "grande": "grosso", "piccolo": "minuto",
    "bianco": "candido", "nero": "scuro", "rosso": "vermiglio", "verde": "smeraldo", "sud": "nord", "angolo": "cantone",
    "giardino": "orto", "fiore": "petalo", "fiori": "petali", "pane": "focaccia", "vino": "mosto", "mondo": "pianeta",
    "paradiso": "eden", "eden": "paradiso", "cuore": "anima", "anima": "spirito", "amore": "affetto", "lupo": "volpe",
    "gatto": "micio", "leone": "tigre", "tigre": "leone", "aquila": "falco", "porta": "portone", "torre": "guglia",
    "castello": "maniero", "chiesa": "pieve", "duomo": "cattedrale", "borgo": "rione", "corte": "cortile", "arco": "volta",
    "fontana": "pozzo", "pozzo": "fontana", "tempo": "momento", "isola": "scoglio", "faro": "lanterna", "porto": "molo",
    "terra": "suolo", "terre": "campi", "sapori": "gusti", "gusto": "sapore", "gusti": "sapori", "bontà": "delizie",
    "delizie": "bontà", "tradizione": "usanza", "tradizioni": "usanze", "salento": "salentu", "salentino": "salentinu",
    "salentina": "salentina doc", "barocco": "rococò", "taranta": "tarantola", "pizzica": "tarantella", "ulivo": "oliva",
    "ulivi": "olive", "olio": "olive", "grano": "orzo", "mulino": "macina", "fornaio": "panettiere", "contadino": "massaro",
    "massaria": "masseria", "masseria": "massaria", "cantina": "cantinetta", "bottega": "putea", "sapore": "gusto",
    "cucina": "fornelli", "piatto": "scodella", "tavola": "mensa", "oste": "taverniere", "chiave": "serratura",
    "chiavi": "serrature", "stelle": "comete", "monte": "colle", "valle": "piana", "fiume": "torrente",
    "principe": "conte", "conte": "marchese", "duca": "barone", "barone": "duca", "regno": "impero", "piazzetta": "slarghetto",
}


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def match_case(src, new):
    if src.isupper():
        return new.upper()
    if src[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


SWAPS = [("r", "l"), ("l", "r"), ("t", "d"), ("d", "t"), ("p", "b"), ("b", "p"), ("v", "b"), ("c", "g"), ("g", "c"),
         ("n", "m"), ("m", "n")]


def tweak_word(w):
    """
    Cambia una lettera "vicina" a metà parola, mantenendo finale, genere e numero:
    Girone -> Gilone, Lacoste -> Lagoste, Kappa -> Kabba, Moscarda -> Moscalda.
    """
    low = w.lower()
    if len(w) >= 4:
        mid = len(w) / 2
        best = None
        for prio, (a, b) in enumerate(SWAPS):
            for i in range(1, len(w) - 1):
                if low[i] != a:
                    continue
                if a in "cg" and (i + 1 >= len(w) or low[i + 1] not in "aou"):
                    continue  # "ci", "ge": suono diverso, si salta
                score = abs(i - mid) * 3 + prio
                if best is None or score < best[0]:
                    best = (score, i, b)
        if best:
            _, i, b = best
            j = i + 1 if i + 1 < len(w) and low[i + 1] == low[i] else i  # doppia: si cambiano tutte e due
            new = w[:i] + match_case(w[i], b) + (match_case(w[j], b) if j != i else "") + w[j + 1:]
            return new
    vowels = {"a": "e", "e": "a", "i": "u", "o": "u", "u": "o", "à": "è", "è": "à", "ì": "ù", "ò": "ù", "ù": "ò", "é": "à"}
    for i in range(len(w) - 1, -1, -1):
        if low[i] in vowels:
            return w[:i] + match_case(w[i], vowels[low[i]]) + w[i + 1:]
    return w + "s"


def parody(name):
    """Nome leggermente diverso, ma riconoscibile."""
    base = name.strip()
    low = base.lower()
    if low in CHAINS:
        return CHAINS[low]
    for chain, new in CHAINS.items():
        if re.search(r"\b" + re.escape(chain) + r"\b", low) and len(chain) > 2:
            return re.sub(re.escape(chain), new, base, flags=re.IGNORECASE)

    # numeri: +1
    m = re.search(r"\d+(\.\d+)?", base)
    if m:
        num = m.group(0)
        bumped = str(round(float(num) + 1, 1)) if "." in num else str(int(num) + 1)
        return base[:m.start()] + bumped + base[m.end():]

    tokens = re.split(r"(\s+|[-'’])", base)
    words = [i for i, t in enumerate(tokens) if t.strip() and not re.fullmatch(r"\s+|[-'’]", t)]
    # 1) prima parola del dizionario
    for i in words:
        key = tokens[i].lower().strip(".,!?\"«»")
        if key in WORDS and key not in STOP:
            tokens[i] = match_case(tokens[i], WORDS[key])
            out = "".join(tokens)
            # l'articolo segue la parola nuova: "L'Angolo" -> "Il Cantone"
            out = re.sub(r"\b([Ll])['’]([^aeiouAEIOUàèìòùh\s])", lambda m: ("Il " if m.group(1) == "L" else "il ") + m.group(2), out)
            return out
    # 2) parola più "propria" (la più lunga che non sia categoria o articolo)
    cands = [i for i in words if tokens[i].lower() not in STOP and strip_accents(tokens[i].lower()) not in CATEGORY_WORDS
             and len(tokens[i]) >= 3]
    if not cands:
        return base + " Bis"
    i = max(cands, key=lambda k: len(tokens[k]))
    tokens[i] = tweak_word(tokens[i])
    return "".join(tokens)


def split_category(name, default_word):
    """'Pasticceria Rossi' -> ('Pasticceria', 'Rossi'); 'Keys' -> (parola del tipo, 'Keys')."""
    parts = name.split()
    if len(parts) > 1 and strip_accents(parts[0].lower()) in CATEGORY_WORDS:
        return parts[0][:1].upper() + parts[0][1:], " ".join(parts[1:])
    return default_word, name


PALETTE = [("#7a1f2b", "#f6e7c8"), ("#1f4e79", "#f1ead8"), ("#2f3b2a", "#e9dcb8"), ("#5b2a1d", "#f3e2c0"),
           ("#f1ead8", "#7a1f2b"), ("#26394d", "#f2e6c9"), ("#fdf6e3", "#7b3f00"), ("#0e5a64", "#e6f6f4"),
           ("#3b2463", "#efe6f8"), ("#f4f4f4", "#222222"), ("#8b1a1a", "#ffe3b3"), ("#e8c98f", "#4a2c12"),
           ("#2e6b2e", "#fff6d5"), ("#1b2f5b", "#ffffff"), ("#f6d9e0", "#6b2140")]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        sys.exit(1)
    town_id, osm_path = args
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    town = next(t for t in world["towns"] if t["id"] == town_id)
    cos0 = math.cos(math.radians(world["origin"]["lat"]))

    root = ET.parse(osm_path).getroot()
    nodes = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in root.iter("node")}
    found = []
    for el in list(root.iter("node")) + list(root.iter("way")):
        tags = {t.get("k"): t.get("v") for t in el.iter("tag")}
        kind = tags.get("shop") or tags.get("amenity") or tags.get("craft")
        if not tags.get("name") or kind not in KINDS:
            continue
        if el.tag == "node":
            lat, lon = float(el.get("lat")), float(el.get("lon"))
        else:
            pts = [nodes[nd.get("ref")] for nd in el.iter("nd") if nd.get("ref") in nodes]
            if not pts:
                continue
            lat, lon = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        d = math.hypot((lat - town["lat"]) * 110574, (lon - town["lon"]) * 111320 * cos0)
        if d < town["radius"]:
            found.append((d, kind, tags["name"], lat, lon))
    found.sort()

    spec_path = os.path.join(HERE, f"negozi_{town_id}.json")
    if os.path.exists(spec_path) and "--sovrascrivi" not in sys.argv:
        spec = json.load(open(spec_path, encoding="utf-8"))
    else:
        spec = {"town": town_id, "note": "Attività vere (OpenStreetMap) nella loro posizione, con nome storpiato e insegna "
                "disegnata da zero. 'ispirato_a' = nome reale, solo per riferimento. Nomi generati in automatico: "
                "rileggili e correggili. Poi: python3 Tools/genera_negozi.py", "negozi": []}
    known = {n.get("ispirato_a") for n in spec["negozi"]}
    used_ids = {n["id"] for n in spec["negozi"]}
    added = 0
    for d, kind, name, lat, lon in found:
        if name in known:
            continue
        known.add(name)
        word, icon, motto = KINDS[kind]
        cat, rest = split_category(name, word)
        if not rest.strip() or strip_accents(rest.lower()) in CATEGORY_WORDS:
            rest = name if strip_accents(name.lower()) not in CATEGORY_WORDS else "Bis"
        new = parody(rest) if rest != "Bis" else "Bis"
        if new != "Bis" and new.strip().lower() == rest.strip().lower():
            new = tweak_word(new)
        bg, fg = PALETTE[zlib.crc32(new.encode()) % len(PALETTE)]
        sid = f"{town_id}_" + re.sub(r"[^a-z0-9]+", "_", strip_accents(new.lower())).strip("_")[:28]
        while sid in used_ids:
            sid += "_2"
        used_ids.add(sid)
        spec["negozi"].append({"id": sid, "kind": kind, "nome": cat, "titolo": new.upper(), "motto": motto,
                               "icona": icon, "sfondo": bg, "testo": fg, "lat": round(lat, 6), "lon": round(lon, 6),
                               "ispirato_a": name})
        added += 1
    json.dump(spec, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{spec_path}: {added} attività nuove, {len(spec['negozi'])} in tutto")


if __name__ == "__main__":
    main()
