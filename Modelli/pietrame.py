"""
Muri di pietrame e ruderi: quello che serve alle torri costiere mezze crollate (torreuluzzo_torre e sorelle). La massa è scolpita a cubetti con
roccia.superficie; qui ci sono la texture delle pietre incastrate, le pietre in fuori sui muri, i sassi dei crolli, i cantonali a blocchi.

Coordinate del mondo di Blender: x, y = -d (d verso chi guarda la facciata), z in alto.
"""
import math
import os
import random

import numpy as np

import kit
import roccia
import scultura

_t = (1 + math.sqrt(5)) / 2
ICO = [(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]
FACCE = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10],
         [8, 6, 7], [9, 8, 1]]


def texture(nome, n=256, corsi=9, per_riga=6, seme=1, fuga=0.42, var=0.13, schiaccia=1.5, cartella=None):
    """pietre irregolari incastrate, a corsi storti, con la malta scura negli incavi; si ripete senza giunte."""
    rng = np.random.default_rng(seme)
    P = np.array([((i + 0.5 * (j % 2) + rng.uniform(-0.34, 0.34)) / per_riga % 1.0, (j + 0.5 + rng.uniform(-0.30, 0.30)) / corsi % 1.0) for j in range(corsi) for i in range(per_riga)])
    tono, tinta = 1 + rng.uniform(-var, var, len(P)), rng.uniform(-0.025, 0.025, len(P))
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = x + 0.006 * roccia.nuvole(rng, n, 300), y + 0.006 * roccia.nuvole(rng, n, 300)
    k = per_riga / corsi * schiaccia                          # pietre più larghe che alte
    a, b, chi = np.full((n, n), 9.0), np.full((n, n), 9.0), np.zeros((n, n), int)
    for i, (px, py) in enumerate(P):
        dx, dy = np.abs(x - px), np.abs(y - py)
        dx, dy = np.minimum(dx, np.abs(1 - dx)), np.minimum(dy, np.abs(1 - dy)) / k
        d = np.hypot(dx, dy)
        b = np.where(d < a, a, np.minimum(b, d))
        chi = np.where(d < a, i, chi)
        a = np.minimum(a, d)
    orlo = np.clip((b - a) * per_riga * 4.6, 0, 1)            # 0 nella fuga, 1 in mezzo alla pietra
    luce = fuga + (1.03 - fuga) * np.clip(orlo * 1.5, 0, 1) ** 0.8
    luce = luce * (1 + 0.07 * roccia.nuvole(rng, n, 25) * 0.5 + 0.06 * roccia.nuvole(rng, n, 900)) * np.where(orlo > 0.6, tono[chi], 1 + (tono[chi] - 1) * 0.6)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * luce[..., None]
    t[..., 0] *= 1 + tinta[chi]
    t[..., 2] *= 1 - tinta[chi]
    return roccia.immagine(nome, t, cartella or os.path.join(kit.HERE, "textures"))


def solo_urto(v, f):
    o = len(scultura._COLL["v"])
    scultura._COLL["v"].extend([tuple(p) for p in np.asarray(v).tolist()])
    scultura._COLL["f"].extend([[i + o for i in q] for q in np.asarray(f).tolist()])


def posa(v, t, m):
    """mesh a triangoli con un materiale per faccia."""
    for k in sorted(set(m)):
        i = np.nonzero(m == k)[0]
        usati, nuovi = np.unique(t[i], return_inverse=True)
        kit.add(k, [tuple(p) for p in v[usati].tolist()], nuovi.reshape(-1, 3).tolist())


def lontano(v, t, m):
    """la versione da lontano. Il verso è già quello giusto: scultura.lontano lo deciderebbe dalla facciata, e un volume chiuso si rovescerebbe a pezzi."""
    for k in sorted(set(m)):
        scultura._LONTANO.append((k, [tuple(p) for p in v.tolist()], t[m == k].tolist()))


def sasso(caso, x, y, z, r, mat, alto=1.0):
    """una pietra del crollo: venti facce storte, più larga che alta, mezza affondata."""
    a, b, g = r * caso.uniform(0.75, 1.3), r * caso.uniform(0.65, 1.0), caso.uniform(0, 6.3)
    e, c, s = r * caso.uniform(0.55, 0.85) * alto, math.cos(g), math.sin(g)
    v = []
    for p, q, w in ICO:
        k = caso.uniform(0.72, 1.12) / 1.9
        v.append((x + (p * a * c - q * b * s) * k, y + (p * a * s + q * b * c) * k, z + w * e * k))
    kit.add(mat, v, FACCE)


def semina(caso, v, t, quante, r0, r1, mats, fuori=0.25, vicino=0.55, tieni=None):
    """sassi sparsi sulle facce date (le rotture): un po' affondati, mai uno dentro l'altro. Rende quanti ne ha messi."""
    p = v[t]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(area[:, None] * 2, 1e-9)
    somma = np.cumsum(area)
    griglia, messi = {}, 0
    for _ in range(quante * 6):
        if messi >= quante:
            break
        i = int(np.searchsorted(somma, caso.uniform(0, somma[-1])))
        i = min(i, len(t) - 1)
        a, b = sorted((caso.random(), caso.random()))
        q = p[i][0] * a + p[i][1] * (b - a) + p[i][2] * (1 - b)
        if tieni and not tieni(q, n[i]):
            continue
        r = r0 + (r1 - r0) * caso.random() ** 1.6
        c = tuple(int(math.floor(s / r1)) for s in q)
        vicini = [w for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for w in griglia.get((c[0] + dx, c[1] + dy, c[2] + dz), ())]
        if any((q[0] - w[0]) ** 2 + (q[1] - w[1]) ** 2 + (q[2] - w[2]) ** 2 < (vicino * (r + w[3])) ** 2 for w in vicini):
            continue
        griglia.setdefault(c, []).append((*q, r))
        o = q + n[i] * r * fuori * caso.uniform(0.5, 1.2)
        sasso(caso, o[0], o[1], o[2], r, caso.choice(mats))
        messi += 1
    return messi


def in_fuori(caso, P, tieni, x0, x1, z0, z1, mats, passo=0.34, corso=0.27, quota=0.55, sporge=(0.025, 0.06)):
    """pietre del muro che sporgono: esagoni storti, a corsi. P(x, z, s) = punto della faccia alla sporgenza s; tieni(x, z) = lì c'è muro."""
    z, riga, quante = z0, 0, 0
    while z < z1:
        x = x0 + caso.uniform(0, passo)
        while x < x1:
            l, a = passo * caso.uniform(0.36, 0.62), corso * caso.uniform(0.34, 0.50)
            if caso.random() < quota and all(tieni(x + i * l, z + j * a) for i in (-1, 1) for j in (-1, 1)):
                k, s, g = 6, caso.uniform(*sporge), caso.uniform(-0.25, 0.25)
                giro = [(f * l * math.cos(2 * math.pi * j / k + g), f * a * math.sin(2 * math.pi * j / k + g)) for j in range(k) for f in (caso.uniform(0.82, 1.12),)]
                v = [P(x + p, z + q, -0.03) for p, q in giro] + [P(x + p * 0.74, z + q * 0.74, s * caso.uniform(0.7, 1.15)) for p, q in giro]
                kit.add(caso.choice(mats), v, [[j, (j + 1) % k, k + (j + 1) % k, k + j] for j in range(k)] + [list(range(k, 2 * k))])
                quante += 1
            x += passo * caso.uniform(0.85, 1.25)
        z += corso
        riga += 1
    return quante


def cantonale(caso, mats, H, sx, sy, z0, z1, corso=0.31, lungo=0.98, corto=0.56, fuori=0.018, salta=0.0, dentro=0.30):
    """blocchi squadrati a L incastrati sullo spigolo (sx, sy) di una torre quadrata a scarpa: H(z) = mezzo lato. Un corso lungo da una parte, il dopo dall'altra."""
    n = max(1, round((z1 - z0) / corso))
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n + 0.007, z0 + (z1 - z0) * (i + 1) / n - 0.007
        if caso.random() < salta:
            continue
        la, lb = (lungo, corto) if i % 2 else (corto, lungo)
        la, lb, s = la * caso.uniform(0.88, 1.1), lb * caso.uniform(0.88, 1.1), fuori + caso.uniform(-0.008, 0.010)
        v = []
        for z in (a, b):
            h = H(z) + s
            v += [(sx * p, sy * q, z) for p, q in ((h, h), (h - la, h), (h - la, h - dentro), (h - dentro, h - dentro), (h - dentro, h - lb), (h, h - lb))]
        f = [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)] + [[6, 7, 8, 9], [6, 9, 10, 11], [3, 2, 1, 0], [5, 4, 3, 0]]
        if sx * sy < 0:
            f = [q[::-1] for q in f]
        kit.add(caso.choice(mats), v, f)


def ciuffo(caso, mat, x, y, z, alto, largo, fili=7):
    """erba secca a ciuffi: lame a triangolo, si vedono dai due lati."""
    for _ in range(fili):
        g, e, l = caso.uniform(0, 6.3), caso.uniform(0.15, 0.75), alto * caso.uniform(0.65, 1.15)
        a, b, w = x + caso.uniform(-0.4, 0.4) * largo, y + caso.uniform(-0.4, 0.4) * largo, caso.uniform(0.012, 0.022)
        p, q = (a - w * math.sin(g), b + w * math.cos(g), z - 0.05), (a + w * math.sin(g), b - w * math.cos(g), z - 0.05)
        c = (a + e * l * math.cos(g), b + e * l * math.sin(g), z + l * (1 - 0.35 * e))
        kit.add(mat, [p, q, c, (a - 0.02 * math.cos(g), b - 0.02 * math.sin(g), z - 0.05)], [[0, 1, 2], [1, 3, 2], [3, 0, 2]])
