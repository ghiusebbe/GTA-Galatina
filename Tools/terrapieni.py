"""
Città su un pianoro chiuso da mura a picco (Gallipoli vecchia): il giro delle mura sta in sorgenti/terrapieni.json.

    python3 Tools/terrapieni.py [paese]     # dopo dettagli_citta.py e viabilita.py: sistema i dati del paese
    python3 Tools/genera_rilievo.py         # poi: le due quote (pianoro e parte bassa) finiscono in rilievo.bytes

Nel paese: toglie i muri che OpenStreetMap disegna sul giro (in gioco lì ci sono le mura vere, Scripts/World/Mura.cs), taglia
le vie che lo attraversano fuori dalle porte, sposta dentro i marciapiedi disegnati proprio sul muro e scrive le rampe.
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
MURO, PORTA, VARCO = 0, 1, 2
SALITA = 0.14          # pendenza massima delle vie che dalla porta salgono sul pianoro


def sorgenti():
    d = json.load(open(os.path.join(QUI, "sorgenti", "terrapieni.json"), encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


def lati(s):
    """[(a, b, tipo)] del giro."""
    g = [tuple(p) for p in s["giro"]]
    coppie = {}
    for tipo, chiave in ((PORTA, "porte"), (VARCO, "varchi")):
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
    print(f"  {paese['id']}: pianoro {alto[qui].min():.1f}-{alto[qui].max():.1f} m, parte bassa attorno {basso[~qui & (lontano < 60)].max():.1f} m al massimo")
    return c0, r0, alto


def scrivi(f, pezzi):
    """In coda a rilievo.bytes: giro (coordinate di gioco), tipo di ogni lato e quote del pianoro, in centimetri."""
    f.write(b"TRP1")
    f.write(struct.pack("<i", len(pezzi)))
    for s, paese, (ix, iz, q) in pezzi:
        seg = lati(s)
        f.write(struct.pack("<iiiii", len(seg), ix, iz, q.shape[1], q.shape[0]))
        for a, _, _ in seg:
            f.write(struct.pack("<ff", paese["cx"] + a[0], paese["cz"] + a[1]))
        f.write(bytes(t for *_, t in seg))
        f.write(np.clip(np.round(q * 100.0), -32000, 32000).astype("<i2").tobytes())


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
    json.dump(d, open(percorso, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{nome}: {tolti} muri sostituiti dalle mura, {tagliate} vie tagliate, {spostate} punti di marciapiede spostati dentro, {len(rampe)} rampe")


if __name__ == "__main__":
    for nome, s in sorgenti().items():
        if len(sys.argv) < 2 or nome in sys.argv[1:]:
            sistema(nome, s)
