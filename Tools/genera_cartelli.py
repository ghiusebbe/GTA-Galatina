"""Cartelli delle superstrade, come quelli veri: preavviso di uscita, uscita, inizio e fine superstrada, conferma con i
chilometri. Le immagini vanno in Resources/Salento/Cartelli, le posizioni in Resources/Salento/cartelli.json.

    python Tools/genera_cartelli.py        (serve Pillow; da rilanciare dopo genera_minimappa.py se cambiano le strade)

Modelli seguiti (disegni dei segnali italiani su Wikimedia Commons): preavviso di uscita a 500 m, figure II 345 e II 346
(inizio e fine strada extraurbana principale). Località in maiuscolo, il resto in minuscolo. Carattere Overpass (OFL).
"""
import json
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proiezione import Proiezione  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento")
OUT = os.path.join(RES, "Cartelli")
BLU, BIANCO, NERO, MARRONE, ROSSO = (0, 64, 140), (255, 255, 255), (20, 20, 20), (104, 58, 28), (205, 12, 24)
K = 160                                  # pixel per metro mentre si disegna (poi si rimpicciolisce)

# cosa c'è scritto all'uscita, oltre al paese: (targhetta della strada, testo, turistico)
ALTRO = {
    "galatina": [("", "Soleto", 0), ("", "Basilica di S. Caterina", 1)],
    "galatone": [("", "Nardò", 0)],
    "corigliano": [("", "Melpignano", 0), ("", "Castello de' Monti", 1)],
    "maglie": [("ss 275", "S. Maria di Leuca", 0)],
    "ugento": [("", "Casarano", 0), ("", "Torre S. Giovanni", 0)],
}


def carattere(px, peso=750):
    f = ImageFont.truetype(os.path.join(HERE, "caratteri", "Overpass.ttf"), int(px))
    f.set_variation_by_axes([peso])
    return f


def scrivi(im, testo, x, y, alto, colore, largo=None, ancora="l"):
    """Testo con le maiuscole alte 'alto' px e la base a y; se non sta in 'largo' si stringe (l'alfabeto stretto dei cartelli)."""
    f = carattere(alto / 0.7)
    w = int(f.getlength(testo)) + 4
    t = Image.new("L", (w, int(alto * 1.9)), 0)
    ImageDraw.Draw(t).text((0, alto * 1.35), testo, font=f, fill=255, anchor="ls")
    if largo and w > largo:
        t = t.resize((int(largo), t.height), Image.LANCZOS)
    x = {"l": x, "m": x - t.width / 2, "r": x - t.width}[ancora]
    im.paste(Image.new("RGB", t.size, colore), (int(x), int(y - alto * 1.35)), t)
    return t.width


def pannello(w, h, fondo=BLU):
    """Lastra blu con la cornice bianca arrotondata, staccata dal bordo."""
    im = Image.new("RGB", (int(w * K), int(h * K)), fondo)
    cornice(im, (0, 0, im.width, im.height))
    return im


def cornice(im, r):
    m, s = 0.05 * K, 0.06 * K
    ImageDraw.Draw(im).rounded_rectangle((r[0] + m, r[1] + m, r[2] - m, r[3] - m), radius=0.2 * K, outline=BIANCO, width=int(s))


def freccia(im, cx, cy, r, colore, gradi=45):
    """Freccia dei segnali di uscita: punta larga e gambo corto, girata di 'gradi' dall'alto verso destra."""
    forma = [(0, -1), (0.72, 0.12), (0.2, -0.06), (0.2, 0.95), (-0.2, 0.95), (-0.2, -0.06), (-0.72, 0.12)]
    a = math.radians(gradi)
    ImageDraw.Draw(im).polygon([(cx + r * (x * math.cos(a) - y * math.sin(a)), cy + r * (x * math.sin(a) + y * math.cos(a))) for x, y in forma], fill=colore)


def targhetta(im, testo, x, y, alto):
    """Numero della strada: targhetta bianca con le lettere blu. Torna quanto spazio occupa."""
    w = carattere(alto * 0.8 / 0.7).getlength(testo) + alto * 0.7
    ImageDraw.Draw(im).rounded_rectangle((x, y - alto * 1.18, x + w, y + alto * 0.18), radius=alto * 0.18, fill=BIANCO)
    scrivi(im, testo, x + alto * 0.35, y - alto * 0.1, alto * 0.8, BLU)
    return w + alto * 0.45


def righe_uscita(tid, nome):
    return [("", nome.upper(), 0)] + ALTRO.get(tid, [])


def uscita(tid, nome, distanza):
    """Preavviso (distanza in metri) o cartello all'uscita (None)."""
    righe = righe_uscita(tid, nome)
    w, testa, riga, piede = 4.6, 0.95, 0.72, 0.8 if distanza else 0.0
    h = testa + 0.35 + riga * len(righe) + piede
    im = Image.new("RGB", (int(w * K), int(h * K)), BIANCO)
    scrivi(im, "uscita", 0.4 * K, 0.67 * K, 0.4 * K, NERO)
    freccia(im, (w - 0.75) * K, testa / 2 * K, 0.4 * K, NERO)
    y0, y1 = int(testa * K), int((h - piede) * K)
    ImageDraw.Draw(im).rectangle((0, y0, im.width, y1), fill=BLU)
    cornice(im, (0, y0, im.width, y1))
    for i, (tab, testo, turistico) in enumerate(righe):
        base, x = (testa + 0.17 + riga * (i + 0.5) + 0.17) * K, 0.35 * K
        alto = (0.38 if i == 0 else 0.3) * K
        if turistico:
            ImageDraw.Draw(im).rounded_rectangle((0.24 * K, base - 0.45 * K, (w - 0.24) * K, base + 0.16 * K), radius=0.08 * K, fill=MARRONE, outline=BIANCO, width=int(0.025 * K))
        if tab:
            x += targhetta(im, tab, x, base, alto)
        scrivi(im, testo, x, base, alto, BIANCO, (w - 0.35) * K - x)
    if distanza:
        scrivi(im, f"{distanza} m", w / 2 * K, (h - 0.21) * K, 0.4 * K, NERO, ancora="m")
    return im, w, h


def simbolo(im, x, y, w, h):
    """Le due carreggiate sotto il cavalcavia (figura II 345)."""
    d = ImageDraw.Draw(im)
    P = lambda a, b: (x + w * a, y + h * b)
    for s in (-1, 1):                                          # s = lato; le strisce si allargano verso chi guarda
        d.polygon([P(0.5 + s * 0.015, 0.0), P(0.5 + s * 0.1, 0.0), P(0.5 + s * 0.19, 0.28), P(0.5 + s * 0.03, 0.28)], fill=BIANCO)
        d.polygon([P(0.5 + s * 0.05, 0.37), P(0.5 + s * 0.22, 0.37), P(0.5 + s * 0.47, 1.0), P(0.5 + s * 0.1, 1.0)], fill=BIANCO)
        d.polygon([P(0.5 + s * 0.31, 0.32), P(0.5 + s * 0.38, 0.32), P(0.5 + s * 0.37, 0.375), P(0.5 + s * 0.32, 0.375)], fill=BIANCO)
    d.rectangle((*P(0.02, 0.3), *P(0.98, 0.335)), fill=BIANCO)


def divieto(im, cx, cy, r, testo):
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ROSSO)
    d.ellipse((cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78), fill=BIANCO)
    scrivi(im, testo, cx, cy + r * 0.33, r * 0.66, NERO, r * 1.3, "m")


def ingresso(sigla, meta, prossimo):
    """Alla rampa d'entrata: a sinistra inizio superstrada e limite, a destra dove si va."""
    w, h = 4.4, 2.0
    im = Image.new("RGB", (int(w * K), int(h * K)), BLU)
    cornice(im, (0, 0, 1.23 * K, im.height))
    cornice(im, (1.23 * K, 0, im.width, im.height))
    simbolo(im, 0.2 * K, 0.25 * K, 0.83 * K, 1.5 * K)
    targhetta(im, sigla, 1.55 * K, 0.62 * K, 0.3 * K)
    divieto(im, (w - 0.5) * K, 0.48 * K, 0.27 * K, "110")
    scrivi(im, meta.upper(), 1.55 * K, 1.2 * K, 0.34 * K, BIANCO, 2.55 * K)
    if prossimo:
        scrivi(im, prossimo, 1.55 * K, 1.7 * K, 0.28 * K, BIANCO, 1.9 * K)
    freccia(im, (w - 0.5) * K, 1.58 * K, 0.27 * K, BIANCO)
    return im, w, h


def conferma(sigla, mete):
    """Dopo lo svincolo: numero della strada e chilometri fino ai prossimi paesi."""
    w, h = 4.6, 0.95 + 0.66 * len(mete)
    im = pannello(w, h)
    t = carattere(0.34 * 0.8 / 0.7 * K).getlength(sigla) + 0.34 * 0.7 * K
    targhetta(im, sigla, w / 2 * K - t / 2, 0.68 * K, 0.34 * K)
    for i, (nome, km) in enumerate(mete):
        base = (1.36 + 0.66 * i) * K
        n = scrivi(im, str(km), (w - 0.35) * K, base, 0.35 * K, BIANCO, ancora="r")
        scrivi(im, nome.upper(), 0.35 * K, base, 0.35 * K, BIANCO, (w - 0.95) * K - n)
    return im, w, h


def capo(fine):
    w, h = 1.35, 2.2
    im = pannello(w, h)
    simbolo(im, 0.2 * K, 0.22 * K, (w - 0.4) * K, (h - 0.44) * K)
    if fine:
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0.1 * K, 0.1 * K, (w - 0.1) * K, (h - 0.1) * K), radius=0.16 * K, fill=255)
        r = Image.new("L", im.size, 0)
        ImageDraw.Draw(r).line((-0.1 * K, (h + 0.15) * K, (w + 0.1) * K, -0.15 * K), fill=255, width=int(0.24 * K))
        im.paste(Image.new("RGB", im.size, ROSSO), (0, 0), ImageChops.darker(m, r))
    return im, w, h


def distanza(p, a, b):
    """Distanza di p dal segmento ab."""
    L = math.dist(a, b) or 1e-6
    t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L / L))
    return math.dist(p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))


def main():
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    strade = json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"]
    paesi = {t["id"]: t["name"] for t in mondo["towns"]}
    per_nome = {n: i for i, n in paesi.items()}
    pro = Proiezione(mondo)
    centri = {t["id"]: (t["lat"], t["lon"]) for t in mondo["towns"]}
    os.makedirs(OUT, exist_ok=True)
    coi_cartelli = set(paesi) | {f["id"] for t in mondo["towns"] for f in t.get("frazioni", [])}
    for f in os.listdir(OUT):
        if f.endswith(".png") and not f.startswith("paese_") and not (f.startswith("fine_") and f[5:-4] in coi_cartelli):   # quelli sono di genera_segnali.py
            os.remove(os.path.join(OUT, f))
    messi, fatti = [], {}

    def metti(nome, disegno, x, z, dx, dz, basso=1.9):
        """dx, dz: direzione di marcia di chi legge. (x, z) è il centro del cartello."""
        if nome not in fatti:
            im, w, h = disegno
            k = min(1, 512 / max(im.size))
            im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(os.path.join(OUT, nome + ".png"), optimize=True)
            fatti[nome] = (round(w, 2), round(h, 2))
        w, h = fatti[nome]
        messi.append({"img": nome, "x": round(x, 2), "z": round(z, 2), "dx": round(dx, 4), "dz": round(dz, 4), "w": w, "h": h, "basso": basso})

    larghe = {r["id"]: r.get("width", 8) for r in mondo["roads"]}
    tratti = [(list(zip(s["points"][::2], s["points"][1::2])), {"rampa": 6, "raccordo": 9}.get(s.get("tipo"), larghe[s["id"]]) / 2) for s in strade]

    def in_strada(x, z, *_):
        return any(distanza((x, z), a, b) < mezza + 1.5 for q, mezza in tratti for a, b in zip(q, q[1:]))

    for r in mondo["roads"]:
        if r["kind"] != "superstrada":
            continue
        via = next(s for s in strade if s["id"] == r["id"] and not s.get("tipo"))
        ponti = list(zip(via.get("ponti", [])[::2], via.get("ponti", [])[1::2]))
        via = list(zip(via["points"][::2], via["points"][1::2]))
        tot = sum(math.dist(a, b) for a, b in zip(via, via[1:]))
        sigla = r["name"].split()[0].lower().replace("ss", "ss ")

        def lungo(p):
            """(metri lungo la superstrada, distanza) del punto più vicino a p."""
            best, s = (0, 1e9), 0
            for a, b in zip(via, via[1:]):
                L = math.dist(a, b) or 1e-6
                t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L / L))
                d = math.dist(p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                if d < best[1]:
                    best = (s + L * t, d)
                s += L
            return best

        def lato(s, verso, quanto):
            """Punto a destra di chi va nel 'verso' (1 o -1), a s metri; e la sua direzione di marcia."""
            for a, b in zip(via, via[1:]):
                L = math.dist(a, b)
                if s <= L or b == via[-1]:
                    ux, uz = (b[0] - a[0]) / L * verso, (b[1] - a[1]) / L * verso
                    k = s / L
                    return a[0] + (b[0] - a[0]) * k + uz * quanto, a[1] + (b[1] - a[1]) * k - ux * quanto, ux, uz
                s -= L

        def posto(s, verso, passo, quanto=12.6):
            """Come lato(), ma se lì passa un'altra strada o la superstrada è su un ponte ci si sposta di 'passo' metri alla volta."""
            return next(q for q in ((lato(s + passo * k, verso, quanto), s + passo * k) for k in range(40))
                        if not in_strada(*q[0]) and all(abs(q[1] - c) > mezza + 110 for c, mezza in ponti))[0]

        rampe = []
        for s in strade:
            if s["id"] == r["id"] and s.get("tipo") == "rampa":
                q = list(zip(s["points"][::2], s["points"][1::2]))
                (s0, d0), (s1, d1) = lungo(q[0]), lungo(q[-1])
                esce = d0 < d1
                ux, uz = lato(s0 if esce else s1, 1, 0)[2:]
                verso = 1 if s1 > s0 else -1                            # le rampe sono disegnate nel verso di marcia
                rampe.append((esce, verso, s0, s1, q, [per_nome[n] for n in s["nome"].split("|")]))
        a_, b_ = centri[r["towns"][0]], centri[r["towns"][-1]]    # metri di gioco per ogni metro vero, su questa strada
        scala = math.dist(pro.gioco(*a_), pro.gioco(*b_)) / math.dist(pro.metri(*a_), pro.metri(*b_))
        nodi = {}                                                # paese dello svincolo -> metri lungo la strada
        for esce, verso, s0, s1, q, ids in rampe:
            nodi.setdefault(ids[0], []).append((s0 + s1) / 2)
        nodi = {t: sum(v) / len(v) for t, v in nodi.items()}

        def mete(s, verso):
            """Prossimi paesi da s in avanti, il capolinea per ultimo: (nome, km veri)."""
            av = sorted(((n - s) * verso, t) for t, n in nodi.items() if (n - s) * verso > 300)
            fine = r["towns"][-1 if verso > 0 else 0]
            av.append(((tot - s) if verso > 0 else s, fine))
            return [(paesi[t], max(1, round(d / scala / 1000))) for d, t in av][:2] + ([(paesi[fine], round(av[-1][0] / scala / 1000))] if len(av) > 2 else [])

        for esce, verso, s0, s1, q, ids in rampe:
            # dall'altra parte dello svincolo il paese da scrivere è quello che dà il nome all'uscita
            t = next((i for i in ids if i in r["towns"]), ids[0])
            if esce:
                for d in (500, 300):
                    if 60 < s0 - verso * d < tot - 60:
                        metti(f"preavviso_{t}_{d}", uscita(t, paesi[t], d), *posto(s0 - verso * d, verso, -verso * 10))
                        break
                metti(f"uscita_{t}", uscita(t, paesi[t], None), *posto(s0 - verso * 12, verso, -verso * 10))
            else:
                m = mete(s1, verso)
                (ax, az), (bx, bz) = q[0], q[1]
                L = math.dist(q[0], q[1])
                ux, uz = (bx - ax) / L, (bz - az) / L
                metti(f"ingresso_{r['id']}_{t}_{'a' if verso > 0 else 'b'}", ingresso(sigla, m[-1][0], m[0][0] if len(m) > 1 else ""),
                      ax + ux * 16 + uz * 6.2, az + uz * 16 - ux * 6.2, ux, uz, 1.5)
                if 60 < s1 + verso * 140 < tot - 60:
                    metti(f"conferma_{r['id']}_{t}_{'a' if verso > 0 else 'b'}", conferma(sigla, m), *posto(s1 + verso * 140, verso, verso * 10))
        for verso, s in ((1, 25), (-1, tot - 25)):               # ai due capi: si entra e, dall'altra parte, finisce
            for nome, v in (("inizio", verso), ("fine", -verso)):
                metti(nome, capo(nome == "fine"), *posto(s, v, verso * 10, 10.9))
            m = mete(s, verso)
            metti(f"conferma_{r['id']}_{'a' if verso > 0 else 'b'}", conferma(sigla, m), *posto(s + verso * 120, verso, verso * 10))

    for c in messi:                                              # nessun cartello in mezzo a una strada
        assert not any(distanza((c["x"] + c["dz"] * c["w"] * k, c["z"] - c["dx"] * c["w"] * k), a, b) < mezza
                       for k in (-0.5, 0, 0.5) for q, mezza in tratti for a, b in zip(q, q[1:])), c
    json.dump({"note": "Generato da Tools/genera_cartelli.py", "cartelli": messi}, open(os.path.join(RES, "cartelli.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(f"{len(messi)} cartelli, {len(fatti)} immagini")


if __name__ == "__main__":
    main()
