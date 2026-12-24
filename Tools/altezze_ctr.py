#!/usr/bin/env python3
"""
Altezze vere corpo per corpo, dalla Carta Tecnica Regionale 1:5.000 (2008) della Regione Puglia.

Il DBT (altezze_dbt.py) dà una quota sola per isolato, quella della gronda PIÙ ALTA: con un condominio di cinque piani in
mezzo diventavano di cinque piani tutte le case attorno. La CTR ha invece, per ogni corpo di fabbrica, la quota della
gronda, quella al piede e le linee che dividono un corpo dall'altro.

Cosa fa su Resources/Salento/towns/<paese>.json (da lanciare DOPO altezze_dbt.py e correggi_chiese.py, PRIMA di
terrapieni.py e genera_negozi.py):
  0. toglie le sagome del DBT già coperte da edifici di OpenStreetMap: era lo stesso isolato disegnato due volte;
  1. divide gli edifici lungo i muri che separano due corpi di altezza diversa; dove la carta segna due altezze ma non il
     muro, taglia nel punto più stretto fra le due. I pezzi sono edifici normali, col campo "comuni" (numeri dei lati
     che sono muri fra due case: niente porte e finestre);
  2. dà a ogni pezzo le sue misure: "height" = dalla quota al piede (la strada davanti) alla gronda; "sopra" = dal terreno più
     alto che ha attorno alla gronda, solo se è un'altra cosa (case in pendio); "gronda" = quota s.l.m., e dice al gioco che
     le altezze sono queste e non quelle del DBT, che partono dal punto più basso dell'isolato.
Non taglia addosso alla vetrina di un negozio, e una casa con un negozio non è mai più bassa di BOTTEGA (l'insegna deve starci).
Non tocca chiese, torri, case inventate ("procedurale") ed edifici con dentro un luogo che ha un modello 3D.
Rilanciarlo non cambia niente.

Uso:   python3 Tools/altezze_ctr.py galatina [altri paesi...]      (oppure: --tutti)
       (senza python: blender -b --python Tools/altezze_ctr.py -- galatina)
       --scarica    scarica soltanto i fogli e prepara Tools/ctr_cache/<paese>.json
       --mancanti   dà soltanto l'altezza alle case che non l'hanno, dove la carta segna il tetto ma fuori dalle sue sagome (le altre non
                    si muovono: si può lanciare anche dopo stacca_case.py e terrapieni.py)
       --curve      scrive soltanto Tools/ctr_cache/<paese>_curve.json: le curve di livello, un punto [x, y, quota] ogni 8 metri. Le usa
                    genera_rilievo.py nei paesi con "curve": true in sorgenti/terrapieni.json (pendii e canaloni, dove non ci sono vie né case)
Fogli: http://cartografia.sit.puglia.it/download/CTR/SHP/<foglio>/<elemento>_ctr.zip, tenuti in Tools/ctr_cache/fogli/ (non
in git: si riscaricano). In git resta solo l'estratto per paese. Il server a volte risponde 500: riprovare più tardi.

Dati © Regione Puglia - SIT Puglia (CTR, CC BY 4.0): citare la fonte nei crediti.
"""
import collections
import itertools
import json
import math
import os
import struct
import sys
import time
import urllib.error
import urllib.request
import zipfile

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import zona  # noqa: E402
from altezze_dbt import SPECIALI, dentro, griglia  # noqa: E402

RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
CACHE = os.path.join(QUI, "ctr_cache")
SERVER = "http://cartografia.sit.puglia.it/"
GRONDA, PIEDE, DIVISORIO, EDIFICI = "11170000", "61160000", "21120000", "311"
CURVE = "262"           # curve di livello, ogni 5 metri
ALTEZZA_MIN, ALTEZZA_MAX = 2.5, 50.0
DISTINTE = 2.0          # sotto questa differenza due gronde sono lo stesso corpo
ATTACCO = 0.8           # un divisorio "tocca" il bordo se ci arriva a meno di tanto (la sagoma del gioco è arrotondata)
CAPANNI = {"shed", "hut", "kiosk", "garage", "garages", "service", "ruins", "greenhouse", "tent", "allotment_house", "farm_auxiliary", "pajaru"}
AREA_MINIMA = 25.0
ORFANE = 25.0           # metri entro cui si cerca il piede di una gronda che non ce l'ha
RADO = 800.0            # m2 per gronda oltre i quali la carta non è entrata nell'isolato (centro di Gallipoli): può aver segnato
                        # proprio la casetta bassa nel cortile, quindi nel centro storico vale la gronda più alta della sagoma
CONDOMINIO = 16.0       # ... ma non quella di un condominio moderno: accanto al grattacielo di Gallipoli (50 m) un isolato intero di
                        # 4.500 m2 saliva a 50 m, e a Galatina le case da 14 m vicino a un palazzo di otto piani diventavano di 24
FIDATE = {"lecce": [(196.0, -26.0, 95.0)]}     # dove le poche gronde sono giuste una per una, e chi non ne ha prende la più bassa: x, y,
                        # raggio. Castello Carlo V: bastioni di 9-10 m, corpo centrale di 16, solo la torre arriva a 23
PROPRIE = {"lecce": [(640.0, 60.0)]}            # ... tranne dove la gronda alta, segnata sul filo della facciata, è proprio la sua (foto aerea): un
                        # punto dentro la sagoma. Il palazzo lungo di piazza Mazzini
PROVE = 24              # muri provati per ogni taglio
BOTTEGA = 3.9


# ---------------------------------------------------------------------------------------------- fogli della carta

def leggi_shp(z, coda):
    """Record di uno shapefile dentro uno zip: [(parti [[(x, y, z)...]...], codice LAYER)]."""
    nome = next(n for n in z.namelist() if n.lower().endswith(coda + ".shp"))
    s, d = z.read(nome), z.read(nome[:-4] + ".dbf")
    _, inizio, lungo = struct.unpack("<IHH", d[4:12])
    p, o, campo = 32, 1, None
    while d[p] != 13:
        if d[p:p + 11].split(b"\0")[0] == b"LAYER":
            campo = (o, d[p + 16])
        o += d[p + 16]
        p += 32
    out, p, i = [], 100, 0
    while p < len(s):
        n = struct.unpack(">I", s[p + 4:p + 8])[0] * 2
        if not n:                                   # file rovinato all'origine: da qui in poi solo zeri (537094_pol)
            break
        b, r = s[p + 8:p + 8 + n], inizio + i * lungo + campo[0]
        p, i = p + 8 + n, i + 1
        tipo, codice = struct.unpack("<I", b[:4])[0], d[r:r + campo[1]].decode("latin1").strip()
        if tipo == 11:
            out.append(([[struct.unpack("<3d", b[4:28])]], codice))
        elif tipo in (3, 5, 13, 15):
            parti, punti = struct.unpack("<II", b[36:44])
            capi = list(struct.unpack(f"<{parti}I", b[44:44 + 4 * parti])) + [punti]
            q = 44 + 4 * parti
            xy = struct.unpack(f"<{2 * punti}d", b[q:q + 16 * punti])
            q += 16 * punti + 16
            alte = struct.unpack(f"<{punti}d", b[q:q + 8 * punti]) if tipo in (13, 15) else (0.0,) * punti
            out.append(([[(xy[2 * k], xy[2 * k + 1], alte[k]) for k in range(a, e)] for a, e in zip(capi, capi[1:])], codice))
    return out


def da_utm(x, y):
    """UTM 33N (WGS84) -> lon, lat."""
    a, f, k = 6378137.0, 1 / 298.257223563, 0.9996
    e = f * (2 - f)
    e2, e1 = e / (1 - e), (1 - math.sqrt(1 - e)) / (1 + math.sqrt(1 - e))
    mu = y / k / (a * (1 - e / 4 - 3 * e * e / 64 - 5 * e ** 3 / 256))
    p = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 * e1 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
         + 151 * e1 ** 3 / 96 * math.sin(6 * mu))
    c, t = e2 * math.cos(p) ** 2, math.tan(p) ** 2
    n, r = a / math.sqrt(1 - e * math.sin(p) ** 2), a * (1 - e) / (1 - e * math.sin(p) ** 2) ** 1.5
    d = (x - 500000) / (n * k)
    lat = p - n * math.tan(p) / r * (d * d / 2 - (5 + 3 * t + 10 * c - 4 * c * c - 9 * e2) * d ** 4 / 24
                                     + (61 + 90 * t + 298 * c + 45 * t * t - 252 * e2 - 3 * c * c) * d ** 6 / 720)
    lon = math.radians(15) + (d - (1 + 2 * t + c) * d ** 3 / 6
                              + (5 - 2 * c + 28 * t - 3 * c * c + 8 * e2 + 24 * t * t) * d ** 5 / 120) / math.cos(p)
    return math.degrees(lon), math.degrees(lat)


def scarica(indirizzo, file):
    if os.path.exists(file):
        return file
    os.makedirs(os.path.dirname(file), exist_ok=True)
    for tentativo in range(4):
        try:
            if os.path.exists(file + ".404"):
                return None
            req = urllib.request.Request(SERVER + indirizzo, headers={"User-Agent": "salento-map-importer/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r, open(file + ".parte", "wb") as f:
                f.write(r.read())
            zipfile.ZipFile(file + ".parte").testzip()
            os.replace(file + ".parte", file)
            return file
        except (urllib.error.URLError, OSError, zipfile.BadZipFile) as e:
            if getattr(e, "code", 0) == 404:                          # elemento tutto di mare: non esiste
                open(file + ".404", "w").close()
                return None
            errore = e
            time.sleep(5 * (tentativo + 1))
    raise SystemExit(f"{indirizzo}: {errore} (il server della Regione a volte è giù: riprovare più tardi)")


def fogli(locale, mezzo):
    """Elementi 1:5.000 che coprono il quadrato di mezzo lato 'mezzo' attorno al centro del paese."""
    z = zipfile.ZipFile(scarica("doc/Grigliato_5000.zip", os.path.join(CACHE, "fogli", "Grigliato_5000.zip")))
    s, d = z.read("GRIGLIATO_5000.shp"), z.read("GRIGLIATO_5000.dbf")
    _, inizio, lungo = struct.unpack("<IHH", d[4:12])
    out, p, i = [], 100, 0
    while p < len(s):
        n = struct.unpack(">I", s[p + 4:p + 8])[0] * 2
        x0, y0, x1, y1 = struct.unpack("<4d", s[p + 12:p + 44])
        (a, b), (c, e) = locale(x0, y0), locale(x1, y1)
        if a < mezzo and c > -mezzo and b < mezzo and e > -mezzo:
            r = inizio + i * lungo + 1 + 254                          # secondo campo: il nome dell'elemento
            out.append(d[r:r + 254].decode("latin1").strip())
        p, i = p + 8 + n, i + 1
    return sorted(set(out))


def carta(nome, paese, cos0):
    """Estratto della carta per un paese, in metri dal centro: gronde e piedi [x, y, quota], divisori e corpi [x, y, x, y...]."""
    file = os.path.join(CACHE, nome + ".json")
    if os.path.exists(file):
        return json.load(open(file, encoding="utf-8"))
    mezzo = zona.mezzo(paese) + 40

    def locale(x, y):
        lon, lat = da_utm(x, y)
        return round((lon - paese["centerLon"]) * 111320 * cos0, 1), round((lat - paese["centerLat"]) * 110574, 1)

    out = {"fogli": fogli(locale, mezzo), "gronde": [], "piedi": [], "divisori": [], "corpi": []}
    for e in out["fogli"]:
        zip_e = scarica(f"download/CTR/SHP/{e[:3]}/{e}_ctr.zip", os.path.join(CACHE, "fogli", e + "_ctr.zip"))
        if not zip_e:
            continue
        z = zipfile.ZipFile(zip_e)
        for coda, codici in (("_poi", {GRONDA: "gronde", PIEDE: "piedi"}), ("_lin", {DIVISORIO: "divisori"}), ("_pol", {EDIFICI: "corpi"})):
            for parti, codice in leggi_shp(z, coda):
                dove = codici.get(codice) or codici.get(codice[:3])
                if not dove:
                    continue
                for parte in parti[:1] if dove == "corpi" else parti:       # dei poligoni solo il bordo, non i cortili
                    q = [locale(*v[:2]) for v in parte]
                    if max(abs(q[0][0]), abs(q[0][1])) < mezzo:
                        out[dove].append([*q[0], round(parte[0][2], 1)] if coda == "_poi" else [c for v in q for c in v])
    for k in ("gronde", "piedi", "divisori", "corpi"):                      # sul bordo di due fogli c'è tutto due volte
        out[k] = [list(t) for t in dict.fromkeys(map(tuple, out[k]))]
    json.dump(out, open(file, "w", encoding="utf-8"), separators=(",", ":"))
    print(f"  {nome}: fogli {' '.join(out['fogli'])}, {len(out['gronde'])} gronde, {len(out['divisori'])} muri divisori")
    return out


def curve(nome, paese, cos0, passo=8.0):
    """Curve di livello della carta attorno a un paese: [x, y, quota] in metri dal centro, un punto ogni 'passo' metri."""
    mezzo = zona.mezzo(paese) + 40
    out = {}
    for e in carta(nome, paese, cos0)["fogli"]:
        zip_e = scarica(f"download/CTR/SHP/{e[:3]}/{e}_ctr.zip", os.path.join(CACHE, "fogli", e + "_ctr.zip"))
        for parti, codice in leggi_shp(zipfile.ZipFile(zip_e), "_lin") if zip_e else ():
            for parte in parti if codice.startswith(CURVE) else ():
                q = []
                for x, y, z in parte:
                    lon, lat = da_utm(x, y)
                    q.append(((lon - paese["centerLon"]) * 111320 * cos0, (lat - paese["centerLat"]) * 110574, z))
                avanzo = 0.0
                for a, b in zip(q, q[1:]):
                    lungo = math.dist(a[:2], b[:2])
                    while avanzo < lungo:
                        x, y, z = (m + (n - m) * avanzo / lungo for m, n in zip(a, b))
                        if max(abs(x), abs(y)) < mezzo:
                            out[round(x, 1), round(y, 1), round(z, 1)] = 1      # sul bordo di due fogli c'è tutto due volte
                        avanzo += passo
                    avanzo -= lungo
    json.dump([list(p) for p in out], open(os.path.join(CACHE, nome + "_curve.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(f"  {nome}: {len(out)} punti sulle curve di livello")


# ---------------------------------------------------------------------------------------------- tagliare le sagome

def coppie(p):
    return [(p[i], p[i + 1]) for i in range(0, len(p) - 1, 2)]


def area(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2


def sul_lato(q, a, b):
    """(distanza, frazione) del punto q dal segmento ab."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / l2))
    return math.hypot(q[0] - a[0] - dx * t, q[1] - a[1] - dy * t), t


def attacco(q, g):
    """(distanza, lato, frazione) del punto del giro più vicino a q."""
    return min((*sul_lato(q, g[i], g[(i + 1) % len(g)]), i) for i in range(len(g)))


def distanze(punti, giro):
    """Distanza dal giro di ognuno dei punti, tutti insieme."""
    if not len(punti):
        return np.zeros(0)
    q, a = np.asarray(punti, float)[:, None, :2], np.asarray(giro, float)[None]
    v = np.roll(a, -1, axis=1) - a
    t = np.clip(((q - a) * v).sum(2) / np.maximum((v * v).sum(2), 1e-9), 0, 1)
    return np.sqrt(((q - a - v * t[..., None]) ** 2).sum(2).min(1))


def dentro_tutti(punti, giro):
    """dentro() per tanti punti insieme."""
    if not len(punti):
        return np.zeros(0, bool)
    q, b = np.asarray(punti, float)[:, None, :2], np.asarray(giro, float)[None]
    a = np.roll(b, 1, axis=1)
    x, y, dy = q[..., 0], q[..., 1], a[..., 1] - b[..., 1]
    taglia = (b[..., 1] > y) != (a[..., 1] > y)
    return (taglia & (x < (a[..., 0] - b[..., 0]) * (y - b[..., 1]) / np.where(dy == 0, 1, dy) + b[..., 0])).sum(1) % 2 == 1


def semplice(giro):
    """Vero se nessun lato ne attraversa un altro (dopo l'arrotondamento un taglio radente può farlo)."""
    a = np.asarray(giro, float)
    b = np.roll(a, -1, axis=0)
    lato = lambda p: (b[:, None, 0] - a[:, None, 0]) * (p[None, :, 1] - a[:, None, 1]) - (b[:, None, 1] - a[:, None, 1]) * (p[None, :, 0] - a[:, None, 0])
    da_parti_opposte = lato(a) * lato(b) < -1e-9
    return not (da_parti_opposte & da_parti_opposte.T).any()


def spezza(giro, muri, linea, negozi=()):
    """Divide il giro (aperto) lungo una linea che va da bordo a bordo. muri[i] = il lato i è già un muro fra due case;
    negozi = punti delle vetrine, dove il taglio non può arrivare. Ritorna due (giro, muri), o None se la linea non lo divide davvero."""
    (d0, t0, i0), (d1, t1, i1) = attacco(linea[0], giro), attacco(linea[-1], giro)
    if max(d0, d1) > ATTACCO:
        return None
    n = len(giro)

    def sul_giro(i, t):
        a, b = giro[i], giro[(i + 1) % n]
        return (round(a[0] + (b[0] - a[0]) * t, 1), round(a[1] + (b[1] - a[1]) * t, 1))

    p0, p1 = sul_giro(i0, t0), sul_giro(i1, t1)
    if any(math.dist(n, p) < 2.2 for n in negozi for p in (p0, p1)):
        return None
    dentro_linea = [(round(x, 1), round(y, 1)) for x, y in linea[1:-1]]

    def pezzo(pa, ia, ta, pb, ib, tb, mezzo):
        """Da pa lungo il giro fino a pb, poi indietro lungo la linea."""
        g, m, i = [pa], [muri[ia]], ia
        if not (ia == ib and tb >= ta):
            while True:
                i = (i + 1) % n
                g.append(giro[i])
                m.append(muri[i])
                if i == ib:
                    break
        g.append(pb)
        m.append(True)
        for v in mezzo:
            g.append(v)
            m.append(True)
        k = [j for j in range(len(g)) if math.dist(g[j], g[(j + 1) % len(g)]) > 0.15]      # via i punti doppi
        return [g[j] for j in k], [m[j] for j in k]

    uno = pezzo(p0, i0, t0, p1, i1, t1, dentro_linea[::-1])
    due = pezzo(p1, i1, t1, p0, i0, t0, dentro_linea)
    segno = area(giro)
    for g, _ in (uno, due):
        if len(g) < 3 or area(g) * segno <= 0 or abs(area(g)) < AREA_MINIMA:
            return None
    if abs(area(uno[0]) + area(due[0]) - segno) > 0.02 * abs(segno) + 1:                   # la linea usciva dalla sagoma
        return None
    return uno, due


def interne(giro, linee):
    """I divisori che stanno dentro il giro (non quelli che ne ricalcano il bordo)."""
    mezzi = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for l in linee for a, b in zip(l, l[1:])]
    ok, lontani, out, k = dentro_tutti(mezzi, giro), distanze(mezzi, giro) > 0.25, [], 0
    for l in linee:
        n = len(l) - 1
        if ok[k:k + n].all() and lontani[k:k + n].any():
            out.append(l)
        k += n
    return out


def divisorio(giro, linee):
    """Tutte le linee da bordo a bordo fatte coi muri divisori (anche mettendone insieme più d'uno)."""
    estremi = [q for l in linee for q in (l[0], l[-1])]
    toccano = dict(zip(estremi, distanze(estremi, giro) <= ATTACCO))
    bordo, capi = toccano.get, {}
    for l in linee:
        for v in (l, l[::-1]):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    capi.setdefault((round(v[0][0]) + i, round(v[0][1]) + j), []).append(v)
    fatte = set()
    for l in linee:
        for via in (l, l[::-1]):
            if not bordo(via[0]):
                continue
            coda, visti = collections.deque([(via, 1)]), {via[0], via[-1]}
            while coda:                                       # si allunga finché non tocca il bordo dall'altra parte
                fin_qui, pezzi = coda.popleft()
                if bordo(fin_qui[-1]):
                    if (fin_qui[-1], fin_qui[0], pezzi) not in fatte:                      # la stessa letta al contrario
                        fatte.add((fin_qui[0], fin_qui[-1], pezzi))
                        yield fin_qui
                    continue
                for v in capi.get((round(fin_qui[-1][0]), round(fin_qui[-1][1])), ()) if pezzi < 10 else ():
                    if v[-1] not in visti and math.dist(v[0], fin_qui[-1]) < 0.35:
                        visti.add(v[-1])
                        coda.append((fin_qui + v[1:], pezzi + 1))


def strozzatura(giro, muri, a, b, negozi=()):
    """Dove la carta segna due altezze (nei punti a e b) senza un muro in mezzo: il taglio dritto più corto che li separa,
    meglio se parallelo ai muri."""
    n = len(giro)
    lungo = max(range(n), key=lambda i: math.dist(giro[i], giro[(i + 1) % n]))
    base = math.atan2(giro[(lungo + 1) % n][1] - giro[lungo][1], giro[(lungo + 1) % n][0] - giro[lungo][0])
    prove = []
    for k in range(12):
        ang = base + math.pi * k / 12
        d = (math.cos(ang), math.sin(ang))
        for f in range(1, 12):
            c = (a[0] + (b[0] - a[0]) * f / 12, a[1] + (b[1] - a[1]) * f / 12)
            ts = []
            for i in range(n):
                p, q = giro[i], giro[(i + 1) % n]
                sp, sq = d[0] * (p[1] - c[1]) - d[1] * (p[0] - c[0]), d[0] * (q[1] - c[1]) - d[1] * (q[0] - c[0])
                if (sp > 0) != (sq > 0):
                    t = sp / (sp - sq)
                    ts.append((p[0] + (q[0] - p[0]) * t - c[0]) * d[0] + (p[1] + (q[1] - p[1]) * t - c[1]) * d[1])
            ts.sort()
            for t0, t1 in zip(ts[::2], ts[1::2]):
                prove.append(((t1 - t0) * (1.0 if k % 6 == 0 else 1.35), k, f,
                              [(c[0] + d[0] * t0, c[1] + d[1] * t0), (c[0] + d[0] * t1, c[1] + d[1] * t1)]))
    for _, _, _, linea in sorted(prove, key=lambda q: q[:3]):
        due = spezza(giro, muri, linea, negozi)
        if due and dentro(a, due[0][0]) != dentro(a, due[1][0]) and dentro(a, due[0][0]) == dentro(b, due[1][0]) \
                and semplice(due[0][0]) and semplice(due[1][0]):
            return due
    return None


def corpi_di(giro, muri, linee, gronde, negozi=()):
    """Divide una sagoma nei suoi corpi di altezza diversa: [(giro, muri, [gronde dentro])]."""
    x0, x1, y0, y1 = min(p[0] for p in giro), max(p[0] for p in giro), min(p[1] for p in giro), max(p[1] for p in giro)
    linee = [l for l in linee if any(x0 - 1 < x < x1 + 1 and y0 - 1 < y < y1 + 1 for x, y in l)]
    def scarto(v):
        m = sum(v) / len(v) if v else 0
        return sum((x - m) ** 2 for x in v)

    pronti, da_fare = [], [(giro, muri, [q for q in gronde if dentro(q, giro)], linee)]
    while da_fare:
        g, m, qui, linee = da_fare.pop()
        a, b = (min(qui, key=lambda q: q[2]), max(qui, key=lambda q: q[2])) if qui else (None, None)
        due = None
        if qui and b[2] - a[2] > DISTINTE:
            # prima i muri più vicini alla via fra la gronda più bassa e la più alta: quello giusto la taglia
            linee = sorted(interne(g, linee), key=lambda l: sul_lato(l[len(l) // 2], a, b)[0])
            meglio, tutto = 0.05, scarto([q[2] for q in qui])
            for l in itertools.islice(divisorio(g, linee), PROVE):          # il muro che separa meglio le altezze
                r = spezza(g, m, l, negozi)
                if not r:
                    continue
                uno = [q for q in qui if dentro(q, r[0][0])]
                resto = [q for q in qui if q not in uno]
                guadagno = tutto - scarto([q[2] for q in uno]) - scarto([q[2] for q in resto]) if uno and resto else 0
                if guadagno > meglio and semplice(r[0][0]) and semplice(r[1][0]):
                    meglio, due = guadagno, r
            due = due or strozzatura(g, m, a, b, negozi)
        if due:
            for h, n in due:
                da_fare.append((h, n, [q for q in qui if dentro(q, h)], linee))
        else:
            pronti.append((g, m, qui))
    return pronti


# ---------------------------------------------------------------------------------------------- un paese

class Riquadri:
    """Punti o sagome divisi in quadrati da 40 m, per cercare solo vicino."""
    L = 40.0

    def __init__(self, cose, punti):
        self.q = {}
        for c in cose:
            p = punti(c)
            for i in range(int(min(v[0] for v in p) // self.L), int(max(v[0] for v in p) // self.L) + 1):
                for j in range(int(min(v[1] for v in p) // self.L), int(max(v[1] for v in p) // self.L) + 1):
                    self.q.setdefault((i, j), []).append(c)

    def vicino(self, p, m=1.0):
        visti, out = set(), []
        for i in range(int((min(v[0] for v in p) - m) // self.L), int((max(v[0] for v in p) + m) // self.L) + 1):
            for j in range(int((min(v[1] for v in p) - m) // self.L), int((max(v[1] for v in p) + m) // self.L) + 1):
                for c in self.q.get((i, j), ()):
                    if id(c) not in visti:
                        visti.add(id(c))
                        out.append(c)
        return out


def posto(p, cos0, paese):
    """Un luogo del paese in metri dal centro."""
    o = p.get("offset") or {}
    x, y = o.get("x", 0), o.get("y", 0)
    if p.get("lat"):
        x += (p["lon"] - paese["centerLon"]) * 111320 * cos0
        y += (p["lat"] - paese["centerLat"]) * 110574
    return x, y


def sgomberi(nome, mondo, cos0, paese):
    """Luoghi con modello e zone tenute libere dal gioco (IsInsidePoiClearance): [(x, y, raggio)]."""
    modelli = {f.split(".")[0] for f in os.listdir(os.path.join(RES, "Landmarks")) if not f.endswith(".meta")}
    out = []
    for p in mondo["pois"]:
        if p.get("town") != nome or not (p.get("clearRadius") or p.get("clearArea") or p.get("scavo") or p.get("modello", p["id"]) in modelli):
            continue
        out.append((*posto(p, cos0, paese), p.get("clearRadius") or 0))
    return out


def capanno(b, a):
    """Come OsmTownBuilder.Capanno: tipi piccoli e stanzini senza altezza, che il gioco fa già a un piano."""
    return not b.get("height") and not b.get("levels") and (b["kind"] in CAPANNI or a < 25 and b["kind"] in ("yes", "dbt", "residential"))


def elabora(nome, mondo, cos0, mancanti=False):
    file = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(file, encoding="utf-8"))
    c = carta(nome, d, cos0)
    if not c["gronde"]:
        raise SystemExit(f"{nome}: nella carta non c'è nessuna gronda")
    gronde = Riquadri([tuple(g) for g in c["gronde"]], lambda g: [g])
    isolati = [coppie(p) for p in c["corpi"]]
    terra = [tuple(p) for p in c["piedi"]]                      # quote del terreno: i piedi della carta e le sagome del DBT
    for f in json.load(open(os.path.join(QUI, "dbt_cache", nome + ".json"), encoding="utf-8")):
        giri = [[((a - d["centerLon"]) * 111320 * cos0, (b - d["centerLat"]) * 110574, z) for a, b, z in r] for r in f["rings"]]
        terra += [p for r in giri for p in r]
        isolati += [[p[:2] for p in r] for r in giri[:1]]             # a qualche foglio mancano le sagome (526033, 537094): sono le stesse
    terra = Riquadri(terra, lambda g: [g])
    linee = Riquadri([coppie(l) for l in c["divisori"]], lambda l: l)

    # ogni gronda ha il suo piede, dentro la stessa sagoma della carta: si accoppiano dal più vicino
    piedi = Riquadri([tuple(p) for p in c["piedi"]], lambda g: [g])
    media = lambda v: tuple(sum(q[k] for q in v) / len(v) for k in range(len(v[0])))
    sagome, misurate, cima, fatti = [], {}, {}, {}
    for g in isolati:
        g = g[:-1] if g[0] == g[-1] else g
        if len(g) < 3 or abs(area(g)) <= 4:
            continue
        sopra_, sotto = ([q for q, si in zip(v, dentro_tutti(v, g)) if si] for v in (gronde.vicino(g), piedi.vicino(g)))
        sopra_ = [q for q in sopra_ if q not in misurate]
        if not sopra_:
            continue
        sagome.append(g)
        presi = set()
        for _, v, w in sorted((math.dist(v[:2], w[:2]), v, w) for v in sopra_ for w in sotto):
            if v not in misurate and w not in presi:
                misurate[v] = v[2] - w[2]
                presi.add(w)
        for v in sopra_ if sotto else ():
            misurate.setdefault(v, v[2] - min(sotto, key=lambda w: math.dist(v[:2], w[:2]))[2])
        alta = max((v for v in sopra_ if misurate.get(v, 99) <= CONDOMINIO), key=lambda v: misurate[v], default=None)
        for v in sopra_:
            cima[v] = alta if alta and misurate.get(v, 99) <= CONDOMINIO else v
    sagome = Riquadri(sagome, lambda k: k)

    def corpo_in(q):
        """(gronda, altezza) del corpo della carta sotto un punto. Serve agli edifici di OSM disegnati in altro modo."""
        for g in sagome.vicino([q], 0):
            if dentro(q, g):
                if id(g) not in fatti:
                    fatti[id(g)] = corpi_di(g, [False] * len(g), linee.vicino(g), gronde.vicino(g))
                for p, _, qui in fatti[id(g)]:
                    qui = [(v[2], misurate[v]) for v in qui if v in misurate]
                    if qui and dentro(q, p):
                        return media(qui)
        return None

    def gronda_di(g, qui, dbt):
        """(quota del tetto, altezza): le gronde dentro il pezzo; se no quella del corpo della carta che lo copre di più."""
        qui = [q for q in qui if q in misurate]
        cx, cy = sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)
        fidata = dbt and abs(area(g)) > 400 and next((f for f in FIDATE.get(nome, ()) if math.dist((cx, cy), f[:2]) < f[2]), None)
        if fidata and not qui:
            qui = [min((q for q in gronde.vicino([fidata[:2]], fidata[2]) if q in misurate and math.dist(q[:2], fidata[:2]) < fidata[2]),
                       key=lambda q: misurate[q])]
        if qui and not fidata and abs(area(g)) > RADO * len(qui) and zona.norma(d, cx, cy) < 0.6:
            if any(dentro(p, g) for p in PROPRIE.get(nome, ())):
                attorno = [q for q in gronde.vicino(g, 10) if q in misurate]
                qui = [max((q for q, m in zip(attorno, distanze(attorno, g)) if m < 10 or dentro(q, g)), key=lambda q: misurate[q])]
            else:
                qui = [cima[q] for q in qui]
        qui = [(q[2], misurate[q]) for q in qui]
        if qui:
            return media(qui)
        voti, prove = {}, griglia(g, 8)
        for q in prove:
            k = corpo_in(q)
            if k:
                voti[k] = voti.get(k, 0) + 1
        z = max(voti, key=voti.get) if voti else None
        return z if z is not None and voti[z] > 0.35 * len(prove) else None

    def orfana(g):
        """La carta segna un tetto qui, ma fuori dalle sue sagome (o senza il piede): il piede è quello più vicino, a pochi passi."""
        sole = []
        for q in gronde.vicino(g, 0):
            if q not in misurate and dentro(q, g):
                w = min((w for w in piedi.vicino([q], ORFANE) if math.dist(q[:2], w[:2]) < ORFANE), key=lambda w: math.dist(q[:2], w[:2]), default=None)
                if w and ALTEZZA_MIN <= q[2] - w[2] <= CONDOMINIO:
                    sole.append((q[2], q[2] - w[2]))
        # una casetta alta come un palazzo: è la gronda di quello accanto
        return media(sole) if sole and max(sole)[0] - min(sole)[0] <= DISTINTE and (abs(area(g)) > 45 or max(sole)[1] < 7) else None

    def sopra(g, z, h):
        """Altezza dal terreno più alto attorno (il gioco posa la casa lì), mai sotto un piano."""
        prove = terra.vicino(g, 3)
        vicini = [t[2] for t, si, d in zip(prove, dentro_tutti(prove, g), distanze(prove, g)) if si or d < 2.0]
        return round(max(z - max(vicini), min(h, 3.0)), 1) if vicini else h

    liberi = sgomberi(nome, mondo, cos0, d)
    tutti = mondo["pois"] + json.load(open(os.path.join(RES, "negozi.json"), encoding="utf-8"))["pois"]
    negozi = Riquadri([posto(p, cos0, d) for p in tutti if p.get("town") == nome and p.get("landmark") == "negozio"], lambda q: [q])
    def aperto(b):
        g = coppie(b["points"])
        return g[:-1] if len(g) > 3 and g[0] == g[-1] else g

    osm = Riquadri([g for g in (aperto(b) for b in d["buildings"] if b["kind"] != "dbt") if len(g) >= 3], lambda g: g)

    def doppia(b, g):
        """Una sagoma del DBT già coperta da edifici di OpenStreetMap: ne resta fuori poco, se no si aprirebbe un buco."""
        prove = griglia(g, 10) if b["kind"] == "dbt" and len(g) >= 3 else []
        coperte = np.zeros(len(prove), bool)
        for v in osm.vicino(g, 0) if prove else ():
            coperte |= dentro_tutti(prove, v)
        return len(prove) > 0 and coperte.mean() > 0.6 and (1 - coperte.mean()) * abs(area(g)) < 60

    out, conto = [], {"altezze": 0, "divisi": 0, "pezzi": 0, "doppie": 0}
    prima = dopo = superficie = 0.0

    def misura(n, p, z, bottega):
        """Scrive in n le misure del pezzo p: z = (quota del tetto, altezza)."""
        minima = BOTTEGA if bottega else ALTEZZA_MIN
        n["height"], n["gronda"] = round(max(minima, min(ALTEZZA_MAX, z[1])), 1), round(z[0], 1)
        s = max(minima, sopra(p, z[0], n["height"]))
        n.pop("sopra", None)
        if abs(s - n["height"]) >= 0.5:
            n["sopra"] = s
        conto["altezze"] += 1
    for b in d["buildings"]:
        g = coppie(b["points"])
        chiuso = len(g) > 3 and g[0] == g[-1]
        g = g[:-1] if chiuso else g
        if len(g) < 3 or b["kind"] in SPECIALI or b["kind"] == "procedurale" or any(dentro(l, g) for l in liberi):
            out.append(b)
            continue
        if mancanti:
            z = orfana(g) if "gronda" not in b and gronda_di(g, [q for q in gronde.vicino(g) if dentro(q, g)], b["kind"] == "dbt") is None else None
            n = dict(b)
            if z and not capanno(b, abs(area(g))):
                misura(n, g, z, any(attacco(q, g)[0] < 0.6 for q in negozi.vicino(g)))
            out.append(n)
            continue
        if doppia(b, g):
            conto["doppie"] += 1
            continue
        muri = [i in b.get("comuni", ()) for i in range(len(g))]
        centro = (sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g))
        vetrine = [q for q in negozi.vicino(g) if attacco(q, g)[0] < 0.6]
        pezzi = corpi_di(g, muri, linee.vicino(g), gronde.vicino(g), vetrine)
        # pezzi della stessa altezza non servono a niente: si divide solo se cambia qualcosa
        quote = [gronda_di(p[0], p[2], b["kind"] == "dbt") for p in pezzi]
        note = [z for z in quote if z is not None]
        sgombro = any(math.dist(centro, l[:2]) < l[2] for l in liberi) or any(
            math.dist((sum(v[0] for v in p[0]) / len(p[0]), sum(v[1] for v in p[0]) / len(p[0])), l[:2]) < l[2] for p in pezzi for l in liberi)
        if len(pezzi) > 1 and (not note or max(note)[0] - min(note)[0] <= DISTINTE or sgombro):
            pezzi, quote = [(g, muri, [])], [media(note) if note else None]
        conto["divisi"] += len(pezzi) > 1
        conto["pezzi"] += len(pezzi) if len(pezzi) > 1 else 0
        for (p, m, _), z in zip(pezzi, quote):
            if len(pezzi) > 1 and doppia(b, p):
                conto["doppie"] += 1
                continue
            n = dict(b)
            if len(pezzi) > 1:
                if z is None:                                               # la carta non dice niente: come il vicino più basso
                    z = min(note)
                if g[0] in p:                                               # terrapieni.json riconosce le case dal primo punto
                    k = p.index(g[0])
                    p, m = p[k:] + p[:k], m[k:] + m[:k]
                n["points"] = [round(v, 1) for q in (p + [p[0]] if chiuso else p) for v in q]
                n.pop("comuni", None)
                if any(m):
                    n["comuni"] = [i for i, x in enumerate(m) if x]
            if z is None and not capanno(b, abs(area(p))):
                z = orfana(p)
            if z:
                misura(n, p, z, any(attacco(q, p)[0] < 0.6 for q in vetrine))
                if b.get("height"):
                    a = abs(area(p))
                    prima, dopo, superficie = prima + a * b["height"], dopo + a * n["height"], superficie + a
            out.append(n)
    d["buildings"] = out
    json.dump(d, open(file, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    media = f", altezza media {prima / superficie:.1f} -> {dopo / superficie:.1f} m" if superficie else ""
    print(f"  {nome}: {conto['altezze']}/{len(out)} altezze dalla carta, {conto['divisi']} isolati divisi in {conto['pezzi']} corpi, "
          f"{conto['doppie']} sagome doppie tolte{media}")


def _verifica():
    q = [(0, 0), (20, 0), (20, 10), (0, 10)]
    falsi = [False] * 4
    uno, due = spezza(q, falsi, [(8, 0.3), (8, 5), (8, 10)])
    assert {abs(area(uno[0])), abs(area(due[0]))} == {80.0, 120.0} and sum(uno[1]) == 2 and sum(due[1]) == 2, (uno, due)
    prove = [(5, 5), (25, 5), (1, 1), (19.5, 9), (-3, 2)]
    assert list(dentro_tutti(prove, q)) == [dentro(p, q) for p in prove]
    assert all(abs(d - attacco(p, q)[0]) < 1e-9 for d, p in zip(distanze(prove, q), prove))
    assert spezza(q, falsi, [(8, 0), (8, 10)], [(9, 0)]) is None and spezza(q, falsi, [(8, 0), (8, 10)], [(14, 0)])
    assert semplice(q) and semplice(q[::-1]) and not semplice([(0, 0), (10, 10), (10, 0), (0, 10)])
    assert spezza(q, falsi, [(0, 5), (0, 6)]) is None and spezza(q, falsi, [(8, 0), (8, 5)]) is None
    # tre muri che si incontrano a T, poi due altezze senza muro in mezzo
    t = corpi_di(q, falsi, [[(10, 0), (10, 5)], [(10, 5), (10, 10)], [(10, 5), (20, 5)]], [(5, 5, 10.0), (15, 2, 4.0), (15, 8, 7.0)])
    assert sorted(abs(area(p[0])) for p in t) == [50.0, 50.0, 100.0] and all(len(p[2]) == 1 for p in t), t
    assert len(corpi_di(q, falsi, [[(10, 0), (10, 10)]], [(5, 5, 10.0), (15, 5, 9.0)])) == 1        # stessa altezza: niente taglio
    collo = [(0, 0), (10, 0), (10, 4), (16, 4), (16, 0), (26, 0), (26, 10), (16, 10), (16, 6), (10, 6), (10, 10), (0, 10)]
    t = corpi_di(collo, [False] * 12, [], [(5, 5, 10.0), (21, 5, 4.0)])
    assert len(t) == 2 and all(sum(p[1]) == 1 for p in t) and abs(sum(abs(area(p[0])) for p in t) - 212) < 0.5, t
    lon, lat = da_utm(794638.527, 4451425.920)
    assert abs(lon - 18.4613) < 0.01 and abs(lat - 40.163) < 0.02, (lon, lat)


def main(argv):
    _verifica()
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
    nomi = [a for a in argv if not a.startswith("--")]
    if "--tutti" in argv:
        nomi = sorted(f[:-5] for f in os.listdir(os.path.join(RES, "towns")) if f.endswith(".json"))
    for n in nomi:
        if "--curve" in argv:
            curve(n, json.load(open(os.path.join(RES, "towns", n + ".json"), encoding="utf-8")), cos0)
        elif "--scarica" in argv:
            carta(n, json.load(open(os.path.join(RES, "towns", n + ".json"), encoding="utf-8")), cos0)
        else:
            elabora(n, mondo, cos0, "--mancanti" in argv)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
