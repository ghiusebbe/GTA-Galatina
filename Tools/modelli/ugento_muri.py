#!/usr/bin/env python3
"""Ugento, attorno al castello: i muri fra Via Castello, Via Monterotto e Via dei Cesari e le scalinate dei vicoli che scendono a levante.
Senza Blender: solo numpy.

    python3 Tools/modelli/ugento_muri.py

  Props/ugento_muri.json      muri di sostegno, parapetti, marciapiede, gradini (disegni: props/casarano_gradini e pietra_vecchia)

Metri dal centro di Ugento, x = est, y = nord, h = quota sul mare. Le quote dei livelli le legge da Tools/sorgenti/terrapieni.json
("ugento"): se cambiano lì, basta rilanciare. Fonti, misure e stime: Tools/sorgenti/ugento_muri/LEGGIMI.md.
"""
import json
import math
import os
import random
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import casarano_scalinate as kit  # noqa: E402    lastre, muri a filari e copertine sono gli stessi

with open(os.path.join(QUI, "..", "sorgenti", "terrapieni.json"), encoding="utf-8") as f:
    DATI = json.load(f)["ugento"]
STRATI = {t["nome"]: t for t in DATI["strati"]}
G = kit.G
SOPRA = 0.06               # i gradini stanno 6 cm sopra la rampa di terreno
PARAPETTO, SPESSO = 0.85, 0.38
kit.NOME, kit.PUNTO, kit.POSATO = "ugento_muri", (-25.5, 167.5), STRATI["aiuola fra i due muri"]["quota"]   # il luogo sta nell'aiuola, che è in piano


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
        f, a, z = kit.PEDATE[r.randrange(4)], kit.ALZATE[r.randrange(4)], r.uniform(0, 4)
        lungo = max(s for s, _ in P) - s0
        ripeti = min(1.0, .38 / lungo * 1.6)         # le pedate larghe mostrano una lastra più grande, non dieci filari
        v = lambda s: 1 - (f[1] - .5 - (f[1] - f[0] - 1) * (s - s0) / lungo) / 256
        kit.pezzo(G).faccia([(*sc.p(s, t)[:1], h, sc.p(s, t)[1]) for s, t in P], [((z + (t - t0) * ripeti ** .5) / 4, v(s)) for s, t in P], (0, 1, 0))
        d = [t for s, t in P if abs(s - s0) < .02]
        if len(d) >= 2:
            A, B, naso = sc.p(s0, min(d)), sc.p(s0, max(d)), .02
            indietro = (-sc.u[0], -sc.u[1], 0)
            C, D = sc.p(s0 - naso, min(d)), sc.p(s0 - naso, max(d))
            L = max(d) - min(d)
            kit.quad(G, [(*C, h), (*A, h), (*B, h), (*D, h)], kit.riga((f[1] - 3, f[1]), z, z + L), (0, 0, 1))
            kit.quad(G, [(*C, h - .035), (*C, h), (*D, h), (*D, h - .035)], kit.riga((f[1] - 4, f[1]), z, z + L), indietro)
            kit.quad(G, [(*A, h - sc.alzata - (.45 if k == 0 else .06)), (*A, h - .035), (*B, h - .035), (*B, h - sc.alzata - (.45 if k == 0 else .06))], kit.riga(a, z, z + L), indietro)
    print(f"{sc.nome}: {sc.n} gradini da {sc.alzata * 100:.1f} cm, pedata {sc.pedata * 100:.0f} cm, da {sc.q0:.2f} a {sc.q1:.2f} m")


SCALE = [
    Scala("scalinata di Vico Gradoni", (.985, .173), 13, (-18.65, 192.6), (-13.95, 194.2)),
    Scala("scalinata di Salita Monte di Dio", (.585, .811), 8, (72.0, 61.05), (75.5, 64.25)),
    Scala("scaletta di Via Santi Medici", (.69, .724), 15, (33.41, 91.76), (35.95, 94.35)),
    Scala("cordonata di Salita Brancia", (.808, .59), 18, (57.35, 23.9), (70.85, 34.05)),
    Scala("cordonata di Via Monterotto", (.885, .465), 9, (-53.4, 201.4), (-46.95, 204.7)),
    Scala("gradini di Vico Lungo sotto la via", (.48, -.877), 8, (-4.25, 143.95), (-1.33, 137.1)),
    Scala("cordonata di Vico Lungo", (.967, .256), 9, (.98, 134.0), (10.4, 130.5)),
]


# ------------------------------------------------------------------ muri

W1 = [(-25.22, 154.71), (-23.38, 150.81), (-19.18, 142.51), (-13.78, 131.51), (-9.98, 123.92), (-6.78, 118.12), (-3.05, 109.6), (-.5, 105.95)]
P2 = [(-34.1, 177.9), (-28.7, 169.2), (-27.7, 167.8), (-23.3, 161.9), (-21.7, 159.3)]
R2 = [(-30.4, 179.7), (-26.8, 173.2), (-24.0, 167.3), (-21.3, 161.6), (-20.1, 159.2), (-17.4, 153.7), (-15.0, 149.0), (-10.5, 139.8)]
W3 = [(-14.8, 160.4), (-17.5, 171.8), (-19.7, 181.2), (-21.3, 185.7)]
VL = [(1.62, 129.0), (.6, 127.6), (-2.5, 136.6), (-4.7, 143.4)]
MM = [(34.01, 91.25), (42.1, 84.63)]
PASSAGGIO = [(-29.3, 181.95), (-26.9, 177.0), (-24.8, 172.7)]
CORTILE = [(-18.1, 189.5), (-12.2, 191.9), (-12.22, 190.2)]
ALTA, RAMPA, AIUOLA, MONTE = "Via Castello e Via Porta del Paradiso", "rampa fra Via Porta del Paradiso e Via dei Cesari", "aiuola fra i due muri", "Via Monterotto"


def muro(linea, sopra, sotto, cima, dentro, testa=(False, False), spesso=SPESSO, passo=3.0):
    """linea = la faccia che si vede dal basso; sopra, sotto = quota dei due livelli in un punto; cima = quanto supera il livello alto."""
    P = []
    for x, y in fitto(linea, passo):
        su, giu = sopra(x, y), sotto(x, y)
        P.append((x, y, min(su, giu) - .45, su - .45, su + cima))
    kit.muro(P, spesso, dentro=dentro, testa=testa)
    d = [p[4] - cima - p[2] - .45 for p in P]
    print(f"muro da {linea[0]} a {linea[-1]}: salto da {min(d):.1f} a {max(d):.1f} m, più {cima:.2f} m di parapetto")


def muri():
    strato = lambda nome: lambda x, y: quota(x, y, nome)
    terra = strato(None)
    sotto_castello = lambda x, y: quota(x, y, RAMPA) if y > 137.5 else terra(x, y)
    muro(W1, strato(ALTA), sotto_castello, PARAPETTO, -1, (True, False))
    muro(P2, strato(ALTA), strato(AIUOLA), PARAPETTO, -1, (False, False))
    muro([P2[-1], R2[4]], strato(RAMPA), strato(AIUOLA), PARAPETTO, -1, (False, False), passo=1)
    basso = lambda x, y: min(quota(x, y, MONTE), terra(x, y))
    muro(R2[:5], strato(AIUOLA), basso, .28, -1, (False, True))
    muro(R2[4:], lambda x, y: max(quota(x, y, RAMPA), terra(x, y)), basso, PARAPETTO, -1, (True, True))
    muro(W3, strato(MONTE), terra, .75, 1, (True, False))
    muro(VL, terra, lambda x, y: quota(x, y, "gradini di Vico Lungo sotto la via") if y > 136.6 else 96.0 if y > 129.5 else 95.4, PARAPETTO, 1, (False, True))
    muro(MM, terra, strato("slargo di Via Santi Medici"), PARAPETTO, -1, (True, False))
    muro(PASSAGGIO, strato(MONTE), strato(MONTE), .90, 1, (False, True), .25)      # fra il passaggio stretto e lo slargo
    # il cortile a mezzogiorno di Vico Gradoni ha un muro di cinta: altezza stimata
    muro(CORTILE, terra, lambda x, y: min(terra(x, y), 91.7), 1.9, -1, (True, False), .30)
    # la scaletta di Via Santi Medici ha il muretto solo verso lo slargo
    sc = SCALE[2]
    lato = [sc.st(*p) for p in ((34.2, 91.1), (36.62, 93.7))]
    P = []
    for s in (lato[0][0], sc.corsa * .5, .1, -.15):
        t = lato[0][1] + (lato[1][1] - lato[0][1]) * (lato[0][0] - s) / (lato[0][0] - lato[1][0])
        x, y = sc.p(s, t)
        su = sc.q0 + sc.alzata * max(0, s) / sc.pedata
        P.append((x, y, quota(x, y, "slargo di Via Santi Medici") - .45, su - .3, su + .17 + .75))
    kit.muro(P, .22, dentro=-1 if (P[1][0] - P[0][0]) * (sc.da[1] - P[0][1]) - (P[1][1] - P[0][1]) * (sc.da[0] - P[0][0]) < 0 else 1, testa=(False, True))


def marciapiede():
    """Lungo il parapetto di Via Castello: lastre chiare, largo due metri, alto 12 cm."""
    dentro = fitto([(-25.75, 153.0)] + W1[1:6] + [(-3.55, 110.8)], 2.0)
    muro_, orlo = scosta(dentro, -SPESSO + .05), scosta(dentro, -SPESSO - 2.0)
    r, x = random.Random(8), 0.0
    h = lambda p: quota(*p, ALTA) + .12
    for i in range(len(dentro) - 1):
        a, b, c, d = orlo[i], muro_[i], muro_[i + 1], orlo[i + 1]
        L = math.dist(a, d)
        P = [(*a, h(a)), (*b, h(b)), (*c, h(c)), (*d, h(d))]
        u0, u1 = x / 4, (x + L) / 4
        for t0, t1, f in ((0, .5, 0), (.5, 1, 2)):   # due filari di lastre
            m = lambda p, q, t: tuple(p[k] + (q[k] - p[k]) * t for k in range(3))
            v0, v1 = 1 - (kit.PEDATE[f + 1][1] - .5) / 256, 1 - (kit.PEDATE[f][0] + .5) / 256
            kit.quad(G, [m(P[0], P[1], t0), m(P[0], P[1], t1), m(P[3], P[2], t1), m(P[3], P[2], t0)], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], (0, 0, 1))
        fuori = (a[0] - b[0], a[1] - b[1], 0)
        kit.quad(G, [(*a, h(a) - .35), (*a, h(a)), (*d, h(d)), (*d, h(d) - .35)], kit.riga(kit.ALZATE[r.randrange(4)], x, x + L), fuori)
        x += L
    for i, k in ((0, 1), (-1, -2)):                  # le due testate
        a, b = orlo[i], muro_[i]
        kit.quad(G, [(*a, h(a) - .35), (*a, h(a)), (*b, h(b)), (*b, h(b) - .35)], kit.riga(kit.ALZATE[1], 0, 2), (dentro[i][0] - dentro[k][0], dentro[i][1] - dentro[k][1], 0))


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


def fodera():
    """Lungo ogni confine fra due livelli una faccia di pietra dal basso all'alto: chiude gli scalini di pochi centimetri che i muri
    non coprono. Quasi tutta resta dentro le case o dietro i muri."""
    n = 0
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
                if uno == due or nome not in (uno, due):
                    continue
                h = [(quota(*w, uno), quota(*w, due)) for w in (p, r)]
                if max(abs(x - y) for x, y in h) < .04:
                    continue
                verso = -1 if h[0][0] + h[1][0] > h[0][1] + h[1][1] else 1
                (g0, c0), (g1, c1) = (sorted(x) for x in h)
                l = math.dist(p, r) / 4
                kit.quad(kit.M, [(*p, g0 - .2), (*p, c0), (*r, c1), (*r, g1 - .2)], [(0, g0 / 4 - .05), (0, c0 / 4), (l, c1 / 4), (l, g1 / 4 - .05)], (s[0] * verso, s[1] * verso, 0))
                n += 1
    print(f"fodera dei confini: {n} tratti")


if __name__ == "__main__":
    caso = random.Random(12)
    for scala in SCALE:
        gradini(scala, caso)
    muri()
    marciapiede()
    fodera()
    kit.scrivi()
