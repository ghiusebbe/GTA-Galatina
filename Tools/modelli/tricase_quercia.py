#!/usr/bin/env python3
"""
La Quercia Vallonea di Tricase, detta dei Cento Cavalieri (missioni s_tricase_quercia e c5_02): albero vero, misure e fonti in
Tools/sorgenti/tricase_quercia/LEGGIMI.md.

Una chioma larga 32 m che scende quasi a terra, su un tronco basso e grosso; attorno il recinto di muretti a secco, il prato secco
e lo slargo sterrato dove ci si ferma con l'auto. La chioma non è una palla: i ciuffi stanno sulla cupola vera (raggio diverso in ogni
direzione, letto dalle foto aeree) e ognuno è attaccato con un ramo al ramo grosso più vicino.

Scrive Props/tricase_quercia.json, i disegni Textures/props/quercia_*.png e la riga del luogo in world.json (x = est, z = nord).
Non serve Blender. Se cambia la strada st_marina_serra va rilanciato: recinto e slargo la seguono.

    python3 Tools/modelli/tricase_quercia.py
"""
import json
import math
import os
import random
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from campagna_arredi import RES, SU, TEX, V, Modello, norm  # noqa: E402
from uliveto_nonna import a_x, dalla, nodoso, parallela  # noqa: E402

LUOGO = "tricase_quercia"
# raggio della chioma in metri, ogni 45 gradi da est in senso antiorario (E, NE, N, NO, O, SO, S, SE)
RAGGI = (15.4, 14.5, 14.1, 13.5, 11.6, 15.3, 18.3, 16.7)
ALTA = 18.2                                    # altezza della chioma sopra il tronco
SPIANTA = math.radians(-18)                    # verso lo slargo (est-sud-est) i rami bassi si aprono e si vede il tronco


def strada():
    """La strada davanti (strade.json) in metri dal luogo, da ovest a est."""
    sys.path.insert(0, os.path.join(RES, "..", "..", "..", "..", "Tools"))
    from proiezione import Proiezione
    w = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    p = next(p for p in w["pois"] if p["id"] == LUOGO)
    cx, cz = Proiezione(w).gioco(p["lat"], p["lon"])
    cx, cz = cx + p["offset"]["x"], cz + p["offset"]["y"]
    r = next(r for r in json.load(open(os.path.join(RES, "strade.json"), encoding="utf-8"))["roads"] if r["id"] == "st_marina_serra")["points"]
    pt = [(x - cx, z - cz) for x, z in zip(r[::2], r[1::2])]
    pt = [q for q in pt if math.hypot(*q) < 170]
    return pt if pt[0][0] < pt[-1][0] else pt[::-1]


# ---------------------------------------------------------------- texture

def texture():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    rng, R = np.random.default_rng(12), random.Random(12)

    def salva(im, nome, ritaglio=False):
        (im if isinstance(im, Image.Image) else Image.fromarray(np.clip(im, 0, 255).astype("uint8"))).save(os.path.join(TEX, nome + ".png"), optimize=True)
        dst = os.path.join(TEX, nome + ".png.meta")
        if os.path.exists(dst): return
        s = open(os.path.join(TEX, ("chioma_ulivo" if ritaglio else "corteccia_ulivo") + ".png.meta"), encoding="utf-8").read()
        guid = "%032x" % random.Random("quercia " + nome).getrandbits(128)
        open(dst, "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, s, count=1))

    def nuvole(n, lato):
        q = np.pad(rng.random((n, n)), 2, mode="wrap"); k = lato // n
        g = Image.fromarray((q * 255).astype("uint8")).resize((k * (n + 4),) * 2, Image.BICUBIC)
        return np.asarray(g, float)[2 * k:2 * k + lato, 2 * k:2 * k + lato] / 255

    def foglia(d, x, y, ang, l, col, nervo=None):
        """Foglia di vallonea: allungata, coi lobi a punta."""
        lato = []
        for i in range(9):
            t = i / 8; w = .27 * math.sin(math.pi * min(1, t * .92 + .08)) ** .7 * (1.22 if i % 2 else .74)
            lato.append((t, w))
        c, s = math.cos(ang), math.sin(ang)
        q = [(t, w) for t, w in lato] + [(t, -w) for t, w in reversed(lato)]
        d.polygon([(x + (c * (t - .3) - s * w) * l, y + (s * (t - .3) + c * w) * l) for t, w in q], fill=col)
        if nervo: d.line((x - c * .28 * l, y - s * .28 * l, x + c * .6 * l, y + s * .6 * l), fill=nervo, width=max(1, int(l * .05)))

    # una fronda, 2,3 m di lato: rametti storti che partono dal centro, con le foglie a rosetta e dei vuoti in mezzo; dentro scura, fuori chiara
    N, K = 256, 4; im = Image.new("RGBA", (N * K, N * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); M = N * K / 2; rosette = []
    for i in range(10):
        a = i * 2 * math.pi / 10 + R.uniform(-.3, .3); L = M * R.choice((.97, .93, .86, .72, .6)); p = [M, M]; n = 7
        for k in range(n):
            a += R.uniform(-.22, .22); q = [p[0] + math.cos(a) * L / n, p[1] + math.sin(a) * L / n]
            d.line((*p, *q), fill=(80, 68, 56, 255), width=int(11 - k * 1.2)); p = q; rosette.append((*p, a, (k + 1) / n * L / M))
            if k > 1:
                b = a + R.choice((-1, 1)) * R.uniform(.6, 1.2); l = M * R.uniform(.12, .24); e = (p[0] + math.cos(b) * l, p[1] + math.sin(b) * l)
                d.line((*p, *e), fill=(80, 68, 56, 255), width=4); rosette.append((*e, b, min(1, (k + 1.6) / n * L / M)))
    rosette = [q for q in rosette if R.random() > .12]; rosette.sort(key=lambda q: q[3] + R.uniform(-.25, .25))
    for x, y, t, r in rosette:
        luce = .56 + .5 * r + R.uniform(-.1, .1)
        for j in range(R.randint(6, 9)):
            a = R.gauss(t, 1.25); l = R.uniform(50, 74)
            b = R.choice(((88, 104, 72), (100, 116, 80), (114, 128, 92), (94, 110, 80), (80, 96, 66), (150, 158, 130)))
            k1 = luce * R.uniform(.86, 1.14); c = tuple(int(min(255, v * k1 * R.uniform(.97, 1.03))) for v in b); px, py = x + math.cos(a) * l * .5, y + math.sin(a) * l * .5
            if 34 < px < N * K - 34 and 34 < py < N * K - 34: foglia(d, px, py, a, l, c + (255,), tuple(int(min(255, v * 1.18)) for v in c) + (255,))
    a = im.getchannel("A").resize((N, N), Image.LANCZOS)
    base = Image.new("RGB", im.size, (84, 98, 70)); base.paste(im.convert("RGB"), mask=im.getchannel("A"))
    f = base.resize((N, N), Image.LANCZOS).convert("RGBA"); f.putalpha(a); salva(f, "quercia_foglie", True); print("fronda piena al %d%%" % (np.asarray(a) > 127).mean().__mul__(100))

    # corteccia, 1,3 m: placche lunghe divise da solchi profondi, grigio scura
    y, x = np.mgrid[0:128, 0:128]; fase = x / 128 * 17 + (nuvole(4, 128) - .5) * 1.1 + (nuvole(16, 128) - .5) * 1.1
    solco = np.abs((fase % 1) - .5) * 2; taglio = np.abs(((y / 128 * 7 + np.floor(fase) * .37 + (nuvole(16, 128) - .5) * .8) % 1) - .5) * 2
    v = np.clip((solco - .1) * 1.9, 0, 1) * np.clip((taglio + .35) * 1.5, 0, 1) * (.7 + .3 * nuvole(32, 128))
    b = np.array((66, 58, 51)) * (1 - v[..., None]) + np.array((124, 113, 100)) * v[..., None]
    b *= (.88 + .2 * nuvole(4, 128))[..., None]; lic = np.clip((nuvole(8, 128) - .7) * 3, 0, .3)[..., None]
    salva(b * (1 - lic) + np.array((134, 138, 118)) * lic, "quercia_corteccia")

    # le foglie cadute: fitte, brune, col bordo che si dirada nell'erba (v 0 = pieno, v 1 = orlo)
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fondo = Image.fromarray(np.clip(np.array((104, 80, 56)) * (.8 + .4 * nuvole(16, 128))[..., None], 0, 255).astype("uint8")).resize((512, 512), Image.BICUBIC)
    for i in range(1500):
        v = R.random(); px, py = R.uniform(0, 512), (1 - v) * 512
        if v > .5 and R.random() < (v - .5) * 1.9: continue
        c = R.choice(((132, 100, 64), (150, 118, 78), (112, 84, 56), (164, 136, 96), (98, 76, 54), (120, 104, 72))); a, l = R.uniform(0, 6.28), R.uniform(24, 36)
        for q in (-512, 0, 512): foglia(d, px + q, py, a, l, c + (255,))
    A = np.asarray(im.getchannel("A"), float); t = np.linspace(1, 0, 512)[:, None]
    pieno = np.clip((.56 + (np.asarray(Image.fromarray((nuvole(16, 128) * 255).astype("uint8")).resize((512, 512))) / 255. - .5) * .5 - t) * 12, 0, 1) * 255
    fondo.paste(im.convert("RGB"), mask=im.getchannel("A"))
    o = fondo.convert("RGBA"); o.putalpha(Image.fromarray(np.maximum(A, pieno).astype("uint8"))); salva(o.resize((128, 128), Image.LANCZOS), "quercia_foglie_secche", True)
    p = Image.fromarray(np.clip(np.array((104, 80, 56)) * (.8 + .4 * nuvole(16, 128))[..., None], 0, 255).astype("uint8")).resize((512, 512), Image.BICUBIC); d = ImageDraw.Draw(p)
    for i in range(1700):
        c = R.choice(((132, 100, 64), (150, 118, 78), (112, 84, 56), (164, 136, 96), (98, 76, 54), (120, 104, 72))); a, l = R.uniform(0, 6.28), R.uniform(24, 36); px, py = R.uniform(0, 512), R.uniform(0, 512)
        for q in (-512, 0, 512):
            for w in (-512, 0, 512): foglia(d, px + q, py + w, a, l, c)
    salva(p.resize((128, 128), Image.LANCZOS), "quercia_foglie_secche_piene")

    # la tabella di legno all'ingresso
    k, W, H = 3, 256, 160
    legno = np.zeros((H, W, 3)); g = np.asarray(Image.fromarray((rng.random((H, 6)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), float) / 255
    legno[:] = np.array((116, 82, 52)); legno *= (.8 + .34 * g)[..., None]
    for r in (40, 80, 120): legno[r - 1:r + 1] *= .55
    im = Image.fromarray(np.clip(legno, 0, 255).astype("uint8")).resize((W * k, H * k), Image.BICUBIC); d = ImageDraw.Draw(im)

    def car(n):
        for f in ("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf", "timesbd.ttf", "DejaVuSans-Bold.ttf"):
            try: return ImageFont.truetype(f, n * k)
            except OSError: pass
        return ImageFont.load_default()
    crema = (238, 226, 192)
    d.rectangle((6 * k, 6 * k, (W - 6) * k, (H - 6) * k), outline=crema, width=2 * k)
    foglia(d, 52 * k, 34 * k, 0, 34 * k, crema, (116, 82, 52)); foglia(d, 204 * k, 34 * k, math.pi, 34 * k, crema, (116, 82, 52))
    d.ellipse((120 * k, 22 * k, 136 * k, 42 * k), fill=crema); d.pieslice((116 * k, 16 * k, 140 * k, 40 * k), 180, 360, fill=(206, 182, 132))
    for yy, s, n in ((66, "QUERCIA", 26), (93, "VALLONEA", 26), (120, "detta dei Cento Cavalieri", 14), (140, "albero monumentale", 12)):
        d.text((W * k / 2, yy * k), s, font=car(n), fill=crema, anchor="mm")
    salva(im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 0)), "quercia_cartello")


# ---------------------------------------------------------------- l'albero

def raggio(a):
    """Quanto è larga la chioma in quella direzione (curva morbida fra le otto misure)."""
    t = (a / (math.pi / 4)) % 8; i = int(t); f = t - i; p = [RAGGI[(i + k) % 8] for k in (-1, 0, 1, 2)]
    return p[1] + .5 * f * (p[2] - p[0] + f * (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3] + f * (3 * (p[1] - p[2]) + p[3] - p[0])))


def gobbe(a, r):
    return math.sin(a * 3 + 1.1) * .5 + math.sin(a * 5 - r * 4 + .4) * .45 + math.sin(a * 2 + r * 7) * .4


def sopra(a, r):
    """Quota della cupola a quella frazione r del raggio."""
    return 1.6 + (ALTA - 1.6) * max(0., 1 - r ** 2.7) ** .36 + gobbe(a, r) * .8 * (1 - r ** 6)


def orlo(a):
    """Quota a cui si fermano i rami bassi: quasi a terra a sud e a nord, più alti verso lo slargo e a ovest."""
    return 1.7 + 2. * math.exp(-((math.remainder(a - SPIANTA, 2 * math.pi)) / .34) ** 2) + .9 * math.exp(-((math.remainder(a - math.pi, 2 * math.pi)) / .5) ** 2)


def pt(a, r, y):
    return V(math.cos(a) * r, y, math.sin(a) * r)


def albero(m):
    R = m.rng
    tr = m.materiale("quercia_tronco", tex="props/quercia_corteccia")
    ra = m.materiale("deco_quercia_rami", tex="props/quercia_corteccia")
    fo = [m.materiale(n, c, "props/quercia_foglie", True) for n, c in (("quercia_foglie_sole", (255, 255, 250)), ("quercia_foglie", (222, 228, 222)), ("quercia_foglie_ombra", (184, 196, 186)))]

    # tronco: 4,25 m di giro a petto d'uomo, svasato al piede, un po' storto; costoloni che diventano radici
    asse = [V(0, -.5, 0), V(0, 0, 0), V(.02, .45, 0), V(.05, 1.3, .02), V(.02, 2.5, .08), V(-.08, 3.5, .1), V(-.1, 4.5, .05)]
    nodoso(m, tr, asse, [1.2, 1.1, .82, .68, .66, .74, .55], lati=13, nodi=.1, metri=1.3)
    for i in range(7):
        a = i * 2 * math.pi / 7 + R.uniform(-.25, .25); l = R.uniform(1.5, 2.3)
        nodoso(m, tr, [pt(a, .42, 1.15), pt(a, .82, .38), pt(a + .1, 1.25, .1), pt(a + R.uniform(-.1, .3), l, -.12)], [.2, .3, .2, .05], lati=6, nodi=.12, metri=1.3)

    # rami maestri: (direzione, da che quota, dove arriva: frazione del raggio e quota, spessore, quanto cade in punta)
    rami = [(272, 3.6, .93, 4.4, .36, 1.6), (312, 3.9, .84, 7.6, .33, .6), (352, 3.7, .8, 7.4, .31, .4), (38, 3.6, .92, 5.2, .33, 1.4), (82, 3.8, .92, 4.6, .35, 1.6),
            (128, 3.7, .9, 5.2, .31, 1.2), (176, 3.6, .86, 6.2, .3, .8), (226, 3.7, .93, 4.4, .34, 1.6), (250, 4.3, .74, 11.4, .32, 0), (330, 4.4, .68, 12., .31, 0),
            (22, 4.3, .72, 11.4, .31, 0), (104, 4.4, .72, 11.4, .32, 0), (152, 4.2, .7, 11.6, .3, 0), (200, 4.3, .72, 11.4, .28, 0),
            (290, 4.5, .36, 15., .3, 0), (62, 4.5, .4, 14.8, .3, 0), (180, 4.5, .36, 15., .28, 0), (120, 4.5, .1, 16., .32, 0)]
    ossa = []                                                       # punti a cui attaccare i rametti: (posto, spessore)
    for g, y0, fr, y1, sp, cade in rami:
        a = math.radians(g); giro = R.uniform(-.22, .22); L = raggio(a + giro) * fr; n = 7; p = []
        for i in range(n + 1):
            t = i / n; aa = a + giro * t; y = y0 + (y1 + cade - y0) * math.sin(t * math.pi / 2) ** (.85 if fr > .5 else 1.1) - cade * max(0, (t - .55) / .45) ** 2
            j = 0 if i in (0, n) else .34 + .22 * t
            p.append(pt(aa, .25 + L * t ** (1. if fr > .5 else 1.25), y) + V(R.uniform(-j, j), R.uniform(-j, j) * .8, R.uniform(-j, j)))
        s = [sp * (1 - .8 * (i / n) ** .8) for i in range(n + 1)]
        nodoso(m, ra, p, s, lati=8 if sp > .3 else 7, nodi=.12, metri=1.3)
        ossa += [(p[i] * (1 - f) + p[i + 1] * f, s[i]) for i in range(1, n) for f in (0, .5)]
        for i in (2, 3, 4, 5):                                      # rami secondi, da una parte e dall'altra
            d = norm(p[i + 1] - p[i - 1]); lato = norm(np.cross(d, SU)) * (1 if i % 2 else -1); l = L * R.uniform(.2, .32) + 1.
            q = [p[i], p[i] + (d * .6 + lato * .5 + V(0, .25, 0)) * l * .5 + V(0, R.uniform(-.2, .3), 0), p[i] + (d * .75 + lato * .75 + V(0, R.uniform(.05, .45), 0)) * l]
            r = s[i] * .55; nodoso(m, ra, q, [r, r * .7, r * .35], lati=5, nodi=.12, metri=1.3); ossa += [((q[0] + q[1]) / 2, r), (q[1], r * .7), ((q[1] + q[2]) / 2, r * .5), (q[2], r * .4)]

    # ciuffi sulla cupola: punti ben distribuiti sulla superficie, dall'orlo dei rami bassi fino in cima
    def sulla_cupola():
        while True:
            a, r = R.uniform(0, 2 * math.pi), math.sqrt(R.random())
            pende = min(6., abs(sopra(a, min(.995, r + .02)) - sopra(a, max(0, r - .02))) / (.04 * raggio(a)))
            if R.random() * 6.1 < math.hypot(1, pende):
                if r > .9: y = R.uniform(orlo(a), sopra(a, .9)); r = max(r, 1 - .1 * ((y - orlo(a)) / (sopra(a, .9) - orlo(a))) ** 2)
                else: y = sopra(a, r)
                return a, r, y

    def buco(a, r, y):
        """Dove si vede il cielo: i rami bassi si staccano dalla cupola, e qualche vuoto qua e là."""
        fascia = math.exp(-((y - 7.4) / 1.1) ** 2) * (r > .8) * (.5 + .5 * math.sin(a * 2 + 2.6))
        return fascia > .45 or math.sin(a * 7 + y * .9) * math.sin(y * 1.3 - a * 3) > .62

    centri = []
    while len(centri) < 142:
        meglio = None
        for _ in range(24):
            a, r, y = sulla_cupola()
            mosso = R.uniform(-1.3, .9); c = pt(a, raggio(a) * r + (mosso - 1.) * r ** 2, y + (mosso - .9) * (1 - r ** 4)); q = min((np.linalg.norm((c - b) * V(1, 1.25, 1)) for b, _, _ in centri), default=99)
            if not buco(a, r, y) and (meglio is None or q > meglio[0]): meglio = (q, c, a, r)
        centri.append(meglio[1:])
    frangia, prove = [], 0                                          # i rami bassi che pendono, un po' più dentro dell'orlo
    while len(frangia) < 36 and prove < 4000:
        prove += 1; a, r = R.uniform(0, 6.283), R.uniform(.7, .97); c = pt(a, raggio(a) * r - .8, orlo(a) + .9 + (R.uniform(0, 1) ** 1.6) * 3.4 + max(0, .93 - r) * 13)     # più dentro stanno più alti: sotto ci si cammina
        if min((np.linalg.norm(c - b) for b, _, _ in frangia + [(k[0], 0, 0) for k in centri]), default=99) > 1.75: frangia.append((c, r, 0))
    fuori = [(c, r, 0) for c, a, r in centri] + frangia + [(V(x, y, z), .1, 0) for x, y, z in ((-1.2, 18.9, 1.), (4.5, 17.9, -5.2), (-6.4, 17.3, 4.6))]     # qualche cima che spunta
    dentro, prove = [], 0                                           # sotto la cupola: il soffitto scuro che si vede stando all'ombra
    while len(dentro) < 24 and prove < 4000:
        prove += 1; a, r = R.uniform(0, 6.283), math.sqrt(R.uniform(.02, .74)); y = sopra(a, r) - R.uniform(3.2, 6.); c = pt(a, raggio(a) * r, max(y, 6.2 + R.uniform(0, 1.5)))
        if min((np.linalg.norm(c - b) for b, _, _ in dentro), default=99) > 3.2: dentro.append((c, r, 1))

    cuore = V(0, 7, 0)
    for c, r, giu in fuori + dentro:
        rx, ry = R.uniform(1.9, 2.8), R.uniform(.8, 1.3)
        if giu: rx, ry = rx * .95, ry * .8
        o, sp = min(ossa, key=lambda k: np.linalg.norm(k[0] - c) + max(0, k[0][1] - c[1]) * .5)
        l = np.linalg.norm(o - c); d = c - o                        # il rametto che lo regge
        nodoso(m, ra, [o, o + d * .5 + V(R.uniform(-.2, .2), .1 * l, R.uniform(-.2, .2)), c + norm(d) * .5], [min(sp, .035 + .02 * l), .03 + .008 * l, .015], lati=4, nodi=.05, metri=1.3)
        cupola = norm((c - cuore) * V(1, 1.35, 1))
        for i in range(10 if giu else 13):
            u = norm(V(R.gauss(0, 1), R.gauss(0, 1) + .2, R.gauss(0, 1))); p = c + u * V(rx, ry, rx) * R.random() ** .45 * R.uniform(.75, 1.15)
            n = norm(u + V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)) * .85 + cupola * .3); e1 = norm(np.cross(n, V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)))) * R.uniform(1., 1.32); e2 = np.cross(n, e1)
            q = [p - e1 - e2, p + e1 - e2, p + e1 + e2, p - e1 + e2]
            if min(k[1] for k in q) < 1.2: continue
            storta = V(R.uniform(-.3, .3), R.uniform(-.25, .3), R.uniform(-.3, .3)); nv = [norm(norm((k - c) / V(rx, ry, rx)) * .55 + cupola * .65 + storta) for k in q]
            sole = u[1] * .5 + cupola[1] * .7 + R.uniform(-.2, .2); mt = fo[2] if giu or sole < .02 else fo[0] if sole > .72 else fo[1]
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            P = m.parti.setdefault(mt, {"v": [], "n": [], "uv": [], "t": []}); k = len(P["v"])
            P["v"] += q; P["n"] += nv; P["uv"] += uv; P["t"] += [k, k + 1, k + 2, k, k + 2, k + 3, k, k + 2, k + 1, k, k + 3, k + 2]     # si vede dai due lati


# ---------------------------------------------------------------- a terra

def chiazza(m, piena, orlo_mat, c, contorno, y, largo, metri=3., passo=.33):
    """Una macchia sul terreno: dentro piena, attorno una striscia che si sfrangia. Contorno in giro, visto dal centro c."""
    c = V(c[0], y, c[1]); b = [V(x, y, z) for x, z in contorno]; s = 0.; n = len(b)
    d = [q + (c - q) * min(.9, largo / np.linalg.norm(q - c)) for q in b]
    mezzo = [q + (c - q) * .5 for q in d]; pr = lambda q: (q[0] / metri, q[2] / metri)
    for i in range(n):
        j = (i + 1) % n; l = np.linalg.norm(b[j] - b[i]) * passo
        m.tri(piena, [c, mezzo[i], mezzo[j]], [SU] * 3, [pr(c), pr(mezzo[i]), pr(mezzo[j])])
        m.quad(piena, mezzo[i], d[i], d[j], mezzo[j], fuori=SU, uv=[pr(k) for k in (mezzo[i], d[i], d[j], mezzo[j])])
        m.quad(orlo_mat, d[i], b[i], b[j], d[j], fuori=SU, uv=[(s, 0), (s, 1), (s + l, 1), (s + l, 0)]); s += l


def tabella(m, c, giro):
    """La tabella di legno all'ingresso, 1,5 x 0,94 m su due pali, col tettuccio."""
    le = m.materiale("quercia_legno", tex="props/cmp_legno"); fa = m.materiale("quercia_cartello", tex="props/quercia_cartello")
    a = math.radians(giro); dx, dz = V(math.cos(a), 0, -math.sin(a)), V(math.sin(a), 0, math.cos(a)); L, G, A = .75, .85, .94
    for s in (-1, 1): m.tubo(le, c + dx * s * (L + .05) - SU * .3, c + dx * s * (L + .05) + SU * (G + A + .16), .06, .055, 6)
    q = [c - dx * L + SU * G, c - dx * L + SU * (G + A), c + dx * L + SU * (G + A), c + dx * L + SU * G]
    m.quad(fa, *[p - dz * .035 for p in q], fuori=-dz, uv=[(0, 0), (0, 1), (1, 1), (1, 0)]); m.quad(le, *[p + dz * .035 for p in q], fuori=dz)
    for s in (-1, 1): m.scatola(le, c + SU * (G + A + .1) + dz * s * .15, (2 * L + .5, .035, .36), yaw=giro, pitch=s * 24)


def luogo():
    via = strada(); m = Modello(LUOGO, 41); albero(m); R = random.Random(41)
    ciglio, muro = parallela(via, 3.1), parallela(via, 4.9); sul = lambda l, x: a_x(l, x)

    # foglie secche sotto la chioma
    pi, bo = m.materiale("deco_quercia_lettiera", tex="props/quercia_foglie_secche_piene"), m.materiale("deco_quercia_lettiera_orlo", tex="props/quercia_foglie_secche", cutout=True)
    n = 26; chiazza(m, pi, bo, (0, 0), [(math.cos(i * 2 * math.pi / n) * raggio(i * 2 * math.pi / n) * .68 * R.uniform(.88, 1.1), math.sin(i * 2 * math.pi / n) * raggio(i * 2 * math.pi / n) * .62 * R.uniform(.88, 1.1)) for i in range(n)], .06, 2.6)
    # lo slargo: dal ciglio della strada fin sotto il muretto
    pr = m.materiale("deco_quercia_prato", (232, 222, 206), "prato_secco"); q0, q1 = [(-47, 13), (-31, 10.6), (-12, 12), (8, 11.4), (24, 7.6), (43, 1), (56, -9), (58.5, -10)], muro
    for i in range(35):
        x0, x1 = -47 + i * 3, -44 + i * 3; g = [(V(x, .035, sul(q1, x)[1]), V(x, .035, sul(q0, x)[1])) for x in (x0, x1)]
        for k in range(6): p = [g[0][0] + (g[0][1] - g[0][0]) * k / 6, g[0][0] + (g[0][1] - g[0][0]) * (k + 1) / 6, g[1][0] + (g[1][1] - g[1][0]) * (k + 1) / 6, g[1][0] + (g[1][1] - g[1][0]) * k / 6]; m.quad(pr, *p, fuori=SU, uv=[(v[0] / 5, v[2] / 5) for v in p])
    te, to = m.materiale("deco_quercia_slargo", (204, 206, 216), "sterrato"), m.materiale("deco_quercia_slargo_orlo", tex="props/uli_sterrato", cutout=True)
    bordo = [sul(ciglio, x) for x in (15.5, 20, 25, 30, 35, 39.5)] + [(37.2, -20.4), (33, -17.2), (28.5, -15.8), (25.6, -13.4), (22.6, -14), (21.2, -17.2), (17.4, -20.6)]
    chiazza(m, te, to, (27.5, -20.8), bordo, .05, 1.3)
    tabella(m, V(21., 0, -16.3), 301)
    m.salva()

    # recinto di muretti a secco: lungo la strada, attorno allo slargo (con l'ingresso) e dalla parte dei campi
    fila = lambda x0, x1: [sul(muro, x0)] + [p for p in muro if x0 + 2 < p[0] < x1 - 2] + [sul(muro, x1)]
    muri = [[(-47, 13)] + fila(-47, 14.5) + [(18.4, -19.2), (22, -13.2)], [(25.6, -11.8), (29, -14), (34, -15.6), (38.6, -19.2)] + fila(41.5, 58),
            [(-47, 13), (-31, 10.6), (-12, 12), (8, 11.4), (24, 7.6), (43, 1), (56, -9), sul(muro, 58)], [(-30.5, 7.6), (-24.4, 6.4), (-23.5, 9.3)]]
    area = [(-50, sul(ciglio, -50)[1])] + [p for p in ciglio if -49 < p[0] < 60] + [(61, sul(ciglio, 61)[1]), (60, -8), (46, 6), (26, 12), (8, 16), (-12, 21), (-31, 16), (-50, 17)]

    # gli alberi attorno, dove sono nella foto aerea: fitti a est fra i muretti, uno a nord-ovest, due grandi oltre la strada
    al = [("leccio_1", 30, -6.5, 1.3), ("leccio_2", 37, -4, 1.55), ("leccio_1", 45, -9.5, 1.5), ("leccio_2", 51, -16.5, 1.2), ("leccio_2", -13, 17, 1.45),
          ("leccio_1", -6, -36, 1.75), ("leccio_2", -15.5, -33.5, 1.6), ("leccio_1", -38, 4, 1.05), ("fico_india_2", 55, -21, 1.1), ("masso_2", 24.5, -10, .7), ("masso_4", -20, -3, .7)]
    tronchi = [(x, z) for _, x, z, _ in al] + [(0, 0)]; dentro_recinto = lambda x, z: sul(muro, x)[1] + 1.2 < z < 9.5 - max(0, x - 8) * .3
    erba = 0
    for _ in range(3000):
        x, z = R.uniform(-45, 55), R.uniform(-26, 11); a = math.atan2(z, x)
        if not dentro_recinto(x, z) or math.hypot(x, z) < raggio(a) * .72 or math.hypot((x - 28) / 12, (z + 19) / 8.5) < 1 or min(math.hypot(x - i, z - j) for i, j in tronchi) < 1.3: continue
        al.append(("erba_secca", x, z, R.uniform(.7, 1.15))); erba += 1
        if erba >= 110: break
    n1 = lambda v: ("%.1f" % v).replace("-0.0", "0.0").removesuffix(".0"); lista = lambda q: ";".join("%s,%s" % tuple(map(n1, p)) for p in q)
    return dict(landmark="quercia", modello=LUOGO, clearRadius=0, heading=0, clearArea=lista(area), muretti="|".join(map(lista, muri)),
                arredi=";".join(f"{a}:{n1(x)},{n1(z)}" + (f",{s:.2f}".rstrip("0").rstrip(".") if abs(s - 1) > .004 else "") for a, x, z, s in al))


def scrivi(campi):
    f = os.path.join(RES, "world.json"); s = open(f, encoding="utf-8", newline="").read()
    riga = next(r for r in s.splitlines() if f'"id": "{LUOGO}"' in r)
    p = json.loads(riga.strip().rstrip(",")); p.update(campi)
    p = {k: p[k] for k in ("id", "name", "lat", "lon", "offset", "landmark", "modello", "clearRadius", "heading", "clearArea", "muretti", "arredi")}
    nuova = riga[:len(riga) - len(riga.lstrip())] + "{ " + json.dumps(p, ensure_ascii=False)[1:-1] + " }" + ("," if riga.rstrip().endswith(",") else "")
    open(f, "w", encoding="utf-8", newline="").write(s.replace(riga, nuova))


if __name__ == "__main__":
    texture(); scrivi(luogo())
