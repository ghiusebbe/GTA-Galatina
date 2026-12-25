"""
Rilievi di San Domenico al Rosario a Gallipoli: foglie delle cornici, mascheroni e palmette delle nicchie, cherubini, girali del portale e dei
finestroni, urne. Contorni letti a mano sulle foto raddrizzate (metri, zero nell'asse del pezzo) e gonfiati a strati: nessun pixel entra nel modello.
Usato da gallipoli_san_domenico.py.
"""
import math
import random

import numpy as np

from nardo_carmine_figure import Metri
from strati import curva

LAT = (-1, 1)


def spira(st, x, z, r, s, d, grosso, giri=1.45, da=0.0, fine=0.35):
    """voluta: un tubo che si avvolge verso il centro, col bottone in mezzo. s = verso, da = angolo da cui parte."""
    n = int(giri * 9)
    p = []
    for i in range(n + 1):
        a, q = da + s * 2 * math.pi * giri * i / n, r * (1 - 0.80 * i / n)
        p.append((x + q * math.cos(a), z + q * math.sin(a)))
    st.tubo(p, d, grosso, grosso * fine)
    st.uovo(x, z, r * 0.30, r * 0.30, d, grosso * 0.95)
    return p


def fogliame(st, linea, largo, d, alto, denti=5, seme=1, verso=1):
    """foglia d'acanto lungo una linea: nervo in mezzo e lobi tondi che si aprono ai due lati."""
    rnd = random.Random(seme)
    q = curva(linea, 6)
    n = len(q)
    for k in range(denti):
        t = (k + 0.6) / denti
        i = min(n - 2, int(t * (n - 1)))
        (x, z), (x1, z1) = q[i], q[i + 1]
        a = math.atan2(z1 - z, x1 - x)
        w = largo * math.sin(math.pi * min(1.0, 0.25 + 0.75 * (1 - t))) * rnd.uniform(0.88, 1.10)
        for s in LAT:
            b = a + s * verso * 0.95
            st.tubo([(x, z), (x + 0.6 * w * math.cos(b), z + 0.6 * w * math.sin(b)), (x + w * math.cos(a + s * 0.55), z + w * math.sin(a + s * 0.55))], d, w * 0.20, w * 0.27, d + alto * 0.35)
    st.tubo([tuple(p) for p in q[:: max(1, n // 6)]] + [tuple(q[-1])], d, largo * 0.17, largo * 0.10, d + alto * 0.6)
    return st


def lobo(st, x, z, a, lung, largo, d, alto, piega=0.0, solco=True):
    """una foglia (o penna) tonda in punta che parte da (x, z) in direzione a; piega = quanto si incurva; col nervo inciso."""
    c, s = math.cos(a), math.sin(a)
    q = lambda u, v: (x + (u * c - (v + piega * u * u / lung) * s), z + (u * s + (v + piega * u * u / lung) * c))
    w = largo / 2
    st.gonfia([q(0, -w * 0.55), q(lung * 0.45, -w), q(lung * 0.82, -w * 0.82), q(lung, 0), q(lung * 0.82, w * 0.82), q(lung * 0.45, w), q(0, w * 0.55)], d, alto, w * 0.8)
    if solco:
        st.pieghe([[q(lung * 0.04, 0), q(lung * 0.5, 0), q(lung * 0.93, 0)]], largo * 0.17, -alto * 0.30, 0.02)


def riccio(st, x, z, a, lung, largo, d, alto, piega, palla=0.42):
    """foglia che si arriccia: un lobo curvo che finisce in un bottone tondo."""
    lobo(st, x, z, a, lung, largo, d, alto, piega)
    u, v = lung * 0.96, piega * lung * 0.92
    st.uovo(x + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a), largo * palla, largo * palla, d + alto * 0.35, alto * 0.95)


def acanto(st, x, z, w, h, d, alto, giu=True, coste=3):
    """foglia d'acanto larga vista di fronte: massa piena a coste, orlo a lobi, punta che si arriccia in fuori. (x, z) = attacco."""
    v = -1 if giu else 1
    m = [(0.50, 0.0), (0.56, 0.16), (0.47, 0.24), (0.55, 0.40), (0.45, 0.48), (0.50, 0.64), (0.38, 0.72), (0.38, 0.88), (0.18, 0.99)]
    st.gonfia([(x + a * w, z + v * b * h) for a, b in m] + [(x - a * w, z + v * b * h) for a, b in m[::-1]], d, alto, w * 0.28)
    r = [[(x + k * w / coste * 0.92, z + v * 0.01 * h), (x + k * w / coste * 0.75, z + v * 0.55 * h), (x + k * w / coste * 0.40, z + v * 0.93 * h)] for k in range(-(coste // 2), coste // 2 + 1)]
    st.pieghe(r, w * 0.075, alto * 0.30, 0.05)
    st.pieghe([[(x + s * w * 0.12, z + v * b * h), (x + s * w * 0.52, z + v * (b + 0.13) * h)] for s in LAT for b in (0.10, 0.34, 0.58)], w * 0.05, -alto * 0.22, 0.05)
    st.uovo(x, z + v * 0.96 * h, w * 0.30, h * 0.085, d + alto * 0.35, alto * 0.95)


def cespo(st, x, z, w, h, d, alto, giu=True):
    """cespo d'acanto: foglie arricciate ai lati, a due o tre altezze, e una grande in mezzo che ricade. (x, z) = attacco."""
    v = -1 if giu else 1
    a = v * math.pi / 2
    m = [(0.34, 0.0), (0.46, 0.30), (0.42, 0.62), (0.24, 0.86)]
    st.gonfia([(x + p * w, z + v * q * h) for p, q in m] + [(x - p * w, z + v * q * h) for p, q in m[::-1]], 0.0, d + alto * 0.45, w * 0.24)
    for q, l in ((0.02, 0.44), (0.28, 0.42), (0.52, 0.34)):
        for s in LAT:
            riccio(st, x + s * w * 0.17, z + v * q * h, a - v * s * 0.62, l * h + 0.12 * w, w * 0.32, 0.004, d + alto * 0.62, -v * s * 0.55, 0.42)
    riccio(st, x, z, a, h * 0.92, w * 0.44, d * 0.5, d * 0.5 + alto, 0.0, 0.50)


# ---- pezzi che si ripetono ---------------------------------------------------------------------------------------------------------
def moduli(D):
    # foglia delle gole (le file di foglioline sotto le cornici), larga 1 e alta 1: si scala
    st = Metri(-0.5, 0.5, -0.02, 1.0, 0.05)
    st.gonfia([(-0.48, 0.97), (-0.47, 0.42), (-0.36, 0.13), (-0.14, 0.0), (0.14, 0.0), (0.36, 0.13), (0.47, 0.42), (0.48, 0.97)], 0.0, 0.42, 0.26).pieghe([[(0.0, 1.0), (0.0, 0.05)]], 0.13, -0.26)
    D["gola"] = st.pelle(30)
    # ovolo dei capitelli bassi: uovo nel guscio
    st = Metri(-0.5, 0.5, 0.0, 1.0, 0.045)
    st.gonfia([(-0.47, 1.0), (-0.45, 0.5), (-0.25, 0.12), (0.0, 0.0), (0.25, 0.12), (0.45, 0.5), (0.47, 1.0)], 0.0, 0.26, 0.12)
    st.pieghe([[(-0.32, 1.0), (-0.30, 0.5), (0.0, 0.16), (0.30, 0.5), (0.32, 1.0)]], 0.10, -0.26, 0.02).uovo(0.0, 0.66, 0.21, 0.36, 0.10, 0.34)
    D["ovolo"] = st.pelle(60)
    # il fiore con le foglioline della mostra delle nicchie: passo 0,117
    st = Metri(-0.056, 0.056, -0.062, 0.062, 0.0046)
    for s in LAT:
        g = lambda a: a if s > 0 else math.pi - a
        lobo(st, s * 0.004, -0.030, g(0.62), 0.062, 0.036, 0.002, 0.024, 0.35 * s, False)
        lobo(st, s * 0.004, -0.026, g(-0.45), 0.054, 0.030, 0.002, 0.020, -0.30 * s, False)
    lobo(st, 0.0, -0.004, math.pi / 2, 0.062, 0.030, 0.004, 0.024, 0.0, False)
    st.uovo(0, -0.020, 0.016, 0.015, 0.010, 0.026)
    D["fiore"] = st.pelle(120)
    # foglia a spina delle finestre alte: passo 0,105
    st = Metri(-0.056, 0.056, -0.058, 0.058, 0.0046)
    for s in LAT:
        st.tubo([(s * 0.006, -0.050), (s * 0.034, -0.030), (s * 0.044, 0.008), (s * 0.026, 0.026)], 0.002, 0.014, 0.010)
        st.tubo([(s * 0.004, -0.020), (s * 0.018, 0.006), (s * 0.014, 0.032)], 0.010, 0.010, 0.007)
    st.uovo(0, 0.030, 0.015, 0.024, 0.006, 0.026)
    D["spina"] = st.pelle(110)
    # foglia girata dell'arco del finestrone: passo 0,066
    st = Metri(-0.036, 0.036, -0.062, 0.062, 0.0046)
    st.tubo([(-0.024, -0.050), (0.012, -0.028), (0.016, 0.010), (-0.020, 0.048)], 0.006, 0.017, 0.012, 0.030)
    D["torta"] = st.pelle(46)


def rosetta(D):
    """un tondo del fregio con la rosa a otto petali e il fogliame fra un tondo e l'altro: passo 0,285."""
    st = Metri(-0.146, 0.146, -0.102, 0.102, 0.0048)
    p = [(0.083 * math.cos(2 * math.pi * k / 12), 0.083 * math.sin(2 * math.pi * k / 12)) for k in range(13)]
    st.tubo(p, 0.004, 0.0135)
    for k in range(8):
        a = 2 * math.pi * k / 8
        st.uovo(0.038 * math.cos(a), 0.038 * math.sin(a), 0.021, 0.0145, 0.002, 0.020, a)
    st.uovo(0, 0, 0.017, 0.017, 0.010, 0.018)
    for s in LAT:
        for t in LAT:
            st.tubo([(s * 0.140, t * 0.028), (s * 0.112, t * 0.052), (s * 0.118, t * 0.090), (s * 0.140, t * 0.080)], 0.002, 0.012, 0.009)
        st.uovo(s * 0.142, 0, 0.014, 0.020, 0.002, 0.014)
    D["rosetta"] = st.pelle(620)


# ---- nicchie basse -------------------------------------------------------------------------------------------------------------------
def nicchia(D):
    # la palmetta in cima: x 0 = asse, z 0 = collo dell'archivolto (4,90)
    st = Metri(-0.26, 0.26, -0.06, 0.40, 0.0058)
    st.gonfia([(-0.040, -0.05), (-0.055, 0.06), (-0.115, 0.16), (-0.10, 0.26), (0.0, 0.33), (0.10, 0.26), (0.115, 0.16), (0.055, 0.06), (0.040, -0.05)], 0.0, 0.034, 0.03)
    for s in LAT:
        st.tubo([(s * 0.050, 0.06), (s * 0.075, 0.18), (s * 0.13, 0.285), (s * 0.20, 0.25), (s * 0.215, 0.18), (s * 0.165, 0.155), (s * 0.150, 0.195)], 0.020, 0.032, 0.020)
        st.tubo([(s * 0.03, 0.22), (s * 0.055, 0.31), (s * 0.095, 0.365)], 0.022, 0.026, 0.024).uovo(s * 0.10, 0.365, 0.030, 0.026, 0.02, 0.030)
        st.tubo([(s * 0.12, 0.10), (s * 0.17, 0.115), (s * 0.20, 0.14)], 0.012, 0.018, 0.012)
        for a, b in ((0.225, 0.215), (0.20, 0.285), (0.155, 0.315)):
            st.uovo(s * a, b, 0.020, 0.017, 0.010, 0.026)
    st.uovo(0, 0.335, 0.034, 0.030, 0.02, 0.028)
    st.pieghe([[(0.0, 0.31), (0.0, 0.20)]], 0.010, -0.010)
    D["palmetta"] = st.pelle(760)
    # foglia accartocciata sull'archivolto, distesa in orizzontale: lunga 0,30
    st = Metri(-0.17, 0.17, -0.075, 0.080, 0.0058)
    for x, z, a, l, w, p in ((-0.150, -0.030, 0.30, 0.150, 0.050, -0.10), (-0.110, -0.012, -0.10, 0.150, 0.048, -0.25), (-0.080, 0.002, 0.45, 0.140, 0.052, -0.30), (-0.010, 0.004, -0.30, 0.110, 0.046, -0.25), (0.010, 0.022, 0.25, 0.120, 0.052, -0.45)):
        lobo(st, x, z, a, l, w, 0.006, 0.034, p)
    spira(st, 0.105, 0.012, 0.050, 1, 0.018, 0.019, 1.2, 2.6)
    D["cartoccio"] = st.pelle(420)
    # il mascherone di fianco, consumato: muso di profilo che guarda fuori (x > 0 = lontano dalla nicchia), con la bocca spalancata
    st = Metri(-0.13, 0.15, -0.19, 0.19, 0.0062)
    st.gonfia([(-0.105, 0.155), (-0.02, 0.172), (0.06, 0.158), (0.118, 0.140), (0.126, 0.075), (0.092, 0.030), (0.045, 0.012), (0.005, -0.012), (-0.105, -0.03)], 0.0, 0.062, 0.05)
    st.gonfia([(-0.105, 0.02), (0.0, 0.0), (0.055, -0.045), (0.112, -0.080), (0.118, -0.135), (0.060, -0.172), (-0.020, -0.170), (-0.075, -0.135), (-0.105, -0.06)], 0.0, 0.070, 0.055)
    st.tubo([(-0.075, 0.100), (-0.01, 0.128), (0.060, 0.120), (0.105, 0.128)], 0.048, 0.022, 0.018).uovo(0.096, 0.082, 0.032, 0.036, 0.038, 0.034).uovo(0.014, 0.078, 0.022, 0.017, 0.050, 0.016)
    st.uovo(-0.020, 0.018, 0.044, 0.040, 0.046, 0.030).tubo([(-0.02, -0.022), (0.030, 0.000), (0.085, 0.022)], 0.040, 0.014, 0.014)
    st.tubo([(0.0, -0.055), (0.055, -0.070), (0.098, -0.098)], 0.050, 0.018, 0.014)
    st.pieghe([[(-0.070, -0.060), (-0.030, -0.105), (0.030, -0.120)], [(-0.050, -0.110), (0.000, -0.145), (0.060, -0.140)], [(-0.050, -0.030), (0.0, -0.075), (0.070, -0.090)]], 0.016, -0.016, 0.02)
    for k in range(4):                                     # il pelo dietro
        lobo(st, -0.030 - 0.018 * k, 0.140 - 0.045 * k, 2.75 + 0.22 * k, 0.085, 0.046, 0.044, 0.026, -0.2)
    D["mascherone"] = st.pelle(620)
    # la mensola: due volute e il fogliame che scende; z 0 = sotto il davanzale (2,62)
    st = Metri(-0.50, 0.50, -0.40, 0.02, 0.0062)
    for s in LAT:
        spira(st, s * 0.365, -0.100, 0.078, -s, 0.022, 0.026, 1.35, math.pi / 2)
        st.tubo([(s * 0.365, -0.020), (s * 0.24, -0.030), (s * 0.13, -0.075), (s * 0.08, -0.15)], 0.022, 0.026, 0.020)
        fogliame(st, [(s * 0.24, -0.050), (s * 0.23, -0.12), (s * 0.27, -0.165)], 0.075, 0.010, 0.030, 3, 5)
        fogliame(st, [(s * 0.10, -0.10), (s * 0.12, -0.18), (s * 0.165, -0.255)], 0.072, 0.012, 0.034, 4, 7)
        st.uovo(s * 0.455, -0.10, 0.026, 0.060, 0.004, 0.030)
    st.gonfia([(-0.10, -0.03), (-0.095, -0.17), (-0.045, -0.29), (0.0, -0.355), (0.045, -0.29), (0.095, -0.17), (0.10, -0.03)], 0.0, 0.075, 0.07)
    st.pieghe([[(0.0, -0.05), (0.0, -0.33)], [(-0.045, -0.06), (-0.035, -0.26)], [(0.045, -0.06), (0.035, -0.26)]], 0.016, 0.018)
    st.uovo(0, -0.355, 0.040, 0.030, 0.012, 0.040)
    D["mensola"] = st.pelle(1500)


# ---- portale -------------------------------------------------------------------------------------------------------------------------
def portale(D):
    """il riquadro sopra la porta: testa di cherubino fra volute, foglie in basso. x 0 = asse, z 0 = 5,36 (piede), alto 0,70."""
    st = Metri(-0.55, 0.55, -0.03, 0.73, 0.0066)
    for s in LAT:
        g = lambda a: a if s > 0 else math.pi - a
        # ala di foglie arricciate accanto alla testa
        for x, z, a, l, w, d, p in ((0.12, 0.500, 0.02, 0.330, 0.095, 0.014, 0.16), (0.12, 0.565, 0.20, 0.350, 0.100, 0.020, 0.10), (0.11, 0.620, 0.34, 0.200, 0.075, 0.016, 0.12), (0.28, 0.520, 0.05, 0.210, 0.080, 0.036, 0.35)):
            riccio(st, s * x, z, g(a), l, w, d, 0.044, p * s)
        # la voluta col gambo che le gira sotto, e le foglie attorno
        spira(st, s * 0.285, 0.300, 0.118, s, 0.040, 0.038, 1.5, -math.pi / 2)
        st.gonfia([(s * 0.285 + 0.175 * math.cos(2 * math.pi * k / 14), 0.290 + 0.175 * math.sin(2 * math.pi * k / 14)) for k in range(14)], 0.0, 0.016, 0.03)
        for k, (x, z, a, l) in enumerate(((0.455, 0.440, -0.75, 0.115), (0.480, 0.350, -1.15, 0.125), (0.470, 0.245, -1.65, 0.125), (0.420, 0.165, -2.20, 0.120), (0.335, 0.115, -2.65, 0.115), (0.235, 0.105, -3.00, 0.105))):
            riccio(st, s * x, z, g(a), l, 0.082, 0.016, 0.044, -0.45 * s)
        st.tubo([(s * 0.505, 0.44), (s * 0.525, 0.30), (s * 0.495, 0.14), (s * 0.38, 0.045), (s * 0.22, 0.020), (s * 0.09, 0.055)], 0.008, 0.036, 0.024)
        st.tubo([(s * 0.285, 0.182), (s * 0.20, 0.165), (s * 0.135, 0.215), (s * 0.13, 0.33), (s * 0.19, 0.43)], 0.036, 0.030, 0.022)
        # il petto: file di foglie che scendono
        for j in range(5):
            riccio(st, s * 0.022, 0.440 - 0.082 * j, g(-1.02 - 0.05 * j), 0.135 - 0.010 * j, 0.062, 0.050 - 0.006 * j, 0.040, 0.30 * s, 0.38)
        for j in range(3):
            lobo(st, s * 0.085, 0.420 - 0.085 * j, g(-0.70), 0.105, 0.055, 0.034, 0.034, -0.25 * s)
    st.gonfia([(-0.12, 0.45), (-0.10, 0.26), (-0.055, 0.06), (0.0, 0.0), (0.055, 0.06), (0.10, 0.26), (0.12, 0.45)], 0.0, 0.040, 0.05)
    # la testa, coi capelli a ciocche che scendono sulla fronte
    st.uovo(0, 0.545, 0.098, 0.115, 0.045, 0.125)
    st.pieghe([[(-0.060, 0.560), (0.060, 0.560)]], 0.022, -0.012).pieghe([[(-0.026, 0.488), (0.026, 0.488)]], 0.012, -0.008)
    st.tubo([(0, 0.565), (0, 0.515)], 0.158, 0.012, 0.020)
    for x, z, a, l, w, p in ((-0.02, 0.665, 3.55, 0.135, 0.050, 0.5), (0.02, 0.665, -0.41, 0.135, 0.050, -0.5), (-0.01, 0.650, 3.95, 0.125, 0.052, 0.4), (0.01, 0.650, -0.81, 0.125, 0.052, -0.4), (-0.015, 0.655, 4.35, 0.095, 0.046, 0.5), (0.025, 0.655, -1.2, 0.090, 0.046, -0.5),
                             (0.0, 0.665, -1.60, 0.080, 0.042, 0.6), (-0.085, 0.60, 4.3, 0.14, 0.046, 0.35), (0.085, 0.60, -1.16, 0.14, 0.046, -0.35)):
        lobo(st, x, z, a, l, w, 0.092, 0.046, p)
    D["portale"] = st.pelle(3600)
    # foglie dritte dei due montanti del riquadro: x 0,08 di mezza larghezza, z 0-0,72
    st = Metri(-0.055, 0.055, 0.0, 0.72, 0.0062)
    for k in range(6):
        z = 0.02 + 0.115 * k
        for s in LAT:
            st.tubo([(s * 0.008, z), (s * 0.040, z + 0.030), (s * 0.044, z + 0.075)], 0.006, 0.018, 0.012)
        st.tubo([(0, z), (0, z + 0.10)], 0.016, 0.016, 0.010)
    D["montante"] = st.pelle(560)


# ---- ordine alto ---------------------------------------------------------------------------------------------------------------------
def cherubino(D):
    """sotto il davanzale delle finestre: testa riccia che esce da una coppa di foglie arricciate, volute in alto ai lati. z 0 = 11,07, alto 0,66."""
    st = Metri(-0.66, 0.66, -0.04, 0.68, 0.0066)
    for s in LAT:
        g = lambda a: a if s > 0 else math.pi - a
        st.gonfia([(0.0, 0.34), (s * 0.115, 0.36), (s * 0.155, 0.52), (s * 0.20, 0.575), (s * 0.33, 0.545), (s * 0.47, 0.545), (s * 0.49, 0.38), (s * 0.42, 0.235), (s * 0.31, 0.115), (s * 0.19, 0.045), (0.0, 0.02)][:: s], 0.0, 0.050, 0.06)
        spira(st, s * 0.500, 0.450, 0.100, s, 0.056, 0.042, 1.45, math.pi / 2)
        st.tubo([(s * 0.500, 0.550), (s * 0.40, 0.575), (s * 0.31, 0.545), (s * 0.25, 0.470)], 0.050, 0.034, 0.026)
        spira(st, s * 0.118, 0.108, 0.078, -s, 0.060, 0.034, 1.35, math.pi / 2)
        # frangia di penne lungo l'orlo di sotto
        for k in range(8):
            t = k / 7
            lobo(st, s * (0.435 - 0.255 * t), 0.330 - 0.235 * t - 0.035 * math.sin(math.pi * t), g(-0.55 - 0.70 * t), 0.088, 0.066, 0.004, 0.036, -0.25 * s)
        # due giri di foglie che si arricciano in fuori
        for x, z, a, l in ((0.375, 0.410, -0.95, 0.115), (0.330, 0.330, -1.05, 0.120), (0.262, 0.270, -1.20, 0.120), (0.185, 0.245, -1.35, 0.110)):
            riccio(st, s * x, z, g(a), l, 0.074, 0.040, 0.044, 0.45 * s)
        for x, z, a, l in ((0.335, 0.480, -0.55, 0.110), (0.255, 0.430, -0.75, 0.120), (0.195, 0.370, -1.00, 0.115), (0.115, 0.315, -1.30, 0.105), (0.042, 0.300, -1.50, 0.105)):
            riccio(st, s * x, z, g(a), l, 0.070, 0.054, 0.044, 0.45 * s)
        lobo(st, s * 0.165, 0.400, g(1.45), 0.190, 0.082, 0.040, 0.044, -0.12 * s)     # la foglia dritta accanto alla testa
        riccio(st, s * 0.215, 0.470, g(0.75), 0.110, 0.070, 0.046, 0.040, -0.35 * s)
        # capelli: ricci che incorniciano il viso
        for x, z, a, l, w, p in ((0.010, 0.640, -0.25, 0.105, 0.052, -0.55), (0.070, 0.605, -0.95, 0.105, 0.052, -0.30), (0.096, 0.530, -1.45, 0.105, 0.050, -0.25), (0.098, 0.455, -1.70, 0.090, 0.046, 0.35), (0.030, 0.655, -0.65, 0.080, 0.046, -0.4)):
            lobo(st, s * x, z, g(a), l, w, 0.072, 0.044, p * s)
    st.uovo(0, 0.500, 0.084, 0.122, 0.040, 0.112)
    st.pieghe([[(-0.054, 0.524), (0.054, 0.524)]], 0.022, -0.012).pieghe([[(-0.024, 0.440), (0.024, 0.440)]], 0.011, -0.009)
    st.tubo([(0, 0.530), (0, 0.474)], 0.138, 0.011, 0.020)
    st.uovo(0, 0.055, 0.032, 0.055, 0.012, 0.050)
    D["cherubino"] = st.pelle(3000)


def fastigio(D):
    """la cimasa a girali sopra la finestra: z 0 = 13,76 (sopra l'architrave), alta un metro."""
    st = Metri(-0.80, 0.80, 0.0, 1.05, 0.0072)
    r = random.Random(8)
    # fondo a schiena d'asino
    m = [(0.70, 0.02), (0.70, 0.23), (0.50, 0.27), (0.36, 0.36), (0.24, 0.45), (0.12, 0.58), (0.055, 0.70)]
    st.gonfia([(-x, z) for x, z in m] + [(0, 0.76)] + m[::-1], 0.0, 0.028, 0.02, False)
    for s in LAT:
        # la fila bassa di foglie arricciate
        for k, (x, z) in enumerate(((0.57, 0.075), (0.45, 0.070), (0.33, 0.075), (0.145, 0.085))):
            spira(st, s * x, z, 0.050, s * (-1) ** k, 0.026, 0.021, 1.0, 1.2)
        for x, z in ((0.54, 0.185), (0.44, 0.170), (0.38, 0.205)):
            fogliame(st, [(s * (x + 0.05), z - 0.01), (s * x, z + 0.02), (s * (x - 0.06), z - 0.02)], 0.055, 0.026, 0.030, 3, int(x * 100))
        # girali in mezzo
        spira(st, s * 0.155, 0.260, 0.068, -s, 0.034, 0.022, 1.2, 2.0 if s > 0 else 1.1)
        st.tubo([(s * 0.03, 0.05), (s * 0.13, 0.13), (s * 0.235, 0.14), (s * 0.265, 0.24)], 0.032, 0.022, 0.016)
        st.tubo([(s * 0.02, 0.30), (s * 0.05, 0.40), (s * 0.14, 0.41), (s * 0.22, 0.35), (s * 0.31, 0.34)], 0.032, 0.022, 0.015)
        fogliame(st, [(s * 0.03, 0.42), (s * 0.08, 0.48), (s * 0.15, 0.47)], 0.062, 0.030, 0.030, 3, 31)
        fogliame(st, [(s * 0.22, 0.27), (s * 0.30, 0.27), (s * 0.35, 0.30)], 0.055, 0.030, 0.030, 3, 33)
        for _ in range(7):
            x = r.uniform(0.05, 0.42)
            st.uovo(s * x, r.uniform(0.05, 0.40 - 0.45 * max(0, x - 0.2)), 0.022, 0.018, 0.026, 0.026)
        # il braccio che sale dalla voluta grande alla cima
        st.tubo([(s * 0.50, 0.265), (s * 0.36, 0.375), (s * 0.23, 0.475), (s * 0.125, 0.60), (s * 0.06, 0.73)], 0.030, 0.026, 0.024)
        for x, z, q in ((0.325, 0.470, 0.066), (0.120, 0.705, 0.074)):                                                                            # le mezze lune in cima ai riccioli
            st.uovo(s * x, z, q, q, 0.012, 0.062).pieghe([[(s * (x - 0.6 * q), z + 0.9 * q), (s * (x + 0.1 * q), z + 0.35 * q), (s * (x + 0.7 * q), z + 0.9 * q)]], 0.012, -0.018)
    st.tubo([(0, 0.62), (0, 0.80), (0, 0.90)], 0.024, 0.040, 0.020).uovo(0, 0.910, 0.046, 0.042, 0.010, 0.055).uovo(0, 0.12, 0.030, 0.075, 0.030, 0.040).uovo(0, 0.30, 0.024, 0.050, 0.034, 0.034)
    D["fastigio"] = st.pelle(3400)
    # pendaglio a esse di fianco alla mostra: z 0 in cima, lungo 0,44
    st = Metri(-0.075, 0.075, -0.45, 0.01, 0.0058)
    spira(st, 0.0, -0.075, 0.052, 1, 0.018, 0.019, 1.1, 1.0)
    st.tubo([(0.045, -0.10), (-0.02, -0.165), (0.035, -0.225), (0.0, -0.285)], 0.022, 0.026, 0.022)
    st.uovo(0, -0.165, 0.052, 0.030, 0.0, 0.034).uovo(0, -0.235, 0.050, 0.030, 0.0, 0.034)
    for k in range(6):
        a = 2 * math.pi * k / 6
        st.uovo(0.030 * math.cos(a), -0.375 + 0.036 * math.sin(a), 0.026, 0.020, 0.004, 0.034, a)
    st.uovo(0, -0.375, 0.022, 0.022, 0.02, 0.030)
    D["pendaglio"] = st.pelle(420)
    # il frontoncino della finestrella: lunetta a conchiglia, bracci a voluta, foglie e bocciolo; z 0 = 10,36
    st = Metri(-0.42, 0.42, 0.0, 0.68, 0.0062)
    p = [(0.255 * math.cos(math.pi * k / 10), 0.255 * math.sin(math.pi * k / 10)) for k in range(11)]
    st.tubo(p, 0.012, 0.022)
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        st.tubo([(0.075 * math.cos(a), 0.050 + 0.055 * math.sin(a)), (0.190 * math.cos(a), 0.025 + 0.180 * math.sin(a))], 0.010, 0.018, 0.028, 0.022)
    st.uovo(0, 0.050, 0.070, 0.045, 0.006, 0.045)
    for s in LAT:
        spira(st, s * 0.345, 0.225, 0.062, -s, 0.020, 0.022, 1.1, math.pi / 2)
        st.tubo([(s * 0.345, 0.287), (s * 0.20, 0.300), (s * 0.085, 0.345), (s * 0.035, 0.43), (s * 0.080, 0.545), (s * 0.150, 0.575)], 0.020, 0.028, 0.024)
        st.uovo(s * 0.150, 0.565, 0.040, 0.032, 0.010, 0.036)
        fogliame(st, [(s * 0.13, 0.35), (s * 0.20, 0.40), (s * 0.215, 0.44)], 0.075, 0.020, 0.035, 3, 41)
        fogliame(st, [(s * 0.17, 0.33), (s * 0.245, 0.345), (s * 0.265, 0.30)], 0.055, 0.020, 0.030, 3, 43)
    st.tubo([(0, 0.32), (0, 0.50)], 0.012, 0.030, 0.022).uovo(0, 0.565, 0.052, 0.080, 0.006, 0.050).uovo(0, 0.625, 0.024, 0.030, 0.010, 0.045)
    D["lunetta"] = st.pelle(1500)


def finestrone(D):
    # candelabra sulle paraste: x ±0,13, z 0-2,33
    st = Metri(-0.145, 0.145, 0.0, 2.36, 0.0074)
    st.tubo([(0, 0.02), (0, 2.30)], 0.006, 0.016, 0.014)
    for k, (z, s) in enumerate(((0.16, 1), (0.40, -1), (0.62, 1), (0.92, -1), (1.24, 1), (1.52, -1), (1.86, -1), (2.12, 1))):
        spira(st, s * 0.030, z, 0.072, s, 0.020, 0.023, 1.15, -math.pi / 2)
        fogliame(st, [(0, z - 0.09), (-s * 0.055, z - 0.02), (-s * 0.080, z + 0.05)], 0.062, 0.012, 0.030, 3, 50 + k)
        st.tubo([(0, z + 0.07), (-s * 0.045, z + 0.115), (-s * 0.085, z + 0.10)], 0.014, 0.019, 0.012)
    st.uovo(0, 1.70, 0.052, 0.034, 0.008, 0.036)
    D["candelabra"] = st.pelle(1700)
    # capitello delle paraste: cespo che sale, volute sotto l'abaco, dado con tre bottoni. z 0 = piede (14,20), alto 0,48, largo 0,44
    st = Metri(-0.24, 0.24, -0.02, 0.49, 0.0062)
    cespo(st, 0.0, 0.0, 0.31, 0.240, 0.020, 0.075, False)
    for s in LAT:
        st.uovo(s * 0.150, 0.185, 0.066, 0.066, 0.0, 0.055)
        spira(st, s * 0.150, 0.185, 0.060, -s, 0.032, 0.030, 1.25, math.pi / 2)
        st.uovo(s * 0.115, 0.385, 0.050, 0.048, 0.0, 0.056).uovo(s * 0.115, 0.385, 0.020, 0.018, 0.048, 0.018)
    st.uovo(0, 0.385, 0.034, 0.050, 0.0, 0.048)
    D["capitello"] = st.pelle(1100)
    # fregio a girali fra i capitelli, sopra l'arco: x ±0,62, z 0-0,24
    st = Metri(-0.64, 0.64, -0.01, 0.25, 0.0066)
    for s in LAT:
        for k in range(3):
            x = 0.16 + 0.19 * k
            spira(st, s * x, 0.120, 0.070, s * (-1) ** k, 0.018, 0.020, 1.15, math.pi / 2 * (-1) ** k)
            st.tubo([(s * (x - 0.10), 0.12 - 0.08 * (-1) ** k), (s * (x + 0.02), 0.12 + 0.085 * (-1) ** k), (s * (x + 0.10), 0.12 + 0.07 * (-1) ** k)], 0.014, 0.017, 0.012)
            st.uovo(s * (x + 0.095), 0.12 - 0.05 * (-1) ** k, 0.026, 0.020, 0.006, 0.028)
    st.uovo(0, 0.12, 0.045, 0.085, 0.006, 0.055)
    D["fregio"] = st.pelle(1300)
    # la chiave dell'arco: conchiglia di foglie che si arriccia in cima. z 0 = piede, alta 0,30
    st = Metri(-0.14, 0.14, -0.02, 0.32, 0.0062)
    cespo(st, 0.0, 0.0, 0.17, 0.28, 0.0, 0.080, False)
    D["chiave"] = st.pelle(360)
    # il pannocchione sotto il davanzale: due volute grandi col fogliame; z 0 = 10,62, alto 0,62
    st = Metri(-0.66, 0.66, -0.03, 0.66, 0.0070)
    for s in LAT:
        spira(st, s * 0.355, 0.300, 0.155, -s, 0.032, 0.040, 1.6, -math.pi / 2)
        st.tubo([(s * 0.355, 0.145), (s * 0.20, 0.155), (s * 0.10, 0.25), (s * 0.06, 0.40), (s * 0.02, 0.52)], 0.032, 0.036, 0.028)
        q = [(s * 0.20, 0.12), (s * 0.36, 0.055), (s * 0.52, 0.11), (s * 0.600, 0.26), (s * 0.575, 0.43), (s * 0.46, 0.555), (s * 0.30, 0.590), (s * 0.15, 0.52)]
        st.tubo(q, 0.018, 0.045, 0.026)
        st.gonfia([(s * 0.355 + 0.215 * math.cos(2 * math.pi * k / 14), 0.315 + 0.225 * math.sin(2 * math.pi * k / 14)) for k in range(14)], 0.0, 0.014, 0.03)
        for x, z, gi in ((0.575, 0.36, 0.95), (0.535, 0.46, 0.95), (0.445, 0.535, 0.9), (0.335, 0.560, 0.85), (0.225, 0.535, 0.75), (0.565, 0.235, 0.9)):
            a = math.atan2(0.30 - z, s * (0.355 - x)) + s * gi
            lobo(st, s * x, z, a, 0.150, 0.072, 0.014, 0.046, -0.9 * s)
        for x, z in ((0.50, 0.135), (0.40, 0.085), (0.29, 0.085)):
            lobo(st, s * x, z, math.pi / 2 + s * 0.9, 0.105, 0.050, 0.012, 0.034, -0.6 * s)
        fogliame(st, [(s * 0.17, 0.44), (s * 0.13, 0.35), (s * 0.15, 0.27)], 0.082, 0.026, 0.045, 4, 71)
        fogliame(st, [(s * 0.06, 0.14), (s * 0.13, 0.07), (s * 0.22, 0.03)], 0.080, 0.020, 0.040, 4, 73)
    st.gonfia([(-0.055, 0.60), (-0.05, 0.25), (-0.07, 0.10), (0.0, 0.0), (0.07, 0.10), (0.05, 0.25), (0.055, 0.60)], 0.0, 0.055, 0.045).pieghe([[(0, 0.58), (0, 0.04)]], 0.016, 0.018)
    D["pannocchia"] = st.pelle(3400)
    # le foglie dei due mensoloni: larghe 0,25, scendono 0,31
    st = Metri(-0.17, 0.17, -0.36, 0.03, 0.0062)
    cespo(st, 0.0, 0.0, 0.25, 0.31, 0.050, 0.110)
    D["foglione"] = st.pelle(620)
    # il mazzo di foglie che esce dall'urna come una fiamma: z 0 = orlo, alto 0,38
    st = Metri(-0.24, 0.24, -0.06, 0.42, 0.0066)
    st.gonfia([(-0.10, -0.04), (-0.15, 0.10), (-0.09, 0.25), (0.0, 0.34), (0.09, 0.25), (0.15, 0.10), (0.10, -0.04)], 0.0, 0.055, 0.05)
    for s in LAT:
        g = lambda a: a if s > 0 else math.pi - a
        for x, z, a, l in ((0.05, -0.02, 0.62, 0.175), (0.05, 0.07, 0.85, 0.165), (0.03, 0.16, 1.05, 0.150), (0.015, 0.06, 1.25, 0.170)):
            riccio(st, s * x, z, g(a), l, 0.082, 0.045, 0.050, -0.50 * s, 0.46)
    riccio(st, 0.0, 0.10, math.pi / 2, 0.265, 0.095, 0.070, 0.050, 0.10, 0.44)
    D["mazzo"] = st.pelle(1000)
    # foglie che fasciano il ventre dell'urna, larghe 0,34, alte 0,40
    st = Metri(-0.21, 0.21, -0.01, 0.42, 0.0066)
    for s in LAT:
        g = lambda a: a if s > 0 else math.pi - a
        for x, z, a, l in ((0.03, 0.02, 0.75, 0.165), (0.05, 0.11, 0.95, 0.155), (0.06, 0.20, 1.10, 0.140), (0.02, 0.24, 1.20, 0.130)):
            riccio(st, s * x, z, g(a), l, 0.086, 0.006, 0.046, -0.45 * s, 0.46)
    riccio(st, 0.0, 0.01, math.pi / 2, 0.30, 0.110, 0.030, 0.046, 0.0, 0.46)
    D["ventre"] = st.pelle(900)
    # la grande voluta che regge l'urna: larga 0,40, alta 0,46 (si stira), tre giri
    st = Metri(-0.23, 0.23, -0.23, 0.23, 0.0062)
    st.uovo(0, 0, 0.212, 0.212, 0.0, 0.016)
    spira(st, 0, 0, 0.182, -1, 0.012, 0.036, 2.6, math.pi / 2, 0.55)
    D["ovale"] = st.pelle(700)


def scindi(pezzo, raggio, quota=0.42):
    """divide una scultura in due: le facce in vista e quelle in fondo agli incavi (più basse di `quota` volte la cima che hanno vicino)."""
    v, f = np.array(pezzo[0], float), pezzo[1]
    c = np.array([v[list(q)].mean(0) for q in f])
    alto = v[:, 2].max()
    su = np.zeros(len(c))
    for i in range(0, len(c), 400):
        d2 = ((c[i:i + 400, None, :2] - v[None, :, :2]) ** 2).sum(2)
        su[i:i + 400] = np.where(d2 < raggio * raggio, v[None, :, 2], 0.0).max(1)
    fondo = (c[:, 2] < quota * su) & (su > alto * 0.22)
    out = []
    for scelta in (~fondo, fondo):
        q = [list(t) for t, si in zip(f, scelta) if si]
        usa = sorted({i for t in q for i in t})
        n = {k: i for i, k in enumerate(usa)}
        out.append(([tuple(v[k]) for k in usa], [[n[i] for i in t] for t in q]))
    return tuple(out)


def catalogo(D):
    """tutte le sculture, ognuna già divisa in (parti in vista, incavi)."""
    for f in (moduli, rosetta, nicchia, portale, cherubino, fastigio, finestrone):
        f(D)
    r = {"gola": 0.30, "ovolo": 0.22, "fiore": 0.026, "spina": 0.026, "torta": 0.026, "rosetta": 0.030}
    q = {"fastigio": 0.60, "cherubino": 0.52, "mensola": 0.50, "lunetta": 0.50, "ovale": 0.62, "mazzo": 0.50, "ventre": 0.50, "foglione": 0.45, "portale": 0.48, "palmetta": 0.50}
    return {k: scindi(p, r.get(k, 0.045), q.get(k, 0.42)) for k, p in D.items()}
