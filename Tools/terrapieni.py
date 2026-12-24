"""
Città chiuse da mura a picco: Gallipoli vecchia (un pianoro solo, più la strada rialzata del ponte del Seicento) e Otranto
vecchia (più strati di terreno: città, fossato, castello, torri e ponti). I giri stanno in sorgenti/terrapieni.json. In più le piazze su
più livelli, coi muri fatti da un modello invece che dal gioco (Tuglie: "assi" e "nodi"), e le marine col lungomare in alto e la riva
in basso (Santa Maria al Bagno: "lungomare"). A Leuca ci sono tutte e due: "passi" = lati del filo senza muro (una via scende al porto),
"rifai" = [x, y, raggio], riva alta da rifare con le quote misurate anche lontano dai muri.

Otranto ha strati e lungomare insieme: "scartaSotto" e "scartaSopra" = [a, b, distanza, quota, (1 = solo fuori dalle mura)], misure da non contare
lungo un tratto di mura; "vieScostate" = le strade a filo del muro si spostano dentro.
"viadotti" (la tangenziale di Otranto) = strade che passano alte sopra una valle: "asse" = [x, y, quota] del piano, da una testata all'altra, "largo" =
metri fra un bordo e l'altro, "rilevati" = gli accessi, [x, y, quota]: lì è il terreno a mettersi alla quota della strada. Ogni tratto dell'asse è uno
strato di genere "viadotto" (Viadotti.Impalcato), in fondo agli altri; le testate vanno ad almeno 50 m da quello che passa sotto, se no la griglia da 25 m
lo tira su. Le vie che ci passano sotto si tagliano ai fianchi: il pezzo di mezzo va in "sottovie". Alberi e case sotto il piano spariscono.

Una cava di pietra accanto a un paese (Melpignano) è uno strato di genere "cava": come un fossato, ma con la parete dritta tagliata
nella roccia, senza scarpa né parapetto; "quote" = il fondo, "porte" = i lati da cui si entra in piano, "recinti" = [{alto, punti}] i muri di cinta sull'orlo.
"vieCorrette" = [{nome, da, punti}]: una via che OpenStreetMap disegna spostata, o tagliata al vecchio bordo del paese: dopo il vertice "da" passa da "punti".
Un canale che attraversa il paese (Torre San Giovanni) è uno strato di genere "canale": muri dritti col muretto basso, il fondo sotto il
livello del mare ("quota" negativa: l'acqua ce la mette il mare del gioco) e sopra i ponti piatti delle strade (strati "ponte", prima di lui).
"scalette" = i lati con la scaletta che scende lungo il muro; "coperti" = lati aperti, dove di là c'è il mare o un altro strato; "foce" = i due punti
della costa dove sbocca: fra l'uno e l'altro niente riva.
Dove la riva è di scogli bassi e un muro non c'è (Torre Colimena) basta "rivaVera" = metri dalla linea di costa oltre i quali il terreno
resta alla quota misurata invece di scendere a zero.
"cataste" = [x, y, verso, blocchi in fila, file, strati, 1 = vecchi]: blocchi di pietra accatastati accanto a una cava (Mura.Catasta).

Attorno a un giro solo si mettono altri pezzi in "aggiunti" (Gallipoli): genere "strada" (via rialzata) o "lungomare" (terra sopra il muro
della riva). "misurato": true = usa le quote vere delle vie (dbt_cache/<paese>_quote.json); "quote" = [x, y, quota] a mano; "coperti" = lati
del giro contro un muro più alto di un altro pezzo: niente muro, ma le due quote restano diverse. Se c'è <paese>_quote.json lo usa anche il pianoro.

    python3 Tools/terrapieni.py [paese]     # dopo dettagli_citta.py, viabilita.py e porti.py: sistema i dati del paese
    python3 Tools/genera_rilievo.py         # poi: le due quote (pianoro e parte bassa) finiscono in rilievo.bytes

Nel paese: toglie i muri che OpenStreetMap disegna sul giro (in gioco lì ci sono le mura vere, Scripts/World/Mura.cs), taglia
le vie che lo attraversano fuori dalle porte, sposta dentro i marciapiedi disegnati proprio sul muro e scrive rampe e ponti.
Si può rilanciare quante volte si vuole.
"""
import json
import math
import os
import struct
import sys

import numpy as np

import zona

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
M_LAT, M_LON = 110574.0, 111320.0
MURO, PORTA, VARCO, ARCATA, ARCHI, SCALA = 0, 1, 2, 3, 4, 5      # ARCATA: fianco di un ponte, lo costruisce Mura.Ponte; ARCHI: muro
# sull'acqua con le arcate; SCALA: apertura nel muretto del lungomare, con la scaletta che scende (Mura.Scaletta)
COPERTO = 9            # solo qui: lato contro un muro più alto di un altro strato. Nel gioco è una porta (niente muro), ma le quote non si legano
GENERI = ("pianoro", "fossato", "ponte", "basamento", "torre", "passerella", "strada", "lungomare", "cava", "canale", "viadotto")
SCAVI = ("fossato", "cava", "canale")      # strati più bassi del terreno attorno: il muro guarda dentro
# passerella: ponte senza parapetto; strada: via rialzata su muri di sostegno, col parapetto a pilastrini
SALITA = 0.14          # pendenza massima delle vie che dalla porta salgono sul pianoro


def sorgenti():
    d = json.load(open(os.path.join(QUI, "sorgenti", "terrapieni.json"), encoding="utf-8"))
    d = {k: v for k, v in d.items() if not k.startswith("_")}
    for s in d.values():
        if "assi" in s:
            in_metri(s)
        if "stratiAMano" in s:                         # gli altri li riscrive lo script del modello (Leuca, la cascata)
            s["strati"] = s["strati"] + s["stratiAMano"]
    return d


def quote_vie(paese):
    """Le quote di vie e case del DBT (dbt_cache/<paese>_quote.json) senza quelle sbagliate all'origine: "quoteSbagliate" = giri.
    Dove il DBT non è stato letto, i piedi delle case della Carta Tecnica."""
    f = os.path.join(QUI, "dbt_cache", paese + "_quote.json")
    if os.path.exists(f):
        m = np.array(json.load(open(f, encoding="utf-8")), float)
    else:
        m = np.array(json.load(open(os.path.join(QUI, "ctr_cache", paese + ".json"), encoding="utf-8"))["piedi"], float)
    s = sorgenti().get(paese, {})
    for g in s.get("quoteSbagliate", []):
        m = m[~dentro(g, m[:, 0], m[:, 1])]
    for v in s.get("viadotti", []):                    # prese sull'impalcato: il terreno sta molto più in basso
        for a, b, *_ in tratti_viadotto(v):
            u = ((m[:, 0] - a[0]) * (b[0] - a[0]) + (m[:, 1] - a[1]) * (b[1] - a[1])) / math.dist(a[:2], b[:2]) ** 2
            m = m[(u < 0) | (u > 1) | (distanza([(a[:2], b[:2])], m[:, 0], m[:, 1]) > v["largo"] / 2 + 4) | (m[:, 2] < min(a[2], b[2]) - 6)]
    return m


def tratti_viadotto(v):
    """I pezzi dritti di un viadotto: [(a, b, giro)], coi capi dell'asse e i quattro angoli (sinistra di a, sinistra di b, destra di b, destra di a).
    Dove l'asse gira i due pezzi si toccano a metà angolo."""
    asse, m = [np.array(p, float) for p in v["asse"]], v["largo"] / 2
    versi = [(b - a)[:2] / math.dist(a[:2], b[:2]) for a, b in zip(asse, asse[1:])]
    lato = []
    for i, p in enumerate(asse):
        d, e = versi[max(0, i - 1)], versi[min(i, len(versi) - 1)]
        n = np.array([-d[1] - e[1], d[0] + e[0]])
        n *= m / (n @ np.array([-d[1], d[0]]))
        lato.append([tuple(round(float(c), 2) for c in p[:2] + n * k) for k in (1, -1)])
    return [(tuple(a), tuple(b), [lato[i][0], lato[i + 1][0], lato[i + 1][1], lato[i][1]]) for i, (a, b) in enumerate(zip(v["asse"], v["asse"][1:]))]


def lungo_vie(paese, x, y, oltre=2.5):
    """Quali punti (metri dal centro del paese) stanno su una via o al massimo a `oltre` metri dal suo bordo."""
    vicino = np.zeros(len(x), bool)
    for w in json.load(open(os.path.join(RES, "towns", paese + ".json"), encoding="utf-8-sig"))["ways"]:
        v = np.array(w["points"], np.float64).reshape(-1, 2)
        for (ax, ay), (bx, by) in zip(v[:-1], v[1:]):
            lungo = max((bx - ax) ** 2 + (by - ay) ** 2, 1e-6)
            u = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / lungo, 0.0, 1.0)
            vicino |= np.hypot(x - ax - u * (bx - ax), y - ay - u * (by - ay)) < w["width"] / 2 + oltre
    return vicino


def quote_curve(paese):
    """Le curve di livello della Carta Tecnica (ctr_cache/<paese>_curve.json, da altezze_ctr.py --curve), dove il paese ha "curve": true,
    più i punti messi a mano ("quotePiu": [x, y, quota], per una via senza misure). Vicino a una via misurata comanda la via: la griglia è
    di 25 metri, e una curva in fondo a un canalone la tirerebbe giù ("curveDalleVie" = da quanti metri in là valgono, 22 se manca).
    "curveSbagliate" = giri dove le curve non contano: una parete così ripida che la griglia tirerebbe giù anche la via in cima."""
    s = sorgenti().get(paese, {})
    if not s.get("curve"):
        return np.zeros((0, 3))
    m = np.array(json.load(open(os.path.join(QUI, "ctr_cache", paese + "_curve.json"), encoding="utf-8")), float)
    for g in s.get("curveSbagliate", []):
        m = m[~dentro(g, m[:, 0], m[:, 1])]
    vie = quote_vie(paese)
    a_mano = np.array(s.get("quotePiu", []), float).reshape(-1, 3)
    vie = np.concatenate([vie[lungo_vie(paese, vie[:, 0], vie[:, 1])], a_mano])
    lontano = np.array([np.hypot(vie[:, 0] - x, vie[:, 1] - y).min() > s.get("curveDalleVie", 22) for x, y, _ in m])
    return np.concatenate([m[lontano], a_mano])


def in_metri(s):
    """"assi": le misure sono prese lungo la facciata di un palazzo (x a destra, d verso la piazza): da lì a metri est e nord."""
    (ox, oy), a = s["assi"]["origine"], math.radians(s["assi"]["heading"])
    giu = lambda p: [round(ox + p[0] * math.cos(a) - p[1] * math.sin(a), 2), round(oy - p[0] * math.sin(a) - p[1] * math.cos(a), 2), *p[2:]]
    for t in s["strati"]:
        for chiave in ("giro", "piano"):
            if chiave in t:
                t[chiave] = [giu(p) for p in t[chiave]]
    for chiave in ("nodi", "muriVia", "vieVia", "vernici", "posti"):
        s[chiave] = [giu(p) for p in s.get(chiave, [])]
    s["giunti"] = [[giu(p) for p in g] for g in s.get("giunti", [])]
    for w in s.get("vie", []):
        w["punti"] = [giu(p) for p in w["punti"]]


def lati(s):
    """[(a, b, tipo)] del giro."""
    g = [tuple(p) for p in s["giro"]]
    coppie = {}
    for tipo, chiave in ((PORTA, "porte"), (VARCO, "varchi"), (ARCHI, "arcate"), (COPERTO, "coperti")):
        for a, b in s.get(chiave, []):
            coppie[(tuple(a), tuple(b))] = coppie[(tuple(b), tuple(a))] = tipo
    out = [(a, b, coppie.pop((a, b), MURO)) for a, b in zip(g, g[1:] + g[:1])]
    for a, b, _ in out:
        coppie.pop((b, a), None)
    if coppie:
        raise SystemExit(f"terrapieni.json: porte o varchi che non sono lati del giro: {list(coppie)}")
    return out


def dentro(g, x, y):
    """Punto dentro il giro? (anche con numpy)"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    s = np.zeros(x.shape, bool)
    for (a, b), (c, e) in zip(g, g[1:] + g[:1]):
        if b != e:
            s ^= ((b > y) != (e > y)) & (x < (c - a) * (y - b) / (e - b) + a)
    return s


def distanza(seg, x, y):
    """Distanza dal più vicino dei segmenti [(a, b, ...)] (anche con numpy)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = np.full(x.shape, 1e9)
    for (a, b), (c, e), *_ in seg:
        l = (c - a) ** 2 + (e - b) ** 2
        t = np.clip(((x - a) * (c - a) + (y - b) * (e - b)) / l, 0, 1)
        m = np.minimum(m, np.hypot(x - a - t * (c - a), y - b - t * (e - b)))
    return m


def incrocio(p, q, a, b):
    """Parametro lungo p-q dove incrocia a-b, o None."""
    rx, ry, sx, sy = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
    k = rx * sy - ry * sx
    if abs(k) < 1e-9:
        return None
    t = ((a[0] - p[0]) * sy - (a[1] - p[1]) * sx) / k
    u = ((a[0] - p[0]) * ry - (a[1] - p[1]) * rx) / k
    return t if 0 <= t <= 1 and 0 <= u <= 1 else None


# ---------------------------------------------------------------------------------------------- più strati (Otranto vecchia)

def prepara(s):
    """Gli strati di un paese: ognuno {genere, giro, seg: [(a, b, tipo, altro)]}. Vale il primo strato che contiene il punto;
    'altro' è lo strato di là dal lato (indice + 1, 0 = terreno normale). Il tipo di ogni lato si ricava da chi c'è di qua e di là."""
    ss = [dict(t, genere=t.get("genere", "pianoro")) for t in s["strati"]]
    for t in ss:
        if "sinistra" in t:
            t["giro"] = [t["sinistra"][0][:2], t["sinistra"][1][:2], t["destra"][1][:2], t["destra"][0][:2]]
        t["giro"] = [tuple(p) for p in t["giro"]]
        t["lati"] = list(zip(t["giro"], t["giro"][1:] + t["giro"][:1]))
    tutti = [l for t in ss for l in t["lati"]]

    riquadri = [(min(p[0] for p in t["giro"]), min(p[1] for p in t["giro"]), max(p[0] for p in t["giro"]), max(p[1] for p in t["giro"])) for t in ss]

    def quale(x, y):
        for k, (t, (x0, y0, x1, y1)) in enumerate(zip(ss, riquadri)):
            if x0 <= x <= x1 and y0 <= y <= y1:
                su = False
                for (a, b), (c, e) in t["lati"]:
                    if (b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a:
                        su = not su
                if su:
                    return k + 1
        return 0

    segnati = {tipo: [(tuple(a), tuple(b)) for a, b in s.get(chiave, [])] for tipo, chiave in ((PORTA, "porte"), (VARCO, "varchi"), (SCALA, "scalette"), (COPERTO, "coperti"))}
    usati = set()
    for k, t in enumerate(ss):
        t["seg"] = []
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in t["lati"])
        for a, b in t["lati"]:
            lungo = math.dist(a, b)
            # il lato si spezza dove tocca o incrocia il giro di un altro strato: ogni pezzo ha un solo vicino
            tagli = {0.0, 1.0}
            for c, d in tutti:
                u = incrocio(a, b, c, d)
                if u is not None:
                    tagli.add(u)
                u = ((c[0] - a[0]) * (b[0] - a[0]) + (c[1] - a[1]) * (b[1] - a[1])) / lungo ** 2
                if 0 < u < 1 and math.dist(c, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)) < 0.05:
                    tagli.add(u)
            tagli = sorted(tagli)
            buoni = [0.0]
            for u in tagli[1:-1]:
                if (u - buoni[-1]) * lungo > 0.08 and (1 - u) * lungo > 0.08:
                    buoni.append(u)
            n = ((b[1] - a[1]) / lungo, -(b[0] - a[0]) / lungo) if area > 0 else (-(b[1] - a[1]) / lungo, (b[0] - a[0]) / lungo)
            for u, v in zip(buoni, buoni[1:] + [1.0]):
                p, q = [(round(a[0] + (b[0] - a[0]) * w, 2), round(a[1] + (b[1] - a[1]) * w, 2)) for w in (u, v)]
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                qua, la = quale(m[0] - n[0] * 0.04, m[1] - n[1] * 0.04), quale(m[0] + n[0] * 0.04, m[1] + n[1] * 0.04)
                tipo = next((tp for tp, v_ in segnati.items() if (a, b) in v_ or (b, a) in v_), None)
                if tipo is not None:
                    usati.add((a, b))
                genere = t["genere"]
                if qua != k + 1 or qua == la or 0 < la <= k:
                    tipo, la = PORTA, qua if qua != k + 1 else la      # coperto da uno strato di sopra: il lato è suo
                    pari = False
                elif tipo in (PORTA, COPERTO):
                    pari, tipo = tipo == PORTA, PORTA
                elif "sinistra" in t:
                    pari = la == 0 or ss[la - 1]["genere"] not in SCAVI
                    tipo = PORTA if pari else ARCATA
                else:
                    pari = False
                    tipo = tipo if tipo is not None else VARCO if genere == "basamento" else MURO
                t["seg"].append((p, q, tipo, la, pari))
                if tipo == ARCATA and (a, b) in (t["lati"][1], t["lati"][3]):
                    print(f"  ATTENZIONE {t["nome"]}: un capo sporge sul fossato in {p}: allungare il ponte")
    di_altri = {(tuple(a[:2]), tuple(b[:2])) for l in s.get("lungomare", []) for a, b in zip(l["filo"], l["filo"][1:])}
    for v in segnati.values():
        for a, b in v:
            if (a, b) not in di_altri and (b, a) not in di_altri and (a, b) not in usati and (b, a) not in usati:
                raise SystemExit(f"terrapieni.json: porta o varco che non è un lato di nessun giro: {a} {b}")
    return ss, quale


def sul_lungomare(s, ss):
    """Un canale che passa anche sotto il lungomare: i lati degli strati che danno sul lungomare hanno come vicino lui, non il terreno normale
    (che lì sotto è la riva). I livelli del lungomare vengono dopo gli strati: livelli()."""
    giri = [t["giro"] for t in giri_lungomare(s)] if "lungomare" in s else []
    for t in ss if giri else ():
        nuovi = []
        for p, q, tipo, la, pari in t["seg"]:
            tagli = {0.0, 1.0}
            if la == 0:
                tagli |= {round(u, 6) for g in giri for c, d in zip(g, g[1:] + g[:1]) for u in [incrocio(p, q, c, d)] if u is not None
                          and min(u, 1 - u) * math.dist(p, q) > 0.08}
            tagli = sorted(tagli)
            punti = [(round(p[0] + (q[0] - p[0]) * u, 2), round(p[1] + (q[1] - p[1]) * u, 2)) for u in tagli]
            for a, b in zip(punti, punti[1:]):
                l, m = math.dist(a, b), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                n = ((b[1] - a[1]) / l * 0.04, (a[0] - b[0]) / l * 0.04)
                if bool(dentro(t["giro"], m[0] + n[0], m[1] + n[1])):
                    n = (-n[0], -n[1])
                pari = pari and l > 0.2                  # il fianco di un ponte che sporge un dito dal muro del lungomare: di là c'è la riva, molto più in basso
                di_la = next((len(ss) + 1 + i for i, g in enumerate(giri) if bool(dentro(g, m[0] + n[0], m[1] + n[1]))), 0) if la == 0 else la
                nuovi.append((a, b, tipo, di_la, pari))
        t["seg"] = nuovi
    return ss


def misure(s, ss, quale, paese, cos0):
    """Le quote a terra misurate, divise per strato: [(x, y, quota)] dal DBT (escluso il fossato) più quelle scritte a mano."""
    punti = [[] for _ in range(len(ss) + 1)]
    for f in json.load(open(os.path.join(QUI, "dbt_cache", paese["id"] + ".json"), encoding="utf-8")):
        for r in f["rings"]:
            for a, b, z in r:
                x, y = (a - paese["lon"]) * M_LON * cos0, (b - paese["lat"]) * M_LAT
                # vicino a questi lati il piede delle case è stato misurato sulla banchina, non sulla strada in cima al muro
                if any(z < zm and float(distanza([(p, q)], x, y)) < d for p, q, d, zm in s.get("scartaSotto", [])):
                    continue
                punti[quale(x, y)].append((x, y, z))
    punti[0] += [tuple(q) for q in s.get("quoteFuori", []) for _ in range(2)]
    for k, t in enumerate(ss):
        if t["genere"] in SCAVI:
            punti[k + 1] = []
        punti[k + 1] += [tuple(q) for q in t.get("quote", []) for _ in range(2)]
    return punti


def strati_piu(s, h, X, Z, paese, cos0, riva, terra):
    """Come strati(), per un paese con più strati: rifà il terreno normale in h e restituisce [(ix0, iz0, quote)] per ogni strato."""
    ss, quale = prepara(s)
    x0, z0, cella = X[0, 0], Z[0, 0], X[0, 1] - X[0, 0]
    punti = misure(s, ss, quale, paese, cos0)

    g = [p for t in ss for p in t["giro"]]
    ORLO = 130.0
    xs, ys = [p[0] for p in g], [p[1] for p in g]
    c0, c1 = int((paese["cx"] + min(xs) - ORLO - x0) // cella), int((paese["cx"] + max(xs) + ORLO - x0) // cella) + 1
    r0, r1 = int((paese["cz"] + min(ys) - ORLO - z0) // cella), int((paese["cz"] + max(ys) + ORLO - z0) // cella) + 1
    px, py = X[r0:r1 + 1, c0:c1 + 1] - paese["cx"], Z[r0:r1 + 1, c0:c1 + 1] - paese["cz"]
    qui = np.zeros(px.shape, bool)
    for t in ss:
        qui |= dentro(t["giro"], px, py)
    lontano = np.where(qui, 0.0, distanza([l for t in ss for l in t["lati"]], px, py))
    bagnato = riva[r0:r1 + 1, c0:c1 + 1] | ~terra[r0:r1 + 1, c0:c1 + 1]

    q = []
    fermo = [False] * (len(ss) + 1)                    # quota decisa a mano: alle porte comanda lei
    for k in range(len(ss) + 1):
        t = ss[k - 1] if k else {}
        if "quota" in t:
            q.append(np.full(px.shape, float(t["quota"])))
            fermo[k] = True
        elif "sinistra" in t:                          # un piano in salita da un capo all'altro
            (ax, ay, qa), (bx, by, qb) = [[(u + v) / 2 for u, v in zip(t["sinistra"][i], t["destra"][i])] for i in (0, 1)]
            u = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)
            q.append(qa + (qb - qa) * np.clip(u, 0, 1))
            fermo[k] = True
        else:
            m = np.array(punti[k])
            q.append(np.array([[media_pesata(m, a, b) for a, b in zip(ra, rb)] for ra, rb in zip(px, py)]))
    prima = h[r0:r1 + 1, c0:c1 + 1].astype(float)
    w = np.clip((lontano - ORLO * 0.6) / (ORLO * 0.4), 0, 1)     # allontanandosi si torna alla quota di prima
    q[0] = np.where(bagnato & ~qui, 0.0, q[0] * (1 - w) + prima * w)

    # alle porte i due strati devono avere la stessa quota: si legano i nodi delle celle toccate dal lato
    capo = {}

    def radice(v):
        while capo.get(v, v) != v:
            v = capo[v]
        return v
    for k, t in enumerate(ss):
        for a, b, _, la, pari in t["seg"]:
            if not pari:
                continue
            for u in np.linspace(0, 1, int(math.dist(a, b)) * 2 + 2):
                cx = int((paese["cx"] + a[0] + (b[0] - a[0]) * u - x0) // cella) - c0
                cz = int((paese["cz"] + a[1] + (b[1] - a[1]) * u - z0) // cella) - r0
                for nodo in ((cz, cx), (cz + 1, cx), (cz, cx + 1), (cz + 1, cx + 1)):
                    capo[radice((k + 1,) + nodo)] = radice((la,) + nodo)
    gruppi = {}
    for v in list(capo):
        gruppi.setdefault(radice(v), set()).update((v, radice(v)))
    for gruppo in gruppi.values():
        fissi = sorted((k, q[k][i, j]) for k, i, j in gruppo if fermo[k])
        if fissi:
            v = fissi[0][1]
            if max(f[1] for f in fissi) - min(f[1] for f in fissi) > 0.3:
                print(f"  ATTENZIONE {paese['id']}: un nodo legato a strati con quote diverse {[(ss[k - 1].get('nome'), round(z, 1)) for k, z in fissi]}")
        elif any(k == 0 and bagnato[i, j] and not qui[i, j] for k, i, j in gruppo):
            v = 0.0
        else:
            v = float(np.mean([q[k][i, j] for k, i, j in gruppo]))
        for k, i, j in gruppo:
            if not fermo[k]:
                q[k][i, j] = v
    h[r0:r1 + 1, c0:c1 + 1] = q[0]

    def quota(k, x, y):                                # la stessa interpolazione di Rilievo.Interpola
        gx, gz = (paese["cx"] + x - x0) / cella - c0, (paese["cz"] + y - z0) / cella - r0
        j, i = int(gx), int(gz)
        u, v, m = gx - j, gz - i, q[k][i:i + 2, j:j + 2]
        return m[0, 0] + ((m[0, 1] - m[0, 0]) * u + (m[1, 1] - m[0, 1]) * v if u >= v else (m[1, 1] - m[1, 0]) * u + (m[1, 0] - m[0, 0]) * v)
    for k, t in enumerate(ss):
        alti = [(quota(la, *m) - quota(k + 1, *m)) * (1 if t["genere"] in SCAVI else -1)
                for a, b, tipo, la, _ in t["seg"] if tipo in (MURO, VARCO) for m in [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]]
        su = dentro(t["giro"], px, py)
        print(f"  {paese['id']}, {t.get('nome', '?'):18s} {len(t['seg']):3d} lati"
              + (f", quota {q[k + 1][su].min():.1f}-{q[k + 1][su].max():.1f} m" if su.any() else "")
              + (f", muri alti {min(alti):.1f}-{max(alti):.1f} m" if alti else ""))
    return [(c0, r0, z) for z in q[1:]], ss


# ---------------------------------------------------------------------------------------------- quote (genera_rilievo.py)

def media_pesata(punti, x, y, quanti=8):
    """Quota nel punto dai punti misurati più vicini (peso 1 / distanza²)."""
    d2 = (punti[:, 0] - x) ** 2 + (punti[:, 1] - y) ** 2
    i = np.argsort(d2)[:quanti]
    w = 1.0 / (d2[i] + 9.0)
    return float((punti[i, 2] * w).sum() / w.sum())


def strati(s, h, X, Z, paese, cos0, riva, terra):
    """Rifà la parte bassa in h (nodi attorno al giro) e restituisce il pianoro: (ix0, iz0, quote[riga, colonna])."""
    g = [tuple(p) for p in s["giro"]]
    seg = lati(s)
    x0, z0, cella = X[0, 0], Z[0, 0], X[0, 1] - X[0, 0]
    misure = []
    for f in json.load(open(os.path.join(QUI, "dbt_cache", paese["id"] + ".json"), encoding="utf-8")):
        for r in f["rings"]:
            misure += [((a - paese["lon"]) * M_LON * cos0, (b - paese["lat"]) * M_LAT, z) for a, b, z in r]
    # le quote delle vie (quote_vie.py): non sul filo dei muri, dove la misura sta a metà fra sopra e sotto
    strade = os.path.join(QUI, "dbt_cache", paese["id"] + "_quote.json")
    if os.path.exists(strade):
        vie = np.array([q[:3] for q in json.load(open(strade, encoding="utf-8"))])
        bordi = [l for l in seg if l[2] != PORTA] + [l for t in s.get("aggiunti", []) for l in lati(t) if l[2] != PORTA]
        sopra = np.any([dentro(t["giro"], vie[:, 0], vie[:, 1]) for t in s.get("aggiunti", [])] + [np.zeros(len(vie), bool)], axis=0)
        misure += [tuple(q) for q in vie[(distanza(bordi, vie[:, 0], vie[:, 1]) > 4.0) & ~sopra]]
    misure = np.array(misure)
    su = dentro(g, misure[:, 0], misure[:, 1])
    alti = misure[su & (misure[:, 2] > 5)]
    amano = [q for q in s.get("quoteFuori", []) if len(q) == 3]
    piani = [q for q in s.get("quoteFuori", []) if len(q) == 4]
    bassi = np.array([tuple(m) for m in misure[~su & (misure[:, 2] < 3.5)]] + [tuple(q) for q in amano for _ in range(2)])

    xs, ys = [p[0] for p in g], [p[1] for p in g]
    ORLO = 130.0
    c0, c1 = int((paese["cx"] + min(xs) - ORLO - x0) // cella), int((paese["cx"] + max(xs) + ORLO - x0) // cella) + 1
    r0, r1 = int((paese["cz"] + min(ys) - ORLO - z0) // cella), int((paese["cz"] + max(ys) + ORLO - z0) // cella) + 1
    px, py = X[r0:r1 + 1, c0:c1 + 1] - paese["cx"], Z[r0:r1 + 1, c0:c1 + 1] - paese["cz"]
    qui = dentro(g, px, py)
    lontano = np.where(qui, 0.0, distanza(seg, px, py))
    porte = [l for l in seg if l[2] == PORTA]

    alto = np.zeros(px.shape)
    basso = h[r0:r1 + 1, c0:c1 + 1].astype(float)
    bagnato = riva[r0:r1 + 1, c0:c1 + 1] | ~terra[r0:r1 + 1, c0:c1 + 1]
    for i in np.ndindex(px.shape):
        alto[i] = media_pesata(alti, px[i], py[i])
        if lontano[i] < ORLO:
            q = media_pesata(bassi, px[i], py[i])
            # allontanandosi si torna alla quota di prima
            k = min(1.0, max(0.0, (lontano[i] - ORLO * 0.6) / (ORLO * 0.4)))
            basso[i] = q * (1 - k) + basso[i] * k
        for a, b, q, r in piani:
            if math.hypot(px[i] - a, py[i] - b) < r:
                basso[i] = q
    basso[bagnato & ~qui] = 0.0
    basso[qui & (basso > 6)] = 6.0

    # alle porte le due quote devono essere la stessa: valgono i nodi delle celle toccate dal lato (se di là c'è una strada
    # rialzata, sarà lei ad adattarsi: aggiunti())
    for a, b, _ in porte:
        l, m = math.dist(a, b), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        n = ((b[1] - a[1]) / l * 0.1, (a[0] - b[0]) / l * 0.1)
        if any(dentro(t["giro"], m[0] + v * n[0], m[1] + v * n[1]) for t in s.get("aggiunti", []) for v in (-1, 1)):
            continue
        d = distanza([(a, b)], px, py)
        n = int(math.dist(a, b)) * 2 + 2
        nodi = set()
        for t in np.linspace(0, 1, n):
            cx = int((paese["cx"] + a[0] + (b[0] - a[0]) * t - x0) // cella) - c0
            cz = int((paese["cz"] + a[1] + (b[1] - a[1]) * t - z0) // cella) - r0
            nodi |= {(cz, cx), (cz + 1, cx), (cz, cx + 1), (cz + 1, cx + 1)}
        mezzo = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        da_sotto = any(math.hypot(mezzo[0] - q[0], mezzo[1] - q[1]) < q[3] for q in piani)
        if da_sotto:                                   # si entra dal livello delle banchine: le vie salgono piano
            q = float(np.mean([basso[i] for i in nodi]))
            alto = np.minimum(alto, q + SALITA * np.maximum(0.0, d - 12.0))
        for i in nodi:
            if da_sotto or bagnato[i]:
                alto[i] = basso[i]
            else:
                basso[i] = alto[i]
    h[r0:r1 + 1, c0:c1 + 1] = basso
    for x, y, q in s.get("rialzi", []):                # terra sull'acqua che non scende a 0
        h[int(round((paese["cz"] + y - z0) / cella)), int(round((paese["cx"] + x - x0) / cella))] = q
    print(f"  {paese['id']}: pianoro {alto[qui].min():.1f}-{alto[qui].max():.1f} m, parte bassa attorno {basso[~qui & (lontano < 60)].max():.1f} m al massimo")
    return c0, r0, alto


def gradoni(s, h, X, Z, paese):
    """Piazza a più livelli in mezzo a un paese (Tuglie): i muri, le scale e i parapetti fra un livello e l'altro li ha il modello
    3D, qui c'è solo il terreno. Ogni strato è in piano ("quota"), in pendenza ("piano": tre punti con la loro quota) o con nodi suoi
    ("nodi": gli altri sono quelli del terreno normale, quindi dove non cambia niente i due livelli combaciano da soli); attorno si
    fissano a mano i nodi della griglia ("nodi" del paese). Lungo i "giunti", dove si passa a piedi o in auto senza un muro, le due quote devono coincidere. Restituisce come strati_piu()."""
    x0, z0, cella = X[0, 0], Z[0, 0], X[0, 1] - X[0, 0]

    def fissa(z, nodi, r0=0, c0=0):
        for x, y, q in nodi:
            c, r = (paese["cx"] + x - x0) / cella, (paese["cz"] + y - z0) / cella
            if math.hypot(c - round(c), r - round(r)) * cella > 1.0:
                raise SystemExit(f"terrapieni.json, {paese['id']}: in ({x}, {y}) non c'è più un nodo della griglia: il paese si è spostato, i nodi vanno riscelti")
            z[int(round(r)) - r0, int(round(c)) - c0] = q
        return z
    fissa(h, s["nodi"])
    ss, quale = prepara(s)
    g = [p for t in ss for p in t["giro"]]
    c0, c1 = [int((paese["cx"] + f(p[0] for p in g) - x0) // cella) + k for f, k in ((min, 0), (max, 1))]
    r0, r1 = [int((paese["cz"] + f(p[1] for p in g) - z0) // cella) + k for f, k in ((min, 0), (max, 1))]
    est, nord = X[r0:r1 + 1, c0:c1 + 1] - paese["cx"], Z[r0:r1 + 1, c0:c1 + 1] - paese["cz"]
    q = [h[r0:r1 + 1, c0:c1 + 1]]
    for t in ss:
        if "nodi" in t:
            q.append(fissa(q[0].copy(), t["nodi"], r0, c0))
            continue
        a, b, c = np.linalg.solve([[x, y, 1.0] for x, y, _ in t["piano"]], [p[2] for p in t["piano"]]) if "piano" in t else (0.0, 0.0, t["quota"])
        q.append(a * est + b * nord + c)

    def quota(k, x, y):                                # la stessa interpolazione di Rilievo.Interpola
        gx, gz = (paese["cx"] + x - x0) / cella - c0, (paese["cz"] + y - z0) / cella - r0
        j, i = int(gx), int(gz)
        u, v, m = gx - j, gz - i, q[k][i:i + 2, j:j + 2]
        return m[0, 0] + ((m[0, 1] - m[0, 0]) * u + (m[1, 1] - m[0, 1]) * v if u >= v else (m[1, 1] - m[1, 0]) * u + (m[1, 0] - m[0, 0]) * v)
    for t in ss:                                       # niente muri generati: per il gioco sono tutti lati senza muro
        t["seg"] = [(a, b, PORTA, la, False) for a, b, _, la, _ in t["seg"]]
        print(f"  {paese['id']}, {t['nome']}: {len(t['seg'])} lati, quota " + ("sui suoi nodi" if "nodi" in t else f"{t['quota']} m" if "quota" in t else "da {} a {} m".format(*sorted((p[2] for p in t["piano"]))[::2])))
    for a, b in s["giunti"]:
        n = (-(b[1] - a[1]) / math.dist(a, b) * 0.1, (b[0] - a[0]) / math.dist(a, b) * 0.1)
        peggio = 0.0
        for u in np.linspace(0.02, 0.98, 25):
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            su, giu = quale(x + n[0], y + n[1]), quale(x - n[0], y - n[1])
            peggio = max(peggio, abs(quota(su, x, y) - quota(giu, x, y)))
        print(f"  {paese['id']}, giunto da {tuple(a)} a {tuple(b)}: scalino massimo {peggio * 100:.0f} cm" + (" ATTENZIONE" if peggio > 0.15 else ""))
    return [(c0, r0, z) for z in q[1:]], ss


# ---------------------------------------------------------------------------------------------- lungomare (Santa Maria al Bagno)

ATTORNO = 70.0         # porto a più livelli: fin dove, attorno ai muri, si rifanno le quote
SFUMA = 60.0           # agli estremi del muro i due livelli si avvicinano in questi metri


def giri_lungomare(s):
    """I livelli di un lungomare: [{nome, giro, seg: [(a, b, tipo, 0)], filo}]. Il giro è il filo del muro più la linea che passa
    dietro, nel paese; le scalette aprono il muro per la loro larghezza."""
    varchi = {tuple(map(tuple, v)) for v in s.get("varchi", [])}
    varchi |= {(b, a) for a, b in varchi}
    fuori = []
    scale = [tuple(q) for q in s.get("scale", [])]
    passi = {tuple(map(tuple, v)) for v in s.get("passi", [])}         # qui niente muro: una via passa da un livello all'altro in pendenza
    for t in s["lungomare"]:
        filo = [tuple(p[:2]) for p in t["filo"]]
        seg = []
        for a, b in zip(filo, filo[1:]):
            if (a, b) in passi:
                seg.append((a, b, PORTA, 0))
                continue
            lungo = math.dist(a, b)
            qui = sorted((((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / lungo, l) for x, y, l in scale
                         if float(distanza([(a, b)], x, y)) < 0.6 and min(math.dist((x, y), a), math.dist((x, y), b)) > 0.5)
            punti = [(0.0, a)]
            for u, l in qui:
                for w in (u - l / 2, u + l / 2):
                    w = min(max(w, 0.0), lungo)
                    punti.append((w, (round(a[0] + (b[0] - a[0]) * w / lungo, 2), round(a[1] + (b[1] - a[1]) * w / lungo, 2))))
            punti.append((lungo, b))
            for k, ((u, p), (v, q)) in enumerate(zip(punti, punti[1:])):
                if v - u > 0.05:
                    seg.append((p, q, SCALA if k % 2 else VARCO if (a, b) in varchi else MURO, 0))
        dietro = [tuple(map(float, p)) for p in t["dietro"]]
        seg += [(a, b, PORTA, 0) for a, b in zip([filo[-1]] + dietro, dietro + [filo[0]])]
        fuori.append({"nome": t["nome"], "filo": filo, "cima": [p[2] for p in t["filo"]] if len(t["filo"][0]) > 2 else None, "seg": seg, "giro": [l[0] for l in seg]})
    aperte = sum(l[2] == SCALA for t in fuori for l in t["seg"])
    if aperte != len(scale):
        raise SystemExit(f"terrapieni.json: {len(scale)} scale, ma solo {aperte} cadono in mezzo a un lato del muro")
    return fuori


def lungomare(s, h, alto, X, Z, paese, riva):
    """La marina a due livelli: sopra il muro il terreno misurato ("alto": prima che la costa scendesse a zero), sotto la riva, che
    sale dall'acqua al piede del muro. Rifà h lungo la costa del paese, anche dove il muro non c'è e fino alla via si sale piano, e
    restituisce come strati_piu(). La riva passa vicino alle quote misurate di scogli, spiagge e moli; spiagge e banchine partono da 0."""
    import zona
    x0, z0, cella = X[0, 0], Z[0, 0], X[0, 1] - X[0, 0]
    cx, cz = paese["cx"], paese["cz"]
    livelli = giri_lungomare(s)
    mezzo = zona.mezzo(paese)
    c0, c1, r0, r1 = int((cx - mezzo - x0) // cella), int((cx + mezzo - x0) // cella) + 1, int((cz - mezzo - z0) // cella), int((cz + mezzo - z0) // cella) + 1
    qui = (slice(r0, r1 + 1), slice(c0, c1 + 1))
    px, py, basso, alto = X[qui] - cx, Z[qui] - cz, h[qui].astype(float), alto[qui].astype(float)
    righe, colonne = px.shape

    def peso(x, y):                                    # i tre nodi della faccia e quanto contano: come Rilievo.Interpola
        gx, gz = (cx + x - x0) / cella - c0, (cz + y - z0) / cella - r0
        j, i = int(gx), int(gz)
        u, v = gx - j, gz - i
        return [((i, j), 1 - max(u, v)), ((i, j + 1) if u >= v else (i + 1, j), abs(u - v)), ((i + 1, j + 1), min(u, v))]
    su = lambda q, x, y: sum(w * q[n] for n, w in peso(x, y))
    in_paese = lambda x, y: zona.fuori(paese, x, y) < -5

    costa = []                                         # (x, y, roccia?) ogni due metri
    for c in paese["osm"]["costa"]:
        q = coppie(c["points"])
        for a, b in zip(q, q[1:]):
            n = max(1, int(math.dist(a, b) / 2))
            costa += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, c["kind"]) for k in range(n)]
    cp = np.array([c[:2] for c in costa])
    muri = [l for t in livelli for l in t["seg"] if l[2] != PORTA]

    cartella = os.path.join(QUI, "dbt_cache", paese["id"])
    scogli = np.array(json.load(open(cartella + "_riva.json", encoding="utf-8")), float)
    vincoli = []                                       # (x, y, quota, peso) per la parte bassa
    for t in livelli:
        filo = t["filo"]
        lungo = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(filo, filo[1:])])])
        for i, (a, b) in enumerate(zip(filo, filo[1:])):
            l = math.dist(a, b)
            n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)     # verso il mare: la terra è a sinistra
            for k in range(max(1, int(l / 2))):
                m = (k + 0.5) / max(1, int(l / 2))
                x, y, s_ = a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m, lungo[i] + l * m
                d = np.hypot(cp[:, 0] - x, cp[:, 1] - y)
                tipo = costa[int(d.argmin())][2]
                cima = su(alto, x, y)
                piede = min(cima - 0.9, 0.5 + {"scoglio": 0.2, "spiaggia": 0.08}.get(tipo, 0.06) * float(d.min()))
                vicini = np.hypot(scogli[:, 0] - x, scogli[:, 1] - y)      # e non più in alto degli scogli o del molo misurati lì sotto
                sotto = (vicini < 22) & (scogli[:, 2] < cima - 1.2)
                if sotto.any():
                    piede = min(piede, float((scogli[sotto, 2] + 0.12 * vicini[sotto])[np.argsort(vicini[sotto])[:3]].mean()))
                giu = min(1.0, min(s_, lungo[-1] - s_) / SFUMA)
                vincoli.append((x + n[0], y + n[1], cima + (piede - cima) * giu, 1.5))
    for nome, w in (("_riva.json", 1.0), ("_quote.json", 0.5)):
        m = np.array(json.load(open(cartella + nome, encoding="utf-8")), float)
        m = m[zona.fuori(paese, m[:, 0], m[:, 1]) < -5]
        for t in livelli:
            m = m[~dentro(t["giro"], m[:, 0], m[:, 1])]
        m = m[distanza(muri, m[:, 0], m[:, 1]) > (4 if w == 1 else 1)]      # le quote prese in cima al muro non sono della riva
        vincoli += [(x, y, max(q, 0.0), w) for x, y, q in m if w == 1 or np.hypot(cp[:, 0] - x, cp[:, 1] - y).min() < 110]

    # i nodi da cercare: quelli delle celle toccate dalla riva o dal muro. Gli altri tengono la quota misurata, o il mare
    fermo = np.full(px.shape, np.nan)
    mare = np.array([[float(np.hypot(cp[:, 0] - a, cp[:, 1] - b).min()) for a, b in zip(ra, rb)] for ra, rb in zip(px, py)])
    dentro_ = np.zeros(px.shape, bool)
    for t in livelli:
        dentro_ |= dentro(t["giro"], px, py)
    al_muro = np.zeros(px.shape, bool)
    for a, b, *_ in muri:
        for k in np.linspace(0, 1, int(math.dist(a, b)) + 2):
            for n, w in peso(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k):
                al_muro[n] = True
    acqua = riva[qui] | (basso <= 0)
    cerca = al_muro | (~dentro_ & (mare < 60) & (acqua | (alto - basso > 0.02) | (mare < 40)))
    asciutto = ~cerca & (dentro_ | (~acqua & (mare < 110)))      # qui la costa non c'entra: il terreno misurato
    fuori_ = zona.fuori(paese, px, py)
    cerca &= fuori_ < -5
    fermo[~cerca] = basso[~cerca]
    k = np.clip(-fuori_ / 20, 0, 1)
    fermo[asciutto] = (basso * (1 - k) + alto * k)[asciutto]
    for x, y, tipo in costa:                           # spiagge e banchine del gioco partono dal pelo dell'acqua
        if tipo != "scoglio" and in_paese(x, y):
            for n, w in peso(x, y):
                fermo[n] = 0.0
    nodi = {tuple(n): i for i, n in enumerate(np.argwhere(np.isnan(fermo)))}

    A, B = [], []

    def riga(pesi, q, w):
        v, resto = np.zeros(len(nodi)), q
        for n, p in pesi:
            if n in nodi:
                v[nodi[n]] += p
            else:
                resto -= p * fermo[n]
        if v.any():
            A.append(v * w)
            B.append(resto * w)
    for x, y, q, w in vincoli:
        riga(peso(x, y), q, w)
    for i, j in nodi:
        for di, dj in ((0, 1), (1, 0)):
            if 0 < i < righe - 1 and 0 < j < colonne - 1:
                riga([((i - di, j - dj), 1.0), ((i, j), -2.0), ((i + di, j + dj), 1.0)], 0.0, 0.25)
        if not al_muro[i, j] and not acqua[i, j]:
            riga([((i, j), 1.0)], alto[i, j], 0.3)
    for t in livelli:                                  # agli estremi, dove i due livelli si toccano, sotto come sopra
        for a, b, tipo, _ in t["seg"]:
            legati = {n for k in np.linspace(0, 1, int(math.dist(a, b) / 3) + 2) for n, _ in peso(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)}
            for n in legati & nodi.keys() if tipo == PORTA else ():
                riga([(n, 1.0)], alto[n], 2.0)
    A, B = np.array(A), np.array(B)
    tetto = np.array([max(alto[n], 0.5) for n in nodi])
    q, liberi = np.zeros(len(nodi)), np.ones(len(nodi), bool)
    for _ in range(30):                                # mai sotto zero né sopra il terreno misurato: chi esce si ferma lì e si rifà il conto
        q[liberi] = np.linalg.lstsq(A[:, liberi], B - A[:, ~liberi] @ q[~liberi], rcond=None)[0]
        oltre = liberi & ((q < -1e-6) | (q > tetto + 1e-6))
        if not oltre.any():
            break
        q = np.clip(q, 0.0, tetto)
        liberi &= ~oltre
    for n, i in nodi.items():
        fermo[n] = float(np.clip(q[i], 0.0, tetto[i]))
    h[qui] = fermo
    scarti = np.array([su(fermo, x, y) - z for x, y, z, w in vincoli if w == 1.0])
    print(f"  {paese['id']}, riva: {len(nodi)} nodi cercati su {len(vincoli)} quote; dagli scogli misurati 50% entro"
          f" {np.percentile(np.abs(scarti), 50):.2f} m, 90% entro {np.percentile(np.abs(scarti), 90):.2f} m")

    esito = []
    for t in livelli:
        z = alto.copy()
        scalino = 0.0
        for a, b, tipo, _ in t["seg"]:                 # dove si passa da un livello all'altro senza muro la quota è una sola
            for k in np.linspace(0, 1, int(math.dist(a, b)) * 2 + 2) if tipo == PORTA else ():
                for n, w in peso(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k):
                    if z[n] != fermo[n]:
                        if abs(z[n] - fermo[n]) > scalino:
                            scalino, dove = abs(z[n] - fermo[n]), (a, b)
                        z[n] = fermo[n]
        gx, gy = [p[0] for p in t["giro"]], [p[1] for p in t["giro"]]
        a0, a1 = int((cx + min(gx) - x0) // cella) - c0, int((cx + max(gx) - x0) // cella) + 1 - c0
        b0, b1 = int((cz + min(gy) - z0) // cella) - r0, int((cz + max(gy) - z0) // cella) + 1 - r0
        muro = [su(z, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2) - su(fermo, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b, tipo, _ in t["seg"] if tipo != PORTA]
        print(f"  {paese['id']}, lungomare {t['nome']}: {len(t['filo'])} vertici, muro alto {min(muro):.1f}-{max(muro):.1f} m (metà sopra {np.median(muro):.1f})"
              + (f"; agli estremi abbassato fino a {scalino:.1f} m, in {dove}" if scalino > 0.05 else ""))
        esito.append((c0 + a0, r0 + b0, z[b0:b1 + 1, a0:a1 + 1]))
        t["genere"] = "lungomare"
        for r in s.get("rampe", []):                   # la rampa parte dal lungomare e arriva a terra
            if float(distanza(t["seg"], *r["punti"][0][:2])) < 0.5:
                (x, y, q), (x1, y1, q1) = r["punti"][0], r["punti"][-1]
                sopra_, sotto_ = su(z, x, y), su(fermo, x1, y1)
                print(f"    rampa {r['nome']}: parte a {q} m (lungomare {sopra_:.2f}), arriva a {q1} m (terreno {sotto_:.2f})"
                      + (" ATTENZIONE" if abs(q - sopra_) > 0.12 or abs(q1 - sotto_) > 0.12 else ""))
    return esito, livelli


def livelli(s, h, alto, X, Z, paese, terra, monumento=(), mura=()):
    """Il porto a più livelli (Castro Marina): spiaggia, strada, piazza e borgo uno sopra l'altro, ognuno con le sue quote misurate. I
    livelli in "lungomare" vanno dal più alto al più basso; in fondo c'è il terreno normale (h, che si rifà solo attorno ai muri).
    I nodi vicini ai muri si cercano tutti insieme: devono passare per le quote delle vie e dei piedi delle case (_quote.json), per la riva
    (_riva.json) e per la cima dei muri, e dove si passa da un livello all'altro senza muro la quota è una sola.
    "misureFino" = fin dove si usano le misure, in metri dal bordo del paese: -5 se manca, sopra lo zero anche fuori (San Foca, la litoranea).
    monumento = gli strati di una piazza a gradoni già fatta (Leuca, la cascata): stanno sopra a tutto e i nodi lì attorno sono fermi.
    mura = gli strati di una città murata (Otranto, da prepara()): vengono prima dei livelli del lungomare; castello, torri e ponti hanno
    la quota scritta a mano, pianoro e fossato si cercano anche lontano dai muri."""
    import zona
    x0, z0, cella = X[0, 0], Z[0, 0], X[0, 1] - X[0, 0]
    cx, cz = paese["cx"], paese["cz"]
    for t in mura:
        t["filo"], t["cima"] = [], []
    ss = list(mura) + (giri_lungomare(s) if "lungomare" in s else [])
    tutti_ = [p for t in ss for p in t["giro"]]
    c0, r0 = int((cx + min(p[0] for p in tutti_) - ATTORNO - x0) // cella), int((cz + min(p[1] for p in tutti_) - ATTORNO - z0) // cella)
    c1, r1 = int((cx + max(p[0] for p in tutti_) + ATTORNO - x0) // cella) + 1, int((cz + max(p[1] for p in tutti_) + ATTORNO - z0) // cella) + 1
    qui = (slice(r0, r1 + 1), slice(c0, c1 + 1))
    basso, alto = h[qui].astype(float), alto[qui].astype(float)
    righe, colonne = basso.shape
    if monumento:                                      # lontano dal mare il terreno finito: con gli spiazzi dei luoghi
        mare = np.array([p for w in paese["osm"]["costa"] for a, b in zip(coppie(w["points"]), coppie(w["points"])[1:])
                         for p in np.linspace(a, b, max(2, int(math.dist(a, b) / 5)))])
        lontani = np.hypot((X[qui] - cx)[..., None] - mare[:, 0], (Z[qui] - cz)[..., None] - mare[:, 1]).min(axis=2) > 100
        alto = np.where(lontani, basso, alto)
    fondo = len(ss)                                    # il livello del terreno normale

    def peso(x, y):                                    # i tre nodi della faccia e quanto contano: come Rilievo.Interpola
        gx, gz = (cx + x - x0) / cella - c0, (cz + y - z0) / cella - r0
        j, i = int(gx), int(gz)
        u, v = gx - j, gz - i
        return [((i, j), 1 - max(u, v)), ((i, j + 1) if u >= v else (i + 1, j), abs(u - v)), ((i + 1, j + 1), min(u, v))]

    def livello(x, y, salta=-1):
        k = np.full(np.shape(x), fondo)
        for i in range(fondo - 1, -1, -1):
            if i != salta:
                k = np.where(dentro(ss[i]["giro"], x, y), i, k)
        return k if k.shape else int(k)
    nel_monumento = lambda x, y: any(bool(dentro(t["giro"], x, y)) for t in monumento)
    # i nodi del terreno attorno al monumento, che il modello dà per buoni: nel livello su cui sta il monumento non si toccano
    fermi = {(round((cz + y - z0) / cella) - r0, round((cx + x - x0) / cella) - c0): q for x, y, q in (s["nodi"] if monumento else ())}
    fermi = {n: q for n, q in fermi.items() if 0 <= n[0] < righe and 0 <= n[1] < colonne}
    muri = [l for t in ss for l in t["seg"] if l[2] != PORTA]
    alle_mura = [l for t in mura for l in t["seg"] if l[2] != PORTA]
    di_la = lambda k, l, x, y: (l[3] - 1 if l[3] else fondo) if k < len(mura) else livello(x, y, k)      # chi c'è dall'altra parte del lato
    legato = lambda l: l[2] == PORTA and (len(l) < 5 or l[4])      # (non i lati coperti da uno strato di sopra)
    assi = [(a, b, r["largo"]) for r in s.get("rampe", []) for a, b in zip(r["punti"], r["punti"][1:])]
    # le quote prese su scale e camminamenti non sono del terreno (quelle molto più in basso sì: è la banchina ai piedi del muro)
    sulla_rampa = lambda x, y, z: any(float(distanza([(a[:2], b[:2])], x, y)) < l / 2 + 0.8 and z > min(a[2], b[2]) - 6.5 for a, b, l in assi)

    def ai_piedi(k, x, y, z):                          # presa accanto a un muro più alto, ma quasi alla quota della sua cima: è di sopra
        for t in ss[:k]:
            for (a, b), (p, q) in zip(zip(t["filo"], t["filo"][1:]), zip(t["cima"], t["cima"][1:])):
                if float(distanza([(a, b)], x, y)) < 3 and z > (p + q) / 2 - 3:
                    return False
        return True

    def accanto(x, y, quanto):                         # vicino a un muro, o in un tondo di "rifai" ([x, y, raggio]: riva alta che la griglia schiaccia)
        si = distanza(muri, x, y) < quanto
        for a, b, r in s.get("rifai", []):
            si = si | (np.hypot(x - a, y - b) < r + quanto - ATTORNO)
        for t in mura:
            si = si | dentro(t["giro"], x, y)
        return si

    def cima_di_muretto(x, y, z):                      # presa sul filo del muro, più in alto della via: è il parapetto
        return any(float(distanza([(a, b)], x, y)) < 1.2 and z > max(p, q) + 0.5
                   for t in ss for (a, b), (p, q) in zip(zip(t["filo"], t["filo"][1:]), zip(t["cima"], t["cima"][1:])))

    vincoli = []                                       # (livello, x, y, quota, peso)
    cartella = os.path.join(QUI, "dbt_cache", paese["id"])
    for nome in ("_quote.json", "_riva.json"):
        if not os.path.exists(cartella + nome):        # un paese dell'interno non ha riva
            continue
        m = quote_vie(paese["id"]) if nome == "_quote.json" else np.array(json.load(open(cartella + nome, encoding="utf-8")), float)
        usate = accanto(m[:, 0], m[:, 1], ATTORNO)
        if alle_mura and "attorno" in s:               # misure prese anche più in là: senza, i nodi in fondo ai pendii ripidi andavano a caso
            usate = usate | (distanza(alle_mura, m[:, 0], m[:, 1]) < s["attorno"])
        m = m[usate & (zona.fuori(paese, m[:, 0], m[:, 1]) < s.get("misureFino", -5))]
        for a, b, d, zm in s.get("scartaSotto", []):   # vicino a questi lati il piede delle case è stato misurato sulla banchina
            m = m[(m[:, 2] >= zm) | (distanza([(a, b)], m[:, 0], m[:, 1]) >= d) | (livello(m[:, 0], m[:, 1]) == fondo)]
        for a, b, d, zm, *fuori in s.get("scartaSopra", []):      # e qui sulla cima del muro o su una torre (con un 1 in fondo: solo fuori le mura)
            m = m[(m[:, 2] <= zm) | (distanza([(a, b)], m[:, 0], m[:, 1]) >= d) | bool(fuori) & (livello(m[:, 0], m[:, 1]) != fondo)]
        if alle_mura:                                  # sul filo delle mura la misura sta a metà fra sopra e sotto
            m = m[distanza(alle_mura, m[:, 0], m[:, 1]) > 1.5]
        for k, (x, y, q) in zip(livello(m[:, 0], m[:, 1]).tolist(), m):
            if nel_monumento(x, y) or s.get("parapetti") and cima_di_muretto(x, y, q):
                continue
            if not sulla_rampa(x, y, q) and ai_piedi(k, x, y, q) and (nome == "_quote.json" or k == fondo):
                vincoli.append((k, x, y, max(q, 0.0), 1.0))
    m = quote_curve(paese["id"])                       # le curve di livello solo sul terreno normale e non addosso ai muri, dove passano sopra o sotto a caso
    if len(m):
        # (e in fondo alle cave, che le vie non le hanno; lì le curve strette contro la parete sono la parete)
        su, da = livello(m[:, 0], m[:, 1]), distanza(muri, m[:, 0], m[:, 1])
        cave = np.isin(su, [k for k, t in enumerate(mura) if t["genere"] == "cava"])
        tenute = accanto(m[:, 0], m[:, 1], ATTORNO) & (zona.fuori(paese, m[:, 0], m[:, 1]) < s.get("misureFino", -5)) & ((su == fondo) & (da > 4) | cave & (da > 9))
        vincoli += [(k, *p, 0.7) for k, p in zip(su[tenute].tolist(), m[tenute]) if not nel_monumento(*p[:2])]
    misurate = len(vincoli)
    vincoli += [(livello(p[0], p[1]), *p[:3], (p + [1.0])[3]) for p in s.get("quote", [])]      # a mano, dove non ce n'è di misurate (il quarto numero è quanto conta)
    if mura:                                           # città murata: le quote a mano fuori dalle mura valgono solo dove non ce n'è di misurate lì vicino
        prese = np.array([v[:3] for v in vincoli[:misurate]])
        for p in s.get("quoteFuori", []):
            if np.hypot(*(prese[prese[:, 0] == fondo][:, 1:3] - p[:2]).T).min(initial=99) > 9:
                vincoli.append((fondo, *p, 1.0))
        vincoli += [(k, *p, 1.5) for k, t in enumerate(mura) for p in t.get("quote", [])]
    for k, t in enumerate(ss):
        for (a, b), (p, q) in zip(zip(t["filo"], t["filo"][1:]), zip(t["cima"], t["cima"][1:])):
            n = max(1, int(math.dist(a, b) / 2))
            for u in ((i + 0.5) / n for i in range(n)):
                vincoli.append((k, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, p + (q - p) * u, min(1.0, 2 / n + 0.5)))

    # quali nodi si cercano: quelli delle celle dove il livello si vede, vicino a un muro
    conta = np.zeros((fondo + 1, righe, colonne), bool)
    passo = np.arange(0.5, cella, 3.0)
    for i in range(righe - 1):
        for j in range(colonne - 1):
            px, py = np.meshgrid(x0 + (c0 + j) * cella - cx + passo, z0 + (r0 + i) * cella - cz + passo)
            vicino = accanto(px, py, ATTORNO * 0.8)
            if vicino.any():
                for x, y, k in zip(px[vicino], py[vicino], livello(px[vicino], py[vicino])):
                    for n, _ in peso(x, y):
                        conta[k][n] = True
    for k, t in enumerate(ss):                         # il filo del muro: i nodi della cima, e sotto quelli del piede
        for a, b, tipo, _altro, *_ in t["seg"]:
            for u in np.linspace(0, 1, int(math.dist(a, b)) + 2) if tipo != PORTA else ():
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                for n, _ in peso(x, y):
                    conta[k][n] = conta[di_la(k, (a, b, tipo, _altro), x, y)][n] = True
    # la riva resta a zero; i nodi un po' dentro terra no: sono il piazzale del porto
    costa = np.array([p for w in paese["osm"].get("costa", []) for a, b in zip(coppie(w["points"]), coppie(w["points"])[1:])
                      for p in np.linspace(a, b, max(2, int(math.dist(a, b) / 3)))]).reshape(-1, 2)
    for i, j in np.argwhere(conta[fondo] & (basso <= 0.01)):
        p = (x0 + (c0 + j) * cella - cx, z0 + (r0 + i) * cella - cz)
        conta[fondo][i, j] = terra[qui][i, j] and np.hypot(*(costa - p).T).min(initial=99) > 14

    alti = [k for k, t in enumerate(ss) if any(bool(dentro(t["giro"], *p)) for m in monumento for p in m["giro"])]     # i livelli su cui sta il monumento
    bloccati = {(k, *n): q for k in alti for n, q in fermi.items()}
    campo = [alto.copy() for _ in ss] + [basso.copy()]
    for k, t in enumerate(mura):
        est, nord = X[qui] - cx, Z[qui] - cz
        if "quota" in t:
            campo[k][:] = t["quota"]
        elif "sinistra" in t:                          # un ponte: un piano in salita da un capo all'altro
            (ax, ay, qa), (bx, by, qb) = [[(u + v) / 2 for u, v in zip(t["sinistra"][i], t["destra"][i])] for i in (0, 1)]
            campo[k] = qa + (qb - qa) * np.clip(((est - ax) * (bx - ax) + (nord - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        else:                                          # si parte dalla media delle quote più vicine
            sue = np.array([v[1:4] for v in vincoli if v[0] == k])
            campo[k] = np.array([[media_pesata(sue, a, b) for a, b in zip(ra, rb)] for ra, rb in zip(est, nord)])
            continue
        bloccati.update({(k, i, j): float(campo[k][i, j]) for i in range(righe) for j in range(colonne)})
    padre = {}                                         # nodi legati: la stessa quota in due livelli

    def capo(a):
        while a in padre:
            a = padre[a]
        return a
    for k, t in enumerate(ss):
        for l in t["seg"]:
            a, b = l[:2]
            for u in np.linspace(0, 1, int(math.dist(a, b)) + 2) if legato(l) else ():
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                if k >= len(mura) and any(dentro(q["giro"], x, y) for q in ss[:k]):
                    continue                           # sotto un livello più alto: non si vede
                sotto = di_la(k, l, x, y)
                for n, w in peso(x, y):
                    p, q = capo((k, *n)), capo((sotto, *n))
                    if w > 0.001 and p != q:
                        if p[0] == fondo:
                            p, q = q, p
                        padre[p] = q
    for (k, i, j), q in bloccati.items():
        campo[k][i, j] = q
    gruppi = {}
    for k in range(fondo + 1):
        for i in range(righe):
            for j in range(colonne):
                gruppi.setdefault(capo((k, i, j)), []).append((k, i, j))
    incognite = {}
    for g, membri in gruppi.items():
        fermo = next((m for m in membri if m in bloccati), next((m for m in membri if m[0] == fondo and not conta[m]), None))
        if fermo is None and any(conta[m] for m in membri):
            incognite[g] = membri
        elif len(membri) > 1:                          # legato a un nodo che non si cerca: prende la sua quota
            for m in membri:
                campo[m[0]][m[1:]] = campo[(fermo or membri[-1])[0]][(fermo or membri[-1])[1:]]
    nodo = {m: i for i, membri in enumerate(incognite.values()) for m in membri}

    A, B = [], []

    def riga(pesi, q, w):
        v, resto = np.zeros(len(incognite)), q
        for (k, n), p in pesi:
            if (k, *n) in nodo:
                v[nodo[(k, *n)]] += p
            else:
                resto -= p * campo[k][n]
        if v.any():
            A.append(v * w)
            B.append(resto * w)
    for k, x, y, q, w in vincoli:
        riga([((k, n), p) for n, p in peso(x, y)], q, w)
    for k, i, j in nodo:
        for di, dj in ((0, 1), (1, 0)):
            if 0 < i < righe - 1 and 0 < j < colonne - 1:
                riga([((k, (i - di, j - dj)), 1.0), ((k, (i, j)), -2.0), ((k, (i + di, j + dj)), 1.0)], 0.0, 0.12)
        riga([((k, (i, j)), 1.0)], campo[k][i, j], 0.06)
    A, B = np.array(A), np.array(B)
    w = np.ones(len(B))
    for _ in range(4):                                 # le quote che non tornano con le vicine (la cima di un muretto, un cortile) contano meno
        q = np.maximum(np.linalg.lstsq(A * w[:, None], B * w, rcond=None)[0], 0.0)
        w = 1 / np.sqrt(1 + (A @ q - B) ** 2)
    for (k, i, j), n in nodo.items():
        campo[k][i, j] = q[n]
    h[qui] = campo[fondo]
    su = lambda k, x, y: sum(w * campo[k][n] for n, w in peso(x, y))
    scarti = np.array([su(k, x, y) - z for k, x, y, z, _ in vincoli[:misurate]])
    di = np.array([v[0] for v in vincoli[:misurate]])
    print(f"  {paese['id']}, {len(ss) + 1} livelli: {len(incognite)} nodi cercati su {misurate} quote e {len(vincoli) - misurate} punti dei muri")
    esito = []
    for k in range(fondo + 1):
        e = np.abs(scarti[di == k])
        print(f"    {ss[k]['nome'] if k < fondo else 'terreno normale'}: {len(e)} quote" +
              (f", 50% entro {np.percentile(e, 50):.2f} m, 90% entro {np.percentile(e, 90):.2f} m, massimo {e.max():.1f}" if len(e) else ""))
        if k == fondo:
            break
        t = ss[k]
        muro = [(su(k, *m) - su(di_la(k, l, *m), *m)) * (-1 if t.get("genere") in SCAVI else 1)
                for l in t["seg"] if l[2] != PORTA for m in [((l[0][0] + l[1][0]) / 2, (l[0][1] + l[1][1]) / 2)]] or [0.0]
        print(f"      muro alto {min(muro):.1f}-{max(muro):.1f} m (metà sopra {np.median(muro):.1f})")
        salto = max(((abs(su(k, x, y) - su(di_la(k, l, x, y), x, y)), (round(x), round(y))) for l in t["seg"] if legato(l) for a, b in [l[:2]]
                     for u in np.linspace(0, 1, int(math.dist(a, b)) + 2) for x, y in [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)]
                     if k < len(mura) or not any(dentro(o["giro"], x, y) for o in ss[:k])), default=(0, None))
        if salto[0] > 0.1:
            print(f"      scalino dove i livelli si toccano: {salto[0]:.2f} m in {salto[1]} ATTENZIONE")
        gx, gy = [p[0] for p in t["giro"]], [p[1] for p in t["giro"]]
        a0, a1 = int((cx + min(gx) - x0) // cella) - c0, int((cx + max(gx) - x0) // cella) + 1 - c0
        b0, b1 = int((cz + min(gy) - z0) // cella) - r0, int((cz + max(gy) - z0) // cella) + 1 - r0
        esito.append((c0 + a0, r0 + b0, campo[k][b0:b1 + 1, a0:a1 + 1]))
        t.setdefault("genere", "lungomare")
    for r in s.get("rampe", []):
        for x, y, z in (r["punti"][0], r["punti"][-1]):
            qui_ = [su(k, x, y) for k in range(fondo + 1) if k == fondo or dentro(ss[k]["giro"], x, y) or float(distanza([l for l in ss[k]["seg"] if l[2] != PORTA], x, y)) < 0.5]
            print(f"    {r['nome']}: ({x}, {y}) a {z} m, terreno {' / '.join(f'{v:.2f}' for v in qui_)}")
    return esito, ss


def aggiunti(s, h, X, Z, paese, pianoro):
    """Le strade rialzate attorno a un paese a un pianoro solo: [(strato, (ix, iz, quote))]. Le quote dell'asse sono date: qui si
    cercano quelle dei nodi (ogni 25 m) che ci passano più vicino, e che alle porte combaciano col terreno di là."""
    x0, z0, cella = X[0, 0], Z[0, 0], X[0, 1] - X[0, 0]

    def peso(x, y):                                    # i tre nodi della faccia e quanto contano: come Rilievo.Interpola
        gx, gz = (paese["cx"] + x - x0) / cella, (paese["cz"] + y - z0) / cella
        j, i = int(gx), int(gz)
        u, v = gx - j, gz - i
        return [((i, j), 1 - max(u, v)), ((i, j + 1) if u >= v else (i + 1, j), abs(u - v)), ((i + 1, j + 1), min(u, v))]

    fatti = []

    def di_la(x, y):
        if dentro(s["giro"], x, y):
            c0, r0, q = pianoro
            return sum(w * q[i - r0, j - c0] for (i, j), w in peso(x, y))
        for t, (c0, r0, q) in fatti:
            if dentro(t["giro"], x, y):
                return sum(w * q[i - r0, j - c0] for (i, j), w in peso(x, y))
        if any(dentro(t["giro"], x, y) for t in s["aggiunti"][len(fatti) + 1:]):
            return None                                # uno strato che viene dopo: si adatterà lui
        return sum(w * h[n] for n, w in peso(x, y))

    for t in s.get("aggiunti", []):
        righe = []                                     # (nodi e pesi, quota, importanza)
        for (ax, ay, qa), (bx, by, qb) in zip(t["asse"], t["asse"][1:]):
            l = math.hypot(bx - ax, by - ay)
            n = max(1, int(l / 2))
            for k in range(n + 1):
                u = k / n
                for o in (-0.5, 0.0, 0.5):
                    o *= t["largo"]
                    righe.append((peso(ax + (bx - ax) * u - (by - ay) / l * o, ay + (by - ay) * u + (bx - ax) / l * o), qa + (qb - qa) * u, 1.0))
        for x, y, q in t.get("quote", []):
            righe.append((peso(x, y), q, 2.0))
        if t.get("misurato"):                          # le quote vere delle vie che ci stanno sopra
            filo = [l for l in lati(t) if l[2] != PORTA]
            for x, y, q, *_ in json.load(open(os.path.join(QUI, "dbt_cache", paese["id"] + "_quote.json"), encoding="utf-8")):
                if dentro(t["giro"], x, y) and float(distanza(filo, x, y)) > 2.0:
                    righe.append((peso(x, y), q, 1.0))
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(t["giro"], t["giro"][1:] + t["giro"][:1]))
        porte = []
        for a, b, tipo in lati(t):
            l = math.dist(a, b)
            n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l) if area > 0 else ((a[1] - b[1]) / l, (b[0] - a[0]) / l)
            for u in np.linspace(0.02, 0.98, int(l) + 2) if tipo == PORTA else ():
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                q = di_la(x + n[0] * 0.05, y + n[1] * 0.05)
                if q is not None:
                    porte.append((x, y, q))
                    righe.append((peso(x, y), q, 40.0))
        nodi = sorted({n for r in righe for n, _ in r[0]})
        r0, c0, r1, c1 = min(n[0] for n in nodi) - 1, min(n[1] for n in nodi) - 1, max(n[0] for n in nodi) + 1, max(n[1] for n in nodi) + 1
        alto, largo = r1 - r0 + 1, c1 - c0 + 1
        A, B = [], []
        for r, q, w in righe:
            v = np.zeros(alto * largo)
            for (i, j), p in r:
                v[(i - r0) * largo + j - c0] += p * w
            A.append(v)
            B.append(q * w)
        for i in range(alto):                          # dove non passa nessuno, liscio
            for j in range(largo):
                for di, dj in ((0, 1), (1, 0)):
                    if 0 < i + di < alto and 0 < j + dj < largo and 0 <= i - di and 0 <= j - dj:
                        v = np.zeros(alto * largo)
                        for k, p in ((-1, 1), (0, -2), (1, 1)):
                            v[(i + di * k) * largo + j + dj * k] = p * 0.05
                        A.append(v)
                        B.append(0.0)
        q = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0].reshape(alto, largo)
        fatti.append((t, (c0, r0, q)))
        su = lambda x, y: sum(w * q[i - r0, j - c0] for (i, j), w in peso(x, y))
        scarti = [abs(su(x, y) - z) for x, y, z in porte]
        muri = [su(*m) - di_la(m[0] + n[0], m[1] + n[1]) for a, b, tipo in lati(t) if tipo in (MURO, ARCHI)
                for l in [math.dist(a, b)] for n in [((b[1] - a[1]) / l, (a[0] - b[0]) / l) if area > 0 else ((a[1] - b[1]) / l, (b[0] - a[0]) / l)]
                for m in [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]]
        print(f"  {paese['id']}, {t['nome']}: quota {min(su(*p[:2]) for p in t['asse']):.1f}-{max(su(*p[:2]) for p in t['asse']):.1f} m, dall'asse dato"
              f" {max(abs(su(x, y) - z) for x, y, z in t['asse']):.2f} m al massimo, alle porte {max(scarti):.3f} m" + (f", muri alti {min(muri):.1f}-{max(muri):.1f} m" if muri else ""))
        if max(scarti) > 0.05:
            print(f"  ATTENZIONE {t['nome']}: scalino a una porta in {[round(v, 1) for v in porte[int(np.argmax(scarti))]]}")
    return fatti


def scrivi(f, pezzi):
    """In coda a rilievo.bytes: genere, giro (coordinate di gioco), tipo di ogni lato, strato di là dal lato e quote, in
    centimetri. pezzi = [(genere, [(a, b, tipo, altro)], paese, (ix, iz, quote))]; 'altro' conta dagli strati di quel paese."""
    f.write(b"TRP2")
    f.write(struct.pack("<i", len(pezzi)))
    primo = {}
    for i, (genere, seg, paese, (ix, iz, q)) in enumerate(pezzi):
        base = primo.setdefault(paese["id"], i)
        f.write(struct.pack("<iiiiii", GENERI.index(genere), len(seg), ix, iz, q.shape[1], q.shape[0]))
        for a, *_ in seg:
            f.write(struct.pack("<ff", paese["cx"] + a[0], paese["cz"] + a[1]))
        f.write(bytes(l[2] for l in seg))
        f.write(bytes(l[3] + base if l[3] else 0 for l in seg))
        f.write(np.clip(np.round(q * 100.0), -32000, 32000).astype("<i2").tobytes())


def riva_vera(metri, h, alto, X, Z, paese, terra):
    """Scogli bassi e nessun muro (Torre Colimena): sui nodi che la discesa al mare ha messo a zero torna la quota misurata, dove la costa è di
    scoglio e a più di tanti metri dalla sua linea. Spiagge, banchine e quello che ci sta accanto restano a zero. La roccia la fa Riva.cs."""
    import zona
    est, nord = X - paese["cx"], Z - paese["cz"]
    i, j = np.where((np.hypot(est, nord) < zona.mezzo(paese) + 60) & terra & (h <= 0.01))
    x, y = est[i, j], nord[i, j]
    lati_ = lambda scoglio: [l for t in paese["osm"]["costa"] if (t["kind"] == "scoglio") == scoglio
                             for l in zip(coppie(t["points"]), coppie(t["points"])[1:])]
    si = (zona.fuori(paese, x, y) < 15) & (distanza(lati_(True), x, y) > metri) & (distanza(lati_(False), x, y) > 25)
    h[i[si], j[si]] = np.maximum(alto[i[si], j[si]], 0.0)
    print(f"  {paese['id']}, scogli senza muro: {si.sum()} nodi di riva alla quota misurata, da {alto[i[si], j[si]].min():.1f} a {alto[i[si], j[si]].max():.1f} m")


def viadotti(s, h, X, Z, paese, primo):
    """I viadotti di un paese, un pezzo per ogni tratto dritto: il piano è lo strato, sotto resta il terreno normale. Alle testate e lungo i
    "rilevati" i nodi delle facce toccate dalla strada salgono alla sua quota (in h). primo = quanti strati ha già il paese."""
    x0, z0, cella = X[0, 0] - paese["cx"], Z[0, 0] - paese["cz"], X[0, 1] - X[0, 0]
    pezzi = []

    def facce(a, b, largo):                            # i nodi (riga, colonna) delle facce toccate dalla striscia fra a e b
        lungo = math.dist(a, b)
        n = (-(b[1] - a[1]) / lungo, (b[0] - a[0]) / lungo)
        nodi = set()
        for u in np.linspace(0, 1, int(lungo) + 2):
            for o in np.linspace(-largo / 2, largo / 2, max(2, int(largo) + 1)) if largo else (0.0,):
                gx, gz = (a[0] + (b[0] - a[0]) * u + n[0] * o - x0) / cella, (a[1] + (b[1] - a[1]) * u + n[1] * o - z0) / cella
                i, j = int(gz), int(gx)
                nodi |= {(i, j), (i + 1, j + 1), (i, j + 1) if gx - j >= gz - i else (i + 1, j)}
        return nodi

    def piano(a, b, x, y):                             # la quota della strada fra a e b, prolungata
        u = ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / math.dist(a[:2], b[:2]) ** 2
        return a[2] + (b[2] - a[2]) * u
    for v in s["viadotti"]:
        tratti = tratti_viadotto(v)
        for r in v.get("rilevati", []):
            for a, b in zip(r, r[1:]):
                for i, j in facce(a[:2], b[:2], v["largo"]):
                    x, y = x0 + j * cella, z0 + i * cella
                    h[i, j] = min(max(piano(a, b, x, y), min(a[2], b[2])), max(a[2], b[2]))
        for a, b, g in (tratti[0], tratti[-1]):
            for p, q, si in ((g[3], g[0], a == tratti[0][0]), (g[1], g[2], b == tratti[-1][1])):
                for i, j in facce(p, q, 0.0) if si else ():
                    h[i, j] = piano(a, b, x0 + j * cella, z0 + i * cella)
        sotto = []
        for k, (a, b, g) in enumerate(tratti):
            qui = primo + len(pezzi) + 1
            seg = [(g[0], g[1], ARCATA, 0), (g[1], g[2], PORTA, qui + 1 if k + 1 < len(tratti) else 0),
                   (g[2], g[3], ARCATA, 0), (g[3], g[0], PORTA, qui - 1 if k else 0)]
            c0, r0 = (int((min(p[i] for p in g) - o) // cella) for i, o in ((0, x0), (1, z0)))
            c1, r1 = (int((max(p[i] for p in g) - o) // cella) + 1 for i, o in ((0, x0), (1, z0)))
            colonne, righe = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
            pezzi.append(("viadotto", seg, paese, (c0, r0, piano(a, b, x0 + colonne * cella, z0 + righe * cella))))
            for u in np.linspace(0, 1, 60):
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                gx, gz = (x - x0) / cella, (y - z0) / cella
                i, j = int(gz), int(gx)
                fx, fz = gx - j, gz - i
                t = h[i, j] * (1 - max(fx, fz)) + (h[i, j + 1] if fx >= fz else h[i + 1, j]) * abs(fx - fz) + h[i + 1, j + 1] * min(fx, fz)
                sotto.append(a[2] + (b[2] - a[2]) * u - t)
        print(f"  {paese['id']}, viadotto {v['nome']}: {sum(math.dist(a[:2], b[:2]) for a, b, _ in tratti):.0f} m, alto fino a {max(sotto):.1f} m")
        if min(sotto) < -0.3:
            print(f"  ATTENZIONE viadotto {v['nome']}: il terreno sporge dal piano di {-min(sotto):.1f} m")
    return pezzi


def tutti(h, X, Z, per_id, cos0, riva, terra, alto=None):
    """Tutti i paesi chiusi da mura: rifà h attorno a ognuno e restituisce i pezzi per scrivi(). alto = il terreno prima che la
    costa scendesse a zero (per i lungomare)."""
    pezzi = []
    for k, s in sorgenti().items():
        if k in per_id and "rivaVera" in s:
            riva_vera(s["rivaVera"], h, alto, X, Z, per_id[k], terra)
        if k not in per_id or not {"giro", "strati", "lungomare"} & set(s):      # Melpignano e Lecce: solo le curve di livello
            continue
        if "strati" in s and s.get("misurato") and "nodi" not in s:      # Otranto: la città murata e, più in là, i muri del porto e della riviera
            quote, ss = livelli(s, h, alto, X, Z, per_id[k], terra, (), sul_lungomare(s, prepara(s)[0]))
            pezzi += [(t["genere"], [l[:4] for l in t["seg"]], per_id[k], q) for t, q in zip(ss, quote)]
        elif "lungomare" in s:
            monumento = []
            if "nodi" in s:                            # prima la piazza a gradoni (Leuca, la cascata), che vince su tutto il resto
                quote, monumento = gradoni({c: v for c, v in s.items() if c != "varchi"}, h, X, Z, per_id[k])
                pezzi += [(t["genere"], [l[:4] for l in t["seg"]], per_id[k], q) for t, q in zip(monumento, quote)]
            quote, ss = livelli(s, h, alto, X, Z, per_id[k], terra, monumento) if s.get("misurato") else lungomare(s, h, alto, X, Z, per_id[k], riva)
            pezzi += [(t["genere"], t["seg"], per_id[k], q) for t, q in zip(ss, quote)]
        elif "strati" in s:
            quote, ss = gradoni(s, h, X, Z, per_id[k]) if "nodi" in s else strati_piu(s, h, X, Z, per_id[k], cos0, riva, terra)
            pezzi += [(t["genere"], [l[:4] for l in t["seg"]], per_id[k], q) for t, q in zip(ss, quote)]
        else:
            q = strati(s, h, X, Z, per_id[k], cos0, riva, terra)
            pezzi.append(("pianoro", [l + (0,) for l in lati(s)], per_id[k], q))
            pezzi += [(t["genere"], [(a, b, PORTA if tipo == COPERTO else tipo, 0) for a, b, tipo in lati(t)], per_id[k], z)
                      for t, z in aggiunti(s, h, X, Z, per_id[k], q)]
        if "viadotti" in s:
            pezzi += viadotti(s, h, X, Z, per_id[k], sum(p[2] is per_id[k] for p in pezzi))
    return pezzi


# ---------------------------------------------------------------------------------------------- dati del paese

def coppie(p):
    return [(p[i], p[i + 1]) for i in range(0, len(p) - 1, 2)]


def piatti(q):
    return [round(v, 2) for p in q for v in p]


def sistema(nome, s):
    percorso = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(percorso, encoding="utf-8"))
    g = [tuple(p) for p in s["giro"]]
    seg = lati(s)
    muro = [l for l in seg if l[2] != PORTA]
    filo = muro + [l for t in s.get("aggiunti", []) if t["genere"] == "lungomare" for l in lati(t) if l[2] != PORTA]
    rampe = s.get("rampe", [])
    assi = [(a[:2], b[:2]) for r in rampe for a, b in zip(r["punti"], r["punti"][1:])]

    tolti = 0
    nuovi = []
    for m in d["muri"]:
        q = coppie(m["points"])
        if any(math.dist(q[0], v) < 0.3 for v in s.get("muriVia", [])):
            tolti += 1
            continue
        if any(math.dist(q[0], v) < 0.3 for v in s.get("muriBassi", {}).get("primi", [])):
            m["height"] = s["muriBassi"]["alto"]
        resto, pezzo = [], [q[0]]
        for a, b in zip(q, q[1:]):
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            sul_giro = m["kind"] == "muro" and (all(float(distanza(filo, *p)) < 4.5 for p in (a, b, c)) or (assi and float(distanza(assi, *c)) < 7.0))
            if not sul_giro:
                pezzo.append(b)
                continue
            if len(pezzo) > 1:
                resto.append(pezzo)
            pezzo = [b]
        if len(pezzo) > 1:
            resto.append(pezzo)
        if len(resto) == 1 and len(resto[0]) == len(q):
            nuovi.append(m)
            continue
        tolti += 1
        nuovi += [dict(m, points=piatti(p)) for p in resto if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 2.5]
    d["muri"] = nuovi

    d["buildings"] = [b for b in d["buildings"] if not any(math.dist(b["points"][:2], v) < 0.3 for v in s.get("edificiVia", []))]

    vie, tagliate, spostate = [], 0, 0
    for w in d["ways"]:
        q = coppie(w["points"])
        if w["kind"] in ("footway", "path", "pedestrian", "steps"):      # marciapiedi disegnati sul muro: 1,8 m più dentro
            for i, p in enumerate(q):
                if float(distanza(muro, *p)) < 1.7 and float(distanza([l for l in seg if l[2] == PORTA], *p)) > 6:
                    k = min(muro, key=lambda l: float(distanza([l], *p)))
                    lx, ly = k[1][0] - k[0][0], k[1][1] - k[0][1]
                    n = (ly / math.hypot(lx, ly), -lx / math.hypot(lx, ly))
                    c = ((k[0][0] + k[1][0]) / 2, (k[0][1] + k[1][1]) / 2)
                    if not dentro(g, c[0] + n[0] * 0.5, c[1] + n[1] * 0.5):
                        n = (-n[0], -n[1])
                    t = max(0.0, min(1.0, ((p[0] - k[0][0]) * lx + (p[1] - k[0][1]) * ly) / (lx * lx + ly * ly)))
                    q[i] = (k[0][0] + lx * t + n[0] * 1.8, k[0][1] + ly * t + n[1] * 1.8)
                    spostate += 1
        pezzi, pezzo = [], [q[0]]
        for a, b in zip(q, q[1:]):
            for t in sorted(t for t in (incrocio(a, b, l[0], l[1]) for l in muro) if t is not None):
                c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                pezzi.append(pezzo + [c])
                pezzo = [c]
            pezzo.append(b)
        pezzi.append(pezzo)
        if len(pezzi) == 1:
            w["points"] = piatti(q)
            vie.append(w)
            continue
        tagliate += 1
        for p in pezzi:
            l = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
            sulla_rampa = assi and np.mean([float(distanza(assi, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < 3 for a, b in zip(p, p[1:])]) > 0.6
            if l > 8 and not sulla_rampa:
                vie.append(dict(w, points=piatti(p)))
    d["ways"] = vie
    d["rampe"] = [dict({"largo": r["largo"], "punti": [round(v, 2) for p in r["punti"] for v in p]}, **{k: r[k] for k in ("senza", "gradini") if r.get(k)})
                  for r in rampe]
    if s.get("aggiunti"):
        sistema_aggiunti(d, s)
    json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{nome}: {tolti} muri sostituiti dalle mura, {tagliate} vie tagliate, {spostate} punti di marciapiede spostati dentro, {len(rampe)} rampe")


def sistema_aggiunti(d, s):
    """Vie, costa, barche, posti auto e cartelli attorno alle strade rialzate: niente marciapiedi sui muri, e sotto il ponte il mare."""
    vicino = lambda p, q, r=0.3: math.dist(p[:2], q) < r
    for v in s.get("vie", []):
        for w in [w for w in d["ways"] if vicino(w["points"], v["primo"]) and ("ultimo" not in v or vicino(w["points"][-2:], v["ultimo"]))]:
            if v.get("via"):
                d["ways"].remove(w)
            if "tratto" in v:
                w["points"] = piatti(coppie(w["points"])[slice(*v["tratto"])])
            w.update({k: v[k] for k in ("width", "marciapiede") if k in v})
            if "width" in v:
                w.pop("stalli", None)                  # i posti dipinti lì non ci stanno più
    for x, y, x1, y1 in s.get("punti", []):
        for w in d["ways"]:
            w["points"] = piatti([(x1, y1) if vicino(p, (x, y), 0.06) else p for p in coppie(w["points"])])
    giri = [[tuple(p) for p in t["giro"]] for t in s["aggiunti"]]
    muri = [l for t in s["aggiunti"] for l in lati(t) if l[2] != PORTA]
    dove = lambda p: next((k for k, g in enumerate(giri) if s["aggiunti"][k]["genere"] == "strada" and dentro(g, *p)), -1)
    vie, tolti = [], 0
    for w in d["ways"]:
        q = coppie(w["points"])
        if w["kind"] not in ("footway", "path", "steps") or min(float(distanza(muri, *p)) for p in q) > 1.3 and not any(
                incrocio(a, b, l[0], l[1]) is not None for a, b in zip(q, q[1:]) for l in muri):
            vie.append(w)
            continue
        pezzi, pezzo = [], []                          # un passaggio non scavalca un muro e non ci sta sopra
        for a, b in zip(q, q[1:] + [None]):
            if float(distanza(muri, *a)) > 1.3:
                pezzo.append(a)
            elif pezzo:
                pezzi.append(pezzo)
                pezzo = []
            if b and pezzo and any(incrocio(a, b, l[0], l[1]) is not None for l in muri):
                pezzi.append(pezzo)
                pezzo = []
        pezzi = [p for p in pezzi + [pezzo] if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 3]
        tolti += len(pezzi) != 1 or len(pezzi[0]) != len(q)
        vie += [dict(w, points=piatti(p)) for p in pezzi]
    d["ways"] = vie
    if "ponteMare" in s:
        a, b = s["ponteMare"]
        costa = []
        for c in d["costa"]:
            q = coppie(c["points"])
            i = next((i for i in range(len(q) - 1) if c["kind"] != "ponte" and vicino(q[i], a) and vicino(q[i + 1], b)), None)
            costa += [c] if i is None else [dict(c, kind=k, points=piatti(p)) for k, p in (
                (c["kind"], q[:i + 1]), ("ponte", q[i:i + 2]), (c["kind"], q[i + 1:])) if len(p) > 1]
        d["costa"] = costa
    prima = len(d["barche"]) // 5
    if "barcheVia" in s:
        x0, y0, x1, y1 = s["barcheVia"]
        d["barche"] = [v for i in range(0, len(d["barche"]), 5) if not (x0 < d["barche"][i + 1] < x1 and y0 < d["barche"][i + 2] < y1)
                       for v in d["barche"][i:i + 5]]
    # posti auto e cartelli: fra la carreggiata e il parapetto (il cartello sta a mezza via + 0,35 m dall'asse)
    st, posti = d.get("stalli", []), len(d.get("stalli", []))
    d["stalli"] = [v for i in range(0, len(st), 3) if float(distanza(muri, *st[i:i + 2])) > 2.0 and dove(st[i:i + 2]) < 0 for v in st[i:i + 3]]
    for t in d.get("terra", []):                       # e la vernice dei posti tolti
        t["p"] = [v for i in range(0, len(t["p"]), 5) if float(distanza(muri, *t["p"][i:i + 2])) > 2.5 for v in t["p"][i:i + 5]]
    d["terra"] = [t for t in d.get("terra", []) if t["p"]]
    vicini = 0
    for g in d.get("segnali", []):
        p = g["p"]
        for i in range(0, len(p), 5):
            massimo = round(2 * (float(distanza(muri, p[i], p[i + 1])) - 1.15), 1)
            if dove(p[i:i + 2]) >= 0 and abs(p[i + 3]) > massimo > 0:
                p[i + 3] = math.copysign(massimo, p[i + 3])
                vicini += 1
    print(f"  strade rialzate: {tolti} passaggi accorciati ai muri, {prima - len(d['barche']) // 5} barche e {(posti - len(d['stalli'])) // 3} posti auto tolti,"
          f" {vicini} cartelli portati dentro il parapetto")


def taglia(poli, o, d):
    """Taglia un poligono semplice (anche concavo) con la retta per o lungo d: come PolygonUtil.Taglia del gioco."""
    def lato(q):
        return d[0] * (q[1] - o[1]) - d[1] * (q[0] - o[0])
    for _ in range(20):
        if all(abs(lato(q)) >= 0.004 for q in poli):
            break
        o = (o[0] - d[1] * 0.009, o[1] + d[0] * 0.009)
    anello, varchi = [], []
    for a, b in zip(poli, poli[1:] + poli[:1]):
        da, db = lato(a), lato(b)
        anello.append((a, 1 if da > 0 else -1))
        if (da > 0) != (db > 0):
            q = tuple(u + (v - u) * da / (da - db) for u, v in zip(a, b))
            varchi.append(((q[0] - o[0]) * d[0] + (q[1] - o[1]) * d[1], len(anello)))
            anello.append((q, 0))
    if len(varchi) < 2:
        return [poli]
    varchi.sort()
    compagno = {}
    for (_, i), (_, j) in zip(varchi[::2], varchi[1::2]):
        compagno[i], compagno[j] = j, i
    visti, esito = set(), []
    for primo in range(len(anello)):
        if primo in visti or anello[primo][1] == 0:
            continue
        pezzo, i = [], primo
        while True:
            pezzo.append(anello[i][0])
            if anello[i][1] != 0:
                visti.add(i)
            else:
                i = compagno[i]
                pezzo.append(anello[i][0])
            i = (i + 1) % len(anello)
            if i == primo or len(pezzo) > 2 * len(anello):
                break
        esito.append(pezzo)
    return esito


def senza(poli, buco):
    """Il poligono meno un quadrilatero convesso: i pezzi che restano."""
    resto, fuori = [poli], []
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(buco, buco[1:] + buco[:1]))
    for a, b in zip(buco, buco[1:] + buco[:1]):
        l = math.dist(a, b)
        d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        nuovo = []
        for p in resto:
            for q in taglia(p, a, d):
                x = max((d[0] * (v[1] - a[1]) - d[1] * (v[0] - a[0]) for v in q), key=abs)     # il punto più lontano dice da che parte sta
                (nuovo if (x > 0) == (area > 0) else fuori).append(q)
        resto = nuovo
    return fuori


def sotto_i_viadotti(d, s):
    """Le vie che passano sotto un viadotto si fermano a un palmo dai suoi fianchi, se no il gioco le porta sul piano; il pezzo di mezzo va in
    "sottovie" (lo stende Mura.Sottovia sul terreno). Via anche gli alberi che ci stanno sotto o contro. Prima ricuce i tagli già fatti."""
    vie = d["ways"]
    for t in d.get("sottovie", []):
        q = coppie(t["points"])
        a = next((w for w in vie if tuple(w["points"][-2:]) == q[0]), None)
        b = next((w for w in vie if tuple(w["points"][:2]) == q[-1]), None)
        if a and b:
            p, tagli = coppie(a["points"]) + q[1:] + coppie(b["points"])[1:], (q[0], q[-1])
            # i punti messi dal taglio spariscono: la via torna quella di prima, e il taglio nuovo cade nello stesso posto
            a["points"] = piatti([p[0]] + [y for x, y, z in zip(p, p[1:], p[2:]) if y not in tagli or float(distanza([(x, z)], *y)) > 0.03] + [p[-1]])
            vie.remove(b)
    d["sottovie"], nuove = [], []
    fianchi = [l for v in s["viadotti"] for _, _, g in tratti_viadotto(v) for l in ((g[0], g[1]), (g[3], g[2]))]
    for w in vie:
        q = coppie(w["points"])
        metri = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])])
        tagli = []
        for i, (a, b) in enumerate(zip(q, q[1:])):
            for c, e in fianchi:
                t = incrocio(a, b, c, e)
                if t is not None:                      # di sbieco lo spigolo della via arriva prima del suo asse
                    seno = abs((b[0] - a[0]) * (e[1] - c[1]) - (b[1] - a[1]) * (e[0] - c[0])) / math.dist(a, b) / math.dist(c, e)
                    tagli.append((metri[i] + t * math.dist(a, b), 0.15 + w["width"] / 2 * math.sqrt(1 - min(seno, 1.0) ** 2) / seno))
        tagli.sort()
        if len(tagli) % 2 or tagli and w["kind"] == "rail":
            raise SystemExit(f"viadotti: la via {w['kind']} che parte da {q[0]} non passa da parte a parte")

        def tratto(da, a):
            capo = lambda m: tuple(round(float(np.interp(m, metri, [p[i] for p in q])), 2) for i in (0, 1))
            return [capo(da)] + [p for p, m in zip(q, metri) if da + 0.05 < m < a - 0.05] + [capo(a)]
        da = 0.0
        for (u, x), (v, y) in zip(tagli[::2], tagli[1::2]):
            nuove.append(dict(w, points=piatti(tratto(da, u - x))))
            d["sottovie"].append({"kind": w["kind"], "name": w.get("name", ""), "width": w["width"], "points": piatti(tratto(u - x, v + y))})
            da = v + y
        nuove.append(dict(w, points=piatti(tratto(da, metri[-1]))) if tagli else w)
    d["ways"] = nuove
    giri = [g for v in s["viadotti"] for _, _, g in tratti_viadotto(v)]
    piante = [d["piante"][i:i + 4] for i in range(0, len(d.get("piante", [])), 4)]
    restano = [p for p in piante if not any(bool(dentro(g, *p[1:3])) or float(distanza(list(zip(g, g[1:] + g[:1])), *p[1:3])) < p[3] / 2 + 0.3 for g in giri)]
    d["piante"] = [v for p in restano for v in p]
    if d.get("natura"):                                # sotto la strada il verde non c'era: ora lì accanto è terreno, e resterebbe lastricato
        n, lato, cella = d["natura"]["tratti"], d["natura"]["lato"], d["natura"]["cella"]
        classe = np.repeat(np.array(n[::2]), n[1::2]).reshape(lato, lato)
        c = (np.arange(lato) - lato / 2 + 0.5) * cella
        x, y = np.meshgrid(c, c)
        capi = [(tratti_viadotto(v)[0][2], tratti_viadotto(v)[-1][2]) for v in s["viadotti"]]
        testate = [l for primo, ultimo in capi for l in ((primo[0], primo[3]), (ultimo[1], ultimo[2]))]
        sotto = np.any([dentro(g, x, y) for g in giri], axis=0) | (distanza(fianchi, x, y) < 6) & (distanza(testate, x, y) > 6)
        altre = [(a, b, w["width"] / 2 + 1.5) for w in nuove + d["sottovie"] for q in [coppie(w["points"])] for a, b in zip(q, q[1:])
                 if min(float(distanza(fianchi, *p)) for p in (a, b)) < 60 and not any(bool(dentro(g, *p)) for g in giri for p in (a, b))]
        for a, b, m in altre:
            sotto &= distanza([(a, b)], x, y) > m
        verde = np.argwhere((classe != 0) & (classe < 7))
        for i, j in np.argwhere(sotto & (classe == 0)):
            classe[i, j] = -classe[tuple(verde[((verde - (i, j)) ** 2).sum(axis=1).argmin()])]
        v = np.abs(classe).ravel()
        capi = np.concatenate([[0], np.flatnonzero(np.diff(v)) + 1, [len(v)]])
        d["natura"]["tratti"] = [int(k) for p in zip(v[capi[:-1]], np.diff(capi)) for k in p]
    print(f"  viadotti: {len(d['sottovie'])} vie passano sotto, {len(piante) - len(restano)} alberi tolti")


def sistema_strati(nome, s):
    """Come sistema(), per un paese con più strati. In più: le case addossate alle mura si staccano quanto basta per il parapetto
    e la loro altezza si conta dalla strada che hanno davvero davanti (nel DBT, sul mare, partiva dalla banchina)."""
    percorso = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(percorso, encoding="utf-8"))
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    paese = next(t for t in mondo["towns"] if t["id"] == nome)
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
    d.update({k: paese[k] for k in ("lobi", "lobiModerni") if k in paese})      # quanto è grande il paese lo dice world.json
    for v in s.get("vieCorrette", []):                 # una via disegnata male o tagliata al vecchio bordo: dal vertice "da" in poi passa da "punti"
        for w in [w for w in d["ways"] if w.get("name") == v["nome"]]:
            q = coppie(w["points"])
            i = next((i for i, p in enumerate(q) if math.dist(p, v["da"]) < 0.3), None)
            if i is not None:
                w["points"] = piatti(entro_il_bordo(d, q[:i + 1] + [tuple(p) for p in v["punti"]])[0])
    ss, quale = prepara(s)
    generi = [""] + [t["genere"] for t in ss]
    # lati col muro: (a, b, tipo, strato in alto, strato in basso, normale verso l'alto)
    muri = []
    for k, t in enumerate(ss):
        for a, b, tipo, la, _ in t["seg"]:
            if tipo == PORTA:
                continue
            l = math.dist(a, b)
            n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
            if quale((a[0] + b[0]) / 2 + n[0] * 0.04, (a[1] + b[1]) / 2 + n[1] * 0.04) != k + 1:
                n = (-n[0], -n[1])                          # verso l'interno dello strato k
            if t["genere"] in SCAVI:
                muri.append((a, b, tipo, la, k + 1, (-n[0], -n[1])))
            else:
                muri.append((a, b, tipo, k + 1, la, n))
    porte = [l for t in ss for l in t["seg"] if l[2] == PORTA and l[4]]
    gx, gy = [p[0] for t in ss for p in t["giro"]], [p[1] for t in ss for p in t["giro"]]

    def lontana(q, m=10.0):
        """Cosa che non tocca il riquadro dei giri: resta com'è."""
        return (max(p[0] for p in q) < min(gx) - m or min(p[0] for p in q) > max(gx) + m
                or max(p[1] for p in q) < min(gy) - m or min(p[1] for p in q) > max(gy) + m)

    def scosta(p, casa, su, giu):
        """Il punto di una cosa che sta nello strato 'casa', portato ad almeno su (giu) metri dal muro se ci sta sopra (sotto)."""
        for _ in range(3):
            vicini = sorted((float(distanza([m], *p)), i) for i, m in enumerate(muri) if casa in (m[3], m[4]))
            mosso = False
            for q, i in vicini[:3]:
                a, b, _, alto, _, n = muri[i]
                verso, voluta = (n, su) if alto == casa else ((-n[0], -n[1]), giu)
                l2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
                u = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l2))
                c = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
                s_ = (p[0] - c[0]) * verso[0] + (p[1] - c[1]) * verso[1]
                fuori_casa = quale(*p) != casa and s_ < 0 and q < 8 and (not porte or q < float(distanza(porte, *p)))
                if fuori_casa or q < voluta - 0.01 and s_ > -0.01:
                    p = (c[0] + verso[0] * voluta, c[1] + verso[1] * voluta)
                    mosso = True
                    break
            if not mosso:
                break
        return p

    tolti, nuovi = 0, []
    for m in d["muri"]:
        q = coppie(m["points"])
        if lontana(q):
            nuovi.append(m)
            continue
        if any(math.dist(q[0], v) < 0.3 for v in s.get("muriVia", []) + [r["punti"][0] for r in s.get("recinti", [])]):
            tolti += 1
            continue
        resto, pezzo = [], [q[0]]
        for a, b in zip(q, q[1:]):
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if m["kind"] == "muro" and all(float(distanza(muri, *p)) < 4.5 for p in (a, b, c)):
                if len(pezzo) > 1:
                    resto.append(pezzo)
                pezzo = [b]
            else:
                pezzo.append(b)
        if len(pezzo) > 1:
            resto.append(pezzo)
        if len(resto) == 1 and len(resto[0]) == len(q):
            nuovi.append(m)
            continue
        tolti += 1
        nuovi += [dict(m, points=piatti(p)) for p in resto if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 2.5
                  and not any(math.dist(p[0], v) < 0.3 for v in s.get("muriVia", []))]
    if s.get("cataste"):                               # blocchi di pietra accanto a una cava: [x, y, verso, blocchi in fila, file, strati, 1 = vecchi]
        d["cataste"] = [dict(zip(("x", "y", "giro", "blocchi", "file", "alta"), c), vecchia=len(c) > 6) for c in s["cataste"]]
        def su_una_catasta(x, y):
            for a, b, g, n, m, *_ in s["cataste"]:
                u, v, g = x - a, y - b, math.radians(g)
                if abs(u * math.cos(g) + v * math.sin(g)) < n * 1.1 + 1.5 and abs(v * math.cos(g) - u * math.sin(g)) < m * 0.6 + 1.5:
                    return True
            return False
        p = [d["piante"][i:i + 4] for i in range(0, len(d.get("piante", [])), 4)]
        d["piante"] = [v for q in p if not su_una_catasta(*q[1:3]) for v in q]
    # il muro di cinta sull'orlo di una cava, dove accanto passa una strada
    d["muri"] = nuovi + [{"kind": "muro", "height": r["alto"], "points": piatti(r["punti"])} for r in s.get("recinti", [])]

    punti = [np.array(p) if p else None for p in misure(s, ss, quale, paese, cos0)]
    dbt = []
    for f in json.load(open(os.path.join(QUI, "dbt_cache", nome + ".json"), encoding="utf-8")):
        if f.get("qe"):
            dbt.append((f["qe"], [((a - paese["lon"]) * M_LON * cos0, (b - paese["lat"]) * M_LAT) for a, b, _ in f["rings"][0]]))
    case, spostate, rialte = [], 0, 0
    for b in d["buildings"]:
        q = coppie(b["points"])
        if any(math.dist(q[0], v) < 0.3 for v in s.get("edificiVia", [])):
            continue
        case.append(b)
        if lontana(q):
            continue
        c = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
        casa = max({quale(*p) for p in q + [c]}, key=[quale(*p) for p in q + [c]].count)
        if generi[casa] in ("basamento", "torre", "ponte", "passerella", *SCAVI):
            casa = quale(*c)
        nuova = [scosta(p, casa, 0.75, 0.3) for p in q]
        if any(math.dist(a, z) > 0.02 for a, z in zip(q, nuova)):
            spostate += 1
            b["points"] = piatti(nuova)
        if generi[casa] != "pianoro" or b["kind"] in ("church", "basilica", "cathedral", "tower"):
            continue
        if b.get("gronda"):                                   # misurata dalla carta (altezze_ctr.py): qui cambia solo il terreno
            terra = [media_pesata(punti[casa], *p) for p in nuova]
            h = min(b["height"], 3.9)
            b["height"] = round(max(h, min(b["height"], b["gronda"] - min(terra))), 1)
            sopra = round(max(h, b["gronda"] - max(terra)), 1)
            b.pop("sopra", None)
            if abs(sopra - b["height"]) >= 0.5:
                b["sopra"] = sopra
            rialte += 1
            continue
        qe = next((z for z, r in dbt if dentro(r, *c)), None)
        if qe is None:
            continue
        # il tetto misurato è il punto più alto di tutto l'isolato: l'altezza delle case è quella sopra la via più alta
        terra = [media_pesata(punti[casa], *p) for p in nuova]
        salto = max(terra) - min(terra)
        lungo = math.hypot(max(p[0] for p in q) - min(p[0] for p in q), max(p[1] for p in q) - min(p[1] for p in q))
        sopra = max(5.5, qe - max(terra))
        if salto < 1.5 or salto < 0.08 * lungo:
            b["height"] = round(min(sopra, 14.0) + (salto if salto < 1.5 else 0.0), 1)
        else:
            b["height"] = round(min(sopra, 10.5) + salto * 0.5, 1)        # case a gradini: OsmTownBuilder toglie metà dislivello
        rialte += 1
    d["buildings"] = case

    vie, tagliate = [], 0
    for w in d["ways"]:
        q = coppie(w["points"])
        if lontana(q):
            vie.append(w)
            continue
        if any(math.dist(q[0], v[:2]) < 0.3 for v in s.get("strette", [])):       # sotto un arco
            w["width"] = next(v[2] for v in s["strette"] if math.dist(q[0], v[:2]) < 0.3)
        if w["kind"] in ("footway", "path", "pedestrian", "steps"):
            q = [scosta(p, quale(*p), 1.8, 1.8) if 0.05 < float(distanza(muri, *p)) < 1.7 and float(distanza(porte, *p)) > 5 else p for p in q]
        pezzi, pezzo, da = [], [q[0]], None
        for a, b in zip(q, q[1:]):
            for t, tipo in sorted((t, l[2]) for t, l in ((incrocio(a, b, l[0], l[1]), l) for l in muri) if t is not None):
                c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                pezzi.append((pezzo + [c], da, tipo))
                pezzo, da = [c], tipo
            pezzo.append(b)
        pezzi.append((pezzo, da, None))
        if len(pezzi) == 1:
            w["points"] = piatti(q)
            vie.append(w)
            continue
        tagliate += 1
        for p, prima, dopo in pezzi:
            m = p[len(p) // 2 - 1], p[len(p) // 2]
            sul_ponte = ARCATA in (prima, dopo) and "ponte" in generi[quale((m[0][0] + m[1][0]) / 2, (m[0][1] + m[1][1]) / 2)]
            if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 8 and not sul_ponte:
                vie.append(dict(w, points=piatti(p)))
    d["ways"] = vie

    # prati e piazze del fossato: si fermano ai fianchi del ponte, se no l'erba salirebbe sul piano
    prati, aree = 0, []
    for a in (a for a in d["areas"] if a["kind"] != "acqua"):
        pezzi = [coppie(a["points"])]
        if not lontana(pezzi[0]):
            for t in ss:
                if "sinistra" in t:
                    # il ponte appena più stretto: un prato già tagliato lungo il suo fianco non si taglia di nuovo
                    m = tuple(sum(p[i] for p in t["giro"]) / 4 for i in (0, 1))
                    g = [tuple(m[i] + (p[i] - m[i]) * 0.99 for i in (0, 1)) for p in t["giro"]]
                    if any(incrocio(u, v, *l) is not None for p in pezzi for u, v in zip(p, p[1:] + p[:1]) for l in zip(g, g[1:] + g[:1])):
                        pezzi = [q for p in pezzi for q in senza(p, t["giro"])]
                        prati += 1
        if len(pezzi) == 1 and len(pezzi[0]) == len(a["points"]) // 2:
            aree.append(a)
        else:
            aree += [dict(a, points=piatti(p)) for p in pezzi
                     if abs(sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(p, p[1:] + p[:1]))) > 4]
    canali = [t["giro"] for t in ss if t["genere"] == "canale"]
    d["areas"] = aree + [{"kind": "acqua", "name": "", "points": piatti(g)} for g in canali]     # per le mappe
    if canali:
        p = [d["piante"][i:i + 4] for i in range(0, len(d.get("piante", [])), 4)]
        d["piante"] = [v for q in p if not any(bool(dentro(g, *q[1:3])) or float(distanza(list(zip(g, g[1:] + g[:1])), *q[1:3])) < 0.8 for g in canali) for v in q]
        d["oggetti"] = [o for o in d["oggetti"] if generi[quale(o["x"], o["y"])] != "canale"]
    if "foce" in s:
        d["costa"] = foce(d["costa"], *map(tuple, s["foce"]))

    prima = len(d["oggetti"])
    d["oggetti"] = [o for o in d["oggetti"] if lontana([(o["x"], o["y"])]) or generi[quale(o["x"], o["y"])] not in ("basamento", "torre", "passerella")]
    for o in d["oggetti"]:
        if not lontana([(o["x"], o["y"])]) and float(distanza(muri, o["x"], o["y"])) < 0.9:
            x, y = scosta((o["x"], o["y"]), quale(o["x"], o["y"]), 0.9, 0.9)
            o["x"], o["y"] = round(x, 2), round(y, 2)
    for a in s.get("rampe", []):                           # niente lampioni e cestini in mezzo a una rampa
        assi = list(zip(a["punti"], a["punti"][1:]))
        d["oggetti"] = [o for o in d["oggetti"] if float(distanza([(u[:2], v[:2]) for u, v in assi], o["x"], o["y"])) > a["largo"] / 2 + 0.4]
    d["rampe"] = [{"largo": r["largo"], "punti": [round(v, 2) for p in r["punti"] for v in p]} for r in s.get("rampe", [])]
    d["archi"] = [{"sinistra": piatti(a["sinistra"]), "destra": piatti(a["destra"]), "alto": a["alto"], "luce": a["luce"],
                   "passaggio": a["passaggio"]} for a in s.get("archi", [])]
    if "viadotti" in s:
        sotto_i_viadotti(d, s)
    json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{nome}: {tolti} muri sostituiti dalle mura, {tagliate} vie tagliate, {spostate} case staccate dai muri, {rialte} altezze"
          f" ricontate, {prima - len(d['oggetti'])} oggetti tolti, {len(d['rampe'])} rampe, {len(d['archi'])} porte, {prati} prati tagliati sotto i ponti")


def sistema_gradoni(nome, s):
    """Come sistema(), per una piazza a più livelli: via i muri che ha già il modello ("muriVia": un loro vertice qualsiasi), via o
    accorciate le strade che ci finivano sotto ("vieVia": un vertice; "vie": quelle che le sostituiscono), "vernici" = colore
    delle case attorno, "posti" = parcheggi senza asfalto."""
    percorso = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "towns", nome + ".json")
    d = json.load(open(percorso, encoding="utf-8"))
    vicino = lambda q, punti: any(math.dist(a, b[:2]) < 0.3 for a in q for b in punti)
    muri = [m for m in d["muri"] if not vicino(coppie(m["points"]), s["muriVia"])]
    vie = [w for w in d["ways"] if not vicino(coppie(w["points"]), s["vieVia"])]
    nodi = [p for w in vie for p in coppie(w["points"])]   # i capi si attaccano ai vertici delle vie che restano
    nuove = [dict({k: v for k, v in w.items() if k != "punti"}, points=piatti([next((n for n in nodi if math.dist(n, p) < 0.3), p) for p in w["punti"]]))
             for w in s.get("vie", [])]
    gia = {(w.get("name"), tuple(w["points"])): w for w in vie}      # già rifatte: restano con quello che ci ha scritto viabilita.py
    nuove = [gia.get((w.get("name"), tuple(w["points"])), w) for w in nuove]
    vie = [w for w in vie if w not in nuove] + nuove
    print(f"{nome}: {len(d['muri']) - len(muri)} muri lasciati al modello, {len(d['ways']) - len(vie) + len(nuove)} vie tolte, {len(nuove)} rifatte")
    d["muri"], d["ways"] = muri, vie
    for x, y, colore in s.get("vernici", []):              # case col loro colore vero: un punto dentro la pianta
        casa = next(b for b in d["buildings"] if dentro(coppie(b["points"]), x, y))
        casa["vernice"] = colore
    for x, y in s.get("posti", []):                        # parcheggi disegnati sulle chianche della piazza
        next(a for a in d["areas"] if a["kind"] == "parcheggio" and dentro(coppie(a["points"]), x, y))["pietra"] = 1
    json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def foce(costa, a, b):
    """Apre la costa fra a e b (due punti sulla linea, nel verso in cui è disegnata): lì ci passa l'acqua di un canale. Il tratto
    diventa "ponte": Riva.cs non ci mette né scogli né banchina."""
    if any(c["kind"] == "ponte" and math.dist(coppie(c["points"])[0], a) < 0.3 for c in costa):
        return costa
    esito = []
    for c in costa:
        q = coppie(c["points"])
        i, j = (min(range(len(q) - 1), key=lambda k: float(distanza([(q[k], q[k + 1])], *p))) for p in (a, b))
        if max(float(distanza([(q[k], q[k + 1])], *p)) for k, p in ((i, a), (j, b))) > 0.6:
            esito.append(c)
            continue
        assert i < j or i == j and math.dist(q[i], a) < math.dist(q[i], b), "foce: i due punti sono nel verso sbagliato"
        esito += [dict(c, points=piatti(q[:i + 1] + [a])), dict(c, kind="ponte", points=piatti([a] + q[i + 1:j + 1] + [b])), dict(c, points=piatti([b] + q[j + 1:]))]
    if len(esito) == len(costa):
        raise SystemExit("terrapieni.json: la foce non cade sulla costa")
    return esito


def entro_il_bordo(d, q):
    """I pezzi di una linea che stanno dentro il paese."""
    if all(zona.fuori(d, *p) <= 0 for p in q):
        return [q]
    pezzi = [[]]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        n = max(1, math.ceil(math.dist(a, b)))
        for k in range(0 if i == 0 else 1, n + 1):
            p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            if zona.fuori(d, *p) > 0:
                pezzi += [[]] if pezzi[-1] else []
            elif len(pezzi[-1]) > 1 and math.dist(pezzi[-1][-2], pezzi[-1][-1]) + math.dist(pezzi[-1][-1], p) - math.dist(pezzi[-1][-2], p) < 1e-6:
                pezzi[-1][-1] = p              # stesso lato: si allunga
            else:
                pezzi[-1].append(p)
    return [p for p in pezzi if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 2.5]


def sistema_lungomare(nome, s):
    """Dati di una marina col lungomare rialzato: via i muri che OpenStreetMap e il DBT hanno sul filo (in gioco lì c'è quello di Mura.cs),
    più bassi gli altri della stessa linea (i moli), passeggiate e arredi un passo dentro il muretto, strade tagliate sulle rampe."""
    percorso = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(percorso, encoding="utf-8"))
    muri = [l for t in giri_lungomare(s) for l in t["seg"] if l[2] != PORTA]
    interi = [l for l in muri if l[2] != VARCO]
    assi = [(a[:2], b[:2], r["largo"]) for r in s.get("rampe", []) for a, b in zip(r["punti"], r["punti"][1:])]
    sulla_rampa = lambda p, m=0.0: any(float(distanza([(a, b)], *p)) < l / 2 + m for a, b, l in assi)

    def scosta(p, quanto, a_terra=False, a_mare=False, muri=muri):
        """Il punto portato a quanto metri dal muro, dalla parte dove sta (o sempre verso terra, o verso il mare)."""
        a, b, *_ = min(muri, key=lambda l: float(distanza([l], *p)))
        l2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
        u = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l2))
        c = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        n = ((a[1] - b[1]) / l2 ** 0.5, (b[0] - a[0]) / l2 ** 0.5)         # verso terra, che sta a sinistra
        if a_mare or not a_terra and (p[0] - c[0]) * n[0] + (p[1] - c[1]) * n[1] < 0:
            n = (-n[0], -n[1])
        return (c[0] + n[0] * quanto, c[1] + n[1] * quanto)

    if s.get("misurato"):      # oltre il bordo del paese la mappa è accorciata e il terreno cala: i muri si fermano al bordo, le case di "oltre" non si mettono
        d["muri"] = [dict(m, points=piatti(p)) if p != coppie(m["points"]) else m for m in d["muri"] for p in entro_il_bordo(d, coppie(m["points"]))]
        d["buildings"] = [b for b in d["buildings"] if not any(bool(dentro(coppie(b["points"]), *p)) for p in s.get("oltre", []))]
    nuovi, tolti, bassi = [], 0, 0
    for m in d["muri"]:
        q = coppie(m["points"])
        alto = m["height"] >= 4
        soglia = 3.0 if alto else 2.6
        resto, pezzo = [], [q[0]]
        for a, b in zip(q, q[1:]):
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if m["kind"] == "muro" and (all(float(distanza(muri, *p)) < soglia for p in (a, b, c)) or sulla_rampa(c, 0.9)):
                if len(pezzo) > 1:
                    resto.append(pezzo)
                pezzo = [b]
            else:
                pezzo.append(b)
        if len(pezzo) > 1:
            resto.append(pezzo)
        if alto:
            m["height"] = s["muriBassi"]
            bassi += 1
        if len(resto) == 1 and len(resto[0]) == len(q):
            nuovi.append(m)
            continue
        tolti += 1
        nuovi += [dict(m, points=piatti(p)) for p in resto if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 2.5]
    d["muri"] = nuovi

    scostate = 0
    if s.get("vieScostate"):                           # in OpenStreetMap l'asse di qualche via passa quasi sul muro: metà via più in là
        serve, tutte = {}, [w for w in d["ways"] if w["kind"] not in ("footway", "path", "pedestrian", "steps", "track", "rail")]
        for w in tutte:
            for p in map(tuple, coppie(w["points"])):
                serve[p] = max(serve.get(p, 0), w.get("width", 5) / 2 + w.get("marciapiede", 0) + 0.3)
        nuova = {}
        for p, m in serve.items():
            q = p
            for _ in range(4):                         # negli angoli lontano da un lato è vicino all'altro
                if float(distanza(muri, *q)) < m - 0.02 and not sulla_rampa(q, 2):
                    q = scosta(q, m)
            if q != p and math.dist(p, q) < 4:
                nuova[p] = (round(q[0], 2), round(q[1], 2))
        for w in d["ways"]:                            # gli incroci restano uniti: chi passa dallo stesso punto si sposta con lui
            w["points"] = piatti([nuova.get(tuple(p), p) for p in coppie(w["points"])])
        scostate = len(nuova)

    vie, tagliate, spostate, strette = [], 0, 0, []
    for w in d["ways"]:
        q = coppie(w["points"])
        a_piedi = w["kind"] in ("footway", "path", "pedestrian", "steps")
        if a_piedi:
            for i, p in enumerate(q):
                # (un capo proprio sul filo è una via che finisce al muro, o tagliata qui sotto la volta prima)
                if (0.05 if i in (0, len(q) - 1) else 0) <= float(distanza(muri, *p)) < 1.55:
                    for _ in range(4):                 # negli angoli lontano da un lato è vicino all'altro
                        if float(distanza(muri, *q[i])) < 1.55:
                            q[i] = scosta(q[i], 1.8, True)
                    spostate += 1
        elif min(float(distanza(interi, *p)) for p in q) < w.get("width", 5) / 2 + 0.4 and not any(sulla_rampa(p, 2) for p in q):
            strette.append((w.get("name") or w["kind"], q[0]))
        pezzi, pezzo = [], [q[0]]
        for a, b in zip(q, q[1:]):
            for u in sorted(u for u in (incrocio(a, b, l[0], l[1]) for l in muri) if u is not None and 0.05 < u * math.dist(a, b) < math.dist(a, b) - 0.05):
                c = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
                pezzi.append(pezzo + [c])
                pezzo = [c]
            pezzo.append(b)
        pezzi.append(pezzo)
        if len(pezzi) == 1:
            vie.append(dict(w, points=piatti(q)))
            continue
        tagliate += 1
        for p in pezzi:
            while len(p) > 2 and sulla_rampa(p[0]) and sulla_rampa(p[1]):      # sulla rampa la strada è la rampa
                p = p[1:]
            if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 6 and not all(sulla_rampa(v, 0.5) for v in p):
                vie.append(dict(w, points=piatti(p)))
    if s.get("misurato"):                              # vie a piedi e scalinate: la parte che passa sulle rampe la fanno le rampe
        def fuori_rampa(w):
            pezzi, pezzo = [], []
            q = coppie(w["points"])
            for a, b in zip(q, q[1:]):
                n = max(1, int(math.dist(a, b)))
                for k in range(n + 1):
                    c = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                    if sulla_rampa(c, 0.3):
                        pezzi, pezzo = pezzi + [pezzo], []
                    elif k in (0, n) or not pezzo:
                        pezzo.append(c)
                    if not sulla_rampa(c, 0.3):
                        ultimo = c
                    elif pezzi and pezzi[-1] and pezzi[-1][-1] != ultimo:
                        pezzi[-1].append(ultimo)
            pezzi = [[p for i, p in enumerate(v) if i == 0 or math.dist(p, v[i - 1]) > 0.05] for v in pezzi + [pezzo]]
            return [dict(w, points=piatti(p)) for p in pezzi if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 4]
        su_rampa = lambda w: any(sulla_rampa((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), 0.3) for a, b in zip(coppie(w["points"]), coppie(w["points"])[1:]) for u in np.linspace(0, 1, 9))
        vie = [p for w in vie for p in (fuori_rampa(w) if w["kind"] in ("footway", "path", "steps") and su_rampa(w) else [w])]
        d["sentieri"] = [p for w in d.get("sentieri", []) for p in (fuori_rampa(w) if su_rampa(w) else [w])]
    d["ways"] = vie

    mossi, via = 0, len(d["oggetti"])
    d["oggetti"] = [o for o in d["oggetti"] if not sulla_rampa((o["x"], o["y"]), 0.4)]
    via -= len(d["oggetti"])
    for o in d["oggetti"]:
        if float(distanza(muri, o["x"], o["y"])) < 0.9:
            o["x"], o["y"] = (round(v, 2) for v in scosta((o["x"], o["y"]), 0.9))
            mossi += 1
    # le scalinate di OpenStreetMap che scendono dal muro: al loro posto ci sono quelle di "scale"
    scale = [(x, y) for x, y, _ in s.get("scale", [])]
    sue = [w for w in d.get("sentieri", []) if w["kind"] == "gradini" and any(math.dist(p, c) < 5 for p in coppie(w["points"]) for c in scale)]
    d["sentieri"] = [w for w in d.get("sentieri", []) if w not in sue]
    staccate = 0
    for b in d["buildings"]:                           # una casa addossata al muro sta tutta sopra o tutta sotto
        q = coppie(b["points"])
        if min(float(distanza(muri, *p)) for p in q) < 0.5 or any(incrocio(u, v, l[0], l[1]) is not None for u, v in zip(q, q[1:] + q[:1]) for l in muri):
            m = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
            if s.get("misurato"):                      # più livelli: ogni vertice va dalla parte del centro rispetto al suo muro
                nuovo = q
                for t in giri_lungomare(s):
                    di_qui, su = [l for l in t["seg"] if l[2] != PORTA], bool(dentro(t["giro"], *m))
                    nuovo = [scosta(p, 0.1, su, not su, di_qui) if float(distanza(di_qui, *p)) < 0.1 or
                             float(distanza(di_qui, *p)) < 6 and bool(dentro(t["giro"], *p)) != su else p for p in nuovo]
                staccate += nuovo != q
                b["points"] = piatti(nuovo)
                continue
            su = any(bool(dentro(t["giro"], *m)) for t in giri_lungomare(s))
            prima = b["points"]
            b["points"] = piatti([scosta(p, 0.6 if su else 0.15, su, not su) if float(distanza(muri, *p)) < (0.6 if su else 0.15)
                                  or any(bool(dentro(t["giro"], *p)) for t in giri_lungomare(s)) != su else p for p in q])
            staccate += prima != b["points"]
    st = d.get("stalli", [])
    posti = [st[i:i + 3] for i in range(0, len(st), 3)]
    d["stalli"] = [v for p in posti if float(distanza(interi, *p[:2])) > 1.6 and not sulla_rampa(p[:2], 1) for v in p]
    d["rampe"] = [dict({"largo": r["largo"], "punti": [round(v, 2) for p in r["punti"] for v in p]}, **{k: r[k] for k in ("senza", "gradini") if r.get(k)})
                  for r in s.get("rampe", [])]
    json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{nome}: {tolti} muri sostituiti da quello del lungomare, {bassi} portati a {s['muriBassi']} m, {tagliate} vie tagliate, {spostate} punti di"
          f" passeggiata spostati dentro, {mossi} arredi scostati e {via} tolti dalle rampe, {staccate} case staccate dal muro, {len(sue)} scalinate rifatte, {len(posti) - len(d['stalli']) // 3} posti auto tolti, {len(d['rampe'])} rampe")
    if scostate:
        print(f"  {scostate} punti di strada scostati dal muro")
    if strette:
        print(f"  strade a filo del muro: {strette}")


if __name__ == "__main__":
    for nome, s in sorgenti().items():
        if (len(sys.argv) < 2 or nome in sys.argv[1:]) and {"giro", "strati", "lungomare"} & set(s):
            if "strati" in s and "lungomare" in s:     # Leuca: la cascata e, attorno, lungomare e porto. Otranto: la città murata, porto e riviera
                (sistema_gradoni if "nodi" in s else sistema_strati)(nome, s)
            (sistema_lungomare if "lungomare" in s else sistema_gradoni if "nodi" in s else sistema_strati if "strati" in s else sistema)(nome, s)
