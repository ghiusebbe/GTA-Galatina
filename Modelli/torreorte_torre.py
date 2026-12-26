"""
Torre dell'Orte (Otranto): il fortino basso e largo sul pianoro sopra la baia dell'Orte. Quattro muri a scarpa di conci regolari col cordone tondo in
cima, lo spigolo a tramontana scalzato, la colata d'edera, la stalla bassa addossata col tetto di cemento, il cortile murato e i muretti a secco.

    blender -b Modelli/torreorte_torre.blend --python Modelli/torreorte_torre.py [-- bozza]
    blender -b Modelli/torreorte_torre.blend --python Tools/blender_landmark.py -- esporta

Pianta, scarpa, buchi, porta, stalla e piante sui muri sono letti su tre foto da terra risolte insieme (misure.json) e sulla foto aerea.
Fonti e stime: Tools/sorgenti/torreorte_torre/LEGGIMI.md.
Coordinate: x a destra di chi guarda la facciata di maestro, d verso chi guarda, z da terra; 0 = centro della torre. In Blender y = -d.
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

ID = "torreorte_torre"
p_ = "orte_"
LI, LC, PU, LG, SC, CU, NU, CI, TZ, FO = MURO = tuple(p_ + s for s in ("conci", "conci_chiari", "conci_bucati", "conci_grigi", "conci_scuri", "grossi", "nucleo", "cima", "terrazza", "fori"))
C1, C2, LS, BU, CE, TU, TB, PB, IM, BI, S2, S3 = (p_ + s for s in ("cordone", "cordone_lichene", "lastre", "buio", "cemento", "tufi", "tetto", "pietrame", "intonaco", "sasso_bianco", "sasso", "sasso_scuro"))
LE, LM, FE, ER, TE, RO, VI, VF, SS, SM, SE, GI = (p_ + s for s in ("legno", "lamiera", "ferro", "erba", "terra", "scoglio", "foglie_scure", "foglie", "secco_scuro", "secco_bruno", "secco", "fiori"))
kit.COLORS.update({LI: (0.835, 0.76, 0.635), LC: (0.85, 0.785, 0.67), PU: (0.815, 0.74, 0.615), LG: (0.68, 0.61, 0.51), SC: (0.60, 0.535, 0.445), FO: (0.21, 0.18, 0.145), CU: (0.63, 0.57, 0.48), NU: (0.60, 0.545, 0.455), CI: (0.56, 0.52, 0.40), TZ: (0.765, 0.725, 0.645),
                   C1: (0.70, 0.645, 0.545), C2: (0.75, 0.635, 0.46), BU: (0.10, 0.085, 0.07), CE: (0.615, 0.58, 0.52), TU: (0.80, 0.735, 0.605), TB: (0.85, 0.845, 0.82), PB: (0.70, 0.67, 0.605), IM: (0.81, 0.725, 0.615), LS: (0.80, 0.735, 0.63), BI: (0.875, 0.855, 0.80), S2: (0.77, 0.72, 0.63),
                   S3: (0.52, 0.49, 0.43), LE: (0.42, 0.385, 0.34), LM: (0.55, 0.53, 0.49), FE: (0.34, 0.20, 0.13), ER: (0.415, 0.42, 0.225), TE: (0.815, 0.755, 0.645), RO: (0.755, 0.715, 0.625), VI: (0.20, 0.26, 0.11), VF: (0.345, 0.415, 0.185), SS: (0.36, 0.275, 0.19), SM: (0.50, 0.385, 0.265),
                   SE: (0.60, 0.50, 0.32), GI: (0.88, 0.78, 0.16)})
GIRO, GIRO2 = 5.4, 2.7                                       # ogni quanto si ripete il disegno dei conci: venti corsi da 27 cm, e dieci per i conci grossi in basso
ZF = 0.93                                                   # i corsi partono da qui: così la fascia sotto il cordone è alta 17 cm
PER = {LI: GIRO, LC: GIRO, PU: GIRO, LG: GIRO, SC: GIRO, CU: GIRO2, TU: 2.0}
kit.TILE.update(PER)
kit.TILE.update({FO: 1.0, NU: 1.5, CI: 2.5, TZ: 3.0, C1: 1.2, C2: 1.2, BU: 1.0, CE: 2.0, TB: 3.0, PB: 1.7, LS: 1.5, IM: 2.5, BI: 1.5, S2: 1.5, S3: 1.5, LE: 0.8, LM: 1.5, FE: 1.0, ER: 4.0, TE: 4.0, RO: 3.0, VI: 1.0, VF: 1.0, SS: 1.0, SM: 1.0, SE: 1.0, GI: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + MURO + (TU, CE, TB, PB, IM, ER, TE, RO, C1, C2)

HX, HD, SCARPA, ALTO = 7.537, 7.512, 0.1307, 6.5            # mezze misure sotto il cordone, rientro per metro, quota del cordone
SOTTO = -0.9
N1, N2, N3 = roccia.Rumore(81), roccia.Rumore(82), roccia.Rumore(83)
GRADINI = np.random.default_rng(14).uniform(-1, 1, (64, 64))
ter = tc.terreno(ID)
hx = lambda z: HX + SCARPA * np.maximum(ALTO - z, 0)
hd = lambda z: HD + SCARPA * np.maximum(ALTO - z, 0)


# ---- il disegno dei conci: lo stesso per la forma e per la texture -----------------------------------------------------------
def disegno(seme, giro, corsi, per_riga, larghi=(0.6, 1.4), alti=0.08):
    rng = np.random.default_rng(seme)
    h = rng.uniform(1 - alti, 1 + alti, corsi)
    zz = np.concatenate([[0], np.cumsum(h) / h.sum()]) * giro
    righe = []
    for _ in range(corsi):
        l = rng.uniform(*larghi, per_riga)
        righe.append(np.sort((np.cumsum(l) / l.sum() + rng.uniform()) % 1) * giro)
    return giro, zz, np.array(righe), rng.uniform(-1, 1, (corsi, per_riga)), rng.uniform(-1, 1, (corsi, per_riga))


DIS = {LI: disegno(6, GIRO, 20, 9), CU: disegno(5, GIRO2, 10, 5, (0.5, 1.5), 0.18), TU: disegno(9, 2.0, 8, 4, (0.95, 1.05), 0.0)}


def cella(q, u, z):
    giro, zz, tagli, _, _ = q
    u, z = np.asarray(u, float) % giro, np.asarray(z, float) % giro
    c = np.clip(np.searchsorted(zz, z, side="right") - 1, 0, len(zz) - 2)
    return u, z, c, (u[..., None] >= tagli[c]).sum(-1) % tagli.shape[1]


def blocco(q, u, z):
    """distanza dal giunto più vicino (m) e i due numeri a caso del blocco."""
    giro, zz, tagli, a, b = q
    u, z, c, k = cella(q, u, z)
    dz = np.minimum(z - zz[c], zz[c + 1] - z)
    d = np.abs(u[..., None] - tagli[c])
    return np.minimum(dz, np.minimum(d, giro - d).min(-1)), a[c, k], b[c, k]


def centro(q, u, z):
    """un punto uguale per tutto il blocco: le chiazze di colore cambiano da pietra a pietra, non in mezzo."""
    giro, zz, tagli, _, _ = q
    U, Z = np.asarray(u, float), np.asarray(z, float)
    _, _, c, k = cella(q, u, z)
    t = tagli[c, (k - 1) % tagli.shape[1]]
    return U - (U % giro - t) % giro + 0.25, Z - Z % giro + (zz[c] + zz[c + 1]) / 2


# ---- i quattro lati: u va da sinistra a destra di chi guarda, z da terra -----------------------------------------------------
LATI = ("nw", "sw", "se", "ne")


def lungo(lato, u):
    """la coordinata (x o d) che scorre lungo il muro: serve alla trama, che sul modello segue gli assi."""
    return u if lato in ("nw", "ne") else -u


def punto(lato, u, z, o=0.0):
    """il punto (x, z, d) del muro, o metri in fuori."""
    a, b = float(hx(z)) + o, float(hd(z)) + o
    return {"nw": (u, z, b), "sw": (a, z, -u), "se": (-u, z, -b), "ne": (-a, z, u)}[lato]


# (u0, u1, z0, z1, profondo): pietre cadute e fori, letti sulle foto raddrizzate
BUCHI = {
    "nw": [(-1.83, -1.40, 5.81, 6.04, 0.45), (-1.36, -1.15, 5.57, 5.76, 0.35), (-0.95, -0.54, 5.33, 5.47, 0.30), (2.78, 2.98, 5.47, 5.68, 0.35), (3.92, 4.12, 5.57, 5.82, 0.25), (4.15, 4.55, 6.40, 6.52, 0.25), (-4.70, -4.56, 3.25, 3.50, 0.22),
           (-1.98, -1.62, 1.95, 2.10, 0.40), (0.63, 0.83, 1.94, 2.13, 0.40), (0.80, 1.75, 1.62, 1.86, 0.32), (-4.45, -3.25, 1.60, 1.88, 0.28), (-6.10, -5.45, 1.66, 1.88, 0.22), (-4.45, -4.30, 1.02, 1.20, 0.25), (-4.40, -4.20, 0.10, 0.34, 0.30), (-3.10, -2.98, 0.10, 1.90, 0.12),
           (7.28, 8.00, 1.97, 2.14, 0.45), (-3.70, -3.45, 4.88, 5.12, 0.07), (-0.10, 0.02, 5.80, 6.05, 0.06), (-2.55, -2.35, 6.40, 6.52, 0.15)],
    "sw": [(-5.42, -5.16, 5.42, 5.66, 0.40), (7.17, 7.35, 2.58, 2.86, 0.40), (3.75, 3.95, 2.18, 2.34, 0.15), (3.7, 4.05, 2.34, 2.44, 0.10)],
    "se": [(-7.18, -7.05, 1.96, 2.06, 0.20), (-6.55, -6.1, 0.05, 0.42, 0.45)],
    "ne": [(2.35, 3.05, 5.72, 5.98, 0.40), (3.10, 3.70, 5.52, 5.76, 0.35), (4.9, 5.2, 3.8, 4.0, 0.3), (-2.0, -1.8, 5.2, 5.45, 0.3), (6.7, 9.0, 5.50, 5.75, 0.13), (6.95, 9.0, 4.72, 5.22, 0.16), (7.4, 9.0, 3.6, 3.85, 0.12)],
}
SCANSI = [1.50 - 0.268 * i for i in range(8)]                # allo spigolo di mezzogiorno: file scavate dal vento, una sopra l'altra


def lato(nome, u, z):
    """quanto il muro rientra e che pietra è: 0 conci, 1 conci grossi, 2 pietrame, 3 file scavate, 4 buco scuro."""
    r, g = np.zeros(np.broadcast(u, z).shape), np.zeros(np.broadcast(u, z).shape, int)
    storto = 0.05 * N1(u / 0.25, z / 0.2, 3.0)
    for a, b, za, zb, q in BUCHI[nome]:
        dentro_ = (u + storto > a) & (u + storto < b) & (z > za) & (z < zb)
        r = np.where(dentro_, np.maximum(r, q * (1 + 0.3 * N2(u / 0.2, z / 0.2, 5.0))), r)
        g = np.where(dentro_ & (q >= 0.2), 2 if (zb - za) * (b - a) > 0.13 and zb < 1.95 else 4, g)
    corso = np.floor((z - ZF) / 0.27)
    if nome == "nw":
        r = np.where((z > 6.33) & (r == 0), 0.025, r)
        basso = (z < 2.03) & (u < 6.2) & (g == 0)
        g = np.where(basso, 1, g)
        r = np.where(basso, 0.05 + 0.05 * N1(u / 1.4, z / 0.9, 8.0) * (u < 2.1), r)
        colata = (u > 2.17) & (u < 3.75 + 0.2 * N1(z / 0.5, 1.0, 2.0)) & (z > 1.9) & (z < 5.25)
        r = np.where(colata, np.maximum(r, 0.13 * liscio(3.8, 2.6, u) + 0.02), r)
        scalini = (u > 5.6 + 1.3 * GRADINI[(corso.astype(int) * 3) % 64, 7]) & (z < 2.08)
        r = np.where(scalini, np.maximum(r, 0.18 + 0.05 * N1(u / 0.5, z / 0.3, 3.0)), r)
        g = np.where(scalini, 3, g)
        orlo = -6.95 - 0.35 * N1(z / 0.35, 3.0, 1.0) + 0.55 * liscio(1.2, 0.2, z) * -1
        franato = (u < orlo) & (z < 1.98)
        g = np.where(franato, 2, g)
        r = np.where(franato, 0.10 + 0.14 * np.abs(N2(u / 0.3, z / 0.25, 2.0)) - 0.06 * liscio(1.9, 1.2, z), r)
        vuoto = (u < -7.32) & (z >= 1.98) & (z < 2.74)
        g, r = np.where(vuoto, 2, g), np.where(vuoto, 0.55 - 0.3 * liscio(2.5, 2.0, z), r)
    if nome == "ne":
        r = r + 0.05 * liscio(5.5, 8.0, u) * (1 + N1(u / 0.6, z / 0.3, 3.0))
        franato = (u > 6.9 + 0.35 * N1(z / 0.35, 6.0, 1.0)) & (z < 1.98)
        g = np.where(franato, 2, np.where((z < 1.6) & (g == 0), 1, g))
        r = np.where(franato, 0.10 + 0.14 * np.abs(N2(u / 0.3, z / 0.25, 7.0)), r)
        vuoto = (u > 7.55) & (z >= 1.98) & (z < 2.74)
        g, r = np.where(vuoto, 2, g), np.where(vuoto, 0.50, r)
    if nome == "sw":
        qui = (u > 5.65 + 0.08 * N1(z / 0.2, 1.0, 1.0)) & (u < 8.30) & (z < 1.56) & (z > -0.35)
        g, r = np.where(qui, 3, g), np.where(qui, 0.17, r)
    if nome == "se":
        qui = (u < -7.75 + 0.15 * N1(z / 0.2, 9.0, 1.0)) & (z < 1.56) & (z > -0.35)
        g, r = np.where(qui, 3, g), np.where(qui, 0.13, r)
    return r, g


def rilievo(nome, g, u, z):
    """giunti scavati e conci un filo più in dentro o in fuori."""
    a = lungo(nome, u)
    e, n, _ = blocco(DIS[LI], a, z - ZF)
    li = 0.016 * (1 - np.clip(e / 0.05, 0, 1)) - 0.008 * n + 0.012 * np.abs(N3(u / 0.35, z / 0.3, 2.0))
    e, n, _ = blocco(DIS[CU], a, z - ZF)
    cu = 0.045 * (1 - np.clip(e / 0.07, 0, 1)) ** 1.4 - 0.026 * n
    return np.select([g == 0, g == 1, g == 3], [li, cu, li * 0.6], 0.07 * np.abs(N3(u / 0.22, z / 0.2, 7.0)))


# ---- la massa ----------------------------------------------------------------------------------------------------------------
RUDERE = [(4.6, -7.2), (6.18, -7.2), (6.18, -4.9), (4.6, -4.9)]
PORTA = (-0.55, 0.74, 2.30)                                 # u da, u a, architrave


def tetto(x, d, fine=True):
    """la terrazza: il giro largo dei muri, il mezzo più basso di 60 cm, il resto di muratura verso lo spigolo di mezzogiorno."""
    n = (lambda a, b, k: 0.035 * N1(x / a, d / a, k) + 0.02 * N2(x / b, d / b, k)) if fine else (lambda a, b, k: 0.0)
    q = 6.83 + n(1.1, 0.35, 4.0)
    orlo = 0.18 * N1(x / 0.9, d / 0.9, 6.0) if fine else 0
    dentro_ = np.minimum(np.minimum(x + 3.7, 3.1 - x), np.minimum(d + 3.9, 4.3 + 2.2 * orlo - d))
    q = np.where(dentro_ > 0, 6.24 + n(1.6, 0.5, 9.0) + 0.45 * liscio(1.6, 0.0, dentro_) * liscio(1.5, 4.0, d), q)
    r = roccia.firma(RUDERE, x, d)
    i, j = np.floor(x / 0.62).astype(int), np.floor(d / 0.55).astype(int)
    alto = 7.42 + 0.135 * np.round(1.6 * GRADINI[i % 64, j % 64]) + 0.05 * liscio(4.8, 5.8, x) if fine else 7.45
    return np.where(r > 0, alto, q)


def campo(p, fine=True):
    """il volume: positivo dentro la pietra."""
    x, z = np.arange(-8.75, 8.76, p), np.arange(SOTTO - 0.3, 8.0, p)
    d = -x
    X, D, Z = x[:, None, None].astype(np.float32), d[None, :, None].astype(np.float32), z[None, None, :].astype(np.float32)
    f = np.full((len(x), len(x), len(z)), 9.0, np.float32)
    for nome in LATI:
        u = {"nw": x, "sw": -d, "se": -x, "ne": d}[nome]
        U, W = np.meshgrid(u, z, indexing="ij")
        r, g = lato(nome, U, W)
        s = ((hd if nome in ("nw", "se") else hx)(W) - r - (rilievo(nome, g, U, W) if fine else 0)).astype(np.float32)
        f = np.minimum(f, {"nw": s[:, None] - D, "sw": s[None] - X, "se": s[:, None] + D, "ne": s[None] + X}[nome])
    XX, DD = np.meshgrid(x, d, indexing="ij")
    f = np.minimum(f, tetto(XX, DD, fine).astype(np.float32)[..., None] - Z)
    porta = np.minimum(np.minimum(-D - PORTA[0], PORTA[1] + D), np.minimum(PORTA[2] - Z, X - (HX - 0.65)))
    return np.minimum(f, -porta), x, z


def che_pietra(c, n):
    """il materiale di ogni triangolo dal suo centro c = (x, d, z) e dalla normale."""
    x, d, z = c.T
    m, dist = np.full(len(c), NU, object), np.full(len(c), 9.0)
    for nome in LATI:
        u = {"nw": x, "sw": -d, "se": -x, "ne": d}[nome]
        r, g = lato(nome, u, z)
        s = np.abs((hd if nome in ("nw", "se") else hx)(z) - r - {"nw": d, "sw": x, "se": -d, "ne": -x}[nome] - 0.03)
        fuori = {"nw": n[:, 1], "sw": n[:, 0], "se": -n[:, 1], "ne": -n[:, 0]}[nome] > 0.35
        ok = fuori & (s < 0.16) & (s < dist)
        a, b = centro(DIS[LI], lungo(nome, u), z - ZF)       # le chiazze vanno a pietre intere
        b = b + ZF
        if nome == "nw":
            sporco = 0.55 * N1(a / 2.6, b / 1.3, 12.0) + 0.55 * N2(a / 0.5, b / 0.4, 12.0) + 0.35 * liscio(5.6, 3.5, b) - 0.25 * liscio(5.0, 6.3, b)
            sporco = sporco + 0.8 * liscio(2.0, 2.4, a) * liscio(4.2, 3.6, a) * liscio(5.4, 4.8, b)
            q = np.where(sporco > 0.28, SC, np.where(sporco < -0.72, LI, LG)).astype(object)
        elif nome == "ne":
            sporco = 0.6 * N1(a / 2.2, b / 1.5, 22.0) + 0.5 * N2(a / 0.5, b / 0.4, 22.0)
            q = np.where(sporco > 0.45, SC, np.where(sporco < -0.4, LI, LG)).astype(object)
        else:
            k = 31.0 if nome == "sw" else 44.0
            buco = 0.7 * N1(a / 2.4, b / 1.8, k) + 0.35 * N2(a / 0.6, b / 0.5, k) + (0.55 * np.exp(-((a - 1.6) / 3.4) ** 2 - ((b - 4.6) / 1.7) ** 2) if nome == "sw" else 0.15)
            chiaro = 0.7 * N1(a / 1.9, b / 1.6, k + 5) + 0.45 * N2(a / 0.5, b / 0.4, k + 5)
            q = np.where(buco > 0.30, PU, np.where(chiaro > 0.22, LC, LI)).astype(object)
            if nome == "se":
                q[(chiaro < -0.42) & (buco < 0.3)] = LG
        q[g == 1] = CU
        q[g == 2] = NU
        q[g == 3] = SC
        q[g == 4] = FO
        m[ok], dist[ok] = q[ok], s[ok]
        fondo = (hd if nome in ("nw", "se") else hx)(z) - {"nw": d, "sw": x, "se": -d, "ne": -x}[nome]
        vicino = np.any([lato(nome, u + a_, z + b_)[1] == 4 for a_, b_ in ((0, 0), (0.07, 0), (-0.07, 0), (0, 0.07), (0, -0.07))], 0)
        m[vicino & (fondo > 0.055) & (fondo < 0.8)] = FO     # dentro i buchi è buio, anche sui fianchi
    r = roccia.firma(RUDERE, x, d)
    su = z > 6.62
    m[su & (np.abs(r) < 0.3)] = LC
    piano = (n[:, 2] > 0.55) & (z > 6.0)
    m[piano & (r < 0.05)] = CI
    dentro_ = np.minimum(np.minimum(x + 3.55, 2.95 - x), np.minimum(d + 3.75, 3.9 + 0.8 * N1(x / 1.1, 2.0, 1.0) - d))
    m[piano & (dentro_ > 0)] = TZ
    m[(np.abs(n[:, 2]) <= 0.55) & (z > 6.0) & (z < 6.84) & (np.abs(x) < 4.2) & (np.abs(d) < 4.9)] = LG
    porta = (d < 0.62) & (d > -0.80) & (z < 2.34) & (x > HX - 0.9)
    m[porta & (x < hx(z) - 0.10)] = SC
    return m


def massa(p, tris, fine=True):
    f, x, z = campo(p, fine)
    v, q = roccia.superficie(f, x[0], x[0], z[0], p, p)
    v, t = roccia.alleggerisci(v, q, tris)
    c, n = v[t].mean(1), roccia.normali(v, t)
    giu = c[:, 2] < SOTTO - 0.1
    return v, t[~giu], c[~giu] * [1, -1, 1], n[~giu] * [1, -1, 1]


def cordone(bozza):
    """il cordone tondo in cima ai muri, a pezzi lunghi un metro, più o meno mangiati."""
    caso = random.Random(3)
    prof = [(-0.12, -0.165)] + [(math.cos(t) * 0.20 - 0.01, math.sin(t) * 0.165) for t in [math.pi * (i / 8 - 0.5) for i in range(9)]] + [(-0.12, 0.165)]
    n = len(prof)
    for nome in LATI:
        h = HX if nome in ("nw", "se") else HD
        tagli = [-h]
        while tagli[-1] < h - 1.5:
            tagli.append(tagli[-1] + caso.uniform(0.7, 1.35))
        tagli.append(h)
        for i, (a, b) in enumerate(zip(tagli, tagli[1:])):
            v, capi = [], (i == 0, i == len(tagli) - 2)
            k, su = caso.uniform(0.92, 1.04), caso.uniform(-0.012, 0.012)
            for u, capo, s in ((a + 0.006, capi[0], -1), ((a + b) / 2, False, 0), (b - 0.006, capi[1], 1)):
                j = k * caso.uniform(0.96, 1.03)
                for o, z in prof:
                    o, z = (o if o < 0 else o * j), z * (1 if capo else j) + (0 if capo else su)
                    x, _, d = punto(nome, s * (h + o) if capo else u, ALTO + 0.165, o)
                    v.append((x, -d, ALTO + 0.165 + z))
            f = [[r * n + q, r * n + (q + 1) % n, (r + 1) * n + (q + 1) % n, (r + 1) * n + q] for r in range(2) for q in range(n)]
            f += [list(range(n))[::-1], list(range(2 * n, 3 * n))]
            kit.add(caso.choice((C1, C1, C2) if nome == "sw" else (C1, C1, C1, C1, C2)), v, f)


def lastra(caso, nome, u0, u1, z0, z1, mat, fuori=0.0, dentro_=0.24):
    """una fila di pietra rimasta in fuori, coi bordi mangiati."""
    n = max(2, round((u1 - u0) / 0.35))
    v = []
    for i in range(n + 1):
        u, k = u0 + (u1 - u0) * i / n, 0.012 if 0 < i < n else 0.004
        for z, o in ((z0, -dentro_), (z0 + 0.02, fuori - 0.035), (z0 + 0.05, fuori), (z1 - 0.04, fuori), (z1 - 0.01, fuori - 0.03), (z1, -dentro_)):
            x, y, d = punto(nome, u, z + caso.uniform(-k, k), o + caso.uniform(-k, k) * 1.5 if o > -0.2 else o)
            v.append((x, -d, y))
    f = [[i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6] for i in range(n) for j in range(6)]
    kit.add(mat, v, [q[::-1] for q in f] + [list(range(6)), list(range(6 * n, 6 * n + 6))[::-1]])


def file_scavate():
    caso = random.Random(6)
    for i, z in enumerate(SCANSI[:-1]):                     # lo spigolo di mezzogiorno
        a, b = z - 0.268 + 0.045, z - 0.035
        lastra(caso, "sw", 5.70 + caso.uniform(-0.06, 0.10), float(hd(a)) - 0.05, a, b, LS, 0.0)
        lastra(caso, "se", -float(hx(a)) + 0.05, -7.75 + caso.uniform(-0.15, 0.10), a, b, LS, 0.0)
    for i in range(8):                                      # quello di ponente, a gradini
        a = ZF + 0.27 * (3 - i)
        u = 5.75 + 1.2 * float(GRADINI[(int(round((a - ZF) / 0.27)) * 3) % 64, 7]) + 0.1
        while u < 8.0:
            l = caso.uniform(0.45, 1.1)
            if caso.random() < 0.78:
                lastra(caso, "nw", u, min(u + l, 8.35), a + 0.02, a + 0.25, caso.choice((S3, C1, LS)), caso.uniform(-0.12, 0.0), 0.3)
            u += l + 0.03


def torre(bozza):
    v, t, c, n = massa(0.11 if bozza else 0.066, 60000 if bozza else 98000)
    m = che_pietra(c, n)
    pt.posa(v, t, m)
    print("pietre:", {k[len(p_):]: int((m == k).sum()) for k in sorted(set(m))})
    vl, tl, cl, nl = massa(0.17, 5200)
    pt.lontano(vl, tl, che_pietra(cl, nl))
    vu, tu, _, _ = massa(0.35, 620, False)
    pt.solo_urto(vu, tu)
    caso, k = random.Random(4), 0.45 if bozza else 1.0
    sparse = t[(m == NU) & (c[:, 2] < 2.8) & (c[:, 2] > -0.1) & ((c[:, 1] > 7.0) | (c[:, 0] < -7.0)) & (c[:, 0] < 7.0)]
    print("sassi delle rotture:", pt.semina(caso, v, sparse, int(520 * k), 0.06, 0.19, (BI, BI, BI, S2, S2, S3), 0.05, 0.6))
    cordone(bozza)
    file_scavate()
    # in fondo alla porta c'è buio: dentro nessuna foto guarda
    kit.box(BU, HX - 0.70, HX - 0.60, -0.2, PORTA[2] + 0.02, -PORTA[1] - 0.02, -PORTA[0] + 0.02)
    # lo stipite e l'architrave di cemento, messi per rinforzo
    kit.box(CE, float(hx(1.0)) - 0.55, float(hx(1.0)) + 0.10, -0.3, 2.28, 0.55, 0.93)
    kit.box(CE, float(hx(2.4)) - 0.30, float(hx(2.4)) + 0.09, 2.28, 2.50, -0.98, 0.95)


# ---- le piante sui muri ------------------------------------------------------------------------------------------------------
def sul_muro(nome, u, z, o):
    x, z, d = punto(nome, u, z, o)
    return (x, -d, z)


def cappero(caso, nome, u, z, r, foglie):
    """un ciuffo verde che esce dal giunto: massa scura e foglie chiare, più sporgente in basso."""
    n, giri = 8, []
    for f, o in ((1.0, -0.04), (0.85, 0.24), (0.45, 0.40)):
        giri += [sul_muro(nome, u + r * f * caso.uniform(0.8, 1.1) * math.cos(2 * math.pi * i / n), z + r * f * caso.uniform(0.75, 1.05) * math.sin(2 * math.pi * i / n) - 0.12 * r * (o > 0), r * o) for i in range(n)]
    kit.add(VI, giri, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [list(range(2 * n, 3 * n))])
    for _ in range(foglie):
        a, q = caso.uniform(0, 6.3), math.sqrt(caso.random()) * 1.08
        pu, pz, o = u + r * q * math.cos(a), z + r * q * math.sin(a) - 0.1 * r, r * 0.47 * (1 - 0.75 * q * q) + 0.02
        l, g = caso.uniform(0.045, 0.085) * (0.8 + r), caso.uniform(0, 6.3)
        e = caso.uniform(-0.2, 0.7)
        q = [sul_muro(nome, pu + l * (1.2 * i * math.cos(g) - j * math.sin(g)), pz + l * (1.2 * i * math.sin(g) + j * math.cos(g)), o + l * e * i) for i, j in ((1.2, 0), (0, 0.6), (-0.9, 0), (0, -0.6))]
        kit.add(VF, q, [[0, 1, 2, 3], [3, 2, 1, 0]])


def cespo_secco(caso, nome, u, z, r, fili):
    """un cespuglio secco che pende dal muro come una scopa: massa bruna schiacciata e rametti fitti che ricadono."""
    n, giri = 9, []
    for f, o in ((1.0, -0.04), (0.82, 0.26), (0.40, 0.42)):
        for i in range(n):
            a = 2 * math.pi * i / n
            giri.append(sul_muro(nome, u + r * 0.42 * f * caso.uniform(0.7, 1.15) * math.cos(a), z - 0.10 * r - 0.25 * r * o + r * 0.46 * f * caso.uniform(0.8, 1.1) * math.sin(a), r * o))
    kit.add(SM, giri, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)] + [list(range(2 * n, 3 * n))])
    for _ in range(fili):
        a, q = caso.uniform(0, 6.3), caso.random() ** 0.5
        pu, pz, o = 0.55 * r * q * math.cos(a), -0.05 * r + 0.50 * r * q * math.sin(a), r * 0.42 * (1 - 0.8 * q * q) + 0.01
        l, v_ = r * caso.uniform(0.25, 0.95), 0.9 * pu / max(r, 0.01) + caso.uniform(-0.45, 0.45)
        w = 0.007 + 0.010 * r
        c = (pu + l * v_, pz - l * caso.uniform(0.55, 1.0), max(0.02, o + l * caso.uniform(-0.25, 0.30)))
        p = [(pu - w, pz, o), (pu + w, pz, o), c]
        kit.add(caso.choice((SS, SM, SM, SM, SE)), [sul_muro(nome, u + i, z + j, k) for i, j, k in p], [[0, 1, 2], [2, 1, 0]])


VERDI = {
    "nw": [(-1.95, 5.80, 0.11), (-2.35, 5.55, 0.15), (-4.05, 6.0, 0.10), (2.6, 5.33, 0.17), (3.15, 5.22, 0.16), (2.85, 4.85, 0.18), (2.5, 4.35, 0.16), (3.25, 4.33, 0.15), (3.0, 4.0, 0.18), (3.2, 3.72, 0.17), (3.3, 3.18, 0.15), (2.6, 3.1, 0.22), (3.75, 3.1, 0.15), (2.65, 2.5, 0.28),
           (3.35, 2.55, 0.16), (3.45, 2.08, 0.30), (2.9, 2.05, 0.18), (4.45, 2.0, 0.12), (2.4, 1.45, 0.24), (4.6, 1.42, 0.34), (3.4, 1.2, 0.42), (2.75, 0.8, 0.34), (1.8, 1.0, 0.2), (4.5, 0.75, 0.32), (3.7, 0.6, 0.45), (2.5, 0.35, 0.40), (6.75, 5.42, 0.08), (4.3, 2.98, 0.1)],
    "sw": [(-2.53, 6.25, 0.14), (-2.1, 6.12, 0.11), (-3.75, 5.72, 0.12), (-1.4, 5.62, 0.10), (-0.25, 4.85, 0.40), (2.3, 5.0, 0.44), (1.85, 4.05, 0.52), (3.85, 5.55, 0.2), (-3.75, 3.86, 0.22), (-6.7, 5.17, 0.14), (-4.8, 5.05, 0.13), (-5.45, 4.35, 0.17), (0.5, 5.07, 0.15), (-1.7, 3.28, 0.16), (-0.35, 3.14, 0.12),
           (0.15, 3.22, 0.14), (-0.9, 3.62, 0.12), (-2.2, 5.35, 0.13), (-3.1, 2.26, 0.13), (-2.2, 2.26, 0.12), (-1.45, 2.24, 0.14), (-2.7, 2.02, 0.11), (4.75, 2.0, 0.12), (6.65, 1.57, 0.13), (5.6, 3.43, 0.08), (-1.3, 4.17, 0.09), (5.5, 6.0, 0.1), (2.3, 5.9, 0.08)],
    "se": [(-6.05, 5.70, 0.11), (-5.2, 5.66, 0.17), (-4.8, 5.42, 0.18), (-6.2, 4.52, 0.21), (-4.7, 4.52, 0.17), (-5.4, 3.95, 0.16), (-6.5, 3.07, 0.11), (-4.0, 3.42, 0.1), (-3.15, 3.37, 0.17), (-5.5, 2.0, 0.32), (-4.25, 2.2, 0.2), (-5.65, 1.4, 0.15), (-5.65, 0.62, 0.1), (-4.3, 1.3, 0.12), (-6.85, 0.62, 0.1),
           (2.8, 5.1, 0.16), (2.95, 4.5, 0.2), (3.8, 4.5, 0.13), (6.6, 4.8, 0.11)],
    "ne": [(-1.0, 5.3, 0.14), (3.0, 4.7, 0.18), (5.6, 5.4, 0.12), (-4.2, 4.1, 0.15), (0.8, 3.3, 0.16)],
}
SECCHI = {
    "nw": [(4.0, 5.95, 0.16)],
    "sw": [(-6.35, 5.75, 0.36), (-4.32, 6.05, 0.24), (-1.85, 5.75, 0.34), (-1.0, 5.75, 0.22), (-0.55, 5.45, 0.36), (0.55, 5.2, 0.40), (3.95, 5.8, 0.45), (5.1, 6.45, 0.28), (2.6, 4.75, 0.5), (1.6, 4.4, 0.45), (-3.6, 4.95, 0.3), (-3.65, 5.7, 0.25), (-5.3, 4.52, 0.22), (-1.65, 3.4, 0.22), (3.45, 1.75, 0.2), (4.45, 1.75, 0.24), (3.75, 2.75, 0.2)],
    "se": [(-4.55, 6.0, 0.46), (-4.95, 5.25, 0.62), (-2.75, 5.15, 0.80), (-2.35, 4.45, 0.75), (-1.55, 4.75, 0.45), (0.45, 5.3, 0.80), (0.1, 4.75, 0.7), (2.55, 6.15, 0.45), (1.8, 5.8, 0.28), (3.35, 5.25, 0.5), (4.95, 5.35, 0.62), (5.45, 5.15, 0.6), (-5.15, 3.5, 0.32), (-4.4, 1.9, 0.38), (-7.4, 1.35, 0.32), (-3.6, 5.85, 0.25), (-6.35, 2.7, 0.14)],
    "ne": [(1.5, 5.6, 0.5), (-3.2, 5.4, 0.55), (4.4, 4.9, 0.4)],
}


def piante(m, bozza):
    caso, k = random.Random(17), 0.4 if bozza else 1.0
    for nome in LATI:
        for u, z, r in VERDI[nome]:
            cappero(caso, nome, u, z, r * 1.05, int((14 + 215 * r) * k))
        for u, z, r in SECCHI[nome]:
            cespo_secco(caso, nome, u, z, r * 1.1, int((40 + 520 * r) * k))
    for _ in range(46):                                     # la colata d'edera: fitta in basso, a ciuffi in alto
        z = 0.2 + 4.9 * caso.random() ** 1.5
        u, r = caso.gauss(3.0 + 0.25 * liscio(2.5, 0.5, z), 0.38 + 0.25 * liscio(2.2, 0.4, z)), caso.uniform(0.09, 0.17) + 0.16 * float(liscio(2.4, 0.6, z)) * caso.random()
        cappero(caso, "nw", max(u, 2.3), z, r, int((12 + 190 * r) * k))
    # e si apre a terra
    for i, (x, d, r, h) in enumerate(((2.6, 8.65, 0.75, 1.0), (3.7, 8.75, 0.95, 1.35), (4.6, 8.7, 0.6, 0.85), (3.2, 9.1, 0.8, 0.6), (1.4, 8.6, 0.45, 0.42))):
        tc.cespo(m, x, d, r, h, 200 + i, int(230 * r * k), z0=-0.05)
    for i, (x, d, r, h) in enumerate(((-5.75, 8.85, 0.72, 0.72), (-4.95, 8.8, 0.45, 0.45), (-3.95, 8.7, 0.36, 0.30), (-2.15, 8.75, 0.55, 0.45), (6.0, 8.8, 0.5, 0.32), (4.9, 9.1, 0.5, 0.3), (-7.2, 9.0, 0.35, 0.25))):
        tc.cespo(m, x, d, r, h, 230 + i, int(330 * r * k), z0=-0.03)
    # in cima, sul giro dei muri
    for i, (x, d, r, h, secco) in enumerate(((-4.95, 6.9, 0.42, 0.55, 0), (-5.9, 6.7, 0.25, 0.3, 0), (-3.85, 6.9, 0.5, 0.62, 1), (-2.75, 6.9, 0.25, 0.22, 1), (1.75, 6.9, 0.25, 0.3, 1), (2.2, 6.7, 0.35, 0.42, 0), (4.05, 6.95, 0.26, 0.28, 1), (5.3, 6.6, 0.45, 0.32, 0), (4.2, 3.6, 0.85, 0.7, 0), (3.9, 5.3, 0.4, 0.4, 0), (-6.2, -4.2, 0.65, 0.4, 0),
                                                (-3.2, 5.0, 0.6, 0.45, 0), (6.6, -7.0, 0.3, 0.3, 1), (6.2, 0.5, 0.3, 0.25, 1), (3.0, -6.3, 0.22, 0.22, 0), (-5.6, 1.0, 0.3, 0.2, 1))):
        z = float(tetto(np.array(x), np.array(d)))
        tc.cespo(m, x, d, r, h, 260 + i, int(260 * r * k), z0=z - 0.03, scuro=SS if secco else VI, chiaro=SE if secco else VF)
    for _ in range(int(150 * k)):
        x, d = caso.uniform(-7.2, 7.2), caso.uniform(-7.2, 7.2)
        if max(abs(x), abs(d)) > 4.8 and roccia.firma(RUDERE, np.array(x), np.array(d)) < -0.2:
            pt.ciuffo(caso, caso.choice((SE, SE, VF)), x, -d, float(tetto(np.array(x), np.array(d))), caso.uniform(0.12, 0.32), 0.4, 7)


# ---- la stalla bassa addossata a ponente, il muro del cortile, il cancello ---------------------------------------------------
X0, X1, D0, D1 = 7.75, 22.4, 1.20, 8.25


def stalla(bozza):
    """sotto pietrame imbiancato, sopra una striscia di tufi con le feritoie, e una soletta di cemento per tetto."""
    caso = random.Random(8)
    df = D1 - 0.12                                          # il filo del muro sotto la soletta
    porta, feritoie = (18.35, 19.65, 0.98), ((11.35, 12.95), (17.3, 19.35))
    for a, b in ((X0, porta[0]), (porta[1], X1)):
        kit.box(PB, a, b, -0.6, 1.02, df - 0.6, df)
    kit.box(CE, porta[0] - 0.25, porta[1] + 0.25, porta[2], porta[2] + 0.14, df - 0.5, df + 0.05)         # l'architrave storto del buco nel muro
    kit.box(BU, porta[0], porta[1], -0.6, porta[2], df - 0.62, df - 0.55)
    xs = [X0] + [q for f in feritoie for q in f] + [X1]
    for a, b in zip(xs[::2], xs[1::2]):
        kit.box(CE, a, b, 1.02, 1.62, df - 0.50, df - 0.05)
    for a, b in feritoie:
        kit.box(CE, a, b, 1.02, 1.30, df - 0.50, df - 0.05)
        kit.box(BU, a, b, 1.30, 1.62, df - 0.52, df - 0.45)
    kit.box(TU, 18.0, 18.55, 1.30, 1.62, df - 0.42, df - 0.08)
    P = lambda x, z, s: (x, -(df + s), z)
    pt.in_fuori(caso, P, lambda x, z: not porta[0] - 0.05 < x < porta[1] + 0.05 and z < 1.02, X0 + 0.45, X1 - 0.1, 0.10, 0.98, (BI, BI, BI, S2, S3), 0.30, 0.17, 0.45 if bozza else 0.92, (0.02, 0.05))
    # verso il cortile: tufi in vista e due finestre con le sbarre
    fin = ((10.75, 12.28), (15.78, 17.30))
    xs = [float(hx(0.5)) - 0.3] + [q for f in fin for q in f] + [X1]
    kit.box(TU, xs[0], X1, -0.6, 0.27, D0, D0 + 0.4)
    kit.box(TU, xs[0], X1, 1.11, 1.66, D0, D0 + 0.4)
    for a, b in zip(xs[::2], xs[1::2]):
        kit.box(TU, a, b, 0.27, 1.11, D0, D0 + 0.4)
    for a, b in fin:
        kit.box(BU, a, b, 0.27, 1.11, D0 + 0.34, D0 + 0.42)
        for i in range(9):
            kit.tube(FE, (a + (b - a) * (i + 0.5) / 9, 0.25, D0 + 0.10), (a + (b - a) * (i + 0.5) / 9, 1.13, D0 + 0.10), 0.009, seg=5)
        for z in (0.50, 0.70, 0.90):
            kit.tube(FE, (a - 0.02, z, D0 + 0.10), (b + 0.02, z, D0 + 0.10), 0.009, seg=5)
        kit.box(FE, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, 0.27, 1.11, D0 + 0.12, D0 + 0.16)
    kit.box(TU, X1 - 0.4, X1, -0.6, 1.02, D0 + 0.4, df - 0.6)
    kit.box(TU, X1 - 0.4, X1, 1.02, 1.66, D0 + 0.4, df - 0.5)
    # la soletta: scura e coperta di terra nel primo tratto, col manto bianco nel resto
    kit.box(CE, X0, X1 + 0.1, 1.62, 1.80, D0 - 0.05, D1)
    kit.box(CE, X0, X1 + 0.1, 1.80, 1.98, D1 - 0.35, D1)
    kit.box(CE, X0, 10.45, 1.78, 1.86, D0, D1 - 0.35)
    kit.box(TB, 10.45, X1 + 0.05, 1.78, 1.90, D0 + 0.02, D1 - 0.35)
    for _ in range(40 if bozza else 110):
        x, d = caso.uniform(8.3, 10.4), caso.uniform(1.3, 7.8)
        pt.ciuffo(caso, caso.choice((VF, VF, SE)), x, -d, 1.85, caso.uniform(0.10, 0.28), 0.4, 7)


def cortile(m, bozza):
    caso = random.Random(9)
    # il muro alto accanto al cancello: tufi in cima, sotto intonaco rosato, con un paio di aperture
    x0, x1 = 6.92, 7.22
    kit.box(IM, x0 - 0.30, x1 + 0.025, -0.6, 1.55, -18.55, -10.95)
    cime = [(-10.95, 2.15), (-11.30, 2.22), (-11.52, 2.78), (-12.05, 2.78), (-12.20, 2.52), (-14.40, 2.78), (-14.95, 2.78), (-15.28, 2.78), (-18.55, 2.50)]
    vani = ((-14.95, -14.50, 2.22, 2.51), (-15.76, -15.58, 1.92, 2.24))
    for (a, _), (b, z) in zip(cime, cime[1:]):
        dentro_ = [w for w in vani if w[0] >= b - 1e-6 and w[1] <= a + 1e-6]
        ds = [b]
        for w in sorted(dentro_):
            ds += [w[0], w[1]]
            kit.box(TU, x0, x1, 1.55, w[2], w[0], w[1])
            kit.box(TU, x0, x1, w[3], z, w[0], w[1])
            if w[1] - w[0] > 0.3:
                kit.box(BU, x0 + 0.01, x0 + 0.05, w[2], w[3], w[0], w[1])
        ds.append(a)
        for p, q in zip(ds[::2], ds[1::2]):
            if q - p > 0.01:
                kit.box(TU, x0, x1, 1.55, z, p, q)
    # la lamiera del cancello, i pali storti e la traversa
    a, b = (8.05, -8.95), (7.35, -10.75)
    n = 9
    v = [(a[0] + (b[0] - a[0]) * i / n + 0.16 * math.sin(math.pi * i / n) * k, -(a[1] + (b[1] - a[1]) * i / n), z + 0.05 * i / n) for k, z in ((1.0, 0.0), (0.5, 1.0)) for i in range(n + 1)]
    f = [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)]
    kit.add(LM, v + [(p[0] - 0.02, p[1] - 0.01, p[2]) for p in v], f + [[2 * (n + 1) + j for j in q[::-1]] for q in f] + [[n + 1 + i, n + 2 + i, 3 * (n + 1) + i + 1, 3 * (n + 1) + i] for i in range(n)])
    kit.tube(LE, (8.15, -0.2, -8.80), (8.12, 1.32, -8.86), 0.06, 0.05, seg=6)
    kit.tube(LE, (8.10, 1.25, -8.80), (7.95, 1.02, -9.6), 0.045, 0.03, seg=5)
    kit.box(LE, 7.28, 7.46, -0.2, 1.95, -10.93, -10.70)
    kit.box(LE, 7.40, 7.52, -0.2, 1.45, -10.66, -10.52)
    kit.tube(LE, (8.12, 1.04, -8.85), (7.50, 0.98, -10.75), 0.04, seg=6)
    # quattro mozziconi di pilastro in mezzo al cortile
    for i, (x, d) in enumerate(((-3.1, -11.3), (1.3, -11.4), (-3.3, -15.1), (0.9, -15.3))):
        h = 1.62 + 0.12 * math.sin(i * 2.3)
        kit.box(TU, x - 0.23, x + 0.23, -0.4, h, d - 0.23, d + 0.23)
        pt.sasso(caso, x, -d, h + 0.02, 0.2, S2, 0.6)
    # i muretti a secco che chiudono il recinto verso il mare e a levante
    secco(caso, [(-8.05, -8.45), (-8.25, -14.0), (-8.45, -19.2)], 1.0, 0.66, bozza)
    secco(caso, [(-8.45, -19.2), (0.0, -19.3), (6.9, -19.4), (13.5, -19.5), (20.3, -19.6)], 0.88, 0.72, bozza)
    # il mucchio di pietre bianche contro il muro del cortile, e quello allo spigolo di tramontana
    mucchio(caso, lambda s, t: (7.2 + (1.45 + 2.2 * s) * t, -11.6 - 6.7 * s), lambda s, t: (0.98 - 0.12 * t) * liscio(1.0, 0.72, t) * liscio(0, 0.10, s) * liscio(1.0, 0.90, s), 460 if not bozza else 200, 0.13, 0.27, 5)
    mucchio(caso, lambda s, t: (-8.25 - 1.7 * t, 4.1 + 4.6 * s), lambda s, t: 0.95 * (1 - t) ** 0.8 * liscio(0, 0.5, s) * liscio(1.0, 0.8, s), 150 if not bozza else 60, 0.09, 0.22, 6)


def secco(caso, punti, alto, largo, bozza):
    """muretto a secco: due facce di pietre a corsi, un po' inclinate, e pietre più grosse in cima."""
    a_, b_ = [scultura.scosta(punti, o) for o in (-largo / 2, largo / 2)]
    c_, e_ = [scultura.scosta(punti, o) for o in (-largo / 2 + 0.07, largo / 2 - 0.07)]
    for i in range(len(punti) - 1):
        v = [(q[i + j][0], -q[i + j][1], z) for j in (0, 1) for q, z in ((a_, -0.35), (b_, -0.35), (e_, alto - 0.10), (c_, alto - 0.10))]
        kit.add(PB, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        for q, w, verso in ((a_, c_, -1), (b_, e_, 1)):
            (xa, da), (xb, db), (ta, sa) = q[i], q[i + 1], w[i]
            L = math.hypot(xb - xa, db - da)
            ux, ud = (xb - xa) / L, (db - da) / L
            nx, nd = xa - ta, da - sa
            k = math.hypot(nx, nd)
            nx, nd = nx / k, nd / k
            P = lambda s_, z, o: (xa + ux * s_ + nx * (o - 0.07 * (z + 0.35) / (alto + 0.25)), -(da + ud * s_ + nd * (o - 0.07 * (z + 0.35) / (alto + 0.25))), z)
            gira = (ux * nd - ud * nx) < 0                   # da che parte corre la faccia: l'esagono deve guardare in fuori
            Q = (lambda s_, z, o, P=P, L=L: P(L - s_, z, o)) if gira else P
            pt.in_fuori(caso, Q, lambda s_, z: True, 0.05, L - 0.05, 0.10, alto - 0.12, (BI, S2, S2, S3), 0.30, 0.17, 0.4 if bozza else 0.75, (0.02, 0.06))
        (xa, da), (xb, db) = punti[i], punti[i + 1]
        L = math.hypot(xb - xa, db - da)
        for lato_ in (-0.24, 0.02, 0.26):
            s_ = caso.uniform(0, 0.2)
            while s_ < L:
                r = caso.uniform(0.13, 0.21)
                o = lato_ * largo / 0.72 + caso.uniform(-0.04, 0.04)
                pt.sasso(caso, xa + (xb - xa) * s_ / L - (db - da) / L * o, -(da + (db - da) * s_ / L + (xb - xa) / L * o), alto - 0.08 + caso.uniform(-0.02, 0.04), r, caso.choice((BI, BI, S2, S2, S3)), 0.9)
                s_ += r * (3.2 if bozza else 1.75)


def ostacoli():
    """quello che ferma chi cammina: scatole semplici al posto di pietre, sbarre e muretti."""
    def scatola(x0, x1, z0, z1, d0, d1):
        v = [(x, -d, z) for d in (d0, d1) for z in (z0, z1) for x in (x0, x1)]
        f = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        pt.solo_urto(v, [q[::-1] for q in f])
    scatola(X0, X1, -0.6, 1.88, D0, D1)
    scatola(6.62, 7.24, -0.6, 2.75, -18.55, -10.93)
    for x, d in ((-3.1, -11.3), (1.3, -11.4), (-3.3, -15.1), (0.9, -15.3)):
        scatola(x - 0.24, x + 0.24, -0.4, 1.65, d - 0.24, d + 0.24)
    scatola(-8.68, -7.85, -0.4, 1.03, -19.5, -8.3)
    scatola(-7.85, 20.4, -0.4, 0.92, -19.95, -19.0)
    v = [(8.18, 8.80), (8.00, 8.88), (7.28, 10.75), (7.50, 10.80)]
    pt.solo_urto([(x, y, z) for z in (-0.3, 1.05) for x, y in v], [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def mucchio(caso, dove, alto, quanti, r0, r1, seme):
    a, b = 18, 7
    v = []
    for i in range(a + 1):
        for j in range(b + 1):
            x, d = dove(i / a, j / b)
            v.append((x, -d, alto(i / a, j / b) - 0.06 + 0.05 * caso.uniform(-1, 1) * (0 < i < a)))
    v = np.array(v)
    t = np.array([q for i in range(a) for j in range(b) for q in (((i * (b + 1) + j, (i + 1) * (b + 1) + j, (i + 1) * (b + 1) + j + 1)), (i * (b + 1) + j, (i + 1) * (b + 1) + j + 1, i * (b + 1) + j + 1))])
    if np.cross(v[t[0, 1]] - v[t[0, 0]], v[t[0, 2]] - v[t[0, 0]])[2] < 0:
        t = t[:, ::-1]
    pt.posa(v, t, np.full(len(t), S3, object))
    pt.solo_urto(*roccia.alleggerisci(v, t, 60))
    pt.semina(caso, v, t, quanti, r0, r1, (BI, BI, BI, BI, S2), 0.18, 0.50)


# ---- il terreno attorno ------------------------------------------------------------------------------------------------------
STRADA = [(-9.0, 21.5), (0.0, 22.5), (9.0, 25.5), (16.5, 31.5)]


def bordo(x, d):
    """metri dal bordo del terreno del modello: positivi dentro. Un rettangolo smussato più la lingua che arriva alla sterrata."""
    qx, qd = np.abs(x - 3.6) - 17.0, np.abs(d + 1.0) - 19.5
    r = -(np.hypot(np.maximum(qx, 0), np.maximum(qd, 0)) + np.minimum(np.maximum(qx, qd), 0)) + 3.5
    return np.maximum(r, 3.6 - distanza(STRADA, x, d, False))


def quota(x, d):
    """il terreno del modello: segue quello del gioco, qualche centimetro sopra, e al bordo ci si infila sotto."""
    x, d = np.asarray(x, float), np.asarray(d, float)
    b = bordo(x, d)
    h = np.vectorize(ter, otypes=[float])(x, d) + 0.05 + 0.05 * np.abs(N1(x / 2.3, d / 2.3, 2.0)) + 0.025 * N2(x / 0.8, d / 0.8, 3.0)
    return h - 0.40 * liscio(1.6, 0.0, b)


def suolo(x, d):
    return max(ter(x, d), float(quota(x, d))) if float(bordo(np.array(x), np.array(d))) > 1.0 else ter(x, d)


def bianca(x, d):
    """la sterrata bianca a maestro: positiva dentro."""
    lim = np.interp(x, [-20, -14, -9, -4, 6, 12, 20, 30], [7.5, 11.5, 14.6, 16.9, 17.8, 19.8, 21.8, 24.0])
    return d - lim + 0.8 * N1(x / 2.0, d / 2.0, 21.0) + 0.35 * N2(x / 0.7, d / 0.7, 21.0)


def prato():
    p = 0.55
    X, D = np.meshgrid(np.arange(-18.0, 26.1, p), np.arange(-25.0, 36.1, p), indexing="ij")
    Z, B = quota(X, D), bordo(X, D)
    v = np.stack([X, -D, Z], 2).reshape(-1, 3)
    nx, nd = X.shape
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(nd - 1), indexing="ij"))
    a, b, c, e = i * nd + j, (i + 1) * nd + j, (i + 1) * nd + j + 1, i * nd + j + 1
    t = np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)])
    q, k = v[t], B.reshape(-1)[t]
    t = t[(k.min(1) > 0.0) & (np.maximum(np.abs(q[:, :, 0]), np.abs(q[:, :, 1])).min(1) < 90) & (np.maximum(np.abs(q[:, :, 0]), np.abs(q[:, :, 1])).max(1) > 7.9)]
    vu, tu = roccia.alleggerisci(v, t, 420)
    pt.solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 6500)
    sasso = lambda x, d: 0.55 * N1(x / 2.0, d / 1.5, 41.0) + 0.85 * N2(x / 1.0, d / 0.8, 42.0) - 1.15 + 0.75 * np.exp(-((bianca(x, d) + 1.0) / 2.5) ** 2)
    for s in (bianca, sasso):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], -v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    m = np.full(len(t), ER, object)
    m[bianca(c[:, 0], -c[:, 1]) > 0] = TE
    m[sasso(c[:, 0], -c[:, 1]) > 0] = RO
    pt.posa(v, t, m)


def libero(x, d, k=0.3):
    """fuori dalla torre, dalla stalla e dai muri del cortile."""
    if max(abs(x), abs(d)) < 8.5 + k or (X0 - k < x < X1 + k and D0 - k < d < D1 + k):
        return False
    if (6.6 - k < x < 11.2 and -18.7 < d < -10.9) or abs(x + 8.25) < 0.45 + k and d < -8 or abs(d + 19.4) < 0.5 + k and -9 < x < 20.6 + k:
        return False
    return not (-9.95 - k < x < -8 and 3.8 < d < 8.9) and float(bordo(np.array(x), np.array(d))) > 1.2


def campagna(m, bozza):
    caso, k = random.Random(12), 0.4 if bozza else 1.0
    for i, (x, d, r, h) in enumerate(((-10.8, 10.2, 0.8, 0.6), (-12.2, 8.6, 0.9, 0.75), (12.5, 13.6, 0.7, 0.4), (17.8, 12.0, 0.8, 0.55), (15.0, -3.5, 0.7, 0.4), (10.6, -9.4, 0.8, 0.45), (9.0, -5.8, 0.6, 0.3), (9.0, -2.6, 0.9, 0.4), (9.2, 0.2, 0.7, 0.45), (11.0, 0.6, 0.6, 0.25), (-5.0, -9.2, 0.8, 0.45), (-1.0, -9.2, 0.9, 0.4), (3.5, -9.3, 0.9, 0.5),
                                      (6.0, -12.6, 0.7, 0.8), (-6.4, -16.8, 0.7, 0.4), (-11.4, -4.0, 0.8, 0.5), (-10.6, -12.5, 0.9, 0.55), (13.0, -14.6, 0.9, 0.5), (17.0, -9.0, 0.6, 0.35), (10.4, -13.3, 0.9, 0.55), (10.6, -16.6, 0.8, 0.45), (3.0, 13.8, 0.45, 0.25), (-1.0, 12.4, 0.4, 0.2))):
        if libero(x, d, 0.0):
            tc.cespo(m, x, d, r, h, 70 + i, int(230 * r * k), z0=suolo(x, d) - 0.04)
    for _ in range(int(900 * k)):
        x, d = caso.uniform(-15, 22), caso.uniform(-22, 24)
        if libero(x, d) and float(bianca(np.array(x), np.array(d))) < -0.2:
            pt.ciuffo(caso, caso.choice((SE, SE, VF, VF, VF)), x, -d, suolo(x, d), caso.uniform(0.15, 0.42), 0.5, 6)
    for _ in range(int(230 * k)):
        x, d = caso.uniform(-15, 22), caso.uniform(-22, 25)
        if libero(x, d):
            pt.sasso(caso, x, -d, suolo(x, d) + 0.02, 0.07 + 0.30 * caso.random() ** 2.6, caso.choice((BI, BI, BI, S2)), 0.8)
    for i, (x, d, r) in enumerate(((9.6, 14.2, 0.75), (10.6, 14.9, 0.5), (13.2, -7.6, 0.6), (14.6, -10.4, 0.8), (11.2, -4.8, 0.55), (12.0, -11.6, 0.6), (-3.0, 15.4, 0.5), (17.6, -5.6, 0.7), (20.2, 13.2, 0.7), (2.0, 16.6, 0.45))):
        tc.masso(RO, x, d, suolo(x, d) - 0.02, r, 300 + i, 0.32)
    for i in range(int(150 * k)):                           # erba al piede dei muri
        s, q = caso.uniform(-8.2, 8.2), caso.randrange(4)
        x, d = ((-8.6, s), (s, 8.55), (8.55, s), (s, -8.55))[q]
        if not (X0 < x and D0 - 0.2 < d < D1):
            pt.ciuffo(caso, caso.choice((VF, VF, SE)), x, -d, suolo(x, d), caso.uniform(0.15, 0.40), 0.4, 8)
    for _ in range(int(260 * k)):                           # i fiorellini gialli
        x, d = caso.uniform(8.8, 21), caso.uniform(-18, 0.5)
        if libero(x, d):
            z, g = suolo(x, d) + caso.uniform(0.10, 0.22), caso.uniform(0, 6.3)
            kit.add(GI, [(x + 0.035 * math.cos(g + q), -d + 0.035 * math.sin(g + q), z) for q in (0, 1.57, 3.14, 4.71)], [[0, 1, 2, 3], [3, 2, 1, 0]])


# ---- texture -----------------------------------------------------------------------------------------------------------------
def pietra(nome, q, seme, fuga, var, sfuma, fori=0.0, n=256, calda=0.02, tratti=0.0):
    """la texture dei conci: gli stessi tagli della forma scolpita, così giunti e ombre cadono dove la pietra è scavata."""
    rng, giro = np.random.default_rng(seme), q[0]
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * giro
    e, a, b = blocco(q, x + 0.008 * roccia.nuvole(rng, n, 300), y + 0.008 * roccia.nuvole(rng, n, 300))
    orlo = np.clip(e / sfuma * (1 + 0.35 * np.clip(roccia.nuvole(rng, n, 200), -2, 2)), 0, 1)
    luce = (fuga + (1.02 - fuga) * orlo ** 0.75) * (1 + 0.035 * roccia.nuvole(rng, n, 12) + 0.045 * roccia.nuvole(rng, n, 900))
    if fori:
        luce *= np.where(roccia.nuvole(rng, n, 70) > 2.8 - fori, 0.66, 1) * np.where(roccia.nuvole(rng, n, 14) > 2.7 - fori, 0.76, 1)
    if tratti:                                               # i segni dello scalpello, corti e in piedi
        r = roccia.nuvole(rng, n, 6)
        for _ in range(3):
            r = (r + np.roll(r, 1, 0) + np.roll(r, 2, 0)) / 3
        luce *= np.where(r > np.quantile(r, 1 - tratti), 0.80, 1)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (luce * (1 + var * a * orlo))[..., None]
    t[..., 0] *= 1 + calda * b
    t[..., 2] *= 1 - 1.6 * calda * b - 0.06 * (1 - orlo)
    return roccia.immagine(nome, t, os.path.join(kit.HERE, "textures"))


def texture():
    r = lambda v, q=0.006, n=128: ("rumore", n, v, q)
    img = scultura.pietre_texture(p_, 1580, {FO: r(0.08, 0.0, 32), NU: r(0.16, 0.08), CI: r(0.20, 0.06, 256), TZ: r(0.07, 0.02, 256), C1: r(0.17, 0.05), C2: r(0.20, 0.05), LS: r(0.10, 0.04), BU: r(0.05, 0.0, 32), CE: r(0.10, 0.02), TB: r(0.04, 0.0), IM: r(0.06, 0.012, 256), BI: r(0.10, 0.02), S2: r(0.12, 0.04), S3: r(0.16, 0.06),
                                             LE: r(0.14, 0.05), LM: r(0.08, 0.01), FE: r(0.12, 0.03), ER: r(0.22, 0.07, 256), TE: r(0.07, 0.02, 256), RO: r(0.12, 0.07), VI: r(0.20, 0.05), VF: r(0.18, 0.0), SS: r(0.12, 0.0), SM: r(0.10, 0.0), SE: r(0.08, 0.0), GI: r(0.04, 0.0)})
    img[LI] = pietra(LI, DIS[LI], 2, 0.82, 0.045, 0.024, 0.2, 512)
    img[LC] = pietra(LC, DIS[LI], 3, 0.86, 0.045, 0.022, 0.1, 512)
    img[PU] = pietra(PU, DIS[LI], 4, 0.76, 0.055, 0.026, 1.25, 512)
    img[LG] = pietra(LG, DIS[LI], 5, 0.72, 0.075, 0.025, 0.4, 512, 0.012, 0.08)
    img[SC] = pietra(SC, DIS[LI], 6, 0.70, 0.10, 0.026, 0.5, 512, 0.012, 0.12)
    img[CU] = pietra(CU, DIS[CU], 7, 0.66, 0.10, 0.040, 0.4)
    img[TU] = pietra(TU, DIS[TU], 8, 0.80, 0.07, 0.012, 0.15)
    img[PB] = pt.texture(PB, 256, 10, 7, 4, 0.58, 0.14)
    return img


def avvolgi(ob):
    """i conci vanno appoggiati ai muri col disegno della forma: u lungo il muro, v in altezza."""
    me = ob.data
    uv, nomi = me.uv_layers[0].data, [m.name for m in me.materials]
    for p in me.polygons:
        k = nomi[p.material_index]
        if k not in PER:
            continue
        n, giro = p.normal, PER[k]
        for l in p.loop_indices:
            q = me.vertices[me.loops[l].vertex_index].co
            a, z = (-q.y if abs(n.x) > abs(n.y) else q.x), q.z - (0 if k == TU else ZF)
            if abs(n.z) > 0.72:
                a, z = q.x, -q.y
            uv[l].uv = (a / giro, z / giro)


def main():
    import bpy
    bozza = "bozza" in sys.argv
    kit.start()
    kit.frame[:] = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]

    class M:
        SE, CO, VI, VF = S2, BI, VI, VF
    sol = scultura.collisioni_inizio()
    sol(False)
    torre(bozza)
    piante(M, bozza)
    stalla(bozza)
    cortile(M, bozza)
    ostacoli()
    prato()
    campagna(M, bozza)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.55, ",".join(MURO + (SM, SE, GI, FE))
    ob["lod1_fermi"] = ",".join((ER, TE, RO, C1, C2, CE, TU, TB, PB, IM))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    avvolgi(ob)
    avvolgi(bpy.data.objects[ID + "_lontano"])
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
