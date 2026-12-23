#!/usr/bin/env python3
"""
I monumenti attorno al santuario di Leuca, senza Blender: colonna della Madonna, porticato del piazzale, croci, statue.

    python3 Tools/modelli/leuca_monumenti.py [nome ...]       # scrive Resources/Salento/Props/leuca_*.json e le texture

Le figure si scolpiscono con Tools/modelli/scolpire.py. Coordinate: metri dal centro del paese (x est, y nord); ogni modello è
relativo al punto del suo luogo in world.json. Misure e fonti: Tools/sorgenti/leuca_monumenti/LEGGIMI.md.
"""
import json
import math
import os
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from binario import Pezzo  # noqa: E402
from gallipoli_mercato import carattere, nuvole  # noqa: E402
from gallipoli_palazzo_vetro import salva  # noqa: E402
from scolpire import Statua, catena, curva  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Salento", "Resources", "Salento")
MODELLI = {}


# ------------------------------------------------------------------ texture

def conci(nome, n, metri, filari, lungo, tinta, varia, fuga, seme, macchia=(120, 112, 98), nero=0.0, licheni=None, buchi=.24):
    """Muro di blocchi: filari di altezza un po' diversa, blocchi di lunghezza diversa, buchi e macchie. Si ripete ogni 'metri'."""
    r = np.random.default_rng(seme)
    a, b, c = nuvole(n, 4, seme), nuvole(n, 16, seme + 1), nuvole(n, 48, seme + 2, 2)
    im = np.ones((n, n, 3)) * np.array(tinta, float)
    y = np.cumsum(r.uniform(.85, 1.15, filari))
    ys = [0] + [int(round(v / y[-1] * n)) for v in y]
    linea = np.zeros((n, n))
    for y0, y1 in zip(ys, ys[1:]):
        k = max(2, round(metri / lungo))
        w = np.cumsum(r.uniform(.7, 1.3, k))
        xs = (w / w[-1] * n + r.uniform(0, n)).astype(int)
        for x0, x1 in zip([xs[-1] - n, *xs], xs):
            q = np.arange(x0, x1) % n
            im[y0:y1, q] *= 1 + r.uniform(-varia, varia) + np.array([1, 0, -1.4]) * r.uniform(-.03, .03)
            linea[y0:y1, x0 % n] = r.uniform(.5, 1)
        linea[y0, :] = r.uniform(.6, 1)
    fine = np.random.default_rng(seme + 3).random((n, n))
    im *= (.88 + .24 * a + .14 * (b - .5) + .12 * (c - .5) + .07 * (fine - .5))[..., None]
    im *= 1 - buchi * ((fine > (.955 if buchi < .3 else .90)) * (c > .45))[..., None]     # forellini
    m = np.clip((a * .6 + b * .4 - .50) * 2.4, 0, 1)[..., None] * .34
    im = im * (1 - m) + np.array(macchia) * m * (.8 + .4 * b[..., None])
    im *= 1 - linea[..., None] * fuga * (.5 + b[..., None])
    if nero:                                            # croste scure: licheni in alto e nelle parti che non si asciugano
        g = np.clip((nuvole(n, 5, seme + 5) - .48) * 2.6, 0, 1)[..., None] * nero
        im = im * (1 - g) + np.array((74, 70, 62)) * g
    if licheni:                                         # chiazzette chiare tonde, a gruppi
        g = (np.clip((c - .60) * 9, 0, 1) * np.clip((b - .42) * 6, 0, 1))[..., None] * .5
        im = im * (1 - g) + np.array(licheni) * g
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), nome)


# Croce del 1901: le quattro iscrizioni come le riporta il sito della basilica (basilicaleuca.it)
ISCRIZIONI = (
    ("ALLA CROCE DI CRISTO", "GLORIA DEI SECOLI", "SPERANZA UNICA DI SALVAZIONE", "AI SUOI SEGUACI", "TERRORE AGLI OSTINATI NEMICI"),
    ("IN QUEST'ULTIMA RUPE D'ITALIA", "NEL PRIMO ANNO DEL SECOLO VENTESIMO", "I CREDENTI IN CRISTO REDENTORE", "POSERO QUESTA CROCE"),
    ("QUI UN TEMPO LA SUPERSTIZIONE", "VIDE I SEGNI DELLA MENZOGNA", "ORA LA FEDE DELLA GENTE SALENTINA", "DEL XX SECOLO VEDA E ONORI IL TROFEO", "DELLA VERITÀ E DELLA GIUSTIZIA"),
    ("A CRISTO DIO REDENTORE", "DEL GENERE UMANO", "SIA GLORIA NEI SECOLI", "24 OTTOBRE 1901", "PAPA LEONE XIII"))


def lapidi():
    """Le quattro lapidi di marmo della croce del 1901 (una sotto l'altra, 256 x 128 ciascuna) e la loro incisione grigia."""
    K, W, H = 3, 256, 128
    im = Image.new("RGB", (W * K, H * K * 4), (214, 212, 206))
    d = ImageDraw.Draw(im)
    for i, righe in enumerate(ISCRIZIONI):
        y0 = i * H * K
        d.rectangle((0, y0, W * K - 1, y0 + H * K - 1), outline=(150, 148, 142), width=4)
        passo = (H * K - 40) / len(righe)
        for k, r in enumerate(righe):
            t = 40
            while d.textlength(r, font=carattere(t)) > W * K - 50:
                t -= 1
            f = carattere(t)
            d.text(((W * K - d.textlength(r, font=f)) / 2, y0 + 20 + passo * (k + .5) - t * .62), r, font=f, fill=(74, 72, 68))
    im = np.asarray(im.resize((W, H * 4), Image.LANCZOS)).astype(float)
    im *= (.90 + .20 * np.concatenate([nuvole(256, 5, 81)] * 2))[..., None]
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), "leuca_lapidi")


def rampa(nome, buio, medio, chiaro, seme, macchie=None):
    """Tinta delle parti scolpite: da sinistra (in fondo alle pieghe) a destra (in piena aria); in verticale venature e macchie."""
    w, h = 64, 256
    x = np.linspace(0, 1, w)[None, :, None]
    im = np.where(x < .5, np.array(buio) + (np.array(medio, float) - buio) * x * 2, np.array(medio) + (np.array(chiaro, float) - medio) * (x * 2 - 1))
    im = np.repeat(im, h, 0)
    a, b = nuvole(h, 5, seme)[:, :1], nuvole(h, 22, seme + 1)[:, :1]
    im *= (.90 + .20 * (.6 * a + .4 * b))[..., None]
    if macchie:
        m = np.clip((a - .52) * 5, 0, 1)[..., None] * macchie[1]
        im = im * (1 - m) + np.array(macchie[0]) * m * (.45 + .75 * x)
    salva(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), nome)


def disegni():
    conci("leuca_carparo", 256, 3.2, 9, .75, (208, 181, 134), .09, .30, 3, (168, 150, 118), .30)
    conci("leuca_dado", 256, 2.6, 7, .62, (218, 207, 187), .07, .28, 8, (186, 156, 116), .18)
    conci("leuca_fusto", 256, 2.6, 3, 9, (200, 193, 180), .05, .28, 14, (164, 158, 146), .34)
    conci("leuca_lastre", 128, 2.0, 2, 1.0, (222, 216, 202), .04, .30, 21, (190, 178, 156))
    conci("leuca_scuro", 256, 2.4, 10, .62, (152, 127, 96), .13, .34, 44, (120, 104, 82), .35, licheni=(196, 188, 170))
    conci("leuca_filari", 256, 2.0, 11, .55, (190, 154, 106), .10, .34, 52, (160, 130, 90), .10)
    conci("leuca_rudere", 256, 2.2, 8, .60, (174, 162, 136), .10, .46, 61, (128, 118, 98), .55, buchi=.42)
    conci("leuca_granito", 128, 2.4, 1, 9, (164, 164, 160), .02, .0, 71, (140, 138, 134), .22)
    lapidi()
    salva(Image.new("RGB", (32, 32), (46, 46, 44)), "leuca_ferro")
    rampa("leuca_scolpito", (40, 34, 27), (138, 128, 112), (205, 196, 178), 5, ((120, 112, 96), .4))
    rampa("leuca_marmo", (112, 104, 94), (204, 199, 190), (240, 237, 230), 9)


# ------------------------------------------------------------------ forma

class Modello:
    def __init__(self, nome, punto):
        self.nome, self.punto, self.pezzi, self.box = nome, punto, {}, None
        MODELLI[nome] = self

    def p(self, mat):
        return self.pezzi.setdefault(mat, Pezzo())

    def quadro(self, mat, a, b, h0, h1, metri=2.6, u0=0.0, ha=None, hb=None):
        """Parete da a a b (viste da fuori: a = sinistra). ha, hb: altezze diverse in cima ai due capi."""
        (ax, ay), (bx, by), L = a, b, math.dist(a, b)
        ha, hb = h1 if ha is None else ha, h1 if hb is None else hb
        self.p(mat).faccia([(ax, h0, ay), (ax, ha, ay), (bx, hb, by), (bx, h0, by)],
                           [(u0 / metri, h0 / metri), (u0 / metri, ha / metri), ((u0 + L) / metri, hb / metri), ((u0 + L) / metri, h0 / metri)], (by - ay, 0, ax - bx))

    def piatto(self, mat, punti, h, metri=2.6, su=1):
        self.p(mat).faccia([(x, h, y) for x, y in punti], [(x / metri, y / metri) for x, y in punti], (0, su, 0))

    def modanatura(self, mat, pianta, profilo, metri=2.6, cima=True):
        """Cornici attorno a una pianta convessa (antioraria): profilo = [(sporgenza, altezza), ...] dal basso in alto."""
        q = np.array(pianta, float)
        n = len(q)

        def giro(s):
            out = []
            for i in range(n):
                a, b, c = q[i - 1], q[i], q[(i + 1) % n]
                d0, d1 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
                n0, n1 = np.array([d0[1], -d0[0]]), np.array([d1[1], -d1[0]])
                m = n0 + n1
                out.append(b + m * s / (m @ n0))
            return out
        anelli = [(giro(s), h) for s, h in profilo]
        v = profilo[0][1]
        for (a, h0), (b, h1), (s0, _), (s1, _) in zip(anelli, anelli[1:], profilo, profilo[1:]):
            dv = math.hypot(h1 - h0, s1 - s0)
            for i in range(n):
                j = (i + 1) % n
                L = np.linalg.norm(q[j] - q[i])
                f = [(a[i][0], h0, a[i][1]), (b[i][0], h1, b[i][1]), (b[j][0], h1, b[j][1]), (a[j][0], h0, a[j][1])]
                d = q[j] - q[i]
                self.p(mat).faccia(f, [(i * .37, v / metri), (i * .37, (v + dv) / metri), (i * .37 + L / metri, (v + dv) / metri), (i * .37 + L / metri, v / metri)],
                                   (d[1] * max(h1 - h0, 1e-3), (s0 - s1) * L, -d[0] * max(h1 - h0, 1e-3)))
            v += dv
        if cima:
            self.piatto(mat, anelli[-1][0], anelli[-1][1], metri)

    def tornito(self, mat, c, profilo, lati=20, metri=2.6, giri=1, cima=True, normali=True):
        """Solido di rotazione: profilo = [(raggio, altezza), ...] dal basso in alto. giri: quante volte la texture gira attorno."""
        v = 0.0
        P = self.p(mat)
        for (r0, h0), (r1, h1) in zip(profilo, profilo[1:]):
            dv = math.hypot(h1 - h0, r1 - r0)
            for i in range(lati):
                a, b = 2 * math.pi * i / lati, 2 * math.pi * (i + 1) / lati
                f = [(c[0] + r * math.cos(t), h, c[1] + r * math.sin(t)) for r, h, t in ((r0, h0, a), (r1, h1, a), (r1, h1, b), (r0, h0, b))]
                nn = [np.array([math.cos(t) * (h1 - h0), r0 - r1, math.sin(t) * (h1 - h0)]) / max(dv, 1e-6) for t in (a, a, b, b)]
                k = len(P.v)
                P.faccia(f, [(i / lati * giri, (h0 if metri else v) / metri), (i / lati * giri, (h0 + dv) / metri), ((i + 1) / lati * giri, (h0 + dv) / metri), ((i + 1) / lati * giri, h0 / metri)],
                         nn[0] + nn[2])
                if normali:
                    for q in range(k, k + 4):           # normali tonde: ognuna dal suo angolo
                        t = math.atan2(P.v[q][2] - c[1], P.v[q][0] - c[0]) if r0 + r1 > 1e-6 else 0
                        P.n[q] = np.array([math.cos(t) * (h1 - h0), r0 - r1, math.sin(t) * (h1 - h0)]) / max(dv, 1e-6)
            v += dv
        if cima and profilo[-1][0] > 1e-3:
            r, h = profilo[-1]
            self.piatto(mat, [(c[0] + r * math.cos(2 * math.pi * i / lati), c[1] + r * math.sin(2 * math.pi * i / lati)) for i in range(lati)], h, metri)

    def scolpito(self, mat, pelle, dove, quota, guarda=0.0, scala=1.0, taglia=None):
        """Appoggia una pelle di scolpire.Statua: guarda = da che parte (gradi: 0 sud, 90 ovest, 180 nord, 270 est)."""
        v, t, n, luce = pelle
        a = math.radians(guarda)
        # heading di Unity: giro orario visto dall'alto
        R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        P, i = self.p(mat), len(self.p(mat).v)
        P.v += list(v * scala @ R.T + np.array([dove[0], quota, dove[1]]))
        P.n += list(n @ R.T)
        P.uv += [(.04 + .92 * float(l), float(p[1] * .55 + .13 * p[0] + .21 * p[2])) for l, p in zip(luce, v)]
        P.t += [int(x) + i for x in t.ravel()]

    def scrivi(self):
        mats, parti, tot = [], [], 0
        for nome, p in self.pezzi.items():
            v = np.array(p.v) - np.array((self.punto[0], 0, self.punto[1]))
            parti.append({"m": len(mats), "v": [round(float(c), 3) for c in v.ravel()], "n": [round(float(c), 2) for c in np.array(p.n).ravel()],
                          "uv": [round(float(c), 3) for c in np.array(p.uv).ravel()], "t": [int(x) for x in p.t]})
            mats.append({"name": nome, "color": [1, 1, 1], "tex": "props/" + nome.replace("deco_", "")})
            tot += len(p.t) // 3
        f = os.path.join(RES, "Props", self.nome + ".json")
        json.dump({"materials": mats, "parts": parti}, open(f, "w"), separators=(",", ":"))
        if not os.path.exists(f + ".meta"):
            open(f + ".meta", "w").write("fileFormatVersion: 2\nguid: " + uuid.uuid4().hex + "\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
        print(f"{self.nome}: {tot} triangoli, {os.path.getsize(f) // 1024} KB")


def quadrato(c, a, b, gradi):
    """Pianta di un rettangolo a x b con centro c, girato (antioraria)."""
    g = math.radians(gradi)
    return [(c[0] + x * math.cos(g) - y * math.sin(g), c[1] + x * math.sin(g) + y * math.cos(g)) for x, y in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))]


# ------------------------------------------------------------------ pezzi scolpiti

def capitello(r=.36, alto=1.03, mezzo=.93, seme=3):
    """Capitello composito: due file di foglie d'acanto, volute a spirale sotto i quattro angoli, due spirali piccole e un fiore per lato,
    abaco (la lastra in cima) coi lati incavati. r = raggio del fusto, mezzo = dal centro alla punta dell'abaco (in diagonale)."""
    V, T, N, C, tot = [], [], [], [], 0
    rnd = np.random.default_rng(seme)
    ab, L = alto * .86, mezzo / math.sqrt(2)
    su = np.array((0., 1, 0))

    def rete(P, luce, verso, netta=False):
        """Una griglia di punti (righe x colonne): normali morbide, girata dalla parte di 'verso' (un vettore per punto o uno solo)."""
        nonlocal tot
        P = np.asarray(P, float)
        a, b = P.shape[:2]
        k = np.arange(a * b).reshape(a, b)
        q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
        t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        p, l, w = P.reshape(-1, 3), np.broadcast_to(luce, (a, b)).reshape(-1), np.broadcast_to(verso, (a, b, 3)).reshape(-1, 3)
        f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        t = t[np.linalg.norm(f, axis=1) > 1e-9]
        f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        if (f * w[t[:, 0]]).sum() < 0:
            t, f = t[:, [0, 2, 1]], -f
        if netta:
            p, l = p[t].reshape(-1, 3), l[t].reshape(-1)
            n = np.repeat(f / np.linalg.norm(f, axis=1)[:, None], 3, 0)
            t = np.arange(len(p)).reshape(-1, 3)
        else:
            n = np.stack([np.bincount(t.ravel(), np.repeat(f[:, k], 3), len(p)) for k in range(3)], 1)
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        V.append(p), T.append(t + tot), N.append(n), C.append(l)
        tot += len(p)

    def assi(a):
        return np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    giro = np.linspace(0, 2 * math.pi, 21)
    # la campana, in ombra dietro le foglie
    prof = [(r * .93, 0), (r * .94, alto * .3), (r * 1.02, alto * .58), (r * 1.30, ab + .01)]
    tondo = np.stack([np.cos(giro), 0 * giro, np.sin(giro)], -1)
    rete([tondo * x + su * y for x, y in prof], np.array([.55, .46, .40, .22])[:, None], tondo[None])

    def foglia(a, punti, largo, lobi=4, luce=1.0):
        """Foglia d'acanto: il filo (distanza dal centro, altezza) va dal piede alla punta che si piega in fuori; bordi a lobi, nervature."""
        filo = np.array(curva([(x, y, 0) for x, y in punti], 4))[:, :2]
        v, u = np.linspace(0, 1, len(filo)), np.linspace(-1, 1, 9)
        w = largo * np.interp(v, [0, .35, .7, .9, 1], [.80, 1, 1, .86, .50]) * (.80 + .20 * np.abs(np.sin(v * math.pi * lobi)) ** .6)
        tg = np.gradient(filo, axis=0)
        tg /= np.linalg.norm(tg, axis=1)[:, None]
        no = np.stack([tg[:, 1], -tg[:, 0]], 1)            # verso di fuori
        U, W = np.meshgrid(u, v)
        rilievo = .016 * np.cos(U * 2.5 * math.pi + .9 * np.sin(W * math.pi * lobi) * np.sign(U)) * (1 - .3 * W) - .030 * U * U
        R, Y = filo[:, 0][:, None] + no[:, 0][:, None] * rilievo, filo[:, 1][:, None] + no[:, 1][:, None] * rilievo
        d, f = assi(a)
        x = U * w[:, None]
        P = d * R[..., None] + su * Y[..., None] + f * x[..., None] - d * (x * x / (2 * r) * np.clip(1.6 - (R - r) / .12, 0, 1))[..., None]
        ombra = np.clip(.74 + rilievo * 15, .2, 1) * np.interp(v, [0, .2, .8, 1], [.72, .92, 1.15, 1.05])[:, None] * luce
        rete(P, np.clip(ombra * rnd.uniform(.92, 1.06), 0, 1), d * no[:, 0][:, None, None] + su * no[:, 1][:, None, None])
    for i in range(8):
        h = alto * .40 * rnd.uniform(.96, 1.04)
        foglia(i * math.pi / 4 + math.pi / 8, [(r + .02, .01), (r + .035, h * .5), (r + .05, h * .85), (r + .10, h * 1.0), (r + .145, h * .97), (r + .15, h * .86)], .165)
    for i in range(8):
        h = alto * .64 * rnd.uniform(.97, 1.03)
        foglia(i * math.pi / 4, [(r + .005, alto * .12), (r + .02, h * .6), (r + .06, h * .88), (r + .13, h * 1.0), (r + .185, h * .97), (r + .19, h * .87)], .160, 4, .95)

    def spirale(c, asse, R, fuori, giri=2.2, verso=1):
        """Faccia tonda con la spirale in rilievo, girata verso 'asse'."""
        e0 = np.cross(asse, su)
        e0 /= np.linalg.norm(e0)
        e1 = np.cross(e0, asse)
        q, t = np.linspace(0, 1, 7), np.linspace(0, 2 * math.pi, 17)
        Q, A = np.meshgrid(q, t, indexing="ij")
        onda = np.cos(verso * A - Q * giri * 2 * math.pi) * np.clip(Q * 5, 0, 1)
        z = .012 * onda + .016 * np.clip(1 - Q * 4, 0, 1)
        P = c + (e0 * np.cos(A)[..., None] + e1 * np.sin(A)[..., None]) * (Q * R)[..., None] + asse * (fuori + z)[..., None]
        rete(P, np.clip(.58 + .42 * onda, .1, 1), asse)
    for i in range(4):
        d, f = assi(i * math.pi / 2 + math.pi / 4)
        R, c = .125, d * (mezzo * .80) + su * (ab - .115)
        foglia(i * math.pi / 2 + math.pi / 4, [(r + .02, alto * .40), (r + .06, alto * .56), (r + .14, alto * .66), (mezzo * .66, alto * .705), (mezzo * .76, alto * .68), (mezzo * .77, alto * .62)], .14)
        for w in (-1, 1):
            spirale(c, f * w, R, .058, verso=w)
        t = np.linspace(-math.pi * .95, math.pi * .75, 15)   # il giro della voluta e il nastro che ci arriva dal calice
        nastro = [(c + (d * math.cos(x) + su * math.sin(x)) * R, d * math.cos(x) + su * math.sin(x)) for x in t]
        g = [np.array([math.cos(q) * R, math.sin(q) * R]) for q in t]
        o = np.array([.0, .012, 0.])                      # orlo un filo più basso del mezzo
        rete([[p + f * w - n * s for w, s in zip((-.062, 0, .062), o)] for p, n in nastro], np.array([.85, .55, .85]), np.array([n for _, n in nastro])[:, None])
        sale = curva([(r + .03, alto * .50, 0), (r + .10, alto * .68, 0), (mezzo * .60, ab - .035, 0), (mezzo * .80, ab + .008, 0)], 3)
        tg = np.gradient(np.array(sale), axis=0)
        rete([[d * p[0] + su * p[1] + f * w for w in (-.062, 0, .062)] for p in sale], np.array([.6, .35, .6]), np.array([d * q[1] - su * q[0] for q in tg])[:, None])
        for w in (-1, 1):                                    # il fianco del nastro
            rete([[d * p[0] + su * p[1] + f * w * .062, d * p[0] + su * min(p[1] + .06, ab + .01) + f * w * .062] for p in sale], .7, f * w)
        # in mezzo al lato: le due spirali piccole e il fiore
        d, f = assi(i * math.pi / 2)
        for w in (-1, 1):
            c = d * (L * .70 - .035) + f * w * .105 + su * (ab - .075)
            spirale(c, d, .078, .03, 1.6, w)
            t = np.linspace(0, 2 * math.pi, 13)
            anello = (np.cross(d, su) * np.cos(t)[:, None] + su * np.sin(t)[:, None])
            rete([c + anello * .078 + d * (.03 + .012 * 0), c + anello * .078 - d * .10], np.array([.8, .3])[:, None], anello[None])
        q, t = np.linspace(0, 1, 5), np.linspace(0, 2 * math.pi, 21)
        Q, A = np.meshgrid(q, t, indexing="ij")
        petali = np.cos(5 * A)
        raggio = .105 * Q * (1 + .16 * petali * Q)
        P = d * (L * .70 + .005 + .06 * (1 - Q ** 2) + .018 * petali * Q * (1 - Q))[..., None] + f * (np.cos(A) * raggio)[..., None] + su * (ab + .07 + np.sin(A) * raggio)[..., None]
        rete(P, np.clip(.65 + .3 * petali * Q - .35 * (Q > .15) * (Q < .4), .1, 1), d)
    # abaco: lati incavati, angoli smussati, cornice in due fasce
    pianta = []
    for i in range(4):
        d, f = assi(i * math.pi / 2)
        for w in np.linspace(-.93, .93, 11):
            pianta.append(d * L * (.70 + .30 * abs(w) ** 1.9) + f * L * w)
    pianta = np.array(pianta + pianta[:1])
    fuori = pianta / np.linalg.norm(pianta, axis=1)[:, None]
    fasce = [(-.035, 0, .35), (-.015, .045, .6), (-.015, .065, .5), (.012, .085, .8), (.018, alto - ab, 1)]
    for (o0, h0, l0), (o1, h1, l1) in zip(fasce, fasce[1:]):
        rete([pianta + fuori * o0 + su * (ab + h0), pianta + fuori * o1 + su * (ab + h1)], np.array([l0, l1])[:, None], fuori[None], True)
    for h, o, l, w in ((ab, -.035, .12, -su), (alto, .018, .9, su)):
        rete([pianta * 0 + su * h, pianta + fuori * o + su * h], l, w, True)
    return np.concatenate(V), np.concatenate(T), np.concatenate(N), np.concatenate(C)


def madonna(alta=1.40):
    """Madonna col velo e il manto fino a terra, un globo fra le mani sotto il mento, il viso un po' alzato."""
    s = Statua(.0108, .018)

    def apre(a, y):
        # davanti il manto si apre: dentro si vede la veste, più indietro
        k = (a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi + .06
        w = np.interp(y, [0, .5, .95, 1.05], [.98, 1.05, 1.12, .4])
        return -np.clip((w - np.abs(k)) / .16, 0, 1) * np.interp(y, [0, .9, 1.06], [.045, .042, 0])
    s.veste([(0, .01, .015, .170, .155, .8), (.30, .01, .015, .160, .145, 1), (.62, 0, .015, .155, .135, .9), (.88, 0, .012, .158, .122, .5), (1.02, 0, .012, .168, .108, .3),
             (1.12, 0, .015, .150, .094, .2), (1.19, 0, .02, .088, .080, 0)], 17, .030, 4, .30, apre)
    s.veste([(0, .005, -.02, .145, .145, 1), (.35, .0, -.012, .128, .122, .9), (.70, 0, -.004, .112, .105, .5), (.84, 0, -.002, .100, .090, .3), (1.0, 0, -.008, .118, .096, .1), (1.10, 0, 0, .10, .08, 0)], 11, .022, 9, .1)
    s.rullo((-.058, .84, -.074), (.058, .84, -.074), .012)                                  # cintura
    for k in (-1, 1):                                                                       # bordi del manto
        s.rulli(catena(curva([(k * .085, 1.13, -.050), (k * .140, .92, -.046), (k * .142, .60, -.052), (k * .146, .25, -.058), (k * .154, .01, -.064)], 3), .014, .020), .020)
    for x, z, l in ((-.05, -.128, .80), (.02, -.134, .62), (.075, -.118, .72)):              # pieghe lunghe della veste
        s.rulli(catena(curva([(x * .8, l, -.095), (x * .9, .45, z * .92), (x * 1.2 + .015, .02, z * 1.22)], 3), .006, .016), .014)
    # testa e velo
    s.rullo((0, 1.12, .0), (0, 1.21, -.014), .038)
    s.palla((0, 1.283, -.034), (.050, .074, .062))
    s.palla((0, 1.312, .002), (.068, .084, .076))
    s.rullo((0, 1.29, .018), (0, 1.12, .026), .068, .098, .03)                              # il velo dietro, fino alle spalle
    s.rulli(catena([(0, 1.302, -.096), (0, 1.277, -.106)], .007, .011), .007)              # naso
    s.palla((0, 1.219, -.076), (.020, .015, .018))                                          # mento
    s.palla((0, 1.245, -.090), (.016, .008, .012), morbido=.006)
    for k in (-1, 1):
        s.palla((k * .021, 1.300, -.092), (.011, .006, .008), morbido=.004)                # palpebre
        s.rulli(catena(curva([(0, 1.392, -.030), (k * .054, 1.370, -.056), (k * .074, 1.30, -.046), (k * .080, 1.21, -.036), (k * .105, 1.10, -.058)], 3), .017, .024), .014)
        # braccia sotto il manto, avambracci scoperti e mani ai lati del globo
        gomito, polso = (k * .128, .93 if k > 0 else .89, -.075), (k * .078, 1.050, -.160)
        s.rulli(catena([(k * .108, 1.085, .004), gomito], .050, .038), .03)
        s.rulli(catena([gomito, polso], .033, .022), .012)
        s.palla((k * .076, 1.088, -.178), (.018, .036, .028), morbido=.010)
        for j in range(4):
            s.rulli(catena([(k * .078, 1.105 + .004 * j, -.168 - .013 * j), (k * (.072 - .006 * j), 1.140 + .004 * j, -.178 - .015 * j), (k * (.048 - .006 * j), 1.168, -.188 - .013 * j)], .0095, .0075), .004)
    s.palla((0, 1.108, -.174), .076, morbido=.005)
    v, t, n, luce = s.pelle(5600, 4, .030)
    return v * alta / 1.40, t, n, luce


def scudo(largo, alto, seme, corona=False):
    """Stemma consumato: scudo con la cornice a volute, appena sporgente (il fondo sta a z = 0, guarda verso -z)."""
    s = Statua(.022, .018)
    r = np.random.default_rng(seme)

    def dentro(P):
        x, y = np.abs(P[..., 0]) / (largo / 2), P[..., 1] / alto
        w = np.where(y > .45, 1 - .10 * np.sin((y - .45) / .55 * math.pi), np.sqrt(np.clip(1 - ((.45 - y) / .45) ** 2, 0, 1)))
        return np.maximum((x - w) * largo / 2 * .7, np.maximum(np.abs(P[..., 2]) - .05, np.abs(P[..., 1] - alto / 2) - alto / 2))
    s.forma((-largo / 2, 0, -.05), (largo / 2, alto, .05), dentro)
    for k in (-1, 1):
        s.rulli(catena(curva([(k * largo * .30, alto * 1.0, -.03), (k * largo * .58, alto * .96, -.04), (k * largo * .50, alto * .72, -.05), (k * largo * .60, alto * .48, -.04), (k * largo * .40, alto * .18, -.05), (0, -.03, -.04)], 3), .035, .045), .015)
    for _ in range(4):
        s.palla((r.uniform(-.25, .25) * largo, r.uniform(.3, .8) * alto, -.05), (r.uniform(.04, .09), r.uniform(.05, .10), .03))
    if corona:
        for k in range(-2, 3):
            s.palla((k * largo * .15, alto * 1.06 + (.03 if k % 2 == 0 else 0), -.03), .045)
    v, t, n, luce = s.pelle(700, 1, .06)
    return v * (.86, .86, .62), t, n, luce


def rosone():
    """Lo stemma che si vede bene accanto alla statua: una calotta tonda sopra e sotto una conchiglia a spicchi, mangiate dal vento."""
    s = Statua(.013, .010)
    s.palla((0, .345, .010), (.240, .165, .058))
    s.rulli(catena(curva([(-.225, .290, -.012), (-.215, .400, -.012), (-.10, .492, -.010), (.09, .495, -.010), (.215, .400, -.012), (.232, .290, -.012)], 4), .024), .012)
    for k, (x0, x1) in enumerate(((-.165, -.075), (-.085, -.040), (.002, .006), (.088, .044), (.165, .080))):
        s.rulli(catena(curva([(x0 * .92, .235, -.006), (x0 * 1.10, .130, -.016), (x1, .022, -.006)], 4), .046, .038), .006)
    s.blocco((0, .25, .02), (.42, .40, .05), None, .02)
    return s.pelle(900, 1, .035)


# ------------------------------------------------------------------ luoghi

def colonna():
    """Colonna mariana del 1694 in mezzo al piazzale: 13,2 m con la statua. La Madonna guarda a nord, verso chi arriva."""
    c = (438.11, -53.57)
    m = Modello("leuca_colonna", c)
    giro = -12.8
    m.modanatura("leuca_dado", quadrato(c, 2.13, 2.0, giro), [(.02, -1.0), (.02, .27), (-.02, .30), (-.05, .40), (-.14, .47), (-.17, .58), (-.25, .63)], cima=False)
    m.modanatura("leuca_dado", quadrato(c, 1.58, 1.48, giro), [(0, .60), (0, 2.80), (.05, 2.83), (.05, 2.90), (.02, 2.93), (.06, 3.02), (.16, 3.13), (.20, 3.15), (.20, 3.24), (.14, 3.30)], cima=False)
    m.modanatura("leuca_fusto", quadrato(c, 1.58, 1.48, giro), [(.14, 3.30), (.02, 3.36), (-.02, 3.46), (-.05, 3.50), (-.10, 3.60), (-.15, 3.64), (-.17, 3.76), (-.21, 3.80), (-.23, 3.86)])
    m.tornito("leuca_fusto", c, [(.51, 3.86), (.54, 3.91), (.54, 3.96), (.50, 4.00), (.455, 4.05), (.455, 4.09), (.49, 4.12), (.49, 4.17), (.44, 4.20), (.425, 4.26)], 22, 2.6, 1, False)
    m.tornito("leuca_fusto", c, [(.425, 4.26), (.42, 6.2), (.40, 8.2), (.365, 10.25), (.365, 10.31), (.41, 10.33), (.415, 10.38), (.39, 10.42), (.36, 10.44)], 22, 2.6, 1, False)
    m.scolpito("deco_leuca_scolpito", capitello(), c, 10.40, giro)
    m.tornito("leuca_fusto", c, [(.375, 11.38), (.375, 11.80), (.42, 11.83), (.425, 11.89), (.41, 11.92)], 22, 2.6, 1)
    m.scolpito("deco_leuca_marmo", madonna(), c, 11.915, 180 + 6)
    # stemmi: quello grande consumato a nord, quello nella cornice quadrata a ovest
    g = math.radians(giro)
    nord, ovest = np.array([-math.sin(g), math.cos(g)]), np.array([-math.cos(g), -math.sin(g)])
    q = np.array(c) + nord * .74
    m.scolpito("deco_leuca_scolpito", scudo(.72, .88, 5, True), q, 1.72, 180 + giro * -1)
    q = np.array(c) + ovest * .79
    a = q - nord * -.33 + ovest * .06
    b = q - nord * .33 + ovest * .06
    for (p0, p1) in ((a, b), (a - ovest * .1, a), (b, b - ovest * .1)):
        m.quadro("leuca_fusto", tuple(p0), tuple(p1), 2.02, 2.72)
    m.piatto("leuca_fusto", [tuple(x) for x in (a, b, b - ovest * .1, a - ovest * .1)], 2.72)
    m.scolpito("deco_leuca_scolpito", scudo(.40, .48, 9), q + ovest * .06, 2.12, 90 + giro * -1)
    return m


def arco(m, mat, a, b, spess, largo, imposta, alto, su, na, nb, seme=0):
    """Una campata di porticato da a a b (asse del muro): due mezzi pilastri e l'arco in mezzo. su = altezza del muro;
    na, nb = verso e misura del taglio ai due capi, in comune con la campata accanto (in curva i muri si toccano senza fessure)."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    f = np.array([d[1], -d[0]])                         # destra di chi va da a a b
    P = m.p(mat)
    M = 3.2
    n = 10
    x0, x1 = L / 2 - largo / 2, L / 2 + largo / 2
    curva_ = [(L / 2 - largo / 2 * math.cos(math.pi * i / n), imposta + (alto - imposta) * math.sin(math.pi * i / n)) for i in range(n + 1)]
    u = seme * .31
    for lato in (1, -1):
        w = f * spess / 2 * lato
        def pt(x, h):
            q = a + na * spess / 2 * lato if x == 0 else b + nb * spess / 2 * lato if x == L else a + d * x + w
            return q[0], h, q[1]
        uv = lambda x, h: (u + x / M * lato, h / M)
        for q in ([(0, 0), (0, su), (x0, su), (x0, 0)], [(x1, 0), (x1, su), (L, su), (L, 0)]):
            P.faccia([pt(*k) for k in q], [uv(*k) for k in q], (w[0], 0, w[1]))
        for (xa, ha), (xb, hb) in zip(curva_, curva_[1:]):
            q = [(xa, ha), (xa, su), (xb, su), (xb, hb)]
            P.faccia([pt(*k) for k in q], [uv(*k) for k in q], (w[0], 0, w[1]))
    # dentro l'arco
    giro = [(x0, 0), *curva_, (x1, 0)]
    s = 0
    for (xa, ha), (xb, hb) in zip(giro, giro[1:]):
        l = math.hypot(xb - xa, hb - ha)
        q = [a + d * xa + f * spess / 2, a + d * xa - f * spess / 2, a + d * xb - f * spess / 2, a + d * xb + f * spess / 2]
        c = np.array([L / 2 - (xa + xb) / 2, (imposta if ha > imposta + .01 or hb > imposta + .01 else (ha + hb) / 2) - (ha + hb) / 2])
        P.faccia([(q[0][0], ha, q[0][1]), (q[1][0], ha, q[1][1]), (q[2][0], hb, q[2][1]), (q[3][0], hb, q[3][1])],
                 [(0, s / M), (spess / M, s / M), (spess / M, (s + l) / M), (0, (s + l) / M)], (d[0] * c[0], c[1], d[1] * c[0]))
        s += l


def porticato():
    """Il portico ad archi che chiude il piazzale verso il mare: un tratto dritto di 14 archi e, oltre il passaggio, uno curvo di 8."""
    m = Modello("leuca_porticato", (440.0, -76.0))
    dritto = [np.array((407.27, -72.09)), np.array((463.54, -79.02))]
    # la curva: i vertici di OpenStreetMap addolciti, poi campate uguali
    fitta = [np.array(p) for p in curva([(468.64, -80.12), (473.3, -80.81), (476.88, -80.6), (480.76, -78.67), (483.19, -75.58), (484.36, -71.6), (484.95, -66.0), (485.75, -58.75)], 12)]
    lung = np.cumsum([0] + [np.linalg.norm(q - p) for p, q in zip(fitta, fitta[1:])])

    def lungo(s):
        return np.array([np.interp(s, lung, [p[k] for p in fitta]) for k in (0, 1)])
    H, SP = 3.35, .90
    tratti = []
    L = np.linalg.norm(dritto[1] - dritto[0])
    d = (dritto[1] - dritto[0]) / L
    capo = (L - 14 * 3.83) / 2
    tratti.append(([dritto[0] + d * (capo + i * 3.83) for i in range(15)], dritto[0], dritto[1]))
    capo2, passo = 1.06, 3.923                                 # presi dalle ombre dei pilastri nella foto aerea: la statua del papa ne ha uno dietro
    tratti.append(([lungo(capo2 + i * passo) for i in range(9)], fitta[0], fitta[-1]))
    seme = 0
    for nodi, inizio, fine in tratti:
        punti = [inizio, *nodi, fine]
        dirs = [(q - p) / np.linalg.norm(q - p) for p, q in zip(punti, punti[1:])]
        nor = []                                              # a ogni nodo il taglio a metà fra i due muri
        for i in range(len(punti)):
            d0, d1 = dirs[max(i - 1, 0)], dirs[min(i, len(dirs) - 1)]
            v = np.array([d0[1] + d1[1], -d0[0] - d1[0]])
            nor.append(v / (v @ np.array([d0[1], -d0[0]])))
        for i, (a, b) in enumerate(zip(nodi, nodi[1:])):
            arco(m, "leuca_carparo", a, b, SP, 2.0, 1.72, 2.66, H, nor[i + 1], nor[i + 2], seme=seme)
            seme += 1
        for a, b, na, nb in ((inizio, nodi[0], nor[0], nor[1]), (nodi[-1], fine, nor[-2], nor[-1])):    # i due capi pieni
            fa, fb = na * SP / 2, nb * SP / 2
            for p0, p1 in ((a + fa, b + fb), (b - fb, a - fa), *([(a - fa, a + fa)] if a is inizio else [(b + fb, b - fb)])):
                m.quadro("leuca_carparo", tuple(p0), tuple(p1), 0, H, 3.2)
        # cimasa: una fascia liscia che sporge di poco e il dorso a spiovente, più grigio
        prof = [(SP / 2, H - .02), (SP / 2 + .07, H), (SP / 2 + .07, H + .14), (SP / 2 - .02, H + .20), (0, H + .27)]
        s = 0
        for i in range(len(punti) - 1):
            l = np.linalg.norm(punti[i + 1] - punti[i])
            for lato in (1, -1):
                for (w0, h0), (w1, h1) in zip(prof, prof[1:]):
                    q = [punti[i] + nor[i] * w0 * lato, punti[i] + nor[i] * w1 * lato, punti[i + 1] + nor[i + 1] * w1 * lato, punti[i + 1] + nor[i + 1] * w0 * lato]
                    f = nor[i] * lato
                    m.p("leuca_fusto").faccia([(q[0][0], h0, q[0][1]), (q[1][0], h1, q[1][1]), (q[2][0], h1, q[2][1]), (q[3][0], h0, q[3][1])],
                                              [(s / 2.6, w0 + h0), (s / 2.6, w1 + h1), ((s + l) / 2.6, w1 + h1), ((s + l) / 2.6, w0 + h0)],
                                              (f[0] * (h1 - h0 + .001), w0 - w1, f[1] * (h1 - h0 + .001)))
            s += l
        for p, v, e in ((inizio, nor[0], -dirs[0]), (fine, nor[-1], dirs[-1])):     # testate
            q = [(p + v * w, h) for w, h in prof] + [(p - v * w, h) for w, h in prof[::-1][1:]]
            m.p("leuca_fusto").faccia([(x[0], h, x[1]) for x, h in q], [(k * .1, h) for k, (_, h) in enumerate(q)], (e[0], 0, e[1]))
        # sui pilastri, verso il piazzale: una lesena bassa con la sua cornicetta; su alcuni uno stemma consumato
        for i, p in enumerate(nodi):
            e = dirs[i + 1] + dirs[i]
            e /= np.linalg.norm(e)
            f = np.array([-e[1], e[0]])                  # verso il piazzale (a sinistra di chi va da ovest a est)
            d0, d1, n = dirs[i], dirs[i + 1], -nor[i + 1]
            f0, f1 = np.array([-d0[1], d0[0]]), np.array([-d1[1], d1[0]])
            for w, h0, h1, sp in ((.40, 0, 2.62, .07), (.47, 2.62, 2.80, .13)):      # piegata insieme al muro
                fuori = [p + d1 * w + f1 * (SP / 2 + sp), p + n * (SP / 2 + sp), p - d0 * w + f0 * (SP / 2 + sp)]
                dentro = [p + d1 * w + f1 * (SP / 2 - .02), p + n * (SP / 2 - .02), p - d0 * w + f0 * (SP / 2 - .02)]
                for k, (p0, p1) in enumerate(((dentro[0], fuori[0]), (fuori[0], fuori[1]), (fuori[1], fuori[2]), (fuori[2], dentro[2]))):
                    m.quadro("leuca_carparo", tuple(p0), tuple(p1), h0, h1, 3.2, i * 1.3 + (w if k == 2 else 0))
                for a, b in ((0, 1), (1, 2)):
                    q = [tuple(x) for x in (dentro[a], fuori[a], fuori[b], dentro[b])]
                    m.piatto("leuca_fusto", q, h1)
                    if h0:
                        m.piatto("leuca_carparo", q, h0, su=-1)
            if (len(nodi) < 12 and i != 6) or i % 3 == 1:       # dietro la statua del papa (il settimo della curva) non se ne vede nessuno
                g = math.degrees(math.atan2(-f[0], -f[1]))
                m.scolpito("deco_leuca_carparo_scuro", STEMMI[3 if len(nodi) < 12 and i in (2, 7) else (i * 2 + len(nodi)) % 3], p + n * SP / 2 + f * .072, 1.65, g)
    return m


def tubo(m, mat, punti, r, lati=4):
    """Tondino di ferro lungo una fila di punti (x, altezza, y)."""
    P = m.p(mat)
    p = np.array(punti, float)
    d = np.diff(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    t = np.vstack([d[:1], d[1:] + d[:-1], d[-1:]])
    t /= np.linalg.norm(t, axis=1)[:, None]
    fisso = np.cross(d[0], d[len(d) // 3]) if len(d) > 2 else np.array([0, 0, 1.0])
    fisso = np.array([0, 0, 1.0]) if np.linalg.norm(fisso) < 1e-3 else fisso / np.linalg.norm(fisso)
    anelli = []
    for q, a in zip(p, t):
        u = fisso - a * (fisso @ a)
        u /= np.linalg.norm(u)
        w = np.cross(a, u)
        anelli.append([(q + (u * math.cos(k) + w * math.sin(k)) * r, u * math.cos(k) + w * math.sin(k)) for k in (2 * math.pi * i / lati for i in range(lati))])
    for a, b in zip(anelli, anelli[1:]):
        for i in range(lati):
            j = (i + 1) % lati
            P.faccia([a[i][0], b[i][0], b[j][0], a[j][0]], [(.2, .2), (.2, .8), (.8, .8), (.8, .2)], a[i][1] + a[j][1])


def lastra(m, mat, c, e, f, largo, h0, h1, spess, v0=0.0, v1=1.0, pendio=0.0):
    """Lastra appoggiata a un muro: c = centro del muro, e = verso destra di chi guarda, f = fuori. pendio = quanto rientra in cima."""
    c, e, f = (np.array(x, float) for x in (c, e, f))
    pt = lambda u, h, s: (lambda q: (q[0], h, q[1]))(c + e * u + f * (s - pendio * (h - h0)))
    l = largo / 2
    P = m.p(mat)
    P.faccia([pt(-l, h0, spess), pt(-l, h1, spess), pt(l, h1, spess), pt(l, h0, spess)], [(0, v0), (0, v1), (1, v1), (1, v0)], (f[0], pendio, f[1]))
    z = [(.01, v0 + .004)] * 4
    P.faccia([pt(-l, h1, spess), pt(-l, h1, -.05), pt(l, h1, -.05), pt(l, h1, spess)], z, (0, 1, 0))
    P.faccia([pt(-l, h0, spess), pt(-l, h0, -.05), pt(l, h0, -.05), pt(l, h0, spess)], z, (0, -1, 0))
    for k in (-1, 1):
        P.faccia([pt(k * l, h0, spess), pt(k * l, h0, -.05), pt(k * l, h1, -.05), pt(k * l, h1, spess)], z, (e[0] * k, 0, e[1] * k))


def croce1901():
    """Croce monumentale del 1901: tronco di piramide in blocchi, 4,3 m, e sopra una croce massiccia di pietra. In tutto 7,2 m.
    A est lo stemma del vescovo e la prima iscrizione; le altre tre sugli altri lati."""
    c = np.array((396.9, -46.97))
    m = Modello("leuca_croce_1901", tuple(c))
    A, B, H, T = 2.75, 2.52, 4.30, 1.46                 # base est-ovest e nord-sud (OpenStreetMap), altezza, lato in cima
    basso, alto = quadrato(c, A, B, 0), quadrato(c, T + .1, T, 0)
    P = m.p("leuca_scuro")
    for i in range(4):
        j = (i + 1) % 4
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = basso[i], alto[i], alto[j], basso[j]
        L, l = math.dist(basso[i], basso[j]), math.dist(alto[i], alto[j])
        n = ((dy - ay), .9, -(dx - ax))
        def pt(u, h):                                   # u = -1 (sinistra) o 1; la faccia è in due pezzi perché in gioco i piedi seguono il terreno
            t, (x0, y0), (x1, y1) = h / H, (ax, ay) if u < 0 else (dx, dy), (bx, by) if u < 0 else (cx, cy)
            return (x0 + (x1 - x0) * t, h, y0 + (y1 - y0) * t), (i * .3 + u * (L + (l - L) * t) / 4.8, h / 2.4)
        for h0, h1 in ((0, .9), (.9, H)):
            q = [pt(-1, h0), pt(-1, h1), pt(1, h1), pt(1, h0)]
            P.faccia([v for v, _ in q], [w for _, w in q], n)
        m.quadro("leuca_scuro", basso[i], basso[j], -1.2, 0, 2.4)
    m.piatto("leuca_scuro", alto, H, 2.4)
    m.modanatura("leuca_filari", quadrato(c, .60, .60, 0), [(.18, H), (.18, H + .18), (.12, H + .19), (.05, H + .28), (0, H + .42), (-.04, H + .62)], 2.0, False)
    y0 = H + .60
    s = .245                                              # mezzo lato del braccio
    for a, b in zip(quadrato(c, 2 * s, 2 * s, 0), quadrato(c, 2 * s, 2 * s, 0)[1:] + quadrato(c, 2 * s, 2 * s, 0)[:1]):
        m.quadro("leuca_filari", a, b, y0, H + 3.0, 2.0)
    m.piatto("leuca_filari", quadrato(c, 2 * s, 2 * s, 0), H + 3.0, 2.0)
    for k in (-1, 1):                                       # i bracci vanno da nord a sud
        q = quadrato(c + np.array((0, k * (s + .26))), 2 * s, .54, 0)
        for a, b in zip(q, q[1:] + q[:1]):
            m.quadro("leuca_filari", a, b, H + 2.14, H + 2.56, 2.0)
        m.piatto("leuca_filari", q, H + 2.56, 2.0)
        m.piatto("leuca_filari", q, H + 2.14, 2.0, -1)
    lati = (((1, 0), (0, 1), A, T + .1, 0), ((0, 1), (-1, 0), B, T, 1), ((-1, 0), (0, -1), A, T + .1, 2), ((0, -1), (1, 0), B, T, 3))
    for f, e, giu, su, i in lati:                           # est, nord, ovest, sud
        pend = (giu - su) / 2 / H
        h = 1.92
        lastra(m, "leuca_lapidi", c + np.array(f) * (giu / 2 - pend * h), e, f, .92, h, h + .46, .025, 1 - (i + 1) / 4, 1 - i / 4, pend)
        if i == 0:
            h = 2.62
            w = c + np.array(f) * (giu / 2 - pend * h)
            lastra(m, "leuca_lapidi", w, e, f, .44, h, h + .66, .025, .992, .998, pend)
            v, t, n, luce = scudo(.24, .34, 17)
            v = v * np.array([1, 1, .45])
            m.scolpito("deco_leuca_marmo", (v, t, n, luce), w + np.array(f) * .0, h + .12, 270)
    return m


def pietrina():
    """Croce Pietrina (1571): pilastro ottagonale di pietra mangiata dal vento, alto 3,9 m, con una croce sottile di ferro in cima."""
    c = np.array((405.2, 98.4))
    m = Modello("leuca_croce_pietrina", tuple(c))
    r = np.random.default_rng(6)
    otto = lambda ap, g=22.5: [(c[0] + ap / math.cos(math.pi / 8) * math.cos(math.radians(g + 45 * i)), c[1] + ap / math.cos(math.pi / 8) * math.sin(math.radians(g + 45 * i))) for i in range(8)]
    m.modanatura("leuca_fusto", quadrato(c, 2.35, 2.35, 32), [(.0, -1.2), (0, .26), (-.03, .29)])
    m.modanatura("leuca_fusto", otto(.92), [(0, .2), (0, .55), (-.03, .58)])
    prof = [(.13, .56), (.12, .66), (.05, .78), (.015, .92)]
    h = .92
    while h < 3.30:                                        # un filare alla volta, ognuno consumato a modo suo
        h2 = min(h + r.uniform(.22, .30), 3.34)
        q = r.uniform(-.022, .008)
        prof += [(q, h + .015), (q + r.uniform(-.012, .012), h2 - .015), (-.028, h2)]
        h = h2
    prof += [(.01, 3.35), (.03, 3.42), (.05, 3.45), (.10, 3.50), (.11, 3.56), (.05, 3.59), (.01, 3.62), (-.03, 3.70), (-.10, 3.76), (-.14, 3.80), (-.15, 3.95), (-.20, 3.97), (-.22, 4.14)]
    m.modanatura("leuca_rudere", otto(.50), prof, 2.2)
    # la croce: due tondini paralleli per braccio, chiusi da un trifoglio; le braccia vanno da nord a sud
    y0, X, Y, w = 4.12, .72, 1.78, .042
    cr = 1.38                                              # altezza dell'incrocio
    dir_ = np.array((math.sin(math.radians(-14)), math.cos(math.radians(-14))))
    P3 = lambda u, v: (c[0] + dir_[0] * u, y0 + v, c[1] + dir_[1] * u)

    def trifoglio(cx, cy, giro):
        """Punta a tre lobi: comincia e finisce sui due tondini. giro = verso della punta (gradi, 90 = in alto)."""
        out = []
        for (u, v), a0, a1 in (((-.078, 0), 310, 80), ((0, .078), 195, -15), ((.078, 0), 100, -130)):
            out += [(u + .050 * math.cos(math.radians(t)), v + .050 * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 6)]
        g = math.radians(giro - 90)
        return [(cx + x * math.cos(g) - y * math.sin(g), cy + x * math.sin(g) + y * math.cos(g)) for x, y in out]
    su, dx, sx = trifoglio(0, Y - .14, 90), trifoglio(X - .14, cr, 0), trifoglio(-X + .14, cr, 180)
    tubo(m, "deco_leuca_ferro", [P3(-w, -.1), *(P3(*q) for q in su), P3(w, -.1)], .013)
    tubo(m, "deco_leuca_ferro", [P3(-X + .2, cr + w), P3(X - .2, cr + w), *(P3(*q) for q in dx), P3(X - .2, cr - w), P3(-X + .2, cr - w), *(P3(*q) for q in sx), P3(-X + .2, cr + w)], .013)
    for k in (-1, 1):                                       # il nodo di ferro sopra l'incrocio
        tubo(m, "deco_leuca_ferro", [P3(k * .10, cr + .20), P3(k * .06, cr + .17), P3(-k * .05, cr + .06), P3(-k * .10, cr + .04)], .010)
    return m


def romana():
    """Colonna romana ai piedi della cascata dell'Acquedotto: fusto antico di granito tutto d'un pezzo, su un basamento di lastre
    (senza scritte: quelle vere, del 1939, non si leggono in nessuna foto). Altezza dall'ombra: circa 13,3 m."""
    c, g = (278.74, -43.66), 19.4
    m = Modello("leuca_colonna_romana", c)
    m.modanatura("leuca_lastre", quadrato(c, 3.03, 2.68, g), [(0, -1.2), (0, .26), (-.02, .28), (-.24, .28), (-.24, .54), (-.26, .56)], 2.0)
    m.modanatura("leuca_lastre", quadrato(c, 1.86, 1.86, g), [(.10, .56), (.10, .80), (.02, .88), (0, .92)], 2.0, False)
    m.modanatura("leuca_dado", quadrato(c, 1.86, 1.86, g), [(0, .92), (0, 2.50)], 2.0, False)
    m.modanatura("leuca_lastre", quadrato(c, 1.86, 1.86, g), [(0, 2.50), (.03, 2.53), (.10, 2.62), (.12, 2.64), (.12, 2.76), (.02, 2.80), (-.02, 2.80), (-.02, 3.02)], 2.0)
    m.tornito("leuca_lastre", c, [(.70, 3.02), (.74, 3.09), (.72, 3.17), (.61, 3.21), (.58, 3.28), (.64, 3.33), (.64, 3.40), (.56, 3.44)], 22, 2.0, 2, False)
    m.tornito("leuca_granito", c, [(.52, 3.44), (.50, 3.60), (.50, 6.0), (.48, 9.0), (.445, 11.85), (.475, 11.92), (.475, 11.99), (.44, 12.02)], 22, 2.4, 1, False)
    m.scolpito("deco_leuca_marmo", capitello(.43, 1.12, .98, 8), c, 12.0, -g)
    return m


STEMMI = []


def main():
    quali = sys.argv[1:]
    if not quali or "texture" in quali:
        disegni()
        rampa("leuca_carparo_scuro", (84, 66, 44), (158, 132, 92), (198, 171, 126), 31)
    for nome, fa in (("leuca_colonna", colonna), ("leuca_porticato", porticato), ("leuca_croce_1901", croce1901), ("leuca_croce_pietrina", pietrina), ("leuca_colonna_romana", romana)):
        if not quali or nome in quali:
            if fa is porticato:
                STEMMI.extend(scudo(*x) for x in ((.44, .62, 2), (.50, .56, 7), (.40, .66, 11)))
                STEMMI.append(rosone())
            fa().scrivi()


if __name__ == "__main__":
    main()
