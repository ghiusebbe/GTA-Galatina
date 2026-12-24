"""Forma della Fiet Scudetto (veicolo 482): una scatola in due maglie, tutta dalle misure di fiet_scudetto_disegno.json.

- parete: colonne che partono dalla mezzeria del muso, girano l'angolo, corrono sul fianco e arrivano alla mezzeria della coda. Ogni
  colonna sale dal bordo basso alla linea alta (attacco del cofano, bordo del parabrezza, bordo del tetto);
- tetto: una sezione per ogni colonna del fianco, dal bordo alto alla mezzeria: cofano, parabrezza, tetto.
Il muso e la coda hanno tante colonne quanti sono i punti di una sezione: le due maglie combaciano punto per punto.
Metri; muso verso -Y, sinistra +X, terra z = 0. Solo numpy: si prova senza Blender.
"""
import json
import os

import numpy as np

from lamina import morbida

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fiet_scudetto_disegno.json"), encoding="utf-8"))
misto = lambda a, b, t, t0, t1: a + (b - a) * (lambda k: k * k * (3 - 2 * k))(min(1.0, max(0.0, (t - t0) / (t1 - t0))))


def _retta(pts):
    q = np.array(sorted(pts), float)
    return lambda v: float(np.interp(v, q[:, 0], q[:, 1]))


_zy = lambda pts: _retta([(z, y) for y, z in pts])
muso_y, coda_y, paraurti_y = _zy(D["muso"]), _zy(D["coda"]), _zy(D["coda_paraurti"])
largo = morbida([(z, x) for x, z in D["sezione"]])
alto_x, alto_z = (morbida([(p[1], p[k]) for p in D["alto"]]) for k in (0, 2))
canale_x, canale_z = (morbida([(p[1], p[k]) for p in D["canale"]]) for k in (0, 2))
mezzeria = morbida(D["mezzeria"])
cintura, piega_a, piega_b = (morbida(D[k]) for k in ("cintura", "piega_a", "piega_b"))

# ---- pianta: quanto si arretra il muso (e la coda) verso l'angolo. Righe: quota -> [(x / mezza larghezza, arretramento)] --------------
_MUSO = [(0.62, [(0, 0), (.32, .014), (.53, .042), (.69, .088), (.82, .150), (.90, .212), (.945, .270), (.975, .360), (.992, .470), (1.0, .62)]),
         (0.90, [(0, 0), (.32, .018), (.55, .055), (.72, .130), (.84, .235), (.90, .315), (.94, .420), (.973, .580), (.992, .75), (1.0, .95)]),
         (1.12, [(0, 0), (.32, .010), (.60, .032), (.826, .075), (.875, .160), (.935, .330), (.970, .560), (.992, .80), (1.0, 1.0)])]
_CODA = [(0, 0), (.45, .004), (.70, .010), (.80, .016), (.87, .026), (.92, .040), (.955, .058), (.98, .082), (1.0, .14)]


def _pianta(z, inversa):
    """Funzione fra x / mezza larghezza e arretramento alla quota z (inversa: da arretramento a x)."""
    zs = [r[0] for r in _MUSO]
    v = lambda q, r: float(np.interp(q, *zip(*[(b, a) if inversa else (a, b) for a, b in r[1]])))
    return lambda q: float(np.interp(z, zs, [v(q, r) for r in _MUSO]))


def davanti(f, z):
    """Punto del muso a frazione f della mezza larghezza."""
    w = mezza(z)
    return f * w, muso_y(z) + _pianta(z, False)(f), z


def mezza(z):
    return float(largo(min(z, 1.22)))


def dietro(f, z, paraurti=False):
    w = float(np.interp(z, [1.22, 1.62, 1.72, 1.80, 1.852, 1.882], [largo(1.22), .851, .826, .797, .775, .735])) if z > 1.22 else mezza(z)
    y = paraurti_y(z) if paraurti else coda_y(z)
    return f * (w + (.008 if paraurti else 0)), y - float(np.interp(f, *zip(*_CODA))), z


def x_fianco(y, z, paraurti=False):
    """Mezza larghezza del fianco: sotto la cintura la sezione (che si stringe agli angoli), sopra fino al canale del tetto."""
    zc = float(cintura(y))
    zb = min(z, zc)
    w = mezza(zb)
    x = w * _pianta(zb, True)(max(0.0, y - muso_y(zb))) if y < -1.0 else w
    if y > 1.7:
        w += misto(0, .008, y, 1.7, 2.0) if paraurti else 0
        x = w * float(np.interp((paraurti_y if paraurti else coda_y)(zb) - y, *zip(*[(b, a) for a, b in _CODA])))
    if -1.0 < y < 1.2:                                                       # conca fra le due pieghe basse
        a, b = float(piega_a(y)), float(piega_b(y))
        k = misto(0, 1, y, -1.0, -0.6) * misto(1, 0, y, 0.95, 1.2)
        x += k * float(np.interp(z, [a - 0.10, a, b, b + 0.20], [0, 0.005, -0.008, 0]))
    if z > zc:
        zl, xl = float(canale_z(y)), float(canale_x(y))
        t = (z - zc) / (zl - zc)
        if t <= 1:
            x += (xl - x) * t + 4 * t * (1 - t) * (0.020 if y > -0.6 else 0.020 * misto(0.5, 1, y, -1.4, -0.6))
        else:
            x = xl + (float(alto_x(y)) - xl) * min(1.0, (z - zl) / (float(alto_z(y)) - zl))
    return x


# ---- maglia --------------------------------------------------------------------------------------------------------------------------
FR = (0.0, 0.18, 0.36, 0.52, 0.65, 0.76, 0.85, 0.93, 1.0)                    # punti di mezza sezione, dalla mezzeria al bordo
N = len(FR)
# colonne del fianco: (y in alto, y sulla mezzeria). Piu' in basso le colonne vicine agli angoli si allargano fino all'angolo di quella quota
COL = [(-1.80, -2.045), (-1.72, -1.965), (-1.62, -1.86), (-1.49, -1.72), (-1.36, -1.585), (-1.24, -1.44), (-1.10, -1.27), (-.95, -1.085), (-.80, -.895), (-.69, -.76), (-.61, -.662),
       (-.50, -.53), (-.35, -.36), (-.15, -.15), (.10, .10), (.40, .40), (.70, .70), (.95, .95), (1.12, 1.12), (1.35, 1.35), (1.60, 1.60), (1.80, 1.82), (1.94, 1.97), (2.03, 2.07), (2.09, 2.14)]
FERMO = (-1.10, 1.60)                                                       # fra queste due le colonne salgono dritte
VETRO_GIU, VETRO_SU = 5, 11                                                  # sezioni del tetto (la 0 e' il muso) dove comincia e finisce il parabrezza
RIGHE = 12


def _z_muso(f):
    """Quote delle righe di una colonna del muso: labbro, paraurti, gradino sopra il paraurti, sotto dei fari, attacco del cofano."""
    alto = 1.040 + misto(0, .080, f, .60, 1.0)
    cin = 0.820 + misto(0, .045, f, .45, 1.0)
    gr = misto(0, .018, f, .5, 1.0)
    return [0.288, 0.345, 0.430, 0.560, 0.700 + gr, 0.763 + gr, cin] + [cin + (alto - cin) * t for t in (.28, .54, .77, .92, 1.0)]


def _z_coda(f):
    """Il paraurti dietro e' basso al centro e sale agli angoli; sopra, le porte."""
    pr = misto(0.408, 0.740, f, .82, .91)
    return [0.285, 0.310, 0.300 + (pr - .300) * .45, 0.300 + (pr - .300) * .85, pr, pr + 0.018, misto(.85, .90, f, .6, 1), 1.24, 1.44, 1.64, 1.80, None]


def _z_fianco(y):
    c, l, a = float(cintura(y)), float(canale_z(y)), float(alto_z(y))
    k = misto(1, 0, y, -2.2, -1.75) if y < 0 else misto(0, 1, y, 1.70, 1.95)   # 1 = paraurti, 0 = porte
    m = _z_muso(1.0) if y < 0 else _z_coda(1.0)
    f = [0.205, 0.325, 0.44, 0.56, float(piega_a(y)), float(piega_b(y))]
    if y > 0:
        c = c * (1 - k) + m[6] * k
    return [p + (q - p) * k for p, q in zip(f, m)] + [c] + [c + (l - c) * t for t in (.33, .67, 1.0)] + [l + (a - l) * .62, a]


def griglia():
    """(W, T): colonne della parete dalla mezzeria davanti a quella dietro, sezioni del tetto."""
    a = D["alto"][0]
    ff = a[0] / mezza(_z_muso(1.0)[-1])
    W = [[davanti(ff * f, z) for z in _z_muso(f)] for f in FR]
    kd = D["alto"][-1][0] / .765
    for yt, _ in COL:
        col = []
        for i in range(RIGHE):
            y, z = yt, _z_fianco(yt)[i]
            pr = y > 0 and i < 5
            for _ in range(6 if not FERMO[0] <= yt <= FERMO[1] and i < 10 else 0):
                if yt < 0:
                    ang, cima, fermo = davanti(ff, z)[1], a[1], FERMO[0]
                else:
                    ang, cima, fermo = dietro(kd, z, pr)[1], D["alto"][-1][1], FERMO[1]
                y = fermo + (ang - fermo) * (yt - fermo) / (cima - fermo)
                if i < 7:
                    z = _z_fianco(y)[i]
            x = x_fianco(y, z, pr)
            if i == 10:
                x, z = canale_x(y) * .42 + alto_x(y) * .58 + .006, z + .006
            if i == 11:
                x = alto_x(yt)
            col.append((float(x), float(y), float(z)))
        W.append(col)
    b = D["alto"][-1]
    for f in reversed(FR):
        col = []
        for i, z in enumerate(_z_coda(f)):
            if z is None:
                yc, zc = D["mezzeria"][-1]
                col.append((b[0] * f, yc + (b[1] - yc) * f ** 5, zc + (b[2] - zc) * f ** 2))
            else:
                col.append(dietro(kd * f, z, i < 5))
        W.append(col)
    for q in (W[0], W[-1]):
        q[:] = [(0.0, y, z) for _, y, z in q]
    T = [[W[n][-1] for n in range(N)]]
    for (_, ym), col in zip(COL, W[N:]):
        e, zm = col[-1], float(mezzeria(ym))
        py, pz = (3.2, 2.7) if ym < -1.6 else (2.4, 2.4) if ym < -.6 else (2.4, 3.0)
        T.append([(e[0] * f, ym + (e[1] - ym) * f ** py, zm + (e[2] - zm) * f ** pz) for f in FR])
    T.append([W[len(W) - 1 - n][-1] for n in range(N)])
    return W, T


def facce():
    """Lista di (punti, (zona, colonna, riga)) della meta' sinistra."""
    W, T = griglia()
    out = []
    for nome, R in (("parete", W), ("tetto", T)):
        for j in range(len(R) - 1):
            for i in range(len(R[0]) - 1):
                q = [R[j][i], R[j + 1][i], R[j + 1][i + 1], R[j][i + 1]]
                out.append((q if nome == "parete" else q[::-1], (nome, j, i)))
    return out
