#!/usr/bin/env python3
"""Muri, scalinate e livelli dei paesi: la parte comune di ugento_muri.py, casarano_scalinate.py, ...
Senza Blender: solo numpy. Non si lancia da solo.

Metri dal centro del paese, x = est, y = nord, h = quota sul mare. Le quote dei livelli si leggono da Tools/sorgenti/terrapieni.json:
prima si chiama usa(), poi si disegnano scale e muri, alla fine fodera() e scrivi().
"""
import json
import math
import os
import random
import sys
import uuid

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from binario import Pezzo  # noqa: E402

RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
G, M = "casa_gradini", "casa_muro"         # disegni: props/casarano_gradini (casarano_scalinate.py) e pietra_vecchia
SOPRA = 0.06                               # i gradini stanno 6 cm sopra la rampa di terreno
PARAPETTO, SPESSO = 0.85, 0.38
PEDATE, ALZATE, COPERTINE = [(k * 40, k * 40 + 38) for k in range(4)], [(162 + k * 14, 174 + k * 14) for k in range(4)], (220, 254)
PEZZI, DATI, STRATI = {}, {}, {}
LUOGO = {}


def usa(paese, nome, punto, posato):
    """paese = voce di terrapieni.json; nome = file in Props; punto = dove sta il luogo in world.json; posato = quota del terreno lì
    (un numero, o il nome di un livello in piano)."""
    with open(os.path.join(QUI, "..", "sorgenti", "terrapieni.json"), encoding="utf-8") as f:
        DATI.update(json.load(f)[paese])
    STRATI.update({t["nome"]: t for t in DATI["strati"]})
    LUOGO.update(nome=nome, punto=punto, posato=STRATI[posato]["quota"] if isinstance(posato, str) else posato)


# ------------------------------------------------------------------ quote

def griglia(strato=None):
    q = {(round(x), round(y)): (x, y, h) for x, y, h in DATI["nodi"]}
    q.update({(round(x), round(y)): (x, y, h) for x, y, h in (STRATI[strato]["nodi"] if strato else [])})
    return q


def quota(x, y, strato=None):
    """Quota del terreno normale (strato = None) o di un livello, come Rilievo.Interpola."""
    t = STRATI.get(strato, {})
    if "quota" in t:
        return t["quota"]
    if "piano" in t:
        (ax, ay, a), (bx, _, b), (_, cy, c) = t["piano"]
        return a + (b - a) * (x - ax) / (bx - ax) + (c - a) * (y - ay) / (cy - ay)
    if strato not in quota.griglie:
        quota.griglie[strato] = griglia(strato)
    q = quota.griglie[strato]
    x0, y0 = max(v[0] for v in q.values() if v[0] <= x), max(v[1] for v in q.values() if v[1] <= y)
    a, b, c, d = (q[round(x0 + i), round(y0 + j)][2] for i, j in ((0, 0), (25, 0), (25, 25), (0, 25)))
    u, v = (x - x0) / 25, (y - y0) / 25
    return a + (b - a) * u + (c - b) * v if u >= v else a + (c - d) * u + (d - a) * v


quota.griglie = {}


def livello(x, y):
    """Il livello di un punto: il primo strato che lo contiene, come nel gioco."""
    for nome, t in STRATI.items():
        d = False
        for (ax, ay), (bx, by) in zip(t["giro"], t["giro"][1:] + t["giro"][:1]):
            if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
                d = not d
        if d:
            return nome
    return None


def fitto(P, passo=3.0):
    """La spezzata con un punto ogni 'passo' metri, così il muro segue la strada."""
    o = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, round(math.dist(a, b) / passo))
        o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o


def scosta(P, d):
    """La spezzata spostata di d metri a sinistra di chi la percorre."""
    lati = [((a[1] - b[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b)) for a, b in zip(P, P[1:])]
    o = []
    for i, p in enumerate(P):
        a, b = lati[max(0, i - 1)], lati[min(len(lati) - 1, i)]
        k = 1 + a[0] * b[0] + a[1] * b[1]
        o.append((p[0] + (a[0] + b[0]) / k * d, p[1] + (a[1] + b[1]) / k * d))
    return o


# ------------------------------------------------------------------ forma

def pezzo(n):
    return PEZZI.setdefault(n, Pezzo())


def quad(nome, P, uv, verso):
    """P = 4 punti (x, y, h), uv in pixel del disegno (o già in giri di texture per i muri)."""
    pezzo(nome).faccia([(x, h, y) for x, y, h in P], uv, (verso[0], verso[2], verso[1]))


def riga(fascia, x0, x1, su=True):
    """Angoli uv di una striscia del disegno, da x0 a x1 metri: basso-sinistra, alto-sinistra, alto-destra, basso-destra."""
    v0, v1 = 1 - (fascia[1] - .5) / 256, 1 - (fascia[0] + .5) / 256
    return [(x0 / 4, v0), (x0 / 4, v1), (x1 / 4, v1), (x1 / 4, v0)]


def muro_filari(punti, spesso, parapetto=True, dentro=1, testa=(True, True)):
    """Muro a filari. punti = (x, y, piede fuori, piede dentro, cima): 'fuori' è la faccia sul filo dei punti, a destra di chi li
    percorre se dentro = 1; lo spessore va dall'altra parte. In cima la copertina di lastre, che sporge di 4 cm."""
    n = len(punti)
    lati = []
    for (ax, ay, *_), (bx, by, *_) in zip(punti, punti[1:]):
        L = math.dist((ax, ay), (bx, by))
        lati.append((-(by - ay) / L * dentro, (bx - ax) / L * dentro))
    spigoli = []
    for i in range(n):                      # lo spigolo di là dal muro: sulla bisettrice
        a, b = lati[max(0, i - 1)], lati[min(n - 2, i)]
        k = 1 + a[0] * b[0] + a[1] * b[1]
        spigoli.append(((a[0] + b[0]) / k, (a[1] + b[1]) / k))
    q = lambda i, d, h: (punti[i][0] + spigoli[i][0] * d, punti[i][1] + spigoli[i][1] * d, h)
    x = 0.0
    for i in range(n - 1):
        a, b = punti[i], punti[i + 1]
        L, d = math.dist(a[:2], b[:2]), lati[i]
        uv = lambda h0, h1, h2, h3: [(x / 4, h0 / 4), (x / 4, h1 / 4), ((x + L) / 4, h2 / 4), ((x + L) / 4, h3 / 4)]
        C, S = 0.10, 0.04
        quad(M, [q(i, 0, a[2]), q(i, 0, a[4] - C), q(i + 1, 0, b[4] - C), q(i + 1, 0, b[2])], uv(a[2], a[4] - C, b[4] - C, b[2]), (-d[0], -d[1], 0))
        quad(M, [q(i, spesso, a[3]), q(i, spesso, a[4] - C), q(i + 1, spesso, b[4] - C), q(i + 1, spesso, b[3])], uv(a[3], a[4] - C, b[4] - C, b[3]), (d[0], d[1], 0))
        u = riga(COPERTINE, x, x + L)
        quad(G, [q(i, -S, a[4]), q(i, spesso + S, a[4]), q(i + 1, spesso + S, b[4]), q(i + 1, -S, b[4])], u, (0, 0, 1))
        for z, v in ((-S, -1), (spesso + S, 1)):
            quad(G, [q(i, z, a[4] - C), q(i, z, a[4]), q(i + 1, z, b[4]), q(i + 1, z, b[4] - C)], riga(ALZATE[0], x, x + L), (d[0] * v, d[1] * v, 0))
            quad(G, [q(i, z, a[4] - C), q(i, z + S * -v, a[4] - C), q(i + 1, z + S * -v, b[4] - C), q(i + 1, z, b[4] - C)], riga(ALZATE[1], x, x + L), (0, 0, -1))
        x += L
    for i, v in ((0, -1), (n - 1, 1)):      # le testate
        if not testa[0 if i == 0 else 1]:
            continue
        p, d = punti[i], lati[0 if i == 0 else -1]
        fuori = (d[1] * v * dentro, -d[0] * v * dentro, 0)
        giu = min(p[2], p[3])
        quad(M, [q(i, 0, giu), q(i, 0, p[4] - C), q(i, spesso, p[4] - C), q(i, spesso, giu)], [(0, giu / 4), (0, (p[4] - C) / 4), (spesso / 4, (p[4] - C) / 4), (spesso / 4, giu / 4)], fuori)
        quad(G, [q(i, -S, p[4] - C), q(i, -S, p[4]), q(i, spesso + S, p[4]), q(i, spesso + S, p[4] - C)], riga(ALZATE[2], 0, spesso), fuori)


# ------------------------------------------------------------------ scale

class Scala:
    """Scala che riempie la pianta del suo livello di terreno. 'giu' = verso della discesa, n = gradini."""

    def __init__(self, nome, giu, n, cima, piede):
        self.nome, self.n = nome, n
        k = math.hypot(*giu)
        self.u = (-giu[0] / k, -giu[1] / k)          # in salita
        self.w = (self.u[1], -self.u[0])
        self.giro = STRATI[nome]["giro"]
        self.da = piede
        self.corsa = (cima[0] - piede[0]) * self.u[0] + (cima[1] - piede[1]) * self.u[1]
        self.pedata = self.corsa / n
        self.q0, self.q1 = quota(*piede, nome), quota(*self.p(self.corsa, 0), nome)
        self.alzata = (self.q1 - self.q0) / n

    def p(self, s, t):
        return (self.da[0] + self.u[0] * s + self.w[0] * t, self.da[1] + self.u[1] * s + self.w[1] * t)

    def st(self, x, y):
        a, b = x - self.da[0], y - self.da[1]
        return a * self.u[0] + b * self.u[1], a * self.w[0] + b * self.w[1]


def taglia(poli, s, sotto):
    """La parte del poligono (s, t) sotto o sopra una linea s = costante."""
    f = (lambda p: s - p[0]) if sotto else (lambda p: p[0] - s)
    o = []
    for a, b in zip(poli, poli[1:] + poli[:1]):
        x, y = f(a), f(b)
        if x >= 0:
            o.append(a)
        if (x > 0) != (y > 0) and x != y:
            o.append((s, a[1] + (b[1] - a[1]) * x / (x - y)))
    return o


def gradini(sc, r, oltre=0.30):
    """Pedate e alzate ritagliate sulla pianta: di lato finiscono dentro le case o dentro i muri."""
    pianta = [sc.st(*p) for p in sc.giro]
    for k in range(sc.n):
        s0, s1 = k * sc.pedata, (k + 1) * sc.pedata
        h = sc.q0 + (k + 1) * sc.alzata + SOPRA
        g = pianta if k else [(s, t) if s > .3 else (min(s, -.01), t) for s, t in pianta]
        P = taglia(taglia(g, s0, False), s1 if k < sc.n - 1 else sc.corsa + 5, True)
        if len(P) < 3:
            continue
        if k == sc.n - 1:                            # l'ultima lastra copre il giunto con la via
            P = [(s + oltre if s > sc.corsa - .45 else s, t) for s, t in P]
        t0, t1 = min(t for _, t in P), max(t for _, t in P)
        f, a, z = PEDATE[r.randrange(4)], ALZATE[r.randrange(4)], r.uniform(0, 4)
        lungo = max(s for s, _ in P) - s0
        ripeti = min(1.0, .38 / lungo * 1.6)         # le pedate larghe mostrano una lastra più grande, non dieci filari
        v = lambda s: 1 - (f[1] - .5 - (f[1] - f[0] - 1) * (s - s0) / lungo) / 256
        pezzo(G).faccia([(*sc.p(s, t)[:1], h, sc.p(s, t)[1]) for s, t in P], [((z + (t - t0) * ripeti ** .5) / 4, v(s)) for s, t in P], (0, 1, 0))
        d = [t for s, t in P if abs(s - s0) < .02]
        if len(d) >= 2:
            A, B, naso = sc.p(s0, min(d)), sc.p(s0, max(d)), .02
            indietro = (-sc.u[0], -sc.u[1], 0)
            C, D = sc.p(s0 - naso, min(d)), sc.p(s0 - naso, max(d))
            L = max(d) - min(d)
            quad(G, [(*C, h), (*A, h), (*B, h), (*D, h)], riga((f[1] - 3, f[1]), z, z + L), (0, 0, 1))
            quad(G, [(*C, h - .035), (*C, h), (*D, h), (*D, h - .035)], riga((f[1] - 4, f[1]), z, z + L), indietro)
            quad(G, [(*A, h - sc.alzata - (.45 if k == 0 else .06)), (*A, h - .035), (*B, h - .035), (*B, h - sc.alzata - (.45 if k == 0 else .06))], riga(a, z, z + L), indietro)
    print(f"{sc.nome}: {sc.n} gradini da {sc.alzata * 100:.1f} cm, pedata {sc.pedata * 100:.0f} cm, da {sc.q0:.2f} a {sc.q1:.2f} m")


# ------------------------------------------------------------------ muri

def muro(linea, sopra, sotto, cima, dentro, testa=(False, False), spesso=SPESSO, passo=3.0):
    """linea = la faccia che si vede dal basso; sopra, sotto = quota dei due livelli in un punto; cima = quanto supera il livello alto."""
    P = []
    for x, y in fitto(linea, passo):
        su, giu = sopra(x, y), sotto(x, y)
        P.append((x, y, min(su, giu) - .45, su - .45, su + cima))
    muro_filari(P, spesso, dentro=dentro, testa=testa)
    d = [p[4] - cima - p[2] - .45 for p in P]
    print(f"muro da {linea[0]} a {linea[-1]}: salto da {min(d):.1f} a {max(d):.1f} m, più {cima:.2f} m di parapetto")


def fodera(minimo=.04):
    """Lungo ogni confine fra due livelli una faccia di pietra dal basso all'alto: chiude gli scalini di pochi centimetri che i muri
    non coprono. Quasi tutta resta dentro le case o dietro i muri. minimo = 0: anche dove i livelli combaciano, perché il rilievo
    tiene centimetri interi e fra due triangoli resterebbe un filo aperto."""
    n, fatti = 0, set()
    for nome, t in STRATI.items():
        for a, b in zip(t["giro"], t["giro"][1:] + t["giro"][:1]):
            L = math.dist(a, b)
            if L < .05:
                continue
            k = max(1, round(L / 1.5))
            s = ((a[1] - b[1]) / L, (b[0] - a[0]) / L)
            P = [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
            for p, r in zip(P, P[1:]):
                m = ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2)
                uno, due = (livello(m[0] + s[0] * v, m[1] + s[1] * v) for v in (.03, -.03))
                if uno == due or nome not in (uno, due) or (round(m[0], 1), round(m[1], 1)) in fatti:
                    continue
                h = [(quota(*w, uno), quota(*w, due)) for w in (p, r)]
                if max(abs(x - y) for x, y in h) < minimo:
                    continue
                fatti.add((round(m[0], 1), round(m[1], 1)))
                verso = -1 if h[0][0] + h[1][0] > h[0][1] + h[1][1] else 1
                (g0, c0), (g1, c1) = (sorted(x) for x in h)
                l = math.dist(p, r) / 4
                quad(M, [(*p, g0 - .2), (*p, c0), (*r, c1), (*r, g1 - .2)], [(0, g0 / 4 - .05), (0, c0 / 4), (l, c1 / 4), (l, g1 / 4 - .05)], (s[0] * verso, s[1] * verso, 0))
                n += 1
    print(f"fodera dei confini: {n} tratti")


def scrivi():
    mats = {G: {"name": G, "color": [1, 1, 1], "tex": "props/casarano_gradini"}, M: {"name": M, "color": [.95, .93, .90], "tex": "pietra_vecchia"}}
    fuori, parti, tot = [], [], 0
    for nome, p in PEZZI.items():
        v = np.array(p.v) - np.array((LUOGO["punto"][0], LUOGO["posato"], LUOGO["punto"][1]))
        a_terra = np.abs(v[:, 1]) < .021    # sotto i 2 cm il gioco crede che il punto stia a terra e gli fa seguire il terreno
        v[a_terra, 1] = .022
        parti.append({"m": len(fuori), "v": [round(float(c), 3) for c in v.ravel()], "n": [round(float(c), 3) for c in np.array(p.n).ravel()],
                      "uv": [round(float(c), 4) for c in np.array(p.uv).ravel()], "t": p.t})
        fuori.append(mats[nome])
        tot += len(p.t) // 3
    f = os.path.join(RES, "Props", LUOGO["nome"] + ".json")
    with open(f, "w") as o:
        json.dump({"materials": fuori, "parts": parti}, o, separators=(",", ":"))
    if not os.path.exists(f + ".meta"):
        with open(f + ".meta", "w") as o:
            o.write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
    print(f"{LUOGO['nome']}: {tot} triangoli")
