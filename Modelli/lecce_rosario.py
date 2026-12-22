"""
Basilica del Rosario a Lecce (San Giovanni Battista al Rosario): l'ultima opera di Giuseppe Zimbalo, cominciata nel 1691. Facciata a due
ordini con le colonne a spirale, i vasi di fiori e i putti sulle sfere; dietro, croce greca con l'ottagono coperto a tetto e il campanile mozzo.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_rosario.blend --python Modelli/lecce_rosario.py [-- bozza]
    blender -b Modelli/lecce_rosario.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme (Tools/sorgenti/lecce_rosario/misure.json); tetti, bracci e campanile dalle ortofoto 2019 e 2023.
Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z dal sagrato (che sta 0,48 sopra la strada), d sporgenza dal muro delle nicchie.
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
from kit import ball, box, disc, half_disc, lathe, tube  # noqa: E402
from scultura import arco, arco_muro, chiocciola, corsa, curva, lastra, nastro, posa, su_faccia  # noqa: E402

ID = "lecce_rosario"
SOGLIA = 0.48
_P = kit.P
kit.P = lambda x, z, d: _P(x, z + SOGLIA, d)               # tutte le quote qui sotto partono dal sagrato

M, MA, ME, MB, CO, SC, ZO = "lcr_muro", "lcr_muro_alto", "lcr_membri", "lcr_membri_alti", "lcr_cornice", "lcr_cornice_scura", "lcr_zoccolo"
FI, FG, FR, RE, BA = "lcr_ornati", "lcr_figure_grigie", "lcr_fregio", "lcr_reticolo", "lcr_balaustri"
FL, FC, TE, TT, GR = "lcr_fianco", "lcr_fianco_cornici", "lcr_coppi", "lcr_terrazza", "lcr_gradino"
LE, VE, BU, FE = "lcr_porta", "lcr_vetro", "lcr_buio", "lcr_ferro"
kit.COLORS.update({
    M: (0.90, 0.82, 0.70), MA: (0.90, 0.84, 0.75), ME: (0.90, 0.81, 0.67), MB: (0.90, 0.83, 0.73), CO: (0.83, 0.71, 0.52), SC: (0.66, 0.59, 0.48), ZO: (0.84, 0.74, 0.57),
    FI: (0.84, 0.75, 0.61), FG: (0.66, 0.60, 0.50), FR: (0.86, 0.78, 0.65), RE: (0.80, 0.72, 0.58), BA: (0.86, 0.80, 0.69),
    FL: (0.73, 0.67, 0.57), FC: (0.60, 0.54, 0.45), TE: (0.50, 0.40, 0.31), TT: (0.62, 0.58, 0.50), GR: (0.70, 0.64, 0.54),
    LE: (0.20, 0.14, 0.10), VE: (0.26, 0.33, 0.42), BU: (0.07, 0.06, 0.06), FE: (0.15, 0.15, 0.16)})
kit.TILE.update({M: 3.6, MA: 3.6, ME: 2.4, MB: 2.4, CO: 3.0, SC: 3.0, ZO: 3.0, FI: 1.5, FG: 1.5, FR: 0.90, RE: 0.8, BA: 1.5, FL: 4.2, FC: 3.0, TE: 3.0, TT: 4.0, GR: 2.0, LE: 1.5,
                 VE: 1.0, BU: 1.0, FE: 1.0})
A, B = (-10.4, -12.0), (10.4, -12.0)                       # filo del muro nella pianta (coordinate del .blend)

# metà destra: (x0, x1, d) dei risalti, dalle foto
BASSI = ((3.24, 3.75, 0.11), (5.72, 7.76, 0.105), (8.84, 10.37, 0.08))                       # strisce dietro le lesene
LESENE = ((6.19, 7.26, 0.32), (9.32, 10.37, 0.31))
ALTI = ((2.30, 3.86, 0.33), (5.92, 7.63, 0.27))
LESENE_A = ((2.55, 3.33, 0.55), (6.44, 7.38, 0.39))
DA = 0.12                                                  # muro del secondo ordine
CX, CD, CR = 2.80, 0.90, 0.51                              # colonna: asse e raggio al collarino
NB, NA = 4.72, 4.88                                        # assi delle nicchie


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def blocco(mat, x0, x1, d, prof, dietro=-1.0, capi=(1, 1)):
    """modanatura su un risalto da x0 a x1 a sporgenza d, che gira sui due fianchi (capi = 0: finisce diritta)."""
    pl = [(x0, -0.35)] * capi[0] + [(x0, d), (x1, d)] + [(x1, -0.35)] * capi[1]
    corsa(mat, pl, prof, dietro)


def volto(x, d, az):
    """porta il piano di lavoro su un punto della pianta, girato di az (0 = verso chi guarda, positivo = verso destra). Rende quello di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    c, s = math.cos(az), math.sin(az)
    kit.frame[:] = [cx + x * ux + d * nx, cy + x * uy + d * ny, c * ux - s * nx, c * uy - s * ny, s * ux + c * nx, s * uy + c * ny]
    return prima


def attorno(mat, sc, x, d, z, r, n, k, fase=0.0, inc=0.0, da=-math.pi, a=math.pi, giro=0.0, kz=None):
    """n copie di una scultura in cerchio attorno a un asse verticale, rivolte in fuori."""
    for i in range(n):
        az = da + (a - da) * (i + fase) / n
        prima = volto(x, d, az)
        posa(mat, sc, 0.0, z, r, k, 1, kz, giro, inc)
        kit.frame[:] = prima


def petali(mat, x, z, r, d, n=8, a0=0.0, a1=2 * math.pi, k=1.0):
    """motivo raggiato: foglioline d'alloro attorno a un bottone."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        posa(mat, FOGLIA, x + r * 0.56 * math.cos(a), z + r * 0.56 * math.sin(a), d - 0.015, r * 2.0 * k, 1, giro=a)


def giglio(mat, x, z, r, d, su=1):
    """la punta a tre lobi con cui finiscono medaglie e lunette."""
    for a, q in ((0.0, 1.0), (0.85, 0.72), (-0.85, 0.72)):
        tube(mat, (x, z, d + 0.01), (x + r * q * math.sin(a), z + su * r * q * math.cos(a), d + 0.012), r * 0.15, r * 0.30, seg=5)


def medaglia(x, z, r, d, animale=None, mezza=0):
    """tondo intagliato delle lesene, con la punta sopra e sotto; mezza = 1 o -1: solo la metà a destra o a sinistra."""
    if mezza:
        a0 = -math.pi / 2 if mezza > 0 else math.pi / 2
        n, pt = 10, [(x + r * math.cos(a0 + math.pi * i / 10), z + r * math.sin(a0 + math.pi * i / 10)) for i in range(11)]
        nastro(ME, [(p[0] - 0.5 * r * 0.2 * (p[0] - x) / r, z + (p[1] - z) * 0.9) for p in pt], r * 0.20, d, d + 0.07)
        petali(FI, x, z, r * 0.8, d, 4, a0, a0 + math.pi)
        for q in (-1, 1):
            tube(ME, (x + mezza * 0.03, z + q * r, d + 0.02), (x + mezza * 0.04, z + q * r * 1.45, d + 0.02), 0.05, 0.02, seg=5)
        return
    arco(ME, x, z, r * 0.80, r * 0.80, r * 0.20, d, d + 0.075, n=18, t1=2 * math.pi)
    if animale:
        disc(ME, x, z, r * 0.8, d, d + 0.015, seg=16)
        posa(FI, animale, x, z - r * 0.62, d + 0.02, r * 1.5, 1 if x > 0 else -1)
    else:
        petali(FI, x, z, r * 0.82, d, 9)
        ball(FI, x, z, d + 0.03, r * 0.16, seg=6)
    for su in (1, -1):
        giglio(ME, x, z + su * r * 0.95, r * 0.42, d, su)


def lunetta(x, z, r, d, su=1, lati_=(1, 1)):
    """mezzo tondo intagliato: su = 1 poggiato in basso, -1 appeso in alto. lati_ = metà presenti (strisce mezze nascoste)."""
    q0, q1 = (0.0 if lati_[1] else math.pi / 2), (math.pi if lati_[0] else math.pi / 2)
    n = 6 * (lati_[0] + lati_[1])
    pt = [(x + r * 0.89 * math.cos(q0 + (q1 - q0) * i / n), z + su * r * 0.89 * math.sin(q0 + (q1 - q0) * i / n)) for i in range(n + 1)]
    nastro(ME, pt, r * 0.22, d, d + 0.07)
    m = 3 * (lati_[0] + lati_[1])
    a = (q0, q1) if su > 0 else (-q1, -q0)
    petali(FI, x, z, r * 0.80, d, m, *a)
    if all(lati_):
        giglio(ME, x, z + su * r * 0.96, r * 0.36, d, su)


def capitello_cavalli(x, d, w, z0, alto, mezzo=0):
    """capitello di lesena: due file di foglie, teste di cavallo agli angoli e il mazzo di frutti in mezzo. mezzo = +-1: striscia, un cavallo solo."""
    s = alto / 1.28
    box(ME, x - w, x + w, z0, z0 + 0.07 * s, -0.1, d + 0.05)
    box(FI, x - w * 0.94, x + w * 0.94, z0 + 0.07 * s, z0 + alto - 0.14 * s, -0.1, d + 0.02)
    n = max(1, round(w * 2 / (0.27 * s)))
    for i in range(n):
        posa(FI, S_["foglia"], x - w + 2 * w * (i + 0.5) / n, z0 + 0.06 * s, d + 0.0, 0.52 * s, 1)
    if mezzo:
        posa(FI, S_["cavallo"], x + mezzo * w * 0.25, z0 + 0.42 * s, d + 0.03, 0.62 * s, mezzo)
        box(ME, x - w - 0.02, x + w + 0.02, z0 + alto - 0.14 * s, z0 + alto, -0.1, d + 0.14)
        return
    for q in (-1, 1):
        posa(FI, S_["cavallo"], x + q * w * 0.80, z0 + 0.40 * s, d + 0.05, 0.78 * s, q)
        rotolo(FI, x + q * w * 0.40, z0 + 0.80 * s, 0.15 * s, d, d + 0.10, q, 0.05)
    posa(FI, S_["frutta"], x, z0 + 0.22 * s, d + 0.10, 0.30 * s, 1, 0.40 * s)
    posa(FI, S_["testa"], x, z0 + 0.88 * s, d + 0.13, 0.62 * s)
    tube(FI, (x, z0 + 1.0 * s, d + 0.16), (x, z0 + 1.46 * s, d + 0.16), 0.13 * s, 0.03, seg=7)
    box(ME, x - w * 1.25, x + w * 1.25, z0 + alto - 0.14 * s, z0 + alto, -0.1, d + 0.12)
    for q in (-1, 1):
        prisma(ME, [(x + q * w * 1.0, z0 + alto - 0.14 * s), (x + q * w * 1.45, z0 + alto - 0.10 * s), (x + q * w * 1.45, z0 + alto), (x + q * w * 1.0, z0 + alto)], d, d + 0.24)


# ---- figure --------------------------------------------------------------------------------------------------------------
def figure_nuove(S, B_):
    """le sculture che il catalogo non ha: putto sulla sfera, San Domenico, San Tommaso, il Battista, l'angelo, la Vergine, cavallo, targa..."""
    ritto, uomo, viso, fai, penne = scultura._ritto, scultura._uomo, scultura.viso, scultura.scolpisci, scultura._penne
    B, V = viso(0.02, 1.535, 0.045, 0.124, 0.06), viso(0.02, 1.535, 0.045, 0.120)
    giu = lambda l: (l * 0.29, 0.97, 0.05)
    # putto alato seduto a cavalcioni della sfera, un braccio levato (alto 1 dalla base della sfera)
    q = [("u", (0, 0.22, 0.05), (0.23, 0.23, 0.23)), ("b", (0, 0.03, 0.04), (0.20, 0.035, 0.17)), ("u", (0, 0.50, -0.03), (0.13, 0.10, 0.11)), ("u", (0.01, 0.63, -0.02), (0.115, 0.14, 0.09)),
         ("u", (0.01, 0.73, -0.01), (0.13, 0.07, 0.08)), ("c", (0.10, 0.48, 0.02), (0.20, 0.36, 0.17), 0.075, 0.055), ("c", (0.20, 0.36, 0.17), (0.22, 0.12, 0.14), 0.055, 0.035),
         ("c", (-0.10, 0.48, 0.02), (-0.19, 0.40, 0.16), 0.075, 0.055), ("c", (-0.19, 0.40, 0.16), (-0.25, 0.20, 0.10), 0.055, 0.035), ("c", (0.22, 0.12, 0.14), (0.25, 0.08, 0.22), 0.035, 0.028),
         ("c", (-0.12, 0.74, 0.0), (-0.27, 0.70, 0.08), 0.045, 0.038), ("c", (-0.27, 0.70, 0.08), (-0.33, 0.90, 0.11), 0.038, 0.030), ("c", (0.13, 0.74, 0.0), (0.24, 0.60, 0.09), 0.045, 0.038),
         ("c", (0.24, 0.60, 0.09), (0.15, 0.49, 0.18), 0.036, 0.030), ("c", (-0.14, 0.52, 0.06), (0.17, 0.46, 0.12), 0.05, 0.05), ("c", (0.14, 0.48, 0.05), (0.27, 0.22, 0.02), 0.06, 0.04)] + viso(0.01, 0.89, 0.03, 0.095)
    for l in (-1, 1):
        q += [("u", (l * 0.21, 0.74, -0.13), (0.15, 0.085, 0.030), -l * 0.45), ("u", (l * 0.25, 0.58, -0.14), (0.085, 0.21, 0.030), l * 0.10), ("u", (l * 0.17, 0.56, -0.13), (0.07, 0.18, 0.030), 0.0)]
    S["putto_palla"] = fai("lcr_putto", q, 0.0115, 950, 1)
    bastone = [("c", (0.33, 0.08, 0.20), (0.36, 1.80, 0.14), 0.016, 0.016), ("u", (0.36, 1.80, 0.14), (0.05, 0.09, 0.02))]
    cappa = [("c", (l * 0.21, 1.27, -0.05), (l * 0.33, 0.16, -0.06), 0.075, 0.095) for l in (-1, 1)] + [("u", (0.02, 1.30, 0.02), (0.20, 0.10, 0.14))]
    S["domenico"] = fai("lcr_domenico", ritto(((-0.33, 1.18, 0.05), (0.33, 1.02, 0.05)), ((-0.33, 1.46, 0.14), (0.33, 1.14, 0.20)), V, cappa + bastone, manto=0), 0.0110, 3200, 1)
    S["tommaso"] = fai("lcr_tommaso", ritto(((-0.34, 1.12, 0.06), (0.31, 0.98, 0.05)), ((-0.36, 1.40, 0.16), (0.20, 1.02, 0.21)), B, cappa + [("b", (0.24, 1.05, 0.20), (0.09, 0.12, 0.03)), ("u", (0.02, 1.02, 0.17), (0.05, 0.05, 0.03))], manto=0), 0.0110, 3200, 1)
    S["battista"] = fai("lcr_battista", uomo(
        (-0.02, 0.905, 0.05), (0.0, 0.70, 0.02), (0.02, 0.47, 0.02), ((-0.22, 0.56, 0.05), (0.23, 0.56, 0.05)), ((0.04, 0.66, 0.15), (-0.06, 0.72, 0.15)),
        ((-0.06, 0.25, 0.05), (0.08, 0.26, 0.05)), ((-0.07, 0.02, 0.0), (0.09, 0.02, 0.05)), 0.03,
        extra=(("t", (0.02, 0.28, 0.03), (0.02, 0.55, 0.03), 0.170, 0.150), ("c", (-0.15, 0.80, 0.06), (-0.10, 0.44, 0.13), 0.05, 0.05), ("c", (0.13, 0.42, 0.10), (0.19, 0.10, 0.05), 0.07, 0.05),
               ("u", (0.0, 0.0, 0.03), (0.24, 0.045, 0.18)))), 0.0085, 2600, 1)
    ali = [("c", (l * 0.10, 1.20, -0.10), (l * (0.14 + ln * math.cos(a)), 1.20 + ln * math.sin(a), -0.17), 0.070, 0.045) for l in (-1, 1) for ln, a in ((0.46, 1.10), (0.42, 0.75), (0.34, 0.35), (0.30, -0.2))]
    S["angelo_nicchia"] = fai("lcr_angelo", ritto(((-0.30, 1.05, 0.05), (0.29, 0.98, 0.05)), ((-0.24, 0.84, 0.19), (0.10, 0.84, 0.21)), V, ali + [("c", (-0.24, 0.84, 0.19), (-0.29, 0.30, 0.15), 0.04, 0.05)], manto=-1), 0.0115, 2800, 1)
    aureola = [("c", (0.02 + 0.20 * math.cos(t), 1.60 + 0.20 * math.sin(t), -0.04), (0.02 + 0.20 * math.cos(t + 0.4), 1.60 + 0.20 * math.sin(t + 0.4), -0.04), 0.020, 0.020) for t in (0.3925 * k for k in range(16))]
    S["santo_giglio"] = fai("lcr_giglio", ritto((giu(-1), giu(1)), ((-0.20, 0.96, 0.20), (0.18, 1.08, 0.20)), V, cappa + aureola + [("c", (-0.20, 0.80, 0.22), (-0.32, 1.42, 0.14), 0.018, 0.02), ("u", (-0.33, 1.46, 0.13), (0.07, 0.09, 0.05))], manto=0), 0.0120, 1700, 1)
    S["santa_libro"] = fai("lcr_libro", ritto((giu(-1), giu(1)), ((0.02, 1.08, 0.21), (0.16, 1.00, 0.21)), V, cappa + aureola + [("b", (0.08, 1.10, 0.22), (0.10, 0.08, 0.03))], manto=0), 0.0120, 1700, 1)
    corona = [("u", (0.02 + 0.10 * math.cos(t), 1.70, 0.02 + 0.10 * math.sin(t)), (0.024, 0.055, 0.024)) for t in (math.pi * k / 4 for k in range(8))]
    S["vergine"] = fai("lcr_vergine", ritto(((-0.31, 1.00, 0.06), (0.31, 0.98, 0.04)), ((-0.26, 1.18, 0.20), (0.24, 1.00, 0.17)), V, corona + [("c", (0.02 + l * 0.11, 1.52, -0.03), (0.02 + l * 0.26, 0.80, -0.04), 0.05, 0.09) for l in (-1, 1)]), 0.0110, 3000, 1)
    bimbo = [("u", (-0.24, 1.18, 0.12), (0.09, 0.13, 0.08)), ("c", (-0.24, 1.08, 0.14), (-0.20, 0.92, 0.24), 0.05, 0.03), ("c", (-0.22, 1.24, 0.14), (-0.10, 1.36, 0.18), 0.034, 0.026)] + viso(-0.25, 1.40, 0.13, 0.078)
    raggi = [("c", (0.02 + 0.15 * math.cos(a), 1.62 + 0.15 * math.sin(a), -0.03), (0.02 + 0.30 * math.cos(a), 1.62 + 0.30 * math.sin(a), -0.03), 0.035, 0.02) for a in (math.pi * k / 7 for k in range(8))]
    S["corona_rosario"] = fai("lcr_madonna", ritto((giu(-1), giu(1)), ((-0.22, 1.02, 0.20), (0.16, 1.08, 0.20)), V, bimbo + raggi), 0.0135, 1700, 1)
    # figura seduta in cima, sotto un manto a cono
    q = [("b", (0, 0.05, 0.0), (0.42, 0.05, 0.28)), ("t", (0, 0.05, 0.02), (0, 0.75, -0.02), 0.36, 0.24), ("u", (0, 0.95, 0.0), (0.24, 0.26, 0.17)), ("t", (0, 0.98, -0.02), (0, 1.62, -0.02), 0.25, 0.12),
         ("c", (-0.24, 1.05, 0.02), (-0.20, 0.72, 0.18), 0.075, 0.05), ("c", (0.24, 1.05, 0.02), (0.18, 0.72, 0.20), 0.075, 0.05), ("c", (-0.12, 0.62, 0.10), (-0.14, 0.10, 0.28), 0.12, 0.09), ("c", (0.12, 0.62, 0.10), (0.14, 0.10, 0.28), 0.12, 0.09)]
    q += [("c", (0.22 * math.cos(t), 1.02, 0.20 * math.sin(t)), (0.10 * math.cos(t), 1.60, 0.09 * math.sin(t)), 0.03, 0.02) for t in (math.pi * (k + 0.5) / 6 for k in range(6))]
    S["seduta"] = fai("lcr_seduta", q, 0.0125, 1300, 1)
    # cavallo che sbuca dal capitello, di profilo (verso destra), alto 1
    q = [("c", (-0.10, 0.10, 0.02), (0.14, 0.52, 0.06), 0.17, 0.115), ("c", (0.14, 0.52, 0.06), (0.22, 0.74, 0.08), 0.115, 0.095), ("c", (0.22, 0.76, 0.08), (0.46, 0.56, 0.09), 0.095, 0.060), ("u", (0.45, 0.56, 0.09), (0.06, 0.055, 0.06)),
         ("c", (0.20, 0.84, 0.05), (0.18, 0.95, 0.05), 0.032, 0.012), ("c", (0.24, 0.84, 0.12), (0.23, 0.95, 0.12), 0.032, 0.012), ("c", (0.02, 0.22, 0.12), (0.30, 0.26, 0.17), 0.065, 0.045), ("c", (0.30, 0.26, 0.17), (0.26, 0.08, 0.17), 0.042, 0.030)]
    q += [("c", (0.14 - 0.075 * k, 0.80 - 0.15 * k, 0.05), (0.02 - 0.075 * k, 0.72 - 0.15 * k, 0.07), 0.05, 0.03) for k in range(4)]
    S["cavallo"] = fai("lcr_cavallo", q, 0.0125, 400, 1)
    # agnello accovacciato dentro la medaglia (largo 0,9)
    q = [("c", (-0.20, 0.36, 0.08), (0.20, 0.38, 0.08), 0.17, 0.16), ("c", (0.24, 0.46, 0.10), (0.34, 0.60, 0.12), 0.09, 0.07), ("c", (0.34, 0.62, 0.12), (0.48, 0.54, 0.14), 0.075, 0.045),
         ("c", (0.18, 0.26, 0.16), (0.36, 0.16, 0.18), 0.055, 0.035), ("c", (-0.22, 0.26, 0.16), (-0.02, 0.16, 0.18), 0.065, 0.04)] + scultura._squame(0, 0.38, 0.06, 0.32, 0.17, 0.17, 3, 5, 0.05)
    S["agnello"] = fai("lcr_agnello", q, 0.0125, 460, 1)
    # targa a cartocci sotto le nicchie basse (larga 1,5, alta 1,1)
    q = [("u", (0, -0.04, 0.0), (0.62, 0.48, 0.085)), ("u", (0, 0.45, 0.10), (0.10, 0.09, 0.08)), ("u", (0, -0.47, 0.06), (0.10, 0.08, 0.07))]
    for l in (-1, 1):
        orlo = [(0.10, 0.46), (0.34, 0.44), (0.58, 0.34), (0.68, 0.12), (0.62, -0.14), (0.46, -0.34), (0.22, -0.46), (0.04, -0.52)]
        q += [("c", (l * xa, za, 0.06), (l * xb, zb, 0.07), 0.055, 0.055) for (xa, za), (xb, zb) in zip(orlo, orlo[1:])]
        for x, z, r in ((0.40, 0.42, 0.12), (0.70, 0.22, 0.10), (0.62, -0.14, 0.08), (0.34, -0.42, 0.09), (0.14, 0.50, 0.08)):
            q += [("t", (l * x, z, -0.02), (l * x, z, 0.14), r, r * 0.92), ("t", (l * x, z, 0.13), (l * x, z, 0.18), r * 0.45, r * 0.36)]
    S["targa"] = fai("lcr_targa", q, 0.0165, 1500, 1)
    # aquila a due teste, bassorilievo (larga 1,7, alta 1)
    q = [("u", (0, 0.48, 0.0), (0.15, 0.27, 0.08)), ("c", (0, 0.24, 0.02), (0, 0.04, 0.02), 0.09, 0.14)]
    for l in (-1, 1):
        q += [("c", (l * 0.07, 0.66, 0.02), (l * 0.16, 0.86, 0.03), 0.055, 0.045), ("u", (l * 0.18, 0.89, 0.04), (0.06, 0.05, 0.05)), ("c", (l * 0.21, 0.89, 0.05), (l * 0.31, 0.86, 0.05), 0.030, 0.012),
              ("c", (l * 0.10, 0.28, 0.02), (l * 0.30, 0.10, 0.04), 0.045, 0.03)] + penne(l, 0.12, 0.60, 0.03, 7, 0.68, -0.75, 0.62, 0.052)
    S["aquila"] = fai("lcr_aquila", q, 0.0150, 900, 1)
    # uccello posato in cima ai fiori (verso destra), lungo 1
    q = [("u", (0.05, 0.28, 0.0), (0.25, 0.13, 0.12), 0.45), ("u", (0.30, 0.50, 0.0), (0.085, 0.08, 0.075)), ("c", (0.20, 0.38, 0.0), (0.30, 0.48, 0.0), 0.09, 0.07), ("c", (0.36, 0.50, 0.0), (0.47, 0.47, 0.0), 0.030, 0.010),
         ("c", (-0.10, 0.22, 0.0), (-0.50, 0.10, 0.0), 0.08, 0.04), ("c", (0.06, 0.34, 0.10), (-0.26, 0.16, 0.10), 0.06, 0.03), ("c", (0.06, 0.34, -0.10), (-0.26, 0.16, -0.10), 0.06, 0.03), ("c", (0.05, 0.20, 0.04), (0.05, 0.0, 0.04), 0.035, 0.04)]
    S["uccello"] = fai("lcr_uccello", q, 0.0150, 520, 1)
    # arpia sul fianco: busto, ala, coda di foglie (alta 1,2)
    q = [("u", (0, 0.72, 0.05), (0.13, 0.20, 0.11)), ("c", (0, 0.58, 0.04), (-0.05, 0.22, 0.03), 0.13, 0.08), ("c", (-0.05, 0.22, 0.03), (0.02, 0.0, 0.02), 0.08, 0.03)] + viso(0.03, 1.02, 0.07, 0.105) + penne(-1, 0.05, 0.84, -0.02, 5, 0.52, -1.35, 0.1, 0.05) + penne(1, 0.05, 0.84, -0.02, 4, 0.36, -1.35, 0.2, 0.05)
    S["arpia"] = fai("lcr_arpia", q, 0.0145, 800, 1)
    S["foglia"], S["testa"], S["frutta"] = scultura.leggera("palla_foglia", 90) if "palla_foglia" in scultura._SCULTURE else foglia_acanto(), B_["testina_piccola"], scultura.leggera("pigna", 260)
    # stemma inquartato con la corona (largo 1, alto 1,5)
    q = [("t", (0, -0.05, 0.0), (0, -0.05, 0.10), 0.42, 0.40), ("t", (0, -0.20, 0.0), (0, -0.20, 0.10), 0.36, 0.34), ("c", (0, -0.52, 0.11), (0, 0.34, 0.11), 0.030, 0.030), ("c", (-0.38, -0.06, 0.11), (0.38, -0.06, 0.11), 0.030, 0.030), ("u", (0.19, 0.14, 0.11), (0.11, 0.11, 0.06)),
         ("u", (-0.18, -0.27, 0.11), (0.10, 0.12, 0.06)), ("c", (-0.18, 0.04, 0.11), (-0.18, 0.24, 0.11), 0.035, 0.035), ("c", (0.12, -0.18, 0.11), (0.24, -0.34, 0.11), 0.03, 0.03), ("t", (0, 0.42, 0.06), (0, 0.56, 0.06), 0.27, 0.34)]
    q += [("u", (0.30 * math.cos(t), 0.64, 0.06 + 0.26 * math.sin(t)), (0.065, 0.10, 0.065)) for t in (2 * math.pi * k / 10 for k in range(10))]
    for l in (-1, 1):
        orlo = [(0.10, 0.44), (0.34, 0.40), (0.47, 0.20), (0.44, -0.08), (0.48, -0.30), (0.30, -0.50), (0.08, -0.60)]
        q += [("c", (l * xa, za, 0.08), (l * xb, zb, 0.08), 0.055, 0.055) for (xa, za), (xb, zb) in zip(orlo, orlo[1:])] + [("t", (l * x, z, 0.0), (l * x, z, 0.17), e, e * 0.9) for x, z, e in ((0.47, 0.30, 0.10), (0.50, -0.30, 0.10), (0.28, -0.54, 0.08))]
    S["stemma"] = fai("lcr_stemma", q, 0.0135, 2000, 1)
    S["putto_alto"], S["testina"] = scultura.leggera("lcr_putto", 520), scultura.leggera("testina", 620)
    S["putto"], S["aquila_piccola"], S["targa_piccola"] = scultura.leggera("nudo", 600), scultura.leggera("lcr_aquila", 300), scultura.leggera("lcr_targa", 520)


def foglia_acanto():
    """foglia di capitello che sale e si arriccia in avanti (alta 1)."""
    q = [("c", (0, 0.0, 0.02), (0, 0.62, 0.08), 0.16, 0.18), ("c", (0, 0.62, 0.08), (0, 0.90, 0.26), 0.18, 0.12), ("c", (0, 0.90, 0.26), (0, 0.80, 0.38), 0.11, 0.06)]
    for l in (-1, 1):
        q += [("c", (0, 0.12 + 0.22 * k, 0.06), (l * (0.27 - 0.03 * k), 0.30 + 0.22 * k, 0.12 + 0.04 * k), 0.06, 0.045) for k in range(3)]
    return scultura.scolpisci("lcr_foglia", q, 0.02, 110, 1)


S_, FOGLIA = {}, None


# ---- primo ordine --------------------------------------------------------------------------------------------------------
BASE = [(0.09, 2.11), (0.09, 2.24), (0.13, 2.26), (0.13, 2.38), (0.08, 2.42), (0.08, 2.50), (0.10, 2.52), (0.10, 2.62), (0.03, 2.68), (0.03, 2.78)]
DADO = [(0.12, 0.0), (0.12, 0.38), (0.06, 0.45), (0.06, 1.72), (0.09, 1.76), (0.15, 1.88), (0.18, 1.92), (0.18, 2.06), (0.12, 2.12)]


def corniciatura(x0, x1, z0, z1, d, w=0.07, r=0.03):
    """specchiatura: il bordo rilevato che gira attorno alle lesene."""
    for a, b in ((x0, x0 + w), (x1 - w, x1)):
        box(ME, a, b, z0, z1, d, d + r)


def primo_ordine(S, B_, sol):
    sol(True)
    box(M, -10.32, 10.32, 0.0, 14.45, -1.60, -0.75)
    for s in (-1, 1):
        box(M, *X(s, 1.40, NB - 0.55), 0.0, 13.6, -0.8, 0.0)
        box(M, *X(s, NB + 0.55, 10.37), 0.0, 13.6, -0.8, 0.0)
        box(M, *X(s, NB - 0.55, NB + 0.55), 0.0, 5.17, -0.8, 0.0)
        box(M, *X(s, NB - 0.55, NB + 0.55), 7.83, 13.6, -0.8, 0.0)
    box(M, -1.40, 1.40, 5.63, 13.6, -0.8, 0.0)
    sol(False)
    for s in (-1, 1):
        for a, b, d in BASSI + LESENE:
            x0, x1 = X(s, a, b)
            box(M, x0, x1, 2.7, 11.9, -0.3, d)
            corsa(ME, [(x0, -0.05), (x0, d), (x1, d), (x1, -0.05)], BASE, -0.2)
            corsa(ZO, [(x0, -0.05), (x0, d), (x1, d), (x1, -0.05)], DADO, -0.2)
        x0, x1 = X(s, 3.6, 9.0)
        corsa(ME, [(x0, 0.0), (x1, 0.0)], BASE, -0.2)
        corsa(ZO, [(x0, 0.0), (x1, 0.0)], DADO, -0.2)
        for a, b, d in LESENE:
            x0, x1 = X(s, a, b)
            c = (x0 + x1) / 2
            corniciatura(x0, x1, 2.78, 10.70, d)
            medaglia(c, 5.42, 0.36, d)
            lunetta(c, 2.80, 0.42, d)
            lunetta(c, 10.64, 0.42, d, -1)
            capitello_cavalli(c, d, (b - a) / 2, 10.70, 1.20)
        for a, b, d, verso in ((5.72, 6.19, 0.105, 1), (7.26, 7.76, 0.105, -1), (8.84, 9.32, 0.08, 1), (3.34, 3.75, 0.11, -1)):       # strisce: mezzi ornati verso la lesena
            x0, x1 = X(s, a, b)
            c, q = (x1 if s * verso > 0 else x0), -s * verso
            box(ME, *sorted((c + q * (b - a), c + q * (b - a - 0.06))), 2.78, 10.70, d, d + 0.025)
            medaglia(c, 5.42, 0.33, d, mezza=q)
            lunetta(c, 2.80, 0.36, d, 1, (q < 0, q > 0))
            lunetta(c, 10.64, 0.36, d, -1, (q < 0, q > 0))
            capitello_cavalli((x0 + x1) / 2, d, (b - a) / 2, 10.70, 1.20, -s * verso)
        c = s * 8.30                                       # specchio incassato: l'agnello e gli altri animali
        medaglia(c, 5.42, 0.34, 0.0, S["agnello"])
        lunetta(c, 2.80, 0.42, 0.0)
        lunetta(c, 10.55, 0.42, 0.0, -1)
        box(RE, *X(s, 7.76, 8.84), 10.70, 11.85, -0.1, 0.02)
        nicchia_bassa(S, B_, s)
        # capo della facciata sul fianco: la lesena gira
        prima = lato(s, 10.37, 0.0)
        a, b = sorted((-s * 0.31, s * 0.55))
        box(M, a, b, 2.7, 11.9, -0.2, 0.0)
        for f0, f1, e in ((0.0, 0.41, 0.12), (0.41, 1.78, 0.06), (1.78, 1.95, 0.12), (1.95, 2.11, 0.18)):
            box(ZO, *sorted((-s * 0.31, s * 1.4)), f0, f1, -0.1, e)
        for f0, f1, e in ((2.11, 2.42, 0.11), (2.42, 2.78, 0.06)):
            box(ME, *sorted((-s * 0.31, s * 1.4)), f0, f1, -0.1, e)
        box(M, *sorted((-s * 0.31, s * 1.55)), 0.0, 14.4, -0.3, 0.0)
        capitello_cavalli(s * 0.05, 0.0, 0.32, 10.70, 1.20, s)
        kit.frame[:] = prima


def nicchia_bassa(S, B_, s):
    c = s * NB
    box(ME, c - 0.60, c + 0.60, 5.05, 5.17, -0.75, 0.10)
    arco_muro(ME, c, 7.28, 0.55, c - 0.86, c + 0.86, 7.90, -0.30, 0.05, n=14)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.55, c + q * 0.86)), 5.0, 7.28, -0.30, 0.05)
        box(ME, *sorted((c + q * 0.55, c + q * 0.63)), 5.17, 7.28, 0.05, 0.09)
        box(ME, *sorted((c + q * 0.86, c + q * 0.94)), 5.40, 7.0, -0.1, 0.03)
        for i in range(6):                                 # il festone sottile sul fianco
            posa(FI, B_["alloro"], c + q * 0.97, 5.55 + 0.25 * i, 0.0, 0.42, 1, giro=math.pi / 2)
        posa(FI, B_["fiore"], c + q * 0.70, 7.68, 0.05, 0.62)
        posa(FI, B_["girale"], c + q * 0.72, 7.45, 0.04, 0.34, q)
        box(ME, *sorted((c + q * 0.66, c + q * 0.96)), 7.30, 7.86, -0.1, 0.075)
        rotolo(FI, c + q * 0.82, 8.02, 0.11, 0.0, 0.18, q, 0.04)
    arco(ME, c, 7.28, 0.55, 0.55, 0.08, 0.05, 0.10, n=16)
    conca(M, c, 0.55, 5.17, 7.28, 0.62, ME)
    box(ME, c - 0.55, c + 0.55, 5.12, 5.19, -0.65, 0.0)
    box(M, c - 0.72, c + 0.72, 7.86, 8.14, -0.1, 0.07)
    posa(FI, S["testina"], c, 7.93, 0.09, 0.42)
    # timpano curvo coi riccioli e il vasetto
    corsa(ME, [(c - 0.80, -0.05), (c - 0.80, 0.12), (c + 0.80, 0.12), (c + 0.80, -0.05)], [(0.0, 8.12), (0.03, 8.15), (0.03, 8.20), (0.13, 8.24), (0.17, 8.27), (0.17, 8.32)], -0.2)
    dentelli(ME, c - 0.80, c + 0.80, 8.15, 8.22, 0.12, 0.21, 0.085)
    arc = [(c + 0.97 * math.sin(t), 7.28 + 1.36 * math.cos(t) + 0.0) for t in (-0.80 + 1.6 * i / 14 for i in range(15))]
    sc = lambda z: 8.27 + (z - arc[0][1]) * (0.37 / (arc[7][1] - arc[0][1]))
    arc = [(c + (x - c) * 0.97 / 0.696, sc(z)) for x, z in arc]
    prisma(M, [(c - 0.95, 8.30)] + [(x, z - 0.04) for x, z in arc] + [(c + 0.95, 8.30)], -0.1, 0.14)
    nastro(ME, arc, 0.12, -0.1, 0.33)
    nastro(ME, [(x, z - 0.10) for x, z in arc[1:-1]], 0.07, 0.0, 0.22)
    for q in (-1, 1):
        rotolo(FI, c + q * 0.43, 8.88, 0.24, 0.02, 0.17, q, 0.06)
        nastro(FI, curva([(c + q * 0.40, 8.64), (c + q * 0.70, 8.72), (c + q * 0.86, 8.52), (c + q * 1.02, 8.36)], 4), 0.09, 0.0, 0.18)
        rotolo(FI, c + q * 1.04, 8.38, 0.09, 0.0, 0.16, q, 0.04)
    lathe(FI, c, 0.12, 8.64, [(0.0, 0.10), (0.08, 0.06), (0.16, 0.16), (0.30, 0.17), (0.40, 0.09), (0.46, 0.10), (0.72, 0.01)], seg=8)
    posa(FI, S["targa"], c, 4.22, 0.02, 1.05)
    lunetta(c, 2.80, 0.62, 0.0)
    lunetta(c, 10.62, 0.65, 0.0, -1)
    box(ME, c - 0.95, c + 0.95, 10.60, 10.72, -0.1, 0.05)
    box(RE, c - 0.93, c + 0.93, 10.78, 11.85, -0.1, 0.025)
    arco(FI, c, 11.28, 0.44, 0.44, 0.10, 0.02, 0.10, n=12, t1=-math.pi)
    posa(FI, B_["sirena"], c, 10.88, 0.03, 1.30, s)
    if s < 0:
        posa(FI, S["battista"], c, 5.24, -0.24, 1.96)
        lathe(FI, c, -0.26, 7.24, [(0.0, 0.14), (0.05, 0.30), (0.10, 0.30), (0.12, 0.12)], seg=12)
    else:
        posa(FI, S["angelo_nicchia"], c, 5.21, -0.20, 1.16)
        lathe(FI, c, -0.24, 7.20, [(0.0, 0.12), (0.05, 0.27), (0.10, 0.27), (0.12, 0.12)], seg=12)


def colonna(S, B_, s):
    """colonna tortile del portale: corda grossa sotto l'anello di fiori, spire sottili sopra, capitello coi cavalli e la figurina."""
    c = s * CX
    corsa(ZO, [(c - 0.74, -0.6), (c - 0.74, CD + 0.72), (c + 0.74, CD + 0.72), (c + 0.74, -0.6)], [(0.09, 0.0), (0.09, 0.40), (0.0, 0.47), (0.0, 1.70), (0.03, 1.74), (0.12, 1.86), (0.20, 1.92), (0.20, 2.05), (0.14, 2.11)], -0.5)
    box(ME, c - 0.70, c + 0.70, 2.10, 2.24, 0.0, CD + 0.70)
    lathe(ME, c, CD, 2.22, [(0.0, 0.70), (0.14, 0.72), (0.18, 0.64), (0.26, 0.63), (0.30, 0.67), (0.40, 0.67), (0.46, 0.60), (0.56, 0.59)], seg=18)
    spire(c, CD, 2.76, 5.52, 0.565, 0.535, 0.128, 0.045, 3, s)
    spire(c, CD, 5.86, 10.86, 0.535, 0.505, 0.150, 0.030, 1, -1)
    fascia_elica(c, CD, 5.98, 10.70, 0.535, 0.505, 0.93, -1, 0.040, 0.006)
    fascia_elica(c, CD, 2.86, 5.40, 0.575, 0.545, 0.80, s, 0.060, 0.020)
    lathe(ME, c, CD, 5.46, [(0.0, 0.56), (0.05, 0.62), (0.12, 0.60), (0.30, 0.60), (0.40, 0.66), (0.44, 0.58), (0.46, 0.54)], seg=16)
    attorno(FI, B_["fiore"], c, CD, 5.60, 0.60, 14, 0.50)
    attorno(FI, B_["fiore"], c, CD, 5.78, 0.60, 14, 0.52, 0.5)
    lathe(ME, c, CD, 10.82, [(0.0, 0.52), (0.03, 0.57), (0.09, 0.57), (0.12, 0.51), (0.50, 0.50), (0.86, 0.60), (1.10, 0.62)], seg=16)
    attorno(FI, S["foglia"], c, CD, 10.92, 0.47, 10, 0.55)
    for k in range(4):
        az = math.pi * (k + 0.5) / 2
        for q in (-1, 1):
            prima = volto(c, CD, az + q * 0.10)
            posa(FI, S["cavallo"], q * 0.10, 11.30, 0.42, 0.66, q)
            kit.frame[:] = prima
    for k in range(4):
        prima = volto(c, CD, math.pi * k / 2)
        for q in (-1, 1):
            rotolo(FI, q * 0.25, 11.62, 0.15, 0.40, 0.62, q, 0.05)
        if k == 0:
            posa(FI, S["putto"], 0.0, 11.02, 0.60, 0.76)
            posa(FI, S["frutta"], 0.0, 11.82, 0.68, 0.20, 1, 0.20)
        elif k != 2:
            posa(FI, S["testa"], 0.0, 11.78, 0.56, 0.8)
        kit.frame[:] = prima
    scultura.abaco(ME, c, CD, 11.86, 12.0, 0.92, 0.26)


def spire(x, d, z0, z1, r0, r1, passo, cavo, capi, s):
    """fusto scanalato a spirale: solchi larghi `passo`, `capi` principi, s = verso."""
    seg, giri = 16, 3
    n = round((z1 - z0) / passo * giri)
    v = []
    for j in range(n + 1):
        z = z0 + (z1 - z0) * j / n
        for i in range(seg):
            a = 2 * math.pi * i / seg
            f = ((z - z0) / passo + s * capi * i / seg) % 1.0
            r = r0 + (r1 - r0) * j / n - cavo * (1 - abs(math.sin(math.pi * f)) ** 0.7)
            v.append(kit.P(x + r * math.cos(a), z, d + r * math.sin(a)))
    kit.add(ME, v, [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(n) for i in range(seg)])


def fascia_elica(x, d, z0, z1, r0, r1, passo, s, largo, alto):
    """il nastro intagliato che sale attorno al fusto."""
    n = round((z1 - z0) / passo * 26)
    for i in range(n):
        a = s * 2 * math.pi * i / 26 + math.pi / 2
        if math.sin(a) < -0.45:
            continue                                       # dietro, contro il muro, non si vede
        z, r = z0 + (z1 - z0) * i / n, r0 + (r1 - r0) * i / n
        prima = volto(x, d, math.pi / 2 - a)
        e = s * largo * 0.35
        kit.add(FI, [kit.P(p, z + q, r + h) for h, w in ((-0.01, 1.0), (alto, 0.75)) for p, q in ((-0.042 * w, -largo * w - e), (0.042 * w, -largo * w + e), (0.042 * w, largo * w + e), (-0.042 * w, largo * w - e))],
                [[3, 2, 1, 0], [4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)])
        kit.frame[:] = prima


# ---- trabeazioni e balaustre ---------------------------------------------------------------------------------------------
ARCH = [(0.02, 11.88), (0.02, 12.10), (0.05, 12.12), (0.05, 12.36), (0.08, 12.38), (0.14, 12.50), (0.20, 12.54), (0.20, 12.67)]
FREG = [(0.0, 12.66), (0.0, 13.50)]
CORN = [(0.06, 13.42), (0.10, 13.48), (0.10, 13.74), (0.22, 13.77), (0.31, 13.90), (0.36, 13.93), (0.70, 13.95)]
GOCC = [(0.70, 13.95), (0.72, 13.95), (0.72, 14.17), (0.78, 14.20)]
CIMA = [(0.78, 14.20), (0.84, 14.24), (0.90, 14.36), (0.96, 14.38), (0.96, 14.44), (0.70, 14.54)]


def corona_(x0, x1, d, capi=(1, 1), dietro=-1.0):
    for mat, pr in ((CO, CORN), (ME, GOCC), (SC, CIMA)):
        blocco(mat, x0, x1, d, pr, dietro, capi)
    dentelli(ME, x0 - 0.10 * capi[0], x1 + 0.10 * capi[1], 13.50, 13.73, d + 0.08, d + 0.23, 0.165)


def trabeazione_bassa(S, B_, sol):
    for s in (-1, 1):
        for a, b, d in ((3.70, 10.37, 0.0),) + BASSI[1:] + LESENE:
            x0, x1 = X(s, a, b)
            blocco(ME, x0, x1, d, ARCH, -0.6)
            blocco(M, x0, x1, d, FREG, -0.6)
        for a, b, d in ((3.70, 10.37, 0.02),) + LESENE:
            corona_(*X(s, a, b), d + (0.10 if (a, b, d) not in LESENE else 0.0))
        prima = lato(s, 10.37, 0.0)                        # dentelli che girano sul fianco
        dentelli(ME, *sorted((-s * 0.25, s * 1.4)), 13.50, 13.73, 0.08, 0.23, 0.165)
        kit.frame[:] = prima
        c = s * CX                                         # dado sopra la colonna
        blocco(ME, c - 0.50, c + 0.50, 1.32, [(o, z) for o, z in ARCH], -0.9)
        blocco(M, c - 0.46, c + 0.46, 1.30, FREG, -0.9)
        corona_(c - 0.50, c + 0.50, 1.28)
        for q in (-1, 1):
            prima = lato(q, q * c + 0.50, 0.0)
            dentelli(ME, *sorted((-q * 1.36, -q * 0.75)), 13.50, 13.73, 0.08, 0.23, 0.165)
            kit.frame[:] = prima
        sol(True)
        box(TT, *X(s, 1.36, 4.35), 14.0, 14.56, -0.8, 2.10)
        sol(False)
    # campata di mezzo: architrave liscio, mensoloni e formelle, cornice
    box(M, -2.30, 2.30, 11.85, 14.0, -0.5, 0.02)
    corsa(ME, [(-2.32, 0.02), (2.32, 0.02)], ARCH, -0.3)
    for x in (-2.12, -1.10, 0.0, 1.10, 2.12):
        box(FI, x - 0.14, x + 0.14, 12.70, 13.44, 0.0, 0.22)
        rotolo(FI, x, 13.22, 0.13, 0.2, 0.42, 1, 0.03)
        posa(FI, S["testa"], x, 13.26, 0.42, 0.62)
        posa(FI, S["foglia"], x, 12.74, 0.20, 0.36)
        box(ME, x - 0.17, x + 0.17, 13.40, 13.50, 0.0, 0.62)
    for x in (-1.61, -0.55, 0.55, 1.61):
        box(FR, x - 0.33, x + 0.33, 12.72, 13.36, 0.0, 0.05)
        for q in (-1, 1):
            posa(FI, B_["girale"], x + q * 0.15, 13.12, 0.05, 0.50, q)
            posa(FI, B_["girale"], x + q * 0.14, 12.88, 0.05, 0.42, q, giro=math.pi)
        posa(FI, B_["fiore"], x, 13.02, 0.05, 0.42)
        box(RE, x - 0.38, x + 0.38, 13.44, 13.48, 0.0, 0.60)
    corona_(-1.95, 1.95, 0.62, (0, 0))
    sol(True)
    box(TT, -10.9, 10.9, 14.40, 14.56, -1.7, 0.95)
    box(TT, -2.0, 2.0, 14.40, 14.56, -0.5, 1.30)
    sol(False)


def balaustrata(p, q, z0, z1, pilastri, passo, s=1, forte=()):
    """balaustra lungo il tratto p -> q della pianta: pilastri = posizioni da 0 a 1; forte = quelli larghi e intagliati."""
    h, prima = su_faccia(p, q, s)
    a = z1 - z0
    g = a / 1.14
    box(BA, -h, h, z0, z0 + 0.13 * a, -0.16 * g, 0.10 * g)
    box(BA, -h - 0.02, h + 0.02, z1 - 0.17 * a, z1 - 0.07 * a, -0.17 * g, 0.13 * g)
    box(SC, -h - 0.04, h + 0.04, z1 - 0.07 * a, z1, -0.20 * g, 0.17 * g)
    pos = sorted(pilastri)
    for t in pos:
        w = (0.17 if t in forte else 0.12) * g
        x = min(h - w, max(-h + w, -h + 2 * h * t))
        box(BA, x - w, x + w, z0 + 0.10 * a, z1 - 0.15 * a, -0.15 * g, 0.115 * g)
        if t in forte:
            box(FR, x - w * 0.62, x + w * 0.62, z0 + 0.20 * a, z1 - 0.24 * a, 0.10 * g, 0.135 * g)
        else:
            posa(FI, FOGLIA, x, z0 + 0.48 * a, 0.10 * g, 0.9 * g, 1, giro=math.pi / 2)
    for t0, t1 in zip(pos, pos[1:]):
        x0, x1 = -h + 2 * h * t0 + 0.15 * g, -h + 2 * h * t1 - 0.15 * g
        n = max(1, round((x1 - x0) / passo))
        b = a * 0.70
        for i in range(n):
            lathe(BA, x0 + (x1 - x0) * (i + 0.5) / n, -0.02 * g, z0 + 0.13 * a, [(0.0, 0.115 * g), (0.10 * b, 0.115 * g), (0.13 * b, 0.07 * g), (0.34 * b, 0.125 * g), (0.58 * b, 0.065 * g), (0.86 * b, 0.055 * g), (0.88 * b, 0.10 * g), (b, 0.10 * g)], seg=6)
    kit.frame[:] = prima


def balaustre(S, sol):
    for s in (-1, 1):
        T = [i / 6 for i in range(7)]
        balaustrata((4.35, 1.20), (11.40, 1.20), 14.55, 15.69, T, 0.37, s, (0.0, T[2], T[4], 1.0))
        balaustrata((11.40, 1.20), (11.40, -1.20), 14.55, 15.69, (0.0, 0.5, 1.0), 0.37, s, (0.0, 1.0))
        balaustrata((1.36, 2.36), (4.35, 2.36), 14.55, 15.69, (0.0, 0.5, 1.0), 0.33, s, (0.0, 1.0))
        balaustrata((4.35, 2.36), (4.35, 1.20), 14.55, 15.69, (0.0, 1.0), 0.33, s, (0.0, 1.0))
        balaustrata((1.36, 1.32), (1.36, 2.36), 14.55, 15.69, (0.0, 1.0), 0.33, s, (0.0, 1.0))
    balaustrata((-1.36, 1.36), (1.36, 1.36), 14.55, 15.69, (0.0, 0.5, 1.0), 0.30, 1, (0.5,))
    putti = ((11.12, 1.10, 1), (8.40, 1.20, -1), (5.35, 1.20, 1), (3.95, 2.28, -1), (1.72, 2.28, 1))
    for s in (-1, 1):
        for i, (x, d, v) in enumerate(putti):
            prima = volto(s * x, d, s * (0.35 if i == 0 else -0.12 * v))
            posa(FI, S["putto_palla"], 0.0, 15.68, 0.0, 1.44, s * v)
            kit.frame[:] = prima
    box(FG, -0.42, 0.42, 15.69, 16.36, 0.92, 1.52)         # la Vergine sul pilastro di mezzo
    box(FG, -0.48, 0.48, 16.32, 16.42, 0.88, 1.56)
    posa(FI, S["targa_piccola"], 0.0, 16.02, 1.52, 0.46)
    posa(FI, S["vergine"], 0.0, 16.40, 1.22, 0.98)


# ---- portale -------------------------------------------------------------------------------------------------------------
def virgola(x, z, r, s):
    """ricciolino piatto della cornice intagliata: pochi pezzi, è largo un palmo."""
    pt = [(x + s * r * k * math.cos(a), z - r * k * math.sin(a)) for a, k in ((0.0, 1.0), (1.1, 0.95), (2.2, 0.85), (3.3, 0.72), (4.5, 0.55), (5.8, 0.35))]
    nastro(FI, pt, [0.034, 0.034, 0.032, 0.030, 0.027, 0.022], 0.05, 0.095)


def portale(S, B_, sol):
    sol(True)
    box(LE, -1.46, 1.46, 0.0, 5.64, -0.75, -0.42)
    sol(False)
    for x in range(-2, 2):                                 # battenti a formelle
        for j, (z0, z1) in enumerate(((0.12, 1.05), (1.15, 2.08), (2.18, 3.02), (3.14, 3.90), (3.98, 4.74), (4.82, 5.56))):
            a = 0.725 * x + 0.06
            box(LE, a, a + 0.605, z0, z1, -0.43, -0.385)
            box(BU, a + 0.10, a + 0.505, z0 + 0.10, z1 - 0.10, -0.39, -0.38)
    box(BU, -0.012, 0.012, 0.05, 5.6, -0.42, -0.375)
    for s in (-1, 1):
        box(ME, *X(s, 1.45, 1.60), 0.0, 5.84, -0.45, 0.24)
        box(ME, *X(s, 1.60, 1.70), 0.0, 5.94, -0.45, 0.17)
        box(ME, *X(s, 1.70, 1.92), 0.0, 6.02, -0.2, 0.12)
        box(ME, *X(s, 1.90, 2.17), 4.95, 6.02, -0.2, 0.10)
        rotolo(FI, s * 2.02, 4.72, 0.15, 0.0, 0.14, s, 0.04)
        box(ZO, *X(s, 1.45, 1.95), 0.0, 0.25, -0.45, 0.27)
        rotolo(FI, s * 1.80, 6.42, 0.29, 0.02, 0.22, s, 0.07)
        nastro(FI, curva([(s * 1.70, 6.70), (s * 1.40, 6.66), (s * 1.26, 6.90), (s * 1.30, 7.18)], 5), 0.13, 0.0, 0.22)
        rotolo(FI, s * 1.33, 7.05, 0.14, 0.02, 0.24, -s, 0.05)
        box(ME, *X(s, 1.02, 1.16), 6.24, 7.25, -0.1, 0.18)
        # mensole laterali del timpano
        corsa(ME, [(X(s, 0.98, 1.58)[0], -0.05), (X(s, 0.98, 1.58)[0], 0.18), (X(s, 0.98, 1.58)[1], 0.18), (X(s, 0.98, 1.58)[1], -0.05)], [(0.0, 7.20), (0.02, 7.24), (0.10, 7.30), (0.16, 7.36), (0.16, 7.46)], -0.2)
        dentelli(ME, *X(s, 0.98, 1.58), 7.24, 7.31, 0.18, 0.27, 0.08)
        rotolo(FI, s * 1.70, 7.44, 0.11, 0.05, 0.30, s, 0.04)
        rotolo(FI, s * 1.14, 7.84, 0.25, 0.05, 0.30, -s, 0.07)
        nastro(FI, curva([(s * 0.96, 7.95), (s * 0.84, 7.98), (s * 0.74, 8.10), (s * 0.80, 8.32)], 4), 0.12, 0.05, 0.28)
        rotolo(FI, s * 0.68, 8.36, 0.17, 0.05, 0.28, s, 0.06)
        lathe(FI, s * 1.50, 0.20, 7.46, [(0.0, 0.13), (0.10, 0.07), (0.20, 0.16), (0.34, 0.17), (0.42, 0.10), (0.48, 0.15)], seg=8)      # vasetti di frutti
        posa(FI, S["frutta"], s * 1.50, 7.86, 0.20, 0.42, 1, 0.40)
    box(ME, -1.60, 1.60, 5.63, 5.84, -0.45, 0.24)
    box(ME, -1.70, 1.70, 5.84, 5.94, -0.45, 0.17)
    box(ME, -2.17, 2.17, 5.94, 6.10, -0.2, 0.15)
    box(ME, -2.22, 2.22, 6.10, 6.24, -0.2, 0.22)
    box(M, -1.12, 1.12, 6.24, 7.40, -0.1, 0.10)
    arcata = [(1.05 * math.sin(t), 6.45 + 1.58 * math.cos(t)) for t in (-0.98 + 1.96 * i / 18 for i in range(19))]
    alza = lambda z: 7.36 + (z - arcata[0][1]) * (0.66 / (arcata[9][1] - arcata[0][1]))
    arcata = [(x * 1.05 / 0.872, alza(z)) for x, z in arcata]
    prisma(M, [(-1.02, 7.30)] + [(x * 0.97, z - 0.05) for x, z in arcata] + [(1.02, 7.30)], -0.1, 0.14)
    nastro(ME, arcata, 0.14, -0.1, 0.40)
    nastro(ME, [(x * 0.93, z - 0.13) for x, z in arcata], 0.08, 0.0, 0.28)
    for (xa, za), (xb, zb) in zip(arcata, arcata[1:]):
        for t in (0.25, 0.75):
            x, z = (xa + (xb - xa) * t) * 0.96, za + (zb - za) * t - 0.09
            tube(ME, (x, z, 0.2), (x, z, 0.34), 0.026, seg=4)
    # stemma coi trofei
    for q in (-1, 1):
        for a, ln in ((0.35, 0.85), (0.75, 0.80), (-0.35, 0.70), (-0.8, 0.62)):
            tube(FI, (0, 6.86, 0.16), (q * ln * math.cos(a), 6.86 + ln * math.sin(a) * 0.8, 0.14), 0.05, 0.035, seg=5)
            posa(FI, FOGLIA, q * ln * math.cos(a), 6.86 + ln * math.sin(a) * 0.8, 0.12, 1.0, 1, giro=a if q > 0 else math.pi - a)
        posa(FI, B_["conchiglia"], q * 0.62, 6.62, 0.12, 0.50)
    posa(FI, S["stemma"], 0.0, 6.86, 0.22, 1.0)
    # sfondo intagliato e San Domenico
    box(FR, -2.05, 2.05, 8.10, 11.72, -0.1, 0.05)
    box(M, -1.72, 1.72, 8.10, 11.32, 0.0, 0.065)
    box(FR, -1.36, 1.36, 8.10, 10.98, 0.0, 0.080)
    box(M, -0.30, 0.30, 8.10, 11.00, 0.0, 0.095)
    for s in (-1, 1):
        for i in range(10):                                # la cornice: riccioli a coppie e fiorellini
            z = 8.28 + 0.345 * i
            for q in (-1, 1):
                virgola(s * 1.89 + q * 0.075, z, 0.075, q)
            posa(FI, B_["fiore"], s * 1.89, z + 0.17, 0.05, 0.36)
        for i in range(5):
            for q in (-1, 1):
                virgola(s * (0.46 + 0.33 * i), 11.53 + q * 0.075, 0.08, -s)
            posa(FI, B_["fiore"], s * 1.54, 8.45 + 0.66 * i, 0.06, 0.45)
        for x in (0.50, 1.08):
            posa(FI, B_["fiore"], s * x, 11.15, 0.06, 0.45)
        c, e0, e1 = s * 0.83, 0.075, 0.125                 # il campo: un albero di volute piatte, come ritagliato
        nastro(FI, curva([(c, 8.30), (c, 9.2), (c, 10.80)], 3), 0.07, e0, e1)
        for z, rr, dx, su in ((8.62, 0.17, 0.27, 1), (9.02, 0.13, 0.17, -1), (9.42, 0.16, 0.28, 1), (9.84, 0.13, 0.20, -1), (10.20, 0.15, 0.28, 1), (10.62, 0.12, 0.25, -1)):
            for q in (-1, 1):
                nastro(FI, curva([(c, z - su * 0.24), (c + q * dx * 0.45, z - su * 0.21), (c + q * (dx + rr * 0.55), z - su * 0.10), (c + q * (dx + rr), z)], 4), [0.05 + 0.002 * k for k in range(13)], e0, e1)
                chiocciola(FI, c + q * dx, z, rr, e0, e1, q, 1.25, 0.34)
            posa(FI, FOGLIA, c, z + 0.06, e0, 1.15, 1, giro=math.pi / 2)
    posa(FI, B_["conchiglia"], 0.0, 11.52, 0.06, 0.70)
    corsa(ME, [(-0.40, 0.0), (-0.40, 0.62), (0.40, 0.62), (0.40, 0.0)], [(0.0, 8.0), (0.05, 8.04), (0.0, 8.12), (0.0, 8.44), (0.08, 8.50), (0.08, 8.62)], -0.2)
    posa(FI, S["testa"], 0.0, 8.27, 0.62, 0.9)
    for q in (-1, 1):
        rotolo(FI, q * 0.36, 8.27, 0.13, 0.55, 0.70, q, 0.04)
    posa(FI, S["domenico"], -0.05, 8.62, 0.34, 1.05)


# ---- secondo ordine ------------------------------------------------------------------------------------------------------
ARCH2 = [(0.02, 23.46), (0.02, 23.62), (0.05, 23.64), (0.05, 23.78), (0.13, 23.86), (0.13, 23.95)]
CORN2 = [(0.05, 24.38), (0.08, 24.43), (0.08, 24.66), (0.18, 24.69), (0.24, 24.74), (0.56, 24.76)]
GOCC2 = [(0.56, 24.76), (0.58, 24.76), (0.58, 24.86), (0.62, 24.88)]
CIMA2 = [(0.62, 24.88), (0.70, 24.94), (0.77, 24.95), (0.77, 25.00), (0.50, 25.06)]


def secondo_ordine(S, B_, sol):
    sol(True)
    box(MA, -7.45, 7.45, 14.4, 25.0, -1.70, -1.55)
    for s in (-1, 1):
        for a, b in ((1.14, NA - 0.52), (NA + 0.52, 7.45)):
            box(MA, *X(s, a, b), 14.4, 25.0, -1.6, DA)
        box(MA, *X(s, NA - 0.52, NA + 0.52), 14.4, 18.05, -1.6, DA)
        box(MA, *X(s, NA - 0.52, NA + 0.52), 20.18, 25.0, -1.6, DA)
    box(MA, -1.14, 1.14, 14.4, 15.9, -1.6, DA)
    box(MA, -1.14, 1.14, 20.84, 25.0, -0.05, DA)            # sopra il finestrone: sottile davanti, perché la volta sale verso il fondo
    box(MA, -1.14, 1.14, 21.55, 25.0, -1.6, 0.0)
    box(MA, 7.4, 8.48, 14.4, 24.4, -1.9, -0.95)             # solo a destra: il pezzo di muro rimasto nudo
    sol(False)
    for s in (-1, 1):
        for a, b, d in ALTI + LESENE_A:
            x0, x1 = X(s, a, b)
            box(MA, x0, x1, 14.5, 23.5, -0.2, d)
            corsa(MB, [(x0, -0.05), (x0, d), (x1, d), (x1, -0.05)], [(0.08, 14.55), (0.08, 15.2), (0.04, 15.3), (0.04, 15.5)], -0.2)
        for a, b, d in LESENE_A:
            x0, x1 = X(s, a, b)
            c = (x0 + x1) / 2
            corniciatura(x0, x1, 15.5, 22.30, d, 0.06)
            medaglia(c, 18.64, 0.30, d)
            lunetta(c, 22.24, 0.36, d, -1)
            capitello_aquile(S, B_, c, d, (b - a) / 2, 22.30, 1.18)
        for a, b, d, verso in ((5.92, 6.44, 0.27, 1), (3.33, 3.86, 0.33, -1)):
            x0, x1 = X(s, a, b)
            c, q = (x1 if s * verso > 0 else x0), -s * verso
            medaglia(c, 18.64, 0.28, d, mezza=q)
            lunetta(c, 22.24, 0.30, d, -1, (q < 0, q > 0))
            capitello_cavalli((x0 + x1) / 2, d, (b - a) / 2, 22.30, 1.18, q)
        # orlo esterno: tralcio, arpia, rampa a voluta
        for i in range(14):
            posa(FI, FOGLIA, s * 7.51, 16.3 + 0.32 * i, 0.26, 1.05, 1, giro=math.pi / 2)
        posa(FI, S["arpia"], s * 7.86, 20.78, 0.20, 1.06, s)
        ln = curva([(s * 7.76, 15.6), (s * 7.76, 16.9), (s * 7.80, 17.9), (s * 7.98, 18.55), (s * 8.26, 18.78), (s * 8.50, 18.60), (s * 8.52, 18.36)], 4)
        nastro(MB, ln, [0.34] * 14 + [0.34 - 0.012 * i for i in range(len(ln) - 14)], -0.35, 0.16)
        nastro(FI, ln[:-3], 0.14, 0.1, 0.21)
        rotolo(MB, s * 8.44, 18.42, 0.17, -0.35, 0.20, s, 0.05)
        rotolo(FG, s * 7.95, 18.98, 0.16, -0.2, 0.18, -s, 0.05)
        for x in (8.62, 8.98, 9.30):
            rotolo(FG, s * x, 15.82, 0.14, -0.2, 0.16, s, 0.04)
        nicchia_alta(S, B_, s)
        x0, x1 = X(s, 3.86, 5.92)
        box(RE, x0, x1, 22.30, 23.40, 0.0, DA + 0.02)
        box(MB, x0, x1, 22.18, 22.30, 0.0, DA + 0.05)
        posa(FI, S["aquila"], (x0 + x1) / 2, 22.33, DA + 0.02, 1.06)
        # fianco del corpo alto
        prima = lato(s, 7.63, 0.0)
        for a, b, m, z0, z1, e in ((-0.27, 1.5, MB, 23.46, 23.95, 0.08), (-0.27, 1.6, MA, 14.5, 23.5, 0.0)):
            box(m, *sorted((s * a, s * b)), z0, z1, -0.3, e)
        kit.frame[:] = prima
        for a, b, d in ((1.3, 7.63, DA),) + ALTI + LESENE_A:
            x0, x1 = X(s, a, b)
            blocco(MB, x0, x1, d, ARCH2, -0.6)
            blocco(MA, x0, x1, d, [(0.0, 23.94), (0.0, 24.44)], -0.6)
        for a, b, d in ((3.0, 7.74, 0.27), (2.42, 3.33, 0.60), (6.44, 7.74, 0.39)):
            corona2(*X(s, a, b), d)
        prima = lato(s, 7.74, 0.0)
        dentelli(MB, *sorted((-s * 0.3, s * 1.4)), 24.46, 24.65, 0.06, 0.18, 0.13)
        kit.frame[:] = prima
    blocco(MB, -1.4, 1.4, DA, ARCH2, -0.6, (0, 0))
    corona2(-2.5, 2.5, 0.52, (0, 0))
    box(MA, -2.5, 2.5, 23.94, 24.44, -0.3, 0.44)
    box(MB, -2.5, 2.5, 23.46, 23.95, -0.3, 0.50)
    # fascia reticolata con quattro rose
    box(RE, -2.52, 2.52, 22.42, 23.14, -0.1, DA + 0.03)
    for z0, z1 in ((22.34, 22.42), (23.14, 23.24)):
        box(MB, -2.52, 2.52, z0, z1, -0.1, DA + 0.08)
    for x in (-1.58, -0.55, 0.55, 1.58):
        if abs(x) > 1:
            petali(FI, x, 22.78, 0.27, DA + 0.03, 8)
            arco(FI, x, 22.78, 0.22, 0.22, 0.06, DA, DA + 0.09, n=12, t1=2 * math.pi)
            ball(FI, x, 22.78, DA + 0.06, 0.07, seg=6)
        else:
            for a in range(4):
                posa(FI, B_["girale"], x + 0.14 * math.cos(a * math.pi / 2 + 0.785), 22.78 + 0.14 * math.sin(a * math.pi / 2 + 0.785), DA + 0.02, 0.44, 1, giro=a * math.pi / 2)
    finestrone(S, B_)
    sol(True)
    box(TT, -8.35, 8.35, 24.90, 25.08, -1.7, 1.0)
    sol(False)


def corona2(x0, x1, d, capi=(1, 1)):
    for mat, pr in ((CO, CORN2), (MB, GOCC2), (SC, CIMA2)):
        blocco(mat, x0, x1, d, pr, -1.0, capi)
    dentelli(MB, x0 - 0.08 * capi[0], x1 + 0.08 * capi[1], 24.46, 24.65, d + 0.06, d + 0.18, 0.13)


def capitello_aquile(S, B_, x, d, w, z0, alto):
    """capitello dell'ordine alto: foglie sotto, due uccelli ad ali aperte."""
    box(MB, x - w, x + w, z0, z0 + 0.07, -0.1, d + 0.05)
    box(FI, x - w * 0.92, x + w * 0.92, z0 + 0.07, z0 + alto - 0.13, -0.1, d + 0.03)
    n = max(2, round(w * 2 / 0.24))
    for i in range(n):
        posa(FI, S["foglia"], x - w + 2 * w * (i + 0.5) / n, z0 + 0.05, d, 0.46)
    for q in (-1, 1):
        posa(FI, S["cavallo"], x + q * w * 0.95, z0 + 0.40, d + 0.03, 0.66, q)
        for a in (-0.5, -0.1, 0.3, 0.7):
            posa(FI, FOGLIA, x + q * (0.10 + 0.18 * math.cos(a)), z0 + 0.72 + 0.22 * math.sin(a), d + 0.08, 1.35, 1, giro=a if q > 0 else math.pi - a)
    ball(FI, x, z0 + 0.74, d + 0.14, 0.09, seg=8)
    box(MB, x - w * 1.3, x + w * 1.3, z0 + alto - 0.13, z0 + alto, -0.1, d + 0.13)


def finestrone(S, B_):
    f, zf = -1.50, 20.36                                   # l'arco in fondo sta piu' in alto di quello davanti: la volta sale
    arco_muro(MA, 0, 19.70, 1.14, -1.4, 1.4, 21.0, -0.05, DA, n=16)
    n = 16
    v = [kit.P(1.14 * math.cos(math.pi * i / n), z + 1.14 * math.sin(math.pi * i / n), d) for z, d in ((19.70, 0.0), (zf, f)) for i in range(n + 1)]
    v += [kit.P(q * 1.14, 15.8, d) for q in (1, -1) for d in (0.0, f)]
    kit.add(MA, v, [[i, i + 1, n + 2 + i, n + 1 + i][::-1] for i in range(n)] + [[2 * n + 2, 0, n + 1, 2 * n + 3], [2 * n + 4, 2 * n + 5, 2 * n + 1, n]])
    box(BU, -1.14, 1.14, 15.8, zf, f - 0.1, f)
    half_disc(BU, 0, zf, 1.14, f - 0.1, f, seg=16)
    box(VE, -1.06, 1.06, 15.85, zf - 0.06, f, f + 0.02)
    half_disc(VE, 0, zf, 1.05, f, f + 0.02, seg=16)
    for x in (-1.10, -0.55, 0.0, 0.55, 1.10):
        box(FE, x - 0.022, x + 0.022, 15.8, zf, f, f + 0.05)
    for z in (16.6, 17.4, 18.2, 19.0, 19.7, zf):
        box(FE, -1.12, 1.12, z - 0.022, z + 0.022, f, f + 0.05)
    for a in (0.42, 0.95, math.pi / 2, math.pi - 0.95, math.pi - 0.42):
        tube(FE, (0.35 * math.cos(a), zf + 0.35 * math.sin(a), f + 0.03), (1.08 * math.cos(a), zf + 1.08 * math.sin(a), f + 0.03), 0.02, seg=4)
    arco(FE, 0, zf, 0.33, 0.33, 0.04, f, f + 0.05, n=10)
    arco(ME, 0, 19.70, 1.14, 1.14, 0.09, 0.0, DA + 0.14, n=20)
    arco(MB, 0, 19.70, 1.23, 1.23, 0.20, 0.0, DA + 0.07, n=20)
    arco(MB, 0, 19.70, 1.43, 1.43, 0.10, 0.0, DA + 0.17, n=20)
    for i in range(11):
        a = 0.35 + (math.pi - 0.7) * i / 10
        posa(FI, B_["fiore"], 1.33 * math.cos(a), 19.70 + 1.33 * math.sin(a), DA + 0.06, 0.40)
    for s in (-1, 1):
        box(MB, *X(s, 1.14, 1.23), 15.0, 19.70, 0.0, DA + 0.14)
        box(MB, *X(s, 1.14, 1.60), 15.0, 19.20, 0.0, DA + 0.07)
        box(MB, *X(s, 1.52, 1.62), 15.0, 19.15, 0.0, DA + 0.14)
        box(MB, *X(s, 1.23, 1.90), 19.15, 20.05, 0.0, DA + 0.10)
        box(MB, *X(s, 1.20, 1.97), 20.05, 20.17, 0.0, DA + 0.22)
        box(MB, *X(s, 1.10, 1.28), 19.50, 19.66, -0.5, DA + 0.20)
        for i in range(8):
            posa(FI, B_["fiore"], s * 1.38, 16.1 + 0.40 * i, DA + 0.06, 0.40)
        posa(FI, B_["fiore"], s * 1.62, 19.62, DA + 0.10, 0.80)
        rotolo(FI, s * 1.46, 20.36, 0.17, 0.0, DA + 0.18, -s, 0.05)
        nastro(FI, curva([(s * 1.40, 20.55), (s * 1.70, 20.50), (s * 1.86, 20.72), (s * 1.78, 20.98)], 5), 0.13, 0.0, DA + 0.18)
        rotolo(FI, s * 1.68, 20.98, 0.15, 0.0, DA + 0.18, s, 0.05)
        ball(FI, s * 1.66, 21.44, DA + 0.10, 0.27, seg=10)
        if s < 0:
            lathe(FI, s * 1.66, DA + 0.10, 21.62, [(0.0, 0.16), (0.10, 0.10), (0.42, 0.0)], seg=8)
        rotolo(FI, s * 0.76, 21.30, 0.15, 0.0, DA + 0.18, s, 0.05)
        nastro(FI, curva([(s * 0.90, 21.22), (s * 0.94, 21.46), (s * 0.78, 21.66), (s * 0.90, 21.86)], 5), 0.14, 0.0, DA + 0.18)
        rotolo(FI, s * 0.80, 21.80, 0.13, 0.0, DA + 0.18, -s, 0.05)
    box(MB, -0.48, 0.48, 21.06, 21.60, 0.0, DA + 0.16)
    box(MB, -0.55, 0.55, 21.60, 21.72, 0.0, DA + 0.34)
    lathe(FI, 0.0, DA + 0.14, 21.72, [(0.0, 0.38), (0.10, 0.34), (0.34, 0.27), (0.56, 0.22), (0.64, 0.10)], seg=20, squash=0.62, folds=(6, 0.13, 0.8))      # quel che resta di una statua
    prisma(FI, [(-0.13, 21.10), (0.13, 21.10), (0.17, 21.72), (-0.17, 21.72)], 0.0, DA + 0.36)
    ball(FI, 0, 21.02, DA + 0.24, 0.13, seg=8)


def nicchia_alta(S, B_, s):
    c = s * NA
    arco_muro(MA, c, 19.66, 0.52, c - 0.52, c + 0.52, 20.2, -0.8, DA, n=14)
    conca(MA, c, 0.52, 18.05, 19.66, 0.60)
    d = DA
    arco(MB, c, 19.66, 0.52, 0.52, 0.10, 0.0, d + 0.12, n=16)
    arco(MB, c, 19.66, 0.62, 0.62, 0.16, 0.0, d + 0.06, n=16)
    arco(MB, c, 19.66, 0.78, 0.78, 0.07, 0.0, d + 0.14, n=16)
    for q in (-1, 1):
        box(MB, *sorted((c + q * 0.52, c + q * 0.62)), 17.9, 19.66, 0.0, d + 0.12)
        box(MB, *sorted((c + q * 0.62, c + q * 0.80)), 17.9, 19.66, 0.0, d + 0.06)
        box(MB, *sorted((c + q * 0.76, c + q * 0.96)), 19.40, 20.02, 0.0, d + 0.10)
        rotolo(FI, c + q * 0.80, 20.28, 0.15, 0.0, d + 0.14, q, 0.04)
        nastro(FI, curva([(c + q * 0.74, 20.44), (c + q * 0.55, 20.62), (c + q * 0.36, 20.66), (c + q * 0.26, 20.86)], 5), 0.12, 0.0, d + 0.14)
        rotolo(FI, c + q * 0.27, 20.92, 0.13, 0.0, d + 0.14, -q, 0.04)
        rotolo(FI, c + q * 0.92, 17.72, 0.13, 0.0, d + 0.14, q, 0.04)
        rotolo(FI, c + q * 0.96, 18.02, 0.10, 0.0, d + 0.12, -q, 0.04)
    box(MB, c - 0.86, c + 0.86, 17.78, 17.96, -0.5, d + 0.20)
    box(MB, c - 0.70, c + 0.70, 17.50, 17.80, 0.0, d + 0.12)
    posa(FI, S["targa_piccola"], c, 17.42, d, 0.66)
    posa(FI, S["testina"], c, 21.08, d + 0.03, 0.50)
    lathe(FI, c, d + 0.08, 21.22, [(0.0, 0.05), (0.10, 0.11), (0.20, 0.10), (0.34, 0.0)], seg=7)
    posa(FI, S["santo_giglio" if s > 0 else "santa_libro"], c, 18.04, -0.14, 1.12)


# ---- coronamento ---------------------------------------------------------------------------------------------------------
def coronamento(S, B_, sol):
    for s in (-1, 1):
        T = (0.0, 0.5, 1.0)
        balaustrata((4.10, 1.06), (8.52, 1.06), 25.05, 25.78, T, 0.235, s, (0.0, 1.0))
        balaustrata((8.52, 1.06), (8.52, -1.3), 25.05, 25.78, (0.0, 1.0), 0.26, s, (0.0, 1.0))
        balaustrata((1.62, 1.33), (4.10, 1.33), 25.05, 25.78, (0.0, 0.5, 1.0), 0.235, s, (0.0, 1.0))
    balaustrata((-1.62, 1.20), (1.62, 1.20), 25.05, 25.78, (0.0, 1.0), 0.235)
    sol(True)
    box(MB, -3.60, 3.60, 25.0, 27.38, -1.6, 0.30)
    sol(False)
    for z0, z1, e in ((26.62, 26.74, 0.06), (27.28, 27.40, 0.10), (27.40, 27.52, 0.20), (27.52, 27.65, 0.28)):
        box(SC if z1 > 27.5 else MB, -2.5, 2.5, z0, z1, -1.6, 0.30 + e)
    arco(FI, 0, 26.72, 0.52, 0.34, 0.12, 0.2, 0.44, n=14)                                # conchiglia in mezzo all'attico
    petali(FI, 0, 26.76, 0.46, 0.30, 5, 0.0, math.pi)
    for s in (-1, 1):
        x0, x1 = X(s, 2.45, 3.62)
        box(MB, x0, x1, 25.0, 27.4, -1.6, 0.46)
        for z0, z1, e in ((27.30, 27.44, 0.08), (27.44, 27.58, 0.18), (27.58, 27.76, 0.26)):
            box(SC if z1 > 27.7 else MB, x0 - e, x1 + e, z0, z1, -1.6, 0.46 + e)
        rotolo(FI, s * 2.95, 27.02, 0.18, 0.3, 0.54, s, 0.05)
        timpano(B_, s)
        # angioletti ai capi dell'attico, con la voluta su cui siedono
        rotolo(FG, s * 3.86, 26.78, 0.34, -0.1, 0.62, s, 0.06)
        nastro(FG, curva([(s * 3.64, 27.30), (s * 4.00, 27.10), (s * 4.12, 26.60), (s * 3.96, 25.9)], 4), 0.16, -0.1, 0.60)
        posa(FG, S["putto_alto"], s * 3.72, 27.10, 0.42, 1.26, -s)
        # vasetti
        box(FG, *X(s, 4.60, 5.12), 25.05, 26.62, 0.10, 0.80)
        box(FG, *X(s, 4.52, 5.20), 26.62, 26.80, 0.02, 0.88)
        lathe(FG, s * 4.86, 0.45, 26.80, [(0.0, 0.26), (0.08, 0.14), (0.16, 0.20), (0.36, 0.42), (0.62, 0.46), (0.80, 0.40), (0.86, 0.46), (0.94, 0.44)], seg=12, folds=(10, 0.10, 3.0))
        if s > 0:
            posa(FG, S["frutta"], s * 4.86, 27.66, 0.45, 0.80, 1, 0.42)
        else:
            for a in range(5):
                posa(FG, B_["fiore"], s * 4.86 + 0.24 * math.cos(a * 1.3), 27.86 + 0.05 * (a % 2), 0.45 + 0.24 * math.sin(a * 1.3), 1.0, 1, inc=-0.8)
            tube(FG, (s * 4.86, 27.7, 0.45), (s * 4.84, 28.42, 0.42), 0.13, 0.05, seg=6)
        # piedistalli d'angolo a gradini
        for x0, x1, z0, z1, d1 in ((5.78, 7.92, 25.05, 26.12, 0.90), (6.02, 7.74, 26.12, 26.98, 0.80), (5.92, 7.86, 26.98, 27.18, 0.92)):
            box(SC if z1 > 27 else MB, *X(s, x0, x1), z0, z1, -0.6, d1)
        rotolo(FI, s * 6.45, 26.55, 0.16, 0.6, 0.86, -s, 0.05)
        rotolo(FI, s * 7.25, 26.55, 0.16, 0.6, 0.86, s, 0.05)
        posa(FI, S["testa"], s * 6.85, 26.55, 0.80, 1.2)
        rotolo(FG, s * 5.72, 26.30, 0.20, -0.2, 0.60, -s, 0.05)
    lathe(FG, -5.92, 0.40, 26.45, [(0.0, 0.10), (0.30, 0.12), (0.45, 0.20), (0.75, 0.27), (1.05, 0.20), (1.18, 0.0)], seg=10)
    box(FG, -7.45, -6.20, 27.18, 27.34, -0.30, 0.86)
    posa(FI, S["corona_rosario"], -6.84, 27.32, 0.44, 1.55)
    # piedistallo e figura in mezzo
    corsa(MB, [(-0.60, -0.6), (-0.60, 0.72), (0.60, 0.72), (0.60, -0.6)], [(0.04, 27.45), (0.04, 27.58), (0.0, 27.66), (-0.04, 28.20), (0.08, 28.34), (0.12, 28.40), (0.12, 28.55)], -0.4)
    for q in (-1, 1):
        rotolo(FI, q * 0.42, 27.95, 0.16, 0.66, 0.82, q, 0.05)
    posa(FI, S["testa"], 0.0, 27.95, 0.74, 1.3)
    box(MB, -0.72, 0.72, 27.4, 28.0, -0.8, 0.3)
    posa(FG, S["seduta"], 0.0, 28.53, 0.52, 1.0)
    sol(True)
    box(MB, -0.5, 0.5, 27.4, 28.5, -0.6, 0.5)
    sol(False)


def timpano(B_, s):
    """mezzo frontone spezzato e curvo, col bordo di foglie."""
    cur = curva([(3.16, 28.42), (2.82, 28.94), (2.28, 29.42), (1.62, 29.73), (0.94, 29.88)], 4)
    sag = [(s * x, z) for x, z in cur]
    corpo = [(s * 3.20, 27.70)] + sag + [(s * 0.94, 28.85), (s * 1.14, 28.50), (s * 1.08, 28.10), (s * 1.28, 27.70)]
    prisma(MB, corpo, -0.75, 0.52)
    dentro = [(s * (x * 0.90 + 0.24), z - 0.30) for x, z in cur]
    nastro(MB, dentro, 0.26, 0.3, 0.72)
    nastro(CO, [(x, z - 0.24) for x, z in dentro], 0.12, 0.3, 0.62)
    box(MB, *X(s, 2.94, 3.18), 27.76, 28.44, -0.6, 0.74)
    nastro(FG, sag, 0.20, -0.72, 0.86)                     # il bordo scuro
    for i in range(1, len(sag)):
        for t in (0.2, 0.7):
            (xa, za), (xb, zb) = sag[i - 1], sag[i]
            x, z = xa + (xb - xa) * t, za + (zb - za) * t
            a = math.atan2(zb - za, xb - xa)
            nx, nz = -math.sin(a), math.cos(a)
            if nz < 0:
                nx, nz = -nx, -nz
            tube(FG, (x, z, 0.30), (x + nx * 0.17, z + nz * 0.17, 0.90), 0.11, 0.07, seg=6)
            tube(FG, (x, z, -0.45), (x + nx * 0.16, z + nz * 0.16, 0.30), 0.10, 0.10, seg=5)
    terzo = [(x + (s * 1.05 - x) * 0.30, z - 0.62) for x, z in sag]
    nastro(MB, terzo, 0.11, 0.3, 0.66)
    for (xa, za), (xb, zb) in zip(dentro, dentro[1:]):
        for t in (0.0, 0.5):
            x, z = xa + (xb - xa) * t, za + (zb - za) * t - 0.17
            tube(MB, (x, z, 0.5), (x, z, 0.70), 0.032, seg=4)
    arco(MB, s * 2.35, 28.05, 0.24, 0.24, 0.06, 0.3, 0.62, n=12, t1=2 * math.pi)
    petali(FI, s * 2.35, 28.05, 0.24, 0.53, 8)
    rotolo(FI, s * 1.42, 27.95, 0.22, 0.35, 0.74, -s, 0.06)
    nastro(FI, curva([(s * 1.55, 28.12), (s * 1.36, 28.42), (s * 1.48, 28.72), (s * 1.72, 28.84)], 5), 0.17, 0.35, 0.72)


# ---- vasi di fiori -------------------------------------------------------------------------------------------------------
def mazzo(S, B_, x, d, z0, z1, r, seme, mat=FG, dietro=-0.85):
    """cono fitto di fiori: un cuore liscio e tanti boccioli in giro."""
    h = z1 - z0
    prof = [(0.0, 0.62 * r), (0.12 * h, 0.90 * r), (0.32 * h, 1.0 * r), (0.55 * h, 0.90 * r), (0.76 * h, 0.66 * r), (0.92 * h, 0.40 * r), (h, 0.10 * r)]
    lathe(mat, x, d, z0, [(z, q * 0.93) for z, q in prof], seg=12)
    raggio = lambda t: next(ra + (rb - ra) * (t * h - za) / (zb - za) for (za, ra), (zb, rb) in zip(prof, prof[1:]) if t * h <= zb + 1e-6)
    righe = max(6, round(h / 0.165))
    for j in range(righe):
        t = (j + 0.6) / righe
        q = raggio(min(t, 0.999))
        n = max(4, round(2 * math.pi * q / 0.215))
        for i in range(n):
            az = 2 * math.pi * (i + 0.5 * (j % 2) + 0.13 * math.sin(seme + i * 2.7 + j)) / n
            if math.cos(az) < dietro:
                continue
            prima = volto(x, d, az)
            k = 0.092 + 0.016 * math.sin(seme + 5 * i + 3 * j)
            z = z0 + t * h
            if (i + 2 * j) % 5:
                kit.add(mat, [kit.P(k * math.cos(a) * w, z + k * math.sin(a) * w, q * 0.93 + e) for e, w in ((-0.05, 0.60), (0.085, 1.0), (0.030, 0.42)) for a in (0.4 * math.pi * m for m in range(5))],
                        [[5 * u + m, 5 * u + (m + 1) % 5, 5 * u + 5 + (m + 1) % 5, 5 * u + 5 + m] for u in (0, 1) for m in range(5)] + [list(range(10, 15))])
            else:
                posa(mat, FOGLIA, 0.0, z, q * 0.93 - 0.01, 1.05, 1, giro=math.pi / 2 + 0.3 * math.sin(i + j))
            kit.frame[:] = prima


def vasi(S, B_, sol):
    for s in (-1, 1):
        # grandi vasi davanti al finestrone, coi colombi in cima
        x, d = s * 2.92, 1.42
        lathe(FI, x, d, 15.56, [(0.0, 0.30), (0.10, 0.30), (0.16, 0.24), (0.34, 0.40), (0.62, 0.50), (0.88, 0.50), (0.98, 0.44)], seg=22, folds=(11, 0.13, 9.0))
        corsa(MB, [(x - 0.40, d - 0.40), (x - 0.40, d + 0.40), (x + 0.40, d + 0.40), (x + 0.40, d - 0.40)], [(0.0, 16.50), (0.0, 16.92), (0.05, 16.98), (0.10, 17.04), (0.10, 17.16)], -0.2)
        for i in range(8):
            box(FI, x - 0.36 + 0.09 * i + 0.02, x - 0.36 + 0.09 * i + 0.07, 16.60, 16.90, d + 0.39, d + 0.43)
        attorno(FI, S["foglia"], x, d, 17.02, 0.34, 9, 0.62)
        mazzo(S, B_, x, d, 17.16, 19.90, 0.68, 1.0 + s, dietro=-0.5)
        attorno(FG, S["foglia"], x, d, 19.45, 0.24, 6, 0.55)
        posa(FG, S["uccello"], x, 19.90, d, 0.98, -s)
        # vasi d'angolo, sul fastigio a volute
        x, d = s * 9.68, 0.05
        ar = curva([(-0.92, 16.55), (-0.50, 17.05), (0.0, 17.24), (0.50, 17.05), (0.92, 16.55)], 4)
        prisma(MB, [(x - 0.92, 14.5)] + [(x + a, z) for a, z in ar] + [(x + 0.92, 14.5)], -0.55, 0.50)
        nastro(SC, [(x + a, z + 0.05) for a, z in ar], 0.16, -0.62, 0.62)
        for a, z in ar[1:-1]:
            tube(FG, (x + a, z + 0.08, 0.1), (x + a * 1.05, z + 0.20, 0.62), 0.09, 0.05, seg=5)
        for q in (-1, 1):
            rotolo(MB, x + q * 0.95, 16.62, 0.20, -0.4, 0.52, q, 0.05)
            nastro(FG, curva([(x + q * 0.85, 16.75), (x + q * 1.05, 17.0), (x + q * 1.28, 17.30)], 4), 0.20, -0.2, 0.46)
            posa(FG, S["foglia"], x + q * 1.22, 17.02, 0.10, 0.60)
            rotolo(FI, x + q * 0.28, 16.55, 0.24, 0.40, 0.58, -q, 0.05)
        rotolo(FI, x, 15.95, 0.32, 0.4, 0.62, 1, 0.06)
        disc(FG, x, 15.95, 0.16, 0.5, 0.80, seg=10)
        lathe(FI, x, d, 17.10, [(0.0, 0.42), (0.14, 0.34), (0.42, 0.30), (0.56, 0.42), (0.86, 0.60), (1.20, 0.58), (1.40, 0.50), (1.95, 0.48), (2.02, 0.58), (2.16, 0.60), (2.22, 0.55)], seg=16)
        for i in range(16):
            a = 2 * math.pi * i / 16
            tube(FI, (x + 0.50 * math.cos(a), 18.55, d + 0.50 * math.sin(a)), (x + 0.49 * math.cos(a), 19.0, d + 0.49 * math.sin(a)), 0.035, seg=4)
        attorno(FG, S["aquila_piccola"], x, d, 17.75, 0.54, 4, 0.78)
        attorno(FI, S["foglia"], x, d, 19.24, 0.42, 9, 0.70)
        mazzo(S, B_, x, d, 19.38, 21.30, 0.63, 4.0 + s)
        attorno(FG, S["foglia"], x, d, 20.90, 0.20, 6, 0.46)
    sol(True)
    for s in (-1, 1):
        box(MB, *X(s, 8.90, 10.45), 14.5, 17.1, -0.4, 0.4)
    sol(False)


# ---- piedistalli, sagrato ------------------------------------------------------------------------------------------------
def piedistalli(S, B_, sol):
    """i due pilastri ai capi del sagrato: a sinistra San Tommaso, a destra il piedistallo è vuoto."""
    for s in (-1, 1):
        x0, x1 = X(s, 9.85, 11.74)
        sol(True)
        box(ZO, x0, x1, -SOGLIA, 2.0, 0.0, 1.88)
        sol(False)
        corsa(ZO, [(x0, 0.05), (x0, 1.88), (x1, 1.88), (x1, 0.05)], [(0.10, -SOGLIA), (0.10, 0.30), (0.0, 0.38), (0.0, 1.78), (0.04, 1.84), (0.14, 1.92), (0.14, 2.04), (0.08, 2.10)], -0.3)
        c, d = s * 10.72, 1.02
        corsa(ME, [(c - 0.86, d - 0.72), (c - 0.86, d + 0.72), (c + 0.86, d + 0.72), (c + 0.86, d - 0.72)], [(0.0, 2.08), (0.0, 2.52), (-0.03, 2.56)], -0.5)
        # zampa a doppia curva
        pr = [(-0.02, 2.54), (-0.02, 2.66), (-0.14, 2.74), (-0.34, 3.0), (-0.40, 3.30), (-0.28, 3.60), (-0.04, 3.74), (-0.04, 3.80), (0.04, 3.84), (0.04, 3.96)]
        q = 0.78
        corsa(ME, [(c - q, d), (c - q, d + 0.66), (c + q, d + 0.66), (c + q, d - 0.66), (c - q, d - 0.66), (c - q, d - 0.01)], pr, -0.42)
        box(ME, c - 0.80, c + 0.80, 3.84, 3.96, d - 0.68, d + 0.68)
        posa(FI, S["putto"], c, 2.72, d + 0.30, 0.86)
        posa(FI, S["testina"], c, 3.62, d + 0.50, 0.66)
        if s < 0:
            for a in range(3):
                rotolo(FI, c - 0.30 + 0.32 * a, 4.10, 0.16, d - 0.2, d + 0.24 - 0.05 * a, 1 if a % 2 else -1, 0.05)
            box(FI, c - 0.44, c + 0.44, 3.94, 4.12, d - 0.42, d + 0.30)
            posa(FI, S["tommaso"], c, 4.10, d - 0.02, 1.24)


def sagrato(sol):
    sol(True)
    L = 12.05
    for j in range(3):
        e = 0.36 * (2 - j)
        z1 = -0.16 * (2 - j)
        box(GR, -L - e, L + e, -SOGLIA - 0.05, z1 - 0.05, -0.5, 3.36 + e)
        box(GR, -L - e - 0.03, L + e + 0.03, z1 - 0.05, z1, -0.5, 3.39 + e)
    sol(False)
    for x, z in ((-10.62, 0.42), (-9.70, 0.95)):          # il corrimano accanto a San Tommaso
        tube(FE, (x, z, 2.35), (x, z - 0.95, 2.35), 0.025, seg=5)
    tube(FE, (-10.67, 0.40, 2.35), (-9.65, 0.97, 2.35), 0.028, seg=5)


# ---- corpo della chiesa --------------------------------------------------------------------------------------------------
OTX, OTD, OTC = 11.1, 8.5, -18.1                           # ottagono: mezza larghezza, mezza profondità, centro
OTT = [(6.1, OTC + OTD), (OTX, -13.5), (OTX, -22.8), (6.1, OTC - OTD), (-6.1, OTC - OTD), (-OTX, -22.8), (-OTX, -13.5), (-6.1, OTC + OTD)]


CURVO = [(9.7, -9.9), (13.5, -10.2), (18.2, -10.6), (19.3, -10.8), (20.2, -11.2), (20.9, -11.8), (21.3, -12.5), (21.5, -13.1)]


def cornice_giro(pl, z, e=0.34, mat=FC):
    """cornicione che gira attorno a un poligono chiuso (x, d), in senso orario visto dall'alto."""
    prof = [(0.0, z - 0.62), (0.10, z - 0.55), (0.12, z - 0.30), (e * 0.8, z - 0.16), (e, z - 0.12), (e, z)]
    m = tuple((a + b) / 2 for a, b in zip(pl[-1], pl[0]))
    corsa(mat, [m, *pl, m], prof, -0.4)


def tetto(base, colmo, z, h):
    """falde: base = poligono (x, d) in senso orario, colmo = una o due punte (x, d)."""
    c = (sum(p[0] for p in base) / len(base), sum(p[1] for p in base) / len(base))
    fuori = [(c[0] + (x - c[0]) * 1.03, c[1] + (d - c[1]) * 1.03) for x, d in base]
    v = [kit.P(x, z, d) for x, d in fuori] + [kit.P(x, z + h, d) for x, d in colmo]
    n = len(base)
    f = []
    vic = [min(range(len(colmo)), key=lambda k: math.dist(p, colmo[k])) for p in fuori]
    for i in range(n):
        j = (i + 1) % n
        f.append([i, j, n + vic[j]] + ([n + vic[i]] if vic[i] != vic[j] else []))
    kit.add(TE, v, f + [list(range(n))[::-1]])
    for i in range(n):                                     # i coppi del colmo sugli spigoli
        (x, d), k = fuori[i], colmo[vic[i]]
        tube(TE, (x, z + 0.02, d), (k[0], z + h + 0.02, k[1]), 0.10, seg=5)
    if len(colmo) > 1:
        tube(TE, (colmo[0][0], z + h + 0.02, colmo[0][1]), (colmo[1][0], z + h + 0.02, colmo[1][1]), 0.12, seg=5)


def finestra(c, z0, z1, w):
    box(BU, c - w, c + w, z0, z1, 0.0, 0.02)
    for a, b, p, q in ((c - w - 0.16, c - w, z0 - 0.1, z1 + 0.16), (c + w, c + w + 0.16, z0 - 0.1, z1 + 0.16), (c - w, c + w, z1, z1 + 0.16)):
        box(FC, a, b, p, q, 0.0, 0.09)
    box(FC, c - w - 0.28, c + w + 0.28, z1 + 0.16, z1 + 0.30, 0.0, 0.18)
    box(FC, c - w - 0.24, c + w + 0.24, z0 - 0.24, z0 - 0.08, 0.0, 0.16)
    for x in (-w / 3, w / 3):
        box(FE, c + x - 0.02, c + x + 0.02, z0, z1, 0.02, 0.04)
    for k in range(1, 4):
        z = z0 + (z1 - z0) * k / 4
        box(FE, c - w, c + w, z - 0.02, z + 0.02, 0.02, 0.04)


def corpo(sol):
    sol(True)
    box(FL, -9.75, 9.75, -SOGLIA, 13.9, -9.6, -1.5)         # cappelle ai lati della navata
    box(FL, -6.75, 6.75, 13.8, 23.9, -10.5, -1.6)           # navata
    lastra(FL, OTT[::-1], -SOGLIA, 25.4)
    for s in (-1, 1):
        box(FL, *X(s, 9.0, 22.4), -SOGLIA, 21.4, -23.3, -13.0)                                # bracci della croce
    box(FL, -7.0, 5.6, -SOGLIA, 21.4, -35.2, -25.0)                                          # braccio del coro
    box(FL, -16.2, -9.7, -SOGLIA, 31.6, -28.1, -22.6)                                        # campanile mozzo
    # corpi bassi e curvi davanti ai bracci (sagome di OpenStreetMap), con la terrazza e la balaustra
    for s in (-1, 1):
        pl = [(s * x, d) for x, d in [(9.6, -13.1), (21.5, -13.1)] + CURVO[::-1]]
        lastra(FL, pl if s > 0 else pl[::-1], -SOGLIA, 7.0)
    # corpi bassi dietro, fra i bracci e il coro: pianta di OpenStreetMap, altezza stimata (dalla strada non si vedono)
    for pl in ([(-18.4, -23.2), (-6.9, -23.2), (-6.9, -41.4), (-17.6, -32.3)], [(-6.9, -35.0), (5.9, -35.0), (5.9, -41.6), (-6.9, -41.4)],
               [(5.5, -23.2), (22.3, -23.2), (22.8, -28.9), (11.5, -29.9), (5.5, -29.9)], [(5.5, -29.9), (11.5, -29.9), (11.4, -33.7), (5.5, -33.7)]):
        lastra(FL, pl[::-1], -SOGLIA, 7.9)
        lastra(TT, pl[::-1], 7.9, 8.0)
    lastra(FL, [(-22.2, -23.2), (-16.1, -23.2), (-16.1, -29.0), (-19.4, -28.8), (-20.6, -28.4), (-21.6, -27.5), (-22.2, -26.2)][::-1], -SOGLIA, 7.0)
    sol(False)
    for s in (-1, 1):
        pl = CURVO if s > 0 else [(-x, d) for x, d in CURVO[::-1]]
        corsa(FC, pl, [(0.0, 6.55), (0.10, 6.62), (0.24, 6.80), (0.24, 6.98), (0.10, 7.02)], -0.4)
        corsa(FC, pl, [(0.12, 7.86), (0.12, 7.98), (0.0, 8.0)], -0.24)
        corsa(FC, pl, [(0.05, 7.0), (0.05, 7.14)], -0.24)
        for a, b in zip(pl, pl[1:]):
            n = max(1, round(math.dist(a, b) / 0.42))
            for i in range(n):
                t = (i + 0.5) / n
                lathe(FC, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 0.05, 7.12, [(0.0, 0.10), (0.08, 0.10), (0.24, 0.12), (0.46, 0.06), (0.70, 0.06), (0.76, 0.10)], seg=5)
        # lesene e finestre del braccio, davanti
        prima = volto(0.0, -13.0, 0.0)
        for a, b in ((16.6, 17.7), (21.3, 22.4)):
            box(FL, *X(s, a, b), 0.0, 20.8, -0.1, 0.16)
        box(FC, *X(s, 9.7, 22.4), 9.10, 9.45, -0.1, 0.24)
        finestra(s * 19.5, 12.4, 16.4, 0.85)
        kit.frame[:] = prima
        prima = lato(s, 22.4, 0.0)
        for a, b in ((13.0, 14.1), (22.2, 23.3)):
            box(FL, *sorted((s * a, s * b)), 0.0, 20.8, -0.1, 0.16)
        box(FC, *sorted((s * 13.0, s * 23.3)), 9.10, 9.45, -0.1, 0.24)
        finestra(s * 18.15, 12.4, 16.4, 0.95)
        kit.frame[:] = prima
        prima = lato(s, 6.75, 0.0)
        finestra(s * 6.4, 17.0, 20.6, 0.85)
        kit.frame[:] = prima
        prima = lato(s, 9.75, 0.0)
        box(FC, *sorted((s * 1.6, s * 9.6)), 13.62, 14.0, -0.2, 0.26)
        finestra(s * 5.6, 8.2, 11.0, 0.75)
        kit.frame[:] = prima
        box(TT, *X(s, 6.7, 9.75), 13.88, 13.93, -9.6, -1.6)
        box(FC, *X(s, 9.45, 9.75), 13.9, 14.7, -9.6, -1.6)
        box(FC, *X(s, 6.7, 9.75), 13.9, 14.7, -9.85, -9.55)
    navata = [(-6.75, -1.7), (6.75, -1.7), (6.75, -10.6), (-6.75, -10.6)]
    for p, q in ((navata[1], navata[2]), (navata[3], navata[0])):
        corsa(FC, [p, q], [(0.0, 23.3), (0.12, 23.4), (0.12, 23.6), (0.30, 23.76), (0.30, 23.92)], -0.4)
    v = [kit.P(*p) for p in ((-7.0, 23.92, -1.62), (7.0, 23.92, -1.62), (0, 26.3, -1.62), (-7.0, 23.92, -10.8), (7.0, 23.92, -10.8), (0, 26.3, -10.8))]
    kit.add(TE, v, [[0, 1, 2], [5, 4, 3], [1, 4, 5, 2], [3, 0, 2, 5], [0, 3, 4, 1]])
    tube(TE, (0, 26.32, -1.6), (0, 26.32, -10.8), 0.12, seg=5)
    cornice_giro(OTT[::-1][1:] + OTT[::-1][:1], 25.42)
    tetto(OTT, [(0.0, OTC)], 25.42, 7.0)
    for s in (-1, 1):
        br = [(s * 9.0, -13.0), (s * 22.4, -13.0), (s * 22.4, -23.3), (s * 9.0, -23.3)]
        br = br if s > 0 else [br[1], br[0], br[3], br[2]]
        cornice_giro(br, 21.45)
        tetto([(x, d) for x, d in br], sorted([(s * 9.0, -18.15), (s * 17.6, -18.15)]), 21.45, 2.9)
    cr = [(-7.0, -25.0), (5.6, -25.0), (5.6, -35.2), (-7.0, -35.2)]
    cornice_giro(cr, 21.45)
    tetto(cr, [(-0.7, -25.0), (-0.7, -31.2)], 21.45, 3.0)
    # campanile: il resto della torre colpita dal fulmine
    tr = [(-16.2, -22.6), (-9.7, -22.6), (-9.7, -28.1), (-16.2, -28.1)]
    cornice_giro(tr, 31.6)
    for p, q in zip(tr, tr[1:] + tr[:1]):
        corsa(FC, [p, q], [(0.0, 24.6), (0.14, 24.7), (0.20, 24.9), (0.0, 25.05)], -0.3)
        h, prima = su_faccia(p, q)
        for u in (-1, 1):
            box(FL, *sorted((u * h, u * (h - 0.8))), 0.0, 31.0, -0.1, 0.12)
        finestra(0.0, 26.6, 29.4, 0.75)
        kit.frame[:] = prima
    box(FC, -16.1, -9.8, 31.55, 31.75, -28.0, -22.7)
    box(TT, -13.5, -12.4, 31.75, 32.0, -25.9, -24.8)
    # retro del coro
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx - 35.2 * nx, cy - 35.2 * ny, -ux, -uy, -nx, -ny]
    finestra(0.7, 12.0, 16.0, 0.95)
    box(FC, -5.6, 7.0, 9.10, 9.45, -0.1, 0.20)
    for a, b in ((-5.6, -4.6), (6.0, 7.0)):
        box(FL, a, b, 0.0, 20.8, -0.1, 0.14)
    kit.frame[:] = prima


# ---- insieme -------------------------------------------------------------------------------------------------------------
def masse(sol):
    """collisioni della parte alta e delle colonne: scatole semplici e invisibili."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for x0, x1, z0, z1, d0, d1 in ((-11.5, -4.35, 14.5, 15.69, 1.0, 1.35), (4.35, 11.5, 14.5, 15.69, 1.0, 1.35), (-4.35, -1.36, 14.5, 15.69, 2.2, 2.5), (1.36, 4.35, 14.5, 15.69, 2.2, 2.5),
                                   (-3.3, -2.3, 2.1, 12.0, 0.0, 1.42), (2.3, 3.3, 2.1, 12.0, 0.0, 1.42), (-3.55, -2.05, 0.0, 2.1, 0.0, 1.7), (2.05, 3.55, 0.0, 2.1, 0.0, 1.7),
                                   (-3.2, -0.95, 27.5, 30.0, -0.7, 0.5), (0.95, 3.2, 27.5, 30.0, -0.7, 0.5), (-11.4, -10.0, 2.1, 4.0, 0.3, 1.7), (10.0, 11.4, 2.1, 4.0, 0.3, 1.7)):
        box(M, x0, x1, z0, z1, d0, d1)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    global FOGLIA
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    scultura.figure()
    S, B_ = dict(scultura.santi()), dict(scultura.bestiario())
    FOGLIA = B_["alloro"]
    figure_nuove(S, B_)
    S_.update(S)
    primo_ordine(S, B_, sol)
    for s in (-1, 1):
        colonna(S, B_, s)
    portale(S, B_, sol)
    trabeazione_bassa(S, B_, sol)
    balaustre(S, sol)
    secondo_ordine(S, B_, sol)
    coronamento(S, B_, sol)
    vasi(S, B_, sol)
    piedistalli(S, B_, sol)
    sagrato(sol)
    corpo(sol)
    masse(sol)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.85, ",".join(m for m in kit.COLORS if m.startswith("lcr_") and m not in (FI, FG, ME, MB, BA, FE, FC))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("lecce_ros_", 1691, {
        M: ("conci", 256, 11, 5, 0.030, 0.93, 0.06), MA: ("conci", 256, 11, 5, 0.035, 0.92, 0.08), FL: ("conci", 256, 13, 6, 0.060, 0.88, 0.11), ZO: ("conci", 256, 6, 3, 0.060, 0.86, 0.16),
        ME: rumore(0.08, 0.003), MB: rumore(0.09, 0.003), CO: rumore(0.12, 0.004), SC: rumore(0.26, 0.008), FI: rumore(0.10), FG: rumore(0.22), BA: rumore(0.12), RE: ("conci", 128, 10, 10, 0.10, 0.62, 0.04),
        FC: rumore(0.22, 0.012), TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.10), TT: rumore(0.12, 0.006), GR: ("conci", 128, 3, 2, 0.06, 0.86, 0.10), LE: rumore(0.12, 0.006), VE: rumore(0.10, 0.0),
        BU: rumore(0.05, 0.0), FE: rumore(0.05, 0.0)})
    img[FR] = scultura.girali(FR, "lecce_ros_fregio.png", forza=0.8)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
