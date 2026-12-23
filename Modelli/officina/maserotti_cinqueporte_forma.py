"""La superficie della Maserotti Cinqueporte, dalle misure di maserotti_cinqueporte_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda (vedi lamina.py):
- fascia bassa, dal fondo alla linea "alta" (bordo davanti del cofano, orlo del faro, poi una linea poco sotto la spalla,
  infine il labbro del baule): una lamina sola, perché la fiancata è tutta tonda;
- sopra, una sezione a y costante fino alla mezzeria: spalla, cresta del parafango (poi cintura dei vetri), fianco dei vetri,
  bordo delle porte, montante o costola del tetto, tetto. Sul cofano il settimo punto è la nervatura della V;
- la punta del cofano e il bordo del baule sono due toppe.
"""
import json
import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "maserotti_cinqueporte_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.90, 1.95)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti
S = lambda x, y: GIRO.da((x, y))[0]


def _punti():
    out = []
    metti = lambda pts, l=1.0: out.extend((np.array(q, float), l * FIDO) for q in pts)
    q = D["porte"]
    for k in ("davanti", "mezzo", "dietro"):
        metti([(x, q[k][0], z) for x, z in zip(q[k][1:], q["quote"])])
    for a, b, ys in (("davanti", "mezzo", (-0.5, -0.15)), ("mezzo", "dietro", (0.5,))):
        for y in ys:
            t = (y - q[a][0]) / (q[b][0] - q[a][0])
            metti([(x0 + (x1 - x0) * t, y, z) for x0, x1, z in zip(q[a][1:], q[b][1:], q["quote"])], 2)
    for k in ("cofano_muso", "muso_faro", "alta", "labbro", "faro_giu", "faro_su", "paraurti_su", "fanale_est", "fanale_int", "baule_giu", "coda_su", "fregio_su", "fregio_giu"):
        metti(L[k])
    m = D["muso_cilindro"]
    for z, r in zip(m["quote"], m["rientro"]):
        metti([(x, y + r, z) for x, y in m["pianta"]])
    metti(D["punti"], 1.5)
    metti([(0, y, z) for y, z in D["profilo_muso"] + D["profilo_coda"]])
    return out


_LAMINA = lamina_in_giro(GIRO, _punti())


def fianco(s, z):
    """Punto (x, y, z) della fascia bassa."""
    x, y = GIRO.a_xy(s, float(_LAMINA((s, z * 1.3))[0]))
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco, sotto la linea alta."""
    s = S(0.89, y)
    for _ in range(12):
        s = S(fianco(s, z)[0], y)
    return fianco(s, z)[0]


# ---- le righe della fascia bassa -----------------------------------------------------------------------------
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
_alta = _riga(L["cofano_muso"][:-1] + L["muso_faro"] + L["faro_su"][4:6] + L["alta"] + L["labbro"])
RIGHE = [_riga([(0, -2.33, 0.206), (0.45, -2.27, 0.206), (0.62, -2.19, 0.198), (0.74, -2.09, 0.182), (0.80, -2.01, 0.172), (0.86, -1.93, 0.160), (0.86, -1.70, 0.157),
                (0.845, -1.0, 0.157), (0.845, 0, 0.158), (0.845, 1.0, 0.158), (0.87, 1.70, 0.185), (0.86, 1.94, 0.200), (0.82, 2.10, 0.232), (0.78, 2.22, 0.252), (0.72, 2.38, 0.270),
                (0.50, 2.49, 0.274), (0, 2.55, 0.276)]),
         _riga([(0, -2.40, 0.262), (0.45, -2.33, 0.262), (0.72, -2.16, 0.255), (0.86, -1.93, 0.240), (0.87, -1.2, 0.225), (0.86, 0, 0.222), (0.87, 1.2, 0.226), (0.895, 1.94, 0.290),
                (0.82, 2.25, 0.315), (0.60, 2.53, 0.322), (0, 2.61, 0.324)]),
         _riga([(0, -2.415, 0.372), (0.45, -2.34, 0.375), (0.78, -2.13, 0.380), (0.89, -1.92, 0.345), (0.88, -1.0, 0.310), (0.86, 0, 0.302), (0.87, 1.0, 0.305), (0.91, 1.94, 0.395),
                (0.80, 2.40, 0.405), (0.55, 2.57, 0.408), (0, 2.63, 0.410)]),
         _riga([(0, -2.418, 0.455), (0.45, -2.34, 0.455), (0.80, -2.12, 0.468), (0.90, -1.92, 0.470), (0.89, -1.0, 0.460), (0.90, 0, 0.460), (0.91, 1.1, 0.470), (0.925, 1.94, 0.540)] + L["fregio_giu"][::-1]),
         _riga([(0, -2.418, 0.545)] + L["paraurti_su"][:-1] + [(0.90, -1.90, 0.562), (0.90, -1.0, 0.590), (0.916, 0, 0.590), (0.92, 1.1, 0.595), (0.93, 1.94, 0.612)] + L["fregio_su"][::-1]),
         _riga([(0, -2.41, 0.652), (0.35, -2.37, 0.645), (0.44, -2.33, 0.620), (0.52, -2.24, 0.615), (0.65, -2.17, 0.625), (0.80, -2.04, 0.645), (0.86, -1.93, 0.655), (0.91, -1.80, 0.690),
                (0.92, -1.5, 0.752), (0.90, -1.1, 0.715), (0.918, 0, 0.715), (0.92, 1.0, 0.720), (0.945, 1.5, 0.752), (0.93, 1.85, 0.690)] + L["coda_su"][:-2][::-1])]
FRAZIONI = (0.36, 0.70, 1.0)                 # le righe fra l'ultima e la linea alta


def colonna(s):
    """I punti della fascia bassa a s, dal fondo alla linea alta."""
    zp, za = RIGHE[-1](s), _alta(s)
    return [fianco(s, r(s)) for r in RIGHE] + [fianco(s, zp + (za - zp) * f) for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
N_SOPRA = 10                                 # punti di una sezione, compresi i due estremi
centro = morbida(D["mezzeria"][:13])
_dietro = morbida(D["mezzeria"][14:])
_c = lambda pts, k: morbida([(p[1], p[k]) for p in pts])
_sx, _sz = (_c(L["spalla"], k) for k in (0, 2))
_ex, _ez = (_c(L["cresta"] + L["cintura"][1:], k) for k in (0, 2))      # cresta del parafango, poi cintura dei vetri, poi spalla del baule
_gx, _gz = (_c(L["gronda"][:-1], k) for k in (0, 2))
_wx, _wz = (_c(L["cofano"] + L["parabrezza"][1:] + L["costola"][1:] + L["lunotto"][1:] + L["baule"][1:], k) for k in (0, 2))
_vx, _vz = (_c(L["v"], k) for k in (0, 2))
_mez = tab(D["mezzeria"])
z_centro = lambda y: centro(y) if y < -1.12 else _dietro(y) if y > -0.985 else float(np.interp(y, *_mez))
_fra = lambda p, q, t, su=0.0: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + su * 4 * t * (1 - t))


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    a, zc = (xa, za), z_centro(y)
    w = (_wx(y), _wz(y))
    if y < -0.90:
        v = (_vx(y), _vz(y)) if y < -1.06 else (0.25, zc - 0.001)
        if y < -2.13:                        # punta del cofano: la linea alta è il bordo del cofano
            out = [_fra(a, v, t, 0.004) for t in (0, 0.14, 0.28, 0.42, 0.60, 0.80)]
        else:
            e = (_ex(y), _ez(y))
            if y < -2.107:
                out = [a, _fra(a, w, 0.33), _fra(a, w, 0.67), w]
            else:
                out = [a, (_sx(y), _sz(y)) if y > -2.07 else _fra(a, e, 0.5), e, w]
            nerv = misto(0, 0.013, y, -2.12, -1.95) * misto(1, 0, y, -1.35, -1.06)      # la nervatura sporge
            out += [_fra(w, v, t, 0.012) for t in (0.33, 0.70)]
            v = (v[0], v[1] + nerv)
        cofano = out + [v, (v[0] * 0.72, zc + 0.001), (v[0] * 0.33, zc), (0.0, zc)]
        if y < -1.10:
            return cofano
    sp, e = (_sx(y), _sz(y)), (_ex(y), _ez(y))
    if y < -0.70:
        g = _fra(e, w, 0.55)
    elif y < 1.24:
        g = (_gx(y), _gz(y))
    else:
        m = _fra(e, w, 0.62)
        alto = max(0.0, min(1.0, (w[1] - e[1]) / 0.25))
        m = (m[0] + 0.022 * alto, m[1] + 0.012 * alto)
        k = misto(0, 1, y, 1.24, 1.42)
        g = (_gx(min(y, 1.30)), _gz(min(y, 1.30)))
        g = (g[0] + (m[0] - g[0]) * k, g[1] + (m[1] - g[1]) * k)
    alto = max(0.0, min(1.0, (g[1] - e[1]) / 0.35))
    p1, p2 = ((e[0] + (g[0] - e[0]) * t + b * alto, e[1] + (g[1] - e[1]) * t) for t, b in ((0.33, 0.026), (0.67, 0.029)))
    tetto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** 2.4)
    x5, x6 = w[0] * 0.70, w[0] * 0.36
    cabina = [a, sp, e, p1, p2, g, w, (x5, tetto(x5)), (x6, tetto(x6)), (0.0, zc)]
    if y >= -0.90:
        return cabina
    k = misto(0, 1, y, -1.10, -0.92)
    return [_fra(b, c, k) for b, c in zip(cofano, cabina)]


# ---- la griglia ----------------------------------------------------------------------------------------------
X_MUSO = (0.0, 0.05, 0.10, 0.155, 0.21, 0.265, 0.32, 0.36, 0.40, 0.43)      # punti del bordo davanti del cofano
FARO = ((0.510, -2.112), (0.62, -2.100), (0.72, -2.078), (0.752, -2.04))
Y_FIANCO = (-1.995, -1.93, -1.85, -1.75, -1.64, -1.53, -1.42, -1.31, -1.21, -1.13, -1.06, -1.0, -0.95, -0.90, -0.85, -0.805, -0.75, -0.70, -0.62, -0.52, -0.42, -0.31, -0.20,
            -0.13, -0.08, 0.02, 0.14, 0.28, 0.44, 0.60, 0.76, 0.90, 1.02, 1.12, 1.20, 1.26, 1.31, 1.355, 1.40, 1.46, 1.54, 1.63, 1.72, 1.81, 1.88, 1.935, 1.99, 2.05, 2.13, 2.22, 2.30)
CODA_X = (0.725, 0.700, 0.675, 0.655, 0.630, 0.610, 0.587, 0.400, 0.200, 0.0)
Y_CODA = 2.375


def colonne():
    xs, ys = tab([(x, y) for x, y, _ in L["cofano_muso"]])
    fila = lambda pts, x: float(np.interp(x, *tab([(p[0], p[1]) for p in pts])))
    muso = [S(x, float(np.interp(x, xs, ys))) for x in X_MUSO] + [S(x, y) for x, y in FARO]
    lato = [S(fila([(y_, x_, 0) for x_, y_, _ in L["alta"]], y), y) for y in Y_FIANCO + (Y_CODA,)]
    return muso + lato + [S(x, fila(L["labbro"], x)) for x in CODA_X]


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


def x_di(y, z):
    """Mezza larghezza a (y, z) su tutto il fianco, vetri compresi."""
    za = _alta(S(0.86, y))
    if z <= za:
        return x_fianco(y, z)
    q = sezione((x_fianco(y, za), y, za))[:7]
    return float(np.interp(z, [p[1] for p in q], [p[0] for p in q]))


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
    labbro, fine = [C[J_CODA + 1 + i][-1] for i in range(N_SOPRA)], Z[J_CODA]                # bordo del baule
    for nome, giro, p, q in (("muso", 1, bordo, sez), ("coda", -1, labbro, fine)):
        for i in range(N_SOPRA - 1):
            out.append(([p[i + 1], p[i], q[i], q[i + 1]][::giro], (nome, 0, i)))
    return out
