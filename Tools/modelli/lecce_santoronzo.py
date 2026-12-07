"""
Colonna di Sant'Oronzo, Piazza Sant'Oronzo, Lecce (XVII secolo).
Alto basamento a gradoni, piedistallo con cornici, colonna (circa 29 m in tutto) e la statua di bronzo
del santo che benedice la città. Sostituisce la "piazza" generica del luogo lecce_santoronzo.

    blender -b --python Tools/modelli/lecce_santoronzo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401

nuova_scena()
P, S = PIETRA_LECCESE(), PIETRA_SCURA()
BRONZO = materiale("bronzo", srgb(78, 70, 52), 0.4, 0.7)
BASOLATO = materiale("basolato_piazza", srgb(206, 192, 165))

# pavimentazione della piazza attorno alla colonna
cilindro("piazza", (0, 0, 0), 14.0, 0.06, BASOLATO, lati=32)
# gradoni
for i, lato in enumerate((7.0, 6.2, 5.4)):
    box(f"gradino{i}", (0, 0, 0.06 + i * 0.45), (lato, lato, 0.45), S)
# piedistallo con specchiature e cornici
z = 0.06 + 3 * 0.45
box("piedistallo", (0, 0, z), (4.0, 4.0, 4.2), P)
cornice("cornice_bassa", (0, 0, z), 4.0, 4.0, S, altezza=0.5, sporgenza=0.3)
for a in (0, 90, 180, 270):
    ruota_z(box("specchiatura", (0, 2.02, z + 1.0), (2.4, 0.08, 2.4), S), a)
cornice("cornice_alta", (0, 0, z + 4.2), 4.0, 4.0, S, altezza=0.7, sporgenza=0.35)
z += 4.9
box("dado", (0, 0, z), (3.0, 3.0, 1.6), P)
z += 1.6
# colonna: base, fusto a rocchi, capitello composito
cilindro("base_colonna", (0, 0, z), 1.15, 0.6, S, lati=20)
z += 0.6
for k in range(6):
    cilindro(f"rocchio{k}", (0, 0, z + k * 3.0), 0.95 - k * 0.02, 2.95, P, lati=20, raggio_alto=0.93 - k * 0.02)
    cilindro(f"giunto{k}", (0, 0, z + k * 3.0 + 2.95), 0.9 - k * 0.02, 0.05, S, lati=20)
z += 18.0
cilindro("echino", (0, 0, z), 0.85, 1.0, S, lati=20, raggio_alto=1.25)
box("abaco", (0, 0, z + 1.0), (2.6, 2.6, 0.5), S)
z += 1.5
# piedistallo della statua e statua del santo (vescovo benedicente, con mitra e pastorale)
box("plinto_statua", (0, 0, z), (1.4, 1.4, 0.6), BRONZO)
z += 0.6
cilindro("veste", (0, 0, z), 0.55, 1.9, BRONZO, lati=12, raggio_alto=0.36)
cilindro("busto", (0, 0, z + 1.9), 0.36, 0.5, BRONZO, lati=12, raggio_alto=0.3)
sfera("testa", (0, 0, z + 2.65), 0.22, BRONZO)
cilindro("mitra", (0, 0, z + 2.8), 0.2, 0.5, BRONZO, lati=8, raggio_alto=0.06)
box("braccio_benedicente", (0.35, 0.25, z + 2.2), (0.16, 0.16, 0.8), BRONZO)   # alzato verso la città
box("braccio_pastorale", (-0.42, 0.1, z + 1.6), (0.14, 0.14, 0.7), BRONZO)
cilindro("pastorale", (-0.5, 0.15, z + 0.3), 0.04, 2.9, BRONZO, lati=6)

esporta("lecce_santoronzo")
