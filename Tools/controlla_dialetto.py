"""Controlla il dialetto delle battute di Salento Stories con le regole della skill salento-dialetto.

    python3 Tools/controlla_dialetto.py            # missioni, telefono e frasi dei passanti
    python3 Tools/controlla_dialetto.py -a         # mostra anche gli avvisi (parole in -o, forme dubbie)

ERRORE = forma già corretta dall'utente che non deve tornare; AVVISO = da guardare a occhio.
La zona di ogni personaggio viene da VOCE in Tools/genera_copione.py (Galatina, Lecce, Gallipoli...).
Esce con 1 se trova errori.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Tools"))
from genera_copione import VOCE  # noqa: E402

MDIR = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "missions")
FRASI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "frasi_salento.json")
BRISCOLA = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "briscola.json")
PATRUNU = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "patrunu.json")
CAVALLO = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "cavallo_di_ritorno.json")
TASSISTA = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "tassista.json")
PARCHEGGI = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "parcheggi.json")
TELEFONO = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "telefono.json")

# (regex, messaggio): valgono per tutto il dialetto
ERRORI = [
    (r"ddh(?!r)", "scrivi sempre ddhr (ddh e ddhr sono lo stesso suono)"),
    (r"\bsunu\b", "sunu → suntu"),
    (r"\bparl(are|a|anu|amu|ati|i|u)\b", "parlare → cuntare"),
    (r"\bcurr(i|e|ere|ire)\b", "correre → fuscire (Fusci!)"),
    (r"\bscapp\w*", "scappare → fuscire (Fusci! / Fuscìti!)"),
    (r"\bsennò\b", "sennò → ci nu / casenò / auramente"),
    (r"\bpicciotti\b", "picciotti è siciliano → carusi / vagnuni"),
    (r"\bcaud[ui]\b", "caldo → cautu"),
    (r"\baspett", "aspettare → spettare"),
    (r"\bsoldi\b", "soldi → sordi"),
    (r"\bpesce\b", "pesce → pisce"),
    (r"\bogg[ie]\b", "oggi → osci (Lecce osçe)"),
    (r"\bfavore\b", "favore → piacìre"),
    (r"\bvomit", "vomitare → fummacare"),
    (r"\bn'atra fiata\b", "n'atra fiata → n'addhra fiata"),
    (r"\bspota\b", "spota → svota"),
    (r"\b(prescia|premura)\b", "fretta = pressa (tegnu pressa)"),
    (r"\bna botta\b", "na botta → nu corpu"),
    (r"\bmarsalura\b", "marsalura bocciata dall'utente"),
    (r"\baddhru (vai|va|sta|stai|scià|sciamu|ete|è)\b", "dove = addù (addhru è \"altro\")"),
    (r"\bbriscola\b|\bse scoca\b", "se scioca a briscula"),
    (r"\bmezzogiorn[ou]\b", "mezzogiorno → menzadia"),
    (r"(?<!Via )(?<!Piazza )(?<!Chiesa de )(?<!Cappella de )\bSan [A-ZÀ-Ú]", "santi in dialetto: Santu + nome (nei nomi ufficiali di vie e piazze resta San)"),
    (r"\b(lu|la) (patre|ziu|maritu|fratu|frate|mamma|mujere|mugghiere) (tou|toa|meu|mia|sou|soa)\b",
     "parenti: possessivo attaccato (sìrama, zìuta, marìtusa, màmmata...)"),
    (r"\bme sire\b|\btàtuta\b|\bmàtrita\b", "padre/madre: sìrama/sìrata/sìrasa, màtrima/màmmata/màmmasa"),
    (r"\bmieru\b(?=.*\b(dole|male)\b)", "mieru è il vino, non il male"),
]
# solo per chi parla galatinese (e paesi vicini)
ERR_GALATINA = [
    (r"\bcchiù(?!i)\b", "a Galatina cchiùi"),
    (r"\bnisciunu\b", "a Galatina nessuno = ciuvieddhri"),
    (r"\bièu\b", "a Galatina iu (ièu è leccese)"),
    (r"\bvattinne\b", "vattene a Galatina = vabbande"),
    (r"\baieri\b", "ieri a Galatina = ieri"),
    (r"\bten(imu|iti)\b", "a Galatina tanimu / taniti"),
    (r"\bGallipoli\b", "nelle battute Caddhripuli"),
    (r"\bde qua\b", "qui a Galatina = quai"),
]
ERR_LECCE = [(r"\bciuvieddhri\b", "a Lecce nessuno = nisciunu")]
ERR_GALLIPOLI = [(r"\bciuvieddhri\b", "a Gallipoli nessuno = ciujeddhri")]
AVVISI_GALATINA = [(r"(?<!me)gghi(?!u curnutu)", "a Galatina di solito j (pija, fiju, oju), gghi è leccese")]

# parole in -o ammesse nel dialetto
OK_O = {"no", "mo", "mo'", "nò", "lo", "do", "cchiù", "ciao", "euro", "radio", "foto", "moto", "bravo",
        "bello", "auto", "ok", "boh", "metro", "stereo", "video", "zero", "turbo", "eco", "ufo", "piano"}


def zona(speaker):
    base = re.sub(r"\s*\(.*\)$", "", speaker or "").strip()
    v = VOCE.get(base)
    z = (v[0] if v else "").lower()
    if base == "Uccio":
        return "galatina"
    if z.startswith("italiano"):
        return "italiano"
    for k in ("lecce", "gallipoli", "copertino", "galatina"):
        if k in z:
            return k
    return "galatina" if not z else "altro"


def senza_citazioni(t):
    return re.sub(r"«[^»]*»|\"[^\"]*\"|'[^']*'|\{\w+\}", " ", t)      # {io}, {chi}: i nomi che ci mette il telefono


def controlla(testo, zn, avvisi):
    out = []
    t = senza_citazioni(testo)
    regole = list(ERRORI)
    if zn == "galatina":
        regole += ERR_GALATINA
    elif zn == "lecce":
        regole += ERR_LECCE
    elif zn == "gallipoli":
        regole += ERR_GALLIPOLI
    for rx, msg in regole:
        if re.search(rx, t, re.I if not rx.startswith(r"\bSan") else 0):
            out.append(("ERRORE", msg))
    if avvisi:
        if zn == "galatina":
            for rx, msg in AVVISI_GALATINA:
                if re.search(rx, t, re.I):
                    out.append(("avviso", msg))
        parole = re.findall(r"\b([a-zàèéìòù']+o)\b", t)  # minuscole: i nomi propri restano fuori
        dubbie = [p for p in parole if p.lower() not in OK_O]
        if dubbie:
            out.append(("avviso", "parole in -o (italianismi?): " + ", ".join(sorted(set(dubbie)))))
    return out


def main():
    avvisi = "-a" in sys.argv
    n_err = n_avv = 0

    def stampa(dove, chi, testo, problemi):
        nonlocal n_err, n_avv
        for liv, msg in problemi:
            if liv == "ERRORE":
                n_err += 1
            else:
                n_avv += 1
            print(f"{liv:7} {dove} [{chi}] {msg}\n        «{testo}»")

    def battute(di, righe, loro=None):           # loro: di che paese è chi parla, quando non ha un nome
        for n, ln in enumerate(righe, 1):
            testo, it, chi = ln.get("text", ""), ln.get("it"), ln.get("speaker", "")
            if not it or it.strip() == testo.strip():
                continue  # battuta in italiano
            zn = zona("Uccio") if chi == "{io}" else loro or zona(chi)
            dove = f"{di}#{n}"
            if zn == "italiano":
                stampa(dove, chi, testo, [("ERRORE", "questo personaggio parla sempre italiano (carabinieri, Ninetta...)")])
                continue
            stampa(dove, chi, testo, controlla(testo, zn, avvisi))

    for f in sorted(glob.glob(os.path.join(MDIR, "*.json"))):
        m = json.load(open(f, encoding="utf-8"))
        battute(m["id"], [ln for step in m.get("steps", []) for ln in step.get("lines", []) or []])

    if os.path.exists(TELEFONO):
        d = json.load(open(TELEFONO, encoding="utf-8"))
        for c in d["contatti"]:
            battute("telefono:" + c["id"], [ln for r in c["risposte"] for ln in r["righe"]])
        for f in d["facce"]:        # come la nonna chiama chi ti cerca
            if f.get("dice"):
                stampa("telefono:facce", "Nonna Tetta", f["dice"], controlla(f["dice"], "galatina", avvisi))

    if os.path.exists(CAVALLO):
        d = json.load(open(CAVALLO, encoding="utf-8"))
        for p in d["padroni"]:      # i padroni delle auto rubate: Galatina e dintorni, o italiano
            battute("cavallo_di_ritorno:" + p["id"], p["telefono"] + p["incontro"] + p.get("dopo", []))
        for s in d["satellite"]:
            battute("cavallo_di_ritorno:satellite", s["righe"])

    if os.path.exists(TASSISTA):
        d = json.load(open(TASSISTA, encoding="utf-8"))
        for c in d["clienti"]:      # chi parla dialetto qui è di Lecce
            for quando, righe in c.items():
                if isinstance(righe, list) and righe and isinstance(righe[0], dict):
                    battute(f"tassista:{c['id']}:{quando}", righe, "lecce")
        for quando in ("prima", "ancora"):
            battute("tassista:" + quando, d["tassista"][quando], "lecce")

    if os.path.exists(PARCHEGGI):
        d = json.load(open(PARCHEGGI, encoding="utf-8"))
        for p in d["parcheggi"]:    # i parcheggiatori di prima sono di Gallipoli, quelli di chi gioca di Galatina
            for di, zn in (("padrone", "gallipoli"), ("mio", "galatina")):
                for quando, righe in p[di].items():
                    if not isinstance(righe, list) or not righe:
                        continue
                    nome = f"parcheggi:{p['id']}:{di}:{quando}"
                    if isinstance(righe[0], str):       # sopra la testa: solo testo
                        for i, testo in enumerate(righe, 1):
                            stampa(f"{nome}#{i}", p[di]["nome"], testo, controlla(testo.replace("{io}", ""), zn, avvisi))
                    elif "text" in righe[0]:
                        battute(nome, righe, zn)
        battute("parcheggi:vigile", d["vigile"]["prende"], "galatina")

    if os.path.exists(FRASI):
        d = json.load(open(FRASI, encoding="utf-8"))
        for cat, lst in d.items():
            if isinstance(lst, list):
                for i, testo in enumerate(lst, 1):
                    # i passanti non hanno un paese: valgono le regole di Galatina, la base del gioco
                    stampa(f"frasi_salento:{cat}#{i}", "passante", testo, controlla(testo, "galatina", avvisi))

    if os.path.exists(BRISCOLA):
        d = json.load(open(BRISCOLA, encoding="utf-8"))
        for f in d["frasi"]:        # chi gioca al tavolo del bar: tutti di Galatina
            if f["it"] != f["text"]:
                stampa("briscola:" + f["quando"], f["chi"], f["text"], controlla(f["text"], "galatina", avvisi))

    if os.path.exists(PATRUNU):
        d = json.load(open(PATRUNU, encoding="utf-8"))
        for f in d["frasi"]:        # la compagnia delle puteche: Galatina e dintorni; fra graffe ci vanno nomi e punti
            if f["it"] != f["text"]:
                testo = re.sub(r"\{\w+\}", "", f["text"])
                stampa("patrunu:" + f["quando"], f["chi"] or "tutti", f["text"], controlla(testo, "galatina", avvisi))

    print(f"\ndialetto: {n_err} errori, {n_avv} avvisi" + ("" if avvisi else " (con -a anche gli avvisi)"))
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
