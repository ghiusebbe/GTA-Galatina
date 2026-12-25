"""
Rilievi di Santa Maria della Grazia a Galatina: la Madonna col Bambino dell'ovale, i due angeli coi cartigli, i due stemmi, le testine alate, le campanule
dei festoni, i capitelli con la frutta e le teste agli spigoli. Contorni e profondità letti a mano incrociando due foto (Tools/sorgenti/galatina_grazia/
misure.json) e gonfiati a strati: nessun pixel entra nel modello. Gli angeli, che nel vero hanno il busto scoperto, qui portano una tunica corta.
Le scritte dei cartigli sono solo segni: nelle foto si leggono a pezzi. Usato da galatina_grazia.py.
"""
import math

import statue
from gallipoli_san_domenico_figure import lobo, moduli, rosetta, spira
from nardo_carmine_figure import Metri, unisci
from scultura import scolpisci

LAT = (-1, 1)
VISO = "folla_donna_03"


def ricci(r, quanti=11, d=0.0, seme=0):
    """capelli mossi attorno a una testa alta 2r col centro nell'origine: ciocche per scolpisci."""
    q = [("u", (0, 0.22 * r, -0.22 * r), (0.92 * r, 0.88 * r, 0.86 * r))]
    for giro, (k, e, s) in enumerate(((1.00, 0.08, 0.30), (0.90, 0.46, 0.26), (0.68, 0.74, 0.22))):
        m = quanti - 2 * giro
        for i in range(m):
            a = -0.62 + (math.pi + 1.24) * (i + 0.25 * (giro % 2)) / (m - 1)
            if giro == 2 and not 0.5 < a < 2.64:
                continue
            f = 1 + 0.09 * math.sin(4.7 * i + 2.1 * giro + seme)
            q.append(("u", (0.90 * r * k * f * math.cos(a), r * (0.14 + 0.92 * k * f * math.sin(a)), r * e + d), (r * s, r * s * 0.85, r * 0.30)))
    return q


def testina(nome, alto, giro, giu, tris=520, seme=0):
    """testa riccia di bambino, centro nell'origine."""
    v = statue.testa(VISO, alto, giro, giu, 0, tris)
    v = [(x * 1.10, z * (0.95 if z < 0 else 1.0), d) for x, z, d in v[0]], v[1]
    return unisci(v, scolpisci("gzf_ricci_" + nome, ricci(alto / 2, 11, 0.0, seme), alto * 0.040, int(tris * 0.9), 1))


def sposta(pezzo, x, z, d, k=1.0, s=1, giro=0.0):
    c, e = math.cos(giro), math.sin(giro)
    return [(x + s * k * (a * c - b * e), z + k * (a * e + b * c), d + k * h) for a, b, h in pezzo[0]], [q[::s] for q in pezzo[1]]


# ---- pezzi piccoli ripetuti --------------------------------------------------------------------------------------------------------------
def campanula(D):
    """campanula che pende: tre petali aperti in basso, il gambo in cima. Origine all'attacco, alta 0,20, larga 0,17."""
    st = Metri(-0.10, 0.10, -0.22, 0.02, 0.0052)
    st.uovo(0, -0.095, 0.070, 0.090, 0.0, 0.066)
    for s in LAT:
        lobo(st, s * 0.026, -0.015, -math.pi / 2 + s * 0.16, 0.195, 0.112, 0.022, 0.052, -s * 0.05)
    lobo(st, 0.0, -0.030, -math.pi / 2, 0.165, 0.080, 0.050, 0.048, 0.0)
    st.tubo([(0, 0.010), (0, -0.045)], 0.020, 0.022, 0.030)
    D["campanula"] = st.pelle(260)
    st = Metri(-0.10, 0.10, -0.10, 0.10, 0.0060)              # bocciolo arricciato sopra la fila
    for k in range(5):
        a = 0.5 + 2 * math.pi * k / 5
        lobo(st, 0.012 * math.cos(a), 0.012 * math.sin(a), a, 0.080, 0.070, 0.010, 0.035, 0.35)
    st.uovo(0, 0, 0.032, 0.032, 0.030, 0.045)
    D["bocciolo"] = st.pelle(300)


def frutta(D):
    """mazzo di frutta dei capitelli: pere, mele, grappoli d'uva e foglie. Largo 1, alto 0,42; origine in basso al centro."""
    st = Metri(-0.54, 0.54, -0.03, 0.46, 0.0085)
    st.gonfia([(-0.50, 0.02), (0.50, 0.02), (0.52, 0.26), (0.30, 0.38), (0.0, 0.33), (-0.30, 0.38), (-0.52, 0.26)], 0.0, 0.045, 0.10)
    for x, z, rx, rz, d, g in ((-0.42, 0.13, 0.075, 0.095, 0.05, 0.3), (-0.29, 0.10, 0.080, 0.075, 0.07, 0.0), (-0.36, 0.28, 0.095, 0.065, 0.06, 0.4), (-0.20, 0.27, 0.090, 0.060, 0.07, -0.3), (0.30, 0.10, 0.075, 0.085, 0.07, -0.2),
                               (0.43, 0.15, 0.075, 0.090, 0.05, -0.3), (0.22, 0.27, 0.095, 0.062, 0.07, 0.35), (0.38, 0.30, 0.090, 0.060, 0.06, -0.4), (0.02, 0.33, 0.090, 0.055, 0.05, 0.1), (-0.10, 0.06, 0.055, 0.050, 0.05, 0.0)):
        st.uovo(x, z, rx, rz, d, 0.085, g)
    for r in range(4):                                       # grappolo in mezzo
        for k in range(5 - r):
            st.uovo(0.050 * (k - (4 - r) / 2) + 0.03, 0.215 - 0.052 * r, 0.030, 0.030, 0.075 + 0.006 * r, 0.045)
    for s in LAT:
        lobo(st, s * 0.30, 0.18, math.pi / 2 - s * 1.2, 0.17, 0.10, 0.045, 0.045, 0.0)
    D["frutta"] = st.pelle(1500)


def valva(D):
    """conchiglia in cima ai capitelli: costole a ventaglio, orlo smerlato. Origine in basso al centro, larga 0,40, alta 0,36."""
    st = Metri(-0.23, 0.23, -0.02, 0.40, 0.0070)
    st.gonfia([(-0.17, 0.02), (0.17, 0.02), (0.205, 0.22), (0.13, 0.33), (0.0, 0.365), (-0.13, 0.33), (-0.205, 0.22)], 0.0, 0.055, 0.05)
    for k in range(7):
        u = (k - 3) / 3
        st.tubo([(u * 0.135, 0.02), (u * 0.150, 0.16), (u * 0.185, 0.335 - 0.085 * u * u)], 0.045, 0.020, 0.026, 0.085)
    st.tubo([(-0.17, 0.025), (0, 0.010), (0.17, 0.025)], 0.05, 0.022)
    D["valva"] = st.pelle(520)


def foglia_larga(D):
    """foglia d'acanto arricciata, per volute e chiavi: attacco nell'origine, scende di 1 (si scala)."""
    st = Metri(-0.55, 0.55, -1.08, 0.05, 0.022)
    st.gonfia([(0.30, 0.0), (0.44, -0.20), (0.38, -0.34), (0.50, -0.48), (0.36, -0.62), (0.38, -0.82), (0.0, -1.0), (-0.38, -0.82), (-0.36, -0.62), (-0.50, -0.48), (-0.38, -0.34), (-0.44, -0.20), (-0.30, 0.0)], 0.0, 0.17, 0.25)
    st.pieghe([[(0, 0), (0, -0.95)]] + [[(s * 0.05, -0.75 + 0.22 * k), (s * 0.42, -0.62 + 0.22 * k)] for s in LAT for k in range(3)], 0.07, 0.06, 0.05)
    st.uovo(0, -0.92, 0.26, 0.10, 0.07, 0.18)
    D["foglia"] = st.pelle(300)


def cherubini(D):
    """testina alata ai lati della porta (z 0 = 4,00: alta 0,88) e testina più larga in chiave all'arco."""
    st = Metri(-0.30, 0.30, 0.0, 0.72, 0.0062)
    st.gonfia([(-0.245, 0.60), (-0.275, 0.45), (-0.225, 0.29), (-0.10, 0.215), (0.10, 0.215), (0.225, 0.29), (0.275, 0.45), (0.245, 0.60), (0.17, 0.62), (0.13, 0.52), (0.0, 0.56), (-0.13, 0.52), (-0.17, 0.62)], 0.0, 0.055, 0.05)
    for s in LAT:
        st.tubo([(s * 0.165, 0.590), (s * 0.225, 0.630), (s * 0.262, 0.540), (s * 0.255, 0.420), (s * 0.190, 0.300), (s * 0.090, 0.240)], 0.045, 0.034, 0.018)
        for k in range(7):                                  # le penne, a ventaglio verso il centro in basso
            u = k / 6
            st.tubo([(s * (0.215 - 0.185 * u), 0.555 - 0.045 * u), (s * (0.215 - 0.180 * u), 0.420 - 0.060 * u), (s * (0.140 - 0.120 * u), 0.300 - 0.065 * u)], 0.040, 0.021, 0.014)
    st.gonfia([(-0.115, 0.545), (0.115, 0.545), (0.125, 0.48), (0.0, 0.435), (-0.125, 0.48)], 0.045, 0.060, 0.05)
    for s, x in ((-1, -0.055), (0, 0.0), (1, 0.055)):        # il ricciolo di foglie sotto
        lobo(st, x * 0.5, 0.235, -math.pi / 2 + 0.35 * s, 0.150, 0.080, 0.050, 0.060, 0.2 * s)
    st.uovo(0.0, 0.105, 0.045, 0.040, 0.075, 0.060)
    D["cherubino"] = unisci(st.pelle(1700), sposta(testina("cher", 0.245, 8, 2, 420), 0.0, 0.690, 0.115))

    st = Metri(-0.36, 0.36, -0.26, 0.26, 0.0068)              # in chiave: ali corte dritte in su
    for s in LAT:
        st.gonfia([(s * 0.06, -0.10), (s * 0.10, 0.02), (s * 0.24, 0.16), (s * 0.325, 0.205), (s * 0.315, 0.09), (s * 0.255, -0.05), (s * 0.16, -0.17), (s * 0.05, -0.19)], 0.0, 0.060, 0.045)
        for k in range(6):
            u = k / 5
            lobo(st, s * (0.075 + 0.035 * u), -0.150 + 0.110 * u, (0.30 + 0.42 * u) if s > 0 else math.pi - 0.30 - 0.42 * u, 0.215 + 0.045 * u, 0.050, 0.030, 0.036, 0.10 * s)
    st.gonfia([(-0.105, -0.10), (0.105, -0.10), (0.09, -0.20), (0.0, -0.235), (-0.09, -0.20)], 0.03, 0.075, 0.05)
    D["chiave"] = unisci(st.pelle(1300), sposta(testina("chia", 0.255, 6, 6, 480, 2), 0.0, 0.035, 0.115))


# ---- l'ovale -----------------------------------------------------------------------------------------------------------------------------
def madonna(D):
    """mezza figura della Madonna col Bambino in braccio, sopra quattro cherubini fra le nuvole. Coordinate della facciata, z meno 6,44; d dal fondo dell'ovale."""
    Z = 6.44
    q = [("u", (0.09, 0.34, 0.09), (0.215, 0.235, 0.100)), ("u", (0.10, 0.16, 0.09), (0.20, 0.17, 0.10)), ("c", (0.075, 0.42, 0.14), (0.065, 0.55, 0.20), 0.060, 0.050)]
    q += [("c", (0.24, 0.40, 0.12), (0.41, 0.20, 0.15), 0.070, 0.080), ("c", (0.41, 0.20, 0.15), (0.10, 0.22, 0.30), 0.072, 0.040), ("c", (0.10, 0.22, 0.30), (0.02, 0.26, 0.33), 0.036, 0.030)]      # braccio verso il Bambino
    q += [("c", (-0.06, 0.42, 0.12), (-0.30, 0.24, 0.15), 0.070, 0.085), ("c", (-0.30, 0.24, 0.15), (-0.19, 0.27, 0.29), 0.070, 0.038), ("c", (-0.19, 0.27, 0.29), (-0.10, 0.25, 0.31), 0.034, 0.026)]
    for k in range(5):                                       # il lembo del manto che gira sotto il Bambino
        q += statue.catena([(-0.36 + 0.02 * k, 0.16 - 0.016 * k, 0.10 + 0.012 * k), (-0.28, 0.035 - 0.012 * k, 0.17 + 0.014 * k), (-0.10, 0.000 - 0.006 * k, 0.20 + 0.012 * k), (0.06, 0.080 + 0.020 * k, 0.17 + 0.012 * k)], 0.030, 0.034)
    q += [("u", (0.09, -0.08, 0.02), (0.29, 0.24, 0.085)), ("u", (-0.16, -0.02, 0.02), (0.20, 0.16, 0.10))]
    for k in range(8):                                       # la veste sotto, a pieghe che si aprono fino alle nuvole
        x = -0.03 + 0.055 * k
        q += statue.catena([(0.10 + 0.55 * (x - 0.10), 0.14, 0.12), (x, 0.03, 0.11), (x + 0.06 * (k - 3.5) / 3, -0.13, 0.095), (x + 0.12 * (k - 3.5) / 3, -0.27, 0.075)], 0.022, 0.034)
    for k in range(3):                                       # il manto raccolto sul braccio, che ricade a sinistra
        q += statue.catena([(-0.36 + 0.03 * k, 0.17, 0.10), (-0.40 + 0.05 * k, 0.03, 0.12), (-0.36 + 0.07 * k, -0.12, 0.09)], 0.028, 0.036)
    for k in range(4):                                       # pieghe del manto sulla spalla e sulla manica
        q += statue.catena([(0.18 + 0.02 * k, 0.47 - 0.02 * k, 0.15), (0.31 + 0.012 * k, 0.36 - 0.035 * k, 0.175), (0.34 + 0.02 * k, 0.23 - 0.045 * k, 0.215)], 0.013, 0.017)
        q += statue.catena([(-0.02, 0.44 - 0.045 * k, 0.185), (0.09, 0.40 - 0.045 * k, 0.200), (0.20, 0.43 - 0.045 * k, 0.180)], 0.009, 0.010)
    q += statue.catena([(0.155, 0.70, 0.13), (0.180, 0.60, 0.10), (0.200, 0.48, 0.12)], 0.050, 0.060)                    # il velo che scende sulla spalla
    q += statue.catena([(-0.03, 0.70, 0.13), (-0.045, 0.60, 0.11), (-0.04, 0.50, 0.13)], 0.040, 0.045)
    corpo = scolpisci("gzf_madonna", q, 0.0098, 4200, 1)
    velo = scolpisci("gzf_velo", [("u", (0, 0.035, -0.030), (0.108, 0.118, 0.100)), ("u", (0, 0.090, 0.012), (0.090, 0.060, 0.072))]
                     + [("c", (s * 0.098, 0.030, 0.012), (s * 0.106, -0.105, -0.010), 0.021, 0.032) for s in LAT] + [("c", (s * 0.012, 0.108, 0.082), (s * 0.090, 0.045, 0.050), 0.018, 0.022) for s in LAT], 0.0088, 620, 1)
    viso = statue.testa(VISO, 0.215, -14, 8, 0, 900)
    pezzi = [corpo, sposta(viso, 0.060, 0.635, 0.265), sposta(velo, 0.066, 0.640, 0.255)]
    # il Bambino, in piedi sul braccio, con una vestina corta
    b = [("u", (-0.215, 0.405, 0.275), (0.085, 0.115, 0.075)), ("u", (-0.205, 0.285, 0.290), (0.092, 0.085, 0.080)), ("c", (-0.215, 0.49, 0.29), (-0.215, 0.53, 0.31), 0.042, 0.040)]
    b += [("c", (-0.235, 0.24, 0.31), (-0.255, 0.115, 0.33), 0.048, 0.032), ("c", (-0.255, 0.115, 0.33), (-0.250, 0.005, 0.29), 0.032, 0.022), ("c", (-0.250, 0.0, 0.29), (-0.262, -0.025, 0.335), 0.021, 0.016)]
    b += [("c", (-0.165, 0.25, 0.32), (-0.125, 0.150, 0.36), 0.048, 0.034), ("c", (-0.125, 0.150, 0.36), (-0.150, 0.040, 0.32), 0.030, 0.021)]
    b += [("c", (-0.285, 0.455, 0.28), (-0.365, 0.475, 0.32), 0.032, 0.025), ("c", (-0.365, 0.475, 0.32), (-0.425, 0.565, 0.35), 0.024, 0.019), ("u", (-0.430, 0.580, 0.36), (0.026, 0.030, 0.020))]
    b += [("c", (-0.145, 0.45, 0.29), (-0.055, 0.410, 0.29), 0.032, 0.024)]
    for k in range(5):
        b += statue.catena([(-0.270 + 0.028 * k, 0.42, 0.335), (-0.285 + 0.036 * k, 0.32, 0.365), (-0.300 + 0.045 * k, 0.215, 0.355)], 0.008, 0.014)
    pezzi += [scolpisci("gzf_bimbo", b, 0.0082, 2200, 1), sposta(testina("bimbo", 0.190, -8, -4, 520, 1), -0.215, 0.605, 0.330)]
    # le nuvole coi cherubini
    st = Metri(-0.58, 0.60, 5.68 - Z, 6.30 - Z, 0.0080)
    st.gonfia([(-0.47, -0.36), (-0.36, -0.60), (-0.15, -0.71), (0.12, -0.72), (0.36, -0.62), (0.50, -0.40), (0.42, -0.27), (0.20, -0.30), (0.0, -0.25), (-0.22, -0.30), (-0.38, -0.24)], 0.0, 0.085, 0.12)
    for x, z, rx, rz, d in ((-0.34, -0.58, 0.10, 0.065, 0.05), (-0.20, -0.66, 0.11, 0.055, 0.06), (0.02, -0.67, 0.12, 0.050, 0.06), (0.22, -0.63, 0.11, 0.055, 0.05), (0.38, -0.53, 0.09, 0.065, 0.04)):
        st.uovo(x, z, rx, rz, d, 0.075)
    for c, z, apre in ((-0.315, -0.43, 1), (0.345, -0.39, -1), (0.012, -0.44, 0)):           # ali: ventagli di penne sotto e accanto alle teste
        for s in LAT:
            for k in range(5):
                a = -0.25 - 0.26 * k
                lobo(st, c + s * 0.050, z - 0.035, a if s > 0 else math.pi - a, 0.185 - 0.012 * k, 0.052, 0.055 + 0.006 * k, 0.040, -0.12 * s)
    for s in LAT:
        st.gonfia([(s * 0.05, -0.30), (s * 0.13, -0.215), (s * 0.23, -0.240), (s * 0.20, -0.330), (s * 0.12, -0.400)], 0.09, 0.055, 0.04)
        st.pieghe([[(s * 0.08, -0.30), (s * 0.21, -0.26)], [(s * 0.10, -0.345), (s * 0.20, -0.30)]], 0.014, 0.014)
    pezzi.append(st.pelle(3000))
    for x, z, d, alto, giro, giu, piega in ((-0.315, -0.405, 0.185, 0.215, 22, 0, 0.10), (0.012, -0.405, 0.185, 0.200, -6, 10, -0.15), (0.345, -0.365, 0.180, 0.200, 20, 4, 0.05), (-0.130, -0.595, 0.140, 0.165, 0, 6, 0.1),
                                             (0.125, -0.600, 0.140, 0.165, -12, 6, -0.1)):
        pezzi.append(sposta(testina(f"ang{x:.2f}", alto, giro, giu, 380, int(abs(x) * 20)), x, z, d, 1.0, 1, piega))
    D["madonna"] = unisci(*pezzi)


# ---- gli angeli seduti sul cornicione ----------------------------------------------------------------------------------------------------
def ala():
    """ala spiegata verso destra, in rilievo: attacco nell'origine, tre file di penne sovrapposte sotto l'osso. Larga 0,56, scende di 0,62."""
    st = Metri(-0.10, 0.66, -0.74, 0.22, 0.0095)
    st.gonfia([(-0.05, 0.02), (0.06, 0.13), (0.24, 0.15), (0.40, 0.04), (0.52, -0.22), (0.58, -0.56), (0.44, -0.58), (0.30, -0.46), (0.14, -0.34), (-0.02, -0.22)], 0.0, 0.030, 0.05)
    for fila, (n, lung, w, d) in enumerate(((9, 0.44, 0.095, 0.022), (8, 0.27, 0.085, 0.040), (7, 0.15, 0.075, 0.056))):
        for k in range(n):
            u = k / (n - 1)
            x, z = 0.02 + 0.40 * u, 0.02 + 0.09 * math.sin(math.pi * min(1, 1.25 * u)) - 0.10 * u * u
            lobo(st, x, z, -1.62 + 0.42 * u, lung * (0.72 + 0.42 * u), w, d, 0.034, 0.10)
    st.tubo([(-0.03, -0.02), (0.08, 0.115), (0.23, 0.130), (0.37, 0.045), (0.46, -0.10)], 0.055, 0.046, 0.026)
    return st.pelle(900)


def gira(pezzo, a, x, z, d, s=1, k=1.0):
    """ruota un rilievo attorno alla verticale (a > 0 = il lato destro va indietro) e lo mette a posto; s = -1 lo specchia."""
    c, e = math.cos(a), math.sin(a)
    return [(x + s * k * (p * c + h * e), z + k * q, d + k * (h * c - p * e)) for p, q, h in pezzo[0]], [f[::s] for f in pezzo[1]]


def angelo(D, nome, s, testa_, spalle, alto, basso, gambe, giro):
    """angelo seduto in tunica corta. s = da che parte sta (-1 sinistra); alto = gomito e mano verso lo stemma; basso = gomito e mano verso l'esterno."""
    tx, tz, td = testa_
    (sax, saz, sad), (sbx, sbz, sbd) = spalle               # a = verso l'esterno, b = verso lo stemma
    mx, mz, md = (sax + sbx) / 2, (saz + sbz) / 2, (sad + sbd) / 2
    q = [("u", (mx, mz - 0.10, md), (0.190, 0.165, 0.130)), ("u", (mx - s * 0.01, mz - 0.28, md + 0.01), (0.165, 0.18, 0.130)), ("u", (mx - s * 0.02, mz - 0.46, md + 0.02), (0.215, 0.13, 0.165))]
    q += [("c", (mx, mz + 0.01, md), (tx, tz - 0.08, td - 0.03), 0.075, 0.058), ("c", (sax, saz, sad), (sbx, sbz, sbd), 0.076, 0.076)]
    braccia = []
    for (x, z, d), (g, m) in (((sax, saz, sad), basso), ((sbx, sbz, sbd), alto)):
        braccia += [("c", (x, z, d), g, 0.062, 0.050), ("c", g, m, 0.050, 0.031), ("u", m, (0.044, 0.030, 0.038))]
        mezzo = tuple(i + 0.50 * (j - i) for i, j in zip((x, z, d), g))
        q += [("c", (x, z, d), mezzo, 0.078, 0.082)] + statue.catena([(mezzo[0] - 0.04, mezzo[1] - 0.05, mezzo[2] + 0.05), mezzo, (mezzo[0] + 0.03, mezzo[1] + 0.05, mezzo[2] + 0.05)], 0.034, 0.030)
        v = 1 if m[0] > g[0] else -1
        for k in range(4):                                   # le dita
            braccia += statue.catena([(m[0] + v * 0.01, m[1] + 0.012 * (k - 1.5), m[2] + 0.012), (m[0] + v * 0.045, m[1] - 0.004 + 0.013 * (k - 1.5), m[2] + 0.034), (m[0] + v * 0.066, m[1] - 0.026 + 0.012 * (k - 1.5), m[2] + 0.026)], 0.0110, 0.0085)
    anca = [(mx + o * 0.090, mz - 0.49, md + 0.04) for o in (s, -s)]
    pelle = []
    for a, (g, c, p) in zip(anca, gambe):
        q += [("c", a, g, 0.112, 0.094)]
        q += statue.catena([(g[0], g[1] + 0.01, g[2]), (g[0], g[1] - 0.10, g[2] - 0.02)], 0.094, 0.092)                # l'orlo della tunica sul ginocchio
        pelle += [("c", g, c, 0.074, 0.046), ("u", ((2 * g[0] + c[0]) / 3, (2 * g[1] + c[1]) / 3 - 0.06, (2 * g[2] + c[2]) / 3 - 0.02), (0.068, 0.12, 0.070)), ("c", c, p, 0.044, 0.030), ("u", p, (0.040, 0.026, 0.042))]
        for k in range(3):                                   # pieghe che girano sulla coscia
            u = 0.25 + 0.28 * k
            b = tuple(i + u * (j - i) for i, j in zip(a, g))
            q += statue.catena([(b[0] - 0.09, b[1] - 0.03, b[2] + 0.04), (b[0], b[1] + 0.085, b[2] + 0.055), (b[0] + 0.09, b[1] - 0.05, b[2] + 0.04)], 0.018, 0.013)
    q += [("u", ((gambe[0][0][0] + gambe[1][0][0]) / 2, mz - 0.56, md + 0.10), (0.15, 0.085, 0.12))]
    for k in range(6):                                       # pieghe dal petto alla cintura
        x = mx + 0.055 * (k - 2.5)
        q += statue.catena([(x * 1.0, mz + 0.02, md + 0.080), (x + 0.004 * k, mz - 0.13, md + 0.128 - 0.25 * abs(x - mx)), (mx + 0.036 * (k - 2.5), mz - 0.30, md + 0.128)], 0.013, 0.017)
    for k in range(5):                                       # la scollatura
        a = math.pi * (0.12 + 0.76 * k / 4)
        if k:
            q.append(("c", (mx + 0.085 * math.cos(b), mz + 0.075 - 0.075 * math.sin(b), md + 0.080 + 0.02 * math.sin(b)), (mx + 0.085 * math.cos(a), mz + 0.075 - 0.075 * math.sin(a), md + 0.080 + 0.02 * math.sin(a)), 0.016, 0.016))
        b = a
    q += statue.catena([(mx - 0.155, mz - 0.32, md + 0.05), (mx, mz - 0.33, md + 0.145), (mx + 0.155, mz - 0.32, md + 0.05)], 0.022, 0.022)          # la cintura
    lato = gambe[1][0]
    for k in range(6):                                       # il lembo che ricade verso lo stemma
        q += statue.catena([(mx - s * 0.12, mz - 0.40 - 0.03 * k, md + 0.06), (lato[0] - s * (0.17 - 0.004 * k), mz - 0.52 - 0.040 * k, md + 0.13), (lato[0] - s * 0.03, lato[1] - 0.02 - 0.03 * k, lato[2])], 0.030, 0.026)
    corpo = scolpisci("gzf_" + nome, q, 0.0118, 4300, 1)
    nudo = scolpisci("gzf_g" + nome, pelle + braccia, 0.0098, 2000, 1)
    capo = unisci(statue.testa(VISO, 0.250, giro, 4, 0, 1000), scolpisci("gzf_c" + nome, ricci(0.125, 13, 0.0, 3) + [("u", (o * 0.108, -0.050 - 0.05 * k, -0.045), (0.038, 0.040, 0.040)) for o in LAT for k in range(3)], 0.0095, 900, 1))
    D[nome] = unisci(corpo, nudo, gira(D["ala"], 0.55, mx + s * 0.06, mz + 0.05, md - 0.13, s), gira(D["ala"], 0.95, mx - s * 0.06, mz + 0.05, md - 0.13, -s, 0.86), sposta(capo, tx, tz, td))


def angeli(D):
    D["ala"] = ala()
    angelo(D, "angelo1", -1, (-1.375, 8.905, 0.545), ((-1.555, 8.690, 0.485), (-1.250, 8.700, 0.455)), ((-1.105, 8.770, 0.480), (-0.965, 8.905, 0.520)), ((-1.735, 8.500, 0.530), (-1.915, 8.355, 0.610)),
           (((-1.795, 8.175, 0.610), (-1.800, 7.820, 0.530), (-1.805, 7.735, 0.600)), ((-1.600, 8.215, 0.720), (-1.610, 7.795, 0.670), (-1.625, 7.690, 0.750))), 6)
    angelo(D, "angelo2", 1, (1.365, 8.930, 0.535), ((1.565, 8.700, 0.470), (1.245, 8.700, 0.490)), ((1.120, 8.640, 0.560), (0.980, 8.605, 0.630)), ((1.740, 8.480, 0.520), (1.930, 8.400, 0.600)),
           (((1.790, 8.180, 0.620), (1.815, 7.800, 0.560), (1.820, 7.700, 0.630)), ((1.400, 8.210, 0.730), (1.520, 7.810, 0.700), (1.560, 7.690, 0.780))), -10)


# ---- stemmi ------------------------------------------------------------------------------------------------------------------------------
def corona(st, z, r, alto, punte, d):
    """corona vista di fronte: fascia con la doppia fila di perle, punte a foglia che si allargano, rosette in cima."""
    st.gonfia([(-r * 0.84, z - 0.01), (0, z - 0.045), (r * 0.84, z - 0.01), (r * 0.92, z + 0.110), (0, z + 0.080), (-r * 0.92, z + 0.110)], d, 0.085, 0.035)
    st.tubo([(-r * 0.86, z + 0.002), (0, z - 0.032), (r * 0.86, z + 0.002)], d + 0.075, 0.022).tubo([(-r * 0.92, z + 0.100), (0, z + 0.070), (r * 0.92, z + 0.100)], d + 0.070, 0.020)
    for k in range(9):
        u = -0.84 + 0.21 * k
        st.uovo(u * r, z + 0.055 - 0.032 * (1 - u * u), 0.020, 0.018, d + 0.085, 0.026)
    for k in range(punte):
        u = -1 + 2 * k / (punte - 1)
        x0, x1, c, t = u * r * 0.82, u * r * 1.06, z + 0.095 - 0.03 * (1 - u * u), z + alto - 0.03 * (1 - u * u)
        st.tubo([(x0, c), ((x0 + x1) / 2, c + 0.45 * alto), (x1, t)], d + 0.040, 0.036, 0.026)
        for s in LAT:
            lobo(st, (x0 + x1) / 2, c + 0.20 * alto, math.pi / 2 - s * 0.75, 0.115, 0.055, d + 0.035, 0.040, 0.3 * s, False)
        for a in range(5):
            b = 2 * math.pi * a / 5 + 0.3
            st.uovo(x1 + 0.044 * math.cos(b), t + 0.044 * math.sin(b), 0.034, 0.034, d + 0.045, 0.050)
        st.uovo(x1, t, 0.022, 0.022, d + 0.08, 0.040)


def stemmi(D):
    # sopra il portale: cartoccio con quattro quarti e la corona; origine (0; 9,08), sporge di 0,45 dal muro
    st = Metri(-0.56, 0.56, -0.62, 0.66, 0.0070)
    st.gonfia([(-0.30, 0.30), (-0.27, 0.05), (-0.30, -0.25), (-0.18, -0.48), (0, -0.56), (0.18, -0.48), (0.30, -0.25), (0.27, 0.05), (0.30, 0.30), (0, 0.34)], 0.0, 0.215, 0.20)
    st.pieghe([[(0, 0.30), (0, -0.44)]], 0.022, 0.024, 0.02).pieghe([[(-0.25, -0.02), (0.25, -0.02)]], 0.022, 0.024, 0.02)
    f = 0.212
    for p in ([(-0.13, 0.25), (-0.13, 0.10)], [(-0.17, 0.215), (-0.09, 0.215)], [(-0.19, 0.075), (-0.13, 0.110), (-0.07, 0.075), (-0.06, 0.030)], [(-0.18, 0.030), (-0.08, 0.030)]):        # croce sul monte
        st.tubo(p, f, 0.018, 0.014)
    st.tubo([(0.13 + 0.085 * math.cos(a), 0.14 + 0.085 * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(13))], f, 0.014)
    st.uovo(0.13, 0.13, 0.045, 0.050, f, 0.030)
    for k in range(5):
        st.tubo([(0.13, 0.13), (0.13 + 0.07 * math.cos(1.0 + 0.55 * k), 0.13 + 0.07 * math.sin(1.0 + 0.55 * k))], f + 0.012, 0.010)
    for x, z, a, l in ((-0.12, -0.10, 0.4, 0.09), (-0.12, -0.10, 2.4, 0.09), (-0.14, -0.20, -0.6, 0.11), (-0.13, -0.24, 3.6, 0.08), (0.12, -0.08, -2.0, 0.13), (0.14, -0.10, -1.4, 0.12), (0.10, -0.20, -1.2, 0.12), (0.17, -0.20, -1.9, 0.11)):
        lobo(st, x, z, a, l, 0.045, f - 0.012, 0.035, 0.2)
    st.tubo([(-0.20, 0.31), (-0.33, 0.37), (-0.43, 0.32)], 0.13, 0.045, 0.040).tubo([(0.20, 0.31), (0.33, 0.37), (0.43, 0.32)], 0.13, 0.045, 0.040)
    for s in LAT:                                            # volute in alto e in basso, fogliami in mezzo
        spira(st, s * 0.405, 0.245, 0.105, -s, 0.115, 0.036, 1.5, math.pi / 2)
        st.tubo([(s * 0.36, 0.17), (s * 0.31, 0.05), (s * 0.32, -0.10)], 0.105, 0.048, 0.050)
        spira(st, s * 0.385, -0.175, 0.090, s, 0.100, 0.034, 1.4, -math.pi / 2)
        st.tubo([(s * 0.42, -0.27), (s * 0.36, -0.42), (s * 0.20, -0.52), (s * 0.06, -0.55)], 0.075, 0.055, 0.040)
        for k in range(4):
            a = -0.5 - 0.35 * k
            lobo(st, s * (0.34 - 0.03 * k), -0.28 - 0.055 * k, a if s > 0 else math.pi - a, 0.125, 0.058, 0.06, 0.055, 0.25 * s)
    corona(st, 0.380, 0.360, 0.235, 5, 0.10)
    D["stemma"] = st.pelle(5200)

    # sopra il finestrone: scudo ovale con due braccia incrociate e la corona alta; origine (0,02; 19,32), base a -0,75
    st = Metri(-0.60, 0.60, -0.78, 0.80, 0.0082)
    st.gonfia([(-0.30, 0.20), (-0.36, -0.05), (-0.30, -0.38), (-0.12, -0.60), (0, -0.68), (0.12, -0.60), (0.30, -0.38), (0.36, -0.05), (0.30, 0.20), (0.0, 0.29)], 0.0, 0.140, 0.14)
    orlo = [(-0.27, 0.17), (-0.32, -0.05), (-0.26, -0.33), (-0.10, -0.52), (0, -0.56), (0.10, -0.52), (0.26, -0.33), (0.32, -0.05), (0.27, 0.17)]
    st.tubo(orlo, 0.135, 0.030)
    st.tubo([(-0.20, 0.14), (0.18, -0.18)], 0.150, 0.036, 0.030).tubo([(0.20, 0.14), (-0.18, -0.18)], 0.138, 0.036, 0.030)
    for s in LAT:
        st.uovo(s * 0.19, -0.185, 0.048, 0.044, 0.14, 0.045)
        for k in range(3):
            st.uovo(s * (0.06 + 0.07 * k), -0.25 - 0.03 * (k % 2), 0.036, 0.032, 0.138, 0.036)
        spira(st, s * 0.445, 0.140, 0.105, -s, 0.080, 0.042, 1.4, math.pi / 2)
        st.tubo([(s * 0.40, 0.04), (s * 0.40, -0.10), (s * 0.44, -0.22)], 0.080, 0.050, 0.045)
        spira(st, s * 0.440, -0.275, 0.080, s, 0.080, 0.036, 1.3, math.pi / 2)
        st.tubo([(s * 0.43, -0.36), (s * 0.33, -0.52), (s * 0.16, -0.66), (s * 0.10, -0.75)], 0.070, 0.042, 0.050)
        for k in range(4):
            a = -0.9 - 0.30 * k
            lobo(st, s * (0.33 - 0.055 * k), -0.38 - 0.075 * k, a if s > 0 else math.pi - a, 0.135, 0.060, 0.060, 0.050, 0.2 * s)
        lobo(st, s * 0.04, -0.60, -math.pi / 2 + s * 0.35, 0.15, 0.09, 0.09, 0.05, 0.1 * s)
    st.uovo(0, 0.235, 0.075, 0.075, 0.13, 0.060)
    corona(st, 0.350, 0.400, 0.330, 6, 0.09)
    D["stemma_alto"] = st.pelle(5200)


# ---- finestrone --------------------------------------------------------------------------------------------------------------------------
def fastigio(D):
    """metà destra della cimasa del finestrone (z meno 18,00): la voluta grande col bottone, il nastro che sale, l'arco che torna indietro e il canestro di foglie."""
    st = Metri(0.12, 2.0, -0.02, 1.06, 0.0090)
    st.tubo([(0.22, 0.24), (0.26, 0.09), (0.42, 0.045), (0.62, 0.09), (0.82, 0.24), (0.93, 0.44), (0.92, 0.62), (0.82, 0.74), (0.70, 0.70)], 0.090, 0.062, 0.050)      # la C bassa che sostiene la mensola
    st.tubo([(0.99, 0.80), (0.86, 0.885), (0.72, 0.875), (0.62, 0.79), (0.63, 0.68), (0.72, 0.63)], 0.110, 0.070, 0.045)
    for k in range(5):                                       # squame sul riccio in alto
        a = 0.25 + 0.55 * k
        lobo(st, 0.80 + 0.13 * math.cos(a), 0.77 + 0.11 * math.sin(a), a + 1.9, 0.115, 0.090, 0.150, 0.050, 0.2)
    st.tubo([(1.20, 0.90), (1.27, 0.84), (1.38, 0.62)], 0.110, 0.090, 0.050)                      # la foglia che scappa in su
    st.tubo([(1.02, 0.76), (1.16, 0.63), (1.27, 0.46), (1.38, 0.30), (1.47, 0.24)], 0.120, 0.062, 0.055)
    for k in range(5):
        lobo(st, 1.09 + 0.075 * k, 0.76 - 0.095 * k, -0.95, 0.13, 0.115, 0.165, 0.045, 0.0)
    spira(st, 1.555, 0.165, 0.185, -1, 0.115, 0.060, 1.55, math.pi / 2)
    st.uovo(1.555, 0.175, 0.095, 0.095, 0.10, 0.140)
    st.gonfia([(0.84, 0.03), (1.36, 0.03), (1.30, 0.22), (1.12, 0.34), (0.96, 0.30)], 0.0, 0.050, 0.08)
    for x, z, a in ((0.92, 0.10, 1.9), (1.02, 0.16, 1.5), (1.12, 0.10, 1.6), (1.22, 0.15, 1.2), (1.28, 0.06, 1.0), (1.00, 0.04, 1.8), (1.14, 0.22, 1.5), (0.98, 0.26, 1.9), (1.20, 0.04, 1.4)):
        lobo(st, x, z, a, 0.125, 0.075, 0.045, 0.050, 0.15)
    D["fastigio"] = st.pelle(3600)
    st = Metri(-0.26, 0.26, -0.02, 0.44, 0.0085)              # la conchiglietta sotto la mensola in mezzo
    st.gonfia([(-0.20, 0.0), (0.20, 0.0), (0.24, 0.38), (-0.24, 0.38)], 0.0, 0.055, 0.05)
    for k in range(7):
        a = -1.05 + 0.35 * k
        lobo(st, 0.10 * math.sin(a), 0.10, math.pi / 2 - a, 0.20, 0.07, 0.055, 0.045, 0.0)
    st.uovo(0, 0.09, 0.055, 0.050, 0.09, 0.06)
    D["mensolina"] = st.pelle(560)


def volutina(D):
    """la voluta accanto al finestrone (lato destro): riccio grande in alto, corpo a squame, riccio piccolo in basso. Origine (1,80; 15,2)."""
    st = Metri(-0.30, 0.32, -0.62, 0.62, 0.0070)
    st.gonfia([(-0.21, 0.43), (-0.10, 0.54), (0.08, 0.53), (0.20, 0.38), (0.215, 0.14), (0.150, -0.10), (0.115, -0.28), (0.150, -0.42), (0.02, -0.49), (-0.06, -0.38), (-0.075, -0.10), (-0.045, 0.12), (-0.15, 0.22), (-0.22, 0.33)], 0.0, 0.030, 0.03)
    st.tubo([(-0.10, 0.52), (0.08, 0.52), (0.195, 0.38), (0.205, 0.14), (0.140, -0.10), (0.070, -0.28), (0.075, -0.42)], 0.030, 0.026, 0.018)
    st.tubo([(-0.04, 0.16), (-0.055, -0.10), (-0.045, -0.34), (0.010, -0.44)], 0.030, 0.018, 0.016)
    spira(st, -0.065, 0.375, 0.135, 1, 0.035, 0.030, 1.6, math.pi / 2)
    spira(st, 0.060, -0.420, 0.062, -1, 0.030, 0.020, 1.3, 0.0)
    for r in range(6):
        for k in range(2):
            st.uovo(0.050 + 0.055 * k - 0.010 * r, 0.21 - 0.065 * r - 0.030 * k, 0.030, 0.034, 0.026, 0.030)
    D["volutina"] = st.pelle(900)
    st = Metri(-0.30, 0.30, -0.02, 0.26, 0.0062)              # i fregetti in basso: due ricci e una foglia
    spira(st, -0.175, 0.080, 0.070, 1, 0.015, 0.022, 1.3, math.pi / 2)
    st.tubo([(-0.24, 0.10), (-0.26, 0.20)], 0.015, 0.020, 0.014).tubo([(-0.12, 0.02), (0.0, 0.03), (0.06, 0.10)], 0.012, 0.020, 0.016)
    spira(st, 0.110, 0.130, 0.055, -1, 0.015, 0.018, 1.2, math.pi)
    for a in (0.2, 0.9, 1.6):
        lobo(st, 0.13, 0.05, a, 0.115, 0.055, 0.010, 0.030, 0.2)
    D["fregetto"] = st.pelle(520)


# ---- teste agli spigoli dei capitelli ----------------------------------------------------------------------------------------------------
def spigoli(D):
    """testa di putto che sporge dallo spigolo, sul cartoccio con la voluta: guarda verso l'esterno (qui: di fronte). Origine in basso (z 19,00), alta 1,12."""
    q = []
    for k in range(4):                                       # il cartoccio: nastri che si arricciano
        u = k / 3
        q += statue.catena([(-0.20 + 0.03 * k, 0.60 - 0.10 * k, -0.04), (0.0, 0.62 - 0.12 * k, 0.17 - 0.03 * u), (0.21 - 0.03 * k, 0.57 - 0.10 * k, -0.04)], 0.058, 0.052)
    for k in range(14):
        a = 2 * math.pi * k / 11
        r = 0.140 * (1 - 0.055 * k)
        b = 2 * math.pi * (k + 1) / 11
        q.append(("c", (r * math.cos(a), 0.125 + r * math.sin(a), 0.10), (r * math.cos(b), 0.125 + r * math.sin(b), 0.10), 0.036, 0.034))
    q += [("c", (0.0, 0.24, 0.06), (0.0, 0.34, 0.12), 0.105, 0.085), ("c", (0.0, 0.62, 0.09), (0.0, 0.78, 0.17), 0.090, 0.066), ("c", (0, 0.10, 0.0), (0, 0.85, 0.0), 0.10, 0.10)]
    for s in LAT:
        q += statue.catena([(s * 0.10, 0.92, 0.02), (s * 0.17, 0.80, 0.04), (s * 0.15, 0.66, 0.06)], 0.045, 0.040)
    D["spigolo"] = unisci(scolpisci("gzf_spigolo", q, 0.0135, 1300, 1), sposta(testina("spig", 0.300, 0, 6, 560, 5), 0.0, 0.900, 0.210))


def catalogo(D):
    G = {}
    moduli(G)
    rosetta(G)
    for k in ("ovolo", "rosetta", "gola"):
        D[k] = G[k]
    for f in (campanula, frutta, valva, foglia_larga, cherubini, madonna, angeli, stemmi, fastigio, volutina, spigoli):
        f(D)
    D["rosa"], D["frutta_"] = statue.alleggerisci(D["rosetta"], 230), statue.alleggerisci(D["frutta"], 620)
    return D
