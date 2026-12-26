#!/usr/bin/env python3
"""
Promontori in scala vera: dove un luogo fuori dai paesi sta su una punta (le torri costiere di Porto Cesareo), la costa di world.json,
accorciata e semplificata, sarebbe uno spuntone largo pochi metri. Qui quel pezzo di costa diventa la riva vera, a misura reale.

    python3 Tools/punte.py            scrive "coastline" in world.json e le classi di suolo (scoglio, incolto, macchia) in suolo.bytes
    python3 Tools/punte.py --prova    dice solo che cosa cambierebbe

Le punte sono in Tools/sorgenti/punte.json. Si può rilanciare quante volte si vuole: non deve cambiare niente. Va rilanciato dopo costa_osm.py e
dopo genera_suolo.py, che riscrivono costa e suoli; poi genera_rilievo.py, genera_minimappa.py e bordi_strade.py.
Dopo genera_rilievo.py si lancia Tools/luoghi_mossi.py: nessun luogo già fatto deve aver cambiato terreno. Se ne escono di lontani, la punta nuova non è lunga quanto
il pezzo tolto più un multiplo di 5 m (vedi _note in punte.json); se ne esce uno vicino, il promontorio gli è finito davanti: va accorciato.
"""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import costa_osm  # noqa: E402
from proiezione import Proiezione  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
SUOLO = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "suolo.bytes")
INCOLTO, MACCHIA, SPIAGGIA, ROCCIA = 2, 4, 5, 6            # classi di genera_suolo.py


def dentro(p, giro):
    si = False
    for (ax, ay), (bx, by) in zip(giro, giro[1:] + giro[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax:
            si = not si
    return si


def dalla_linea(p, linea):
    meglio = 1e9
    for (ax, ay), (bx, by) in zip(linea, linea[1:]):
        L = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
        t = min(1.0, max(0.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L))
        meglio = min(meglio, math.hypot(ax + (bx - ax) * t - p[0], ay + (by - ay) * t - p[1]))
    return meglio


def main():
    prova = "--prova" in sys.argv
    with open(os.path.join(QUI, "sorgenti", "punte.json"), encoding="utf-8") as f:
        punte = json.load(f)["punte"]
    with open(costa_osm.WORLD, encoding="utf-8") as f:
        mondo = json.load(f)
    pro = Proiezione(mondo)
    costa = [(p["lat"], p["lon"]) for p in mondo["coastline"]]
    prima, rive = costa[:], []
    for p in punte:
        gx, gy = (float(v) for v in pro.gioco(p["lat"], p["lon"]))
        capi = [min(range(len(costa)), key=lambda i: math.dist(pro.gioco(*costa[i]), pro.gioco(*q))) for q in (p["da"], p["a"])]
        lontani = [math.dist(pro.gioco(*costa[i]), pro.gioco(*q)) for i, q in zip(capi, (p["da"], p["a"]))]
        if max(lontani) > 2 or capi[0] >= capi[1]:
            sys.exit(f"{p['id']}: i capi non si trovano più sulla costa ({lontani[0]:.0f} e {lontani[1]:.0f} m): correggi 'da' e 'a' in punte.json")
        nuovi = [tuple(round(float(v), 6) for v in pro.vero(gx + x, gy + y)) for x, y in p["giro"]]
        print(f"{p['id']}: {capi[1] - capi[0] - 1} vertici al posto di cui {len(nuovi)}")
        costa[capi[0] + 1:capi[1]] = nuovi
        rive.append((p, [(gx + x, gy + y) for x, y in p["giro"]]))
    if costa != prima and not prova:
        costa_osm.scrivi(costa)

    # suolo: i nodi della punta (quelli chiusi fra la riva nuova e la corda che ne unisce i capi) e i nodi rimasti in mare lì attorno
    with open(SUOLO, "rb") as f:
        b = f.read()
    nx, nz, x0, z0, c = struct.unpack("<iifff", b[4:24])
    s, cambiati = bytearray(b[24:]), 0
    for p, riva in rive:
        xs, zs = [q[0] for q in riva], [q[1] for q in riva]
        for j in range(int((min(zs) - z0) / c), int((max(zs) - z0) / c) + 2):
            for i in range(int((min(xs) - x0) / c), int((max(xs) - x0) / c) + 2):
                q = (x0 + i * c, z0 + j * c)
                if not dentro(q, riva):
                    continue
                d = dalla_linea(q, riva)
                classe = ROCCIA if d < p["scoglio"] else MACCHIA if (round(q[0] / c + 632) * 7 + round(q[1] / c + 680) * 3) % 5 < 2 else INCOLTO    # contate da un punto fisso: se la mappa si allunga le macchie restano lì
                cambiati += s[j * nx + i] != classe
                s[j * nx + i] = classe
    print(f"suolo: {cambiati} nodi cambiati")
    if cambiati and not prova:
        with open(SUOLO, "wb") as f:
            f.write(b[:24] + bytes(s))


if __name__ == "__main__":
    main()
