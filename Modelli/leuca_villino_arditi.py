"""
Villino Luigi Arditi a Santa Maria di Leuca, lungomare Cristoforo Colombo (1889-1899, arch. Carlo Luigi Arditi), com'è oggi: casa bianca a un piano con
gli spigoli e le cornici di carparo, avancorpo con la veranda a mezza ellisse sotto un arco ribassato, terrazza, giardino fitto, pergola e muro di cinta.
Accanto il corpo beige con la lunetta e quello basso, fino al cortile di Villa Arditi. Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/leuca_villino_arditi.blend --python Modelli/leuca_villino_arditi.py [-- bozza]
    blender -b Modelli/leuca_villino_arditi.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto con la macchina ricostruita, pianta dalla carta, giardino dalle foto aeree (Tools/sorgenti/leuca_villino_arditi/misure.json). LEGGIMI.md.
Unità: metri; x lungo la facciata (0 = asse, positivo a destra di chi guarda dalla strada), d verso la strada (0 = filo dell'avancorpo), z dal terreno del
gioco nel punto del luogo (il marciapiede davanti al cancello sta a -2,1; il pavimento della casa a 1,10).
"""
import json
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402

import galatina_battenti as gbt  # noqa: E402
import leuca_colosso as lco  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import leuca_pia as lpi  # noqa: E402
import leuca_sangiovanni as lsg  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_battenti import pietra  # noqa: E402
from kit import box, lathe, prism, tube  # noqa: E402
from leuca_daniele import lato, pavimento, piana, scatola  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, lastra, nastro, solido  # noqa: E402

ID = "leuca_villino_arditi"
N, FILE = "lva_", "leuca_va_"
LAT = (-1, 1)

MU, CA, CO, CC, PI, BE, BC, PB, PS, LE, VE, NE, LA, PV, MS, MC, CI, TA, FE, TE, VT, FO = (N + n for n in (
    "intonaco", "carparo", "cornici", "coprimuro", "capitelli", "beige", "beige_chiaro", "persiane", "stecche", "legno", "verde", "nero", "lastrico", "chianche",
    "cinta", "cinta_scura", "cortile", "terra", "ferro", "telo", "vetro", "fronde"))
COF, FEF, PBF, FG = N + "cornici_fine", N + "ferro_fine", N + "persiane_fine", N + "foglie"
GEMELLI = {COF: CO, FEF: FE, PBF: PB, FG: FO}               # spariscono da lontano: li sostituiscono forme semplici
kit.COLORS.update({
    MU: (0.840, 0.845, 0.835), CA: (0.650, 0.515, 0.415), CO: (0.550, 0.435, 0.340), CC: (0.400, 0.380, 0.345), PI: (0.760, 0.660, 0.530), BE: (0.780, 0.685, 0.550), BC: (0.840, 0.780, 0.670),
    PB: (0.800, 0.815, 0.810), PS: (0.590, 0.610, 0.610), LE: (0.270, 0.140, 0.080), VE: (0.025, 0.205, 0.140), NE: (0.030, 0.030, 0.032), LA: (0.650, 0.640, 0.600), PV: (0.660, 0.620, 0.540),
    MS: (0.560, 0.440, 0.335), MC: (0.450, 0.415, 0.350), CI: (0.600, 0.585, 0.530), TA: (0.300, 0.235, 0.155), FE: (0.050, 0.052, 0.055), TE: (0.330, 0.340, 0.370), VT: (0.780, 0.770, 0.700),
    FO: (0.120, 0.190, 0.065)})
kit.COLORS[FG] = (0.190, 0.285, 0.090)
kit.TILE.update({MU: 5.0, CA: 3.0, CO: 2.0, CC: 1.6, PI: 1.5, BE: 4.0, BC: 2.0, PB: 1.0, PS: 0.9, LE: 1.0, VE: 1.0, NE: 1.0, LA: 4.0, PV: 2.6, MS: 3.2, MC: 1.6, CI: 1.6, TA: 2.0, FE: 1.0, TE: 2.0,
                 VT: 1.0, FO: 0.7, FG: 0.7})
for _a, _b in GEMELLI.items():
    kit.COLORS.setdefault(_a, kit.COLORS[_b])
    kit.TILE.setdefault(_a, kit.TILE[_b])
A, B = (-12.45, -5.0), (12.25, -5.0)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8") as _f:
    _T = json.load(_f)
_G = math.radians(_T["verso"])
_U, _V = (math.cos(_G), -math.sin(_G)), (-math.sin(_G), -math.cos(_G))


def terra(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs)."""
    y = d + 5
    gx, gz = _T["punto"][0] + (x * _U[0] + y * _V[0]) / _T["passo"], _T["punto"][1] + (x * _U[1] + y * _V[1]) / _T["passo"]
    i, j, q = int(gx), int(gz), _T["quote"]
    u, v, a, b, c, e = gx - i, gz - j, q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


def _punto(x, z, d):
    cx, cy, ux, uy, nx, ny = kit.frame
    return cx + ux * x + nx * d, cy + uy * x + ny * d, z


def _prepara():
    """gli altri modelli importati portano le loro quote e i loro materiali: qui valgono questi."""
    kit.P = _punto
    gbt.FILE = ldn.FILE = lco.FILE = lsg.FILE = lpi.FILE = FILE
    lsg.BI, lsg.terra, lsg.FO, lsg.FG = MU, terra, FO, FG


_prepara()

# ---- misure --------------------------------------------------------------------------------------------------------------------------------
WL, WR, AV, DA = -12.45, 12.25, 4.17, -1.14                 # fianchi, mezzo avancorpo, filo delle ali
DR = -8.70                                                  # retro del corpo davanti
ZF = 1.10                                                   # pavimento di casa e terrazza
ZS0, ZS, ZC0, ZC, ZA = 5.28, 5.42, 5.72, 6.03, 6.86         # marcapiano, cornicione, cima dell'attico
FIN, WF, FT = (-9.95, -5.92, 5.98, 9.86), 0.467, 4.03       # portefinestre delle ali: assi, mezza luce, architrave
AX, AA, AZ, AH, AN = -0.05, 1.95, 3.47, 1.40, 2.5           # arco: asse, mezza luce, imposta, freccia, curva
ND, NB = -0.34, 1.13                                        # veranda: dove comincia e quanto e' profonda la mezza ellisse
PW, PT = 0.455, 3.50                                        # porta: mezza luce, architrave
DT, DS0, DS1 = 0.45, 1.80, 3.15                             # terrazza davanti alle ali; rampe: filo dentro e fuori
XR, XB, ALZ = 3.70, 5.25, 11                                # le rampe arrivano a XR, il ripiano a XB; alzate
FONDO = -3.2
BX, B2, ZBC, ZBA = 18.25, 36.40, 6.87, 7.26                 # corpo beige alto, fine di quello basso
DB = -8.60
STRADA, ZW = 14.30, -0.83                                   # filo del muro di cinta, cima
CORNICE = [(WL, DR), (WL, DA), (-AV, DA), (-AV, 0.0), (AV, 0.0), (AV, DA), (WR, DA)]


def arco(a, h, n=20, z0=AZ, x0=AX):
    """linea dell'arco ribassato da sinistra a destra: mezza superellisse di mezza luce a e freccia h."""
    out = []
    for k in range(n + 1):
        t = math.pi * (1 - k / n)
        c, s = math.cos(t), max(0.0, math.sin(t))
        out.append((x0 + a * math.copysign(abs(c) ** (2 / AN), c), z0 + h * s ** (2 / AN)))
    return out


# ---- finestre e porte ------------------------------------------------------------------------------------------------------------------------
def scuri(c, w, z0, z1, d, traverse=()):
    """due ante di persiana bianca: telaio in rilievo, stecche nella texture; da lontano una sola figura piatta."""
    for s in LAT:
        a, b = sorted((c + s * 0.006, c + s * (w - 0.006)))
        box(PS, a + 0.01, b - 0.01, z0 + 0.01, z1 - 0.01, d - 0.03, d + 0.012)
        for x0, x1 in ((a, a + 0.065), (b - 0.065, b)):
            box(PBF, x0, x1, z0, z1, d - 0.03, d + 0.030)
        for q0, q1 in [(z0, z0 + 0.14), (z1 - 0.08, z1)] + [(t - 0.04, t + 0.04) for t in traverse]:
            box(PBF, a + 0.055, b - 0.055, q0, q1, d - 0.03, d + 0.028)


def mostra(c, w, z0, z1, mat=CO, l=0.19, d=0.045):
    """cornice di carparo attorno a un vano, col gocciolatoio."""
    for s in LAT:
        box(mat, *sorted((c + s * (w - 0.004), c + s * (w + l))), z0, z1, -0.05, d)
    box(mat, c - w - l, c + w + l, z1 - 0.004, z1 + l, -0.05, d)
    box(mat, c - w - l - 0.03, c + w + l + 0.03, z1 + l - 0.05, z1 + l, -0.05, d + 0.035)


def finestra(c, w, z0, z1, mat=CO, l=0.12, traverse=()):
    """finestra semplice appoggiata al muro, per fianchi e retro (stimati)."""
    box(PS, c - w, c + w, z0, z1, -0.05, 0.022)
    for x0, x1 in ((c - w, c - w + 0.06), (c - 0.045, c + 0.045), (c + w - 0.06, c + w)):
        box(PBF, x0, x1, z0, z1, -0.05, 0.036)
    for q0, q1 in [(z0, z0 + 0.10), (z1 - 0.07, z1)] + [(t - 0.04, t + 0.04) for t in traverse]:
        box(PBF, c - w, c + w, q0, q1, -0.05, 0.034)
    mostra(c, w, z0, z1, mat, l, 0.05)
    box(mat, c - w - l - 0.03, c + w + l + 0.03, z0 - 0.08, z0, -0.05, 0.10)


def porta_verde(c, w, z0, z1, d):
    """porta di legno verde a doghe."""
    box(VE, c - w, c + w, z0, z1, d - 0.05, d)
    for k in range(1, 6):
        box(NE, c - w + 2 * w * k / 6 - 0.005, c - w + 2 * w * k / 6 + 0.005, z0 + 0.03, z1 - 0.03, d - 0.02, d + 0.004)
    for z in (z0 + 0.05, (z0 + z1) / 2 - 0.05, z1 - 0.14):
        box(VE, c - w + 0.02, c + w - 0.02, z, z + 0.09, d - 0.02, d + 0.018)
    lathe(NE, c + w * 0.72, d + 0.03, z0 + 1.02, [(0.0, 0.0), (0.012, 0.022), (0.034, 0.022), (0.046, 0.0)], seg=6)


# ---- facciata ------------------------------------------------------------------------------------------------------------------------------
def lesena(x0, x1, d, mat=CA):
    """pilastro d'angolo: conci di carparo, capitello chiaro col tondo, risalto nel fregio e nell'attico."""
    e = 0.035
    box(mat, x0, x1, ZF - 0.05, 4.90, d - 0.10, d + e)
    box(PI, x0 - 0.005, x1 + 0.005, 4.90, ZS0 + 0.02, d - 0.10, d + e + 0.006)
    box(MU, x0, x1, ZS - 0.02, ZC0 + 0.02, d - 0.10, d + e)
    box(PI, x0, x1, ZC - 0.02, ZA - 0.01, d - 0.10, d + e)
    c, z = (x0 + x1) / 2, 5.075
    nastro(COF, [(c + 0.105 * math.cos(math.pi * k / 6), z + 0.105 * math.sin(math.pi * k / 6)) for k in range(13)], 0.034, d + e - 0.01, d + e + 0.030)
    for s in LAT:
        nastro(COF, [(c + s * 0.115, z + 0.015), (c + s * 0.17, z - 0.010), (c + s * 0.23, z + 0.025), (c + s * 0.32, z + 0.030)], 0.026, d + e - 0.01, d + e + 0.026)


def facciata():
    base = -1.9
    for p, q in ((( WL, DA), (-AV, DA)), ((AV, DA), (WR, DA))):
        with lato(p, q) as m:
            o = (p[0] + q[0]) / 2
            cc = [c - o for c in FIN if p[0] < c < q[0]]
            solido(MU, rett(-m, m, base, ZA - 0.01), [(rett(c - WF, c + WF, ZF + 0.02, FT), -0.22) for c in cc], -0.40, 0.0)
            for c in cc:
                mostra(c, WF, ZF + 0.02, FT), scuri(c, WF, ZF + 0.02, FT, -0.13, (2.15, 3.10))
                box(CO, c - WF - 0.02, c + WF + 0.02, ZF - 0.06, ZF + 0.035, -0.22, 0.05)
    lesena(WL - 0.035, WL + 0.71, DA), lesena(WR - 0.70, WR, DA)
    with lato((WL, DA - 0.71), (WL, DA)) as m:              # lo spigolo gira su via Novara
        lesena(-m, m + 0.030, 0.0)
    for s in LAT:                                           # fianchi dell'avancorpo, tutti di carparo
        x0, x1 = sorted((s * AV, s * (AV - 0.40)))
        box(CA, x0, x1, base, ZS0 + 0.02, DA - 0.1, -0.02), box(MU, x0, x1, ZS0, ZC0 + 0.02, DA - 0.1, -0.02), box(PI, x0, x1, ZC0, ZA - 0.01, DA - 0.1, -0.02)
        x0, x1 = sorted((s * 3.46, s * (AV + 0.035)))
        lesena(x0, x1, 0.0)
    box(CO, 7.72, 8.05, 3.23, 3.61, DA - 0.05, DA + 0.025), box(PB, 7.755, 8.015, 3.265, 3.575, DA - 0.05, DA + 0.034)      # piastrella accanto alla finestra
    box(FEF, 7.80, 7.97, 3.36, 3.48, DA, DA + 0.038)


def avancorpo():
    giro = arco(AA, AH)
    vano = [(AX - AA, ZF - 0.03)] + giro + [(AX + AA, ZF - 0.03)]
    solido(MU, rett(-AV + 0.02, AV - 0.02, -1.9, ZA - 0.01), [(vano, None)], ND, 0.0)
    # telaio di carparo: fascia sotto il marcapiano, montanti, archivolto; i due pannelli restano bianchi
    dentro = arco(AA + 0.004, AH + 0.004)
    zi, zp, zf, xm = 3.50, 3.77, 5.04, 3.22
    bordo = [(-3.47, zi), (-3.47, ZS0 + 0.02), (3.47, ZS0 + 0.02), (3.47, zi)] + [(x, max(z, zi)) for x, z in dentro[::-1] if z > zi - 0.02 or x in (dentro[0][0], dentro[-1][0])]
    fuori = arco(2.55, 1.72, 40)
    sx = [q for q in fuori if q[0] < AX and zp < q[1] < zf]
    pl = [(-xm, zp), (-xm, zf), (sx[-1][0] + 0.10, zf)] + sx[::-1] + [(sx[0][0] - 0.004, zp)]
    fori = [(pl[::-1], None), ([(2 * AX - x + (0.10 if abs(x) > xm - 0.01 else 0.0), z) for x, z in pl], None)]
    solido(CA, bordo, fori, -0.05, 0.030)
    nastro(CO, arco(AA + 0.085, AH + 0.085), 0.155, -0.02, 0.070)
    nastro(COF, arco(AA + 0.20, AH + 0.20), 0.050, 0.02, 0.095)
    prism(CO, [(AX - 0.125, AZ + AH - 0.015), (AX + 0.125, AZ + AH - 0.015), (AX + 0.165, ZS0), (AX - 0.165, ZS0)], -0.10, 0.115)          # chiave
    for s in LAT:                                           # imposte: tre fasce che girano dentro l'arco
        for z0, z1, e in ((3.25, 3.34, 0.035), (3.335, 3.425, 0.070), (3.42, 3.505, 0.100)):
            box(CO, *sorted((AX + s * (AA - 0.6 * e), s * 3.48)), z0, z1, ND, e)
    def concio(q):                                          # pezzo della veranda con lo spessore, cosi' il verso delle facce e' sicuro
        n = len(q)
        v = [kit.P(*p) for p in q] + [kit.P(AX + (x - AX) * 1.06, z + max(0.0, z - AZ) * 0.06, ND + (d - ND) * 1.08) for x, z, d in q]
        kit.add(MU, v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)])
    # veranda: muro a mezza ellisse, volta che lo segue, pavimento
    hh = (ZF - 0.02, 2.3, AZ)
    fi = [math.acos(c) for c in (-1.0, -0.966, -0.88, -0.74, -0.55, -0.315, 0.315, 0.55, 0.74, 0.88, 0.966, 1.0)]
    pt = lambda f, s=1.0: (AX + AA * s * math.cos(f), ND - NB * s * math.sin(f))
    for f0, f1 in zip(fi, fi[1:]):
        for z0, z1 in zip(hh, hh[1:]):
            if abs(math.cos(f0) + math.cos(f1)) < 0.1:      # qui c'e' il pezzo piano con la porta
                continue
            (x0, d0), (x1, d1) = pt(f0), pt(f1)
            concio([(x0, z0, d0), (x1, z0, d1), (x1, z1, d1), (x0, z1, d0)])
    ss = [1.0, 0.97, 0.90, 0.78, 0.60, 0.36, 0.0]
    zz = [AZ + AH * (1 - s ** AN) ** (1 / AN) for s in ss]
    for (s0, z0), (s1, z1) in zip(zip(ss, zz), list(zip(ss, zz))[1:]):
        for f0, f1 in zip(fi, fi[1:]):
            q = [(pt(f0, s0), z0), (pt(f1, s0), z0), (pt(f1, s1), z1), (pt(f0, s1), z1)]
            concio([(x, z, d) for (x, d), z in (q[:3] if s1 == 0.0 else q)])
    dp = ND - NB + 0.045                                    # la porta sta in un pezzo piano in mezzo alla curva
    solido(MU, rett(AX - 0.62, AX + 0.62, ZF - 0.05, 3.62), [(rett(AX - PW, AX + PW, ZF + 0.01, PT), -0.14)], -0.16, 0.0, dove=lambda x, z, d: kit.P(x, z, dp + d))
    box(NE, AX - 0.012, AX + 0.012, ZF + 0.01, PT, dp - 0.135, dp - 0.094)
    for s in LAT:
        a, b = sorted((AX + s * 0.004, AX + s * (PW - 0.004)))
        box(LE, a, b, ZF + 0.01, PT, dp - 0.13, dp - 0.09)
        for z0, z1 in ((1.22, 1.62), (1.74, 2.55), (2.67, 3.38)):
            box(LE, a + 0.075, b - 0.075, z0, z1, dp - 0.10, dp - 0.070), box(LE, a + 0.105, b - 0.105, z0 + 0.03, z1 - 0.03, dp - 0.08, dp - 0.060)
        # controporte bianche aperte contro il muro curvo
        x0, x1 = 0.60, 1.10
        cur = lambda x: ND - NB * math.sqrt(1 - (x / AA) ** 2)
        p, q = sorted(((AX + s * x0, cur(x0) + 0.05), (AX + s * x1, cur(x1) + 0.05)))
        with lato(p, q) as m:
            box(PS, -m + 0.01, m - 0.01, ZF + 0.06, PT - 0.04, -0.03, 0.012)
            for a, b in ((-m, -m + 0.06), (m - 0.06, m)):
                box(PBF, a, b, ZF + 0.05, PT - 0.03, -0.03, 0.028)
            for a, b in ((ZF + 0.05, ZF + 0.18), (2.28, 2.36), (PT - 0.11, PT - 0.03)):
                box(PBF, -m + 0.05, m - 0.05, a, b, -0.03, 0.026)
        x = 1.36
        lanterna(AX + s * x, 2.86, cur(x) + 0.17), tube(FEF, (AX + s * x, 3.12, cur(x) - 0.02), (AX + s * x, 3.30, cur(x) + 0.17), 0.012, seg=5)
    box(CO, AX - 0.78, AX + 0.78, 3.70, 3.84, dp - 0.10, dp + 0.055), box(COF, AX - 0.82, AX + 0.82, 3.81, 3.86, dp - 0.10, dp + 0.085)      # gocciolatoio sopra la porta
    lanterna(AX - 0.10, 4.40, -0.62), tube(FEF, (AX - 0.10, 4.76, -0.62), (AX - 0.10, 4.90, -0.62), 0.010, seg=5)


def lanterna(x, z, d, h=0.36):
    """lanterna di ferro a sei facce col vetro."""
    lathe(FE, x, d, z, [(0.0, 0.0), (0.0, 0.030), (0.05 * h, 0.055), (0.12 * h, 0.060)], seg=6)
    lathe(VT, x, d, z + 0.12 * h, [(0.0, 0.050), (0.50 * h, 0.088)], seg=6)
    lathe(FE, x, d, z + 0.62 * h, [(0.0, 0.112), (0.05 * h, 0.108), (0.24 * h, 0.040), (0.30 * h, 0.030), (0.38 * h, 0.012)], seg=6)
    for k in range(6):
        a = 2 * math.pi * k / 6
        tube(FEF, (x + 0.056 * math.cos(a), z + 0.12 * h, d + 0.056 * math.sin(a)), (x + 0.098 * math.cos(a), z + 0.63 * h, d + 0.098 * math.sin(a)), 0.006, seg=4)


def cornici():
    corsa(CO, CORNICE, [(0.0, ZS0), (0.030, ZS0 + 0.005), (0.045, ZS0 + 0.045), (0.080, ZS0 + 0.080), (0.080, ZS - 0.015), (0.0, ZS)], -0.05)
    corsa(CO, CORNICE, [(0.0, ZC0), (0.040, ZC0 + 0.010), (0.055, ZC0 + 0.070), (0.110, ZC0 + 0.120), (0.190, ZC0 + 0.190), (0.225, ZC0 + 0.225), (0.225, ZC - 0.015), (0.0, ZC + 0.02)], -0.05)
    corsa(CC, CORNICE, [(0.0, ZA - 0.035), (0.060, ZA - 0.030), (0.060, ZA + 0.012), (0.0, ZA + 0.030)], -0.36)


# ---- fianco, retro, tetti --------------------------------------------------------------------------------------------------------------------
def dietro():
    """su via Novara e verso il giardino non ci sono foto: volumi e quote dalla carta e dall'aereo, aperture a occhio."""
    with lato((WL, DR), (WL, DA - 0.05)) as m:
        solido(MU, rett(-m, m, -1.9, ZA - 0.01), [], -0.40, 0.0)
        for c in (-2.0, 1.45):
            finestra(c, 0.45, 2.05, 3.95, l=0.15)
    with lato((WR, DR), (WL + 5.25, DR)) as m:
        solido(MU, rett(-m, m, -1.0, ZA - 0.01), [], -0.40, 0.0)
        corsa(CC, [(-m, 0.0), (m, 0.0)], [(0.0, ZA - 0.035), (0.05, ZA - 0.030), (0.05, ZA + 0.012), (0.0, ZA + 0.030)], -0.36)
        for c in (-7.4, 0.2):
            finestra(c, 0.45, 2.05, 3.95, l=0.13)
        porta(-3.6)
    box(MU, WL, WL + 5.25, 0.0, 5.30, DR - 0.05, DR + 0.05)
    blocchi = ((WL, -7.20, -14.00, DR, 6.35), (WL, -7.25, -19.45, -14.00, 5.75), (WL, -7.30, -35.05, -19.45, 5.20), (-7.20, -2.65, -12.60, DR, 4.95), (-7.22, -1.70, -17.40, -12.60, 5.05))
    for x0, x1, d0, d1, z in blocchi:
        box(MU, x0, x1, -1.2, z - 0.42, d0, d1), box(LA, x0 + 0.1, x1 - 0.1, z - 0.50, z - 0.40, d0 + 0.1, d1 - 0.1)
        giro = [(x0, (d0 + d1) / 2), (x0, d1), (x1, d1), (x1, d0), (x0, d0), (x0, (d0 + d1) / 2)]
        corsa(MU, giro, [(0.0, z - 0.60), (0.0, z - 0.03)], -0.26), corsa(CC, giro, [(0.0, z - 0.035), (0.035, z - 0.030), (0.035, z + 0.008), (0.0, z + 0.020)], -0.28)
    with lato((WL, -35.05), (WL, DR)) as m:
        for c, z0 in ((9.9, 2.5), (5.0, 2.6), (-0.2, 3.0), (-5.6, 3.25), (-10.4, 3.45)):
            finestra(c, 0.38, z0, z0 + 1.15, l=0.11)
    with lato((-7.30, -17.40), (-7.30, -35.05)) as m:
        for c in (-4.6, 1.8):
            finestra(c, 0.42, 2.55, 3.95, l=0.11)
    with lato((-1.70, -12.60), (-1.70, -17.40)) as m:
        finestra(0.3, 0.42, 2.15, 3.75, l=0.11)
    with lato((-2.65, DR), (-2.65, -12.60)) as m:
        box(VE, -0.45, 0.45, 0.70, 3.05, -0.05, 0.03), mostra(0.0, 0.45, 0.70, 3.05, CO, 0.12, 0.05)
    # lastrico del corpo davanti col riquadro bianco del lucernario e i due blocchi ai lati, dall'aereo
    lastra(LA, [(WL + 0.2, DR + 0.2), (WR - 0.2, DR + 0.2), (WR - 0.2, DA - 0.2), (AV - 0.2, DA - 0.2), (AV - 0.2, -0.2), (-AV + 0.2, -0.2), (-AV + 0.2, DA - 0.2), (WL + 0.2, DA - 0.2)][::-1], 5.9, 6.12)
    g = [(-0.1, -6.30), (-2.60, -6.30), (-2.60, -1.95), (2.35, -1.95), (2.35, -6.30), (-0.1, -6.30)]
    corsa(MU, g, [(0.0, 6.05), (0.0, 6.50), (-0.03, 6.53)], -0.34), box(LA, -2.4, 2.15, 6.05, 6.22, -6.1, -2.15)
    for x in (-3.55, 3.25):
        box(MU, x - 0.20, x + 0.20, 6.05, 6.60, -5.2, -3.1), box(CC, x - 0.24, x + 0.24, 6.59, 6.65, -5.24, -3.06)
    for x, z in ((-11.6, 11.2), (-1.42, 11.9)):             # antenne
        tube(FE, (x, 6.0, -6.0), (x, z, -6.0), 0.020, seg=5)
        tube(FEF, (x - 0.55, z - 0.1, -6.2), (x + 0.60, z - 0.1, -5.8), 0.011, seg=4), tube(FEF, (x - 0.4, z - 0.55, -5.9), (x + 0.4, z - 0.55, -6.1), 0.010, seg=4)
        for u, l in ((-0.5, 0.34), (-0.25, 0.30), (0.0, 0.27), (0.25, 0.25), (0.5, 0.23)):
            tube(FEF, (x + u, z - 0.1, -6.0 + 0.35 * u - l), (x + u, z - 0.1, -6.0 + 0.35 * u + l), 0.007, seg=4)


def porta(c):
    """portafinestra sul cortile dietro."""
    box(LE, c - 0.48, c + 0.48, 0.98, 3.35, -0.05, 0.03), mostra(c, 0.48, 0.98, 3.35, CO, 0.14, 0.05)
    for s in LAT:
        box(LE, *sorted((c + s * 0.08, c + s * 0.40)), 1.15, 1.95, 0.0, 0.045), box(NE, *sorted((c + s * 0.08, c + s * 0.40)), 2.1, 3.2, 0.0, 0.04)
    box(PV, c - 0.8, c + 0.8, -0.6, 0.98, -0.05, 0.75), box(PV, c - 0.8, c + 0.8, -0.6, 0.76, 0.7, 1.05)


# ---- corpo beige e corpo basso -----------------------------------------------------------------------------------------------------------------
def beige():
    c, l = (WR + BX) / 2, (BX - WR) / 2
    lun = [(15.17 + 0.545 * math.cos(math.pi * k / 10), 4.32 + 0.555 * math.sin(math.pi * k / 10)) for k in range(11)]
    solido(BE, rett(WR + 0.002, BX, -1.0, ZBA - 0.02), [(rett(14.72, 15.62, ZF + 0.02, 3.45), -0.24), (lun, -0.24)], -0.40, 0.0, dove=lambda x, z, d: kit.P(x, z, DA + d))
    box(NE, 14.6, 15.75, 4.32, 4.90, DA - 0.25, DA - 0.225)
    for k in (1, 2, 3):
        x = 14.625 + 1.09 * k / 4
        tube(FEF, (x, 4.32, DA - 0.15), (x, 4.32 + 0.55 * math.sqrt(max(0.0, 1 - ((x - 15.17) / 0.545) ** 2)), DA - 0.15), 0.010, seg=4)
    porta_verde(15.17, 0.45, ZF + 0.02, 3.18, DA - 0.15), box(LE, 14.72, 15.62, 3.18, 3.45, DA - 0.20, DA - 0.17)
    ar = lambda r: [(15.17 + r * math.cos(math.pi * (1 - k / 12)), 4.32 + r * 1.02 * math.sin(math.pi * (1 - k / 12))) for k in range(13)]
    nastro(BC, ar(0.62), 0.14, DA - 0.05, DA + 0.025), box(BC, 14.25, 16.12, 3.96, 4.05, DA - 0.05, DA + 0.045)
    for s in LAT:
        box(BE, *sorted((15.17 + s * 0.45, 15.17 + s * 0.63)), ZF, 3.60, DA - 0.05, DA + 0.022)
    box(BE, 14.72, 15.62, 3.45, 3.60, DA - 0.05, DA + 0.022)
    for x0, x1, s in ((WR + 0.01, 13.05, 1), (17.45, BX, -1)):     # lesene coi finti denti di pietra
        box(BE, x0, x1, -1.0, 5.32, DA - 0.05, DA + 0.030)
        e = x1 if s > 0 else x0
        for k in range(10):
            box(CC, *sorted((e - s * 0.10, e + s * 0.02)), 1.35 + 0.41 * k, 1.385 + 0.41 * k, DA, DA + 0.034)
    p = [(WR + 0.01, DA), (BX, DA), (BX, DB)]
    corsa(BE, p, [(0.0, 5.30), (0.035, 5.31), (0.050, 5.36), (0.050, 5.50), (0.0, 5.53)], -0.04)
    corsa(BC, p, [(0.0, 6.55), (0.050, 6.57), (0.080, 6.66), (0.240, 6.72), (0.420, 6.76), (0.440, 6.80), (0.440, ZBC), (0.0, ZBC + 0.03)], -0.05)
    g = [(c, DB), (WR, DB), (WR, DA), (BX, DA), (BX, DB), (c, DB)]
    corsa(CC, g, [(0.0, ZBA - 0.035), (0.03, ZBA - 0.03), (0.03, ZBA), (0.0, ZBA + 0.01)], -0.30)
    for a, b in (((BX, DA - 0.05), (BX, DB)), ((WR, DB), (WR, DA - 0.05))):
        with lato(a, b) as m:
            solido(BE, rett(-m, m, -1.0 if a[0] == BX else 4.5, ZBA - 0.02), [], -0.30, 0.0)
    with lato((BX, DB), (WR, DB)) as m:
        solido(BE, rett(-m, m, -0.6, ZBA - 0.02), [], -0.30, 0.0), finestra(0.0, 0.45, 2.1, 3.9, CO)
    box(LA, WR + 0.2, BX - 0.2, 6.3, 6.5, DB + 0.2, DA - 0.2)
    # corpo basso verso il cortile di Villa Arditi
    z = 5.36
    porte = ((19.50, 0.41, 2.80), (24.70, 0.41, 2.80), (31.40, 0.55, 2.90))
    solido(BE, rett(BX, B2, -1.0, z - 0.02), [(rett(x - w, x + w, terra(x, DA + 0.3) + 0.14, h), -0.20) for x, w, h in porte], -0.40, 0.0, dove=lambda x, z_, d: kit.P(x, z_, DA + d))
    for x, w, h in porte:
        t = terra(x, DA + 0.3) + 0.14
        porta_verde(x, w, t, h, DA - 0.12), box(PV, x - w - 0.12, x + w + 0.12, t - 0.6, t + 0.015, DA - 0.2, DA + 0.26)
        for s in LAT:
            box(BC, *sorted((x + s * w, x + s * (w + 0.10))), t, h + 0.10, DA - 0.05, DA + 0.02)
        box(BC, x - w, x + w, h, h + 0.10, DA - 0.05, DA + 0.02)
    corsa(BE, [(BX, DA), (B2, DA), (B2, DB)], [(0.0, 4.20), (0.035, 4.215), (0.050, 4.25), (0.050, 4.30), (0.0, 4.33)], -0.04)
    corsa(BE, [(BX, DA), (B2, DA), (B2, DB)], [(0.0, 5.00), (0.03, 5.01), (0.03, 5.06), (0.0, 5.07)], -0.04)
    with lato((B2, DA - 0.05), (B2, DB)) as m:
        solido(BE, rett(-m, m, -1.0, z - 0.02), [], -0.30, 0.0)
    with lato((B2, DB), (BX, DB)) as m:
        solido(BE, rett(-m, m, -0.6, z - 0.02), [], -0.30, 0.0)
        for x in (-5.6, 0.4, 5.8):
            finestra(x, 0.42, 2.3, 3.7, CO, 0.10)
    corsa(CC, [(BX, DA), (B2, DA), (B2, DB), (BX, DB)], [(0.0, z - 0.035), (0.045, z - 0.03), (0.045, z + 0.01), (0.0, z + 0.02)], -0.32)
    box(LA, BX, B2 - 0.2, 4.7, 4.9, DB + 0.2, DA - 0.2)
    for x in (20.6, 25.4):                                  # muretti sul tetto, dall'aereo
        box(BE, x - 0.13, x + 0.13, 4.8, 5.62, DB + 0.3, DA - 0.02), box(CC, x - 0.16, x + 0.16, 5.60, 5.66, DB + 0.27, DA + 0.04)
    box(BE, 20.32, 20.88, 5.3, 5.62, DA - 0.35, DA + 0.015)
    # scaletta dal viale alla terrazza col parapetto bianco che scende a curva
    dp = 0.45
    q = [(11.95, ZF - 1.9), (11.95, 2.90), (13.08, 2.90), (13.08, 2.60), (14.30, 2.60)] + [(14.30 + 1.45 * math.sin(math.pi * k / 12), 1.45 + 1.15 * math.cos(math.pi * k / 12)) for k in range(1, 7)] + [(17.45, 0.55), (17.45, -1.9)]
    prism(MU, q, dp, dp + 0.16)
    box(PV, WR - 0.2, 15.72, -1.6, ZF, DA - 0.02, dp + 0.02)
    z0 = zv(17.6, 0.0)
    k = 7
    for i in range(1, k):
        box(PV, 15.72 + 0.28 * (i - 1), 15.72 + 0.28 * i, -1.6, ZF - (ZF - z0) * i / k, DA - 0.02, dp + 0.02)


# ---- terrazza e rampe ------------------------------------------------------------------------------------------------------------------------
def zv(x, d):
    """pavimenti all'aperto: seguono il terreno del gioco."""
    return terra(x, d) + 0.045


def balaustra(p, q, pilastri=True):
    """parapetto a colonnine di carparo su un tratto della terrazza."""
    with lato(p, q) as m:
        box(CO, -m, m, ZF, ZF + 0.10, -0.09, 0.09)
        prism(CO, [(-m, 1.80), (m, 1.80), (m, 1.92), (-m, 1.92)], -0.115, 0.115)
        n = max(1, round(2 * m / 0.215))
        for k in range(n):
            x = -m + 2 * m * (k + 0.5) / n
            lathe(COF, x, 0.0, ZF + 0.10, [(0.0, 0.050), (0.05, 0.050), (0.09, 0.034), (0.21, 0.062), (0.30, 0.056), (0.50, 0.030), (0.62, 0.032), (0.65, 0.050), (0.70, 0.050)], seg=6)
        n = max(1, round(2 * m / 0.43))
        for k in range(n):
            x = -m + 2 * m * (k + 0.5) / n
            scatola(CO, x - 0.065, x + 0.065, ZF + 0.10, 1.80, -0.04, 0.04, True)
        if pilastri:
            t = max(1, round(2 * m / 2.6))
            for k in range(t + 1):
                x = -m + 2 * m * k / t
                box(CA, x - 0.13, x + 0.13, ZF, 1.93, -0.13, 0.13), box(CO, x - 0.16, x + 0.16, 1.92, 1.99, -0.16, 0.16)


def terrazza():
    v = [(AX + AA * math.cos(math.pi * k / 12), ND - (NB + 0.2) * math.sin(math.pi * k / 12)) for k in range(13)]
    pl = [(WR, DA - 0.01), (WR, DT), (XB, DT), (XB, DS1), (XR, DS1), (XR, DS0), (-XR, DS0), (-XR, DS1), (-XB, DS1), (-XB, DT), (WL, DT), (WL, DA - 0.01), (-AV - 0.01, DA - 0.01), (-AV - 0.01, -0.01), (AX - AA, -0.01)]
    pl += v[::-1] + [(AX + AA, -0.01), (AV + 0.01, -0.01), (AV + 0.01, DA - 0.01)]
    lastra(PV, pl[::-1], ZF - 0.08, ZF)
    zb = zv(0.0, 3.4)
    for s in LAT:
        a = [(s * x, d) for x, d in ((12.25 if s > 0 else 12.45, DT), (XB, DT), (XB, DS1 + 0.18), (1.0, DS1 + 0.18))]
        g = a[::-1] if s > 0 else a
        corsa(MU, g[1:] if s > 0 else g[:3], [(0.0, FONDO), (0.0, ZF - 0.07)], -0.22)
        corsa(CO, g[1:] if s > 0 else g[:3], [(0.0, ZF - 0.10), (0.045, ZF - 0.09), (0.045, ZF - 0.005), (0.0, ZF + 0.004)], -0.10)
        # parapetto della rampa verso il giardino, inclinato
        x0, x1, x2 = s * 0.98, s * XR, s * XB
        prism(MU, [(x0, FONDO), (x0, zb + 0.86), (x1, 1.92), (x2, 1.92), (x2, FONDO)][::s], DS1, DS1 + 0.18)
        prism(CO, [(x0 - s * 0.05, zb + 0.86), (x1, 1.92), (x2 + s * 0.02, 1.92), (x2 + s * 0.02, 1.99), (x1, 1.99), (x0 - s * 0.05, zb + 0.93)][::s], DS1 - 0.03, DS1 + 0.21)
        r = (ZF - zb) / ALZ
        t = (XR - 1.0) / (ALZ - 1)
        for i in range(1, ALZ):
            box(PV, *sorted((s * (1.0 + t * (i - 1)), s * (1.0 + t * i))), FONDO, zb + r * i, DS0 - 0.02, DS1 + 0.02)
        box(PV, *sorted((s * XR, s * (XR + 0.12))), FONDO, ZF - 0.004, DS0 - 0.02, DS1 + 0.02)      # ultima alzata
        e = (XB - 0.10) * s
        balaustra(*sorted(((s * (XB - 0.10), DT - 0.11), (s * (12.1 if s < 0 else 11.85), DT - 0.11))))
        balaustra(*(((e, DS1), (e, DT - 0.10)) if s > 0 else ((e, DT - 0.10), (e, DS1))), pilastri=False)
    box(MU, -XR, XR, FONDO, ZF - 0.07, DS0 - 0.25, DS0 - 0.012)
    corsa(CO, [(-XR, DS0 - 0.012), (XR, DS0 - 0.012)], [(0.0, ZF - 0.10), (0.03, ZF - 0.09), (0.03, ZF - 0.005), (0.0, ZF + 0.004)], -0.10)
    balaustra((-XR + 0.05, DS0 - 0.13), (XR - 0.05, DS0 - 0.13))


# ---- giardino, cinta, viale --------------------------------------------------------------------------------------------------------------------
def giardino():
    pavimento([(WL + 0.10, STRADA - 0.05), (12.15, STRADA - 0.15), (12.15, 0.40), (WL + 0.10, 0.40)], lambda x, d: terra(x, d) + 0.02, 2.4, TA, 3.0)
    viale = [(-1.0, DS0 - 0.02), (-1.0, 3.4), (-1.25, 3.6), (-1.25, 8.0), (-1.05, 11.8), (-0.92, 12.7), (-2.4, 13.0), (-2.95, 13.6), (-3.12, 14.35), (3.12, 14.35), (2.95, 13.6), (2.4, 13.0), (0.92, 12.7), (1.15, 11.2), (4.3, 10.8), (4.35, 7.9), (1.25, 7.9), (1.25, 3.6), (1.0, 3.4), (1.0, DS0 - 0.02)]
    pavimento(viale, zv, 0.8, PV, 1.6)
    pavimento([(4.5, 4.0), (4.5, 12.4), (12.0, 12.4), (12.0, 4.0)], lambda x, d: terra(x, d) + 0.04, 1.6, CI, 2.4)      # sotto la pergola
    # viale carraio fino al cortile di Villa Arditi
    pavimento([(12.35, 14.2), (18.02, 14.2), (18.02, DA + 0.1), (17.4, DA + 0.1), (17.4, 0.55), (12.35, 0.55)], zv, 1.4, CI, 2.2)
    # cortile dietro
    pavimento([(-2.6, DR - 0.05), (12.0, DR - 0.05), (12.0, -10.7), (8.2, -12.6), (-2.6, -12.4)], lambda x, d: terra(x, d) + 0.045, 0.9, PV, 2.0)


def pergola():
    """tettoia di ferro col telo, coi rampicanti sui bordi; scende un po' verso la strada."""
    zt = lambda d: 1.52 - 0.075 * (d - 4.0)
    x0, x1, d0, d1 = 4.45, 11.95, 4.1, 12.4
    prism_ = [(d0 - 0.15, zt(d0)), (d1 + 0.15, zt(d1)), (d1 + 0.15, zt(d1) + 0.05), (d0 - 0.15, zt(d0) + 0.05)]
    kit.wedge(TE, x0 - 0.15, x1 + 0.15, prism_)
    for x in (x0, (x0 + x1) / 2, x1):
        kit.wedge(FE, x - 0.04, x + 0.04, [(d0, zt(d0) - 0.12), (d1, zt(d1) - 0.12), (d1, zt(d1) + 0.01), (d0, zt(d0) + 0.01)])
        for d in (d0, (d0 + d1) / 2, d1):
            box(FE, x - 0.045, x + 0.045, terra(x, d) - 0.3, zt(d) - 0.02, d - 0.045, d + 0.045)
    for d in (d0, (d0 + d1) / 2, d1):
        box(FE, x0, x1, zt(d) - 0.12, zt(d) + 0.005, d - 0.035, d + 0.035)
    k = 0
    for a, b, n in (((x0 - 0.1, d1 + 0.1), (x1 + 0.1, d1 + 0.1), 8), ((x1 + 0.1, d1 - 0.6), (x1 + 0.1, d0), 9), ((x0 - 0.1, d1 - 0.8), (x0 - 0.1, d0 + 0.6), 8)):
        for i in range(n):
            t = (i + 0.5) / n
            x, d = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            largo = (0.62, 0.42) if a[1] == b[1] else (0.42, 0.62)
            giu = 0.10 * ((k * 7) % 5) / 5
            lsg.chioma(x, zt(d) - giu, d, largo[0], 0.24 + giu, largo[1], 300 + k, 0, 44, 0.125)
            k += 1


def cinta():
    """muro basso sulla strada: conci di carparo, cordone a meta', copertina consumata, pilastrini; al cancello si piega in dentro."""
    vie = ([(WL + 0.04, STRADA), (-3.40, STRADA), (-3.18, 14.05), (-3.02, 13.45), (-2.50, 12.80), (-1.42, 12.42)], [(1.42, 12.42), (2.50, 12.80), (3.02, 13.45), (3.18, 14.05), (3.40, STRADA), (13.70, STRADA - 0.12)])
    for pl in vie:
        corsa(MS, pl, [(0.0, FONDO), (0.0, ZW - 0.10)], -0.30)
        corsa(MC, pl, [(0.0, -1.545), (0.040, -1.535), (0.055, -1.48), (0.040, -1.435), (0.0, -1.42)], -0.03)
        corsa(MC, pl, [(0.0, ZW - 0.125), (0.055, ZW - 0.115), (0.060, ZW - 0.05), (0.030, ZW - 0.01), (0.0, ZW)], -0.355)
    d = STRADA - 0.15
    for x, w, tipo in ((-12.14, 0.28, 0), (-9.28, 0.25, 1), (-6.23, 0.25, 1), (-3.42, 0.24, 2), (3.42, 0.24, 2), (6.30, 0.25, 1), (9.35, 0.25, 1), (12.30, 0.29, 0)):
        box(MS, x - w, x + w, FONDO, -0.80, d - w, d + w)
        box(MS, x - w - 0.03, x + w + 0.03, FONDO, -1.98, d - w - 0.03, d + w + 0.03)
        if tipo == 1:                                       # cappello a cuscino
            t = 0.37
            v = [kit.P(x + a * k, z, d + b * k) for z, k in ((-0.84, 0.27), (-0.77, t), (-0.68, t), (-0.61, 0.20), (-0.575, 0.0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][:17]
            f = [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(3) for i in range(4)] + [[12 + i, 12 + (i + 1) % 4, 16] for i in range(4)] + [[0, 3, 2, 1]]
            kit.add(MC, v, [q[::-1] for q in f])
        else:
            box(MC, x - w - 0.08, x + w + 0.08, -0.80, -0.70, d - w - 0.08, d + w + 0.08), box(MC, x - w, x + w, -0.71, -0.65 if tipo == 0 else -0.60, d - w, d + w)
    # cancello: due pilastri alti e due ante di ferro aperte
    for s in LAT:
        x, d = s * 1.22, 12.30
        colonna(x, d, 0.30)
        cardine = (s * 0.90, 12.20)
        punta = (s * 0.80, 11.32)
        anta(*((cardine, punta) if s < 0 else (punta, cardine)), zv(0, 11.8) + 0.06, 0.02, s)
    for x in (14.02, 18.18):                                # cancello carraio, senza ante
        colonna(x, 13.75, 0.32)


def colonna(x, d, w):
    """pilastro alto di carparo con la cimasa."""
    box(MS, x - w, x + w, FONDO, 0.04, d - w, d + w), box(MS, x - w - 0.04, x + w + 0.04, FONDO, -1.80, d - w - 0.04, d + w + 0.04)
    g = [(x, d - w), (x - w, d - w), (x - w, d + w), (x + w, d + w), (x + w, d - w), (x, d - w)]
    corsa(MC, g, [(0.0, 0.0), (0.03, 0.02), (0.085, 0.09), (0.095, 0.10), (0.095, 0.165), (0.0, 0.18)], -0.12)
    box(MS, x - w + 0.03, x + w - 0.03, 0.15, 0.35, d - w + 0.03, d + w - 0.03), box(MC, x - w + 0.02, x + w - 0.02, 0.34, 0.375, d - w + 0.02, d + w - 0.02)


def anta(p, q, z0, z1, s):
    """anta di ferro a sbarre fitte."""
    with lato(p, q) as m:
        for x in (-m, m - 0.035):
            box(FE, x, x + 0.035, z0, z1, -0.018, 0.018)
        for z in (z0, z0 + 0.45, (z0 + z1) / 2 + 0.2, z1 - 0.035):
            box(FE, -m, m, z, z + 0.035, -0.014, 0.014)
        n = 9
        for k in range(1, n):
            x = -m + 2 * m * k / n
            box(FEF, x - 0.008, x + 0.008, z0 + 0.02, z1 + 0.10, -0.008, 0.008)


def muro_novara():
    """muro bianco lungo via Novara: la cima sale con la strada fino alla terrazza."""
    zc = lambda d: -0.60 + (1.05 + 0.60) * (STRADA - d) / (STRADA - DT)
    x, n = -12.46, 4
    dd = [STRADA - 0.02 - (STRADA - DT) * k / n for k in range(n + 1)]
    for a, b in zip(dd, dd[1:]):
        lsg.muretto(1, (x, a), (x, b), 0.28, FONDO, zc(a) - 0.05, zc(b) - 0.05, MU)
        copertina(x, a, b, zc)
    for d in (11.0, 5.7, 1.3):
        box(MU, x - 0.19, x + 0.02, FONDO, zc(d) - 0.05, d - 0.16, d + 0.16)
    # muretto fra il giardino e il viale carraio
    zm = lambda d: terra(12.2, d) + 0.75
    for a, b in ((13.95, 10.0), (10.0, 6.0), (6.0, 0.65)):
        lsg.muretto(1, (12.20, a), (12.20, b), 0.26, FONDO, zm(a), zm(b), MS)


def copertina(x, a, b, zc):
    v = [kit.P(x + e, zc(d) + h, d) for d in (a, b) for e, h in ((-0.18, -0.06), (0.18, -0.06), (0.18, 0.0), (-0.18, 0.0))]
    kit.add(CC, v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])


# ---- collisioni ---------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    def f():
        def m_(x0, x1, z0, z1, d0, d1):
            box(MU, x0, x1, z0, z1, d0, d1)
        def suolo(xs, ds, z, mat=CI):
            nodi = {(i, j): kit.P(x, z(x, d), d) for i, x in enumerate(xs) for j, d in enumerate(ds)}
            for i in range(len(xs) - 1):
                for j in range(len(ds) - 1):
                    kit.add(mat, [nodi[i, j], nodi[i + 1, j], nodi[i + 1, j + 1], nodi[i, j + 1]], [[0, 1, 2], [0, 2, 3]])
        m_(WL, WR, -2, ZA, DR, -1.62), m_(WL, -AV, -2, ZA, -1.7, DA), m_(AV, WR, -2, ZA, -1.7, DA), m_(-AV, AX - AA, -2, ZA, -1.7, 0.0), m_(AX + AA, AV, -2, ZA, -1.7, 0.0), m_(AX - AA, AX + AA, 4.85, ZA, -1.7, 0.0)
        for s in LAT:                                       # veranda curva
            for (x0, d0), (x1, d1) in (((1.95, ND), (1.55, -1.00)), ((1.55, -1.00), (0.62, ND - NB))):
                lsg.muretto(1, (AX + s * x0, d0), (AX + s * x1, d1), 0.10, 0.5, 4.8, 4.8, MU)
        m_(WL, -7.2, -1.2, 6.0, -19.45, DR), m_(WL, -7.3, -1.2, 5.2, -35.05, -19.45), m_(-7.2, -2.65, -1.2, 4.95, -12.6, DR), m_(-7.2, -1.7, -1.2, 5.05, -17.4, -12.6)
        m_(WR, BX, -1, ZBA, DB, DA), m_(BX, B2, -1, 5.36, DB, DA)
        # terrazza e rampe
        for x0, x1, d0, d1 in ((WL, -4.0, DA - 0.1, DT), (4.0, WR, DA - 0.1, DT), (-XB, XB, -1.7, DS0), (-XB, -XR, DS0, DS1), (XR, XB, DS0, DS1)):
            box(PV, x0, x1, FONDO, ZF, d0, d1)
        zb, r, t = zv(0.0, 3.4), (ZF - zv(0.0, 3.4)) / ALZ, (XR - 1.0) / (ALZ - 1)
        for s in LAT:
            for i in range(1, ALZ):
                box(PV, *sorted((s * (1.0 + t * (i - 1)), s * XR)), FONDO, zb + r * i, DS0, DS1)
            x0, x1, x2 = s * 0.98, s * XR, s * XB
            prism(MU, [(x0, FONDO), (x0, zb + 0.9), (x1, 1.96), (x2, 1.96), (x2, FONDO)][::s], DS1, DS1 + 0.18)
            box(CO, *sorted((s * (XB - 0.10), s * 12.2)), ZF, 1.95, DT - 0.22, DT), box(CO, *sorted((s * (XB - 0.23), s * (XB + 0.01))), ZF, 1.95, DT - 0.22, DS1)
        box(CO, -XR, XR, ZF, 1.95, DS0 - 0.24, DS0)
        # scaletta accanto al corpo beige
        q = [(11.95, -1.9), (11.95, 2.9), (13.08, 2.9), (14.30, 2.6), (15.75, 1.5), (17.45, 0.55), (17.45, -1.9)]
        prism(MU, q, 0.45, 0.61), box(PV, WR - 0.4, 15.72, -1.6, ZF, DA, 0.47)
        z0 = zv(17.6, 0.0)
        for i in range(1, 7):
            box(PV, 15.72, 15.72 + 0.28 * i, -1.6, ZF - (ZF - z0) * i / 7, DA, 0.47)
        # cinta, cancelli, muro di via Novara
        for pl in ([(WL - 0.35, 14.15), (-3.3, 14.15), (-2.45, 12.68), (-1.4, 12.3)], [(1.4, 12.3), (2.45, 12.68), (3.3, 14.15), (13.7, 14.03)]):
            for p, q in zip(pl, pl[1:]):
                lsg.muretto(1, p, q, 0.36, FONDO, ZW, ZW, MS)
        for x, d, w in ((-1.22, 12.3, 0.32), (1.22, 12.3, 0.32), (14.02, 13.75, 0.34), (18.18, 13.75, 0.34)):
            box(MS, x - w, x + w, FONDO, 0.36, d - w, d + w)
        for s in LAT:
            lsg.muretto(1, (s * 0.90, 12.2), (s * 0.80, 11.32), 0.05, FONDO, 0.05, 0.05, FE)
        lsg.muretto(1, (-12.46, STRADA), (-12.46, DT), 0.30, FONDO, -0.6, 1.05, MU), box(MU, -12.6, -12.3, FONDO, 1.95, DA, DT)
        lsg.muretto(1, (12.20, 13.95), (12.20, 0.65), 0.26, FONDO, terra(12.2, 13.95) + 0.75, terra(12.2, 0.65) + 0.75, MS)
        for x in (4.45, 8.2, 11.95):
            for d in (4.1, 8.25, 12.4):
                box(FE, x - 0.045, x + 0.045, -2.5, 1.4, d - 0.045, d + 0.045)
        suolo((-1.0, 1.0), (DS0, 3.4), zv), suolo((-1.25, 1.25), (3.4, 6.0, 9.0, 12.7), zv), suolo((-3.1, 0.0, 3.1), (12.7, 14.35), zv), suolo((1.25, 4.35), (7.9, 10.8), zv), suolo((4.35, 8.2, 12.0), (4.0, 8.0, 12.4), lambda x, d: terra(x, d) + 0.04)
        suolo((12.35, 15.0, 18.02), (0.55, 4.0, 8.0, 12.0, 14.2), zv), suolo((17.4, 18.02), (DA + 0.1, 0.55), zv)
        suolo((-2.6, 2.5, 8.2, 12.0), (-10.7, DR - 0.05), lambda x, d: terra(x, d) + 0.045), suolo((-2.6, 2.5, 8.2), (-12.4, -10.7), lambda x, d: terra(x, d) + 0.045)
        with lato((WR, DR), (WL + 5.25, DR)):
            box(PV, -4.4, -2.8, -0.6, 0.98, -0.05, 0.75), box(PV, -4.4, -2.8, -0.6, 0.76, 0.7, 1.05)
    solo_urto(f)


# ---- texture -------------------------------------------------------------------------------------------------------------------------------
FERMI = (MU, CA, CO, CC, PI, BE, BC, PB, PS, LE, VE, NE, LA, PV, MS, MC, CI, TA, FE, TE, VT, FO)
VIA = tuple(GEMELLI)


def main():
    bozza = "bozza" in sys.argv
    _prepara()
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    prec = [{}]

    def conta(n):
        if bozza:
            tot = {m: sum(len(q) - 2 for q in p[1]) for m, p in kit.parts.items()}
            print("pezzo", n, sum(tot.values()) - sum(prec[0].values()), {m[4:]: k - prec[0].get(m, 0) for m, k in tot.items() if k - prec[0].get(m, 0) > 800})
            prec[0] = tot
    for f in (facciata, avancorpo, cornici, dietro, beige, terrazza, giardino, pergola, cinta, muro_novara, masse):
        f()
        conta(f.__name__)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.08
    ob["lod1_fermi"] = ",".join(FERMI)
    ob["lod1_via"] = ",".join(VIA)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=OCCHI, suolo=-6.0))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1889, {PB: r(0.05, 0.0), LE: r(0.10, 0.0), VE: r(0.12, 0.0), NE: r(0.10, 0.0), FE: r(0.10, 0.01), TE: r(0.10, 0.0), VT: r(0.05, 0.0), FG: r(0.32, 0.02)})
    img[MU] = pietra(MU, 101, 0.016, (((0.870, 0.875, 0.870), 0.30), ((0.775, 0.775, 0.755), 0.20)), 0.001)
    img[CA] = lpi.conci(CA, 102, 7, (0.650, 0.515, 0.415), 0.93, 0.070, (((0.730, 0.600, 0.485), 0.18), ((0.570, 0.430, 0.345), 0.16)))
    img[CO] = pietra(CO, 103, 0.070, (((0.660, 0.540, 0.430), 0.30), ((0.420, 0.325, 0.250), 0.28)), 0.02)
    img[CC] = pietra(CC, 104, 0.080, (((0.520, 0.500, 0.460), 0.32), ((0.270, 0.255, 0.225), 0.36)), 0.03)
    img[PI] = pietra(PI, 105, 0.045, (((0.830, 0.740, 0.610), 0.30), ((0.640, 0.535, 0.415), 0.24)), 0.02)
    img[BE] = pietra(BE, 106, 0.022, (((0.815, 0.725, 0.595), 0.30), ((0.715, 0.615, 0.480), 0.24)), 0.002)
    img[BC] = pietra(BC, 107, 0.030, (((0.890, 0.830, 0.715), 0.30), ((0.745, 0.660, 0.535), 0.20)), 0.004)
    img[LA] = pietra(LA, 108, 0.040, (((0.720, 0.710, 0.670), 0.34), ((0.520, 0.510, 0.465), 0.26)), 0.004)
    img[PV] = lpi.conci(PV, 109, 6, (0.665, 0.625, 0.545), 0.82, 0.055, (((0.735, 0.700, 0.620), 0.26), ((0.545, 0.500, 0.420), 0.28)))
    img[MS] = lpi.conci(MS, 110, 10, (0.560, 0.440, 0.335), 1.28, 0.060, (((0.640, 0.520, 0.405), 0.16), ((0.455, 0.350, 0.265), 0.18)))
    img[MC] = pietra(MC, 111, 0.090, (((0.560, 0.525, 0.450), 0.34), ((0.290, 0.260, 0.215), 0.38)), 0.05)
    img[CI] = pietra(CI, 112, 0.045, (((0.670, 0.655, 0.600), 0.34), ((0.470, 0.455, 0.400), 0.30)), 0.02)
    img[TA] = pietra(TA, 113, 0.120, (((0.400, 0.320, 0.220), 0.36), ((0.200, 0.155, 0.095), 0.40)), 0.12)
    img[FO] = pietra(FO, 114, 0.140, (((0.200, 0.290, 0.100), 0.40), ((0.055, 0.090, 0.035), 0.40)), 0.08)
    img[PS] = lco.stecche(PS)
    img.update({a: img[b] for a, b in GEMELLI.items() if a != FG})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def _occhi():
    p = [(x, d, terra(x, d) + 1.6) for x in (-22, -16, -12, -8, -4, 0, 4, 8, 12, 16, 20, 25) for d in (15.6, 18, 22)] + [(-14.2, d, terra(-14.2, d) + 1.6) for d in range(-34, 15, 4)]
    p += [(x, d, terra(x, d) + 1.6) for x in (-10, -6, -2.5, 0, 2.5, 6, 9, 11) for d in (4.2, 7, 10, 13)] + [(x, d, terra(x, d) + 1.6) for x in (13.2, 15, 17, 20, 25, 30, 35) for d in (0.9, 3, 7, 11)]
    p += [(x, d, terra(x, d) + 1.6) for x in (-1, 2, 5, 8, 11, 14, 17, 22, 28, 34) for d in (-9.6, -11.5, -15)] + [(-6.4, d, terra(-6.4, d) + 1.6) for d in (-18.5, -22, -26, -30, -34)]
    p += [(x, -0.35, ZF + 1.6) for x in (-12, -10, -8, -6, 6, 8, 10, 11.8, 13.5, 15.2)] + [(x, 0.8, ZF + 1.6) for x in (-4, -2, 0, 2, 4)] + [(x, -0.8, ZF + 1.6) for x in (-1.2, 0, 1.2)] + [(s * 2.3, 2.5, 1.8) for s in LAT]
    p += [(x, d, 8.2) for x in (-10, -5, 0, 5, 10) for d in (-7.5, -4, -1.5)] + [(x, d, 9) for x in (14, 17, 22, 28, 34) for d in (-7, -2.5)] + [(x, d, 7.6) for x in (-11, -8.5) for d in (-11, -16, -24, -32)] + [(-4.5, -11, 6.5), (-4.5, -15, 6.5)]
    for s in LAT:
        p += [(s * 26, 14, 13), (s * 28, -5, 12), (s * 20, -28, 13), (s * 13, 9, 7), (s * 14, -4, 10), (s * 34, 10, 18), (s * 6, 6, 9.2), (s * 11, -20, 9)]
    p += [(0, 6, 3), (0, 8, 9), (0, 14, 13), (0, 24, 16), (0, -5, 34), (0, -24, 12), (30, 8, 8), (26, -18, 9), (8, 8, 9), (8, 8, 0.4), (6, 11, 0.3), (10, 6, 0.4)]
    return [(x, -5 - d, z) for x, d, z in p]


OCCHI = _occhi()
if __name__ == "__main__":
    main()
