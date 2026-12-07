"""
Porta Napoli, Lecce (1548): arco di trionfo in onore di Carlo V.
Grande fornice centrale, coppie di colonne su alti piedistalli, trabeazione e frontone triangolare
con lo stemma. Modello stilizzato (low poly).

    blender -b --python Tools/modelli/lecce_porta_napoli.py
"""
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401
from _comune import _mesh_da_bmesh  # noqa: E402

nuova_scena()
P, S, O = PIETRA_LECCESE(), PIETRA_SCURA(), OMBRA()
LARGHEZZA, PROFONDITA, ALTEZZA = 13.0, 4.2, 15.0


def frontone(nome, z, larghezza, altezza, profondita, mat):
    """Prisma triangolare (frontone) disteso lungo X, spesso 'profondita' lungo Y."""
    bm = bmesh.new()
    tri = [(-larghezza / 2, z), (larghezza / 2, z), (0, z + altezza)]
    f = bm.faces.new([bm.verts.new((x, -profondita / 2, zz)) for x, zz in tri])
    est = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, profondita, 0), verts=[v for v in est["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


# corpo dell'arco con il fornice VERO (ci si passa sotto, a piedi e in macchina)
corpo = box("corpo", (0, 0, 0), (LARGHEZZA, PROFONDITA, ALTEZZA), P)
zoccolo = box("zoccolo", (0, 0, 0), (LARGHEZZA + 0.6, PROFONDITA + 0.6, 1.2), S)
sottrai(corpo, arco_a_tutto_sesto("taglio", (0, 0, -0.1), 5.0, 6.9, PROFONDITA + 2, O, lati=16))
sottrai(zoccolo, arco_a_tutto_sesto("taglio2", (0, 0, -0.1), 5.0, 6.9, PROFONDITA + 2, O, lati=16))
# volta del fornice più scura (ombra) e ghiera in pietra attorno all'apertura
for lato in (1, -1):
    ghiera = arco_a_tutto_sesto(f"ghiera{lato}", (0, lato * (PROFONDITA / 2 + 0.06), 0), 5.9, 6.9, 0.14, S, lati=16)
    sottrai(ghiera, arco_a_tutto_sesto("taglio_g", (0, lato * (PROFONDITA / 2 + 0.06), -0.1), 5.0, 6.9, 1.0, O, lati=16))

# coppie di colonne su piedistalli, su entrambe le facce
for lato in (1, -1):
    y = lato * (PROFONDITA / 2 + 0.55)
    for x in (-5.4, -3.8, 3.8, 5.4):
        box("piedistallo", (x, y, 0), (1.3, 1.1, 3.4), S)
        colonna("colonna", (x, y, 3.4), 0.42, 9.0, P)
    # nicchie con lapidi fra le colonne
    for x in (-4.6, 4.6):
        box("lapide", (x, lato * (PROFONDITA / 2 + 0.05), 7.0), (0.9, 0.1, 2.2), S)

# trabeazione: architrave, fregio, cornicione
box("architrave", (0, 0, 12.4), (LARGHEZZA + 1.4, PROFONDITA + 2.4, 0.7), S)
box("fregio", (0, 0, 13.1), (LARGHEZZA + 1.2, PROFONDITA + 2.2, 1.1), P)
box("cornicione", (0, 0, 14.2), (LARGHEZZA + 1.8, PROFONDITA + 2.8, 0.8), S)
# frontone con timpano e stemma di Carlo V
frontone("frontone", 15.0, LARGHEZZA + 1.6, 3.6, PROFONDITA + 2.6, P)
frontone("frontone_bordo", 15.0, LARGHEZZA + 2.0, 3.9, PROFONDITA + 2.3, S)
for lato in (1, -1):
    y = lato * (PROFONDITA / 2 + 1.35)
    box("stemma_scudo", (0, y, 15.6), (1.6, 0.3, 1.9), S)
    sfera("stemma_corona", (0, y, 17.7), 0.45, S, schiaccia=0.6)
    # aquila bicipite stilizzata: due ali
    for sx in (-1, 1):
        box("aquila_ala", (sx * 1.2, y, 16.0), (1.0, 0.25, 1.4), S)
# acroteri sugli angoli
for x in (-(LARGHEZZA / 2 + 0.6), LARGHEZZA / 2 + 0.6):
    sfera("acroterio", (x, 0, 15.6), 0.5, S)

esporta("lecce_porta_napoli")
