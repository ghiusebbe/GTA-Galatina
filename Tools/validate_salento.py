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
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento")
RES_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources")
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
STEP_TYPES = {"dialogue", "goto", "deliver", "spawnVehicle", "enterVehicle", "spawnPeds", "killAll", "protect",
              "escape", "wait", "timer", "clearTimer", "setHour", "giveWeapon", "despawn", "attack", "message", "bet", "heal", "chase", "playAs"}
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
        # nei paesi di mare vale la costa vera della maschera: il centro può stare sul porto (Leuca)
        if not t.get("coastal") and not point_in_poly(coast, t["lon"], t["lat"]):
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
        # chi è il giocatore: Uccio, finché un passo "playAs" (o il campo playAs della missione) non lo cambia
        nomi_giocabili = {0: "Uccio", 7: "Gino"}
        giocatore = nomi_giocabili.get(m.get("playAs", 0), "Uccio")
        for i, s in enumerate(m.get("steps", [])):
            at = f"{where} passo {i + 1} ({s.get('type')})"
            t = s.get("type")
            if t == "playAs":
                if s.get("model", 0) not in nomi_giocabili:
                    errors.append(f"{at}: model {s.get('model')} non è un personaggio giocabile (0 = Uccio, 7 = Gino)")
                giocatore = nomi_giocabili.get(s.get("model", 0), "Uccio")
            if t not in STEP_TYPES:
                errors.append(f"{at}: tipo sconosciuto")
            if s.get("poi") and s["poi"] not in pois and s["poi"] not in towns:
                errors.append(f"{at}: poi '{s['poi']}' inesistente")
            if t in ("goto", "deliver", "spawnVehicle", "spawnPeds") and not s.get("poi"):
                warnings.append(f"{at}: nessun 'poi' (verrà usata la posizione del giocatore)")
            if t in ("spawnVehicle", "spawnPeds", "chase") and s.get("tag"):
                tags.add(s["tag"])
            if t in ("enterVehicle", "killAll", "escape", "despawn", "attack") and s.get("tag") not in tags:
                errors.append(f"{at}: tag '{s.get('tag')}' usato prima di essere creato")
            if s.get("vehicleTag") and s["vehicleTag"] not in tags:
                errors.append(f"{at}: vehicleTag '{s['vehicleTag']}' usato prima di essere creato")
            if t == "dialogue" and not s.get("lines"):
                errors.append(f"{at}: dialogo vuoto")
            cast = {c.get("name"): c.get("tag") for c in m.get("cast", [])}
            for ln in s.get("lines", []):
                sp = ln.get("speaker")
                if sp != giocatore and sp in cast and cast[sp] not in tags:
                    warnings.append(f"{at}: '{sp}' parla prima che il tag '{cast[sp]}' esista (niente scena su di lui)")
                for a in ln.get("actions", []):
                    for k in ("who", "target"):
                        v = a.get(k)
                        if v and v not in (giocatore, "player") and v not in tags:
                            errors.append(f"{at}: azione '{a.get('act')}' con {k} '{v}' prima che il tag esista")
                    if a.get("poi") and a["poi"] not in pois and a["poi"] not in towns:
                        errors.append(f"{at}: azione con poi '{a['poi']}' inesistente")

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

    # --- veicoli.json
    veh_path = os.path.join(ROOT, "veicoli.json")
    veh_count = 0
    if os.path.exists(veh_path):
        try:
            vdata = json.load(open(veh_path, encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"veicoli.json: JSON non valido ({e})")
            vdata = {}
        class_ids = set()
        for c in vdata.get("classi", []):
            cid = c.get("id")
            if not cid:
                errors.append("veicoli.json: classe senza 'id'")
                continue
            if cid in class_ids:
                errors.append(f"veicoli.json: classe duplicata '{cid}'")
            class_ids.add(cid)
            for field in ("mass", "torque", "maxSpeed", "steer", "wheelRadius"):
                if c.get(field, 0) <= 0:
                    errors.append(f"veicoli.json: classe '{cid}' ha '{field}' non positivo")
        seen_v = set()
        for v in vdata.get("veicoli", []):
            vm = v.get("model")
            if vm in seen_v:
                errors.append(f"veicoli.json: model {vm} duplicato")
            seen_v.add(vm)
            if v.get("classe") and class_ids and v["classe"] not in class_ids:
                errors.append(f"veicoli.json: model {vm} usa classe inesistente '{v['classe']}'")
        veh_count = len(seen_v)

    # --- personaggi.json
    char_path = os.path.join(ROOT, "personaggi.json")
    char_count = 0
    if os.path.exists(char_path):
        try:
            cdata = json.load(open(char_path, encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"personaggi.json: JSON non valido ({e})")
            cdata = {}

        def resource_exists(res_path):
            if not res_path:
                return False
            base = os.path.join(RES_ROOT, *res_path.split("/"))
            return any(os.path.exists(base + ext) for ext in (".fbx", ".glb", ".prefab", ".asset"))

        arch_ids = set()
        for a in cdata.get("archetipi", []):
            aid = a.get("id")
            if not aid:
                errors.append("personaggi.json: archetipo senza 'id'")
                continue
            if aid in arch_ids:
                errors.append(f"personaggi.json: archetipo duplicato '{aid}'")
            arch_ids.add(aid)
            if a.get("scalaMin", 1) > a.get("scalaMax", 1):
                errors.append(f"personaggi.json: archetipo '{aid}' ha scalaMin > scalaMax")
            if a.get("velocitaMin", 1) > a.get("velocitaMax", 1):
                errors.append(f"personaggi.json: archetipo '{aid}' ha velocitaMin > velocitaMax")
            for k in ("tinteVestiti", "tintePelle"):
                for hx in a.get(k, []):
                    if not HEX_RE.match(hx):
                        errors.append(f"personaggi.json: archetipo '{aid}' ha colore non valido '{hx}'")
            if a.get("risorse") and not any(resource_exists(r) for r in a["risorse"]):
                warnings.append(f"personaggi.json: archetipo '{aid}' non ha ancora risorse presenti su disco")

        for o in cdata.get("outfitsGiocatore", []):
            res = o.get("risorsa") or f"Salento/Personaggi/{o.get('id', '')}"
            if not resource_exists(res):
                errors.append(f"personaggi.json: outfit giocatore '{o.get('id')}' punta a risorsa mancante '{res}'")

        seen_c = set()
        for c in cdata.get("personaggi", []):
            cm = c.get("model")
            if cm in seen_c:
                errors.append(f"personaggi.json: model {cm} duplicato")
            seen_c.add(cm)
            for k in ("tintaVestiti", "tintaPelle"):
                if c.get(k) and not HEX_RE.match(c[k]):
                    errors.append(f"personaggi.json: model {cm} ha colore non valido '{c[k]}'")
            if not resource_exists(c.get("risorsa")) and not resource_exists(c.get("fallbackRisorsa")):
                arch = next((x for x in cdata.get("archetipi", []) if x.get("id") == c.get("archetipo")), None)
                if not arch or not any(resource_exists(r) for r in arch.get("risorse", [])):
                    warnings.append(f"personaggi.json: model {cm} ({c.get('id')}) senza risorsa o fallback presente su disco")
        char_count = len(seen_c)

    # --- audio.json
    audio_path = os.path.join(ROOT, "audio.json")
    if os.path.exists(audio_path):
        try:
            adata = json.load(open(audio_path, encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"audio.json: JSON non valido ({e})")
            adata = {}
        for k, v in adata.get("volumi", {}).items():
            if not isinstance(v, (int, float)) or v < 0 or v > 1.5:
                errors.append(f"audio.json: volume '{k}' fuori range ({v})")

    # --- frasi_salento.json
    chatter_path = os.path.join(ROOT, "frasi_salento.json")
    if os.path.exists(chatter_path):
        try:
            fdata = json.load(open(chatter_path, encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"frasi_salento.json: JSON non valido ({e})")
            fdata = {}
        for cat in ("chiacchiere", "panico", "autoVicina"):
            if not fdata.get(cat):
                errors.append(f"frasi_salento.json: categoria '{cat}' vuota o mancante")

    for w in warnings:
        print("ATTENZIONE:", w)
    for e in errors:
        print("ERRORE:", e)
    print(f"\n{len(towns)} città, {len(pois)} luoghi, {len(world['roads'])} strade, {len(missions)} missioni, "
          f"{veh_count} veicoli, {char_count} personaggi — {len(errors)} errori, {len(warnings)} avvisi")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
