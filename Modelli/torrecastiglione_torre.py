"""
Torre Castiglione (Porto Cesareo): i ruderi della torre costiera del Cinquecento. È crollata: resta un cumulo di pietre alto quattro metri e mezzo, coi mozziconi
di muro che spuntano attorno a una conca di terra battuta; ci si sale da nord per un sentierino fra due file di massi.

    blender -b Modelli/torrecastiglione_torre.blend --python Modelli/torrecastiglione_torre.py [-- bozza]
    blender -b Modelli/torrecastiglione_torre.blend --python Tools/blender_landmark.py -- esporta

Pianta ricalcata sulle foto aeree, quote dal DBT della Regione Puglia, aspetto da una foto da nord. Il cumulo è una griglia di quote, i muri sono scolpiti
a cubetti di 16 cm come in roca_torre.py, le pietre del crollo sono sassi veri. Fonti e stime: Tools/sorgenti/torrecastiglione_torre/LEGGIMI.md.
Coordinate della ricetta: metri dal punto del luogo, x = est, y = nord, z = quota sul prato attorno.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
import torri_cesareo as tc  # noqa: E402
from roccia import distanza, firma, liscio  # noqa: E402

ID = "torrecastiglione_torre"
MU, RO, ER, PA, EM = "castiglione_muro", "castiglione_pietraia", "castiglione_erba", "castiglione_terra", "castiglione_erba_muri"
S1, S2, S3, VI, VF, SE = "castiglione_sasso_chiaro", "castiglione_sasso", "castiglione_sasso_scuro", "castiglione_foglie_scure", "castiglione_foglie", "castiglione_secco"
kit.COLORS.update({MU: (0.645, 0.565, 0.45), RO: (0.50, 0.435, 0.34), ER: (0.385, 0.385, 0.20), EM: (0.385, 0.385, 0.20), PA: (0.565, 0.475, 0.36), S1: (0.72, 0.655, 0.545), S2: (0.60, 0.525, 0.42), S3: (0.46, 0.39, 0.31),
                   VI: (0.17, 0.20, 0.10), VF: (0.31, 0.36, 0.16), SE: (0.42, 0.33, 0.21)})
kit.TILE.update({MU: 2.6, RO: 3.0, ER: 4.0, EM: 4.0, PA: 4.0, S1: 1.5, S2: 1.5, S3: 1.5, VI: 1.0, VF: 1.0, SE: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (MU, RO, ER, PA, EM)
QUADRO = [0.0, 0.0, 1.0, 0.0, 0.0, -1.0]                    # kit.P(x, z, d): d = verso sud

# il perimetro della torre crollata e i mozziconi di muro: contorno, quota della cima, quanto pende verso l'interno
PIEDE = [(-7.7, 0.4), (-5.2, 2.3), (-4.0, 1.7), (0.6, 0.9), (3.3, 0.2), (3.4, -3.0), (2.5, -7.2), (1.3, -9.1), (-2.2, -10.0), (-6.0, -9.0), (-7.5, -6.0), (-7.9, -2.0)]
MURI = [([(-7.75, 0.0), (-7.4, 1.1), (-6.1, 1.8), (-5.2, 2.35), (-4.2, 1.7), (-4.5, 0.5), (-5.0, -0.7), (-5.5, -1.8), (-6.1, -2.7), (-7.3, -2.7), (-7.95, -1.4)], 4.65),
        ([(-7.8, -2.5), (-6.7, -2.5), (-6.5, -5.2), (-7.4, -5.6)], 3.35),
        ([(-0.2, 1.1), (2.0, 0.7), (3.4, 0.2), (3.6, -2.5), (2.2, -2.7), (1.9, -1.2), (0.7, -0.6), (-0.4, 0.1)], 4.55),
        ([(1.1, -3.3), (2.7, -3.2), (2.5, -7.0), (0.95, -7.3), (0.8, -5.4)], 3.95),
        ([(-4.4, -7.5), (-3.0, -7.9), (-1.5, -7.7), (0.9, -7.6), (1.3, -8.8), (-0.6, -9.5), (-2.2, -10.0), (-4.0, -9.2)], 4.05)]
SENTIERI = [[(11.5, 23.0), (8.0, 18.8), (4.6, 15.2), (1.6, 12.4), (0.4, 9.8), (0.2, 6.8), (1.5, 3.6), (0.6, 1.9), (-1.6, 0.6), (-3.3, -0.4), (-3.4, -2.6), (-1.6, -5.2)], [(-3.6, -4.0), (-5.8, -6.4), (-8.4, -7.4), (-12.5, -9.2)]]
FILE = [([(-2.2, 9.9), (0.8, 12.9), (4.0, 16.4), (8.2, 20.4)], 0.33), ([(2.6, 11.9), (5.6, 14.9), (8.4, 17.9), (11.0, 21.0)], 0.30), ([(3.6, 9.9), (9.8, 5.4), (15.6, 1.2)], 0.17)]
ter = tc.terreno(ID)
N1, N2, N3 = roccia.Rumore(31), roccia.Rumore(32), roccia.Rumore(33)


def gonna(X, Y):
    """quanto si allarga il pietrame, a seconda del lato: nove metri a nord, quattro e mezzo verso il mare."""
    a = np.arctan2(Y + 4.0, X + 2.2)
    return 6.8 + 2.0 * np.maximum(0, np.sin(a)) - 2.3 * np.maximum(0, -np.sin(a)) + 0.6 * np.minimum(0, np.cos(a)) * -1 + 1.0 * N1(np.cos(a) * 1.7 + 5, np.sin(a) * 1.7 + 5)


def quota(X, Y):
    d = firma(PIEDE, X, Y)
    t = np.clip(-d / gonna(X, Y), 0, 1.25)
    fuori = np.where(t < 1, 3.0 * np.maximum(0, 1 - t) ** 1.35, -(t - 1) * 2.4)
    dentro = 2.72 + 0.30 * np.exp(-((d - 0.6) / 1.0) ** 2)
    h = np.where(d > 0, dentro, fuori)
    s = distanza(SENTIERI, X, Y, False)
    m = np.max([firma(g, X, Y) for g, _ in MURI], axis=0)
    h = h + 0.55 * liscio(-1.5, 0.0, m) * (0.8 + 0.6 * N1(X / 1.9, Y / 1.9, 6.0)) * liscio(0.6, 1.8, s)
    grezzo = 0.17 * N2(X / 1.3, Y / 1.3) + 0.12 * N1(X / 0.6, Y / 0.6, 4.0) + 0.20 * N1(X / 3.1, Y / 3.1, 8.0)
    return h + grezzo * liscio(0.4, 1.3, s) * liscio(1.15, 0.8, t) * liscio(3.2, 1.0, np.where(d > 0, d, 0)) - 0.10 * liscio(1.0, 0.3, s) * (t < 1)


def h1(x, y):
    return float(quota(np.array([[x]], float), np.array([[y]], float))[0, 0])


def suolo(x, y):
    """il più alto fra il cumulo e il prato del gioco."""
    return max(ter(x, -y), h1(x, y))


def solo_urto(v, f):
    o = len(scultura._COLL["v"])
    scultura._COLL["v"].extend([tuple(p) for p in np.asarray(v).tolist()])
    scultura._COLL["f"].extend([[i + o for i in q] for q in np.asarray(f).tolist()])


def posa(v, t, m):
    for k in sorted(set(m)):
        i = np.nonzero(m == k)[0]
        usati, nuovi = np.unique(t[i], return_inverse=True)
        kit.add(k, [tuple(p) for p in v[usati].tolist()], nuovi.reshape(-1, 3).tolist())


def lontano(v, t, m):
    for k in sorted(set(m)):
        scultura.lontano(k, [tuple(p) for p in v.tolist()], t[m == k].tolist())


def erba(x, y):
    """chiazze d'erba sul cumulo: attorno al sentiero, sulle cime e verso il prato; niente sul pietrame di levante e di ponente."""
    d = firma(PIEDE, x, y)
    s = distanza(SENTIERI, x, y, False)
    t = -d / gonna(x, y)
    return 1.2 * N1(x / 2.6, y / 2.6, 11.0) + 0.8 * N2(x / 1.1, y / 1.1, 12.0) + 1.0 * liscio(2.4, 0.9, s) - 0.95 + 1.7 * liscio(0.86, 1.02, t) + 0.8 * (d > 0) * liscio(2.0, 0.6, d)


def sentiero(x, y):
    return 0.55 + 1.9 * liscio(1.2, 2.6, firma(PIEDE, x, y)) - distanza(SENTIERI, x, y, False) + 0.30 * N1(x / 1.6, y / 1.6, 21.0)


def cumulo():
    p = 0.42
    x, y = np.arange(-19, 14.5, p), np.arange(-18.5, 13.5, p)
    X, Y = np.meshgrid(x, y, indexing="ij")
    Z, nx, ny = quota(X, Y), len(x), len(y)
    v = np.stack([X, Y, Z], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"))
    a, b, c, e = i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1
    t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    t = t[v[t][:, :, 2].max(1) > -0.14]                     # quello che resta sotto il prato non serve
    vu, tu = roccia.alleggerisci(v, t, 1500)
    solo_urto(vu, tu)
    v, t = roccia.alleggerisci(v, t, 7500)
    tutti = np.ones(len(t), bool)
    for s in (erba, sentiero):
        v, t = roccia.taglia_su(v, t, s(v[:, 0], v[:, 1]), np.ones(len(t), bool))
    c = v[t].mean(1)
    m = np.full(len(t), RO, object)
    m[erba(c[:, 0], c[:, 1]) > 0] = ER
    m[sentiero(c[:, 0], c[:, 1]) > 0] = PA
    posa(v, t, m)


def muri():
    """i mozziconi: conci rimasti in fila sulle facce, rotti a denti in cima e mangiati ai bordi."""
    h = 0.16
    u, w, z = np.arange(-9.2, 5.0, h), np.arange(-11.4, 3.7, h), np.arange(1.2, 5.3, h)
    U, W, Z = np.meshgrid(u, w, z, indexing="ij")
    corso = np.floor(Z / 0.32 + 0.01)
    denti = lambda a, passo, seme: N1(np.floor(a / passo) * 0.73 + seme, corso * 0.71, seme)
    f = np.full(U.shape, -9.0)
    for i, (giro, cima) in enumerate(MURI):
        d = firma(giro, U[:, :, 0], W[:, :, 0])[:, :, None] - 0.13 * (Z - 3.2)
        d = d + 0.24 * denti(U + 0.8 * W, 0.55, 1.0 + i) + 0.16 * denti(U - W, 0.55, 4.0 + i) + 0.16 * N3(U / 0.55, W / 0.55, Z / 0.4) + 0.20 * N1(U / 1.5, W / 1.5, Z / 1.1) - 0.06
        gradino = N1(np.floor(U / 0.55) * 0.67, np.floor(W / 0.55) * 0.67, 2.0 + i)
        alto = cima - 0.32 * np.round(np.clip(2.6 * liscio(1.0, 0.0, firma(giro, U, W)) * (0.55 + 0.9 * gradino), 0, 4)) + 0.16 * N2(U / 0.8, W / 0.8, 3.0)
        f = np.maximum(f, np.minimum(d, alto - Z))
    for x, y, q, r in ((-5.3, 2.2, 3.35, 0.55), (-6.9, 1.7, 2.9, 0.40), (-0.2, 1.3, 3.2, 0.42), (2.9, -5.2, 3.0, 0.45), (-7.9, -0.9, 3.4, 0.4)):     # buche dove i conci sono caduti
        f = np.minimum(f, np.sqrt((U - x) ** 2 + (W - y) ** 2 + ((Z - q) * 1.2) ** 2) - r - 0.12 * N3(U * 2, W * 2, Z * 2))
    v, q = roccia.superficie(f.astype(np.float32), u[0], w[0], z[0], h, h)
    vu, tu = roccia.alleggerisci(v, q, 700)
    solo_urto(vu, tu)
    for tris, metti in ((10500, posa), (3200, lontano)):    # da lontano una versione semplice: a pezzetti si bucherebbe
        vf, tf = roccia.alleggerisci(v, q, tris)
        c = vf[tf].mean(1)
        tf = tf[c[:, 2] > quota(c[:, 0], c[:, 1]) - 0.35]   # via quello che è sepolto
        n, c = roccia.normali(vf, tf), vf[tf].mean(1)
        m = np.full(len(tf), MU, object)
        m[(n[:, 2] > 0.72) & (N1(c[:, 0] / 1.2, c[:, 1] / 1.2, 4.0) > -0.35)] = EM
        metti(vf, tf, m)


# ---- pietre --------------------------------------------------------------------------------------------------------------------
_t = (1 + math.sqrt(5)) / 2
ICO = [(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]
FACCE = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10],
         [8, 6, 7], [9, 8, 1]]


def sasso(caso, x, y, z, r, mat=None):
    """una pietra del crollo: venti facce storte, più larga che alta, mezza affondata."""
    a, b, g = r * caso.uniform(0.75, 1.3), r * caso.uniform(0.65, 1.0), caso.uniform(0, 6.3)
    e, c, s = r * caso.uniform(0.55, 0.85), math.cos(g), math.sin(g)
    v = []
    for p, q, w in ICO:
        k = caso.uniform(0.72, 1.12) / 1.9
        v.append((x + (p * a * c - q * b * s) * k, y + (p * a * s + q * b * c) * k, z + w * e * k))
    kit.add(mat or caso.choice((S1, S2, S2, S2, S3)), v, FACCE)


def pietre(quante):
    caso, posti = random.Random(7), []
    prova = 0
    while len(posti) < quante and prova < 60000:            # il crollo: pietre fitte su tutti i fianchi, più grosse in basso
        prova += 1
        x, y = caso.uniform(-17, 13), caso.uniform(-17, 12.5)
        X, Y = np.array([[x]]), np.array([[y]])
        d = float(firma(PIEDE, X, Y)[0, 0])
        t = -d / float(gonna(X, Y)[0, 0])
        if d > 0.2 or t > 1.12 or (t > 0.96 and caso.random() < 0.7) or float(distanza(SENTIERI, X, Y, False)[0, 0]) < 0.75:
            continue
        if float(erba(X, Y)[0, 0]) > 0.15 and caso.random() < 0.80:
            continue
        r = caso.uniform(0.16, 0.30) + (0.22 * caso.random() ** 2 if t > 0.3 else 0.0)
        if any((x - a) ** 2 + (y - b) ** 2 < (0.60 * (r + q)) ** 2 for a, b, q in posti):
            continue
        posti.append((x, y, r))
        sasso(caso, x, y, h1(x, y) + r * 0.12, r)
    for p, r in FILE:                                       # le file di massi lungo il sentiero e attraverso il prato
        for (xa, ya), (xb, yb) in zip(p, p[1:]):
            L, s = math.hypot(xb - xa, yb - ya), 0.0
            while s < L:
                q = r * caso.uniform(0.6, 1.5)
                x, y = xa + (xb - xa) * s / L + caso.uniform(-0.12, 0.12), ya + (yb - ya) * s / L + caso.uniform(-0.12, 0.12)
                sasso(caso, x, y, suolo(x, y) + q * 0.25, q)
                s += q * caso.uniform(1.5, 2.6)
    grossi = [(3.9, 13.6, 0.75), (6.0, 15.6, 0.62), (7.3, 16.6, 0.55), (-9.5, 11.5, 0.5), (11.9, -5.6, 0.6), (13.1, -5.9, 0.42), (14.8, -16.0, 0.6), (-15.9, -5.9, 0.45), (13.0, 9.0, 0.35), (-5.5, 15.8, 0.4), (-13.0, 6.0, 0.4)]
    for x, y, r in grossi:
        sasso(caso, x, y, suolo(x, y) + r * 0.35, r, S2)
        solo_urto([(x + r * 0.8 * a, y + r * 0.8 * b, z) for z in (-0.3, r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[3, 2, 1], [3, 1, 0], [4, 5, 6], [4, 6, 7]] + [q for i in range(4) for q in ([i, (i + 1) % 4, 4 + (i + 1) % 4], [i, 4 + (i + 1) % 4, 4 + i])])
    for _ in range(60):                                     # sassi sparsi nel prato
        a, r = caso.uniform(0, 6.3), caso.uniform(12.5, 21)
        x, y = -1 + r * math.cos(a), -3 + r * math.sin(a)
        if y > -14 and float(distanza(SENTIERI, np.array([[x]]), np.array([[y]]), False)[0, 0]) > 1:
            sasso(caso, x, y, suolo(x, y) + 0.03, caso.uniform(0.10, 0.24))
    print("pietre del crollo:", len(posti))


def verde():
    class M:
        pass
    m = M()
    m.VI, m.VF = VI, VF
    kit.frame[:] = QUADRO
    for i, (x, y, r, h) in enumerate(((5.0, -12.6, 0.8, 0.7), (6.3, -14.0, 0.9, 0.8), (-11.2, -11.9, 0.8, 0.7), (-10.5, 3.6, 0.7, 0.6), (2.0, -13.9, 0.6, 0.5), (-8.6, 2.6, 0.75, 0.8), (3.9, 1.0, 0.5, 0.5), (3.0, -8.4, 0.6, 0.5), (-13.8, -10.6, 0.9, 0.7))):
        tc.cespo(m, x, -y, r, h, 20 + i, int(90 + 120 * r), z0=suolo(x, y) - 0.05)
    caso = random.Random(4)                                 # sterpi secchi sulle cime dei muri
    for x, y, z, n in ((-6.4, 0.4, 4.45, 16), (-5.6, 1.2, 4.5, 12), (-7.0, -0.8, 4.3, 9), (2.6, -0.6, 4.35, 10), (1.0, 0.4, 4.3, 7), (-1.2, -8.8, 3.85, 9), (1.8, -5.0, 3.8, 6)):
        for _ in range(n):
            a, b = x + caso.uniform(-0.5, 0.5), y + caso.uniform(-0.5, 0.5)
            l, g, e = caso.uniform(0.30, 0.62), caso.uniform(0, 6.3), caso.uniform(0.10, 0.45)
            p, q = (a, z - 0.25, -b), (a + l * e * math.cos(g), z - 0.05 + l, -b + l * e * math.sin(g))
            kit.tube(SE, p, q, 0.012, 0.005, seg=3)
            k = [p[j] + (q[j] - p[j]) * 0.6 for j in range(3)]
            kit.tube(SE, k, (k[0] + 0.16 * math.cos(g + 1.2), k[1] + 0.20, k[2] + 0.16 * math.sin(g + 1.2)), 0.008, 0.004, seg=3)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    cumulo()
    muri()
    pietre(700 if bozza else 1500)
    verde()
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_via"] = 0.62, ",".join((VF, SE, MU, EM))
    ob["lod1_fermi"] = ",".join((RO, ER, PA))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    scultura.vesti(ob, texture("castiglione_", 1561))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def texture(prefisso, seme):
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    return scultura.pietre_texture(prefisso, seme, {
        MU: ("conci", 256, 8, 5, 0.13, 0.84, 0.20), RO: ("rumore", 256, 0.22, 0.10), ER: ("rumore", 256, 0.20, 0.08), EM: ("rumore", 256, 0.20, 0.08), PA: ("rumore", 256, 0.09, 0.02), S1: rumore(0.12, 0.05), S2: rumore(0.13, 0.05),
        S3: rumore(0.14, 0.05), VI: rumore(0.20, 0.05), VF: rumore(0.18, 0.0), SE: rumore(0.08, 0.0)})


if __name__ == "__main__":
    main()
