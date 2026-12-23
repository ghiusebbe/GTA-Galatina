"""La superficie dell'Alfa Remo Giulietto, dalle misure di alfaremo_giulietto_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda (vedi lamina.py):
- fascia bassa, dal fondo alla linea "alta" (bordo del cofano, orlo del faro, cintura dei vetri, labbro del portellone): due
  lamine, una sotto e una sopra la piega della spalla, che sulla fiancata si toccano a spigolo e su muso e coda sono una sola;
- sopra, una sezione a y costante fino alla mezzeria: fianco dei vetri, bordo delle porte, montante o costola del tetto, tetto.
  Sul cofano il quinto punto è la costola che scende verso lo scudetto;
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

with open(os.path.join(QUI, "alfaremo_giulietto_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.55, 1.45)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti
S = lambda x, y: GIRO.da((x, y))[0]
MEZZO = 0.018                                # lo scudetto sporge: la lamiera dietro sta più indietro del profilo


def _punti():
    """Punti sotto la piega, sopra la piega e di muso e coda (che valgono per tutte e due)."""
    giu, su, punte = [], [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    q = D["porte"]
    for k in ("davanti", "mezzo", "dietro"):
        y, xs = q[k][0], q[k][1:]
        metti(giu, [(x, y, z) for x, z in zip(xs, q["quote"])])
    for a, b, ys in (("davanti", "mezzo", (-0.55, -0.2)), ("mezzo", "dietro", (0.5, 0.75))):
        for y in ys:
            t = (y - q[a][0]) / (q[b][0] - q[a][0])
            metti(giu, [(x0 + (x1 - x0) * t, y, z) for x0, x1, z in zip(q[a][1:], q[b][1:], q["quote"])], 2)
    metti(giu, L["piega"] + L["diag_ant"] + L["diag_post"], 0.5)
    metti(giu, [p for p in L["porta_post"] if p[2] < 0.90])
    metti(su, L["piega"], 0.5)
    metti(su, L["cintura"])
    metti(su, L["cofano"][:-3])
    metti(su, [(0.800, -1.05, 0.937), (0.796, -1.20, 0.925), (0.812, -1.40, 0.888), (0.790, -1.55, 0.870)])
    metti(su, [p for p in L["porta_post"] if p[2] > 0.90])
    metti(su, [(0.745, 1.35, 1.080), (0.752, 1.50, 1.056), (0.748, 1.62, 1.040), (0.735, 1.70, 1.030)])
    metti(punte, L["faro_giu"] + L["faro_su"][1:-1] + L["cofano_muso"] + L["piega_muso"] + L["baffo"] + L["bocca_su"])
    metti(punte, L["fanale_su"] + L["fanale_giu"][1:-1] + L["coperchio_giu"] + L["spigolo_paraurti"] + L["piega_paraurti"] + L["estrattore"])
    metti(punte, [(0.65, 1.848, 1.012), (0.50, 1.915, 1.018), (0.30, 1.962, 1.025)])
    metti(punte, D["aggiunti"])
    metti(punte, [(0, y + MEZZO * (z < 0.76), z) for y, z in D["profilo_muso"]] + [(0, y, z) for y, z in D["profilo_coda"]])
    return giu, su, punte


_giu, _su, _punte = _punti()
_LAMINE = {"giu": lamina_in_giro(GIRO, _giu + _punte), "su": lamina_in_giro(GIRO, _su + _punte), "tutto": lamina_in_giro(GIRO, _giu + _su + _punte)}
_FIANCO = lambda s: misto(0, 1, s, S(0.66, -1.90), S(0.79, -1.72)) * misto(1, 0, s, S(0.80, 1.60), S(0.76, 1.74))
_raggio = lambda k, s, z: float(_LAMINE[k]((s, z * 1.3))[0])
z_piega = morbida([(0.0, 0.735), (S(0.4, -2.08), 0.738), (S(0.60, -2.04), 0.712), (S(0.70, -1.93), 0.720)] + [(S(x, y), z) for x, y, z in L["piega"]] +
                  [(S(0.75, 1.76), 0.945), (S(0.62, 1.88), 0.920), (S(0.3, 1.99), 0.890), (GIRO.totale, 0.880)])


def fianco(s, z, riga=None):
    """Punto (x, y, z) della fascia bassa. `riga`: "giu", "su" o "piega" (la media, sullo spigolo); None: decide la quota."""
    k = _FIANCO(s)
    zp = z_piega(s)
    parte = riga or ("su" if z > zp else "giu")
    r = _raggio("tutto", s, z)
    if k > 0:
        q = (_raggio("giu", s, z) + _raggio("su", s, z)) / 2 if parte == "piega" else _raggio(parte, s, z)
        r += (q - r) * k
    x, y = GIRO.a_xy(s, r)
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco."""
    s = S(0.86, y)
    for _ in range(12):
        s = S(fianco(s, z)[0], y)
    return fianco(s, z)[0]


# ---- le righe della fascia bassa -----------------------------------------------------------------------------
_alta = morbida([(S(x, y), z) for x, y, z in L["cofano_muso"][:-1] + L["faro_su"][3:-1] + L["cofano"][:4]] +
                [(S(0.77, y), z) for y, z in ((-1.25, 0.940), (-1.12, 0.931), (-1.0, 0.936))] + [(S(0.8, y), z) for _, y, z in L["cintura"]] +
                [(S(x, y), z) for x, y, z in ((0.735, 1.30, 1.086), (0.75, 1.45, 1.064), (0.75, 1.60, 1.043), (0.735, 1.70, 1.030), (0.70, 1.78, 1.020),
                                              (0.65, 1.848, 1.012), (0.50, 1.915, 1.018), (0.30, 1.962, 1.025), (0, 1.993, 1.028))])
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
RIGHE = [_riga([(0, -2.24, 0.243), (0.5, -2.14, 0.236), (0.72, -1.95, 0.215), (0.82, -1.72, 0.193), (0.82, -0.95, 0.195), (0.82, 0, 0.205), (0.82, 0.95, 0.192),
                (0.80, 1.70, 0.228), (0.72, 1.82, 0.236), (0.55, 1.93, 0.250), (0, 1.99, 0.270)]),
         _riga([(0, -2.26, 0.287), (0.6, -2.08, 0.283), (0.80, -1.86, 0.283), (0.86, -1.70, 0.280), (0.85, -0.9, 0.262), (0.85, 0.9, 0.262), (0.83, 1.70, 0.300),
                (0.6, 1.93, 0.335), (0, 2.02, 0.345)]),
         _riga([(0, -2.27, 0.375), (0.75, -1.97, 0.368), (0.87, -1.72, 0.372), (0.87, -0.9, 0.365), (0.87, 0.8, 0.365), (0.865, 1.70, 0.375), (0.65, 1.92, 0.405),
                (0, 2.06, 0.410)]),
         _riga([(0, -2.27, 0.470), (0.6, -2.11, 0.477), (0.87, -1.70, 0.480), (0.88, -0.9, 0.490), (0.88, 0.9, 0.490)] + L["piega_paraurti"] + [(0, 2.075, 0.475)]),
         _riga([(0, -2.25, 0.560), (0.6, -2.10, 0.552), (0.86, -1.70, 0.575), (0.88, 0, 0.610), (0.89, 1.70, 0.575), (0.6, 1.98, 0.590), (0, 2.06, 0.590)]),
         _riga([(0, -2.24, 0.645), (0.55, -2.11, 0.625), (0.70, -1.99, 0.628), (0.80, -1.83, 0.670), (0.86, -1.62, 0.705), (0.88, 0, 0.750), (0.88, 1.40, 0.760),
                (0.82, 1.70, 0.730)] + L["spigolo_paraurti"][3:])]
FRAZIONI = (0.5, 1.0)                        # le righe fra la piega della spalla e la linea alta
K_PIEGA = len(RIGHE)


def colonna(s):
    """I punti della fascia bassa a s, dal fondo alla linea alta."""
    zp, za = z_piega(s), _alta(s)
    return [fianco(s, r(s), "giu") for r in RIGHE] + [fianco(s, zp, "piega")] + [fianco(s, zp + (za - zp) * f, "su") for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
N_SOPRA = 8                                  # punti di una sezione, compresi i due estremi
FR_X = (1.0, 0.86, 0.72, 0.58, 0.44, 0.29, 0.15, 0.0)
centro = morbida(D["mezzeria"])
_c = lambda pts, k: morbida([(p[1], p[k]) for p in pts])
_gx, _gz = (_c(L["gronda"][:-1], k) for k in (0, 2))
_bordo = L["cofano"][5:-1] + [(0.738, -1.0, 0.990), (0.739, -0.92, 0.996)] + L["parabrezza"][:7] + L["costola"][1:-1] + L["portellone"]
_wx, _wz = (_c(_bordo, k) for k in (0, 2))
_kx, _kz = (morbida(v) for v in zip(*[((y, x), (y, z)) for y, x, z in (
    (-2.11, 0.220, 0.787), (-2.0, 0.268, 0.825), (-1.9, 0.315, 0.858), (-1.8, 0.350, 0.885), (-1.7, 0.385, 0.909), (-1.6, 0.430, 0.933), (-1.5, 0.465, 0.949),
    (-1.4, 0.510, 0.963), (-1.3, 0.560, 0.974), (-1.2, 0.600, 0.981), (-1.0, 0.640, 0.990))]))      # la costola del cofano


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    if y < -1.05:
        xk, zk = _kx(y), _kz(y)
        dolce = [(xa + (xk - xa) * t, za + (zk - za) * t + 0.010 * math.sin(math.pi * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        dolce += [(xk * f, zc - (zc - zk) * f * f) for f in (0.68, 0.35, 0.0)]
        if y < -1.22:
            return dolce
    w = (_wx(y), _wz(y))
    if y < -0.78:                            # fra il cofano e la porta: il bordo alto della porta nasce dalla linea alta
        k = misto(0, 1, y, -0.88, -0.78)
        g = (xa + (w[0] - xa) * 0.5, za + (w[1] - za) * 0.5)
        g = (g[0] + (_gx(y) - g[0]) * k, g[1] + (_gz(y) - g[1]) * k)
    else:
        g = (_gx(y), _gz(y))
    if y > 1.25:                             # montante dietro: due terzi della strada fra la cintura e il portellone
        k = misto(0, 1, y, 1.25, 1.38)
        m = (xa + (w[0] - xa) * 0.70 + 0.008, za + (w[1] - za) * 0.70)
        g = (g[0] + (m[0] - g[0]) * k, g[1] + (m[1] - g[1]) * k)
    alto = max(0.0, min(1.0, (g[1] - za) / 0.35))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    p1, p2 = p(0.33, 0.034), p(0.67, 0.038)
    esp = misto(1.2, 2.3, y, -1.0, -0.6) if y < -0.6 else misto(2.3, 2.7, y, -0.4, 0.0) if y < 1.25 else 2.3
    tetto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** esp)
    x5, x6 = w[0] * 0.70, w[0] * 0.36
    cabina = [(xa, za), p1, p2, g, w, (x5, tetto(x5)), (x6, tetto(x6)), (0.0, zc)]
    if y > -1.05:
        return cabina
    k = misto(0, 1, y, -1.22, -1.06)
    return [(b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k) for b, c in zip(dolce, cabina)]


# ---- la griglia ----------------------------------------------------------------------------------------------
X_MUSO = (0.0, 0.075, 0.15, 0.22, 0.31, 0.40, 0.49, 0.567)                  # punti del bordo davanti del cofano; 0,22 è la costola
FARO = ((0.590, -1.935), (0.617, -1.865), (0.655, -1.795), (0.690, -1.730))
Y_FIANCO = (-1.65, -1.55, -1.45, -1.35, -1.25, -1.16, -1.08, -1.0, -0.94, -0.88, -0.82, -0.75, -0.68, -0.60, -0.52, -0.44, -0.36, -0.30, -0.25, -0.18, -0.08,
            0.04, 0.18, 0.34, 0.50, 0.66, 0.82, 0.96, 1.08, 1.17, 1.24, 1.30, 1.35, 1.41, 1.48, 1.55, 1.62)
CODA = ((0.735, 1.70), (0.70, 1.78), (0.655, 1.842), (0.60, 1.873), (0.50, 1.915), (0.34, 1.955), (0.17, 1.985), (0.0, 1.993))
FONDO_LUNOTTO = [(0.725, 1.735, 1.026), (0.688, 1.760, 1.040), (0.650, 1.768, 1.050), (0.606, 1.750, 1.066), (0.560, 1.722, 1.079), (0.380, 1.803, 1.069),
                 (0.190, 1.888, 1.057), (0.0, 1.935, 1.048)]
Y_CODA = 1.69


def colonne():
    xs, ys = tab([(x, y) for x, y, _ in L["cofano_muso"]])
    muso = [S(x, float(np.interp(x, xs, ys))) for x in X_MUSO] + [S(x, y) for x, y in FARO]
    lato = [S(0.75, y) for y in Y_FIANCO]
    return muso + lato + [S(0.738, Y_CODA)] + [S(x, y) for x, y in CODA]


J_COFANO = len(X_MUSO) - 1
J_CODA = len(X_MUSO) + len(FARO) + len(Y_FIANCO)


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
    bordo, sez = [C[J_COFANO - i][-1] for i in range(N_SOPRA)], Z[J_COFANO]                  # punta del cofano
    mezza = [bordo[0]] + [tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in zip(bordo[1:], sez[1:])]
    mezza = [(x, y, z + 0.004 * (i > 3)) for i, (x, y, z) in enumerate(mezza)]
    righe = [("muso", 1, [bordo, mezza, sez])]
    labbro, sez = [C[J_CODA + 1 + i][-1] for i in range(N_SOPRA)], Z[J_CODA]                 # fondo del lunotto
    mezza = [tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in zip(sez, FONDO_LUNOTTO)]
    mezza = [(x, y, z + (0.006 if i > 4 else 0.0)) for i, (x, y, z) in enumerate(mezza)]
    righe.append(("coda", -1, [labbro, FONDO_LUNOTTO, mezza, sez]))
    for nome, giro, R in righe:
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                out.append(([p[i + 1], p[i], q[i], q[i + 1]][::giro], (nome, r, i)))
    # il triangolo fra la linea alta, la prima colonna della coda e la sezione
    out.append(([C[J_CODA][-1], C[J_CODA + 1][-1], FONDO_LUNOTTO[0]], ("angolo", 0, 0)))
    out.append(([C[J_CODA][-1], FONDO_LUNOTTO[0], righe[1][2][2][0]], ("angolo", 1, 0)))
    return out
