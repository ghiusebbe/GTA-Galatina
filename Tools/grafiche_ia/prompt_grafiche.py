#!/usr/bin/env python3
"""
Tutti i prompt per Nano Banana delle grafiche del gioco, divisi per sezione:
  A = loghi delle marche dei veicoli e scritte dei modelli
  H = interfaccia (HUD): logo del gioco, radio, icone, schermate di caricamento
  I = insegne dei negozi di Galatina (da prompt_insegne_galatina.py)
  L = loghi dei paesi (il nome che compare la prima volta che ci si entra)
  V = targhette e adesivi di un veicolo solo (quelli che sul mezzo vero non sono lo stemma della marca)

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
    ("Vulva", "Marca svedese di station wagon. Scudo blu con una testa di cervo argentata stilizzata e una fascia gialla in alto con la scritta \"VULVA\"."),
    ("Sit", "Marca spagnola di utilitarie. Stemma quadrato con gli angoli arrotondati, fondo giallo, una grande \"S\" rossa a forma di onda e la scritta \"SIT\" piccola sotto."),
    ("Dacio", "Marca rumena di auto economiche. Scudo blu con un drago-lupo argentato stilizzato e la scritta \"DACIO\" in stampatello sopra."),
    ("Toyotta", "Marca giapponese di pick-up e fuoristrada. Ovale argento con tre petali di ciliegio rossi al centro e la scritta \"TOYOTTA\" sotto."),
    ("Susuki", "Marca giapponese di fuoristrada piccoli e moto. Ovale bianco smaltato con un'onda giapponese stilizzata blu e la scritta \"SUSUKI\" blu."),
    ("Yamaka", "Marca giapponese di moto, adesivo da serbatoio: un ventaglio giapponese aperto rosso e la scritta \"YAMAKA\" nera in corsivo sportivo."),
]

# scritte cromate dei modelli più comuni (peso >= 3 in veicoli.json, più le auto speciali)
# modelli arrivati dopo: in fondo, così i codici già dati (A34, A35...) non cambiano
ARRIVATI_DOPO = ["Seicentu", "Moltiplica", "Riu", "Moltiplica Nova"]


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
    return sorted(out, key=lambda m: ARRIVATI_DOPO.index(m[1]) + 1 if m[1] in ARRIVATI_DOPO else 0)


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


# ------------------------------------------------------------------ L: loghi dei paesi
CODA_PAESE = ("Logo del nome di un paese per un videogioco open world anni 2000: lettere spesse e in rilievo, contorno scuro "
              "spesso, disegno curato ma leggibile anche piccolo. I due disegnini stanno attaccati alle lettere, più piccoli del "
              "nome, e non le coprono. Il logo occupa quasi tutta la larghezza dell'immagine, con un po' di verde su ogni lato. "
              "Vista di fronte, niente persone, nessun marchio reale. Nessun'altra scritta oltre al nome, copiato lettera per "
              "lettera. Sfondo verde pieno #00FF00 tutto intorno e dentro i buchi delle lettere: bordo netto, niente ombre, "
              "bagliori o sfumature sul verde.")

# id del paese (= nome del file), nome, descrizione. Ognuno ha un materiale e un colore che gli altri loghi non hanno.
PAESI = [
    ("sanfoca", "San Foca",
     "la scritta \"SAN FOCA\" su una sola riga, in lettere di assi di legno dipinte di celeste come un gozzo da pesca, vernice un "
     "po' scrostata dal sale, un filetto bianco e uno rosso lungo il bordo. A sinistra una torre di guardia costiera quadrata e "
     "tozza, di pietra chiara; a destra una foca grigia simpatica e paffuta, con i baffi, seduta su uno scoglio con il muso all'insù "
     "e un pesciolino d'argento in bocca."),
    ("santamaria", "Santa Maria al Bagno",
     "la scritta su due righe: \"SANTA MARIA\" grande e sotto, più piccolo e centrato, \"AL BAGNO\". Lettere lucide da cartolina "
     "degli anni '80 con il tramonto dentro: giallo in alto, arancione al centro, fucsia in basso, bordo color crema. Sopra il nome, "
     "al centro, quattro torrioni antichi di pietra chiara, massicci e in rovina, uno accanto all'altro e staccati fra loro; sotto "
     "il nome una sola onda blu."),
    ("santacaterina", "Santa Caterina",
     "la scritta \"SANTA CATERINA\" su una sola riga, in carattere Liberty elegante, lettere di smalto turchese che tende al blu "
     "(non al verde) con un sottile bordo dorato, come le ville al mare dei primi del Novecento. A sinistra un ramo di buganvillea "
     "fucsia; a destra una torre di guardia quadrata di pietra chiara in cima a uno scoglio, con una piccola barca a vela bianca ai "
     "suoi piedi."),
    ("aradeo", "Aradeo",
     "la scritta \"ARADEO\" su una sola riga, in grosse lettere allegre di cartapesta dipinta a mano come i carri di Carnevale, "
     "ogni lettera di un colore diverso (rosso, giallo, blu, arancione, viola, azzurro), un po' ballerine ma ben allineate. A "
     "sinistra una maschera di cartapesta che ride, con il cappello da giullare e i sonagli; a destra una trombetta con stelle "
     "filanti attorcigliate. Qualche coriandolo grande attaccato alle lettere, nessuno sparso sullo sfondo."),
    ("tuglie", "Tuglie",
     "la scritta \"TUGLIE\" su una sola riga, in lettere di bachelite marrone lucida come le radio degli anni '40, bordo color "
     "avorio e, dentro ogni lettera, una striscia color ambra acceso come la scala parlante di una radio, senza numeri. A sinistra "
     "una vecchia radio a valvole di legno con due manopole; a destra una collina tonda con gli ulivi e una chiesetta bianca in cima."),
    ("salice", "Salice Salentino",
     "la scritta su due righe: \"SALICE\" grande e sotto, più piccolo e centrato, \"SALENTINO\". Lettere di vetro rosso rubino "
     "scuro, come piene di vino, con riflessi chiari e un sottile bordo di legno di botte. A sinistra un grappolo d'uva nera con un "
     "tralcio che si arrampica sulla prima lettera; a destra una piccola botte di legno. Foglie di vite verde oliva spento con "
     "contorno scuro, mai verde acceso."),
    ("torrecolimena", "Torre Colimena",
     "la scritta \"TORRE COLIMENA\" su una sola riga, in lettere rosa chiaro incrostate di cristalli di sale bianco, come una "
     "salina al tramonto, con il bordo viola scuro. A sinistra una torre di guardia costiera quadrata di pietra chiara; a destra un "
     "fenicottero rosa in piedi su una zampa, con un po' d'acqua bassa ai piedi."),
    ("casarano", "Casarano",
     "la scritta \"CASARANO\" su una sola riga, in lettere di mosaico antico blu notte con piccole stelle d'oro e bianche, come il "
     "cielo stellato di una cupola paleocristiana, bordo di tessere rosse e oro. A sinistra una stella grande di mosaico dorato; a "
     "destra una piccola chiesa antica di pietra chiara con la cupola bassa."),
    ("torresangiovanni", "Torre San Giovanni",
     "la scritta su due righe: \"TORRE\" piccolo e centrato sopra, \"SAN GIOVANNI\" grande sotto. Lettere a scacchi bianchi e neri "
     "con un bordo giallo sole. A sinistra un faro largo e massiccio a otto lati, dipinto a grandi scacchi bianchi e neri, con la "
     "lanterna di rame in cima; a destra un ombrellone da spiaggia giallo e bianco."),
    ("corsano", "Corsano",
     "la scritta \"CORSANO\" su una sola riga, in lettere di roccia grigia di scogliera spaccata, con il sale bianco dentro le crepe "
     "e un bordo blu notte da contrabbandieri. A sinistra un sacco di juta aperto pieno di sale grosso; a destra una vecchia "
     "lanterna accesa appoggiata su uno scoglio, con la luce disegnata piena."),
    ("squinzano", "Squinzano",
     "la scritta \"SQUINZANO\" su una sola riga, in lettere d'ottone lucido come gli strumenti della banda del paese, sul panno blu "
     "della divisa con un cordoncino d'oro lungo il bordo. A sinistra una grancassa coi cerchi rossi e la mazza; a destra una "
     "cornetta d'ottone che suona verso l'alto, con un garofano rosso infilato fra i tubi."),
    ("frigole", "Frigole",
     "la scritta \"FRIGOLE\" su una sola riga, in lettere di canne palustri secche, una accanto all'altra e legate da due giri di "
     "spago, con il bordo verde acqua come i canali della bonifica. A sinistra un ciuffo di mazzesorde con i piedi nell'acqua; a "
     "destra una folaga nera e tonda, becco e fronte bianchi e occhio rosso, che galleggia."),
    ("sanpancrazio", "San Pancrazio Salentino",
     "la scritta su due righe: \"SAN\" più piccolo sopra e \"PANCRAZIO\" grande sotto. Lettere di lamiera d'aereo coi rivetti e qualche "
     "pannello verde oliva scrostato, bordo verde oliva, come il campo d'aviazione che c'era in tempo di guerra. In alto a sinistra "
     "un vecchio bombardiere a quattro eliche con le code gialle, senza insegne né scritte; a destra la focara di "
     "Sant'Antonio, fascine di vite accatastate con la fiamma in cima."),
]


def sezione_l():
    return [dict(nome=f"Logo {nome}", formato="21:9", misura=f"--logo 1024 --forte → Resources/Salento/Loghi/{f}.png",
                 testo=f"Logo del paese \"{nome}\": {desc}", coda=CODA_PAESE) for f, nome, desc in PAESI]


# ------------------------------------------------------------------ V: grafiche di un veicolo solo
# (nome, formato, file, descrizione). Anche qui le voci nuove vanno in fondo.
VEICOLI = [
    ("Targhetta del muso, Lamborghina Trattore R1", "21:9", "targhetta_lamborghina",
     "Targhetta di metallo avvitata sul muso di un trattore italiano dei primi anni '60, sopra la griglia: una fascia "
     "orizzontale molto lunga e bassa, larga cinque volte l'altezza, appena incurvata ad arco verso l'alto, con le due punte "
     "più strette. Fondo nero smaltato, bordo sottile cromato e al centro la parola \"Lamborghina\" in corsivo cromato in "
     "rilievo, scritta intera e ben leggibile." + NO_VERO + CROMO),
    ("Ovale R1, Lamborghina Trattore R1", "1:1", "ovale_trattore_r1",
     "Adesivo ovale orizzontale da cofano di trattore dei primi anni '60: campo diviso in tre fasce orizzontali, azzurra, "
     "bianca e azzurra, bordo sottile bianco e, al centro, la sigla \"R1\" grande in cifre nere spesse e arrotondate. "
     "Grafica piatta da vernice, niente cromo e niente rilievo, un po' consumata sui bordi." + NO_VERO),
    ("Scritta di fianco, Lamborghina Trattore R1", "21:9", "scritta_lamborghina",
     "Scritta dipinta sul fianco del cofano di un trattore dei primi anni '60: la parola \"Lamborghina\" in corsivo a "
     "pennello, azzurra, su una sola riga, con sotto una riga azzurra sottile che parte dalla prima lettera. Solo le "
     "lettere e la riga, senza cofano intorno. Vernice piatta, niente rilievo." + NO_VERO),
    ("Stemma Chia, Chia Riu", "1:1", "chia",         # qui e non fra le marche: là sposterebbe i codici già dati
     "Stemma di una marca di veicoli coreana inventata, marca \"Chia\": ovale orizzontale di plastica nera lucida con bordo "
     "cromato e, al centro, un seme tondo cromato che germoglia con due foglioline; sotto, dentro l'ovale, la parola \"Chia\" "
     "in lettere cromate minuscole e tonde, con la C maiuscola, scritta intera e ben leggibile." + NO_VERO + CROMO),
]


def sezione_v():
    return [dict(nome=nome, formato=fmt, misura=f"--logo {512 if fmt == '21:9' else 256} → Resources/Salento/Marche/{f}.png",
                 testo=desc, coda=CODA_FOTO) for nome, fmt, f, desc in VEICOLI]


SEZIONI = [
    ("A", "Loghi delle auto", "Stemmi delle marche (sul muso e sul serbatoio) e scritte cromate dei modelli.", sezione_a),
    ("H", "Interfaccia", "Logo del gioco, radio, stelle del ricercato, icone delle armi e della mappa, schermate di caricamento.", sezione_h),
    ("I", "Insegne di Galatina", "Un'insegna diversa per ogni negozio. Sono tutte fatte: rifalle solo se una non piace.", sezione_i),
    ("L", "Loghi dei paesi", "Il nome che compare in alto la prima volta che si entra in un paese. Quelli già fatti sono in Resources/Salento/Loghi.", sezione_l),
    ("V", "Grafiche di un veicolo solo", "Targhette e adesivi che stanno su un mezzo solo. Sul modello il posto c'è già: quando arriva l'immagine Claude la monta.", sezione_v),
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
