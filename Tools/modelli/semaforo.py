"""
Semaforo veicolare italiano: palo zincato, lanterna a tre luci da 20 cm con le visiere, bordo bianco di contrasto.

    blender -b --python Tools/modelli/semaforo.py

Origine ai piedi del palo; le luci guardano +Y (verso chi arriva) e sono spente: quella accesa la disegna il gioco
(Scripts/World/Semafori.cs) ai centri scritti qui sotto: z = 3.20 rosso, 2.92 giallo, 2.64 verde; y = 0.20.
"""
import math
import os
import sys

from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import box, cilindro, esporta_prop, materiale, nuova_scena, render_anteprima, srgb  # noqa: E402
import bmesh  # noqa: E402
import bpy  # noqa: E402

LUCI = {"rosso": (3.20, (96, 22, 18)), "giallo": (2.92, (104, 78, 20)), "verde": (2.64, (18, 78, 48))}


def disteso(o, y, z):
    """Cilindro nato in piedi: coricato con l'asse lungo +Y."""
    o.data.transform(Matrix.Translation((0, y, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    return o


def visiera(z, mat):
    """Mezzo tubo sopra la lente, più lungo in alto, visibile da dentro e da fuori."""
    bm = bmesh.new()
    n, r = 8, 0.112
    giro = [math.radians(-20 + 220 * i / n) for i in range(n + 1)]
    a = [bm.verts.new((math.cos(t) * r, 0.17, z + math.sin(t) * r)) for t in giro]
    b = [bm.verts.new((math.cos(t) * r, 0.24 + 0.12 * max(0, math.sin(t)), z + math.sin(t) * r)) for t in giro]
    c = [bm.verts.new((math.cos(t) * r * 0.97, 0.17, z + math.sin(t) * r * 0.97)) for t in giro]
    d = [bm.verts.new((math.cos(t) * r * 0.97, 0.24 + 0.12 * max(0, math.sin(t)), z + math.sin(t) * r * 0.97)) for t in giro]
    for i in range(n):
        bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
        bm.faces.new((c[i], c[i + 1], d[i + 1], d[i]))
        bm.faces.new((b[i], d[i], d[i + 1], b[i + 1]))
    me = bpy.data.meshes.new("visiera")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("visiera", me))


nuova_scena()
palo = materiale("semaforo_palo", srgb(120, 124, 124), 0.5, 0.6)
nero = materiale("semaforo_nero", srgb(26, 30, 28), 0.6)
bianco = materiale("semaforo_bianco", srgb(225, 225, 220), 0.6)
cilindro("piede", (0, 0, 0), 0.10, 0.28, palo, 10, 0.075)
cilindro("palo", (0, 0, 0.28), 0.051, 3.17, palo, 10)
cilindro("tappo", (0, 0, 3.45), 0.056, 0.03, nero, 10)
for z in (2.6, 3.24):
    box("staffa", (0, 0.05, z), (0.05, 0.08, 0.04), palo)
box("pannello", (0, 0.095, 2.44), (0.42, 0.012, 0.96), bianco)
box("cassa", (0, 0.135, 2.49), (0.30, 0.09, 0.86), nero)
for nome, (z, colore) in LUCI.items():
    disteso(cilindro("lente_" + nome, (0, 0, 0), 0.10, 0.018, materiale("semaforo_" + nome, srgb(*colore), 0.3), 12), 0.18, z)
    visiera(z, nero)
tri = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
esporta_prop("semaforo")
print(f"semaforo: {tri} triangoli")
render_anteprima("semaforo", distanza=7.0, altezza_camera=2.4)
