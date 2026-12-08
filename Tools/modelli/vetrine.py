"""
Vetrine dei negozi al piano terra (oggetti ripetuti per LandmarkBuilder, caso "negozio"), larghe 5.4 m:
cornice in pietra leccese, zoccolino in marmo, vetrina con montanti e scaffali di merce dietro il vetro,
porta a vetri con sopraluce e maniglione. Il muro è a y = 0, il davanti guarda +Y.
  vetrina_1   infissi in legno verde scuro (bottega storica)
  vetrina_2   infissi in alluminio (negozio recente)

    blender -b --python Tools/modelli/vetrine.py
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import box, esporta_prop, materiale, nuova_scena, render_anteprima, srgb  # noqa: E402

LARGA, ALTA = 5.4, 2.5          # foro del negozio; sopra, sul muro, l'insegna (2.53 - 3.67 m)
XP, LP = 1.5, 1.1               # porta: centro e larghezza (a destra guardando la vetrina)
XV0, XV1 = -2.35, 0.75          # vetrina: da sinistra a destra


def vetrina(nome, infisso_rgb, seed):
    rng = random.Random(seed)
    nuova_scena()
    pietra = materiale("cornice_pietra", srgb(214, 182, 128))
    marmo = materiale("zoccolo_marmo", srgb(226, 222, 212))
    inf = materiale("infisso", srgb(*infisso_rgb))
    vetro = materiale("vetro_vetrina", srgb(200, 230, 255))
    fondo = materiale("fondo_negozio", srgb(58, 50, 44))
    legno = materiale("scaffale", srgb(120, 88, 58))
    merci = [materiale(f"merce_{i}", srgb(*c)) for i, c in enumerate(
        ((196, 62, 48), (236, 196, 80), (64, 120, 170), (240, 236, 224), (90, 150, 80), (200, 120, 60)))]

    # cornice in pietra: due stipiti, architrave e soglia
    for x in (-LARGA / 2 - 0.15, LARGA / 2 + 0.15):
        box("stipite", (x, 0.09, 0), (0.42, 0.18, ALTA), pietra)
    box("architrave", (0, 0.1, ALTA - 0.3), (LARGA + 0.72, 0.2, 0.3), pietra)
    box("soglia", (0, 0.12, 0), (LARGA + 0.3, 0.24, 0.06), marmo)
    # fondo scuro del locale (si vede dal vetro) e scaffali con la merce
    box("fondo", (0, 0.01, 0.06), (LARGA, 0.02, ALTA - 0.5), fondo)
    for k, z in enumerate((0.75, 1.3)):
        box("ripiano", ((XV0 + XV1) / 2, 0.06, z), (XV1 - XV0 - 0.1, 0.09, 0.04), legno)
        x = XV0 + 0.12
        while x < XV1 - 0.2:
            w = rng.uniform(0.12, 0.3)
            box("merce", (x + w / 2, 0.06, z + 0.04), (w * 0.85, 0.07, rng.uniform(0.15, 0.4)), rng.choice(merci))
            x += w
    # vetrina: zoccolino in marmo, telaio con montante centrale e traverso, vetro davanti agli scaffali
    box("zoccolino", ((XV0 + XV1) / 2, 0.08, 0.06), (XV1 - XV0, 0.14, 0.5), marmo)
    box("vetro", ((XV0 + XV1) / 2, 0.13, 0.56), (XV1 - XV0, 0.02, ALTA - 1.07), vetro)
    for x in (XV0, (XV0 + XV1) / 2, XV1):
        box("montante", (x, 0.13, 0.56), (0.08, 0.08, ALTA - 1.07), inf)
    for z in (0.52, 1.6, ALTA - 0.53):
        box("traverso", ((XV0 + XV1) / 2, 0.13, z), (XV1 - XV0, 0.08, 0.06), inf)
    # porta a vetri con sopraluce
    box("vetro_porta", (XP, 0.1, 0.06), (LP, 0.02, ALTA - 0.36), vetro)
    for x in (XP - LP / 2, XP + LP / 2):
        box("telaio_porta", (x, 0.1, 0.06), (0.08, 0.1, ALTA - 0.5), inf)
    box("traverso_porta", (XP, 0.1, ALTA - 0.37), (LP, 0.1, 0.07), inf)
    box("zoccolo_porta", (XP, 0.1, 0.06), (LP, 0.1, 0.22), inf)
    box("maniglione", (XP - LP / 2 + 0.15, 0.2, 0.9), (0.04, 0.04, 0.5), materiale("ottone", srgb(200, 165, 80)))
    # pilastrino in pietra fra vetrina e porta
    box("pilastrino", ((XV1 + XP - LP / 2) / 2, 0.08, 0.06), (XP - LP / 2 - XV1 - 0.04, 0.16, ALTA - 0.5), pietra)
    esporta_prop(nome)


vetrina("vetrina_1", (44, 74, 60), 1)
vetrina("vetrina_2", (150, 152, 156), 2)

# anteprima delle due vetrine affiancate (un muro dietro per vederle come in strada)
import json  # noqa: E402

import bmesh  # noqa: E402
from _comune import CARTELLA_PROPS, _mesh_da_bmesh  # noqa: E402

nuova_scena()
box("muro", (0, -0.3, 0), (14, 0.3, 5), materiale("muro", srgb(236, 226, 200)))
for dx, nome in ((-3.3, "vetrina_1"), (3.3, "vetrina_2")):
    d = json.load(open(os.path.join(CARTELLA_PROPS, nome + ".json")))
    for p in d["parts"]:
        m = d["materials"][p["m"]]
        mat = materiale(nome + m["name"], tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in m["color"]))
        bm = bmesh.new()
        vs = [bm.verts.new((p["v"][i] + dx, p["v"][i + 2], p["v"][i + 1])) for i in range(0, len(p["v"]), 3)]
        for i in range(0, len(p["t"]), 3):
            try:
                bm.faces.new((vs[p["t"][i]], vs[p["t"][i + 2]], vs[p["t"][i + 1]]))
            except ValueError:
                pass
        _mesh_da_bmesh(nome, bm, mat)
render_anteprima("vetrine", distanza=16, altezza_camera=2.0, larga=True)
