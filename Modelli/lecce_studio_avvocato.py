"""
Studio dell'avvocato Carrozzo a Lecce (inventato), quello delle missioni "L'asta" e "Il borsone giallo": un palazzetto leccese a due piani
con tre balconi a petto d'oca, il portone a punte di diamante e la colonna sullo spigolo. Dal portone si entra a piedi nell'androne con la
scala, nello studio (scrivania, codici, mappa del catasto) e nella sala d'attesa.

    blender -b Modelli/lecce_studio_avvocato.blend --python Modelli/lecce_studio_avvocato.py [-- bozza]
    blender -b Modelli/lecce_studio_avvocato.blend --python Tools/blender_landmark.py -- esporta

Coordinate: x a destra di chi guarda la facciata (nel gioco: verso ponente), d verso la piazzetta (tramontana), z da terra, in metri.
Il punto del luogo sta F metri dietro il filo della facciata, in mezzo al portone: est = -0.983 x - 0.185 d, nord = -0.185 x + 0.983 d.
Il fianco di destra segue Vico dei Maresgalli, che non è ad angolo retto con la facciata (92.73 gradi).
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from cava_tufo import qui  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import arc_pts, box, cyl, lathe, prism, slab, tube, wedge  # noqa: E402
from statue import foglia  # noqa: E402

ID, FILE = "lecce_studio_avvocato", "studio_"
BG, MU, IN, CO, ZO, CA, CH, CM, NO, LV, PS, VT, FE, OT, PE, VP, TE, GU, CT, BU, TC, FO, TD, GR, BI, LB, MP, VD, LT = (FILE + n for n in (
    "bugnato", "muro", "intonaco", "cornici", "zoccolo", "calce", "chianche", "cementine", "noce", "infissi", "persiane", "vetro", "ferro", "ottone", "cuoio",
    "verde", "tappeto", "guida", "carta", "buio", "terracotta", "foglie", "tenda", "grigio", "bianco", "libri", "mappa", "vedute", "lettere"))
kit.COLORS.update({BG: (0.830, 0.725, 0.545), MU: (0.858, 0.752, 0.560), IN: (0.800, 0.655, 0.465), CO: (0.890, 0.800, 0.620), ZO: (0.670, 0.600, 0.470), CA: (0.890, 0.840, 0.740),
                   CH: (0.730, 0.670, 0.550), CM: (0.80, 0.74, 0.62), NO: (0.330, 0.205, 0.125), LV: (0.215, 0.290, 0.240), PS: (0.235, 0.335, 0.270), VT: (0.150, 0.180, 0.200),
                   FE: (0.150, 0.150, 0.155), OT: (0.720, 0.560, 0.280), PE: (0.330, 0.120, 0.095), VP: (0.150, 0.270, 0.190), TE: (0.45, 0.12, 0.10), GU: (0.480, 0.110, 0.105),
                   CT: (0.880, 0.850, 0.760), BU: (0.075, 0.070, 0.065), TC: (0.700, 0.390, 0.260), FO: (0.230, 0.350, 0.150), TD: (0.780, 0.720, 0.590), GR: (0.430, 0.455, 0.450),
                   BI: (0.850, 0.850, 0.830), LB: (0.40, 0.15, 0.12), MP: (0.86, 0.81, 0.67), VD: (0.60, 0.55, 0.42), LT: (0.130, 0.100, 0.080)})
kit.TILE.update({BG: 3.2, MU: 2.0, IN: 4.0, CO: 2.0, ZO: 2.0, CA: 3.0, CH: 2.4, CM: 1.6, NO: 0.8, LV: 0.8, PS: 0.5, VT: 1.5, FE: 1.0, OT: 0.5, PE: 0.5, VP: 0.5, TE: 3.2, GU: 0.5, CT: 0.6,
                 BU: 1.0, TC: 0.5, FO: 0.3, TD: 0.4, GR: 0.6, BI: 0.6, LB: 1.28, MP: 1.6, VD: 1.2, LT: 1.0})
F = 0.40                                                               # filo della facciata
L, XE, DR = 8.09, -8.20, -9.05                                         # spigolo sul vico, muro di confine, muro dietro
FI, DI = F - 0.55, DR + 0.45                                           # facce interne della facciata e del muro dietro
GI = 92.73                                                             # fianco sul vico
XR, LF = L - 0.452, 9.46                                               # spigolo dietro, lunghezza del fianco
PAV, Z1, PN = 0.15, 4.45, 4.74                                         # pavimento, marcapiano, piano nobile
ZC, TETTO, ALTO = 8.12, 8.58, 9.25                                     # cornicione, terrazza, parapetto
RP, ZP = 1.15, 2.55                                                    # portone: mezza luce, imposta
XF, WF, FZ = 5.0, 0.58, (1.25, 2.95)                                   # finestre a pianterreno
WB, BZ = 0.58, (PN + 0.03, 7.06)                                       # portefinestre
AX, MI = 1.85, 0.35                                                    # mezzo androne, muri interni
SX0, SX1, WX0, WX1, DS = -7.70, -AX - MI, AX + MI, 7.05, -5.35         # studio, sala d'attesa, il loro muro di fondo
DP0, DP1, HP = -3.10, -2.10, PAV + 2.35                                # porte dall'androne alle stanze
SC, NG = -5.20, 10                                                     # primo gradino della scala, alzate
PL = [(XE, F), (L, F), (XR, DR)]                                       # la pianta vista dalla via
RND = random.Random(1742)


def fianco():
    """piano di lavoro sul fianco di Vico dei Maresgalli: x dallo spigolo verso il fondo, d in fuori."""
    return qui(L, F, GI)


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def arco_giro(x, r, z0, zi, n=20):
    return [(x - r, z0), (x + r, z0)] + arc_pts(x, zi, r, r, 0, math.pi, n)


def metti(mat, s, x, z, d, k=1.0, az=0.0):
    """posa una scultura girata di `az` gradi attorno alla verticale."""
    a = math.radians(az)
    v, f = s
    kit.add(mat, [kit.P(x + k * (p * math.cos(a) + e * math.sin(a)), z + k * h, d + k * (e * math.cos(a) - p * math.sin(a))) for p, h, e in v], f)


def linea(mat, punti, r, seg=5):
    for a, b in zip(punti, punti[1:]):
        tube(mat, a, b, r, seg=seg)


# ---- muri -------------------------------------------------------------------------------
def muri():
    porta = arco_giro(0, RP, 0.04, ZP)
    fin = [rett(s * XF - WF, s * XF + WF, *FZ) for s in (-1, 1)]
    scultura.solido(BG, rett(XE, L - 0.03, -0.45, Z1 + 0.05), [(porta, None)] + [(c, None) for c in fin], FI + 0.02, F)
    scultura.solido(IN, rett(XE, L - 0.03, Z1 + 0.05, ZC + 0.10), [(rett(x - WB, x + WB, *BZ), F - 0.28) for x in (-XF, 0, XF)], FI + 0.02, F - 0.02)
    # la pelle interna, stanza per stanza
    scultura.solido(CA, rett(SX0, SX1, PAV - 0.02, Z1), [(fin[0], None)], FI, FI + 0.02)
    scultura.solido(CA, rett(WX0, WX1, PAV - 0.02, Z1), [(fin[1], None)], FI, FI + 0.02)
    scultura.solido(CA, rett(-AX, AX, PAV - 0.02, Z1), [(arco_giro(0, RP, PAV + 0.002, ZP), None)], FI, FI + 0.02)
    with fianco():
        vani = [(rett(6.30, 7.20, 0.04, 2.35), -0.16)] + [(rett(x - 0.45, x + 0.45, 1.70, 2.80), -0.20) for x in (2.35, 4.45)]
        scultura.solido(BG, rett(0.03, LF, -0.45, Z1 + 0.05), vani, -0.30, 0.0)
        scultura.solido(IN, rett(0.03, LF, Z1 + 0.05, ZC + 0.10), [(rett(x - 0.50, x + 0.50, 5.45, 7.00), -0.16) for x in FV], -0.30, -0.02)
    scultura.solido(IN, rett(XE, XR, -0.45, ALTO - 0.08), [(rett(x - 0.45, x + 0.45, 6.55, 7.85), DR + 0.16) for x in (0.9, 4.2)], DR, DI)
    box(IN, XE, XE + 0.35, -0.45, ALTO - 0.08, DI, FI)
    box(CA, XE + 0.35, SX0, PAV - 0.02, Z1, DS, FI)
    box(CA, WX1, WX1 + 0.24, PAV - 0.02, Z1, DS, FI)
    for a, b in ((SX0, SX1), (WX0, WX1)):
        box(CA, a, b, PAV - 0.02, Z1, DS - 0.2, DS)
    # i due muri dell'androne, con le porte
    for s in (-1, 1):
        with qui(s * AX, 0, -90 * s):                                  # qui x corre in profondità e d guarda l'androne
            q = sorted((s * DP0, s * DP1))
            scultura.solido(CA, rett(*sorted((s * FI, s * (DI + 0.01))), PAV - 0.30, Z1), [(rett(*q, PAV + 0.002, HP), None)], -MI, 0.0)
            for a, b, z0, z2 in ((q[0] - 0.13, q[0], PAV, HP), (q[1], q[1] + 0.13, PAV, HP), (q[0] - 0.13, q[1] + 0.13, HP, HP + 0.16)):
                box(CO, a, b, z0, z2, -0.03, 0.035)
                box(CO, a, b, z0, z2, -MI - 0.03, -MI + 0.03)
            wedge(CO, q[0] - 0.20, q[1] + 0.20, [(0.0, HP + 0.16), (0.04, HP + 0.16), (0.11, HP + 0.23), (0.11, HP + 0.26), (0.0, HP + 0.28)])
    # pavimenti, solaio, terrazza
    slab(CH, [(-AX, -FI - 0.02), (AX, -FI - 0.02), (AX, -DI), (-AX, -DI)], -0.30, PAV)
    for a, b in ((SX0, SX1), (WX0, WX1)):
        slab(CM, [(a - 0.02, -FI - 0.02), (b + 0.02, -FI - 0.02), (b + 0.02, -DS + 0.02), (a - 0.02, -DS + 0.02)], -0.30, PAV)
    for s in (-1, 1):                                                  # soglie delle due porte
        box(CO, *sorted((s * AX, s * (AX + MI))), 0.0, PAV + 0.004, DP0, DP1)
    slab(CH, [(XE + 0.2, -F + 0.2), (L - 0.2, -F + 0.2), (XR - 0.2, -DR - 0.2), (XE + 0.2, -DR - 0.2)], TETTO - 0.13, TETTO)
    slab(CO, [(-RP - 0.14, -F - 0.36), (RP + 0.14, -F - 0.36), (RP + 0.14, -FI + 0.02), (-RP - 0.14, -FI + 0.02)], -0.30, 0.075)


FV = (1.95, 4.75, 7.55)                                                # finestre del piano nobile sul vico


def cornici():
    """zoccolo, marcapiano, cornicione e parapetto, che girano lo spigolo."""
    for a, b in ((XE, -1.98), (1.98, None)):
        pl = [(a, F), (b, F)] if b else [(a, F)] + PL[1:]
        scultura.corsa(ZO, pl, [(0.055, -0.45), (0.055, 0.70), (0.015, 0.76)], -0.10)
    scultura.corsa(CO, PL, [(0.0, Z1 - 0.02), (0.03, Z1), (0.05, Z1 + 0.06), (0.11, Z1 + 0.12), (0.13, Z1 + 0.16), (0.13, Z1 + 0.21), (0.0, Z1 + 0.25)], -0.10)
    scultura.corsa(CO, PL, [(-0.02, ZC - 0.10), (0.03, ZC - 0.10), (0.03, ZC), (0.06, ZC + 0.03), (0.06, ZC + 0.14), (0.24, ZC + 0.14), (0.25, ZC + 0.20), (0.33, ZC + 0.28), (0.36, ZC + 0.34),
                            (0.36, ZC + 0.41), (0.0, ZC + 0.47)], -0.30)
    n = 50                                                             # dentelli
    for i in range(n):
        x = XE + 0.12 + (L - 0.10 - XE - 0.12) * i / (n - 1)
        box(CO, x - 0.07, x + 0.07, ZC + 0.045, ZC + 0.145, F + 0.03, F + 0.19)
    scultura.corsa(IN, PL, [(-0.03, ZC + 0.40), (-0.03, ALTO - 0.08)], -0.30)
    scultura.corsa(CO, PL, [(0.0, ALTO - 0.09), (0.02, ALTO - 0.06), (0.02, ALTO)], -0.33)
    box(CO, XE, XR, ALTO - 0.08, ALTO, DR - 0.02, DR + 0.30)
    box(CO, XE, XE + 0.33, ALTO - 0.08, ALTO, DR, FI)
    with fianco():
        for i in range(30):
            x = 0.12 + (LF - 0.3) * i / 29
            box(CO, x - 0.07, x + 0.07, ZC + 0.045, ZC + 0.145, 0.03, 0.19)
        for i, z in enumerate(np.arange(Z1 + 0.27, ZC - 0.14, 0.40)):  # conci dello spigolo, lunghi e corti
            box(CO, -0.03, 0.62 if i % 2 else 0.36, z + 0.012, z + 0.388, -0.06, 0.022)
    for i, z in enumerate(np.arange(Z1 + 0.27, ZC - 0.14, 0.40)):
        box(CO, L - (0.36 if i % 2 else 0.62), L + 0.022, z + 0.012, z + 0.388, F - 0.08, F + 0.022)
        box(CO, XE, XE + (0.36 if i % 2 else 0.62), z + 0.012, z + 0.388, F - 0.08, F + 0.022)
    for x in (-2.6, 2.6, 7.2):                                         # doccioni
        wedge(CO, x - 0.10, x + 0.10, [(F - 0.1, 8.62), (F + 0.66, 8.55), (F + 0.66, 8.71), (F - 0.1, 8.80)])
        wedge(BU, x - 0.045, x + 0.045, [(F + 0.64, 8.62), (F + 0.665, 8.62), (F + 0.665, 8.716), (F + 0.58, 8.728)])
    pigna = scultura.leggera("pigna", 420)
    for x in (XE + 0.24, -2.6, 2.6, L - 0.17):
        box(CO, x - 0.17, x + 0.17, ALTO - 0.02, ALTO + 0.10, F - 0.32, F + 0.02)
        metti(CO, pigna, x, ALTO + 0.08, F - 0.15, 0.24)
    scultura.colonna(CO, CO, L - 0.03, F - 0.03, 0.0, 3.55, 0.155)     # la colonna sullo spigolo, come nei palazzi di Lecce
    box(CO, L - 0.22, L + 0.17, 3.55, 3.63, F - 0.22, F + 0.17)
    lathe(CO, L - 0.03, F - 0.03, 3.63, [(0.0, 0.10), (0.05, 0.15), (0.16, 0.17), (0.28, 0.11), (0.33, 0.05), (0.40, 0.06), (0.46, 0.02)], seg=14)


# ---- finestre, balconi, portone --------------------------------------------------------------
def mensola(x, w, z0, z1, sp, f):
    """mensola a voluta sotto un balcone, con la foglia davanti."""
    h = z1 - z0
    prof = [(0.0, 0.0), (0.16, 0.02), (0.24, 0.16), (0.24, 0.34), (0.40, 0.52), (0.70, 0.60), (0.92, 0.70), (1.0, 0.82), (1.0, 1.0)]
    wedge(CO, x - w / 2, x + w / 2, [(f - 0.05, z1), (f - 0.05, z0)] + [(f + sp * a, z0 + h * b) for a, b in prof])
    box(CO, x - w / 2 - 0.025, x + w / 2 + 0.025, z1 - 0.05, z1, f - 0.05, f + sp + 0.03)
    for i, (a, b, r) in enumerate(((0.30, 0.10, 0.030), (0.32, 0.30, 0.040), (0.56, 0.52, 0.040), (0.98, 0.74, 0.045))):
        tube(CO, (x - w * 0.30, z0 + h * b, f + sp * a), (x + w * 0.30, z0 + h * b, f + sp * a), r, seg=8)
    a = kit.frame[:]
    ux, uy, nx, ny = a[2:]
    for s in (-1, 1):                                                  # i riccioli sui fianchi
        cx, cy, _ = kit.P(x + s * w / 2, 0, f)
        kit.frame[:] = [cx, cy, nx, ny, s * ux, s * uy]
        scultura.chiocciola(CO, sp * 0.80, z0 + h * 0.80, 0.115 * h / 0.62, -0.01, 0.018, 1, 1.4)
        scultura.chiocciola(CO, sp * 0.13, z0 + h * 0.17, 0.070 * h / 0.62, -0.01, 0.018, -1, 1.2)
        kit.frame[:] = a


def ringhiera(largo, passo, z, capi=True):
    """tratto di ringhiera a petto d'oca lungo x, da 0 a `largo`, nel piano di lavoro di adesso: la pancia sta verso d > 0."""
    H = 0.98
    pancia = lambda t: 0.115 * math.sin(math.pi * min(1.0, t / 0.66)) ** 1.25 if t < 0.66 else 0.0
    tt = [0.0, 0.10, 0.22, 0.36, 0.50, 0.66, 1.0]
    n = max(2, round(largo / passo))
    for i in range(0 if capi else 1, n + (1 if capi else 0)):
        x = largo * i / n
        scultura.cordone(FE, [(x, z + 0.06 + H * a * 0.94, pancia(a)) for a in tt], 0.0095, 0, 4)      # un pezzo solo: a tratti, da lontano (LOD1) sparirebbe
        if i < n and i % 2 == 0:                                       # riccioli fra una bacchetta e l'altra
            x += largo / n / 2
            tube(FE, (x - largo / n * 0.42, z + 0.75, 0.0), (x + largo / n * 0.42, z + 0.75, 0.0), 0.006, seg=4)
    box(FE, 0, largo, z + 0.05, z + 0.075, -0.012, 0.012)
    box(FE, -0.02, largo + 0.02, z + H - 0.005, z + H + 0.025, -0.026, 0.026)
    box(OT, 0, largo, z + 0.70, z + 0.712, -0.010, 0.010)


def balcone(x, w, sp, mens, zm):
    wedge(CO, x - w, x + w, [(F - 0.1, Z1 + 0.04), (F + sp - 0.12, Z1 + 0.04), (F + sp - 0.05, Z1 + 0.10), (F + sp - 0.05, Z1 + 0.15), (F + sp, Z1 + 0.19), (F + sp, PN), (F - 0.1, PN + 0.01)])
    for s in (-1, 1):                                                  # la modanatura gira sui lati
        wedge_lato = [(0.0, Z1 + 0.10), (0.05, Z1 + 0.19), (0.05, PN), (0.0, PN)]
        prism(CO, [(x + s * (w + a), z) for a, z in wedge_lato], F - 0.05, F + sp)
    for m in mens:
        mensola(x + m, 0.24, zm, Z1 + 0.05, sp * 0.86, F)
    b, e = w - 0.05, sp - 0.17
    with qui(x - b, F + e, 0):
        ringhiera(2 * b, 0.125, PN)
    with qui(x - b, F - 0.02, -90):                                    # lato di sinistra: x corre verso la via, d verso sinistra
        ringhiera(e + 0.02, 0.125, PN, False)
    with qui(x + b, F + e, 90):
        ringhiera(e + 0.02, 0.125, PN, False)
    for s in (-1, 1):
        tube(FE, (x + s * b, PN, F + e), (x + s * b, PN + 1.05, F + e), 0.017, seg=6)
        kit.ball(OT, x + s * b, PN + 1.08, F + e, 0.038, seg=8)


def vetrata(x, w, z0, z1, d, righe, tende=True, vetro=VT):
    """due ante a vetri con traverse; dietro il vetro due tende chiare."""
    box(vetro, x - w, x + w, z0, z1, d - 0.03, d - 0.012)
    for a, b in ((x - w, x - w + 0.075), (x + w - 0.075, x + w), (x - 0.055, x + 0.055)):
        box(LV, a, b, z0, z1, d - 0.02, d + 0.035)
    for z in [z0 + 0.05, z1 - 0.045] + [z0 + (z1 - z0) * q for q in righe]:
        box(LV, x - w, x + w, z - 0.032, z + 0.032, d - 0.02, d + 0.028)
    if tende:
        for s in (-1, 1):
            for k in range(3):
                a = x + s * (w - 0.08 - 0.10 * k)
                box(TD, a - 0.052, a + 0.052, z0 + 0.04, z1 - 0.04, d - 0.012, d - 0.004 - 0.003 * (k % 2))
    tube(OT, (x + 0.02, (z0 + z1) / 2 - 0.10, d + 0.05), (x + 0.02, (z0 + z1) / 2 + 0.02, d + 0.05), 0.012, seg=6)


def mostra(x, w, z0, z1, f, t=0.19, orecchie=True, fondo=0.06):
    """mostra di pietra a due fasce attorno a un vano, con le orecchie in alto e la cornice sopra."""
    for s in (-1, 1):
        box(CO, *sorted((x + s * (w - 0.015), x + s * (w + t))), z0, z1, f - fondo, f + 0.045)
        box(CO, *sorted((x + s * (w + t * 0.55), x + s * (w + t))), z0, z1, f - 0.06, f + 0.070)
        if orecchie:
            box(CO, *sorted((x + s * (w + t - 0.02), x + s * (w + t + 0.09))), z1 - 0.32, z1 + t, f - 0.06, f + 0.060)
            tube(CO, (x + s * (w + t + 0.04), z1 - 0.36, f), (x + s * (w + t + 0.04), z1 - 0.36, f + 0.065), 0.045, seg=10)
    box(CO, x - w - t, x + w + t, z1 - 0.015, z1 + t, f - fondo, f + 0.045)
    box(CO, x - w - t, x + w + t, z1 + t * 0.55, z1 + t, f - 0.06, f + 0.070)
    e = w + t + 0.16
    wedge(CO, x - e, x + e, [(f - 0.05, z1 + t), (f + 0.08, z1 + t), (f + 0.10, z1 + t + 0.05), (f + 0.19, z1 + t + 0.11), (f + 0.21, z1 + t + 0.17), (f - 0.05, z1 + t + 0.21)])
    return z1 + t + 0.17


def pancia_grata(x, w, z0, z1, f):
    """inferriata a pancia."""
    alto = z0 + (z1 - z0) * 0.55
    p = lambda z: f + 0.06 + (0.17 * max(0.0, math.sin(math.pi * (z - z0 + 0.12) / (alto - z0 + 0.12))) ** 1.3 if z < alto else 0.0)
    zz = [z0 - 0.10, z0, z0 + 0.15, z0 + 0.35, z0 + 0.58, z0 + 0.78, alto, z1 + 0.06]
    n = max(5, round(w * 12))
    for k in range(n):
        q = x - w - 0.02 + k * (2 * w + 0.04) / (n - 1)
        scultura.cordone(FE, [(q, a, p(a)) for a in zz], 0.0115, 0, 4)
    for z in (z0, z0 + 0.45, alto, z1 - 0.05):
        tube(FE, (x - w - 0.05, z, p(z)), (x + w + 0.05, z, p(z)), 0.011, seg=5)
        for s in (-1, 1):
            tube(FE, (x + s * (w + 0.05), z, f - 0.03), (x + s * (w + 0.05), z, p(z)), 0.010, seg=5)


def ruota_stemma(x, z, d, r):
    """l'arma (inventata) dei Carrozzo: una ruota di carro."""
    kit.arch_band(OT, x, z, r, r, r * 0.20, d, d + 0.030, 20, 0, 2 * math.pi)
    kit.disc(OT, x, z, r * 0.24, d, d + 0.045, 12)
    for k in range(8):
        a = math.pi * k / 4
        tube(OT, (x, z, d + 0.014), (x + r * 0.9 * math.cos(a), z + r * 0.9 * math.sin(a), d + 0.014), r * 0.07, seg=5)


def facciata():
    # finestre a pianterreno
    for s in (-1, 1):
        x = s * XF
        wedge(CO, x - WF - 0.26, x + WF + 0.26, [(F - 0.50, FZ[0] - 0.14), (F + 0.12, FZ[0] - 0.14), (F + 0.15, FZ[0] - 0.05), (F + 0.12, FZ[0]), (F - 0.50, FZ[0] + 0.005)])
        for q in (-1, 1):
            box(CO, x + q * 0.55 - 0.08, x + q * 0.55 + 0.08, FZ[0] - 0.34, FZ[0] - 0.13, F - 0.05, F + 0.09)
        z = mostra(x, WF, FZ[0], FZ[1], F, 0.17)
        prism(CO, [(x - WF - 0.24, z), (x - 0.20, z), (x - 0.20, z + 0.16), (x - 0.34, z + 0.20)], F - 0.03, F + 0.10)
        prism(CO, [(x + 0.20, z), (x + WF + 0.24, z), (x + 0.34, z + 0.20), (x + 0.20, z + 0.16)], F - 0.03, F + 0.10)
        scultura.posa(CO, scultura.leggera("conchiglia", 260), x, z + 0.19, F + 0.04, 0.34)
        pancia_grata(x, WF, *FZ, F)
        vetrata(x, WF, FZ[0] + 0.005, FZ[1], FI + 0.26, (0.36, 0.68), False)
        with qui(x, FI + 0.225, 180):                                  # da dentro: gli stessi vetri con la luce di fuori
            vetrata(0, WF, FZ[0] + 0.005, FZ[1], 0.03, (0.36, 0.68), False, BI)
    # portone: mostra, punte di diamante, archivolto, chiave
    for s in (-1, 1):
        box(CO, *sorted((s * (RP - 0.012), s * 1.40)), 0.0, ZP, F - 0.06, F + 0.055)
        box(CO, *sorted((s * 1.30, s * 1.94)), 0.0, 0.62, F - 0.06, F + 0.115)
        box(CO, *sorted((s * 1.27, s * 1.97)), 0.62, 0.70, F - 0.06, F + 0.145)
        box(CO, *sorted((s * 1.40, s * 1.90)), 0.70, ZP, F - 0.06, F + 0.060)
        for k in range(4):                                             # bugne a punta di diamante
            z0, z2 = 0.735 + 0.445 * k, 0.735 + 0.445 * k + 0.415
            a, b, c = s * 1.65 - 0.235, s * 1.65 + 0.235, F + 0.055
            v = [(a, z0, c), (b, z0, c), (b, z2, c), (a, z2, c), (s * 1.65, (z0 + z2) / 2, c + 0.150)]
            for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):              # vertici separati: se no lo spigolo si ammorbidisce e la punta sparisce
                m = (s * 1.65, (z0 + z2) / 2, c - 0.02)
                kit.add(CO, [kit.P(*p) for p in (v[i], v[j], v[4], m)], [[0, 1, 2], [1, 0, 3], [2, 1, 3], [0, 2, 3]])
        box(CO, *sorted((s * (RP - 0.03), s * 1.96)), ZP - 0.06, ZP + 0.02, F - 0.06, F + 0.115)
        box(CO, *sorted((s * (RP - 0.05), s * 2.00)), ZP + 0.02, ZP + 0.12, F - 0.06, F + 0.155)
    kit.arch_band(CO, 0, ZP + 0.05, RP + 0.27, RP + 0.27, 0.27, F - 0.06, F + 0.055, 24)
    kit.arch_band(CO, 0, ZP + 0.05, RP + 0.30, RP + 0.30, 0.10, F - 0.06, F + 0.095, 24)
    kit.arch_band(CO, 0, ZP + 0.05, RP + 0.06, RP + 0.06, 0.06, F - 0.06, F + 0.080, 24)
    prism(CO, [(-0.15, 3.66), (0.15, 3.66), (0.21, 4.24), (-0.21, 4.24)], F - 0.04, F + 0.14)
    scultura.posa(CO, scultura.santi()["testina"], 0, 4.02, F + 0.15, 0.86)
    # balconi, portefinestre, frontoni
    balcone(0, 1.98, 0.98, (-1.66, -0.80, 0.80, 1.66), 3.86)
    for x in (-XF, 0, XF):
        if x:
            balcone(x, 1.14, 0.74, (-0.86, 0.0, 0.86), 3.92)
        z = mostra(x, WB, BZ[0], BZ[1], F - 0.02, fondo=0.25)
        vetrata(x, WB, BZ[0] + 0.02, BZ[1], F - 0.20, (0.34, 0.80))
        for s in (-1, 1):
            scultura.chiocciola(CO, x + s * (WB + 0.13), z + 0.17, 0.155, F - 0.04, F + 0.11, -s, 1.5)
        if x:
            kit.arch_band(CO, x, z + 0.10, 0.52, 0.42, 0.10, F - 0.04, F + 0.13, 14)
            prism(CO, arc_pts(x, z + 0.10, 0.44, 0.34, 0, math.pi, 12), F - 0.04, F + 0.03)
            box(CO, x - 0.52, x + 0.52, z, z + 0.11, F - 0.04, F + 0.05)
            scultura.posa(CO, scultura.leggera("conchiglia", 260), x, z + 0.24, F + 0.03, 0.40)
        else:
            scultura.posa(CO, scultura.figure()["stemma"], 0, z + 0.36, F + 0.02, 0.86)
            ruota_stemma(0, z + 0.375, F + 0.135, 0.145)
    # targhe d'ottone e campanelli
    targa(2.32, 1.66, F, 0.60, 0.42, (("STUDIO LEGALE", 0.055), ("AVV. CARROZZO", 0.070), ("CIVILE  ·  PENALE  ·  ASTE", 0.034)))
    box(OT, 2.12, 2.40, 1.02, 1.32, F - 0.01, F + 0.022)
    for k in range(4):
        box(CT, 2.15, 2.30, 1.055 + 0.062 * k, 1.092 + 0.062 * k, F + 0.02, F + 0.025)
        kit.disc(BI, 2.355, 1.073 + 0.062 * k, 0.014, F + 0.02, F + 0.032, 8)
    lathe(OT, -2.24, F + 0.03, 1.28, [(0.0, 0.03), (0.02, 0.05), (0.05, 0.05), (0.07, 0.02)], seg=10)      # il tirante del campanello vecchio
    tube(FE, (-2.24, 1.34, F + 0.03), (-2.24, 2.85, F + 0.03), 0.006, seg=4)


def targa(x, z, f, w, h, righe):
    box(OT, x - w / 2, x + w / 2, z - h / 2, z + h / 2, f - 0.01, f + 0.018)
    for a in (-1, 1):
        for b in (-1, 1):
            kit.disc(FE, x + a * (w / 2 - 0.03), z + b * (h / 2 - 0.03), 0.010, f + 0.015, f + 0.024, 6)
    alto = sum(r[1] * 1.75 for r in righe)
    y = z + alto / 2
    for testo, k in righe:
        kit.inscription(testo, x - w / 2 + 0.05, x + w / 2 - 0.05, y - k * 0.87, k, f + 0.022, LT, 2)
        y -= k * 1.75


def anta(x, d, w, z0, z1, gradi, mano, quadri, sp=0.045):
    """anta a riquadri coi cardini in (x, d)."""
    with qui(x, d, gradi):
        a, b = sorted((0.0, mano * w))
        box(NO, a, b, z0, z1, -sp / 2, sp / 2)
        for za, zb in quadri:
            for s in (-1, 1):
                prism(NO, rett(a + 0.10, b - 0.10, za, zb), *sorted((s * sp / 2, s * (sp / 2 + 0.018))))
                e = min(0.09, (b - a - 0.2) / 4)
                prism(NO, rett(a + 0.10 + e, b - 0.10 - e, za + e, zb - e), *sorted((s * sp / 2, s * (sp / 2 + 0.036))))
        tube(OT, (mano * (w - 0.055), z0 + 1.02, -0.075), (mano * (w - 0.055), z0 + 1.02, 0.075), 0.020, seg=8)
        for s in (-1, 1):
            kit.ball(OT, mano * (w - 0.055), z0 + 1.02, s * 0.080, 0.030, 8)


def portone():
    d = FI + 0.30
    box(NO, -RP, RP, ZP - 0.06, ZP + 0.07, d - 0.05, d + 0.05)
    kit.arch_band(NO, 0, ZP, RP - 0.01, RP - 0.01, 0.09, d - 0.045, d + 0.045, 20)
    kit.arch_band(FE, 0, ZP + 0.02, 0.34, 0.34, 0.035, d - 0.02, d + 0.02, 14)
    kit.arch_band(FE, 0, ZP + 0.02, 0.76, 0.76, 0.028, d - 0.015, d + 0.015, 18)
    for k in range(1, 10):                                             # rosta di ferro a raggi
        a = math.pi * k / 10
        tube(FE, (0.32 * math.cos(a), ZP + 0.02 + 0.32 * math.sin(a), d), ((RP - 0.05) * math.cos(a), ZP + 0.02 + (RP - 0.05) * math.sin(a), d), 0.012, seg=5)
    kit.inscription("1742", -0.24, 0.24, ZP + 0.17, 0.13, d + 0.022, OT, 1)
    q = ((0.34, 0.92), (1.06, 1.58), (1.72, 2.32))
    anta(-RP + 0.03, FI - 0.03, RP - 0.05, 0.17, ZP - 0.08, 84, 1, q, 0.07)
    anta(RP - 0.03, FI - 0.03, RP - 0.05, 0.17, ZP - 0.08, -84, -1, q, 0.07)


def sul_vico():
    """il fianco: porta di servizio, due finestre con la grata, tre finestre con le persiane, pluviale."""
    with fianco():
        x = 6.75
        for a in (0, 0.45):
            box(LV, 6.30 + a, 6.745 + a, 0.05, 2.35, -0.16, -0.10)
            for z0, z1 in ((0.20, 0.85), (1.00, 2.15)):
                prism(LV, rett(6.38 + a, 6.665 + a, z0, z1), -0.11, -0.075)
        kit.ball(OT, 6.81, 1.10, -0.06, 0.028, 8)
        for s in (-1, 1):
            box(CO, *sorted((x + s * 0.45, x + s * 0.60)), -0.05, 2.35, -0.05, 0.035)
        box(CO, x - 0.60, x + 0.60, 2.35, 2.55, -0.05, 0.045)
        wedge(CO, x - 0.68, x + 0.68, [(-0.05, 2.55), (0.05, 2.55), (0.13, 2.63), (0.13, 2.67), (-0.05, 2.70)])
        box(CO, x - 0.55, x + 0.55, -0.2, 0.05, -0.16, 0.22)
        for x in (2.35, 4.45):
            vetrata(x, 0.45, 1.71, 2.80, -0.13, (0.5,), False)
            for s in (-1, 1):
                box(CO, *sorted((x + s * 0.45, x + s * 0.58)), 1.70, 2.80, -0.05, 0.035)
            box(CO, x - 0.58, x + 0.58, 2.80, 2.94, -0.05, 0.035)
            wedge(CO, x - 0.66, x + 0.66, [(-0.16, 1.58), (0.08, 1.58), (0.10, 1.66), (-0.16, 1.70)])
            for k in range(7):
                q = x - 0.40 + 0.1333 * k
                tube(FE, (q, 1.70, -0.03), (q, 2.80, -0.03), 0.0105, seg=5)
            for z in (1.98, 2.52):
                box(FE, x - 0.45, x + 0.45, z - 0.012, z + 0.012, -0.037, -0.023)
        for i, x in enumerate(FV):
            for s in (-1, 1):
                box(CO, *sorted((x + s * 0.50, x + s * 0.66)), 5.45, 7.00, -0.06, 0.025)
                if i != 1:                                             # persiane chiuse; quella di mezzo è aperta sul muro
                    box(PS, *sorted((x + s * 0.008, x + s * 0.50)), 5.46, 6.99, -0.10, -0.055)
                    box(LV, *sorted((x + s * 0.008, x + s * 0.06)), 5.46, 6.99, -0.10, -0.045)
                    box(LV, *sorted((x + s * 0.44, x + s * 0.50)), 5.46, 6.99, -0.10, -0.045)
                else:
                    box(PS, *sorted((x + s * 0.68, x + s * 1.17)), 5.46, 6.99, 0.02, 0.055)
                    for q in (0.70, 1.15):
                        box(LV, x + s * q - 0.03, x + s * q + 0.03, 5.46, 6.99, 0.015, 0.065)
            if i == 1:
                vetrata(x, 0.50, 5.46, 7.00, -0.11, (0.66,))
            box(CO, x - 0.66, x + 0.66, 7.00, 7.17, -0.06, 0.025)
            wedge(CO, x - 0.74, x + 0.74, [(-0.05, 7.17), (0.03, 7.17), (0.13, 7.26), (0.13, 7.30), (-0.05, 7.34)])
            wedge(CO, x - 0.74, x + 0.74, [(-0.16, 5.33), (0.09, 5.33), (0.11, 5.42), (-0.16, 5.45)])
        tube(TC, (8.75, 8.05, 0.06), (8.75, 0.02, 0.06), 0.050, seg=8)
        for z in (0.9, 2.9, 5.2, 7.2):
            box(FE, 8.68, 8.82, z - 0.02, z + 0.02, -0.02, 0.10)


def dietro():
    for x in (0.9, 4.2):
        box(PS, x - 0.45, x + 0.45, 6.56, 7.84, DR + 0.05, DR + 0.10)
        box(LV, x - 0.03, x + 0.03, 6.56, 7.84, DR + 0.04, DR + 0.10)
        box(CO, x - 0.55, x + 0.55, 6.43, 6.55, DR - 0.08, DR + 0.16)
    # sulla terrazza: la torretta della scala, la cisterna, l'antenna, il condizionatore
    x0, x1, d0, d1 = -1.30, 1.30, -8.55, -5.90
    box(IN, x0, x1, TETTO - 0.02, 10.75, d0, d1)
    box(CO, x0 - 0.07, x1 + 0.07, 10.75, 10.88, d0 - 0.07, d1 + 0.07)
    box(CO, -0.52, 0.52, TETTO, 10.72, d1 - 0.02, d1 + 0.05)
    box(LV, -0.40, 0.40, TETTO + 0.02, 10.60, d1 + 0.03, d1 + 0.07)
    for z0, z1 in ((8.80, 9.45), (9.62, 10.42)):
        prism(LV, rett(-0.30, 0.30, z0, z1), d1 + 0.06, d1 + 0.09)
    with qui(4.6, -7.4, 0):
        for s in (-0.55, 0.55):
            box(CO, s - 0.09, s + 0.09, TETTO, TETTO + 0.22, -0.40, 0.40)
        for a, b, r in ((-0.80, -0.70, 0.28), (-0.70, 0.70, 0.46), (0.70, 0.80, 0.28)):
            tube(GR, (a, TETTO + 0.68, 0), (b, TETTO + 0.68, 0), r if a > -0.75 else 0.20, r if a < 0.65 else 0.20, 16)
    tube(FE, (-1.0, 10.80, -8.2), (-1.0, 13.0, -8.2), 0.022, seg=6)
    for z, w in ((12.85, 0.55), (12.45, 0.42)):
        tube(GR, (-1.0 - w, z, -8.2), (-1.0 + w, z, -8.2), 0.012, seg=4)
        for k in range(7):
            q = -1.0 - w + 2 * w * k / 6
            tube(GR, (q, z, -8.2 - 0.20), (q, z, -8.2 + 0.20), 0.007, seg=4)
    with qui(-5.6, -7.9, 0):
        box(BI, -0.42, 0.42, TETTO + 0.12, TETTO + 0.74, -0.16, 0.16)
        kit.disc(GR, -0.10, TETTO + 0.43, 0.25, 0.15, 0.175, 16)
        for s in (-0.3, 0.3):
            box(GR, s - 0.04, s + 0.04, TETTO, TETTO + 0.13, -0.16, 0.16)


# ---- androne e scala ----------------------------------------------------------------------------------
def androne():
    r, b, zi, n = AX, 1.42, 2.80, 18                                   # volta a botte ribassata
    g = [(r * math.cos(t), zi + b * math.sin(t)) for t in (math.pi * i / n for i in range(n + 1))]
    for (p, z), (q, w) in zip(g, g[1:]):
        prism(MU, [(p, z), (q, w), (q, Z1 - 0.05), (p, Z1 - 0.05)], DI + 0.01, FI)
    for d in (-1.45, -3.60, SC + 0.02):                                # sottarchi di pietra coi loro pilastri
        for (p, z), (q, w) in zip(g, g[1:]):
            k = 0.93
            prism(CO, [(p * k, zi + (z - zi) * k), (q * k, zi + (w - zi) * k), (q, w), (p, z)], d - 0.17, d + 0.17)
        for s in (-1, 1):
            box(CO, *sorted((s * AX, s * AX * 0.93)), PAV, zi, d - 0.17, d + 0.17)
            box(CO, *sorted((s * AX, s * AX * 0.90)), zi - 0.10, zi + 0.01, d - 0.20, d + 0.20)
            box(ZO, *sorted((s * AX, s * AX * 0.915)), PAV, PAV + 0.25, d - 0.19, d + 0.19)
    # scala di pietra con la guida rossa
    a, p = 0.17, 0.28
    for i in range(NG):
        z, d = PAV + a * (i + 1), SC - p * i
        d1 = DI if i == NG - 1 else d - p
        box(CO, -AX, AX, z - a - 0.02, z - 0.035, d1, d)
        box(CO, -AX, AX, z - 0.035, z, d1, d + 0.025)
        box(GU, -0.62, 0.62, z - a, z - 0.036, d - 0.01, d + 0.010)
        box(GU, -0.62, 0.62, z - 0.02, z + 0.008, d1 + 0.01, d + 0.034)
        if i < NG - 1:
            tube(OT, (-0.68, z + 0.014, d1 + 0.018), (0.68, z + 0.014, d1 + 0.018), 0.009, seg=5)
    zt = PAV + a * NG
    box(CA, -AX, AX, zt - 0.1, Z1 - 0.06, DI - 0.01, DI + 0.02)
    for s in (-1, 1):                                                  # corrimano al muro
        c = lambda d, k=0.88: (s * (AX - 0.09), PAV + k + (SC - d) / p * a, d)
        tube(NO, c(SC + 0.10), c(SC - p * (NG - 1)), 0.028, seg=8)
        for d in (SC, SC - 1.2, SC - 2.4):
            tube(OT, c(d), (s * AX, c(d)[1] - 0.05, d), 0.010, seg=5)
    d = DI
    box(CO, -0.66, 0.66, zt, zt + 2.12, d, d + 0.05)                   # la porta di casa, in cima
    box(NO, -0.50, 0.50, zt, zt + 1.98, d + 0.03, d + 0.075)
    for sx in (-0.25, 0.25):
        for z0, z1 in ((0.15, 0.72), (0.88, 1.80)):
            prism(NO, rett(sx - 0.18, sx + 0.18, zt + z0, zt + z1), d + 0.07, d + 0.095)
    box(NO, -0.012, 0.012, zt, zt + 1.98, d + 0.07, d + 0.10)
    kit.ball(OT, 0.07, zt + 0.98, d + 0.12, 0.030, 8)
    targa(0, zt + 1.60, d + 0.09, 0.30, 0.10, (("PRIVATO", 0.045),))
    # cassette della posta, sedile di pietra, targhe, lanterna, aspidistre
    with qui(AX, 0, -90):                                              # muro di destra: qui x = d
        box(NO, -4.92, -4.02, PAV + 1.05, PAV + 1.65, 0.0, 0.16)
        for i in range(3):
            for j in range(2):
                x0, z0 = -4.90 + 0.29 * i, PAV + 1.07 + 0.285 * j
                box(OT, x0 + 0.01, x0 + 0.275, z0 + 0.01, z0 + 0.27, 0.155, 0.168)
                box(BU, x0 + 0.05, x0 + 0.235, z0 + 0.20, z0 + 0.225, 0.165, 0.171)
                box(CT, x0 + 0.07, x0 + 0.215, z0 + 0.12, z0 + 0.155, 0.165, 0.171)
        for k, (x, g) in enumerate(((-4.79, 0.0), (-4.75, 0.01), (-4.50, 0.0))):       # buste che non ci entrano più
            box(CT, x - 0.07, x + 0.09, PAV + 1.27 + (0 if k < 2 else 0.285) + g, PAV + 1.276 + (0 if k < 2 else 0.285) + g, 0.10, 0.24 + 0.02 * k)
        targa(DP1 + 0.42, PAV + 1.62, 0.0, 0.42, 0.17, (("SALA D'ATTESA", 0.045),))
    with qui(-AX, 0, 90):                                              # muro di sinistra: qui x = -d
        targa(-DP1 - 0.42, PAV + 1.62, 0.0, 0.42, 0.24, (("STUDIO", 0.055), ("bussare", 0.040)))
        box(CO, 3.80, 4.62, PAV + 0.36, PAV + 0.46, 0.0, 0.42)
        for x in (3.87, 4.39):
            box(CO, x, x + 0.16, PAV, PAV + 0.37, 0.0, 0.36)
        box(CO, 3.95, 4.85, PAV + 1.15, PAV + 1.85, 0.0, 0.03)         # lapide coi regolamenti del palazzo
        for k, t in enumerate(("È VIETATO", "SPUTARE PER TERRA", "E SOSTARE", "SENZA APPUNTAMENTO")):
            kit.inscription(t, 4.00, 4.80, PAV + 1.71 - 0.14 * k, 0.062, 0.034, LT, 2)
    for s in (-1, 1):
        aspidistra(s * 1.50, SC + 0.33, 0.20 + 0.01 * s, 7 + s)
    lanterna(0, 3.05, -2.55, 4.20)


def lanterna(x, z, d, alto):
    tube(FE, (x, z + 0.42, d), (x, alto, d), 0.008, seg=4)
    lathe(FE, x, d, z + 0.36, [(0.0, 0.15), (0.03, 0.15), (0.08, 0.05), (0.12, 0.02)], seg=6)
    lathe(BI, x, d, z + 0.02, [(0.0, 0.085), (0.34, 0.120)], seg=6)
    for k in range(6):
        a = math.pi * k / 3
        tube(FE, (x + 0.092 * math.cos(a), z, d + 0.092 * math.sin(a)), (x + 0.130 * math.cos(a), z + 0.37, d + 0.130 * math.sin(a)), 0.009, seg=4)
    lathe(FE, x, d, z - 0.04, [(0.0, 0.02), (0.03, 0.10), (0.06, 0.095)], seg=6)


def aspidistra(x, d, r, seme, z=PAV, alte=0.62, n=22):
    rnd = random.Random(seme)
    lathe(TC, x, d, z, [(0.0, r * 0.68), (r * 1.5, r * 0.98), (r * 1.5, r * 1.12), (r * 1.85, r * 1.14), (r * 1.85, r * 0.98), (r * 1.70, r * 0.95)], seg=14)
    for k in range(n):
        a, q, h = 2 * math.pi * k / n * 2.6, rnd.uniform(0.35, 1.25), alte * rnd.uniform(0.7, 1.1)
        u = (math.cos(a), math.sin(a))
        zt, c = z + r * 1.72, r * 0.45
        p0, p1, p2 = [(x + u[0] * e, zt + v, d + u[1] * e) for e, v in ((c * 0.5, 0.0), (c * 0.5 + q * 0.10, h * 0.62), (c * 0.5 + q * 0.34, h * (1.05 - 0.28 * q)))]
        foglia(FO, p0, p2, 0.040, (u[0] * 0.8, 0.6, u[1] * 0.8), 0.05)
        tube(FO, p0, p1, 0.004, seg=3)


# ---- mobili -----------------------------------------------------------------------------------------------
def zampe(mat, x0, x1, d0, d1, z0, z1, r=0.02, r1=None):
    for x in (x0, x1):
        for d in (d0, d1):
            tube(mat, (x, z0, d), (x, z1, d), r1 or r, r, seg=6)


def cassetto(x0, x1, z0, z1, d, mat=None):
    mat = mat or NO
    box(mat, x0, x1, z0, z1, d - 0.005, d + 0.014)
    kit.ball(OT, (x0 + x1) / 2, (z0 + z1) / 2, d + 0.026, 0.013, 6)


def scrivania():
    """la scrivania di Carrozzo: due cassettiere, piano di cuoio verde col filo d'oro. L'avvocato sta con le spalle ai codici."""
    with qui(-5.30, -3.55, 0):
        for s in (-1, 1):
            a, b = sorted((s * 0.98, s * 0.46))
            box(NO, a, b, PAV + 0.06, PAV + 0.72, -0.42, 0.42)
            box(NO, a - 0.02, b + 0.02, PAV, PAV + 0.07, -0.44, 0.44)
            for z0, z1 in ((0.10, 0.36), (0.39, 0.53), (0.56, 0.69)):
                with qui(-5.30, -3.55, 180):
                    cassetto(-b + 0.03, -a - 0.03, PAV + z0, PAV + z1, 0.42)
            prism(NO, rett(a + 0.05, b - 0.05, PAV + 0.14, PAV + 0.65), 0.42, 0.435)
        box(NO, -0.47, 0.47, PAV + 0.30, PAV + 0.72, 0.36, 0.40)
        prism(NO, rett(-0.40, 0.40, PAV + 0.36, PAV + 0.66), 0.395, 0.415)
        z = PAV + 0.78
        wedge(NO, -1.05, 1.05, [(-0.50, z - 0.06), (0.50, z - 0.06), (0.52, z - 0.035), (0.52, z), (-0.52, z), (-0.52, z - 0.035)])
        box(OT, -0.88, 0.88, z - 0.01, z + 0.002, -0.37, 0.37)
        box(VP, -0.865, 0.865, z - 0.01, z + 0.004, -0.355, 0.355)
        z += 0.004
        # lampada da banchiere
        lathe(OT, -0.72, 0.14, z, [(0.0, 0.085), (0.015, 0.085), (0.03, 0.03), (0.05, 0.014), (0.34, 0.012), (0.36, 0.02)], seg=12)
        n = 10
        g = [(0.085 * math.cos(math.pi * i / n), 0.085 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        wedge(VP, -0.86, -0.58, [(0.14 + a, z + 0.30 + b) for a, b in g] + [(0.14 + a * 0.86, z + 0.30 + b * 0.86) for a, b in g[::-1]])
        tube(BI, (-0.82, z + 0.33, 0.14), (-0.62, z + 0.33, 0.14), 0.016, seg=6)
        # pratiche, buste, penna, telefono, bilancia, portatile
        for x, d, n, g in ((0.62, 0.10, 6, 6), (0.33, 0.22, 3, -9), (-0.42, 0.20, 4, 12)):
            zz = z
            for k in range(n):
                with qui(-5.30 + x, -3.55 + d, g + RND.uniform(-7, 7)):
                    h = RND.uniform(0.018, 0.045)
                    box((TD, PE, CT, VP, TD, GR)[(k + n) % 6], -0.16, 0.16, zz, zz + h, -0.12, 0.12)
                    box(CT, -0.150, 0.152, zz + 0.003, zz + h - 0.003, -0.123, 0.123)
                    zz += h
        with qui(-5.30 + 0.02, -3.55 - 0.10, 180):
            box(GR, -0.17, 0.17, z, z + 0.016, -0.12, 0.12)
            wedge(GR, -0.17, 0.17, [(-0.12, z + 0.012), (-0.18, z + 0.225), (-0.188, z + 0.222), (-0.128, z + 0.010)])
            wedge(VT, -0.155, 0.155, [(-0.122, z + 0.026), (-0.176, z + 0.214), (-0.170, z + 0.216), (-0.116, z + 0.028)])
        with qui(-5.30 + 0.78, -3.55 - 0.24, 20):
            wedge(BU, -0.10, 0.10, [(-0.09, z), (0.09, z), (0.09, z + 0.03), (-0.05, z + 0.07), (-0.09, z + 0.07)])
            tube(BU, (-0.10, z + 0.092, -0.06), (0.10, z + 0.092, -0.06), 0.018, seg=6)
        tube(OT, (-0.10, z + 0.012, 0.24), (0.04, z + 0.012, 0.27), 0.006, seg=5)
        with qui(-5.30 - 0.12, -3.55 + 0.40, 0):                      # il cavalierino col nome, verso i clienti
            wedge(NO, -0.14, 0.14, [(-0.02, z), (0.05, z), (0.0, z + 0.07), (-0.02, z + 0.07)])
            wedge(OT, -0.125, 0.125, [(0.047, z + 0.008), (0.051, z + 0.008), (0.007, z + 0.062), (0.003, z + 0.062)])
        x, d = 0.10, 0.27                                              # la bilancia della giustizia, un piatto più basso
        lathe(OT, x, d, z, [(0.0, 0.06), (0.02, 0.055), (0.03, 0.015), (0.27, 0.010), (0.29, 0.02), (0.31, 0.006)], seg=10)
        a, b = (x - 0.14, z + 0.31, d), (x + 0.14, z + 0.255, d)
        tube(OT, a, b, 0.006, seg=5)
        for p, h in ((a, 0.13), (b, 0.13)):
            for e in (-0.04, 0.04):
                tube(OT, p, (p[0] + e, p[1] - h, d), 0.0022, seg=3)
            lathe(OT, p[0], d, p[1] - h - 0.012, [(0.0, 0.022), (0.012, 0.050), (0.015, 0.050), (0.008, 0.01)], seg=10)


def poltrona(x, d, az):
    """poltrona direzionale di cuoio, girevole."""
    q = [("b", (0, 0.50, 0.02), (0.24, 0.045, 0.23)), ("b", (0, 0.82, -0.235), (0.22, 0.30, 0.035)), ("b", (0, 1.16, -0.27), (0.17, 0.10, 0.035)),
         ("c", (-0.20, 0.55, 0.20), (0.20, 0.55, 0.20), 0.035, 0.035)]
    q += [("c", (-0.18, z, -0.195 - 0.05 * (z - 0.6)), (0.18, z, -0.195 - 0.05 * (z - 0.6)), 0.032, 0.032) for z in (0.62, 0.73, 0.84, 0.95, 1.06, 1.17)]
    for s in (-1, 1):
        q += [("c", (s * 0.28, 0.70, -0.20), (s * 0.28, 0.70, 0.16), 0.034, 0.034), ("c", (s * 0.28, 0.70, 0.16), (s * 0.27, 0.50, 0.14), 0.026, 0.026), ("c", (s * 0.28, 0.70, -0.20), (s * 0.20, 0.72, -0.24), 0.03, 0.03)]
    metti(PE, scultura.scolpisci("poltrona_avvocato", q, 0.016, 1900, 1), x, PAV, d, 1.0, az)
    with qui(x, d, az):
        tube(FE, (0, PAV + 0.10, 0), (0, PAV + 0.47, 0), 0.030, seg=8)
        for k in range(5):
            a = 2 * math.pi * k / 5
            tube(FE, (0, PAV + 0.12, 0), (0.30 * math.cos(a), PAV + 0.07, 0.30 * math.sin(a)), 0.022, 0.016, 6)
            kit.ball(BU, 0.30 * math.cos(a), PAV + 0.032, 0.30 * math.sin(a), 0.032, 6)


def sedia(x, d, az, imb, legno):
    with qui(x, d, az):
        z = PAV
        zampe(legno, -0.20, 0.20, 0.19, 0.19, z, z + 0.44, 0.020, 0.015)
        for s in (-1, 1):
            linea(legno, [(s * 0.20, z, -0.24), (s * 0.20, z + 0.44, -0.20), (s * 0.19, z + 0.94, -0.28)], 0.018, 6)
        box(legno, -0.225, 0.225, z + 0.40, z + 0.44, -0.21, 0.215)
        wedge(imb, -0.215, 0.215, [(-0.20, z + 0.44), (0.21, z + 0.44), (0.20, z + 0.485), (0.0, z + 0.50), (-0.18, z + 0.485)])
        wedge(imb, -0.17, 0.17, [(-0.235, z + 0.60), (-0.205, z + 0.60), (-0.245, z + 0.90), (-0.275, z + 0.90)])
        wedge(legno, -0.21, 0.21, [(-0.285, z + 0.90), (-0.245, z + 0.90), (-0.255, z + 0.97), (-0.295, z + 0.97)])


def scaffale(x0, x1, z0, z1, ripiani, prof, campate, base=0.0):
    """scaffale contro il muro: qui x lungo il muro, d in fuori. base = alto degli sportelli sotto."""
    box(NO, x0, x1, z0, z1, 0.0, 0.02)
    for k in range(campate + 1):
        x = x0 + (x1 - x0) * k / campate
        box(NO, x - 0.022, x + 0.022, z0, z1, 0.0, prof)
    for z in ripiani:
        box(NO, x0, x1, z - 0.026, z, 0.01, prof - 0.012)
    wedge(NO, x0 - 0.04, x1 + 0.04, [(0.0, z1), (prof, z1), (prof + 0.05, z1 + 0.07), (prof + 0.05, z1 + 0.10), (0.0, z1 + 0.10)])
    box(NO, x0 - 0.02, x1 + 0.02, z0, z0 + 0.09, 0.0, prof + 0.02)
    if base:
        box(NO, x0 - 0.02, x1 + 0.02, z0 + base - 0.04, z0 + base, 0.0, prof + 0.10)
        box(NO, x0, x1, z0 + 0.05, z0 + base - 0.03, 0.02, prof + 0.06)
        n = campate * 2
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n + 0.035, x0 + (x1 - x0) * (k + 1) / n - 0.035
            prism(NO, rett(a, b, z0 + 0.13, z0 + base - 0.09), prof + 0.055, prof + 0.075)
            prism(NO, rett(a + 0.06, b - 0.06, z0 + 0.19, z0 + base - 0.15), prof + 0.07, prof + 0.088)
            kit.ball(OT, b - 0.03 if k % 2 == 0 else a + 0.03, z0 + base * 0.55, prof + 0.09, 0.012, 6)


def codici():
    """la libreria dei codici dietro la scrivania: file di libri tutti uguali, qualcuno fuori posto."""
    x0, x1, z0 = -7.45, -2.75, PAV
    rip = [0.96 + 0.32 * k for k in range(6)]                          # passo 0,32: è quello delle righe nella texture dei libri
    with qui(0, DS, 0):
        scaffale(x0, x1, z0, rip[-1] + 0.0, rip[:-1], 0.30, 5, rip[0] - z0)
        w = (x1 - x0) / 5
        for j, z in enumerate(rip[:-1]):
            for k in range(5):
                a, fine = x0 + w * k + 0.03, x0 + w * (k + 1) - 0.03
                while a < fine - 0.05:
                    b = min(fine, a + RND.choice((0.16, 0.24, 0.32, 0.40)))
                    if RND.random() < 0.13:                            # qui i libri sono sdraiati
                        h = RND.uniform(0.07, 0.16)
                        box(PE if RND.random() < 0.5 else VP, a, b, z, z + h, 0.04, 0.26)
                        box(CT, a + 0.005, b + 0.0, z + 0.008, z + h - 0.008, 0.05, 0.264)
                    else:
                        box(LB, a, b, z, z + RND.uniform(0.225, 0.275), 0.03, RND.uniform(0.23, 0.265))
                    a = b


def cornice_quadro(x, z, w, h, mat, dentro, sp=0.035, t=0.045):
    """quadro appeso: qui d = 0 è il muro."""
    box(dentro, x - w / 2, x + w / 2, z - h / 2, z + h / 2, 0.0, sp * 0.5)
    for a, b, c, e in ((x - w / 2 - t, x + w / 2 + t, z - h / 2 - t, z - h / 2), (x - w / 2 - t, x + w / 2 + t, z + h / 2, z + h / 2 + t),
                       (x - w / 2 - t, x - w / 2, z - h / 2, z + h / 2), (x + w / 2, x + w / 2 + t, z - h / 2, z + h / 2)):
        box(mat, a, b, c, e, 0.0, sp)


MX, MZ, TX, TD_ = -3.05, 2.02, -5.30, -3.05                            # centro della mappa (d, z) e del tappeto (x, d)


def studio():
    scultura.volta_stella(MU, SX0, SX1, DS, FI, 2.62, Z1 - 0.05, 1.62)
    codici()
    scrivania()
    poltrona(-5.30, -4.42, 0)
    sedia(-5.92, -2.42, 186, PE, NO)
    sedia(-4.72, -2.36, 170, PE, NO)
    box(TE, TX - 1.55, TX + 1.55, PAV - 0.01, PAV + 0.012, TD_ - 1.05, TD_ + 1.05)
    for s in (-1, 1):                                                  # frange
        for k in range(26):
            q = TD_ - 1.03 + 2.06 * k / 25
            box(CT, *sorted((TX + s * 1.55, TX + s * 1.61)), PAV, PAV + 0.005, q - 0.012, q + 0.012)
    # muro di sinistra (levante): credenza coi liquori, mappa del catasto, pendolo
    with qui(SX0, 0, 90):                                              # qui x = -d, d verso la stanza
        a, b = 2.15, 3.95
        box(NO, a, b, PAV + 0.10, PAV + 0.90, 0.0, 0.42)
        box(NO, a - 0.03, b + 0.03, PAV + 0.90, PAV + 0.94, 0.0, 0.46)
        box(NO, a - 0.02, b + 0.02, PAV, PAV + 0.11, 0.0, 0.40)
        for k in range(3):
            p, q = a + 0.6 * k + 0.03, a + 0.6 * (k + 1) - 0.03
            prism(NO, rett(p, q, PAV + 0.16, PAV + 0.66), 0.415, 0.435)
            prism(NO, rett(p + 0.07, q - 0.07, PAV + 0.23, PAV + 0.59), 0.43, 0.45)
            cassetto(p, q, PAV + 0.70, PAV + 0.86, 0.425)
        z = PAV + 0.94
        lathe(OT, 2.62, 0.22, z, [(0.0, 0.20), (0.012, 0.21), (0.018, 0.21), (0.012, 0.19)], seg=16)
        for x, d, r, h, m in ((2.56, 0.18, 0.045, 0.20, PE), (2.70, 0.25, 0.040, 0.24, VP), (2.60, 0.31, 0.022, 0.07, BI), (2.68, 0.13, 0.022, 0.07, BI)):
            lathe(m, x, d, z + 0.014, [(0.0, r), (h * 0.60, r), (h * 0.75, r * 0.4), (h, r * 0.38), (h, r * 0.55), (h * 1.08, r * 0.5)] if h > 0.1 else [(0.0, r * 0.9), (h, r)], seg=10)
        with qui(SX0 + 0.22, -3.62, 78):                               # la foto in cornice, girata verso la stanza
            wedge(OT, -0.10, 0.10, [(0.0, z), (0.012, z), (-0.045, z + 0.24), (-0.057, z + 0.24)])
            wedge(CT, -0.08, 0.08, [(0.010, z + 0.02), (0.014, z + 0.02), (-0.040, z + 0.22), (-0.044, z + 0.22)])
        cornice_quadro(-MX, MZ, 1.46, 0.96, OT, MP)
        x = 4.62                                                       # pendolo
        box(NO, x - 0.24, x + 0.24, PAV, PAV + 0.42, 0.0, 0.26)
        box(NO, x - 0.17, x + 0.17, PAV + 0.42, PAV + 1.50, 0.0, 0.20)
        box(BU, x - 0.11, x + 0.11, PAV + 0.52, PAV + 1.40, 0.19, 0.205)
        tube(OT, (x, PAV + 1.36, 0.215), (x + 0.03, PAV + 0.78, 0.215), 0.006, seg=4)
        kit.disc(OT, x + 0.033, PAV + 0.72, 0.065, 0.205, 0.222, 14)
        box(NO, x - 0.23, x + 0.23, PAV + 1.50, PAV + 2.02, 0.0, 0.25)
        kit.disc(BI, x, PAV + 1.76, 0.165, 0.245, 0.256, 20)
        kit.arch_band(OT, x, PAV + 1.76, 0.18, 0.18, 0.02, 0.245, 0.262, 20, 0, 2 * math.pi)
        for g, q in ((100, 0.13), (35, 0.09)):
            tube(BU, (x, PAV + 1.76, 0.26), (x + q * math.cos(math.radians(g)), PAV + 1.76 + q * math.sin(math.radians(g)), 0.26), 0.006, seg=4)
        prism(NO, [(x - 0.27, PAV + 2.02), (x + 0.27, PAV + 2.02), (x + 0.27, PAV + 2.07), (x, PAV + 2.24), (x - 0.27, PAV + 2.07)], 0.0, 0.27)
    # muro di destra: cassaforte, diplomi, schedario
    with qui(SX1, 0, -90):                                             # qui x = d
        x = -1.10
        box(VP, x - 0.36, x + 0.36, PAV + 0.05, PAV + 1.15, 0.02, 0.62)
        box(FE, x - 0.33, x + 0.33, PAV, PAV + 0.06, 0.05, 0.59)
        prism(VP, rett(x - 0.29, x + 0.29, PAV + 0.12, PAV + 1.08), 0.62, 0.645)
        kit.disc(OT, x - 0.10, PAV + 0.70, 0.055, 0.64, 0.675, 14)
        for k in range(3):
            a = math.pi * k / 3 + 0.3
            tube(OT, (x + 0.12 - 0.09 * math.cos(a), PAV + 0.70 - 0.09 * math.sin(a), 0.675), (x + 0.12 + 0.09 * math.cos(a), PAV + 0.70 + 0.09 * math.sin(a), 0.675), 0.009, seg=5)
        kit.disc(OT, x + 0.12, PAV + 0.70, 0.030, 0.64, 0.690, 10)
        for z in (PAV + 0.25, PAV + 0.95):
            tube(FE, (x + 0.31, z - 0.06, 0.63), (x + 0.31, z + 0.06, 0.63), 0.022, seg=8)
        for q, z, w, h in ((-1.42, 1.98, 0.36, 0.48), (-0.90, 2.06, 0.46, 0.34), (-0.90, 1.62, 0.30, 0.24)):
            cornice_quadro(q, z, w, h, OT, CT, 0.03, 0.03)
            for k in range(4):
                box(LT, q - w * (0.18 + 0.05 * (k % 3)), q + w * (0.18 + 0.05 * (k % 3)), z + h * (0.24 - 0.15 * k) - 0.006, z + h * (0.24 - 0.15 * k) + 0.006, 0.012, 0.0165)
            kit.disc(PE, q + w * 0.28, z - h * 0.30, 0.022, 0.012, 0.020, 10)
        for x in (-4.52,):
            box(GR, x - 0.24, x + 0.24, PAV, PAV + 1.34, 0.0, 0.50)
            for k in range(4):
                fuori = 0.24 if (x < -4 and k == 2) else 0.0           # un cassetto rimasto aperto
                z0 = PAV + 0.05 + 0.32 * k
                box(GR, x - 0.215, x + 0.215, z0, z0 + 0.295, 0.45, 0.515 + fuori)
                box(OT, x - 0.05, x + 0.05, z0 + 0.13, z0 + 0.16, 0.51 + fuori, 0.535 + fuori)
                box(CT, x - 0.06, x + 0.06, z0 + 0.20, z0 + 0.245, 0.51 + fuori, 0.519 + fuori)
                if fuori:
                    for q in range(5):
                        box((TD, CT, PE)[q % 3], x - 0.19, x + 0.19, z0 + 0.10, z0 + 0.315 - 0.01 * (q % 2), 0.53 + 0.035 * q, 0.548 + 0.035 * q)
        cornice_quadro(-4.52, 2.16, 0.62, 0.46, OT, VD, 0.03, 0.05)
    # divano sotto la finestra, tende
    q = [("b", (0, 0.32, 0.10), (0.78, 0.10, 0.30)), ("b", (0, 0.60, -0.26), (0.80, 0.20, 0.07)), ("b", (0, 0.17, 0.06), (0.80, 0.06, 0.32)), ("c", (-0.84, 0.76, -0.24), (0.84, 0.76, -0.24), 0.075, 0.075)]
    for s in (-1, 1):
        q += [("b", (s * 0.86, 0.36, 0.06), (0.075, 0.24, 0.33)), ("c", (s * 0.87, 0.62, -0.26), (s * 0.87, 0.62, 0.38), 0.085, 0.085), ("u", (s * 0.39, 0.45, 0.10), (0.38, 0.075, 0.30))]
    with qui(0, 0, 0):
        metti(PE, scultura.scolpisci("divano_avvocato", q, 0.024, 2000, 1), -XF, PAV, FI - 0.42, 1.0, 180)
    zampe(NO, -XF - 0.80, -XF + 0.80, FI - 0.68, FI - 0.18, PAV, PAV + 0.13, 0.025)
    tendaggio(-XF)
    lampadario(-5.0, 2.80, -2.75, 4.18)


def tendaggio(x):
    with qui(x, FI, 180):                                              # guarda dentro la stanza
        tube(OT, (-1.02, 3.22, 0.09), (1.02, 3.22, 0.09), 0.016, seg=6)
        for s in (-1, 1):
            kit.ball(OT, s * 1.05, 3.22, 0.09, 0.035, 8)
            n = 13
            su = [(s * (0.60 + 0.40 * i / (n - 1)), 0.09 + 0.032 * math.sin(i * math.pi / 2)) for i in range(n)]
            giu = [(s * (0.78 + 0.22 * i / (n - 1)), 0.09 + 0.028 * math.sin(i * math.pi / 2)) for i in range(n)]
            for (ga, za), (gb, zb) in (((su, 3.21), (giu, 2.05)), ((giu, 2.05), (su, 1.05))):
                v = [kit.P(a, za, b) for a, b in ga] + [kit.P(a, zb, b) for a, b in gb] + [kit.P(a, za, b - 0.02) for a, b in ga] + [kit.P(a, zb, b - 0.02) for a, b in gb]
                f = []
                for i in range(n - 1):
                    f += [[i, i + 1, n + i + 1, n + i], [2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1]]
                f += [[0, n, 3 * n, 2 * n], [n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1], list(range(n)) + list(range(3 * n - 1, 2 * n - 1, -1)), list(range(n, 2 * n)) + list(range(4 * n - 1, 3 * n - 1, -1))]
                kit.add(GU, v, f)
            box(OT, *sorted((s * 0.77, s * 1.01)), 2.02, 2.08, 0.045, 0.135)


def lampadario(x, z, d, alto):
    tube(OT, (x, z + 0.3, d), (x, alto, d), 0.007, seg=4)
    lathe(OT, x, d, z, [(0.0, 0.015), (0.03, 0.045), (0.07, 0.05), (0.11, 0.02), (0.18, 0.018), (0.22, 0.05), (0.27, 0.035), (0.32, 0.012)], seg=10)
    for k in range(6):
        a = math.pi * k / 3
        u = (math.cos(a), math.sin(a))
        linea(OT, [(x + u[0] * r, z + h, d + u[1] * r) for r, h in ((0.03, 0.08), (0.14, 0.01), (0.27, 0.03), (0.34, 0.12))], 0.010, 5)
        c = (x + u[0] * 0.34, d + u[1] * 0.34)
        lathe(OT, *c, z + 0.12, [(0.0, 0.012), (0.012, 0.042), (0.020, 0.040)], seg=8)
        cyl(CT, *c, z + 0.135, z + 0.21, 0.011, seg=6)
        lathe(BI, *c, z + 0.205, [(0.0, 0.008), (0.02, 0.017), (0.05, 0.010), (0.07, 0.002)], seg=6)


def attesa():
    scultura.volta_stella(MU, WX0, WX1, DS, FI, 2.62, Z1 - 0.05, 1.62)
    # la scrivania della segretaria
    with qui(5.55, -4.15, 0):
        z = PAV + 0.74
        box(NO, -0.80, 0.80, z - 0.035, z, -0.36, 0.36)
        for s in (-1, 1):
            box(NO, *sorted((s * 0.78, s * 0.74)), PAV, z - 0.03, -0.33, 0.33)
        box(NO, -0.75, 0.75, PAV + 0.12, z - 0.03, 0.28, 0.31)
        box(GR, 0.36, 0.73, PAV + 0.10, z - 0.04, -0.33, 0.24)
        # video, tastiera, stampante, telefono, carte
        with qui(5.55 - 0.10, -4.15 + 0.05, 165):
            box(BU, -0.24, 0.24, z + 0.12, z + 0.44, -0.03, 0.015)
            box(VT, -0.22, 0.22, z + 0.145, z + 0.42, 0.012, 0.020)
            box(BU, -0.03, 0.03, z, z + 0.16, -0.05, -0.02)
            box(BU, -0.12, 0.12, z, z + 0.012, -0.12, 0.08)
            box(BI, -0.22, 0.22, z, z + 0.018, 0.17, 0.30)
        box(BI, 0.40, 0.76, z, z + 0.17, -0.18, 0.20)
        box(CT, 0.45, 0.71, z + 0.17, z + 0.19, -0.10, 0.10)
        box(GR, 0.45, 0.71, z + 0.06, z + 0.085, 0.19, 0.30)
        wedge(BI, -0.68, -0.50, [(-0.10, z), (0.08, z), (0.08, z + 0.03), (-0.06, z + 0.065), (-0.10, z + 0.065)])
        for k in range(4):
            box((TD, CT, VP, CT)[k], -0.72 + 0.01 * k, -0.46 + 0.01 * k, z + 0.022 * k, z + 0.022 * k + 0.02, 0.12, 0.31)
    sedia(5.45, -4.83, 0, GR, FE)
    # scaffale dei faldoni sul muro di fondo
    r = random.Random(5)
    with qui(0, DS, 0):
        rip = [PAV + 0.42 + 0.42 * k for k in range(5)]
        scaffale(2.45, 4.35, PAV, rip[-1] + 0.02, [PAV + 0.10] + rip[:-1], 0.34, 2)
        for z in [PAV + 0.10] + rip[:-1]:
            for m in (2.45, 3.40):
                x = m + 0.035
                while x < m + 0.86:
                    w = r.choice((0.075, 0.075, 0.10))
                    if r.random() < 0.90:
                        box(r.choice((VP, PE, GR, GR, TD)), x, x + w - 0.006, z, z + 0.30, 0.03, 0.29)
                        box(CT, x + 0.012, x + w - 0.018, z + 0.14, z + 0.25, 0.285, 0.293)
                        kit.disc(BU, x + w / 2 - 0.003, z + 0.06, 0.014, 0.285, 0.294, 6)
                    x += w
    # le sedie di chi aspetta, il tavolino, l'orologio
    for k in range(4):
        sedia(WX1 - 0.40, -3.22 + 0.62 * k, 270 + r.uniform(-4, 4), VP, NO)
    with qui(5.15, -2.05, 4):
        z = PAV + 0.42
        zampe(NO, -0.24, 0.24, -0.46, 0.46, PAV, z - 0.02, 0.022, 0.016)
        box(NO, -0.29, 0.29, z - 0.03, z, -0.52, 0.52)
        for k, (x, d, g, m) in enumerate(((0.02, -0.26, 12, GU), (-0.02, -0.24, -8, BI), (0.0, 0.08, 25, VP), (0.03, 0.10, 4, TD), (-0.05, 0.36, -14, GU))):
            with qui(5.15 + x, -2.05 + d, 90 + g):
                box(m, -0.14, 0.14, z + 0.004 * (k % 2), z + 0.006 + 0.004 * (k % 2), -0.10, 0.10)
                box(CT, -0.09, 0.09, z + 0.004 * (k % 2) + 0.004, z + 0.007 + 0.004 * (k % 2), 0.045, 0.075)
    with qui(WX1, 0, -90):                                             # qui x = d, d verso la stanza
        cornice_quadro(-4.52 + 1.20, 1.62, 0.70, 0.46, NO, VD, 0.03, 0.05)
        kit.disc(BI, -1.30, 2.10, 0.17, 0.0, 0.035, 20)
        kit.arch_band(FE, -1.30, 2.10, 0.185, 0.185, 0.022, 0.0, 0.045, 20, 0, 2 * math.pi)
        for g, q in ((60, 0.13), (150, 0.085)):
            tube(BU, (-1.30, 2.10, 0.040), (-1.30 + q * math.cos(math.radians(g)), 2.10 + q * math.sin(math.radians(g)), 0.040), 0.006, seg=4)
    # la bacheca delle aste sul muro dell'androne
    with qui(WX0, 0, 90):                                              # qui x = -d
        cornice_quadro(4.05, 1.72, 1.30, 0.92, NO, TC, 0.03, 0.045)
        kit.inscription("ASTE GIUDIZIARIE", 3.55, 4.55, 2.10, 0.075, 0.019, CT, 2)
        for k in range(8):
            x, z = 3.58 + 0.31 * (k % 4), 1.86 - 0.36 * (k // 4) + r.uniform(-0.02, 0.02)
            w = 0.115
            box(CT, x - w, x + w, z - 0.15, z + 0.13, 0.016, 0.020 + 0.002 * (k % 3))
            for j in range(5):
                q = r.uniform(0.05, 0.10)
                box(LT, x - q, x + q, z + 0.08 - 0.045 * j - 0.005, z + 0.08 - 0.045 * j + 0.005, 0.018, 0.0225 + 0.002 * (k % 3))
            kit.disc(GU, x, z + 0.115, 0.010, 0.02, 0.034, 6)
        kit.inscription("AGGIUDICATO", 3.62, 3.86, 1.80, 0.040, 0.027, GU, 2)
        # portaombrelli e distributore dell'acqua
    lathe(OT, 2.45, -3.42, PAV, [(0.0, 0.10), (0.02, 0.12), (0.50, 0.12), (0.52, 0.13), (0.52, 0.115), (0.10, 0.105)], seg=12)
    for k, (a, m) in enumerate(((0.05, BU), (-0.06, VP))):
        tube(m, (2.45 - a * 0.5, PAV + 0.10, -3.42 + a * 0.4), (2.45 + a, PAV + 0.70, -3.42 - a * 0.6), 0.012, 0.034, 6)
        tube(NO, (2.45 + a, PAV + 0.70, -3.42 - a * 0.6), (2.45 + a * 1.25, PAV + 0.86, -3.42 - a * 0.8), 0.012, seg=6)
    with qui(2.55, FI - 0.30, 180):
        box(BI, -0.16, 0.16, PAV, PAV + 0.98, -0.16, 0.16)
        box(GR, -0.11, 0.11, PAV + 0.62, PAV + 0.84, 0.15, 0.165)
        for s in (-0.05, 0.05):
            box(BU if s < 0 else GU, s - 0.018, s + 0.018, PAV + 0.78, PAV + 0.81, 0.16, 0.20)
        lathe(GR, 0, 0, PAV + 0.98, [(0.0, 0.05), (0.04, 0.10), (0.08, 0.135), (0.20, 0.135), (0.22, 0.128), (0.24, 0.135), (0.36, 0.135), (0.40, 0.10)], seg=14)
    aspidistra(6.62, FI - 0.42, 0.22, 21, alte=1.05, n=34)
    tendaggio(XF)
    lathe(OT, 4.62, -2.75, 3.50, [(0.0, 0.03), (0.02, 0.09), (0.05, 0.09), (0.07, 0.015), (0.70, 0.010)], seg=10)
    lathe(BI, 4.62, -2.75, 3.24, [(0.0, 0.02), (0.03, 0.10), (0.10, 0.155), (0.18, 0.15), (0.25, 0.09), (0.28, 0.07)], seg=14)


def porte_interne():
    """le due porte dall'androne: aperte verso le stanze."""
    q = ((0.35, 0.95), (1.10, 2.25))
    with qui(0, 0, 0):
        anta(SX1 - 0.07, DP0 + 0.01, 0.96, PAV + 0.01, HP - 0.01, 97, 1, q)        # aperte contro il muro
        anta(WX0 + 0.07, DP1 - 0.01, 0.96, PAV + 0.01, HP - 0.01, -83, 1, q)


# ---- collisioni ------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *q: box(MU, *q)
    for x0, x1 in ((XE, -RP), (RP, L)):
        b(x0, x1, -0.45, ALTO, FI, F + 0.05)
    b(-RP, RP, ZP + 0.95, ALTO, FI, F)
    b(XE, XR, -0.45, ALTO, DR, DI)
    b(XE, SX0, -0.45, ALTO, DI, FI)
    with fianco():
        b(0.0, LF, -0.45, ALTO, -0.35, 0.03)
    b(WX1, WX1 + 0.24, -0.1, Z1, DS, FI)
    for a, c in ((SX0, SX1), (WX0, WX1)):
        b(a, c, -0.1, Z1, DS - 0.2, DS)
    for s in (-1, 1):
        q = sorted((s * AX, s * (AX + MI)))
        b(*q, -0.1, Z1, DP1, FI)
        b(*q, -0.1, Z1, DI, DP0)
        b(*q, HP, Z1, DP0, DP1)
    b(SX0, WX1, -0.35, PAV, DS, FI)
    b(-AX, AX, -0.35, PAV, DI, DS)
    b(SX0, WX1, 4.05, TETTO, DI, FI)
    b(-RP, RP, -0.3, 0.075, FI, F + 0.36)
    zt, fine = PAV + 0.17 * NG, SC - 0.28 * (NG - 1)
    wedge(MU, -AX, AX, [(SC + 0.12, PAV - 0.2), (SC + 0.12, PAV), (fine, zt), (fine, PAV - 0.2)])
    b(-AX, AX, PAV - 0.2, zt, DI, fine)
    b(L - 0.25, L + 0.17, -0.2, 3.6, F - 0.25, F + 0.17)
    for s in (-1, 1):                                                  # pilastri del portone, balconi, vasi, ante aperte
        b(*sorted((s * 1.27, s * 1.97)), -0.2, ZP, F, F + 0.14)
        b(s * XF - 1.14, s * XF + 1.14, Z1, PN + 0.98, F, F + 0.74)
        b(s * 1.50 - 0.20, s * 1.50 + 0.20, PAV, PAV + 0.75, SC + 0.13, SC + 0.53)
        b(*sorted((s * (RP - 0.09), s * (RP + 0.03))), PAV, ZP, FI - RP + 0.05, FI)
    b(-1.98, 1.98, Z1, PN + 0.98, F, F + 0.98)
    # mobili
    for q in ((-6.36, -4.24, PAV, PAV + 0.78, -4.07, -3.03), (-5.62, -4.98, PAV, PAV + 1.2, -4.78, -4.12), (-7.45, -2.75, PAV, 2.65, DS, DS + 0.42), (-6.14, -5.70, PAV, PAV + 0.9, -2.68, -2.18),
              (-4.94, -4.50, PAV, PAV + 0.9, -2.62, -2.12), (SX0, SX0 + 0.46, PAV, PAV + 0.95, -3.98, -2.12), (SX0, SX0 + 0.28, PAV, PAV + 2.1, -4.87, -4.37), (-2.84, SX1, PAV, PAV + 1.15, -1.46, -0.74),
              (-2.75, SX1, PAV, PAV + 1.34, -4.78, -4.26), (SX1 - 0.12, SX1, PAV, HP, -4.05, DP0), (WX0, WX0 + 0.12, PAV, HP, DP1, -1.15), (-5.98, -4.02, PAV, PAV + 0.8, FI - 0.86, FI), (4.75, 6.35, PAV, PAV + 0.76, -4.51, -3.79), (5.22, 5.68, PAV, PAV + 0.9, -5.10, -4.60),
              (2.45, 4.35, PAV, PAV + 2.1, DS, DS + 0.38), (WX1 - 0.68, WX1, PAV, PAV + 0.95, -3.48, -1.10), (4.85, 5.45, PAV, PAV + 0.43, -2.57, -1.53), (2.36, 2.74, PAV, PAV + 1.36, FI - 0.48, FI),
              (6.38, 6.86, PAV, PAV + 1.0, FI - 0.66, FI - 0.18), (-AX, -AX + 0.42, PAV, PAV + 0.46, -4.62, -3.80)):
        b(*q)


# ---- texture --------------------------------------------------------------------------------------------------------------
def dipingi(nome, t):
    """scrive in Modelli/textures una texture disegnata (righe dal basso in alto)."""
    n = t.shape[0]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", FILE + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def attorno(n, tile, c0, c1):
    """per ogni pixel, le coordinate in metri rispetto al punto (c0, c1) della proiezione."""
    q = (np.arange(n) + 0.5) / n * tile
    f = lambda c: (q - c + tile / 2) % tile - tile / 2
    return np.meshgrid(f(c0), f(c1))


def tinta(m, sfondo, colore):
    return np.where(m[..., None], np.array(colore), sfondo)


def cementine(n=256):
    y, x = np.mgrid[0:n, 0:n]
    k = n // 8
    u, v = np.abs((x % k + 0.5) / k - 0.5), np.abs((y % k + 0.5) / k - 0.5)
    rng = np.random.default_rng(8)
    t = np.ones((n, n, 3)) * (0.80, 0.735, 0.610)
    ang = np.hypot(0.5 - u, 0.5 - v)
    t = tinta(ang < 0.40, t, (0.36, 0.42, 0.44))
    t = tinta(ang < 0.30, t, (0.80, 0.735, 0.610))
    t = tinta(ang < 0.17, t, (0.56, 0.24, 0.18))
    t = tinta((u + v < 0.20), t, (0.56, 0.24, 0.18))
    t = tinta((u + v < 0.10), t, (0.80, 0.735, 0.610))
    t *= (1 + np.kron(rng.uniform(-0.06, 0.05, (8, 8)), np.ones((k, k))))[..., None]
    t[(x % k == 0) | (y % k == 0)] *= 0.80
    return t * rng.uniform(0.96, 1.04, (n, n))[..., None]


def tappeto(n=256):
    X, Y = attorno(n, kit.TILE[TE], TX, -TD_)
    a, b = np.abs(X), np.abs(Y)
    m = np.minimum(1.55 - a, 1.05 - b)                                 # distanza dal bordo
    rosso, blu, oro = (0.44, 0.105, 0.090), (0.105, 0.125, 0.215), (0.74, 0.60, 0.38)
    t = np.ones((n, n, 3)) * rosso
    dia = lambda p, q, s: (np.abs((p + s / 2) % s - s / 2) + np.abs((q + s / 2) % s - s / 2)) / s
    t = tinta(dia(X, Y, 0.20) < 0.14, t, oro)
    t = tinta(a / 0.95 + b / 0.62 < 1.0, t, blu)
    t = tinta((a / 0.95 + b / 0.62 < 1.0) & (dia(X, Y, 0.15) < 0.16), t, (0.60, 0.25, 0.18))
    t = tinta(np.abs(a / 0.95 + b / 0.62 - 1.0) < 0.045, t, oro)
    t = tinta(a / 0.36 + b / 0.24 < 1.0, t, rosso)
    t = tinta(np.abs(a / 0.36 + b / 0.24 - 1.0) < 0.10, t, oro)
    t = tinta(m < 0.30, t, blu)
    t = tinta((m < 0.30) & (dia(X, Y, 0.15) < 0.20), t, (0.62, 0.22, 0.16))
    t = tinta((m < 0.30) & (dia(X + 0.075, Y + 0.075, 0.15) < 0.11), t, oro)
    t = tinta((np.abs(m - 0.30) < 0.016) | (np.abs(m - 0.045) < 0.016), t, oro)
    rng = np.random.default_rng(4)
    return t * (rng.uniform(0.86, 1.10, (n, n)) * (1 - 0.06 * (np.mgrid[0:n, 0:n][0] % 2)))[..., None]


def libri(n=256):
    """dorsi di codici in quattro file alte 32 cm: tomi uguali a gruppi, coi filetti d'oro."""
    rng, t = np.random.default_rng(12), np.zeros((n, n, 3))
    k = n // 4
    tinte = [(0.36, 0.10, 0.085), (0.13, 0.22, 0.16), (0.44, 0.27, 0.15), (0.16, 0.17, 0.25), (0.52, 0.40, 0.25), (0.30, 0.075, 0.075)]
    for r in range(4):
        x = 0
        while x < n:
            c, w = np.array(tinte[rng.integers(6)]), int(rng.integers(6, 11))
            for _ in range(int(rng.integers(2, 7))):
                if x >= n:
                    break
                e = min(n, x + w)
                prof = 1.12 - 0.55 * np.abs(np.linspace(-1, 1, e - x)) ** 2.2
                blocco = np.ones((k, e - x, 3)) * c * prof[None, :, None] * rng.uniform(0.88, 1.08)
                for z, col in ((0.13, (0.74, 0.60, 0.32)), (0.16, (0.74, 0.60, 0.32)), (0.62, (0.74, 0.60, 0.32)), (0.72, (0.74, 0.60, 0.32))):
                    blocco[int(k * z)] = np.array(col) * prof[:, None]
                blocco[int(k * 0.635):int(k * 0.71)] = blocco[int(k * 0.635):int(k * 0.71)] * 0.5 + 0.03
                blocco[:, 0] *= 0.45
                y0 = (r * k + int(0.96 / kit.TILE[LB] * n)) % n        # la fila parte dal ripiano
                t[np.arange(y0, y0 + k) % n, x:e] = blocco
                x = e
    return t


def mappa(n=256):
    """foglio di catasto: particelle storte, sei campite di rosso attorno a una verde."""
    Y, Z = attorno(n, kit.TILE[MP], -MX, MZ)                           # sul muro di levante la proiezione usa y = -d
    rng = np.random.default_rng(31)
    p = np.array([(-0.75 + 0.165 * (i + 0.5 * (j % 2)) + rng.uniform(-0.04, 0.04), -0.48 + 0.135 * j + rng.uniform(-0.03, 0.03)) for i in range(10) for j in range(8)])
    dist = np.hypot(Y[..., None] - p[:, 0], (Z[..., None] - p[:, 1]) * 1.15)
    o = np.argsort(dist, axis=2)
    q = np.sort(dist, axis=2)
    casa = int(np.argmin(np.hypot(p[:, 0] - 0.10, p[:, 1] + 0.02)))
    vicine = [int(k) for k in np.argsort(np.hypot(*(p - p[casa]).T))[1:7]]
    t = np.ones((n, n, 3)) * kit.COLORS[MP]
    primo = o[..., 0]
    t = t * (1 + rng.uniform(-0.05, 0.04, len(p)))[primo][..., None]
    t = tinta(np.isin(primo, vicine) & ((np.mgrid[0:n, 0:n].sum(0) % 5) < 3), t, (0.76, 0.24, 0.17))
    t = tinta(primo == casa, t, (0.42, 0.55, 0.30))
    t = tinta(q[..., 1] - q[..., 0] < 0.007, t, (0.24, 0.20, 0.17))
    via = np.abs(Z - 0.33 * Y - 0.20 - 0.05 * np.sin(Y * 6))
    t = tinta(via < 0.022, t, (0.93, 0.89, 0.78))
    t = tinta(np.abs(via - 0.022) < 0.004, t, (0.30, 0.25, 0.20))
    t = tinta((Y < -0.42) & (Z < -0.28), t, (0.90, 0.86, 0.74))
    for k in range(4):
        t = tinta((np.abs(Z + 0.325 + 0.035 * k) < 0.004) & (Y < -0.47) & (Y > -0.69 + 0.03 * (k % 3)), t, (0.28, 0.23, 0.19))
    return t


def vedute(n=256):
    """due quadri a olio in una texture sola: sopra l'uliveto al tramonto (studio), sotto il mare col faro (sala d'attesa)."""
    Y, Z = attorno(n, kit.TILE[VD], 4.52, 2.16)
    rng = np.random.default_rng(9)
    cielo = np.clip((Z + 0.05) / 0.28, 0, 1)[..., None]
    t = np.array((0.88, 0.62, 0.36)) * (1 - cielo) + np.array((0.42, 0.50, 0.58)) * cielo
    t = tinta(Z < -0.05 + 0.015 * np.sin(Y * 9), t, (0.56, 0.31, 0.17))
    t = tinta((Z < -0.05) & (np.abs((Y * (1 + 3 * (Z + 0.23)) * 14) % 1 - 0.5) < 0.10), t, (0.44, 0.23, 0.13))
    for x, z, s in ((-0.22, -0.03, 0.055), (-0.10, -0.05, 0.07), (0.17, -0.02, 0.10), (0.03, -0.04, 0.045)):
        t = tinta((np.abs(Y - x + 0.25 * (Z - z) * np.sin(Z * 60)) < s * 0.16) & (Z < z + s) & (Z > z - s * 0.7), t, (0.20, 0.14, 0.10))
        for _ in range(9):
            a, b = rng.normal(0, s * 0.55), rng.uniform(0.5, 1.35) * s
            t = tinta(np.hypot(Y - x - a, (Z - z - b) * 1.25) < s * rng.uniform(0.28, 0.5), t, np.array((0.33, 0.38, 0.23)) * rng.uniform(0.7, 1.25))
    W = Z + 0.54                                                       # il secondo quadro sta 54 cm più sotto
    m = np.abs(W) < 0.27
    k = np.clip(W / 0.25, 0, 1)[..., None]
    q = np.array((0.80, 0.80, 0.72)) * (1 - k) + np.array((0.36, 0.53, 0.66)) * k
    q = tinta(W < -0.02, q, (0.13, 0.33, 0.43))
    q = tinta((W < -0.02) & (np.sin(W * 260 + 2 * np.sin(Y * 23)) > 0.86), q, (0.62, 0.74, 0.74))
    q = tinta(W < -0.10 + 0.22 * np.clip(Y, 0, 1) + 0.02 * np.sin(Y * 31), q, (0.66, 0.55, 0.38))
    q = tinta((np.abs(Y - 0.24) < 0.022 - 0.03 * (W - 0.0)) & (W > -0.05) & (W < 0.16), q, (0.88, 0.85, 0.76))
    q = tinta((np.abs(Y - 0.24) < 0.016) & (W > 0.16) & (W < 0.19), q, (0.42, 0.13, 0.10))
    q = tinta((np.abs(W + 0.045 - 1.5 * (Y + 0.12) ** 2) < 0.012) & (np.abs(Y + 0.12) < 0.07), q, (0.55, 0.18, 0.13))
    t = np.where(m[..., None], q, t)
    return t * (0.94 + 0.10 * np.kron(rng.random((n // 2, n // 2)), np.ones((2, 2))))[..., None]


def persiane(n=64):
    y = np.mgrid[0:n, 0:n][0]
    s = (y % 8) / 8
    return np.ones((n, n, 3)) * kit.COLORS[PS] * (0.62 + 0.62 * s)[..., None]


def vetro(n=128):
    y, x = np.mgrid[0:n, 0:n] / n
    rng = np.random.default_rng(2)
    f = 0.85 + 0.35 * np.clip(np.sin((x + y) * 2 * np.pi) * 2.0 - 0.9, 0, 1) + 0.12 * np.sin(y * 2 * np.pi)
    return np.ones((n, n, 3)) * kit.COLORS[VT] * f[..., None] + rng.uniform(-0.006, 0.006, (n, n, 1))


def texture():
    r = lambda v, p=0.006, n=64: ("rumore", n, v, p)
    leg = lambda f, c: ("colature", 64, f, c)
    im = scultura.pietre_texture(FILE, 42, {
        BG: ("conci", 256, 8, 3, 0.055, 0.66, 0.080, 0.02), MU: ("conci", 256, 8, 4, 0.060, 0.80, 0.075, 0.02), IN: ("colature", 256, 0.085, (0.70, 0.575, 0.42)), CO: ("rumore", 128, 0.060, 0.0025),
        ZO: ("conci", 128, 4, 2, 0.08, 0.72, 0.10), CA: ("rumore", 128, 0.030, 0.0004), CH: ("conci", 128, 4, 3, 0.09, 0.68, 0.10), NO: leg(0.30, (0.20, 0.115, 0.070)), LV: leg(0.28, (0.33, 0.39, 0.33)),
        FE: r(.12), OT: r(.14, .01), PE: r(.12, .01), VP: r(.09, .01), GU: r(.10, .02), CT: r(.05, .001), BU: r(.06, 0), TC: r(.11, .03), FO: r(.16, 0), TD: leg(0.25, (0.62, 0.56, 0.45)), GR: r(.06, .003),
        BI: r(.03, 0), LT: r(.05, 0)})
    for nome, f in ((CM, cementine), (TE, tappeto), (LB, libri), (MP, mappa), (VD, vedute), (PS, persiane), (VT, vetro)):
        im[nome] = dipingi(nome, f())
    return im


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_origin()
    scultura.figure()
    scultura.santi()
    scultura.bestiario()
    sol = scultura.collisioni_inizio()
    sol(False)
    for f in (muri, cornici, facciata, portone, sul_vico, dietro, androne, studio, attesa, porte_interne):
        f()
    solo_urto(urti)
    ob = kit.build(ID)
    ob["lod1_min"] = 0.15
    ob["lod1_fermi"] = ",".join((BG, MU, IN, ZO, CA, CH, CM, TE, VP, LB, MP, VD, OT, LT))
    if not bozza:
        occhi = [(x, -d, z) for x in (-7.0, -6.6, -4.2, -3.1, -2.7) for d in (-0.6, -1.7, -2.7, -3.4, -4.6) for z in (1.0, 1.8)]
        occhi += [(x, -d, z) for x in (2.8, 3.6, 4.4, 5.9) for d in (-0.7, -1.7, -2.9, -3.5, -4.6) for z in (1.0, 1.8)]
        occhi += [(x, -d, z) for x in (-1.2, 0.0, 1.2) for d, z in ((-1.0, 1.7), (-2.6, 1.0), (-2.6, 1.8), (-4.4, 1.7), (-6.4, 2.6), (-8.1, 3.4))]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
