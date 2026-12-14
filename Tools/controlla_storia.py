"""Mette in fila la storia di GTA-Galatina per le prove della skill salento-storia.

    python3 Tools/controlla_storia.py            # storia principale (missioni c*)
    python3 Tools/controlla_storia.py s_         # le secondarie

Stampa, per ogni missione in ordine: da cosa dipende, quanti personaggi mette in scena, quanti scontri,
con che arma, e come finisce. Serve a fare a mano la prova del «ma / quindi» e a vedere dove il gioco
dice una cosa diversa dalla storia. Gli AVVISI sono cose da guardare, non errori.
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDIR = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "missions")

MAX_NPC = 8          # l'utente vuole pochi personaggi in scena
MAX_AZIONE = 2       # obiettivi d'azione di fila senza un dialogo (regola di salento-missioni)
AZIONE = ("killAll", "chase", "escape", "protect")
ARMI_DA_FUOCO = range(340, 360)   # id San Andreas: pistole, fucili, mitragliette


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
        # la scala delle armi (salento-storia, prova 6): nel capitolo 1 solo risse;
        # lupara e mitraglietta solo dal borsone di c2_04 in poi
        cap = m.get('chapter', 0)
        pesanti = [a for a in armi if a in (350, 352)]
        if any(a in ARMI_DA_FUOCO for a in armi) and (cap == 1 or (cap == 2 and pesanti and m['id'] != 'c2_04_la_ronda')):
            avvisi.append(f"{m['id']}: arma {armi} fuori dalla scala delle armi (salento-storia, prova 6)")
    print()
    for a in avvisi:
        print("AVVISO", a)
    print(f"\nstoria: {tot_ostili} ostili in tutto, {len(avvisi)} cose da guardare")


if __name__ == "__main__":
    main()
