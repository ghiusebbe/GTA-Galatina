#!/usr/bin/env python3
"""
Il confine della mappa: quello che chiude le strade e i campi oltre cui non si va. Li posa Scripts/World/Confine.cs.

    python3 Tools/modelli/confine.py          (numpy e pillow, senza Blender)

  Props/cfn_cartellone.json     il cartello dei lavori che non finiscono mai: ruggine, date cancellate e riscritte a mano
  Props/cfn_transenna.json, cfn_chiusa.json   cavalletto a strisce; lo stesso con "strada chiusa" e il divieto
  Props/cfn_pannello.json       recinzione da cantiere: telaio di rete alto 2 m, rete arancione, piedi di cemento
  Props/cfn_ghiaia.json, cfn_tubi.json, cfn_baracca.json   il cantiere abbandonato che si vede dietro
  Props/cfn_cabina.json         cabina elettrica dei campi di pannelli
  Props/cfn_targa_privata.json, _solare, _canale   cartelli piccoli da appendere a reti e muri
  Textures/props/cfn_cartelli.png   tutte le scritte

Assi come nel gioco: x a destra, y in alto con lo zero a terra, z verso fuori dalla mappa: il giocatore sta dalla parte di -z.
"""
import math
import os
import random
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from campagna_arredi import TEX, V, Modello

CARATTERI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "caratteri")
LARGO, ALTO = 512, 256
ZONE = {"cartellone": (0, 0, 300, 225), "strisce": (0, 228, 300, 254), "chiusa": (304, 0, 510, 52), "divieto": (304, 56, 368, 120), "scossa": (372, 56, 436, 120),
        "torno": (440, 56, 510, 90), "privata": (304, 124, 406, 192), "solare": (408, 124, 510, 192), "canale": (304, 194, 406, 254), "ruggine": (440, 94, 510, 120), "grata": (408, 194, 510, 254)}
NERO, ROSSO, GIALLO, BIANCO = (30, 29, 28), (176, 38, 30), (222, 186, 74), (228, 224, 210)


def texture():
    K = 4
    im = Image.new("RGB", (LARGO * K, ALTO * K), (120, 74, 48))
    d = ImageDraw.Draw(im)
    f = lambda nome, corpo: ImageFont.truetype(os.path.join(CARATTERI, nome + ".ttf"), int(corpo * K))

    def zona(n, fondo, bordo=None, spesso=3):
        x0, y0, x1, y1 = (v * K for v in ZONE[n])
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=fondo)
        if bordo:
            d.rectangle((x0 + 2 * K, y0 + 2 * K, x1 - 2 * K, y1 - 2 * K), outline=bordo, width=spesso * K)
        return x0, y0, x1, y1

    def riga(x, y, testo, font, colore=NERO, ancora="mm"):
        d.text((x, y), testo, font=font, fill=colore, anchor=ancora)

    # ---- il cartellone: nomi inventati; pacenzia = pazienza, crai = domani
    x0, y0, x1, y1 = zona("cartellone", GIALLO, NERO, 2)
    cx = (x0 + x1) / 2
    d.rectangle((x0 + 5 * K, y0 + 5 * K, x1 - 5 * K, y0 + 58 * K), fill=NERO)
    riga(cx, y0 + 20 * K, "LAVORI IN CORSO", f("ArchivoBlack", 25), GIALLO)
    riga(cx, y0 + 44 * K, "SISTEMAZIONE STRADA LITORANEA", f("Oswald", 16), BIANCO)
    o = f("Oswald", 17)
    for i, (a, b) in enumerate((("Impresa:", "PACENZIA & FIGLI"), ("Dir. lavori:", "geom. CRAI"), ("Inizio lavori:", "14/09/2003"))):
        riga(x0 + 14 * K, y0 + (75 + 23 * i) * K, a, o, ancora="lm")
        riga(x0 + 112 * K, y0 + (75 + 23 * i) * K, b, o, ancora="lm")
    riga(x0 + 14 * K, y0 + 150 * K, "FINE LAVORI:", f("ArchivoBlack", 17), ROSSO, "lm")
    p = f("CaveatBrush", 27)
    for x, y, t, col, tagliata in ((164, 150, "30/06/2004", NERO, True), (24, 178, "2009", ROSSO, True), (84, 180, "2014", ROSSO, True), (144, 177, "2019", ROSSO, True), (204, 180, "crai", ROSSO, False)):
        font = o if t.startswith("30") else f("CaveatBrush", 38) if t == "crai" else p
        riga(x0 + x * K, y0 + y * K, t, font, col, "lm")
        if tagliata:
            l = d.textlength(t, font=font)
            d.line((x0 + x * K - 3 * K, y0 + (y + 3) * K, x0 + x * K + l + 3 * K, y0 + (y - 3) * K), fill=ROSSO, width=2 * K)
    riga(cx, y0 + 209 * K, "CI SCUSIAMO PER IL DISAGIO", f("Oswald", 14))

    # ---- strisce, strada chiusa, divieto, scossa
    x0, y0, x1, y1 = zona("strisce", BIANCO)
    for i in range(-1, 12):
        a = x0 + i * 28 * K
        d.polygon([(a, y1), (a + 14 * K, y1), (a + 28 * K, y0), (a + 14 * K, y0)], fill=ROSSO)
    x0, y0, x1, y1 = zona("chiusa", GIALLO, NERO, 2)
    riga((x0 + x1) / 2, (y0 + y1) / 2, "STRADA CHIUSA", f("Oswald", 30))
    x0, y0, x1, y1 = zona("divieto", (120, 122, 120))
    d.ellipse((x0 + K, y0 + K, x1 - K, y1 - K), fill=ROSSO)
    d.ellipse((x0 + 11 * K, y0 + 11 * K, x1 - 11 * K, y1 - 11 * K), fill=BIANCO)
    x0, y0, x1, y1 = zona("scossa", (196, 190, 176))
    d.polygon([((x0 + x1) / 2, y0 + 5 * K), (x1 - 3 * K, y1 - 8 * K), (x0 + 3 * K, y1 - 8 * K)], fill=GIALLO, outline=NERO, width=3 * K)
    c = (x0 + x1) / 2
    d.polygon([(c + 3 * K, y0 + 20 * K), (c - 7 * K, y0 + 38 * K), (c - K, y0 + 38 * K), (c - 4 * K, y0 + 51 * K), (c + 8 * K, y0 + 33 * K), (c + K, y0 + 33 * K), (c + 6 * K, y0 + 20 * K)], fill=NERO)
    x0, y0, x1, y1 = zona("torno", BIANCO)
    riga((x0 + x1) / 2, (y0 + y1) / 2, "torno subito", f("CaveatBrush", 15), (40, 52, 110))

    # ---- targhe
    def targa(n, fondo, colore, righe):
        x0, y0, x1, y1 = zona(n, fondo, colore, 2)
        passo = (y1 - y0) / (len(righe) + .5)
        for i, (t, corpo) in enumerate(righe):
            riga((x0 + x1) / 2, y0 + passo * (i + .75), t, f("Oswald", corpo), colore)
    targa("privata", BIANCO, ROSSO, (("PROPRIETÀ", 21), ("PRIVATA", 21), ("divieto di accesso", 12)))
    targa("solare", GIALLO, NERO, (("IMPIANTO", 17), ("FOTOVOLTAICO", 17), ("pericolo di scossa", 12)))
    targa("canale", (60, 88, 134), BIANCO, (("CANALE", 20), ("acqua profonda", 13)))
    x0, y0, x1, y1 = zona("grata", (74, 104, 86))
    for y in range(y0, y1, 5 * K):
        d.rectangle((x0, y, x1, y + 2 * K), fill=(44, 64, 54))

    a = np.asarray(im.resize((LARGO, ALTO), Image.LANCZOS)).astype(float)
    rng = np.random.default_rng(4)
    nuvole = lambda n, s: np.asarray(Image.fromarray((rng.random((max(2, n * ALTO // LARGO), n)) * 255).astype("u1")).resize((LARGO, ALTO), Image.BICUBIC), float) / 255 * s
    macchie = nuvole(12, .5) + nuvole(34, .3) + nuvole(110, .2)
    y, x = np.mgrid[0:ALTO, 0:LARGO]
    ruggine = np.stack([118 + 40 * macchie, 66 + 30 * macchie, 38 + 22 * macchie], -1)
    m = np.zeros((ALTO, LARGO))
    for n, quanta in (("cartellone", 1.), ("strisce", .55), ("chiusa", .7), ("divieto", .5), ("privata", .8), ("solare", .45), ("canale", .7), ("scossa", .2), ("grata", .3)):
        x0, y0, x1, y1 = ZONE[n]
        q = np.minimum(np.minimum(x - x0, x1 - 1 - x), np.minimum(y - y0, y1 - 1 - y)).astype(float)      # dal bordo del pezzo
        dentro = q >= 0
        largo = max(4., (y1 - y0) * .10)
        k = np.clip((1 - q / largo), 0, 1) * .75 + np.clip((macchie - .60) * 5, 0, 1) * .55
        m = np.where(dentro, np.clip(k * quanta * (.5 + macchie), 0, .92), m)
    # colature sotto i bulloni e qualche buco di pallini da caccia
    col = Image.new("L", (LARGO, ALTO), 0)
    dc = ImageDraw.Draw(col)
    R = random.Random(9)
    for bx in (18, 150, 281):
        for k in range(5):
            dc.line((bx + R.uniform(-4, 4), 8, bx + R.uniform(-5, 5), 8 + R.uniform(20, 80)), fill=R.randrange(70, 150), width=R.choice((1, 2, 3)))
    for _ in range(9):
        bx, by = R.gauss(232, 20), R.gauss(104, 16)
        dc.ellipse((bx - 3, by - 3, bx + 3, by + 3), fill=235)
    m = np.maximum(m, np.asarray(col.filter(ImageFilter.GaussianBlur(.9)), float) / 255)
    a = a * (1 - m[..., None]) + ruggine * m[..., None]
    x0, y0, x1, y1 = ZONE["ruggine"]
    a[y0:y1, x0:x1] = ruggine[y0:y1, x0:x1]
    a *= (.93 + .10 * nuvole(50, 1.))[..., None]                                    # polvere
    Image.fromarray(np.clip(a, 0, 255).astype("u1")).save(os.path.join(TEX, "cfn_cartelli.png"), optimize=True)
    meta = os.path.join(TEX, "cfn_cartelli.png.meta")
    if not os.path.exists(meta):
        s = open(os.path.join(TEX, "corteccia_ulivo.png.meta"), encoding="utf-8").read()
        guid = "%032x" % random.Random("confine cartelli").getrandbits(128)
        open(meta, "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, s, count=1))


def uv(n, m=.7):
    x0, y0, x1, y1 = ZONE[n]
    a, b, c, e = (x0 + m) / LARGO, (x1 - m) / LARGO, 1 - (y1 - m) / ALTO, 1 - (y0 + m) / ALTO
    return [(a, c), (a, e), (b, e), (b, c)]


def scritte(m):
    return m.materiale("deco_cfn_cartelli", tex="props/cfn_cartelli")


def cartello(m, n, x, y, z, w, h, dietro=True):
    """Pannello scritto rivolto verso chi gioca (-z), con il retro arrugginito."""
    s = scritte(m)
    q = [V(x - w / 2, y, z), V(x - w / 2, y + h, z), V(x + w / 2, y + h, z), V(x + w / 2, y, z)]
    m.quad(s, *q, fuori=V(0, 0, -1), uv=uv(n))
    if dietro:
        m.quad(s, *[p + V(0, 0, .02) for p in q], fuori=V(0, 0, 1), uv=uv("ruggine"))


def ferro(m):
    return m.materiale("deco_cfn_ferro", (122, 78, 54))


def inclina(m, indietro, storto):
    """Il pezzo pende: gradi all'indietro e di lato."""
    a, b = math.radians(indietro), math.radians(storto)
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    for P in m.parti.values():
        P["v"] = [R @ np.asarray(v, float) for v in P["v"]]
        P["n"] = [R @ np.asarray(v, float) for v in P["n"]]


def cartellone():
    m = Modello("cfn_cartellone")
    for x in (-1.05, 1.05):
        m.scatola(ferro(m), V(x, -.6, .06), (.09, 3.95, .09))
        m.tubo(ferro(m), V(x, 1.7, .1), V(x, -.1, 1.1), .03, lati=5, tappo=False)
    cartello(m, "cartellone", 0, 1.45, 0, 2.5, 1.875)
    m.urto(-1.05, 1.2, .1, .3, 2.6, .3); m.urto(1.05, 1.2, .1, .3, 2.6, .3)
    inclina(m, 4, -3)
    return m.salva()


def cavalletto(m, mezzo):
    """Due gambe ad A e due tavole a strisce sui due lati."""
    f = ferro(m)
    for x in (-mezzo + .12, mezzo - .12):
        for s in (-1, 1):
            m.tubo(f, V(x, -.05, s * .34), V(x, 1.12, s * .03), .022, lati=5, tappo=False)
        m.scatola(m.materiale("deco_cfn_lampada", (236, 160, 40)), V(x, 1.12, 0), (.16, .17, .09))
    for y, h in ((.84, .26), (.42, .20)):
        for s in (-1, 1):
            z = s * (.34 - (y + h / 2) / 1.17 * .31 + .03)
            q = [V(-mezzo, y, z), V(-mezzo, y + h, z), V(mezzo, y + h, z), V(mezzo, y, z)]
            m.quad(scritte(m), *q, fuori=V(0, 0, s), uv=uv("strisce"), doppio=True)
    m.urto(0, .55, 0, 2 * mezzo, 1.1, .6)


def transenne():
    m = Modello("cfn_transenna"); cavalletto(m, 1.2); t = m.salva()
    m = Modello("cfn_chiusa"); cavalletto(m, 1.2)
    f = ferro(m)
    m.scatola(f, V(0, 0, 0), (.06, 2.35, .05))
    cartello(m, "chiusa", 0, 1.22, -.05, 1.6, .40)
    s, g = scritte(m), [(math.cos(k / 20 * math.tau), math.sin(k / 20 * math.tau)) for k in range(20)]
    x0, y0, x1, y1 = ZONE["divieto"]
    cu, cv, ru, rv = (x0 + x1) / 2 / LARGO, 1 - (y0 + y1) / 2 / ALTO, 30.5 / LARGO, 30.5 / ALTO
    c, r = V(0, 2.02, -.05), .32
    for k in range(20):
        (a, b), (e, h) = g[k], g[(k + 1) % 20]
        for z, n in ((0, -1), (.02, 1)):
            punti = [c + V(0, 0, z), c + V(a * r, b * r, z), c + V(e * r, h * r, z)]
            coord = [(cu, cv), (cu + a * ru, cv + b * rv), (cu + e * ru, cv + h * rv)] if n < 0 else [uv("ruggine")[i] for i in (0, 1, 2)]
            m.tri(s, punti, [V(0, 0, n)] * 3, coord)
    return t + m.salva()


def pannello():
    """3,4 m di recinzione da cantiere: i pannelli si mettono in fila lungo x."""
    m = Modello("cfn_pannello")
    z = m.materiale("deco_cfn_zinco", (150, 152, 148))
    rete = m.materiale("deco_cfn_rete", (196, 198, 194), "rete", True)
    plastica = m.materiale("deco_cfn_rete_arancio", (240, 112, 44), "rete", True)
    L, H = 1.68, 2.02
    for x in (-L, 0, L):
        m.tubo(z, V(x, .04, 0), V(x, H, 0), .021, lati=5)
    for y in (.16, H - .03):
        m.tubo(z, V(-L, y, 0), V(L, y, 0), .017, lati=4, tappo=False)
    m.quad(rete, V(-L, .16, 0), V(-L, H, 0), V(L, H, 0), V(L, .16, 0), fuori=V(0, 0, -1), uv=[(0, 0), (0, 5), (9, 5), (9, 0)], doppio=True)
    # la rete di plastica, legata male: fa la pancia fra un palo e l'altro
    n = 8
    alto = lambda t: 1.18 - .10 * math.sin(t * math.pi * 2) ** 2 - .16 * t
    for i in range(n):
        a, b = i / n, (i + 1) / n
        P = lambda t, y: V(-L + 2 * L * t, y, -.05 - .04 * math.sin(t * math.pi * 2) ** 2)
        m.quad(plastica, P(a, .12), P(a, alto(a)), P(b, alto(b)), P(b, .12), fuori=V(0, 0, -1), uv=[(a * 12, 0), (a * 12, 4), (b * 12, 4), (b * 12, 0)], doppio=True)
    c = m.materiale("deco_cfn_cemento", (184, 178, 166), "cemento")
    for x in (-L, L):
        m.scatola(c, V(x, -.03, 0), (.24, .16, .72))
    return m.salva()


def ghiaia():
    m = Modello("cfn_ghiaia", 5)
    g = m.materiale("cfn_ghiaia", (178, 168, 150), "pietrisco")
    e = m.materiale("cmp_erba_secca_foglie", (1, 1, 1), "props/cmp_erba_secca", True)
    v = m.materiale("cmp_erba_foglie", (1, 1, 1), "props/cmp_erba", True)
    N, giri = 16, [(1.0, -.15), (.80, .42), (.55, .98), (.28, 1.42), (.0, 1.62)]
    P = [[V((q * 2.7 + (.0 if q == 0 else m.rng.uniform(-.18, .18))) * math.cos(k / N * math.tau), y + (m.rng.uniform(-.09, .09) if y > 0 else 0),
            (q * 2.1 + (.0 if q == 0 else m.rng.uniform(-.18, .18))) * math.sin(k / N * math.tau)) for k in range(N)] for q, y in giri]
    for j in range(len(giri) - 1):
        for k in range(N):
            a, b, c, d = P[j][k], P[j + 1][k], P[j + 1][(k + 1) % N], P[j][(k + 1) % N]
            su = lambda p: V(p[0] * .5, 1.1, p[2] * .6) / np.linalg.norm(V(p[0] * .5, 1.1, p[2] * .6))
            u = lambda p: (p[0] * .3, p[2] * .3 + p[1] * .2)
            for t in ((a, b, c), (a, c, d)):
                if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-4:
                    m.tri(g, list(t), [su(p) for p in t], [u(p) for p in t])
    for i in range(26):                                                             # ci è cresciuta l'erba
        a, q = m.rng.uniform(0, math.tau), m.rng.uniform(.25, .95)
        y = float(np.interp(q, [r for r, _ in giri][::-1], [h for _, h in giri][::-1]))
        c, w, h, k = V(q * 2.6 * math.cos(a), y - .08, q * 2.0 * math.sin(a)), m.rng.uniform(.35, .6), m.rng.uniform(.35, .65), m.rng.uniform(0, math.pi)
        for z in (k, k + math.pi / 2):
            u = V(math.cos(z), 0, math.sin(z)) * w
            m.quad(e if i % 3 else v, c - u, c - u + V(0, h, 0), c + u + V(0, h, 0), c + u, normale=V(0, 1, 0), uv=[(0, 0), (0, 1), (1, 1), (1, 0)], doppio=True)
    m.urto(0, .6, 0, 3.6, 1.5, 2.8)
    return m.salva()


def tubi():
    m = Modello("cfn_tubi", 2)
    c, b = m.materiale("cfn_cemento", (184, 178, 166), "cemento"), m.materiale("cfn_buio", (44, 42, 40))
    r = .5
    for i, (x, y) in enumerate(((-1.02, r), (0, r), (1.02, r), (-.51, r * 2.74), (.51, r * 2.74))):
        z = m.rng.uniform(-.15, .15)
        m.tubo(c, V(x, y, z - 1.2), V(x, y, z + 1.2), r, lati=14, tappo=False, uv_h=.5)
        for s in (-1, 1):                                                           # la corona e il buco
            for k in range(14):
                A, B = (V(math.cos(t), math.sin(t), 0) for t in (k / 14 * math.tau, (k + 1) / 14 * math.tau))
                o = V(x, y, z + s * 1.2)
                m.quad(c, o + A * r * .8, o + A * r, o + B * r, o + B * r * .8, fuori=V(0, 0, s))
                m.tri(b, [o - V(0, 0, s * .05), o + A * r * .8, o + B * r * .8], [V(0, 0, s)] * 3, [(0, 0)] * 3)
    m.urto(0, .9, 0, 3.1, 1.9, 2.5)
    return m.salva()


def baracca():
    m = Modello("cfn_baracca")
    l = m.materiale("cfn_lamiera", (132, 158, 172), "props/aer_lamiera")
    f = m.materiale("cfn_telaio", (122, 78, 54))
    m.scatola(l, V(0, .22, 0), (4.8, 2.3, 2.3), scala=.5)
    m.scatola(f, V(0, 2.5, 0), (5.0, .12, 2.5), sotto=True)
    for x in (-2.4, 2.4):
        for z in (-1.15, 1.15):
            m.scatola(f, V(x, -.3, z), (.12, 2.85, .12))
    d, b = m.materiale("deco_cfn_porta", (196, 194, 184)), m.materiale("deco_cfn_buio", (40, 44, 48))
    m.scatola(d, V(1.2, .3, -1.16), (.86, 1.98, .05)); m.scatola(f, V(1.2, .1, -1.55), (1.1, .16, .7))
    m.scatola(b, V(-.9, 1.15, -1.16), (1.2, .85, .05))
    for x in np.linspace(-1.4, -.4, 7):
        m.scatola(ferro(m), V(x, 1.12, -1.21), (.025, .91, .025))
    cartello(m, "torno", 1.2, 1.55, -1.20, .46, .22, False)
    m.urto(0, 1.3, 0, 5, 2.6, 2.5)
    return m.salva()


def cabina():
    m = Modello("cfn_cabina")
    p = m.materiale("cfn_panna", (222, 212, 188), "intonaco_panna")
    c = m.materiale("cfn_cemento", (184, 178, 166), "cemento")
    m.scatola(p, V(0, -.4, 0), (3.4, 3.0, 2.4)); m.scatola(c, V(0, 2.6, 0), (3.7, .16, 2.7), sotto=True); m.scatola(c, V(0, -.4, 0), (3.6, .55, 2.6))
    for x in (-.75, .75):
        cartello(m, "grata", x, .2, -1.215, 1.3, 2.1, False)
    cartello(m, "scossa", -.75, 1.3, -1.225, .42, .42, False); cartello(m, "scossa", .75, 1.3, -1.225, .42, .42, False)
    m.urto(0, 1.3, 0, 3.5, 2.8, 2.5)
    return m.salva()


def targhe():
    t = 0
    for n in ("privata", "solare", "canale"):
        m = Modello("cfn_targa_" + n)
        cartello(m, n, 0, 1.38, 0, .72, .48 if n != "canale" else .42)
        t += m.salva()
    return t


if __name__ == "__main__":
    texture()
    print("in tutto", cartellone() + transenne() + pannello() + ghiaia() + tubi() + baracca() + cabina() + targhe(), "triangoli")
