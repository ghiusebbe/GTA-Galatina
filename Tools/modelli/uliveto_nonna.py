#!/usr/bin/env python3
"""
L'uliveto di nonna Tetta (missioni c1_02b, c2_04, s_galatina_olive, s_galatone_trattore). Posto inventato, su un campo vero del gioco.

Un muretto divide il campo in due: di qua gli ulivi sani, piantati dal nonno trent'anni fa (quindi a file regolari e non enormi),
di là la metà che "s'à pijatu la Xylella": secchi, tagliati a ceppo e, verso la strada, quelli che bruciano nella missione c1_02b (campo "cambi" del
luogo: secchi prima, di carbone dopo, col cartello del parco agrivoltaico; "fuochi" sono gli alberi da accendere). In mezzo l'aia, dal
cancello sulla strada vecchia al casolare mezzo crollato (il punto della missione "La ronda" è dentro, fra i calcinacci).

Non serve Blender (vedi campagna_arredi.py, da cui prende la classe Modello):

    python3 Tools/modelli/uliveto_nonna.py

Scrive Props/uliveto_nonna.json (casolare, cancello, sterrato, reti, cenere), Props/uliveto_bruciato_1-3, uliveto_ceppo_1-2, uliveto_cartello, le
texture Textures/props/uli_*.png e, nella riga del luogo in world.json, modello, heading, clearArea, muretti, arredi (gli alberi) e cambi.

Misure: metri dal punto del luogo, x lungo il muretto di fondo verso est, z verso il fondo del campo; il luogo è girato (GIRO)
perché le file seguano il campo. I nomi non cominciano con "ulivo_": quelli il gioco li semina per tutta la campagna.
"""
import json
import math
import os
import random
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from campagna_arredi import BUIO, FERRO, LEGNO, PIETRA, RES, SU, TEX, TUFO, V, Modello, norm  # noqa: E402

LUOGO = "uliveto_nonna"
GIRO = 339.2                                   # heading: l'asse z segue i confini del campo (Campi.cs) attorno al luogo
CASA = V(26.2, 0, 7.1)                         # = (22, 16) nelle missioni
C, S = math.cos(math.radians(GIRO)), math.sin(math.radians(GIRO))


def qui(est, nord):
    """Da metri est/nord dal luogo alle misure di questo file."""
    return est * C - nord * S, est * S + nord * C


def fuori(x, z):
    return x * C + z * S, -x * S + z * C


def strada():
    """La strada vecchia dell'uliveto (strade.json), nelle misure di questo file, da sud a nord-est."""
    sys.path.insert(0, os.path.join(RES, "..", "..", "..", "..", "Tools"))
    from proiezione import Proiezione
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    p = next(p for p in w["pois"] if p["id"] == LUOGO)
    cx, cz = Proiezione(w).gioco(p["lat"], p["lon"])
    r = next(r for r in json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"] if r["id"] == "st_uliveto")["points"]
    pt = [qui(x - cx, z - cz) for x, z in zip(r[::2], r[1::2])]
    pt = [q for q in pt if math.hypot(*q) < 120]
    return pt if pt[0][0] < pt[-1][0] else pt[::-1]


def parallela(linea, d):
    """La linea spostata di d metri verso il campo (a sinistra andando da sud a nord-est)."""
    out = []
    for i, p in enumerate(linea):
        a, b = linea[max(i - 1, 0)], linea[min(i + 1, len(linea) - 1)]
        l = math.dist(a, b)
        out.append((p[0] - (b[1] - a[1]) / l * d, p[1] + (b[0] - a[0]) / l * d))
    return out


def dalla(linea, x, z):
    m = 1e9
    for a, b in zip(linea, linea[1:]):
        t = max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / (math.dist(a, b) ** 2 + 1e-9)))
        m = min(m, math.hypot(x - a[0] - t * (b[0] - a[0]), z - a[1] - t * (b[1] - a[1])))
    return m


def a_x(linea, x):
    """Il punto della linea a quella x."""
    for a, b in zip(linea, linea[1:]):
        if a[0] <= x <= b[0]: return x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])


# ---------------------------------------------------------------- texture

def texture():
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(32)

    def salva(b, nome, ritaglio=False):
        Image.fromarray(np.clip(b, 0, 255).astype("uint8")).save(os.path.join(TEX, nome + ".png"), optimize=True)
        dst = os.path.join(TEX, nome + ".png.meta")
        if os.path.exists(dst): return
        s = open(os.path.join(TEX, ("chioma_ulivo" if ritaglio else "corteccia_ulivo") + ".png.meta"), encoding="utf-8").read()
        guid = "%032x" % random.Random("uliveto " + nome).getrandbits(128)
        open(dst, "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, s, count=1))

    def nuvole(n, lato):
        """Macchie morbide che si ripetono senza giunta."""
        q = np.pad(rng.random((n, n)), 2, mode="wrap")
        k = lato // n
        g = Image.fromarray((q * 255).astype("uint8")).resize((k * (n + 4),) * 2, Image.BICUBIC)
        return np.asarray(g, float)[2 * k:2 * k + lato, 2 * k:2 * k + lato] / 255

    leggi = lambda n: np.asarray(Image.open(os.path.join(RES, "Textures", n + ".png")).convert("RGB").resize((256, 256), Image.LANCZOS), float)
    y, x = np.mgrid[0:256, 0:256]

    # muro del casolare, 4 x 4 m: calce che si stacca dai conci di tufo, di più in alto (dove piove dentro) e al piede (umidità)
    tufo, calce = leggi("tufo"), leggi("intonaco_calce") * np.array((.93, .9, .83))
    m = nuvole(4, 256) * .5 + nuvole(8, 256) * .3 + nuvole(32, 256) * .2
    alto = 1 - y / 255                                            # 0 al piede, 1 in cima
    soglia = .47 + .34 * np.clip((alto - .62) / .38, 0, 1) + .22 * np.clip((.16 - alto) / .16, 0, 1)
    c = np.clip((m - soglia) * 26 + .5, 0, 1)
    sotto = np.roll(c, (2, 1), (0, 1))                            # l'intonaco è più spesso del muro: un filo d'ombra sul bordo
    colature = np.asarray(Image.fromarray((rng.random((4, 256)) * 255).astype("uint8")).resize((256, 256), Image.BICUBIC), float) / 255
    calce = calce * (.86 + .14 * nuvole(16, 256) + .06 * (colature - .5) - .16 * np.clip((.22 - alto) / .22, 0, 1))[..., None]
    b = tufo * (.9 + .2 * nuvole(8, 256))[..., None] * (1 - .4 * np.clip(sotto - c, 0, 1))[..., None]
    salva(b * (1 - c[..., None]) + calce * c[..., None], "uli_muro")

    # terra battuta: v 0-0,75 piena, sopra si sfrangia nell'erba
    st = leggi("sterrato")[::2, ::2] * np.array((.97, .95, .91))
    y, x = np.mgrid[0:128, 0:128]
    v = 1 - y / 127.
    a = np.clip(((1 - v) / .42 - .5 + (nuvole(8, 128) * .6 + nuvole(32, 128) * .4 - .5) * 1.5) * 9, 0, 1) * (v < .985)
    salva(np.dstack([st * (.92 + .16 * nuvole(8, 128))[..., None], a * 255]), "uli_sterrato", True)

    # cenere: una chiazza tonda col bordo sfrangiato, nera e grigia, con la terra bruciata attorno
    r = np.hypot(x - 63.5, y - 63.5) / 63.5
    n1, n2 = nuvole(8, 128), nuvole(32, 128)
    b = np.array((58, 50, 45)) * (.7 + .6 * n1)[..., None]
    k = np.clip((n1 * .5 + n2 * .5 - .52) * 8, 0, 1)[..., None] * .75
    b = b * (1 - k) + np.array((150, 144, 136)) * k
    k = np.clip((r - .55 + (n2 - .5) * .5) * 4, 0, 1)[..., None] * .7
    b = b * (1 - k) + np.array((112, 82, 54)) * k
    salva(np.dstack([b, np.clip((.74 - r + (n1 * .35 + n2 * .3 + rng.random((128, 128)) * .35 - .5) * 1.1) * 6, 0, 1) * 255 * (r < .98)]), "uli_cenere", True)

    # legno bruciato: carbone a scaglie, con la cenere sulle creste
    b = np.ones((128, 128, 3)) * (44, 39, 37)
    crepe = ((x + (nuvole(16, 128) * 9).astype(int)) % 13 < 2) | ((y + (nuvole(16, 128) * 12).astype(int)) % 17 < 2)
    b *= (.75 + .55 * nuvole(32, 128))[..., None]
    b[crepe] *= .5
    k = np.clip((nuvole(8, 128) * .6 + nuvole(64, 128) * .4 - .6) * 7, 0, 1)[..., None] * .6
    salva(b * (1 - k) + np.array((142, 136, 130)) * k, "uli_carbone")

    # rete per le olive: maglia verde con le olive cadute sopra
    y, x = np.mgrid[0:128, 0:128]
    b = np.array((62, 104, 66)) * (.78 + .3 * nuvole(8, 128) + .1 * rng.random((128, 128)))[..., None]
    b[(x % 4 == 0) | (y % 4 == 0)] *= .72
    for _ in range(170):
        cx, cy = rng.integers(0, 128, 2)
        col = np.array(((64, 48, 62), (96, 104, 54), (48, 40, 52))[rng.integers(0, 3)], float)
        for dx in range(2):
            for dy in range(2): b[(cy + dy) % 128, (cx + dx) % 128] = col * (1.25 if dx + dy == 0 else 1)
    salva(b, "uli_rete")

    # calcinacci: pezzi di tufo e d'intonaco nella polvere
    b = np.ones((128, 128, 3)) * (186, 166, 132) * (.8 + .3 * nuvole(16, 128) + .12 * rng.random((128, 128)))[..., None]
    from PIL import ImageDraw
    im = Image.fromarray(np.clip(b, 0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for _ in range(120):
        cx, cy, r = rng.integers(0, 128), rng.integers(0, 128), rng.uniform(2, 7)
        g = [(cx + math.cos(t + rng.uniform(-.3, .3)) * r * rng.uniform(.7, 1.2), cy + math.sin(t) * r * rng.uniform(.6, 1.1)) for t in np.arange(5) * 1.2566]
        col = ((206, 180, 134), (226, 218, 200), (170, 142, 100), (190, 164, 118))[rng.integers(0, 4)]
        d.polygon([(p + 1, q + 2) for p, q in g], fill=(108, 92, 70)); d.polygon(g, fill=tuple(int(v * rng.uniform(.85, 1.05)) for v in col))
    salva(np.asarray(im.filter(ImageFilter.GaussianBlur(.4)), float), "uli_calcinacci")
    salva(cartello_disegno(), "uli_cartello")


def cartello_disegno():
    """Il cartello del parco: pannelli lucidi e un ulivo verde come logo, proprio sul campo degli ulivi bruciati."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    k, W, H = 3, 512, 256; im = Image.new("RGB", (W * k, H * k)); d = ImageDraw.Draw(im)

    def car(n):
        for f in ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "arialbd.ttf"):
            try: return ImageFont.truetype(f, n * k)
            except OSError: pass
        return ImageFont.load_default()
    R = lambda x0, y0, x1, y1, c: d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=c)
    for y in range(150 * k):                                       # cielo, sole e colline
        t = y / (150 * k); d.line((0, y, W * k, y), fill=tuple(int(a + (b - a) * t) for a, b in zip((92, 168, 222), (226, 240, 240))))
    d.ellipse((408 * k, 14 * k, 472 * k, 78 * k), fill=(255, 224, 110)); d.ellipse((416 * k, 22 * k, 464 * k, 70 * k), fill=(255, 240, 170))
    d.ellipse((-160 * k, 92 * k, 360 * k, 330 * k), fill=(126, 178, 84)); d.ellipse((150 * k, 94 * k, 800 * k, 400 * k), fill=(104, 160, 74))
    for i in range(3):                                             # tre file di pannelli in prospettiva
        y0, h, w = 104 + i * 15, 9 + i * 3, 40 + i * 9
        for j in range(-1, 12):
            x = 214 + (j * (w + 5)) - i * 14
            if x + w < 200: continue
            p = [(x, y0 + h), (x + w, y0 + h), (x + w + 6, y0), (x + 6, y0)]
            d.polygon([(a * k, b * k) for a, b in p], fill=(34, 62, 118), outline=(196, 208, 220))
            d.line(((x + 3) * k, (y0 + h / 2) * k, (x + w + 3) * k, (y0 + h / 2) * k), fill=(110, 140, 190), width=k)
            for q in (1 / 3, 2 / 3): d.line(((x + w * q) * k, (y0 + h) * k, (x + w * q + 6) * k, y0 * k), fill=(110, 140, 190), width=k)
    d.polygon([(a * k, b * k) for a, b in ((92, 150), (98, 112), (84, 92), (92, 88), (104, 104), (116, 84), (124, 88), (112, 112), (118, 150))], fill=(112, 80, 52))
    for x, y, r in ((70, 70, 26), (104, 54, 32), (138, 70, 26), (88, 84, 20), (122, 86, 20)): d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(86, 142, 62))
    for x, y, r in ((64, 62, 13), (98, 42, 17), (134, 62, 13)): d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(128, 180, 84))
    R(0, 150, W, 214, (24, 98, 62)); R(0, 214, W, H, (246, 246, 238)); R(0, 150, W, 153, (250, 206, 70))
    c = lambda y, s, n, col: d.text((W * k / 2, y * k), s, font=car(n), fill=col, anchor="mm")
    c(168, "PARCO AGRIVOLTAICO", 21, (232, 244, 226)); c(195, "SAN PAOLO", 31, (255, 255, 255)); c(234, "Energia pulita per un Salento pulito", 21, (24, 98, 62))
    for q in range(4): d.rectangle((q * k, q * k, (W - q) * k - 1, (H - q) * k - 1), outline=(206, 208, 204))
    b = np.asarray(im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 0)), float)
    rng = np.random.default_rng(5); y, x = np.mgrid[0:H, 0:W]      # schizzi di terra e fuliggine in basso: è lì da poco
    s = Image.fromarray((rng.random((16, 32)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    sporco = np.clip((np.asarray(s, float) / 255 - .62) * 3, 0, 1) * np.clip((y - 170) / 90, 0, 1) * .5
    return b * (1 - sporco[..., None]) + np.array((120, 96, 72)) * sporco[..., None]


# ---------------------------------------------------------------- pezzi

def nodoso(m, mat, punti, raggi, lati=7, nodi=.18, metri=1.2, tappo=None):
    """Tronco: tubo con l'anello irregolare lungo una spezzata, liscio e col disegno continuo."""
    R = m.rng
    punti = [np.asarray(p, float) for p in punti]
    gobbe = [R.uniform(1 - nodi, 1 + nodi) for _ in range(lati)]
    anelli, lungo, a = [], [0.], None
    for i, p in enumerate(punti):
        d = norm(punti[min(i + 1, len(punti) - 1)] - punti[max(i - 1, 0)])
        a = norm(np.cross(d, V(1, 0, 0) if abs(d[1]) > .8 else SU)) if a is None else norm(a - d * np.dot(a, d))    # l'anello segue la piega senza girare
        b = np.cross(d, a)
        an = [p + (a * math.cos(2 * math.pi * k / lati) + b * math.sin(2 * math.pi * k / lati)) * raggi[i] * gobbe[k] * R.uniform(1 - nodi * .4, 1 + nodi * .4) for k in range(lati)]
        anelli.append(an + [an[0]])
        if i: lungo.append(lungo[-1] + np.linalg.norm(p - punti[i - 1]))
    giro = 2 * math.pi * max(raggi[0], .05) / metri
    for i in range(len(punti) - 1):
        for k in range(lati):
            q = [anelli[i][k], anelli[i + 1][k], anelli[i + 1][k + 1], anelli[i][k + 1]]
            n = [norm(q[0] - punti[i]), norm(q[1] - punti[i + 1]), norm(q[2] - punti[i + 1]), norm(q[3] - punti[i])]
            uv = [(k / lati * giro, lungo[i] / metri), (k / lati * giro, lungo[i + 1] / metri), ((k + 1) / lati * giro, lungo[i + 1] / metri), ((k + 1) / lati * giro, lungo[i] / metri)]
            m.tri(mat, [q[0], q[1], q[2]], n[:3], uv[:3])
            m.tri(mat, [q[0], q[2], q[3]], [n[0], n[2], n[3]], [uv[0], uv[2], uv[3]])
    if tappo:
        d = norm(punti[-1] - punti[-2]); c = punti[-1] + d * raggi[-1] * .15
        for k in range(lati): m.tri(tappo, [c, anelli[-1][k], anelli[-1][k + 1]], [d] * 3, [(.5, .5), (.5 + .5 * math.cos(k), .5 + .5 * math.sin(k)), (.5 + .5 * math.cos(k + 1), .5 + .5 * math.sin(k + 1))])


def bruciati():
    """Ulivo di trent'anni dopo il fuoco: tronco e branche di carbone, spezzate; niente rami fini, qualche foglia cotta."""
    for k in (1, 2, 3):
        m = Modello(f"uliveto_bruciato_{k}", 40 + k); R = m.rng
        car = m.materiale("uli_carbone", tex="props/uli_carbone"); rot = m.materiale("uli_spezzato", (112, 84, 62))
        nodoso(m, car, [(0, -.15, 0), (0, .15, 0), (.04, .5, .02), (.02, .85, 0)], [.46, .34, .3, .27], 9, .2)
        n = 3 if k != 2 else 2
        for f in range(n):
            a = 2 * math.pi * f / n + R.uniform(-.4, .4); incl = R.uniform(.55, .95); h = R.uniform(1.1, 2.) if f else 2.3
            pt = [V(math.cos(a) * (.06 + incl * t) + math.cos(a + 1.6) * math.sin(t * 5 + k) * .1, .7 + h * t, math.sin(a) * (.06 + incl * t) + math.sin(a + 1.6) * math.sin(t * 5 + k) * .1) for t in (0, .25, .5, .75, 1)]
            nodoso(m, car, pt, [.2, .17, .14, .12, .1], 7, .2, tappo=rot)
            for r in range(2):
                a2 = a + R.uniform(-1.1, 1.1); l = R.uniform(.5, 1.15); p0 = pt[4 - r]
                p1 = p0 + V(math.cos(a2) * l, R.uniform(.35, .9), math.sin(a2) * l)
                nodoso(m, car, [p0 - norm(pt[4 - r] - pt[3 - r]) * .16, p0 + (p1 - p0) * .12, (p0 + p1) / 2 + V(0, .08, 0), p1], [.09, .085, .06, .03], 5, .12)   # nasce da dentro la branca
                for _ in range(2):
                    a3 = a2 + R.uniform(-.9, .9); q = (p0 + p1 * 2) / 3
                    nodoso(m, car, [q, q + V(math.cos(a3) * .45, R.uniform(.15, .5), math.sin(a3) * .45)], [.03, .01], 4, .05)
        # un ramo caduto accanto
        a = R.uniform(0, 6.28); p = V(math.cos(a) * 1.2, .07, math.sin(a) * 1.2)
        nodoso(m, car, [p, p + V(math.sin(a) * .7, .03, -math.cos(a) * .7), p + V(math.sin(a) * 1.4 + .2, .02, -math.cos(a) * 1.4)], [.08, .06, .03], 5, .15, tappo=rot)
        ce = m.materiale("deco_uli_cenere", tex="props/uli_cenere", cutout=True); g = R.uniform(2.3, 2.9)
        m.quad(ce, V(-g, .045, -g), V(-g, .045, g), V(g, .045, g), V(g, .045, -g), fuori=SU, uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
        m.salva()


def ceppi():
    """Tagliati: il ceppo con la sezione chiara; il 2 ricaccia i polloni dal piede."""
    for k in (1, 2):
        m = Modello(f"uliveto_ceppo_{k}", 60 + k); R = m.rng
        l = m.materiale("uli_ceppo", tex="props/corteccia_ulivo_secco"); t = m.materiale("uli_taglio", (186, 158, 116))
        nodoso(m, l, [(0, -.15, 0), (0, .12, 0), (.03, .4 + .15 * k, 0)], [.5, .36, .31], 10, .2, tappo=t)
        for f in range(2):                                  # due fusti segati più in alto
            a = R.uniform(0, 6.28) + f * 2.6
            nodoso(m, l, [V(math.cos(a) * .1, .35, math.sin(a) * .1), V(math.cos(a) * .3, .85, math.sin(a) * .3), V(math.cos(a) * .42, 1.1 + .3 * f, math.sin(a) * .42)], [.2, .16, .14], 8, .15, tappo=t)
        if k == 2:
            fo = m.materiale("uli_polloni_foglie", (205, 225, 180), "props/chioma_ulivo", cutout=True)
            for i in range(9):
                a = i * .7 + R.uniform(-.2, .2); r = R.uniform(.25, .5); c = V(math.cos(a) * r, R.uniform(.25, .5), math.sin(a) * r); w = R.uniform(.35, .5)
                d = V(math.sin(a + .5), 0, -math.cos(a + .5)) * w
                m.quad(fo, c - d - SU * w, c - d + SU * w, c + d + SU * w, c + d - SU * w, uv=[(0, 0), (0, 1), (1, 1), (1, 0)], normale=norm(V(math.cos(a), .7, math.sin(a))), doppio=True)
        m.salva()


def cartello():
    """Il cartello del parco agrivoltaico: lamiera 3,2 x 1,6 m su due pali zincati, coi puntoni dietro. Si legge da -z."""
    m = Modello("uliveto_cartello", 77); L, A, G = 1.6, 1.6, 1.15
    zi = m.materiale("uli_zincato", (150, 154, 156)); fa = m.materiale("uli_cartello", tex="props/uli_cartello"); re = m.materiale("uli_cartello_retro", (128, 132, 134)); te = m.materiale("uli_terra_smossa", (122, 84, 56), "terra_rossa")
    for s in (-1, 1):
        x = s * 1.15; m.scatola(zi, V(x, -.4, .07), (.1, G + A + .5, .08)); m.tubo(zi, V(x, .0, 1.25), V(x, G + A * .55, .1), .03, .03, 5)
        m.tubo(te, V(x, -.12, .07), V(x + s * .04, .1, .05), .44, .13, 8)
    n = V(0, 0, -1); q = [V(-L, G, 0), V(-L, G + A, 0), V(L, G + A, 0), V(L, G, 0)]
    m.quad(fa, *q, fuori=n, uv=[(0, 0), (0, 1), (1, 1), (1, 0)]); m.quad(re, *[p + V(0, 0, .03) for p in q], fuori=-n)
    for a, b in ((V(-L, G - .02, .015), (.03, A + .04, .05)), (V(L, G - .02, .015), (.03, A + .04, .05)), (V(0, G - .03, .015), (2 * L, .03, .05)), (V(0, G + A, .015), (2 * L, .03, .05))): m.scatola(zi, a, b)
    m.salva()


def muro(m, a, b, n, alti, spesso=.55, buchi=(), giu=-.8, du=0.):
    """Parete a conci da un quarto di metro, da a a b (filo esterno), n verso fuori. alti: altezza ogni mezzo metro (a gradini, come si
    rompe il tufo); buchi: (da, a, y0, y1) in metri lungo la parete."""
    P = .25
    L = np.linalg.norm(b - a); d = (b - a) / L; N = int(round(L / P))
    est, den, tu = "uli_muro", "uli_muro_dentro", TUFO["nome"]
    col = []
    for i in range(N):
        h = alti[min(int(i * P / .5), len(alti) - 1)]; s = (i + .5) * P; pieni = [(giu, h)]
        for x0, x1, y0, y1 in buchi:
            if x0 < s < x1: pieni = [q for p, r in pieni for q in ((p, min(r, y0)), (max(p, y1), r)) if q[1] - q[0] > .01]
        col.append(pieni)
    uv = lambda s, y: (s / 4 + du, y / 4.2)
    i = 0
    while i < N:
        j = i
        while j + 1 < N and col[j + 1] == col[i]: j += 1
        s0, s1 = i * P, (j + 1) * P; p0, p1 = a + d * s0, a + d * s1; g = n * spesso
        for y0, y1 in col[i]:
            m.quad(est, p0 + SU * y0, p0 + SU * y1, p1 + SU * y1, p1 + SU * y0, fuori=n, uv=[uv(s0, y0), uv(s0, y1), uv(s1, y1), uv(s1, y0)])
            m.quad(den, p0 - g + SU * y0, p0 - g + SU * y1, p1 - g + SU * y1, p1 - g + SU * y0, fuori=-n, uv=[uv(s0 + 1.7, y0), uv(s0 + 1.7, y1), uv(s1 + 1.7, y1), uv(s1 + 1.7, y0)])
            for y, v in ((y1, SU), (y0, -SU)):
                if y > giu: m.quad(tu, p0 + SU * y, p1 + SU * y, p1 - g + SU * y, p0 - g + SU * y, fuori=v)
        i = j + 1
    vuoto = []
    for i in range(N + 1):                                  # i fianchi dei gradini e dei vani
        A, B = (col[i - 1] if i else vuoto), (col[i] if i < N else vuoto)
        ys = sorted({y for q in A + B for y in q}); p = a + d * (i * P)
        for y0, y1 in zip(ys, ys[1:]):
            c = (y0 + y1) / 2; ia, ib = any(q[0] < c < q[1] for q in A), any(q[0] < c < q[1] for q in B)
            if ia != ib: m.quad(tu, p + SU * y0, p + SU * y1, p - n * spesso + SU * y1, p - n * spesso + SU * y0, fuori=d if ia else -d)


def casolare(m, o):
    """Una stanza di tufo e calce coperta a botte: la metà verso l'aia è venuta giù. Porta sul lato lungo, verso la strada."""
    R = m.rng
    m.materiale("uli_muro", (255, 255, 255), "props/uli_muro"); m.materiale("uli_muro_dentro", (214, 228, 236), "props/uli_muro")
    tu = m.materiale(**TUFO); le = m.materiale(**LEGNO); fe = m.materiale(**FERRO); pi = m.materiale("uli_cornice", (218, 228, 250), "pietra_leccese")
    la = m.materiale("cmp_tetto_chianche", tex="lastrico"); pt = m.materiale("uli_pavimento", (214, 188, 152), "lastrico"); cl = m.materiale("uli_calce", (232, 228, 216), "intonaco_calce"); bu = m.materiale(**BUIO)
    cz = m.materiale("uli_calcinacci", tex="props/uli_calcinacci"); dz = m.materiale("deco_uli_calcinacci", tex="props/uli_calcinacci")
    dt = m.materiale("deco_cmp_tufo", tex="tufo"); dl = m.materiale("deco_cmp_legno", tex="props/cmp_legno")
    P = lambda x, y, z: o + V(x, y, z)
    X, Z, T, H = 3.5, 2.75, .55, 4.25
    # pareti: davanti (la porta, il finestrino), dietro, e i fianchi in mezzo
    muro(m, P(-X, 0, -Z), P(X, 0, -Z), V(0, 0, -1), (2.75, 2.75, 3., 2.75, 2.75, 3., 3.5, 3.75, H, H, H, H, H, H), T, ((1.5, 2.75, -.1, 2.25), (4.75, 5.5, 1.25, 2.25)))
    muro(m, P(-X, 0, Z), P(X, 0, Z), V(0, 0, 1), (2.5, 3., 3.25, 3.25, 3.5, 3.75, 4., H, H, H, H, H, H, H), T, ((2.25, 2.75, 1.5, 2.25),), du=.37)
    muro(m, P(-X, 0, -Z + T), P(-X, 0, Z - T), V(-1, 0, 0), (2.5, 2., 1.25, 1., 1.25, 1.5, 1.75, 2.25, 2.5), T, du=.61)
    muro(m, P(X, 0, -Z + T), P(X, 0, Z - T), V(1, 0, 0), (H, H, H, H, H, H, H, H, H), T, du=.18)
    # porta e finestrino: architrave e davanzale di pietra leccese, un'anta appesa e l'altra per terra
    xp, xf = -X + 2.125, -X + 5.125
    m.scatola(pi, P(xp, 2.25, -Z + .2), (1.75, .26, .5), sotto=True); m.scatola(pi, P(xp, -.1, -Z + .27), (1.25, .14, .62))
    for q in (-1, 1): m.scatola(pi, P(xp + q * .7, 0, -Z - .02), (.17, 2.25, .12))
    m.scatola(pi, P(xf, 1.17, -Z - .03), (1.05, .09, .34), sotto=True); m.scatola(pi, P(xf, 2.25, -Z + .02), (1.1, .2, .2), sotto=True)
    vd = m.materiale("deco_uli_anta", (104, 128, 112), "props/cmp_legno")
    m.scatola(vd, P(xp - .62, .1, -Z - .32), (.05, 2.05, .6), -14, roll=-3); m.scatola(vd, P(xp + 1.5, .04, -Z - 1.), (.62, .05, 2.), 24)
    for y in (.5, 1.7): m.scatola(dl, P(xp - .66, y, -Z - .32), (.05, .1, .5), -14)
    # inferriata del finestrino
    for i in range(3): m.tubo(fe, P(xf - .2 + i * .2, 1.25, -Z + .15), P(xf - .2 + i * .2, 2.25, -Z + .15), .012, .012, 4, tappo=False)
    # volta a botte sulla metà est, col bordo rotto a conci: si vede lo spessore fra volta e tetto
    zi, imp, cr, n = Z - T, 2.3, 1.3, 12
    arco = lambda k: (-zi * math.cos(math.pi * k / n), imp + cr * math.sin(math.pi * k / n))
    rotto = [.55, .3, .55, .05, .3, -.2, .05, .3, .8, .55, .8, .3]
    tetto, xe = 3.95, X - T
    for k in range(n):
        (z0, y0), (z1, y1) = arco(k), arco(k + 1); x0 = rotto[k]
        m.quad(cl, P(x0, y0, z0), P(xe, y0, z0), P(xe, y1, z1), P(x0, y1, z1), fuori=V(0, -1, -(z0 + z1) / 2))
        m.quad(la, P(x0, tetto, z0), P(xe, tetto, z0), P(xe, tetto, z1), P(x0, tetto, z1), fuori=SU)
        m.quad(tu, P(x0, y0, z0), P(x0, tetto, z0), P(x0, tetto, z1), P(x0, y1, z1), fuori=V(-1, 0, 0))
        if k:
            xa = rotto[k - 1]
            if abs(xa - x0) > .01: m.quad(tu, P(xa, y0, z0), P(xa, tetto, z0), P(x0, tetto, z0), P(x0, y0, z0), fuori=V(0, 0, -1 if x0 < xa else 1))
    # comignolo sul pezzo di tetto rimasto, il focolare sotto e il nero del fumo
    m.scatola(cl, P(2.55, tetto, .4), (.7, 1.05, .7)); m.scatola(tu, P(2.55, 5., .4), (.86, .1, .86), sotto=True); m.scatola(bu, P(2.55, 5.1, .4), (.4, .02, .4))
    for q in (-.62, .62): m.scatola(pi, P(2.75, 0, .4 + q), (.42, 1.25, .2))
    m.scatola(pi, P(2.72, 1.25, .4), (.5, .16, 1.55), sotto=True); m.scatola(cl, P(2.78, 1.41, .4), (.36, 1.4, 1.2)); m.scatola(bu, P(2.92, .05, .4), (.06, 1.2, 1.04)); m.scatola(bu, P(2.72, .02, .4), (.4, .05, 1.04))
    # pavimento e calcinacci: un cumulo basso sotto la volta caduta, col passaggio dalla porta
    m.quad(pt, P(-xe, .05, -zi), P(-xe, .05, zi), P(xe, .05, zi), P(xe, .05, -zi), fuori=SU)
    G = 9; g = {}
    for i in range(G):
        for j in range(G):
            x, z = -xe + i * (xe + .6) / (G - 1), -.75 + j * (zi + .75) / (G - 1)
            r = math.hypot((x + 1.35) / 1.75, (z - 1.0) / 1.45); g[i, j] = P(x, .04 + max(0, .62 * (1 - r * r)) * R.uniform(.75, 1.1), z)
    for i in range(G - 1):
        for j in range(G - 1): m.quad(cz, g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j], fuori=SU, uv=[(i / 3, j / 3), (i / 3, (j + 1) / 3), ((i + 1) / 3, (j + 1) / 3), ((i + 1) / 3, j / 3)])
    for _ in range(26):
        x, z = R.gauss(-1.4, .85), R.gauss(.9, .7)
        if not (-xe + .2 < x < .5 and -.6 < z < zi - .2): continue
        r = math.hypot((x + 1.35) / 1.75, (z - 1.) / 1.45)
        m.scatola(dt, P(x, max(0, .55 * (1 - r * r)) - .02, z), (R.choice((.25, .5, .5)), .24, .26), R.uniform(0, 180), R.uniform(-22, 22), R.uniform(-18, 18), storto=.03, scala=.5)
    for x, z in ((-4.2, -.4), (-4.7, .7), (-4.3, 1.3), (-5.3, .1), (-4.1, .4), (-4.9, -1.2), (-2.9, -3.4), (.3, -3.3)):   # caduti di fuori
        m.scatola(dt, P(x + R.uniform(-.15, .15), -.05, z), (.5, .25, .27), R.uniform(0, 180), R.uniform(-9, 9), R.uniform(-9, 9), storto=.03, scala=.5)
    for a, b, r in ((P(-2.7, 2.55, 1.9), P(-.4, .35, .1), .085), (P(-3.1, 1.1, -.3), P(-1.2, .5, 1.7), .07)): m.tubo(le, a, b, r, r * .9, 7, uv_h=.6)
    # scala di tufo verso il tetto, sul fianco est, e il sedile accanto alla porta
    for i in range(13): m.scatola(tu, P(X + .5, -.8, -Z + .3 + i * .36), (.95, .8 + .3 * (i + 1), .37))
    m.scatola(tu, P(X + .5, -.8, -Z + .3 + 13 * .36 - .02), (.95, .8 + 3.95, .42))
    for q in (-.7, .7): m.scatola(tu, P(.55 + q, -.3, -Z - .28), (.28, .68, .38))
    m.scatola(pi, P(.55, .38, -Z - .3), (1.9, .12, .46), sotto=True)
    # pila di pietra per l'acqua, all'angolo
    pv = m.materiale(**PIETRA); w = m.materiale("cmp_acqua", (72, 104, 104)); c = P(-X - .75, 0, -Z + .9)
    for dx, dz, a, b in ((-.3, 0, .14, 1.3), (.3, 0, .14, 1.3), (0, -.58, .6, .14), (0, .58, .6, .14)): m.scatola(pv, c + V(dx, -.2, dz), (a, .75, b), scala=.5)
    m.scatola(w, c + V(0, .3, 0), (.5, .12, 1.1))


def cancello(m, c, d):
    """Due pilastri di tufo sulla strada; un'anta di ferro aperta, l'altra sfilata e appoggiata. d = direzione della strada."""
    tu = m.materiale(**TUFO); pi = m.materiale("uli_cornice", (218, 228, 250), "pietra_leccese"); ru = m.materiale("deco_uli_ruggine", (128, 80, 54))
    g = math.degrees(math.atan2(-d[2], d[0])); den = V(-d[2], 0, d[0]); MEZZO = 2.45
    for s in (-1, 1):
        p = c + d * s * MEZZO
        m.scatola(tu, p - SU * .4, (.56, 2.35, .56), g, scala=.5); m.scatola(pi, p + SU * 1.95, (.72, .12, .72), g, sotto=True); m.scatola(pi, p + SU * 2.07, (.4, .16, .4), g)

    def anta(p, v, su):
        L, A = 2.1, 1.45; q = lambda s, h: p + v * s + su * h
        for a, b in ((q(0, .1), q(0, A)), (q(L, .1), q(L, A)), (q(0, .12), q(L, .12)), (q(0, A - .12), q(L, A - .12)), (q(0, .12), q(L, A - .12))): m.tubo(ru, a, b, .025, .025, 5)
        for i in range(1, 12): m.tubo(ru, q(i * L / 12, .12), q(i * L / 12, A + .06), .011, .008, 4, tappo=False)
    anta(c - d * (MEZZO - .3), norm(den * .97 + d * .2), SU)
    anta(c + d * (MEZZO + .75) + den * .32, d, norm(SU - den * .16))


def sterrato(m, tratti, piazze):
    """La terra battuta: strisce lungo le spezzate (punti, mezza larghezza) e lo slargo dell'aia, col bordo che si sfrangia."""
    t = m.materiale("deco_uli_sterrato", tex="props/uli_sterrato", cutout=True); q = 0
    tp = m.materiale("deco_uli_aia", (247, 242, 232), "sterrato")
    for pt, w in tratti:
        q += 1; y = .04 + q * .004; pt = [V(x, y, z) for x, z in pt]; s = 0.
        L = []
        for i, p in enumerate(pt):
            d = norm(pt[min(i + 1, len(pt) - 1)] - pt[max(i - 1, 0)]); L.append(V(-d[2], 0, d[0]))
        for i in range(len(pt) - 1):
            l = np.linalg.norm(pt[i + 1] - pt[i]) / 3
            for v in (-1, 1): m.quad(t, pt[i], pt[i] + L[i] * v * w, pt[i + 1] + L[i + 1] * v * w, pt[i + 1], fuori=SU, uv=[(s, 0), (s, 1), (s + l, 1), (s + l, 0)])
            s += l
    for (x, z), rx, rz in piazze:
        q += 1; n = 20; c = V(x, .04 + q * .004, z)
        b = [c + V(math.cos(i * 2 * math.pi / n) * rx, 0, math.sin(i * 2 * math.pi / n) * rz) * m.rng.uniform(.88, 1.1) for i in range(n)]
        d = [q + (c - q) * min(1, 2.1 / np.linalg.norm(q - c)) for q in b]        # dentro terra piena, vista dall'alto; attorno l'orlo che si sfrangia
        piena = lambda q: (q[0] / 3, q[2] / 3)
        for i in range(n):
            j = (i + 1) % n; u0, u1 = i * .7, i * .7 + .7
            m.tri(tp, [c, d[i], d[j]], [SU] * 3, [piena(c), piena(d[i]), piena(d[j])])
            m.quad(t, d[i], b[i], b[j], d[j], fuori=SU, uv=[(u0, 0), (u0, 1), (u1, 1), (u1, 0)])


def rete(m, x, z, lx, lz, giro):
    """Rete stesa sotto un ulivo: un telo appena mosso, coi bordi alzati."""
    t = m.materiale("deco_uli_rete", tex="props/uli_rete"); R = m.rng; n = 7; g = {}; c, s = math.cos(giro), math.sin(giro)
    for i in range(n):
        for j in range(n):
            a, b = (i / (n - 1) - .5) * lx * R.uniform(.96, 1.04), (j / (n - 1) - .5) * lz * R.uniform(.96, 1.04)
            bordo = i in (0, n - 1) or j in (0, n - 1); g[i, j] = V(x + a * c - b * s, R.uniform(.1, .2) if bordo else R.uniform(.06, .12), z + a * s + b * c)
    for i in range(n - 1):
        for j in range(n - 1): m.quad(t, g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j], fuori=SU, doppio=True, uv=[(i / 2, j / 2), (i / 2, (j + 1) / 2), ((i + 1) / 2, (j + 1) / 2), ((i + 1) / 2, j / 2)])


def scala(m, piede, cima, largo=.42):
    """Scala a pioli da raccolta, che si stringe in cima."""
    l = m.materiale("deco_cmp_legno", tex="props/cmp_legno"); d = cima - piede; u = norm(np.cross(d, SU))
    for s in (-1, 1): m.tubo(l, piede + u * s * largo / 2, cima + u * s * largo * .28, .03, .025, 5)
    for i in range(1, 11): t = i / 11; w = largo * (.5 - .22 * t); m.tubo(l, piede + d * t - u * w, piede + d * t + u * w, .017, .017, 4, tappo=False)


# ---------------------------------------------------------------- il luogo

SANI_X, SANI_Z = (.5, 8, 15.5, 23, 30.5, 38), (14, 21.5, 29, 36.5, 44, 51.5)
SECCHI_X, SECCHI_Z = (-13.5, -21, -28.5, -36, -43), (-21, -13.5, -6, 1.5, 9, 16.5, 24, 31.5, 39, 46.5, 54)
FUOCO = (-18.5, -8., 13.5)                    # centro e raggio dell'incendio: verso la strada, si vede dal cancello
MURETTO = -7.                                 # x del muretto fra le due metà
CARTELLO = (-9.6, -10.2, 292)                 # x, z e giro: tra i bruciati e l'aia, girato verso il cancello


def alberi(via):
    """(nome, x, z, scala): le due metà del campo."""
    R = random.Random(32); out = []
    j = lambda q=.45: R.uniform(-q, q)
    for x in SANI_X:
        for z in SANI_Z:
            if z < 15 and 20 < x < 33: continue                                   # c'è il casolare
            if (x, z) in ((23, 44), (.5, 36.5)): continue                         # due fallanze
            out.append((f"ulivo_{R.randint(1, 4)}", x + j(), z + j(), R.uniform(.62, .78)))
    out += [("ulivo_2", 39.5, 7.5, .72), ("ulivo_3", -3.2, 9.2, 1.12)]            # quello grande c'era già prima del nonno
    for x in SECCHI_X:
        for z in SECCHI_Z:
            if dalla(via, x, z) < 7.5 or x < -52 + (z + 25) * .11 + 2: continue
            p, q, r = x + j(.6), z + j(.6), R.random()
            if math.hypot(x - FUOCO[0], z - FUOCO[1]) < FUOCO[2]: out.append((f"uliveto_bruciato_{R.randint(1, 3)}", p, q, R.uniform(.95, 1.15)))
            elif r < .13: continue
            elif r < .34: out.append((f"uliveto_ceppo_{R.randint(1, 2)}", p, q, R.uniform(.85, 1.1)))
            elif r < .43: out.append((f"ulivo_{R.randint(1, 4)}", p, q, R.uniform(.5, .6)))      # i pochi che resistono
            else: out.append((f"ulivo_secco_{R.randint(1, 2)}", p, q, R.uniform(.68, .84)))
    return out


def luogo():
    via = strada(); ciglio = parallela(via, 5.)
    G = V(*a_x(ciglio, 6.7)[:1], 0, a_x(ciglio, 6.7)[1]); A, B = a_x(via, 2), a_x(via, 12); d = norm(V(B[0] - A[0], 0, B[1] - A[1])); den = V(-d[2], 0, d[0])
    m = Modello("uliveto_nonna", 32)
    casolare(m, CASA); cancello(m, G, d)
    f = lambda p: (float(p[0]), float(p[2]))
    sterrato(m, [([f(G - den * 3.2), f(G), f(G + den * 3.5), (6.5, -4), (8.5, 1)], 2.1), ([(9, 1.5), (14, 1.2), (19, .6), (23.5, 1.2), (24.8, 3.9)], 1.5)], [((8, 1.5), 7.2, 5.6)])
    al = alberi(via); sani = [a for a in al if a[0].startswith("ulivo_") and "secco" not in a[0] and a[3] > .61]
    vicino = lambda x, z: min(sani, key=lambda a: math.hypot(a[1] - x, a[2] - z))
    for x, z, g in ((8, 14, .1), (15.5, 14, -.15), (8, 21.5, .05)):
        a = vicino(x, z); rete(m, a[1], a[2], 6.4, 6., g)
    a = vicino(15.5, 14); scala(m, V(a[1] - .9, 0, a[2] - 1.9), V(a[1] - .1, 2.9, a[2] - .25))
    ar = m.materiale("deco_uli_rete_rotolo", (196, 104, 48)); m.tubo(ar, V(11.2, .2, 10.4), V(12.9, .2, 10.9), .2, .17, 8)       # una rete ancora arrotolata
    m.salva()

    # intorno: libero da alberi e colture del gioco, dal ciglio della strada ai confini del campo
    ciglio3 = [p for p in parallela(via, 3.5) if -21 < p[0] < 42]
    area = [(-50, -27)] + [a_x(parallela(via, 3.5), -21.5)] + ciglio3 + [a_x(parallela(via, 3.5), 43)] + [(45, 57), (-41, 57)]
    muri = [[(MURETTO, 13.5), (MURETTO, 31)], [(MURETTO, 36), (MURETTO, 55)]]
    fila = lambda x0, x1: [a_x(ciglio, x0)] + [p for p in ciglio if x0 + .5 < p[0] < x1 - .5] + [a_x(ciglio, x1)]
    p0, p1 = f(G - d * 2.75), f(G + d * 2.75)
    muri += [fila(-7, p0[0])[:-1] + [p0], fila(-21, -12), [p1] + fila(p1[0], 21)[1:], fila(27, 41)]
    R = random.Random(7); al = [(n, x, z, s) for n, x, z, s in al]
    al += [("pozzo", 1.2, -7.2, .9), ("cassette_olive", 13.3, 7.9, 1), ("cassette_olive", 5.6, 10.6, 1), ("traino", 18.2, 9.2, 1),
           ("catasta_legna", 21.0, 9.6, 1), ("catasta_legna", -10.2, 11.8, 1), ("fico_india_1", 32.6, 11.6, 1.35), ("fico_india_3", 33.2, 9.2, 1.2),
           ("fico_india_2", 24.6, 11.9, 1.3), ("masso_2", -4.6, -9.5, .8), ("masso_4", 34, 1.5, .8)]
    # l'erba: fiorita di qua, secca di là (dentro la zona libera il gioco non ne semina)
    tronchi = [(x, z) for n, x, z, _ in al]; casa = lambda x, z: abs(x - CASA[0]) < 5.4 and abs(z - CASA[2]) < 3.8
    for _ in range(1200):
        x, z = R.uniform(-48, 44), R.uniform(-24, 56)
        if dalla(via, x, z) < 6 or x < -50 + (z + 25) * .11 or math.hypot((x - 8) / 8.5, (z - 1.5) / 7) < 1 or casa(x, z) or abs(x - 6.7) < 3 and z < 0 or 9 < x < 26 and 0 < z < 4: continue
        if math.hypot(x - FUOCO[0], z - FUOCO[1]) < FUOCO[2] + 1 or min(math.hypot(x - a, z - b) for a, b in tronchi) < 1.1: continue
        if any(abs(x - a) < 3.6 and abs(z - b) < 3.4 for a, b in ((8, 14), (15.5, 14), (8, 21.5))): continue
        secca = R.random() < (.85 if x < MURETTO else .35); al.append(("erba_secca" if secca else "erba_fiorita", x, z, R.uniform(.7, 1.15)))
        if sum(a[0].startswith("erba") for a in al) >= 230: break
    # quello che cambia con la missione dell'incendio: secchi con l'erba alta prima, di carbone col cartello dopo
    bruciati = [a for a in al if a[0].startswith("uliveto_bruciato")]; al = [a for a in al if a not in bruciati]
    R = random.Random(9); prima = [(f"ulivo_secco_{R.randint(1, 2)}", x, z, R.uniform(.7, .84)) for _, x, z, _ in bruciati]
    while len(prima) < len(bruciati) + 22:
        a, r = R.uniform(0, 6.28), FUOCO[2] * math.sqrt(R.random()); x, z = FUOCO[0] + math.cos(a) * r, FUOCO[1] + math.sin(a) * r
        if dalla(via, x, z) > 6 and min(math.hypot(x - b[1], z - b[2]) for b in bruciati) > 1: prima.append(("erba_secca", x, z, R.uniform(.8, 1.2)))
    n = lambda v: ("%.1f" % v).replace("-0.0", "0.0").removesuffix(".0")
    voci = lambda l: ";".join(f"{a}:{n(x)},{n(z)}" + (f",{s:.2f}".rstrip("0").rstrip(".") if abs(s - 1) > .004 else "") for a, x, z, s in l)
    cambi = [dict(missione="c1_02b_gli_ulivi", prima=voci(prima), dopo=voci(bruciati) + ";uliveto_cartello:%s,%s,1,%d" % (n(CARTELLO[0]), n(CARTELLO[1]), CARTELLO[2]),
                  fuochi=";".join(f"{n(x)},{n(z)},{R.uniform(.6, 1):.1f}" for _, x, z, _ in bruciati))]
    return dict(landmark="insegna", modello=LUOGO, clearRadius=0, heading=GIRO,
                clearArea=";".join("%s,%s" % tuple(map(n, fuori(*p))) for p in area),
                muretti="|".join(";".join("%s,%s" % tuple(map(n, p)) for p in q) for q in muri),
                arredi=voci(al), cambi=cambi), al + prima + bruciati


def scrivi(campi):
    f = os.path.join(RES, "world.json"); s = open(f, encoding="utf-8", newline="").read()
    riga = next(r for r in s.splitlines() if f'"id": "{LUOGO}"' in r)
    p = json.loads(riga.strip().rstrip(",")); p.update(campi)
    p = {k: p[k] for k in ("id", "name", "lat", "lon", "landmark", "modello", "clearRadius", "heading", "clearArea", "muretti", "arredi", "cambi")}
    nuova = riga[:len(riga) - len(riga.lstrip())] + "{ " + json.dumps(p, ensure_ascii=False)[1:-1] + " }" + ("," if riga.rstrip().endswith(",") else "")
    open(f, "w", encoding="utf-8", newline="").write(s.replace(riga, nuova))


if __name__ == "__main__":
    texture(); bruciati(); ceppi(); cartello()
    campi, al = luogo(); scrivi(campi)
    conta = {}
    for a in al: k = re.sub(r"_\d$", "", a[0]); conta[k] = conta.get(k, 0) + 1
    print(conta)
