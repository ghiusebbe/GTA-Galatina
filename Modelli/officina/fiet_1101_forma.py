"""La superficie della Fiet 1101, dalle misure di fiet_1101_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda (vedi lamina.py):
- fascia bassa, dal fondo alla linea "alta" (bordo del cofano sopra la griglia, orlo del faro, spalla del parafango, cintura
  dei vetri, codina, bordo del baule): una lamina sola;
- sopra, una sezione a y costante fino alla mezzeria: cresta del parafango, fessura del cofano (più bassa della cresta) e
  costola in mezzo; sull'abitacolo gronda e bordo del tetto; dietro la codina e il baule fra le codine;
- il bordo del cofano e quello del baule sono due toppe.
I labbri dei passaruota e il brancardo sotto le porte li spinge in fuori la ricetta, dopo i tagli (`rilievo`).
"""
import json
import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "fiet_1101_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.28, 1.50)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti
S = lambda x, y: GIRO.da((x, y))[0]
_in = lambda pts: (lambda t: lambda a: float(np.interp(a, *t)))(tab(pts))
_largo, _porta = _in(D["larghezza"]), _in(D["sezione_porta"])
_alta_x, _alta_z = _in([(y, x) for x, y, _ in L["alta"]]), _in([(y, z) for _, y, z in L["alta"]])
Z_LARGA = 0.755                              # la quota della modanatura, dove l'auto è più larga


def _punti():
    out = []
    metti = lambda pts, l=1.0: out.extend((np.array(q, float), l * FIDO) for q in pts)
    x0, xc = _porta(Z_LARGA), D["sezione_porta"][-1][1]
    zc = D["sezione_porta"][-1][0]
    for y in (-1.60, -1.50, -1.35, -1.17, -1.0, -0.82, -0.6, -0.35, -0.1, 0.15, 0.4, 0.65, 0.88, 1.05, 1.2, 1.36, 1.52, 1.68, 1.80, 1.88):
        a, b, zb = _largo(y), _alta_x(y), _alta_z(y)
        for z, x in D["sezione_porta"]:
            if z <= Z_LARGA:
                if abs(y) < 0.86 or z > 0.27:
                    metti([(a - (x0 - x), y, z)])
            else:                            # dalla modanatura alla linea alta: la sezione della porta, accorciata
                metti([(b + (a - b) * (x - xc) / (x0 - xc), y, Z_LARGA + (zb - Z_LARGA) * (z - Z_LARGA) / (zc - Z_LARGA))])
    for pianta, rientro, quote in ((D["muso_pianta"], _in(D["muso_rientro"]), (0.25, 0.30, 0.36, 0.43, 0.51, 0.60, 0.68, 0.74)),
                                   (D["coda_pianta"], _in(D["coda_rientro"]), (0.27, 0.30, 0.35, 0.45, 0.54, 0.62, 0.70, 0.75))):
        for x, y in pianta:
            metti([(x, y + rientro(z) * (1.0 if x < 0.6 else 0.7), z) for z in quote], 1.5)
    metti(L["cofano_muso"] + L["coda_su"])
    return out


_LAMINA = lamina_in_giro(GIRO, _punti())


def fianco(s, z):
    """Punto (x, y, z) della fascia bassa."""
    x, y = GIRO.a_xy(s, float(_LAMINA((s, z * 1.3))[0]))
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco, sotto la linea alta."""
    s = S(0.70, y)
    for _ in range(12):
        s = S(fianco(s, z)[0], y)
    return fianco(s, z)[0]


_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
alta = _riga(L["cofano_muso"][:-1] + L["alta"][:-1] + L["coda_su"][::-1])
fondo = _riga([(0, -1.638, 0.252), (0.45, -1.615, 0.252), (0.62, -1.56, 0.254), (0.66, -1.45, 0.256), (0.66, -0.88, 0.240), (0.655, -0.75, 0.235), (0.655, 0.75, 0.228), (0.655, 0.86, 0.232),
               (0.66, 1.45, 0.262), (0.65, 1.55, 0.266), (0.62, 1.80, 0.274), (0.50, 1.90, 0.278), (0, 1.905, 0.280)])
FRAZIONI = (0.0, 0.055, 0.12, 0.22, 0.35, 0.49, 0.62, 0.725, 0.80, 0.865, 0.92, 0.965, 1.0)


def colonna(s):
    a, b = fondo(s), alta(s)
    return [fianco(s, a + (b - a) * f) for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
centro = morbida(D["mezzeria"])
_due = lambda pts: tuple(morbida([(p[1], p[k]) for p in pts]) for k in (0, 2))
_ex, _ez = _due(L["cresta"])
_kx, _kz = _due(L["cresta_coda"])
_vx, _vz = _due(L["cofano"])
_gx, _gz = _due(L["gronda"])
_wx, _wz = _due(L["tetto"] + L["baule"][1:])
_fra = lambda p, q, t, su=0.0: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + su * 4 * t * (1 - t))
_mesc = lambda A, B, k: [_fra(a, b, k) for a, b in zip(A, B)]
N_SOPRA = 10                                 # punti di una sezione, compresi i due estremi
X_MUSO = (0.600, 0.540, 0.470, 0.410, 0.365, 0.24, 0.125, 0.045, 0.018, 0.0)       # dove stanno i punti sul bordo del cofano...
X_CODA = (0.615, 0.575, 0.540, 0.500, 0.455, 0.365, 0.265, 0.17, 0.085, 0.0)       # ... e su quello del baule
Y_COFANO, Y_CODA = -1.66, 1.90               # prima e ultima sezione
COSTOLA = 0.011


_curva = morbida([(0, 0), (0.2, 0.004), (0.3, 0.018), (0.366, 0.038), (0.45, 0.070), (0.51, 0.110), (0.545, 0.160), (0.575, 0.205), (0.60, 0.220)])


def tetto_dietro(x, y, w, zc):
    """La z sopra l'abitacolo verso la coda. La fine del tetto e il lunotto in pianta fanno un arco (letto da sopra): a `x` la
    mezzeria si ritrova `_curva(x)` più avanti. Il baule spunta da sotto il lunotto."""
    f = x / w[0]
    if y > 1.42:
        return w[1] + (zc - w[1]) * (1 - f ** 2.2)
    bomba = 0.092 * f ** 2.5 * misto(1, 0, y, 0.70, 1.06)
    al = lambda q, k: centro(y + _curva(q) * misto(0, 1, y, 0.60, 1.0)) - k
    z = al(x, bomba)
    if y < 1.12:                             # l'orlo resta quello letto
        z += (w[1] - al(w[0], 0.092 * misto(1, 0, y, 0.70, 1.06))) * f ** 9
    if y > 1.12:
        z = max(z, w[1] + (min(zc, 0.944) - w[1]) * (1 - f ** 2.2))
    return z


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    y, a, zc = a[1], (a[0], a[2]), centro(a[1])
    if y < -0.68:
        e, v = (_ex(y), _ez(y)), (_vx(y), _vz(y))
        gobba = lambda x: v[1] + (zc - v[1]) * (1 - (x / v[0]) ** 2.3)
        nerv = COSTOLA * misto(1, 0, y, -1.15, -0.86)
        cofano = [a, e, _fra(e, v, 0.40, 0.007), _fra(e, v, 0.78, 0.002), v] + [(x, gobba(x)) for x in (v[0] * 0.66, v[0] * 0.34)]
        cofano += [(0.045, gobba(0.045)), (0.018, zc + nerv * 0.45), (0.0, zc + nerv)]
        if y < -0.82:
            return cofano
    w = (_wx(y), _wz(y))
    if y < 0.60:
        esp = 1.7 if y < -0.50 else 2.5
        volta = [(w[0] * f, w[1] + (zc - w[1]) * (1 - f ** esp)) for f in ((0.80, 0.58, 0.38, 0.19) if y < 0 else (0.92, 0.77, 0.53, 0.27))]
    else:
        volta = [(w[0] * f, tetto_dietro(w[0] * f, y, w, zc)) for f in (0.92, 0.77, 0.53, 0.27)]
    volta.append((0.0, zc))
    if y > 1.0:
        e = (_kx(y), _kz(y))
        coda = [a, e, _fra(e, w, 0.40, 0.003), _fra(e, w, 0.78), w] + volta
        if y > 1.16:
            return coda
    g = (_gx(y), _gz(y))
    if y > 0.93:                             # montante di coda: la lamiera va dritta dalla cintura al bordo del lunotto
        m = _fra(a, w, 0.66)
        alto = max(0.0, min(1.0, (w[1] - a[1]) / 0.3))
        g = _fra(g, (m[0] + 0.012 * alto, m[1] + 0.004), misto(0, 1, y, 0.93, 0.985))
    alto = max(0.0, min(1.0, (g[1] - a[1]) / 0.35))
    p = lambda t: (a[0] + (g[0] - a[0]) * t + 0.010 * alto, a[1] + (g[1] - a[1]) * t)
    cabina = [a, p(0.33), p(0.67), g, w] + volta
    if y > 1.0:
        return _mesc(cabina, coda, misto(0, 1, y, 1.06, 1.16))
    return cabina if y >= -0.68 else _mesc(cofano, cabina, misto(0, 1, y, -0.82, -0.68))


# ---- la griglia ----------------------------------------------------------------------------------------------
Y_FIANCO = (-1.62, -1.57, -1.51, -1.44, -1.36, -1.27, -1.17, -1.08, -0.99, -0.92, -0.86, -0.82, -0.785, -0.755, -0.73, -0.705, -0.68, -0.65, -0.61, -0.56, -0.51, -0.47, -0.445, -0.42, -0.395, -0.36,
            -0.31, -0.22, -0.10, 0.05, 0.20, 0.35, 0.50, 0.63, 0.72, 0.79, 0.84, 0.885, 0.93, 0.96, 0.985, 1.02, 1.06, 1.10, 1.135, 1.17, 1.21, 1.26, 1.31, 1.35, 1.38, 1.42, 1.48, 1.56, 1.64, 1.72, 1.79, 1.85)


def _s_bordo(linea, xx):
    xs, ys = tab([(x, y) for x, y, _ in linea])
    return [S(x, float(np.interp(x, xs, ys))) for x in xx]


def colonne():
    return _s_bordo(L["cofano_muso"], X_MUSO[::-1]) + [S(_alta_x(y), y) for y in Y_FIANCO] + _s_bordo(L["coda_su"], X_CODA)


J_COFANO = N_SOPRA - 1
J_CODA = N_SOPRA + len(Y_FIANCO)


def griglia():
    """(colonne, sezioni): colonne[j] = fascia bassa dal fondo alla linea alta; sezioni[j] = dalla linea alta alla mezzeria."""
    C, Z = [], []
    ss = colonne()
    for j, s in enumerate(ss):
        col = colonna(s)
        if j in (0, len(ss) - 1):
            col = [(0.0, y, z) for _, y, z in col]
        C.append(col)
        a = col[-1]
        Z.append([a] + [(x, a[1], z) for x, z in sezione(a)[1:]] if J_COFANO <= j <= J_CODA else None)
    return C, Z


def toppa(bordo, sez, quote):
    """Dal bordo (centro -> angolo) alla sezione (angolo -> centro): in mezzo la quota viene dalla mezzeria."""
    b = bordo[::-1]
    righe = [b]
    for t in quote:
        r = []
        yc = b[-1][1] + (sez[-1][1] - b[-1][1]) * t
        gonfio = centro(yc) - (b[-1][2] + (sez[-1][2] - b[-1][2]) * t)
        for p, q in zip(b, sez):
            f = max(0.0, 1 - (p[0] / 0.47) ** 4)
            r.append(tuple(u + (v - u) * t for u, v in zip(p[:2], q[:2])) + (p[2] + (q[2] - p[2]) * t + gonfio * f,))
        righe.append(r)
    return righe + [sez]


def x_di(y, z):
    """Mezza larghezza a (y, z) su tutto il fianco, vetri compresi."""
    s = S(_alta_x(y), y)
    za = alta(s)
    if z <= za:
        return x_fianco(y, z)
    q = sezione((x_fianco(y, za), y, za))[:5]
    return float(np.interp(z, [p[1] for p in q], [p[0] for p in q]))


# ---- rilievi -------------------------------------------------------------------------------------------------
LABBRO, BRANCARDO = 0.052, 0.280             # larghezza della fascia attorno ai passaruota; quota di sopra del brancardo


def dall_arco(a, y, z):
    """Quanto (y, z) sta fuori dalla sagoma del passaruota (cerchio sopra, dritto sotto il centro)."""
    return (math.hypot(y - a["y"], z - a["z"]) if z > a["z"] else abs(y - a["y"])) - a["r"]


def rilievo(y, z):
    """Quanto la lamiera sporge a (y, z): labbri tondi dei passaruota e brancardo sotto le porte."""
    k = max(misto(1, 0, dall_arco(a, y, z), LABBRO - 0.024, LABBRO) for a in D["archi"].values())
    b = misto(1, 0, z, BRANCARDO - 0.014, BRANCARDO) if -0.90 < y < 0.90 else 0.0
    return max(0.020 * k, 0.013 * b)


def facce():
    """Lista di (punti, etichetta) della metà sinistra: l'etichetta dice alla ricetta che pezzo di carrozzeria è."""
    C, Z = griglia()
    out = []
    n = len(C)
    for j in range(n - 1):
        for k in range(len(C[0]) - 1):
            out.append(([C[j][k], C[j + 1][k], C[j + 1][k + 1], C[j][k + 1]], ("sotto", j, k)))
    for j in range(J_COFANO, J_CODA):
        for i in range(N_SOPRA - 1):
            out.append(([Z[j][i], Z[j + 1][i], Z[j + 1][i + 1], Z[j][i + 1]], ("sopra", j, i)))
    for nome, bordo, sez, quote, giro in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.25, 0.60), 1),
                                          ("coda", [C[n - 1 - j][-1] for j in range(N_SOPRA)], Z[J_CODA], (0.35, 0.70), -1)):
        R = toppa(bordo, sez, quote)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                out.append(([p[i + 1], p[i], q[i], q[i + 1]][::giro], (nome, r, i)))
    return out
