#!/usr/bin/env python3
"""
Modelli della base aerea di Galatina, senza Blender (numpy e pillow):

    python3 Tools/modelli/aeroporto.py        (gli hangar prendono pianta e altezza da aeroporto.json: prima Tools/aeroporto.py)

  Props/aer_jet.json, aer_jet_carrello.json   il jet da addestramento "Maccarruni M-33" (inventato), con il carrello a parte
  Props/aer_hangar_1..5, aer_hangar_lungo     cavi, con le porte scorrevoli aperte: ci si entra a piedi, in auto e col jet
  Props/aer_ricovero, aer_torre, aer_altana, aer_portale, aer_corpo_guardia, aer_sbarra, aer_sbarra_braccio, aer_faro,
        aer_radar, aer_serbatoio, aer_manica, aer_camion, aer_cartello, aer_jersey, aer_monumento
  Textures/props/aer_*.png                    foglio dei colori, livrea del jet, lamiera, portoni, caserme, cemento, pista, cartelli,
                                              stemma del 69° Stormo (disegnato da Tools/stemma_stormo.py)

Le scatole ("box") degli edifici dicono ai soldati dove non si passa (NavMesh); quelle del jet sono le sue collisioni.

Assi come nel gioco: x a destra, y in alto con lo zero a terra, z avanti. Gli edifici hanno la bocca verso -z; il jet il muso
verso +z. Materiali "deco_..." = senza collisione.
"""
import json
import math
import os
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from barche import nuvole, rumore  # noqa: E402
from binario import Pezzo  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")
TEX = os.path.join(RES, "Textures", "props")
STEMMI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sorgenti", "aeroporto")
LATO, N = 32, 8                                      # foglio dei colori: 8 x 8 caselle da 32 pixel
CASELLE = {
    "bianco": (230, 230, 224), "grigio": (168, 172, 172), "grigio_scuro": (98, 102, 104), "nero": (34, 35, 37), "gomma": (42, 42, 44),
    "metallo": (152, 156, 158), "zinco": (178, 182, 182), "cemento": (178, 172, 158), "cemento_scuro": (132, 128, 118), "panna": (226, 212, 180),
    "verde": (84, 96, 62), "verde_scuro": (58, 68, 46), "telone": (98, 104, 72), "mimetico": (98, 100, 66), "sacchi": (176, 158, 116),
    "rosso": (188, 40, 34), "arancio": (232, 98, 28), "giallo": (226, 180, 44), "blu": (38, 66, 118), "rosso_bianco": (230, 230, 224),
    "arancio_bianco": (230, 230, 224), "giallo_nero": (226, 180, 44), "vetrata": (52, 74, 86), "legno": (138, 104, 68), "griglia": (120, 124, 126),
    "ruggine": (136, 92, 64), "faro": (250, 244, 214), "scacchi": (230, 230, 224), "guaina": (120, 117, 112), "sedile": (74, 78, 60),
    "quadri": (58, 62, 64), "tetto_verde": (104, 122, 104),
    "vetro_torre": (46, 66, 78), "verde_bandiera": (28, 122, 66),
}
NOMI = list(CASELLE)


# ------------------------------------------------------------------ texture

def meta(png):
    """.meta con le impostazioni delle altre texture dei modelli e un guid sempre uguale per lo stesso nome."""
    if not os.path.exists(png + ".meta"):
        testo = open(os.path.join(TEX, "barche.png.meta"), encoding="utf-8").read()
        guid = "%032x" % random.Random(os.path.basename(png)).getrandbits(128)
        open(png + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def salva(a, nome):
    if not isinstance(a, Image.Image):
        a = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    png = os.path.join(TEX, nome + ".png")
    a.save(png, optimize=True)
    meta(png)


def carattere(punti, stretto=False):
    for f in (("DejaVuSansCondensed-Bold.ttf",) if stretto else ()) + ("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(f, punti)
        except OSError:
            pass
    raise SystemExit("serve un carattere grassetto (LiberationSans-Bold o DejaVuSans-Bold)")


def scritta(d, x0, y0, x1, y1, testo, colore):
    """Testo centrato nel rettangolo, il più grande che ci sta."""
    righe = testo.split("\n")
    for p in range(64, 5, -1):
        f = carattere(p, True)
        if max(d.textlength(r, font=f) for r in righe) <= x1 - x0 - 4 and p * 1.12 * len(righe) <= y1 - y0:
            break
    alto = p * 1.12 * len(righe)
    for i, r in enumerate(righe):
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 - alto / 2 + p * 1.12 * (i + .5)), r, font=f, fill=colore, anchor="mm")


def foglio():
    im = Image.new("RGB", (N * LATO, N * LATO), (128, 128, 128))
    rng = np.random.default_rng(5)
    x, y = np.meshgrid(np.arange(LATO), np.arange(LATO))
    for i, n in enumerate(NOMI):
        a = np.ones((LATO, LATO, 3)) * CASELLE[n]
        a *= 1 + .07 * (rumore(LATO, LATO, 5, 60 + i)[..., None] - .5) + rng.normal(0, .012, (LATO, LATO, 1))
        if n in ("cemento", "cemento_scuro", "panna", "guaina"):
            a *= 1 + .16 * (nuvole(LATO, LATO, 3, 20 + i)[..., None] - .5)
        for nome, col in (("rosso_bianco", (188, 40, 34)), ("arancio_bianco", (232, 98, 28))):
            if n == nome:
                a[y // 8 % 2 == 0] = col
        if n == "giallo_nero":
            a[(x + y) // 8 % 2 == 0] = (32, 32, 34)
        if n == "scacchi":
            a[(x // 8 + y // 8) % 2 == 0] = (188, 40, 34)
        if n == "griglia":
            a[(x % 6 > 1) & (y % 6 > 1)] *= .45
        if n in ("vetrata", "vetro_torre"):
            a[:, :] = np.array((46, 66, 78)) * (1.25 - .5 * y[..., None] / LATO)
        if n == "vetrata":
            a[(x % 16 < 1) | (y < 1)] = (150, 154, 156)
        if n == "faro":
            a[(x % 10 < 1) | (y % 10 < 1)] = (170, 170, 160)
        if n == "sacchi":
            a[(y % 8 == 0) | ((x + 8 * (y // 8 % 2)) % 16 == 0)] *= .66
        if n == "legno":
            a[::6] *= .7
        if n == "telone":
            a *= (1 + .10 * np.sin(np.arange(LATO) * .78))[None, :, None]
        if n in ("mimetico",):
            m = nuvole(LATO, LATO, 3, 9)
            a[m > .56] = (62, 72, 44); a[m < .42] = (128, 108, 74)
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), ((i % N) * LATO, (i // N) * LATO))
    salva(im, "aer_foglio")


def lamiera():
    """Lamiera grecata, 2 x 2 m: greche da 25 cm, giunto e qualche colatura."""
    L = 128
    x, y = np.meshgrid(np.arange(L), np.arange(L))
    k = (x % 16) / 16
    luce = np.where(k < .12, .82, np.where(k < .5, 1.05, np.where(k < .62, .88, .97)))
    a = np.ones((L, L, 3)) * (196, 202, 192) * luce[..., None]
    a *= (1 - .10 * np.clip(nuvole(L, L, 4, 3) - .5, 0, 1) * 2)[..., None]
    a[y < 2] *= .72
    salva(a, "aer_lamiera")


def portone():
    """Un'anta di portone d'hangar, 6 m di base: riquadri di lamiera, fila di vetri in alto, fascia gialla e nera in basso."""
    L = 256
    im = Image.new("RGB", (L, L), (118, 138, 126))
    a = np.asarray(im).astype(float)
    x, y = np.meshgrid(np.arange(L), np.arange(L))
    a *= (1 + .05 * np.sign(np.sin(x * math.tau / 10.67)))[..., None] * (1 + .10 * (nuvole(L, L, 4, 8) - .5))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for q in (0, 128):
        d.rectangle((q + 2, 3, q + 125, 252), outline=(78, 92, 84), width=3)
    for q in range(8):
        d.rectangle((q * 32 + 5, 34, q * 32 + 27, 66), fill=(66, 88, 98), outline=(84, 96, 90), width=2)
        d.line((q * 32 + 9, 60, q * 32 + 21, 40), fill=(120, 146, 156), width=2)
    for q in (112, 178):
        d.line((0, q, L, q), fill=(88, 102, 94), width=3)
    for q in range(-2, 18):
        d.polygon([(q * 16, 250), (q * 16 + 8, 250), (q * 16 + 18, 238), (q * 16 + 10, 238)], fill=(222, 178, 46))
    salva(im, "aer_portone")


def caserma():
    """Palazzina di caserma, 2 campate (7,2 m) x 2 piani (6,6 m): sotto la porta e una finestra, sopra due finestre."""
    L = 256
    base = np.ones((L, L, 3)) * (224, 204, 166)
    base *= (1 + .12 * (nuvole(L, L, 4, 31) - .5))[..., None]
    y = np.arange(L)
    base[y > 228] = base[y > 228] * (.80, .78, .76)                       # zoccolo più scuro
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for piano in (0, 128):
        d.rectangle((0, piano, L, piano + 7), fill=(196, 178, 146))       # marcapiano
        d.line((0, piano + 8, L, piano + 8), fill=(156, 138, 110))
        for c in (0, 128):
            if piano and not c:                                           # porta a vetri con la pensilina
                d.rectangle((c + 40, piano + 36, c + 88, piano + 127), fill=(94, 104, 100), outline=(70, 78, 76), width=3)
                for q in (45, 67):
                    d.rectangle((c + q, piano + 44, c + q + 17, piano + 96), fill=(58, 78, 88))
                d.rectangle((c + 32, piano + 28, c + 96, piano + 35), fill=(150, 146, 136))
                continue
            d.rectangle((c + 34, piano + 32, c + 94, piano + 92), fill=(206, 190, 158))
            d.rectangle((c + 38, piano + 36, c + 90, piano + 88), fill=(62, 82, 92), outline=(224, 224, 216), width=3)
            d.line((c + 64, piano + 36, c + 64, piano + 88), fill=(224, 224, 216), width=3)
            for q in range(piano + 39, piano + 58, 4):                    # tapparella a metà
                d.line((c + 41, q, c + 87, q), fill=(146, 160, 148), width=3)
            d.rectangle((c + 32, piano + 92, c + 96, piano + 96), fill=(178, 162, 132))
    salva(im, "aer_caserma")


def cemento():
    """Piazzali: 10 x 10 m, quattro lastre con i giunti di catrame, macchie d'olio e gomma."""
    L = 256
    a = np.ones((L, L, 3)) * (186, 180, 164)
    a *= (1 + .16 * (nuvole(L, L, 4, 41) - .5) + .05 * (rumore(L, L, 60, 5) - .5))[..., None]
    for i in range(2):
        for j in range(2):
            a[i * 128:i * 128 + 128, j * 128:j * 128 + 128] *= (1.0, .965, .985, 1.02)[i * 2 + j]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    for q in (0, 128):
        d.line((q, 0, q, L), fill=(84, 80, 74, 210), width=3)
        d.line((0, q, L, q), fill=(84, 80, 74, 210), width=3)
    rng = random.Random(4)
    for _ in range(7):
        x, y, r = rng.uniform(20, 236), rng.uniform(20, 236), rng.uniform(3, 11)
        d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill=(70, 66, 60, 46))
    salva(im, "aer_cemento")


def pista():
    """Asfalto della pista, 10 x 10 m: grana fine, macchie leggere, niente toppe."""
    L = 256
    a = np.ones((L, L, 3)) * (92, 92, 94)
    a *= (1 + .14 * (nuvole(L, L, 4, 51) - .5) + .22 * (np.random.default_rng(6).random((L, L)) - .5))[..., None]
    salva(a, "aer_pista")


CARTELLI = {"nome": (0, 0, 256, 56), "zona": (0, 56, 128, 136), "armata": (128, 56, 256, 136), "stop": (0, 136, 64, 200),
            **{str(i): (128 + (i - 1) * 25, 136, 128 + i * 25, 176) for i in range(1, 6)}, "scuola": (0, 200, 256, 256)}


def stemma(im, x0, y0, L, specchio=False):
    """Posa lo stemma piccolo del 69° Stormo (Tools/stemma_stormo.py): il dodo senza la scritta attorno, che guarda a sinistra."""
    s = Image.open(os.path.join(STEMMI, "stemma_69_piccolo.png")).resize((L, L), Image.LANCZOS)
    if specchio:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(s, (x0, y0), s)


def stemma_grande():
    """Lo stemma con la scritta, 256 px, per i dischi di torre e monumento; fuori dal tondo resta l'oro del bordo."""
    s = Image.open(os.path.join(STEMMI, "stemma_69.png")).resize((256, 256), Image.LANCZOS)
    im = Image.new("RGB", s.size, (150, 112, 58))
    im.paste(s, (0, 0), s)
    salva(im, "aer_stemma")


def cartelli():
    im = Image.new("RGB", (256, 256), (230, 230, 224))
    d = ImageDraw.Draw(im)

    def riquadro(n, fondo, bordo=None):
        x0, y0, x1, y1 = CARTELLI[n]
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=fondo, outline=bordo, width=3 if bordo else 1)
        return x0, y0, x1, y1
    scritta(d, *riquadro("nome", (34, 58, 104)), "AEROPORTO MILITARE\nGALATINA", (240, 240, 234))
    x0, y0, x1, y1 = riquadro("zona", (238, 206, 40), (24, 24, 26))
    scritta(d, x0 + 6, y0 + 6, x1 - 6, y1 - 6, "ZONA MILITARE\nLIMITE\nINVALICABILE", (24, 24, 26))
    x0, y0, x1, y1 = riquadro("armata", (240, 238, 230), (188, 34, 30))
    scritta(d, x0 + 6, y0 + 6, x1 - 6, y1 - 6, "ALT!\nSORVEGLIANZA\nARMATA", (188, 34, 30))
    x0, y0, x1, y1 = riquadro("stop", (110, 118, 112))
    g = [(32 + 30 * math.cos(math.radians(22.5 + 45 * k)), 168 + 30 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(g, fill=(190, 32, 30), outline=(240, 240, 236))
    scritta(d, 6, 152, 58, 184, "STOP", (244, 244, 240))
    for i in range(1, 6):
        scritta(d, *riquadro(str(i), (34, 58, 104)), str(i), (240, 240, 234))
    x0, y0, x1, y1 = riquadro("scuola", (34, 58, 104))
    stemma(im, 3, 202, 52)
    scritta(d, x0 + 58, y0 + 3, x1 - 6, y0 + 34, "69° STORMO", (240, 196, 60))
    scritta(d, x0 + 58, y0 + 32, x1 - 6, y1 - 4, "SCUOLA DI VOLO", (240, 240, 234))
    salva(im, "aer_cartelli")


# --- livrea del jet: zone del disegno (pixel) usate da jet()
JET = 512
FUS, ALA_SU, ALA_GIU, DERIVA_DX, DERIVA_SX, PIANO, SERB = (0, 0, 512, 160), (0, 160, 256, 320), (256, 160, 512, 320), (0, 320, 128, 448), (128, 320, 256, 448), (256, 320, 384, 448), (0, 448, 256, 512)
GRIGIO, ARANCIO, CHIARO = (190, 196, 198), (236, 96, 26), (216, 220, 220)
JCOL = {"nero": (30, 31, 33), "gomma": (40, 40, 42), "metallo": (160, 164, 166), "bianco": (232, 232, 226), "arancio": ARANCIO, "grigio": GRIGIO, "scuro": (74, 78, 82),
        "sedile": (70, 76, 56), "quadri": (44, 48, 50), "rosso": (190, 38, 32), "verde": (30, 126, 70), "scarico": (66, 60, 56), "chiaro": CHIARO, "giallo": (228, 184, 46),
        "vuoto": (14, 14, 15), "cuscino": (52, 56, 44)}


# deriva: bordo d'attacco (z), bordo d'uscita (z) e quota, alla base e in punta
DERIVA_BASE, DERIVA_CIMA = (-2.95, -5.0, 1.95), (-4.45, -5.42, 3.95)


def insegne_coda(im):
    """Stemma, numero dello stormo e sigla sulla deriva. Si disegnano dritti, in metri, e poi si portano sulla texture seguendo
    la forma a freccia della deriva: messi direttamente sulla texture uscirebbero schiacciati e storti."""
    K = 200                                                               # pixel per metro del disegno dritto
    z0, z1, y0, y1 = DERIVA_CIMA[1], DERIVA_BASE[0], DERIVA_BASE[2], DERIVA_CIMA[2]
    for zona_, sx in ((DERIVA_DX, False), (DERIVA_SX, True)):
        W, H = round((z1 - z0) * K), round((y1 - y0) * K)
        g = Image.new("RGBA", (W, H), (*GRIGIO, 0))
        px = lambda z: round(((z1 - z) if sx else (z - z0)) * K)          # a sinistra il muso sta a sinistra, a destra a destra
        py = lambda y: round((y1 - y) * K)
        lato = round(.80 * K)
        stemma(g, px(-4.10) - lato // 2, py(2.80) - lato // 2, lato, not sx)       # il dodo guarda sempre verso il muso
        d = ImageDraw.Draw(g)
        d.text((px(-4.86), py(2.72)), "69", font=carattere(round(.40 * K), True), fill=(34, 46, 78, 255), anchor="mm")
        d.text((px(-4.86), py(2.44)), "M-33", font=carattere(round(.15 * K), True), fill=(40, 42, 44, 255), anchor="mm")
        g = np.asarray(g).astype(float) / 255
        x0, v0, x1, v1 = zona_
        n = 4                                                             # quattro campioni per lato di pixel
        u, v = np.meshgrid((np.arange((x1 - x0) * n) + .5) / n / (x1 - x0), (np.arange((v1 - v0) * n) + .5) / n / (v1 - v0))
        c, t = (u if sx else 1 - u), 1 - v                                # c: dal bordo d'attacco a quello d'uscita; t: dalla base alla punta
        a, b = (DERIVA_BASE[i] + (DERIVA_CIMA[i] - DERIVA_BASE[i]) * t for i in (0, 1))
        z, y = a + (b - a) * c, y0 + (y1 - y0) * t
        i, j = np.clip((y1 - y) * K, 0, H - 1).astype(int), np.clip(((z1 - z) if sx else (z - z0)) * K, 0, W - 1).astype(int)
        q = g[i, j]
        q[..., :3] *= q[..., 3:]
        q = q.reshape(v1 - v0, n, x1 - x0, n, 4).mean((1, 3))
        fondo = np.asarray(im.crop(zona_)).astype(float) / 255
        im.paste(Image.fromarray(((fondo * (1 - q[..., 3:]) + q[..., :3]) * 255).round().astype(np.uint8)), (x0, v0))


def livrea():
    im = Image.new("RGB", (JET, JET), GRIGIO)
    d = ImageDraw.Draw(im)
    riga = (142, 148, 150)
    # fusoliera: u dalla coda (0) al muso (512), v dalla pancia (160) al dorso (0)
    d.rectangle((0, 96, 511, 160), fill=CHIARO)
    d.rectangle((474, 0, 511, 160), fill=ARANCIO)
    d.rectangle((40, 0, 84, 160), fill=ARANCIO)
    d.rectangle((84, 0, 90, 160), fill=(240, 240, 236))
    d.rectangle((392, 0, 474, 30), fill=(46, 48, 48))                      # antiriflesso davanti al tettuccio
    d.polygon([(90, 88), (392, 84), (474, 76), (474, 82), (392, 92), (90, 98)], fill=(38, 66, 118))       # freccia blu lungo il fianco
    for x in (120, 176, 214, 262, 300, 344, 388, 428):
        d.line((x, 0, x, 160), fill=riga)
    for y in (44, 118):
        d.line((90, y, 474, y), fill=riga)
    for x, y in ((140, 60), (228, 108), (276, 56), (318, 110), (404, 104), (440, 58)):
        d.rectangle((x, y, x + 16, y + 9), outline=riga)
    cx, cy = 152, 66                                                      # coccarda
    for r, c in ((19, (28, 120, 66)), (13, (236, 236, 230)), (7, (190, 38, 32))):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    d.polygon([(236, 128), (246, 120), (246, 136)], fill=(196, 40, 34))    # triangolo del seggiolino
    # ali: u dalla radice alla punta, v dal bordo d'attacco (sopra) a quello d'uscita
    for z, fondo in ((ALA_SU, GRIGIO), (ALA_GIU, CHIARO)):
        x0, y0, x1, y1 = z
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=fondo)
        d.rectangle((x0 + 214, y0, x1 - 1, y1 - 1), fill=ARANCIO)
        d.rectangle((x0 + 208, y0, x0 + 213, y1 - 1), fill=(240, 240, 236))
        d.line((x0, y0 + 26, x1, y0 + 26), fill=riga)
        d.line((x0, y0 + 118, x1, y0 + 118), fill=(110, 116, 118), width=2)
        for q in (40, 118, 160, 200):
            d.line((x0 + q, y0, x0 + q, y1), fill=riga)
        d.line((x0 + 118, y0 + 118, x0 + 118, y1), fill=(96, 100, 102), width=3)
        for r, c in ((26, (28, 120, 66)), (18, (236, 236, 230)), (10, (190, 38, 32))):
            d.ellipse((x0 + 176 - r, y0 + 72 - r, x0 + 176 + r, y0 + 72 + r), fill=c)
        if z == ALA_SU:
            d.rectangle((x0, y0 + 30, x0 + 34, y0 + 150), fill=(110, 114, 116))      # dove si cammina
    # deriva: v dall'alto (punta) al basso; u dal bordo d'attacco a quello d'uscita (dx) o al contrario (sx)
    for (x0, y0, x1, y1), sx in ((DERIVA_DX, False), (DERIVA_SX, True)):
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=GRIGIO)
        d.rectangle((x0, y0, x1 - 1, y0 + 22), fill=ARANCIO)
        for i, c in enumerate(((28, 120, 66), (236, 236, 230), (190, 38, 32))):
            d.rectangle((x0, y0 + 26 + i * 7, x1 - 1, y0 + 32 + i * 7), fill=c)
        q = x0 + 34 if sx else x0 + 94
        d.line((q, y0, q, y1), fill=(110, 116, 118), width=2)
    x0, y0, x1, y1 = PIANO
    d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=GRIGIO)
    d.rectangle((x0 + 100, y0, x1 - 1, y1 - 1), fill=ARANCIO)
    d.line((x0, y0 + 86, x1, y0 + 86), fill=(110, 116, 118), width=2)
    x0, y0, x1, y1 = SERB
    d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=ARANCIO)
    d.rectangle((x0 + 90, y0, x0 + 96, y1 - 1), fill=(240, 240, 236)); d.rectangle((x0 + 160, y0, x0 + 166, y1 - 1), fill=(240, 240, 236))
    a = np.asarray(im).astype(float)
    a *= (1 + .10 * (nuvole(JET, JET, 6, 77) - .5) + .03 * (rumore(JET, JET, 160, 3) - .5))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    insegne_coda(im)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(JCOL.values()):
        d.rectangle((384 + i % 4 * 32, 320 + i // 4 * 32, 384 + i % 4 * 32 + 31, 320 + i // 4 * 32 + 31), fill=c)
    salva(im, "aer_jet")


# ------------------------------------------------------------------ costruzione

def casella(n, m=1.4):
    """Angoli della casella del foglio: basso sinistra, alto sinistra, alto destra, basso destra."""
    i = NOMI.index(n)
    x, y, S = (i % N) * LATO, (i // N) * LATO, N * LATO
    x0, x1, y0, y1 = (x + m) / S, (x + LATO - m) / S, 1 - (y + LATO - m) / S, 1 - (y + m) / S
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def zona(z, S=256, m=.8):
    x0, y0, x1, y1 = z
    a, b, c, e = (x0 + m) / S, (x1 - m) / S, 1 - (y1 - m) / S, 1 - (y0 + m) / S
    return [(a, c), (a, e), (b, e), (b, c)]


class Modello:
    """Pezzi divisi per materiale: (nome, texture, colore)."""
    MATERIALI = {
        "foglio": ("aer_foglio", "props/aer_foglio", 1), "deco": ("deco_aer_foglio", "props/aer_foglio", 1),
        "lamiera": ("aer_lamiera", "props/aer_lamiera", 1), "tetto": ("aer_lamiera_tetto", "props/aer_lamiera", .86),
        "interno": ("aer_lamiera_interno", "props/aer_lamiera", .66), "portone": ("aer_portone", "props/aer_portone", 1),
        "caserma": ("aer_caserma", "props/aer_caserma", 1), "pavimento": ("aer_cemento", "props/aer_cemento", 1),
        "cartelli": ("deco_aer_cartelli", "props/aer_cartelli", 1), "stemma": ("deco_aer_stemma", "props/aer_stemma", 1), "jet": ("deco_aer_jet", "props/aer_jet", 1),
        "vetro": ("vetro", None, 1), "lanterna": ("deco_lanterna", None, 1),
    }

    def __init__(self):
        self.p, self.box, self.luci = {}, [], []

    def __getitem__(self, m):
        return self.p.setdefault(m, Pezzo())

    def scrivi(self, nome):
        tondo = lambda a, k: [float(np.round(v, k)) + 0.0 for q in a for v in q]
        mat, parti = [], []
        for m, p in self.p.items():
            n, tex, c = self.MATERIALI[m]
            voce = {"name": n, "color": [c, c, c]}
            if tex:
                voce["tex"] = tex
            parti.append({"m": len(mat), "v": tondo(p.v, 3), "n": tondo(p.n, 3), "uv": tondo(p.uv, 4), "t": [int(i) for i in p.t]})
            mat.append(voce)
        f = os.path.join(RES, "Props", nome + ".json")
        json.dump({"materials": mat, "parts": parti, "box": [round(float(v), 3) for s in self.box for v in s],
                   "luci": [round(float(v), 2) for q in self.luci for v in q]}, open(f, "w"), separators=(",", ":"))
        if not os.path.exists(f + ".meta"):
            guid = "%032x" % random.Random(nome + ".json").getrandbits(128)
            open(f + ".meta", "w", newline="\n").write(f"fileFormatVersion: 2\nguid: {guid}\nTextScriptImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
        v = np.array([q for p in self.p.values() for q in p.v])
        a, b = v.min(0), v.max(0)
        print(f"{nome:20s} {sum(len(p.t) for p in self.p.values()) // 3:5d} triangoli   x {a[0]:7.2f} {b[0]:7.2f}   y {a[1]:6.2f} {b[1]:6.2f}   z {a[2]:7.2f} {b[2]:7.2f}")


def faccia(p, punti, verso, scala=2.0):
    """Faccia piana con la texture a misura: 'scala' metri per ripetizione. Pareti: u in orizzontale, v in altezza."""
    P = [np.asarray(q, float) for q in punti]
    n = np.asarray(verso, float) / np.linalg.norm(verso)
    if abs(n[1]) > .8:
        u, v = np.array((1., 0, 0)), np.array((0, 0, 1.))
    else:
        u = np.cross(n, (0, 1, 0)); u /= np.linalg.norm(u)
        v = np.cross(u, n)
        v = v if v[1] > 0 else -v
    su, sv = scala if isinstance(scala, tuple) else (scala, scala)
    p.faccia(P, [(float(q @ u) / su, float(q @ v) / sv) for q in P], n)


def cassa(p, x0, x1, y0, y1, z0, z1, scala=2.0, sotto=False, sopra=True, lati="nsoe"):
    """Parallelepipedo con la texture a misura."""
    if "s" in lati: faccia(p, [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1), scala)
    if "n" in lati: faccia(p, [(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], (0, 0, 1), scala)
    if "o" in lati: faccia(p, [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0), scala)
    if "e" in lati: faccia(p, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0), scala)
    if sopra: faccia(p, [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], (0, 1, 0), scala)
    if sotto: faccia(p, [(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)], (0, -1, 0), scala)


def scatola(p, x0, x1, y0, y1, z0, z1, colore, sopra=None, sotto=False, stringi=0.0, cas=casella):
    """Parallelepipedo di un colore del foglio; 'stringi' accorcia la faccia in alto da tutti i lati."""
    s, c, k = stringi, cas(colore), cas(sopra or colore)
    A = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
    B = [(x0 + s, y1, z0 + s), (x1 - s, y1, z0 + s), (x1 - s, y1, z1 - s), (x0 + s, y1, z1 - s)]
    p.faccia([B[0], B[3], B[2], B[1]], k, (0, 1, 0))
    if sotto:
        p.faccia([A[0], A[3], A[2], A[1]], c, (0, -1, 0))
    for i, v in ((0, (0, 0, -1)), (1, (1, 0, 0)), (2, (0, 0, 1)), (3, (-1, 0, 0))):
        j = (i + 1) % 4
        p.faccia([A[i], B[i], B[j], A[j]], c, v)


def tubo(p, a, b, ra, rb, colore, lati=6, tappo=True, cas=casella, ripeti=1):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    (u0, v0), (_, v1), (u1, _), _ = cas(colore)
    for g in range(ripeti):
        qa, qb, r0, r1 = a + (b - a) * g / ripeti, a + (b - a) * (g + 1) / ripeti, ra + (rb - ra) * g / ripeti, ra + (rb - ra) * (g + 1) / ripeti
        i = len(p.v)
        for k in range(lati + 1):
            n = u * math.cos(k / lati * math.tau) + v * math.sin(k / lati * math.tau)
            for q, r, t in ((qa, r0, v0), (qb, r1, v1)):
                p.v.append(q + n * r); p.n.append(n); p.uv.append((u0 + (u1 - u0) * k / lati, t))
        for k in range(lati):
            q = i + k * 2
            giro = np.dot(np.cross(p.v[q + 1] - p.v[q], p.v[q + 3] - p.v[q]), p.n[q] + p.n[q + 2])
            p.t += [q, q + 3, q + 1, q, q + 2, q + 3] if giro < 0 else [q, q + 1, q + 3, q, q + 3, q + 2]
    if tappo:
        c = cas(colore)[0]
        for q, r, s in ((b, rb, d), (a, ra, -d)):
            if r > .02:
                p.faccia([q + (u * math.cos(k / lati * math.tau) + v * math.sin(k / lati * math.tau)) * r for k in range(lati)], [c] * lati, s)


def pelle(p, righe, uv, fuori):
    """Superficie fra file di punti con le normali ammorbidite. righe[r][c] punto, uv[r][c] coordinate, fuori(punto) = verso esterno."""
    R, U = np.array(righe, float), np.array(uv, float)
    h, w = R.shape[:2]
    norm, facce = np.zeros_like(R), []
    for r in range(h - 1):
        for c in range(w - 1):
            for t in (((r, c), (r + 1, c), (r + 1, c + 1)), ((r, c), (r + 1, c + 1), (r, c + 1))):
                n = np.cross(R[t[1]] - R[t[0]], R[t[2]] - R[t[0]])
                if np.linalg.norm(n) < 1e-7:
                    continue
                m = (R[t[0]] + R[t[1]] + R[t[2]]) / 3
                giusto = np.dot(n, fuori(m)) >= 0
                facce.append((t if giusto else (t[0], t[2], t[1]), n if giusto else -n))
    base = len(p.v)
    for t, n in facce:
        for q in t:
            norm[q] += n
        p.t += [base + q[0] * w + q[1] for q in t]
    l = np.linalg.norm(norm, axis=2, keepdims=True)
    norm = np.where(l > 1e-9, norm / np.maximum(l, 1e-9), (0, 1, 0))
    for r in range(h):
        for c in range(w):
            p.v.append(R[r, c]); p.n.append(norm[r, c]); p.uv.append((float(U[r, c, 0]), float(U[r, c, 1])))


def cartello(m, x, y, z, n, w, h, quale):
    """Pannello scritto centrato in (x, y, z), rivolto verso n (orizzontale)."""
    n = np.asarray(n, float)
    u = np.cross(n, (0, 1, 0))
    c = np.array((x, y, z), float)
    s = np.array((0, 1., 0))
    m["cartelli"].faccia([c - u * w / 2 - s * h / 2, c - u * w / 2 + s * h / 2, c + u * w / 2 + s * h / 2, c + u * w / 2 - s * h / 2], zona(CARTELLI[quale]), n)


def disco(m, x, y, z, r, spesso=.06, lati=28):
    """Lo stemma dello stormo su un disco di lamiera, rivolto verso -z."""
    g = [(math.cos(k / lati * math.tau), math.sin(k / lati * math.tau)) for k in range(lati)]
    m["stemma"].faccia([(x + r * a, y + r * b, z) for a, b in g], [(.5 + .496 * a, .5 + .496 * b) for a, b in g], (0, 0, -1))
    c = casella("metallo")
    for k in range(lati):
        (a, b), (e, f) = g[k], g[(k + 1) % lati]
        m["deco"].faccia([(x + r * a, y + r * b, z), (x + r * a, y + r * b, z + spesso), (x + r * e, y + r * f, z + spesso), (x + r * e, y + r * f, z)], c, (a + e, b + f, 0))


# ------------------------------------------------------------------ il jet

def jcas(n, m=6):
    i = list(JCOL).index(n)
    return zona((384 + i % 4 * 32, 320 + i // 4 * 32, 416 + i % 4 * 32, 352 + i // 4 * 32), JET, m)


# sezioni della fusoliera: z, quota dell'asse, mezza larghezza, mezza altezza
FUSO = [(5.45, 1.40, .03, .03), (5.28, 1.41, .13, .13), (4.9, 1.44, .25, .27), (4.3, 1.48, .36, .40), (3.5, 1.53, .45, .53), (2.6, 1.57, .50, .62), (1.4, 1.59, .53, .66),
        (0.2, 1.60, .56, .66), (-1.2, 1.61, .55, .62), (-2.6, 1.63, .47, .52), (-3.9, 1.66, .37, .41), (-4.7, 1.69, .30, .33), (-5.1, 1.70, .27, .29)]


def ala(m, lato, radice, punta, spessore, su, giu, y0, y1, sezioni=5):
    """Mezza ala: radice e punta = (x, z d'attacco, z d'uscita)."""
    prof = [(0, 0), (.04, .42), (.14, .78), (.32, 1.0), (.55, .82), (.8, .40), (1, .03)]
    for zona_, segno in ((su, 1), (giu, -.72)):
        righe, uvs = [], []
        (ua, va), (_, vb), (ub, _), _ = zona(zona_, JET)
        for s in range(sezioni):
            t = s / (sezioni - 1)
            x, a, b = (radice[i] + (punta[i] - radice[i]) * t for i in range(3))
            corda, y = a - b, y0 + (y1 - y0) * t
            righe.append([(lato * x, y + segno * k * spessore * corda / 2, a - corda * c) for c, k in prof])
            uvs.append([(ua + (ub - ua) * t, vb + (va - vb) * c) for c, _ in prof])
        pelle(m["jet"], righe, uvs, lambda q, s_=segno: np.array((0, s_, 0)))


def fuso(m, sez, uvz, quarti=16, alto=None):
    """Corpo tondo: per ogni sezione (z, y, a, b) un anello; la texture va dalla pancia (v basso) al dorso, uguale sui due lati."""
    righe, uvs = [], []
    (ua, va), (_, vb), (ub, _), _ = zona(uvz, JET)
    z0, z1 = min(s[0] for s in sez), max(s[0] for s in sez)
    for z, y, a, b in sez:
        r, w = [], []
        for k in range(quarti + 1):
            t = k / quarti * math.tau
            sx, cy = math.sin(t), -math.cos(t)                    # k = 0 in basso, metà in alto
            e = .86
            r.append((a * math.copysign(abs(sx) ** e, sx), y + b * math.copysign(abs(cy) ** e, cy), z))
            f = k / quarti * 2
            w.append((ua + (ub - ua) * (z - z0) / (z1 - z0), va + (vb - va) * (f if f <= 1 else 2 - f)))
        righe.append(r); uvs.append(w)
    asse = [(s[0], s[1]) for s in sez][::-1]
    pelle(m["jet"], righe, uvs, lambda q: np.array((q[0], q[1] - np.interp(q[2], [a[0] for a in asse], [a[1] for a in asse]), 0)))


def jet(m=None, carrello=False):
    """Addestratore biposto in tandem, lungo 10,9 m e largo 10,8: ala dritta con i serbatoi in punta, prese d'aria ai lati."""
    m = m or Modello()
    j = m["jet"]
    if carrello:
        for x, z, r, w, su in ((0, 3.35, .23, .16, 1.15), (1.32, -.25, .34, .20, 1.22), (-1.32, -.25, .34, .20, 1.22)):
            tubo(j, (x - w / 2, r, z), (x + w / 2, r, z), r, r, "gomma", 10, cas=jcas)
            tubo(j, (x - w / 2 - .012, r, z), (x + w / 2 + .012, r, z), r * .55, r * .55, "bianco", 8, cas=jcas)
            tubo(j, (x * .985, r, z), (x * .96, su + .1, z - .05), .05, .06, "bianco", 6, False, cas=jcas)
            tubo(j, (x * .985, r + .25, z), (x * .96, su, z + .42), .03, .03, "metallo", 4, False, cas=jcas)
            if x == 0:
                scatola(j, .16, .19, .85, 1.18, z - .4, z + .4, "chiaro", cas=jcas); scatola(j, -.19, -.16, .85, 1.18, z - .4, z + .4, "chiaro", cas=jcas)
                tubo(j, (0, .78, z + .1), (0, .78, z + .17), .07, .07, "giallo", 8, cas=jcas)
            else:
                s = math.copysign(1, x)
                scatola(j, min(x + s * .13, x + s * .16), max(x + s * .13, x + s * .16), .5, 1.18, z - .32, z + .32, "chiaro", cas=jcas)
        return m
    fuso(m, FUSO, FUS)
    # ugello
    tubo(j, (0, 1.70, -5.42), (0, 1.70, -5.0), .24, .27, "scarico", 12, False, cas=jcas)
    j.faccia([(math.cos(k / 12 * math.tau) * .235, 1.70 + math.sin(k / 12 * math.tau) * .235, -5.3) for k in range(12)], [jcas("vuoto")[0]] * 12, (0, 0, -1))
    # ali, serbatoi in punta, piani di coda
    for s in (-1, 1):
        ala(m, s, (.42, 1.45, -.95), (4.95, .78, -.62), .13, ALA_SU, ALA_GIU, 1.22, 1.50)
        sez = [(1.95, 1.51, .015, .015), (1.7, 1.51, .11, .11), (1.1, 1.51, .22, .22), (.3, 1.51, .26, .26), (-.5, 1.51, .24, .24), (-1.1, 1.51, .14, .14), (-1.5, 1.51, .015, .015)]
        prima = len(j.v)
        fuso(m, sez, SERB, 10)
        for i in range(prima, len(j.v)):
            j.v[i] = j.v[i] + np.array((s * 5.12, 0, 0))
        ala(m, s, (.12, -3.75, -5.05), (2.12, -4.42, -5.22), .10, PIANO, PIANO, 2.0, 2.06, 3)
        # presa d'aria: un cuneo tondo attaccato al fianco, con la bocca scura
        righe, uvs, (q0, _, q2, _) = [], [], jcas("grigio")
        for z, x, a, b in ((1.95, .60, .20, .30), (1.2, .60, .24, .33), (.0, .58, .22, .32), (-1.4, .50, .14, .24), (-2.4, .40, .03, .06)):
            righe.append([(s * (x + a * math.cos(t)), 1.62 + b * math.sin(t), z) for t in np.linspace(-math.pi / 2, math.pi / 2, 7)])
            uvs.append([(q0[0] + (q2[0] - q0[0]) * (1.95 - z) / 4.35, q0[1] + (q2[1] - q0[1]) * k / 6) for k in range(7)])
        pelle(j, righe, uvs, lambda q, s_=s: np.array((s_, 0, 0)))
        j.faccia([(s * (.60 + .20 * math.cos(t)), 1.62 + .30 * math.sin(t), 1.952) for t in np.linspace(-math.pi / 2, math.pi / 2, 7)] + [(s * .50, 1.92, 1.952), (s * .50, 1.32, 1.952)],
                 [jcas("vuoto")[0]] * 9, (0, 0, 1))
        # pinna sotto la coda
        j.faccia([(s * .16, 1.42, -3.6), (s * .40, 1.12, -4.1), (s * .40, 1.14, -4.7), (s * .14, 1.42, -4.9)], jcas("grigio"), (s, 0, 0))
        j.faccia([(s * .155, 1.42, -3.6), (s * .395, 1.12, -4.1), (s * .395, 1.14, -4.7), (s * .135, 1.42, -4.9)], jcas("grigio"), (-s, 0, 0))
    # deriva: attacco e uscita alla base e in punta, spessa 13 cm
    base, cima = DERIVA_BASE, DERIVA_CIMA
    prof = [(0, 0), (.12, .7), (.35, 1), (.7, .6), (1, .05)]
    for s, z_ in ((1, DERIVA_DX), (-1, DERIVA_SX)):
        (ua, va), (_, vb), (ub, _), _ = zona(z_, JET)
        righe, uvs = [], []
        for t in (0, .5, 1):
            a, b, y = (base[i] + (cima[i] - base[i]) * t for i in range(3))
            righe.append([(s * k * .075 * (1 - .4 * t), y, a + (b - a) * c) for c, k in prof])
            uvs.append([((ub + (ua - ub) * c) if s > 0 else (ua + (ub - ua) * c), va + (vb - va) * t) for c, _ in prof])
        pelle(j, righe, uvs, lambda q, s_=s: np.array((s_, 0, 0)))
    j.faccia([(0, 2.18, -1.3), (.03, 2.1, -2.95), (0, 2.52, -3.36)], jcas("grigio")[:3], (1, 0, 0)); j.faccia([(0, 2.18, -1.3), (-.03, 2.1, -2.95), (0, 2.52, -3.36)], jcas("grigio")[:3], (-1, 0, 0))
    tubo(j, (0, 1.42, 5.4), (0, 1.42, 6.05), .018, .010, "scuro", 4, cas=jcas)                  # tubo di Pitot
    tubo(j, (0, 3.94, -4.9), (0, 4.05, -4.9), .05, .03, "rosso", 6, cas=jcas)
    # abitacolo: vasca scura, due seggiolini, cruscotti e schermi antiabbagliamento, sotto il tettuccio di vetro
    vas = [(3.05, .24, 2.03), (2.2, .34, 2.17), (1.2, .37, 2.24), (.2, .37, 2.25), (-.55, .30, 2.23)]
    righe = [[(-a, y + .012, z), (0, y + .055, z), (a, y + .012, z)] for z, a, y in vas]
    pelle(j, righe, [[jcas("quadri")[0]] * 3 for _ in vas], lambda q: np.array((0, 1, 0)))
    for z, y in ((1.75, 2.30), (.25, 2.38)):
        scatola(j, -.20, .20, y - .15, y + .28, z - .30, z - .18, "sedile", cas=jcas, stringi=.02)
        scatola(j, -.13, .13, y + .28, y + .46, z - .30, z - .20, "cuscino", cas=jcas, stringi=.02)
        scatola(j, -.27, .27, y - .14, y + .12, z + .52, z + .78, "nero", cas=jcas, stringi=.05)
    cup = [(3.42, .03, 2.05, 2.07), (3.0, .26, 2.02, 2.42), (2.4, .34, 2.10, 2.74), (1.6, .38, 2.18, 2.90), (.6, .39, 2.21, 2.95), (-.2, .36, 2.21, 2.82)]
    arco = lambda z, a, y0, y1, r=0.0: [((a + r) * math.cos(t), y0 + (y1 + r - y0) * math.sin(t), z) for t in np.linspace(0, math.pi, 11)]
    pelle(m["vetro"], [arco(*c) for c in cup], [[(k / 10, i / 5) for k in range(11)] for i in range(len(cup))], lambda q: np.array((q[0], q[1] - 2.1, 0)))
    coda = [(-.2, .36, 2.21, 2.82), (-.75, .28, 2.20, 2.62), (-1.5, .16, 2.16, 2.36), (-2.4, .05, 2.08, 2.14)]
    pelle(j, [arco(*c) for c in coda], [[(.46 - .035 * i, .84 + .10 * math.sin(k / 10 * math.pi)) for k in range(11)] for i in range(4)], lambda q: np.array((q[0], q[1] - 2.1, 0)))
    for c in ((2.62, .315, 2.07, 2.64), (1.02, .385, 2.20, 2.925), (-.2, .36, 2.21, 2.82)):       # montanti
        a, b = arco(*c, .012), arco(c[0] - .07, *c[1:], .012)
        pelle(j, [a, b], [[jcas("scuro")[0]] * 11] * 2, lambda q: np.array((q[0], q[1] - 2.1, 0)))
    m.box = [(0, 1.7, 0, 1.1, 1.3, 10.6), (0, 1.36, .25, 10.4, .34, 2.1), (0, 2.9, -4.4, .2, 2.0, 1.6), (0, 2.02, -4.5, 4.2, .16, 1.1), (0, 2.5, 1.3, .8, .9, 3.4)]
    return m


def gondole(m):
    """I due cannoni sotto le ali, ognuno nella sua gondola appesa a un pilone. La punta della canna è anche in Core/Cannone.cs (Bocca)."""
    j = m["jet"]
    corpo = [(-1.45, .02), (-1.1, .115), (-.5, .165), (.95, .165), (1.35, .125), (1.6, .06)]
    for s in (-1, 1):
        x, y = s * 2.35, 1.02
        cerchi = [[(x + r * math.sin(k / 10 * math.tau), y - r * math.cos(k / 10 * math.tau), z) for k in range(11)] for z, r in corpo]
        (u0, v0), _, (u1, v1), _ = jcas("chiaro")
        pelle(j, cerchi, [[(u0 + (u1 - u0) * k / 10, v0 + (v1 - v0) * i / 5) for k in range(11)] for i in range(len(corpo))], lambda q, x_=x: np.array((q[0] - x_, q[1] - y, 0)))
        tubo(j, (x, y, .72), (x, y, .86), .172, .172, "rosso", 10, False, cas=jcas)               # fascia di pericolo
        tubo(j, (x, y, 1.45), (x, y, 2.12), .034, .030, "nero", 6, False, cas=jcas)
        tubo(j, (x, y, 2.07), (x, y, 2.25), .050, .050, "scuro", 6, cas=jcas)                     # freno di bocca
        scatola(j, x - .045, x + .045, y + .13, 1.335, -.62, .42, "grigio", cas=jcas)             # pilone
        scatola(j, x - .05, x + .05, y - .19, y - .12, -.35, .10, "vuoto", cas=jcas, sotto=True)  # da qui escono i bossoli


# ------------------------------------------------------------------ edifici

def tetto(m, w, d, gronda, colmo, sporto=.5, mat="tetto"):
    """Due falde col colmo lungo x, viste anche da sotto."""
    X, Z = w / 2 + sporto, d / 2 + sporto
    for s in (-1, 1):
        q = [(-X, gronda, s * Z), (-X, colmo, 0), (X, colmo, 0), (X, gronda, s * Z)]
        n = np.array((0, Z, s * (colmo - gronda)))
        faccia(m[mat], [(x, y + .12, z) for x, y, z in q], n, 2.0)
        faccia(m["interno"], q, -n, 2.0)
        scatola(m["deco"], -X, X, gronda - .12, gronda + .14, s * Z - .06, s * Z + .06, "grigio_scuro")


def hangar(k, w, d, h):
    """Hangar grande: la bocca è tutto il lato lungo (-z), con le ante a gruppi; metà delle campate sono aperte."""
    m = Modello()
    gronda, X, Z, sp = h - max(1.6, d * .05), w / 2, d / 2, .35
    luce = gronda - 1.9                                                    # altezza della porta
    n = max(3, round(w / 21))
    passo = w / n
    faccia(m["pavimento"], [(-X, .06, -Z), (-X, .06, Z), (X, .06, Z), (X, .06, -Z)], (0, 1, 0), 10.0)
    # pareti: fuori lamiera, dentro lamiera scura; timpani
    for s in (-1, 1):
        x0, x1 = (X - sp, X) if s > 0 else (-X, -X + sp)
        cassa(m["lamiera"], x0, x1, 0, gronda, -Z, Z, sopra=False, lati="e" if s > 0 else "o")
        cassa(m["interno"], x0, x1, 0, gronda, -Z, Z, sopra=False, lati="o" if s > 0 else "e")
        for mat, x, v in (("lamiera", s * X, s), ("interno", s * (X - sp), -s)):
            faccia(m[mat], [(x, gronda, -Z), (x, h, 0), (x, gronda, Z)], (v, 0, 0))
    cassa(m["lamiera"], -X, X, 0, gronda, Z - sp, Z, sopra=False, lati="n")
    cassa(m["interno"], -X, X, 0, gronda, Z - sp, Z, sopra=False, lati="s")
    y0, y1 = gronda - 2.4, gronda - 1.2                                    # finestre a nastro sul retro
    for i in range(int((w - 4) // 4)):
        x0, x1 = -X + 2.2 + i * 4, -X + 5.8 + i * 4
        for z, v in ((Z + .02, 1), (Z - sp - .02, -1)):
            m["deco"].faccia([(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)], casella("vetrata"), (0, 0, v))
    m.box = [(s * (X - .2), 1.5, 0, .5, 3, d) for s in (-1, 1)] + [(0, 1.5, Z - .8, w, 3, 1.7)]
    # architrave sopra le porte, binario, pilastri
    cassa(m["lamiera"], -X, X, luce, gronda, -Z, -Z + sp, sopra=False, sotto=True)
    scatola(m["deco"], -X, X, luce - .15, luce + .25, -Z - .55, -Z, "grigio_scuro", sotto=True)
    for i in range(n + 1):
        x = -X + i * passo
        x = min(max(x, -X + .4), X - .4)
        scatola(m["foglio"], x - .4, x + .4, 0, luce, -Z - .1, -Z + .7, "cemento")
    # ante: campate dispari chiuse, pari aperte con le ante accostate ai pilastri
    larga = passo - .8
    for i in range(n):
        x0 = -X + i * passo + .4
        ante = max(2, round(larga / 6))
        w1 = larga / ante
        chiuso = larga + .8 if i % 2 == 0 else w1 * .62
        m.box.append((x0 + (larga / 2 if i % 2 == 0 else chiuso / 2), 1.5, -Z - .2, chiuso, 3, .6))
        for a in range(ante):
            if i % 2 == 0:
                z, xa = -Z - .16 - .12 * (a % 2), x0 + a * w1
            else:                                                          # aperta: pacco di ante a sinistra, larghe la metà
                if a > 1:
                    break
                z, xa = -Z - .16 - .12 * a, x0
            cassa(m["portone"], xa, xa + w1 * (1 if i % 2 == 0 else .62), .05, luce, z - .05, z + .05, scala=(w1, luce), sopra=False)
    tetto(m, w, d, gronda, h)
    # capriate e neon
    nc = max(3, round(w / 13))
    for i in range(1, nc):
        x = -X + i * w / nc
        scatola(m["deco"], x - .14, x + .14, gronda - .55, gronda - .25, -Z + sp, Z - sp, "metallo", sotto=True)
        for s in (-1, 1):
            tubo(m["deco"], (x, gronda - .3, s * (Z - sp)), (x, h - .25, 0), .09, .09, "metallo", 4, False)
        for z in (-Z * .5, 0, Z * .5):
            tubo(m["deco"], (x, gronda - .4, z), (x, h - .3 - abs(z) / Z * (h - gronda), z), .06, .06, "metallo", 4, False)
        if i % 2:
            for z in (-Z * .55, 0, Z * .55):
                scatola(m["lanterna"], x - .9, x + .9, gronda - .72, gronda - .62, z - .14, z + .14, "faro", sotto=True)
    for i in range(1, nc, 2):
        m.luci.append((-X + i * w / nc, gronda - 1.2, 0))
    # dentro: scaffali e casse in fondo, linee gialle a terra; fuori il numero
    for i in range(int(w // 9)):
        x = -X + 4 + i * 9
        c = ("verde", "grigio", "legno", "giallo", "rosso")[i % 5]
        scatola(m["foglio"], x, x + 2.4, .06, 1.1 + .5 * (i % 3), Z - sp - 1.5, Z - sp - .3, c, stringi=.02)
        if i % 2:
            scatola(m["foglio"], x + 3, x + 4.1, .06, .95, Z - sp - 1.4, Z - sp - .4, "sacchi" if i % 4 == 1 else "arancio", stringi=.02)
    for x in (-X + 3, X - 3):
        faccia(m["deco"], [(x - .1, .075, -Z + 1), (x - .1, .075, Z - 3), (x + .1, .075, Z - 3), (x + .1, .075, -Z + 1)], (0, 1, 0), 1e6)
    cartello(m, 0, luce + (gronda - luce) / 2 + .1, -Z - .04, (0, 0, -1), 1.25, min(1.9, gronda - luce - .2), str(k))
    cartello(m, -X + 9, luce + (gronda - luce) / 2 + .1, -Z - .04, (0, 0, -1), 6.2, 1.36, "scuola")
    giallo(m)
    return m


def giallo(m):
    """Le strisce a terra fatte con faccia(...,1e6) prendono il giallo del foglio."""
    p = m["deco"]
    (u, v), _, (u1, v1), _ = casella("giallo")
    for i, q in enumerate(p.uv):
        if abs(q[0]) < 1e-3 and abs(q[1]) < 1e-3:
            p.uv[i] = ((u + u1) / 2, (v + v1) / 2)


def hangar_lungo(w, d):
    """La tettoia lunga davanti al piazzale dei jet: aperta verso -z, muro dietro, una colonna ogni 18 m."""
    m = Modello()
    X, Z = w / 2, d / 2
    davanti, dietro = 6.8, 5.2
    faccia(m["pavimento"], [(-X, .06, -Z), (-X, .06, Z), (X, .06, Z), (X, .06, -Z)], (0, 1, 0), 10.0)
    for x0, x1 in ((-X, -2.5), (2.5, X)):                                  # nella foto è in due metà
        cassa(m["lamiera"], x0, x1, 0, dietro, Z - .3, Z, sopra=False, lati="neo"); cassa(m["interno"], x0, x1, 0, dietro, Z - .3, Z, sopra=False, lati="s")
        q = [(x0 - .3, davanti, -Z - .8), (x0 - .3, dietro, Z + .3), (x1 + .3, dietro, Z + .3), (x1 + .3, davanti, -Z - .8)]
        nn = np.array((0, d, davanti - dietro))
        faccia(m["tetto"], [(a, b + .16, c) for a, b, c in q], nn); faccia(m["interno"], q, -nn)
        scatola(m["deco"], x0 - .3, x1 + .3, davanti - .32, davanti + .2, -Z - .9, -Z - .78, "blu", sotto=True)
        n = round((x1 - x0) / 18)
        m.box.append(((x0 + x1) / 2, 1.5, Z - .8, x1 - x0, 3, 1.7))
        for i in range(n + 1):
            x = min(max(x0 + i * (x1 - x0) / n, x0 + .25), x1 - .25)
            scatola(m["foglio"], x - .22, x + .22, 0, davanti - .3, -Z, -Z + .44, "bianco")
            scatola(m["deco"], x - .23, x + .23, 0, 1.1, -Z - .01, -Z + .45, "giallo_nero")
            scatola(m["deco"], x - .12, x + .12, dietro - .15, dietro + .2, -Z + .4, Z - .3, "metallo", sotto=True)
            if i < n:
                scatola(m["lanterna"], x + 7, x + 9, davanti - .75, davanti - .65, -Z * .3 - .12, -Z * .3 + .12, "faro", sotto=True)
                if i % 2 == 0:
                    m.luci.append((x + 8, davanti - 1.2, 0))
                scatola(m["foglio"], x + 3, x + 4.6, .06, 1.2, Z - 1.5, Z - .4, ("verde", "arancio", "grigio")[i % 3], stringi=.02)
    return m


def ricovero(w=19.0, d=15.5, h=6.4):
    """Ricovero ad arco per un jet, aperto davanti e dietro: volta di lamiera su due muretti di cemento."""
    m = Modello()
    X, Z, sp, muro = w / 2, d / 2, .22, 1.1
    for s in (-1, 1):
        scatola(m["foglio"], s * X - .35, s * X + .35, 0, muro, -Z, Z, "cemento")
    m.box = [(s * X, 1.5, 0, .9, 3, d) for s in (-1, 1)]
    A = np.linspace(0, math.pi, 13)
    arco = lambda r, z: [(math.cos(t) * (X - .1 + r), muro + math.sin(t) * (h - muro + r), z) for t in A]
    lung = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(arco(0, 0), arco(0, 0)[1:])])])
    for mat, r, s in (("tetto", sp, 1), ("interno", 0, -1)):
        pelle(m[mat], [arco(r, -Z), arco(r, 0), arco(r, Z)], [[(z / 2, l / 2) for l in lung] for z in (-Z, 0, Z)], lambda q, s_=s: s_ * np.array((q[0], q[1] - muro, 0)))
    for z, v in ((-Z, -1), (Z, 1)):                                        # testate della volta e costole
        a, b = arco(0, z), arco(sp, z)
        for i in range(12):
            m["deco"].faccia([a[i], b[i], b[i + 1], a[i + 1]], casella("metallo"), (0, 0, v))
    for z in (-Z * .5, 0, Z * .5):
        for a, b in zip(arco(-.08, z), arco(-.08, z)[1:]):
            tubo(m["deco"], a, b, .07, .07, "grigio_scuro", 4, False)
    scatola(m["lanterna"], -.8, .8, h - .42, h - .34, -.12, .12, "faro", sotto=True)
    m.luci.append((0, h - 1.2, 0))
    return m


def torre():
    """Torre di controllo, 24 m come nel catasto: palazzina a due piani, fusto quadrato, cabina ottagonale con i vetri inclinati."""
    m = Modello()
    k = m["caserma"]
    m.box = [(0, 1.5, 0, 22.2, 3, 14.2)]
    P1 = 6.6
    def muro(a, b, v):                                                     # campate intere da 3,6 m, due piani
        L = math.dist(a, b)
        n = max(1, round(L / 3.6))
        q = [(a[0], 0, a[1]), (a[0], P1, a[1]), (b[0], P1, b[1]), (b[0], 0, b[1])]
        k.faccia(q, [(0, 0), (0, 1), (n / 2, 1), (n / 2, 0)], v)
    X, Z = 11.0, 7.0
    muro((-X, -Z), (X, -Z), (0, 0, -1)); muro((X, -Z), (X, Z), (1, 0, 0)); muro((X, Z), (-X, Z), (0, 0, 1)); muro((-X, Z), (-X, -Z), (-1, 0, 0))
    scatola(m["foglio"], -X - .25, X + .25, P1, P1 + .5, -Z - .25, Z + .25, "panna", sopra="guaina", sotto=True)
    # fusto
    a, y1 = 3.1, 17.2
    for x0, x1, z0, z1, v in ((-a, a, -a, -a, (0, 0, -1)), (a, a, -a, a, (1, 0, 0)), (-a, a, a, a, (0, 0, 1)), (-a, -a, -a, a, (-1, 0, 0))):
        m["foglio"].faccia([(x0, P1, z0), (x0, y1, z0), (x1, y1, z1), (x1, P1, z1)], casella("panna"), v)
    for y in (9.2, 12.0, 14.8):
        scatola(m["deco"], -a - .04, a + .04, y - .12, y + .12, -a - .04, a + .04, "cemento")
        for v, s in (((0, 0, -1), -1), ((0, 0, 1), 1)):
            m["deco"].faccia([(-.6, y + .5, s * (a + .03)), (-.6, y + 1.7, s * (a + .03)), (.6, y + 1.7, s * (a + .03)), (.6, y + .5, s * (a + .03))], casella("vetrata"), v)
    # cabina: ballatoio, parapetto, vetri che si aprono verso l'alto, tetto
    ott = lambda r, y: [(math.cos(math.radians(22.5 + 45 * i)) * r, y, math.sin(math.radians(22.5 + 45 * i)) * r) for i in range(9)]
    def fascia(p, r0, y0, r1, y1_, col, dentro=False):
        A, B = ott(r0, y0), ott(r1, y1_)
        for i in range(8):
            c = (np.array(A[i]) + np.array(A[i + 1])) * ((-1) if dentro else 1); c[1] = 0
            p.faccia([A[i], B[i], B[i + 1], A[i + 1]], casella(col), c)
    def piatto(p, r, y, col, su=True):
        p.faccia(ott(r, y)[:8], [casella(col)[0]] * 8, (0, 1 if su else -1, 0))
    fascia(m["foglio"], 3.3, 16.2, 5.6, 17.2, "cemento"); fascia(m["foglio"], 5.6, 17.2, 5.6, 17.5, "cemento"); piatto(m["foglio"], 5.6, 17.5, "guaina")
    for i in range(8):
        A, B = ott(5.45, 17.5)[i], ott(5.45, 17.5)[i + 1]
        tubo(m["deco"], A, (A[0], 18.55, A[2]), .035, .035, "bianco", 4, False)
        for y in (18.0, 18.55):
            tubo(m["deco"], (A[0], y, A[2]), (B[0], y, B[2]), .03, .03, "bianco", 4, False)
    fascia(m["foglio"], 4.0, 17.5, 4.05, 18.3, "bianco"); fascia(m["foglio"], 4.05, 18.3, 4.6, 20.7, "vetro_torre")
    for A, B in zip(ott(4.07, 18.3)[:8], ott(4.63, 20.7)[:8]):
        tubo(m["deco"], A, B, .07, .07, "bianco", 4, False)
    fascia(m["foglio"], 5.0, 20.7, 5.0, 21.3, "blu"); piatto(m["foglio"], 5.0, 20.7, "grigio", False); piatto(m["foglio"], 5.0, 21.3, "guaina")
    scatola(m["deco"], -1.2, 1.2, 21.3, 22.3, -1.2, 1.2, "grigio", stringi=.1)
    for x, z, y in ((1.8, 1.4, 25.4), (-1.9, -1.2, 24.6), (-1.5, 2.0, 24.0)):
        tubo(m["deco"], (x, 21.3, z), (x, y, z), .06, .02, "rosso_bianco", 5, ripeti=2)
    tubo(m["lanterna"], (0, 22.3, 0), (0, 22.75, 0), .22, .2, "faro", 8)
    m.luci += [(0, 19.6, 0), (0, 23.0, 0)]
    disco(m, 0, 13.5, -a - .10, 1.7, .12)
    cartello(m, 0, P1 + 1.25, -Z - .06, (0, 0, -1), 6.4, 1.4, "nome")
    scatola(m["deco"], -3.25, 3.25, P1 + .5, P1 + 2.0, -Z - .04, -Z + .1, "cemento")
    # porta e pensilina davanti
    scatola(m["foglio"], -1.6, 1.6, 2.9, 3.1, -Z - 1.8, -Z, "cemento", sotto=True)
    m["deco"].faccia([(-1.1, 0, -Z - .03), (-1.1, 2.6, -Z - .03), (1.1, 2.6, -Z - .03), (1.1, 0, -Z - .03)], casella("vetrata"), (0, 0, -1))
    return m


def altana():
    """Altana di guardia: quattro gambe controventate, piano a 5,6 m, cabina blindata bassa, tetto e faro. Guarda verso +z."""
    m = Modello()
    H, L, G = 5.6, 1.35, 1.75
    m.box = [(0, 1.5, 0, 4.2, 3, 4.4)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            tubo(m["foglio"], (sx * G, 0, sz * G), (sx * L, H, sz * L), .10, .10, "verde", 6, False)
            scatola(m["foglio"], sx * G - .3, sx * G + .3, 0, .25, sz * G - .3, sz * G + .3, "cemento")
    f = lambda y: G + (L - G) * y / H
    for y0, y1 in ((.6, 2.9), (2.9, 5.2)):
        for s in (-1, 1):
            a, b = f(y0), f(y1)
            for t in (-1, 1):
                tubo(m["deco"], (-a * t, y0, s * a), (b * t, y1, s * b), .035, .035, "verde", 4, False)
                tubo(m["deco"], (s * a, y0, -a * t), (s * b, y1, b * t), .035, .035, "verde", 4, False)
            tubo(m["deco"], (-b, y1, s * b), (b, y1, s * b), .04, .04, "verde", 4, False); tubo(m["deco"], (s * b, y1, -b), (s * b, y1, b), .04, .04, "verde", 4, False)
    scatola(m["foglio"], -1.65, 1.65, H, H + .16, -1.65, 1.65, "legno", sotto=True)
    # parapetto: tre lati pieni, dietro il varco della scala
    y = H + .16
    scatola(m["foglio"], -1.65, 1.65, y, y + 1.05, 1.55, 1.65, "verde"); scatola(m["foglio"], -1.65, -1.55, y, y + 1.05, -1.65, 1.55, "verde"); scatola(m["foglio"], 1.55, 1.65, y, y + 1.05, -1.65, 1.55, "verde")
    scatola(m["foglio"], -1.55, -.45, y, y + 1.05, -1.65, -1.55, "verde"); scatola(m["foglio"], .45, 1.55, y, y + 1.05, -1.65, -1.55, "verde")
    scatola(m["deco"], -1.75, 1.75, y + .1, y + .75, 1.65, 1.86, "sacchi")
    for sx in (-1, 1):
        for sz in (-1, 1):
            tubo(m["deco"], (sx * 1.58, y, sz * 1.58), (sx * 1.58, y + 2.35, sz * 1.58), .05, .05, "verde", 5, False)
    B, C = [(-2, y + 2.3, -2), (2, y + 2.3, -2), (2, y + 2.3, 2), (-2, y + 2.3, 2)], (0, y + 3.0, 0)
    for i in range(4):
        a, b = B[i], B[(i + 1) % 4]
        q = casella("tetto_verde")
        m["foglio"].faccia([a, C, b], q[:3], (a[0] + b[0], 1.5, a[2] + b[2]))
        m["deco"].faccia([a, C, b], q[:3], (-(a[0] + b[0]), -1.5, -(a[2] + b[2])))
    # scala dietro, con le guardie
    for x in (-.3, .3):
        tubo(m["foglio"], (x, 0, -2.0), (x, y + .9, -1.72), .035, .035, "giallo", 4, False)
    for i in range(18):
        t = i / 18
        tubo(m["deco"], (-.3, .3 + 5.4 * t, -2.0 + .28 * t), (.3, .3 + 5.4 * t, -2.0 + .28 * t), .02, .02, "giallo", 4, False)
    tubo(m["deco"], (1.2, y + 1.05, 1.6), (1.2, y + 1.45, 1.6), .04, .04, "nero", 4, False)
    tubo(m["deco"], (1.2, y + 1.5, 1.4), (1.2, y + 1.44, 1.85), .16, .22, "nero", 8); tubo(m["lanterna"], (1.2, y + 1.44, 1.84), (1.2, y + 1.435, 1.88), .19, .19, "faro", 8)
    m.luci.append((1.2, y + 1.3, 2.6))
    return m


def corpo_guardia():
    """Guardiola al cancello: vetri su tre lati, tetto piano sporgente. Bocca (sportello) verso -z."""
    m = Modello()
    X, Z = 2.1, 3.0
    m.box = [(0, 1.5, 0, 4.4, 3, 6.2)]
    scatola(m["foglio"], -X, X, 0, 1.05, -Z, Z, "panna")
    scatola(m["foglio"], -X + .05, X - .05, 1.05, 2.45, -Z + .05, Z - .05, "vetrata"); scatola(m["foglio"], -X, X, 2.45, 2.9, -Z, Z, "panna", sotto=True)
    scatola(m["foglio"], -X - .6, X + .6, 2.9, 3.15, -Z - .8, Z + .6, "grigio_scuro", sopra="guaina", sotto=True)
    for x, z in ((-X, -Z), (X, -Z), (-X, Z), (X, Z), (0, -Z)):
        scatola(m["deco"], x - .09, x + .09, 1.0, 2.5, z - .09, z + .09, "panna")
    scatola(m["deco"], -X - .02, X + .02, .35, .55, -Z - .02, Z + .02, "blu")
    cartello(m, 0, 2.68, -Z - .03, (0, 0, -1), 1.6, .36, "scuola"); cartello(m, -X - .03, 1.75, 1.2, (-1, 0, 0), 1.5, .94, "armata"); cartello(m, X + .03, 1.75, 1.2, (1, 0, 0), 1.5, .94, "armata")
    tubo(m["deco"], (X - .4, 3.15, Z - .5), (X - .4, 8.2, Z - .5), .05, .03, "bianco", 6)           # asta con la bandiera
    for i, c in enumerate(("verde_bandiera", "bianco", "rosso")):
        for v in (-1, 1):
            m["deco"].faccia([(X - .4 - .02, 7.0, Z - .45 + i * .5), (X - .4 - .02, 8.1, Z - .45 + i * .5), (X - .4 - .02, 8.1, Z + .05 + i * .5), (X - .4 - .02, 7.0, Z + .05 + i * .5)], casella(c), (v, 0, 0))
    m.luci.append((0, 2.7, -Z - .5))
    return m


def portale(w=13.0):
    """Il portale dell'ingresso: due piloni e la trave con il nome, spartitraffico al centro. Verso -z si legge da fuori."""
    m = Modello()
    X = w / 2 + .5
    m.box = [(s * X, 1.5, 0, 1.3, 3, 1.5) for s in (-1, 1)] + [(0, .5, -.5, 1.0, 1, 8)]
    for s in (-1, 1):
        scatola(m["foglio"], s * X - .55, s * X + .55, 0, 6.4, -.7, .7, "panna", sopra="cemento"); scatola(m["deco"], s * X - .6, s * X + .6, 0, .9, -.75, .75, "cemento_scuro")
        cartello(m, s * X, 2.6, -.72, (0, 0, -1), .95, 1.5, "zona" if s < 0 else "armata")
    scatola(m["foglio"], -X, X, 5.0, 6.7, -.45, .45, "cemento", sotto=True)
    cartello(m, 0, 5.85, -.48, (0, 0, -1), 7.2, 1.55, "nome"); cartello(m, 0, 5.85, .48, (0, 0, 1), 7.2, 1.55, "scuola")
    scatola(m["foglio"], -.5, .5, 0, .22, -4.5, 3.5, "giallo_nero"); scatola(m["foglio"], -.2, .2, .22, 1.2, -4.2, -3.9, "giallo_nero")
    cartello(m, 0, 1.75, -4.25, (0, 0, -1), .8, .8, "stop"); tubo(m["deco"], (0, .2, -4.2), (0, 2.1, -4.2), .04, .04, "zinco", 5)
    for x in (-3.4, 3.4):
        scatola(m["lanterna"], x - .7, x + .7, 4.9, 4.99, -.15, .15, "faro", sotto=True); m.luci.append((x, 4.7, 0))
    return m


def sbarra():
    m = Modello()
    scatola(m["foglio"], -.24, .24, 0, 1.15, -.2, .2, "giallo_nero", sopra="nero")
    return m


def braccio(l=5.9):
    """Il braccio: gira attorno al suo capo (0, 0, 0) e da chiuso va verso +x."""
    m = Modello()
    for i in range(6):
        scatola(m["foglio"], i * l / 6, (i + 1) * l / 6, -.06, .06, -.03, .03, "rosso" if i % 2 else "bianco", sotto=True)
    scatola(m["foglio"], -.7, 0, -.16, .16, -.08, .08, "nero", sotto=True)
    return m


def faro():
    """Torre faro del piazzale, 16 m: sei proiettori verso +z."""
    m = Modello()
    scatola(m["foglio"], -.5, .5, 0, .5, -.5, .5, "cemento"); tubo(m["foglio"], (0, .5, 0), (0, 15.6, 0), .20, .10, "zinco", 8, False, ripeti=3)
    scatola(m["deco"], -1.8, 1.8, 15.5, 15.7, -.1, .1, "zinco", sotto=True)
    for i in range(6):
        x = -1.5 + i * .6
        scatola(m["deco"], x - .24, x + .24, 15.75, 16.25, -.05, .18, "grigio_scuro"); m["lanterna"].faccia([(x - .2, 15.78, .19), (x - .2, 16.2, .19), (x + .2, 16.2, .19), (x + .2, 15.78, .19)], casella("faro"), (0, 0, 1))
    m.luci.append((0, 15.4, .8))
    return m


def radar():
    """Radar d'avvicinamento: traliccio bianco e rosso con la palla in cima."""
    m = Modello()
    H, G, L = 11.0, 2.2, 1.5
    m.box = [(0, 1.5, 0, 8, 3, 6.4)]
    scatola(m["foglio"], -4, 4, 0, 3.0, -3.2, 3.2, "panna", sopra="guaina")
    for sx in (-1, 1):
        for sz in (-1, 1):
            tubo(m["foglio"], (sx * G, 3, sz * G), (sx * L, H, sz * L), .11, .11, "rosso_bianco", 5, False, ripeti=2)
    f = lambda y: G + (L - G) * (y - 3) / (H - 3)
    for i in range(4):
        y0, y1 = 3 + i * 2, 5 + i * 2
        a, b = f(y0), f(y1)
        for s in (-1, 1):
            t = 1 if i % 2 else -1
            tubo(m["deco"], (-a * t, y0, s * a), (b * t, y1, s * b), .05, .05, "rosso" if i % 2 else "bianco", 4, False); tubo(m["deco"], (s * a, y0, -a * t), (s * b, y1, b * t), .05, .05, "rosso" if i % 2 else "bianco", 4, False)
    scatola(m["foglio"], -2.2, 2.2, H, H + .25, -2.2, 2.2, "griglia", sotto=True)
    sfera(m["foglio"], (0, H + 3.0, 0), 2.9, "bianco")
    tubo(m["lanterna"], (0, H + 5.85, 0), (0, H + 6.2, 0), .12, .1, "faro", 6)
    m["deco"].faccia([(-.6, 0, -3.23), (-.6, 2.2, -3.23), (.6, 2.2, -3.23), (.6, 0, -3.23)], casella("verde"), (0, 0, -1))
    return m


def sfera(p, c, r, colore, da=-.95):
    (u0, v0), (_, v1), (u1, _), _ = casella(colore)
    L = np.linspace(math.asin(da), math.pi / 2, 8)
    righe = [[(c[0] + r * math.cos(l) * math.cos(t), c[1] + r * math.sin(l), c[2] + r * math.cos(l) * math.sin(t)) for t in np.linspace(0, math.tau, 13)] for l in L]
    pelle(p, righe, [[(u0 + (u1 - u0) * k / 12, v0 + (v1 - v0) * i / 7) for k in range(13)] for i in range(8)], lambda q: q - np.array(c))


def serbatoio():
    """Torre dell'acqua a fungo, 27 m, a scacchi bianchi e rossi come tutti gli ostacoli vicini a una pista."""
    m = Modello()
    m.box = [(0, 1.5, 0, 5.2, 3, 5.2)]
    tubo(m["foglio"], (0, 0, 0), (0, 18.5, 0), 1.9, 1.5, "cemento", 12, False, ripeti=3); scatola(m["foglio"], -2.6, 2.6, 0, .4, -2.6, 2.6, "cemento_scuro")
    tubo(m["foglio"], (0, 18.0, 0), (0, 20.6, 0), 1.6, 5.2, "cemento", 14, False)
    tubo(m["foglio"], (0, 20.6, 0), (0, 25.4, 0), 5.2, 5.2, "scacchi", 14, False); tubo(m["foglio"], (0, 25.4, 0), (0, 26.6, 0), 5.2, .8, "cemento", 14)
    tubo(m["lanterna"], (0, 26.6, 0), (0, 27.1, 0), .15, .12, "faro", 6)
    for i in range(3):
        m["deco"].faccia([(-.5, .4 + i * 6, -1.93 + i * .12), (-.5, 2.2 + i * 6, -1.90 + i * .12), (.5, 2.2 + i * 6, -1.90 + i * .12), (.5, .4 + i * 6, -1.93 + i * .12)], casella("verde" if i == 0 else "vetrata"), (0, 0, -1))
    m.luci.append((0, 27.4, 0))
    return m


def manica():
    m = Modello()
    tubo(m["foglio"], (0, 0, 0), (0, 6.2, 0), .08, .05, "rosso_bianco", 6, ripeti=2)
    P = [(0, 6.1, .1), (.05, 6.0, .9), (.1, 5.82, 1.7), (.12, 5.55, 2.5), (.12, 5.2, 3.2)]
    R = (.42, .38, .33, .27, .2)
    for i in range(4):
        tubo(m["deco"], P[i], P[i + 1], R[i], R[i + 1], "bianco" if i % 2 else "arancio", 8, False)
    p = m["deco"]                                                           # si vede anche dentro
    p.t += [q for i in range(0, len(p.t), 3) for q in (p.t[i], p.t[i + 2], p.t[i + 1])]
    return m


def camion():
    """Camion militare a tre assi, lungo 7,2 m, col telone. Muso verso -z (come le bocche degli hangar)."""
    m = Modello()
    p, W = m["foglio"], 1.22
    m.box = [(0, 1.5, 0, 2.6, 3, 7.3)]
    scatola(p, -.5, .5, .72, .95, -3.4, 3.5, "nero", sotto=True)
    scatola(p, -W, W, .75, 1.75, -3.5, -1.5, "verde", sotto=True); scatola(p, -W, W, 1.75, 2.65, -3.42, -1.5, "verde", stringi=.12)
    scatola(m["deco"], -W + .1, W - .1, 1.86, 2.46, -3.47, -3.30, "vetrata")
    for s in (-1, 1):
        m["deco"].faccia([(s * (W - .04), 1.85, -3.0), (s * (W - .1), 2.45, -2.95), (s * (W - .1), 2.45, -2.0), (s * (W - .04), 1.85, -2.0)], casella("vetrata"), (s, 0, 0))
        scatola(m["deco"], s * .85 - .16, s * .85 + .16, 1.0, 1.26, -3.56, -3.49, "faro")
        for z in (-2.55, 1.25, 2.55):
            tubo(p, (s * .78, .54, z), (s * 1.2, .54, z), .54, .54, "gomma", 12); tubo(m["deco"], (s * 1.19, .54, z), (s * 1.215, .54, z), .26, .26, "verde_scuro", 8)
        scatola(p, s * W - .06, s * W + .06, 1.05, 1.65, -1.3, 3.55, "verde_scuro")
    scatola(m["deco"], -W, W, .62, .95, -3.62, -3.48, "verde_scuro", sotto=True)
    scatola(p, -W, W, .95, 1.08, -1.3, 3.55, "legno", sotto=True); scatola(p, -W, W, 1.05, 1.65, 3.5, 3.6, "verde_scuro"); scatola(p, -W, W, 1.05, 1.65, -1.35, -1.25, "verde_scuro")
    A = [(-W, 1.6), (-W, 2.5), (-.8, 2.95), (0, 3.05), (.8, 2.95), (W, 2.5), (W, 1.6)]
    q = casella("telone")
    for (x0, y0), (x1, y1) in zip(A, A[1:]):
        for i in range(3):
            z0, z1 = -1.3 + i * 1.62, -1.3 + (i + 1) * 1.62
            p.faccia([(x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0)], q, (x0 + x1, .6 if abs(x0 + x1) < 2.3 else 0, 0))
    for z, v in ((-1.3, -1), (3.56, 1)):
        p.faccia([(x, y, z) for x, y in A], [((q[0][0] + (q[2][0] - q[0][0]) * (x + W) / (2 * W)), q[0][1] + (q[1][1] - q[0][1]) * (y - 1.6) / 1.45) for x, y in A], (0, 0, v))
    return m


def palo_cartello():
    """Il cartello giallo della rete: verso -z si legge da fuori."""
    m = Modello()
    cartello(m, 0, 1.75, -.03, (0, 0, -1), 1.3, .82, "zona"); m["deco"].faccia([(-.65, 1.34, .0), (-.65, 2.16, .0), (.65, 2.16, .0), (.65, 1.34, .0)], casella("zinco"), (0, 0, 1))
    return m


def jersey():
    m = Modello()
    m.box = [(0, .5, 0, 3, 1, .7)]
    P = [(-.30, 0), (-.30, .1), (-.14, .35), (-.08, .85), (.08, .85), (.14, .35), (.30, .1), (.30, 0)]
    q = casella("cemento")
    for (z0, y0), (z1, y1) in zip(P, P[1:]):
        m["foglio"].faccia([(-1.5, y0, z0), (-1.5, y1, z1), (1.5, y1, z1), (1.5, y0, z0)], q, (0, .3 if y0 == y1 else .05, z0 + z1))
    for s in (-1, 1):
        m["foglio"].faccia([(s * 1.5, y, z) for z, y in P], [q[0]] * 8, (s, 0, 0))
    scatola(m["deco"], -1.0, 1.0, .5, .68, -.135, .135, "rosso_bianco")
    return m


def monumento():
    """Il vecchio jet sul piedistallo davanti alla palazzina comando, col muso all'insù: ogni base ne ha uno."""
    m = Modello()
    jet(m)
    m.box = [(0, 1.5, 0, 5.2, 3, 5.2)]
    a = math.radians(16)
    for p in m.p.values():
        for l, sposta in ((p.v, True), (p.n, False)):
            for i, q in enumerate(l):
                y, z = q[1] - (1.5 if sposta else 0), q[2]
                l[i] = np.array((q[0], y * math.cos(a) + z * math.sin(a) + (5.2 if sposta else 0), -y * math.sin(a) + z * math.cos(a)))
    scatola(m["foglio"], -2.6, 2.6, 0, .5, -2.6, 2.6, "cemento"); scatola(m["foglio"], -.55, .55, .5, 4.75, -.8, .5, "panna", stringi=.12)
    disco(m, 0, 1.75, -.83, .42, .09)
    m.luci.append((0, 1.2, -2.2))
    return m


def paracadute():
    """Vela aperta sopra chi è appeso: origine ai suoi piedi, dodici spicchi bianchi e arancio, funi fino alle spalle."""
    m = Modello()
    giri = [(0.0, 7.75), (1.25, 7.55), (2.2, 6.95), (2.75, 6.1), (2.7, 5.55)]     # raggio, quota: dalla cima al bordo
    S = 12
    P = lambda i, k: np.array((giri[k][0] * math.cos(i / S * math.tau), giri[k][1], giri[k][0] * math.sin(i / S * math.tau)))
    for i in range(S):
        q = casella("arancio" if i % 2 else "bianco")
        for k in range(len(giri) - 1):
            a, b, c, e = P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)
            fuori = (a + b + c + e) / 4 - np.array((0, 5.6, 0))
            pp, uv = ([a, c, e], q[:3]) if k == 0 else ([a, b, c, e], q)
            m["deco"].faccia(pp, uv, fuori)
            m["deco"].faccia(pp, uv, -fuori)
        if i % 2 == 0:
            spalla = (0.2 if P(i, 4)[0] > 0 else -0.2, 1.42, 0.0)
            tubo(m["deco"], spalla, P(i, 4), .012, .012, "bianco", 3, False)
    m.scrivi("aer_paracadute")


def main():
    for f in (foglio, lamiera, portone, caserma, cemento, pista, stemma_grande, cartelli, livrea):
        f()
    base = json.load(open(os.path.join(RES, "aeroporto.json"), encoding="utf-8"))
    for q in base["modelli"]:
        if q["n"].startswith("aer_hangar_"):
            (hangar_lungo(q["a"], q["b"]) if q["n"].endswith("lungo") else hangar(int(q["n"][-1]), q["a"], q["b"], q["h"])).scrivi(q["n"])
    armato = jet()
    gondole(armato)
    armato.scrivi("aer_jet")
    jet(carrello=True).scrivi("aer_jet_carrello")
    for f, n in ((ricovero, "ricovero"), (torre, "torre"), (altana, "altana"), (corpo_guardia, "corpo_guardia"), (portale, "portale"), (sbarra, "sbarra"), (braccio, "sbarra_braccio"), (faro, "faro"),
                 (radar, "radar"), (serbatoio, "serbatoio"), (manica, "manica"), (camion, "camion"), (palo_cartello, "cartello"), (jersey, "jersey"), (monumento, "monumento")):
        f().scrivi("aer_" + n)
    paracadute()


if __name__ == "__main__":
    main()
