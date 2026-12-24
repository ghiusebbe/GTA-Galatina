#!/usr/bin/env python3
"""
Parete di una cava di pietra leccese (World/Mura.cs, strati di genere "cava"): la roccia tagliata a macchina, liscia e verticale, coi
segni orizzontali della sega a ogni bancata, le macchie grigie dell'acqua che cola dall'alto e qualche fascia più ocra.

    python3 Tools/modelli/cava.py        # scrive Assets/Salento/Resources/Salento/Textures/cava.png

La texture copre 4 metri e ha 12 bancate, come mura.png: Mura.Muro la sposta di quattro in quattro senza che si veda.
Tutta disegnata qui, nessuna foto. Richiede numpy e pillow.
"""
import os

import numpy as np
from PIL import Image

S = 256
USCITA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento", "Textures", "cava.png")
caso = np.random.default_rng(41)


def nuvole(fx, fy, ottave=4):
    """Rumore morbido da 0 a 1 che si ripete ai bordi: fx e fy macchie per lato."""
    u, v = np.meshgrid(np.arange(S) / S, np.arange(S) / S)
    tot, peso = np.zeros((S, S)), 0.0
    for o in range(ottave):
        nx, ny, p = fx * 2 ** o, fy * 2 ** o, 0.5 ** o
        g = caso.random((ny, nx))
        x, y = u * nx, v * ny
        i, j = x.astype(int), y.astype(int)
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        q = lambda di, dj: g[(j + dj) % ny, (i + di) % nx]
        tot += p * ((q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b)
        peso += p
    return tot / peso


def main():
    y = np.arange(S)
    banco = y * 12 // S                                                # 12 bancate da 33 cm
    tono = caso.uniform(0.94, 1.05, 12)[banco][:, None, None]
    ocra = np.where(caso.random(12) < 0.25, 1.0, 0.0)[banco][:, None, None]
    im = np.array((252, 240, 210), float) * tono * (1 - 0.16 * ocra * (1 - np.array((0.95, 0.75, 0.35))))
    im = np.broadcast_to(im, (S, S, 3)).copy()
    im *= (0.90 + 0.20 * nuvole(3, 5))[..., None]                      # la pietra non è mai tutta uguale
    im *= (0.965 + 0.07 * nuvole(4, 64, 1))[..., None]                 # denti della sega: righe sottili
    dentro = (y * 12 / S) % 1.0
    solco = np.clip(1 - np.minimum(dentro, 1 - dentro) * S / 12 / 1.1, 0, 1)[:, None] * (0.55 + 0.45 * nuvole(5, 12, 2))
    im *= (1 - 0.34 * solco)[..., None]                                # il segno fra una bancata e l'altra
    colate = np.clip((nuvole(14, 1, 3) - 0.52) / 0.22, 0, 1) * np.clip((nuvole(3, 2) - 0.35) / 0.3, 0, 1)
    im = im * (1 - 0.34 * colate[..., None]) + np.array((112, 106, 92)) * 0.34 * colate[..., None]
    im += caso.normal(0, 3.5, (S, S, 1))
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(USCITA)
    print("scritto", os.path.normpath(USCITA))


if __name__ == "__main__":
    main()
