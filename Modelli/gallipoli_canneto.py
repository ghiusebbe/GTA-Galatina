"""
Santuario di Santa Maria del Canneto a Gallipoli, sul porto: loggia ad archi con capitelli corinzi e volte a crociera, portale scolpito,
navata alta col timpano e il medaglione, campanile di carparo, case bianche ai due lati, sagrato a tre scalini.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/gallipoli_canneto.blend --python Modelli/gallipoli_canneto.py [-- bozza]
    blender -b Modelli/gallipoli_canneto.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto con la macchina ricostruita insieme, ortofoto, DBT e Carta Tecnica (Tools/sorgenti/gallipoli_canneto/misure.json).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = in mezzo, positivo verso ovest, a destra di chi guarda), d verso chi guarda (0 = filo delle lesene),
z dal piano del sagrato. La via è 45 cm più in basso: ci pensa main() ad alzare tutto. L'origine del modello è sull'asse, 7 m dietro la facciata.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

_P = kit.P
import soleto_assunta as soleto  # noqa: E402
from casarano_casaranello import nuvole, ribassato, salva, tondo  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_santirene import foglia_acanto, ricciolo  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import _ritto, anello, chiocciola, corsa, curva, lastra, nastro, posa, solido, viso, volto  # noqa: E402
from soleto_assunta import arco_vano, faccia  # noqa: E402

kit.P = _P                                                 # Sant'Irene, importata per foglie e riccioli, alza tutto di 1,1 m
ID = "gallipoli_canneto"
P_, FILE = "gca_", "gallipoli_ca_"
OC, OF, OG, OI, VO, CB, BI, SC, PT, LP, CA, CC, GR, PV, LA, LG, VT, FE, FI, FA, MA, BL, BC, ST, BU, BZ, TG, CR, RB, SP, VE, PL, PR = (P_ + n for n in (
    "ocra", "fianchi", "campi", "interno", "volte", "cornici", "imposte", "scolpito", "portale", "conci", "campanile", "campanile_cornici", "gradini", "pavimento", "chianche", "porte", "vetro", "ferro",
    "infissi", "affresco", "maiolica", "blu", "calce", "statua", "buio", "campana", "cartello", "croce", "ringhiera", "sporco", "verde", "pluviale", "rilievi"))
kit.COLORS.update({
    OC: (0.85, 0.695, 0.48), OF: (0.86, 0.755, 0.605), OG: (0.80, 0.70, 0.565), OI: (0.80, 0.60, 0.345), VO: (0.845, 0.755, 0.62), CB: (0.90, 0.855, 0.77), BI: (0.885, 0.875, 0.845), SC: (0.75, 0.705, 0.65),
    PT: (0.56, 0.43, 0.32), PR: (0.645, 0.51, 0.385), LP: (0.60, 0.49, 0.39), CA: (0.715, 0.575, 0.435), CC: (0.75, 0.62, 0.485), GR: (0.69, 0.635, 0.55), PV: (0.76, 0.715, 0.635), LA: (0.775, 0.745, 0.68), LG: (0.20, 0.115, 0.085),
    VT: (0.075, 0.09, 0.12), FE: (0.06, 0.06, 0.07), FI: (0.80, 0.77, 0.69), FA: (0.70, 0.58, 0.51), MA: (0.86, 0.87, 0.88), BL: (0.17, 0.28, 0.55), BC: (0.885, 0.88, 0.865), ST: (0.335, 0.28, 0.23),
    BU: (0.045, 0.04, 0.04), BZ: (0.12, 0.125, 0.115), TG: (0.24, 0.15, 0.11), CR: (0.44, 0.37, 0.33), RB: (0.86, 0.86, 0.85), SP: (0.60, 0.55, 0.475), VE: (0.24, 0.35, 0.15), PL: (0.125, 0.095, 0.085)})
kit.TILE.update({OC: 4.0, OF: 5.0, OG: 5.0, OI: 4.0, VO: 4.0, CB: 2.6, BI: 2.0, SC: 0.9, PT: 1.2, LP: 2.2, CA: 3.4, CC: 2.0, GR: 2.6, PV: 3.0, LA: 3.2, LG: 1.1, VT: 1.0, FE: 1.0, FI: 1.0, FA: 1.0, MA: 1.0, BL: 1.0, BC: 5.0,
                 ST: 0.9, BU: 1.0, BZ: 1.0, TG: 1.0, CR: 1.0, RB: 1.0, SP: 2.0, VE: 1.0, PL: 1.0, PR: 1.2})
A, B = (-10.0, -7.0), (10.0, -7.0)
LAT = (1, -1)
ALZA = 0.45                                                # il sagrato sta 45 cm sopra la via
FONDO = -1.10

W, LX, LW = 5.90, (-5.40, -1.80, 1.80, 5.40), 0.228        # mezza loggia, assi delle lesene, mezza larghezza
F0, SPES = -0.158, 0.70                                    # filo del muro degli archi, spessore dei pilastri
DI = F0 - SPES                                             # filo interno
ARCHI, RA, ZI = (-3.60, 0.0, 3.60), 1.36, 4.22             # assi degli archi, raggio, imposta
PF, PV_ = -4.36, 0.30                                      # parete di fondo, pavimento della loggia
D0, D2, D3 = -0.74, -4.40, -5.00                           # fianco: dietro il pilastro d'angolo, lesena in fondo alla loggia
XA0, XA1 = 5.20, 5.61                                      # muro dell'arco laterale: rientra di 30 cm rispetto ai pilastri
NX, NF = 3.20, -23.40                                      # navata: mezza larghezza, fondo
TX0, TX1, TD0, TD1 = -4.90, -2.46, -19.74, -17.30          # campanile


# ---- strumenti -------------------------------------------------------------------------------------------------------------------------------------------
class fianco:
    """faccia del fianco s (1 = ovest, -1 = est) al filo x, fra d0 (verso la piazza) e d1; rende la funzione che porta d sull'ascissa della faccia."""

    def __init__(self, s, x, d0, d1):
        self.s, self.m = s, (d0 + d1) / 2
        self.f = faccia((x, d0), (x, d1)) if s > 0 else faccia((-x, d1), (-x, d0))

    def __enter__(self):
        self.f.__enter__()
        return lambda d: self.s * (self.m - d)

    def __exit__(self, *a):
        return self.f.__exit__(*a)


def specchio(pl):
    return [(-x, d) for x, d in pl][::-1]


def ov(a, b):
    return (a, b) if a < b else (b, a)


def porta(c, w, z0, z1, d, ante=2, mat=LG):
    """anta di legno a riquadri dentro un vano largo 2w."""
    box(mat, c - w - 0.02, c + w + 0.02, z0, z1 + 0.02, d - 0.05, d)
    lontana(mat, rett(c - w - 0.02, c + w + 0.02, z0, z1 + 0.02), 0, d + 0.012, False)
    n = ante
    for k in range(n):
        a, b = c - w + 2 * w * k / n + 0.02, c - w + 2 * w * (k + 1) / n - 0.02
        h = z1 - z0
        for za, zb in ((z0 + 0.10, z0 + 0.34 * h), (z0 + 0.38 * h, z0 + 0.66 * h), (z0 + 0.70 * h, z1 - 0.08)):
            r0, r1 = rett(a + 0.07, b - 0.07, za, zb), rett(a + 0.12, b - 0.12, za + 0.05, zb - 0.05)
            anello(mat, r1, r0, [(0, d - 0.01), (0, d + 0.022), (1, d + 0.022), (1, d - 0.01)])


IMP = [(0.0, 3.86), (0.03, 3.875), (0.03, 3.93), (0.012, 3.945), (0.015, 4.00), (0.055, 4.05), (0.095, 4.075), (0.095, 4.12), (0.135, 4.145), (0.135, 4.215), (0.0, 4.24)]
BASE = [(0.065, FONDO), (0.065, 0.735), (0.0, 0.795)]


def capitello(S, c, d, z0, z1, w):
    """capitello corinzio di lesena: campana, due giri di foglie, volute agli angoli e al centro, abaco incavato col fiore."""
    H, zt = z1 - z0, z1 - 0.09 * (z1 - z0)
    prisma(SC, [(c - w, z0), (c + w, z0), (c + w + 0.03, zt), (c - w - 0.03, zt)], d - 0.16, d + 0.015)
    box(SC, c - w - 0.03, c + w + 0.03, z0, z0 + 0.05, d - 0.16, d + 0.04)
    lastra(BI, [(c - w - 0.10, d - 0.155), (c - w - 0.10, d + 0.085), (c - w - 0.02, d + 0.115), (c - 0.09, d + 0.06), (c + 0.09, d + 0.06), (c + w + 0.02, d + 0.115), (c + w + 0.10, d + 0.085), (c + w + 0.10, d - 0.155)][::-1], zt, z1)
    for x in (-w * 0.68, 0.0, w * 0.68):
        posa(SC, S, c + x, z0 + 0.05 * H, d, 0.44 * w, 1, kz=0.36 * H)
    for x in (-w * 0.98, -w * 0.36, w * 0.36, w * 0.98):
        posa(SC, S, c + x, z0 + 0.22 * H, d - 0.02, 0.46 * w, 1, kz=0.42 * H)
    for q in LAT:
        ricciolo(SC, c + q * (w + 0.015), zt - 0.115 * H, 0.115 * H, d - 0.05, d + 0.085, -q, 0.03)
        ricciolo(SC, c + q * 0.088, zt - 0.105 * H, 0.085 * H, d - 0.02, d + 0.06, q, 0.025)
        nastro(SC, curva([(c + q * w * 0.40, z0 + 0.55 * H), (c + q * w * 0.52, z0 + 0.72 * H), (c + q * (w - 0.01), zt - 0.015 * H)], 3), 0.045, d - 0.01, d + 0.07)
        prima = volto(c + q * w, d - 0.08, q * math.pi / 2)            # la foglia che gira di fianco
        posa(SC, S, 0.0, z0 + 0.05 * H, 0.0, 0.10, 1, kz=0.36 * H)
        kit.frame[:] = prima
    kit.disc(SC, c, z1 - 0.045 * H, 0.05, d + 0.04, d + 0.10, 8)


def ghiera(c):
    """archivolto scolpito: due listelli e in mezzo il tralcio, la mensola a voluta in chiave."""
    r, R, n = RA, 1.565, 26
    prof = [(0.0, -0.05), (0.0, 0.070), (0.14, 0.082), (0.20, 0.050), (0.78, 0.050), (0.84, 0.092), (1.0, 0.092), (1.0, -0.05)]
    m, v = len(prof), []
    for k in range(n + 1):
        u = math.pi * k / n
        v += [kit.P(c + (r + (R - r) * t) * math.cos(u), ZI + (r + (R - r) * t) * math.sin(u), F0 + e) for t, e in prof]
    f = [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n) for k in range(m)]
    kit.add(SC, v, f + [list(range(m)), list(range(n * m, (n + 1) * m))[::-1]])
    q = 34
    for k in range(q):                                     # foglioline del tralcio, una su e una giù
        u = math.pi * (k + 0.5) / q
        if abs(u - math.pi / 2) < 0.10:
            continue
        ro, e = (r + R) / 2, 0.018 if k % 2 else -0.018
        cx, cz, a = c + (ro + e) * math.cos(u), ZI + (ro + e) * math.sin(u), u + (0.7 if k % 2 else -0.7)
        p = [(0.058, 0.0), (0.0, 0.030), (-0.058, 0.0), (0.0, -0.030)]
        g = [kit.P(cx + x * math.cos(a) - z * math.sin(a), cz + x * math.sin(a) + z * math.cos(a), F0 + 0.045) for x, z in p] + [kit.P(cx, cz, F0 + 0.088)]
        kit.add(SC, g, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
    lontana(SC, [(c + R * math.cos(math.pi * k / 12), ZI + R * math.sin(math.pi * k / 12)) for k in range(7)] + [(c + r * math.cos(math.pi * k / 12), ZI + r * math.sin(math.pi * k / 12)) for k in range(6, -1, -1)], 0, F0 + 0.085, False)
    lontana(SC, [(c + R * math.cos(math.pi * k / 12), ZI + R * math.sin(math.pi * k / 12)) for k in range(6, 13)] + [(c + r * math.cos(math.pi * k / 12), ZI + r * math.sin(math.pi * k / 12)) for k in range(12, 5, -1)], 0, F0 + 0.085, False)
    # mensola in chiave
    kit.wedge(SC, c - 0.095, c + 0.095, [(F0, 5.53), (F0 + 0.13, 5.55), (F0 + 0.17, 5.62), (F0 + 0.13, 5.71), (F0 + 0.17, 5.79), (F0 + 0.24, 5.84), (F0, 5.86)])
    for e in LAT:
        with (faccia((c + 0.095, F0 + 0.40), (c + 0.095, F0)) if e > 0 else faccia((c - 0.095, F0), (c - 0.095, F0 + 0.40))):
            chiocciola(SC, e * 0.03, 5.775, 0.075, -0.01, 0.016, e, 1.3, 0.26)
    lontana(SC, rett(c - 0.10, c + 0.10, 5.53, 5.86), F0, F0 + 0.19)


# ---- loggia ----------------------------------------------------------------------------------------------------------------------------------------------
def pianta_loggia(sp=0.0):
    """linea della trabeazione: gira dietro il pilastro d'angolo, risalta su ogni lesena."""
    pl = [(-W + 0.10, D0), (-W, D0), (-W, F0)]
    for x in LX:
        pl += [(x - LW - sp, F0), (x - LW - sp, 0.0), (x + LW + sp, 0.0), (x + LW + sp, F0)]
    return pl + [(W, F0), (W, D0), (W - 0.10, D0)]


def loggia(S):
    # muro degli archi
    b = [(-W + 0.27, ZI)]                                  # campi più chiari sopra le imposte, pilastri ocra sotto e agli angoli
    for c in ARCHI:
        b += [(c - RA * math.cos(math.pi * k / 18), ZI + RA * math.sin(math.pi * k / 18)) for k in range(19)]
    solido(OG, b + [(W - 0.27, ZI), (W - 0.27, 6.88), (-W + 0.27, 6.88)], [], DI, F0)
    for a, z in ((-W, ARCHI[0] - RA), (ARCHI[0] + RA, -RA), (RA, ARCHI[2] - RA), (ARCHI[2] + RA, W)):
        box(OC, a, z, FONDO, ZI, DI, F0)
    for s in LAT:
        box(OC, *ov(s * (W - 0.27), s * W), ZI, 6.88, D0, F0)
    for i, x in enumerate(LX):
        box(OC, x - LW, x + LW, FONDO, 6.60, F0 - 0.1, 0.0)
        capitello(S, x, 0.0, 5.13, 5.84, LW)
        lontana(SC, [(x - LW, 5.13), (x + LW, 5.13), (x + LW + 0.10, 5.84), (x - LW - 0.10, 5.84)], F0, 0.075)
        a = x - LW if i == 0 else ARCHI[i - 1] + RA
        z = x + LW if i == 3 else ARCHI[i] - RA
        a, z = (-W if i == 0 else a), (W if i == 3 else z)
        dietro_a, dietro_z = (D0 if i == 0 else DI), (D0 if i == 3 else DI)
        corsa(OC, [(a + 0.05, dietro_a), (a, dietro_a), (a, F0), (x - LW, F0), (x - LW, 0.0), (x + LW, 0.0), (x + LW, F0), (z, F0), (z, dietro_z), (z - 0.05, dietro_z)], BASE, -0.04)
        # imposte bianche: ai lati della lesena, girano dentro l'arco (o attorno all'angolo)
        if i == 0:
            corsa(BI, [(-W + 0.65, D0), (-W, D0), (-W, F0), (x - LW, F0)], IMP, -0.10)
        else:
            corsa(BI, [(a + 0.10, DI), (a, DI), (a, F0), (x - LW, F0)], IMP, -0.08)
        if i == 3:
            corsa(BI, [(x + LW, F0), (W, F0), (W, D0), (W - 0.65, D0)], IMP, -0.10)
        else:
            corsa(BI, [(x + LW, F0), (z, F0), (z, DI), (z - 0.10, DI)], IMP, -0.08)
    for c in ARCHI:
        ghiera(c)
    # trabeazione
    pl = pianta_loggia()
    corsa(CB, pl, [(0.0, 5.84), (0.022, 5.845), (0.022, 5.935), (0.038, 5.945), (0.038, 6.03), (0.052, 6.04), (0.062, 6.075), (0.095, 6.105), (0.10, 6.145), (0.118, 6.155), (0.118, 6.205), (0.0, 6.225)], -0.10)
    corsa(CB, pl, [(0.0, 6.48), (0.03, 6.485), (0.03, 6.525), (0.04, 6.53), (0.04, 6.685), (0.15, 6.69), (0.165, 6.71), (0.235, 6.715), (0.25, 6.74), (0.25, 6.80), (0.285, 6.815), (0.33, 6.86), (0.365, 6.90), (0.365, 6.925), (0.0, 6.99)], -0.12)
    for p, q in zip(pl[1:-1], pl[2:-1]):                   # dentelli
        ln = math.dist(p, q)
        if ln < 0.12:
            continue
        with faccia(p, q) as w:
            n = max(2, round((ln + 0.06) / 0.105))
            for k in range(n):
                x = -w - 0.02 + (2 * w + 0.04) * (k + 0.5) / n
                box(CB, x - 0.030, x + 0.030, 6.545, 6.692, 0.02, 0.135)
    for x0, x1, z in ((-W + 0.03, W - 0.03, 7.05),) + tuple((x - 0.42, x + 0.42, 7.11) for x in LX):      # copertina imbiancata
        box(BI, max(x0, -W + 0.0), min(x1, W), 6.90, z, -0.50, 0.10 if z > 7.08 else 0.02)
    # fianchi: l'arco laterale ha il profilo della volta; in fondo la lesena, davanti i conci a vista
    corn = [(0.0, 6.62), (0.03, 6.63), (0.03, 6.68), (0.06, 6.71), (0.11, 6.77), (0.135, 6.80), (0.135, 6.87), (0.0, 6.90)]
    for s in LAT:
        with fianco(s, XA1, DI, PF) as u:
            m, h = (DI + PF) / 2, (DI - PF) / 2
            t = [math.sin(math.pi / 2 * (1 - 2 * k / 18)) for k in range(19)]
            p = [(u(m + a * h), quota_volta(a)) for a in t] + [(u(PF), 6.88), (u(DI), 6.88)]
            solido(OF, p, [], XA0 - XA1, 0.0)
        g = lambda pl_: pl_ if s > 0 else specchio(pl_)
        x = lambda a, b_: ov(s * a, s * b_)
        box(OC, *x(XA1 - 0.05, W), FONDO, 6.70, D3, D2)
        box(LP, *x(5.26, 5.63), PV_ - 0.1, 3.90, D2, PF + 0.10)
        corsa(BI, g([(5.28, PF), (5.26, PF), (5.26, PF + 0.10), (5.63, PF + 0.10), (5.63, D2), (W, D2), (W, D3), (W - 0.05, D3)]), IMP, -0.06)
        corsa(OC, g([(5.63, D2), (W, D2), (W, D3), (W - 0.05, D3)]), BASE, -0.05)
        corsa(CB, g([(XA1, D2), (W, D2), (W, D3), (W - 0.05, D3)]), corn, -0.08)
        corsa(CB, g([(XA1, D0 - 0.03), (XA1, D2)]), [(0.0, 6.56), (0.05, 6.58), (0.05, 6.63), (0.10, 6.66), (0.19, 6.72), (0.25, 6.77), (0.29, 6.80), (0.29, 6.87), (0.0, 6.90)], -0.08)
    box(LA, -W + 0.12, W - 0.12, 6.70, 6.93, PF - 0.1, -0.30)          # terrazzo sopra le volte
    # pavimento, gradino e muretti
    box(PV, -5.5, 5.5, FONDO, PV_, PF - 0.2, DI + 0.10)
    box(PV, -RA - 0.02, RA + 0.02, FONDO, PV_, DI, F0 - 0.42)
    box(GR, -RA - 0.02, RA + 0.02, FONDO, PV_ / 2, DI, F0 + 0.02)
    for c in (ARCHI[0], ARCHI[2]):
        box(OC, c - RA - 0.02, c + RA + 0.02, FONDO, 0.27, DI, F0 - 0.05)
        box(PV, c - RA - 0.01, c + RA + 0.01, 0.265, PV_, DI, F0 - 0.03)
        cancello([(c - RA, F0 - 0.10), (c + RA, F0 - 0.10)], PV_)
    for s in LAT:
        box(OC, *ov(s * XA0, s * 5.70), FONDO, 0.27, D2, D0)
        box(PV, *ov(s * XA0, s * 5.73), 0.265, PV_, D2 + 0.01, D0)
        cancello([(s * 5.44, D0), (s * 5.44, PF + 0.10)], PV_)
        cancello([(s * (RA - 0.05), F0 - 0.12), (s * (RA - 0.12), F0 - 1.40)], PV_, mezzo=False)          # le ante di quello centrale, aperte
    volte()


def cancello(pq, z, mezzo=True):
    """cancellata di ferro con le punte a lancia, fra due punti della pianta."""
    p, q = pq
    with faccia(p, q) as w:
        for a in (0.05, 1.20, 2.37):
            box(FE, -w, w, z + a - 0.02, z + a + 0.02, -0.018, 0.018)
        n = max(4, round(2 * w / 0.138))
        for k in range(n + 1):
            x = -w + 2 * w * k / n
            grosso = k in (0, n) or (mezzo and k == n // 2)
            r = 0.026 if grosso else 0.0115
            x = min(max(x, -w + r), w - r)
            box(FE, x - r, x + r, z + 0.01, z + 2.42, -r, r)
            t = z + 2.42
            prisma(FE, [(x - 0.011, t), (x + 0.011, t), (x + 0.030, t + 0.045), (x, t + 0.135), (x - 0.030, t + 0.045)], -0.007, 0.007)
            for e in LAT:
                prisma(FE, [(x + e * 0.008, t - 0.015), (x + e * 0.042, t + 0.030), (x + e * 0.036, t - 0.012), (x + e * 0.008, t - 0.045)], -0.006, 0.006)
        for a in (0.05, 1.20, 2.37):                       # da lontano: una faccia per lato
            due_facce(FE, rett(-w, w, z + a - 0.03, z + a + 0.03), 0.02)
        for k in range(n // 2 + 1):
            x = -w + 2 * w * k / (n // 2)
            due_facce(FE, [(x - 0.022, z), (x + 0.022, z), (x + 0.022, z + 2.42), (x, z + 2.56), (x - 0.022, z + 2.42)], 0.015)


def due_facce(mat, pts, d):
    lontana(mat, pts, 0, d, False)
    lontana(mat, pts[::-1], 0, -d, False)


def quota_volta(t):
    """profilo della volta: imposta a t = ±1, colmo a 0, appena a punta."""
    t = min(1.0, abs(t))
    return ZI + 0.02 + 2.06 * (0.86 * math.sqrt(max(0.0, 1 - t ** 2.1)) + 0.14 * (1 - t))


def volte():
    """tre crociere fra la parete di fondo e il muro degli archi, divise da due archi trasversali."""
    d0, d1, zt, n = PF, DI, 6.66, 14
    dm, dh = (d0 + d1) / 2, (d1 - d0) / 2
    for x0, x1 in ((-XA0, -2.06), (-1.57, 1.57), (2.06, XA0)):
        c, h = (x0 + x1) / 2, (x1 - x0) / 2
        v, f = [], []
        g = lambda a, b, z: kit.P(c + a * h, z, dm + b * dh)
        t = [math.sin(math.pi / 2 * (-1 + 2 * k / n)) for k in range(n + 1)]
        for giro in range(4):
            r = lambda a, b: ((a, b), (b, -a), (-a, -b), (-b, a))[giro]
            for a, b in zip(t, t[1:]):
                o = len(v)
                v += [g(*r(a, abs(a)), quota_volta(a)), g(*r(b, abs(b)), quota_volta(b)), g(*r(b, 1), quota_volta(b)), g(*r(a, 1), quota_volta(a))]
                f.append([o, o + 1, o + 2, o + 3])
                o = len(v)
                v += [g(*r(a, 1), quota_volta(a)), g(*r(b, 1), quota_volta(b)), g(*r(b, 1), zt), g(*r(a, 1), zt)]
                f.append([o, o + 1, o + 2, o + 3])
        o = len(v)
        v += [g(*r_, zt) for r_ in ([(a, -1) for a in t] + [(1, a) for a in t[1:]] + [(-a, 1) for a in t[1:]] + [(-1, -a) for a in t[1:-1]])]
        f.append(list(range(o, len(v))))
        kit.add(VO, *scultura._salda(v, f))
    t = [math.sin(math.pi / 2 * (-1 + 2 * k / 16)) for k in range(17)]
    for s in LAT:
        with fianco(s, 2.07, d1, d0) as u:
            p = [(u(dm + a * dh), quota_volta(a) - 0.05) for a in t] + [(u(d1), zt), (u(d0), zt)]
            solido(VO, p, [], -0.51, 0.0)


# ---- parete di fondo della loggia ------------------------------------------------------------------------------------------------------------------------
PC = 0.03                                                  # l'asse del portale


def parete(S):
    d = PF
    nic = arco_vano(PC, 5.13, 5.62, 0.41, 10)
    fori = [(rett(PC - 0.80, PC + 0.80, PV_ + 0.10, 3.77), None), (nic, d - 0.34)] + [(rett(a, b, PV_ + 0.05, 2.64), None) for a, b in ((-4.25, -3.12), (3.14, 4.20))]
    solido(OI, rett(-XA1 + 0.02, XA1 - 0.02, FONDO, 6.70), fori, d - 0.50, d)
    porta(PC, 0.80, PV_ + 0.10, 3.77, d - 0.30, 2, LG)
    for a, b in ((-4.25, -3.12), (3.14, 4.20)):
        porta((a + b) / 2, (b - a) / 2, PV_ + 0.05, 2.64, d - 0.26, 2, LG)
        box(PT, a - 0.02, b + 0.02, PV_ - 0.05, PV_ + 0.06, d - 0.30, d + 0.10)
        porta_piccola(a, b, d)
    # lesene di conci sotto le imposte
    for a, b in ((-2.10, -1.55), (1.57, 2.12)):
        box(LP, a, b, PV_, 3.90, d - 0.1, d + 0.10)
        corsa(BI, [(a + 0.02, d - 0.02), (a, d - 0.0), (a, d + 0.10), (b, d + 0.10), (b, d)], IMP, -0.05)
    box(PT, PC - 0.82, PC + 0.82, PV_ - 0.05, PV_ + 0.105, d - 0.32, d + 0.14)
    for e in LAT:
        box(PT, *ov(PC + e * 0.755, PC + e * 0.82), PV_ + 0.10, 3.80, d - 0.31, d + 0.05)
    box(PT, PC - 0.80, PC + 0.80, 3.715, 3.80, d - 0.31, d + 0.05)
    portale(S, d)
    madonnina(S, d)
    # acquasantiera a destra del portale
    x, e = 1.78, d + 0.36
    box(LP, x - 0.27, x + 0.27, PV_, 0.78, d, e + 0.12)
    box(PT, x - 0.33, x + 0.33, 0.78, 1.18, d, e + 0.18)
    box(PT, x - 0.36, x + 0.36, 1.12, 1.20, d, e + 0.21)


def porta_piccola(a, b, d):
    """mostra consumata delle porte delle navatelle: stipiti a fasce, architrave, cornice rosicchiata."""
    rnd = random.Random(int(a * 100))
    c = (a + b) / 2
    for e in LAT:
        x = a if e < 0 else b
        box(PT, *ov(x, x + e * 0.29), PV_, 2.92, d - 0.02, d + 0.065)
        box(PT, *ov(x, x + e * 0.10), PV_, 2.70, d - 0.02, d + 0.095)
        box(PT, *ov(x + e * 0.22, x + e * 0.31), PV_, 2.92, d - 0.02, d + 0.10)
    box(PT, a - 0.29, b + 0.29, 2.64, 2.92, d - 0.02, d + 0.075)
    box(PT, a - 0.10, b + 0.10, 2.64, 2.74, d - 0.02, d + 0.10)
    box(PT, a - 0.31, b + 0.31, 2.92, 3.07, d - 0.02, d + 0.07)
    x0, x1 = a - 0.55, b + 0.60
    n = 11
    orlo = [(x0 + (x1 - x0) * k / n, 3.265 + rnd.uniform(-0.045, 0.025)) for k in range(n + 1)]
    prisma(PT, [(x0 + 0.03, 3.13), (x1 - 0.03, 3.13)] + orlo[::-1], d - 0.02, d + 0.24)
    prisma(PT, [(x0 + 0.17, 3.05), (x1 - 0.17, 3.05), (x1 - 0.10, 3.14), (x0 + 0.10, 3.14)], d - 0.02, d + 0.15)
    for e in LAT:
        chiocciola(PR, c + e * (b - a) * 0.36, 2.83, 0.075, d + 0.06, d + 0.10, e, 1.2, 0.28)


def portale(S, d):
    """portale di pietra scura del Seicento: stipiti a formelle, fregio con gli ornati, timpano spezzato col cartiglio."""
    c = PC
    for e in LAT:
        x = lambda a, b: ov(c + e * a, c + e * b)
        box(PT, *x(0.80, 1.29), PV_, 3.84, d - 0.02, d + 0.10)
        box(PT, *x(0.80, 0.90), PV_, 3.84, d - 0.02, d + 0.135)
        box(PT, *x(1.20, 1.31), PV_, 3.84, d - 0.02, d + 0.15)
        box(PT, *x(0.78, 1.34), PV_, 0.62, d - 0.02, d + 0.17)
        for k in range(9):                                 # formelle lungo lo stipite, una lunga e una corta
            z = 0.74 + 0.335 * k
            h = 0.20 if k % 2 else 0.27
            a, b = x(0.955, 1.145)
            anello(PR, rett(a + 0.035, b - 0.035, z + 0.03, z + h - 0.03), rett(a, b, z, z + h), [(0, d + 0.09), (0, d + 0.128), (1, d + 0.128), (1, d + 0.09)])
        a, b = x(0.93, 1.17)                               # mensola sotto l'architrave
        box(PT, a, b, 3.50, 3.80, d, d + 0.16)
        chiocciola(PR, c + e * 1.05, 3.69, 0.095, d + 0.15, d + 0.19, e, 1.5, 0.26)
    # architrave a listelli intrecciati
    box(PT, c - 1.31, c + 1.31, 3.77, 4.03, d - 0.02, d + 0.12)
    box(PT, c - 1.31, c + 1.31, 3.77, 3.82, d - 0.02, d + 0.15)
    box(PT, c - 1.33, c + 1.33, 4.00, 4.06, d - 0.02, d + 0.175)
    for k in range(9):
        x = c - 0.92 + 0.23 * k
        anello(PR, rett(x - 0.052, x + 0.052, 3.885, 3.94), rett(x - 0.092, x + 0.092, 3.85, 3.975), [(0, d + 0.11), (0, d + 0.148), (1, d + 0.148), (1, d + 0.11)])
    # fregio: tre quadri fioriti e due pannelli col bordo ad arco
    box(PT, c - 1.31, c + 1.31, 4.04, 4.47, d - 0.02, d + 0.09)
    for x in (-1.10, 0.0, 1.10):
        w = 0.20 if x else 0.17
        anello(PR, rett(c + x - w + 0.04, c + x + w - 0.04, 4.10, 4.42), rett(c + x - w, c + x + w, 4.06, 4.46), [(0, d + 0.08), (0, d + 0.135), (1, d + 0.135), (1, d + 0.08)])
        for k in range(8):
            t = math.pi / 4 * k + 0.2
            r = 0.095 if k % 2 else 0.115
            kit.ball(PR, c + x + r * math.cos(t) * 0.92, 4.26 + r * math.sin(t), d + 0.095, 0.040, seg=6)
        kit.ball(PR, c + x, 4.26, d + 0.10, 0.050, seg=6)
    for e in LAT:
        a, b = ov(c + e * 0.21, c + e * 0.87)
        anello(PR, rett(a + 0.03, b - 0.03, 4.09, 4.43), rett(a, b, 4.06, 4.46), [(0, d + 0.08), (0, d + 0.125), (1, d + 0.125), (1, d + 0.08)])
        m = (a + b) / 2
        anello(PR, [(m + 0.225 * math.cos(t), 4.26 + 0.125 * math.sin(t)) for t in (2 * math.pi * k / 16 for k in range(16))], [(m + 0.265 * math.cos(t), 4.26 + 0.155 * math.sin(t)) for t in (2 * math.pi * k / 16 for k in range(16))],
               [(0, d + 0.08), (0, d + 0.115), (1, d + 0.115), (1, d + 0.08)])
        for q in LAT:
            chiocciola(PR, m + q * 0.27, 4.26, 0.075, d + 0.085, d + 0.125, q, 1.2, 0.30)
            for g in LAT:
                kit.ball(PR, m + q * 0.225, 4.26 + g * 0.125, d + 0.095, 0.034, seg=6)
    pl = [(c - 1.33, d), (c - 1.33, d + 0.10), (c + 1.33, d + 0.10), (c + 1.33, d)]
    corsa(PT, pl, [(0.0, 4.45), (0.03, 4.47), (0.03, 4.52), (0.07, 4.55), (0.10, 4.585), (0.23, 4.60), (0.23, 4.69), (0.27, 4.70), (0.27, 4.735), (0.0, 4.77)], -0.10)
    # timpano spezzato: i due spioventi, poi il cartiglio che regge la statua
    for e in LAT:
        X = lambda a: c + e * a
        prisma(PT, [(X(1.60), 4.70), (X(1.60), 4.83), (X(0.52), 5.27), (X(0.45), 5.20), (X(0.45), 5.10)], d - 0.02, d + 0.36)
        prisma(PT, [(X(1.50), 4.70), (X(1.42), 4.72), (X(0.52), 5.09), (X(0.45), 5.02), (X(0.45), 4.95), (X(1.10), 4.70)], d - 0.02, d + 0.22)
    prisma(PT, [(c - 1.45, 4.70), (c + 1.45, 4.70), (c + 0.46, 5.12), (c - 0.46, 5.12)], d - 0.02, d + 0.05)
    cart = [(-0.70, 4.72), (0.70, 4.72), (0.71, 4.80), (0.60, 4.90), (0.44, 4.95), (0.41, 5.06), (0.38, 5.13), (-0.38, 5.13), (-0.41, 5.06), (-0.44, 4.95), (-0.60, 4.90), (-0.71, 4.80)]
    prisma(PT, [(c + x, z) for x, z in cart], d - 0.02, d + 0.20)
    prisma(PT, [(c - 0.44, 5.07), (c + 0.44, 5.07), (c + 0.44, 5.14), (c - 0.44, 5.14)], d - 0.02, d + 0.27)
    for e in LAT:                                          # le due ali del cartiglio, a voluta
        nastro(PR, [(c + e * x, z) for x, z in curva([(0.12, 4.78), (0.25, 4.92), (0.42, 4.90), (0.58, 4.82), (0.68, 4.76)], 3)], [0.05 + 0.075 * math.sin(math.pi * k / 12) for k in range(13)], d + 0.19, d + 0.245)
        chiocciola(PR, c + e * 0.63, 4.80, 0.06, d + 0.19, d + 0.25, e, 1.2, 0.30)
    posa(PR, S["testina"], c, 4.80, d + 0.19, 0.95)


def madonnina(S, d):
    """gruppetto della Madonna col Bambino in piedi, dentro la nicchia sopra il portale."""
    lathe(PT, PC - 0.02, d - 0.03, 5.14, [(0.0, 0.23), (0.03, 0.22)], seg=10, squash=0.55)
    posa(ST, S["madonnina"], PC - 0.07, 5.165, d - 0.04, 0.275)
    posa(ST, S["bimbo"], PC + 0.12, 5.165, d + 0.0, 0.275)


def santo(S):
    """figura di pietra scura, col manto, sul suo dado nella prima campata a est."""
    x, d = -3.63, -2.62
    box(ST, x - 0.40, x + 0.40, PV_, 0.46, d - 0.34, d + 0.34)
    box(ST, x - 0.34, x + 0.34, 0.46, 0.80, d - 0.29, d + 0.29)
    posa(ST, S["santo"], x, 0.80, d, 1.02)


def arredi():
    # targhe di maiolica sulle lesene, scritte illeggibili come da lontano
    for q, x in enumerate((-1.78, 1.79)):
        box(MA, x - 0.20, x + 0.20, 1.66, 2.05, -0.02, 0.022)
        anello(BL, rett(x - 0.178, x + 0.178, 1.682, 2.028), rett(x - 0.20, x + 0.20, 1.66, 2.05), [(0, 0.01), (0, 0.028), (1, 0.028), (1, 0.01)])
        rnd = random.Random(q)
        for r in range(6):
            z, a = 1.975 - 0.050 * r, x - 0.15 + 0.02 * rnd.random()
            while a < x + 0.12:
                b = min(x + 0.15, a + rnd.uniform(0.04, 0.10))
                box(BL, a, b, z - 0.011, z + 0.011, 0.018, 0.0245)
                a = b + 0.018
    # palo col cartello marrone del monumento, davanti alla lesena ovest
    x, d = 4.88, 0.42
    kit.cyl(FE, x, d, -0.02, 2.62, 0.024, seg=6)
    kit.cyl(FE, x, d, 0.0, 0.03, 0.07, seg=8)
    box(TG, x - 0.17, x + 0.17, 2.10, 2.62, d + 0.020, d + 0.045)
    anello(BI, rett(x - 0.152, x + 0.152, 2.118, 2.602), rett(x - 0.165, x + 0.165, 2.105, 2.615), [(0, d + 0.04), (0, d + 0.049), (1, d + 0.049), (1, d + 0.04)])
    box(BI, x - 0.09, x + 0.09, 2.38, 2.56, d + 0.04, d + 0.05)          # il simbolo della chiesa
    prisma(TG, [(x - 0.055, 2.395), (x + 0.055, 2.395), (x + 0.055, 2.46), (x, 2.50), (x - 0.055, 2.46)], d + 0.045, d + 0.054)
    box(TG, x - 0.006, x + 0.006, 2.50, 2.545, d + 0.045, d + 0.054)
    box(TG, x - 0.022, x + 0.022, 2.518, 2.53, d + 0.045, d + 0.054)
    for z, w in ((2.31, 0.12), (2.25, 0.10), (2.19, 0.115)):
        box(BI, x - w, x + w, z - 0.012, z + 0.012, d + 0.04, d + 0.049)
    lontana(TG, rett(x - 0.17, x + 0.17, 2.10, 2.62), d, d + 0.045)
    lontana(FE, rett(x - 0.03, x + 0.03, 0.0, 2.10), 0, d + 0.02, False)


# ---- navata ----------------------------------------------------------------------------------------------------------------------------------------------
GO = 0.507                                                 # pendenza del timpano
FIN_O, FIN_E = ((-6.70, -7.80, 10.18), (-10.60, -11.75, 10.18), (-14.50, -15.60, 10.18), (-20.40, -21.30, 10.05)), ((-6.90, -8.10, 10.20), (-11.10, -12.30, 10.20), (-15.30, -16.50, 10.20))


def rampante(mat, z0, z1, sp, X, d0, d1):
    """strato della cornice del timpano: fascia a due spioventi fra z0 e z1 sotto la linea più alta, larga ±X."""
    q = lambda x, z: 14.34 - GO * abs(x) - z
    p = [(-X, q(X, z1)), (0.0, q(0, z1)), (X, q(X, z1)), (X, q(X, z0)), (0.0, q(0, z0)), (-X, q(X, z0))]
    solido(mat, p, [], d0, d1)


def navata():
    d = PF
    fin = rett(-0.74, 0.74, 7.30, 9.77)
    solido(OG, [(-NX, 6.85), (NX, 6.85), (NX, 12.40), (0.0, 13.95), (-NX, 12.40)], [(fin, None)], d - 0.55, d)
    # finestra: mostra coi listelli intrecciati, davanzale, vetro scuro con la croce
    anello(CB, fin, rett(-0.93, 0.93, 7.10, 10.09), [(0, d - 0.02), (0, d + 0.055), (0.16, d + 0.055), (0.22, d + 0.035), (0.80, d + 0.035), (0.86, d + 0.075), (1, d + 0.075), (1, d - 0.02)])
    for k in range(7):
        x = -0.63 + 0.21 * k
        box(CB, x - 0.075, x + 0.075, 9.875, 9.975, d + 0.02, d + 0.062)
    for e in LAT:
        for k in range(11):
            z = 7.42 + 0.225 * k
            box(CB, *ov(e * 0.785, e * 0.885), z - 0.080, z + 0.080, d + 0.02, d + 0.062)
    anello(FI, rett(-0.66, 0.66, 7.36, 9.60), rett(-0.74, 0.74, 7.28, 9.77), [(0, d - 0.50), (0, d - 0.40), (1, d - 0.40), (1, d - 0.50)])
    box(VT, -0.70, 0.70, 7.30, 9.65, d - 0.50, d - 0.455)
    for r in (rett(-0.035, 0.035, 7.36, 9.60), rett(-0.66, 0.66, 8.70, 8.77)):
        prisma(FE, r, d - 0.46, d - 0.435)
    kit.disc(SP, 0.0, 8.735, 0.075, d - 0.45, d - 0.425, 12)
    # lesene bianche, imposte, fascia
    for e in LAT:
        box(CB, *ov(e * 2.45, e * 2.97), 6.90, 11.26, d - 0.05, d + 0.12)
        p = [(2.45, d), (2.45, d + 0.12), (2.97, d + 0.12), (2.97, d - 0.02)]
        corsa(CB, p if e > 0 else specchio(p), [(0.0, 11.20), (0.02, 11.21), (0.02, 11.27), (0.05, 11.30), (0.09, 11.35), (0.09, 11.40), (0.115, 11.415), (0.115, 11.485), (0.0, 11.51)], -0.08)
        box(CB, *ov(e * 2.97, e * (NX + 0.012)), 11.26, 11.48, d - 0.55, d + 0.02)
    box(CB, -2.45, 2.45, 11.27, 11.48, d - 0.05, d + 0.045)
    box(CB, -2.45, 2.45, 11.42, 11.48, d - 0.05, d + 0.075)
    # timpano: campo ocra incorniciato dalla fascia chiara
    campo = [(-2.45, 11.55), (2.45, 11.55), (2.45, 12.04), (0.0, 13.36), (-2.45, 12.04)]
    solido(CB, [(-2.97, 11.47), (2.97, 11.47), (2.97, 12.56), (0.0, 14.05), (-2.97, 12.56)], [(campo, None)], d - 0.05, d + 0.12)
    for z0, z1, sp in ((0.30, 0.46, 0.17), (0.245, 0.31, 0.22), (0.16, 0.25, 0.34), (0.075, 0.165, 0.38), (0.0, 0.08, 0.42)):
        rampante(CB, z0, z1, sp, NX + sp, d - 0.52, d + sp)
    # medaglione affrescato e i due triangoli di cornice
    kit.disc(FA, 0.0, 12.34, 0.46, d - 0.05, d + 0.02, 32)
    anello(CB, tondo(0.0, 12.34, 0.44, 36), tondo(0.0, 12.34, 0.655, 36), [(0, d - 0.03), (0, d + 0.055), (0.22, d + 0.055), (0.32, d + 0.03), (0.60, d + 0.03), (0.72, d + 0.10), (0.92, d + 0.10), (1, d + 0.07), (1, d - 0.03)])
    for e in LAT:
        f = [(e * 2.21, 11.70), (e * 0.885, 12.61), (e * 0.66, 11.70)]
        g = [(e * 1.72, 11.80), (e * 0.96, 12.33), (e * 0.83, 11.80)]
        anello(CB, g, f, [(0, d - 0.02), (0, d + 0.035), (0.30, d + 0.035), (0.42, d + 0.075), (1, d + 0.075), (1, d - 0.02)])
    # croce
    m = d - 0.25
    box(CB, -0.13, 0.13, 14.10, 14.50, m - 0.13, m + 0.13)
    for r in (rett(-0.050, 0.050, 14.48, 15.55), rett(-0.30, 0.30, 15.10, 15.20)):
        x0, z0 = r[0]
        x1, z1 = r[2]
        box(CR, x0, x1, z0, z1, m - 0.05, m + 0.05)
    # muri lunghi con le finestre strombate
    for s, fin in ((1, FIN_O), (-1, FIN_E)):
        fine = NF if s > 0 else TD0
        with fianco(s, NX, d - 0.3, fine) as u:
            fori = []
            for a, b, z in fin:
                x0, x1 = ov(u(a), u(b))
                v = ribassato(x0, x1, 8.35, z - 0.36, z, 8)
                fori.append((v, None))
                m = (x0 + x1) / 2
                solido(OC, rett(x0 - 0.2, x1 + 0.2, 8.1, 10.5), [(ribassato(x0 + 0.004, x1 - 0.004, 8.36, z - 0.364, z - 0.004, 8), None)], -0.50, -0.03)
                box(OC, x0 - 0.1, x1 + 0.1, 8.2, 10.4, -0.62, -0.50)
                box(VT, m - 0.30, m + 0.30, 8.62, 9.72, -0.51, -0.485)
                anello(FI, rett(m - 0.28, m + 0.28, 8.64, 9.70), rett(m - 0.34, m + 0.34, 8.58, 9.76), [(0, -0.50), (0, -0.46), (1, -0.46), (1, -0.50)])
                box(FI, m - 0.015, m + 0.015, 8.6, 9.72, -0.49, -0.465)
            w0, w1 = ov(u(d - 0.3), u(fine))
            solido(OF, rett(w0, w1, 6.85, 12.02), fori, -0.035, 0.0)
        g = lambda pl_: pl_ if s > 0 else specchio(pl_)
        corsa(OF, g([(NX, d - 0.50), (NX, NF)]), [(0.0, 11.70), (0.05, 11.72), (0.09, 11.78), (0.24, 11.86), (0.27, 11.88), (0.27, 11.97), (0.0, 12.0)], -0.15)
        corsa(LA, g([(NX, d - 0.50), (NX, NF)]), [(0.33, 11.965), (0.355, 11.99), (0.355, 12.035), (0.0, 12.18)], -0.2)
    box(OF, NX - 0.05, NX + 0.60, 6.9, 10.95, -18.80, -17.20)          # contrafforte a ovest
    prisma(LA, [(NX - 0.05, 10.93), (NX + 0.64, 10.93), (NX + 0.64, 11.0), (NX - 0.05, 11.22)], -18.84, -17.16)
    box(OF, NX - 0.35, NX, FONDO, 6.90, NF, -19.0)                     # la navata scende fino a terra dietro le navatelle
    box(OF, -NX, -NX + 0.35, 4.0, 12.02, NF, TD0 + 0.1)
    solido(OF, [(-NX, FONDO), (NX, FONDO), (NX, 12.02), (0.0, 13.5), (-NX, 12.02)], [], NF, NF + 0.45)
    prisma(LA, [(-NX - 0.35, 12.02), (0.0, 13.66), (NX + 0.35, 12.02), (NX + 0.35, 11.97), (0.0, 13.45), (-NX - 0.35, 11.97)], NF - 0.12, NF + 0.1)
    for s in LAT:                                          # falde di chianche
        v = [kit.P(s * (NX + 0.34), 12.03, a) for a in (d - 0.50, NF - 0.05)] + [kit.P(0.0, 13.66, a) for a in (NF - 0.05, d - 0.50)]
        w = [kit.P(s * (NX + 0.34), 11.93, a) for a in (d - 0.50, NF - 0.05)] + [kit.P(0.0, 13.40, a) for a in (NF - 0.05, d - 0.50)]
        kit.add(LA, v + w, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    box(LA, -0.16, 0.16, 13.56, 13.74, NF, d - 0.5)


def navatelle():
    d = PF - 0.3
    # ovest: muro liscio fino alla sacrestia e oltre
    with fianco(1, W - 0.06, d, -19.30) as u:
        w0, w1 = u(d), u(-19.30)
        solido(OF, rett(w0, w1, FONDO, 7.02), [(rett(u(-6.57), u(-7.49), 0.32, 2.40), None)], -0.45, 0.0)
        porta((u(-6.57) + u(-7.49)) / 2, 0.46, 0.32, 2.40, -0.34, 1)
        box(PV, u(-6.45), u(-7.61), FONDO, 0.30, -0.40, 0.16)
        # pluviale marrone con l'imbuto
        x = u(-5.28)
        lathe(PL, x, 0.10, 0.0, [(6.12, 0.05), (6.20, 0.055), (6.42, 0.13), (6.46, 0.135), (6.46, 0.10)], seg=8)
        tube(PL, (x, 6.15, 0.10), (x, 0.32, 0.10), 0.048, seg=6)
        tube(PL, (x, 0.34, 0.10), (x + 0.05, 0.10, 0.20), 0.048, seg=6)
        for z in (5.4, 3.7, 2.25):
            box(PL, x - 0.07, x + 0.07, z - 0.02, z + 0.02, 0.0, 0.15)
        lontana(PL, rett(x - 0.06, x + 0.06, 0.1, 6.35), 0, 0.14, False)
    # est: gronda dritta, poi il muretto che sale e il blocco più alto
    with fianco(-1, W - 0.06, d, -12.0) as u:
        w0, w1 = ov(u(d), u(-12.0))
        p = [(u(-12.0), FONDO), (u(d), FONDO), (u(d), 7.02), (u(-9.35), 7.02), (u(-10.15), 8.05), (u(-12.0), 8.05)]
        po = ov(u(-6.90), u(-7.93))
        solido(OF, p, [(rett(*po, 0.33, 2.40), None)], -0.45, 0.0)
        porta(sum(po) / 2, 0.515, 0.33, 2.40, -0.36, 1)
        box(PV, po[0] - 0.02, po[1] + 0.10, 0.26, 0.335, -0.40, 0.04)
        box(OC, u(-8.05), po[1] + 0.12, FONDO, 0.265, -0.40, 0.02)
        box(OC, u(-8.05), po[1] + 0.25, FONDO, 0.10, -0.10, 0.30)
        box(PV, u(-8.05), po[1] + 0.27, 0.10, 0.145, -0.10, 0.32)
    x0 = -W
    box(OF, x0 + 0.02, -NX, FONDO, 8.03, -16.0, -10.17)
    box(LA, x0 - 0.05, -NX, 8.02, 8.10, -16.05, -10.12)
    kit.add(LA, [kit.P(x, z, e) for x in (x0 - 0.04, x0 + 0.42) for e, z in ((-9.33, 7.02), (-10.17, 8.09), (-10.17, 7.95), (-9.45, 7.0))], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    # falde basse contro la navata, coperte di chianche
    for s, fine in ((1, -19.30), (-1, -10.2)):
        prisma_d = [(s * (W + 0.05), 6.99), (s * (W + 0.05), 7.06), (s * NX, 8.24), (s * NX, 6.85)]
        prisma(LA, prisma_d, fine, PF)
    box(OF, NX - 0.3, W, FONDO, 7.02, -19.32, -19.0)


# ---- campanile -------------------------------------------------------------------------------------------------------------------------------------------
def campanile():
    x0, x1, d0, d1 = TX0, TX1, TD0, TD1
    c, m = (x0 + x1) / 2, (d0 + d1) / 2
    giro = lambda e: [(x0 - e, m), (x0 - e, d1 + e), (x1 + e, d1 + e), (x1 + e, d0 - e), (x0 - e, d0 - e), (x0 - e, m)]
    box(CA, x0, x1, 4.0, 12.92, d0, d1)
    corsa(CC, giro(0.0), [(0.0, 12.24), (0.04, 12.27), (0.04, 12.33), (0.0, 12.36)], -0.1)
    corsa(CC, giro(0.0), [(0.0, 12.58), (0.05, 12.62), (0.08, 12.70), (0.20, 12.76), (0.24, 12.80), (0.24, 12.88), (0.0, 12.95)], -0.1)
    box(CA, x0 + 0.5, x1 - 0.5, 15.0, 16.9, d0 + 0.5, d1 - 0.5)
    box(CA, x0 + 0.1, x1 - 0.1, 15.1, 15.30, d0 + 0.1, d1 - 0.1)
    for k in range(4):
        prima = volto(c, m, k * math.pi / 2)
        w = 1.22
        e = w                                              # la faccia sta a mezzo lato dal centro
        p2 = volto(0.0, e, 0.0)
        v = arco_vano(0.0, 13.08, 14.36, 0.36, 12)
        solido(CA, rett(-w + 0.02, w - 0.02, 12.9, 15.95), [(v, None)], -0.42, -0.07)
        for q in LAT:
            box(CA, *ov(q * 0.72, q * w), 12.9, 15.30, -0.25, 0.0)
            box(CC, *ov(q * 0.70, q * (w + 0.03)), 12.9, 13.14, -0.25, 0.035)
            a, b = ov(q * 0.72, q * w)
            corsa(CC, [(a, -0.10), (a, 0.0), (b, 0.0), (b, -0.03)], [(0.0, 15.24), (0.03, 15.26), (0.03, 15.32), (0.01, 15.34), (0.01, 15.44), (0.05, 15.50), (0.085, 15.56), (0.085, 15.66), (0.0, 15.70)], -0.08)
            a, b = ov(q * 0.36, q * 0.70)
            corsa(CC, [(a, -0.16), (a, -0.07), (b, -0.07)], [(0.0, 14.18), (0.03, 14.21), (0.05, 14.28), (0.05, 14.34), (0.0, 14.37)], -0.05)
        n = 9                                              # ghiera a conci
        for i in range(n):
            t0, t1 = math.pi * (i + 0.04) / n, math.pi * (i + 0.96) / n
            R = 0.60 if i != n // 2 else 0.68
            prisma(CC, [(a * math.cos(t), 14.36 + a * math.sin(t)) for a, t in ((0.36, t0), (R, t0), (R, t1), (0.36, t1))], -0.12, -0.02 if i != n // 2 else 0.03)
        box(CC, -0.46, 0.46, 12.98, 13.09, -0.40, 0.02)
        kit.frame[:] = p2
        kit.frame[:] = prima
    corsa(CC, giro(0.0), [(0.0, 15.68), (0.02, 15.70), (0.02, 15.92), (0.05, 15.95), (0.08, 16.02), (0.10, 16.10), (0.24, 16.17), (0.34, 16.22), (0.36, 16.27), (0.36, 16.38), (0.42, 16.46), (0.45, 16.54), (0.45, 16.62), (0.0, 16.72)], -0.4)
    s = 0.30                                               # attico con gli spigoli smussati
    ott = lambda e: [(x0 - e, d0 + s - e), (x0 - e, d1 - s + e), (x0 + s - e, d1 + e), (x1 - s + e, d1 + e), (x1 + e, d1 - s + e), (x1 + e, d0 + s - e), (x1 - s + e, d0 - e), (x0 + s - e, d0 - e)][::-1]
    lastra(CA, ott(-0.02), 16.6, 17.08)
    lastra(CC, ott(0.05), 17.05, 17.15)
    # campana nel vano davanti
    for x, d, k in ((c, d1 - 0.38, 0.62), (c, d0 + 0.40, 0.55)):
        lathe(BZ, x, d, 13.42, [(0.0, 0.50 * k), (0.05, 0.51 * k), (0.12, 0.42 * k), (0.42, 0.31 * k), (0.66, 0.28 * k), (0.76, 0.18 * k), (0.82, 0.03)], seg=14)
        lathe(FE, x, d, 13.30, [(0.0, 0.03), (0.06, 0.055), (0.13, 0.02)], seg=6)
        box(FE, x - 0.42, x + 0.42, 14.26, 14.34, d - 0.05, d + 0.05)
        box(FE, x - 0.05, x + 0.05, 14.15, 14.30, d - 0.05, d + 0.05)
    box(BU, x0 + 0.45, x1 - 0.45, 12.92, 13.0, d0 + 0.45, d1 - 0.45)


# ---- case bianche attorno --------------------------------------------------------------------------------------------------------------------------------
def ringhiera(p, q, z, h=0.72, passo=0.16, mat=RB):
    ln = math.dist(p, q)
    n = max(2, round(ln / passo))
    with faccia(p, q) as w:
        for a in (0.05, h):
            box(mat, -w, w, z + a - 0.014, z + a + 0.014, -0.014, 0.014)
        for k in range(n + 1):
            x = -w + 2 * w * k / n
            box(mat, x - 0.009, x + 0.009, z, z + h, -0.009, 0.009)
        for a in (0.05, h):
            lontana(mat, rett(-w, w, z + a - 0.03, z + a + 0.03), 0, 0.0, False)
        for k in range(n // 3 + 1):
            x = -w + 2 * w * k / max(1, n // 3)
            lontana(mat, rett(x - 0.02, x + 0.02, z, z + h), 0, 0.0, False)


def finestrella(c, w, z0, z1, grata=False, mat=LG):
    box(BU, c - w, c + w, z0, z1, -0.02, 0.004)
    anello(BC, rett(c - w, c + w, z0, z1), rett(c - w - 0.05, c + w + 0.05, z0 - 0.05, z1 + 0.05), [(0, 0.0), (0, 0.022), (1, 0.022), (1, 0.0)])
    if grata:
        n = max(3, round(2 * w / 0.075))
        for k in range(n + 1):
            x = c - w + 2 * w * k / n
            box(RB, x - 0.007, x + 0.007, z0, z1, 0.0, 0.03)
        for z in (z0 + 0.02, (z0 + z1) / 2, z1 - 0.02):
            box(RB, c - w, c + w, z - 0.007, z + 0.007, 0.0, 0.032)
    elif mat:
        lontana(mat, rett(c - w + 0.02, c + w - 0.02, z0 + 0.02, z1 - 0.02), 0, 0.03, False)
        box(mat, c - w + 0.02, c + w - 0.02, z0 + 0.02, z1 - 0.02, 0.0, 0.012)


def casa_est():
    """le case addossate a est: piano terra con la porta sul sagrato, terrazza con la ringhiera, secondo volume col torrino."""
    a, b, d0, d1 = -9.20, -W, -8.05, -28.20
    # corpo basso
    lastra(BC, [(a, d0), (b, d0), (b, -16.0), (-NX, -16.0), (-NX, -23.0), (-4.9, -23.0), (-4.9, d1), (-9.55, d1)], FONDO, 4.96)
    lastra(LA, [(a + 0.12, d0 - 0.12), (b, d0 - 0.12), (b, -12.0), (a + 0.05, -12.0)], 4.94, 5.0)
    with faccia((a, d0), (b, d0)) as w:
        k = (a + b) / 2
        x0, x1 = -7.50 - k, -6.62 - k
        box(BU, x0, x1, 0.06, 2.06, -0.02, 0.003)
        porta((x0 + x1) / 2, (x1 - x0) / 2 - 0.02, 0.06, 2.04, 0.012, 1)
        box(PV, x0 - 0.10, x1 + 0.10, FONDO, 0.06, -0.05, 0.16)
        box(MA, -6.56 - k, -6.24 - k, 2.19, 2.34, 0.0, 0.015)          # numero civico
        anello(BU, rett(-6.545 - k, -6.255 - k, 2.205, 2.325), rett(-6.56 - k, -6.24 - k, 2.19, 2.34), [(0, 0.012), (0, 0.018), (1, 0.018), (1, 0.012)])
        box(BU, -6.36 - k, -6.32 - k, 2.225, 2.305, 0.01, 0.019)
        x = -7.62 - k                                      # pluviale grigio azzurro accanto alla porta
        tube(RB, (x, 4.90, 0.06), (x, 0.15, 0.06), 0.04, seg=6)
        box(BC, -w, w, 4.96, 5.02, -0.25, 0.02)
    ringhiera((a + 0.06, d0 - 0.06), (b - 0.02, d0 - 0.06), 5.0, 0.62)
    ringhiera((a + 0.06, -12.0), (a + 0.06, d0 - 0.06), 5.0, 0.62)
    # secondo volume arretrato
    lastra(BC, [(-9.24, -12.0), (b, -12.0), (b, -16.0), (-NX, -16.0), (-NX, -17.0), (-9.32, -17.0)], 4.9, 7.72)
    box(BC, -9.21, -7.88, 7.70, 8.20, -17.0, -12.02)
    box(LA, -7.88, -3.3, 7.70, 7.77, -17.0, -12.0)
    box(BC, -8.84, -7.40, 7.70, 9.0, -15.2, -12.65)
    box(LA, -8.90, -7.34, 8.99, 9.07, -15.26, -12.59)
    box(BC, -7.62, -7.32, 7.70, 8.60, -14.4, -12.62)
    ringhiera((-7.32, -12.08), (b + 0.3, -12.08), 7.76, 0.72)
    with faccia((-9.24, -12.0), (b, -12.0)) as w:
        box(SP, 0.9, 1.12, 5.9, 6.1, 0.0, 0.012)
    # pianta grassa e rampicante sulla terrazza, contro il muro ocra
    rnd = random.Random(5)
    for k in range(46):
        x, z, d = b - 0.10 - rnd.random() * 0.28, 5.05 + rnd.random() ** 1.3 * 0.95, -9.2 + rnd.uniform(-0.34, 0.34)
        r, t = rnd.uniform(0.06, 0.11), rnd.uniform(0, 3.14)
        p = [kit.P(x + r * math.cos(t), z, d + r * math.sin(t)), kit.P(x, z + r * 0.7, d), kit.P(x - r * math.cos(t), z + 0.03, d - r * math.sin(t)), kit.P(x, z - r * 0.7, d + 0.03)]
        kit.add(VE, p, [[0, 1, 2, 3], [3, 2, 1, 0]])
    lathe(PT, b - 0.24, -9.2, 5.0, [(0.0, 0.13), (0.24, 0.19), (0.27, 0.19)], seg=8)
    # fianco sulla via (stimato: visto solo dall'alto)
    with faccia((-9.55, d1), (a, d0)) as w:
        for c, z0, z1, q in ((-6.8, 0.10, 2.15, 0.46), (0.9, 0.10, 2.15, 0.46)):
            porta(c, q, z0, z1, 0.012, 1)
            box(PV, c - q - 0.1, c + q + 0.1, FONDO, z0, -0.05, 0.12)
        for c in (-3.9, 3.9, 7.4):
            finestrella(c, 0.36, 1.35, 2.45, False)
        box(BC, -w, w, 4.94, 5.30, -0.22, 0.012)
    box(BC, -9.55, -4.9, 4.94, 5.30, d1, d1 + 0.22)
    lastra(LA, [(-9.35, -17.0), (-3.3, -17.0), (-3.3, -23.0), (-4.9, -23.0), (-4.9, d1 + 0.2), (-9.4, d1 + 0.2)][::1], 4.94, 5.0)


def sacrestia():
    """corpo bianco a ovest: falda verso l'angolo, finestrella, grata, sportello dei contatori, lanterna."""
    d0, d1, d2 = -9.65, -15.90, -21.60
    a, b, c = W - 0.05, 10.55, 9.65
    za, zb = 4.78, 4.44
    solido(BC, [(a, FONDO), (b, FONDO), (b, zb), (a, za)], [], d1, d0)
    solido(BC, [(a, FONDO), (c, FONDO), (c, zb + 0.02), (a, za - 0.02)], [], d2, d1)
    for x1, z1, e0, e1 in ((b + 0.05, zb, d1, d0 + 0.05), (c + 0.04, zb + 0.02, d2 - 0.04, d1)):
        solido(LA, [(a, za), (x1, z1), (x1, z1 + 0.06), (a, za + 0.07)], [], e0, e1)
    with faccia((a, d0), (b, d0)) as w:
        k = (a + b) / 2
        finestrella(7.875 - k, 0.155, 3.62, 4.10, False, None)
        finestrella(6.48 - k, 0.25, 1.13, 1.80, True)
        x0, x1 = 6.04 - k, 6.92 - k                         # sportello metallico a due ante
        box(RB, x0, x1, 0.09, 1.07, -0.02, 0.022)
        m = (x0 + x1) / 2
        for p, q in ((x0 + 0.03, m - 0.01), (m + 0.01, x1 - 0.03)):
            box(RB, p, q, 0.12, 1.04, 0.0, 0.036)
        box(SP, 6.32 - k, 6.50 - k, 2.0, 2.14, 0.0, 0.012)
        lanterna(8.22 - k, 3.05)
        box(SP, 10.10 - k, 10.50 - k, 2.39, 2.59, 0.0, 0.010)
        box(BC, 9.98 - k, 10.03 - k, FONDO, 4.40, 0.0, 0.012)
    # lato verso il mare (stimato)
    with faccia((b, d0), (b, d1)) as w:
        porta(-1.5, 0.48, 0.05, 2.15, 0.012, 1)
        finestrella(0.9, 0.40, 1.15, 2.30)
        for x in (-2.55, -0.45):
            globo(x, 2.95)
    with faccia((c, d1), (c, d2)) as w:
        finestrella(-0.9, 0.38, 1.25, 2.35)
        porta(1.5, 0.45, 0.05, 2.10, 0.012, 1)


def lanterna(x, z):
    """fanalino nero a muro."""
    box(FE, x - 0.035, x + 0.035, z - 0.04, z + 0.16, 0.0, 0.02)
    tube(FE, (x, z + 0.12, 0.01), (x, z + 0.16, 0.16), 0.010, seg=5)
    lathe(FE, x, 0.16, z - 0.22, [(0.0, 0.015), (0.04, 0.045), (0.05, 0.065)], seg=6)
    lathe(VT, x, 0.16, z - 0.17, [(0.0, 0.060), (0.20, 0.090)], seg=6)
    lathe(FE, x, 0.16, z + 0.03, [(0.0, 0.11), (0.03, 0.10), (0.10, 0.03), (0.14, 0.01)], seg=6)


def globo(x, z):
    """lampione a palla bianca su mensola."""
    tube(FE, (x, z, 0.0), (x, z - 0.02, 0.24), 0.014, seg=5)
    lathe(FE, x, 0.26, z - 0.05, [(0.0, 0.05), (0.05, 0.06)], seg=8)
    kit.ball(MA, x, z + 0.12, 0.26, 0.13, seg=10)


def retro():
    """corpi bassi dietro la navata, visti solo dalle foto aeree."""
    box(BC, 2.30, 9.0, FONDO, 4.75, -26.60, -21.60)
    box(LA, 2.24, 9.06, 4.74, 4.82, -26.66, -21.55)
    box(BC, -4.90, 0.10, FONDO, 5.05, -28.20, -22.9)
    box(LA, -4.80, 0.02, 5.04, 5.09, -28.1, -23.35)
    box(BC, -0.05, 2.40, FONDO, 2.60, -27.0, -26.8)
    box(PV, -0.05, 2.40, FONDO, 0.02, -26.9, -23.3)
    with faccia((9.0, -26.6), (2.3, -26.6)) as w:
        finestrella(-1.6, 0.42, 1.30, 2.45)
        porta(1.3, 0.46, 0.05, 2.12, 0.012, 1)
    with faccia((0.10, -28.2), (-4.9, -28.2)) as w:
        finestrella(-1.0, 0.40, 1.30, 2.45)
        finestrella(1.2, 0.40, 1.30, 2.45)
        box(BC, -w, w, 5.0, 5.32, -0.22, 0.0)
    with faccia((2.40, -26.8), (0.10, -26.8)):
        porta(0.0, 0.55, 0.02, 2.10, 0.012, 2, PT)


# ---- sagrato ---------------------------------------------------------------------------------------------------------------------------------------------
ORLO = [(-9.42, -8.05), (-9.42, -1.70), (-9.05, -0.45), (-8.35, 0.42), (-5.85, 2.55), (-5.10, 3.18), (-4.40, 3.32), (4.90, 3.32), (6.55, 2.95), (7.75, 1.75), (8.20, 0.20), (8.20, -9.65)]


def sagrato():
    for k, (z, o) in enumerate(((0.0, 0.0), (-0.165, 0.60), (-0.33, 1.12))):
        pl = scultura.scosta(ORLO, o)
        pl[0], pl[-1] = (pl[0][0], -8.05), (pl[-1][0], -9.65)
        lastra(PV if k == 0 else GR, pl[::-1], FONDO, z)
        dentro = scultura.scosta(ORLO, o - 0.36)           # lastroni dell'orlo, più consumati e con lo spigolo tondo
        dentro[0], dentro[-1] = (dentro[0][0], -8.05), (dentro[-1][0], -9.65)
        corsa(GR, pl, [(0.0, z - 0.16), (0.012, z - 0.05), (0.004, z - 0.010), (-0.030, z + 0.006), (-0.34, z + 0.006)], -0.36)
    # dissuasore di pietra a est, sulla via
    lathe(GR, -8.12, 2.62, -0.50, [(0.0, 0.27), (0.30, 0.27), (0.42, 0.25), (0.52, 0.19), (0.58, 0.10), (0.60, 0.0)], seg=14)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for k, (z, o) in enumerate(((0.0, 0.0), (-0.165, 0.60), (-0.33, 1.12))):
            pl = scultura.scosta(ORLO, o)
            pl[0], pl[-1] = (pl[0][0], -8.05), (pl[-1][0], -9.65)
            lastra(GR, pl[::-1], FONDO, z)
        box(PV, -W + 0.1, W - 0.1, FONDO, PV_, PF, F0 - 0.42)
        box(PV, -RA, RA, FONDO, PV_ / 2, F0 - 0.45, F0 + 0.02)
        box(OC, -W, W, 5.55, 7.0, DI, 0.1)
        for i, x in enumerate(LX):
            a, b = (-W if i == 0 else ARCHI[i - 1] + RA), (W if i == 3 else ARCHI[i] - RA)
            box(OC, a, b, FONDO, 5.6, DI, 0.02)
        for c in (ARCHI[0], ARCHI[2]):
            box(FE, c - RA, c + RA, 0.0, 2.7, F0 - 0.16, F0 - 0.04)
        for s in LAT:
            x = lambda a, b: ov(s * a, s * b)
            box(FE, *x(5.38, 5.50), 0.0, 2.7, PF, D0)
            box(OF, *x(XA0, W), 6.0, 7.0, D3, D0)
            box(FE, *x(RA - 0.11, RA - 0.02), PV_, 2.7, F0 - 1.40, F0 - 0.1)
        box(OI, -W, W, 6.45, 6.95, PF, DI)
        box(OI, -W, W, FONDO, 7.0, -10.15, PF + 0.02)
        box(OI, -W, W, FONDO, 7.0, -19.3, -10.15)
        box(ST, -4.03, -3.23, PV_, 2.4, -2.95, -2.30)
        box(PT, 1.45, 2.11, PV_, 1.2, PF, PF + 0.55)
        solido(OG, [(-NX, 6.9), (NX, 6.9), (NX + 0.3, 12.0), (0.0, 13.7), (-NX - 0.3, 12.0)], [], NF, PF)
        box(OF, -NX, NX, FONDO, 7.0, NF, -19.3)
        box(OF, -W, -NX, 7.0, 8.08, -16.0, -10.15)
        box(CA, TX0, TX1, 4.0, 17.1, TD0, TD1)
        lastra(BC, [(-9.20, -8.05), (-5.8, -8.05), (-5.8, -28.2), (-9.55, -28.2)], FONDO, 5.0)
        box(BC, -5.9, 0.1, FONDO, 5.0, -28.2, -19.0)
        box(BC, -9.28, -NX, 4.9, 7.74, -17.0, -12.0)
        box(BC, -8.84, -7.34, 7.7, 9.0, -15.2, -12.65)
        box(BC, 5.8, 10.55, FONDO, 4.6, -15.9, -9.65)
        box(BC, 5.8, 9.65, FONDO, 4.6, -21.6, -15.9)
        box(BC, 2.3, 9.0, FONDO, 4.75, -26.6, -21.0)
        box(BC, 0.0, 2.4, FONDO, 2.6, -27.0, -26.8)
        lathe(GR, -8.12, 2.62, -0.50, [(0.0, 0.26), (0.58, 0.20)], seg=6)
        box(TG, 4.85, 4.91, 0.0, 2.6, 0.39, 0.45)
    solo_urto(f)


# ---- texture ---------------------------------------------------------------------------------------------------------------------------------------------
def affresco(n=128):
    """medaglione: Madonna col Bambino sbiadita dal sole, disegnata a macchie."""
    rng = np.random.default_rng(23)
    y, x = np.mgrid[0:n, 0:n] / (n - 1.0)
    t = np.ones((n, n, 3)) * np.array((0.70, 0.56, 0.49))

    def macchia(cx, cy, rx, ry, col, f=1.0, inc=0.0):
        a, b = (x - cx) * math.cos(inc) + (y - cy) * math.sin(inc), -(x - cx) * math.sin(inc) + (y - cy) * math.cos(inc)
        k = np.clip((1.15 - np.sqrt((a / rx) ** 2 + (b / ry) ** 2)) * 5, 0, 1)[..., None] * f
        t[:] = t * (1 - k) + np.array(col) * k
    macchia(0.50, 0.70, 0.17, 0.17, (0.80, 0.68, 0.52), 0.8)
    macchia(0.50, 0.36, 0.27, 0.36, (0.52, 0.46, 0.47), 0.8)
    macchia(0.50, 0.60, 0.13, 0.20, (0.55, 0.47, 0.47), 0.9)
    macchia(0.50, 0.42, 0.13, 0.24, (0.68, 0.43, 0.37), 0.8)
    macchia(0.50, 0.70, 0.065, 0.085, (0.80, 0.63, 0.52))
    macchia(0.62, 0.50, 0.075, 0.13, (0.79, 0.66, 0.55), 0.9, 0.3)
    macchia(0.62, 0.635, 0.05, 0.058, (0.80, 0.64, 0.53))
    macchia(0.42, 0.44, 0.13, 0.035, (0.78, 0.62, 0.51), 0.8, 0.35)
    for cx in (0.18, 0.82):
        macchia(cx, 0.30, 0.10, 0.15, (0.64, 0.50, 0.44), 0.6)
        macchia(cx, 0.46, 0.05, 0.06, (0.76, 0.61, 0.52), 0.6)
    t = t * (1 + nuvole(rng, n, 8)[..., None] * 0.14 + nuvole(rng, n, 32)[..., None] * 0.10 + rng.uniform(-0.03, 0.03, (n, n, 1)))
    return salva(FA, t, FILE)


def dipingi(ob):
    """il medaglione intero sulla sua faccia."""
    me = ob.data
    uv = me.uv_layers.active.data
    i = [m.name.split(".")[0] for m in me.materials].index(FA)
    for p in me.polygons:
        if p.material_index == i:
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = ((c.x + 0.46) / 0.92, (c.z - ALZA - 11.88) / 0.92)


def figure():
    S = {"testina": scultura.santi()["testina_piccola"] if "testina_piccola" in scultura.santi() else scultura.santi()["testina"]}
    V = viso(0.02, 1.535, 0.045, 0.120)
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.115, 1.54, -0.02), (0.02 + l * 0.165, 1.20, 0.02), 0.045, 0.055) for l in (-1, 1)]
    corona = [("u", (0.02 + 0.095 * math.cos(t), 1.715, 0.02 + 0.095 * math.sin(t)), (0.026, 0.055, 0.026)) for t in (math.pi * k / 4 for k in range(8))]
    S["madonnina"] = scultura.scolpisci("gca_madonnina", _ritto(((-0.29, 0.99, 0.06), (0.30, 1.0, 0.06)), ((-0.14, 0.95, 0.21), (0.40, 0.80, 0.16)), V, velo + corona), 0.018, 700, 1)
    S["bimbo"] = scultura.scolpisci("gca_bimbo", [("t", (0, 0.0, 0), (0, 0.62, 0), 0.20, 0.10), ("u", (0, 0.66, 0), (0.13, 0.14, 0.10)), ("u", (0, 0.90, 0.02), (0.10, 0.12, 0.10)), ("c", (0.10, 0.70, 0.04), (0.22, 0.98, 0.06), 0.045, 0.035),
                                                  ("c", (-0.10, 0.70, 0.04), (-0.24, 0.84, 0.10), 0.045, 0.035)], 0.022, 260, 1)
    barba = viso(0.02, 1.535, 0.045, 0.124, 0.10)
    manto = [("c", (-0.24, 1.22, 0.04), (0.10, 0.98, 0.20), 0.040, 0.050), ("c", (0.10, 0.98, 0.20), (0.26, 0.60, 0.12), 0.050, 0.050), ("c", (0.27, 1.15, 0.03), (0.30, 0.35, 0.06), 0.060, 0.070), ("b", (-0.25, 1.02, 0.20), (0.075, 0.105, 0.030))]
    S["santo"] = scultura.scolpisci("gca_santo", _ritto(((-0.30, 1.0, 0.06), (0.31, 1.02, 0.06)), ((-0.24, 0.98, 0.19), (0.12, 1.12, 0.21)), barba, manto), 0.0135, 1900, 1)
    return S


def da_lontano():
    """quello che la versione leggera perderebbe."""
    d = PF
    for r in (rett(-0.40, 0.40, 15.09, 15.21), rett(-0.06, 0.06, 14.4, 15.55)):
        for q in LAT:
            lontana(CR, r, d - 0.31, d - 0.19)
    lontana(MA, rett(-1.98, -1.58, 1.66, 2.05), 0, 0.03, False)
    lontana(MA, rett(1.59, 1.99, 1.66, 2.05), 0, 0.03, False)
    for e in LAT:
        lontana(PT, [(PC + e * 1.60, 4.70), (PC + e * 1.60, 4.83), (PC + e * 0.45, 5.27), (PC + e * 0.45, 4.95)], d, d + 0.36)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    S = figure()
    kit.P = lambda x, z, d: _P(x, z + ALZA, d)
    loggia(foglia_acanto())
    parete(S)
    santo(S)
    arredi()
    navata()
    navatelle()
    campanile()
    casa_est()
    sacrestia()
    retro()
    sagrato()
    da_lontano()
    masse()
    kit.P = _P
    ob = kit.build(ID)
    ob["lod1_min"] = 0.5
    ob["lod1_fermi"] = ",".join((OC, OF, OG, OI, VO, LA, PV, GR, BC, CA, FA))
    ob["lod1_via"] = ",".join((SC, FE, RB, BL, MA, TG, CR, PL, VE, SP, LG))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture(FILE, 1504, {
        CB: rumore(0.012, 0.0), BI: rumore(0.012, 0.0), SC: rumore(0.12, 0.09), PT: rumore(0.075, 0.018), PR: rumore(0.075, 0.018), CC: rumore(0.12, 0.03), LA: ("conci", 128, 5, 4, 0.05, 0.84, 0.08), PV: ("conci", 128, 5, 3, 0.05, 0.86, 0.07), GR: ("conci", 128, 4, 2, 0.06, 0.84, 0.12),
        VT: rumore(0.06, 0.0), FE: rumore(0.05, 0.0), FI: rumore(0.03, 0.0), MA: rumore(0.02, 0.0), BL: rumore(0.03, 0.0), ST: rumore(0.20, 0.03), BU: rumore(0.02, 0.0), BZ: rumore(0.10, 0.0), TG: rumore(0.03, 0.0),
        CR: rumore(0.08, 0.0), RB: rumore(0.02, 0.0), SP: rumore(0.12, 0.02), VE: rumore(0.22, 0.04), PL: rumore(0.05, 0.0)})
    soleto.FILE = FILE                                     # le texture si salvano col nome di questo modello
    for nome, m, g in ((OC, 0.030, 0.014), (OF, 0.032, 0.014), (OG, 0.030, 0.014), (OI, 0.038, 0.016), (VO, 0.035, 0.014), (BC, 0.022, 0.010)):
        img[nome] = soleto.calce(nome, m, g)
    for nome, corsi, lungo, var, macchie, buchi, giunto, seme in ((CA, 12, 38, 0.060, 0.13, 900, 0.83, 31), (LP, 8, 58, 0.075, 0.07, 900, 1.22, 32)):
        img[nome] = soleto.conci(nome, corsi, lungo, var, macchie, buchi, giunto, seme)
    img[LG] = soleto.tavole(LG)
    img[FA] = affresco()
    scultura.vesti(ob, img)
    dipingi(ob)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
