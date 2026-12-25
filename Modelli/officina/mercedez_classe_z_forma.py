"""La superficie della Mercedez Classe Z Limousine, dalle misure di mercedez_classe_z_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda (vedi lamina.py):
- fascia bassa, dal fondo alla linea "alta" (bordo davanti del cofano, orlo del faro, poi una linea poco sotto la piega del
  fianco, infine il labbro del baule): una lamina sola, perché la fiancata è tutta tonda;
- sopra, una sezione fino alla mezzeria: piega del fianco, spalla, base dei vetri, quattro punti fino al tetto, bordo del
  tetto (o del cofano, o del baule), tetto. Le sezioni si piegano verso il centro come i bordi veri di cofano, parabrezza,
  lunotto e baule (tabella "centro"): così quei bordi cadono sulle righe della maglia e non servono toppe.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "mercedez_classe_z_disegno.json"), encoding="utf-8") as _f:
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
    for k in ("cofano_muso", "muso_faro", "alta", "labbro", "faro_giu", "faro_su", "paraurti_su", "piega_griglia", "fanale_su", "fanale_giu", "fascia_su", "fascia_giu", "baule_giu", "fregio_su", "fregio_giu"):
        metti(L[k])
    for y, z in D["profilo_muso"][4:12]:
        metti([(x, y + d, z) for x, d in D["muso_pianta"]])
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
    s = S(0.92, y)
    for _ in range(12):
        s = S(fianco(s, z)[0], y)
    return fianco(s, z)[0]


# ---- le righe della fascia bassa -----------------------------------------------------------------------------
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
_alta = _riga(L["cofano_muso"][:-1] + L["muso_faro"] + L["alta"][1:] + L["labbro"][1:])
RIGHE = [_riga([(0, -2.33, .226), (.45, -2.30, .226), (.62, -2.20, .212), (.75, -2.09, .196), (.82, -2.02, .194), (.865, -1.935, .192), (.86, -1.7, .187), (.855, -1.0, .184), (.855, 0, .181), (.855, 1.1, .183),
                (.86, 1.7, .195), (.87, 1.955, .212), (.84, 2.1, .236), (.80, 2.25, .265), (.74, 2.4, .290), (.6, 2.55, .302), (0, 2.62, .308)]),
         _riga([(0, -2.416, .262), (.45, -2.365, .262), (.72, -2.22, .262), (.87, -1.935, .262), (.87, -1.0, .245), (.872, 0, .242), (.872, 1.1, .250), (.90, 1.955, .290), (.86, 2.2, .322), (.74, 2.5, .345),
                (.5, 2.66, .350), (0, 2.71, .350)]),
         _riga([(0, -2.39, .345), (.45, -2.34, .345), (.80, -2.2, .345), (.90, -1.935, .345), (.885, -1.0, .305), (.888, 0, .305), (.89, 1.1, .325), (.92, 1.96, .325), (.89, 2.3, .370), (.80, 2.57, .405),
                (.5, 2.71, .415), (0, 2.742, .418)]),
         _riga([(0, -2.39, .440), (.45, -2.345, .440), (.80, -2.2, .440), (.91, -1.94, .440), (.90, -1.0, .420), (.91, 0, .420), (.915, 1.1, .420)] + L["fregio_giu"][::-1]),
         _riga([(0, -2.396, .535), (.445, -2.345, .515), (.65, -2.30, .530), (.80, -2.205, .540), (.90, -2.05, .555), (.925, -1.94, .570), (.915, -1.0, .545), (.928, 0, .545), (.93, 1.1, .545)] + L["fregio_su"][::-1]),
         _riga([(0, -2.39, .625), (.40, -2.35, .615)] + L["paraurti_su"][2:-1] + [(.924, -1.86, .765), (.94, -1.70, .778), (.945, -1.53, .782), (.94, -1.3, .755), (.925, -1.05, .690), (.940, 0, .680), (.942, 1.0, .685), (.949, 1.3, .745),
                (.952, 1.53, .782), (.955, 1.75, .760), (.946, 1.9, .722), (.918, 2.05, .720), (.886, 2.25, .730), (.84, 2.45, .735), (.76, 2.57, .735), (.60, 2.655, .732), (.3, 2.67, .715), (0, 2.672, .713)]),
         _riga([(0, -2.38, .705), (.45, -2.325, .705), (.525, -2.29, .690)] + L["faro_giu"][2:-1] + [(.905, -1.84, .797), (.935, -1.72, .815), (.94, -1.53, .823), (.935, -1.3, .820), (.930, -1.0, .795), (.942, 0, .790), (.943, 1.0, .788),
                (.949, 1.3, .802), (.951, 1.53, .822), (.948, 1.75, .820), (.928, 1.95, .800), (.900, 2.1, .818), (.873, 2.2, .860), (.842, 2.258, .888)] + L["fanale_giu"][1:-1] + [(.22, 2.647, .917), (.15, 2.648, .918), (0, 2.650, .918)])]
_R7 = _riga([(0, -2.362, .770), (.45, -2.326, .765), (.52, -2.285, .738), (.60, -2.235, .728), (.69, -2.17, .735), (.775, -2.09, .745), (.835, -2.03, .755), (.87, -1.97, .770), (.88, -1.91, .797), (.89, -1.84, .814), (.92, -1.7, .833), (.925, -1.5, .846),
             (.93, -1.0, .846), (.936, 0, .840), (.937, 1.0, .830), (.940, 1.4, .829), (.942, 1.55, .846), (.938, 1.75, .851), (.918, 1.95, .846), (.886, 2.12, .866), (.862, 2.2, .885), (.84, 2.256, .905), (.80, 2.36, .932), (.74, 2.455, .944), (.60, 2.552, .951),
             (.47, 2.60, .955), (.38, 2.63, .959)] + L["fascia_su"][::-1])
RIGHE.append(_R7)
FRAZIONI = (0.5, 1.0)                        # le righe fra l'ultima e la linea alta


def colonna(s):
    """I punti della fascia bassa a s, dal fondo alla linea alta."""
    zp, za = RIGHE[-1](s), _alta(s)
    return [fianco(s, r(s)) for r in RIGHE] + [fianco(s, zp + (za - zp) * f) for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
W, TETTO = 8, 5                              # indice del bordo di cofano, tetto e baule nella sezione; tratti da lì alla mezzeria
N_SOPRA = W + TETTO + 1
_mz = D["mezzeria"]
_cofano, _cabina = morbida(_mz[:14]), morbida(_mz[15:])
z_centro = lambda y: _cofano(y) if y <= -1.015 else _cabina(y) if y >= -0.955 else float(np.interp(y, *tab(_mz)))
y_centro = morbida(D["centro"])
_c = lambda pts, k: morbida([(p[1], p[k]) for p in pts])
_tre = lambda pts: (_c(pts, 0), _c(pts, 2))
_sx, _sz = _tre(L["spalla"] + L["fianco_dietro"])                        # piega del fianco, poi il fianco sopra la ruota dietro
_bx, _bz = _tre(L["gola"])                                               # la spalla sotto i vetri
_ex, _ez = _tre(L["cresta"][:-1] + L["cintura"])                         # cresta del parafango, base dei vetri, fianco del baule
_gx, _gz = _tre(L["gronda"])
_wx, _wz = _tre(L["cofano"] + L["costola"] + L["baule"][1:])
_fra = lambda p, q, t, su=0.0: (p[0] + (q[0] - p[0]) * t + su, p[1] + (q[1] - p[1]) * t + su)


def sezione(a):
    """Punti (x, y, z) dal punto `a` della linea alta alla mezzeria."""
    xa, y, za = a
    a, w = (xa, za), (_wx(y), _wz(y))
    e = (_ex(y), _ez(y)) if y > -1.985 else None
    if e is None:                            # fra il faro e il cofano
        lato_ = [a] + [_fra(a, w, t, 0.004 * misto(0, 1, y, -2.25, -2.1)) for t in (0.12, 0.24, 0.36, 0.49, 0.62, 0.75, 0.88)] + [w]
    else:
        sp = (_sx(y), _sz(y)) if y > -1.885 else _fra(a, e, 0.33, 0.003)
        b = (_bx(y), _bz(y)) if y > -1.885 else _fra(a, e, 0.67, 0.003)
        if y > 2.24:
            sp, b = (_fra(a, e, t, 0.004) for t in (0.33, 0.67))
        if y < -0.80:
            g = _fra(e, w, 0.75, 0.004)
        else:
            k = misto(1, 0, y, -0.80, -0.66) + misto(0, 1, y, 1.36, 1.53)
            m = _fra(e, w, 0.60, misto(0.026, 0.006, y, 1.45, 2.0) if y > 0 else 0.004)
            u = min(max(y, -0.73), 1.36)
            g = (_gx(u) + (m[0] - _gx(u)) * k, _gz(u) + (m[1] - _gz(u)) * k)
        alto = max(0.0, min(1.0, (g[1] - e[1]) / 0.38))
        p1, p2 = ((e[0] + (g[0] - e[0]) * t + bo * alto, e[1] + (g[1] - e[1]) * t) for t, bo in ((0.33, 0.026), (0.67, 0.029)))
        q = _fra(g, w, 0.52, 0.013 * alto)
        lato_ = [a, sp, b, e, p1, p2, g, q, w]
    yc = y_centro(y)
    zc = z_centro(yc)
    esp = misto(2.0, 2.4, y, -1.0, -0.4)
    return [(x, y, z) for x, z in lato_] + [(w[0] * t, y + (yc - y) * (1 - t * t), zc + (w[1] - zc) * t ** esp) for t in (0.8, 0.6, 0.4, 0.2, 0.0)]


# ---- la griglia ----------------------------------------------------------------------------------------------
X_MUSO = (0.0, 0.095, 0.191, 0.286, 0.382, 0.477)                        # punti del bordo davanti del cofano
FARO = ((0.515, -2.257), (0.55, -2.250), (0.585, -2.225), (0.62, -2.20), (0.67, -2.15), (0.715, -2.10), (0.76, -2.05), (0.80, -2.0))
Y_FIANCO = (-1.95, -1.88, -1.79, -1.70, -1.60, -1.50, -1.40, -1.30, -1.20, -1.10, -1.02, -0.96, -0.92, -0.88, -0.84, -0.80, -0.75, -0.70, -0.62, -0.52, -0.42, -0.31, -0.20,
            -0.13, -0.04, 0.08, 0.21, 0.36, 0.52, 0.68, 0.84, 0.98, 1.10, 1.20, 1.28, 1.35, 1.41, 1.46, 1.52, 1.60, 1.70, 1.80, 1.90, 2.0, 2.06, 2.13, 2.20, 2.25, 2.29, 2.335, 2.368, 2.41)
CODA_X = (0.65, 0.54, 0.42, 0.29, 0.145, 0.0)


def colonne():
    fila = lambda pts, x: float(np.interp(x, *tab([(p[0], p[1]) for p in pts])))
    muso = [S(x, fila(L["cofano_muso"], x)) for x in X_MUSO] + [S(x, y) for x, y in FARO]
    x_alta = _c(L["alta"], 0)
    return muso + [S(x_alta(y), y) for y in Y_FIANCO] + [S(x, fila(L["labbro"], x)) for x in CODA_X]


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
        Z.append([col[-1]] + sezione(col[-1])[1:] if J_COFANO < j < J_CODA else None)
    for j, verso in ((J_COFANO, -1), (J_CODA, 1)):                       # agli estremi la sezione è il bordo del cofano o del baule
        Z[j] = [C[j][-1]] * (W + 1) + [C[j + verso * (i + 1)][-1] for i in range(TETTO)]
    return C, Z


def x_di(y, z):
    """Mezza larghezza a (y, z) su tutto il fianco, vetri compresi."""
    za = _alta(S(0.90, y))
    if z <= za:
        return x_fianco(y, z)
    q = sezione((x_fianco(y, za), y, za))[:W + 1]
    return float(np.interp(z, [p[2] for p in q], [p[0] for p in q]))


def facce():
    """Lista di (punti, etichetta) della metà sinistra: l'etichetta dice alla ricetta che pezzo di carrozzeria è."""
    C, Z = griglia()
    out = []
    for j in range(len(C) - 1):
        for k in range(len(C[0]) - 1):
            out.append(([C[j][k], C[j + 1][k], C[j + 1][k + 1], C[j][k + 1]], ("sotto", j, k)))
    for j in range(J_COFANO, J_CODA):
        for i in range(N_SOPRA - 1):
            out.append(([Z[j][i], Z[j + 1][i], Z[j + 1][i + 1], Z[j][i + 1]], ("sopra", j, i)))
    return out
