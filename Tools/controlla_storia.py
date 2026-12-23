"""Mette in fila la storia di Salento Stories per le prove della skill salento-storia.

    python3 Tools/controlla_storia.py            # storia principale (missioni c*)
    python3 Tools/controlla_storia.py s_         # le secondarie

Stampa, per ogni missione in ordine: da cosa dipende, quanti personaggi mette in scena, quanti scontri,
con che arma, e come finisce. Serve a fare a mano la prova del «ma / quindi» e a vedere dove il gioco
dice una cosa diversa dalla storia. Controlla anche i vicoli ciechi di salento-missioni che si vedono
dai dati (timer mai spento, nemici armati senza arma data, tag tolto e poi atteso). Gli AVVISI sono cose
da guardare, non errori.
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDIR = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "missions")

MAX_NPC = 8          # l'utente vuole pochi personaggi in scena
MAX_AZIONE = 2       # obiettivi d'azione di fila senza un dialogo (regola di salento-missioni)
AZIONE = ("killAll", "chase", "escape", "protect")
ARMI_DA_FUOCO = range(340, 360)   # id San Andreas: pistole, fucili, mitragliette


ATTESA = ("goto", "deliver", "enterVehicle", "killAll", "escape", "protect", "chase", "bet")


PRIME_ARMI = {"c1_03_gli_ulivi", "c1_04_cavallo_de_ritornu"}   # dove Uccio prende il fucile del nonno e la pistola


def vicoli_ciechi(m):
    """I vicoli ciechi di salento-missioni che si vedono dai dati: la missione si può finire?"""
    out, st = [], m.get("steps", [])
    timer = dato = False
    tolti, ped = set(), {}
    for i, s in enumerate(st):
        t, tag = s["type"], s.get("tag")
        if t == "timer":
            timer = True
        elif t == "clearTimer":
            timer = False
        elif t == "giveWeapon":
            dato = True
        elif t in ("spawnPeds", "spawnVehicle"):
            tolti.discard(tag)
            if t == "spawnPeds":
                ped[tag] = s
        elif t == "despawn":
            tolti.add(tag)
        if t in ATTESA and tag in tolti:
            out.append(f"passo {i}: {t} aspetta «{tag}», che un despawn ha già tolto")
        if t in ("killAll", "protect") and not dato and ped.get(tag, {}).get("weapon", -1) > 0:
            out.append(f"passo {i}: nemici armati ({ped[tag]['weapon']}) e nessun giveWeapon prima")
    if timer:
        out.append("un timer resta acceso fino alla fine: manca clearTimer")
    if m.get("repeatable") and any(s["type"] == "giveWeapon" for s in st):
        out.append("missione ripetibile che regala un'arma")
    if (m.get("chapter", 9) == 1 and m.get("id") not in PRIME_ARMI) or (not m.get("chapter") and set(m.get("requires") or []) <= {"c1_01_lu_ritornu", "c1_02_pasticciotti"}):
        for s in st:
            if s["type"] == "spawnPeds" and s.get("weapon", -1) in ARMI_DA_FUOCO and s.get("behaviour") == "hostile" \
                    and any(x["type"] == "killAll" and x.get("tag") == s["tag"] for x in st):
                out.append(f"scontro a fuoco con «{s['tag']}» giocabile dal capitolo 1: fuori dalla scala delle armi")
    return out


def main():
    filtro = next((a for a in sys.argv[1:] if not a.startswith("-")), "c")
    avvisi = []
    tot_ostili = 0
    for f in sorted(glob.glob(os.path.join(MDIR, filtro + "*.json"))):
        m = json.load(open(f, encoding="utf-8"))
        st = m.get("steps", [])
        npc = sum(s.get("count", 1) for s in st if s["type"] == "spawnPeds")
        ostili = sum(s.get("count", 1) for s in st if s["type"] == "spawnPeds" and s.get("behaviour") == "hostile")
        tot_ostili += ostili
        armi = [s.get("weapon") for s in st if s["type"] == "giveWeapon"]
        scontri = [s.get("text", "") for s in st if s["type"] in ("killAll", "chase")]
        fila = mx = 0
        for s in st:
            if s["type"] in AZIONE:
                fila += 1
                mx = max(mx, fila)
            elif s["type"] == "dialogue":
                fila = 0
        print(f"\n{m['id']} — {m.get('title', '')}")
        print(f"  dopo: {', '.join(m.get('requires') or []) or '(inizio)'}")
        print(f"  in scena: {npc} personaggi, {ostili} ostili" + (f", arma data: {armi}" if armi else ""))
        for t in scontri:
            print(f"  scontro: {t}")
        if m.get("outro"):
            print(f"  finisce: {m['outro']}")
        if npc > MAX_NPC:
            avvisi.append(f"{m['id']}: {npc} personaggi in scena (più di {MAX_NPC})")
        if mx > MAX_AZIONE:
            avvisi.append(f"{m['id']}: {mx} obiettivi d'azione di fila senza un dialogo")
        # la scala delle armi (salento-storia, prova 6): nel capitolo 1 risse, poi il fucile del nonno (c1_03)
        # e la pistola di Don Mimmo (c1_04); doppietta e mitraglietta solo dal capitolo 3 in poi
        cap = m.get('chapter', 0)
        pesanti = [a for a in armi if a in (350, 352)]
        if any(a in ARMI_DA_FUOCO for a in armi) and ((cap == 1 and m['id'] not in PRIME_ARMI) or (cap == 2 and pesanti)):
            avvisi.append(f"{m['id']}: arma {armi} fuori dalla scala delle armi (salento-storia, prova 6)")
        avvisi += [f"{m['id']}: {v}" for v in vicoli_ciechi(m)]
    print()
    for a in avvisi:
        print("AVVISO", a)
    print(f"\nstoria: {tot_ostili} ostili in tutto, {len(avvisi)} cose da guardare")


if __name__ == "__main__":
    main()
