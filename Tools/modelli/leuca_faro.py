"""
Faro di Santa Maria di Leuca, su Punta Meliso (1866): torre bianca alta circa 47 m
con lanterna in cima, accanto alla casa dei guardiani. Modello stilizzato (low poly).

    blender -b --python Tools/modelli/leuca_faro.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401

nuova_scena()
B = INTONACO()
GRIGIO = materiale("pietra_grigia", srgb(165, 160, 150))
LANTERNA = materiale("lanterna", srgb(255, 240, 190), 0.2, emissione=srgb(255, 235, 170))

# casa dei guardiani (davanti alla torre)
box("casa", (0, 5.5, 0), (15.0, 9.0, 5.2), B)
cornice("cornice_casa", (0, 5.5, 5.2), 15.0, 9.0, GRIGIO, altezza=0.4, sporgenza=0.2)
box("parapetto", (0, 5.5, 5.6), (15.4, 9.4, 0.6), B)
for x in (-5, -2.5, 2.5, 5):
    box("finestra", (x, 10.02, 1.4), (1.0, 0.1, 1.8), OMBRA())
box("porta", (0, 10.02, 0), (1.6, 0.1, 2.6), LEGNO())

# torre: basamento in pietra, fusto ottagonale che si rastrema
box("basamento", (0, 0, 0), (7.5, 7.5, 3.0), GRIGIO)
cilindro("fusto", (0, 0, 3.0), 3.4, 38.0, B, lati=8, raggio_alto=2.5)
for k in range(1, 6):   # finestrelle sulla scala interna
    ruota_z(box("finestrella", (0, 3.3 - k * 0.15, 3.0 + k * 6.5), (0.5, 0.1, 1.1), OMBRA()), (k % 2) * 180)
# ballatoio con ringhiera
cilindro("ballatoio", (0, 0, 41.0), 3.5, 0.5, GRIGIO, lati=16)
for k in range(24):
    import math
    a = k * 2 * math.pi / 24
    cilindro("ringhiera", (math.cos(a) * 3.3, math.sin(a) * 3.3, 41.5), 0.04, 1.1, FERRO(), lati=4)
cilindro("corrimano", (0, 0, 42.55), 3.35, 0.08, FERRO(), lati=24)
# lanterna e cupola
cilindro("base_lanterna", (0, 0, 41.5), 2.0, 1.0, B, lati=16)
cilindro("lanterna", (0, 0, 42.5), 1.8, 2.6, LANTERNA, lati=16)
for k in range(8):
    a = k * 2 * math.pi / 8
    cilindro("montante", (math.cos(a) * 1.85, math.sin(a) * 1.85, 42.5), 0.06, 2.6, FERRO(), lati=4)
cilindro("cupola", (0, 0, 45.1), 2.0, 1.6, FERRO(), lati=16, raggio_alto=0.3)
cilindro("parafulmine", (0, 0, 46.7), 0.05, 1.3, FERRO(), lati=4)

esporta("leuca_faro")
