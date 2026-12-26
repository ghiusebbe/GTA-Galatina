"""
Torre del Sasso (Tricase): il rudere quadrato sul ciglio della Serra, a picco sulla litoranea fra Marina di Andrano e Tricase Porto. Restano in piedi il
lato di tramontana e metà dei due fianchi; dentro la breccia si vede la finestrella ad arco col cielo dietro. A mezzogiorno è tutto crollato: un mucchio
di pietre che scende nell'erba, con in mezzo il buco della stanza di sotto, dove è cresciuto un fico.

    blender -b Modelli/torredelsasso_torre.blend --python Modelli/torredelsasso_torre.py [-- bozza]
    blender -b Modelli/torredelsasso_torre.blend --python Tools/blender_landmark.py -- esporta

Sagome, scarpa, breccia, stanza, buco e zone di pietra o d'intonaco sono lette sulla pianta e sui quattro prospetti in scala di una tesi di rilievo.
Fonti e stime: Tools/sorgenti/torredelsasso_torre/LEGGIMI.md.
Coordinate: x a destra di chi guarda il lato di tramontana (cioè verso ponente), d verso chi guarda, z dallo spigolo più basso; in Blender y = -d.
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

ID = "torredelsasso_torre"
p_ = "sasso_"
TN, TL, TP = TELE = tuple(p_ + s for s in ("tramontana", "levante", "ponente"))
CI, NU, MR, IM, BU, TE = (p_ + s for s in ("cima", "nucleo", "breccia", "stanza", "buio", "calcinacci"))
S1, S2, S3, S4 = (p_ + s for s in ("pietra_chiara", "pietra", "pietra_grigia", "pietra_rossa"))
ER, EV, PA, RO, R2 = (p_ + s for s in ("erba", "erba_verde", "terra", "scoglio", "scoglio_scuro"))
VI, VF, VO, SE, SM = (p_ + s for s in ("foglie_scure", "foglie", "foglie_vive", "secco", "secco_rosso"))
kit.COLORS.update({TN: (0.8, 0.8, 0.8), TL: (0.8, 0.8, 0.8), TP: (0.8, 0.8, 0.8), CI: (0.675, 0.585, 0.465), NU: (0.69, 0.575, 0.455), MR: (0.575, 0.455, 0.365), IM: (0.745, 0.68, 0.58), BU: (0.20, 0.165, 0.13), TE: (0.615, 0.525, 0.375),
                   S1: (0.785, 0.735, 0.645), S2: (0.715, 0.65, 0.55), S3: (0.605, 0.58, 0.535), S4: (0.70, 0.545, 0.415),
                   ER: (0.715, 0.60, 0.375), EV: (0.62, 0.565, 0.34), PA: (0.68, 0.565, 0.425), RO: (0.765, 0.745, 0.70), R2: (0.655, 0.635, 0.59),
                   VI: (0.16, 0.225, 0.10), VF: (0.30, 0.38, 0.16), VO: (0.36, 0.46, 0.18), SE: (0.72, 0.60, 0.335), SM: (0.47, 0.36, 0.20)})
kit.TILE.update({TN: 1.0, TL: 1.0, TP: 1.0, CI: 2.0, NU: 1.7, MR: 1.35, IM: 1.0, BU: 1.8, TE: 3.0, S1: 1.5, S2: 1.5, S3: 1.5, S4: 1.5, ER: 4.0, EV: 4.0, PA: 4.0, RO: 3.0, R2: 3.0, VI: 1.0, VF: 1.0, VO: 1.0, SE: 1.0, SM: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + TELE + (CI, NU, MR, IM, BU, TE, ER, EV, PA, RO, R2)
SASSI = (S1, S1, S2, S2, S2, S3, S4)

SOTTO, ALTO = -0.7, 10.3
Z0, Z1 = -0.75, 10.3                                        # le tre tele: quota sotto e sopra, e da dove a dove (x o d)
LATI = {TN: (-4.35, 4.35), TL: (-1.9, 4.3), TP: (-2.6, 4.3)}
PARETE = (-2.90, 2.55, 5.70, 8.50)                          # la tela della stanza: x e quote
interp = lambda x, tab: np.interp(x, [a for a, _ in tab], [b for _, b in tab])
N1, N2, N3 = roccia.Rumore(281), roccia.Rumore(282), roccia.Rumore(283)
ter = tc.terreno(ID)

# i tre muri in piedi: a scarpa fino a sei metri scarsi, poi dritti (quota -> dove sta il filo)
FN = [(-0.7, 4.15), (0, 4.08), (1, 3.97), (3, 3.79), (5.5, 3.51), (6, 3.49), (10.5, 3.48)]
FL = [(-0.7, -4.16), (0, -4.11), (2, -4.04), (3, -3.97), (5, -3.79), (6, -3.75), (10, -3.79)]
FP = [(-0.7, 4.22), (0, 4.15), (1, 4.06), (3, 3.86), (6.2, 3.46), (8, 3.42), (9.5, 3.37)]
# la cima del parapetto a tramontana, da levante a ponente
CRESTA = [(-3.85, 9.10), (-3.60, 9.12), (-3.57, 9.37), (-3.36, 9.38), (-3.30, 9.62), (-3.20, 9.83), (-2.90, 9.86), (-2.68, 9.95), (-2.45, 9.96), (-2.35, 10.10), (-1.95, 10.08), (-1.85, 9.93), (-1.60, 9.86), (-1.50, 9.74), (-1.30, 9.62), (-1.26, 9.38), (-1.10, 9.14), (-0.62, 9.02), (-0.50, 8.86),
          (-0.30, 8.85), (-0.20, 8.66), (0.0, 8.3), (1.9, 8.8), (2.05, 9.2), (2.10, 9.55), (2.20, 9.74), (2.70, 9.78), (2.73, 9.57), (3.12, 9.55), (3.16, 9.10), (3.40, 9.04)]
RIPIANO = [(-3.8, 9.15), (-3.3, 9.40), (-1.35, 9.40), (-1.0, 9.12), (-0.5, 8.90), (0.0, 8.75), (2.0, 8.7), (2.3, 9.0), (3.4, 9.0)]   # dietro il parapetto
BR_L = [(5.8, 0.9), (6.0, 0.80), (6.15, 0.55), (6.3, 0.25), (6.6, 0.08), (6.9, 0.0), (7.15, -0.05), (7.5, -0.20), (8.0, -0.10), (8.3, -0.15), (8.7, -0.20), (9.5, -0.2)]      # la breccia: quota -> x dei due bordi
BR_P = [(5.8, 1.1), (6.0, 1.30), (6.1, 1.60), (6.35, 1.90), (6.6, 2.0), (7.0, 2.05), (7.3, 2.15), (7.8, 2.15), (8.1, 2.05), (8.5, 1.98), (9.0, 2.05), (9.8, 2.08)]
MURETTO = [(-0.6, 8.85), (0.2, 8.85), (0.5, 8.76), (0.65, 8.60), (0.76, 8.30), (1.1, 8.15), (1.5, 8.02), (2.0, 7.98), (2.5, 7.98)]                                                # la parete sottile in fondo alla breccia
FINESTRA = [(0.32, 6.80), (0.36, 6.66), (0.62, 6.66), (0.95, 6.72), (1.28, 6.86), (1.55, 6.95), (1.70, 6.98), (1.62, 7.08), (1.35, 7.18), (1.02, 7.23), (0.80, 7.24), (0.58, 7.14), (0.40, 7.0)]
FL_FINE = [(5.8, 0.6), (6.2, 0.95), (6.5, 1.1), (7, 1.5), (7.5, 1.6), (8, 1.6), (8.5, 1.75), (9, 2.1), (9.4, 2.2)]                    # fin dove (d) arriva la faccia di levante, e poi il nucleo che sporge
NU_L = [(6.0, 0.75), (6.6, 0.85), (7, 1.05), (7.5, 1.0), (8, 1.05), (8.4, 1.15), (8.6, 1.35), (9, 1.52), (9.4, 1.75)]
NU_P = [(6.0, 0.3), (6.3, 0.85), (6.8, 1.2), (7.2, 1.05), (7.7, 1.2), (8, 1.35), (8.5, 1.55), (9, 1.78)]
IMPOSTA = [(-2.75, 8.38), (-1.52, 8.36), (-1.48, 8.20), (-0.30, 8.18), (-0.26, 7.98), (2.4, 7.97)]                                    # fin dove sale l'intonaco della stanza
BUCO = [(0.05, 0.10), (0.02, 0.62), (-0.25, 0.98), (-0.72, 1.12), (-1.30, 1.08), (-1.82, 0.82), (-1.92, 0.50), (-1.75, 0.02), (-1.72, -0.55), (-1.42, -0.72), (-1.05, -0.82), (-0.62, -0.72), (-0.15, -0.62), (0.05, -0.35)]
# (x, d, quota) del mucchio dentro e sopra i muri
MUCCHIO = [(2.2, 1.5, 6.75), (1, 1.5, 6.6), (0, 1.5, 6.35), (-0.7, 1.5, 6.2), (-1.5, 1.5, 6.45), (-2.5, 1.5, 6.75), (0.3, 3.5, 6.25), (1, 3.5, 5.95), (1.8, 3.5, 6.25), (0.2, 2.35, 6.6), (1, 2.4, 6.62), (1.8, 2.4, 6.92), (-3.6, 3.4, 6.9), (3.3, 3.4, 6.9), (-2, 3, 6.9),
           (2.8, 0.8, 6.2), (2.0, 0, 5.9), (0.7, 0, 5.95), (-1, -1.35, 6.4), (0.5, -1.35, 6.35), (-2.3, -1.2, 6.15), (2.0, -1.3, 5.75), (3.0, 0, 5.4), (3.2, -1, 4.6), (3.2, -2, 4.0), (3.0, -2.9, 3.4), (0, -2, 6.0), (1, -2, 5.75), (-1.5, -2, 5.7), (0, -2.5, 5.55), (0, -2.9, 5.0),
           (0, -3.3, 4.5), (0, -3.6, 4.1), (0, -3.95, 3.3), (0.8, -3.5, 4.2), (-0.8, -3.5, 4.1), (1.5, -2.8, 4.9), (2.3, -2.5, 4.5), (2.5, -3.2, 3.4), (-1.8, -2.4, 4.9), (-1.9, -2.9, 3.7), (-2.8, -1.6, 5.2), (-2.9, -2.1, 3.9), (-3.3, -0.6, 5.5), (-3.4, -1.2, 4.7), (-3.6, -1.8, 3.4), (-3.4, 0.4, 6.1),
           (-3.3, 1.0, 6.5), (3.2, 1.0, 6.3), (-3.72, 0.15, 5.6), (-3.75, -0.2, 4.6), (-3.85, -0.8, 3.95), (-3.95, -1.1, 3.0), (-4.05, -1.35, 1.9), (3.5, 0.9, 6.0), (3.55, 0.4, 5.0), (3.68, -0.1, 4.3), (3.8, -0.5, 3.3), (3.85, -1.5, 3.1), (1.6, -4.0, 3.2), (-1.4, -3.9, 3.0), (0, -4.6, 2.8), (-3.5, -2.5, 2.7), (-4.1, -1.9, 2.0), (-4.1, -2.6, 2.0), (-4.1, -3.4, 1.9), (-4.1, -4.4, 1.7), (-3.2, -3.2, 2.7), (-3.3, -4.1, 2.3),
           (-2.3, -4.4, 2.5), (3.95, -2.6, 2.9), (3.95, -3.6, 2.8), (3.2, -3.9, 2.8), (3.6, -4.6, 2.5), (1.5, -4.8, 2.7)]
# (x, d, quota) del terreno attorno: il cumulo su cui affonda la torre
ATTORNO = [(-4.3, 4.3, -0.05), (-4.3, 2, 0.0), (-4.3, 1, 0.2), (-4.3, 0, 0.8), (-4.3, -1, 1.4), (-4.2, -2, 2.3), (-4.0, -3, 2.5), (-4.5, -4, 2.1), (-5.3, 0, 0.3), (-5.3, -2, 1.3), (-5.3, -3.5, 1.4), (-5.5, 3, -0.2), (-7, 0, -0.2), (-7, -3, 0.3), (-7, -5, 0.5), (-6.5, 4, -0.15),
           (-3, 4.3, 0.3), (-1, 4.3, 0.7), (0, 4.3, 0.9), (2, 4.3, 0.9), (4.3, 4.3, 0.85), (0, 6, 0.35), (-3, 6, -0.05), (3, 6, 0.5), (0, 8.5, 0.05), (5, 8, 0.25), (4.3, 3, 1.2), (4.3, 2, 1.75), (4.3, 1, 2.3), (4.3, 0, 2.65), (4.2, -1, 2.95), (4.2, -2, 3.1), (4.0, -3, 3.2), (5.3, 3, 0.95),
           (5.3, 1, 1.9), (5.3, -1, 2.7), (5.3, -3, 2.9), (7, 2, 0.8), (7, -1, 1.75), (7, -4, 2.0), (3, -4, 3.2), (1, -4.4, 3.15), (0, -4.4, 3.1), (-1, -4.1, 3.05), (-2.5, -3.3, 3.05), (-3.4, -2.6, 2.9), (0, -6, 2.2), (3, -6, 2.4), (-3, -6, 1.4), (0, -9, 0.8), (4, -9, 1.0), (-4, -9, 0.4), (9, -2, 0.8), (9, 4, 0.2)]
# quanto è scoperta la pietra (sotto 0.5 c'è l'intonaco): righe = quote, colonne = metri lungo il muro
QN = [0, 1, 2, 3, 4, 4.6, 5.2, 6, 7, 8, 8.9, 9.2, 10]
NUDA = {TN: ([-4, -3, -2, -1, 0, 1, 2, 3, 4], np.array([
    [.32, .20, .20, .15, .15, .15, .15, .20, .30], [.36, .20, .15, .12, .12, .12, .20, .20, .35], [.36, .20, .22, .12, .10, .12, .24, .20, .36], [.42, .20, .12, .10, .12, .15, .15, .30, .46],
    [.42, .20, .15, .18, .36, .24, .46, .30, .45], [.62, .36, .32, .36, .52, .42, .56, .35, .40], [.90, .70, .66, .72, .82, .80, .60, .36, .38], [1, .92, .95, .95, 1, 1, .80, .38, .40],
    [1, 1, 1, .86, 1, 1, 1, .85, .85], [1, 1, 1, .86, 1, 1, 1, 1, 1], [1, 1, .95, .95, 1, 1, 1, 1, 1], [1, .85, .28, .20, 1, 1, 1, 1, 1], [1, .85, .28, .20, 1, 1, 1, 1, 1]])),
        TL: ([-1.5, -.5, .5, 1.5, 2.5, 3.5, 4.2], np.array([
    [.50, .40, .30, .30, .25, .30, .30], [.55, .46, .40, .34, .28, .28, .30], [.62, .52, .44, .40, .34, .32, .35], [.62, .52, .45, .43, .38, .36, .42], [.62, .50, .42, .36, .32, .38, .46], [.65, .60, .42, .30, .30, .50, .50],
    [.60, .60, .36, .24, .28, .56, .56], [.60, .50, .30, .15, .30, .62, .62], [.70, .60, .50, .20, .45, .85, .92], [1, 1, .80, .35, .70, .96, 1], [1, 1, 1, .60, .80, 1, 1], [1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1]])),
        TP: ([-2, -1, 0, 1, 2, 3, 4], np.array([
    [.30, .30, .30, .25, .20, .25, .30], [.30, .30, .30, .25, .20, .25, .30], [.36, .36, .34, .25, .18, .22, .30], [.52, .50, .44, .30, .18, .22, .28], [.80, .70, .52, .36, .20, .22, .30], [1, 1, .80, .62, .52, .62, .62], [1, 1, 1, .96, .95, 1, 1],
    [1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1]]))}
# fori neri: lato, metri lungo il muro, quota, mezza misura
BUCHI = [(TN, 1.55, 3.46, 0.10), (TN, 3.74, 1.85, 0.11), (TN, 1.52, 2.0, 0.05), (TN, 2.3, 8.36, 0.13), (TN, 2.25, 4.02, 0.08)]
# le piante che escono dai muri: lato, metri lungo il muro, quota, raggio, secco
CIUFFI = [(TN, 1.25, 5.72, 0.26, 0), (TN, 1.45, 5.95, 0.18, 1), (TN, -3.76, 5.12, 0.09, 0), (TL, 1.28, 5.86, 0.17, 0), (TL, 1.12, 5.22, 0.24, 0), (TL, 0.80, 4.75, 0.11, 0), (TL, 2.95, 4.80, 0.26, 1), (TL, 2.55, 4.05, 0.30, 1), (TL, 3.15, 3.75, 0.27, 1), (TL, 2.25, 3.45, 0.22, 1),
          (TL, 1.65, 4.25, 0.12, 1), (TL, 3.30, 6.15, 0.15, 1), (TL, 0.60, 5.85, 0.10, 0), (TL, 2.55, 5.65, 0.10, 1), (TL, 1.55, 3.40, 0.10, 0), (TL, 2.4, 1.65, 0.16, 1), (TP, 0.75, 4.95, 0.10, 0), (TP, 2.05, 5.35, 0.08, 0), (TP, 0.35, 5.4, 0.13, 1)]


# ---- le pietre: lo stesso disegno per la forma e per la pittura --------------------------------------------------------------
class Sparse:
    """pietre irregolari a corsi storti lungo un muro dritto: metri dal giunto, tono e tinta di ognuna."""

    def __init__(self, seme, alto, largo):
        r = np.random.default_rng(seme)
        self.h, self.l = alto, largo
        self.sx, self.sz, self.t, self.c, self.w = (r.uniform(-a, a, (128, 64)) for a in (0.40, 0.36, 1, 1, 0.26))
        self.riga = r.uniform(0, 1, 128)

    def __call__(self, U, Z):
        X, Y = np.broadcast_arrays(np.asarray(U, float) / self.l + 400, np.asarray(Z, float) / self.h + 20)
        j0 = np.floor(Y).astype(int)
        a, b, chi = np.full(X.shape, 9.0), np.full(X.shape, 9.0), np.zeros(X.shape, int)
        for dj in (-1, 0, 1):
            j = j0 + dj
            i0 = np.floor(X - self.riga[j % 128]).astype(int)
            for di in (-1, 0, 1):
                i = i0 + di
                k, w = j % 128, i % 64
                q = np.hypot(X - (i + self.riga[k] + 0.5 + self.sx[k, w]), Y - (j + 0.5 + self.sz[k, w])) * (1 + self.w[k, w])
                meglio = q < a
                b = np.where(meglio, a, np.minimum(b, q))
                chi = np.where(meglio, k * 64 + w, chi)
                a = np.minimum(a, q)
        return (b - a) * self.h * 0.62, self.t.ravel()[chi], self.c.ravel()[chi]


class Conci:
    """i cantonali: corsi di blocchi squadrati, alti sui 40 cm e lunghi da mezzo metro in su."""

    def __init__(self, seme, alto=0.385):
        r = np.random.default_rng(seme)
        self.z = np.concatenate([[0], np.cumsum(r.uniform(0.86, 1.14, 40) * alto)]) - 1.0
        self.tagli = np.cumsum(r.uniform(0.42, 0.78, (41, 24)), 1) - 7.0
        self.t, self.c, self.lungo = r.uniform(-1, 1, (41, 25)), r.uniform(-1, 1, (41, 25)), r.uniform(-0.30, 0.30, 41) + np.where(np.arange(41) % 2, 0.13, -0.13)

    def corso(self, Z):
        return np.clip(np.searchsorted(self.z, Z, side="right") - 1, 0, 39)

    def __call__(self, U, Z):
        U, Z = np.broadcast_arrays(np.asarray(U, float), np.asarray(Z, float))
        c = self.corso(Z)
        dz = np.minimum(Z - self.z[c], self.z[c + 1] - Z)
        t = self.tagli[c]
        du = np.abs(U[..., None] - t).min(-1)
        k = (U[..., None] >= t).sum(-1)
        return -0.018 * np.log(np.exp(-np.maximum(dz, 0) / 0.018) + np.exp(-du / 0.018)), self.t[c, k], self.c[c, k]


GROSSE, PICCOLE = Sparse(15, 0.170, 0.33), Sparse(16, 0.105, 0.20)
CONCI = {TN: Conci(3), TL: Conci(4), TP: Conci(5)}


def in_conci(lato, U, Z):
    """1 dove il muro è di blocchi squadrati: gli spigoli, a denti di sega."""
    g = CONCI[lato]
    s = g.lungo[g.corso(Z)]
    if lato == TN:
        return np.where((U < -2.90 + s) & (Z > 2.3) | (U > 2.35 + 0.8 * s) & (Z > 6.7) | (U > 3.05 + s) & (Z > 1.0), 1.0, 0.0)
    return np.where((U > (2.55 if lato == TL else 2.45) + s) & (Z > (4.4 if lato == TL else 4.55)), 1.0, 0.0)


def muro(lato, U, Z):
    """cosa c'è in ogni punto della faccia: pietra nuda (0-1), metri dal giunto, tono, tinta, tipo (0 minuta, 1 grossa, 2 conci)."""
    U, Z = np.broadcast_arrays(np.asarray(U, float), np.asarray(Z, float))
    k = 20.0 * TELE.index(lato)
    f = lambda N, l, lz, o=0.0: N(U / l + o + k, 3.0 + k, Z / lz + o)
    col, tab = NUDA[lato]
    x = np.interp(U, col, range(len(col)))
    y = np.interp(Z, QN, range(len(QN)))
    i, j = np.minimum(x.astype(int), len(col) - 2), np.minimum(y.astype(int), len(QN) - 2)
    u, v = x - i, y - j
    u = u * u * (3 - 2 * u)
    q = (tab[j, i] * (1 - u) + tab[j, i + 1] * u) * (1 - v) + (tab[j + 1, i] * (1 - u) + tab[j + 1, i + 1] * u) * v
    mosso = 0.50 * f(N1, 0.55, 0.42) + 0.42 * f(N2, 0.20, 0.13, 3.0) + 0.24 * f(N3, 0.08, 0.055, 5.0)
    s = q - 0.5 + 0.62 * mosso * liscio(1.0, 0.7, q) * (0.25 * liscio(0.0, 0.2, q) + 0.75 * liscio(0.2, 0.45, q))
    if lato == TN:                                           # la chiazza liscia in mezzo alle pietre, e le due crepe che scendono
        s = np.minimum(s, 0.9 * (np.maximum(np.abs(U + 1.15) / 0.42, np.abs(Z - 7.55) / 0.62) - 1) + 0.5 * mosso)
        for x0, zb, w in ((0.42, 3.9, 0.13), (2.20, 4.0, 0.17)):
            s = np.maximum(s, (w - np.abs(U - x0 - 0.12 * f(N1, 0.4, 0.5, 7.0))) * 4 * liscio(zb, zb + 0.5, Z) * liscio(5.6, 5.2, Z) - 0.05)
    nuda = liscio(-0.05, 0.07, s)
    con = in_conci(lato, U, Z) > 0.5
    grossa = 0.75 * liscio(5.6, 6.6, Z) + 0.35 * f(N2, 0.5, 0.35, 8.0) > 0.45
    if lato == TP:
        grossa = (Z > 5.3) & (U < 2.8)
    A = GROSSE(U + 0.045 * f(N2, 0.22, 0.16, 1.0) + 7 * k, Z + 0.035 * f(N1, 0.24, 0.2, 2.0))
    B = PICCOLE(U + 0.030 * f(N2, 0.15, 0.11, 1.0) + 7 * k, Z + 0.022 * f(N1, 0.16, 0.14, 2.0))
    C = CONCI[lato](U + 0.008 * f(N2, 0.3, 0.2, 1.0), Z + 0.008 * f(N1, 0.3, 0.2, 2.0))
    e, t, c = (np.where(con, z, np.where(grossa, x, y)) for x, y, z in zip(A, B, C))
    return nuda, e, t, c, np.where(con, 2, np.where(grossa, 1, 0)), mosso


MAPPA = {}


def rilievo(lato, U, Z):
    """quanto la faccia sporge o rientra (metri), letto da una mappa fitta fatta una volta sola."""
    n, m, a, b = 780, 990, -4.6, 4.6
    if lato not in MAPPA:
        u, z = np.meshgrid(a + (b - a) * (np.arange(n) + 0.5) / n, SOTTO + (ALTO - SOTTO) * (np.arange(m) + 0.5) / m)
        nuda, e, t, _, tipo, mosso = muro(lato, u, z)
        alto = np.select([tipo == 2, tipo == 1], [0.030, 0.090], 0.054)
        gonfio = np.clip(e / np.select([tipo == 2, tipo == 1], [0.030, 0.052], 0.034), 0, 1) ** 0.55
        pietra = alto * (gonfio - 0.72) + np.select([tipo == 2, tipo == 1], [0.012, 0.030], 0.014) * t
        r = pietra * nuda + (0.014 * mosso + 0.012) * (1 - nuda)
        if lato == TP:                                       # a ponente, passato lo spigolo, il paramento è caduto e resta il pietrame più in dentro
            r -= np.where(tipo == 2, 0, 0.09 * liscio(4.8, 5.3, z) + 0.13 * liscio(6.6, 7.2, z))
        for l, u0, z0, w in BUCHI:
            if l == lato:
                r -= 0.20 * liscio(1.15, 0.8, np.maximum(np.abs(u - u0), np.abs(z - z0)) / w)
        MAPPA[lato] = r.astype(np.float32)
    i = np.clip(((np.asarray(U) - a) / (b - a) * n).astype(int), 0, n - 1)
    j = np.clip(((np.asarray(Z) - SOTTO) / (ALTO - SOTTO) * m).astype(int), 0, m - 1)
    return MAPPA[lato][j, i]


# ---- la massa ----------------------------------------------------------------------------------------------------------------
def mucchio(x, d):
    return roccia.quote(MUCCHIO, np.asarray(x, float), np.asarray(d, float))


def cresta(x, d):
    """la cima dei muri: il parapetto sul filo di tramontana, il ripiano dietro."""
    return np.where(d > 2.88, interp(x, CRESTA), interp(x, RIPIANO))


def campo(p, fine=True):
    """il volume: positivo dentro la pietra."""
    x, y, z = np.arange(-4.5, 4.51, p), np.arange(-4.35, 4.91, p), np.arange(SOTTO - 0.25, ALTO + 0.21, p)
    d = -y
    X, D, Z = x[:, None, None].astype(np.float32), d[None, :, None].astype(np.float32), z[None, None, :].astype(np.float32)
    XX, DD = np.meshgrid(x, d, indexing="ij")
    g = lambda tab: interp(z, tab)[None, None].astype(np.float32)
    ril = lambda lato, u: rilievo(lato, *np.meshgrid(u, z, indexing="ij")).astype(np.float32) if fine else np.zeros((len(u), len(z)), np.float32)
    facce = np.minimum(np.minimum(g(FN) - D + ril(TN, x)[:, None], X - g(FL) + ril(TL, d)[None]), g(FP) - X + ril(TP, d)[None])
    rug = (lambda a, b, k: a * N1(XX / 0.55, DD / 0.55, k) + b * N2(XX / 0.21, DD / 0.21, k)) if fine else (lambda a, b, k: 0 * XX)
    pieno = np.zeros(facce.shape, np.float32)
    if fine:                                                 # il rotto dei muri: a file di pietre, ognuna più avanti o più indietro
        i, j, k = np.nonzero(np.broadcast_to((facce > -0.3) & (Z > 5.6) & (D > -0.2), facce.shape))
        pieno[i, j, k] = 0.10 * N1(x[i] / 0.42, d[j] / 0.42, z[k] / 0.30) + 0.10 * N2(x[i] / 0.19, d[j] / 0.19, z[k] / 0.14) + 0.03 * N3(x[i] / 0.09, d[j] / 0.09, z[k] / 0.07)
    sotto = ((mucchio(XX, DD) + rug(0.20, 0.13, 3.0)).astype(np.float32)[..., None] - Z) * 0.62
    cima = (cresta(XX, DD) + np.where(DD > 2.88, rug(0.02, 0.035, 5.0), rug(0.06, 0.09, 5.0))).astype(np.float32)[..., None] - Z
    # il muro di tramontana: dentro c'è la parete della stanza, che in alto si piega nell'inizio della volta; più su il muro rotto
    imposta = interp(x, IMPOSTA)[:, None, None].astype(np.float32)
    stanza = np.where(Z < imposta, 1.64 - 0.30 * liscio(7.35, 8.25, Z), 1.74 + 0.06 * (Z - 8.3)).astype(np.float32)
    dietro = D - stanza + np.where(Z < imposta, 0.12, 1.0) * pieno
    muro_n = np.minimum(np.minimum(cima, g(BR_L) - X + pieno), dietro)
    # quel che resta dei due fianchi
    fianco_l = np.minimum(np.minimum(cima, -2.78 - X + 0.8 * pieno), D - g(NU_L) + pieno)
    fianco_l = np.minimum(fianco_l, np.where(D < g(FL_FINE) + 0.4 * pieno, X - g(FL) - 0.24 + pieno, 9.0))
    fianco_p = np.minimum(np.minimum(cima, X - np.where(D > 1.95, g(BR_P), 2.38) + 0.8 * pieno), D - g(NU_P) + pieno)
    # la parete sottile con la finestrella
    sottile = np.minimum(np.minimum((interp(x, MURETTO)[:, None, None].astype(np.float32) - Z + pieno), np.minimum(X + 0.6, 2.6 - X)), np.minimum(D - 1.64 + 0.30 * liscio(7.35, 8.25, Z).astype(np.float32), 2.14 - D + 0.8 * pieno))
    su = np.maximum(np.maximum(muro_n, sottile), np.maximum(fianco_l, fianco_p))
    f = np.minimum(np.maximum(sotto, su), facce)
    # i vuoti: finestrella, fessura, buco della stanza di sotto
    XZ = np.meshgrid(x, z, indexing="ij")
    fin = firma(FINESTRA, *XZ).astype(np.float32)[:, None]
    f = np.minimum(f, -np.minimum(fin + 0.35 * pieno, np.minimum(D - 1.2, 2.5 - D)))
    f = np.minimum(f, -np.minimum(np.minimum(0.095 - np.abs(X + 0.71), np.minimum(7.58 - Z, Z - 6.12)), np.minimum(D - 1.0, 2.35 - D)))
    if fine:
        orlo = (firma(BUCO, XX, DD) + 0.09 * N2(XX / 0.25, DD / 0.25, 8.0)).astype(np.float32)[..., None]
        f = np.minimum(f, -np.minimum(orlo + 0.05 * np.clip(6 - Z, 0, 3), Z - 3.2))
    return f, x, y, z


def che_pietra(c, n):
    """il materiale di ogni triangolo dal suo centro c = (x, d, z) e dalla normale."""
    x, d, z = c.T
    m = np.full(len(c), NU, object)
    h = mucchio(x, d)
    piano = np.abs(h - z) < 0.45
    erboso = N1(x / 1.1, d / 1.1, 14.0) + 0.5 * N2(x / 0.35, d / 0.35, 14.0) + 0.9 * liscio(1.0, 2.6, x) - 0.35 * liscio(-1.0, -2.6, d) * liscio(2.2, 1.2, np.abs(x))
    m[piano] = np.where((erboso[piano] > 0.12) & (n[piano, 2] > 0.35), TE, CI)
    alto = cresta(x, d)
    m[(np.abs(alto - z) < 0.30) & (n[:, 2] > 0.45) & (z > 7.6)] = CI
    m[(d > 1.95) & (d < 3.45) & (x > -0.45) & (x < 2.35) & (z > 6.3) & (z < 9.0) & ~((n[:, 2] > 0.6) & (z < 7.1))] = MR
    m[(np.abs(d - 1.5) < 0.30) & (n[:, 1] < -0.25) & (x > -2.80) & (x < 2.42) & (z > 5.9) & (z < interp(x, IMPOSTA) + 0.02)] = IM
    m[(np.abs(x + 0.71) < 0.15) & (z < 7.66) & (z > 6) & (d > 1.64) & (d < 2.7)] = BU
    m[(firma(BUCO, x, d) > -0.24) & (z < h - 0.38)] = BU
    for lato, tab, u, dist, fuori in ((TN, FN, x, interp(z, FN) - d, n[:, 1]), (TL, FL, d, x - interp(z, FL), -n[:, 0]), (TP, FP, d, interp(z, FP) - x, n[:, 0])):
        ok = (dist < 0.27 + 0.12 * ((lato == TP) & (z > 5.0))) & (fuori > 0.28) & (z < np.maximum(h, alto) + 0.1)
        if lato == TL:
            ok &= ((d > interp(z, FL_FINE) - 0.06) | (z < 6.0)) & (d > -1.75)
        if lato == TP:
            ok &= d > -2.3
        if lato == TN:
            ok &= ~((x > interp(z, BR_L)) & (x < interp(z, BR_P)) & (z > 6.45))
        m[ok] = lato
    return m


def massa(p, tris, fine=True):
    f, x, y, z = campo(p, fine)
    v, q = roccia.superficie(f, x[0], y[0], z[0], p, p)
    v, t = roccia.alleggerisci(v, q, tris)
    c, n = v[t].mean(1), roccia.normali(v, t)
    su = (c[:, 2] > SOTTO - 0.1) & (c[:, 1] < 4.25) & (c[:, 2] > cumulo(c[:, 0], -c[:, 1]) - 0.55)
    return v, t[su], c[su] * [1, -1, 1], n[su] * [1, -1, 1]


def torre(bozza):
    v, t, c, n = massa(0.090 if bozza else 0.054, 60000 if bozza else 122000)
    m = che_pietra(c, n)
    pt.posa(v, t, m)
    print("pietre:", {k[len(p_):]: int((m == k).sum()) for k in sorted(set(m))})
    vl, tl, cl, nl = massa(0.14, 8200)
    pt.lontano(vl, tl, che_pietra(cl, nl))
    vu, tu, _, _ = massa(0.28, 1500, False)
    pt.solo_urto(vu, tu)
    caso = random.Random(8)
    k = 0.45 if bozza else 1.0
    qui = lambda q: t[q]
    sud = (c[:, 1] < -1.0) & (c[:, 2] < 6.4) & np.isin(m, (CI, NU))
    print("sassi del crollo:", pt.semina(caso, v, qui(sud), int(1150 * k), 0.09, 0.30, SASSI, 0.02, 0.6))
    print("sassi sul mucchio:", pt.semina(caso, v, qui((c[:, 1] >= -1.0) & (c[:, 2] < 7.2) & np.isin(m, (CI, TE)) & (n[:, 2] > 0.3)), int(330 * k), 0.07, 0.20, SASSI, 0.0, 0.6))
    print("sassi fra l'erba:", pt.semina(caso, v, qui((c[:, 1] < -1.0) & (m == TE)), int(150 * k), 0.07, 0.20, SASSI, -0.05, 0.6))
    rotto = (m == NU) & (c[:, 2] > 6.4)
    print("sassi dei muri rotti:", pt.semina(caso, v, qui(rotto), int(820 * k), 0.08, 0.20, (S1, S2, S2, S3, S4, S4), -0.12, 0.55))
    print("sassi in cima:", pt.semina(caso, v, qui((m == CI) & (c[:, 2] > 7.6)), int(230 * k), 0.06, 0.17, (S1, S2, S3), -0.1, 0.55))
    print("sassi della breccia:", pt.semina(caso, v, qui(m == MR), int(230 * k), 0.06, 0.16, (S4, S4, S2), -0.22, 0.55))


# ---- le piante sul muro ------------------------------------------------------------------------------------------------------
def sul_muro(lato, u, z, du, dz, fuori):
    """un punto a du metri di lato e dz in alto dal ciuffo, sporgente di `fuori`."""
    u, z = u + du, z + dz
    if lato == TN:
        return (u, -float(interp(z, FN)) - fuori, z)
    return (float(interp(z, FL)) - fuori, -u, z) if lato == TL else (float(interp(z, FP)) + fuori, -u, z)


def ciuffo_muro(caso, lato, u, z, r, secco, foglie):
    """una pianta che esce dal giunto: massa scura e foglie (o rametti secchi) che ricadono."""
    n, giri = 8, []
    la, giu, r = caso.uniform(0.65, 1.25), caso.uniform(0.9, 1.6), r * 0.92
    verdi = caso.choice(((VF, VF, VO), (VI, VF, VF), (VF, VO, SE), (VI, VF, SM)))
    P = lambda du, dz, o: sul_muro(lato, u, z, du, dz, o)
    for f, o in ((0.95, -0.05), (0.78, 0.26), (0.40, 0.44)):
        giri += [P(la * r * f * caso.uniform(0.6, 1.1) * math.cos(2 * math.pi * i / n), r * f * caso.uniform(0.6, 1.05) * (giu if i > n / 2 else 0.8) * math.sin(2 * math.pi * i / n) - 0.14 * r * (o > 0), r * o) for i in range(n)]
    if not secco:
        F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [list(range(2 * n, 3 * n))]
        kit.add(VI, giri, F if lato != TL else [q[::-1] for q in F])
    for _ in range(foglie):
        a, q = caso.uniform(0, 6.3), math.sqrt(caso.random()) * 1.12
        pu, pz, o = la * r * q * math.cos(a), r * q * math.sin(a) * (giu if math.sin(a) < 0 else 0.8) - 0.1 * r, r * 0.50 * (1 - 0.75 * q * q) + 0.015
        if secco:                                            # rametti che pendono
            l, w = r * caso.uniform(0.5, 1.5), 0.007 + 0.010 * r
            p = [(pu - w, pz, o), (pu + w, pz, o), (pu + l * caso.uniform(-0.35, 0.35), pz - l * caso.uniform(0.1, 1.1), max(0.02, o * caso.uniform(0.2, 1.1)))]
            kit.add(caso.choice((SM, SM, SE, SE, VF)), [P(*s) for s in p], [[0, 1, 2], [2, 1, 0]])
            continue
        l, b, e = caso.uniform(0.045, 0.080) * (0.75 + 1.2 * r), caso.uniform(0, 6.3), caso.uniform(-0.2, 0.8)
        p = [(pu + l * (1.25 * i * math.cos(b) - j * math.sin(b)), pz + l * (1.25 * i * math.sin(b) + j * math.cos(b)), o + l * e * i) for i, j in ((1.2, 0), (0, 0.55), (-0.9, 0), (0, -0.55))]
        kit.add(caso.choice(verdi), [P(*s) for s in p], [[0, 1, 2, 3], [3, 2, 1, 0]])


def verde(m, bozza):
    caso, k = random.Random(21), 0.4 if bozza else 1.0
    for lato, u, z, r, secco in CIUFFI:
        ciuffo_muro(caso, lato, u, z, r, secco, int((26 + 230 * r) * k))
    # il fico che esce dal buco
    for x, d, z, r, h, s in ((-0.95, 0.15, 4.6, 0.72, 1.75, 1), (-1.35, 0.42, 4.9, 0.45, 1.65, 2), (-0.62, -0.15, 4.8, 0.42, 1.35, 3)):
        tc.cespo(m, x, d, r, h, s, int(300 * k * r * h), z0=z, scuro=VF, chiaro=VO)
    # l'erba secca sul mucchio, nella breccia e in cima ai muri
    for _ in range(int(900 * k)):
        x, d = caso.uniform(-3.5, 3.4), caso.uniform(-3.8, 3.4)
        z = float(mucchio(x, d))
        if float(firma(BUCO, np.array(x), np.array(d))) > -0.1 or not float(interp(z, FL)) + 0.15 < x < float(interp(z, FP)) - 0.15:
            continue
        if (d > 1.45 and not (0.1 < x < 2.0 and d > 2.2)) or abs(x) > 2.9 and d > 0.6:
            continue
        if float(N1(x / 1.1, d / 1.1, 14.0)) + 0.9 * float(liscio(1.0, 2.6, x)) < -0.05 and caso.random() < 0.72:
            continue
        pt.ciuffo(caso, caso.choice((SE, SE, SE, SM, VO)), x, -d, z - 0.02, caso.uniform(0.16, 0.42), 0.42, 7)
    for _ in range(int(420 * k)):                           # e ai piedi del crollo, fra le pietre
        x, d = caso.gauss(0, 2.3), -3.2 - abs(caso.gauss(0, 1.5))
        z = max(suolo(x, d), float(mucchio(x, d)) if abs(x) < 3.9 and d > -4.4 else -9)
        pt.ciuffo(caso, caso.choice((SE, SE, SE, SM, VO)), x, -d, z - 0.03, caso.uniform(0.20, 0.50), 0.45, 6)
    for _ in range(int(150 * k)):
        x, d = caso.uniform(-3.6, 3.3), caso.uniform(1.9, 2.8)
        if -0.3 < x < 2.3:
            continue
        pt.ciuffo(caso, caso.choice((SE, SE, VO)), x, -d, float(interp(x, RIPIANO)) - 0.02, caso.uniform(0.10, 0.26), 0.35, 6)


# ---- il terreno --------------------------------------------------------------------------------------------------------------
VIA = [(0.6, 5.3), (4.6, 6.3), (9.0, 7.0), (16.0, 8.6), (24.0, 9.6), (33.0, 11.4), (42.0, 11.6), (52.0, 13.4), (60.0, 13.5), (67.0, 14.1)]        # il sentiero dalla sterrata alla torre
ALTRI = [[(1.0, 5.6), (-3.2, 5.4), (-5.6, 3.6), (-6.0, 0.4)], [(7.0, 6.6), (8.4, 2.0), (8.6, -4.0)]]


def cumulo(x, d):
    x, d = np.asarray(x, float), np.asarray(d, float)
    return roccia.quote(ATTORNO, x, d) * liscio(14.0, 7.5, np.hypot(x, d + 1.0))


def bordo(x, d):
    """metri dal bordo del terreno del modello: positivi dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    return np.maximum(15.2 - np.hypot(x, d) + 0.9 * N1(x / 4.0, d / 4.0, 71.0), 2.1 - distanza([VIA], x, d, False))


def scoglio(x, d):
    """la roccia nuda: sul ciglio a levante e a mezzogiorno, a chiazze altrove. Positiva dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    ciglio = liscio(-5.8, -8.5, x) * 1.05 + 0.75 * liscio(-7.0, -11.0, d)
    s = 1.0 * N1(x / 2.2, d / 1.8, 41.0) + 0.45 * N2(x / 0.9, d / 0.8, 42.0) - 0.50 + ciglio - 0.55 * liscio(8.5, 5.5, np.hypot(x, d))
    return np.where((np.abs(x) < 4.6) & (d > -3.6) & (d < 4.9), -1.0, s) - 1.2 * liscio(1.6, 0.6, distanza([VIA], x, d, False))


def verdi(x, d):
    return N1(x / 2.6, d / 2.6, 61.0) + 0.35 * N2(x / 1.1, d / 1.1, 61.0) - 0.34


def terra(x, d):
    x, d = np.asarray(x, float), np.asarray(d, float)
    s = np.maximum(np.maximum(1.9 - np.hypot(x - 0.6, d - 5.6), 0.95 - distanza([VIA], x, d, False)), 0.45 - distanza(ALTRI, x, d, False))
    s = np.maximum(s, 0.9 - np.hypot((x - 0.2) / 2.4, (d + 4.6) / 0.9))                        # la terra smossa ai piedi del crollo
    return s + 0.50 * N1(x / 1.6, d / 1.6, 21.0) + 0.16 * N2(x / 0.8, d / 0.8, 21.0) - 0.1


def quota(x, d):
    x, d = np.asarray(x, float), np.asarray(d, float)
    h = np.vectorize(ter, otypes=[float])(x, d) + 0.05 + cumulo(x, d) + 0.06 * np.abs(N1(x / 2.3, d / 2.3, 2.0)) + 0.03 * N2(x / 0.8, d / 0.8, 3.0)
    s = scoglio(x, d)
    denti = (1 - np.abs(N1(x / 1.3, d / 1.0, 51.0))) ** 2 * 0.40 + 0.12 * (1 - np.abs(N2(x / 0.75, d / 0.65, 52.0))) ** 2 - 0.16
    h = h + denti * liscio(-0.05, 0.40, s)
    return h - 0.40 * liscio(1.3, 0.0, bordo(x, d))


def suolo(x, d):
    return max(ter(x, d), float(quota(x, d))) if float(bordo(x, d)) > 0.9 else ter(x, d)


def prato(bozza):
    p = 0.34
    X, D = np.meshgrid(np.arange(-16.3, 69.0, p), np.arange(-16.3, 16.6, p), indexing="ij")
    Z, B = quota(X, D), bordo(X, D)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    nx, nd = X.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(nd - 1), indexing="ij"))
    a, b, c, e = i * nd + j, (i + 1) * nd + j, (i + 1) * nd + j + 1, i * nd + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    q, k = v[t], B.reshape(-1)[t]
    dentro = (np.abs(q[:, :, 0]) < 3.55).all(1) & (-q[:, :, 1] < 3.5).all(1) & (-q[:, :, 1] > -2.2).all(1)
    t = t[(k.min(1) > 0.0) & ~dentro]
    vu, tu = roccia.alleggerisci(v, t, 1900)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 9000 if bozza else 12500)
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
    return not (abs(x) < 4.2 + k and -4.2 - k < d < 4.2 + k) and float(bordo(x, d)) > 1.0


def campagna(m, sol, bozza):
    caso, k = random.Random(12), 0.4 if bozza else 1.0
    # il ciglio a levante e a mezzogiorno: scogli grossi sull'orlo e giù per il pendio
    for i in range(52):
        g, r = caso.uniform(-172, -50) if i % 4 else caso.uniform(150, 188), caso.uniform(8.2, 21.0)
        x, d = r * math.sin(math.radians(g)), r * math.cos(math.radians(g))
        a = caso.uniform(0.6, 1.25) * (1.0 + 0.6 * liscio(11, 17, r))
        z = (suolo(x, d) if r < 13.5 else ter(x, d)) - 0.12 * a
        h = caso.uniform(0.40, 0.85)
        tc.masso(RO if caso.random() < 0.75 else R2, x, d, z, a, 500 + i, h)
        tc.solo_urto(lambda: tc.masso(RO, x, d, z, a, 500 + i, h, m=5))
    for i in range(int(260 * k)):                            # la roccia bianca che affiora a denti
        x, d = caso.uniform(-14.5, 14), caso.uniform(-14.5, 14)
        s = float(scoglio(x, d))
        if libero(x, d, 0.6) and s > -0.25 and float(terra(x, d)) < 0.1:
            a = 0.14 + 0.52 * caso.random() ** 2
            tc.masso(RO if caso.random() < 0.75 else R2, x, d, suolo(x, d) - 0.12 * a, a, 700 + i, caso.uniform(0.4, 0.95), m=7)
    # le pietre rotolate giù dal crollo, e quelle sparse
    for _ in range(int(420 * k)):
        x, d = caso.gauss(0.2, 2.6), -3.6 - abs(caso.gauss(0, 2.3))
        if float(bordo(x, d)) > 1:
            r = 0.06 + 0.22 * caso.random() ** 1.9
            pt.sasso(caso, x, -d, suolo(x, d) + 0.02, r, caso.choice(SASSI))
    for _ in range(int(430 * k)):
        g, r = caso.uniform(-180, 180), 4.3 + 10.0 * caso.random() ** 0.75
        x, d = r * math.sin(math.radians(g)), r * math.cos(math.radians(g))
        if libero(x, d, 0.15):
            pt.sasso(caso, x, -d, suolo(x, d) + 0.012, 0.04 + 0.20 * caso.random() ** 2.4, caso.choice((S1, S1, RO, S2, S3)), 0.8)
    # l'erba al piede dei muri: verde a tramontana e a ponente
    for _ in range(int(560 * k)):
        s, w = caso.uniform(-4.2, 4.2), 0.08 + 0.75 * caso.random() ** 1.6
        lato = caso.choice((0, 0, 1, 2, 2))
        if lato and s < (-1.0 if lato == 1 else -1.6):
            continue
        x, d = ((s, 0), (0, s), (0, s))[lato]
        x, d = (x, float(interp(float(cumulo(s, 4.1)), FN)) + w) if lato == 0 else (float(interp(float(cumulo(-4.1, s)), FL)) - w, d) if lato == 1 else (float(interp(float(cumulo(4.0, s)), FP)) + w, d)
        pt.ciuffo(caso, caso.choice((VF, VF, VO, SE, SE) if lato != 1 else (SE, SE, SM, VO)), x, -d, suolo(x, d) - 0.03, caso.uniform(0.18, 0.55), 0.4, 8)
    for i, (x, d, a, h) in enumerate(((0.9, 4.45, 0.45, 0.42), (1.7, 4.4, 0.50, 0.38), (-0.4, 4.45, 0.35, 0.30), (2.6, 4.4, 0.35, 0.34), (4.45, 2.2, 0.45, 0.42), (4.5, 1.2, 0.55, 0.5), (4.45, 0.3, 0.5, 0.42), (4.35, -2.4, 0.6, 0.5), (-4.6, 3.4, 0.4, 0.35), (-4.45, 1.0, 0.35, 0.25))):
        tc.cespo(m, x, d, a, h, 60 + i, int(420 * a * k), z0=suolo(x, d) - 0.04, scuro=VF, chiaro=caso.choice((VO, SE)))
    # la macchia bassa, e i cespugli scuri verso il ciglio
    for i, (x, d, a, h) in enumerate(((-9.6, -3.2, 1.0, 0.75), (-8.4, 5.2, 0.8, 0.55), (-10.8, 1.4, 1.1, 0.8), (-6.8, -8.2, 1.2, 0.9), (-2.5, -11.6, 1.1, 0.8), (4.8, -11.2, 0.9, 0.65), (9.4, -8.0, 1.0, 0.7), (11.6, -2.4, 0.8, 0.55), (10.8, 3.4, 0.7, 0.5), (3.6, 11.6, 0.9, 0.6), (-4.6, 10.8, 0.8, 0.55), (8.2, 11.4, 0.7, 0.5))):
        tc.cespo(m, x, d, a, h, 90 + i, int(230 * a * k), z0=suolo(x, d) - 0.05)
    for _ in range(int(3700 * k)):                          # l'erba secca, alta, dappertutto
        x, d = caso.uniform(-14.8, 14.8), caso.uniform(-14.8, 14.8)
        if libero(x, d, 0.35) and float(terra(x, d)) < -0.05 and (float(scoglio(x, d)) < 0.0 or caso.random() < 0.2):
            pt.ciuffo(caso, caso.choice((SE, SE, SE, SE, VO, SM)), x, -d, suolo(x, d), caso.uniform(0.24, 0.70), 0.55, 6)
    for i in range(int(260 * k)):                           # l'erba ai lati del sentiero, fuori dal cerchio
        j = caso.randrange(2, len(VIA) - 1)
        t, s = caso.random(), caso.choice((-1, 1)) * caso.uniform(1.15, 1.9)
        (x0, y0), (x1, y1) = VIA[j], VIA[j + 1]
        l = math.hypot(x1 - x0, y1 - y0)
        x, d = x0 + (x1 - x0) * t - (y1 - y0) / l * s, y0 + (y1 - y0) * t + (x1 - x0) / l * s
        pt.ciuffo(caso, caso.choice((SE, SE, VO)), x, -d, suolo(x, d), caso.uniform(0.16, 0.42), 0.5, 6)


# ---- la pittura --------------------------------------------------------------------------------------------------------------
# colori di ogni lato: intonaco in basso, intonaco in alto, pietrame, conci
TINTE = {TN: ((0.675, 0.655, 0.625), (0.715, 0.635, 0.565), (0.665, 0.62, 0.56), (0.655, 0.63, 0.585)),
         TL: ((0.735, 0.71, 0.67), (0.68, 0.665, 0.635), (0.70, 0.66, 0.60), (0.665, 0.645, 0.61)),
         TP: ((0.615, 0.585, 0.535), (0.675, 0.605, 0.515), (0.715, 0.625, 0.495), (0.69, 0.62, 0.49))}


def dipingi(nome, w=1024, h=1024):
    """la faccia del muro stesa: intonaco consumato, pietre, conci, giunti, muffe e colature ai posti dei prospetti."""
    a0, a1 = LATI[nome]
    U, Z = np.meshgrid(a0 + (a1 - a0) * (np.arange(w) + 0.5) / w, Z0 + (Z1 - Z0) * (np.arange(h) + 0.5) / h)
    k = 20.0 * TELE.index(nome)
    f = lambda N, l, lz=None, o=0.0: N(U / l + o + k, 3.0 + k, Z / (lz or l) + o)
    nuda, e, tono, tinta, tipo, mosso = muro(nome, U, Z)
    basso, alto, pietra, concio = (np.array(q) for q in TINTE[nome])
    q = liscio(2.2, 4.4, Z + 0.9 * f(N1, 1.2, 0.8, 2.0))[..., None]
    t = basso * (1 - q) + alto * q
    ocra = liscio(0.10, 0.6, f(N1, 0.50, 0.30, 11.0) + 0.45 * f(N2, 0.16, 0.10, 11.0))[..., None] * (0.34 if nome != TL else 0.16)
    t = t * (1 - ocra) + np.array((0.72, 0.53, 0.40)) * ocra
    bianco = liscio(0.10, 0.6, f(N3, 0.62, 0.50, 13.0) + 0.45 * f(N1, 0.18, 0.13, 13.0))[..., None] * 0.45
    t = t * (1 - bianco) + np.array((0.80, 0.785, 0.75)) * bianco
    luce = 1 + 0.075 * f(N2, 0.11, 0.075, 5.0) + 0.085 * f(N3, 0.045, 0.036, 6.0) + 0.05 * f(N1, 0.024, 0.022, 7.0)
    luce -= 0.42 * liscio(0.50, 0.78, f(N1, 0.050, 0.045, 15.0)) * (0.35 + 0.65 * liscio(-0.2, 0.4, f(N3, 0.9, 0.7, 15.0))) + 0.18 * liscio(0.45, 0.75, f(N2, 0.10, 0.04, 16.0))      # i puntini neri di muffa
    luce += 0.10 * liscio(0.55, 0.85, f(N3, 0.055, 0.045, 17.0))
    luce -= 0.07 * liscio(0.014, 0.003, e) * liscio(0.0, 0.5, mosso)                       # le pietre che si indovinano sotto
    t = t * luce[..., None]
    con = (tipo == 2)[..., None]
    base = np.where(con, concio, pietra)
    s = base * (1 + np.where(tipo == 2, 0.10, 0.16) * tono + 0.07 * f(N2, 0.07, 0.05, 21.0) + 0.10 * f(N3, 0.032, 0.028, 22.0))[..., None]
    calda = 0.45 + 0.55 * tinta
    s = s * (1 + np.stack([0.040 * calda, 0.004 * calda, -0.060 * calda], -1))
    rossa = ((tinta > 0.72) & (tipo < 2))[..., None] * 0.34
    s = s * (1 - rossa) + np.array((0.72, 0.50, 0.37)) * rossa
    lichene = liscio(0.25, 0.65, f(N1, 0.09, 0.07, 23.0) + 0.5 * f(N3, 0.4, 0.3, 24.0))[..., None] * 0.36
    s = s * (1 - lichene) + np.array((0.45, 0.44, 0.41)) * lichene
    largo = np.select([tipo == 2, tipo == 1], [0.013, 0.026], 0.016)
    orlo = np.clip(e / largo + 0.30 * f(N2, 0.05, 0.05, 25.0), 0, 1)
    fondo = np.where(tipo == 2, 0.52, 0.36) + 0.36 * liscio(-0.10, 0.40, f(N3, 0.33, 0.18, 27.0) + 0.5 * f(N2, 0.10, 0.07, 27.0))      # qualche giunto è scavato e nero, qualcuno pieno
    s = s * (fondo + (1 - fondo) * orlo ** 0.7)[..., None] * (1 - 0.12 * (1 - orlo)[..., None] * np.array((0.0, 0.35, 0.9)))
    s = s * (1 - 0.20 * liscio(0.50, 0.82, f(N1, 0.045, 0.030, 28.0)) + 0.07 * liscio(0.4, 0.8, f(N2, 0.06, 0.045, 28.0)))[..., None]
    dz = np.gradient(np.clip(e / (largo * 2.2), 0, 1), axis=0) * h / (Z1 - Z0) * 0.02
    s = s * np.clip(1 - 0.30 * dz, 0.72, 1.16)[..., None]                                     # chiare sopra, in ombra sotto
    malta = (liscio(0.018, 0.0, e) * liscio(-0.10, 0.35, f(N1, 0.6, 0.4, 26.0)) * 0.70)[..., None]
    s = s * (1 - malta) + np.array((0.70, 0.56, 0.44)) * malta * np.where(con, 0, 1) + base * 0.94 * malta * np.where(con, 1, 0)
    n = nuda[..., None]
    t = t * (1 - n) + s * n
    t = t * (1 - 0.30 * (4 * nuda * (1 - nuda)))[..., None]                                   # l'ombra dove l'intonaco finisce
    for l, u0, z0, r in BUCHI:
        if l == nome:
            t = t * (1 - 0.86 * liscio(1.15, 0.85, np.maximum(np.abs(U - u0), np.abs(Z - z0)) / r + 0.25 * mosso))[..., None]
    if nome == TN:                                            # muffa nera sullo spigolo di levante e ai due angoli bassi, colature sotto la breccia
        muffa = liscio(-3.1, -3.6, U) * liscio(4.6, 3.6, Z) + liscio(3.0, 3.5, U) * liscio(4.6, 3.6, Z)
        cola = liscio(0.0, 0.6, f(N1, 0.20, 3.5, 33.0) + 0.5 * f(N2, 0.08, 1.6, 33.0)) * liscio(-0.3, 0.2, U) * liscio(2.6, 2.1, U) * liscio(3.4, 4.4, Z) * liscio(6.1, 5.6, Z)
    elif nome == TL:
        muffa = 0.55 * liscio(2.0, 1.0, Z)
        cola = liscio(0.0, 0.6, f(N1, 0.20, 3.5, 33.0) + 0.5 * f(N2, 0.08, 1.6, 33.0)) * liscio(2.0, 2.6, U) * liscio(1.0, 2.2, Z) * liscio(5.4, 4.6, Z)
    else:
        muffa = 0.32 * liscio(4.6, 3.4, Z)
        cola = 0.8 * liscio(0.05, 0.6, f(N1, 0.18, 3.0, 33.0) + 0.5 * f(N2, 0.08, 1.6, 33.0)) * liscio(4.8, 4.2, Z)
    t = t * (1 - 0.50 * muffa * liscio(0.05, 0.55, f(N1, 0.16, 0.20, 35.0) + 0.5 * f(N2, 0.06, 0.07, 36.0)))[..., None]
    t = t * (1 - 0.13 * cola)[..., None]
    terra_ = np.interp(U, [-4.3, -3, -2, -1, 0, 4.3], [-0.05, 0.3, 0.5, 0.72, 0.9, 0.9]) if nome == TN else np.interp(U, [-1.4, 0, 1, 2, 4.3], [1.7, 0.8, 0.2, 0, -0.05]) if nome == TL else np.interp(U, [-2, 0, 1, 2, 3, 4], [3.0, 2.6, 2.25, 1.7, 1.2, 0.8])
    piede = liscio(0.75, 0.05, Z - terra_ + 0.35 * mosso)[..., None]
    t = t * (1 - 0.42 * piede) + np.array((0.40, 0.42, 0.30) if nome != TL else (0.52, 0.45, 0.34)) * 0.42 * piede
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def dipingi_stanza(w=768, h=384):
    """la parete della stanza: intonaco macchiato, i conci dell'arco sopra la finestrella, le pietre che affiorano verso levante."""
    x0, x1, z0, z1 = PARETE
    U, Z = np.meshgrid(x0 + (x1 - x0) * (np.arange(w) + 0.5) / w, z0 + (z1 - z0) * (np.arange(h) + 0.5) / h)
    f = lambda N, l, lz=None, o=0.0: N(U / l + o + 70, 9.0, Z / (lz or l) + o)
    mosso = 0.55 * f(N1, 0.5, 0.35) + 0.45 * f(N2, 0.18, 0.14, 3.0)
    t = np.ones(U.shape + (3,)) * np.array((0.735, 0.675, 0.585))
    chiaro = liscio(0.0, 0.6, f(N3, 0.7, 0.35, 5.0) + 0.4 * mosso)[..., None] * 0.5
    t = t * (1 - chiaro) + np.array((0.80, 0.765, 0.69)) * chiaro
    ocra = liscio(0.15, 0.7, f(N1, 0.42, 0.30, 8.0) + 0.4 * f(N2, 0.12, 0.10, 8.0) + 0.5 * liscio(7.0, 6.2, Z))[..., None] * 0.5
    t = t * (1 - ocra) + np.array((0.70, 0.545, 0.40)) * ocra
    luce = 1 + 0.06 * f(N2, 0.10, 0.08, 5.0) + 0.07 * f(N3, 0.045, 0.036, 6.0) - 0.34 * liscio(0.50, 0.80, f(N1, 0.050, 0.045, 15.0)) - 0.18 * liscio(0.45, 0.8, f(N2, 0.12, 0.05, 16.0))
    luce -= 0.13 * liscio(7.42, 7.56, Z + 0.03 * mosso)                                       # la fascia più scura dove comincia la volta
    luce -= 0.28 * liscio(0.022, 0.006, np.abs(Z - 7.47 - 0.015 * mosso)) * liscio(-0.4, 0.2, f(N1, 0.8, 3.0, 9.0))
    e, a, _ = CONCI[TN](U * 0.7, Z)                                                           # i corsi dei blocchi, che si indovinano
    luce = luce * (1 + 0.035 * a) - 0.16 * liscio(0.016, 0.004, e) * liscio(-0.1, 0.4, f(N2, 0.5, 0.4, 10.0))
    cola = liscio(0.05, 0.6, f(N1, 0.13, 2.5, 33.0) + 0.5 * f(N2, 0.05, 1.2, 33.0)) * liscio(6.3, 7.4, Z)
    t = t * (luce - 0.17 * cola)[..., None]
    # le pietre: a levante in basso, e l'arco
    e, a, c = PICCOLE(U + 0.03 * f(N2, 0.15, 0.11, 1.0) + 90, Z + 0.02 * f(N1, 0.16, 0.14, 2.0))
    s = np.array((0.695, 0.61, 0.50)) * (1 + 0.16 * a + 0.09 * f(N3, 0.035, 0.03, 22.0))[..., None] * (1 + np.stack([0.05 * c, 0 * c, -0.07 * c], -1)) * (0.45 + 0.55 * np.clip(e / 0.015, 0, 1) ** 0.7)[..., None]
    n = liscio(-0.06, 0.08, 0.55 - np.hypot((U + 1.75) / 1.25, (Z - 6.35) / 0.95) + 0.42 * mosso)[..., None]
    t = t * (1 - n) + s * n
    q = -firma(FINESTRA, U, Z)
    ang = np.degrees(np.arctan2(Z - 6.55, U - 0.98))
    arco = liscio(0.20, 0.17, q + 0.03 * mosso) * liscio(0.0, 0.02, q) * liscio(6.86, 6.95, Z)
    k = ang / 11.0 + 0.12 * mosso
    s = np.array((0.70, 0.61, 0.485)) * (1 + 0.13 * np.sin(np.floor(k) * 7.3))[..., None] * (0.50 + 0.50 * liscio(0.03, 0.12, np.minimum(k % 1, 1 - k % 1)))[..., None]
    t = t * (1 - arco[..., None]) + s * arco[..., None]
    t = t * (1 - 0.22 * liscio(0.30, 0.02, q) * liscio(7.0, 6.7, Z))[..., None]
    return roccia.immagine(IM, t, os.path.join(kit.HERE, "textures"))


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 2210, {TE: r(0.16, 0.06, 256), S1: r(0.12, 0.05), S2: r(0.13, 0.05), S3: r(0.14, 0.05), S4: r(0.14, 0.05), ER: r(0.18, 0.07, 256), EV: r(0.20, 0.07, 256), PA: r(0.10, 0.04, 256), RO: r(0.17, 0.09, 256),
                                             R2: r(0.18, 0.10, 256), VI: r(0.20, 0.05), VF: r(0.18, 0.0), VO: r(0.15, 0.0), SE: r(0.10, 0.0), SM: r(0.12, 0.0)})
    for n, corsi, riga, seme, fuga, var in ((CI, 11, 7, 51, 0.36, 0.17), (NU, 12, 7, 52, 0.38, 0.17), (MR, 13, 7, 53, 0.42, 0.20), (BU, 11, 7, 55, 0.45, 0.14)):
        img[n] = pt.texture(n, 256, corsi, riga, seme, fuga, var)
    if "bozza" in sys.argv and all(os.path.exists(os.path.join(kit.HERE, "textures", n + ".png")) for n in TELE + (IM,)) and "dipingi" not in sys.argv:
        import bpy
        return {**img, **{n: bpy.data.images.load(os.path.join(kit.HERE, "textures", n + ".png"), check_existing=True) for n in TELE + (IM,)}}
    for n in TELE:
        img[n] = dipingi(n)
    img[IM] = dipingi_stanza()
    return img


def avvolgi(ob):
    """le tre tele tornano al loro posto sui muri: u = metri lungo il muro, v = quota."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    for p in me.polygons:
        k = nomi[p.material_index]
        if k in LATI:
            a0, a1 = LATI[k]
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                u = q.x if k == TN else -q.y
                uv[l].uv = (min(max((u - a0) / (a1 - a0), 0.001), 0.999), min(max((q.z - Z0) / (Z1 - Z0), 0.001), 0.999))
        elif k == IM:
            for l in p.loop_indices:
                q = me.vertices[me.loops[l].vertex_index].co
                uv[l].uv = (min(max((q.x - PARETE[0]) / (PARETE[1] - PARETE[0]), 0.001), 0.999), min(max((q.z - PARETE[2]) / (PARETE[3] - PARETE[2]), 0.001), 0.999))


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
    ob["lod1_min"], ob["lod1_via"] = 0.55, ",".join(TELE + (CI, NU, MR, IM, BU, TE, SE, SM, VO, S1, S2, S3, S4))
    ob["lod1_fermi"] = ",".join((ER, EV, PA, RO, R2, VI, VF))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
