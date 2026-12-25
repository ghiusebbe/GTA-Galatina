"""
Pasticceria De Paolis, Piazza San Pietro, Galatina (inventata). Fuori è la casa di piazza del Bar Sport con altri colori; dentro si entra a piedi:
negozio con la vetrina dei dolci e, dietro, il laboratorio col forno. Misure e idee: Tools/sorgenti/galatina_pasticceria/LEGGIMI.md.

    python3 Tools/figure_interni.py pasticceria                          (solo se cambiano foto, listino e cartellini)
    blender -b Modelli/galatina_pasticceria.blend --python Modelli/galatina_pasticceria.py [-- bozza]
    blender -b Modelli/galatina_pasticceria.blend --python Tools/blender_landmark.py -- esporta

x = destra per chi guarda la facciata, d = verso la piazza (0 = filo del muro, dentro è negativo), z = dal marciapiede.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import galatina_bar as casa  # noqa: E402
import interni  # noqa: E402
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatina_bar import AX as _, D, DI, FI, FW, FX, FZ0, H, PAV, PT, PZ, SOF, W, XI, coppa  # noqa: E402,F401
from interni import L, T, distesa, figura, linea, quadro, qui, rett  # noqa: E402
from kit import ball, box, lathe, prism, tube, wedge  # noqa: E402

ID = "galatina_pasticceria"
S1, S0 = -4.35, -4.60                                  # il muro fra negozio e laboratorio
VX, VW, VZ = 2.75, 0.58, 2.25                          # il passaggio: centro, mezza larghezza, architrave
BX1, BD0, BD1 = 1.60, -2.95, -2.15                     # banco: capo di destra, dietro, davanti (a sinistra tocca il muro)
G0, G1 = -4.55, 0.25                                   # la parte a vetri
BZ, GZ = 1.02, 1.30                                    # piano di marmo, cima della vetrina
SL = 3.50                                              # soffitto del laboratorio
TX0, TX1, TD0, TD1, TZ = -3.30, 0.30, -6.45, -5.65, 0.90 + PAV      # tavolo di marmo

PV, MU, SO, PI, PL = "past_pavimento", "past_muro", "past_soffitto", "past_piastrelle", "past_cotto"
kit.COLORS.update({PV: (0.80, 0.78, 0.72), MU: (0.60, 0.73, 0.65), SO: (0.93, 0.89, 0.79), PI: (0.90, 0.89, 0.85), PL: (0.62, 0.42, 0.30)})
kit.TILE.update({PV: 1.2, MU: 3.0, SO: 3.0, PI: 0.6, PL: 1.6})
crema, oro = T("panna"), L("ottone")


# ---- dolci -----------------------------------------------------------------------------------------------------------------------
def dolce(x, d, z, tinta="crosta", rx=0.038, rd=0.056, h=0.040, n=8, anelli=((0.0, 0.92), (0.45, 1.0), (1.0, 0.38))):
    """pasticciotto e parenti: un ovale bombato. anelli = (altezza, larghezza) in parti."""
    v = [kit.P(x + rx * r * math.cos(2 * math.pi * i / n), z + h * q, d + rd * r * math.sin(2 * math.pi * i / n)) for q, r in anelli for i in range(n)]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(anelli) - 1) for i in range(n)]
    kit.add(T(tinta), v, f + [list(range((len(anelli) - 1) * n, len(anelli) * n))])


TONDO = ((0.0, 0.86), (0.35, 1.0), (0.80, 0.74), (1.0, 0.30))          # quelli che si guardano da vicino


def dama(x, d, z):
    """bocca di dama: cupoletta glassata con la ciliegina."""
    lathe(T("bianco"), x, d, z, [(0.0, 0.034), (0.024, 0.035), (0.044, 0.014)], seg=7)
    lathe(T("rosso"), x, d, z + 0.042, [(0.0, 0.010), (0.014, 0.005)], seg=4)


def cannolo(x, d, z, gradi):
    with qui(x, d, gradi):
        tube(T("crosta"), (0.0, z + 0.021, -0.060), (0.0, z + 0.021, 0.060), 0.021, seg=6)
        for s in (-1, 1):
            tube(T("bianco"), (0.0, z + 0.021, s * 0.055), (0.0, z + 0.021, s * 0.070), 0.016, 0.010, 5)


def torta(x, d, z, r, sotto, sopra, frutti=None, h=0.075):
    """torta tonda su un'alzata, col suo giro di decorazioni."""
    lathe(T("bianco"), x, d, z, [(0.0, 0.07), (0.03, 0.018), (0.080, 0.018), (0.095, r * 1.14)], seg=14)
    z += 0.095
    lathe(T(sotto), x, d, z, [(0.0, r), (h * 0.92, r * 1.01)], seg=14)
    lathe(T(sopra), x, d, z + h * 0.90, [(0.0, r * 1.02), (h * 0.12, r * 0.98)], seg=14)
    for i in range(8 if frutti else 0):
        a = 2 * math.pi * i / 8
        lathe(T(frutti), x + r * 0.80 * math.cos(a), d + r * 0.80 * math.sin(a), z + h * 0.98, [(0.0, 0.017), (0.022, 0.008)], seg=5)


def scatola(x, d, z, w, p, h, gradi=0, nastro="rosso"):
    """pacchetto di dolci: carta della casa, nastro e fiocco."""
    with qui(x, d, gradi):
        box(T("carta"), -w / 2, w / 2, z, z + h, -p / 2, p / 2)
        figura("past_figure", "confezione", -w / 2, w / 2, z, z + h, p / 2 + 0.001, (0, 0, 1, min(1, h / w)))
        distesa("past_figure", "confezione", 0, z + h + 0.001, 0, w, p, 0, (0, 0, 1, min(1, p / w)))
        n = T(nastro)
        box(n, -0.008, 0.008, z, z + h + 0.004, -p / 2 - 0.003, p / 2 + 0.003)
        box(n, -w / 2 - 0.003, w / 2 + 0.003, z, z + h + 0.004, -0.008, 0.008)
        for s in (-1, 1):
            prism(n, [(0, z + h + 0.004), (s * 0.052, z + h + 0.012), (s * 0.040, z + h + 0.044)], -0.007, 0.007)


def barattolo(x, d, z, dentro, r=0.062, h=0.20):
    """vaso di vetro coi confetti: si vede il colore di quello che c'è dentro."""
    lathe(T(dentro), x, d, z, [(0.0, r * 0.94), (0.015, r), (h * 0.74, r)], seg=8)
    lathe(L("vetro"), x, d, z + h * 0.74, [(0.0, r), (h * 0.12, r), (h * 0.20, r * 0.74)], seg=8)
    lathe(oro, x, d, z + h * 0.93, [(0.0, r * 0.82), (0.030, r * 0.80), (0.040, r * 0.25)], seg=8)


def cartello(nome, x, d, z, w=0.135):
    """cartellino del prezzo, appena sdraiato."""
    h = w * 24 / 60
    wedge(T("carta"), x - w / 2, x + w / 2, [(d, z), (d - 0.012, z), (d - 0.032, z + h), (d - 0.020, z + h)])
    figura("past_figure", nome, x - w / 2, x + w / 2, z, z + h, lambda q: d + 0.001 - 0.020 * (q - z) / h)


# ---- negozio: scatola, soffitto, vetrine ------------------------------------------------------------------------------------------
def pannelli(x0, x1, z0, z1, d, quanti):
    """specchiature a rilievo con la cornice dorata, sul legno dipinto."""
    w = (x1 - x0) / quanti
    for i in range(quanti):
        a, b = x0 + w * i + 0.07, x0 + w * (i + 1) - 0.07
        for p in ((a, b, z0, z0 + 0.022), (a, b, z1 - 0.022, z1), (a, a + 0.022, z0, z1), (b - 0.022, b, z0, z1)):
            box(oro, *p, d - 0.002, d + 0.010)
        prism(crema, rett(a + 0.05, b - 0.05, z0 + 0.05, z1 - 0.05), d - 0.002, d + 0.008)


def guscio(x0, x1, d0, d1, z0, z1, rientro, n=6):
    """volta a padiglione: dai muri si piega verso l'interno fino al riquadro piatto."""
    v, giro = [], []
    for i in range(n + 1):
        t = math.pi / 2 * i / n
        a, z = rientro * (1 - math.cos(t)), z0 + (z1 - z0) * math.sin(t)
        v += [kit.P(x, z, d) for x, d in ((x0 + a, d0 + a), (x1 - a, d0 + a), (x1 - a, d1 - a), (x0 + a, d1 - a))]
    f = [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n) for k in range(4)] + [[4 * n + k for k in (3, 2, 1, 0)]]
    q = f[0]                                                           # le facce guardano dentro la stanza
    e1, e2 = [b - a for a, b in zip(v[q[0]], v[q[1]])], [b - a for a, b in zip(v[q[0]], v[q[2]])]
    nz = e1[0] * e2[1] - e1[1] * e2[0]
    kit.add(SO, v, f if nz < 0 else [g[::-1] for g in f])


def negozio():
    box(PV, -XI, XI, 0.02, PAV, S0, FI)
    scultura.solido(MU, rett(-XI, XI, PAV - 0.05, SOF), [(rett(VX - VW, VX + VW, PAV, VZ), None)], S0, S1)
    box(PV, VX - VW, VX + VW, PAV - 0.01, PAV + 0.002, S0, S1)
    for d0, d1 in ((S1, S1 + 0.03), (S0 - 0.03, S0)):                  # mostra del passaggio
        for s in (-1, 1):
            box(crema, *sorted((VX + s * VW, VX + s * (VW + 0.10))), PAV, VZ + 0.10, d0, d1)
        box(crema, VX - VW, VX + VW, VZ, VZ + 0.10, d0, d1)
    for s in (-1, 1):
        box(crema, *sorted((VX + s * VW, VX + s * (VW - 0.02))), PAV, VZ, S0, S1)
    box(crema, VX - VW, VX + VW, VZ - 0.02, VZ, S0, S1)
    kit.inscription("LABORATORIO", VX - 0.42, VX + 0.42, VZ + 0.05, 0.055, S1 + 0.031, "lettere_oro", 3)

    guscio(-XI, XI, S1, FI, 3.06, 3.80, 0.85)
    for x0, x1, d0, d1 in ((-XI, XI, S1, S1 + 0.07), (-XI, XI, FI - 0.07, FI), (-XI, -XI + 0.07, S1, FI), (XI - 0.07, XI, S1, FI)):
        box(crema, x0, x1, 2.98, 3.07, d0, d1)
        box(oro, x0, x1, 2.965, 2.98, *((d0, d1 - 0.03) if d0 == S1 else (d0 + 0.03, d1)))
    m = (S1 + FI) / 2                                                  # stucchi del riquadro e rosone del lampadario
    for a, b in ((0.95, 0.018), (1.10, 0.012)):
        x, p = XI - a, (FI - S1) / 2 - a
        for q in ((-x, x, m - p, m - p + 0.035), (-x, x, m + p - 0.035, m + p), (-x, -x + 0.035, m - p, m + p), (x - 0.035, x, m - p, m + p)):
            box(oro if b < 0.015 else crema, q[0], q[1], 3.80 - b, 3.80, q[2], q[3])
    for x in (-2.7, 2.7):
        lathe(crema, x, m, 3.76, [(0.0, 0.10), (0.012, 0.24), (0.03, 0.30), (0.04, 0.30)], seg=20)
        lampadario(x, 2.86, m, 3.78)

    k = PAV + 1.10                                                     # boiserie bassa, tutto attorno
    def fascia(x0, x1, z1=k, n=None):
        box(crema, x0, x1, PAV, z1, 0.0, 0.025)
        box(crema, x0, x1, z1, z1 + 0.05, 0.0, 0.05)
        box(T("verde"), x0, x1, PAV, PAV + 0.11, 0.0, 0.035)
        pannelli(x0, x1, PAV + 0.18, z1 - 0.08, 0.025, n or max(1, round((x1 - x0) / 0.8)))
    with qui(XI, 0, -90):
        fascia(S1, FI)
    with qui(-XI, 0, 90):
        fascia(-FI, -BD1 - 0.02)
    with qui(0, S1, 0):
        fascia(VX + VW + 0.10, XI)
    with qui(0, FI, 180):
        for s in (-1, 1):
            fascia(*sorted((s * 1.02, s * 2.12)))
            box(crema, *sorted((s * 5.08, s * XI)), PAV, k, 0.0, 0.025)


def lampadario(x, z, d, alto):
    """lampadario d'ottone a cinque tulipani."""
    tube(oro, (x, z - 0.10, d), (x, alto, d), 0.010, seg=6)
    lathe(oro, x, d, z - 0.16, [(0.0, 0.01), (0.03, 0.045), (0.08, 0.05), (0.13, 0.018)], seg=10)
    for i in range(5):
        with qui(x, d, 72 * i + 10):
            linea(oro, [(0.03, z - 0.06, 0), (0.16, z - 0.14, 0), (0.28, z - 0.08, 0), (0.30, z + 0.0, 0)], 0.008, 5)
            lathe(T("lampada"), 0.30, 0.0, z, [(0.0, 0.022), (0.03, 0.045), (0.08, 0.050), (0.12, 0.068)], seg=9)


def sposini(x, d, z, s=1.0):
    for k, c in ((-1, "bianco"), (1, "nero")):
        lathe(T(c), x + 0.020 * k * s, d, z, [(0.0, (0.026 if k < 0 else 0.013) * s), (0.045 * s, 0.012 * s), (0.075 * s, 0.015 * s), (0.085 * s, 0.006 * s)], seg=7)
        ball(T("pelle"), x + 0.020 * k * s, z + 0.096 * s, d, 0.011 * s, 6)


def vetrine():
    for s in (-1, 1):                                                  # pedane davanti alle vetrine
        x0, x1 = sorted((s * 2.15, s * 5.08))
        box(crema, x0, x1, PAV + 0.08, 0.97, FI - 0.58, FI)
        box(T("verde"), x0 + 0.02, x1 - 0.02, PAV, PAV + 0.08, FI - 0.55, FI)
        box(T("marmo"), x0 - 0.02, x1 + 0.02, 0.97, 1.003, FI - 0.61, FI - 0.09)
        with qui(0, FI - 0.58, 180):
            pannelli(*sorted((-x0, -x1)), PAV + 0.16, 0.90, 0.0, 4)
        tube(oro, (x0, 1.13, FI - 0.58), (x1, 1.13, FI - 0.58), 0.008, seg=6)
        for i in range(5):
            x = x0 + (x1 - x0) * i / 4
            tube(oro, (x, 1.0, FI - 0.58), (x, 1.13, FI - 0.58), 0.007, seg=5)
    z = 1.004
    # a sinistra la torta nuziale, le torte, e il cartone sul vetro rotto
    x, d = -3.05, FI - 0.34
    lathe(oro, x, d, z, [(0.0, 0.25), (0.018, 0.25), (0.020, 0.10)], seg=20)
    q = z + 0.02
    for r, h in ((0.21, 0.13), (0.15, 0.12), (0.095, 0.11)):
        lathe(T("bianco"), x, d, q, [(0.0, r), (h - 0.012, r), (h, r - 0.012), (h, 0.0)], seg=18)
        for i in range(int(r * 62)):                                   # giro di ciuffetti
            a = 2 * math.pi * i / int(r * 62)
            lathe(T("panna"), x + r * math.cos(a), d + r * math.sin(a), q, [(0.0, 0.016), (0.014, 0.013), (0.026, 0.003)], seg=5)
        for i in range(5):
            a = 2 * math.pi * i / 5 + r * 9
            ball(T("rosa"), x + r * 0.88 * math.cos(a), q + h + 0.012, d + r * 0.88 * math.sin(a), 0.017, 6)
        q += h
    sposini(x, d, q, 1.1)
    torta(-3.78, FI - 0.36, z, 0.135, "crosta", "crema", "rosso")
    torta(-4.68, FI - 0.38, z, 0.140, "cioccolato", "cioccolato", "bianco")
    scatola(-2.42, FI - 0.32, z, 0.24, 0.16, 0.12, 12, "verde")
    with qui(0, 0, 0):
        a, b, c, e = -4.80, -4.08, 1.09, 1.81
        box(T("cuoio"), a, b, c, e, -0.212, -0.204)
        figura("past_figure", "rattoppo", a, b, c, e, -0.200)
        with qui(0, -0.213, 180):
            figura("past_figure", "scatolone", -b, -a, c, e, 0.0, (0.02, 0.62, 0.42, 0.98))
    # a destra la pasta reale, la piramide dei pasticciotti, i pacchi
    x, d = 3.60, FI - 0.35
    lathe(L("cromo"), x, d, z, [(0.0, 0.10), (0.015, 0.08), (0.03, 0.02), (0.10, 0.02), (0.115, 0.27), (0.125, 0.275)], seg=18)
    q = z + 0.125
    for j, (n, r) in enumerate(((12, 0.205), (8, 0.135), (4, 0.065), (1, 0.0))):
        for i in range(n):
            a = 2 * math.pi * i / n + 0.3 * j
            dolce(x + r * math.cos(a), d + r * math.sin(a), q + 0.036 * j, rx=0.040, rd=0.050, n=8, anelli=TONDO)
    lathe(T("paglia"), 4.42, FI - 0.35, z, [(0.0, 0.14), (0.05, 0.19), (0.07, 0.20), (0.07, 0.18), (0.03, 0.14)], seg=16)       # frutti di pasta di mandorla
    r = interni.caso(21)
    for i in range(17):
        a, p = r.uniform(0, 6.28), 0.145 * math.sqrt(r.random())
        c = ("arancio", "giallo", "rosso", "verde", "rosa", "granata")[i % 6]
        xx, dd, zz = 4.42 + p * math.cos(a), FI - 0.35 + p * math.sin(a), z + 0.085 + 0.045 * (1 - p / 0.145)
        ball(T(c), xx, zz, dd, 0.034, 7)
        tube(T("foglia"), (xx, zz + 0.026, dd), (xx + 0.012, zz + 0.045, dd), 0.004, seg=4)
    for i, (x, w, p, h, g, n) in enumerate(((2.55, 0.30, 0.22, 0.11, -8, "rosso"), (2.90, 0.22, 0.16, 0.09, 14, "verde"), (4.84, 0.22, 0.20, 0.13, -12, "rosso"))):
        scatola(x, FI - 0.34, z, w, p, h, g, n)
    scatola(2.55, FI - 0.34, z + 0.114, 0.21, 0.16, 0.08, 10, "verde")
    kit.inscription("TORTE NUZIALI", -4.62, -2.58, 2.53, 0.15, -0.155, "lettere_oro", 4)      # scritte sui vetri alti
    kit.inscription("PASTICCIOTTI", 2.58, 4.62, 2.53, 0.15, -0.155, "lettere_oro", 4)


# ---- negozio: banco, scaffale, tavolino ------------------------------------------------------------------------------------------
def banco():
    x0, x1 = -XI, BX1
    box(T("verde"), x0, x1 - 0.03, PAV, PAV + 0.10, BD0 + 0.05, BD1 - 0.04)
    for a, b, top in ((x0, G0, BZ), (G0, G1, 0.57), (G1, x1, BZ)):
        box(crema, a, b, PAV + 0.10, top - 0.035, BD0 + 0.02, BD1 - 0.02)
        box(T("marmo"), a, b + (0.03 if b == x1 else 0), top - 0.035, top, BD0, BD1 + 0.015)
        with qui(0, BD1 - 0.02, 0):
            pannelli(a, b, PAV + 0.16, top - 0.09, 0.0, max(1, round((b - a) / 0.80)))
    with qui(x1, 0, 90):
        pannelli(-BD1 + 0.02, -BD0 - 0.02, PAV + 0.16, BZ - 0.09, 0.0, 1)
    a, b, c, e = G0, G1, 0.57, GZ                                      # la parte a vetri: ottone, cristalli che non si disegnano, tre campate
    for i in range(4):
        x = a + (b - a) * i / 3 + (0.012 if i == 0 else -0.012 if i == 3 else 0)
        linea(oro, [(x, c, BD1 - 0.01), (x, c + 0.36, BD1 - 0.02), (x, e - 0.13, BD1 - 0.11), (x, e, BD0 + 0.34), (x, e, BD0 + 0.03)], 0.011, 6)
    for q, z in ((BD0 + 0.34, e), (BD1 - 0.02, c + 0.36), (BD1 - 0.01, c + 0.015)):
        tube(oro, (a, z, q), (b, z, q), 0.009, seg=6)
    box(T("marmo"), a, b, e, e + 0.025, BD0, BD0 + 0.33)
    box(crema, a, b, c, e, BD0, BD0 + 0.025)
    for x in (a, b):
        box(crema, *sorted((x, x + (0.02 if x == a else -0.02))), c, e, BD0, BD0 + 0.10)
    s2 = 0.92
    box(L("vetro"), a + 0.02, b - 0.02, s2, s2 + 0.010, BD0 + 0.03, BD1 - 0.30)
    tube(oro, (a, s2 + 0.005, BD1 - 0.30), (b, s2 + 0.005, BD1 - 0.30), 0.007, seg=5)
    box(T("neon"), a + 0.05, b - 0.05, e - 0.022, e - 0.004, BD0 + 0.27, BD0 + 0.31)
    z1, z2 = c + 0.012, s2 + 0.022
    w = (b - a) / 3
    r = interni.caso(17)

    def vassoio(u0, u1, d0, d1, z):
        box(oro, u0, u1, z - 0.012, z, d0, d1)
    u = a                                                              # prima campata: torte e cannoli
    for i, (s, t, f) in enumerate((("crema", "granata", "foglia"), ("bianco", "bianco", "rosso"), ("cioccolato", "panna", "cioccolato"))):
        torta(u + 0.28 + 0.52 * i, BD1 - 0.33, z1 - 0.012, 0.150, s, t, f, 0.07)
    vassoio(u + 0.10, u + w - 0.10, BD0 + 0.06, BD1 - 0.33, z2)
    for i in range(15):
        for j in range(2):
            cannolo(u + 0.17 + 0.092 * i, BD0 + 0.16 + 0.17 * j, z2, 0)
    cartello("c_cannoli", u + 0.62, BD1 - 0.305, z2)
    u = a + w                                                          # seconda: bocche di dama e fruttoni
    vassoio(u + 0.08, u + w - 0.08, BD0 + 0.10, BD1 - 0.09, z1)
    for i in range(14):
        for j in range(4):
            if j < 2 or r.random() > 0.12:
                dama(u + 0.15 + 0.100 * i, BD1 - 0.20 - 0.125 * j, z1)
    cartello("c_dame", u + 0.80, BD1 - 0.055, z1, 0.17)
    vassoio(u + 0.08, u + w - 0.08, BD0 + 0.06, BD1 - 0.33, z2)
    for i in range(15):
        for j in range(3):
            dolce(u + 0.15 + 0.093 * i, BD0 + 0.12 + 0.125 * j, z2, "cioccolato")
    cartello("c_fruttoni", u + 0.95, BD1 - 0.305, z2)
    u = a + 2 * w                                                      # terza, davanti alla porta: pasticciotti sopra e sotto
    vassoio(u + 0.08, u + w - 0.08, BD0 + 0.10, BD1 - 0.09, z1)
    vassoio(u + 0.08, u + w - 0.08, BD0 + 0.06, BD1 - 0.33, z2)
    for i in range(15):
        for j in range(4):
            if r.random() > (0.0 if j > 1 else 0.10):
                dolce(u + 0.15 + 0.093 * i, BD1 - 0.21 - 0.128 * j, z1)
        for j in range(3):
            if i < 9 or j == 0:
                dolce(u + 0.15 + 0.093 * i, BD0 + 0.12 + 0.125 * j, z2)
    cartello("c_pasticciotti", u + 0.72, BD1 - 0.055, z1, 0.20)
    cartello("c_reale", u + 1.25, BD1 - 0.305, z2)
    for i in range(10):                                                # frutti di pasta reale
        ball(T(("arancio", "rosso", "giallo", "verde", "rosa")[i % 5]), u + 1.04 + 0.085 * (i % 5) + 0.02, z2 + 0.028, BD0 + 0.27 + 0.10 * (i // 5), 0.028, 6)

    # sul marmo di sinistra: la cassa di una volta
    with qui(-5.10, -2.56, 180):
        z = BZ
        wedge(L("ottone"), -0.24, 0.24, [(-0.22, z), (0.24, z), (0.24, z + 0.11), (0.05, z + 0.22), (-0.04, z + 0.38), (-0.22, z + 0.40)])
        for i in range(6):
            for j in range(3):
                q, zz = 0.205 - 0.062 * j, z + 0.135 + 0.036 * j
                tube(L("acciaio"), (-0.175 + 0.07 * i, zz - 0.02, q), (-0.175 + 0.07 * i, zz + 0.022, q + 0.012), 0.004, seg=4)
                lathe(T("bianco" if i < 5 else "rosso"), -0.175 + 0.07 * i, q + 0.012, zz + 0.020, [(0.0, 0.015), (0.006, 0.015)], seg=7)
        box(L("ottone"), -0.17, 0.17, z + 0.39, z + 0.54, -0.18, -0.10)
        box(T("nero"), -0.14, 0.14, z + 0.42, z + 0.51, -0.102, -0.094)
        for i, c in enumerate("120"):
            kit.inscription(c, -0.10 + 0.075 * i, -0.04 + 0.075 * i, z + 0.465, 0.06, -0.093, T("bianco"), 3)
        box(T("legno_scuro"), -0.26, 0.26, z, z + 0.095, -0.23, 0.225)
        linea(L("acciaio"), [(0.24, z + 0.20, 0.0), (0.30, z + 0.20, 0.0), (0.30, z + 0.33, 0.09)], 0.008, 5)
        ball(T("nero"), 0.30, z + 0.345, 0.095, 0.020, 7)

    # sul marmo di destra: il vassoio appena sfornato, carta, nastro, il quaderno dei crediti
    z = BZ
    lathe(L("cromo"), 1.30, -2.42, z, [(0.0, 0.15), (0.010, 0.17), (0.012, 0.15)], seg=18)
    for i, (p, q) in enumerate(((-0.05, -0.06), (0.05, -0.05), (-0.055, 0.055), (0.045, 0.06), (0.0, 0.0))):
        dolce(1.30 + p, -2.42 + q, z + (0.012 if i < 4 else 0.044), rx=0.040, rd=0.053, n=10, anelli=TONDO)
    distesa("past_foto", "cuntu", 0.66, z + 0.010, -2.40, 0.30, 0.21, -8)
    with qui(0.66, -2.40, -8):
        box(T("granata"), -0.155, 0.155, z, z + 0.004, -0.11, 0.11)
        box(T("carta"), -0.150, 0.150, z + 0.004, z + 0.0095, -0.105, 0.105)
        tube(T("blu"), (0.08, z + 0.016, 0.06), (0.17, z + 0.016, -0.03), 0.005, seg=5)
    tube(T("carta"), (0.36, z + 0.105, -2.82), (0.84, z + 0.105, -2.82), 0.055, seg=12)       # rotolo di carta col suo tagliacarta
    for x in (0.35, 0.85):
        box(T("ferro"), x - 0.012, x + 0.012, z, z + 0.17, -2.89, -2.75)
    tube(T("ferro"), (0.35, z + 0.17, -2.77), (0.85, z + 0.17, -2.77), 0.007, seg=5)
    for x, c in ((1.02, "rosso"), (1.10, "verde")):                    # rocchetti di nastro
        tube(T(c), (x - 0.025, z + 0.05, -2.80), (x + 0.025, z + 0.05, -2.80), 0.050, seg=12)
    scatola(1.40, -2.78, z, 0.22, 0.16, 0.10, 10)
    lathe(oro, 0.38, -2.26, z, [(0.0, 0.035), (0.006, 0.036), (0.020, 0.030), (0.032, 0.010), (0.044, 0.006)], seg=12)        # campanello


def scaffale():
    x0, x1, z0, cima, n = -5.40, 1.72, 0.94, 2.50, 5
    d1, d2 = S1 + 0.36, S1 + 0.27
    box(crema, x0, x1, PAV, z0 - 0.03, S1, d1 - 0.02)
    box(T("marmo"), x0 - 0.02, x1 + 0.02, z0 - 0.03, z0, S1, d1)
    w = (x1 - x0) / n
    with qui(0, d1 - 0.02, 0):
        pannelli(x0, x1, PAV + 0.10, z0 - 0.08, 0.0, 2 * n)
        for i in range(2 * n):
            ball(oro, x0 + w / 2 * (i + (0.84 if i % 2 == 0 else 0.16)), 0.62, 0.02, 0.013, 6)
    box(T("specchio"), x0 + 2 * w + 0.05, x0 + 3 * w - 0.05, z0, cima, S1, S1 + 0.012)
    box(T("verde"), x0, x0 + 2 * w, z0, cima, S1, S1 + 0.010)
    box(T("verde"), x0 + 3 * w, x1, z0, cima, S1, S1 + 0.010)
    for i in range(n + 1):
        x = x0 + w * i
        box(crema, x - 0.045, x + 0.045, z0, cima, S1, d2)
        tube(oro, (x, z0 + 0.10, d2 + 0.012), (x, cima - 0.12, d2 + 0.012), 0.014, seg=7)
        for z in (z0 + 0.06, cima - 0.12):
            box(oro, x - 0.03, x + 0.03, z, z + 0.04, d2 - 0.005, d2 + 0.032)
    wedge(crema, x0 - 0.10, x1 + 0.10, [(S1, cima), (d2, cima), (d2 + 0.07, cima + 0.07), (d2 + 0.07, cima + 0.10), (S1, cima + 0.10)])
    box(oro, x0 - 0.09, x1 + 0.09, cima + 0.060, cima + 0.075, d2 + 0.05, d2 + 0.078)
    piani = (1.40, 1.80, 2.16)
    for i in range(n):
        for z in piani[1:] if i == 2 else piani:
            if i == 2 and z != piani[2]:
                continue
            box(crema, x0 + w * i + 0.04, x0 + w * (i + 1) - 0.04, z - 0.022, z, S1, d2 - 0.02)
    r, q = interni.caso(33), S1 + 0.14
    colori = ("bianco", "rosa", "azzurro", "giallo", "verde", "arancio", "cioccolato", "rosso", "panna")
    for i, z in ((0, 1.40), (1, 1.80), (3, 1.80), (4, 1.40), (2, 2.16)):      # vasi di confetti
        for k in range(7):
            barattolo(x0 + w * i + 0.16 + 0.185 * k, q, z, colori[(k * 2 + i) % 9], 0.066, 0.25 if z < 2 else 0.23)
    for i, z in ((0, 1.80), (3, 1.40), (4, 2.16), (1, 2.16)):          # scatole con la carta della casa
        x = x0 + w * i + 0.20
        while x < x0 + w * (i + 1) - 0.18:
            l = r.uniform(0.20, 0.30)
            scatola(x + l / 2 - 0.06, q, z, l, 0.17, r.uniform(0.09, 0.15), 0, r.choice(("rosso", "verde", "blu")))
            x += l + 0.05
    for i, z in ((1, 1.40), (4, 1.80)):                                # rosoli e liquori
        x = x0 + w * i + 0.12
        while x < x0 + w * (i + 1) - 0.10:
            interni.bottiglia(x, q, z, r.choice(("ambra", "verde_vetro", "vino", "vetro", "azzurro")), r.uniform(0.24, 0.31), 0.036, r.choice(("carta", "panna", "giallo", "rosso")), r.choice(("ottone", "nero", "rosso")), 6)
            x += r.uniform(0.095, 0.135)
    for i, z in ((0, 2.16), (3, 2.16)):                                # alzatine e zuccheriere d'argento
        for k in range(4):
            x = x0 + w * i + 0.22 + 0.33 * k
            lathe(L("cromo"), x, q, z, [(0.0, 0.05), (0.02, 0.015), (0.08, 0.015), (0.10, 0.10), (0.13, 0.10), (0.19, 0.02)], seg=9)
    x = x0 + 2.5 * w                                                   # al centro, davanti allo specchio: le coppe
    for k, h in ((-0.42, 0.34), (0.0, 0.52), (0.42, 0.30)):
        coppa(x + k, S1 + 0.20, z0, h)
    quadro("past_foto", "orologio", x, 1.80, 0.36, t=0, d=S1 + 0.012)
    quadro("past_figure", "targa", x, 2.80, 1.52, oro, S1 + 0.02, t=0.025)
    for i in range(3):                                                 # guantiere di cartone, una dentro l'altra
        for k in range(6):
            a = x0 + w * (0.32 + 1.05 * i + (1.0 if i == 2 else 0))
            box(oro if k % 2 else T("carta"), a - 0.17 + 0.012 * i, a + 0.17, z0 + 0.012 * k, z0 + 0.012 * (k + 1), S1 + 0.07, S1 + 0.31)


def frigo_torte():
    x0, x1, d0, d1, z = 4.32, 5.48, S1 + 0.05, S1 + 0.66, PAV
    box(crema, x0, x1, z + 0.06, z + 0.50, d0, d1)
    box(T("nero"), x0 + 0.03, x1 - 0.03, z, z + 0.06, d0, d1 - 0.04)
    box(crema, x0, x1, z + 1.80, z + 2.02, d0, d1)
    box(crema, x0, x1, z + 0.50, z + 1.80, d0, d0 + 0.03)
    for x in (x0, x1):
        for q in (d0, d1):
            box(oro, *sorted((x, x + (0.03 if x == x0 else -0.03))), z + 0.50, z + 1.80, *sorted((q, q + (0.03 if q == d0 else -0.03))))
    with qui(0, d1, 0):
        pannelli(x0, x1, z + 0.12, z + 0.45, 0.0, 1)
    kit.inscription("TORTE", x0 + 0.30, x1 - 0.30, z + 1.91, 0.11, d1 + 0.004, "lettere_oro", 3)
    box(T("neon"), x0 + 0.06, x1 - 0.06, z + 1.785, z + 1.80, d1 - 0.12, d1 - 0.08)
    for k, zz in enumerate((z + 0.505, z + 0.94, z + 1.37)):
        if k:
            box(L("vetro"), x0 + 0.02, x1 - 0.02, zz - 0.012, zz, d0 + 0.03, d1 - 0.03)
        for i, (s, t, f) in enumerate(((("rosa", "bianco", "rosso"), ("crosta", "crema", None)), (("bianco", "bianco", "verde"), ("cioccolato", "cioccolato", "arancio")), (("crema", "rosso", "bianco"), ("azzurro", "bianco", "azzurro")))[k]):
            torta(x0 + 0.31 + 0.54 * i, (d0 + d1) / 2 + 0.03, zz, 0.175, s, t, f, 0.10)


def tavolino():
    x, d = 4.35, -2.35
    interni.tavolino(x, d, PAV)
    for a, b, g in ((0.80, 0.0, -90), (-0.42, 0.62, 146)):
        interni.sedia(x + a, d + b, g, PAV, crema, T("granata"))
    z = PAV + 0.742
    interni.tazzina(x + 0.12, d - 0.10, z)
    lathe(T("bianco"), x + 0.10, d + 0.12, z, [(0.0, 0.04), (0.006, 0.085), (0.012, 0.09), (0.008, 0.05)], seg=12)
    dolce(x + 0.10, d + 0.12, z + 0.010, n=10, anelli=TONDO)
    interni.bicchiere(x - 0.10, d - 0.02, z, 0.11, 0.030)
    lathe(T("vetro"), x - 0.14, d + 0.15, z, [(0.0, 0.03), (0.05, 0.035), (0.10, 0.015), (0.11, 0.018)], seg=8)
    for k in range(3):
        a = 2.1 * k
        tube(T("foglia"), (x - 0.14, z + 0.10, d + 0.15), (x - 0.14 + 0.03 * math.cos(a), z + 0.20, d + 0.15 + 0.03 * math.sin(a)), 0.003, seg=4)
        ball(T(("rosa", "bianco", "rosso")[k]), x - 0.14 + 0.03 * math.cos(a), z + 0.21, d + 0.15 + 0.03 * math.sin(a), 0.018, 6)
    with qui(XI, 0, -90):                                              # muro di destra: 1961, il premio, il primo giorno di Uccio
        quadro("past_foto", "fondazione", -1.35, 1.92, 0.80, oro, t=0.04)
        quadro("past_foto", "premio", -2.30, 1.92, 0.54, T("legno_scuro"))
        quadro("past_foto", "diploma", -2.30, 1.38, 0.50, T("legno_scuro"), t=0.02)
        quadro("past_foto", "fatia", -3.20, 1.90, 0.80, crema)
    quadro("past_foto", "prezzi", 3.86, 1.92, 0.54, oro, S1, 0.025)
    with qui(-XI, 0, 90):                                              # a sinistra lo specchio reclame coi dolci sotto
        prism(oro, [(0.78 + 0.62 * p, 1.42 + 1.18 * q) for p, q in ((0, 0), (1, 0), (1, 0.8), (0.86, 0.95), (0.5, 1), (0.14, 0.95), (0, 0.8))], 0.0, 0.03)
        prism(T("specchio"), [(0.82 + 0.54 * p, 1.46 + 1.09 * q) for p, q in ((0, 0), (1, 0), (1, 0.8), (0.86, 0.95), (0.5, 1), (0.14, 0.95), (0, 0.8))], 0.03, 0.036)
    lathe(T("terracotta"), -5.30, FI - 0.55, PAV, [(0.0, 0.13), (0.26, 0.18), (0.30, 0.19), (0.30, 0.16), (0.25, 0.15)], seg=14)        # un'aspidistra nell'angolo
    r = interni.caso(4)
    for i in range(15):
        a, l, h = 2.4 * i, r.uniform(0.16, 0.34), r.uniform(0.40, 0.72)
        with qui(-5.30, FI - 0.55, math.degrees(a)):
            v = [kit.P(p, PAV + z, q) for p, z, q in ((-0.012, 0.26, 0.02), (0.012, 0.26, 0.02), (0.045, 0.26 + h * 0.62, 0.02 + l * 0.42), (-0.045, 0.26 + h * 0.62, 0.02 + l * 0.42), (0.006, 0.26 + h * 0.92, 0.02 + l), (-0.006, 0.26 + h * 0.92, 0.02 + l))]
            f = [[0, 1, 2, 3], [3, 2, 4, 5]]
            kit.add(T("foglia"), v, f + [g[::-1] for g in f])


# ---- laboratorio -----------------------------------------------------------------------------------------------------------------
def laboratorio():
    box(PL, -XI, XI, 0.02, PAV, DI, S0)
    box(SO, -XI, XI, SL, SOF, DI, S0)
    k = PAV + 1.95
    def fascia(x0, x1):
        box(PI, x0, x1, PAV, k, 0.0, 0.012)
        box(T("verde"), x0, x1, k, k + 0.05, 0.0, 0.016)
        box(SO, x0, x1, k + 0.05, SL, 0.0, 0.008)
    with qui(XI, 0, -90):
        fascia(DI, S0)
    with qui(-XI, 0, 90):
        fascia(-S0, -DI)
    with qui(0, DI, 0):
        fascia(-XI, XI)
    with qui(0, S0, 180):
        fascia(-XI, -VX - VW - 0.10); fascia(-VX + VW + 0.10, XI)
        box(SO, -VX - VW - 0.10, -VX + VW + 0.10, VZ + 0.10, SL, 0.0, 0.008)
    for x in (-1.5, 3.2):
        interni.neon(x, SL, -6.55, 1.40)
    with qui(-0.35, DI + 0.012, 0):                                    # la porta sul vicolo, col catenaccio
        interni.porta_chiusa(0.0, 0.90, PAV, 2.12, T("verde"), crema)
        for z in (0.55, 1.45):
            box(T("ferro"), -0.30, 0.52, z, z + 0.035, 0.060, 0.075)


def forni():
    f = DI + 1.05                                                      # il forno a legna, di pietra, con la bocca ad arco
    x0, x1, m, zt = -XI, -3.75, -4.70, 2.05
    arco = [(m - 0.36, 0.98), (m + 0.36, 0.98)] + [(m + 0.36 * math.cos(math.pi * i / 10), 1.20 + 0.26 * math.sin(math.pi * i / 10)) for i in range(11)]
    legna = [(m - 0.30, PAV + 0.02), (m + 0.30, PAV + 0.02)] + [(m + 0.30 * math.cos(math.pi * i / 8), 0.52 + 0.20 * math.sin(math.pi * i / 8)) for i in range(9)]
    scultura.solido("pietra", rett(x0, x1, PAV - 0.02, zt), [(arco, None), (legna, None)], f - 0.50, f)
    box("pietra", x0, x1, PAV - 0.02, zt, DI, DI + 0.12)
    box("pietra", x1 - 0.20, x1, PAV - 0.02, zt, DI, f - 0.50)
    box("pietra", x0, x1, zt - 0.10, zt, DI, f - 0.50)
    box(T("cuoio"), m - 0.42, m + 0.42, 0.95, 0.98, DI + 0.12, f - 0.02)
    box(T("buio"), m - 0.44, m + 0.44, 0.90, 1.55, f - 0.56, f - 0.50)
    box(T("buio"), m - 0.36, m + 0.36, PAV, 0.80, f - 0.56, f - 0.50)
    box("pietra", x0, x1 + 0.03, 0.86, 0.96, f, f + 0.12)              # davanzale della bocca
    for a, b in zip(arco[2:], arco[3:]):                               # ghiera
        g = lambda p: (m + (p[0] - m) * 1.30, 1.20 + (p[1] - 1.20) * 1.42)
        prism("zoccolo", [a, g(a), g(b), b], f - 0.01, f + 0.035)
    r = interni.caso(6)
    for i in range(13):                                                # brace
        ball(T(r.choice(("arancio", "rosso", "giallo", "nero"))), m + r.uniform(-0.28, 0.28), 1.005, f - r.uniform(0.20, 0.42), r.uniform(0.028, 0.048), 6)
    for x, h, c in ((m - 0.16, 0.20, "arancio"), (m - 0.05, 0.27, "giallo"), (m + 0.08, 0.22, "arancio"), (m + 0.19, 0.15, "giallo")):
        lathe(T(c), x, f - 0.40, 0.99, [(0.0, 0.045), (h * 0.35, 0.052), (h * 0.75, 0.020), (h, 0.002)], seg=6)
    for i in range(7):                                                 # la legna sotto
        x, z = m - 0.21 + 0.14 * (i % 4) + (0.07 if i > 3 else 0), PAV + 0.08 + (0.12 if i > 3 else 0)
        tube(T("cuoio"), (x, z, f - 0.48), (x + r.uniform(-0.02, 0.02), z, f - 0.04), r.uniform(0.048, 0.062), seg=7)
    with qui(m + 0.40, f + 0.01, 64):                                  # sportello di ghisa aperto
        prism(T("ferro"), [(0.0, 0.98), (0.70, 0.98)] + [(0.35 + 0.35 * math.cos(math.pi * i / 8), 1.20 + 0.25 * math.sin(math.pi * i / 8)) for i in range(9)], 0.0, 0.025)
        box(oro, 0.56, 0.62, 1.10, 1.22, 0.025, 0.055)
    kit.inscription("1961", m - 0.20, m + 0.20, 1.78, 0.13, f + 0.002, "zoccolo", 3)
    wedge(SO, x0, x1, [(DI, zt), (f, zt), (DI + 0.55, SL), (DI, SL)])  # cappa
    box("pietra", x0, x1 + 0.02, zt - 0.03, zt + 0.05, DI, f + 0.03)
    for i, (x, l) in enumerate(((-3.63, 2.25), (-3.55, 2.05))):        # le pale appoggiate
        tube(T("legno_chiaro"), (x, PAV, f - 0.30 + 0.10 * i), (x + 0.02, PAV + l - 0.42, f - 0.86), 0.014, seg=6)
        wedge(T("legno_chiaro"), x - 0.06, x + 0.10, [(f - 0.86, PAV + l - 0.45), (f - 0.845, PAV + l - 0.45), (f - 0.90, PAV + l), (f - 0.915, PAV + l)])

    x0, x1, d1 = -3.38, -2.02, DI + 0.96                               # il forno elettrico a tre camere
    box(L("acciaio"), x0, x1, PAV + 0.14, PAV + 1.86, DI + 0.03, d1)
    for x in (x0 + 0.06, x1 - 0.06):
        for q in (DI + 0.10, d1 - 0.06):
            box(T("nero"), x - 0.03, x + 0.03, PAV, PAV + 0.14, q - 0.03, q + 0.03)
    for k in range(3):
        z = PAV + 0.26 + 0.54 * k
        box(T("ferro"), x0 + 0.05, x1 - 0.30, z, z + 0.42, d1, d1 + 0.035)
        box(T("giallo" if k != 1 else "arancio"), x0 + 0.14, x1 - 0.39, z + 0.10, z + 0.30, d1 + 0.035, d1 + 0.040)
        for q in range(7):                                             # dentro si vede la teglia
            dolce(x0 + 0.22 + 0.115 * q, d1 + 0.040, z + 0.115, "cioccolato", 0.040, 0.004, 0.036, 6)
        tube(L("cromo"), (x0 + 0.12, z + 0.37, d1 + 0.075), (x1 - 0.37, z + 0.37, d1 + 0.075), 0.013, seg=7)
        for x in (x0 + 0.14, x1 - 0.39):
            tube(L("cromo"), (x, z + 0.37, d1 + 0.03), (x, z + 0.37, d1 + 0.075), 0.009, seg=5)
        for q in range(3):
            with qui(0, d1, 0):
                tube(T("nero"), (x1 - 0.15, z + 0.08 + 0.12 * q, 0.0), (x1 - 0.15, z + 0.08 + 0.12 * q, 0.030), 0.026, seg=9)
        ball(T("rosso" if k == 1 else "verde"), x1 - 0.07, z + 0.32, d1 + 0.004, 0.012, 6)
    wedge(L("acciaio"), x0 - 0.05, x1 + 0.05, [(DI + 0.02, 2.25), (d1 + 0.12, 2.25), (d1 + 0.12, 2.32), (DI + 0.45, 2.72), (DI + 0.02, 2.72)])
    box(L("acciaio"), x0 + 0.45, x1 - 0.45, 2.72, SL, DI + 0.02, DI + 0.42)

    x0, x1, d0, d1 = -1.68, -1.08, DI + 0.12, DI + 0.84                # carrello delle teglie
    for x in (x0, x1):
        for q in (d0, d1):
            box(L("acciaio"), x - 0.014, x + 0.014, PAV + 0.12, PAV + 1.76, q - 0.014, q + 0.014)
            lathe(T("nero"), x, q, PAV, [(0.0, 0.030), (0.03, 0.048), (0.09, 0.048), (0.12, 0.020)], seg=8)
    for z in (PAV + 0.14, PAV + 1.75):
        for q in (d0, d1):
            box(L("acciaio"), x0, x1, z - 0.012, z + 0.012, q - 0.012, q + 0.012)
        for x in (x0, x1):
            box(L("acciaio"), x - 0.012, x + 0.012, z - 0.012, z + 0.012, d0, d1)
    for k in range(9):
        z = PAV + 0.26 + 0.165 * k
        if k in (4,):
            continue
        box(L("acciaio"), x0 + 0.02, x1 - 0.02, z, z + 0.012, d0 + 0.01, d1 - 0.01)
        for i in range(5):
            for j in range(2 if k < 8 else 5):
                dolce(x0 + 0.095 + 0.103 * i, d1 - 0.075 - 0.118 * j, z + 0.012, "crosta" if k % 3 else "cioccolato", 0.040, 0.050, 0.036, 6)


def attrezzi():
    x0, x1, d1 = 0.48, 1.72, DI + 0.74                                 # frigorifero a due ante
    box(L("acciaio"), x0, x1, PAV + 0.12, PAV + 2.02, DI + 0.03, d1)
    box(T("nero"), x0 + 0.03, x1 - 0.03, PAV, PAV + 0.12, DI + 0.05, d1 - 0.05)
    for s, a, b in ((1, x0 + 0.02, (x0 + x1) / 2 - 0.008), (-1, (x0 + x1) / 2 + 0.008, x1 - 0.02)):
        box(L("acciaio"), a, b, PAV + 0.16, PAV + 1.82, d1, d1 + 0.035)
        x = b - 0.07 if s > 0 else a + 0.07
        tube(L("cromo"), (x, PAV + 0.86, d1 + 0.075), (x, PAV + 1.26, d1 + 0.075), 0.013, seg=7)
        for z in (PAV + 0.88, PAV + 1.24):
            tube(L("cromo"), (x, z, d1 + 0.03), (x, z, d1 + 0.075), 0.009, seg=5)
    box(T("nero"), (x0 + x1) / 2 - 0.12, (x0 + x1) / 2 + 0.12, PAV + 1.87, PAV + 1.96, d1, d1 + 0.006)
    kit.inscription("+4", (x0 + x1) / 2 - 0.05, (x0 + x1) / 2 + 0.05, PAV + 1.915, 0.055, d1 + 0.008, T("arancio"), 3)
    with qui(0, d1 + 0.036, 0):
        quadro("past_foto", "ricetta", 0.80, PAV + 1.42, 0.20, t=0, sp=0.006)

    with qui(x1, DI + 0.38, -90 + 180):                                # il grembiule appeso al fianco
        z = PAV
        ball(L("cromo"), 0.0, z + 1.66, 0.012, 0.014, 6)
        linea(T("bianco"), [(-0.10, z + 1.50, 0.012), (0.0, z + 1.66, 0.020), (0.10, z + 1.50, 0.012)], 0.006, 4)
        prism(T("bianco"), [(-0.10, z + 1.50), (0.10, z + 1.50), (0.13, z + 1.24), (0.21, z + 1.20), (0.17, z + 0.66), (0.06, z + 0.63), (-0.05, z + 0.66), (-0.16, z + 0.62), (-0.20, z + 1.20), (-0.13, z + 1.24)], 0.004, 0.020)
        prism(T("panna"), rett(-0.09, 0.09, z + 0.96, z + 1.10), 0.020, 0.024)
        prism(T("granata"), [(-0.05, z + 0.86), (0.02, z + 0.88), (0.04, z + 0.83), (-0.03, z + 0.81)], 0.020, 0.022)

    x0, x1, d1 = 2.02, 3.62, DI + 0.44                                 # scaffale degli ingredienti
    r = interni.caso(12)
    for x in (x0, x1):
        for q in (DI + 0.03, d1 - 0.03):
            box(T("grigio"), x - 0.018, x + 0.018, PAV, PAV + 1.92, q - 0.018, q + 0.018)
    for k, z in enumerate((PAV + 0.16, PAV + 0.62, PAV + 1.08, PAV + 1.50, PAV + 1.90)):
        box(T("grigio"), x0, x1, z - 0.02, z, DI + 0.02, d1)
        x = x0 + 0.13
        while x < x1 - 0.10 and k < 4:
            c = r.random()
            if k == 0 or (c < 0.35 and k < 3):                         # latte di strutto e di marmellata
                lathe(L("acciaio") if c < 0.5 else T("bianco"), x, DI + 0.22, z, [(0.0, 0.105), (0.25, 0.105), (0.255, 0.113), (0.275, 0.111)], seg=10)
                lathe(T(r.choice(("rosso", "blu", "verde", "giallo"))), x, DI + 0.22, z + 0.07, [(0.0, 0.108), (0.10, 0.108)], seg=10)
                x += 0.25
            elif c < 0.75:
                barattolo(x - 0.03, DI + 0.24, z, r.choice(("cioccolato", "bianco", "giallo", "granata", "crosta", "arancio")), 0.070, 0.26)
                x += 0.17
            else:
                w = r.uniform(0.14, 0.22)
                box(T(r.choice(("carta", "panna", "azzurro", "granata"))), x - 0.07, x - 0.07 + w, z, z + r.uniform(0.18, 0.30), DI + 0.10, d1 - 0.06)
                x += w + 0.06
    for i in range(3):                                                 # uova
        z = PAV + 1.90 + 0.055 * i
        box(T("grigio"), x0 + 0.14, x0 + 0.46, z, z + 0.035, DI + 0.06, DI + 0.38)
    for i in range(16):
        ball(T("pelle"), x0 + 0.185 + 0.076 * (i % 4), PAV + 2.055, DI + 0.105 + 0.076 * (i // 4), 0.024, 6)

    for i, (x, d, g, n) in enumerate(((4.10, DI + 0.34, 6, "farina"), (4.62, DI + 0.32, -5, "farina"), (5.18, DI + 0.34, 4, "zucchero"), (4.35, DI + 0.38, -3, "farina"), (4.92, DI + 0.36, 8, "zucchero"))):
        z = PAV + (0.0 if i < 3 else 0.30)                             # sacchi: tre coricati sotto, due sopra
        with qui(x, d, g):
            pr = [(-0.26, z + 0.03), (-0.20, z), (0.20, z), (0.27, z + 0.04), (0.28, z + 0.24), (0.20, z + 0.30), (-0.20, z + 0.30), (-0.27, z + 0.25)]
            wedge(T("carta"), -0.235, 0.235, pr)
            for s in (-1, 1):
                wedge(T("carta"), *sorted((s * 0.235, s * 0.262)), [(q * 0.86, z + 0.15 + (zz - z - 0.15) * 0.80) for q, zz in pr])
            distesa("past_figure", n, 0.0, z + 0.303, 0.0, 0.40, 0.36, 90)
            figura("past_figure", n, -0.20, 0.20, z + 0.055, z + 0.235, lambda q: 0.272 + 0.05 * (q - z - 0.05), (0, 0.22, 1, 0.66))

    with qui(XI, -7.00, -90):                                          # lavello
        box(L("acciaio"), -0.60, 0.60, PAV + 0.80, PAV + 0.86, 0.012, 0.60)
        for a, b in ((-0.55, -0.03), (0.03, 0.55)):
            box(T("grigio"), a, b, PAV + 0.862, PAV + 0.864, 0.10, 0.54)
            for u in ((a, b, 0.09, 0.105), (a, b, 0.535, 0.55), (a - 0.01, a + 0.005, 0.09, 0.55), (b - 0.005, b + 0.01, 0.09, 0.55)):
                box(L("cromo"), u[0], u[1], PAV + 0.86, PAV + 0.875, u[2], u[3])
        for a in (-0.56, 0.56):
            for b in (0.06, 0.55):
                box(L("acciaio"), a - 0.02, a + 0.02, PAV, PAV + 0.80, b - 0.02, b + 0.02)
        linea(L("cromo"), [(0, PAV + 0.86, 0.06), (0, PAV + 1.16, 0.06), (0, PAV + 1.20, 0.12), (0, PAV + 1.17, 0.26), (0, PAV + 1.12, 0.27)], 0.013, 7)
        for i in range(3):                                             # teglie a sgocciolare
            box(L("acciaio"), -0.50 + 0.06 * i, -0.49 + 0.06 * i, PAV + 0.87, PAV + 1.20, 0.12, 0.50)
        lathe(T("rosso"), 0.32, 0.34, PAV, [(0.0, 0.13), (0.27, 0.16), (0.28, 0.17), (0.28, 0.14), (0.05, 0.12)], seg=14)

    with qui(5.02, -5.28, -110):                                       # l'impastatrice
        z = PAV
        box(T("panna"), -0.24, 0.24, z, z + 0.12, -0.42, 0.40)
        wedge(T("panna"), -0.16, 0.16, [(-0.42, z + 0.10), (-0.12, z + 0.10), (-0.16, z + 1.0), (0.26, z + 1.06), (0.30, z + 1.32), (-0.30, z + 1.36), (-0.42, z + 1.20)])
        lathe(L("acciaio"), 0.0, 0.14, z + 0.44, [(0.0, 0.10), (0.05, 0.19), (0.20, 0.235), (0.36, 0.245), (0.37, 0.255), (0.37, 0.225), (0.24, 0.215)], seg=16)
        lathe(T("crema"), 0.0, 0.14, z + 0.66, [(0.0, 0.22), (0.02, 0.12), (0.035, 0.02)], seg=12)
        tube(L("cromo"), (0.0, z + 1.07, 0.14), (0.0, z + 0.80, 0.14), 0.022, seg=8)
        linea(L("cromo"), [(0.0, z + 0.82, 0.14), (0.09, z + 0.76, 0.14), (0.07, z + 0.68, 0.17), (0.0, z + 0.66, 0.20)], 0.013, 6)
        for s in (-1, 1):
            box(T("panna"), *sorted((s * 0.24, s * 0.28)), z + 0.70, z + 0.76, -0.14, 0.20)
        for i, c in enumerate(("verde", "rosso")):
            tube(T(c), (0.16, z + 1.16, -0.08 + 0.09 * i), (0.175, z + 1.16, -0.08 + 0.09 * i), 0.022, seg=9)

    with qui(0, S0 - 0.012, 180):                                      # sulla parete del negozio: mensola di stampi di rame e attrezzi appesi
        box(T("legno_scuro"), -0.60, 3.40, 1.96, 1.99, 0.0, 0.24)
        for i in range(9):
            x, h = -0.38 + 0.44 * i, (0.13, 0.17, 0.11)[i % 3]
            lathe(L("rame"), x, 0.13, 1.99, [(0.0, 0.055), (h * 0.3, 0.085), (h, 0.105), (h, 0.09)], seg=10)
        box(L("acciaio"), -0.40, 3.20, 1.80, 1.815, 0.0, 0.03)
        for i in range(12):
            x = -0.28 + 0.29 * i
            m = L("acciaio") if i % 3 else T("legno_chiaro")
            tube(m, (x, 1.80, 0.035), (x, 1.50, 0.035), 0.008, seg=5)
            if i % 3 == 1:                                             # fruste
                for a in range(4):
                    b = math.pi * a / 4
                    linea(L("acciaio"), [(x, 1.52, 0.05), (x + 0.035 * math.cos(b), 1.44, 0.05 + 0.035 * math.sin(b)), (x + 0.03 * math.cos(b), 1.36, 0.05 + 0.03 * math.sin(b)), (x, 1.33, 0.05)], 0.0035, 3)
            elif i % 3 == 2:                                           # mestoli
                lathe(L("acciaio"), x, 0.05, 1.45, [(0.0, 0.02), (0.02, 0.045), (0.045, 0.05), (0.045, 0.04)], seg=9)
            else:
                box(m, x - 0.028, x + 0.028, 1.36, 1.52, 0.030, 0.040)
    with qui(4.30, S0 - 0.32, 176):                                    # le cassette delle consegne, pronte per i bar
        for k in range(4):
            z = PAV + 0.17 * k
            if k == 3:
                for i in range(5):
                    for j in range(3):
                        dolce(-0.22 + 0.11 * i, -0.13 + 0.13 * j, z - 0.055, "crosta", 0.042, 0.053, 0.040, 6)
                continue
            c = T(("verde", "arancio", "verde")[k])
            box(c, -0.31, 0.31, z, z + 0.02, -0.21, 0.21)
            for u in ((-0.31, 0.31, -0.21, -0.19), (-0.31, 0.31, 0.19, 0.21), (-0.31, -0.29, -0.21, 0.21), (0.29, 0.31, -0.21, 0.21)):
                box(c, u[0], u[1], z, z + 0.15, u[2], u[3])
        box(T("carta"), -0.285, 0.285, PAV + 0.44, PAV + 0.455, -0.185, 0.185)


def ordinazioni():
    """carrello d'acciaio con quello che deve partire: pacchi incartati, una torta, un vassoio di fruttoni."""
    x0, x1, d0, d1 = CX0, CX1, CD0, CD1
    for x in (x0 + 0.02, x1 - 0.02):
        for q in (d0 + 0.02, d1 - 0.02):
            box(L("acciaio"), x - 0.014, x + 0.014, PAV + 0.10, PAV + 0.86, q - 0.014, q + 0.014)
            lathe(T("nero"), x, q, PAV, [(0.0, 0.030), (0.03, 0.046), (0.08, 0.046), (0.10, 0.020)], seg=8)
    for z in (PAV + 0.30, PAV + 0.80):
        box(L("acciaio"), x0, x1, z - 0.015, z, d0, d1)
    tube(L("cromo"), (x1 + 0.04, PAV + 0.90, d0 + 0.04), (x1 + 0.04, PAV + 0.90, d1 - 0.04), 0.013, seg=7)
    for q in (d0 + 0.04, d1 - 0.04):
        tube(L("cromo"), (x1 - 0.02, PAV + 0.84, q), (x1 + 0.04, PAV + 0.90, q), 0.010, seg=5)
    z = PAV + 0.80
    torta(x0 + 0.24, d0 + 0.27, z, 0.15, "bianco", "bianco", "rosso", 0.09)
    for i, (x, q, zz, w, p, h, g, n) in enumerate(((0.62, 0.17, 0, 0.30, 0.22, 0.12, 4, "rosso"), (0.63, 0.42, 0, 0.28, 0.20, 0.10, -5, "verde"), (0.62, 0.19, 0.125, 0.24, 0.18, 0.09, 12, "blu"))):
        scatola(x0 + x, d0 + q, z + zz, w, p, h, g, n)
    z = PAV + 0.30
    box(oro, x0 + 0.06, x1 - 0.06, z, z + 0.012, d0 + 0.05, d1 - 0.05)
    for i in range(6):
        for j in range(3):
            dolce(x0 + 0.14 + 0.118 * i, d0 + 0.13 + 0.145 * j, z + 0.012, "cioccolato", 0.042, 0.055)


CX0, CX1, CD0, CD1 = 3.05, 3.87, -6.92, -6.36                          # il carrello delle ordinazioni


def tavolo():
    z = TZ
    for x in (TX0 + 0.10, (TX0 + TX1) / 2, TX1 - 0.10):
        for q in (TD0 + 0.09, TD1 - 0.09):
            box(T("legno"), x - 0.045, x + 0.045, PAV, z - 0.05, q - 0.045, q + 0.045)
    box(T("legno"), TX0 + 0.05, TX1 - 0.05, z - 0.20, z - 0.05, TD0 + 0.04, TD1 - 0.04)
    box(T("legno"), TX0 + 0.08, TX1 - 0.08, PAV + 0.18, PAV + 0.21, TD0 + 0.08, TD1 - 0.08)
    box(T("marmo"), TX0, TX1, z - 0.05, z, TD0, TD1)
    for i in range(4):
        x = TX0 + 0.50 + 0.86 * i
        for s, q in ((1, TD1 - 0.04), (-1, TD0 + 0.04)):
            with qui(x, q, 0 if s > 0 else 180):
                box(T("legno_scuro"), -0.30, 0.30, z - 0.185, z - 0.065, 0.0, 0.012)
                ball(oro, 0.0, z - 0.125, 0.020, 0.014, 6)
    for i, (x, c, h) in enumerate(((-2.8, "bianco", 0.22), (-2.3, "acciaio", 0.28), (-1.7, "bianco", 0.20), (-0.4, "acciaio", 0.24))):      # pentole sul ripiano
        lathe(L(c) if c == "acciaio" else T(c), x, -6.05, PAV + 0.21, [(0.0, 0.17), (h, 0.19), (h, 0.17), (0.04, 0.15)], seg=14)
    r = interni.caso(9)
    # a sinistra la pasta: farina, sfoglia tirata col mattarello, formine
    lathe(T("bianco"), -3.02, -6.12, z, [(0.0, 0.16), (0.025, 0.12), (0.055, 0.05), (0.065, 0.01)], seg=12)
    v = [(-2.44 + 0.38 * math.cos(a) * (1 + 0.05 * math.sin(3 * a)), -6.05 + 0.25 * math.sin(a) * (1 + 0.06 * math.cos(4 * a))) for a in [2 * math.pi * i / 20 for i in range(20)]]
    n = len(v)
    kit.add(T("crema"), [kit.P(x, z + 0.012, d) for x, d in v] + [kit.P(x, z, d) for x, d in v], [list(range(n))[::-1], list(range(n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
            + [[n + i, n + (i + 1) % n, (i + 1) % n, i] for i in range(n)])
    with qui(-2.42, -5.93, 14):
        tube(T("legno_chiaro"), (-0.24, z + 0.046, 0), (0.24, z + 0.046, 0), 0.034, seg=10)
        for s in (-1, 1):
            tube(T("legno"), (s * 0.24, z + 0.046, 0), (s * 0.34, z + 0.046, 0), 0.015, 0.018, 7)
    for i in range(5):
        for j in range(3):
            x, d = -1.88 + 0.115 * i, -6.22 + 0.150 * j
            dolce(x, d, z, "ferro", 0.046, 0.062, 0.026, 8, ((0.0, 0.76), (1.0, 1.0)))
            dolce(x, d, z + 0.020, "crema" if (i + j) % 4 else "panna", 0.040, 0.055, 0.012, 8, ((0.0, 0.96), (1.0, 0.7)))
    lathe(L("acciaio"), -1.10, -6.18, z, [(0.0, 0.09), (0.05, 0.15), (0.13, 0.175), (0.13, 0.16), (0.06, 0.14)], seg=16)      # la crema, col cucchiaio
    lathe(T("giallo"), -1.10, -6.18, z + 0.085, [(0.0, 0.155), (0.018, 0.09), (0.028, 0.01)], seg=14)
    tube(T("legno"), (-1.08, z + 0.09, -6.16), (-0.93, z + 0.30, -6.03), 0.009, seg=6)
    with qui(-1.12, -5.84, 70):                                        # sacca per la crema
        tube(T("panna"), (0.0, z + 0.045, -0.12), (0.0, z + 0.022, 0.12), 0.050, 0.014, 9)
        tube(L("cromo"), (0.0, z + 0.022, 0.12), (0.0, z + 0.016, 0.17), 0.013, 0.006, 7)
    # a destra le bionde: il vassoio aperto, con le stecche sotto la carta, e quelli già pronti
    def vassoio(x, d, gradi, stecche, coperto, q=z):
        with qui(x, d, gradi):
            box(T("legno_chiaro"), -0.33, 0.33, q, q + 0.012, -0.22, 0.22)
            for u in ((-0.33, 0.33, -0.22, -0.205), (-0.33, 0.33, 0.205, 0.22), (-0.33, -0.315, -0.22, 0.22), (0.315, 0.33, -0.22, 0.22)):
                box(T("legno_chiaro"), u[0], u[1], q, q + 0.060, u[2], u[3])
            for i in range(stecche):
                a, b = -0.155 + 0.31 * (i % 2), -0.145 + 0.097 * (i // 2)
                box(T("carta"), a - 0.145, a + 0.145, q + 0.012, q + 0.056, b - 0.044, b + 0.044)
                distesa("past_figure", "stecca", a, q + 0.057, b, 0.29, 0.088)
            if coperto:
                a0 = -0.315 + 0.63 * (1 - coperto)
                box(T("bianco"), a0, 0.315, q + 0.060, q + 0.064, -0.205, 0.205)
                k = 0
                while a0 + 0.06 + 0.104 * k < 0.29:
                    for j in range(3):
                        dolce(a0 + 0.055 + 0.104 * k, -0.13 + 0.13 * j, q + 0.064, "crosta", 0.043, 0.055, 0.040, 10, TONDO)
                    k += 1
    vassoio(-0.48, -6.12, 4, 8, 0.42)
    vassoio(0.05, -6.05, 88, 4, 1.0)
    with qui(-0.52, -5.78, -14):                                       # una stecca aperta, coi pacchetti fuori
        box(T("carta"), -0.145, 0.145, z, z + 0.044, -0.044, 0.044)
        distesa("past_figure", "stecca", 0, z + 0.045, 0, 0.29, 0.088)
    for x, d, g in ((-0.26, -5.76, 20), (-0.20, -5.72, -35)):
        with qui(x, d, g):
            box(T("bianco"), -0.028, 0.028, z, z + 0.022, -0.043, 0.015)
            box(T("rosso"), -0.028, 0.028, z, z + 0.022, 0.015, 0.043)

    # i cartoni contro il muro di sinistra: fuori c'è scritto mandorle
    for i, (x, d, zz, g) in enumerate(((-5.30, -7.10, 0, 3), (-5.28, -6.44, 0, -4), (-5.31, -5.78, 0, 2), (-5.30, -6.78, 1, 5), (-5.29, -6.12, 1, -3), (-5.30, -6.50, 2, 8))):
        with qui(x, d, 90 + g):
            q = PAV + 0.40 * zz
            aperto = i == 5
            if not aperto:
                box(T("cuoio"), -0.29, 0.29, q, q + 0.395, -0.28, 0.27)
                box(T("crosta"), -0.288, 0.288, q + 0.002, q + 0.397, -0.278, 0.268)
            else:
                for u in ((-0.29, 0.29, -0.28, -0.27), (-0.29, 0.29, 0.26, 0.27), (-0.29, -0.28, -0.28, 0.27), (0.28, 0.29, -0.28, 0.27)):
                    box(T("crosta"), u[0], u[1], q, q + 0.36, u[2], u[3])
                for s in (-1, 1):                                      # le falde del coperchio
                    wedge(T("crosta"), -0.29, 0.29, [(s * 0.27, q + 0.35), (s * 0.28, q + 0.36), (s * 0.40, q + 0.27), (s * 0.39, q + 0.26)])
                for k in range(3):
                    for j in range(2):
                        distesa("past_figure", "stecca", -0.14 + 0.28 * j, q + 0.30 + 0.004 * ((k + j) % 2), -0.16 + 0.16 * k, 0.27, 0.15, 0)
                box(T("carta"), -0.28, 0.28, q + 0.02, q + 0.298, -0.27, 0.26)
            figura("past_figure", "scatolone", -0.285, 0.285, q + 0.01, q + (0.35 if aperto else 0.39), 0.2715)


# ---- collisioni -----------------------------------------------------------------------------------------------------------------------
def urti():
    b = lambda *q: box(MU, *q)
    for s in (-1, 1):
        q = lambda a, c: sorted((s * a, s * c))
        b(*q(PT, W + 0.05), -0.3, FZ0, FI, 0.06)
        b(*q(PT, W + 0.05), FZ0, SOF, FI, 0.02)
        b(*q(XI, W), -0.3, SOF, -D, FI)
        b(*q(PT - 0.10, PT + 0.02), PAV, 2.24, FI - 0.86, FI)          # le ante aperte
        b(*q(2.13, 5.10), PAV, 1.13, FI - 0.61, FI)                    # pedane delle vetrine
        b(*q(W, W - 0.25), H, H + 0.85, -D, 0.0)
    b(-PT, PT, PZ, SOF, FI, 0.0)
    b(-W, W, -0.3, SOF, -D, DI)
    b(-W, W, SOF, H, -D, 0.0)
    b(-W, W, H, H + 0.85, -0.25, 0.0)
    b(-W, W, H, H + 0.85, -D, -D + 0.25)
    b(-1.7, 1.7, 4.25, 4.42, 0.0, 1.0)
    b(-1.7, 1.7, 4.42, 5.35, 0.92, 1.0)
    b(-XI, XI, -0.3, PAV, DI, FI)
    b(-1.25, 1.25, -0.3, PAV, FI, 0.16)
    b(-XI, VX - VW, PAV, SOF, S0, S1)
    b(VX + VW, XI, PAV, SOF, S0, S1)
    b(VX - VW, VX + VW, VZ, SOF, S0, S1)
    b(-XI, XI, 3.45, SOF, DI, FI)
    b(-XI, BX1 + 0.03, PAV, BZ, BD0, BD1 + 0.02)                       # banco, scaffale, frigo delle torte, tavolino
    b(G0, G1, BZ, GZ + 0.03, BD0, BD1 - 0.10)
    b(-5.42, 1.74, PAV, 2.6, S1, S1 + 0.36)
    b(4.32, 5.48, PAV, 2.14, S1, S1 + 0.66)
    b(4.05, 4.65, PAV, PAV + 0.74, -2.65, -2.05)
    b(-5.50, -5.10, PAV, PAV + 0.7, FI - 0.75, FI)
    b(-XI, -3.75, PAV, SL, DI, DI + 1.08)                              # laboratorio
    b(-3.75, -2.02, PAV, PAV + 1.9, DI, DI + 0.98)
    b(-1.70, -1.06, PAV, PAV + 1.8, DI, DI + 0.86)
    b(0.46, 1.74, PAV, PAV + 2.02, DI, DI + 0.78)
    b(2.00, 3.64, PAV, PAV + 1.95, DI, DI + 0.44)
    b(3.80, 5.50, PAV, PAV + 0.60, DI, DI + 0.66)
    b(5.04, XI, PAV, PAV + 0.90, -7.62, -6.38)
    b(4.68, 5.45, PAV, PAV + 1.36, -5.62, -4.95)
    b(3.97, 4.63, PAV, PAV + 0.55, S0 - 0.54, S0)
    b(TX0, TX1, PAV, TZ, TD0, TD1)
    b(CX0, CX1 + 0.05, PAV, PAV + 0.95, CD0, CD1)
    b(-XI, -5.00, PAV, PAV + 0.80, -7.42, -5.46)
    for x in (-1.75, 1.75):                                            # i vasi fuori
        b(x - 0.22, x + 0.22, 0.0, 0.6, 0.33, 0.77)


def ottagoni(n=256, lato=4, seme=9):
    """marmette ottagone chiare da 30 cm, col tozzetto verde fra una e l'altra."""
    np = interni.np
    rng = np.random.default_rng(seme)
    k = n // lato
    y, x = np.mgrid[0:n, 0:n]
    a, b = np.abs((x % k + 0.5) / k * 2 - 1), np.abs((y % k + 0.5) / k * 2 - 1)
    t = np.ones((n, n, 3)) * np.array((0.82, 0.79, 0.71))
    t *= (1 + np.kron(rng.uniform(-0.05, 0.03, (lato, lato)), np.ones((k, k))))[..., None]
    t[a + b > 1.50] = (0.14, 0.27, 0.21)
    t[(np.abs(a + b - 1.50) < 0.030) | ((np.maximum(a, b) > 0.975) & (a + b < 1.5))] = (0.55, 0.52, 0.46)
    g = rng.random((n, n))
    t[g < 0.05] *= 0.84
    return t * (1 + rng.normal(0, 0.012, (n, n, 1)))


def mattonelle(n=128, lato=4, seme=7):
    """rivestimento bianco lucido da 15 cm."""
    np = interni.np
    rng = np.random.default_rng(seme)
    k = n // lato
    y, x = np.mgrid[0:n, 0:n]
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[PI])
    t *= (1 + np.kron(rng.uniform(-0.028, 0.018, (lato, lato)), np.ones((k, k))))[..., None]
    t[(x % k == 1) | (y % k == k - 2)] *= 1.07
    t[(x % k == 0) | (y % k == 0)] *= 0.72
    return t


def texture():
    im = {PV: interni.immagine(PV, ottagoni()), PI: interni.immagine(PI, mattonelle()), PL: interni.immagine(PL, interni.scacchi((0.62, 0.41, 0.29), (0.57, 0.37, 0.26), seme=8))}
    im.update(scultura.pietre_texture("past_", 91, {MU: ("rumore", 256, 0.045, 0.0), SO: ("rumore", 256, 0.035, 0.0)}))
    return im


def arredi_fuori():
    lampada = kit.prop("street_lamp_02", 250)
    pianta = kit.prop("potted_plant_02", 400)
    for s in (-1, 1):
        kit.place(lampada, s * 4.95, -0.5 - 0.1 - 0.4, 4.6)
        kit.place(pianta, s * 1.75, -1.05, scale=1.6)


def peso():
    return sum(len(f) - 2 for _, facce in kit.parts.values() for f in facce)


def main():
    kit.start()
    kit.set_origin(0, -0.5)                                            # la facciata sta 0,5 m davanti al punto del luogo: nei dati di `interno` z = -d - 0,5
    sol = scultura.collisioni_inizio()
    sol(False)
    interni.fogli(ID, "past_foto", "past_figure")
    casa.facciata("intonaco_panna", "tenda_verde", "PASTICCERIA DE PAOLIS", MU)
    for f in (negozio, vetrine, banco, scaffale, frigo_torte, tavolino, laboratorio, forni, attrezzi, ordinazioni, tavolo):
        prima = peso()
        f()
        print(f"  {f.__name__}: {peso() - prima}")
    solo_urto(urti)
    ob = interni.costruisci(ID, texture())
    ob["lod1_min"] = 0.12
    ob["lod1_dentro"] = f"{-XI - 0.1},{XI + 0.1},{DI - 0.1},{FI + 0.1},0.34"
    ob["lod1_fermi"] = ",".join((MU, SO, PV, PI, PL, "intonaco_panna"))
    if "bozza" not in sys.argv:
        occhi = [(x, d, z) for x in (-4.9, -3.6, -2.2, -0.8, 0.9, 2.3, 3.5, 5.2) for d in (-1.5, -3.4) for z in (1.1, 1.8, 2.5)]
        occhi += [(x, d, z) for x in (-4.3, -3.0, -1.4, 0.2, 1.2, 2.6, 4.0) for d in (-5.1, -7.1) for z in (1.1, 1.8, 2.6)] + [(0.0, -0.8, 1.7), (4.0, -3.4, 1.7), (2.7, -4.4, 1.7)]
        occhi = [(x, -d - 0.5, z) for x, d, z in occhi]
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, occhi=occhi))
    scultura.collisioni_fine(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli")
    arredi_fuori()
    kit.save()


if __name__ == "__main__":
    main()
