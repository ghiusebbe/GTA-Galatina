#!/usr/bin/env python3
"""
Arredi della campagna: muretti dei campi, vigne, orti, balle, serre, pannelli, casolari, pozzi, fichi d'India,
menhir, dolmen, specchie, pali della luce. Li mette in gioco Scripts/World/Campi.cs.

Non serve Blender: scrive direttamente i JSON di Resources/Salento/Props (coordinate di Unity: x destra, y alto,
z avanti, metri veri) e le texture piccole in Textures/props/cmp_*.png.
Nel JSON "box" sono le scatole di collisione (centro x y z, lati x y z); senza, ci si passa attraverso.

    python3 Tools/modelli/campagna_arredi.py            # modelli e texture
"""
import json, math, os, random
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento")
PROPS, TEX = os.path.join(RES, "Props"), os.path.join(RES, "Textures", "props")
V = lambda *a: np.array(a, float)
SU = V(0, 1, 0)


def norm(v):
    l = np.linalg.norm(v)
    return v / l if l > 1e-9 else v


class Modello:
    """Triangoli per materiale. Le facce si danno in senso antiorario o orario: il verso lo decide 'fuori'."""

    def __init__(self, nome, seme=1):
        self.nome, self.mat, self.parti, self.box, self.rng = nome, [], {}, [], random.Random(seme)

    def materiale(self, nome, colore=(1, 1, 1), tex=None, cutout=False):
        if nome not in [m["name"] for m in self.mat]:
            m = {"name": nome, "color": [round(c / 255, 4) if max(colore) > 1 else c for c in colore]}
            if tex: m["tex"] = tex
            if cutout: m["cutout"] = True
            self.mat.append(m)
        return nome

    def tri(self, mat, p, n, uv):
        P = self.parti.setdefault(mat, {"v": [], "n": [], "uv": [], "t": []})
        k = len(P["v"])
        P["v"] += list(p); P["n"] += list(n); P["uv"] += list(uv)
        # Unity: faccia davanti = prodotto vettoriale nel verso della normale
        dritto = np.dot(np.cross(p[1] - p[0], p[2] - p[0]), sum(n)) > 0
        P["t"] += [k, k + 1, k + 2] if dritto else [k, k + 2, k + 1]

    def quad(self, mat, a, b, c, d, fuori=None, uv=None, scala=0.25, normale=None, doppio=False):
        """Quadrilatero a-b-c-d (in giro). uv: quattro coppie, o proiezione 'a muro' in metri * scala."""
        a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d))
        n = norm(np.cross(c - a, d - b))
        if fuori is not None and np.dot(n, fuori) < 0: n = -n
        if uv is None:
            def pr(p):
                ax = np.argmax(np.abs(n))
                return ((p[2], p[0], p[0])[ax] * scala, (p[1], p[2], p[1])[ax] * scala)
            uv = [pr(p) for p in (a, b, c, d)]
        nn = normale if normale is not None else n
        if np.dot(np.cross(b - a, c - a), n) < 0:
            a, b, c, d = a, d, c, b
            uv = [uv[0], uv[3], uv[2], uv[1]]
        self.quad_n(mat, (a, b, c, d), n, nn, uv)
        if doppio: self.quad_n(mat, (a, d, c, b), -n, nn, [uv[0], uv[3], uv[2], uv[1]])

    def quad_n(self, mat, q, n, nn, uv):
        P = self.parti.setdefault(mat, {"v": [], "n": [], "uv": [], "t": []})
        k = len(P["v"])
        P["v"] += list(q); P["n"] += [nn] * 4; P["uv"] += list(uv)
        P["t"] += [k, k + 1, k + 2, k, k + 2, k + 3]

    def scatola(self, mat, c, lati, yaw=0., pitch=0., roll=0., scala=0.25, sotto=False, storto=0.):
        """Box col centro della BASE in c."""
        cy, sy, cp, sp, cr, sr = (f(math.radians(x)) for x in (yaw, pitch, roll) for f in (math.cos, math.sin))
        R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        w, h, l = lati[0] / 2, lati[1], lati[2] / 2
        P = {}
        for x in (-1, 1):
            for y in (0, 1):
                for z in (-1, 1):
                    j = V(*(self.rng.uniform(-storto, storto) for _ in range(3)))
                    P[x, y, z] = np.asarray(c, float) + R @ (V(x * w, y * h, z * l) + j)
        m = sum(P.values()) / 8
        for f in (((-1, 0, -1), (-1, 1, -1), (1, 1, -1), (1, 0, -1)), ((1, 0, 1), (1, 1, 1), (-1, 1, 1), (-1, 0, 1)),
                  ((1, 0, -1), (1, 1, -1), (1, 1, 1), (1, 0, 1)), ((-1, 0, 1), (-1, 1, 1), (-1, 1, -1), (-1, 0, -1)),
                  ((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), ((-1, 0, 1), (-1, 0, -1), (1, 0, -1), (1, 0, 1))):
            if f[0][1] == f[1][1] == f[2][1] == 0 and not sotto: continue
            q = [P[k] for k in f]
            self.quad(mat, *q, fuori=sum(q) / 4 - m, scala=scala)

    def tubo(self, mat, a, b, r0, r1=None, lati=8, tappo=True, mtappo=None, uv_h=1., liscio=True):
        a, b = np.asarray(a, float), np.asarray(b, float)
        r1 = r0 if r1 is None else r1
        d = norm(b - a)
        u = norm(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)))
        w = np.cross(d, u)
        D = [u * math.cos(2 * math.pi * i / lati) + w * math.sin(2 * math.pi * i / lati) for i in range(lati + 1)]
        L = np.linalg.norm(b - a)
        for i in range(lati):
            p = [a + D[i] * r0, b + D[i] * r1, b + D[i + 1] * r1, a + D[i + 1] * r0]
            u0, u1 = i / lati, (i + 1) / lati
            uv = [(u0, 0), (u0, L * uv_h), (u1, L * uv_h), (u1, 0)]
            n = [D[i], D[i], D[i + 1], D[i + 1]] if liscio else [norm(D[i] + D[i + 1])] * 4
            self.tri(mat, [p[0], p[1], p[2]], n[:3], uv[:3])
            self.tri(mat, [p[0], p[2], p[3]], [n[0], n[2], n[3]], [uv[0], uv[2], uv[3]])
        if tappo:
            for c, r, s in ((b, r1, 1), (a, r0, -1)):
                if r < .001: continue
                for i in range(lati):
                    q = lambda k: (.5 + .5 * math.cos(2 * math.pi * k / lati), .5 + .5 * math.sin(2 * math.pi * k / lati))
                    self.tri(mtappo or mat, [c, c + D[i] * r, c + D[i + 1] * r], [d * s] * 3, [(.5, .5), q(i), q(i + 1)])

    def urto(self, x, y, z, sx, sy, sz):
        self.box.append([x, y, z, sx, sy, sz])

    def salva(self):
        parti = []
        for nome, P in self.parti.items():
            m = [k["name"] for k in self.mat].index(nome)
            f = lambda L, d: [round(float(x), d) for q in L for x in q]
            parti.append({"m": m, "v": f(P["v"], 3), "n": f(P["n"], 2), "uv": f(P["uv"], 3) if self.mat[m].get("tex") else [], "t": P["t"]})
        d = {"materials": self.mat, "parts": parti}
        if self.box: d["box"] = [round(x, 3) for b in self.box for x in b]
        with open(os.path.join(PROPS, self.nome + ".json"), "w") as fo:
            json.dump(d, fo, separators=(",", ":"))
        meta = os.path.join(PROPS, self.nome + ".json.meta")
        if not os.path.exists(meta):
            guid = "%032x" % random.Random("campagna " + self.nome + ".json").getrandbits(128)
            with open(meta, "w", newline="\n") as fo:
                fo.write(f"fileFormatVersion: 2\nguid: {guid}\nTextScriptImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
        tri = sum(len(p["t"]) // 3 for p in parti)
        print(f"{self.nome:20} {tri:5} triangoli, {len(parti)} materiali")
        return tri


# ---------------------------------------------------------------- texture

def texture():
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(5); R = random.Random(5)

    def salva(img, nome, cutout=False):
        img.save(os.path.join(TEX, nome + ".png"), optimize=True)
        meta(nome, "chioma_ulivo" if cutout else "corteccia_ulivo")

    def meta(nome, modello):
        import re
        dst = os.path.join(TEX, nome + ".png.meta")
        if os.path.exists(dst): return
        s = open(os.path.join(TEX, modello + ".png.meta"), encoding="utf-8").read()
        guid = "%032x" % random.Random("campagna " + nome).getrandbits(128)
        open(dst, "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, s, count=1))

    def cutout(w, h, disegna, fondo):
        """Disegna a 4x su trasparente; sotto il trasparente resta il colore di fondo (niente bordi scuri)."""
        im = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0)); disegna(ImageDraw.Draw(im), w * 4, h * 4)
        a = im.getchannel("A").resize((w, h), Image.LANCZOS)
        base = Image.new("RGB", im.size, fondo); base.paste(im.convert("RGB"), mask=im.getchannel("A"))
        out = base.resize((w, h), Image.LANCZOS).convert("RGBA"); out.putalpha(a); return out

    def tono(c, k):
        return tuple(int(max(0, min(255, x * k))) for x in c)

    # foglie di vite: palmate, verdi con qualcuna che ingiallisce; il ciuffo riempie il centro
    def vite(d, w, h):
        for i in range(330):
            y = R.uniform(.05, .98) ** .9; x = .5 + R.uniform(-.5, .5) * (.98 - .35 * abs(y - .45))
            r = R.uniform(.035, .06) * w; a0 = R.uniform(0, 6.28)
            c = tono(R.choice(((92, 122, 48), (74, 106, 42), (112, 136, 54), (134, 140, 58))), .55 + .5 * i / 330 + R.uniform(-.1, .1))
            pt = []
            for k in range(20):
                a = a0 + k * 6.283 / 20; q = r * (.72 + .28 * abs(math.cos(a * 2.5 - a0 * 2.5)))
                pt.append((x * w + math.cos(a) * q, (1 - y) * h * .96 + math.sin(a) * q))
            d.polygon(pt, fill=c + (255,))
            if i % 9 == 0 and y < .5:
                for k in range(9): gx, gy = x * w + R.uniform(-9, 9), (1 - y) * h + R.uniform(-4, 22); d.ellipse([gx - 6, gy - 6, gx + 6, gy + 6], fill=(58, 40, 70, 255))
    salva(cutout(128, 128, vite, (84, 112, 46)), "cmp_vite", True)

    # ciuffo d'orto: foglie larghe dal centro in basso (carciofi, cavoli)
    def orto(d, w, h):
        for i in range(46):
            a = R.uniform(-1.45, 1.45); L = R.uniform(.45, .92) * h * (1 - .25 * abs(a)); x0, y0 = w / 2 + R.uniform(-.06, .06) * w, h * .99
            c = tono(R.choice(((120, 146, 110), (104, 134, 92), (88, 120, 70))), .6 + .45 * i / 46)
            tx, ty = x0 + math.sin(a) * L * .62, y0 - math.cos(a) * L; nx, ny = math.cos(a), math.sin(a); s = .055 * w; pt = []
            for lato in (1, -1):
                q = []
                for k in range(9):
                    t = k / 8; b = s * math.sin(math.pi * (t * .85 + .1)) * (1.25 if k % 2 else .7)
                    q.append((x0 + (tx - x0) * t + nx * b * lato, y0 + (ty - y0) * t + ny * b * lato))
                pt += q if lato == 1 else q[::-1]
            d.polygon(pt, fill=c + (255,)); d.line([(x0, y0), (tx, ty)], fill=tono(c, 1.25) + (255,), width=4)
    salva(cutout(128, 128, orto, (100, 128, 86)), "cmp_orto", True)

    # pomodori legati alle canne
    def pomodori(d, w, h):
        for i in range(260):
            y = R.uniform(0, .95); x = .5 + R.gauss(0, .17) * (1.1 - .5 * y); r = R.uniform(.02, .045) * w
            c = tono((86, 118, 50), .55 + .55 * i / 260 + R.uniform(-.1, .1)); px, py = x * w, (1 - y) * h
            a = R.uniform(0, 3.14); d.polygon([(px + math.cos(a + k * .785) * r * (1 if k % 2 else .55), py + math.sin(a + k * .785) * r * (1 if k % 2 else .55)) for k in range(8)], fill=c + (255,))
            if i % 13 == 0: d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=(R.choice((206, 190, 214)), 58, 34, 255))
    salva(cutout(128, 128, pomodori, (76, 104, 46)), "cmp_pomodori", True)

    # erba alta: verde coi papaveri e le margherite, e secca
    def erba(secca):
        def f(d, w, h):
            for i in range(210):
                x = R.uniform(.03, .97) * w; L = R.uniform(.35, .95) * h * (1 - .5 * abs(x / w - .5)); dx = R.uniform(-.09, .09) * w
                c = tono(R.choice(((188, 166, 104), (170, 146, 88), (204, 184, 124)) if secca else ((104, 128, 54), (84, 112, 46), (138, 146, 70))), .65 + .4 * i / 210)
                s = R.uniform(3, 6); d.polygon([(x - s, h), (x + s, h), (x + dx * .4 + s * .6, h - L * .6), (x + dx, h - L), (x + dx * .4 - s * .6, h - L * .6)], fill=c + (255,))
                if secca and i % 4 == 0: d.ellipse([x + dx - 6, h - L - 14, x + dx + 6, h - L + 18], fill=tono(c, 1.08) + (255,))
                if not secca and i % 11 == 0:
                    q = R.choice(((206, 40, 28), (206, 40, 28), (222, 60, 36), (232, 196, 52), (238, 234, 220))); r = R.uniform(10, 17)
                    d.ellipse([x + dx - r, h - L - r * .7, x + dx + r, h - L + r * .7], fill=q + (255,))
        return f
    salva(cutout(128, 64, erba(False), (100, 122, 54)), "cmp_erba", True)
    salva(cutout(128, 64, erba(True), (178, 156, 98)), "cmp_erba_secca", True)

    # pala di fico d'India: verde grigio con le areole
    y, x = np.mgrid[0:64, 0:64]
    b = np.ones((64, 64, 3)) * (112, 136, 78) + rng.normal(0, 5, (64, 64, 1)); b *= (1.08 - .25 * (np.hypot(x - 32, y - 32) / 32) ** 2)[..., None]
    for r_ in range(8):
        for c_ in range(8):
            px, py = int(c_ * 8 + 2 + (r_ % 2) * 4) % 64, r_ * 8 + 3; b[py, px] = (206, 200, 150); b[(py + 1) % 64, px] = (74, 92, 48)
    salva(Image.fromarray(np.clip(b, 0, 255).astype("uint8")), "cmp_fico")

    # fieno: metà sinistra il fianco della balla, metà destra la spirale della testa
    b = np.zeros((128, 256, 3)); f = np.array(Image.fromarray((rng.random((128, 128)) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)), float) / 255
    righe = np.array(Image.fromarray((rng.random((128, 16)) * 255).astype("uint8")).resize((128, 128), Image.BILINEAR), float) / 255
    base = np.array((206, 174, 104.))
    b[:, :128] = base * (.72 + .3 * f + .22 * righe)[..., None]
    y, x = np.mgrid[0:128, 0:128] - 63.5; r = np.hypot(x, y); an = np.arctan2(y, x)
    b[:, 128:] = base * (.74 + .12 * np.sin(r * .95 + an) + .3 * f)[..., None]
    for k in range(6): b[:, 10 + k * 21] *= .84                       # spago
    salva(Image.fromarray(np.clip(b, 0, 255).astype("uint8")), "cmp_fieno")

    # telo di serra: plastica lattiginosa con pieghe e polvere rossa in basso; u lungo la serra, v dal piede al colmo
    b = np.ones((128, 128, 3)) * (214, 222, 218); y, x = np.mgrid[0:128, 0:128]
    b *= (.95 + .05 * np.sin(x * .3927) + .03 * rng.random((1, 128)) + .03 * rng.random((128, 128)))[..., None]
    k = np.clip((y - 84) / 44, 0, 1)[..., None] * (.35 + .5 * f[..., None]); b = b * (1 - k) + np.array((176, 120, 84)) * k
    b[:, ::32] *= .78
    salva(Image.fromarray(np.clip(b, 0, 255).astype("uint8")), "cmp_telo")

    # pannello solare: celle blu, griglia chiara, cornice d'alluminio
    b = np.ones((128, 64, 3)) * (30, 44, 82); y, x = np.mgrid[0:128, 0:64]; b += (y / 128 * 22)[..., None]
    b[:, ::10] = (74, 90, 128); b[::10, :] = (74, 90, 128)
    for s in (slice(0, 3), slice(-3, None)): b[s] = (188, 192, 196); b[:, s] = (188, 192, 196)
    salva(Image.fromarray(np.clip(b, 0, 255).astype("uint8")), "cmp_pannello")

    # masso di calcare: chiaro, bucherellato, con le chiazze di lichene grigie e gialle
    def nuvole(n):
        q = rng.random((n, n)); q = np.pad(q, 1, mode="wrap"); g = Image.fromarray((q * 255).astype("uint8")).resize((128 * (n + 2) // n,) * 2, Image.BICUBIC)
        k = 128 // n; return np.asarray(g, float)[k:k + 128, k:k + 128] / 255
    b = np.ones((128, 128, 3)) * (204, 192, 166) * (.8 + .22 * nuvole(4) + .16 * nuvole(16) + .1 * nuvole(64))[..., None]
    k = np.clip((nuvole(8) * .7 + nuvole(32) * .3 - .58) * 9, 0, 1)[..., None] * .6; b = b * (1 - k) + np.array((122, 120, 108)) * k
    k = np.clip((nuvole(8) * .6 + nuvole(32) * .4 - .68) * 12, 0, 1)[..., None] * .55; b = b * (1 - k) + np.array((190, 156, 72)) * k
    b[nuvole(64) > .9] *= .62
    salva(Image.fromarray(np.clip(b, 0, 255).astype("uint8")), "cmp_masso")

    # legno grigio di assi e pali
    b = np.ones((64, 64, 3)) * (134, 112, 88); v = np.array(Image.fromarray((rng.random((8, 64)) * 255).astype("uint8")).resize((64, 64), Image.BILINEAR), float) / 255
    b *= (.72 + .42 * v)[..., None]; b[:, ::16] *= .5
    salva(Image.fromarray(np.clip(b, 0, 255).astype("uint8")), "cmp_legno")


# ---------------------------------------------------------------- modelli

LEGNO = dict(nome="cmp_legno", tex="props/cmp_legno")
TUFO = dict(nome="cmp_tufo", tex="tufo")
PIETRA = dict(nome="cmp_pietra_vecchia", tex="pietra_vecchia")
MASSO = dict(nome="cmp_masso", tex="props/cmp_masso")
BUIO = dict(nome="ombra_aperture", colore=(35, 30, 26))
FERRO = dict(nome="cmp_ferro", colore=(92, 90, 88))


def muretto(nome, seme, crollato):
    """6 m (3 volte la texture da 2 m: si attacca al successivo), mezzo metro sotto terra. Le testate sono uguali per tutti."""
    m = Modello(nome, seme); mat = m.materiale("pietra_a_secco_campo", (178, 168, 148), "muretto"); R = m.rng
    n, L, H = 6, 6., .95
    prof = []
    for i in range(n + 1):
        z = -L / 2 + i * L / n
        h = H if i in (0, n) else H + R.uniform(-.07, .09)
        if crollato and 0 < i < n: h = (H * .85, .55, .22, .4, H * .8)[i - 1] + R.uniform(-.06, .06)
        s = 0 if i in (0, n) else R.uniform(-.05, .05)
        prof.append((z, h, .42 + s * .5, .25 + abs(s) * .5, s))
    for (z0, h0, b0, t0, s0), (z1, h1, b1, t1, s1) in zip(prof, prof[1:]):
        for l in (-1, 1):
            A, B, C, D = V(s0 + l * b0, -.5, z0), V(s0 + l * t0, h0, z0), V(s1 + l * t1, h1, z1), V(s1 + l * b1, -.5, z1)
            m.quad(mat, A, B, C, D, fuori=V(l, .2, 0), uv=[(z0 / 2, -.5), (z0 / 2, h0), (z1 / 2, h1), (z1 / 2, -.5)])
        m.quad(mat, V(s0 - t0, h0, z0), V(s1 - t1, h1, z1), V(s1 + t1, h1, z1), V(s0 + t0, h0, z0), fuori=SU, uv=[(z0 / 2, .8), (z1 / 2, .8), (z1 / 2, 1), (z0 / 2, 1)])
    for z, h, b, t, s in (prof[0], prof[-1]):
        m.quad(mat, V(-b, -.5, z), V(-t, h, z), V(t, h, z), V(b, -.5, z), fuori=V(0, 0, z), uv=[(0, -.5), (0, h), (.25, h), (.4, -.5)])
    if crollato:
        for _ in range(13):
            x, z = R.choice((-1, 1)) * R.uniform(.4, 1.3), R.gauss(0, .9); d = R.uniform(.16, .34)
            m.scatola(mat, V(x, -.05, z), (d, d * .7, d * 1.2), R.uniform(0, 180), storto=.04, scala=.5)
        m.urto(0, .4, -2.4, .7, .8, 1.2); m.urto(0, .4, 2.4, .7, .8, 1.2)
    else: m.urto(0, .3, 0, .7, 1.3, L)
    return m.salva()


def fico_india(k):
    m = Modello(f"fico_india_{k}", 40 + k); R = m.rng
    mat = m.materiale("cmp_fico", (1, 1, 1), "props/cmp_fico"); fr = m.materiale("cmp_fichi", (196, 92, 48)); fg = m.materiale("cmp_fichi_gialli", (214, 162, 62))
    fatte = []

    def pala(p, su, n, w, h, giro):
        """Ellisse gonfia: 8 lati per faccia."""
        n = norm(n - su * np.dot(n, su)); d = np.cross(su, n); c = p + su * h * .5
        bordo = [(math.cos(a), math.sin(a)) for a in (i * math.pi / 4 + math.pi / 8 for i in range(8))]
        for s in (1, -1):
            for i in range(8):
                (x0, y0), (x1, y1) = bordo[i], bordo[(i + 1) % 8]
                P = [c + n * s * .055, c + d * x0 * w * .5 + su * y0 * h * .5, c + d * x1 * w * .5 + su * y1 * h * .5]
                m.tri(mat, P, [norm(n * s + SU * .3), norm(n * s * .6 + (P[1] - c)), norm(n * s * .6 + (P[2] - c))], [(.5, .5), (.5 + x0 * .5, .5 + y0 * .5), (.5 + x1 * .5, .5 + y1 * .5)])
        if giro >= 2 and R.random() < .6:
            for a in (R.uniform(.7, 1.3), R.uniform(1.6, 2.4)):
                q = c + d * math.cos(a) * w * .5 + su * math.sin(a) * h * .5; v = norm(q - c); col = fr if R.random() < .65 else fg
                cr = [d, n, -d, -n]
                for i in range(4):
                    e, f = q + v * .04 + cr[i] * .03, q + v * .04 + cr[(i + 1) % 4] * .03
                    m.tri(col, [q + v * .1, e, f], [norm(v + cr[i])] * 3, [(0, 0)] * 3)
        return c, d
    def cresce(p, su, n, giro):
        w, h = R.uniform(.24, .34) * (1.25 if giro == 0 else 1), R.uniform(.34, .48) * (1.2 if giro == 0 else 1)
        c, d = pala(p, su, n, w, h, giro)
        if giro >= (3 if k != 3 else 2): return
        for _ in range(R.choice((1, 2, 2, 3)) if giro else 3):
            a = R.uniform(-.95, .95); q = c + d * math.sin(a) * w * .47 + su * math.cos(a) * h * .47
            v = norm(su * math.cos(a) + d * math.sin(a) + n * R.uniform(-.45, .45) + SU * .25)
            cresce(q, v, norm(n + d * R.uniform(-.9, .9)), giro + 1)
    ceppi = {1: 3, 2: 4, 3: 5}[k]
    for i in range(ceppi):
        a = i * 6.283 / ceppi + R.uniform(-.4, .4); r = (.45, .8, 1.0)[k - 1] * R.uniform(.4, 1)
        cresce(V(math.cos(a) * r, -.12, math.sin(a) * r), norm(V(math.cos(a) * .25, 1, math.sin(a) * .25)), V(math.cos(a * 2.3), 0, math.sin(a * 2.3)), 0)
    m.urto(0, .7, 0, 1.3, 1.6, 1.3)
    return m.salva()


def agave():
    m = Modello("agave_1", 3); a1 = m.materiale("cmp_agave", (116, 140, 118)); a2 = m.materiale("cmp_agave_bordo", (168, 172, 112)); R = m.rng
    for i in range(16):
        a = i * 2.4; al = math.radians(18 + i * 4.2); L = R.uniform(1., 1.35) * (1 - .015 * i); o = V(math.cos(a), 0, math.sin(a)); l = np.cross(SU, o); p = o * .1
        pr = []
        for t in (0, .35, .7, 1):
            e = al - .55 * t * t; pr.append((p + (o * math.cos(e) + SU * math.sin(e)) * L * t, .09 * (1 - t) ** .6 + (.03 if t == .35 else 0)))
        for (q0, w0), (q1, w1) in zip(pr, pr[1:]):
            for s in (-1, 1):
                m.quad(a1, q0 - SU * .04, q1 - SU * .03 * (w1 > 0), q1 + l * s * w1, q0 + l * s * w0, fuori=SU, normale=norm(SU + o * .3 - l * s * .3), doppio=True)
    return m.salva()


def carta(m, mat, c, w, h, yaw, n=SU, base=0., rep=1):
    d = V(math.cos(yaw), 0, math.sin(yaw)) * w / 2
    m.quad(mat, c - d + SU * base, c - d + SU * (base + h), c + d + SU * (base + h), c + d + SU * base, uv=[(0, 0), (0, 1), (rep, 1), (rep, 0)], normale=n, doppio=True)


def vigne():
    # alberello pugliese: 5 ceppi bassi ogni 1,6 m
    m = Modello("vigna_alberello", 9); f = m.materiale("cmp_vite_foglie", tex="props/cmp_vite", cutout=True); t = m.materiale("cmp_ceppo", (84, 66, 50)); R = m.rng
    for i in range(5):
        z = -3.2 + i * 1.6; p = V(R.uniform(-.1, .1), 0, z)
        m.tubo(t, p - SU * .1, p + V(R.uniform(-.08, .08), .45, 0), .06, .045, 4, tappo=False)
        a = R.uniform(0, 3.14)
        for k in range(3): carta(m, f, p, R.uniform(1.15, 1.35), R.uniform(.85, 1.05), a + k * 1.047, norm(SU + V(math.cos(a), 0, math.sin(a)) * .2), .14)
    tot = m.salva()
    # spalliera: pali ogni 4 m, fili, chioma continua
    m = Modello("vigna_filare", 10); f = m.materiale("cmp_vite_foglie", tex="props/cmp_vite", cutout=True); t = m.materiale("cmp_ceppo", (84, 66, 50)); l = m.materiale(**LEGNO)
    for z in (-4, 0): m.scatola(l, V(0, -.3, z), (.09, 2.2, .09))
    for y in (.75, 1.35, 1.8): m.scatola(t, V(0, y, 0), (.015, .015, 8), sotto=True)
    for z in (-3, -2, -1, 1, 2, 3): m.tubo(t, V(0, -.1, z), V(0, .8, z + .06), .035, .03, 4, tappo=False)
    for x0, x1 in ((-.26, .16), (.26, -.16)):
        m.quad(f, V(x0, .55, -4), V(x1, 1.9, -4), V(x1, 1.9, 4), V(x0, .55, 4), uv=[(0, 0), (0, 1), (6, 1), (6, 0)], normale=norm(V(x0, .5, 0)), doppio=True)
    m.urto(0, .8, -4, .12, 2, .12)
    return tot + m.salva()


def orti():
    m = Modello("orto_carciofi", 12); f = m.materiale("cmp_orto_foglie", tex="props/cmp_orto", cutout=True); R = m.rng
    for i in range(6):
        p = V(R.uniform(-.08, .08), -.04, -3.3 + i * 1.33); a = R.uniform(0, 3)
        for k in range(3): carta(m, f, p, 1.25, R.uniform(.75, .95), a + k * 1.047, norm(SU + V(math.cos(a), 0, math.sin(a)) * .2))
    tot = m.salva()
    m = Modello("orto_pomodori", 13); f = m.materiale("cmp_pomodori_foglie", tex="props/cmp_pomodori", cutout=True); c = m.materiale("cmp_canna", (190, 168, 112))
    for i in range(8):
        z = -3.5 + i
        for s in (-1, 1): m.tubo(c, V(s * .32, -.1, z), V(-s * .06, 1.75, z), .014, .012, 3, tappo=False)
        carta(m, f, V(0, 0, z), .95, 1.45, .5, norm(V(.3, 1, 0))); carta(m, f, V(0, 0, z), .95, 1.45, 2.2, norm(V(-.3, 1, 0)))
    m.tubo(c, V(0, 1.66, -4), V(0, 1.66, 4), .014, .014, 3, tappo=False)
    tot += m.salva()
    m = Modello("spaventapasseri", 14); l = m.materiale(**LEGNO); s = m.materiale("cmp_camicia", (150, 62, 52)); p = m.materiale("cmp_calzoni", (70, 82, 104)); g = m.materiale("cmp_paglia", (206, 176, 108)); v = m.materiale("cmp_sacco", (196, 176, 138))
    m.scatola(l, V(0, -.3, 0), (.07, 2.1, .07)); m.scatola(l, V(0, 1.36, 0), (1.5, .05, .05), sotto=True)
    m.tubo(s, V(0, .95, 0), V(0, 1.45, 0), .24, .19, 8); m.tubo(s, V(0, 1.38, 0), V(.62, 1.33, 0), .09, .11, 6); m.tubo(s, V(0, 1.38, 0), V(-.62, 1.33, 0), .09, .11, 6)
    m.tubo(p, V(.1, .3, 0), V(.08, .97, 0), .11, .12, 6); m.tubo(p, V(-.1, .3, 0), V(-.08, .97, 0), .11, .12, 6)
    for x in (-.7, .7): m.tubo(g, V(x * .88, 1.33, 0), V(x * 1.1, 1.31, 0), .05, .1, 5)
    m.tubo(v, V(0, 1.5, 0), V(0, 1.78, 0), .1, .13, 8); m.tubo(g, V(0, 1.74, 0), V(0, 1.77, 0), .32, .3, 10); m.tubo(g, V(0, 1.76, 0), V(0, 1.95, 0), .16, .1, 8)
    return tot + m.salva()


def erbe():
    tot = 0
    for nome, tex, h in (("erba_fiorita", "cmp_erba", .75), ("erba_secca", "cmp_erba_secca", .85)):
        m = Modello(nome, 21); f = m.materiale(tex + "_foglie", tex="props/" + tex, cutout=True); R = m.rng
        for i in range(3): carta(m, f, V(R.uniform(-.3, .3), -.06, R.uniform(-.3, .3)), 1.7, h, i * 1.047 + .2)
        tot += m.salva()
    return tot


def balla(m, mat, c, asse, r=.68, l=1.25):
    a = np.asarray(asse, float); lati = 12; u = norm(np.cross(a, SU)); w = np.cross(a, u)
    D = [u * math.cos(i * 2 * math.pi / lati) + w * math.sin(i * 2 * math.pi / lati) for i in range(lati + 1)]
    for i in range(lati):
        p = [c - a * l / 2 + D[i] * r, c + a * l / 2 + D[i] * r, c + a * l / 2 + D[i + 1] * r, c - a * l / 2 + D[i + 1] * r]; v0, v1 = i / 3, (i + 1) / 3
        m.tri(mat, p[:3], [D[i], D[i], D[i + 1]], [(.01, v0), (.49, v0), (.49, v1)]); m.tri(mat, [p[0], p[2], p[3]], [D[i], D[i + 1], D[i + 1]], [(.01, v0), (.49, v1), (.01, v1)])
        for s in (-1, 1):
            o = c + a * s * l / 2; q = lambda k: (.75 + .235 * math.cos(k * 2 * math.pi / lati), .5 + .47 * math.sin(k * 2 * math.pi / lati))
            m.tri(mat, [o, o + D[i] * r, o + D[i + 1] * r], [a * s] * 3, [(.75, .5), q(i), q(i + 1)])


def balle():
    m = Modello("balla_fieno", 1); f = m.materiale("cmp_fieno", tex="props/cmp_fieno"); balla(m, f, V(0, .64, 0), V(1, 0, 0)); m.urto(0, .66, 0, 1.25, 1.25, 1.2); t = m.salva()
    m = Modello("balle_pila", 1); f = m.materiale("cmp_fieno", tex="props/cmp_fieno")
    for x in (-1.3, 0, 1.3):
        for y, n in ((.66, 4), (1.82, 3), (2.98, 2)):
            for i in range(n): balla(m, f, V(x + .02 * y, y, (i - (n - 1) / 2) * 1.37), V(1, 0, 0))
    m.urto(0, .66, 0, 3.9, 1.3, 5.4); m.urto(0, 1.9, 0, 3.9, 1.4, 4); m.urto(0, 3, 0, 3.9, 1.2, 2.5)
    return t + m.salva()


def serra():
    m = Modello("serra", 1); t = m.materiale("cmp_telo", tex="props/cmp_telo"); f = m.materiale(**FERRO); L, W, H = 30., 4., 3.1
    A = [(math.cos(a) * W, max(0, math.sin(a)) ** .8 * H) for a in (math.pi * i / 12 for i in range(13))]
    for i in range(12):
        (x0, y0), (x1, y1) = A[i], A[i + 1]; v0, v1 = 1 - abs(i / 6 - 1), 1 - abs((i + 1) / 6 - 1); n0, n1 = norm(V(x0 / W / W, y0 / H / H + .02, 0)), norm(V(x1 / W / W, y1 / H / H + .02, 0))
        a, b, c, d = V(x0, y0 - (.6 if y0 == 0 else 0), -L / 2), V(x0, y0 - (.6 if y0 == 0 else 0), L / 2), V(x1, y1, L / 2), V(x1, y1 - 0, -L / 2)
        if i == 11: c, d = c - SU * .6, d - SU * .6
        m.tri(t, [a, b, c], [n0, n0, n1], [(0, v0), (5, v0), (5, v1)]); m.tri(t, [a, c, d], [n0, n1, n1], [(0, v0), (5, v1), (0, v1)])
        for z in (-L / 2, L / 2): m.tri(t, [V(0, -.6, z), V(x0, y0, z), V(x1, y1, z)], [V(0, 0, z / L * 2)] * 3, [(.5, 0), (.5 + x0 / 8, y0 / H), (.5 + x1 / 8, y1 / H)])
        for z in range(-15, 16, 6): m.scatola(f, V((x0 + x1) / 2, (y0 + y1) / 2 - .01, z), (math.hypot(x1 - x0, y1 - y0) + .02, .05, .06), roll=math.degrees(math.atan2(y1 - y0, x1 - x0)) + 180)
    for z in (-L / 2 - .03, L / 2 + .03):
        m.scatola(m.materiale(**BUIO), V(0, -.2, z), (1.9, 2.3, .06)); m.scatola(m.materiale(**LEGNO), V(1.05, -.2, z), (.12, 2.45, .1)); m.scatola("cmp_legno", V(-1.05, -.2, z), (.12, 2.45, .1)); m.scatola("cmp_legno", V(0, 2.15, z), (2.3, .12, .1))
    m.urto(0, .8, 0, 7.6, 2.6, L); m.urto(0, 2.5, 0, 4.6, 1, L)
    return m.salva()


def pannelli():
    m = Modello("pannelli_solari", 1); p = m.materiale("cmp_pannello", tex="props/cmp_pannello"); f = m.materiale("cmp_alluminio", (150, 154, 158)); L = 10.
    a, b, c, d = V(-L / 2, .7, -1.5), V(-L / 2, 2.1, 1.5), V(L / 2, 2.1, 1.5), V(L / 2, .7, -1.5); n = norm(V(0, 3, -1.4))
    m.quad(p, a, b, c, d, fuori=n, uv=[(0, 0), (0, 2), (10, 2), (10, 0)]); m.quad(f, a - n * .05, b - n * .05, c - n * .05, d - n * .05, fuori=-n)
    for x in (-4, 0, 4): m.scatola(f, V(x, -.5, -1.), (.09, 1.42, .09)); m.scatola(f, V(x, -.5, 1.), (.09, 2.32, .09))
    m.urto(0, 1., 0, L, 1.6, 2.4)
    return m.salva()


def apertura(m, x, y, w, h, z, yaw=0, porta=True, tinta=(74, 104, 92)):
    """Porta o finestra su una parete: vano scuro, cornice di pietra, ante. yaw: 0 = parete che guarda -z."""
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); T = lambda a, b, d: V(a * c + d * s, b, -a * s + d * c)
    pi = m.materiale("cmp_cornice", (214, 190, 146), "pietra_leccese"); an = m.materiale("cmp_ante_%d" % tinta[0], tinta)
    m.scatola(m.materiale(**BUIO), T(x, y, z), (w, h, .06), yaw)
    for q in (-1, 1): m.scatola(pi, T(x + q * (w / 2 + .08), y, z - .02), (.17, h, .14), yaw)
    m.scatola(pi, T(x, y + h, z - .02), (w + .5, .2, .16), yaw)
    if not porta: m.scatola(pi, T(x, y - .1, z - .05), (w + .4, .1, .24), yaw)
    for q in (-1, 1): m.scatola(an, T(x + q * w / 4, y + .03, z - .04), (w / 2 - .03, h - .06, .05), yaw)


def casolari():
    # 1. lamia: cubo a calce col tetto piano, la scala di fuori, il forno e il comignolo
    m = Modello("casolare_1", 1); c = m.materiale("cmp_calce", tex="intonaco_calce"); t = m.materiale(**TUFO); s = m.materiale("cmp_tetto_chianche", tex="lastrico")
    m.scatola(c, V(0, -1.5, 0), (8, 5.3, 6)); m.scatola(s, V(0, 3.8, 0), (7.7, .06, 5.7))
    for x, z, a, b in ((0, -2.9, 8.2, .28), (0, 2.9, 8.2, .28), (-3.95, 0, .28, 6), (3.95, 0, .28, 6)): m.scatola(t, V(x, 3.72, z), (a, .42, b), sotto=True)
    for i in range(12): m.scatola(t, V(4.5, -1.5, -2.8 + i * .42), (1., 1.5 + .31 * (i + 1), .44))
    m.scatola(t, V(4.5, -1.5, 2.5), (1., 5.22, 1.)); m.scatola(c, V(-2.6, 3.8, 1.6), (.8, 1.3, .8)); m.scatola(t, V(-2.6, 5.1, 1.6), (1, .14, 1))
    m.tubo(c, V(-5.1, -1, 1), V(-5.1, 1.3, 1), 1.25, 1.2, 10); m.tubo(c, V(-5.1, 1.3, 1), V(-5.1, 2., 1), 1.2, .35, 10); m.scatola(m.materiale(**BUIO), V(-5.1, .8, -.28), (.6, .5, .1))
    apertura(m, -.6, 0, 1.15, 2.25, -3.02); apertura(m, 2.2, 1.1, .8, 1., -3.02, porta=False); apertura(m, -2.8, 1.1, .8, 1., -3.02, porta=False); apertura(m, 0, 1.2, .7, .9, -4.02, 90, False)
    for x in (-1.8, 2): apertura(m, x, 1.3, .7, .8, -3.02, 180, False)
    m.scatola(t, V(-2.7, 0, -3.4), (1.7, .46, .5))
    m.urto(0, 1.2, 0, 8, 5.4, 6); m.urto(-5.1, .5, 1, 2.2, 2.6, 2.2); m.urto(4.5, .4, 2.3, 1, 5.4, 1.4)
    m.urto(4.5, -.3, -1.9, 1, 2.4, 1.8); m.urto(4.5, .4, .3, 1, 3.6, 2.6)
    tot = m.salva()
    # 2. rudere: muri a secco sbrecciati, senza tetto, col fico dentro (lo mette il gioco) e le pietre cadute
    m = Modello("casolare_2", 7); p = m.materiale("pietra_a_secco_rudere", (178, 168, 148), "muretto"); R = m.rng
    def muro(a, b, alt, buco=None):
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.cross(SU, d); k = len(alt) - 1
        for i in range(k):
            q0, q1, h0, h1 = a + d * L * i / k, a + d * L * (i + 1) / k, alt[i], alt[i + 1]
            y0 = 2.0 if buco == i else -1.5
            if h0 < y0 or h1 < y0: continue
            for s in (-1, 1):
                o = n * s * .28; u0, u1 = L * i / k / 2, L * (i + 1) / k / 2
                m.quad(p, q0 + o + SU * y0, q0 + o + SU * h0, q1 + o + SU * h1, q1 + o + SU * y0, fuori=n * s, uv=[(u0, y0), (u0, h0), (u1, h1), (u1, y0)])
            m.quad(p, q0 - n * .28 + SU * h0, q1 - n * .28 + SU * h1, q1 + n * .28 + SU * h1, q0 + n * .28 + SU * h0, fuori=SU, uv=[(0, .8), (.6, .8), (.6, 1), (0, 1)])
            for q, h, v in ((q0, h0, -1), (q1, h1, 1)): m.quad(p, q - n * .28 + SU * y0, q - n * .28 + SU * h, q + n * .28 + SU * h, q + n * .28 + SU * y0, fuori=d * v, uv=[(0, y0), (0, h), (.28, h), (.28, y0)])
            if buco == i: m.quad(p, q0 - n * .28 + SU * y0, q1 - n * .28 + SU * y0, q1 + n * .28 + SU * y0, q0 + n * .28 + SU * y0, fuori=-SU)
            c = (q0 + q1) / 2; h = max(h0, h1)
            if buco != i: m.urto(c[0], (h - .5) / 2, c[2], abs(q1 - q0)[0] + .56 if abs(d[0]) > .5 else .56, h + .5, abs(q1 - q0)[2] + .56 if abs(d[2]) > .5 else .56)
    muro((-4, 0, -3), (4, 0, -3), (3.4, 3.7, 3.6, 3.5, 2.9, 2.2, 1.6), 2); muro((4, 0, -2.7), (4, 0, 3), (1.6, 1.0, .5, .9, 2.1)); muro((4, 0, 3), (-4, 0, 3), (2.1, 2.6, 3.4, 3.8, 3.9, 3.7, 3.6)); muro((-4, 0, 2.7), (-4, 0, -2.7), (3.6, 3.9, 3.5, 3.4))
    l = m.materiale(**LEGNO); m.tubo(l, V(-3.6, 3.1, -2.6), V(-1.6, .2, 1.8), .1, .09, 6); m.tubo(l, V(-3.7, 3.2, 1.2), V(.6, 2.9, 2.9), .1, .09, 6)
    for _ in range(34):
        a, r = R.uniform(-1.2, 1.4), R.uniform(0, 2.4); d = R.uniform(.2, .5); m.scatola(p, V(3.6 + math.cos(a) * r * .8, -.08, math.sin(a) * r * 1.4), (d, d * .7, d * 1.2), R.uniform(0, 180), storto=.05, scala=.5)
    tot += m.salva()
    # 3. casa colonica: corpo a due piani e stalla bassa coi coppi, arco e pergolato d'uva
    m = Modello("casolare_3", 3); o = m.materiale("cmp_ocra", tex="intonaco_ocra"); t = m.materiale(**TUFO); k = m.materiale("cmp_coppi", tex="coppi_tetto"); s = m.materiale("cmp_tetto_chianche", tex="lastrico"); l = m.materiale(**LEGNO); v = m.materiale("cmp_vite_foglie", tex="props/cmp_vite", cutout=True)
    m.scatola(o, V(-2, -1.5, 0), (8, 8.3, 7)); m.scatola(s, V(-2, 6.8, 0), (7.7, .06, 6.7))
    for x, z, a, b in ((-2, -3.4, 8.3, .3), (-2, 3.4, 8.3, .3), (-5.95, 0, .3, 7), (1.95, 0, .3, 7)): m.scatola(t, V(x, 6.7, z), (a, .5, b), sotto=True)
    m.scatola(t, V(-2, 3.4, 0), (8.12, .18, 7.12), sotto=True)
    m.scatola(o, V(5, -1.5, .5), (6, 4.2, 5.5))
    A, B, C, D = V(1.99, 4.1, 3.6), V(8.35, 4.1, 3.6), V(8.35, 2.6, -2.7), V(1.99, 2.6, -2.7)
    m.quad(k, A, B, C, D, fuori=SU, scala=.25); m.quad(l, A - SU * .12, B - SU * .12, C - SU * .12, D - SU * .12, fuori=-SU)
    m.quad(k, D, C, C - SU * .12, D - SU * .12, fuori=V(0, 0, -1)); m.quad(k, B, C, C - SU * .12, B - SU * .12, fuori=V(1, 0, 0))
    for x in (8, ): m.tri(o, [V(x, 2.7, -2.25), V(x, 2.7, 3.25), V(x, 3.95, 3.25)], [V(1, 0, 0)] * 3, [(0, 0), (1.4, 0), (1.4, .3)])
    m.quad(o, V(2, 2.6, 3.25), V(8, 2.6, 3.25), V(8, 4.02, 3.25), V(2, 4.02, 3.25), fuori=V(0, 0, 1))
    apertura(m, -2, 0, 1.4, 2.5, -3.52, tinta=(92, 70, 52)); apertura(m, 5, 0, 1.9, 2.1, -2.27, tinta=(92, 70, 52))
    for x in (-4.3, .3): apertura(m, x, 1.1, .9, 1.2, -3.52, porta=False)
    for x in (-4.3, -2, .3): apertura(m, x, 4.3, .9, 1.4, -3.52, porta=False)
    for x in (-1.5, 1.5): apertura(m, x, 4.3, .9, 1.4, -6.02, 90, False)
    for x in (-.4, 2, 4.4): apertura(m, x, 4.3, .9, 1.4, -3.52, 180, False)
    for x, w in ((.2, 1.1), (3.6, .9)): apertura(m, x, 0 if w > 1 else 1.1, w, 2.2 if w > 1 else 1.2, -3.52, 180, w > 1)
    for x in (-3.6, -6.4): apertura(m, x, 1.5, .8, .8, -3.27, 180, False)
    for x in (-5.6, -2, 1.6): m.scatola(t, V(x, -1, -6.6), (.36, 3.6, .36))
    for z in (-6.6, -5.1, -3.8): m.tubo(l, V(-6, 2.65, z), V(2, 2.65, z), .06, .06, 5)
    for x in (-5.6, -3.8, -2, -.2, 1.6): m.tubo(l, V(x, 2.72, -6.8), V(x, 2.72, -3.5), .05, .05, 5)
    for y in (2.78, 2.92): m.quad(v, V(-6, y, -6.8), V(2, y, -6.8), V(2, y, -3.6), V(-6, y, -3.6), uv=[(0, 0), (5, 0), (5, 2), (0, 2)], normale=SU, doppio=True)
    for x in (-5.4, 1.4): m.tubo(l, V(x, 0, -6.9), V(x, 2.7, -6.8), .05, .04, 5, tappo=False)
    m.urto(-2, 2.6, 0, 8, 8.6, 7); m.urto(5, .8, .5, 6, 5.2, 5.5)
    for x in (-5.6, -2, 1.6): m.urto(x, 1, -6.6, .36, 3.2, .36)
    return tot + m.salva()


def pietre_e_acqua():
    m = Modello("pozzo", 1); p = m.materiale(**PIETRA); b = m.materiale(**BUIO); l = m.materiale(**LEGNO); f = m.materiale(**FERRO); lati = 14
    m.tubo(p, V(0, -.6, 0), V(0, .12, 0), 1.5, 1.45, lati, uv_h=.25); m.tubo(p, V(0, .1, 0), V(0, .9, 0), .82, .78, lati, tappo=False, uv_h=.5)
    for i in range(lati):
        a, c = i * 2 * math.pi / lati, (i + 1) * 2 * math.pi / lati; q = lambda r, y, g: V(math.cos(g) * r, y, math.sin(g) * r)
        m.quad(p, q(.84, .9, a), q(.55, .9, a), q(.55, .9, c), q(.84, .9, c), fuori=SU, scala=.5); m.quad(b, q(.55, .9, a), q(.55, .3, a), q(.55, .3, c), q(.55, .9, c), fuori=-q(1, 0, (a + c) / 2)); m.tri(b, [V(0, .3, 0), q(.55, .3, a), q(.55, .3, c)], [SU] * 3, [(0, 0)] * 3)
    for x in (-.95, .95): m.scatola(p, V(x, 0, 0), (.3, 2.15, .34), scala=.5)
    m.scatola(p, V(0, 2.15, 0), (2.4, .28, .4), sotto=True, scala=.5); m.tubo(f, V(0, 1.98, -.05), V(0, 1.98, .05), .13, .13, 8); m.tubo(l, V(.12, 1., 0), V(.12, 1.98, 0), .012, .012, 3, tappo=False); m.tubo(f, V(.3, .9, .62), V(.3, 1.18, .62), .11, .14, 7)
    m.scatola(p, V(2.4, -.4, 0), (.75, .95, 1.9), scala=.5); m.scatola(m.materiale("cmp_acqua", (72, 104, 104)), V(2.4, .54, 0), (.5, .02, 1.6))
    m.urto(0, .4, 0, 1.6, 1.2, 1.6); m.urto(-.95, 1.2, 0, .3, 2.4, .34); m.urto(.95, 1.2, 0, .3, 2.4, .34); m.urto(2.4, .1, 0, .75, .95, 1.9); tot = m.salva()
    m = Modello("vasca_irrigua", 1); c = m.materiale("cmp_cemento", (176, 170, 158), "intonaco_grigio"); f = m.materiale(**FERRO); a = m.materiale("cmp_acqua", (72, 104, 104))
    for x, z, w, l_ in ((0, -2.4, 6, .3), (0, 2.4, 6, .3), (-2.85, 0, .3, 4.6), (2.85, 0, .3, 4.6)): m.scatola(c, V(x, -.8, z), (w, 2.3, l_))
    m.scatola(a, V(0, 1.1, 0), (5.5, .06, 4.6)); m.scatola(c, V(4.4, -.8, -1.2), (1.8, 2.9, 1.8)); apertura(m, 4.4, 0, .8, 1.7, -2.12)
    m.tubo(f, V(3.6, 1.7, .2), V(2.2, 1.7, .2), .07, .07, 6); m.tubo(f, V(3.6, -.2, .2), V(3.6, 1.73, .2), .07, .07, 6)
    m.urto(0, .4, 0, 6, 2.2, 5.1); m.urto(4.4, .7, -1.2, 1.8, 2.8, 1.8); tot += m.salva()
    m = Modello("menhir", 5); p = m.materiale(**MASSO)
    liv = ((-.6, .3, .21), (.9, .28, .2), (2.2, .25, .17), (3.3, .21, .15), (3.75, .16, .12)); g = []
    for y, w, d in liv: j = V(m.rng.uniform(-.03, .03), 0, m.rng.uniform(-.03, .03)); g.append([V(sx * w, y, sz * d) + j for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(g, g[1:]):
        for i in range(4): k = (i + 1) % 4; m.quad(p, a[i], b[i], b[k], a[k], fuori=(a[i] + a[k]) * V(1, 0, 1), scala=.4)
    m.quad(p, *g[-1], fuori=SU); m.scatola(p, V(0, -.3, 0), (1.5, .42, 1.3), 8, storto=.06, scala=.4); m.urto(0, 1.8, 0, .6, 4, .45); tot += m.salva()
    m = Modello("dolmen", 6); p = m.materiale(**MASSO)
    for x, z, w, h, d, y in ((-1.15, -.7, .35, 1.6, .9, 4), (-1.2, .55, .4, 1.55, .85, -6), (1.15, -.6, .4, 1.65, 1., -5), (1.2, .7, .35, 1.6, .8, 7), (0, 1.25, 1.5, 1.5, .35, 3)): m.scatola(p, V(x, -.4, z), (w, h + .4, d), y, storto=.07, scala=.4)
    m.scatola(p, V(.05, 1.55, .1), (3.5, .42, 3.), 6, 2, 2, sotto=True, storto=.13, scala=.3)
    m.urto(-1.2, .7, 0, .5, 1.8, 2.2); m.urto(1.2, .7, 0, .5, 1.8, 2.2); m.urto(0, .7, 1.25, 1.6, 1.8, .4); m.urto(0, 1.78, .1, 3.4, .42, 2.9); tot += m.salva()
    m = Modello("specchia", 8); p = m.materiale("pietra_a_secco_specchia", (178, 168, 148), "muretto"); R = m.rng; n = 18
    an = [(5.4, -.7), (4.9, .7), (3.9, 1.7), (2.5, 2.6), (1.1, 3.1)]; g = [[V(math.cos(i * 6.2832 / n) * r * (1 + (R.uniform(-.09, .09))), y + R.uniform(-.14, .14), math.sin(i * 6.2832 / n) * r * (1 + R.uniform(-.09, .09))) for i in range(n)] for r, y in an]
    for q, (a, b) in enumerate(zip(g, g[1:])):
        for i in range(n): k = (i + 1) % n; c = (a[i] + a[k]) / 2; m.quad(p, a[i], b[i], b[k], a[k], fuori=c * V(1, 0, 1) + SU, uv=[(i, q), (i, q + 1), (i + 1, q + 1), (i + 1, q)])
    for i in range(n): m.tri(p, [V(0, 3.3, 0), g[-1][i], g[-1][(i + 1) % n]], [SU] * 3, [(0, 0), (.4, .3), (.5, .1)])
    for _ in range(26): a, r = R.uniform(0, 6.28), R.uniform(4.9, 6.6); d = R.uniform(.2, .5); m.scatola(p, V(math.cos(a) * r, -.08, math.sin(a) * r), (d, d * .7, d * 1.2), R.uniform(0, 180), storto=.05, scala=.5)
    m.urto(0, .2, 0, 7.6, 1.8, 7.6); m.urto(0, 1.7, 0, 5, 1.4, 5); return tot + m.salva()


def lavoro():
    m = Modello("catasta_legna", 2); l = m.materiale("cmp_corteccia", tex="props/corteccia_ulivo"); t = m.materiale("cmp_taglio", (196, 160, 112)); R = m.rng
    for y, n in enumerate((7, 6, 5, 4)):
        for i in range(n): r = R.uniform(.13, .17); z = (i - (n - 1) / 2) * .33; m.tubo(l, V(-.7 + R.uniform(-.08, .08), .14 + y * .27, z), V(.7 + R.uniform(-.08, .08), .14 + y * .27, z), r, r * .92, 6, mtappo=t)
    m.urto(0, .5, 0, 1.4, 1.1, 2.3); tot = m.salva()
    m = Modello("cassette_olive", 2); a = m.materiale("cmp_cassetta_rossa", (170, 58, 44)); b = m.materiale("cmp_cassetta_verde", (54, 104, 74)); o = m.materiale("cmp_olive", (74, 72, 44)); R = m.rng
    for x, z, n, c in ((0, 0, 4, a), (.62, .05, 3, b), (.05, .46, 3, a), (.66, .5, 1, b), (-.7, .2, 1, a)):
        g = R.uniform(-9, 9)
        for y in range(n):
            m.scatola(c, V(x, y * .31, z), (.56, .27, .38), g + R.uniform(-3, 3))
        m.scatola(o, V(x, n * .31 - .05, z), (.5, .03, .32), g)
    m.urto(.2, .5, .25, 1.4, 1.1, .9); tot += m.salva()
    m = Modello("traino", 4); l = m.materiale(**LEGNO); f = m.materiale(**FERRO); c = m.materiale("cmp_carro_celeste", (92, 132, 150)); r_ = m.materiale("cmp_carro_rosso", (158, 60, 44))
    m.scatola(l, V(0, .92, 0), (1.35, .08, 2.3), pitch=-9, sotto=True)
    for x in (-.66, .66): m.scatola(c, V(x, .98, 0), (.05, .42, 2.3), pitch=-9, sotto=True); m.tubo(l, V(x * .8, .75, 1.), V(x * .75, .08, 3.4), .05, .04, 6)
    m.scatola(c, V(0, .82, -1.13), (1.35, .42, .05), pitch=-9, sotto=True); m.tubo(f, V(-.95, .78, 0), V(.95, .78, 0), .045, .045, 6)
    for x in (-.86, .86):
        for i in range(16):                                   # cerchione: fuori, dentro e i due fianchi
            q = lambda k, r, l_: V(x + l_, .78 + math.sin(k * math.pi / 8) * r, math.cos(k * math.pi / 8) * r)
            o = q(i + .5, 1, 0) - V(x, .78, 0)
            m.quad(f, q(i, .78, -.04), q(i, .78, .04), q(i + 1, .78, .04), q(i + 1, .78, -.04), fuori=o)
            m.quad(r_, q(i, .67, -.04), q(i, .67, .04), q(i + 1, .67, .04), q(i + 1, .67, -.04), fuori=-o)
            for l_ in (-.04, .04): m.quad(r_, q(i, .78, l_), q(i, .67, l_), q(i + 1, .67, l_), q(i + 1, .78, l_), fuori=V(l_, 0, 0))
        for i in range(5): a = i * math.pi / 5; d = V(0, math.sin(a), math.cos(a)) * .7; m.tubo(l, V(x, .78, 0) - d, V(x, .78, 0) + d, .025, .025, 4, tappo=False)
        m.tubo(l, V(x - .1, .78, 0), V(x + .1, .78, 0), .11, .11, 8)
    m.urto(0, .8, 0, 1.9, 1.3, 2.3); tot += m.salva()
    # palo della luce: legno, mensola con tre isolatori; i fili sono un pezzo da un metro che il gioco allunga (y = freccia)
    m = Modello("palo_luce", 1); l = m.materiale(**LEGNO); i_ = m.materiale("cmp_isolatore", (206, 214, 208)); f = m.materiale(**FERRO)
    m.tubo(l, V(0, -1, 0), V(0, 8.2, 0), .15, .1, 7, uv_h=.5); m.scatola(l, V(0, 7.7, 0), (1.7, .12, .1), sotto=True)
    for x, y in ((-.75, 7.82), (.75, 7.82), (0, 8.2)): m.tubo(i_, V(x, y, 0), V(x, y + .16, 0), .055, .04, 6)
    m.tubo(f, V(-.5, 7.7, .0), V(0, 7.2, 0), .02, .02, 4, tappo=False); m.tubo(f, V(.5, 7.7, .0), V(0, 7.2, 0), .02, .02, 4, tappo=False)
    m.urto(0, 3, 0, .3, 8, .3); tot += m.salva()
    m = Modello("filo_luce", 1); f = m.materiale("cmp_filo", (44, 42, 42)); n = 8
    for x, y in ((-.75, 0), (.75, 0), (0, .4)):
        for i in range(n):
            z0, z1 = i / n, (i + 1) / n; y0, y1 = (-4 * z * (1 - z) for z in (z0, z1))
            for a in (V(.02, 0, 0), V(0, .02, 0)): m.quad(f, V(x, y0, z0) - a, V(x, y1, z1) - a, V(x, y1, z1) + a, V(x, y0, z0) + a, normale=SU, doppio=True)
    return tot + m.salva()


if __name__ == "__main__":
    texture()
    t = muretto("muretto_campo_1", 1, False) + muretto("muretto_campo_2", 2, False) + muretto("muretto_campo_rotto", 3, True)
    for k in (1, 2, 3): t += fico_india(k)
    t += agave() + vigne() + orti() + erbe() + balle() + serra() + pannelli() + casolari() + pietre_e_acqua() + lavoro()
    print("in tutto", t, "triangoli")
