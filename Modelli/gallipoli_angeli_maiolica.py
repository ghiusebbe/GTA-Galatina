"""
Il pannello di maioliche di Santa Maria degli Angeli a Gallipoli, ridipinto con forme disegnate qui (nessuna foto incollata): la Madonna sulla
nuvola con gli angioletti, l'isola di Sant'Andrea col faro, le barche, la scogliera, il bordo a girali d'oro. Le righe scritte in basso (nomi di
persone vere) sono solo trattini.
Unità del disegno: 100 = una piastrella; il pannello è 10 x 15 piastrelle, zero in alto a sinistra, y verso il basso.

    python3 Modelli/gallipoli_angeli_maiolica.py <uscita.png>        (solo per guardarlo: serve pillow)
"""
import math
import sys

import numpy as np

LARGO, ALTO = 1000, 1500
CIELO, BIANCO = (0.735, 0.815, 0.905), (0.905, 0.905, 0.89)
ORO, ORO2, BRUNO = (0.84, 0.635, 0.20), (0.935, 0.80, 0.42), (0.50, 0.325, 0.13)
PELLE, PELLE2 = (0.945, 0.795, 0.735), (0.77, 0.545, 0.485)
BLU, BLU2, BLU3 = (0.365, 0.505, 0.65), (0.215, 0.32, 0.445), (0.575, 0.70, 0.81)
ROSSO, ROSSO2, ROSSO3 = (0.645, 0.265, 0.33), (0.435, 0.145, 0.21), (0.78, 0.43, 0.47)
VELO, VELO2 = (0.93, 0.935, 0.96), (0.68, 0.72, 0.82)


def dolce(p, chiusa=True, n=6):
    """curva morbida che passa per i punti."""
    p = np.array(p, float)
    m = len(p)
    out = []
    for i in range(m if chiusa else m - 1):
        a, b, c, d = (p[(i + k) % m] for k in (-1, 0, 1, 2)) if chiusa else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if chiusa else out + [p[-1]])


class Tela:
    def __init__(self):
        self.t = np.ones((ALTO, LARGO, 3)) * np.array(CIELO)
        self.rng = np.random.default_rng(1663)

    # ---- attrezzi
    def _riquadro(self, p, bordo):
        x0, y0 = np.floor(np.min(p, 0) - bordo).astype(int)
        x1, y1 = np.ceil(np.max(p, 0) + bordo).astype(int)
        return max(x0, 0), max(y0, 0), min(x1, LARGO), min(y1, ALTO)

    def _maschera(self, p, bordo):
        x0, y0, x1, y1 = self._riquadro(p, bordo)
        if x1 <= x0 or y1 <= y0:
            return None, None
        y, x = np.mgrid[y0:y1, x0:x1] + 0.5
        m = np.zeros(x.shape, bool)
        for (xa, ya), (xb, yb) in zip(p, np.roll(p, -1, 0)):
            if ya != yb:
                m ^= ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / (yb - ya) + xa)
        return m.astype(float), (slice(y0, y1), slice(x0, x1))

    @staticmethod
    def _sfuma(m, r):
        r = int(r)
        for asse in (0, 1):
            for _ in range(2):
                q = np.cumsum(np.pad(m, [(r + 1, r) if a == asse else (0, 0) for a in (0, 1)], mode="edge"), axis=asse)
                m = (q.take(range(2 * r + 1, q.shape[asse]), asse) - q.take(range(0, q.shape[asse] - 2 * r - 1), asse)) / (2 * r + 1)
        return m

    def forma(self, p, col, scuro=None, gonfio=0, curva=True, alfa=1.0, sfuma=0, luce=(-0.5, -0.6)):
        """campitura; scuro e gonfio danno il chiaroscuro verso i bordi, dalla parte opposta alla luce."""
        p = dolce(p) if curva else np.array(p, float)
        m, dove = self._maschera(p, 3 * max(sfuma, 1) + 2)
        if m is None:
            return self
        c = np.ones(m.shape + (3,)) * np.array(col)
        if scuro is not None:
            g = self._sfuma(m, gonfio)
            dy, dx = np.gradient(g)
            o = np.clip((dx * luce[0] + dy * luce[1]) * -gonfio * 2.6 + (1 - g) * 0.55, 0, 1)[..., None]
            c = c * (1 - o) + np.array(scuro) * o
        a = (self._sfuma(m, sfuma) if sfuma else m)[..., None] * alfa
        self.t[dove] = self.t[dove] * (1 - a) + c * a
        return self

    def tratto(self, p, w, col, w1=None, alfa=1.0, curva=True):
        """pennellata: larga w all'inizio, w1 alla fine."""
        p = dolce(p, False) if curva and len(p) > 2 else np.array(p, float)
        w1 = w if w1 is None else w1
        x0, y0, x1, y1 = self._riquadro(p, max(w, w1))
        if x1 <= x0 or y1 <= y0:
            return self
        y, x = np.mgrid[y0:y1, x0:x1] + 0.5
        m = np.zeros(x.shape)
        n = len(p) - 1
        for i in range(n):
            a, b = p[i], p[i + 1]
            v = b - a
            t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(v @ v, 1e-9), 0, 1)
            r = (w + (w1 - w) * (i + t) / n) / 2
            m = np.maximum(m, np.clip(r + 0.5 - np.hypot(x - a[0] - v[0] * t, y - a[1] - v[1] * t), 0, 1))
        m = m[..., None] * alfa
        self.t[y0:y1, x0:x1] = self.t[y0:y1, x0:x1] * (1 - m) + np.array(col) * m
        return self

    def tratti(self, elenco, w, col, w1=None, alfa=1.0):
        for p in elenco:
            self.tratto(p, w, col, w1, alfa)
        return self

    def tondo(self, x, y, rx, ry, col, scuro=None, gonfio=0, **k):
        return self.forma([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.arange(12) * math.pi / 6], col, scuro, gonfio, **k)

    # ---- fondo
    def cielo(self):
        y, x = np.mgrid[0:ALTO, 0:LARGO] + 0.5
        r = self.rng
        for j in range(1, 10):
            for i in range(1, 9):                          # ogni piastrella ha preso il colore a modo suo
                v = r.uniform(-0.085, 0.035)
                self.t[j * 100:j * 100 + 100, i * 100:i * 100 + 100] += np.array((v * 1.25, v, v * 0.35))
        for _ in range(60):                                # nuvolaglia
            a, b, q = r.uniform(100, 900), r.uniform(100, 960), r.uniform(-0.05, 0.05)
            self.t += (q * np.exp(-((x - a) / r.uniform(50, 130)) ** 2 - ((y - b) / r.uniform(20, 60)) ** 2))[..., None] * np.array((1.0, 0.85, 0.5))
        g = np.exp(-(np.hypot((x - 535) / 1.0, (y - 270) / 1.15) / 150) ** 2)[..., None] * 0.95
        self.t = self.t * (1 - g) + np.array((0.985, 0.935, 0.66)) * g
        for k in range(34):                                # raggi
            a = 2 * math.pi * (k + r.uniform(-0.3, 0.3)) / 34
            q = r.uniform(170, 235)
            self.tratto([(535 + 90 * math.cos(a), 270 + 100 * math.sin(a)), (535 + q * math.cos(a), 270 + q * 1.05 * math.sin(a))], 5, (0.98, 0.93, 0.66), 1, 0.55, False)
        sera = np.clip((y - 985) / 200, 0, 1)[..., None] * (y > 985)[..., None]
        self.t = self.t * (1 - sera) + np.array((0.875, 0.815, 0.865)) * sera
        for y0, x0, x1, c in ((1015, 120, 890, (0.62, 0.70, 0.86)), (1045, 160, 560, (0.93, 0.80, 0.82)), (1060, 420, 880, (0.93, 0.83, 0.86)), (1035, 560, 890, (0.68, 0.72, 0.86)), (1090, 110, 500, (0.80, 0.78, 0.88))):
            self.forma([(x0, y0), ((x0 + x1) / 2, y0 - 22), (x1, y0 + 6), ((x0 + x1) / 2, y0 + 14)], c, alfa=0.75, sfuma=7)

    def nuvola(self):
        r = self.rng
        self.forma([(300, 870), (330, 825), (400, 812), (470, 830), (560, 815), (650, 800), (715, 822), (765, 870), (762, 930), (725, 985), (640, 1002), (540, 990), (450, 1000), (350, 985), (305, 930)], (0.885, 0.80, 0.87), alfa=0.95, sfuma=9)
        for _ in range(46):
            a, b = r.uniform(320, 740), r.uniform(835, 975)
            q = r.uniform(18, 42)
            c = [(0.95, 0.86, 0.89), (0.80, 0.74, 0.86), (0.945, 0.80, 0.83)][r.integers(3)]
            s = r.uniform(0, 6.28)
            self.tratto([(a + q * math.cos(s + t), b + 0.7 * q * math.sin(s + t)) for t in (0, 0.9, 1.8, 2.7)], 9, c, 3, 0.6)

    def mare(self):
        r = self.rng
        y, x = np.mgrid[1195:1400, 0:LARGO] + 0.5
        t = ((y - 1195) / 205)[..., None]
        self.t[1195:1400] = np.array((0.60, 0.735, 0.875)) * (1 - t) + np.array((0.275, 0.43, 0.63)) * t
        for _ in range(170):
            a, b, q = r.uniform(105, 895), 1200 + 195 * r.uniform() ** 0.8, r.uniform(14, 60)
            self.tratto([(a - q, b), (a, b + r.uniform(-2, 2)), (a + q, b)], 1 + (b - 1195) / 60, (0.80, 0.87, 0.95) if r.uniform() < 0.45 else (0.22, 0.36, 0.56), 1, 0.55)
        terra = [(130, 1200), (200, 1184), (290, 1172), (370, 1180), (470, 1168), (560, 1172), (640, 1186), (720, 1180), (800, 1188), (895, 1200)]
        self.forma(terra, (0.52, 0.47, 0.44), (0.30, 0.27, 0.30), 4)
        self.tratti([[(160, 1190), (260, 1177), (340, 1178)], [(460, 1172), (540, 1175), (590, 1182)], [(740, 1186), (820, 1191)]], 5, (0.44, 0.50, 0.36), 2)
        # faro di Sant'Andrea
        bi, om = (0.93, 0.925, 0.92), (0.66, 0.68, 0.75)
        for x0, x1, y0, y1 in ((370, 458, 1168, 1187), (386, 442, 1150, 1170), (402, 428, 1138, 1152)):
            self.forma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], bi, curva=False)
            self.forma([(x0 + 0.66 * (x1 - x0), y0), (x1, y0), (x1, y1), (x0 + 0.66 * (x1 - x0), y1)], om, curva=False)
            self.tratto([(x0 - 2, y0), (x1 + 2, y0)], 3, (0.42, 0.42, 0.48))
        for x0 in (380, 395, 412, 428, 444):
            self.tratto([(x0, 1174), (x0, 1182)], 4, (0.30, 0.32, 0.38))
        self.forma([(410, 1140), (413, 1088), (423, 1088), (426, 1140)], bi, curva=False).forma([(419, 1140), (419, 1088), (423, 1088), (426, 1140)], om, curva=False)
        self.forma([(411, 1090), (412, 1078), (418, 1070), (424, 1078), (425, 1090)], (0.32, 0.34, 0.40), curva=False)
        for x0, x1, y0 in ((597, 636, 1163), (722, 750, 1171)):
            self.forma([(x0, y0), (x1, y0), (x1, y0 + 30), (x0, y0 + 30)], bi, curva=False).forma([(x0 + 0.6 * (x1 - x0), y0), (x1, y0), (x1, y0 + 30), (x0 + 0.6 * (x1 - x0), y0 + 30)], om, curva=False)
        # vele
        for cx, y0, h, w, c in ((312, 1254, 48, 9, (0.93, 0.91, 0.91)), (537, 1270, 64, 30, (0.95, 0.945, 0.95)), (808, 1270, 62, 28, (0.95, 0.945, 0.95)), (682, 1218, 46, 20, (0.83, 0.62, 0.52))):
            self.tratto([(cx - w * 0.9, y0 + 9), (cx + w * 0.9, y0 + 9)], 5, (0.20, 0.27, 0.40), 1, 0.5)
            self.forma([(cx - w, y0 - 8), (cx + w * 1.1, y0 - 10), (cx + w * 0.8, y0 + 3), (cx - w * 0.75, y0 + 3)], (0.27, 0.20, 0.17), curva=False)
            self.forma([(cx - w * 0.1, y0 - h), (cx - w * 0.95, y0 - 12), (cx + w * 0.05, y0 - 12)], c, curva=False)
            self.forma([(cx + w * 0.08, y0 - h * 0.92), (cx + w * 0.16, y0 - 13), (cx + w * 0.85, y0 - 14)], tuple(v * 0.90 for v in c), curva=False)
        # scogli a sinistra e scogliera
        self.sassi([(100, 1236), (150, 1230), (190, 1250), (230, 1272), (225, 1283), (100, 1278)], 26)
        self.sassi([(310, 1296), (380, 1282), (430, 1276), (520, 1290), (640, 1288), (720, 1288), (800, 1298), (806, 1345), (868, 1358), (862, 1366), (780, 1364), (690, 1352), (600, 1340), (500, 1328), (400, 1318)], 62)
        self.forma([(596, 1310), (608, 1306), (614, 1330), (604, 1350)], BIANCO)
        self.forma([(798, 1308), (832, 1306), (834, 1350), (822, 1396), (806, 1396), (790, 1352)], (0.80, 0.76, 0.73))
        # la barca coi pescatori
        self.tratto([(170, 1332), (225, 1338)], 4, (0.35, 0.25, 0.20))
        self.forma([(207, 1334), (270, 1346), (342, 1338), (334, 1364), (225, 1362)], (0.88, 0.80, 0.78), (0.52, 0.44, 0.46), 6, curva=False)
        self.tratto([(210, 1348), (270, 1357), (338, 1350)], 5, (0.70, 0.30, 0.28))
        self.forma([(215, 1332), (250, 1328), (300, 1334), (320, 1338), (270, 1345)], (0.42, 0.30, 0.22))
        self.forma([(288, 1336), (290, 1314), (297, 1311), (303, 1336)], (0.36, 0.38, 0.45)).tondo(294, 1309, 5, 6, (0.62, 0.42, 0.34))
        for k in range(3):                                 # la firma della fabbrica: solo segni
            self.tratto([(672 + 14 * k, 1374 + 8 * k), (794, 1366 + 13 * k)], 4, (0.14, 0.19, 0.32), alfa=0.55)

    def sassi(self, p, n):
        r = self.rng
        self.forma(p, (0.40, 0.33, 0.31), (0.20, 0.17, 0.20), 6)
        q = dolce(p)
        x0, y0, x1, y1 = self._riquadro(q, 0)
        m, dove = self._maschera(q, 0)
        for _ in range(n * 3):
            a, b = r.uniform(x0, x1), r.uniform(y0, y1)
            if m[min(int(b - y0), m.shape[0] - 1), min(int(a - x0), m.shape[1] - 1)]:
                s = r.uniform(7, 15)
                self.forma([(a - s, b), (a - s * 0.3, b - s * 0.55), (a + s * 0.8, b - s * 0.35), (a + s, b + s * 0.35), (a - s * 0.4, b + s * 0.5)],
                           [(0.72, 0.61, 0.54), (0.60, 0.50, 0.45), (0.80, 0.70, 0.60)][r.integers(3)], (0.27, 0.22, 0.24), 4)

    # ---- figure
    def ala(self, radice, punte, w):
        for k, p in enumerate(punte):
            c = (0.86, 0.85, 0.88) if k % 2 else (0.66, 0.68, 0.77)
            self.tratto([radice, ((radice[0] + p[0]) / 2 + 2, (radice[1] + p[1]) / 2 - 4), p], w, c, w * 0.45)
            self.tratto([radice, p], 2, (0.40, 0.40, 0.50), 1, 0.7)

    def capo(self, x, y, r, s, capelli=(0.45, 0.31, 0.21)):
        """testa d'angioletto che guarda verso s."""
        self.tondo(x, y, r, r * 1.08, PELLE, PELLE2, 7)
        self.forma([(x - s * r * 0.35, y - r * 0.75), (x + s * r * 0.55, y - r * 0.95), (x + s * r * 0.3, y - r * 1.35), (x - s * r * 0.6, y - r * 1.25), (x - s * r * 1.2, y - r * 0.45), (x - s * r * 1.02, y + r * 0.45), (x - s * r * 0.62, y + r * 0.1)], capelli, (0.26, 0.17, 0.12), 5)
        for a, b in ((0.05, -0.05), (0.62, -0.05)):
            self.tondo(x + s * r * a, y + r * b, r * 0.13, r * 0.10, (0.24, 0.17, 0.17))
        self.tratto([(x + s * r * 0.22, y + r * 0.55), (x + s * r * 0.55, y + r * 0.53)], r * 0.13, (0.74, 0.36, 0.35))
        self.tondo(x + s * r * 0.05, y + r * 0.33, r * 0.24, r * 0.18, (0.94, 0.66, 0.62), alfa=0.6, sfuma=2)

    def angioletti(self):
        # quello che guarda in su, a sinistra
        self.ala((318, 690), [(258, 748), (264, 726), (253, 706), (256, 688), (272, 676)], 15)
        self.forma([(303, 690), (290, 750), (279, 788), (288, 797), (300, 780), (316, 730), (322, 700)], PELLE, PELLE2, 6)
        self.forma([(303, 672), (345, 650), (362, 668), (366, 720), (404, 762), (418, 812), (424, 862), (398, 882), (386, 862), (380, 808), (352, 780), (326, 740)], PELLE, PELLE2, 14)
        self.forma([(330, 762), (352, 782), (392, 770), (388, 726), (404, 742), (398, 784), (352, 800), (334, 798)], (0.80, 0.77, 0.44), (0.52, 0.50, 0.26), 6)
        self.capo(303, 646, 27, 1, (0.33, 0.28, 0.26))
        # quello dietro, con le ali scure
        self.ala((352, 600), [(274, 594), (284, 582), (296, 570), (314, 562), (334, 562)], 14)
        self.forma([(358, 602), (398, 598), (408, 650), (436, 712), (443, 762), (424, 750), (398, 712), (374, 696), (362, 650)], PELLE, PELLE2, 12)
        self.forma([(368, 690), (404, 676), (432, 646), (440, 690), (432, 706), (392, 722)], (0.42, 0.56, 0.40), (0.24, 0.35, 0.25), 7)
        self.forma([(330, 640), (352, 604), (366, 606), (350, 634), (336, 650)], PELLE, PELLE2, 5)
        self.capo(374, 575, 23, 1)
        # quello di destra
        self.ala((690, 625), [(722, 668), (712, 660), (702, 648), (724, 640)], 12)
        self.forma([(604, 552), (612, 548), (624, 588), (618, 610), (604, 604)], PELLE, PELLE2, 5)
        self.forma([(612, 606), (660, 600), (700, 606), (742, 590), (746, 600), (706, 624), (668, 630), (660, 700), (616, 704)], PELLE, PELLE2, 12)
        self.forma([(620, 712), (646, 716), (640, 752), (668, 764), (678, 786), (668, 796), (640, 774), (634, 804), (616, 812), (618, 760)], PELLE, PELLE2, 9)
        self.forma([(614, 704), (656, 700), (672, 726), (668, 752), (646, 744), (632, 722), (612, 724)], (0.70, 0.66, 0.84), (0.45, 0.41, 0.62), 7)
        self.forma([(668, 596), (690, 586), (698, 598), (682, 608)], (0.84, 0.77, 0.50))
        self.capo(657, 577, 25, -1)

    def madonna(self):
        # veste rossa con le pieghe
        self.forma([(436, 640), (490, 580), (600, 640), (612, 780), (626, 858), (604, 902), (566, 922), (520, 896), (470, 890), (420, 876), (452, 826), (440, 740)], ROSSO, ROSSO2, 16)
        self.tratti([[(470, 640), (466, 760), (440, 868)], [(494, 640), (492, 780), (478, 880)], [(516, 700), (530, 800), (522, 888)], [(536, 740), (566, 830), (572, 905)], [(570, 790), (600, 850), (602, 896)]], 11, ROSSO2, 6, 0.75)
        self.tratti([[(482, 640), (478, 770), (458, 872)], [(506, 700), (512, 800), (500, 884)], [(530, 760), (552, 840), (548, 902)], [(556, 790), (590, 862), (590, 900)]], 8, ROSSO3, 4, 0.8)
        for x in (492, 612):                               # i piedi coi sandali
            self.tondo(x, 888, 21, 17, PELLE, PELLE2, 6).tratto([(x - 18, 884), (x + 16, 878)], 4, (0.62, 0.42, 0.24)).tratto([(x - 14, 896), (x + 18, 890)], 3, PELLE2)
        # manto davanti, che scende a destra
        self.forma([(496, 500), (560, 520), (612, 500), (616, 640), (614, 800), (650, 826), (676, 850), (668, 866), (622, 838), (566, 784), (524, 706), (494, 640)], BLU, BLU2, 16)
        self.tratti([[(520, 530), (536, 660), (590, 790)], [(548, 540), (566, 670), (604, 800)], [(580, 545), (590, 680), (610, 790)]], 12, BLU2, 5, 0.65)
        self.tratti([[(534, 540), (552, 670), (598, 800)], [(566, 548), (580, 680), (608, 800)], [(600, 540), (606, 660)]], 8, BLU3, 4, 0.75)
        self.tratto([(498, 520), (506, 640), (532, 730), (590, 815), (664, 858)], 17, (0.70, 0.62, 0.38), 13)
        self.tratto([(498, 520), (506, 640), (532, 730), (590, 815), (664, 858)], 6, (0.36, 0.44, 0.48), 5, 0.6)
        # busto
        self.forma([(498, 380), (560, 396), (600, 392), (612, 480), (600, 518), (560, 520), (506, 468)], ROSSO3, ROSSO2, 14)
        self.tratti([[(520, 404), (516, 460)], [(540, 404), (540, 462)], [(566, 404), (558, 462)], [(586, 404), (574, 470)]], 7, ROSSO2, 4, 0.6)
        self.forma([(598, 404), (628, 418), (640, 456), (626, 494), (606, 490)], ROSSO3, ROSSO2, 8)
        self.tratto([(504, 462), (540, 462), (580, 466)], 9, (0.90, 0.89, 0.90)).tondo(528, 463, 9, 8, (0.90, 0.89, 0.90), VELO2, 3).tondo(552, 463, 9, 8, (0.90, 0.89, 0.90), VELO2, 3)
        self.tratti([[(536, 466), (532, 498)], [(546, 466), (556, 502)]], 5, (0.88, 0.87, 0.90), 3)
        # manto sulla spalla e sul braccio
        self.forma([(478, 318), (430, 338), (412, 372), (392, 420), (364, 486), (338, 548), (372, 542), (398, 552), (394, 640), (416, 660), (458, 628), (494, 578), (502, 500), (492, 420), (506, 372), (494, 330)], BLU, BLU2, 18)
        self.tratti([[(446, 340), (420, 440), (372, 528)], [(470, 420), (440, 510), (402, 640)], [(486, 430), (470, 530), (430, 640)], [(436, 470), (414, 540), (410, 600)]], 13, BLU2, 6, 0.65)
        self.tratti([[(460, 340), (432, 430), (392, 516)], [(478, 440), (456, 530), (418, 640)], [(428, 400), (396, 470), (358, 536)]], 9, BLU3, 4, 0.75)
        self.tratti([[(340, 546), (376, 528), (414, 530), (440, 540)], [(396, 622), (440, 604), (494, 572)], [(440, 330), (404, 400), (404, 500)], [(500, 500), (460, 520), (452, 560)]], 13, (0.71, 0.63, 0.39), 9, 0.95)
        self.forma([(438, 396), (470, 384), (490, 400), (476, 432), (446, 448)], ROSSO, ROSSO2, 7).forma([(456, 384), (488, 374), (500, 408), (476, 424)], (0.52, 0.58, 0.42), (0.32, 0.38, 0.27), 5)
        # drappo blu sulla cintura
        self.forma([(500, 486), (540, 512), (590, 518), (610, 540), (590, 568), (550, 556), (508, 528)], BLU, BLU2, 9).tratto([(504, 520), (550, 550), (606, 548)], 9, (0.71, 0.63, 0.39))
        # velo bianco
        self.forma([(488, 312), (520, 304), (560, 316), (608, 332), (640, 372), (652, 402), (600, 402), (556, 392), (500, 372)], VELO, VELO2, 11)
        self.tratti([[(500, 326), (560, 366), (640, 390)], [(520, 322), (580, 350), (632, 372)], [(566, 322), (600, 340)]], 5, VELO2, 3, 0.8)
        # mani
        self.forma([(622, 460), (646, 468), (676, 494), (654, 512), (628, 498)], (0.90, 0.90, 0.93), VELO2, 6)
        self.forma([(656, 508), (680, 500), (708, 508), (700, 518), (714, 546), (700, 550), (680, 540)], PELLE, PELLE2, 6)
        self.forma([(492, 372), (520, 364), (552, 368), (558, 380), (546, 394), (512, 398), (494, 392)], PELLE, PELLE2, 5).tratti([[(526, 374), (554, 376)], [(524, 384), (552, 386)]], 2, PELLE2)
        # testa
        self.forma([(494, 220), (540, 206), (574, 226), (572, 270), (560, 300), (540, 290), (500, 300), (490, 262)], (0.74, 0.55, 0.28), (0.45, 0.30, 0.14), 8)
        self.forma([(508, 280), (548, 280), (556, 326), (530, 346), (506, 326)], PELLE, PELLE2, 8)
        self.forma([(498, 224), (528, 212), (556, 226), (558, 264), (544, 292), (522, 300), (504, 284), (497, 254)], PELLE, PELLE2, 9)
        self.tratti([[(502, 238), (514, 235)], [(530, 234), (546, 236)]], 3, (0.50, 0.35, 0.22))
        self.tondo(509, 246, 5, 3.5, (0.22, 0.20, 0.24)).tondo(537, 245, 6, 3.5, (0.22, 0.20, 0.24))
        self.tratto([(519, 246), (516, 264), (522, 266)], 3, PELLE2).tratto([(513, 277), (528, 277)], 5, (0.73, 0.33, 0.34)).tondo(544, 266, 9, 8, (0.95, 0.68, 0.64), alfa=0.7, sfuma=3)
        # corona
        self.forma([(488, 196), (500, 178), (524, 176), (543, 166), (562, 176), (584, 182), (590, 200), (574, 228), (540, 214), (502, 222)], (0.60, 0.62, 0.60), (0.27, 0.30, 0.34), 7)
        for x, y in ((500, 186), (520, 180), (543, 174), (565, 182), (582, 192), (505, 210), (524, 205), (543, 204), (562, 209), (576, 216)):
            self.tondo(x, y, 5, 5, (0.86, 0.87, 0.85), (0.35, 0.38, 0.42), 2)
        self.tratto([(543, 170), (543, 150)], 5, (0.42, 0.45, 0.48)).tratto([(537, 156), (549, 156)], 4, (0.42, 0.45, 0.48))

    def testine(self):
        for x, y, r, s, al in ((646, 878, 19, -1, [(694, 910), (690, 918), (676, 920), (664, 914)]), (634, 936, 24, 1, [(582, 986), (598, 988), (614, 990), (634, 990), (652, 984)])):
            self.ala((x + (12 if s < 0 else 0), y + r), al, 13)
            self.capo(x, y, r, s, (0.56, 0.40, 0.26) if s < 0 else (0.40, 0.25, 0.17))

    # ---- bordo
    def oro(self, p, w, w1):
        self.tratto(p, w + 4, BRUNO, w1 + 3, 0.85)
        self.tratto(p, w, ORO, w1)
        self.tratto([(x - 0.10 * w, y - 0.12 * w) for x, y in p], w * 0.36, ORO2, w1 * 0.4, 0.75)

    def foglie(self, p, n, w):
        """fogliette sfrangiate ai due lati di uno stelo."""
        q = dolce(p, False)
        for k in range(n):
            i = int((k + 0.7) / (n + 0.4) * (len(q) - 1))
            v = q[min(i + 1, len(q) - 1)] - q[i - 1]
            v = v / max(math.hypot(*v), 1e-6)
            s = 1 if k % 2 else -1
            a = q[i]
            b = a + (v * 0.7 + np.array((-v[1], v[0])) * s) * w * self.rng.uniform(0.8, 1.25)
            self.oro([tuple(a), tuple((a + b) / 2 + v * 4), tuple(b)], 9, 3)

    def voluta(self, x, y, r, a0, s, giri=1.45, w=13):
        n = 14
        self.oro([(x + r * (1 - 0.80 * k / n) * math.cos(a0 + s * 2 * math.pi * giri * k / n), y + r * (1 - 0.80 * k / n) * math.sin(a0 + s * 2 * math.pi * giri * k / n)) for k in range(n + 1)], w, 6)

    def rosa(self, x, y, r):
        for k in range(8):
            a = math.pi * (k + 0.5) / 4
            for e in (-0.22, 0.22):
                self.oro([(x + 0.4 * r * math.cos(a), y + 0.4 * r * math.sin(a)), (x + 0.93 * r * math.cos(a + e), y + 0.93 * r * math.sin(a + e))], 8, 4)
            self.oro([(x + 0.3 * r * math.cos(a), y + 0.3 * r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], 15, 9)
        self.tondo(x, y, 0.32 * r, 0.32 * r, ORO, BRUNO, 4)

    def ciuffo(self, x, y, h, giu=1):
        """la foglia d'acanto a tulipano."""
        self.foglie([(x - 4, y), (x - 26, y + giu * h * 0.5), (x - 24, y + giu * h * 0.95)], 5, 14)
        self.foglie([(x + 4, y), (x + 26, y + giu * h * 0.5), (x + 24, y + giu * h * 0.95)], 5, 14)
        for dx, dy, c in ((-34, 0.15, -14), (34, 0.15, 14), (-22, 0.62, -20), (22, 0.62, 20), (0, 1.0, 5)):
            self.oro([(x, y + giu * h * 0.0), (x + c, y + giu * h * dy * 0.55), (x + dx, y + giu * h * dy)], 15, 6)

    def fascia(self, lato):
        """un lato del bordo, disegnato in verticale e poi messo al suo posto."""
        q = Tela.__new__(Tela)
        q.t, q.rng = np.ones((ALTO, LARGO, 3)) * np.array(BIANCO), self.rng
        n = 1300 if lato in "sd" else 800
        k = 0
        for y0 in range(0, n, 650):                        # prima il fogliame, poi i girali sopra
            for p, m in (([(76, y0 + 8), (84, y0 + 50), (56, y0 + 84)], 5), ([(20, y0 + 300), (50, y0 + 322), (82, y0 + 340), (78, y0 + 372)], 7), ([(22, y0 + 372), (26, y0 + 410), (48, y0 + 444)], 6), ([(80, y0 + 436), (84, y0 + 480), (60, y0 + 514)], 6),
                         ([(20, y0 + 505), (22, y0 + 470)], 3), ([(60, y0 + 528), (84, y0 + 575), (70, y0 + 630)], 8), ([(14, y0 + 580), (30, y0 + 584), (52, y0 + 580)], 4), ([(24, y0 + 640), (50, y0 + 646)], 3)):
                q.foglie(p, m, 15)
            for f in ((lambda y: q.voluta(50, y + 42, 32, 2.2, 1)), (lambda y: q.ciuffo(48, y + 196, 118, -1)), (lambda y: q.rosa(48, y + 252, 40)), (lambda y: (q.voluta(36, y + 345, 28, 0.6, -1), q.voluta(66, y + 410, 25, 3.6, 1))),
                      (lambda y: (q.voluta(40, y + 478, 27, 0.4, -1), q.oro([(78, y + 440), (84, y + 480), (62, y + 512)], 10, 5))), (lambda y: (q.oro([(30, y + 520), (74, y + 535), (86, y + 580), (70, y + 625), (34, y + 640)], 17, 8), q.voluta(34, y + 552, 24, 5.2, -1), q.voluta(42, y + 606, 20, 1.0, 1)))):
                f(y0)
                k += 1
        t = q.t[:n, 0:100]
        if lato == "s":
            self.t[100:1400, 0:100] = t
        elif lato == "d":
            self.t[100:1400, 900:1000] = t[:, ::-1]
        else:                                              # in alto e in basso: metà e metà, specchiate
            m = np.concatenate([t[200:600], t[200:600][::-1]], 0).transpose(1, 0, 2)
            self.t[(slice(0, 100) if lato == "a" else slice(1400, 1500)), 100:900] = m

    def bordo(self):
        for l in "sdab":
            self.fascia(l)
        for x, y in ((0, 0), (900, 0), (0, 1400), (900, 1400)):
            self.forma([(x, y), (x + 100, y), (x + 100, y + 100), (x, y + 100)], BIANCO, curva=False)
            for k in range(8):
                for a, b in ((14 + 10 * k, 12), (14 + 10 * k, 88), (12, 14 + 10 * k), (88, 14 + 10 * k)):
                    self.tondo(x + a, y + b, 6, 6, ORO, BRUNO, 3)
            self.ciuffo(x + 50, y + 72, 46, -1)
        self.forma([(404, 1404), (596, 1404), (596, 1498), (404, 1498)], BIANCO, curva=False)
        for k in range(4):                                 # le righe scritte: solo trattini
            for a, b in ((438, 474), (482, 530), (538, 566)) if k % 2 else ((428, 468), (478, 508), (516, 572)):
                self.tratto([(a, 1426 + 18 * k), (b, 1426 + 18 * k)], 6, (0.30, 0.33, 0.45) if not k else (0.60, 0.62, 0.68), alfa=0.75)
        for s in (-1, 1):
            self.oro([(500 + s * 66, 1410), (500 + s * 92, 1420), (500 + s * 84, 1450), (500 + s * 94, 1480), (500 + s * 70, 1492)], 6, 4)

    def fughe(self):
        for i in range(1, 10):
            self.t[:, i * 100 - 1:i * 100 + 2] = self.t[:, i * 100 - 1:i * 100 + 2] * 0.45 + np.array((0.77, 0.75, 0.72)) * 0.55
        for j in range(1, 15):
            self.t[j * 100 - 1:j * 100 + 2] = self.t[j * 100 - 1:j * 100 + 2] * 0.45 + np.array((0.77, 0.75, 0.72)) * 0.55
        for j in range(1, 14):                             # smalto saltato lungo le fughe
            for _ in range(5):
                x = self.rng.uniform(100, 900)
                self.tondo(x, j * 100, self.rng.uniform(4, 14), self.rng.uniform(3, 6), (0.86, 0.80, 0.73))


def pannello():
    """il disegno finito: ALTO x LARGO x 3, valori fra 0 e 1."""
    t = Tela()
    t.cielo()
    t.nuvola()
    t.mare()
    t.madonna()
    t.angioletti()
    t.testine()
    t.bordo()
    t.fughe()
    return np.clip(t.t, 0, 1)


if __name__ == "__main__":
    from PIL import Image
    p = (pannello() * 255).astype(np.uint8)
    Image.fromarray(p).save(sys.argv[1])
