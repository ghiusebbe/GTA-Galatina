#!/usr/bin/env python3
"""
Asfalto, muretti a secco, coppi e prato, tre versioni ciascuno, con il loro rilievo (_n) e i .meta.
Tutto disegnato qui; solo il prato parte da una foto CC0 di Poly Haven (ref_textures/ph/coast_sand_rocks_02.jpg).
Chi usa quale versione lo decide SalentoMaterials.cs (AsfaltoDi, PietraSeccaDi, CoppiDi, PratoDi).

  asfalto (consumato), asfalto_nuovo   256 px = 10 m
  asfalto_rattoppato   512 px = 20 m (così le toppe si ripetono meno)
  muretto (calcare chiaro), muretto_dorato, muretto_vecchio  256 px = 2 m di lunghezza x 1 m di altezza
  coppi_tetto, coppi_nuovi, coppi_vecchi                    256 px = 2,86 m; in alto nell'immagine c'è il colmo
  prato (misto), prato_verde, prato_secco                   256 px = 4 m
"coppi.png" è un'altra cosa: è il tetto della Basilica di Santa Caterina, con i coppi per traverso. Non si tocca.

Uso:  python3 Tools/genera_texture_suoli.py [cartella di uscita]     (serve numpy e pillow)
"""
import os
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Textures")
PRATO = os.path.join(HERE, "ref_textures", "ph", "coast_sand_rocks_02.jpg")
N = 512                                   # si disegna al doppio e si riduce a 256
YY, XX = np.mgrid[0:N, 0:N].astype(float)


def C(r, g, b):
    return np.array((r, g, b)) / 255.0


def rumore(beta, seme, N=N):
    """Rumore che si ripete senza giunte, media 0 e deviazione 1: beta alto = macchie larghe, 0 = grana."""
    f = np.fft.fft2(np.random.default_rng(seme).normal(size=(N, N)))
    k = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None]) * N
    k[0, 0] = 1
    f *= k ** -beta
    f[0, 0] = 0
    a = np.fft.ifft2(f).real
    return a / a.std()


def mescola(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def scala(a, k):
    return a * k[..., None]


def coppi(tinte, licheni, sporco, seme):
    """14 file di coppi da 20 cm che scendono verso il basso dell'immagine, 8 corsi."""
    rng = np.random.default_rng(seme)
    nc, nr = 14, 8
    u = XX / N * nc
    col = np.floor(u).astype(int)
    v = (YY / N * nr + rng.uniform(-.07, .07, nc)[col]) % nr
    riga = np.floor(v).astype(int) % nr
    fv = v - np.floor(v)
    x = (u - col - .5) * 2
    w = .68 + .06 * fv                    # il coppo si allarga verso la gronda
    h = np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1))
    sopra = np.abs(x) < w
    a = (np.array(tinte)[rng.integers(0, len(tinte), (nr, nc))] * rng.uniform(.94, 1.05, (nr, nc, 1)))[riga, col]
    luce = np.where(sopra, .64 + .40 * h - .08 * x, .42 + .12 * np.abs(x))
    luce = luce * np.where(fv > .93, .64, 1) * np.where(fv < .10, .78 + 2.2 * fv, 1)
    a = scala(a, luce)
    a = mescola(a, scala(np.broadcast_to(C(172, 164, 132), a.shape), luce), (rumore(1.0, seme + 1) * .5 - .6 + licheni) * sopra)
    a = scala(a, 1 - sporco * np.clip(rumore(1.2, seme + 2) * .5, 0, 1))
    return scala(a, 1 + .05 * rumore(.2, seme + 3))


def muretto(tinte, licheni, muschio, seme):
    """Pietre posate a secco, in piano, grandi e piccole mescolate. Si lavora in metri: 2 x 1, ripetibile."""
    rng = np.random.default_rng(seme)
    X = XX / N * 2 + .010 * rumore(1.5, seme + 1)
    Y = YY / N + .010 * rumore(1.5, seme + 2)
    pietre = []                           # x, y, mezza larghezza, mezza altezza
    for lato, quante in ((.17, 14), (.12, 45), (.075, 150), (.045, 500)):
        for _ in range(quante):
            px, py, l, h = rng.uniform(0, 2), rng.uniform(0, 1), lato * rng.uniform(.8, 1.2), lato * rng.uniform(.42, .68)
            if all((abs((px - q[0] + 1) % 2 - 1) / (l + q[2])) ** 2 + (abs((py - q[1] + .5) % 1 - .5) / (h + q[3])) ** 2 > .80
                   for q in pietre):
                pietre.append((px, py, l, h))
    d1 = np.full((N, N), 99.0)
    d2 = d1.copy()
    idx = np.zeros((N, N), int)
    sx, sy = np.zeros((N, N)), np.zeros((N, N))
    for i, (px, py, l, h) in enumerate(pietre):
        dx, dy = (X - px + 1) % 2 - 1, (Y - py + .5) % 1 - .5
        g = rng.uniform(-.22, .22)        # appena storta; faccia squadrata (esponente 2,8)
        rx, ry = dx * np.cos(g) + dy * np.sin(g), dy * np.cos(g) - dx * np.sin(g)
        d = ((np.abs(rx) / l) ** 2.8 + (np.abs(ry) / h) ** 2.8) ** (1 / 2.8) * h - h
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d))
        idx, sx, sy = np.where(m, i, idx), np.where(m, rx / l, sx), np.where(m, ry / h, sy)
        d1 = np.minimum(d1, d)
    n = len(pietre)
    fuga = .003 + .004 * np.clip(rumore(1.0, seme + 3), -1, 2)
    s = np.clip((d2 - d1 - fuga) / .016, 0, 1)
    s = s * s * (3 - 2 * s)
    a = (np.array(tinte)[rng.integers(0, len(tinte), n)] * rng.uniform(.84, 1.06, (n, 1)))[idx]
    incl = rng.uniform(-.09, .09, n)[idx]                 # ogni faccia guarda da una parte diversa
    luce = .97 - .13 * np.clip(sy, -1.2, 1.2) + incl * np.clip(sx, -1.2, 1.2)
    a = scala(a, luce * (1 + .07 * rumore(.9, seme + 4) + .03 * rumore(0, seme + 5)))
    a = mescola(a, C(118, 116, 100), (rumore(1.0, seme + 6) * .6 - 1.0 + licheni) * .8)
    a = mescola(a, C(196, 160, 82), (rumore(1.1, seme + 7) * .6 - 1.25 + licheni * .6) * .8)
    a = mescola(np.broadcast_to(C(74, 66, 55), a.shape), a, s)
    if muschio:                           # erba e muschio nelle fughe
        a = mescola(a, C(98, 106, 58), (1 - s) * (rumore(1.0, seme + 8) * .6 + .1) * muschio)
    return a


def asfalto(tinta, grana, crepe, toppe, seme, N=N):
    """51 punti per metro. 'toppe' = (buche tappate, rappezzi, scavi): macchie irregolari, mai rettangoli."""
    rng = np.random.default_rng(seme)
    YY, XX = np.mgrid[0:N, 0:N].astype(float)
    a = scala(np.ones((N, N, 3)) * tinta, 1 + .016 * rumore(1.2, seme + 1, N) + .03 * rumore(.5, seme + 2, N))
    storto = rumore(1.3, seme + 4, N)     # sposta i bordi delle toppe (largo) e li sbriciola (fine)
    fine = rumore(.7, seme + 5, N)
    macchia = rumore(1.0, seme + 6, N)

    def linea(q, spessore):
        """Linea spezzata, ripetuta ai bordi così la texture si cuce."""
        im = Image.new("L", (N, N), 0)
        d = ImageDraw.Draw(im)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d.line([(X + ox, Y + oy) for X, Y in q], fill=255, width=spessore, joint="curve")
        return np.asarray(im) / 255.0

    def cammino(passi, passo, curva):
        p, an = rng.uniform(0, N, 2), rng.uniform(0, 6.28)
        q = [tuple(p)]
        for _ in range(passi):
            an += rng.normal(0, curva)
            p = p + passo * np.array((np.cos(an), np.sin(an)))
            q.append(tuple(p))
        return q

    def rappezza(a, dentro):
        """dentro: distanza dal bordo in punti, positiva nella toppa."""
        dentro = dentro + 2.2 * fine
        m = np.clip(dentro / 5 + .5, 0, 1) * np.clip(.85 + .12 * macchia, .4, 1)     # consumata a chiazze
        k = rng.uniform(.74, .90) if rng.random() < .75 else rng.uniform(1.05, 1.12)
        a = scala(a, 1 + (k - 1) * m)
        bordo = np.exp(-(dentro / 2.5) ** 2) * np.clip(.35 + .5 * macchia, 0, 1)     # bitume, non dappertutto
        return mescola(a, C(56, 55, 54), .45 * bordo)

    buche, rappezzi, scavi = toppe
    for t in range(scavi):                # scavo per un tubo: striscia che serpeggia, larga mezzo metro circa
        im = Image.fromarray((linea(cammino(int(rng.integers(9, 16)), 32, .16), 3) * 255).astype("uint8"))
        largo = rng.uniform(11, 16)
        # distanza dalla linea, contata allargandola un punto alla volta
        g = np.asarray(im) > 127
        dist = np.where(g, 0.0, 99.0)
        for passo in range(1, 26):
            v = g | np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1)
            if passo % 2:
                v = v | np.roll(np.roll(g, 1, 0), 1, 1) | np.roll(np.roll(g, -1, 0), -1, 1) \
                      | np.roll(np.roll(g, 1, 0), -1, 1) | np.roll(np.roll(g, -1, 0), 1, 1)
            dist[v & ~g] = passo
            g = v
        a = rappezza(a, largo - dist + 3 * storto)
    for t in range(buche + rappezzi):
        x, y = rng.uniform(0, N, 2)
        raggio = rng.uniform(9, 24) if t < buche else rng.uniform(32, 68)
        lungo, g = rng.uniform(1.0, 2.1), rng.uniform(0, 3.14)
        dx, dy = (XX - x + N / 2) % N - N / 2, (YY - y + N / 2) % N - N / 2
        rx, ry = dx * np.cos(g) + dy * np.sin(g), dy * np.cos(g) - dx * np.sin(g)
        an = np.arctan2(ry * lungo, rx)
        onda = sum(rng.uniform(-.16, .16) * np.cos(n * an + rng.uniform(0, 6.28)) for n in (2, 3, 4, 5))
        a = rappezza(a, raggio * (1 + onda + .13 * storto) - np.hypot(rx / lungo, ry) * 1.25)
    for _ in range(crepe):
        a = mescola(a, C(52, 51, 50), .4 * linea(cammino(int(rng.integers(8, 20)), 7, .45), 2))
    return scala(a, 1 + grana * rumore(0, seme + 3, N))


def prato(verde, secco, quota, seme):
    a = np.asarray(Image.open(PRATO).convert("RGB").resize((N, N), Image.BOX)) / 255.0
    g = a @ np.array((.3, .59, .11))
    k = g / g.mean()
    # l'erba è dove la foto è verde; il resto (terra e sassi) resta, solo più caldo
    erba = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2])) * 14 + .95, 0, 1)
    ciuffi = mescola(np.broadcast_to(verde, a.shape), secco, quota + .30 * rumore(1.1, seme))
    ciuffi = scala(ciuffi, .35 + .65 * k)
    terra = scala(np.broadcast_to(C(150, 136, 104), a.shape), .3 + .7 * k)
    return mescola(terra, ciuffi, erba * .9)


CALCARE = [C(206, 198, 178), C(190, 182, 164), C(216, 207, 184), C(180, 174, 158), C(206, 192, 162)]
DORATO = [C(210, 184, 138), C(196, 170, 124), C(218, 196, 152), C(188, 164, 124), C(204, 188, 156)]
VECCHIO = [C(172, 166, 148), C(156, 150, 134), C(182, 174, 152), C(146, 142, 130), C(174, 160, 132)]
TERRA = [C(192, 126, 90), C(186, 116, 80), C(200, 140, 102), C(178, 108, 76), C(196, 146, 110), C(188, 120, 84)]
NUOVI = [C(196, 112, 74), C(190, 106, 70), C(202, 120, 80), C(186, 102, 68)]
SCOLORITI = [C(182, 138, 104), C(170, 120, 90), C(192, 156, 122), C(158, 110, 84), C(186, 148, 118), C(168, 132, 106)]

# nome -> (disegno, forza del rilievo come in Tools/normal_map.py; 0 = senza)
TUTTE = {
    "asfalto": (lambda: asfalto(C(98, 97, 95), .13, 9, (0, 0, 0), 11), 1.5),
    "asfalto_nuovo": (lambda: asfalto(C(74, 74, 75), .11, 0, (0, 0, 0), 31), 1.5),
    "asfalto_rattoppato": (lambda: asfalto(C(106, 104, 100), .14, 60, (22, 7, 2), 51, 1024), 1.5),
    "muretto": (lambda: muretto(CALCARE, .25, 0, 3), 3.0),
    "muretto_dorato": (lambda: muretto(DORATO, .15, 0, 23), 3.0),
    "muretto_vecchio": (lambda: muretto(VECCHIO, .65, 1.0, 43), 3.0),
    "coppi_tetto": (lambda: coppi(TERRA, .25, .35, 5), 2.5),
    "coppi_nuovi": (lambda: coppi(NUOVI, 0, .12, 25), 2.5),
    "coppi_vecchi": (lambda: coppi(SCOLORITI, .55, .28, 45), 2.5),
    "prato": (lambda: prato(C(118, 128, 68), C(178, 162, 102), .45, 21), 0),
    "prato_verde": (lambda: prato(C(98, 122, 58), C(150, 152, 84), .25, 22), 0),
    "prato_secco": (lambda: prato(C(150, 142, 82), C(196, 176, 116), .70, 23), 0),
}


def normali(img, forza):
    """Come Tools/normal_map.py (che gira solo in Blender): scuro = incavato; righe dall'alto, quindi dy cambia segno."""
    alt = img @ np.array((.3, .59, .11))
    for _ in range(2):
        alt = (alt + np.roll(alt, 1, 0) + np.roll(alt, -1, 0) + np.roll(alt, 1, 1) + np.roll(alt, -1, 1)) / 5
    dx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * .5 * forza
    dy = (np.roll(alt, 1, 0) - np.roll(alt, -1, 0)) * .5 * forza
    n = np.stack([-dx, -dy, np.ones_like(alt)], axis=-1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def meta(png, modello):
    """.meta copiato da una texture dello stesso tipo, con un guid suo (sempre lo stesso per lo stesso nome)."""
    if os.path.exists(png + ".meta"):
        return
    testo = open(os.path.join(TEX, modello + ".png.meta"), encoding="utf-8").read()
    guid = "%032x" % random.Random(os.path.basename(png)).getrandbits(128)
    with open(png + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else TEX
    os.makedirs(out, exist_ok=True)
    for nome, (disegna, forza) in TUTTE.items():
        im = Image.fromarray((np.clip(disegna(), 0, 1) * 255).round().astype("uint8"))
        im = im.resize((im.width // 2, im.height // 2), Image.BOX)
        png = os.path.join(out, nome + ".png")
        im.save(png)
        meta(png, "muretto")
        if forza:
            n = normali(np.asarray(im) / 255.0, forza)
            Image.fromarray((n * 255).round().astype("uint8")).save(png[:-4] + "_n.png")
            meta(png[:-4] + "_n.png", "muretto_n")
        print("texture:", nome)


if __name__ == "__main__":
    main()
