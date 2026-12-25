"""
La posa di chi è seduto a giocare a carte, per Core/PosaCarte.cs: le rotazioni locali di ogni osso prese dalla clip seduta.
Braccia, mani, busto e testa li muove poi il gioco, secondo dove sono le carte.

    python3 Tools/posa_carte.py        # riscrive Resources/Salento/posa_carte.json
Serve un personaggio vero (git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/uccio.fbx").
"""
import json
import os

from fbx_corpo import PERSONAGGI, Clip, Corpo

FERME = ["Armature", "root", "DEF-hips"]

if __name__ == "__main__":
    c = Corpo(os.path.join(PERSONAGGI, "uccio.fbx"))
    rot, pos = Clip("Sitting_Idle_Loop").a(0)
    c.posa(rot, pos)
    d = {"ossa": list(c.ordine), "ferme": FERME, "pos": [], "rot": []}
    for o in FERME:
        d["pos"] += [round(float(x), 4) for x in pos.get(o, (0, 0, 0))]
    for o in d["ossa"]:
        d["rot"] += [round(float(x), 4) for x in rot[o]]
    dove = os.path.join(PERSONAGGI, "..", "posa_carte.json")
    open(dove, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False) + "\n")
    print("scritto", os.path.normpath(dove), len(d["ossa"]), "ossa")
