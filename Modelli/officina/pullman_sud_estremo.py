"""Ricetta: Pullman delle Ferrovie del Sud Estremo (veicolo 437 del gioco), il gran turismo azzurro di meta' anni 2000, 12 metri: fatto da
zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- sei foto di mezzi uguali della stessa serie (tplitalia.it, galleria degli autobus; autori e indirizzi in pullman_sud_estremo_foto.json):
  i due fianchi quasi dritti, tre quarti davanti dai due lati, il muso da lontano, la coda. Dai punti riconosciuti in piu' foto e dalla
  simmetria del mezzo si ricava dov'era la macchina fotografica e poi la posizione vera di ogni linea (Tools/foto_simmetria.py: errore
  medio 1,1-2,6 pixel); i fianchi sono letti sulle foto raddrizzate, con una riga ogni 5 cm;
- scala dalla larghezza (2,55 m, il massimo di legge) e dalla lunghezza (12,0 m): il passo viene 5,80 m e le gomme escono tonde.
Muso verso -Y, sinistra = +X, terra a z = 0. Niente stemmi ne' scritte della casa vera.

Uso: blender -b --python Modelli/officina/pullman_sud_estremo.py -- <cartella>   prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/pullman_sud_estremo.py                 zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                                                         # noqa: E402
import corriera as co                                                              # noqa: E402
from corriera import ARANCIO, CHIARO, NERO, ROSSO, centro, tab                      # noqa: E402

R, Y_ANT, Y_POST = 0.505, -3.0, 2.80
BASSO, LINEA, Z0, Z1 = 0.30, 1.40, 2.135, 3.20                       # bordo sotto, fessura lunga, fascia nera dei finestrini
forma = co.Forma(
    quote=(BASSO, 0.40, 0.52, 0.72, 0.75, 1.05, 1.36, 1.68, 2.00, 2.30, 2.60, 2.88, 3.12, 3.27),
    larga=tab((0.30, 1.258), (0.52, 1.272), (1.68, 1.272), (2.00, 1.264), (2.13, 1.257), (3.18, 1.172), (3.27, 1.160)),
    muso=tab((0.30, -5.36), (0.40, -5.52), (0.52, -5.585), (0.72, -5.612), (0.75, -5.588), (1.05, -5.585), (1.36, -5.535), (2.0, -5.34), (2.6, -5.13), (3.12, -4.90), (3.27, -4.66)),
    coda=tab((0.30, 6.23), (0.40, 6.33), (0.52, 6.36), (0.75, 6.375), (1.36, 6.375), (1.78, 6.345), (2.45, 6.335), (2.88, 6.285), (3.12, 6.21), (3.27, 6.185)),
    spigolo_av=tab((0.30, 0.80), (2.0, 0.80), (3.27, 0.72)),
    spigolo_di=tab((0.30, 1.03), (2.0, 1.03), (3.27, 1.00)),
    bomba_av=0.048, bomba_di=0.028,
    incasso_av=(0.0, 0.0, tab((0.30, -4.97), (1.36, -4.99), (2.0, -4.90), (3.12, -4.50), (3.27, -4.27))),
    incasso_di=(0.0, 0.0, tab((0.30, 5.94), (2.13, 5.94), (3.27, 5.75))),
    gronda=3.27, colmo=(-3.60, 5.60),
    tetto_lato=tab((0, 0), (0.04, 0.085), (0.10, 0.120), (0.19, 0.138), (0.35, 0.155), (0.60, 0.178), (1, 0.200)),
    tetto_av=tab((0, 0), (0.04, 0.016), (0.10, 0.048), (0.19, 0.082), (0.35, 0.120), (0.60, 0.165), (1, 0.200)),
    tetto_di=tab((0, 0), (0.04, 0.140), (0.10, 0.180), (0.19, 0.188), (0.35, 0.192), (0.60, 0.196), (1, 0.200)),
    tondo=1.85, lato=(-4.2, 4.5), fondo=lambda y: max(0.0, min(0.12, (y - 4.5) * 0.066), min(0.05, (-4.7 - y) * 0.1)))

ARCO = [(-3.02, R, 0.632, 0.72), (2.85, R, 0.630, 0.60)]
CURVA = [(-3.30, 2.125), (-3.50, 2.110), (-3.70, 2.052), (-3.90, 1.955), (-4.10, 1.845), (-4.30, 1.700), (-4.50, 1.530)]     # onda della fascia nera
LATO_AV = {1: [(-4.50, 1.525), (-4.63, 1.490), (-4.75, 1.440), (-4.88, 1.412), (-5.215, 1.405)], -1: [(-4.50, 1.510), (-4.594, 1.440), (-4.78, 1.365), (-4.975, 1.340), (-5.215, 1.350)]}
MONTANTI = (-2.13, -0.12, 1.91, 4.03)                                # montanti neri fra i vetri, uguali sui due lati
PARABREZZA = [(-1.165, 1.440), (1.165, 1.440), (1.105, 2.28), (1.035, 2.76), (0.985, 2.93), (0.92, 2.97), (-0.92, 2.97), (-0.985, 2.93), (-1.035, 2.76), (-1.105, 2.28)]
GUIDA = [(-5.185, 1.445), (-4.883, 1.445), (-4.750, 1.468), (-4.640, 1.535), (-4.585, 1.610), (-4.600, 2.290), (-5.030, 2.200)]
PORTA = [(-5.150, 1.430), (-4.975, 1.385), (-4.779, 1.410), (-4.620, 1.480), (-4.600, 2.400), (-4.995, 2.330)]
ALTO = {1: [(-5.000, 2.330), (-4.910, 2.315), (-4.740, 2.365), (-4.540, 2.470), (-4.570, 2.850), (-4.860, 2.765)],
        -1: [(-4.950, 2.490), (-4.840, 2.500), (-4.700, 2.545), (-4.555, 2.650), (-4.570, 2.840), (-4.820, 2.815)]}
PANNELLO = [(-4.245, 1.795), (-4.470, 1.610), (-4.458, 2.700), (-4.360, 2.790), (-4.245, 2.880)]
LUNOTTO = [(-1.021, 2.457), (1.021, 2.457), (0.950, 3.240), (-0.950, 3.240)]
FARO = [(0.728, 0.840), (0.760, 0.893), (0.815, 0.932), (0.970, 0.950), (1.100, 0.948), (1.165, 0.930), (1.187, 0.910), (1.145, 0.864), (1.070, 0.832), (0.910, 0.823), (0.790, 0.821)]
FANALE = [(1.038, 1.568), (1.185, 1.348), (1.169, 1.199), (1.124, 1.019), (1.073, 0.857), (0.973, 0.734), (0.894, 0.717)]
CERCHI = [(1.095, 1.327, 0.056, "nero"), (1.083, 1.172, 0.056, ROSSO), (1.053, 1.022, 0.056, ROSSO), (1.016, 0.890, 0.045, ARANCIO), (0.975, 0.793, 0.033, CHIARO)]
VANI = {1: (-4.45, -3.73, -2.30, -0.13, 2.05, 3.54), -1: (-4.44, -3.73, -1.94, 0.13, 1.09, 2.04, 3.54, 4.56)}
LUCINE = {1: ((-4.08, 0.845), (-2.04, 0.843), (0.72, 0.840), (3.69, 0.830), (6.00, 0.825)), -1: ((-4.10, 0.870), (-0.965, 0.857), (1.225, 0.850), (3.69, 0.850), (6.04, 0.845))}

avanti = lambda f, s: centro(f).y < -4.62 and f.normal.y < -0.12
indietro = lambda f, s: centro(f).y > 6.0 and f.normal.y > 0.3
lato = lambda f, s: centro(f).x * s > 0.9
muso = lambda ap: (lambda x, z: ap.tocca((x, -9, z), (0, 1, 0)))
coda = lambda ap: (lambda x, z: ap.tocca((x, 9, z), (0, -1, 0)))


def riq(y0, z0, y1, z1, r=0.03, n=2):
    return kit.riquadro(y0, z0, y1, z1, r, n)


def vetri(off, bm, ap):
    # davanti: parabrezza e montanti in una sola zona nera, dalla gomma sotto al bordo del tetto
    co.finestra(bm, [(-1.200, 1.333), (1.200, 1.333), (1.225, 1.41), (1.205, 2.28), (1.175, 2.76), (1.150, 3.055), (1.045, 3.080), (0.55, 3.095), (-0.55, 3.095), (-1.045, 3.080), (-1.150, 3.055), (-1.175, 2.76), (-1.205, 2.28), (-1.225, 1.41)],
                "fronte", 1, lambda f: avanti(f, 1) and centro(f).z > 1.2)
    zone = [("Windshield", PARABREZZA, "fronte", 1, avanti)]
    for s in (1, -1):
        qui = lambda f, s=s: lato(f, s) and centro(f).z > 1.2
        co.finestra(bm, [(-3.30, Z0), (6.150, Z0), (6.055, 2.60), (5.945, Z1), (-3.30, Z1)], "fianco", s, qui)
        for (a, za), (b, zb) in zip(CURVA, CURVA[1:]):                                            # sotto l'onda, a fette
            co.finestra(bm, [(a, za), (a, Z1), (b, Z1), (b, zb)], "fianco", s, qui)
        co.finestra(bm, LATO_AV[s] + [(-5.050, 2.283), (-4.900, 2.79), (-4.840, 3.045), (-4.700, 3.110), (-4.560, 3.170), (-4.50, Z1)], "fianco", s, qui)
        zone += [("Glass_Driver" if s > 0 else "Glass_Passanger", GUIDA if s > 0 else PORTA, "fianco", s, lato),
                 ("Glass_Side_%d" % (2 if s > 0 else 3), ALTO[s], "fianco", s, lato)]
        n = 4 if s > 0 else 9
        m = MONTANTI
        zone += [("Glass_Side_%d" % n, [(m[0] - 0.05, 2.19), (-3.45, 2.17), (-3.45, 3.00), (m[0] - 0.05, 3.00)], "fianco", s, lato),
                 ("Glass_Side_%da" % n, [(-3.45, 2.17), (-4.15, 1.900), (-4.15, 2.88), (-4.10, 2.96), (-4.00, 3.00), (-3.45, 3.00)], "fianco", s, lato)]
        for i, (a, b) in enumerate(zip(m, m[1:])):
            zone.append(("Glass_Side_%d" % (n + 1 + i), [(a + 0.045, 2.19), (b - 0.045, 2.19), (b - 0.045, 3.00), (a + 0.045, 3.00)], "fianco", s, lato))
        zone.append(("Glass_Side_%d" % (n + 4), [(m[3] + 0.045, 2.19), (6.070, 2.19), (6.020, 2.55), (5.930, 3.00), (m[3] + 0.045, 3.00)], "fianco", s, lato))
        for y0, y1, z0, z1 in ((m[3] + 0.03, 6.00, 2.745, 2.790), (4.97, 5.01, 2.785, 3.00)):       # vasistas dell'ultimo finestrino
            kit.unisci(ap.nero, kit.loft([[tuple(ap.fianco(y, z, s, h)) for z, h in ((z0, -0.012), (z0, 0.005), (z1, 0.005), (z1, -0.012))] for y in (y0, y1)]))
        for q in ([(-4.70, 3.090), (-4.65, 3.105), (-4.60, 3.092)], [(-4.71, 2.955), (-4.63, 2.985), (-4.56, 3.033)], [(-4.72, 2.862), (-4.64, 2.885), (-4.56, 2.935)]):
            ap.filo([ap.fianco(y, z, s) for y, z in q], 0.018, 0.005, dove=ap.plastica)          # prese d'aria a virgola
        r = kit.decalco(ap.src, PANNELLO, "fianco", s, 0.006, 2)
        kit.unisci(ap.bianco, r[0])
        kit.unisci(ap.nero, scritta_su(ap, s))
    co.finestra(bm, LUNOTTO, "dietro", 1, lambda f: indietro(f, 1))
    zone.append(("Glass_Rear", [(-0.980, 2.520), (0.980, 2.520), (0.915, 3.200), (-0.915, 3.200)], "dietro", 1, indietro))
    co.lastre(off, bm, zone)
    return zone


def scritta_su(ap, s):
    """"Salento" scritto in verticale sul pannello bianco dietro la porta, da leggere col capo inclinato a sinistra."""
    bm = co.scritta("SALENTO", 0.115)
    for v in bm.verts:
        y, z = -4.350 - s * v.co.y, 2.240 + v.co.x
        v.co = ap.fianco(y, z, s, 0.0095)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.x * s < 0:
            f.normal_flip()
    return bm


def linee(bm, ap):
    # giunta della coda (gira sul tetto), gocciolatoio, fessura del paraurti
    su = [(6.180, 0.42), (6.178, 0.53), (6.172, 0.9), (6.165, 1.4), (6.150, 2.13), (6.055, 2.62), (5.950, 3.18), (5.930, 3.23), (5.915, 3.265)]
    a = [ap.fianco(y, z, 1) for y, z in su] + [ap.sopra(x, y) for x, y in ((1.145, 5.900), (1.125, 5.890), (1.10, 5.880), (1.05, 5.870), (1.0, 5.86), (0.95, 5.86), (0.85, 5.86), (0.75, 5.86), (0.4, 5.86), (0, 5.86))]
    ap.filo(a + [Vector((-p.x, p.y, p.z)) for p in a[-2::-1]], 0.020, 0.006, passo=0.25)
    giro = [ap.davanti(x, 0.735) for x in (0, 0.3, 0.6, 0.8, 0.88, 0.95, 1.02, 1.08, 1.13, 1.17)] + [ap.fianco(-5.275, 0.735, 1)]
    ap.filo([Vector((-p.x, p.y, p.z)) for p in giro[:0:-1]] + giro, 0.020, 0.008, passo=0.06)
    for s in (1, -1):
        F = lambda pts, l=0.010, h=0.003, p=0.5, d=None, s=s: ap.filo([ap.fianco(y, z, s) for y, z in pts], l, h, passo=p, dove=d)
        for z, l, h in ((3.272, 0.028, 0.012), (3.205, 0.012, 0.004)):
            F([(y, z) for y in (-4.22, -3, -1.5, 0, 1.5, 3, 4.5, 5.78)], l, h, 1.6)
        # onda: gomma nera sul bordo della fascia
        F([(6.13, Z0), (3.5, Z0), (1.0, Z0), (-1.5, Z0), (-3.0, 2.133)] + CURVA, 0.022, 0.007, 1.2)
        F([(y, LINEA) for y in ((-4.48, -2.5, -0.5, 1.5, 3.2, 4.54) if s > 0 else (1.10, 2.5, 4.3, 5.7, 5.95, 6.08, 6.155))], 0.013, 0.005, 1.6)
        if s < 0:
            F([(y, LINEA) for y in (-4.44, -3, -1.5, 0.12)], 0.013, 0.005, 1.6)
        for y in VANI[s]:
            F([(y, z) for z in (BASSO + 0.012 + forma.fondo(y), 0.42, 0.52, 1.0, LINEA - 0.01)], 0.010, 0.004)
        for y, r in ((ARCO[0][0], ARCO[0][2]), (ARCO[1][0], ARCO[1][2])):                          # orlo di gomma dei passaruota
            t = np.linspace(math.radians(-18), math.radians(198), 21)
            kit.unisci(ap.nero, kit.loft([[(s * (abs(ap.fianco(y + (r + d) * math.cos(q), max(0.31, R + (r + d) * math.sin(q)), s).x) + h), y + (r + d) * math.cos(q), R + (r + d) * math.sin(q))
                                             for d, h in ((-0.006, -0.05), (-0.006, 0.006), (0.012, 0.009), (0.024, -0.01))] for q in t]))
        for y, z in LUCINE[s]:
            lucina(ap, y, z, s, 0.145, 0.034, ARANCIO)
        lucina(ap, -4.085, 0.710, s, 0.125, 0.062, ROSSO)
        for y, z in (((-4.10, 0.560),) if s > 0 else ((4.06, 0.560), (1.575, 0.565))):                 # chiusure dei vani
            ap.blocco(ap.nero, y, z, s, 0.165, 0.095)
        y0, z0 = (-5.090, 0.362) if s < 0 else (-5.090, 0.360)
        F([(-5.262, 1.34), (-5.280, 1.05), (-5.280, 0.72), (-5.232, 0.52), (-5.170, 0.42), (y0, z0)], 0.045 if s < 0 else 0.013, 0.006 if s < 0 else 0.003, 0.12)
        # coda: fessura del paraurti che gira sullo spigolo
        ap.filo([ap.dietro(s * 1.085, 0.858), ap.dietro(s * 1.17, 0.854), ap.fianco(6.175, 0.850, s)], 0.012, 0.003, passo=0.1)
    # sinistra: sportello di guida, vano del motore, griglie
    ap.filo([ap.fianco(y, 0.750, 1) for y in (-5.27, -5.20, -5.10, -4.98, -4.8, -4.46)], 0.011, 0.004, passo=0.12)
    ap.filo([ap.fianco(y, z, 1) for y, z in ((4.55, BASSO + 0.02), (4.55, 0.42), (4.55, 0.52), (4.55, 0.9), (4.55, 1.53), (5.3, 1.53), (5.9, 1.53), (6.05, 1.53), (6.155, 1.53))], 0.011)
    for q, n in ((riq(4.70, 0.51, 5.92, 1.24, 0.015, 1), 12), (riq(3.55, 1.49, 4.00, 1.66, 0.01, 1), 4)):
        kit.incavo_vista(bm, q, "fianco", 1, fondo=0.020, scelta=lambda f: lato(f, 1), convesso=True)
        (y0, z0), (y1, z1) = np.min(q, 0), np.max(q, 0)
        for z in np.linspace(z0, z1, n + 2)[1:-1]:
            x = ap.fianco((y0 + y1) / 2, z, 1).x
            kit.prisma(ap.tinta, [(x - 0.019, z + 0.016), (x, z - 0.004), (x - 0.004, z - 0.014), (x - 0.019, z + 0.002)], 1, y0 + 0.006, y1 - 0.006)
    # destra: porta davanti e porta di mezzo con la gomma nera attorno, sportellino, bocchettoni
    ap.filo([ap.fianco(y, z, -1) for y, z in ((-4.535, 0.33), (-4.535, 0.41), (-4.535, 0.52), (-4.535, 0.9), (-4.535, 1.5), (-4.525, 2.2), (-4.515, 2.66))], 0.048, 0.007)
    ap.filo([ap.fianco(y, z, -1) for y, z in ((0.213, 0.32), (0.213, 0.41), (0.213, 0.52), (0.213, 1.2), (0.213, 2.065), (1.005, 2.065), (1.005, 1.2), (1.005, 0.52), (1.005, 0.41), (1.005, 0.32))], 0.046, 0.007)
    for y, z in ((-4.640, 1.045), (0.900, 1.045)):
        ap.blocco(ap.nero, y, z, -1, 0.080, 0.145, 0.012)
    ap.filo([ap.fianco(y, z, -1) for y, z in ((-2.41, 1.13), (-2.61, 1.13), (-2.61, 1.31), (-2.41, 1.31))], 0.007, chiusa=True)
    for y in (-4.130, 1.410):
        p = ap.fianco(y, 1.100, -1, 0.004)
        kit.disco(ap.chiaro, p, (-1, 0, 0), 0.046, seg=12, spessore=0.02)
        kit.luce_tonda(ap.luci["Headlights"], p + Vector((-0.004, 0, 0)), (-1, 0, 0), 0.034, ARANCIO, seg=10)


def lucina(ap, y, z, s, dy, dz, rett):
    """Lucina o catarifrangente ovale sul fianco."""
    p, n = ap.tocca((4 * s, y, z), (-s, 0, 0))
    b = bmesh.new()
    kit.scatola(b, *sorted((p.x - s * 0.02, p.x + s * 0.016)), y - dy / 2, y + dy / 2, z - dz / 2, z + dz / 2, smusso=min(dz * 0.45, 0.014))
    kit.uv_piano(b, b.faces[:], (0, 1, 0), (0, 0, 1), rett)
    kit.unisci(ap.luci["Headlights" if rett is ARANCIO else "Taillights"], b)


def davanti(ap):
    luci, colpo = ap.luci, muso(ap)
    ap.filo([ap.davanti(x, z) for x, z in ((-1.185, 1.272), (-1.1, 1.268), (-1.0, 1.262), (-0.9, 1.255), (-0.74, 1.245), (-0.27, 1.222), (0.27, 1.222), (0.74, 1.245), (0.9, 1.255), (1.0, 1.262), (1.1, 1.268), (1.185, 1.272))], 0.012, 0.007, passo=0.08)
    ap.filo([ap.davanti(x, 1.368) for x in np.linspace(-1.17, 1.17, 11)], 0.060, 0.012, passo=0.2)       # gomma sotto il parabrezza
    ap.filo([ap.davanti(x, 3.093 - 0.018 * max(0, abs(x) - 0.55)) for x in np.linspace(-0.90, 0.90, 13)], 0.018, 0.006, passo=0.1)
    for z, x1 in ((0.965, 0.70), (0.800, 1.02)):                                                     # le due pieghe del musetto
        ap.filo([ap.davanti(x, z) for x in np.linspace(-x1, x1, 9)], 0.034, 0.005, passo=0.3, dove=ap.tinta)
    ap.filo([ap.davanti(x, z) for x, z in ((-0.53, 0.475), (-0.505, 0.545), (-0.465, 0.590), (-0.373, 0.612), (0, 0.614), (0.373, 0.612), (0.465, 0.590), (0.505, 0.545), (0.53, 0.475))], 0.012, 0.007, passo=0.05)
    kit.unisci(ap.chiaro, kit.decalco(ap.src, [(-0.120, 0.942), (0.120, 0.942), (0.085, 0.892), (0.0, 0.860), (-0.085, 0.892)], "fronte", 1, 0.012, 1)[0])
    for s in (1, -1):
        ap.filo([ap.davanti(s * x, z) for x, z in ((0.672, 0.725), (0.676, 0.66), (0.700, 0.58), (0.735, 0.50), (0.780, 0.43))], 0.011, 0.007, passo=0.05)
        faro = [(s * x, z) for x, z in FARO][::s]
        kit.unisci(ap.nero, kit.decalco(ap.src, faro, "fronte", 1, 0.006, 2)[0])
        ap.filo([ap.davanti(x, z) for x, z in faro], 0.014, 0.012, chiusa=True, passo=0.10)
        for x, r, k in ((0.862, 0.052, "faro_tondo"), (0.995, 0.055, "faro_tondo")):
            p, n = colpo(s * x, 0.884)
            kit.luce_tonda(luci["Headlights"], p + n * 0.010, n, r, kit.rett_luce(k), seg=14, spessore=0.02, bombatura=0.014, anelli=2)
        kit.luce(luci["Headlights"], ap.src, [(s * x, z) for x, z in ((1.066, 0.850), (1.066, 0.930), (1.140, 0.930), (1.172, 0.910), (1.135, 0.872))][::-s], "fronte", CHIARO, 1, 0.010, 1)
        p, n = colpo(s * 0.910, 0.552)
        kit.disco(ap.nero, p + n * 0.004, n, 0.044, seg=12, spessore=0.03)
        kit.luce_tonda(luci["Headlights"], p + n * 0.008, n, 0.031, kit.rett_luce("faro_tondo"), seg=10)
        p, n = colpo(s * 0.650, 0.628)
        kit.disco(ap.nero, p + n * 0.004, n, 0.020, seg=8, spessore=0.02)
        p, n = colpo(s * 0.928, 3.142)
        kit.luce_tonda(luci["Headlights"], p + n * 0.012, n, 0.022, CHIARO, seg=8, spessore=0.03)
    y = ap.davanti(0, 0.550).y
    kit.prisma(luci["Numberplate_Front"], [(y - 0.014, 0.492), (y + 0.02, 0.492), (y + 0.02, 0.602), (y - 0.014, 0.602)], 0, -0.18, 0.18)
    # tergicristalli: due bracci che si incrociano, impugnati vicino agli spigoli
    for b, g, a, c in (((-0.704, 1.300), (-0.134, 1.544), (-0.478, 1.576), (0.467, 1.583)), ((0.960, 1.276), (0.126, 1.470), (-0.335, 1.455), (0.561, 1.479))):
        base, m = ap.davanti(*b, 0.030), ap.davanti(*g, 0.045)
        kit.disco(ap.nero, base + Vector((0, 0.02, 0)), (0, -1, 0), 0.034, seg=8, spessore=0.05)
        co.tubi(ap.nero, [base, ap.davanti((b[0] + g[0]) / 2, (b[1] + g[1]) / 2 + 0.01, 0.050), m], 0.012, 5)
        co.tubi(ap.nero, [ap.davanti(*a, 0.018), ap.davanti((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, 0.018), ap.davanti(*c, 0.018)], 0.010, 4)
    p = ap.sopra(0.14, -4.10)
    kit.tubo(ap.nero, p, p + Vector((0.0, 0.0, 0.05)), 0.018, seg=6)
    kit.tubo(ap.nero, p + Vector((0, 0, 0.04)), p + Vector((0.0, 0.26, 0.42)), 0.005, seg=4, r2=0.003)
    p, n = colpo(0.767, 1.100)
    co.appoggia_scritta(ap.bianco, "4737", 0.068, p, n)
    for s, y, z in ((1, -2.17, 0.385), (-1, -4.085, 0.495)):
        p, n = ap.tocca((4 * s, y, z), (-s, 0, 0))
        co.appoggia_scritta(ap.bianco, "4737", 0.060, p, n)


def dietro(bm, ap):
    luci, colpo = ap.luci, coda(ap)
    q = [(-1.0, 1.708), (1.0, 1.708), (1.005, 1.785), (-1.005, 1.785)]                              # solco fra portellone e cofano, con la griglia a V
    for p in (q, [(-0.372, 1.712), (-0.205, 1.520), (-0.05, 1.402), (0.05, 1.402), (0.205, 1.520), (0.372, 1.712)]):
        co.finestra(bm, p, "dietro", 1, lambda f: indietro(f, 1))
    for z, x in ((1.655, 0.31), (1.600, 0.26), (1.545, 0.21), (1.490, 0.15), (1.440, 0.085)):
        ap.filo([ap.dietro(-x, z), ap.dietro(x, z)], 0.010, 0.006, dove=ap.plastica)
    for s in (1, -1):
        ap.filo([ap.dietro(s * x, z) for x, z in ((1.021, 2.45), (1.018, 2.1), (1.010, 1.785))], 0.012, 0.003, passo=0.3)
        f = [(s * x, z) for x, z in FANALE][::s]
        kit.unisci(ap.chiaro, kit.decalco(ap.src, f, "dietro", 1, 0.008, 3)[0])
        ap.filo([ap.dietro(x, z) for x, z in f], 0.012, 0.010, chiusa=True, passo=0.12)
        for x, z, r, c in CERCHI:
            p, n = colpo(s * x, z)
            kit.disco(ap.nero, p + n * 0.012, n, r + 0.006, seg=14, spessore=0.03)
            if c == "nero":
                kit.luce_tonda(luci["Taillights"], p + n * 0.013, n, r, kit.UV_NERO_LUCI * 2, seg=14, spessore=0.01, bombatura=0.016, anelli=2)
            else:
                kit.luce_tonda(luci["Taillights"], p + n * 0.013, n, r, c, seg=14, spessore=0.01, bombatura=0.016, anelli=2)
        # angoli scuri sopra il lunotto col fanalino tondo
        kit.unisci(ap.nero, kit.decalco(ap.src, [(s * 0.550, 3.258), (s * 0.945, 3.262), (s * 0.925, 3.395), (s * 0.755, 3.405)][::s], "dietro", 1, 0.005, 2)[0])
        p, n = colpo(s * 0.875, 3.335)
        kit.luce_tonda(luci["Taillights"], p + n * 0.010, n, 0.036, ROSSO, seg=12, spessore=0.02, bombatura=0.010, anelli=2)
        co.placca(luci["Taillights"], colpo, max(s * 0.770, s * 0.950), min(s * 0.770, s * 0.950), 0.535, 0.580, ROSSO, 0.012, 2)
        co.cornice(ap.nero, colpo, max(s * 0.765, s * 0.955), min(s * 0.765, s * 0.955), 0.530, 0.585, 0.010, 0.012, 2)
    co.placca(luci["Taillights"], colpo, 0.170, -0.170, 3.318, 3.350, ROSSO, 0.012, 2)
    ap.filo([ap.dietro(x, z) for x, z in ((-0.900, 0.712), (-0.45, 0.708), (0, 0.706), (0.45, 0.708), (0.900, 0.712))], 0.016, 0.004, passo=0.2)
    kit.unisci(ap.chiaro, kit.decalco(ap.src, [(-0.215, 0.722), (0.215, 0.722), (0.040, 0.792), (-0.040, 0.792)], "dietro", 1, 0.012, 1)[0])
    y = ap.dietro(0, 0.52).y
    kit.prisma(luci["Numberplate_Rear"], [(y - 0.02, 0.460), (y + 0.014, 0.460), (y + 0.014, 0.572), (y - 0.02, 0.572)], 0, -0.26, 0.26)
    for t, z, h in (("FERROVIE DEL SUD ESTREMO", 2.190, 0.105), ("4737", 1.960, 0.080)):
        b = co.scritta(t, h)
        for v in b.verts:                                                                       # la coda e' bombata: le lettere la seguono
            v.co = ap.dietro(-v.co.x, z + v.co.y, 0.006)
        b.normal_update()
        for f in b.faces:
            if f.normal.y < 0:
                f.normal_flip()
        kit.unisci(ap.bianco, b)


def orecchio(ap, s):
    """Specchio a orecchio: il braccio esce dal montante in alto, gira in avanti e scende davanti al parabrezza."""
    giro = [(1.120, -4.720, 2.965, 0.034, 0.060), (1.185, -4.900, 3.020, 0.034, 0.058), (1.245, -5.100, 3.045, 0.036, 0.056), (1.270, -5.255, 3.020, 0.052, 0.056),
            (1.268, -5.345, 2.945, 0.082, 0.056), (1.268, -5.375, 2.860, 0.098, 0.056), (1.270, -5.435, 2.600, 0.102, 0.056), (1.272, -5.490, 2.370, 0.100, 0.052), (1.272, -5.498, 2.335, 0.088, 0.038)]
    P = [Vector(g[:3]) for g in giro]
    anelli = []
    for i, (x, y, z, a, b) in enumerate(giro):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = Vector((1, 0, 0))
        w = d.cross(u).normalized()
        u = w.cross(d).normalized()
        anelli.append([tuple(Vector((s * p.x, p.y, p.z))) for p in (P[i] + u * a * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)) + w * b * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t))
                                                                    for t in np.linspace(0, 2 * math.pi, 11)[:-1])])
    b = kit.loft(anelli)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    kit.unisci(ap.tinta, b)
    q = [(-0.080, 2.850, -5.317), (0.080, 2.850, -5.317), (0.084, 2.600, -5.374), (0.080, 2.375, -5.428), (-0.080, 2.375, -5.428), (-0.084, 2.600, -5.374)]
    f = ap.cromo.faces.new([ap.cromo.verts.new((s * 1.270 + x, y + 0.004, z)) for x, z, y in q])
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    ap.blocco(ap.nero, -4.715, 2.965, s, 0.10, 0.19, 0.035, 0.012)


def tetto(ap):
    """Il condizionatore sul tetto: cassone davanti e carenatura piu' bassa dietro."""
    for giro in (((-4.10, 0.58, 3.440), (-4.00, 0.66, 3.490), (-3.80, 0.71, 3.520), (-3.40, 0.73, 3.532), (-2.20, 0.73, 3.532), (-2.12, 0.70, 3.500)),
                 ((-2.14, 0.80, 3.490), (-2.06, 0.82, 3.508), (-0.90, 0.82, 3.508), (-0.45, 0.79, 3.495), (-0.15, 0.70, 3.455))):
        an = []
        for y, w, z in giro:
            b = min(ap.sopra(k * (w + 0.10), y).z for k in (-1, 1)) - 0.012                       # il bordo resta fra lamiera e soffitto
            an.append([(-w - 0.10, y, b), (-w - 0.02, y, z - 0.035), (-w + 0.05, y, z - 0.006), (0, y, z), (w - 0.05, y, z - 0.006), (w + 0.02, y, z - 0.035), (w + 0.10, y, b)])
        b = kit.loft(an, False, False)
        b.normal_update()
        su = max(b.faces, key=lambda f: f.calc_center_median().z)
        if su.normal.z < 0:                                                                           # senza tappi il verso va deciso a mano
            bmesh.ops.reverse_faces(b, faces=b.faces[:])
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.normal.z < -0.5], context="FACES")          # il fondo spunterebbe nel soffitto
        kit.unisci(ap.tinta, b)
    kit.scatola(ap.nero, -0.735, 0.735, -2.16, -2.13, 3.44, 3.515)


def interni(off, blu):
    piano = 1.42
    co.salone(off, blu, -3.30, 5.45, piano, 0.80, 1.10, salta=lambda y, s: s < 0 and 0.0 < y < 1.3, tetto=3.17)
    co.posto_guida(off, 0.62, -4.32, 1.02, (-5.36, -4.98, 0.85, 1.50, 0.98), blu=blu)
    bm = bmesh.new()
    kit.scatola(bm, 0.02, 1.12, -5.20, -3.72, 0.98, 1.02)                                  # pedana di guida
    for i, z in enumerate((0.45, 0.69, 0.93, 1.17, piano)):                                 # gradini della porta davanti
        kit.scatola(bm, -1.16 + 0.24 * i, 0.02, -5.05 + 0.08 * i, -3.78, max(BASSO + 0.02, z - 0.24), z)
    kit.scatola(bm, 0.0, 0.03, -4.02, -3.78, 0.98, 1.95)
    kit.scatola(bm, -1.235, -1.215, -4.60, -3.76, 0.36, 1.50)                              # parete dietro la porta e fondo della scaletta
    kit.scatola(bm, -1.235, 0.03, -3.78, -3.76, 0.36, piano)
    kit.scatola(bm, 0.05, 1.10, -3.76, -3.72, 0.98, 2.15)                                  # paratia dietro chi guida
    kit.scatola(bm, -0.90, 0.90, -4.78, -4.72, 2.84, 3.06)                                  # tendina e cartello in alto
    co.tubi(bm, [(-0.20, -3.86, piano), (-0.20, -3.86, 3.12)], 0.018, 6)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior_Avanti", bm, off.m("interni"))


def main():
    off = kit.Officina("pullman_sud_estremo")
    blu, bianco_m = co.materiale("Sedile_Blu", (0.10, 0.19, 0.42)), co.materiale("Scritta_Bianca", (0.93, 0.93, 0.90))
    bm = forma.lamiera()
    ap = co.Appoggio(bm.copy())
    ap.luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    ap.bianco = bmesh.new()
    if "blocco" in kit.argomenti():
        kit.uv_scatola(bm, bm.faces)
        kit.liscia(off.oggetto("Body", bm, off.m("corpo")), 32, pesata=True)
        co.ruote(off, R, Y_ANT, Y_POST)
        return off.consegna(kit.argomenti()[0])
    bm, vasche = kit.passaruota(bm, ARCO, x_fuori=1.20)
    vasche.free()
    bm.normal_update()
    co.vasche_nere(bm, ARCO)
    for f in bm.faces:
        if f.normal.z < -0.7 and centro(f).z < 0.42:
            f.material_index = NERO
    zone = vetri(off, bm, ap)
    co.fodera(off, ap.src.copy(), zone, z_min=1.35, y_porta=-3.6)
    linee(bm, ap)
    dietro(bm, ap)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.2)
    print("[pullman] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    davanti(ap)
    for s in (1, -1):
        orecchio(ap, s)
    tetto(ap)
    co.chiudi(off, bm, ap)
    ap.bianco.normal_update()
    off.oggetto("Body_Numeri", ap.bianco, bianco_m)
    co.ruote(off, R, Y_ANT, Y_POST, x_fuori=1.225)
    interni(off, blu)
    co.telaio(off, R, Y_ANT, Y_POST, BASSO, -4.7, 5.55)
    for v in bpy.data.objects["Bottom"].data.vertices:                                      # in coda il fondo sale: motore e marmitta con lui
        if v.co.y > 4.0 and abs(abs(v.co.x) - 0.42) > 0.05:
            v.co.z += forma.fondo(v.co.y)
    for nome, bl in ap.luci.items():
        bl.normal_update()
        off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
