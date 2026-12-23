"""
Città chiuse da mura a picco: Gallipoli vecchia (un pianoro solo, più la strada rialzata del ponte del Seicento) e Otranto
vecchia (più strati di terreno: città, fossato, castello, torri e ponti). I giri stanno in sorgenti/terrapieni.json. In più le piazze su
più livelli, coi muri fatti da un modello invece che dal gioco (Tuglie: "assi" e "nodi").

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

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
M_LAT, M_LON = 110574.0, 111320.0
MURO, PORTA, VARCO, ARCATA, ARCHI = 0, 1, 2, 3, 4      # ARCATA: fianco di un ponte, lo costruisce Mura.Ponte; ARCHI: muro sull'acqua con le arcate
GENERI = ("pianoro", "fossato", "ponte", "basamento", "torre", "passerella", "strada")
# passerella: ponte senza parapetto; strada: via rialzata su muri di sostegno, col parapetto a pilastrini
SALITA = 0.14          # pendenza massima delle vie che dalla porta salgono sul pianoro


def sorgenti():
    d = json.load(open(os.path.join(QUI, "sorgenti", "terrapieni.json"), encoding="utf-8"))
    d = {k: v for k, v in d.items() if not k.startswith("_")}
    for s in d.values():
        if "assi" in s:
            in_metri(s)
    return d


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
    for tipo, chiave in ((PORTA, "porte"), (VARCO, "varchi"), (ARCHI, "arcate")):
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

    segnati = {tipo: [(tuple(a), tuple(b)) for a, b in s.get(chiave, [])] for tipo, chiave in ((PORTA, "porte"), (VARCO, "varchi"))}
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
                elif tipo == PORTA:
                    pari = True
                elif "sinistra" in t:
                    pari = la == 0 or ss[la - 1]["genere"] != "fossato"
                    tipo = PORTA if pari else ARCATA
                else:
                    pari = False
                    tipo = tipo if tipo is not None else VARCO if genere == "basamento" else MURO
                t["seg"].append((p, q, tipo, la, pari))
                if tipo == ARCATA and (a, b) in (t["lati"][1], t["lati"][3]):
                    print(f"  ATTENZIONE {t["nome"]}: un capo sporge sul fossato in {p}: allungare il ponte")
    for v in segnati.values():
        for a, b in v:
            if (a, b) not in usati and (b, a) not in usati:
                raise SystemExit(f"terrapieni.json: porta o varco che non è un lato di nessun giro: {a} {b}")
    return ss, quale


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
        if t["genere"] == "fossato":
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
        alti = [(quota(la, *m) - quota(k + 1, *m)) * (1 if t["genere"] == "fossato" else -1)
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

    # alle porte le due quote devono essere la stessa: valgono i nodi delle celle toccate dal lato
    for a, b, _ in porte:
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
              f" {max(abs(su(x, y) - z) for x, y, z in t['asse']):.2f} m al massimo, alle porte {max(scarti):.3f} m, muri alti {min(muri):.1f}-{max(muri):.1f} m")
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


def tutti(h, X, Z, per_id, cos0, riva, terra):
    """Tutti i paesi chiusi da mura: rifà h attorno a ognuno e restituisce i pezzi per scrivi()."""
    pezzi = []
    for k, s in sorgenti().items():
        if k not in per_id:
            continue
        if "strati" in s:
            quote, ss = gradoni(s, h, X, Z, per_id[k]) if "nodi" in s else strati_piu(s, h, X, Z, per_id[k], cos0, riva, terra)
            pezzi += [(t["genere"], [l[:4] for l in t["seg"]], per_id[k], q) for t, q in zip(ss, quote)]
        else:
            q = strati(s, h, X, Z, per_id[k], cos0, riva, terra)
            pezzi.append(("pianoro", [l + (0,) for l in lati(s)], per_id[k], q))
            pezzi += [(t["genere"], [l + (0,) for l in lati(t)], per_id[k], z) for t, z in aggiunti(s, h, X, Z, per_id[k], q)]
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
            sul_giro = m["kind"] == "muro" and (all(float(distanza(muro, *p)) < 4.5 for p in (a, b, c)) or (assi and float(distanza(assi, *c)) < 7.0))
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
    d["rampe"] = [{"largo": r["largo"], "punti": [round(v, 2) for p in r["punti"] for v in p]} for r in rampe]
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
    dove = lambda p: next((k for k, g in enumerate(giri) if dentro(g, *p)), -1)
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


def sistema_strati(nome, s):
    """Come sistema(), per un paese con più strati. In più: le case addossate alle mura si staccano quanto basta per il parapetto
    e la loro altezza si conta dalla strada che hanno davvero davanti (nel DBT, sul mare, partiva dalla banchina)."""
    percorso = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(percorso, encoding="utf-8"))
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    paese = next(t for t in mondo["towns"] if t["id"] == nome)
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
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
            if t["genere"] == "fossato":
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
        if any(math.dist(q[0], v) < 0.3 for v in s.get("muriVia", [])):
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
    d["muri"] = nuovi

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
        if generi[casa] in ("basamento", "torre", "ponte", "passerella", "fossato"):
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
    for a in d["areas"]:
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
    d["areas"] = aree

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


if __name__ == "__main__":
    for nome, s in sorgenti().items():
        if len(sys.argv) < 2 or nome in sys.argv[1:]:
            (sistema_gradoni if "nodi" in s else sistema_strati if "strati" in s else sistema)(nome, s)
