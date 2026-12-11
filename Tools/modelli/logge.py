"""
Logge del piano nobile dei palazzi storici: larghe due campate (7.6 m) e profonde 2 m, alte un piano nobile (4.3 m).
Il gioco (OsmTownBuilder) toglie dal muro le due campate centrali della facciata e ci mette la loggia, scalata
sulla larghezza e l'altezza vere. Origine: al centro in basso, sul filo del muro; +y (Blender) = fuori.

Ogni variante in due pezzi:
  loggia_<n>_vano  arcata in pietra, pavimento, pareti e soffitto: si disegna sempre (se no resta il buco nel muro)
  loggia_<n>       porte, persiane, balaustra o ringhiera, vasi, lanterna: solo da vicino

Varianti: 1 tre archi su pilastri con balaustra a colonnine, 2 quattro archi su colonne con ringhiera in ferro,
3 architrave dritta su pilastri con tre aperture e ringhiera.

    blender -b --python Tools/modelli/logge.py
Anteprima in Docs/Salento/modelli/logge.png.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (arco_a_tutto_sesto, box, cilindro, esporta_prop, materiale, nuova_scena,  # noqa: E402
                     render_anteprima, sottrai, srgb)

LW, LD, P1 = 7.6, 2.0, 4.3      # larghezza, profondità, altezza del piano nobile
T = 0.5                         # spessore dell'arcata


def mats():
    return dict(
        pietra=materiale("loggia_pietra", srgb(226, 192, 134)),
        pietra_sc=materiale("loggia_pietra_scura", srgb(196, 160, 104)),
        ombra=materiale("loggia_intonaco", srgb(206, 186, 152)),
        verde=materiale("loggia_persiane", srgb(52, 92, 70)),
        legno=materiale("loggia_legno", srgb(96, 62, 38)),
        vetro=materiale("loggia_vetro", srgb(40, 52, 64)),
        ferro=materiale("loggia_ferro", srgb(40, 40, 44)),
        cotto=materiale("loggia_cotto", srgb(176, 96, 62)),
        vaso=materiale("loggia_vaso", srgb(160, 82, 52)),
        foglie=materiale("loggia_foglie", srgb(40, 82, 30)),
        gerani=materiale("loggia_gerani", srgb(206, 34, 40)),
    )


def aperture(var):
    """Centri e luci delle aperture e dei sostegni (x)."""
    n, sost = {1: (3, 0.55), 2: (4, 0.34), 3: (3, 0.6)}[var]
    luce = (LW - (n + 1) * sost) / n
    centri = [-LW / 2 + sost + luce / 2 + k * (luce + sost) for k in range(n)]
    sostegni = [-LW / 2 + sost / 2 + k * (luce + sost) for k in range(n + 1)]
    return centri, luce, sostegni, sost


def guscio(var, M):
    """Arcata (o architrave) a filo del muro, pavimento, pareti, soffitto e fondo."""
    centri, luce, _, _ = aperture(var)
    fronte = box("arcata", (0, -T / 2, 0), (LW, T, P1), M["pietra"])
    for k, x in enumerate(centri):
        if var == 3:
            buco = box(f"apertura{k}", (x, -T / 2, 0), (luce, T * 3, 3.1), M["pietra"])
        else:
            buco = arco_a_tutto_sesto(f"arco{k}", (x, -T / 2, 0), luce, 3.4 - luce / 2 if var == 2 else 2.6,
                                      T * 3, M["pietra"], lati=12)
        sottrai(fronte, buco)
    y = -T - LD / 2
    box("pavimento", (0, y, -0.05), (LW, LD + 0.02, 0.05), M["cotto"])
    box("soffitto", (0, y, P1 - 0.3), (LW, LD + 0.02, 0.05), M["ombra"])
    for s in (-1, 1):
        box(f"fianco{s}", (s * (LW / 2 - 0.1), y, 0), (0.2, LD + 0.02, P1 - 0.25), M["ombra"])
    box("fondo", (0, -T - LD - 0.1, 0), (LW, 0.2, P1 - 0.25), M["ombra"])


def dettagli(var, M):
    centri, luce, sostegni, sost = aperture(var)
    fondo = -T - LD
    # portefinestre in fondo, una ogni due metri e mezzo circa, con le persiane aperte e un vaso di gerani
    for k, x in enumerate((-2.5, 0.0, 2.5)):
        box(f"cornice_pf{k}", (x, fondo + 0.02, 0), (1.4, 0.04, 2.85), M["pietra"])
        box(f"porta{k}", (x, fondo + 0.05, 0), (1.1, 0.04, 2.6), M["legno"])
        for s in (-1, 1):
            box(f"vetro{k}{s}", (x + s * 0.27, fondo + 0.08, 0.7), (0.42, 0.02, 1.7), M["vetro"])
            box(f"persiana{k}{s}", (x + s * 0.85, fondo + 0.08, 0), (0.55, 0.04, 2.6), M["verde"])
        cilindro(f"vaso{k}", (x + 0.75, fondo + 0.45, 0), 0.18, 0.34, M["vaso"], 8, 0.22)
        cilindro(f"foglie{k}", (x + 0.75, fondo + 0.45, 0.34), 0.26, 0.22, M["foglie"], 8, 0.2)
        cilindro(f"fiori{k}", (x + 0.75, fondo + 0.45, 0.5), 0.2, 0.08, M["gerani"], 8, 0.12)
    # lanterna appesa al centro
    cilindro("catena", (0, -T - 0.6, 2.9), 0.01, P1 - 3.2, M["ferro"], 4)
    box("lanterna", (0, -T - 0.6, 2.6), (0.22, 0.22, 0.32), M["ferro"])
    # sostegni: capitelli e basi dei pilastri (1, 3) o colonne (2)
    for k, x in enumerate(sostegni):
        if var == 2:
            if 0 < k < len(sostegni) - 1:      # semicolonne addossate ai pilastri fra gli archi
                cilindro(f"colonna{k}", (x, 0.0, 0.2), 0.15, 2.4, M["pietra"], 10, 0.11)
                box(f"base{k}", (x, 0.0, 0), (0.4, 0.4, 0.2), M["pietra_sc"])
                box(f"capitello{k}", (x, 0.0, 2.6), (0.44, 0.44, 0.18), M["pietra_sc"])
        else:
            imposta = 2.6 if var == 1 else 3.1
            box(f"capitello{k}", (x, 0.02, imposta - 0.18), (sost + 0.14, 0.1, 0.2), M["pietra_sc"])
            box(f"base{k}", (x, 0.02, 0), (sost + 0.1, 0.1, 0.25), M["pietra_sc"])
    if var == 3:
        box("cornice_architrave", (0, 0.06, 3.1), (LW + 0.1, 0.14, 0.22), M["pietra_sc"])
    else:
        r = luce / 2
        for k, x in enumerate(centri):
            box(f"chiave{k}", (x, 0.02, (3.4 if var == 2 else 2.6 + r) - 0.18), (0.24, 0.08, 0.4), M["pietra_sc"])
    # parapetto fra i sostegni
    for k, x in enumerate(centri):
        if var == 1:
            box(f"zoccolo{k}", (x, -0.12, 0), (luce, 0.3, 0.14), M["pietra"])
            box(f"corrimano{k}", (x, -0.12, 0.92), (luce, 0.34, 0.12), M["pietra"])
            n = int(luce / 0.21)
            for i in range(n):
                cx = x - luce / 2 + (i + 0.5) * luce / n
                cilindro(f"col{k}_{i}a", (cx, -0.12, 0.14), 0.045, 0.36, M["pietra"], 6, 0.075)
                cilindro(f"col{k}_{i}b", (cx, -0.12, 0.5), 0.075, 0.42, M["pietra"], 6, 0.04)
        else:
            yy = -0.08 if var == 3 else -T / 2
            n = int(luce / 0.13)
            for i in range(n + 1):
                box(f"bacch{k}_{i}", (x - luce / 2 + i * luce / n, yy, 0), (0.025, 0.025, 0.95), M["ferro"])
            box(f"corr{k}", (x, yy, 0.93), (luce, 0.05, 0.05), M["ferro"])
            box(f"trav{k}", (x, yy, 0.1), (luce, 0.03, 0.03), M["ferro"])
            if var == 2:   # fascia di cerchi a metà altezza
                for i in range(n):
                    cilindro(f"cerchio{k}_{i}", (x - luce / 2 + (i + 0.5) * luce / n, yy - 0.01, 0.48), 0.05, 0.02,
                             M["ferro"], 6)


def costruisci(var, parte, M):
    if parte != "dettagli":
        guscio(var, M)
    if parte != "vano":
        dettagli(var, M)


for var in (1, 2, 3):
    for parte, suff in (("vano", "_vano"), ("dettagli", "")):
        nuova_scena()
        costruisci(var, parte, mats())
        esporta_prop(f"loggia_{var}{suff}")

# anteprima: le tre varianti affiancate su un muro
nuova_scena()
M = mats()
for i, var in enumerate((1, 2, 3)):
    prima = set(bpy.context.scene.objects)
    costruisci(var, None, M)
    for o in set(bpy.context.scene.objects) - prima:
        o.location.x += (i - 1) * 10.5
        o.location.z += 4.3
muro = materiale("muro", srgb(236, 218, 184))
for i in range(3):
    x = (i - 1) * 10.5
    for s in (-1, 1):
        box(f"muro{i}{s}", (x + s * 4.6, -0.25, 0), (1.6, 0.5, 9.0), muro)
    box(f"terra{i}", (x, -0.25, 0), (7.6, 0.5, 4.3), muro)
    box(f"sopra{i}", (x, -0.25, 8.6), (7.6, 0.5, 0.4), muro)
render_anteprima("logge", distanza=40, altezza_camera=6.5, larga=True)
