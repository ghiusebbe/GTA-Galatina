#!/usr/bin/env python3
"""
Applica a towns/<paese>.json le correzioni di Tools/sorgenti/chiese.json (tipo, nome, altezza, sagoma, verso della facciata).
Si può rilanciare quante volte si vuole; va rilanciato dopo osm_to_salento.py e altezze_dbt.py.

Uso:  python3 Tools/correggi_chiese.py
"""
import json
import os

QUI = os.path.dirname(os.path.abspath(__file__))
PAESI = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "towns")


def dentro(p, v):
    ok = False
    for ax, ay, bx, by in zip(v[::2], v[1::2], v[2::2], v[3::2]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax:
            ok = not ok
    return ok


def main():
    voci = json.load(open(os.path.join(QUI, "sorgenti", "chiese.json"), encoding="utf-8"))["chiese"]
    for paese in sorted({v["paese"] for v in voci}):
        f = os.path.join(PAESI, paese + ".json")
        testo = open(f, encoding="utf-8", newline="").read()
        d = json.loads(testo)
        compatto = json.dumps(d, ensure_ascii=False, separators=(",", ":")) == testo.strip()
        for v in (v for v in voci if v["paese"] == paese):
            trovati = [b for b in d["buildings"] if dentro(v["in"], b["points"]) and b["name"] in (v["nome"], v.get("nuovo_nome", v["nome"]))]
            # sagome sovrapposte: prima la chiesa, poi la più grande
            trovati.sort(key=lambda b: (b["kind"] not in ("church", "chapel", "basilica", "cathedral"), -len(b["points"])))
            if v.get("nuova") and not any(b["kind"] == v["tipo"] for b in trovati):
                trovati = [{"levels": 0, "height": 0, "kind": v["tipo"], "name": v["nome"], "points": v["punti"]}]
                d["buildings"] += trovati
            if not trovati:
                raise SystemExit(f"{paese}: nessun edificio '{v['nome']}' in {v['in']}")
            b = trovati[0]
            for campo, chiave in (("tipo", "kind"), ("nuovo_nome", "name"), ("altezza", "height"), ("punti", "points"), ("facciata", "facciata")):
                if campo in v:
                    b[chiave] = v[campo]
            print(f"{paese:18s}{v['nome'] or '(senza nome)':45s}{v.get('perche', '')}")
        if not compatto:
            raise SystemExit(f"{f}: formato inatteso, non lo riscrivo")
        fine = testo[len(testo.rstrip()):]
        open(f, "w", encoding="utf-8", newline="").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + fine)


if __name__ == "__main__":
    main()
