# -*- coding: utf-8 -*-
"""Gilerra Saturnu 500 (voce 523): moto italiana del 1952 col monocilindrico tutto a vista, fatta da zero.

Niente disegno: misure lette su sei foto intere della stessa moto (Gilera Saturno Sport, Museo Nicolis di Villafranca,
museonicolis.com/en/gilera-saturno-sport) con Tools/foto_veicolo.py. I punti segnati stanno in gilerra_saturnu_foto.json, i contorni
dei pezzi letti sulle foto raddrizzate in gilerra_saturnu_profili.json. Le foto sono solo riferimento: non sono nel progetto.
Scheda: interasse 1,47 m, 68 x 103 cm, gomme 3.00-19 e 3.25-19 (gilera-saturno.com, it.wikipedia).

Stimati (nelle foto non si vedono): il lato interno dei carter, quello che c'è sotto il serbatoio, il cavalletto alzato (nelle foto è giù).
Tolti: scritte e stemmi. Cambiato: il portatarga è largo quanto la targa del gioco.

  blender -b --python Modelli/officina/gilerra_saturnu.py -- <cartella>      prova
  blender -b --python Modelli/officina/gilerra_saturnu.py                    zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit_moto import (OfficinaMoto, alette, asta, blocco, bollo, catena, curva, coperchio, dado, fila, loft, molla, parafango,  # noqa: E402
                      piastra, profili, ruota_a_raggi, sella, serbatoio, specchia, tornio, tubo_curvo, vite)

PASSO, RA, RD = 1.470, 0.318, 0.328
DAV, DIE = (0, -PASSO / 2, RA), (0, PASSO / 2, RD)
P = profili("gilerra_saturnu")
off = OfficinaMoto("gilerra_saturnu", (0.70, 0.05, 0.04))
B = off.bm
NERO, LUCIDO, FUSO = "plastica", "cerchione", "alluminio"          # telaio; coperchi lucidati; fusioni opache


def due(fai, *a, **k):
    """Lo stesso pezzo a sinistra e a destra."""
    for v in (1, -1):
        fai(v, *a, **k)


def a_x(nome, x):
    """I punti (y, z) di un profilo messi alla larghezza x."""
    return [(x, y, z) for y, z in P[nome]]


# ---------------------------------------------------------------- ruote
MOZZO_A = [(-0.052, 0.024), (-0.056, 0.050), (-0.056, 0.086), (-0.051, 0.103), (-0.043, 0.114), (-0.038, 0.119), (-0.026, 0.119), (-0.024, 0.113), (-0.013, 0.113), (-0.011, 0.119), (0.001, 0.119), (0.003, 0.113), (0.014, 0.113), (0.016, 0.119), (0.036, 0.119), (0.043, 0.111), (0.043, 0.095)]
MOZZO_D = [(-0.058, 0.090), (-0.058, 0.104), (-0.052, 0.106), (-0.043, 0.106), (-0.041, 0.100), (-0.031, 0.100), (-0.029, 0.106), (-0.019, 0.106), (-0.017, 0.100), (-0.006, 0.100), (0.004, 0.075), (0.034, 0.050), (0.040, 0.062), (0.050, 0.062), (0.053, 0.056), (0.053, 0.026)]
ruota_a_raggi(off, "Wheel_F", DAV, RA, 0.041, 0.2536, 0.0275, 0.116, 0.046, 40, 36, 0.0016, 2, LUCIDO, LUCIDO, 0.034, MOZZO_A)
ruota_a_raggi(off, "Wheel_R", DIE, RD, 0.044, 0.2536, 0.0275, 0.062, 0.050, 40, 36, 0.0016, 2, LUCIDO, LUCIDO, 0.034, MOZZO_D)


def fori(nome, c, x, r, n, verso, grande=0.0042):
    """I fori scuri del tamburo, dove passano i raggi."""
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        bollo(B(nome, "interni"), (x, c[1] + r * math.cos(a), c[2] + r * math.sin(a)), (verso, 0, 0), grande)


fori("Wheel_F", DAV, 0.0425, 0.1045, 20, 1)
fori("Wheel_F", DAV, -0.0520, 0.1015, 20, -1)
fori("Wheel_R", DIE, 0.0530, 0.0545, 20, 1)
tornio(B("Wheel_R", "ferro"), [(-0.066, 0.096), (-0.066, 0.110), (-0.060, 0.110), (-0.060, 0.096)], DIE, lati=36, tappi=False)      # corona
for i in range(8):
    a = 2 * math.pi * i / 8
    vite(B("Wheel_R", "ferro"), (-0.066, DIE[1] + 0.102 * math.cos(a), DIE[2] + 0.102 * math.sin(a)), (-1, 0, 0), 0.005, 0.003, 6)

# ---------------------------------------------------------------- telaio
T = B("Telaio", NERO)
tubo_curvo(T, [(0, -0.322, 0.862)] + [(0, y, z) for y, z in P["tubo_ant"]], 0.0180, 10, 1)
asta(T, [((0, -0.247, 0.372), 0.018, 0.016), ((0, -0.2655, 0.335), 0.037, 0.0045), ((0, -0.2580, 0.2476), 0.037, 0.0045), ((0, -0.2525, 0.190), 0.037, 0.0045)], 0.3)      # in fondo il tubo è schiacciato a piastra
C0, C1 = P["cannotto"]
kit.tubo(T, (0, C0[0], C0[1]), (0, C1[0], C1[1]), 0.0180, 12)
AS = (Vector((0, *C1)) - Vector((0, *C0))).normalized()
for q, r, h in ((-0.004, 0.0275, 0.016), (0.236, 0.0275, 0.016), (0.254, 0.0310, 0.024)):                                   # coppe dei cuscinetti
    tornio(T, [(q, r * 0.9), (q + 0.003, r), (q + h - 0.003, r), (q + h, r * 0.9)], (0, *C0), AS, 16)
piastra(T, [(-0.275, 0.880), (-0.330, 0.840), (-0.322, 0.780), (-0.302, 0.770), (-0.270, 0.840)], -0.007, 0.007, 0.002, 1)     # fazzoletto
tornio(T, [(-0.006, 0.0075), (-0.006, 0.0140), (0.006, 0.0140), (0.006, 0.0075), (-0.006, 0.0075)], (0, -0.331, 0.647), (1, 0, 0), 14, tappi=False)
asta(T, [((0, -0.296, 0.648), 0.006, 0.007), ((0, -0.319, 0.647), 0.006, 0.006)])
asta(T, [((0, -0.300, 0.700), 0.006, 0.007), ((0, -0.338, 0.690), 0.006, 0.006)])
kit.tubo(B("Telaio", "cromo"), (-0.012, -0.339, 0.690), (0.012, -0.339, 0.690), 0.0078, 8)
tubo_curvo(T, [(0, -0.285, 0.880), (0, -0.10, 0.862), (0, 0.10, 0.805), (0, 0.20, 0.725)], 0.016, 8, 2)      # sotto il serbatoio
due(lambda v: tubo_curvo(T, [(v * x, y, z) for x, (y, z) in zip((0.105, 0.105, 0.105, 0.103, 0.100, 0.098, 0.097, 0.096, 0.096, 0.095, 0.092, 0.086, 0.080), P["telaio_alto"])], 0.0140, 8, 1))
due(lambda v: tubo_curvo(T, [(v * x, y, z) for x, (y, z) in zip((0.088, 0.090, 0.094), P["telaio_dietro"][:3])], 0.0075, 6, 1))
due(lambda v: asta(T, [((v * 0.094, 0.752, 0.6765), 0.006, 0.0085), ((v * 0.094, 0.735, 0.6770), 0.009, 0.0125), ((v * 0.096, 0.700, 0.6780), 0.012, 0.0145), ((v * 0.104, 0.650, 0.6790), 0.013, 0.0150), ((v * 0.106, 0.610, 0.6800), 0.012, 0.0140)]))
due(lambda v: dado(B("Telaio", "cromo"), (v * 0.102, *P["telaio_dietro"][3]), (v, 0, 0), 0.0095, 0.007))
tubo_curvo(T, [(0, y, z) for y, z in P["tubo_sella"]], 0.0150, 10, 1)
kit.tubo(T, (-0.092, 0.402, 0.672), (0.092, 0.402, 0.672), 0.013, 8)
kit.tubo(T, (-0.080, 0.262, 0.262), (0.080, 0.262, 0.262), 0.013, 8)
kit.tubo(T, (-0.090, 0.326, 0.374), (0.090, 0.326, 0.374), 0.016, 8)
blocco(T, [(0.300, 0.400), (0.345, 0.398), (0.352, 0.362), (0.330, 0.352), (0.290, 0.350)], 0.108, 0.004, 1)
due(lambda v: dado(B("Telaio", "cromo"), (v * 0.110, 0.328, 0.375), (v, 0, 0), 0.0125, 0.009))
due(lambda v: piastra(B("Telaio", FUSO), P["piastra_ant"], v * 0.026, v * 0.032, 0.002, 1))
due(lambda v: fila(dado, B("Telaio", "cromo"), a_x("dadi_piastra", v * 0.032), (v, 0, 0), 0.0065, 0.006))
due(lambda v: tornio(B("Telaio", "interni"), [(0, 0.0075), (0.0008, 0.0075)], (v * 0.032, *P["foro_piastra"][0]), (v, 0, 0), 10))
# forcellone, perno della ruota dietro
due(lambda v: tubo_curvo(T, [(v * x, y, z) for x, (y, z) in zip((0.095, 0.100, 0.106, 0.110, 0.112), P["forcellone"])], 0.0135, 8, 1))
due(lambda v: tubo_curvo(T, [(v * x, y, z) for x, (y, z) in zip((0.094, 0.098, 0.102, 0.102), P["puntone"])], 0.0100, 6, 1))
due(lambda v: piastra(T, P["piastra_ruota"], v * 0.092, v * 0.110, 0.004, 1))
due(lambda v: dado(B("Telaio", "cromo"), (v * 0.110, 0.736, 0.326), (v, 0, 0), 0.0130, 0.010))
due(lambda v: tubo_curvo(B("Telaio", "cromo"), [(v * 0.108, 0.760, 0.321), (v * 0.108, 0.805, 0.317)], 0.0035, 6, 1))
due(lambda v: dado(B("Telaio", "cromo"), (v * 0.108, 0.803, 0.317), (0, 1, 0), 0.0065, 0.005))
kit.tubo(B("Telaio", "ferro"), (-0.108, 0.735, 0.328), (0.108, 0.735, 0.328), 0.0085, 8)
# ammortizzatori
AM = P["ammort"]


def ammortizzatore(v):
    x = v * 0.150
    pt = [Vector((x, *q)) for q in AM]
    asse = (pt[7] - pt[0]).normalized()
    tornio(T, [(0.000, 0.012), (0.006, 0.024), (0.012, 0.0285), ((pt[2] - pt[0]).length, 0.0285), ((pt[2] - pt[0]).length + 0.001, 0.022)], pt[0], asse, 16)
    tornio(B("Telaio", "cromo"), [((pt[2] - pt[0]).length - 0.004, 0.0265), ((pt[4] - pt[0]).length - 0.004, 0.0265), ((pt[4] - pt[0]).length, 0.0280), ((pt[5] - pt[0]).length + 0.002, 0.0270), ((pt[5] - pt[0]).length + 0.003, 0.018)], pt[0], asse, 16)
    tornio(T, [((pt[4] - pt[0]).length, 0.0205), ((pt[7] - pt[0]).length - 0.016, 0.0195), ((pt[7] - pt[0]).length + 0.012, 0.017)], pt[0], asse, 12)
    for q in (Vector((x, 0.6198, 0.679)), Vector((x, 0.6660, 0.334))):
        kit.tubo(T, (v * 0.095, q.y, q.z), (x + v * 0.018, q.y, q.z), 0.0145, 10)
        dado(B("Telaio", "cromo"), (x + v * 0.018, q.y, q.z), (v, 0, 0), 0.0130, 0.010)


due(ammortizzatore)
# cavalletto alzato, pedane, freno a pedale
due(lambda v: tubo_curvo(T, [(v * 0.060, 0.255, 0.190), (v * 0.070, 0.330, 0.158), (v * 0.082, 0.430, 0.140), (v * 0.092, 0.520, 0.143), (v * 0.118, 0.545, 0.150)], 0.0105, 7, 2))
asta(T, [((0, 0.290, 0.170), 0.066, 0.010), ((0, 0.335, 0.153), 0.074, 0.010)], 0.2)
due(lambda v: dado(B("Telaio", "cromo"), (v * 0.092, 0.262, 0.203), (v, 0, 0), 0.0130, 0.009))
due(lambda v: kit.tubo(T, (v * 0.055, 0.262, 0.203), (v * 0.092, 0.262, 0.203), 0.0185, 12))
tubo_curvo(T, [(-0.080, 0.150, 0.215), (-0.120, 0.105, 0.232), (-0.158, 0.075, 0.268), (-0.170, 0.066, 0.281)], 0.0075, 7, 2)
tubo_curvo(T, [(0.095, 0.215, 0.215), (0.130, 0.150, 0.235), (0.165, 0.080, 0.275), (0.190, 0.072, 0.287)], 0.0075, 7, 2)
for x, y, z, v in ((-0.170, 0.060, 0.281, -1), (0.198, 0.0725, 0.288, 1)):
    tornio(B("Telaio", "gomma"), [(0, 0.0150), (0.004, 0.0180), (0.012, 0.0180), (0.016, 0.0165), (0.090, 0.0165), (0.094, 0.0190), (0.104, 0.0190), (0.108, 0.0160)], (x, y, z), (v, -0.05, 0), 12)
FR = [(0.134, y, z) for y, z in P["freno_ped"]]
asta(T, [(p, a, b) for p, a, b in zip(FR, (0.022, 0.018, 0.010, 0.010, 0.010, 0.010, 0.010), (0.004, 0.006, 0.010, 0.0115, 0.0115, 0.0115, 0.012))])
kit.tubo(T, (0.080, 0.262, 0.262), (0.150, 0.262, 0.262), 0.0180, 12)

# ---------------------------------------------------------------- motore: carter
CR = B("Motore", FUSO)
blocco(CR, P["carter"], 0.060, 0.016, 2, 0.012)
blocco(CR, P["pancia"], 0.068, 0.026, 3, 0.021)                    # la coppa dell'olio sporge più del resto
tornio(CR, [(0, 0.074), (0.004, 0.074), (0.050, 0.072), (0.058, 0.0745)], (0, -0.034, 0.415), (0, 0, 1), 20)                # collo sotto il cilindro
asta(CR, [((-0.050, 0.0020, 0.320), 0.012, 0.030), ((-0.050, 0.0010, 0.285), 0.012, 0.020), ((-0.049, 0.0005, 0.262), 0.009, 0.014), ((-0.046, 0.0000, 0.244), 0.003, 0.006)])
coperchio(CR, P["semicoperchio"], [(-0.035, 1), (0.070, 1), (0.078, 0.8)])
kit.tubo(CR, (-0.030, 0.092, 0.468), (0.050, 0.092, 0.468), 0.020, 12)
LU = B("Motore", LUCIDO)
coperchio(LU, P["primaria"], [(0.080, 1), (0.1300, 1), (0.1335, 0.985), (0.1335, 0.900), (0.1420, 0.865), (0.1510, 0.77), (0.1555, 0.60), (0.1570, 0.36)], P["mozzo_primaria"][0])
tornio(LU, [(0, 0.0215), (0.006, 0.0215), (0.008, 0.019)], (0.1565, *P["mozzo_primaria"][0]), (1, 0, 0), 16)
tornio(B("Motore", "ferro"), [(0, 0.0125), (0.007, 0.0125), (0.009, 0.010)], (0.1640, *P["mozzo_primaria"][0]), (1, 0, 0), 6)
fila(vite, B("Motore", "ferro"), a_x("viti_primaria", 0.1325), (1, 0, 0), 0.0048, 0.0045)
coperchio(LU, P["cambio"], [(-0.030, 1), (-0.0790, 1), (-0.0825, 0.975)])
coperchio(LU, P["distribuzione"], [(-0.030, 1), (-0.0990, 1), (-0.1035, 0.97)])
fila(vite, B("Motore", "ferro"), a_x("viti_cambio", -0.0820), (-1, 0, 0), 0.0050, 0.0030)
fila(vite, B("Motore", "ferro"), a_x("viti_distr", -0.1030), (-1, 0, 0), 0.0048, 0.0030)
tornio(LU, [(0, 0.0245), (0.006, 0.0230), (0.011, 0.0180), (0.0145, 0.0100), (0.0155, 0.003)], (-0.1025, *P["cupola"][0]), (-1, 0, 0), 18)
tornio(LU, [(0, 0.024), (0.005, 0.022)], (-0.084, 0.0845, 0.412), (-1, 0, 0), 16)
for y, z in ((0.0890, 0.484), (0.1310, 0.485)):                    # sfiati a cupola sopra il cambio
    tornio(B("Motore", "cromo"), [(-0.012, 0.0120), (0.012, 0.0120), (0.019, 0.0095), (0.0225, 0.0045)], (0.036, y, z), (0, 0, 1), 10)
tornio(B("Motore", "ferro"), [(0, 0.0185), (0.004, 0.0190), (0.008, 0.0150)], (0.0840, *P["tappo_olio"][0]), (1, 0, -0.1), 14)
tornio(LU, [(0, 0.0205), (0.007, 0.0205), (0.009, 0.0185)], (0.0820, *P["tappo_scarico"][0]), (1, 0, 0), 16)
tornio(B("Motore", "cromo"), [(0, 0.0135), (0.009, 0.0135), (0.011, 0.0110)], (0.0905, *P["tappo_scarico"][0]), (1, 0, 0), 6)
for y in (-0.085, -0.028, 0.035, 0.098, 0.157):                     # viti della coppa
    for x in (-0.030, 0.074):
        vite(B("Motore", "ferro"), (x, y, 0.180), (0, 0, -1), 0.0060, 0.005, 6)
for y, z in P["dadi_carter_ant"]:
    kit.tubo(B("Motore", "ferro"), (-0.022, y, z), (0.022, y, z), 0.0065, 6)
for v in (1, -1):
    kit.tubo(LU, (0.085, *P["attacco_post"][0]), (0.098, *P["attacco_post"][0]), 0.011, 12) if v > 0 else None

# ---------------------------------------------------------------- motore: cilindro e testa
CIL = (0, -0.034, 0)
NC = B("Motore", NERO)
tornio(NC, [(0.473, 0.074), (0.488, 0.074), (0.4885, 0.055), (0.574, 0.055)], CIL, (0, 0, 1), 20)
FA = [((zb + za) / 2, (ya - yb) / 2) for (ya, za), (yb, zb) in zip(P["alette_b_a"], P["alette_b_b"])]
alette(NC, CIL, FA[:7], 0.0042, 22, 0.053)
alette(CR, CIL, FA[7:], 0.0042, 22, 0.055)
OM = B("Motore", "ferro")                                           # fra un'aletta e l'altra resta scuro
tornio(OM, [(0.570, 0.057), (0.668, 0.057)], CIL, (0, 0, 1), 18)
tornio(CR, [(0.666, 0.072), (0.690, 0.072)], (0, -0.040, 0), (0, 0, 1), 16)
alette(CR, (0, -0.048, 0), [(z, (0.090, 0.106 - 0.004 * i)) for i, (y, z) in enumerate(P["alette_testa"])], 0.0046, 22, 0.045)
for i in range(5):                                                 # cinque tiranti attorno al cilindro
    a = math.pi / 2 + 2 * math.pi * i / 5
    x, y = 0.067 * math.sin(a), CIL[1] + 0.067 * math.cos(a)
    kit.tubo(B("Motore", "cromo"), (x, y, 0.488), (x, y, 0.572), 0.0030, 6)
    kit.tubo(B("Motore", "cromo"), (x, y, 0.4885), (x, y, 0.507), 0.0052, 6)
kit.tubo(NC, (-0.064, -0.0405, 0.488), (-0.064, -0.0405, 0.573), 0.0170, 12)                                                  # astine delle punterie
kit.tubo(CR, (-0.071, -0.0405, 0.573), (-0.071, -0.0405, 0.672), 0.0190, 12)
# condotti: scarico davanti, aspirazione dietro
tornio(OM, [(0, 0.030), (0.060, 0.0295)], (0, -0.075, 0.6270), (-0.10, -1, 0), 16)
tornio(CR, [(0.056, 0.0320), (0.083, 0.0325), (0.087, 0.0300)], (0, -0.075, 0.6270), (-0.10, -1, 0), 16)
tornio(OM, [(0, 0.030), (0.036, 0.027)], (0, 0.005, 0.6235), (0, 1, 0), 14)
tornio(CR, [(0.030, 0.0285), (0.040, 0.026), (0.062, 0.0225), (0.066, 0.0225), (0.066, 0.0275), (0.074, 0.0275)], (0, 0.005, 0.6235), (0, 1, 0), 14)
# scatola dei bilancieri
piastra(CR, P["rocker"], 0.030, -0.0960, 0.002, 1)
piastra(LU, P["rocker"], -0.0955, -0.0995, 0.0015, 1)
piastra(CR, P["rocker_a"], 0.0, 0.0970, 0.002, 1)
piastra(CR, P["rocker_b"], 0.0, 0.0970, 0.002, 1)
piastra(LU, P["rocker_a"], 0.0965, 0.1010, 0.0015, 1)
piastra(LU, P["rocker_b"], 0.0965, 0.1010, 0.0015, 1)
fila(vite, B("Motore", "ferro"), a_x("viti_rocker", -0.0995), (-1, 0, 0), 0.0052, 0.0032)
fila(vite, B("Motore", "ferro"), a_x("viti_rocker_sx", 0.1010), (1, 0, 0), 0.0052, 0.0032)
CA = P["candela"]
tornio(B("Motore", "ferro"), [(0, 0.0105), (0.012, 0.0105)], (0.046, -0.0365, 0.6250), (0.45, 0, 0.9), 6)
tornio(B("Motore", "bianco_auto"), [(0, 0.0075), (0.017, 0.0065)], (0.052, -0.0368, 0.6350), (0.45, 0, 0.9), 8)
tornio(NC, [(0, 0.0095), (0.004, 0.0115), (0.030, 0.0115), (0.036, 0.0080)], (0.058, -0.0375, 0.6480), (0.35, -0.03, 0.94), 10)
due(lambda v: asta(B("Motore", LUCIDO), [((v * 0.030, -0.120, 0.681), 0.003, 0.010), ((v * 0.030, -0.262, 0.684), 0.003, 0.011), ((v * 0.030, -0.276, 0.684), 0.003, 0.009)]))
due(lambda v: fila(dado, B("Motore", "cromo"), a_x("tirante_testa", v * 0.033), (v, 0, 0), 0.0065, 0.005))

# ---------------------------------------------------------------- scarico
SC = P["scarico"]
CROMO = B("Scarico", "cromo")
tubo_curvo(CROMO, SC, 0.0212, 12, 2)
G = [(0.000, 0.026), (0.001, 0.036), (0.006, 0.0385), (0.019, 0.0385), (0.026, 0.036), (0.027, 0.022)]
ghiera = tornio(B("Scarico", FUSO), G, (-0.010, -0.1560, 0.6270), (-0.10, -1, -0.02), 24)
for i in range(12):                                                # gli incavi della ghiera
    a = 2 * math.pi * i / 12
    u, w = Vector((1, -0.1, 0)).normalized(), Vector((0, 0, 1))
    c = Vector((-0.0115, -0.1685, 0.6268)) + (u * math.cos(a) + w * math.sin(a)) * 0.0385
    kit.tubo(B("Scarico", FUSO), tuple(c - Vector((-0.10, -1, 0)) * 0.0085), tuple(c + Vector((-0.10, -1, 0)) * 0.0085), 0.0052, 6)
MA, MS = P["marmitta"], P["marmitta_su"]
anelli = [[(-0.165 + (su - z) * math.cos(2 * math.pi * i / 16), y, z + (su - z) * math.sin(2 * math.pi * i / 16)) for i in range(16)] for (y, z), (_, su) in zip(MA[:7], MS[:7])]
r0 = MS[6][1] - MA[6][1]
CP = P["coda_pesce"]
zc = MA[6][1]
for t, y in ((0.35, 0.755), (0.7, 0.785), (1.0, 0.812), (1.25, 0.832)):
    k = min(1.0, t)
    rx = r0 * (1 - k) ** 1.3 + 0.0095 * k
    su, giu = zc + r0 * 0.96 + (CP[2][1] - zc - r0 * 0.96) * max(0.0, (t - 0.25)), zc - r0 * 0.96 + (CP[4][1] - zc + r0 * 0.96) * max(0.0, (t - 0.25))
    anelli.append([(-0.165 + rx * math.cos(2 * math.pi * i / 16), y, (su + giu) / 2 + (su - giu) / 2 * math.sin(2 * math.pi * i / 16)) for i in range(16)])
loft(CROMO, anelli)
asta(B("Scarico", "interni"), [((-0.165, 0.8325, (CP[2][1] + CP[4][1]) / 2 + 0.040), 0.006, 0.0008), ((-0.165, 0.8325, (CP[2][1] + CP[4][1]) / 2 - 0.040), 0.006, 0.0008)])
SM = P["staffa_marm"]
asta(CROMO, [((-0.160, *SM[0]), 0.0025, 0.0105), ((-0.160, *SM[1]), 0.0025, 0.0125)])
vite(CROMO, (-0.1625, SM[0][0], SM[0][1] - 0.006), (-1, 0, 0), 0.0065, 0.005)
for y in (0.284, 0.296, 0.325):
    tornio(CROMO, [(-0.004, 0.0215), (-0.003, 0.0240), (0.003, 0.0240), (0.004, 0.0215)], (-0.165, y, 0.2305), (0, 1, 0.02), 14)
dado(B("Scarico", "ferro"), (-0.150, 0.312, 0.202), (-1, 0, 0), 0.0060, 0.006)

# ---------------------------------------------------------------- carburatore, magnete, dinamo, clacson
CB = B("Carburatore", FUSO)
(y0, z1), (_, z0), (ya, zc), (yb, _) = P["carb_corpo"]
tornio(CB, [(0, 0.012), (0.004, 0.0165), (0.030, 0.0165), (0.036, 0.0185), (z1 - z0 - 0.012, 0.0185), (z1 - z0 - 0.0115, 0.0205), (z1 - z0, 0.0205)], (0.004, y0, z0 - 0.004), (0, 0, 1), 14)
tornio(CB, [(0, 0.0265), (0.006, 0.0265), (0.008, 0.0180), (0.044, 0.0180), (0.052, 0.0200), (0.070, 0.0255), (0.0795, 0.0260), (0.0795, 0.0215), (0.055, 0.0140)], (0.004, 0.0800, zc + 0.004), (0, 1, 0), 16, tappi=False)
tornio(B("Carburatore", "interni"), [(0, 0.0135), (0.001, 0.0135)], (0.004, 0.137, zc + 0.004), (0, 1, 0), 12)
tornio(CB, [(0, 0.0080), (0.010, 0.0090), (0.011, 0.0115), (0.022, 0.0115), (0.023, 0.0080), (0.044, 0.0080)], (0.004, y0, 0.5290), (0, 0, 1), 8)
VS = P["vaschetta"]
tornio(CB, [(0, 0.012), (0.003, 0.0185), (0.012, 0.0230), (0.020, 0.0235), (0.076, 0.0235), (0.080, 0.0220), (0.082, 0.012)], (0.067, VS[0][0], VS[1][1]), (0, 0, 1), 16)
tornio(CB, [(0, 0.0085), (0.006, 0.0085), (0.007, 0.0065), (0.026, 0.0065)], (0.067, VS[0][0], VS[4][1]), (0, 0, 1), 6)
kit.tubo(CB, (0.067, VS[0][0], 0.636), (0.067, VS[0][0], 0.655), 0.0045, 6)
kit.tubo(CB, (0.067, VS[0][0], 0.5475), (0.004, y0, 0.5440), 0.0055, 6)
MG = P["magnete"]
blocco(B("Motore", LUCIDO), MG, 0.040, 0.008, 2, 0.026)
ym, zm = P["magnete_sx"][2]
tornio(LU, [(0, 0.0290), (0.006, 0.0290), (0.012, 0.0240), (0.015, 0.012)], (0.064, ym, zm), (1, 0, 0), 18)
asta(LU, [((0.081, ym - 0.001, zm + 0.040), 0.0015, 0.0035), ((0.081, ym - 0.001, zm - 0.010), 0.0015, 0.0045)])
asta(B("Motore", "cromo"), [((0.068, ym - 0.001, zm + 0.062), 0.002, 0.0075), ((0.068, ym - 0.001, zm + 0.032), 0.002, 0.004)])
tornio(LU, [(0, 0.0325), (0.040, 0.0325)], (-0.030, *P["magnete_tondo"][0]), (-1, 0, 0), 18)
yd, zd = P["dinamo"][0]
tornio(B("Motore", LUCIDO), [(-0.020, 0.0440), (0.056, 0.0440), (0.060, 0.0455)], (0, yd, zd), (1, 0, 0), 20)
tornio(NC, [(0.058, 0.0465), (0.126, 0.0465), (0.133, 0.0430), (0.136, 0.0360)], (0, yd, zd), (1, 0, 0), 22)
tornio(B("Motore", "cromo"), [(0, 0.0070), (0.003, 0.0070)], (0.1355, yd + 0.008, zd - 0.001), (1, 0, 0), 10)
yc, zc2 = P["clacson"][0]
VC = (0.985, -0.12, -0.02)                                         # la tromba guarda a sinistra e un filo avanti
tornio(B("Clacson", NERO), [(0, 0.018), (0.010, 0.040), (0.040, 0.0465), (0.046, 0.0465)], (0.018, yc + 0.006, zc2 + 0.001), VC, 20)
tornio(B("Clacson", "cromo"), [(0.040, 0.0490), (0.050, 0.0490), (0.0525, 0.0460), (0.0525, 0.0410), (0.0500, 0.0400), (0.0535, 0.0180), (0.0545, 0.0150), (0.0545, 0.002)], (0.018, yc + 0.006, zc2 + 0.001), VC, 20)
ex, uy = Vector(VC).normalized(), Vector((0.12, 0.985, 0)).normalized()
uz = ex.cross(uy)


def fessura(c, u, w):
    g = bmesh.new()
    loft(g, [[c + u * a * 0.0095 + w * b * 0.0030 + ex * h for a, b in ((-1, -0.6), (-0.8, -1), (0.8, -1), (1, -0.6), (1, 0.6), (0.8, 1), (-0.8, 1), (-1, 0.6))] for h in (-0.003, 0.0006)])
    return g


for i in range(4):                                                 # quattro gruppi di tre fessure
    a = math.radians(-22) + i * math.pi / 2
    r1, r2 = uy * math.cos(a) + uz * math.sin(a), uz * math.cos(a) - uy * math.sin(a)
    for j in (-1, 0, 1):
        c = Vector((0.018, yc + 0.006, zc2 + 0.001)) + ex * 0.0535 + r1 * (0.0290 - abs(j) * 0.0020) + r2 * j * 0.0098
        kit.unisci(B("Clacson", "interni"), fessura(c, r1, r2))
    b = math.radians(23) + i * math.pi / 2
    tornio(B("Clacson", "interni"), [(-0.002, 0.0040), (0.0008, 0.0040)], tuple(Vector((0.018, yc + 0.006, zc2 + 0.001)) + ex * 0.0520 + (uy * math.cos(b) + uz * math.sin(b)) * 0.0325), VC, 8)

# ---------------------------------------------------------------- leve: messa in moto, cambio, freno
PM = P["messa_moto"][0]
tornio(FU := B("Leve", FUSO), [(0, 0.0170), (0.055, 0.0150)], (-0.045, 0.1590, 0.2830), (-1, 0, 0), 12)
tubo_curvo(FU, [(-0.095, 0.1500, 0.2860), (-0.125, 0.1600, 0.2850), (-0.148, 0.1680, 0.2840)], 0.0095, 8, 2)
dado(FU, (-0.150, 0.1670, 0.2835), (-1, 0, 0), 0.0100, 0.010)
asta(FU, [((-0.150, 0.1660, 0.2830), 0.0100, 0.0130), ((-0.156, 0.1840, 0.2980), 0.0085, 0.0125), ((-0.166, 0.2400, 0.3490), 0.0080, 0.0120), ((-0.174, 0.2950, 0.3990), 0.0080, 0.0105)], 0.5)
kit.tubo(B("Leve", "cromo"), (-0.172, 0.2985, 0.4010), (-0.281, 0.2860, 0.4015), 0.0088, 10)
tornio(B("Leve", "cromo"), [(0, 0.0105), (0.006, 0.0105)], (-0.279, 0.2862, 0.4015), (-1, 0, 0), 10)
LC, LD = P["leva_cambio"], P["leva_cambio_dav"]
dado(B("Leve", "cromo"), (-0.116, *LC[0]), (-1, 0, 0), 0.0105, 0.010)
for q in (LC, LD):
    asta(B("Leve", "cromo"), [((-0.114 - 0.05 * max(0.0, i / (len(q) - 1) - 0.3), y, z), 0.0055, 0.0120 if i == 0 else 0.0075) for i, (y, z) in enumerate(q)], 0.5)
for y, z in (LC[-1], LD[-1]):
    tornio(B("Leve", "gomma"), [(0, 0.0115), (0.004, 0.0135), (0.010, 0.0120), (0.040, 0.0120), (0.046, 0.0145), (0.056, 0.0145), (0.060, 0.0110)], (-0.152, y, z), (-1, 0, 0), 10)
FZ = P["frizione"]
asta(B("Leve", "cromo"), [((-0.088, *FZ[0]), 0.003, 0.003), ((-0.090, *FZ[1]), 0.003, 0.003), ((-0.090, *FZ[2]), 0.003, 0.0045), ((-0.088, *FZ[3]), 0.004, 0.0060)])
dado(B("Leve", "ferro"), (-0.084, FZ[4][0] + 0.004, FZ[4][1] - 0.004), (-1, 0, 0), 0.0095, 0.008)
LV = P["leva_distr"]
asta(B("Leve", "cromo"), [((-0.108, *LV[0]), 0.002, 0.0060), ((-0.108, *LV[1]), 0.002, 0.0045), ((-0.108, *LV[2]), 0.002, 0.0055)])
fila(dado, B("Leve", "cromo"), [(-0.106, *LV[0]), (-0.108, *LV[2])], (-1, 0, 0), 0.0055, 0.006)
LF = P["leva_freno"]
asta(FU, [((-0.128, *LF[0]), 0.0040, 0.0060), ((-0.128, *LF[1]), 0.0040, 0.0075), ((-0.124, *LF[2]), 0.0050, 0.0120)])
dado(B("Leve", "cromo"), (-0.128, *LF[2]), (-1, 0, 0), 0.0100, 0.008)
tubo_curvo(B("Leve", "ferro"), a_x("asta_freno", -0.126), 0.0028, 5, 1)
# scudo del freno dietro (fermo) e tamburo davanti (fermo, a sinistra)
tornio(LU2 := B("Freni", LUCIDO), [(0.054, 0.093), (0.066, 0.093), (0.070, 0.088), (0.074, 0.050), (0.080, 0.022)], DIE, (-1, 0, 0), 30)
tornio(LU2, [(0.036, 0.0945), (0.047, 0.0945), (0.050, 0.0900), (0.053, 0.050), (0.056, 0.024), (0.070, 0.018)], DAV, (1, 0, 0), 30)
LT = P["leva_tamb"]
asta(LU2, [((0.062, *LT[0]), 0.0030, 0.0095), ((0.062, *LT[1]), 0.0025, 0.0055)])
dado(B("Freni", "cromo"), (0.064, *LT[0]), (1, 0, 0), 0.0070, 0.006)
dado(B("Freni", "cromo"), (0.0635, *LT[1]), (1, 0, 0), 0.0045, 0.005)
asta(LU2, [((-0.078, 0.815, 0.319), 0.0030, 0.0085), ((-0.080, 0.800, 0.250), 0.0030, 0.0060)])

# ---------------------------------------------------------------- catena e suo carter
XC = -0.063
n1, r1, r2 = (0.165, 0.352), 0.066, 0.1155                          # pignone (nascosto) e corona
giro = [(XC, DIE[1] + r2 * math.cos(a), DIE[2] + r2 * math.sin(a)) for a in [math.radians(98 - i * 14) for i in range(15)]]
catena(B("Catena", "ferro"), [(XC, n1[0], n1[1] + r1), *giro, (XC, n1[0], n1[1] - r1)], 0.0165, 0.0050, 0.0066, chiusa=False)
piastra(T, P["carter_catena"], -0.045, -0.088, 0.010, 2)
piastra(T, [(0.752, 0.452), (0.700, 0.452), (0.706, 0.409), (0.746, 0.409)], -0.074, -0.082, 0.002, 1)
fila(vite, B("Telaio", "cromo"), a_x("viti_scudo", -0.082)[:2], (-1, 0, 0), 0.0060, 0.005)

# ---------------------------------------------------------------- serbatoio
SU, GIU = P["serb_su"], P["serb_giu"]


def a_quota(linea, y):
    q = sorted(linea)
    for (a, za), (b, zb) in zip(q, q[1:]):
        if a <= y <= b:
            return za + (zb - za) * (y - a) / max(1e-9, b - a)
    return q[0][1] if y < q[0][0] else q[-1][1]


MEZZA_S = [(0.2005, 0.020), (0.195, 0.060), (0.185, 0.083), (0.165, 0.104), (0.13, 0.121), (0.08, 0.132), (0.02, 0.139), (-0.04, 0.142), (-0.10, 0.140), (-0.15, 0.133), (-0.19, 0.121), (-0.225, 0.102), (-0.252, 0.078), (-0.268, 0.053), (-0.278, 0.018)]
FETTE = []
for y in (0.2005, 0.195, 0.185, 0.165, 0.145, 0.125, 0.10, 0.07, 0.04, 0.01, -0.015, -0.035, -0.05, -0.075, -0.11, -0.15, -0.19, -0.225, -0.252, -0.268, -0.278):
    FETTE.append((y, a_quota(SU, y), a_quota(GIU, y), a_quota(MEZZA_S, y)))
serbatoio(B("Serbatoio", "vernice"), FETTE, 28, 0.60, (0.060, 0.785, 0.118, 0.068, 0.018))
ym = sum(y for y, z in P["serb_naso"]) / len(P["serb_naso"])
blocco(B("Serbatoio", "vernice"), [(y + 0.040 if y > ym else y, z) for y, z in P["serb_naso"]], 0.036, 0.004, 1)      # il bordo dietro resta dentro il serbatoio
due(lambda v: dado(B("Serbatoio", "cromo"), (v * 0.036, *P["serb_bullone"][0]), (v, 0, 0), 0.0070, 0.005))
due(lambda v: tornio(B("Serbatoio", "vernice"), [(-0.004, 0.012), (0.016, 0.0105)], (v * 0.045, 0.163, 0.678), (v, 0, 0), 10))
due(lambda v: dado(B("Serbatoio", "cromo"), (v * 0.060, 0.163, 0.678), (v, 0, 0), 0.0065, 0.005))
yt = P["tappo"][0][0]
tornio(B("Serbatoio", "cromo"), [(0, 0.0410), (0.003, 0.0400), (0.005, 0.0360), (0.012, 0.0360), (0.0125, 0.0390), (0.0170, 0.0395), (0.0200, 0.0370), (0.0225, 0.0260), (0.0235, 0.008)], (0, yt, 0.9285), (0, 0.06, 1), 22)
due(lambda v: asta(B("Serbatoio", "cromo"), [((0, yt + v * 0.034, 0.9385), 0.006, 0.0050), ((0, yt + v * 0.047, 0.9375), 0.006, 0.0070)]))
# sella
SS, SG = [q[1:] for q in P["sella_su"]], [q[1:] for q in P["sella_giu"]]
MEZZA = [(0.471, 0.070), (0.460, 0.112), (0.440, 0.145), (0.410, 0.168), (0.385, 0.174), (0.360, 0.166), (0.340, 0.140), (0.315, 0.098), (0.290, 0.064), (0.260, 0.044), (0.230, 0.037), (0.199, 0.035)]
sella(B("Sella", "interni"), [(y, a_quota(SS, y), a_quota(SG, y), w) for y, w in MEZZA])
for v in (1, -1):
    for x, y, z in ((0.0375, 0.244, 0.744), (0.106, 0.329, 0.757), (0.170, 0.365, 0.785)):
        tornio(B("Sella", "cromo"), [(0, 0.0050), (0.002, 0.0040)], (v * x, y, z), (v, 0.3 if x > 0.1 else 0, 0), 8)
    (ya, za), (yb, zb) = P["molla_sella"]
    molla(B("Sella", NERO), (v * 0.040, ya, za), (v * 0.040, yb, zb), 0.0135, 0.0036, 8, 6, 4)
    kit.tubo(B("Sella", "ferro"), (v * 0.040, ya + 0.014, za - 0.005), (v * 0.040, yb - 0.014, zb + 0.005), 0.0045, 6)
kit.tubo(B("Sella", NERO), (-0.050, 0.200, 0.6985), (0.050, 0.200, 0.6985), 0.0110, 8)
due(lambda v: dado(B("Sella", "cromo"), (v * 0.050, 0.200, 0.6985), (v, 0, 0), 0.0065, 0.005))
asta(B("Sella", NERO), [((0, 0.205, 0.7000), 0.020, 0.006), ((0, 0.270, 0.7220), 0.032, 0.006), ((0, 0.350, 0.7430), 0.075, 0.006), ((0, 0.420, 0.7800), 0.110, 0.006)], 0.3)

# ---------------------------------------------------------------- cassette, parafanghi, fanale, portatarga
due(lambda v: piastra(B("Cassette", NERO), P["scatola"], v * 0.090, v * 0.168, 0.030, 4))
due(lambda v: tornio(B("Cassette", "cromo"), [(0, 0.0120), (0.004, 0.0120), (0.007, 0.0080), (0.0075, 0.003)], (v * 0.166, *P["pomello"][0]), (v, 0, 0), 14))
GRADINO = [(1, 0), (1, 0.30), (0.985, 0.60), (0.90, 0.63), (0.80, 0.80), (0.58, 0.93), (0.30, 0.985), (0, 1)]
parafango(B("ParafangoPost", NERO), P["paraf_post_f"], P["paraf_post_d"], [0.078] * 17 + [0.076, 0.072, 0.068, 0.062], 27, GRADINO)
LIBERO = [(1.06, 0), (0.99, 0.10), (0.97, 0.45), (0.90, 0.72), (0.70, 0.90), (0.38, 0.98), (0, 1)]
parafango(B("ParafangoAnt", NERO), P["paraf_ant_f"], P["paraf_ant_d"], [0.074, 0.066, 0.062, 0.060, 0.058, 0.057, 0.057, 0.057, 0.057, 0.057, 0.057, 0.057, 0.058, 0.058, 0.058, 0.058, 0.060, 0.063, 0.068], 25, LIBERO)
for nome, xa, xb in (("astina1", 0.066, 0.092), ("astina2", 0.092, 0.066)):
    q = P[nome]
    due(lambda v: asta(T, [((v * (xa + (xb - xa) * i / 2), *q[i]), 0.0035, 0.0058) for i in range(3)], 0.5))
DI = P["distintivo"]
blocco(B("Distintivo", "cromo"), DI, 0.0025, 0.0005, 1)
cy, cz = sum(y for y, z in DI) / len(DI), sum(z for y, z in DI) / len(DI)
due(lambda v: piastra(B("Distintivo", "vernice"), [(cy + (y - cy) * 0.86, cz + (z - cz) * 0.80) for y, z in DI], 0, v * 0.0034, 0.0004, 1))
for i in (0, 2):
    a, b = P["piedi_dist"][i], P["piedi_dist"][i + 1]
    kit.tubo(B("Distintivo", "cromo"), (0, a[0], a[1] + 0.004), (0, b[0], b[1] - 0.004), 0.0040, 6)
FP = (0, 1.0635, 0.7285)
AF = Vector((0, 1, 0.13)).normalized()
tornio(B("FanalePost", "fanale_rosso"), [(-0.004, 0.0315), (0.001, 0.0290), (0.004, 0.018), (0.005, 0.004)], FP, AF, 18)
tornio(B("FanalePost", "cromo"), [(-0.007, 0.0345), (0.000, 0.0345), (0.001, 0.0310)], FP, AF, 18)
tornio(B("FanalePost", NERO), [(-0.050, 0.0200), (-0.042, 0.0300), (-0.030, 0.0335), (-0.006, 0.0338)], FP, AF, 18)
asta(B("FanalePost", NERO), [((0, 0.905, 0.7450), 0.020, 0.003), ((0, 0.960, 0.7420), 0.026, 0.014), ((0, 1.018, 0.7360), 0.032, 0.026), ((0, 1.036, 0.7300), 0.032, 0.029)], 0.5)
asta(B("Portatarga", NERO), [((0, 1.034, 0.702), 0.040, 0.004), ((0, 1.056, 0.676), 0.0860, 0.004), ((0, 1.1000, 0.506), 0.0860, 0.004)], 0.2)
asta(B("Portatarga", NERO), [((0, 1.000, 0.688), 0.0900, 0.0060), ((0, 1.050, 0.688), 0.0860, 0.0060)], 0.3)

# ---------------------------------------------------------------- forcella, faro
FO = [Vector((0, *q)) for q in P["forcella"]]


def forcella(v):
    p = [q + Vector((v * 0.092, 0, 0)) for q in FO]
    a = (p[5] - p[0]).normalized()
    d = [(q - p[0]).length for q in p]
    tornio(B("Forcella", NERO), [(-0.006, 0.020), (0.000, 0.0260), (0.030, 0.0265), (0.031, 0.0232), (0.205, 0.0232), (0.222, 0.0265), (d[1], 0.0265), (d[1] + 0.004, 0.0235)], p[0], a, 16)
    tornio(B("Forcella", "cromo"), [(-0.009, 0.0130), (-0.006, 0.0210), (0.000, 0.0215)], p[0], a, 12)
    tornio(B("Forcella", "cromo"), [(d[1], 0.0235), (d[3], 0.0230), (d[3] + 0.003, 0.0215)], p[0], a, 16)
    tornio(B("Forcella", NERO), [(d[3], 0.0205), (d[4], 0.0225), (d[4] + 0.02, 0.0210), (d[5], 0.0195), (d[5] + 0.006, 0.0140)], p[0], a, 14)
    y, z = P["perno_ant"][0]
    kit.tubo(B("Forcella", NERO), (v * 0.070, y, z), (v * 0.106, y, z), 0.0175, 12)
    dado(B("Forcella", "cromo"), (v * 0.106, y, z), (v, 0, 0), 0.0115, 0.009, 1.15)
    piastra(B("Forcella", NERO), P["faro_staffa"], v * 0.094, v * 0.1000, 0.0015, 1)
    dado(B("Forcella", "cromo"), (v * 0.0995, *P["faro_bullone"][0]), (v, 0, 0), 0.0095, 0.006)


due(forcella)
kit.tubo(B("Forcella", "ferro"), (-0.100, -0.735, 0.3188), (0.100, -0.735, 0.3188), 0.0080, 8)
yg, zg = P["piastra_giu"][0]
asta(B("Forcella", NERO), [((0, -0.300, 0.958), 0.095, 0.010), ((0, -0.262, 0.945), 0.045, 0.010), ((0, -0.236, 0.930), 0.022, 0.010)], 0.3)
asta(B("Forcella", NERO), [((0, -0.462, 0.748), 0.092, 0.012), ((0, -0.430, 0.742), 0.080, 0.013), ((0, -0.375, 0.728), 0.032, 0.013), ((0, -0.352, 0.720), 0.022, 0.012)], 0.3)
kit.tubo(B("Forcella", NERO), (-0.042, -0.276, 0.950), (0.042, -0.276, 0.950), 0.0140, 12)
due(lambda v: dado(B("Forcella", "cromo"), (v * 0.070, -0.408, 0.752), (0, 0.5, 0.86), 0.0060, 0.005))
FA2 = P["faro"]
zf = 0.9200
tornio(B("Faro", NERO), [(0, 0.012)] + [(p.x, p.y) for p in curva([(0.012, 0.022, 0)] + [(FA2[0][0] - y, z - zf, 0) for y, z in FA2[1:5]], 2)], (0, FA2[0][0], zf), (0, -1, 0), 22)
yo = FA2[4][0]
tornio(B("Faro", "cromo"), [(0, 0.0865), (0.004, 0.0875), (0.014, 0.0865), (0.026, 0.0790), (0.027, 0.0740)], (0, yo, zf), (0, -1, 0), 22)
tornio(B("Faro", "fanale"), [(0.024, 0.0760), (0.030, 0.0560), (0.034, 0.0280), (0.035, 0.004)], (0, yo, zf), (0, -1, 0), 22)
dado(B("Faro", "cromo"), (0, yo - 0.012, 0.832), (0, 0, -1), 0.0060, 0.006)

# ---------------------------------------------------------------- manubrio e comandi
G0, G1 = (0.203, -0.2255, 0.968), (0.333, -0.187, 0.951)
MANUBRIO = [(0.0, -0.248, 0.9640), (0.030, -0.249, 0.9640), (0.070, -0.262, 0.9680), (0.115, -0.268, 0.9740), (0.160, -0.248, 0.9730), (0.203, -0.2255, 0.9680), (0.262, -0.208, 0.9605)]
tubo_curvo(B("Manubrio", "cromo"), specchia(MANUBRIO[1:])[::-1] + MANUBRIO, 0.0112, 8, 2)
due(lambda v: blocco(B("Manubrio", LUCIDO), [(-0.230, 0.945), (-0.230, 0.978), (-0.266, 0.984), (-0.268, 0.950)], 0.009, 0.003, 1, v * 0.028))


def comandi(v):
    a, d = Vector((v * G0[0], G0[1], G0[2])), Vector((v * (G1[0] - G0[0]), G1[1] - G0[1], G1[2] - G0[2]))
    L = d.length
    tornio(B("Manubrio", "gomma"), [(0, 0.0150), (0.004, 0.0180), (0.012, 0.0165), (L - 0.012, 0.0155), (L - 0.008, 0.0185), (L - 0.002, 0.0185), (L, 0.0140)], a, d, 12)
    tornio(B("Manubrio", LUCIDO), [(-0.034, 0.0150), (-0.030, 0.0180), (-0.006, 0.0180), (-0.002, 0.0150)], a, d, 12)
    asta(B("Manubrio", "cromo"), [((v * 0.176, -0.258, 0.978), 0.008, 0.008), ((v * 0.196, -0.286, 0.982), 0.006, 0.007), ((v * 0.245, -0.302, 0.984), 0.0035, 0.0065), ((v * 0.300, -0.311, 0.983), 0.003, 0.0070), ((v * 0.324, -0.314, 0.981), 0.003, 0.0085)])
    tornio(B("Manubrio", "cromo"), [(0, 0.0140), (0.012, 0.0140), (0.015, 0.0110)], (v * 0.170, -0.245, 0.982), (0, 0, 1), 12)


due(comandi)
asta(B("Manubrio", "cromo"), [((-0.170, -0.242, 1.000), 0.004, 0.004), ((-0.190, -0.238, 1.006), 0.003, 0.004), ((-0.225, -0.232, 1.012), 0.003, 0.005)])
tornio(B("Manubrio", "cromo"), [(0, 0.0070), (0.040, 0.0070), (0.041, 0.0200), (0.044, 0.0360), (0.051, 0.0378), (0.056, 0.0360), (0.058, 0.0200)], (0, -0.2235, 0.968), (0, 0.515, 0.857), 14)

# ---------------------------------------------------------------- cavi e tubi
CV = B("Cavi", NERO)
tubo_curvo(B("Cavi", "ottone"), P["cavo_candela"], 0.0030, 6, 2)
tubo_curvo(NC, [P["cavo_candela"][-1], (0.046, -0.1735, 0.488), (0.046, -0.1735, 0.476)], 0.0075, 8, 1)
tubo_curvo(CV, [(-0.050, 0.150, 0.716)] + a_x("cavo_gas", -0.088), 0.0034, 6, 2)
tubo_curvo(CV, [(-0.040, 0.137, 0.672)] + [(x, y, z) for x, (y, z) in zip((-0.045, -0.050, -0.050, -0.044, -0.036), P["tubo_benz1"])] + [(-0.012, 0.085, 0.5405), (0.004, 0.1098, 0.5440)], 0.0036, 6, 3)
tubo_curvo(CV, P["tubo_benz3"], 0.0036, 6, 3)
due(lambda v: tornio(B("Cavi", LUCIDO), [(0, 0.0065), (0.018, 0.0085), (0.020, 0.0110), (0.034, 0.0110)], (v * 0.036, 0.140, 0.664), (0, 0, 1), 6))
tubo_curvo(CV, [(0.030, -0.383, 0.834), (0.025, -0.373, 0.806), (0.020, -0.350, 0.785), (0.018, -0.319, 0.770), (0.020, -0.301, 0.749), (0.024, -0.288, 0.700), (0.026, -0.272, 0.600)] + a_x("cavo_dinamo", 0.040), 0.0045, 6, 2)
tubo_curvo(CV, [(0.020, -0.286, 0.925), (0.020, -0.296, 0.886), (0.020, -0.314, 0.867), (0.020, -0.344, 0.857), (0.030, -0.372, 0.852)], 0.0045, 6, 2)
tubo_curvo(CV, [(0.030, -0.389, 0.753), (0.026, -0.365, 0.776), (0.022, -0.331, 0.798), (0.008, -0.300, 0.812), (0.004, -0.255, 0.820)], 0.0034, 5, 2)
tubo_curvo(CV, [(0.010, -0.372, 0.868), (0.024, -0.349, 0.848), (0.024, -0.331, 0.830), (0.010, -0.306, 0.808), (0.004, -0.255, 0.812)], 0.0036, 5, 2)
# freno davanti: dalla leva destra al tamburo; frizione dalla leva sinistra
tubo_curvo(CV, [(-0.158, -0.268, 0.984), (-0.128, -0.322, 0.972), (-0.060, -0.352, 0.930), (0.035, -0.366, 0.890), (0.058, -0.354, 0.823), (0.055, -0.341, 0.771), (0.055, -0.336, 0.727), (0.055, -0.340, 0.692),
                (0.056, -0.357, 0.655), (0.058, -0.385, 0.631), (0.062, -0.429, 0.603), (0.066, -0.478, 0.577), (0.070, -0.575, 0.480), (0.071, -0.650, 0.340), (0.066, -0.705, 0.245)], 0.0034, 5, 1)
tubo_curvo(CV, [(0.158, -0.268, 0.984), (0.126, -0.322, 0.970), (0.070, -0.338, 0.900), (0.026, -0.322, 0.825), (0.012, -0.290, 0.785), (0.008, -0.235, 0.772)], 0.0034, 5, 2)
# alzavalvole: filo sul coperchio, guaina che passa sotto il motore e risale lungo il tubo
kit.tubo(B("Cavi", "cromo"), (-0.110, -0.167, 0.420), (-0.110, -0.166, 0.338), 0.0012, 3)
tornio(B("Cavi", "cromo"), [(0, 0.0050), (0.016, 0.0050)], (-0.109, -0.1662, 0.350), (0, 0, -1), 6)
tubo_curvo(CV, [(-0.109, -0.166, 0.338), (-0.108, -0.167, 0.310), (-0.090, -0.170, 0.260), (-0.055, -0.180, 0.205), (-0.045, -0.196, 0.174), (-0.040, -0.221, 0.163), (-0.041, -0.244, 0.174), (-0.041, -0.260, 0.207),
                (-0.041, -0.268, 0.251), (-0.040, -0.268, 0.300), (-0.030, -0.263, 0.348), (-0.024, -0.256, 0.426), (-0.024, -0.262, 0.500), (-0.024, -0.284, 0.650), (-0.024, -0.297, 0.740)], 0.0034, 4, 2)
off.consegna(angolo=47)                                            # i tubi a otto lati restano tondi, dadi e lamiere no
