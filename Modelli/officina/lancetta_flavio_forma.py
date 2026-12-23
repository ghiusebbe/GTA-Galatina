"""La superficie della Lancetta Flavio, dalle misure di lancetta_flavio_disegno.json (solo numpy, senza Blender).

`facce()` dà la metà sinistra della carrozzeria. Una colonna per posizione attorno all'auto, dal centro del muso al centro
della coda:
- fascia bassa, dal fondo alla cresta (labbro del cofano, spigolo dei parafanghi, cintura dei vetri, bordo della coda): due
  superfici a lamina (vedi lamina.py), sotto e sopra la riga che corre a mezza fiancata. Sotto la riga la lamiera sporge di
  6 mm: lo scalino si spegne verso muso e coda;
- sopra, una sezione a y costante fino alla mezzeria: sul cofano passa per la fessura del parafango e per il dosso in mezzo,
  che finisce sullo scudo; sull'abitacolo per il bordo dei finestrini e quello del tetto; dietro per la fessura del baule;
- il labbro del cofano e il bordo della coda sono due toppe fra il bordo e la prima (o l'ultima) sezione.
"""
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from lamina import Giro, lamina_in_giro, misto, morbida, tab  # noqa: E402

with open(os.path.join(QUI, "lancetta_flavio_disegno.json"), encoding="utf-8") as _f:
    D = json.load(_f)
L = {k: [tuple(p) for p in v] for k, v in D["linee"].items()}
GIRO = Giro(1.62, 1.66)
FIDO = 1.5e-3                                # quanto la superficie può scostarsi dai punti letti
SCALINO = 0.006

_in = lambda pts: (lambda t: lambda a: float(np.interp(a, *t)))(tab(pts))
_x_riga = _in([(y, x) for x, y, _ in L["riga"] if -2.0 < y < 2.18])
_z_riga_y = _in([(y, z) for _, y, z in L["riga"] if -2.0 < y < 2.18])
_cresta = L["spalla"] + L["cintura"][1:] + L["fianco_coda"][1:]
_x_cresta, _z_cresta = _in([(y, x) for x, y, _ in _cresta]), _in([(y, z) for _, y, z in _cresta])
_porta = _in([(z, x) for x, z in D["porta_sotto"]])


def _punti():
    """Punti della lamiera sotto e sopra la riga: la sezione delle porte portata lungo il fianco, il muso, la coda."""
    giu, su = [], []
    metti = lambda dove, pts, l=1.0: dove.extend((np.array(q, float), l * FIDO) for q in pts)
    ys = (-1.90, -1.70, -1.50, -1.30, -1.10, -0.85, -0.55, -0.25, 0.05, 0.35, 0.65, 0.95, 1.20, 1.45, 1.70, 1.90, 2.05)
    x0, z0 = D["porta_sopra"][0]
    xc, zc = D["porta_sopra"][-1]
    for y in ys:
        metti(giu, [(_x_riga(y) - _porta(0.728) + _porta(z), y, z) for z in (0.24, 0.27, 0.316, 0.38, 0.46, 0.54, 0.62, 0.70, 0.728) if abs(y) < 1.0 or z > 0.30])
        a, b, za, zb = _x_riga(y) - SCALINO, _x_cresta(y), _z_riga_y(y), _z_cresta(y)
        metti(su, [(b + (a - b) * (x - xc) / (x0 - xc), y, za + (zb - za) * (z - z0) / (zc - z0)) for x, z in D["porta_sopra"]])
    muso, coda = _in([(z, y) for y, z in D["profilo_muso"]]), _in([(z, y) for y, z in D["profilo_coda"]])
    for x, y in D["muso_pianta"]:
        k = 1.0 if x < 0.65 else 0.75
        metti(giu, [(x * (1 - 0.10 * (0.40 - z) * (x > 0.6) * (z < 0.40)), y + (muso(z) + 2.142) * k, z) for z in (0.312, 0.36, 0.42, 0.50, 0.58, 0.65, 0.72)], 1.5)
        metti(su, [(x, y, z) for z in (0.72, 0.76, 0.80)], 1.5)
    for x, y in D["coda_pianta"]:
        k = 1.0 if x < 0.62 else 0.55
        metti(giu, [(x - (0 if x < 0.62 else 0.30 * max(0.0, 0.42 - z)), y + (coda(z) - 2.262) * k, z) for z in (0.25, 0.30, 0.35, 0.395, 0.48, 0.57, 0.65, 0.70)], 1.5)
        metti(su, [(x, y + coda(z) - 2.262, z) for z in (0.70, 0.75, 0.79)], 1.5)
    metti(su, L["cofano_muso"] + L["coda_su"])
    return giu, su


_GIU, _SU = (lamina_in_giro(GIRO, p) for p in _punti())
S = lambda x, y: GIRO.da((x, y))[0]
_riga = lambda pts: morbida([(S(x, y), z) for x, y, z in pts])
z_riga = _riga(L["riga"])


def sotto(s, z):
    """La lamiera sotto la riga."""
    return (*GIRO.a_xy(s, float(_GIU((s, z * 1.3))[0])), z)


_s_av, _s_di = (S(0.756, -1.97), S(0.76, -1.80)), (S(0.735, 1.90), S(0.714, 2.12))


def sopra(s, z):
    """La lamiera sopra la riga; su muso e coda si attacca a quella di sotto senza scalino."""
    a = float(_SU((s, z * 1.3))[0])
    zr = z_riga(s)
    k = max(misto(1, 0, s, *_s_av), misto(0, 1, s, *_s_di)) * misto(1, 0, z, zr, zr + 0.05)
    if k > 0:
        a += k * (float(_GIU((s, zr * 1.3))[0]) - float(_SU((s, zr * 1.3))[0]))
    return (*GIRO.a_xy(s, a), z)


def x_fianco(y, z):
    """Mezza larghezza a (y, z) sul fianco."""
    s = GIRO.da((0.78, y))[0]
    f = sopra if z > z_riga(s) else sotto
    for _ in range(12):
        x = f(s, z)[0]
        s = GIRO.da((x, y))[0]
    return f(s, z)[0]


_su_alta = _riga(L["cofano_muso"][:-1] + _cresta[:-1] + L["coda_su"][::-1])
fondo = _riga([(0, -2.09, 0.326), (0.55, -2.05, 0.326), (0.68, -1.98, 0.318), (0.76, -1.75, 0.312), (0.76, -1.60, 0.305), (0.76, -1.0, 0.245), (0.72, -0.90, 0.237), (0.72, 0, 0.236),
               (0.72, 0.95, 0.237), (0.72, 1.10, 0.245), (0.72, 1.60, 0.272), (0.72, 1.80, 0.279), (0.72, 2.0, 0.272), (0.60, 2.09, 0.268), (0.4, 2.09, 0.254), (0, 2.08, 0.246)])
BASSE = (0.0, 0.07, 0.16, 0.29, 0.45, 0.62, 0.80, 1.0)       # righe della maglia dal fondo alla riga...
ALTE = (0.0, 0.28, 0.52, 0.72, 0.88, 1.0)                    # ... e dalla riga alla cresta


def z_righe(s):
    a, b, h = fondo(s), z_riga(s), _su_alta(s)
    return [a + (b - 0.002 - a) * f for f in BASSE] + [b + 0.003 + (h - b - 0.003) * f for f in ALTE]


# ---- sopra la cresta -----------------------------------------------------------------------------------------
centro = morbida(D["mezzeria"])
_due = lambda pts: tuple(morbida([(p[1], p[k]) for p in pts]) for k in (0, 2))
_vx, _vz = _due(L["cofano"])                                                # fessura fra cofano e parafango
_px, _pz = _due(L["cofano_v"])                                              # piede del dosso in mezzo al cofano
_gx, _gz = _due(L["gronda"])                                                # bordo di sopra dei finestrini
_wx, _wz = _due(L["tetto"] + L["baule"][1:])                                # bordo di parabrezza, tetto e lunotto, poi del baule
N_SOPRA = 10                                 # punti di una sezione, compresi i due estremi
FR_MUSO = (1.0, 0.96, 0.92, 0.70, 0.46, 0.243, 0.185, 0.12, 0.06, 0.0)      # dove stanno i punti sul labbro del cofano...
FR_CODA = (1.0, 0.985, 0.965, 0.938, 0.90, 0.72, 0.52, 0.34, 0.17, 0.0)     # ... e sul bordo della coda
Y_COFANO, Y_CODA = -2.05, 2.13               # prima e ultima sezione
Y_DOSSO = -1.12                              # fin qui il dosso ha lo spigolo


def sezione(a):
    """Punti (x, z) dal punto `a` della cresta alla mezzeria, alla sua y."""
    xa, y, za = a
    zc = centro(y)
    if y < -0.80:                            # cofano: parafango fino alla fessura, quasi piatto fino al piede del dosso, poi il dosso
        xv, zv, xp, zp = _vx(y), _vz(y), _px(y), _pz(y)
        k = misto(1, 0, y, Y_DOSSO, -1.0)    # verso il parabrezza il dosso si spegne
        gobba = lambda x: zv + (zc - zv) * (1 - (x / xv) ** 2.2)
        zp = gobba(xp) + (zp - gobba(xp)) * k
        q = lambda t: (xv + (xp - xv) * t, (zv + (zp - zv) * t + 0.004 * 4 * t * (1 - t)) * k + gobba(xv + (xp - xv) * t) * (1 - k))
        d = lambda x: (x, (zc - 0.003 * (x / xp) ** 2) * k + gobba(x) * (1 - k))
        cofano = [(xa, za), ((xa + xv) / 2 + 0.004, (za + zv) / 2 + 0.004), (xv, zv), q(0.34), q(0.68), (xp, zp), d(xp - 0.022), d(xp * 0.55), d(xp * 0.27), (0.0, zc)]
        if y < -1.0:
            return cofano
    g, w = (_gx(y), _gz(y)), (_wx(y), _wz(y))
    if y > 1.05:                             # montante di coda e fianco del baule: niente finestrino, la lamiera va dritta al bordo
        k = misto(0, 1, y, 1.05, 1.16)
        alto = max(0.0, min(1.0, (w[1] - za) / 0.30))
        m = (xa + (w[0] - xa) * 0.62 + 0.006 * alto, za + (w[1] - za) * 0.62 + 0.006 * (1 - alto))
        g = tuple(u + (v - u) * k for u, v in zip(g, m))
    alto = max(0.0, min(1.0, (g[1] - za) / 0.40))
    p = lambda t, b: (xa + (g[0] - xa) * t + b * alto, za + (g[1] - za) * t)
    p1, p2 = p(0.33, 0.012), p(0.67, 0.012)
    esp = 1.7 if y > 1.10 or y < -0.52 else 2.3
    if y > 1.5:
        esp = 2.2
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


Y_FIANCO = (-1.60, -1.48, -1.36, -1.24, -1.12, -1.06, -1.0, -0.96, -0.93, -0.90, -0.86, -0.82, -0.78, -0.735, -0.70, -0.65, -0.60, -0.55, -0.50, -0.46, -0.40,
            -0.30, -0.15, 0.0, 0.15, 0.30, 0.45, 0.60, 0.70, 0.78, 0.86, 0.94, 1.0, 1.05, 1.08, 1.12, 1.17, 1.23, 1.29, 1.35, 1.41, 1.44, 1.50, 1.57, 1.64)


def colonne():
    q = GIRO.quarto
    muso = _s_bordo(L["cofano_muso"], FR_MUSO) + [S(x, y) for x, y in ((0.6615, -2.012), (0.6635, -1.97), (0.668, -1.90), (0.674, -1.80), (0.679, -1.70))]
    dopo = [S(x, y) for x, y in ((0.675, 1.72), (0.670, 1.82), (0.663, 1.92), (0.657, 2.0), (0.651, 2.07))]
    return muso + [q + y + GIRO.a for y in Y_FIANCO] + dopo + _s_bordo(L["coda_su"], FR_CODA)[::-1]


J_COFANO = N_SOPRA - 1
J_CODA = len(colonne()) - N_SOPRA


def griglia():
    """(colonne, sezioni): colonne[j] = fascia bassa dal fondo alla cresta; sezioni[j] = dalla cresta alla mezzeria."""
    C, Z = [], []
    n = len(colonne())
    for j, s in enumerate(colonne()):
        zz = z_righe(s)
        col = [(sotto if k < len(BASSE) else sopra)(s, z) for k, z in enumerate(zz)]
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
    for nome, bordo, sez, quote, giro in (("muso", [C[j][-1] for j in range(J_COFANO + 1)], Z[J_COFANO], (0.09, 0.28), 1),
                                          ("coda", [C[n - 1 - j][-1] for j in range(N_SOPRA)], Z[J_CODA], (0.10, 0.35), -1)):
        R = toppa(bordo, sez, quote)
        for r, (p, q) in enumerate(zip(R, R[1:])):
            for i in range(N_SOPRA - 1):
                f = [p[i + 1], p[i], q[i], q[i + 1]]
                out.append((f[::giro], (nome, r, i)))
    return out
