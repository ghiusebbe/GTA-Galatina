"""
Bar Sport, Piazza San Pietro, Galatina (inventato). Fuori è una casa di piazza a due piani; dentro si entra a piedi: sala col bancone sotto tre volte
a stella, saletta dietro con la briscola, il flipper e il calcio balilla. Misure e idee: Tools/sorgenti/galatina_bar/LEGGIMI.md.

    python3 Tools/figure_interni.py bar                                  (solo se cambiano foto, lavagne e cartelli)
    blender -b Modelli/galatina_bar.blend --python Modelli/galatina_bar.py [-- bozza]
    blender -b Modelli/galatina_bar.blend --python Tools/blender_landmark.py -- esporta

x = destra per chi guarda la facciata, d = verso la piazza (0 = filo del muro, dentro è negativo), z = dal marciapiede.
facciata() è una ricetta: con altri colori la usa anche la Pasticceria De Paolis.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interni  # noqa: E402
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from interni import L, T, distesa, figura, linea, quadro, qui, rett, sagoma  # noqa: E402
from kit import ball, box, lathe, prism, tube, wedge  # noqa: E402

ID = "galatina_bar"
W, D, G, H = 6.0, 9.0, 4.0, 7.2                        # mezza larghezza, profondità, marcapiano, tetto
SM = 0.35                                              # muri
XI, FI, DI = W - SM, -SM, -D + SM                      # facce interne: lato, facciata, fondo
S1, S0 = -4.75, -5.05                                  # il muro fra sala e saletta
PAV, SOF = 0.12, 3.95                                  # pavimento, sotto del primo piano
PT, PZ = 0.95, 2.75                                    # porta: mezza larghezza, architrave
FX, FW, FZ0, FZ1 = 3.6, 1.3, 1.0, 2.8                  # vetrine
AX, AZ = 1.15, 2.30                                    # arco fra sala e saletta: mezza larghezza, imposta
XL, SB = -2.20, 3.50                                   # saletta: muro di sinistra, soffitto
BD0, BD1, BX0, BX1, BZ = -3.42, -2.82, -XI, -1.95, 1.08     # bancone

IN, PA, VO, PE, SA = "bar_pavimento", "bar_intonaco", "bar_volta", "bar_perline", "bar_smalto"
kit.COLORS.update({IN: (0.6, 0.55, 0.45), PA: (0.86, 0.78, 0.60), VO: (0.90, 0.86, 0.76), PE: (0.40, 0.23, 0.12), SA: (0.30, 0.46, 0.36)})
kit.TILE.update({IN: 2.4, PA: 3.0, VO: 3.0, PE: 1.0, SA: 2.0})


# ---- la casa di fuori --------------------------------------------------------------------------------------------------------
def facciata(muro, tenda, scritta, intonaco):
    """muri con le aperture vere, primo piano, terrazzo, insegna e tenda. Il piano terra dentro resta vuoto."""
    fori = [([(-PT, PAV), (PT, PAV), (PT, PZ), (-PT, PZ)], None)] + [(rett(s * FX - FW, s * FX + FW, FZ0, FZ1), None) for s in (-1, 1)]
    scultura.solido(muro, rett(-W, W, 0, SOF), fori, -0.24, 0.0)
    scultura.solido(intonaco, rett(-W + 0.2, W - 0.2, 0.02, SOF), fori, FI, -0.24)
    for s in (-1, 1):
        box(muro, *sorted((s * W, s * (W - 0.24))), 0, SOF, -D, -0.24)
        box(intonaco, *sorted((s * (W - 0.24), s * XI)), 0.02, SOF, -D + 0.2, FI)
    box(muro, -W, W, 0, SOF, -D, -D + 0.24)
    box(intonaco, -XI, XI, 0.02, SOF, -D + 0.24, DI)
    box(muro, -W, W, SOF, H, -D, 0)

    for x0, x1 in ((-W - 0.04, -1.25), (1.25, W + 0.04)):                               # zoccolo
        box("zoccolo", x0, x1, 0, 0.65, 0.0, 0.06)
        box("zoccolo", *((x0, -FX - 1.55) if x0 < 0 else (FX + 1.55, x1)), 0.65, 0.9, 0.0, 0.06)
        box("zoccolo", *((-FX + 1.55, x1) if x0 < 0 else (x0, FX - 1.55)), 0.65, 0.9, 0.0, 0.06)
    for s in (-1, 1):
        box("zoccolo", *sorted((s * W, s * (W + 0.04))), 0, 0.9, -D - 0.04, 0.06)
    box("zoccolo", -W, W, 0, 0.9, -D - 0.04, -D)
    for s in (-1, 1):
        box("pietra", *sorted((s * (W - 0.55), s * (W + 0.05))), 0.9, H - 0.65, 0.0, 0.1)          # cantonali
        box(muro, *sorted((s * (W - 0.25), s * W)), H, H + 0.8, -D, -0.25)                         # parapetto del terrazzo
    box("pietra", -W, W, G - 0.12, G + 0.12, 0.0, 0.14)                                 # marcapiano
    kit.entablature(-W, W, H + 0.25, 0.9)
    box(muro, -W, W, H + 0.25, H + 0.8, -0.25, 0.0)
    box(muro, -W, W, H, H + 0.8, -D, -D + 0.25)
    box("pietra", -W - 0.03, W + 0.03, H + 0.8, H + 0.9, -0.3, 0.05)

    for s in (-1, 1):                                                                   # mostra della porta e delle vetrine
        box("pietra", *sorted((s * PT, s * 1.25)), 0, PZ, 0.0, 0.16)
        x = s * FX
        for q in (-1, 1):
            box("pietra", *sorted((x + q * FW, x + q * 1.55)), 0.78, FZ1, 0.0, 0.16)
        box("pietra", x - 1.55, x + 1.55, FZ1, 3.05, 0.0, 0.16)
        box("pietra", x - 1.65, x + 1.65, 0.65, 0.78, 0.0, 0.26)
        box("pietra", x - FW, x + FW, 0.78, FZ0, 0.0, 0.16)
        box("pietra", x - FW, x + FW, FZ0 - 0.02, FZ0 + 0.015, FI - 0.10, 0.02)         # davanzale, anche dentro
        interni.finestra_vetri(x, FW, FZ0 + 0.015, FZ1, -0.16, "legno", montanti=(-0.34, 0.34))
    box("pietra", -1.25, 1.25, PZ, 3.05, 0.0, 0.16)
    box("pietra", -PT, PT, 0.0, PAV + 0.004, FI - 0.01, 0.16)                           # soglia
    for s in (-1, 1):
        box("legno", *sorted((s * PT, s * (PT - 0.05))), PAV, PZ, -0.33, -0.23)         # telaio della porta
    box("legno", -PT, PT, 2.24, 2.31, -0.33, -0.23)
    box("legno", -PT, PT, PZ - 0.05, PZ, -0.33, -0.23)
    box("legno", -0.02, 0.02, 2.31, PZ - 0.05, -0.31, -0.25)
    for s in (-1, 1):
        interni.anta_vetri(s * (PT - 0.055), FI + 0.03, 0.86, PAV + 0.012, 2.235, s * 83, -s, "legno")

    box("insegna", -3.4, 3.4, 3.2, 3.85, 0.0, 0.1)
    for z in (3.2, 3.82):
        box("lettere_oro", -3.4, 3.4, z, z + 0.03, 0.1, 0.115)                          # filetto dorato
    kit.inscription(scritta, -3.1, 3.1, 3.52, 0.36, 0.105, "lettere_oro", 3)
    wedge(tenda, -5.2, 5.2, [(0.1, 3.15), (2.1, 2.55), (2.1, 2.3), (2.05, 2.3), (2.05, 2.5), (0.1, 3.09)])
    for s in (-1, 1):
        tube("ferro", (s * 5.1, 3.05, 0.1), (s * 5.1, 2.5, 2.05), 0.02)

    for x in (-3.6, 0.0, 3.6):                                                          # primo piano: balcone al centro, persiane
        box("pietra", x - 0.8, x + 0.8, 4.4, 6.75, 0.0, 0.14)
        box("pietra", x - 0.95, x + 0.95, 6.75, 6.9, 0.0, 0.3)
        if x == 0.0:
            box("vetrina", -0.58, 0.58, 4.45, 6.6, 0.14, 0.16)
            for s in (-1, 1):
                box("persiana", s * 0.62, s * 1.18, 4.45, 6.6, 0.14, 0.19)
        else:
            for s in (-1, 1):
                box("persiana", x + s * 0.02, x + s * 0.6, 4.55, 6.6, 0.14, 0.19)
            box("pietra", x - 0.9, x + 0.9, 4.4, 4.52, 0.0, 0.26)
    box("pietra", -1.7, 1.7, 4.25, 4.42, 0.0, 1.0)
    for s in (-1, 1):
        wedge("pietra", s * 1.2 - 0.12, s * 1.2 + 0.12, [(0.1, 3.88), (0.1, 4.25), (0.85, 4.25)])
        tube("ferro", (s * 1.65, 5.35, 0.0), (s * 1.65, 5.35, 0.95), 0.025)
        tube("ferro", (s * 1.65, 4.5, 0.0), (s * 1.65, 4.5, 0.95), 0.015)
        for i in range(1, 7):
            box("ferro", s * 1.65 - 0.012, s * 1.65 + 0.012, 4.42, 5.35, i * 0.135 - 0.012, i * 0.135 + 0.012)
    tube("ferro", (-1.65, 5.35, 0.95), (1.65, 5.35, 0.95), 0.025)
    tube("ferro", (-1.65, 4.5, 0.95), (1.65, 4.5, 0.95), 0.015)
    for i in range(25):
        x = -1.65 + 3.3 * i / 24
        box("ferro", x - 0.012, x + 0.012, 4.42, 5.35, 0.938, 0.962)


# ---- sala: pavimento, volte, muro di mezzo -------------------------------------------------------------------------------------
def arco(x, r, z, freccia, n=14):
    """contorno di un vano ad arco ribassato, da terra."""
    return [(x - r, PAV), (x + r, PAV)] + [(x + r * math.cos(math.pi * i / n), z + freccia * math.sin(math.pi * i / n)) for i in range(n + 1)]


def sala():
    box(IN, -XI, XI, 0.02, PAV, DI, FI)
    scultura.solido(PA, rett(-XI, XI, PAV - 0.05, SOF), [(arco(0, AX, AZ, 0.55), None)], S0, S1)
    e = arco(0, AX, AZ, 0.55)[1:]                                      # l'arco in pietra a vista
    f = [(x * 1.17, z if z <= PAV else AZ + (z - AZ) * 1.36 if z > AZ else z) for x, z in e]
    for q0, q1 in ((S1, S1 + 0.035), (S0 - 0.035, S0)):
        for a, b, c, g in zip(e, e[1:], f, f[1:]):
            prism("pietra", [a, c, g, b], q0, q1)
        prism("pietra", [(-AX, PAV), (-AX, AZ), (-AX * 1.17, AZ), (-AX * 1.17, PAV)], q0, q1)

    for x0, x1 in ((-XI, -2.05), (-1.75, 1.75), (2.05, XI)):           # tre volte a stella, coi loro archi di mezzo
        scultura.volta_stella(VO, x0, x1, S1, FI, 2.50, SOF, H=1.30, h=1.02)
    m, r = (S1 + FI) / 2, (FI - S1) / 2
    curva = [(m + r * math.cos(math.pi * i / 18), 2.46 + 0.96 * math.sin(math.pi * i / 18)) for i in range(19)]
    for s in (-1, 1):
        wedge("pietra", s * 1.9 - 0.15, s * 1.9 + 0.15, [(FI, SOF)] + curva + [(S1, SOF)])
        for d0, d1, v in ((FI - 0.09, FI, 1), (S1, S1 + 0.09, -1)):
            box("pietra", s * 1.9 - 0.15, s * 1.9 + 0.15, PAV, 2.36, d0, d1)
            box("pietra", s * 1.9 - 0.20, s * 1.9 + 0.20, 2.36, 2.47, *sorted((d0 - 0.04 * v, d1) if v > 0 else (d0, d1 + 0.04)))

    k = PAV + 1.15                                                     # perline di legno ai muri, col loro listello
    def fascia(x0, x1, z1=k):
        box(PE, x0, x1, PAV, z1, 0.0, 0.022)
        box(T("legno_scuro"), x0, x1, z1, z1 + 0.05, 0.0, 0.04)
        box(T("legno_scuro"), x0, x1, PAV, PAV + 0.10, 0.0, 0.034)
    with qui(XI, 0, -90):
        fascia(S1, FI)
    with qui(-XI, 0, 90):
        fascia(-FI, -BD1)
    with qui(0, S1, 0):
        fascia(AX * 1.17, 1.75); fascia(2.05, XI); fascia(-1.75, -AX * 1.17)
    with qui(0, FI, 180):
        for s in (-1, 1):
            fascia(*sorted((s * 2.05, s * XI)), FZ0 - 0.06)
            fascia(*sorted((s * 1.02, s * 1.75)))


def bancone():
    m = T("legno_scuro")
    box(PE, BX0, BX1, PAV + 0.12, BZ - 0.05, BD0 + 0.10, BD1)
    box(T("nero"), BX0, BX1 - 0.03, PAV, PAV + 0.12, BD0 + 0.14, BD1 - 0.05)
    box(T("marmo"), BX0, BX1 + 0.05, BZ - 0.045, BZ, BD0, BD1 + 0.09)
    for z in (PAV + 0.12, BZ - 0.13):
        box(m, BX0, BX1 + 0.012, z, z + 0.08, BD0 + 0.09, BD1 + 0.03)
    x = BX1 - 0.02
    while x > BX0:                                                     # lesene e specchiature
        box(m, x - 0.05, x + 0.03, PAV + 0.12, BZ - 0.05, BD1, BD1 + 0.035)
        x -= 0.735
    tube(L("ottone"), (BX0, PAV + 0.17, BD1 + 0.17), (BX1, PAV + 0.17, BD1 + 0.17), 0.020, seg=8)      # poggiapiedi
    for i in range(5):
        x = BX0 + 0.25 + 0.80 * i
        linea(L("ottone"), [(x, PAV + 0.17, BD1 + 0.17), (x, PAV + 0.26, BD1 + 0.02)], 0.011)

    # sul banco, da destra: vetrinetta coi pasticciotti, piattini, cassa, pasticciotto sotto la campana
    a, b, z = BX1 - 0.92, BX1 - 0.03, BZ
    c0, c1 = BD0 + 0.10, BD1 - 0.03
    box(L("acciaio"), a, b, z, z + 0.035, c0, c1)
    for x in (a + 0.01, b - 0.01):
        for q in (c0 + 0.01, c1 - 0.01):
            box(L("ottone"), x - 0.01, x + 0.01, z, z + 0.40, q - 0.01, q + 0.01)
    box(T("marmo"), a - 0.01, b + 0.01, z + 0.40, z + 0.425, c0 - 0.01, c1 + 0.01)
    box(L("vetro"), a + 0.02, b - 0.02, z + 0.205, z + 0.212, c0 + 0.02, c1 - 0.10)
    r = interni.caso(5)
    for piano, dd in ((z + 0.035, 0.0), (z + 0.212, 0.0)):
        for i in range(6):
            for j in range(3 if piano < z + 0.1 else 2):
                if r.random() < 0.13:
                    continue
                x, q = a + 0.10 + 0.142 * i, c0 + 0.09 + 0.135 * j
                pasticciotto(x, q, piano) if piano < z + 0.1 or i < 3 else cornetto(x, q, piano, r.uniform(-20, 20))
    pila = BX1 - 1.08
    for i in range(7):
        lathe(T("bianco"), pila, -3.00, z + 0.010 * i, [(0.0, 0.035), (0.004, 0.062), (0.010, 0.066), (0.008, 0.035)], seg=10)
    for i, x in enumerate((-3.42, -3.24)):
        interni.tazzina(x, -2.94 + 0.05 * i, z)
    interni.bicchiere(-3.52, -2.92, z, 0.11, 0.032, "cioccolato")      # caffè in ghiaccio
    lathe(L("acciaio"), -3.95, -2.98, z, [(0.0, 0.045), (0.06, 0.05), (0.075, 0.03), (0.10, 0.012)], seg=10)       # zuccheriera
    box(L("acciaio"), -4.15, -4.03, z, z + 0.13, -3.02, -2.92)         # tovaglioli
    box(T("bianco"), -4.14, -4.04, z + 0.02, z + 0.135, -3.01, -2.93)
    with qui(-4.62, -3.10, 180):                                       # la cassa guarda Gino
        wedge(T("panna"), -0.20, 0.20, [(-0.20, z), (0.22, z), (0.22, z + 0.10), (0.02, z + 0.24), (-0.10, z + 0.40), (-0.20, z + 0.40)])
        for i in range(4):
            for j in range(3):
                q = 0.18 - 0.055 * j
                box(T("rosso" if i == 3 else "nero"), -0.13 + 0.07 * i, -0.085 + 0.07 * i, z + 0.115 + 0.04 * j, z + 0.135 + 0.04 * j, q - 0.02, q + 0.015)
        box(T("verde"), -0.14, 0.14, z + 0.30, z + 0.37, -0.06, -0.035)
        box(L("acciaio"), -0.21, 0.21, z, z + 0.09, 0.215, 0.235)
    lathe(T("legno"), -5.18, -3.02, z, [(0.0, 0.13), (0.03, 0.13), (0.035, 0.11)], seg=16)      # il pasticciotto della finale: nessuno lo tocca dal 1986
    pasticciotto(-5.18, -3.02, z + 0.033, "legno")
    for k in range(6):
        t = math.pi * k / 6
        linea(L("vetro"), [(-5.18 + 0.11 * math.cos(t) * math.cos(q), z + 0.035 + 0.16 * math.sin(q), -3.02 + 0.11 * math.sin(t) * math.cos(q)) for q in [math.pi * i / 8 for i in range(9)]], 0.0022, 3)
    ball(L("ottone"), -5.18, z + 0.205, -3.02, 0.012, 8)
    lathe(L("ottone"), -2.98, -3.12, z, [(0.0, 0.05), (0.02, 0.05), (0.03, 0.022), (0.30, 0.020), (0.32, 0.05), (0.40, 0.05), (0.42, 0.02)], seg=12)       # spina della birra
    for s in (-1, 1):
        tube(L("ottone"), (-2.98 + s * 0.02, z + 0.35, -3.12), (-2.98 + s * 0.10, z + 0.33, -3.12), 0.010, seg=6)
        tube(T("nero"), (-2.98 + s * 0.055, z + 0.36, -3.12), (-2.98 + s * 0.055, z + 0.50, -3.09), 0.013, seg=6)
        interni.bicchiere(-2.98 + s * 0.085, -3.06, z, 0.14, 0.034)


def pasticciotto(x, d, z, tinta="crosta"):
    t = [(0.0, 0.034), (0.010, 0.040), (0.024, 0.041), (0.034, 0.030), (0.040, 0.012)]
    v, f, n = [], [], 9
    for h, r in t:
        v += [kit.P(x + r * 0.95 * math.cos(2 * math.pi * i / n), z + h, d + r * 1.40 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for j in range(len(t) - 1):
        f += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    kit.add(T(tinta), v, f + [list(range(n))[::-1], list(range((len(t) - 1) * n, len(t) * n))])


def cornetto(x, d, z, gradi):
    with qui(x, d, gradi):
        pp = [(-0.06, z + 0.012, 0.025), (-0.035, z + 0.022, -0.005), (0.0, z + 0.028, -0.015), (0.035, z + 0.022, -0.005), (0.06, z + 0.012, 0.025)]
        for (a, b), (r0, r1) in zip(zip(pp, pp[1:]), ((0.008, 0.022), (0.022, 0.028), (0.028, 0.022), (0.022, 0.008))):
            tube(T("crosta"), a, b, r0, r1, 7)


def retrobanco():
    x0, x1, z = -4.45, -2.12, 0.92
    d = S1 + 0.46
    box(PE, x0, x1, PAV + 0.08, z - 0.04, S1, d - 0.03)
    box(T("marmo"), x0 - 0.03, x1 + 0.03, z - 0.04, z, S1, d)
    for i in range(5):
        x = x0 + 0.02 + 0.46 * i
        prism(T("legno_scuro"), rett(x, x + 0.42, PAV + 0.12, z - 0.08), d - 0.032, d - 0.018)
        ball(L("ottone"), x + 0.37, 0.62, d - 0.005, 0.014, 6)
    interni.porta_chiusa(-5.08, 0.78, PAV, 2.12, T("legno"), T("legno_scuro"), S1)
    figura("bar_figure", "privato", -5.26, -4.90, 1.62, 1.77, S1 + 0.062)

    # macchina del caffè a leva, col macinino
    m, q = -3.72, S1 + 0.21
    box(L("cromo"), m - 0.40, m + 0.40, z + 0.05, z + 0.12, q - 0.20, q + 0.24)
    box(T("nero"), m - 0.36, m + 0.36, z, z + 0.05, q - 0.17, q + 0.18)
    wedge(L("cromo"), m - 0.40, m + 0.40, [(q - 0.20, z + 0.12), (q + 0.02, z + 0.12), (q + 0.02, z + 0.36), (q + 0.17, z + 0.38), (q + 0.19, z + 0.56), (q - 0.20, z + 0.56)])
    box(T("rosso"), m - 0.402, m + 0.402, z + 0.40, z + 0.53, q - 0.19, q + 0.192)
    kit.inscription("SALENTINA", m - 0.22, m + 0.22, z + 0.465, 0.05, q + 0.195, "lettere_oro", 3)
    for s in (-1, 1):
        x = m + s * 0.18
        tube(L("cromo"), (x, z + 0.24, q + 0.11), (x, z + 0.44, q + 0.11), 0.042, seg=10)
        linea(L("cromo"), [(x, z + 0.42, q + 0.11), (x, z + 0.66, q + 0.13), (x, z + 0.80, q + 0.20)], 0.011, 6)
        ball(T("nero"), x, z + 0.81, q + 0.205, 0.022, 8)
        linea(T("nero"), [(x, z + 0.235, q + 0.12), (x, z + 0.215, q + 0.30)], 0.015, 6)
        interni.tazzina(x, q + 0.12, z + 0.12, False)
    r = interni.caso(3)
    for i in range(9):                                                 # le tazze a scaldare
        for k in range(2 if i % 3 else 1):
            lathe(T("bianco"), m - 0.33 + 0.083 * i, q - 0.10 + 0.12 * (i % 2), z + 0.56 + 0.045 * k, [(0.0, 0.032), (0.05, 0.022), (0.05, 0.0)], seg=8)
    g = m + 0.60
    box(T("rosso"), g - 0.09, g + 0.09, z, z + 0.26, q - 0.10, q + 0.10)
    box(L("cromo"), g - 0.05, g + 0.05, z + 0.12, z + 0.20, q + 0.10, q + 0.17)
    lathe(T("cioccolato"), g, q, z + 0.26, [(0.0, 0.05), (0.13, 0.095), (0.13, 0.0)], seg=12)
    lathe(L("vetro"), g, q, z + 0.40, [(0.0, 0.10), (0.06, 0.102), (0.075, 0.04)], seg=12)
    lathe(L("acciaio"), -2.86, q, z, [(0.0, 0.10), (0.10, 0.10), (0.10, 0.09), (0.03, 0.09)], seg=14)       # secchiello del ghiaccio
    for i in range(5):
        with qui(-2.86 + r.uniform(-0.05, 0.05), q + r.uniform(-0.05, 0.05), r.uniform(0, 90)):
            box(L("vetro"), -0.022, 0.022, z + 0.07, z + 0.114, -0.022, 0.022)
    for i, (x, c, h) in enumerate(((-2.62, "verde_vetro", 0.34), (-2.53, "vetro", 0.31), (-2.43, "ambra", 0.30), (-2.33, "vetro", 0.33), (-2.23, "verde_vetro", 0.32))):
        interni.bottiglia(x, q - 0.06 + 0.10 * (i % 2), z, c, h, etichetta=("carta", "panna", "giallo")[i % 3], tappo=("rosso", "ferro", "ottone")[i % 3])

    # scaffale a specchio con le bottiglie, orologio, sciarpa, listino
    a, b, c0, c1 = -4.45, -3.10, 1.72, 2.46
    box(T("specchio"), a, b, c0, c1, S1, S1 + 0.012)
    for zz in (c0, c0 + 0.37, c1):
        box(T("legno_scuro"), a - 0.02, b + 0.02, zz - 0.022, zz, S1, S1 + 0.20)
    for x in (a, b):
        box(T("legno_scuro"), x - 0.025, x + 0.025, c0 - 0.03, c1, S1, S1 + 0.20)
    wedge(T("legno_scuro"), a - 0.06, b + 0.06, [(S1, c1), (S1 + 0.21, c1), (S1 + 0.25, c1 + 0.05), (S1 + 0.25, c1 + 0.07), (S1, c1 + 0.07)])
    vetri = ("verde_vetro", "ambra", "vetro", "vino", "verde_vetro", "ambra", "azzurro")
    for k, zz in enumerate((c0, c0 + 0.37)):
        x = a + 0.075
        while x < b - 0.05:
            w = r.uniform(0.030, 0.041)
            interni.bottiglia(x, S1 + 0.10, zz, r.choice(vetri), r.uniform(0.25, 0.33), w, r.choice(("carta", "panna", "giallo", "rosso", "bianco")), r.choice(("rosso", "ferro", "nero", "ottone")), 6)
            x += 2 * w + r.uniform(0.012, 0.035)
    quadro("bar_figure", "orologio", -3.72, 2.86, 0.40, t=0, d=S1)
    quadro("bar_giochi", "listino", -2.56, 1.98, 0.76, T("legno"), S1)


# ---- sala: tavolini, gelati, juke-box, muri ---------------------------------------------------------------------------------------
def tavolini():
    for x, d, sedie in ((4.52, -1.42, ((-0.62, -0.10, 80), (0.42, -0.60, -38), (0.25, 0.60, 200))), (3.05, -2.72, ((0.62, -0.14, -78), (-0.52, 0.40, 128)))):
        interni.tavolino(x, d, PAV)
        for a, b, g in sedie:
            interni.sedia(x + a, d + b, g, PAV)
    z = PAV + 0.742
    distesa("bar_foto", "giornale", 4.50, z + 0.004, -1.40, 0.30, 0.41, 24)
    interni.tazzina(4.72, -1.25, z)
    interni.bicchiere(4.36, -1.63, z, 0.10, 0.030, "ambra")
    lathe(T("vetro"), 3.05, -2.72, z, [(0.0, 0.055), (0.02, 0.06), (0.02, 0.05), (0.006, 0.05)], seg=12)      # posacenere
    for g in (20, 140):
        with qui(3.05, -2.72, g):
            tube(T("bianco"), (0.03, z + 0.022, 0.0), (0.075, z + 0.026, 0.0), 0.004, seg=5)
    interni.bicchiere(3.22, -2.62, z, 0.13, 0.032, "giallo")

    x, d = -4.40, -1.25                                                # la botte a fare da tavolo, col vino della casa
    lathe(T("legno"), x, d, PAV, [(0.0, 0.25), (0.22, 0.31), (0.45, 0.325), (0.68, 0.31), (0.90, 0.25)], seg=16)
    for zz, r in ((0.06, 0.272), (0.24, 0.317), (0.60, 0.317), (0.80, 0.284)):
        lathe(T("ferro"), x, d, PAV + zz, [(0.0, r + 0.004), (0.045, r + 0.005)], seg=16)
    lathe(T("legno_chiaro"), x, d, PAV + 0.90, [(0.0, 0.36), (0.035, 0.36)], seg=20)
    z = PAV + 0.935
    interni.bottiglia(x + 0.10, d - 0.08, z, "verde_vetro", 0.32, etichetta="panna", tappo="vino")
    for a, b in ((-0.12, 0.05), (0.06, 0.16)):
        interni.bicchiere(x + a, d + b, z, 0.09, 0.032, "vino")
    lathe(T("terracotta"), x - 0.14, d - 0.16, z, [(0.0, 0.05), (0.03, 0.09), (0.03, 0.08), (0.01, 0.05)], seg=12)
    r = interni.caso(8)
    for i in range(9):                                                 # taralli
        with qui(x - 0.14 + r.uniform(-0.045, 0.045), d - 0.16 + r.uniform(-0.045, 0.045), r.uniform(0, 180)):
            linea(T("crosta"), [(0.018 * math.cos(q), z + 0.030 + 0.006 * (i % 3), 0.014 * math.sin(q)) for q in [math.pi * k / 3 for k in range(7)]], 0.006, 4)
    for x in (-4.75, -4.02):                                           # sgabelli
        lathe(L("cromo"), x, -2.38, PAV, [(0.0, 0.20), (0.02, 0.20), (0.04, 0.03), (0.66, 0.025), (0.68, 0.08)], seg=12)
        lathe(T("granata"), x, -2.38, PAV + 0.68, [(0.0, 0.17), (0.02, 0.185), (0.06, 0.185), (0.08, 0.15)], seg=14)
        linea(L("cromo"), [(x + 0.15 * math.cos(q), PAV + 0.27, -2.38 + 0.15 * math.sin(q)) for q in [math.pi * k / 5 for k in range(11)]], 0.009, 5)


def gelati_e_jukebox():
    x0, x1, d1 = 2.12, 3.30, S1 + 0.66                                 # pozzetto dei gelati
    box(T("bianco"), x0, x1, PAV + 0.10, PAV + 0.86, S1 + 0.03, d1)
    box(T("nero"), x0 + 0.02, x1 - 0.02, PAV, PAV + 0.10, S1 + 0.05, d1 - 0.03)
    box(T("azzurro"), x0 - 0.004, x1 + 0.004, PAV + 0.52, PAV + 0.62, S1 + 0.03, d1 + 0.006)
    kit.inscription("GELATI", x0 + 0.25, x1 - 0.25, PAV + 0.345, 0.17, d1 + 0.004, T("rosso"), 3)
    box(L("acciaio"), x0 - 0.01, x1 + 0.01, PAV + 0.86, PAV + 0.90, S1 + 0.03, d1 + 0.012)
    for a, b in ((x0 + 0.06, (x0 + x1) / 2 - 0.02), ((x0 + x1) / 2 + 0.02, x1 - 0.06)):
        box(T("azzurro"), a, b, PAV + 0.90, PAV + 0.915, S1 + 0.09, d1 - 0.05)
        box(L("acciaio"), (a + b) / 2 - 0.09, (a + b) / 2 + 0.09, PAV + 0.915, PAV + 0.94, d1 - 0.13, d1 - 0.10)
    quadro("bar_giochi", "gelati", 2.66, 2.02, 0.72, L("acciaio"), S1, 0.02)
    quadro("bar_figure", "credito", 3.58, 2.02, 0.62, t=0, d=S1)

    x, d = 4.55, S1 + 0.62                                             # juke-box
    w, h = 0.40, 1.42
    corpo = [(x - w, PAV), (x + w, PAV)] + [(x + w * math.cos(math.pi * i / 16), PAV + h - w + w * math.sin(math.pi * i / 16)) for i in range(17)]
    prism(T("legno_scuro"), corpo, S1 + 0.02, d)
    largo = [(x + (a - x) * 1.05, PAV + (b - PAV) * 1.02) for a, b in corpo]
    prism(L("cromo"), largo, d - 0.16, d - 0.11)
    fronte = [(x + (a - x) * 0.97, PAV + 0.03 + (b - PAV) * 0.96) for a, b in corpo]
    sagoma("bar_giochi", "jukebox", fronte, x - w * 0.97, x + w * 0.97, PAV + 0.03, PAV + 0.03 + h * 0.96, d + 0.004)
    for s in (-1, 1):
        box(L("cromo"), *sorted((x + s * (w - 0.02), x + s * (w + 0.03))), PAV, PAV + 0.12, d - 0.10, d + 0.02)
    with qui(XI, -3.55, -90):                                          # telefono a gettoni
        box(T("legno"), -0.24, 0.24, 1.12, 1.95, 0.0, 0.02)
        box(T("arancio"), -0.14, 0.14, 1.32, 1.72, 0.02, 0.15)
        box(L("acciaio"), -0.11, 0.05, 1.36, 1.54, 0.15, 0.158)
        for i in range(12):
            box(T("nero"), -0.095 + 0.045 * (i % 3), -0.062 + 0.045 * (i % 3), 1.375 + 0.038 * (i // 3), 1.402 + 0.038 * (i // 3), 0.158, 0.166)
        linea(T("nero"), [(0.10, 1.38, 0.16), (0.105, 1.46, 0.20), (0.105, 1.62, 0.20), (0.10, 1.70, 0.16)], 0.018, 7)
        linea(L("acciaio"), [(0.10, 1.38, 0.17), (0.14, 1.20, 0.19), (0.06, 1.14, 0.17), (0.02, 1.32, 0.13)], 0.006, 5)
        box(T("legno"), -0.24, 0.24, 1.08, 1.12, 0.0, 0.26)
        box(T("giallo"), -0.18, 0.12, 1.12, 1.15, 0.03, 0.22)          # l'elenco


def appesi():
    with qui(-XI, 0, 90):                                              # muro di sinistra: locandina, calendario, licenza, San Pietro col lumino
        quadro("bar_foto", "sagra", 1.10, 1.98, 0.74, T("legno"))
        quadro("bar_foto", "calendario", 1.98, 1.98, 0.42, t=0)
        quadro("bar_figure", "licenza", 2.62, 2.02, 0.36, T("ottone"), t=0.018)
        quadro("bar_figure", "santino", 3.92, 2.02, 0.34, T("ottone"), t=0.02)
        box(T("legno_scuro"), 3.72, 4.12, 1.60, 1.63, 0.0, 0.12)
        lathe(T("rosso"), 3.92, 0.06, 1.63, [(0.0, 0.026), (0.06, 0.030), (0.06, 0.02)], seg=8)
        ball(T("lampada"), 3.92, 1.70, 0.06, 0.012, 6)
        for s in (-1, 1):
            lathe(T("vetro"), 3.92 + s * 0.14, 0.06, 1.63, [(0.0, 0.02), (0.08, 0.026)], seg=7)
            for k in range(3):
                ball(T(("rosa", "rosso", "bianco")[k]), 3.92 + s * 0.14 + 0.022 * (k - 1), 1.74 + 0.012 * (k % 2), 0.06, 0.018, 6)
    with qui(XI, 0, -90):                                              # muro di destra: la squadra della promozione e quella del '74
        quadro("bar_foto", "squadra", -1.55, 2.02, 1.10, T("legno_scuro"), t=0.05)
        quadro("bar_foto", "vecchia", -2.72, 2.02, 0.62, T("nero"))
    quadro("bar_figure", "sciarpa", 0.0, 3.17, 1.30, t=0, d=S1)
    with qui(0, FI, 180):
        quadro("bar_figure", "bestemmie", -1.48, 2.02, 0.44, t=0)
    for s in (-1, 1):
        interni.globo(s * 3.85, 2.72, -2.55, 3.80, 0.13)
    interni.ventilatore(0.0, 3.05, -2.55, 3.80)


# ---- saletta ------------------------------------------------------------------------------------------------------------------------
def saletta():
    box(PA, XL - 0.15, XL, PAV - 0.05, SOF, DI, S0)
    box(VO, XL, XI, SB, SOF, DI, S0)
    k = PAV + 1.35
    def fascia(x0, x1):                                                # smalto verde lavabile fino a mezz'altezza
        box(SA, x0, x1, PAV, k, 0.0, 0.008)
        box(T("verde"), x0, x1, k, k + 0.03, 0.0, 0.012)
        box(T("legno_scuro"), x0, x1, PAV, PAV + 0.10, 0.0, 0.020)
    with qui(XI, 0, -90):
        fascia(DI, S0)
    with qui(0, DI, 0):
        fascia(XL, XI)
    with qui(XL, 0, 90):
        fascia(-S0, -DI)
    with qui(0, S0, 180):
        fascia(-XI, -AX * 1.17); fascia(AX * 1.17, -XL)
    for x in (-0.2, 3.9):
        interni.neon(x, SB, -6.85, 1.30)
    with qui(XL, -5.75, 90):
        interni.porta_chiusa(0.0, 0.80, PAV, 2.12, T("panna"), T("legno_scuro"), mano=-1)
        figura("bar_figure", "bagno", -0.18, 0.18, 1.62, 1.77, 0.062)
    with qui(XL, 0, 90):
        quadro("bar_foto", "sagra", 7.75, 2.02, 0.62, T("legno"))
        box(T("legno"), 6.42, 7.18, 1.80, 1.88, 0.0, 0.02)             # attaccapanni, con la coppola di qualcuno
        for i in range(4):
            linea(L("ottone"), [(6.52 + 0.187 * i, 1.85, 0.02), (6.52 + 0.187 * i, 1.83, 0.075), (6.52 + 0.187 * i, 1.87, 0.095)], 0.008, 5)
        with qui(6.707, 0.10, 0):
            lathe(T("cuoio"), 0.0, 0.0, 1.80, [(0.0, 0.125), (0.02, 0.135), (0.05, 0.13), (0.085, 0.09), (0.095, 0.0)], seg=14)
            wedge(T("cuoio"), -0.085, 0.085, [(0.09, 1.80), (0.18, 1.785), (0.18, 1.795), (0.09, 1.82)])


def briscola():
    x, d, z = 3.90, -6.85, PAV
    for a in (-1, 1):
        for b in (-1, 1):
            wedge(T("legno_scuro"), x + a * 0.38 - 0.03, x + a * 0.38 + 0.03, [(d + b * 0.38 - 0.03, z), (d + b * 0.38 + 0.03, z), (d + b * 0.38 + 0.035, z + 0.70), (d + b * 0.38 - 0.035, z + 0.70)])
    box(T("legno_scuro"), x - 0.42, x + 0.42, z + 0.62, z + 0.71, d - 0.42, d + 0.42)
    box(T("legno"), x - 0.47, x + 0.47, z + 0.71, z + 0.745, d - 0.47, d + 0.47)
    box(T("panno"), x - 0.42, x + 0.42, z + 0.744, z + 0.749, d - 0.42, d + 0.42)
    t = z + 0.751
    carta = lambda i: (i % 5 * 0.2, i // 5 * 0.5, i % 5 * 0.2 + 0.2, i // 5 * 0.5 + 0.5)
    for i, (a, b, g, c) in enumerate(((0.02, 0.05, 12, 0), (-0.04, -0.03, -31, 6), (0.24, -0.02, 90, 3), (-0.20, 0.31, 5, 5), (0.29, 0.26, 40, 7))):
        distesa("bar_figure", "carte", x + a, t + 0.0012 * i, d + b, 0.058, 0.092, g, carta(c))
    box(T("carta"), x + 0.20, x + 0.258, t, t + 0.022, d - 0.05, d + 0.042)              # il mazzo
    distesa("bar_figure", "carte", x + 0.229, t + 0.0235, d - 0.004, 0.058, 0.092, 0, carta(4))
    for g in range(4):                                                 # tre carte in mano a ognuno, coperte sul panno
        with qui(x, d, 90 * g):
            for j in range(3):
                distesa("bar_figure", "carte", -0.03 + 0.030 * j, t + 0.0012 * j, 0.33, 0.058, 0.092, 14 * (1 - j), carta(9))
    for a, b, c in ((-0.32, -0.12, "vino"), (0.34, -0.30, "vino"), (-0.33, 0.13, "ambra")):
        interni.bicchiere(x + a, d + b, t, 0.09, 0.030, c)
    lathe(T("vetro"), x - 0.17, d + 0.16, t, [(0.0, 0.05), (0.02, 0.055), (0.02, 0.045), (0.006, 0.045)], seg=12)
    for a, b, g in ((0.0, 0.78, 180), (0.78, 0.0, -90), (0.0, -0.78, 0), (-0.80, 0.06, 84)):
        interni.sedia(x + a, d + b, g, PAV)
    with qui(XI, 0, -90):                                              # lavagna dei punti e quadri
        h = quadro("bar_giochi", "segnapunti", -6.75, 1.95, 0.52, T("legno"))
        box(T("legno"), -7.02, -6.48, 1.95 - h / 2 - 0.07, 1.95 - h / 2 - 0.045, 0.0, 0.07)
        tube(T("bianco"), (-6.80, 1.95 - h / 2 - 0.037, 0.05), (-6.73, 1.95 - h / 2 - 0.037, 0.05), 0.006, seg=6)
        quadro("bar_foto", "vecchia", -5.75, 2.00, 0.72, T("legno_scuro"))
    with qui(5.12, -8.12, -50):                                        # televisore in alto nell'angolo
        z0, w, h = 2.28, 0.42, 0.60
        box(T("legno_scuro"), -w, w, z0, z0 + h, -0.30, 0.16)
        wedge(T("nero"), -w * 0.7, w * 0.7, [(-0.48, z0 + 0.08), (-0.30, z0 + 0.04), (-0.30, z0 + h - 0.04), (-0.48, z0 + h - 0.10)])
        box(T("nero"), -w + 0.02, w - 0.02, z0 + 0.02, z0 + h - 0.02, 0.158, 0.170)
        figura("bar_foto", "partita", -w + 0.05, w - 0.12, z0 + 0.05, z0 + h - 0.05, 0.174)
        for i in range(3):
            lathe_z = z0 + 0.12 + 0.12 * i
            ball(L("acciaio"), w - 0.065, lathe_z, 0.175, 0.020, 8)
        for s in (-1, 1):
            tube(L("acciaio"), (0.0, z0 + h, -0.05), (s * 0.26, z0 + h + 0.36, -0.10), 0.005, seg=5)
        box(T("ferro"), -0.26, 0.26, z0 - 0.03, z0, -0.42, 0.10)
        for s in (-1, 1):
            tube(T("ferro"), (s * 0.20, z0 - 0.02, 0.06), (s * 0.08, z0 - 0.30, -0.62), 0.014, seg=6)


def coppa(x, d, z, h, mat=None):
    m = mat or L("ottone")
    box(T("nero"), x - h * 0.16, x + h * 0.16, z, z + h * 0.18, d - h * 0.16, d + h * 0.16)
    lathe(m, x, d, z + h * 0.18, [(0.0, h * 0.14), (h * 0.04, h * 0.12), (h * 0.12, h * 0.03), (h * 0.26, h * 0.04), (h * 0.36, h * 0.15), (h * 0.60, h * 0.22), (h * 0.74, h * 0.23), (h * 0.76, h * 0.20)], seg=12)
    for s in (-1, 1):
        linea(m, [(x + s * h * 0.18, z + h * 0.60, d), (x + s * h * 0.31, z + h * 0.70, d), (x + s * h * 0.30, z + h * 0.86, d), (x + s * h * 0.22, z + h * 0.88, d)], h * 0.018, 5)


GAGLIARDETTI = (("bianco", "nero"), ("giallo", "rosso"), ("azzurro", "bianco"), ("granata", "panna"), ("verde", "bianco"))


def gagliardetto(x, z, w, a, b):
    """bandierina a punta con la riga in mezzo e l'asticella d'ottone."""
    prism(T(a), [(x - w / 2, z - w * 0.95), (x, z - w * 1.45), (x + w / 2, z - w * 0.95), (x + w / 2, z), (x - w / 2, z)], 0.004, 0.012)
    prism(T(b), [(x - w * 0.16, z - w * 1.29), (x, z - w * 1.45), (x + w * 0.16, z - w * 1.29), (x + w * 0.16, z), (x - w * 0.16, z)], 0.012, 0.015)
    tube(L("ottone"), (x - w * 0.60, z + 0.004, 0.010), (x + w * 0.60, z + 0.004, 0.010), 0.006, seg=5)
    linea(T("panna"), [(x - w * 0.5, z, 0.010), (x, z + w * 0.35, 0.006), (x + w * 0.5, z, 0.010)], 0.002, 3)


def giochi():
    # flipper LA TARANTA, contro il muro di fondo, dritto davanti alla porta
    x, d0, w = 0.02, DI + 0.06, 0.30
    f = d0 + 1.30
    for s in (-1, 1):
        for q, h in ((f - 0.10, 0.62), (d0 + 0.10, 0.70)):
            tube(L("cromo"), (x + s * (w - 0.03), PAV, q + 0.02), (x + s * (w - 0.03), PAV + h, q), 0.016, 0.022, 6)
    wedge(T("blu"), x - w, x + w, [(d0, PAV + 0.62), (f, PAV + 0.55), (f, PAV + 0.80), (d0, PAV + 1.00)])
    for s in (-1, 1):
        wedge(L("cromo"), *sorted((x + s * w, x + s * (w - 0.025))), [(d0 + 0.18, PAV + 0.95), (f + 0.01, PAV + 0.79), (f + 0.01, PAV + 0.84), (d0 + 0.18, PAV + 1.005)])
        ball(T("rosso"), x + s * (w + 0.008), PAV + 0.72, f - 0.12, 0.020, 8)
    box(L("cromo"), x - w, x + w, PAV + 0.78, PAV + 0.845, f - 0.03, f + 0.02)
    a, b = PAV + 0.815, PAV + 0.972
    figura("bar_giochi", "piano", x - w + 0.03, x + w - 0.03, a, b, lambda z: f - 0.03 - (z - a) / (b - a) * 1.09)
    box(T("nero"), x - w - 0.03, x + w + 0.03, PAV + 0.98, PAV + 1.66, d0, d0 + 0.20)
    figura("bar_giochi", "vetro", x - w + 0.01, x + w - 0.01, PAV + 1.10, PAV + 1.56, d0 + 0.204)
    for s in (-1, 1):
        box(L("cromo"), *sorted((x + s * (w + 0.03), x + s * (w + 0.005))), PAV + 1.0, PAV + 1.66, d0 + 0.19, d0 + 0.215)
    box(T("nero"), x - 0.12, x + 0.12, PAV + 0.60, PAV + 0.74, f, f + 0.02)                # gettoniera
    for s in (-1, 1):
        box(T("arancio"), x + s * 0.05 - 0.02, x + s * 0.05 + 0.02, PAV + 0.64, PAV + 0.69, f + 0.02, f + 0.028)
    tube(L("cromo"), (x + 0.22, PAV + 0.70, f), (x + 0.22, PAV + 0.70, f + 0.09), 0.010, seg=6)

    # videogioco
    x, w = 1.12, 0.33
    lato = [(d0, PAV), (d0 + 0.62, PAV), (d0 + 0.62, PAV + 0.86), (d0 + 0.80, PAV + 0.94), (d0 + 0.78, PAV + 1.02), (d0 + 0.50, PAV + 1.10), (d0 + 0.40, PAV + 1.55), (d0 + 0.62, PAV + 1.62), (d0 + 0.62, PAV + 1.80), (d0, PAV + 1.80)]
    for s in (-1, 1):
        wedge(T("giallo"), *sorted((x + s * w, x + s * (w - 0.025))), lato)
    dentro = [(q - 0.03 if q > d0 + 0.05 else q, z) for q, z in lato]
    wedge(T("nero"), x - w + 0.02, x + w - 0.02, dentro)
    a, b = PAV + 1.14, PAV + 1.51
    figura("bar_giochi", "video", x - 0.24, x + 0.24, a, b, lambda z: d0 + 0.485 - (z - a) / (b - a) * 0.085)
    box(T("rosso"), x - w + 0.03, x + w - 0.03, PAV + 1.64, PAV + 1.78, d0 + 0.585, d0 + 0.602)
    kit.inscription("MARZIANI", x - 0.26, x + 0.26, PAV + 1.71, 0.075, d0 + 0.604, T("giallo"), 3)
    tube(L("acciaio"), (x - 0.15, PAV + 0.95, d0 + 0.64), (x - 0.15, PAV + 1.06, d0 + 0.65), 0.008, seg=6)
    ball(T("rosso"), x - 0.15, PAV + 1.07, d0 + 0.65, 0.022, 8)
    for i in range(3):
        lathe(T(("bianco", "rosso", "azzurro")[i]), x + 0.05 + 0.07 * i, d0 + 0.65, PAV + 0.985 - 0.0 * i, [(0.0, 0.018), (0.022, 0.016)], seg=8)

    # calcio balilla
    x, d, w, l = -1.22, -7.62, 0.37, 0.70
    for a in (-1, 1):
        for b in (-1, 1):
            box(T("legno_scuro"), *sorted((x + a * w, x + a * (w - 0.09))), PAV, PAV + 0.62, *sorted((d + b * (l - 0.04), d + b * (l - 0.13))))
    box(T("legno"), x - w, x + w, PAV + 0.58, PAV + 0.74, d - l, d + l)
    for s in (-1, 1):
        box(T("legno"), *sorted((x + s * w, x + s * (w - 0.035))), PAV + 0.74, PAV + 0.90, d - l, d + l)
        box(T("legno"), x - w, x + w, PAV + 0.74, PAV + 0.90, *sorted((d + s * l, d + s * (l - 0.05))))
        box(T("nero"), x - 0.10, x + 0.10, PAV + 0.742, PAV + 0.83, *sorted((d + s * (l - 0.052), d + s * (l - 0.045))))
        for i in range(8):                                             # segnagol
            ball(T("nero" if s > 0 else "bianco"), x - 0.21 + 0.06 * i, PAV + 0.925, d + s * (l - 0.025), 0.016, 6)
    with qui(x, d, 90):
        distesa("bar_giochi", "campetto", 0.0, PAV + 0.744, 0.0, 2 * l - 0.12, 2 * w - 0.08)
    file = ((-0.57, 1, 0), (-0.41, 2, 0), (-0.245, 3, 1), (-0.082, 5, 0), (0.082, 5, 1), (0.245, 3, 0), (0.41, 2, 1), (0.57, 1, 1))
    for q, n, chi in file:
        s = 1 if chi else -1
        z = PAV + 0.845
        tube(L("acciaio"), (x - w - (0.30 if s < 0 else 0.12), z, d + q), (x + w + (0.30 if s > 0 else 0.12), z, d + q), 0.008, seg=6)
        tube(T("nero"), (x + s * (w + 0.19), z, d + q), (x + s * (w + 0.30), z, d + q), 0.017, seg=7)
        for i in range(n):
            u = x + (i - (n - 1) / 2) * (0.62 / max(n, 2))
            box(T("rosso" if chi else "bianco"), u - 0.020, u + 0.020, z - 0.045, z + 0.030, d + q - 0.012, d + q + 0.012)
            box(T("pelle"), u - 0.013, u + 0.013, z + 0.030, z + 0.058, d + q - 0.012, d + q + 0.012)
            box(T("nero"), u - 0.014, u + 0.014, z - 0.088, z - 0.045, d + q - 0.010, d + q + 0.014)
    ball(T("bianco"), x + 0.06, PAV + 0.760, d + 0.16, 0.016, 8)

    # mensola delle coppe e foto sul muro di fondo
    z = 2.52
    box(T("legno_scuro"), 1.95, 3.55, z - 0.035, z, DI, DI + 0.24)
    for q in (2.10, 3.40):
        wedge(T("legno_scuro"), q - 0.02, q + 0.02, [(DI, z - 0.22), (DI, z - 0.035), (DI + 0.20, z - 0.035)])
    for q, h, m in ((2.10, 0.26, None), (2.38, 0.36, None), (2.74, 0.46, None), (3.10, 0.32, L("cromo")), (3.38, 0.24, None)):
        coppa(q, DI + 0.12, z, h, m)
    quadro("bar_foto", "gol", 2.75, 1.88, 1.06, T("legno_scuro"), DI, t=0.05)
    quadro("bar_foto", "giornale", 3.95, 1.92, 0.46, T("nero"), DI)
    quadro("bar_figure", "sciarpa", 0.55, 2.62, 1.10, t=0, d=DI)
    with qui(0, S0, 180):
        quadro("bar_figure", "bestemmie", -3.90, 2.10, 0.66, t=0)
        for i in range(5):                                             # gagliardetti delle altre squadre
            gagliardetto(-2.90 + 0.30 * i, 2.42, 0.20, *GAGLIARDETTI[i])


# ---- collisioni -----------------------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *q: box(PA, *q)
    for s in (-1, 1):
        q = lambda a, c: sorted((s * a, s * c))
        b(*q(PT, W + 0.05), -0.3, FZ0, FI, 0.06)                       # facciata: sotto le vetrine, e il resto fino al primo piano (i vetri fermano)
        b(*q(PT, W + 0.05), FZ0, SOF, FI, 0.02)
        b(*q(XI, W), -0.3, SOF, -D, FI)
        b(*q(PT - 0.10, PT + 0.02), PAV, 2.24, FI - 0.86, FI)          # le ante aperte
    b(-PT, PT, PZ, SOF, FI, 0.0)
    b(-W, W, -0.3, SOF, -D, DI)
    b(-W, W, SOF, H, -D, 0.0)
    b(-W, W, H, H + 0.85, -0.25, 0.0)
    b(-W, W, H, H + 0.85, -D, -D + 0.25)
    for s in (-1, 1):
        b(*sorted((s * W, s * (W - 0.25))), H, H + 0.85, -D, 0.0)
    b(-1.7, 1.7, 4.25, 4.42, 0.0, 1.0)
    b(-1.7, 1.7, 4.42, 5.35, 0.92, 1.0)
    b(-XI, XI, -0.3, PAV, DI, FI)
    b(-1.25, 1.25, -0.3, PAV, FI, 0.16)
    b(-XI, -AX, PAV, SOF, S0, S1)
    b(AX, XI, PAV, SOF, S0, S1)
    b(-AX, AX, AZ + 0.45, SOF, S0, S1)
    b(XL - 0.2, XL, PAV, SOF, DI, S0)
    b(-XI, XI, 3.55, SOF, DI, FI)
    b(BX0, BX1 + 0.04, PAV, BZ, BD0, BD1 + 0.08)                       # bancone, retrobanco
    b(BX1 - 0.94, BX1, BZ, BZ + 0.42, BD0 + 0.08, BD1)
    b(-4.48, -2.10, PAV, 0.92, S1, S1 + 0.46)
    b(-4.14, -3.02, 0.92, 1.50, S1, S1 + 0.46)
    for x, d, r in ((4.52, -1.42, 0.30), (3.05, -2.72, 0.30)):
        b(x - r, x + r, PAV, PAV + 0.74, d - r, d + r)
    b(-4.70, -4.10, PAV, PAV + 0.93, -1.55, -0.95)
    for x in (-4.75, -4.02):
        b(x - 0.15, x + 0.15, PAV, PAV + 0.75, -2.53, -2.23)
    b(2.11, 3.31, PAV, PAV + 0.92, S1, S1 + 0.67)
    b(4.13, 4.97, PAV, PAV + 1.42, S1, S1 + 0.63)
    b(3.43, 4.37, PAV, PAV + 0.75, -7.32, -6.38)                       # briscola, flipper, videogioco, balilla
    b(-0.29, 0.33, PAV, PAV + 1.0, DI, DI + 1.38)
    b(-0.31, 0.35, PAV + 1.0, PAV + 1.66, DI, DI + 0.28)
    b(0.79, 1.45, PAV, PAV + 1.80, DI, DI + 0.72)
    b(-1.60, -0.84, PAV, PAV + 0.90, -8.33, -6.91)
    for x, d in ((-3.7, 1.8), (3.3, 1.8)):                             # fuori: tavolini, cestino
        b(x - 0.35, x + 0.35, 0.0, 0.75, d - 0.35, d + 0.35)
    b(5.5, 5.9, 0.0, 0.8, 0.3, 0.7)


def texture():
    im = {IN: interni.immagine(IN, interni.scacchi((0.70, 0.62, 0.48), (0.42, 0.19, 0.14))), PE: interni.immagine(PE, interni.perline(kit.COLORS[PE]))}
    im.update(scultura.pietre_texture("", 71, {PA: ("rumore", 256, 0.055, 0.0), VO: ("rumore", 256, 0.045, 0.0), SA: ("rumore", 128, 0.05, 0.0)}))
    return im


def arredi_fuori():
    lampada = kit.prop("street_lamp_02", 250)
    for s in (-1, 1):
        kit.place(lampada, s * 4.95, -0.5 - 0.1 - 0.4, 4.6)
    tavolo = kit.prop("outdoor_table_chair_set_01", 500)
    sedia = kit.prop("plastic_monobloc_chair_01", 200)
    cestino = kit.prop("metal_trash_can", 150, key="cestino", keep=lambda n: n in ("metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right"))
    for x, y, r in ((-3.7, -2.3, 1.45), (3.3, -2.3, 1.7)):             # sotto la tenda, fuori dalla strada
        kit.place(tavolo, x, y, rot=r)
    for x, r in ((-5.5, 0.2), (5.0, -0.15)):
        kit.place(sedia, x, -1.2, rot=r)
    kit.place(cestino, 5.7, -1.0)


def main():
    kit.start()
    kit.set_origin(0, -0.5)                                            # la facciata sta 0,5 m davanti al punto del luogo: nei dati di `interno` z = -d - 0,5
    sol = scultura.collisioni_inizio()
    sol(False)
    interni.fogli(ID, "bar_foto", "bar_figure", "bar_giochi")
    facciata("intonaco_giallo", "tenda_rossa", "BAR SPORT", PA)
    for f in (sala, bancone, retrobanco, tavolini, gelati_e_jukebox, appesi, saletta, briscola, giochi):
        f()
    kit.inscription("CAFFÈ", -4.55, -2.65, 1.62, 0.24, -0.155, "lettere_oro", 4)            # scritte sulle vetrine
    kit.inscription("GELATI", 2.65, 4.55, 1.62, 0.24, -0.155, "lettere_oro", 4)
    solo_urto(urti)
    ob = interni.costruisci(ID, texture())
    ob["lod1_min"] = 0.12
    ob["lod1_dentro"] = f"{-XI - 0.1},{XI + 0.1},{DI - 0.1},{FI + 0.1},0.34"
    ob["lod1_fermi"] = ",".join((PA, VO, IN, PE, SA, "intonaco_giallo"))
    if "bozza" not in sys.argv:
        occhi = [(x, -d, z) for x in (-4.9, -3.6, -2.4, -0.9, 0.9, 2.3, 3.7, 5.2) for d in (-0.8, -2.3, -3.9) for z in (1.1, 1.8, 2.5)]
        occhi += [(x, -d, z) for x in (-1.9, -0.4, 0.7, 1.9, 3.0, 5.1) for d in (-5.4, -6.4, -7.0, -8.3) for z in (1.1, 1.8, 2.6)]
        occhi = [(x, y - 0.5, z) for x, y, z in occhi]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli")
    arredi_fuori()
    kit.save()


if __name__ == "__main__":
    main()
