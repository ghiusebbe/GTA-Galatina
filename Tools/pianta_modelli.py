"""Pianta vista dall'alto dei modelli esportati, per Tools/controlla_aerea.py (che lo lancia da solo).

blender -b --python Tools/pianta_modelli.py -- <uscita.json> <id> [id...]
Scrive {id: [[x, y], ...]}: punti ogni mezzo metro della parte più alta di 2,5 m, nel riferimento del luogo (y = nord).
"""
import json
import os
import sys

import bpy

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento")
uscita, *ids = sys.argv[sys.argv.index("--") + 1:]
piante = {}
for i in ids:
    fbx = next((f for f in (os.path.join(ROOT, "Modelli", i + ".fbx"),
                            os.path.join(ROOT, "Resources", "Salento", "Landmarks", i + ".fbx")) if os.path.exists(f)), None)
    if not fbx or os.path.getsize(fbx) < 1000:                       # manca, o è un segnaposto Git LFS
        print("SALTATO", i)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    punti = set()
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or "LOD1" in o.name or "_collider" in o.name:
            continue
        v = [o.matrix_world @ p.co for p in o.data.vertices]
        if "Landmarks" in fbx:                                        # esportati a mano, senza prefab: in Unity escono girati di 180
            v = [type(p)((-p.x, -p.y, p.z)) for p in v]
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            a, b, c = (v[k] for k in t.vertices)
            if max(a.z, b.z, c.z) < 2.5:
                continue
            n = min(200, max(1, int(max((b - a).length, (c - a).length, (c - b).length) / 0.4) + 1))
            for x in range(n + 1):
                for y in range(n + 1 - x):
                    p = a + (b - a) * (x / n) + (c - a) * (y / n)
                    if p.z >= 2.5:
                        punti.add((round(p.x * 2) / 2, round(p.y * 2) / 2))
    piante[i] = sorted(punti)
json.dump(piante, open(uscita, "w"))
