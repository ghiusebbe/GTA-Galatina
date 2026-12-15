"""Trova nelle battute di Salento Stories i candidati alla revisione (skill salento-dialoghi).

    python3 Tools/controlla_dialoghi.py              # tutte le missioni
    python3 Tools/controlla_dialoghi.py c2_          # solo le missioni il cui id comincia per c2_

Non ci sono errori: sono tutti AVVISI, cioè battute da rileggere a occhio. Molte andranno bene così.
I numeri tra parentesi quadre rimandano ai difetti elencati nella skill.
"""
import glob, json, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDIR = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "missions")

MAX_PAROLE = 26          # oltre, è lunga per un sottotitolo
MAX_BATTUTE_SCENA = 12   # oltre, la scena è da spezzare con un'azione
# voci che parlano a frasi di tre parole per carattere: i frammenti lì sono voluti
VOCI_SECCHE = ("Mesciu Ninu", "Nonna Tetta", "Zio Cosimo", "Don Totò")
# chiamare qualcuno per nome non è uno stampo
VOCATIVI = ("uccio", "ziu", "zio", "gino", "nonna", "vagnone", "ninetta", "padre", "mesciu ninu", "don totò", "turinese")
# attacchi tipici della codina staccata dopo il punto («X. Con Y.» / «X. Come Z.»)
CODA = r"(con|cu|come|comu|senza|e|puru|pure|anche|tipo|in|a|de|di|te|pe'|per)\b"


def voce(speaker):
    return re.sub(r"\s*\(.*?\)\s*$", "", speaker).strip()


def frasi(testo):
    t = testo.replace("...", "…")
    return [f.strip() for f in re.split(r"(?<=[.!?…])\s+", t) if re.search(r"\w", f)]


def parole(f):
    return re.findall(r"[\w'’]+", f)


def main():
    filtro = next((a for a in sys.argv[1:] if not a.startswith("-")), "")
    avvisi = []
    attacchi = defaultdict(set)   # (voce, prima frase breve) -> missioni dove apre una battuta
    n_battute = 0
    for f in sorted(glob.glob(os.path.join(MDIR, "*.json"))):
        m = json.load(open(f, encoding="utf-8"))
        mid = m["id"]
        if not mid.startswith(filtro):
            continue
        scena = 0
        for s in m.get("steps", []):
            if s.get("type") != "dialogue":
                continue
            scena += 1
            righe = s.get("lines") or []
            dove = f"{mid} scena {scena}"
            if len(righe) > MAX_BATTUTE_SCENA:
                avvisi.append((dove, "", f"scena di {len(righe)} battute: si può spezzare con un'azione?"))
            code = defaultdict(list)
            prec = None
            for ln in righe:
                n_battute += 1
                v, testo = voce(ln["speaker"]), ln["text"]
                fr = frasi(testo)
                np_ = len(parole(testo))
                if np_ > MAX_PAROLE:
                    avvisi.append((dove, v, f"{np_} parole, lunga per un sottotitolo: «{testo}»"))
                # [3] frammenti in fila
                corte = [len(parole(x)) <= 3 and x[-1] in ".…" for x in fr]   # domande e urla sono parlato
                fila = max((sum(1 for _ in g) for g in _gruppi(corte)), default=0)
                if fila >= 3 and v not in VOCI_SECCHE:
                    avvisi.append((dove, v, f"[3] {fila} frammenti in fila: «{testo}»"))
                # [4] coda a effetto
                if len(fr) >= 2 and len(parole(fr[-1])) <= 4 and len(parole(fr[-2])) >= 4 \
                        and re.match(CODA, fr[-1], re.I):
                    code[v].append(testo)
                # [6] eco: riprende quasi tutte le parole piene della battuta prima
                if prec and prec[0] != v:
                    a = {w.lower() for w in parole(prec[1]) if len(w) > 4}
                    b = {w.lower() for w in parole(fr[0]) if len(w) > 4} if fr else set()
                    if len(b) >= 2 and len(a & b) >= max(2, len(b) - 1) and not fr[0].endswith("?"):
                        avvisi.append((dove, v, f"[6] eco della battuta prima: «{fr[0]}»"))
                # [7] stesso attacco in più missioni
                if len(fr) >= 2 and len(parole(fr[0])) <= 2 and fr[0].endswith(".") \
                        and fr[0].lower().rstrip(".") not in VOCATIVI:
                    attacchi[(v, fr[0].lower())].add(mid)
                # italiano mancante
                if not ln.get("it") and re.search(r"\b(lu|nu|cu|ca|ete|suntu|iu|tie)\b", testo, re.I) \
                        and not re.search(r"\b(il|che|sono|non|con|di|per|un|una)\b", testo, re.I):
                    avvisi.append((dove, v, f"sembra dialetto ma manca il campo it: «{testo}»"))
                prec = (v, testo)
            for v, tt in code.items():
                if len(tt) >= 2:
                    avvisi.append((dove, v, f"[4] {len(tt)} code a effetto nella stessa scena: "
                                   + " | ".join(f"«{t}»" for t in tt)))
    for (v, att), mm in sorted(attacchi.items()):
        if len(mm) >= 2:
            avvisi.append((", ".join(sorted(mm)), v, f"[7] apre con «{att}» in {len(mm)} missioni: è un tormentone o uno stampo?"))

    for dove, v, msg in avvisi:
        print(f"AVVISO {dove}{' — ' + v if v else ''}: {msg}")
    print(f"\ndialoghi: {n_battute} battute, {len(avvisi)} da rileggere")


def _gruppi(bools):
    g = []
    for b in bools:
        if b:
            g.append(b)
        elif g:
            yield g
            g = []
    if g:
        yield g


if __name__ == "__main__":
    main()
