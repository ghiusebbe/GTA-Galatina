"""Disegna le nuvole del cielo (shader Salento/Cielo): tutto dal caso fisso, nessuna foto.

    python3 Tools/genera_cielo.py          (sul PC: blender -b --python Tools/genera_cielo.py)

Scrive in Assets/Salento/Resources/Salento/Textures/:
  nuvole.png   2048 x 256, giro d'orizzonte: 360 gradi in largo (si ripete), da 0 a 45 gradi di altezza.
               R = luce della nuvola (bassa = pancia in ombra), G = quanto copre
  velo.png     256 x 256, si ripete da ogni lato, visto da sotto.
               R = veli alti e sottili, G = coltre delle giornate coperte
I colori li mette il gioco (SalentoAtmosphere), secondo l'ora e il meteo.
"""
import os
import struct
import zlib

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Textures")
LARGO, ALTO, GRADI = 2048, 256, 45.0
FINE = 2                                                   # si disegna al doppio e si rimpicciolisce: bordi morbidi


def scrivi_png(nome, a):
    """a: righe x colonne x 3, da 0 a 1, riga 0 in alto. Senza Pillow, che nel Python di Blender non c'è."""
    b = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = b.shape[:2]
    righe = np.concatenate([np.zeros((h, 1), np.uint8), b.reshape(h, -1)], axis=1).tobytes()

    def pezzo(tipo, dati):
        return struct.pack(">I", len(dati)) + tipo + dati + struct.pack(">I", zlib.crc32(tipo + dati))
    with open(os.path.join(USCITA, nome), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + pezzo(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + pezzo(b"IDAT", zlib.compress(righe, 9)) + pezzo(b"IEND", b""))


def rumore(rng, h, w, celle_y, celle_x):
    """rumore morbido da 0 a 1 che si ripete in tutte e due le direzioni."""
    g = rng.random((celle_y, celle_x))
    y, x = np.arange(h) * celle_y / h, np.arange(w) * celle_x / w
    iy, ix = y.astype(int), x.astype(int)
    fy, fx = y - iy, x - ix
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None, :]
    iy1, ix1 = (iy + 1) % celle_y, (ix + 1) % celle_x
    su = g[np.ix_(iy, ix)] * (1 - fx) + g[np.ix_(iy, ix1)] * fx
    giu = g[np.ix_(iy1, ix)] * (1 - fx) + g[np.ix_(iy1, ix1)] * fx
    return su * (1 - fy) + giu * fy


def frattale(rng, h, w, cy, cx, ottave, calo=0.5):
    tot, peso, k = np.zeros((h, w)), 0.0, 1.0
    for o in range(ottave):
        tot += rumore(rng, h, w, cy << o, cx << o) * k
        peso += k
        k *= calo
    return tot / peso


def sfuma(a, r):
    """sfocatura a scatola ripetuta tre volte (quasi gaussiana); in largo si ripete, in alto si ferma al bordo."""
    if r < 1:
        return a
    for _ in range(3):
        for asse, modo in ((1, "wrap"), (0, "edge")):
            p = np.pad(a, [(r + 1, r) if i == asse else (0, 0) for i in range(2)], mode=modo).cumsum(axis=asse)
            n = a.shape[asse]
            a = (np.take(p, np.arange(2 * r + 1, n + 2 * r + 1), asse) - np.take(p, np.arange(n), asse)) / (2 * r + 1)
    return a


def gradino(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cumuli():
    """nuvole di bel tempo: mucchi di sbuffi con la base piatta, piccoli e fitti all'orizzonte, grandi e radi in alto."""
    rng = np.random.default_rng(1974)
    w, h = LARGO * FINE, ALTO * FINE
    ppg = w / 360.0                                        # pixel per grado
    onda_x = (frattale(rng, h, w, 12, 96, 5, 0.42) - 0.5) * 3.2 * ppg
    onda_y = (frattale(rng, h, w, 12, 96, 5, 0.42) - 0.5) * 2.6 * ppg
    luce, copre = np.zeros((h, w)), np.zeros((h, w))

    nuvole = []                                            # (azimut, base, larghezza, altezza) in gradi, dalle lontane alle vicine
    for base, quante, largo, alto in ((3.2, 26, (5, 13), 0.24), (7.5, 15, (9, 20), 0.30), (14.5, 9, (14, 30), 0.33), (25.0, 5, (18, 34), 0.30)):
        for i in range(quante):
            lg = rng.uniform(*largo)
            nuvole.append(((i + rng.uniform(0.0, 0.85)) * 360 / quante, base + rng.uniform(-0.8, 1.6) * (base / 9 + 0.4), lg, lg * alto * rng.uniform(0.75, 1.3)))
    for az, base, lg, al in nuvole:
        W, H = lg * ppg, al * ppg
        cx, cy = az * ppg, base * ppg
        # riquadro di lavoro, con le colonne che girano attorno
        m = int(0.35 * W + 3 * ppg)
        cols = np.arange(int(cx - W / 2) - m, int(cx + W / 2) + m)
        r0, r1 = max(0, int(cy - 0.3 * H - 2 * ppg)), min(h, int(cy + 1.7 * H + 3 * ppg))
        if r1 <= r0:
            continue
        righe = np.arange(r0, r1)
        ci = cols % w
        X = cols[None, :] + onda_x[np.ix_(righe, ci)] * min(1.0, al / 5)
        Y = righe[:, None] + onda_y[np.ix_(righe, ci)] * min(1.0, al / 5)
        z = np.full(X.shape, -1e3)
        cime = [(rng.uniform(-0.34, 0.34), rng.uniform(0.45, 1.0), rng.uniform(0.10, 0.20)) for _ in range(rng.integers(3, 6))]
        for _ in range(int(110 + 7 * lg)):
            t = rng.uniform(-0.5, 0.5)
            busta = max(0.20, max(a * np.exp(-((t - c) / b) ** 2) for c, a, b in cime)) * (1 - (2 * t) ** 4)
            q = rng.random() ** 0.8
            r = H * (0.07 + 0.19 * rng.random() ** 1.6) * (1.25 - 0.55 * q)
            px, py, pz = cx + t * W, cy + q * busta * H, rng.normal(0, 0.16) * H + (1 - q) * 0.16 * H
            d2 = r * r - (X - px) ** 2 - (Y - py) ** 2
            z = np.where(d2 > 0, np.maximum(z, pz + np.sqrt(np.maximum(d2, 0))), z)
        piena = (z > -900).astype(float)
        zz = np.where(z > -900, z, -0.35 * H)
        lam = 0
        for sfoca, quanto in ((0.012, 0.45), (0.07, 0.55)):                         # sbuffi piccoli e forma grande
            zl = sfuma(zz, max(1, int(sfoca * H)))
            gy, gx = np.gradient(zl)
            lam = lam + quanto * (-gx * 0.34 - gy * 0.78 + 0.52) / np.sqrt(gx * gx + gy * gy + 1)   # luce dall'alto, un po' di fianco
        incavi = np.clip((sfuma(zz, max(1, int(0.012 * H))) - sfuma(zz, max(2, int(0.10 * H)))) / (0.16 * H), -1, 1)
        quota = gradino(-0.05, 0.75, (Y - cy) / (0.62 * H))
        lu = 0.13 + 0.42 * np.clip(lam, -0.3, 1) + 0.46 * quota + 0.12 * incavi
        co = sfuma(piena, max(1, int(0.035 * H)))
        sfilaccia = frattale(rng, len(righe), len(cols), 5, max(6, int(lg)), 5, 0.6) - 0.5
        co = gradino(0.22, 0.95, co + sfilaccia * 1.5 * co * (1 - co) * 2)
        co = co * gradino(-0.12 * H, 0.10 * H, Y - cy + sfilaccia * 0.25 * H)       # base piatta, sfilacciata
        co *= 0.80 + 0.20 * quota
        ix = np.ix_(righe, ci)
        luce[ix] = luce[ix] * (1 - co) + np.clip(lu, 0, 1) * co
        copre[ix] = 1 - (1 - copre[ix]) * (1 - co)
    luce = np.where(copre > 1e-3, luce / np.maximum(copre, 1e-3), 0)
    # attorno alle nuvole la luce continua quella del bordo: niente aloni scuri quando la scheda video sfuma i pixel
    pes = sfuma(copre, 8)
    luce = luce * np.minimum(1, copre * 8) + np.where(pes > 1e-4, sfuma(luce * copre, 8) / np.maximum(pes, 1e-4), 0.8) * (1 - np.minimum(1, copre * 8))

    def met(a):
        return a.reshape(ALTO, FINE, LARGO, FINE).mean(axis=(1, 3))[::-1]           # riga 0 = in alto
    return np.stack([met(luce), met(copre), np.zeros((ALTO, LARGO))], axis=2)


def velo():
    rng = np.random.default_rng(7)
    n = 256
    base = frattale(rng, n, n, 3, 3, 6, 0.55)
    coltre = np.clip((base - base.min()) / (base.max() - base.min()), 0, 1)
    fili = frattale(rng, n, n, 12, 2, 4, 0.55) * 0.6 + frattale(rng, n, n, 3, 3, 3) * 0.4                 # stirati dal vento
    fili = np.clip((fili - fili.min()) / (fili.max() - fili.min()), 0, 1)
    return np.stack([fili, coltre, np.zeros((n, n))], axis=2)


if __name__ == "__main__":
    scrivi_png("nuvole.png", cumuli())
    scrivi_png("velo.png", velo())
    print("nuvole.png e velo.png scritte")
