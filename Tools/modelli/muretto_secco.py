#!/usr/bin/env python3
"""
Muretto a secco a moduli (numpy e pillow, senza Blender):

    python3 Tools/modelli/muretto_secco.py

  Props/muretto_<nome>.json      16 moduli da 2 m, tutti diversi: 12 interi e 4 mezzo crollati ("r"); nomi in MODULI
  Props/muretto_testa_1..2.json  testate: chiudono il muretto dove finisce
  Textures/props/muretto_pietre.png   16 pietre diverse (calcare, licheni, terra rossa), bordo scuro = ombra nelle fughe
  Textures/muretto_secco.png     le facce dei 16 moduli viste di fronte (4 x 4, nell'ordine di MODULI): vestono il
                                 nucleo, che da lontano fa da muretto

Le pietre sono sparse a caso (poche grandi, molte medie, zeppe nei buchi), non a file. Perché il disegno non si ripeta
ogni 2 m ci sono tre giunti diversi (a, b, c): le due lettere del nome dicono come finisce il modulo a z = -1 e a z = +1,
e si accostano solo capi uguali. I giunti sono simmetrici, quindi un modulo "ab" girato di mezzo giro è un "ba".
Il nucleo (trapezio con collisione), la scelta dei pezzi e la posa sul terreno li fa il gioco: Scripts/World/Muretto.cs,
che ha lo stesso elenco di moduli nello stesso ordine.
Assi come nel gioco: z lungo il muro, x di traverso, y in alto.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
ALTO, BASE, CIMA = 0.92, 0.80, 0.52       # m: altezza sotto le lastre, larghezza a terra e in cima
LUNGO, TERRA = 2.0, 0.12                  # lunghezza del modulo; quanto le pietre scendono sotto terra
MODULI = ["aa1", "ab1", "ac1", "bb1", "bc1", "cc1", "aa2", "ab2", "ac2", "bb2", "bc2", "cc2", "abr", "bcr", "acr", "bbr"]
GIUNTI = {"a": 0.0, "b": 0.045, "c": -0.05}   # quanto è più alto o più basso il muro in quel giunto (m)
COMUNE = 0.26                             # m dal giunto: qui le pietre le decide il giunto, uguali per tutti i moduli
SCHIACCIA = 1.75                          # pietre più larghe che alte
CELLE = 4                                 # l'atlante ha 4 x 4 pietre


# ------------------------------------------------------------------ texture

def rumore(rng, n, ottave=(4, 8, 16, 32)):
    out = np.zeros((n, n))
    for i, o in enumerate(ottave):
        a = Image.fromarray(rng.random((o, o)).astype(np.float32)).resize((n, n), Image.BICUBIC)
        out += np.asarray(a) / 2 ** i
    return (out - out.min()) / (out.max() - out.min())


def atlante(path, lato=64):
    rng = np.random.default_rng(11)
    tinte = [(196, 188, 168), (212, 205, 186), (184, 178, 162), (204, 192, 164), (176, 168, 150), (218, 212, 196),
             (190, 176, 148), (200, 196, 182)]
    im = np.zeros((lato * CELLE, lato * CELLE, 3))
    y, x = np.mgrid[0:lato, 0:lato] / (lato - 1) * 2 - 1
    bordo = np.clip((np.maximum(abs(x), abs(y)) - 0.62) / 0.38, 0, 1)         # verso il bordo: ombra della fuga
    for i in range(CELLE * CELLE):
        c = np.array(tinte[i % len(tinte)], float) * rng.uniform(0.93, 1.05)
        p = c * (0.80 + 0.36 * rumore(rng, lato))[..., None]
        p *= (1 - 0.22 * np.clip((rumore(rng, lato, (20, 40, 64)) - 0.6) * 5, 0, 1))[..., None]      # buchi e porosità
        lic = rumore(rng, lato, (5, 14, 30, 60))
        sfuma = lambda a, b: np.clip((lic - a) / (b - a), 0, 1)[..., None]
        if i % 3 != 1:
            p += (np.array((112, 111, 102)) - p) * sfuma(0.55, 0.95) * 0.55                        # lichene grigio
        if i % 5 == 0:
            p += (np.array((190, 152, 80)) - p) * sfuma(0.30, 0.05) * 0.50                         # lichene giallo
        if i % 4 == 2:
            p = p * 0.86 + np.array((150, 92, 62)) * 0.14                                         # sporca di terra rossa
        p *= (1 - 0.66 * bordo ** 1.3)[..., None]
        r, q = divmod(i, CELLE)
        im[r * lato:(r + 1) * lato, q * lato:(q + 1) * lato] = p
    img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    img.save(path, optimize=True)
    return img


# ------------------------------------------------------------------ geometria

class Pezzo:
    def __init__(self):
        self.v, self.n, self.uv, self.t = [], [], [], []

    def tri(self, a, b, c, ua, ub, uc, verso=None):
        a, b, c = (np.asarray(p, float) for p in (a, b, c))
        n = np.cross(b - a, c - a)
        L = np.linalg.norm(n)
        if L < 1e-7:
            return
        if verso is not None and np.dot(n, verso) < 0:
            b, c, ub, uc, n = c, b, uc, ub, -n
        i = len(self.v)
        self.v += [a, b, c]
        self.n += [n / L] * 3
        self.uv += [ua, ub, uc]
        self.t += [i, i + 1, i + 2]

    def ventaglio(self, punti, uv, verso):
        """Una faccia a più lati, con una luce sola: la pietra sembra spaccata, non un cristallo sfaccettato."""
        i = len(self.v)
        for k in range(1, len(punti) - 1):
            self.tri(punti[0], punti[k], punti[k + 1], uv[0], uv[k], uv[k + 1], verso)
        if len(self.n) > i:
            m = np.sum(self.n[i:], axis=0)
            self.n[i:] = [m / np.linalg.norm(m)] * (len(self.n) - i)


def nella_cella(cella, u, v):
    """Coordinate -1..1 della pietra dentro la sua casella dell'atlante (con mezzo pixel di margine)."""
    r, q = divmod(cella, CELLE)
    f = lambda k: 0.5 + max(-1, min(1, k)) * 0.485
    return ((q + f(u)) / CELLE, 1 - (r + f(v)) / CELLE)


def ritaglia(poly, a, b, c):
    """Tiene la parte del poligono dove a*x + b*y <= c."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if dp * dq < 0:
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def semi(rng, gia, z0, z1):
    """Pietre sparse a caso fra z0 e z1 (z, y, raggio), senza pestare quelle che ci sono già: prima le grandi, poi le
    medie, poi le zeppe nei buchi. Ogni volta escono in quantità diverse."""
    out = list(gia)
    q = (z1 - z0) / LUNGO
    for quante, r0, r1 in ((rng.randint(1, 5) * q, .19, .27), (60 * q, .125, .185), (rng.randint(15, 60) * q, .09, .12), (rng.randint(4, 40) * q, .055, .08)):
        for _ in range(max(1, round(quante))):
            for _ in range(6):
                r_ = rng.uniform(r0, r1)
                y = rng.uniform(-TERRA, ALTO + .04)
                if r0 > .18 and rng.random() < .6:
                    y *= .5                                   # le pietre grandi stanno più spesso in basso
                z = rng.uniform(z0, z1)
                if all(math.hypot(z - a, (y - b) * SCHIACCIA) > (r_ + c) * .92 for a, b, c in out):
                    out.append((z, y, r_))
                    break
    return out[len(gia):]


def giunto(e):
    """Le pietre a cavallo del giunto, sulla faccia destra; a sinistra sono le stesse a specchio."""
    return semi(random.Random("giunto " + e), [], -COMUNE, COMUNE)


def faccia(p, base, tutti, rng, alto, testa, posto):
    """Pietre su una faccia del muro. base: semi da disegnare; tutti: anche quelli dei moduli accanto; alto(z): profilo della cima; posto(z, y, sporge): punto nello spazio."""
    for z0, y0, r0 in base:
        poly = [(z0 - .5, y0 - .5), (z0 + .5, y0 - .5), (z0 + .5, y0 + .5), (z0 - .5, y0 + .5)]
        for z1, y1, r1 in tutti:                              # Voronoi pesato col raggio: pietre di grandezze diverse
            dz, dy = z1 - z0, (y1 - y0) * SCHIACCIA ** 2
            if (dz or dy) and abs(z1 - z0) < 1 and abs(y1 - y0) < 1:
                poly = ritaglia(poly, dz, dy, (dz * (z0 + z1) + dy * (y0 + y1) + r0 * r0 - r1 * r1) / 2)
        g = rng.uniform(-.12, .12)                            # la pietra in cima ha il bordo un po' storto
        poly = ritaglia(ritaglia(poly, g, 1, alto(z0) + g * z0 + rng.uniform(-.02, .02)), 0, -1, TERRA)
        if testa:           # testata: la larghezza segue il trapezio
            m = lambda y: (BASE + (CIMA - BASE) * max(0, y) / ALTO) / 2
            k = (BASE - CIMA) / 2 / ALTO
            poly = ritaglia(ritaglia(poly, 1, k, m(0)), -1, k, m(0))
        if len(poly) < 3:
            continue
        # via i lati cortissimi (triangoli sprecati)
        poly = [q for i, q in enumerate(poly) if math.dist(q, poly[i - 1]) > 0.035]
        area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))) / 2
        if len(poly) < 3 or area < 0.004:
            continue
        cz, cy = (sum(q[j] for q in poly) / len(poly) for j in (0, 1))
        rz, ry = (max(abs(q[j] - c) for q in poly) for j, c in ((0, cz), (1, cy)))
        cella, spg = rng.randrange(CELLE ** 2), rng.uniform(0.035, 0.115)
        gira, su = rng.choice((-1, 1)), rng.uniform(-.25, .25)      # la faccia della pietra è un po' storta
        fuori = [(posto(z, y, -0.035), nella_cella(cella, gira * (z - cz) / rz, -(y - cy) / ry)) for z, y in poly]
        dentro = []
        for z, y in poly:
            s = rng.uniform(0.74, 0.92)
            a, b = cz + (z - cz) * s, cy + (y - cy) * s
            dentro.append((posto(a, b, spg * (1 + su * (y - cy) / ry) * rng.uniform(0.82, 1.1)), nella_cella(cella, gira * .7 * (z - cz) / rz, -.7 * (y - cy) / ry)))
        o = posto(cz, cy, 1.0) - posto(cz, cy, 0.0)
        p.ventaglio([q[0] for q in dentro], [q[1] for q in dentro], o)
        c3 = posto(cz, cy, 0.0)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            v = (fuori[i][0] + fuori[j][0]) / 2 - c3 + o * 0.1
            lati = (fuori[i], fuori[j], dentro[j], dentro[i])
            p.ventaglio([q[0] for q in lati], [q[1] for q in lati], v)


def sasso(p, rng, centro, mezzi, giro, tilt=0.0, sotto=False):
    """Pietra sciolta o lastra: scatola con gli spigoli spostati e smussata in alto."""
    cx, cy, cz = centro
    cella = rng.randrange(CELLE ** 2)
    basso, alto = [], []
    for i in range(6):
        a = (i + 0.5) / 6 * 2 * math.pi + rng.uniform(-.16, .16)
        x, z = math.cos(a), math.sin(a)
        k = 1 / max(abs(x), abs(z)) ** 0.7
        basso.append((x * k * rng.uniform(.9, 1.05), -1, z * k * rng.uniform(.9, 1.05)))
        alto.append((basso[-1][0] * rng.uniform(.78, .92), 1 + rng.uniform(-.3, .15), basso[-1][2] * rng.uniform(.78, .92)))
    c, s, ct, st = math.cos(giro), math.sin(giro), math.cos(tilt), math.sin(tilt)

    def m(q):
        x, y, z = q[0] * mezzi[0], q[1] * mezzi[1], q[2] * mezzi[2]
        y, z = y * ct - z * st, y * st + z * ct
        return np.array((cx + x * c + z * s, cy + y, cz - x * s + z * c))
    u = lambda q, k: nella_cella(cella, q[0] * k, q[2] * k)
    o = np.array((cx, cy, cz))
    p.ventaglio([m(q) for q in alto], [u(q, .8) for q in alto], (0, 1, 0))
    if sotto:
        p.ventaglio([m(q) for q in basso], [u(q, 1) for q in basso], (0, -1, 0))
    for i in range(6):
        j = (i + 1) % 6
        v = (m(basso[i]) + m(basso[j])) / 2 - o
        v[1] = 0
        a, b, k = (i % 3) * .5 - .75, (i % 3) * .5 - .25, min(.8, .5 * mezzi[1] / mezzi[0])
        ui, uj, si, sj = (nella_cella(cella, q, w) for q, w in ((a, k + .1), (b, k + .1), (a, -k), (b, -k)))
        p.ventaglio([m(basso[i]), m(basso[j]), m(alto[j]), m(alto[i])], [ui, uj, sj, si], v)


def modulo(nome, vista=None):
    """Un modulo; in 'vista' (facoltativo) mette anche le pietre dei moduli accanto, per disegnarlo di fronte."""
    p, rng, rotto = Pezzo(), random.Random("modulo " + nome), nome[2] == "r"
    capi = [GIUNTI[e] for e in nome[:2]]
    onde = [(rng.uniform(-.03, .03), rng.uniform(0, 6.28)) for _ in range(3)]
    buco = (rng.uniform(-.3, .3), rng.uniform(.30, .50), rng.uniform(.40, .62))     # dove, quanto largo, quanto resta in piedi

    def alto(z):                # la cima ondeggia; ai capi è quella del giunto
        t = max(0.0, min(1.0, (z + 1) / 2))
        h = ALTO + capi[0] + (capi[1] - capi[0]) * t + math.sin(math.pi * t) * sum(a * math.sin((k + 2) * 2.1 * t + f) for k, (a, f) in enumerate(onde))
        if rotto:
            k = min(1.0, max(0.0, (abs(z - buco[0]) - buco[1] * .45) / (buco[1] * .85)))
            h = buco[2] + (h - buco[2]) * k * k * (3 - 2 * k)
        return h
    for lato in (-1, 1):
        sx = [(-1 + lato * z, y, r) for z, y, r in giunto(nome[0])]
        dx = [(1 + lato * z, y, r) for z, y, r in giunto(nome[1])]
        capo = sx + dx
        base = [q for q in capo if -1 <= q[0] < 1]
        base += semi(rng, capo, -1 + COMUNE, 1 - COMUNE)
        vicini = [q for q in capo if not -1 <= q[0] < 1]

        def posto(z, y, sporge, lato=lato):
            x = (BASE + (CIMA - BASE) * max(0.0, y) / ALTO) / 2 - 0.05
            return np.array((lato * (x + sporge), y, z))
        faccia(p, base, base + vicini, rng, alto, False, posto)
        if vista is not None:
            faccia(vista, vicini, base + vicini, random.Random(3), alto, False, posto)
    # il riempimento fra le due facce: si vede dove manca una lastra e dove il muro è crollato
    passi = 12 if rotto else 5
    for k in range(passi):
        cella, q = rng.randrange(CELLE ** 2), []
        for z, v in ((-1 + 2 * k / passi, -.5), (-1 + 2 * (k + 1) / passi, .5)):
            y = alto(z) - 0.025
            x = (BASE + (CIMA - BASE) * y / ALTO) / 2 + .02
            q += [((-x, y, z), nella_cella(cella, -.6, v)), ((x, y, z), nella_cella(cella, .6, v))]
        p.tri(q[0][0], q[1][0], q[3][0], q[0][1], q[1][1], q[3][1], (0, 1, 0))
        p.tri(q[0][0], q[3][0], q[2][0], q[0][1], q[3][1], q[2][1], (0, 1, 0))
    # cima: lastre e pietre piatte di grandezze diverse, accostate e un po' storte; ogni tanto ne manca una
    z = -LUNGO / 2
    while z < LUNGO / 2 - 0.02:
        L = min(rng.uniform(.13, .30) if rng.random() < .4 else rng.uniform(.26, .52), LUNGO / 2 - z)
        if LUNGO / 2 - z - L < .16:
            L = LUNGO / 2 - z
        c, h = z + L / 2, rng.uniform(.026, .075)
        if (not rotto or alto(c) > ALTO - .09) and rng.random() > .10:
            if rng.random() < .3:       # due pietre affiancate invece di una lastra
                for lato in (-1, 1):
                    h2 = h * rng.uniform(.8, 1.3)
                    sasso(p, rng, (lato * CIMA * .24, alto(c) + h2 * .55, c), (CIMA * rng.uniform(.23, .27), h2, L / 2), rng.uniform(-.2, .2), rng.uniform(-.1, .1), True)
            else:
                sasso(p, rng, (rng.uniform(-.03, .03), alto(c) + h * .55, c), (CIMA / 2 + rng.uniform(-.03, .04), h, L / 2 + .01), rng.uniform(-.1, .1), rng.uniform(-.09, .09), True)
        z += L
    if rotto:
        for i in range(rng.randint(8, 14)):
            z = buco[0] + rng.uniform(-.55, .55)
            r = rng.uniform(.06, .12)
            sasso(p, rng, (rng.uniform(-.2, .2), alto(z) + r * .15, z), (r * rng.uniform(.9, 1.4), r * .6, r), rng.uniform(0, 3), rng.uniform(-.3, .3))
        for i in range(3):          # pietre rimaste in bilico sul crollo
            z = buco[0] + (i - 1) * .27 + rng.uniform(-.08, .08)
            sasso(p, rng, (rng.uniform(-.14, .14), alto(z) + .05, z),
                  (rng.uniform(.10, .17), rng.uniform(.05, .08), rng.uniform(.10, .15)), rng.uniform(0, 3), rng.uniform(-.3, .3))
        verso, cadute = rng.choice((-1, 1)), rng.randint(6, 11)
        for i in range(cadute):     # e quelle cadute ai piedi, quasi tutte da una parte
            lato, r = (verso if i < cadute * .7 else -verso), rng.uniform(.06, .16)
            sasso(p, rng, (lato * (BASE / 2 + rng.uniform(.08, .55)), r * .45, buco[0] + rng.uniform(-.7, .7)),
                  (r * rng.uniform(.9, 1.4), r * rng.uniform(.55, .8), r), rng.uniform(0, 3), rng.uniform(-.35, .35))
    return p


def testata(seme):
    """Chiude il muro: guarda verso +z, col nucleo che finisce a z = 0."""
    p, rng = Pezzo(), random.Random(seme)
    base = semi(rng, [], -.36, .36)
    faccia(p, base, base, rng, lambda z: ALTO, True, lambda z, y, s: np.array((z, y, s)))
    return p


# ------------------------------------------------------------------ uscita

def salva(p, nome):
    unici, v, n, uv, t = {}, [], [], [], []
    for a, b, c in zip(p.v, p.n, p.uv):        # i triangoli della stessa faccia si dividono i vertici
        a, b, c = [round(float(q), 3) for q in a], [round(float(q), 2) for q in b], [round(float(q), 4) for q in c]
        k = (*a, *b, *c)
        if k not in unici:
            unici[k] = len(unici)
            v, n, uv = v + a, n + b, uv + c
        t.append(unici[k])
    t = [i for k in range(0, len(t), 3) if len(set(t[k:k + 3])) == 3 for i in t[k:k + 3]]
    j = {"materials": [{"name": "muretto_pietre", "color": [1, 1, 1], "tex": "props/muretto_pietre"}], "parts": [{"m": 0, "v": v, "n": n, "uv": uv, "t": t}]}
    json.dump(j, open(os.path.join(RES, "Props", nome + ".json"), "w"), separators=(",", ":"))
    print(f"  {nome}: {len(t) // 3} triangoli, {len(unici)} vertici")


def vista_di_fronte(p, atl, W=128, H=128):
    """La faccia destra (x > 0) vista di fronte, 2 m x 1 m: una casella della texture del nucleo."""
    S = 3
    w, h = W * S, H * S
    tex = np.asarray(atl, float)
    im = np.full((h, w, 3), (92, 80, 64), float)
    im *= (0.8 + 0.4 * np.random.default_rng(5).random((h, w)))[..., None]
    prof = np.full((h, w), 0.0)
    luce = np.array((0.62, 0.62, 0.36))
    luce /= np.linalg.norm(luce)
    for i in range(0, len(p.t), 3):
        a, n = np.array([p.v[k] for k in p.t[i:i + 3]]), p.n[p.t[i]]
        if n[0] <= 0.02 or a[:, 0].min() < 0:
            continue
        uv = np.array([p.uv[k] for k in p.t[i:i + 3]])
        if a[:, 2].max() > -1.1 and a[:, 2].min() < 1.1:
            sx, sy = (a[:, 2] + 1) / 2 * w, (1 - a[:, 1] / 1.0) * h
            x0, x1, y0, y1 = max(0, int(sx.min())), min(w - 1, int(sx.max()) + 1), max(0, int(sy.min())), min(h - 1, int(sy.max()) + 1)
            d = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
            if x0 > x1 or y0 > y1 or abs(d) < 1e-6:
                continue
            gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
            l0 = ((sy[1] - sy[2]) * (gx - sx[2]) + (sx[2] - sx[1]) * (gy - sy[2])) / d
            l1 = ((sy[2] - sy[0]) * (gx - sx[2]) + (sx[0] - sx[2]) * (gy - sy[2])) / d
            l2 = 1 - l0 - l1
            z = l0 * a[0, 0] + l1 * a[1, 0] + l2 * a[2, 0]
            ok = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (z > prof[y0:y1 + 1, x0:x1 + 1])
            u, v = l0 * uv[0, 0] + l1 * uv[1, 0] + l2 * uv[2, 0], l0 * uv[0, 1] + l1 * uv[1, 1] + l2 * uv[2, 1]
            px = tex[np.clip(((1 - v) * tex.shape[0]).astype(int), 0, tex.shape[0] - 1), np.clip((u * tex.shape[1]).astype(int), 0, tex.shape[1] - 1)]
            im[y0:y1 + 1, x0:x1 + 1][ok] = (px * (0.72 + 0.34 * max(0, float(n @ luce))))[ok]
            prof[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)


def main():
    atl = atlante(os.path.join(RES, "Textures", "props", "muretto_pietre.png"))
    facce = Image.new("RGB", (512, 512))
    for k, nome in enumerate(MODULI):
        accanto = Pezzo()
        m = modulo(nome, accanto)
        salva(m, "muretto_" + nome)
        n = len(m.v)
        m.v, m.n, m.uv, m.t = m.v + accanto.v, m.n + accanto.n, m.uv + accanto.uv, m.t + [i + n for i in accanto.t]
        facce.paste(vista_di_fronte(m, atl), (k % 4 * 128, k // 4 * 128))
    facce.save(os.path.join(RES, "Textures", "muretto_secco.png"), optimize=True)
    for k in (1, 2):
        salva(testata(30 + k), f"muretto_testa_{k}")


if __name__ == "__main__":
    main()
