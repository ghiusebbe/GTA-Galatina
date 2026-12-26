#!/usr/bin/env python3
"""
Riva e porti dei paesi di mare, da OpenStreetMap (Tools/osm_cache/<paese>.osm) e da Tools/sorgenti/porti.json:

    python3 Tools/porti.py [paese ...] [--mappa <cartella>]        # senza paesi: tutti quelli di mare
    python3 Tools/porti.py <paese> --solo-riva                     # solo il tipo di riva deciso a mano ("riva" in porti.json), senza OpenStreetMap

Scrive in towns/<paese>.json:
  maskRuns   la maschera terra/mare rifatta (osm_to_salento.land_mask)
  costa      la linea di costa vera a pezzi, col tipo: scoglio, spiaggia, banchina, massi (terra a sinistra)
  cemento, sabbia  suoli di moli e spiagge, a tratti di riga come maskRuns; scogliere: i pennelli di massi che non sono terra; pontili: linee con la larghezza
  barche     quelle ormeggiate [modello, x, y, verso, scala]; guidabili: i posti di quelle che si possono prendere
  aSecco     quelle tirate a terra sui travetti [modello, x, y, verso, scala, metri dal suolo alla linea d'acqua]
  fanali     [x, y, 0 rosso / 1 verde]
Dentro un "porto" (sorgenti/porti.json) la riva riparata diventa banchina, quella che guarda il mare aperto massi.
Il gioco costruisce la riva con World/Riva.cs e il porto con World/Porti.cs. Va lanciato dopo osm_to_salento.py, che la
maschera la fa da sé ma non sa niente del resto. Con --mappa disegna una pianta per controllo.
"""
import json
import math
import os
import random
import sys
import xml.etree.ElementTree as ET

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import osm_to_salento  # noqa: E402
import terrapieni  # noqa: E402
import zona  # noqa: E402

RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
RIVA_LARGA = 7.0        # m: fin qui davanti alla linea di costa arrivano scogli, massi e battigia (Riva.cs)
SCOGLIO, SPIAGGIA, BANCHINA, MASSI = "scoglio", "spiaggia", "banchina", "massi"
# modello: (lunghezza, larghezza) in metri; le misure stanno anche in Tools/modelli/barche.py
BARCHE = {
    "barca_gozzo_1": (5.2, 1.9), "barca_gozzo_2": (5.2, 1.9), "barca_gozzo_3": (5.2, 1.9), "barca_gozzo_4": (5.2, 1.9),
    "barca_gommone_1": (5.6, 2.2), "barca_gommone_2": (5.6, 2.2), "barca_motoscafo_1": (6.2, 2.2), "barca_motoscafo_2": (6.2, 2.2),
    "barca_cabinato_1": (8.6, 2.9), "barca_cabinato_2": (8.6, 2.9), "barca_vela_1": (9.8, 3.1), "barca_vela_2": (9.8, 3.1),
    "barca_pesca_1": (12.5, 4.0), "barca_pesca_2": (12.5, 4.0),
}
NOMI = list(BARCHE)


def lunghezza(p):
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))


def semplifica(p, soglia):
    """Douglas-Peucker."""
    if len(p) < 3:
        return p
    a, b = np.array(p[0]), np.array(p[-1])
    q = np.array(p[1:-1])
    d = b - a
    t = np.clip(((q - a) @ d) / max(d @ d, 1e-9), 0, 1)
    e = np.hypot(*(q - a - t[:, None] * d).T)
    k = int(e.argmax())
    if e[k] <= soglia:
        return [p[0], p[-1]]
    return semplifica(p[:k + 2], soglia)[:-1] + semplifica(p[k + 1:], soglia)


def dentro(x, y, poligono):
    ok = False
    for (ax, ay), (bx, by) in zip(poligono, poligono[1:] + poligono[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            ok = not ok
    return ok


def a_riva(sab, terra):
    """Solo la sabbia che arriva al mare (entro 20 m): una chiazza in mezzo allo scoglio in gioco è una macchia a scalini."""
    def cresci(m, k=1):
        o = m.copy()
        for _ in range(k):
            q = np.pad(o, 1)
            o = o | q[2:, 1:-1] | q[:-2, 1:-1] | q[1:-1, 2:] | q[1:-1, :-2]
        return o
    presa = sab & cresci(~terra, 5)
    while (dopo := sab & cresci(presa)).sum() > presa.sum():
        presa = dopo
    return presa


class Segmenti:
    """Distanza da un punto a una linea spezzata (o a tante)."""

    def __init__(self, linee):
        s = [(a, b) for p in linee for a, b in zip(p, p[1:]) if a != b]
        self.A = np.array([a for a, _ in s], float).reshape(-1, 2)
        self.D = np.array([b for _, b in s], float).reshape(-1, 2) - self.A
        self.L = np.maximum((self.D ** 2).sum(1), 1e-9)

    def distanza(self, x, y):
        if not len(self.A):
            return 1e9
        q = np.array((x, y)) - self.A
        t = np.clip((q * self.D).sum(1) / self.L, 0, 1)
        return float(np.sqrt(((q - t[:, None] * self.D) ** 2).sum(1).min()))


class Paese:
    def __init__(self, nome, mondo, sorgente):
        self.nome, self.S = nome, sorgente
        self.file = os.path.join(RES, "towns", nome + ".json")
        self.d = d = json.load(open(self.file, encoding="utf-8"))
        t = next(t for t in mondo["towns"] if t["id"] == nome)
        if t.get("lobi"):                                                  # il file del paese segue world.json
            d["lobi"] = t["lobi"]
        self.R = zona.mezzo(d)                                             # mezzo lato della maschera
        d.pop("maskHalf", None)
        if d.get("lobi"):
            d["maskHalf"] = self.R
        cos0 = math.cos(math.radians(mondo["origin"]["lat"]))
        punto = lambda n: (round((float(n.get("lon")) - d["centerLon"]) * 111320 * cos0, 1), round((float(n.get("lat")) - d["centerLat"]) * 110574, 1))
        r = ET.parse(os.path.join(QUI, "osm_cache", nome + ".osm")).getroot()
        nodi = {n.get("id"): punto(n) for n in r.iter("node")}
        self.vie = [({t.get("k"): t.get("v") for t in w.iter("tag")}, [nodi[k.get("ref")] for k in w.iter("nd") if k.get("ref") in nodi]) for w in r.iter("way")]
        self.punti = [({t.get("k"): t.get("v") for t in n.iter("tag")}, nodi[n.get("id")]) for n in r.iter("node") if n.find("tag") is not None]
        self.rng = random.Random("porto " + nome)
        self.costa = [p for t, p in self.vie if t.get("natural") == "coastline" and len(p) > 1]
        for s in sorgente.get("stacca", []):                               # palafitte e passerelle disegnate come terra: resta l'isolotto vero
            da, a = ([min((math.dist(q, s[k]), i, j) for i, p in enumerate(self.costa) for j, q in enumerate(p))] for k in ("da", "a"))
            (d0, i, j), (d1, i1, j1) = da[0], a[0]
            if max(d0, d1) > 3 or i != i1 or j1 <= j:
                raise SystemExit(f"{nome}: 'stacca' non trova la costa fra {s['da']} e {s['a']}")
            self.costa[i] = self.costa[i][:j + 1] + self.costa[i][j1:]
            self.costa += [[tuple(q) for q in s["isola"]] + [tuple(s["isola"][0])]] if s.get("isola") else []
        self.bacini = []
        for b in sorgente.get("bacini", []):                               # acqua chiusa in mezzo alla terra: in senso orario, così la terra resta a sinistra
            giro = [tuple(q) for q in b]
            if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(giro, giro[1:] + giro[:1])) > 0:
                giro.reverse()
            self.costa.append(giro + giro[:1])
            self.bacini.append(Segmenti(self.costa[-1:]))                  # niente barche: non ne potrebbero uscire
        self.riva = Segmenti(self.costa)

    def vicino(self, p, m=0):
        return zona.fuori(self.d, *p) < m

    # ------------------------------------------------------------------ terra e mare

    def maschera(self):
        n, m = osm_to_salento.land_mask(self.costa, self.R)
        self.n, self.m, self.c = n, m, osm_to_salento.MASK_CELL
        self.d["maskCell"], self.d["maskSize"], self.d["maskRuns"] = self.c, n, osm_to_salento.mask_runs(n, m)

    def terra(self, x, y):
        c, r = int((x + self.R) // self.c), int((y + self.R) // self.c)
        return self.m[r, c] if 0 <= r < self.n and 0 <= c < self.n else False

    def mare(self, x, y, margine):
        return not self.terra(x, y) and self.riva.distanza(x, y) >= margine

    def aperto(self, x, y, nx, ny):
        """Da qui si vede il mare aperto? Cinque sguardi a ventaglio, almeno tre liberi per 350 m."""
        liberi = 0
        for g in (-50, -25, 0, 25, 50):
            a = math.radians(g)
            u, v = nx * math.cos(a) - ny * math.sin(a), nx * math.sin(a) + ny * math.cos(a)
            liberi += not any(self.terra(x + u * k, y + v * k) for k in range(12, 350, 5))
        return liberi >= 3

    def tipi_di_riva(self):
        spiagge = [p for t, p in self.vie if t.get("natural") in ("beach", "sand") and len(p) > 3 and p[0] == p[-1] and any(self.vicino(q) for q in p)]
        orli = Segmenti(spiagge)
        frangiflutti = [p for t, p in self.vie if t.get("man_made") in ("breakwater", "groyne") and any(self.vicino(q, 20) for q in p)]
        chiusi = Segmenti([p for p in frangiflutti if p[0] == p[-1]])
        porto, forza = self.S.get("porto", []), self.S.get("riva", [])

        def tipo(a, b):
            x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            l = math.dist(a, b) or 1
            nx, ny = (b[1] - a[1]) / l, -(b[0] - a[0]) / l               # la terra è a sinistra: il mare a destra
            for f in forza:
                if dentro(x, y, f["zona"]):
                    return f["tipo"]
            if any(dentro(x + nx * k, y + ny * k, s) for s in spiagge for k in (-5, 0)) or orli.distanza(x, y) < 4:
                return SPIAGGIA
            if any(dentro(x, y, z) for z in porto):
                return MASSI if self.aperto(x, y, nx, ny) else BANCHINA
            return MASSI if chiusi.distanza(x, y) < 7 else SCOGLIO

        pezzi = []
        for linea in self.costa:
            linea = semplifica(linea, 0.4)
            fitta = [linea[0]]                                             # tratti lunghi al massimo 25 m: il tipo può cambiare a metà
            for a, b in zip(linea, linea[1:]):
                k = max(1, math.ceil(math.dist(a, b) / 25))
                fitta += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
            tratti = [(a, b, tipo(a, b)) for a, b in zip(fitta, fitta[1:]) if self.vicino(a, 14) or self.vicino(b, 14)]
            for i in range(1, len(tratti) - 1):                            # un pezzetto isolato prende il tipo dei vicini
                if tratti[i - 1][2] == tratti[i + 1][2] != tratti[i][2] and math.dist(*tratti[i][:2]) < 12:
                    tratti[i] = (*tratti[i][:2], tratti[i - 1][2])
            for a, b, k in tratti:
                if pezzi and pezzi[-1][0] == k and pezzi[-1][1][-1] == a:
                    pezzi[-1][1].append(b)
                else:
                    pezzi.append((k, [a, b]))
        self.pezzi = [(k, semplifica(p, 0.3)) for k, p in pezzi]
        piatta = lambda p: [round(v, 1) for q in p for v in q]
        self.d["costa"] = [{"kind": k, "points": piatta(p)} for k, p in self.pezzi]
        self.spiagge = [{"points": piatta(p)} for p in spiagge]
        self.d.pop("spiagge", None)
        self.suoli(spiagge, porto)
        self.scogliere = [p for p in frangiflutti if p[0] != p[-1] and sum(self.mare(*q, 1) for q in p) * 2 > len(p) and all(self.vicino(q, 10) for q in p)]
        self.d["scogliere"] = [{"points": piatta(p)} for p in self.scogliere]

    def suoli(self, spiagge, porto):
        """Celle di terra da stendere in cemento (moli, piazzali del porto) e in sabbia, a tratti di riga come la maschera."""
        linee = lambda *tipi: Segmenti([p for k, p in self.pezzi if k in tipi])
        muro, massi, arena = linee(BANCHINA), linee(MASSI), linee(SPIAGGIA)
        cem, sab = np.zeros_like(self.m), np.zeros_like(self.m)
        vicino = np.zeros_like(self.m)                                     # solo le celle entro 28 m dal mare: le altre non servono
        k = 7
        for dr in range(-k, k + 1):
            for dc in range(-k, k + 1):
                if dr * dr + dc * dc <= k * k:
                    vicino |= np.roll(~self.m, (dr, dc), (0, 1))
        # lingue strette: nessuna terra "larga" entro 44 m. Se attorno ci sono banchine o massi sono moli, non campagna
        interno, k = self.m & ~vicino, 11
        largo = interno.copy()
        for dr in range(-k, k + 1):
            for dc in range(-k, k + 1):
                if dr * dr + dc * dc <= k * k:
                    largo |= np.roll(interno, (dr, dc), (0, 1))
        # città chiusa da mura (Gallipoli vecchia): niente terra rossa. Sabbia fino al piede del muro, il resto pietra
        mura = terrapieni.sorgenti().get(self.nome)
        if mura and "giro" in mura:                                        # a Otranto (più strati) fuori dalle mura c'è la terra di sempre
            Y, X = np.mgrid[0:self.n, 0:self.n]
            X, Y = (X + 0.5) * self.c - self.R, (Y + 0.5) * self.c - self.R
            giro = [tuple(p) for p in mura["giro"]]
            su, lontano = terrapieni.dentro(giro, X, Y), terrapieni.distanza(terrapieni.lati(mura), X, Y)
            isola = self.m & (su | (lontano < 170))
            for r, c in zip(*np.nonzero(isola)):
                x, y = X[r, c], Y[r, c]
                # sul pianoro il suolo è un pezzo a parte (Mura.Suolo): lì sotto la sabbia può continuare, così arriva al muro
                spiaggia = lontano[r, c] < (12 if su[r, c] else 45) and arena.distanza(x, y) < 45 and muro.distanza(x, y) > 10
                (sab if spiaggia else cem)[r, c] = True
        tondi = [(p, min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)) for p in spiagge]
        for r, c in zip(*np.nonzero(self.m)):
            x, y = (c + 0.5) * self.c - self.R, (r + 0.5) * self.c - self.R
            if cem[r, c] or sab[r, c]:
                continue
            if any(dentro(x, y, z) for z in self.S.get("piazzali", [])):
                cem[r, c] = True
                continue
            if any(x0 <= x <= x1 and y0 <= y <= y1 and dentro(x, y, p) for p, x0, x1, y0, y1 in tondi):
                sab[r, c] = True
                continue
            if not vicino[r, c] or any(dentro(x, y, z) for z in self.S.get("argini", [])):
                continue
            b = muro.distanza(x, y)
            if b < 22 or not largo[r, c] and min(b, massi.distanza(x, y)) < 120 or (b < 60 and massi.distanza(x, y) < 25 and any(dentro(x, y, z) for z in porto)):
                cem[r, c] = True
            elif arena.distanza(x, y) < 9:
                sab[r, c] = True
        sab = a_riva(sab, self.m)
        self.d["cemento"], self.d["sabbia"] = osm_to_salento.mask_runs(self.n, cem), osm_to_salento.mask_runs(self.n, sab)

    # ------------------------------------------------------------------ pontili e barche

    def pontili(self):
        via = self.S.get("pontiliVia", [])
        q = [(p, 2.4) for t, p in self.vie if t.get("man_made") == "pier" and len(p) > 1 and p[0] != p[-1] and all(self.vicino(a) for a in p)
             and not any(math.dist(p[0], v) < 6 for v in via) and lunghezza(p) > 12]
        q += [([tuple(a) for a in p["linea"]], p.get("largo", 2.4)) for p in self.S.get("pontili", [])]
        self.pont = q
        self.d["pontili"] = [{"width": w, "points": [round(v, 1) for a in p for v in a]} for p, w in q]
        self.asse = Segmenti([p for p, _ in q])

    def posa(self, nome, x, y, verso, scala, margine=0.6, controlla=True):
        """Mette la barca se ci sta: tutta in acqua, senza toccare le altre né i pontili."""
        l, w = (v * scala for v in BARCHE[nome])
        a = math.radians(verso)
        f, r = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        ang = [(x + f[0] * i * l / 2 + r[0] * j * w / 2, y + f[1] * i * l / 2 + r[1] * j * w / 2) for i in (-1, 0, 1) for j in (-1, 1)]
        if not all(self.vicino(p, -4) and self.mare(*p, margine) for p in ang) or controlla and any(self.asse.distanza(*p) < 1.3 for p in ang):
            return False
        if controlla and any(self.riva.distanza(*p) < RIVA_LARGA for p in ang + [(x, y)]):
            return False
        for (_, X, Y, V, sc, L, W) in self.barche + self.liberi:
            if math.hypot(X - x, Y - y) > (l + L) / 2 + .5:
                continue
            b = math.radians(V)                                            # assi separatori fra i due rettangoli
            F, Q = (math.sin(b), math.cos(b)), (math.cos(b), -math.sin(b))
            for ax in (f, r, F, Q):
                m = abs((X - x) * ax[0] + (Y - y) * ax[1])
                e = sum(abs(k[0] * ax[0] + k[1] * ax[1]) * s / 2 for k, s in ((f, l), (r, w), (F, L), (Q, W)))
                if m > e + .12:
                    break
            else:
                return False
        self.barche.append((nome, x, y, verso % 360, scala, l, w))
        return True

    def scegli(self, media):
        """Un tipo di barca attorno a una lunghezza media."""
        l = self.rng.gauss(media, 1.1)
        fam = ("gozzo", "gozzo", "gommone", "motoscafo") if l < 6.3 else ("motoscafo", "cabinato", "cabinato") if l < 8 else ("cabinato", "vela", "vela")
        f = self.rng.choice(fam)
        n = self.rng.choice([k for k in NOMI if "_" + f + "_" in k])
        return n, max(.86, min(1.18, l / BARCHE[n][0]))

    def fila(self, a, b, lato, stacco, media, piene, nomi=None):
        """Barche affiancate da a verso b, con la poppa alla linea e la prua verso 'lato'; piene = quanti posti occupati."""
        l = math.dist(a, b)
        u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        n = (u[1] * lato, -u[0] * lato)
        s = 1.2
        while s < l - 1:
            nome, scala = self.scegli(media) if nomi is None else (self.rng.choice(nomi), self.rng.uniform(.92, 1.08))
            lung, larg = (v * scala for v in BARCHE[nome])
            s += larg / 2
            if s > l - 1:
                break
            if self.rng.random() < piene:
                k = stacco + lung / 2 + self.rng.uniform(0, .5)
                self.posa(nome, a[0] + u[0] * s + n[0] * k, a[1] + u[1] * s + n[1] * k, math.degrees(math.atan2(*n)) + self.rng.uniform(-3, 3), scala)
            s += larg / 2 + self.rng.uniform(.35, .8)

    def ormeggi(self):
        self.riva = Segmenti([p for k, p in self.pezzi if k != BANCHINA])
        self.barche, self.guida, self.liberi, S = [], [], [], self.S      # liberi: corridoi d'acqua davanti alle barche da prendere
        for g in S.get("guidabili", []):                                  # prima i posti delle barche da prendere, poi le altre attorno
            nome = "barca_gozzo_1" if g[0] == "gozzo" else "barca_motoscafo_1"
            if not self.posa(nome, g[1], g[2], g[3], 1.12, .3, False):
                print(f"  ATTENZIONE {self.nome}: la barca guidabile {g} non sta in acqua")
                self.barche.append((nome, *g[1:], 1.12, *(v * 1.12 for v in BARCHE[nome])))
            self.guida.append(g)
        for g in self.guida:
            a = math.radians(g[3])
            self.liberi.append(("", g[1] + math.sin(a) * 9, g[2] + math.cos(a) * 9, g[3], 1, 24, 5.6))
        for x, y, v, l, w in S.get("vuoti", []):                          # passerelle e moletti che stanno dentro un modello
            self.liberi.append(("", x, y, v, 1, l, w))
        for f, x, y, v in S.get("ormeggiate", []):                        # a una a una, dove si vedono dall'alto
            self.posa(self.rng.choice([k for k in NOMI if "_" + f + "_" in k]), x, y, v, self.rng.uniform(.9, 1.0), controlla=False)
        for z in S.get("pescherecci", []):                                # affiancati alla banchina
            a, b = z
            l, s = math.dist(a, b), 0
            while s + 13 < l:
                n = self.rng.choice(("barca_pesca_1", "barca_pesca_2"))
                t = (s + 6.8) / l
                verso = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
                if self.rng.random() < .8:
                    self.posa(n, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, verso + self.rng.choice((0, 180)), 1.0, .2)
                s += self.rng.uniform(14.5, 19)
        for p, w in self.pont:
            if w > 3:
                continue
            for a, b in zip(p, p[1:]):
                if math.dist(a, b) > 12:
                    media = self.rng.uniform(*S.get("taglia", (6, 9)))
                    for lato in (1, -1):
                        self.fila(a, b, lato, w / 2 + .6, media, .9)
        for f in S.get("file", []):
            self.fila(f["da"], f["a"], f.get("lato", 1), 0, f.get("media", 6), .85)
        if S.get("banchinePiene", 0) > 0:
            for k, p in self.pezzi:
                if k != BANCHINA:
                    continue
                for a, b in zip(p, p[1:]):
                    if math.dist(a, b) > 9 and not any(g.distanza((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) < 1 for g in self.bacini):
                        self.fila(a, b, 1, .9, self.rng.uniform(5.2, 7.5), S["banchinePiene"])
        for x, y, r, quante in S.get("allaFonda", []):                    # alla boa, girate tutte più o meno nel vento
            v = self.rng.uniform(0, 360)
            for _ in range(quante):
                a, q = self.rng.uniform(0, 6.28), r * math.sqrt(self.rng.random())
                n, sc = self.scegli(5.4)
                self.posa(n, x + math.cos(a) * q, y + math.sin(a) * q, v + self.rng.gauss(0, 14), sc, 3)
        messe = self.barche[len(self.guida):]
        self.d["barcheModelli"] = NOMI
        self.d["barche"] = [v for n, x, y, h, s, _, _ in messe for v in (NOMI.index(n), round(x, 1), round(y, 1), round(h), round(s, 2))]
        self.a_secco()
        self.d["guidabili"] = [{"kind": g[0], "x": g[1], "y": g[2], "heading": g[3]} for g in self.guida]

    def a_secco(self):
        """Le barche nei piazzali (d'inverno, o in attesa della gru): in fila, ognuna sui suoi due travetti."""
        chiglia = {}
        for n in NOMI:
            pezzi = json.load(open(os.path.join(RES, "Props", n + ".json"), encoding="utf-8"))["parts"]
            chiglia[n] = -min(min(p["v"][1::3]) for p in pezzi)
        fuori, file = [], self.S.get("aSecco", [])
        for f in file:
            q, resto = [tuple(p) for p in f["riga"]], 0.0
            for a, b in zip(q, q[1:]):
                l, s = math.dist(a, b), resto
                while s <= l:
                    x, y = (a[i] + (b[i] - a[i]) * s / l + self.rng.uniform(-.25, .25) for i in (0, 1))
                    n, sc = self.scegli(self.rng.uniform(5.0, 6.6))
                    largo = lambda k: (BARCHE[n][1] * sc + BARCHE[NOMI[fuori[k]]][1] * fuori[k + 4]) / 2 + .3
                    if "vela" not in n and self.terra(x, y) and all(math.hypot(x - fuori[k + 1], y - fuori[k + 2]) > largo(k) for k in range(0, len(fuori), 6)):
                        fuori += [NOMI.index(n), round(x, 1), round(y, 1), round(f["verso"] + self.rng.uniform(-4, 4)) % 360, round(sc, 2), round(chiglia[n] * sc + .3, 2)]
                    s += f.get("passo", 2.8) + self.rng.uniform(-.1, .25)
                resto = s - l
        self.d.pop("aSecco", None)
        if file:
            self.d["aSecco"] = fuori

    def fanali(self):
        f = [(p, t.get("seamark:light:colour", "")) for t, p in self.punti if any(dentro(*p, z) for z in self.S.get("porto", [])) and t.get("seamark:type") in ("light_minor", "beacon_lateral") and self.vicino(p, -5) and "lighthouse" not in t.values()]
        f = [(p, c or ("red" if i % 2 else "green")) for i, (p, c) in enumerate(f)] + [((x, y), c) for x, y, c in self.S.get("fanali", [])]
        self.d["fanali"] = [v for (x, y), c in f for v in (x, y, 0 if c.startswith("red") else 1)]

    def uscita(self):
        """Dalle barche guidabili si arriva al mare aperto? Macchia d'olio a passi di 1 m con 1,6 m liberi per lato."""
        if not self.guida:
            return
        N = int(2 * self.R)
        from PIL import Image, ImageDraw
        im = Image.fromarray((np.kron(self.m, np.ones((int(self.c), int(self.c)), bool))[:N, :N] * 255).astype(np.uint8))
        g = ImageDraw.Draw(im)
        F = lambda x, y: (x + self.R, y + self.R)
        for a, b in ((a, b) for p in self.costa for a, b in zip(p, p[1:])):
            g.line([F(*a), F(*b)], fill=255, width=4)
        for p, w in self.pont:
            g.line([F(*a) for a in p], fill=255, width=int(w + 3.4))
        for n, x, y, h, s, l, w in self.barche[len(self.guida):]:
            a = math.radians(h)
            v = [(math.sin(a) * i * (l / 2 + 1.5) + math.cos(a) * j * (w / 2 + 1.5), math.cos(a) * i * (l / 2 + 1.5) - math.sin(a) * j * (w / 2 + 1.5)) for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
            g.polygon([F(x + p, y + q) for p, q in v], fill=255)
        o = np.asarray(im) > 0
        for g_ in self.guida:
            a = math.radians(g_[3])
            q = [tuple(int(v) for v in F(g_[1] + math.sin(a) * 4.5, g_[2] + math.cos(a) * 4.5))]
            visto, fuori = np.zeros_like(o), False
            while q and not fuori:
                x, y = q.pop()
                if not (0 <= x < N and 0 <= y < N) or zona.fuori(self.d, x - self.R, y - self.R) > -6:
                    fuori = True
                elif not o[y, x] and not visto[y, x]:
                    visto[y, x] = True
                    q += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            print(f"  {self.nome}: {g_[0]} a ({g_[1]}, {g_[2]}) " + ("esce in mare aperto" if fuori else f"ATTENZIONE: chiuso dentro ({int(visto.sum())} m² liberi)"))

    def mappa(self, cartella):
        from PIL import Image, ImageDraw
        k = 1600 / (2 * self.R)
        im = Image.fromarray(np.where(self.m[::-1, :, None], np.array((226, 214, 190), np.uint8), np.array((126, 176, 204), np.uint8))).resize((1600, 1600), 0)
        g = ImageDraw.Draw(im)
        F = lambda x, y: ((x + self.R) * k, (self.R - y) * k)
        for b in self.d["buildings"]:
            g.polygon([F(*q) for q in zip(b["points"][::2], b["points"][1::2])], fill=(186, 168, 146))
        for s in self.spiagge:
            g.polygon([F(*q) for q in zip(s["points"][::2], s["points"][1::2])], fill=(246, 226, 160))
        for t, p in self.pezzi:
            g.line([F(*q) for q in p], fill={SCOGLIO: (90, 80, 70), SPIAGGIA: (250, 180, 0), BANCHINA: (220, 0, 0), MASSI: (150, 0, 200)}[t], width=4)
        for p in self.scogliere:
            g.line([F(*q) for q in p], fill=(150, 0, 200), width=8)
        for p, w in self.pont:
            g.line([F(*q) for q in p], fill=(120, 90, 50), width=max(2, int(w * k)))
        for i, (n, x, y, h, s, l, w) in enumerate(self.barche):
            a = math.radians(h)
            g.polygon([F(x + math.sin(a) * u * l + math.cos(a) * v * w, y + math.cos(a) * u * l - math.sin(a) * v * w) for u, v in ((.5, 0), (.2, .5), (-.5, .45), (-.5, -.45), (.2, -.5))],
                      fill=(255, 0, 160) if i < len(self.guida) else (60, 90, 160) if "pesca" in n else (255, 255, 255), outline=(40, 40, 40))
        f = self.d["fanali"]
        for i in range(0, len(f), 3):
            x, y = F(f[i], f[i + 1])
            g.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(0, 160, 60) if f[i + 2] else (230, 0, 0))
        im.save(os.path.join(cartella, "porto_" + self.nome + ".png"))

    def tutto(self, cartella):
        self.maschera()
        self.tipi_di_riva()
        self.pontili()
        self.ormeggi()
        self.fanali()
        self.uscita()
        m = {}
        for k, p in self.pezzi:
            m[k] = m.get(k, 0) + lunghezza(p)
        print(f"{self.nome}: riva " + ", ".join(f"{k} {v:.0f} m" for k, v in m.items())
              + f"; {len(self.pont)} pontili, {len(self.barche)} barche, {len(self.scogliere)} scogliere, {len(self.d['fanali']) // 3} fanali")
        if cartella:
            self.mappa(cartella)
        json.dump(self.d, open(self.file, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def solo_riva(nome, forza):
    """Rimette sulla costa già scritta nel paese i tipi decisi a mano in porti.json; il resto non si tocca."""
    file = os.path.join(RES, "towns", nome + ".json")
    d = json.load(open(file, encoding="utf-8"))
    nuova = []
    for t in d["costa"]:
        p = list(zip(t["points"][::2], t["points"][1::2]))
        prima = None                                                       # ultimo pezzo di questo tratto: i tratti staccati non si uniscono
        if nuova and nuova[-1][1][-1] == p[0]:
            prima = nuova[-1]
        for a, b in zip(p, p[1:]):
            k = next((f["tipo"] for f in forza if dentro((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, f["zona"])), t["kind"])
            if prima and prima[0] == k:
                prima[1].append(b)
            else:
                prima = (k, [a, b])
                nuova.append(prima)
    d["costa"] = [{"kind": k, "points": [v for q in p for v in q]} for k, p in nuova]
    json.dump(d, open(file, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{nome}: riva " + ", ".join(f"{k} {lunghezza(p):.0f} m" for k, p in nuova))


def main():
    a = sys.argv[1:]
    cartella = None
    if "--mappa" in a:
        i = a.index("--mappa")
        cartella = a[i + 1]
        del a[i:i + 2]
    mondo = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    sorgenti = json.load(open(os.path.join(QUI, "sorgenti", "porti.json"), encoding="utf-8"))
    if "--solo-riva" in a:
        for nome in (x for x in a if not x.startswith("--")):
            solo_riva(nome, sorgenti.get(nome, {}).get("riva", []))
        return
    for t in mondo["towns"]:
        if t.get("coastal") and (not a or t["id"] in a):
            Paese(t["id"], mondo, sorgenti.get(t["id"], {})).tutto(cartella)


if __name__ == "__main__":
    main()
