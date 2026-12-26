"""Trova dove attaccare lo stemma della marca (davanti) e la scritta del modello (dietro) su ogni veicolo.

Per ogni Assets/Salento/Resources/Salento/Veicoli/<n>.fbx spara un raggio sul muso (al centro della mascherina,
o appena sopra il paraurti) e uno sul portellone (sopra il paraurti posteriore, verso il lato di Ruota1),
saltando vetri e ruote. Scrive Assets/Salento/Resources/Salento/stemmi_veicoli.json, che Stemmi.cs legge.

Le misure sono nel sistema delle ruote, uguale in Blender e in Unity:
  f = avanti dal centro delle 4 ruote, u = in alto dal centro delle ruote, l = verso il lato di Ruota1,
  pitch = inclinazione della superficie in gradi (0 = verticale, positivo = guarda verso l'alto),
  su = nome del pezzo colpito (lo stemma gli va attaccato, così si stacca con il paraurti).
Stemma e scritta girano attorno alle targhe di targhe_veicoli.json: prima Tools/posa_targhe.py, poi questo.
Sulle moto lo stemma va sui due fianchi del serbatoio (SERBATOIO, voce "lati"), sul quad davanti (MUSO): l è verso la destra di chi guida e
al posto del pitch c'è la normale intera (nf, nu, nl), perché il serbatoio piega anche in avanti e indietro.

Uso (con dei numeri rifà solo quelli e lascia gli altri come sono: serve dove gli FBX sono segnaposto di Git LFS):
  blender -b --python Tools/posa_stemmi.py -- [numeri...]
"""
import glob
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VEICOLI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "stemmi_veicoli.json")
SALTA = ("Vetro_", "Ruota", "Mod_", "Interni", "Specchietti", "Targhe")
SCRITTA = 0.18                      # larghezza della scritta del modello


# Dove il posto giusto non si indovina dalla forma: quota dal centro delle ruote, letta sulle foto dell'auto vera.
# 427: lo stemma sta nella V cromata in cima alla griglia, la scritta sulla fascia nera sotto il lunotto.
# 405: lo stemma nella parte larga dello scudetto, la scritta sul bordo del baule sopra i fanali.
# 540: lo stemma in cima allo scudetto, la scritta sul portellone fra i fanali.
# 585: lo stemma in alto nello scudo grande, come nel disegno.
# 409: lo stemma piatto sulla punta del cofano, sopra la griglia, come sulla vera.
# 580: lo stemma al centro della griglia ovale, la scritta fra il bordo del baule e la modanatura sopra la targa.
# 467: lo stemma sul dischetto cromato in alto al centro della griglia, come quello vero.
# 408: lo stemma al centro del cofano appena sopra il bordo, la scritta sul portellone sopra i fanali, come nel disegno.
# 412: lo stemma al centro del gradino sotto il parabrezza, come quella vera.
# 482: lo stemma al centro della mascherina, la scritta sulla porta dietro di destra all'altezza della maniglia, come nel disegno.
# 428: lo stemma sul bordo del cofano appena sopra la griglia, la scritta sul portellone sotto il fanale, come nelle foto.
# 531: lo stemma in cima alla barra in mezzo alla griglia, piccolo: sopra c'è la targhetta, sotto la barra si stringe.
# 431: lo stemma in mezzo allo sportello sotto il parabrezza, dove quella vera ha il nome della casa.
# 437: lo stemma in mezzo al musetto, sopra la placca d'argento a freccia, dove il vero ha il suo.
QUOTE = {"437": {"ant": 0.575}, "431": {"ant": 0.63}, "531": {"ant": 0.585, "lato": 0.085}, "499": {"ant": 0.982, "lato": 0.115}, "482": {"ant": 0.559, "post": 0.70}, "412": {"ant": 0.70}, "408": {"ant": 0.42, "post": 0.485}, "405": {"ant": 0.355, "post": 0.61}, "540": {"ant": 0.40, "post": 0.53}, "427": {"ant": 0.41, "post": 0.76}, "428": {"ant": 0.448, "post": 0.557},
         "409": {"ant": 0.462}, "507": {"ant": 0.415}, "585": {"ant": 0.45}, "580": {"ant": 0.184, "post": 0.625}, "467": {"ant": 0.361}}


# Stemma sui fianchi del serbatoio delle moto: centro (f, u dal centro delle ruote) e lato, scelti guardando il modello di fianco.
SERBATOIO = {"461": {"f": 0.08, "u": 0.527, "lato": 0.11}, "521": {"f": -0.04, "u": 0.545, "lato": 0.095},
             "468": {"f": 0.06, "u": 0.525, "lato": 0.115}, "522": {"f": 0.06, "u": 0.565, "lato": 0.10}, "581": {"f": 0.03, "u": 0.49, "lato": 0.10},
             "463": {"f": 0.07, "u": 0.475, "lato": 0.13}, "586": {"f": 0.0, "u": 0.50, "lato": 0.13}, "523": {"f": 0.045, "u": 0.495, "lato": 0.10}}
# Il quad non ha serbatoio: lo stemma sta davanti, sul pannello fra le due sbarre. Nel gioco è una voce "lati" con la normale in avanti.
MUSO = {"471": {"u": 0.33, "lato": 0.13}}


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


def assi_moto(path):
    """Apre il modello: centro delle ruote, avanti, destra di chi guida, scena per i raggi."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    ob = {o.name: o for o in bpy.data.objects}
    w = [centro(ob[f"Ruota{i}"]) if ob[f"Ruota{i}"].type == "MESH" else ob[f"Ruota{i}"].matrix_world.translation.copy() for i in range(4)]
    c = sum(w, Vector()) / 4
    fwd, up = (w[0] + w[1] - w[2] - w[3]) / 2, Vector((0, 0, 1))
    fwd.z = 0
    fwd.normalize()
    return c, fwd, up, fwd.cross(up), bpy.context.evaluated_depsgraph_get()


def piano(path, colpi):
    """Il piano z = ka*a + kb*b + k0 che segue i punti colpiti, appoggiato su quello più in fuori."""
    if len(colpi) < 50:
        raise SystemExit(f"{path}: lo stemma esce dalla carrozzeria ({len(colpi)} punti su 63)")
    a, b, z = (np.array(x) for x in zip(*colpi))
    (ka, kb, k0), *_ = np.linalg.lstsq(np.column_stack([a, b, np.ones_like(a)]), z, rcond=None)
    return ka, kb, k0 + (z - (ka * a + kb * b + k0)).max()


def misura_moto(path, s):
    """I due fianchi del serbatoio: il piano che segue meglio la carrozzeria sotto lo stemma, appoggiato sul punto più in fuori."""
    c, fwd, up, destra, dg = assi_moto(path)
    lati = []
    for verso in (1, -1):
        fuori, colpi = destra * verso, []
        for i in range(-4, 5):
            for j in range(-3, 4):
                a, b = s["f"] + i * s["lato"] / 7, s["u"] + j * s["lato"] / 9
                hit = spara(dg, c + fwd * a + up * b + fuori * 3, -fuori)
                if hit and hit[2].name == "Scocca":
                    colpi.append((a, b, (hit[0] - c).dot(fuori)))
        kf, ku, k0 = piano(path, colpi)
        n = Vector((-kf, -ku, 1.0)).normalized()
        lati.append({"f": s["f"], "u": s["u"], "l": round(float(kf * s["f"] + ku * s["u"] + k0) * verso, 4),
                     "nf": round(n.x, 4), "nu": round(n.y, 4), "nl": round(n.z * verso, 4), "lato": s["lato"], "su": "Scocca"})
    return {"lati": lati}


def misura_muso(path, s):
    """Lo stemma davanti, in mezzo: per il quad."""
    c, fwd, up, destra, dg = assi_moto(path)
    colpi = []
    for i in range(-4, 5):
        for j in range(-3, 4):
            a, b = i * s["lato"] / 9, s["u"] + j * s["lato"] / 7
            hit = spara(dg, c + destra * a + up * b + fwd * 3, -fwd)
            if hit and hit[2].name == "Scocca":
                colpi.append((a, b, (hit[0] - c).dot(fwd)))
    _, ku, k0 = piano(path, colpi)
    n = Vector((1.0, -ku, 0.0)).normalized()
    return {"lati": [{"f": round(float(ku * s["u"] + k0), 4), "u": s["u"], "l": 0.0, "nf": round(n.x, 4), "nu": round(n.y, 4), "nl": 0.0, "lato": s["lato"], "su": "Scocca"}]}


def leggi_targhe():
    """Le targhe montate dal gioco: per modello e lato, bordi laterali e quote dal centro delle ruote (l0, l1, u0, u1)."""
    cart, r = os.path.dirname(OUT), {}
    if not os.path.exists(os.path.join(cart, "targhe_veicoli.json")):
        return r
    with open(os.path.join(cart, "targhe.json"), encoding="utf-8") as f:
        formati = {x["id"]: x for x in json.load(f)["formati"]}
    with open(os.path.join(cart, "targhe_veicoli.json"), encoding="utf-8") as f:
        for v in json.load(f)["veicoli"]:
            for lato in ("ant", "post"):
                if v.get(lato):
                    p, k = v[lato], formati[v[lato]["formato"]]
                    a = k["alt"] / 2 * math.cos(math.radians(p["pitch"]))
                    r[str(v["model"]), lato] = (p["l"] - k["larg"] / 2, p["l"] + k["larg"] / 2, p["u"] - a, p["u"] + a)
    return r


def misura(path, targhe):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    ob = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    n = os.path.splitext(os.path.basename(path))[0]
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
        return {"f": round(d.dot(fwd), 4), "u": round(d.dot(up), 4), "l": round(d.dot(lat), 4) + 0.0,
                "pitch": round(pitch, 1), "su": obj.name}

    out = {}
    # davanti: centro della mascherina, se c'è; se no un palmo sopra il paraurti
    if "Mascherina" in ob:
        hz = centro(ob["Mascherina"]).z
    else:
        hz = bbox(ob["ParaurtiAnt"])[1].z + 0.08 if "ParaurtiAnt" in ob else c.z + 0.25
        # la targa davanti non deve coprire lo stemma: va sopra il suo bordo alto
        t = targhe.get((n, "ant"))
        if t and t[0] < 0.10 and t[1] > -0.10:
            hz = max(hz, c.z + t[3] + 0.10)
    if "ant" in QUOTE.get(n, {}):
        hz = c.z + QUOTE[n]["ant"]
    p = Vector((c.x, c.y, hz)) + fwd * (meta + 1)
    if "ant" in QUOTE.get(n, {}):
        p += lat * 0.004                     # fuori dallo spigolo di mezzo, dove il raggio passa fra una faccia e l'altra
    hit = spara(dg, p, -fwd)
    if hit and hit[1].dot(up) < -0.6:        # dentro una feritoia della griglia: sul listello più vicino, dritto
        vicini = [spara(dg, p + up * dz, -fwd) for dz in (-0.01, 0.01, -0.02, 0.02, -0.03, 0.03, -0.04, 0.04)]
        fuori = max([h[0].dot(fwd) for h in vicini if h] or [0])
        hit = next((h for h in vicini if h and abs(h[1].dot(up)) < 0.35 and h[0].dot(fwd) > fuori - 0.012), hit)
    if hit:
        out["ant"] = coord(*hit)
        if "lato" in QUOTE.get(n, {}):       # stemma piu' piccolo (o piu' grande) di quello solito del tipo di mezzo
            out["ant"]["lato"] = QUOTE[n]["lato"]
    # dietro: sopra il paraurti posteriore, spostata verso il lato di Ruota1
    hz = bbox(ob["ParaurtiPost"])[1].z + 0.12 if "ParaurtiPost" in ob else c.z + 0.35
    meta_l = abs((w[1] - w[0]).dot(lat)) / 2
    di_lato = meta_l * 0.45
    # la scritta non deve finire sulla targa: in mezzo fra la targa e il fanale se ci sta, se no appena sopra
    t, fari = targhe.get((n, "post")), ob.get("FariPost")
    if t and t[2] - 0.03 < hz - c.z < t[3] + 0.03 and t[1] + 0.02 > di_lato - SCRITTA / 2:
        dietro = [o for o in (fari.matrix_world @ v.co - c for v in fari.data.vertices) if o.dot(fwd) < 0] if fari else []
        f0 = min([q.dot(lat) for q in dietro if q.dot(lat) > 0] or [meta_l])
        if f0 - t[1] > SCRITTA + 0.03:
            di_lato = (t[1] + f0) / 2
        else:
            hz = c.z + t[3] + 0.04
    if "post" in QUOTE.get(n, {}):
        hz = c.z + QUOTE[n]["post"]
    p = Vector((c.x, c.y, hz)) + lat * di_lato - fwd * (meta + 1)
    hit = spara(dg, p, fwd)
    if hit:
        out["post"] = coord(*hit)
    return out


def main():
    # moto e quad: la coda è troppo stretta e c'è già la targa, niente scritta; lo stemma solo su quelle di SERBATOIO e MUSO
    with open(os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "veicoli.json"), encoding="utf-8") as f:
        moto = {str(v["model"]) for v in json.load(f)["veicoli"] if v.get("tipo") == "moto"}
    targhe = leggi_targhe()
    chiesti = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    res = []
    if chiesti:
        with open(OUT, encoding="utf-8") as f:
            res = [r for r in json.load(f)["veicoli"] if str(r["model"]) not in chiesti]
    for path in sorted(glob.glob(os.path.join(VEICOLI, "*.fbx"))):
        n = os.path.splitext(os.path.basename(path))[0]
        if not n.isdigit() or (n in moto and n not in SERBATOIO and n not in MUSO) or os.path.getsize(path) < 1000 or (chiesti and n not in chiesti):
            continue
        m = misura_moto(path, SERBATOIO[n]) if n in SERBATOIO else misura_muso(path, MUSO[n]) if n in MUSO else misura(path, targhe)
        if m:
            m["model"] = int(n)
            res.append(m)
            print(n, m.get("ant"), m.get("post"), m.get("lati", ""))
    res.sort(key=lambda r: str(r["model"]))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write('{"note": "Generato da Tools/posa_stemmi.py: non modificare a mano",\n "veicoli": [\n')
        f.write(",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in res))
        f.write("\n]}\n")
    print(f"{len(res)} veicoli -> {OUT}")


if __name__ == "__main__":
    main()
