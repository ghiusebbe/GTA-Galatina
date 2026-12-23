"""La superficie della Lancetta Aurelio (scoperta, anni '50), dalle misure di lancetta_aurelio_disegno.json (solo numpy).

`facce()` dà la metà sinistra della carrozzeria, chiusa (l'abitacolo lo apre la ricetta). Due superfici a lamina (lamina.py)
che passano per la stessa nuvola di punti:
- il fianco, in giro da muso a coda, dal fondo alla spalla: quanto è in fuori ogni punto;
- il sopra, visto dall'alto: quota di parafanghi, cofano, avvallamenti, coda.
La nuvola viene da sezioni a y costante (SEZIONI, lette sulle quattro viste) più il muso e la coda visti da sopra.
Poi, lungo la normale (`rilievo`): il rigonfio dei parafanghi dietro (`anca`) e la mensola sotto il baule.
"""
import json
import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, Lamina, lamina_in_giro, misto, tab  # noqa: E402

with open(os.path.join(QUI, "lancetta_aurelio_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
GIRO = Giro(1.27, 1.60)
K = 284.0
Y = lambda px: (px - 550) / K                # le y delle sezioni sono scritte in pixel del disegno, come sono state lette
in_ = lambda pts: (lambda t: lambda a: float(np.interp(a, *t)))(tab(pts))

# (x, z) dal fondo alla mezzeria
FIANCO = [(0.735, 0.22), (0.756, 0.35), (0.762, 0.50)]
DIETRO = [(0.725, 0.24), (0.742, 0.36), (0.747, 0.50), (0.742, 0.60), (0.730, 0.68), (0.708, 0.755), (0.675, 0.808), (0.625, 0.840), (0.575, 0.846), (0.54, 0.848)]
SEZIONI = {
    62: [(0.650, 0.24), (0.676, 0.35), (0.683, 0.50), (0.681, 0.60), (0.671, 0.68), (0.645, 0.735), (0.60, 0.764), (0.556, 0.770), (0.50, 0.752), (0.46, 0.722),
         (0.43, 0.710), (0.36, 0.714), (0.31, 0.714), (0.265, 0.712), (0.235, 0.730), (0.205, 0.775), (0.16, 0.795), (0.08, 0.802), (0, 0.803)],
    100: [(0.700, 0.23), (0.728, 0.35), (0.735, 0.50), (0.732, 0.60), (0.718, 0.69), (0.685, 0.755), (0.64, 0.790), (0.59, 0.800), (0.54, 0.790), (0.49, 0.768),
          (0.455, 0.764), (0.40, 0.771), (0.34, 0.767), (0.295, 0.772), (0.25, 0.803), (0.17, 0.822), (0, 0.830)],
    150: [(0.730, 0.22), (0.752, 0.35), (0.757, 0.50), (0.755, 0.60), (0.742, 0.70), (0.71, 0.765), (0.66, 0.808), (0.60, 0.822), (0.54, 0.812), (0.48, 0.797),
          (0.42, 0.797), (0.36, 0.794), (0.335, 0.797), (0.29, 0.820), (0.20, 0.841), (0, 0.851)],
    200: FIANCO + [(0.760, 0.60), (0.748, 0.70), (0.720, 0.768), (0.67, 0.815), (0.60, 0.832), (0.53, 0.826), (0.46, 0.820), (0.40, 0.818), (0.375, 0.821),
                   (0.32, 0.843), (0.22, 0.859), (0, 0.868)],
    300: FIANCO + [(0.759, 0.60), (0.750, 0.69), (0.728, 0.757), (0.685, 0.808), (0.62, 0.836), (0.55, 0.843), (0.49, 0.845), (0.45, 0.850), (0.39, 0.869), (0.28, 0.888), (0, 0.901)],
    400: FIANCO + [(0.759, 0.60), (0.750, 0.69), (0.730, 0.755), (0.69, 0.808), (0.63, 0.838), (0.57, 0.850), (0.50, 0.868), (0.40, 0.892), (0.25, 0.911), (0, 0.920)],
    457: FIANCO + [(0.758, 0.60), (0.749, 0.69), (0.729, 0.755), (0.688, 0.807), (0.63, 0.838), (0.57, 0.850), (0.50, 0.872), (0.38, 0.900), (0.20, 0.922), (0, 0.930)],
    500: [(0.733, 0.22), (0.752, 0.35), (0.757, 0.50), (0.754, 0.60), (0.746, 0.685), (0.726, 0.752), (0.687, 0.803), (0.638, 0.830), (0.57, 0.845), (0.45, 0.872), (0.25, 0.905), (0, 0.920)],
    600: [(0.728, 0.22), (0.746, 0.35), (0.751, 0.50), (0.748, 0.60), (0.740, 0.68), (0.720, 0.746), (0.683, 0.796), (0.636, 0.819), (0.58, 0.829), (0.40, 0.850), (0, 0.870)],
    700: [(0.720, 0.22), (0.738, 0.35), (0.743, 0.50), (0.740, 0.60), (0.732, 0.675), (0.711, 0.738), (0.675, 0.783), (0.630, 0.804), (0.57, 0.818), (0.40, 0.850), (0, 0.875)],
    745: [(0.720, 0.22), (0.737, 0.35), (0.742, 0.50), (0.738, 0.60), (0.728, 0.675), (0.704, 0.740), (0.665, 0.788), (0.617, 0.818), (0.55, 0.843), (0.42, 0.873), (0.2, 0.893), (0, 0.900)],
    820: DIETRO + [(0.45, 0.865), (0.30, 0.884), (0, 0.898)],
    900: DIETRO + [(0.45, 0.861), (0.30, 0.878), (0, 0.890)],
    950: [(0.710, 0.25), (0.728, 0.36), (0.733, 0.50), (0.728, 0.60), (0.714, 0.67), (0.690, 0.742), (0.655, 0.792), (0.610, 0.822), (0.57, 0.829), (0.535, 0.830), (0.45, 0.843), (0.30, 0.858), (0, 0.869)],
    1000: [(0.665, 0.26), (0.690, 0.35), (0.700, 0.50), (0.695, 0.60), (0.678, 0.67), (0.648, 0.735), (0.610, 0.777), (0.57, 0.793), (0.53, 0.796), (0.49, 0.803), (0.42, 0.813), (0.28, 0.828), (0, 0.838)],
    1050: [(0.63, 0.265), (0.655, 0.35), (0.669, 0.50), (0.664, 0.59), (0.646, 0.655), (0.615, 0.710), (0.580, 0.742), (0.545, 0.753), (0.51, 0.755), (0.46, 0.761), (0.38, 0.773), (0.25, 0.788), (0, 0.796)],
    1100: [(0.590, 0.27), (0.615, 0.35), (0.628, 0.50), (0.622, 0.58), (0.605, 0.632), (0.577, 0.675), (0.547, 0.697), (0.51, 0.704), (0.46, 0.710), (0.36, 0.724), (0.2, 0.742), (0, 0.750)],
    1128: [(0.560, 0.28), (0.584, 0.35), (0.597, 0.50), (0.591, 0.57), (0.575, 0.612), (0.550, 0.642), (0.520, 0.658), (0.48, 0.664), (0.42, 0.672), (0.32, 0.688), (0.16, 0.703), (0, 0.709)],
}
# muso e coda visti da sopra: y (in pixel) della lamiera a ogni x, e quanto rientra a ogni quota
MUSO = [(0.0, 40), (0.10, 40), (0.18, 41), (0.215, 44), (0.245, 49), (0.28, 52), (0.34, 53), (0.40, 52), (0.435, 48), (0.47, 42.5), (0.51, 41), (0.60, 41), (0.640, 43), (0.660, 48)]
MUSO_Z = [(0.20, 17), (0.24, 11), (0.28, 6), (0.33, 2.5), (0.40, 0.5), (0.46, 0), (0.66, 0), (0.70, 1)]
CODA = [(0.0, 1161), (0.15, 1160), (0.30, 1156.5), (0.40, 1152), (0.48, 1146.5), (0.53, 1143), (0.56, 1139), (0.580, 1134)]
CODA_Z = [(0.27, -15), (0.29, -6), (0.31, -1), (0.35, 0), (0.50, 0), (0.555, -1), (0.60, -5), (0.635, -9), (0.66, -13)]


def _nuvola():
    """(punti del fianco, punti del sopra): quelli della spalla stanno in tutti e due."""
    lati, alti = [], []
    ys = sorted(SEZIONI)
    fitte = [62, 75, 87, 100, 125, 150, 175, 200, 250, 300, 350, 400, 457, 500, 550, 600, 650, 700, 745, 780, 820, 860, 900, 950, 1000, 1050, 1100, 1128]

    def param(sez, n=26):                    # la sezione a passi uguali, per poterne fare la media con la vicina
        q = np.array(sez, float)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        u = np.linspace(0, t[-1], n)
        return np.c_[np.interp(u, t, q[:, 0]), np.interp(u, t, q[:, 1])]
    for px in fitte:
        if px in SEZIONI:
            q = np.array(SEZIONI[px], float)
        else:
            a = max(k for k in ys if k < px)
            b = min(k for k in ys if k > px)
            q = param(SEZIONI[a]) + (param(SEZIONI[b]) - param(SEZIONI[a])) * (px - a) / (b - a)
        d = np.gradient(q, axis=0)
        pend = np.abs(d[:, 1]) / np.maximum(np.abs(d[:, 0]), 1e-6)
        for (x, z), p in zip(q, pend):
            if x > 0.5 and p > 0.45:
                lati.append((x, Y(px), z))
            if p < 2.6 and z > 0.55:
                alti.append((x, Y(px), z))
    for tav, prof, verso in ((MUSO, MUSO_Z, 1), (CODA, CODA_Z, 1)):
        for x, py in tav:
            lati += [(x, Y(py + dz), z) for z, dz in prof]
    for x, z in ((0, 0.783), (0.06, 0.783), (0.12, 0.780), (0.17, 0.770)):                    # labbro del cofano, dietro lo scudo
        alti.append((x, Y(43), z))
    for x, z, py in ((0.28, 0.700, 56), (0.34, 0.702, 57), (0.40, 0.700, 56), (0.47, 0.700, 48), (0.51, 0.728, 46), (0.556, 0.738, 46), (0.60, 0.733, 46), (0.635, 0.712, 49)):
        alti.append((x, Y(py), z))
    for x, z, py in ((0, 0.688, 1140), (0.15, 0.685, 1139), (0.3, 0.672, 1137), (0.4, 0.657, 1135), (0.48, 0.640, 1134), (0.53, 0.628, 1134),
                     (0, 0.664, 1147), (0.15, 0.662, 1146), (0.3, 0.650, 1143.5), (0.4, 0.636, 1140)):
        alti.append((x, Y(py), z))
    return lati, alti


_lati, _alti = _nuvola()
_LATO = lamina_in_giro(GIRO, [(np.array(p), 4e-4) for p in _lati])
_a = np.array(_alti + [(-x, y, z) for x, y, z in _alti if x > 1e-6])
_ALTO = Lamina(_a[:, :2], _a[:, 2], 4e-4)
S = lambda x, y: GIRO.da((x, y))[0]
S_MUSO, S_CODA = S(0.677, Y(64)), S(0.592, Y(1124))                                         # gli angoli: dove il giro passa dal muso al fianco

# quota della spalla (dove il fianco passa la mano al sopra) e del fondo, lungo il giro
_px = lambda x, py: S(x, Y(py))
_spalla = in_([(0, 0.765), (_px(0.17, 41), 0.752), (_px(0.24, 48), 0.695), (_px(0.40, 52), 0.688), (_px(0.47, 43), 0.698), (_px(0.55, 41), 0.712), (_px(0.62, 42), 0.708),
               (S_MUSO, 0.705), (_px(0.72, 100), 0.730), (_px(0.74, 200), 0.748), (_px(0.74, 457), 0.738), (_px(0.72, 700), 0.722), (_px(0.72, 745), 0.725), (_px(0.72, 900), 0.738),
               (_px(0.65, 1000), 0.715), (_px(0.62, 1050), 0.692), (_px(0.58, 1100), 0.655), (S_CODA, 0.618), (_px(0.53, 1143), 0.606), (_px(0.44, 1149), 0.630), (_px(0.30, 1156), 0.652),
               (GIRO.totale, 0.664)])
fondo = in_([(0, 0.205), (_px(0.14, 41), 0.215), (_px(0.24, 48), 0.255), (_px(0.44, 48), 0.255), (_px(0.52, 41), 0.232), (_px(0.62, 42), 0.225), (_px(0.70, 90), 0.225), (_px(0.72, 200), 0.22),
             (_px(0.72, 350), 0.220), (_px(0.72, 790), 0.220), (_px(0.72, 1003), 0.262), (_px(0.6, 1100), 0.262), (_px(0.5, 1146), 0.268), (GIRO.totale, 0.262)])


def fianco(s, z):
    return (*GIRO.a_xy(s, float(_LATO((s, z * 1.3))[0])), z)


def alto(x, y):
    return float(_ALTO((x, y))[0])


def _segno_anca(p):
    """Distanza dalla linea dell'anca nello spazio, positiva dietro (dentro il parafango)."""
    q = p - _ANCA
    i = int(((_ANCA - p) ** 2).sum(1).argmin())
    meglio = (1e9, 0.0)
    for k in (i - 1, i):
        if 0 <= k < len(_ANCA) - 1:
            a, b = _ANCA[k], _ANCA[k + 1]
            t = min(1.0, max(0.0, float((p - a) @ (b - a) / ((b - a) @ (b - a)))))
            c = p - a - (b - a) * t
            d = float(np.linalg.norm(c))
            lato = float(np.cross(b - a, c) @ _ANCA_N[k])
            if d < meglio[0]:
                meglio = (d, math.copysign(d, -lato))
    return meglio[1]


def _linea_anca():
    """Dal sottoporta su per il fianco (vista di fianco), poi sul sopra fino alla coda (vista da sopra)."""
    giu = [(y, z) for y, z in D["fianco"]["anca"] if z < 0.735]
    q = [(fianco(S(0.74, y), z)) for y, z in giu]
    su = [(x, y) for x, y in D["sopra"]["anca"] if x < 0.68]
    q += [(x, y, alto(x, y)) for x, y in su]
    q = np.array(q, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    u = np.linspace(0, t[-1], 60)
    q = np.stack([np.interp(u, t, q[:, k]) for k in range(3)], 1)
    for _ in range(3):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


_ANCA = _linea_anca()
_m = (_ANCA[:-1] + _ANCA[1:]) / 2
_ANCA_N = np.stack([np.clip((_m[:, 0] - 0.50) * 3, 0.15, 1), 0 * _m[:, 0], np.clip((_m[:, 2] - 0.60) * 4, 0.05, 1)], 1)      # verso fuori, a occhio: serve solo per il segno
_ARCHI = [np.array(D["archi"][k][1:-1]) for k in ("ant", "post")]
Z_MENSOLA = D["dietro"]["mensola"]


def _dal_giro(p, giro):
    d = 1e9
    for a, b in zip(giro, giro[1:]):
        t = min(1.0, max(0.0, float((p - a) @ (b - a) / ((b - a) @ (b - a)))))
        d = min(d, float(np.linalg.norm(p - a - (b - a) * t)))
    return d


def rilievo(p):
    """Di quanto la lamiera sporge, lungo la normale, dalla forma di base."""
    x, y, z = p
    out = 0.0
    if y > 0.55:
        k = misto(0, 1, _segno_anca(np.array(p)), -0.008, 0.052)
        out += 0.030 * k * misto(1, 0.55, y, 1.70, 2.10)
    if y > 1.95 and z < 0.53:
        dentro = misto(1, 0, x, 0.50, 0.575)
        prof = float(np.interp(z, (0.35, 0.42, 0.455, Z_MENSOLA - 0.003, Z_MENSOLA + 0.007, 0.512), (0.004, 0.010, 0.034, 0.038, 0.018, 0.0)))
        out += prof * dentro
    return out


def labbro(y, z):
    """Quanto sporge il bordo dei passaruota a (y, z), visto di fianco: si dà dopo averli tagliati, così l'orlo resta pulito."""
    return 0.017 * max(misto(1, 0, _dal_giro(np.array((y, z)), g), 0.006, 0.052) for g in _ARCHI)


# ---- la griglia ----------------------------------------------------------------------------------------------
_r = lambda *p: in_([(Y(a), b) for a, b in p])
_LINEE = [                                   # le x dei punti di una sezione, dalla cresta dei parafanghi alla mezzeria
    _r((62, 0.558), (100, 0.59), (200, 0.60), (400, 0.63), (500, 0.640), (600, 0.638), (700, 0.632), (745, 0.615), (820, 0.638), (900, 0.635), (1000, 0.585), (1100, 0.535), (1128, 0.515)),
    _r((62, 0.505), (100, 0.54), (200, 0.545), (400, 0.60), (500, 0.61), (700, 0.60), (745, 0.585), (820, 0.592), (900, 0.575), (1000, 0.545), (1100, 0.505), (1128, 0.49)),
    _r((62, 0.455), (100, 0.485), (200, 0.48), (300, 0.53), (400, 0.565), (500, 0.57), (700, 0.565), (745, 0.55), (820, 0.555), (900, 0.525), (1000, 0.505), (1100, 0.482), (1128, 0.47)),
    _r((62, 0.36), (100, 0.39), (150, 0.42), (200, 0.425), (300, 0.48), (400, 0.53), (500, 0.51), (745, 0.50), (900, 0.468), (1128, 0.44)),
    _r((62, 0.268), (75, 0.275), (130, 0.324), (200, 0.377), (270, 0.43), (330, 0.465), (400, 0.485), (500, 0.44), (900, 0.40), (1128, 0.38)),
    _r((62, 0.205), (100, 0.245), (200, 0.32), (300, 0.39), (400, 0.41), (500, 0.36), (900, 0.33), (1128, 0.32)),
]
N_SOPRA = 13
Y_PX = (64, 72, 80, 90, 100, 112, 125, 140, 156, 172, 188, 204, 220, 236, 252, 268, 284, 300, 318, 336, 354, 375, 398, 420, 440, 457, 478, 500, 530, 560, 590, 620, 650, 680, 700, 716,
        726, 735, 743, 751, 760, 770, 782, 796, 812, 828, 844, 860, 876, 892, 908, 924, 940, 956, 972, 988, 1004, 1022, 1040, 1058, 1075, 1090, 1103, 1114, 1124)
XM = (0.0, 0.045, 0.09, 0.14, 0.185, 0.225, 0.275, 0.36, 0.45, 0.505, 0.558, 0.618)    # x dei punti sul labbro del muso...
XC = (0.0, 0.08, 0.16, 0.24, 0.31, 0.375, 0.43, 0.465, 0.488, 0.515, 0.540, 0.565)     # ... e su quello della coda
BASSE = (0.0, 0.08, 0.20, 0.34, 0.48, 0.62, 0.75, 0.87, 1.0)


def _sul_fianco(y):
    """s del punto della spalla a questa y."""
    s = S(0.72, y)
    for _ in range(25):
        x, yy, _z = fianco(s, _spalla(s))
        s += (y - yy) * (1.0 if -1.27 < y < 1.60 else 0.8)
    return s


def _s_tav(tav, x):
    return S(x, Y(in_(tav)(x)))


def colonne():
    return [_s_tav(MUSO, x) for x in XM] + [_sul_fianco(Y(p)) for p in Y_PX] + [_s_tav(CODA, x) for x in XC[::-1]]


J_COFANO = len(XM)
J_CODA = J_COFANO + len(Y_PX) - 1


def _righe(s):
    a, b = fondo(s), _spalla(s)
    z = [a + (b - a) * f for f in BASSE]
    k = misto(0, 1, s, S_CODA - 0.15, S_CODA + 0.12)                                          # sulla coda le righe seguono la mensola
    if k > 0:
        m = Z_MENSOLA
        w = [a, 0.30, 0.36, 0.42, 0.455, m - 0.002, m + 0.010, 0.520, b]
        z = [u + (v - u) * k for u, v in zip(z, w)]
    return z


def griglia():
    """(colonne, sezioni): colonne[j] dal fondo alla spalla; sezioni[j] dalla spalla alla mezzeria (None su muso e coda)."""
    C, Z = [], []
    cc = colonne()
    n = len(cc)
    for j, s in enumerate(cc):
        col = [fianco(s, z) for z in _righe(s)]
        if j in (0, n - 1):
            col = [(0.0, y, z) for _, y, z in col]
        C.append(col)
        if J_COFANO <= j <= J_CODA:
            x0, y, _ = col[-1]
            v = [f(y) for f in _LINEE]
            xs = [x0 + (v[0] - x0) * t for t in (0.36, 0.70)] + v + [v[-1] * t for t in (0.75, 0.5, 0.25, 0.0)]
            Z.append([col[-1]] + [(x, y, alto(x, y)) for x in xs])
        else:
            Z.append(None)
    return C, Z


def toppa(bordo, sez, quote):
    """Dal labbro (centro -> angolo) alla prima sezione (angolo -> centro): le quote le dà la superficie di sopra."""
    b = bordo[::-1]
    righe = [b]
    for t in quote:
        r = []
        for p, q in zip(b, sez):
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            r.append((x, y, alto(x, y)))
        righe.append(r)
    return righe + [sez]


def facce():
    """Lista di (punti, etichetta) della metà sinistra."""
    C, Z = griglia()
    out = []
    n = len(C)
    for j in range(n - 1):
        for k in range(len(C[0]) - 1):
            out.append(([C[j][k], C[j + 1][k], C[j + 1][k + 1], C[j][k + 1]], ("sotto", j, k)))
    for j in range(J_COFANO, J_CODA):
        for i in range(N_SOPRA - 1):
            out.append(([Z[j][i], Z[j + 1][i], Z[j + 1][i + 1], Z[j][i + 1]], ("sopra", j, i)))
    for nome, bordo, sez, quote, giro in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.12, 0.35, 0.65), 1),
                                          ("coda", [C[n - 1 - j][-1] for j in range(len(XC) + 1)], Z[J_CODA], (0.12, 0.35, 0.65), -1)):
        R = toppa(bordo, sez, quote)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                f = [p[i + 1], p[i], q[i], q[i + 1]]
                out.append((f[::giro], (nome, r, i)))
    return out
