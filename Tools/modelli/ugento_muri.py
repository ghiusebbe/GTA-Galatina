#!/usr/bin/env python3
"""Ugento, attorno al castello: i muri fra Via Castello, Via Monterotto e Via dei Cesari e le scalinate dei vicoli che scendono a levante.
Senza Blender: solo numpy.

    python3 Tools/modelli/ugento_muri.py

  Props/ugento_muri.json      muri di sostegno, parapetti, marciapiede, gradini (disegni: props/casarano_gradini e pietra_vecchia)

Metri dal centro di Ugento, x = est, y = nord, h = quota sul mare. Le quote dei livelli le legge da Tools/sorgenti/terrapieni.json
("ugento"): se cambiano lì, basta rilanciare. Fonti, misure e stime: Tools/sorgenti/ugento_muri/LEGGIMI.md.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import livelli as kit  # noqa: E402    lastre, muri a filari, scale e quote dei livelli
from livelli import G, PARAPETTO, SPESSO, STRATI, Scala, fitto, muro, quota, scosta  # noqa: E402

kit.usa("ugento", "ugento_muri", (-25.5, 167.5), "aiuola fra i due muri")   # il luogo sta nell'aiuola, che è in piano

# ------------------------------------------------------------------ scale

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
    kit.muro_filari(P, .22, dentro=-1 if (P[1][0] - P[0][0]) * (sc.da[1] - P[0][1]) - (P[1][1] - P[0][1]) * (sc.da[0] - P[0][0]) < 0 else 1, testa=(False, True))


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


if __name__ == "__main__":
    caso = random.Random(12)
    for scala in SCALE:
        kit.gradini(scala, caso)
    muri()
    marciapiede()
    kit.fodera()
    kit.scrivi()
