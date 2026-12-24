#!/usr/bin/env python3
"""
Sposta i punti delle vie che OpenStreetMap disegna storti (Tools/sorgenti/vie.json): sotto un arco stretto bastano due metri per
mandare le auto contro il pilone. Dove serve toglie anche le righe dipinte a terra e sposta i cartelli finiti sotto l'arco. Un punto comune a più vie si sposta in tutte, così la strada resta unita.

Si può rilanciare quante volte si vuole; va rilanciato dopo aver reimportato il paese (dopo viabilita.py).

Uso:  python3 Tools/correggi_vie.py [paese ...]
"""
import json
import math
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PAESI = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "towns")


def main():
    voci = json.load(open(os.path.join(QUI, "sorgenti", "vie.json"), encoding="utf-8"))
    scelti = sys.argv[1:] or [k for k in voci if not k.startswith("_")]
    for paese in (p for p in scelti if p in voci):
        file = os.path.join(PAESI, paese + ".json")
        testo = open(file, encoding="utf-8").read()
        dati = json.loads(testo)
        for v in voci[paese]:
            if "senzaVernice" in v:
                x, y, r = v["senzaVernice"]
                tolti = 0
                for segno in dati.get("terra", []):        # cinque numeri per segno: x, y, gradi, larghezza, lunghezza
                    p = segno["p"]
                    resta = [n for i in range(0, len(p), 5) if math.hypot(p[i] - x, p[i + 1] - y) > r for n in p[i:i + 5]]
                    tolti += (len(p) - len(resta)) // 5
                    segno["p"] = resta
                dati["terra"] = [segno for segno in dati.get("terra", []) if segno["p"]]
                print(f"{paese} {v['senzaVernice']}: {tolti} segni a terra tolti")
                continue
            if "cartelli" in v:
                spostati = gia = 0
                for segno in dati.get("segnali", []):      # cinque numeri per segno: x, y, gradi, distanza dall'asse, altezza
                    p = segno["p"]
                    for i in range(0, len(p), 5):
                        if p[i:i + 2] == v["cartelli"]:
                            p[i:i + 2] = v["a"]
                            spostati += 1
                        elif p[i:i + 2] == v["a"]:
                            gia += 1
                print(f"{paese} cartelli {v['cartelli']} -> {v['a']}: {spostati} spostati" + (f", {gia} già a posto" if gia else "") + ("" if spostati or gia else "  ATTENZIONE: cartello non trovato"))
                continue
            fatti = gia = 0
            for via in dati["ways"]:
                p = via["points"]
                for i in range(0, len(p), 2):
                    if p[i:i + 2] == v["da"]:
                        p[i:i + 2] = v["a"]
                        fatti += 1
                    elif p[i:i + 2] == v["a"]:
                        gia += 1
            print(f"{paese} {v['da']} -> {v['a']}: {fatti} spostati" + (f", {gia} già a posto" if gia else "") + ("" if fatti or gia else "  ATTENZIONE: punto non trovato"))
        nuovo = json.dumps(dati, ensure_ascii=False, separators=(",", ":"))
        with open(file, "w", encoding="utf-8") as f:
            f.write(nuovo + ("\n" if testo.endswith("\n") else ""))


if __name__ == "__main__":
    main()
