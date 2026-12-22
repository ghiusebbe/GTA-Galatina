"""Scrive il prefab di un luogo senza aprire Unity (serve nelle sessioni cloud, dove Unity non c'è).

    blender -b Modelli/<id>.blend --python Tools/scrivi_prefab.py              # dopo "blender_landmark.py -- esporta"
    blender -b Modelli/<id>.blend --python Tools/scrivi_prefab.py -- --prova   # confronta con il prefab già fatto da Unity

Fa le stesse cose del menu "Salento → Crea prefab dei monumenti dai modelli": toglie la rotazione di 180° ai nodi, mette
il MeshCollider sulla mesh `<id>_collider` senza disegnarla, passa al LOD1 al 30% dello schermo. Crea anche i file .meta
che mancano (modello, cartella .fbm, texture), copiando le impostazioni da nardo_fontana_toro.

Gli identificativi degli oggetti dentro un FBX sono l'xxHash64 di "Type:<tipo>-><percorso>0": per questo si possono
calcolare senza Unity. Un prefab già esistente non viene toccato (si creano solo i .meta che mancano): per rifarlo si usa il menu di Unity.
"""
import hashlib
import os
import re
import sys

import bpy

RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODELLI = os.path.join(RADICE, "Assets/Salento/Modelli")
LUOGHI = os.path.join(RADICE, "Assets/Salento/Resources/Salento/Landmarks")
ESEMPIO = "nardo_fontana_toro"
M = (1 << 64) - 1
P1, P2, P3, P4, P5 = 11400714785074694791, 14029467366897019727, 1609587929392839161, 9650029242287828579, 2870177450012600261


def _rot(x, r):
    return ((x << r) | (x >> (64 - r))) & M


def _giro(a, i):
    return _rot((a + i * P2) & M, 31) * P1 & M


def xxh64(b):
    n, p = len(b), 0
    if n >= 32:
        v = [(P1 + P2) & M, P2, 0, -P1 & M]
        while p <= n - 32:
            for k in range(4):
                v[k] = _giro(v[k], int.from_bytes(b[p:p + 8], "little"))
                p += 8
        h = (_rot(v[0], 1) + _rot(v[1], 7) + _rot(v[2], 12) + _rot(v[3], 18)) & M
        for k in v:
            h = ((h ^ _giro(0, k)) * P1 + P4) & M
    else:
        h = P5
    h = (h + n) & M
    while p + 8 <= n:
        h = (_rot(h ^ _giro(0, int.from_bytes(b[p:p + 8], "little")), 27) * P1 + P4) & M
        p += 8
    if p + 4 <= n:
        h = (_rot(h ^ (int.from_bytes(b[p:p + 4], "little") * P1 & M), 23) * P2 + P3) & M
        p += 4
    while p < n:
        h = _rot(h ^ (b[p] * P5 & M), 11) * P1 & M
        p += 1
    h ^= h >> 33
    h = h * P2 & M
    h ^= h >> 29
    h = h * P3 & M
    h ^= h >> 32
    return h - (1 << 64) if h >> 63 else h


def idfile(tipo, percorso):
    return xxh64(f"Type:{tipo}->{percorso}0".encode())


def ids(nome):
    """identificativi, dentro l'FBX di `nome`, che il prefab nomina."""
    R = "//RootNode/root"
    d = {"mesh": idfile("Mesh", nome + "_collider"), "oggetto": idfile("GameObject", f"{R}/{nome}_collider"),
         "disegno": idfile("MeshRenderer", f"{R}/{nome}_collider/MeshRenderer")}
    for s in ("_LOD0", "_LOD1", "_collider"):
        d["posa" + s] = idfile("Transform", f"{R}/{nome}{s}/Transform")
    return d


def guid(testo):
    return hashlib.md5(("salento:" + testo).encode()).hexdigest()


def leggi(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def meta(percorso, esempio):
    """crea <percorso>.meta copiando le impostazioni del file d'esempio, se non c'è già; rende il guid."""
    p = percorso + ".meta"
    if not os.path.exists(p):
        testo = re.sub(r"guid: \w{32}", "guid: " + guid(os.path.relpath(percorso, RADICE).replace(os.sep, "/")), leggi(esempio + ".meta"), count=1)
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(testo)
    return re.search(r"guid: (\w{32})", leggi(p)).group(1)


def main():
    nome = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
    prefab = os.path.join(LUOGHI, nome + ".prefab")
    if "--prova" in sys.argv:
        veri = set(map(int, re.findall(r"fileID: (-?\d{12,}), guid", leggi(prefab))))
        mancano = [k for k, v in ids(nome).items() if v not in veri]
        print(f"{nome}: " + ("gli identificativi calcolati sono quelli di Unity" if not mancano else f"NON tornano: {mancano}"))
        return
    es_fbm = os.path.join(MODELLI, ESEMPIO + ".fbm")
    fbx, fbm = os.path.join(MODELLI, nome + ".fbx"), os.path.join(MODELLI, nome + ".fbm")
    g = meta(fbx, os.path.join(MODELLI, ESEMPIO + ".fbx"))
    if os.path.isdir(fbm):
        meta(fbm, es_fbm)
        es_png = next(os.path.join(es_fbm, f) for f in sorted(os.listdir(es_fbm)) if f.endswith(".png"))
        for f in sorted(os.listdir(fbm)):
            if f.endswith(".png"):
                meta(os.path.join(fbm, f), es_png)
    if os.path.exists(prefab):
        print(f"{nome}: il prefab c'è già, non lo tocco (creati solo i .meta che mancavano)")
        return

    testo = leggi(os.path.join(LUOGHI, ESEMPIO + ".prefab"))
    vecchio = re.search(r"guid: (\w{32}), type: 3", testo).group(1)
    a, b = ids(ESEMPIO), ids(nome)
    for k in a:
        assert str(a[k]) in testo, k
        testo = testo.replace(f"fileID: {a[k]},", f"fileID: {b[k]},")
    testo = testo.replace(vecchio, g).replace(ESEMPIO, nome)
    for k, numero in enumerate(sorted(set(re.findall(r"&(\d+)", testo)))):        # identificativi propri del prefab
        testo = testo.replace(numero, str(xxh64(f"{nome}:{k}".encode()) & (M >> 1)))
    # centro del LODGroup: metà dell'ingombro del modello (x est, z nord)
    punti = [ob.matrix_world @ v.co for ob in bpy.data.collections["Modello"].all_objects if ob.type == "MESH" for v in ob.data.vertices]
    cx, cz = ((min(p[i] for p in punti) + max(p[i] for p in punti)) / 2 for i in (0, 1))
    riga = re.search(r"    - target: \{[^}]*\}\r?\n      propertyPath: m_LocalReferencePoint\.z\r?\n      value: [^\n]*\n      objectReference: [^\n]*\n", testo).group(0)
    nuove = "".join(re.sub(r"value: [^\r\n]*", f"value: {v:.4f}", riga.replace("Point.z", "Point." + asse)) for asse, v in (("x", cx), ("z", cz)))
    testo = testo.replace(riga, nuove)
    with open(prefab, "w", encoding="utf-8", newline="") as f:
        f.write(testo)
    meta(prefab, os.path.join(LUOGHI, ESEMPIO + ".prefab"))
    print(f"scritto {os.path.relpath(prefab, RADICE)} (centro {cx:.2f}, {cz:.2f})")


main()
