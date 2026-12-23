"""La superficie della Lancetta Ipsilon, dalle misure di lancetta_ipsilon_disegno.json (solo numpy, senza Blender).

`griglia()` dà la metà sinistra della carrozzeria come griglia di punti: una colonna per posizione attorno all'auto (dal
centro del muso, lungo il fianco, al centro della coda) e una riga per quota.
- Sotto (dal fondo alla linea "alta": bordo del cofano, cintura, fanali, bordo basso del lunotto) la distanza da un asse
  in pianta è una superficie morbida (spline a lamina) che passa per tutte le linee e i punti misurati. Attorno a muso e
  coda le colonne si aprono a ventaglio: così gli angoli tondi restano tondi.
- Sopra ogni colonna è una sezione a y costante fino alla mezzeria: fianco dei vetri, gronda, bordo del parabrezza, tetto.
"""
import json
import math
import os

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(QUI, "lancetta_ipsilon_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
LINEE = {k: np.array(v) for k, v in D["linee"].items()}
PUNTI = {k: np.array(v) for k, v in D["punti"].items()}
VENTAGLIO = 1.05                             # |y| oltre cui le colonne si aprono a ventaglio
MORBIDO = 15                                 # quanto la superficie può scostarsi dai punti letti (che tremano di 2-6 mm)
GIRO = 0.80                                  # metri per radiante, lungo il ventaglio


def in_giro(p):
    """(s, r) di un punto: s = strada attorno all'auto dal centro del muso, r = distanza dall'asse in pianta."""
    x, y = abs(float(p[0])), float(p[1])
    quarto = GIRO * math.pi / 2
    if y < -VENTAGLIO:
        return GIRO * math.atan2(x, -VENTAGLIO - y), math.hypot(x, y + VENTAGLIO)
    if y > VENTAGLIO:
        return 2 * quarto + 2 * VENTAGLIO - GIRO * math.atan2(x, y - VENTAGLIO), math.hypot(x, y - VENTAGLIO)
    return quarto + y + VENTAGLIO, x


TOTALE = GIRO * math.pi + 2 * VENTAGLIO


def dal_giro(s, r):
    quarto = GIRO * math.pi / 2
    if s < quarto:
        a = s / GIRO
        return r * math.sin(a), -VENTAGLIO - r * math.cos(a)
    if s > TOTALE - quarto:
        a = (TOTALE - s) / GIRO
        return r * math.sin(a), VENTAGLIO + r * math.cos(a)
    return r, s - quarto - VENTAGLIO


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


def _punti_sotto():
    """Tutti i punti misurati della fascia bassa, con quanto ci si fida (piccolo = la superficie ci passa)."""
    p = []
    metti = lambda pts, l=2e-4: p.extend([(np.array(q, float), l) for q in pts])
    L = LINEE
    metti(L["cofano"])
    metti(L["cofano_muso"][::3])
    metti(L["faro_su"][::2])
    metti(L["faro_giu"][::2])
    metti(L["griglia"][1::3] + [0, 0.012, 0])
    metti(L["neb_su"][::3])
    metti(L["neb_giu"][::3])
    metti(L["porta_ant"][1::2])
    metti([q for q in L["montante_b"] if q[2] < 1.06])
    metti([q for q in L["porta_post"] if q[2] < 1.08][::1], 6e-4)
    metti([q for q in L["cintura"] if q[1] < 0.75], 6e-4)
    metti(L["fanale_su"][1::2])
    metti(L["fanale_giu"][::2])
    metti(L["fanale_av"][::2])
    metti(L["montante_c"][-3:])
    metti([PUNTI[k] for k in ("mk_a", "mk_b", "se_o", "se_i", "tank", "shelf")])
    metti([PUNTI["hd_a"] - [0.022, 0, 0], PUNTI["hd_b"] - [0.022, 0, 0]])
    metti([(0, y, z) for y, z in D["mezzeria"][:5]])
    metti([(0, y + 0.012, z) for y, z in D["mezzeria_dietro"] if z > 0.7])
    metti([(0, y, z) for y, z in D["mezzeria_dietro"] if z <= 0.7])
    metti(D["aggiunti"], 4e-4)
    return p


def _prepara():
    pts = _punti_sotto()
    uv, r, l = [], [], []
    for q, peso in pts:
        s, d = in_giro(q)
        for s2 in ([s, -s] if s < 0.7 else [s, 2 * TOTALE - s] if s > TOTALE - 0.7 else [s]):     # specchiati: in mezzeria la lamiera è dritta
            uv.append((s2, q[2] * 1.3))
            r.append(d)
            l.append(peso * MORBIDO)
    return Lamina(uv, r, np.array(l))


_LAMINA = _prepara()


def fianco(s, z):
    """Punto (x, y, z) della fascia bassa."""
    r = float(_LAMINA((s, z * 1.3))[0])
    x, y = dal_giro(s, r)
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z), sul fianco (|y| < 1,5 circa)."""
    s = in_giro((0.79, y, z))[0]
    for _ in range(12):
        x = fianco(s, z)[0]
        s = in_giro((x, y, z))[0]
    return fianco(s, z)[0]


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
    t = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t


# ---- la linea alta: dove finisce la fascia bassa ------------------------------------------------------------
def _linea_alta():
    """z della linea alta lungo il giro."""
    p = [(0.0, 0.775)]
    p += [(in_giro(q)[0], q[2]) for q in LINEE["cofano_muso"][2:-3:3]]
    p += [(in_giro(q)[0], q[2]) for q in LINEE["cofano"][:-1:2]]
    p += [(in_giro((0.75, y, 0))[0], z) for y, z in ((-0.87, 0.967), (-0.6, 0.983), (-0.3, 1.003), (0.0, 1.025), (0.24, 1.043), (0.5, 1.047), (0.8, 1.040))]
    p += [(in_giro((0.745, 1.27, 0))[0], 1.012), (in_giro((0.66, 1.43, 0))[0], 1.002), (in_giro((0.47, 1.62, 0))[0], 0.988), (TOTALE, 0.985)]
    return morbida(p)


z_alta = _linea_alta()
centro = morbida(D["mezzeria"][4:])
_gr = LINEE["gronda"]
_lu = LINEE["lunotto"]
_pb = LINEE["parabrezza"]
_gx = morbida([(y, x) for x, y, _ in _gr[1:-1]] + [(y, x) for x, y, _ in _lu[1:]])
_gz = morbida([(y, z) for _, y, z in _gr[1:-1]] + [(y, z) for _, y, z in _lu[1:]])
_wx = morbida([(y, x) for x, y, _ in _pb[1:]] + [(-0.2, 0.548), (0.0, 0.542), (0.4, 0.535), (0.8, 0.528), (1.0, 0.52), (1.15, 0.505), (1.3, 0.44), (1.5, 0.36), (1.62, 0.28)])
_wz = morbida([(y, z) for _, y, z in _pb])
_kz = morbida([(y, z) for _, y, z in LINEE["costola"]])      # costola del tetto: la cucitura sopra le porte
_cx = morbida([(y, x) for x, y, _ in LINEE["montante_c"]])
_cz = morbida([(y, z) for _, y, z in LINEE["montante_c"]])
N_SOPRA = 8                                  # punti di una sezione sopra la linea alta, compresi i due estremi


def cofano(xa, za, zc, t):
    """Sezione bombata (cofano, base del lunotto): t = 0 sul bordo, 1 in mezzeria."""
    x = xa * (1 - t)
    return x, za + (zc - za) * (1 - (x / max(xa, 1e-6)) ** 2.3)


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    ts = np.linspace(0, 1, N_SOPRA)
    bombata = [cofano(xa, za, zc, t) for t in ts]
    if y < -1.10:
        return bombata
    if y > 1.60:                             # angolo basso del lunotto: i punti del montante finiscono tutti lì
        return [(xa, za)] * 3 + [cofano(xa, za, zc, t) for t in np.linspace(0, 1, N_SOPRA - 3)]
    w = (_wx(y), _wz(y) if y < -0.36 else None)
    g = (_gx(y), _gz(y))
    if y < -0.78:                            # piede del montante: il nero dei vetri nasce a punta dalla cintura
        g = (misto(xa - 0.004, g[0], y, -0.92, -0.80), misto(za + 0.006, g[1], y, -0.92, -0.80))
    if w[1] is None:                         # tetto: bombato fra la gronda e la mezzeria
        tz = lambda x: g[1] + (zc - g[1]) * (1 - (x / g[0]) ** 2.6)
        w = (w[0], misto(_wz(-0.36), _kz(y), y, -0.36, -0.20) if y < -0.20 else misto(_kz(y), tz(w[0]), y, 1.05, 1.25))
    if y > 1.0:                              # montante posteriore: due punti fra fanale e lunotto
        c = (_cx(y), _cz(y)) if y > 1.2 else (xa + (g[0] - xa) * 0.80, za + (g[1] - za) * 0.86)
        c = (misto(xa + (g[0] - xa) * 0.55, c[0], y, 1.0, 1.2), misto(za + (g[1] - za) * 0.52, c[1], y, 1.0, 1.2))
        if y > 1.36:                         # la fessura finisce sul fanale: da lì in poi a metà strada
            c = (misto(c[0], (xa + g[0]) / 2, y, 1.36, 1.43), misto(c[1], (za + g[1]) / 2, y, 1.36, 1.43))
        m1 = ((xa + c[0]) / 2 + 0.004, (za + c[1]) / 2)
        m2 = c
    else:
        p = lambda t, b: (xa + (g[0] - xa) * t + b, za + (g[1] - za) * t)
        m1, m2 = p(0.33, 0.012 * min(1, (g[1] - za) / 0.3)), p(0.68, 0.011 * min(1, (g[1] - za) / 0.3))
    alto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** 2.3)
    x5, x6 = w[0] * 0.68, w[0] * 0.35
    cabina = [(xa, za), m1, m2, g, w, (x5, alto(x5)), (x6, alto(x6)), (0.0, zc)]
    if y > 1.36:                             # lunotto: dal bordo alla mezzeria, a passi uguali verso l'angolo
        k = misto(0, 1, y, 1.36, 1.55)
        pari = [cofano(g[0], g[1], zc, t) for t in np.linspace(0, 1, 5)]
        cabina[4:] = [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k) for p, q in zip(cabina[4:], pari[1:])]
    k = 1.0 if y > -1.0 else misto(0, 1, y, -1.10, -1.0)
    return [(b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k) for b, c in zip(bombata, cabina)]


# ---- la griglia ----------------------------------------------------------------------------------------------
GRADI_MUSO = (0, 3.3, 6.6, 9.9, 13.2, 16.4, 19.5, 22.3, 27, 32, 37, 42, 47, 53, 59, 66, 73, 80)
GRADI_CODA = (86, 79, 72, 65, 58, 52, 46, 39.8, 30, 20, 10, 0)
Y_FIANCO = (-1.05, -1.0, -0.95, -0.90, -0.85, -0.80, -0.74, -0.67, -0.59, -0.51, -0.43, -0.35, -0.27, -0.18, -0.06, 0.09, 0.24, 0.40, 0.55, 0.70, 0.85, 0.97, 1.05)
FRAZIONI = (0.0, 0.05, 0.13, 0.26, 0.39, 0.52, 0.65, 0.77, 0.89, 1.0)            # righe della fascia bassa, fra fondo e linea alta


def colonne():
    q = GIRO * math.pi / 2
    return [GIRO * math.radians(g) for g in GRADI_MUSO] + [q + y + VENTAGLIO for y in Y_FIANCO] + [TOTALE - GIRO * math.radians(g) for g in GRADI_CODA]


_fondo = morbida([(in_giro((x, y, 0))[0], z) for x, y, z in D["fondo"]])


J_COFANO = GRADI_MUSO.index(22.3)              # colonna sull'angolo davanti del cofano (e della griglia)
J_LUNOTTO = len(GRADI_MUSO) + len(Y_FIANCO) + GRADI_CODA.index(39.8)      # colonna sull'angolo basso del lunotto
FILO = 0.007                                 # larghezza della fessura attorno al cofano


def griglia():
    """(colonne, sezioni): `colonne[j][k]` = fascia bassa, dal fondo alla linea alta, per ogni colonna; `sezioni[j][i]` =
    sopra la linea alta, dalla linea alta (i = 0) alla mezzeria (i = 7), solo fra J_COFANO e J_LUNOTTO. Il pezzo di cofano
    davanti alla prima sezione e il pezzo di lunotto dietro l'ultima si chiudono punto a punto (stesso numero di punti)."""
    colonne_, sezioni = [], []
    for j, s in enumerate(colonne()):
        z0, z1 = _fondo(s), z_alta(s)
        col = [fianco(s, z0 + (z1 - z0) * f) for f in FRAZIONI]
        if s in (0.0, TOTALE):
            col = [(0.0, y, z) for _, y, z in col]
        colonne_.append(col)
        a = col[-1]
        sezioni.append([a] + [(x, a[1], z) for x, z in sezione(a)[1:]] if J_COFANO <= j <= J_LUNOTTO else None)
    return colonne_, sezioni


def facce():
    """Lista di (punti, etichetta) della metà sinistra: le etichette dicono alla ricetta che pezzo di carrozzeria è."""
    C, S = griglia()
    out = []
    n = len(C)
    for j in range(n - 1):
        for k in range(len(FRAZIONI) - 1):
            out.append(([C[j][k], C[j + 1][k], C[j + 1][k + 1], C[j][k + 1]], ("sotto", j, k)))

    def filo(a, b):
        d = math.dist(a, b)
        t = min(0.4, FILO / d) if d > 1e-6 else 0.4
        return tuple(p + (q - p) * t for p, q in zip(a, b))
    for j in range(J_COFANO, J_LUNOTTO):
        p, q = S[j], S[j + 1]
        fp, fq = filo(p[0], p[1]), filo(q[0], q[1])
        out.append(([p[0], q[0], fq, fp], ("filo", j, 0)))
        out.append(([fp, fq, q[1], p[1]], ("sopra", j, 0)))
        for i in range(1, N_SOPRA - 1):
            out.append(([p[i], q[i], q[i + 1], p[i + 1]], ("sopra", j, i)))
    # i due pezzi in punta: bordo (dal centro all'angolo) contro la sezione d'angolo (dall'angolo alla mezzeria)
    # (dietro la sezione d'angolo ha solo gli ultimi cinque punti: gli altri coincidono con l'angolo)
    for nome, bordo, sez in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], S[J_COFANO]),
                             ("coda", [C[n - 1 - i][-1] for i in range(n - J_LUNOTTO)], S[J_LUNOTTO])):
        m = len(bordo) - 1
        sez = sez[-(m + 1):]
        if m not in (4, N_SOPRA - 1):
            raise ValueError(f"{nome}: {m} tratti sul bordo, {N_SOPRA - 1} nella sezione")
        fili = [filo(bordo[i], sez[m - i]) for i in range(m)] + [filo(sez[0], sez[1]) if nome == "muso" else sez[0]]
        giro = 1 if nome == "muso" else -1
        for i in range(m):
            ultimo = i == m - 1
            f1 = [bordo[i], bordo[i + 1], fili[i + 1], fili[i]]
            f2 = [fili[i], fili[i + 1], sez[m - i]] if ultimo else [fili[i], fili[i + 1], sez[m - i - 1], sez[m - i]]
            out.append((f1[::giro], ("filo_" + nome, i, 0)))
            out.append((f2[::giro], (nome, i, 0)))
    return out
