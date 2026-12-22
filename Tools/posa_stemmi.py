"""Trova dove attaccare lo stemma della marca (davanti) e la scritta del modello (dietro) su ogni veicolo.

Per ogni Assets/Salento/Resources/Salento/Veicoli/<n>.fbx spara un raggio sul muso (al centro della mascherina,
o appena sopra il paraurti) e uno sul portellone (sopra il paraurti posteriore, verso il lato di Ruota1),
saltando vetri e ruote. Scrive Assets/Salento/Resources/Salento/stemmi_veicoli.json, che Stemmi.cs legge.

Le misure sono nel sistema delle ruote, uguale in Blender e in Unity:
  f = avanti dal centro delle 4 ruote, u = in alto dal centro delle ruote, l = verso il lato di Ruota1,
  pitch = inclinazione della superficie in gradi (0 = verticale, positivo = guarda verso l'alto),
  su = nome del pezzo colpito (lo stemma gli va attaccato, così si stacca con il paraurti).

Uso:  blender -b --python Tools/posa_stemmi.py
"""
import glob
import json
import math
import os

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VEICOLI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "stemmi_veicoli.json")
SALTA = ("Vetro_", "Ruota", "Mod_", "Interni", "Specchietti")


def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), \
        Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))


def centro(o):
    a, b = bbox(o)
    return (a + b) / 2


def spara(dg, orig, dirz):
    """Primo colpo su un pezzo buono, saltando vetri e ruote."""
    for _ in range(12):
        ok, loc, nor, _i, obj, _m = bpy.context.scene.ray_cast(dg, orig, dirz, distance=20.0)
        if not ok:
            return None
        if not obj.name.startswith(SALTA):
            return loc, nor, obj
        orig = loc + dirz * 0.002
    return None


def misura(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    ob = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    if not all(f"Ruota{i}" in ob for i in range(4)):
        return None
    w = [centro(ob[f"Ruota{i}"]) for i in range(4)]
    c = sum(w, Vector()) / 4
    fwd = ((w[0] + w[1]) / 2 - (w[2] + w[3]) / 2)
    fwd.z = 0
    fwd.normalize()
    lat = (w[1] - w[0])
    lat -= fwd * lat.dot(fwd)
    lat.z = 0
    lat.normalize()
    up = Vector((0, 0, 1))
    dg = bpy.context.evaluated_depsgraph_get()

    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in ob.values():
        a, b = bbox(o)
        lo = Vector(map(min, lo, a))
        hi = Vector(map(max, hi, b))
    meta = max((hi - lo).dot(fwd), (lo - hi).dot(fwd), 1.0)

    def coord(loc, nor, obj):
        d = loc - c
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, nor.dot(up)))))
        return {"f": round(d.dot(fwd), 4), "u": round(d.dot(up), 4), "l": round(d.dot(lat), 4),
                "pitch": round(pitch, 1), "su": obj.name}

    out = {}
    # davanti: centro della mascherina, se c'è; se no un palmo sopra il paraurti
    if "Mascherina" in ob:
        hz = centro(ob["Mascherina"]).z
    else:
        hz = bbox(ob["ParaurtiAnt"])[1].z + 0.08 if "ParaurtiAnt" in ob else c.z + 0.25
        # la targa davanti non deve coprire lo stemma: va sopra il suo bordo alto
        if "Targhe" in ob:
            t = ob["Targhe"]
            zs = [(t.matrix_world @ v.co).z for v in t.data.vertices if ((t.matrix_world @ v.co) - c).dot(fwd) > 0]
            if zs:
                hz = max(hz, max(zs) + 0.10)
    p = Vector((c.x, c.y, hz)) + fwd * (meta + 1)
    hit = spara(dg, p, -fwd)
    if hit and hit[1].dot(up) < -0.6:        # dentro una feritoia della griglia: sul listello più vicino, dritto
        vicini = [spara(dg, p + up * dz, -fwd) for dz in (-0.01, 0.01, -0.02, 0.02, -0.03, 0.03, -0.04, 0.04)]
        fuori = max([h[0].dot(fwd) for h in vicini if h] or [0])
        hit = next((h for h in vicini if h and abs(h[1].dot(up)) < 0.35 and h[0].dot(fwd) > fuori - 0.012), hit)
    if hit:
        out["ant"] = coord(*hit)
    # dietro: sopra il paraurti posteriore, spostata verso il lato di Ruota1
    hz = bbox(ob["ParaurtiPost"])[1].z + 0.12 if "ParaurtiPost" in ob else c.z + 0.35
    meta_l = abs((w[1] - w[0]).dot(lat)) / 2
    di_lato = meta_l * 0.45
    # la scritta (larga 18 cm) non deve finire sulla targa: in mezzo fra la targa e il fanale, se ci sta
    def dietro(nome):
        o = ob.get(nome)
        P = [o.matrix_world @ v.co - c for v in o.data.vertices] if o else []
        return [(abs(q.dot(lat)), q.z + c.z) for q in P if q.dot(fwd) < 0]
    targa, fari = dietro("Targhe"), dietro("FariPost")
    if targa and fari:
        t1, f0 = max(q[0] for q in targa), min(q[0] for q in fari)
        if min(q[1] for q in targa) - 0.02 < hz < max(q[1] for q in targa) + 0.02 and t1 > di_lato - 0.09 and f0 - t1 > 0.19:
            di_lato = (t1 + 0.03 + f0) / 2      # 3 cm: la cornice della targa
    p = Vector((c.x, c.y, hz)) + lat * di_lato - fwd * (meta + 1)
    hit = spara(dg, p, fwd)
    if hit:
        out["post"] = coord(*hit)
    return out


def main():
    # moto e quad: la coda è troppo stretta e c'è già la targa, niente scritta
    with open(os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "veicoli.json"), encoding="utf-8") as f:
        moto = {str(v["model"]) for v in json.load(f)["veicoli"] if v.get("tipo") == "moto"}
    res = []
    for path in sorted(glob.glob(os.path.join(VEICOLI, "*.fbx"))):
        n = os.path.splitext(os.path.basename(path))[0]
        if not n.isdigit() or n in moto or os.path.getsize(path) < 1000:
            continue
        m = misura(path)
        if m:
            m["model"] = int(n)
            res.append(m)
            print(n, m.get("ant"), m.get("post"))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"note": "Generato da Tools/posa_stemmi.py: non modificare a mano",\n "veicoli": [\n')
        f.write(",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in res))
        f.write("\n]}\n")
    print(f"{len(res)} veicoli -> {OUT}")


main()
