#!/usr/bin/env python3
"""
Faro di Santa Maria di Leuca (1864-1866), senza Blender: torre ottagonale bianca e liscia su un edificio a due piani.

    python3 Tools/modelli/leuca_faro.py            # rifà Assets/Salento/Modelli/leuca_faro.fbx e le sue texture

Misure dalle foto (Tools/sorgenti/leuca_faro/LEGGIMI.md). Si ragiona guardando la porta, che dà sul piazzale: u a destra (ovest),
h in alto, d verso chi guarda (nord); d = 0 è il filo della facciata, la torre sta 10 m più indietro, verso il mare.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "..")]
from fbx_modello import Mesh, riscrivi, texture  # noqa: E402
from gallipoli_mercato import nuvole  # noqa: E402

FBX = os.path.join(QUI, "..", "..", "Assets", "Salento", "Modelli", "leuca_faro.fbx")
# metri est e nord dal punto del luogo: gli angoli della facciata verso il piazzale (OpenStreetMap)
OVEST, EST = np.array((-10.9, 12.3)), np.array((12.1, 9.5))
MEZZO = (OVEST + EST) / 2
EU = (OVEST - EST) / np.linalg.norm(OVEST - EST)
ED = np.array((EU[1], -EU[0]))
W, FONDO, SP, SPL = 11.59, 12.9, .70, 3.55       # mezza facciata, profondità, corpo dietro che sporge verso il mare e sua mezza larghezza
DT = -10.0                                       # asse della torre
C8 = math.cos(math.pi / 8)
MATERIALI = {605431169: ("faro_bianco", "faro_bianco.png"), 342888496: ("faro_tetto", "faro_tetto.png"),
             294349034: ("faro_persiana", "faro_persiana.png"), 243780885: ("vetro_porta", "faro_porta.png"),
             400827477: ("faro_crema", "faro_crema.png"), 784310762: ("ferro", None),
             610085374: ("vetro_lente", "faro_lente.png"), 127902818: ("ferro_cupola", "faro_cupola.png")}
CONTORNO = [(-W, 0), (W, 0), (W, -FONDO), (SPL, -FONDO), (SPL, -FONDO - SP), (-SPL, -FONDO - SP), (-SPL, -FONDO), (-W, -FONDO)]


def mondo(p):
    """(u, h, d) -> assi del file FBX (x = ovest, y = alto, z = nord)."""
    e = MEZZO + EU * p[0] + ED * p[2]
    return (-e[0], p[1], e[1])


def gira(n):
    e = EU * n[0] + ED * n[2]
    return (-e[0], n[1], e[1])


# ------------------------------------------------------------------ texture
def _sfuma(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def disegni():
    y = np.linspace(1, 0, 256)[:, None]                       # 1 = in alto
    n, f = nuvole(256, 4, 11), nuvole(256, 24, 12)
    a = np.ones((256, 256, 3)) * (250, 252, 254)
    a *= (.965 + .035 * n + .015 * f)[..., None]
    colate = np.repeat(nuvole(256, 40, 13)[:1], 256, 0) * np.clip((y - .55) / .45, 0, 1) ** 2      # sporco sotto il giunto di sopra
    a *= 1 - .05 * colate[..., None] * np.array((.8, 1, 1.4))
    a[253:] *= .8                                              # il giunto fra un tratto e l'altro del fusto: riga in basso
    a[251:253] *= .96
    texture(FBX, "faro_bianco.png", _sfuma(a))
    n, f = nuvole(128, 4, 21), nuvole(128, 16, 22)
    texture(FBX, "faro_crema.png", _sfuma(np.array((229, 219, 194)) * (.9 + .14 * n + .06 * f)[..., None]))
    a = np.array((158, 158, 152)) * (.86 + .2 * n + .08 * f)[..., None]
    a[:, ::32] *= .88                                           # i teli della guaina sul tetto
    texture(FBX, "faro_tetto.png", _sfuma(a))
    im = Image.new("RGB", (64, 128), (27, 62, 52))              # persiana a due ante
    d = ImageDraw.Draw(im)
    for x in (0, 32):
        for k in range(8, 122, 5):
            if 62 <= k <= 68:
                continue
            d.line((x + 5, k, x + 26, k), fill=(15, 38, 32)); d.line((x + 5, k + 2, x + 26, k + 2), fill=(40, 82, 70))
        d.rectangle((x, 0, x + 31, 127), outline=(20, 47, 40))
    d.line((31, 0, 31, 127), fill=(10, 24, 20)); d.line((32, 0, 32, 127), fill=(10, 24, 20))
    texture(FBX, "faro_persiana.png", im)
    im = Image.new("RGB", (64, 128), (24, 27, 30))              # porta: sopra la porta a vetri col telaio, sotto (ultimi 32) il legno grigio
    d = ImageDraw.Draw(im)
    for r in ((0, 0, 63, 95), (30, 26, 33, 95), (0, 25, 63, 28), (0, 60, 63, 62)):
        d.rectangle(r, outline=(120, 108, 88), fill=(120, 108, 88) if r[0] or r[1] else None, width=3)
    for x in range(6, 62, 7):
        d.line((x, 3, x, 93), fill=(60, 62, 64))
    d.rectangle((0, 96, 63, 127), fill=(172, 172, 166)); d.line((31, 96, 31, 127), fill=(110, 110, 106)); d.rectangle((4, 100, 27, 123), outline=(140, 140, 134))
    d.rectangle((36, 100, 59, 123), outline=(140, 140, 134))
    texture(FBX, "faro_porta.png", im)
    a = np.zeros((128, 64, 3))                                  # lente: anelli di vetro verde; gli ultimi 32 in basso sono i vetri alti della lanterna
    r = np.arange(96)
    onda = .5 + .5 * np.sin(r / 96 * math.pi * 2 * 13)
    centro = np.exp(-((r - 48) / 16) ** 2)
    a[:96] = ((np.array((50, 66, 62)) + onda[:, None] * (84, 92, 84)) * (.72 + .28 * centro)[:, None])[:, None]
    a[:96, ::16] *= .5
    a[96:] = np.array((168, 182, 168)) * (.86 + .26 * nuvole(64, 3, 31)[:32])[..., None]
    texture(FBX, "faro_lente.png", _sfuma(a))
    a = np.array((172, 177, 176)) * (.84 + .22 * nuvole(64, 5, 41) + .06 * nuvole(64, 16, 42))[..., None]
    a[:, ::16] *= .72; a[:, 1::16] *= 1.08                      # le nervature della cupola
    texture(FBX, "faro_cupola.png", _sfuma(a))


# ------------------------------------------------------------------ pezzi
class Pezzi:
    def __init__(self):
        self.m, self.caso = Mesh(), np.random.default_rng(1866)

    def f(self, mat, punti, uv, verso, normali=None):
        self.m.faccia(mat, [mondo(p) for p in punti], uv, gira(verso), None if normali is None else [gira(n) for n in normali])

    def lati(self, scarto):
        """Il contorno dell'edificio allargato di 'scarto': coppie di vertici con la direzione verso fuori."""
        q, n = CONTORNO, len(CONTORNO)
        fuori = []
        for i in range(n):
            (x0, y0), (x1, y1) = q[i], q[(i + 1) % n]
            l = math.hypot(x1 - x0, y1 - y0)
            fuori.append((-(y1 - y0) / l, (x1 - x0) / l))         # giro orario visto da sopra (u a destra, d in su)
        v = [(q[i][0] + scarto * (fuori[i][0] + fuori[i - 1][0]), q[i][1] + scarto * (fuori[i][1] + fuori[i - 1][1])) for i in range(n)]
        return [(v[i], v[(i + 1) % n], fuori[i]) for i in range(n)]

    def giro(self, profilo, mat="faro_bianco"):
        """Fa correre un profilo (sporgenza, altezza) attorno all'edificio."""
        for (o0, h0), (o1, h1) in zip(profilo, profilo[1:]):
            L = math.hypot(o1 - o0, h1 - h0)
            v0, v1 = .03, .03 + min(.94, L / 4)
            for (a, b, n), (c, e, _) in zip(self.lati(o0), self.lati(o1)):
                s = lambda p: (p[0] * n[1] - p[1] * n[0]) / 4
                self.f(mat, [(a[0], h0, a[1]), (b[0], h0, b[1]), (e[0], h1, e[1]), (c[0], h1, c[1])], [(s(a), v0), (s(b), v0), (s(e), v1), (s(c), v1)],
                       (n[0] * (h1 - h0), o0 - o1, n[1] * (h1 - h0)))

    def scatola(self, mat, base, e, n, u0, u1, h0, h1, d0, d1, uv=None, sotto=True):
        """Scatola contro un muro: base = punto del muro (u, d), e = verso destra, n = fuori; da u0 a u1, da d0 a d1 di sporgenza."""
        P = lambda u, h, d: (base[0] + e[0] * u + n[0] * d, h, base[1] + e[1] * u + n[1] * d)
        t = lambda *q: [(a / 4, .1 + b / 4) for a, b in q]
        k, z = h1 - h0, d1 - d0
        self.f(mat, [P(u0, h0, d1), P(u1, h0, d1), P(u1, h1, d1), P(u0, h1, d1)], uv or t((u0, 0), (u1, 0), (u1, k), (u0, k)), (n[0], 0, n[1]))
        if z < .012:
            return
        for u, s in ((u0, -1), (u1, 1)):
            self.f(mat, [P(u, h0, d0), P(u, h0, d1), P(u, h1, d1), P(u, h1, d0)], t((0, 0), (z, 0), (z, k), (0, k)), (e[0] * s, 0, e[1] * s))
        for h, s in ((h1, 1),) + (((h0, -1),) if sotto else ()):
            self.f(mat, [P(u0, h, d0), P(u1, h, d0), P(u1, h, d1), P(u0, h, d1)], t((u0, 0), (u1, 0), (u1, z), (u0, z)), (0, s, 0))

    def anelli(self, mat, profilo, lati=8, uv=None, tondo=False, giri=None):
        """Profilo (raggio, altezza) attorno all'asse della torre. Ottagono: raggio = distanza delle facce piatte, una guarda la porta."""
        k = 1 / math.cos(math.pi / lati) if not tondo else 1.0
        for i in range(len(profilo) - 1):
            (r0, h0), (r1, h1) = profilo[i], profilo[i + 1]
            L = math.hypot(r1 - r0, h1 - h0)
            v0, v1 = uv[i] if uv else (.03, .03 + min(.9, L / 4))
            for j in range(lati):
                a0, a1 = (math.pi / 2 + 2 * math.pi * (j + s) / lati for s in (-.5, .5))
                P = lambda r, h, a: (r * k * math.cos(a), h, DT + r * k * math.sin(a))
                w = 2 * max(r0, r1) * math.tan(math.pi / lati) / 4
                b = self.caso.random() if giri is None else 0
                u0, u1 = (b, b + w) if giri is None else (giri * j / lati, giri * (j + 1) / lati)
                am = (a0 + a1) / 2
                verso = ((h1 - h0) * math.cos(am), r0 - r1, (h1 - h0) * math.sin(am))
                N = None
                if tondo:
                    N = [((h1 - h0) / L * math.cos(a), (r0 - r1) / L, (h1 - h0) / L * math.sin(a)) for a in (a0, a1, a1, a0)]
                self.f(mat, [P(r0, h0, a0), P(r0, h0, a1), P(r1, h1, a1), P(r1, h1, a0)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], verso, N)

    def piatto(self, mat, r, h, lati=8, su=1, tondo=False, scala=4):
        k = 1 if tondo else 1 / math.cos(math.pi / lati)
        q = [(r * k * math.cos(math.pi / 2 + 2 * math.pi * (j + .5) / lati), r * k * math.sin(math.pi / 2 + 2 * math.pi * (j + .5) / lati)) for j in range(lati)]
        self.f(mat, [(x, h, DT + y) for x, y in q], [(x / scala, .5 + y / scala / 2) for x, y in q], (0, su, 0))

    def asta(self, mat, a, b, r, lati=3):
        a, b = np.array(a, float), np.array(b, float)
        t = (b - a) / np.linalg.norm(b - a)
        x = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(t, x)
        g = [(x * math.cos(2 * math.pi * i / lati) + y * math.sin(2 * math.pi * i / lati)) for i in range(lati)]
        for i in range(lati):
            p, q = g[i] * r, g[(i + 1) % lati] * r
            self.f(mat, [a + p, a + q, b + q, b + p], [(0, 0), (.1, 0), (.1, .5), (0, .5)], g[i] + g[(i + 1) % lati])


FACCIATA, MARE = ((0, 0), (1, 0), (0, 1)), ((0, -FONDO), (-1, 0), (0, -1))
LATO_O, LATO_E = ((W, -FONDO / 2), (0, -1), (1, 0)), ((-W, -FONDO / 2), (0, 1), (-1, 0))


def finestra(p, muro, u, piano, dettagli, porta=False):
    base, e, n = muro
    base = (base[0] + e[0] * u, base[1] + e[1] * u)
    S = lambda mat, *q, **k: p.scatola(mat, base, e, n, *q, **k)
    tutta = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if piano:
        s, h0, h1, l = 0, 5.12, 7.05, .55
    elif porta:
        s, h0, h1, l = .12, 0, 2.72, .68
    else:
        s, h0, h1, l = .12, .78, 2.76, .55
    S("vetro_porta" if porta else "faro_persiana", -l, l, h0, h1, s, s + (.05 if dettagli else .07), uv=[(0, .25), (1, .25), (1, 1), (0, 1)] if porta else tutta, sotto=False)
    if not dettagli:
        return
    B = "faro_bianco"
    fa, fb = (4.2, 7.52) if piano else (0, 3.84)                   # la fascia appena sporgente sopra e sotto la finestra
    c = l + .16
    S(B, -c, c, fa, h0, s, s + .035, sotto=False) if h0 > .1 else None
    S(B, -c, c, h1, fb, s, s + .035, sotto=False)
    for a, b in ((-c, -l), (l, c)):
        S(B, a, b, h0, h1 + .16, s, s + .09, sotto=False)
    S(B, -l, l, h1, h1 + .16, s, s + .09)
    if piano:
        S(B, -c - .13, c + .13, h0 - .16, h0 - .03, s, s + .2)
    else:
        q = c + (.44 if porta else .28)
        S(B, -q + .12, q - .12, 3.18, 3.31, s, s + .16)
        S(B, -q, q, 3.31, 3.46, s, s + .3)
        if porta:
            S("faro_tetto", -1.1, 1.1, -.3, .08, s, s + .5)
        else:
            S(B, -c - .03, c + .03, h0 - .09, h0, s, s + .12)


def fusto(h):
    return 2.73 - (h - 14.04) * .39 / 26.59


def faro(livello):
    """livello 0 = da vicino, 1 = da lontano, 2 = collisioni."""
    p = Pezzi()
    B = "faro_bianco"
    if livello == 2:
        p.giro([(.12, -.5), (.12, 4), (0, 4.1), (0, 9.58)])
        for r in ((-W, W, -FONDO, 0), (-SPL, SPL, -FONDO - SP, -FONDO)):
            p.f(B, [(r[0], 9.58, r[2]), (r[1], 9.58, r[2]), (r[1], 9.58, r[3]), (r[0], 9.58, r[3])], [(0, 0)] * 4, (0, 1, 0))
        p.anelli(B, [(3.1, 9.5), (3.1, 13.6), (2.73, 14.04), (2.34, 41), (3.2, 43), (3.2, 44.5), (2, 45.8), (1.6, 48.4), (.5, 50)])
        p.piatto(B, .5, 50)
        return p.m
    da_vicino = livello == 0
    # edificio
    if da_vicino:
        p.giro([(.12, -.5), (.12, 3.84), (.2, 3.88), (.24, 3.96), (.24, 4.1), (.06, 4.15), (0, 4.2), (0, 7.52), (.05, 7.55), (.05, 7.62), (.02, 7.65), (.02, 7.93), (.1, 7.98),
                (.17, 8.1), (.28, 8.2), (.28, 8.27), (.41, 8.31), (.42, 8.44), (-.1, 8.5), (-.1, 9.48), (-.06, 9.5), (-.06, 9.58), (-.38, 9.58), (-.38, 8.6)])
    else:
        p.giro([(.12, -.5), (.12, 3.86), (.24, 3.96), (0, 4.18), (0, 7.95), (.42, 8.3), (.42, 8.44), (-.1, 8.5), (-.1, 9.58), (-.38, 9.58), (-.38, 8.6)])
    for u0, u1, d0, d1 in ((-W, W, -FONDO, 0), (-SPL, SPL, -FONDO - SP, -FONDO)):
        u0, u1, d0, d1 = u0 + .38, u1 - .38, d0 + .38, d1 - .38 if d1 == 0 else d1 + .38
        p.f("faro_tetto", [(u0, 8.6, d0), (u1, 8.6, d0), (u1, 8.6, d1), (u0, 8.6, d1)], [(u0 / 4, d0 / 4), (u1 / 4, d0 / 4), (u1 / 4, d1 / 4), (u0 / 4, d1 / 4)], (0, 1, 0))
    for piano in (0, 1):
        for u in (-9.05, -4.48, 0, 4.48, 9.05):
            finestra(p, FACCIATA, u, piano, da_vicino, porta=not piano and u == 0)
        for u in (-8.9, -4.9, 4.9, 8.9):
            finestra(p, MARE, u, piano, da_vicino)
        for m in (LATO_O, LATO_E):
            finestra(p, m, 0, piano, da_vicino)
    if da_vicino:
        for s in (-1, 1):                                           # i due pluviali bianchi col gomito, ai lati della finestra di mezzo
            q = [(s * .98, 8.05, .1), (s * .98, 7.27, .1), (s * 2.02, 7.2, .1), (s * 2.02, 4.25, .1), (s * 2.02, 4.1, .3), (s * 2.02, 3.8, .3), (s * 2.02, 3.7, .2), (s * 2.02, -.3, .2)]
            for a, b in zip(q, q[1:]):
                p.asta(B, a, b, .065, 4)
            p.scatola("ferro", (s * 1.5, 0), (1, 0), (0, 1), -.07, .07, 2.78, 2.95, .12, .28)     # lampade
        p.scatola("ferro", (1.55, 0), (1, 0), (0, 1), -.3, .3, 1.76, 2.05, .12, .14)               # targa
    # torre: tamburo, cornici di base, fusto a tratti di 3,68 m col giunto che si vede appena
    if da_vicino:
        p.anelli(B, [(3.01, 8.6), (3.01, 12.12), (3.07, 12.16), (3.07, 12.42), (3.11, 12.46), (3.2, 12.64), (3.23, 12.7), (3.23, 13.15), (2.97, 13.25), (2.97, 13.97), (2.75, 14.04)])
    else:
        p.anelli(B, [(3.01, 8.6), (3.05, 12.2), (3.23, 12.7), (3.23, 13.15), (2.97, 13.25), (2.97, 13.97), (2.75, 14.04)])
    g = [14.04 + 3.68 * k for k in range(7)] + [38.58, 40.63]
    if not da_vicino:
        g = [14.04, 21.4, 28.76, 36.12, 40.63]
    p.anelli(B, [(fusto(h), h) for h in g], uv=[((0, (b - a) / 3.68)) for a, b in zip(g, g[1:])])
    if da_vicino:
        p.anelli(B, [(2.34, 40.63), (2.39, 40.66), (2.41, 40.98), (2.46, 41.08), (2.54, 41.15), (2.54, 41.27), (2.46, 41.3), (2.49, 42.28), (2.58, 42.31), (2.58, 42.4)])
        p.anelli("faro_crema", [(2.58, 42.4), (2.61, 42.55), (2.7, 42.67), (2.86, 42.76), (3.1, 42.81), (3.2, 42.83)])
        p.anelli(B, [(3.2, 42.83), (3.2, 43.13), (3.13, 43.17), (3.13, 43.23), (3.24, 43.27), (3.24, 43.53), (3.11, 43.58), (3.11, 44.5), (2.83, 44.5), (2.83, 43.62)])
    else:
        p.anelli(B, [(2.34, 40.63), (2.52, 41.1), (2.47, 41.3), (2.55, 42.4)])
        p.anelli("faro_crema", [(2.55, 42.4), (2.8, 42.74), (3.2, 42.83)])
        p.anelli(B, [(3.2, 42.83), (3.22, 43.55), (3.11, 43.58), (3.11, 44.5), (2.83, 44.5), (2.83, 43.62)])
    p.piatto("faro_tetto", 2.84, 43.62)
    # porta ad arco sul terrazzo, occhio tondo a ovest, finestrella nel collo
    nord, ovest = ((0, DT), (1, 0), (0, 1)), ((0, DT), (0, -1), (1, 0))
    p.scatola("vetro_porta", *nord, -.52, .52, 8.6, 10.76, 3.01, 3.05, uv=[(0, 0), (1, 0), (1, .24), (0, .24)], sotto=False)
    arco = [(.52 * math.cos(math.pi * k / 8), 10.76 + .52 * math.sin(math.pi * k / 8)) for k in range(9)]
    p.f("vetro_porta", [(u, h, DT + 3.05) for u, h in arco], [(.1, .9)] * 9, (0, 0, 1))
    if da_vicino:
        p.scatola(B, *nord, -.76, .76, 11.31, 11.43, 3.01, 3.22)
        p.f("ferro", [(3.02, 10.25 + .19 * math.sin(a), DT + .3 + .19 * math.cos(a)) for a in np.arange(8) * math.pi / 4], [(0, 0)] * 8, (1, 0, 0))
    p.scatola("ferro", *nord, -.17, .17, 41.37, 41.98, 2.4, 2.5, sotto=False)
    # verso il mare: la scala prende luce da una fila di finestrelle, una ogni 3,45 m
    mare = ((0, DT), (-1, 0), (0, -1))
    for h in [15.7 + 3.45 * k for k in range(8)] + [41.67, 11.15]:
        r = 3.01 if h < 14 else 2.48 if h > 41 else fusto(h + .4)
        p.scatola("vetro_porta", *mare, -.18, .18, h - .42, h + .42 if h < 41 else h + .3, r - .1, r + .03, uv=[(.1, .8), (.4, .8), (.4, .95), (.1, .95)], sotto=False)
    p.scatola("vetro_porta", (0, -FONDO - SP), *mare[1:], -.25, .25, 4.75, 5.35, 0, .03, uv=[(.1, .8), (.4, .8), (.4, .95), (.1, .95)], sotto=False)
    # lanterna: tamburo, passerella di ferro con la ringhiera, montanti, lente, cupola con lo sfiato
    n = 20 if da_vicino else 10
    p.anelli(B, [(1.36, 43.62), (1.36, 45.72)], n, tondo=True)
    p.piatto("ferro", 2.12, 45.72, n, -1, True); p.piatto("ferro", 2.12, 45.82, n, 1, True)
    p.anelli("ferro", [(2.12, 45.72), (2.12, 45.82)], n, tondo=True)
    p.anelli("ferro", [(1.45, 45.82), (1.45, 46.0), (1.36, 46.0)], n, tondo=True)
    A = lambda r, h, a: (r * math.cos(a), h, DT + r * math.sin(a))
    lente = [(.3, 46.0), (.5, 46.1), (.62, 46.35), (.66, 46.88), (.62, 47.4), (.5, 47.65), (.3, 47.75)]
    if not da_vicino:
        lente = [lente[0], lente[2], lente[4], lente[6]]
    p.anelli("vetro_lente", lente, 12 if da_vicino else 6, uv=[(.25 + .75 * (a[1] - 46) / 1.75, .25 + .75 * (b[1] - 46) / 1.75) for a, b in zip(lente, lente[1:])], tondo=True, giri=2)
    p.anelli("vetro_lente", [(1.41, 47.3), (1.41, 48.0)], n, uv=[(.02, .23)], tondo=True, giri=3)
    p.piatto("ferro", 1.45, 48.0, n, -1, True)
    for k in range(10):
        a = 2 * math.pi * (k + .5) / 10
        p.asta("ferro", A(1.42, 45.9, a), A(1.42, 48.05, a), .035 if da_vicino else .05)
    if da_vicino:
        for h in (46.7, 47.3):
            for k in range(n):
                p.asta("ferro", A(1.43, h, 2 * math.pi * k / n), A(1.43, h, 2 * math.pi * (k + 1) / n), .025)
        for k in range(12):
            a, b = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
            p.asta("ferro", A(2.07, 45.8, a), A(2.07, 47.0, a), .025)
            p.asta("ferro", A(1.36, 44.9, a), A(2.0, 45.72, a), .035)
        for h, r in ((47.0, .03), (46.4, .02)):
            for k in range(24):
                p.asta("ferro", A(2.07, h, math.pi * k / 12), A(2.07, h, math.pi * (k + 1) / 12), r)
        p.asta("ferro", (0, 45.8, DT), (0, 46.05, DT), .3, 8)
        for u, d, h in ((-2.96, .3, 47.3), (-2.9, -.5, 46.2), (2.92, .7, 46.6), (2.95, -.6, 45.9)):   # antenne sul parapetto
            p.asta("ferro", (u, 44.4, DT + d), (u, h, DT + d), .03)
        for h in (45.4, 46.2):
            p.asta("ferro", (2.92, h, DT + .7), (3.45, h, DT + .7), .02); p.asta("ferro", (3.45, h - .3, DT + .7), (3.45, h + .3, DT + .7), .02)
    p.anelli("ferro", [(1.42, 47.98), (1.62, 48.08), (1.65, 48.38), (1.58, 48.42)], n, tondo=True)
    p.anelli("ferro_cupola", [(1.6, 48.4), (1.5, 48.74), (1.24, 49.08), (.88, 49.34), (.46, 49.5)] if da_vicino else [(1.6, 48.4), (1.24, 49.08), (.46, 49.5)], n, tondo=True, giri=5,
             uv=[(0, .3), (.3, .55), (.55, .8), (.8, 1)] if da_vicino else [(0, .55), (.55, 1)])
    m = 12 if da_vicino else 6
    p.anelli("ferro_cupola", [(.46, 49.46), (.46, 49.92)], m, tondo=True, giri=2)
    p.anelli("ferro_cupola", [(.46, 49.92), (.52, 49.93), (.52, 50.03)], m, tondo=True, giri=2)
    p.piatto("ferro_cupola", .52, 50.03, m, 1, True)
    p.asta("ferro", (0, 50, DT), (0, 51.4, DT), .025)
    return p.m


if __name__ == "__main__":
    disegni()
    riscrivi(FBX, {"LOD0": faro(0), "LOD1": faro(1), "collider": faro(2)}, MATERIALI)
    c = MEZZO + ED * DT
    print("asse della torre, metri est e nord dal punto del luogo:", c.round(2), "- luce a 46.9 m")
