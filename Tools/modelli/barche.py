#!/usr/bin/env python3
"""
Barche ormeggiate e pezzi di porto, senza Blender (numpy e pillow):

    python3 Tools/modelli/barche.py

  Props/barca_<tipo>_<n>.json          gozzi, gommoni, motoscafi, cabinati, barche a vela, pescherecci (100-450 triangoli l'una)
  Props/porto_*.json, masso_1..5.json  bitta, colonnina del pontile, fanali rosso e verde, massi della scogliera
  Textures/props/barche.png            una texture sola per tutte (caselle di colore): tutte le barche dello stesso tipo
                                       si disegnano con un comando solo
  Textures/{banchina,scoglio,battigia,sabbia,piazzale,pontile,schiuma}.png   la riva (World/Riva.cs) e il tavolato dei pontili
  Textures/mura.png                    le mura di Gallipoli vecchia (World/Mura.cs)

Assi come nel gioco: z verso prua, x a destra, y in alto con lo zero al pelo dell'acqua (per i pezzi di porto: a terra).
Le lunghezze stanno anche in Tools/porti.py (BARCHE): se cambiano qui vanno cambiate là.
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from binario import Pezzo  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")
LATO, N = 32, 8                                      # caselle dell'atlante: 8 x 8 da 32 pixel
CASELLE = {
    "bianco": (232, 232, 226), "crema": (226, 214, 184), "blu": (34, 72, 138), "celeste": (96, 160, 196), "rosso": (168, 44, 36),
    "verde": (38, 112, 78), "giallo": (222, 178, 58), "gomma": (150, 154, 158), "gomma_scura": (66, 70, 76), "nero": (34, 36, 40),
    "legno": (164, 116, 70), "legno_scuro": (104, 68, 40), "sotto_blu": (28, 48, 82), "sotto_rosso": (112, 36, 30),
    "vetro": (40, 58, 70), "metallo": (176, 180, 182), "telo_blu": (38, 64, 116), "telo_crema": (206, 196, 168), "rete": (44, 92, 82),
    "arancio": (224, 102, 36), "ponte": (212, 212, 204), "teak": (170, 128, 84), "tenda": (238, 238, 230), "boa": (224, 102, 36),
    "finestrini": (232, 232, 226), "corda": (190, 170, 128), "interno": (206, 206, 196), "ghisa": (58, 54, 52), "ferro_rosso": (176, 40, 32),
    "ferro_verde": (30, 120, 66), "cassetta": (70, 120, 170), "vela": (236, 232, 218),
}
NOMI = list(CASELLE)


# ------------------------------------------------------------------ texture

def rumore(w, h, celle, seme):
    """Rumore morbido che si ripete ai bordi, 0..1."""
    g = np.random.default_rng(seme).random((max(1, celle * h // w), celle)).astype(np.float32)
    im = Image.fromarray(np.tile(g, (3, 3))).resize((w * 3, h * 3), Image.BICUBIC)
    return np.clip(np.asarray(im)[h:2 * h, w:2 * w], 0, 1)


def nuvole(w, h, celle, seme, passi=4):
    return sum(rumore(w, h, celle * 2 ** k, seme + k) * .5 ** (k + 1) for k in range(passi)) / (1 - .5 ** passi)


def salva(a, nome):
    if not isinstance(a, Image.Image):
        a = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    a.save(os.path.join(RES, "Textures", nome + ".png"), optimize=True)


def atlante():
    im = Image.new("RGB", (N * LATO, N * LATO), (128, 128, 128))
    rng = np.random.default_rng(3)
    for i, n in enumerate(NOMI):
        a = np.ones((LATO, LATO, 3)) * CASELLE[n]
        a *= 1 + .05 * (rumore(LATO, LATO, 5, 40 + i)[..., None] - .5) + rng.normal(0, .012, (LATO, LATO, 1))
        if n in ("bianco", "crema", "blu", "celeste", "rosso", "verde", "giallo", "finestrini"):   # sporco verso l'acqua
            a *= (1 - .16 * np.clip((np.arange(LATO) - 18) / 14, 0, 1) ** 1.5)[:, None, None]
        if n in ("legno", "teak", "legno_scuro"):
            a[::6] *= .72
            a *= 1 + .10 * (rumore(LATO, LATO, 3, 90 + i).mean(1)[:, None, None] - .5)
        if n == "rete":
            a[(np.add.outer(np.arange(LATO), np.arange(LATO)) % 5 == 0)] *= .55
        if n == "corda":
            a[(np.add.outer(np.arange(LATO), np.arange(LATO)) % 6 < 2)] *= .7
        if n == "tenda":
            a[:, (np.arange(LATO) // 4) % 2 == 0] = (44, 86, 150)
        if n in ("telo_blu", "telo_crema", "vela"):
            a *= (1 + .10 * np.sin(np.arange(LATO) * .78))[None, :, None]
        c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(c)
        if n == "finestrini":
            for x in (2, 12, 22):
                d.rectangle((x, 8, x + 8, 18), fill=(38, 54, 66), outline=(120, 124, 126))
        im.paste(c, ((i % N) * LATO, (i // N) * LATO))
    salva(im, "props/barche")


def banchina():
    """In su: 3 m di muro (0-0,5), cordolo (0,5-0,625), lastroni (0,625-1). Di lato 4 m che si ripetono."""
    S, r = 256, random.Random(4)
    im = Image.new("RGB", (S, S), (150, 142, 126))
    d = ImageDraw.Draw(im)
    pietra = lambda k: tuple(int(v * k) for v in (190, 178, 154))
    for f in range(6):                                                   # muro: conci da 50 cm
        x = -r.randint(0, 40)
        while x < S:
            l = r.choice((38, 46, 54, 64))
            y = 128 + f * 21.4
            if x + l > S - 12:
                l = S - x
            d.rectangle((x + 1, y + 1, x + l - 1, y + 20), fill=pietra(r.uniform(.86, 1.04)))
            x += l
    for x in range(0, S, 64):                                            # cordolo: pezzi da 1 m
        d.rectangle((x + 1, 97, x + 62, 127), fill=pietra(r.uniform(1.06, 1.14)))
    for y, passo in ((0, 85.33), (32, 64), (64, 85.33)):                 # lastroni
        x = 0
        while x < S - 1:
            d.rectangle((x + 1, y + 1, x + passo - 1, y + 31), fill=pietra(r.uniform(.94, 1.08)))
            x += passo
    a = np.asarray(im, float)
    a = a * (.84 + .32 * nuvole(S, S, 5, 11)[..., None]) + np.random.default_rng(1).normal(0, 4, (S, S, 1))
    prof = np.clip((np.arange(S) - 128) / 128 * 3, 0, 3)[:, None] + .16 * (nuvole(S, S, 6, 21) - .5)      # metri sotto il bordo
    alghe = (np.clip((prof - .38) / .14, 0, 1) * (np.arange(S)[:, None] >= 128))[..., None]
    a = a * (1 - .62 * alghe) + np.array((62, 74, 44)) * .55 * alghe
    colature = (np.clip(nuvole(S, S, 9, 31)[60:61] - .52, 0, 1) * 2.2 * ((np.arange(S)[:, None] >= 128) & (prof < .6)))[..., None]
    salva(a * (1 - .35 * colature), "banchina")


def scoglio():
    """In su: 0 verso terra, 1 sott'acqua. Calcare bucherellato, poi la fascia scura bagnata e le alghe. Di lato 6 m."""
    W, H = 256, 256
    n, f = nuvole(W, H, 5, 7, 5), nuvole(W, H, 22, 17, 3)
    a = np.array((160, 148, 128.)) * (.62 + .72 * n)[..., None]
    a *= (1 - .32 * np.clip((.40 - f) / .10, 0, 1))[..., None]            # buchi
    a *= (1 + .22 * np.clip((f - .60) / .1, 0, 1))[..., None]             # creste chiare
    v = np.linspace(1, 0, H)[:, None] + .10 * (nuvole(W, H, 7, 27) - .5)  # riga in alto dell'immagine = v 1
    bagnato = (np.clip((v - .47) / .05, 0, 1))[..., None]
    a = a * (1 - .52 * bagnato) + np.array((52, 58, 34)) * .30 * bagnato
    a = a * (1 - .35 * np.clip((v - .62) / .2, 0, 1)[..., None])
    salva(a + np.random.default_rng(5).normal(0, 5, (H, W, 1)), "scoglio")


def battigia():
    """In su: 0 sabbia asciutta, 0,45 l'orlo dell'acqua, 1 al largo."""
    W, H = 256, 256
    v = np.linspace(1, 0, H)[:, None] + .035 * (nuvole(W, H, 4, 8) - .5)
    a = np.ones((H, W, 3)) * (198, 178, 140)
    a *= (.90 + .20 * nuvole(W, H, 9, 3, 4))[..., None]
    umido = np.clip((v - .33) / .05, 0, 1)[..., None]
    a = a * (1 - umido * (.30, .32, .34))
    fondo = np.clip((v - .52) / .3, 0, 1)[..., None]
    a = a * (1 - fondo) + np.array((178, 172, 138)) * (.92 + .16 * nuvole(W, H, 12, 41)[..., None]) * fondo
    r = np.random.default_rng(6)
    sassi = Image.fromarray(np.clip(a + r.normal(0, 5, (H, W, 1)), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(sassi)
    for _ in range(240):                                                 # conchiglie e posidonia secca lungo l'orlo
        x, y = r.integers(0, W), int(np.clip(r.normal(H * .665, 5), 0, H - 1))
        d.point((x, y), fill=[(236, 228, 206), (92, 74, 50), (70, 56, 38)][r.integers(0, 3)])
    salva(sassi, "battigia")


def sabbia():
    """Sabbia asciutta, 6 m che si ripetono: la stessa tinta di quella della battigia."""
    a = np.ones((256, 256, 3)) * (198, 178, 140)
    a *= (.90 + .20 * nuvole(256, 256, 5, 13, 5))[..., None]
    a *= (1 - .08 * np.clip((.46 - nuvole(256, 256, 24, 23, 3)) / .2, 0, 1))[..., None]      # orme e buche
    salva(a + np.random.default_rng(8).normal(0, 5, (256, 256, 1)), "sabbia")


def piazzale():
    """Piazzali e moli: cemento vecchio chiaro, gettato a campi da 5 m. Poco contrasto: su un porto intero si ripete tanto."""
    S = 256
    a = np.ones((S, S, 3)) * (184, 174, 154)
    a *= (.93 + .14 * nuvole(S, S, 3, 111, 5))[..., None]
    a *= (1 - .06 * np.clip((.45 - nuvole(S, S, 14, 121, 3)) / .2, 0, 1))[..., None]
    for k, tono in ((0, 1.0), (1, .975)):                                # due campi appena diversi
        a[k * 128:k * 128 + 128, :128] *= tono
        a[k * 128:k * 128 + 128, 128:] *= 1.975 - tono
    giunto = np.ones((S, S))
    for g in (0, 128):
        giunto[g] *= .84
        giunto[:, g] *= .84
    a *= giunto[..., None]
    salva(a + np.random.default_rng(28).normal(0, 4, (S, S, 1)), "piazzale")


def mura():
    """Mura di città in carparo: 4 x 4 m che si ripetono, corsi da 33 cm, conci consumati dal sale, macchie scure di licheni."""
    S, r = 256, random.Random(17)
    im = Image.new("RGB", (S, S), (122, 108, 82))
    d = ImageDraw.Draw(im)
    for f in range(12):
        y0, y1 = round(f * S / 12), round((f + 1) * S / 12) - 1
        tagli, x = [], r.randint(4, 40)
        while x < S - 14:
            tagli.append(x)
            x += r.choice((30, 36, 42, 48, 56))
        for i, x in enumerate(tagli):
            fine = tagli[i + 1] if i + 1 < len(tagli) else tagli[0] + S
            k = r.uniform(.92, 1.06)
            c = tuple(int(v * k) for v in r.choice(((192, 170, 128), (186, 162, 118), (192, 174, 136), (180, 162, 128))))
            for sposta in (0, -S):
                d.rectangle((x + 1 + sposta, y0 + 1, fine - 1 + sposta, y1), fill=c)
    a = np.asarray(im, float)
    n, f = nuvole(S, S, 4, 81, 5), nuvole(S, S, 26, 91, 3)
    a *= (.84 + .32 * n)[..., None]
    a *= (1 - .22 * np.clip((.46 - f) / .22, 0, 1))[..., None]            # alveoli del sale
    a *= (1 + .10 * np.clip((f - .60) / .1, 0, 1))[..., None]
    scuro = np.clip((nuvole(S, S, 5, 101, 5) - .46) / .30, 0, 1)[..., None] * .42
    a = a * (1 - scuro) + np.array((86, 82, 66)) * scuro
    salva(a + np.random.default_rng(18).normal(0, 4, (S, S, 1)), "mura")


def pontile():
    """Tavolato di traverso: 2 m che si ripetono, le tavole vanno da un bordo all'altro."""
    r = random.Random(9)
    a = np.zeros((128, 128, 3))
    for k in range(16):
        a[k * 8:k * 8 + 8] = np.array((150, 128, 102)) * r.uniform(.84, 1.10)
        a[k * 8 + 7] *= .42
    a *= (.86 + .28 * rumore(128, 128, 3, 2).T)[..., None]
    a[:, 10] *= .7
    a[:, 117] *= .7
    salva(a + np.random.default_rng(7).normal(0, 5, (128, 128, 1)), "pontile")


def schiuma():
    """Bollicine: R grana grossa, G grana fine, B filamenti. Lo shader Salento/Schiuma le fa scorrere e le ritaglia."""
    S = 256
    g, f = nuvole(S, S, 6, 50, 4), nuvole(S, S, 18, 60, 3)
    fil = 1 - np.abs(nuvole(S, S, 9, 70, 3) - .5) * 5
    norma = lambda x: np.clip((x - x.mean()) / (x.std() * 4) + .5, 0, 1)
    salva(np.stack([norma(g), norma(f), np.clip(fil, 0, 1)], 2) * 255, "schiuma")


# ------------------------------------------------------------------ costruzione

def casella(n, m=1.4):
    """Angoli della casella: (in basso a sinistra, in alto a sinistra, in alto a destra, in basso a destra)."""
    i = NOMI.index(n)
    x, y, S = (i % N) * LATO, (i // N) * LATO, N * LATO
    x0, x1, y0, y1 = (x + m) / S, (x + LATO - m) / S, 1 - (y + LATO - m) / S, 1 - (y + m) / S
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def nastro(p, righe, colore, verso):
    """Superficie fra due o più file di punti (stessa lunghezza), con le normali ammorbidite. 'verso' = punto da cui si guarda."""
    R = np.array(righe, float)
    h, w = R.shape[:2]
    (u0, v0), (_, v1), (u1, _), _ = casella(colore)
    norm, facce = np.zeros_like(R), []
    for r in range(h - 1):
        for c in range(w - 1):
            for t in (((r, c), (r + 1, c), (r + 1, c + 1)), ((r, c), (r + 1, c + 1), (r, c + 1))):
                n = np.cross(R[t[1]] - R[t[0]], R[t[2]] - R[t[0]])
                if np.linalg.norm(n) < 1e-6:
                    continue
                facce.append((t, n))
    if not facce:
        return
    segno = sum(float(np.dot(n, np.asarray(verso, float) - R[t[0]] if len(verso) == 3 else verso)) for t, n in facce)
    base = len(p.v)
    for t, n in facce:
        n = n if segno >= 0 else -n
        for q in t:
            norm[q] += n
        a, b, c = (base + q[0] * w + q[1] for q in t)
        p.t += [a, b, c] if segno >= 0 else [a, c, b]
    l = np.linalg.norm(norm, axis=2, keepdims=True)
    norm = np.where(l > 1e-9, norm / np.maximum(l, 1e-9), (0, 1, 0))
    for r in range(h):
        for c in range(w):
            p.v.append(R[r, c]); p.n.append(norm[r, c]); p.uv.append((u0 + (u1 - u0) * c / max(1, w - 1), v0 + (v1 - v0) * r / max(1, h - 1)))


def scatola(p, x0, x1, y0, y1, z0, z1, colore, sopra=None, sotto=False, fianchi=None, stringi=0.0):
    """Parallelepipedo; 'stringi' accorcia la faccia in alto da tutti i lati."""
    s, c, k, f = stringi, casella(colore), casella(sopra or colore), casella(fianchi or colore)
    A = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
    B = [(x0 + s, y1, z0 + s), (x1 - s, y1, z0 + s), (x1 - s, y1, z1 - s), (x0 + s, y1, z1 - s)]
    p.faccia([B[0], B[3], B[2], B[1]], k, (0, 1, 0))
    if sotto:
        p.faccia([A[0], A[3], A[2], A[1]], c, (0, -1, 0))
    for i, v, u in ((0, (0, 0, -1), c), (1, (1, 0, 0), f), (2, (0, 0, 1), c), (3, (-1, 0, 0), f)):
        j = (i + 1) % 4
        p.faccia([A[i], B[i], B[j], A[j]], u, v)


def tubo(p, a, b, ra, rb, colore, lati=6, tappo=True):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    (u0, v0), (_, v1), (u1, _), _ = casella(colore)
    i = len(p.v)
    for k in range(lati + 1):
        n = u * math.cos(k / lati * math.tau) + v * math.sin(k / lati * math.tau)
        for q, r, t in ((a, ra, v0), (b, rb, v1)):
            p.v.append(q + n * r); p.n.append(n); p.uv.append((u0 + (u1 - u0) * k / lati, t))
    for k in range(lati):
        q = i + k * 2
        giro = np.dot(np.cross(p.v[q + 1] - p.v[q], p.v[q + 3] - p.v[q]), p.n[q] + p.n[q + 2])
        if giro < 0:
            p.t += [q, q + 3, q + 1, q, q + 2, q + 3]
        else:
            p.t += [q, q + 1, q + 3, q, q + 3, q + 2]
    if tappo:
        c = casella(colore)[0]
        p.faccia([p.v[i + k * 2 + 1] for k in range(lati)], [c] * lati, d)


def budello(p, punti, raggi, colore, lati=6):
    """Tubo che segue una spezzata senza aprirsi agli angoli (i tubolari del gommone)."""
    P = [np.asarray(q, float) for q in punti]
    (u0, v0), (_, v1), (u1, _), _ = casella(colore)
    i = len(p.v)
    for k, (q, ra) in enumerate(zip(P, raggi)):
        d = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 1, 0))
        u /= np.linalg.norm(u)
        v = np.cross(u, d)
        for j in range(lati + 1):
            n = u * math.cos(j / lati * math.tau) + v * math.sin(j / lati * math.tau)
            p.v.append(q + n * ra); p.n.append(n); p.uv.append((u0 + (u1 - u0) * k / (len(P) - 1), v0 + (v1 - v0) * j / lati))
    for k in range(len(P) - 1):
        for j in range(lati):
            a = i + k * (lati + 1) + j
            b = a + lati + 1
            for t in ((a, b, b + 1), (a, b + 1, a + 1)):
                n = np.cross(p.v[t[1]] - p.v[t[0]], p.v[t[2]] - p.v[t[0]])
                p.t += t if np.dot(n, p.n[a] + p.n[b + 1]) > 0 else (t[0], t[2], t[1])


class Scafo:
    """Scafo a sezioni. t = 0 a poppa, 1 a prua; bordo(t) altezza sull'acqua; largo(t) mezza larghezza (0..1)."""

    def __init__(self, p, L, W, bordo, punta=False, stazioni=8, slancio=.45, pesca=.4, fianco="bianco", fascia="blu", sotto="sotto_blu", orlo="legno", alta=.16, tondo=2.4):
        self.p, self.L, self.W, self.bordo, self.punta, self.slancio, self.tondo = p, L, W, bordo, punta, slancio, tondo
        self.T = [i / (stazioni - 1) for i in range(stazioni)]
        self.T = sorted({*self.T[:-1], .93, 1.0})
        for lato in (-1, 1):
            R = [[], [], [], [], []]
            for t in self.T:
                h, w = bordo(t), self.mezza(t)
                su = 1 - .75 * max(0, (t - .72) / .28) ** 2 - (.7 * max(0, (.2 - t) / .2) ** 2 if punta else 0)
                for k, (x, y) in enumerate(((0.0, -pesca * su), (w * .86, -.10), (w * .95, h * .45), (w * .985, h - alta), (w, h))):
                    R[k].append((lato * x, y, self.z(t, y / h)))
            via = (lato * 50, 0, 0)
            nastro(p, R[:2], sotto, via)
            nastro(p, R[1:4], fianco, via)
            nastro(p, R[3:5], fascia, via)
            self.orlo = orlo
            nastro(p, [R[4], self.riga(lato, .07)], orlo, (0, 50, 0))
        if not punta:                                                     # specchio di poppa
            h, w = bordo(0), self.mezza(0)
            c = casella(fianco)
            p.faccia([(-w * .86, -.10, self.z(0, 0)), (-w, h, self.z(0, 1)), (w, h, self.z(0, 1)), (w * .86, -.10, self.z(0, 0))], c, (0, 0, -1))

    def mezza(self, t):
        w = 1 - max(0, (t - .42) / .58) ** self.tondo
        if self.punta:
            w *= 1 - max(0, (.40 - t) / .40) ** (self.tondo + .4)
        else:
            w *= 1 - .14 * max(0, (.4 - t) / .4) ** 1.5
        return max(.012, w) * self.W / 2

    def z(self, t, a):
        a = max(-.2, min(1, a))
        k = self.slancio * (1 - a) * max(0, (t - .6) / .4) ** 2 - (self.slancio * .6 * (1 - a) * max(0, (.3 - t) / .3) ** 2 if self.punta else 0)
        return (t - .5) * self.L - k

    def riga(self, lato, dentro, giu=0.0, quota=None, da=0, a=1):
        """Punti lungo il bordo, rientrati di 'dentro' e abbassati di 'giu' (o a una quota fissa)."""
        q = []
        for t in self.T:
            if t < da - 1e-6 or t > a + 1e-6:
                continue
            y = self.bordo(t) - giu if quota is None else quota
            q.append((lato * max(0.004, self.mezza(t) - dentro), y, min(self.z(t, 1), self.L / 2 - dentro * 1.6) if t > .9 else max(self.z(t, 1), -self.L / 2 + dentro * (1.6 if self.punta else 1))))
        return q

    def ponte(self, colore, da=0, a=1, giu=.03, gobba=0.0):
        s, d = self.riga(-1, .07, giu, da=da, a=a), self.riga(1, .07, giu, da=da, a=a)
        m = [((x0 + x1) / 2, y0 + gobba * min(1, (x1 - x0) / self.W * 1.6), z0) for (x0, y0, z0), (x1, _, _) in zip(s, d)]
        nastro(self.p, [s, m, d], colore, (0, 50, 0))

    def vasca(self, pavimento, parete, fondo=.12, da=0, a=1):
        """La parte aperta: pareti interne e pagliolato."""
        for lato in (-1, 1):
            nastro(self.p, [self.riga(lato, .07, da=da, a=a), self.riga(lato, .20, quota=fondo, da=da, a=a)], parete, (-lato * .01, .6, 0))
        nastro(self.p, [self.riga(-1, .20, quota=fondo, da=da, a=a), self.riga(1, .20, quota=fondo, da=da, a=a)], pavimento, (0, 50, 0))
        T = [t for t in self.T if da - 1e-6 <= t <= a + 1e-6]
        for t, v in ((T[0], 1), (T[-1], -1)):
            if (v == 1 and t < .01 and self.punta) or t > .99:
                continue
            w, h, z = self.mezza(t), self.bordo(t), self.z(t, 1)
            self.p.faccia([(-w + .20, fondo, z), (-w + .07, h, z), (w - .07, h, z), (w - .20, fondo, z)], casella(parete), (0, 0, v))

    def panca(self, t, y, lunga, colore):
        w, z = self.mezza(t) - .10, (t - .5) * self.L
        scatola(self.p, -w, w, y - .05, y, z - lunga / 2, z + lunga / 2, colore)


def motore(p, z, y, colore="nero"):
    scatola(p, -.17, .17, y + .02, y + .42, z - .42, z + .02, colore, stringi=.05)
    scatola(p, -.07, .07, y - .75, y + .02, z - .28, z - .06, "gomma_scura")


def gozzo(n):
    p = Pezzo()
    fianco, fascia, sotto, orlo, dentro = [("bianco", "blu", "sotto_blu", "legno", "celeste"), ("bianco", "verde", "sotto_rosso", "legno_scuro", "crema"),
                                           ("celeste", "bianco", "sotto_rosso", "legno", "bianco"), ("rosso", "bianco", "sotto_blu", "legno_scuro", "crema")][n - 1]
    s = Scafo(p, 5.2, 1.9, lambda t: .50 + .34 * max(0, (t - .45) / .55) ** 2 + .14 * max(0, (.45 - t) / .45) ** 2, punta=True, stazioni=7, slancio=.35, fianco=fianco, fascia=fascia, sotto=sotto, orlo=orlo)
    tubo(p, (0, .05, 2.30), (0, 1.0, 2.63), .05, .045, orlo, 4)            # dritto di prua
    if n == 2:                                                             # telo tirato da prua a poppa
        s.ponte("telo_blu", giu=-.02, gobba=.26)
    else:
        s.vasca("legno", dentro)
        s.ponte("legno", .82, 1, .02, .03)
        for t in (.26, .47, .67):
            s.panca(t, .44, .24, "legno")
        scatola(p, -.05, .05, .44, .92, -2.36, -2.10, orlo)                 # timone
        if n == 3:                                                         # rete e cassette
            scatola(p, -.42, .40, .12, .42, -1.45, -.75, "rete", stringi=.14)
            scatola(p, -.38, .02, .44, .64, .62, 1.05, "cassetta")
        if n == 4:                                                         # tendalino
            for x in (-.72, .72):
                for z in (-1.3, .55):
                    tubo(p, (x, .5, z), (x * .94, 1.95, z), .02, .02, "metallo", 4, False)
            nastro(p, [[(-.80, 1.92, -1.55), (-.80, 1.92, .8)], [(0, 2.06, -1.55), (0, 2.06, .8)], [(.80, 1.92, -1.55), (.80, 1.92, .8)]], "tenda", (0, 50, 0))
            nastro(p, [[(-.80, 1.90, -1.55), (-.80, 1.90, .8)], [(0, 2.04, -1.55), (0, 2.04, .8)], [(.80, 1.90, -1.55), (.80, 1.90, .8)]], "telo_crema", (0, -50, 0))
        for lato, z in ((-1, -.5), (1, .7), (1, -1.0)):                    # parabordi
            tubo(p, (lato * 1.0, .02, z), (lato * .98, .44, z), .09, .07, "bianco" if fianco != "bianco" else "blu", 5)
    return p, [(0, .22, 0, 1.75, .66, 3.9), (0, .3, 2.1, 1.0, .8, .9), (0, .3, -2.1, 1.0, .7, .9)]


def gommone(n):
    p = Pezzo()
    gomma, sella = ("gomma", "bianco") if n == 1 else ("gomma_scura", "crema")
    r = .25
    q = [(.84, .28, -2.85), (.84, .30, -2.5), (.84, .30, .9), (.72, .35, 1.75), (.42, .44, 2.32)]
    budello(p, q + [(0, .48, 2.52)] + [(-x, y, z) for x, y, z in q[::-1]], [.05] + [r] * 9 + [.05], gomma)
    c = casella("interno")
    p.faccia([(-.7, .16, -2.4), (-.7, .16, 1.7), (0, .22, 2.4), (.7, .16, 1.7), (.7, .16, -2.4)], [c[0], c[1], c[1], c[2], c[3]], (0, 1, 0))
    for lato in (-1, 1):                                                   # carena rigida
        nastro(p, [[(0, -.38, -2.4), (0, -.30, 1.4), (0, .2, 2.4)], [(lato * .74, .12, -2.4), (lato * .70, .14, 1.4), (lato * .2, .26, 2.3)]], "bianco", (lato * 50, -20, 0))
    p.faccia([(-.74, .1, -2.4), (-.74, .52, -2.4), (.74, .52, -2.4), (.74, .1, -2.4)], casella("interno"), (0, 0, -1))
    scatola(p, -.34, .34, .16, .98, -.35, .15, "bianco", stringi=.06)       # guida
    p.faccia([(-.30, .98, .06), (-.24, 1.34, -.08), (.24, 1.34, -.08), (.30, .98, .06)], casella("vetro"), (0, 0, 1))
    p.faccia([(-.30, .98, .05), (-.24, 1.34, -.09), (.24, 1.34, -.09), (.30, .98, .05)], casella("vetro"), (0, 0, -1))
    scatola(p, -.36, .36, .16, .60, -1.35, -.80, sella, stringi=.03)
    scatola(p, -.5, .5, .20, .42, .95, 1.75, sella, stringi=.04)
    motore(p, -2.46, .52, "nero" if n == 1 else "bianco")
    if n == 2:                                                             # roll-bar
        for x in (-.62, .62):
            tubo(p, (x, .4, -2.1), (x * .85, 1.75, -2.3), .035, .035, "metallo", 4, False)
        tubo(p, (-.53, 1.75, -2.3), (.53, 1.75, -2.3), .035, .035, "metallo", 4, False)
    return p, [(0, .28, -.3, 2.1, .56, 4.6), (0, .4, 2.2, 1.0, .5, .7)]


def motoscafo(n):
    p = Pezzo()
    s = Scafo(p, 6.2, 2.2, lambda t: .66 + .26 * max(0, (t - .3) / .7) ** 1.6, stazioni=8, slancio=.95, fascia=("rosso", "blu")[n - 1], orlo="ponte", alta=.20, tondo=2.7)
    s.ponte("ponte", .55, 1, .0, .05)
    if n == 1:
        s.vasca("teak", "interno", .20, 0, .575)
        scatola(p, -.82, .82, .20, .62, -2.85, -2.35, "crema")              # divano di poppa
        scatola(p, -.78, -.12, .20, .66, -1.1, -.55, "crema", stringi=.03)
        scatola(p, .12, .78, .20, .66, -1.1, -.55, "crema", stringi=.03)
        scatola(p, .12, .86, .20, .92, -.05, .45, "bianco", stringi=.05)    # plancia
    else:                                                                  # telo da ormeggio
        s.ponte("telo_blu", 0, .575, -.05, .30)
    q = [(-.92, .84, -.10), (-.58, .86, .72), (.58, .86, .72), (.92, .84, -.10)]
    su = [(-.80, 1.26, -.30), (-.48, 1.30, .28), (.48, 1.30, .28), (.80, 1.26, -.30)]
    nastro(p, [q, su], "vetro", (0, 1, 60))
    nastro(p, [q, su], "vetro", (0, .9, -.2))
    motore(p, -3.1, .62)
    for lato, z in ((-1, -1.2), (1, -.2)):
        tubo(p, (lato * 1.17, .08, z), (lato * 1.14, .56, z), .10, .07, "blu", 5)
    return p, [(0, .32, -.6, 2.05, .84, 5.0), (0, .4, 2.4, 1.1, .9, 1.2)]


def cabinato(n):
    p = Pezzo()
    s = Scafo(p, 8.6, 2.9, lambda t: .92 + .42 * max(0, (t - .25) / .75) ** 1.5, stazioni=8, slancio=1.15, pesca=.55, fianco="bianco", fascia=("blu", "celeste")[n - 1], orlo="ponte", alta=.24, tondo=2.7)
    s.ponte("ponte", .30, 1, .0, .06)
    s.vasca("teak", "interno", .42, 0, .33)
    nastro(p, [[(-.95, 1.0, -.9), (-.86, 1.08, 1.5), (-.30, 1.2, 2.6)], [(-.86, 1.42, -.9), (-.72, 1.42, 1.1), (-.24, 1.36, 2.2)]], "vetro", (-50, 0, 0))       # tuga
    nastro(p, [[(.95, 1.0, -.9), (.86, 1.08, 1.5), (.30, 1.2, 2.6)], [(.86, 1.42, -.9), (.72, 1.42, 1.1), (.24, 1.36, 2.2)]], "vetro", (50, 0, 0))
    nastro(p, [[(-.86, 1.42, -.9), (-.72, 1.42, 1.1), (-.24, 1.36, 2.2), (0, 1.22, 2.7)], [(.86, 1.42, -.9), (.72, 1.42, 1.1), (.24, 1.36, 2.2), (0, 1.22, 2.7)]], "bianco", (0, 60, 0))
    nastro(p, [[(-.92, 1.40, -.95), (-.55, 1.42, .35), (.55, 1.42, .35), (.92, 1.40, -.95)], [(-.78, 1.98, -1.05), (-.44, 1.98, -.25), (.44, 1.98, -.25), (.78, 1.98, -1.05)]], "vetro", (0, 1.4, 60))
    if n == 1:                                                             # tettuccio rigido
        scatola(p, -.92, .92, 2.02, 2.09, -2.3, .0, "bianco", sotto=True)
        for x in (-.84, .84):
            tubo(p, (x, 1.0, -2.15), (x, 2.02, -2.05), .03, .03, "metallo", 4, False)
    else:                                                                  # ponte alto (fly)
        scatola(p, -.95, .95, 1.98, 2.08, -1.9, -.1, "bianco", sotto=True)
        scatola(p, -.88, .88, 2.08, 2.42, -.45, -.12, "bianco", stringi=.06)
        scatola(p, -.70, .70, 2.08, 2.34, -1.55, -1.05, "crema")
        for x in (-.86, .86):
            tubo(p, (x, 1.0, -1.8), (x, 1.98, -1.75), .035, .035, "metallo", 4, False)
    scatola(p, -1.1, 1.1, .42, .80, -4.05, -3.55, "crema")
    scatola(p, -1.15, 1.15, .06, .16, -4.75, -4.25, "teak")                 # plancetta
    q = [s.riga(k, .12, -.52, da=.42, a=.93) for k in (-1, 1)]              # pulpito
    for r in q:
        for a, b in zip(r, r[1:]):
            tubo(p, a, b, .02, .02, "metallo", 3, False)
        for a in r[::2]:
            tubo(p, (a[0], a[1] - .52, a[2]), a, .016, .016, "metallo", 3, False)
    tubo(p, q[0][-1], q[1][-1], .02, .02, "metallo", 3, False)
    for lato, z in ((-1, -1.8), (1, -.6), (1, -2.6)):
        tubo(p, (lato * 1.52, .14, z), (lato * 1.49, .74, z), .12, .08, "blu", 5)
    return p, [(0, .5, -.9, 2.75, 1.1, 6.6), (0, .6, 3.2, 1.4, 1.2, 1.6), (0, 1.55, -.3, 1.8, 1.0, 2.2)]


def vela(n):
    p = Pezzo()
    s = Scafo(p, 9.8, 3.1, lambda t: .88 + .30 * max(0, (t - .3) / .7) ** 1.6, stazioni=8, slancio=.75, pesca=.6, fascia=("blu", "rosso")[n - 1], orlo="teak", alta=.12, tondo=2.2)
    s.ponte("ponte" if n == 1 else "teak", .30, 1, .0, .06)
    s.vasca("teak", "interno", .45, 0, .33)
    scatola(p, -.86, .86, .95, 1.36, -1.7, 2.0, "bianco", "ponte", fianchi="finestrini", stringi=.14)      # tuga
    scatola(p, -.46, .46, 1.36, 1.42, -1.5, -.8, "legno_scuro")
    if n == 1:                                                             # paraspruzzi
        nastro(p, [[(-.85, 1.30, -1.9), (0, 1.30, -1.0), (.85, 1.30, -1.9)], [(-.78, 1.80, -2.0), (0, 1.84, -1.55), (.78, 1.80, -2.0)]], "telo_blu", (0, 1.4, 60))
        nastro(p, [[(-.85, 1.30, -1.9), (0, 1.30, -1.0), (.85, 1.30, -1.9)], [(-.78, 1.80, -2.0), (0, 1.84, -1.55), (.78, 1.80, -2.0)]], "telo_blu", (0, 1.6, -30))
    z = 1.05
    tubo(p, (0, 1.2, z), (0, 13.2, z), .085, .06, "metallo", 6)            # albero
    tubo(p, (-.95, 6.9, z), (.95, 6.9, z), .03, .03, "metallo", 3, False)  # crocette
    tubo(p, (0, 2.15, z), (0, 2.02, -3.1), .06, .05, "metallo", 4)         # boma con la randa ammainata
    tubo(p, (0, 2.34, z - .1), (0, 2.18, -3.0), .19, .11, ("telo_blu", "telo_crema")[n - 1], 6)
    tubo(p, (0, 1.25, 4.72), (0, 12.2, z + .12), .10, .05, "vela", 5, False)      # fiocco arrotolato
    tubo(p, (0, .95, -4.75), (0, 13.1, z - .05), .014, .014, "metallo", 3, False)
    for x in (-1, 1):
        tubo(p, (x * 1.42, .95, z - .2), (x * .95, 6.9, z), .012, .012, "metallo", 3, False)
        tubo(p, (x * .95, 6.9, z), (0, 12.6, z), .012, .012, "metallo", 3, False)
        tubo(p, (x * 1.05, .95, -4.6), (x * 1.05, 1.5, -4.6), .02, .02, "metallo", 3, False)
        tubo(p, (x * 1.62, .14, -.6), (x * 1.58, .74, -.6), .12, .08, "blu", 5)
    tubo(p, (-1.05, 1.5, -4.6), (1.05, 1.5, -4.6), .02, .02, "metallo", 3, False)
    tubo(p, (0, .45, -3.7), (0, 1.35, -3.6), .05, .04, "bianco", 5)
    p.faccia([(math.cos(k / 8 * math.tau) * .42, 1.42 + math.sin(k / 8 * math.tau) * .42, -3.66) for k in range(8)], [casella("metallo")[0]] * 8, (0, 0, -1))
    return p, [(0, .45, -.9, 2.95, 1.0, 7.4), (0, .55, 3.9, 1.3, 1.1, 1.6), (0, 1.15, .2, 1.6, .5, 3.6)]


def pesca(n):
    p = Pezzo()
    fianco, fascia, sotto = [("bianco", "blu", "sotto_rosso"), ("celeste", "rosso", "sotto_rosso")][n - 1]
    s = Scafo(p, 12.5, 4.0, lambda t: 1.05 + 1.05 * max(0, (t - .35) / .65) ** 1.7 + .12 * max(0, (.35 - t) / .35) ** 2, stazioni=9, slancio=1.5, pesca=.8, fianco=fianco, fascia=fascia, sotto=sotto, orlo=("bianco", "bianco")[n - 1], alta=.28, tondo=2.6)
    s.vasca("legno_scuro", "bianco" if n == 1 else "crema", .62, 0, .875)
    s.ponte("ponte", .75, 1, .02, .05)
    z0, z1 = (.6, 3.0) if n == 1 else (-.2, 2.3)                             # cabina
    scatola(p, -1.15, 1.15, .62, 2.05, z0, z1, "bianco", "ponte", fianchi="bianco")
    scatola(p, -1.15, 1.15, 2.05, 2.85, z0, z1, "finestrini", "ponte", fianchi="finestrini", stringi=.05)
    scatola(p, -1.28, 1.28, 2.85, 2.95, z0 - .35, z1 + .2, fascia, "ponte", sotto=True)
    p.faccia([(-.36, .66, z0 - .01), (-.36, 2.4, z0 - .01), (.36, 2.4, z0 - .01), (.36, .66, z0 - .01)], casella("legno"), (0, 0, -1))
    tubo(p, (0, 2.95, z0 + .7), (0, 6.3, z0 + .7), .07, .04, "bianco", 5)
    tubo(p, (-.5, 5.0, z0 + .7), (.5, 5.0, z0 + .7), .03, .03, "bianco", 3, False)
    scatola(p, -.7, .7, 2.95, 3.12, z0 + 1.2, z0 + 1.9, "arancio")          # zattera
    for x in (-1.45, 1.45):                                                # arco di poppa
        tubo(p, (x, .7, -5.2), (x * .9, 3.6, -5.35), .08, .07, "giallo" if n == 1 else "bianco", 5, False)
    tubo(p, (-1.32, 3.6, -5.35), (1.32, 3.6, -5.35), .08, .08, "giallo" if n == 1 else "bianco", 5)
    tubo(p, (0, 3.6, -5.35), (0, 2.95, z0), .025, .025, "metallo", 3, False)
    tubo(p, (-1.0, 1.25, -3.2), (1.0, 1.25, -3.2), .50, .50, "rete", 8)    # rete sul verricello
    for x in (-1.08, 1.08):
        scatola(p, x - .08, x + .08, .62, 1.6, -3.5, -2.9, "ghisa")
    r = random.Random(n)
    for k in range(4):                                                     # cassette del pesce
        x, z = r.uniform(-1.2, .9), r.uniform(-2.2, z0 - .9)
        scatola(p, x, x + .55, .62, .62 + .2 * r.randint(1, 3), z, z + .38, ("cassetta", "bianco", "arancio")[k % 3])
    for lato in (-1, 1):                                                   # copertoni come parabordi
        for z in (-3.6, -1.4, 1.0):
            tubo(p, (lato * 1.98, .70, z), (lato * 2.14, .70, z), .30, .30, "nero", 7)
    return p, [(0, .7, -1.2, 3.8, 1.4, 9.6), (0, 1.1, 4.9, 2.0, 2.0, 2.4), (0, 1.9, (z0 + z1) / 2, 2.4, 2.1, z1 - z0)]


def masso(k):
    """Masso di cava squadrato alla buona, circa 1,6 m."""
    r = np.random.default_rng(100 + k)
    v = []
    for a in range(3):
        for b in range(3):
            for c in range(3):
                if 1 in (a, b, c) and (a, b, c).count(1) > 1:
                    continue
                v.append((a - 1, b - 1, c - 1))
    v = [q for q in v if sum(abs(x) for x in q) >= 2]
    P = np.array(v, float)
    P /= np.where(np.abs(P).sum(1) > 2.5, 1.16, 1.0)[:, None]
    P = P * (r.uniform(.74, 1.0), r.uniform(.56, .74), r.uniform(.66, .9)) + r.normal(0, .07, P.shape)
    facce = guscio(P)
    p = Pezzo()
    for f in facce:
        q = P[list(f)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= np.linalg.norm(n)
        a = int(np.abs(n).argmax())
        i, j = [(2, 1), (0, 2), (0, 1)][a]
        # della texture degli scogli si usa solo la parte asciutta e la fascia bagnata, per altezza
        p.faccia(list(q), [((x[i] + k * .7) / 4.0, .22 + .16 * x[j] if a == 1 else .33 - .17 * x[1]) for x in q], q.mean(0), n if np.dot(n, q.mean(0)) > 0 else -n)
    return p


def guscio(P):
    """Involucro convesso alla buona: ogni terna che ha tutti gli altri punti da una parte."""
    F, n = [], len(P)
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                m = np.cross(P[b] - P[a], P[c] - P[a])
                d = (P - P[a]) @ m
                if (d < 1e-9).all() or (d > -1e-9).all():
                    F.append((a, b, c))
    return F


def bitta():
    p = Pezzo()
    tubo(p, (0, 0, 0), (0, .06, 0), .24, .22, "ghisa", 8)
    tubo(p, (0, .05, 0), (0, .40, 0), .12, .11, "ghisa", 7, False)
    tubo(p, (0, .38, 0), (0, .50, 0), .19, .16, "ghisa", 8)
    return p, [(0, .25, 0, .34, .5, .34)]


def colonnina():
    p = Pezzo()
    scatola(p, -.13, .13, 0, 1.0, -.10, .10, "bianco", stringi=.02)
    scatola(p, -.14, .14, .62, .78, -.115, .115, "blu")
    return p


def fanale(colore):
    p = Pezzo()
    c = "ferro_" + colore
    tubo(p, (0, 0, 0), (0, .5, 0), .85, .80, "ponte", 10)
    tubo(p, (0, .5, 0), (0, 4.4, 0), .34, .26, c, 8, False)
    tubo(p, (0, 2.0, 0), (0, 2.7, 0), .315, .305, "bianco", 8, False)
    tubo(p, (0, 4.4, 0), (0, 4.5, 0), .62, .62, c, 8)
    tubo(p, (0, 4.5, 0), (0, 4.95, 0), .20, .18, c, 7)
    tubo(p, (0, 4.95, 0), (0, 5.15, 0), .24, .03, c, 7)
    for k in range(6):
        a = k / 6 * math.tau
        tubo(p, (math.cos(a) * .58, 4.5, math.sin(a) * .58), (math.cos(a) * .58, 5.2, math.sin(a) * .58), .015, .015, c, 3, False)
    return p, [(0, .25, 0, 1.5, .5, 1.5), (0, 2.5, 0, .6, 4.6, .6)]


def scrivi(nome, p, scatole=(), tex="props/barche", luci=(), materiale=None):
    tondo = lambda a, k: [float(np.round(v, k)) for q in a for v in q]
    parte = {"m": 0, "v": tondo(p.v, 3), "n": tondo(p.n, 3), "uv": tondo(p.uv, 4), "t": [int(i) for i in p.t]}
    mat = {"name": materiale or "deco_masso" if materiale or tex == "scoglio" else "deco_barche" if nome.startswith("barca") else "deco_porto", "tex": tex, "color": [1, 1, 1]}
    json.dump({"materials": [mat], "parts": [parte], "box": [v for s in scatole for v in s], "luci": list(luci)},
              open(os.path.join(RES, "Props", nome + ".json"), "w"), separators=(",", ":"))
    v = np.array(p.v)
    print(f"{nome:20s} {len(p.t) // 3:4d} triangoli  x {v[:, 0].min():5.2f} {v[:, 0].max():5.2f}  y {v[:, 1].min():5.2f} {v[:, 1].max():5.2f}  z {v[:, 2].min():5.2f} {v[:, 2].max():5.2f}")


def main():
    for f in (atlante, banchina, scoglio, battigia, sabbia, piazzale, mura, pontile, schiuma):
        f()
    for f, quante in ((gozzo, 4), (gommone, 2), (motoscafo, 2), (cabinato, 2), (vela, 2), (pesca, 2)):
        for n in range(1, quante + 1):
            p, s = f(n)
            scrivi(f"barca_{f.__name__}_{n}", p, s)
    for k in range(1, 6):
        scrivi(f"masso_{k}", masso(k), tex="scoglio")
    scrivi("porto_bitta", *bitta())
    scrivi("porto_colonnina", colonnina())
    for c, y in (("rosso", 5.0), ("verde", 5.0)):
        scrivi("porto_fanale_" + c, *fanale(c), luci=(0, y, 0))


if __name__ == "__main__":
    main()
