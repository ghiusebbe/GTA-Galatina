#!/usr/bin/env python3
"""A che punto siamo con le insegne: quali negozi ne hanno una disegnata e quali conviene fare adesso.

Uso:  python3 Tools/insegne_elenco.py              riscrive Docs/Salento/INSEGNE.md e la tavola Docs/Salento/anteprime/insegne.jpg
      python3 Tools/insegne_elenco.py <paese> [n]  stampa i prossimi n locali di un paese, coi dati per disegnarli

Non c'è niente da segnare a mano: un'insegna è fatta se c'è il suo file in Resources/Salento/Insegne. Lo rilancia da solo insegne_installa.py.
Le catene (Tools/sorgenti/insegne/catene.json) hanno un disegno solo per tutte le sedi: la loro tabella sta in cima a "Le prossime da fare".
L'ordine delle altre: prima i locali più vicini a un punto dove passa una missione, poi quelli vicini a un monumento, poi il centro.
"""
import glob
import json
import math
import os
import re
import sys
import unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, "..")
RES = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento")
DOC = os.path.join(RADICE, "Docs", "Salento", "INSEGNE.md")
TAVOLA = os.path.join(RADICE, "Docs", "Salento", "anteprime", "insegne.jpg")
MONUMENTO, CENTRO = 30, 60           # metri di svantaggio rispetto a un punto di missione


def leggi(*p):
    with open(os.path.join(*p), encoding="utf-8") as fp:
        return json.load(fp)


REGISTRO = leggi(QUI, "sorgenti", "insegne", "catene.json")
CATENE = {c["titolo"]: c for c in REGISTRO["catene"]}


def disegnate():
    """id del negozio -> nome del file, senza .png (con _bandiera se sporge dal muro)."""
    nomi = (unicodedata.normalize("NFC", os.path.basename(f)[:-4]) for f in glob.glob(os.path.join(RES, "Insegne", "*.png")))
    return {n.removesuffix("_bandiera"): n for n in sorted(nomi, key=lambda n: n.endswith("_bandiera"))}      # se ci sono tutte e due vince quella che sporge


def bello(t):
    """"C'È PINSA PER TE" -> "C'è Pinsa per Te"."""
    piccole = {"di", "del", "della", "dell'", "dei", "degli", "da", "de", "e", "ed", "a", "al", "in", "per", "of", "con"}
    out = []
    for i, w in enumerate(t.lower().split()):
        a, ap, b = w.partition("'")
        if ap and a in ("l", "d", "dell", "all", "un", "sott"):
            w = a + ap + b[:1].upper() + b[1:]
        out.append(w if i and w in piccole else w[:1].upper() + w[1:])
    return " ".join(out)


def catena(n):
    """Il nome della catena di cui il negozio è una sede, o None."""
    c = CATENE.get(n["scheda"].get("titolo"))
    return c["nome"] if c and n["scheda"].get("kind") in c.get("mestieri", [n["scheda"].get("kind")]) else None


def sedi(elenco):
    """nome della catena -> [(paese, negozio)], da quella con più sedi. Avvisa dei nomi ripetuti che non stanno nel registro."""
    out, soli = {}, {}
    for t, v in elenco.items():
        for n in v:
            if catena(n):
                out.setdefault(catena(n), []).append((t, n))
            elif n["scheda"].get("titolo"):
                soli.setdefault(n["scheda"]["titolo"], []).append(n["id"])
    for titolo, ids in soli.items():
        if len(ids) > 1 and titolo not in REGISTRO["omonimi"]:
            print(f"[insegne] {titolo} compare {len(ids)} volte ({', '.join(ids)}): catena o omonimi? Scrivilo in Tools/sorgenti/insegne/catene.json")
    return dict(sorted(out.items(), key=lambda g: (-len(g[1]), g[0].lower())))


def passi(o):
    """Tutti i punti nominati in una missione: (luogo, est, nord)."""
    if isinstance(o, dict):
        for luogo, scarto in (("poi", "offset"), ("startPoi", "startOffset")):
            if isinstance(o.get(luogo), str):
                d = o.get(scarto) or {}
                yield o[luogo], d.get("x", 0), d.get("y", 0)
        for v in o.values():
            yield from passi(v)
    elif isinstance(o, list):
        for v in o:
            yield from passi(v)


def nome(p, s):
    if not s:
        return p["name"]
    return bello(s["titolo"]) if bello(s["titolo"]).split()[0] == s["nome"] else s["nome"] + " " + bello(s["titolo"])


def carica():
    mondo, negozi = leggi(RES, "world.json"), leggi(RES, "negozi.json")["pois"]
    k = 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
    paesi = {t["id"]: t for t in mondo["towns"]}

    def posto(p):
        t, d = paesi[p["town"]], p.get("offset") or {}
        if not p.get("lat"):
            return d.get("x", 0), d.get("y", 0)
        return (p["lon"] - t["lon"]) * k + d.get("x", 0), (p["lat"] - t["lat"]) * 110574 + d.get("y", 0)

    dove = {p["id"]: (p["town"], posto(p)) for p in mondo["pois"] + negozi if p.get("town") in paesi}
    punti = {t: [(0, 0, CENTRO)] for t in paesi}
    for p in mondo["pois"]:
        if p.get("modello") and p["id"] in dove:
            punti[p["town"]].append((*dove[p["id"]][1], MONUMENTO))
    for f in glob.glob(os.path.join(RES, "missions", "*.json")):
        for luogo, e, n in passi(leggi(f)):
            if luogo in dove:
                t, (x, y) = dove[luogo]
                punti[t].append((x + e, y + n, 0))
    schede = {n["id"]: n for f in glob.glob(os.path.join(QUI, "negozi_*.json")) for n in leggi(f)["negozi"]}
    fatte = disegnate()
    elenco = {t: [] for t in paesi}
    for p in negozi:
        x, y = dove[p["id"]][1]
        voto, metri = min((math.hypot(x - a, y - b) + s, math.hypot(x - a, y - b)) for a, b, s in punti[p["town"]])
        elenco[p["town"]].append(dict(id=p["id"], nome=nome(p, schede.get(p["id"])), voto=voto, vista=round(metri), x=x, y=y, file=fatte.get(p["id"]), scheda=schede.get(p["id"], {})))
    for v in elenco.values():
        v.sort(key=lambda n: (n["voto"], n["id"]))
    return paesi, elenco, fatte


def tavola(paesi, elenco):
    from PIL import Image, ImageDraw, ImageFont
    col, cw, ch, titolo = 6, 300, 104, 46
    font = ImageFont.truetype(os.path.join(QUI, "caratteri", "Poppins-Medium.ttf"), 24)
    gruppi = [(paesi[t]["name"], [n for n in v if n["file"] and not catena(n)]) for t, v in elenco.items()]
    gruppi = sorted(((a, b) for a, b in gruppi if b), key=lambda g: g[0])
    una = {catena(n): n for v in elenco.values() for n in v if n["file"] and catena(n)}
    gruppi.append(("Catene, uguali in tutti i loro negozi", list(una.values())))
    file, pieno = [], col      # i paesi con poche insegne stanno fianco a fianco sulla stessa fila
    for nome, fatte in gruppi:
        if pieno + len(fatte) > col:
            file.append([])
            pieno = 0
        file[-1].append((pieno, nome, sorted(fatte, key=lambda n: (n["file"].endswith("_bandiera"), n["nome"]))))
        pieno += len(fatte)
    righe = [-(-max(len(f) for _, _, f in fila) // col) for fila in file]
    im = Image.new("RGB", (col * cw + 20, sum(titolo + r * ch for r in righe) + 16), (190, 178, 152))
    d, y = ImageDraw.Draw(im), 6
    for fila, r in zip(file, righe):
        for x0, nome, fatte in fila:
            d.text((18 + x0 * cw, y + 6), f"{nome} · {len(fatte)}", font=font, fill=(60, 36, 20))
            for i, n in enumerate(fatte):
                g = Image.open(os.path.join(RES, "Insegne", n["file"] + ".png")).convert("RGBA")
                g.thumbnail((cw - 14, ch - 10), Image.LANCZOS)
                im.paste(g, (10 + (x0 + i % col) * cw + (cw - g.width) // 2, y + titolo + i // col * ch + (ch - g.height) // 2), g)
        y += titolo + r * ch
    im.save(TAVOLA, quality=84)


def documento(paesi, elenco, fatte):
    def come(n):
        if n["file"].endswith("_bandiera"):
            return " (sporge dal muro)"
        return "" if n["id"] in qui else " (Nano Banana)"

    qui = set()
    for f in sorted(os.path.basename(f) for f in glob.glob(os.path.join(QUI, "insegne_vere*.py"))) + ["insegne_galatina.py", "insegne_paesi.py"]:
        with open(os.path.join(QUI, f), encoding="utf-8") as fp:
            qui |= {n.removesuffix("_bandiera") for n in re.findall(r'@insegna\("([^"]+)"\)', fp.read())}
    tutti = {n["id"] for v in elenco.values() for n in v}
    n_fatte, n_tutti = len(tutti & set(fatte)), len(tutti)
    paese = lambda t: paesi[t]["name"]
    ordine = sorted(elenco, key=lambda t: (-sum(1 for n in elenco[t] if n["file"]), -len(elenco[t])))
    out = ["# Insegne dei negozi: a che punto siamo", "",
           "Scritto da `Tools/insegne_elenco.py`, non modificare a mano: si rifà da solo quando si installa un'insegna.", "",
           f"**{n_fatte} negozi su {n_tutti} hanno l'insegna disegnata.** Gli altri hanno il pannello semplice che compone il gioco (colore, nome, icona):",
           "va bene così, un'immagine ciascuno peserebbe più di 300 MB. Si disegnano quelle dei locali più in vista.", "",
           "![Tutte le insegne disegnate](anteprime/insegne.jpg)", "",
           "| Paese | Disegnate (catene comprese) | Negozi |", "|---|---:|---:|"]
    out += [f"| {paese(t)} | {sum(1 for n in elenco[t] if n['file']) or '-'} | {len(elenco[t])} |" for t in ordine]
    out += ["", "## Già fatte", ""]
    for t in ordine:
        f = [n for n in elenco[t] if n["file"] and not catena(n)]
        if f:
            voci = sorted(n["nome"] + come(n) for n in f)
            out += [f"**{paese(t)}** ({len(f)}): " + ", ".join(voci) + ".", ""]
    gruppi = sedi(elenco)
    fatta = {k: next((n["file"] for _, n in v if n["file"]), None) for k, v in gruppi.items()}

    def dove(v):
        paesi_ = [paese(t) for t, _ in v]
        return ", ".join(p + (f" ×{paesi_.count(p)}" if paesi_.count(p) > 1 else "") for p in dict.fromkeys(paesi_))
    piu = {k: v for k, v in gruppi.items() if len(v) > 1}
    out += ["## Catene e negozi con più sedi", "",
            "Una catena ha un disegno solo, copiato in tutte le sue sedi. L'elenco sta in `Tools/sorgenti/insegne/catene.json`; le sedi si contano da sole.", "",
            f"**{sum(1 for k in piu if fatta[k])} fatte su {len(piu)}**, che coprono {sum(len(v) for k, v in piu.items() if fatta[k])} negozi su {sum(map(len, piu.values()))}.", "",
            "| Catena | Sedi | Dove | Insegna |", "|---|---:|---|---|"]
    out += [f"| {k} | {len(v)} | {dove(v)} | {'fatta' if fatta[k] else '**da fare**'} |" for k, v in piu.items()]
    sole = {k: v for k, v in gruppi.items() if len(v) == 1}
    out += ["", "**Marchi di franchising con una sede sola nel gioco**: "
            + "; ".join(f"{k} ({dove(v)}{', fatta' if fatta[k] else ''})" for k, v in sorted(sole.items(), key=lambda g: g[0].lower())) + ".", ""]
    out += ["## Le prossime da fare", "",
            "Prima le catene segnate «da fare» qui sopra: un disegno ne sistema da due a sei. Poi i sei locali più in vista di ogni paese fra quelli",
            "che non ce l'hanno, dal più vicino a una missione o a un monumento.", ""]
    for t in ordine:
        f = [n for n in elenco[t] if not n["file"] and not catena(n)][:6]
        if f:
            out += [f"- **{paese(t)}**: " + ", ".join(n["nome"] for n in f)]
    with open(DOC, "w", encoding="utf-8") as fp:
        fp.write("\n".join(out) + "\n")
    print(f"[insegne] {n_fatte} disegnate su {n_tutti} negozi: Docs/Salento/INSEGNE.md e anteprime/insegne.jpg")


def main(*arg):
    paesi, elenco, fatte = carica()
    if arg:
        for n in [n for n in elenco[arg[0]] if not n["file"]][:int(arg[1]) if len(arg) > 1 else 10]:
            s = n["scheda"]
            print(f"{n['id']} | {s.get('nome')} | {s.get('titolo')} | {s.get('motto')} | {s.get('kind')} | {s.get('sfondo')} {s.get('testo')} | a {n['vista']} m, voto {n['voto']:.0f}")
        return
    tavola(paesi, elenco)
    documento(paesi, elenco, fatte)


if __name__ == "__main__":
    main(*sys.argv[1:])
