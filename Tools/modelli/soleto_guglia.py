"""
Guglia di Raimondello Orsini del Balzo, Soleto (fine '300).
Torre campanaria di circa 45 m su quattro ordini che si restringono, bifore gotiche, fregi,
tamburo ottagonale e cuspide rivestita di maioliche colorate. Modello stilizzato (low poly).

    blender -b --python Tools/modelli/soleto_guglia.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401

nuova_scena()
P, S, O = PIETRA_LECCESE(), PIETRA_SCURA(), OMBRA()
MAIOLICA = [materiale("maiolica_verde", srgb(40, 120, 80), 0.3), materiale("maiolica_gialla", srgb(220, 170, 40), 0.3),
            materiale("maiolica_blu", srgb(40, 80, 150), 0.3)]

# (quota di partenza, altezza, lato) dei quattro ordini
ORDINI = [(0.0, 11.0, 7.0), (11.6, 8.0, 6.5), (20.2, 7.6, 6.0), (28.4, 6.4, 5.5)]


def apertura(nome, lato, z, larghezza, altezza, bifora, angolo):
    """Bifora (o monofora) gotica su un lato della torre."""
    y = lato / 2 + 0.03
    parti = []
    # cornice in pietra più scura e vano scuro
    parti.append(arco_acuto(nome + "_cornice", (0, y, z - 0.2), larghezza + 0.6, altezza - larghezza * 0.6, 0.12, S))
    if bifora:
        w = larghezza / 2 - 0.12
        for dx in (-w / 2 - 0.12, w / 2 + 0.12):
            parti.append(arco_acuto(nome + "_luce", (dx, y + 0.05, z), w, altezza - larghezza * 0.75, 0.08, O))
        parti += colonna(nome + "_colonnina", (0, y + 0.05, z), 0.12, altezza - larghezza * 0.7, S, capitello=False)
    else:
        parti.append(arco_acuto(nome + "_luce", (0, y + 0.05, z), larghezza, altezza - larghezza * 0.6, 0.08, O))
    for p in parti:
        ruota_z(p, angolo)
    return parti


for i, (z0, h, lato) in enumerate(ORDINI):
    box(f"ordine{i}", (0, 0, z0), (lato, lato, h), P)
    # lesene agli spigoli
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"lesena{i}_{sx}{sy}", (sx * (lato / 2 - 0.2), sy * (lato / 2 - 0.2), z0), (0.55, 0.55, h), S)
    # cornice in cima all'ordine e fregio ad archetti
    cornice(f"cornice{i}", (0, 0, z0 + h), lato, lato, S, altezza=0.6, sporgenza=0.25)
    for a in (0, 90, 180, 270):
        for k in range(7):
            x = -lato / 2 + 0.5 + k * (lato - 1.0) / 6
            ruota_z(box(f"archetto{i}_{a}_{k}", (x, lato / 2 + 0.05, z0 + h - 0.6), (0.35, 0.18, 0.45), S), a)

# piano terra: grande arco d'ingresso (davanti e dietro) e portale
for a in (0, 180):
    ruota_z(arco_acuto("portale_cornice", (0, 3.53, 0), 3.6, 4.2, 0.15, S), a)
    ruota_z(arco_acuto("portale", (0, 3.6, 0), 3.0, 3.8, 0.1, O), a)
# finestre dei piani superiori
for a in (0, 90, 180, 270):
    apertura("bifora1", ORDINI[1][2], 13.2, 2.6, 5.0, True, a)
    apertura("bifora2", ORDINI[2][2], 21.8, 2.4, 4.8, True, a)
    apertura("monofora3", ORDINI[3][2], 29.6, 1.4, 3.8, False, a)
    # stemma degli Orsini del Balzo sopra il portale del primo ordine
    if a in (0, 180):
        ruota_z(box("stemma", (0, 3.55, 8.2), (1.2, 0.2, 1.5), S), a)

# pinnacoli agli angoli del quarto ordine
top4 = ORDINI[3][0] + ORDINI[3][1] + 0.6
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * (ORDINI[3][2] / 2 - 0.1), sy * (ORDINI[3][2] / 2 - 0.1)
        box("pinnacolo_base", (x, y, top4), (0.7, 0.7, 1.2), S)
        piramide("pinnacolo", (x, y, top4 + 1.2), 0.5, 2.4, P, lati=4)

# tamburo ottagonale con finestrelle
tz = top4
cilindro("tamburo", (0, 0, tz), 2.55, 3.4, P, lati=8)
for k in range(8):
    f = arco_a_tutto_sesto("finestrella", (0, 2.4, tz + 0.9), 0.6, 1.2, 0.2, O)
    ruota_z(f, k * 45 + 22.5)
cornice("cornice_tamburo", (0, 0, tz + 3.4), 4.6, 4.6, S, altezza=0.4, sporgenza=0.1)

# cuspide ottagonale a fasce di maiolica
cz = tz + 3.8
raggio = 2.5
altezza_cuspide = 8.5
fasce = 6
for k in range(fasce):
    r0 = raggio * (1 - k / fasce)
    r1 = raggio * (1 - (k + 1) / fasce)
    cilindro(f"cuspide{k}", (0, 0, cz + k * altezza_cuspide / fasce), r0, altezza_cuspide / fasce, MAIOLICA[k % 3], lati=8, raggio_alto=r1)
sfera("pomo", (0, 0, cz + altezza_cuspide + 0.25), 0.3, FERRO())
cilindro("croce_asta", (0, 0, cz + altezza_cuspide + 0.4), 0.06, 1.6, FERRO(), lati=6)
box("croce_braccio", (0, 0, cz + altezza_cuspide + 1.4), (0.8, 0.08, 0.08), FERRO())

esporta("soleto_guglia")
