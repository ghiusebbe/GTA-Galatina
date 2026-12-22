"""
Corpi umani veri a pochi poligoni, da MakeHuman/MPFB (CC0), senza Blender: li legge dagli zip originali, li modella (età, muscoli,
peso) e li mette sulle ossa dei personaggi del gioco. Usato da Tools/bagnanti.py.

    mpfb.zip     https://extensions.blender.org/add-ons/mpfb/   (corpo base, forme, scheletro e pesi "game_engine")
    assets.zip   https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
                 (corpi a pochi poligoni male1591 e female1605, pelli)

Spazio di lavoro: quello di Unity (x a destra, y in alto, z avanti, metri).
"""
import gzip
import io
import json
import zipfile

import numpy as np

# osso MakeHuman -> osso del gioco
OSSA = {"pelvis": "DEF-hips", "spine_01": "DEF-spine.001", "spine_02": "DEF-spine.002", "spine_03": "DEF-spine.003", "neck_01": "DEF-neck", "head": "DEF-head"}
for s, S in (("l", "L"), ("r", "R")):
    for a, b in (("clavicle", "shoulder"), ("upperarm", "upper_arm"), ("lowerarm", "forearm"), ("hand", "hand"),
                 ("thigh", "thigh"), ("calf", "shin"), ("foot", "foot"), ("ball", "toe")):
        OSSA[f"{a}_{s}"] = f"DEF-{b}.{S}"
    for d in ("index", "middle", "pinky", "ring", "thumb"):
        for i in (1, 2, 3):
            OSSA[f"{d}_0{i}_{s}"] = f"DEF-{'' if d == 'thumb' else 'f_'}{d}.0{i}.{S}"


class Libreria:
    def __init__(self, mpfb, assets):
        self.m, self.a = zipfile.ZipFile(mpfb), zipfile.ZipFile(assets)
        self.base, gruppi, g = [], {}, None
        for r in self.m.read("data/3dobjs/base.obj").decode().splitlines():
            if r.startswith("v "):
                self.base.append([float(x) for x in r.split()[1:4]])
            elif r.startswith("g "):
                g = r[2:].strip()
            elif r.startswith("f ") and g.startswith("joint-"):
                gruppi.setdefault(g, set()).update(int(x.split("/")[0]) - 1 for x in r.split()[1:])
        self.base = np.array(self.base)
        self.giunti = {k: sorted(v) for k, v in gruppi.items()}
        self.rig = json.loads(self.m.read("data/rigs/standard/rig.game_engine.json"))
        self.rig = self.rig.get("bones", self.rig)
        self.pesi = json.loads(self.m.read("data/rigs/standard/weights.game_engine.json"))["weights"]

    def forma(self, nome):
        """Uno spostamento (indici, delta) di data/targets."""
        t = gzip.decompress(self.m.read(f"data/targets/{nome}.target.gz")).decode()
        r = [x.split() for x in t.splitlines() if x and x[0] != "#"]
        return np.array([int(x[0]) for x in r], int), np.array([[float(k) for k in x[1:4]] for x in r]).reshape(-1, 3)

    def umano(self, sesso, anni=.5, muscoli=.5, peso=.5, ideale=.5, seno=.5, altro={}):
        """Vertici del corpo base. anni: 0,5 = 25 anni, 1 = 90 (solo adulti); muscoli, peso, ideale, seno: 0..1, 0,5 = medio."""
        assert .5 <= anni <= 1
        v = self.base.copy()

        def tre(x, *n):
            return [(n[1], 1 - abs(x - .5) * 2), (n[0], max(0, .5 - x) * 2), (n[2], max(0, x - .5) * 2)]

        def metti(nome, w):
            if w > 1e-4:
                i, d = self.forma(nome)
                v[i] += d * w

        eta = [("young", 2 - anni * 2), ("old", anni * 2 - 1)]
        M, W = tre(muscoli, "minmuscle", "averagemuscle", "maxmuscle"), tre(peso, "minweight", "averageweight", "maxweight")
        for e, we in eta:
            metti(f"macrodetails/caucasian-{sesso}-{e}", we)
            for m, wm in M:
                for p, wp in W:
                    metti(f"macrodetails/universal-{sesso}-{e}-{m}-{p}", we * wm * wp)
                    if ideale > .5:
                        metti(f"macrodetails/proportions/{sesso}-{e}-{m}-{p}-idealproportions", we * wm * wp * (ideale - .5) * 2)
                    if sesso == "female" and seno != .5:
                        c = "mincup" if seno < .5 else "maxcup"
                        metti(f"breast/female-{e}-{m}-{p}-{c}-averagefirmness", we * wm * wp * abs(seno - .5) * 2)
        for n, w in altro.items():
            metti(n, w)
        return v

    def ossa(self, v):
        """Testa e coda delle ossa sul corpo v."""
        def punto(d):
            s = d["strategy"]
            if s == "CUBE":
                return v[self.giunti[d["cube_name"]]].mean(0)
            return v[d["vertex_indices"] if s == "MEAN" else [d["vertex_index"]]].mean(0)
        return {k: (punto(b["head"]), punto(b["tail"])) for k, b in self.rig.items()}

    def leggero(self, nome, v):
        """Il corpo a pochi poligoni 'nome' vestito sulla forma v: vertici, facce, coordinate texture per angolo, pesi per osso."""
        rif, w, d, scala, dentro = [], [], [], [1, 1, 1], False
        for r in self.a.read(f"proxymeshes/{nome}/{nome}.proxy").decode("utf-8", "replace").splitlines():
            p = r.split()
            if not p:
                continue
            if p[0] in ("x_scale", "y_scale", "z_scale"):
                k = "xyz".index(p[0][0])
                scala[k] = abs(v[int(p[1]), k] - v[int(p[2]), k]) / float(p[3])
            elif p[0] == "verts":
                dentro = True
            elif dentro and p[0].lstrip("-").isdigit():
                if len(p) == 1:
                    rif.append([int(p[0])] * 3); w.append([1, 0, 0]); d.append([0, 0, 0])
                else:
                    rif.append([int(x) for x in p[:3]]); w.append([float(x) for x in p[3:6]]); d.append([float(x) for x in p[6:9]] or [0, 0, 0])
            elif dentro:
                break
        rif, w = np.array(rif), np.array(w)
        q = (v[rif] * w[..., None]).sum(1) + np.array(d) * scala
        facce, uvf, uv = [], [], []
        for r in self.a.read(f"proxymeshes/{nome}/{nome}.obj").decode().splitlines():
            if r.startswith("vt "):
                uv.append([float(x) for x in r.split()[1:3]])
            elif r.startswith("f "):
                k = [x.split("/") for x in r.split()[1:]]
                facce.append([int(x[0]) - 1 for x in k]); uvf.append([int(x[1]) - 1 for x in k])
        pesi = {}
        for o, voci in self.pesi.items():
            if o not in OSSA:
                continue
            tutti = np.zeros(len(v))
            for i, x in voci:
                tutti[int(i)] = x
            p = (tutti[rif] * w).sum(1)
            pesi[o] = np.maximum(p, 0)
        return q, facce, np.array(uv), uvf, pesi

    def pelle(self, cartella):
        from PIL import Image
        n = next(n for n in self.a.namelist() if n.startswith(f"skins/{cartella}/") and n.endswith(".png"))
        return Image.open(io.BytesIO(self.a.read(n))).convert("RGB")
