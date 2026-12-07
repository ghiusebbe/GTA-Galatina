"""
Castello Aragonese di Otranto (fine '400 - '500): cinta muraria con tre grandi torri cilindriche,
il bastione a "punta di lancia" verso il mare, il fossato e l'ingresso con ponte.
Modello stilizzato (low poly). Ingombro circa 60 x 60 m.

    blender -b --python Tools/modelli/otranto_castello.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401

nuova_scena()
T, S, O = TUFO(), PIETRA_SCURA(), OMBRA()
ACQUA = materiale("fossato", srgb(70, 95, 85), 0.2)
PRATO = materiale("prato_fossato", srgb(110, 130, 80))

H_MURA, SPESSORE = 11.0, 3.0
# vertici della cinta (pianta irregolare); il lato d'ingresso guarda +Y
cinta = [(-24, 22), (22, 24), (28, -8), (0, -30), (-27, -14)]


def muro(a, b, nome):
    (ax, ay), (bx, by) = a, b
    lung = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    m = box(nome, ((ax + bx) / 2, (ay + by) / 2, 0), (lung, SPESSORE, H_MURA), T, rot_z=ang)
    # scarpa (base inclinata) e cordolo
    box(nome + "_scarpa", ((ax + bx) / 2, (ay + by) / 2, 0), (lung, SPESSORE + 2.0, 3.0), T, rot_z=ang)
    box(nome + "_cordolo", ((ax + bx) / 2, (ay + by) / 2, 6.5), (lung, SPESSORE + 0.5, 0.45), S, rot_z=ang)
    # merli
    n = int(lung / 2.2)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        nx, ny = -math.sin(ang), math.cos(ang)
        box(nome + "_merlo", (x + nx * (SPESSORE / 2 - 0.3), y + ny * (SPESSORE / 2 - 0.3), H_MURA), (1.1, 0.6, 1.0), T, rot_z=ang)
    return m


for i in range(len(cinta)):
    muro(cinta[i], cinta[(i + 1) % len(cinta)], f"muro{i}")

# tre torri cilindriche ai vertici verso terra
for i, (x, y) in enumerate((cinta[0], cinta[1], cinta[4])):
    cilindro(f"torre{i}_scarpa", (x, y, 0), 8.0, 4.0, T, lati=24, raggio_alto=7.0)
    cilindro(f"torre{i}", (x, y, 4.0), 7.0, 9.0, T, lati=24)
    cilindro(f"torre{i}_cordolo", (x, y, 6.5), 7.25, 0.45, S, lati=24)
    for k in range(14):   # merlatura
        a = k * 2 * math.pi / 14
        box(f"torre{i}_merlo", (x + math.cos(a) * 6.7, y + math.sin(a) * 6.7, 13.0), (1.2, 0.6, 1.0), T, rot_z=a + math.pi / 2)
    for k in range(3):    # cannoniere
        a = math.radians(40 + k * 120 + i * 30)
        box(f"torre{i}_cannoniera", (x + math.cos(a) * 7.05, y + math.sin(a) * 7.05, 5.0), (0.9, 0.3, 0.6), O, rot_z=a + math.pi / 2)

# bastione a punta di lancia (verso il mare, vertice sud)
px, py = cinta[3]
prisma("bastione", [(px - 12, py + 6), (px + 12, py + 6), (px, py - 14)], 0, H_MURA - 1.0, T)
prisma("bastione_scarpa", [(px - 13.5, py + 6.5), (px + 13.5, py + 6.5), (px, py - 16)], 0, 3.0, T)

# cortile interno (pavimento) e un edificio nel cortile
prisma("cortile", [(x * 0.82, y * 0.82) for x, y in cinta], 0, 0.15, materiale("cortile", srgb(200, 185, 155)))
box("palazzo_interno", (-6, -4, 0), (16, 9, 7.5), T)

# fossato attorno (anello verde/acqua) e ponte d'ingresso sul lato +Y
prisma("fossato", [(x * 1.45, y * 1.45) for x, y in cinta], -0.4, 0.3, PRATO)
box("ponte", (-1, 30, 0), (4.5, 12, 1.2), S)
arco_a_tutto_sesto("portale", (-1, 23.0 + SPESSORE / 2, 0), 3.2, 3.2, SPESSORE + 0.4, O)
box("stemma_aragonese", (-1, 25.0, 7.2), (1.8, 0.3, 2.0), S)

esporta("otranto_castello")
