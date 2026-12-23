"""La superficie della Fiet Seicentu, dalle misure di fiet_seicento_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda (stesso metodo di fiet_marea_forma.py):
- fascia bassa, dal fondo alla linea "alta" (bordo del cofano, cintura dei vetri, metà del lunotto): due superfici a lamina
  (vedi lamina.py), paraurti e lamiera, che si toccano a spigolo sulla riga che gira attorno ai paraurti;
- sopra, una sezione a y costante fino alla mezzeria: fianco dei vetri, bordo alto della porta, spalla del tetto, tetto.
  Fra cofano e parabrezza il punto della spalla corre sulla base del parabrezza, così la piega cade sulla linea vera;
- la punta del cofano e il portellone sono due toppe fra il bordo e la prima (o l'ultima) sezione.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "fiet_seicento_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.18, 1.06)
FIDO = 2e-3                                  # quanto la superficie può scostarsi dai punti letti
S = lambda x, y: GIRO.da((x, y))[0]


def _punti():
    """Punti della lamiera (sopra la riga dei paraurti) e dei paraurti."""
    su, giu = [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    stretta = morbida([(-0.75, 0.004), (-0.3, 0.0), (0.1, 0.001), (0.4, 0.006), (0.7, 0.013)])   # la fiancata non è dritta
    fianchi = [(x - stretta(y), y, z) for x, z in D["porta_sezione"] for y in (-0.70, -0.35, 0.0, 0.35, 0.65)]
    fianchi += [(x - 0.018, 0.95, z) for x, z in D["porta_sezione"] if 0.45 < z < 0.75]
    metti(su, [q for q in fianchi if q[2] < 0.88] + D["aggiunti"])
    metti(giu, [q for q in fianchi if q[2] < 0.70])
    metti(su, L["cofano"][:-1])
    metti(su, L["cofano_muso"])
    metti(su, L["faro_su"][2:] + L["faro_giu"][1:-1])
    metti(su, L["faro_freccia"][1:-1], 2)
    metti(su, [(x, y, z) for y, x, z in D["cintura"]], 1.5)
    metti(su, [(0.712 - stretta(y), y, z) for y, z in ((-0.4, 0.885), (-0.2, 0.891), (0.0, 0.90), (0.2, 0.907), (0.46, 0.915))])
    metti(su, [(x, y, 0.96) for x, y in D["pianta_coda"][:-1]])
    metti(su, D["coda_pianta_bassa"])
    metti(su, [q for q in L["portellone"] if q[2] < 0.90])
    metti(su, L["fanale_su"] + L["fanale_giu"] + L["portellone_giu"])
    metti(su, L["paraurti_ant_su"] + L["paraurti_post_su"])
    metti(su, [(0, y, z) for y, z in D["profilo_coda"] if z > 0.60])
    for nome in ("paraurti_ant_spigolo", "paraurti_post_spigolo"):           # la riga è di tutte e due le superfici
        metti(su, L[nome], 0.5)
        metti(giu, L[nome], 0.5)
    metti(giu, L["paraurti_ant"] + L["paraurti_post"])
    metti(giu, [(0, y, z) for y, z in D["profilo_muso"] if 0.25 < z < 0.56] + [(0, y, z) for y, z in D["profilo_coda"] if 0.29 < z < 0.54])
    # sotto la fascia il paraurti rientra di poco, tutt'attorno: (z, quanto rientra al centro)
    for z, dentro in ((0.485, 0.003), (0.40, 0.022), (0.335, 0.034), (0.27, 0.036), (0.235, 0.055)):
        metti(giu, [(x * (1 - 0.25 * dentro), y + dentro * misto(1, 0.45, y, -1.65, -1.38), z) for x, y, _ in L["paraurti_ant"][3:]], 3)
    for z, dentro in ((0.45, 0.010), (0.38, 0.028), (0.33, 0.022), (0.295, 0.050)):
        metti(giu, [(x * (1 - 0.6 * dentro), y - dentro * misto(0.4, 1, y, 1.38, 1.5), z) for x, y, _ in L["paraurti_post"][1:]], 3)
    return su, giu


_SU, _GIU = (lamina_in_giro(GIRO, p) for p in _punti())


def lamiera(s, z):
    x, y = GIRO.a_xy(s, float(_SU((s, z * 1.3))[0]))
    return x, y, z


def paraurti(s, z):
    """Sotto la riga dei paraurti; lungo le porte è la stessa lamiera di sopra."""
    a, b = float(_SU((s, z * 1.3))[0]), float(_GIU((s, z * 1.3))[0])
    y = s - GIRO.quarto - GIRO.a
    k = misto(1, 0, y, -1.0, -0.70) if y < 0 else misto(0, 1, y, 0.75, 1.0)
    x, y = GIRO.a_xy(s, a + (b - a) * k)
    return x, y, z


def z_riga(s):
    """Quota della riga dei paraurti (e, fra le ruote, della riga che li unisce)."""
    return RIGHE[4](s)


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco."""
    s = S(0.74, y)
    for _ in range(12):
        x = (lamiera if z > z_riga(s) else paraurti)(s, z)[0]
        s = S(x, y)
    return x


# ---- la fascia bassa: linea alta e righe ---------------------------------------------------------------------
ALTA_MUSO = [(0, -1.665, 0.622), (0.10, -1.663, 0.622), (0.20, -1.656, 0.622), (0.30, -1.646, 0.624), (0.36, -1.637, 0.634), (0.42, -1.625, 0.648),
             (0.48, -1.607, 0.664), (0.54, -1.577, 0.685), (0.585, -1.540, 0.708), (0.602, -1.505, 0.732)]
_alta = morbida([(S(x, y), z) for x, y, z in ALTA_MUSO + L["cofano"][1:] + L["parafango_su"][1:]] + [(S(x, y), z) for y, x, z in D["cintura"][1:]] +
                [(S(0.60, 1.43), 0.96), (GIRO.totale, 0.96)])
# righe della fascia bassa, dal fondo in su
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
RIGHE = [_riga([(0, -1.66, 0.238), (0.55, -1.60, 0.234), (0.68, -1.45, 0.229), (0.69, -1.0, 0.22), (0.68, -0.7, 0.218), (0.68, 0.8, 0.218), (0.69, 1.1, 0.24),
                (0.70, 1.38, 0.296), (0.66, 1.46, 0.290), (0.5, 1.52, 0.290), (0, 1.55, 0.290)]),
         _riga([(0, -1.70, 0.273), (0.40, -1.67, 0.275), (0.60, -1.60, 0.284), (0.68, -1.45, 0.295), (0.69, -1.0, 0.27), (0.69, -0.75, 0.256), (0.69, 0.8, 0.256),
                (0.70, 1.1, 0.285), (0.71, 1.38, 0.330), (0, 1.565, 0.330)]),
         _riga([(0, -1.712, 0.40), (0.69, -1.45, 0.40), (0.71, -0.9, 0.36), (0.71, -0.7, 0.345), (0.71, 0.7, 0.345), (0.72, 1.0, 0.37), (0.71, 1.4, 0.41), (0, 1.565, 0.41)]),
         _riga([(0, -1.738, 0.485), (0.70, -1.42, 0.49), (0.735, -0.8, 0.45), (0.735, 0.8, 0.45), (0.72, 1.38, 0.485), (0, 1.58, 0.485)]),
         _riga([(0, -1.738, 0.548), (0.60, -1.654, 0.548), (0.70, -1.42, 0.55), (0.74, -0.9, 0.55), (0.74, 0.9, 0.55), (0.72, 1.30, 0.555)] +
               [(x, y, z) for x, y, z in L["paraurti_post_spigolo"][::-1][1:]])]
_spigolo = _riga(L["paraurti_ant_spigolo"] + [(0.742, -1.1, 0.60), (0.745, -0.7, 0.62), (0.745, 0.7, 0.62), (0.735, 1.1, 0.605), (0.731, 1.24, 0.60), (0.715, 1.33, 0.605)] +
                 [(0.67, 1.42, 0.588), (0.5, 1.53, 0.584), (0.3, 1.565, 0.588), (0, 1.572, 0.590)])
FRAZIONI = (0.27, 0.52, 0.73, 0.88, 1.0)     # le altre righe, fra quella dei paraurti e la linea alta


def z_righe(s):
    z = [r(s) for r in RIGHE] + [_spigolo(s)]
    a = _alta(s)
    return z + [z[-1] + (a - z[-1]) * f for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
centro = morbida(D["mezzeria"])
_gx, _gz = (morbida([(p[1], p[k]) for p in L["gronda"][1:-1] + [(0.4895, 0.5, 1.397), (0.489, 0.7, 1.389), (0.488, 0.9, 1.377), (0.488, 1.05, 1.364),
                                                               (0.490, 1.15, 1.350), (0.497, 1.21, 1.332), (0.510, 1.25, 1.296), (0.529, 1.28, 1.245),
                                                               (0.561, 1.32, 1.171), (0.597, 1.35, 1.087), (0.630, 1.37, 1.000), (0.640, 1.38, 0.968)]]) for k in (0, 2))
_bordo = L["parabrezza"][8:17] + [(0.488, -0.20, 1.343), (0.478, -0.15, 1.366), (0.473, -0.10, 1.377), (0.468, 0.0, 1.390), (0.466, 0.1, 1.398), (0.465, 0.3, 1.4025),
                                  (0.464, 0.5, 1.402), (0.462, 0.7, 1.395), (0.460, 0.9, 1.384), (0.458, 1.05, 1.372), (0.458, 1.15, 1.361), (0.462, 1.20, 1.353),
                                  (0.485, 1.245, 1.33), (0.510, 1.275, 1.28), (0.550, 1.32, 1.19), (0.590, 1.35, 1.10), (0.625, 1.370, 1.01), (0.637, 1.38, 0.975)]
_wx, _wz = (morbida([(p[1], p[k]) for p in _bordo]) for k in (0, 2))
FR_X = (1.0, 0.94, 0.85, 0.73, 0.58, 0.40, 0.20, 0.0)                      # dove stanno i punti su cofano e portellone
N_SOPRA = len(FR_X) + 1                      # il punto in più è sulla spalla del tetto
Y_COFANO, Y_CODA = -1.565, 1.43              # prima e ultima sezione
_esp_cofano = morbida([(-1.665, 2.4), (-1.61, 2.8), (-1.57, 4.0), (-1.50, 4.2), (-1.40, 3.0), (-1.25, 2.6), (-1.0, 2.4)])
_esp_tetto = morbida([(-0.90, 3.4), (-0.70, 3.4), (-0.45, 3.0), (-0.25, 2.5), (0.0, 2.4), (1.0, 2.4), (1.20, 2.6), (1.29, 4.2), (1.345, 4.8), (1.43, 5.0), (1.52, 5.0)])
FR_X = FR_X[:1] + (0.97,) + FR_X[1:]


FR_PASSO = (1.0, 0.985, 0.97, 0.925, 0.86, 0.75, 0.57, 0.29, 0.0)            # sezione di passaggio: dai punti del tetto a quelli del portellone


def bombata(xa, za, zc, k, e, fr=FR_X):
    return xa * fr[k], za + (zc - za) * (1 - fr[k] ** e)


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    if y < -0.905:
        return [bombata(xa, za, zc, k, _esp_cofano(y)) for k in range(N_SOPRA)]
    e = _esp_tetto(y)
    if y > 1.385:                            # solo portellone: dalla linea alta in su è tutto coda
        return [bombata(xa, za, zc, k, e, FR_PASSO if y < 1.42 else FR_X) for k in range(N_SOPRA)]
    if y < -0.695:                           # la spalla corre sulla base del parabrezza
        xs, ys = tab([(p[0], p[1]) for p in L["parabrezza"][:9]])
        w = (max(0.05, float(np.interp(y, ys, xs))), 0.945)
        g = ((xa + w[0]) / 2, (za + w[1]) / 2 + 0.001)
    else:
        w = (_wx(y), _wz(y))
        g = (_gx(y), _gz(y))
        k = misto(0, 1, y, -0.695, -0.62)
        g = ((xa + w[0]) / 2 * (1 - k) + g[0] * k, (za + w[1]) / 2 * (1 - k) + g[1] * k)
    alto = max(0.0, min(1.0, (g[1] - za) / 0.40))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    tetto = lambda f: (w[0] * f, w[1] + (zc - w[1]) * (1 - f ** e))
    return [(xa, za), p(0.33, 0.010), p(0.67, 0.012), g, w, tetto(0.90), tetto(0.72), tetto(0.38), (0.0, zc)]


# ---- la griglia ----------------------------------------------------------------------------------------------
def _s_bordo(linea):
    """s dei punti della toppa sul bordo, alle ascisse FR_X dell'angolo."""
    xs, ys = tab([(x, y) for x, y, *_ in linea])
    return [S(xs[-1] * f, float(np.interp(xs[-1] * f, xs, ys))) for f in reversed(FR_X)]


ANGOLO_MUSO = ALTA_MUSO[:7] + [(0.56, Y_COFANO)]
ANGOLO_CODA = [p for p in D["pianta_coda"] if p[1] >= Y_CODA]
Y_FIANCO = (-1.16, -1.08, -1.0, -0.95, -0.91, -0.895, -0.88, -0.857, -0.815, -0.772, -0.734, -0.70, -0.67, -0.64, -0.60, -0.55, -0.50, -0.44, -0.38, -0.32, -0.27,
            -0.235, -0.205, -0.17, -0.12, -0.04, 0.08, 0.22, 0.36, 0.50, 0.65, 0.80, 0.93, 1.03)


def colonne():
    muso, coda = _s_bordo(ANGOLO_MUSO), _s_bordo(ANGOLO_CODA)
    muso += [S(x, y) for x, y in ((0.586, -1.538), (0.601, -1.507), (0.600, -1.465), (0.602, -1.40), (0.608, -1.33), (0.614, -1.25))]
    dopo = [S(x, y) for x, y in ((0.656, 1.11), (0.654, 1.17), (0.653, 1.205), (0.652, 1.235), (0.651, 1.255), (0.650, 1.28), (0.649, 1.305), (0.648, 1.328),
                                 (0.647, 1.345), (0.645, 1.362), (0.643, 1.383), (0.628, 1.405))]
    return muso + [GIRO.quarto + y + GIRO.a for y in Y_FIANCO] + dopo + coda[::-1]


J_COFANO = N_SOPRA - 1
J_CODA = len(colonne()) - N_SOPRA


def griglia():
    """(colonne, sezioni): colonne[j] = fascia bassa dal fondo alla linea alta; sezioni[j] = dalla linea alta alla mezzeria."""
    C, Z = [], []
    n = len(colonne())
    for j, s in enumerate(colonne()):
        col = [(paraurti if k < 5 else lamiera)(s, z) for k, z in enumerate(z_righe(s))]
        if j in (0, n - 1):
            col = [(0.0, y, z) for _, y, z in col]
        C.append(col)
        a = col[-1]
        Z.append([a] + [(x, a[1], z) for x, z in sezione(a)[1:]] if J_COFANO <= j <= J_CODA else None)
    return C, Z


def toppa(bordo, sez, quote, esp):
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
            r.append((x, y, ze + (centro(y) - ze) * (1 - min(1.0, x / max(xe, 1e-6)) ** esp(y))))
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
    for nome, bordo, sez, quote, giro, esp in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.15, 0.4, 0.7), 1, _esp_cofano),
                                               ("coda", [C[n - 1 - j][-1] for j in range(N_SOPRA)], Z[J_CODA], (0.25, 0.6), -1, _esp_tetto)):
        R = toppa(bordo, sez, quote, esp)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                f = [p[i + 1], p[i], q[i], q[i + 1]]
                out.append((f[::giro], (nome, r, i)))
    return out
