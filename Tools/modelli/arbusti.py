#!/usr/bin/env python3
"""
Arbusti della macchia e dei giardini di mare: oleandro, lentisco e palma nana. Senza Blender: numpy e pillow.

    python3 Tools/modelli/arbusti.py

  Props/arbusto_oleandro_1|2.json, arbusto_lentisco_1|2.json, arbusto_palma.json    si mettono con "arredi" (world.json)
  Textures/props/arb_oleandro.png, arb_lentisco.png, arb_palma.png                  128 px, disegnate qui

Come le chiome degli alberi: ciuffi di foglie su cartoncini messi a caso su una cupola, con le normali che guardano in fuori, così la
luce ci gira attorno. Da 24 a 34 triangoli l'uno.
"""
import json
import math
import os
import random
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gallipoli_palazzo_vetro import RES, salva  # noqa: E402

N, K = 128, 3


def ciuffo(nome, seme, foglia, tinte, fiori=0, quante=230, tondo=1.0):
    r = random.Random(seme)
    im = Image.new("RGBA", (N * K, N * K), (*tinte[0], 0))
    d = ImageDraw.Draw(im)
    c = N * K / 2
    for i in range(quante):
        g, q = r.uniform(0, 2 * math.pi), r.random() ** .55
        x, y = c + math.cos(g) * q * c * .86, c + math.sin(g) * q * c * .80 * tondo
        l, w = foglia
        l, w = l * K * r.uniform(.75, 1.2), w * K * r.uniform(.8, 1.2)
        a = math.atan2(y - c * 1.25, x - c) + r.uniform(-.7, .7)                    # le foglie partono dal basso e si aprono
        k = (.55 + .55 * i / quante) * r.uniform(.85, 1.15)                         # quelle disegnate dopo stanno davanti: più chiare
        col = tuple(min(255, int(v * k)) for v in r.choice(tinte)) + (255,)
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        d.polygon([(x + u[0] * s * l + v[0] * t * w, y + u[1] * s * l + v[1] * t * w) for s, t in ((-.5, 0), (-.2, .5), (.2, .42), (.5, 0), (.2, -.42), (-.2, -.5))], fill=col)
    for _ in range(fiori):
        g, q = r.uniform(0, 2 * math.pi), r.uniform(.25, .85)
        x, y = c + math.cos(g) * q * c * .8, c + math.sin(g) * q * c * .75
        for _ in range(r.randint(3, 6)):
            u, v, w = x + r.uniform(-7, 7) * K, y + r.uniform(-5, 5) * K, r.uniform(1.6, 2.8) * K
            k = r.uniform(.8, 1.1)
            d.ellipse((u - w, v - w, u + w, v + w), fill=tuple(min(255, int(t * k)) for t in (226, 128, 150)) + (255,))
    finisci(im, nome)


def ventaglio(nome, seme):
    """Foglia di palma nana: raggi che si aprono da un gambo."""
    r = random.Random(seme)
    im = Image.new("RGBA", (N * K, N * K), (96, 118, 74, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = N * K / 2, N * K * .60
    d.line((x0, N * K, x0, y0), fill=(120, 124, 72, 255), width=4 * K)
    for i in range(25):
        a = math.radians(-200 + 220 * i / 24)
        l = N * K * (.50 + .08 * r.random()) * (1 - .22 * abs(i - 12) / 12)
        k = r.uniform(.72, 1.12)
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        w = 3.6 * K
        d.polygon([(x0, y0), (x0 + u[0] * l * .5 + v[0] * w, y0 + u[1] * l * .5 + v[1] * w), (x0 + u[0] * l, y0 + u[1] * l),
                   (x0 + u[0] * l * .5 - v[0] * w, y0 + u[1] * l * .5 - v[1] * w)], fill=tuple(int(t * k) for t in (112, 134, 82)) + (255,))
    finisci(im, nome)


def finisci(im, nome):
    b = np.asarray(im.resize((N, N), Image.LANCZOS)).copy()
    b[..., 3] = np.where(b[..., 3] > 110, 255, 0)
    salva(Image.fromarray(b), nome)


class Pianta:
    def __init__(self):
        self.v, self.n, self.uv, self.t = [], [], [], []

    def cartoncino(self, centro, fuori, su, largo, alto, uv=((0, 0), (1, 0), (1, 1), (0, 1)), normali=None):
        """Rettangolo che guarda verso 'fuori', con il lato alto verso 'su'; il centro della base sta in 'centro'."""
        f, s = np.array(fuori, float), np.array(su, float)
        f /= np.linalg.norm(f)
        a = np.cross(s, f)
        a /= np.linalg.norm(a)
        s = np.cross(f, a)
        c, i = np.array(centro, float), len(self.v)
        for (x, y), q in zip(((-.5, 0), (.5, 0), (.5, 1), (-.5, 1)), uv):
            p = c + a * x * largo + s * y * alto
            self.v.append(p)
            m = np.array(normali(p) if normali else f, float)
            self.n.append(m / np.linalg.norm(m))
            self.uv.append(q)
        self.t += [i, i + 1, i + 2, i, i + 2, i + 3]

    def scrivi(self, nome, mat, tex):
        q = {"materials": [{"name": mat, "color": [1, 1, 1], "tex": "props/" + tex, "cutout": True}],
             "parts": [{"m": 0, "v": [round(float(c), 3) for c in np.array(self.v).ravel()], "n": [round(float(c), 2) for c in np.array(self.n).ravel()],
                        "uv": [round(float(c), 3) for c in np.array(self.uv).ravel()], "t": self.t}]}
        f = os.path.join(RES, "Props", nome + ".json")
        with open(f, "w") as o:
            json.dump(q, o, separators=(",", ":"))
        if not os.path.exists(f + ".meta"):
            with open(f + ".meta", "w") as o:
                o.write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
        print(f"{nome}: {len(self.t) // 3} triangoli")


def cupola(nome, mat, tex, seme, raggio, alto, foglie, pezzo):
    """Cespuglio tondo: ciuffi sparsi su una cupola schiacciata, più tre incrociati dentro che lo riempiono."""
    r, p = random.Random(seme), Pianta()
    fuori = lambda q: (q[0], (q[1] - alto * .25) * 1.3 + .15, q[2])                 # noqa: E731
    for i in range(3):
        g = i * math.pi / 3 + r.uniform(-.2, .2)
        p.cartoncino((0, -.08, 0), (math.cos(g), 0, math.sin(g)), (0, 1, 0), raggio * 1.9, alto * .98, normali=fuori)
    for i in range(foglie):
        g, z = 2.399963 * i + r.uniform(-.3, .3), (i + .5) / foglie                 # angolo aureo: ciuffi ben distribuiti
        su = z * 1.25
        d = np.array((math.cos(g) * math.cos(su), math.sin(su), math.sin(g) * math.cos(su)))
        c = d * (raggio * .62, alto * .62, raggio * .62) * r.uniform(.85, 1.08)
        w = pezzo * r.uniform(.85, 1.2)
        s = np.array((-d[0] * .6 + r.uniform(-.3, .3), 1.0, -d[2] * .6 + r.uniform(-.3, .3)))
        p.cartoncino(c - np.array((0, w * .36, 0)) + (0, .06, 0), d + (0, .15, 0), s, w, w, uv=((0, 0), (1, 0), (1, 1), (0, 1)) if r.random() < .5 else ((1, 0), (0, 0), (0, 1), (1, 1)), normali=fuori)
    p.v = [np.array((q[0], max(-.10, q[1]), q[2])) for q in p.v]
    p.scrivi(nome, mat, tex)


def palma(seme):
    r, p = random.Random(seme), Pianta()
    for i in range(14):
        g, su = 2.399963 * i, .25 + 1.05 * (i / 13)
        d = np.array((math.cos(g) * math.cos(su), math.sin(su), math.sin(g) * math.cos(su)))
        w = r.uniform(.75, .95)
        p.cartoncino(d * .12 + (0, .02, 0), (-d[0] * math.sin(su), math.cos(su), -d[2] * math.sin(su)) if su < 1.4 else (d[0], 0, d[2]), d, w, w * 1.08, normali=lambda q: (q[0], q[1] + .25, q[2]))
    p.scrivi("arbusto_palma", "arb_palma_foglie", "arb_palma")


if __name__ == "__main__":
    ciuffo("arb_oleandro", 5, (22, 4.6), ((92, 116, 62), (108, 128, 74), (76, 102, 56)), fiori=15, quante=250)
    ciuffo("arb_lentisco", 6, (8, 4.4), ((82, 104, 50), (98, 112, 54), (70, 92, 46), (122, 118, 62)), quante=620)
    ventaglio("arb_palma", 7)
    cupola("arbusto_oleandro_1", "arb_oleandro_foglie", "arb_oleandro", 1, .95, 1.75, 13, 1.05)
    cupola("arbusto_oleandro_2", "arb_oleandro_foglie", "arb_oleandro", 2, 1.1, 1.45, 14, 1.05)
    cupola("arbusto_lentisco_1", "arb_lentisco_foglie", "arb_lentisco", 3, 1.0, 1.05, 13, .95)
    cupola("arbusto_lentisco_2", "arb_lentisco_foglie", "arb_lentisco", 4, .85, .80, 11, .85)
    palma(5)
