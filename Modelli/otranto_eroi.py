"""
Monumento agli Eroi e ai Martiri di Otranto (Antonio Bortone, 1922), in Largo Porta Alfonsina sul lungomare: gradoni quadrati, dado con festone di
bronzo, piedistallo rastremato con una fascia di rilievi e in cima il "Sacrificio", figura di donna coronata che stringe la croce e la bandiera.

    blender -b Modelli/otranto_eroi.blend --python Modelli/otranto_eroi.py [-- bozza] [-- pietra]
    blender -b Modelli/otranto_eroi.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto risolte insieme (Tools/sorgenti/otranto_eroi/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate: x dall'asse (destra di chi guarda la dedica), z da terra, d verso chi guarda dal centro, in metri veri.
La statua è ricalcata sulla foto b: A, B, C leggono i pixel di tre ingrandimenti e vogliono solo quanto il punto sta davanti all'asse della figura.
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
from kit import box, tube  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, alleggerisci, catena, curva, dipingi, filo, foglia, gira, ingombro, patina, testa  # noqa: E402

ID = "otranto_eroi"
PI, PV, GR, FU, LE, BR, BC, BF, BP = "otr_pietra", "otr_pietra_verde", "otr_gradini", "otr_fughe", "otr_lettere", "otr_bronzo", "otr_bronzo_intero", "otr_bronzo_fondo", "otr_foglie"
kit.FLAT_SHEETS += (BP,)
kit.COLORS.update({PI: (0.795, 0.722, 0.605), PV: (0.765, 0.712, 0.595), GR: (0.690, 0.632, 0.545), FU: (0.330, 0.285, 0.225), LE: (0.130, 0.130, 0.115),
                   BR: (0.280, 0.284, 0.232), BC: (0.280, 0.284, 0.232), BF: (0.160, 0.172, 0.132), BP: (0.215, 0.232, 0.176)})
kit.TILE.update({PI: 2.6, PV: 1.8, GR: 2.4, FU: 0.8, LE: 0.8, BR: 2.4, BC: 2.4, BF: 1.8, BP: 1.4})
S, SX = scultura.scolpisci, (-1, 1)
_B, _G = Ricalco(ID, "b"), Ricalco(ID, "g")
_TH = math.atan2(_B.cam[4], _B.cam[6])
VERSO = np.array((math.sin(_TH), 0.0, math.cos(_TH)))                  # dall'asse verso la macchina fotografica
LATO = np.array((math.cos(_TH), 0.0, -math.sin(_TH)))                  # verso la destra della foto
ASSE = lambda py: float(np.interp(py, (180, 400, 700, 1220), (-0.17, -0.10, 0.0, 0.04)))            # la figura si inarca: la testa sta più indietro dei piedi


def T(px, py, s=0.0):
    """punto (x, z, d) che nella foto b sta in (px, py), `s` metri davanti all'asse della figura."""
    a, b = _B.punto(px, py, 0.0), _B.punto(px, py, 1.0)
    d = (ASSE(py) + s - VERSO[0] * a[0]) / (VERSO[0] * (b[0] - a[0]) + VERSO[2])
    return _B.punto(px, py, d)


PA = lambda u, v: (150 + u / 2, 480 + v / 2)                           # i tre ingrandimenti: veste, piedi, busto
PB = lambda u, v: (40 + u / 1.5, 900 + (v - 1010) / 1.5)
PC = lambda u, v: (190 + (u - 1100) / 1.8367, 20 + v / 1.8367)
A, B, C = (lambda u, v, s=0.0: T(*PA(u, v), s)), (lambda u, v, s=0.0: T(*PB(u, v), s)), (lambda u, v, s=0.0: T(*PC(u, v), s))


def lati(f, quali=(0, 1, 2, 3)):
    """la stessa cosa sui lati: 0 = fronte (mare), 1 = destra di chi guarda, 2 = retro, 3 = sinistra."""
    for k in quali:
        c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        kit.frame[:] = [0.0, 0.0, c, s, s, -c]
        f(k)
    kit.set_origin()


def pila(mat, livelli):
    """solido quadrato fatto di livelli (z, mezzo lato)."""
    v = [kit.P(x * a, z, d * a) for z, a in livelli for x, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(livelli)
    kit.add(mat, v, [[4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k] for i in range(n - 1) for k in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]])


def piastra(mat, x0, x1, z0, z1, d):
    kit.add(mat, [kit.P(x, z, d) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [[0, 1, 2, 3]])


def goccia(mat, x, z, d, rx, rz, rd, n=6):
    """bottone a cupola: ovolo, borchia, frutto visto da lontano."""
    v = [kit.P(x + rx * k * math.cos(2 * math.pi * i / n + .3), z + rz * k * math.sin(2 * math.pi * i / n + .3), d + rd * h) for k, h in ((1, 0), (.72, .72)) for i in range(n)] + [kit.P(x, z, d + rd)]
    kit.add(mat, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)])


# ---- pietra --------------------------------------------------------------------------------------------------------------
def pietra(sol):
    sol(True)
    for a, z0, z1 in ((3.25, -0.45, 0.24), (2.63, 0.20, 0.40), (1.93, 0.36, 0.87)):                 # il primo gradone scende sotto terra: la piazza pende di pochi centimetri
        pila(GR, [(z0, a), (z1 - .014, a), (z1, a - .014)])
    ingombro(-1.58, 1.58, 0.85, 1.06, -1.58, 1.58)
    ingombro(-1.31, 1.31, 1.04, 1.59, -1.31, 1.31)
    ingombro(-0.95, 0.95, 1.57, 2.24, -0.95, 0.95)
    ingombro(-0.70, 0.70, 2.22, 5.76, -0.70, 0.70)
    sol(False)
    rng = random.Random(1922)

    def fughe(k):
        for a, z0, z1, n in ((3.25, -0.1, .226, 6), (2.63, .24, .386, 4), (1.93, .40, .856, 4)):
            for i in range(1, n):
                x = -a + 2 * a * (i + rng.uniform(-.28, .28)) / n
                piastra(FU, x - .006, x + .006, z0, z1, a + .003)
        for z0, z1, a, xs in ((1.28, 1.575, 1.31, (-.02,)), (.915, 1.05, 1.58, (.05,)), (1.605, 1.735, .955, (-.73, .57)), (2.11, 2.20, .990, (-.56, .53))):
            for x in xs:
                x += (rng.uniform(-.25, .25) if k else 0)
                piastra(FU, x - .005, x + .005, z0, z1, a + .003)
    lati(fughe)
    pila(GR, [(0.86, 1.545), (0.905, 1.545), (0.910, 1.570), (0.920, 1.580), (1.045, 1.580), (1.060, 1.566)])
    pila(GR, [(1.05, 1.400), (1.090, 1.400), (1.095, 1.430), (1.105, 1.440), (1.195, 1.440), (1.210, 1.428)])
    pila(GR, [(1.20, 1.285), (1.250, 1.285), (1.262, 1.312), (1.275, 1.312), (1.578, 1.312), (1.592, 1.298)])
    # dado col festone, cornice e piede a modanature (profilo letto spigolo per spigolo sulla foto g)
    pila(PI, [(1.58, .955), (1.738, .955), (1.748, .945), (1.772, .920), (1.792, .910), (2.022, .910), (2.030, .925), (2.052, .932), (2.062, .955), (2.092, .972), (2.100, .990), (2.196, .996),
              (2.204, .984), (2.216, .984), (2.226, .950), (2.262, .840), (2.272, .828), (2.352, .815), (2.362, .800), (2.378, .800), (2.392, .818), (2.420, .822), (2.440, .808), (2.448, .786),
              (2.476, .772), (2.490, .764)])
    pila(PV, [(2.488, .762), (2.572, .752)])
    pila(BF, [(2.565, .728), (2.570, .735), (3.226, .735), (3.232, .727)])
    pila(PI, [(3.228, .672), (3.248, .668), (3.262, .640), (3.300, .618), (3.345, .612), (3.352, .604), (3.520, .600), (3.530, .592), (4.752, .5545)])
    pila(PI, [(4.745, .548), (4.760, .580), (4.766, .586), (4.934, .586), (4.942, .578), (4.946, .560), (5.036, .560), (5.044, .584), (5.060, .588), (5.066, .600), (5.105, .634), (5.112, .640),
              (5.176, .656), (5.184, .672), (5.204, .672), (5.214, .660), (5.218, .570)])
    pila(PV, [(5.215, .566), (5.331, .566), (5.345, .556), (5.515, .496), (5.520, .487), (5.592, .487)])
    pila(BR, [(5.588, .474), (5.750, .470), (5.760, .462)])
    lati(minuti)
    lati(greca, (0,))                                                  # sul lato destro la fascia è liscia; dietro e a sinistra nessuna foto
    lati(rotolo)
    G = lambda u, v, d: _G.punto(460 + u / 4, 440 + v / 4, d)
    for riga, u0, u1, v in (("AGLI EROI E AI MARTIRI", 428, 742, 638), ("OTRANTINI", 512, 656, 684), ("DEL MCDLXXX", 487, 678, 730), ("L'ITALIA", 525, 638, 775), ("RICONOSCENTE", 485, 679, 820), ("MCMXXII", 525, 633, 866)):
        d = .5545 + (4.752 - G(u0, v, .57)[1]) * .0307 + .006
        a, b = G(u0, v, d), G(u1, v, d)
        c = (a[0] + b[0]) / 2 + .012                                   # la foto è di sbieco: la scritta vera è in asse
        for e, h in ((-.0035, 0), (.0035, .0004)):                      # due passate accostate: le lettere vere sono grosse
            kit.inscription(riga, c - (b[0] - a[0]) / 2 + e, c + (b[0] - a[0]) / 2 + e, a[1], .062, d + h, LE, 2)


def minuti(k):
    """dentelli e ovoli della cornice alta."""
    for i in range(20):
        x = -.563 + 1.126 * (i + .5) / 20
        box(PI, x - .017, x + .017, 4.968, 5.040, .555, .582)
    for i in range(27):
        x = -.645 + 1.29 * (i + .5) / 27
        goccia(PI, x, 5.146, .640, .0185, .034, .024)


def greca(k):
    """fascia a meandri coi quadrati."""
    d0, d1, zc, p = .584, .5945, 4.850, 1.150 / 6
    T_ = lambda x0, x1, z0, z1: box(PI, min(x0, x1), max(x0, x1), zc + min(z0, z1), zc + max(z0, z1), d0, d1)
    for z in (-.080, .072):
        T_(-.575, .575, z, z + .008)
    for i in range(6):
        c = -.575 + p * (i + .5)
        for r, s in ((.043, .009), (.017, .017)):                      # quadrato e bottone in mezzo
            if r == s:
                T_(c - r, c + r, -r, r)
                continue
            T_(c - r, c + r, r - s, r), T_(c - r, c + r, -r, -r + s), T_(c - r, c - r + s, -r, r), T_(c + r - s, c + r, -r, r)
        for e in SX:                                                   # uncini che legano un quadrato all'altro
            x = c + e * .064
            T_(x - .0045, x + .0045, -.060 * e, .060 * e), T_(x, x - e * .046, .060 * e, .051 * e), T_(x, x + e * .030, -.060 * e, -.051 * e)
            T_(c + e * .082, c + e * .091, .072 * e, -.032 * e)


def rotolo(k):
    """rotolo di bronzo a volute posato sulla lastra, uno per lato."""
    z, d = 5.392, .552
    for i in range(8):                                                 # bacchetta scanalata
        a = 2 * math.pi * i / 8
        tube(BR, (-.30, z + .024 * math.sin(a), d + .024 * math.cos(a)), (.30, z + .024 * math.sin(a), d + .024 * math.cos(a)), .0125, None, 5)
    for x in (-.30, -.018, .018, .30):
        tube(BR, (x - .007, z, d), (x + .007, z, d), .041, None, 10)
    for s in SX:
        q = [("t", (s * .30, z, d), (s * .375, z + .012, d + .002), .032, .058), ("t", (s * .375, z + .012, d + .002), (s * .445, z + .028, d), .058, .080), ("u", (s * .448, z + .032, d - .01), (.088, .088, .064))]
        for i in range(7):                                             # foglie d'acanto lungo l'imbuto
            a = 2 * math.pi * i / 7
            q += catena([(s * .315, z + .034 * math.sin(a), d + .034 * math.cos(a)), (s * .365, z + .010 + .056 * math.sin(a), d + .056 * math.cos(a)), (s * .400, z + .02 + .078 * math.sin(a), d + .074 * math.cos(a))], .010, .014)
        posa(BR, S(f"rotolo{s}", q, .0085, 420, 1), 0, 0, 0)
        scultura.chiocciola(BR, s * .450, z + .032, .078, d + .020, d + .066, s, 1.6, 0.34)


# ---- bronzi del basamento -----------------------------------------------------------------------------------------------
def festone(k):
    """giro di scudi bombati e foglie sul dado basso: cinque per lato."""
    rng = random.Random(40 + k)
    z, d = 1.892, .912
    for i in range(-2, 3):
        x = .365 * i
        scultura.posa(BR, S("scudo", [("u", (0, 0, 0), (.078, .078, .034)), ("t", (0, 0, 0), (0, 0, .014), .080, .078)], .0075, 150, 1), x, z, d + .022)
    for i in range(6):                                                 # fra uno scudo e l'altro: alloro, quercia, spighe
        a, b = -.912 + (.365 * i - .183 if i else 0), min(.912, -.73 + .365 * i)
        a = max(-.912, -.73 + .365 * (i - 1))
        tube(BP, (a, z, d + .012), (b, z, d + .012), .022, None, 6)
        m, n = (a + b) / 2, 11 if .3 < b - a else 7
        for j in range(n):
            x = a + (b - a) * (j + .5) / n
            e = 1 if x < m else -1
            for s in SX:
                p = (x, z + s * rng.uniform(.004, .020), d + .026)
                foglia(BP, p, (x + e * rng.uniform(.045, .070), z + s * rng.uniform(.038, .066), d + rng.uniform(.020, .045)), .0200, (0, s * .3, 1), .012)
        if i % 2 == 0:
            for j in range(5):
                goccia(BP, m + rng.uniform(-.045, .045), z + rng.uniform(-.026, .026), d + .030, .014, .014, .022)


def bucranio():
    """teschio di bue: fronte larga, muso stretto, corna aperte, orbite scure."""
    q = [("u", (0, .070, .018), (.066, .052, .050)), ("c", (0, .055, .030), (0, -.075, .040), .050, .030), ("c", (0, -.075, .040), (0, -.128, .034), .031, .025), ("u", (0, .100, .020), (.050, .022, .034))]
    for s in SX:
        q += catena([(s * .045, .098, .022), (s * .085, .092, .030), (s * .122, .108, .034), (s * .146, .138, .034)], .019, .006)
        q += [("u", (s * .062, .066, .010), (.026, .016, .018)), ("c", (s * .036, .022, .056), (s * .020, -.080, .062), .013, .010), ("u", (s * .042, .052, .046), (.020, .017, .014))]
        q += [("u", (s * .014, -.132, .044), (.011, .016, .010))]
    return S("bucranio", q, .0050, 900, 1)


def buoi(k):
    """fronte (e retro, stimato uguale): due bucrani con un festone di frutta che pende in mezzo."""
    d, rng = .735, random.Random(7 + k)
    for s in SX:
        posa(BR, bucranio(), s * .490, 2.945, d, 1.24)
        for j in range(17):                                            # grappolo che scende di fuori
            t = j / 16
            r = .040 * math.sin(math.pi * min(1, .25 + t * .85))
            goccia(BR, s * (.632 - .015 * t) + rng.uniform(-r, r), 2.985 - .29 * t + rng.uniform(-.01, .01), d + rng.uniform(.006, .022), .0195, .0195, .030)
        for j in range(5):
            x, z = s * (.632 - .003 * j) + rng.uniform(-.02, .02), 2.98 - .065 * j
            foglia(BR, (x, z, d + .012), (x + rng.uniform(-.05, .05), z - .06, d + .022), .016, (0, 0, 1), .010)
    for j in range(64):
        t = (j + .5) / 64
        x, z = -.400 + .80 * t, 2.975 - .275 * math.sin(math.pi * t) ** .72
        r = .022 + .030 * math.sin(math.pi * t)
        goccia(BR, x + rng.uniform(-r, r) * .6, z + rng.uniform(-r, r), d + .004 + .030 * rng.random() * math.sin(math.pi * t), .021, .021, .034)
    for j in range(26):
        t = (j + .5) / 26
        x, z, e = -.400 + .80 * t, 2.975 - .275 * math.sin(math.pi * t) ** .72, 1 if j % 2 else -1
        foglia(BR, (x, z, d + .018), (x + rng.uniform(-.03, .03), z + e * rng.uniform(.055, .080), d + .014), .017, (0, 0, 1), .010)
    q = []                                                             # nastri che svolazzano sopra il festone
    for s in SX:
        q += filo(curva([(s * .275, 3.085, .004), (s * .235, 3.050, .012), (s * .175, 3.090, .012), (s * .115, 3.055, .012), (s * .050, 3.080, .004)], .02), .0095, .0060)
        q += filo(curva([(s * .175, 3.090, .010), (s * .150, 3.030, .012), (s * .100, 3.005, .004)], .02), .0085, .0050)
    posa(BR, S("nastri", q, .0062, 500, 1), 0, 0, d)


def _uomo(x, z, alto, braccia, passo=.12, veste=False, capo="elmo", d=.018, piega=0.0):
    """figura in piedi a bassorilievo, alta `alto`, coi piedi in (x, z). braccia = [(gomito, mano)] in metri su un uomo di 1,75, dall'asse dei piedi; piega = busto in avanti."""
    k = alto / 1.75
    P = lambda a, h, e=0.0: (x + (a + piega * max(0, h - .9)) * k, z + h * k, d + e * k)
    q = [("u", P(0, 1.60, .04), (.100 * k, .135 * k, .10 * k)), ("c", P(0, 1.30), P(0, 1.0), .185 * k, .150 * k)]
    if capo == "elmo":
        q += [("u", P(0, 1.68, .04), (.125 * k, .110 * k, .12 * k)), ("c", P(0, 1.72, .04), P(0, 1.86, .03), .055 * k, .012 * k)]
    elif capo == "turbante":
        q += [("u", P(0, 1.72, .04), (.165 * k, .105 * k, .13 * k))]
    if veste:
        q += [("t", P(0, 1.05), P(passo * .5, .02), .16 * k, .27 * k)] + [("c", P(a * .5, .95, .13), P(passo * .5 + a, .05, .18), .030 * k, .050 * k) for a in (-.16, -.05, .07, .18)]
    else:
        q += [("t", P(0, 1.05), P(0, .72), .16 * k, .20 * k)]
        for e in SX:
            q += [("c", P(e * .09, .86), P(e * (.10 + passo * .7), .48, .06), .105 * k, .075 * k), ("c", P(e * (.10 + passo * .7), .48, .06), P(e * (.10 + passo), .06), .075 * k, .050 * k), ("c", P(e * (.10 + passo), .04, .03), P(e * (.10 + passo) + .12, .03, .03), .045 * k, .035 * k)]
    for e, (g, m) in zip(SX, braccia):
        q += [("c", P(e * .20, 1.38, .03), P(*g, .10), .070 * k, .055 * k), ("c", P(*g, .10), P(*m, .12), .054 * k, .042 * k)]
    return q


def martiri(k):
    """lato destro (ovest): poche figure piccole e distanziate su fondo liscio; la foto le mostra solo in controluce."""
    q = _uomo(-.60, 2.63, .43, (((-.34, 1.10), (-.16, .92)), ((.34, 1.12), (.14, .95))), .02, True, "")
    q += _uomo(-.47, 2.64, .42, (((-.36, 1.15), (-.42, .85)), ((.36, 1.55), (.30, 1.90))), .10, False, "", piega=-.10)
    q += _uomo(-.26, 2.63, .43, (((-.38, 1.20), (-.55, 1.42)), ((.34, 1.08), (.26, .78))), .16, True, "turbante", piega=-.12)
    q += _uomo(.52, 2.63, .45, (((-.38, 1.50), (-.44, 1.88)), ((.36, 1.12), (.52, .95))), .14, False, "turbante", piega=-.12) + [("c", (.41, 3.10, .036), (.60, 3.17, .030), .007, .004)]
    q += [("c", (-.70, 2.618, -.004), (-.10, 2.616, -.004), .020, .014), ("c", (.36, 2.616, -.004), (.70, 2.618, -.004), .014, .020), ("c", (-.44, 3.02, .02), (-.40, 3.12, .015), .007, .005)]
    posa(BR, S("martiri", q, .0056, 2600, 1), 0, 0, .735)


def battaglia(k):
    """lo sbarco del 1480: cavaliere turco sul cavallo impennato, cavaliere cristiano che gli va incontro, caduti a terra. Letta sulla foto r (pixel)."""
    g, d0 = .62 / 865, .006
    P = lambda x, y, d=.02: ((x - 400) * g, 2.590 + (865 - y) * g, d0 + d)
    c = lambda a, b, r0, r1: ("c", P(*a), P(*b), r0 * g, r1 * g)
    u = lambda x, y, d, rx, rz, rd=None: ("u", P(x, y, d), (rx * g, rz * g, (rd or min(rx, rz)) * g))
    # cavallo
    q = [u(550, 420, .030, 150, 72, 60), u(655, 475, .034, 76, 84, 62), u(425, 350, .036, 86, 78, 62), c((430, 335, .040), (470, 205, .046), 60, 44), c((482, 165, .050), (398, 232, .054), 36, 21), c((475, 145, .05), (486, 126, .05), 10, 4),
         c((385, 375, .046), (262, 352, .060), 36, 21), c((262, 352, .060), (268, 470, .050), 19, 15), c((400, 400, .030), (320, 412, .036), 30, 20), c((320, 412, .036), (300, 500, .030), 17, 13),
         c((655, 520, .040), (678, 592, .044), 46, 24), c((678, 592, .044), (632, 655, .040), 19, 14), c((560, 500, .020), (520, 572, .022), 42, 24), c((520, 572, .022), (530, 640, .020), 18, 13), c((725, 460, .03), (800, 480, .02), 16, 26)]
    # cavaliere turco: turbante, braccio alzato, mantello al vento
    q += [c((605, 245, .048), (590, 140, .050), 52, 46), u(532, 112, .056, 32, 38), u(540, 86, .054, 42, 27), c((600, 125, .056), (642, 75, .056), 28, 22), c((642, 75, .056), (572, 10, .052), 20, 13), c((572, 12, .052), (690, 185, .050), 6, 5),
          c((612, 290, .058), (545, 335, .068), 42, 32), c((545, 335, .068), (505, 455, .062), 29, 21), c((510, 462, .062), (462, 464, .062), 18, 11), c((560, 170, .064), (548, 222, .064), 26, 18)]
    for a in ((620, 165, 800, 235), (628, 190, 800, 262), (640, 215, 790, 290), (650, 245, 770, 330), (655, 275, 740, 380)):
        q += [c((a[0], a[1], .044), (a[2], a[3], .026), 24, 20)]
    # cavaliere con l'elmo
    q += [c((195, 355, .046), (190, 480, .044), 60, 50), u(180, 262, .054, 44, 46), c((190, 235, .060), (208, 285, .058), 24, 22), c((235, 312, .056), (430, 262, .062), 28, 17), c((135, 365, .052), (82, 432, .058), 32, 25), c((82, 432, .058), (86, 512, .058), 21, 16),
          c((70, 520, .064), (282, 350, .072), 7, 4), c((170, 520, .046), (95, 610, .050), 44, 31), c((95, 610, .050), (5, 768, .038), 28, 16), c((232, 530, .046), (302, 520, .058), 40, 33), c((302, 520, .058), (208, 660, .046), 29, 18), c((120, 240, .050), (105, 330, .040), 20, 12)]
    for x in (150, 185, 225):
        q += [c((x, 470, .052), (x - 10, 640, .036), 20, 26)]
    # dietro: secondo cavaliere con la sciabola, uomo di sinistra
    q += [u(248, 195, .032, 25, 29), c((245, 172, .032), (240, 142, .030), 21, 3), c((250, 235, .026), (255, 300, .02), 40, 40), c((215, 215, .034), (205, 112, .034), 20, 12), c((205, 100, .034), (290, 105, .030), 6, 5), c((290, 105, .030), (345, 140, .026), 5, 3), c((348, 165, .034), (318, 250, .036), 27, 15),
          c((365, 190, .02), (390, 260, .02), 34, 40), u(55, 300, .030, 28, 31), c((25, 360, .028), (10, 560, .024), 46, 56)]
    # caduti, scudo e terreno
    q += [c((125, 760, .040), (245, 690, .040), 44, 54), c((250, 690, .044), (340, 690, .046), 46, 34), c((340, 690, .046), (592, 622, .044), 32, 14), u(98, 805, .044, 36, 28), c((180, 765, .052), (292, 830, .050), 27, 16), c((292, 830, .050), (408, 772, .046), 16, 12),
          c((640, 680, .042), (480, 690, .036), 36, 50), u(618, 755, .048, 38, 33), c((560, 695, .052), (480, 755, .050), 25, 18), c((480, 755, .050), (398, 738, .046), 17, 13), c((270, 640, .034), (395, 590, .038), 34, 24), u(722, 742, .050, 69, 62, 22), u(722, 730, .064, 12, 12)]
    q += [u(722 + 46 * math.cos(t), 742 + 41 * math.sin(t), .058, 7, 7) for t in (2 * math.pi * i / 9 for i in range(9))]
    q += [c((-540, 846, -.012), (1340, 846, -.012), 38, 38), c((-540, 806, .000), (0, 815, .012), 22, 30), c((800, 800, .012), (1340, 806, .000), 34, 24)]
    # oltre la foto (stimato): fanti con le lance che accorrono dai due lati, bandiere
    su, giu, para, tiro = ((-.36, 1.55), (-.30, 1.92)), ((-.34, 1.10), (-.42, .80)), ((.38, 1.18), (.62, 1.22)), ((.40, 1.42), (.72, 1.52))
    volta = lambda b: ((-b[0][0], b[0][1]), (-b[1][0], b[1][1]))
    for x, alto, b, passo, veste, capo, pi_, prof in ((-500, .44, (((-.32, 1.12), (-.12, .92)), tiro), .10, False, "elmo", .10, .010), (-410, .47, (su, para), .20, False, "elmo", .16, .022), (-255, .43, (volta(para), volta(giu)), .08, True, "", .02, .010), (-140, .47, (su, tiro), .22, False, "elmo", .20, .024),
                                                      (905, .47, (volta(tiro), volta(su)), .22, False, "turbante", -.18, .024), (1035, .44, (volta(para), volta(giu)), .06, True, "turbante", -.05, .010), (1180, .47, (volta(para), volta(su)), .18, False, "turbante", -.14, .022), (1285, .43, (volta(para), giu), .06, True, "turbante", -.02, .010)):
        q += _uomo(P(x, 815)[0], P(x, 815)[1], alto, b, passo, veste, capo, prof, pi_)
    for x, y, r in ((-330, 540, 62), (-65, 560, 58), (830, 550, 60), (1105, 555, 60)):              # scudi tondi
        q += [("t", P(x, y, .030), P(x, y, .048), r * g, r * g * .9), u(x, y, .050, 16, 16, 12)]
    for x, y, a, b in ((-455, 250, -330, 30), (-560, 300, -470, 60), (1130, 250, 1010, 40), (1290, 260, 1230, 40), (-180, 260, -60, 60), (985, 250, 890, 60)):                              # lance
        l0, l1 = P(x, y, .034), P(a, b, .020)
        tube(BR, (l0[0], l0[1], l0[2] + .735), (l1[0], l1[1], l1[2] + .735), .0042, .0030, 5)
    for x, e in ((-250, 1), (1090, -1)):                               # bandiere sul fondo
        q += [c((x, 70 + 30 * i, .004), (x + e * 150, 95 + 34 * i + 14 * math.sin(i), .006), 17, 14) for i in range(4)]
    posa(BR, S("battaglia", q, .0052, 12000, 1), 0, 0, .735)


# ---- statua --------------------------------------------------------------------------------------------------------------
def giro_veste(righe, onde, n=96, passi=64):
    """solido che passa per i contorni della figura nella foto b: righe (py, px sinistra, px destra, avanti, dietro, s). `onde(t, g)` = pieghe del dietro, che la foto non vede:
    t angolo attorno alla figura (pi/2 = davanti), g da 0 in alto a 1 in basso; rende quanto allargare."""
    R = np.array(righe, float)
    y = np.linspace(R[0, 0], R[-1, 0], passi)
    v = []
    for py in y:
        a, b, av, di, s = (float(np.interp(py, R[:, 0], R[:, k])) for k in range(1, 6))
        L, D = np.array(T(a, py, s)), np.array(T(b, py, s))
        m, e, g = (L + D) / 2, np.linalg.norm(D - L) / 2, (py - y[0]) / (y[-1] - y[0])
        for k in range(n):
            t = 2 * math.pi * k / n
            f = 1 + onde(t, g) * min(1, max(0, .35 - math.sin(t)) * 2)
            q = m + LATO * e * math.cos(t) * f + VERSO * (av if math.sin(t) > 0 else di) * math.sin(t) * f
            v.append((q[0], m[1], q[2]))
    m = len(y)
    f = [[n * i + k, n * i + (k + 1) % n, n * i + n + (k + 1) % n, n * i + n + k] for i in range(m - 1) for k in range(n)] + [list(range(n))[::-1], list(range(n * m - n, n * m))]
    return [("m", v, f)]


def lembo(sx, dx, gonfio=.02, spesso=.030, onde=0.0, passi=26, m=9):
    """panno che pende fra due bordi letti sulla foto (stesso numero di punti 3D dall'alto in basso)."""
    def fitto(pt):
        q = np.array([np.array(p, float) for p in pt])
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        w = np.linspace(0, t[-1], passi)
        return np.c_[[np.interp(w, t, q[:, k]) for k in range(3)]].T
    L, D = fitto(sx), fitto(dx)
    davanti, dietro = [], []
    for i in range(passi):
        for k in range(m):
            t = k / (m - 1)
            p = L[i] + (D[i] - L[i]) * t
            h = gonfio * math.sin(math.pi * t) + onde * math.sin(3 * math.pi * t + .15 * i) * i / passi
            davanti.append(tuple(p + VERSO * h)), dietro.append(tuple(p + VERSO * (h - spesso)))
    n, v = passi * m, davanti + dietro
    f = [[m * i + k, m * i + k + 1, m * i + m + k + 1, m * i + m + k] for i in range(passi - 1) for k in range(m - 1)]
    f += [[n + q for q in r[::-1]] for r in f]
    orlo = list(range(m)) + [m * i + m - 1 for i in range(1, passi)] + [m * (passi - 1) + k for k in range(m - 2, -1, -1)] + [m * i for i in range(passi - 2, 0, -1)]
    f += [[a, b, n + b, n + a][::-1] for a, b in zip(orlo, orlo[1:] + orlo[:1])]
    return [("m", v, f)]


def sacrificio():
    """alta 3,5 m: veste lunga, manto sulle spalle, braccia incrociate sulla croce, testa voltata, bandiera dietro la spalla sinistra."""
    ingombro(-.45, .50, 5.74, 8.45, -.45, .42)
    ingombro(-.18, .32, 8.43, 9.20, -.50, .05)
    u = lambda f, a, b, s, *r: ("u", f(a, b, s), r)
    cc = lambda f, a, b, r0, r1: ("c", f(*a), f(*b), r0, r1)
    # veste e busto
    onde = lambda t, g: (.035 * math.sin(11 * t + 2 * math.sin(3 * t)) + .020 * math.sin(19 * t + 1.7)) * g ** .7
    q = giro_veste([(470, 250, 482, .200, .200, .0), (520, 254, 484, .205, .200, .02), (565, 257, 476, .215, .210, .02), (630, 226, 480, .255, .240, .02), (730, 201, 482, .290, .260, .02), (830, 188, 484, .310, .275, .03), (930, 180, 484, .325, .290, .04),
                    (1010, 165, 482, .340, .300, .06), (1093, 151, 470, .355, .310, .08), (1160, 131, 466, .365, .320, .10), (1225, 108, 464, .375, .330, .13), (1290, 106, 464, .375, .330, .13)], onde)
    q += [u(C, 1395, 800, .00, .300, .250, .190), u(C, 1400, 900, .02, .260, .200, .190), u(C, 1410, 722, -.04, .230, .110, .150), u(C, 1330, 800, .13, .110, .100, .090), u(C, 1470, 815, .13, .110, .100, .090)]
    q += [cc(C, (1440, 720, -.04), (1452, 600, -.06), .108, .092)]     # collo
    # braccio destro (a sinistra nella foto) steso di traverso, sinistro piegato con la mano sulla croce
    q += [cc(C, (1238, 722, .00), (1236, 806, .16), .112, .106), cc(C, (1236, 800, .17), (1420, 838, .30), .100, .088), cc(C, (1420, 838, .30), (1625, 880, .27), .088, .064)]
    q += [cc(C, (1600, 745, -.10), (1706, 985, .06), .115, .098), cc(C, (1706, 985, .08), (1668, 860, .25), .095, .078), cc(C, (1668, 860, .25), (1628, 785, .28), .078, .052)]
    corpo = q
    # manto: dalle spalle scende dietro e sul fianco sinistro della figura
    onde2 = lambda t, g: (.050 * math.sin(9 * t + 1.2 * math.sin(2 * t) + .6 * g) + .022 * math.sin(17 * t + 2.1)) * min(1, .25 + g)
    q = giro_veste([(388, 265, 434, .03, .150, -.16), (402, 241, 472, .05, .215, -.15), (434, 219, 509, .07, .260, -.15), (472, 206, 539, .09, .285, -.15), (520, 210, 556, .10, .290, -.15), (590, 208, 574, .11, .300, -.14), (640, 203, 579, .12, .310, -.13),
                    (730, 191, 596, .13, .320, -.12), (830, 186, 609, .14, .330, -.10), (930, 180, 622, .15, .335, -.09), (1010, 166, 630, .15, .340, -.08), (1073, 158, 622, .15, .340, -.07), (1113, 153, 604, .14, .335, -.06), (1160, 151, 566, .13, .330, -.05),
                    (1200, 149, 546, .13, .325, -.04), (1285, 148, 530, .12, .320, -.04)], onde2)
    for a in ((655, 1010, .10, 682, 1290, .10, 700, 1560, .10, .045), (694, 1010, .06, 716, 1290, .05, 716, 1585, .05, .042), (640, 1120, .13, 655, 1330, .13, 665, 1500, .13, .035)):      # canne del manto accanto alla veste
        q += filo(curva([B(*a[0:3]), B(*a[3:6]), B(*a[6:9])], .05), a[9] * .9, a[9] * 1.15)
    for a in ((760, 540, .06, 752, 800, .05, 770, 1000, .04, .050), (860, 500, -.04, 890, 740, -.06, 925, 960, -.08, .060), (815, 520, .02, 822, 760, .02, 838, 980, .01, .050)):
        q += filo(curva([A(*a[0:3]), A(*a[3:6]), A(*a[6:9])], .05), a[9] * .8, a[9] * 1.1)
    q += lembo([B(770, 1095, .02), B(757, 1200, .01), B(752, 1320, .00), B(760, 1440, -.01), B(768, 1500, -.02)], [B(882, 1072, -.10), B(910, 1190, -.12), B(917, 1272, -.13), B(880, 1355, -.12), B(790, 1440, -.08)], .035, .055)      # risvolto in basso a destra
    q += filo(curva([B(792, 1092, .02), B(835, 1066, .0), B(880, 1082, -.05), B(908, 1180, -.08), B(917, 1272, -.10), B(885, 1350, -.09), B(800, 1428, -.05)], .05), .026, .020)
    for i, x in enumerate((.10, .19, .275, .355)):                     # il manto ricade a canne dietro lo zoccolo
        q += filo(curva([(x + .02, 6.55, -.36), (x + .01, 6.05, -.46), (x, 5.78, -.525), (x - .005, 5.50 + .035 * (i % 2), -.530)], .06), .052, .046)
    q += filo(curva([C(1590, 700, -.05), C(1690, 860, .02), C(1770, 1000, .02), C(1815, 1130, -.02)], .05), .075, .070)
    tutto = S("sacrificio_corpo", corpo + q, 0.0175, 10 ** 6, 3)
    # pieghe lette una per una sugli ingrandimenti: (dove, larga in pixel della foto, alta in metri)
    a_, b_, c_ = (lambda *p: [PA(*x) for x in p]), (lambda *p: [PB(*x) for x in p]), (lambda *p: [PC(*x) for x in p])
    righe = [(a_((228, 185), (165, 400), (112, 700), (84, 1000)), 9, .026), (a_((255, 205), (205, 440), (168, 700), (140, 1000)), 9, .024), (a_((290, 215), (262, 440), (238, 700), (226, 1000)), 12, .030), (a_((322, 330), (308, 560), (296, 800), (286, 1000)), 10, -.030),
             (a_((400, 520), (362, 700), (344, 860), (334, 1000)), 13, .032), (a_((438, 640), (432, 800), (420, 1000)), 10, -.016), (a_((490, 200), (520, 380), (540, 560), (548, 700)), 10, .016), (a_((552, 150), (556, 340), (562, 600)), 8, -.026),
             (a_((590, 520), (596, 700), (588, 900)), 8, .018), (a_((420, 150), (440, 300), (470, 480)), 11, .014), (a_((652, 470), (646, 700), (652, 1000)), 8, .022), (a_((690, 520), (704, 760), (712, 1000)), 8, .024), (a_((735, 520), (740, 760), (746, 1000)), 9, -.045),
             (a_((205, 100), (260, 128), (330, 118)), 7, .014), (a_((470, 130), (520, 128), (560, 150)), 7, -.012), (a_((800, 100), (830, 250), (868, 420)), 9, .022), (a_((760, 120), (800, 240), (850, 380)), 8, -.020),
             (a_((180, 0), (212, 60), (225, 150)), 7, -.022), (a_((160, 60), (122, 300), (92, 560)), 7, -.020), (a_((900, 540), (925, 760), (955, 960)), 8, .018), (a_((840, 560), (856, 780), (880, 940)), 8, -.024)]
    righe += [(b_((404, 1010), (372, 1180), (322, 1330), (268, 1450)), 13, .030), (b_((236, 1010), (212, 1180), (172, 1340), (128, 1470)), 9, .026), (b_((306, 1020), (276, 1200), (226, 1350), (182, 1460)), 11, .026), (b_((350, 1040), (322, 1200), (275, 1340), (225, 1465)), 9, -.024),
              (b_((270, 1020), (244, 1190), (198, 1350), (152, 1465)), 7, -.020), (b_((612, 1080), (616, 1280), (628, 1460)), 7, .020), (b_((585, 1100), (584, 1300), (590, 1460)), 7, -.014), (b_((470, 1240), (440, 1360), (420, 1480)), 12, .012),
              (b_((120, 1498), (250, 1492), (420, 1492), (628, 1468)), 5, .014), (b_((740, 1080), (738, 1300), (736, 1560)), 9, -.050), (b_((850, 1110), (862, 1220), (840, 1330)), 9, -.018), (b_((672, 1040), (700, 1300), (708, 1560)), 5, -.022)]
    righe += [(c_((1205, 720), (1230, 780), (1290, 800)), 7, .014), (c_((1225, 690), (1285, 740), (1370, 770)), 8, .015), (c_((1260, 850), (1330, 868), (1430, 880)), 7, .012), (c_((1300, 780), (1400, 800), (1500, 830)), 7, -.010), (c_((1210, 850), (1262, 876), (1330, 884)), 5, -.014),
              (c_((1290, 700), (1360, 730), (1440, 780)), 6, .016), (c_((1300, 690), (1330, 760), (1350, 800)), 6, -.012), (c_((1690, 860), (1712, 930), (1700, 1010)), 7, .014), (c_((1660, 870), (1672, 950), (1662, 1020)), 6, -.012), (c_((1205, 880), (1215, 960), (1235, 1010)), 7, -.018),
              (c_((1150, 780), (1168, 900), (1150, 1050)), 7, .020), (c_((1180, 760), (1190, 900), (1176, 1060)), 6, -.022), (c_((1790, 960), (1810, 1040), (1822, 1120)), 7, .016)]
    posa(BR, alleggerisci(_B.scolpisci_pieghe(tutto, [(p, l, 1.25 * h) for p, l, h in righe]), 16000), 0, 0, 0)
    panni(cc, u)
    croce()
    mani()
    capo()
    bandiera()


def panni(cc, u):
    """quello che pende davanti: fascia a punta, lembo rimboccato alla cintura, spada nel fodero, piede, treccia e fermagli."""
    q = lembo([A(318, 190, .30), A(345, 330, .33), A(392, 500, .36), A(436, 620, .37), A(484, 760, .385), A(512, 870, .39), A(524, 985, .39)], [A(352, 200, .30), A(388, 330, .33), A(446, 480, .36), A(520, 640, .375), A(592, 755, .385), A(638, 868, .385), A(560, 965, .39)], .014, .030)
    q += lembo([A(572, 100, .24), A(600, 200, .30), A(650, 330, .33), A(700, 440, .34), A(752, 512, .33)], [A(640, 110, .20), A(742, 215, .25), A(822, 330, .24), A(872, 400, .20), A(893, 466, .17)], .040, .040, .016)
    q += filo(curva([A(700, 440, .36), A(742, 505, .36), A(790, 506, .33), A(840, 480, .27), A(893, 462, .20)], .04), .017, .015) + filo(curva([A(575, 105, .27), A(640, 160, .31), A(740, 262, .30), A(830, 380, .25)], .04), .020, .016)
    posa(BR, S("sacrificio_panni", q, .0110, 3400, 1), 0, 0, 0)
    # fodero: canna diritta, bocca con gli anelli, puntale
    a, b = A(642, 300, .385), B(553, 1378, .40)
    p = lambda t: tuple(np.array(a) + (np.array(b) - np.array(a)) * t)
    tube(BC, a, b, .037, .031, 10)
    for t, r in ((.02, .046), (.075, .050), (.115, .048), (.93, .037), (.995, .037)):
        tube(BC, p(t - .008), p(t + .008), r, None, 10)
    q = [cc(A, (600, 350, .40), (655, 360, .41), .022, .020), cc(A, (650, 385, .41), (650, 425, .40), .024, .018), cc(A, (590, 372, .40), (640, 378, .42), .015, .015)]
    a, b = np.array(B(170, 1505, .36)), np.array(B(38, 1530, .52))
    q += [("c", tuple(a), tuple(a + (b - a) * .55), .064, .054), ("c", tuple(a + (b - a) * .5), tuple(b), .053, .033)]
    q += [("u", C(1218 + 13 * k, 668 - 3 * math.sin(k * .8), .06), (.017, .017, .017)) for k in range(5)]
    L = curva([C(*x) for x in ((1388, 634, .10), (1360, 676, .17), (1384, 718, .205), (1428, 756, .225))], .024)              # treccia che scende sul petto
    q += [("u", tuple(np.array(p) + LATO * .017 * (-1) ** i), (.026, .023, .024)) for i, p in enumerate(L)]
    q += filo(curva([C(1300, 692, .13), C(1380, 730, .19), C(1450, 765, .215), C(1520, 775, .20)], .04), .017, .017)
    posa(BR, S("sacrificio_minuti", q, .0085, 2600, 1), 0, 0, 0)


def croce():
    """croce antica a bracci che si allargano, coi capi bifidi, borchie e una gemma in mezzo; le misure vengono dagli otto spigoli visti nelle due foto."""
    c, su, la = np.array((.43, 8.48, -.28)), np.array((.46, 1.01, -.745)), np.array((.42, -.365, -.245))
    su /= np.linalg.norm(su)
    la -= su * (la @ su)
    la /= np.linalg.norm(la)
    n = np.cross(la, su)
    n = n if n @ VERSO > 0 else -n
    P = lambda a, b, h=0.0: kit.P(*(c + la * a + su * b + n * h))
    giro = []
    for (e, f), lungo in (((su, la), .42), ((la, -su), .325), ((-su, -la), .935), ((-la, su), .325)):
        w1 = .105 if lungo < .9 else .120
        giro += [(e, f, .062, -.062), (e, f, lungo, -w1), (e, f, lungo - .035, 0), (e, f, lungo, w1)]
    orlo = [c + e * a + f * b for e, f, a, b in giro]
    m = len(orlo)
    for h0, h1, k in ((-.034, .030, 1.0), (.028, .042, .86)):          # corpo e campo rialzato
        o = [c + (p - c) * 1.0 for p in orlo] if k == 1 else [c + e * (a - (.022 if a > .1 else 0)) + f * b * .78 for e, f, a, b in giro]
        v = [kit.P(*(p + n * h)) for h in (h0, h1) for p in o]
        kc = [kit.P(*(c + n * h)) for h in (h0, h1)]
        f = [[i, (i + 1) % m, m + (i + 1) % m, m + i][::-1] for i in range(m)]
        f += [[2 * m, i, (i + 1) % m] for i in range(m)] + [[2 * m + 1, m + (i + 1) % m, m + i] for i in range(m)]
        kit.add(BC, v + kc, f)
    q = [("u", tuple(c + n * .045), (.048, .048, .040))]
    for e, lungo in ((su, .42), (la, .325), (-la, .325), (-su, .935)):
        q += [("u", tuple(c + e * t + n * .044), (.026, .026, .022)) for t in np.linspace(.13, lungo - .075, 3 if lungo < .9 else 6)]
        f = np.cross(n, e)
        q += [("u", tuple(c + e * (lungo - .045) + f * s * .066 + n * .040), (.019, .019, .016)) for s in SX]
        q += [("u", tuple(c + e * .175 + f * s * .082 + n * .0), (.022, .022, .022)) for s in SX]
    posa(BR, S("croce_borchie", q, .0085, 1500, 1), 0, 0, 0)


def mani():
    """la sinistra stringe il fusto della croce; la destra sparisce sotto l'altro braccio e se ne vedono le dita sul fianco."""
    M = lambda a, b, s: C(a, b, s)
    q = [("c", M(1632, 792, .285), M(1598, 748, .30), .054, .052), ("u", M(1590, 742, .305), (.062, .056, .046))]
    for k in range(4):                                                 # quattro dita chiuse sul fusto: nocca, piega, punta
        q += catena([M(1606 - 21 * k, 705 + 17 * k, .345), M(1578 - 20 * k, 702 + 19 * k, .368), M(1553 - 17 * k, 720 + 19 * k, .355), M(1552 - 15 * k, 742 + 16 * k, .315)], .0195, .0145)
    q += catena([M(1612, 762, .33), M(1574, 772, .345), M(1534, 768, .335)], .024, .017)
    for k in range(4):
        q += catena([M(1640, 862 + 18 * k, .24), M(1668, 868 + 18 * k, .20), M(1690, 878 + 17 * k, .12)], .021, .017)
    q += catena([M(1656, 800, .295), M(1630, 806, .305), M(1604, 800, .30)], .030, .030)        # polsino
    posa(BR, S("sacrificio_mani", q, .0070, 3000, 1), 0, 0, 0)


def capo():
    """testa voltata verso la sua destra, onde di capelli sulle tempie, corona a fascia con le perle e una palmetta davanti."""
    alto, gi, gu = .485, -62, -4
    ce = np.array(C(1484, 494, -.02))
    k = alto / .225
    schiaccia = lambda z: z if z < .040 * k else .040 * k + (z - .040 * k) * .70                  # sotto la corona il cranio della statua è basso
    v, f = testa("folla_donna_03", alto, 0, 0, 0, 2600)
    via = {i for i, (x, z, d) in enumerate(v) if d < -.070 * k}        # la nuca (e la coda di cavallo del viso di partenza) sta sotto i capelli
    posa(BR, gira(([(x, schiaccia(z), d) for x, z, d in v], [q for q in f if not via & set(q)]), gi, gu), *ce)
    q = [("u", (0, .030 * k, -.026 * k), (.088 * k, .064 * k, .098 * k)), ("u", (0, -.030 * k, -.056 * k), (.080 * k, .066 * k, .056 * k)), ("u", (0, -.070 * k, -.066 * k), (.052 * k, .040 * k, .040 * k))]
    for l in SX:
        for i in range(9):                                             # treccia che parte dietro l'orecchio
            t = i / 8
            q += [("u", (k * l * (.078 - .020 * t) + .010 * (-1) ** i, k * (-.070 - .070 * t), k * (-.030 + .035 * t)), (.026, .023, .025))]
    posa(BR, gira(S("sacrificio_nuca", q, .0095, 1500, 1), gi, gu), *ce)
    # capelli: una pelle per lato dalla scriminatura al viso, coi solchi delle ciocche che vanno dalla fronte alla nuca
    orli = np.array((((.003, .070, .094), (.036, .060, .088), (.074, .026, .068), (.093, -.026, .036), (.094, -.066, -.004), (.066, -.092, -.052)),
                     ((.003, .088, .070), (.046, .080, .058), (.085, .046, .034), (.096, -.002, .000), (.091, -.040, -.050), (.062, -.066, -.094)),
                     ((.000, .100, .046), (.036, .098, .030), (.066, .084, -.010), (.075, .058, -.052), (.066, .020, -.092), (.040, -.034, -.116)),
                     ((.000, .102, .036), (.000, .104, .010), (.000, .099, -.030), (.000, .082, -.070), (.000, .044, -.108), (.000, -.016, -.124))))
    nt, ns, c0 = 72, 22, np.array((0, .015, -.022))
    for l in SX:
        v = []
        for i in range(nt + 1):
            t = 3 * i / nt
            a, u = min(2, int(t)), t - min(2, int(t))
            riga = orli[a] * (1 - u) + orli[a + 1] * u
            for j in range(ns + 1):
                g = 5 * j / ns
                b, w = min(4, int(g)), g - min(4, int(g))
                w = w * w * (3 - 2 * w) * .5 + w * .5
                x = riga[b] * (1 - w) + riga[b + 1] * w
                e = (x - c0) / np.linalg.norm(x - c0)
                h = .0072 * abs(math.sin(math.pi * (4.0 * t + .55 * math.sin(1.5 * g + .8 * t)))) ** .7 + .0030 * math.sin(2.4 * g + 1.1 * t) - .003
                x = x + e * (h if 0 < i and 0 < j < ns else -.012)
                v.append((k * l * x[0], k * x[1], k * x[2]))
        f = [[(ns + 1) * i + j, (ns + 1) * i + j + 1, (ns + 1) * i + ns + 2 + j, (ns + 1) * i + ns + 1 + j] for i in range(nt) for j in range(ns)]
        posa(BR, gira((v, [q[::-1] if l > 0 else q for q in f]), gi, gu), *ce)
    # corona: anello chiuso, piegato all'indietro, più largo in alto
    n, v, inc = 36, [], math.radians(36)
    for j, (r, h) in enumerate(((.200, .0), (.232, .0), (.239, .018), (.234, .026), (.240, .104), (.249, .111), (.243, .123), (.214, .116))):
        for i in range(n):
            a = 2 * math.pi * i / n
            z = h * (1 + (.30 * max(0, math.sin(a)) ** 4 if j > 3 else 0))
            v.append((r * math.cos(a), z, r * math.sin(a) * 1.05))
    f = [[n * j + i, n * j + (i + 1) % n, n * ((j + 1) % 8) + (i + 1) % n, n * ((j + 1) % 8) + i] for j in range(8) for i in range(n)]
    su = lambda p: (p[0], p[1] * math.cos(inc) + p[2] * math.sin(inc) - .016 * k, p[2] * math.cos(inc) - p[1] * math.sin(inc) + .004 * k)
    posa(BC, gira(([su(p) for p in v], f), gi, gu), *ce)
    q = [("u", su((.240 * math.cos(a), .124 * (1 + .30 * max(0, math.sin(a)) ** 4), .240 * math.sin(a) * 1.05)), (.0125, .0125, .0125)) for a in (2 * math.pi * i / 34 for i in range(34))]
    q += [("u", su((.236 * math.cos(a), .066, .236 * math.sin(a) * 1.05)), (.026 if i % 2 else .017, .026 if i % 2 else .017, .026 if i % 2 else .017)) for i, a in ((i, 2 * math.pi * i / 16) for i in range(16)) if abs(a - math.pi / 2) > .3]
    for a, h in ((-.055, .095), (-.028, .135), (0, .165), (.028, .135), (.055, .095)):                # palmetta
        q += [("c", su((a * .35, .010, .250)), su((a, h * 1.12, .258)), .017, .011)]
    q += [("u", su((0, .045, .260)), (.030, .030, .022))]
    posa(BR, gira(S("corona_perle", q, .0082, 2200, 1), gi, gu), *ce)


def bandiera():
    """asta che esce dietro la spalla con palla e raggiera; il panno scende a pieghe e finisce in un sacco sotto il braccio."""
    cima, palla = np.array((.246, 10.10, -.905)), np.array((.262, 9.85, -.800))
    v = (palla - cima) / np.linalg.norm(palla - cima)
    giu = palla + v * 2.1
    tube(BC, tuple(cima), tuple(giu), .026, .032, 8)
    kit.ball(BC, *palla, .066, 12)
    for t, r in ((.085, .036), (.110, .045), (.135, .036)):
        tube(BC, tuple(palla + v * (t - .010)), tuple(palla + v * (t + .010)), r, None, 10)
    tube(BC, tuple(palla + v * .15), tuple(palla + v * .15 - LATO * .085), .020, .024, 6)
    # raggiera: disco dentellato, di traverso all'asta
    a = np.cross(v, (1.0, 0, 0))
    a /= np.linalg.norm(a)
    b, n = np.cross(v, a), 44
    anelli = []
    for r, h, d in ((.030, -.030, 0), (.070, -.022, 0), (.128, -.012, .012), (.128, .012, .012), (.070, .016, 0), (.030, .030, 0)):
        anelli.append([tuple(cima + (a * math.cos(q) + b * math.sin(q)) * (r + (d if i % 2 else -d)) + v * h) for i, q in ((i, 2 * math.pi * i / n) for i in range(n))])
    p = [kit.P(*q) for g in anelli for q in g]
    f = [[n * i + k, n * i + (k + 1) % n, n * i + n + (k + 1) % n, n * i + n + k] for i in range(len(anelli) - 1) for k in range(n)] + [list(range(n))[::-1], list(range(len(p) - n, len(p)))]
    kit.add(BC, p, f)
    for i in range(22):
        q = 2 * math.pi * (i + .5) / 22
        e = a * math.cos(q) + b * math.sin(q)
        tube(BC, tuple(cima + e * .045 + v * .020), tuple(cima + e * .122 + v * .014), .007, .010, 4)
    kit.ball(BC, *tuple(cima + v * .03), .034, 8)
    # panno: contorni letti sulla foto (py, px sinistra, px destra, d al centro, mezza profondità)
    giri = [(140, 504, 527, -.735, .040), (165, 493, 533, -.715, .075), (200, 477, 549, -.700, .110), (240, 469, 565, -.685, .145), (290, 468, 581, -.665, .165), (340, 474, 595, -.650, .180), (390, 482, 607, -.640, .190), (440, 492, 615, -.625, .190), (480, 500, 623, -.610, .195), (510, 505, 634, -.600, .205),
            (545, 512, 647, -.590, .215), (580, 520, 645, -.580, .200), (610, 535, 633, -.570, .165), (636, 562, 617, -.560, .090)]
    R = np.array(giri, float)
    y, n, p = np.linspace(140, 636, 70), 72, []
    for i, py in enumerate(y):
        l, r, d, h = (float(np.interp(py, R[:, 0], R[:, j])) for j in range(1, 5))
        L, D, g = np.array(_B.punto(l, py, d)), np.array(_B.punto(r, py, d)), (py - y[0]) / (y[-1] - y[0])
        m, e = (L + D) / 2, np.linalg.norm(D - L) / 2
        for j in range(n):
            t = 2 * math.pi * j / n
            o = .90 + .11 * math.sin(7 * t + 2.2 * g + .8 * math.sin(5 * g)) + .06 * math.sin(13 * t - 3 * g)
            o = 1 - (1 - o) * min(1, .2 + g * 5) * (1 if g < .72 else max(.25, 1 - (g - .72) * 3))
            q = m + LATO * e * math.cos(t) * o + VERSO * h * math.sin(t) * o
            p.append((q[0], m[1], q[2]))
    m = len(y)
    f = [[n * i + k, n * i + (k + 1) % n, n * i + n + (k + 1) % n, n * i + n + k] for i in range(m - 1) for k in range(n)] + [list(range(n))[::-1], list(range(n * m - n, n * m))]
    q = [("m", p, f)]
    G = lambda a, b, d: _B.punto(*PC(a, b), d)
    for r0, r1, *pt in ((.030, .034, (1742, 862, -.50), (1800, 846, -.47), (1868, 856, -.50), (1908, 930, -.54), (1926, 1000, -.57), (1914, 1062, -.58)), (.018, .022, (1760, 900, -.42), (1830, 940, -.40), (1880, 1000, -.42), (1892, 1080, -.46)),
                        (.018, .020, (1780, 960, -.42), (1838, 1010, -.40), (1868, 1090, -.44)), (.020, .024, (1712, 250, -.66), (1768, 420, -.58), (1826, 600, -.52), (1862, 790, -.50)), (.017, .020, (1724, 260, -.70), (1800, 440, -.62), (1856, 640, -.56), (1890, 800, -.54)),
                        (.016, .018, (1672, 262, -.68), (1648, 360, -.64), (1648, 470, -.61), (1690, 560, -.55)), (.014, .016, (1658, 270, -.72), (1628, 370, -.71), (1620, 480, -.70), (1632, 600, -.68))):
        q += filo(curva([G(*x) for x in pt], .04), r0, r1)
    q += [("c", G(1690, 1040, -.40), G(1840, 1060, -.52), .10, .12)]
    posa(BR, S("bandiera", q, .0135, 6000, 1), 0, 0, 0)


# ---- texture -------------------------------------------------------------------------------------------------------------
def texture():
    rng = np.random.default_rng(1480)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        B_ = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (B_(0, 0) * (1 - fx) + B_(1, 0) * fx) * (1 - fy) + (B_(0, 1) * (1 - fx) + B_(1, 1) * fx) * fy

    def liscio(nome, a, macchie=0.0, licheni=0.0, verde=0.0):
        def f(u, v):
            n = 256
            t = np.array(kit.COLORS[nome]) * (1 + morbido(n, 5, 4) * a + morbido(n, 26, 6) * a * 0.8 + morbido(n, 50, 50) * a * 0.6 + rng.uniform(-0.025, 0.025, (n, n)))[..., None]
            m = np.clip(morbido(n, 70, 60) + 0.5 * morbido(n, 7, 6) - 0.75, 0, 1)[..., None] * macchie
            t = t * (1 - m)
            q = np.clip(morbido(n, 34, 30) * .7 + morbido(n, 9, 7) * .8 + morbido(n, 90, 90) * .3 - .62, 0, .55)[..., None] * licheni
            t = t * (1 - q) + np.array((0.360, 0.270, 0.130)) * q
            q = np.clip(morbido(n, 46, 3) + morbido(n, 11, 2) * .5 - .55, 0, .6)[..., None] * verde
            return t * (1 - q) + np.array((0.380, 0.520, 0.430)) * q
        return f

    def bronzo(nome, chiaro):
        def f(u, v):
            n = 256
            t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
            q = np.clip(0.35 + (morbido(n, 58, 10) + morbido(n, 26, 9) + morbido(n, 7, 6)) * 0.32 + rng.uniform(-0.12, 0.12, (n, n)), 0, 1)[..., None]
            t = t * (1 - q) + t * np.array((1.36, 1.30, 1.26)) * q
            k = np.clip(morbido(n, 28, 8) + morbido(n, 8, 7) * 0.6 - 0.55, 0, 0.55)[..., None] * chiaro
            t = t * (1 - k) + np.array((0.300, 0.405, 0.330)) * k
            k = np.clip(morbido(n, 20, 6) + morbido(n, 6, 5) * 0.6 - 0.90, 0, 0.35)[..., None] * chiaro
            return t * (1 - k) + np.array((0.200, 0.135, 0.095)) * k
        return f

    fai = lambda nome, f, n=256: dipingi(nome, n, f, "otranto_eroi_" + nome.split("_", 1)[1])
    piccola = lambda m: fai(m, lambda u, v: np.array(kit.COLORS[m]) * (1 + rng.uniform(-0.07, 0.07, (32, 32)))[..., None], 32)
    return {PI: fai(PI, liscio(PI, 0.05, 0.08)), PV: fai(PV, liscio(PV, 0.05, 0.10, 0, 0.9)), GR: fai(GR, liscio(GR, 0.09, 0.20, 0.9)), BR: fai(BR, bronzo(BR, 0.9)), BC: fai(BC, bronzo(BC, 0.9)), BF: fai(BF, bronzo(BF, 0.35)), BP: fai(BP, bronzo(BP, 0.7)), LE: piccola(LE), FU: piccola(FU)}


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    pietra(sol)
    if not solo_pietra:
        lati(festone)
        lati(buoi, (0, 2))
        lati(martiri, (1,))
        lati(battaglia, (3,))
        sacrificio()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    if not solo_pietra:
        for m in (BR, BC, BF):
            patina(ob, m)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.025
    ob["lod1_fermi"] = ",".join((PI, PV, GR, FU, LE, BC, BF, BP))            # croce, corona, spada e asta restano intere anche da lontano
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
