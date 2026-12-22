#!/usr/bin/env python3
"""
Tutti i prompt per Nano Banana delle grafiche del gioco, divisi per sezione:
  A = loghi delle marche dei veicoli e scritte dei modelli
  H = interfaccia (HUD): logo del gioco, radio, icone, schermate di caricamento
  I = insegne dei negozi di Galatina (da prompt_insegne_galatina.py)

Scrive:
  Tools/grafiche_ia/prompt_grafiche.json   (codice, nome, formato, prompt, misura: per preparare le immagini)
  Docs/Salento/PROMPT_GRAFICHE.md          (lo stesso elenco da leggere)
Uso: python3 Tools/grafiche_ia/prompt_grafiche.py
"""
import json
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prompt_insegne_galatina as ins  # noqa: E402

ORIENT = {"21:9": "orizzontale", "16:9": "orizzontale", "1:1": "quadrato", "2:3": "verticale"}

CODA_FOTO = ("Immagine vista perfettamente di fronte, piatta, che riempie tutta l'inquadratura. Niente persone, "
             "niente prospettiva. Aspetto da foto vera, materiali realistici, un po' rovinata dal sole del Sud Italia. "
             "Nessun marchio reale. Sfondo verde pieno #00FF00 tutto intorno all'oggetto.")
CODA_HUD = ("Grafica per l'interfaccia di un videogioco open world anni 2000: forme semplici e piene, contorno scuro "
            "spesso, colori caldi del Salento, leggibile anche molto piccola. Vista di fronte, piatta, niente persone. "
            "Nessun marchio reale. Sfondo verde pieno #00FF00 tutto intorno.")
CODA_SCENA = ("Illustrazione dipinta in stile copertina di videogioco open world anni 2000, colori caldi, contorni netti. "
              "Il centro dell'immagine resta più calmo e meno dettagliato, perché sopra ci va il logo del gioco; "
              "i soggetti stanno ai lati e in basso. Nessun marchio reale, nessuna persona famosa. Niente scritte.")

NO_VERO = " Non deve somigliare al logo vero della marca a cui si ispira."
CROMO = (" Il metallo riflette solo grigi, bianco e un cielo chiaro: nessun riflesso o alone verde sui bordi"
         " e sul cromo.")

# ------------------------------------------------------------------ A: veicoli
# marca: (descrizione dello stemma). Fiet è già fatto (Tools/grafiche_ia/da_usare/logo_fiet.png).
MARCHE = [
    ("Lancetta", "Scudo blu smaltato bordato di cromo, con una lancetta d'orologio dorata in diagonale e la scritta \"LANCETTA\" in stampatello cromato."),
    ("Alfa Remo", "Stemma rotondo cromato diviso in due: a sinistra una torre merlata bianca su rosso, a destra un ramo d'ulivo verde su bianco, intorno la scritta \"ALFA REMO\"."),
    ("Autonera", "Stemma rotondo nero lucido con un fiore di primula bianco al centro e la scritta \"AUTONERA\" in cromo sul bordo."),
    ("Ferruri", "Scudo giallo smaltato con un galletto nero rampante, sopra la scritta \"FERRURI\" in corsivo nero, cornice cromata."),
    ("Maserotti", "Stemma ovale blu con un'ancora d'argento al centro e la scritta \"MASEROTTI\" cromata sotto."),
    ("Mercedez", "Marca tedesca di lusso, stile sobrio ed elegante. Stemma ovale orizzontale smaltato rosso bordeaux, con una grande \"M\" cromata in corsivo elegante al centro e un piccolo rametto di cappero dorato sopra la M, bordo cromato sottile. Niente fiori al centro, niente fondo nero, non rotondo: non deve sembrare lo stemma Autonera (tondo nero con un fiore bianco)."),
    ("Lata", "Marca russa di fuoristrada, stile sovietico anni '80. Stemma rettangolare cromato con un orso stilizzato in rilievo e la scritta \"LATA\" in stampatello."),
    ("Mitsubushi", "Marca giapponese di pick-up, stile anni '90. Tre cerchi rossi in fila dentro un ovale cromato e la scritta \"MITSUBUSHI\" sotto."),
    ("Iveko", "Scritta \"IVEKO\" in lettere cromate grosse e squadrate su una targhetta verde scuro, stile camion anni '90."),
    ("OMM", "Targhetta tonda in alluminio con le lettere \"OMM\" in rilievo e un piccolo gattino stilizzato, stile camion anni '60."),
    ("Citrona", "Stemma ovale color crema con una fetta di limone gialla stilizzata al centro e la scritta \"CITRONA\" blu scuro, da furgone anni '60."),
    ("Ferrovie del Sud Estremo", ""),
    ("Piaggo", "Rombo azzurro smaltato con un'ape stilizzata in cromo e la scritta \"PIAGGO\"."),
    ("Lamborghina", "Triangolo rovesciato nero e oro con una capra rampante e la scritta \"LAMBORGHINA\", stemma da trattore."),
    ("Aprilla", "Adesivo da serbatoio di moto: una grande \"A\" rossa con due ali di rondine e la scritta \"APRILLA\"."),
    ("Ducatti", "Stemma ovale nero con un fulmine giallo e la scritta \"DUCATTI\" bianca, da serbatoio di moto."),
    ("Cagivo", "Adesivo da serbatoio di moto: un ippopotamo stilizzato rosso e la scritta \"CAGIVO\"."),
    ("Moto Guzzo", "Stemma da serbatoio in metallo dorato: un gufo con le ali aperte sopra la scritta \"MOTO GUZZO\"."),
    ("Quaddo", "Adesivo con quattro ruote stilizzate in quadrato e la scritta arancione \"QUADDO\", stile fuoristrada."),
]

# marche straniere nuove: nel gioco non ci sono ancora mezzi loro (si assegnano dopo, in veicoli.json)
MARCHE_STRANIERE = [
    ("Folksvaga", "Marca tedesca di utilitarie popolari. Stemma tondo cromato con tre omini stilizzati in fila, in rilievo su fondo blu scuro, e la scritta \"FOLKSVAGA\" sottile sul bordo."),
    ("Opal", "Marca tedesca di berline. Anello cromato con al centro una pietra ovale sfaccettata color opale lattiginoso, sotto la scritta \"OPAL\" in stampatello."),
    ("Baviera", "Marca tedesca di berline sportive. Stemma tondo cromato con un'aquila argentata ad ali aperte su fondo rosso scuro e la scritta \"BAVIERA\" in alto."),
    ("Renò", "Marca francese di utilitarie. Stemma esagonale giallo smaltato con un giglio di Francia nero stilizzato al centro e la scritta \"RENÒ\" sotto, con l'accento."),
    ("Pegiò", "Marca francese di berline. Stemma ovale blu notte con una spiga di grano argentata in diagonale e la scritta \"PEGIÒ\" cromata, con l'accento."),
    ("Fordo", "Marca americana. Targhetta rettangolare rossa con gli angoli tagliati, bordo cromato e la scritta \"FORDO\" in stampatello bianco squadrato, stile americano anni '70."),
    ("Gip", "Marca americana di fuoristrada. Targhetta nera opaca con la scritta \"GIP\" in grosse lettere militari color sabbia, bulloni agli angoli."),
    ("Land Roger", "Marca inglese di fuoristrada. Rettangolo nero con bordo cromato, una piccola bussola cromata a sinistra e la scritta \"LAND ROGER\" in rilievo."),
    ("Volva", "Marca svedese di station wagon. Scudo blu con un'alce argentata stilizzata e una sottile fascia gialla in basso con la scritta \"VOLVA\"."),
    ("Sit", "Marca spagnola di utilitarie. Stemma quadrato con gli angoli arrotondati, fondo giallo, una grande \"S\" rossa a forma di onda e la scritta \"SIT\" piccola sotto."),
    ("Dacio", "Marca rumena di auto economiche. Scudo blu con un drago-lupo argentato stilizzato e la scritta \"DACIO\" in stampatello sopra."),
    ("Toyotta", "Marca giapponese di pick-up e fuoristrada. Ovale argento con tre petali di ciliegio rossi al centro e la scritta \"TOYOTTA\" sotto."),
    ("Susuki", "Marca giapponese di fuoristrada piccoli e moto. Ovale bianco smaltato con un'onda giapponese stilizzata blu e la scritta \"SUSUKI\" blu."),
    ("Yamaka", "Marca giapponese di moto, adesivo da serbatoio: un ventaglio giapponese aperto rosso e la scritta \"YAMAKA\" nera in corsivo sportivo."),
]

# scritte cromate dei modelli più comuni (peso >= 3 in veicoli.json, più le auto speciali)
def modelli():
    v = json.load(open(os.path.join(HERE, "..", "..", "Assets", "Salento", "Resources", "Salento", "veicoli.json"),
                       encoding="utf-8"))["veicoli"]
    out, visti = [], set()
    for x in sorted(v, key=lambda x: -x.get("peso", 0)):
        if x.get("tipo", "auto") not in ("auto", "furgone", "ape") or x["marca"] in ("Ambulanza", "Carabinieri", "Polizia", "Taxi"):
            continue
        if x.get("peso", 0) < 3 or x["modello"] in visti:
            continue
        visti.add(x["modello"])
        out.append((x["marca"], x["modello"]))
    return out


def slug(t):
    return re.sub(r"[^a-z0-9]+", "_", t.lower().replace("ì", "i").replace("ò", "o").replace("à", "a").replace("è", "e").replace("ù", "u")).strip("_")


def sezione_a():
    out = []
    for marca, desc in MARCHE:
        if marca == "Ferrovie del Sud Estremo":
            out.append(dict(nome="Emblema Ferrovie del Sud Estremo", formato="1:1",
                            misura="--logo 256 → Resources/Salento/Marche/ferrovie_del_sud_estremo.png",
                            testo="Emblema di una compagnia ferroviaria regionale inventata del Sud Italia, \"Ferrovie del Sud Estremo\", "
                                  "come quelli dipinti sulle fiancate di treni e corriere degli anni '70-'80: un cerchio blu "
                                  "con al centro una ruota di treno con due ali aperte, color crema, posata su due binari che "
                                  "si allontanano verso un piccolo sole giallo; intorno un anello crema con la scritta "
                                  "\"FERROVIE DEL SUD ESTREMO\" in stampatello blu (scritta intera, senza sigle). Grafica "
                                  "piatta da vernice o adesivo, niente cromo e niente rilievo, colori un po' sbiaditi dal sole. "
                                  "Non deve somigliare al logo di nessuna ferrovia vera.",
                        coda=CODA_FOTO))
            continue
        out.append(dict(nome=f"Stemma {marca}", formato="1:1", misura=f"--logo 256 → Resources/Salento/Marche/{slug(marca)}.png",
                        testo=f"Stemma di una marca di veicoli inventata, marca \"{marca}\": {desc}" + NO_VERO + CROMO,
                        coda=CODA_FOTO))
    for marca, desc in MARCHE_STRANIERE:
        out.append(dict(nome=f"Stemma {marca} (marca nuova)", formato="1:1",
                        misura=f"--logo 256 → Resources/Salento/Marche/{slug(marca)}.png",
                        testo=f"Stemma di una marca di veicoli inventata, marca \"{marca}\": {desc}" + NO_VERO + CROMO,
                        coda=CODA_FOTO))
    for marca, modello in modelli():
        out.append(dict(nome=f"Scritta {marca} {modello}", formato="21:9",
                        misura=f"--logo 512 → Resources/Salento/Marche/scritte/{slug(modello)}.png",
                        testo=f"Scritta cromata del modello che si attacca sul portellone posteriore di un'auto degli anni "
                              f"'80-'90: la parola \"{modello}\" in lettere singole di plastica cromata, carattere tipico di "
                              f"quegli anni, un po' opaca e graffiata. Solo le lettere, staccate dalla carrozzeria, senza "
                              f"portellone né vernice intorno; scritta su una sola riga, dritta, ben leggibile." + CROMO,
                        coda=CODA_FOTO))
    return out


# ------------------------------------------------------------------ H: interfaccia
def sezione_h():
    h = []
    add = lambda nome, fmt, misura, testo, coda=CODA_HUD: h.append(dict(nome=nome, formato=fmt, misura=misura, testo=testo, coda=coda))
    add("Logo del gioco", "16:9", "--logo 1024",
        "Logo del titolo del videogioco \"Salento Stories\": la parola \"SALENTO\" grande e spessa color tufo con "
        "contorno nero, sotto \"Stories\" in corsivo rosso pompeiano, dietro un tamburello della pizzica e un ramo "
        "d'ulivo, stile logo dei giochi open world anni 2000.")
    radio = [
        ("Radio Norma", "pizzica e tradizione", "un tamburello rosso con i nastri colorati e la scritta \"RADIO NORMA\""),
        ("Radio Grecìa", "notizie", "un microfono d'epoca davanti a un sole greco azzurro e bianco e la scritta \"RADIO GRECÌA\""),
        ("TeleRamo FM", "sport e pubblicità", "un pallone giallorosso e un ramo d'ulivo con la scritta \"TELERAMO FM\""),
        ("Radio Eden", "reggae salentino", "una foglia di fico d'india verde, gialla e rossa e la scritta \"RADIO EDEN\""),
    ]
    for nome, genere, desc in radio:
        add(f"Logo {nome}", "1:1", "--logo 256",
            f"Logo rotondo della stazione radio inventata \"{nome}\" ({genere}) per la ruota delle radio del gioco: {desc}.")
    add("Stella ricercato (piena)", "1:1", "--logo 128",
        "Icona di una stella a cinque punte dorata e lucida con contorno nero, per il livello di ricercato.")
    add("Stella ricercato (vuota)", "1:1", "--logo 128",
        "Icona di una stella a cinque punte vuota, solo il contorno nero con l'interno grigio scuro trasparente.")
    armi = [("arma_0", "un pugno chiuso"), ("arma_336", "una mazza da baseball di legno"), ("arma_346", "una pistola semiautomatica nera"),
            ("arma_350", "un fucile a canne mozze"), ("arma_352", "una mitraglietta compatta"), ("arma_357", "un fucile da caccia con calcio di legno")]
    for f, desc in armi:
        add(f"Icona arma: {desc}", "1:1", f"--logo 128 ({f}.png)",
            f"Icona dell'arma in mano per l'angolo in alto dell'interfaccia: {desc}, vista di lato, disegnata con contorno "
            f"nero spesso e ombreggiatura semplice.")
    blip = [("missione", "un cerchio giallo con una lettera \"M\" nera"), ("officina", "una chiave inglese bianca su cerchio blu"),
            ("casa (salvataggio)", "una casetta bianca su cerchio verde"), ("armeria", "una pistola bianca su cerchio rosso"),
            ("ospedale", "una croce bianca su cerchio rosso scuro"), ("bar", "una tazzina di caffè bianca su cerchio marrone"),
            ("festa della pizzica", "un tamburello bianco su cerchio viola"), ("spiaggia", "un ombrellone bianco su cerchio azzurro")]
    for nome, desc in blip:
        add(f"Icona mappa: {nome}", "1:1", "--logo 64", f"Icona tonda per la mappa e il radar del gioco: {desc}, contorno nero.")
    scene = [
        "Un'Apetta carica di cassette di olive che corre su una strada di campagna tra ulivi secolari e muretti a secco al tramonto.",
        "Una piazza barocca di Galatina di notte durante la festa, con le luminarie accese e la banda sulla cassa armonica.",
        "Una Fiet Pandora rossa parcheggiata davanti a una pajara di pietra, con il mare di Porto Selvaggio sullo sfondo.",
    ]
    for i, s in enumerate(scene, 1):
        add(f"Schermata di caricamento {i}", "16:9", f"jpg 1280x720 in Resources/Salento/Hud/caricamento_{i}.jpg", s, CODA_SCENA)
    add("Logo SalentoBet (virtualini)", "16:9", "--logo 512 --forte (logo_salentobet.png)",
        "Logo piatto e semplicissimo della sala scommesse inventata \"SalentoBet\", parodia dei loghi dei bookmaker "
        "italiani: una targa rettangolare rosso vivo (#D7262E) con gli angoli appena arrotondati; sopra, la scritta "
        "\"salentobet\" tutta minuscola e bianca, in un carattere bastone grassetto inclinato in avanti, con \"salento\" "
        "più spesso e \"bet\" un po' più leggero. A sinistra della scritta un gettone tondo bianco con dentro una \"S\" "
        "rossa spessa, la cui coda in basso finisce con una piccola freccia che punta in avanti. Solo due colori, rosso e "
        "bianco: niente sfumature, niente ombre, niente riflessi, niente contorno nero. Forme pulite e leggibili anche "
        "piccolissime, come l'insegna di una sala scommesse di paese.",
        "Vista di fronte, piatta, niente persone. È una parodia: deve ricordare i loghi dei bookmaker, ma non essere "
        "uguale al logo vero di nessun bookmaker esistente. Sfondo verde pieno #00FF00 tutto intorno.")
    return h


# ------------------------------------------------------------------ I: insegne
def sezione_i():
    negozi = json.load(open(os.path.join(HERE, "..", "negozi_galatina.json"), encoding="utf-8"))["negozi"]
    out = []
    for n in negozi:
        if n["id"] not in ins.INSEGNE:
            continue
        fmt, larg, desc = ins.INSEGNE[n["id"]]
        nome = n["nome"] + " " + n["titolo"].title()
        out.append(dict(nome=nome, formato=fmt, misura=f"--insegna {larg} ({n['id']})",
                        testo=f"Insegna di un negozio nel centro di Galatina (Salento), larga circa {round(larg * 100)} cm: {desc}",
                        coda=ins.CODA))
    return out


SEZIONI = [
    ("A", "Loghi delle auto", "Stemmi delle marche (sul muso e sul serbatoio) e scritte cromate dei modelli.", sezione_a),
    ("H", "Interfaccia", "Logo del gioco, radio, stelle del ricercato, icone delle armi e della mappa, schermate di caricamento.", sezione_h),
    ("I", "Insegne di Galatina", "Un'insegna diversa per ogni negozio.", sezione_i),
]


def main():
    tutto = []
    md = ["# Prompt delle grafiche (Nano Banana)", "",
          "Generato da `Tools/grafiche_ia/prompt_grafiche.py`: non modificare a mano. Ogni prompt ha il formato in prima",
          "riga e la frase finale già dentro. L'immagine fatta si manda a Claude col suo codice (es. \"A3\"); la colonna",
          "*misura* dice come prepararla con `Tools/prepara_grafica.py`. La stessa lista, con il pulsante Copia, è",
          "nella pagina \"Prompt grafiche del Salento\".", ""]
    for sig, titolo, sotto, fn in SEZIONI:
        voci = fn()
        md += [f"## {sig} · {titolo}", "", sotto, ""]
        for i, v in enumerate(voci, 1):
            codice = f"{sig}{i}"
            prompt = f"Formato {v['formato']}, {ORIENT[v['formato']]}.\n{v['testo']}\n{v['coda']}"
            tutto.append(dict(codice=codice, sezione=titolo, nome=v["nome"], formato=v["formato"], misura=v["misura"], prompt=prompt))
            md += [f"### {codice} · {v['nome']}", "", f"Misura: `{v['misura']}`", "", "```", prompt, "```", ""]
    json.dump(tutto, open(os.path.join(HERE, "prompt_grafiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(HERE, "..", "..", "Docs", "Salento", "PROMPT_GRAFICHE.md"), "w", encoding="utf-8").write("\n".join(md))
    print(len(tutto), "prompt:", ", ".join(f"{s} {sum(1 for t in tutto if t['codice'][0] == s)}" for s, *_ in SEZIONI))


if __name__ == "__main__":
    main()
