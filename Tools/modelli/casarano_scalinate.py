#!/usr/bin/env python3
"""Casarano: le scalinate di Via Roma, il giardino della chiesa dell'Immacolata, il muro e la scala di Piazza Umberto I.
Senza Blender: solo numpy e pillow.

    python3 Tools/modelli/casarano_scalinate.py

  Props/casarano_scalinate.json        gradini, muri di sostegno e parapetti
  Textures/props/casarano_gradini.png  lastre delle pedate, alzate e copertine dei muretti (64 pixel al metro, si ripete in orizzontale)

Metri dal centro di Casarano, x = est, y = nord, h = quota sul mare. Le quote dei livelli le legge da Tools/sorgenti/terrapieni.json
("casarano"): se cambiano lì, basta rilanciare. Fonti, misure e stime: Tools/sorgenti/casarano_via_roma/LEGGIMI.md.
"""
import math
import os
import random
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import livelli as kit  # noqa: E402    lastre, muri a filari, scale e quote dei livelli
from gallipoli_mercato import nuvole  # noqa: E402
from livelli import ALZATE, COPERTINE, G, PARAPETTO, PEDATE, RES, SOPRA, Scala, fitto, livello, muro, pezzo, quad, quota, riga, scosta  # noqa: E402

kit.usa("casarano", "casarano_scalinate", (50.0, -225.2), "corte II Vitali")   # il luogo sta nella corte, che è in piano


# ------------------------------------------------------------------ disegno

def disegno():
    """Lastre di pietra calcarea consumate: 256 pixel = 4 m."""
    r = random.Random(71)
    macchie, grana = nuvole(256, 5, 21), nuvole(256, 40, 22, 2)
    a = np.zeros((256, 256, 3), np.float32)
    im = Image.new("RGB", (256, 256), (150, 140, 118))
    d = ImageDraw.Draw(im)
    for (y0, y1), lungo, base in [(f, (52, 86), (188, 178, 154)) for f in PEDATE] + [(f, (52, 86), (158, 146, 120)) for f in ALZATE] + [(COPERTINE, (44, 64), (196, 184, 156))]:
        x, inizio = r.randrange(40), None
        inizio = x
        while x < inizio + 256:
            L = r.randint(*lungo)
            if inizio + 256 - x - L < lungo[0]:
                L = inizio + 256 - x
            k = r.uniform(.93, 1.06)
            c = tuple(int(v * k * r.uniform(.985, 1.015)) for v in base)
            for giro in (0, -256):
                d.rectangle((x + giro, y0 - 1, x + giro + L - 1, y1 + 1), fill=c)
                d.line((x + giro, y0 - 1, x + giro, y1 + 1), fill=tuple(int(v * .66) for v in base))
            x += L
        if (y0, y1) in PEDATE:              # il bordo davanti (in basso) è più chiaro e consumato, in fondo si ferma lo sporco
            b = np.asarray(im).astype(np.float32)
            for y in range(y0 - 1, y1 + 2):
                q = (y - y0) / (y1 - y0)
                b[y] *= 0.86 + 0.16 * min(1, max(0, q) * 3) + 0.06 * max(0, q - .8) / .2
            im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
            d = ImageDraw.Draw(im)
    a = np.asarray(im).astype(np.float32)
    a *= (0.90 + 0.20 * macchie + 0.10 * (grana - .5))[..., None]
    p = os.path.join(RES, "Textures", "props", "casarano_gradini.png")
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).quantize(128, dither=Image.Dither.FLOYDSTEINBERG).save(p, optimize=True)
    if not os.path.exists(p + ".meta"):
        with open(os.path.join(RES, "Textures", "props", "palazzo_vetro.png.meta"), encoding="utf-8") as f:
            righe = f.read().split("\n")
        righe[1] = "guid: " + uuid.uuid4().hex
        with open(p + ".meta", "w", encoding="utf-8") as f:
            f.write("\n".join(righe))
    print(f"casarano_gradini.png {os.path.getsize(p) // 1024} KB")


# ------------------------------------------------------------------ scale

VITALI = Scala("scalinata di Via Vitali", (.963, .269), 18, (26.127, -180.674), (42.5, -176.1))
ANGOLO1 = Scala("scalinata d'angolo, prima rampa", (-.364, .931), 5, (62.262, -223.088), (60.82, -219.40))
ANGOLO2 = Scala("scalinata d'angolo, seconda rampa", (.972, .235), 6, (56.991, -225.13), (61.87, -223.95))
AMEDEO = Scala("scalinata di Via Principe Amedeo", (-.998, -.062), 6, (75.535, -265.138), (68.1, -265.6))
GIARDINO = Scala("scalinata del giardino", (-.570, .8215), 6, (90.543, -249.004), (81.45, -235.9))
PASSEGGIO = Scala("scala del passeggio", (.944, .329), 11, (165.334, -356.436), (168.45, -355.35))
SCALE = [VITALI, ANGOLO1, ANGOLO2, AMEDEO, GIARDINO, PASSEGGIO]


def fianco(sc, t, s1):
    """Il lato scoperto dei primi gradini, a t metri di traverso, fino a s1 metri dal piede."""
    k = 0
    while k * sc.pedata < s1:
        a, b = k * sc.pedata, min(s1, (k + 1) * sc.pedata)
        h, giu = sc.q0 + (k + 1) * sc.alzata + SOPRA, sc.q0 - .3
        verso = 1 if t > 0 else -1
        quad(G, [(*sc.p(a, t), giu), (*sc.p(a, t), h), (*sc.p(b, t), h), (*sc.p(b, t), giu)], riga(ALZATE[k % 4], a, b), (sc.w[0] * verso, sc.w[1] * verso, 0))
        k += 1


def pianerottolo():
    """Fra le due rampe della scala d'angolo: due lastroni in piano, appena sotto l'ultimo gradino."""
    giro, h = kit.STRATI["scalinata d'angolo, pianerottolo"]["giro"], quota(0, 0, "scalinata d'angolo, pianerottolo") + SOPRA - .004
    for P, x0, passo in ((giro[:1] + giro[1:4] + giro[6:], 223.5, 8), (giro[3:7], 224.5, 12)):
        pezzo(G).faccia([(x, h, y) for x, y in P], [(x / 4, 1 - ((18 if passo == 8 else 58) + (y + x0) * passo) / 256) for x, y in P], (0, 1, 0))


# ------------------------------------------------------------------ muri

def terra(x, y):
    return quota(x, y, livello(x, y))


def attorno(scelta, r=.45):
    """La quota più alta (max) o più bassa (min) appena di qua e di là dal muro."""
    return lambda x, y: scelta(terra(x + r * math.cos(a), y + r * math.sin(a)) for a in (k * math.pi / 4 for k in range(8)))


MARCIAPIEDE = [(82.45, -240.10), (86.11, -252.05), (89.15, -262.05), (90.35, -271.0), (91.68, -280.6), (92.30, -285.1), (92.65, -287.2)]
AIUOLA = [(84.05, -239.1), (90.70, -248.90), (97.0, -246.80)]
RECINTO = [(92.65, -287.2), (93.3, -292.1), (98.2, -291.2), (97.6, -289.2)]
CIGLIO = [(167.7, -355.5), (189.3, -404.2), (193.3, -413.2)]          # il muro fra il passeggio e la strada lungo le case (Carta Tecnica)
CORTE, MEZZO = "corte II Vitali", "scalinata d'angolo, pianerottolo"


def muri():
    strato = lambda nome: lambda x, y: quota(x, y, nome)
    alto, basso = attorno(max), attorno(min)
    # scala d'angolo: parapetto verso Via Roma e muro della corte di sopra
    a, b = ANGOLO1, ANGOLO2
    muro([a.p(-.02, -2.52), a.p(a.corsa, -2.52)], strato(a.nome), basso, SOPRA + PARAPETTO, -1, (True, False), .22, 1)
    muro([a.p(a.corsa, -2.52), (64.95, -223.33)], strato(MEZZO), basso, SOPRA + PARAPETTO, -1, (False, False), .22, 1)
    muro([(61.36, -220.98), (62.22, -223.08), (61.87, -223.93), b.p(b.corsa - 1.45, 0)], strato(CORTE), lambda x, y: min(quota(x, y, a.nome) if y > -223 else quota(x, y, MEZZO), quota(x, y, MEZZO)),
         PARAPETTO, -1, (True, True), .25, 1)
    # giardino dell'Immacolata: muretti bassi lungo il marciapiede, l'aiuola e il recinto
    muro(MARCIAPIEDE, alto, basso, PARAPETTO, 1, (True, False), .30)
    muro(AIUOLA, alto, basso, PARAPETTO, -1, (True, False), .25)
    muro([(92.65, -287.2), (100.75, -288.17)], alto, basso, PARAPETTO, 1, (False, False), .28)
    muro(RECINTO, alto, basso, PARAPETTO, 1, (False, True), .28)
    # Piazza Umberto I: muro del passeggio, che gira lungo la scala; di là dalla scala il muro del parcheggio
    sc = PASSEGGIO
    giu = lambda x, y: min(basso(x, y), quota(x, y, "strada sotto il passeggio, a monte") if y > -383 else quota(x, y, "strada sotto il passeggio, a valle"))
    muro([sc.p(sc.corsa, .02), sc.p(.80, .02)] + CIGLIO[1:], attorno(max, .55), giu, PARAPETTO, -1, (True, True))
    fianco(sc, 0, .82)
    monte = scosta([sc.p(sc.corsa, 6.05), sc.p(0, 6.05), (171.75, -347.90)], -.15)
    muro(monte, attorno(max, .55), giu, PARAPETTO, 1, (True, False))


def soglia(a, b, largo=.36, sopra=.02):
    """Una fila di lastre a terra fra Via Roma e un cortile, dove i due livelli si incontrano con uno scalino di pochi centimetri."""
    L = math.dist(a, b)
    s = ((a[1] - b[1]) / L * largo / 2, (b[0] - a[0]) / L * largo / 2)
    P = fitto([a, b], 1.2)
    P = [(x, y, max(terra(x + s[0] * k, y + s[1] * k) for k in (-1, -.1, .1, 1)) + sopra) for x, y in P]
    for (x0, y0, h0), (x1, y1, h1) in zip(P, P[1:]):
        l = math.dist((x0, y0), (x1, y1)) - .04                     # la fuga fra una lastra e l'altra è disegnata: qui il bordo
        su = [(x0 - s[0], y0 - s[1], h0), (x0 + s[0], y0 + s[1], h0), (x1 + s[0], y1 + s[1], h1), (x1 - s[0], y1 - s[1], h1)]
        quad(G, su, [(0, 1 - 20 / 256), (0, 1 - 60 / 256), (l / 4, 1 - 60 / 256), (l / 4, 1 - 20 / 256)], (0, 0, 1))
        for k in (-1, 1):
            p, q = (x0 + s[0] * k, y0 + s[1] * k), (x1 + s[0] * k, y1 + s[1] * k)
            quad(G, [(*p, h0 - .3), (*p, h0), (*q, h1), (*q, h1 - .3)], [(0, 1 - 60 / 256), (0, 1 - 20 / 256), (l / 4, 1 - 20 / 256), (l / 4, 1 - 60 / 256)], (s[0] * k, s[1] * k, 0))


if __name__ == "__main__":
    disegno()
    r = random.Random(5)
    for sc in SCALE:
        kit.gradini(sc, r)
    pianerottolo()
    muri()
    soglia((79.29, -229.79), (80.60, -234.30))                      # il cortile accanto al giardino
    soglia((80.60, -234.30), (81.15, -235.85))
    soglia((66.85, -229.35), (69.85, -237.00))                      # il cortile di fronte
    kit.fodera(0)
    kit.scrivi()
