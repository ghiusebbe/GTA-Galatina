"""Il ristorante sull'acqua di Gallipoli (nella realtà Marechiaro, in gioco «Malechiaro»). Senza Blender: numpy e pillow.

    python3 Tools/modelli/gallipoli_malechiaro.py

  Props/gallipoli_malechiaro.json              pontile su pali, sala dove si entra, loggia, terrazza col pergolato, passerella, moletti
  Textures/props/malechiaro_*.png              i suoi disegni (insegna inventata)

Come nel mercato (gallipoli_mercato.py, da cui vengono i pezzi di base) le misure sono in metri dal centro di Gallipoli; qui però il
fabbricato è storto di 5,5 gradi, quindi si disegna in (u, w): u lungo la facciata verso est, w verso nord, e Q() li porta sulla mappa.
Fonti, misure e cosa è stimato: Tools/sorgenti/gallipoli_malechiaro/LEGGIMI.md.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gallipoli_mercato as M  # noqa: E402
from gallipoli_mercato import V, poli, quadro, scatola, tondo, trave, unita, destra, carattere  # noqa: E402

CARTELLA = os.path.join(M.RES, "Textures", "props")
G = math.radians(5.5)
O = V(-57.5, 90.0)
DU, DW = V(math.cos(G), math.sin(G)), V(-math.sin(G), math.cos(G))
Q = lambda u, w: O + DU * u + DW * w

ACQUA = -.6
D = .35                    # il pontile, 95 cm sull'acqua
SOTTO, SOPRA = 3.35, 3.95  # fascia gialla
TERRAZZA = 3.77
BASSA = 3.25               # la striscia di tetto più bassa, a nord
ALA = 4.12                 # il terrazzino tondo a ovest

M.MATERIALI.update({
    "mch_giallo": ("stazione_intonaco", (0.93, 0.73, 0.33), 3.0), "mch_ocra": ("stazione_intonaco", (0.95, 0.78, 0.52), 3.0),
    "mch_bianco": ("stazione_intonaco", (0.97, 0.96, 0.93), 3.0), "mch_conci": ("malechiaro_conci", (1, 1, 1), 2.4),
    "mch_tavolato": ("cmp_legno", (1.0, 0.96, 0.92), 0.62), "mch_terrazza": ("mercato_tetto", (0.98, 0.93, 0.86), 3.2),
    "mch_pavimento": ("loggia_cementine", (1, 1, 1), 1.6), "mch_atlante": ("malechiaro_atlante", (1, 1, 1), 1.0),
    "mch_foglie": ("malechiaro_ritagli", (1, 1, 1), 1.0), "mch_scritta": ("malechiaro_ritagli", (1, 1, 1), 1.0),
    "mch_rosso": (None, (0.36, 0.14, 0.13), 1.0), "mch_ferro": (None, (0.42, 0.43, 0.45), 1.0), "mch_palo": (None, (0.27, 0.19, 0.13), 1.0),
    "mch_telo": ("stazione_intonaco", (1.0, 0.99, 0.96), 3.0), "mch_plastica": (None, (0.95, 0.95, 0.94), 1.0), "mch_scuro": (None, (0.13, 0.11, 0.10), 1.0),
    "mch_coccio": (None, (0.64, 0.33, 0.22), 1.0), "mch_scoglio": ("/scoglio", (0.92, 0.86, 0.80), 3.2), "lanterna_mch": (None, (1, 0.97, 0.88), 1.0),
})
M.RITAGLIATI |= {"mch_foglie", "deco_mch_scritta"}


# ------------------------------------------------------------------ disegni

def conci():
    """Rivestimento a corsi da 30 cm, caldo, con le fughe orizzontali ben segnate."""
    S, r = 256, random.Random(11)
    im = Image.new("RGB", (S, S), (156, 132, 100))
    d = ImageDraw.Draw(im)
    for f in range(8):
        y, x = f * 32, r.randint(0, 60)
        tagli = []
        while x < S - 20:
            tagli.append(x)
            x += r.choice((70, 92, 110, 128))
        for i, x0 in enumerate(tagli):
            x1 = tagli[i + 1] if i + 1 < len(tagli) else tagli[0] + S
            k = r.uniform(.95, 1.04)
            c = tuple(int(v * k) for v in r.choice(((226, 200, 162), (222, 194, 154), (230, 206, 170))))
            for s in (0, -S):
                d.rectangle((x0 + s + 1, y + 1, x1 + s - 1, y + 29), fill=c)
                d.line((x0 + s + 1, y + 1, x1 + s - 1, y + 1), fill=tuple(min(255, int(v * 1.05)) for v in c))
    a = np.asarray(im, float) * (.93 + .14 * M.nuvole(S, 6, 5))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(CARTELLA, "malechiaro_conci.png"), optimize=True)


def atlante():
    S, r = 512, random.Random(23)
    im = Image.new("RGB", (S, S), (222, 216, 204))
    d = ImageDraw.Draw(im)

    def posto(nome, x, y, w, h):
        M.POSTI["mch_" + nome] = (x, y, w, h)
        return x, y, w, h

    def vetro(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            d.line((x0, y, x1, y), fill=(int(40 + 34 * (1 - t)), int(52 + 44 * (1 - t)), int(60 + 52 * (1 - t))))
        l = x1 - x0
        d.polygon([(x0 + l * .2, y0), (x0 + l * .45, y0), (x0 + l * .1, y1), (x0, y1), (x0, y0 + (y1 - y0) * .5)], fill=(98, 118, 128))

    x, y, w, h = posto("finestra", 2, 2, 180, 118)                          # infisso di legno scuro, due ante
    d.rectangle((x, y, x + w, y + h), fill=(58, 38, 26))
    for k in (0, 1):
        vetro(x + 9 + k * 86, y + 9, x + 9 + k * 86 + 75, y + h - 9)
    d.rectangle((x, y, x + w, y + 3), fill=(92, 62, 42))
    x, y, w, h = posto("porta", 2, 126, 112, 236)
    d.rectangle((x, y, x + w, y + h), fill=(58, 38, 26))
    for k in (0, 1):
        vetro(x + 8 + k * 52, y + 8, x + 8 + k * 52 + 43, y + 160)
        d.rectangle((x + 8 + k * 52, y + 168, x + 51 + k * 52, y + h - 8), fill=(74, 50, 34), outline=(44, 28, 19), width=3)
    d.rectangle((x + 53, y + 118, x + 58, y + 140), fill=(196, 186, 150))
    x, y, w, h = posto("bottiglie", 190, 2, 190, 216)                       # scaffale del bar
    d.rectangle((x, y, x + w, y + h), fill=(66, 44, 30))
    for f in range(4):
        yb = y + 50 + f * 54
        d.rectangle((x + 4, yb - 46, x + w - 4, yb), fill=(40, 28, 21))
        xx = x + 8
        while xx < x + w - 18:
            l, a = r.randint(9, 14), r.randint(28, 42)
            c = r.choice(((52, 92, 52), (30, 58, 40), (206, 190, 120), (120, 40, 34), (196, 206, 206), (70, 44, 24), (60, 100, 140)))
            d.rectangle((xx, yb - a * .66, xx + l, yb), fill=c)
            d.rectangle((xx + l * .32, yb - a, xx + l * .68, yb - a * .6), fill=c)
            d.rectangle((xx, yb - a * .45, xx + l, yb - a * .18), fill=r.choice(((232, 226, 206), (214, 190, 120), (190, 60, 50))))
            xx += l + r.randint(2, 6)
        d.rectangle((x + 2, yb, x + w - 2, yb + 5), fill=(112, 78, 52))
    x, y, w, h = posto("menu", 120, 126, 62, 96)
    d.rectangle((x, y, x + w, y + h), fill=(96, 64, 40))
    d.rectangle((x + 5, y + 5, x + w - 5, y + h - 5), fill=(34, 40, 38))
    d.text((x + w / 2, y + 16), "MENÙ", font=carattere(17), fill=(244, 226, 130), anchor="mm")
    for k, t in enumerate(("Ricci", "Gambero", "Linguine", "Frittura", "Orata")):
        d.text((x + 9, y + 34 + k * 12), t, font=carattere(10, False), fill=(226, 230, 222), anchor="lm")
    x, y, w, h = posto("targa", 190, 226, 316, 86)                          # il cartello all'imbocco della passerella
    d.rectangle((x, y, x + w, y + h), fill=(246, 244, 238))
    d.rectangle((x + 5, y + 5, x + w - 5, y + h - 5), outline=(36, 98, 186), width=3)
    d.text((x + w / 2, y + 22), "RISTORANTE", font=carattere(19), fill=(92, 160, 214), anchor="mm")
    d.text((x + w / 2, y + 48), "MALECHIARO", font=carattere(34), fill=(24, 80, 176), anchor="mm")
    d.text((x + w / 2, y + 72), "cucina di mare", font=carattere(13, False), fill=(60, 80, 110), anchor="mm")
    x, y, w, h = posto("quadro1", 388, 2, 118, 84)                          # quadretti alle pareti
    d.rectangle((x, y, x + w, y + h), fill=(120, 84, 50))
    d.rectangle((x + 6, y + 6, x + w - 6, y + 44), fill=(170, 206, 226))
    d.rectangle((x + 6, y + 44, x + w - 6, y + h - 6), fill=(44, 116, 158))
    d.polygon([(x + 26, y + 48), (x + 92, y + 48), (x + 80, y + 62), (x + 38, y + 62)], fill=(214, 60, 44))
    d.polygon([(x + 58, y + 14), (x + 58, y + 46), (x + 84, y + 46)], fill=(248, 246, 236))
    x, y, w, h = posto("quadro2", 388, 92, 118, 84)
    d.rectangle((x, y, x + w, y + h), fill=(70, 52, 38))
    d.rectangle((x + 6, y + 6, x + w - 6, y + h - 6), fill=(236, 228, 208))
    M.pesciolino(d, x + 60, y + 32, 74, 0, (96, 140, 176), r)
    M.pesciolino(d, x + 58, y + 58, 60, 0, (206, 104, 80), r)
    x, y, w, h = posto("tovaglia", 190, 318, 80, 80)                        # il piano apparecchiato: piatti, bicchieri, tovagliolo
    d.rectangle((x, y, x + w, y + h), fill=(247, 246, 242))
    for px, py in ((40, 14), (40, 66), (14, 40), (66, 40)):
        d.ellipse((x + px - 10, y + py - 10, x + px + 10, y + py + 10), fill=(255, 255, 255), outline=(196, 200, 206), width=2)
        d.ellipse((x + px - 5, y + py - 5, x + px + 5, y + py + 5), outline=(214, 216, 220))
    for px, py in ((26, 24), (56, 56), (26, 56), (56, 24)):
        d.ellipse((x + px - 3, y + py - 3, x + px + 3, y + py + 3), fill=(206, 222, 230), outline=(160, 180, 192))
    d.rectangle((x + 36, y + 36, x + 45, y + 45), fill=(178, 40, 46))
    im.save(os.path.join(CARTELLA, "malechiaro_atlante.png"), optimize=True)


def ritagli():
    """Lettere dell'insegna e piante, col fondo trasparente (il colore sotto resta quello del bordo: niente aloni)."""
    S, r = 512, random.Random(31)
    col = Image.new("RGB", (S, S), (70, 140, 205))
    alfa = Image.new("L", (S, S), 0)
    c, a = ImageDraw.Draw(col), ImageDraw.Draw(alfa)

    def scritta(nome, y, pezzi):
        M.POSTI["mch_" + nome] = (0, y, S, 72)
        t = "".join(p[0] for p in pezzi)
        f = carattere(86)
        largo = int(ImageDraw.Draw(alfa).textlength(t, font=f)) + 8
        m, k = Image.new("L", (largo, 72), 0), Image.new("RGB", (largo, 72), pezzi[0][1])
        x, dm, dk = 4, ImageDraw.Draw(m), ImageDraw.Draw(k)
        for s, colore in pezzi:
            l = dm.textlength(s, font=f)
            dk.rectangle((x - 2, 0, x + l + 2, 72), fill=colore)
            dm.text((x, 36), s, font=f, fill=255, anchor="lm")
            x += l
        k = Image.fromarray(np.clip(np.asarray(k, float) + np.linspace(26, -14, 72)[:, None, None], 0, 255).astype(np.uint8))   # più chiare in alto
        col.paste(k.resize((S, 72), Image.LANCZOS), (0, y))
        alfa.paste(m.resize((S, 72), Image.LANCZOS), (0, y))

    scritta("ristorante", 0, [("RISTORANTE", (96, 168, 220))])
    scritta("malechiaro", 76, [("MALE", (26, 88, 190)), ("CHIARO", (84, 158, 216))])

    def cespo(nome, x, y, w, h, toni, fiori, rado):
        M.POSTI["mch_" + nome] = (x, y, w, h)
        c.rectangle((x - 1, y - 1, x + w, y + h), fill=toni[0])
        for _ in range(9):                                                  # rametti che salgono dal vaso
            xx, yy = x + w / 2 + r.uniform(-.2, .2) * w, y + h
            g, l = r.uniform(-.55, .55), r.uniform(.5, .9) * h
            for k in range(14):
                t = k / 13
                px, py = xx + math.sin(g) * l * t + r.uniform(-2, 2), yy - math.cos(g) * l * t
                c.ellipse((px - 1.5, py - 2, px + 1.5, py + 2), fill=(74, 62, 40))
                a.ellipse((px - 1.5, py - 2, px + 1.5, py + 2), fill=255)
                for _ in range(rado if t > .25 else 2):
                    qx, qy, ang = px + r.gauss(0, w * .07), py + r.gauss(0, h * .05), r.uniform(0, math.pi)
                    if not (x + 5 < qx < x + w - 5 and y + 5 < qy < y + h - 1):
                        continue
                    ll = r.uniform(5, 9)
                    v = [(qx + math.cos(ang) * ll, qy + math.sin(ang) * ll), (qx - math.sin(ang) * 2.4, qy + math.cos(ang) * 2.4),
                         (qx - math.cos(ang) * ll, qy - math.sin(ang) * ll), (qx + math.sin(ang) * 2.4, qy - math.cos(ang) * 2.4)]
                    v = [(min(max(p, x + 1), x + w - 2), min(max(q, y + 1), y + h - 1)) for p, q in v]
                    c.polygon(v, fill=r.choice(toni))
                    a.polygon(v, fill=255)
                    if fiori and r.random() < .10:
                        c.ellipse((qx - 4, qy - 4, qx + 4, qy + 4), fill=r.choice(fiori))
                        a.ellipse((qx - 4, qy - 4, qx + 4, qy + 4), fill=255)

    verde = [(58, 88, 42), (74, 108, 52), (92, 126, 60), (48, 74, 38), (110, 138, 74)]
    cespo("oleandro", 2, 156, 164, 170, verde, [(226, 96, 130), (240, 150, 170)], 7)
    cespo("rada", 172, 156, 164, 170, [(84, 104, 58), (104, 122, 66), (64, 84, 46), (128, 136, 82)], None, 6)
    cespo("geranio", 342, 156, 164, 170, verde, [(206, 44, 44), (226, 70, 56)], 8)
    M.POSTI["mch_smerlo"] = (2, 336, 500, 60)                               # balza smerlata delle tende
    c.rectangle((0, 332, 511, 400), fill=(246, 243, 234))
    a.rectangle((2, 336, 502, 372), fill=255)
    for k in range(10):
        a.ellipse((2 + k * 50, 350, 52 + k * 50, 394), fill=255)
    im = col.convert("RGBA")
    im.putalpha(alfa.point(lambda v: 255 if v > 110 else 0))
    im.save(os.path.join(CARTELLA, "malechiaro_ritagli.png"), optimize=True)


# ------------------------------------------------------------------ pezzi

class quota:
    """with quota(h): quello che si costruisce dentro sale di h (tavoli, ombrelloni e piante sono fatti da terra)."""

    def __init__(self, h):
        self.h = h

    def __enter__(self):
        self.da, self.luci = {k: len(p.v) for k, p in M.PEZZI.items()}, len(M.LUCI)

    def __exit__(self, *_):
        for k, p in M.PEZZI.items():
            for i in range(self.da.get(k, 0), len(p.v)):
                p.v[i] = p.v[i] + V(0, self.h, 0)
        M.LUCI[self.luci:] = [(x, y, h + self.h) for x, y, h in M.LUCI[self.luci:]]


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def triangoli(p):
    """Taglia le orecchie: funziona anche con le piante a rientranze."""
    p = [tuple(map(float, q)) for q in p]
    if area(p) < 0:
        p = p[::-1]
    k = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    out = []
    while len(p) > 3:
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            if k(a, b, c) > 1e-9 and not any(k(a, b, q) > -1e-9 and k(b, c, q) > -1e-9 and k(c, a, q) > -1e-9 for q in p if q not in (a, b, c)):
                out.append((a, b, c))
                p.pop(i)
                break
        else:
            raise ValueError("pianta che si incrocia")
    return out + [tuple(p)]


def soletta(p, h0, h1, lati, sopra=None, sotto=None, salta=()):
    """Lastra di pianta qualsiasi: lati, faccia sopra e sotto. salta = lati che non si vedono."""
    p = [V(*q) for q in p]
    s = 1 if area(p) > 0 else -1
    if lati:
        for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
            if i not in salta:
                quadro(lati, a, b, h0, h1, destra(b - a) * s)
    for t in triangoli(p):
        if sopra:
            poli(sopra, [(*q, h1) for q in t], (0, 0, 1))
        if sotto:
            poli(sotto, [(*q, h0) for q in t], (0, 0, -1))


def muro(a, b, h0, h1, fuori, vani=(), mat="mch_conci", dentro="mch_bianco", s=.22):
    """Muro fra a e b con i vani veri (s0, s1, z0, z1 in metri da a), spalle comprese; s = spessore verso l'interno."""
    a, b, n = V(*a), V(*b), unita(V(*fuori))
    d, l = unita(b - a), float(np.linalg.norm(b - a))
    P = lambda t: a + d * t
    tagli = sorted({0.0, l} | {v for x in vani for v in x[:2]})
    for t0, t1 in zip(tagli, tagli[1:]):
        vano = next((x for x in vani if x[0] <= t0 + 1e-6 and x[1] >= t1 - 1e-6), None)
        for z0, z1 in ([(h0, h1)] if vano is None else [(h0, vano[2]), (vano[3], h1)]):
            if z1 - z0 > .01:
                quadro(mat, P(t0), P(t1), z0, z1, n)
                quadro(dentro, P(t0) - n * s, P(t1) - n * s, z0, z1, -n)
    for t0, t1, z0, z1 in vani:
        quadro(mat, P(t0), P(t0) - n * s, z0, z1, d)
        quadro(mat, P(t1), P(t1) - n * s, z0, z1, -d)
        r = lambda z: [(*P(t0), z), (*(P(t0) - n * s), z), (*(P(t1) - n * s), z), (*P(t1), z)]
        poli(mat, r(z1), (0, 0, -1))
        if z0 > h0 + .05:
            poli(mat, r(z0), (0, 0, 1))


def infisso(a, b, h0, h1, montanti=1):
    """Telaio di legno scuro in un vano aperto, con i montanti: si guarda fuori ma non si passa."""
    a, b = V(*a), V(*b)
    d = unita(b - a)
    for z in (h0, h1 - .08):
        trave("mch_scuro", a, b, z, z + .08, .09, "t")
    for k in range(montanti + 2):
        q = a + (b - a) * k / (montanti + 1)
        scatola("mch_scuro", q, d, .08, .09, h0, h1, "ab")


def sedia(s, d):
    """Poltroncina bianca di plastica; d = da dove sta il tavolo verso lo schienale."""
    n = destra(d) * .24
    scatola("deco_mch_plastica", s, d, .46, .48, .41, .45, "b")
    quadro("deco_mch_plastica", s + d * .22 - n, s + d * .22 + n, .45, .86, d, due=True, h0b=.45, h1b=.86)
    for k in (-1, 1):
        quadro("deco_mch_plastica", s - d * .16 + n * k, s + d * .22 + n * k, .60, .66, n * k, due=True)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = s + d * .2 * i + n * .92 * j
        quadro("deco_mch_plastica", q - n * .11, q + n * .11, 0, .42, d, due=True)


def sul_pontile(q, margine):
    """Il punto sta sulle assi, e non sul bordo?"""
    p, si, vicino = [V(*v) for v in PONTILE], False, 99.0
    for a, b in zip(p, p[1:] + p[:1]):
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + (q[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            si = not si
        t = min(1, max(0, np.dot(q - a, b - a) / np.dot(b - a, b - a)))
        vicino = min(vicino, float(np.linalg.norm(q - a - (b - a) * t)))
    return si and vicino >= margine


def tavola(c, giro, r, posti=4, lungo=.92):
    """Tavolo con la tovaglia bianca che scende agli angoli, apparecchiato."""
    c, d = V(*c), V(math.cos(giro), math.sin(giro))
    n = destra(d)
    L, W = lungo / 2, .46
    p = [c + d * L * i + n * W * j for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    poli("mch_atlante", [(*q, .75) for q in p], (0, 0, 1), M.ritaglio("mch_tovaglia"))
    for a, b in zip(p, p[1:] + p[:1]):
        f = unita((a + b) / 2 - c)
        m = (a + b) / 2 + f * .02
        poli("mch_telo", [(*(a + f * .03), .42), (*a, .75), (*b, .75), (*(b + f * .03), .42), (*m, .56)], (*f, .1))
    tondo("deco_mch_ferro", c, .04, 0, .74, 5)
    dove = [(d, L), (-d, L), (n, W), (-n, W)][:4 if posti == 4 else 2]
    for v, k in dove:
        if r.random() > .08:
            sedia(c + v * (k + r.uniform(.14, .34)) + destra(v) * r.uniform(-.06, .06), unita(v + destra(v) * r.uniform(-.14, .14)))


def pianta(c, tipo, larga, alta, h=0.0, giro=0.0):
    for k in (0, 1):
        a = giro + k * math.pi / 2 + .5
        d = V(math.cos(a), math.sin(a)) * larga / 2
        n = destra(d)
        for s in (1, -1):
            quadro("mch_foglie", V(*c) - d, V(*c) + d, h, h + alta, n * s, M.ritaglio("mch_" + tipo))


def fioriera(c, lungo, l, r, mat="mch_bianco", tipi=("oleandro", "rada", "oleandro")):
    scatola(mat, c, lungo, l, .36, 0, .40, mat_sopra="mch_palo")
    d = unita(V(*lungo))
    n = max(1, round(l / .55))
    for k in range(n):
        q = V(*c) + d * l * ((k + .5) / n - .5) + destra(d) * r.uniform(-.05, .05)
        pianta(q, r.choice(tipi), r.uniform(.75, 1.0), r.uniform(.55, .95), .36, r.uniform(0, 3))


def vaso(c, r, alto=.62, lato=.42, mat="mch_bianco", tipo=None):
    scatola(mat, c, DU, lato, lato, 0, alto, mat_sopra="mch_palo")
    if tipo:
        pianta(c, tipo, .95, r.uniform(.8, 1.1), alto - .04, r.uniform(0, 3))


def ringhiera(punti, h, passo=1.7, alto=1.02, corsi=(.38, .70, 1.0), mat="mch_ferro", g=.045, palo=None):
    for a, b in zip(punti, punti[1:]):
        a, b = V(*a), V(*b)
        l = float(np.linalg.norm(b - a))
        for z in corsi:
            trave(mat if z == corsi[-1] else "deco_" + mat, a, b, h + z - g / 2, h + z + g / 2, g * (1.3 if z == corsi[-1] else .8), "t")
        n = max(1, round(l / passo))
        for k in range(n + (1 if b is punti[-1] or np.allclose(b, punti[-1]) else 0)):
            scatola(mat, a + (b - a) * k / n, b - a, palo or g * 1.2, palo or g * 1.2, h, h + alto, "b")


def sfera(mat, c, r, h):
    for k, (z0, r0, z1, r1) in enumerate(((-1, .3, -.5, .87), (-.5, .87, .5, .87), (.5, .87, 1, .3))):
        tondo(mat, c, r * r0, h + r * z0, h + r * z1, 7, r * r1, cima=k == 2)


def palo_rosso(c, h, alto, bracci, globi=True, luce=True):
    """Il palo di ferro rosso scuro coi bracci aperti in alto (reggono i teli) e le due sfere di vetro."""
    scatola("mch_rosso", c, DU, .15, .15, h, h + alto, "b")
    for ang, l, su in bracci:
        a = math.radians(ang)
        trave("deco_mch_rosso", c, V(*c) + V(math.cos(a), math.sin(a)) * l, h + alto - .16, h + alto - .03, .10, hb=su)
    if globi:
        z = h + min(2.15, alto - .55)
        trave("deco_mch_rosso", V(*c) - DU * .34, V(*c) + DU * .34, z - .16, z - .11, .05)
        for s in (-1, 1):
            sfera("deco_lanterna_mch", V(*c) + DU * .34 * s, .14, z)
        if luce:
            M.LUCI.append((*c, z))


def vela(p, h, giu, mat="deco_mch_telo", n=5):
    """Telo teso fra quattro punti (x, y e quota), con la pancia."""
    p = [V(*q, z) for q, z in zip(p, h)]
    f = lambda s, t: (p[0] * (1 - s) + p[1] * s) * (1 - t) + (p[3] * (1 - s) + p[2] * s) * t - V(0, 0, giu * 16 * s * (1 - s) * t * (1 - t))
    for i in range(n):
        for j in range(n):
            q = [f((i + a) / n, (j + b) / n) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            v = np.cross(q[1] - q[0], q[3] - q[0])
            v = v if v[2] > 0 else -v
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                poli(mat, t, v)
                poli(mat, t, -v)


def ombrellone(c, r, h=2.3):
    """Ombrellone quadrato bianco col cappuccio, come sul pontile."""
    c = V(*c)
    e = [c + DU * r * i + DW * r * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(e, e[1:] + e[:1]):
        f = (a + b) / 2 - c
        for z0, k0, z1, k1 in ((h, 1, h + .5, .28), (h + .56, .34, h + .72, 0)):
            q = [(*(c + (a - c) * k0), z0), (*(c + (a - c) * k1), z1), (*(c + (b - c) * k1), z1), (*(c + (b - c) * k0), z0)]
            q = q if k1 else [q[0], q[1], q[3]]
            poli("deco_mch_telo", q, (*f, 2 * r))
            poli("deco_mch_telo", q, (*-f, -2 * r))
        quadro("deco_mch_telo", a, b, h - .16, h, f, due=True)
    tondo("mch_rosso", c, .035, 0, h + .6, 5)
    scatola("deco_mch_ferro", c, DU, .5, .5, 0, .08)


# ------------------------------------------------------------------ il pontile e l'acqua

PONTILE = [(-67.5, 79.1), (-64.0, 77.9), (-60.4, 75.5), (-56.4, 75.8), (-53.6, 77.5), (-50.8, 80.6), (-42.5, 81.9), (-37.2, 82.9), (-36.6, 85.3), (-38.3, 93.1),
           (-42.4, 94.2), (-43.0, 101.4), (-48.8, 101.3), (-49.4, 107.1), (-70.0, 105.1), (-70.4, 98.6), (-70.3, 93.2), (-76.0, 92.9), (-77.6, 89.8), (-77.2, 86.7), (-75.1, 83.3), (-71.0, 80.5)]


def pali(punti, passo, dentro=.18, chiuso=True, h=None, s=.20):
    h = D - .24 if h is None else h
    p = [V(*q) for q in punti]
    segno = 1 if not chiuso or area(p) > 0 else -1
    for a, b in zip(p, p[1:] + (p[:1] if chiuso else [])):
        n = max(1, round(float(np.linalg.norm(b - a)) / passo))
        for k in range(n):
            q = a + (b - a) * (k + .5) / n - unita(destra(b - a)) * dentro * segno
            scatola("mch_palo", q, b - a, s, s, ACQUA - 1.6, h, "ab")


def pontile():
    soletta(PONTILE, D - .24, D, "mch_palo", "mch_tavolato", "mch_scuro")
    pali(PONTILE, 1.9)
    p = [V(*q) for q in PONTILE]
    ringhiera(p[-5:] + p[:1], D, 1.05, .95, (.22, .52, .90), "mch_palo", .06, .09)        # parapetto di legno a ovest
    ringhiera([p[17], p[16]], D)
    ringhiera([p[7] + V(-.05, 1.9), p[8] + V(-.12, 0), p[9] + V(-.12, -.12), p[10]], D)
    ringhiera([p[13] + V(-1.4, -.25), p[14] + V(.12, -.1), p[15] + V(.12, 0), p[16] + V(.1, 0)], D)


def passerella():
    """Dalla banchina al pontile, sull'acqua: sale di 35 cm."""
    a, b = V(-25.0, 80.45), V(-36.95, 84.05)
    d = unita(b - a)
    n = destra(d) * 1.15
    P = lambda t, s: a + (b - a) * t + n * s
    z = lambda t: .11 + (D - .11) * min(1, t * 1.02)                        # sopra il cordolo della banchina
    poli("mch_tavolato", [(*P(0, 1), z(0)), (*P(0, -1), z(0)), (*P(1, -1), z(1)), (*P(1, 1), z(1))], (0, 0, 1))
    poli("mch_scuro", [(*P(0, 1), z(0) - .2), (*P(0, -1), z(0) - .2), (*P(1, -1), z(1) - .2), (*P(1, 1), z(1) - .2)], (0, 0, -1))
    quadro("mch_palo", P(0, 1), P(0, -1), 0, z(0), -d)
    for s in (1, -1):
        quadro("mch_palo", P(0, s), P(1, s), z(0) - .2, z(0), n * s, h0b=z(1) - .2, h1b=z(1))
        A, B = P(.03, s * .96), P(.985, s * .96)
        for q, w, m in ((.42, .035, "deco_mch_ferro"), (.72, .035, "deco_mch_ferro"), (1.0, .06, "mch_ferro")):
            trave(m, A, B, z(0) + q, z(0) + q + .045, w, "t", hb=z(1) - z(0))
        for k in range(8):
            t = k / 7
            scatola("mch_ferro", A + (B - A) * t, d, .055, .055, z(t * .95), z(t * .95) + 1.03, "ab")
        for t in (.2, .5, .8):
            scatola("mch_palo", P(t, s * .8), d, .2, .2, ACQUA - 1.6, z(t) - .2, "ab")
    # all'imbocco, sulla banchina: due vasi e il cartello
    r = random.Random(3)
    for s in (1, -1):
        vaso(P(-.06, s * 1.3), r, .5, .46, "mch_bianco", "oleandro")
    t = P(-.02, 2.35)
    scatola("mch_rosso", t - n / 1.15 * .62, d, .08, .08, 0, 1.9)
    scatola("mch_rosso", t + n / 1.15 * .62, d, .08, .08, 0, 1.9)
    v = n / 1.15 * .8
    scatola("mch_bianco", t, n, 1.62, .06, 1.26, 1.74)
    for s in (1, -1):
        quadro("deco_mch_atlante", t - v + d * .04 * s, t + v + d * .04 * s, 1.28, 1.72, d * s, M.ritaglio("mch_targa"))


def moletti(r):
    """A nord: il pontiletto coi lettini, la piazzola, il molo a elle e i massi."""
    def tavolato(a, b, largo, h=.12):
        a, b = V(*a), V(*b)
        n = destra(unita(b - a)) * largo / 2
        soletta([a - n, b - n, b + n, a + n], h - .16, h, "mch_palo", "mch_tavolato")
        k = max(1, round(float(np.linalg.norm(b - a)) / 2.4))
        for i in range(k + 1):
            q = a + (b - a) * (.03 + .94 * i / k)
            for s in (-.8, .8):
                scatola("mch_palo", q + n * s, b - a, .16, .16, ACQUA - 1.6, h - .16, "ab")

    tavolato((-50.0, 106.9), (-49.9, 110.6), 1.7)
    tavolato((-51.6, 109.6), (-67.2, 111.7), 1.7)
    tavolato((-51.4, 109.8), (-51.0, 113.7), 3.6, .13)
    tavolato((-51.3, 113.7), (-50.5, 121.2), 1.8)
    tavolato((-51.3, 120.35), (-60.3, 119.3), 1.7)
    poli("mch_tavolato", [(*q, z) for q, z in (((-50.9, 106.2), D), ((-49.5, 106.2), D), ((-49.15, 107.4), .125), ((-50.85, 107.4), .125))], (0, 0, 1))
    d = unita(V(-15.6, 2.1))
    n = destra(d)
    for k in range(6):                                                      # lettini bianchi e qualche ombrellone
        q = V(-54.6, 110.02) + d * k * 2.15
        if k == 3:
            continue
        with quota(.12):
            scatola("deco_mch_plastica", q, d, .62, 1.3, .24, .32, "b")
            quadro("deco_mch_plastica", q - d * .31 + n * .62, q + d * .31 + n * .62, .32, .74, n, due=True)
            for s in (-.5, .5):
                quadro("deco_mch_plastica", q - d * .28 + n * s, q + d * .28 + n * s, 0, .24, n, due=True)
    with quota(.12):
        for q in ((-51.6, 112.1), (-57.8, 110.8), (-64.4, 111.6)):
            ombrellone(q, 1.05, 2.1)
    tondo("mch_ferro", (-60.0, 119.3), .09, .12, .5, 7, cima=True)
    tondo("mch_ferro", (-50.7, 120.8), .09, .12, .5, 7, cima=True)
    for x, y, l, h in ((-47.0, 112.2, 2.2, .62), (-47.6, 109.4, 2.5, .75), (-43.2, 113.3, 1.5, .5), (-41.6, 111.2, 1.0, .35), (-43.8, 108.6, 1.8, .6), (-45.2, 110.7, 1.0, .5),
                       (-62.8, 109.4, 1.2, .1), (-60.6, 109.2, 1.4, .05), (-55.6, 109.0, .8, .0)):
        masso(V(x, y), l, h, r)


def masso(c, l, h, r):
    """Un masso di scogliera: due corone storte e la testa piatta."""
    n, g = 9, r.uniform(0, 6)
    giri = []
    for z, k in ((ACQUA - 1.5, 1.12), (ACQUA + .1, 1.0), (h * .55 + ACQUA * .2, .92), (h, .62)):
        giri.append([(c[0] + math.cos(g + 2 * math.pi * i / n) * l * k * r.uniform(.86, 1.12), c[1] + math.sin(g + 2 * math.pi * i / n) * l * .82 * k * r.uniform(.86, 1.12), z + r.uniform(-.07, .07))
                     for i in range(n)])
    for a, b in zip(giri, giri[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = (a[i][0] + a[j][0] - 2 * c[0], a[i][1] + a[j][1] - 2 * c[1], .8)
            for t in ((a[i], b[i], b[j]), (a[i], b[j], a[j])):
                poli("mch_scoglio", t, f)
    for i in range(n):
        poli("mch_scoglio", [giri[-1][i], (c[0], c[1], h + .06), giri[-1][(i + 1) % n]], (0, 0, 1))


# ------------------------------------------------------------------ il fabbricato

PRUA = [(-3.6 + 4.7 * math.sin(math.pi / 2 * t), -9.7 - 2.1 * math.cos(math.pi / 2 * t) ** .75) for t in np.linspace(-.97, .97, 11)]   # la pancia sul davanti
TETTO = [(-11.6, -9.6)] + PRUA + [(5.2, -9.6), (5.2, -6.4), (12.2, -6.4), (12.2, 4.6), (-11.6, 4.6)]


def piano_terra(r):
    h0, h1 = D, SOTTO
    # sala: pavimento, soffitti
    soletta([Q(*q) for q in ((-4.6, -5.8), (12.1, -5.8), (12.1, 8.9), (-4.6, 8.9))], D, D + .02, None, "mch_pavimento")
    # facciata sulla loggia: a sinistra la cucina, chiusa; a destra la sala
    A = Q(-11.4, -5.8)
    vani = [(-1.0, 1.0, D, 2.75), (2.0, 5.0, 1.15, 2.5), (6.4, 8.0, D, 2.75), (8.9, 11.4, 1.15, 2.5), (-3.9, -1.7, 1.15, 2.5)]
    muro(A, Q(12.1, -5.8), h0, h1, -DW, [(u0 + 11.4, u1 + 11.4, z0, z1) for u0, u1, z0, z1 in sorted(vani)])
    for u0, u1, z0, z1 in vani:
        if z0 > 1:
            infisso(Q(u0, -5.7), Q(u1, -5.7), z0, z1, 1 if u1 - u0 < 2.4 else 2)
        else:                                                               # ante aperte verso l'interno
            for u, s in ((u0, -1), (u1, 1)):
                quadro("mch_atlante", Q(u, -5.58), Q(u - .12 * s * 0 + .02 * s, -5.58 + (u1 - u0) / 2), D, z1, DU * -s, M.ritaglio("mch_porta", 0, .5), due=True)
    for u, l in ((-9.4, 1.7),):
        quadro("mch_atlante", Q(u - l / 2, -5.83), Q(u + l / 2, -5.83), 1.15, 2.35, -DW, M.ritaglio("mch_finestra"))
    quadro("mch_atlante", Q(-7.1, -5.83), Q(-5.8, -5.83), D, 2.7, -DW, M.ritaglio("mch_porta"))
    # est, nord, ovest
    muro(Q(12.1, -5.8), Q(12.1, 8.9), h0, h1, DU, [(7.6, 9.2, D, 2.75), (10.4, 13.6, 1.05, 2.5)])
    infisso(Q(12.0, 4.6), Q(12.0, 7.8), 1.05, 2.5, 2)
    grandi = [(-3.6, -.6), (.2, 3.2), (6.6, 8.6), (9.2, 11.4)]
    muro(Q(-11.4, 8.9), Q(12.1, 8.9), h0, BASSA - .1, DW, [(u0 + 11.4, u1 + 11.4, .95, 2.65) for u0, u1 in grandi] + [(15.4, 17.2, D, 2.7)])
    for u0, u1 in grandi:
        infisso(Q(u0, 8.8), Q(u1, 8.8), .95, 2.65, 2)
    for u in (-9.6, -6.6):
        quadro("mch_atlante", Q(u - .8, 8.93), Q(u + .8, 8.93), 1.2, 2.3, DW, M.ritaglio("mch_finestra"))
    muro(Q(-11.4, 1.8), Q(-11.4, 8.9), h0, BASSA - .1, -DU)
    muro(Q(-11.4, -5.8), Q(-11.4, -3.2), h0, h1, -DU)
    quadro("mch_bianco", Q(-4.6, -5.8), Q(-4.6, 8.9), D, h1, DU)             # il muro fra sala e cucina
    # pilastri della loggia, con i riquadri bianchi delle tende a rullo in cima
    pil = [-11.2, -6.9, -3.0, .9, 4.9]
    for u in pil:
        scatola("mch_conci", Q(u, -9.2), DU, .44, .44, D, SOTTO, "ab")
    for a, b in zip(pil, pil[1:]):
        scatola("deco_mch_telo", (Q(a, -9.3) + Q(b, -9.3)) / 2, DU, b - a - .5, .16, SOTTO - .34, SOTTO - .06)
        for u in (a + .29, b - .29):
            scatola("deco_mch_plastica", Q(u, -9.32), DU, .09, .09, D, SOTTO - .3, "ab")
    ringhiera([Q(-10.9, -9.2), Q(-7.2, -9.2)], D, 1.8, .92, (.45, .88))
    ringhiera([Q(1.3, -9.2), Q(4.6, -9.2)], D, 1.8, .92, (.45, .88))
    scatola("mch_giallo", Q(-11.35, -9.52), DU, .11, .11, D, SOTTO, "ab")                   # il pluviale giallo della foto
    for u in (-9.2, -1.2, 3.0):                                              # applique sotto la loggia
        scatola("deco_lanterna_mch", Q(u, -7.4), DU, .5, .14, SOTTO - .07, SOTTO - .01, "a")
        M.LUCI.append((*Q(u, -7.5), SOTTO - .3))


def tetto(r):
    p = [Q(*q) for q in TETTO]
    # fascia gialla, soffitto della loggia, terrazza
    soletta(p, SOTTO, SOPRA, "mch_ocra", None, "mch_bianco")
    soletta(p, SOTTO, TERRAZZA, None, "mch_terrazza")
    s = 1 if area(p) > 0 else -1
    for a, b in zip(p, p[1:] + p[:1]):                                      # il cordolo sopra la fascia
        n = -unita(destra(b - a)) * s * .2
        quadro("mch_ocra", a + n, b + n, TERRAZZA, SOPRA, n)
        poli("mch_ocra", [(*a, SOPRA), (*(a + n), SOPRA), (*(b + n), SOPRA), (*b, SOPRA)], (0, 0, 1))
        f = -n * .22
        quadro("mch_giallo", a + f, b + f, SOPRA - .1, SOPRA + .02, f)
        poli("mch_giallo", [(*(a + f), SOPRA + .02), (*a, SOPRA + .02), (*b, SOPRA + .02), (*(b + f), SOPRA + .02)], (0, 0, 1))
        poli("mch_giallo", [(*(a + f), SOPRA - .1), (*a, SOPRA - .1), (*b, SOPRA - .1), (*(b + f), SOPRA - .1)], (0, 0, -1))
    # la striscia bassa a nord e il suo scalino
    q = [Q(*v) for v in ((-11.6, 4.6), (12.3, 4.6), (12.3, 9.15), (-11.6, 9.15))]
    soletta(q, BASSA - .1, BASSA + .2, "mch_ocra", None, "mch_bianco")
    soletta(q, 0, BASSA, None, "mch_terrazza")
    quadro("mch_ocra", Q(-11.6, 4.6), Q(12.2, 4.6), BASSA - .4, TERRAZZA, DW)
    for a, b in ((Q(-11.6, 9.0), Q(12.3, 9.0)), (Q(-11.45, 4.6), Q(-11.45, 9.1)), (Q(12.15, 4.6), Q(12.15, 9.1))):
        trave("mch_ocra", a, b, BASSA, BASSA + .2, .3, "b")
    for k in (0, 1):                                                        # due gradini fra le due terrazze
        scatola("mch_terrazza", Q(4.0, 4.78 + .3 * k), DU, 2.0, .3 + .02 * k, BASSA, TERRAZZA - .17 * (k + 1))


def ala(r):
    """A ovest la stanza tonda con le finestrelle e, sopra, il terrazzino giallo che sporge."""
    def giro(c, raggio, sud, nord, n=12):
        return [(-11.4, sud)] + [(c[0] - raggio * math.sin(t), c[1] - raggio * math.cos(t)) for t in np.linspace(0, math.pi, n)] + [(-11.4, nord)]
    m = giro((-14.3, -.7), 2.6, -3.3, 1.9)
    b = giro((-14.55, -1.0), 4.05, -5.05, 3.05)
    for i, (a, z) in enumerate(zip(m, m[1:])):
        f = destra(Q(*z) - Q(*a))
        c = Q(-13.3, -.7)
        f = f if np.dot(f, (Q(*a) + Q(*z)) / 2 - c) > 0 else -f
        quadro("mch_conci", Q(*a), Q(*z), D, 3.05, f)
        if 2 <= i <= 9:                                                     # due file di finestre scure che girano l'angolo
            f = unita(f)
            for z0 in (1.05, 2.15):
                quadro("deco_mch_scuro", Q(*a) + f * .03, Q(*z) + f * .03, z0, z0 + .78, f)
                e = (Q(*z) - Q(*a)) * .08
                quadro("deco_mch_atlante", Q(*a) + e + f * .04, Q(*z) - e + f * .04, z0 + .07, z0 + .71, f, M.ritaglio("mch_finestra", .04, .48, .06, .94))
    p = [Q(*q) for q in b]
    soletta(p, 3.05, ALA + .18, "mch_giallo", None, "mch_giallo", salta=(len(p) - 1,))
    soletta(p, 0, ALA, None, "mch_terrazza")
    c = Q(-13.0, -1.0)
    for a, z in zip(p, p[1:]):
        n = unita(destra(z - a))
        n = (-n if np.dot(n, (a + z) / 2 - c) > 0 else n) * .16
        quadro("mch_giallo", a + n, z + n, ALA, ALA + .18, n)
        poli("mch_giallo", [(*a, ALA + .18), (*(a + n), ALA + .18), (*(z + n), ALA + .18), (*z, ALA + .18)], (0, 0, 1))
    ringhiera([Q(u + (.1 if u < -11.5 else 0), w * .985 + .015) for u, w in b], ALA + .18, 1.6, .82, (.3, .55, .8))
    quadro("mch_giallo", Q(-11.42, -5.05), Q(-11.42, 3.05), SOTTO, ALA, DU)
    scatola("mch_terrazza", Q(-11.25, -2.2), DW, 2.0, .34, TERRAZZA, TERRAZZA + .18)           # il gradino
    # la verandina storta fra la loggia e la stanza tonda: montanti bianchi, tenda a falda e balze smerlate
    A, B, C, E = V(-68.35, 80.65), V(-73.1, 83.75), V(-72.6, 86.2), V(-69.2, 84.2)
    for k in range(3):
        scatola("mch_plastica", A + (B - A) * k / 2, B - A, .14, .14, D, 2.62, "ab")
    trave("mch_plastica", A, B, 2.62, 2.78, .14)
    n = destra(B - A) * (1 if np.dot(destra(B - A), A - E) > 0 else -1)
    falda = [(*(A + n * .25), 2.78), (*(B + n * .25), 2.78), (*C, 3.02), (*E, 3.02)]
    poli("mch_telo", falda, (0, 0, 1))
    poli("deco_mch_telo", [(x, y, z - .02) for x, y, z in falda], (0, 0, -1))
    for k in (0, 1):
        a, b = A + (B - A) * (k / 2 + .03), A + (B - A) * (k / 2 + .47)
        for s in (1, -1):
            quadro("deco_mch_scritta", a, b, 2.22, 2.62, n * s, M.ritaglio("mch_smerlo", 0, .5))
    # lo scoglio vero che spunta a nord-ovest, fra il pontile e la veranda
    masso(V(-73.2, 95.8), 2.5, .45, r)
    masso(V(-71.9, 98.0), 1.4, .2, r)


def scala():
    """La scala di ferro che sale in terrazza, addossata al fianco est."""
    n, su, pedata, u0, u1 = 19, (TERRAZZA - D) / 19, .29, 12.35, 13.5
    for k in range(n):
        z = D + su * (k + 1)
        w = -3.6 + pedata * k
        scatola("mch_scuro", Q((u0 + u1) / 2, w + pedata / 2), DW, pedata + .02, u1 - u0, z - .05, z)
        if k:
            quadro("mch_scuro", Q(u0, w), Q(u1, w), z - su, z - .05, -DW)      # alzate piene: il piede non ci cade dentro
    lungo = pedata * n
    fine = -3.6 + lungo
    scatola("mch_scuro", Q((11.9 + u1) / 2, fine + .6), DU, u1 - 11.9, 1.2, TERRAZZA - .1, TERRAZZA)
    for u in (u0 + .02, u1 - .02):
        trave("mch_scuro", Q(u, -3.6), Q(u, fine), D - .12, D + .14, .06, hb=TERRAZZA - D - .04)
    A, B = Q(u1 - .03, -3.55), Q(u1 - .03, fine)
    for q, w, m in ((.5, .035, "deco_mch_ferro"), (.98, .055, "mch_ferro")):
        trave(m, A, B, D + su + q, D + su + q + .045, w, "t", hb=TERRAZZA - D - su)
    for k in range(5):
        scatola("mch_ferro", A + (B - A) * k / 4, DW, .05, .05, D + (TERRAZZA - D) * k / 4 + .1, D + (TERRAZZA - D) * k / 4 + 1.18, "ab")
    ringhiera([B, Q(u1 - .03, fine + 1.17), Q(12.2, fine + 1.17)], TERRAZZA, 1.2)
    for w in (fine + .1, fine + 1.1):
        scatola("mch_rosso", Q(u1 - .1, w), DU, .12, .12, D, TERRAZZA - .1, "ab")
    return fine


def terrazza(r, fine):
    """Sul tetto: insegna, fioriere, ringhiera, pali rossi, pergolato, tavoli."""
    bordo = [V(*q) for q in [(-11.5, -9.35)] + [(u, w + .32) for u, w in PRUA] + [(5.0, -9.3), (5.0, -6.15), (12.0, -6.15), (12.0, fine - .02)]]
    ringhiera([Q(*q) for q in bordo], TERRAZZA, 1.7, 1.12, (.62, .86, 1.10))
    ringhiera([Q(12.0, fine + 1.2), Q(12.0, 4.5)], TERRAZZA, 1.2, 1.12, (.62, .86, 1.10))
    ringhiera([Q(-11.5, -9.35), Q(-11.5, -5.1)], TERRAZZA, 1.5, 1.12, (.62, .86, 1.10))
    ringhiera([Q(-11.5, 4.5), Q(2.9, 4.5)], TERRAZZA, 1.8, 1.0)
    ringhiera([Q(5.1, 4.5), Q(12.0, 4.5)], TERRAZZA, 1.8, 1.0)
    ringhiera([Q(-11.45, 4.7), Q(-11.45, 9.0), Q(12.15, 9.0), Q(12.15, 4.7)], BASSA + .2, 1.9, .86, (.3, .58, .84))
    # insegna: lettere sul filo della prua, davanti alle fioriere
    c = M.Curva([Q(u, w - .12) for u, w in PRUA], morbida=False)
    for nome, t0, t1 in (("ristorante", .15, .49), ("malechiaro", .53, .87)):
        N = 6
        for k in range(N):
            a, b = c(t0 + (t1 - t0) * k / N), c(t0 + (t1 - t0) * (k + 1) / N)
            f = destra(b - a)
            uv = M.ritaglio("mch_" + nome, k / N, (k + 1) / N)
            quadro("deco_mch_scritta", a, b, SOPRA + .03, SOPRA + .53, f, uv)
            quadro("deco_mch_scritta", a - unita(f) * .06, b - unita(f) * .06, SOPRA + .03, SOPRA + .53, -f, uv[2:][::-1] + uv[:2][::-1])
    with quota(TERRAZZA):
        vasi = M.Curva([Q(*(q + V(0, .34))) for q in bordo[:12]], morbida=False)
        n = int(vasi.lungo / 1.32)
        for k in range(n):
            t = (k + .5) / n
            a, b = vasi(t - .3 / vasi.lungo), vasi(t + .3 / vasi.lungo)
            if k % 4 == 3:
                vaso(vasi(t), r, .66, .4)
            else:
                fioriera(vasi(t), b - a, 1.06, r)
        for k in range(5):
            fioriera(Q(6.2 + 1.3 * k, -5.75), DU, 1.1, r)
        for u, w in ((-10.6, -7.6), (-7.9, -7.4), (-5.2, -9.3), (-2.0, -9.4), (-4.4, -6.9), (-.9, -6.8), (2.4, -7.3), (-7.6, -4.4), (-3.4, -3.6), (.6, -3.7), (4.6, -4.2), (8.2, -3.4)):
            tavola(Q(u + r.uniform(-.15, .15), w + r.uniform(-.15, .15)), G + r.choice((0, .785, .1, -.08)), r)
        for u, w in ((-.9, -6.8), (4.6, -4.2)):
            ombrellone(Q(u, w), 1.35)
        for u in (-1.6, 1.2, 4.0, 6.8, 9.4):
            tavola(Q(u, 2.3 + r.uniform(-.2, .2)), G + r.uniform(-.05, .05), r)
    with quota(ALA):
        tavola(Q(-14.2, -2.6), .4, r)
        tavola(Q(-15.6, .6), 1.2, r)
        vaso(Q(-12.0, 2.4), r, .6, .42, "mch_bianco", "oleandro")
    with quota(BASSA):
        for u in (-9.2, -6.2, -3.2, -.2, 7.6, 10.4):
            tavola(Q(u, 7.3), G + r.uniform(-.1, .1), r)
        for u in (-7.7, -1.7):
            ombrellone(Q(u, 7.0), 1.25)
    # pali rossi
    T = TERRAZZA
    palo_rosso(Q(-13.4, -3.4), ALA, 2.35, ((158, 2.5, .75), (20, 2.4, .55), (62, 1.6, .9)))
    palo_rosso(Q(-7.7, -8.2), T, 2.75, ((170, 2.2, .55), (12, 2.5, .5)))
    palo_rosso(Q(.4, -8.4), T, 2.75, ((172, 2.6, .5), (8, 2.4, .5)))
    palo_rosso(Q(1.4, -1.6), T, 2.55, ((160, 2.2, .7), (25, 2.4, .7)))
    palo_rosso(Q(8.4, -5.2), T, 2.9, ((175, .8, .1), (15, 2.9, .75)))
    for u, w in ((-10.6, -8.9), (-5.2, -10.7), (-2.2, -11.3), (11.6, -5.8)):   # le aste bianche sottili
        tondo("mch_plastica", Q(u, w), .035, T, T + 3.6, 5, .025)
    # il casotto giallo: comignolo, sfiato, antenna
    scatola("mch_giallo", Q(-8.6, 1.9), DU, 5.8, 4.2, T, T + 2.65, mat_sopra="mch_terrazza")
    scatola("mch_ocra", Q(-8.6, 1.9), DU, 5.95, 4.35, T + 2.55, T + 2.72)
    quadro("mch_atlante", Q(-6.9, -.23), Q(-5.95, -.23), T, T + 2.1, -DW, M.ritaglio("mch_porta", 0, .5))
    quadro("deco_mch_scuro", Q(-10.6, -.22), Q(-9.2, -.22), T + 1.2, T + 2.1, -DW)
    for k in range(6):
        scatola("deco_mch_ferro", Q(-9.9, -.25), DU, 1.4, .05, T + 1.24 + .14 * k, T + 1.31 + .14 * k)
    scatola("mch_bianco", Q(-7.6, 1.2), DU, .7, .7, T + 2.72, T + 3.1)
    tondo("mch_giallo", Q(-7.6, 1.2), .30, T + 3.1, T + 3.26, 8, .52)
    tondo("mch_giallo", Q(-7.6, 1.2), .52, T + 3.26, T + 3.52, 8, .24, cima=True)
    tondo("deco_mch_ferro", Q(-10.4, 2.6), .025, T + 2.7, T + 4.3, 5)
    for z, l in ((4.2, .9), (3.95, .7), (3.7, .8)):
        trave("deco_mch_ferro", Q(-10.4, 2.6) - DU * l / 2, Q(-10.4, 2.6) + DU * l / 2, T + z, T + z + .025, .025)
    scatola("mch_bianco", Q(-4.9, -.6), DU, 1.0, .8, T, T + 1.0)               # condizionatore
    # pergolato bianco: travi, travetti con le punte all'insù, teli che fanno la pancia
    u0, u1, w0, w1, z = -4.4, 11.2, .5, 4.2, T + 2.45
    for u in np.linspace(u0 + .3, u1 - .3, 6):
        for w in (w0 + .2, w1 - .15):
            scatola("mch_plastica", Q(u, w), DU, .13, .13, T, z, "ab")
    for w in (w0 + .2, w1 - .15):
        trave("mch_plastica", Q(u0, w), Q(u1, w), z, z + .17, .10)
    N = 17
    for k in range(N + 1):
        u = u0 + .15 + (u1 - u0 - .3) * k / N
        trave("deco_mch_plastica", Q(u, w0 - .1), Q(u, w1 + .1), z + .17, z + .29, .07)
        for w, s in ((w0 - .1, -1), (w1 + .1, 1)):
            trave("deco_mch_plastica", Q(u, w), Q(u, w + .38 * s), z + .17, z + .29, .07, hb=.22)
        if k < N:
            e = u + (u1 - u0 - .3) / N
            a, m, b = Q(u + .03, 0), Q((u + e) / 2, 0), Q(e - .03, 0)
            for p, q, h0, h1 in ((a, m, z + .30, z + .10), (m, b, z + .10, z + .30)):
                v = [(*(p + DW * w0), h0), (*(p + DW * w1), h0), (*(q + DW * w1), h1), (*(q + DW * w0), h1)]
                poli("deco_mch_telo", v, (0, 0, 1))
                poli("deco_mch_telo", v, (0, 0, -1))
    for u in (-1.5, 3.4, 8.2):
        sfera("deco_lanterna_mch", Q(u, 2.3), .15, z - .2)
        M.LUCI.append((*Q(u, 2.3), z - .3))


# ------------------------------------------------------------------ verande e terrazze sull'acqua

def verande(r):
    # sud-est: montanti bianchi, tettuccio col bordo scuro (davanti alla porta della passerella)
    for k in range(6):
        scatola("mch_plastica", Q(5.6 + 1.82 * k, -9.3), DU, .22, .22, D, 3.0, "ab")
    for w in (-6.75,):
        for u in (14.7,):
            scatola("mch_plastica", Q(u, w), DU, .22, .22, D, 3.0, "ab")
    p = [Q(*q) for q in ((5.25, -9.6), (15.0, -9.6), (15.0, -6.3), (5.25, -6.3))]
    soletta(p, 3.0, 3.14, "mch_plastica", None, "mch_telo")
    soletta([Q(*q) for q in ((5.22, -9.75), (15.15, -9.75), (15.15, -6.2), (5.22, -6.2))], 3.14, 3.24, "mch_scuro", "mch_scuro", "mch_scuro")
    for k in range(5):
        scatola("deco_mch_telo", Q(6.51 + 1.82 * k, -9.33), DU, 1.58, .12, 2.62, 2.98)
        with quota(D):
            vaso(Q(6.51 + 1.82 * k, -9.35), r, .32, .5, "mch_coccio", ("geranio", "rada", "geranio", "oleandro")[k % 4])
    ringhiera([Q(5.7, -9.3), Q(12.7, -9.3)], D, 1.82, .9, (.42, .62, .86))
    M.LUCI.append((*Q(8.6, -8.0), 2.6))
    M.LUCI.append((*Q(13.2, -8.0), 2.6))
    for u in (8.6, 13.2):
        sfera("deco_lanterna_mch", Q(u, -8.0), .14, 2.75)
    # nord-est: il corpo bianco dei servizi
    for a, b, f in ((Q(12.6, 3.2), Q(14.9, 3.2), -DW), (Q(14.9, 3.2), Q(14.9, 9.6), DU), (Q(14.9, 9.6), Q(12.6, 9.6), DW), (Q(12.6, 9.6), Q(12.6, 3.2), -DU)):
        quadro("mch_bianco", a, b, D, 2.8, f)
    soletta([Q(*q) for q in ((12.35, 2.95), (15.2, 2.95), (15.2, 9.9), (12.35, 9.9))], 2.8, 3.02, "mch_bianco", "mch_terrazza", "mch_bianco")
    quadro("mch_atlante", Q(13.4, 3.17), Q(14.3, 3.17), D, 2.4, -DW, M.ritaglio("mch_porta", 0, .5))
    for w in (5.2, 7.6):
        quadro("mch_atlante", Q(14.93, w - .5), Q(14.93, w + .5), 1.7, 2.35, DU, M.ritaglio("mch_finestra"))
    # nord: la grande veranda sull'acqua, lastre bianche e tavoli
    u0, u1, s, n = -11.4, 9.0, 9.55, 15.5
    for u in np.linspace(u0 + .3, u1 - .3, 6):
        for w, z in ((s + .25, 3.2), (n - .3, 2.95)):
            scatola("mch_plastica", Q(u, w), DU, .16, .16, D, z, "ab")
        trave("mch_plastica", Q(u, s + .1), Q(u, n - .1), 3.12, 3.28, .1, hb=-.26)
    for w, z in ((s + .25, 3.12), (n - .3, 2.87)):
        trave("mch_plastica", Q(u0, w), Q(u1, w), z, z + .16, .12)
    N = 9
    for k in range(N):
        a, b = u0 + (u1 - u0) * k / N, u0 + (u1 - u0) * (k + 1) / N - .06
        lastra = [(*Q(a, s), 3.36), (*Q(a, n), 3.08), (*Q(b, n), 3.08), (*Q(b, s), 3.36)]
        poli("mch_telo", lastra, (0, 0, 1))
        poli("deco_mch_telo", [(x, y, z - .05) for x, y, z in lastra], (0, 0, -1))
    for w, z in ((s, 3.36), (n, 3.08)):
        quadro("mch_plastica", Q(u0, w), Q(u1, w), z - .1, z, DW * (1 if w > 12 else -1), due=True)
    for u in (u0, u1):
        quadro("mch_plastica", Q(u, s), Q(u, n), 3.26, 3.36, DU * (1 if u > 0 else -1), h0b=2.98, h1b=3.08, due=True)
    for k in range(5):
        a, b = u0 + .45 + 3.96 * k, u0 + 3.95 + 3.96 * k
        for v in (1, -1):
            quadro("deco_mch_scritta", Q(a, n - .4), Q(b, n - .4), 2.42, 2.86, DW * v, M.ritaglio("mch_smerlo"))
    with quota(D):
        for k in range(6):
            tavola(Q(-9.6 + 3.3 * k, 13.8 + r.uniform(-.15, .15)), G + r.uniform(-.05, .05), r)
            if k != 4:
                tavola(Q(-9.0 + 3.3 * k, 11.3 + r.uniform(-.15, .15)), G + r.uniform(-.05, .05), r)
        for u in (-11.0, 8.6):
            vaso(Q(u, 14.9 if u < 0 else 10.1), r, .5, .44, "mch_coccio", "oleandro")
    for u in (-6.8, 0.0, 6.0):
        sfera("deco_lanterna_mch", Q(u, 12.4), .15, 2.75)
        M.LUCI.append((*Q(u, 12.4), 2.7))


def davanti(r):
    """I tavoli sul pontile, sotto la loggia e sulla terrazza a est, con i teli."""
    with quota(D):
        for u, w in ((-9.6, -7.6), (-4.6, -7.5), (2.9, -7.4),                                                          # al coperto
                     (-8.0, -9.6), (-6.0, -11.0), (-3.4, -12.6), (-.9, -12.3), (-4.0, -10.1), (1.6, -10.9), (-1.2, -10.2),    # all'aperto
                     (6.9, -7.7), (9.4, -7.6), (11.9, -7.8)):
            q = Q(u + r.uniform(-.12, .12), w + r.uniform(-.12, .12))
            if not sul_pontile(q, .85):
                raise SystemExit(f"tavolo in acqua: {u}, {w}")
            tavola(q, G + r.choice((0, .06, -.07, .2)), r)
        tavola((-71.3, 84.1), -.55, r)                                      # sotto la verandina e sull'angolo, al sole
        tavola((-75.2, 86.0), -.9, r)
        ombrellone(Q(-2.0, -12.2), 1.75, 2.25)
        for u, w in ((-10.6, -10.4), (.5, -10.5)):                          # ombrelloni chiusi, legati
            tondo("deco_mch_telo", Q(u, w), .10, .85, 1.5, 7, .19)
            tondo("deco_mch_telo", Q(u, w), .19, 1.5, 2.75, 7, .05, cima=True)
            tondo("mch_ferro", Q(u, w), .03, 0, .9, 5)
            scatola("deco_mch_ferro", Q(u, w), DU, .5, .5, 0, .08)
        for u, w in ((14.6, -3.9), (17.3, -4.4), (19.4, -2.6), (15.2, -1.0), (17.7, -.9), (15.6, 1.6), (18.2, 1.4), (15.9, -5.9)):
            tavola(Q(u + r.uniform(-.15, .15), w + r.uniform(-.15, .15)), G + r.choice((0, .785, .1, -.1)), r)
        vaso(Q(1.6, -6.2), r, .42, .42, "mch_coccio", "rada")
        vaso(Q(-1.5, -6.2), r, .42, .42, "mch_coccio", "rada")
        vaso(Q(19.6, -6.4), r, .5, .46, "mch_bianco", "oleandro")
    quadro("mch_atlante", Q(1.35, -5.84), Q(1.8, -5.84), 1.5, 2.2, -DW, M.ritaglio("mch_menu"))
    palo_rosso(Q(3.6, -10.6), D, 2.75, ((165, 2.1, .55), (15, 1.7, .5)))
    # terrazza est: quattro pali e due teli tesi
    pali_ = {k: Q(*v) for k, v in {"a": (13.9, 2.2), "b": (19.6, 2.5), "c": (20.0, -2.2), "d": (19.8, -5.6), "e": (14.0, -5.3)}.items()}
    for k, q in pali_.items():
        palo_rosso(q, D, 3.1 if k in "ad" else 2.7, (), globi=k in "bde")
    alto = lambda k: D + (3.05 if k in "ad" else 2.65)
    vela([pali_[k] for k in "abce"], [alto(k) - (.25 if k == "e" else 0) for k in "abce"], .035)
    vela([pali_["e"], Q(17.4, -1.9), pali_["c"], pali_["d"]], [alto("e"), D + 2.35, alto("c") - .12, alto("d")], .03)


def sala(r):
    """Dentro: banco del bar, vetrina del pesce, tavoli, lampade."""
    z = D + .02
    # soffitto a travetti
    for k in range(7):
        trave("deco_mch_scuro", Q(-3.4 + 2.4 * k, -5.5), Q(-3.4 + 2.4 * k, 4.5), SOTTO - .16, SOTTO - .01, .12, "t")
    for u in (.9, 6.6):
        scatola("mch_conci", Q(u, 4.55), DU, .42, .42, D, SOTTO, "ab")
    trave("mch_bianco", Q(-4.6, 4.6), Q(12.1, 4.6), BASSA - .4, SOTTO, .3, "at")
    # banco del bar e bottiglie
    scatola("mch_conci", Q(-3.0, -.6), DW, 4.4, .62, D, D + 1.02)
    scatola("mch_scuro", Q(-2.95, -.6), DW, 4.6, .82, D + 1.02, D + 1.09)
    for w in (-1.9, .7):
        quadro("deco_mch_atlante", Q(-4.56, w - 1.15), Q(-4.56, w + 1.15), D + .55, D + 2.55, DU, M.ritaglio("mch_bottiglie"))
    scatola("deco_mch_ferro", Q(-3.05, .9), DW, .7, .5, D + 1.09, D + 1.55)                    # la macchina del caffè
    for w in (-2.2, -1.2, -.2):                                             # sgabelli
        tondo("deco_mch_scuro", Q(-1.95, w), .19, D + .70, D + .76, 8, cima=True)
        tondo("deco_mch_ferro", Q(-1.95, w), .03, D, D + .7, 5)
    # il pesce sul ghiaccio, accanto al bar
    with quota(z):
        M.banco(Q(-3.3, 5.6), DW, 3.2, "pesce1", .92, .95, None)
        M.cassetta(Q(-2.5, 6.6), DW, "bianca", 0, "cozze")
        for u, w in ((2.6, -4.0), (5.6, -3.2), (9.6, -4.1), (1.6, -1.0), (4.4, .1), (7.4, -.6), (10.4, -1.2), (2.4, 2.6), (8.9, 2.4), (10.7, 5.6), (3.2, 6.8), (8.0, 7.2), (.2, 6.7)):
            tavola(Q(u + r.uniform(-.1, .1), w + r.uniform(-.1, .1)), G + r.uniform(-.06, .06), r)
        for u, w in ((11.4, -5.1), (-4.0, 8.2), (11.4, 8.2)):
            vaso(Q(u, w), r, .5, .42, "mch_coccio", "oleandro")
    for w, q in ((3.0, "quadro1"), (7.6, "quadro2")):
        quadro("deco_mch_atlante", Q(-4.57, w - .6), Q(-4.57, w + .6), D + 1.3, D + 2.15, DU, M.ritaglio("mch_" + q))
    quadro("deco_mch_atlante", Q(11.85, -4.6), Q(11.85, -3.4), D + 1.3, D + 2.15, -DU, M.ritaglio("mch_quadro1"))
    quadro("deco_mch_atlante", Q(11.85, -1.9), Q(11.85, -.7), D + 1.3, D + 2.15, -DU, M.ritaglio("mch_quadro2"))
    for u, w in ((2.4, -2.2), (8.2, -2.2), (2.4, 2.0), (8.2, 2.0), (3.6, 6.8), (-3.0, -.6)):
        alto = SOTTO if w < 4 else BASSA - .1
        tondo("deco_mch_scuro", Q(u, w), .012, alto - .62, alto, 4)
        tondo("deco_mch_scuro", Q(u, w), .24, alto - .74, alto - .60, 8, .06)
        sfera("deco_lanterna_mch", Q(u, w), .10, alto - .74)
        M.LUCI.append((*Q(u, w), alto - .8))


def main():
    M.atlante()                                                             # serve per i suoi posti (pesce, ghiaccio, cassette)
    conci()
    atlante()
    ritagli()
    r = random.Random(19)
    pontile()
    passerella()
    moletti(r)
    piano_terra(r)
    tetto(r)
    ala(r)
    terrazza(r, scala())
    verande(r)
    davanti(r)
    sala(r)
    M.scrivi("gallipoli_malechiaro", *M.luogo("gallipoli_malechiaro"))


if __name__ == "__main__":
    main()
