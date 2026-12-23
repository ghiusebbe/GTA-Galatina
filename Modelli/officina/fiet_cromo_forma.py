"""La superficie della Fiet Cromo, dalle misure di fiet_cromo_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda:
- fascia bassa, dal fondo alla linea "alta" (labbro del cofano, piega della spalla, cintura dei vetri, bordo della coda):
  due superfici a lamina (vedi lamina.py), una per i paraurti e una per la lamiera sopra; fra le due c'è il gradino dei
  paraurti, che verso i passaruota sparisce. A 68 cm da terra corre la piega della fiancata, un gradino di mezzo
  centimetro che in coda diventa la mensola sotto i fanali;
- sopra, una sezione a y costante fino alla mezzeria: sul cofano passa per la fessura del parafango, sull'abitacolo per
  il bordo delle porte e quello del tetto, dietro per la fessura e per il vetro del portellone;
- il labbro del cofano e il bordo della coda sono due toppe fra il bordo e la prima (o l'ultima) sezione.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "fiet_cromo_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.62, 1.66)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti


def _punti():
    """Punti della lamiera (sopra i paraurti) e dei paraurti."""
    su, giu = [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    fianchi = [(x, y, z) for x, z in D["porta_sezione"] for y in (-0.70, -0.35, 0.0, 0.35, 0.70)]
    fianchi += [(x - 0.001, 1.0, z) for x, z in D["porta_sezione"] if z > 0.55]
    metti(su, fianchi + D["aggiunti"])
    metti(giu, [q for q in fianchi if q[2] < 0.70])
    metti(giu, [(0.872, -1.25, 0.60), (0.864, -1.25, 0.47), (0.871, 1.25, 0.60), (0.862, 1.25, 0.46)])
    metti(giu, [(0.80, -1.70, 0.25), (0.805, -1.70, 0.305), (0.795, 1.70, 0.26), (0.808, 1.70, 0.33)])
    for nome in ("cofano_muso", "spalla", "cintura", "fianco_coda", "coda_su"):
        metti(su, L[nome][1 if nome == "spalla" else 0:])
    for nome in ("faro_su", "faro_giu", "freccia_giu"):
        metti(su, L[nome], 2)
    for nome in ("paraurti_ant_su", "paraurti_post_su"):                    # la lamiera riparte in piedi dal gradino
        metti(su, L[nome])
        metti(su, [(x, y, z - 0.05) for x, y, z in L[nome]], 3)
    for nome in ("paraurti_ant", "paraurti_post", "filo_ant", "filo_post"):
        metti(giu, L[nome])
    metti(giu, [(x * 0.995, y + 0.004, 0.545) for x, y, _ in L["paraurti_ant"]] + [(x * 0.997, y - 0.005, 0.552) for x, y, _ in L["paraurti_post"]])
    metti(giu, [(0, y, z) for y, z in D["profilo_muso"] if z < 0.55] + [(0, y, z) for y, z in D["profilo_coda"] if z < 0.56])
    # la gonna verniciata sotto la riga chiara rientra di 10 cm davanti e di 8 dietro, tutt'attorno
    for nome, z0, dy in (("filo_ant", 0.305, 0.096), ("filo_ant", 0.250, 0.106), ("filo_post", 0.345, -0.067), ("filo_post", 0.325, -0.080)):
        k = 0.965 if z0 > 0.27 else 0.955
        metti(giu, [(x * k, y + dy * min(1, (abs(y) - 1.6) / 0.45), z0) for x, y, _ in L[nome][:-1]], 3)
    return su, giu


_SU, _GIU = (lamina_in_giro(GIRO, p) for p in _punti())
S = lambda x, y: GIRO.da((x, y))[0]
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
z_piega = _riga([(0, -2.18, 0.640), (0.8, -1.93, 0.645), (0.86, -1.55, 0.660), (0.868, -1.25, 0.669)] + L["piega"] + [(0.72, 2.10, 0.688), (0, 2.17, 0.688)])


def scalino(s):
    """Altezza del gradino della piega: netto sulla fiancata, più dolce sulla mensola della coda."""
    return 0.006 + 0.010 * misto(0, 1, s, S(0.80, 2.03), S(0.70, 2.11))


def _piega(s, z):
    """Quanto sporge la lamiera attorno alla piega della fiancata: niente sul muso, 7 mm sulle porte, 3 cm in coda."""
    y = s - GIRO.quarto - GIRO.a
    alto = 0.007 * misto(0, 1, y, -1.30, -1.0) + 0.024 * misto(0, 1, s, S(0.80, 2.03), S(0.70, 2.11))
    d = z - z_piega(s)
    k = 1 - d / scalino(s) if d > 0 else 1 + d / 0.11
    return alto * max(0.0, k)


def lamiera(s, z):
    x, y = GIRO.a_xy(s, float(_SU((s, z * 1.3))[0]) + _piega(s, z))
    return x, y, z


def paraurti(s, z):
    """Sotto la riga dei paraurti; lungo le porte è la stessa lamiera di sopra."""
    a, b = float(_SU((s, z * 1.3))[0]) + _piega(s, z), float(_GIU((s, z * 1.3))[0])
    y = s - GIRO.quarto - GIRO.a             # sulle porte coincide con la y
    k = misto(1, 0, y, -1.50, -1.0) if y < 0 else misto(0, 1, y, 1.0, 1.5)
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


_alta = _riga(L["cofano_muso"] + L["spalla"][1:] + L["cintura"] + L["fianco_coda"][1:] + L["coda_su"][:-1])
# righe della fascia bassa: fondo, bordo sotto le porte (e spigolo della gonna), riga chiara, labbro del paraurti, lamiera
RIGHE = [_riga([(0, -2.12, 0.245), (0.8, -1.7, 0.243), (0.8, -0.95, 0.24), (0.8, 0.65, 0.24), (0.8, 1.0, 0.215), (0.8, 1.30, 0.22), (0.8, 1.70, 0.243), (0.78, 1.90, 0.275),
                (0.74, 2.05, 0.302), (0.6, 2.13, 0.32), (0, 2.15, 0.325)]),
         _riga([(0, -2.13, 0.305), (0.8, -1.7, 0.303), (0.83, -0.95, 0.31), (0.83, 1.0, 0.31), (0.81, 1.70, 0.325), (0.77, 2.05, 0.345), (0, 2.165, 0.355)]),
         _riga(L["filo_ant"] + [(0.86, -1.0, 0.42), (0.86, 1.0, 0.42)] + L["filo_post"][::-1]),
         _riga([(0, -2.246, 0.543), (0.86, -1.6, 0.545), (0.868, -0.9, 0.51), (0.868, 0.9, 0.51), (0.862, 1.6, 0.552), (0, 2.267, 0.554)]),
         _riga(L["paraurti_ant_su"] + [(0.872, -1.2, 0.577), (0.872, 0, 0.580), (0.872, 1.2, 0.583)] + L["paraurti_post_su"][::-1])]
FRAZIONI = (0.36, 0.70, 1.0)                 # le altre righe, fra la piega e la linea alta


def z_righe(s):
    z = [r(s) for r in RIGHE]
    p = z_piega(s)
    a = _alta(s)
    b = p + scalino(s)
    return z + [p, b] + [b + (a - b) * f for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
centro = morbida(D["mezzeria"])
_due = lambda pts: tuple(morbida([(p[1], p[k]) for p in pts]) for k in (0, 2))
_vx, _vz = _due(L["cofano"][:-1] + [(0.757, -0.95, 0.934)])                # fessura fra cofano e parafango
_gx, _gz = _due(L["gronda"] + L["montante_c"])                             # bordo delle porte, poi fessura del portellone
_wx, _wz = _due(L["parabrezza"][6:15] + L["gocciolatoio"][1:-1] + L["lunotto"])     # bordo del parabrezza, del tetto, del lunotto
N_SOPRA = 8                                  # punti di una sezione, compresi i due estremi
FR_X = (1.0, 0.95, 0.885, 0.73, 0.555, 0.36, 0.18, 0.0)                    # dove stanno i punti sul labbro del cofano e in coda
Y_COFANO, Y_CODA = -1.95, 2.06               # prima e ultima sezione


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    if y < -0.85:                            # cofano: parafango fino alla fessura, poi il cofano con la sua piega a x = 0,44
        xv, zv = _vx(y), _vz(y)
        xp = 0.415 - 0.045 * (y + 2.0) / -1.0
        zp = zv + (zc - zv) * 0.70
        q = lambda t: (xv + (xp - xv) * t, zv + (zp - zv) * (t + 0.35 * t * (1 - t)))
        cofano = [(xa, za), ((xa + xv) / 2, (za + zv) / 2 + 0.003), (xv, zv), q(0.5), (xp, zp), (xp * 0.66, zp + (zc - zp) * 0.62),
                  (xp * 0.33, zp + (zc - zp) * 0.92), (0.0, zc)]
        if y < -1.0:
            return cofano
    g, w = (_gx(y), _gz(y)), (_wx(y), _wz(y))
    alto = max(0.0, min(1.0, (g[1] - za) / 0.40))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    p1, p2 = p(0.33, 0.027), p(0.67, 0.027)
    if y > 1.55:                             # in coda la fessura del portellone scende sulla linea alta
        k = misto(0, 1, y, 1.55, 1.66)
        m = lambda t: (xa + (w[0] - xa) * t, za + (w[1] - za) * t)
        p1, p2, g = (tuple(u + (v - u) * k for u, v in zip(b, m(t))) for b, t in ((p1, 0.28), (p2, 0.55), (g, 0.80)))
    esp = 2.0 if y > 1.2 or y < -0.35 else 2.4
    tetto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** esp)
    x5, x6 = w[0] * 0.70, w[0] * 0.36
    cabina = [(xa, za), p1, p2, g, w, (x5, tetto(x5)), (x6, tetto(x6)), (0.0, zc)]
    if y >= -0.85:
        return cabina
    k = misto(0, 1, y, -1.0, -0.85)
    return [(b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k) for b, c in zip(cofano, cabina)]


# ---- la griglia ----------------------------------------------------------------------------------------------
def _s_bordo(linea):
    """s dei punti della toppa sul bordo, alle ascisse FR_X dell'angolo."""
    xs, ys = tab([(x, y) for x, y, _ in linea])
    xa = xs[-1]
    return [S(xa * f, float(np.interp(xa * f, xs, ys))) for f in reversed(FR_X)]


ANGOLO_MUSO = L["cofano_muso"] + [(0.775, Y_COFANO, 0.759)]
ANGOLO_CODA = L["coda_su"][:-3] + [(0.705, 2.078, 0.950), (0.732, Y_CODA, 0.937)]
Y_FIANCO = (-1.60, -1.50, -1.40, -1.30, -1.20, -1.11, -1.05, -1.0, -0.95, -0.90, -0.85, -0.80, -0.75, -0.70, -0.60, -0.50, -0.40, -0.35, -0.30, -0.25, -0.19,
            -0.05, 0.12, 0.30, 0.50, 0.70, 0.88, 1.0, 1.06, 1.12, 1.20, 1.25, 1.30, 1.40, 1.50, 1.60, 1.65)


def colonne():
    q = GIRO.quarto
    muso = _s_bordo(ANGOLO_MUSO)
    coda = _s_bordo(ANGOLO_CODA)
    muso += [S(x, y) for x, y in ((0.790, -1.875), (0.799, -1.79), (0.807, -1.70))]
    dopo = [S(x, y) for x, y in ((0.780, 1.70), (0.776, 1.78), (0.768, 1.87), (0.761, 1.95), (0.752, 2.01), (0.744, 2.04))]
    return muso + [q + y + GIRO.a for y in Y_FIANCO] + dopo + coda[::-1]


J_COFANO = N_SOPRA - 1
J_CODA = len(colonne()) - N_SOPRA


def griglia():
    """(colonne, sezioni): colonne[j] = fascia bassa dal fondo alla linea alta; sezioni[j] = dalla linea alta alla mezzeria."""
    C, Z = [], []
    n = len(colonne())
    for j, s in enumerate(colonne()):
        zz = z_righe(s)
        col = [(paraurti if k < 4 else lamiera)(s, z) for k, z in enumerate(zz)]
        if j in (0, n - 1):
            col = [(0.0, y, z) for _, y, z in col]
        C.append(col)
        a = col[-1]
        Z.append([a] + [(x, a[1], z) for x, z in sezione(a)[1:]] if J_COFANO <= j <= J_CODA else None)
    return C, Z


def toppa(bordo, sez, quote):
    """Dal bordo (centro -> angolo) alla sezione (angolo -> centro): righe di punti (dall'angolo al centro), una per quota.
    In mezzo la quota viene dalla mezzeria: scarto fra la linea del centro e la corda, distribuito in larghezza."""
    b = bordo[::-1]
    righe = [b]
    for t in quote:
        r = []
        yc = b[-1][1] + (sez[-1][1] - b[-1][1]) * t
        gonfio = centro(yc) - (b[-1][2] + (sez[-1][2] - b[-1][2]) * t)
        for p, q in zip(b, sez):
            f = 1 - (p[0] / max(b[0][0], 1e-6)) ** 6
            r.append(tuple(u + (v - u) * t for u, v in zip(p[:2], q[:2])) + (p[2] + (q[2] - p[2]) * t + gonfio * f,))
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
    for nome, bordo, sez, quote, giro in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.07, 0.22, 0.55), 1),
                                          ("coda", [C[n - 1 - j][-1] for j in range(N_SOPRA)], Z[J_CODA], (0.18,), -1)):
        R = toppa(bordo, sez, quote)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                f = [p[i + 1], p[i], q[i], q[i + 1]]
                out.append((f[::giro], (nome, r, i)))
    return out
