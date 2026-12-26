"""
Torre Sant'Emiliano (Otranto): la torre tonda in rovina sulla rupe fra Punta Palascia e Porto Badisco. Il lato che guarda chi arriva ha una breccia in
alto, da cui si vede il cielo, e una grande cavità in basso; il parapetto è caduto e in cima resta il nucleo di pietre con l'erba secca.

    blender -b Modelli/torresantemiliano_torre.blend --python Modelli/torresantemiliano_torre.py [-- bozza]
    blender -b Modelli/torresantemiliano_torre.blend --python Tools/blender_landmark.py -- esporta

Misure, rotture, pietre scoperte, intonaco e piante sono letti sui quattro prospetti in scala 1:100 della tesi di Loris Palese (Politecnico di
Torino, 2020), srotolati in giro e quota. Fonti e stime: Tools/sorgenti/torresantemiliano_torre/LEGGIMI.md.
Coordinate della ricetta: giro in gradi (0 = la breccia, 90 = alla destra di chi la guarda), raggio dal centro, z da terra. In Blender y = -d.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import pietrame as pt  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from roccia import distanza, firma, liscio  # noqa: E402

ID = "torresantemiliano_torre"
p_ = "emiliano_"
TF, TR = TELE = tuple(p_ + s for s in ("muro_breccia", "muro_mare"))
CI, NU, MR, CV, CF, BU, TE = (p_ + s for s in ("cima", "nucleo", "dentro", "cavita", "cavita_fondo", "buio", "calcinacci"))
S1, S2, S3, S4 = (p_ + s for s in ("sasso_chiaro", "sasso", "sasso_grigio", "sasso_rosso"))
ER, EV, PA, RO, R2 = (p_ + s for s in ("erba", "erba_verde", "terra", "scoglio", "scoglio_scuro"))
VI, VF, VO, SE, SM, GI, LE, CR = (p_ + s for s in ("foglie_scure", "foglie", "foglie_vive", "secco", "secco_rosso", "fiori_gialli", "legno", "cartello"))
kit.COLORS.update({TF: (0.8, 0.8, 0.8), TR: (0.8, 0.8, 0.8), CI: (0.70, 0.645, 0.545), NU: (0.665, 0.59, 0.48), MR: (0.575, 0.445, 0.33), CV: (0.60, 0.495, 0.365), CF: (0.345, 0.265, 0.185), BU: (0.225, 0.18, 0.14), TE: (0.63, 0.545, 0.395),
                   S1: (0.795, 0.75, 0.665), S2: (0.72, 0.655, 0.55), S3: (0.60, 0.565, 0.505), S4: (0.685, 0.555, 0.425),
                   ER: (0.60, 0.52, 0.315), EV: (0.515, 0.49, 0.275), PA: (0.69, 0.575, 0.445), RO: (0.745, 0.71, 0.645), R2: (0.645, 0.61, 0.545),
                   VI: (0.17, 0.215, 0.105), VF: (0.30, 0.37, 0.16), VO: (0.42, 0.47, 0.19), SE: (0.70, 0.585, 0.335), SM: (0.40, 0.325, 0.185), GI: (0.80, 0.68, 0.14), LE: (0.36, 0.28, 0.20), CR: (0.78, 0.76, 0.69)})
kit.TILE.update({TF: 1.0, TR: 1.0, CI: 2.4, NU: 2.4, MR: 1.7, CV: 1.7, CF: 1.55, BU: 1.7, TE: 3.0, S1: 1.5, S2: 1.5, S3: 1.5, S4: 1.5, ER: 4.0, EV: 4.0, PA: 4.0, RO: 3.0, R2: 3.0, VI: 1.0, VF: 1.0, VO: 1.0, SE: 1.0, SM: 1.0, GI: 1.0, LE: 1.0, CR: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + TELE + (CI, NU, MR, CV, CF, BU, TE, ER, EV, PA, RO, R2)
SASSI = (S1, S1, S2, S2, S2, S3, S4)

SOTTO, ALTO = -0.6, 10.5
Z0, Z1 = -0.45, 10.35                                       # le due tele srotolate: quota sotto e sopra
LATI = {TF: (-93, 93), TR: (87, 273)}                       # e da che giro a che giro (tre gradi in più per parte)
RAGGI = [(SOTTO, 3.83), (0.0, 3.76), (7.30, 2.93), (7.50, 2.96), (10.3, 2.72)]
interp = lambda x, tab: np.interp(x, [a for a, _ in tab], [b for _, b in tab])
N1, N2, N3 = roccia.Rumore(181), roccia.Rumore(182), roccia.Rumore(183)
ter = tc.terreno(ID)

# dove finisce la faccia esterna del muro (giro, quota): più su c'è il nucleo che sale verso il centro
ORLO = [(-180, 7.85), (-171, 8.0), (-161, 8.45), (-152, 8.65), (-144, 8.6), (-132, 9.2), (-127, 9.85), (-110, 10.05), (-90, 10.12), (-76, 10.08), (-70, 9.85), (-62, 9.6), (-56, 9.3), (-50, 8.87), (-41, 8.55), (-38, 8.0), (-26, 7.72), (-13, 7.5),
        (13, 7.65), (22, 7.7), (30, 7.87), (42, 8.3), (50, 8.2), (60, 8.1), (65, 7.78), (86, 7.78), (93, 8.05), (104, 7.56), (121, 7.52), (138, 8.1), (155, 8.1), (171, 7.7), (180, 7.85)]
# lo squarcio in alto: quota -> da dove a dove è aperto
BRECCIA = [(5.5, -0.52, 0.62), (6.1, -0.40, 0.66), (6.7, -0.45, 0.60), (7.3, -0.45, 0.52), (7.6, -0.60, 0.46), (7.9, -0.72, 0.34), (8.2, -1.05, 0.40), (8.65, -1.12, 0.52), (8.95, -0.80, 0.60), (9.3, -0.62, 0.52), (9.6, -0.50, 0.46), (10.6, -0.50, 0.46)]
# la cavità in basso, di fronte: (x, z)
CAVITA = [(-0.22, 3.63), (0.37, 3.63), (0.50, 3.30), (0.88, 3.10), (1.06, 2.66), (1.20, 2.38), (1.20, 2.02), (1.38, 1.74), (1.52, 1.28), (1.38, 1.0), (1.22, 0.64), (0.78, 0.50), (-0.46, 0.46), (-0.66, 0.82), (-1.10, 1.10), (-1.0, 1.28), (-0.82, 1.62), (-1.10, 1.74),
          (-1.0, 2.10), (-0.88, 2.47), (-1.0, 2.56), (-0.95, 2.93), (-0.73, 3.11), (-0.42, 3.20)]
# quanto è scoperta la pietra: righe = quote, colonne = giri ogni 20 gradi da -180. Sotto 0.5 c'è l'intonaco
QN = [0, 1, 2, 3, 4, 5, 6, 7, 7.5, 8, 9, 10]
NUDA = np.array([
    #-180 -160  -140  -120  -100  -80   -60   -40   -20    0     20    40    60    80    100   120   140   160
    [0.22, 0.20, 0.12, 0.08, 0.08, 0.10, 0.20, 0.42, 0.62, 0.80, 0.52, 0.20, 0.12, 0.10, 0.10, 0.08, 0.18, 0.24],
    [0.26, 0.24, 0.14, 0.10, 0.10, 0.18, 0.22, 0.38, 0.52, 0.80, 0.48, 0.24, 0.20, 0.18, 0.18, 0.14, 0.22, 0.28],
    [0.38, 0.32, 0.26, 0.30, 0.34, 0.44, 0.42, 0.34, 0.34, 0.80, 0.42, 0.32, 0.42, 0.50, 0.50, 0.38, 0.32, 0.32],
    [0.66, 0.58, 0.36, 0.38, 0.44, 0.48, 0.42, 0.28, 0.40, 0.90, 0.42, 0.34, 0.50, 0.55, 0.55, 0.42, 0.38, 0.50],
    [0.76, 0.76, 0.34, 0.44, 0.46, 0.54, 0.54, 0.62, 0.92, 1.00, 0.62, 0.56, 0.62, 0.60, 0.52, 0.30, 0.60, 0.70],
    [0.54, 0.62, 0.36, 0.28, 0.32, 0.34, 0.36, 0.86, 1.00, 1.00, 0.86, 0.84, 0.76, 0.80, 0.70, 0.34, 0.78, 0.64],
    [0.50, 0.68, 0.38, 0.20, 0.24, 0.24, 0.24, 0.56, 0.96, 1.00, 0.74, 0.90, 0.90, 0.95, 0.95, 0.88, 0.92, 0.70],
    [0.84, 0.72, 0.52, 0.22, 0.28, 0.32, 0.42, 0.90, 1.00, 1.00, 0.86, 0.92, 1.00, 1.00, 1.00, 1.00, 1.00, 0.90],
    [1.00, 1.00, 0.92, 0.58, 0.52, 0.80, 0.90, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00],
    [1.00, 1.00, 1.00, 0.70, 0.56, 0.96, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00],
    [1.00, 1.00, 1.00, 0.84, 0.74, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00],
    [1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00]])
# i rappezzi d'intonaco che si riconoscono: contorno (giro, quota)
TOPPE = [[(109, 5.45), (124, 5.40), (125, 4.6), (122.5, 4.1), (118, 3.88), (112, 3.98), (108.5, 4.4), (108, 5.0)], [(21, 4.95), (26.5, 5.0), (28, 4.6), (26, 4.1), (22, 4.05), (20.5, 4.5)], [(-45, 6.45), (-38, 6.5), (-36.5, 5.9), (-40, 5.45), (-45, 5.6)],
         [(66, 5.05), (71, 5.0), (70, 4.2), (65, 4.3)], [(-36, 3.85), (-22, 3.9), (-19.5, 3.2), (-20, 2.0), (-28, 1.55), (-36, 1.8), (-39, 2.8)]]
# il colore dell'intonaco in basso e in alto, lato per lato
TINTA_B = [(-180, (0.725, 0.615, 0.485)), (-150, (0.765, 0.635, 0.475)), (-110, (0.835, 0.685, 0.475)), (-70, (0.825, 0.69, 0.505)), (-45, (0.745, 0.665, 0.55)), (0, (0.705, 0.635, 0.535)), (45, (0.67, 0.575, 0.505)), (100, (0.68, 0.575, 0.50)), (150, (0.69, 0.585, 0.485)), (180, (0.725, 0.615, 0.485))]
TINTA_A = [(-180, (0.74, 0.665, 0.565)), (-140, (0.80, 0.73, 0.62)), (-90, (0.825, 0.735, 0.60)), (-50, (0.785, 0.72, 0.61)), (0, (0.715, 0.665, 0.585)), (60, (0.665, 0.60, 0.54)), (120, (0.68, 0.61, 0.545)), (180, (0.74, 0.665, 0.565))]
# i ciuffi sul muro, dai prospetti: giro, quota, raggio, secco
CIUFFI = [(-79.5, 4.42, 0.24, 1), (-55, 4.42, 0.24, 1), (-77.5, 3.13, 0.18, 0), (-61, 2.93, 0.12, 0), (-77, 2.33, 0.14, 0), (-78, 1.93, 0.09, 0), (-77, 1.45, 0.08, 0), (-77, 1.23, 0.10, 0), (-68, 1.07, 0.11, 0), (-88.5, 3.13, 0.09, 0), (-90, 3.8, 0.10, 0), (-75, 6.12, 0.08, 0), (-82, 6.6, 0.10, 0),
          (-53, 3.85, 0.11, 1), (-121.5, 5.12, 0.17, 0), (-115, 4.65, 0.16, 0), (-122.5, 3.6, 0.21, 0), (-124, 3.95, 0.10, 0), (-138, 3.27, 0.20, 0), (-142, 2.30, 0.16, 0), (-148.5, 2.55, 0.15, 0), (-139, 1.85, 0.14, 0), (-133.5, 1.85, 0.15, 0), (-130, 2.07, 0.09, 0), (-108.5, 2.85, 0.15, 0), (-102, 2.6, 0.12, 0),
          (-111, 2.35, 0.12, 0), (-105, 2.05, 0.10, 0), (-97.5, 3.33, 0.14, 0), (-94.5, 4.12, 0.09, 0), (-113, 4.02, 0.09, 0), (-121, 4.32, 0.10, 0), (-137, 4.8, 0.12, 0), (-140.5, 3.9, 0.12, 0), (-148.5, 4.62, 0.20, 1), (-165, 4.45, 0.20, 0), (-166, 4.08, 0.16, 0), (-169, 3.4, 0.13, 0), (-163, 3.15, 0.12, 0),
          (-103.5, 5.6, 0.18, 0), (-98, 5.9, 0.10, 0), (-139, 5.42, 0.10, 0), (-110.5, 7.2, 0.08, 0), (-145, 7.1, 0.22, 1), (-156, 7.2, 0.15, 1), (174, 6.7, 0.16, 1), (28, 5.85, 0.15, 0), (-5, 5.05, 0.16, 0), (3, 5.35, 0.13, 0), (-12, 5.45, 0.14, 0), (14, 5.4, 0.10, 0), (5, 4.45, 0.12, 0), (-9, 4.75, 0.10, 0), (37, 4.9, 0.08, 0)]
BUCHI = [(-72.5, 1.70, 0.10), (-123.5, 0.80, 0.11), (-91, 0.61, 0.05), (-162, 0.50, 0.12), (-152.5, 0.55, 0.06), (-168, 0.68, 0.07), (95.5, 0.42, 0.08), (99, 1.05, 0.07), (-70, 5.07, 0.08)]           # i fori neri


def T(giro, r, z):
    a = math.radians(giro)
    return (r * math.sin(a), -r * math.cos(a), z)


def norma(a):
    return (np.asarray(a, float) + 180) % 360 - 180


def fra(giri, tab):
    """colore a un giro qualsiasi, sfumato fra quelli della tabella."""
    x = [a for a, _ in tab]
    return np.stack([np.interp(giri, x, [c[i] for _, c in tab]) for i in range(3)], -1)


# ---- le pietre: lo stesso disegno per la forma e per la pittura --------------------------------------------------------------
class Corsi:
    """pietre irregolari a corsi storti attorno alla torre: metri dal giunto, tono e tinta di ognuna."""

    def __init__(self, seme, alto, largo):
        r = np.random.default_rng(seme)
        self.h, self.n = alto, round(2 * math.pi * 3.3 / largo)
        self.sx, self.sz, self.t, self.c, self.w = (r.uniform(-a, a, (128, self.n)) for a in (0.40, 0.36, 1, 1, 0.26))
        self.riga = r.uniform(0, 1, 128)

    def __call__(self, A, Z):
        X = (np.asarray(A, float) % 360) / 360 * self.n
        Y = np.asarray(Z, float) / self.h + 20
        X, Y = np.broadcast_arrays(X, Y)
        j0 = np.floor(Y).astype(int)
        a, b = np.full(X.shape, 9.0), np.full(X.shape, 9.0)
        chi = np.zeros(X.shape, int)
        for dj in (-1, 0, 1):
            j = j0 + dj
            i0 = np.floor(X - self.riga[j % 128]).astype(int)
            for di in (-1, 0, 1):
                i = i0 + di
                k, w = j % 128, i % self.n
                q = np.hypot(X - (i + self.riga[k] + 0.5 + self.sx[k, w]), Y - (j + 0.5 + self.sz[k, w])) * (1 + self.w[k, w])
                meglio = q < a
                b = np.where(meglio, a, np.minimum(b, q))
                chi = np.where(meglio, k * self.n + w, chi)
                a = np.minimum(a, q)
        return (b - a) * self.h * 0.62, self.t.ravel()[chi], self.c.ravel()[chi]


GROSSE, PICCOLE = Corsi(5, 0.158, 0.31), Corsi(6, 0.098, 0.19)


def muro(A, Z):
    """cosa c'è in ogni punto della faccia: pietra nuda (0-1), metri dal giunto, tono, tinta."""
    A, Z = np.broadcast_arrays(np.asarray(A, float), np.asarray(Z, float))
    a, g = np.radians(A), norma(A)
    cx, cy = 3.3 * np.sin(a), 3.3 * np.cos(a)
    f = lambda N, l, lz, k=0.0: N(cx / l + k, cy / l, Z / lz + k)
    x = (g + 180) / 20
    i, u = np.floor(x).astype(int) % 18, x - np.floor(x)
    y = np.interp(Z, QN, range(len(QN)))
    j = np.minimum(np.floor(y).astype(int), len(QN) - 2)
    v = y - j
    u = u * u * (3 - 2 * u)
    q = (NUDA[j, i] * (1 - u) + NUDA[j, (i + 1) % 18] * u) * (1 - v) + (NUDA[j + 1, i] * (1 - u) + NUDA[j + 1, (i + 1) % 18] * u) * v
    mosso = 0.50 * f(N1, 0.55, 0.42) + 0.42 * f(N2, 0.20, 0.13, 3.0) + 0.24 * f(N3, 0.08, 0.055, 5.0)
    q = q - 0.07 * liscio(-140, -120, g) * liscio(-52, -66, g) * liscio(7.4, 7.0, Z)
    s = q - 0.5 + 0.62 * mosso * liscio(1.0, 0.7, q) * liscio(0.0, 0.2, q)
    for poli in TOPPE:
        g0 = poli[0][0]
        r = 0.0576 * 0.95
        t = firma([((p - g0) * r, z) for p, z in poli], norma(A - g0) * r, Z) + 0.07 * mosso
        s = np.where(t > -0.10, np.minimum(s, -2.2 * t), s)
    nuda = liscio(-0.05, 0.07, s)
    grossa = np.maximum(liscio(7.30, 7.44, Z) * (1 - 0.95 * liscio(-133, -127, g) * liscio(-98, -104, g) * liscio(9.4, 9.1, Z)), liscio(-22, -17, g) * liscio(58, 50, g) * liscio(4.2, 4.6, Z))
    grossa = np.maximum(grossa, np.maximum(liscio(165, 172, g), liscio(-148, -156, g)) * liscio(6.6, 6.9, Z)) + 0.18 * f(N2, 0.4, 0.3, 8.0) > 0.5
    e, t, c = (np.where(grossa, p, w) for p, w in zip(GROSSE(A + 0.9 * f(N2, 0.22, 0.16, 1.0), Z + 0.035 * f(N1, 0.24, 0.2, 2.0)), PICCOLE(A + 0.6 * f(N2, 0.15, 0.11, 1.0), Z + 0.022 * f(N1, 0.16, 0.14, 2.0))))
    return nuda, e, t, c, grossa, mosso


MAPPA = {}


def rilievo(A, Z):
    """quanto la faccia sporge o rientra (metri), letto da una mappa fitta fatta una volta sola."""
    n, m = 2160, 960
    if not MAPPA:
        a, z = np.meshgrid((np.arange(n) + 0.5) / n * 360, SOTTO + (ALTO - SOTTO) * (np.arange(m) + 0.5) / m)
        nuda, e, t, _, grossa, mosso = muro(a, z)
        gonfio = np.clip(e / np.where(grossa, 0.050, 0.034), 0, 1) ** 0.55
        pietra = np.where(grossa, 0.085, 0.052) * (gonfio - 0.72) + np.where(grossa, 0.026, 0.014) * t
        r = pietra * nuda + (0.014 * mosso + 0.012) * (1 - nuda)
        g = norma(a)
        r -= 0.045 * liscio(0.05, 0.02, np.abs(z - 7.42 - 0.03 * np.sin(np.radians(3 * g)))) * np.maximum(liscio(-42, -52, g), liscio(172, 178, g))      # la riga dove cominciava il parapetto
        for g0, z0, w in BUCHI:
            r -= 0.16 * liscio(1.0, 0.5, np.hypot(norma(a - g0) * 0.0576 * 1.1, z - z0) / w)
        MAPPA["r"] = r.astype(np.float32)
    i = np.floor((np.asarray(A) % 360) / 360 * n).astype(int) % n
    j = np.clip(((np.asarray(Z) - SOTTO) / (ALTO - SOTTO) * m).astype(int), 0, m - 1)
    return MAPPA["r"][j, i]


# ---- la massa ----------------------------------------------------------------------------------------------------------------
def cima(x, d):
    """la quota della rovina in ogni punto della pianta: l'orlo del muro, poi il nucleo che sale al pianoro."""
    r, g = np.hypot(x, d), np.degrees(np.arctan2(x, d))
    orlo = interp(g, ORLO)
    dentro = np.maximum(interp(orlo, RAGGI) - 0.06 - r, 0)
    sale = 1.32 + 0.30 * liscio(120, 180, np.abs(g))
    piano = 9.96 + 0.10 * liscio(1.0, 2.6, -x) + 0.07 * N1(x / 0.8, d / 0.8, 3.0)
    return np.minimum(np.maximum(piano, np.minimum(orlo, 10.12)), orlo + sale * dentro)


def vuoto_alto(x, d, z):
    """la breccia e la stanza dietro: positivo dove non c'è pietra."""
    a, b = interp(z, [(q, s) for q, s, _ in BRECCIA]), interp(z, [(q, s) for q, _, s in BRECCIA])
    fondo = 5.62 + 0.10 * N1(x / 0.35, d / 0.35, 9.0) + 0.42 * liscio(0.9, -1.0, d)
    corridoio = np.minimum(np.minimum(x - a, b - x), np.minimum(d - 0.30 - 0.10 * N1(x / 0.4, z / 0.35, 4.0), z - fondo))
    r = np.hypot(x, d + 0.10)
    volta = 6.95 + 1.05 * np.sqrt(np.clip(1 - (r / 1.60) ** 2, 0.0, 1))
    return np.maximum(corridoio, np.minimum(np.minimum(1.55 - r, z - fondo), volta - z))


def vuoto_basso(x, d, z):
    s = firma(CAVITA, x, z)
    dietro = 3.60 - 1.85 * np.clip(s / 0.62, 0.0, 1) ** 0.42 + 0.10 * N1(x / 0.45, z / 0.4, 6.0)
    return np.minimum(s, d - dietro)


def campo(p, fine=True):
    """il volume: positivo dentro la pietra."""
    x, z = np.arange(-4.2, 4.21, p), np.arange(SOTTO - 0.25, ALTO + 0.21, p)
    d = -x
    X, D, Z = x[:, None, None].astype(np.float32), d[None, :, None].astype(np.float32), z[None, None, :].astype(np.float32)
    XX, DD = np.meshgrid(x, d, indexing="ij")
    R, G = np.hypot(XX, DD), np.degrees(np.arctan2(XX, DD))
    f = (interp(z, RAGGI)[None, None] - R[..., None]).astype(np.float32)
    if fine:
        i, j, k = np.nonzero(np.abs(f) < 0.30)
        f[i, j, k] += rilievo(G[i, j], z[k])
    alto = cima(XX, DD) + ((0.15 * N1(XX / 0.42, DD / 0.42, 1.0) + 0.09 * N2(XX / 0.17, DD / 0.17, 2.0)) * liscio(2.95, 2.6, R) + 0.07 * N2(XX / 0.2, DD / 0.2, 2.0) if fine else 0)
    f = np.minimum(f, (alto.astype(np.float32)[..., None] - Z) * 0.62)
    for quale, zona in ((vuoto_alto, (R < 3.4)[..., None] & (Z > 5.2)), (vuoto_basso, ((np.abs(XX) < 1.9) & (DD > 1.2))[..., None] & (Z < 4.0) & (Z > 0.1))):
        i, j, k = np.nonzero(np.broadcast_to(zona, f.shape))
        v = quale(x[i], d[j], z[k])
        if fine:
            v = v + 0.085 * N2(x[i] / 0.20, d[j] / 0.20, z[k] / 0.13) + 0.05 * N3(x[i] / 0.10, d[j] / 0.10, z[k] / 0.08)
        f[i, j, k] = np.minimum(f[i, j, k], -v)
    return f, x, z


def che_pietra(c, n):
    """il materiale di ogni triangolo dal suo centro c = (x, d, z) e dalla normale."""
    x, d, z = c.T
    r, g = np.hypot(x, d), np.degrees(np.arctan2(x, d))
    fuori = (n[:, 0] * x + n[:, 1] * d) / np.maximum(r, 1e-6)
    m = np.full(len(c), NU, object)
    alto = cima(x, d)
    m[(np.abs(alto - z) < 0.42) & (n[:, 2] > 0.15)] = CI
    m[(np.abs(alto - z) < 0.42) & (n[:, 2] > 0.55) & (alto > 9.55) & (N1(x / 0.7, d / 0.7, 14.0) + 0.5 * N2(x / 0.25, d / 0.25, 14.0) > -0.15)] = TE
    va = vuoto_alto(x, d, z) > -0.16
    m[va] = np.where((d[va] < 0.75) & (z[va] > 7.75), MR, np.where((d[va] < 1.75) & (z[va] < 8.0), BU, NU))
    vb = (vuoto_basso(x, d, z) > -0.14) & (z < 3.9) & (d > 1.3)
    m[vb] = np.where((d[vb] < 2.75) & ~((n[vb, 2] > 0.6) & (z[vb] < 0.9)), CF, CV)
    faccia = (np.abs(r - interp(z, RAGGI)) < 0.15) & (fuori > 0.2) & (z < interp(g, ORLO) + 0.05) & ~(va & (np.abs(x) < 0.5)) & ~(vb & (firma(CAVITA, x, z) > 0.05))
    m[faccia] = np.where(np.abs(g[faccia]) < 90, TF, TR)
    return m


def massa(p, tris, fine=True):
    f, x, z = campo(p, fine)
    v, q = roccia.superficie(f, x[0], x[0], z[0], p, p)
    v, t = roccia.alleggerisci(v, q, tris)
    c, n = v[t].mean(1), roccia.normali(v, t)
    su = c[:, 2] > SOTTO - 0.1
    return v, t[su], c[su] * [1, -1, 1], n[su] * [1, -1, 1]


def torre(bozza):
    v, t, c, n = massa(0.085 if bozza else 0.052, 60000 if bozza else 108000)
    m = che_pietra(c, n)
    pt.posa(v, t, m)
    print("pietre:", {k[len(p_):]: int((m == k).sum()) for k in sorted(set(m))})
    vl, tl, cl, nl = massa(0.14, 7600)
    pt.lontano(vl, tl, che_pietra(cl, nl))
    vu, tu, _, _ = massa(0.28, 1300, False)
    pt.solo_urto(vu, tu)
    caso = random.Random(8)
    k = 0.45 if bozza else 1.0
    su = t[np.isin(m, (CI,))]
    print("sassi del crollo:", pt.semina(caso, v, su, int(760 * k), 0.07, 0.22, SASSI, 0.05, 0.55))
    su = t[m == TE]
    print("sassi sul pianoro:", pt.semina(caso, v, su, int(260 * k), 0.05, 0.17, SASSI, 0.02, 0.6))
    su = t[(m == NU) & (c[:, 1] > 0.3) & (np.abs(c[:, 0]) < 1.4) & (c[:, 2] > 5.3)]
    print("sassi della breccia:", pt.semina(caso, v, su, int(190 * k), 0.07, 0.19, SASSI, -0.15, 0.6))
    su = t[np.isin(m, (CV,))]
    print("sassi della cavità:", pt.semina(caso, v, su, int(120 * k), 0.06, 0.17, (S2, S4, S4, S2), -0.25, 0.6))
    su = t[m == MR]
    print("sassi del fondo:", pt.semina(caso, v, su, int(90 * k), 0.06, 0.15, (S4, S4, S2), -0.25, 0.6))


# ---- le piante sul muro ------------------------------------------------------------------------------------------------------
def sul_muro(g, z, du, dz, fuori):
    """un punto a du metri di lato e dz in alto dal ciuffo, sporgente di `fuori`."""
    r = float(interp(z + dz, RAGGI))
    return T(g + math.degrees(du / r), r + fuori, z + dz)


def ciuffo_muro(caso, g, z, r, secco, foglie):
    """una pianta che esce dal giunto: massa scura e foglie (o rametti secchi) che ricadono."""
    n, giri = 8, []
    la, giu, r = caso.uniform(0.65, 1.25), caso.uniform(0.9, 1.6), r * 0.92
    verdi = caso.choice(((VF, VF, VO), (VI, VF, VF), (VF, VO, SE), (VI, VF, SM)))
    for f, o in ((0.95, -0.05), (0.78, 0.26), (0.40, 0.44)):
        giri += [sul_muro(g, z, la * r * f * caso.uniform(0.6, 1.1) * math.cos(2 * math.pi * i / n), r * f * caso.uniform(0.6, 1.05) * (giu if i > n / 2 else 0.8) * math.sin(2 * math.pi * i / n) - 0.14 * r * (o > 0), r * o) for i in range(n)]
    kit.add(VI, giri, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [list(range(2 * n, 3 * n))])
    for _ in range(foglie):
        a, q = caso.uniform(0, 6.3), math.sqrt(caso.random()) * 1.12
        pu, pz, o = la * r * q * math.cos(a), r * q * math.sin(a) * (giu if math.sin(a) < 0 else 0.8) - 0.1 * r, r * 0.50 * (1 - 0.75 * q * q) + 0.015
        if secco:
            l, w = r * caso.uniform(0.35, 1.0), 0.007 + 0.010 * r
            p = [(pu - w, pz, o), (pu + w, pz, o), (pu + l * caso.uniform(-0.5, 0.5), pz + l * caso.uniform(-0.9, 0.7), max(0.02, o + l * caso.uniform(-0.1, 0.4)))]
            kit.add(caso.choice((SM, SM, SE, VF, VO)), [sul_muro(g, z, *s) for s in p], [[0, 1, 2], [2, 1, 0]])
            continue
        l, b, e = caso.uniform(0.045, 0.080) * (0.75 + 1.2 * r), caso.uniform(0, 6.3), caso.uniform(-0.2, 0.8)
        p = [(pu + l * (1.25 * i * math.cos(b) - j * math.sin(b)), pz + l * (1.25 * i * math.sin(b) + j * math.cos(b)), o + l * e * i) for i, j in ((1.2, 0), (0, 0.55), (-0.9, 0), (0, -0.55))]
        kit.add(caso.choice(verdi), [sul_muro(g, z, *s) for s in p], [[0, 1, 2, 3], [3, 2, 1, 0]])


def verde(m, bozza):
    caso, k = random.Random(21), 0.4 if bozza else 1.0
    for g, z, r, secco in CIUFFI:
        ciuffo_muro(caso, g, z, r, secco, int((26 + 210 * r) * k))
    # il cespuglio che riempie la breccia, e quello più indietro
    for x, d, z, r, h, s in ((0.22, 2.30, 5.58, 0.42, 1.55, 1), (0.10, 1.75, 5.65, 0.45, 1.25, 2), (-0.18, 2.62, 5.50, 0.30, 0.50, 3)):
        tc.cespo(m, x, d, r, h, s, int(230 * k * h), z0=z)
    # l'erba in cima
    for _ in range(int(420 * k)):
        g, r = caso.uniform(-180, 180), 2.75 * caso.random() ** 0.6
        x, d = r * math.sin(math.radians(g)), r * math.cos(math.radians(g))
        z = float(cima(np.array(x), np.array(d)))
        if z < 8.6 or float(vuoto_alto(np.array(x), np.array(d), np.array(z - 0.1))) > -0.12:
            continue
        pt.ciuffo(caso, caso.choice((SE, SE, SE, VO)), x, -d, z, caso.uniform(0.14, 0.38), 0.35, 7)


# ---- il terreno --------------------------------------------------------------------------------------------------------------
VIA = [(0.35, 4.0), (0.9, 8.0), (2.4, 14.0), (4.3, 24.0), (5.3, 33.0)]                     # il sentiero dalla sterrata alla torre
ALTRI = [[(0.9, 7.0), (-3.6, 6.3), (-6.2, 2.5), (-6.4, -2.0)], [(1.4, 6.0), (4.6, 4.2), (5.4, 1.2)]]


def bordo(x, d):
    """metri dal bordo del terreno del modello: positivi dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    return np.maximum(14.2 - np.hypot(x, d) + 0.9 * N1(x / 4.0, d / 4.0, 71.0), 2.1 - distanza([VIA], x, d, False))


def scoglio(x, d):
    """la roccia nuda: tutta dietro e a destra della torre, verso la rupe; a chiazze altrove. Positiva dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    verso = liscio(-2.0, 7.0, 0.80 * x - 0.75 * d)
    s = 1.0 * N1(x / 2.4, d / 2.0, 41.0) + 0.38 * N2(x / 1.0, d / 0.9, 42.0) - 0.60 + 0.80 * verso
    return np.where(np.hypot(x, d) < 4.3, -1.0, s) - 1.2 * liscio(1.6, 0.6, distanza([VIA], x, d, False))


def verdi(x, d):
    return N1(x / 2.6, d / 2.6, 61.0) + 0.35 * N2(x / 1.1, d / 1.1, 61.0) - 0.30


def terra(x, d):
    x, d = np.asarray(x, float), np.asarray(d, float)
    r = np.hypot(x, d)
    davanti = 3.0 - np.hypot(x * 0.85, d - 6.2)
    s = np.maximum(np.maximum(davanti, 1.0 - distanza([VIA], x, d, False)), np.maximum(0.6 - distanza(ALTRI, x, d, False), 0.55 - np.abs(r - 4.4)))
    return s + 0.55 * N1(x / 1.6, d / 1.6, 21.0) + 0.16 * N2(x / 0.8, d / 0.8, 21.0) - 0.1


def quota(x, d):
    x, d = np.asarray(x, float), np.asarray(d, float)
    h = np.vectorize(ter, otypes=[float])(x, d) + 0.05 + 0.06 * np.abs(N1(x / 2.3, d / 2.3, 2.0)) + 0.03 * N2(x / 0.8, d / 0.8, 3.0)
    s = scoglio(x, d)
    denti = (1 - np.abs(N1(x / 1.3, d / 1.0, 51.0))) ** 2 * 0.36 + 0.10 * (1 - np.abs(N2(x / 0.75, d / 0.65, 52.0))) ** 2 - 0.16
    h = h + denti * liscio(-0.05, 0.40, s)
    return h - 0.40 * liscio(1.3, 0.0, bordo(x, d))


def suolo(x, d):
    return max(ter(x, d), float(quota(x, d))) if float(bordo(x, d)) > 0.9 else ter(x, d)


def prato(bozza):
    p = 0.34
    X, D = np.meshgrid(np.arange(-15.3, 15.6, p), np.arange(-15.3, 35.0, p), indexing="ij")
    Z, B = quota(X, D), bordo(X, D)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    nx, nd = X.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(nd - 1), indexing="ij"))
    a, b, c, e = i * nd + j, (i + 1) * nd + j, (i + 1) * nd + j + 1, i * nd + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    q, k = v[t], B.reshape(-1)[t]
    t = t[(k.min(1) > 0.0) & (np.hypot(q[:, :, 0], q[:, :, 1]).max(1) > 3.4)]
    vu, tu = roccia.alleggerisci(v, t, 420)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 8000 if bozza else 9500)
    for s in (verdi, scoglio, terra):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], -v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    x, d = c[:, 0], -c[:, 1]
    m = np.full(len(t), ER, object)
    m[verdi(x, d) > 0] = EV
    m[terra(x, d) > 0] = PA
    s = scoglio(x, d)
    m[s > 0] = np.where(N2(x[s > 0] / 0.6, d[s > 0] / 0.6, 63.0) > 0.32, R2, RO)
    pt.posa(v, t, m)


def libero(x, d, k=0.0):
    return math.hypot(x, d) > 3.95 + k and float(bordo(x, d)) > 1.0


def campagna(m, sol, bozza):
    caso, k = random.Random(12), 0.4 if bozza else 1.0
    polare = lambda g, r: (r * math.sin(math.radians(g)), r * math.cos(math.radians(g)))
    # la rupe a ponente e a mezzogiorno: massi grossi sul ciglio e giù per il pendio
    for i in range(46):
        g, r = caso.uniform(58, 205), caso.uniform(9.4, 21.5)
        x, d = polare(g, r)
        a = caso.uniform(0.7, 1.35) * (1.0 + 0.55 * liscio(12, 17, r))
        tc.masso(RO if caso.random() < 0.72 else R2, x, d, (suolo(x, d) if r < 12.5 else ter(x, d)) - 0.10 * a, a, 500 + i, h := caso.uniform(0.40, 0.85))
        tc.solo_urto(lambda: tc.masso(RO, x, d, (suolo(x, d) if r < 12.5 else ter(x, d)) - 0.10 * a, a, 500 + i, h, m=5))
    # la roccia bianca che affiora a denti
    for i in range(int(230 * k)):
        x, d = caso.uniform(-14, 14), caso.uniform(-14, 14)
        s = float(scoglio(x, d))
        if libero(x, d, 0.8) and s > -0.25 and float(terra(x, d)) < 0.1:
            a = 0.14 + 0.52 * caso.random() ** 2
            tc.masso(RO if caso.random() < 0.75 else R2, x, d, suolo(x, d) - 0.12 * a, a, 700 + i, caso.uniform(0.4, 0.95), m=7)
    # i sassi caduti davanti alla cavità, e quelli sparsi
    for _ in range(int(150 * k)):
        x, d = caso.gauss(0.1, 1.25), 3.75 + abs(caso.gauss(0, 1.0))
        if math.hypot(x, d) > 3.72:
            r = 0.05 + 0.17 * caso.random() ** 1.7
            pt.sasso(caso, x, -d, suolo(x, d) + 0.02, r, caso.choice(SASSI))
    for _ in range(int(400 * k)):
        g, r = caso.uniform(-180, 180), 4.3 + 9.2 * caso.random() ** 0.75
        x, d = polare(g, r)
        if libero(x, d, 0.2):
            pt.sasso(caso, x, -d, suolo(x, d) + 0.012, 0.04 + 0.20 * caso.random() ** 2.4, caso.choice((S1, S1, RO, S2, S3)), 0.8)
    # l'erba verde al piede del muro
    for _ in range(int(560 * k)):
        g = caso.uniform(-180, 180)
        if abs(g) < 13 and caso.random() < 0.75:
            continue
        x, d = polare(g, 3.86 + 0.75 * caso.random() ** 1.6)
        pt.ciuffo(caso, caso.choice((VF, VF, VO, VO, SE)), x, -d, suolo(x, d), caso.uniform(0.16, 0.50), 0.4, 8)
    for i, (g, r, a, h) in enumerate(((-28, 4.25, 0.38, 0.32), (-38, 4.3, 0.45, 0.38), (24, 4.2, 0.35, 0.28), (33, 4.35, 0.42, 0.35), (-142, 4.3, 0.55, 0.50), (-134, 4.4, 0.42, 0.36), (-150, 4.35, 0.40, 0.34), (-58, 4.2, 0.30, 0.25), (150, 4.35, 0.42, 0.30), (-108, 4.25, 0.30, 0.22), (-95, 4.3, 0.34, 0.25))):
        x, d = polare(g, r)
        tc.cespo(m, x, d, a, h, 60 + i, int(240 * a * k), z0=suolo(x, d) - 0.04)
    # la macchia bassa e il finocchio giallo
    for i, (g, r, a, h) in enumerate(((-165, 11.8, 0.8, 0.55), (-120, 12.2, 0.9, 0.6), (-84, 11.0, 0.7, 0.45), (-60, 12.4, 0.95, 0.65), (-30, 11.6, 0.8, 0.55), (31, 12.3, 0.85, 0.6), (52, 10.4, 0.6, 0.4), (84, 8.6, 0.6, 0.42), (118, 7.7, 0.7, 0.5), (143, 8.8, 0.6, 0.4), (172, 7.4, 0.5, 0.35), (-148, 8.0, 0.5, 0.35), (-100, 8.4, 0.45, 0.3))):
        x, d = polare(g, r)
        tc.cespo(m, x, d, a, h, 90 + i, int(230 * a * k), z0=suolo(x, d) - 0.05)
    for _ in range(int(1700 * k)):                          # l'erba secca, alta davanti e a levante
        x, d = caso.uniform(-14, 14), caso.uniform(-14, 14)
        if libero(x, d, 0.7) and float(terra(x, d)) < -0.05 and (float(scoglio(x, d)) < 0.0 or caso.random() < 0.22):
            pt.ciuffo(caso, caso.choice((SE, SE, SE, SE, VO, SM)), x, -d, suolo(x, d), caso.uniform(0.20, 0.55), 0.5, 7)
    for _ in range(int(230 * k)):                           # i fiori gialli
        x, d = caso.uniform(-12, 12), caso.uniform(2, 13.5)
        if libero(x, d, 0.8) and float(terra(x, d)) < -0.1 and N1(x / 3.0, d / 3.0, 90.0) > -0.05:
            z, a = suolo(x, d) + caso.uniform(0.28, 0.62), caso.uniform(0, 6.3)
            pt.ciuffo(caso, VO, x, -d, z - 0.30, 0.40, 0.15, 3)
            kit.add(GI, [(x + 0.055 * math.cos(a + q), -d + 0.055 * math.sin(a + q), z + 0.02 * math.sin(q)) for q in (0, 1.57, 3.14, 4.71)], [[0, 1, 2, 3], [3, 2, 1, 0]])
    for i in range(int(110 * k)):                           # l'erba ai lati del sentiero, fuori dal cerchio
        j = caso.randrange(2, len(VIA) - 1)
        t, s = caso.random(), caso.choice((-1, 1)) * caso.uniform(1.15, 1.9)
        (x0, y0), (x1, y1) = VIA[j], VIA[j + 1]
        l = math.hypot(x1 - x0, y1 - y0)
        x, d = x0 + (x1 - x0) * t - (y1 - y0) / l * s, y0 + (y1 - y0) * t + (x1 - x0) / l * s
        pt.ciuffo(caso, caso.choice((SE, SE, VO)), x, -d, suolo(x, d), caso.uniform(0.16, 0.42), 0.5, 6)
    # il pannello che racconta la torre, su due paletti fra le pietre
    x, d = -7.3, 1.6
    z = suolo(x, d)
    prima = scultura.volto(x, d, math.radians(-24))
    for a in (-0.42, 0.42):
        kit.box(LE, a - 0.045, a + 0.045, z - 0.3, z + 1.72, -0.045, 0.045)
    kit.box(LE, -0.50, 0.50, z + 0.88, z + 1.62, 0.045, 0.075)
    kit.box(CR, -0.44, 0.44, z + 0.93, z + 1.57, 0.072, 0.082)
    for h, l in ((1.47, 0.36), (1.38, 0.24), (1.10, 0.36), (1.03, 0.33)):
        kit.box(LE, -0.38, -0.38 + 2 * l * 0.9, z + h, z + h + 0.022, 0.08, 0.0845)
    kit.frame[:] = prima
    for i, (a, b) in enumerate(((-0.5, 0.1), (0.5, 0.2), (0.0, -0.3), (0.3, 0.45), (-0.3, 0.5))):
        tc.masso(RO, x + a, d + b, z - 0.05, 0.28, 900 + i, 0.55, m=7)


# ---- la pittura --------------------------------------------------------------------------------------------------------------
def dipingi(nome, w=1024, h=1024):
    """la faccia del muro srotolata: intonaco consumato, pietre, giunti, macchie e colature ai posti dei prospetti."""
    a0, a1 = LATI[nome]
    A, Z = np.meshgrid(a0 + (a1 - a0) * (np.arange(w) + 0.5) / w, Z0 + (Z1 - Z0) * (np.arange(h) + 0.5) / h)
    a, g = np.radians(A), norma(A)
    cx, cy = 3.3 * np.sin(a), 3.3 * np.cos(a)
    f = lambda N, l, lz=None, k=0.0: N(cx / l + k, cy / l, Z / (lz or l) + k)
    nuda, e, tono, tinta, grossa, mosso = muro(A, Z)
    # l'intonaco: chiaro in alto, ocra a levante in basso, rosato a ponente; ruvido, coi sassolini che spuntano
    q = liscio(0.8, 3.4, Z + 0.9 * f(N1, 1.2, 0.8, 2.0))[..., None]
    t = fra(g, TINTA_B) * (1 - q) + fra(g, TINTA_A) * q
    ocra = liscio(0.05, 0.55, f(N1, 0.50, 0.22, 11.0) + 0.45 * f(N2, 0.16, 0.10, 11.0)) * (0.35 + 0.45 * liscio(-25, -70, g) + 0.35 * liscio(100, 160, g))
    t = t * (1 - 0.55 * ocra[..., None]) + np.array((0.765, 0.555, 0.37)) * 0.55 * ocra[..., None]
    bianco = liscio(0.18, 0.62, f(N3, 0.62, 0.40, 13.0) + 0.45 * f(N1, 0.18, 0.13, 13.0))[..., None]
    t = t * (1 - 0.50 * bianco) + np.array((0.835, 0.785, 0.69)) * 0.50 * bianco
    luce = 1 + 0.085 * f(N2, 0.11, 0.075, 5.0) + 0.095 * f(N3, 0.045, 0.036, 6.0) + 0.05 * f(N1, 0.024, 0.022, 7.0)
    luce -= 0.26 * liscio(0.52, 0.80, f(N1, 0.052, 0.034, 15.0)) + 0.18 * liscio(0.45, 0.75, f(N2, 0.10, 0.032, 16.0))
    luce += 0.10 * liscio(0.55, 0.85, f(N3, 0.055, 0.045, 17.0))
    luce -= 0.13 * liscio(0.014, 0.003, e) * liscio(-0.35, 0.25, mosso)                       # le pietre che si indovinano sotto
    t = t * luce[..., None]
    # le pietre
    est = liscio(-28, -62, g) + liscio(150, 176, g)
    base = np.array((0.665, 0.625, 0.56)) * (1 - est[..., None]) + np.array((0.785, 0.71, 0.585)) * est[..., None]
    ponente = liscio(20, 60, g) * liscio(160, 130, g)
    base = base * (1 - 0.45 * ponente[..., None]) + np.array((0.635, 0.545, 0.46)) * 0.45 * ponente[..., None]
    s = base * (1 + 0.17 * tono + 0.07 * f(N2, 0.07, 0.05, 21.0) + 0.11 * f(N3, 0.032, 0.028, 22.0))[..., None]
    calda = 0.45 + 0.55 * tinta
    s = s * (1 + np.stack([0.045 * calda, 0.004 * calda, -0.070 * calda], -1))
    rossa = (tinta > 0.80)[..., None] * 0.30
    s = s * (1 - rossa) + np.array((0.72, 0.52, 0.36)) * rossa
    lichene = liscio(0.30, 0.65, f(N1, 0.09, 0.06, 23.0) + 0.4 * f(N3, 0.4, 0.3, 24.0))[..., None] * 0.35
    s = s * (1 - lichene) + np.array((0.47, 0.455, 0.42)) * lichene
    largo = np.where(grossa, 0.024, 0.015)
    orlo = np.clip(e / largo + 0.30 * f(N2, 0.05, 0.05, 25.0), 0, 1)
    fondo = 0.40 + 0.34 * liscio(-0.10, 0.40, f(N3, 0.33, 0.18, 27.0) + 0.5 * f(N2, 0.10, 0.07, 27.0))      # qualche giunto è scavato e nero, qualcuno pieno
    s = s * (fondo + (1 - fondo) * orlo ** 0.7)[..., None] * (1 - 0.10 * (1 - orlo)[..., None] * np.array((0.0, 0.30, 0.8)))
    s = s * (1 - 0.20 * liscio(0.50, 0.82, f(N1, 0.045, 0.030, 28.0)) + 0.07 * liscio(0.4, 0.8, f(N2, 0.06, 0.045, 28.0)))[..., None]
    dz = np.gradient(np.clip(e / (largo * 2.2), 0, 1), axis=0) * h / (Z1 - Z0) * 0.02
    s = s * np.clip(1 - 0.30 * dz, 0.72, 1.16)[..., None]                                     # chiare sopra, in ombra sotto
    malta = (liscio(0.018, 0.0, e) * liscio(-0.15, 0.35, f(N1, 0.6, 0.4, 26.0)) * 0.75)[..., None]
    s = s * (1 - malta) + base * 0.93 * malta
    n = nuda[..., None]
    t = t * (1 - n) + s * n
    t = t * (1 - 0.30 * (4 * nuda * (1 - nuda)))[..., None]                                   # l'ombra dove l'intonaco finisce
    riga = liscio(0.045, 0.012, np.abs(Z - 7.42 - 0.03 * np.sin(np.radians(3 * g)))) * np.maximum(liscio(-42, -52, g), liscio(172, 178, g))
    t = t * (1 - 0.48 * riga)[..., None]
    for g0, z0, r in BUCHI:
        t = t * (1 - 0.82 * liscio(1.0, 0.7, np.hypot(norma(A - g0) * 0.0634, (Z - z0) * 1.2) / r + 0.35 * mosso))[..., None]
    # il grigio di ponente e tramontana, le colature sotto la breccia, lo sporco al piede
    grigio = (0.22 * liscio(-40, -5, g) * liscio(150, 110, g) * (0.6 + 0.4 * f(N1, 0.7, 0.9, 31.0)))[..., None]
    t = t * (1 - grigio) + (t.mean(-1, keepdims=True) * np.array((0.985, 0.985, 0.97))) * grigio
    cola = liscio(0.0, 0.6, f(N1, 0.22, 3.5, 33.0) + 0.5 * f(N2, 0.08, 1.6, 33.0)) * liscio(12, 3, np.abs(g)) * liscio(3.4, 3.8, Z) * liscio(5.7, 5.4, Z)
    t = t * (1 - 0.30 * cola)[..., None]
    piede = (0.50 * liscio(0.55, 0.05, Z + 0.25 * mosso))[..., None]
    t = t * (1 - piede) + np.array((0.50, 0.44, 0.33)) * piede
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 1910, {TE: r(0.16, 0.06, 256), S1: r(0.12, 0.05), S2: r(0.13, 0.05), S3: r(0.14, 0.05), S4: r(0.14, 0.05), ER: r(0.18, 0.07, 256), EV: r(0.20, 0.07, 256), PA: r(0.10, 0.04, 256), RO: r(0.17, 0.09, 256), R2: r(0.18, 0.10, 256),
                                             VI: r(0.20, 0.05), VF: r(0.18, 0.0), VO: r(0.15, 0.0), SE: r(0.10, 0.0), SM: r(0.12, 0.0), GI: r(0.04, 0.0, 32), LE: r(0.14, 0.02), CR: r(0.05, 0.01)})
    for n, corsi, riga, seme, fuga, var in ((CI, 11, 7, 41, 0.36, 0.17), (NU, 12, 7, 42, 0.36, 0.16), (MR, 13, 6, 43, 0.42, 0.22), (CV, 13, 6, 44, 0.45, 0.20), (CF, 13, 6, 46, 0.55, 0.24), (BU, 11, 7, 45, 0.45, 0.14)):
        img[n] = pt.texture(n, 256, corsi, riga, seme, fuga, var)
    if "bozza" in sys.argv and all(os.path.exists(os.path.join(kit.HERE, "textures", n + ".png")) for n in TELE) and "dipingi" not in sys.argv:
        import bpy
        return {**img, **{n: bpy.data.images.load(os.path.join(kit.HERE, "textures", n + ".png"), check_existing=True) for n in TELE}}
    for n in TELE:
        img[n] = dipingi(n)
    return img


def avvolgi(ob):
    """le due tele tornano al loro posto sul muro: u = giro, v = quota."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    for p in me.polygons:
        k = nomi[p.material_index]
        if k in LATI:
            a0, a1 = LATI[k]
            c = (a0 + a1) / 2
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                g = c + (math.degrees(math.atan2(q.x, -q.y)) - c + 180) % 360 - 180
                uv[l].uv = (min(max((g - a0) / (a1 - a0), 0.001), 0.999), min(max((q.z - Z0) / (Z1 - Z0), 0.001), 0.999))


def main():
    import bpy
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

    class M:
        SE, CO, VI, VF = S2, S1, VI, VF
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    verde(M, bozza)
    prato(bozza)
    campagna(M, sol, bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.55, ",".join(TELE + (CI, NU, MR, CV, CF, BU, TE, SE, SM, GI, VO, CR))
    ob["lod1_fermi"] = ",".join((ER, EV, PA, RO, R2))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
