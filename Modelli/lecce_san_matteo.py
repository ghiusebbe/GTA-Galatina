"""
Chiesa di San Matteo a Lecce (1667-1700), ispirata a San Carlo alle Quattro Fontane del Borromini: facciata convessa sotto e concava sopra, muro a
squame di pesce e a punte di diamante, cornicione su grandi mensole, e la "colonna del diavolo", strigliata solo in basso a destra.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_san_matteo.blend --python Modelli/lecce_san_matteo.py [-- bozza]
    blender -b Modelli/lecce_san_matteo.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme (Tools/sorgenti/lecce_san_matteo/misure.json); tetti e fianchi dalle ortofoto 2019 e 2023.
Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z dal sagrato (0,45 sopra la strada), d sporgenza dal filo dei pilastri d'angolo.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from galatone_crocifisso import X, conca, dentelli, lato, prisma  # noqa: E402
from galatone_crocifisso import ricciolo as rotolo  # noqa: E402
from kit import ball, box, disc, lathe, tube  # noqa: E402
from scultura import Filo, anello, arco, arco_muro, chiocciola, corsa, curva, lastra, muro_curvo, nastro, onda, posa, sagoma, volto  # noqa: E402

ID = "lecce_san_matteo"
SOGLIA = 0.45
_P = kit.P
kit.P = lambda x, z, d: _P(x, z + SOGLIA, d)               # tutte le quote qui sotto partono dal sagrato

M, MA, ME, MB, CO, SC, ZO = "lsm_muro", "lsm_muro_alto", "lsm_membri", "lsm_membri_alti", "lsm_cornice", "lsm_cornice_scura", "lsm_zoccolo"
SQ, PU, FI, FG = "lsm_squame", "lsm_punte", "lsm_ornati", "lsm_ornati_grigi"
FL, FC, TT, GR = "lsm_fianco", "lsm_fianco_cornici", "lsm_terrazza", "lsm_gradino"
LE, LP, VE, BU, FE, LA, LV = "lsm_porta", "lsm_porta_pannelli", "lsm_vetro", "lsm_buio", "lsm_ferro", "lsm_lapide", "lsm_porta_verde"
kit.COLORS.update({
    M: (0.92, 0.83, 0.71), MA: (0.95, 0.86, 0.73), ME: (0.93, 0.83, 0.70), MB: (0.96, 0.87, 0.74), CO: (0.87, 0.77, 0.61), SC: (0.63, 0.56, 0.45), ZO: (0.83, 0.74, 0.59),
    SQ: (0.89, 0.81, 0.67), PU: (0.87, 0.79, 0.65), FI: (0.88, 0.78, 0.62), FG: (0.64, 0.57, 0.46),
    FL: (0.78, 0.71, 0.59), FC: (0.68, 0.61, 0.50), TT: (0.66, 0.62, 0.55), GR: (0.70, 0.65, 0.56),
    LE: (0.25, 0.15, 0.10), LP: (0.32, 0.19, 0.12), VE: (0.24, 0.29, 0.34), BU: (0.07, 0.06, 0.06), FE: (0.16, 0.14, 0.14), LA: (0.90, 0.78, 0.63), LV: (0.16, 0.24, 0.20)})
kit.TILE.update({M: 3.6, MA: 3.6, ME: 2.4, MB: 2.4, CO: 3.0, SC: 3.0, ZO: 3.0, SQ: 1.5, PU: 1.5, FI: 1.5, FG: 1.5, FL: 4.2, FC: 3.0, TT: 4.0, GR: 2.0,
                 LE: 1.5, LP: 1.5, VE: 1.0, BU: 1.0, FE: 1.0, LA: 1.5, LV: 1.5})
FERMO = -18.0                                              # la pianta del .blend ha l'origine 18 m dietro il filo della facciata
A, B = (-8.25, FERMO), (8.25, FERMO)

# ---- pianta (metà destra), letta sui piani orizzontali delle cornici ----------------------------------------------------
C0, RM = -1.15, 3.90                                       # il muro di mezzo è un arco di cerchio: centro e raggio
AM = math.asin(2.45 / RM)
CX, CD, GC = 3.47, 2.05, math.radians(31)                  # colonna: asse, e quanto è girata in fuori
P2, P3, P4 = (4.15, 0.85), (6.35, -0.05), (7.25, -0.17)    # fine della colonna, pilastro d'angolo
GP = math.radians(7.6)
PX, PD = 6.80, -0.11                                       # mezzo del pilastro d'angolo
GA = math.radians(12)                                      # lo stesso pilastro nell'ordine alto


def giro(r, a0, a1, n=10):
    return [(r * math.sin(a0 + (a1 - a0) * i / n), C0 + r * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def concavo(p, q, freccia, n=8):
    """tratto di pianta da p a q, incavato di `freccia` metri."""
    ln = math.dist(p, q)
    nx, nd = -(q[1] - p[1]) / ln, (q[0] - p[0]) / ln
    o = []
    for i in range(n + 1):
        t = i / n
        k = -4 * freccia * t * (1 - t)
        o.append((p[0] + (q[0] - p[0]) * t + nx * k, p[1] + (q[1] - p[1]) * t + nd * k))
    return o


def allunga(pl, a, b):
    """la stessa linea, prolungata dritta di a metri all'inizio e b alla fine: le cornici s'infilano sotto quelle dei risalti."""
    (x0, d0), (x1, d1), (x2, d2), (x3, d3) = pl[0], pl[1], pl[-2], pl[-1]
    p, q = math.dist(pl[0], pl[1]), math.dist(pl[-2], pl[-1])
    return [(x0 - (x1 - x0) * a / p, d0 - (d1 - d0) * a / p), *pl, (x3 + (x3 - x2) * b / q, d3 + (d3 - d2) * b / q)]


def specchio(pl):
    return [(-x, d) for x, d in pl[::-1]]


def due(pl, s):
    return list(pl) if s > 0 else specchio(pl)


MEZZO = giro(RM, -AM, AM, 18)
FIANCO = concavo(P2, P3, 0.17)
ATT_C = [(-2.95 + 5.9 * i / 14, 1.65 + 0.045 * (-2.95 + 5.9 * i / 14) ** 2) for i in range(15)]       # attico: di mezzo e di lato
ATT_L = concavo((3.95, 1.42), (6.15, 0.14), 0.05)
du = lambda x: 0.80 + 0.07 * x * x                         # muro concavo dell'ordine alto
ALTO_C = [(-2.98 + 5.96 * i / 16, du(-2.98 + 5.96 * i / 16)) for i in range(17)]
ALTO_L = concavo((3.66, 1.12), (6.22, -0.12), 0.10, 14)
Z_COR, Z_ATT, Z_CIMA = 10.42, 12.66, 19.34
S_, B_ = {}, {}


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def blocco(mat, w0, w1, f, prof, dietro=-1.0, fondo=-0.8, capi=(1, 1)):
    """modanatura su un risalto da w0 a w1 con la fronte a f, che gira sui fianchi fino a `fondo` (nel piano di lavoro del momento)."""
    corsa(mat, [(w0, fondo)] * capi[0] + [(w0, f), (w1, f)] + [(w1, fondo)] * capi[1], prof, dietro)


def sulla(s, x, d, az):
    """piano di lavoro girato, a destra (s = 1) o specchiato a sinistra."""
    return volto(s * x, d, s * az)


def mensola(zt, alto, w, sp, mat=FI):
    """mensolone a S scanalato sotto il cornicione: zt = quota di sopra, sp = sporgenza."""
    h = alto
    pr = [(-0.15, zt), (sp - 0.02, zt), (sp + 0.02, zt - 0.10 * h), (sp + 0.01, zt - 0.22 * h), (sp - 0.10, zt - 0.32 * h), (sp * 0.70, zt - 0.36 * h), (sp * 0.46, zt - 0.46 * h), (sp * 0.32, zt - 0.62 * h),
          (sp * 0.28, zt - 0.78 * h), (sp * 0.24, zt - 0.92 * h), (sp * 0.12, zt - h), (-0.15, zt - h)]
    kit.wedge(mat, -w, w, pr[::-1])
    for q in (-0.62, 0.0, 0.62):
        r = [(d + (0.035 if 0 < i < 11 else 0.0), z) for i, (d, z) in enumerate(pr)]
        kit.wedge(mat, (q - 0.20) * w, (q + 0.20) * w, r[::-1])
    box(ME, -w - 0.04, w + 0.04, zt - 0.02, zt + 0.06, -0.15, sp + 0.05)


def rosetta(z, d, k, tipo):
    """fiore o mascherone appeso sotto il cornicione, fra una mensola e l'altra."""
    posa(FI, S_["grappolo"], 0.0, z, d - 0.05, k * 0.72, 1, inc=math.pi / 2)
    if tipo:
        posa(FI, S_["testina"], 0.0, z - 0.16 * k, d + 0.30 * k, k * 0.80, 1, inc=0.5)


def ovoli(filo, z, o, r=0.055, passo=0.115, a=0.0, b=None):
    """fila di ovoli e dardi lungo una linea."""
    filo.ogni(passo, lambda i, t: tube(FI, (0, z + r * 0.9, o + 0.005), (0, z - r * 0.9, o - 0.015), r * 0.62, r * 0.42, seg=5), a, b)


def dent(filo, mat, z0, z1, o0, o1, passo, a=0.0, b=None):
    filo.ogni(passo, lambda i, t: box(mat, -passo * 0.29, passo * 0.29, z0, z1, o0, o1), a, b)


CAP = [(0.03, 8.82), (0.05, 8.86), (0.05, 8.92), (0.02, 8.95), (0.02, 9.06), (0.06, 9.10), (0.11, 9.20), (0.11, 9.26), (0.15, 9.30), (0.15, 9.44), (0.18, 9.48), (0.18, 9.53)]
BAS = [(0.13, 2.18), (0.13, 2.38), (0.16, 2.42), (0.16, 2.52), (0.10, 2.58), (0.06, 2.62), (0.09, 2.68), (0.09, 2.74), (0.03, 2.80), (0.0, 2.90)]
DADO = [(0.10, 0.0), (0.10, 0.26), (0.05, 0.32), (0.0, 0.36), (0.0, 1.86), (0.04, 1.92), (0.08, 1.97), (0.15, 2.02), (0.15, 2.14), (0.10, 2.19)]
ARCH = [(0.02, 9.12), (0.05, 9.16), (0.05, 9.36), (0.08, 9.39), (0.08, 9.60), (0.11, 9.64), (0.11, 9.72), (0.17, 9.84), (0.17, 9.92), (0.05, 9.96)]
FREG = [(0.04, 9.90), (0.04, 10.46)]
CIMA = [(0.0, Z_COR), (0.02, 10.52), (0.09, 10.56), (0.09, 10.66), (0.18, 10.70), (0.27, 10.76), (0.27, 10.80)]
GOCC = [(0.27, 10.79), (0.30, 10.81), (0.30, 10.90), (0.20, 10.95)]
SPO = 0.80                                                 # da filo muro a dove comincia il profilo della corona
CATT = [(0.0, 12.32), (0.03, 12.36), (0.03, 12.43), (0.10, 12.50), (0.12, 12.52), (0.12, 12.60)]
CATS = [(0.12, 12.59), (0.14, 12.60), (0.14, 12.65), (0.08, 12.69)]


def corona(pl=None, bl=None, dietro=-0.95):
    for mat, pr in ((CO, CIMA), (SC, GOCC)):
        if pl:
            corsa(mat, scultura.scosta(pl, SPO), pr, dietro)
        else:
            blocco(mat, *bl, pr, dietro, -0.9)


# ---- ordine basso --------------------------------------------------------------------------------------------------------
FF = Filo(FIANCO)
TN, WN = FF.a_x(5.14), 0.47                                # nicchia: dove, e mezza larghezza del buco


def muro_di_mezzo(sol):
    f = Filo(MEZZO)
    sol(True)
    a = f.a_x(1.24)
    for s in (-1, 1):
        muro_curvo(M, due(f.tratto(a, f.lungo), s), 0.0, 4.46, -1.2)
    muro_curvo(M, MEZZO, 4.44, 6.02, -1.2)
    b = f.a_x(0.60)
    for s in (-1, 1):
        muro_curvo(M, due(f.tratto(b, f.lungo), s), 6.0, 8.38, -1.2)
    muro_curvo(M, MEZZO, 8.36, 10.8, -1.2)
    box(M, -1.3, 1.3, -0.02, 8.4, -1.2, 1.9)
    sol(False)
    corsa(ZO, due(f.tratto(a, f.lungo), 1), DADO, -0.3)
    corsa(ZO, due(f.tratto(a, f.lungo), -1), DADO, -0.3)
    corsa(ME, MEZZO, ARCH, -0.3)
    corsa(M, MEZZO, FREG, -0.3)
    for i in range(5):                                     # i dentelli stanno a tratti, fra una mensola e l'altra
        m = f.lungo * (i + 0.5) / 5
        dent(f, ME, 9.75, 9.81, 0.10, 0.19, 0.085, m - 0.30, m + 0.30)

    def libero(x, z):
        x = abs(x)
        if z < 5.75:
            return x > 1.60
        if z < 8.70:
            return x > 1.62 or (1.08 < x < 1.34 and z < 8.2)
        return x > 0.35 or z > 9.0
    scultura.squame(SQ, f, 0.04, f.lungo - 0.04, 2.24, 9.12, 0.235, 0.287, 0.050, libero)


def colonna(s, sol):
    """la colonna davanti al muro girato, sul suo piedistallo; a destra è strigliata in basso."""
    pl = due([(2.45, 1.885), P2], s)
    sol(True)
    muro_curvo(M, pl, 0.0, 10.8, -1.2)
    prima = sulla(s, CX, CD, GC)
    box(ZO, *X(s, -1.17, 0.92), -0.02, 2.0, -0.9, -0.27)
    box(ZO, -0.58, 0.58, -0.02, 2.05, -0.8, 0.68)
    box(M, -0.25, 0.25, 2.2, 9.4, -0.4, 0.25)
    box(M, *X(s, -0.98, 0.88), 2.0, 10.4, -0.9, -0.58)
    box(M, -0.42, 0.42, 9.5, 10.6, -0.9, 0.42)
    sol(False)
    w0, w1 = X(s, -1.17, 0.95)
    blocco(ZO, w0, w1, -0.27, DADO, -0.4)
    blocco(ZO, -0.58, 0.58, 0.68, DADO, -0.5)
    w0, w1 = X(s, -0.98, 0.88)
    blocco(ME, w0, w1, -0.58, BAS, -0.3)
    blocco(ME, w0, w1, -0.58, CAP, -0.3)
    blocco(ME, w0, w1, -0.58, [(0.0, 9.50), (0.0, 9.68), (0.04, 9.72), (0.09, 9.84), (0.09, 9.92), (0.0, 9.96)], -0.3)
    ovoli(Filo([(w0, -0.58), (w1, -0.58)]), 9.18, 0.09)
    # base, fusto, capitello dorico
    box(ME, -0.55, 0.55, 2.18, 2.38, -0.55, 0.55)
    lathe(ME, 0, 0, 2.38, [(0.0, 0.53), (0.05, 0.56), (0.12, 0.57), (0.19, 0.54), (0.22, 0.48), (0.28, 0.475), (0.31, 0.51), (0.37, 0.51), (0.41, 0.47), (0.46, 0.435)], seg=28)
    fusto = [(z, 0.425 - 0.060 * ((z - 2.8) / 5.95) ** 1.5) for z in (2.8, 4.1, 5.4, 6.7, 7.8, 8.72)]
    if s > 0:
        kit.frame[:] = prima
        prima = volto(CX, CD, 0.0)
        lathe(ME, 0, 0, 0, [(2.8, 0.430), (2.88, 0.428)], seg=28)
        scultura.fusto_strigilato(ME, 0, 0, 2.86, 4.16, 0.432, 0.424, 14, 1.30 / 0.43, 0.035)
        lathe(ME, 0, 0, 0, [(4.14, 0.424)] + fusto[2:], seg=28)
        kit.frame[:] = prima
        prima = sulla(s, CX, CD, GC)
    else:
        lathe(ME, 0, 0, 0, fusto, seg=28)
    lathe(ME, 0, 0, 0, [(8.70, 0.365), (8.72, 0.405), (8.78, 0.405), (8.80, 0.37), (8.98, 0.37), (9.00, 0.40), (9.04, 0.40), (9.06, 0.39), (9.22, 0.48), (9.26, 0.48)], seg=28)
    for i in range(22):
        a = 2 * math.pi * i / 22
        if math.sin(a) > -0.6:
            c, q = math.cos(a), math.sin(a)
            tube(FI, (0.475 * c, 9.21, 0.475 * q), (0.415 * c, 9.08, 0.415 * q), 0.040, 0.026, seg=5)
    blocco(ME, -0.46, 0.46, 0.46, [(0.0, 9.25), (0.0, 9.34), (0.05, 9.38), (0.07, 9.42), (0.07, 9.52)], -0.45, -0.46)
    dentelli(ME, -0.44, 0.44, 9.27, 9.33, 0.44, 0.49, 0.075)
    # dado della trabeazione, mensola di fronte e due di fianco
    blocco(ME, -0.42, 0.42, 0.42, [(0.0, 9.50), (0.0, 9.68), (0.05, 9.72), (0.09, 9.82), (0.09, 9.90), (0.0, 9.95), (0.0, 10.45)], -0.4)
    dentelli(ME, -0.34, 0.34, 9.70, 9.76, 0.42, 0.50, 0.085)
    corona(bl=(-0.50, 0.50, 0.45))
    corona(bl=(-0.15, 0.15, 0.75))
    p2 = volto(0.0, 0.42, 0.0)
    mensola(Z_COR, 0.66, 0.24, 0.42)
    for q in (-1, 1):                                      # i pezzi scanalati che scendono sui fianchi
        box(FI, *sorted((q * 0.30, q * 0.40)), 9.96, 10.40, 0.0, 0.05)
    kit.frame[:] = p2
    for q in (-1, 1):
        p2 = volto(q * 0.70, -0.58, 0.0)
        mensola(Z_COR, 0.64, 0.17, 0.82)
        kit.frame[:] = p2
        p2 = volto(q * 0.60, 0.25, 0.0)
        rosetta(Z_COR - 0.02, 0.0, 0.46, 0)
        kit.frame[:] = p2
    kit.frame[:] = prima


def fianco(s, sol):
    """campata laterale concava: punte di diamante, nicchia, cornicione."""
    f = Filo(due(FIANCO, s))
    tn = TN if s > 0 else f.lungo - TN
    sol(True)
    muro_curvo(M, f.pl, 0.0, 5.32, -1.2)
    muro_curvo(M, f.pl, 7.92, 10.8, -1.2)
    for a, b in ((0.0, tn - WN - 0.04), (tn + WN + 0.04, f.lungo)):
        muro_curvo(M, f.tratto(a, b), 5.30, 7.94, -1.2)
    sol(False)
    corsa(ZO, scultura.scosta(f.pl, 0.06), DADO, -0.4)
    corsa(ME, f.pl, [(0.05, 2.18), (0.05, 2.40), (0.10, 2.46), (0.10, 2.54), (0.03, 2.62), (0.03, 2.84), (0.0, 2.88)], -0.3)
    corsa(ME, f.pl, ARCH, -0.3)
    corsa(M, f.pl, FREG, -0.3)
    for u in (0.17, 0.50, 0.83):
        dent(f, ME, 9.75, 9.81, 0.10, 0.19, 0.085, f.lungo * u - 0.17, f.lungo * u + 0.17)
    corona(pl=allunga(f.pl, *((0.55, 0.25) if s > 0 else (0.25, 0.55))))
    for u in (0.36, 0.72):
        prima = f.volto(f.lungo * (u if s > 0 else 1 - u))
        mensola(Z_COR, 0.64, 0.18, 0.82)
        kit.frame[:] = prima
    for i, u in enumerate((0.17, 0.54, 0.90)):
        prima = f.volto(f.lungo * (u if s > 0 else 1 - u), 0.42)
        rosetta(Z_COR - 0.02, 0.0, 0.62, i == 1)
        kit.frame[:] = prima

    def libero(t, z):
        t = abs(t - tn)
        return not ((t < 0.72 and 5.05 < z < 7.75) or (t < 0.62 and 7.7 < z < 8.30) or (t < 0.50 and 4.15 < z < 5.1))
    scultura.punte_curve(PU, f, 0.03, f.lungo - 0.03, 2.90, 9.13, 0.186, 0.166, 0.062, libero)
    prima = f.volto(tn)
    nicchia(s)
    kit.frame[:] = prima


def nicchia(s):
    """nicchia vuota della campata laterale: mostra a orecchie, cornice che s'inarca, riccioli in cima e festoni sotto."""
    r, z0, zi = 0.42, 5.36, 7.34
    arco_muro(ME, 0.0, zi, r, -0.62, 0.62, 7.96, -0.5, 0.05, n=12)
    for q in (-1, 1):
        box(ME, *sorted((q * r, q * 0.62)), 5.3, zi, -0.5, 0.05)
        box(ME, *sorted((q * r, q * 0.50)), z0, zi, 0.05, 0.10)
        box(FI, *sorted((q * 0.56, q * 0.72)), 6.95, 7.12, -0.1, 0.13)
        rotolo(FI, q * 0.64, 6.86, 0.09, -0.05, 0.12, q, 0.03)
        nastro(FI, curva([(q * 0.60, 6.80), (q * 0.70, 6.55), (q * 0.60, 6.25)], 4), 0.07, -0.05, 0.08)
        box(FI, *sorted((q * 0.55, q * 0.70)), 5.95, 6.20, -0.1, 0.10)
        rotolo(FI, q * 0.70, 5.72, 0.12, -0.05, 0.10, -q, 0.03)
        nastro(FI, curva([(q * 0.62, 5.95), (q * 0.82, 5.80), (q * 0.74, 5.50), (q * 0.66, 5.40)], 4), 0.07, -0.05, 0.08)
        box(ME, *sorted((q * 0.52, q * 0.70)), 7.12, 7.42, -0.1, 0.10)
    arco(ME, 0.0, zi, r, r, 0.08, 0.05, 0.10, n=14)
    conca(M, 0.0, r, z0, zi, 0.42)
    box(ME, -r, r, 5.28, z0 + 0.01, -0.45, 0.06)
    linea = [(-0.86, 7.46), (-0.52, 7.46)] + [(0.60 * math.cos(a), 7.36 + 0.60 * math.sin(a)) for a in (math.pi - 0.45 - (math.pi - 0.9) * i / 10 for i in range(11))] + [(0.52, 7.46), (0.86, 7.46)]
    sagoma(ME, linea, [(-0.05, 0.10), (0.0, 0.14), (0.06, 0.15), (0.10, 0.22), (0.14, 0.24), (0.18, 0.24)], 0.0, -0.05)
    prisma(FI, [(-0.08, 7.70), (0.08, 7.70), (0.11, 7.92), (-0.11, 7.92)], 0.05, 0.22)
    for q in (-1, 1):                                      # riccioli di coronamento con fiori e vasetti
        rotolo(FI, q * 0.40, 8.06, 0.15, -0.03, 0.12, q, 0.05)
        nastro(FI, curva([(q * 0.27, 8.02), (q * 0.12, 8.20), (q * 0.05, 8.42), (q * 0.20, 8.52)], 4), 0.08, -0.03, 0.13)
        nastro(FI, curva([(q * 0.52, 8.02), (q * 0.66, 7.86), (q * 0.80, 7.78), (q * 0.86, 7.66)], 4), 0.08, -0.03, 0.12)
        rotolo(FI, q * 0.17, 8.50, 0.08, -0.03, 0.12, -q, 0.03)
        posa(FI, B_["fiore"], q * 0.62, 8.10, 0.06, 0.36)
        posa(FI, B_["fiore"], q * 0.78, 7.88, 0.05, 0.28)
    posa(FI, B_["fiore"], 0.0, 8.60, 0.06, 0.34)
    # davanzale e festone
    corsa(ME, [(-0.76, -0.05), (-0.76, 0.12), (0.76, 0.12), (0.76, -0.05)], [(0.0, 5.12), (0.04, 5.18), (0.09, 5.22), (0.09, 5.30), (0.05, 5.34)], -0.12)
    for q in (-1, 1):
        box(ME, *sorted((q * 0.40, q * 0.58)), 4.94, 5.14, -0.05, 0.16)
        posa(FI, S_["testina"], q * 0.49, 4.66, 0.10, 0.52)
        tube(FI, (q * 0.49, 4.60, 0.06), (q * 0.40, 4.26, 0.04), 0.09, 0.04, seg=6)
        arco(FI, q * 0.19, 4.40, 0.15, 0.13, 0.06, 0.0, 0.09, n=8)
        rotolo(FI, q * 0.19, 4.40, 0.06, 0.0, 0.07, q, 0.02)
    box(ME, -0.36, 0.36, 4.58, 5.06, -0.05, 0.035)
    for z in (4.62, 4.96):
        box(ME, -0.38, 0.38, z, z + 0.06, -0.05, 0.075)
    for a in (-0.6, 0.0, 0.6):
        posa(FI, B_["alloro"], 0.10 * a, 4.20, 0.03, 0.42, 1, giro=-math.pi / 2 + a)


def pilastro(s, sol):
    """pilastro d'angolo, girato in fuori, con la mensola di sbieco sullo spigolo."""
    sol(True)
    muro_curvo(M, due([P3, P4], s), 0.0, 10.8, -1.6)
    prima = sulla(s, PX, PD, GP)
    box(ZO, -0.50, 0.50, -0.02, 2.0, -0.8, 0.09)
    box(M, -0.455, 0.455, 2.0, 10.4, -1.3, 0.0)
    sol(False)
    blocco(ZO, -0.50, 0.50, 0.09, DADO, -0.4)
    blocco(ME, -0.455, 0.455, 0.0, BAS, -0.3)
    blocco(ME, -0.455, 0.455, 0.0, CAP, -0.3, -1.0)
    ovoli(Filo([(-0.455, 0.0), (0.455, 0.0)]), 9.18, 0.09)
    blocco(ME, -0.42, 0.42, -0.02, [(0.0, 9.50), (0.0, 9.68), (0.05, 9.72), (0.09, 9.82), (0.09, 9.90), (0.0, 9.95), (0.0, 10.45)], -0.4, -1.0)
    dentelli(ME, -0.32, 0.32, 9.70, 9.76, -0.02, 0.06, 0.085)
    corona(bl=(*X(s, -0.36, 0.55), SPO))
    corona(bl=(*X(s, 0.20, 0.75), SPO - 0.24))
    p2 = volto(-s * 0.06, -0.02, 0.0)
    mensola(Z_COR, 0.70, 0.20, 0.84)
    kit.frame[:] = p2
    p2 = volto(s * 0.40, -0.06, s * math.pi / 4)           # quella di spigolo
    mensola(Z_COR, 0.76, 0.17, 0.88)
    kit.frame[:] = p2
    p2 = volto(s * 0.42, -0.62, s * math.pi / 2)
    mensola(Z_COR, 0.70, 0.17, 0.62)
    kit.frame[:] = p2
    for w, d in ((-0.38, 0.45), (0.28, 0.50)):
        p2 = volto(s * w, d, 0.0)
        rosetta(Z_COR - 0.02, 0.0, 0.48, 0)
        kit.frame[:] = p2
    kit.frame[:] = prima


def cornicione_di_mezzo():
    f = Filo(MEZZO)
    corona(pl=giro(RM, -AM - 0.10, AM + 0.10, 20))
    n = 5
    for i in range(n):
        prima = volto(0, C0, (i - 2) * 0.262)
        p2 = volto(0, RM, 0.0)
        mensola(Z_COR, 0.66, 0.20, 0.84)
        kit.frame[:] = p2
        kit.frame[:] = prima
    for i in range(6):
        prima = volto(0, C0, (i - 2.5) * 0.262)
        p2 = volto(0, RM + 0.44, 0.0)
        rosetta(Z_COR - 0.02, 0.0, 0.88, i % 2)
        kit.frame[:] = p2
        kit.frame[:] = prima


# ---- portale ed edicola --------------------------------------------------------------------------------------------------
GPO = 0.462                                                # le due mensole del portale: angolo sul cerchio del muro


def portale(sol):
    leaf = 2.36
    sol(True)
    box(LE, -1.24, 1.24, 0.0, 4.46, 1.8, leaf)
    sol(False)
    battenti(leaf)
    # mostra della porta: segue la curva del muro
    f = Filo(giro(RM + 0.10, -0.42, 0.42, 12))
    for s in (-1, 1):
        for a, b, e in ((1.20, 1.52, 0.10), (1.20, 1.28, 0.17), (1.40, 1.52, 0.20)):
            muro_curvo(ME, due(f.tratto(f.a_x(a), f.a_x(b)), s) if e == 0.10 else scultura.scosta(due(f.tratto(f.a_x(a), f.a_x(b)), s), e - 0.10), 0.0, 4.42 if b < 1.5 else 4.74, 1.9)
    m = giro(RM + 0.10, -math.asin(1.52 / (RM + 0.10)), math.asin(1.52 / (RM + 0.10)), 12)
    corsa(ME, m, [(0.07, 4.42), (0.07, 4.50), (0.0, 4.50), (0.0, 4.62), (0.10, 4.64), (0.10, 4.76)], -0.6)
    # fregio con triglifi e rosette, cornice curva
    m = giro(RM + 0.18, -0.46, 0.46, 14)
    corsa(ME, m, [(0.0, 4.70), (0.0, 4.86), (0.04, 4.88), (0.04, 4.98), (0.0, 5.0), (0.0, 5.38)], -0.6)
    fm = Filo(m)
    for i in range(9):
        t = fm.lungo * (i + 0.5) / 9
        prima = fm.volto(t)
        posa(FI, B_["fiore"], 0.0, 5.18, 0.01, 0.40)
        for q in (-1, 1):
            for e in (-0.028, 0.028):
                box(ME, q * 0.19 + e - 0.014, q * 0.19 + e + 0.014, 5.02, 5.34, 0.0, 0.035)
        kit.frame[:] = prima
    corsa(ME, m, [(0.0, 5.34), (0.08, 5.37), (0.10, 5.42), (0.34, 5.46), (0.34, 5.54)], -0.6)
    corsa(SC, m, [(0.34, 5.53), (0.42, 5.56), (0.42, 5.64), (0.10, 5.74)], -0.6)
    for s in (-1, 1):
        prima = volto(0, C0, s * GPO)
        p2 = volto(0, RM, 0.0)
        mensola_portale(s)
        kit.frame[:] = p2
        kit.frame[:] = prima


def battenti(d):
    for s in (-1, 1):
        box(LE, *X(s, 0.0, 0.035), 0.05, 4.10, d, d + 0.07)
        box(LE, *X(s, 0.03, 1.2), 0.05, 0.62, d, d + 0.05)
        for z in (0.62, 1.52, 2.42, 2.82, 3.62):
            box(LE, *X(s, 0.03, 1.2), z, z + 0.09, d, d + 0.06)
        for z in (1.07, 1.97, 3.22):
            for k in range(4):
                a = math.pi / 2 * k
                cx, cz = s * 0.47 + 0.15 * math.cos(a), z + 0.05 + 0.15 * math.sin(a)
                quarto(cx, cz, a, d)
            disc(LP, s * 0.47, z + 0.05, 0.15, d, d + 0.05, seg=8)
            corn(LP, *X(s, 0.92, 1.12), z - 0.27, z + 0.37, d)
        corn(LP, *X(s, 0.14, 0.80), 2.56, 2.77, d)
        corn(LP, *X(s, 0.92, 1.12), 2.56, 2.77, d)
        corn(LP, *X(s, 0.14, 1.12), 3.78, 4.02, d)
    box(LE, -1.2, 1.2, 4.08, 4.20, d, d + 0.12)
    corn(LP, -1.1, 1.1, 4.24, 4.40, d)


def quarto(x, z, a, d):
    """un lobo del quadrilobo dei battenti."""
    pt = [(x + 0.13 * math.cos(a + t), z + 0.13 * math.sin(a + t)) for t in (-1.9 + 3.8 * i / 7 for i in range(8))]
    nastro(LP, pt, 0.055, d, d + 0.085)


def corn(mat, x0, x1, z0, z1, d, w=0.045, e=0.045):
    for a, b, p, q in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0, z1), (x1 - w, x1, z0, z1)):
        box(mat, a, b, p, q, d, d + e)


def mensola_portale(s):
    """il sostegno a lato della porta: zoccolo, mascherone, lesena scanalata, mensola a riccio, dado; sopra, il pezzo di cornice."""
    box(ZO, -0.42, 0.42, 0.0, 0.34, -0.3, 0.62)
    box(ZO, -0.38, 0.38, 0.34, 0.44, -0.3, 0.56)
    box(ME, -0.30, 0.30, 0.42, 1.52, -0.3, 0.42)
    posa(FI, S_["maschera"], 0.0, 1.05, 0.40, 0.86)
    for q in (-1, 1):
        nastro(FI, curva([(q * 0.10, 0.52), (q * 0.27, 0.64), (q * 0.22, 0.86), (q * 0.31, 1.10), (q * 0.24, 1.38)], 4), 0.07, 0.40, 0.48)
    posa(FI, B_["fiore"], 0.0, 0.60, 0.42, 0.38)
    corsa(ME, [(-0.30, -0.2), (-0.30, 0.42), (0.30, 0.42), (0.30, -0.2)], [(0.02, 1.48), (0.10, 1.56), (0.10, 1.64), (0.05, 1.68), (0.05, 1.76), (0.0, 1.84), (0.0, 1.90)], -0.2)
    # lesena scanalata che si allarga in su
    prisma(ME, [(-0.21, 1.88), (0.21, 1.88), (0.27, 2.96), (-0.27, 2.96)], -0.3, 0.42)
    for i in range(5):
        a, b = -0.17 + 0.085 * i, -0.225 + 0.1125 * i
        prisma(ME, [(a - 0.026, 1.94), (a + 0.026, 1.94), (b + 0.034, 2.92), (b - 0.034, 2.92)], 0.40, 0.455)
    # mensola: rotolo sotto, S, rotolo grande sopra
    pr = [(-0.3, 4.62), (0.62, 4.62), (0.72, 4.52), (0.74, 4.34), (0.66, 4.18), (0.52, 4.08), (0.46, 3.80), (0.46, 3.52), (0.52, 3.34), (0.58, 3.22), (0.57, 3.08), (0.48, 2.98), (-0.3, 2.98)]
    kit.wedge(FI, -0.25, 0.25, pr[::-1])
    for q in (-1, 1):
        kit.wedge(FI, *sorted((q * 0.23, q * 0.30)), [(d + (0.03 if d > 0 else 0), z) for d, z in pr][::-1])
        prima = volto(q * 0.29, 0.0, q * math.pi / 2)      # le chiocciole sui fianchi
        chiocciola(FI, -q * 0.56, 4.36, 0.17, 0.0, 0.035, -q, 1.5, 0.28)
        chiocciola(FI, -q * 0.48, 3.12, 0.10, 0.0, 0.03, -q, 1.2, 0.28)
        kit.frame[:] = prima
    posa(FI, S_["foglia"], 0.0, 3.62, 0.46, 0.46)
    posa(FI, S_["testina"], 0.0, 3.92, 0.50, 0.46)
    box(FI, -0.12, 0.12, 4.10, 4.58, 0.60, 0.78)
    corsa(ME, [(-0.32, -0.2), (-0.32, 0.62), (0.32, 0.62), (0.32, -0.2)], [(0.02, 4.60), (0.02, 4.70), (0.08, 4.76), (0.08, 4.86), (0.03, 4.90), (0.03, 5.00), (-0.04, 5.04), (-0.04, 5.36)], -0.3)
    for i in range(4):
        box(ME, -0.24 + 0.12 * i, -0.18 + 0.12 * i, 5.06, 5.34, 0.56, 0.62)
    pl = [(-0.32, -0.3), (-0.32, 0.70), (0.32, 0.70), (0.32, -0.3)]
    corsa(ME, pl, [(0.0, 5.34), (0.06, 5.37), (0.08, 5.42), (0.32, 5.46), (0.32, 5.54)], -0.35)
    corsa(SC, pl, [(0.32, 5.53), (0.42, 5.56), (0.42, 5.66), (0.10, 5.76)], -0.35)
    # riccio grande sul fianco esterno, contro il muro
    rotolo(FI, s * 0.58, 2.52, 0.24, -0.12, 0.16, s, 0.05)
    nastro(FI, curva([(s * 0.80, 2.56), (s * 0.74, 2.86), (s * 0.52, 3.02), (s * 0.44, 3.30), (s * 0.34, 3.34)], 5), 0.12, -0.12, 0.18)
    # sopra la cornice: mensola col busto e il vaso di fiori
    pr = [(-0.3, 6.98), (0.50, 6.98), (0.52, 6.70), (0.44, 6.46), (0.40, 6.36), (0.60, 6.16), (0.66, 5.96), (0.60, 5.78), (0.50, 5.72), (-0.3, 5.72)]
    kit.wedge(ME, -0.24, 0.24, pr[::-1])
    for q in (-1, 1):
        prima = volto(q * 0.24, 0.0, q * math.pi / 2)
        chiocciola(ME, -q * 0.42, 5.98, 0.21, 0.0, 0.03, -q, 1.4, 0.26)
        kit.frame[:] = prima
    for i in range(5):
        tube(FI, (-0.19 + 0.095 * i, 6.18, 0.56), (-0.19 + 0.095 * i, 5.82, 0.62), 0.035, 0.045, seg=5)
    posa(FI, S_["testina"], 0.0, 6.34, 0.50, 0.62)
    posa(FI, S_["busto"], 0.0, 6.44, 0.48, 1.02)
    corsa(ME, [(-0.32, -0.25), (-0.32, 0.56), (0.32, 0.56), (0.32, -0.25)], [(0.0, 6.94), (0.04, 6.98), (0.10, 7.02), (0.10, 7.10), (0.02, 7.14)], -0.3)
    lathe(ME, 0, 0.26, 7.12, [(0.0, 0.26), (0.06, 0.24), (0.14, 0.17), (0.20, 0.13)], seg=12)
    for q in (-1, 1):
        rotolo(FI, q * 0.20, 7.24, 0.08, 0.20, 0.38, q, 0.03)
    lathe(FI, 0, 0.26, 7.30, [(0.0, 0.12), (0.07, 0.22), (0.20, 0.31), (0.34, 0.31), (0.44, 0.24), (0.48, 0.26)], seg=24, folds=(8, 0.16, 9.0))
    scultura_attorno(FI, 0, 0.26, 7.40, 0.27, 7, 0.24)
    scultura.mazzo(FI, B_["alloro"], 0, 0.26, 7.74, 8.42, 0.21, 2.0 + s, bocciolo=0.066)


def edicola(sol):
    """la nicchia sopra la porta, fra due coppie di lesene sottili; frontone a gradini coi vasetti e lo stemma in mezzo."""
    o, r, z0, zi = 0.30, 0.56, 6.02, 7.78
    f = Filo(giro(RM + o, -0.40, 0.40, 12))
    corsa(ME, giro(RM + 0.20, -0.42, 0.42, 14), [(0.10, 5.72), (0.10, 5.86), (0.05, 5.90), (0.05, 5.98), (0.0, 6.02)], -0.5)
    prima = volto(0, C0 + RM + o - 0.02, 0.0)
    arco_muro(ME, 0, zi, r, -0.92, 0.92, 8.52, -0.5, 0.0, n=14)
    for q in (-1, 1):
        box(ME, *sorted((q * r, q * 0.92)), 5.98, zi, -0.5, 0.0)
        for a, b, e in ((r, r + 0.07, 0.04), (0.74, 0.80, 0.03), (0.86, 0.92, 0.06)):
            box(ME, *sorted((q * a, q * b)), 6.0, zi if a < 0.6 else 8.4, -0.1, e)
        posa(FI, B_["girale"], q * 0.70, 7.80, 0.02, 0.30, q)
        for k in range(3):                                 # il fiore che pende all'imposta
            posa(FI, B_["fiore"], q * (0.70 - 0.02 * k), 7.58 - 0.17 * k, 0.03, 0.30 - 0.05 * k)
    arco(ME, 0, zi, r, r, 0.12, -0.05, 0.05, n=18)
    conca(M, 0, r, z0, zi, 0.46, ME)
    posa(FI, S_["testina"], 0.0, 7.62, -0.30, 0.60)
    for a in (-0.55, 0.0, 0.55):
        posa(FI, B_["alloro"], 0.10 * a, 7.38, -0.34, 0.40, 1, giro=-math.pi / 2 + a)
    prisma(FI, [(-0.10, 8.30), (0.10, 8.30), (0.15, 8.56), (-0.15, 8.56)], 0.0, 0.18)
    rotolo(FI, 0.0, 8.42, 0.09, 0.1, 0.22, 1, 0.03)
    box(ME, -0.90, 0.90, 5.96, 6.03, -0.46, 0.07)
    kit.frame[:] = prima
    for s in (-1, 1):
        for x, w in ((1.04, 0.115), (1.42, 0.115)):
            t = f.a_x(x)
            prima = f.volto(t if s > 0 else f.lungo - t)
            box(ME, -w, w, 6.0, 8.30, -0.4, 0.06)
            box(ME, -w - 0.03, w + 0.03, 6.0, 6.18, -0.4, 0.09)
            box(ME, -w - 0.03, w + 0.03, 8.04, 8.10, -0.4, 0.09)
            for q in (-1, 1):
                rotolo(FI, q * w * 0.8, 8.06, 0.045, 0.0, 0.10, q, 0.02)
            box(ME, -w - 0.03, w + 0.03, 8.12, 8.34, -0.4, 0.08)
            box(FI, -w, w, 7.38, 7.62, 0.0, 0.085)
            posa(FI, B_["fiore"], 0.0, 7.50, 0.08, 0.26)
            for k in range(9):
                posa(FI, B_["alloro"], 0.0, 6.30 + 0.125 * k, 0.05, 0.26, 1, giro=-math.pi / 2)
            kit.frame[:] = prima
    m = giro(RM + o + 0.03, -0.355, 0.355, 14)
    corsa(ME, m, [(0.0, 8.32), (0.04, 8.36), (0.04, 8.44), (0.10, 8.50), (0.16, 8.54), (0.16, 8.60)], -0.5)
    corsa(SC, m, [(0.16, 8.59), (0.19, 8.61), (0.19, 8.67), (0.05, 8.71)], -0.5)
    for s in (-1, 1):
        t = f.a_x(1.10)
        prima = f.volto(t if s > 0 else f.lungo - t)
        w0, w1 = X(s, -0.10, 0.62)
        blocco(ME, -0.34, 0.34, 0.05, [(0.0, 8.32), (0.04, 8.36), (0.04, 8.44), (0.10, 8.50), (0.16, 8.54), (0.16, 8.67)], -0.4)
        prisma(ME, [(-s * 0.34, 8.68), (s * 0.62, 8.68), (s * 0.46, 8.74), (s * 0.36, 8.84), (s * 0.30, 9.04), (-s * 0.18, 9.04), (-s * 0.18, 8.88), (-s * 0.34, 8.82)], -0.35, 0.0)
        blocco(ME, -0.25, 0.25, 0.02, [(0.0, 9.0), (0.05, 9.05), (0.05, 9.12), (0.10, 9.15), (0.10, 9.20)], -0.35)
        rotolo(FI, -s * 0.52, 8.82, 0.12, -0.3, 0.02, s, 0.04)
        nastro(FI, curva([(-s * 0.42, 8.86), (-s * 0.30, 8.72), (-s * 0.62, 8.72), (-s * 0.74, 8.70)], 4), 0.07, -0.3, 0.04)
        lathe(FI, 0, -0.10, 9.20, [(0.0, 0.13), (0.05, 0.08), (0.08, 0.09), (0.15, 0.18), (0.27, 0.23), (0.34, 0.20), (0.36, 0.23), (0.40, 0.22), (0.44, 0.10), (0.50, 0.03)], seg=24, folds=(8, 0.13, 0.35))
        kit.frame[:] = prima
    posa(FI, S_["stemma"], 0.0, 9.12, C0 + RM + 0.28, 0.98)
    prima = volto(0, C0 + RM, 0.0)
    prisma(M, [(-0.40, 8.65), (0.40, 8.65), (0.34, 9.7), (-0.34, 9.7)], -0.1, 0.34)
    kit.frame[:] = prima


# ---- attico e ordine alto ------------------------------------------------------------------------------------------------
def attico(sol):
    sol(True)
    muro_curvo(MA, ATT_C, 10.7, Z_ATT, -1.2)
    for s in (-1, 1):
        muro_curvo(MA, due([(2.9, 2.02), (3.98, 1.40)], s), 10.7, Z_ATT, -1.2)
        muro_curvo(MA, due(ATT_L, s), 10.7, Z_ATT, -1.2)
        muro_curvo(MA, due([(6.12, 0.15), (7.05, -0.05)], s), 10.7, Z_ATT, -1.6)
        prima = sulla(s, CX, CD, GC)
        box(MA, -0.47, 0.47, 10.7, Z_ATT, -1.2, 0.33)
        kit.frame[:] = prima
        prima = sulla(s, 6.68, 0.38, GA)
        box(MA, -0.46, 0.46, 10.7, Z_ATT, -1.2, 0.0)
        kit.frame[:] = prima
    # il piano sopra il cornicione
    for pl in (giro(RM, -AM - 0.10, AM + 0.10, 20), allunga(FIANCO, 0.55, 0.9), specchio(allunga(FIANCO, 0.55, 0.9))):
        muro_curvo(TT, scultura.scosta(pl, 0.98), 10.72, 10.93, -1.0)
    sol(False)
    for mat, pr in ((MB, CATT), (SC, CATS)):
        corsa(mat, ATT_C, pr, -0.4)
        for s in (-1, 1):
            corsa(mat, due(ATT_L, s), pr, -0.3)
            prima = sulla(s, CX, CD, GC)
            blocco(mat, -0.47, 0.47, 0.33, pr, -0.4)
            kit.frame[:] = prima
            prima = sulla(s, 6.68, 0.38, GA)
            blocco(mat, -0.46, 0.46, 0.0, pr, -0.4)
            kit.frame[:] = prima
    for s in (-1, 1):                                      # filetto a metà e zoccoletto
        corsa(MB, due(ATT_L, s), [(0.015, 12.02), (0.015, 12.06)], -0.1)
        prima = sulla(s, CX, CD, GC)
        blocco(MB, -0.47, 0.47, 0.33, [(0.08, 10.90), (0.08, 11.05), (0.0, 11.12)], -0.4)
        kit.frame[:] = prima
        prima = sulla(s, 6.68, 0.38, GA)
        blocco(MB, -0.46, 0.46, 0.0, [(0.08, 10.90), (0.08, 11.05), (0.0, 11.12)], -0.4)
        kit.frame[:] = prima


ONDA = [(0.0, 0.02), (0.10, 0.12), (0.22, 0.17), (0.34, 0.06), (0.46, -0.24), (0.58, -0.62), (0.70, -1.02), (0.82, -1.27), (0.92, -1.36), (1.0, -1.36)]


def alza(t):
    """quanto sale o scende il cornicione alto nella campata laterale (t da 0, alla lesena, a 1, all'angolo)."""
    for (a, p), (b, q) in zip(ONDA, ONDA[1:]):
        if t <= b + 1e-9:
            return p + (q - p) * (t - a) / (b - a)
    return ONDA[-1][1]


COR2 = [(0.0, 18.60), (0.05, 18.66), (0.05, 18.72), (0.02, 18.74), (0.02, 18.92), (0.14, 18.95), (0.18, 19.02), (0.24, 19.05), (0.36, 19.06), (0.36, 19.18), (0.40, 19.20)]
CIM2 = [(0.40, 19.19), (0.46, 19.24), (0.46, 19.31), (0.20, 19.38)]


def ordine_alto(sol):
    r = 0.80                                               # luce dell'arco di mezzo
    seg = lambda a, b: [(a + (b - a) * i / 6, du(a + (b - a) * i / 6)) for i in range(7)]
    sol(True)
    for a, b, z0, z1 in ((-2.98, -2.5, 12.5, 14.88), (-1.31, -r, 12.5, 14.88), (r, 1.31, 12.5, 14.88), (2.5, 2.98, 12.5, 14.88), (-2.98, -r, 14.86, 15.60), (r, 2.98, 14.86, 15.60)):
        muro_curvo(MA, seg(a, b), z0, z1, -0.4)
    muro_curvo(MA, ALTO_C, 15.58, 19.2, -0.4)
    box(MA, -3.1, 3.1, 10.8, 19.2, -1.35, -0.38)
    sol(False)
    arco_muro(MA, 0, 14.72, r, -r, r, 15.62, -0.4, du(0.3), n=14)
    finestrone()
    for s in (-1, 1):
        campata_alta(s, sol)
    for z in (17.98, 17.80, 17.64, 17.42):                        # i filetti incisi sotto il cornicione
        corsa(MB, [p for p in ALTO_C if abs(p[0]) < 2.7], [(0.018, z), (0.018, z + 0.035)], -0.1)
    for s in (-1, 1):
        x = s * 2.42
        prima = volto(x, du(x), -s * math.atan(0.14 * 2.42))
        for a, k in ((0.0, 0.40), (2.1, 0.34), (-2.1, 0.34)):
            posa(MB, B_["alloro"], 0.10 * math.cos(a), 17.12 + 0.12 * math.sin(a), 0.0, k, 1, giro=a)
        kit.frame[:] = prima
    f = Filo(ALTO_C)
    corsa(MB, ALTO_C, COR2, -0.6)
    corsa(SC, ALTO_C, CIM2, -0.6)
    dent(f, MB, 18.76, 18.91, 0.0, 0.12, 0.135)


def finestrone():
    """la serliana: arco di mezzo e due vani rettangolari, strombati, sotto una cornice che s'inarca con tre vasetti."""
    r, zi = 0.80, 14.72
    f = du(0.0)
    n = 16
    arcata = lambda q, z0: [(-q, z0)] + [(-q * math.cos(math.pi * i / n), zi + q * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(q, z0)]
    anello(MA, arcata(0.56, 12.6), arcata(r, 12.6), [(0.0, -0.16), (1.0, f + 0.02), (1.0, -0.20)])
    prisma(VE, arcata(0.58, 12.6), -0.30, -0.12)
    for x in (-0.28, 0.0, 0.28):
        box(FE, x - 0.015, x + 0.015, 12.6, zi + math.sqrt(0.56 ** 2 - x * x), -0.12, -0.09)
    for k in range(9):
        z = 12.75 + 0.30 * k
        w = 0.56 if z < zi else math.sqrt(max(0.0, 0.56 ** 2 - (z - zi) ** 2))
        box(FE, -w, w, z - 0.012, z + 0.012, -0.12, -0.09)
    arco(MB, 0, zi, r, r, 0.17, f - 0.1, f + 0.10, n=n)
    arco(MB, 0, zi, r + 0.05, r + 0.05, 0.05, f, f + 0.14, n=n)
    for s in (-1, 1):
        # vano rettangolare
        d0 = du(1.9)
        fuori, dentro = [(1.31, 12.6), (2.5, 12.6), (2.5, 14.88), (1.31, 14.88)], [(1.50, 12.6), (2.22, 12.6), (2.22, 14.02), (1.50, 14.02)]
        if s < 0:
            fuori, dentro = [(-x, z) for x, z in fuori[::-1]], [(-x, z) for x, z in dentro[::-1]]
        anello(MA, dentro, fuori, [(0.0, 0.0), (1.0, d0 - 0.10), (1.0, -0.2)])
        box(VE, *X(s, 1.46, 2.26), 12.6, 14.06, -0.2, 0.03)
        for x in (1.74, 1.98):
            box(FE, *X(s, x - 0.012, x + 0.012), 12.6, 14.02, 0.03, 0.06)
        for z in (13.1, 13.5):
            box(FE, *X(s, 1.5, 2.22), z - 0.012, z + 0.012, 0.03, 0.06)
        for a, b in ((0.86, 1.25),):                       # lesena intagliata fra l'arco e il vano
            c = s * (a + b) / 2
            prima = volto(c, du(c), -math.atan(0.14 * c))
            w = (b - a) / 2
            box(MB, -w, w, 12.6, 14.60, -0.2, 0.05)
            corn(MB, -w + 0.03, w - 0.03, 12.72, 14.52, 0.05, 0.035, 0.03)
            for k in range(7):
                posa(FI, B_["alloro"], 0.05 * (1 if k % 2 else -1), 12.95 + 0.23 * k, 0.05, 0.40, 1, giro=math.pi / 2 + (0.5 if k % 2 else -0.5))
            box(MB, -w - 0.04, w + 0.04, 14.58, 14.66, -0.2, 0.09)
            box(MB, -w - 0.07, w + 0.07, 14.66, 14.76, -0.2, 0.13)
            kit.frame[:] = prima
        for a, b in ((1.27, 1.34), (2.47, 2.60)):
            box(MB, *X(s, a, b), 12.6, 14.90, du(a) - 0.3, du(b) + 0.05)
        box(MB, *X(s, 1.28, 2.60), 14.84, 14.94, 0.5, du(2.2) + 0.08)
        # fregio con mascherone, sui vani
        for x, k in ((1.52, -1), (2.28, 1)):
            prima = volto(s * x, du(x), -s * math.atan(0.14 * x))
            posa(FI, B_["girale"], 0.0, 15.22, 0.0, 0.62, s * k)
            posa(FI, B_["girale"], 0.10 * s * k, 15.12, 0.0, 0.44, -s * k)
            kit.frame[:] = prima
        prima = volto(s * 1.90, du(1.9), -s * math.atan(0.14 * 1.9))
        posa(FI, S_["testina"], 0.0, 15.10, 0.06, 0.66)
        kit.frame[:] = prima
        for i in range(4):                                 # fogliame fra l'archivolto e la cornice
            a = math.pi / 2 - s * (0.30 + 0.26 * i)
            q = 1.10 + 0.10 * math.sin(i)
            posa(FI, B_["girale"], q * math.cos(a), zi + q * math.sin(a), du(0.8) + 0.02, 0.34, s, giro=a - math.pi / 2)
    prisma(FI, [(-0.10, 15.42), (0.10, 15.42), (0.15, 15.90), (-0.15, 15.90)], f, f + 0.24)
    rotolo(FI, 0, 15.74, 0.10, f + 0.1, f + 0.28, 1, 0.03)
    # cornice: dritta sui vani, inarcata in mezzo
    R, zc = 1.34, 14.82
    a0 = math.asin((15.52 - zc) / R)
    x0 = R * math.cos(a0)
    linea = [(-2.78, 15.52), (-2.3, 15.52), (-1.8, 15.52)] + [(R * math.cos(a), zc + R * math.sin(a)) for a in (math.pi - a0 - (math.pi - 2 * a0) * i / 14 for i in range(15))] + [(1.8, 15.52), (2.3, 15.52), (2.78, 15.52)]
    sagoma(MB, linea, [(-0.10, 0.04), (-0.04, 0.06), (0.0, 0.08), (0.08, 0.09), (0.11, 0.20), (0.18, 0.24), (0.22, 0.24)], du, -0.1)
    sagoma(CO, linea, [(0.21, 0.24), (0.24, 0.29), (0.29, 0.29), (0.33, 0.10)], du, -0.1)
    ld = Filo(linea)
    for i in range(48):
        x, z, nx, nz = ld.in_(ld.lungo * (i + 0.5) / 48)
        box(MB, x + nx * 0.04 - 0.028, x + nx * 0.04 + 0.028, z + nz * 0.04 - 0.035, z + nz * 0.04 + 0.035, du(x) + 0.06, du(x) + 0.155)
    for x, z, k in ((0.0, 16.48, 1.12), (-1.86, 15.84, 1.0), (1.86, 15.84, 1.0)):     # vasetti e fronde
        d = du(x) + 0.12
        for q in (-1, 1):
            rotolo(FI, x + q * 0.17 * k, z + 0.09, 0.09 * k, d - 0.10, d + 0.06, q, 0.03)
            nastro(FI, curva([(x + q * 0.10 * k, z + 0.20), (x + q * 0.26 * k, z + 0.34), (x + q * 0.34 * k, z + 0.18), (x + q * 0.50 * k, z + 0.12)], 4), 0.07, d - 0.10, d + 0.04)
            posa(FI, B_["fiore"], x + q * 0.40 * k, z + 0.24, d, 0.34)
        lathe(FI, x, d, z, [(0.0, 0.13 * k), (0.10 * k, 0.07 * k), (0.20 * k, 0.09 * k), (0.34 * k, 0.19 * k), (0.48 * k, 0.20 * k), (0.54 * k, 0.15 * k)], seg=16, folds=(6, 0.12, 9.0))
        scultura.mazzo(FI, B_["alloro"], x, d, z + 0.52 * k, z + 1.06 * k, 0.21 * k, x, bocciolo=0.066)
    for s in (-1, 1):
        for x, z, g in ((0.55, 16.38, -0.5), (0.95, 16.08, -0.9), (1.30, 15.86, -0.1), (2.25, 15.88, 0.1), (2.55, 15.90, 0.5)):
            posa(FI, B_["girale"], s * x, z + 0.06, du(x) + 0.08, 0.60, s, giro=s * g)


def campata_alta(s, sol):
    f = Filo(due(ALTO_L, s))
    fr = [(t if s > 0 else f.lungo - t) / f.lungo for t in f.l]
    dz = [alza(t) for t in fr]
    sol(True)
    onda(MA, f.pl, [(0.0, 16.0, 0.0), (0.0, 19.25, 1.0)], dz, -1.6)
    tn = TNA if s > 0 else f.lungo - TNA
    muro_curvo(MA, f.pl, 12.5, 13.96, -1.6)
    for a, b in ((0.0, tn - 0.38), (tn + 0.38, f.lungo)):
        muro_curvo(MA, f.tratto(a, b), 13.94, 16.02, -1.6)
    prima = sulla(s, 6.62, -0.10, GA)
    box(MA, -0.42, 0.42, 12.5, 17.85, -1.6, 0.0)
    kit.frame[:] = prima
    prima = sulla(s, 3.36, 1.48, GC)
    box(MA, -0.60, 0.60, 12.5, 19.2, -1.6, -0.12)
    box(MB, -0.40, 0.40, 12.5, 19.1, -1.4, 0.0)
    kit.frame[:] = prima
    sol(False)
    for mat, pr in ((MB, COR2), (SC, CIM2)):
        onda(mat, f.pl, pr, dz, -0.7)
    n = round(f.lungo / 0.135)
    for i in range(n):
        t = f.lungo * (i + 0.5) / n
        z = alza(t / f.lungo if s > 0 else 1 - t / f.lungo)
        prima = f.volto(t)
        box(MB, -0.039, 0.039, 18.76 + z, 18.91 + z, 0.0, 0.12)
        kit.frame[:] = prima
    # lesena ionica, col suo pezzo di cornicione e il pinnacolo
    prima = sulla(s, 3.36, 1.48, GC)
    blocco(MB, -0.40, 0.40, 0.0, [(0.10, 12.60), (0.10, 12.84), (0.13, 12.88), (0.13, 12.96), (0.05, 13.02), (0.08, 13.08), (0.08, 13.14), (0.0, 13.22)], -0.3)
    for i in range(8):
        x = -0.35 + 0.1 * i
        box(MB, x - 0.018, x + 0.018, 13.24, 17.36, 0.0, 0.045)
    box(MB, -0.40, 0.40, 17.36, 17.44, -0.3, 0.05)
    box(MB, -0.42, 0.42, 17.44, 17.62, -0.3, 0.09)
    for i in range(6):
        tube(FI, (-0.22 + 0.088 * i, 17.60, 0.11), (-0.22 + 0.088 * i, 17.48, 0.09), 0.036, 0.024, seg=5)
    for q in (-1, 1):
        rotolo(MB, q * 0.42, 17.50, 0.16, -0.12, 0.13, q, 0.04)
    box(MB, -0.50, 0.50, 17.64, 17.72, -0.3, 0.14)
    blocco(MB, -0.40, 0.40, 0.02, [(0.0, 17.70), (0.0, 17.92), (0.05, 17.96), (0.08, 18.02), (0.08, 18.10), (0.0, 18.14), (0.0, 18.62)], -0.4)
    blocco(MB, -0.44, 0.44, 0.0, COR2, -0.6)
    blocco(SC, -0.44, 0.44, 0.0, CIM2, -0.6)
    dentelli(MB, -0.46, 0.46, 18.76, 18.91, 0.0, 0.12, 0.135)
    kit.frame[:] = prima
    # pilastrino d'angolo: cornicione, capitello, nastro, riccio e nappe
    prima = sulla(s, 6.62, -0.10, GA)
    g = lambda pr: [(o, z - 1.36) for o, z in pr]
    blocco(MB, -0.42, 0.42, 0.0, g(COR2), -0.6)
    blocco(SC, -0.42, 0.42, 0.0, g(CIM2), -0.6)
    blocco(MB, -0.36, 0.36, 0.02, [(0.0, 16.98), (0.0, 17.28)], -0.4)
    dentelli(MB, -0.44, 0.44, 17.40, 17.55, 0.0, 0.12, 0.135)
    box(MB, -0.27, 0.27, 16.84, 17.0, -0.3, 0.12)
    box(FI, -0.22, 0.22, 16.36, 16.86, -0.3, 0.07)
    for q in (-1, 1):
        rotolo(FI, q * 0.24, 16.72, 0.12, -0.10, 0.14, q, 0.04)
        posa(FI, S_["foglia"], q * 0.12, 16.34, 0.06, 0.42)
    posa(FI, S_["testina"], 0.0, 16.64, 0.10, 0.42)
    box(MB, -0.17, 0.17, 14.30, 16.36, -0.2, 0.06)
    corn(MB, -0.15, 0.15, 14.40, 16.28, 0.06, 0.035, 0.03)
    for k in range(9):
        posa(FI, B_["alloro"], 0.03 * (1 if k % 2 else -1), 14.60 + 0.19 * k, 0.06, 0.34, 1, giro=math.pi / 2 + (0.5 if k % 2 else -0.5))
    lathe(MB, 0, 0.02, 13.86, [(0.0, 0.10), (0.10, 0.22), (0.24, 0.25), (0.40, 0.20), (0.52, 0.17)], seg=12)
    chiocciola(FI, 0.0, 14.10, 0.17, 0.22, 0.31, s, 1.4, 0.26)
    for k in range(3):
        posa(FI, B_["fiore"], 0.05 * (k - 1), 13.76 - 0.14 * k, 0.08, 0.34 - 0.05 * k)
    tube(FI, (0, 13.42, 0.08), (0, 13.20, 0.06), 0.08, 0.05, seg=6)
    box(MB, -0.30, 0.30, 12.64, 13.0, -0.3, 0.07)
    kit.frame[:] = prima
    prima = f.volto(tn)
    nicchia_alta(s)
    kit.frame[:] = prima


TNA = Filo(ALTO_L).a_x(4.96)


def nicchia_alta(s):
    """nicchietta con la conchiglia, fra festoni; cornice sopra e cartoccio sotto."""
    r, z0, zi = 0.36, 13.98, 15.52
    box(MB, -0.52, 0.52, 13.80, z0, -0.15, 0.10)
    arco_muro(MB, 0, zi, r, -0.52, 0.52, 16.36, -0.30, 0.10, n=12)
    for q in (-1, 1):
        box(MB, *sorted((q * r, q * 0.52)), z0, zi, -0.30, 0.10)
    conca(MA, 0, r, z0, zi, 0.34)
    for i in range(9):                                     # la conchiglia a raggi
        a = math.pi * (i + 0.5) / 9
        tube(MB, (0.0, zi + 0.02, -0.26), (r * 0.94 * math.cos(a), zi + r * 0.94 * math.sin(a), 0.03), 0.018, 0.056, seg=5)
    arco(MB, 0, zi, r, r, 0.07, 0.10, 0.16, n=14)
    for q in (-1, 1):
        box(MB, *sorted((q * r, q * (r + 0.07))), z0, zi, 0.10, 0.16)
        box(MB, *sorted((q * 0.50, q * 0.60)), 14.0, 15.7, -0.1, 0.07)
        for k in range(8):                                 # festone di fianco
            posa(FI, B_["alloro"], q * (0.70 - 0.015 * k), 15.55 - 0.20 * k, 0.03, 0.40 - 0.02 * k, 1, giro=-math.pi / 2 + q * 0.4 * (1 if k % 2 else -1))
        rotolo(FI, q * 0.66, 15.80, 0.12, 0.0, 0.12, q, 0.04)
        posa(FI, B_["girale"], q * 0.30, 16.12, 0.10, 0.46, q)
        rotolo(FI, q * 0.42, 13.46, 0.17, 0.0, 0.14, -q, 0.05)
        nastro(FI, curva([(q * 0.60, 13.52), (q * 0.66, 13.74), (q * 0.48, 13.86), (q * 0.30, 13.80)], 4), 0.09, 0.0, 0.13)
        posa(FI, S_["foglia"], q * 0.30, 16.62, 0.10, 0.30)
        nastro(FI, curva([(q * 0.10, 16.72), (q * 0.26, 16.90), (q * 0.46, 16.78), (q * 0.60, 16.66)], 4), 0.08, 0.0, 0.16)
    posa(FI, S_["testina"], 0.0, 16.08, 0.12, 0.60)
    corsa(MB, [(-0.58, -0.05), (-0.58, 0.12), (0.58, 0.12), (0.58, -0.05)], [(0.0, 16.34), (0.03, 16.38), (0.05, 16.44), (0.12, 16.48), (0.12, 16.55), (0.05, 16.60)], -0.15)
    posa(FI, B_["fiore"], 0.0, 16.92, 0.10, 0.44)
    posa(FI, S_["testina"], 0.0, 13.56, 0.10, 0.62)
    box(MB, -0.40, 0.40, 13.84, 13.98, -0.1, 0.20)
    posa(FI, B_["alloro"], 0.0, 13.20, 0.05, 0.50, 1, giro=-math.pi / 2)


# ---- coronamento ---------------------------------------------------------------------------------------------------------
def coronamento(sol):
    d = 0.96                                               # filo del fastigio, sul cornicione concavo
    mezzo = [(0.0, 22.00), (0.30, 21.97), (0.58, 21.86), (0.80, 21.68), (0.98, 21.46), (1.10, 21.38), (1.30, 21.36)]
    spalla = [(1.24, 21.30), (1.22, 20.90), (1.26, 20.45), (1.42, 20.02), (1.70, 19.66), (2.05, 19.44), (2.45, 19.34)]
    sol(True)
    prisma(MA, [(-x, z) for x, z in spalla[::-1]] + [(-x, z) for x, z in mezzo[::-1]] + mezzo[1:] + spalla + [(2.45, 19.2), (-2.45, 19.2)], d - 0.62, d)
    sol(False)
    for s in (-1, 1):
        nastro(MB, curva([(s * x, z) for x, z in spalla[1:]], 3), 0.10, d - 0.66, d + 0.06)
        rotolo(FI, s * 1.32, 20.62, 0.10, d - 0.2, d + 0.10, s, 0.03)
        for k in range(5):
            posa(FI, B_["alloro"], s * 1.14, 19.92 + 0.27 * k, d, 0.40, 1, giro=math.pi / 2 + s * 0.3)
    linea = [(-x, z) for x, z in mezzo[::-1]] + mezzo[1:]
    linea = [(-1.62, 21.34)] + linea + [(1.62, 21.34)]
    sagoma(MB, linea, [(-0.06, 0.05), (0.0, 0.08), (0.06, 0.09), (0.10, 0.18), (0.17, 0.24), (0.21, 0.24)], d, -0.62)
    sagoma(SC, linea, [(0.20, 0.24), (0.24, 0.30), (0.30, 0.30), (0.34, 0.12)], d, -0.62)
    # lapide con la cornice di foglie
    lap = lambda e: [(-0.92 - e, 19.72 - e), (0.92 + e, 19.72 - e), (0.92 + e, 20.92 + e)] + [(0.62, 20.96 + e), (0.34, 21.20 + e), (0.0, 21.32 + e), (-0.34, 21.20 + e), (-0.62, 20.96 + e)] + [(-0.92 - e, 20.92 + e)]
    prisma(LA, lap(0.0), d - 0.05, d + 0.03)
    g = lap(0.06)
    fl = Filo(g + g[:1])
    n = 40
    for i in range(n):
        x, z, _, _ = fl.in_(fl.lungo * (i + 0.5) / n)
        x2, z2, _, _ = fl.in_(min(fl.lungo, fl.lungo * (i + 0.5) / n + 0.05))
        posa(FG, B_["alloro"], x, z, d + 0.02, 0.56, 1, giro=math.atan2(z2 - z, x2 - x))
    for j in range(7):                                     # l'iscrizione: solo il segno delle righe
        x = -0.78 + 0.12 * (j % 2)
        k = 0
        while x < 0.70 - 0.12 * (j % 2):
            w = 0.10 + 0.09 * abs(math.sin(3.1 * j + 1.7 * k))
            for u in range(max(2, round(w / 0.045))):
                box(FG, x + 0.045 * u, x + 0.045 * u + 0.016, 20.86 - 0.155 * j, 20.94 - 0.155 * j, d + 0.028, d + 0.036)
            x += w + 0.07
            k += 1
    for q in (-1, 1):
        rotolo(FG, q * 1.80, 21.62, 0.16, d - 0.4, d + 0.22, q, 0.05)
        nastro(FG, curva([(q * 1.62, 21.70), (q * 1.70, 21.90), (q * 1.82, 22.02), (q * 1.74, 22.14)], 4), 0.13, d - 0.35, d + 0.18)
        lathe(FG, q * 1.28, d - 0.05, 21.70, [(0.0, 0.14), (0.08, 0.09), (0.16, 0.16), (0.26, 0.16), (0.36, 0.10), (0.44, 0.12), (0.62, 0.02)], seg=8)
        rotolo(FG, q * 0.20, 22.42, 0.13, d - 0.25, d + 0.05, q, 0.04)
        posa(FG, B_["girale"], q * 0.52, 22.26, d - 0.05, 0.50, q)
    posa(FG, S_["testina"], 0.0, 22.44, d + 0.02, 0.66)
    croce(d - 0.20)
    for s in (-1, 1):
        prima = sulla(s, 3.36, 1.30, GC)
        pinnacolo()
        kit.frame[:] = prima
        prima = sulla(s, 6.52, -0.22, GA)
        obelisco()
        kit.frame[:] = prima


def croce(d):
    """croce di ferro a trifogli: due montanti e due traverse sottili."""
    z0, zc, zt, w, b = 22.3, 23.72, 24.40, 0.105, 0.62
    e = 0.012
    for q in (-1, 1):
        box(FE, q * w - e, q * w + e, z0, zt, d - e, d + e)
        box(FE, -b, b, zc + q * w - e, zc + q * w + e, d - e, d + e)
    for cx, cz, a in ((0, zt, math.pi / 2), (b, zc, 0.0), (-b, zc, math.pi)):
        for t in (-1, 0, 1):
            ox, oz = cx + 0.13 * math.cos(a) * (1.35 if t == 0 else 0.5) - t * 0.15 * math.sin(a), cz + 0.13 * math.sin(a) * (1.35 if t == 0 else 0.5) + t * 0.15 * math.cos(a)
            m = a + t * 1.25
            nastro(FE, [(ox + 0.115 * math.cos(m + u), oz + 0.115 * math.sin(m + u)) for u in (-1.75 + 3.5 * i / 7 for i in range(8))], 0.022, d - e, d + e)
    for z in (22.62, 22.86):
        arco(FE, 0, z, 0.085, 0.085, 0.025, d - e, d + e, n=10, t1=2 * math.pi)
    tube(FE, (-0.10, 23.5, d), (-0.42, 22.2, d - 0.1), 0.012, seg=4)


def pinnacolo():
    """dado con le volute, vasetto e puntale, sopra la lesena ionica."""
    z = 19.36
    box(MB, -0.52, 0.52, z, z + 0.10, -0.42, 0.42)
    box(MB, -0.28, 0.28, z + 0.08, z + 0.74, -0.28, 0.28)
    for k in range(4):
        prima = volto(0, 0, k * math.pi / 2)
        corn(MB, -0.24, 0.24, z + 0.12, z + 0.70, 0.28, 0.04, 0.03)
        if k != 2:
            posa(FI, S_["testina"], 0.0, z + 0.48, 0.28, 0.34)
            posa(FI, B_["fiore"], 0.0, z + 0.26, 0.28, 0.30)
        kit.frame[:] = prima
    for q in (-1, 1):
        nastro(MB, curva([(q * 0.50, z + 0.10), (q * 0.32, z + 0.26), (q * 0.40, z + 0.50), (q * 0.32, z + 0.66)], 5), 0.12, -0.14, 0.16)
        rotolo(MB, q * 0.46, z + 0.18, 0.11, -0.14, 0.18, q, 0.03)
        rotolo(MB, q * 0.40, z + 0.62, 0.10, -0.14, 0.18, -q, 0.03)
        posa(FG, B_["fiore"], q * 0.54, z + 0.36, 0.06, 0.24)
        rotolo(FG, q * 0.44, z + 0.96, 0.12, -0.20, 0.22, q, 0.04)
        nastro(FG, curva([(q * 0.30, z + 1.00), (q * 0.34, z + 1.16), (q * 0.24, z + 1.24)], 4), 0.10, -0.16, 0.18)
    corsa(SC, [(-0.30, 0.0), (-0.30, 0.30), (0.30, 0.30), (0.30, -0.30), (-0.30, -0.30), (-0.30, -0.02)], [(0.0, z + 0.72), (0.05, z + 0.76), (0.12, z + 0.80), (0.12, z + 0.88), (0.0, z + 0.92)], -0.29)
    box(FG, -0.24, 0.24, z + 0.86, z + 1.16, -0.24, 0.24)
    lathe(FG, 0, 0, z + 1.14, [(0.0, 0.22), (0.05, 0.26), (0.10, 0.17), (0.18, 0.14), (0.28, 0.23), (0.42, 0.25), (0.54, 0.17), (0.60, 0.22), (0.74, 0.23), (0.80, 0.15)], seg=16, folds=(6, 0.10, 9.0))
    scultura_attorno(FG, 0, 0, z + 1.42, 0.22, 6, 0.30)
    lathe(FG, 0, 0, z + 1.92, [(0.0, 0.14), (0.04, 0.09), (0.50, 0.055), (0.54, 0.10), (0.62, 0.10), (0.78, 0.01)], seg=6)


def scultura_attorno(mat, x, d, z, r, n, k):
    for i in range(n):
        prima = volto(x, d, 2 * math.pi * i / n)
        posa(mat, B_["fiore"], 0.0, z, r, k)
        kit.frame[:] = prima


def obelisco():
    z = 17.98
    box(MB, -0.42, 0.42, z, z + 0.10, -0.34, 0.34)
    box(MB, -0.24, 0.24, z + 0.08, z + 0.86, -0.22, 0.22)
    for q in (-1, 1):
        nastro(MB, curva([(q * 0.40, z + 0.10), (q * 0.27, z + 0.28), (q * 0.32, z + 0.52), (q * 0.24, z + 0.62)], 4), 0.09, -0.12, 0.12)
        rotolo(MB, q * 0.36, z + 0.17, 0.09, -0.12, 0.14, q, 0.03)
    posa(FI, B_["girale"], -0.05, z + 0.56, 0.22, 0.34, 1)
    posa(FI, B_["girale"], 0.05, z + 0.36, 0.22, 0.34, -1)
    corsa(SC, [(-0.24, 0.0), (-0.24, 0.22), (0.24, 0.22), (0.24, -0.22), (-0.24, -0.22), (-0.24, -0.02)], [(0.0, z + 0.82), (0.03, z + 0.86), (0.09, z + 0.90), (0.09, z + 0.98), (0.0, z + 1.02)], -0.21)
    lathe(FG, 0, 0, z + 1.0, [(0.0, 0.17), (0.10, 0.13), (1.02, 0.075), (1.06, 0.11), (1.16, 0.13), (1.26, 0.09), (1.32, 0.01)], seg=8)


def vasi():
    """i due grandi mazzi di fiori davanti alle lesene ioniche."""
    for s in (-1, 1):
        prima = sulla(s, CX - 0.06, CD - 0.03, GC)
        box(MB, -0.40, 0.40, 12.64, 12.86, -0.40, 0.30)
        box(MB, -0.36, 0.36, 12.86, 13.10, -0.40, 0.25)
        for q in (-1, 1):
            rotolo(FI, q * 0.26, 13.42, 0.19, -0.30, 0.18, q, 0.05)
            nastro(FI, curva([(q * 0.10, 13.24), (q * 0.20, 13.66), (q * 0.40, 13.76)], 4), 0.09, -0.3, 0.20)
        box(MB, -0.22, 0.22, 13.08, 13.70, -0.3, 0.10)
        posa(FI, S_["testina"], 0.0, 13.44, 0.12, 0.62)
        box(MB, -0.38, 0.38, 13.70, 13.80, -0.36, 0.24)
        lathe(FI, 0, -0.06, 13.80, [(0.0, 0.18), (0.06, 0.13), (0.14, 0.18), (0.30, 0.36), (0.50, 0.42), (0.66, 0.36), (0.72, 0.40)], seg=24, folds=(8, 0.12, 9.0))
        scultura_attorno(FI, 0, -0.06, 14.24, 0.40, 9, 0.34)
        scultura.mazzo(FI, B_["alloro"], 0, -0.06, 14.46, 16.42, 0.40, 1.0 + s, dietro=-0.4, bocciolo=0.078)
        kit.frame[:] = prima


# ---- corpo, sagrato -------------------------------------------------------------------------------------------------------
NAV = [(-4.2, -3.4), (4.2, -3.4), (6.0, -5.2), (6.0, -25.4), (4.6, -27.0), (-4.6, -27.0), (-6.0, -25.4), (-6.0, -5.2)]


def finestra(c, z0, z1, w):
    box(BU, c - w, c + w, z0, z1, 0.0, 0.02)
    for a, b, p, q in ((c - w - 0.16, c - w, z0 - 0.1, z1 + 0.16), (c + w, c + w + 0.16, z0 - 0.1, z1 + 0.16), (c - w, c + w, z1, z1 + 0.16)):
        box(FC, a, b, p, q, 0.0, 0.09)
    box(FC, c - w - 0.24, c + w + 0.24, z0 - 0.24, z0 - 0.08, 0.0, 0.16)
    for x in (-w / 3, w / 3):
        box(FE, c + x - 0.02, c + x + 0.02, z0, z1, 0.02, 0.04)
    for k in range(1, 4):
        z = z0 + (z1 - z0) * k / 4
        box(FE, c - w, c + w, z - 0.02, z + 0.02, 0.02, 0.04)


def corpo(sol):
    sol(True)
    box(FL, -7.05, 7.05, 0.0, 17.6, -1.75, -1.1)             # il dorso della facciata
    box(FL, -3.4, 3.4, 17.4, 19.2, -1.75, -0.9)
    lastra(FL, NAV[::-1], 10.0, 20.2)
    box(FL, -4.6, 4.6, 10.0, 17.6, -4.6, -1.6)
    box(FL, -8.0, 8.0, -SOGLIA, 11.4, -26.4, -1.7)          # cappelle ai lati
    box(FL, -7.5, 7.5, -SOGLIA, 16.6, -37.6, -26.0)         # presbiterio
    sol(False)
    chiuso = NAV[::-1]
    m = ((chiuso[-1][0] + chiuso[0][0]) / 2, (chiuso[-1][1] + chiuso[0][1]) / 2)
    giro_ = [m, *NAV[1:], NAV[0], m]
    cornice = [(0.0, 19.4), (0.10, 19.46), (0.10, 19.62), (0.30, 19.76), (0.34, 19.80), (0.34, 19.94), (0.04, 20.0), (0.04, 20.55), (0.10, 20.58), (0.10, 20.68)]
    corsa(FC, giro_, cornice, -0.3)
    lastra(TT, NAV[::-1], 20.18, 20.24)
    for x in (-3.0, 0.0, 3.0):
        box(FC, x - 0.05, x + 0.05, 20.22, 20.30, -26.4, -3.8)
    for d in (-6.5, -12.0, -17.5, -23.0):
        box(FC, -5.7, 5.7, 20.22, 20.30, d - 0.05, d + 0.05)
    box(TT, -7.7, 7.7, 11.38, 11.44, -26.3, -1.8)
    box(TT, -7.2, 7.2, 16.58, 16.64, -37.3, -26.3)
    for s in (-1, 1):
        # contrafforte che scende dietro la facciata
        prisma_lato(s, [(-1.7, 17.2), (-2.6, 16.6), (-5.6, 12.2), (-5.6, 11.3), (-1.7, 11.3)], 6.35, 6.95)
        prima = lato(s, 6.0, 0.0)
        for d in (-6.9, -12.4, -17.9, -23.4):
            box(FL, *sorted((-s * (d - 0.45), -s * (d + 0.45))), 11.3, 19.4, -0.1, 0.45)
        for d in (-9.65, -15.15, -20.65):
            finestra(-s * d, 14.6, 17.8, 0.80)
        kit.frame[:] = prima
        prima = lato(s, 8.0, 0.0)
        box(FC, *sorted((s * 1.7, s * 26.4)), 10.95, 11.30, -0.2, 0.20)
        box(FC, *sorted((s * 1.7, s * 26.4)), 11.30, 11.95, -0.25, 0.0)
        for d in (-6.9, -12.4, -17.9, -23.4):
            box(FL, *sorted((-s * (d - 0.35), -s * (d + 0.35))), -SOGLIA, 10.95, -0.1, 0.12)
        for d in (-9.65, -15.15, -20.65):
            finestra(-s * d, 6.6, 8.8, 0.65)
        kit.frame[:] = prima
        prima = lato(s, 7.5, 0.0)
        box(FC, *sorted((s * 26.0, s * 37.8)), 16.1, 16.5, -0.2, 0.22)
        box(FC, *sorted((s * 26.0, s * 37.8)), 16.5, 17.2, -0.25, 0.0)
        finestra(s * 32.0, 9.5, 12.5, 0.80)
        kit.frame[:] = prima
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx - 37.6 * nx, cy - 37.6 * ny, -ux, -uy, -nx, -ny]
    box(FC, -7.7, 7.7, 16.1, 16.5, -0.2, 0.22)
    box(FC, -7.5, 7.5, 16.5, 17.2, -0.25, 0.0)
    finestra(0.0, 9.0, 12.4, 0.9)
    for a in (-7.5, 6.6):
        box(FL, a, a + 0.9, -SOGLIA, 16.1, -0.1, 0.14)
    kit.frame[:] = prima


def prisma_lato(s, pts, x0, x1):
    """profilo (d, z) estruso lungo x."""
    a, b = X(s, x0, x1)
    area = sum(da * zb - db * za for (da, za), (db, zb) in zip(pts, pts[1:] + pts[:1]))
    kit.wedge(FL, a, b, pts if area < 0 else pts[::-1])


BORDO = [(-8.3, 4.7), (-7.0, 5.15), (-4.5, 5.45), (-1.5, 5.45), (1.5, 5.15), (4.5, 4.50), (7.0, 3.85), (8.3, 3.50)]


def sagrato(sol):
    """piattaforma coi tre gradini curvi e i due muri di chiusura con le porticine verdi."""
    pl = curva(BORDO, 3)
    sol(True)
    for j in range(3):
        e, z1 = 0.36 * (2 - j), -0.15 * (2 - j)
        q = scultura.scosta(pl, e)
        muro_curvo(GR, q, -SOGLIA - 0.05, z1 - 0.045, -1.0)
        muro_curvo(GR, scultura.scosta(pl, e + 0.03), z1 - 0.05, z1, -1.0)
    for x0, x1, zt, o in ((-10.4, -7.0, 4.4, 0.58), (7.0, 9.3, 4.2, 0.0)):
        box(FL, x0, x1, -SOGLIA, zt, -1.5, o - 0.9)
    sol(False)
    for x0, x1, zt, c, o in ((-10.4, -7.2, 4.4, -8.6, 0.58), (7.2, 9.3, 4.2, 8.35, 0.0)):
        prima = volto(0.0, o, 0.0)
        box(FC, x0, x1, zt - 0.02, zt + 0.16, -1.6, -0.78)
        for a, b in ((x0, c - 0.56), (c + 0.56, x1)):
            box(FC, a, b, -SOGLIA, 0.5, -1.0, -0.84)
        for k in range(3):                                 # i gradini della porticina, fuori dalla piattaforma
            box(GR, c - 0.62 - 0.12 * k, c + 0.62 + 0.12 * k, -SOGLIA - 0.05, -0.012 - 0.15 * k, -0.95, -0.45 + 0.30 * k)
        box(LV, c - 0.42, c + 0.42, -0.02, 2.05, -0.95, -0.87)
        for a, b, p, q in ((c - 0.56, c - 0.42, 0.0, 2.2), (c + 0.42, c + 0.56, 0.0, 2.2), (c - 0.42, c + 0.42, 2.05, 2.2)):
            box(FC, a, b, p, q, -0.95, -0.80)
        for z in (0.25, 1.15):
            corn(LV, c - 0.34, c + 0.34, z, z + 0.72, -0.87, 0.05, 0.03)
        kit.frame[:] = prima


# ---- figure --------------------------------------------------------------------------------------------------------------
def figure_nuove():
    fai = scultura.scolpisci
    # stemma dei Francescani: due braccia incrociate, cartoccio di volute, corona (largo 0,9, alto 1,45)
    q = [("t", (0, -0.05, 0.0), (0, -0.05, 0.12), 0.40, 0.37), ("t", (0, -0.24, 0.0), (0, -0.24, 0.11), 0.32, 0.29), ("t", (0, 0.42, 0.04), (0, 0.50, 0.05), 0.30, 0.36), ("t", (0, 0.50, 0.05), (0, 0.60, 0.05), 0.38, 0.40)]
    q += [("u", (0.38 * math.cos(t), 0.66, 0.05 + 0.24 * math.sin(t)), (0.060, 0.080, 0.060)) for t in (2 * math.pi * k / 14 for k in range(14))]
    for l, e in ((1, 0.0), (-1, 0.035)):
        q += [("c", (-l * 0.24, -0.34, 0.12 + e), (l * 0.10, 0.06, 0.13 + e), 0.075, 0.050), ("u", (l * 0.14, 0.11, 0.13 + e), (0.055, 0.075, 0.035)), ("c", (l * 0.13, 0.12, 0.13 + e), (l * 0.18, 0.22, 0.13 + e), 0.024, 0.018)]
        orlo = [(0.08, 0.40), (0.30, 0.38), (0.42, 0.20), (0.40, -0.05), (0.44, -0.28), (0.30, -0.50), (0.08, -0.60)]
        q += [("c", (l * xa, za, 0.08), (l * xb, zb, 0.08), 0.055, 0.055) for (xa, za), (xb, zb) in zip(orlo, orlo[1:])]
        q += [("t", (l * x, z, 0.0), (l * x, z, 0.19), r, r * 0.9) for x, z, r in ((0.20, 0.33, 0.12), (0.44, 0.26, 0.08), (0.45, -0.30, 0.09), (0.26, -0.55, 0.08))]
    S_["stemma"] = fai("lsm_stemma", q, 0.0130, 2400, 1)
    # mascherone del portale: faccia grottesca con baffi di foglie (alto 1)
    q = [("u", (0, 0.14, 0.02), (0.24, 0.27, 0.13)), ("u", (0, 0.06, 0.15), (0.055, 0.10, 0.07)), ("c", (-0.17, 0.20, 0.10), (-0.04, 0.17, 0.14), 0.040, 0.035), ("c", (0.17, 0.20, 0.10), (0.04, 0.17, 0.14), 0.040, 0.035),
         ("u", (-0.12, -0.02, 0.10), (0.075, 0.06, 0.06)), ("u", (0.12, -0.02, 0.10), (0.075, 0.06, 0.06)), ("c", (0, -0.12, 0.10), (0, -0.52, 0.05), 0.10, 0.035)]
    for l in (-1, 1):
        q += [("c", (l * 0.03, -0.08, 0.13), (l * 0.26, -0.16, 0.08), 0.045, 0.03), ("c", (l * 0.08, 0.32, 0.06), (l * 0.30, 0.46, 0.03), 0.07, 0.04), ("c", (l * 0.02, 0.36, 0.06), (l * 0.10, 0.56, 0.03), 0.06, 0.03),
              ("c", (l * 0.20, 0.10, 0.04), (l * 0.33, -0.02, 0.02), 0.06, 0.04), ("c", (l * 0.05, -0.22, 0.08), (l * 0.18, -0.42, 0.04), 0.05, 0.03)]
    S_["maschera"] = fai("lsm_maschera", q, 0.0140, 700, 1)
    q = [("c", (0, 0.0, 0.02), (0, 0.62, 0.08), 0.16, 0.18), ("c", (0, 0.62, 0.08), (0, 0.90, 0.26), 0.18, 0.12), ("c", (0, 0.90, 0.26), (0, 0.80, 0.38), 0.11, 0.06)]
    for l in (-1, 1):
        q += [("c", (0, 0.12 + 0.22 * k, 0.06), (l * (0.27 - 0.03 * k), 0.30 + 0.22 * k, 0.12 + 0.04 * k), 0.06, 0.045) for k in range(3)]
    S_["foglia"] = fai("lsm_foglia", q, 0.02, 110, 1)
    S_["testina"] = scultura.leggera("testina", 330)
    S_["grappolo"] = scultura.leggera("grappolo", 260)
    # testa di giovane coi riccioli, dalla mensola sopra il portale (alta 0,5)
    q = scultura.viso(0.0, 0.26, 0.04, 0.125) + [("c", (0, 0.0, 0.0), (0, 0.18, 0.02), 0.13, 0.07), ("c", (-0.13, 0.08, 0.02), (0.13, 0.08, 0.02), 0.07, 0.07)]
    q += [("u", (0.135 * math.cos(t), 0.29 + 0.11 * math.sin(t), 0.03), (0.050, 0.055, 0.06)) for t in (math.pi * k / 6 - 0.35 for k in range(8))]
    S_["busto"] = fai("lsm_busto", q, 0.0095, 620, 1)
    S_["testa"] = B_["testina_piccola"]


# ---- insieme -------------------------------------------------------------------------------------------------------------
def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    scultura.figure()
    scultura.santi()
    B_.update(scultura.bestiario())
    figure_nuove()
    muro_di_mezzo(sol)
    for s in (-1, 1):
        colonna(s, sol)
        fianco(s, sol)
        pilastro(s, sol)
    cornicione_di_mezzo()
    portale(sol)
    edicola(sol)
    attico(sol)
    ordine_alto(sol)
    vasi()
    coronamento(sol)
    corpo(sol)
    sagrato(sol)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.85, ",".join(m for m in kit.COLORS if m.startswith("lsm_") and m not in (FI, FG, ME, MB, SQ, PU, FE, FC, LP))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    conci = lambda v, m: ("conci", 256, 11, 5, v, 0.93, m)
    img = scultura.pietre_texture("lecce_smt_", 1667, {
        M: conci(0.030, 0.06), MA: conci(0.030, 0.06), FL: ("conci", 256, 13, 6, 0.050, 0.90, 0.07), ZO: ("conci", 256, 6, 3, 0.050, 0.88, 0.14),
        ME: rumore(0.05, 0.001), MB: rumore(0.05, 0.001), CO: rumore(0.09, 0.002), SC: rumore(0.18, 0.004), SQ: rumore(0.06, 0.001), PU: rumore(0.06, 0.001), FI: rumore(0.08, 0.002), FG: rumore(0.16, 0.004),
        FC: rumore(0.13, 0.004), TT: rumore(0.08, 0.004), GR: ("conci", 128, 3, 2, 0.06, 0.86, 0.10), LE: rumore(0.12, 0.006), LP: rumore(0.12, 0.006), VE: rumore(0.10, 0.0),
        BU: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), LA: rumore(0.10, 0.004), LV: rumore(0.10, 0.004)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
