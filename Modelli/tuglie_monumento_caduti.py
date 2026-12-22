"""
Monumento ai Caduti di Tuglie, in piazza Garibaldi: stele di pietra chiara con la stella e la fiamma, donna di bronzo, aiuola fiorita.

    blender -b Modelli/tuglie_monumento_caduti.blend --python Modelli/tuglie_monumento_caduti.py            (-- bozza: senza la pulizia finale)
    blender -b Modelli/tuglie_monumento_caduti.blend --python Tools/blender_landmark.py -- esporta

Misure dalla foto "piazza" di Tools/sorgenti/tuglie_chiesa_madre/ (stessa camera della Chiesa Madre); lati e retro, che la foto non mostra,
sono rifatti uguali al davanti. Le scritte vere non si leggono: sulla targa e sulla lapide ci sono solo righe, nessun nome.
Unità: metri; x dall'asse della stele, z dal selciato, d in avanti.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, lathe, prism, tube  # noqa: E402
from scultura import corsa, curva, nastro, posa  # noqa: E402

ID = "tuglie_monumento_caduti"
PI, SC, BR, TE, CO, FG, FB, FV, FO = "tmc_pietra", "tmc_ombra", "tmc_bronzo", "tmc_terra", "tmc_cordolo", "tmc_gialli", "tmc_bianchi", "tmc_viola", "tmc_foglie"
kit.COLORS.update({PI: (0.77, 0.73, 0.62), SC: (0.55, 0.51, 0.42), BR: (0.27, 0.29, 0.22), TE: (0.28, 0.24, 0.16), CO: (0.74, 0.69, 0.58), FG: (0.82, 0.62, 0.16),
                   FB: (0.88, 0.86, 0.82), FV: (0.50, 0.38, 0.58), FO: (0.26, 0.36, 0.14)})
kit.TILE.update({PI: 2.4, SC: 1.0, BR: 1.2, TE: 2.0, CO: 2.0, FG: 0.4, FB: 0.4, FV: 0.4, FO: 0.6})
AIUOLA = (3.75, 3.45)                                       # mezza larghezza e mezza profondità


def giro(h, p=None):
    p = p or h
    return [(-h, -p), (-h, p), (h, p), (h, -p), (-h, -p)]


def piramide(mat, fette):
    """tronchi a pianta quadrata smussata uno sull'altro: fette = [(z, mezzo lato, smusso)]."""
    v = []
    for z, h, s in fette:
        v += [kit.P(x, z, d) for x, d in ((-h + s, -h), (h - s, -h), (h, -h + s), (h, h - s), (h - s, h), (-h + s, h), (-h, h - s), (-h, -h + s))]
    n = len(fette)
    kit.add(mat, v, [list(range(7, -1, -1)), list(range(8 * n - 8, 8 * n))]
            + [[8 * j + i, 8 * j + (i + 1) % 8, 8 * j + 8 + (i + 1) % 8, 8 * j + 8 + i] for j in range(n - 1) for i in range(8)])


def righe(mat, x0, x1, z0, z1, n, d, rng):
    for k in range(n):
        z = z1 - (z1 - z0) * (k + 0.5) / n
        w = (x1 - x0) / 2 * rng.uniform(0.62, 1.0)
        c = (x0 + x1) / 2
        box(mat, c - w, c + w, z - 0.008, z + 0.008, d - 0.01, d + 0.006)


def stele(S, sol):
    rng = random.Random(4)
    sol(True)
    for h, z0, z1 in ((1.58, 0.0, 0.77), (1.24, 0.77, 1.06), (0.90, 1.06, 1.66)):
        box(PI, -h, h, z0, z1, -h, h)
    sol(False)
    box(PI, -1.62, 1.62, 0.70, 0.79, -1.62, 1.62)
    corsa(PI, giro(0.90), [(0.10, 1.06), (0.10, 1.12), (0.04, 1.20), (0.0, 1.22)], -0.1)
    corsa(PI, giro(0.90), [(0.0, 1.56), (0.04, 1.58), (0.06, 1.63), (0.14, 1.68), (0.20, 1.70), (0.20, 1.77), (0.0, 1.80)], -0.5)
    for q in range(4):
        with_frame(q, lambda: [box(PI, x - 0.09, x + 0.09, 1.22, 1.56, 0.85, 0.93) for x in (-0.76, 0.76)])
    # dado: base a gradoni, faccia, cimasa
    sol(True)
    box(PI, -0.70, 0.70, 1.78, 1.94, -0.70, 0.70)
    box(PI, -0.52, 0.52, 1.94, 2.86, -0.52, 0.52)
    sol(False)
    corsa(PI, giro(0.52), [(0.13, 1.94), (0.13, 2.00), (0.07, 2.08), (0.02, 2.14), (0.0, 2.15)], -0.1)
    corsa(PI, giro(0.52), [(0.0, 2.80), (0.05, 2.84), (0.07, 2.92), (0.12, 2.95), (0.12, 3.02), (0.0, 3.08)], -0.4)
    # stele rastremata, spigoli smussati in basso e in cima
    sol(True)
    piramide(PI, [(3.02, 0.415, 0.015), (3.12, 0.41, 0.015), (3.40, 0.40, 0.015), (4.42, 0.365, 0.015), (4.60, 0.355, 0.015), (5.60, 0.315, 0.015), (5.78, 0.308, 0.07), (6.18, 0.292, 0.09),
                  (6.32, 0.245, 0.09), (6.40, 0.16, 0.05)])
    sol(False)
    for z, h in ((3.44, 0.401), (4.52, 0.362), (4.98, 0.343), (5.42, 0.325)):                    # fughe fra i conci
        for q in range(4):
            with_frame(q, lambda z=z, h=h: box(SC, -h + 0.02, h - 0.02, z - 0.006, z + 0.006, h - 0.02, h + 0.002))
    for q in range(4):                                     # stella e palmette su ogni lato
        with_frame(q, lambda: stella(0.0, 6.04, 0.17, 0.315))
    # davanti: targa di bronzo, festone, lapide
    box(BR, -0.30, 0.30, 3.42, 4.40, 0.34, 0.415)
    box(BR, -0.33, 0.33, 4.36, 4.43, 0.34, 0.43)
    box(BR, -0.33, 0.33, 3.40, 3.46, 0.36, 0.435)
    righe(SC, -0.23, 0.23, 3.52, 4.30, 13, 0.415, rng)
    box(PI, -0.36, 0.36, 2.60, 2.66, 0.50, 0.60)
    festone = curva([(-0.27, 2.52), (-0.20, 2.36), (0.0, 2.27), (0.20, 2.36), (0.27, 2.52)], 3)
    for i, (x, z) in enumerate(festone):
        ball(PI, x, z, 0.53, 0.045 + 0.035 * math.sin(math.pi * i / (len(festone) - 1)), seg=6)
    for s in (-1, 1):
        nastro(PI, [(s * 0.29, 2.55), (s * 0.31, 2.40), (s * 0.28, 2.26), (s * 0.32, 2.16)], 0.05, 0.50, 0.55)
    nastro(PI, [(0.0, 2.22), (0.0, 2.14)], 0.06, 0.50, 0.55)
    box(PI, -0.28, 0.28, 1.24, 1.50, 0.88, 0.93)
    righe(SC, -0.22, 0.22, 1.27, 1.47, 3, 0.93, rng)
    # fiamma di bronzo in cima
    lathe(BR, 0, 0, 6.38, [(0.0, 0.10), (0.05, 0.10), (0.09, 0.05), (0.13, 0.05), (0.18, 0.13), (0.24, 0.17), (0.26, 0.15)], seg=10)
    for k in range(5):
        t = 2.4 * k
        r = 0.0 if k == 0 else 0.07
        a, b, c = (r * math.cos(t), 6.60, r * math.sin(t)), (1.3 * r * math.cos(t + 0.7), 6.80, 1.3 * r * math.sin(t + 0.7)), (0.5 * r * math.cos(t + 1.5), 7.05 - 0.05 * k, 0.5 * r * math.sin(t + 1.5))
        tube(BR, a, b, 0.06, 0.045, seg=5)
        tube(BR, b, c, 0.045, 0.006, seg=5)
    # la donna di bronzo, in piedi sul lato destro, porge la palma verso la stele; a sinistra un ramo di palma posato
    f = kit.frame[:]
    girata(0.72, 0.62, math.radians(-62))
    posa(BR, S["mano_alzata"], 0.0, 1.78, 0.0, 1.0, -1)
    kit.frame[:] = f
    for k in range(9):
        t = k / 8
        a = (-0.98 + 0.55 * t, 1.84 + 0.28 * t, 0.62 - 0.05 * t)
        for s in (-1, 1):
            tube(BR, a, (a[0] + 0.20, a[1] + 0.02 + 0.03 * s, a[2] + s * (0.16 - 0.10 * t)), 0.018, 0.005, seg=4)
    tube(BR, (-1.02, 1.82, 0.62), (-0.28, 2.18, 0.56), 0.024, 0.012, seg=5)


def girata(x, d, a):
    """sposta il piano di lavoro nel punto (x, d) e lo gira di a attorno alla verticale."""
    cx, cy, ux, uy, nx, ny = kit.frame
    c, s = math.cos(a), math.sin(a)
    kit.frame[:] = [cx + ux * x + nx * d, cy + uy * x + ny * d, ux * c - uy * s, ux * s + uy * c, nx * c - ny * s, nx * s + ny * c]


def with_frame(q, fai):
    """la stessa cosa su uno dei quattro lati."""
    f = kit.frame[:]
    girata(0.0, 0.0, math.pi / 2 * q)
    fai()
    kit.frame[:] = f


def stella(x, z, r, d):
    pt = [(x + (r if k % 2 == 0 else 0.42 * r) * math.sin(math.pi * k / 5), z + (r if k % 2 == 0 else 0.42 * r) * math.cos(math.pi * k / 5)) for k in range(10)]
    for k in range(10):                                    # a rilievo, con le punte sfaccettate
        a, b = pt[k], pt[(k + 1) % 10]
        kit.add(BR, [kit.P(x, z, d + 0.035), kit.P(b[0], b[1], d - 0.02), kit.P(a[0], a[1], d - 0.02)], [[0, 1, 2]])
    for s in (-1, 1):
        for k in range(3):
            nastro(PI, [(x + s * (0.09 + 0.03 * k), z - 0.42 + 0.06 * k), (x + s * (0.17 + 0.02 * k), z - 0.30 + 0.07 * k)], 0.035, d - 0.04, d + 0.012)


def aiuola(sol):
    a, b = AIUOLA
    sol(True)
    for x0, x1, d0, d1 in ((-a, a, b - 0.32, b), (-a, a, -b, -b + 0.32), (-a, -a + 0.32, -b + 0.32, b - 0.32), (a - 0.32, a, -b + 0.32, b - 0.32)):
        box(CO, x0, x1, 0.0, 0.26, d0, d1)
    box(TE, -a + 0.3, a - 0.3, 0.0, 0.20, -b + 0.3, b - 0.3)
    sol(False)
    for q, h, p in ((0, a, b), (2, a, b), (1, b, a), (3, b, a)):                          # giunti del cordolo
        n = round(2 * h / 1.25)
        with_frame(q, lambda: [box(SC, x - 0.006, x + 0.006, 0.0, 0.262, p - 0.30, p + 0.003) for x in (-h + 2 * h * k / n for k in range(1, n))])
    rng = random.Random(1918)
    for riga, (e, passo) in enumerate(((0.47, 0.23), (0.70, 0.25), (0.96, 0.29))):
        lati = [(-a + e, -b + e), (a - e, -b + e), (a - e, b - e), (-a + e, b - e)]
        for (xa, da), (xb, db) in zip(lati, lati[1:] + lati[:1]):
            n = int(math.hypot(xb - xa, db - da) / passo)
            for k in range(n):
                t = (k + rng.uniform(0.2, 0.8)) / n
                x, d = xa + (xb - xa) * t + rng.uniform(-0.08, 0.08), da + (db - da) * t + rng.uniform(-0.08, 0.08)
                if max(abs(x), abs(d)) < 1.75:
                    continue
                mat = (FG if rng.random() < 0.72 else FB, FB if rng.random() < 0.45 else FG, FV)[riga]
                r = rng.uniform(0.10, 0.16) * (1.15 if riga == 2 else 1.0)
                lathe(FO, x, d, 0.19, [(0.0, r * 1.15), (0.07, r)], seg=6)
                lathe(mat, x, d, 0.24, [(0.0, r), (0.07, r * 0.92), (0.13 + 0.05 * (riga == 2), r * 0.45)], seg=6)


def main():
    kit.start()
    kit.set_frame((-1, 0), (1, 0))
    sol = scultura.collisioni_inizio()
    sol(False)
    S = scultura.santi()
    aiuola(sol)
    stele(S, sol)
    ob = kit.build(ID)
    if "bozza" not in sys.argv:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("tuglie_mc_", 1919, {
        PI: ("rumore", 128, 0.10, 0.004), SC: ("rumore", 64, 0.06, 0.0), BR: ("rumore", 128, 0.22, 0.004), TE: ("rumore", 64, 0.25, 0.05), CO: ("rumore", 128, 0.16, 0.012),
        FG: ("rumore", 64, 0.20, 0.12), FB: ("rumore", 64, 0.16, 0.10), FV: ("rumore", 64, 0.24, 0.12), FO: ("rumore", 64, 0.28, 0.16)})
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


main()
