"""La superficie della Fiet Moltiplica del 2004 (muso normale, senza gradino), dalle misure di fiet_moltiplica_2004_disegno.json
(solo numpy, senza Blender).

La cabina e' quella della prima serie (fiet_moltiplica_forma.py) riletta su un disegno piu' preciso; il cofano qui sale fino alla
griglia nera dei tergicristalli, quindi il gradino non c'e' piu'. `griglia()` da' quattro reti che hanno in comune i bordi:
- sotto: colonne "in giro" dal centro del muso al centro della coda (lamine, vedi lamina.py), dal fondo alla linea alta: bordo
  del cofano, cintura, base del lunotto. Paraurti e lamiera si toccano a spigolo;
- cofano: sezioni fra il bordo e la mezzeria che passano per le due pieghe (cofano_b e cofano_a);
- parete: dalla cintura su fino all'arco dei vetri laterali e al canale (bordo di parabrezza, tetto, lunotto). La prima colonna e'
  un punto solo, l'angolo del cofano;
- tetto: sezioni dal canale alla mezzeria: la prima e' il bordo del cofano, la seconda la base del parabrezza, l'ultima quella del lunotto.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida  # noqa: E402

with open(os.path.join(QUI, "fiet_moltiplica_2004_disegno.json"), encoding="utf-8") as _f:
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
    fianchi = [(x - 0.918 + largo(y), y, z) for x, z in D["porta_sezione"] for y in (-0.85, -0.45, 0.0, 0.45, 0.88)]
    metti(su, [q for q in fianchi if q[2] > 0.35])
    metti(giu, [q for q in fianchi if q[2] < 0.70])
    metti(su, [(largo(y) - 0.002, y, z) for y in (-1.05, 1.1, 1.3) for z in (0.72, 0.78)])
    for y in (-1.05, -0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 1.1, 1.25):
        metti(su, [(largo(y) + dx * (largo(y) - _cint_x(y)) / 0.072, y, _cint_z(y) + dz) for dz, dx in D["spalla"]])
    metti(su, L["cintura"], 0.3)
    metti(su, L["cofano"][1:], 0.3)
    metti(su, L["cofano_muso"], 0.3)
    metti(su, D["parafango"] + D["coda"])
    metti(su, D["muso"], 0.5)
    metti(su, D["fondo_lunotto"], 0.3)
    metti(su, [p for p in L["portellone"] if p[2] > 0.74])
    for riga in ("paraurti_ant_su", "paraurti_post_su"):
        metti(su, L[riga], 0.5)
        metti(giu, L[riga], 0.5)
    metti(giu, D["paraurti_ant"] + D["paraurti_post"])
    metti(giu, [(largo(y) - dx, y, z) for y in (-1.05, 1.1, 1.3) for z, dx in ((0.42, 0.022), (0.52, 0.010), (0.62, 0.002))])
    for z, dentro in D["paraurti_ant_sotto"]:                                 # sotto le prese d'aria rientra tutt'attorno
        metti(giu, [(x * (1 - 0.30 * dentro), y + dentro * misto(1, 0.10, y, -2.0, -1.68), z) for x, y in D["paraurti_ant_giro"]], 2)
    for z, dentro in D["paraurti_post_sotto"]:
        metti(giu, [(x * (1 - 0.40 * dentro * misto(0.2, 1, y, 1.5, 1.75)), y - dentro * misto(0.15, 1, y, 1.55, 1.80), z) for x, y in D["paraurti_post_giro"]], 2)
    return su, giu


_SU, _GIU = (lamina_in_giro(GIRO, p) for p in _punti())


def lamiera(s, z):
    x, y = GIRO.a_xy(s, float(_SU((s, z * 1.3))[0]))
    return x, y, z


def paraurti(s, z):
    """Sotto la riga dei paraurti; lungo le porte e' la stessa lamiera di sopra."""
    a, b = float(_SU((s, z * 1.3))[0]), float(_GIU((s, z * 1.3))[0])
    y = s - GIRO.quarto - GIRO.a
    k = misto(1, 0, y, -1.20, -0.90) if y < 0 else misto(0, 1, y, 0.90, 1.2)
    x, y = GIRO.a_xy(s, a + (b - a) * k)
    return x, y, z


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco: lamiera, o parete dei vetri sopra la cintura."""
    if z > _cint_z(y) and -1.10 < y < 1.62:
        t = (z - _cint_z(y)) / max(_arco_z(y) - _cint_z(y), 0.02)
        return _cint_x(y) + (_arco_x(y) - _cint_x(y)) * t + PANCIA * 4 * t * (1 - t)
    s = S(0.85, y)
    for _ in range(12):
        x = (lamiera if z > _spigolo(s) else paraurti)(s, z)[0]
        s = S(x, y)
    return x


# ---- la fascia bassa: linea alta e righe ---------------------------------------------------------------------
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
_alta = _riga(L["cofano_muso"] + L["cofano"][1:] + L["cintura"] + D["fondo_lunotto"][::-1])
_spigolo = _riga(L["paraurti_ant_su"] + [(0.885, -1.35, 0.60), (0.90, -1.1, 0.60), (0.91, -0.7, 0.60), (0.91, 0.7, 0.63), (0.895, 1.1, 0.67)] + L["paraurti_post_su"][::-1])
_davanti = lambda a, b=None: [(0, -2.15, a), (0.60, -2.03, a), (0.72, -1.93, a if b is None else b), (0.83, -1.70, a if b is None else b)]
_fondo = lambda a, b: [(0.82, 1.68, b), (0.70, 1.79, b), (0.61, 1.84, b), (0.55, 1.86, a), (0, 1.90, a)]
RIGHE = [_riga(_davanti(0.197) + [(0.85, -0.97, 0.241), (0.85, 0, 0.270), (0.85, 0.99, 0.296), (0.84, 1.3, 0.30)] + _fondo(0.313, 0.296)),
         _riga(_davanti(0.228, 0.205) + [(0.85, -0.97, 0.264), (0.86, 1.0, 0.318), (0.84, 1.3, 0.32)] + _fondo(0.368, 0.308)),
         _riga(_davanti(0.262) + [(0.86, -0.97, 0.302), (0.87, 1.0, 0.356), (0.85, 1.3, 0.37)] + _fondo(0.395, 0.350)),
         _riga(_davanti(0.302) + [(0.87, -0.97, 0.350), (0.88, 1.0, 0.405), (0.86, 1.3, 0.42)] + _fondo(0.430, 0.410)),
         _riga(_davanti(0.374) + [(0.88, -0.97, 0.410), (0.885, 1.0, 0.460), (0.86, 1.3, 0.47)] + _fondo(0.470, 0.465)),
         _riga(_davanti(0.447) + [(0.885, -0.97, 0.475), (0.89, 1.0, 0.525), (0.87, 1.3, 0.53)] + _fondo(0.511, 0.511)),
         _riga(_davanti(0.508) + [(0.89, -0.97, 0.540), (0.895, 1.0, 0.590), (0.87, 1.3, 0.60)] + _fondo(0.610, 0.610))]
N_GIU = len(RIGHE)
FRAZIONI = (0.20, 0.40, 0.58, 0.74, 0.87, 0.95, 1.0)


def z_righe(s):
    z = [r(s) for r in RIGHE] + [_spigolo(s)]
    a = _alta(s)
    return z + [z[-1] + (a - z[-1]) * f for f in FRAZIONI]


# ---- colonne -------------------------------------------------------------------------------------------------
# Punti delle sezioni, dal bordo alla mezzeria: 4 e' la piega bassa del cofano, 6 quella alta.
FR_MUSO = (1.0, 0.92, 0.83, 0.735, 0.64, 0.598, 0.556, 0.41, 0.275, 0.14, 0.0)
FR_COFANO = (1.0, 0.9985, 0.9965, 0.995, 0.9935, 0.980, 0.955, 0.73, 0.48, 0.24, 0.0)
FR_TETTO = (1.0, 0.985, 0.965, 0.935, 0.89, 0.83, 0.75, 0.60, 0.42, 0.21, 0.0)
N, PIEGA_B, PIEGA_A = len(FR_MUSO), 4, 6
_y_muso = morbida([(p[0], p[1]) for p in L["cofano_muso"]])
_y_grad, _z_grad = (morbida([(p[0], p[k]) for p in L["gradino"]]) for k in (1, 2))
_y_pb, _z_pb = (morbida([(p[0], p[k]) for p in L["parabrezza_giu"]]) for k in (1, 2))
Y_COFANO = (-1.795, -1.755, -1.70, -1.63, -1.55, -1.47, -1.39, -1.325, -1.283, -1.255, -1.23, -1.20)        # bordo del cofano; poi il suo angolo
Y_CINT = (-1.115, -1.098, -1.07, -1.03, -0.98, -0.93, -0.89, -0.83, -0.76, -0.68, -0.60, -0.52, -0.44, -0.37, -0.31, -0.24, -0.16, -0.06, 0.06, 0.20, 0.36, 0.52, 0.68, 0.84,
          0.98, 1.10, 1.20, 1.28, 1.35, 1.41, 1.46, 1.50, 1.54, 1.575, 1.605, 1.63, 1.650)
_y_coda = morbida([(p[0], p[1]) for p in D["fondo_lunotto"]])


def colonne():
    """(s, etichetta) di ogni colonna: m = muso, h = bordo del cofano, g = angolo del cofano, c = cintura, t = coda."""
    xm = L["cofano_muso"][-1][0]
    out = [(S(xm * f, _y_muso(xm * f)), "m") for f in reversed(FR_MUSO)]
    hx = morbida([(p[1], p[0]) for p in L["cofano"]])
    out += [(S(hx(y), y), "h") for y in Y_COFANO]
    out += [(S(*L["gradino"][-1][:2]), "g")]
    out += [(S(_cint_x(y), y), "c") for y in Y_CINT]
    out += [(S(0.613 * f, _y_coda(0.613 * f)), "t") for f in FR_TETTO]
    return out


# ---- sopra la cintura ----------------------------------------------------------------------------------------
PANCIA = 0.014                               # i vetri laterali sono appena bombati
_arco_x, _arco_z = (morbida([(p[1], p[k]) for p in L["arco"]]) for k in (0, 2))


def _lungo(pts):
    """Punto a distanza u lungo una linea."""
    q = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    f = [morbida(list(zip(d, q[:, k]))) for k in range(3)]
    return (lambda u: tuple(g(u) for g in f)), d


_can, _can_d = _lungo(L["canale"])
_M = [(0, y, z) for y, z in D["mezzeria"]]
_mez, _mez_d = _lungo(_M)
_arc, _arc_d = _lungo(L["arco"])
_dove = lambda pts, d, y: float(np.interp(y, [p[1] for p in pts], d))         # distanza lungo la linea alla quota y
_A, _K, _Z = (lambda y: _dove(L["arco"], _arc_d, y)), (lambda y: _dove(L["canale"], _can_d, y)), (lambda y: _dove(_M, _mez_d, y))
# corrispondenze: (y cintura, posto sull'arco, posto sul canale, posto sulla mezzeria)
_COPPIE = [(-1.115, 0.0, _K(-1.075), _Z(-1.262)), (-1.07, _A(-1.095), _K(-1.04), _Z(-1.215)), (-0.98, _A(-1.03), _K(-0.965), _Z(-1.12)), (-0.89, _A(-0.93), _K(-0.885), _Z(-1.03)),
           (-0.60, _A(-0.60), _K(-0.595), _Z(-0.735)), (-0.37, _A(-0.37), _K(-0.375), _Z(-0.4726)), (-0.16, _A(-0.16), _K(-0.155), _Z(-0.22)),
           (0.36, _A(0.36), _K(0.36), _Z(0.36)), (0.98, _A(1.00), _K(1.00), _Z(1.05)), (1.28, _A(1.37), _K(1.40), _Z(1.50)),
           (1.41, _A(1.492), _K(1.545), _Z(1.6536)), (1.650, _arc_d[-1], _can_d[-1], _mez_d[-1])]
_u_arco, _u_can, _u_mez = (morbida([(c[0], c[k]) for c in _COPPIE]) for k in (1, 2, 3))
Y_VETRO_SU, Y_LUNOTTO_SU = -0.37, 1.41       # le colonne dove finisce il parabrezza e comincia il lunotto


def _parete(b, y):
    """Cintura -> arco -> spalla del tetto -> canale."""
    b, k, g = np.array(b, float), np.array(_can(_u_can(y)), float), np.array(_arc(_u_arco(y)), float)
    p = lambda t: tuple(b + (g - b) * t + np.array([PANCIA * 4 * t * (1 - t) * min(1.0, max(0.0, g[2] - b[2]) / 0.3), 0, 0]))
    fuori = np.array([0.35, 0.0, 1.0]) if y < 1.3 else np.array([0.5, 0.6, 0.4])
    m = (g + k) / 2 + fuori / np.linalg.norm(fuori) * 0.010
    return [tuple(b), p(0.33), p(0.67), tuple(g), tuple(m), tuple(k)]


def _sezione(a, c, esp_y, esp_z, fr):
    """Dal punto a (fianco) al punto c (mezzeria), curva in pianta."""
    return [(a[0] * f, c[1] + (a[1] - c[1]) * f ** esp_y, c[2] + (a[2] - c[2]) * f ** esp_z) for f in fr]


def _cofano(e, t, cz):
    """Sezione del cofano: dal bordo `e` alle due pieghe e alla mezzeria, alla frazione t della loro lunghezza."""
    b, a, m = (np.array(f(d[-1] * u)) for (f, d), u in ((_pb, t), (_pa, t), (cz, 0.030 + 0.970 * t ** 1.12)))
    e = np.array(e, float)
    gonfia = min(0.004, 0.06 * float(np.linalg.norm(b - e)))                 # vicino all'angolo la striscia e' larga un dito: quasi piatta
    out = [tuple(e + (b - e) * k + np.array([0, 0, gonfia * 4 * k * (1 - k)])) for k in (0.0, 0.25, 0.5, 0.75)]
    out += [tuple(b), tuple((a + b) / 2 - np.array([0, 0, 0.002])), tuple(a)]
    for f in FR_MUSO[PIEGA_A + 1:]:
        k = f / FR_MUSO[PIEGA_A]
        out.append((a[0] * k, m[1] + (a[1] - m[1]) * k ** 2.2, m[2] + (a[2] - m[2]) * k ** 2.2))
    return out


_pa, _pb = _lungo(L["cofano_a"]), _lungo(L["cofano_b"])


def griglia():
    """(C, H, W, T): colonne basse, sezioni del cofano, colonne della parete, sezioni del tetto."""
    col = colonne()
    C = []
    for j, (s, _) in enumerate(col):
        c = [(paraurti if k <= N_GIU - 1 else lamiera)(s, z) for k, z in enumerate(z_righe(s))]
        C.append([(0.0, y, z) for _, y, z in c] if j in (0, len(col) - 1) else c)
    alto = [c[-1] for c in C]
    im = N - 1                                                               # ultima colonna del muso = primo punto del bordo del cofano
    ih, ic, it = ([j for j, (_, e) in enumerate(col) if e == k] for k in "hct")
    g = alto[ic[0] - 1]
    H = [[alto[im - i] for i in range(N)]]
    cz = _lungo([(0, y, z) for y, z in D["mezzeria_cofano"]])
    bordo = _lungo([alto[im]] + [alto[j] for j in ih] + [g])
    for n, j in enumerate(ih):
        H.append(_cofano(alto[j], bordo[1][n + 1] / bordo[1][-1], cz))
    grad = [g] + [(g[0] * f, _y_grad(g[0] * f), _z_grad(g[0] * f)) for f in FR_COFANO[1:]]
    H.append(grad)
    W = [[g] * 6] + [_parete(alto[j], y) for j, y in zip(ic, Y_CINT)]
    T = [grad]
    k0 = W[1][-1]
    T.append([k0] + [(k0[0] * f, _y_pb(k0[0] * f), _z_pb(k0[0] * f)) for f in np.array(FR_COFANO[1:]) * 0.6 + np.array(FR_TETTO[1:]) * 0.4])
    for n, y in enumerate(Y_CINT[1:-1], 1):
        a, c = W[n + 1][-1], _mez(_u_mez(y))
        ey = misto(3.0, 2.2, y, -1.10, -0.4) if y < 0.3 else misto(2.2, 3.0, y, 0.9, 1.4)
        ez = ey if y < -0.4 or y > 1.38 else 2.6
        k = min(1.0, 0.4 + n * 0.2)
        T.append(_sezione(a, c, ey, ez, np.array(FR_COFANO) * (1 - k) + np.array(FR_TETTO) * k))
    T.append([alto[j] for j in it])
    W[-1] = [alto[ic[-1]]] * 4 + [alto[it[0]]] * 2                            # montante dietro: finisce sulla cintura
    return C, H, W, T


def facce():
    """Lista di (punti, etichetta) della meta' sinistra."""
    C, H, W, T = griglia()
    out = []
    for nome, R in (("sotto", C), ("cofano", H), ("parete", W), ("tetto", T)):
        for j in range(len(R) - 1):
            for i in range(len(R[0]) - 1):
                out.append(([R[j][i], R[j + 1][i], R[j + 1][i + 1], R[j][i + 1]], (nome, j, i)))
    return out
