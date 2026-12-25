"""
Sculture dell'oratorio del Crocifisso a Gallipoli: la mostra scolpita della nicchia (foglie, frutta, volute, quattro vasi di fiori, la testa in chiave col
suo pennacchio) e il mucchio di pietre ai piedi della croce. Contorni letti a mano sulla panoramica raddrizzata (metri; x dall'asse della facciata, z quelle
della facciata) e gonfiati a strati: nessun pixel entra nel modello. Usato da gallipoli_crocifisso.py.
"""
import math
import random

from gallipoli_san_domenico_figure import LAT, lobo, riccio
from nardo_carmine_figure import Metri, unisci
from scultura import scolpisci


def moduli(D):
    # foglie distese che corrono lungo la fascia della mostra: passo 0,21, larga 0,14
    st = Metri(-0.072, 0.072, -0.112, 0.112, 0.0054)
    for x, z, a, l, w, p in ((-0.045, -0.112, 1.45, 0.120, 0.050, -0.20), (0.000, -0.112, 1.65, 0.110, 0.046, 0.15), (0.044, -0.095, 1.60, 0.115, 0.050, 0.22), (-0.022, -0.030, 1.35, 0.115, 0.050, -0.20), (0.030, -0.002, 1.80, 0.105, 0.046, 0.18), (-0.050, 0.005, 1.55, 0.100, 0.046, 0.10),
                             (0.052, 0.030, 1.55, 0.080, 0.042, -0.10), (0.005, 0.060, 1.50, 0.052, 0.040, 0.0)):
        lobo(st, x, z, a, l, w, 0.002, 0.028, p, False)
    D["foglie"] = st.pelle(150)
    # rosetta degli angoli bassi
    st = Metri(-0.085, 0.085, -0.085, 0.085, 0.0056)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        st.uovo(0.040 * math.cos(a), 0.040 * math.sin(a), 0.036, 0.022, 0.002, 0.026, a)
    st.uovo(0, 0, 0.020, 0.020, 0.012, 0.026)
    D["rosetta"] = st.pelle(200)


def frutta(D):
    """la striscia di fianco: in alto il festoncino di frutta (z 11,30-12,24), in basso le campanule (10,50-10,95). x 0 = mezzo della striscia."""
    r = random.Random(17)
    st = Metri(-0.075, 0.075, 11.26, 12.28, 0.0062)
    for z, rx, rz in ((12.13, 0.034, 0.030), (12.00, 0.044, 0.044), (11.78, 0.038, 0.050), (11.66, 0.048, 0.044), (11.52, 0.034, 0.030), (11.40, 0.046, 0.036), (11.30, 0.026, 0.026)):
        st.uovo(r.uniform(-0.008, 0.008), z, rx, rz, 0.004, 0.055)
    for s in LAT:
        for z, a, l in ((12.10, 1.00, 0.10), (11.93, 0.55, 0.085), (11.86, 1.10, 0.095), (11.70, 0.70, 0.08), (11.56, 0.95, 0.075), (11.44, 0.55, 0.075), (11.33, -0.9, 0.065)):
            lobo(st, s * 0.012, z, a if s > 0 else math.pi - a, l, 0.040, 0.002, 0.034, 0.15 * s, False)
    D["frutta"] = st.pelle(900)
    st = Metri(-0.060, 0.060, 10.44, 11.27, 0.0064)
    for i in range(8):
        z, w = 10.500 + 0.098 * i, 0.036 + 0.010 * (i % 2)
        st.gonfia([(-w, z + 0.050), (0.0, z + 0.062), (w, z + 0.050), (w * 0.95, z), (0.0, z - 0.046), (-w * 0.95, z)], 0.0, 0.036, 0.03)
        st.uovo(0.0, z - 0.030, 0.012, 0.016, 0.022, 0.022)
    D["campanule"] = st.pelle(520)


def spicchi(q, x, z, d, R, r, alto, angoli):
    """la pancia dell'urna: uova in giro attorno all'asse (x, d)."""
    q.append(("u", (x, z, d), ((R - r) * 0.92, alto * 0.95, (R - r) * 0.92)))
    for a in angoli:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q.append(("u", (x + (R - r) * c, z, d + (R - r) * s), (r * (0.62 + 0.38 * abs(s)) + 0.012, alto, r)))


def catena(q, pts, r0, r1):
    n = len(pts) - 1
    q += [("c", a, b, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n) for i, (a, b) in enumerate(zip(pts, pts[1:]))]


def voluta(q, x, z, d, r, s, r0, giri=1.35, da=-2.2, sale=0.0, n=11):
    """foglia arricciata: spirale nel piano della facciata che si chiude attorno a (x, z), dal lato s."""
    p = []
    for i in range(n + 1):
        t = i / n
        a, k = da + 2 * math.pi * giri * t, r * (1 - 0.72 * t)
        p.append((x + s * k * math.cos(a), z + k * math.sin(a), d + sale * t))
    catena(q, p, r0, r0 * 0.62)


def ventaglio(q, x, z, d, r, n, apre, grosso):
    """conchiglia: costole a raggiera che si piegano in fuori."""
    for i in range(n):
        a = math.pi / 2 + apre * ((i + 0.5) / n * 2 - 1)
        c, s = math.cos(a), math.sin(a)
        catena(q, [(x + 0.2 * r * c, z, d), (x + 0.75 * r * c, z + 0.70 * r * s, d + 0.022), (x + 1.08 * r * c, z + r * s, d + 0.030)], grosso * 0.7, grosso * 1.15)


def bocciolo(q, x, z, d, w, h, punta):
    """bocciolo a foglie chiuse con la punta in alto."""
    q += [("u", (x, z, d), (w, h, w * 0.85)), ("c", (x, z + h * 0.55, d), (x + punta, z + h * 1.65, d - 0.02), w * 0.52, 0.012)]
    for s in LAT:
        catena(q, [(x + s * w * 0.55, z - h * 0.8, d + w * 0.55), (x + s * w * 0.72, z, d + w * 0.62), (x + s * w * 0.25, z + h * 0.85, d + w * 0.45)], w * 0.26, w * 0.14)


def vasi(D):
    r = random.Random(5)
    # vaso basso: x 0 = suo asse, z della facciata, d 0 = muro. Urna a spicchi mezza fuori dal muro, orlo doppio, fiori, conchiglia, tre boccioli
    q = [("b", (0.0, 11.14, 0.018), (0.245, 0.42, 0.034)), ("t", (0.0, 10.49, 0.045), (0.0, 10.70, 0.045), 0.125, 0.098), ("t", (0.0, 10.695, 0.045), (0.0, 10.730, 0.045), 0.150, 0.165)]
    for a in (22, 58, 90, 122, 158):                       # piedino a costole
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q.append(("c", (0.140 * c, 10.50, 0.045 + 0.140 * s), (0.118 * c, 10.70, 0.045 + 0.118 * s), 0.019, 0.017))
    spicchi(q, 0.0, 10.835, 0.045, 0.232, 0.053, 0.104, range(0, 181, 30))
    q += [("t", (0.0, 10.93, 0.045), (0.0, 11.04, 0.045), 0.135, 0.165), ("t", (0.0, 11.035, 0.045), (0.0, 11.070, 0.045), 0.205, 0.215), ("t", (0.0, 11.070, 0.045), (0.0, 11.110, 0.045), 0.180, 0.190)]
    for s in LAT:
        catena(q, [(s * 0.215, 11.19, 0.10), (s * 0.240, 11.08, 0.12), (s * 0.225, 10.97, 0.10)], 0.030, 0.014)        # foglie che pendono di fianco
        voluta(q, s * 0.165, 11.205, 0.140, 0.052, s, 0.022)
        voluta(q, s * 0.080, 11.165, 0.215, 0.040, s, 0.019)
        q += [("u", (s * 0.205, 11.29, 0.095), (0.050, 0.046, 0.045)), ("u", (s * 0.115, 11.28, 0.150), (0.040, 0.036, 0.040))]
        bocciolo(q, s * 0.172, 11.445, 0.070, 0.054, 0.082, s * 0.012)
    for _ in range(12):
        a = r.uniform(0.2, math.pi - 0.2)
        q.append(("u", (0.175 * math.cos(a), r.uniform(11.12, 11.25), 0.045 + 0.150 * math.sin(a)), (0.026, 0.024, 0.026)))
    q.append(("u", (0.0, 11.24, 0.10), (0.13, 0.13, 0.09)))
    ventaglio(q, 0.0, 11.235, 0.165, 0.110, 7, 1.15, 0.017)
    bocciolo(q, 0.0, 11.455, 0.085, 0.092, 0.110, -0.012)
    D["vaso_basso"] = scolpisci("gcr_basso", q, 0.0080, 3600, 1)
    # vaso alto
    q = [("t", (0.0, 13.01, 0.035), (0.0, 13.11, 0.035), 0.125, 0.105), ("b", (0.0, 13.35, 0.018), (0.165, 0.20, 0.034))]
    spicchi(q, 0.0, 13.185, 0.035, 0.203, 0.047, 0.086, range(0, 181, 30))
    for s in LAT:
        voluta(q, s * 0.150, 13.365, 0.105, 0.070, s, 0.027, 1.5)
        q += [("u", (s * 0.150, 13.365, 0.075), (0.070, 0.072, 0.050)), ("u", (s * 0.085, 13.565, 0.060), (0.036, 0.036, 0.034)), ("c", (s * 0.060, 13.46, 0.06), (s * 0.085, 13.55, 0.055), 0.026, 0.020)]
        catena(q, [(s * 0.175, 13.27, 0.09), (s * 0.215, 13.34, 0.075), (s * 0.190, 13.45, 0.06)], 0.026, 0.016)
    q.append(("u", (0.0, 13.36, 0.080), (0.090, 0.120, 0.080)))
    ventaglio(q, 0.0, 13.285, 0.150, 0.190, 7, 0.62, 0.021)
    bocciolo(q, 0.0, 13.565, 0.060, 0.044, 0.060, 0.0)
    D["vaso_alto"] = scolpisci("gcr_alto", q, 0.0076, 2700, 1)


def frontone(D):
    """un pezzo del frontone spezzato (qui il destro; l'altro è specchiato): campo incavato col bottone, cornice a esse, dorso a cordone, foglie e ricciolo."""
    st = Metri(0.20, 1.06, 13.22, 14.01, 0.0074)
    st.gonfia([(0.21, 13.54), (0.30, 13.595), (0.37, 13.67), (0.415, 13.80), (0.45, 13.855), (0.56, 13.82), (0.68, 13.70), (0.755, 13.55), (0.79, 13.40), (0.83, 13.24), (0.60, 13.37), (0.40, 13.48)], 0.0, 0.050, 0.025)
    st.tubo([(0.21, 13.555), (0.30, 13.605), (0.365, 13.675), (0.41, 13.765), (0.445, 13.815)], 0.040, 0.034).tubo([(0.445, 13.815), (0.55, 13.765), (0.645, 13.665), (0.705, 13.54), (0.735, 13.40)], 0.040, 0.034)
    st.tubo([(0.355, 13.60), (0.425, 13.68), (0.475, 13.755)], 0.030, 0.014).tubo([(0.475, 13.755), (0.57, 13.67), (0.635, 13.55), (0.66, 13.43)], 0.030, 0.014)
    st.uovo(0.530, 13.575, 0.028, 0.028, 0.040, 0.020)
    dorso = ((0.500, 13.905, -0.35, 0.050), (0.585, 13.855, -0.62, 0.044), (0.665, 13.785, -0.85, 0.043), (0.733, 13.695, -1.02, 0.041), (0.785, 13.595, -1.15, 0.038))
    st.tubo([(0.455, 13.865), (0.53, 13.855), (0.62, 13.79), (0.70, 13.69), (0.755, 13.575), (0.785, 13.44)], 0.010, 0.062)
    st.uovo(0.462, 13.905, 0.046, 0.052, 0.035, 0.080)
    for x, z, a, w in dorso:                               # il cordone: rocchetti uno in fila all'altro, bucati col trapano
        st.uovo(x, z, 0.056, w, 0.030, 0.075, a)
        st.tubo([(x - 0.034 * math.cos(a) - 0.034 * math.sin(a), z - 0.034 * math.sin(a) + 0.034 * math.cos(a)), (x + 0.040 * math.cos(a), z + 0.040 * math.sin(a))], 0.072, 0.014)
        st.uovo(x + 0.050 * math.cos(a) + 0.012 * math.sin(a), z + 0.050 * math.sin(a) - 0.012 * math.cos(a), 0.012, 0.012, 0.0, -0.030)
    st.uovo(0.385, 13.745, 0.036, 0.036, 0.020, 0.065)
    for x, z, a, l, w, p in ((0.735, 13.40, 1.55, 0.13, 0.050, -0.5), (0.775, 13.36, 1.25, 0.16, 0.050, 0.5), (0.80, 13.30, 1.75, 0.15, 0.045, -0.4), (0.83, 13.27, 1.10, 0.13, 0.045, 0.4)):
        riccio(st, x, z, a, l, w, 0.055, 0.045, p)
    for p in ([(0.835, 13.24), (0.865, 13.35), (0.905, 13.45), (0.955, 13.50)], [(0.875, 13.23), (0.905, 13.33), (0.945, 13.41)], [(0.915, 13.24), (0.935, 13.32), (0.965, 13.40)]):
        st.tubo(p, 0.025, 0.030)
    st.uovo(0.965, 13.485, 0.062, 0.058, 0.030, 0.090).uovo(0.945, 13.465, 0.016, 0.016, 0.0, -0.040)
    D["frontone"] = st.pelle(2300)


def testa(D):
    """il mascherone sulla chiave dell'arco: viso, barba a canne, ricci di fianco visti di lato, il rullo che poggia sull'arco. Zero = asse, muro, z della facciata."""
    viso = [("u", (0.0, 13.665, 0.225), (0.118, 0.150, 0.095)), ("u", (0.0, 13.560, 0.252), (0.080, 0.062, 0.066)), ("u", (0.0, 13.770, 0.225), (0.116, 0.052, 0.090))]
    viso += [("c", (0.0, 13.728, 0.312), (0.0, 13.650, 0.352), 0.015, 0.024), ("u", (-0.022, 13.642, 0.330), (0.017, 0.014, 0.018)), ("u", (0.022, 13.642, 0.330), (0.017, 0.014, 0.018))]
    viso += [("c", (-0.038, 13.596, 0.312), (0.0, 13.603, 0.324), 0.010, 0.012), ("c", (0.0, 13.603, 0.324), (0.038, 13.596, 0.312), 0.012, 0.010), ("c", (-0.030, 13.560, 0.314), (0.030, 13.560, 0.314), 0.014, 0.014), ("u", (0.0, 13.512, 0.298), (0.042, 0.027, 0.034))]
    q = [("b", (0.0, 13.66, 0.10), (0.112, 0.15, 0.12))]
    for s in LAT:
        viso += [("c", (s * 0.012, 13.742, 0.318), (s * 0.062, 13.760, 0.306), 0.014, 0.014), ("c", (s * 0.062, 13.760, 0.306), (s * 0.100, 13.728, 0.262), 0.014, 0.010)]          # arcata
        viso += [("u", (s * 0.050, 13.704, 0.300), (0.019, 0.015, 0.014)), ("c", (s * 0.024, 13.680, 0.306), (s * 0.078, 13.683, 0.288), 0.007, 0.007), ("u", (s * 0.066, 13.640, 0.284), (0.036, 0.034, 0.032)), ("c", (s * 0.110, 13.80, 0.22), (s * 0.128, 13.835, 0.215), 0.022, 0.010)]
        p = []
        for k in range(16):                                # il riccio: scende davanti, gira sotto e si chiude
            a, r = 1.15 - 0.50 * k, 0.185 * (1 - 0.052 * k)
            p.append((s * (0.128 + 0.0016 * k), 13.655 + r * math.sin(a) * 1.05, 0.135 + r * math.cos(a) * 0.95))
        catena(q, p, 0.028, 0.022)
        q.append(("u", (s * 0.140, 13.655, 0.130), (0.030, 0.034, 0.034)))
        catena(q, [(s * 0.140, 13.92, 0.03), (s * 0.165, 13.80, 0.03), (s * 0.175, 13.70, 0.025), (s * 0.150, 13.60, 0.02)], 0.036, 0.018)      # foglia dietro
    for i in range(7):                                     # barba a canne
        x = -0.105 + 0.035 * i
        q.append(("c", (x * 0.80, 13.520, 0.262 - abs(x) * 0.35), (x * 1.08, 13.395, 0.160), 0.020, 0.021))
    q += [("b", (0.0, 13.45, 0.09), (0.105, 0.07, 0.09)), ("c", (-0.120, 13.335, 0.085), (0.120, 13.335, 0.085), 0.062, 0.062)]
    for i in range(8):                                     # rullo scanalato
        x = -0.126 + 0.036 * i
        catena(q, [(x, 13.335 + 0.074 * math.sin(a), 0.085 + 0.090 * math.cos(a)) for a in (1.5, 0.9, 0.3, -0.3, -0.9, -1.4)], 0.0165, 0.0165)
    D["testa"] = unisci(scolpisci("gcr_testa", q, 0.0088, 3300, 1), scolpisci("gcr_viso", viso, 0.0062, 2400, 1))
    # il pennacchio: urna a spicchi, tre mazzi di foglioline, la conchiglia in cima
    q = [("t", (0.0, 13.83, 0.04), (0.0, 13.96, 0.04), 0.130, 0.110), ("b", (0.0, 14.22, 0.018), (0.200, 0.21, 0.034))]
    spicchi(q, 0.0, 14.005, 0.040, 0.225, 0.052, 0.094, range(0, 181, 30))
    q += [("u", (0.0, 14.28, 0.070), (0.110, 0.200, 0.085)), ("u", (0.0, 14.44, 0.060), (0.085, 0.080, 0.065))]
    for s in LAT:
        q.append(("u", (s * 0.165, 14.27, 0.055), (0.070, 0.150, 0.065)))
        catena(q, [(s * 0.070, 14.12, 0.15), (s * 0.130, 14.20, 0.15), (s * 0.175, 14.17, 0.12)], 0.022, 0.030)
        for x, z, a, l in ((0.130, 14.22, 0.35, 0.105), (0.185, 14.20, -0.10, 0.110), (0.215, 14.24, -0.45, 0.090), (0.110, 14.31, 0.25, 0.095), (0.165, 14.32, 0.0, 0.110), (0.215, 14.31, -0.35, 0.085), (0.150, 14.41, 0.05, 0.090)):
            q.append(("c", (s * x, z, 0.105), (s * (x - l * math.sin(a)), z + l * math.cos(a), 0.095), 0.022, 0.010))
    for x, z, l in ((-0.06, 14.42, 0.10), (-0.02, 14.44, 0.13), (0.025, 14.43, 0.12), (0.065, 14.41, 0.09), (-0.085, 14.34, 0.10), (0.085, 14.34, 0.10), (-0.045, 14.31, 0.10), (0.0, 14.29, 0.11), (0.045, 14.31, 0.10)):
        q.append(("c", (x, z, 0.130), (x * 1.2, z - l, 0.155), 0.014, 0.022))                   # pistilli che ricadono
    ventaglio(q, 0.0, 14.455, 0.105, 0.105, 7, 1.35, 0.020)
    D["pennacchio"] = scolpisci("gcr_pennacchio", q, 0.0082, 3700, 1)


def pietre(D):
    """il mucchio di sassi che tiene la croce: x 0 = asse della nicchia, z 0 = davanzale, d 0 = colmo del mucchio."""
    r = random.Random(1714)
    q = [("b", (0.0, 0.020, -0.05), (0.69, 0.035, 0.20))]
    for i in range(60):
        x = r.triangular(-0.66, 0.66, 0.05)
        alto = 0.085 + 0.205 * math.exp(-((x - 0.05) / 0.22) ** 2) + r.uniform(-0.015, 0.02)
        k, a = r.uniform(0.15, 1.0), r.uniform(0.030, 0.062)
        q.append(("u", (x, max(0.02, alto * k), r.choice(LAT) * 0.16 * (1 - k) + r.uniform(-0.02, 0.02)), (a * r.uniform(0.9, 1.5), a * r.uniform(0.55, 0.85), a), r.uniform(-0.5, 0.5)))
    D["pietre"] = scolpisci("gcr_pietre", q, 0.0125, 1500, 0)


def catalogo(D):
    for f in (moduli, frutta, vasi, frontone, testa, pietre):
        f(D)
    return D
