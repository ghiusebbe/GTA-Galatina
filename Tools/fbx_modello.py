"""
Rifà senza Blender le forme e i colori di un modello già in gioco, tenendo il suo FBX: nomi, identificativi e prefab restano gli stessi,
quindi in Unity non c'è niente da ricollegare. Usato da Tools/modelli/leuca_faro.py.

    m = Mesh(); m.faccia("ferro", [(x, y, z), ...], uv, verso)     # metri, y in alto, assi del file: x = OVEST, z = NORD (Unity gira la x)
    riscrivi("Assets/Salento/Modelli/<id>.fbx", {"LOD0": m, "LOD1": m1, "collider": c}, materiali)

materiali: {identificativo del materiale nell'FBX: (nome nuovo, file della texture in <id>.fbm oppure None)}; gli altri vengono tolti.
Il nome decide la lucidità (LandmarkBuilder.Opachi): vetr*, marmo*, ferro*, bronzo*; tutto il resto è opaco.
"""
import hashlib
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fbx_corpo import Arr, Fbx  # noqa: E402


class Mesh:
    def __init__(self):
        self.t = []                                           # (materiale, 3 punti, 3 uv, 3 normali)

    def faccia(self, mat, punti, uv, verso, normali=None):
        """Poligono piano e convesso; verso = da che parte guarda (basta indicativo). normali = una per vertice, se è un pezzo tondo."""
        p = np.array(punti, float)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        l = np.linalg.norm(n)
        if l < 1e-9:
            return
        uv, N = np.array(uv, float), np.array(normali if normali is not None else [n / l] * len(p), float)
        if n @ np.array(verso, float) < 0:
            p, uv, N = p[::-1], uv[::-1], N[::-1] if normali is not None else -N
        for i in range(1, len(p) - 1):
            if np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) > 1e-9:
                self.t.append((mat, p[[0, i, i + 1]], uv[[0, i, i + 1]], N[[0, i, i + 1]]))


def _testo(n, i, nuovo):
    """Cambia la parte prima dello zero ('nome\\0\\1Material') di una proprietà di testo."""
    v = n.prop[i][1]
    n.prop[i] = ("S", nuovo.encode() + (v[v.index(b"\0"):] if b"\0" in v else b""))


def riscrivi(percorso, mesh, materiali):
    f = Fbx(percorso)
    cartella = os.path.splitext(percorso)[0] + ".fbm"
    legami = [(l, l.p(1), l.p(2)) for l in f.legami]
    via, per_id = set(), {o.id: o for o in f.oggetti}
    for o in [o for o in f.oggetti if o.nome == "Material"]:
        tex = [a for _, a, b in legami if b == o.id and per_id[a].nome == "Texture"]
        vid = [a for _, a, b in legami if b in tex]
        nome, png = materiali.get(o.id, (None, None))
        if nome is None:
            via |= {o.id, *tex}
            continue
        _testo(o, 1, nome)
        if png is None:
            via |= set(tex)
        for t in tex if png else []:
            _testo(per_id[t].f("Media"), 0, png[:-4])
        for x in [per_id[i] for i in tex + vid] if png else []:
            for c in x.figli:
                if c.nome in ("FileName", "Filename"):
                    c.prop[0] = ("S", f"{os.path.basename(cartella)}\\{png}".encode())
                elif c.nome == "RelativeFilename":
                    c.prop[0] = ("S", f"{os.path.basename(cartella)}\\{png}".encode())
            if x.nome == "Video":
                _testo(x, 1, png[:-4])
    usati = {a for _, a, b in legami if b not in via and b in per_id and per_id[b].nome == "Texture"}
    via |= {o.id for o in f.oggetti if o.nome == "Video" and o.id not in usati}
    f.oggetti[:] = [o for o in f.oggetti if o.id not in via]
    f.legami[:] = [l for l, a, b in legami if a not in via and b not in via]
    ordine = [materiali[o.id][0] for o in f.oggetti if o.nome == "Material"]
    conti = {}
    for o in f.oggetti:
        conti[o.nome] = conti.get(o.nome, 0) + 1
    defi = f.f("Definitions")
    for c in list(defi.figli):
        if c.nome == "ObjectType" and c.p(0) != "GlobalSettings":
            if c.p(0) in conti:
                c.f("Count").prop[0] = ("I", struct.pack("<i", conti[c.p(0)]))
            else:
                defi.figli.remove(c)
    defi.f("Count").prop[0] = ("I", struct.pack("<i", 1 + sum(conti.values())))
    for g in [o for o in f.oggetti if o.nome == "Geometry"]:
        m = next(v for k, v in mesh.items() if k in g.etichetta)
        P = np.array([t[1] for t in m.t]).reshape(-1, 3)
        U = np.array([t[2] for t in m.t]).reshape(-1, 2)
        N = np.array([t[3] for t in m.t]).reshape(-1, 3)
        v, idx = np.unique(P.round(4), axis=0, return_inverse=True)
        uv, ui = np.unique(U.round(5), axis=0, return_inverse=True)
        no, ni = np.unique(N.round(4), axis=0, return_inverse=True)
        idx = idx.ravel().astype("<i4")
        idx[2::3] = -idx[2::3] - 1
        d = {n.nome: n for n in g.figli}
        d["Vertices"].prop[0] = ("d", Arr.da("d", v))
        d["PolygonVertexIndex"].prop[0] = ("i", Arr.da("i", idx))
        if "Edges" in d:                                      # facoltativo: Unity se li ricalcola
            g.figli.remove(d["Edges"])
        for strato, a, b, va, vb in (("LayerElementNormal", "Normals", "NormalsIndex", no, ni), ("LayerElementUV", "UV", "UVIndex", uv, ui)):
            d[strato].f(a).prop[0] = ("d", Arr.da("d", va))
            d[strato].f(b).prop[0] = ("i", Arr.da("i", vb.ravel()))
        d["LayerElementMaterial"].f("Materials").prop[0] = ("i", Arr.da("i", [ordine.index(t[0]) for t in m.t]))
        print(f"{g.etichetta}: {len(m.t)} triangoli, da {v.min(0).round(2)} a {v.max(0).round(2)}")
    f.salva(percorso)


def texture(percorso_fbx, nome, immagine):
    """Salva la texture nella cartella .fbm del modello, col suo .meta (copiato da una sorella)."""
    d = os.path.splitext(percorso_fbx)[0] + ".fbm"
    p = os.path.join(d, nome)
    immagine.save(p, optimize=True)
    if not os.path.exists(p + ".meta"):
        s = open(os.path.join(d, next(x for x in sorted(os.listdir(d)) if x.endswith(".png.meta"))), encoding="utf-8").read()
        i = s.index("guid: ") + 6
        open(p + ".meta", "w", encoding="utf-8", newline="\n").write(s[:i] + hashlib.md5(f"{os.path.basename(d)}/{nome}".encode()).hexdigest() + s[i + 32:])
