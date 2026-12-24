"""La superficie della Fiet Moltiplica, dalle misure di fiet_moltiplica_disegno.json (solo numpy, senza Blender).

E' una cabina appoggiata su una carrozzeria: sotto il parabrezza c'e' un gradino, e il piede di quel gradino continua lungo
le porte come linea di cintura. Per questo `griglia()` da' due reti che hanno in comune i punti della linea di mezzo:
- sotto: colonne "in giro" dal centro del muso al centro della coda (lamine, vedi lamina.py), dal fondo alla linea alta:
  bordo del cofano, cintura, base del lunotto. Paraurti e lamiera si toccano a spigolo;
- cofano: sezioni fra il bordo sinistro e la mezzeria, curve in pianta: la prima e' il bordo del muso, l'ultima il gradino;
- parete: dal gradino e dalla cintura su fino all'arco dei vetri laterali e al canale (bordo di parabrezza, tetto, lunotto);
- tetto: sezioni curve in pianta dal canale alla mezzeria: la prima e' la base del parabrezza, l'ultima quella del lunotto.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "fiet_moltiplica_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.22, 1.10)
FIDO = 2e-3                                  # quanto la superficie puo' scostarsi dai punti letti
S = lambda x, y: GIRO.da((x, y))[0]
largo = morbida(D["largo"])
_cint_z = morbida([(y, z) for _, y, z in L["cintura"]])
_cint_x = morbida([(y, x) for x, y, _ in L["cintura"]])


def _punti():
    """Punti della lamiera (sopra la riga dei paraurti) e dei paraurti."""
    su, giu = [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    fianchi = [(x - 0.907 + largo(y), y, z) for x, z in D["porta_sezione"] for y in (-0.85, -0.45, 0.0, 0.45, 0.88)]
    metti(su, [q for q in fianchi if q[2] > 0.35])
    metti(giu, [q for q in fianchi if q[2] < 0.70])
    metti(su, [(largo(y) - 0.002, y, z) for y in (-1.05, 1.1, 1.3) for z in (0.72, 0.78)])
    for y in (-1.05, -0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 1.1, 1.25):
        k = misto(0.75, 1.0, y, -1.1, -0.9)
        metti(su, [(largo(y) + dx * k * (largo(y) - _cint_x(y)) / 0.069, y, _cint_z(y) + dz) for dz, dx in D["spalla"]])
    metti(su, L["cintura"], 0.3)
    metti(su, L["cofano"][1:-1], 0.3)
    metti(su, L["cofano_muso"], 0.5)
    metti(su, D["parafango"] + D["coda"])
    metti(su, [p for p in L["portellone"] if p[2] > 0.74])
    for riga in ("paraurti_ant_su", "paraurti_post_su"):
        metti(su, L[riga], 0.5)
        metti(giu, L[riga], 0.5)
    metti(giu, D["paraurti_ant"] + D["paraurti_post"])
    for z, dentro in D["paraurti_ant_sotto"]:                                 # sotto la fascia rientra tutt'attorno
        metti(giu, [(x * (1 - 0.35 * dentro), y + dentro * misto(1, 0.35, y, -1.95, -1.62), z) for x, y, h in D["paraurti_ant"] if h == 0.55], 2)
    for z, dentro in D["paraurti_post_sotto"]:
        metti(giu, [(x * (1 - 0.45 * dentro * misto(0.4, 1, y, 1.5, 1.75)), y - dentro * misto(0.15, 1, y, 1.55, 1.80), z)
                    for x, y, h in D["paraurti_post"] if h == 0.62], 2)
    return su, giu


_SU, _GIU = (lamina_in_giro(GIRO, p) for p in _punti())


def lamiera(s, z):
    x, y = GIRO.a_xy(s, float(_SU((s, z * 1.3))[0]))
    return x, y, z


def paraurti(s, z):
    """Sotto la riga dei paraurti; lungo le porte e' la stessa lamiera di sopra."""
    a, b = float(_SU((s, z * 1.3))[0]), float(_GIU((s, z * 1.3))[0])
    y = s - GIRO.quarto - GIRO.a
    k = misto(1, 0, y, -1.15, -0.85) if y < 0 else misto(0, 1, y, 0.90, 1.2)
    x, y = GIRO.a_xy(s, a + (b - a) * k)
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco: lamiera, o parete dei vetri sopra la cintura."""
    if z > _cint_z(y) and -0.95 < y < 1.6:
        t = (z - _cint_z(y)) / (_arco_z(y) - _cint_z(y))
        return _cint_x(y) + (_arco_x(y) - _cint_x(y)) * t + PANCIA * 4 * t * (1 - t)
    s = S(0.85, y)
    for _ in range(12):
        x = (lamiera if z > _spigolo(s) else paraurti)(s, z)[0]
        s = S(x, y)
    return x


# ---- la fascia bassa: linea alta e righe ---------------------------------------------------------------------
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
_alta = _riga(L["cofano_muso"] + L["cofano"][1:] + L["cintura"][1:] + [(0.613, 1.68, 1.107), (0.0, 1.778, 1.107)])
_spigolo = _riga(L["paraurti_ant_su"] + [(0.87, -1.35, 0.60), (0.885, -1.1, 0.60), (0.90, -0.7, 0.60), (0.90, 0.7, 0.63), (0.895, 1.1, 0.66)] +
                 L["paraurti_post_su"][::-1])
RIGHE = [_riga([(0, -1.95, 0.232), (0.60, -1.88, 0.230), (0.76, -1.66, 0.222), (0.84, -1.3, 0.24), (0.85, -0.97, 0.257), (0.85, 0, 0.276), (0.85, 1.0, 0.296), (0.84, 1.3, 0.28),
                (0.80, 1.65, 0.268), (0.70, 1.70, 0.262), (0.5, 1.72, 0.235), (0, 1.72, 0.232)]),
         _riga([(0, -2.05, 0.262), (0.60, -1.98, 0.260), (0.80, -1.66, 0.258), (0.84, -1.3, 0.28), (0.86, -0.97, 0.300), (0.86, 1.0, 0.338), (0.84, 1.3, 0.33),
                (0.83, 1.65, 0.320), (0.70, 1.74, 0.296), (0.5, 1.75, 0.280), (0, 1.75, 0.280)]),
         _riga([(0, -2.05, 0.342), (0.60, -1.98, 0.342), (0.80, -1.66, 0.350), (0.86, -1.3, 0.36), (0.875, -0.97, 0.378), (0.875, 1.0, 0.450), (0.86, 1.3, 0.47),
                (0.85, 1.65, 0.490), (0.80, 1.73, 0.435), (0.74, 1.79, 0.365), (0.6, 1.82, 0.308), (0, 1.82, 0.295)]),
         _riga([(0, -2.06, 0.420), (0.60, -2.0, 0.420), (0.83, -1.66, 0.42), (0.87, -1.0, 0.43), (0.88, 1.0, 0.505), (0.87, 1.45, 0.53), (0.80, 1.73, 0.50), (0.5, 1.88, 0.42), (0, 1.90, 0.42)]),
         _riga([(0, -2.09, 0.500), (0.60, -2.02, 0.500), (0.84, -1.66, 0.50), (0.88, -1.0, 0.49), (0.89, 1.0, 0.56), (0.87, 1.45, 0.58), (0.80, 1.73, 0.56), (0.5, 1.88, 0.53), (0, 1.90, 0.53)]),
         _riga([(0, -2.09, 0.570), (0.60, -2.02, 0.570), (0.84, -1.66, 0.57), (0.88, -1.0, 0.55), (0.89, 1.0, 0.61), (0.87, 1.45, 0.65), (0.80, 1.73, 0.65), (0.5, 1.88, 0.64), (0, 1.90, 0.64)])]
N_GIU = len(RIGHE)
FRAZIONI = (0.22, 0.42, 0.60, 0.75, 0.87, 0.95, 1.0)


def z_righe(s):
    z = [r(s) for r in RIGHE] + [_spigolo(s)]
    a = _alta(s)
    return z + [z[-1] + (a - z[-1]) * f for f in FRAZIONI]


# ---- colonne -------------------------------------------------------------------------------------------------
FR_X = (1.0, 0.97, 0.92, 0.84, 0.73, 0.58, 0.40, 0.20, 0.0)                  # dove stanno i punti sulle sezioni di cofano e tetto
N = len(FR_X)
_y_muso, _z_muso = (morbida([(p[0], p[k]) for p in L["cofano_muso"]]) for k in (1, 2))
_y_grad, _z_grad = (morbida([(p[0], p[k]) for p in L["gradino"]]) for k in (1, 2))
_y_pb, _z_pb = (morbida([(p[0], p[k]) for p in L["parabrezza_giu"]]) for k in (1, 2))
Y_COFANO = (-1.885, -1.855, -1.82, -1.77, -1.70, -1.62, -1.53, -1.44, -1.35, -1.26, -1.19)      # bordo del cofano; poi il gradino
Y_CINT = (-1.08, -1.02, -0.97, -0.93, -0.89, -0.83, -0.76, -0.68, -0.60, -0.52, -0.44, -0.37, -0.31, -0.24, -0.16, -0.06, 0.06, 0.20, 0.36, 0.52, 0.68, 0.84, 0.98, 1.10, 1.20,
          1.28, 1.35, 1.41, 1.46, 1.50, 1.54, 1.575, 1.60, 1.62, 1.638)
_y_coda = morbida([(0, 1.778), (0.3, 1.765), (0.5, 1.728), (0.56, 1.708), (0.613, 1.680)])


def colonne():
    """(s, etichetta) di ogni colonna: m = muso, h = bordo del cofano, g = angolo del gradino, c = cintura, k = piede del canale, t = coda."""
    xm = L["cofano_muso"][-1][0]
    out = [(S(xm * f, _y_muso(xm * f)), "m") for f in reversed(FR_X)]
    fit = lambda y, x: S(x, y)
    hx = morbida([(p[1], p[0]) for p in L["cofano"]])
    out += [(fit(y, hx(y)), "h") for y in Y_COFANO]
    out += [(S(0.789, -1.13), "g")]
    out += [(fit(y, _cint_x(y)), "c") for y in Y_CINT]
    out += [(S(0.613 * f, _y_coda(0.613 * f)), "t") for f in FR_X]
    return out


# ---- sopra la cintura ----------------------------------------------------------------------------------------
PANCIA = 0.014                               # i vetri laterali sono appena bombati
_arco_x, _arco_z = (morbida([(p[1], p[k]) for p in L["arco"]]) for k in (0, 2))
cofano_z = morbida(D["mezzeria_cofano"][1:])


def _lungo(pts):
    """Punto a frazione t (0..1) della lunghezza di una linea."""
    q = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    f = [morbida(list(zip(d, q[:, k]))) for k in range(3)]
    return (lambda u: tuple(g(u) for g in f)), d


_can, _can_d = _lungo(L["canale"])
_mez, _mez_d = _lungo([(0, y, z) for y, z in D["mezzeria"]])
_arc, _arc_d = _lungo(L["arco"])
_dove = lambda pts, d, y: float(np.interp(y, [p[1] for p in pts], d))         # distanza lungo la linea alla quota y
_M = [(0, y, z) for y, z in D["mezzeria"]]
# corrispondenze fra cintura, arco, canale e mezzeria: (y cintura, posto sull'arco, posto sul canale, posto sulla mezzeria)
_P = lambda y, a, c, m, za=None, zc=None, zm=None: (y, a, c, m)
_COPPIE = [(-1.13, 0.0, 0.0, 0.0), (-0.95, None, _dove(L["canale"], _can_d, -0.93), _dove(_M, _mez_d, -1.17)),
           (-0.89, 0.0, _dove(L["canale"], _can_d, -0.88), _dove(_M, _mez_d, -1.11)),
           (-0.60, _dove(L["arco"], _arc_d, -0.60), _dove(L["canale"], _can_d, -0.595), _dove(_M, _mez_d, -0.76)),
           (-0.37, _dove(L["arco"], _arc_d, -0.37), _dove(L["canale"], _can_d, -0.345), _dove(_M, _mez_d, -0.475)),
           (-0.16, _dove(L["arco"], _arc_d, -0.16), _dove(L["canale"], _can_d, -0.155), _dove(_M, _mez_d, -0.22)),
           (0.36, _dove(L["arco"], _arc_d, 0.36), _dove(L["canale"], _can_d, 0.36), _dove(_M, _mez_d, 0.36)),
           (0.98, _dove(L["arco"], _arc_d, 1.00), _dove(L["canale"], _can_d, 1.00), _dove(_M, _mez_d, 1.05)),
           (1.28, _dove(L["arco"], _arc_d, 1.37), _dove(L["canale"], _can_d, 1.40), _dove(_M, _mez_d, 1.50)),
           (1.41, None, _dove(L["canale"], _can_d, 1.527), _dove(_M, _mez_d, 1.648)),
           (1.638, _arc_d[-1], _can_d[-1], _mez_d[-1])]
_u_arco = morbida([(c[0], c[1]) for c in _COPPIE[1:] if c[1] is not None])
_u_can = morbida([(c[0], c[2]) for c in _COPPIE])
_u_mez = morbida([(c[0], c[3]) for c in _COPPIE])
Y_VETRO_SU, Y_LUNOTTO_SU = -0.37, 1.41       # le colonne dove finisce il parabrezza e comincia il lunotto
PARETE = 6                                   # punti della parete, dal gradino al canale compresi


def _parete_davanti(b, k):
    """Dal piede del gradino b al canale k: su dritto, poi un angolo tondo e un ripiano (il muso della cabina)."""
    b, k = np.array(b, float), np.array(k, float)
    d = k - b
    piano = np.array([d[0], d[1], 0])
    return [tuple(b)] + [tuple(b + piano * a + np.array([0, 0, d[2] * h])) for a, h in ((-0.04, 0.32), (0.03, 0.66), (0.24, 0.90), (0.56, 0.985))] + [tuple(k)]


def _parete_fianco(b, y, davanti):
    """Cintura -> arco -> spalla del tetto -> canale."""
    b, k = np.array(b, float), np.array(_can(_u_can(y)), float)
    g = np.array(_arc(_u_arco(max(y, -0.89))), float)
    p = lambda t: tuple(b + (g - b) * t + np.array([PANCIA * 4 * t * (1 - t) * min(1.0, (g[2] - b[2]) / 0.3), 0, 0]))
    fuori = np.array([0.35, 0.0, 1.0]) if y < 1.3 else np.array([0.5, 0.6, 0.4])
    m = (g + k) / 2 + fuori / np.linalg.norm(fuori) * 0.010
    lato = [tuple(b), p(0.33), p(0.67), tuple(g), tuple(m), tuple(k)]
    if davanti is None:
        return lato
    dritta = _parete_davanti(b, k)           # fra gradino e porta le due forme si fondono
    return [tuple(np.array(a) * (1 - davanti) + np.array(c) * davanti) for a, c in zip(lato, dritta)]


def _sezione(a, c, esp_y, esp_z, colmo=0.0):
    """Dal punto a (fianco) al punto c (mezzeria), curva in pianta."""
    out = []
    for f in FR_X:
        ty, tz = f ** esp_y, f ** esp_z
        out.append((a[0] * f, c[1] + (a[1] - c[1]) * ty, c[2] + (a[2] - c[2]) * tz + colmo * (1 - f * f) * f * f * 4))
    return out


def griglia():
    """(C, H, W, T): colonne basse, sezioni del cofano, colonne della parete, sezioni del tetto."""
    col = colonne()
    C = []
    for j, (s, _) in enumerate(col):
        c = [(paraurti if k <= N_GIU - 1 else lamiera)(s, z) for k, z in enumerate(z_righe(s))]
        C.append([(0.0, y, z) for _, y, z in c] if j in (0, len(col) - 1) else c)
    alto = [c[-1] for c in C]
    im = N - 1                                                               # ultima colonna del muso = primo punto del bordo del cofano
    ih = [j for j, (_, e) in enumerate(col) if e == "h"]
    ig = next(j for j, (_, e) in enumerate(col) if e == "g")
    ic = [j for j, (_, e) in enumerate(col) if e == "c"]
    it = [j for j, (_, e) in enumerate(col) if e == "t"]
    # cofano: dal bordo del muso al gradino
    H = [[alto[im - i] for i in range(N)]]
    cz, cd = _lungo([(0, y, z) for y, z in D["mezzeria_cofano"]])
    for n, j in enumerate(ih):
        t = (n + 1) / (len(ih) + 1)
        c = cz(cd[-1] * (0.030 + 0.970 * t ** 1.22))
        H.append(_sezione(alto[j], c, 4.2 + 0.4 * t, 2.5 + 0.9 * misto(1, 0, t, 0.0, 0.5)))
    g = alto[ig]
    grad = [g] + [(g[0] * f, _y_grad(g[0] * f), _z_grad(g[0] * f)) for f in FR_X[1:]]
    H.append(grad)
    # parete: davanti (dal centro all'angolo), poi lungo la cintura
    k0 = L["canale"][0]
    pb = [(k0[0] * f, _y_pb(k0[0] * f), _z_pb(k0[0] * f)) for f in FR_X]
    W = [_parete_davanti(grad[i], pb[i]) for i in range(N - 1, -1, -1)]
    for q in W[0]:
        assert abs(q[0]) < 1e-9
    for j in ic:
        y = Y_CINT[j - ic[0]]
        W.append(_parete_fianco(alto[j], y, misto(1, 0, y, -1.12, -0.90) if y < -0.90 else None))
    # tetto: la prima sezione e' la base del parabrezza, l'ultima la base del lunotto
    T = [pb]
    for n, y in enumerate(Y_CINT[:-1]):
        a, c = W[N + n][-1], _mez(_u_mez(y))
        ey = misto(3.6, 2.2, y, -1.13, -0.4) if y < 0.3 else misto(2.2, 3.0, y, 0.9, 1.4)
        ez = ey if y < -0.4 or y > 1.38 else 2.4
        T.append(_sezione(a, c, ey, ez))
    T.append([alto[j] for j in it])
    W[-1] = [alto[ic[-1]]] * 4 + [alto[it[0]]] * 2                            # montante dietro: finisce sulla cintura
    return C, H, W, T


def facce():
    """Lista di (punti, etichetta) della meta' sinistra."""
    C, H, W, T = griglia()
    out = []
    for nome, R, giro in (("sotto", C, 1), ("cofano", H, 1), ("parete", W, 1), ("tetto", T, 1)):
        for j in range(len(R) - 1):
            for i in range(len(R[0]) - 1):
                out.append(([R[j][i], R[j + 1][i], R[j + 1][i + 1], R[j][i + 1]][::giro], (nome, j, i)))
    return out
