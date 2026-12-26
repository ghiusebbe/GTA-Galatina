#!/usr/bin/env python3
"""
La gente in costume da bagno per le spiagge. Niente Blender: corpi veri di MakeHuman (CC0, vedi Tools/corpo_makehuman.py per
scaricare i due zip) sotto le teste dei passanti che abbiamo già (Microsoft Rocketbox, MIT), sullo stesso scheletro.

    git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/folla_*.fbx"
    python3 Tools/bagnanti.py --mpfb <mpfb.zip> --assets <makehuman_system_assets_cc0.zip>

Per ogni voce di CORPI: modella il corpo (età, muscoli, peso), lo mette sulle ossa del passante, gli cuce sopra la testa, veste il
costume (calzoncini, canottiera e pareo sono stoffa a sé, staccata dalla pelle) e scrive

  Personaggi/bagnante_*.fbx            stesso scheletro, stesse animazioni, stesso viso del passante di partenza
  Personaggi/bagnante_*_tex/           il primo costume;  bagnante_*_tex_2, _3: gli altri ("texture" in personaggi.json)
  Resources/Salento/pose_mare.json     le pose da spiaggia, osso per osso (World/Bagnante.cs)
  Resources/Salento/gente_mare.bytes   le figure leggere per chi sta lontano: gli stessi corpi, già in posa (World/Bagnanti.cs)

    --pose --lontani   rifà solo queste due cose, dagli FBX già scritti (non servono i due zip)

Un corpo senza costume non si scrive e non si disegna mai: vestito() lo controlla.
"""
import argparse
import heapq
import json
import math
import multiprocessing
import os
import random
import re
import struct
import sys

import numpy as np

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:                                  # il Python di Blender: Tools/anziani.py da qui usa solo sulle_ossa
    Image = ImageDraw = ImageFont = None

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from corpo_makehuman import OSSA, Libreria          # noqa: E402
from fbx_corpo import PERSONAGGI, Clip, Corpo, a_quat, normali           # noqa: E402

LATO = 512

# nome, passante che dà la testa, sesso, corpo (vedi Libreria.umano), taglio, costumi. taglio: la stoffa staccata dalla pelle;
# i costumi dello stesso corpo hanno tutti lo stesso taglio e cambiano colore e disegno
CORPI = [
    ("bagnante_uomo_01", "folla_uomo_07", "male", dict(muscoli=.66, peso=.52), dict(calzoncini=.60, canottiera=True), [
        ("bagnino", "banda", (188, 34, 34), (244, 240, 232)), ("canottiera", "banda", (36, 84, 150), (240, 238, 230)),
        ("canottiera", "tinta", (70, 78, 62), (232, 196, 90))]),
    ("bagnante_uomo_02", "folla_uomo_02", "male", dict(muscoli=.56, peso=.50), dict(calzoncini=.60), [
        ("calzoncini", "fiori", (30, 110, 92), (236, 214, 120)), ("calzoncini", "banda", (36, 84, 150), (240, 238, 230)),
        ("calzoncini", "tinta", (226, 118, 52), (244, 236, 220))]),
    ("bagnante_uomo_03", "folla_uomo_03", "male", dict(muscoli=.60, peso=.62, anni=.56), dict(calzoncini=.68), [
        ("calzoncini", "righe", (242, 238, 226), (52, 108, 160)), ("calzoncini", "tinta", (186, 40, 38), (240, 236, 226)),
        ("calzoncini", "fiori", (30, 42, 82), (232, 120, 90))]),
    ("bagnante_uomo_04", "folla_anziano_01", "male", dict(muscoli=.42, peso=.80, anni=.74), dict(calzoncini=.66), [
        ("calzoncini", "tinta", (104, 116, 84), (230, 226, 210)), ("calzoncini", "righe", (206, 190, 158), (110, 92, 70)),
        ("calzoncini", "banda", (34, 46, 84), (230, 230, 230))]),
    ("bagnante_donna_01", "folla_donna_04", "female", dict(muscoli=.52, peso=.46, ideale=.6), dict(), [
        ("intero", "tinta", (190, 34, 46), (250, 240, 230)), ("bikini", "tinta", (26, 142, 150), (245, 240, 225)),
        ("intero", "righe", (238, 236, 228), (36, 56, 104))]),
    ("bagnante_donna_02", "folla_donna_02", "female", dict(muscoli=.56, peso=.42, ideale=.6), dict(), [
        ("bikini", "fiori", (236, 188, 60), (214, 74, 62)), ("intero", "pois", (30, 36, 62), (240, 238, 230)),
        ("bikini", "righe", (240, 238, 230), (198, 52, 60))]),
    ("bagnante_donna_03", "folla_donna_03", "female", dict(muscoli=.50, peso=.58), dict(), [
        ("bikini", "tinta", (226, 104, 84), (250, 230, 210)), ("intero", "fiori", (22, 92, 88), (240, 196, 130)),
        ("intero", "tinta", (34, 34, 40), (230, 230, 230))]),
    ("bagnante_donna_04", "folla_anziana_01", "female", dict(muscoli=.42, peso=.74, anni=.72), dict(pareo=.50), [
        ("intero", "fiori", (34, 82, 142), (240, 238, 228)), ("intero", "righe", (232, 134, 70), (250, 236, 206))]),
]


def liscio(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def campana(d, s):
    return np.exp(-(d / s) ** 2)


def verso(*d):
    d = np.array(d, float)
    return d / np.linalg.norm(d)


class Posa:
    """Una posa costruita osso per osso sullo scheletro, in direzioni del mondo (spazio Unity: x a destra di chi guarda verso z)."""
    def __init__(self, c, clip, t=0.0):
        self.c = c
        if clip:
            self.rot, self.pos = Clip(clip).a(t)
        else:                                               # a riposo, braccia aperte
            self.rot, self.pos = {o: a_quat(r) * [-1, -1, 1, 1] for o, (_, _, r) in c.ossa.items()}, {}

    def _mondo(self, osso, R):
        """Gira un osso attorno a sé stesso, nel mondo (matrice in spazio FBX)."""
        M = self.c.pose(self.rot, self.pos)
        su = self.c.ossa[osso][0]
        q = a_quat(M[su][:3, :3].T @ R @ M[osso][:3, :3])
        self.rot[osso] = np.array([-q[0], -q[1], q[2], q[3]])

    def gira(self, osso, asse, gradi):
        """asse e verso in spazio Unity (mano sinistra)"""
        a, x = -math.radians(gradi), verso(*asse) * [1, 1, -1]
        K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
        self._mondo(osso, np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K)

    def punta(self, osso, figlio, d):
        """Gira un osso del minimo che serve perché il figlio stia nella direzione d."""
        self.c.M = self.c.pose(self.rot, self.pos)
        a, b = verso(*(self.c.osso(figlio) - self.c.osso(osso))) * [1, 1, -1], verso(*d) * [1, 1, -1]
        v, c = np.cross(a, b), a @ b
        if np.linalg.norm(v) < 1e-9:
            return
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        self._mondo(osso, np.eye(3) + K + K @ K / (1 + c))

    def bacino(self, x, y, z):
        M = self.c.pose(self.rot, self.pos)
        p = np.linalg.inv(M["root"]) @ [x, y, -z, 1]
        self.pos["DEF-hips"] = np.array([p[0], p[1], -p[2]])

    def due(self, osso, figlio, d):
        """Lo stesso per sinistra (x negativa) e destra."""
        self.punta(osso + ".L", figlio + ".L", (-d[0], d[1], d[2]))
        self.punta(osso + ".R", figlio + ".R", d)


# ---------------------------------------------------------------------------------------------------------------- il corpo

class Pelle:
    """Una mesh con pesi e coordinate texture per angolo, che si può tagliare e scollare. Posa a T, spazio Unity."""
    def __init__(self, v, w, t, uv):
        self.v, self.w, self.t, self.uv = v, w, t, uv
        self.k = np.zeros(len(t), int)                      # 0 pelle, altrimenti il numero della stoffa

    def taglia(self, f, vera=None):
        """Taglia i triangoli lungo la linea f = 0 (un valore per vertice); rende f con i vertici nuovi, che valgono zero.
        vera(v): la stessa funzione, per cadere proprio sulla linea anche dove è curva."""
        v, w, t, uv, ke, f, nuovi, parti = list(self.v), list(self.w), [], [], [], list(f), {}, {}

        def mezzo(i, j):
            k = (min(i, j), max(i, j))
            a, b = k
            u = f[a] / (f[a] - f[b])
            if vera and k not in nuovi:
                x0, x1 = 0.0, 1.0
                for _ in range(9):
                    m = (x0 + x1) / 2
                    x0, x1 = (m, x1) if vera((v[a] * (1 - m) + v[b] * m)[None])[0] * f[a] > 0 else (x0, m)
                u = parti[k] = min(.97, max(.03, (x0 + x1) / 2))
            u = parti.get(k, u)
            if k not in nuovi:
                nuovi[k] = len(v)
                v.append(v[a] * (1 - u) + v[b] * u); w.append(w[a] * (1 - u) + w[b] * u); f.append(0.0)
            return nuovi[k], u if i == a else 1 - u

        for tr, c, e in zip(self.t, self.uv, self.k):
            segni = [f[i] > 1e-6 for i in tr], [f[i] < -1e-6 for i in tr]
            if not (any(segni[0]) and any(segni[1])):
                t.append(tr); uv.append(c); ke.append(e)
                continue
            giro, gu = [], []
            for k in range(3):
                i, j = tr[k], tr[(k + 1) % 3]
                giro.append(i); gu.append(c[k])
                if f[i] * f[j] < 0 and abs(f[i]) > 1e-6 and abs(f[j]) > 1e-6:
                    m, u = mezzo(i, j)
                    giro.append(m); gu.append(c[k] * (1 - u) + c[(k + 1) % 3] * u)
            for lato in (1, -1):
                q = [k for k, i in enumerate(giro) if f[i] * lato > -1e-6]
                for k in range(1, len(q) - 1):
                    t.append([giro[q[0]], giro[q[k]], giro[q[k + 1]]]); uv.append([gu[q[0]], gu[q[k]], gu[q[k + 1]]]); ke.append(e)
        self.v, self.w, self.t, self.uv, self.k = np.array(v), np.array(w), np.array(t), np.array(uv), np.array(ke)
        return np.array(f)

    def dentro(self, f):
        """I triangoli dalla parte positiva"""
        return f[self.t].sum(1) > 0

    def tieni(self, q):
        self.t, self.uv, self.k = self.t[q], self.uv[q], self.k[q]

    def vicini(self, t=None):
        t = self.t if t is None else t
        e = np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), axis=0)
        return np.r_[e, e[:, ::-1]]

    def ammorbidisci(self, v, quanto, giri, t=None):
        """Media coi vicini, quanto (0..1) per vertice: la stoffa tesa non segue ogni piega della pelle."""
        e = self.vicini(t)
        n = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1)
        for _ in range(giri):
            m = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) for k in range(3)], 1) / n[:, None]
            v = v + (m - v) * quanto[:, None]
        return v

    def scolla(self, f, gonfia, numero, vera=None):
        """La stoffa dalla parte f > 0: si taglia sul bordo, si stacca dalla pelle (che sotto sparisce) e si chiude con l'orlo.
        gonfia(v, n) dà i vertici della stoffa."""
        f = self.taglia(f, vera)
        q = self.dentro(f)
        t = self.t[q]
        # il bordo tagliato, lisciato lungo il giro
        e, volte = np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), axis=0, return_counts=True)
        e = e[(volte == 1) & (np.abs(f[e]) < 1e-6).all(1)]
        e = np.r_[e, e[:, ::-1]]
        n = np.bincount(e[:, 0], minlength=len(self.v))
        for _ in range(4 if vera else 0):
            m = np.stack([np.bincount(e[:, 0], self.v[e[:, 1], k], len(self.v)) for k in range(3)], 1)
            self.v = np.where((n == 2)[:, None], self.v * .5 + m / np.maximum(n, 1)[:, None] * .5, self.v)
        usati = np.unique(t)
        n = normali(self.v, self.t)
        mappa = np.full(len(self.v), -1)
        mappa[usati] = len(self.v) + np.arange(len(usati))
        nv = gonfia(self.v, n)[usati]
        conta = {}
        for tr, c in zip(t, self.uv[q]):
            for k in range(3):
                a, b = tr[k], tr[(k + 1) % 3]
                conta.setdefault((min(a, b), max(a, b)), []).append((a, b, c[k], c[(k + 1) % 3]))
        orlo, ou = [], []
        for x in conta.values():
            if len(x) == 1 and abs(f[x[0][0]]) < 1e-6 and abs(f[x[0][1]]) < 1e-6:
                a, b, ua, ub = x[0]
                orlo += [[mappa[b], mappa[a], a], [mappa[b], a, b]]
                ou += [[ub, ua, ua], [ub, ua, ub]]
        # la stoffa si piega più dolcemente della pelle: pesi mediati coi vicini
        w, e = self.w.copy(), self.vicini(t)
        c = np.maximum(np.bincount(e[:, 0], minlength=len(w)), 1)
        for _ in range(6):
            m = np.zeros_like(w)
            np.add.at(m, e[:, 0], w[e[:, 1]])
            w[usati] = w[usati] * .5 + m[usati] / c[usati, None] * .5
        self.v, self.w = np.r_[self.v, nv], np.r_[self.w, w[usati]]
        stoffa = np.r_[mappa[t], np.array(orlo)]
        self.t, self.uv = np.r_[self.t[~q], stoffa], np.r_[self.uv[~q], self.uv[q], np.array(ou)]
        self.k = np.r_[self.k[~q], np.full(len(stoffa), numero)]


def sulle_ossa(L, c, sesso, forma):
    """Il corpo di MakeHuman con le articolazioni sulle ossa del personaggio c, in posa a T. Rende una Pelle, i nomi delle ossa e
    le misure prese dal corpo (B)."""
    base = L.umano(sesso, **forma)
    q, facce, uv, uvf, pesi = L.leggero({"male": "male1591", "female": "female1605"}[sesso], base)
    ossa, terra = L.ossa(base), q[:, 1].min()
    c.posa()
    bacino, collo = c.osso("DEF-thigh.L")[1], c.osso("DEF-neck")[1]
    k = (collo - bacino) / (ossa["neck_01"][0][1] - ossa["thigh_l"][0][1])

    def qui(p):
        return (np.asarray(p) - [0, terra, 0]) * [-k, k, k]

    q, a, coda = qui(q), {o: qui(x[0]) for o, x in ossa.items()}, {o: qui(x[1]) for o, x in ossa.items()}
    # la posa del nostro scheletro che somiglia a quella di MakeHuman: braccia mezze giù, gambe un po' aperte
    p, fermo = Posa(c, None), Clip("Idle_Loop").a(0)[0]
    figlio = {}
    for S in "lr":
        for x, y in (("clavicle", "upperarm"), ("upperarm", "lowerarm"), ("lowerarm", "hand"), ("hand", "middle_01"), ("thigh", "calf"), ("calf", "foot"), ("foot", "ball")):
            figlio[f"{x}_{S}"] = f"{y}_{S}"
        for d in ("index", "middle", "pinky", "ring", "thumb"):
            figlio[f"{d}_01_{S}"], figlio[f"{d}_02_{S}"] = f"{d}_02_{S}", f"{d}_03_{S}"
    for o in figlio:
        if o.startswith("clavicle"):                        # le spalle come le tengono le animazioni del gioco
            p.rot[OSSA[o]] = fermo[OSSA[o]]
            continue
        p.punta(OSSA[o], OSSA[figlio[o]], a[figlio[o]] - a[o])
        if o.startswith("hand"):                            # il palmo dalla stessa parte
            S = o[-1]
            c.M = c.pose(p.rot, p.pos)
            asse = verso(*(a["middle_01_" + S] - a[o]))
            x = c.osso(OSSA["index_01_" + S]) - c.osso(OSSA["pinky_01_" + S])
            y = a["index_01_" + S] - a["pinky_01_" + S]
            x, y = x - asse * (x @ asse), y - asse * (y @ asse)
            ang = math.degrees(math.atan2(np.cross(x, y) @ asse, x @ y))
            prima = dict(p.rot)
            p.gira(OSSA[o], asse, ang)
            c.M = c.pose(p.rot, p.pos)
            z = c.osso(OSSA["index_01_" + S]) - c.osso(OSSA["pinky_01_" + S])
            if verso(*z) @ verso(*y) < verso(*x) @ verso(*y):
                p.rot = prima
                p.gira(OSSA[o], asse, -ang)
    M, R = c.pose(p.rot, p.pos), c.pose()
    F = np.diag([1, 1, -1, 1.])
    g = {o: (F @ M[h] @ F)[:3, 3] for o, h in OSSA.items()}
    # ogni pezzo sulla sua articolazione: gambe e braccia allungate quanto serve, il busto spostato poco per volta. Nelle nostre
    # animazioni le spalle stanno più alte e più indietro che in un corpo vero: il busto le segue a metà, il resto è nel braccio
    alti = [a["thigh_l"][1], a["spine_03"][1], a["upperarm_l"][1], a["neck_01"][1], a["head"][1]]
    d_anca, d_collo, d_testa = (g[o] - a[o] for o in ("thigh_l", "neck_01", "head"))
    d_spalla = d_collo + (g["upperarm_l"] - a["upperarm_l"] - d_collo) * [0, .35, .45]
    sposta = np.array([d_anca, d_anca * .4 + d_spalla * .6, d_spalla, d_collo, d_testa])
    spalla = {S: a["upperarm_" + S] + d_spalla * [0, 1, 1] + [(g["upperarm_" + S] - a["upperarm_" + S])[0] * .5, 0, 0] for S in "lr"}
    nomi = list(pesi)
    W = np.array([pesi[o] for o in nomi]).T
    tieni = np.sort(W, 1)[:, -4][:, None]
    W = np.where(W >= np.maximum(tieni, .02), W, 0)
    W /= W.sum(1)[:, None]
    v = np.zeros_like(q)
    for i, o in enumerate(nomi):
        if o in ("pelvis", "neck_01", "head") or o.startswith(("spine", "clavicle")):
            x = q + np.stack([np.zeros(len(q))] + [np.interp(q[:, 1], alti, sposta[:, j]) for j in (1, 2)], 1)
        else:
            fine, arrivo = (a[figlio[o]], g[figlio[o]]) if o in figlio else (coda[o], None)
            d = verso(*(fine - a[o]))
            r, da = q - a[o], g[o].copy()
            if o.startswith("upperarm"):                    # dal posto vero della spalla al gomito del gioco
                da = spalla[o[-1]]
                u = (r @ d) / np.linalg.norm(fine - a[o])
                x = da + r + u[:, None] * ((arrivo - da) - (fine - a[o]))
                v += W[:, i, None] * x
                continue
            if arrivo is not None:
                lung = np.linalg.norm(arrivo - g[o]) / np.linalg.norm(fine - a[o])
                r = r + (r @ d)[:, None] * d * (lung - 1)
                if o.startswith("thigh"):                   # le nostre anche sono strette: la coscia resta dov'è nel corpo vero
                    da[0] += (a[o][0] - g[o][0]) * .75
                    r[:, 0] -= (r @ d) / np.linalg.norm(fine - a[o]) * (a[o][0] - g[o][0]) * .35
                elif o.startswith("calf"):
                    da[0] += (a["thigh" + o[-2:]][0] - g["thigh" + o[-2:]][0]) * .40
                    r[:, 0] -= (r @ d) / np.linalg.norm(fine - a[o]) * (a["thigh" + o[-2:]][0] - g["thigh" + o[-2:]][0]) * .30
                elif o.startswith("foot"):
                    da[0] += (a["thigh" + o[-2:]][0] - g["thigh" + o[-2:]][0]) * .10
            x = r + da
        v += W[:, i, None] * x
    # e dalla posa di MakeHuman alle braccia aperte: l'inverso esatto di quello che farà lo scheletro
    A = np.array([F @ M[OSSA[o]] @ np.linalg.inv(R[OSSA[o]]) @ F for o in nomi])
    T = np.linalg.inv(np.einsum("vi,ijk->vjk", W, A))
    v = np.einsum("vjk,vk->vj", T, np.c_[v, np.ones(len(v))])[:, :3]
    t, cu = [], []
    for fa, fu in zip(facce, uvf):
        for i, j, m in ((0, 1, 2), (0, 2, 3)):
            t.append([fa[i], fa[j], fa[m]]); cu.append([uv[fu[i]], uv[fu[j]], uv[fu[m]]])
    pl = Pelle(v, W, np.array(t), np.array(cu))
    mezzo = np.where((np.abs(q[:, 0]) < .0015) & (q[:, 1] > .6 * k) & (q[:, 1] < a["thigh_l"][1]))[0]
    B = dict(donna=sesso == "female", collo=collo, icavallo=mezzo[np.argmin(q[mezzo, 1])])
    return pl, nomi, B


# ---------------------------------------------------------------------------------------------------------------- il collo

def giro_del_collo(pl, f):
    """I vertici sul taglio f = 0: angolo attorno al collo e raggio, in ordine."""
    i = np.where(np.abs(f) < 1e-6)[0]
    i = i[np.isin(i, pl.t)]
    return i


def cuci(c, pl, B):
    """Taglia la testa del passante sopra il colletto e porta il collo del corpo a combaciare. Rende la testa (Pelle, materiali e
    normali per angolo), con i vertici del passante ai loro posti."""
    v0, y0 = c.posa(), B["collo"]
    nomi = list(c.w)
    W = np.zeros((len(v0), len(nomi)))
    for k, o in enumerate(nomi):
        W[c.w[o][0], k] = c.w[o][1]
    n0 = c.normali_angoli()
    for alza in np.arange(.014, .060, .004):                # più in basso possibile, ma dove la testa ha pelle tutt'intorno
        q = c.m != 0
        t = Pelle(v0, np.c_[W], c.t[q], np.dstack([c.uvc[c.c[q]], n0[q]]))
        t.k = c.m[q]
        f0 = v0[:, 1] - y0 - alza + .30 * v0[:, 2]
        f = t.taglia(np.where(np.isin(np.arange(len(v0)), c.t[c.m == 1]), f0, 1))
        i = giro_del_collo(t, f)
        if len(i):                                          # solo il collo: code di cavallo e orecchini no
            r = np.hypot(t.v[i, 0], t.v[i, 2] - .01)
            i = i[(r < 1.45 * np.median(r)) & (r < .095)]
        z = (t.v[i, 2].min() + t.v[i, 2].max()) / 2 if len(i) else 0
        an = np.sort(np.arctan2(t.v[i, 0], t.v[i, 2] - z))
        if len(i) > 8 and np.diff(np.r_[an, an[0] + 2 * math.pi]).max() < 1.0:
            break
    t.tieni(t.dentro(f) | (t.k != 1))

    def profilo(v):
        a, r = np.arctan2(v[:, 0], v[:, 2] - z), np.hypot(v[:, 0], v[:, 2] - z)
        o = np.argsort(a)
        a, r = a[o], r[o]
        return lambda x: np.interp(x, np.r_[a - 2 * math.pi, a, a + 2 * math.pi], np.r_[r, r, r])

    testa = profilo(t.v[i])

    def altezza(v):
        return v[:, 1] - y0 - alza + .30 * v[:, 2]

    f = pl.taglia(altezza(pl.v) * np.where(np.abs(pl.v[:, 0]) < .12, 1, 0) - 1e-9 * (np.abs(pl.v[:, 0]) >= .12))
    j = giro_del_collo(pl, f)
    j = j[np.abs(pl.v[j, 0]) < .12]
    corpo = profilo(pl.v[j])
    h = altezza(pl.v)
    quanto = liscio(-.085, -.004, h) * (np.abs(pl.v[:, 0]) < .13)
    a, r = np.arctan2(pl.v[:, 0], pl.v[:, 2] - z), np.hypot(pl.v[:, 0], pl.v[:, 2] - z)
    r2 = np.maximum(r + (testa(a) - corpo(a)) * quanto, .02) - .0025 * liscio(.0, .006, h)
    pl.v[:, 0], pl.v[:, 2] = np.sin(a) * r2, z + np.cos(a) * r2
    # alla cucitura il collo segue le stesse ossa della testa, se no piegandola si apre
    wt = np.zeros((len(i), pl.w.shape[1]))
    for m, o in enumerate(B["ossa"]):
        if OSSA[o] in nomi:
            wt[:, m] = t.w[i, nomi.index(OSSA[o])]
    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    u = np.where(quanto > 0)[0]
    d = np.linalg.norm(pl.v[u][:, None] - t.v[i][None], axis=2)
    d = np.exp(-(d / .015) ** 2) + 1e-12
    pl.w[u] = pl.w[u] * (1 - quanto[u, None]) + (d @ wt) / d.sum(1)[:, None] * quanto[u, None]
    # sopra il taglio resta un centimetro nascosto dentro la testa, contro le fessure
    f = pl.taglia(np.where(np.abs(pl.v[:, 0]) < .13, .010 - altezza(pl.v), 1))
    pl.tieni(pl.dentro(f))
    B["taglio"] = lambda p: p[..., 1] - y0 - alza + .30 * p[..., 2]
    t.uv, t.n = t.uv[..., :2], t.uv[..., 2:]
    return t, nomi


# ---------------------------------------------------------------------------------------------------------------- la stoffa

CALZONCINI, CANOTTIERA, PAREO = 1, 2, 3


def misure(L, pl, B):
    """Altezze del cavallo, dell'ombelico e del petto, lette sul corpo."""
    v, uv = pl.v, pl.uv.reshape(-1, 2)
    idx = pl.t.ravel()
    B["cavallo"] = v[B["icavallo"], 1]
    punti = [idx[np.argmin(((uv - p) ** 2).sum(1))] for p in ((.326, .7025), (.4375, .7025))]
    B["punti"] = v[punti]
    B["petto"] = v[punti, 1].mean()
    B["ombelico"] = B["cavallo"] + (.245 if not B["donna"] else .230)
    B["vita"] = B["cavallo"] + (.150 if not B["donna"] else .125)
    return punti


def vesti(L, pl, B, taglio):
    """Stacca dalla pelle la stoffa larga (calzoncini, canottiera, pareo) e stira la pelle dove il costume sarà aderente."""
    punti = misure(L, pl, B)
    v, cav = pl.v, B["cavallo"]
    vicino = lambda p, a, b: liscio(b, a, np.linalg.norm(pl.v - p, axis=1))
    if B["donna"]:
        n = normali(pl.v, pl.t)
        q = np.maximum(vicino(v[punti[0]], .055, .095), vicino(v[punti[1]], .055, .095))
        pl.v = pl.ammorbidisci(pl.v, q * .9, 30) + n * (q * .007)[:, None]
        sotto = liscio(.10, .05, np.abs(pl.v[:, 0])) * liscio(cav + .13, cav + .07, pl.v[:, 1]) * (pl.v[:, 1] > cav - .02)
        pl.v = pl.ammorbidisci(pl.v, sotto * .5, 4)
    if "calzoncini" in taglio:
        orlo = B["orlo"] = taglio["calzoncini"]

        def larghi(v, n):
            f = np.minimum(B["vita"] - v[:, 1], v[:, 1] - orlo)
            q = (f > -1e-6).astype(float)
            u = v + n * (.004 + .004 * liscio(B["vita"], B["vita"] - .08, v[:, 1]))[:, None] * q[:, None]
            u = pl.ammorbidisci(u, q * .5 * (f > 1e-6), 6)
            u = u + n * (np.maximum(0, .005 - ((u - v) * n).sum(1)) * q)[:, None]
            # le gambe cadono dritte: dal cavallo in giù ogni gamba è un tubo che si allarga appena verso l'orlo
            for s in (-1, 1):
                k = (np.sign(v[:, 0]) == s) & (q > 0) & (v[:, 1] < cav + .02)
                bordo = k & (np.abs(v[:, 1] - orlo) < 1e-5)
                cx, cz = v[bordo, 0].mean(), v[bordo, 2].mean()
                d, d0 = u[k][:, [0, 2]] - [cx, cz], v[k][:, [0, 2]] - [cx, cz]
                r = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
                r2 = np.maximum(r, np.linalg.norm(d0, axis=1) + .006) + .007 * liscio(cav + .02, orlo, v[k, 1])
                u[k, 0], u[k, 2] = cx + d[:, 0] / r * r2, cz + d[:, 1] / r * r2
            return u
        pl.scolla(np.where(np.abs(pl.v[:, 0]) < .3, np.minimum(B["vita"] - pl.v[:, 1], pl.v[:, 1] - orlo), -1), larghi, CALZONCINI)
    if taglio.get("canottiera"):
        libera = ~np.isin(np.arange(len(pl.v)), pl.t[pl.k > 0])

        def giro(v):
            ax, davanti, c = np.abs(v[:, 0]), liscio(-.03, .03, v[:, 2]), B["collo"]
            fondo = c - .055 - .085 * davanti
            su = fondo + (ax / .086) ** 2 * (c + .035 - fondo) - v[:, 1]
            manica = .165 - .030 * liscio(c - .24, c - .15, v[:, 1]) + .10 * liscio(c - .25, c - .31, v[:, 1]) - ax
            return np.minimum(np.minimum(su, v[:, 1] - B["vita"]), manica)

        def cade(v, n):
            f = giro(v)
            q = (f > -1e-6).astype(float)
            u = v + n * ((.006 + .010 * liscio(1.32, 1.05, v[:, 1])) * q)[:, None]
            u = pl.ammorbidisci(u, q * .6 * (f > 1e-6), 8)
            u = u + n * (np.maximum(0, .005 - ((u - v) * n).sum(1)) * q)[:, None]
            u[:, 1] -= .035 * liscio(B["vita"] + .06, B["vita"], v[:, 1]) * q
            return u
        pl.scolla(np.where(libera, giro(pl.v), -1), cade, CANOTTIERA, giro)
    if "pareo" in taglio:
        gonna(pl, B, taglio["pareo"])


def gonna(pl, B, orlo):
    """Il pareo annodato in vita: un tubo di stoffa attorno alle gambe, che segue le cosce."""
    alti, m = np.linspace(B["vita"] + .015, orlo, 8), 22
    an = np.arange(m) / m * 2 * math.pi
    d = np.stack([np.sin(an), np.cos(an)], 1)
    zc, prima, anelli = -.01, None, []
    q = (np.abs(pl.v[:, 0]) < .26) & (pl.v[:, 1] < B["vita"] + .06)
    for k, y in enumerate(alti):
        s = pl.v[q & (np.abs(pl.v[:, 1] - y) < .045)][:, [0, 2]] - [0, zc]
        r = (s @ d.T).max(0)                                # la stoffa va dritta da una sporgenza all'altra
        r = r if prima is None else np.maximum(r, prima - .004)
        prima = r
        r = r + .008 + .004 * k + .006 * np.cos(an * 7 + k * .4) * k / 7
        anelli.append(np.c_[d[:, 0] * r, np.full(m, y) - (.05 * np.exp(-((an - 5.6) / .5) ** 2) if k == 7 else 0), zc + d[:, 1] * r])
    v = np.concatenate(anelli)
    nomi = list(OSSA)
    w = np.zeros((len(v), pl.w.shape[1]))
    su = liscio(B["cavallo"] - .10, B["vita"] - .02, v[:, 1])
    dx = liscio(-.09, .09, v[:, 0])
    giu = .35 * liscio(.60, .50, v[:, 1])
    w[:, B["ossa"].index("pelvis")] = su
    for s, p in (("r", dx), ("l", 1 - dx)):
        w[:, B["ossa"].index("thigh_" + s)] = (1 - su) * p * (1 - giu)
        w[:, B["ossa"].index("calf_" + s)] = (1 - su) * p * giu
    t, uv = [], []
    U = lambda i, k: (.675 + .305 * k / 7, .765 - .54 * i / m)          # dove nella texture c'era la testa di MakeHuman
    for k in range(7):
        for i in range(m):
            a, b, c, e = k * m + i, k * m + (i + 1) % m, (k + 1) * m + i, (k + 1) * m + (i + 1) % m
            for tr, co in (((a, c, b), ((i, k), (i, k + 1), (i + 1, k))), ((b, c, e), ((i + 1, k), (i, k + 1), (i + 1, k + 1)))):
                for g in (tr, tr[::-1]):
                    t.append(g); uv.append([U(*x) for x in (co if g is tr else co[::-1])])
    centro = pl.v[pl.t]
    coperti = (centro[..., 1].max(1) < B["vita"] - .03) & (centro[..., 1].min(1) > orlo + .10) & (np.abs(centro[..., 0]).max(1) < .3)
    pl.tieni(~coperti)
    t = np.array(t) + len(pl.v)
    pl.v, pl.w, pl.t, pl.uv = np.r_[pl.v, v], np.r_[pl.w, w], np.r_[pl.t, t], np.r_[pl.uv, np.array(uv)]
    pl.k = np.r_[pl.k, np.full(len(t), PAREO)]


# ---------------------------------------------------------------------------------------------------------------- la texture

def carta(v, n, t, uv, lato=LATO):
    """Per ogni punto della texture : dove sta sul corpo (posa a T) e da che parte guarda."""
    P, N, K = np.zeros((lato, lato, 3)), np.zeros((lato, lato, 3)), np.zeros((lato, lato), bool)
    for uv, t in zip(uv * [lato, -lato] + [0, lato], t):
        x0, y0 = np.maximum(np.floor(uv.min(0) - .5).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(uv.max(0) + .5).astype(int), lato - 1)
        a, b, d = uv
        det = (b[1] - d[1]) * (a[0] - d[0]) + (d[0] - b[0]) * (a[1] - d[1])
        if x1 < x0 or y1 < y0 or abs(det) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        l1 = ((b[1] - d[1]) * (X - d[0]) + (d[0] - b[0]) * (Y - d[1])) / det
        l2 = ((d[1] - a[1]) * (X - d[0]) + (a[0] - d[0]) * (Y - d[1])) / det
        # dentro il triangolo, più mezzo punto di margine uguale su tutti i lati
        q1, q2, q3 = .6 * np.linalg.norm(b - d) / abs(det), .6 * np.linalg.norm(a - d) / abs(det), .6 * np.linalg.norm(a - b) / abs(det)
        m = (l1 >= -q1) & (l2 >= -q2) & (l1 + l2 <= 1 + q3)
        yy, xx = np.where(m)
        w = np.stack([l1, l2, 1 - l1 - l2], -1)[m]
        P[y0 + yy, x0 + xx], N[y0 + yy, x0 + xx], K[y0 + yy, x0 + xx] = w @ v[t], w @ n[t], True
    return P, N / np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None], K


def rumore(P, f, seme):
    r = np.random.default_rng(seme).random((32, 32, 32))
    q = P * f
    i = np.floor(q).astype(int)
    u = q - i
    u = u * u * (3 - 2 * u)
    o = 0
    for k in range(8):
        a, b, d = k & 1, k >> 1 & 1, k >> 2
        o = o + r[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + d) % 32] * (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if d else 1 - u[..., 2])
    return o


def motivo(P, N, K, quale, a, b):
    """Il disegno della stoffa, steso sul corpo in metri veri: così continua sopra le cuciture della texture."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, b = np.array(a, float), np.array(b, float)
    if quale == "righe":
        k = liscio(-.12, .12, np.sin(y * 2 * math.pi / .046))
    elif quale == "banda":
        k = liscio(.112, .118, np.abs(x)) * liscio(.045, .036, np.abs(z + .01))
    elif quale == "pois":
        u, w = np.mod(np.arctan2(x, z + .02) * .14 / .034 + (np.floor(y / .030) % 2) * .5, 1) - .5, np.mod(y / .030, 1) - .5
        k = liscio(.30, .22, np.hypot(u, w))
    elif quale == "fiori":
        # ogni fiore sta su un punto vero della pelle, steso sul suo piano: niente petali stirati
        k, r = np.zeros(x.shape), np.random.default_rng(11)
        tutti = np.argwhere(K & (y > .45) & (y < 1.45) & (np.abs(x) < .4))
        centri = []
        for i, j in tutti[r.permutation(len(tutti))[:4000]]:
            p = P[i, j]
            if all(((p - q) ** 2).sum() > .056 ** 2 for q, _ in centri):
                centri.append((p, N[i, j]))
        for p, n in centri:
            t = np.array([n[2], 0, -n[0]])
            t = t / max(1e-6, np.linalg.norm(t))
            d3 = P - p
            du, dy = d3 @ t, d3 @ np.cross(n, t)
            d, an, f = np.hypot(du, dy), np.arctan2(dy, du), r.uniform(0, 6.3)
            vicino = (np.abs(d3 @ n) < .02) & (N @ n > .2)
            k = np.maximum(k, vicino * (liscio(1.1, .85, d / (.0145 + .0065 * np.cos(5 * an + f))) - .55 * liscio(.006, .004, d)))
        k = np.clip(k, 0, 1)
    else:
        k = np.zeros(x.shape)
    pieghe = 1 + (rumore(P * [1, .35, 1], 70, 3) - .5) * .16 + (rumore(P, 26, 4) - .5) * .10
    return (a * (1 - k[..., None]) + b * k[..., None]) * pieghe[..., None]


def aderente(P, N, B, base, abito):
    """Il costume da donna, dipinto sulla pelle: orlo più scuro e un filo d'ombra sotto. Rende il colore e quanta stoffa c'è."""
    tipo, disegno, a, b = abito
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    ax, c, cav = np.abs(x), B["petto"], B["cavallo"]
    davanti = liscio(-.02, .03, z)
    busto = ax < .205
    o, stoffa = base, np.zeros(x.shape)
    tela = motivo(P, N, busto, disegno, a, b)
    pezzi = []
    vita = B["vita"] - .022 - .012 * davanti
    gamba = y - (cav - .014 + np.maximum(0, ax - .028) * (.85 * davanti + .55 * (1 - davanti)))
    lx = np.abs(B["punti"][:, 0]).mean()
    scollo = c + .060 - .045 * campana(ax, .036) - 1.6 * np.maximum(0, ax - lx - .015) * davanti
    spallina = .0085 - np.abs(ax - (lx + .004 + .12 * np.maximum(0, y - c)))
    if tipo == "bikini":
        pezzi.append((np.minimum(gamba * .78, vita - y), .004))
        pezzi.append((np.minimum(scollo - y, y - (c - .075)) * davanti + np.minimum(c - .022 - y, y - (c - .060)) * (1 - davanti), .004))
        pezzi.append((np.where(y > np.where(davanti > .5, c + .03, c - .04), spallina, -1), .0025))
    else:
        su = np.where(davanti > .5, scollo, c - .070 + np.maximum(0, ax - .05) * .9)
        pezzi.append((np.minimum(gamba * .78, su - y), .004))
        pezzi.append((np.where(y > np.where(davanti > .5, c + .03, c - .10), spallina, -1), .0025))
    for d, filo in pezzi:
        d = np.where(busto, d, -1)
        o = o * (1 - .22 * np.clip(1 + d / .009, 0, 1) * (d <= 0))[..., None]
        k = liscio(-.0015, .0015, d)
        o = o * (1 - k[..., None]) + tela * (1 - .20 * campana(d - filo, .0022))[..., None] * k[..., None]
        stoffa = np.maximum(stoffa, k)
    return o, stoffa


def larga(P, N, K, B, quale, abito):
    """La stoffa staccata: calzoncini, canottiera, pareo."""
    tipo, disegno, a, b = abito
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    if quale == CALZONCINI:
        o = motivo(P, N, K, disegno if disegno != "banda" else "tinta", a, b)
        if disegno == "banda":
            k = liscio(.018, .014, np.abs(z + .012)) * liscio(.09, .11, np.abs(x))
            o = o * (1 - k[..., None]) + np.array(b, float) * k[..., None]
        for h in (B["orlo"] + .018, B["vita"] - .030):
            o = o * (1 - .22 * campana(y - h, .0025))[..., None]
        o = o * (1 - .22 * liscio(.030, .0, np.abs(x)) * liscio(B["cavallo"] + .06, B["cavallo"], y))[..., None]
        k = np.zeros(x.shape)
        for s in (-1, 1):                                   # il laccio
            k = np.maximum(k, (np.hypot((x - s * .009 - s * (B["vita"] - .015 - y) * .28) / .0035, np.maximum(0, np.abs(y - (B["vita"] - .042)) - .026) / .003) < 1) * (z > 0))
        return o * (1 - k[..., None]) + np.array([238., 234, 224]) * k[..., None]
    if quale == PAREO:
        o = motivo(P, N, K, disegno, a, b)
        return o * (1 - .20 * campana(y - .515, .003))[..., None]
    rosso = tipo == "bagnino"
    colore = (186, 34, 34) if rosso else (240, 238, 232)
    o = motivo(P, N, K, "tinta", colore, colore)
    if rosso:
        im = Image.new("L", (512, 80), 0)
        c = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        ImageDraw.Draw(im).text((256, 40), "SALVATAGGIO", 255, ImageFont.truetype(c, 58) if os.path.exists(c) else ImageFont.load_default(58), "mm")
        s = np.asarray(im.resize((170, 27), Image.BOX).resize((512, 80), Image.BILINEAR), float) / 255
        for vs, h in ((1, 1.20), (-1, 1.30)):
            u, w = np.round((.5 - vs * x / .29) * 511).astype(int), np.round((.5 - (y - h) / .046) * 79).astype(int)
            ok = (u >= 0) & (u < 512) & (w >= 0) & (w < 80) & ((N[..., 2] * vs) > .2) & (np.abs(x) < .15)
            k = np.where(ok, s[np.clip(w, 0, 79), np.clip(u, 0, 511)], 0)[..., None]
            o = o * (1 - k) + np.array([245., 242, 235]) * k
    return o


def allarga(o, K, giri=4):
    """Un filo di colore oltre il bordo delle isole, se no le mipmap ci portano dentro il fondo."""
    o, K = o.copy(), K.copy()
    for _ in range(giri):
        for s in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = ~K & np.roll(K, s, (0, 1))
            o[q] = np.roll(o, s, (0, 1))[q]
            K |= q
    return o


class Vestito:
    """Un bagnante finito: mesh del corpo, testa e texture. Si costruisce solo col costume addosso."""
    def __init__(self, L, voce):
        self.id, self.da, sesso, forma, taglio, self.abiti = voce
        self.c = c = Corpo(os.path.join(PERSONAGGI, self.da + ".fbx"))
        from corporature import togli                       # qui e non in cima: corporature.py usa già questo file
        togli(c)                                            # il corpo cambia: le forme fatte per quello vestito non valgono più
        self.pl, ossa, self.B = sulle_ossa(L, c, sesso, forma)
        pl, B = self.pl, self.B
        B["ossa"] = ossa
        self.testa, nt = cuci(c, pl, B)
        vesti(L, pl, B, taglio)
        self.taglio, self.nt = taglio, nt
        self.n = n = normali(pl.v, pl.t)
        if (pl.k == PAREO).any():                           # la stoffa a due facce: normale di fuori
            q = np.unique(pl.t[pl.k == PAREO])
            m = pl.v[q] * [1, 0, 1]
            n[q] = m / np.linalg.norm(m, axis=1)[:, None]
        self.carte = {k: carta(pl.v, n, pl.t[pl.k == k], pl.uv[pl.k == k]) for k in np.unique(pl.k)}
        self.pelle = np.asarray(L.pelle(("old_caucasian_" if forma.get("anni", .5) > .65 and sesso == "male" else "young_caucasian_") + sesso).resize((LATO, LATO), Image.BOX), float)
        self.img_testa = np.asarray(Image.open(os.path.join(PERSONAGGI, self.da + "_tex", c.mat[1] + "_color.png")).convert("RGB"), float)
        self._testa()

    def _testa(self):
        """Il colore della pelle si prende dal collo della testa; attorno alla cucitura testa e corpo hanno lo stesso colore."""
        t, B = self.testa, self.B
        q = t.k == 1
        nv = np.zeros_like(t.v)
        for k in range(3):
            np.add.at(nv, t.t[q][:, k], t.n[q][:, k])
        P, N, K = carta(t.v, nv / np.maximum(np.linalg.norm(nv, axis=1), 1e-9)[:, None], t.t[q], t.uv[q], self.img_testa.shape[0])
        h = B["taglio"](P)
        vicino = np.hypot(P[..., 0], P[..., 2] - .01) < .10
        collo = K & vicino & (h < .035) & (h > .0) & (self.img_testa.mean(2) > 45)
        self.base = np.median(self.img_testa[collo], axis=0)
        scuri = np.abs(self.img_testa / self.base - 1).max(2)   # i capelli sulla nuca restano
        k = (liscio(.045, .004, h) * K * vicino * np.where(N[..., 2] < .2, liscio(.62, .40, scuri), 1))[..., None]
        o = self.img_testa * (1 - k) + self.base * (1 + (rumore(P, 40, 5) - .5) * .05)[..., None] * k
        self.nuova_testa = np.clip(np.where(K[..., None], o, allarga(o, K)), 0, 255)

    def corpo(self, i):
        """La texture del corpo col costume i. Se il costume non copre quello che deve coprire, si ferma."""
        B, abito = self.B, self.abiti[i]
        P, N, K = self.carte[0]
        h = B["taglio"](P)
        collo = K & (h > -.10) & (h < .0)
        media = np.median(self.pelle[collo], axis=0)
        o = np.clip(self.pelle / media, .25, 1.5) ** .85 * self.base
        k = (liscio(-.045, -.004, h) * K * (np.abs(P[..., 0]) < .13))[..., None]
        o = o * (1 - k) + self.base * k
        o = o * (1 - .12 * liscio(.05, .0, P[..., 1]))[..., None]
        coperto = np.zeros(K.shape, bool)
        if B["donna"]:
            o, stoffa = aderente(P, N, B, o, ("intero",) + abito[1:] if "pareo" in self.taglio else abito)
            coperto = stoffa > .5
            for p in B["punti"]:
                if (K & ~coperto & (np.linalg.norm(P - p, axis=2) < .028)).any():
                    raise SystemExit(f"{self.id}: il costume {i + 1} non copre il petto")
        intimo = K & ~coperto & (np.abs(P[..., 0]) < .035) & (P[..., 1] < B["cavallo"] + .085) & (P[..., 1] > B["cavallo"] - .004)
        if intimo.any():
            raise SystemExit(f"{self.id}: il costume {i + 1} non copre il bacino")
        tutto = K.copy()
        for q, (Ps, Ns, Ks) in self.carte.items():
            if q:
                o = np.where(Ks[..., None], larga(Ps, Ns, Ks, B, q, abito), o)
                tutto |= Ks
        return np.clip(allarga(o, tutto), 0, 255)

    def scrivi_mesh(self):
        """Corpo e testa in una mesh sola dentro l'FBX (in memoria)."""
        pl, t, c = self.pl, self.testa, self.c
        nomi = self.nt + [OSSA[o] for o in self.B["ossa"] if OSSA[o] not in self.nt]
        w = np.zeros((len(t.v) + len(pl.v), len(nomi)))
        w[:len(t.v), :len(self.nt)] = t.w
        for k, o in enumerate(self.B["ossa"]):
            w[len(t.v):, nomi.index(OSSA[o])] += pl.w[:, k]
        # le normali del collo: quelle del corpo e della testa si incontrano alla cucitura
        n = self.n[pl.t]
        nt = t.n / np.maximum(np.linalg.norm(t.n, axis=2), 1e-9)[..., None]
        h = self.B["taglio"](t.v[t.t])
        vicini = np.where((np.abs(self.B["taglio"](pl.v)) < .02) & (np.abs(pl.v[:, 0]) < .13) & np.isin(np.arange(len(pl.v)), pl.t[pl.k == 0]))[0]
        q = np.where((t.k[:, None] == 1) & (h < .03) & (np.abs(t.v[t.t][..., 0]) < .13))
        d = np.linalg.norm(t.v[t.t][q][:, None] - pl.v[vicini][None], axis=2)
        p = np.exp(-(d / .02) ** 2) + 1e-9
        m = (p @ self.n[vicini]) / p.sum(1)[:, None]
        k = liscio(.03, .0, h[q])[:, None]
        nt[q] = nt[q] * (1 - k) + m * k
        n, nt = (x / np.maximum(np.linalg.norm(x, axis=2), 1e-9)[..., None] for x in (n, nt))
        c.cambia_mesh(np.r_[t.v, pl.v], w, nomi, np.r_[t.t, pl.t + len(t.v)], np.r_[t.uv, pl.uv], np.r_[nt, n], np.r_[t.k, np.zeros(len(pl.t), int)])


# ---------------------------------------------------------------------------------------------------------------- le pose

def pose(c):
    """Le pose da spiaggia, su un corpo qualsiasi: le rotazioni valgono per tutti. Chi sta steso ha la testa verso -z e guarda il
    mare (+z), come i lettini di Tools/modelli/spiaggia.py; y = 0 è il telo, o la sabbia sotto al lettino e alla sdraio."""
    tutte = {}

    def testa(p, d):
        p.punta("DEF-neck", "DEF-head", d)

    # steso sul telo, una gamba piegata e una mano sulla pancia
    p = Posa(c, "LayToIdle")
    p.bacino(0, .130, .02)
    p.punta("DEF-hips", "DEF-spine.001", (0, .02, -1)); p.punta("DEF-spine.001", "DEF-spine.002", (0, .06, -1))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, .03, -1)); p.punta("DEF-spine.003", "DEF-neck", (0, -.01, -1)); testa(p, (0, .30, -1))
    p.punta("DEF-thigh.R", "DEF-shin.R", (.16, -.02, 1)); p.punta("DEF-shin.R", "DEF-foot.R", (.10, -.03, 1)); p.punta("DEF-foot.R", "DEF-toe.R", (.45, .75, .55))
    p.punta("DEF-thigh.L", "DEF-shin.L", (-.10, .66, .75)); p.punta("DEF-shin.L", "DEF-foot.L", (.02, -.74, .67)); p.punta("DEF-foot.L", "DEF-toe.L", (-.08, -.28, 1))
    p.punta("DEF-upper_arm.R", "DEF-forearm.R", (.42, -.10, .90)); p.punta("DEF-forearm.R", "DEF-hand.R", (.22, -.02, .97)); 
    p.punta("DEF-upper_arm.L", "DEF-forearm.L", (-.62, -.05, .78)); p.punta("DEF-forearm.L", "DEF-hand.L", (.80, .42, .42))
    tutte["Mare_Supino"] = p

    # sul lettino con la testata alzata (cerniera a z -0,42, 39 gradi)
    p = Posa(c, "LayToIdle")
    p.bacino(0, .425, -.33)
    p.punta("DEF-hips", "DEF-spine.001", (0, .45, -.89)); p.punta("DEF-spine.001", "DEF-spine.002", (0, .62, -.78))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, .66, -.75)); p.punta("DEF-spine.003", "DEF-neck", (0, .66, -.75)); testa(p, (0, .92, -.38))
    p.punta("DEF-thigh.R", "DEF-shin.R", (.10, -.03, 1)); p.punta("DEF-shin.R", "DEF-foot.R", (.05, -.03, 1)); p.punta("DEF-foot.R", "DEF-toe.R", (.35, .80, .50))
    p.punta("DEF-thigh.L", "DEF-shin.L", (-.10, .50, .86)); p.punta("DEF-shin.L", "DEF-foot.L", (.02, -.62, .78)); p.punta("DEF-foot.L", "DEF-toe.L", (-.08, -.20, 1))
    p.punta("DEF-upper_arm.R", "DEF-forearm.R", (.42, -.62, .66)); p.punta("DEF-forearm.R", "DEF-hand.R", (-.45, .10, .88))
    p.punta("DEF-upper_arm.L", "DEF-forearm.L", (-.46, -.62, .60)); p.punta("DEF-forearm.L", "DEF-hand.L", (.55, .05, .83))
    tutte["Mare_Lettino"] = p

    # a pancia sotto, la testa sulle braccia
    p = Posa(c, "LayToIdle")
    p.gira("DEF-hips", (0, 0, 1), 180)
    p.bacino(0, .125, .02)
    p.punta("DEF-hips", "DEF-spine.001", (0, .05, -1)); p.punta("DEF-spine.001", "DEF-spine.002", (0, .07, -1))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, .08, -1)); p.punta("DEF-spine.003", "DEF-neck", (0, .10, -1)); testa(p, (0, .05, -1))
    p.gira("DEF-neck", (0, 0, 1), 30); p.gira("DEF-head", (0, 0, 1), 42)
    p.punta("DEF-thigh.L", "DEF-shin.L", (.09, -.05, 1)); p.punta("DEF-shin.L", "DEF-foot.L", (.05, .02, 1)); p.punta("DEF-foot.L", "DEF-toe.L", (.10, -.60, .80))
    p.punta("DEF-thigh.R", "DEF-shin.R", (-.14, -.05, 1)); p.punta("DEF-shin.R", "DEF-foot.R", (-.05, .02, 1)); p.punta("DEF-foot.R", "DEF-toe.R", (-.10, -.60, .80))
    p.punta("DEF-upper_arm.L", "DEF-forearm.L", (.78, -.20, -.58)); p.punta("DEF-forearm.L", "DEF-hand.L", (-.93, -.06, -.36))
    p.punta("DEF-upper_arm.R", "DEF-forearm.R", (-.78, -.20, -.58)); p.punta("DEF-forearm.R", "DEF-hand.R", (.95, -.02, -.28))
    tutte["Mare_Prono"] = p

    # seduto per terra, le braccia sulle ginocchia
    p = Posa(c, "Sitting_Idle_Loop")
    p.bacino(0, .115, -.22)
    p.punta("DEF-hips", "DEF-spine.001", (0, 1, -.25)); p.punta("DEF-spine.001", "DEF-spine.002", (0, 1, .04))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, 1, .22)); p.punta("DEF-spine.003", "DEF-neck", (0, 1, .32)); testa(p, (0, 1, .22))
    p.due("DEF-thigh", "DEF-shin", (.24, .74, .66)); p.due("DEF-shin", "DEF-foot", (-.06, -.86, .50)); p.due("DEF-foot", "DEF-toe", (.12, -.34, 1))
    p.due("DEF-upper_arm", "DEF-forearm", (.36, -.66, .66)); p.due("DEF-forearm", "DEF-hand", (-.30, -.16, .94))
    tutte["Mare_Seduto"] = p

    # sulla sdraio: la tela scende fino a 27 cm e risale dietro la schiena
    p = Posa(c, "Sitting_Idle_Loop")
    p.bacino(0, .405, -.02)
    p.punta("DEF-hips", "DEF-spine.001", (0, .86, -.50)); p.punta("DEF-spine.001", "DEF-spine.002", (0, .90, -.43))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, .92, -.38)); p.punta("DEF-spine.003", "DEF-neck", (0, .95, -.30)); testa(p, (0, 1, -.02))
    p.due("DEF-thigh", "DEF-shin", (.12, .44, .89)); p.due("DEF-shin", "DEF-foot", (.02, -.90, .42)); p.due("DEF-foot", "DEF-toe", (.12, -.42, 1))
    p.due("DEF-upper_arm", "DEF-forearm", (.26, -.90, .34)); p.due("DEF-forearm", "DEF-hand", (-.42, .06, .90))
    tutte["Mare_Sdraio"] = p

    # il bagnino sulla torretta: y = 0 è la pedana, il sedile sta a 34 cm
    p = Posa(c, "Sitting_Idle_Loop")
    p.bacino(0, .455, -.17)
    p.punta("DEF-hips", "DEF-spine.001", (0, 1, -.16)); p.punta("DEF-spine.001", "DEF-spine.002", (0, 1, -.08))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, 1, 0)); p.punta("DEF-spine.003", "DEF-neck", (0, 1, .08)); testa(p, (0, 1, .16))
    p.due("DEF-thigh", "DEF-shin", (.20, .06, .98)); p.due("DEF-shin", "DEF-foot", (-.02, -.96, .06)); p.due("DEF-foot", "DEF-toe", (.12, -.40, 1))
    p.due("DEF-upper_arm", "DEF-forearm", (.24, -.92, .26)); p.due("DEF-forearm", "DEF-hand", (-.22, -.10, .96))
    tutte["Mare_Torretta"] = p

    # sullo sgabello del chiosco, i gomiti sul banco: y = 0 è la pedana, il sedile a 76 cm, il banco 94 cm davanti a 55 cm
    p = Posa(c, "Sitting_Idle_Loop")
    p.bacino(0, .875, -.02)
    p.punta("DEF-hips", "DEF-spine.001", (0, 1, .12)); p.punta("DEF-spine.001", "DEF-spine.002", (0, 1, .22))
    p.punta("DEF-spine.002", "DEF-spine.003", (0, 1, .26)); p.punta("DEF-spine.003", "DEF-neck", (0, 1, .24)); testa(p, (0, 1, .14))
    p.due("DEF-thigh", "DEF-shin", (.26, -.34, .92)); p.due("DEF-shin", "DEF-foot", (.02, -.98, -.30)); p.due("DEF-foot", "DEF-toe", (.12, -.30, 1))
    p.due("DEF-upper_arm", "DEF-forearm", (.26, -.74, .70)); p.due("DEF-forearm", "DEF-hand", (-.36, .04, .92))
    tutte["Mare_Sgabello"] = p
    return tutte


# ---------------------------------------------------------------------------------------------------------------- le figure leggere

TRIANGOLI, RADI = 1200, 420
# quello che si vede da lontano: le pose qui sopra e qualche fotogramma delle clip. L'ordine è quello di Bagnanti.Posa
# (le clip Gesto_ sono di Tools/gesti_rocketbox.py: se cambiano, si rilancia con --lontani; le donne hanno la loro)
FOTOGRAMMI = [("in_piedi", "Gesto_Fermo_Loop", 0), ("parla", "Gesto_Discorre1_Loop", .3), ("braccia", "Gesto_Braccia_Loop", 0)] \
    + [(f"cammina_{k}", "Walk_Loop", k / 4) for k in range(4)] + [(f"corre_{k}", "Jog_Fwd_Loop", k / 4) for k in range(4)] \
    + [("galleggia", "Swim_Idle_Loop", 0), ("nuota_0", "Swim_Fwd_Loop", 0), ("nuota_1", "Swim_Fwd_Loop", .5)]


def sfoltisci(v, t, col, parte, quanti):
    """Toglie vertici finché restano quanti triangoli (errore quadrico, Garland-Heckbert). Ogni vertice che resta è uno di quelli di
    prima, al suo posto: pesi e colori restano giusti. col: un vettore di colore per vertice. parte: di che cosa è fatto ogni
    triangolo (pelle, stoffa, capelli); il confine fra una parte e l'altra tiene la sua linea. Restituisce triangoli e parti."""
    t = [list(map(int, x)) for x in t]
    facce = {}
    for i, x in enumerate(t):
        for a in x:
            facce.setdefault(a, set()).add(i)
    Q = {a: np.zeros((4, 4)) for a in facce}

    def piano(a, b, c):
        n = np.cross(v[b] - v[a], v[c] - v[a])
        l = np.linalg.norm(n)
        return n / max(l, 1e-12), l / 2

    lati = {}
    for i, x in enumerate(t):
        n, area = piano(*x)
        q = np.append(n, -n @ v[x[0]])
        q = np.outer(q, q) * area
        for a in x:
            Q[a] += q
        for a, b in ((x[0], x[1]), (x[1], x[2]), (x[2], x[0])):
            lati.setdefault((min(a, b), max(a, b)), []).append((parte[i], n))
    for (a, b), f in lati.items():                          # gli orli e i confini tengono la loro linea
        if len(f) == 1 or f[0][0] != f[1][0]:
            d = np.cross(v[b] - v[a], f[0][1])
            d /= max(np.linalg.norm(d), 1e-12)
            q = np.append(d, -d @ v[a])
            q = np.outer(q, q) * ((v[b] - v[a]) @ (v[b] - v[a])) * 2
            q *= 12 if len(f) == 1 else 3
            Q[a] += q; Q[b] += q
    omo = np.c_[v, np.ones(len(v))]

    def costo(a, b):
        """via a, resta b"""
        d = v[a] - v[b]
        dc = col[a] - col[b]
        return float(omo[b] @ (Q[a] + Q[b]) @ omo[b]) + 3e-2 * float(d @ d) * float(dc @ dc) + 1e-9 * float(d @ d)

    coda, versione, vivi = [], dict.fromkeys(facce, 0), len(t)

    def metti(a, b):
        for x, y in ((a, b), (b, a)):
            heapq.heappush(coda, (costo(x, y), x, y, versione[x], versione[y]))

    for a, b in lati:
        metti(a, b)
    while vivi > quanti and coda:
        _, a, b, va, vb = heapq.heappop(coda)
        if a not in facce or b not in facce or versione[a] != va or versione[b] != vb:
            continue
        restano = [i for i in facce[a] if b not in t[i]]
        gira = False
        for i in restano:                                   # niente facce rovesciate o ridotte a un filo
            n0, _ = piano(*t[i])
            n1, a1 = piano(*[b if x == a else x for x in t[i]])
            if n0 @ n1 < .25 or a1 < 1e-7:
                gira = True
                break
        if gira:
            continue
        for i in list(facce[a]):
            if b in t[i]:
                for x in t[i]:
                    if x != a:
                        facce[x].discard(i)
                t[i] = None
                vivi -= 1
            else:
                t[i] = [b if x == a else x for x in t[i]]
                facce[b].add(i)
        del facce[a]
        Q[b] += Q[a]
        versione[b] += 1
        for x in {x for i in facce[b] for x in t[i]} - {b}:
            metti(x, b)
    return np.array([x for x in t if x]), np.array([p for x, p in zip(t, parte) if x])


def campiona(im, uv, lato=256):
    """I colori (e l'opacità) di un'immagine sfocata a quel lato, in ogni punto di uv."""
    a = np.asarray(im.convert("RGBA").resize((lato, lato), Image.BOX), float)
    x, y = (np.clip((uv[..., i] if i == 0 else 1 - uv[..., i]) % 1.0 * lato, 0, lato - 1).astype(int) for i in (0, 1))
    return a[y, x]


def infittisci(t, uv, quanti):
    """Ogni triangolo in quattro. Restituisce triangoli, uv degli angoli e, per ogni vertice nuovo, i due di cui è il mezzo."""
    lati, dove = np.unique(np.sort(t[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1), axis=0, return_inverse=True)
    m, um = quanti + dove.reshape(-1, 3), (uv + uv[:, [1, 2, 0]]) / 2
    giri = [([0, 0], [1, 0], [1, 2]), ([0, 1], [1, 1], [1, 0]), ([0, 2], [1, 2], [1, 1]), ([1, 0], [1, 1], [1, 2])]
    f = lambda x, y: np.concatenate([np.stack([(x, y)[q][:, k] for q, k in g], 1) for g in giri])
    return f(t, m), f(uv, um), lati


def bordi_netti(t, parte, tinte, stoffa):
    """Dove la stoffa finisce il colore cambia di colpo: i vertici sul confine si sdoppiano, uno per parte.
    Restituisce il vertice di partenza di ognuno, i triangoli e i colori, uno per costume."""
    chiavi, nuovi = np.unique(np.c_[t.ravel(), np.repeat(parte, 3)], axis=0, return_inverse=True)
    nuovi = nuovi.reshape(-1, 3)
    fuori = []
    for k, x in enumerate(tinte):
        qui = parte >> k & 1
        giusti = (stoffa[k][t] == qui[:, None]).astype(float)
        medio = np.where(giusti.sum(1)[:, None] > 0, (x[t] * giusti[..., None]).sum(1) / np.maximum(giusti.sum(1), 1)[:, None], x[t].mean(1))
        somma, n = np.zeros((len(chiavi), 3)), np.zeros(len(chiavi))
        for j in range(3):
            np.add.at(somma, nuovi[:, j], np.where(giusti[:, j, None] > 0, x[t[:, j]], medio))
            np.add.at(n, nuovi[:, j], 1)
        fuori.append(somma / n[:, None])
    return chiavi[:, 0], nuovi, fuori


def texture(i, c):
    """Le immagini dei materiali di un bagnante già scritto, una lista per costume."""
    nome, da, costumi = CORPI[i][0], CORPI[i][1], CORPI[i][5]
    fuori = []
    for k in range(len(costumi)):
        cart = os.path.join(PERSONAGGI, nome + "_tex" + (f"_{k + 1}" if k else ""))
        fuori.append([Image.open(os.path.join(cart if j == 0 else os.path.join(PERSONAGGI, (nome if j == 1 else da) + "_tex"), m + "_color.png"))
                      for j, m in enumerate(c.mat)])
    return fuori


def lontano(i):
    """La figura leggera del corpo i: triangoli, colori per costume, e vertici e normali per ogni posa."""
    c = Corpo(os.path.join(PERSONAGGI, CORPI[i][0] + ".fbx"))
    costumi = texture(i, c)
    # il corpo si infittisce, così il bordo del costume si può seguire; le ciocche quasi trasparenti si buttano
    t, m, uv = c.t, c.m, c.uvc[c.c]
    ciocche = np.array(["opacity" in x for x in c.mat])[m]
    piene = np.ones(len(t), bool)
    for k in np.unique(m[ciocche]):
        piene[m == k] = campiona(costumi[0][k], uv[m == k])[..., 3].mean(1) > 90
    corpo = m == 0
    q = ~corpo & piene
    tc, uc, lati = infittisci(t[corpo], uv[corpo], len(c.v))
    t, uv, m = np.r_[tc, t[q]], np.r_[uc, uv[q]], np.r_[np.zeros(len(tc), int), m[q]]

    def tutti(w):
        return np.r_[w, (w[lati[:, 0]] + w[lati[:, 1]]) / 2]

    v = tutti(c.posa())                                     # braccia aperte: niente che si tocca
    _, chi, quante = np.unique(np.sort(t, 1), axis=0, return_inverse=True, return_counts=True)
    p, n = v[t].mean(1), -np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    q = (quante[chi.ravel()] == 1) | (p[:, 0] * n[:, 0] + p[:, 2] * n[:, 2] > 0)        # del pareo, a due facce, basta quella di fuori
    t, uv, m = t[q], uv[q], m[q]

    def tinta(x):
        return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-6)

    tinte, stoffa, parte = [], [], np.zeros(len(t), int)
    for k, tex in enumerate(costumi):
        x, mezzo = np.zeros((len(t), 3, 3)), np.zeros((len(t), 3))
        for j in np.unique(m):
            x[m == j], mezzo[m == j] = campiona(tex[j], uv[m == j], 128)[..., :3], campiona(tex[j], uv[m == j].mean(1))[..., :3]
        somma, n = np.zeros((len(v), 3)), np.zeros(len(v))
        np.add.at(somma, t, x); np.add.at(n, t, 1)
        x = somma / np.maximum(n, 1)[:, None]
        if k == 0:
            pelle = np.median(x[(tutti(c.pesi("forearm")[:, None])[:, 0] > .9) & (n > 0)], axis=0)
        tinte.append(x)
        stoffa.append(np.linalg.norm(tinta(x) - tinta(pelle), axis=1) > .085)
        parte |= ((np.linalg.norm(tinta(mezzo) - tinta(pelle), axis=1) > .085) | np.array(["opacity" in x for x in c.mat])[m]).astype(int) << k
    t, parte = sfoltisci(v, t, np.hstack(tinte) / 255, parte, TRIANGOLI)
    r, parte_r = sfoltisci(v, t, np.hstack(tinte) / 255, parte, RADI)       # oltre i sessanta metri: gli stessi vertici, meno triangoli
    fitti = len(t)
    usati, t, tinte = bordi_netti(np.r_[t, r], np.r_[parte, parte_r], tinte, stoffa)
    pose_, tutte = [], pose(c)
    sua = lambda k: k.replace("_Loop", "_lei_Loop") if CORPI[i][2] == "female" and os.path.exists(os.path.join(PERSONAGGI, "Clip", k.replace("_Loop", "_lei_Loop") + ".anim")) else k
    clip = [(n, Clip(sua(k)), u) for n, k, u in FOTOGRAMMI]
    for n, p in [(n, (p.rot, p.pos)) for n, p in tutte.items()] + [(n, k.a(u * k.fine)) for n, k, u in clip]:
        w = tutti(c.posa(*p))
        pose_.append((n, w[usati], normali(w, usati[t[:fitti]])[usati]))
    return t[:fitti], t[fitti:], tinte, pose_


def scrivi_lontani(figure, percorso):
    """Tutto little endian: quanti corpi, costumi, pose; poi per corpo vertici, triangoli, triangoli di chi è lontano, costumi,
    indici u16 (prima gli uni poi gli altri), colori u8 (3 per vertice, per costume) e per posa posizioni i16 (millimetri) e normali i8."""
    o = bytearray(struct.pack("<HHH", len(figure), max(len(f[2]) for f in figure), len(figure[0][3])))
    for t, r, col, ps in figure:
        o += struct.pack("<HHHH", len(col[0]), len(t), len(r), len(col)) + np.r_[t, r].astype("<u2").tobytes()
        for x in col:
            o += np.clip(np.round(x), 0, 255).astype("u1").tobytes()
        for _, w, n in ps:
            o += np.round(w * 1000).astype("<i2").tobytes() + np.round(n * 127).astype("i1").tobytes()
    open(percorso, "wb").write(o)


def scrivi_pose(percorso):
    """Le rotazioni locali di Unity, e le posizioni delle tre ossa che nelle clip si spostano, per lo scheletro degli uomini e per
    quello delle donne."""
    d = {"ossa": [], "ferme": ["Armature", "root", "DEF-hips"], "pose": []}
    for sesso, chi in (("uomo", "folla_uomo_02"), ("donna", "folla_donna_02")):
        c = Corpo(os.path.join(PERSONAGGI, chi + ".fbx"))
        for nome, p in pose(c).items():
            d["ossa"] = d["ossa"] or list(c.ordine)
            d["pose"].append({"nome": nome, "sesso": sesso, "pos": [round(float(x), 4) for o in d["ferme"] for x in p.pos[o]],
                              "rot": [round(float(x), 4) for o in d["ossa"] for x in p.rot[o]]})
    testo = json.dumps(d, ensure_ascii=False)
    open(percorso, "w", encoding="utf-8", newline="\n").write(testo + "\n")


# ---------------------------------------------------------------------------------------------------------------- i file

def meta(percorso, modello):
    """Il .meta di Unity, come quello di un file uguale già importato: solo il guid è suo (sempre lo stesso)."""
    if os.path.exists(percorso + ".meta"):
        return
    guid = "%032x" % random.Random("bagnante/" + os.path.basename(os.path.dirname(percorso)) + "/" + os.path.basename(percorso)).getrandbits(128)
    testo = open(modello + ".meta", encoding="utf-8").read()
    open(percorso + ".meta", "w", encoding="utf-8", newline="\n").write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def materiali(fbx, da, nome):
    """Il corpo e la testa prendono le texture nuove; rilievo e lucido del corpo (che erano dei vestiti) spariscono dall'FBX."""
    ogg = {o.id: o for o in fbx.oggetti if o.prop}
    via = set()
    for o in fbx.oggetti:
        if o.nome not in ("Texture", "Video"):
            continue
        file = o.f("RelativeFilename").p(0)
        if re.search(r"_body_(normal|specular)\.png$", file):
            via.add(o.id)
        elif re.search(r"_(body|head)_color\.png$", file):
            for f in o.figli:
                if f.nome in ("FileName", "Filename", "RelativeFilename"):
                    f.prop[0] = ("S", f.p(0).replace(da + "_tex", nome + "_tex").encode("latin1"))
    fbx.f("Objects").figli[:] = [o for o in fbx.oggetti if not (o.prop and o.id in via)]
    fbx.f("Connections").figli[:] = [c for c in fbx.legami if c.p(1) not in via and c.p(2) not in via]
    fbx.oggetti, fbx.legami = fbx.f("Objects").figli, fbx.f("Connections").figli
    D = fbx.f("Definitions")
    tolti = 0
    for t in D.figli:
        if t.nome == "ObjectType" and t.p(0) in ("Texture", "Video"):
            n = sum(ogg[i].nome == t.p(0) for i in via)
            t.f("Count").prop[0] = ("I", struct.pack("<i", t.f("Count").p(0) - n))
            tolti += n
    D.f("Count").prop[0] = ("I", struct.pack("<i", D.f("Count").p(0) - tolti))


def scrivi(L, i):
    b = Vestito(L, CORPI[i])
    b.scrivi_mesh()
    materiali(b.c.fbx, b.da, b.id)
    da = os.path.join(PERSONAGGI, b.da)
    fbx = os.path.join(PERSONAGGI, b.id + ".fbx")
    b.c.fbx.salva(fbx)
    meta(fbx, da + ".fbx")
    for k in range(len(b.abiti)):
        cart = os.path.join(PERSONAGGI, b.id + "_tex" + (f"_{k + 1}" if k else ""))
        os.makedirs(cart, exist_ok=True)
        meta(cart, da + "_tex")
        for m, im in [(b.c.mat[0], b.corpo(k))] + ([(b.c.mat[1], b.nuova_testa)] if k == 0 else []):
            f = os.path.join(cart, m + "_color.png")
            Image.fromarray(np.round(im).astype(np.uint8)).save(f, optimize=True)
            meta(f, os.path.join(da + "_tex", m + "_color.png"))
    print(f"{b.id}: {len(b.pl.t) + len(b.testa.t)} triangoli, {len(b.abiti)} costumi")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--mpfb"); a.add_argument("--assets")
    a.add_argument("--solo", help="numeri dei corpi da rifare, con la virgola (0 è il primo)")
    a.add_argument("--pose", action="store_true"); a.add_argument("--lontani", action="store_true")
    a = a.parse_args()
    quali = [int(x) for x in a.solo.split(",")] if a.solo else range(len(CORPI))
    risorse = os.path.dirname(os.path.normpath(PERSONAGGI))
    if a.mpfb and a.assets:
        L = Libreria(a.mpfb, a.assets)
        for i in quali:
            scrivi(L, i)
    elif not (a.pose or a.lontani):
        raise SystemExit("servono --mpfb e --assets (vedi Tools/corpo_makehuman.py), oppure --pose o --lontani")
    if a.pose:
        scrivi_pose(os.path.join(risorse, "pose_mare.json"))
    if a.lontani:
        with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
            figure = pool.map(lontano, range(len(CORPI)), chunksize=1)
        scrivi_lontani(figure, os.path.join(risorse, "gente_mare.bytes"))


if __name__ == "__main__":
    main()
