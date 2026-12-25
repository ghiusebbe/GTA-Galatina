"""
Il pannello di maioliche dell'oratorio del Crocifisso a Gallipoli, ridipinto con forme disegnate qui (nessuna foto incollata): il quadro della Madonna
col Bambino portato dalle nuvole fra due angioletti, sotto una suora in ginocchio e tre frati col cappello, attorno due giri di piastrelle a fiori.
Unità del disegno: 100 = una piastrella (20 cm); il pannello è 10 x 12 piastrelle, zero in alto a sinistra, y verso il basso.

    python3 Modelli/gallipoli_crocifisso_maiolica.py <uscita.png>        (solo per guardarlo: serve pillow)
"""
import math
import sys

import numpy as np

import gallipoli_angeli_maiolica as base

LARGO, ALTO = 1000, 1200
AVORIO, ROSA, ROSA2, GIALLO, VERDE, VERDE2 = (0.93, 0.875, 0.81), (0.80, 0.47, 0.49), (0.60, 0.27, 0.33), (0.87, 0.71, 0.29), (0.30, 0.40, 0.33), (0.155, 0.20, 0.215)
ARANCIO, CREMA, CELESTE, SABBIA, BRUNO, BRUNO2 = (0.945, 0.70, 0.30), (0.955, 0.90, 0.72), (0.685, 0.775, 0.845), (0.92, 0.795, 0.46), (0.255, 0.165, 0.135), (0.125, 0.085, 0.08)
PELLE, PELLE2, BLU, BLU2, NUBE = (0.945, 0.835, 0.755), (0.735, 0.545, 0.455), (0.44, 0.60, 0.755), (0.245, 0.40, 0.575), (0.885, 0.92, 0.94)


class Tela(base.Tela):
    def __init__(self):
        self.t = np.ones((ALTO, LARGO, 3)) * np.array(AVORIO)
        self.rng = np.random.default_rng(1714)

    def _riquadro(self, p, bordo):
        x0, y0 = np.floor(np.min(p, 0) - bordo).astype(int)
        x1, y1 = np.ceil(np.max(p, 0) + bordo).astype(int)
        return max(x0, 0), max(y0, 0), min(x1, LARGO), min(y1, ALTO)

    def fiore(self, x, y, r, col, scuro):
        self.tondo(x, y, r, r, col, scuro, max(2, r * 0.4))
        for k in range(3):
            a = 2.1 * k + 0.4
            self.tratto([(x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a)), (x + r * 0.2 * math.cos(a + 0.8), y + r * 0.2 * math.sin(a + 0.8))], r * 0.16, scuro, 1, 0.7)
        return self

    def piastrella(self, i, j):
        """quadrato di foglie scure con l'orlo mosso, il mazzetto di rose in mezzo, gli angoli rosati."""
        r, x, y = self.rng, i * 100 + 50, j * 100 + 50
        self.t[j * 100:j * 100 + 100, i * 100:i * 100 + 100] *= 1 + r.uniform(-0.035, 0.03)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            self.tratto([(x + a * 50, y + b * 28), (x + a * 40, y + b * 40), (x + a * 28, y + b * 50)], 7, ROSA, 7, 0.55)
        p = []
        for k in range(16):                                # orlo a punte
            a = 2 * math.pi * k / 16
            q = (49 if k % 4 == 2 else 39 if k % 2 == 0 else 34) * (1 + r.uniform(-0.05, 0.05))
            p.append((x + q * math.cos(a), y + q * math.sin(a)))
        self.forma(p, VERDE2, (0.10, 0.13, 0.16), 6, curva=False)
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            self.tratto([(x + 14 * math.cos(a), y + 14 * math.sin(a)), (x + 36 * math.cos(a), y + 36 * math.sin(a))], 8, (0.42, 0.52, 0.42), 2, 0.75)
        for k in range(5):
            a = 2 * math.pi * k / 5 + r.uniform(0, 1.2)
            self.fiore(x + 18 * math.cos(a), y + 18 * math.sin(a), 11.5, GIALLO if k == 1 else ROSA, (0.60, 0.42, 0.14) if k == 1 else ROSA2)
        self.fiore(x, y, 9, (0.86, 0.60, 0.58), ROSA2)

    def festoncino(self, x0, y0, x1, y1):
        """il secondo giro: fascia stretta verde scuro con fiorellini gialli e rosa."""
        self.forma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (0.36, 0.42, 0.36), curva=False)
        verticale = y1 - y0 > x1 - x0
        n = int((y1 - y0 if verticale else x1 - x0) / 27)
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ((x0 + x1) / 2 + 5 * (-1) ** k, y0 + (y1 - y0) * t) if verticale else (x0 + (x1 - x0) * t, (y0 + y1) / 2 + 5 * (-1) ** k)
            self.fiore(x, y, 11, (GIALLO, ROSA, (0.84, 0.55, 0.54))[k % 3], ((0.58, 0.40, 0.14), ROSA2, ROSA2)[k % 3])
        for q in ([(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], [(x0, y0), (x0, y1)], [(x1, y0), (x1, y1)]):
            self.tratto(q, 3, (0.50, 0.40, 0.30), alfa=0.8)

    def fondo(self):
        """cielo crema con l'alone arancio in alto, cielo celeste a pennellate, terra gialla."""
        r = self.rng
        x0, x1, y0, y1 = 124, 865, 148, 1082
        y, x = np.mgrid[y0:y1, x0:x1] + 0.5
        t = np.ones(x.shape + (3,)) * np.array(CREMA)
        v = 1 - np.clip(np.minimum(np.minimum(x - x0, x1 - x) / 62, (y - y0) / 58), 0, 1)
        t = t * (1 - v[..., None] ** 0.8) + np.array(ARANCIO) * v[..., None] ** 0.8
        giu = np.clip((y - 700) / 60, 0, 1)[..., None]
        righe = np.repeat(np.repeat(r.uniform(-0.06, 0.06, ((y1 - y0) // 5 + 1, 8)), 5, 0)[: y1 - y0], x.shape[1] // 8 + 1, 1)[:, : x.shape[1]]
        chiaro = np.clip((y - 820) / 170, 0, 1)
        cielo = np.array(CELESTE) * (1 + righe[..., None]) + (chiaro * 0.10)[..., None]
        t = t * (1 - giu) + cielo * giu
        terra = (y > 1003 + 5 * np.sin(x / 40))[..., None]
        righe = np.repeat(r.uniform(-0.10, 0.06, ((y1 - y0) // 4 + 1, 1)), 4, 0)[: y1 - y0]
        t = np.where(terra, np.array(SABBIA) * (1 + righe[..., None]), t)
        self.t[y0:y1, x0:x1] = t
        for _ in range(26):
            a, b = r.uniform(130, 800), r.uniform(1012, 1072)
            self.tratto([(a, b), (a + r.uniform(30, 90), b + r.uniform(-4, 4))], 4, (0.72, 0.52, 0.22), 1, 0.6)
        for a, b in ((140, 1062), (175, 1070), (800, 1058), (850, 1050), (380, 1072)):
            self.tondo(a, b, 26, 12, (0.36, 0.33, 0.20), BRUNO2, 5, alfa=0.85)

    def nuvole(self):
        r = self.rng
        for x, y, q in ((170, 640, 62), (215, 700, 66), (150, 720, 50), (290, 742, 62), (380, 752, 66), (470, 768, 62), (560, 772, 64), (650, 762, 66), (735, 748, 62), (805, 712, 60), (838, 650, 48), (780, 660, 56)):
            self.tondo(x, y, q, q * 0.72, BLU, BLU2, 26)
        for x, y, q in ((160, 610, 50), (240, 640, 54), (205, 672, 44), (320, 700, 58), (420, 706, 60), (520, 716, 62), (620, 708, 60), (715, 698, 58), (790, 648, 50), (838, 612, 40), (370, 736, 44), (480, 752, 40), (590, 748, 42), (690, 736, 42)):
            self.tondo(x, y, q, q * 0.66, NUBE, BLU, 20)
            for k in range(3):
                a = -2.6 + 0.8 * k + r.uniform(-0.2, 0.2)
                self.tondo(x + q * 0.42 * math.cos(a), y + q * 0.30 * math.sin(a), q * 0.42, q * 0.30, (0.95, 0.965, 0.97), (0.72, 0.82, 0.89), 9)

    def quadro(self):
        """la tavola: cornice d'oro a treccia, fondo di legno, la Madonna col manto damascato e il Bambino."""
        x0, x1, y0, y1 = 290, 700, 208, 655
        self.forma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (0.80, 0.68, 0.46), curva=False)
        for (a, b), (c, d) in (((x0 + 11, y0 + 11), (x1 - 11, y0 + 11)), ((x0 + 11, y1 - 11), (x1 - 11, y1 - 11)), ((x0 + 11, y0 + 11), (x0 + 11, y1 - 11)), ((x1 - 11, y0 + 11), (x1 - 11, y1 - 11))):
            n = int(math.dist((a, b), (c, d)) / 14)
            for k in range(n):
                t = (k + 0.5) / n
                x, y = a + (c - a) * t, b + (d - b) * t
                self.tratto([(x - 5, y - 6), (x + 5, y + 6)], 5, (0.48, 0.34, 0.20), 3, 0.75)
        x0, x1, y0, y1 = x0 + 23, x1 - 23, y0 + 23, y1 - 23
        self.forma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (0.46, 0.315, 0.205), curva=False)
        for k in range(16):
            y = y0 + 6 + (y1 - y0 - 12) * k / 15
            self.tratto([(x0 + 2, y), ((x0 + x1) / 2, y + self.rng.uniform(-3, 3)), (x1 - 2, y)], 5, (0.36, 0.235, 0.15), alfa=0.5)
        # aureola
        self.tondo(530, 335, 104, 104, (0.86, 0.80, 0.68), (0.62, 0.55, 0.42), 14)
        for k in range(26):
            a = 2 * math.pi * k / 26
            self.tratto([(530 + 62 * math.cos(a), 335 + 62 * math.sin(a)), (530 + 97 * math.cos(a + 0.05), 335 + 97 * math.sin(a + 0.05))], 6, (0.58, 0.51, 0.45), 2, 0.55)
        # manto
        self.forma([(330, 632), (332, 520), (372, 432), (440, 405), (520, 392), (600, 405), (640, 440), (662, 520), (664, 632)], (0.265, 0.295, 0.25), (0.13, 0.15, 0.15), 14)
        r = self.rng
        for _ in range(85):
            a, b = r.uniform(335, 655), r.uniform(425, 628)
            if 425 < a < 612 and not (a < 452 and b > 560):
                continue
            c = r.uniform(0, 6.3)
            self.tratto([(a, b), (a + 9 * math.cos(c), b + 9 * math.sin(c)), (a + 12 * math.cos(c + 1.1), b + 12 * math.sin(c + 1.1))], 5, (0.83, 0.77, 0.58), 2, 0.9)
        # veste e i due ovali chiari
        self.forma([(432, 632), (430, 500), (462, 430), (560, 420), (606, 470), (604, 632)], (0.70, 0.30, 0.36), (0.45, 0.15, 0.22), 10)
        self.tratti([[(440 + 17 * k, 570 + 4 * (k % 3)), (438 + 17.5 * k, 632)] for k in range(10)], 7, (0.50, 0.18, 0.25), 6, 0.8)
        self.tratti([[(448 + 17 * k, 574), (446 + 17.5 * k, 632)] for k in range(9)], 4, (0.84, 0.50, 0.53), 3, 0.8)
        # scialle crema con l'orlo d'oro che scende di traverso, e un cuore piccolo coi raggi
        self.forma([(430, 470), (462, 428), (530, 418), (560, 440), (552, 500), (524, 556), (470, 572), (432, 556)], (0.94, 0.885, 0.775), (0.78, 0.64, 0.42), 12)
        self.tratti([[(470, 436), (456, 500), (462, 560)], [(500, 430), (492, 500), (498, 560)], [(530, 428), (526, 490), (520, 548)]], 6, (0.82, 0.72, 0.55), 3, 0.7)
        self.tratto([(430, 562), (470, 578), (524, 562), (556, 508), (566, 440)], 12, (0.89, 0.72, 0.36), 9)
        for k in range(10):
            a = 2 * math.pi * k / 10
            self.tratto([(476 + 10 * math.cos(a), 500 + 10 * math.sin(a)), (476 + 20 * math.cos(a), 500 + 20 * math.sin(a))], 3, (0.85, 0.62, 0.28), 1)
        self.forma([(476, 512), (466, 500), (468, 491), (476, 495), (484, 491), (486, 500)], (0.68, 0.24, 0.28), (0.42, 0.12, 0.18), 3)
        # il Bambino in braccio: tunica chiara, gambe che scendono, mano della Madonna che lo regge
        self.forma([(552, 420), (580, 408), (614, 422), (626, 470), (620, 540), (594, 566), (560, 556), (546, 490)], (0.93, 0.89, 0.86), (0.66, 0.58, 0.60), 10)
        self.tratti([[(572, 430), (566, 490), (572, 552)], [(596, 430), (598, 500), (590, 556)]], 5, (0.72, 0.64, 0.66), 3, 0.7)
        self.tratto([(546, 520), (584, 530), (622, 516)], 9, (0.86, 0.68, 0.34), 7)
        self.tratto([(572, 556), (566, 590)], 15, PELLE, 10).tratto([(600, 556), (606, 586)], 15, PELLE, 10)
        self.forma([(500, 566), (540, 552), (580, 548), (596, 558), (570, 572), (520, 586)], PELLE, PELLE2, 6).tratti([[(560, 556), (592, 560)], [(556, 563), (586, 567)]], 3, PELLE2, 2)
        # teste accostate
        self.forma([(468, 330), (482, 288), (530, 270), (578, 288), (590, 330), (570, 350), (560, 310), (510, 308), (490, 352), (494, 392), (474, 384)], (0.40, 0.42, 0.37), (0.22, 0.24, 0.24), 7)
        self.forma([(497, 322), (530, 306), (562, 322), (566, 352), (548, 384), (522, 396), (502, 372)], PELLE, PELLE2, 9)
        self.forma([(486, 392), (520, 388), (548, 384), (546, 412), (490, 420)], PELLE, PELLE2, 6)
        self.tratti([[(510, 338), (526, 336)], [(540, 338), (554, 340)]], 4, BRUNO2, 2).tratti([[(508, 330), (528, 327)], [(538, 328), (556, 332)]], 3, (0.35, 0.22, 0.16), 2)
        self.tratto([(534, 340), (538, 358), (532, 361)], 3, PELLE2, 2).tratto([(522, 372), (540, 373)], 4, (0.70, 0.32, 0.30), 3)
        self.tondo(586, 380, 30, 32, (0.36, 0.25, 0.18), BRUNO2, 6).forma([(562, 376), (584, 362), (604, 376), (602, 398), (584, 412), (566, 402)], PELLE, PELLE2, 6)
        self.tratti([[(572, 382), (580, 381)], [(590, 382), (598, 383)]], 3.5, BRUNO2, 2).tratto([(578, 400), (590, 400)], 3.5, (0.70, 0.32, 0.30), 2)
        self.tratto([(604, 430), (580, 426), (552, 408), (540, 398)], 13, PELLE, 9)

    def angelo(self, x, y, s):
        """angioletto in piedi sulla nuvola, le ali scure dietro; s = da che parte guarda."""
        P = lambda *p: [(x + s * a, y + b) for a, b in p]
        for q in (P((-10, 6), (-52, -30), (-70, -10), (-72, 60), (-60, 108), (-30, 70), (-14, 50)), P((14, 8), (44, -26), (66, -6), (70, 70), (54, 112), (30, 76), (12, 50))):
            self.forma(q, (0.47, 0.33, 0.235), (0.25, 0.165, 0.13), 10)
            self.tratti([[q[1], q[4]], [q[2], q[3]]], 5, (0.72, 0.60, 0.45), 3, 0.6)
        self.forma(P((-22, 4), (20, 4), (30, 40), (30, 92), (12, 112), (-22, 110), (-32, 76), (-30, 34)), PELLE, PELLE2, 11)
        for q in (P((-20, 96), (-34, 140), (-30, 186), (-24, 214)), P((14, 100), (28, 140), (44, 176), (54, 196))):
            self.tratto(q, 34, PELLE, 17).tratto([(a + 9, b) for a, b in q], 6, PELLE2, 3, 0.7)
        for q in (P((-24, 16), (-52, 26), (-70, 0)), P((22, 16), (50, 14), (62, -12))):
            self.tratto(q, 20, PELLE, 12).tratto([(a, b + 7) for a, b in q], 4, PELLE2, 2, 0.7)
        self.tratto(P((-34, 66), (0, 84), (36, 58)), 17, (0.93, 0.90, 0.86), 12).tratto(P((-34, 74), (0, 92), (36, 66)), 4, (0.62, 0.50, 0.42), 3, 0.8)
        self.tondo(x, y - 22, 25, 27, (0.37, 0.25, 0.18), BRUNO2, 6).tondo(x + s * 4, y - 16, 19, 21, PELLE, PELLE2, 6)
        self.tratti([P((-4, -18), (2, -18)), P((9, -18), (15, -17))], 3.5, BRUNO2, 2).tratto(P((3, -5), (10, -5)), 3, (0.70, 0.35, 0.32), 2)

    def suora(self):
        self.forma([(208, 1046), (228, 1028), (248, 990), (240, 930), (236, 900), (248, 876), (264, 884), (276, 930), (300, 950), (302, 1046), (250, 1052)], BRUNO, BRUNO2, 10)
        self.tratti([[(262, 960), (240, 1040)], [(280, 964), (276, 1046)]], 5, (0.42, 0.31, 0.27), 3, 0.7)
        self.forma([(236, 920), (238, 892), (254, 876), (270, 884), (268, 906), (276, 944), (252, 946)], (0.93, 0.91, 0.90), (0.62, 0.58, 0.58), 6).tondo(262, 894, 11, 14, PELLE, PELLE2, 4)
        self.tratto([(242, 926), (238, 890), (254, 872), (270, 880)], 8, BRUNO, 5).tratto([(262, 946), (286, 950), (282, 936)], 11, BRUNO, 8).tondo(284, 930, 7, 9, PELLE)

    def frate(self, x, y, s, braccio):
        """frate col saio scuro, la mantellina e il cappello largo; braccio = dove arriva la mano."""
        P = lambda *p: [(x + s * a, y + b) for a, b in p]
        self.forma(P((-24, -18), (20, -18), (32, 40), (30, 110), (36, 200), (-34, 200), (-28, 110), (-30, 40)), BRUNO, BRUNO2, 11)
        self.tratti([P((-10, 60), (-14, 192)), P((6, 60), (8, 194)), P((20, 60), (24, 190))], 5, (0.42, 0.31, 0.27), 3, 0.7)
        self.forma(P((-26, -14), (0, -24), (26, -14), (36, 34), (0, 46), (-34, 34)), (0.29, 0.195, 0.165), BRUNO2, 8)
        q = [(x - s * 18, y + 8), ((x - s * 18 + braccio[0]) / 2, (y + 8 + braccio[1]) / 2 + 12), braccio]
        self.tratto(q, 21, BRUNO, 14).tondo(*braccio, 8, 7, PELLE)
        self.tondo(x, y - 38, 14, 18, PELLE, PELLE2, 5).tratto(P((-10, -26), (0, -18), (10, -26)), 9, (0.40, 0.27, 0.20), 7)
        self.tondo(x, y - 52, 31, 8, BRUNO2).tondo(x, y - 61, 15, 12, BRUNO, BRUNO2, 4)
        self.tratto([(x - 8, y + 200), (x + 18, y + 200)], 9, BRUNO2)

    def scena(self):
        self.suora()
        self.frate(565, 868, 1, (478, 846))
        self.frate(672, 866, 1, (640, 890))
        self.frate(742, 872, -1, (716, 902))
        self.tratto([(628, 826), (630, 1050)], 4, (0.42, 0.30, 0.20))
        self.tondo(684, 872, 8, 8, (0.90, 0.87, 0.82), (0.6, 0.55, 0.5), 3).tondo(700, 942, 11, 13, PELLE, PELLE2, 4)
        for x in (545, 600, 670, 740):
            self.tratto([(x - 30, 1072), (x + 34, 1070)], 6, (0.55, 0.42, 0.22), 3, 0.6)

    def fughe(self):
        y, x = np.mgrid[0:ALTO, 0:LARGO]
        r = self.rng
        for j in range(12):                                # ogni piastrella ha preso il colore a modo suo
            for i in range(10):
                self.t[j * 100:j * 100 + 100, i * 100:i * 100 + 100] *= 1 + r.uniform(-0.03, 0.025)
        m = np.minimum(np.minimum(x % 100, 99 - x % 100), np.minimum(y % 100, 99 - y % 100))
        a = np.where(m < 2, 0.55, 0.0)[..., None]
        self.t = self.t * (1 - a) + np.array((0.80, 0.755, 0.695)) * a


def pannello():
    t = Tela()
    t.fondo()
    t.nuvole()
    t.angelo(200, 480, 1)
    t.angelo(775, 480, -1)
    t.quadro()
    t.scena()
    for a in ((86, 110, 902, 148), (86, 1082, 902, 1120), (86, 148, 124, 1082), (864, 148, 902, 1082)):
        t.festoncino(*a)
    for i in range(10):
        for j in range(12):
            if i in (0, 9) or j in (0, 11):
                t.piastrella(i, j)
    t.fughe()
    return np.clip(t.t, 0, 1)


if __name__ == "__main__":
    from PIL import Image
    Image.fromarray((pannello() * 255).astype("uint8")).save(sys.argv[1])
