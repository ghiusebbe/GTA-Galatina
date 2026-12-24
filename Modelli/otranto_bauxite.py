"""
Cava di bauxite di Otranto: la conca di terra rossa col laghetto verde smeraldo, i calanchi, il canneto e i viottoli. Modello nuovo di dicembre 2026.

    blender -b Modelli/otranto_bauxite.blend --python Modelli/otranto_bauxite.py
    blender -b Modelli/otranto_bauxite.blend --python Tools/blender_landmark.py -- esporta

Il terreno passa per tutte le curve, le scarpate e i viottoli della Carta Tecnica (Tools/sorgenti/otranto_bauxite/misure.json); i solchi li scava
l'acqua (`erosione`: pioggia finta che scende lungo la pendenza); terra rossa, ocra, pietra chiara ed erba stanno dove le mostra la foto aerea.
La conca riempie un buco nel terreno del gioco (`scavo`) e agli orli si raccorda con rilievo.bytes: se il rilievo cambia lì attorno va rilanciata
la ricetta. L'acqua non è nel modello: la mette il gioco (campo `lago` di world.json, World/Laghi.cs), così ci si nuota.
Alberi, canne e cespugli sono `arredi` del luogo: `-- arredi` riscrive in world.json arredi, lago, scavo e clearArea.

Coordinate della ricetta: metri da 40.132133, 18.501062 (x est, y nord), z = quota sul mare vera; nel gioco tutto sta SU metri più in alto.
"""
import json
import math
import os
import re
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roca_poesia as P  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
from roccia import distanza, firma, liscio  # noqa: E402

ID = "otranto_bauxite"
MIS = json.load(open(os.path.join(P.RADICE, "Tools/sorgenti/otranto_bauxite/misure.json"), encoding="utf-8"))
GIOCO = (11445.0, -2850.0)                                      # dove cade lo zero della ricetta nel mondo del gioco
SU = 30.0                                                       # il pianoro del gioco sta 30 m più in alto della cava vera
PUNTO = (-216.0, 24.0)                                          # il punto del luogo: in fondo alla sterrata, a terra
ACQUA = 26.1
LAGO, CANNETO = [tuple(p) for p in MIS["lago"]], [tuple(p) for p in MIS["canneto"]]
CENTRO, MEZZO = (-38.0, 0.0), (172.0, 112.0)
ovale = lambda k, n=48: [(CENTRO[0] + (MEZZO[0] + k) * math.cos(t), CENTRO[1] + (MEZZO[1] + k) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
SCAVO = ovale(0)
ORLO = 3.6                                                      # m di modello stesi sopra il terreno del gioco, attorno al buco
# viottoli veri: da ponente fino al piazzale a nord, la discesa alla riva di levante, il giro del cumulo
VIOTTOLI = [[(-216, 10), (-200, 13), (-180, 24), (-150, 48), (-127, 70), (-112, 83), (-97, 92), (-75, 92), (-52, 89), (-34, 81), (-12, 80), (5, 77), (24, 71), (50, 63), (75, 53), (98, 39),
             (116, 22), (123, 8), (121, -20), (112, -48), (98, -61), (75, -61), (55, -54), (38, -48), (26, -40), (18, -25), (10, -13), (4, -12)],
            [(24, 71), (30, 51), (27, 39), (19, 25), (14, 12), (9, 2), (7, -6), (4, -12)]]
RO, OC, CH, ER, PI, RI, FO = "baux_rossa", "baux_ocra", "baux_chiara", "baux_erba", "baux_pista", "baux_riva", "baux_fondo"
kit.COLORS.update({RO: (0.58, 0.25, 0.17), OC: (0.70, 0.40, 0.25), CH: (0.78, 0.67, 0.52), ER: (0.55, 0.48, 0.32), PI: (0.74, 0.50, 0.36), RI: (0.40, 0.37, 0.21), FO: (0.33, 0.40, 0.28)})
kit.TILE.update({RO: 7.0, OC: 7.0, CH: 6.0, ER: 9.0, PI: 5.0, RI: 4.0, FO: 7.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (RO, OC, CH, ER, PI, RI, FO)
N1, N2, N3 = roccia.Rumore(51), roccia.Rumore(52), roccia.Rumore(53)

XA, YA = np.arange(-216, 141, 1.0), np.arange(-118, 119, 1.0)
GX, GY = np.meshgrid(XA, YA, indexing="ij")


def terreno(x, y):
    """quota del terreno del gioco (Rilievo.Interpola), già riportata a quella vera della cava."""
    gx, gz = (np.asarray(x) + GIOCO[0] - P.X0) / P.CELLA, (np.asarray(y) + GIOCO[1] - P.Z0) / P.CELLA
    i, j = np.floor(gx).astype(int), np.floor(gz).astype(int)
    fx, fz = gx - i, gz - j
    a, b, c, d = P._h[j, i], P._h[j, i + 1], P._h[j + 1, i], P._h[j + 1, i + 1]
    return np.where(fx >= fz, a + (b - a) * fx + (d - b) * fz, a + (d - c) * fx + (c - a) * fz) - SU


def leggi(G, x, y):
    """valore di una griglia da 1 m in punti qualsiasi."""
    u, v = np.clip(np.asarray(x) - XA[0], 0, len(XA) - 1.001), np.clip(np.asarray(y) - YA[0], 0, len(YA) - 1.001)
    i, j = u.astype(int), v.astype(int)
    f, g = u - i, v - j
    return G[i, j] * (1 - f) * (1 - g) + G[i + 1, j] * f * (1 - g) + G[i, j + 1] * (1 - f) * g + G[i + 1, j + 1] * f * g


def sfuma(a, volte=1):
    for _ in range(volte):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * a) / 6
    return a


def carta():
    """quote vere su una griglia da 1 m: passano per ogni linea della carta e in mezzo si tendono come un telo."""
    q = [p for p in MIS["punti"]]
    for l in MIS["curve"]:
        for a, b in zip(l[1:], l[2:]):
            n = max(1, int(math.dist(a[:2], b[:2]) / 0.7))
            q += [[a[k] + (b[k] - a[k]) * i / n for k in range(3)] for i in range(n)]
    q = np.array(q)
    # terra del gioco attorno: dove la carta non arriva
    h = None
    for s in (16, 8, 4, 2, 1):
        nx, ny = (len(XA) + s - 1) // s, (len(YA) + s - 1) // s
        i, j = np.round((q[:, 0] - XA[0]) / s).astype(int), np.round((q[:, 1] - YA[0]) / s).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < nx) & (j < ny)
        z, n = np.zeros((nx, ny)), np.zeros((nx, ny))
        np.add.at(z, (i[ok], j[ok]), q[ok, 2])
        np.add.at(n, (i[ok], j[ok]), 1)
        fissi = n > 0
        z = z / np.maximum(n, 1)
        if h is None:
            h = np.full((nx, ny), q[:, 2].mean())
        else:
            h = np.repeat(np.repeat(h, 2, 0), 2, 1)[:nx, :ny]
        for _ in range(260 if s > 1 else 160):
            h = np.where(fissi, z, sfuma(h))
    p = np.pad(h, 1, mode="edge")                                                  # via le punte dove due linee della carta non vanno d'accordo
    h = np.median(np.stack([p[1 + a:nx + 1 + a, 1 + b:ny + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]), 0)
    return sfuma(h, 2)


def costoni(h, dove):
    """i costoni tondi della parete sud, in fila come canne d'organo: la parete avanza e rientra lungo il giro della conca."""
    dx, dy = GX + 30, GY + 16
    r = np.hypot(dx, dy) + 1e-6
    s = np.arctan2(dy, dx) * 48 + 2.2 * N1(GX / 13, GY / 13, 4)
    gola = np.abs(np.sin(math.pi * s / 7.5)) ** 0.55 * (0.75 + 0.35 * N2(s / 9, 0.5, 2))    # 0 nella gola, 1 sul dorso
    avanti = 4.6 * (0.62 - gola) * dove
    return leggi(h, GX + dx / r * -avanti, GY + dy / r * -avanti)


def tinte():
    """quanto conta ogni colore di terra (0-1) su una griglia da 1 m, dalla foto aerea; sotto gli alberi continua quello che c'è attorno."""
    x0, x1, y0, y1 = MIS["riquadro"]
    A = np.array([list(r) for r in MIS["classi"]])[::-1].T                        # [x, y]
    vale = sfuma((A != "a").astype(float), 2) + 1e-3
    out = {}
    for _ in range(12):                                                            # il buco sotto le chiome si riempie dai bordi
        vuoto = A == "a"
        if not vuoto.any():
            break
        p = np.pad(A, 1, constant_values="a")
        for a, b in ((0, 1), (2, 1), (1, 0), (1, 2)):
            q = p[a:a + A.shape[0], b:b + A.shape[1]]
            A = np.where((A == "a") & (q != "a"), q, A)
    for k in "roce":
        g = sfuma((A == k).astype(float), 2) / vale
        u, v = np.clip((GX - x0) / 2 - 0.5, 0, A.shape[0] - 1.001), np.clip((GY - y0) / 2 - 0.5, 0, A.shape[1] - 1.001)
        i, j = u.astype(int), v.astype(int)
        f, w = u - i, v - j
        out[k] = g[i, j] * (1 - f) * (1 - w) + g[i + 1, j] * f * (1 - w) + g[i, j + 1] * (1 - f) * w + g[i + 1, j + 1] * f * w
    return out


def erosione(h, dove, volte=18, k=0.10, massimo=3.0):
    """pioggia finta: l'acqua scende al vicino più basso, si somma e scava; i crinali fra un solco e l'altro restano alla loro quota."""
    nx, ny = h.shape
    base = h
    h = h + (0.75 * N1(GX / 4.3, GY / 4.3) + 0.30 * N2(GX / 1.9, GY / 1.9)) * dove
    I = np.arange(nx * ny).reshape(nx, ny)
    passi = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for _ in range(volte):
        p, ip = np.pad(h, 1, mode="edge"), np.pad(I, 1, mode="edge")
        S = np.stack([(h - p[1 + a:nx + 1 + a, 1 + b:ny + 1 + b]) / math.hypot(a, b) for a, b in passi])
        G = np.stack([ip[1 + a:nx + 1 + a, 1 + b:ny + 1 + b] for a, b in passi])
        m = S.argmax(0)
        s = np.take_along_axis(S, m[None], 0)[0].clip(0)
        g = np.where(s > 0, np.take_along_axis(G, m[None], 0)[0], -1).ravel().tolist()
        area = np.ones(nx * ny).tolist()
        for i in np.argsort(-h, axis=None).tolist():
            if g[i] >= 0:
                area[g[i]] += area[i]
        area = np.minimum(np.array(area).reshape(nx, ny), 160)
        h = h - np.minimum(k * np.sqrt(area) * np.minimum(s, 1.6), 0.30) * dove
        h = h + (sfuma(h) - h) * 0.16 * dove
        h = np.maximum(h, base - massimo)
    return h


def lungo(h):
    """i viottoli: fondo liscio e largo da passarci, quota presa lungo il cammino."""
    d_tutti = np.full(h.shape, 99.0)
    for via in VIOTTOLI:
        q = np.array(via, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        t = np.arange(0, L[-1], 1.0)
        x, y = np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])
        k = np.ones(9) / 9
        for _ in range(3):                                                         # curve morbide
            x[4:-4], y[4:-4] = np.convolve(x, k, "valid"), np.convolve(y, k, "valid")
        z = leggi(h, x, y)
        z0 = z.copy()
        for _ in range(11):
            z = np.convolve(np.pad(z, 4, mode="edge"), k, "valid")
        z = z + (z0 - z) * np.interp(t, [0, 8, L[-1] - 8, L[-1]], [1, 0, 0, 1])
        d, zz = np.full(h.shape, 99.0), np.zeros(h.shape)
        for a, b, c in zip(x, y, z):
            i0, j0 = int(a - XA[0]), int(b - YA[0])
            f = (slice(max(0, i0 - 7), i0 + 9), slice(max(0, j0 - 7), j0 + 9))
            e = np.hypot(GX[f] - a, GY[f] - b)
            m = e < d[f]
            d[f], zz[f] = np.where(m, e, d[f]), np.where(m, c, zz[f])
        h = h + (zz - h) * liscio(4.6, 1.7, d) * (d < 90)
        d_tutti = np.minimum(d_tutti, d)
    return h, d_tutti


def conca():
    """quota di ogni metro e, per ogni colore, quanto conta."""
    h, T = carta(), tinte()
    dl = firma(LAGO, GX, GY)                                                       # positivo dentro l'acqua
    gx, gy = np.gradient(sfuma(h, 6))
    pend = np.hypot(gx, gy)
    orlo = firma(SCAVO, GX, GY)
    nudo = np.clip(T["r"] + 0.8 * T["o"] + 0.3 * T["c"], 0, 1)
    # i fianchi ripidi della conca, che dall'alto la foto mostra di taglio: terra ocra in alto, rossa sotto
    vicino = liscio(62, 40, -dl) * liscio(0.42, 0.75, pend) * liscio(-10, -26, GY + 0.10 * (GX + 30)) * liscio(22, 12, GX)
    dove = np.clip(nudo * liscio(0.10, 0.35, pend) + vicino, 0, 1) * liscio(1.0, 4.0, -dl) * liscio(16, 32, orlo)
    h = costoni(h, sfuma(vicino, 6))
    h = erosione(h, dove)
    h, dv = lungo(h)
    w = liscio(2.0, 34.0, orlo)
    t = terreno(GX, GY)
    h = t + (h - t) * w + (0.16 * N1(GX / 5, GY / 5, 3.3) + 0.09 * N2(GX / 2, GY / 2, 8.1)) * liscio(0, 8, orlo) * liscio(1.5, 4.0, dv)
    h += 0.17 * liscio(4.0, 0.5, orlo)                                              # sopra la terra del gioco, mai sotto
    h -= 0.72 * liscio(-1.6, -ORLO, orlo)                                           # e l'ultimo palmo si infila sotto
    riva = np.maximum(h, ACQUA + 0.10 + 0.05 * np.maximum(0, -dl))                  # fuori dal pelo dell'acqua non c'è acqua
    fondo = ACQUA - 0.25 - 0.62 * np.maximum(0, dl) + 0.25 * N1(GX / 4, GY / 4, 9.0) * liscio(1, 4, dl)
    h = np.where(dl > 0, np.maximum(fondo, ACQUA - 6.0 + 0.4 * N2(GX / 7, GY / 7)), riva)
    k = {OC: T["o"] * 1.25 + 1.30 * vicino * liscio(3.0, 8.0, h - ACQUA + 3.5 * N1(GX / 6, GY / 6, 21) + 3.0 * liscio(-60, 0, GX)), RO: T["r"] * 1.35 + 0.95 * vicino, CH: T["c"] * 1.9, ER: T["e"] * 0.80 + 0.16 * N3(GX / 3.0, GY / 3.0, 2) + 0.10 * N2(GX / 1.4, GY / 1.4, 6)}
    k[CH] = np.maximum(k[CH], 1.3 * liscio(3.4, 1.8, h - ACQUA + 1.1 * N2(GX / 6, GY / 6, 5)) * liscio(0.45, 0.8, pend) * liscio(-14, -26, GY + 0.1 * GX) * (dl < 0))
    for i, m in enumerate((RO, OC, CH)):
        k[m] = k[m] + 0.22 * N2(GX / 2.2, GY / 2.2, 30 + 7 * i) * (k[m] > 0.05)
    k[ER] = np.where(orlo < 9, 2.0, k[ER])                                          # al bordo sempre erba, come fuori
    k[RI] = 1.2 * liscio(-1.2, 1.2, firma(CANNETO, GX, GY)) * (dl < 0.5)
    k[PI] = 2.2 * liscio(2.6, 1.5, dv + 0.5 * N1(GX / 3, GY / 3, 12)) + 0.0
    k[FO] = 5.0 * liscio(-0.7, 0.7, dl)
    return h, k, dict(pend=pend, orlo=orlo, dv=dv, dl=dl, nudo=np.clip(nudo + vicino, 0, 1))


def posa(v, t, m):
    for k in sorted(set(m)):
        i = np.nonzero(m == k)[0]
        usati, nuovi = np.unique(t[i], return_inverse=True)
        kit.add(k, [tuple(p) for p in v[usati].tolist()], nuovi.reshape(-1, 3).tolist())


def pelle(h, K, altro, molti=30000, pochi=9000):
    nx, ny = h.shape
    tieni = altro["orlo"] > -ORLO
    num = np.arange(nx * ny).reshape(nx, ny)
    q = np.stack([num[:-1, :-1], num[1:, :-1], num[1:, 1:], num[:-1, 1:]], -1)
    buoni = tieni[:-1, :-1] & tieni[1:, :-1] & tieni[1:, 1:] & tieni[:-1, 1:]
    q = q[buoni]
    usati, nuovi = np.unique(q, return_inverse=True)
    v = np.stack([GX.ravel(), GY.ravel(), h.ravel()], 1)[usati]
    q = nuovi.reshape(-1, 4)
    pesi = np.clip(0.15 + 0.75 * altro["nudo"] + 0.2 * liscio(4, 2, altro["dv"]), 0, 0.9) * (altro["dl"] < 1.5)
    vf, tf = roccia.alleggerisci(v, q, molti, pesi.ravel()[usati])
    vu, tu = roccia.alleggerisci(v, q, pochi)
    ordine = [FO, PI, RI, CH, OC, RO, ER]
    for i, k in enumerate(ordine[:-1]):                                             # il confine di ogni colore è una linea, non i denti dei triangoli
        s = K[k] - np.max([K[j] for j in ordine if j != k], axis=0)
        vf, tf = roccia.taglia_su(vf, tf, leggi(s, vf[:, 0], vf[:, 1]))
    c = vf[tf].mean(1)
    val = np.stack([leggi(K[k], c[:, 0], c[:, 1]) for k in ordine])
    posa(vf, tf, np.array(ordine, object)[val.argmax(0)])
    P.solo_urto([tuple(p) for p in vu.tolist()], tu.tolist())


def arredi(h, altro):
    """alberi e cespugli dove li mostra la foto aerea, canne nel canneto della carta: "nome:x,z,scala,giro,su" dal punto del luogo."""
    rng = np.random.default_rng(40)
    out = []

    def metti(nome, x, y, s, giu=0.0):
        su = float(leggi(h, x, y) - terreno(x, y)) - giu
        out.append(f"{nome}:{x - PUNTO[0]:.1f},{y - PUNTO[1]:.1f},{s:.2f},{int(rng.integers(0, 360))},{su:.2f}")
    libero = lambda x, y, m: leggi(altro["orlo"], x, y) > 4 and leggi(altro["dv"], x, y) > m and leggi(altro["dl"], x, y) < -1.5
    for x, y, r in MIS["alberi"]:
        if not libero(x, y, 2.4) or firma(CANNETO, np.array([x]), np.array([y]))[0] > -2:
            continue
        if r >= 3.0:
            if rng.random() < 0.35:                                                 # pini d'Aleppo: chiome basse e tonde
                metti("pino_%d" % rng.integers(1, 3), x, y, min(r, 4.5) / 5.6 * rng.uniform(0.85, 1.0), 0.15)
            else:
                metti("leccio_%d" % rng.integers(1, 3), x, y, min(r, 4.2) / 3.1 * rng.uniform(0.85, 1.0), 0.35)
        elif r >= 2.0:
            metti("leccio_%d" % rng.integers(1, 3), x, y, r / 3.1 * rng.uniform(0.85, 1.0), 0.1)
        else:
            metti("arbusto_lentisco_%d" % rng.integers(1, 3), x, y, r / 0.8, 0.05)
    # canne: a ciuffi larghi, fitte verso l'acqua
    ps, n = [], 0
    for x, y in zip(rng.uniform(-84, 14, 9000), rng.uniform(-62, 42, 9000)):
        c, l = firma(CANNETO, np.array([x]), np.array([y]))[0], leggi(altro["dl"], x, y)
        if not (c > 0.3 or (-2.6 < l < -0.6 and (x < -55 or y > 5))) or l > -0.5 or leggi(altro["dv"], x, y) < 2.8 or math.dist((x, y), (4, -12)) < 6:
            continue
        if all(math.dist((x, y), p) > (1.45 if l > -4 else 2.0) for p in ps):
            ps.append((x, y))
            metti("canne_%d" % rng.integers(1, 3), x, y, rng.uniform(0.75, 1.25), 0.1)
    n = len(ps)
    k = 0
    for x, y in zip(rng.uniform(-205, 130, 4000), rng.uniform(-108, 108, 4000)):    # ciuffi di erba e lentisco sui bordi e sui cumuli
        if k >= 90:
            break
        if libero(x, y, 2.6) and leggi(altro["nudo"], x, y) < 0.25 and leggi(altro["pend"], x, y) < 0.8:
            metti("erba_secca" if k % 3 else "arbusto_lentisco_%d" % rng.integers(1, 3), x, y, rng.uniform(0.8, 1.5), 0.05)
            k += 1
    print("arredi:", len(out), "di cui canne", n)
    return ";".join(out)


def scrivi(h, altro):
    f = os.path.join(P.RADICE, "Assets/Salento/Resources/Salento/world.json")
    righe = open(f, encoding="utf-8").read().split("\n")
    i = next(k for k, l in enumerate(righe) if '"id": "%s"' % ID in l)
    rel = lambda p: ";".join(f"{x - PUNTO[0]:.1f},{y - PUNTO[1]:.1f}" for x, y in p)
    l = re.sub(r', "(arredi|lago)": ("[^"]*"|\{[^}]*\})', "", righe[i])
    l = re.sub(r'"scavo": "[^"]*"', '"scavo": "%s"' % rel(SCAVO), re.sub(r'"clearArea": "[^"]*"', '"clearArea": "%s"' % rel(ovale(7)), l))
    zp = float(terreno(*PUNTO))
    coda = "," if l.rstrip().endswith(",") else ""
    l = l.rstrip().rstrip(",").rstrip()[:-1].rstrip() + ', "lago": { "giro": "%s", "quota": %.2f }, "arredi": "%s" }%s' % (rel(LAGO), ACQUA - zp, arredi(h, altro), coda)
    righe[i] = l
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(righe))
    json.loads("\n".join(righe))


def texture():
    rng = np.random.default_rng(1940)
    N = roccia.nuvole
    img = {}

    def base(m, a, b, c):
        return np.ones((256, 256, 3)) * np.array(kit.COLORS[m]) * (1 + a * N(rng, 256, 900) + b * N(rng, 256, 40) + rng.uniform(-c, c, (256, 256)))[..., None]
    salva = lambda m, t: img.__setitem__(m, roccia.immagine(m, t, os.path.join(kit.HERE, "textures")))
    t = base(RO, 0.07, 0.06, 0.05)                                                  # terra rossa: grumi, vene violacee, sassolini di bauxite più scuri
    t = np.where((N(rng, 256, 500) > 1.1)[..., None], t * np.array((1.10, 1.22, 1.20)), t)
    t[N(rng, 256, 5) > 1.7] *= 0.74
    t[N(rng, 256, 4) > 2.1] *= 1.22
    salva(RO, t)
    t = base(OC, 0.06, 0.06, 0.04)
    t = np.where((N(rng, 256, 700) > 0.9)[..., None], t * np.array((0.93, 0.80, 0.74)), t)
    t[N(rng, 256, 5) > 1.9] *= 0.82
    salva(OC, t)
    t = base(CH, 0.06, 0.08, 0.05)                                                  # breccia di calcare: blocchetti chiari nella terra
    s = N(rng, 256, 22)
    t = np.where((s < -0.55)[..., None], t * np.array((0.95, 0.84, 0.76)), t)
    t[np.abs(s + 0.55) < 0.10] *= 0.90
    salva(CH, t)
    t = base(ER, 0.07, 0.09, 0.07)                                                  # gariga: erba secca, cuscini verdi, pietra e terra che affiorano
    t = np.where((N(rng, 256, 160) > 0.9)[..., None], t * np.array((0.82, 0.90, 0.74)), t)
    t = np.where((N(rng, 256, 160) > 1.9)[..., None], t * np.array((1.12, 0.90, 0.78)), t)
    t = np.where((N(rng, 256, 14) > 2.2)[..., None], 0.5 * t + 0.5 * np.array((0.72, 0.68, 0.60)), t)
    salva(ER, t)
    t = base(PI, 0.05, 0.04, 0.04)
    t[N(rng, 256, 5) > 2.0] *= 0.84
    salva(PI, t)
    t = base(RI, 0.10, 0.12, 0.09)
    t[N(rng, 256, 6) < -1.2] *= 0.65
    salva(RI, t)
    salva(FO, base(FO, 0.09, 0.07, 0.04))
    return img


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    h, K, altro = conca()
    g = P.Proiezione(P.MONDO).gioco(40.132133, 18.501062)
    zp = float(terreno(*PUNTO))
    print("offset nel world.json: %.1f, %.1f; punto a quota %.2f nel gioco, lago a %.2f" % (GIOCO[0] + PUNTO[0] - g[0], GIOCO[1] + PUNTO[1] - g[1], zp + SU, ACQUA + SU))
    pelle(h, K, altro)
    sposta = lambda v: [(x - PUNTO[0], y - PUNTO[1], z - zp) for x, y, z in v]
    for m in kit.parts:
        kit.parts[m][0][:] = sposta(kit.parts[m][0])
    scultura._COLL["v"][:] = sposta(scultura._COLL["v"])
    for m in sorted(kit.parts, key=lambda m: -len(kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.3
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    if "arredi" in sys.argv:
        scrivi(h, altro)
    kit.save()


if __name__ == "__main__":
    main()
