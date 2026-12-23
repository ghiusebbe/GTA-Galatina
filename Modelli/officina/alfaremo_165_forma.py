"""La superficie dell'Alfa Remo 165, dalle misure di alfaremo_165_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda:
- fascia bassa, dal fondo alla linea "alta" (labbro del cofano, spalla, cintura dei vetri, bordo della coda): tre superfici
  a lamina (vedi lamina.py), una per i paraurti, una per la fiancata e una per la lamiera sopra la riga alta. Le due righe
  della fiancata girano tutt'attorno: davanti sono il bordo alto dei fari, sulle porte uno smusso di 6 cm che le unisce,
  dietro la fascia dei fanali;
- sopra, una sezione a y costante fino alla mezzeria: sul cofano passa per la fessura del parafango e per la piega a V che
  scende allo scudetto, sull'abitacolo per il bordo dei finestrini e quello del tetto, dietro per la fessura del baule;
- il labbro del cofano e il bordo della coda sono due toppe fra il bordo e la prima (o l'ultima) sezione.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "alfaremo_165_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.62, 1.66)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti


def _punti():
    """Punti di paraurti, fiancata e lamiera sopra la riga alta."""
    giu, su, alta = [], [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    fianchi = [(x, y, z) for x, z in D["porta_sezione"] for y in (-0.70, -0.35, 0.0, 0.35, 0.70)]
    fianchi += [(x - 0.001, 1.0, z) for x, z in D["porta_sezione"] if z > 0.55]
    metti(giu, [q for q in fianchi if q[2] < 0.70])
    metti(giu, [(0.872, -1.25, 0.57), (0.866, -1.25, 0.47), (0.876, 1.25, 0.60), (0.868, 1.25, 0.46)])
    for nome in ("paraurti_ant", "paraurti_ant_giu", "paraurti_post", "paraurti_post_giu"):
        metti(giu, L[nome])
    metti(giu, [(x * 0.998, y + 0.002, 0.548) for x, y, _ in L["paraurti_ant"]] + [(x * 0.999, y, 0.61) for x, y, _ in L["paraurti_post"]])
    metti(giu, [(x * 0.991, y + 0.017, 0.44) for x, y, _ in L["paraurti_ant"]] + [(x * 0.990, y - 0.030, 0.475) for x, y, _ in L["paraurti_post"]], 2)
    metti(su, [q for q in fianchi if q[2] < 0.765] + [q for q in D["aggiunti"] if q[2] < 0.705])
    metti(su, L["riga_bassa"])
    for nome in ("paraurti_ant_su", "paraurti_post_su"):                    # la lamiera riparte in piedi dal gradino
        metti(su, L[nome])
        metti(su, [(x, y, z - 0.05) for x, y, z in L[nome]], 3)
    metti(su, L["faro_giu"] + L["freccia_giu"], 2)
    for nome in ("riga_alta", "cofano_muso", "spalla", "cintura", "fianco_coda", "coda_su"):
        metti(alta, L[nome])
    metti(alta, [(x, y - 0.007 * (1 - x), 0.92) for x, y, _ in L["riga_alta"] if y > 2.2], 2)
    return giu, su, alta


_GIU, _SU, _ALTA = (lamina_in_giro(GIRO, p) for p in _punti())
S = lambda x, y: GIRO.da((x, y))[0]
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
z_bassa, z_alta = _riga(L["riga_bassa"]), _riga(L["riga_alta"])


def _r_lamiera(s, z):
    """Raggio della lamiera sopra i paraurti; fra le due righe corre dritta dall'una all'altra."""
    a, b = z_bassa(s), z_alta(s)
    if z <= a:
        return float(_SU((s, z * 1.3))[0])
    if z >= b:
        return float(_ALTA((s, z * 1.3))[0])
    p, q = float(_SU((s, a * 1.3))[0]), float(_ALTA((s, b * 1.3))[0])
    return p + (q - p) * (z - a) / (b - a)


def lamiera(s, z):
    return (*GIRO.a_xy(s, _r_lamiera(s, z)), z)


def paraurti(s, z, dentro=0.0):
    """Sotto la riga dei paraurti; lungo le porte è la stessa lamiera di sopra. `dentro`: quanto rientra (gonna e soglia)."""
    a, b = float(_SU((s, z * 1.3))[0]), float(_GIU((s, z * 1.3))[0])
    y = s - GIRO.quarto - GIRO.a             # sulle porte coincide con la y
    k = misto(1, 0, y, -1.50, -1.0) if y < 0 else misto(0, 1, y, 1.0, 1.5)
    return (*GIRO.a_xy(s, a + (b - a) * k - dentro), z)


def z_paraurti(s):
    return _pi(s)


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco."""
    s = GIRO.da((0.85, y))[0]
    f = lamiera if z > z_paraurti(s) - 0.004 else paraurti
    for _ in range(12):
        x = f(s, z)[0]
        s = GIRO.da((x, y))[0]
    return f(s, z)[0]


_su_alta = _riga(L["cofano_muso"][:-1] + L["spalla"] + L["cintura"] + L["fianco_coda"][1:-1] + L["coda_su"][::-1])
_pi = _riga(L["paraurti_ant_su"] + [(0.872, -0.9, 0.585), (0.876, 0.0, 0.596), (0.876, 1.0, 0.606)] + L["paraurti_post_su"][::-1])
_orlo = _riga(L["paraurti_ant_giu"] + [(0.84, -0.9, 0.352), (0.84, 0.9, 0.350)] + L["paraurti_post_giu"][::-1])
# righe della fascia bassa: fondo e testa della gonna (rientrate), orlo di paraurti e porte, mezzo, labbro, lamiera
RIGHE = [_riga([(0, -2.12, 0.243), (0.8, -1.9, 0.232), (0.8, -1.7, 0.204), (0.8, -0.95, 0.198), (0.8, -0.6, 0.200), (0.8, 0.7, 0.200), (0.8, 0.97, 0.196), (0.8, 1.70, 0.236), (0.78, 2.0, 0.295),
                (0.7, 2.13, 0.330), (0, 2.17, 0.345)]),
         lambda s: _orlo(s) - 0.007,
         _orlo,
         _riga([(0, -2.2, 0.445), (0.86, -1.6, 0.450), (0.87, 0, 0.455), (0.86, 1.6, 0.470), (0, 2.33, 0.488)]),
         lambda s: _pi(s) - misto(0.012, 0.020, s, S(0.87, 1.3), S(0.8, 2.1)),
         _pi]
_d0 = _riga([(0, -2.2, 0.022), (0.8, -1.95, 0.020), (0.8, -1.60, 0.020), (0.85, -1.0, 0.040), (0.85, 1.0, 0.040), (0.8, 1.7, 0.030), (0.8, 2.1, 0.040), (0, 2.3, 0.030)])
_d1 = _riga([(0, -2.2, 0.035), (0.8, -1.95, 0.030), (0.8, -1.60, 0.018), (0.85, -1.0, 0.024), (0.85, 1.0, 0.024), (0.8, 1.7, 0.014), (0.8, 2.1, 0.012), (0, 2.3, 0.012)])
FRAZIONI = (0.5, 1.0)                        # le altre righe, fra la riga alta e la linea dei vetri


def z_righe(s):
    a, b = z_alta(s), _su_alta(s)
    p = _pi(s)
    return [r(s) for r in RIGHE] + [(p + z_bassa(s)) / 2, z_bassa(s), a] + [a + (b - a) * f for f in FRAZIONI]


# ---- sopra la linea alta -------------------------------------------------------------------------------------
centro = morbida(D["mezzeria"])
_due = lambda pts: tuple(morbida([(p[1], p[k]) for p in pts]) for k in (0, 2))
_vx, _vz = _due(L["cofano"])                                                # fessura fra cofano e parafango
_px, _pz = _due(L["cofano_v"])                                              # piega a V del cofano
_gx, _gz = _due(L["gronda"])                                                # bordo di sopra dei finestrini
_wx, _wz = _due(L["cofano"][-4:-1] + L["tetto"] + L["baule"][1:6])          # bordo del parabrezza, del tetto, del lunotto, poi del baule
N_SOPRA = 10                                 # punti di una sezione, compresi i due estremi
FR_MUSO = (1.0, 0.98, 0.965, 0.80, 0.62, 0.43, 0.265, 0.212, 0.119, 0.0)    # dove stanno i punti sul labbro del cofano...
FR_CODA = (1.0, 0.985, 0.965, 0.945, 0.915, 0.74, 0.54, 0.35, 0.175, 0.0)   # ... e sul bordo della coda
Y_COFANO, Y_CODA = -1.95, 2.12               # prima e ultima sezione


def sezione(a):
    """Punti (x, z) dal punto `a` della linea alta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    if y < -0.80:                            # cofano: parafango fino alla fessura, poi quasi piatto fino alla piega, poi il dosso
        xv, zv, xp, zp = _vx(y), _vz(y), _px(y), _pz(y)
        k = misto(1, 0, y, -1.12, -0.98)     # verso il parabrezza la piega si spegne
        gobba = zv + (zc - zv) * (1 - (xp / xv) ** 2.2)
        zp = gobba + (zp - gobba) * k
        q = lambda t: (xv + (xp - xv) * t, zv + (zp - zv) * (t + (0.55 * k + 1.0 * (1 - k)) * t * (1 - t)) + 0.006 * 4 * t * (1 - t) * k)
        d = lambda t, h: (xp * t, zp + (zc - zp) * h)
        cofano = [(xa, za), ((xa + xv) / 2 + 0.006, (za + zv) / 2 + 0.005), (xv, zv), q(0.28), q(0.56), q(0.80), (xp, zp), d(0.80, 0.52), d(0.45, 0.88), (0.0, zc)]
        if y < -1.0:
            return cofano
    g, w = (_gx(y), _gz(y)), (_wx(y), _wz(y))
    if y > 1.12:                             # montante di coda e fianco del baule: niente finestrino, la lamiera va dritta al bordo
        k = misto(0, 1, y, 1.12, 1.26)
        alto = max(0.0, min(1.0, (w[1] - za) / 0.30))
        m = (xa + (w[0] - xa) * 0.62 + 0.012 * alto, za + (w[1] - za) * 0.62 + 0.012 * (1 - alto))
        g = tuple(u + (v - u) * k for u, v in zip(g, m))
    alto = max(0.0, min(1.0, (g[1] - za) / 0.40))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    p1, p2 = p(0.33, 0.022), p(0.67, 0.022)
    esp = 2.0 if y > 1.1 or y < -0.35 else 2.4
    tetto = lambda x: w[1] + (zc - w[1]) * (1 - (x / w[0]) ** esp)
    cabina = [(xa, za), p1, p2, g, w] + [(w[0] * f, tetto(w[0] * f)) for f in (0.80, 0.58, 0.38, 0.19)] + [(0.0, zc)]
    if y >= -0.80:
        return cabina
    k = misto(0, 1, y, -1.0, -0.80)
    return [(b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k) for b, c in zip(cofano, cabina)]


# ---- la griglia ----------------------------------------------------------------------------------------------
def _s_bordo(linea, frazioni):
    """s dei punti della toppa sul bordo, alle ascisse date dell'angolo."""
    xs, ys = tab([(x, y) for x, y, _ in linea])
    xa = xs[-1]
    return [S(xa * f, float(np.interp(xa * f, xs, ys))) for f in reversed(frazioni)]


Y_FIANCO = (-1.60, -1.50, -1.40, -1.30, -1.20, -1.11, -1.05, -1.0, -0.95, -0.90, -0.85, -0.80, -0.76, -0.71, -0.66, -0.60, -0.50, -0.40, -0.30, -0.25, -0.20,
            -0.12, 0.0, 0.15, 0.30, 0.50, 0.70, 0.85, 0.92, 1.0, 1.06, 1.12, 1.20, 1.26, 1.30, 1.40, 1.50, 1.56, 1.60, 1.64)


def colonne():
    q = GIRO.quarto
    muso = _s_bordo(L["cofano_muso"], FR_MUSO) + [S(x, y) for x, y in ((0.745, -1.875), (0.754, -1.79), (0.763, -1.70))]
    dopo = [S(x, y) for x, y in ((0.786, 1.70), (0.782, 1.80), (0.777, 1.90), (0.771, 2.0), (0.763, 2.07))]
    return muso + [q + y + GIRO.a for y in Y_FIANCO] + dopo + _s_bordo(L["coda_su"], FR_CODA)[::-1]


J_COFANO = N_SOPRA - 1
J_CODA = len(colonne()) - N_SOPRA


def griglia():
    """(colonne, sezioni): colonne[j] = fascia bassa dal fondo alla linea alta; sezioni[j] = dalla linea alta alla mezzeria."""
    C, Z = [], []
    n = len(colonne())
    for j, s in enumerate(colonne()):
        zz = z_righe(s)
        orlo = zz[2]
        col = []
        for k, z in enumerate(zz):
            if k < 2:                        # gonna e soglia: rientrate dall'orlo
                col.append((*paraurti(s, orlo, (_d0, _d1)[k](s))[:2], z))
            else:
                col.append((paraurti if k < 5 else lamiera)(s, z))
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
    for nome, bordo, sez, quote, giro in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.12, 0.40), 1),
                                          ("coda", [C[n - 1 - j][-1] for j in range(N_SOPRA)], Z[J_CODA], (0.10, 0.35), -1)):
        R = toppa(bordo, sez, quote)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                f = [p[i + 1], p[i], q[i], q[i + 1]]
                out.append((f[::giro], (nome, r, i)))
    return out
