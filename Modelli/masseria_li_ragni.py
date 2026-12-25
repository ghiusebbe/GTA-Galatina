"""
Masseria Li Ragni, base di Ottavio Scrascia (inventata): masseria fortificata con la torre e la corte. Dentro si entra a piedi: salone dei matrimoni
dietro i tre archi, cantina e deposito nell'ala destra (comunica col salone) e, su per la scala della corte, lo studio di Scrascia.
Misure e idee: Tools/sorgenti/masseria_li_ragni/LEGGIMI.md.

    blender -b --python Tools/foto_interni.py -- masseria_li_ragni       (solo se cambiano le fotografie)
    python3 Tools/figure_interni.py masseria                             (solo se cambiano foto, mappa, cartelli)
    blender -b Modelli/masseria_li_ragni.blend --python Modelli/masseria_li_ragni.py [-- bozza]
    blender -b Modelli/masseria_li_ragni.blend --python Tools/blender_landmark.py -- esporta

x = destra per chi entra dal cancello, d = verso la strada (0 = punto del luogo, il fondo è negativo), z = da terra. Nei dati di `interno` z = -d.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interni  # noqa: E402
import kit  # noqa: E402
import nozze  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from interni import L, T, distesa, figura, linea, quadro, qui, rett  # noqa: E402
from kit import arc_pts, arch_band, box, half_disc, lathe, prism, tube, wedge  # noqa: E402
from nozze import calice, cupolina, lampadina  # noqa: E402

ID = "masseria_li_ragni"
W, DF, DB, FA = 12.6, 2.0, -19.5, -11.5                # mezza larghezza, filo del cancello, retro, facciata sulla corte
FI, BI = -12.0, -19.0                                  # facce interne del corpo padronale: davanti e in fondo
PAV, SOF, P1, TET = 0.06, 3.95, 4.30, 7.40             # pavimento, solaio, pavimento dello studio, soffitto dello studio
SX0, SX1 = -7.80, 12.0                                 # salone
TX0, TX1 = -12.0, -2.90                                # studio
AX0, AX1, AD0, AD1 = 7.70, 12.10, -11.40, 0.75         # cantina, nell'ala destra
ARCHI, AW, AZ = (-5.2, 0.0, 5.2), 1.22, 2.35           # gli archi del salone: centri, mezza luce, imposta
QX, QW = 9.80, 0.60                                    # il passaggio fra cantina e salone
PD0, PD1, PH = -6.90, -3.90, 2.35                      # la porta grande della cantina
DX, DW, DZ = -8.80, 0.62, 6.55                         # la porta dello studio, in cima alla scala
FX, FW, FZ0, FZ1 = -4.40, 0.60, 4.96, 6.70             # la sua finestra
AL, PE, NA, NB = (P1 - PAV) / 24, 0.28, 16, 8          # scala: alzata, pedata, alzate della prima e della seconda rampa
SAX, SAD0, SAD1 = -6.30, -8.25, -6.95                  # prima rampa: dove comincia, fianco sulla corte, fianco contro la torre
SBX0, SBX1 = -11.95, -10.65                            # seconda rampa e pianerottolo
BD, BX = -10.21, -7.90                                 # il ballatoio: orlo e capo

CA, VO, TU, PA, CO, ST = "mass_calce", "mass_volta", "mass_tufo", "mass_pavimento", "mass_cotto", "mass_studio"
kit.COLORS.update({CA: (0.92, 0.89, 0.82), VO: (0.87, 0.77, 0.58), TU: (0.72, 0.60, 0.42), PA: (0.80, 0.72, 0.58), CO: (0.60, 0.38, 0.27), ST: (0.47, 0.17, 0.15)})
kit.TILE.update({CA: 3.0, VO: 3.0, TU: 2.6, PA: 2.4, CO: 1.6, ST: 3.0})
scuro, oro = T("legno_scuro"), L("ottone")


def arco(cx, hw, z0, zi, su, n=10):
    return [(cx - hw, z0), (cx + hw, z0)] + arc_pts(cx, zi, hw, su, n=n)


def lume(mat, x, z, d, r=0.03):
    """lampadina: otto facce bastano."""
    v = [kit.P(x + a * r, z + b * r, d + c * r) for a, b, c in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1.2, 0), (0, -1.2, 0))]
    kit.add(mat, v, [f for i in range(4) for f in ([i, (i + 1) % 4, 4], [(i + 1) % 4, i, 5])])


def tornio(mat, x, z, giri, seg=14):
    """solido di rotazione sdraiato lungo d: giri = [(d, raggio)]."""
    v = [kit.P(x + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg), d) for d, r in giri for i in range(seg)]
    n = len(giri)
    f = [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(n - 1) for i in range(seg)]
    kit.add(mat, v, f + [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))])


# ---- fuori ----------------------------------------------------------------------------------------------------------------------
def aia():
    """il lastricato. Nelle collisioni sta sotto il terreno (vedi urti): se il gioco toccasse il modello prima della terra
    prenderebbe il cortile per un edificio, e chi deve comparire lì per una missione finirebbe fuori dalla masseria."""
    box("basolato", -W + 0.3, W - 0.3, -0.15, PAV, FA, DF + 2.4)


def cancello():
    """muro di cinta e portale carraio (luce 4,5 m: ci passa un'auto)."""
    aw, zi = 2.25, 2.55
    for s in (-1, 1):
        box("pietra", s * aw, s * W, 0.0, 3.55, DF - 0.75, DF)
        box("zoccolo", s * (aw - 0.04), s * (W + 0.06), 0.0, 1.05, DF - 0.80, DF + 0.08)
        box("pietra", s * (aw - 0.06), s * (W + 0.12), 3.55, 3.78, DF - 0.86, DF + 0.14)
        box("pietra", s * (aw + 0.05), s * (aw + 0.95), 0.0, 5.15, DF - 0.85, DF + 0.22)
        box("statua", s * (aw - 0.02), s * (aw + 1.04), 5.15, 5.38, DF - 0.90, DF + 0.30)
        lathe("statua", s * (aw + 0.50), DF - 0.30, 5.38, [(0.0, 0.24), (0.18, 0.28), (0.50, 0.22), (0.78, 0.05)], seg=8)
    parc = arc_pts(0.0, zi, aw, 1.55, n=14)
    for p0, p1 in zip(parc, parc[1:]):
        prism("pietra", [p0, p1, (p1[0], 5.15), (p0[0], 5.15)], DF - 0.75, DF)
    arch_band("statua", 0.0, zi, aw + 0.34, 1.89, 0.34, DF - 0.80, DF + 0.18, n=14)
    prism("statua", [(-0.22, zi + 1.48), (0.22, zi + 1.48), (0.32, zi + 2.02), (-0.32, zi + 2.02)], DF - 0.82, DF + 0.26)
    box("statua", -aw - 0.15, aw + 0.15, 5.15, 5.42, DF - 0.84, DF + 0.28)
    half_disc("pietra", 0.0, 5.42, 1.75, DF - 0.65, DF + 0.10, seg=12)
    arch_band("statua", 0.0, 5.42, 1.92, 1.92, 0.22, DF - 0.68, DF + 0.18, n=12)
    box("statua", -1.95, 1.95, 4.46, 5.04, DF, DF + 0.12)
    kit.inscription("MASSERIA LI RAGNI", -1.78, 1.78, 4.75, 0.24, DF + 0.135, "lettere")


def torre():
    x0, x1, d0, d1 = -12.6, -6.2, -6.5, 0.2
    prism("zoccolo", [(x0 - 0.45, 0.0), (x1 + 0.45, 0.0), (x1, 3.2), (x0, 3.2)], d0 - 0.45, d1 + 0.45)
    box("pietra", x0, x1, 3.2, 12.6, d0, d1)
    box("statua", x0 - 0.14, x1 + 0.14, 3.12, 3.44, d0 - 0.14, d1 + 0.14)
    box("pietra", x0 - 0.36, x1 + 0.36, 12.6, 13.65, d0 - 0.36, d1 + 0.36)
    box("statua", x0 - 0.42, x1 + 0.42, 13.65, 13.88, d0 - 0.42, d1 + 0.42)
    for mx in (-12.0, -10.8, -9.6, -8.4, -7.2):
        for md in (d1, d0 - 0.32):
            box("zoccolo", mx - 0.18, mx + 0.18, 11.85, 12.60, md, md + 0.32)
    for md in (-5.8, -4.4, -3.0, -1.6, -0.4):
        for mx in (x0 - 0.32, x1):
            box("zoccolo", mx, mx + 0.32, 11.85, 12.60, md - 0.18, md + 0.18)
    for z in (5.6, 9.2):
        box("pietra", -10.1, -8.7, z, z + 1.45, d1, d1 + 0.16)
        box("grata", -9.9, -8.9, z + 0.12, z + 1.32, d1 + 0.12, d1 + 0.18)
        box("pietra", x1, x1 + 0.16, z, z + 1.45, -3.9, -2.5)
        box("grata", x1 + 0.12, x1 + 0.18, z + 0.12, z + 1.32, -3.7, -2.7)


def corpo():
    """corpo padronale: muri coi vani veri, solaio, tramezzi."""
    IB = "intonaco_bianco"
    archi = [(arco(ax, AW, 0.0, AZ, AW, 12), None) for ax in ARCHI]
    passo = [(arco(QX, QW, 0.0, 1.85, 0.35, 8), None)]
    sopra = [(rett(DX - DW, DX + DW, P1, DZ), None), (rett(FX - FW, FX + FW, FZ0, FZ1), None)]
    scultura.solido(IB, rett(-W, W, -0.1, 7.8), archi + passo + sopra, FA - 0.40, FA)
    scultura.solido(CA, rett(SX0, SX1, -0.1, SOF), archi + passo, FI, FA - 0.40)
    scultura.solido(ST, rett(TX0, TX1, P1 - 0.02, TET + 0.02), sopra, FI, FA - 0.40)
    box(IB, -W, W, -0.1, 7.8, DB, BI - 0.1)
    for s in (-1, 1):
        box(IB, *sorted((s * W, s * 12.1)), -0.1, 7.8, BI - 0.1, FA - 0.40)
    box(IB, -W, W, 7.45, 7.8, DB, FA)
    box(CA, -12.1, 12.1, SOF, P1 - 0.02, BI - 0.1, FI + 0.1)            # solaio
    box(CA, SX0, SX1, -0.1, SOF, BI - 0.1, BI)                         # salone
    box(CA, SX1, 12.1, -0.1, SOF, BI, FI)
    box(CA, SX0 - 0.3, SX0, -0.1, SOF, BI - 0.1, FI)
    box(PA, SX0, SX1, -0.1, PAV, BI, FI)
    for ax, h in [(a, AW) for a in ARCHI] + [(QX, QW)]:
        box("pietra", ax - h, ax + h, -0.1, PAV + 0.004, FI - 0.03, FA + 0.02)
    box(ST, TX0, TX1, P1 - 0.02, TET + 0.02, BI - 0.1, BI)             # studio
    box(ST, -12.1, TX0, P1 - 0.02, TET + 0.02, BI, FI)
    box(ST, TX1, TX1 + 0.3, P1 - 0.02, TET + 0.02, BI - 0.1, FI)
    box(CO, TX0, TX1, P1 - 0.02, P1, BI, FI)
    box(CO, DX - DW, DX + DW, P1 - 0.02, P1, FI, FA)
    box(CA, TX0, TX1, TET, TET + 0.05, BI, FI)
    p, q = -W - 0.06, W + 0.06                                         # zoccolo, marcapiano, cornicione
    for a, b in ((p, -6.76), (-3.64, -1.56), (1.56, 3.64), (6.76, 7.2)):
        box("zoccolo", a, b, 0.0, 1.15, FA, FA + 0.08)
    for m, s, z0, z1 in (("zoccolo", 0.06, 0.0, 1.15), ("pietra", 0.08, 4.05, 4.30), ("pietra", 0.10, 7.45, 7.75), ("pietra", 0.22, 7.75, 8.05)):
        box(m, -W - s, W + s, z0, z1, DB - s, DB)
        for k in (-1, 1):
            box(m, *sorted((k * W, k * (W + s))), z0, z1, DB, FA)
    box("pietra", BX, W + 0.08, 4.05, 4.30, FA, FA + 0.14)
    box("pietra", -W - 0.10, W + 0.10, 7.45, 7.75, FA, FA + 0.22)
    box("pietra", -W - 0.22, W + 0.22, 7.75, 8.05, FA, FA + 0.38)
    box("pietra", -W, W, 7.8, 8.05, DB, FA)
    box(IB, -W, W, 8.05, 8.75, FA - 0.30, FA)
    box(IB, -W, W, 7.8, 8.75, DB, DB + 0.30)
    box("pietra", -W - 0.06, W + 0.06, 8.75, 8.88, FA - 0.36, FA + 0.06)


def ala():
    """l'ala bassa a destra: cantina con la volta a botte."""
    porta = [(rett(PD0, PD1, 0.0, PH), None)]
    di_lato = lambda a, z, x: kit.P(x, z, a)
    scultura.solido("pietra", rett(FA, 1.3, -0.1, 4.40), porta, 7.2, 7.6, di_lato)
    scultura.solido(TU, rett(FA, 1.3, -0.1, 4.30), porta, 7.6, AX0, di_lato)
    box("pietra", 12.2, W, -0.1, 4.40, FA, 1.3)
    box(TU, AX1, 12.2, -0.1, 4.30, FA, 1.3)
    box("pietra", 7.2, W, -0.1, 4.40, 0.85, 1.3)
    box(TU, AX0, AX1, -0.1, 4.30, AD1, 0.85)
    scultura.solido(TU, rett(AX0, AX1, -0.1, 4.30), [(arco(QX, QW, 0.0, 1.85, 0.35, 8), None)], FA, AD0)
    box("pietra", 7.2, W, 4.25, 4.40, FA, 1.3)
    box("statua", 7.10, W + 0.12, 4.40, 4.64, FA, 1.4)
    c, h = (AX0 + AX1) / 2, (AX1 - AX0) / 2
    a = arc_pts(c, 2.05, h, 1.85, n=14)
    for p, q in zip(a, a[1:]):
        prism(TU, [p, q, (q[0], 4.28), (p[0], 4.28)], AD0, AD1)
    for d in (-8.6, -3.0):                                             # sottarchi di pietra
        arch_band("pietra", c, 2.05, h, 1.85, 0.16, d - 0.22, d + 0.22, n=14)
        for s in (-1, 1):
            box("pietra", *sorted((c + s * h, c + s * (h - 0.16))), 0.0, 2.05, d - 0.22, d + 0.22)
            box("pietra", *sorted((c + s * h, c + s * (h - 0.20))), 1.97, 2.07, d - 0.26, d + 0.26)
    box("zoccolo", 7.15, 7.2, 0.0, 1.05, FA, PD0 - 0.3)
    box("zoccolo", 7.15, 7.2, 0.0, 1.05, PD1 + 0.3, 1.3)
    box("zoccolo", W, W + 0.06, 0.0, 1.05, FA, 1.35)
    for a, b in ((PD0 - 0.3, PD0), (PD1, PD1 + 0.3)):                  # mostra della porta grande
        box("pietra", 7.04, 7.22, 0.0, PH, a, b)
    box("pietra", 7.04, 7.22, PH, PH + 0.32, PD0 - 0.3, PD1 + 0.3)


def scala():
    """la scala della corte, in due rampe: lungo il fianco della torre, poi su al ballatoio dello studio."""
    m = PAV + NA * AL
    for i in range(NA - 1):
        box("pietra", SAX - PE * (i + 1), SAX - PE * i, 0.0, PAV + AL * (i + 1), SAD0, SAD1)
        box("statua", SAX - PE * (i + 1), SAX - PE * i + 0.03, PAV + AL * (i + 1) - 0.04, PAV + AL * (i + 1) + 0.002, SAD0, SAD1)
    x = SAX - PE * (NA - 1)
    box("pietra", SBX0, x, 0.0, m, SAD0, SAD1)
    for i in range(NB - 1):
        a = SAD0 - PE * i
        box("pietra", SBX0, SBX1, 0.0, m + AL * (i + 1), a - PE, a)
        box("statua", SBX0, SBX1, m + AL * (i + 1) - 0.04, m + AL * (i + 1) + 0.002, a - PE, a + 0.03)
    scultura.solido("pietra", rett(SBX0, BX, -0.1, P1 - 0.10), [(arco(-9.15, 0.80, 0.0, 1.55, 0.80, 8), -11.3)], FA, BD)
    box("statua", SBX0, BX + 0.06, P1 - 0.10, P1, FA, BD + 0.06)
    s, h = 0.18, 0.95                                                  # parapetti, alti 95 cm sul filo dei gradini
    prism("pietra", [(SAX, 0.0), (SAX, PAV + AL + h), (x, m + h), (SBX1, m + h), (SBX1, 0.0)], SAD0 - s, SAD0)
    prism("statua", [(SAX + 0.05, PAV + AL + h - 0.03), (SAX + 0.05, PAV + AL + h + 0.05), (x, m + h + 0.08), (SBX1, m + h + 0.08), (SBX1, m + h), (x, m + h)], SAD0 - s - 0.04, SAD0 + 0.03)
    wedge("pietra", SBX1, SBX1 + s, [(SAD0 - s, 0.0), (SAD0 - s, m + h + 0.10), (BD, P1 + h), (BD - s, P1 + h), (BD - s, 0.0)])
    wedge("statua", SBX1 - 0.04, SBX1 + s + 0.03, [(SAD0 - s, m + h + 0.10), (SAD0 - s, m + h + 0.18), (BD, P1 + h + 0.08), (BD - s, P1 + h + 0.08), (BD - s, P1 + h), (BD, P1 + h)])
    box("pietra", SBX1 + s, BX, P1, P1 + h, BD - s, BD)
    box("statua", SBX1 + s - 0.02, BX + 0.03, P1 + h, P1 + h + 0.08, BD - s - 0.03, BD + 0.04)
    box("pietra", BX - s, BX, P1, P1 + h, FA, BD - s)
    box("statua", BX - s - 0.03, BX + 0.03, P1 + h, P1 + h + 0.08, FA, BD - s)
    b, c = -W, -W + 0.65                                               # il muro di cinta a sinistra sale con la scala
    wedge("pietra", b, c, [(-6.5, 0.0), (-6.5, 3.62), (SAD0, m + h + 0.10), (BD, P1 + h), (FA, P1 + h), (FA, 0.0)])
    wedge("statua", b - 0.08, c + 0.07, [(-6.5, 3.62), (-6.5, 3.80), (SAD0, m + h + 0.28), (BD, P1 + h + 0.18), (FA, P1 + h + 0.18), (FA, P1 + h), (BD, P1 + h), (SAD0, m + h + 0.10)])


def facciata():
    """mostre, portoni aperti a libro, inferriate degli archi, finestre, porta dello studio."""
    for ax in ARCHI:
        for s in (-1, 1):
            box("pietra", *sorted((ax + s * AW, ax + s * 1.56)), 0.0, AZ, FA, FA + 0.24)
            for k, (a, b) in enumerate(((0.02, 0.07), (0.09, 0.14))):   # le ante, ripiegate contro la spalla
                x0, x1 = sorted((ax + s * (AW + a), ax + s * (AW + b)))
                box("legno", x0, x1, PAV + 0.02, AZ - 0.05, FI - 0.62, FI - 0.01)
                for z in (0.45, 1.35, 2.05):
                    box(T("ferro"), x0 - 0.004, x1 + 0.004, z, z + 0.05, FI - 0.60, FI - 0.03)
        arch_band("pietra", ax, AZ, 1.56, 1.56, 0.34, FA, FA + 0.26, n=12)
        f, d = T("ferro"), FA - 0.22                                   # la rosta di ferro
        box(f, ax - AW, ax + AW, AZ - 0.03, AZ + 0.03, d - 0.03, d + 0.03)
        for k in range(1, 6):
            t = math.pi * k / 6
            tube(f, (ax + 0.30 * math.cos(t), AZ + 0.30 * math.sin(t), d), (ax + 1.21 * math.cos(t), AZ + 1.21 * math.sin(t), d), 0.014, seg=4)
        linea(f, [(p, z, d) for p, z in arc_pts(ax, AZ, 0.30, 0.30, n=6)], 0.014, 4)
    for wx in (0.0, 4.4, 8.8):
        box("pietra", wx - 0.80, wx + 0.80, 4.85, 6.75, FA, FA + 0.16)
        for s in (-1, 1):
            box("persiana", *sorted((wx + s * 0.03, wx + s * 0.60)), 4.90, 6.70, FA + 0.14, FA + 0.20)
    scultura.solido("pietra", rett(FX - 0.80, FX + 0.80, 4.85, 6.75), [(rett(FX - FW, FX + FW, FZ0, FZ1), None)], FA, FA + 0.16)
    for wx in (FX, 0.0, 4.4, 8.8):
        box("pietra", wx - 0.94, wx + 0.94, 4.70, 4.86, FA, FA + 0.32)
    for wx in (DX, FX, 0.0, 4.4, 8.8):
        box("pietra", wx - 0.94, wx + 0.94, 6.75, 6.94, FA, FA + 0.34)
    for s in (-1, 1):
        box("pietra", *sorted((DX + s * DW, DX + s * 0.80)), P1, 6.75, FA, FA + 0.16)
        for wx, z0, z1, h in ((DX, P1 + 0.04, DZ - 0.02, DW), (FX, 4.98, 6.68, 0.57)):      # persiane spalancate
            box("persiana", *sorted((wx + s * 0.82, wx + s * (0.82 + h))), z0, z1, FA + 0.03, FA + 0.09)
    box("pietra", DX - DW, DX + DW, DZ, 6.75, FA, FA + 0.16)
    interni.finestra_vetri(FX, FW, FZ0, FZ1, FA - 0.25, scuro)
    interni.anta_vetri(DX - DW + 0.02, FI - 0.01, DW - 0.04, P1 + 0.02, DZ - 0.02, 96, 1, scuro)
    interni.anta_vetri(DX + DW - 0.02, FI - 0.01, DW - 0.04, P1 + 0.02, DZ - 0.02, -96, -1, scuro)
    for a, b in ((PD0 - 1.5, PD0 - 0.02), (PD1 + 0.02, PD1 + 1.5)):    # le ante della cantina, aperte contro il muro
        box("legno", 6.95, 7.02, PAV + 0.02, PH - 0.03, a, b)
        for z in (0.40, 1.20, 2.0):
            box("legno", 6.91, 6.95, z, z + 0.12, a + 0.04, b - 0.04)
    for i in range(3):                                                 # la legna sotto il ballatoio
        for j in range(5 - i):
            x, z = -9.15 - 0.30 * (4 - i) / 2 + 0.30 * j, PAV + 0.15 + 0.26 * i
            tube(T("legno"), (x, z, -11.25), (x, z, -10.45), 0.14, seg=7)
            kit.disc(T("legno_chiaro"), x, z, 0.115, -10.46, -10.44, 7)


# ---- salone dei matrimoni ---------------------------------------------------------------------------------------------------------
CAMPATE = (-7.8, -2.6, 2.6, 7.8, 12.0)
ZI = 2.20


def volte():
    for x0, x1 in zip(CAMPATE, CAMPATE[1:]):
        scultura.volta_stella(VO, x0, x1, BI, FI, ZI, SOF, H=1.65, h=1.50)
    s0, b = 1.65 * 0.095, (FI - BI) / 2                                # sottarchi fra una campata e l'altra, sulla curva della volta
    curva = [(0.90 * math.cos(math.pi * i / 12), 0) for i in range(13)]
    curva = [(1.0, ZI + s0 * 0.4)] + [(u, ZI + s0 + (1.50 - s0) * math.sqrt(max(0.0, 1 - (u / 0.90) ** 2))) for u, _ in curva] + [(-1.0, ZI + s0 * 0.4)]
    m = (BI + FI) / 2
    for x in CAMPATE[1:-1]:
        for (u, z), (v, w) in zip(curva, curva[1:]):
            wedge("pietra", x - 0.20, x + 0.20, [(m + b * u, z - 0.12), (m + b * u, z + 0.03), (m + b * v, w + 0.03), (m + b * v, w - 0.12)])
        for d0, d1 in ((BI, BI + 0.26), (FI - 0.26, FI)):
            box("pietra", x - 0.24, x + 0.24, 0.0, ZI, d0, d1)
            box("pietra", x - 0.30, x + 0.30, ZI - 0.06, ZI + 0.08, d0 - (0 if d0 == BI else 0.05), d1 + (0.05 if d0 == BI else 0))
            box("pietra", x - 0.29, x + 0.29, 0.0, 0.26, d0 - (0 if d0 == BI else 0.04), d1 + (0.04 if d0 == BI else 0))
            box("pietra", x - 0.27, x + 0.27, ZI - 0.13, ZI - 0.09, d0 - (0 if d0 == BI else 0.02), d1 + (0.02 if d0 == BI else 0))
            f0, f1 = (d1, d1 + 0.022) if d0 == BI else (d0 - 0.022, d0)     # lo specchio incorniciato sulla faccia del pilastro
            for a, c, e, g in ((-0.17, 0.17, 0.40, 0.43), (-0.17, 0.17, 1.95, 1.98), (-0.17, -0.14, 0.43, 1.95), (0.14, 0.17, 0.43, 1.95)):
                box("pietra", x + a, x + c, e, g, f0, f1)
    muro = lambda u: ZI + s0 + (1.50 - s0) * math.sqrt(max(0.0, 1 - (u / 0.90) ** 2))
    vela = lambda u, v: ZI + 1.65 * (1 - (u * u + v * v) / 2)
    us = [-0.90 * math.cos(math.pi * i / 12) for i in range(13)]
    for x0, x1 in zip(CAMPATE, CAMPATE[1:]):
        c, a = (x0 + x1) / 2, (x1 - x0) / 2
        for g in range(4):                                             # le costole che disegnano la stella
            p = []
            for u in us:
                v = 0.40 + 0.60 * abs(u) / 0.90
                q, w = ((u, -v), (v, u), (-u, v), (-v, -u))[g]
                p.append((c + a * q, vela(u, v) - 0.006, m + b * w))
            linea("pietra", p, 0.028, 4)
        for d in (BI + 0.012, FI - 0.012):                             # l'arco sul muro sotto ogni spicchio
            linea("pietra", [(c + a * u, muro(u) - 0.02, d) for u in us], 0.040, 4)
        z = 3.85                                                       # il rosone in chiave
        lathe("statua", c, m, z - 0.17, [(0.0, 0.050), (0.025, 0.085), (0.050, 0.090), (0.060, 0.070), (0.100, 0.11)], seg=16)
        lathe("pietra", c, m, z - 0.055, [(0.0, 0.40), (0.018, 0.43), (0.036, 0.43), (0.06, 0.46)], seg=24)
        for i in range(8):
            t = math.pi * i / 4
            nozze.foglia((c + 0.07 * math.cos(t), z - 0.085, m + 0.07 * math.sin(t)), (math.cos(t), 0.04, math.sin(t)), 0.29, 0.19, "statua")
    for x, s in ((SX0 + 0.012, 1), (SX1 - 0.012, -1)):
        linea("pietra", [(x, muro(u) - 0.02, m + b * u) for u in us], 0.040, 4)


def zoccolatura():
    """mezzo muro di pietra col suo cordone, e il battiscopa: il muro bianco comincia sopra."""
    def tratto(x0, x1, d0, d1, nx, nd):
        for z0, z1, s in ((0.0, 0.88, 0.020), (0.0, 0.16, 0.040), (0.88, 0.93, 0.045), (0.93, 0.955, 0.028)):
            box("pietra", x0 - (s if nx < 0 else 0), x1 + (s if nx > 0 else 0), z0, z1, d0 - (s if nd < 0 else 0), d1 + (s if nd > 0 else 0))
    for x0, x1 in ((-7.8, -2.84), (2.84, 7.56), (8.04, 12.0)):
        tratto(x0, x1, BI, BI, 0, 1)
    for x0, x1 in ((-7.8, -6.58), (-3.82, -2.84), (-2.36, -1.38), (1.38, 2.36), (2.84, 3.82), (6.58, 7.56), (8.04, QX - QW - 0.03), (QX + QW + 0.03, 12.0)):
        tratto(x0, x1, FI, FI, 0, -1)
    for x, d0, d1, s in ((SX0, BI, -14.64, 1), (SX0, -13.36, FI, 1), (SX1, BI, FI, -1)):
        tratto(x, x, d0, d1, s, 0)
    for a, b, c, e in ((SX0 + 0.42, SX1 - 0.42, BI + 0.42, BI + 0.50), (SX0 + 0.42, SX1 - 0.42, FI - 0.78, FI - 0.70), (SX0 + 0.42, SX0 + 0.50, BI + 0.50, FI - 0.78), (SX1 - 0.50, SX1 - 0.42, BI + 0.50, FI - 0.78)):
        box(T("terracotta"), a, b, PAV, PAV + 0.005, c, e)             # la fascia rossa nel pavimento


def tavola(x, d, nome, colori, seme, posti=6, gira=0.0):
    """tavolo tondo apparecchiato per sei, col nome in salentino come sul cartello all'ingresso."""
    z = PAV + 0.76
    nozze.tovaglia_tonda(x, d, PAV + 0.008, z - 0.006, 0.735, T("bianco"), seme=seme)
    nozze.coprimacchia(x, d, z - 0.004, 0.735, 0.80, T("panna"), T("granata"), gira)
    z += 0.002
    for i in range(posti):
        a = gira + 2 * math.pi * i / posti
        with qui(x + 1.06 * math.cos(a), d + 1.06 * math.sin(a), -90 - math.degrees(a)):
            nozze.sedia(0.0, 0.0, 0, PAV)
            with qui(0.0, 0.52, 0):
                nozze.posto(z, "rosa" if (i + seme) % 3 else None)
    lathe(L("rame"), x, d, z, [(0.0, 0.075), (0.012, 0.070), (0.030, 0.030), (0.050, 0.085), (0.095, 0.120), (0.105, 0.125)], seg=16)
    nozze.mazzo(x, z + 0.09, d, 0.165, colori, seme)
    for i in range(3):
        a = gira + 0.25 + 2 * math.pi * i / 3
        nozze.candela(x + 0.245 * math.cos(a), d + 0.245 * math.sin(a), z, 0.07 + 0.03 * i)
    for i, (v, h) in enumerate((("verde_vetro", 0.31), ("azzurro", 0.28))):
        a = gira + 3.35 + 2.1 * i
        interni.bottiglia(x + 0.285 * math.cos(a), d + 0.285 * math.sin(a), z, v, h)
    a = math.pi / 2 - 0.35 * (1 if x > 0 else -1)
    nozze.segnatavolo("mass_sala", nome, x + 0.300 * math.cos(a), d + 0.300 * math.sin(a), z, 18 if x > 0 else -18)


LUCI = ("giallo", "rosso", "verde", "blu")


def luminaria(x, d, raggi, zi, passo=0.24, seme=0):
    """arco di luminarie: legno bianco e lampadine."""
    for k, r in enumerate(raggi):
        n = 14
        arch_band(T("bianco"), x, zi, r + 0.025, r + 0.025, 0.05, d, d + 0.025, n=n)
        q = int(math.pi * r / passo)
        for i in range(q + 1):
            t = math.pi * i / q
            cupolina(T(("lampada", "rosso", "verde", "blu")[(k + seme) % 4] if i % 2 else "lampada"), x + r * math.cos(t), zi + r * math.sin(t), d + 0.024, 0.036)
    a, b = raggi[0], raggi[-1]
    for t in range(1, 12):
        c, s = math.cos(math.pi * t / 12), math.sin(math.pi * t / 12)
        tube(T("bianco"), (x + a * c, zi + a * s, d + 0.012), (x + b * c, zi + b * s, d + 0.012), 0.012, seg=4)
    for s in (-1, 1):
        for r in raggi:
            box(T("bianco"), *sorted((x + s * (r - 0.022), x + s * (r + 0.022))), PAV, zi, d, d + 0.025)
        for j in range(5):
            z = PAV + 0.12 + (zi - PAV - 0.15) * j / 4
            box(T("bianco"), *sorted((x + s * a, x + s * b)), z - 0.018, z + 0.018, d + 0.002, d + 0.023)
            for r in raggi:
                cupolina(T(LUCI[(j + int(r * 10)) % 4]), x + s * r, z, d + 0.024, 0.036)


def ruota(x, z, d, alto, r=0.62):
    """lampadario: una ruota di traino col giro di lampadine."""
    f = T("legno_scuro")
    punti = [(x + r * math.cos(2 * math.pi * i / 12), z, d + r * math.sin(2 * math.pi * i / 12)) for i in range(13)]
    linea(f, punti, 0.032, 5)
    linea(T("ferro"), [(x + (p[0] - x) * 1.055, z, d + (p[2] - d) * 1.055) for p in punti], 0.012, 4)      # il cerchione
    for i in range(6):
        p = punti[2 * i]
        tube(f, (x, z, d), p, 0.018, seg=4)
        lathe(T("ferro"), p[0], p[2], z + 0.02, [(0.0, 0.034), (0.012, 0.062), (0.018, 0.060), (0.020, 0.030)], seg=8)      # piattello, finta candela, fiamma
        lathe(T("panna"), p[0], p[2], z + 0.036, [(0.0, 0.022), (0.075, 0.021)], seg=7)
        lathe(T("lampada"), p[0], p[2], z + 0.111, [(0.0, 0.012), (0.022, 0.024), (0.050, 0.018), (0.082, 0.004)], seg=7)
        if i % 2 == 0:
            tube(T("ferro"), p, (x, z + 0.55, d), 0.006, seg=3)
    lathe(f, x, d, z - 0.07, [(0.0, 0.05), (0.07, 0.09), (0.15, 0.05)], seg=8)
    if alto > z + 0.56:
        tube(T("ferro"), (x, z + 0.55, d), (x, alto, d), 0.010, seg=4)


def tenda(mat, x0, x1, z0, z1, d, passo=0.16, fondo=0.07):
    """drappo a pieghe contro il muro."""
    n = max(2, 2 * int((x1 - x0) / passo))
    v = [kit.P(x0 + (x1 - x0) * i / n, z, d + (fondo if i % 2 else 0.012)) for i in range(n + 1) for z in (z0, z1)]
    kit.add(mat, v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)])


def filo_di_luci(a, b, calo, n=9):
    punti = [tuple(p + (q - p) * i / n for p, q in zip(a, b)) for i in range(n + 1)]
    punti = [(x, z - calo * math.sin(math.pi * i / n), d) for i, (x, z, d) in enumerate(punti)]
    linea(T("ferro"), punti, 0.006, 3)
    for i, (x, z, d) in enumerate(punti[1:-1]):
        lampadina(x, z, d, 0.030, T(("lampada", "rosso", "lampada", "verde", "lampada", "blu", "lampada", "giallo")[i % 8]))


def piatto(nome, x, z, r):
    """piatto di ceramica dipinto, appeso al muro."""
    tornio(L("panna"), x, z, [(0.0, r * 0.55), (0.012, r * 0.62), (0.030, r), (0.036, r * 0.985)], 20)
    interni.sagoma("mass_sala", nome, arc_pts(x, z, r * 0.98, r * 0.98, 0, 2 * math.pi, 20)[:-1], x - r, x + r, z - r, z + r, 0.038)


def tamburello(nome, x, z, r, nastri):
    """tamburello col giro di sonagli e i nastri delle feste."""
    tornio(T("legno"), x, z, [(0.0, r), (0.055, r)], 20)
    for i in range(7):
        a = 0.3 + 2 * math.pi * i / 7
        for d in (0.018, 0.034):
            kit.disc(L("ottone"), x + r * 1.02 * math.cos(a), z + r * 1.02 * math.sin(a), 0.024, d, d + 0.004, 8)
    interni.sagoma("mass_sala", nome, arc_pts(x, z, r * 0.97, r * 0.97, 0, 2 * math.pi, 20)[:-1], x - r, x + r, z - r, z + r, 0.058)
    for i, c in enumerate(nastri):
        a, k = x - 0.05 + 0.045 * i, 0.34 + 0.07 * ((i * 2) % 3)
        q = z - r * 0.96
        prism(T(c), [(a, q + 0.03), (a + 0.030, q + 0.03), (a + 0.042, q - k * 0.5), (a + 0.026, q - k), (a + 0.010, q - k + 0.02), (a - 0.006, q - k), (a + 0.012, q - k * 0.5)][::-1], 0.030 + 0.010 * i, 0.036 + 0.010 * i)


def lanterna(x, d, verso, z=1.80):
    """lanterna di ferro battuto su un pilastro."""
    f = T("ferro")
    with qui(x, d, 0 if verso > 0 else 180):
        box(f, -0.035, 0.035, z - 0.14, z + 0.20, 0.0, 0.012)
        linea(f, [(0.0, z - 0.08, 0.01), (0.0, z - 0.02, 0.07), (0.0, z + 0.10, 0.10), (0.0, z + 0.22, 0.13), (0.0, z + 0.235, 0.19), (0.0, z + 0.20, 0.20)], 0.009, 5)
        lathe(f, 0.0, 0.20, z - 0.12, [(0.0, 0.020), (0.020, 0.062), (0.030, 0.062)], seg=6)
        lathe(T("lampada"), 0.0, 0.20, z - 0.09, [(0.0, 0.050), (0.18, 0.064)], seg=6)
        lathe(f, 0.0, 0.20, z + 0.09, [(0.0, 0.088), (0.012, 0.086), (0.070, 0.036), (0.082, 0.040), (0.115, 0.008)], seg=6)
        for i in range(6):
            a = math.pi * i / 3
            tube(f, (0.053 * math.cos(a), z - 0.09, 0.20 + 0.053 * math.sin(a)), (0.068 * math.cos(a), z + 0.09, 0.20 + 0.068 * math.sin(a)), 0.005, seg=4)


def capasone(x, d, h, r, seme):
    """il giarone di terracotta, coi rami d'olivo secchi."""
    lathe(T("terracotta"), x, d, PAV, [(0.0, r * 0.52), (h * 0.10, r * 0.70), (h * 0.42, r), (h * 0.66, r * 0.92), (h * 0.84, r * 0.52), (h * 0.90, r * 0.46), (h * 0.96, r * 0.56), (h, r * 0.54), (h, r * 0.44), (h * 0.90, r * 0.36)], seg=18)
    lathe(T("panna"), x, d, PAV + h * 0.60, [(0.0, r * 0.972), (h * 0.10, r * 0.888)], seg=18)
    for s in (-1, 1):
        linea(T("terracotta"), [(x + s * r * k, PAV + h * q, d) for k, q in ((0.50, 0.90), (0.80, 0.91), (0.98, 0.80), (0.92, 0.66))], 0.022, 6)
    g = interni.caso(seme)
    for i in range(7):
        a = 0.9 * i
        k, q = g.uniform(0.22, 0.42), g.uniform(0.55, 0.85)
        p = [(x + k * t * t * math.cos(a), PAV + h * 0.9 + q * t, d + k * t * t * math.sin(a)) for t in (0.0, 0.35, 0.7, 1.0)]
        linea(T("legno"), p, 0.006, 4)
        for j in range(9):
            t = 0.30 + 0.70 * j / 8
            c = (x + k * t * t * math.cos(a), PAV + h * 0.9 + q * t, d + k * t * t * math.sin(a))
            e = a + (1.2 if j % 2 else -1.2)
            nozze.foglia(c, (math.cos(e), 0.6, math.sin(e)), 0.105, 0.030, T("foglia" if (i + j) % 3 else "verde"))


def salone():
    zoccolatura()
    for x in (-5.2, 0.0, 5.2):
        ruota(x, 2.72, -15.5, 3.80)
    for x0, x1 in ((-7.6, -2.6), (-2.6, 2.6), (2.6, 7.8)):
        filo_di_luci((x0, 2.66, -13.6), (x1, 2.66, -13.6), 0.24, 13)
        if x0 != -2.6:
            filo_di_luci((x0, 2.62, BI + 0.12), (x1, 2.62, BI + 0.12), 0.18, 13)
    tavola(-2.75, -14.35, "tavolo_sule", ("bianco", "giallo", "crema", "arancio"), 1, gira=0.25)
    tavola(2.75, -14.35, "tavolo_mare", ("bianco", "azzurro", "rosa", "bianco"), 2, gira=0.1)
    tavola(-5.75, -16.75, "tavolo_ientu", ("bianco", "rosa", "crema"), 3, gira=0.5)
    tavola(5.45, -16.20, "tavolo_pizzica", ("rosso", "bianco", "granata", "rosa"), 4, gira=0.3)
    box(T("granata"), -0.58, 0.58, PAV, PAV + 0.010, -17.08, -12.12)   # la guida fino al tavolo degli sposi, coi petali
    for s in (-1, 1):
        box(oro, *sorted((s * 0.50, s * 0.53)), PAV + 0.010, PAV + 0.014, -17.06, -12.14)
    g = interni.caso(29)
    for i in range(70):
        a = g.uniform(0, 6.28)
        nozze.foglia((g.uniform(-0.75, 0.75), PAV + 0.014, g.uniform(-17.0, -12.3)), (math.cos(a), 0.12, math.sin(a)), 0.045, 0.036, T(("rosa", "bianco", "rosso")[i % 3]))
    for x in CAMPATE[1:-1]:
        lanterna(x, BI + 0.26, 1)
        lanterna(x, FI - 0.26, -1)
    capasone(-7.28, -12.52, 0.92, 0.32, 3)
    capasone(7.12, -12.50, 0.80, 0.29, 8)
    with qui(SX0, -14.0, 90):                                          # la porta della cucina, con l'oblò
        interni.porta_chiusa(0.0, 0.96, PAV, 2.16, T("panna"), T("grigio"))
        kit.disc(L("acciaio"), 0.0, 1.62, 0.17, 0.05, 0.075, 18)
        kit.disc(T("neon"), 0.0, 1.62, 0.13, 0.05, 0.080, 18)
        box(L("acciaio"), -0.42, 0.42, PAV + 0.03, PAV + 0.30, 0.04, 0.066)
        for nome, x, z, r in (("gallo", 1.12, 1.86, 0.22), ("fiore", 1.56, 1.60, 0.155), ("pesce", 1.02, 1.38, 0.150), ("fiore", 1.52, 2.02, 0.135), ("pesce", -1.12, 1.84, 0.165), ("fiore", -1.10, 1.40, 0.145)):
            piatto(nome, x, z, r)
        for nome, x, z, r, c in (("tamburo_sole", 2.55, 1.74, 0.21, ("rosso", "giallo", "bianco")), ("tamburo_ragno", 3.10, 2.02, 0.18, ("granata", "bianco")), ("tamburo_ragno", 3.62, 1.62, 0.24, ("rosso", "verde", "giallo")), ("tamburo_sole", 4.16, 1.98, 0.16, ("blu", "bianco"))):
            tamburello(nome, x, z, r, c)
    with qui(-5.55, BI, 0):                                            # il pannello di maioliche, nella sua cornice di pietra
        w, z0, z1 = 0.84, 1.17, 2.29
        interni.figura("mass_sala", "maioliche", -w, w, z0, z1, 0.030)
        for a, b, c, e in ((-w - 0.09, w + 0.09, z0 - 0.09, z0), (-w - 0.09, -w, z0, z1), (w, w + 0.09, z0, z1), (-w - 0.09, w + 0.09, z1, z1 + 0.07)):
            box("pietra", a, b, c, e, 0.0, 0.055)
        box("pietra", -w - 0.13, w + 0.13, z1 + 0.07, z1 + 0.11, 0.0, 0.095)
        box("pietra", -w - 0.12, w + 0.12, z0 - 0.13, z0 - 0.09, 0.0, 0.085)
    with qui(5.2, BI, 0):
        for nome, x, z, r in (("fiore", -0.62, 1.86, 0.17), ("gallo", 0.0, 1.96, 0.25), ("pesce", 0.62, 1.86, 0.17)):
            piatto(nome, x, z, r)
    with qui(-7.30, -18.55, 0):                                        # i pumi, sulla mensola nell'angolo
        box(T("legno_scuro"), -0.45, 0.42, 1.28, 1.32, -0.45, -0.17)
        for s in (-0.34, 0.31):
            wedge(T("legno_scuro"), s - 0.02, s + 0.02, [(-0.45, 1.06), (-0.45, 1.28), (-0.22, 1.28)])
        for i, c in enumerate(("verde", "giallo", "blu", "rosso")):
            x, k = -0.33 + 0.21 * i, (1.0, 1.22, 0.92, 1.12)[i]
            lathe(L(c), x, -0.31, 1.32, [(0.0, 0.052 * k), (0.014 * k, 0.050 * k), (0.030 * k, 0.020 * k), (0.050 * k, 0.026 * k), (0.090 * k, 0.062 * k), (0.135 * k, 0.064 * k), (0.185 * k, 0.040 * k), (0.225 * k, 0.018 * k), (0.255 * k, 0.004 * k)], seg=12)
            for j in range(6):
                a = math.pi * j / 3
                nozze.foglia((x + 0.030 * k * math.cos(a), 1.32 + 0.055 * k, -0.31 + 0.030 * k * math.sin(a)), (math.cos(a) * 0.55, 1.0, math.sin(a) * 0.55), 0.105 * k, 0.050 * k, L(c))


def candelabro(x, d, z):
    lathe(L("ottone"), x, d, z, [(0.0, 0.080), (0.010, 0.078), (0.024, 0.026), (0.060, 0.014), (0.110, 0.026), (0.130, 0.013), (0.250, 0.012), (0.268, 0.026), (0.285, 0.010), (0.36, 0.010)], seg=12)
    for k in (-2, -1, 0, 1, 2):
        a = 0.105 * k
        h = 0.36 - 0.035 * abs(k)
        if k:
            linea(L("ottone"), [(x + a * t, z + 0.27 - 0.045 * math.sin(math.pi * t) + (h - 0.27) * t ** 3, d) for t in (0.0, 0.25, 0.5, 0.75, 1.0)], 0.008, 5)
        lathe(L("ottone"), x + a, d, z + h, [(0.0, 0.010), (0.012, 0.028), (0.016, 0.026), (0.030, 0.015)], seg=8)
        lathe(T("bianco"), x + a, d, z + h + 0.016, [(0.0, 0.012), (0.17, 0.010), (0.174, 0.003)], seg=6)
        lathe(T("lampada"), x + a, d, z + h + 0.188, [(0.0, 0.003), (0.012, 0.009), (0.038, 0.001)], seg=5)


def sposi():
    """il tavolo degli sposi sotto l'arco di luminarie, e la torta."""
    prism(T("blu"), arco(0.0, 2.17, PAV, 1.42, 2.17, 20), BI, BI + 0.02)      # un telo blu notte, se no il legno bianco non si vede
    for i in range(26):                                                # con le stelle
        a, r = 2.39996 * i, 0.27 * math.sqrt(i + 0.6)
        lume(T("crema"), r * math.cos(a), 1.50 + r * math.sin(a), BI + 0.024, 0.017 if i % 3 else 0.028)
    luminaria(0.0, BI + 0.03, (1.62, 1.86, 2.10), 1.42)
    figura("mass_figure", "evviva", -1.45, 1.45, 2.02, 2.50, BI + 0.095)
    box(T("carta"), -1.45, 1.45, 2.02, 2.50, BI + 0.078, BI + 0.092)
    z = PAV + 0.77
    nozze.tovaglia_lunga(-1.52, 1.52, -17.95, -17.30, PAV + 0.008, z, T("bianco"))
    for i in range(4):
        x0 = -1.50 + 0.75 * i
        nozze.drappo(x0, x0 + 0.75, z - 0.012, -17.285, 0.25, T("panna"))
        nozze.festone((x0, z - 0.035, -17.235), (x0 + 0.75, z - 0.035, -17.235), 0.13)
    nozze.rosa((1.5, z - 0.035, -17.21), (0, 0, 1), 0.046, T("rosso"))
    giro = arc_pts(0.0, 0.42, 0.155, 0.155, 0, 2 * math.pi, 20)[:-1]   # le iniziali
    kit.disc(L("ottone"), 0.0, 0.42, 0.172, -17.262, -17.215, 20)
    interni.sagoma("mass_sala", "iniziali", giro, -0.155, 0.155, 0.265, 0.575, -17.212)
    box(T("granata"), -0.18, 0.18, z, z + 0.004, -17.95, -17.30)
    nozze.mazzo(0.0, z + 0.015, -17.46, 0.155, ("rosso", "bianco", "rosa", "bianco"), 6, foglie=16)
    for s in (-1, 1):
        nozze.sedia(s * 0.42, -18.42, 0, PAV, "ottone", 1.16)
        with qui(s * 0.44, -17.74, 0):
            nozze.posto(z, "crema", nastro="ottone")
        candelabro(s * 1.16, -17.62, z)
        nozze.mazzo(s * 0.84, z + 0.01, -17.44, 0.085, ("bianco", "rosa"), 8 + s, rose=4, foglie=9, olivo=3)
    x, d = -3.35, -18.15                                               # la torta: si taglia alle undici
    nozze.tovaglia_tonda(x, d, PAV + 0.008, PAV + 0.744, 0.485, T("bianco"), 10, 7)
    nozze.coprimacchia(x, d, PAV + 0.746, 0.485, 0.54, T("panna"), T("ottone"), 0.4)
    nozze.torta_nozze(x, d, PAV + 0.752)


def rinfresco():
    """il buffet: rosato in ghiaccio, coppe a piramide, pittule, rustici, frise, dolci, formaggio, uva e la cassetta delle buste."""
    z = PAV + 0.80
    x0, x1, d0, d1 = 3.08, 7.32, -18.88, -18.16
    nozze.tovaglia_lunga(x0, x1, d0, d1, PAV + 0.008, z, T("bianco"))
    p = (x1 - x0) / 5
    for i in range(5):
        nozze.drappo(x0 + p * i, x0 + p * (i + 1), z - 0.012, d1 + 0.012, 0.27, T("granata"))
    for i in range(6):
        with qui(0.0, d1 + 0.045, 0):
            nozze.rosa((x0 + p * i, z - 0.045, 0.0), (0, 0, 1), 0.048, T("bianco" if i % 2 else "rosa"))
            for s in (-1, 1):
                nozze.foglia((x0 + p * i, z - 0.05, -0.01), (s, -0.45, 0.3), 0.105, 0.042, T("foglia"), su=(0, 0, 1))
    nozze.secchiello(3.36, -18.52, z)
    for i in range(6):
        vino(3.64 + 0.10 * i, -18.74 + 0.03 * (i % 2), z)
    for i in range(10):
        nozze.coppa(3.66 + 0.105 * (i % 5), -18.44 + 0.110 * (i // 5), z, "rosa" if i not in (2, 8) else None)
    for j, n in enumerate((4, 3, 2, 1)):                               # la piramide di coppe
        for a in range(n):
            for b in range(n):
                nozze.coppa(4.64 + 0.095 * (a - (n - 1) / 2), -18.50 + 0.095 * (b - (n - 1) / 2), z + 0.130 * j, "rosa")
    nozze.pila_piatti(5.05, -18.70, z)
    for i in range(9):                                                 # tovaglioli
        with qui(5.03, -18.36, 4 * (i % 3 - 1)):
            box(T(("granata", "panna")[i % 2]), -0.075, 0.075, z + 0.006 * i, z + 0.006 * (i + 1), -0.075, 0.075)
    q = nozze.vassoio(5.42, -18.46, z, 0.19)
    nozze.pittule(5.42, -18.46, q, 0.15, 13)
    q = nozze.vassoio(5.88, -18.46, z, 0.19)
    for a, b in nozze.spirale(8, 0.140):
        nozze.rustico(5.88 + a, -18.46 + b, q)
    q = nozze.vassoio(6.34, -18.46, z, 0.19, T("legno"))
    for i, (a, b) in enumerate(nozze.spirale(5, 0.125)):
        nozze.frisa(6.34 + a, -18.46 + b, q, i)
    lathe(L("terracotta"), 6.78, -18.44, z, [(0.0, 0.075), (0.050, 0.140), (0.062, 0.148), (0.062, 0.138), (0.030, 0.10)], seg=16)      # la ciotola dei taralli
    for k, (n, h, r) in enumerate(((12, 0.036, 0.115), (8, 0.056, 0.080), (3, 0.076, 0.035))):
        for a, b in nozze.spirale(n, r):
            nozze.anello(6.78 + a, z + h, -18.44 + b, 0.019, 0.008, T("crosta"), 8, 4)
    for x, n in ((5.42, "pittule"), (5.88, "rustici"), (6.34, "frise"), (6.78, "taralli")):
        nozze.cartellino("mass_sala", "cibo_" + n, x, d1 - 0.025, z)
    piani = nozze.alzata(5.40, -18.72, z, ((0.135, 0.0), (0.105, 0.14), (0.070, 0.26)))
    for (r, n), h in zip(((0.105, 9), (0.072, 6), (0.035, 3)), piani):
        for i, (a, b) in enumerate(nozze.spirale(n, r)):
            lathe(T(("crosta", "bianco", "cioccolato")[(i + n) % 3]), 5.40 + a, -18.72 + b, h, [(0.0, 0.021), (0.010, 0.024), (0.022, 0.018), (0.028, 0.007)], seg=8)
    box(T("legno_chiaro"), 5.62, 6.06, z, z + 0.018, -18.875, -18.655)   # il tagliere
    nozze.formaggio(5.76, -18.785, z + 0.018, 0.085, 0.075, 70)
    for i in range(6):
        a = 5.94 + 0.014 * i                                          # il salame a fette
        tube(T("granata"), (a, z + 0.050, -18.76), (a + 0.008, z + 0.047, -18.755), 0.032, seg=10)
    nozze.uva(6.34, -18.74, z)
    nozze.uva(6.56, -18.70, z, "verde")
    for i, (a, b, h) in enumerate(((6.22, -18.70, 0.0), (6.45, -18.68, 0.0), (6.45, -18.79, 0.0), (6.43, -18.74, 0.052))):      # arance
        kit.ball(T("arancio"), a, z + 0.036 + h, b, 0.036, 9)
    box(T("bianco"), 6.86, 7.24, z, z + 0.28, -18.82, -18.54)          # la cassetta delle buste, a casetta
    prism(T("rosso"), [(6.83, z + 0.28), (7.27, z + 0.28), (7.05, z + 0.42)], -18.84, -18.52)
    prism(T("bianco"), [(6.90, z + 0.285), (7.20, z + 0.285), (7.05, z + 0.382)], -18.52, -18.514)
    for y in (0.07, 0.19):
        for s in (-1, 1):
            nozze.foglia((7.05, z + y, -18.536), (s, 0.25, 0), 0.09, 0.04, T("foglia"), su=(0, 0, 1))
        nozze.rosa((7.05, z + y, -18.530), (0, 0, 1), 0.030, T("rosa"))
    box(T("nero"), 6.96, 7.14, z + 0.322, z + 0.330, -18.513, -18.508)
    with qui(7.06, -18.50, 6):
        box(T("carta"), -0.07, 0.07, z + 0.285, z + 0.365, -0.006, -0.002)
    for i in range(4):
        with qui(7.10 + 0.012 * i, -18.36, 14 * i - 20):
            box(T("carta"), -0.085, 0.085, z + 0.004 * i, z + 0.004 * (i + 1), -0.055, 0.055)


def vino(x, d, z, tinta="rosa"):
    lathe(L(tinta), x, d, z, [(0.0, 0.037), (0.17, 0.038), (0.22, 0.015), (0.29, 0.014)], seg=7)
    lathe(T("carta"), x, d, z + 0.05, [(0.0, 0.0395), (0.08, 0.0395)], seg=7)
    lathe(T("granata"), x, d, z + 0.255, [(0.0, 0.0155), (0.045, 0.0155)], seg=5)


def banda():
    """l'angolo della musica: tappeto, grancassa, casse, leggii."""
    x0, x1, d0, d1 = 8.35, 11.75, -18.80, -15.95
    box(T("granata"), x0, x1, PAV, PAV + 0.012, d0, d1)
    for a, b, c, e in ((x0 + 0.10, x1 - 0.10, d0 + 0.10, d0 + 0.18), (x0 + 0.10, x1 - 0.10, d1 - 0.18, d1 - 0.10), (x0 + 0.10, x0 + 0.18, d0 + 0.18, d1 - 0.18), (x1 - 0.18, x1 - 0.10, d0 + 0.18, d1 - 0.18)):
        box(T("ottone"), a, b, PAV + 0.012, PAV + 0.016, c, e)
    tenda(T("granata"), 8.20, 11.90, PAV + 0.02, 2.62, BI)
    box(oro, 8.12, 11.94, 2.62, 2.66, BI + 0.02, BI + 0.10)
    giro = arc_pts(10.05, 1.96, 0.40, 0.40, 0, 2 * math.pi, 20)[:-1]
    kit.disc(oro, 10.05, 1.96, 0.43, BI + 0.08, BI + 0.10, 20)
    interni.sagoma("mass_figure", "stemma", giro, 9.65, 10.45, 1.56, 2.36, BI + 0.104)
    gc = (10.05, PAV + 0.40, -18.10)
    tornio(T("granata"), gc[0], gc[1], [(gc[2] - 0.42, 0.36), (gc[2], 0.36)], 18)
    for d in (gc[2] - 0.43, gc[2] - 0.02):
        tornio(oro, gc[0], gc[1], [(d, 0.375), (d + 0.03, 0.375)], 18)
    giro = arc_pts(gc[0], gc[1], 0.355, 0.355, 0, 2 * math.pi, 20)[:-1]
    interni.sagoma("mass_figure", "grancassa", giro, gc[0] - 0.36, gc[0] + 0.36, gc[1] - 0.36, gc[1] + 0.36, gc[2] + 0.014)
    for x, z, d, r, h in ((9.80, 0.86, -18.36, 0.16, 0.20), (10.30, 0.86, -18.36, 0.17, 0.22), (10.82, 0.34, -18.30, 0.21, 0.36), (9.32, 0.62, -18.30, 0.18, 0.14)):
        lathe(T("granata"), x, d, z, [(0.0, r), (h, r)], seg=12)
        lathe(T("panna"), x, d, z + h - 0.004, [(0.0, r + 0.008), (0.012, r + 0.008)], seg=12)
        for k in range(3 if z < 0.7 else 0):
            a = 2.1 * k
            tube(L("cromo"), (x + r * math.cos(a), PAV, d + r * math.sin(a)), (x + r * math.cos(a) * 0.9, z + 0.1, d + r * math.sin(a) * 0.9), 0.010, seg=4)
    for x, z in ((9.15, 1.32), (10.98, 1.42)):
        tube(L("cromo"), (x, PAV, -18.45), (x, z, -18.45), 0.010, seg=4)
        lathe(oro, x, -18.45, z, [(0.0, 0.20), (0.018, 0.05)], seg=14)
    for x in (8.62, 11.48):                                            # le casse sull'asta
        tube(T("ferro"), (x, PAV, -16.35), (x, 1.62, -16.35), 0.018, seg=5)
        for a in (0, 2.1, 4.2):
            tube(T("ferro"), (x, PAV + 0.45, -16.35), (x + 0.32 * math.cos(a), PAV + 0.02, -16.35 + 0.32 * math.sin(a)), 0.010, seg=4)
        box(T("nero"), x - 0.17, x + 0.17, 1.60, 2.14, -16.52, -16.20)
        kit.disc(T("ferro"), x, 1.77, 0.125, -16.20, -16.192, 12)
        kit.disc(T("grigio"), x, 1.77, 0.05, -16.195, -16.186, 8)
        kit.disc(T("ferro"), x, 2.03, 0.055, -16.20, -16.192, 8)
    x, d = 10.45, -15.82                                               # il microfono
    lathe(T("ferro"), x, d, PAV, [(0.0, 0.13), (0.014, 0.12), (0.022, 0.018)], seg=14)
    tube(L("cromo"), (x, PAV + 0.02, d), (x, 1.46, d), 0.010, seg=6)
    tube(T("nero"), (x, 1.45, d), (x, 1.53, d - 0.10), 0.015, 0.018, seg=8)
    kit.ball(L("grigio"), x, 1.545, d - 0.118, 0.029, 9)
    linea(T("nero"), [(x, 1.44, d + 0.012), (x + 0.02, 0.75, d + 0.03), (x + 0.10, PAV + 0.012, d + 0.10), (x + 0.65, PAV + 0.010, d - 0.10), (11.45, PAV + 0.016, -16.20)], 0.006, 4)
    with qui(8.80, -18.28, 24):                                        # l'organetto sullo sgabello
        for a in range(4):
            tube(T("legno"), (0.15 * (1 if a < 2 else -1), PAV, 0.12 * (1 if a % 2 else -1)), (0.12 * (1 if a < 2 else -1), PAV + 0.46, 0.09 * (1 if a % 2 else -1)), 0.016, seg=6)
        box(T("paglia"), -0.17, 0.17, PAV + 0.45, PAV + 0.48, -0.14, 0.14)
        q = PAV + 0.48
        for s in (-1, 1):
            box(L("rosso"), *sorted((s * 0.105, s * 0.185)), q, q + 0.27, -0.085, 0.085)
            box(L("ottone"), *sorted((s * 0.118, s * 0.172)), q + 0.03, q + 0.24, 0.085, 0.089)
            for i in range(8):
                kit.disc(L("panna"), s * (0.132 + 0.026 * (i % 2)), q + 0.052 + 0.022 * i, 0.008, 0.088, 0.096, 6)
        for i in range(8):
            box(T("nero" if i % 2 else "granata"), -0.105 + 0.02625 * i, -0.105 + 0.02625 * (i + 1), q + (0.012 if i % 2 else 0.004), q + (0.255 if i % 2 else 0.266), -0.078 + (0.012 if i % 2 else 0), 0.078 - (0.012 if i % 2 else 0))
    for x in (9.25, 10.05, 10.85):                                     # leggii, con le parti
        d = -16.28
        tube(T("ferro"), (x, PAV, d), (x, 1.05, d), 0.009, seg=4)
        for a in (0.5, 2.6, 4.7):
            tube(T("ferro"), (x, PAV + 0.22, d), (x + 0.22 * math.cos(a), PAV + 0.02, d + 0.22 * math.sin(a)), 0.007, seg=3)
        wedge(T("ferro"), x - 0.22, x + 0.22, [(d - 0.10, 1.00), (d - 0.08, 1.00), (d + 0.08, 1.27), (d + 0.06, 1.27)])
        wedge(T("carta"), x - 0.19, x + 0.19, [(d - 0.108, 1.02), (d - 0.100, 1.02), (d + 0.045, 1.26), (d + 0.037, 1.26)])


# ---- cantina e deposito -----------------------------------------------------------------------------------------------------------
def botte(x, z, d0, lungo, r):
    """botte sdraiata, col fondo verso d crescente (la spina davanti)."""
    d1 = d0 + lungo
    p = [(d0, r * 0.82), (d0 + lungo * 0.25, r * 0.96), (d0 + lungo * 0.5, r), (d0 + lungo * 0.75, r * 0.96), (d1, r * 0.82)]
    tornio(T("legno"), x, z, p, 16)
    tornio(T("legno_scuro"), x, z, [(d1 - 0.02, r * 0.70), (d1 + 0.004, r * 0.70)], 16)
    for t, k in ((0.06, 0.855), (0.27, 0.975), (0.70, 0.98), (0.91, 0.865)):
        tornio(T("ferro"), x, z, [(d0 + lungo * t, r * k), (d0 + lungo * t + 0.045, r * (k + (0.01 if t < 0.5 else -0.01)))], 16)
    box(T("legno_scuro"), x - r * 0.68, x + r * 0.68, z - 0.05, z + 0.05, d1, d1 + 0.02)
    tube(oro, (x, z - r * 0.48, d1), (x, z - r * 0.48, d1 + 0.13), 0.016, seg=6)
    tube(oro, (x, z - r * 0.48 - 0.03, d1 + 0.11), (x, z - r * 0.48 + 0.07, d1 + 0.11), 0.010, seg=5)


def cantina():
    for i, x in enumerate((8.52, 9.90, 11.28)):                        # tre botti grandi contro il muro della strada
        with qui(x, 0.70, 180):
            for q in (0.22, 1.02):
                box(T("legno_scuro"), -0.58, 0.58, PAV, PAV + 0.16, q, q + 0.14)
                for s in (-1, 1):
                    prism(T("legno_scuro"), [(s * 0.58, PAV + 0.16), (s * 0.26, PAV + 0.16), (s * 0.58, PAV + 0.42)], q, q + 0.14)
            botte(0.0, PAV + 0.77, 0.06, 1.34, 0.64)
            if i == 1:
                figura("mass_figure", "stemma", -0.24, 0.24, PAV + 0.86, PAV + 1.34, 1.43)
    with qui(AX1, -4.95, -90):                                         # lo scaffale delle bottiglie, di fronte alla porta
        for x in (-1.45, -0.48, 0.48, 1.45):
            box(scuro, x - 0.03, x + 0.03, PAV, 2.02, 0.02, 0.40)
        for z in (0.18, 0.62, 1.06, 1.50, 1.96):
            box(scuro, -1.48, 1.48, z - 0.025, z, 0.02, 0.40)
        r = interni.caso(5)
        for j, z in enumerate((0.18, 0.62, 1.06, 1.50)):
            for i in range(18):
                x = -1.36 + 0.160 * i
                if min(abs(x - q) for q in (-0.48, 0.48)) < 0.07 or r.random() < 0.10:
                    continue
                if j < 2:                                              # sdraiate: si vede il collo
                    for k in range(2):
                        zz = z + 0.045 + 0.085 * k
                        tornio(L("verde_vetro"), x + 0.04 * k, zz, [(0.06, 0.038), (0.26, 0.038), (0.32, 0.015), (0.385, 0.015)], 6)
                        tornio(T("granata"), x + 0.04 * k, zz, [(0.375, 0.018), (0.392, 0.018)], 5)
                else:
                    vino(x, 0.26, z, "rosa" if j == 2 else "verde_vetro")
        figura("mass_foto", "etichetta", -0.17, 0.17, 1.99, 2.40, 0.13)
        box(T("carta"), -0.17, 0.17, 1.99, 2.40, 0.10, 0.128)
    for x, d, k in ((8.02, -0.98, 1.0), (8.00, -1.52, 0.92), (8.44, -1.26, 0.84), (8.03, -2.02, 1.0)):      # damigiane
        lathe(T("paglia"), x, d, PAV, [(0.0, 0.17 * k), (0.06, 0.21 * k), (0.28 * k, 0.225 * k), (0.40 * k, 0.17 * k)], seg=10)
        lathe(L("verde_vetro"), x, d, PAV + 0.40 * k, [(0.0, 0.165 * k), (0.08, 0.06), (0.16, 0.042), (0.18, 0.050)], seg=10)
    x, d = 11.15, -2.20                                                # la macina del vecchio frantoio
    lathe(T("pietra"), x, d, PAV, [(0.0, 0.80), (0.46, 0.80), (0.46, 0.70), (0.40, 0.62), (0.40, 0.10), (0.42, 0.08)], seg=18)
    with qui(x - 0.02, d - 0.20, 12):
        tornio(T("marmo"), 0.10, PAV + 0.92, [(0.06, 0.50), (0.09, 0.53), (0.30, 0.53), (0.33, 0.50)], 18)
        tornio(scuro, 0.10, PAV + 0.92, [(0.03, 0.09), (0.40, 0.09)], 8)
    tube(scuro, (x, PAV + 0.40, d), (x, PAV + 1.60, d), 0.07, seg=7)
    tube(scuro, (x, PAV + 0.92, d), (x - 0.95, PAV + 1.05, d + 0.18), 0.045, seg=6)
    x, d = 8.35, -3.15                                                 # la botte in piedi per l'assaggio
    lathe(T("legno"), x, d, PAV, [(0.0, 0.26), (0.22, 0.31), (0.45, 0.325), (0.68, 0.31), (0.90, 0.26)], seg=14)
    for z in (0.08, 0.26, 0.62, 0.80):
        lathe(T("ferro"), x, d, PAV + z, [(0.0, 0.318 if 0.2 < z < 0.7 else 0.282), (0.04, 0.322 if 0.2 < z < 0.7 else 0.286)], seg=14)
    lathe(scuro, x, d, PAV + 0.90, [(0.0, 0.40), (0.04, 0.40)], seg=16)
    z = PAV + 0.94
    vino(x - 0.12, d - 0.10, z)
    calice(x + 0.06, d + 0.12, z, "rosa")
    calice(x + 0.20, d - 0.06, z)
    lathe(T("crema"), x - 0.16, d + 0.16, z, [(0.0, 0.08), (0.06, 0.08)], seg=10)
    for d in (-1.6, -5.4, -9.6):                                       # i piatti di ferro smaltato appesi alla volta
        tube(T("ferro"), (9.9, 3.88, d), (9.9, 3.02, d), 0.008, seg=4)
        lathe(T("verde"), 9.9, d, 2.92, [(0.0, 0.20), (0.02, 0.19), (0.10, 0.05), (0.13, 0.03)], seg=12)
        lume(T("lampada"), 9.9, 2.91, d, 0.055)


def deposito():
    with qui(AX0, -9.95, 90):                                          # le slot rientrate: tre in fila, tutte "guaste"
        for i, x in enumerate((-0.78, 0.0, 0.78)):
            box(T("nero"), x - 0.33, x + 0.33, PAV, 1.78, 0.03, 0.52)
            box(T("granata"), x - 0.34, x + 0.34, 1.78, 1.88, 0.02, 0.55)
            figura("mass_figure", "slot", x - 0.30, x + 0.30, 0.52, 1.74, 0.525)
            wedge(T("ferro"), x - 0.31, x + 0.31, [(0.52, 0.86), (0.64, 0.80), (0.64, 0.76), (0.52, 0.72)])
            for k, c in enumerate(("rosso", "giallo", "verde")):
                lathe(L(c), x - 0.17 + 0.17 * k, 0.585, 0.822, [(0.0, 0.028), (0.016, 0.022)], seg=7)
            box(L("cromo"), x - 0.20, x + 0.20, 0.18, 0.34, 0.52, 0.56)
            lume(T("rosso"), x, 1.94, 0.28, 0.07)
        with qui(0.0, 0.0, 0):                                         # il telo buttato sopra l'ultima
            v = [kit.P(*p) for p in ((0.40, 1.40, 0.62), (1.16, 1.18, 0.62), (1.16, 1.90, 0.58), (0.40, 1.90, 0.58), (0.40, 1.90, 0.0), (1.16, 1.90, 0.0), (1.18, 1.10, 0.0), (1.18, 1.10, 0.56))]
            kit.add(T("panna"), v, [[0, 1, 2, 3], [3, 2, 5, 4], [2, 1, 7, 6, 5]])
    with qui(AX1, -10.05, -90):                                        # pannelli di luminarie in piedi contro il muro
        for k, (x, h) in enumerate(((-0.05, 2.30), (0.10, 2.10), (-0.22, 1.95), (0.16, 1.70))):
            q = 0.07 + 0.085 * k
            box(T("bianco"), x - h / 2, x + h / 2, PAV, PAV + h, q, q + 0.04)
            figura("mass_figure", "pannello", x - h / 2, x + h / 2, PAV, PAV + h, q + 0.044)
    with qui(AX1, -7.75, -90):                                         # i fuochi del ventinove giugno
        for x, z, g in ((-0.42, 0.0, 0), (0.44, 0.0, 2), (-0.40, 0.50, -2), (0.42, 0.50, 1), (0.02, 1.0, 4)):
            with qui(x, 0.32, g):
                box(T("legno_chiaro"), -0.40, 0.40, PAV + z, PAV + z + 0.48, -0.25, 0.24)
                figura("mass_figure", "fuochi", -0.39, 0.39, PAV + z + 0.01, PAV + z + 0.47, 0.243)
                for s in (-1, 1):
                    box(T("legno"), *sorted((s * 0.40, s * 0.36)), PAV + z, PAV + z + 0.48, 0.24, 0.256)
    with qui(AX0, -7.65, 90):                                          # tubi da lancio nella rastrelliera, e i razzi
        box(T("legno"), -0.52, 0.42, PAV + 0.10, PAV + 0.16, 0.05, 0.50)
        box(T("legno"), -0.52, 0.42, PAV + 0.46, PAV + 0.52, 0.05, 0.50)
        for s in (-0.50, 0.40):
            for q in (0.07, 0.48):
                box(T("legno"), s - 0.03, s + 0.03, PAV, PAV + 0.60, q - 0.03, q + 0.03)
        for i in range(4):
            for j in range(2):
                lathe(T("ferro"), -0.37 + 0.215 * i, 0.165 + 0.22 * j, PAV + 0.04, [(0.0, 0.075), (0.74, 0.075), (0.74, 0.060), (0.60, 0.058)], seg=8)
    for i, (x, g) in enumerate(((8.02, 0.2), (8.02, 0.9))):             # lampadine di ricambio, nelle cassette
        z = PAV + 0.30 * i
        box(T("legno"), x - 0.26, x + 0.26, z, z + 0.28, -9.06 + 0.02 * i, -8.70 + 0.02 * i)
    r = interni.caso(3)
    for k in range(22):
        lume(T(LUCI[k % 4]), 8.02 + r.uniform(-0.2, 0.2), PAV + 0.60 + r.uniform(0, 0.03), -8.86 + r.uniform(-0.13, 0.13), 0.034)


# ---- studio di Scrascia -------------------------------------------------------------------------------------------------------------
def faldoni(x0, x1, z, d, seme):
    r = interni.caso(seme)
    x = x0
    while x < x1 - 0.09:
        w = r.choice((0.07, 0.08, 0.09))
        if r.random() < 0.10:
            x += 0.12
            continue
        h = r.choice((0.31, 0.32, 0.33))
        c = r.choice(("granata", "granata", "verde", "nero", "cuoio", "blu"))
        box(T(c), x, x + w - 0.004, z, z + h, d + 0.04, d + 0.31)
        box(T("carta"), x + 0.015, x + w - 0.019, z + h * 0.52, z + h * 0.82, d + 0.31, d + 0.313)
        x += w


def libreria(x0, x1, seme):
    d, m = BI, T("legno_scuro")
    for x in (x0, (x0 + x1) / 2, x1):
        box(m, x - 0.025, x + 0.025, P1, 6.72, d, d + 0.36)
    box(m, x0, x1, P1, 6.72, d, d + 0.02)
    for z in (P1 + 0.84, P1 + 1.25, P1 + 1.66, P1 + 2.07):
        box(m, x0, x1, z - 0.03, z, d, d + 0.35)
    box(m, x0 - 0.06, x1 + 0.06, 6.72, 6.80, d, d + 0.42)
    box(m, x0 - 0.03, x1 + 0.03, P1, P1 + 0.80, d, d + 0.40)
    for i in range(4):                                                 # antine sotto
        a = x0 + (x1 - x0) * i / 4
        b = x0 + (x1 - x0) * (i + 1) / 4
        prism(T("legno"), rett(a + 0.05, b - 0.05, P1 + 0.12, P1 + 0.74), d + 0.40, d + 0.412)
        lume(oro, b - 0.09 if i % 2 == 0 else a + 0.09, P1 + 0.45, d + 0.43, 0.018)
    for k, z in enumerate((P1 + 0.84, P1 + 1.25, P1 + 1.66)):
        for j in (0, 1):
            a, b = (x0 + 0.03, (x0 + x1) / 2 - 0.03) if j == 0 else ((x0 + x1) / 2 + 0.03, x1 - 0.03)
            faldoni(a, b, z, d, seme * 10 + 2 * k + j)
    for i, c in enumerate(("ottone", "ottone", "cromo")):              # le coppe delle feste
        x = x0 + 0.24 + 0.34 * i
        lathe(L(c), x, d + 0.18, P1 + 2.07, [(0.0, 0.05), (0.03, 0.05), (0.05, 0.014), (0.12, 0.016), (0.16, 0.055), (0.25, 0.065)], seg=9)


def scrivania():
    x, d0, d1, z = -7.55, -17.10, -16.15, P1 + 0.78
    m = T("legno_scuro")
    for s in (-1, 1):
        box(m, *sorted((x + s * 0.55, x + s * 1.12)), P1 + 0.06, z - 0.05, d0 + 0.05, d1 - 0.05)
        box(T("nero"), *sorted((x + s * 0.57, x + s * 1.10)), P1, P1 + 0.06, d0 + 0.07, d1 - 0.07)
        prism(T("legno"), rett(*sorted((x + s * 0.60, x + s * 1.07)), P1 + 0.14, z - 0.12), d1 - 0.05, d1 - 0.035)
        for k in range(3):
            prism(T("legno"), rett(*sorted((x + s * 0.60, x + s * 1.07)), P1 + 0.12 + 0.20 * k, P1 + 0.29 + 0.20 * k), d0 + 0.035, d0 + 0.05)
            lume(oro, x + s * 0.835, P1 + 0.205 + 0.20 * k, d0 + 0.025, 0.020)
    box(m, x - 0.56, x + 0.56, P1 + 0.12, z - 0.05, d1 - 0.14, d1 - 0.10)
    box(m, x - 1.20, x + 1.20, z - 0.05, z, d0, d1)
    box(T("granata"), x - 0.95, x + 0.95, z, z + 0.004, d0 + 0.10, d1 - 0.14)
    giro = arc_pts(x, P1 + 0.42, 0.24, 0.24, 0, 2 * math.pi, 20)[:-1]
    kit.disc(oro, x, P1 + 0.42, 0.262, d1 - 0.10, d1 - 0.090, 20)
    interni.sagoma("mass_figure", "stemma", giro, x - 0.24, x + 0.24, P1 + 0.18, P1 + 0.66, d1 - 0.086)
    distesa("mass_foto", "registro", x - 0.02, z + 0.030, -16.72, 0.46, 0.31, 184)      # il registro delle luminarie, aperto, verso chi siede
    with qui(x - 0.02, -16.72, 4):
        box(T("cuoio"), -0.245, 0.245, z + 0.004, z + 0.014, -0.17, 0.17)
        box(T("carta"), -0.228, 0.228, z + 0.014, z + 0.029, -0.153, 0.153)
        tube(oro, (0.10, z + 0.040, -0.10), (0.20, z + 0.040, 0.03), 0.006, seg=5)
    lathe(oro, x + 0.92, -16.90, z, [(0.0, 0.085), (0.02, 0.085), (0.035, 0.014), (0.34, 0.012)], seg=10)       # lampada da ministero
    tube(L("verde"), (x + 0.78, z + 0.37, -16.86), (x + 1.06, z + 0.37, -16.94), 0.055, seg=8)
    lume(T("lampada"), x + 0.92, z + 0.315, -16.89, 0.030)
    box(T("nero"), x - 1.02, x - 0.80, z, z + 0.05, -16.98, -16.78)    # telefono
    box(T("nero"), x - 1.04, x - 0.78, z + 0.06, z + 0.10, -16.94, -16.88)
    lathe(L("vetro"), x + 0.52, -16.42, z, [(0.0, 0.075), (0.035, 0.085), (0.035, 0.065), (0.015, 0.06)], seg=10)      # posacenere e sigaro
    tube(T("cuoio"), (x + 0.45, z + 0.045, -16.40), (x + 0.57, z + 0.048, -16.44), 0.010, seg=6)
    box(T("cuoio"), x - 0.60, x - 0.34, z, z + 0.06, -16.50, -16.32)   # i sigari
    box(oro, x - 0.605, x - 0.335, z + 0.038, z + 0.044, -16.505, -16.315)
    for i in range(4):                                                 # i biglietti della festa, a mazzette
        box(T(("rosa", "azzurro", "giallo", "carta")[i]), x + 0.44 + 0.12 * (i % 2), x + 0.53 + 0.12 * (i % 2), z + 0.004, z + 0.034 + 0.012 * i, -16.92 + 0.17 * (i // 2), -16.77 + 0.17 * (i // 2))
    with qui(x + 0.05, -17.72, 6):                                     # la poltrona
        c = T("granata")
        for a in range(5):
            t = 2 * math.pi * a / 5
            tube(L("ottone"), (0, P1 + 0.10, 0), (0.30 * math.cos(t), P1 + 0.05, 0.30 * math.sin(t)), 0.020, seg=5)
        tube(L("ottone"), (0, P1 + 0.08, 0), (0, P1 + 0.42, 0), 0.030, seg=6)
        prism(c, [(-0.33, P1 + 0.42), (0.33, P1 + 0.42), (0.35, P1 + 0.50), (0.28, P1 + 0.56), (-0.28, P1 + 0.56), (-0.35, P1 + 0.50)], -0.30, 0.32)
        wedge(c, -0.33, 0.33, [(-0.30, P1 + 0.50), (-0.18, P1 + 0.52), (-0.25, P1 + 1.30), (-0.32, P1 + 1.40), (-0.42, P1 + 1.36)])
        for s in (-1, 1):
            box(c, *sorted((s * 0.33, s * 0.42)), P1 + 0.48, P1 + 0.74, -0.24, 0.24)
        for i in range(3):
            for j in range(3):
                lume(L("ottone"), -0.18 + 0.18 * i, P1 + 0.78 + 0.18 * j, -0.20 - 0.09 * (0.26 + 0.18 * j) , 0.016)


def poltroncina(x, d, az):
    """le sedie per chi viene a chiedere: più basse apposta."""
    with qui(x, d, az):
        c, z = T("cuoio"), P1
        for a in (-0.25, 0.25):
            for b in (-0.24, 0.24):
                tube(scuro, (a, z, b), (a * 0.94, z + 0.22, b * 0.94), 0.022, seg=5)
        box(c, -0.30, 0.30, z + 0.20, z + 0.34, -0.29, 0.30)
        wedge(c, -0.30, 0.30, [(-0.29, z + 0.30), (-0.17, z + 0.32), (-0.27, z + 0.76), (-0.37, z + 0.74)])
        for s in (-1, 1):
            box(c, *sorted((s * 0.30, s * 0.38)), z + 0.20, z + 0.50, -0.27, 0.27)


def ragno(x, z, d, k):
    """la taranta nella teca."""
    n = T("nero")
    lathe(n, x, d - 0.55 * k, z + 0.10 * k, [(0.0, 0.10 * k), (0.18 * k, 0.32 * k), (0.40 * k, 0.28 * k), (0.52 * k, 0.08 * k)], seg=9)
    lathe(T("cuoio"), x, d + 0.02 * k, z + 0.14 * k, [(0.0, 0.10 * k), (0.12 * k, 0.24 * k), (0.28 * k, 0.12 * k)], seg=8)
    for s in (-1, 1):
        for a in (-55, -18, 18, 58):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            linea(n, [(x + s * 0.12 * k, z + 0.24 * k, d), (x + s * 0.55 * k * c, z + 0.62 * k, d + 0.55 * k * q), (x + s * 1.05 * k * c, z + 0.02, d + 1.05 * k * q)], 0.045 * k, 4)


def studio():
    m = T("legno_scuro")
    for i in range(9):                                                 # soffitto a travi
        x = -11.45 + 0.99 * i
        box(m, x - 0.08, x + 0.08, TET - 0.20, TET, BI, FI)
    for a, b, g, l0, l1 in ((TX0, BI, 90, -7.0, 0.0), (TX1, BI, -90, 0.0, 7.0), (0.0, BI, 0, TX0, TX1)):      # boiserie
        with qui(a, b, g):
            box(m, l0, l1, P1, P1 + 0.92, 0.0, 0.025)
            box(m, l0, l1, P1 + 0.92, P1 + 0.98, 0.0, 0.05)
            for i in range(int((l1 - l0) / 0.70)):
                q = l0 + (l1 - l0) * (i + 0.5) / int((l1 - l0) / 0.70)
                prism(T("legno"), rett(q - 0.27, q + 0.27, P1 + 0.16, P1 + 0.80), 0.025, 0.034)
    for a, b in ((TX0, DX - DW), (DX + DW, FX - 1.2), (FX + 1.2, TX1)):
        box(m, a, b, P1, P1 + 0.92, FI - 0.025, FI)
        box(m, a, b, P1 + 0.92, P1 + 0.98, FI - 0.05, FI)
    ruota(-7.45, 6.62, -14.9, TET - 0.2, 0.55)
    with qui(-6.55, FI, 180):                                          # lo stemma di casa, fra la porta e la finestra
        kit.disc(oro, 0.0, 6.0, 0.50, 0.0, 0.05, 20)
        interni.sagoma("mass_figure", "stemma", arc_pts(0.0, 6.0, 0.47, 0.47, 0, 2 * math.pi, 20)[:-1], -0.47, 0.47, 5.53, 6.47, 0.054)
    quadro("mass_foto", "mappa", -7.55, 6.16, 1.62, oro, BI + 0.02, 0.05, 0.05)
    libreria(-11.15, -8.75, 1)
    libreria(-6.35, -3.95, 2)
    scrivania()
    for x, a in ((-8.15, 188), (-6.95, 172)):
        poltroncina(x, -15.10, a)
    box(T("granata"), -9.55, -5.55, P1, P1 + 0.010, -16.05, -13.35)    # tappeto
    box(T("ottone"), -9.43, -5.67, P1 + 0.010, P1 + 0.013, -15.93, -13.47)
    box(T("granata"), -9.35, -5.75, P1 + 0.013, P1 + 0.016, -15.85, -13.55)


def studio_pareti():
    m = T("legno_scuro")
    with qui(TX0, -18.05, 90):                                         # la cassaforte: chiusa
        box(T("verde"), -0.42, 0.42, P1 + 0.06, P1 + 1.26, 0.03, 0.66)
        box(T("nero"), -0.40, 0.40, P1, P1 + 0.06, 0.05, 0.64)
        prism(T("verde"), rett(-0.35, 0.35, P1 + 0.14, P1 + 1.18), 0.66, 0.69)
        tornio(oro, -0.05, P1 + 0.80, [(0.69, 0.085), (0.72, 0.070)], 14)
        tornio(L("cromo"), -0.05, P1 + 0.80, [(0.72, 0.045), (0.75, 0.040)], 10)
        tube(L("cromo"), (0.18, P1 + 0.62, 0.69), (0.18, P1 + 0.62, 0.75), 0.022, seg=6)
        for k in range(3):
            t = 2 * math.pi * k / 3 + 0.4
            tube(L("cromo"), (0.18, P1 + 0.62, 0.74), (0.18 + 0.11 * math.cos(t), P1 + 0.62 + 0.11 * math.sin(t), 0.74), 0.012, seg=5)
        for z in (0.30, 0.98):
            box(oro, -0.39, -0.33, P1 + z, P1 + z + 0.12, 0.66, 0.70)
        lathe(L("ottone"), -0.22, 0.34, P1 + 1.26, [(0.0, 0.05), (0.03, 0.05), (0.05, 0.014), (0.12, 0.016), (0.16, 0.055), (0.25, 0.065)], seg=9)
        quadro("mass_foto", "sposi", 0.10, 6.42, 0.62, oro, 0.0, 0.035, 0.035)
    with qui(TX0, -16.05, 90):                                         # il mobile bar
        box(m, -0.85, 0.85, P1, P1 + 0.90, 0.02, 0.46)
        box(L("marmo"), -0.88, 0.88, P1 + 0.90, P1 + 0.935, 0.0, 0.49)
        for x in (-0.42, 0.42):
            prism(T("legno"), rett(x - 0.37, x + 0.37, P1 + 0.12, P1 + 0.80), 0.46, 0.475)
            lume(oro, x * 0.22, P1 + 0.48, 0.49, 0.020)
        z = P1 + 0.935
        for i, (x, c) in enumerate(((-0.70, "ambra"), (-0.58, "verde_vetro"), (-0.47, "ambra"), (-0.36, "vetro"), (-0.62, "vino"), (-0.50, "ambra"))):
            interni.bottiglia(x, 0.15 + 0.13 * (i // 4), z, c)
        lathe(L("cromo"), 0.05, 0.24, z, [(0.0, 0.08), (0.17, 0.105), (0.18, 0.11)], seg=12)
        for i in range(4):
            interni.bicchiere(0.34 + 0.10 * (i % 2), 0.18 + 0.11 * (i // 2), z, 0.09, 0.036, "ambra" if i == 2 else None)
        lathe(T("panna"), 0.68, 0.24, z, [(0.0, 0.10), (0.012, 0.13)], seg=10)
        quadro("mass_foto", "festa", 0.0, 6.24, 1.46, oro, 0.0, 0.045, 0.04)
    with qui(TX0, -13.35, 90):                                         # le telecamere: cortile, cancello, salone, cantina
        box(m, -0.80, 0.80, P1 + 0.70, P1 + 0.74, 0.02, 0.62)
        for s in (-1, 1):
            box(m, *sorted((s * 0.80, s * 0.76)), P1, P1 + 0.70, 0.02, 0.60)
        for i, n in enumerate(("cortile", "cancello", "salone", "cantina")):
            x, z = -0.33 + 0.66 * (i % 2), P1 + 1.33 - 0.55 * (i // 2)
            box(T("nero"), x - 0.32, x + 0.32, z, z + 0.52, 0.06, 0.42)
            prism(T("ferro"), rett(x - 0.30, x + 0.30, z + 0.02, z + 0.50), 0.42, 0.435)
            figura("mass_figure", "cam_" + n, x - 0.265, x + 0.265, z + 0.06, z + 0.46, 0.437)
        box(T("grigio"), -0.24, 0.24, P1 + 0.74, P1 + 0.765, 0.44, 0.60)      # tastiera
        interni.tazzina(0.45, 0.53, P1 + 0.74)
    with qui(TX1, -16.35, -90):                                        # il divano, e la ruota di luminarie accesa
        c, z = T("cuoio"), P1
        box(c, -1.10, 1.10, z + 0.10, z + 0.32, 0.06, 0.88)
        for k in range(3):
            prism(c, [(-0.88 + 0.60 * k, z + 0.32), (-0.32 + 0.60 * k, z + 0.32), (-0.32 + 0.60 * k, z + 0.42), (-0.37 + 0.60 * k, z + 0.46), (-0.83 + 0.60 * k, z + 0.46), (-0.88 + 0.60 * k, z + 0.42)], 0.26, 0.90)
        wedge(c, -1.06, 1.06, [(0.05, z + 0.30), (0.30, z + 0.30), (0.20, z + 0.86), (0.12, z + 0.92), (0.05, z + 0.90)])
        for s in (-1, 1):
            box(c, *sorted((s * 0.92, s * 1.14)), z + 0.10, z + 0.62, 0.05, 0.88)
            for q in (0.14, 0.80):
                box(m, *sorted((s * 0.98, s * 1.06)), z, z + 0.10, q - 0.04, q + 0.04)
        zc = 6.28
        for r in (0.30, 0.54, 0.78):
            arch_band(T("bianco"), 0.0, zc, r + 0.022, r + 0.022, 0.044, 0.02, 0.05, n=18, t0=0, t1=2 * math.pi)
            n = int(2 * math.pi * r / 0.19)
            for i in range(n):
                t = 2 * math.pi * i / n
                lume(T("lampada" if i % 2 else {0.30: "rosso", 0.54: "verde", 0.78: "blu"}[r]), r * math.cos(t), zc + r * math.sin(t), 0.07, 0.042)
        for i in range(12):
            t = math.pi * i / 6
            tube(T("bianco"), (0.08 * math.cos(t), zc + 0.08 * math.sin(t), 0.03), (0.78 * math.cos(t), zc + 0.78 * math.sin(t), 0.03), 0.012, seg=4)
        lume(T("rosso"), 0.0, zc, 0.07, 0.05)
    with qui(-4.62, -16.35, 0):                                        # il tavolino, col rosato
        box(m, -0.30, 0.30, P1 + 0.36, P1 + 0.40, -0.55, 0.55)
        for a in (-0.25, 0.25):
            for b in (-0.48, 0.48):
                box(m, a - 0.025, a + 0.025, P1, P1 + 0.36, b - 0.025, b + 0.025)
        vino(-0.08, 0.20, P1 + 0.40)
        calice(0.08, 0.05, P1 + 0.40, "rosa")
        distesa("mass_foto", "menu", 0.02, P1 + 0.404, -0.28, 0.16, 0.23, 75)
    with qui(TX1, -13.75, -90):                                        # porta verso le altre stanze: chiusa a chiave
        interni.porta_chiusa(0.0, 0.92, P1, P1 + 2.14, T("legno"), m, 0.0, -1)
    with qui(TX1, -18.35, -90):
        quadro("mass_foto", "erede", 0.0, 6.10, 0.92, oro, 0.0, 0.04, 0.035)
    x, d, z = FX, -12.42, P1 + 0.72                                    # la teca della taranta, sotto la finestra
    box(m, x - 0.46, x + 0.46, P1, z, d - 0.24, d + 0.24)
    box(T("ferro"), x - 0.42, x + 0.42, z, z + 0.025, d - 0.21, d + 0.21)
    box(T("paglia"), x - 0.40, x + 0.40, z + 0.025, z + 0.055, d - 0.19, d + 0.19)
    for a in (-0.41, 0.41):
        for b in (-0.20, 0.20):
            box(oro, x + a - 0.010, x + a + 0.010, z, z + 0.42, d + b - 0.010, d + b + 0.010)
    for b in (-0.20, 0.20):
        box(oro, x - 0.42, x + 0.42, z + 0.41, z + 0.43, d + b - 0.010, d + b + 0.010)
    for a in (-0.41, 0.41):
        box(oro, x + a - 0.010, x + a + 0.010, z + 0.41, z + 0.43, d - 0.19, d + 0.19)
    lathe(T("pietra"), x - 0.22, d - 0.04, z + 0.05, [(0.0, 0.11), (0.05, 0.12), (0.10, 0.05)], seg=7)
    lathe(T("pietra"), x + 0.27, d + 0.06, z + 0.05, [(0.0, 0.07), (0.04, 0.06), (0.06, 0.02)], seg=6)
    tube(T("legno"), (x + 0.32, z + 0.05, d - 0.12), (x + 0.10, z + 0.30, d - 0.10), 0.012, seg=5)
    ragno(x + 0.05, z + 0.055, d + 0.02, 0.105)


# ---- collisioni degli arredi --------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *q: box(CA, *q)
    b(-W + 0.3, W - 0.3, -0.15, -0.05, FA, DF + 2.4)                   # il cortile: sotto il terreno, vedi aia()
    b(SAX - 0.05, SAX + 0.60, -0.05, PAV, SAD0, SAD1)                  # ai piedi della scala, se no il primo gradino e' di 24 cm
    b(SX0, SX1, 3.70, SOF, BI, FI)                                     # le volte, in piano
    b(AX0, AX1, 3.80, 4.28, AD0, AD1)
    for x in CAMPATE[1:-1]:
        b(x - 0.24, x + 0.24, 0.0, ZI, BI, BI + 0.26)
        b(x - 0.24, x + 0.24, 0.0, ZI, FI - 0.26, FI)
    for ax in ARCHI:
        for s in (-1, 1):
            b(*sorted((ax + s * AW, ax + s * (AW + 0.16))), 0.0, AZ, FI - 0.62, FI)
    for x, d in ((-2.75, -14.35), (2.75, -14.35), (-5.75, -16.75), (5.45, -16.20)):
        lathe(CA, x, d, 0.0, [(0.0, 1.16), (0.86, 1.16)], seg=10)      # tavolo con le sedie infilate sotto
    b(-3.35, -1.85, 0.0, 0.9, -11.20, -10.70)                          # corte: panca, casse, botti, cavalletto
    b(6.05, 7.05, 0.0, 0.9, -10.40, -8.85)
    for x, d in ((6.55, -0.35), (6.50, 0.65), (5.70, 0.55)):
        b(x - 0.36, x + 0.36, 0.0, 1.0, d - 0.36, d + 0.36)
    b(2.25, 3.05, 0.0, 1.9, -11.30, -10.80)
    b(-1.62, 1.62, 0.0, 0.83, BI, -17.22)
    b(-3.88, -2.82, 0.0, 1.5, BI, -17.62)
    b(3.0, 7.4, 0.0, 0.90, BI, -18.08)
    for x, d, r in ((-7.28, -12.52, 0.34), (7.12, -12.50, 0.31)):      # i giaroni
        b(x - r, x + r, 0.0, 1.0, d - r, d + r)
    b(8.45, 11.65, 0.0, 1.2, BI, -17.85)
    for x in (8.62, 11.48):
        b(x - 0.18, x + 0.18, 0.0, 2.1, -16.52, -16.18)
    b(-7.8, -6.8, 1.0, 1.7, BI, -18.70)
    b(7.88, 11.92, 0.0, 1.45, -0.78, AD1)                              # cantina
    b(AX1 - 0.42, AX1, 0.0, 2.05, -6.45, -3.45)
    b(10.40, 11.90, 0.0, 1.5, -2.95, -1.45)
    b(AX0, 8.62, 0.0, 0.6, -2.24, -0.75)
    b(7.98, 8.72, 0.0, 0.95, -3.52, -2.78)
    b(AX0, AX0 + 0.58, 0.0, 1.9, -11.10, -8.80)                        # deposito
    b(AX0, AX0 + 0.58, 0.0, 0.7, -9.10, -7.10)
    b(AX1 - 0.42, AX1, 0.0, 2.2, -11.20, -8.88)
    b(AX1 - 0.60, AX1, 0.0, 1.1, -8.65, -6.88)
    x = -7.55                                                          # studio
    b(x - 1.20, x + 1.20, P1, P1 + 0.80, -17.10, -16.15)
    b(x - 0.38, x + 0.48, P1, P1 + 1.3, -18.10, -17.38)
    for q in (-8.15, -6.95):
        b(q - 0.36, q + 0.36, P1, P1 + 0.7, -15.45, -14.75)
    for q in (-11.18, -6.38):
        b(q, q + 2.46, P1, 6.80, BI, BI + 0.42)
    b(TX0, TX0 + 0.70, P1, P1 + 1.26, -18.50, -17.60)
    b(TX0, TX0 + 0.50, P1, P1 + 0.95, -16.95, -15.15)
    b(TX0, TX0 + 0.62, P1, P1 + 1.85, -14.15, -12.55)
    b(TX1 - 0.90, TX1, P1, P1 + 0.9, -17.50, -15.20)
    b(-4.95, -4.28, P1, P1 + 0.42, -16.92, -15.78)
    b(FX - 0.46, FX + 0.46, P1, P1 + 1.15, -12.68, FI)
    for s in (-1, 1):
        b(*sorted((DX + s * DW, DX + s * (DW - 0.06))), P1, DZ, FI - 0.52, FI)


def texture():
    im = {PA: interni.immagine(PA, interni.scacchi((0.83, 0.75, 0.61), (0.77, 0.68, 0.53), lato=4, seme=11)), CO: interni.immagine(CO, interni.scacchi((0.60, 0.38, 0.27), (0.55, 0.34, 0.24), seme=8))}
    im.update(scultura.pietre_texture("mass_", 77, {CA: ("rumore", 256, 0.045, 0.0), VO: ("conci", 256, 8, 4, 0.045, 0.87, 0.05), TU: ("conci", 256, 8, 4, 0.10, 0.74, 0.10), ST: ("rumore", 256, 0.05, 0.0)}))
    return im


def arredi():
    """modelli CC0 di Poly Haven. Qui le coordinate sono (x, -d, z)."""
    botti, cassa1, cassa2 = kit.prop("wine_barrel_01", 850), kit.prop("wooden_crate_01", 380), kit.prop("wooden_crate_02", 420)
    panca, vaso, pianta, lanterna = kit.prop("painted_wooden_bench", 380), kit.prop("planter_pot_clay", 260), kit.prop("potted_plant_04", 340), kit.prop("street_lamp_02", 280)
    for s in (-1, 1):
        kit.place(lanterna, s * 2.75, -DF - 0.35, 3.20)
        kit.place(vaso, s * 3.40, -DF - 0.45, 0.0, scale=1.9)
        kit.place(pianta, s * 3.40, -DF - 0.45, 0.38, scale=1.6)
        kit.place(vaso, s * 1.92, 11.02, PAV, scale=1.8)
        kit.place(pianta, s * 1.92, 11.02, PAV + 0.36, scale=1.5)
    kit.place(botti, 6.55, 0.35, PAV, rot=0.3, scale=1.1)              # le botti: spostate, erano davanti alla porta della cantina
    kit.place(botti, 6.50, -0.65, PAV, rot=1.6, scale=1.05)
    kit.place(botti, 5.70, -0.55, PAV, rot=2.4, scale=1.0)
    kit.place(cassa2, 6.55, 9.15, PAV, rot=0.15, scale=1.15)
    kit.place(cassa1, 6.58, 10.05, PAV, rot=-0.25, scale=1.2)
    kit.place(cassa1, 6.60, 10.05, PAV + 0.42, rot=0.2, scale=1.15)
    kit.place(panca, -2.6, 10.95, PAV, rot=math.pi)


def tableau():
    """il cartello dei tavoli sul cavalletto, fuori, fra due archi."""
    with qui(2.65, -10.95, -8):
        for s in (-1, 1):
            tube(T("legno"), (s * 0.40, PAV, 0.16), (s * 0.10, 1.95, -0.10), 0.020, seg=5)
        tube(T("legno"), (0.0, PAV, -0.42), (0.0, 1.90, -0.12), 0.020, seg=5)
        box(T("legno"), -0.46, 0.46, 0.74, 0.79, 0.02, 0.13)
        piano = lambda z: 0.115 - (z - 0.79) * 0.133
        interni.sagoma("mass_foto", "tableau", rett(-0.42, 0.42, 0.80, 1.98), -0.42, 0.42, 0.80, 1.98, piano)
        wedge(T("panna"), -0.43, 0.43, [(0.080, 0.79), (0.110, 0.79), (piano(1.99) - 0.004, 1.99), (piano(1.99) - 0.03, 1.99)])


def peso():
    return sum(len(f) - 2 for _, facce in kit.parts.values() for f in facce)


def main():
    kit.start()
    kit.set_origin(0.0, 0.0)
    sol = scultura.collisioni_inizio()
    interni.fogli(ID, "mass_foto", "mass_figure", "mass_sala")
    for f in (aia, cancello, torre, corpo, ala, scala, facciata, volte, salone, sposi, rinfresco, banda, cantina, deposito, studio, studio_pareti, tableau):
        sol(f in (cancello, torre, corpo, ala, scala))
        prima = peso()
        f()
        print(f"  {f.__name__}: {peso() - prima}")
    solo_urto(urti)
    ob = interni.costruisci(ID, texture())
    ob["lod1_min"] = 0.45
    ob["lod1_dentro"] = f"-12.5,12.5,-19.4,-11.55,0.9|-2.75,12.1,-19.2,-12.2,6.0|{AX0 - 0.1},12.4,{AD0 - 0.1},{AD1 + 0.1},0.9"
    ob["lod1_fermi"] = ",".join((CA, VO, TU, PA, CO, ST, "intonaco_bianco", "basolato", "pietra", "persiana", "grata"))
    if "bozza" not in sys.argv:
        occhi = [(x, d, z) for x in (-7.0, -4.2, -1.4, 0.0, 1.4, 4.2, 7.2, 8.6, 10.2) for d in (-12.8, -15.5, -17.0) for z in (1.1, 1.8, 2.6)]
        occhi += [(x, d, z) for x in (8.8, 9.9, 11.0) for d in (-10.8, -9.0, -7.0, -5.4, -3.6, -1.2) for z in (1.1, 1.8, 2.6)]
        occhi += [(x, d, z) for x in (-11.0, -9.8, -8.8, -7.5, -6.0, -5.2, -3.8) for d in (-12.8, -14.4, -15.9, -17.8) for z in (P1 + 1.0, P1 + 1.8, P1 + 2.5)]
        occhi += [(x, d, z) for x in (-5.0, 0.0, 5.5) for d in (-10.0, -6.0, -1.0) for z in (1.2, 1.9, 2.8)] + [(-9.0, -7.6, 3.0), (-11.3, -7.6, 4.6), (-11.3, -9.5, 5.6), (-9.5, -10.9, 5.9), (0.0, 5.0, 1.7)]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=[(x, -d, z) for x, d, z in occhi]))
    scultura.collisioni_fine(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli")
    arredi()
    kit.save()


if __name__ == "__main__":
    main()
