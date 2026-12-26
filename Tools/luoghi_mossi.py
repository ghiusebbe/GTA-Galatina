#!/usr/bin/env python3
"""
Chi si è mosso? Confronta il terreno di adesso con quello di un altro commit, dentro la pianta di ogni luogo che c'era già.

    python3 Tools/luoghi_mossi.py [commit]      (senza niente: origin/main)

Si lancia dopo genera_rilievo.py, prima di salvare: una costa ritoccata a Nardò può alzare il mare davanti a un modello vicino, o spostare di un metro una
scogliera a Castro. Deve uscire "luoghi col terreno cambiato: 0", o solo quelli che si volevano cambiare; ognuno di quelli in elenco vuole
`terreno_modello.py <id> --controlla`, e se il suo modello segue il terreno va rifatto. Con git LFS non c'entra: rilievo.bytes sta in git normale.
"""
import json
import math
import os
import struct
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proiezione  # noqa: E402

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATI = "Assets/Salento/Resources/Salento/"
SOGLIA = 0.03                                               # metri: sotto non si vede


def leggi(b):
    nx, nz, x0, z0, c = struct.unpack("<iifff", b[4:24])
    return np.frombuffer(b, "<i2", nx * nz, 24).reshape(nz, nx) / 100.0, x0, z0, c, b[24 + nx * nz * 2:]


def main():
    prima = next((a for a in sys.argv[1:] if not a.startswith("-")), "origin/main")
    vecchio = lambda f: subprocess.check_output(["git", "-C", REPO, "show", f"{prima}:{DATI}{f}"])
    mondo = json.loads(vecchio("world.json"))
    a, x0, z0, c, coda = leggi(vecchio("rilievo.bytes"))
    with open(os.path.join(REPO, DATI, "rilievo.bytes"), "rb") as f:
        b, X0, Z0, C, coda2 = leggi(f.read())
    if a.shape != b.shape or (x0, z0, c) != (X0, Z0, C):
        sys.exit("la griglia del terreno è cambiata: il confronto nodo per nodo non vale")
    diff, pro, paesi, mossi = np.abs(a - b), proiezione.Proiezione(mondo), {t["id"]: t for t in mondo["towns"]}, 0
    for p in mondo["pois"]:
        t = paesi.get(p.get("town"), p)
        if "lat" not in t:
            continue
        x, y = (float(v) for v in pro.gioco(t["lat"], t["lon"])[:2])
        if p.get("lat") and p.get("town"):
            x += (p["lon"] - t["lon"]) * 111320 * math.cos(math.radians(mondo["origin"]["lat"]))
            y += (p["lat"] - t["lat"]) * 110574
        o, r = p.get("offset") or {}, max(10.0, p.get("clearRadius") or 0)
        giro = [tuple(map(float, s.split(","))) for s in p["clearArea"].split(";")] if p.get("clearArea") else [(-r, -r), (r, r)]
        i, j = [x + o.get("x", 0) + q[0] for q in giro], [y + o.get("y", 0) + q[1] for q in giro]
        d = diff[max(0, int((min(j) - z0) / c)):int((max(j) - z0) / c) + 2, max(0, int((min(i) - x0) / c)):int((max(i) - x0) / c) + 2]
        if d.size and d.max() > SOGLIA:
            mossi += 1
            print(f"{p['id']}: fino a {d.max():.2f} m")
    print(f"nodi cambiati: {int((diff > SOGLIA).sum())}; mura e terrapieni {'uguali' if coda == coda2 else 'CAMBIATI'}")
    print(f"luoghi col terreno cambiato: {mossi}")


if __name__ == "__main__":
    main()
