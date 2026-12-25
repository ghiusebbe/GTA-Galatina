"""
Terreno del gioco attorno a un luogo che segue il pendio vero ("terrenoVero" in world.json), per il suo modello.

    python3 Tools/terreno_modello.py <id luogo> [--largo 6]   scrive Tools/sorgenti/<id>/terreno.json (largo = nodi per parte, uno ogni 25 m)
    python3 Tools/terreno_modello.py <id luogo> --controlla   dice di quanto il terreno di adesso è diverso da quello salvato

Nel file: i nodi della griglia di rilievo.bytes attorno al luogo, in metri rispetto al terreno nel suo punto. Lo leggono la ricetta del
modello (pavimenti e muri che seguono il pendio: vedi suolo() in Modelli/sancataldo_molo.py) e Tools/anteprima_modello.py --scatto.
Dopo genera_rilievo.py si lancia con --controlla: oltre 3 cm il file va riscritto e il modello rifatto.
Dentro una città murata (Otranto, Gallipoli) il gioco usa le quote dello strato in quel punto (Rilievo.Strato): qui si leggono quelle.
"""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bordi_strade  # noqa: E402
import proiezione  # noqa: E402

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LARGO = 3                                                  # nodi per parte: 3 x 25 m attorno al punto


def strato(x, y):
    """Lo strato chiuso da mura che contiene il punto, come Rilievo.Strato: (ix, iz, nx, nz, quote in centimetri), o None sul terreno normale."""
    with open(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "rilievo.bytes"), "rb") as f:
        b = f.read()
    nx, nz = struct.unpack("<ii", b[4:12])
    o = 24 + nx * nz * 2
    if b[o:o + 4] != b"TRP2":
        return None
    quanti, o = struct.unpack("<i", b[o + 4:o + 8])[0], o + 8
    for _ in range(quanti):
        n, ix, iz, nx, nz = struct.unpack("<5i", b[o + 4:o + 24])
        giro = struct.unpack(f"<{2 * n}f", b[o + 24:o + 24 + 8 * n])
        o += 24 + 10 * n
        if bordi_strade.dentro((x, y), list(zip(giro[::2], giro[1::2]))):
            return ix, iz, nx, nz, struct.unpack(f"<{nx * nz}h", b[o:o + 2 * nx * nz])
        o += 2 * nx * nz
    return None


def nodi(id_, largo=LARGO):
    with open(os.path.join(REPO, "Assets", "Salento", "Resources", "Salento", "world.json"), encoding="utf-8") as f:
        w = json.load(f)
    luogo = next((p for p in w["pois"] if p["id"] == id_), None)
    if not luogo:
        sys.exit(f"{id_}: non c'è in world.json")
    sposta = luogo.get("offset") or {}
    t = next((t for t in w["towns"] if t["id"] == luogo.get("town")), luogo)     # fuori dai paesi il punto sta sulla mappa accorciata
    x, y = proiezione.Proiezione(w).gioco(t["lat"], t["lon"])[:2]
    if luogo.get("lat"):                                    # se no "offset" parte dal centro del paese
        x += (luogo["lon"] - t["lon"]) * 111320 * math.cos(math.radians(w["origin"]["lat"]))
        y += (luogo["lat"] - t["lat"]) * 110574
    x, y = x + sposta.get("x", 0), y + sposta.get("y", 0)
    r = bordi_strade.Rilievo()
    gx, gz = (x - r.x0) / r.c, (y - r.z0) / r.c
    i, j = int(gx), int(gz)
    h = lambda a, b: r.h[b * r.nx + a] / 100
    s = strato(x, y)
    if s:                                                  # fuori dalla finestra dello strato: il nodo più vicino
        ix, iz, nx, nz, q = s
        h = lambda a, b: q[min(max(b - iz, 0), nz - 1) * nx + min(max(a - ix, 0), nx - 1)] / 100
    u, v = gx - i, gz - j
    a, b, c, d = h(i, j), h(i + 1, j), h(i, j + 1), h(i + 1, j + 1)
    zero = a + (b - a) * u + (d - b) * v if u >= v else a + (d - c) * u + (c - a) * v          # stessi triangoli di Rilievo.cs
    i, j = i - largo + 1, j - largo + 1
    return {"cosa": "terreno del gioco attorno al luogo: nodi della griglia di rilievo.bytes, metri rispetto al punto del luogo", "passo": float(r.c),
            "punto": [round(float(gx - i), 5), round(float(gz - j), 5)], "verso": luogo.get("heading", 0),
            "quote": [[round(float(h(i + k, j + n) - zero), 3) for k in range(2 * largo)] for n in range(2 * largo)]}


def main():
    argomenti = [a for a in sys.argv[1:] if a != "--"]
    id_ = next((a for a in argomenti if not a.startswith("--")), None)
    if not id_:
        raise SystemExit(__doc__)
    file = os.path.join(REPO, "Tools", "sorgenti", id_, "terreno.json")
    if "--controlla" in argomenti:
        with open(file, encoding="utf-8") as f:
            v = json.load(f)
        nuovo = nodi(id_, len(v["quote"]) // 2)
        diverso = max([abs(a - b) for r, s in zip(v["quote"], nuovo["quote"]) for a, b in zip(r, s)] + [v["passo"] * abs(a - b) for a, b in zip(v["punto"], nuovo["punto"])])
        print(f"{id_}: scarto massimo {diverso:.3f} m" + ("" if diverso <= 0.03 and v["verso"] == nuovo["verso"] else "  ATTENZIONE: riscrivi il file e rifai il modello"))
        return
    nuovo = nodi(id_, int(argomenti[argomenti.index("--largo") + 1]) if "--largo" in argomenti else LARGO)
    os.makedirs(os.path.dirname(file), exist_ok=True)
    righe = ",\n    ".join(json.dumps(r) for r in nuovo.pop("quote"))
    with open(file, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(nuovo, ensure_ascii=False, indent=1)[:-2] + ',\n "quote": [\n    ' + righe + "\n ]\n}\n")
    print("scritto", os.path.relpath(file, REPO))


if __name__ == "__main__":
    main()
