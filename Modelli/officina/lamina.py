"""Superfici per le carrozzerie tonde: i pezzi comuni di `<nome>_forma.py` (solo numpy, senza Blender).

La fascia bassa della carrozzeria si descrive "in giro" attorno all'auto: `Giro` trasforma un punto (x, y) in (s, r), dove
s è la strada dal centro del muso al centro della coda e r la distanza da un asse in pianta; attorno a muso e coda le
colonne si aprono a ventaglio, così gli angoli tondi restano tondi. `Lamina` è la superficie morbida r(s, z) che passa per
i punti letti sul disegno o sulle foto. Esempi: lancetta_ipsilon_forma.py, fiet_marea_forma.py."""
import math

import numpy as np


class Giro:
    """`davanti` e `dietro`: |y| oltre cui le colonne si aprono a ventaglio; `metri`: metri per radiante nel ventaglio."""

    def __init__(self, davanti, dietro, metri=0.80):
        self.a, self.b, self.g = davanti, dietro, metri
        self.quarto = metri * math.pi / 2
        self.totale = metri * math.pi + davanti + dietro

    def da(self, p):
        """(s, r) di un punto (x, y, ...)."""
        x, y = abs(float(p[0])), float(p[1])
        if y < -self.a:
            return self.g * math.atan2(x, -self.a - y), math.hypot(x, y + self.a)
        if y > self.b:
            return self.totale - self.g * math.atan2(x, y - self.b), math.hypot(x, y - self.b)
        return self.quarto + y + self.a, x

    def a_xy(self, s, r):
        if s < self.quarto:
            t = s / self.g
            return r * math.sin(t), -self.a - r * math.cos(t)
        if s > self.totale - self.quarto:
            t = (self.totale - s) / self.g
            return r * math.sin(t), self.b + r * math.cos(t)
        return r, s - self.quarto - self.a


class Lamina:
    """Spline a lamina sottile (thin plate) con un po' di lisciatura: z(u, v) per punti sparsi."""

    def __init__(self, uv, z, liscia):
        self.uv = np.asarray(uv, float)
        n = len(self.uv)
        K = self.nucleo(self.uv) + np.diag(np.broadcast_to(liscia, n))
        P = np.c_[np.ones(n), self.uv]
        A = np.block([[K, P], [P.T, np.zeros((3, 3))]])
        self.w = np.linalg.solve(A, np.r_[np.asarray(z, float), 0, 0, 0])

    def nucleo(self, q):
        d2 = ((q[:, None] - self.uv[None]) ** 2).sum(2)
        return np.where(d2 > 0, 0.5 * d2 * np.log(np.maximum(d2, 1e-12)), 0.0)

    def __call__(self, q):
        q = np.atleast_2d(np.asarray(q, float))
        return self.nucleo(q) @ self.w[:-3] + np.c_[np.ones(len(q)), q] @ self.w[-3:]


def lamina_in_giro(giro, punti, alto=1.3, bordo=0.7):
    """Lamina r(s, z * alto) dai punti [((x, y, z), liscia)]. Quelli vicini alla mezzeria entrano anche specchiati: lì la
    lamiera dev'essere dritta."""
    uv, r, l = [], [], []
    for q, peso in punti:
        s, d = giro.da(q)
        for s2 in ([s, -s] if s < bordo else [s, 2 * giro.totale - s] if s > giro.totale - bordo else [s]):
            uv.append((s2, q[2] * alto))
            r.append(d)
            l.append(peso)
    return Lamina(uv, r, np.array(l))


def tab(pts):
    a = np.array(sorted((float(u), float(v)) for u, v in pts))
    return a[:, 0], a[:, 1]


def morbida(pts):
    """Curva monotona a tratti (Fritsch-Carlson) per i punti dati."""
    x, y = tab(pts)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(a):
        a = min(max(a, x[0]), x[-1])
        i = min(int(np.searchsorted(x, a, side="right")) - 1, len(h) - 1)
        t = (a - x[i]) / h[i]
        return float(y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1))
    return f


def misto(a, b, y, y0, y1):
    """Da `a` a `b` mentre y va da y0 a y1, senza spigoli."""
    t = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t


def inviluppo(pts):
    """Inviluppo convesso: i contorni dei vetri letti a mano hanno tacche di qualche millimetro, e il taglio li vuole convessi."""
    pts = sorted(set((round(a, 4), round(b, 4)) for a, b in pts))
    gira = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    out = []
    for giro in (pts, pts[::-1]):
        h = []
        for p in giro:
            while len(h) > 1 and gira(h[-2], h[-1], p) <= 1e-7:
                h.pop()
            h.append(p)
        out += h[:-1]
    return out
