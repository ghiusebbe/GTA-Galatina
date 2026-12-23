"""Statue senza Blender: forme morbide fuse in una pelle sola (numpy), con vesti a pieghe, teste e mani vere di MakeHuman (CC0).

    from scolpire import Statua, catena
    s = Statua(voxel=.02)
    s.veste(livelli, pieghe=..., seme=...)      il corpo sotto la stoffa, livello per livello, con le pieghe che si aprono scendendo
    s.rullo(a, b, r0, r1), s.palla(c, (rx, ry, rz)), s.blocco(c, (lx, ly, lz), giro)      braccia, spalle, libri...
    s.rulli(catena([...], r0, r1))              pieghe e bordi: una fila di rulli
    v, t, n, luce = s.pelle(3000)               vertici, triangoli (circa 3.000), normali, e quanta luce arriva a ogni vertice

Metri; x = destra di chi guarda la statua, y = in alto, z = indietro (la statua guarda verso -z, cioè verso chi guarda).
"""
import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, ".."))


def catena(punti, r0, r1=None):
    r1, k = r0 if r1 is None else r1, len(punti) - 1
    return [(a, b, r0 + (r1 - r0) * i / k, r0 + (r1 - r0) * (i + 1) / k) for i, (a, b) in enumerate(zip(punti, punti[1:]))]


def curva(punti, n=4):
    """Fila di punti addolcita (Catmull-Rom): n tratti fra un punto e l'altro."""
    p = np.array([punti[0], *punti, punti[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return [tuple(q) for q in out] + [tuple(p[-1])]


class Statua:
    def __init__(self, voxel=.02, morbido=.03):
        self.h, self.k, self.forme = voxel, morbido, []

    # ---- forme: (basso, alto, funzione distanza, morbidezza)
    def rullo(self, a, b, r0, r1=None, morbido=None):
        a, b, r1 = np.array(a, float), np.array(b, float), r0 if r1 is None else r1
        m = max(r0, r1)

        def d(P):
            ab = b - a
            t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
            return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (r0 + (r1 - r0) * t)
        self.forme.append((np.minimum(a, b) - m, np.maximum(a, b) + m, d, morbido))

    def rulli(self, lista, morbido=None):
        for a, b, r0, r1 in lista:
            self.rullo(a, b, r0, r1, morbido)

    def palla(self, c, r, giro=None, morbido=None):
        """Ellissoide; giro = matrice 3x3 (colonne = assi)."""
        c, r = np.array(c, float), np.array(r if np.ndim(r) else (r, r, r), float)
        G = np.eye(3) if giro is None else np.asarray(giro)
        m = np.abs(G) @ r

        def d(P):
            q = (P - c) @ G / r
            l = np.linalg.norm(q, axis=-1)
            return l * (l - 1) / np.maximum(np.linalg.norm(q / r, axis=-1), 1e-9)
        self.forme.append((c - m, c + m, d, morbido))

    def blocco(self, c, lati, giro=None, tondo=.01, morbido=None):
        c, l = np.array(c, float), np.array(lati, float) / 2 - tondo
        G = np.eye(3) if giro is None else np.asarray(giro)
        m = np.abs(G) @ (l + tondo)

        def d(P):
            q = np.abs((P - c) @ G) - l
            return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - tondo
        self.forme.append((c - m, c + m, d, morbido))

    def veste(self, livelli, pieghe=9, fondo=.03, seme=1, avvita=.25, davanti=None, morbido=None):
        """livelli: [(y, x, z, rx, rz, quanto si vedono le pieghe 0..1), ...] dal basso in alto. pieghe = quante attorno; fondo =
        profondità in metri; avvita = quanto girano salendo. davanti: funzione (angolo, y) -> metri da aggiungere (ginocchio, falda)."""
        L = np.array(sorted(livelli), float)
        r = np.random.default_rng(seme)
        n = int(pieghe)
        # pieghe di larghezza diversa: angoli irregolari, ognuna con la sua profondità, alcune che nascono più in basso
        ang = np.sort((np.arange(n) + r.uniform(-.33, .33, n)) / n * 2 * math.pi)
        prof, nasce, gira = r.uniform(.45, 1.15, n), r.uniform(0, .5, n), r.uniform(.6, 1.4, n) * avvita
        y0, y1 = L[0, 0], L[-1, 0]
        m = L[:, 3:5].max() + fondo * 1.6

        def d(P):
            y = P[..., 1]
            c = [np.interp(y, L[:, 0], L[:, k]) for k in range(1, 6)]
            x, z = P[..., 0] - c[0], P[..., 2] - c[1]
            a = np.arctan2(z / c[3], x / c[2])
            s = (y - y0) / (y1 - y0)
            onda = np.zeros_like(y)
            for k in range(n):
                w = (ang[(k + 1) % n] - ang[k - 1]) % (2 * math.pi) / 2
                da = (a - ang[k] - gira[k] * s + math.pi) % (2 * math.pi) - math.pi
                onda = np.maximum(onda, prof[k] * np.clip(1 - s * nasce[k] * 1.6, .25, 1) * np.cos(np.clip(da / w, -1, 1) * math.pi / 2) ** 1.4)
            e = np.sqrt((x / c[2]) ** 2 + (z / c[3]) ** 2)
            R = np.sqrt(x * x + z * z) / np.maximum(e, 1e-6)
            R = R + fondo * c[4] * (onda * 1.5 - .75)
            if davanti is not None:
                R = R + davanti(a, y)
            lato = (np.sqrt(x * x + z * z) - R) * .85
            return np.maximum(lato, np.maximum(y0 - y, y - y1))
        cx, cz = (L[:, 1].min(), L[:, 1].max()), (L[:, 2].min(), L[:, 2].max())
        self.forme.append((np.array([cx[0] - m, y0, cz[0] - m]), np.array([cx[1] + m, y1, cz[1] + m]), d, morbido))

    def forma(self, basso, alto, distanza, morbido=None):
        """Forma qualunque: distanza(P) = metri dalla superficie, negativi dentro. basso, alto = scatola che la contiene."""
        self.forme.append((np.array(basso, float), np.array(alto, float), distanza, morbido))

    # ---- pelle
    def pelle(self, quanti=3000, lisciate=2, raggio=None):
        """Vertici, triangoli, normali e luce di ogni vertice (1 = in piena aria, 0 = in fondo a una piega), per le tinte."""
        h = self.h
        lo = np.min([f[0] for f in self.forme], 0) - 3 * h
        hi = np.max([f[1] for f in self.forme], 0) + 3 * h
        n = np.ceil((hi - lo) / h).astype(int) + 1
        D = np.full(n, 9.0)
        for a, b, d, k in self.forme:
            k = self.k if k is None else k
            i0 = np.maximum(((a - lo - k - 2 * h) / h).astype(int), 0)
            i1 = np.minimum(np.ceil((b - lo + k + 2 * h) / h).astype(int) + 1, n)
            g = np.stack(np.meshgrid(*(lo[q] + h * np.arange(i0[q], i1[q]) for q in range(3)), indexing="ij"), -1)
            s = tuple(slice(i0[q], i1[q]) for q in range(3))
            x, y = D[s], d(g)
            w = np.clip(.5 + .5 * (x - y) / k, 0, 1)
            D[s] = x * (1 - w) + y * w - k * w * (1 - w)
        v, t = reti(D, lo, h)
        v = liscia(v, t, lisciate)
        n = normali(v, t)
        # quanto è chiuso lo spazio davanti a ogni punto: la parte piena di un cubetto appena fuori dalla pelle
        r = max(2, round((raggio or 4 * h) / h))
        M = (D < 0).astype(np.float32)
        for ax in range(3):
            c = np.cumsum(np.concatenate([np.zeros_like(np.take(M, [0], ax)), M], ax), ax)
            i = np.arange(M.shape[ax])
            M = (np.take(c, np.minimum(i + r + 1, len(i)), ax) - np.take(c, np.maximum(i - r, 0), ax)) / (2 * r + 1)
        q = np.clip(((v + n * r * h * .55 - lo) / h).round().astype(int), 0, np.array(M.shape) - 1)
        luce = np.clip(1.12 - (M[tuple(q.T)] - .10) * 1.9, 0, 1)
        if len(t) > quanti:
            from bagnanti import sfoltisci
            t, _ = sfoltisci(v, t, luce[:, None] * .15, np.zeros(len(t), int), quanti)
            u, k = np.unique(t, return_inverse=True)
            v, n, luce, t = v[u], n[u], luce[u], k.reshape(-1, 3)
        return v, t, n, luce


def reti(D, lo, h):
    """Superficie a zero di una griglia ("surface nets"): un vertice per cella attraversata, un quadrato per spigolo."""
    S = D < 0
    c = np.zeros(tuple(np.array(D.shape) - 1), int)
    for i in range(8):
        a, b, e = i & 1, i >> 1 & 1, i >> 2 & 1
        c += S[a:S.shape[0] - 1 + a, b:S.shape[1] - 1 + b, e:S.shape[2] - 1 + e]
    att = (c > 0) & (c < 8)
    idx = -np.ones(att.shape, int)
    q = np.argwhere(att)
    idx[att] = np.arange(len(q))
    som, num = np.zeros((len(q), 3)), np.zeros(len(q))
    A = [np.array([i & 1, i >> 1 & 1, i >> 2 & 1]) for i in range(8)]
    for i in range(8):
        for ax in range(3):
            if A[i][ax]:
                continue
            j = A[i].copy(); j[ax] = 1
            p0, p1 = D[tuple((q + A[i]).T)], D[tuple((q + j).T)]
            k = (p0 < 0) != (p1 < 0)
            t = np.where(k, p0 / np.where(k, p0 - p1, 1), 0)
            som[k] += A[i] + (j - A[i]) * t[k, None]
            num += k
    v = lo + h * (q + som / num[:, None])
    T = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        s0 = np.take(S, range(S.shape[ax] - 1), ax); s1 = np.take(S, range(1, S.shape[ax]), ax)
        e = np.argwhere(s0 != s1)
        e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < S.shape[u] - 1) & (e[:, w] < S.shape[w] - 1)]
        dentro = S[tuple(e.T)]
        du, dw = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]
        f = np.stack([idx[tuple((e - du - dw).T)], idx[tuple((e - dw).T)], idx[tuple(e.T)], idx[tuple((e - du).T)]], 1)
        f[~dentro] = f[~dentro][:, ::-1]
        T += [f[:, [0, 1, 2]], f[:, [0, 2, 3]]]
    return v, np.concatenate(T)


def liscia(v, t, giri, a=.5, b=-.52):
    """Lisciata che non sgonfia (Taubin)."""
    i = np.concatenate([t[:, 0], t[:, 1], t[:, 2], t[:, 1], t[:, 2], t[:, 0]])
    j = np.concatenate([t[:, 1], t[:, 2], t[:, 0], t[:, 0], t[:, 1], t[:, 2]])
    n = np.bincount(i, minlength=len(v)).astype(float)
    for _ in range(giri):
        for k in (a, b):
            m = np.stack([np.bincount(i, v[j, q], len(v)) for q in range(3)], 1) / np.maximum(n, 1)[:, None]
            v = v + k * (m - v)
    return v


def normali(v, t):
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    n = np.stack([np.bincount(t.ravel(), np.repeat(f[:, k], 3), len(v)) for k in range(3)], 1)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
