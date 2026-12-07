#!/usr/bin/env python3
"""
Controlla i dati del Salento senza aprire Unity:
  - world.json: città, strade e luoghi (POI) coerenti, città dentro la costa
  - missioni: luoghi esistenti, prerequisiti esistenti, tipi di passo validi, tag usati prima di essere creati

Uso:  python3 Tools/validate_salento.py
"""
import json
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento")
STEP_TYPES = {"dialogue", "goto", "deliver", "spawnVehicle", "enterVehicle", "spawnPeds", "killAll", "protect",
              "escape", "wait", "timer", "clearTimer", "setHour", "giveWeapon", "despawn", "message", "bet", "heal"}
LANDMARKS = {"", None, "insegna", "negozio", "piazza", "chiesa", "basilica", "cappella", "guglia", "castello", "faro", "stazione",
             "pasticceria", "bar", "palazzo", "casa", "mercato", "frantoio", "fornace", "masseria", "porto",
             "cava", "pineta", "quercia", "giardino", "porta"}

errors, warnings = [], []


def point_in_poly(poly, x, y):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def main():
    world = json.load(open(os.path.join(ROOT, "world.json"), encoding="utf-8"))
    shops_path = os.path.join(ROOT, "negozi.json")
    if os.path.exists(shops_path):
        world["pois"] += json.load(open(shops_path, encoding="utf-8"))["pois"]
    towns = {t["id"]: t for t in world["towns"]}
    pois = {p["id"]: p for p in world["pois"]}
    coast = [(c["lon"], c["lat"]) for c in world["coastline"]]

    dup = set(towns) & set(pois)
    if dup:
        errors.append(f"id usati sia per città che per POI: {dup}")

    for t in world["towns"]:
        if not point_in_poly(coast, t["lon"], t["lat"]):
            errors.append(f"città '{t['id']}' fuori dalla costa")

    # città troppo vicine (alla scala della mappa gli abitati si sovrapporrebbero)
    scale = world.get("mapScale", 0.25)
    lat0 = world["origin"]["lat"]
    def meters(a, b):
        dx = (b["lon"] - a["lon"]) * 111320 * math.cos(math.radians(lat0))
        dy = (b["lat"] - a["lat"]) * 110574
        return math.hypot(dx, dy)
    tl = world["towns"]
    for i in range(len(tl)):
        for j in range(i + 1, len(tl)):
            d = meters(tl[i], tl[j]) * scale
            if d < tl[i]["radius"] + tl[j]["radius"]:
                warnings.append(f"'{tl[i]['id']}' e '{tl[j]['id']}' si sovrappongono ({d:.0f} m < {tl[i]['radius'] + tl[j]['radius']} m)")

    for p in world["pois"]:
        if p.get("town") and p["town"] not in towns:
            errors.append(f"POI '{p['id']}': città '{p['town']}' inesistente")
        if not p.get("town") and not (p.get("lat") and p.get("lon")):
            errors.append(f"POI '{p['id']}': servono 'town' oppure lat/lon")
        if p.get("landmark") not in LANDMARKS:
            warnings.append(f"POI '{p['id']}': landmark '{p.get('landmark')}' non gestito da LandmarkBuilder")

    for r in world["roads"]:
        for s in r["towns"]:
            if s not in towns and s not in pois:
                errors.append(f"strada '{r['id']}': tappa '{s}' inesistente")

    if world.get("startPoi") not in pois:
        errors.append(f"startPoi '{world.get('startPoi')}' inesistente")

    # --- missioni
    mdir = os.path.join(ROOT, "missions")
    missions = {}
    for fn in sorted(os.listdir(mdir)):
        if not fn.endswith(".json"):
            continue
        try:
            m = json.load(open(os.path.join(mdir, fn), encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{fn}: JSON non valido ({e})")
            continue
        missions[m.get("id") or fn[:-5]] = (fn, m)

    for mid, (fn, m) in missions.items():
        where = f"{fn}"
        if m.get("startPoi") not in pois and m.get("startPoi") not in towns:
            errors.append(f"{where}: startPoi '{m.get('startPoi')}' inesistente")
        for req in m.get("requires", []):
            if req not in missions:
                errors.append(f"{where}: prerequisito '{req}' inesistente")
        tags = set()
        for i, s in enumerate(m.get("steps", [])):
            at = f"{where} passo {i + 1} ({s.get('type')})"
            t = s.get("type")
            if t not in STEP_TYPES:
                errors.append(f"{at}: tipo sconosciuto")
            if s.get("poi") and s["poi"] not in pois and s["poi"] not in towns:
                errors.append(f"{at}: poi '{s['poi']}' inesistente")
            if t in ("goto", "deliver", "spawnVehicle", "spawnPeds") and not s.get("poi"):
                warnings.append(f"{at}: nessun 'poi' (verrà usata la posizione del giocatore)")
            if t in ("spawnVehicle", "spawnPeds") and s.get("tag"):
                tags.add(s["tag"])
            if t in ("enterVehicle", "killAll", "escape", "despawn") and s.get("tag") not in tags:
                errors.append(f"{at}: tag '{s.get('tag')}' usato prima di essere creato")
            if s.get("vehicleTag") and s["vehicleTag"] not in tags:
                errors.append(f"{at}: vehicleTag '{s['vehicleTag']}' usato prima di essere creato")
            if t == "dialogue" and not s.get("lines"):
                errors.append(f"{at}: dialogo vuoto")

    # ogni missione deve essere raggiungibile
    done, changed = set(), True
    while changed:
        changed = False
        for mid, (fn, m) in missions.items():
            if mid not in done and all(r in done for r in m.get("requires", [])):
                done.add(mid)
                changed = True
    for mid in set(missions) - done:
        errors.append(f"missione '{mid}' irraggiungibile (prerequisiti circolari?)")

    for w in warnings:
        print("ATTENZIONE:", w)
    for e in errors:
        print("ERRORE:", e)
    print(f"\n{len(towns)} città, {len(pois)} luoghi, {len(world['roads'])} strade, {len(missions)} missioni — "
          f"{len(errors)} errori, {len(warnings)} avvisi")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
