"""Rigenera Docs/Salento/COPIONE_DOPPIAGGIO.md dalle missioni.

Parte 1 e Parte 2 (battute delle missioni) vengono dai JSON in Resources/Salento/missions; la nota di recitazione
è, nell'ordine: il campo "nota" della battuta nel JSON, la nota già scritta nel copione per la stessa battuta,
la nota di base del personaggio (vedi VOCE qui sotto e Docs/Salento/VOCI.md).
Le Parti 3-6 (battute fuori missione) sono scritte a mano nel copione e vengono conservate così come sono.
La Parte 8 (attività e telefono) viene dai JSON delle attività, elencati in ATTIVITA qui sotto.

    python3 Tools/genera_copione.py
"""
import json, os, re, glob, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDIR = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "missions")
OUT = os.path.join(ROOT, "Docs", "Salento", "COPIONE_DOPPIAGGIO.md")

# personaggio -> (zona / lingua, nota di base)
VOCE = {
    "Uccio": ("Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta", "Spiritoso, autoironico; si ferma nei momenti veri"),
    "Zio Cosimo": ("Galatina", "Caldo, minimizza, svia sul cibo"),
    "Nonna Tetta": ("Galatina", "Lenta, ordini brevi, ricordi come risposte"),
    "Gino": ("Galatina", "Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar"),
    "Barista Gino": ("Galatina", "Forte, allegro"),
    "Mamma Nzina": ("Galatina", "La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto"),
    "Padre Vito": ("Italiano colto, cadenza salentina", "Ironia secca, prudente, mai predica"),
    "Ninetta": ("Italiano veloce (radio), qualche parola griko", "Rapida, pratica, impaziente"),
    "Mesciu Ninu": ("Gallipoli", "Poche parole, pause, umorismo asciutto e amaro"),
    "Ottavio Scrascia": ("Lecce", "Cortese, caldo; più è pericoloso più parla piano"),
    "Esattore": ("Lecce", "Falsa educazione, commenta i danni come il meteo"),
    "Esattore giovane": ("Lecce", "Annoiato, legge tutto dal telefono, parla troppo"),
    "La sposa": ("Italiano da influencer", "Sempre in diretta, eccitata anche dalle disgrazie"),
    "Il corriere": ("Gallipoli / Nardò", "Spaccone, sgasa e sfotte"),
    "Radio Norma": ("Italiano (speaker notturno)", "Voce impastata, battute da radio di notte"),
    "Lo sposo": ("Italiano", "Disperato, ignorato"),
    "Lu Scarpone": ("Lecce", "Sospettoso, parla poco e guarda molto; vigliacco quando resta solo"),
    "Uomo di Scrascia": ("Lecce", "Strafottente"),
    "Avv. Carrozzo": ("Lecce, registro alto", "Altezzoso, poi panico"),
    "Maresciallo Greco": ("Italiano (i carabinieri parlano sempre italiano)", "Calmo, stanco, onesto"),
    "Don Mimmo": ("Galatina", "Appassionato di motori, parla dei pezzi come di persone"),
    "Don Totò": ("Copertino (Arneo)", "Dignitoso, stanco, amaro"),
    "Radio Grecìa": ("Italiano (speaker)", "Tono da notiziario"),
    "La commissaria": ("Italiano (Roma, registro da prefettura)", "Asciutta, stanca, non si stupisce più di niente"),
    "Il Ragioniere": ("Italiano (Torino), sempre al telefono", "Gentilissimo, preciso; conta gli interessi come il meteo"),
    "Junior": ("Italiano con inglese da manager", "Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand"),
    "Uomo del Ragioniere": ("Italiano (Torino)", "Educato, senza fretta"),
    "Incappucciato": ("Lecce", "Poche parole"),
    "Ladro": ("Lecce", "Strafottente, poi spaventato"),
    "Piromane": ("Lecce", "Sbrigativo"),
    "Abusivo": ("Galatina", "Urla dall'alto"),
    "Contadino": ("Corigliano", "Arrabbiato, in ronda"),
    "Ferramenta": ("Galatina", "Si lamenta e paga"),
    "Giostraio": ("Galatina", "Spaccone, poi no"),
    "Parcheggiatore": ("Porto Cesareo (Arneo)", "Minaccia gentile"),
    "Lu Mutu": ("Lecce", "Non parla: dice solo «Bum»"),
    "Geometra": ("Italiano", "Pauroso"),
    "Il terzo": ("Italiano (Lecce bene)", "Arrogante"),
}
ZONA_SIDE = {"Pellegrina": "Copertino (Arneo)", "Za' Nunziata": "Tricase (Capo)", "Il figlio": "Corigliano (Grecìa)",
             "Mesciu Rocco": "Maglie", "Mesciu Tore": "Casarano (meridionale)", "Mesciu Carminu": "Casarano (meridionale)", "Damianu": "Casarano (meridionale)", "Capubanda": "Casarano (meridionale)", "Compare Rafele": "Tuglie", "Mesciu Chiccu": "Tuglie", "Cummare Ndata": "Tuglie", "Donna Cesira": "Tuglie", "Giuanni": "Tuglie", "Marilena": "Parabita", "Mesciu Ronzu": "Otranto (meridionale)", "Ladro dell'Apetta": "Otranto (meridionale)", "Ladro di Galatone": "Galatone", "Il collezionista": "Italiano (Lecce bene)",
             "Turista": "Italiano (Milano)", "Turista inglese": "Inglese (turista straniera)"}

CAPITOLI = {1: "Il ritorno (Galatina)", 2: "I capi (Galatina, le cave, la costa, Lecce)", 3: "Il tradimento (Lecce, la masseria)",
            4: "L'esilio (Copertino, Gallipoli, le campagne)", 5: "Il re (Galatina, Corigliano, la masseria)"}


# Attività con battute nei dati: (file in Resources/Salento, titolo, chi parla quando non c'è scritto). "{io}" e "io" sono chi gioca
RES = os.path.dirname(MDIR)
ATTIVITA = [
    ("telefono.json", "Il telefono: chi risponde", "Uccio"),
    ("tassista.json", "Tassista abusivo (Lecce)", "Uccio"),
    ("parcheggi.json", "Guerra dei parcheggi (Gallipoli)", "Uccio"),
    ("cavallo_di_ritorno.json", "Cavallo di ritorno: i padroni delle auto", "Uccio"),
    ("briscola.json", "Briscola al tavolo", "Un compagno di tavolo, chiunque"),
    ("patrunu.json", "Patrunu al tavolo", "Un compagno di tavolo, chiunque"),
]


def battute_attivita(nome_file, chiunque):
    """Tutte le battute di un file di attività, nell'ordine in cui sono scritte: (chi parla, battuta, traduzione, quando)."""
    dati = json.load(open(os.path.join(RES, nome_file), encoding="utf-8"))
    io = "Uccio"
    nomi = {"io": io}                           # id -> nome di chi gioca (briscola, patrunu)
    for gruppo in ("giocatori", "rivali"):
        for g in dati.get(gruppo, []):
            if isinstance(g, dict) and g.get("id"):
                nomi[g["id"]] = g.get("nome", g["id"])
    righe = []

    def gira(o, di_chi, dove):
        if isinstance(o, list):
            for v in o:
                gira(v, di_chi, dove)
            return
        if not isinstance(o, dict):
            return
        if isinstance(o.get("nome"), str):
            di_chi = o["nome"]
        elif isinstance(o.get("id"), str) and not isinstance(o.get("text"), str):
            di_chi = o["id"]
        if isinstance(o.get("quando"), str):
            dove = dove + [o["quando"]]
        if isinstance(o.get("text"), str):
            sp = o.get("speaker")
            if sp is None:
                sp = nomi.get(o.get("chi"), o.get("chi")) or chiunque
            sp = sp.replace("{io}", io).replace("{lui}", di_chi or "Lui").replace("{chi}", di_chi or "Il padrone")
            righe.append((sp, o["text"], o.get("it"), " · ".join(x for x in [di_chi] + dove if x)))
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                gira(v, di_chi, dove if isinstance(o.get("text"), str) else dove + ([k] if k not in ("righe", "frasi") and isinstance(v, list) and v and isinstance(v[0], dict) and "text" in v[0] else []))

    gira(dati, "", [])
    return righe


def base(speaker):
    return re.sub(r"\s*\(.*?\)$", "", speaker).strip()


def slug(s):
    s = base(s).lower().replace("'", "").replace("ì", "i").replace("à", "a").replace("è", "e")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def cell(t):
    return (t or "—").replace("|", "\\|").replace("\n", " ")


def old_notes(text):
    """Note già scritte a mano nel copione: (personaggio, battuta) -> nota (la stessa battuta detta da due persone ha note diverse)."""
    notes = {}
    for row in text.splitlines():
        if not row.startswith("| `"):
            continue
        cols = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cols) >= 6:
            notes[(base(cols[1]), cols[3])] = cols[5]
    return notes


def main():
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    notes = old_notes(old)
    keep = ""
    if "## PARTE 3" in old:
        end = old.index("## PARTE 7") if "## PARTE 7" in old else len(old)
        keep = old[old.index("## PARTE 3"):end].rstrip() + "\n"
        keep = re.sub(r"\bSpada\b", "Scrascia", keep)
        keep = re.sub(r"(\s*---\s*)+$", "", keep.rstrip()) + "\n"  # niente "---" accumulati
    extra_lines = len(re.findall(r"^\| `", keep, re.M))

    missions = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(MDIR, "*.json")))]
    main_m = sorted([m for m in missions if m.get("chapter", 0) > 0], key=lambda m: m["id"])
    side_m = sorted([m for m in missions if m.get("chapter", 0) == 0], key=lambda m: m["id"])
    count = collections.Counter()

    def table(m, prefix):
        out = [f"| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |",
               "|---|---|---|---|---|---|"]
        n = 0
        for s in m["steps"]:
            if s.get("type") != "dialogue":
                continue
            for line in s["lines"]:
                n += 1
                sp = line.get("speaker") or "Narratore"
                count[base(sp)] += 1
                zona, nb = VOCE.get(base(sp), (ZONA_SIDE.get(base(sp), "—"), "—"))
                nota = line.get("nota") or notes.get((base(sp), cell(line["text"]))) or nb
                if "(al telefono)" in sp and "telefono" not in nota.lower():
                    nota = "Al telefono. " + nota
                out.append(f"| `{prefix}_{n:02d}_{slug(sp)}` | {sp} | {zona} | {cell(line['text'])} | {cell(line.get('it'))} | {cell(nota)} |")
        return out, n

    body, tot_main, tot_side = [], 0, 0
    body += ["## PARTE 1 — Missioni principali (capitoli 1–5)", "",
             "> Generata da `Tools/genera_copione.py`: le battute sono **alla lettera** quelle dei JSON in "
             "`Assets/Salento/Resources/Salento/missions/`. Per cambiare una battuta si cambia il JSON e si rigenera.",
             "> Dove `it` è «—» la battuta è già in italiano.", ""]
    cap = 0
    for m in main_m:
        if m["chapter"] != cap:
            cap = m["chapter"]
            body += [f"### Capitolo {cap} — {CAPITOLI.get(cap, '')}", ""]
        prefix = "_".join(m["id"].split("_")[:2])
        t, n = table(m, prefix)
        tot_main += n
        body += [f"#### `{m['id']}` — *{m['title']}* (*{m.get('dialectTitle', '')}*)", "", f"> {m.get('summary', '')}", ""] + t + [""]
    body += ["---", "", f"## PARTE 2 — Missioni secondarie ({len(side_m)} missioni)", ""]
    for m in side_m:
        t, n = table(m, m["id"])
        if not n:
            continue
        tot_side += n
        body += [f"#### `{m['id']}` — *{m['title']}* (*{m.get('dialectTitle', '')}*)", ""] + t + [""]

    cast = ["| Voce | Battute nelle missioni | Zona / Registro | Come recitarla |", "|---|---:|---|---|"]
    for sp, n in count.most_common():
        if sp in VOCE:
            cast.append(f"| **{sp}** | {n} | {VOCE[sp][0]} | {VOCE[sp][1]} |")
    altri = sum(n for sp, n in count.items() if sp not in VOCE)
    cast.append(f"| Personaggi delle secondarie (pellegrina, turisti, falegname, ladri...) | {altri} | Ognuno col dialetto del suo paese | Vedi colonna zona |")

    parte8 = ["## PARTE 8 — Attività e telefono", "",
              "> Generata da `Tools/genera_copione.py` dai file delle attività in `Assets/Salento/Resources/Salento/`: per cambiare una battuta "
              "si cambia il JSON e si rigenera.",
              "> Le parole fra graffe (`{a}`, `{prezzo}`...) le riempie il gioco. Dove `it` è «—» la battuta è già in italiano. "
              "Gli ID sono provvisori: seguono l'ordine del file.", ""]
    tot_att = 0
    for nome_file, titolo, chiunque in ATTIVITA:
        righe = battute_attivita(nome_file, chiunque)
        if not righe:
            continue
        chiave = nome_file[:-5]
        parte8 += [f"### {titolo} (`{nome_file}`, {len(righe)} battute)", "",
                   "| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |", "|---|---|---|---|---|"]
        for n, (sp, testo, it, quando) in enumerate(righe, 1):
            parte8.append(f"| `att_{chiave}_{n:03d}` | {cell(sp)} | {cell(testo)} | {cell(it)} | {cell(quando)} |")
        parte8.append("")
        tot_att += len(righe)

    head = f"""# Copione di doppiaggio — *Salento Stories* (BOZZA TEMPORANEA)

> ⚠️ Versione provvisoria: battute e dialetto ancora da rivedere, non registrare.

Copione di tutte le battute del gioco, rigenerato dalle missioni con `python3 Tools/genera_copione.py`.

- **Parte 1:** missioni principali (capitoli 1–5, {len(main_m)} missioni — {tot_main} battute)
- **Parte 2:** missioni secondarie ({tot_side} battute)
- **Parti 3–6:** Uccio fuori missione, pedoni e automobilisti, nemici e alleati, piazza e Radio Norma ({extra_lines} battute)
- **Parte 7:** forme dialettali da confermare prima di registrare
- **Parte 8:** attività e telefono ({tot_att} battute), dai loro file di dati

**Totale:** **{tot_main + tot_side + extra_lines + tot_att} battute.** Il carattere di ogni voce è in `Docs/Salento/VOCI.md`.

---

## Guida rapida alla registrazione

- **Dove salvare i file:** `Assets/Salento/Resources/Salento/Audio/` con il nome della colonna `ID file` (es. `c1_01_01_uccio.wav`).
  Gli ID seguono l'ordine delle battute: se si riscrive una missione, si rigenera il copione e si riregistrano quelle battute.
- **Formato:** WAV mono, 44.1 kHz / 24 bit (poi convertiti in `.ogg` normalizzati per Unity).
- **Stanza:** piccola, con tende o armadio aperto contro l'eco; microfono a ~15 cm, leggermente di lato.
- **Take:** due take per battuta, un secondo di silenzio prima e dopo.
- **Tono:** battute corte e parlate, come al bar. Le pause scritte (*...*) sono vere pause. Chi «svia» il discorso
  (lo zio, la nonna) non deve sembrare che lo stia facendo apposta.

### Cast e piano voci

""" + "\n".join(cast) + "\n\n---\n\n"

    parte7 = """## PARTE 7 — Forme dialettali da confermare

Prima di registrare, controlla queste forme (le altre sono già state riviste; le regole sono nella skill `salento-dialetto`):

- **Capitolo 1:** *Sùsite!* · *la putéa* («la bottega») · *aggratis* · *te scippa le ricchie* · *Simana ca ene* ·
  *Tieni lu nasu de sìrata* · *se ne sta scìa a pùttane* («va a rotoli») · *sta parla* / *stamu facimu* ·
  *nu à mai bisugnatu* · *se freddà* · *chiantàu* / *nascisti* · *ete toa* · *dò milioni* · *passa te l'ufficiu*
- **Capitoli 2–5:** *Cuntali* · *Spiegali* · *nu la tuccare* · *Ieu tegnu nu core* · *Ce faci cu quiddhre carte?* ·
  *Aggiu turnatu* · *Megghiu de no* · *nu me ole cchiùi vidire* · *nu nc'è vinutu mancu nu cane* · *n'atru picca* ·
  *s'à mpazzita* (la crema) · *Iu caccio sulu li rizzi* · *tèniti li tornanti?* · *fore de lu finestrinu* · *avìa dittu* ·
  *ammucciatu* · *zinzuli* · *pèndenu* · *se ne ole scire* · *Dàmme la manu, sù* · *Me sta faci diventare onestu* ·
  *se stutanu* · *scotu* («sciolto») · *se ne scìu* / *scìu a fatiare* · *fusciu* / *fusciutu* · *Lu libru de li piacìri* · *n'atra fiata*
- **Lecce:** per «nessuno» i leccesi dicono *nisciunu* (scelta provvisoria) o *ceddi*?
- **Riscrittura della storia (dic 2026), forme nuove:** *De aprile* · *Ce ài cumbinatu?* · *sta me minaccia* · *Sta cercu fatìa* ·
  *li lu devi tie* · *L'ànu misa stanotte* · *Ete quistu lu fattu* · *la carta la strazzu* / *Strazzu tre pagine* · *quiddhru ca cunza* ·
  *aggiu ncignatu cu na schedina* · *Iu dissi sì. E suntu rimastu* · *Tandu nu tieni nienti de perdire* ·
  *l'ìa brusciatu* · *ammucciàvamu* · *Sciamu a vidire* · *nci sinti puru tie* · *Totò lu furnaru* · *Comu face iddhru* ·
  *Sta me spàranu* · *nu nchiani sulu* · *l'ànu sbajata* · *Te duvìanu* · *spèttame* · *l'aggiu dire* · *se n'à mangiati doi* ·
  *Quattru ure* · *nu è mai fusciutu ciuvieddhri: mancu maritama, ca nci pruvàu* · *Ci nci vae, mo'?* · *finu a quandu nu me li pachi* · *nu la tirare* · *l'aggiu guardare an facce* · *Me sta face diventare onestu* · *armenu sacciu addù stae* · *face a tiempu* · *Te', pòrtali* · *me tocca puru cu spettu* · *Quista la tenìi pronta de stamatina* · *la taula è pe' tutti* · *a retu a lu bancu* · *Quannu me tòrnanu la terra, nc'ete de zappare* · *machina contru machina* · *facìanu finta de nienti* · *L'aggiu cuntati de sutta a lu liettu* · *pare nu sculapasta* · *nu furgone jancu* · *Su' sciuti pe' la strata vecchia* · *n'ànu scippati centuvinti arberi de ulie* · *De tandu li cristiani fannu la ronda* · *A li turdi sparavi cu l'occhi chiusi* · *portu nu borsone ca nu è miu* · *l'aggiu lassatu partire sulu* (Ninu) · *nu trasìa cu la manu stesa* · *Bona sciurnata* · *Nu su' cu mie. Ma su' vinuti cu mie* · *Mo' lu ventu tene nu nome* · *lu debitu nu bruscia mai* · *Lu libru stae addù stannu li sordi* (Ninu) · *Lu libru l'à ncignatu lu sire* (Ninu) · *la pagina cchiùi curta* (Ninu) · *Tegnu l'obbligu de firma: ogni luni, a la caserma* · *Na firma t'à nguaiatu, e na firma te tene quai* · *tenìa paura cu dice no* · *li tre cafè me li devi sempre* · *tre pe' quiddhri de la cava* · *l'incassi nu su' li soi: mo' rrìanu quiddhri ca li òlenu arretu* (Ninu) · *Se paca. Cu lu chiummu.* (Ninu) · *Cuntributu voluntariu* / *E ci unu nu ole?* / *obbligatoriu* · *la prima fiata ca te egnu a nsennu te zziccu pe' capiddhri* (da Protopapa, leccese: a Galatina?) · *Latru, mascalzone e screanzatu* · *Ce c'entra lu culu cu le quattru tempure?* · *t'ài mangiatu puru lu bancone* · *Megghiu grassu ca siccu comu nu chiou* · *nu te fannu mangiare?* · *ete nuce, l'à fatta lu falegname te lu Vescuvu* (Carrozzo) · *Tale e quale a lu sire* · *Ci uèi cu lassa stare a zìuta, tocca cu li pigghi li sordi* (Ninu) · *E ci me lu graffi, l'ulivetu te lu fazzu zappare cu le mani* (Galatone) · *à lassatu le chiavi* · *nu egnu* · *Meju cussì* · *Quannu tornu vivu, ne cuntamu* · *Camina* («guida»)
- **Riscrittura, leccese (Scrascia, Lu Scarpone, Carrozzo):** *nu chiùtere* · *tieni la facce bona* · *Tie tuzzi, saluti e pigghi la busta* · *le porta rutte* · *L'amici pàcanu prima* · *Ièu nu mprestu. Ièu fazzu piacìri* · *la memoria te la gente ete curta* · *li cunti li chiutu tutti* · *Sette carusi mei nu tòrnanu cchiù a casa* · *su' partuti pe' la Germania* · *ièu sacciu te li muerti toi* · *tene cchiù impronte toi ca mei* · *la scupetta te lu nonnu* · *lu guardianu te li arberi muerti* · *nu te indu* · *zùccaru* · *pigghialu tie* · *Osçe* · *muvimentu* ·
  *impeditu* · *la pacanu bonu* · *abbàllanu fore tiempu* · *megghiu cu lu tegnu intra* · *nu ene / ene* · *te la mìntenu te subra* · *megghiu te mie* ·
  *me lassi nchianare* · *Ci noni* · *na cascia te fierru* · *nu vàlenu cchiù nienti* · *Me ulìanu bene* · *me basàvanu le mani* ·
  *cce uèi a cangiu?* · *Nu lu scrìvere* · *lu canuscìi?* (al Maresciallo, dandogli del voi)
- **Secondarie:** *scegghiere* · *Tandu sinti lu primu* · *Ete na promessa* · *La bombola scarfa* · *Pìjate li calzetti* ·
  *calzetti* («calzini») · *Lu restu l'aggiu chiusu* · *nu te fermare pe' ciujeddhri* · *Ognunu tene la fede soa* ·
  *la tieni sempre, e poi no* · *face zumpare tuttu* · *Me dole la schena* (Lecce)
- **Fuori missione (Parti 3–6):** *guitare* / *guidare* · *tuzzare* («urtare») · *aiutu!* ·
  i costrutti *sta spara* / *sta rria*
"""
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(head + "\n".join(body) + "\n---\n\n" + keep + "\n---\n\n" + parte7 + "\n---\n\n" + "\n".join(parte8) + "\n")
    print(f"copione: {tot_main} + {tot_side} battute di missione, {extra_lines} fuori missione, {tot_att} delle attività")


if __name__ == "__main__":
    main()
