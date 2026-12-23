"""La superficie della Fiet Bassa Marea SW, dalle misure di fiet_marea_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda:
- fascia bassa, dal fondo alla linea "alta" (bordo davanti e di fianco del cofano, cintura dei vetri, ginocchio del
  portellone): due superfici a lamina (vedi lamina.py), una per i paraurti e una per la lamiera sopra; fra le due c'è il
  gradino dei paraurti, che verso i passaruota sparisce;
- sopra, una sezione a y costante fino alla mezzeria: fianco dei vetri, bordo alto delle porte (o bordo del fanale),
  gocciolatoio (o bordo del portellone), tetto;
- la punta del cofano e il portellone, davanti alla prima sezione e dietro l'ultima, sono due toppe fra il bordo e la
  sezione.
"""
import json
import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "fiet_marea_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.60, 1.75)
FIDO = 2e-3                                  # quanto la superficie può scostarsi dai punti letti


def _punti():
    """Punti della lamiera (sopra i paraurti) e dei paraurti."""
    su, giu = [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    fianchi = [(x, y, z) for x, z in D["porta_sezione"] for y in (-0.70, -0.35, 0.0, 0.35, 0.70)]
    fianchi += [(x - 0.004, 1.0, z) for x, z in D["porta_sezione"] if z > 0.6]
    metti(su, fianchi + D["aggiunti"])
    metti(giu, [q for q in fianchi if q[2] < 0.70])
    metti(giu, [(0.868, -1.25, 0.66), (0.868, -1.25, 0.55), (0.853, 1.3, 0.62), (0.852, 1.3, 0.50)])
    metti(su, L["cofano"][1:-3])
    metti(su, L["cofano_muso"])
    metti(su, L["cintura"], 2)
    metti(su, L["fanale_av"][6:])
    metti(su, [q for q in L["portellone"] if 0.65 < q[2] < 0.99])
    metti(su, L["nero_giu"])
    metti(su, L["lunotto_vetro"][-4:])
    for nome in ("paraurti_ant_su", "paraurti_post_su"):                    # la lamiera riparte in piedi dal gradino
        metti(su, L[nome])
        metti(su, [(x, y, z + 0.03) for x, y, z in L[nome]], 3)
        metti(su, [(x, y, z - 0.05) for x, y, z in L[nome]], 3)
    for nome in ("paraurti_ant", "paraurti_post"):
        metti(giu, L[nome])
    metti(giu, L["nero_ant"] + L["nero_post"])
    metti(giu, [(x, y, 0.40) for x, y, _ in L["paraurti_ant"][:9]], 2)
    metti(su, [(0, y, z) for y, z in D["profilo_muso"] if z > 0.55] + [(0, y, z) for y, z in D["profilo_coda"] if z > 0.62])
    metti(giu, [(0, y, z) for y, z in D["profilo_muso"] if z < 0.50] + [(0, y, z) for y, z in D["profilo_coda"] if z < 0.55])
    # la gonna nera sotto i paraurti rientra di 3 cm davanti e di 2 dietro, tutt'attorno
    metti(giu, [(x * 0.97, y + 0.030 * abs(y + 1.4) / 0.75, 0.24) for x, y, _ in L["nero_ant"]], 3)
    metti(giu, [(x * 0.98, y - 0.022 * abs(y - 1.4) / 0.9, 0.29) for x, y, _ in L["nero_post"]], 3)
    return su, giu


_SU, _GIU = (lamina_in_giro(GIRO, p) for p in _punti())


def lamiera(s, z):
    x, y = GIRO.a_xy(s, float(_SU((s, z * 1.3))[0]))
    return x, y, z


def paraurti(s, z):
    """Sotto la riga dei paraurti; lungo le porte è la stessa lamiera di sopra."""
    a, b = float(_SU((s, z * 1.3))[0]), float(_GIU((s, z * 1.3))[0])
    y = s - GIRO.quarto - GIRO.a             # sulle porte coincide con la y
    k = misto(1, 0, y, -1.45, -1.0) if y < 0 else misto(0, 1, y, 1.0, 1.4)
    x, y = GIRO.a_xy(s, a + (b - a) * k)
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco."""
    s = GIRO.da((0.85, y))[0]
    f = lamiera if z > 0.57 else paraurti
    for _ in range(12):
        x = f(s, z)[0]
        s = GIRO.da((x, y))[0]
    return f(s, z)[0]


S = lambda x, y: GIRO.da((x, y))[0]
_alta = morbida([(S(x, y), z) for x, y, z in L["cofano_muso"][:-1] + L["cofano"][:-3]] +
                [(S(0.77, y), z) for y, z in ((-1.0, 0.940), (-0.90, 0.946), (-0.80, 0.943), (-0.70, 0.926), (-0.55, 0.918), (-0.3, 0.920), (0.0, 0.928),
                                              (0.3, 0.936), (0.7, 0.946), (1.0, 0.953), (1.3, 0.958), (1.6, 0.964))] +
                [(S(0.75, 1.85), 0.971), (S(0.733, 2.03), 0.975), (GIRO.totale, 0.975)])
# righe della fascia bassa: (z al centro del muso, dietro il paraurti davanti, porte, davanti al paraurti dietro, coda)
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
RIGHE = [_riga([(0, -2.12, 0.235), (0.6, -2.03, 0.232), (0.74, -1.85, 0.215), (0.78, -1.68, 0.186), (0.8, -0.95, 0.19), (0.8, 1.0, 0.19), (0.8, 1.65, 0.20),
                (0.79, 1.8, 0.225), (0.75, 2.0, 0.250), (0.65, 2.18, 0.28), (0, 2.27, 0.285)]),
         _riga([(0, -2.155, 0.305), (0.80, -1.6, 0.302), (0.81, -1.1, 0.25), (0.81, -0.8, 0.225), (0.81, 0.95, 0.225), (0.81, 1.3, 0.30)] + L["nero_post"][::-1]),
         _riga([(0, -2.155, 0.41), (0.83, -1.6, 0.41), (0.82, -0.9, 0.32), (0.82, 0.9, 0.32), (0.84, 1.6, 0.45), (0, 2.31, 0.46)]),
         _riga([(0, -2.147, 0.513), (0.85, -1.5, 0.527), (0.85, -0.8, 0.46), (0.85, 0.8, 0.46), (0.846, 1.5, 0.553), (0.6, 2.24, 0.565), (0, 2.305, 0.565)]),
         _riga(L["paraurti_ant_su"] + [(0.86, -1.2, 0.575), (0.86, 0, 0.58), (0.855, 1.2, 0.578)] + L["paraurti_post_su"])]
FRAZIONI = (0.32, 0.62, 0.85, 1.0)     # le altre righe, fra il paraurti e la linea alta


def z_righe(s):
    z = [r(s) for r in RIGHE]
    a = _alta(s)
    return z + [z[-1] + (a - z[-1]) * f for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
centro = morbida(D["mezzeria"])
_c = lambda nome, k, extra=(): morbida([(p[1], p[k]) for p in L[nome]] + list(extra))
_gx, _gz = (morbida([(p[1], p[k]) for p in L["gronda"][:-1] + L["fanale_av"][:5]]) for k in (0, 2))
_bordo = [p for p in L["parabrezza"][6:-4]] + L["gocciolatoio"][:-2] + L["portellone"][:7]
_wx, _wz = (morbida([(p[1], p[k]) for p in [(0.72, -1.0, 0.945), (0.70, -0.95, 0.967)] + _bordo]) for k in (0, 2))
N_SOPRA = 8                                  # punti di una sezione, compresi i due estremi
FR_X = (1.0, 0.86, 0.72, 0.58, 0.44, 0.29, 0.15, 0.0)                      # dove stanno i punti su cofano e portellone
Y_COFANO, Y_CODA = -1.97, 2.155              # prima e ultima sezione
ESP = 2.3


def bombata(xa, za, zc, k):
    x = xa * FR_X[k]
    return x, za + (zc - za) * (1 - FR_X[k] ** ESP)


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    dolce = [bombata(xa, za, zc, k) for k in range(N_SOPRA)]
    if y < -1.05:
        return dolce
    w = (_wx(y), _wz(y))
    if y < -0.78:                            # fra il cofano e la porta: il bordo alto della porta nasce dalla linea alta
        g = (xa + (w[0] - xa) * 0.5, za + (w[1] - za) * 0.5)
        k = misto(0, 1, y, -0.86, -0.78)
        g = (g[0] + (_gx(y) - g[0]) * k, g[1] + (_gz(y) - g[1]) * k)
    else:
        g = (_gx(y), _gz(y))
    if y > 1.96:                             # il bordo del fanale scende sotto la linea alta: da lì in poi a metà strada
        k = misto(0, 1, y, 1.96, 2.04)
        m = (xa + (w[0] - xa) * 0.45, za + (w[1] - za) * 0.45)
        g = (g[0] + (m[0] - g[0]) * k, g[1] + (m[1] - g[1]) * k)
    alto = max(0.0, min(1.0, (g[1] - za) / 0.35))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    p1, p2 = p(0.33, 0.012), p(0.67, 0.012)
    tetto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** (2.3 if y < -0.25 or y > 1.9 else 2.8))
    x5, x6 = w[0] * 0.70, w[0] * 0.36
    cabina = [(xa, za), p1, p2, g, w, (x5, tetto(x5)), (x6, tetto(x6)), (0.0, zc)]
    k = misto(0, 1, y, -1.05, -0.98) * misto(1, 0, y, 2.10, Y_CODA)
    return [(b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k) for b, c in zip(dolce, cabina)]


# ---- la griglia ----------------------------------------------------------------------------------------------
def _s_bordo(linea):
    """s dei punti della toppa sul bordo, alle ascisse FR_X dell'angolo."""
    xs, ys = tab([(x, y) for x, y, _ in linea])
    xa = xs[-1]
    return [S(xa * f, float(np.interp(xa * f, xs, ys))) for f in reversed(FR_X)]


ANGOLO_CODA = [(0.0, 2.234), (0.2, 2.222), (0.4, 2.197), (0.52, 2.177), (0.612, Y_CODA)]
Y_FIANCO = (-1.60, -1.50, -1.40, -1.30, -1.20, -1.11, -1.05, -1.0, -0.95, -0.90, -0.85, -0.79, -0.72, -0.65, -0.57, -0.49, -0.41, -0.33, -0.27, -0.20, -0.10,
            0.03, 0.18, 0.35, 0.52, 0.70, 0.88, 1.03, 1.18, 1.34, 1.50, 1.62, 1.70, 1.75)


def colonne():
    q = GIRO.quarto
    muso = _s_bordo(L["cofano_muso"])
    coda = _s_bordo([(x, y, 0) for x, y in ANGOLO_CODA])
    muso += [S(x, y) for x, y in ((0.622, -1.90), (0.648, -1.80), (0.672, -1.70))]
    dopo = [S(x, y) for x, y in ((0.752, 1.82), (0.745, 1.885), (0.735, 1.95), (0.725, 2.01), (0.705, 2.06), (0.675, 2.105), (0.645, 2.132))]
    return muso + [q + y + GIRO.a for y in Y_FIANCO] + dopo + coda[::-1]


J_COFANO = N_SOPRA - 1
J_CODA = len(colonne()) - N_SOPRA


def griglia():
    """(colonne, sezioni): colonne[j] = fascia bassa dal fondo alla linea alta; sezioni[j] = dalla linea alta alla mezzeria."""
    C, Z = [], []
    for j, s in enumerate(colonne()):
        zz = z_righe(s)
        col = [(paraurti if k < 4 else lamiera)(s, z) for k, z in enumerate(zz)]
        if j in (0, len(colonne()) - 1):
            col = [(0.0, y, z) for _, y, z in col]
        C.append(col)
        a = col[-1]
        Z.append([a] + [(x, a[1], z) for x, z in sezione(a)[1:]] if J_COFANO <= j <= J_CODA else None)
    return C, Z


def toppa(bordo, sez, quote):
    """Dal bordo (centro -> angolo) alla sezione (angolo -> centro): righe di punti (dall'angolo al centro), una per quota."""
    b = bordo[::-1]
    ys, xs = tab([(p[1], p[0]) for p in b])
    _, zs = tab([(p[1], p[2]) for p in b])
    righe = [b]
    for t in quote:
        r = []
        for p, q in zip(b, sez):
            y = p[1] + (q[1] - p[1]) * t
            x = p[0] + (q[0] - p[0]) * t
            xe, ze = float(np.interp(y, ys, xs)), float(np.interp(y, ys, zs))
            r.append((x, y, ze + (centro(y) - ze) * (1 - min(1.0, x / max(xe, 1e-6)) ** ESP)))
        r[0] = b[0]
        righe.append(r)
    return righe + [sez]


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
    for nome, bordo, sez, quote, giro in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.12, 0.32, 0.6), 1),
                                          ("coda", [C[n - 1 - j][-1] for j in range(N_SOPRA)], Z[J_CODA], (0.12, 0.5), -1)):
        R = toppa(bordo, sez, quote)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                f = [p[i + 1], p[i], q[i], q[i + 1]]
                out.append((f[::giro], (nome, r, i)))
    return out
