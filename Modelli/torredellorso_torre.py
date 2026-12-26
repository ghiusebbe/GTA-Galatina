"""
Torre dell'Orso (Melendugno): la torre costiera quadrata sul promontorio a nord della spiaggia, mezza crollata. Manca tutto l'angolo a ponente: in basso
resta il parapetto di blocchi consumati, sopra si vede la stanza con la volta a padiglione, tagliata a metà, e la finestra aperta sul cielo.

    blender -b Modelli/torredellorso_torre.blend --python Modelli/torredellorso_torre.py [-- bozza]
    blender -b Modelli/torredellorso_torre.blend --python Tools/blender_landmark.py -- esporta

Pianta, scarpa, rotture, volta, finestra e caditoie sono lette su cinque foto da terra risolte insieme (misure.json); la massa è scolpita a cubetti.
Fonti e stime: Tools/sorgenti/torredellorso_torre/LEGGIMI.md.
Coordinate: x a destra di chi guarda la rottura, d verso chi guarda, z dal piazzale; 0 = centro della torre. In Blender y = -d.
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
from roccia import distanza, liscio  # noqa: E402

ID = "torredellorso_torre"
p_ = "orso_"
CU, LI, LG, SA, SC, NU, IN, IM, CI, IT = (p_ + s for s in ("cuscini", "conci", "conci_grigi", "salmastro", "scuro", "nucleo", "volta", "intonaco", "cima", "nicchia"))
S1, S2, S3, LA, CO, ER, TE, RO, VI, VF, SE, FE, FM, FB, GL, FN, ZN = (p_ + s for s in ("sasso_chiaro", "sasso", "sasso_scuro", "lastricato", "cordolo", "erba", "terra", "scoglio", "foglie_scure", "foglie", "secco", "ferro", "cartello", "scritta", "globo", "ferro_nero", "zincato"))
kit.COLORS.update({CU: (0.86, 0.765, 0.615), LI: (0.835, 0.755, 0.62), LG: (0.70, 0.65, 0.555), SA: (0.815, 0.74, 0.605), SC: (0.565, 0.52, 0.44), NU: (0.82, 0.725, 0.575), IN: (0.71, 0.575, 0.415), IM: (0.695, 0.565, 0.425), CI: (0.60, 0.545, 0.45),
                   IT: (0.80, 0.68, 0.52), S1: (0.86, 0.775, 0.63), S2: (0.80, 0.705, 0.555), S3: (0.68, 0.61, 0.495), LA: (0.745, 0.72, 0.665), CO: (0.83, 0.81, 0.76), ER: (0.42, 0.435, 0.225), TE: (0.70, 0.60, 0.455), RO: (0.71, 0.655, 0.545),
                   VI: (0.25, 0.32, 0.14), VF: (0.37, 0.48, 0.20), SE: (0.60, 0.50, 0.32), FE: (0.22, 0.30, 0.42), FM: (0.33, 0.175, 0.10), FB: (0.86, 0.85, 0.80), GL: (0.88, 0.87, 0.82), FN: (0.16, 0.16, 0.17), ZN: (0.60, 0.62, 0.64)})
GIRO = 2.8                                                  # ogni quanto si ripete il disegno dei blocchi: otto corsi da 35 cm
kit.TILE.update({k: GIRO for k in (CU, LI, LG, SA, SC, IN, NU)})
kit.TILE.update({FN: 1.0, ZN: 1.0, IM: 3.0, CI: 2.0, IT: 1.6, S1: 1.5, S2: 1.5, S3: 1.5, LA: 2.0, CO: 1.5, ER: 4.0, TE: 4.0, RO: 3.0, VI: 1.0, VF: 1.0, SE: 1.0, FE: 1.0, FM: 1.0, FB: 1.0, GL: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (CU, LI, LG, SA, SC, NU, IN, IM, CI, IT, LA, ER, TE, RO)
SASSI = (S1, S1, S2, S2, S2, S3)

HX, HD, SCARPA = 5.61, 5.53, 0.0907                         # mezza base, e quanto rientra il muro per ogni metro
SOTTO = -0.9
SX, SD, SC_X, PIANO = 2.65, 2.55, -0.15, 5.2                # la stanza: mezze misure, centro, pavimento
VOLTA = [(0, 11.15), (0.5, 10.95), (1.0, 10.65), (1.5, 10.3), (2.0, 9.88), (2.3, 9.3), (2.45, 8.75), (2.55, 8.25)]
GRADINI = np.random.default_rng(12).uniform(-1, 1, (64, 64))
N1, N2, N3 = roccia.Rumore(71), roccia.Rumore(72), roccia.Rumore(73)
ter = tc.terreno(ID)

# (x, d, quota) della cima, letti nelle foto
CIMA = [(3.9, -4.5, 11.5), (2.6, -4.5, 11.5), (0.3, -4.5, 11.5), (-1.8, -4.5, 11.45), (-3.5, -4.5, 11.45), (3.2, -3.5, 11.5), (0, -3, 11.7), (-2.5, -3.2, 11.5), (-3.5, -3.2, 11.45),
        (4.68, -4.62, 10.5), (4.35, -4.5, 11.3), (4.55, -3.9, 11.1), (4.6, -3.0, 10.65), (4.6, -1.4, 10.6), (4.6, -0.2, 10.5), (4.6, 0.8, 10.3), (4.6, 1.7, 10.0), (3.9, -1.5, 11.2), (3.8, 0.6, 11.3), (3.2, 1.6, 11.6),
        (0.3, 1.7, 12.1), (1.8, 1.5, 12.15), (2.8, 0.4, 11.9), (1.0, 0, 12.0), (-1.2, 0.5, 11.85), (-2.05, -0.1, 11.45), (-2.5, -1.6, 12.25), (-3.0, -1.3, 12.05), (-3.45, -1.1, 11.7), (-1.0, -1.6, 11.8),
        (-4.3, -3.2, 11.4), (-4.6, -4.4, 11.4), (-4.3, -2.3, 11.3),
        (-4.75, -1.2, 9.0), (-4.45, -1.2, 9.9), (-4.1, -1.2, 10.8), (-3.8, -1.1, 11.3), (-4.7, -0.7, 8.8)]
BASSO = [(-4.6, 0.3, 5.2), (-4.6, 1.3, 5.2), (-4.5, 1.7, 5.55), (-4.4, 2.25, 6.05), (-4.4, 2.9, 6.15), (-4.3, 3.7, 5.95), (-4.0, 4.3, 5.95), (-3, 4.3, 6.0), (-1.9, 4.3, 6.0), (-0.75, 4.3, 6.05), (-0.5, 4.3, 5.68), (0.4, 4.3, 5.68), (0.85, 4.3, 5.55), (2.0, 4.3, 5.7),
         (2.7, 4.3, 5.9), (3.7, 4.3, 5.8), (4.7, 4.7, 5.45), (4.9, 3.8, 5.6), (0, 0, 5.2), (-2, 0, 5.2), (2, 0, 5.2), (0, 2.2, 5.22), (-2.2, 2.2, 5.3), (-3.3, 1.5, 5.25), (-3.4, 0.4, 5.2), (-1, 3.0, 5.75), (-3, 3.0, 5.8), (2, 2.2, 5.2), (0.3, 3.2, 5.45)]
# il bordo rotto in pianta: (x, d), tre quote; di qua resta il muro
ROTTO = {5.0: [(-5.6, -0.35), (-2.95, -0.55), (-2.6, -0.95), (-2.2, -1.1), (-1.8, -0.9), (-1.4, 0.0), (-1.1, 0.45), (-0.35, 0.6), (0.1, 1.0), (0.4, 1.8), (0.75, 2.35), (1.05, 2.6), (1.25, 3.3), (2.4, 3.6), (2.6, 4.6), (5.6, 4.9)],
         8.0: [(-5.6, -0.6), (-2.95, -0.62), (-2.6, -0.95), (-2.2, -1.1), (-1.8, -0.9), (-1.4, 0.0), (-1.1, 0.45), (-0.35, 0.6), (0.1, 1.0), (0.4, 1.8), (0.75, 2.35), (1.05, 2.6), (1.25, 3.1), (2.35, 3.15), (2.55, 3.7), (5.6, 2.9)],
         10.0: [(-5.6, -0.9), (-2.95, -0.9), (-2.6, -1.05), (-2.2, -1.1), (-1.8, -0.9), (-1.4, 0.1), (-1.1, 0.5), (-0.35, 0.6), (0.1, 1.0), (0.4, 1.8), (0.75, 2.3), (1.05, 2.5), (1.25, 2.75), (2.35, 2.8), (2.55, 2.95), (5.6, 1.9)],
         12.2: [(-5.6, -1.3), (-2.95, -1.3), (-2.6, -1.4), (-2.2, -0.5), (-1.8, 0.3), (-1.4, 0.75), (-1.1, 0.9), (-0.35, 1.2), (0.1, 1.6), (0.4, 1.8), (0.75, 1.9), (1.05, 1.95), (1.25, 2.0), (2.35, 1.9), (2.55, 1.8), (5.6, 0.9)]}
# lo spigolo fra ponente e tramontana, caduto in alto: quota -> x del bordo sul lato di tramontana (d = -4.5) e verso ponente (d = -2.1)
ANGOLO = [(7.2, -5.6, -6.2), (7.6, -4.90, -5.6), (8.0, -4.72, -5.2), (8.5, -4.55, -5.0), (8.9, -4.42, -4.80), (9.3, -4.25, -4.72), (10, -4.0, -4.60), (10.8, -3.72, -4.45), (12.5, -3.65, -4.40)]
interp = lambda x, tab: np.interp(x, [a for a, _ in tab], [b for _, b in tab])


# ---- il disegno dei blocchi: lo stesso per la forma e per la texture ---------------------------------------------------------
def disegno(seme, larghi=(0.6, 1.4), per_riga=6, alti=0.12):
    rng = np.random.default_rng(seme)
    h = rng.uniform(1 - alti, 1 + alti, 8)
    zz = np.concatenate([[0], np.cumsum(h) / h.sum()]) * GIRO
    righe = []
    for _ in range(8):
        l = rng.uniform(*larghi, per_riga)
        righe.append(np.sort((np.cumsum(l) / l.sum() + rng.uniform()) % 1) * GIRO)
    return zz, np.array(righe), rng.uniform(-1, 1, (8, per_riga)), rng.uniform(-1, 1, (8, per_riga))


DIS = {CU: disegno(5, (0.45, 1.5), 6, 0.2), NU: disegno(11, (0.4, 1.6), 7, 0.25), LI: disegno(6, (0.7, 1.3), 5), SA: disegno(8), IN: disegno(9, (0.8, 1.2), 6)}


def blocco(q, u, z):
    """distanza dal giunto più vicino (m) e i due numeri a caso del blocco."""
    zz, tagli, a, b = q
    u, z = np.asarray(u, float) % GIRO, np.asarray(z, float) % GIRO
    c = np.clip(np.searchsorted(zz, z, side="right") - 1, 0, 7)
    dz = np.minimum(z - zz[c], zz[c + 1] - z)
    t = tagli[c]
    d = np.abs(u[..., None] - t)
    du = np.minimum(d, GIRO - d).min(-1)
    k = (u[..., None] >= t).sum(-1) % t.shape[-1]
    return -0.02 * np.log(np.exp(-dz / 0.02) + np.exp(-du / 0.02)), a[c, k], b[c, k]


def centro(q, u, z):
    """il centro del blocco in cui cade il punto: le chiazze di colore cambiano da pietra a pietra, non in mezzo."""
    zz, tagli, _, _ = q
    u, z = np.asarray(u, float), np.asarray(z, float)
    c = np.clip(np.searchsorted(zz, z % GIRO, side="right") - 1, 0, 7)
    t, w = tagli[c], u % GIRO
    k = (w[..., None] >= t).sum(-1)
    n = t.shape[-1]
    a = np.where(k > 0, np.take_along_axis(t, np.maximum(k - 1, 0)[..., None], -1)[..., 0], t[..., -1] - GIRO)
    b = np.where(k < n, np.take_along_axis(t, np.minimum(k, n - 1)[..., None], -1)[..., 0], t[..., 0] + GIRO)
    return u - w + (a + b) / 2, z - z % GIRO + (zz[c] + zz[c + 1]) / 2


# ---- la pelle dei quattro lati -----------------------------------------------------------------------------------------------
PELLE_NO = [(0.0, -7.0), (0.9, -5.5), (1.8, -3.4), (2.2, -2.2), (2.5, -1.65), (3.0, -1.15), (3.8, -0.1), (5.2, -0.1), (12, -0.1)]      # quota -> fin dove (d) la faccia è ancora liscia


def lato_no(d, z):
    """ponente (dove sta il pilastro). Rende rientro, che pietra è (0 liscia, 1 a cuscini, 2 mangiata dal sale)."""
    c = np.floor(z / 0.35)
    lim = interp(z, PELLE_NO) + 0.35 * N1(c * 1.7, 3.0, 8.0)
    nucleo = d > lim
    r = np.where(nucleo, interp(z, [(0, 0.02), (0.8, 0.10), (1.6, 0.15), (2.6, 0.26), (3.3, 0.36), (4, 0.42), (5, 0.48), (6.2, 0.60)]) * liscio(-5.5, -1.0, d + 1.2) + 0.03, 0.0)
    return r, np.where(nucleo, 1, 0)


def lato_so(x, z):
    c = np.floor(z / 0.35)
    lim = interp(z, [(0, 2.65), (2.4, 2.7), (2.7, 3.0), (3.1, 2.9), (3.3, 2.4), (3.8, 2.4), (4.2, 3.1), (5.2, 3.5), (12, 3.5)]) + 0.10 * N1(c * 1.7, 5.0, 2.0)
    nucleo = x < lim
    r = np.where(nucleo, interp(z, [(0, 0.02), (0.8, 0.12), (2, 0.24), (3.2, 0.28), (3.45, 0.24), (4.0, 0.30), (4.2, 0.42), (6.2, 0.48)]), 0.0)
    fascia = nucleo & (z > 3.35 + 0.12 * N2(x * 1.3, 1.0, 1.0)) & (z < 3.95 + 0.15 * N2(x * 1.1, 4.0, 1.0)) & (x > -1.5) & (x < 2.6)
    r = np.where(fascia, 0.08 + 0.10 * np.abs(N1(x / 0.35, z / 0.25, 4.0)), r)
    return r, np.where(fascia, 2, np.where(nucleo, 1, 0))


def lato_se(d, z):
    r = 0.05 * liscio(2.0, 4.0, z) * (1 + N1(d / 1.3, z / 1.3, 6.0))
    for zb, dentro, fondo in ((6.38 + (1.12 - d) * 1.55, (d < 1.12 - 0.09 * (z - 6.4)) & (d > -0.50), 0.62), (6.75 + (-1.38 - d) * 1.35, (d < -1.38 - 0.05 * (z - 6.8)) & (d > -2.95), 0.62)):
        r = np.where(dentro, np.maximum(r, np.clip((z - zb) * 1.5, 0, fondo + 0.09 * np.maximum(z - zb, 0))), r)     # la spalla è a filo netto, il fondo sale quasi dritto
    return r, np.where(z > 2.6 + 0.8 * N1(d / 2.0, 1.0, 9.0), 2, 1)


def lato_ne(x, z):
    c = np.floor(z / 0.35)
    lim = 3.7 + 0.22 * N1(c * 1.7, 7.0, 5.0)
    nucleo = (z < 5.05 + 0.08 * N1(x / 0.6, 2.0, 3.0) + 0.75 * liscio(2.4, 3.6, x)) & (x < lim) & (x > -4.1 + 0.2 * N1(c * 1.9, 1.0, 5.0))
    r = np.where(nucleo, 0.15, 0.0)
    can = (x > 2.05) & (x < 3.55)                            # la caditoia accanto alla finestra
    r = np.where(can, np.maximum(r, np.clip((z - 6.7 - (x - 2.05) * 1.0) * 0.55, 0, 0.42 + 0.09 * np.maximum(z - 7, 0))), r)
    rotto = liscio(-2.3, -2.0, x + 0.25 * N1(z / 0.5, 1.0, 1.0)) * liscio(-0.45, -0.6, x) * liscio(6.0, 6.3, z) * liscio(9.2, 8.9, z)
    sopra = liscio(-1.9, -1.6, x) * liscio(0.95, 0.75, x) * liscio(8.8, 9.05, z) * liscio(10.8, 10.4, z)
    r = r + 0.40 * np.maximum(rotto, sopra) * (0.7 + 0.5 * N2(x / 0.4, z / 0.35, 2.0))
    return r, np.where(np.maximum(rotto, sopra) > 0.5, 3, np.where(nucleo, 1, 0))


LATI = (("no", lato_no, HX), ("so", lato_so, HD), ("se", lato_se, HX), ("ne", lato_ne, HD))


def rilievo(genere, u, z):
    """quanto la pietra sta indietro rispetto al filo: giunti scavati, blocchi più in dentro o in fuori."""
    e, a, _ = blocco(DIS[CU], u, z)
    cu = 0.085 * (1 - np.clip(e / 0.13, 0, 1)) ** 1.6 - 0.030 * a
    e, a2, _ = blocco(DIS[LI], u, z)
    li = 0.022 * (1 - np.clip(e / 0.05, 0, 1)) - 0.010 * a2
    e, a3, _ = blocco(DIS[SA], u, z)
    sa = 0.030 * (1 - np.clip(e / 0.08, 0, 1)) + 0.050 * np.abs(N3(u / 0.22, z / 0.20, 3.0)) - 0.02 * a3
    return np.select([genere == 0, genere == 1, genere == 2], [li, cu, sa], 0.09 * np.abs(N3(u / 0.3, z / 0.25, 7.0)))


# ---- la massa ----------------------------------------------------------------------------------------------------------------
def quota_volta(x, d):
    r = np.maximum(np.abs(x - SC_X) / SX * SD, np.abs(d))
    return np.where(r < SD, interp(r, VOLTA), -9.0)


def taglio(x, z):
    """il bordo rotto (d) a ogni x e quota, e la pendenza per misurare la distanza vera."""
    k = sorted(ROTTO)
    righe = np.stack([interp(x, ROTTO[q]) for q in k])
    z = np.clip(z, k[0], k[-1])
    i = np.clip(np.searchsorted(k, z, side="right") - 1, 0, len(k) - 2)
    t = (z - np.array(k)[i]) / (np.array(k)[i + 1] - np.array(k)[i])
    return righe[i] * (1 - t)[:, None] + righe[i + 1] * t[:, None]          # [z, x]


def campo(p, fine=True):
    """il volume: positivo dentro la pietra."""
    x, y, z = np.arange(-6.05, 6.06, p), np.arange(-6.05, 6.06, p), np.arange(SOTTO - 0.3, 12.75, p)
    d = -y
    X, D, Z = x[:, None, None].astype(np.float32), d[None, :, None].astype(np.float32), z[None, None, :].astype(np.float32)
    f = np.full((len(x), len(y), len(z)), 9.0, np.float32)
    for nome, lato, h in LATI:
        u = d if nome in ("no", "se") else x
        U, W = np.meshgrid(u, z, indexing="ij")
        r, g = lato(U, W)
        s = h - SCARPA * W - r - (rilievo(g, U, W) if fine else 0)
        s = s.astype(np.float32)
        f = np.minimum(f, {"no": s[None] + X, "se": s[None] - X, "so": s[:, None] - D, "ne": s[:, None] + D}[nome])
    XX, DD = np.meshgrid(x, d, indexing="ij")
    rug = lambda a, b, k: (0.16 * N1(XX / a, DD / a, k) + 0.10 * N2(XX / b, DD / b, k)) if fine else 0
    alto = (roccia.quote(CIMA, XX, DD) + rug(0.7, 0.3, 5.0)).astype(np.float32)[..., None] - Z
    basso = (roccia.quote(BASSO, XX, DD) + rug(0.6, 0.28, 9.0)).astype(np.float32)[..., None] - Z
    t = taglio(x, z)
    pend = np.sqrt(1 + np.minimum(np.gradient(t, x, axis=1) ** 2, 9.0))
    cr = ((t[:, :, None] - d[None, None, :]) / pend[:, :, None]).transpose(1, 2, 0).astype(np.float32)
    if fine:
        n = np.zeros(f.shape, np.float32)
        vicino = np.abs(cr) < 0.6
        i, j, k = np.nonzero(vicino)
        corso = np.floor(z[k] / 0.35).astype(int)            # si rompe a file di blocchi: ognuno più avanti o più indietro
        passo = GRADINI[corso % 64, np.floor((x[i] - 0.35 * d[j]) / 0.42 + 0.5 * (corso % 2)).astype(int) % 64]
        liscio_ = liscio(-2.85, -2.45, x[i]) + liscio(8.4, 9.2, z[k])          # la testa del pilastro è di conci lisci
        anello = 0.35 + 0.65 * liscio(0.45, 0.9, np.abs(z[k] - quota_volta(x[i], d[j])))
        n[vicino] = np.clip(liscio_, 0.10, 1) * anello * (0.17 * passo + 0.09 * N1(x[i] / 0.5, d[j] / 0.5, z[k] / 0.5) + 0.07 * N2(x[i] / 0.2, d[j] / 0.2, z[k] / 0.16))
        cr = cr + n
    q = np.clip((D + 4.5) / 2.4, 0, 1.4)
    ang = X - (interp(z, [(a, b) for a, b, _ in ANGOLO])[None, None] * (1 - q) + interp(z, [(a, c) for a, _, c in ANGOLO])[None, None] * q)
    ang = np.where(D > -1.95, 9.0, ang).astype(np.float32)
    if fine:
        ang = ang + 0.10 * GRADINI[np.floor(z / 0.35).astype(int) % 64][:, np.floor((d + 0.0) / 0.42).astype(int) % 64].T[None].astype(np.float32)
    f = np.minimum(f, np.maximum(np.minimum(basso, 9.0), np.minimum(np.minimum(alto, ang), cr)))
    # la stanza, col fondo sui calcinacci; la finestra a tramontana; la nicchia nel parapetto
    stanza = np.minimum(np.minimum((quota_volta(XX, DD)).astype(np.float32)[..., None] - Z, np.minimum(SX - np.abs(X - SC_X), SD - np.abs(D))), -basso)
    if fine:
        U, W = np.meshgrid(x, z, indexing="ij")
        gx = 0.018 * (1 - np.clip(blocco(DIS[IN], U, W)[0] / 0.05, 0, 1)) * (W > 6.9)
        U, W = np.meshgrid(d, z, indexing="ij")
        gd = 0.018 * (1 - np.clip(blocco(DIS[IN], U, W)[0] / 0.05, 0, 1)) * (W > 6.9)
        lungo_x = (np.abs(DD) > np.abs(XX - SC_X) / SX * SD)[..., None]
        stanza = stanza + np.where(lungo_x, gx[:, None], gd[None]).astype(np.float32)
    f = np.minimum(f, -stanza)
    sg = np.clip((-2.4 - D) / 2.4, 0, 1)                     # 0 dentro, 1 fuori
    largo, cx = 0.75 - 0.16 * sg, -0.20 + 0.29 * sg
    ax = np.abs(X - cx)
    arco = np.where(Z > 8.30, largo - np.hypot(ax, Z - 8.30), largo - ax)
    finestra = np.minimum(np.minimum(arco, Z - 5.98), -2.0 - D)
    f = np.minimum(f, -finestra - (0.05 * N2(X / 0.3, D / 0.3, Z / 0.25) * (D < -3.2) if fine else 0))
    nicchia = np.minimum(np.minimum(0.56 - np.abs(X), np.minimum(Z - 4.12, 5.42 - Z)), D - 3.75)
    f = np.minimum(f, -nicchia)
    return f, x, y, z


def che_pietra(c, n):
    """il materiale di ogni triangolo dal suo centro c = (x, d, z) e dalla normale."""
    x, d, z = c.T
    m = np.full(len(c), NU, object)
    dist = np.full(len(c), 9.0)
    for nome, lato, h in LATI:
        u = d if nome in ("no", "se") else x
        r, g = lato(u, z)
        s = np.abs(h - SCARPA * z - r - {"no": -x, "se": x, "so": d, "ne": -d}[nome] - 0.03)
        fuori = {"no": -n[:, 0], "se": n[:, 0], "so": n[:, 1], "ne": -n[:, 1]}[nome] > 0.35
        ok = fuori & (s < 0.20) & (s < dist)
        q = np.select([g == 0, g == 1, g == 2], [LI, CU, SA], NU).astype(object)
        a, b = centro(DIS[LI], u, z)                         # le chiazze vanno a pietre intere
        if nome == "no":
            q[(g == 0) & (N1(a / 1.5, b / 1.5, 2.0) + 0.6 * N2(a / 0.5, b / 0.5, 2.0) + 0.5 * liscio(8.0, 9.0, z) < 0.30)] = LG
        if nome == "se":                                     # il fondo delle due caditoie, più scuro: ci cola l'acqua
            fondo_ = lato(u, z)[0] > 0.22
            q[fondo_] = LG
            q[fondo_ & (N1(a / 0.7, b / 0.7, 17.0) + 0.6 * N2(a / 0.4, b / 0.4, 17.0) > 0.0)] = SC
        if nome == "ne":
            sporco = 0.7 * N1(a / 1.6, b / 1.6, 12.0) + 0.45 * N2(a / 0.5, b / 0.5, 12.0) + 0.75 * liscio(4.6, 6.6, b) * liscio(11.4, 10.6, b) - 0.62 + 0.45 * liscio(4.0, 3.4, a) * liscio(1.6, 2.1, a) * liscio(5.6, 6.6, b)
            q[(sporco > 0) & (g == 0)] = SC
            q[(sporco > -0.42) & (sporco <= 0) & (g == 0)] = LG
        m[ok], dist[ok] = q[ok], s[ok]
    # la testa del pilastro, di conci lisci; le spalle delle caditoie; lo spigolo caduto a tramontana
    m[(m == NU) & (x < -2.6) & (x > -5.4) & (d > -1.6) & (d < 0.3) & (z > 5.1) & (z < 9.0) & (n[:, 1] > 0.3)] = LI
    m[(m == NU) & (x > 3.6) & (d < 1.4) & (d > -3.3) & (z > 6.2)] = SA
    m[(m == NU) & (d < -3.7) & (x > 1.9) & (x < 3.7) & (z > 6.2)] = LG
    m[(m == NU) & (x < -3.3) & (d < -1.9) & (z > 7.5)] = LG
    alto = roccia.quote(CIMA, x, d)
    m[(n[:, 2] > 0.55) & (np.abs(alto - z) < 0.40) & (z > 7.0)] = CI
    basso = roccia.quote(BASSO, x, d)
    m[(n[:, 2] > 0.6) & (np.abs(basso - z) < 0.35) & (z < 7.0)] = NU
    r = np.maximum(np.abs(x - SC_X) / SX * SD, np.abs(d))
    st = (z > 5.15) & (((np.abs(quota_volta(x, d) - z) < 0.16) & (n[:, 2] < -0.05)) | ((np.abs(r - SD) < 0.13) & (z < 8.7) & (np.abs(n[:, 2]) < 0.6)))
    dentro = np.where(np.abs(d) > np.abs(x - SC_X) / SX * SD, -np.sign(d) * n[:, 1], -np.sign(x - SC_X) * n[:, 0]) > -0.1
    st &= dentro & (r < SD + 0.15)
    liscia = (z < 8.15) & ((x > 0.9) | (d > -1.6) & (x > 1.5)) & (N1(x / 0.9, d / 0.9, z / 0.9) > -0.75)
    m[st] = np.where(liscia[st], IM, IN)
    fin = (np.abs(x + 0.1) < 0.95) & (d < -2.5) & (d > -4.6) & (z > 5.9) & (z < 9.2)
    m[fin] = np.where(d[fin] > -3.3, IN, NU)
    m[(np.abs(x) < 0.62) & (z > 4.05) & (z < 5.48) & (d > 3.65) & (d < 4.55) & (n[:, 1] > -0.5)] = IT
    return m


def massa(p, tris, fine=True, pesi=True):
    f, x, y, z = campo(p, fine)
    v, q = roccia.superficie(f, x[0], y[0], z[0], p, p)
    v, t = roccia.alleggerisci(v, q, tris)
    c = v[t].mean(1)
    n = roccia.normali(v, t)
    giu = (c[:, 2] < SOTTO - 0.1)
    t, c, n = t[~giu], c[~giu], n[~giu]
    return v, t, c * [1, -1, 1], n * [1, -1, 1]


def blocco_fuori(mat, x, d, z, w, s, h, giro=0.0, seme=0):
    """una pietra squadrata e consumata appoggiata in cima."""
    caso, c, e = random.Random(seme), math.cos(math.radians(giro)), math.sin(math.radians(giro))
    v = []
    for k, q in ((1.0, 0), (0.98, 0.55), (0.86, 1.0)):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, pd = a * w / 2 * k * caso.uniform(0.88, 1.06), b * s / 2 * k * caso.uniform(0.88, 1.06)
            v.append((x + px * c - pd * e, -(d + px * e + pd * c), z + h * q + caso.uniform(-0.02, 0.02) * (q > 0)))
    f = [[j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i][::-1] for j in range(2) for i in range(4)] + [[11, 10, 9, 8], [0, 1, 2, 3]]
    kit.add(mat, v, f)


def archi():
    """i due giri di conci dell'arco, dove la volta è tagliata: seguono il bordo rotto."""
    caso = random.Random(31)
    punti = []
    for x in np.arange(-2.76, 1.12, 0.02):
        d, z = 0.0, 9.5
        for _ in range(12):                                  # il punto dove il bordo rotto incontra la volta
            d = float(taglio(np.array([x]), np.array([z]))[0, 0])
            z = float(quota_volta(np.array(x), np.array(min(d, 2.54))))
        punti.append((x, min(d, 2.54), max(z, 8.25)))
    P = np.array([(x, -d, z) for x, d, z in punti])
    for giro, (dentro_, fuori_) in enumerate(((0.0, 0.31), (0.34, 0.62))):
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        s = 0.05
        while s < l[-1] - 0.35:
            w = caso.uniform(0.27, 0.42)
            a, b = (np.array([np.interp(q, l, P[:, i]) for i in range(3)]) for q in (s + 0.012, s + w - 0.012))
            t = (b - a) / np.linalg.norm(b - a)
            g = np.array([-(b - a)[1], (b - a)[0], 0.0])
            g = g / max(np.linalg.norm(g), 1e-6)             # verso la rottura, in pianta
            g = g if g[1] < 0 or (abs(g[1]) < 0.3 and g[0] < 0) else -g
            su = np.cross(t, g)
            su = su if su[2] > 0 else -su
            e = caso.uniform(0.03, 0.12) - 0.05 * giro
            v = [q + su * h + g * f for f in (-0.30, e) for q, h in ((a, dentro_ + 0.012), (b, dentro_ + 0.012), (b, fuori_ + caso.uniform(-0.03, 0.03)), (a, fuori_ + caso.uniform(-0.03, 0.03)))]
            m = np.mean(v, 0)
            f = [[0, 1, 2, 3], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]
            f = [q if np.dot(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]), np.mean([v[i] for i in q], 0) - m) > 0 else q[::-1] for q in f]
            if caso.random() > 0.12 + 0.18 * giro:
                kit.add(caso.choice((S1, S1, S2)), [tuple(q) for q in v], f)
            s += w


def torre(bozza):
    v, t, c, n = massa(0.10 if bozza else 0.062, 60000 if bozza else 118000)
    m = che_pietra(c, n)
    pt.posa(v, t, m)
    print("pietre:", {k[len(p_):]: int((m == k).sum()) for k in sorted(set(m))})
    vl, tl, cl, nl = massa(0.14, 7600)
    pt.lontano(vl, tl, che_pietra(cl, nl))
    vu, tu, _, _ = massa(0.30, 1150, False)
    pt.solo_urto(vu, tu)
    caso = random.Random(4)
    k = 0.45 if bozza else 1.0
    nucleo = t[(m == NU) & (c[:, 2] > 5.0)]
    print("sassi delle rotture:", pt.semina(caso, v, nucleo, int(1000 * k), 0.09, 0.27, SASSI, -0.18, 0.6, lambda q, n: abs(q[2] - float(quota_volta(np.array(q[0]), np.array(-q[1])))) > 0.35 and (q[0] > -2.8 or q[2] > 9.0)))
    cima = t[(m == CI)]
    print("sassi in cima:", pt.semina(caso, v, cima, int(420 * k), 0.08, 0.22, (S3, S3, S2), -0.15, 0.6))
    fascia = t[(m == SA) & (c[:, 1] > 4.2) & (c[:, 2] > 3.0) & (c[:, 2] < 4.3)]
    print("sassi della fascia:", pt.semina(caso, v, fascia, int(150 * k), 0.07, 0.17, (S1, S2, S3), -0.1, 0.55))
    archi()
    # il dente in cima, la lastra che sporge a tramontana, l'architrave della nicchia
    blocco_fuori(S1, -1.36, 0.62, 11.62, 0.62, 0.55, 0.30, 12, 1)
    blocco_fuori(S1, -1.40, 0.60, 11.90, 0.42, 0.40, 0.34, 20, 2)
    blocco_fuori(S3, -3.35, -3.55, 11.40, 1.35, 0.95, 0.13, 8, 3)
    blocco_fuori(S3, -2.2, -4.2, 11.42, 1.0, 0.7, 0.12, 4, 5)
    blocco_fuori(S1, -0.28, 4.55, 5.42, 0.72, 0.62, 0.27, 2, 6)
    blocco_fuori(S1, 0.42, 4.52, 5.42, 0.66, 0.60, 0.25, -3, 7)


# ---- il piazzale, il prato e gli arredi --------------------------------------------------------------------------------------
BORDO = [(5.75, -5.3), (5.35, -7.9), (4.6, -10.3), (3.7, -12.6), (3.2, -15.0)]                                    # dove finisce il lastricato a levante: sopra corre il muretto
RAGGIO = 14.5
# il lastricato: tutto a ponente e a tramontana, più la striscia davanti alla rottura
PIAZZA = [(-20, 9.6), (-8.0, 9.6), (1.5, 9.6), (1.0, 6.4), (1.0, 0), (4, 0), (5.7, -5.4), (5.35, -7.9), (4.6, -10.3), (3.7, -12.6), (2.9, -20), (-20, -20)]


def dentro(poli, x, d):
    """distanza dal bordo del poligono: positiva dentro."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    s, m = np.zeros(x.shape, bool), np.full(x.shape, 99.0)
    for (xa, da), (xb, db) in zip(poli, poli[1:] + poli[:1]):
        s ^= ((da > d) != (db > d)) & (x < (xb - xa) * (d - da) / (db - da if db != da else 1e-9) + xa)
        t = np.clip(((x - xa) * (xb - xa) + (d - da) * (db - da)) / ((xb - xa) ** 2 + (db - da) ** 2), 0, 1)
        m = np.minimum(m, np.hypot(x - xa - t * (xb - xa), d - da - t * (db - da)))
    return np.where(s, m, -m)


def quota(x, d):
    """il terreno del modello sopra quello del gioco: in piano il lastricato, in discesa col terreno il prato verso il mare."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    prato = 0.05 + 0.07 * N1(x / 2.1, d / 2.1, 2.0) + 0.04 * N2(x / 0.8, d / 0.8, 3.0) + 0.05
    piazza = dentro(PIAZZA, x, d)
    h = np.where(piazza > 0, 0.05, 0.05 + (prato - 0.05) * np.clip(-piazza / 0.8, 0, 1))
    h = h + np.vectorize(ter, otypes=[float])(x, d) * np.clip(-piazza / 2.5, 0, 1)
    return h - 0.45 * liscio(RAGGIO - 1.2, RAGGIO + 0.3, np.hypot(x, d))


def suolo(x, d):
    g = ter(x, d)
    return max(g, float(quota(x, d))) if math.hypot(x, d) < RAGGIO - 0.5 else g


def prato():
    p = 0.5
    x = np.arange(-15.0, 15.1, p)
    X, D = np.meshgrid(x, x, indexing="ij")
    Z, n = quota(X, D), len(x)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"))
    a, b, c, e = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    q = v[t]
    t = t[((q[:, :, 2] - np.vectorize(ter, otypes=[float])(q[:, :, 0], -q[:, :, 1])).max(1) > -0.03) & (np.abs(q[:, :, :2]).max(2).min(1) > 4.6)]
    vu, tu = roccia.alleggerisci(v, t, 260)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 3600)
    piazza = lambda x, d: dentro(PIAZZA, x, d)
    # a mezzogiorno e a levante lo scoglio affiora dove si cammina
    sasso = lambda x, d: 0.9 * N1(x / 2.2, d / 1.6, 41.0) + 0.6 * N2(x / 0.8, d / 0.8, 42.0) - 0.42 + 1.1 * liscio(4.0, 1.5, np.hypot(x - 6.6, (d - 6.8) * 0.8)) - 0.5 * liscio(0, 6, x - d)
    terra = lambda x, d: 0.55 - distanza([[(4.4, 6.6), (7.4, 9.5), (12.5, 13.0)], [(6.2, 5.5), (7.0, 0.0), (6.8, -5.4)]], x, d, False) + 0.45 * N1(x / 1.2, d / 1.2, 21.0)
    for s in (piazza, sasso, terra, lambda x, d: np.maximum(np.abs(x), np.abs(d)) - 6.05 - 0.12 * N2(x / 0.7, d / 0.7, 5.0)):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], -v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    m = np.full(len(t), ER, object)
    m[terra(c[:, 0], -c[:, 1]) > 0] = TE
    m[sasso(c[:, 0], -c[:, 1]) > 0] = RO
    m[piazza(c[:, 0], -c[:, 1]) > 0] = LA
    piede = lambda x, d: np.maximum(np.abs(x), np.abs(d)) - 6.05 - 0.12 * N2(x / 0.7, d / 0.7, 5.0)
    m[(piede(c[:, 0], -c[:, 1]) < 0) & ((c[:, 1] < -5) | (c[:, 0] < -5)) & (m == LA)] = ER
    pt.posa(v, t, m)
    # il cordolo chiaro fra lastricato e prato
    for (xa, da), (xb, db) in (((-10.6, 9.6), (1.5, 9.6)), ((1.5, 9.6), (1.05, 6.6))):
        L = math.hypot(xb - xa, db - da)
        k = round(L / 1.0)
        ux, ud = (xb - xa) / L, (db - da) / L
        for i in range(k):
            q = [(xa + ux * L * s / k - ud * o, da + ud * L * s / k + ux * o) for s, o in ((i + 0.01, -0.09), (i + 0.99, -0.09), (i + 0.99, 0.09), (i + 0.01, 0.09))]
            kit.add(CO, [(a, -b, 0.0) for a, b in q] + [(a, -b, 0.135) for a, b in q], [[4, 5, 6, 7][::-1]] + [[i2, (i2 + 1) % 4, 4 + (i2 + 1) % 4, 4 + i2][::-1] for i2 in range(4)])


def arredi(bozza):
    class M:
        pass
    m = M()
    m.SE, m.CO, m.VI, m.VF = S2, S1, VI, VF
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]
    # il muretto a levante del piazzale, il gradino di cemento accanto allo spigolo
    tc.muretto(m, [(5.05, -9.0), (4.55, -10.6), (3.95, -12.2)], 0.95, 0.42, 21, 0.7)
    v = [(5.75, -5.75), (5.35, -8.9), (4.7, -8.85), (4.9, -5.75)]
    kit.add(CO, [(a, -b, z) for z in (0.0, 0.16) for a, b in v], [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    # la ringhiera verso la spiaggia, fra i pilastrini di pietra
    pali = [(-8.6, 9.75), (-10.4, 11.4)]
    for i, (x, d) in enumerate(pali):
        blocco_fuori(S1, x, d, 0.0, 0.46, 0.46, 1.02, 42, 30 + i)
    for z in (0.38, 0.68, 0.94):
        kit.tube(ZN, (pali[0][0] - 0.16, z, pali[0][1] + 0.15), (pali[1][0] + 0.16, z, pali[1][1] - 0.15), 0.022, seg=6)
    # il cartello marrone col disegno della torre, e il leggio
    x, d = -6.35, 0.95
    kit.tube(ZN, (x, 0, d), (x, 2.62, d), 0.03, seg=8)
    prima = scultura.volto(x, d, math.radians(-62))
    kit.box(FM, -0.30, 0.30, 2.13, 2.62, 0.032, 0.05)
    kit.box(FB, -0.29, 0.29, 2.14, 2.61, 0.046, 0.0515)
    kit.box(FM, -0.275, 0.275, 2.155, 2.595, 0.046, 0.053)
    kit.add(FB, [kit.P(a, z, 0.0555) for a, z in ((-0.055, 2.43), (0.055, 2.43), (0.045, 2.52), (-0.045, 2.52))], [[0, 1, 2, 3]])
    kit.box(FB, -0.06, 0.06, 2.52, 2.555, 0.05, 0.0555)
    for z, l in ((2.35, 0.17), (2.28, 0.21), (2.20, 0.13)):
        kit.box(FB, -l, l, z, z + 0.035, 0.05, 0.0545)
    kit.frame[:] = prima
    prima = scultura.volto(-6.5, 2.15, math.radians(-70))
    for a in (-0.28, 0.28):
        kit.tube(FN, (a, 0, 0), (a, 0.92, 0), 0.02, seg=6)
    kit.add(FN, [kit.P(a, z, e) for z, e in ((0.90, 0.10), (1.16, -0.18)) for a in (-0.33, 0.33)] + [kit.P(a, z - 0.03, e - 0.03) for z, e in ((0.90, 0.10), (1.16, -0.18)) for a in (-0.33, 0.33)], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    kit.add(FB, [kit.P(a, z + 0.004, e + 0.004) for z, e in ((0.925, 0.073), (1.135, -0.153)) for a in (-0.29, 0.29)], [[0, 1, 3, 2]])
    kit.box(FN, -0.28, 0.28, 0.55, 0.80, -0.01, 0.01)
    kit.frame[:] = prima
    # il lampione a due globi del lungomare
    x, d = -9.6, -6.4
    kit.lathe(FE, x, d, 0.0, [(0.0, 0.14), (0.06, 0.14), (0.10, 0.10), (0.42, 0.085), (0.48, 0.06), (3.35, 0.045), (3.42, 0.07), (3.50, 0.04), (3.62, 0.02)], seg=10)
    for s in (-1, 1):
        giro = [(x + s * q, z, d) for q, z in ((0.0, 3.38), (0.18, 3.46), (0.34, 3.62), (0.44, 3.80))]
        for a, b in zip(giro, giro[1:]):
            kit.tube(FE, a, b, 0.024, seg=6)
        kit.ball(GL, x + s * 0.44, 3.97, d, 0.19, seg=12)
    tc.masso(S1, 6.0, 5.95, 0.0, 0.95, 5, 0.42)
    tc.masso(S2, 5.0, 6.5, -0.05, 0.6, 8, 0.4)
    # le piante: al piede della rottura, sull'orlo, nel prato
    f = 0.45 if bozza else 1.0
    caso = random.Random(12)
    for i, (x, d, r, h) in enumerate(((1.7, 5.95, 0.75, 0.30), (2.5, 6.0, 0.7, 0.42), (3.3, 5.95, 0.5, 0.55), (4.2, 6.1, 0.7, 0.30), (5.0, 6.3, 0.6, 0.25), (0.6, 5.95, 0.5, 0.22), (8.9, 2.6, 1.15, 0.8), (10.8, -2.8, 0.9, 0.55), (9.4, 9.2, 1.0, 0.7), (4.4, 12.1, 0.9, 0.55), (-3.6, 12.4, 0.8, 0.5), (7.4, -9.6, 1.1, 0.75))):
        tc.cespo(m, x, d, r, h, 70 + i, int(330 * r * f), z0=suolo(x, d) - 0.05)
    prova = lambda x, d, k: float(dentro(PIAZZA, x, d)) < -k and max(abs(x), abs(d)) > 5.9
    for _ in range(150 if bozza else 460):
        a, r = caso.uniform(0, 6.3), caso.uniform(6, 19)
        x, d = r * math.cos(a), r * math.sin(a)
        if prova(x, d, 0.25) and not (r > RAGGIO - 1.0 and x < 4 and d < 0):
            pt.ciuffo(caso, caso.choice((SE, VF, VF)), x, -d, suolo(x, d), caso.uniform(0.2, 0.45), 0.5, 8)
    for _ in range(40 if bozza else 110):
        a, r = caso.uniform(0, 6.3), caso.uniform(6.2, 13)
        x, d = r * math.cos(a), r * math.sin(a)
        if prova(x, d, 0.3):
            pt.sasso(caso, x, -d, suolo(x, d) + 0.03, 0.08 + 0.24 * caso.random() ** 2.2, caso.choice((S1, S1, S2, S3)))
    for i in range(30 if bozza else 90):                    # erba al piede dei muri
        s, k = caso.uniform(-5.4, 5.4), caso.randrange(4)
        x, d = ((-5.78, s), (s, 5.72), (5.8, s), (s, -5.75))[k]
        pt.ciuffo(caso, caso.choice((VF, VF, SE)), x, -d, 0.03, caso.uniform(0.12, 0.3), 0.4, 8)
    for x, d, r in ((-4.4, 3.4, 0.25), (-3.6, 3.7, 0.2), (-1.2, 4.0, 0.16), (3.4, 4.2, 0.2), (-4.4, 1.2, 0.18)):          # ciuffi sul parapetto
        z = float(roccia.quote(BASSO, np.array([x]), np.array([d]))[0])
        tc.cespo(m, x, d, r, r * 1.1, int(200 + 10 * x), int(50 * f), z0=z)


# ---- texture -----------------------------------------------------------------------------------------------------------------
def pietra(nome, q, seme, fuga, var, sfuma, fori=0.0, n=256, calda=0.02):
    """la texture dei blocchi: gli stessi tagli della forma scolpita, così giunti e ombre cadono dove la pietra è scavata."""
    rng = np.random.default_rng(seme)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * GIRO
    e, a, b = blocco(q, x + 0.012 * roccia.nuvole(rng, n, 300), y + 0.010 * roccia.nuvole(rng, n, 300))
    orlo = np.clip(e / sfuma * (1 + 0.25 * np.clip(roccia.nuvole(rng, n, 200), -2, 2)), 0, 1)
    luce = (fuga + (1.02 - fuga) * orlo ** 0.75) * (1 + 0.035 * roccia.nuvole(rng, n, 12) + 0.045 * roccia.nuvole(rng, n, 900))
    if fori:
        luce *= np.where(roccia.nuvole(rng, n, 45) > 2.6 - fori, 0.72, 1) * np.where(roccia.nuvole(rng, n, 160) > 2.3 - fori, 0.86, 1)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (luce * (1 + var * a * orlo))[..., None]
    t[..., 0] *= 1 + calda * b
    t[..., 1] *= 1 - 0.035 * (1 - orlo)                      # la malta nei giunti è rosata
    t[..., 2] *= 1 - 1.6 * calda * b - 0.09 * (1 - orlo)
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def lastre(nome, n=256):
    """il lastricato chiaro: file di lastre da mezzo metro."""
    rng = np.random.default_rng(3)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    c = (y * 5).astype(int) % 5
    fuori = rng.uniform(0, 1, 5)
    k = (x + fuori[c]) * 3 % 3
    e = np.minimum(np.minimum(y * 5 % 1, 1 - y * 5 % 1) / 5, np.minimum(k % 1, 1 - k % 1) / 3)
    tono = rng.uniform(-0.05, 0.05, (5, 3))[c, k.astype(int) % 3]
    luce = np.where(e < 0.006, 0.80, 1.0) * (1 + tono) * (1 + 0.03 * roccia.nuvole(rng, n, 15) + 0.03 * roccia.nuvole(rng, n, 1200))
    return roccia.immagine(nome, np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * luce[..., None], os.path.join(kit.HERE, "textures"))


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 1570, {IM: r(0.08, 0.02, 256), CI: r(0.17, 0.05), IT: r(0.07, 0.01), S1: r(0.12, 0.05), S2: r(0.13, 0.05), S3: r(0.14, 0.05), CO: r(0.10, 0.02), ER: r(0.20, 0.08, 256), TE: r(0.09, 0.02, 256), RO: r(0.20, 0.10, 256),
                                             VI: r(0.20, 0.05), VF: r(0.18, 0.0), SE: r(0.08, 0.0), FE: r(0.05, 0.0), FM: r(0.04, 0.0), FB: r(0.03, 0.0), GL: r(0.03, 0.0), FN: r(0.03, 0.0), ZN: r(0.05, 0.0)})
    img[CU] = pietra(CU, DIS[CU], 1, 0.70, 0.06, 0.075, 0.2)
    img[LI] = pietra(LI, DIS[LI], 2, 0.80, 0.05, 0.035, 0.10)
    img[LG] = pietra(LG, DIS[LI], 3, 0.72, 0.09, 0.035, 0.25, calda=0.01)
    img[SA] = pietra(SA, DIS[SA], 4, 0.66, 0.07, 0.055, 0.95)
    img[SC] = pietra(SC, DIS[LI], 5, 0.66, 0.16, 0.05, 0.55, calda=0.01)
    img[IN] = pietra(IN, DIS[IN], 6, 0.68, 0.06, 0.030, 0.05)
    img[NU] = pietra(NU, DIS[NU], 7, 0.56, 0.12, 0.10, 0.75, calda=0.035)
    img[LA] = lastre(LA)
    return img


def avvolgi(ob):
    """i blocchi vanno appoggiati ai muri col disegno della forma: u lungo il muro, v in altezza (nella volta, lungo la curva)."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    lunghi = [0.0]
    for (ra, za), (rb, zb) in zip(VOLTA[::-1], VOLTA[::-1][1:]):
        lunghi.append(lunghi[-1] + math.hypot(ra - rb, za - zb))
    raggi = [r for r, _ in VOLTA][::-1]
    for p in me.polygons:
        k = nomi[p.material_index]
        if k not in (CU, LI, LG, SA, SC, IN, NU):
            continue
        n = p.normal
        di_lato = abs(n.x) > abs(n.y)
        if k == IN:
            c = p.center
            di_lato = abs(c.x - SC_X) / SX > abs(c.y) / SD
        for l in p.loop_indices:
            q = me.vertices[me.loops[l].vertex_index].co
            a, z = -q.y if di_lato else q.x, q.z
            if k != IN and n.z > 0.72:
                a, z = q.x, -q.y
            if k == IN:
                r = min(max(abs(q.x - SC_X) / SX * SD, abs(q.y)), SD) if not di_lato else min(abs(q.x - SC_X) / SX * SD, SD)
                z = min(q.z, 8.25) + (np.interp(-r, [-w for w in raggi], lunghi) if q.z > 8.25 else 0)
            uv[l].uv = (a / GIRO, z / GIRO)


def main():
    import bpy
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    prato()
    arredi(bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.62, ",".join((CU, LI, LG, SA, SC, NU, IN, IM, CI, IT, VF, SE))
    ob["lod1_fermi"] = ",".join((ER, TE, RO, LA))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
