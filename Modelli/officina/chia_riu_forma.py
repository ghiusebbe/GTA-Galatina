"""La superficie della Chia Riu, dalle misure di chia_riu_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda (vedi lamina.py):
- fascia bassa, dal fondo alla linea "alta" (bordo del cofano, orlo del faro, cintura dei vetri, orlo del fanale): due lamine,
  una sotto e una sopra la piega in basso sulle porte, che lì si toccano a spigolo e su parafanghi, muso e coda sono una sola;
- sopra, una sezione a y costante fino alla mezzeria: fianco dei vetri, bordo delle porte, canalina del tetto, tetto. Sul
  cofano la sezione passa per la fessura col parafango e per la costola che scende verso il faro;
- la punta del cofano e il fondo del lunotto sono due toppe a righe.
"""
import json
import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "chia_riu_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.50, 1.40)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti
S = lambda x, y: GIRO.da((x, y))[0]

# ---- la fascia bassa -----------------------------------------------------------------------------------------
_quota_piega = morbida([(-0.92, 0.375), (-0.60, 0.386)] + [(y, z) for _, y, z in L["piega"]] + [(0.80, 0.470), (0.95, 0.474)])
# larghezza della fiancata alle quote dette, davanti, al montante e dietro: fra una porta e l'altra si va diritti
QUOTE = (0.30, 0.34, 0.52, 0.58, 0.66, 0.75, 0.82)
PORTE = ((-0.86, (0.829, 0.834, 0.8455, 0.844, 0.838, 0.825, 0.808)), (0.24, (0.823, 0.833, 0.842, 0.836, 0.842, 0.844, 0.842)),
         (0.92, (0.823, 0.836, 0.852, 0.852, 0.852, 0.846, 0.838)))
PARAFANGO = [(0.862, -1.283, 0.690), (0.850, -1.250, 0.735), (0.791, -1.250, 0.805), (0.812, -1.080, 0.770), (0.868, -1.250, 0.600), (0.868, -1.250, 0.480),
             (0.866, -1.250, 0.386), (0.858, -1.250, 0.327), (0.838, -1.250, 0.235), (0.848, -1.394, 0.705), (0.843, -1.510, 0.653), (0.857, -1.509, 0.595),
             (0.851, -1.593, 0.512), (0.846, -1.642, 0.421), (0.834, -1.658, 0.328), (0.815, -0.962, 0.775), (0.850, -1.080, 0.650), (0.746, -1.150, 0.877),
             (0.718, -1.250, 0.892), (0.686, -1.340, 0.906)]
QUARTO = [(0.798, 1.335, 0.866), (0.806, 1.345, 0.800), (0.824, 1.350, 0.745), (0.841, 1.355, 0.705), (0.853, 1.360, 0.645), (0.858, 1.360, 0.565), (0.859, 1.360, 0.480),
          (0.854, 1.360, 0.405), (0.836, 1.360, 0.321), (0.808, 1.360, 0.264), (0.843, 1.474, 0.672), (0.850, 1.474, 0.618), (0.848, 1.554, 0.552), (0.840, 1.611, 0.475),
          (0.820, 1.643, 0.394), (0.800, 1.651, 0.330), (0.705, 1.300, 1.064), (0.706, 1.400, 1.056)]


def _punti():
    """Punti sotto la piega, sopra la piega e di muso e coda (che valgono per tutte e due)."""
    giu, su, punte = [], [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)

    def dividi(pts, l=1.0):
        for q in pts:
            zp = _quota_piega(q[1])
            if q[2] < zp + 0.012:
                metti(giu, [q], l)
            if q[2] > zp - 0.012:
                metti(su, [q], l)
    dividi(L["porta_ant"] + L["montante_b"][5:] + L["porta_post"] + L["porta_giu"] + L["cintura"])
    for (y0, a), (y1, b) in zip(PORTE, PORTE[1:]):
        for t in (0.33, 0.67):
            dividi([(p + (q - p) * t, y0 + (y1 - y0) * t, z) for p, q, z in zip(a, b, QUOTE)], 2)
    metti(giu, L["piega"], 0.5)
    metti(su, L["piega"], 0.5)
    dividi(PARAFANGO + QUARTO)
    metti(giu, [(0.795, y, 0.200) for y in (-0.85, -0.4, 0.1, 0.5, 0.85)], 2)
    for k in ("faro_giu", "faro_su", "cofano_muso", "paraurti_ant", "labbro", "fanale_su", "fanale_giu", "paraurti_post", "gradino", "valance", "portellone_giu"):
        metti(punte, L[k])
    # bocca, griglia e prese ai lati: la pianta del paraurti alle varie quote
    metti(punte, [(0.425, -2.052, 0.517), (0.446, -2.055, 0.490), (0.434, -2.058, 0.454), (0.395, -2.061, 0.381), (0.356, -2.060, 0.322), (0.332, -2.060, 0.298),
                  (0.709, -1.879, 0.535), (0.738, -1.850, 0.450), (0.726, -1.855, 0.379), (0.704, -1.873, 0.348), (0.474, -2.021, 0.294), (0.444, -2.038, 0.324),
                  (0.20, -1.991, 0.725), (0.32, -1.972, 0.738), (0.20, -2.026, 0.662), (0.30, -2.012, 0.661), (0.26, -2.045, 0.610), (0.45, -2.005, 0.580),
                  (0.62, -1.905, 0.585), (0.26, -1.948, 0.773), (0.30, -2.050, 0.215), (0.60, -1.935, 0.205), (0.76, -1.760, 0.205)])
    metti(punte, [(0.281, 1.880, 0.279), (0.616, 1.815, 0.277), (0.655, 1.822, 0.360), (0.30, 1.905, 0.380), (0.30, 1.858, 0.850), (0.45, 1.838, 0.800)])
    metti(punte, [(0, y, z) for k in ("profilo_muso", "profilo_coda") for y, z in D[k]])
    return giu, su, punte


_giu, _su, _punte = _punti()
_LAMINE = {"giu": lamina_in_giro(GIRO, _giu + _punte), "su": lamina_in_giro(GIRO, _su + _punte), "tutto": lamina_in_giro(GIRO, _giu + _su + _punte)}
_FIANCO = lambda s: misto(0, 1, s, S(0.84, -0.62), S(0.84, -0.42)) * misto(1, 0, s, S(0.85, 0.60), S(0.85, 0.82))
_raggio = lambda k, s, z: float(_LAMINE[k]((s, z * 1.3))[0])
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
z_piega = morbida([(0, 0.372), (S(0.45, -2.04), 0.372), (S(0.74, -1.84), 0.365), (S(0.85, -1.62), 0.366)] + [(S(0.84, y), _quota_piega(y)) for y in np.linspace(-0.92, 0.95, 18)] +
                  [(S(0.85, 1.40), 0.425), (S(0.82, 1.64), 0.395), (S(0.70, 1.80), 0.390), (S(0.4, 1.89), 0.385), (GIRO.totale, 0.380)])


def fianco(s, z, riga=None):
    """Punto (x, y, z) della fascia bassa. `riga`: "giu", "su" o "piega" (la media, sullo spigolo); None: decide la quota."""
    k = _FIANCO(s)
    parte = riga or ("su" if z > z_piega(s) else "giu")
    r = _raggio("tutto", s, z)
    if k > 0:
        q = (_raggio("giu", s, z) + _raggio("su", s, z)) / 2 if parte == "piega" else _raggio(parte, s, z)
        r += (q - r) * k
    x, y = GIRO.a_xy(s, r)
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco."""
    s = S(0.85, y)
    for _ in range(12):
        s = S(fianco(s, z)[0], y)
    return fianco(s, z)[0]


_alta = _riga(L["cofano_muso"][:-1] + L["faro_su"][4:] + [(0.686, -1.340, 0.906), (0.718, -1.250, 0.892), (0.746, -1.150, 0.877)] + L["cintura"] +
              [(0.705, 1.300, 1.064), (0.706, 1.400, 1.056), (0.705, 1.460, 1.047)] + L["fanale_su"][4:] + [(0.18, 1.842, 1.013), (0, 1.845, 1.012)])
SOTTO = [_riga([(0, -2.05, 0.195), (0.6, -1.93, 0.193), (0.78, -1.73, 0.195), (0.80, -0.92, 0.200), (0.80, 0.90, 0.200), (0.80, 1.64, 0.235), (0.65, 1.80, 0.245), (0, 1.86, 0.250)]),
         _riga([(0, -2.08, 0.242), (0.5, -2.0, 0.243), (0.657, -1.904, 0.253), (0.761, -1.78, 0.268), (0.82, -1.62, 0.262), (0.82, -0.92, 0.255), (0.81, 0.255, 0.268), (0.82, 0.92, 0.275),
                (0.81, 1.64, 0.290), (0.65, 1.80, 0.296), (0, 1.89, 0.298)]),
         _riga([(0, -2.085, 0.300), (0.5, -2.02, 0.302), (0.72, -1.86, 0.315), (0.84, -1.62, 0.315), (0.83, -0.92, 0.315), (0.83, 0.255, 0.345), (0.83, 0.92, 0.360), (0.82, 1.64, 0.340),
                (0.65, 1.80, 0.342), (0, 1.90, 0.340)])]
SOPRA = [_riga([(0, -2.09, 0.475), (0.45, -2.05, 0.487), (0.75, -1.83, 0.470), (0.85, -1.60, 0.470), (0.845, -0.90, 0.470), (0.85, -0.30, 0.480), (0.845, 0.24, 0.505), (0.85, 0.90, 0.540),
                (0.85, 1.55, 0.500), (0.70, 1.81, 0.480), (0, 1.92, 0.470)]),
         _riga([(0, -2.08, 0.540), (0.60, -1.94, 0.545), (0.80, -1.72, 0.548), (0.85, -1.52, 0.560), (0.845, -0.90, 0.560), (0.84, 0.24, 0.580), (0.85, 0.95, 0.605), (0.85, 1.50, 0.575),
                (0.65, 1.85, 0.550), (0, 1.93, 0.545)]),
         _riga([(0, -2.055, 0.610), (0.534, -1.953, 0.608), (0.634, -1.853, 0.628), (0.73, -1.72, 0.648), (0.85, -1.50, 0.655), (0.84, -0.90, 0.652), (0.84, 0.24, 0.665), (0.85, 1.05, 0.670),
                (0.855, 1.43, 0.645), (0.75, 1.72, 0.615), (0.45, 1.89, 0.600), (0, 1.925, 0.598)]),
         _riga([(0, -2.035, 0.668), (0.385, -1.992, 0.666), (0.55, -1.92, 0.680), (0.727, -1.68, 0.704), (0.83, -1.50, 0.722), (0.86, -1.28, 0.728), (0.83, -0.90, 0.740), (0.844, 0.24, 0.750),
                (0.838, 1.125, 0.755), (0.84, 1.383, 0.722), (0.78, 1.62, 0.694)] + L["gradino"]),
         _riga([(0, -1.99, 0.740), (0.434, -1.936, 0.748), (0.56, -1.86, 0.752), (0.70, -1.66, 0.772), (0.79, -1.45, 0.792), (0.80, -1.25, 0.798), (0.81, -0.90, 0.812), (0.842, 0.24, 0.825),
                (0.812, 1.16, 0.850), (0.80, 1.34, 0.810), (0.78, 1.52, 0.772), (0.64, 1.78, 0.735)] + L["portellone_giu"][4:])]
FRAZIONI = (0.34, 0.67, 1.0)                 # le righe fra l'ultima quota e la linea alta
K_PIEGA = len(SOTTO)
K_GRADINO = len(SOTTO) + 4                   # la riga dello scalino del paraurti dietro


def colonna(s):
    """I punti della fascia bassa a s, dal fondo alla linea alta."""
    zu, za = SOPRA[-1](s), _alta(s)
    return [fianco(s, r(s), "giu") for r in SOTTO] + [fianco(s, z_piega(s), "piega")] + [fianco(s, r(s), "su") for r in SOPRA] + \
           [fianco(s, zu + (za - zu) * f, "su") for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
N_SOPRA = 9                                  # punti di una sezione, compresi i due estremi
centro = morbida(D["mezzeria"])
_c = lambda pts, k: morbida([(p[1], p[k]) for p in pts])
_gx, _gz = (_c(L["gronda"][:16] + [(0.628, 1.06, 1.243), (0.640, 1.30, 1.20)], k) for k in (0, 2))
_bordo = [(0.652, -1.20, 0.985), (0.647, -1.10, 1.000)] + L["parabrezza"][:9] + L["costola"][1:-1] + L["portellone"][:9]
_wx, _wz = (_c(_bordo, k) for k in (0, 2))
_kx, _kz = (morbida(v) for v in zip(*[((y, x), (y, z)) for y, x, z in (                    # la costola del cofano
    (-1.84, 0.390, 0.832), (-1.75, 0.405, 0.866), (-1.65, 0.430, 0.899), (-1.55, 0.455, 0.924), (-1.45, 0.485, 0.941), (-1.35, 0.515, 0.953), (-1.25, 0.555, 0.963), (-1.15, 0.610, 0.988))]))
_sx, _sz = (_c([(0.505, -1.84, 0.803)] + L["faro_su"][5:-1] + L["cofano"][:-1], k) for k in (0, 2))                 # la fessura fra cofano e parafango


def _cofano(a, y, zc):
    """Sezione del cofano: una curva sola dalla linea alta alla mezzeria, per la fessura e la costola. Verso il parabrezza i punti
    scorrono al posto che avranno nell'abitacolo, restando sulla stessa curva (se no il parafango prende una tacca)."""
    xa, za = a
    wx, wz = _wx(y), _wz(y)
    k = misto(0, 1, y, -1.15, -1.06)
    xs, zs = _sx(y) + ((xa + 0.6 * (wx - xa) + 0.003) - _sx(y)) * k, _sz(y) + ((za + 0.6 * (wz - za) + 0.007) - _sz(y)) * k
    xk, zk = _kx(y) + (wx - _kx(y)) * k, _kz(y) + (wz - _kz(y)) * k
    pts = [(0.0, zc), (xk * 0.5, zc - (zc - zk) * 0.27), (xk, zk), (xa, za)]
    if xs < xa - 0.012 and zs > za:
        pts.append((xs, zs))
    f = morbida(pts)
    xs = min(xs, xk + (xa - xk) * 0.72)
    largo = (xa, (xa + xs) / 2, xs, xs + (xk - xs) / 3, xs + (xk - xs) * 2 / 3, xk, xk * 0.66, xk * 0.33, 0.0)
    stretto = [xa + (xk - xa) * t for t in (0, 0.066, 0.134, 0.20, 0.60, 1.0)] + [xk * 0.66, xk * 0.33, 0.0]
    k = misto(0, 1, y, -1.42, -1.08)
    return [(x, f(x)) for x in (p + (q - p) * k for p, q in zip(largo, stretto))]


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    if y < -1.05:
        return _cofano((xa, za), y, zc)
    w = (_wx(y), _wz(y))
    dritto = lambda t, b=0.0: (xa + (w[0] - xa) * t + b, za + (w[1] - za) * t)
    g = (_gx(y), _gz(y))
    if y < -0.98:                            # fra il cofano e la porta: il bordo alto della porta nasce dalla linea alta
        k, m = misto(0, 1, y, -1.07, -0.98), dritto(0.2)
        g = (m[0] + (g[0] - m[0]) * k, m[1] + (g[1] - m[1]) * k)
    if y > 1.04:                             # montante dietro
        k, m = misto(0, 1, y, 1.04, 1.22), dritto(0.62, 0.012)
        g = (g[0] + (m[0] - g[0]) * k, g[1] + (m[1] - g[1]) * k)
    alto = max(0.0, min(1.0, (g[1] - za) / 0.35))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    esp = misto(1.8, 2.3, y, -1.0, -0.5) if y < -0.4 else misto(2.3, 2.6, y, -0.4, 0.0) if y < 1.2 else 2.3
    tetto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** esp)
    q = ((g[0] + w[0]) / 2 + 0.006, (g[1] + w[1]) / 2 + 0.007 * min(1.0, abs(g[0] - w[0]) / 0.10))
    cabina = [(xa, za), p(0.33, 0.010), p(0.67, 0.010), g, q, w, (w[0] * 0.66, tetto(w[0] * 0.66)), (w[0] * 0.33, tetto(w[0] * 0.33)), (0.0, zc)]
    return cabina


# ---- la griglia ----------------------------------------------------------------------------------------------
X_MUSO = (0.0, 0.07, 0.14, 0.21, 0.28, 0.35, 0.41, 0.46, 0.505)             # punti del bordo davanti del cofano
FARO = ((0.546, -1.720), (0.579, -1.637), (0.611, -1.544), (0.652, -1.439))
Y_FIANCO = (-1.36, -1.27, -1.186, -1.11, -1.05, -0.98, -0.91, -0.86, -0.80, -0.73, -0.66, -0.58, -0.50, -0.42, -0.35, -0.286, -0.24, -0.16, -0.06, 0.06, 0.20, 0.34, 0.48,
            0.62, 0.76, 0.90, 1.00, 1.08, 1.15, 1.21, 1.26, 1.30, 1.345, 1.39)
DIETRO = ((0.705, 1.450), (0.703, 1.505), (0.665, 1.538), (0.613, 1.600))
CODA = ((0.602, 1.617), (0.585, 1.645), (0.564, 1.677), (0.545, 1.690), (0.526, 1.703), (0.470, 1.741), (0.357, 1.832), (0.180, 1.842), (0.0, 1.845))
FONDO_LUNOTTO = [(0.596, 1.622, 1.081), (0.582, 1.636, 1.090), (0.569, 1.638, 1.101), (0.557, 1.632, 1.114), (0.548, 1.622, 1.126), (0.512, 1.656, 1.120), (0.360, 1.747, 1.083),
                 (0.180, 1.795, 1.066), (0.0, 1.811, 1.059)]


def colonne():
    xs, ys = tab([(x, y) for x, y, _ in L["cofano_muso"]])
    muso = [S(x, float(np.interp(x, xs, ys))) for x in X_MUSO] + [S(x, y) for x, y in FARO]
    return muso + [S(0.75, y) for y in Y_FIANCO] + [S(x, y) for x, y in DIETRO] + [S(x, y) for x, y in CODA]


J_COFANO = len(X_MUSO) - 1
J_CODA = len(X_MUSO) + len(FARO) + len(Y_FIANCO) + len(DIETRO) - 1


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
    media = lambda A, B: [tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in zip(A, B)]
    bordo, sez = [C[J_COFANO - i][-1] for i in range(N_SOPRA)], Z[J_COFANO]                  # punta del cofano
    mezza = [bordo[0]] + [(x, y, z + 0.004 * (i > 2)) for i, (x, y, z) in enumerate(media(bordo[1:], sez[1:]))]
    righe = [("muso", 1, [bordo, mezza, sez])]
    labbro, sez = [C[J_CODA + 1 + i][-1] for i in range(N_SOPRA)], Z[J_CODA]                 # fondo del lunotto
    mezza = [(x, y, z + (0.006 if i > 5 else 0.0)) for i, (x, y, z) in enumerate(media(sez, FONDO_LUNOTTO))]
    righe.append(("coda", -1, [labbro, FONDO_LUNOTTO, mezza, sez]))
    for nome, giro, R in righe:
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                out.append(([p[i + 1], p[i], q[i], q[i + 1]][::giro], (nome, r, i)))
    # il triangolo fra la linea alta, la prima colonna della coda e la sezione
    out.append(([C[J_CODA][-1], C[J_CODA + 1][-1], FONDO_LUNOTTO[0]], ("angolo", 0, 0)))
    out.append(([C[J_CODA][-1], FONDO_LUNOTTO[0], righe[1][2][2][0]], ("angolo", 1, 0)))
    return out
