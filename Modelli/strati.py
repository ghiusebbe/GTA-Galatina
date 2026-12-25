"""
Statue da nicchia e gruppi in altorilievo ricalcati su una foto raddrizzata: si disegnano i contorni a strati (mantello, veste, cappa,
maniche...), ogni strato si gonfia dal bordo verso il mezzo, poi si incidono le pieghe lungo le linee lette sulla foto.

    st = strati.Strati(x0, z1, px)                  # angolo in alto a sinistra e pixel per metro del ritaglio raddrizzato
    st.gonfia([(px, py), ...], d0, alto, bordo)      # strato chiuso: parte da d0 e sale di `alto` entro `bordo` metri dal contorno
    st.pieghe([[(px, py), ...], ...], largo, alto)   # creste sull'ultimo strato (alto < 0 = solchi), che sfumano ai capi
    st.tubo([(px, py), ...], d, r0, r1)              # braccio, cordone, orlo
    pezzo = st.pelle(tris, dietro)                   # (vertici, facce) per scultura.posa, in metri rispetto a `origine`

I contorni si leggono a mano sulla foto: nessun pixel della foto entra nel modello. Vale per figure viste solo di fronte e di tre quarti
(nicchie, cimase): il dietro non c'è. Le teste si aggiungono a parte (statue.testa). Usato in galatina_carmine_figure.py.
"""
import math

import numpy as np

import statue


def curva(p, n=6, chiusa=False):
    """linea morbida che passa per i punti (Catmull-Rom)."""
    p = [np.array(q, float) for q in p]
    if len(p) < 3:
        return np.array([p[0] + (p[-1] - p[0]) * k / n for k in range(n + 1)])
    c = [p[-1]] + p + p[:2] if chiusa else [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for a, b, d, e in zip(c, c[1:], c[2:], c[3:]):
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    if not chiusa:
        out.append(p[-1])
    return np.array(out)


class Strati:
    def __init__(self, x0, z1, px, larg, alt, cella=0.006, origine=(0.0, 0.0)):
        self.x0, self.z1, self.px, self.c, self.o = x0, z1, px, cella, origine
        self.nx, self.nz = round(larg / px / cella) + 1, round(alt / px / cella) + 1
        self.X, self.Z = np.meshgrid(x0 + np.arange(self.nx) * cella, z1 - np.arange(self.nz) * cella)
        self.s = []

    def m(self, p):
        """pixel del ritaglio -> metri."""
        return np.array([(self.x0 + q[0] / self.px, self.z1 - q[1] / self.px) for q in p])

    def _dist(self, linea, chiusa=False):
        """distanza dalla linea spezzata, e quanto si è avanti lungo di essa (0-1)."""
        q = np.vstack([linea, linea[:1]]) if chiusa else linea
        lun = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        meglio, dove = np.full(self.X.shape, 9.0), np.zeros(self.X.shape)
        for i in range(len(q) - 1):
            a, v = q[i], q[i + 1] - q[i]
            L = max(1e-9, float(v @ v))
            t = np.clip(((self.X - a[0]) * v[0] + (self.Z - a[1]) * v[1]) / L, 0, 1)
            d = np.hypot(self.X - a[0] - t * v[0], self.Z - a[1] - t * v[1])
            k = d < meglio
            meglio[k], dove[k] = d[k], (lun[i] + t[k] * (lun[i + 1] - lun[i])) / max(1e-9, lun[-1])
        return meglio, dove

    def gonfia(self, contorno, d0, alto, bordo, morbido=True, pendio=None):
        q = curva(self.m(contorno), 5, True) if morbido else self.m(contorno)
        dentro = np.zeros(self.X.shape, bool)
        for (xa, za), (xb, zb) in zip(q, np.roll(q, -1, 0)):
            k = (za > self.Z) != (zb > self.Z)
            dentro ^= k & (self.X < (xb - xa) * (self.Z - za) / (zb - za if abs(zb - za) > 1e-12 else 1e-12) + xa)
        dist, _ = self._dist(q, True)
        h = d0 + alto * np.sqrt(np.clip(1 - (1 - np.clip(dist / bordo, 0, 1)) ** 2, 0, 1))
        if pendio:
            h = h + pendio(self.X, self.Z)
        self.s.append(np.where(dentro, h, -9.0))
        return self

    def pieghe(self, linee, largo, alto, sfuma=0.12):
        """cresta tonda con un solco per lato, sull'ultimo strato."""
        h = self.s[-1]
        for p in linee:
            dist, t = self._dist(curva(self.m(p), 5))
            u = dist / largo
            f = np.exp(-u * u * 1.4) - 0.45 * np.exp(-((u - 1.25) ** 2) * 3.0)
            f *= np.clip(t / sfuma, 0, 1) * np.clip((1 - t) / sfuma * 1.6 + 0.35, 0, 1)
            h = np.where(h > -5, h + alto * f, h)
        self.s[-1] = h
        return self

    def bozza(self, x, y, r, alto):
        """una gobba larga (ginocchio, petto) sull'ultimo strato."""
        (a, b), = self.m([(x, y)])
        u = np.hypot(self.X - a, self.Z - b) / r
        self.s[-1] = np.where(self.s[-1] > -5, self.s[-1] + alto * np.exp(-2.2 * u * u), self.s[-1])
        return self

    def tubo(self, linea, d, r0, r1=None, d1=None):
        r1, d1 = r0 if r1 is None else r1, d if d1 is None else d1
        dist, t = self._dist(curva(self.m(linea), 5))
        r = r0 + (r1 - r0) * t
        self.s.append(np.where(dist < r, d + (d1 - d) * t + np.sqrt(np.clip(r * r - dist * dist, 0, None)), -9.0))
        return self

    def pelle(self, tris, dietro=0.0, lisce=1):
        H = np.max(self.s, axis=0)
        M = H > -5
        for _ in range(lisce):                             # una passata leggera, solo fra vicini veri
            som, n = H * M * 4, M * 4.0
            for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
                som, n = som + np.roll(H * M, sh, ax), n + np.roll(M, sh, ax)
            H = np.where(M, som / np.maximum(n, 1), H)
        ids = np.full(M.shape, -1)
        q = M[:-1, :-1] & M[1:, :-1] & M[:-1, 1:] & M[1:, 1:]
        usati = np.zeros(M.shape, bool)
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            usati[a:a + q.shape[0], b:b + q.shape[1]] |= q
        ids[usati] = np.arange(usati.sum())
        v = np.c_[self.X[usati] - self.o[0], self.Z[usati] - self.o[1], H[usati]]
        jj, ii = np.nonzero(q)
        f = [tuple(t) for t in np.c_[ids[jj + 1, ii], ids[jj + 1, ii + 1], ids[jj, ii + 1], ids[jj, ii]]]
        # bordo: gli spigoli usati da una faccia sola; si lisciano e si tirano indietro fino al fondo
        uno = {}
        for t in f:
            for a, b in zip(t, t[1:] + t[:1]):
                if (b, a) in uno:
                    del uno[(b, a)]
                else:
                    uno[(a, b)] = 1
        vic = {}
        for a, b in uno:
            vic.setdefault(a, []).append(b)
            vic.setdefault(b, []).append(a)
        for _ in range(4):
            v2 = v.copy()
            for a, w in vic.items():
                v2[a] = 0.5 * v[a] + 0.5 * np.mean([v[b] for b in w], 0)
            v = v2
        k = {a: len(v) + i for i, a in enumerate(vic)}
        v = np.vstack([v, np.array([(v[a][0], v[a][1], dietro) for a in vic])])
        f += [(b, a, k[a], k[b]) for a, b in uno]
        return statue.alleggerisci(([tuple(p) for p in v], f), tris)


def unisci(*pezzi):
    """più pezzi (vertici, facce) in uno; ogni voce può essere (pezzo, dx, dz, dd[, scala[, inclinazione in gradi, antioraria]])."""
    v, f = [], []
    for p in pezzi:
        pz, dx, dz, dd, k, g = (tuple(p) + (0.0, 0.0, 0.0, 1.0, 0.0)[len(p) - 1:]) if isinstance(p[0], tuple) and isinstance(p[0][0], list) else (p, 0.0, 0.0, 0.0, 1.0, 0.0)
        c, s, n = math.cos(math.radians(g)), math.sin(math.radians(g)), len(v)
        v += [(dx + k * (a * c - b * s), dz + k * (a * s + b * c), dd + k * e) for a, b, e in pz[0]]
        f += [tuple(i + n for i in q) for q in pz[1]]
    return v, f
