"""
La segnaletica minore dei paesi, chiamata da viabilita.py dopo i segnali principali: scritte e frecce sull'asfalto, pannelli,
segnali di direzione, nomi delle vie, parcheggi, scuole, passi carrabili, specchi. Aggiunge ai dati del paese:

  terra     [{k, p: [x, y, gradi, largo, lungo, ...]}]   vernice a terra. k = un disegno di segnali_terra.png (segnali.json, "terra")
            oppure un rettangolo di un colore: bianco, giallo, blu, nero. gradi = verso di chi legge
  targhe    [{k, t, p: [x, y, gradi, alto, ...]}]        targhe sui muri. k = un segnale, o uno stile di scritta (marmo, blu...)
            seguito da |altezza delle lettere; t = testo. gradi = verso in cui guarda chi legge
  stalli    [x, y, gradi, ...]                            posti dipinti lungo le vie: il gioco ci mette le auto
  ways[].stalli   metri di carreggiata presi dai posti dipinti (il traffico si stringe verso il centro)
  areas[].blu     1 = parcheggio a pagamento, strisce blu

In "segnali" (viabilita.py) entrano altri tipi, e i pannelli scritti: "=stile|altezza lettere|testo". Larghezza 0 = palo proprio in
quel punto. Le posizioni vengono da OpenStreetMap dove ci sono (scuole, cancelli, fermate, parcheggi, ospedali), altrimenti dalle
regole del Codice della strada applicate alle vie vere (frecce, preavvisi, vie senza uscita, divieti).
"""
import json
import math
import os

import zona
from rete_paesi import PESO, RES, Paesi
from semafori import aggancia, lungo, prio

_S = json.load(open(os.path.join(RES, "segnali.json"), encoding="utf-8"))
SEGNI = {s["k"]: s for s in _S["segni"]}
TERRA = {s["k"]: s for s in _S["terra"]}
PASSI = {c: p / 32 for c, p in zip(_S["lettere"], _S["passi"])}      # larghezza delle lettere, in caselle
CAP = 19 / 32                                                          # altezza delle maiuscole, in caselle


def larga_scritta(t, cap):
    return sum(PASSI.get(c, 0.5) for c in t) * cap / CAP


def alto_segno(tipo):
    """Metri che un segnale occupa sul palo."""
    if tipo[0] == "=":
        return float(tipo.split("|")[1]) / CAP
    if tipo in ("paese", "fine_paese"):
        return 0.5
    return SEGNI[tipo]["m"] * SEGNI[tipo].get("h", 1)


def pannelli(voci, cap):
    """Scritte tutte larghe uguali, da mettere una sull'altra: [(stile, testo)] -> tipi per Cartelli.metti"""
    m = max(larga_scritta(t, 1) for _, t in voci)
    fuori = []
    for stile, t in voci:
        while larga_scritta(t + " ", 1) <= m + 0.01:
            t = " " + t if t[-1] in "→↗" else t + " "
        fuori.append(f"={stile}|{cap}|[{t}]")
    return fuori


class Paese:
    """Il paese visto da chi deve mettere i cartelli: case, vie, incroci."""

    def __init__(self, d, g, contro, attr):
        self.d, self.g, self.contro, self.attr = d, g, contro, attr
        self.terra, self.targhe, self.posti = {}, {}, []
        self.scritte = []                              # dove c'è già una scritta a terra: niente posti auto sopra
        self.case, self.gcase, self.gvie = [], {}, {}
        for b in d["buildings"]:
            p = list(zip(b["points"][::2], b["points"][1::2]))
            if len(p) > 3 and p[0] == p[-1]:
                p.pop()
            i = len(self.case)
            self.case.append(p)
            xs, ys = [q[0] for q in p], [q[1] for q in p]
            for cx in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
                for cy in range(int(min(ys) // 20), int(max(ys) // 20) + 1):
                    self.gcase.setdefault((cx, cy), []).append(i)
        for w in d["ways"]:
            if w["kind"] in ("footway", "track", "rail"):
                continue
            p = list(zip(w["points"][::2], w["points"][1::2]))
            m = w["width"] / 2 + 1
            for a, b in zip(p, p[1:]):
                for cx in range(int((min(a[0], b[0]) - m) // 20), int((max(a[0], b[0]) + m) // 20) + 1):
                    for cy in range(int((min(a[1], b[1]) - m) // 20), int((max(a[1], b[1]) + m) // 20) + 1):
                        self.gvie.setdefault((cx, cy), []).append((a, b, w))
        self.bracci = {}

    # --- domande sul terreno
    def in_casa(self, p):
        for i in self.gcase.get((int(p[0] // 20), int(p[1] // 20)), ()):
            c, dentro = self.case[i], False
            for (x1, y1), (x2, y2) in zip(c, c[1:] + c[:1]):
                if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
                    dentro = not dentro
            if dentro:
                return True
        return False

    def in_strada(self, p, oltre=0.0, tranne=None):
        for a, b, w in self.gvie.get((int(p[0] // 20), int(p[1] // 20)), ()):
            if w is tranne:
                continue
            vx, vy = b[0] - a[0], b[1] - a[1]
            t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy or 1)))
            if math.dist(p, (a[0] + vx * t, a[1] + vy * t)) < w["width"] / 2 + oltre:
                return True
        return False

    def muro(self, p, u, entro):
        """Primo muro da p nella direzione u: (metri, normale verso p, metri di muro liberi a sinistra e a destra)"""
        best, celle = None, set()
        for k in range(int(entro // 8) + 2):
            q = (p[0] + u[0] * k * 8, p[1] + u[1] * k * 8)
            celle |= {(int(q[0] // 20), int(q[1] // 20))}
        for i in {i for c in celle for i in self.gcase.get(c, ())}:
            c = self.case[i]
            for a, b in zip(c, c[1:] + c[:1]):
                ex, ey = b[0] - a[0], b[1] - a[1]
                det = u[0] * ey - u[1] * ex
                if abs(det) < 1e-6:
                    continue
                t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / det
                s = ((a[0] - p[0]) * u[1] - (a[1] - p[1]) * u[0]) / det
                if 0 < t <= entro and 0 <= s <= 1 and (best is None or t < best[0]):
                    L = math.hypot(ex, ey)
                    n = (ey / L, -ex / L)
                    if n[0] * u[0] + n[1] * u[1] > 0:
                        n = (-n[0], -n[1])
                    best = (t, n, s * L, (1 - s) * L)
        return best

    def norma(self, p):
        return zona.norma(self.d, *p)

    def dipinta(self, w):
        """Asfalto con la vernice? Le vie strette del centro sono a chianche (OsmTownBuilder.Lastricata)."""
        k = len(w["points"]) // 4 * 2
        return prio(w["kind"]) is not None and w["kind"] != "living_street" and \
            not (w.get("fondo") != 1 and w["kind"] in ("residential", "unclassified", "service") and self.norma((w["points"][k], w["points"][k + 1])) < 0.45)

    def mezzeria(self, w):
        k = len(w["points"]) // 4 * 2
        return self.dipinta(w) and w.get("fondo") != 2 and w["width"] >= 6.5 and self.norma((w["points"][k], w["points"][k + 1])) >= 0.52

    # --- la rete delle vie
    def braccio(self, v, n):
        """Da v verso n fino all'incrocio dopo (o alla fine): (metri, dove arriva, via attraversate)"""
        k = (v, n)
        if k not in self.bracci:
            fatto, vie = 0.0, []
            while True:
                fatto += math.dist(v, n)
                vie.append(next(w for m, w in self.g[v] if m == n))
                if len(self.g[n]) != 2 or fatto > 3000:
                    break
                v, n = n, next((x for x, _ in self.g[n] if x != v), v)
            self.bracci[k] = (fatto, n, vie)
        return self.bracci[k]

    def largo(self, v, n):
        """Metà della via più larga che passa per l'incrocio v, senza contare il braccio verso n."""
        return max([w["width"] for m, w in self.g[v] if m != n] or [4]) / 2

    def a_metri(self, v, n, m):
        """Punto a m metri da v verso n, e verso di chi arriva in v; None se la via è più corta."""
        if self.braccio(v, n)[0] < m + 2:
            return None
        p, u, _ = lungo(v, n, self.g, m)
        return p, u

    # --- vernice e targhe
    def vernice(self, k, p, u, largo=None, lungo_=None, dx=0.0, su=0.0):
        """Disegno o rettangolo colorato: centro spostato di dx metri a destra e di su metri avanti nel verso u."""
        if k in TERRA and largo is None:
            largo, lungo_ = TERRA[k]["l"], TERRA[k]["h"]
            self.scritte.append((p, lungo_ / 2 + 2.5))
        q = (p[0] + u[1] * dx + u[0] * su, p[1] - u[0] * dx + u[1] * su)
        self.terra.setdefault(k, []).extend([round(q[0], 2), round(q[1], 2), round(math.degrees(math.atan2(u[0], u[1])) % 360, 1),
                                             round(largo, 2), round(lungo_, 2)])

    def riga(self, k, a, b, largo):
        L = math.dist(a, b)
        if L > 0.05:
            self.vernice(k, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((b[0] - a[0]) / L, (b[1] - a[1]) / L), largo, L)

    def targa(self, k, t, muro, n, alto):
        """n = normale del muro verso la strada. Chi legge guarda al contrario."""
        self.targhe.setdefault((k, t), []).extend([round(muro[0], 2), round(muro[1], 2), round(math.degrees(math.atan2(-n[0], -n[1])) % 360, 1), round(alto, 2)])

    def lisce(self, v, n, da, a, passo=2.0):
        """Punti lungo il braccio v -> n, da 'da' ad 'a' metri."""
        fine = min(a, self.braccio(v, n)[0] - 1)
        m, fuori = da, []
        while m < fine:
            fuori.append(lungo(v, n, self.g, m)[0])
            m += passo
        if fine > da:
            fuori.append(lungo(v, n, self.g, fine)[0])
        return fuori


def angolo(a, b):
    """Gradi da a a b: positivi a destra."""
    return math.degrees(math.atan2(a[1] * b[0] - a[0] * b[1], a[0] * b[0] + a[1] * b[1]))


def lontani(lista, p, r):
    """True e lo aggiunge, se in lista non c'è già un punto entro r metri."""
    if any(math.dist(p, q) < r for q in lista):
        return False
    lista.append(p)
    return True


def minori(d, C, g, contro, attr, osm, linee, strisce, porte, semaf, svolte):
    """C = Cartelli di viabilita.py. osm = [(tag, [punti], è un'area)]. linee = [(incrocio, vicino, via, tipo, metri dall'incrocio)]
    delle linee di stop, precedenza e semaforo. strisce = [(punto, a, b, via)]. porte = [(vertice, vicino, via)]"""
    P = Paese(d, g, contro, attr)
    paese = d["town"]
    giro = lambda v: any(attr(w).get("giro") for _, w in g[v])
    vietate = {tuple(svolte[i:i + 6]) for i in range(0, len(svolte), 6)}
    puo = lambda v, n: (v, n) not in contro
    sinistra = lambda u: (-u[1], u[0])
    verso = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))

    def vicina(p, entro=40.0):
        """Via più vicina a un luogo: (punto sull'asse, a, b, via, 1 se il luogo è a destra di chi va da a verso b)"""
        h = aggancia(p, g, entro)
        if not h:
            return None
        _, a, b, q = h
        u = verso(a, b)
        return q, a, b, next(w for n, w in g[a] if n == b), 1 if (p[0] - q[0]) * u[1] - (p[1] - q[1]) * u[0] >= 0 else -1

    def indietro(q, a, b, metri):
        """Da q, sul tratto a-b, torna indietro verso a (e oltre, senza superare un incrocio): (punto, verso di chi va verso b)"""
        L = math.dist(q, a)
        if L >= metri or len(g[a]) != 2:
            m = min(metri, max(L - 3, 0))
            u = verso(a, b)
            return (q[0] - u[0] * m, q[1] - u[1] * m), u
        return lungo(a, next(n for n, _ in g[a] if n != b), g, metri - L)[:2]

    def due_versi(q, a, b, w, metri, *tipi):
        """Cartelli di preavviso prima di q, per chi arriva da tutte e due le parti."""
        for x, y in ((a, b), (b, a)):
            if puo(x, y):
                p, u = indietro(q, x, y, metri)
                for t in tipi:
                    C.metti(t, p, u, w["width"], w.get("senso"))

    # ---- ai semafori e alle linee: frecce, mezzeria continua, triangolo della precedenza
    for v, n, w, tipo, m in linee:
        if not P.dipinta(w):
            continue
        lunga, _, _ = P.braccio(v, n)
        corsia, unico = (0.0 if w.get("senso") else w["width"] / 4), bool(w.get("senso"))
        if P.mezzeria(w) and not unico and lunga > m + 12:
            pts = P.lisce(v, n, m + 0.3, min(m + 18, lunga - 6), 3.0)
            for a, b in zip(pts, pts[1:]):
                P.riga("bianco", a, b, 0.12)
        if tipo == "precedenza" and w["width"] >= 5:
            q = P.a_metri(v, n, m + 5.5)
            if q:
                P.vernice("triangolo", *q, dx=corsia)
        if giro(v) or lunga < m + 14 or w["width"] < 5:
            continue
        q = P.a_metri(v, n, m + (6.5 if tipo == "stop" else 5.0))
        arrivo = q[1]
        mosse = set()
        for k, x in g[v]:
            if k != n and puo(v, k) and (*n, *v, *k) not in vietate and prio(x["kind"]) >= 1:
                a = angolo(arrivo, verso(v, k))
                mosse.add("dritto" if abs(a) < 40 else "destra" if a > 0 else "sinistra")
        nome = {("dritto",): "freccia_dritto", ("destra",): "freccia_destra", ("sinistra",): "freccia_sinistra", ("destra", "dritto"): "freccia_dritto_destra",
                ("dritto", "sinistra"): "freccia_dritto_sinistra", ("destra", "sinistra"): "freccia_destra_sinistra"}
        for metri in (m + 6.5, m + 24.0):
            q = P.a_metri(v, n, metri)
            if not q or metri + 4 > lunga:
                continue
            if unico and w["width"] >= 6.4:          # due corsie: a sinistra chi gira a sinistra, a destra chi gira a destra
                for lato, resta in ((-1, mosse - {"destra"} or mosse), (1, mosse - {"sinistra"} or mosse)):
                    k = nome.get(tuple(sorted(resta)))
                    if k:
                        P.vernice(k, *q, dx=lato * w["width"] / 4)
                if metri == m + 6.5:
                    pts = P.lisce(v, n, m + 0.3, m + 20, 3.0)
                    for a, b in zip(pts, pts[1:]):
                        P.riga("bianco", a, b, 0.12)
            elif len(mosse) < 3 and nome.get(tuple(sorted(mosse))) and (tipo != "stop" or len(mosse) == 1 or prio(w["kind"]) >= 2):
                P.vernice(nome[tuple(sorted(mosse))], *q, dx=corsia)

    # ---- vie a senso unico: una freccia dritta ogni tanto, dove cominciano
    for v, arrivi in g.items():
        if len(arrivi) < 3:
            continue
        for n, w in arrivi:
            if w.get("senso") and puo(v, n) and P.dipinta(w) and w["width"] >= 4 and not attr(w).get("giro"):
                q = P.a_metri(v, n, P.largo(v, n) + 9)
                if q and P.braccio(v, n)[0] > 35:
                    P.vernice("freccia_dritto", q[0], (-q[1][0], -q[1][1]))

    # ---- rotatorie: preavviso, isole dipinte agli ingressi, "passa a destra" e frecce sull'isola centrale
    anelli = []
    for v, arrivi in g.items():
        if giro(v):
            gr = next((x for x in anelli if any(math.dist(v, q) < 45 for q in x)), None)
            gr.append(v) if gr else anelli.append([v])
    for anello in anelli:
        c = (sum(q[0] for q in anello) / len(anello), sum(q[1] for q in anello) / len(anello))
        raggio = sum(math.dist(c, q) for q in anello) / len(anello)
        for v in anello:
            for n, w in g[v]:
                if attr(w).get("giro"):
                    continue
                mezza = P.largo(v, n)
                if puo(n, v) and prio(w["kind"]) >= 1:
                    q = P.a_metri(v, n, 55)
                    if q and prio(w["kind"]) >= 2:
                        C.metti("pericolo_rotatoria", *q, w["width"], w.get("senso"))
                    u = verso(v, c)
                    isola = raggio - mezza                     # bordo dell'isola centrale
                    if isola > 1.2:
                        s = (c[0] - u[0] * (isola - 0.5), c[1] - u[1] * (isola - 0.5))
                        t = (u[1], -u[0])
                        C.esatto("passa_destra", s, u, 1.0)
                        if isola > 3:
                            for k in (-1, 1):
                                C.esatto("curva_modulo_destra", (s[0] + t[0] * 0.75 * k, s[1] + t[1] * 0.75 * k), u, 0.75)
                # isola a triangolo sulla mezzeria, zebrata, con la punta verso chi arriva
                if not w.get("senso") and P.dipinta(w) and w["width"] >= 7 and P.braccio(v, n)[0] > 25:
                    for k in range(6):
                        largo = 1.5 * (1 - k / 6)
                        q = P.a_metri(v, n, mezza + 2.0 + k * 1.5)
                        if q:
                            z = math.radians(45)
                            u = (q[1][0] * math.cos(z) - q[1][1] * math.sin(z), q[1][0] * math.sin(z) + q[1][1] * math.cos(z))
                            P.vernice("bianco", q[0], u, 0.4, max(0.5, largo * 1.2))
                    a, b = P.a_metri(v, n, mezza + 1.4), P.a_metri(v, n, mezza + 11)
                    if a and b:
                        s = sinistra(a[1])
                        for k in (-1, 1):
                            P.riga("bianco", (a[0][0] + s[0] * 0.85 * k, a[0][1] + s[1] * 0.85 * k), b[0], 0.12)
                        C.esatto("ostacolo", lungo(v, n, g, mezza + 10.2)[0], a[1], 0.65)
                        C.esatto("passa_destra", lungo(v, n, g, mezza + 10.2)[0], a[1], 1.2)

    # ---- semafori: preavviso sulle strade principali
    for v, n, w, tipo, m in linee:
        if tipo == "semaforo" and prio(w["kind"]) >= 2:
            q = P.a_metri(v, n, m + 50)
            if q and P.braccio(v, n)[0] > m + 65:
                C.metti("semaforo", *q, w["width"], w.get("senso"))

    # ---- strisce pedonali dove OSM non le ha: agli incroci delle strade principali, vicino al centro
    gia = [s[0] for s in strisce]
    for v, arrivi in g.items():
        grosse = [(n, w) for n, w in arrivi if prio(w["kind"]) >= 2]
        if len(arrivi) < 3 or not grosse or giro(v) or P.norma(v) > 0.85:
            continue
        for n, w in grosse:
            m = P.largo(v, n) + 3.0
            q = P.a_metri(v, n, m)
            if not q or not P.dipinta(w) or P.braccio(v, n)[0] < 25 or w["width"] < 5 or any(x[0] == v and x[1] == n for x in linee) or not lontani(gia, q[0], 70):
                continue
            a = round(math.degrees(math.atan2(*q[1]))) % 360
            C.p.setdefault("strisce", []).extend([round(q[0][0], 1), round(q[0][1], 1), a, round(w["width"], 1), 0])
            for s, no in ((1, (n, v)), (-1, (v, n))):
                if no not in contro:
                    C.metti("pedoni", (q[0][0] - q[1][0] * s * 2.5, q[0][1] - q[1][1] * s * 2.5), (q[1][0] * s, q[1][1] * s), w["width"])
            break

    # ---- porte del paese: fine centro abitato, limite dopo l'ingresso, anche a terra
    P.uscite = []
    for v, n, w in porte:
        p, u, _ = lungo(v, n, g, 8.0)
        if puo(n, v):
            C.metti("fine_paese", p, u, w["width"])
        if puo(v, n):
            q = P.a_metri(v, n, 38)
            if q:
                C.metti("limite_50", q[0], (-q[1][0], -q[1][1]), w["width"])
                if P.dipinta(w) and w["width"] >= 6:
                    P.vernice("limite_50", q[0], (-q[1][0], -q[1][1]), dx=0 if w.get("senso") else w["width"] / 4)
        P.uscite.append((v, n))
    for k in ("limite_30", "limite_50"):                 # i limiti veri di OSM anche sull'asfalto
        s = C.p.get(k, [])
        for i in range(0, len(s), 5):
            h = aggancia(s[i:i + 2], g, 2.0)
            w = h and next(x for m, x in g[h[1]] if m == h[2])
            if w and P.dipinta(w) and w["width"] >= 5 and prio(w["kind"]) >= 2:
                a = math.radians(s[i + 2])
                q = (s[i] + math.sin(a) * 6, s[i + 1] + math.cos(a) * 6)
                if lontani(P.__dict__.setdefault("lim_terra", []), q, 60) and not (k == "limite_50" and any(math.dist(q, x) < 90 for x, _ in P.uscite)):
                    P.vernice(k, q, (math.sin(a), math.cos(a)), dx=0 if w.get("senso") else w["width"] / 4)

    # ---- ZTL: telecamera sul palo, scritta a terra, fine zona per chi esce; zone residenziali
    for v, arrivi in g.items():
        for n, w in arrivi:
            altri = [(m, x) for m, x in arrivi if m != n]
            m = P.largo(v, n)
            if w.get("ztl") == 1 and any(not x.get("ztl") for _, x in altri):
                if puo(v, n):
                    p, u, _ = lungo(v, n, g, m + 1.2)
                    C.metti("telecamera", p, (-u[0], -u[1]), w["width"])
                    if P.dipinta(w) and w["width"] >= 4:
                        q = P.a_metri(v, n, m + 5)
                        if q:
                            P.vernice("ztl", q[0], (-q[1][0], -q[1][1]), dx=0 if w.get("senso") else w["width"] / 4)
                if puo(n, v):
                    C.metti("fine_ztl", *lungo(v, n, g, m + 1.5)[:2], w["width"], w.get("senso"))
            if w["kind"] == "living_street" and any(x["kind"] != "living_street" for _, x in altri):
                p, u, _ = lungo(v, n, g, m + 1.2)
                if puo(v, n):
                    C.metti("zona_residenziale", p, (-u[0], -u[1]), w["width"])
                if puo(n, v):
                    C.metti("fine_zona_residenziale", p, u, w["width"], w.get("senso"))

    # aree pedonali: dove una via pedonale comincia da una via per le auto
    visti = []
    for w in d["ways"]:
        if w["kind"] != "pedestrian":
            continue
        p = list(zip(w["points"][::2], w["points"][1::2]))
        for q in (p, p[::-1]):
            if q[0] in g and len(q) > 1 and math.dist(q[0], q[1]) > 1 and lontani(visti, q[0], 25):
                m = max(x["width"] for _, x in g[q[0]]) / 2 + 1.0
                u = verso(q[0], q[1])
                L = math.dist(q[0], q[1])
                if L > m + 0.5:
                    s = (q[0][0] + u[0] * m, q[0][1] + u[1] * m)
                    C.metti("area_pedonale", s, u, w["width"])
                    C.metti("fine_area_pedonale", s, (-u[0], -u[1]), w["width"])

    # ---- vie senza uscita: si tolgono le vie che finiscono nel nulla; dove cominciano va il cartello
    gg = {v: {n for n, _ in a} for v, a in g.items()}
    for w in d["ways"]:
        if w["kind"] in ("service", "track"):
            p = list(zip(w["points"][::2], w["points"][1::2]))
            for a, b in zip(p, p[1:]):
                if a != b:
                    gg.setdefault(a, set()).add(b)
                    gg.setdefault(b, set()).add(a)
    bordo = {v for v in gg if zona.fuori(d, *v) > -12} | {v for v, _, _ in porte}
    resto, coda, profondo = {v: set(n) for v, n in gg.items()}, [v for v in gg if len(gg[v]) == 1 and v not in bordo], {}
    while coda:
        v = coda.pop()
        if v in bordo or len(resto[v]) != 1:
            continue
        n = resto[v].pop()
        resto[n].discard(v)
        profondo[(n, v)] = math.dist(v, n) + max([profondo.get((v, x), 0) for x in gg[v]] or [0])
        if len(resto[n]) == 1:
            coda.append(n)
    for (v, n), lunga in profondo.items():
        w = next((w for m, w in g.get(v, ()) if m == n), None)
        if w and lunga > 30 and len(gg[v]) >= 3 and len(resto[v]) >= 2 and puo(v, n) and not w.get("ztl"):
            p, u, _ = lungo(v, n, g, P.largo(v, n) + 1.2)
            C.metti("senza_uscita", p, (-u[0], -u[1]), w["width"])

    # ---- fine del senso unico, strettoie, ingressi stretti del centro
    stretti, dentro = [], []
    for v, arrivi in g.items():
        for n, w in arrivi:
            for m, x in arrivi:
                if m == n or attr(w).get("giro") or attr(x).get("giro") or not puo(n, v) or not puo(v, m):
                    continue
                if abs(angolo(verso(n, v), verso(v, m))) > 30:
                    continue
                if w.get("senso") and not x.get("senso") and P.braccio(n, v)[0] > 0 and P.braccio(v, m)[0] > 40 and x["width"] >= 4:
                    p, u, _ = lungo(v, m, g, P.largo(v, m) + 1.5)
                    C.metti("doppio_senso", p, (-u[0], -u[1]), x["width"])
                if not w.get("senso") and not x.get("senso") and w["width"] - x["width"] >= 2.0 and x["width"] < 4.6 and w["width"] >= 5 and P.braccio(v, m)[0] > 12:
                    q = P.a_metri(v, n, 22)
                    if q and lontani(stretti, v, 60):
                        C.metti("strettoia", *q, w["width"])
                        fine = P.braccio(v, m)[1]
                        L = P.braccio(v, m)[0]
                        if x["width"] < 4 and 12 < L < 75:       # tratto breve in cui non si passa in due: chi entra ha la precedenza
                            p, u, _ = lungo(v, m, g, 1.0)
                            C.metti("alternato_hai", p, (-u[0], -u[1]), w["width"])
                            y = next((y for y, z in g[fine] if P.braccio(fine, y)[1] == v and abs(P.braccio(fine, y)[0] - L) < 0.1), None)
                            if y and len(g[fine]) >= 2:
                                p, u, _ = lungo(fine, y, g, 1.0)
                                C.metti("alternato_dai", p, (-u[0], -u[1]), x["width"])
        for n, w in arrivi:
            if len(arrivi) >= 3 and w["width"] < 3.4 and puo(v, n) and 0.3 < P.norma(v) < 0.55 and max(x["width"] for _, x in arrivi) >= 5 \
                    and P.norma(P.braccio(v, n)[1]) < P.norma(v) - 0.03 and lontani(dentro, v, 90):
                p, u, _ = lungo(v, n, g, P.largo(v, n) + 1.0)
                C.metti("larghezza_20", p, (-u[0], -u[1]), w["width"])
                if len(dentro) % 3 == 1:
                    C.metti("peso_35", p, (-u[0], -u[1]), w["width"])

    # ---- strade principali: diritto di precedenza dove incrociano le minori, ogni 250 m
    romb = []
    for v, arrivi in g.items():
        if len(arrivi) < 3 or giro(v) or any(math.dist(v, s) < 25 for s in semaf):
            continue
        if not any(x[0] == v and x[3] in ("stop", "precedenza") for x in linee):
            continue
        for n, w in arrivi:
            if prio(w["kind"]) >= 2 and puo(v, n) and not any(x[0] == v and x[1] == n for x in linee) and lontani(romb, v, 220):
                q = P.a_metri(v, n, P.largo(v, n) + 6)
                if q:
                    C.metti("diritto_precedenza", q[0], (-q[1][0], -q[1][1]), w["width"], w.get("senso"))

    luoghi(P, C, osm, vicina, due_versi, indietro, puo, lontani, strisce, gia, porte)
    direzioni(P, C, osm, giro, puo, vietate, porte, linee)
    muri(P, C, osm, puo, linee)
    d["terra"] = [{"k": k, "p": p} for k, p in sorted(P.terra.items())]
    d["targhe"] = [{"k": k, "t": t, "p": p} for (k, t), p in sorted(P.targhe.items())]
    d["stalli"] = P.posti


ORARI = ("8 - 20", "8 - 13  16 - 20", "9 - 13  16 - 21")


def luoghi(P, C, osm, vicina, due_versi, indietro, puo, lontani, strisce, gia, porte):
    """Fermate, scuole, ospedali, distributori, stazioni, parcheggi, passaggi a livello."""
    d, g = P.d, P.g
    centro = lambda pts: (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
    dentro = lambda p: zona.fuori(d, *p) < 0
    fatti = {}
    asse = lambda w: 0.0 if w.get("senso") else w["width"] / 4

    # --- fermate del bus: riquadro giallo a zig zag con la scritta
    s = C.p.get("fermata", [])
    occupati = [(s[0], 9) for s in strisce] + [(v, P.largo(v, v) + 9) for v in g if len(g[v]) >= 3]
    libero = lambda p, r=0: all(math.dist(p, q) > m + r for q, m in occupati)
    for i in range(0, len(s), 5):
        h = aggancia(s[i:i + 2], g, 4.0)
        if not h:
            continue
        w = next(x for m, x in g[h[1]] if m == h[2])
        a = math.radians(s[i + 2])
        u, q = (math.sin(a), math.cos(a)), h[3]
        t = (u[1], -u[0])
        L = math.dist(h[1], h[2])
        if not P.dipinta(w) or w["width"] < 6 or L < 14:
            continue
        v = ((h[2][0] - h[1][0]) / L, (h[2][1] - h[1][1]) / L)
        m = max(6.5, min(L - 6.5, math.dist(h[1], q)))
        q = (h[1][0] + v[0] * m, h[1][1] + v[1] * m)
        if not libero(q, -4):
            continue
        fuori, dentro_ = w["width"] / 2 - 0.15, w["width"] / 2 - 2.6
        pt = lambda x, y: (q[0] + t[0] * x + u[0] * y, q[1] + t[1] * x + u[1] * y)
        for y in (-6, 6):
            P.riga("giallo", pt(fuori, y), pt(dentro_, y), 0.12)
        P.riga("giallo", pt(dentro_, -6), pt(dentro_, 6), 0.12)
        P.riga("giallo", pt(fuori, -6), pt(fuori, 6), 0.12)
        for y in (-6, 3):                              # le due crocette ai capi, la scritta in mezzo
            P.riga("giallo", pt(fuori, y), pt(dentro_, y + 3), 0.12)
            P.riga("giallo", pt(dentro_, y), pt(fuori, y + 3), 0.12)
        P.vernice("bus", q, u, dx=(fuori + dentro_) / 2)
        occupati.append((q, 8))

    # --- luoghi di OSM con un cartello loro
    for tag, pts, area in osm:
        a, p = tag.get("amenity"), centro(pts)
        if not dentro(p):
            continue
        volta = lambda nome, r: lontani(fatti.setdefault(nome, []), p, r)
        if a in ("school", "kindergarten", "college") and volta("scuola", 90):
            h = vicina(p, 90)
            if h:
                q, x, y, w, _ = h
                due_versi(q, x, y, w, 35, "bambini", "limite_30")
                if P.dipinta(w) and w["width"] >= 5:
                    for i, j in ((x, y), (y, x)):
                        if puo(i, j):
                            r, u = indietro(q, i, j, 18)
                            P.vernice("scuola", r, u, dx=asse(w))
                            r2, u2 = indietro(q, i, j, 30)
                            if math.dist(r, r2) > 8:
                                P.vernice("bambini", r2, u2, dx=asse(w))
        elif a == "hospital" and volta("ospedale", 200):
            h = vicina(p, 150)
            if h:
                q, x, y, w, _ = h
                due_versi(q, x, y, w, 30, "ospedale", "no_clacson")
                due_versi(q, x, y, w, 6, "pronto_soccorso")
                if P.dipinta(w) and w["width"] >= 5:
                    P.vernice("mezzi_soccorso", q, verso_(x, y), dx=asse(w))
        elif a == "fuel" and volta("rifornimento", 60):
            h = vicina(p, 50)
            if h:
                due_versi(*h[:4], 40, "rifornimento")
        elif a in ("clinic", "doctors") and tag.get("name") and volta("no_clacson", 150):
            h = vicina(p, 50)
            if h:
                due_versi(*h[:4], 25, "no_clacson")
        elif a == "taxi" and volta("taxi", 60):
            h = vicina(p, 40)
            if h:
                q, x, y, w, lato = h
                u = verso_(x, y) if lato > 0 else verso_(y, x)
                C.metti("taxi", q, u, w["width"])
                if P.dipinta(w):
                    P.vernice("taxi", q, u, dx=w["width"] / 2 - 1.2)
        elif tag.get("railway") in ("station", "halt") and volta("stazione", 200):
            h = vicina(p, 90)
            if h:
                q, x, y, w, lato = h
                due_versi(q, x, y, w, 25, "stazione")
                u = verso_(x, y) if lato > 0 else verso_(y, x)
                if "taxi" not in fatti and w["width"] >= 6 and P.dipinta(w):
                    C.metti("taxi", q, u, w["width"])
                    P.vernice("taxi", q, u, dx=w["width"] / 2 - 1.2)
        elif (tag.get("leisure") in ("playground", "park") and tag.get("name")) and volta("gioco", 160):
            h = vicina(p, 60)
            if h and prio(h[3]["kind"]) >= 2:
                due_versi(*h[:4], 30, "pericolo_pedoni")

    # --- parcheggi: P (a pagamento con le strisce blu, a disco orario, libero)
    pagamento = []
    for tag, pts, area in osm:
        if tag.get("amenity") == "parking":
            f = tag.get("fee", "")
            pagamento.append((centro(pts), 1 if f and f != "no" else 0, tag.get("access") in ("private", "customers"), tag.get("maxstay")))
    for k, a in enumerate(x for x in d["areas"] if x["kind"] == "parcheggio"):
        p = list(zip(a["points"][::2], a["points"][1::2]))
        c = centro(p)
        vero = min(pagamento, key=lambda x: math.dist(x[0], c), default=None)
        vero = vero if vero and math.dist(vero[0], c) < 12 else None
        a.pop("blu", None)
        blu = vero[1] if vero else 0
        if not blu and not (vero and vero[2]) and P.norma(c) < 0.42:
            blu = 1                                    # attorno al centro si paga
        if blu:
            a["blu"] = 1
        h = min(((x, vicina(x, 25)) for x in p), key=lambda x: math.dist(x[0], x[1][0]) if x[1] else 1e9, default=(None, None))[1]
        if not h or (vero and vero[2]) or not lontani(fatti.setdefault("parcheggio", []), h[0], 30):
            continue
        q, x, y, w, lato = h
        u = verso_(x, y) if lato > 0 else verso_(y, x)
        if w.get("senso") and not puo(*((x, y) if lato > 0 else (y, x))):
            u = (-u[0], -u[1])
        tipo = "parcheggio_pagamento" if blu else "parcheggio_disco" if (vero and vero[3]) or (P.norma(c) < 0.6 and k % 3 == 0) else "parcheggio"
        C.metti(tipo, q, u, w["width"], w.get("senso"))
        if blu:
            C.metti(f"=bianco|0.055|[{ORARI[k % 3]}]", q, u, w["width"], w.get("senso"))

    # --- posti dipinti lungo le vie abbastanza larghe perché il traffico ci passi ancora in mezzo
    sosta = {}
    for tag, pts, area in osm:                          # quello che OSM sa della sosta, via per via (nome -> colore)
        if "highway" in tag and any(k.startswith("parking:") for k in tag):
            t = " ".join(v for k, v in tag.items() if k.startswith("parking:"))
            sosta[tag.get("name", "")] = 1 if "ticket" in t or "fee" in t else 0
    occupati += P.scritte
    botteghe = [centro(pts) for tag, pts, _ in osm if tag.get("shop") or tag.get("amenity") in ("bank", "pharmacy", "bar", "cafe", "post_office", "restaurant", "townhall")]
    uffici = [centro(pts) for tag, pts, _ in osm if tag.get("amenity") in ("pharmacy", "townhall", "post_office", "hospital", "clinic", "bank")]
    disabili = [centro(pts) for tag, pts, _ in osm if tag.get("amenity") == "parking_space" and tag.get("parking_space") == "disabled"]
    for w in d["ways"]:
        w.pop("stalli", None)
    visto, serviti = set(), []
    for v in g:
        if len(g[v]) == 2:
            continue
        for n, w in g[v]:
            L, fine, vie = P.braccio(v, n)
            chiave = frozenset((v, fine, round(L)))
            if chiave in visto or L < 34:
                continue
            visto.add(chiave)
            u0 = lungo(v, n, g, L / 2)[0]
            unico = bool(w.get("senso"))
            minima = 6.4 if unico else 8.5
            if any(x["width"] < minima or x.get("sosta") or not P.dipinta(x) or bool(x.get("senso")) != unico or P.attr(x).get("giro") for x in vie) \
                    or P.norma(u0) > 0.85 or w["kind"] == "primary":
                continue
            nome = sosta.get(w["name"])
            if nome is None and sum(math.dist(b, u0) < L / 2 + 25 for b in botteghe) < 1 and P.norma(u0) > 0.6:
                continue
            blu = nome if nome is not None else int(P.norma(u0) < 0.5)
            lati = (-1, 1) if not unico or w["width"] >= 7.4 else (1,)
            messi = 0
            for lato in lati:
                m0 = P.largo(v, n) + 11
                m1 = L - P.largo(fine, fine) - 11
                m, serie = m0, []
                while m + 5 <= m1:
                    a_, b_ = lungo(v, n, g, m)[0], lungo(v, n, g, m + 5)[0]
                    ok = abs(math.dist(a_, b_) - 5) < 0.05
                    if ok:
                        t = verso_(a_, b_)
                        c = ((a_[0] + b_[0]) / 2 + t[1] * lato * (w["width"] / 2 - 1), (a_[1] + b_[1]) / 2 - t[0] * lato * (w["width"] / 2 - 1))
                        ok = libero(((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2), -2) and not P.in_strada(c, 1.5, w) and not P.in_casa(c)
                    if ok and len(serie) < 8:
                        serie.append((a_, b_, t, c))
                        m += 5
                        continue
                    messi += stalli(P, C, serie, lato, w, blu, uffici, disabili, serviti)
                    m += 5 if len(serie) < 8 else 10    # ogni otto posti un varco
                    serie = []
                messi += stalli(P, C, serie, lato, w, blu, uffici, disabili, serviti)
            if messi:
                for x in vie:
                    x["stalli"] = 2.0 * len(lati) if not unico else 0.1
                if blu:
                    q, u, _ = lungo(v, n, g, P.largo(v, n) + 8)
                    if puo(v, n):
                        C.metti("parcheggio_pagamento", q, (-u[0], -u[1]), w["width"], unico)
                        C.metti(f"=bianco|0.055|[{ORARI[len(visto) % 3]}]", q, (-u[0], -u[1]), w["width"], unico)

    # --- divieti di sosta: orario e rimozione forzata sotto ai cartelli che ci sono
    s = C.p.get("divieto_sosta", [])[:]
    for i in range(0, len(s), 5):
        q, a = (s[i], s[i + 1]), math.radians(s[i + 2])
        C.sotto(q, a, "rimozione" if i % 15 == 0 else "=bianco|0.07|[0 - 24]")

    # --- passaggi a livello
    if PAESI is not None and d["town"] in PAESI.centro:
        c = centro_mondo(d)
        for r in PAESI.strade:
            q = r.get("incroci") or []
            for i in range(0, len(q), 7):
                p = (q[i] - c[0], q[i + 1] - c[1])
                if q[i + 6] < 1 or zona.fuori(d, *p) > 0:
                    continue
                h = vicina(p, 4)
                if not h:
                    continue
                x, a, b, w, _ = h
                for i2, j2 in ((a, b), (b, a)):
                    if not puo(i2, j2):
                        continue
                    pp, u = indietro(x, i2, j2, 45)
                    m = math.dist(pp, x)
                    if m < 9:
                        continue
                    C.metti("pl_barriere" if q[i + 6] > 1.5 else "pl_libero", pp, u, w["width"], w.get("senso"))
                    if m > 30:
                        C.metti("pl_tacche_1", pp, u, w["width"], w.get("senso"))
                    if P.dipinta(w) and w["width"] >= 5 and m > 15:
                        r2, u2 = indietro(x, i2, j2, 13)
                        P.vernice("pl", r2, u2, dx=asse(w))


def stalli(P, C, serie, lato, w, blu, uffici, disabili, serviti):
    """Una fila di posti accanto al marciapiede: righe, posto per i disabili e per il carico, auto."""
    if len(serie) < 2:
        return 0
    col = "blu" if blu else "bianco"
    mezza = w["width"] / 2
    pt = lambda p, t, x: (p[0] + t[1] * lato * x, p[1] - t[0] * lato * x)
    for i, (a, b, t, c) in enumerate(serie):
        speciale = None
        if i == 0:
            if any(math.dist(c, x) < 25 for x in disabili) and lontani(serviti, c, 20) or any(math.dist(c, x) < 60 for x in uffici) and lontani(serviti, c, 110):
                speciale = "disabili"
        elif i == len(serie) - 1 and len(serie) >= 5 and any(math.dist(c, x) < 60 for x in uffici) and lontani(serviti, c, 80):
            speciale = "carico"
        k = "giallo" if speciale else col
        P.riga(k, pt(a, t, mezza - 2), pt(b, t, mezza - 2), 0.12)
        P.riga(k, pt(a, t, mezza - 2), pt(a, t, mezza - 0.05), 0.12)
        if i == len(serie) - 1 or speciale:
            P.riga(k, pt(b, t, mezza - 2), pt(b, t, mezza - 0.05), 0.12)
        va = t if (lato > 0 or w.get("senso")) else (-t[0], -t[1])
        if w.get("senso") and P.contro and w["senso"] * segno(w, a, b) < 0:
            va = (-t[0], -t[1])
        if speciale:
            P.vernice(speciale, c, va if speciale == "carico" else (va[1], -va[0]))
            q = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if lato > 0 and va == t or lato < 0 and va != t:
                C.metti("parcheggio_disabili" if speciale == "disabili" else "=bianco|0.055|[CARICO E SCARICO 8 - 12]", q, va, w["width"], w.get("senso"))
        if speciale != "carico":
            P.posti.extend([round(c[0], 1), round(c[1], 1), round(math.degrees(math.atan2(*va))) % 360])
    return len(serie)


def segno(w, a, b):
    """1 se da a verso b si va nel verso dei punti della via."""
    p = list(zip(w["points"][::2], w["points"][1::2]))
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    best = min(zip(p, p[1:]), key=lambda s: abs(math.dist(s[0], m) + math.dist(s[1], m) - math.dist(*s)))
    return 1 if (best[1][0] - best[0][0]) * (b[0] - a[0]) + (best[1][1] - best[0][1]) * (b[1] - a[1]) > 0 else -1


def verso_(a, b):
    L = math.dist(a, b) or 1
    return (b[0] - a[0]) / L, (b[1] - a[1]) / L


PAESI = None


def centro_mondo(d):
    """Centro del paese in coordinate di gioco (il file può avere un centro un po' diverso da world.json)."""
    t, c = PAESI.t[d["town"]], PAESI.centro[d["town"]]
    a, b = PAESI.pro.metri(d["centerLat"], d["centerLon"]), PAESI.pro.metri(t["lat"], t["lon"])
    return c[0] + a[0] - b[0], c[1] + a[1] - b[1]


# luoghi del paese che meritano una freccia: (chiave OSM, valore) -> (scritta, stile, importanza)
METE = {("railway", "station"): ("STAZIONE", "bianco", 5), ("amenity", "hospital"): ("OSPEDALE", "bianco", 6), ("amenity", "townhall"): ("MUNICIPIO", "bianco", 4),
        ("landuse", "cemetery"): ("CIMITERO", "bianco", 2), ("leisure", "stadium"): ("STADIO", "bianco", 2), ("amenity", "police"): ("CARABINIERI", "bianco", 3),
        ("natural", "beach"): ("SPIAGGIA", "marrone", 5), ("leisure", "marina"): ("PORTO TURISTICO", "marrone", 3), ("tourism", "museum"): ("MUSEO", "marrone", 2),
        ("amenity", "university"): ("UNIVERSITÀ", "bianco", 2), ("landuse", "industrial"): ("ZONA INDUSTRIALE", "bianco", 1)}
MONUMENTI = {"galatina_santa_caterina": "S. CATERINA", "galatina_chiesa_madre": "CHIESA MADRE", "copertino_castello": "CASTELLO", "corigliano_castello": "CASTELLO",
             "soleto_guglia": "GUGLIA", "lecce_santa_croce": "S. CROCE", "lecce_duomo": "DUOMO", "gallipoli_castello": "CASTELLO", "gallipoli_porto": "PORTO",
             "otranto_cattedrale": "CATTEDRALE", "otranto_castello": "CASTELLO", "otranto_porto": "PORTO", "castro_castello": "CASTELLO", "castro_porto": "PORTO",
             "tricase_palazzo_gallone": "PALAZZO GALLONE", "leuca_faro": "FARO", "leuca_basilica": "BASILICA", "leuca_porto": "PORTO", "torresangiovanni_faro": "FARO",
             "portocesareo_torre": "TORRE CESAREA", "melpignano_convento": "CONVENTO", "nardo_san_domenico": "S. DOMENICO", "portocesareo_spiaggia": "SPIAGGIA"}


def direzioni(P, C, osm, giro, puo, vietate, porte, linee):
    """Frecce per gli altri paesi (blu), per i luoghi del paese (bianche) e per i monumenti (marroni) agli incroci principali."""
    import heapq
    d, g = P.d, P.g
    mete = []                                             # (scritta, stile, importanza, vertici d'arrivo)
    c = centro_mondo(d)
    uscite = PAESI.porte(d["town"])
    for v, n, w in porte:
        m = (c[0] + v[0], c[1] + v[1])
        u = min(uscite, key=lambda x: math.dist(x[0], m), default=None)
        if not u or math.dist(u[0], m) > 60 or not puo(n, v):
            continue
        dove = {k: x for k, x in u[3].items()}
        if not dove:
            r = next(r for r in PAESI.w["roads"] if r["id"] == u[2])
            dove = {k: math.dist(PAESI.centro[k], c) for k in r["towns"] if k in PAESI.t and k != d["town"]}
        for i, k in enumerate(PAESI.scelti(dove, 3)):
            mete.append((PAESI.nome(k), "blu", (7 if i == 0 else 5) + PESO.get(k, 1), {v}))
        P.uscite.append((v, n, dove))
    centro = lambda pts: (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
    vicino = lambda p, r: (lambda h: {h[1], h[2]} if h else None)(aggancia(p, g, r))
    presi = {}
    for tag, pts, area in osm:
        for (k, val), (t, stile, peso) in METE.items():
            if tag.get(k) == val and zona.fuori(d, *centro(pts)) < 40:
                v = vicino(centro(pts), 160)
                if v and (t not in presi or t in ("SPIAGGIA",)):
                    presi.setdefault(t, (t, stile, peso, set()))[3].update(v)
    for p in PAESI.w["pois"]:
        if p["id"] in MONUMENTI and p.get("town") == d["town"]:
            q = PAESI.pro.metri(p["lat"], p["lon"])
            o = PAESI.pro.metri(d["centerLat"], d["centerLon"])
            v = vicino((q[0] - o[0], q[1] - o[1]), 160)
            t = MONUMENTI[p["id"]]
            if v and t not in presi:
                presi[t] = (t, "marrone", 3, v)
    v = vicino((0.0, 0.0), 120)
    if v:
        mete.append(("CENTRO", "bianco", 7, v))
    mete += list(presi.values())

    # a ogni incrocio: di là, quanti metri mancano a ogni meta (rispettando i sensi unici)
    prima = {}
    for v in g:
        for n, w in g[v]:
            if puo(v, n):
                prima.setdefault(n, []).append((v, math.dist(v, n) * (1.0 if prio(w["kind"]) >= 2 else 1.6) * (1.5 if w.get("ztl") else 1)))
    dist = []
    for t, stile, peso, arrivo in mete:
        m, coda = {v: 0.0 for v in arrivo}, [(0.0, i, v) for i, v in enumerate(arrivo)]
        heapq.heapify(coda)
        k = len(coda)
        while coda:
            x, _, v = heapq.heappop(coda)
            if x > m[v]:
                continue
            for u, l in prima.get(v, ()):
                if x + l < m.get(u, 1e18):
                    m[u] = x + l
                    k += 1
                    heapq.heappush(coda, (x + l, k, u))
        dist.append(m)

    messi = []
    ordine = sorted((v for v in g if len(g[v]) >= 3), key=lambda v: (-sum(prio(w["kind"]) >= 2 for _, w in g[v]), v))
    for v in ordine:
        principali = [n for n, w in g[v] if prio(w["kind"]) >= 2]
        if len(principali) < 2 and not (principali and len(g[v]) >= 4):
            continue
        for n, w in g[v]:
            if prio(w["kind"]) < 2 or not puo(n, v) or P.attr(w).get("giro"):
                continue
            q = P.a_metri(v, n, P.largo(v, n) + 20) or P.a_metri(v, n, P.largo(v, n) + 11)
            if not q or P.braccio(v, n)[0] < 26:
                continue
            arrivo, voci = lungo(v, n, g, 4)[1], []
            for (t, stile, peso, fine), m in zip(mete, dist):
                strade = [(m[k] + math.dist(v, k), k) for k, x in g[v] if k != n and puo(v, k) and k in m and (*n, *v, *k) not in vietate and prio(x["kind"]) >= 1]
                if not strade or v in fine or m.get(v, 0) > (6000 if stile == "blu" else 2600):
                    continue
                k = min(strade)[1]
                if giro(v):                               # nella rotatoria conta da che parte si esce
                    a = rotonda(P, v, k, m, arrivo)
                else:
                    a = angolo(arrivo, verso_(v, k))
                if a is None or abs(a) > 150:
                    continue
                voci.append((peso, t, stile, "↑" if abs(a) < 35 else "→" if a > 0 else "←"))
            if len({x[3] for x in voci}) < 2 and not any(x[3] != "↑" for x in voci):
                continue                                  # tutti dritti: il cartello non serve
            if not lontani(messi, q[0], 45):
                continue
            voci.sort(reverse=True)
            voci = [x for x in voci if x[2] == "blu"][:3] + [x for x in voci if x[2] != "blu"][:2]
            voci.sort(key=lambda x: ("↑←→".index(x[3]), -x[0]))
            righe = [(stile, f"{t} →" if f == "→" else f"{f} {t}") for _, t, stile, f in voci]
            for k in reversed(pannelli(righe, 0.12)):
                C.metti(k, *q, w["width"], w.get("senso"), quanti=5, solo=True)

    # dopo l'ultimo incrocio: conferma con i chilometri, sulle porte del paese
    for x in P.uscite:
        if len(x) < 3:
            continue
        v, n, dove = x
        q = P.a_metri(v, n, 45)
        if q and dove:
            w = next(w for m, w in g[v] if m == n)
            nomi = sorted(PAESI.scelti(dove, 3), key=lambda k: dove[k])
            o = (c[0] + v[0], c[1] + v[1])
            for k in reversed(pannelli([("blu", f"{PAESI.nome(k)} {PAESI.km(o, k)}") for k in nomi], 0.14)):
                C.metti(k, *q, w["width"], w.get("senso"), quanti=3, solo=True)


def rotonda(P, v, k, m, arrivo):
    """Angolo fra chi entra nella rotatoria in v e l'uscita giusta per una meta (m = metri che mancano da ogni vertice)."""
    g, prec, c = P.g, v, v
    for _ in range(60):
        avanti = [(m[x] + math.dist(c, x), x, w) for x, w in g[c] if (c, x) not in P.contro and x in m and x != prec]
        if not avanti:
            return None
        _, x, w = min(avanti, key=lambda a: a[0])
        if not P.attr(w).get("giro"):
            return angolo(arrivo, verso_(c, x))
        prec, c = c, x
    return None


def muri(P, C, osm, puo, linee):
    """Nomi delle vie, numeri civici, passi carrabili, specchi e senso unico sui muri."""
    d, g = P.d, P.g
    # --- nomi delle vie: targa di marmo sul muro d'angolo; dove le case non arrivano al marciapiede, su palo
    scritti = {}
    for v, arrivi in g.items():
        if len({w["name"] for _, w in arrivi}) < 2 and len(arrivi) < 3:
            continue
        for n, w in arrivi:
            nome = nome_via(w["name"])
            if not nome or P.braccio(v, n)[0] < 14 or not lontani(scritti.setdefault(nome, []), v, 45):
                continue
            fatto = False
            for m in (P.largo(v, n) + 3.5, P.largo(v, n) + 6, P.largo(v, n) + 9):
                p, u, resto = lungo(v, n, g, m)
                if resto < m - 0.5:
                    break
                for lato in (1, -1):
                    s = (-u[1] * lato, u[0] * lato)
                    h = P.muro(p, s, w["width"] / 2 + 5)
                    if h and h[0] > w["width"] / 2 and h[1][0] * -s[0] + h[1][1] * -s[1] > 0.8 and min(h[2], h[3]) > 0.55:
                        P.targa(f"marmo|{0.062 if max(map(len, nome.split('|'))) < 14 else 0.05}", nome, (p[0] + s[0] * h[0], p[1] + s[1] * h[0]), h[1], 3.05)
                        fatto = True
                        break
                if fatto:
                    break
            if not fatto and prio(w["kind"]) >= 1 and P.norma(v) > 0.45:
                p, u, _ = lungo(v, n, g, P.largo(v, n) + 1.0)
                C.metti(f"=bianco|0.07|[{nome.replace('|', ' ')}]", p, (-u[0], -u[1]), w["width"], quanti=2)

    # --- numeri civici veri di OSM, sul muro della loro casa
    for tag, pts, area in osm:
        num = tag.get("addr:housenumber", "").upper().replace(" ", "")
        if not num or len(pts) > 1 or len(num) > 5 or any(c not in PASSI for c in num) or zona.fuori(d, *pts[0]) > -5:
            continue
        h = aggancia(pts[0], g, 25.0)
        if not h or h[0] < 0.5:
            continue
        s = verso_(h[3], pts[0])
        m = P.muro(h[3], s, 26.0)
        if m and abs(m[0] - h[0]) < 6 and min(m[2], m[3]) > 0.25 and m[1][0] * -s[0] + m[1][1] * -s[1] > 0.6:
            P.targa("marmo|0.07", num, (h[3][0] + s[0] * m[0], h[3][1] + s[1] * m[0]), m[1], 2.35)

    # --- passo carrabile accanto ai cancelli e alle vie private
    cancelli, messi = [], []
    for tag, pts, area in osm:
        if tag.get("barrier") in ("gate", "lift_gate") and len(pts) == 1:
            cancelli.append(pts[0])
        elif tag.get("highway") == "service" and tag.get("service") == "driveway":
            cancelli += [pts[0], pts[-1]]
    for p in cancelli:
        h = aggancia(p, g, 12.0)
        if not h or zona.fuori(d, *p) > -5 or not lontani(messi, p, 14):
            continue
        s = verso_(h[3], p) if h[0] > 0.8 else None
        w = next(x for m, x in g[h[1]] if m == h[2])
        u = verso_(h[1], h[2])
        for lato in ((1, -1) if s is None else (1 if s[0] * u[1] - s[1] * u[0] > 0 else -1,)):
            t = (u[1] * lato, -u[0] * lato)
            for sp in (2.0, -2.0, 3.0, -3.0, 4.5, -4.5):
                q = (h[3][0] + u[0] * sp, h[3][1] + u[1] * sp)
                m = P.muro(q, t, w["width"] / 2 + 6)
                if m and m[0] > w["width"] / 2 and min(m[2], m[3]) > 0.4 and -(m[1][0] * t[0] + m[1][1] * t[1]) > 0.8:
                    P.targa("passo_carrabile", "", (q[0] + t[0] * m[0], q[1] + t[1] * m[0]), m[1], 2.0)
                    break

    # --- di fronte a chi arriva a un incrocio a T: senso unico della via che si trova davanti, specchio se non si vede
    specchi = [pts[0] for tag, pts, _ in osm if tag.get("highway") == "traffic_mirror"]
    messi, sensi = [], []
    for v, arrivi in g.items():
        if len(arrivi) != 3:
            continue
        for n, w in arrivi:
            if not puo(n, v) or P.braccio(v, n)[0] < 12:
                continue
            u = lungo(v, n, g, 4)[1]
            altri = [(m, x) for m, x in arrivi if m != n]
            if any(abs(abs(angolo(u, verso_(v, m))) - 90) > 35 for m, _ in altri):
                continue
            h = P.muro(v, u, P.largo(v, n) + 5)
            if not h or h[0] < P.largo(v, n) or min(h[2], h[3]) < 0.6 or -(h[1][0] * u[0] + h[1][1] * u[1]) < 0.75:
                continue
            q = (v[0] + u[0] * h[0], v[1] + u[1] * h[0])
            aperte = [m for m, _ in altri if puo(v, m)]
            if len(aperte) == 1 and lontani(sensi, q, 20):
                P.targa("senso_unico_" + ("destra" if angolo(u, verso_(v, aperte[0])) > 0 else "sinistra"), "", q, h[1], 2.75)
            elif len(aperte) == 2:
                p = lungo(v, n, g, P.largo(v, n) + 2)[0]
                t = (-u[1], u[0])
                chiuso = [P.muro(p, (t[0] * k, t[1] * k), w["width"] / 2 + 1.6) for k in (-1, 1)]
                if (all(chiuso) and w["width"] < 6 or any(math.dist(x, v) < 25 for x in specchi)) and lontani(messi, q, 70):
                    P.targa("specchio", "", q, h[1], 2.5)


def nome_via(nome):
    """Il nome come sta sulla targa: maiuscolo, su due righe se lungo. Vuoto se non è un nome di via."""
    n = nome.upper().replace("’", "'").strip()
    if len(n) < 5 or any(c not in PASSI for c in n) or n.startswith(("STRADA PROVINCIALE", "STRADA STATALE", "SP", "SS")):
        return ""
    if len(n) > 15 and " " in n:
        parti = n.split(" ")
        k = min(range(1, len(parti)), key=lambda i: max(len(" ".join(parti[:i])), len(" ".join(parti[i:]))))
        n = " ".join(parti[:k]) + "|" + " ".join(parti[k:])
    return n


def carica_paesi():
    global PAESI
    if PAESI is None:
        PAESI = Paesi()
    return PAESI
