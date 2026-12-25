"""Ricetta: Autobus delle Ferrovie del Sud Estremo (veicolo 431 del gioco), la corriera azzurra di linea della fine degli anni '80, 12 metri:
fatta da zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- sei foto di mezzi uguali della stessa serie (tplitalia.it, galleria degli autobus; autori e indirizzi in autobus_sud_estremo_foto.json):
  tre quarti davanti e dietro, dai due lati, e il muso quasi dritto. Dai punti riconosciuti in piu' foto e dalla simmetria del mezzo si
  ricava dov'era la macchina fotografica e poi la posizione vera di ogni linea (Tools/foto_simmetria.py: errore medio 0,6-1,6 pixel);
- scala dalla larghezza (2,50 m) della scheda (it.wikipedia, corriere interurbane dello stesso tipo): la lunghezza torna 12,0 m e le
  gomme escono tonde.
Muso verso -Y, sinistra = +X, terra a z = 0. Niente stemmi ne' scritte della casa vera.

Uso: blender -b --python Modelli/officina/autobus_sud_estremo.py -- <cartella>   prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/autobus_sud_estremo.py                 zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                                         # noqa: E402
import corriera as co                                                              # noqa: E402
from corriera import ARANCIO, CHIARO, NERO, ROSSO, centro, tab                      # noqa: E402

R, Y_ANT, Y_POST = 0.505, -3.0, 3.57
BASSO, FASCIA, Z0, Z1 = 0.30, 1.21, 1.80, 2.77                       # bordo sotto, modanatura scura, finestrini
Y_CUFFIA, Y_CODA = -4.105, 6.235                                     # giunte del muso e della coda col resto
forma = co.Forma(
    quote=(BASSO, 0.55, 0.855, 1.0, 1.235, 1.46, 1.74, 2.06, 2.40, 2.71, 2.87),
    larga=tab((0.30, 1.235), (0.55, 1.250), (1.20, 1.250), (1.80, 1.245), (2.12, 1.222), (2.45, 1.187), (2.77, 1.143), (2.87, 1.126)),
    muso=tab((0.30, -5.27), (0.86, -5.318), (1.293, -5.386), (1.472, -5.361), (2.12, -5.262), (2.77, -5.137), (2.87, -5.090)),
    coda=tab((0.30, 6.47), (0.83, 6.535), (1.6, 6.555), (1.9, 6.548), (2.69, 6.500), (2.77, 6.475), (2.87, 6.410)),
    spigolo_av=tab((0.30, 1.05), (0.86, 1.057), (1.293, 1.074), (1.472, 1.070), (2.77, 1.004), (2.87, 0.985)),
    spigolo_di=tab((0.30, 1.10), (1.6, 1.095), (1.9, 1.085), (2.69, 1.010), (2.87, 0.980)),
    bomba_av=0.075, bomba_di=0.045,
    incasso_av=(0.855, 0.120, tab((0.30, -5.02), (0.855, -5.085), (1.0, -5.06), (2.87, -4.93))),
    incasso_di=(0.855, 0.110, tab((0.30, 6.22), (0.855, 6.30), (1.2, 6.23), (2.87, 6.13))),
    gronda=2.87, colmo=(-3.70, 5.35),
    tetto_lato=tab((0, 0), (0.04, 0.075), (0.10, 0.115), (0.19, 0.147), (0.35, 0.176), (0.60, 0.200), (1, 0.210)),
    tetto_av=tab((0, 0), (0.04, 0.016), (0.10, 0.034), (0.19, 0.058), (0.35, 0.098), (0.60, 0.153), (1, 0.210)),
    tetto_di=tab((0, 0), (0.04, 0.036), (0.10, 0.070), (0.19, 0.105), (0.35, 0.148), (0.60, 0.190), (1, 0.210)),
    tondo=1.55, lato=(Y_CUFFIA, 5.1), fondo=lambda y: max(0.0, min(0.08, (y - 5.1) * 0.073)))

ARCO = [(Y_ANT, R, 0.655, 0.72), (Y_POST, R, 0.655, 0.60)]
MONTANTI_SX = (-3.87, -2.30, -0.72, 0.89, 2.50, 4.08, 5.05, 6.15)
MONTANTI_DX = (-3.87, -2.30, -0.715, 0.879, 2.501, 4.17)
PARABREZZA = [(-1.066, 1.497), (1.066, 1.497), (1.055, 1.80), (1.008, 2.68), (0.992, 2.755), (0.90, 2.768), (-0.90, 2.768), (-0.992, 2.755), (-1.008, 2.68), (-1.055, 1.80)]
DEFLETTORE = [(-5.352, 1.497), (-5.11, 1.497), (-5.055, 1.52), (-5.035, 1.575), (-5.010, 2.60), (-5.022, 2.68), (-5.06, 2.725), (-5.128, 2.755)]
LUNOTTO = [(-1.017, 1.94), (-0.985, 1.905), (-0.92, 1.895), (0.92, 1.895), (0.985, 1.905), (1.017, 1.94), (0.948, 2.65), (0.925, 2.68), (0.88, 2.69), (-0.88, 2.69), (-0.925, 2.68), (-0.948, 2.65)]
VANI = {1: (-3.69, -2.32, -0.71, 0.90, 2.64, 4.25, 5.09), -1: (-3.62, -2.25, -0.60, 0.97, 2.61)}
CHIUSURE = {1: (-1.53, 0.07, 1.65, 4.57), -1: (-1.40, 0.20, 1.85, 5.78)}

avanti = lambda f, s: centro(f).y < -5.0
indietro = lambda f, s: centro(f).y > 6.3
lato = lambda f, s: centro(f).x * s > 0.9


def riq(y0, z0, y1, z1, r=0.03, n=2):
    return kit.riquadro(y0, z0, y1, z1, r, n)


def fila(s):
    """La striscia nera dei finestrini: a sinistra arriva in coda e finisce tonda, a destra si ferma alla porta di dietro."""
    a = [(-3.83, Z0), (-3.90, Z1)]
    if s > 0:
        q = [(6.15 - 0.17 * (1 - math.cos(t)), Z1 - 0.17 * (1 - math.sin(t))) for t in np.linspace(math.pi / 2, 0, 5)]
        return a + q + [(6.15, Z0 + 0.10), (6.12, Z0 + 0.03), (6.05, Z0)]
    return a + [(4.17, Z1), (4.17, Z0)]


def vetri(off, bm, ap):
    co.finestra(bm, [(x + math.copysign(0.052, x), z) for x, z in PARABREZZA], "fronte", 1, lambda f: avanti(f, 1) and centro(f).z > 1.4)
    for s in (1, -1):
        co.finestra(bm, DEFLETTORE, "fianco", s, lambda f, s=s: lato(f, s) and centro(f).y < -4.9)
        co.finestra(bm, fila(s), "fianco", s, lambda f, s=s: lato(f, s))
    co.finestra(bm, LUNOTTO, "dietro", 1, lambda f: indietro(f, 1))
    zone = [("Windshield", [(x * 0.975, 1.527 if z < 1.6 else z - 0.025 if z > 2.6 else z) for x, z in PARABREZZA], "fronte", 1, avanti),
            ("Glass_Rear", [(x * 0.975, 2.29 + (z - 2.29) * 0.94) for x, z in LUNOTTO], "dietro", 1, indietro)]
    porte = {1: ("Glass_Driver", [(-4.955, 1.60), (-4.93, 1.56), (-4.30, 1.55), (-4.20, 1.58), (-4.145, 1.66), (-4.135, 2.60), (-4.17, 2.655), (-4.95, 2.655)]),
             -1: ("Glass_Passanger", riq(-4.845, 1.57, -4.165, 2.625, 0.05))}
    for s, (nome, q) in porte.items():
        co.finestra(bm, q, "fianco", s, lambda f, s=s: lato(f, s) and centro(f).y > -5.02)
        zone.append((nome, [(-4.545 + (y + 4.545) * 0.945, 2.10 + (z - 2.10) * 0.965) for y, z in q], "fianco", s, lato))
        zone.append(("Glass_Side_%d" % (2 if s > 0 else 3), [(-5.293, 1.527), (-5.09, 1.527), (-5.062, 1.58), (-5.038, 2.60), (-5.052, 2.67), (-5.10, 2.71)], "fianco", s, lato))
        m = MONTANTI_SX if s > 0 else MONTANTI_DX
        for i, (a, b) in enumerate(zip(m, m[1:])):
            a, b = a + (0.045 if i else 0.03), b - 0.045
            q = [(a + (0.035 if i == 0 else 0), Z0 + 0.035), (b, Z0 + 0.035), (b, Z1 - 0.03), (a - (0.035 if i == 0 else 0), Z1 - 0.03)]
            if b > 6:
                q = [(a, Z0 + 0.035), (b - 0.07, Z0 + 0.035), (b - 0.015, Z0 + 0.09), (b, Z0 + 0.2), (b - 0.01, Z1 - 0.18), (b - 0.05, Z1 - 0.09), (b - 0.14, Z1 - 0.035), (a, Z1 - 0.03)]
            zone.append(("Glass_Side_%d" % (4 + i + (0 if s > 0 else 7)), q, "fianco", s, lato))
            zb = 2.49
            ym = (a + b) / 2
            for y0, y1, z0, z1, dove in ((a - 0.01, min(b, 6.08) + 0.01, zb - 0.02, zb + 0.02, ap.nero), (ym - 0.022, ym + 0.022, zb + 0.02, Z1 - 0.03, ap.chiaro)):
                kit.unisci(dove, kit.loft([[tuple(ap.fianco(y, z, s, h)) for z, h in ((z0, -0.012), (z0, 0.004), (z1, 0.004), (z1, -0.012))] for y in (y0, y1)]))
    # destra: vetro basso della porta davanti, porta di dietro, finestrino di coda
    for i, (q, g) in enumerate(((riq(-4.845, 0.76, -4.165, 1.24, 0.03), 0.93), (riq(4.30, 1.93, 5.00, 2.77, 0.05), 0.93), (riq(5.20, 1.90, 6.13, 2.80, 0.10, 3), 0.95))):
        co.finestra(bm, q, "fianco", -1, lambda f: lato(f, -1))
        cy, cz = (np.min(q, 0) + np.max(q, 0)) / 2
        zone.append(("Glass_Side_%d" % (16 + i), [(cy + (y - cy) * g, cz + (z - cz) * g) for y, z in q], "fianco", -1, lato))
    co.lastre(off, bm, zone)
    return zone


def giunta(ap, y, z0, passo=0.18):
    """Una giunta che sale da un fianco, passa sul tetto e scende dall'altro."""
    su = [z for z in (z0, 0.9, 1.5, 1.8, 2.3, 2.77, 2.86) if z >= z0]
    a = [ap.fianco(y, z, 1) for z in su] + [ap.sopra(x, y) for x in (1.09, 1.04, 0.95, 0.8, 0.5, 0)]
    return a + [Vector((-p.x, p.y, p.z)) for p in a[-2::-1]]


def linee(bm, ap):
    ap.filo(giunta(ap, Y_CUFFIA, BASSO + 0.01), 0.014, 0.003, passo=0.25)
    ap.filo(giunta(ap, Y_CODA, 1.0), 0.012, 0.003, passo=0.25)
    for s in (1, -1):
        v = lambda y, z0, z1, l=0.009: ap.filo([ap.fianco(y, z, s) for z in np.linspace(z0, z1, 4)], l)
        ys = np.linspace(Y_CUFFIA + 0.01, Y_CODA - 0.01, 8)
        ap.filo([ap.fianco(y, 2.868, s) for y in ys], 0.020, 0.010, passo=1.6)                       # gocciolatoio
        tratti = [(Y_CUFFIA + 0.01, Y_CODA - 0.01)] if s > 0 else [(Y_CUFFIA + 0.01, 4.235), (5.135, Y_CODA - 0.01)]
        for a, b in tratti:                                                                      # modanatura scura lungo il fianco
            ap.filo([ap.fianco(y, FASCIA, s) for y in np.linspace(a, b, 5)], 0.045, 0.009, passo=1.6)
        for y in VANI[s]:
            v(y, BASSO + 0.01, FASCIA - 0.03)
        for y in CHIUSURE[s]:
            ap.blocco(ap.nero, y, 0.465, s, 0.085, 0.105)
        for y, r in ((Y_ANT, 0.655), (Y_POST, 0.655)):                                            # orlo dei passaruota
            t = np.linspace(math.radians(-17), math.radians(197), 21)
            kit.unisci(ap.tinta, kit.loft([[(s * (abs(ap.fianco(y + (r + d) * math.cos(q), max(0.31, R + (r + d) * math.sin(q)), s).x) + h), y + (r + d) * math.cos(q), R + (r + d) * math.sin(q))
                                             for d, h in ((-0.006, -0.05), (-0.006, 0.010), (0.012, 0.016), (0.040, 0.012), (0.052, -0.01))] for q in t]))
        # sfiati neri sul bordo del tetto, in coda
        co.finestra(bm, [(3.90, 2.905), (4.86, 2.905), (4.76, 2.972), (4.00, 2.972)], "fianco", s, lambda f, s=s: centro(f).x * s > 0.8 and centro(f).z > 2.8)
        # frecce laterali
    # porta di guida a sinistra
    ap.filo([ap.fianco(y, z, 1) for y, z in ((-4.995, BASSO + 0.02), (-4.995, 1.0), (-4.985, 1.6), (-4.975, 2.2), (-4.97, 2.668), (-4.14, 2.668))], 0.011)
    ap.blocco(ap.nero, -4.24, 1.285, 1, 0.17, 0.045, 0.016)
    ap.blocco(ap.nero, -4.955, 0.86, 1, 0.05, 0.10)
    # porta davanti a destra, porta di dietro
    ap.filo([ap.fianco(y, z, -1) for y, z in ((-4.935, BASSO + 0.02), (-4.935, 1.2), (-4.925, 1.9), (-4.925, 2.685), (-4.14, 2.685))], 0.013)
    ap.blocco(ap.nero, -4.205, 1.42, -1, 0.045, 0.13, 0.014)
    ap.filo([ap.fianco(y, z, -1) for y, z in ((4.24, BASSO + 0.02), (4.24, 1.2), (4.24, 2.0), (4.24, 2.84), (5.13, 2.84), (5.13, 2.0), (5.13, 1.2), (5.13, BASSO + 0.02))], 0.011)
    ap.blocco(ap.nero, 5.075, 1.42, -1, 0.05, 0.13, 0.014)
    for s, y0, y1 in ((1, -4.95, -4.17), (-1, -4.90, -4.15)):                                       # sfiati sopra le porte
        co.finestra(bm, [(y0, 2.695), (y1, 2.695), (y1, 2.775), (y0, 2.775)], "fianco", s, lambda f, s=s: lato(f, s))
        for z in (2.72, 2.75):
            ap.filo([ap.fianco(y, z, s) for y in (y0 + 0.02, y1 - 0.02)], 0.008, 0.008, dove=ap.plastica)
    # griglie del motore, in coda
    for s, q, n in ((1, riq(5.10, 0.40, 6.08, 1.10, 0.07), 8), (-1, riq(5.21, 1.37, 6.12, 1.79, 0.07), 5)):
        kit.incavo_vista(bm, q, "fianco", s, fondo=0.022, scelta=lambda f, s=s: lato(f, s), convesso=True)
        (y0, z0), (y1, z1) = np.min(q, 0), np.max(q, 0)
        for z in np.linspace(z0, z1, n + 2)[1:-1]:
            x = abs(ap.fianco((y0 + y1) / 2, z, s).x)
            kit.prisma(ap.plastica, [(s * (x - 0.021), z + 0.020), (s * (x - 0.001), z - 0.004), (s * (x - 0.006), z - 0.016), (s * (x - 0.021), z + 0.004)], 1, y0 + 0.012, y1 - 0.012)
    # muso: sportello sotto il parabrezza con la piega bassa, presa d'aria nera
    q = [(-1.040, 0.865), (-1.046, 0.97), (-1.050, 1.300)] + [(x, 1.300) for x in np.linspace(-0.93, 0.93, 7)] + [(1.050, 1.300), (1.046, 0.97), (1.040, 0.865)]
    ap.filo([ap.davanti(x, z) for x, z in q], 0.011, 0.006, passo=0.12)
    ap.filo([ap.davanti(x, 0.970) for x in np.linspace(-1.04, 1.04, 9)], 0.022, 0.005, passo=0.3)
    ap.filo([ap.davanti(x, 0.945) for x in np.linspace(-1.03, 1.03, 9)], 0.030, 0.009, passo=0.3, dove=ap.tinta)
    ap.filo([ap.davanti(x, 1.462) for x in np.linspace(-0.45, 0.45, 5)], 0.030, 0.008, passo=0.3)
    # coda: cofano del motore, maniglia, sfiato
    q = [(-1.062, 0.875), (-1.070, 1.25), (-1.075, 1.590), (-0.6, 1.600), (0, 1.603), (0.6, 1.600), (1.075, 1.590), (1.070, 1.25), (1.062, 0.875)]
    ap.filo([ap.dietro(x, z) for x, z in q], 0.010, passo=0.25)
    ap.filo([ap.dietro(x, 1.70) for x in np.linspace(-1.02, 1.02, 7)], 0.030, 0.006, passo=0.3, dove=ap.tinta)
    y = ap.dietro(0, 0.98).y
    kit.scatola(ap.nero, -0.065, 0.065, y - 0.02, y + 0.010, 0.92, 1.05, smusso=0.006)


def paraurti(ap, luci):
    """Davanti e dietro: plastica nera che gira sugli spigoli, con il gradino a mezza altezza."""
    av, di = bmesh.new(), bmesh.new()
    pa = co.giro_pianta([(0, -5.425), (0.30, -5.422), (0.60, -5.412), (0.85, -5.395), (1.00, -5.370), (1.095, -5.315), (1.160, -5.225), (1.195, -5.130), (1.205, -4.990)])
    # il paraurti davanti: sopra sporge, sotto rientra; il bordo di fianco e' tagliato di sbieco
    co.a_profilo(av, pa, [(-0.12, 0.852), (-0.012, 0.852), (0.0, 0.838), (0.0, 0.560), (-0.012, 0.530), (-0.040, 0.515), (-0.055, 0.330), (-0.075, 0.298), (-0.20, 0.298), (-0.20, 0.852)])
    pp = [(0, 6.665), (0.35, 6.662), (0.70, 6.648), (0.95, 6.620), (1.08, 6.560), (1.160, 6.460), (1.205, 6.350), (1.216, 6.190)]
    co.a_profilo(di, co.giro_pianta(pp), lambda u: [(-0.10, 0.850), (-0.055, 0.850), (-0.040, 0.835), (-0.025, 0.616), (0.0, 0.590), (0.0, 0.545), (-0.022, 0.520), (-0.022, 0.345), (-0.035, 0.330), (-0.20, 0.330), (-0.20, 0.850)])
    for b in (av, di):
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.normal_update()
    davanti, dietro = co.Appoggio(av.copy()), co.Appoggio(di.copy())
    kit.incavo_vista(av, riq(-0.285, 0.60, 0.285, 0.765, 0.03), "fronte", fondo=0.05, scelta=lambda f: f.normal.y < -0.5, convesso=True)
    for s in (1, -1):
        colpo_av, colpo_di = (lambda x, z: davanti.tocca((x, -9, z), (0, 1, 0))), (lambda x, z: dietro.tocca((x, 9, z), (0, -1, 0)))
        x0, x1 = sorted((s * 0.700, s * 0.955))
        co.placca(luci["Headlights"], colpo_av, x0, x1, 0.633, 0.785, kit.rett_luce("faro_rettangolare"), n=3)
        co.cornice(ap.nero, colpo_av, x0 - 0.008, x1 + 0.008, 0.626, 0.792, 0.018, n=3)
        kit.scatola(ap.nero, s * 0.52 - 0.055, s * 0.52 + 0.055, davanti.davanti(s * 0.52, 0.42).y - 0.004, -5.25, 0.415, 0.440)
        # fanali dietro: rossa la striscia sotto, sopra arancione di fuori e bianca di dentro (chi guarda ha la destra a -X)
        for a, b, z0, z1, r, n in ((0.690, 1.085, 0.638, 0.717, ROSSO, 6), (0.850, 1.085, 0.725, 0.802, ARANCIO, 4), (0.690, 0.842, 0.725, 0.802, CHIARO, 2)):
            co.placca(luci["Taillights"], colpo_di, max(s * a, s * b), min(s * a, s * b), z0, z1, r, 0.012, n)
        co.cornice(ap.nero, colpo_di, max(s * 0.682, s * 1.093), min(s * 0.682, s * 1.093), 0.630, 0.810, 0.014, 0.016, 6)
        # frecce davanti, sullo spigolo, e lucine di fianco
        kit.luce_avvolta(luci["Headlights"], ap.src, raggi(ap, s), 1.115, 1.245, ARANCIO, sporge=0.030)
    y = davanti.davanti(0, 0.455).y
    kit.prisma(luci["Numberplate_Front"], [(y - 0.012, 0.400), (y + 0.01, 0.400), (y + 0.01, 0.510), (y - 0.012, 0.510)], 0, -0.26, 0.26)
    y = dietro.dietro(0, 0.71).y
    kit.prisma(luci["Numberplate_Rear"], [(y - 0.02, 0.655), (y + 0.014, 0.655), (y + 0.014, 0.768), (y - 0.02, 0.768)], 0, -0.26, 0.26)
    for s, l in ((1, ((-3.93, 1.165), (0.09, 0.77))), (-1, ((-3.85, 1.165), (0.18, 0.98), (4.62, 0.98)))):
        for y, z in l:
            b = bmesh.new()
            ap.blocco(b, y, z, s, 0.11, 0.045, 0.014)
            kit.uv_piano(b, b.faces[:], (0, 1, 0), (0, 0, 1), ARANCIO)
            kit.unisci(luci["Headlights"], b)
    return av, di


def raggi(ap, s):
    """Punti e direzioni della freccia sullo spigolo davanti, dalla parte del muso a quella del fianco (sinistra-destra di chi guarda)."""
    out = []
    for x in (1.105, 1.135, 1.165, 1.195):
        p, n = ap.tocca((s * x, -9, 1.18), (0, 1, 0))
        out.append(((p.x + n.x * 0.3, p.y + n.y * 0.3), (-n.x, -n.y)))
    return out if s > 0 else out[::-1]


def accessori(ap, bianco):
    for s in (1, -1):
        m = Vector((s * 1.435, -5.100, 2.13))
        co.specchio(ap, s, m, 0.47, 0.22)
        for z, zp in ((2.415, 2.450), (1.765, 1.810)):
            p = ap.fianco(-4.99, z, s)
            q = Vector((m.x, m.y - 0.02, zp))
            co.tubi(ap.nero, [p, p.lerp(q, 0.55) + Vector((s * 0.02, -0.03, 0.015)), q, Vector((m.x, m.y - 0.02, m.z + (0.21 if z > 2 else -0.21)))], 0.013)
            ap.blocco(ap.nero, -4.99, z, s, 0.05, 0.07, 0.016)
    # tergicristalli
    for xb, xm, a, b in ((-0.95, -0.52, (-0.74, 1.585), (0.10, 1.570)), (0.80, 0.36, (-0.32, 1.635), (0.62, 1.672))):
        base, m = ap.davanti(xb, 1.430, 0.025), ap.davanti(xm, 1.600, 0.045)
        kit.disco(ap.nero, base + Vector((0, 0.03, 0)), (0, -1, 0), 0.032, seg=8, spessore=0.05)
        kit.tubo(ap.nero, base, m, 0.012, seg=5, r2=0.008)
        co.tubi(ap.nero, [ap.davanti(x, z, 0.018) for x, z in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b)], 0.010, 4)
    # numero del mezzo
    p, n = ap.tocca((0, -9, 1.365), (0, 1, 0))
    co.appoggia_scritta(bianco, "4431", 0.085, p, n)
    for s in (1, -1):
        y = -2.10 if s > 0 else -3.86
        p, n = ap.tocca((4 * s, y, 0.385), (-s, 0, 0))
        co.appoggia_scritta(bianco, "4431", 0.055, p, n)


def interni(off, blu):
    co.salone(off, blu, -3.05, 5.75, 1.12, 0.80, 1.09, salta=lambda y, s: s < 0 and 4.0 < y < 5.3)
    co.posto_guida(off, 0.62, -4.42, 0.93, (-5.22, -4.98, 0.80, 1.52, 0.98), blu=blu)
    bm = bmesh.new()
    kit.scatola(bm, 0.02, 1.10, -5.20, -3.55, 0.90, 0.93)                                  # pedana di guida
    for i, z in enumerate((0.42, 0.66, 0.90)):                                            # gradini della porta davanti
        kit.scatola(bm, -1.14 + 0.28 * i, 0.02, -4.95, -4.10, max(BASSO + 0.02, z - 0.24), z)
    kit.scatola(bm, 0.0, 0.03, -4.10, -3.62, 0.93, 1.90)
    kit.scatola(bm, 0.05, 1.08, -3.66, -3.62, 0.93, 1.95)                                  # paratia dietro chi guida
    kit.scatola(bm, -1.0, 1.0, -5.10, -5.02, 2.56, 2.74)                                   # tendina e cartello in alto
    co.tubi(bm, [(-0.30, -3.75, 1.12), (-0.30, -3.75, 2.70)], 0.018, 6)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior_Avanti", bm, off.m("interni"))


def main():
    off = kit.Officina("autobus_sud_estremo")
    blu, bianco_m = co.materiale("Sedile_Blu", (0.10, 0.19, 0.42)), co.materiale("Scritta_Bianca", (0.93, 0.93, 0.90))
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = forma.lamiera()
    ap = co.Appoggio(bm.copy())
    if "blocco" in kit.argomenti():
        kit.uv_scatola(bm, bm.faces)
        kit.liscia(off.oggetto("Body", bm, off.m("corpo")), 32, pesata=True)
        co.ruote(off, R, Y_ANT, Y_POST)
        return off.consegna(kit.argomenti()[0])
    bm, vasche = kit.passaruota(bm, ARCO, x_fuori=1.20)
    vasche.free()
    bm.normal_update()
    co.vasche_nere(bm, ARCO)
    for f in bm.faces:                                                                    # il fondo, e dietro i paraurti
        m = centro(f)
        if (f.normal.z < -0.7 and m.z < 0.5) or (m.z < 0.86 and (m.y < -5.02 or m.y > 6.235) and abs(m.x) < 1.21):
            f.material_index = NERO
    zone = vetri(off, bm, ap)
    co.fodera(off, ap.src.copy(), zone)
    linee(bm, ap)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.2)
    print("[autobus] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    av, di = paraurti(ap, luci)
    bianco = bmesh.new()
    accessori(ap, bianco)
    co.chiudi(off, bm, ap, [("Bumper_Front", av, "sotto", kit.UV_PLASTICA), ("Bumper_Rear", di, "sotto", kit.UV_PLASTICA)])
    off.oggetto("Body_Numeri", bianco, bianco_m)
    co.ruote(off, R, Y_ANT, Y_POST)
    interni(off, blu)
    co.telaio(off, R, Y_ANT, Y_POST, BASSO, -4.9, 6.35)
    for nome, bl in luci.items():
        bl.normal_update()
        off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
