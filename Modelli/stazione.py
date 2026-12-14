"""Ferrovie del Sud Estremo: la stazioncina uguale per tutti i paesi (tranne Galatina, che ha la sua).

    blender -b --python Modelli/stazione.py                              crea o rifà Modelli/stazione.blend
    blender -b Modelli/stazione.blend --python Tools/blender_landmark.py -- esporta

Riferimento (solo guardato, niente foto nel modello): stazione di Gagliano-Leuca su Wikimedia Commons. Origine al centro
del fabbricato, facciata a sud (-y), binario a y = +12. Le scritte (nome del paese) le mette il gioco. Il treno: treno.py.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit import box, cyl, disc, half_disc, arch_band, prism, tube  # noqa: E402

nome = "stazione"
kit.COLORS.update({
    "fse_celeste": (0.28, 0.62, 0.82), "fse_bianco": (0.88, 0.89, 0.87), "fse_rosso": (0.74, 0.10, 0.12),
    "fse_tetto": (0.72, 0.73, 0.72), "fse_nero": (0.09, 0.09, 0.10), "vetro_treno": (0.13, 0.19, 0.22),
    "fse_rosa": (0.80, 0.58, 0.43), "fse_cornice": (0.90, 0.86, 0.76), "fse_cemento": (0.60, 0.58, 0.54),
    "fse_giallo": (0.86, 0.70, 0.14), "fse_blu": (0.05, 0.20, 0.50),
})


def stazione():
    M, K, Z, CE, VE = "fse_rosa", "fse_cornice", "zoccolo", "fse_cemento", "verde_fse"
    box(CE, -10.0, 10.0, 0.0, 0.18, -4.0, 5.4)                         # marciapiede davanti
    # corpo a due piani e due ali basse
    box(M, -5.6, 5.6, 0.0, 8.0, -4.0, 4.0)
    for s in (-1, 1):
        a, b = sorted((s * 5.6, s * 9.2))
        box(M, a, b, 0.0, 4.4, -3.8, 3.8)
        box(K, a - 0.12, b + 0.12, 4.4, 4.7, -3.95, 3.95)
        box(M, a, b, 4.7, 5.1, -3.8, 3.8)
    for z0, z1, e in ((4.35, 4.6, 0.1), (7.7, 7.95, 0.18), (7.95, 8.15, 0.34)):   # marcapiano e cornicione
        box(K, -5.6 - e, 5.6 + e, z0, z1, -4.0 - e, 4.0 + e)
    box(M, -5.4, 5.4, 8.15, 8.75, -3.8, 3.8)
    box(K, -5.55, 5.55, 8.75, 8.87, -3.95, 3.95)
    box("intonaco_bianco", -1.0, -0.4, 8.8, 9.9, -1.0, -0.3)           # comignolo
    for verso in (1, -1):                                              # fronte (sud) e lato binari
        kit.frame[:] = [0.0, 0.0, 1.0 * verso, 0.0, 0.0, -1.0 * verso]
        box(Z, -5.66, 5.66, 0.0, 0.75, 4.0, 4.07)
        for s in (-1, 1):
            a, b = sorted((s * 5.6, s * 9.26))
            box(Z, a, b, 0.0, 0.75, 3.8, 3.87)
            for x in (s * 5.35, ):                                     # bugne d'angolo
                for i in range(13):
                    w = 0.28 if i % 2 else 0.2
                    box(K, x - w, x + w, 0.78 + i * 0.53, 0.78 + i * 0.53 + 0.46, 4.0, 4.09)
            for i in range(7):
                w = 0.26 if i % 2 else 0.18
                box(K, s * 9.0 - w, s * 9.0 + w, 0.78 + i * 0.51, 0.78 + i * 0.51 + 0.44, 3.8, 3.88)
            finestra(s * 7.3, 1.35, 3.0, 0.55, 3.8)
        for x in (-3.2, 0.0, 3.2):
            box("vetrina", x - 0.7, x + 0.7, 0.18, 2.65, 4.0, 4.03)    # porta ad arco, con la lunetta
            half_disc("vetrina", x, 2.65, 0.7, 4.0, 4.03)
            for q in (-0.7, 0.0, 0.66):
                box("legno", x + q, x + q + 0.06, 0.18, 2.65, 4.03, 4.07)
            box("legno", x - 0.7, x + 0.7, 2.6, 2.7, 4.03, 4.08)
            box("legno", x - 0.7, x + 0.7, 0.18, 0.85, 4.03, 4.06)
            for s in (-1, 1):
                box(K, x + s * 0.84 - 0.14, x + s * 0.84 + 0.14, 0.18, 2.65, 4.0, 4.1)
            arch_band(K, x, 2.65, 0.84, 0.84, 0.28, 4.0, 4.1)
            finestra(x, 5.35, 7.1, 0.55, 4.0)
        box("fse_blu", -2.9, 2.9, 4.63, 5.13, 4.0, 4.14)               # cartello col nome (scritta del gioco)
    kit.set_origin()
    # banchina sul binario a y = 12: bordo a 1,75 m dall'asse, riga gialla
    box(CE, -24.0, 24.0, 0.0, 0.28, -9.75, -4.0)
    box(K, -24.0, 24.0, 0.0, 0.3, -10.25, -9.75)
    box("fse_giallo", -24.0, 24.0, 0.28, 0.295, -9.6, -9.45)
    for s in (-1, 1):                                                  # rampe in testa
        prism(CE, [(s * 24.0, 0.0), (s * 24.0, 0.28), (s * 27.0, 0.0)], -9.9, -5.0)
    box("fse_cemento", -24.0, 24.0, 0.0, 0.055, -13.9, -10.3)           # letto del binario: il gioco ci spiana sotto il terreno
    # pensilina verde
    for x in (-9.0, -3.0, 3.0, 9.0):
        cyl(VE, x, -8.3, 0.28, 3.62, 0.09, seg=8)
        box(VE, x - 0.05, x + 0.05, 3.45, 3.62, -8.9, -4.1)
        tube(VE, (x, 2.9, -8.3), (x, 3.5, -7.5), 0.04, seg=5)
    box(VE, -10.2, 10.2, 3.62, 3.72, -9.1, -4.05)
    box(VE, -10.2, 10.2, 3.42, 3.8, -9.16, -9.08)
    for s in (-1, 1):
        box(VE, s * 10.2 - 0.04, s * 10.2 + 0.04, 3.42, 3.8, -9.16, -4.05)
        # cartelli col nome sulla banchina
        for dx in (-1.35, 1.35):
            cyl("ferro", s * 17.0 + dx, -5.6, 0.28, 2.95, 0.05, seg=6)
        box("fse_blu", s * 17.0 - 1.6, s * 17.0 + 1.6, 2.2, 2.85, -5.66, -5.58)
        lampione(s * 12.5, 6.2)
        lampione(s * 22.0, 6.2)
        panca(s * 6.4, 4.75)
        panca(s * 14.0, 5.3)
    disc("fse_bianco", 0.0, 3.1, 0.36, -8.42, -8.3)                    # orologio
    disc("ferro", 0.0, 3.1, 0.41, -8.4, -8.32)
    for d in (-8.44, -8.3):                                            # lancette, sulle due facce: le dieci e dieci
        for dx, dz in ((0.17, 0.1), (-0.22, 0.17)):
            tube("ferro", (0.0, 3.1, d), (dx, 3.1 + dz, d), 0.018, seg=4)
    box("ferro", -0.03, 0.03, 3.45, 3.62, -8.4, -8.34)


def finestra(x, z0, z1, w, d):
    box("vetrina", x - w, x + w, z0, z1, d, d + 0.03)
    box("fse_cornice", x - w - 0.14, x + w + 0.14, z0 - 0.16, z0, d, d + 0.14)
    box("fse_cornice", x - w - 0.14, x + w + 0.14, z1, z1 + 0.16, d, d + 0.1)
    for s in (-1, 1):
        box("fse_cornice", x + s * (w + 0.07) - 0.07, x + s * (w + 0.07) + 0.07, z0, z1, d, d + 0.08)
        box("persiana", x + s * (w + 0.42) - 0.27, x + s * (w + 0.42) + 0.27, z0, z1, d, d + 0.06)
    box("fse_cornice", x - 0.03, x + 0.03, z0, z1, d + 0.03, d + 0.05)


def lampione(x, y):
    cyl("verde_fse", x, -y, 0.28, 4.4, 0.06, seg=6)
    box("verde_fse", x - 0.04, x + 0.04, 4.34, 4.42, -y - 0.9, -y)
    box("fanale", x - 0.12, x + 0.12, 4.26, 4.34, -y - 0.95, -y - 0.5)


def panca(x, y):
    box("legno", x - 0.9, x + 0.9, 0.7, 0.76, -y - 0.25, -y + 0.2)
    box("legno", x - 0.9, x + 0.9, 0.86, 1.18, -y + 0.2, -y + 0.25)
    for s in (-1, 1):
        box("ferro", x + s * 0.7 - 0.04, x + s * 0.7 + 0.04, 0.28, 1.18, -y - 0.2, -y + 0.22)


percorso = os.path.join(os.path.dirname(os.path.abspath(__file__)), nome + ".blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.save_as_mainfile(filepath=percorso)
kit.start()
stazione()
kit.build(nome)
print(f"{nome}: {kit.triangles()} triangoli")
kit.save()
