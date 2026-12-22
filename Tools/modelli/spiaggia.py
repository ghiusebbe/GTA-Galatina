#!/usr/bin/env python3
"""
La spiaggia, senza Blender (numpy e pillow):

    python3 Tools/modelli/spiaggia.py

  Props/spiaggia_*.json                ombrelloni (aperti, chiusi, di paglia), lettini, sdraio, asciugamani, tavolini, cabine, chiosco,
                                       torretta del bagnino, pattino, pedalò, passerella, staccionata, boe e quello che si porta da casa
  Textures/props/spiaggia.png          una texture sola per tutti (caselle di colore e tre insegne). Li posa World/Lidi.cs
  Textures/arenile.png                 la sabbia (Terreno.shader, SPIAGGIA): R grana, G orme, B increspature del vento; il colore
                                       lo mette lo shader. 4,5 m che si ripetono

Assi come nel gioco: y in alto con lo zero sulla sabbia, z verso il mare, x a destra.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import barche  # noqa: E402
from barche import casella, nastro, nuvole, rumore, salva, scatola, tubo  # noqa: E402
from binario import Pezzo  # noqa: E402

LARGO = 4.5                                          # m: lato della texture della sabbia


LATO, N = 32, 8                                      # caselle dell'atlante, come le barche: 8 x 8 da 32 pixel
CASELLE = {
    "bianco": (236, 234, 226), "blu": (32, 84, 160), "celeste": (104, 184, 214), "giallo": (240, 196, 58), "rosso": (200, 48, 42),
    "verde": (40, 134, 88), "arancio": (232, 116, 40), "fucsia": (212, 62, 122), "viola": (112, 72, 150), "crema": (226, 212, 178),
    "turchese": (42, 160, 158), "nero": (40, 42, 46), "metallo": (188, 192, 194), "legno": (176, 138, 96), "legno_grigio": (158, 144, 124),
    "legno_scuro": (112, 78, 50), "paglia": (196, 166, 106), "paglia_scura": (140, 112, 66), "righe_blu": (236, 234, 226),
    "righe_rosse": (236, 234, 226), "righe_verdi": (236, 234, 226), "righe_gialle": (236, 234, 226), "telo_fiori": (42, 160, 158),
    "telo_mare": (60, 120, 190), "ombra_blu": (24, 58, 108), "ombra_chiara": (170, 164, 150), "ombra_calda": (150, 100, 44),
    "ombra_verde": (26, 82, 56), "ombra_rossa": (128, 40, 40), "vetro": (52, 70, 80), "banco": (90, 60, 40), "bottiglie": (60, 44, 34),
    "doghe_blu": (70, 130, 180), "doghe_gialle": (232, 200, 96), "doghe_verdi": (88, 158, 124), "doghe_bianche": (228, 224, 212),
    "erba": (150, 150, 86), "corda": (190, 170, 128),
}
INSEGNE = [("LIDO OMBRELLONE SELVAGGIO", (240, 196, 58), (168, 44, 36)), ("LIDO TRE POLPI", (236, 234, 226), (32, 84, 160)),
           ("LIDO SABBIA NEL PANINO", (42, 134, 128), (244, 236, 210))]      # le ultime tre righe dell'atlante: nome, fondo, lettere
barche.CASELLE, barche.NOMI = CASELLE, list(CASELLE)


# ------------------------------------------------------------------ texture

def atlante():
    im = Image.new("RGB", (N * LATO, N * LATO), (128, 128, 128))
    rng = np.random.default_rng(3)
    k = np.arange(LATO)
    for i, n in enumerate(CASELLE):
        a = np.ones((LATO, LATO, 3)) * CASELLE[n]
        a *= 1 + .07 * (rumore(LATO, LATO, 5, 40 + i)[..., None] - .5) + rng.normal(0, .012, (LATO, LATO, 1))
        if n.startswith("righe"):
            a[:, (k // 4) % 2 == 0] = {"blu": (40, 88, 160), "rosse": (196, 52, 46), "verdi": (44, 132, 90), "gialle": (238, 190, 60)}[n[6:]]
        if n.startswith("doghe") or n.startswith("legno"):
            a[:, ::6] *= .70
            a *= 1 + .16 * (rumore(LATO, LATO, 6, 90 + i).mean(0)[None, :, None] - .5)
        if n.startswith("paglia"):                   # steli che scendono, e il bordo sfrangiato di ogni mazzo
            a *= (1 + .55 * (rng.random((1, LATO, 1)) - .5)) * (1 + .22 * (rng.random((LATO, LATO, 1)) - .5))
            a[24:26] *= .72
        if n == "telo_fiori":
            for _ in range(9):
                x, y, c = rng.integers(3, 29), rng.integers(3, 29), ((240, 196, 58), (236, 234, 226), (212, 62, 122))[rng.integers(3)]
                a[(np.add.outer((k - y) ** 2, (k - x) ** 2)) < 9] = c
        if n == "telo_mare":
            a[k % 11 < 3] = (240, 236, 224); a[(k % 11 == 5)] = (240, 160, 60)
        if n == "bottiglie":
            for x in range(1, 31, 3):
                a[int(rng.integers(6, 12)):26, x:x + 2] = ((58, 110, 60), (170, 60, 40), (200, 170, 90), (90, 130, 160))[rng.integers(4)]
            a[26:29] = (150, 116, 78)
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), ((i % N) * LATO, (i // N) * LATO))
    d = ImageDraw.Draw(im)
    for i, (testo, fondo, lettere) in enumerate(INSEGNE):
        y = (N - 3 + i) * LATO
        d.rectangle((0, y, 255, y + 31), fill=fondo)
        d.rectangle((3, y + 3, 252, y + 28), outline=lettere)
        k = 24
        while True:
            c = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", k) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") else ImageFont.load_default(k)
            if d.textlength(testo, font=c) < 236:
                break
            k -= 1
        d.text((128, y + 16), testo, font=c, fill=lettere, anchor="mm")
    salva(im, "props/spiaggia")


def arenile():
    S, r = 512, random.Random(12)
    m = S / LARGO                                    # pixel al metro
    y, x = np.mgrid[0:S, 0:S].astype(float)
    alto = 2.6 * nuvole(S, S, 11, 5, 4)               # cm, più o meno: gobbe di sabbia smossa
    def buca(cx, cy, giro, lungo, largo, fondo):
        nonlocal alto
        dx, dy = (x - cx + S / 2) % S - S / 2, (y - cy + S / 2) % S - S / 2
        u, v = (dx * math.cos(giro) + dy * math.sin(giro)) / lungo, (-dx * math.sin(giro) + dy * math.cos(giro)) / largo
        d = u * u + v * v
        alto += fondo * (-np.exp(-d * 1.1) + .28 * np.exp(-(np.sqrt(d) - 1.5) ** 2 * 5))       # la buca e il suo orlo rialzato
    for _ in range(9):                               # qualcuno che passa: orme a destra e a sinistra
        px, py, g = r.uniform(0, S), r.uniform(0, S), r.uniform(0, math.tau)
        for k in range(r.randint(4, 8)):
            lato = (k % 2 * 2 - 1) * .09 * m
            buca(px + math.cos(g) * k * .62 * m - math.sin(g) * lato, py + math.sin(g) * k * .62 * m + math.cos(g) * lato, g + r.uniform(-.15, .15), .095 * m, .048 * m, r.uniform(.6, 1.3))
            g += r.uniform(-.12, .12)
    for _ in range(150):                              # orme vecchie, mezze cancellate
        buca(r.uniform(0, S), r.uniform(0, S), r.uniform(0, 6.28), r.uniform(.07, .13) * m, r.uniform(.05, .09) * m, r.uniform(.2, .7))
    luce = lambda h: (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * .7 + (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * .7
    orme = luce(alto)
    storta = nuvole(S, S, 3, 33, 4) * 9 + nuvole(S, S, 9, 43, 3) * 1.6
    fase = (y / S * 34 + x / S * 5) * math.tau / 1.0 + storta
    vento = (np.sin(fase) + .35 * np.sin(fase * 2 + 1.1)) * (.35 + 1.1 * nuvole(S, S, 5, 53, 3))
    grana = np.random.default_rng(9).normal(0, 1, (S, S)) * .75 + (nuvole(S, S, 60, 63, 3) - .5) * 7
    n = lambda a, forza: np.clip(.5 + (a - a.mean()) / a.std() * forza, 0, 1)
    salva(np.stack([n(grana, .13), n(orme, .15), n(vento, .15)], 2) * 255, "arenile")


# ------------------------------------------------------------------ ombrelloni

SPICCHI = 8


def cerchio(r, y, giro=0.0, n=SPICCHI):
    return [(r * math.sin(giro + k / n * math.tau), y, r * math.cos(giro + k / n * math.tau)) for k in range(n)]


def ombrellone(colori, sotto, inclina=0.0, r=1.05):
    """Aperto: otto spicchi, il volano che pende, il sotto in ombra. Palo di 2,2 m."""
    p = Pezzo()
    tubo(p, (0, -.35, 0), (0, 2.24, 0), .021, .019, "bianco", 5, False)
    cima, mezzo, orlo, volano = (0, 2.20, 0), cerchio(r * .56, 2.07), cerchio(r, 1.84), cerchio(r * 1.01, 1.70)
    for k in range(SPICCHI):
        j, c = (k + 1) % SPICCHI, casella(colori[k % len(colori)])
        su = lambda *q: sum(np.asarray(v, float) for v in q) * (1, 0, 1) + (0, 2.2, 0)
        m = ((c[0][0] + c[3][0]) / 2, c[1][1])
        vm = c[0][1] + (c[1][1] - c[0][1]) * .45
        p.faccia([mezzo[k], cima, mezzo[j]], [(c[0][0], vm), m, (c[3][0], vm)], su(mezzo[k], mezzo[j]))
        p.faccia([orlo[k], mezzo[k], mezzo[j], orlo[j]], [c[0], (c[0][0], vm), (c[3][0], vm), c[3]], su(orlo[k], orlo[j]))
        f = np.array(orlo[k]) + orlo[j]; f[1] = 0
        p.faccia([volano[k], orlo[k], orlo[j], volano[j]], [c[0], (c[0][0], vm), (c[3][0], vm), c[3]], f)
        p.faccia([volano[k], orlo[k], orlo[j], volano[j]], casella(sotto), -f)
        p.faccia([orlo[k], (0, 2.10, 0), orlo[j]], [casella(sotto)[q] for q in (0, 1, 3)], (0, -1, 0))
    if inclina:                                      # lo snodo: si piega da sopra 1,3 m
        a = math.radians(inclina)
        for i, v in enumerate(p.v):
            if v[1] > 1.3:
                y, z = v[1] - 1.3, v[2]
                p.v[i] = np.array((v[0], 1.3 + y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)))
                n = p.n[i]
                p.n[i] = np.array((n[0], n[1] * math.cos(a) - n[2] * math.sin(a), n[1] * math.sin(a) + n[2] * math.cos(a)))
    return p


def chiuso(colore, sotto):
    p = Pezzo()
    tubo(p, (0, -.35, 0), (0, 2.24, 0), .021, .019, "bianco", 5, False)
    tubo(p, (0, 1.12, 0), (0, 1.30, 0), .075, .10, sotto, 6, False)
    tubo(p, (0, 1.30, 0), (0, 2.18, 0), .10, .035, colore, 6)
    return p


def paglia():
    p = Pezzo()
    tubo(p, (0, -.35, 0), (0, 2.5, 0), .045, .04, "legno_scuro", 6, False)
    for r0, y0, r1, y1, c in ((.02, 2.62, .72, 2.24, "paglia"), (.55, 2.30, 1.34, 1.88, "paglia")):
        a, b, t = cerchio(r0, y0, .2, 9), cerchio(r1, y1, .2, 9), casella(c)
        for k in range(9):
            j = (k + 1) % 9
            f = np.array(b[k]) + b[j]; f[1] = 3
            p.faccia([b[k], a[k], a[j], b[j]], t, f)
    a, t = cerchio(1.32, 1.89, .2, 9), casella("paglia_scura")
    for k in range(9):
        p.faccia([a[k], (0, 2.45, 0), a[(k + 1) % 9]], [t[q] for q in (0, 1, 3)], (0, -1, 0))
    return p


# ------------------------------------------------------------------ dove ci si stende

def lettino(tela, alzato=True):
    """1,9 x 0,62 m, la testa verso terra (-z)."""
    p = Pezzo()
    for x in (-.30, .30):
        scatola(p, x - .018, x + .018, .27, .305, -.45, .95, "bianco")
        for z in (-.38, .80):
            scatola(p, x - .016, x + .016, -.08, .27, z - .016, z + .016, "bianco")
    piano = [[(-.29, .31, .95), (.29, .31, .95)], [(-.29, .285, .25), (.29, .285, .25)], [(-.29, .31, -.42), (.29, .31, -.42)]]
    testa = (.72, -.92) if alzato else (.31, -1.02)
    schiena = [[(-.29, .31, -.42), (.29, .31, -.42)], [(-.29, testa[0], testa[1]), (.29, testa[0], testa[1])]]
    for r in (piano, schiena):
        nastro(p, r, tela, (0, 1, 0))
        nastro(p, r, "ombra_chiara", (0, -1, 0))
    for x in (-.30, .30):
        tubo(p, (x, .30, -.42), (x, testa[0], testa[1]), .017, .017, "bianco", 4, False)
    return p


def sdraio(tela):
    p = Pezzo()
    for x in (-.29, .29):
        tubo(p, (x, 0, .50), (x, .98, -.42), .018, .018, "legno", 4)
        tubo(p, (x * .9, 0, -.50), (x * .9, .52, .32), .018, .018, "legno", 4)
    for y, z in ((.98, -.42), (.52, .32)):
        tubo(p, (-.29, y, z), (.29, y, z), .016, .016, "legno", 4)
    r = [[(-.25, .52, .32), (.25, .52, .32)], [(-.25, .27, .10), (.25, .27, .10)], [(-.25, .34, -.12), (.25, .34, -.12)], [(-.25, .98, -.42), (.25, .98, -.42)]]
    nastro(p, r, tela, (0, .7, .7))
    nastro(p, r, tela, (0, -.7, -.7))
    return p


def asciugamano(tela, seme):
    """Steso sulla sabbia, non proprio dritto. L'orlo è alto un dito: di più sembra un materasso."""
    p, r = Pezzo(), random.Random(seme)
    X, Z = (-.42, 0, .42), (-.85, -.3, .3, .85)
    g = [[(x + r.uniform(-.03, .03), r.uniform(.022, .042) if x == 0 and abs(z) < .8 else r.uniform(.010, .018), z + r.uniform(-.03, .03)) for x in X] for z in Z]
    nastro(p, g, tela, (0, 1, 0))
    for orlo, v in ((g[-1], (0, 0, 1)), (g[0], (0, 0, -1)), ([q[0] for q in g], (-1, 0, 0)), ([q[-1] for q in g], (1, 0, 0))):
        for a, b in zip(orlo, orlo[1:]):
            p.faccia([(a[0], -.03, a[2]), a, b, (b[0], -.03, b[2])], casella(tela), v)
    return p


def tavolino():
    p = Pezzo()
    tubo(p, (0, -.05, 0), (0, .46, 0), .025, .025, "bianco", 5, False)
    tubo(p, (0, .46, 0), (0, .49, 0), .23, .23, "bianco", 8)
    tubo(p, (.08, .49, .05), (.08, .70, .05), .03, .022, "vetro", 5)
    tubo(p, (-.09, .49, -.04), (-.09, .60, -.04), .03, .036, "arancio", 5)
    return p


# ------------------------------------------------------------------ quello che si porta da casa

def borsa_frigo():
    p = Pezzo()
    scatola(p, -.21, .21, 0, .28, -.14, .14, "blu", stringi=.01)
    scatola(p, -.22, .22, .28, .34, -.15, .15, "bianco", stringi=.02)
    for x in (-.20, .20):
        tubo(p, (x, .30, 0), (x * .85, .46, 0), .012, .012, "bianco", 4, False)
    tubo(p, (-.17, .46, 0), (.17, .46, 0), .012, .012, "bianco", 4)
    return p


def pallone():
    p, r, righe = Pezzo(), .15, 6
    for k in range(6):
        c = ("rosso", "bianco", "blu", "bianco", "giallo", "bianco")[k]
        R = [[(r * math.sin(a) * math.sin(b), r - r * math.cos(a), r * math.sin(a) * math.cos(b)) for b in (k / 6 * math.tau, (k + .5) / 6 * math.tau, (k + 1) / 6 * math.tau)]
             for a in [j / 5 * math.pi for j in range(6)]]
        nastro(p, R, c, (math.sin((k + .5) / 6 * math.tau), 0, math.cos((k + .5) / 6 * math.tau)))
    return p


def secchiello():
    p = Pezzo()
    tubo(p, (0, 0, 0), (0, .19, 0), .07, .10, "rosso", 7)
    tubo(p, (.22, .02, .05), (.42, .03, .16), .012, .012, "giallo", 4)
    scatola(p, .40, .50, .01, .04, .13, .23, "giallo")
    for x, z in ((-.35, .1), (-.15, .42), (.2, .5)):  # il castello
        tubo(p, (x, 0, z), (x, .17, z), .10, .07, "crema", 7)
    return p


def materassino(tela):
    p = Pezzo()
    for k in range(5):
        x = -.28 + k * .14
        barche.budello(p, [(x, .08, -.72), (x, .09, 0), (x, .08, .9)], [.07, .075, .07], tela if k % 2 else "bianco", 5)
    barche.budello(p, [(-.33, .13, -.80), (0, .15, -.82), (.33, .13, -.80)], [.09, .11, .09], tela, 6)
    return p


# ------------------------------------------------------------------ il lido

def cabina(doghe):
    """Cabina di legno 1,3 x 1,3 m a doghe, porta verso il mare."""
    p, x = Pezzo(), .65
    scatola(p, -x - .06, x + .06, -.3, .12, -x - .06, x + .06, "legno_grigio")
    scatola(p, -x, x, .12, 2.15, -x, x, doghe)
    c, d = casella("doghe_bianche"), casella(doghe)
    for s in (-1, 1):                                # tetto a due falde, i timpani e l'orlo
        p.faccia([(s * (x + .14), 2.08, -x - .14), (0, 2.62, -x - .14), (0, 2.62, x + .14), (s * (x + .14), 2.08, x + .14)], c, (s, 1, 0))
        p.faccia([(s * (x + .14), 2.05, -x - .14), (0, 2.58, -x - .14), (0, 2.58, x + .14), (s * (x + .14), 2.05, x + .14)], c, (-s, -1, 0))
        p.faccia([(-x, 2.15, s * x), (0, 2.60, s * x), (x, 2.15, s * x)], [d[0], d[1], d[3]], (0, 0, s))
    p.faccia([(-.36, .14, x + .012), (-.36, 1.98, x + .012), (.36, 1.98, x + .012), (.36, .14, x + .012)], casella("doghe_bianche"), (0, 0, 1))
    scatola(p, .24, .29, 1.02, 1.08, x + .01, x + .06, "nero")
    for y in (.14, 1.98):
        scatola(p, -.40, .40, y - .03, y + .03, x, x + .03, doghe)
    return p, [(0, 1.2, 0, 1.42, 2.7, 1.42)]


def chiosco(k):
    """Bar di legno 5,6 x 3,4 m su una pedana di 7 x 6: banco aperto verso il mare, tettoia di cannizzo, insegna sul tetto."""
    p = Pezzo()
    scatola(p, -3.5, 3.5, -1.1, .16, -2.0, 4.0, "legno_grigio")
    x, z0, z1 = 2.8, -1.7, 1.3
    scatola(p, -x, x, .16, 1.10, z1 - .55, z1, "doghe_bianche", "legno")      # il banco
    scatola(p, -x, x, .16, 2.75, z0, z0 + .12, "doghe_bianche")               # il retro
    for s in (-1, 1):
        a, b = sorted((s * x, s * (x - .12)))
        scatola(p, a, b, .16, 2.75, z0 + .12, z1, "doghe_bianche")
    p.faccia([(-x + .13, 1.0, z0 + .14), (-x + .13, 2.3, z0 + .14), (.4, 2.3, z0 + .14), (.4, 1.0, z0 + .14)], casella("bottiglie"), (0, 0, 1))
    p.faccia([(.4, 1.0, z0 + .14), (.4, 2.3, z0 + .14), (x - .13, 2.3, z0 + .14), (x - .13, 1.0, z0 + .14)], casella("bottiglie"), (0, 0, 1))
    scatola(p, .9, 1.7, 1.10, 1.52, z1 - .5, z1 - .1, "metallo", "nero")      # la macchina del caffè
    scatola(p, -2.4, -1.5, 1.10, 1.40, z1 - .48, z1 - .06, "vetro", "metallo")   # la vetrinetta dei rustici
    scatola(p, -x - .3, x + .3, 2.75, 2.87, z0 - .25, z1 + .25, "legno", "paglia")
    for px in (-3.3, 0, 3.3):                        # la tettoia davanti
        tubo(p, (px, .16, 3.8), (px, 2.55, 3.8), .05, .05, "legno_scuro", 6, False)
    c, f = casella("paglia"), casella("paglia_scura")
    for i in range(4):
        a, b = -3.6 + i * 1.8, -3.6 + (i + 1) * 1.8
        p.faccia([(a, 2.55, 4.1), (a, 2.76, z1 + .2), (b, 2.76, z1 + .2), (b, 2.55, 4.1)], c, (0, 1, 0))
        p.faccia([(a, 2.50, 4.1), (a, 2.70, z1 + .2), (b, 2.70, z1 + .2), (b, 2.50, 4.1)], f, (0, -1, 0))
        p.faccia([(a, 2.38, 4.1), (a, 2.56, 4.1), (b, 2.56, 4.1), (b, 2.38, 4.1)], c, (0, 0, 1))
    y0, y1 = 1 - ((N - 3 + k + 1) * LATO - .6) / 256, 1 - ((N - 3 + k) * LATO + .6) / 256
    scatola(p, -2.5, 2.5, 2.95, 3.60, z1 + .02, z1 + .10, "legno_scuro")
    p.faccia([(-2.46, 2.98, z1 + .11), (-2.46, 3.57, z1 + .11), (2.46, 3.57, z1 + .11), (2.46, 2.98, z1 + .11)], [(.998, y0), (.998, y1), (.002, y1), (.002, y0)], (0, 0, 1))
    p.faccia([(2.46, 2.98, z1 + .01), (2.46, 3.57, z1 + .01), (-2.46, 3.57, z1 + .01), (-2.46, 2.98, z1 + .01)], [(.998, y0), (.998, y1), (.002, y1), (.002, y0)], (0, 0, -1))
    for px in (-2.0, 2.0):
        scatola(p, px - .04, px + .04, 2.85, 2.97, z1 + .02, z1 + .10, "legno_scuro")
    for px in (-1.7, -.5, 1.1, 2.1):                 # gli sgabelli
        tubo(p, (px, .16, z1 + .55), (px, .86, z1 + .55), .03, .03, "metallo", 5, False)
        tubo(p, (px, .86, z1 + .55), (px, .92, z1 + .55), .17, .17, "legno", 7)
    return p, [(0, -.47, 1.0, 7.0, 1.26, 6.0), (0, 1.5, -.2, 5.6, 2.7, 3.0), (-3.3, 1.35, 3.8, .12, 2.4, .12), (0, 1.35, 3.8, .12, 2.4, .12), (3.3, 1.35, 3.8, .12, 2.4, .12)]


def torretta():
    """Il bagnino sta a 1,8 m: sedia con la tettoia rossa, scaletta dietro."""
    p = Pezzo()
    for x in (-1, 1):
        for z in (-1, 1):
            tubo(p, (x * .62, -.3, z * .62), (x * .45, 1.8 if z > 0 else 3.3, z * .45), .035, .035, "bianco", 5, False)
        tubo(p, (x * .45, 1.8, .45), (x * .45, 3.3, .45), .03, .03, "bianco", 5, False)
        tubo(p, (x * .57, .5, -.57), (x * .47, 1.6, .47), .02, .02, "bianco", 4, False)
        scatola(p, x * .45 - .03, x * .45 + .03, 2.38, 2.43, -.45, .45, "legno")
    scatola(p, -.55, .55, 1.78, 1.84, -.55, .60, "legno", sotto=True)
    scatola(p, -.30, .30, 1.84, 2.18, -.38, .15, "rosso")
    scatola(p, -.30, .30, 2.18, 2.75, -.40, -.34, "rosso")
    scatola(p, -.62, .62, 3.30, 3.36, -.62, .70, "rosso", sotto=True)
    p.faccia([(-.45, 1.95, .463), (-.45, 2.38, .463), (.45, 2.38, .463), (.45, 1.95, .463)], casella("rosso"), (0, 0, 1))
    p.faccia([(-.45, 1.95, .46), (-.45, 2.38, .46), (.45, 2.38, .46), (.45, 1.95, .46)], casella("ombra_rossa"), (0, 0, -1))
    for k in range(5):
        y = .25 + k * .33
        q = .62 - .17 * (y + .3) / 2.1
        tubo(p, (-q, y, -q - .02), (q, y, -q - .02), .018, .018, "bianco", 4, False)
    return p, [(0, .8, 0, 1.3, 2.1, 1.3), (0, 3.33, 0, 1.3, .1, 1.3)]


def pattino():
    """Il pattino di salvataggio: due scafi lunghi 4 m, due panche, i remi."""
    p = Pezzo()
    for x in (-.52, .52):
        barche.budello(p, [(x, .30, -2.0), (x, .20, -1.5), (x, .18, 0), (x, .20, 1.4), (x, .42, 2.1)], [.05, .15, .17, .15, .03], "rosso", 6)
    for z in (-.7, .35):
        scatola(p, -.66, .66, .36, .42, z - .14, z + .14, "bianco", sotto=True)
    for x in (-.52, .52):
        scatola(p, x - .03, x + .03, .34, .62, -.05, .01, "metallo")
        tubo(p, (x, .58, -.02), (x * .75, .50, 1.5), .02, .02, "legno", 4)
        scatola(p, x * .75 - .07, x * .75 + .07, .48, .51, 1.45, 1.85, "legno", sotto=True)
    return p, [(0, .25, 0, 1.4, .5, 4.0)]


def pedalo(colore):
    p = Pezzo()
    for x in (-.55, .55):
        barche.budello(p, [(x, .34, -1.45), (x, .24, -1.1), (x, .24, .9), (x, .46, 1.6)], [.10, .22, .23, .08], colore, 7)
    scatola(p, -.62, .62, .40, .50, -1.2, .9, "bianco", stringi=.03)
    for x in (-.32, .32):
        scatola(p, x - .24, x + .24, .50, .68, -.75, -.25, colore)
        scatola(p, x - .24, x + .24, .68, 1.12, -.85, -.73, colore)
        tubo(p, (x - .12, .72, .45), (x + .12, .72, .45), .05, .05, "nero", 5)
    scatola(p, -.10, .10, .50, .84, .10, .70, "bianco", stringi=.02)
    return p, [(0, .5, 0, 1.6, 1.0, 3.0)]


def passerella(k):
    """Due metri di camminamento di doghe, larghe 1,3 m: si mettono in fila e seguono la sabbia."""
    p, r = Pezzo(), random.Random(70 + k)
    for i in range(10):
        z, g = -.9 + i * .2, r.uniform(-.012, .012)
        y = .055 + r.uniform(-.006, .006)
        t = casella("legno_grigio")
        u = r.uniform(0, .5)
        a = [(-.65, y, z - .085 + g), (-.65, y, z + .085 + g), (.65, y, z + .085 - g), (.65, y, z - .085 - g)]
        u0, u1 = t[0][0] + (t[3][0] - t[0][0]) * u, t[0][0] + (t[3][0] - t[0][0]) * (u + .18)
        c = [(u0, t[0][1]), (u1, t[0][1]), (u1, t[1][1]), (u0, t[1][1])]
        p.faccia(a, c, (0, 1, 0))
        for zz, v in ((a[0][2], -1), (a[1][2], 1)):
            p.faccia([(-.65, -.02, zz), (-.65, y, zz), (.65, y, zz), (.65, -.02, zz)], c, (0, 0, v))
    return p


def staccionata(k):
    """Due metri di paletti e corda che tengono la gente fuori dalla duna, lungo x."""
    p, r = Pezzo(), random.Random(90 + k)
    P = [(x, .95 + r.uniform(-.06, .06), r.uniform(-.03, .03)) for x in (-1, 0, 1)]
    for x, y, z in P[:2]:
        tubo(p, (x, -.4, z), (x + r.uniform(-.04, .04), y, z), .045, .04, "legno_grigio", 5)
    for h in (.42, .84):
        for a, b in zip(P, P[1:]):
            m = ((a[0] + b[0]) / 2, h - .08, (a[2] + b[2]) / 2)
            tubo(p, (a[0], h, a[2]), m, .013, .013, "corda", 4, False)
            tubo(p, m, (b[0], h, b[2]), .013, .013, "corda", 4, False)
    return p


def cestino():
    p = Pezzo()
    tubo(p, (0, -.1, 0), (0, .85, 0), .20, .24, "verde", 8, False)
    tubo(p, (0, .85, 0), (0, .87, 0), .25, .25, "ombra_verde", 8)
    return p


def boa(colore):
    p = Pezzo()
    barche.budello(p, [(0, -.22, .001), (0, -.05, 0), (0, .12, 0), (0, .24, .001)], [.06, .20, .18, .05], colore, 7)
    return p


def erba(k):
    """Ammofila: un ciuffo di foglie lunghe e piegate dal vento."""
    p, r = Pezzo(), random.Random(40 + k)
    for _ in range(17):
        g, h, q = r.uniform(0, math.tau), r.uniform(.45, .95), r.uniform(0, .16)
        d, w = np.array((math.sin(g), 0, math.cos(g))), .022
        t = np.array((d[2], 0, -d[0])) * w
        b, f = d * q, np.array((.16, 0, .10))
        m, c = b + d * h * .22 + f * h * .4 + (0, h * .62, 0), b + d * h * .55 + f * h * 1.3 + (0, h * .92, 0)
        e = casella("erba")
        for v in (d + (0, .6, 0), -d - (0, -.6, 0)):
            p.faccia([b - t, m - t * .8, m + t * .8, b + t], e, v, (0, 1, 0))
            p.faccia([m - t * .8, c, m + t * .8], [e[0], e[1], e[3]], v, (0, 1, 0))
    return p


def main():
    arenile()
    atlante()
    def fai(nome, p, scatole=(), luci=()):
        barche.scrivi("spiaggia_" + nome, p, scatole, "props/spiaggia", luci, "deco_spiaggia")
    for n, colori, sotto in (("blu", ("blu", "bianco"), "ombra_blu"), ("giallo", ("giallo",), "ombra_calda"), ("verde", ("verde", "bianco"), "ombra_verde")):
        fai("lido_" + n, ombrellone(colori, sotto))
        fai("lido_chiuso_" + n, chiuso(colori[0], sotto))
    fai("lido_paglia", paglia())
    for k, (colori, sotto) in enumerate(((("rosso", "giallo"), "ombra_rossa"), (("celeste", "bianco"), "ombra_blu"), (("fucsia",), "ombra_rossa"), (("blu",), "ombra_blu"),
                                         (("rosso", "arancio", "giallo", "verde", "turchese", "blu", "viola", "fucsia"), "ombra_chiara"), (("arancio", "bianco"), "ombra_calda")), 1):
        fai(f"ombrellone_{k}", ombrellone(colori, sotto, (0, 14, -10, 18, 0, 8)[k - 1], (1.0, .9, .85, 1.0, 1.1, .95)[k - 1]))
    for n, tela in (("blu", "blu"), ("giallo", "bianco"), ("verde", "righe_verdi"), ("paglia", "crema")):
        fai(f"lettino_{n}_1", lettino(tela))
        fai(f"lettino_{n}_2", lettino(tela, False))
    for k, tela in enumerate(("righe_blu", "righe_rosse", "righe_gialle"), 1):
        fai(f"sdraio_{k}", sdraio(tela))
    for k, tela in enumerate(("righe_rosse", "telo_mare", "telo_fiori", "giallo", "righe_blu", "fucsia"), 1):
        fai(f"telo_{k}", asciugamano(tela, k))
    fai("tavolino", tavolino())
    fai("borsa_frigo", borsa_frigo())
    fai("pallone", pallone())
    fai("secchiello", secchiello())
    fai("materassino_1", materassino("celeste"))
    fai("materassino_2", materassino("fucsia"))
    for n, d in (("blu", "doghe_blu"), ("giallo", "doghe_gialle"), ("verde", "doghe_verdi"), ("paglia", "doghe_bianche")):
        fai("cabina_" + n, *cabina(d))
    for k in range(3):
        fai(f"chiosco_{k + 1}", *chiosco(k), luci=(0, 2.4, 2.6))
    fai("torretta", *torretta())
    fai("pattino", *pattino())
    fai("pedalo_1", *pedalo("giallo"))
    fai("pedalo_2", *pedalo("celeste"))
    for k in (1, 2):
        fai(f"passerella_{k}", passerella(k))
        fai(f"staccionata_{k}", staccionata(k))
        fai(f"erba_{k}", erba(k))
    fai("cestino", cestino())
    fai("boa_1", boa("arancio"))
    fai("boa_2", boa("bianco"))


if __name__ == "__main__":
    main()
