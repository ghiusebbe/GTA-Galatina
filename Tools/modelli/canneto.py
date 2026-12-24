#!/usr/bin/env python3
"""
Canne di palude (la cannuccia attorno al laghetto della cava di bauxite), senza Blender (numpy e pillow):

    python3 Tools/modelli/canneto.py

  Props/canne_1.json, canne_2.json     ciuffi larghi circa 2,6 m e alti 3: ventagli di foglie incrociati, ritagliati
  Textures/props/canne.png             il ventaglio: steli, foglie lunghe che piegano, pennacchi

Assi come nel gioco: y in alto con lo zero a terra. Li posa il campo `arredi` di un luogo.
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")
W, H, K = 256, 256, 4


def texture():
    rng = np.random.default_rng(12)
    im = Image.new("RGBA", (W * K, H * K), (104, 118, 58, 0))
    d = ImageDraw.Draw(im)
    for i in range(95):
        dietro = i < 45
        x = rng.uniform(0.04, 0.96) * W * K
        alto = rng.uniform(0.45, 0.99) * H * K * (1 - 0.9 * abs(x / (W * K) - 0.5) ** 1.6)
        piega = (rng.uniform(-0.07, 0.07) + 0.16 * (x / (W * K) - 0.5)) * W * K
        base = np.array((70, 82, 38) if dietro else (124, 140, 68)) * rng.uniform(0.85, 1.15)
        if rng.random() < 0.22:
            base = np.array((176, 156, 98)) * rng.uniform(0.85, 1.05)                  # canne secche dell'anno prima
        punto = lambda t: (x + piega * t * t, H * K - 1 - alto * t)
        q = [punto(t) for t in np.linspace(0, 1, 9)]
        d.line(q, fill=tuple(int(c) for c in base * 0.9) + (255,), width=7, joint="curve")
        for t in np.sort(rng.uniform(0.18, 0.95, 7)):                                   # foglie a nastro, alterne, che ricadono
            a, b = punto(t)
            s, l = rng.choice((-1, 1)), rng.uniform(0.05, 0.10) * W * K
            f = [(a, b), (a + s * l * 0.45, b - l * 1.3), (a + s * l, b - l * rng.uniform(1.5, 2.6))]
            d.polygon([f[0], (f[1][0] - 7 * s, f[1][1] - 5), f[2], (f[1][0] + 7 * s, f[1][1] + 7)], fill=tuple(int(c) for c in np.clip(base * rng.uniform(0.85, 1.25), 0, 255)) + (255,))
        if rng.random() < 0.45:                                                       # pennacchio
            a, b = punto(1.0)
            for _ in range(16):
                u, v = rng.uniform(-14, 14), rng.uniform(-8, 60)
                d.ellipse((a + u * (v + 20) / 60 - 5, b + v - 8, a + u * (v + 20) / 60 + 5, b + v + 8), fill=(168, 144, 104, 255))
    a = np.asarray(im.resize((W, H), Image.BOX)).astype(float)
    y = np.linspace(1.06, 0.55, H)[:, None, None]                                     # più scuro in basso, dove la luce non arriva
    m = a[..., 3:] / 255
    pieno = np.asarray(im)[np.asarray(im)[..., 3] > 0][:, :3].mean(0)
    c = np.where(m > 0.02, a[..., :3], pieno) * y
    out = np.concatenate([np.clip(c, 0, 255), np.where(m > 0.42, 255.0, 0.0)], -1).astype("u1")
    Image.fromarray(out, "RGBA").save(os.path.join(R, "Textures", "props", "canne.png"), optimize=True)


def ciuffo(nome, seme, tinta):
    rng = np.random.default_rng(seme)
    v, n, uv, t = [], [], [], []
    for i in range(6):
        a = math.pi * i / 6 + rng.uniform(-0.2, 0.2)
        cx, cz = rng.uniform(-0.45, 0.45, 2)
        l, h = rng.uniform(1.05, 1.35), rng.uniform(2.5, 3.2)
        ux, uz = math.cos(a), math.sin(a)
        px, pz = rng.uniform(-0.25, 0.25, 2)                                          # il ventaglio pende un po'
        o = len(v) // 3
        g = rng.random() < 0.5
        for s, k in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
            v += [round(cx + ux * l * s + px * k, 3), round(h * k - 0.12, 3), round(cz + uz * l * s + pz * k, 3)]
            n += [round(-uz * 0.25, 3), 0.95, round(ux * 0.25, 3)]                        # luce dall'alto, come le chiome
            uv += [round((s + 1) / 2 if g else (1 - s) / 2, 3), k]
        t += [o, o + 2, o + 1, o, o + 3, o + 2, o, o + 1, o + 2, o, o + 2, o + 3]         # due facce
    j = {"materials": [{"name": "canne", "color": tinta, "tex": "props/canne", "cutout": True}], "parts": [{"m": 0, "v": v, "n": n, "uv": uv, "t": t}]}
    with open(os.path.join(R, "Props", nome + ".json"), "w", newline="\n") as f:
        json.dump(j, f, separators=(",", ":"))
    print(nome, len(t) // 3, "triangoli")


if __name__ == "__main__":
    texture()
    ciuffo("canne_1", 5, [1, 1, 1])
    ciuffo("canne_2", 9, [1.0, 0.94, 0.74])
