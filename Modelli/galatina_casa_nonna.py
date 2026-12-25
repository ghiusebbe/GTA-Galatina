"""
Casa di nonna Tetta, Via Pietro Siciliani, Galatina (inventata). Fuori è una casa a corte bianca col balcone; dentro si entra a piedi dal portone:
cucina col camino e la volta a stella, dispensa, scala in pietra, camera della nonna e, passandoci dentro, quella di Uccio col balcone.
Misure e idee: Tools/sorgenti/galatina_casa_nonna/LEGGIMI.md.

    python3 Tools/figure_interni.py nonna                                (solo se cambiano foto e disegni)
    blender -b Modelli/galatina_casa_nonna.blend --python Modelli/galatina_casa_nonna.py [-- bozza]
    blender -b Modelli/galatina_casa_nonna.blend --python Tools/blender_landmark.py -- esporta

x = destra per chi guarda la facciata, d = verso la via (0 = filo del muro, dentro è negativo), z = dal marciapiede.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interni  # noqa: E402
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from interni import L, T, distesa, figura, linea, quadro, qui, rett  # noqa: E402
from kit import arch_band, ball, box, cyl, lathe, prism, tube, wedge  # noqa: E402

ID = "galatina_casa_nonna"
X0, XM, X1, D = -5.6, 1.8, 5.6, 8.8                    # casa da X0 a XM, corte murata da XM a X1; profondità
G, H = 3.9, 7.3                                        # marcapiano, tetto
SM, SF = 0.35, 0.24                                    # muri: spessore in tutto, e quanto ne fa la parte di fuori
XL, XR, FI, DI = X0 + SM, XM - SM, -SM, -D + SM        # facce interne: sinistra, destra, facciata, fondo
PX0, PX1 = 0.36, 0.46                                  # tramezzo fra le stanze e la scala
PAV, SOF, P1, TET = 0.18, 3.72, 4.38, 7.12             # pavimento, sotto del solaio, pavimento di sopra, soffitto di sopra
M0, M1 = -5.55, -5.30                                  # muro fra cucina e dispensa
N0, N1 = -4.75, -4.60                                  # muro fra le due camere
SC0, NG, AL, PE = -1.50, 24, 0.175, 0.255              # scala: dove comincia, gradini, alzata, pedata
SC1 = SC0 - PE * (NG - 1)                              # dove finisce (pianerottolo)
AP = -2.10                                             # sotto il tramezzo è aperto fin qui; di sopra la camera di Uccio arriva a ST
ST = -2.55
DX, DW, DZ = -2.8, 0.72, 2.25                          # portone: mezzeria, mezza luce, imposta
WX, WW = -0.25, 0.45                                   # finestre
VX, VW, VZ = -1.2, 0.50, 1.95                          # vano fra cucina e dispensa: mezzeria, mezza luce, imposta
UX, UW, UZ = -1.0, 0.45, 6.46                          # porta della camera di Uccio
CAM = -3.75                                            # mezzeria del camino

CA, CE, RO, PV = "nonna_calce", "nonna_celeste", "nonna_rosa", "nonna_cementine"
kit.COLORS.update({CA: (0.90, 0.87, 0.79), CE: (0.50, 0.66, 0.70), RO: (0.80, 0.62, 0.55), PV: (0.6, 0.5, 0.4)})
kit.TILE.update({CA: 3.0, CE: 3.0, RO: 3.0, PV: 0.8})


# ---- fuori -------------------------------------------------------------------------------------------------------------------
def arco(x, r, z0, z, h, n=12):
    """contorno di un vano ad arco: x mezzeria, r mezza luce, z0 soglia, z imposta, h freccia."""
    return [(x - r, z0), (x + r, z0)] + [(x + r * math.cos(math.pi * i / n), z + h * math.sin(math.pi * i / n)) for i in range(n + 1)]


def casa():
    fori = [(arco(DX, DW, PAV, DZ, DW), None), (rett(WX - WW, WX + WW, 1.32, 2.70), None), (rett(DX - 0.58, DX + 0.58, P1, 6.55), None), (rett(WX - WW, WX + WW, 4.98, 6.50), None)]
    muro = "intonaco_bianco"
    scultura.solido(muro, rett(X0, XM, 0, H), fori, -SF, 0.0)
    scultura.solido(CA, rett(X0 + 0.2, XM - 0.2, 0.02, SOF), fori[:2], FI, -SF)
    scultura.solido(CE, rett(X0 + 0.2, XM - 0.2, P1 - 0.1, TET), [(rett(DX - 0.58, DX + 0.58, P1, 6.55), None), fori[3]], FI, -SF)
    box(muro, X0, X0 + SF, 0, H, -D, -SF)
    box(muro, X0, XM, 0, H, -D, -D + SF)
    f = [(rett(4.04, 5.06, 4.80, 6.40), None)]                         # il finestrino della scala, sulla corte
    with qui(XM, 0, 90):
        scultura.solido(muro, rett(SF, D, 0, H), f, -SF, 0.0)
        scultura.solido(CA, rett(0.3, D - 0.2, 0.02, TET), f, -SM, -SF)
    box(muro, X0, XM, TET, H, -D, 0.0)
    # rivestimento di dentro: cucina e dispensa in calce, sopra rosa la nonna e celeste Uccio
    box(CA, X0 + SF, XL, 0.02, SOF, -D + 0.2, FI)
    box(CA, X0 + 0.2, XM - 0.2, 0.02, SOF, -D + SF, DI)
    box(CE, X0 + SF, XL, P1 - 0.1, TET, N1, FI)
    box(RO, X0 + SF, XL, P1 - 0.1, TET, -D + 0.2, N1)
    box(RO, X0 + 0.2, PX0, P1 - 0.1, TET, -D + SF, DI)
    box(CA, PX0, XM - 0.2, P1 - 0.1, TET, -D + SF, DI)

    for x0, x1 in ((X0 - 0.04, DX - 1.08), (DX + 1.08, XM + 0.04)):    # zoccolo
        box("zoccolo", x0, x1, 0.0, 1.05, 0.0, 0.08)
    box("zoccolo", X0 - 0.04, X0, 0.0, 1.05, -D - 0.04, 0.0)
    box("zoccolo", XM, XM + 0.04, 0.0, 1.05, -D, -0.5)
    box("zoccolo", X0, XM, 0.0, 1.05, -D - 0.04, -D)
    for sx in (X0, XM):                                                # cantonali
        for k in range(11):
            zk = 1.05 + k * 0.54
            w = 0.52 if k % 2 == 0 else 0.34
            xa, xb = (X0 - 0.04, X0 + w) if sx == X0 else (XM - w, XM + 0.04)
            box("pietra", xa, xb, zk, zk + 0.48, 0.0, 0.09)
            xa, xb = (X0 - 0.04, X0) if sx == X0 else (XM, XM + 0.04)
            box("pietra", xa, xb, zk, zk + 0.48, -0.10, 0.0)
    box("pietra", X0 - 0.06, XM + 0.06, G - 0.14, G + 0.14, 0.0, 0.16)                  # marcapiano
    box("pietra", X0 - 0.06, X0, G - 0.14, G + 0.14, -D - 0.06, 0.0)
    box("pietra", XM, XM + 0.06, G - 0.14, G + 0.14, -D - 0.06, -0.58)
    box("pietra", X0, XM, G - 0.14, G + 0.14, -D - 0.06, -D)
    kit.entablature(X0, XM, H + 0.25, 0.85, mat="pietra", dentil=True)
    box(muro, X0, XM, H + 0.25, H + 0.95, -0.28, 0.0)                                   # parapetto del lastrico
    box(muro, X0, XM, H, H + 0.95, -D, -D + 0.28)
    box(muro, X0, X0 + 0.28, H, H + 0.95, -D, 0.0)
    box(muro, XM - 0.28, XM, H, H + 0.95, -D, 0.0)
    box("pietra", X0 - 0.05, XM + 0.05, H + 0.95, H + 1.08, -0.32, 0.06)
    box(muro, XL - 0.10, XL + 0.65, H, H + 1.75, CAM - 0.45, CAM + 0.45)                # il comignolo, sopra il camino vero
    box("pietra", XL - 0.22, XL + 0.77, H + 1.75, H + 1.92, CAM - 0.57, CAM + 0.57)


def portone():
    box("zoccolo", DX - 1.15, DX + 1.15, 0.0, PAV, 0.0, 0.52)
    box("pietra", DX - DW, DX + DW, 0.02, PAV + 0.003, FI - 0.01, 0.0)
    for s in (-1, 1):
        box("pietra", *sorted((DX + s * DW, DX + s * 1.08)), PAV, DZ, 0.0, 0.22)
        box("pietra", *sorted((DX + s * 0.68, DX + s * 1.14)), 2.20, 2.34, 0.0, 0.28)
    arch_band("pietra", DX, DZ, 1.08, 1.08, 0.36, 0.0, 0.22, n=12)
    prism("statua", [(DX - 0.14, 3.02), (DX + 0.14, 3.02), (DX + 0.22, 3.48), (DX - 0.22, 3.48)], 0.0, 0.30)
    m = "legno"
    box(m, DX - DW, DX + DW, DZ - 0.05, DZ + 0.03, -0.30, -0.18)                        # traversa, e la lunetta coi raggi di ferro
    arch_band(m, DX, DZ, DW, DW, 0.05, -0.28, -0.20, n=12)
    for i in range(1, 8):
        a = math.pi * i / 8
        tube("ferro", (DX + 0.14 * math.cos(a), DZ + 0.03 + 0.14 * math.sin(a), -0.24), (DX + 0.68 * math.cos(a), DZ + 0.68 * math.sin(a), -0.24), 0.010, seg=5)
    arch_band("ferro", DX, DZ + 0.03, 0.15, 0.15, 0.02, -0.25, -0.23, n=8)
    arch_band("ferro", DX, DZ, 0.42, 0.42, 0.018, -0.25, -0.23, n=10)
    for s in (-1, 1):                                                  # le due ante aperte verso dentro
        with qui(DX + s * (DW - 0.01), FI + 0.05, s * 86):
            w = DW - 0.03
            q = lambda a, b, s=s: sorted((-s * a, -s * b))
            box(m, *q(0.0, w), PAV + 0.012, DZ - 0.055, -0.03, 0.03)
            for z0, z1 in ((0.34, 0.92), (1.02, 1.52), (1.62, 2.10)):
                for v in ((0.029, 0.045), (-0.045, -0.029)):
                    prism(m, rett(*q(0.10, w - 0.10), z0, z1), *v)
                    prism(m, rett(*q(0.16, w - 0.16), z0 + 0.06, z1 - 0.06), *((v[0] + 0.015, v[1] + 0.012) if v[0] > 0 else (v[0] - 0.012, v[1] - 0.015)))
            if s > 0:
                tube(L("ottone"), (-w + 0.06, 1.30, -0.07), (-w + 0.06, 1.12, -0.09), 0.012, 0.022, 6)      # il battente
                ball(L("ottone"), -w + 0.06, 1.32, -0.055, 0.030, 8)
    box("statua", DX - 0.28, DX + 0.28, 3.56, 3.84, 0.0, 0.06)
    kit.inscription("14", DX - 0.20, DX + 0.20, 3.70, 0.18, 0.075, "lettere")


def finestre():
    p = "pietra"
    for z0, z1, base in ((1.25, 2.85, 1.32), (4.55, 6.62, 4.98)):      # mostre delle due finestre
        for s in (-1, 1):
            box(p, *sorted((WX + s * WW, WX + s * 0.75)), z0, z1, 0.0, 0.16)
        box(p, WX - WW, WX + WW, z0, base, 0.0, 0.16)
        box(p, WX - WW, WX + WW, base + (1.38 if z0 < 2 else 1.52), z1, 0.0, 0.16)
        box(p, WX - 0.88, WX + 0.88, z0 - 0.13, z0 + 0.01, 0.0, 0.32)
        box(p, WX - 0.90, WX + 0.90, z1 - 0.01, z1 + 0.18, 0.0, 0.32)
        box(p, WX - WW, WX + WW, base - 0.02, base + 0.02, FI - 0.05, 0.02)             # davanzale di dentro
        interni.finestra_vetri(WX, WW, base + 0.02, base + (1.38 if z0 < 2 else 1.52), -0.20, T("bianco"), trav=(0.55,), montanti=(0.0,))
        for s in (-1, 1):                                              # persiane aperte contro il muro
            box("persiana", *sorted((WX + s * 0.77, WX + s * 1.21)), base + 0.02, base + (1.36 if z0 < 2 else 1.50), 0.08, 0.13)
    for i in range(7):                                                 # inferriata del piano terra
        x = WX - WW + 0.075 + (2 * WW - 0.15) * i / 6
        tube("ferro", (x, 1.32, 0.08), (x, 2.70, 0.08), 0.009, seg=5)
    for z in (1.55, 2.01, 2.47):
        box("ferro", WX - WW, WX + WW, z - 0.010, z + 0.010, 0.072, 0.088)

    box(p, DX - 1.55, DX + 1.55, 4.18, P1, 0.0, 0.98)                  # balcone
    for bx in (DX - 1.25, DX, DX + 1.25):
        wedge(p, bx - 0.12, bx + 0.12, [(0.0, 3.72), (0.0, 4.18), (0.86, 4.18), (0.62, 3.92)])
    for s in (-1, 1):
        for z, r in ((5.30, 0.024), (4.48, 0.016)):
            tube("ferro", (DX + s * 1.48, z, 0.0), (DX + s * 1.48, z, 0.92), r)
        for i in range(1, 6):
            box("ferro", DX + s * 1.48 - 0.012, DX + s * 1.48 + 0.012, P1, 5.30, i * 0.15 - 0.012, i * 0.15 + 0.012)
    for z, r in ((5.30, 0.024), (4.48, 0.016)):
        tube("ferro", (DX - 1.48, z, 0.92), (DX + 1.48, z, 0.92), r)
    for i in range(21):
        x = DX - 1.48 + 2.96 * i / 20
        box("ferro", x - 0.012, x + 0.012, P1, 5.30, 0.908, 0.932)
    for s in (-1, 1):
        box(p, *sorted((DX + s * 0.58, DX + s * 0.78)), P1, 6.55, 0.0, 0.15)
        box("persiana", *sorted((DX + s * 0.80, DX + s * 1.34)), 4.42, 6.52, 0.06, 0.11)
        box(T("bianco"), *sorted((DX + s * 0.58, DX + s * 0.54)), P1, 6.55, -0.33, -0.25)
        interni.anta_vetri(DX + s * 0.54, FI + 0.03, 0.52, P1 + 0.012, 6.50, s * 84, -s, T("bianco"), sp=0.040, base=0.55)
    box(p, DX - 0.78, DX + 0.78, 6.55, 6.66, 0.0, 0.15)
    box(p, DX - 0.95, DX + 0.95, 6.65, 6.84, 0.0, 0.34)
    box(T("bianco"), DX - 0.58, DX + 0.58, 6.505, 6.55, -0.33, -0.25)
    box(p, DX - 0.58, DX + 0.58, P1 - 0.10, P1 + 0.004, FI - 0.01, 0.0)

    with qui(XM, 0, 90):                                               # finestrino della scala, sulla corte
        for s in (-1, 1):
            box(p, *sorted((4.55 + s * 0.51, 4.55 + s * 0.65)), 4.75, 6.45, 0.0, 0.14)
            box("persiana", *sorted((4.55 + s * 0.67, 4.55 + s * 1.17)), 4.82, 6.38, 0.05, 0.10)
        box(p, 4.04, 5.06, 6.40, 6.45, 0.0, 0.14)
        box(p, 3.78, 5.32, 4.62, 4.80, 0.0, 0.26)
        box(p, 3.78, 5.32, 6.45, 6.60, 0.0, 0.26)
        interni.finestra_vetri(4.55, 0.51, 4.80, 6.40, -0.18, T("bianco"), trav=(0.6,), montanti=(0.0,))


def corte():
    cx, aw, zc = 3.70, 1.46, 2.15
    m = "intonaco_bianco"
    box("basolato", XM, X1, -0.10, 0.06, -D, 0.25)
    box(m, XM, cx - aw, 0.0, 3.95, -0.50, 0.0)
    box(m, cx + aw, X1, 0.0, 3.95, -0.50, 0.0)
    box("zoccolo", XM + 0.04, cx - aw + 0.02, 0.0, 1.05, -0.54, 0.06)
    box("zoccolo", cx + aw - 0.02, X1 + 0.05, 0.0, 1.05, -0.54, 0.06)
    c = kit.arc_pts(cx, zc, aw, 1.25, 0.0, math.pi, 14)
    for p0, p1 in zip(c, c[1:]):
        prism(m, [p0, p1, (p1[0], 3.95), (p0[0], 3.95)], -0.50, 0.0)
    arch_band("pietra", cx, zc, aw + 0.26, 1.51, 0.28, -0.54, 0.12, n=14)
    prism("statua", [(cx - 0.16, zc + 1.18), (cx + 0.16, zc + 1.18), (cx + 0.24, zc + 1.66), (cx - 0.24, zc + 1.66)], -0.54, 0.20)
    box("pietra", XM + 0.06, X1 + 0.08, 3.95, 4.14, -0.58, 0.12)
    box(m, X1 - 0.35, X1, 0.0, 3.55, -D, -0.45)
    box(m, XM, X1, 0.0, 3.55, -D, -D + 0.35)
    box("pietra", X1 - 0.40, X1 + 0.05, 3.55, 3.68, -D - 0.05, -0.40)
    box("pietra", XM, X1 + 0.05, 3.55, 3.68, -D - 0.05, -D + 0.40)
    for i in range(8):                                                 # la scala della corte, col suo muretto in cima
        box("pietra", XM, XM + 0.95, 0.06, 0.26 * (i + 1), -6.5 + i * 0.34, -6.16 + i * 0.34)
    for px in (XM + 0.2, X1 - 0.45):
        cyl("legno", px, -7.2, 0.06, 3.15, 0.07, 0.07, 6)
    for k in range(5):
        box("legno", XM + 0.1, X1 - 0.35, 3.10, 3.22, -8.5 + k * 0.45, -8.38 + k * 0.45)
    gd = -0.25                                                         # cancello
    for gx in (cx - aw + 0.04, cx - 0.03, cx + 0.03, cx + aw - 0.04):
        box("ferro", gx - 0.025, gx + 0.025, 0.08, 2.75, gd - 0.025, gd + 0.025)
    for gz in (0.14, 0.95, 2.08):
        box("ferro", cx - aw + 0.04, cx + aw - 0.04, gz - 0.022, gz + 0.022, gd - 0.022, gd + 0.022)
    for i in range(17):
        gx = cx - aw + 0.18 + (2 * aw - 0.36) * i / 16.0
        if abs(gx - cx) < 0.07:
            continue
        k = (gx - cx) / aw
        zt = zc + 1.18 * math.sqrt(max(0.0, 1.0 - k * k)) - 0.10
        box("ferro", gx - 0.013, gx + 0.013, 0.14, zt, gd - 0.013, gd + 0.013)
        ball("ferro", gx, zt + 0.03, gd, 0.024, 5)
    arch_band("ferro", cx, zc, aw - 0.02, 1.22, 0.04, gd - 0.02, gd + 0.02, n=14)
    for s in (-1, 1):
        kit.spiral("ferro", cx + s * 0.42, zc + 0.32, 0.24, gd - 0.02, gd + 0.02, s=s, turns=1.1, t=0.04)


# ---- le stanze -----------------------------------------------------------------------------------------------------------------
def parete(mat, x0, x1, z0, z1, vani, d0, d1, spalla=None):
    """muro con le porte vere: vani = contorni che arrivano al pavimento."""
    scultura.solido(mat, rett(x0, x1, z0 - 0.05, z1), [(v, None) for v in vani], d0, d1)
    for v in vani if spalla else ():                                   # il pavimento sotto la porta
        a, b = min(x for x, _ in v), max(x for x, _ in v)
        box(spalla, a, b, z0 - 0.05, z0 + 0.002, d0, d1)


def stanze():
    box(PV, XL, XR, 0.02, PAV, M1, FI)                                 # pavimenti: cementine, e chianche in dispensa e sotto la scala
    box("basolato", XL, XR, 0.02, PAV, DI, M1)
    e = arco(VX, VW, PAV, VZ, 0.38)
    parete(CA, XL, PX0, PAV, SOF, [e], M0, M1, "basolato")
    for q0, q1 in ((M1, M1 + 0.03), (M0 - 0.03, M0)):                  # l'arco in pietra a vista
        e1 = [(VX + (x - VX) * 1.26, z if z <= PAV else VZ + (z - VZ) * 1.42 if z > VZ else z) for x, z in e]
        for a, b, c, g in zip(e[1:], e[2:], e1[1:], e1[2:]):
            prism("pietra", [a, c, g, b], q0, q1)
        prism("pietra", [(VX - VW, PAV), (VX - VW, VZ), (VX - VW * 1.26, VZ), (VX - VW * 1.26, PAV)], q0, q1)
    scultura.volta_stella(CA, XL, PX0, M1, FI, 2.55, SOF, H=1.12, h=0.98)
    box(CA, XL, PX0, 3.12, SOF, DI, M0)                                # soffitto della dispensa, coi suoi travi
    for k in range(5):
        x = XL + 0.55 + 1.12 * k
        box(T("legno_scuro"), x - 0.07, x + 0.07, 2.96, 3.12, DI, M0)

    box(CA, PX0, PX1, PAV - 0.1, SOF, DI, AP)                          # tramezzo della scala, e l'arco per cui ci si sale
    m, r = (AP + FI) / 2, (FI - AP) / 2
    c = [(m + r * math.cos(math.pi * i / 12), 2.05 + 0.42 * math.sin(math.pi * i / 12)) for i in range(13)]
    for a, b in zip(c, c[1:]):
        wedge(CA, PX0, PX1, [a, (a[0], SOF), (b[0], SOF), b])
    for i in range(NG):                                                # gradini di pietra leccese
        z = PAV + AL * (i + 1)
        if i < NG - 1:
            box("pietra", PX1, XR, max(PAV, z - AL * 2.2), z, SC0 - PE * (i + 1), SC0 - PE * i + 0.02)
    box(CA, PX1, XR, SOF, P1 - 0.02, ST, FI)                           # solaio: davanti alla scala, sopra il pianerottolo, sulle stanze
    box("pietra", PX1, XR, P1 - 0.30, P1, DI, SC1 + 0.02)
    box(CA, XL, PX1, SOF, P1 - 0.02, DI, FI)
    box(PV, XL, PX1, P1 - 0.02, P1, DI, FI)
    box(PV, PX1, XR, P1 - 0.02, P1, ST, FI)
    tube(T("legno_scuro"), (XR - 0.07, PAV + 1.02, SC0 + 0.1), (XR - 0.07, P1 + 0.92, SC1), 0.026, seg=7)      # corrimano
    for k in (0.03, 0.35, 0.68, 0.97):
        z, d = PAV + 1.02 + (P1 - PAV - 0.10) * k, SC0 + 0.1 + (SC1 - SC0 - 0.1) * k
        tube(T("ferro"), (XR, z - 0.05, d), (XR - 0.07, z - 0.02, d), 0.010, seg=5)

    box(CA, PX0 + 0.01, PX1, P1, TET, SC1 - 0.03, ST - 0.05)                  # di sopra: tramezzo della scala, con la porta sul pianerottolo
    box(RO, PX0, PX0 + 0.012, P1, TET, SC1 - 0.03, N0)
    box(CE, PX0, PX0 + 0.012, P1, TET, N1, ST - 0.012)
    box(CA, PX0 + 0.01, PX1, 6.50, TET, DI, SC1 - 0.03)
    box(RO, PX0, PX0 + 0.012, 6.50, TET, DI, SC1 - 0.03)
    box(CA, PX0 + 0.012, XR, P1, TET, ST - 0.10, ST - 0.012)
    box(CE, PX0, XR, P1, TET, ST - 0.012, ST)
    box(CE, XR - 0.012, XR, P1, TET, ST, FI)
    v = [rett(UX - UW, UX + UW, P1, UZ)]
    parete(RO, XL, PX0, P1, TET, v, N0, (N0 + N1) / 2)
    parete(CE, XL, PX0, P1, TET, v, (N0 + N1) / 2, N1)
    for d, s in ((N1, 1), (N0, -1)):                                   # mostra della porta di Uccio
        for q in (-1, 1):
            box(T("bianco"), *sorted((UX + q * UW, UX + q * (UW + 0.08))), P1, UZ + 0.08, *sorted((d, d + s * 0.025)))
        box(T("bianco"), UX - UW, UX + UW, UZ, UZ + 0.08, *sorted((d, d + s * 0.025)))
    interni.anta_vetri(UX - UW + 0.02, N0 - 0.03, 0.86, P1 + 0.012, UZ - 0.01, -88, 1, T("bianco"), base=0.80)
    for z0, z1, x0, x1, w in ((TET - 0.16, TET, XL, PX0, 0.14),):      # travi delle camere
        for a, b in ((DI, N0), (N1, FI)):
            for k in range(5):
                x = x0 + 0.55 + 1.12 * k
                box(T("legno_scuro"), x - w / 2, x + w / 2, z0, z1, a, b)
    for x0, x1, d, g in ((XL, PX0, DI, 0), (XL, PX0, N1, 0)):          # battiscopa
        with qui(0, d, g):
            box(T("legno_scuro"), x0, UX - UW - 0.08 if d == N1 else x1, P1, P1 + 0.09, 0, 0.015)
    with qui(XL, 0, 90):
        box(T("legno_scuro"), -N0, -DI, P1, P1 + 0.09, 0, 0.015)
        box(T("legno_scuro"), -FI, -N1, P1, P1 + 0.09, 0, 0.015)

    k = PAV + 1.12                                                     # cucina: fascia celeste ai muri col suo filo blu
    def fascia(a, b):
        box(CE, a, b, PAV, k, 0.0, 0.012)
        box(T("blu"), a, b, k, k + 0.035, 0.0, 0.014)
    with qui(XL, 0, 90):
        fascia(-FI, -CAM - 1.0); fascia(-CAM + 1.0, -M1)
    with qui(0, M1, 0):
        fascia(XL, VX - VW * 1.26); fascia(VX + VW * 1.26, PX0)
    with qui(0, FI, 180):
        fascia(-DX + DW + 0.02, -XL); fascia(-WX + WW, -DX - DW - 0.02); fascia(-PX0, -WX - WW)
        box(CE, -WX - WW, -WX + WW, PAV, k, 0.0, 0.012)
    with qui(PX0, 0, -90):
        fascia(M1, AP)


def tronco_piramide(mat, a, b):
    """solido fra due rettangoli (x0, x1, d0, d1, z)."""
    v = [kit.P(x, r[4], d) for r in (a, b) for x, d in ((r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3]))]
    kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])


def vaso(x, d, z, h, r, mat="terracotta", seg=10, k=1.0):
    """pignata, capasone, orcio: la stessa forma panciuta."""
    lathe(T(mat), x, d, z, [(0.0, r * 0.55), (h * 0.12, r * 0.80), (h * 0.42, r), (h * 0.72, r * 0.80), (h * 0.86, r * 0.52), (h * 0.92, r * 0.56 * k), (h, r * 0.62 * k), (h * 0.99, r * 0.48 * k), (h * 0.86, r * 0.42)], seg=seg)


def camino():
    p, f = "pietra", PAV + 0.26
    with qui(XL, CAM, 90):
        box(p, -1.00, 1.00, PAV, f, 0.0, 0.80)                         # piano del fuoco
        for s in (-1, 1):
            box(p, *sorted((s * 0.74, s * 1.00)), f, PAV + 1.30, 0.0, 0.56)
            wedge(p, *sorted((s * 0.74, s * 1.00)), [(0.56, PAV + 1.06), (0.68, PAV + 1.30), (0.56, PAV + 1.30)])
            box(T("buio"), *sorted((s * 0.725, s * 0.74)), f, PAV + 1.30, 0.0, 0.50)
        box(T("buio"), -0.74, 0.74, f, PAV + 1.60, 0.0, 0.03)
        box(p, -1.12, 1.12, PAV + 1.30, PAV + 1.42, 0.0, 0.74)         # mensola
        tronco_piramide(CA, (-0.98, 0.98, 0.0, 0.58, PAV + 1.42), (-0.55, 0.55, 0.0, 0.36, 3.30))
        for k, (x0, x1, v, z) in enumerate(((-0.42, 0.40, 0.30, 0.06), (-0.36, 0.44, 0.20, 0.07), (-0.30, 0.34, 0.27, 0.16))):       # il fuoco
            tube(T("legno_scuro"), (x0, f + z, v), (x1, f + z + 0.02 * (k - 1), v + 0.05 * (1 - k)), 0.050 - 0.006 * k, seg=7)
        lathe(T("grigio"), 0.0, 0.26, f, [(0.0, 0.44), (0.03, 0.34), (0.05, 0.05)], seg=12, squash=0.55)
        for x, v, h, r, c in ((-0.16, 0.22, 0.36, 0.085, "arancio"), (0.05, 0.27, 0.46, 0.100, "arancio"), (0.24, 0.22, 0.30, 0.075, "arancio"), (-0.05, 0.28, 0.30, 0.060, "giallo"), (0.13, 0.27, 0.24, 0.055, "lampada")):
            lathe(T(c), x, v, f + 0.10, [(0.0, r * 0.7), (h * 0.25, r), (h * 0.62, r * 0.52), (h, 0.0)], seg=6)
        for x, v, h, r in ((-0.52, 0.42, 0.30, 0.125), (0.53, 0.36, 0.36, 0.140)):      # le pignate coi legumi, accanto alla brace
            vaso(x, v, f, h, r, seg=12)
            lathe(T("terracotta"), x, v, f + h, [(0.0, r * 0.62), (0.03, r * 0.40), (0.05, 0.02)], seg=10)
            for s in (-1, 1):
                linea(T("terracotta"), [(x + s * r * 0.60, f + h * 0.90, v), (x + s * r * 1.12, f + h * 0.80, v), (x + s * r * 0.95, f + h * 0.60, v)], 0.014, 5)
        # sulla mensola: San Pietro, la radio, i candelieri; sopra, il fucile del nonno
        z = PAV + 1.42
        figura("nonna_figure", "radio", -0.86, -0.42, z, z + 0.26, 0.695)
        box(T("legno"), -0.87, -0.41, z, z + 0.265, 0.50, 0.69)
        for x in (0.04, 0.50):
            lathe(L("ottone"), x, 0.62, z, [(0.0, 0.045), (0.02, 0.016), (0.11, 0.012), (0.13, 0.030), (0.14, 0.012)], seg=8)
            cyl(T("panna"), x, 0.62, z + 0.13, z + 0.30, 0.012, 0.012, 6)
        for x, c, h in ((0.68, "rosso", 0.17), (0.82, "ottone", 0.14), (0.95, "blu", 0.12)):      # barattoli del caffè, dello zucchero e del sale
            cyl(L(c), x, 0.62, z, z + h, 0.055, 0.055, 10)
            cyl(T("panna"), x, 0.62, z + h, z + h + 0.012, 0.058, 0.058, 10)
        quadro("nonna_foto", "ritratto", 0.27, z + 0.165, 0.20, L("ottone"), 0.60, 0.014, 0.015)
        cyl(L("rosso"), 0.27, 0.68, z, z + 0.05, 0.026, 0.030, 8)      # il lumino davanti al nonno
        ball(T("lampada"), 0.27, z + 0.060, 0.68, 0.012, 6)
        q = 2.24
        v = 0.58 - 0.22 * (q - PAV - 1.42) / (3.30 - PAV - 1.42) + 0.035
        for x in (-0.38, 0.30):
            tube(T("ferro"), (x, q - 0.02, v - 0.06), (x, q - 0.02, v + 0.05), 0.010, seg=5)
            tube(T("ferro"), (x, q - 0.02, v + 0.05), (x, q + 0.04, v + 0.06), 0.010, seg=5)
        for s in (-0.011, 0.011):
            tube(T("ferro"), (-0.12, q + 0.035 + s, v + 0.02), (0.68, q + 0.045 + s, v + 0.02), 0.011, seg=6)
        wedge_ = [(-0.62, q - 0.09), (-0.60, q + 0.03), (-0.28, q + 0.05), (-0.10, q + 0.05), (0.18, q + 0.035), (0.18, q + 0.010), (-0.12, q + 0.005), (-0.30, q - 0.005)]
        prism(T("legno"), wedge_, v, v + 0.035)
        linea(T("ferro"), [(-0.20, q + 0.0, v + 0.018), (-0.17, q - 0.035, v + 0.018), (-0.10, q - 0.030, v + 0.018), (-0.09, q + 0.005, v + 0.018)], 0.006, 5)
        # ai lati: legna, attizzatoio, soffietto
        for x, zz, r in ((1.12, 0.06, 0.055), (1.24, 0.055, 0.05), (1.36, 0.06, 0.055), (1.18, 0.155, 0.05), (1.30, 0.155, 0.055), (1.24, 0.245, 0.05)):
            tube(T("legno"), (x, PAV + zz, 0.06), (x + 0.02, PAV + zz, 0.52), r, seg=7)
        for x, c in ((-1.08, "ferro"), (-1.14, "ferro")):
            tube(T(c), (x, PAV + 0.02, 0.22), (x - 0.02, PAV + 0.92, 0.03), 0.009, seg=5)
    with qui(XL, CAM, 90):                                             # la canna che passa in camera di Uccio
        box(CE, -0.50, 0.50, P1, TET, 0.0, 0.42)


def tavola():
    """apparecchiata per due: nonna Tetta aspetta sempre Uccio."""
    x, d, z = -1.75, -2.95, PAV + 0.76
    a, b = 0.86, 0.46
    with qui(x, d, 0):
        for s in (-1, 1):
            for q in (-1, 1):
                tube(T("legno"), (s * (a - 0.08), PAV, q * (b - 0.08)), (s * (a - 0.08), z - 0.03, q * (b - 0.08)), 0.028, 0.040, 7)
        box(T("legno"), -a + 0.05, a - 0.05, z - 0.12, z - 0.02, -b + 0.05, b - 0.05)
        for i in range(4):                                             # la tovaglia a quadri, coi bordi che cadono
            for j in range(2):
                distesa("nonna_figure", "tovaglia", -a + (i + 0.5) * a / 2, z, -b + (j + 0.5) * b, a / 2, b)
        for g, lungo, fuori in ((0, a, b), (180, a, b), (90, b, a), (-90, b, a)):
            with qui(0, 0, g):
                n = 4 if lungo == a else 2
                for i in range(n):
                    figura("nonna_figure", "tovaglia", -lungo + 2 * lungo * i / n, -lungo + 2 * lungo * (i + 1) / n, z - 0.20, z, fuori + 0.002, (0, 0, 1, 0.5))
                box(T("carta"), -lungo, lungo, z - 0.20, z - 0.001, fuori - 0.006, fuori)
        for px, pd in ((-0.10, -0.22), (0.10, 0.22)):                  # due posti
            lathe(T("bianco"), px, pd, z, [(0.0, 0.07), (0.008, 0.115), (0.020, 0.130), (0.016, 0.110), (0.008, 0.07)], seg=16)
            s = 1 if pd > 0 else -1
            for k, l in ((-0.17, 0.19), (0.17, 0.20), (0.20, 0.17)):
                box(L("acciaio"), px + k * s - 0.007, px + k * s + 0.007, z + 0.001, z + 0.006, pd - l / 2, pd + l / 2)
            interni.bicchiere(px + 0.17 * s, pd - 0.16 * s, z)
        lathe(T("crema"), 0.10, 0.22, z + 0.010, [(0.0, 0.090), (0.035, 0.055), (0.050, 0.0)], seg=10)       # il piatto di Uccio è già pieno
        for k in range(5):
            ball(T("terracotta"), 0.10 + 0.045 * math.cos(1.3 * k), z + 0.050, 0.22 + 0.045 * math.sin(1.3 * k), 0.020, 6)
        lathe(T("terracotta"), -0.48, 0.04, z, [(0.0, 0.08), (0.05, 0.14), (0.085, 0.165), (0.080, 0.150), (0.05, 0.12)], seg=14)      # la zuppiera
        lathe(T("vino"), -0.48, 0.04, z + 0.045, [(0.0, 0.125), (0.020, 0.115), (0.028, 0.0)], seg=12)
        for k in range(7):
            ball(T("cuoio"), -0.48 + 0.075 * math.cos(0.9 * k), z + 0.078, 0.04 + 0.075 * math.sin(0.9 * k), 0.026, 6)
        for px, pd, r in ((0.50, 0.10, 0.12), (0.62, -0.12, 0.07), (0.44, -0.16, 0.07)):          # la puccia e le friselle
            lathe(T("crosta"), px, pd, z, [(0.0, r * 0.86), (r * 0.30, r), (r * 0.62, r * 0.72), (r * 0.74, 0.0)], seg=10)
        interni.bottiglia(-0.20, 0.30, z, "vino", 0.30, 0.040, None, "legno")
        interni.bottiglia(0.30, 0.0, z, "vetro", 0.27, 0.036, None, "bianco")
        distesa("nonna_figure", "conti", -0.70, z + 0.012, -0.26, 0.24, 0.17, 12)       # il quaderno dei conti
        with qui(-0.70, -0.26, 12):
            box(T("blu"), -0.125, 0.125, z + 0.001, z + 0.010, -0.09, 0.09)
        tube(T("rosso"), (-0.64, z + 0.018, -0.20), (-0.56, z + 0.018, -0.33), 0.004, seg=5)
    for px, pd, az in ((-1.85, -3.62, 0), (-1.58, -2.12, 172), (-0.62, -3.05, -92), (-2.90, -3.20, 84)):
        interni.sedia(px, pd, az, PAV)
    tube(T("ferro"), (x, SOF - 0.10, d), (x, 2.42, d), 0.007, seg=5)   # il lume sopra la tavola
    lathe(T("panna"), x, d, 2.22, [(0.0, 0.23), (0.05, 0.20), (0.13, 0.11), (0.19, 0.035), (0.21, 0.0)], seg=16)
    lathe(T("rosso"), x, d, 2.208, [(0.0, 0.225), (0.012, 0.236), (0.024, 0.228)], seg=16)
    ball(T("lampada"), x, 2.25, d, 0.055, 10)


def cucina():
    z1 = PAV + 0.88
    with qui(PX0, 0, -90):                                             # contro il tramezzo, da destra: frigo, pila, fornelli, madia
        box(T("panna"), M1 + 0.04, M1 + 0.66, PAV + 0.05, PAV + 1.52, 0.02, 0.60)
        lathe(T("panna"), M1 + 0.35, 0.31, PAV + 1.52, [(0.0, 0.40), (0.05, 0.36), (0.07, 0.0)], seg=4)
        box(T("grigio"), M1 + 0.05, M1 + 0.65, PAV + 1.05, PAV + 1.065, 0.598, 0.606)
        for a, b in ((0.60, 0.98), (1.12, 1.36)):
            tube(L("cromo"), (M1 + 0.60, PAV + a, 0.635), (M1 + 0.60, PAV + b, 0.635), 0.012, seg=6)
            for q in (a, b):
                tube(L("cromo"), (M1 + 0.60, PAV + q, 0.60), (M1 + 0.60, PAV + q, 0.635), 0.010, seg=5)
        figura("nonna_foto", "biglietto", M1 + 0.16, M1 + 0.36, PAV + 1.20, PAV + 1.38, 0.603)
        ball(T("rosso"), M1 + 0.26, PAV + 1.37, 0.607, 0.012, 6)
        a = M1 + 0.72                                                  # la pila di pietra leccese su due spalle, con la tendina
        for x in (a, a + 1.06):
            box("pietra", x, x + 0.10, PAV, z1 - 0.18, 0.02, 0.52)
        box(T("buio"), a + 0.10, a + 1.06, PAV, z1 - 0.18, 0.02, 0.05)
        for k in range(12):
            q = a + 0.10 + 0.08 * k
            wedge(T("rosso" if k % 2 else "bianco"), q, q + 0.08, [(0.45, PAV + 0.06), (0.49 + 0.012 * (k % 2), PAV + 0.06), (0.47, z1 - 0.18), (0.45, z1 - 0.18)])
        for x0, x1, d0, d1 in ((a, a + 1.16, 0.0, 0.09), (a, a + 1.16, 0.47, 0.56), (a, a + 0.09, 0.09, 0.47), (a + 0.62, a + 1.16, 0.09, 0.47)):
            box("pietra", x0, x1, z1 - 0.18, z1, d0, d1)
        box("pietra", a + 0.09, a + 0.62, z1 - 0.18, z1 - 0.14, 0.09, 0.47)
        linea(L("ottone"), [(a + 0.35, z1 + 0.24, 0.0), (a + 0.35, z1 + 0.24, 0.16), (a + 0.35, z1 + 0.17, 0.19)], 0.013, 6)
        ball(L("ottone"), a + 0.35, z1 + 0.27, 0.06, 0.024, 6)
        cyl(L("acciaio"), a + 0.92, 0.26, z1, z1 + 0.13, 0.12, 0.13, 12)
        b = a + 1.22                                                   # fornelli
        box(T("bianco"), b, b + 0.60, PAV + 0.08, z1, 0.03, 0.55)
        box(T("nero"), b + 0.02, b + 0.58, PAV, PAV + 0.08, 0.05, 0.50)
        box(T("nero"), b + 0.10, b + 0.50, PAV + 0.30, PAV + 0.58, 0.548, 0.556)
        tube(L("cromo"), (b + 0.08, PAV + 0.65, 0.585), (b + 0.52, PAV + 0.65, 0.585), 0.010, seg=6)
        for k in range(5):
            lathe_x = b + 0.10 + 0.10 * k
            tube(T("nero"), (lathe_x, z1 - 0.07, 0.55), (lathe_x, z1 - 0.07, 0.575), 0.020, seg=8)
        box(L("acciaio"), b, b + 0.60, z1, z1 + 0.012, 0.03, 0.55)
        for i in (0.16, 0.44):
            for j in (0.17, 0.41):
                lathe(T("nero"), b + i, j, z1 + 0.012, [(0.0, 0.055), (0.012, 0.050), (0.018, 0.0)], seg=8)
                for g in (0, 90):
                    with qui(b + i, j, g + 45):
                        box(T("ferro"), -0.105, 0.105, z1 + 0.030, z1 + 0.040, -0.006, 0.006)
        cyl(T("rosso"), b + 0.44, 0.17, z1 + 0.04, z1 + 0.20, 0.115, 0.115, 14)            # la pentola del sugo e la moka
        lathe(T("rosso"), b + 0.44, 0.17, z1 + 0.20, [(0.0, 0.118), (0.02, 0.09), (0.03, 0.0)], seg=14)
        ball(T("nero"), b + 0.44, z1 + 0.245, 0.17, 0.018, 6)
        for s in (-1, 1):
            tube(T("nero"), (b + 0.44 + s * 0.115, z1 + 0.15, 0.17), (b + 0.44 + s * 0.155, z1 + 0.15, 0.17), 0.012, seg=5)
        lathe(L("acciaio"), b + 0.16, 0.41, z1 + 0.04, [(0.0, 0.048), (0.07, 0.034), (0.08, 0.034), (0.16, 0.046), (0.175, 0.03), (0.19, 0.0)], seg=8)
        linea(T("nero"), [(b + 0.205, z1 + 0.18, 0.41), (b + 0.245, z1 + 0.17, 0.41), (b + 0.235, z1 + 0.09, 0.41)], 0.009, 5)
        c = b + 0.66                                                   # la madia col pane sotto lo strofinaccio
        box(T("legno"), c, AP - 0.06, PAV + 0.08, z1 - 0.03, 0.02, 0.50)
        box(T("legno_scuro"), c - 0.02, AP - 0.04, z1 - 0.03, z1, 0.01, 0.53)
        for x in (c + 0.02, AP - 0.12):
            box(T("legno_scuro"), x, x + 0.05, PAV, PAV + 0.10, 0.04, 0.48)
        for n in range(6):                                             # maioliche dietro la pila e i fornelli
            w = (AP - 0.04 - a) / 6
            figura("nonna_figure", "maiolica", a + w * n, a + w * (n + 1), z1, z1 + w * 0.75, 0.016)
        box(T("blu"), a, AP - 0.04, z1 + w * 0.75, z1 + w * 0.75 + 0.03, 0.0, 0.02)
        m = z1 + 0.62                                                  # la piattaia coi piatti di Grottaglie
        for q in (0, 0.34):
            box(T("legno"), a, b + 0.60, m + q, m + q + 0.025, 0.0, 0.17)
            box(T("legno"), a, b + 0.60, m + q + 0.07, m + q + 0.085, 0.155, 0.17)
        for x in (a, (a + b + 0.60) / 2, b + 0.575):
            box(T("legno"), x, x + 0.025, m, m + 0.62, 0.0, 0.17)
        for q in range(2):
            for k in range(7):
                x = a + 0.15 + 0.252 * k
                if k == 3:
                    continue
                with qui(x, 0.075, 0):
                    r = 0.115
                    tube(T("bianco"), (0, m + 0.34 * q + 0.03 + r, 0.0), (0, m + 0.34 * q + 0.045 + r, 0.015), r * 0.7, r, 14)
                    tube(T(("blu", "verde", "giallo")[(k + q) % 3]), (0, m + 0.34 * q + 0.038 + r, 0.016), (0, m + 0.34 * q + 0.040 + r, 0.018), r * 0.72, r * 0.70, 12)
                    tube(T("bianco"), (0, m + 0.34 * q + 0.039 + r, 0.018), (0, m + 0.34 * q + 0.040 + r, 0.020), r * 0.52, r * 0.50, 10)
        for k, (x, r) in enumerate(((a + 0.25, 0.10), (a + 0.52, 0.085), (a + 0.76, 0.07))):      # le padelle di rame sotto la piattaia
            tube(L("rame"), (x, m - 0.20, 0.03), (x, m - 0.20, 0.06), r * 0.9, r, 12)
            box(T("ferro"), x - 0.009, x + 0.009, m - 0.20 + r, m - 0.02, 0.035, 0.045)
        quadro("nonna_figure", "giugno", c + 0.28, PAV + 1.72, 0.30, d=0.0, t=0)

    with qui(0, M1, 0):                                                # la cristalliera sul muro di fondo
        a, b = XL + 0.95, VX - 0.86
        t = T("legno_scuro")
        box(t, a, b, PAV + 0.07, PAV + 0.86, 0.0, 0.46)
        box(t, a - 0.03, b + 0.03, PAV + 0.86, PAV + 0.90, 0.0, 0.49)
        for x in (a + 0.05, b - 0.12):
            box(t, x, x + 0.07, PAV, PAV + 0.07, 0.05, 0.40)
        for k in range(3):
            w = (b - a) / 3
            prism(T("legno"), rett(a + w * k + 0.05, a + w * (k + 1) - 0.05, PAV + 0.13, PAV + 0.62), 0.46, 0.475)
            prism(T("legno"), rett(a + w * k + 0.05, a + w * (k + 1) - 0.05, PAV + 0.67, PAV + 0.81), 0.46, 0.475)
            ball(L("ottone"), a + w * (k + 0.5), PAV + 0.74, 0.485, 0.014, 6)
        z0, z1 = PAV + 0.90, PAV + 1.98
        for x in (a, b - 0.05, (a + b) / 2 - 0.025):
            box(t, x, x + 0.05, z0, z1, 0.0, 0.32)
        box(T("legno"), a + 0.05, b - 0.05, z0, z1, 0.0, 0.015)
        for z in (z0 + 0.34, z0 + 0.68):
            box(t, a, b, z, z + 0.02, 0.0, 0.30)
        box(t, a - 0.05, b + 0.05, z1, z1 + 0.07, 0.0, 0.37)
        r = interni.caso(14)
        for q, z in enumerate((z0, z0 + 0.36, z0 + 0.70)):             # il servizio buono, che non si usa mai
            for k in range(9):
                x = a + 0.13 + (b - a - 0.26) * k / 8
                if abs(x - (a + b) / 2) < 0.06:
                    continue
                if q == 0:
                    interni.tazzina(x, 0.17, z)
                elif q == 1:
                    interni.bicchiere(x, 0.14, z, 0.12, 0.032)
                    lathe(L("vetro"), x, 0.23, z, [(0.0, 0.028), (0.01, 0.006), (0.06, 0.006), (0.075, 0.026), (0.13, 0.030)], seg=7)
                elif k % 2 == 0:
                    lathe(T("bianco"), x, 0.16, z, [(0.0, 0.05), (0.02 + r.random() * 0.02, 0.10), (0.10, 0.10), (0.15, 0.06), (0.17, 0.02)], seg=10)
        vaso((a + b) / 2 - 0.3, 0.20, z1 + 0.07, 0.26, 0.11, "verde", 10)
        vaso((a + b) / 2 + 0.3, 0.20, z1 + 0.07, 0.22, 0.10, "blu", 10)
    with qui(0, M1, 0):
        quadro("nonna_figure", "santino", -0.42, 2.02, 0.30, L("ottone"), 0.0, 0.03)
        quadro("nonna_figure", "pendola", VX, 2.80, 0.30, T("legno_scuro"), 0.0, 0.03, 0.05)


def ingresso():
    """il lato della facciata: foto, televisore, poltrona, attaccapanni."""
    with qui(0, FI, 180):                                              # qui x è rovesciata: 2.8 = portone, 0.25 = finestra
        quadro("nonna_foto", "nozze", 1.32, 2.02, 0.46, T("legno_scuro"), 0.0, 0.05)
        quadro("nonna_foto", "torino", 1.05, 1.56, 0.22, T("nero"), 0.0, 0.018)
        quadro("nonna_foto", "mare", 1.55, 1.56, 0.26, T("legno"), 0.0, 0.018)
        box(T("legno_scuro"), 4.00, 4.95, 1.90, 2.02, 0.0, 0.025)      # attaccapanni: scialle, coppola, borsa della spesa
        for k in range(4):
            x = 4.12 + 0.235 * k
            tube(L("ottone"), (x, 1.95, 0.02), (x, 1.98, 0.10), 0.010, seg=5)
        wedge(T("nero"), 4.02, 4.24, [(0.03, 1.98), (0.12, 1.96), (0.16, 1.30), (0.10, 1.05), (0.04, 1.08)])
        lathe(T("grigio"), 4.355, 0.10, 1.95, [(0.0, 0.10), (0.03, 0.115), (0.07, 0.09), (0.085, 0.0)], seg=10)
        wedge(T("verde"), 4.68, 4.96, [(0.05, 1.32), (0.17, 1.32), (0.13, 1.70), (0.07, 1.70)])
        linea(T("verde"), [(4.70, 1.70, 0.10), (4.82, 1.96, 0.10), (4.94, 1.70, 0.10)], 0.010, 5)
        for s, c in ((-1, "panna"), (1, "panna")):                     # tendine della finestra
            x = 0.25 + s * 0.36
            for k in range(6):
                wedge(T(c), x + 0.036 * (k - 3), x + 0.036 * (k - 2), [(0.03 + 0.022 * (k % 2), 1.24), (0.042 + 0.022 * (k % 2), 1.24), (0.05 + 0.012 * (k % 2), 2.74), (0.04 + 0.012 * (k % 2), 2.74)])
        tube(T("legno_scuro"), (-0.30 + 0.25 - 0.18, 2.76, 0.05), (0.25 + 0.58, 2.76, 0.05), 0.012, seg=6)
    vaso(WX, -0.27, 1.34, 0.15, 0.09, "terracotta", 8)                 # il basilico sul davanzale
    for k in range(6):
        ball(T("foglia"), WX + 0.055 * math.cos(k * 1.05), 1.54 + 0.03 * (k % 2), -0.27 + 0.055 * math.sin(k * 1.05), 0.060, 6)

    with qui(-4.76, -0.82, 148):                                       # televisore sul suo mobiletto, col centrino
        box(T("legno"), -0.34, 0.34, PAV + 0.42, PAV + 0.47, -0.24, 0.24)
        for s in (-1, 1):
            for q in (-1, 1):
                tube(T("legno_scuro"), (s * 0.33, PAV, q * 0.22), (s * 0.28, PAV + 0.42, q * 0.18), 0.013, 0.020, 6)
        z = PAV + 0.47
        box(T("legno_scuro"), -0.32, 0.32, z + 0.03, z + 0.50, -0.20, 0.17)
        tronco_piramide(T("nero"), (-0.27, 0.27, -0.21, -0.20, z + 0.06), (-0.20, 0.20, -0.30, -0.20, z + 0.40))
        box(T("nero"), -0.30, 0.17, z + 0.055, z + 0.475, 0.168, 0.176)
        figura("nonna_figure", "tv", -0.28, 0.15, z + 0.10, z + 0.43, 0.180)
        for zz in (0.38, 0.29):
            tube(L("cromo"), (0.245, z + zz, 0.17), (0.245, z + zz, 0.195), 0.026, seg=8)
        for k in range(4):
            box(T("panna"), 0.20, 0.29, z + 0.10 + 0.03 * k, z + 0.115 + 0.03 * k, 0.169, 0.176)
        lathe(T("bianco"), 0.0, 0.0, z + 0.50, [(0.0, 0.17), (0.004, 0.165)], seg=12)
        for s in (-1, 1):
            tube(L("cromo"), (0.0, z + 0.53, -0.05), (s * 0.26, z + 0.92, -0.10), 0.005, seg=4)
        ball(T("nero"), 0.0, z + 0.52, -0.05, 0.035, 8)
        lathe(T("bianco"), 0.16, 0.05, z + 0.504, [(0.0, 0.035), (0.10, 0.045), (0.14, 0.02), (0.17, 0.028), (0.19, 0.0)], seg=8)      # Madonnina di Lourdes
        lathe(T("azzurro"), 0.16, 0.05, z + 0.59, [(0.0, 0.047), (0.06, 0.026), (0.10, 0.032), (0.12, 0.0)], seg=8)
    with qui(-4.62, -2.10, 2):                                        # la poltrona della nonna, girata un po' verso il televisore
        m, c = T("verde"), T("legno_scuro")
        for s in (-1, 1):
            for q in (-0.28, 0.26):
                tube(c, (s * 0.27, PAV, q), (s * 0.26, PAV + 0.16, q), 0.018, 0.024, 6)
            box(m, *sorted((s * 0.25, s * 0.36)), PAV + 0.15, PAV + 0.60, -0.30, 0.30)
            box(c, *sorted((s * 0.255, s * 0.355)), PAV + 0.60, PAV + 0.62, -0.28, 0.32)
        box(m, -0.25, 0.25, PAV + 0.15, PAV + 0.36, -0.30, 0.31)
        box(T("foglia"), -0.24, 0.24, PAV + 0.36, PAV + 0.46, -0.24, 0.30)
        wedge(m, -0.36, 0.36, [(-0.36, PAV + 0.15), (-0.22, PAV + 0.15), (-0.28, PAV + 1.02), (-0.36, PAV + 1.05), (-0.44, PAV + 1.00)])
        for k in range(3):                                             # lo scialle all'uncinetto sullo schienale
            wedge(T(("rosa", "bianco", "azzurro")[k]), -0.26 + 0.175 * k, -0.085 + 0.175 * k, [(-0.215, PAV + 0.66), (-0.205, PAV + 0.66), (-0.262, PAV + 1.035), (-0.36, PAV + 1.070), (-0.455, PAV + 1.01), (-0.44, PAV + 0.99), (-0.36, PAV + 1.052), (-0.275, PAV + 1.022)])
    with qui(XL, 0, 90):
        quadro("nonna_foto", "uliveto", 2.05, 1.92, 0.62, T("legno"), 0.0, 0.045)
    with qui(0, 0, 0):
        distesa("nonna_figure", "tappeto", -4.35, PAV + 0.006, -1.42, 1.15, 0.70, -30)


def dispensa():
    """le provviste, gli attrezzi e, sotto la chianca con l'anello, quello che serve all'atto quattro."""
    r = interni.caso(9)
    with qui(0, DI, 0):                                                # gli scaffali coi vasetti
        a, b = XL + 0.15, -1.35
        for x in (a, (a + b) / 2, b - 0.05):
            box(T("legno"), x, x + 0.05, PAV, PAV + 2.02, 0.0, 0.34)
        for q in range(5):
            box(T("legno_chiaro"), a, b, PAV + 0.18 + 0.46 * q - 0.03, PAV + 0.18 + 0.46 * q, 0.0, 0.36)
        for q in range(4):
            z = PAV + 0.18 + 0.46 * q
            x = a + 0.14
            while x < b - 0.12:
                if abs(x - (a + b) / 2 - 0.02) < 0.09:
                    x += 0.13
                    continue
                c = ("rosso", "rosso", "verde", "giallo", "rosso", "foglia")[(q * 2 + r.randrange(2)) % 6] if q else "rosso"
                h, w = 0.17 + 0.05 * (r.random() < 0.4), 0.046 + 0.008 * r.random()
                if r.random() < 0.92:
                    v = 0.22 + r.uniform(-0.03, 0.03)
                    lathe(L(c), x, v, z, [(0.0, w), (h * 0.80, w), (h * 0.90, w * 0.72)], seg=6)
                    lathe(T("ottone" if r.random() < 0.6 else "bianco"), x, v, z + h * 0.88, [(0.0, w * 0.80), (h * 0.13, w * 0.80)], seg=6)
                x += 0.15
        for k in range(4):                                             # in cima le forme di formaggio
            lathe(T("crema"), a + 0.35 + 0.42 * k + 0.4 * (k > 1), 0.18, PAV + 2.02, [(0.0, 0.12), (0.05, 0.13), (0.10, 0.12), (0.10, 0.0)], seg=12)
    for x, d, h, w in ((-4.78, -6.05, 1.10, 0.36), (-4.80, -6.95, 0.92, 0.32)):         # i capasoni del vino e dell'olio
        vaso(x, d, PAV, h, w, "terracotta", 16)
        for s in (-1, 1):
            linea(T("terracotta"), [(x + s * w * 0.42, PAV + h * 0.90, d), (x + s * w * 0.80, PAV + h * 0.88, d), (x + s * w * 0.86, PAV + h * 0.72, d)], 0.026, 6)
        lathe(T("legno_chiaro"), x, d, PAV + h, [(0.0, w * 0.64), (0.025, w * 0.64), (0.03, 0.0)], seg=12)
    for x, d, h in ((-3.80, -5.88, 0.46), (-3.42, -5.82, 0.40)):       # damigiane impagliate
        lathe(T("paglia"), x, d, PAV, [(0.0, 0.15), (0.04, 0.19), (h * 0.55, 0.20), (h * 0.80, 0.13)], seg=12)
        lathe(L("verde_vetro"), x, d, PAV + h * 0.78, [(0.0, 0.13), (h * 0.12, 0.06), (h * 0.34, 0.04), (h * 0.36, 0.0)], seg=10)
        linea(T("paglia"), [(x - 0.17, PAV + h * 0.66, d), (x - 0.24, PAV + h * 0.80, d), (x - 0.13, PAV + h * 0.84, d)], 0.012, 5)
    for x, d, h, c in ((-0.05, -8.10, 0.62, "panna"), (-0.55, -8.18, 0.52, "carta"), (0.02, -7.55, 0.50, "carta")):       # sacchi di fave e di farina
        lathe(T(c), x, d, PAV, [(0.0, 0.20), (0.06, 0.25), (h * 0.55, 0.26), (h * 0.85, 0.21), (h, 0.23), (h * 0.96, 0.18), (h * 0.90, 0.0)], seg=10, folds=(5, 0.06, 0.5))
    lathe(T("cuoio"), 0.02, -7.55, PAV + 0.44, [(0.0, 0.19), (0.05, 0.12), (0.07, 0.0)], seg=10)
    for k, (x, d, z) in enumerate(((-0.02, -6.55, 0), (-0.02, -6.22, 0), (-0.02, -6.40, 0.36))):         # latte dell'olio
        box(L("verde" if k != 1 else "giallo"), x - 0.12, x + 0.12, PAV + z, PAV + z + 0.35, d - 0.12, d + 0.12)
        cyl(T("rosso"), x - 0.05, d, PAV + z + 0.35, PAV + z + 0.38, 0.025, 0.025, 7)
    with qui(PX0, 0, -90):                                             # la scala per gli ulivi e la rete, appoggiate al tramezzo
        for s in (-0.18, 0.18):
            tube(T("legno_chiaro"), (-7.05 + s, PAV, 0.45), (-7.05 + s * 0.5, PAV + 2.35, 0.05), 0.024, seg=6)
        for k in range(7):
            w = 0.18 - 0.012 * k
            zz = 0.28 + 0.31 * k
            tube(T("legno_chiaro"), (-7.05 - w, PAV + zz, 0.45 - 0.17 * zz), (-7.05 + w, PAV + zz, 0.45 - 0.17 * zz), 0.013, seg=5)
    z = 2.72                                                           # pomodori, aglio e peperoni appesi alla pertica
    for d in (-6.35, -7.35):
        tube(T("legno_chiaro"), (XL + 0.5, z, d), (-0.9, z, d), 0.020, seg=6)
        for x in (XL + 0.57, -1.0):
            tube(T("ferro"), (x, z, d), (x, 2.97, d), 0.006, seg=4)
        for k in range(5):
            x = XL + 0.95 + 0.72 * k + r.uniform(-0.1, 0.1)
            c = ("rosso", "carta", "rosso", "arancio", "rosso")[(k + (d < -7)) % 5]
            n = 7 if c != "carta" else 6
            tube(T("paglia"), (x, z, d), (x, z - 0.10 - 0.065 * n, d), 0.010, seg=4)
            w, giri = 0.074 if c != "arancio" else 0.055, []           # la treccia: un nodo ogni 6,5 cm
            for i in range(n):
                q = 0.065 * i
                giri += [(q, w * 0.42), (q + 0.018, w * (0.90 + 0.15 * r.random())), (q + 0.048, w * (0.86 + 0.15 * r.random()))]
            lathe(T(c), x, d, z - 0.065 - 0.065 * n, giri + [(0.065 * n, w * 0.2)], seg=7, folds=(3, 0.20, 9.0))
    x, d = -2.15, -6.85                                                # la chianca smossa, con l'anello
    box("pietra", x - 0.40, x + 0.40, PAV - 0.02, PAV + 0.018, d - 0.40, d + 0.40)
    for g in (0, 180, 90, -90):
        with qui(x, d, g):
            box(T("buio"), -0.42, 0.42, PAV, PAV + 0.003, 0.40, 0.42)
    linea(T("ferro"), [(x + 0.075 * math.cos(math.pi * k / 5), PAV + 0.032, d + 0.24 + 0.075 * math.sin(math.pi * k / 5)) for k in range(11)], 0.011, 5)
    ball(T("ferro"), x, PAV + 0.025, d + 0.165, 0.022, 6)
    tube(T("legno_chiaro"), (VX - 0.95, PAV + 0.10, M0 - 0.10), (VX - 0.90, PAV + 1.45, M0 - 0.03), 0.012, seg=5)                   # la scopa
    lathe(T("paglia"), VX - 0.95, M0 - 0.12, PAV, [(0.0, 0.12), (0.22, 0.05), (0.30, 0.02)], seg=8, squash=0.45)
    lathe(T("panna"), -2.4, -7.0, 2.70, [(0.0, 0.13), (0.03, 0.12), (0.08, 0.04), (0.10, 0.0)], seg=12)
    tube(T("ferro"), (-2.4, 2.78, -7.0), (-2.4, 3.12, -7.0), 0.006, seg=4)
    ball(T("lampada"), -2.4, 2.70, -7.0, 0.045, 8)


def rete(x0, x1, z, d, h, mat, sp=0.014):
    """testata di letto in ferro: tondini fra due montanti, coi pomelli."""
    for x in (x0, x1):
        tube(mat, (x, P1, d), (x, z + h, d), 0.022, seg=7)
        ball(L("ottone"), x, z + h + 0.03, d, 0.036, 8)
    linea(mat, [(x0 + (x1 - x0) * k / 10, z + h - 0.06 + 0.16 * math.sin(math.pi * k / 10), d) for k in range(11)], 0.016, 6)
    tube(mat, (x0, z + 0.10, d), (x1, z + 0.10, d), 0.014, seg=6)
    n = int((x1 - x0) / 0.15)
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        tube(mat, (x, z + 0.10, d), (x, z + h - 0.06 + 0.155 * math.sin(math.pi * k / n), d), 0.008, seg=5)


def letto(x0, x1, lungo, coperta, lenzuola, cuscini, nx):
    """letto col capo al muro (piano di lavoro sul muro): x0-x1 larghezza, lungo = quanto esce."""
    z = P1 + 0.30
    box(T("ferro"), x0, x1, z, z + 0.05, 0.04, lungo)
    box(T(lenzuola), x0 + 0.02, x1 - 0.02, z + 0.05, z + 0.27, 0.05, lungo - 0.03)
    a, b, t = x0 - 0.02, x1 + 0.02, z + 0.29
    n = max(1, round((lungo - 0.62) / 0.75))
    for i in range(nx):
        for j in range(n):
            w, v = (b - a) / nx, (lungo - 0.60) / n
            distesa("nonna_figure", coperta, a + w * (i + 0.5), t, 0.60 + v * (j + 0.5), w, v)
    for j in range(n):                                                 # la coperta che scende ai lati e ai piedi
        v = (lungo - 0.60) / n
        for s in (-1, 1):
            with qui(a if s < 0 else b, 0.60 + v * (j + 0.5), 90 * s):
                figura("nonna_figure", coperta, -v / 2, v / 2, t - 0.26, t, 0.0, (0, 0, 1, 0.5))
    for i in range(nx):
        w = (b - a) / nx
        figura("nonna_figure", coperta, a + w * i, a + w * (i + 1), t - 0.26, t, lungo, (0, 0, 1, 0.5))
    box(T(lenzuola), a, b, t - 0.02, t + 0.012, 0.50, 0.68)            # il risvolto del lenzuolo
    w = (x1 - x0) / cuscini
    for k in range(cuscini):
        c = x0 + w * (k + 0.5)
        lathe(T("bianco"), c, 0.29, t - 0.03, [(0.0, w * 0.30), (0.05, w * 0.42), (0.10, w * 0.36), (0.14, w * 0.12), (0.145, 0.0)], seg=10, squash=0.44 if cuscini == 1 else 0.60)


def comodino(x, z=P1):
    box(T("legno_scuro"), x - 0.21, x + 0.21, z + 0.10, z + 0.56, 0.02, 0.36)
    box(T("marmo"), x - 0.23, x + 0.23, z + 0.56, z + 0.585, 0.0, 0.39)
    for q in (0.16, 0.42):
        prism(T("legno"), rett(x - 0.17, x + 0.17, z + q, z + q + 0.13), 0.36, 0.372)
        ball(L("ottone"), x, z + q + 0.065, 0.382, 0.012, 6)
    for s in (-1, 1):
        box(T("legno_scuro"), *sorted((x + s * 0.21, x + s * 0.16)), z, z + 0.10, 0.04, 0.34)


def camera_nonna():
    with qui(XL, -6.55, 90):
        letto(-0.82, 0.82, 1.96, "copriletto", "panna", 2, 2)
        rete(-0.84, 0.84, P1 + 0.35, 0.03, 0.80, L("ottone"))
        rete(-0.84, 0.84, P1 + 0.20, 2.00, 0.48, L("ottone"))
        for x in (-1.15, 1.15):
            comodino(x)
        quadro("nonna_figure", "capezzale", 0.0, P1 + 1.72, 0.74, L("ottone"), 0.0, 0.05, 0.04)
        for a, b, c, e in ((-0.018, 0.018, 1.62, 1.98), (-0.11, 0.11, 1.83, 1.865)):   # il crocifisso, col rametto della domenica delle Palme
            box(T("legno_scuro"), 1.15 + a, 1.15 + b, P1 + c, P1 + e, 0.0, 0.022)
        lathe(L("ottone"), 1.15, 0.030, P1 + 1.68, [(0.0, 0.008), (0.06, 0.014), (0.13, 0.018), (0.16, 0.012)], seg=6)
        linea(T("foglia"), [(1.10, P1 + 1.70, 0.02), (1.17, P1 + 1.88, 0.03), (1.26, P1 + 2.02, 0.03)], 0.010, 5)
        for x in (-1.15, 1.15):                                        # abat-jour
            lathe(L("ottone"), x, 0.20, P1 + 0.585, [(0.0, 0.06), (0.015, 0.02), (0.18, 0.012)], seg=8)
            lathe(T("lampada" if x < 0 else "panna"), x, 0.20, P1 + 0.74, [(0.0, 0.115), (0.13, 0.065), (0.13, 0.0)], seg=12)
        interni.bicchiere(-1.03, 0.29, P1 + 0.585, 0.10, 0.032)
        linea(T("nero"), [(1.02 + 0.045 * math.cos(k * 0.7), P1 + 0.592, 0.28 + 0.035 * math.sin(k * 0.7)) for k in range(10)], 0.005, 4)      # la corona del rosario
    with qui(0, DI, 0):                                                # il comò con lo specchio
        a, b, t = -2.55, -1.35, T("legno_scuro")
        box(t, a, b, P1 + 0.08, P1 + 0.88, 0.0, 0.48)
        box(T("marmo"), a - 0.03, b + 0.03, P1 + 0.88, P1 + 0.91, 0.0, 0.51)
        for x in (a + 0.02, b - 0.09):
            box(t, x, x + 0.07, P1, P1 + 0.08, 0.03, 0.45)
        for q in range(4):
            prism(T("legno"), rett(a + 0.05, b - 0.05, P1 + 0.12 + 0.19 * q, P1 + 0.28 + 0.19 * q), 0.48, 0.494)
            for s in (-0.30, 0.30):
                ball(L("ottone"), (a + b) / 2 + s, P1 + 0.20 + 0.19 * q, 0.506, 0.014, 6)
        c, z = (a + b) / 2, P1 + 0.91
        box(t, c - 0.42, c + 0.42, z + 0.10, z + 0.92, 0.01, 0.05)
        box(L("specchio"), c - 0.36, c + 0.36, z + 0.16, z + 0.86, 0.05, 0.056)
        prism(t, [(c - 0.42, z + 0.92), (c + 0.42, z + 0.92), (c + 0.20, z + 1.03), (c, z + 1.07), (c - 0.20, z + 1.03)], 0.01, 0.045)
        lathe(T("legno_scuro"), a + 0.20, 0.26, z, [(0.0, 0.10), (0.025, 0.10), (0.03, 0.0)], seg=12)       # la Madonna sotto la campana di vetro
        lathe(T("azzurro"), a + 0.20, 0.26, z + 0.03, [(0.0, 0.055), (0.12, 0.038), (0.17, 0.045), (0.20, 0.02)], seg=8)
        ball(T("pelle"), a + 0.20, z + 0.235, 0.26, 0.022, 7)
        for k in range(8):                                             # la campana: solo le stecche d'ottone
            g = math.pi * k / 4
            linea(L("ottone"), [(a + 0.20 + 0.088 * math.cos(g), z + 0.03, 0.26 + 0.088 * math.sin(g)), (a + 0.20 + 0.088 * math.cos(g), z + 0.24, 0.26 + 0.088 * math.sin(g)), (a + 0.20, z + 0.33, 0.26)], 0.003, 3)
        quadro("nonna_foto", "ritratto", b - 0.20, z + 0.14, 0.17, L("ottone"), 0.24, 0.014, 0.014)
        lathe(L("rosa"), c + 0.12, 0.34, z, [(0.0, 0.03), (0.05, 0.04), (0.07, 0.012), (0.10, 0.012), (0.11, 0.02), (0.13, 0.0)], seg=8)
        quadro("nonna_foto", "uliveto", -0.62, P1 + 1.62, 0.50, T("legno_scuro"), 0.0, 0.04)
        interni.sedia(-0.62, 0.34, 0, P1, T("legno_scuro"), T("rosso"))
    with qui(0, N0, 180):                                              # l'armadio dei corredi, contro il muro della camera di Uccio
        a, b, t = 2.62, 4.32, T("legno_scuro")
        box(t, a, b, P1 + 0.06, P1 + 2.10, 0.0, 0.56)
        box(t, a - 0.05, b + 0.05, P1 + 2.10, P1 + 2.18, 0.0, 0.62)
        box(t, a - 0.02, b + 0.02, P1, P1 + 0.08, 0.0, 0.58)
        w = (b - a) / 3
        for k in range(3):
            if k == 1:
                box(L("specchio"), a + w + 0.07, a + 2 * w - 0.07, P1 + 0.22, P1 + 1.98, 0.56, 0.568)
                box(T("legno"), a + w + 0.03, a + 2 * w - 0.03, P1 + 0.17, P1 + 2.03, 0.556, 0.564)
            else:
                prism(T("legno"), rett(a + w * k + 0.06, a + w * (k + 1) - 0.06, P1 + 0.17, P1 + 1.02), 0.56, 0.575)
                prism(T("legno"), rett(a + w * k + 0.06, a + w * (k + 1) - 0.06, P1 + 1.10, P1 + 2.03), 0.56, 0.575)
            ball(L("ottone"), a + w * (k + (0.92 if k == 0 else 0.08)), P1 + 1.06, 0.585, 0.016, 6)
        for k, (x, c, h) in enumerate(((a + 0.35, "carta", 0.18), (a + 0.95, "cuoio", 0.22), (a + 1.40, "azzurro", 0.14))):       # scatole e la valigia di cartone
            box(T(c), x - 0.25, x + 0.25, P1 + 2.18, P1 + 2.18 + h, 0.08, 0.48)
    with qui(PX0, -6.05, -90):                                         # la macchina da cucire a pedale
        for s in (-1, 1):
            linea(T("ferro"), [(s * 0.36, P1, 0.08), (s * 0.30, P1 + 0.36, 0.22), (s * 0.36, P1 + 0.70, 0.08)], 0.016, 5)
            linea(T("ferro"), [(s * 0.36, P1, 0.42), (s * 0.30, P1 + 0.36, 0.28), (s * 0.36, P1 + 0.70, 0.42)], 0.016, 5)
            tube(T("ferro"), (s * 0.36, P1 + 0.02, 0.06), (s * 0.36, P1 + 0.02, 0.44), 0.014, seg=5)
        box(T("ferro"), -0.20, 0.20, P1 + 0.08, P1 + 0.10, 0.12, 0.38)
        tube(T("ferro"), (-0.34, P1 + 0.10, 0.25), (0.34, P1 + 0.10, 0.25), 0.010, seg=5)
        box(T("legno"), -0.46, 0.46, P1 + 0.70, P1 + 0.74, 0.04, 0.48)
        z = P1 + 0.74
        box(T("nero"), -0.20, 0.22, z, z + 0.04, 0.17, 0.35)
        box(T("nero"), 0.12, 0.20, z + 0.04, z + 0.25, 0.22, 0.30)
        box(T("nero"), -0.19, 0.20, z + 0.20, z + 0.28, 0.22, 0.30)
        box(T("nero"), -0.19, -0.12, z + 0.09, z + 0.28, 0.225, 0.295)
        box(L("ottone"), -0.10, 0.10, z + 0.225, z + 0.250, 0.298, 0.303)
        tube(L("cromo"), (0.20, z + 0.20, 0.26), (0.235, z + 0.20, 0.26), 0.065, 0.065, 12)
        tube(L("cromo"), (-0.155, z + 0.045, 0.26), (-0.155, z + 0.10, 0.26), 0.006, seg=4)
        wedge(T("rosa"), -0.42, -0.10, [(0.10, z + 0.042), (0.44, z + 0.042), (0.485, z + 0.03), (0.50, z - 0.20), (0.492, z - 0.20), (0.476, z + 0.02), (0.44, z + 0.034), (0.10, z + 0.034)])
        for k, c in enumerate(("rosso", "blu", "giallo")):
            cyl(T(c), 0.30 + 0.05 * k, 0.14, z, z + 0.05, 0.016, 0.016, 7)
    interni.sedia(PX0 - 0.72, -6.05, 90, P1, T("legno_scuro"), T("paglia"))
    distesa("nonna_figure", "tappeto", -2.70, P1 + 0.006, -6.55, 0.62, 1.10, 90)
    lume(-2.35, -6.30)


def lume(x, d):
    """lampada da soffitto a tre bracci."""
    z = TET - 0.62
    tube(L("ottone"), (x, z, d), (x, TET, d), 0.010, seg=5)
    ball(L("ottone"), x, z, d, 0.045, 8)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        q = (x + 0.24 * math.cos(a), d + 0.24 * math.sin(a))
        linea(L("ottone"), [(x, z, d), (x + 0.13 * math.cos(a), z - 0.07, d + 0.13 * math.sin(a)), (q[0], z + 0.01, q[1])], 0.009, 5)
        lathe(T("lampada"), q[0], q[1], z + 0.01, [(0.0, 0.022), (0.05, 0.065), (0.11, 0.058), (0.14, 0.02)], seg=10)


def camera_uccio():
    """come l'ha lasciata dieci anni fa; la valigia non l'ha ancora disfatta."""
    with qui(XL, -2.15, 90):
        letto(-0.46, 0.46, 1.98, "coperta", "bianco", 1, 1)
        rete(-0.47, 0.47, P1 + 0.32, 0.03, 0.62, T("ferro"))
        rete(-0.47, 0.47, P1 + 0.20, 2.00, 0.34, T("ferro"))
        figura("nonna_figure", "sciarpa", -0.66, 0.66, P1 + 1.98, P1 + 2.20, 0.012)
        box(T("nero"), -0.66, 0.66, P1 + 1.98, P1 + 2.20, 0.0, 0.010)
        quadro("nonna_foto", "poster", 0.0, P1 + 1.52, 0.58, d=0.0, t=0)
        comodino(-0.82)
        lathe(T("rosso"), -0.88, 0.17, P1 + 0.585, [(0.0, 0.06), (0.02, 0.05), (0.03, 0.0)], seg=10)          # lampada da scrivania piegata sul letto
        linea(L("cromo"), [(-0.88, P1 + 0.60, 0.17), (-0.94, P1 + 0.80, 0.14), (-0.80, P1 + 0.93, 0.20)], 0.008, 5)
        tube(T("rosso"), (-0.82, P1 + 0.94, 0.19), (-0.74, P1 + 0.88, 0.23), 0.030, 0.060, 10)
        quadro("nonna_foto", "mare", -0.72, P1 + 0.68, 0.17, T("legno"), 0.24, 0.012, 0.012)
    with qui(XL, CAM, 90):
        quadro("nonna_foto", "motore", 0.0, P1 + 1.55, 0.48, d=0.42, t=0)
        box(T("legno"), -0.46, 0.46, P1 + 1.02, P1 + 1.045, 0.42, 0.62)       # mensola coi trofei del calcio
        for x, h in ((-0.30, 0.20), (-0.10, 0.27), (0.12, 0.17)):
            z = P1 + 1.045
            box(T("legno_scuro"), x - 0.035, x + 0.035, z, z + 0.04, 0.48, 0.55)
            lathe(L("ottone"), x, 0.515, z + 0.04, [(0.0, 0.028), (0.03, 0.010), (h * 0.45, 0.010), (h * 0.60, 0.034), (h, 0.045), (h, 0.036)], seg=9)
        ball(T("bianco"), 0.33, P1 + 1.155, 0.52, 0.11, 12)
        for k in range(6):
            a = math.pi * k / 3
            ball(T("nero"), 0.33 + 0.085 * math.cos(a), P1 + 1.155 + 0.05 * (-1) ** k, 0.52 + 0.085 * math.sin(a), 0.032, 6)
    with qui(0, N1, 0):                                                # cassettone con lo stereo, sul muro della nonna
        a, b, t = -3.55, -2.05, T("legno")
        box(t, a, b, P1 + 0.06, P1 + 0.72, 0.0, 0.42)
        box(T("legno_scuro"), a - 0.02, b + 0.02, P1 + 0.72, P1 + 0.745, 0.0, 0.45)
        box(T("nero"), a + 0.03, b - 0.03, P1, P1 + 0.06, 0.03, 0.38)
        for i in range(2):
            for q in range(3):
                x = a + 0.75 * i
                prism(T("legno_chiaro"), rett(x + 0.03, x + 0.72, P1 + 0.09 + 0.21 * q, P1 + 0.27 + 0.21 * q), 0.42, 0.432)
                ball(T("nero"), x + 0.375, P1 + 0.18 + 0.21 * q, 0.44, 0.014, 6)
        z = P1 + 0.745
        box(T("nero"), a + 0.42, a + 0.88, z, z + 0.24, 0.06, 0.34)
        for s in (-1, 1):
            x = a + 0.65 + s * 0.39
            box(T("ferro"), x - 0.13, x + 0.13, z, z + 0.36, 0.06, 0.30)
            for zz, w in ((0.13, 0.085), (0.27, 0.045)):
                tube(T("grigio"), (x, z + zz, 0.300), (x, z + zz, 0.308), w, w * 0.94, 12)
        for k in range(3):
            box(L("cromo"), a + 0.46, a + 0.84, z + 0.05 + 0.07 * k, z + 0.058 + 0.07 * k, 0.339, 0.345)
        for k in range(9):
            box(T(("rosso", "giallo", "blu", "bianco", "verde")[k % 5]), b - 0.36 + 0.032 * k, b - 0.334 + 0.032 * k, z, z + 0.15 + 0.01 * (k % 3), 0.05, 0.22)
        quadro("nonna_foto", "torino", (a + b) / 2 + 0.35, P1 + 1.72, 0.30, T("nero"), 0.0, 0.02)
        lathe(T("legno_chiaro"), a + 0.35, 0.02, P1 + 1.72, [(0.0, 0.0), (0.0, 0.001)], seg=4)
        with qui(a + 0.38, 0.0, 0):                                    # il tamburello della pizzica, appeso
            tube(T("legno_chiaro"), (0, P1 + 1.70, 0.01), (0, P1 + 1.70, 0.07), 0.17, 0.17, 18)
            tube(T("panna"), (0, P1 + 1.70, 0.068), (0, P1 + 1.70, 0.075), 0.158, 0.156, 18)
            for k in range(7):
                g = 2 * math.pi * k / 7
                ball(L("ottone"), 0.172 * math.cos(g), P1 + 1.70 + 0.172 * math.sin(g), 0.04, 0.020, 6)
    with qui(XR, 0, -90):                                              # la scrivania nella nicchia sopra la scala
        a, b, t = ST + 0.12, ST + 1.42, T("legno_chiaro")
        box(t, a, b, P1 + 0.71, P1 + 0.74, 0.02, 0.60)
        box(t, a, a + 0.03, P1, P1 + 0.71, 0.04, 0.58)
        box(t, b - 0.36, b, P1 + 0.10, P1 + 0.71, 0.04, 0.56)
        box(T("nero"), b - 0.34, b - 0.02, P1, P1 + 0.10, 0.06, 0.52)
        for q in range(3):
            prism(T("legno"), rett(b - 0.34, b - 0.02, P1 + 0.13 + 0.19 * q, P1 + 0.29 + 0.19 * q), 0.56, 0.572)
        z = P1 + 0.74
        box(T("panna"), a + 0.42, a + 0.80, z, z + 0.06, 0.10, 0.46)   # il computer del duemila
        box(T("panna"), a + 0.44, a + 0.78, z + 0.07, z + 0.38, 0.10, 0.42)
        box(T("buio"), a + 0.475, a + 0.745, z + 0.11, z + 0.34, 0.42, 0.426)
        box(T("carta"), a + 0.42, a + 0.82, z, z + 0.02, 0.46, 0.585)
        for k, c in enumerate(("rosso", "blu", "verde", "giallo", "granata")):
            box(T(c), a + 0.08 + 0.045 * k, a + 0.118 + 0.045 * k, z, z + 0.21 + 0.015 * (k % 3), 0.08, 0.26)
        ball(T("rosso"), b - 0.18, z + 0.13, 0.28, 0.135, 14)          # il casco
        box(T("nero"), b - 0.29, b - 0.07, z + 0.08, z + 0.17, 0.37, 0.415)
        box(t, a, b, P1 + 1.42, P1 + 1.445, 0.0, 0.22)
        for k in range(14):
            h = 0.17 + 0.03 * ((k * 5) % 4)
            box(T(("granata", "blu", "carta", "verde", "arancio", "nero")[(k * 7) % 6]), a + 0.10 + 0.045 * k, a + 0.140 + 0.045 * k, P1 + 1.445, P1 + 1.445 + h, 0.02, 0.17)
        vaso(b - 0.20, 0.11, P1 + 1.445, 0.16, 0.07, "terracotta", 8)
        quadro("nonna_figure", "giugno", (a + b) / 2, P1 + 1.13, 0.20, d=0.0, t=0)
    with qui(PX0, -3.62, -90):                                         # l'armadio, con un'anta che non chiude più e la giacca buona fuori
        t = T("legno_chiaro")
        a, b, h = -0.62, 0.62, P1 + 1.98
        for x in (a, b - 0.03):
            box(t, x, x + 0.03, P1, h, 0.012, 0.52)
        box(T("legno"), a + 0.03, b - 0.03, P1 + 0.06, h - 0.03, 0.012, 0.03)
        box(t, a, b, h - 0.03, h, 0.012, 0.54)
        box(t, a + 0.03, b - 0.03, P1, P1 + 0.08, 0.03, 0.50)
        box(T("legno"), 0.0, b - 0.03, P1 + 0.09, h - 0.04, 0.50, 0.52)
        prism(t, rett(0.06, b - 0.09, P1 + 0.16, h - 0.11), 0.52, 0.532)
        with qui(a + 0.02, 0.52, 62):                                  # l'anta aperta
            box(T("legno"), 0.0, 0.58, P1 + 0.09, h - 0.04, 0.0, 0.02)
        tube(L("cromo"), (a + 0.03, h - 0.18, 0.27), (0.02, h - 0.18, 0.27), 0.010, seg=5)
        for k, (c, z0) in enumerate((("azzurro", 0.78), ("ferro", 0.62), ("bianco", 0.80), ("cuoio", 0.70), ("blu", 0.66))):
            x = a + 0.09 + 0.10 * k
            wedge(T(c), x, x + 0.055, [(0.10, P1 + z0), (0.44, P1 + z0), (0.46, h - 0.36), (0.30, h - 0.22), (0.24, h - 0.22), (0.08, h - 0.36)])
        for k, c in enumerate(("granata", "carta", "verde")):
            box(T(c), a + 0.08, a + 0.42, P1 + 0.08 + 0.07 * k, P1 + 0.145 + 0.07 * k, 0.10, 0.42)
        ball(T("cuoio"), 0.34, h + 0.115, 0.26, 0.115, 10)             # un pallone vecchio in cima
    interni.sedia(XR - 1.02, ST + 0.72, -80, P1, T("legno"), T("blu"))
    x, d = -0.62, -1.02                                                # la valigia aperta per terra, sotto la finestra
    with qui(x, d, 8):
        for s, z0, z1 in ((0, 0.0, 0.17),):
            box(T("nero"), -0.36, 0.36, P1, P1 + 0.02, -0.25, 0.25)
            for a, b, e, f in ((-0.36, 0.36, -0.25, -0.235), (-0.36, 0.36, 0.235, 0.25), (-0.36, -0.345, -0.25, 0.25), (0.345, 0.36, -0.25, 0.25)):
                box(T("nero"), a, b, P1, P1 + 0.17, e, f)
        wedge(T("nero"), -0.36, 0.36, [(0.25, P1 + 0.15), (0.27, P1 + 0.15), (0.40, P1 + 0.60), (0.38, P1 + 0.61)])
        for a, b, e, f, h, c in ((-0.33, -0.02, -0.21, 0.20, 0.12, "azzurro"), (0.01, 0.32, -0.22, -0.02, 0.15, "ferro"), (0.02, 0.31, 0.01, 0.21, 0.10, "granata")):
            box(T(c), a, b, P1 + 0.02, P1 + h, e, f)
        box(T("bianco"), -0.28, -0.06, P1 + 0.12, P1 + 0.145, -0.16, 0.10)
    for s in (-1, 1):                                                  # scarpe da ginnastica ai piedi del letto
        with qui(-3.02 + s * 0.07, -1.45, 18 * s):
            wedge(T("bianco"), -0.045, 0.045, [(-0.13, P1), (0.14, P1), (0.14, P1 + 0.035), (0.03, P1 + 0.08), (-0.13, P1 + 0.09)])
    for x0, c in ((DX - 0.80, "panna"), (DX + 0.62, "panna")):         # tende del balcone
        for k in range(5):
            wedge(T(c), x0 + 0.036 * k, x0 + 0.036 * (k + 1), [(FI - 0.14 - 0.025 * (k % 2), P1 + 0.03), (FI - 0.128 - 0.025 * (k % 2), P1 + 0.03), (FI - 0.11 - 0.012 * (k % 2), P1 + 2.30), (FI - 0.122 - 0.012 * (k % 2), P1 + 2.30)])
    tube(T("legno_scuro"), (DX - 0.92, P1 + 2.32, FI - 0.12), (DX + 0.92, P1 + 2.32, FI - 0.12), 0.014, seg=6)
    distesa("nonna_figure", "tappeto", -2.45, P1 + 0.006, -2.55, 1.25, 0.76, 6)
    lume(-2.35, -2.45)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *q: box(CA, *q)
    l = lambda x0, x1: sorted((x0, x1))
    b(X0, DX - DW, -0.3, SOF, FI, 0.02)                                # facciata: il portone è aperto, le finestre fermano
    b(DX + DW, XM, -0.3, SOF, FI, 0.02)
    b(DX - DW, DX + DW, 2.70, SOF, FI, 0.02)
    b(X0, XM, SOF, P1, FI, 0.0)
    b(X0, DX - 0.58, P1, H, FI, 0.0)
    b(DX + 0.58, XM, P1, H, FI, 0.0)
    b(DX - 0.58, DX + 0.58, 6.55, H, FI, 0.0)
    b(X0 - 0.03, XL, -0.3, H, -D, FI)
    b(XR, XM, -0.3, H, -D, FI)
    b(X0, XM, -0.3, H, -D, DI)
    b(X0, XM, TET, H, -D, 0.0)
    b(X0, XM, H, H + 1.0, -0.28, 0.0)
    b(X0, XM, H, H + 1.0, -D, -D + 0.28)
    for x in (X0, XM - 0.28):
        b(x, x + 0.28, H, H + 1.0, -D, 0.0)
    b(DX - 1.15, DX + 1.15, -0.3, PAV, FI, 0.52)
    b(DX - 1.55, DX + 1.55, 4.18, P1, 0.0, 0.98)                       # balcone
    b(DX - 1.52, DX + 1.52, P1, 5.32, 0.88, 0.96)
    for s in (-1, 1):
        b(*l(DX + s * 1.52, DX + s * 1.44), P1, 5.32, 0.0, 0.92)
        b(*l(DX + s * (DW - 0.05), DX + s * (DW + 0.02)), PAV, 2.2, FI - 0.70, FI)      # ante del portone e del balcone
        b(*l(DX + s * 0.52, DX + s * 0.58), P1, 6.5, FI - 0.52, FI)
    b(XL, XR, -0.3, PAV, DI, FI)
    b(XL, VX - VW, PAV, SOF, M0, M1)
    b(VX + VW, PX0, PAV, SOF, M0, M1)
    b(VX - VW, VX + VW, VZ + 0.33, SOF, M0, M1)
    b(PX0, PX1, PAV, SOF, DI, AP)
    b(PX0, PX1, 2.42, SOF, AP, FI)
    for i in range(NG - 1):
        b(PX1, XR, PAV - 0.1, PAV + AL * (i + 1), SC0 - PE * (i + 1), SC0 - PE * i)
    b(XL, PX1, SOF - 0.08, P1, DI, FI)
    b(PX1, XR, SOF, P1, ST, FI)
    b(PX1, XR, SOF, P1, DI, SC1)
    b(PX0, PX1, P1, TET, SC1 - 0.03, ST)
    b(PX0, PX1, 6.5, TET, DI, SC1 - 0.03)
    b(PX0, XR, P1, TET, ST - 0.10, ST)
    b(XL, UX - UW, P1, TET, N0, N1)
    b(UX + UW, PX0, P1, TET, N0, N1)
    b(UX - UW, UX + UW, UZ, TET, N0, N1)
    b(UX - UW, UX - UW + 0.05, P1, UZ, N0 - 0.86, N0)
    b(XL, XL + 0.80, PAV, PAV + 0.26, CAM - 1.0, CAM + 1.0)            # camino
    b(XL, XL + 0.56, PAV + 0.26, SOF, CAM - 1.0, CAM + 1.0)
    b(XL, XL + 0.55, PAV, PAV + 0.30, CAM + 1.0, CAM + 1.42)
    b(XL, XL + 0.42, P1, TET, CAM - 0.50, CAM + 0.50)
    b(-2.61, -0.89, PAV, PAV + 0.76, -3.41, -2.49)                     # tavola, frigo e pila, cristalliera, televisore, poltrona
    b(PX0 - 0.60, PX0, PAV, PAV + 1.55, M1, M1 + 0.68)
    b(PX0 - 0.56, PX0, PAV, PAV + 0.90, M1 + 0.68, AP - 0.02)
    b(XL + 0.95, VX - 0.86, PAV, PAV + 2.0, M1, M1 + 0.48)
    b(-5.20, -4.36, PAV, PAV + 0.97, -1.20, -0.36)
    b(-5.00, -4.26, PAV, PAV + 0.95, -2.50, -1.76)
    b(XL + 0.15, -1.35, PAV, PAV + 2.0, DI, DI + 0.36)                 # dispensa
    b(XL, -4.45, PAV, PAV + 1.05, -7.30, M0)
    b(-4.00, -3.22, PAV, PAV + 0.50, -6.10, M0)
    b(-0.82, PX0, PAV, PAV + 0.58, DI, -7.90)
    b(-0.24, PX0, PAV, PAV + 0.50, -7.90, -7.30)
    b(-0.16, PX0, PAV, PAV + 0.70, -6.70, -6.08)
    b(XL, XL + 2.02, P1, P1 + 0.60, -7.39, -5.71)                      # letti, comodini, comò, armadio
    b(XL, XL + 0.40, P1, P1 + 0.60, -7.95, -5.17)
    b(-2.58, -1.32, P1, P1 + 0.92, DI, DI + 0.51)
    b(-4.37, -2.57, P1, P1 + 2.2, N0 - 0.60, N0)
    b(XL, XL + 2.02, P1, P1 + 0.60, -2.63, -1.67)
    b(XL, XL + 0.40, P1, P1 + 0.60, -1.55, -1.10)
    b(-3.57, -2.03, P1, P1 + 0.75, N1, N1 + 0.45)
    b(XR - 0.60, XR, P1, P1 + 0.75, ST + 0.12, ST + 1.42)
    b(PX0 - 0.50, PX0, P1, P1 + 0.75, -6.52, -5.58)                    # macchina da cucire, armadio di Uccio
    b(PX0 - 0.54, PX0, P1, P1 + 2.0, -4.24, -3.00)
    cx, aw = 3.70, 1.46                                                # corte: muri, arco e cancello chiuso
    b(XM, cx - aw, 0.0, 4.14, -0.50, 0.02)
    b(cx + aw, X1, 0.0, 4.14, -0.50, 0.02)
    b(cx - aw, cx + aw, 0.0, 3.0, -0.30, -0.20)
    b(cx - aw, cx + aw, 3.0, 4.14, -0.50, 0.0)
    b(X1 - 0.35, X1, 0.0, 3.62, -D, -0.45)
    b(XM, X1, 0.0, 3.62, -D, -D + 0.35)
    b(XM, X1, -0.3, 0.06, -D, 0.0)


# ---- costruzione -----------------------------------------------------------------------------------------------------------------
def cementine(n=256, lato=4, seme=12):
    """pavimento di cementine da 20 cm: stella a otto punte fra quadri, tre colori."""
    np = interni.np
    rng = np.random.default_rng(seme)
    k = n // lato
    y, x = np.mgrid[0:n, 0:n]
    u, v = (x % k + 0.5) / k * 2 - 1, (y % k + 0.5) / k * 2 - 1
    a, b = np.abs(u), np.abs(v)
    crema, ruggine, blu = np.array((0.76, 0.70, 0.57)), np.array((0.50, 0.24, 0.17)), np.array((0.26, 0.34, 0.38))
    t = np.ones((n, n, 3)) * crema
    stella = (np.maximum(a, b) < 0.46) | (a + b < 0.65)
    t[(a + b > 1.45)] = blu
    t[stella] = ruggine
    t[np.maximum(a, b) * 1.0 + np.minimum(a, b) * 0.4 < 0.30] = crema
    t[np.hypot(a, b) < 0.13] = blu
    t *= (1 + np.kron(rng.uniform(-0.06, 0.04, (lato, lato)), np.ones((k, k))))[..., None]
    t *= 1 + rng.normal(0, 0.022, (n, n, 1))
    t[(x % k == 0) | (y % k == 0)] *= 0.74
    return t


def texture():
    im = {PV: interni.immagine(PV, cementine())}
    im.update(scultura.pietre_texture("nonna_", 83, {CA: ("rumore", 256, 0.045, 0.0), CE: ("rumore", 128, 0.05, 0.0), RO: ("rumore", 128, 0.05, 0.0)}))
    return im


def arredi_fuori():
    vaso_, succ, foglia = kit.prop("planter_pot_clay", 260), kit.prop("potted_plant_04", 360), kit.prop("potted_plant_02", 380)
    botte, cassa, lampada = kit.prop("wine_barrel_01", 900), kit.prop("wooden_crate_01", 420), kit.prop("street_lamp_02", 320)
    kit.place(lampada, DX + 1.45, -0.5 - 0.36, 2.35)
    kit.place(foglia, DX - 1.38, -0.5 - 0.45, 0.0, scale=1.45)
    kit.place(vaso_, DX + 1.32, -0.5 - 0.42, 0.0, scale=1.7)
    kit.place(succ, DX + 1.32, -0.5 - 0.42, 0.34, scale=1.5)
    kit.place(succ, DX - 1.15, -1.08, P1, scale=1.6)
    kit.place(succ, DX + 1.15, -1.08, P1, rot=1.2, scale=1.6)
    kit.place(vaso_, DX - 0.80, -1.08, P1, scale=1.35)
    kit.place(botte, X1 - 0.85, -0.5 + 2.6, 0.06, rot=0.4, scale=1.05)
    kit.place(botte, X1 - 0.92, -0.5 + 3.55, 0.06, rot=1.8, scale=0.95)
    kit.place(cassa, X1 - 1.75, -0.5 + 2.8, 0.06, rot=0.25, scale=1.15)
    kit.place(cassa, X1 - 1.70, -0.5 + 2.8, 0.46, rot=-0.15, scale=1.10)


def main():
    kit.start()
    kit.set_origin(0.0, -0.5)                                          # la facciata sta 0,5 m davanti al punto del luogo: nei dati di `interno` z = -d - 0,5
    sol = scultura.collisioni_inizio()
    sol(False)
    interni.fogli(ID, "nonna_foto", "nonna_figure")
    for f in (casa, portone, finestre, corte, stanze, camino, tavola, cucina, ingresso, dispensa, camera_nonna, camera_uccio):
        f()
        print(f"  {f.__name__}: {sum(len(q) - 2 for _, ff in kit.parts.values() for q in ff)}")
    solo_urto(urti)
    ob = interni.costruisci(ID, texture())
    ob["lod1_min"] = 0.45
    ob["lod1_dentro"] = f"{XL - 0.05},{XR + 0.05},{DI - 0.05},{FI + 0.05},1.3"
    ob["lod1_fermi"] = ",".join((CA, CE, RO, PV, "intonaco_bianco"))
    if "bozza" not in sys.argv:
        occhi = [(x, d, z) for x in (-4.0, -3.2, -2.3, -0.9, -0.2) for d in (-0.8, -1.7, -2.4, -3.8, -4.7) for z in (1.2, 1.9, 2.4)]
        occhi += [(x, d, z) for x in (-4.0, -2.9, -1.9, -0.6) for d in (-6.0, -6.9, -7.8) for z in (1.2, 1.9, 2.5)]
        occhi += [(0.95, SC0 + 0.6 - k * 0.8, PAV + 1.7 + k * 0.549) for k in range(9)] + [(0.95, -1.0, 1.8), (0.95, -7.9, 6.0)]
        occhi += [(x, d, z) for x in (-4.6, -3.0, -1.9, -0.6, 0.0) for d in (-0.9, -1.6, -2.9, -3.9, -5.4, -6.5, -7.6) for z in (5.4, 6.1, 6.7)]
        occhi += [(x, d, z) for x in (0.7,) for d in (-0.9, -1.8) for z in (5.4, 6.1, 6.7)]
        occhi = [(x, -d - 0.5, z) for x, d, z in occhi]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli")
    arredi_fuori()
    kit.save()


if __name__ == "__main__":
    main()
