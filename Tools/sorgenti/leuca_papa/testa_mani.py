#!/usr/bin/env python3
"""Testa e mani per la statua del papa a Leuca, da MakeHuman/MPFB (CC0), senza Blender. Serve solo per rifare testa_mani.npz.

    python3 Tools/sorgenti/leuca_papa/testa_mani.py <mpfb.zip> <makehuman_system_assets_cc0.zip>      (dove si scaricano: Tools/corpo_makehuman.py)

Scrive testa_mani.npz: tre maglie (testa, mano destra aperta, mano sinistra che stringe un'asta) nelle coordinate di scolpire.py: x = destra di chi
guarda, y = in alto, z = indietro. Testa: metri, mento a y = 0, larga 1 fra gli zigomi. Mani: polso nell'origine, lunghe 1 dal polso alla punta del medio.
"""
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", ".."))
from corpo_makehuman import Libreria  # noqa: E402

VISO = {"head/head-age-incr": .75, "head/head-fat-incr": .30, "head/head-square": .25, "cheek/l-cheek-volume-incr": .25, "cheek/r-cheek-volume-incr": .25,
        "nose/nose-volume-incr": .35, "nose/nose-scale-horiz-incr": .30, "nose/nose-point-width-incr": .3, "mouth/mouth-laugh-lines-in": .9,
        "mouth/mouth-scale-horiz-incr": .45, "mouth/mouth-upperlip-volume-decr": .7, "mouth/mouth-lowerlip-volume-decr": .5, "mouth/mouth-angles-up": .5, "expression/units/caucasian/mouth-corner-puller": .55,
        "neck/neck-double-incr": .45, "chin/chin-width-incr": .3, "forehead/forehead-scale-vert-incr": .3}
for _l in "lr":
    VISO.update({f"eyes/{_l}-eye-bag-incr": .9, f"eyes/{_l}-eye-scale-decr": .2, f"eyes/{_l}-eye-eyefold-down": .6, f"eyes/{_l}-eye-height2-decr": .5,
                 f"ears/{_l}-ear-scale-incr": .45, f"ears/{_l}-ear-lobe-incr": .5, f"ears/{_l}-ear-wing-incr": .35,
                 f"hands/{_l}-hand-fingers-diameter-incr": .35})
VISO["eyebrows/eyebrows-trans-down"] = .35


def gira(asse, gradi):
    a = np.array(asse, float) / np.linalg.norm(asse)
    g = np.radians(gradi)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(g) * K + (1 - np.cos(g)) * K @ K


def main(mpfb, assets):
    L = Libreria(mpfb, assets)
    v = L.umano("male", anni=.90, muscoli=.45, peso=.60, altro=VISO)
    facce, g = {}, None
    for r in L.m.read("data/3dobjs/base.obj").decode().splitlines():
        if r.startswith("g "):
            g = r[2:].strip()
        elif r.startswith("f ") and g in ("body", "helper-l-eye", "helper-r-eye"):
            k = [int(x.split("/")[0]) - 1 for x in r.split()[1:]]
            facce.setdefault(g, []).append(k)
    ossa = L.ossa(v)
    pesi = {o: np.zeros(len(v)) for o in L.pesi}
    for o, voci in L.pesi.items():
        for i, x in voci:
            pesi[o][int(i)] = x

    def maglia(gruppi, dentro):
        """I triangoli dei gruppi che stanno tutti dentro, con i soli vertici che servono."""
        t = [(q[0], q[j], q[j + 1]) for n in gruppi for q in facce[n] if dentro[q].all() for j in range(1, len(q) - 1)]
        u, k = np.unique(np.array(t), return_inverse=True)
        return u, k.reshape(-1, 3)
    fuori = {}
    # ---- testa: MakeHuman guarda verso +z e x cresce a sinistra sua, cioè a destra di chi guarda; qui si guarda verso -z
    collo = ossa["neck_01"][0][1]
    u, t = maglia(("body", "helper-l-eye", "helper-r-eye"), v[:, 1] > collo - .25)
    p = v[u].copy()
    mento = p[(np.abs(p[:, 0]) < .12) & (p[:, 2] > np.quantile(p[:, 2], .90))][:, 1].min()
    c = p[(p[:, 1] > mento + .7) & (p[:, 1] < mento + 1.0) & (p[:, 2] > ossa["head"][0][2] + .4)]
    largo = np.ptp(c[:, 0])
    p = (p - (0, mento, ossa["head"][0][2])) / largo
    fuori["testa_v"], fuori["testa_t"] = p * (1, 1, -1), t[:, ::-1]
    print("testa", len(p), "vertici", len(t), "triangoli; largo", largo)
    # ---- mani: dita piegate alle giunture, poi polso nell'origine
    for lato, nome, stringe in (("r", "destra", False), ("l", "sinistra", True)):
        q = v.copy()
        polso, nocca = ossa[f"hand_{lato}"][0], ossa[f"middle_01_{lato}"][0]
        lungo = (nocca - polso) / np.linalg.norm(nocca - polso)
        traverso = ossa[f"index_01_{lato}"][0] - ossa[f"pinky_01_{lato}"][0]
        traverso -= lungo * (traverso @ lungo); traverso /= np.linalg.norm(traverso)
        palmo = np.cross(traverso, lungo) * (1 if lato == "r" else -1)               # fuori dal palmo
        A = {}
        for d in ("index", "middle", "ring", "pinky", "thumb"):
            R, T = np.eye(3), np.zeros(3)
            for k in (1, 2, 3):
                o = f"{d}_0{k}_{lato}"
                if stringe:
                    ang = {1: 68, 2: 92, 3: 55}[k] if d != "thumb" else {1: 20, 2: 30, 3: 35}[k]
                    asse = np.cross(lungo, palmo) if d != "thumb" else np.cross(ossa[o][1] - ossa[o][0], palmo * .8 - traverso * .5)
                else:                                                                 # aperta: dita quasi dritte, appena piegate e scostate
                    ang = {1: 4, 2: 7, 3: 6}[k] * {"index": .6, "middle": 1, "ring": 1.4, "pinky": 1.2, "thumb": .4}[d]
                    asse = np.cross(lungo, palmo)
                c0 = ossa[o][0]
                S = gira(asse, ang)
                if k == 1 and d != "thumb":                                           # dita accostate
                    S = S @ gira(palmo, {"index": 6, "middle": 0, "ring": -7, "pinky": -14}[d])
                T = T + R @ (c0 - S @ c0)
                R = R @ S
                A[o] = (R.copy(), T.copy())
        w = np.zeros(len(v)); m = np.zeros((len(v), 3))
        for o, (R, T) in A.items():
            m += pesi[o][:, None] * (v @ R.T + T); w += pesi[o]
        q = m + (1 - np.clip(w, 0, 1))[:, None] * v
        mano = w + pesi[f"hand_{lato}"] + pesi[f"lowerarm_{lato}"] > .5
        mano &= (v - polso) @ lungo > -.45
        u, t = maglia(("body",), mano)
        punta = ossa[f"middle_03_{lato}"][1]
        s = np.linalg.norm(punta - polso)
        # assi della mano: X = verso il pollice, Y = verso le dita, Z = fuori dal dorso
        B = np.stack([traverso, lungo, -palmo], 1)
        p = (q[u] - polso) @ B / s
        if np.linalg.det(B) < 0:
            t = t[:, ::-1]
        fuori[f"{nome}_v"], fuori[f"{nome}_t"] = p, t
        print(nome, len(p), "vertici", len(t), "triangoli; det", round(np.linalg.det(B)), "ampiezza", np.ptp(p, 0).round(2))
    np.savez_compressed(os.path.join(QUI, "testa_mani.npz"), **{k: x.astype(np.float32 if k.endswith("_v") else np.uint16) for k, x in fuori.items()})


if __name__ == "__main__":
    main(*sys.argv[1:3])
