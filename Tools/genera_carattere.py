"""Carattere del gioco, "Salento Tufo": le lettere del logo (SALENTO) portate a tutto l'alfabeto.

Non parte da un carattere di altri: le misure (aste, grazie a punta, spina a metà asta, bracci con lo sperone) sono prese
dal logo `Resources/Salento/Hud/logo_salento_stories.png`, e ogni lettera è costruita con le stesse poche regole.
Le minuscole sono maiuscole più piccole. I numeri sono larghi uguali, così soldi e orologio non ballano.

  python3 Tools/genera_carattere.py [cartella]          scrive SalentoTufo.ttf (di norma in Resources/Salento/Hud)
  python3 Tools/genera_carattere.py --prova foglio.png  disegna anche un foglio di prova

Serve: pip install fonttools shapely numpy pillow
"""
import math
import os
import sys

import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Hud")

ALTO = 700            # altezza delle maiuscole
PICCOLO = 0.80        # le minuscole, rispetto alle maiuscole


def curva(a, c, b, n=8):
    """Punti di una curva di Bezier quadratica da a a b (senza il primo)."""
    a, b, c = np.array(a, float), np.array(b, float), np.array(c, float)
    return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b) for t in np.linspace(0, 1, n + 1)[1:]]


def cubica(p0, p1, p2, p3, n=22):
    p = [np.array(q, float) for q in (p0, p1, p2, p3)]
    return [tuple((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]) for t in np.linspace(0, 1, n + 1)]


class Lettere:
    """Le lettere a una certa altezza. V = spessore delle aste, O = spessore dei tratti orizzontali."""

    def __init__(self, h=ALTO, peso=1.0):
        self.H = h
        self.V = 188 * peso
        self.O = 122 * peso
        self.G = 27 * peso           # quanto sporge la grazia
        self.N = 21 * peso           # quanto sporge la spina a metà
        self.k = peso

    # ---------------------------------------------------------------- pezzi

    def asta(self, x, y0=0, y1=None, v=None, giu=True, su=True, spina="sd", ym=None, sp=None):
        """Asta verticale col centro in x: grazie a punta sopra e sotto, spina a metà (s = a sinistra, d = a destra)."""
        y1 = self.H if y1 is None else y1
        v = v or self.V
        k, m = self.k, v / 2
        ym = (y0 + y1) / 2 if ym is None else ym

        def lato(con_spina):
            p = []
            if giu:
                g = m + self.G
                p += [(g, y0), (g, y0 + 40 * k)] + curva((g, y0 + 40 * k), (m + 2, y0 + 52 * k), (m, y0 + 104 * k))
            else:
                p += [(m, y0)]
            if con_spina:
                n = m + self.N
                p += [(m, ym - 58 * k)] + curva((m, ym - 58 * k), (m + 2, ym - 16 * k), (n, ym)) \
                    + curva((n, ym), (m + 2, ym + 16 * k), (m, ym + 58 * k))
            if su:
                g = m + self.G
                p += [(m, y1 - 104 * k)] + curva((m, y1 - 104 * k), (m + 2, y1 - 52 * k), (g, y1 - 40 * k)) + [(g, y1)]
            else:
                p += [(m, y1)]
            return p

        d = [(x + a, b) for a, b in lato("d" in spina)]
        s = [(x - a, b) for a, b in reversed(lato("s" in spina))]
        return Polygon(d + s).buffer(0)

    def storta(self, xg, xs, v=None, spina="sd", giu=True, su=True, y0=0, y1=None):
        """Asta inclinata: il piede ha il centro in xg, la testa in xs."""
        y1 = self.H if y1 is None else y1
        p = self.asta(0, y0, y1, v, giu, su, spina)
        t = (xs - xg) / (y1 - y0)
        return affinity.affine_transform(p, [1, t, 0, 1, xg - t * y0, 0])

    def braccio(self, x0, x1, y, verso, lungo=None, spesso=None):
        """Braccio orizzontale da x0 alla punta x1, col bordo esterno a quota y. verso: -1 lo sperone scende, +1 sale."""
        k = self.k
        s = spesso or self.O
        lungo = lungo or 190 * k
        d = 1 if x1 > x0 else -1
        r = 62 * k
        p = [(x0, 0), (x1, 0), (x1, lungo), (x1 - d * 46 * k, lungo)]
        p += curva((x1 - d * 46 * k, lungo), (x1 - d * (46 * k + 8), s + 6 * k), (x1 - d * (46 * k + r), s), 10)
        p += [(x0, s)]
        return Polygon([(a, y + verso * b) for a, b in p]).buffer(0)

    def braccetto(self, x0, x1, yc, alto=None, spesso=None):
        """Braccio di mezzo (E, F, H): sperone sopra e sotto."""
        k = self.k
        s = (spesso or self.O * 0.92) / 2
        a = (alto or 190 * k) / 2
        d = 1 if x1 > x0 else -1
        su = [(x1, a), (x1 - d * 40 * k, a)] + curva((x1 - d * 40 * k, a), (x1 - d * 48 * k, s + 4), (x1 - d * 96 * k, s), 8) + [(x0, s)]
        return Polygon([(px, yc + py) for px, py in su] + [(px, yc - py) for px, py in reversed(su)]).buffer(0)

    @staticmethod
    def ovale(cx, cy, rx, ry, n=2.35, passi=96):
        t = np.linspace(0, 2 * math.pi, passi, endpoint=False)
        c, s = np.cos(t), np.sin(t)
        return Polygon(list(zip(cx + rx * np.sign(c) * np.abs(c) ** (2 / n), cy + ry * np.sign(s) * np.abs(s) ** (2 / n))))

    def anello(self, cx, cy, rx, ry, v=None, o=None, n=2.35, ni=2.2):
        v, o = v or self.V, o or self.O
        return self.ovale(cx, cy, rx, ry, n).difference(self.ovale(cx, cy, rx - v, ry - o, ni))

    def punta(self, x, y, lato):
        """La spina sul fianco di una pancia: lato -1 a sinistra, +1 a destra."""
        k, n = self.k, self.N
        p = [(-20, -66 * k), (0, -58 * k)] + curva((0, -58 * k), (2, -16 * k), (n + 3, 0)) + curva((n + 3, 0), (2, 16 * k), (0, 58 * k)) + [(-20, 66 * k)]
        return Polygon([(x + lato * (a - 3), y + b) for a, b in p]).buffer(0)

    def tratto(self, punti, v=None, o=None):
        """Segno di pennello lungo una linea di mezzo: grosso dove va in verticale, sottile dove va in orizzontale."""
        v, o = v or self.V, o or self.O
        p = np.array(punti, float)
        tieni = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 1e-6]
        p = p[tieni]
        t = np.gradient(p, axis=0)
        t /= np.hypot(t[:, 0], t[:, 1])[:, None]
        w = np.sqrt((v * t[:, 1]) ** 2 + (o * t[:, 0]) ** 2) / 2
        nrm = np.c_[-t[:, 1], t[:, 0]] * w[:, None]
        a, b = p + nrm, p - nrm
        pezzi = [Polygon([a[i], a[i + 1], b[i + 1], b[i]]).convex_hull for i in range(len(p) - 1)]
        return unary_union(pezzi).buffer(1.5).buffer(-1.5)

    def sperone(self, x, y0, y1, lato, orecchio=1.0):
        """Terminale verticale di C, G, S e dei numeri: bordo dritto fuori, l'orecchio che supera la curva da una parte
        (orecchio 1 in alto, -1 in basso, 0 niente) e il taglio netto dall'altra. lato +1 guarda a destra."""
        k = self.k
        if orecchio < 0:
            p = self.sperone(0, 0, y1 - y0, lato, -orecchio)
            return affinity.translate(affinity.scale(p, 1, -1, origin=(0, 0)), x, y1)
        e = 92 * k * orecchio
        p = [(0, y0), (0, y1)]
        p += [(-34 * k, y1)] + curva((-34 * k, y1), (-48 * k, y1 - e * 0.72), (-98 * k, y1 - e), 8) if orecchio else [(-98 * k, y1)]
        p += [(-170 * k, y1 - e - 20 * k), (-170 * k, y0 + 108 * k)] + curva((-170 * k, y0 + 108 * k), (-128 * k, y0 + 66 * k), (-108 * k, y0), 8)
        return Polygon([(x + lato * a, b) for a, b in p]).buffer(0)

    # ---------------------------------------------------------------- lettere

    def fai(self, c):
        """La forma di un carattere e, se serve, la larghezza fissa."""
        H, V, O, G, k = self.H, self.V, self.O, self.G, self.k
        R = 14 * k                     # le tonde escono un poco sopra e sotto
        u = unary_union
        m = V / 2

        if c == "A":
            w = 330 * k
            sx, dx = self.storta(m, w / 2 + m - 22 * k, V * 0.92, "s", su=False), self.storta(w + m, w / 2 + m + 22 * k, V * 0.98, "d", su=False)
            testa = box(w / 2 + m - 118 * k, H - 44 * k, w / 2 + m + 118 * k, H)
            testa = u([testa, Polygon([(w / 2 + m - 118 * k, H - 44 * k), (w / 2 + m + 118 * k, H - 44 * k), (w / 2 + m + 92 * k, H - 100 * k), (w / 2 + m - 92 * k, H - 100 * k)])])
            foro = Polygon([(w / 2 + m - 62 * k, H * 0.335), (w / 2 + m + 62 * k, H * 0.335), (w / 2 + m + 7 * k, H * 0.74), (w / 2 + m - 7 * k, H * 0.74)])
            corpo = u([sx, dx, testa, Polygon([(m + 10, H * 0.19), (w + m - 10, H * 0.19), (w / 2 + m + 60 * k, H - 60 * k), (w / 2 + m - 60 * k, H - 60 * k)])])
            sotto = Polygon([(m + V * 0.46 + 14 * k, -5), (w + m - V * 0.49 - 14 * k, -5), (w + m - V * 0.49 - 44 * k, H * 0.17), (m + V * 0.46 + 44 * k, H * 0.17)])
            return corpo.difference(foro).difference(sotto.difference(u([sx, dx])))
        if c == "B":
            b1 = self.anello(m + 130 * k, H * 0.735, 205 * k, H * 0.265, V * 0.88, O)
            b2 = self.anello(m + 140 * k, H * 0.285, 222 * k, H * 0.285, V * 0.95, O)
            d = u([b1, b2]).intersection(box(m, -50, 2000, H + 50))
            piani = u([box(m, H - O, m + 135 * k, H), box(m, 0, m + 145 * k, O), box(m, H * 0.47, m + 130 * k, H * 0.47 + O * 0.80)])
            return u([self.asta(m, spina="s"), d, piani, self.punta(m + 362 * k, H * 0.285, 1)])
        if c in "CG":
            cx, rx = 232 * k, 232 * k
            a = self.anello(cx, H / 2, rx, H / 2 + R)
            apre = box(cx + 40 * k, H * 0.33, cx + 900, H * 0.70)
            a = a.difference(apre)
            a = u([a, self.punta(cx - rx, H / 2, -1), self.sperone(cx + rx + 4 * k, H * 0.615, H + 4 * k, 1)])
            if c == "C":
                return u([a, self.sperone(cx + rx + 4 * k, -4 * k, H * 0.375, 1, -1)])
            return u([a, self.asta(cx + rx - m * 0.86, 0, H * 0.475, V * 0.86, giu=False, su=True, spina="")])
        if c == "D":
            a = self.anello(m + 110 * k, H / 2, 268 * k, H / 2, V, O, 2.5).intersection(box(m + 90 * k, -50, 2000, H + 50))
            return u([self.asta(m, spina="s"), a, box(m, H - O, m + 115 * k, H), box(m, 0, m + 115 * k, O), self.punta(m + 378 * k, H / 2, 1)])
        if c == "E":
            return u([self.asta(m, spina="s"), self.braccio(m, 408 * k, H, -1), self.braccio(m, 422 * k, 0, 1), self.braccetto(m, 356 * k, H * 0.515)])
        if c == "F":
            return u([self.asta(m, spina="s"), self.braccio(m, 408 * k, H, -1), self.braccetto(m, 356 * k, H * 0.49)])
        if c == "H":
            x2 = 312 * k + m
            return u([self.asta(m, spina="s"), self.asta(x2, spina="d"), box(m, H / 2 - O * 0.47, x2, H / 2 + O * 0.47)])
        if c == "I":
            return self.asta(m)
        if c == "J":
            x = 262 * k
            l = cubica((x, H * 0.4), (x, H * 0.06), (x - 40 * k, O / 2 - R), (x - 120 * k, O / 2 - R)) + cubica((x - 120 * k, O / 2 - R), (x - 165 * k, O / 2 - R), (x - 190 * k, H * 0.10), (x - 215 * k, H * 0.15))[1:]
            return u([self.asta(x, H * 0.3, H, giu=False, spina="d", ym=H / 2), self.tratto(l).difference(box(-500, -100, x - 262 * k, H)), self.sperone(x - 262 * k, -4 * k, H * 0.36, -1, -1)])
        if c == "K":
            su = Polygon([(m, H * 0.36), (m, H * 0.58), (310 * k, H - 30), (480 * k, H - 30), (250 * k, H * 0.44)])
            giu = self.storta(400 * k, 232 * k, V * 1.02, "d", su=False, y1=H * 0.60)
            testa = self.asta(384 * k, H * 0.74, H, V * 0.72, giu=False, spina="")
            return u([self.asta(m, spina="s"), su.intersection(box(0, 0, 465 * k, H)), giu, testa])
        if c == "L":
            return u([self.asta(m), self.braccio(m, 408 * k, 0, 1, 205 * k)])
        if c == "M":
            w = 470 * k
            v = Polygon([(m - 40 * k, H), (m + 92 * k, H), (w / 2 + m, H * 0.42), (w + m - 92 * k, H), (w + m + 40 * k, H), (w / 2 + m + 40 * k, H * 0.07), (w / 2 + m - 40 * k, H * 0.07)])
            return u([self.asta(m, v=V * 0.88, spina="s"), self.asta(w + m, v=V * 0.88, spina="d"), v])
        if c == "N":
            w = 318 * k
            d = Polygon([(m - V * 0.44, H), (m + V * 0.52, H), (w + m + V * 0.44, 0), (w + m - V * 0.52, 0)])
            return u([self.asta(m, v=V * 0.88, su=False, spina="s"), self.asta(w + m, v=V * 0.88, giu=False, spina="d"), d,
                      box(m - V * 0.44 - G, H - 40 * k, m + V * 0.4, H), box(w + m - V * 0.4, 0, w + m + V * 0.44, 40 * k)])
        if c in "OQ":
            cx, rx = 240 * k, 240 * k
            a = u([self.anello(cx, H / 2, rx, H / 2 + R), self.punta(cx - rx, H / 2, -1), self.punta(cx + rx, H / 2, 1)])
            if c == "Q":
                a = u([a, Polygon([(cx + 40 * k, H * 0.10), (cx + 150 * k, H * 0.22), (cx + 285 * k, -58 * k), (cx + 236 * k, -104 * k), (cx + 124 * k, -66 * k)])])
            return a
        if c in "PR":
            b = self.anello(m + 130 * k, H * 0.70, 225 * k, H * 0.30, V * 0.92, O).intersection(box(m + 80 * k, -50, 2000, H + 50))
            a = u([self.asta(m, spina="s"), b, box(m, H - O, m + 135 * k, H), box(m, H * 0.40, m + 135 * k, H * 0.40 + O)])
            if c == "R":
                a = u([a, self.storta(372 * k, 262 * k, V * 0.98, "d", su=False, y1=H * 0.46)])
            else:
                a = u([a, self.punta(m + 355 * k, H * 0.70, 1)])
            return a
        if c == "S":
            return self.esse(414 * k)
        if c == "T":
            x = 232 * k
            return u([self.asta(x, su=False), self.braccio(x, 0, H, -1, 205 * k), self.braccio(x, 2 * x, H, -1, 205 * k)])
        if c == "U":
            w = 300 * k
            r = w / 2 + m * 0.94
            p = self.anello(w / 2 + m, r * 0.95 - R, r, r * 0.95, V * 0.94, O * 1.02, 2.3).intersection(box(-500, -100, 2000, r * 0.95 - R))
            return u([self.asta(m, r * 0.9 - R, H, V * 0.94, giu=False, spina="s", ym=H / 2), self.asta(w + m, r * 0.9 - R, H, V * 0.94, giu=False, spina="d", ym=H / 2), p])
        if c == "V":
            w = 330 * k
            return u([self.storta(w / 2 + m - 26 * k, m, V * 0.95, "s", giu=False), self.storta(w / 2 + m + 26 * k, w + m, V * 0.9, "d", giu=False)])
        if c == "W":
            w = 300 * k
            f = []
            for i in (0, 1):
                f += [self.storta(m + i * w + w * 0.33, m + i * w, V * 0.86, "s" if i == 0 else "", giu=False),
                      self.storta(m + i * w + w * 0.62, m + (i + 1) * w, V * 0.78, "d" if i == 1 else "", giu=False)]
            return u(f)
        if c == "X":
            w = 330 * k
            return u([self.storta(w + m, m, V * 0.98, ""), self.storta(m, w + m, V * 0.88, "")])
        if c == "Y":
            w = 340 * k
            su = u([self.storta(w / 2 + m - 10 * k, m, V * 0.92, "", giu=False, y0=H * 0.34), self.storta(w / 2 + m + 10 * k, w + m, V * 0.86, "", giu=False, y0=H * 0.34)])
            return u([su, self.asta(w / 2 + m, 0, H * 0.46, su=False, spina="sd", ym=H * 0.36)])
        if c == "Z":
            w = 408 * k
            d = Polygon([(6 * k, 0), (196 * k, 0), (w - 4 * k, H), (w - 200 * k, H)])
            return u([d, self.braccio(w - 60 * k, 8 * k, H, -1, 200 * k), self.braccio(60 * k, w + 6 * k, 0, 1, 200 * k), box(w - 150 * k, H - O, w - 4 * k, H), box(6 * k, 0, 150 * k, O)])

        # ------------------------------------------------------------ numeri (stessa larghezza)
        L = 412 * k                    # ingombro del numero
        if c == "0":
            return u([self.anello(L / 2, H / 2, L / 2, H / 2 + R, V * 0.90), self.punta(0, H / 2, -1), self.punta(L, H / 2, 1)])
        if c == "1":
            x = L / 2 + 18 * k
            fl = Polygon([(x - m, H), (x - m, H - 170 * k), (x - m - 96 * k, H - 200 * k), (x - m - 96 * k, H - 118 * k)])
            return u([self.asta(x, su=False), fl])
        if c == "2":
            a = L - m * 0.9
            l = cubica((70 * k, H * 0.845), (130 * k, H * 0.985), (a + 8 * k, H * 1.03), (a, H * 0.70)) + cubica((a, H * 0.70), (a - 4 * k, H * 0.50), (150 * k, H * 0.36), (96 * k, 40 * k))[1:]
            return u([self.tratto(l, V * 0.92, O), self.sperone(0, H * 0.60, H * 0.985, -1), self.braccio(26 * k, L + 6 * k, 0, 1, 205 * k), box(4 * k, 0, 180 * k, O * 0.9)])
        if c == "3":
            su, giu = self.anello(L * 0.44, H * 0.73, L * 0.50, H * 0.27 + R, V * 0.88), self.anello(L * 0.45, H * 0.285, L * 0.55, H * 0.285 + R, V * 0.94)
            a = u([su, giu]).difference(box(-200, H * 0.30, L * 0.34, H * 0.71)).difference(box(-200, -100, -10 * k, H + 100))
            return u([a, box(L * 0.31, H * 0.455, L * 0.60, H * 0.455 + O * 0.96), self.sperone(-6 * k, H * 0.645, H * 0.995, -1), self.sperone(-12 * k, 0, H * 0.355, -1, -1), self.punta(L, H * 0.285, 1)])
        if c == "4":
            x = L - m - 34 * k
            corpo = Polygon([(-14 * k, H * 0.20), (-14 * k, H * 0.33), (x - m - 40 * k, H), (x, H), (x, H * 0.20)])
            foro = Polygon([(118 * k, H * 0.20 + O * 0.98), (x - m, H * 0.20 + O * 0.98), (x - m, H * 0.72)])
            return u([corpo.difference(foro), self.asta(x, su=False, spina="d", ym=H * 0.62), self.braccetto(x, L + 18 * k, H * 0.20 + O * 0.49, 168 * k)])
        if c == "5":
            p = self.anello(L * 0.45, H * 0.31, L * 0.56, H * 0.31 + R, V * 0.94).difference(box(-200, H * 0.30, L * 0.40, H * 0.8)).difference(box(-200, -100, -12 * k, H))
            return u([p, box(26 * k, H * 0.44, 26 * k + V * 0.72, H - 10), box(26 * k, H - O, L * 0.7, H), self.braccio(60 * k, L - 14 * k, H, -1, 185 * k),
                      Polygon([(26 * k, H * 0.44), (L * 0.36, H * 0.44), (L * 0.46, H * 0.465), (L * 0.46, H * 0.63), (26 * k, H * 0.60)]),
                      self.sperone(-12 * k, 0, H * 0.35, -1, -1), self.punta(L * 1.01, H * 0.31, 1)])
        if c in "69":
            pancia = self.anello(L / 2, H * 0.30, L / 2, H * 0.30 + R, V * 0.90)
            schiena = self.anello(L / 2, H / 2, L / 2, H / 2 + R, V * 0.90).difference(box(L * 0.58, H * 0.2, 2000, H * 0.73)).difference(box(L * 0.5, -100, 2000, H * 0.45))
            s = u([pancia, schiena, self.sperone(L - 2 * k, H * 0.665, H * 0.995, 1), self.punta(0, H / 2, -1)])
            return s if c == "6" else affinity.rotate(s, 180, origin=(L / 2, H / 2))
        if c == "7":
            d = Polygon([(66 * k, 0), (66 * k + V * 1.02, 0), (L, H - O), (L, H), (L - 170 * k, H)])
            return u([d, box(40 * k, H - O, L, H), self.braccio(L - 30 * k, 0, H, -1, 200 * k), box(66 * k - G, 0, 66 * k + V * 1.02 + G, 40 * k)])
        if c == "8":
            su, giu = self.anello(L / 2, H * 0.735, L * 0.455, H * 0.265 + R, V * 0.84, O * 0.94), self.anello(L / 2, H * 0.275, L / 2, H * 0.275 + R, V * 0.90, O * 0.98)
            return u([su, giu, self.punta(0, H * 0.275, -1), self.punta(L, H * 0.275, 1)])

        # ------------------------------------------------------------ segni
        p = 78 * k                     # mezzo punto
        def punto(x, y, r=p):
            return self.ovale(x, y, r, r, 2.9, 40)
        def virgola(x, y):
            return u([punto(x, y), Polygon([(x - 8 * k, y - 60 * k), (x + p, y + 6), (x + p - 4, y - 70 * k), (x - 20 * k, y - 178 * k), (x - 62 * k, y - 150 * k)])])
        if c == ".": return punto(p, p)
        if c == "·": return punto(p, H * 0.42, p * 0.85)
        if c == ",": return virgola(p, p)
        if c == ":": return u([punto(p, p + H * 0.06), punto(p, H * 0.66)])
        if c == ";": return u([virgola(p, p), punto(p, H * 0.62)])
        if c == "…": return u([punto(p + i * 210 * k, p) for i in range(3)])
        if c == "!":
            return u([punto(98 * k, p), Polygon([(0, H), (196 * k, H), (196 * k, H - 60 * k), (138 * k, H * 0.33), (58 * k, H * 0.33), (0, H - 60 * k)])])
        if c == "?":
            a = 372 * k - m * 0.9
            l = cubica((70 * k, H * 0.845), (130 * k, H * 0.985), (a + 8 * k, H * 1.03), (a, H * 0.72)) + cubica((a, H * 0.72), (a - 6 * k, H * 0.55), (190 * k, H * 0.56), (190 * k, H * 0.33))[1:]
            return u([self.tratto(l, V * 0.92, O), self.sperone(0, H * 0.60, H * 0.985, -1), punto(190 * k, p)])
        if c in "'’‘":
            f = virgola(p, H - p)
            return affinity.rotate(f, 180, origin=(p, H - p - 40 * k)) if c == "‘" else f
        if c in "\"”“":
            f = u([virgola(p, H - p), virgola(p + 200 * k, H - p)])
            return affinity.rotate(f, 180, origin=(p + 100 * k, H - p - 40 * k)) if c == "“" else f
        if c in "«»":
            f = []
            for i in (0, 1):
                x = i * 165 * k
                f.append(Polygon([(x, H * 0.38), (x + 140 * k, H * 0.62), (x + 200 * k, H * 0.56), (x + 118 * k, H * 0.38), (x + 200 * k, H * 0.20), (x + 140 * k, H * 0.14)]))
            f = u(f)
            return f if c == "«" else affinity.scale(f, -1, 1, origin=(182 * k, 0))
        if c in "-–—":
            w = {"-": 210, "–": 330, "—": 480}[c] * k
            return Polygon([(0, H * 0.42 - O * 0.45), (w, H * 0.42 - O * 0.45), (w, H * 0.42 + O * 0.45), (0, H * 0.42 + O * 0.45)])
        if c == "+": return u([box(0, H * 0.42 - O * 0.45, 330 * k, H * 0.42 + O * 0.45), box(165 * k - O * 0.45, H * 0.42 - 165 * k, 165 * k + O * 0.45, H * 0.42 + 165 * k)])
        if c == "=": return u([box(0, H * 0.27, 330 * k, H * 0.27 + O * 0.8), box(0, H * 0.50, 330 * k, H * 0.50 + O * 0.8)])
        if c == "×": return affinity.rotate(self.fai("+"), 45)
        if c == "/": return Polygon([(0, -40 * k), (120 * k, -40 * k), (330 * k, H + 40 * k), (210 * k, H + 40 * k)])
        if c == "(" or c == ")":
            f = self.anello(330 * k, H / 2, 330 * k, H / 2 + 80 * k, V * 0.72, O * 0.7, 2.1, 2.0).intersection(box(-50, -200, 200 * k, H + 200))
            return f if c == "(" else affinity.scale(f, -1, 1, origin=(100 * k, 0))
        if c == "%":
            a = self.anello(110 * k, H * 0.75, 118 * k, H * 0.25, 84 * k, 70 * k)
            return u([a, affinity.translate(a, 350 * k, -H * 0.5), Polygon([(90 * k, 0), (190 * k, 0), (480 * k, H), (380 * k, H)])])
        if c == "°": return self.anello(105 * k, H - 105 * k, 105 * k, 105 * k, 62 * k, 62 * k, 2.1, 2.0)
        if c == "€":
            cx, rx = 262 * k, 200 * k
            a = self.anello(cx, H / 2, rx, H / 2 + R, V * 0.92).difference(box(cx + 8 * k, H * 0.32, cx + 900, H * 0.70))
            sb = [Polygon([(0, y), (330 * k, y), (352 * k, y + 74 * k), (22 * k, y + 74 * k)]) for y in (H * 0.355, H * 0.54)]
            return u([a, self.sperone(cx + rx, H * 0.655, H + 4 * k, 1), self.sperone(cx + rx, -4 * k, H * 0.31, 1, -1)] + sb)
        if c == "&":
            su = self.anello(200 * k, H * 0.75, 140 * k, H * 0.25 + R, V * 0.46, O * 0.62)
            giu = self.anello(200 * k, H * 0.28, 215 * k, H * 0.28 + R, V * 0.90, O).difference(box(270 * k, H * 0.27, 900, H * 0.62))
            g = Polygon([(66 * k, H * 0.62), (150 * k, H * 0.60), (250 * k, H * 0.52), (520 * k, 0), (330 * k, 0)])
            return u([su, giu, g, Polygon([(330 * k, H * 0.18), (420 * k, H * 0.10), (510 * k, H * 0.40), (400 * k, H * 0.40)])])
        if c == "*":
            r = Polygon([(-34 * k, 0), (34 * k, 0), (52 * k, 150 * k), (-52 * k, 150 * k)])
            return u([affinity.translate(affinity.rotate(r, a, origin=(0, 0)), 150 * k, H - 150 * k) for a in range(0, 360, 72)])
        if c == "★":
            r = [(330 * k if i % 2 == 0 else 158 * k) for i in range(10)]
            return Polygon([(330 * k + q * math.sin(i * math.pi / 5), H * 0.46 + q * math.cos(i * math.pi / 5)) for i, q in enumerate(r)])
        if c == "▲":
            return Polygon([(0, 40 * k), (230 * k, H * 0.94), (460 * k, 40 * k), (230 * k, 190 * k)])
        return None

    def esse(self, w):
        """La S del logo: due speroni verticali, quello in alto con l'orecchio che supera la curva."""
        H, V, O, k = self.H, self.V, self.O, self.k
        R = 14 * k
        t, b = H + R - O / 2, O / 2 - R
        sx, dx = V * 0.46, w - V * 0.46
        l = cubica((w - 76 * k, H * 0.86), (w - 120 * k, H * 0.935), (w * 0.62, t), (w * 0.49, t)) \
            + cubica((w * 0.49, t), (w * 0.20, t), (sx, H * 0.90), (sx, H * 0.735))[1:] \
            + cubica((sx, H * 0.735), (sx, H * 0.50), (dx, H * 0.53), (dx, H * 0.275))[1:] \
            + cubica((dx, H * 0.275), (dx, H * 0.10), (w * 0.80, b), (w * 0.51, b))[1:] \
            + cubica((w * 0.51, b), (w * 0.38, b), (120 * k, H * 0.065), (76 * k, H * 0.14))[1:]
        return unary_union([self.tratto(l, V * 0.96, O), self.sperone(w, H * 0.63, H + 6 * k, 1), self.sperone(0, -6 * k, H * 0.37, -1, -1)])


NUMERI = "0123456789"
SEGNI = ".,:;…!?'’‘\"”“«»-–—+=×/()%°€&*·★▲"
MAIUSCOLE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ACCENTI = {"À": "A`", "È": "E`", "É": "E´", "Ì": "I`", "Ò": "O`", "Ù": "U`", "Á": "A´", "Í": "I´", "Ó": "O´", "Ú": "U´",
           "Â": "A^", "Ê": "E^", "Î": "I^", "Ô": "O^", "Û": "U^", "Ä": "A¨", "Ë": "E¨", "Ï": "I¨", "Ö": "O¨", "Ü": "U¨"}
# coppie da avvicinare (in millesimi); valgono anche per le minuscole
COPPIE = {"AT": -62, "TA": -62, "AV": -70, "VA": -70, "AY": -66, "YA": -66, "AW": -40, "WA": -40, "LT": -60, "LV": -62, "LY": -66, "TO": -14, "OT": -14,
          "LU": -14, "PA": -52, "FA": -44, "RT": -14, "RV": -16, "TE": -6, "L'": -70, "L’": -70, "DA": -14, "AD": -10, "RY": -18, "TU": 0, "AO": -14, "OA": -14, "AC": -14,
          "AG": -14, "AU": -14, "VO": -18, "OV": -18, "LO": -12, "KO": -22, "CA": -6, "P.": -70, "T.": -50, "V.": -60, "F.": -56, "T,": -50, "V,": -60, "P,": -70}


def accento(tipo, h, k):
    """L'accento, col piede a 40 sopra la lettera e il centro in 0."""
    y = h + 34 * k
    a = Polygon([(-120 * k, y + 128 * k), (-20 * k, y + 128 * k), (74 * k, y + 14 * k), (52 * k, y), (-6 * k, y)])
    if tipo == "`": return a
    if tipo == "´": return affinity.scale(a, -1, 1, origin=(0, 0))
    if tipo == "^": return Polygon([(-120 * k, y), (-44 * k, y + 128 * k), (44 * k, y + 128 * k), (120 * k, y), (44 * k, y), (0, y + 62 * k), (-44 * k, y)])
    return unary_union([Lettere.ovale(s * 92 * k, y + 62 * k, 58 * k, 58 * k, 2.9, 40) for s in (-1, 1)])


def rifinisci(f, r=5):
    """Angoli appena smussati, come scolpiti nel tufo, e pochi punti."""
    f = f.buffer(9, join_style=1, quad_segs=3).buffer(-9, join_style=1, quad_segs=3)      # via le tacche dove due pezzi si toccano
    f = f.buffer(-r, join_style=1, quad_segs=3).buffer(2 * r, join_style=1, quad_segs=3).buffer(-r, join_style=1, quad_segs=3)
    return f.simplify(0.7)


def glifo(f, dx=0.0):
    pen = TTGlyphPen(None)
    parti = f.geoms if isinstance(f, MultiPolygon) else [f]
    for p in parti:
        if p.is_empty or p.area < 60: continue
        for i, anello in enumerate([p.exterior, *p.interiors]):
            pt = [(round(x + dx), round(y)) for x, y in anello.coords[:-1]]
            pt = [q for j, q in enumerate(pt) if q != pt[j - 1]]
            if len(pt) < 3: continue
            area = sum(pt[j - 1][0] * pt[j][1] - pt[j][0] * pt[j - 1][1] for j in range(len(pt)))
            if (area > 0) == (i == 0): pt.reverse()      # TrueType: fuori in senso orario, i fori al contrario
            pen.moveTo(pt[0])
            for q in pt[1:]: pen.lineTo(q)
            pen.closePath()
    return pen.glyph()


def costruisci(uscita):
    fianco = 26
    glifi, larghi, codici = {".notdef": glifo(box(60, 0, 340, 700).difference(box(110, 50, 290, 650)))}, {".notdef": (400, 60)}, {}
    nomi = {}

    def metti(c, f, k, fisso=None):
        nome = "uni%04X" % ord(c)
        f = rifinisci(f)
        x0, _, x1, _ = f.bounds
        if fisso:
            avanza, dx = fisso, (fisso - (x1 - x0)) / 2 - x0
        else:
            avanza, dx = (x1 - x0) + 2 * fianco * k, fianco * k - x0
        glifi[nome] = glifo(f, dx)
        larghi[nome] = (round(avanza), round(x0 + dx))
        codici[ord(c)] = nome
        nomi[c] = nome

    grandi, piccole = Lettere(ALTO, 1.0), Lettere(ALTO * PICCOLO, 0.86)
    for c in MAIUSCOLE:
        metti(c, grandi.fai(c), 1)
        metti(c.lower(), piccole.fai(c), 0.86)
    for c in NUMERI: metti(c, grandi.fai(c), 1, 468)
    for c in SEGNI: metti(c, grandi.fai(c), 1, 200 if c in ".:," else None)
    for c, (base, tipo) in ACCENTI.items():
        for lett, car, k in ((grandi, c, 1.0), (piccole, c.lower(), 0.86)):
            f = lett.fai(base)
            x0, _, x1, _ = f.bounds
            metti(car, unary_union([f, affinity.translate(accento(tipo, lett.H, k), (x0 + x1) / 2)]), k)
    for c, w in ((" ", 190), ("\u00a0", 190)):
        nomi[c] = codici[ord(c)] = "uni%04X" % ord(c)
        glifi[nomi[c]] = TTGlyphPen(None).glyph()
        larghi[nomi[c]] = (w, 0)

    ordine = list(glifi)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(ordine)
    fb.setupCharacterMap(codici)
    fb.setupGlyf(glifi)
    fb.setupHorizontalMetrics(larghi)
    fb.setupHorizontalHeader(ascent=900, descent=-210)
    fb.setupNameTable({"familyName": "Salento Tufo", "styleName": "Regular", "uniqueFontIdentifier": "SalentoTufo-1", "fullName": "Salento Tufo",
                       "psName": "SalentoTufo-Regular", "version": "Version 1.000"})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-210, usWinAscent=930, usWinDescent=230, sCapHeight=ALTO, sxHeight=round(ALTO * PICCOLO), usWeightClass=800)
    fb.setupPost()

    # spaziatura fra le coppie: tabella "kern" (la legge anche chi non usa GPOS) e "kern" di GPOS
    righe = []
    for (a, b), v in COPPIE.items():
        for x in {a, a.lower()}:
            for y in {b, b.lower()}:
                if x in nomi and y in nomi and v: righe.append(f"pos {nomi[x]} {nomi[y]} {v if x.isupper() else round(v * .86)};")
    fb.addOpenTypeFeatures("languagesystem DFLT dflt; languagesystem latn dflt; feature kern {\n" + "\n".join(sorted(set(righe))) + "\n} kern;")
    os.makedirs(uscita, exist_ok=True)
    dove = os.path.join(uscita, "SalentoTufo.ttf")
    fb.save(dove)
    print("scritto", os.path.relpath(dove), f"{os.path.getsize(dove) // 1024} kB,", len(ordine), "caratteri")
    return dove


def prova(ttf, png):
    from PIL import Image, ImageDraw, ImageFont
    righe = [("SALENTO", 190), ("ABCDEFGHIJKLM", 120), ("NOPQRSTUVWXYZ", 120), ("0123456789 €12.450 08:47", 96), ("Galatina  Nardò  Santa Maria di Leuca", 72),
             ("ÀÈÉÌÒÙ «Lu ddebitu te lu Ntoni» & (100%) !? + - /", 62), ("Missione compiuta!  126 km/h  Uccio’s  «Due scarpe sinistre»", 48), ("Porta i pasticciotti a Soleto · 1,2 km · 00:45", 32)]
    im = Image.new("RGB", (1500, 60 + sum(int(s * 1.25) for _, s in righe)), (58, 78, 92))
    d = ImageDraw.Draw(im)
    y = 24
    for t, s in righe:
        d.text((30, y), t, font=ImageFont.truetype(ttf, s), fill=(240, 200, 122), stroke_width=max(2, s // 16), stroke_fill=(12, 10, 8))
        y += int(s * 1.25)
    im.save(png)


if __name__ == "__main__":
    a = sys.argv[1:]
    foglio = None
    if "--prova" in a:
        i = a.index("--prova")
        foglio = a[i + 1]
        del a[i:i + 2]
    t = costruisci(a[0] if a else USCITA)
    if foglio: prova(t, foglio)
