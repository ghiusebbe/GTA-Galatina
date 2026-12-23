#!/usr/bin/env python3
"""
Viabilità e segnaletica vere da OpenStreetMap nei file towns/<paese>.json.

    python3 Tools/viabilita.py [<paese>...]                         # senza paesi: tutti (rifà anche i semafori)
    python3 Tools/viabilita.py --mappa <cartella> [<paese>...]      # disegna sensi unici, ZTL e cartelli (pillow)

Legge Tools/osm_cache/<paese>.osm (osm_download.py --town). Da rilanciare dopo osm_to_salento.py e dettagli_citta.py.
  ways[].senso    1 = senso unico nel verso dei punti, -1 = al contrario      ways[].limite  km/h, solo se segnato
  ways[].ztl      1 = zona a traffico limitato, 2 = vietata a tutti            ways[].sosta   1 = divieto di sosta
  ways[].fondo    1 = asfalto, 2 = chianche o cubetti (OSM surface; dove manca, il colore della foto aerea di fondi_aerea.py e
                  poi fondi_vicini()); senza: decide il gioco
  svolte          [da x, y, incrocio x, y, a x, y, ...]: svolte vietate
  segnali         [{k: tipo, p: [x, y, gradi, larghezza, alto, ...]}]: punto sull'asse della via, verso di chi legge il
                  cartello (bussola), larghezza della via (negativa = senso unico), altezza del centro sul palo. Ci sono anche le "strisce" pedonali
Poi Tools/segnali_minori.py aggiunge tutto il resto: frecce e scritte sull'asfalto, direzioni, nomi delle vie, parcheggi...
Veri da OSM: sensi unici (e quindi divieto d'accesso e senso unico), rotatorie, limiti, ZTL, svolte, sosta, strisce, fermate,
stop e precedenze dove OSM li segna. Dedotti: gli stop e le precedenze che OSM non segna, dove una via minore entra in una
strada principale senza semaforo.
"""
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import segnali_minori  # noqa: E402
import semafori as sem  # noqa: E402
import zona  # noqa: E402
from segnali_minori import alto_segno  # noqa: E402
from semafori import QUI, RES, aggancia, carica, contromano, incroci_vicini, lungo, prio, rete  # noqa: E402

LIMITI, ALTEZZE = (20, 30, 40, 60, 70, 80, 90), (23, 28, 30, 35, 40)
FONDI = {**dict.fromkeys(("asphalt", "concrete", "concrete:plates", "concrete:lanes", "chipseal"), 1),
         **dict.fromkeys(("paving_stones", "sett", "cobblestone", "cobblestone:flattened", "unhewn_cobblestone"), 2)}     # "paved" non dice con che cosa
with open(os.path.join(QUI, "sorgenti", "fondi_aerea.json"), encoding="utf-8") as _f:      # Tools/fondi_aerea.py
    FONDI_AEREA = json.load(_f)
NON_PER_TUTTI = {"private", "permit", "destination", "delivery", "permissive"}


def attributi(t):
    """Dai tag di OSM a quello che serve: senso (nel verso dei punti OSM), limite, ztl, sosta, camion, altezza, rotonda."""
    a = {}
    giro = t.get("junction") in ("roundabout", "circular")
    if t.get("oneway") in ("yes", "true", "1") or (giro and t.get("oneway") != "no"):
        a["senso"] = 1
    elif t.get("oneway") == "-1":
        a["senso"] = -1
    if giro:
        a["giro"] = 1
    v = t.get("maxspeed", "").split(" ")[0]
    if v.isdigit():
        a["limite"] = int(v)
    accesso = t.get("motor_vehicle") or t.get("vehicle") or t.get("access")
    condiz = t.get("motor_vehicle:conditional", "")
    if accesso == "no" and not condiz:
        a["ztl"] = 2
    elif accesso in NON_PER_TUTTI or condiz.startswith("no @") and ("-" in condiz and "14:00" not in condiz):
        a["ztl"] = 1
    if any(t.get(k) in ("no", "no_parking", "no_stopping") for k in ("parking:both", "parking:right", "parking:left", "parking:lane:both")):
        a["sosta"] = 1
    if t.get("surface") in FONDI:
        a["fondo"] = FONDI[t["surface"]]
    if t.get("hgv") == "no":
        a["camion"] = 1
    if t.get("overtaking") == "no":
        a["sorpasso"] = 1
    try:
        h = float(t.get("maxheight", "").replace("m", "")) * 10
        a["altezza"] = min(ALTEZZE, key=lambda x: abs(x - h))
    except ValueError:
        pass
    return a


def abbina(ways, osm_ways):
    """Per ogni via del gioco gli attributi della via OSM che le sta sotto (senso girato nel verso dei punti del gioco)."""
    griglia = {}
    for k, (tag, pts) in enumerate(osm_ways):
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            for i in range(int(L // 15) + 1):
                t = min(1, (i + 0.5) * 15 / L) if L > 0 else 0
                griglia.setdefault((int((a[0] + (b[0] - a[0]) * t) // 25), int((a[1] + (b[1] - a[1]) * t) // 25)), set()).add((k, a, b))
    fuori = []
    for w in ways:
        p = list(zip(w["points"][::2], w["points"][1::2]))
        voti = {}
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b)
            if L < 0.2:
                continue
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            for gx in (-1, 0, 1):
                for gy in (-1, 0, 1):
                    for k, c, d in griglia.get((int(m[0] // 25) + gx, int(m[1] // 25) + gy), ()):
                        M = math.dist(c, d)
                        if M < 0.2:
                            continue
                        ux, uy = (d[0] - c[0]) / M, (d[1] - c[1]) / M
                        cos = ((b[0] - a[0]) * ux + (b[1] - a[1]) * uy) / L
                        t = (m[0] - c[0]) * ux + (m[1] - c[1]) * uy
                        if abs(cos) > 0.97 and -0.5 <= t <= M + 0.5 and abs((m[0] - c[0]) * uy - (m[1] - c[1]) * ux) < 1.0:
                            voti[(k, 1 if cos > 0 else -1)] = voti.get((k, 1 if cos > 0 else -1), 0) + L
        if not voti:
            fuori.append({})
            continue
        k, verso = max(voti, key=voti.get)
        a = attributi(osm_ways[k][0])
        if "senso" in a:
            a["senso"] *= verso
        fuori.append(a)
    return fuori


def fondi_vicini(d, fondi):
    """Nel centro storico il gioco lastrica le vie di cui non si sa il fondo. Una via così, in mezzo a vie asfaltate, è asfaltata
    anche lei: decidono le cinque vie più vicine di cui si sa il fondo, contando meno quelle lontane. Le strade di scorrimento
    asfaltate non votano (passano in mezzo anche ai quartieri a chianche). Provato sulle vie che OSM segna: 98 su 100 giuste.
    Nelle città vecchie intere (i lobi: Gallipoli) valgono solo i dati veri."""
    vecchia = [] if d.get("moderno") or d.get("lobiModerni") else zona.lobi(d)
    vie = []
    for w, f in zip(d["ways"], fondi):
        if w["kind"] in ("rail", "track") or (f == 1 and w["kind"] in ("primary", "secondary", "tertiary")):
            continue
        p = list(zip(w["points"][::2], w["points"][1::2]))
        m = p[len(p) // 2] if len(p) > 2 else ((p[0][0] + p[-1][0]) / 2, (p[0][1] + p[-1][1]) / 2)
        vie.append((w, f, m))
    for w, f, m in vie:
        if f or w["kind"] not in ("residential", "unclassified", "service") or zona.norma(d, *m) >= 0.45 or \
                any(math.dist(m, (x, y)) < r for x, y, r in vecchia):
            continue
        voti = sorted((math.dist(m, q), g) for v, g, q in vie if g and not (w["name"] and v["name"] == w["name"]))[:5]
        peso = sum(math.exp(-a / 50) for a, _ in voti)
        pietra = sum(math.exp(-a / 50) for a, g in voti if g == 2)
        if any(g == 1 and v["name"] == w["name"] and math.dist(m, q) < 150 for v, g, q in vie if w["name"]) or \
                (peso > 0.5 and (pietra + 0.05) / (peso + 0.1) < 0.25):
            w["fondo"] = 1


class Cartelli:
    def __init__(self):
        self.p = {}             # tipo -> lista piatta
        self.pali = []

    def metti(self, tipo, punto, verso, larga, unico=False, quanti=3, solo=False):
        """Cartello a destra di chi va verso 'verso'; se lì c'è già un palo ci si attacca sopra (al massimo in 'quanti').
        solo = pannelli di direzione: vogliono un palo loro."""
        a = round(math.degrees(math.atan2(verso[0], verso[1]))) % 360
        sotto = 2.2
        palo = (punto[0] + verso[1] * larga / 2, punto[1] - verso[0] * larga / 2)
        for q in self.pali:
            if math.dist(q["palo"], palo) < 2.5 and abs((q["a"] - a + 180) % 360 - 180) < 35 and q["solo"] == solo:
                if tipo in ("paese", "fine_paese") and tipo not in q["tipi"]:       # vuole due pali suoi: 4 m più avanti
                    return self.metti(tipo, (punto[0] + verso[0] * 4, punto[1] + verso[1] * 4), verso, larga, unico, quanti, solo)
                if tipo in q["tipi"] or len(q["tipi"]) >= quanti or "paese" in q["tipi"] or "fine_paese" in q["tipi"]:
                    return
                sotto, punto, a, larga, unico = 2.22 + sum(alto_segno(t) + 0.02 for t in q["tipi"]), q["punto"], q["a"], q["larga"], q["unico"]
                q["tipi"].append(tipo)
                break
        else:
            self.pali.append({"palo": palo, "a": a, "tipi": [tipo], "punto": punto, "larga": larga, "unico": unico, "solo": solo})
        self.p.setdefault(tipo, []).extend([round(punto[0], 1), round(punto[1], 1), a, round(larga, 1) * (-1 if unico else 1), round(sotto + alto_segno(tipo) / 2, 2)])

    def esatto(self, tipo, punto, verso, alto):
        """Cartello con un palo proprio in quel punto (isole, rotatorie): larghezza 0. alto = centro del cartello."""
        self.p.setdefault(tipo, []).extend([round(punto[0], 2), round(punto[1], 2), round(math.degrees(math.atan2(verso[0], verso[1]))) % 360, 0, alto])

    def sotto(self, punto, a, tipo):
        """Pannello in più sul palo che ha un cartello in quel punto."""
        for q in self.pali:
            if math.dist(q["punto"], punto) < 0.2 and abs((math.degrees(a) - q["a"] + 180) % 360 - 180) < 2:
                self.metti(tipo, q["punto"], (math.sin(a), math.cos(a)), q["larga"], q["unico"])
                return


def segnaletica(d, att, nodi, svolte_osm, osm=None):
    """Cartelli e svolte vietate. att = attributi per via; nodi = [(tipo, (x, y), tag)]; svolte = [(tipo, da, incrocio, a)]"""
    ways = d["ways"]
    di = {id(w): a for w, a in zip(ways, att)}
    g, contro = rete(ways), contromano(ways)
    C = Cartelli()
    semaf = [(s["x"], s["y"]) for s in d.get("semafori", [])] + [tuple(s["bracci"][i:i + 2]) for s in d.get("semafori", []) for i in range(0, len(s["bracci"]), 6)]
    al_semaforo = lambda p, r=18: any(math.dist(p, s) < r for s in semaf)
    A = lambda w: di[id(w)]

    def mezza(v, n):
        return max([w["width"] for m, w in g[v] if m != n] or [4]) / 2

    def entra(v, n, w, tipo, piu=1.2):           # cartello per chi da v imbocca la via verso n
        p, u, _ = lungo(v, n, g, mezza(v, n) + piu)
        C.metti(tipo, p, (-u[0], -u[1]), w["width"])

    def arriva(v, n, w, tipo, piu=1.5, metri=None):   # cartello per chi arriva in v da n
        p, u, _ = lungo(v, n, g, max(mezza(v, n) + piu, metri or 0))
        C.metti(tipo, p, u, w["width"], w.get("senso"))

    def coseno(v, a, b):                          # 1 = b è la continuazione di a oltre v
        ax, ay, bx, by = v[0] - a[0], v[1] - a[1], b[0] - v[0], b[1] - v[1]
        return (ax * bx + ay * by) / (math.hypot(ax, ay) * math.hypot(bx, by) or 1)

    # --- strisce pedonali
    strisce = []
    for tipo, p, tag in nodi:
        if tipo != "crossing" or zona.fuori(d, *p) > 0 or tag.get("crossing") in ("unmarked", "no", "informal") or tag.get("crossing:markings") == "no":
            continue
        h = aggancia(p, g, 3.0)
        if h and all(math.dist(h[3], q[0]) > 2.5 for q in strisce):
            _, a, b, q = h
            w = next(x for n, x in g[a] if n == b)
            strisce.append((q, a, b, w))
            C.p.setdefault("strisce", []).extend([round(q[0], 1), round(q[1], 1), round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))) % 360, round(w["width"], 1), 0])

    linee = []                                    # (incrocio, vicino, via, tipo, metri): anche i semafori

    def linea(v, n, w, tipo, metri=None):         # stop e precedenza: se ci sono le strisce la linea sta prima
        m = max(mezza(v, n) + 1.5, metri or 0)
        for k in range(2, 14):
            p, _, resto = lungo(v, n, g, k)
            if resto > 0 and any(math.dist(p, q[0]) < 0.8 for q in strisce):
                m = max(m, k + 3.0)
        arriva(v, n, w, tipo, metri=m)
        linee.append((v, n, w, tipo, lungo(v, n, g, m)[2]))

    # --- svolte vietate
    svolte = []
    vertici = list(g)
    for tipo, da, via, a in svolte_osm:
        v = min(vertici, key=lambda q: math.dist(q, via), default=None)
        if v is None or math.dist(v, via) > 0.5 or len(g[v]) < 3:
            continue
        verso = lambda pts: min(g[v], key=lambda nw: -max([((q[0] - v[0]) * (nw[0][0] - v[0]) + (q[1] - v[1]) * (nw[0][1] - v[1])) /
                                                           (math.dist(q, v) * math.dist(nw[0], v) or 1) for q in pts] or [-1]))
        vicini = lambda pts: [pts[i + s] for i, q in enumerate(pts) if math.dist(q, v) < 0.5 for s in (-1, 1) if 0 <= i + s < len(pts)]
        vd, va = vicini(da), vicini(a)
        if len(vd) != 1 or len(va) != 1:
            continue
        (nd, wd), (na, _) = verso(vd), verso(va)
        if (nd, v) in contro:
            continue
        for n, _ in g[v]:
            if n != nd and ((n != na) if tipo.startswith("only") else (n == na)):
                svolte += [*nd, *v, *n]
        giri = A(wd).get("giro") or any(A(w).get("giro") for _, w in g[v])
        cart = {"only_straight_on": "obbligo_dritto", "only_right_turn": "obbligo_destra", "only_left_turn": "obbligo_sinistra",
                "no_right_turn": "vieta_destra", "no_left_turn": "vieta_sinistra", "no_u_turn": "vieta_inversione"}.get(tipo)
        if cart and not giri:
            arriva(v, nd, wd, cart, 3.0)

    # --- stop e precedenze segnati in OSM: (incrocio, vicino) -> tipo e distanza
    dati = {}
    for tipo, p, tag in nodi:
        if tipo not in ("stop", "give_way"):
            continue
        h = aggancia(p, g, 3.0)
        if not h or (h[3] in g and len(g[h[3]]) >= 3):
            continue
        for v, m in sorted(incroci_vicini(h[3], h[1], h[2], g, 35.0).items(), key=lambda x: x[1]):
            n = next((n for n, _ in g[v] if math.dist(lungo(v, n, g, m)[0], h[3]) < 2.0), None)
            if n and (n, v) not in contro:
                dati[(v, n)] = ("stop" if tipo == "stop" else "precedenza", m)
                break

    for v, arrivi in g.items():
        giro = [w for _, w in arrivi if A(w).get("giro")]
        for n, w in arrivi:
            a = A(w)
            if a.get("giro"):
                continue
            unico, no_in, no_out = w.get("senso"), (v, n) in contro, (n, v) in contro
            altri = [(m, x) for m, x in arrivi if m != n]
            # sensi unici: divieto d'accesso dove si uscirebbe contromano, freccia dove comincia
            if unico and no_in and any((m, v) not in contro for m, _ in altri):
                entra(v, n, w, "divieto_accesso")
            if unico and no_out and altri and not any(x.get("senso") and (m, v) not in contro and coseno(v, m, n) > 0.85 for m, x in altri):
                entra(v, n, w, "senso_unico")
            # zone e divieti: dove cominciano
            if not no_in:
                fuori_di = lambda k: all(A(x).get(k) != a[k] for _, x in altri) if a.get(k) else False
                if a.get("ztl") and any(not A(x).get("ztl") for _, x in altri):
                    entra(v, n, w, "ztl" if a["ztl"] == 1 else "divieto_transito")
                if a.get("limite") in LIMITI and fuori_di("limite"):
                    entra(v, n, w, f"limite_{a['limite']}", 4.0)
                if fuori_di("camion"):
                    entra(v, n, w, "no_camion", 2.5)
                if fuori_di("sorpasso"):
                    entra(v, n, w, "no_sorpasso", 4.0)
                if fuori_di("altezza"):
                    entra(v, n, w, f"altezza_{a['altezza']}", 2.5)
                if a.get("sosta") and len(arrivi) >= 3:
                    entra(v, n, w, "divieto_sosta", 5.0)
            # chi arriva: rotatoria, stop, precedenza
            if no_out or len(arrivi) < 3:
                continue
            if giro:
                linea(v, n, w, "precedenza")
                arriva(v, n, w, "rotatoria", metri=0)
                continue
            if al_semaforo(v):
                continue
            if (v, n) in dati:
                linea(v, n, w, dati[(v, n)][0], min(dati[(v, n)][1], 14.0))
                continue
            sopra = [m for m, x in altri if prio(x["kind"]) >= 2 and prio(x["kind"]) > prio(w["kind"])]
            if len(sopra) >= 2 and lungo(v, n, g, 12.0)[2] > 7:
                linea(v, n, w, "precedenza" if w["kind"].endswith("_link") else "stop")

    # --- attraversamenti sulle strade principali
    for q, a, b, w in strisce:
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        if prio(w["kind"]) >= 2 and not al_semaforo(q) and not A(w).get("giro"):
            for s, no in ((1, (a, b)), (-1, (b, a))):
                if no not in contro:
                    C.metti("pedoni", (q[0] - u[0] * s * 3, q[1] - u[1] * s * 3), (u[0] * s, u[1] * s), w["width"])

    # --- fermate, dossi
    for tipo, p, tag in nodi:
        if zona.fuori(d, *p) > 0 or tipo not in ("bus_stop", "bump"):
            continue
        h = aggancia(p, g, 15.0 if tipo == "bus_stop" else 3.0)
        if not h:
            continue
        _, a, b, q = h
        w = next(x for n, x in g[a] if n == b)
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        if tipo == "bus_stop":
            s = 1 if (p[0] - q[0]) * u[1] - (p[1] - q[1]) * u[0] >= 0 else -1      # la fermata è a destra di chi passa
            C.metti("fermata", q, (u[0] * s, u[1] * s), w["width"])
        elif tipo == "bump":
            for s, no in ((1, (a, b)), (-1, (b, a))):
                if no not in contro:
                    C.metti("dosso", (q[0] - u[0] * s * 10, q[1] - u[1] * s * 10), (u[0] * s, u[1] * s), w["width"])

    # --- inizio centro abitato, dove le strade principali entrano nel paese
    porte = []
    for v, arrivi in g.items():
        if len(arrivi) == 1 and prio(arrivi[0][1]["kind"]) >= 2 and zona.fuori(d, *v) > -6 and all(math.dist(v, q) > 25 for q in porte):
            n, w = arrivi[0]
            p, u, _ = lungo(v, n, g, 8.0)
            if (v, n) not in contro:
                C.metti("paese", p, (-u[0], -u[1]), w["width"])
                porte.append(v)
    if osm is not None:
        # carreggiate separate: la via che esce soltanto non ha il cartello d'inizio, ma quello di fine sì
        for v, arrivi in g.items():
            if len(arrivi) == 1 and prio(arrivi[0][1]["kind"]) >= 2 and zona.fuori(d, *v) > -6 and (v, arrivi[0][0]) in contro and all(math.dist(v, q) > 4 for q in porte):
                porte.append(v)
        porte = [(v, *g[v][0]) for v in porte]
        for s in d.get("semafori", []):
            for i in range(0, len(s["bracci"]), 6):
                p, u = tuple(s["bracci"][i:i + 2]), s["bracci"][i + 2:i + 4]
                h = aggancia(p, g, 1.5)
                if h:                                     # l'incrocio che il braccio ha davanti
                    a, b = (h[1], h[2]) if (h[2][0] - h[1][0]) * u[0] + (h[2][1] - h[1][1]) * u[1] > 0 else (h[2], h[1])
                    m, w = math.dist(h[3], b), next(w for n, w in g[a] if n == b)
                    while len(g[b]) == 2 and m < 40:
                        a, b = b, next(n for n, _ in g[b] if n != a)
                        m += math.dist(a, b)
                    if len(g[b]) >= 3 and m < 45:
                        linee.append((b, a, w, "semaforo", m))
        segnali_minori.minori(d, C, g, contro, A, osm, linee, strisce, porte, semaf, svolte)
    return [{"k": k, "p": p} for k, p in sorted(C.p.items())], svolte


def elabora(paese):
    osm = os.path.join(QUI, "osm_cache", paese + ".osm")
    if not os.path.exists(osm):
        print(f"  {paese}: manca {osm} (osm_download.py --town {paese}), saltato")
        return
    d, cos0, _ = carica(paese)
    root = ET.parse(osm).getroot()
    tag = lambda e: {t.get("k"): t.get("v") for t in e.iter("tag")}
    pos, nodi = {}, []
    for n in root.iter("node"):
        p = pos[n.get("id")] = ((float(n.get("lon")) - d["centerLon"]) * 111320 * cos0, (float(n.get("lat")) - d["centerLat"]) * 110574)
        t = tag(n)
        if t.get("highway") in ("stop", "give_way", "crossing", "bus_stop"):
            nodi.append((t["highway"], p, t))
        if t.get("traffic_calming") in ("bump", "table", "hump"):
            nodi.append(("bump", p, t))
    fili = {w.get("id"): [w] for w in root.iter("way")}
    vie, luoghi = {}, [(tag(n), [pos[n.get("id")]], False) for n in root.iter("node") if n.find("tag") is not None]
    for w in root.iter("way"):
        t = tag(w)
        if t:
            p = [pos[q.get("ref")] for q in w.iter("nd") if q.get("ref") in pos]
            if p:
                luoghi.append((t, p, p[0] == p[-1]))
        if "highway" in t:
            vie[w.get("id")] = (t, [pos[q.get("ref")] for q in w.iter("nd") if q.get("ref") in pos])
    svolte = []
    for r in root.iter("relation"):
        t = tag(r)
        if t.get("type") == "multipolygon":
            p = [pos[q.get("ref")] for x in r.iter("member") if x.get("role") == "outer" for w in fili.get(x.get("ref"), ()) for q in w.iter("nd") if q.get("ref") in pos]
            if p:
                luoghi.append((t, p, True))
        m = {x.get("role"): x for x in r.iter("member")}
        if t.get("type") == "restriction" and t.get("restriction") and {"from", "via", "to"} <= set(m) and m["via"].get("type") == "node":
            f, v, a = m["from"].get("ref"), m["via"].get("ref"), m["to"].get("ref")
            if f in vie and a in vie and v in pos:
                svolte.append((t["restriction"], vie[f][1], pos[v], vie[a][1]))

    att = abbina(d["ways"], list(vie.values()))
    for w, a in zip(d["ways"], att):
        for k in ("senso", "limite", "ztl", "sosta", "fondo"):
            w.pop(k, None)
            if a.get(k) and prio(w["kind"]) is not None:
                w[k] = a[k]
    visti = {(x, y): f for x, y, f in FONDI_AEREA.get(paese, [])}         # dove OSM tace, il colore della foto aerea
    for w in d["ways"]:
        f = visti.get((round((w["points"][0] + w["points"][2]) / 2, 1), round((w["points"][1] + w["points"][3]) / 2, 1)))
        if f and "fondo" not in w:
            w["fondo"] = f
    fondi_vicini(d, [w.get("fondo") or a.get("fondo", 0) for w, a in zip(d["ways"], att)])
    d["semafori"] = sem.impianti(*sem.segni(osm, lambda lon, lat: ((lon - d["centerLon"]) * 111320 * cos0, (lat - d["centerLat"]) * 110574)),
                                 rete(d["ways"]), contromano(d["ways"]))
    segnali_minori.carica_paesi()
    d["segnali"], sv = segnaletica(d, att, nodi, svolte, luoghi)
    d["svolte"] = [round(v, 1) for v in sv]
    d["oggetti"] = [o for o in d.get("oggetti", []) if o["kind"] != "strisce"]
    json.dump(d, open(os.path.join(RES, "towns", paese + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    conta = {s["k"]: len(s["p"]) // 5 for s in d["segnali"]}
    scritti = sum(n for k, n in conta.items() if k[0] == "=")
    print(f"  {paese}: {sum(1 for w in d['ways'] if w.get('senso'))} vie a senso unico, {len(d['semafori'])} semafori, {len(sv) // 6} svolte vietate, "
          f"{sum(conta.values()) - scritti} cartelli {dict((k, n) for k, n in conta.items() if k[0] != '=')}, {scritti} pannelli scritti, "
          f"{sum(len(t['p']) // 5 for t in d['terra'])} disegni a terra, {sum(len(t['p']) // 4 for t in d['targhe'])} targhe sui muri, {len(d['stalli']) // 3} posti auto")


def mappa(paese, cartella):
    """Tutto il paese dall'alto: sensi unici con le frecce (blu), ZTL (rosso), doppio senso (grigio), cartelli come pallini."""
    from PIL import Image, ImageDraw, ImageFont
    d, _, _ = carica(paese)
    N = 2400
    z = N / 2 / zona.mezzo(d)
    im = Image.new("RGB", (N, N), (238, 234, 226))
    dr = ImageDraw.Draw(im)
    px = lambda x, y: (N / 2 + x * z, N / 2 - y * z)
    for b in d["buildings"]:
        dr.polygon([px(*q) for q in zip(b["points"][::2], b["points"][1::2])], fill=(216, 208, 194))
    for w in d["ways"]:
        if prio(w["kind"]) is None:
            continue
        p = [px(*q) for q in zip(w["points"][::2], w["points"][1::2])]
        col = (200, 40, 40) if w.get("ztl") else (40, 90, 200) if w.get("senso") else (130, 130, 130)
        dr.line(p, fill=col, width=5)
        if w.get("senso"):
            q = p if w["senso"] > 0 else p[::-1]
            fatto = 30.0
            for a, b in zip(q, q[1:]):
                L = math.dist(a, b)
                while fatto < L:
                    t, ux, uy = fatto / L, (b[0] - a[0]) / L, (b[1] - a[1]) / L
                    c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    dr.polygon([(c[0] + ux * 11, c[1] + uy * 11), (c[0] - ux * 7 - uy * 9, c[1] - uy * 7 + ux * 9), (c[0] - ux * 7 + uy * 9, c[1] - uy * 7 - ux * 9)], fill=col)
                    fatto += 70
                fatto -= L
    f = ImageFont.truetype(os.path.join(QUI, "caratteri", "Overpass.ttf"), 22)
    visti = set()
    for w in d["ways"]:
        if w["name"] and w["name"] not in visti and prio(w["kind"]) is not None and len(w["points"]) > 3:
            visti.add(w["name"])
            i = len(w["points"]) // 4 * 2
            dr.text(px(w["points"][i], w["points"][i + 1]), w["name"], font=f, fill=(30, 30, 30), anchor="mm", stroke_width=3, stroke_fill=(250, 248, 240))
    for s in d.get("semafori", []):
        x, y = px(s["x"], s["y"])
        dr.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(20, 160, 70), outline=(255, 255, 255), width=3)
    for s in d.get("segnali", []):
        if s["k"] == "stop":
            for i in range(0, len(s["p"]), 5):
                x, y = px(s["p"][i], s["p"][i + 1])
                dr.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(210, 20, 30), outline=(255, 255, 255), width=1)
    im.save(os.path.join(cartella, f"viabilita_{paese}.png"))


def _verifica():
    # via a senso unico verso est che attraversa una strada a doppio senso, e una minore che entra nella principale
    ways = [{"kind": "residential", "width": 6, "senso": 1, "points": [-60, 0, 0, 0, 60, 0]},
            {"kind": "residential", "width": 6, "points": [0, -60, 0, 0, 0, 60]},
            {"kind": "secondary", "width": 8, "points": [0, 60, 80, 60]}, {"kind": "secondary", "width": 8, "points": [0, 60, -80, 60]}]
    d = {"radius": 500, "ways": ways, "semafori": []}
    s, sv = segnaletica(d, [{"senso": 1}, {}, {}, {}], [], [("no_left_turn", [(0, -60), (0, 0)], (0, 0), [(0, 0), (-60, 0)])])
    s = {x["k"]: x["p"] for x in s}
    assert len(s["divieto_accesso"]) == 5 and s["divieto_accesso"][0] < 0 and s["divieto_accesso"][2] == 270    # guarda chi va a ovest
    assert "senso_unico" not in s                          # la via era già a senso unico prima dell'incrocio
    assert len(s["stop"]) == 5 and s["stop"][2] == 0 and 50 < s["stop"][1] < 60
    assert sv == [0, -60, 0, 0, -60, 0] and "vieta_sinistra" in s
    # abbinamento: la stessa via disegnata al contrario cambia segno
    assert abbina([{"points": [50, 0, 0, 0]}], [({"oneway": "yes"}, [(0, 0), (50, 0)])])[0]["senso"] == -1


if __name__ == "__main__":
    _verifica()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cart = argv[argv.index("--mappa") + 1] if "--mappa" in argv else None
    for t in [a for a in argv if not a.startswith("--") and a != cart] or carica("galatina")[2]:
        mappa(t, cart) if cart else elabora(t)
