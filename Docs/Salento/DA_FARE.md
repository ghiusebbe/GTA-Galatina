# Da fare: cosa rende il gioco giocabile bene

Lista da spuntare. Si spunta una voce solo dopo averla **provata in gioco**, non quando il codice è scritto.
Le voci "da verificare" sono ipotesi nate leggendo il codice: prima si prova, poi si decide se c'è lavoro.

Ordine consigliato: prima le basi (1), perché tutto il resto si giudica male finché guida e comandi non sono a posto.

## 1. Le basi che si sentono in ogni secondo

- [ ] **Guida**: auto con peso, derapata controllabile, freno a mano; differenze nette tra Ape, utilitaria e moto
  - Fatto il 13/12/2026, misurato con una prova automatica su rettilineo: spunto e freni. Sportiva 0-100 in 4,3 s (prima 1,7), Cinquino 6,3 s (prima 2,8), Ape 0-50 in 5,2 s, Vespa 0-100 in 8,2 s. Da 50 km/h ci si ferma in 7 m.
  - Il 14/12/2026 l'utente l'ha provata col pad: la guida gli va bene così. Non toccarla senza richiesta.
  - Da guardare solo se torna il discorso: tenuta in curva (ancora "sui binari": a 43 km/h gira in 9 m senza scivolare), derapata col freno a mano, missioni a tempo e inseguimenti con le auto più lente a partire.
- [ ] **Strade**: si va da un paese all'altro senza sbattere contro niente
  - Fatto il 14/12/2026: le strade fra i paesi puntavano al centro e attraversavano l'ultima fascia di case (Galatina–Soleto era murata). Ora `genera_minimappa.py` le aggancia alle uscite vere (Via Soleto a Galatina, Via Galatina a Soleto) e gira attorno a paesi, muri e monumenti. Misurato in gioco ogni 4 m: ingombrati 9 punti su 27.086, tutti a filo di carreggiata.
  - La Masseria Li Ragni (inventata) copriva una via di Soleto: spostata in campagna aperta fra Galatina e Corigliano.
  - Superstrade, 14/12/2026 (`Superstrada.cs`, tracciato in `genera_minimappa.py`): SS101, SS16 e SS274 a due carreggiate, fuori dai paesi, curve da 800 m di raggio in su, 5 svincoli a rombo, 7 cavalcavia. Provati in gioco: corsie e rampe libere, il guard-rail ferma un'auto a 120 km/h fino a 60 gradi, il traffico fa ponte e rampa da solo.
  - Cartelli delle superstrade, 14/12/2026 (`Tools/genera_cartelli.py`): preavviso a 500 m, uscita, ingresso, inizio e fine, distanze in km veri. Da rilanciare dopo `genera_minimappa.py` se cambiano le strade.
  - Strade nuove, 22/12/2026, sessione cloud, **non provate in gioco**: 13 in più (79 km, prima erano 135): le litoranee San Cataldo–Otranto, Gallipoli–Leuca e Porto Cesareo–Porto Selvaggio, e le provinciali Nardò–Galatone, Galatina–Copertino, Soleto–Lecce, Corigliano–Martano–Otranto, Sogliano–Corigliano, Cutrofiano–Casarano, Casarano–Gallipoli, Casarano–Tricase, Maglie–Castro, Castro–Tricase. Ricalcano strade vere; le vecchie non si sono mosse. Provato fuori da Unity col codice della rete stradale: tutti i paesi collegati, 96 viaggi su 253 fra due paesi più brevi di oltre il 10%, nessuno peggiorato. Il codice compila. Da guardare: il cavalcavia sulla SS274 appena fuori Gallipoli, i bivi di Porto Selvaggio e di Castro (sull'altopiano), la discesa a Castro (12%), i passaggi a livello nuovi, le strisce interrotte agli incroci, il tempo di caricamento.
  - Manca: strade per Punta Palascia (820 m dalla più vicina) e per l'uliveto di nonna (485 m).
  - Manca: nei vicoli dei paesi l'1-2% dei punti ha una casa a meno di 1,2 m dal centro della via (Lecce, Galatina, Soleto, Casarano).
- [x] **Campagna solida**: tronchi, massi, muri e siepi fermano auto e persone
  - Fatto il 14/12/2026 (`DettagliCampagna`): collider creati solo attorno al giocatore (circa 280 per volta). Erba, sassi piccoli e cespugli si attraversano apposta.
- [ ] **Telecamera**: segue bene in curva, non entra nei muri dei vicoli stretti, si allarga in velocità
  - Fatto il 13/12/2026, a piedi: con le spalle al muro la telecamera finiva dentro il muro (15 prove su 112 nei vicoli di Galatina), ora 0 su 120. Se è a meno di 45 cm il personaggio sparisce.
  - Manca: la stessa prova in auto nei vicoli, alzare la visuale quando è schiacciata (la testa copre il centro dello schermo), giudicare a mano come segue in curva.
- [ ] **Fluidità**: nessuno scatto entrando in città (Lecce si carica in 11 s e pesa il doppio di Galatina); misurare col Profiler
  - Fatto il 13/12/2026, misurato nell'editor fermi al centro di Lecce: da 48 a 26 ms a fotogramma (da 21 a 38 al secondo), Galatina da 15 a 11 ms. Tolto il secondo passaggio di disegno per le ombre a cascata; balconi e persiane si disegnano solo entro 320 m.
  - Poi, stesso giorno: oltre 320 m ogni riquadro di paese diventa un pezzo unico a tinte piatte (`MeshBatcher.Lontano`), e le scritte delle insegne si disegnano solo da vicino. Pezzi visibili a Lecce da 3450 a 2140, ma il tempo scende poco: da 26 a 24 ms.
  - Poi, stesso giorno: gli arredi a copie (finestre, portali, logge) si disegnano una volta per forma e non una per zona, in zone da 100 m. Lecce da 24 a 20 ms (50 fotogrammi al secondo), Galatina da 11 a 7 ms.
  - Poi, stesso giorno, gli scatti mentre Lecce si carica: il fotogramma peggiore scende da 1,2 s a 0,26 s. Le case nei vuoti di OSM si calcolano a passi (era un passo solo da 1,1 s); le piante per la NavMesh sono a riquadri da 120 m (con una mesh sola i suoi calcoli fermavano la fisica per 0,6 s); muri solidi e smontaggio dei paesi distribuiti su più fotogrammi. Ogni passo sopra i 100 ms ora finisce nel log ("Passo lento").
  - Poi, stesso giorno, viaggio simulato verso Lecce a 90 km/h: c'era uno scatto da 0,29 s ogni 115 m, ovunque, a ogni rifacimento della NavMesh dei pedoni. Con celle da 33 cm invece di 17 è sparito: in 2,5 km il fotogramma peggiore è 166 ms, 3 oltre i 100 ms, nessuno oltre 250. Lecce è pronta 1,3 km prima del centro.
  - Manca: guardare se i pedoni camminano ancora bene nei vicoli stretti con la NavMesh più grossolana; il passo da 0,16 s delle piante per la NavMesh; rifare la prova con un'auto guidata davvero; a Lecce restano 4400 disegni per fotogramma (auto in 15 pezzi l'una, 125 forme di finestra da 500 triangoli); misurare in una build vera e su telefono.
  - Fatto il 14/12/2026, dopo aver guardato l'utente giocare: a Soleto, fuori dall'auto, il gioco crollava a 13-30 fotogrammi. Non era il caricamento ma la fisica: le ruote di circa 70 auto parcheggiate calcolate a ogni passo. Ora le auto vuote e ferme dormono (`Car.Dorme`): stesso punto da 57 a 72 fotogrammi di giorno, da 43 a 51 di notte, e il crollo salendo in auto (18-26) non si è ripresentato. Urto contro un'auto che dorme: si comporta come prima.
- [ ] **Controller**: gamepad per guida, a piedi, menu e mappa
  - Scritto il 13/12/2026 (`Scripts/Core/Comandi.cs`, schema nel README), compila e il gioco parte.
  - Provato dall'utente il 14/12/2026 con un pad tipo PS4: i comandi funzionano tutti. Prima la visuale girava da sola, perché assi e pulsanti PlayStation sono in un altro ordine: ora il tipo di pad si riconosce dal nome. Un pad Xbox vero resta da provare.
  - Scritto il 14/12/2026, da provare: i pannelli (sala slot, bar e briscola, armi, officina a piedi, bacheca, diario) si usano col pad (`Missions/PadMenu.cs`): pulsante giallo, croce o levetta per spostarsi, A/croce per premere, B/cerchio per uscire.
  - Manca: scelta diretta dell'arma, vibrazione. Le scritte delle missioni ("premi {E}") si adattano al pad dal 14/12/2026 (`Comandi.Testo`); da guardare se ne restano nei dialoghi.
- [ ] **Touch**: comandi a schermo per il cellulare (rimandato: deciso il 13/12/2026, per ora non si fa)

## 2. Cose da fare

- [ ] **Combattimento**: mira assistita, coperture, nemici che si spostano e reagiscono (il codice di armi e nemici è molto corto: da verificare)
  - Letto il codice il 14/12/2026: i nemici già si spostano di lato, si accovacciano, sparano a raffiche con pause e ricarica, e mirano peggio se ti muovi. Mancavano mira aiutata e coperture.
  - Fatto lo stesso giorno, la mira aiutata (`PlayerController.AiutoMira`): se il mirino passa vicino a un nemico in vista il colpo va al petto; cono di 2° col mouse, 7° col pad; mai sui passanti, mai attraverso i muri. Provata con un nemico finto (aggancio, muro, passante, danno).
  - Fatto lo stesso giorno, il corpo a corpo (`Ped.Fire`, `Ped.Spingi`): scatto sul bersaglio fino a 1,2 m oltre la portata, chi è colpito arretra (0,45 m col pugno, 1,4 m con calcio e mazza) e per 0,45 s non può rispondere; la serie jab-diretto-calcio riparte dopo 1,2 s di pausa. Provato con un bersaglio finto fermo.
  - Manca: provarla giocando una sparatoria vera (i 7° col pad sono una stima); mirino che cambia colore sul bersaglio; nemici che usano le coperture; aggancio del bersaglio col pad; una rissa vera contro nemici che rispondono; parata o schivata; il danno che arriva all'istante e non quando il pugno tocca.
- [ ] **Polizia**: livelli di ricercato che crescono, posti di blocco, modi chiari per seminarla (cambiare auto, officina, nascondersi)
  - Letto il codice il 14/12/2026: le stelle salgono già coi reati e le Gazzelle inseguono; si seminava solo allontanandosi.
  - Fatto lo stesso giorno (`WantedSystem`): salire su un'altra auto fuori vista (ti riconoscono a 22 m invece di 68, le stelle scendono in metà tempo); riverniciare in officina fuori vista azzera le stelle; da 3 stelle un posto di blocco di traverso 190 m avanti; sotto le stelle c'è scritto come seminarli. Provato chiamando le funzioni in gioco, non con un inseguimento giocato.
  - Manca: un inseguimento vero (il posto di blocco compare in vista? si riesce ad aggirare?); più Gazzelle per blocco; elicottero o chiodi no.
  - Fatto il 14/12/2026, dopo una partita vera: con una stella sola l'agente sparava e uccideva in 5 s; ora ti blocca e ti arresta (`SalentoGame.Arresta`, multa 40 €, rilascio nel paese più vicino). L'auto appena rubata non vale più come "cambiata": una stella durava 10 s. Provato l'arresto in gioco (24 s dal reato, stando fermi); da provare: scappare a piedi dall'agente.
  - La vita risale da sola: dopo 10 s senza danni, 2 punti al secondo.
- [ ] **Attività brevi e frequenti**: consegne con l'Ape, gare tra paesi, pesca, raccolta delle olive
  - Le consegne con l'Ape c'erano già (`SalentoJobs`).
  - Fatto il 14/12/2026, le corse a tempo tra paesi: su ogni mezzo che non sia l'Ape, **L** fa partire una tappa fino a un paese a 1,2-6 km; a ogni arrivo paga e ne parte un'altra. Provato partenza, arrivo, paga e tappa successiva; **il tempo concesso è una stima** (51 km/h di media in linea d'aria nella prova, forse troppo largo).
  - Manca: guidare qualche tappa e tarare il tempo; avversari; pesca; raccolta delle olive.
- [ ] **Treni**: stazioni e binari nei paesi, col treno si va da un paese all'altro pagando
  - Fatto il 14/12/2026 (`Ferrovia.cs`, tracciato in `genera_minimappa.py`, dati in `Tools/sorgenti/ferrovia.json`): 16 stazioni, 76 km di binario, curve da 110 m di raggio in su. Dieci paesi allargati per farci stare la ferrovia vera. Dove una strada incrocia i binari si fa come nella realtà (OpenStreetMap): 30 passaggi a livello, 9 sottopassi, 8 cavalcavia. Provato in gioco il viaggio Galatina–Casarano, le stazioni di Galatina, Soleto, Melpignano e Casarano, e un campione di incroci.
  - Lo stesso giorno i paesi attorno a Galatina sono stati distanziati (`mapPush` in `world.json`): Galatina–Soleto da 130 a 830 m di campagna. I cronometri di 20 missioni sono stati allungati in proporzione.
  - 22/12/2026, sessione cloud, **non provato in gioco**: binari rifatti (`Tools/modelli/binario.py`, `Ferrovia.cs`). Striscia con ghiaia e traversine dipinte, bordi sfrangiati, rotaie arrugginite con la testa lucida; entro 70 m otto moduli 3D a caso con traversine, piastre, sassi ed erbacce. Nei passaggi obliqui dosso, sbarre e linea d'arresto ora seguono il binario. Da guardare: sfarfallii della ghiaia da lontano e dove due binari si uniscono (scalo di Lecce), i moduli in salita, il passaggio più storto (Tricase), Galatina stazione, fluidità.
  - 22/12/2026, sessione cloud, **non provato in gioco**: ponti rifatti (`Viadotti.cs`, `Ferrovia.cs`, `Tools/modelli/ponti.py`). Terrapieni con le scarpate d'erba (muri solo contro la strada di sotto e nei paesi), 14 cavalcavia di cemento con travi, piloni, guard-rail e reti, 8 ponti di ferro per il treno. Corretta la luce dei ponti ferroviari di sbieco (Soleto, Casarano): la spalla entrava nella corsia. Da guardare: auto e traffico che salgono e passano sotto, guard-rail sulle salite, si risale la scarpata a piedi e in auto, erba delle scarpate di giorno e di notte, rete da lontano, ponti nei paesi (Tricase, Galatone, Maglie, Lecce) vicino alle case. Attenzione: le luci in `strade.json` sono state corrette a mano con la formula nuova di `genera_minimappa.py`, perché rilanciarlo oggi cambia anche il tracciato di altre curve.
  - 22/12/2026, sessione cloud, **non provato in gioco**: scalo di Lecce rifatto sui binari veri di OpenStreetMap (`scali` in `Tools/sorgenti/ferrovia.json`). I binari non finiscono più contro le due salite, tornano quelli che il programma cancellava perché il sottopassaggio pedonale era disegnato in superficie, c'è la banchina centrale rialzata con lampioni e panchine, e un tronchino in fondo a ogni binario morto (anche negli altri 9 paesi con binari di servizio). Da guardare: si cammina sulla banchina e ci si sale, lampioni e panchine appoggiati sopra e non affondati, i tronchini girati dal lato giusto, scambi senza sfarfallii, fluidità davanti alla stazione.
  - 22/12/2026, sessione cloud, **non provato in gioco**: stazione vera di Lecce al posto di quella uguale per tutti (`Tools/modelli/stazione_lecce.py`, misure prese da foto e foto aerea). Fabbricato di 159 m con l'orologio, atrio aperto dalle due parti, pensilina di ferro sul binario 1, due banchine a isola col tetto di cemento e una terza con la tettoia azzurra; due binari spostati di 1-2 m, perché quelli di OpenStreetMap correvano dentro le banchine vere. Da guardare: si attraversa l'atrio dal piazzale al binario 1 senza inciampare negli scalini, il punto per prendere il treno (sul binario 1, vicino alla porta), non si passa attraverso colonne e pilastri, il treno fermo non tocca la pensilina, l'atrio non è troppo buio di giorno e di notte si accendono le luci, i pezzi piccoli (cornici, cartelli) che spariscono da lontano, fluidità.
  - Manca: comprare il biglietto col pad, guardare le altre 12 stazioni, guidare sui passaggi a livello, treni che si muovono, rigiocare le missioni a tempo.
- [ ] **Economia**: i soldi comprano cose desiderabili (auto, modifiche in officina, case nei paesi, vestiti)
  - Provata il 14/12/2026 l'officina alla GTA (`OfficinaModShop`): riparazione, 8 vernici, 4 cerchi, alettoni, minigonne, presa d'aria, 3 livelli di motore, assetto e rinforzo: tutte le voci si comprano e i conti tornano. La telecamera ora gira dal lato libero se ha un muro vicino. Manca: provarla guidando con le modifiche montate; l'insegna "Don Mimmo" si legge al contrario vista da un lato.
- [ ] **Missioni varie**: non solo "vai lì, torna qui"; inseguimenti, pedinamenti, fughe, missioni a tempo
- [ ] **Checkpoint a metà missione**: se si fallisce non si rifà tutto
- [ ] **Filmati di calcio veri sul televisore della sala SalentoBet** (i virtualini, come in una sala vera)
  - Scritto il 15/12/2026, il lettore (`Missions/RegiaCalcio.cs`): monta spezzoni brevi a caso seguendo la partita virtuale in evidenza. Chi ha più gol attesi attacca di più, le partite da gol hanno più tiri, parate e angoli, chi perde spinge nel finale, lo spezzone del gol parte perché la palla entri quando cambia il punteggio, poi l'esultanza; prima del fischio il pubblico. Se lo spezzone attacca dalla parte sbagliata si gira a specchio. Senza filmati resta il campo disegnato. Compila (controllo fuori da Unity); acceso il modulo video di Unity nel `manifest.json`.
  - Scritto lo stesso giorno lo strumento che taglia: `Tools/video_calcio.py` legge `Tools/sorgenti/video_calcio/tagli.json` e fa spezzoni da 320x180, 15 fotogrammi al secondo, senza audio (provato con un video finto: circa 30 KB l'uno). Regole e formato in `Tools/sorgenti/video_calcio/LEGGIMI.md`.
  - Fatto il 15/12/2026 dal PC: scaricate con OmniGet due partite intere di dilettanti campani, CC BY 3.0 di VBS - Italia (Monte di Procida-Summa Rionale e Monte di Procida-Afro-Napoli, link in `tagli.json`); tagliati 15 spezzoni (10 azioni, 4 gol con il momento della palla in rete, 1 esultanza larga), 2,5 MB in tutto, col logo VBS cancellato (`"logo"` in `tagli.json`); crediti nel README. Gli originali (811 MB) restano fuori da git: si riscaricano dal link.
  - Aggiunti lo stesso giorno 14 spezzoni da altri tre video CC BY (sintesi di Monte di Procida-Afro-Napoli e Monte di Procida-Quartograd di VBS, Palombara-Nova7 di notte di FLASH SPORT, col tabellone e la striscia di sponsor tagliati via con `"ritaglio"`): 3 parate, 4 tiri finiti senza gol, 2 angoli, 1 fallo, 1 pubblico, 3 azioni. Scartata Mazara-Monreale (TeleIBS): cartelloni di sponsor grandi e leggibili. 29 spezzoni, 3,9 MB.
  - Più avanti: tiri e parate allungati a 10-19 s con tutta l'azione; aggiunti 3 gol (Quartograd 4:20, 5:26, 14:16) e un tiro da Quartograd: 33 spezzoni. Altri candidati da guardare a Quartograd: attacchi lunghi sulla porta di destra a 17:25 e 20:45.
  - Manca: più esultanze larghe (quelle vere sono quasi tutte primi piani) e gli altri gol di Quartograd (dopo il quarto d'ora non cercati); provare in gioco che i filmati partano, che il gol arrivi col punteggio, che lo specchio sia giusto e che a tutto schermo (diretta) si veda bene.

## 3. Il mondo che risponde

- [ ] **Pedoni**: si scansano, si spaventano, litigano
- [ ] **Traffico**: frena, suona il clacson, reagisce agli incidenti
  - Viabilità vera, 15/12/2026 (`Tools/viabilita.py`, `Segnaletica.cs`): sensi unici, svolte vietate, ZTL, stop e precedenze rispettati dal traffico; niente più auto nei vicoli ciechi.
- [ ] **Suono**: motori diversi per veicolo, passi, campane, mare, cicale in campagna (non ci sono file in `Resources/Salento/Audio`: da verificare cosa c'è)
- [ ] **Motivi per esplorare**: oggetti da trovare, punti panoramici, salti, sagre e mercati in giorni diversi
- [ ] **Interni**: pochi ma entrabili (bar, officina, casa di Uccio)
  - Officina fatta il 14/12/2026 (`OfficinaGarage`, luoghi con `"garage": true`): arrivando al volante la serranda si alza, entri, dissolvenza e sei nello stanzone (`Tools/modelli/officina.py`, arredi Poly Haven CC0) dove si apre il menu delle modifiche; uscendo l'auto torna in strada col muso in fuori. Provato a Galatina con l'auto spinta dal test (entrata, menu, uscita, serranda che si richiude); a Gallipoli controllato solo che la porta dia sulla strada. L'officina di Galatina è stata spostata di 9 m: prima dava su un vicolo di 1,6 m. Dentro non si cammina (si esce dal menu). Mancano bar e casa di Uccio.

## 4. Chiarezza

- [ ] **HUD**: rifatta il 14/12/2026 in tre giri (`MissionHUD.DrawStato`). Bocciata la versione alla San Andreas (riquadro dell'arma a rettangoli, carattere Impact, soldi verdi a otto cifre: "orribile"), bocciata quella quasi vuota ("è solo vuota"). Bocciato anche il pannello scuro: la richiesta è "simile a GTA ma fatta bene, non creare tu le icone". Quarta versione: icona dell'arma a sinistra (disegni CC0, crediti in `Resources/Salento/Hud/LEGGIMI.md`, preparati da `Tools/icone_hud.py`), ora, barra rossa della vita, soldi verdi a otto cifre, stelle sotto; carattere Passion One (OFL) col contorno nero; in auto velocità e barretta dello stato. **In attesa del giudizio**. Non fatto: radar tondo (la minimappa resta quadrata).

- [ ] **Percorso sulla minimappa**: la strada fino all'obiettivo, non solo il punto
  - Fatto il 22/12/2026 dal cloud, **da provare in Unity**: linea viola sulla minimappa e sulla mappa grande, per missioni e lavori (`World/Percorso.cs` cerca la strada, `Missions/LineaPercorso.cs` la disegna). In auto rispetta i sensi unici, a piedi prende la via più corta; se si sbaglia strada si rifà da sola. Coi nemici a meno di 150 m non c'è.
  - Segnaposto, 22/12/2026, **da provare in Unity**: sulla mappa grande col clic (col pad A, nel mirino al centro); lo stesso gesto sopra lo spillo lo toglie. La linea viola va lì prima che all'obiettivo. Sparisce quando si arriva e quando comincia una missione o un lavoro; non si salva con la partita.
  - Provato fuori da Unity sulla rete vera (22.618 nodi): 300 percorsi a caso, tutti i migliori possibili; 89 tappe delle missioni, tutte con la strada. Uliveto di nonna e Punta Palascia sono a 485 e 820 m dalla via più vicina: lì la linea si ferma prima.
  - Manca: guardarla giocando (spessore, colore, ritardo in velocità); la strada anche fino all'inizio delle missioni.
- [ ] **Avvisi di fallimento**: si capisce sempre perché una missione è fallita
- [ ] **Primi dieci minuti**: una missione iniziale che insegna guida, mappa e telefonino senza muri di testo
- [ ] **Salvataggio automatico** dopo ogni missione
- [ ] **Ripresa veloce** dopo la morte o l'arresto

## 5. Tecnica

- [ ] **Memoria degli script**: 1,3 GB riservati dalla generazione del mondo e mai restituiti; su cellulare è il problema numero uno
- [x] **Controllo partita a Unity appena aperto**: rifatto il 13 dicembre 2026, OK con 3483 MB (soglia 5500). I 5700 MB di prima erano l'editor aperto da molte partite
- [ ] **Shader del terreno su cellulare**: è diventato pesante, va misurato su un telefono
- [ ] **Auto lontane e immagini dei personaggi** (22/12/2026, fatto dal cloud: **da provare in Unity**)
  - Oltre i 40 m ogni veicolo diventa un pezzo solo con un materiale (le livree due o tre), al posto di una ventina di pezzi e quasi trenta materiali: in media da 12.100 a 2.600 triangoli (`Core/AutoLontana.cs`, `Tools/veicoli_lontani.py`). Lampeggianti e luci di stop si vedono anche da lontano.
  - Immagini dei personaggi: 512 per volti e vestiti di chi parla, 256 per la folla e per rilievi e riflessi. Tutte caricate, da circa 250 a 53 MB (conto a tavolino).
  - Da fare sul PC: aprire Unity (reimporta 379 immagini), menu "Veicoli: estrai le texture dai modelli", giro di misura a Lecce e confronto con i numeri qui sotto; guardare se si nota il cambio delle auto a 40 m, di giorno, di notte e con una Gazzella che insegue.
- [ ] **Lecce**: 862 MB di mesh contro i 527 di Galatina; alleggerire o caricare a pezzi
- [ ] **Da fare alla prossima sessione dal PC** (servono Unity e le misure; deciso con l'utente il 15/12/2026)
  1. [x] **Filtro PS2**: fatto il 15/12/2026, la camera disegna direttamente a 480 righe. Scheda video da 10,0 a 9,2 ms a Lecce (circa -10%); sul PC i fotogrammi al secondo non cambiano perché il limite è il processore.
  2. [x] **Contatore fotogrammi (F3) e giro di misura** (menu Salento): fatti il 15/12/2026. Misure a paese caricato, Full HD, editor: Lecce 65 fps (processore 14 ms, disegno 7 ms, scheda video 9 ms, 1800 SetPass, 10 milioni di triangoli, 410 ombre), Galatina 75, mare 117, campagna 173. Il peso vero è il **caricamento di un paese**: arrivando a Lecce 19 s a 16 fps (SalentoWorld.Update 47 ms a fotogramma, Lampioni.Update 10 ms perché rifà la mesh dei lampioni mentre il paese cresce). **Sistemato lo stesso giorno**: lampioni rifatti una volta sola a paese finito, piante della NavMesh, posti auto, griglia delle carreggiate e svuotamento delle mesh fatti a pezzi. Arrivando a Lecce a 90 km/h (giro di misura): fotogramma peggiore da 207 a 89 ms, scatti sopra 100 ms da 6 a 0.
  3. **Passaggio a URP**, solo se i numeri dicono che serve ancora, su un ramo a parte. Controllo fatto leggendo il codice il 15/12/2026:
     - da riscrivere: gli shader `Mondo`, `Terreno`, `Lontano` e `Mare` (in `Resources/Salento/`), e il filtro PS2 (in URP non esiste più `OnRenderImage`; si usa la scala di risoluzione di URP);
     - 8 script chiedono lo shader `Standard` (diventerebbe rosa): `LandmarkBuilder`, `BillboardGenerator`, `SalentoAtmosphere`, `Stemmi`, `Telefonino`, `Weapons`, `SalaSlotInterno`, `MissionMarker`; meglio passarli a `Salento/Mondo`;
     - quasi sicuramente vanno così: `Particella`, `Scritta`, `LampCorona`, `LuceSemaforo` (guardare solo la nebbia), gli shader Unlit/Sprites, nebbia, luce ambiente e sole impostati dal codice;
     - 189 modelli FBX/GLB: materiali da convertire col Render Pipeline Converter di Unity;
     - alla fine l'utente apre il gioco e controlla che non ci sia niente di rosa e che luci e lampioni siano uguali a prima.

## 6. Mondo: cose lasciate a metà

- [ ] **Chiesette che mancano**: OpenStreetMap le segna con un punto solo, nel gioco al loro posto c'è un isolato di case. Trovate il 14/12/2026 con le foto aeree: Galatina (Santa Rita, San Pantaleone), Nardò (San Giuseppe, San Giovanni Battista), Lecce (San Filippo Smaldone, Trinità dei Pellegrini), Otranto (Immacolata). Di Galatina manca anche la conferma della facciata delle chiese minori: da chiedere all'utente.
- [ ] **Muretti dei campi**: prima erano solo dipinti sul terreno, piatti da vicino
  - Scritti il 22/12/2026 in una sessione cloud, **non provati in gioco**. `MurettiCampi.cs` posa i pezzi di `Muretto.cs` sui confini lunghi dei campi e attorno alle contrade, a tratti di 25-65 m con i varchi; solo attorno alla camera (nuclei con collisione fino a 190 m, pietre fino a 80 m), più lontano resta la riga dipinta negli stessi punti. Niente muri entro 6 m da strade e binari, nei paesi ed entro 75 m dai luoghi fuori paese.
  - Fuori da Unity il codice gira: circa 130 pezzi di pietra in vista in media, 250 al massimo. Non misurati il taglio sul terreno e la creazione dei collider.
  - Da guardare: scatti guidando veloce in campagna (una zona nuova per fotogramma: se si sentono, collider in un job); in salita i pezzi seguono il terreno; dai campi si riesce sempre a uscire in macchina; si scavalcano a piedi. I nemici non li conoscono (la NavMesh non ha i muretti, nemmeno quelli delle strade).
- [ ] **Bordi delle strade**: muretti, guard-rail e tratti aperti
  - Scritto il 22/12/2026 in una sessione cloud, **non provato in gioco** (il codice compila con le librerie di Unity 6000.6.3). Prima c'era il muretto su tutti e due i lati di quasi ogni strada, con un varco di 6 m ogni tanto. Ora 57 km di muretto, 7 km di guard-rail (più le superstrade) e il 60% dei bordi libero. Aperte quasi del tutto: Copertino–Porto Cesareo, Lecce–San Cataldo, in buona parte Casarano–Maglie.
  - Posizioni vere da OpenStreetMap e DBT Puglia (`Tools/bordi_veri.py`), dove ci sono: le mappe ne segnano solo una parte, il resto lo completa `Tools/bordi_strade.py`. Per cambiare quanto è murata una strada: campo `muretti` (0-1) in `world.json`, poi `python3 Tools/bordi_strade.py`.
  - Da guardare: le pietre combaciano col nucleo e non spariscono di colpo a 80 m; in salita i pezzi seguono il terreno; il guard-rail ferma l'auto e i capi scendono a terra; i fotogrammi sulla litoranea e sulla Galatina–Soleto; si esce davvero nei campi.
- [ ] **Paesi coi dati veri**: larghezza delle vie, marciapiedi, verde, alberi e muri
  - Scritto il 22/12/2026, **non provato in gioco**: `dettagli_citta.py` è passato sui 18 paesi che non l'avevano (prima tutte le vie erano larghe 7 m inventati). Muri di cinta in tufo invece che in pietra a secco. Tolto il prato che copriva l'asfalto delle vie nuove.
  - Da guardare: Lecce e Gallipoli, se nelle vie strette si passa ancora in auto e se i muri nuovi chiudono qualche passaggio; il tempo di caricamento di Lecce (1.500 muri in più).
- [x] **`genera_minimappa.py` non dà più gli stessi tracciati**: con i muri nuovi dei paesi, rifare tutto da capo sposterebbe ferrovia, SS101, Galatina–Maglie e Nardò–Gallipoli fino a 580 m. Dal 22/12/2026 le strade già in `strade.json` restano ferme e si tracciano solo quelle che mancano; `--da-capo` le rifà tutte (poi vanno rilanciati `genera_rilievo.py`, `bordi_strade.py` e `genera_cartelli.py`, e le strade vanno riprovate). La minimappa è stata ridisegnata, con le larghezze vere delle vie.
- [ ] **Campagna piena** (vigne, orti, serre, pannelli, casolari, fichi d'India, pali della luce...)
  - Fatta il 22/12/2026 in una sessione cloud e poi adattata ai campi irregolari (`Colture.cs`), **non provata in gioco** (il codice compila con le librerie di Unity 6000.6.3; fuori da Unity: circa 190.000 triangoli in vista di solito, 355.000 al massimo).
  - Da guardare: fotogrammi in campagna (F3); le auto passano dai varchi; casolari in pendenza; vigne e serre non toccano i muretti.
- [ ] **Campi a scacchiera**: griglia regolare da 160 m, dall'alto si nota
  - Rifatti il 22/12/2026 in una sessione cloud, **non provati in gioco** (il C# compila; lo shader è stato compilato e disegnato fuori da Unity, e i suoi confini coincidono con quelli del C#). Contrade irregolari orientate come la strada più vicina, divise in strisce e in campi da 0,4 a 1,7 ettari, vicini a quelli veri del DBT Puglia; ulivi in file parallele al campo; stradelle bianche fra certe contrade (solo disegnate). Alberi: circa quanti prima.
  - Da guardare: errori dello shader `Salento/Terreno` in Console (se c'è, il terreno diventa rosa); i fotogrammi in campagna; dall'elicottero o dalla mappa, se il disegno convince; se le stradelle finiscono male contro strade e paesi.
  - Le formule stanno in due posti che devono restare uguali: `Scripts/World/Campi.cs` e la funzione `campi` di `Terreno.shader`.
- [ ] **Castro**: blocco di tufo dietro al castello
- [ ] **Leuca**: piazza lastricata in pendio dietro al faro
- [ ] **Isolati grandi**: il centro resta un tetto unico (le terrazze coprono solo la fascia dietro le facciate)
- [ ] **Rilievo vero**: gobbe e solchi sono solo colore, le facce del terreno restano piane da 25 m
- [ ] **Riva e porti**: la terra dei paesi di mare finiva di netto nell'acqua, i porti erano un molo finto con quattro scatole
  - Scritti il 22/12/2026 in una sessione cloud, **non provati in gioco** (il C# compila e la geometria è stata costruita e guardata fuori da Unity). `Riva.cs`: scogli, spiagge, banchine e massi che scendono in acqua, con la schiuma. `Porti.cs`: 14 modelli di barca, pontili, bitte, fanali, scogliere, nei posti letti da OpenStreetMap e dalla foto aerea 2023. A nuoto si risale a riva, dalla barca si sbarca (`Core/Ped.cs`, `Core/Boat.cs`).
  - Da guardare: Porto di Gallipoli, Otranto, Leuca, Castro: fotogrammi al secondo con tutte le barche in vista; errori dello shader `Salento/Schiuma` in Console; si risale dall'acqua su spiaggia, scogli e banchina; la barca con cui si parte galleggia libera ed esce dal porto; ci si siede al posto giusto; il molo di Castro ora è intero.
  - Da guardare: Approdo della Zinzulusa a Castro (moletto di pietra con tre gozzi), l'unico pezzo mai visto nemmeno in immagine.
- [ ] **Gallipoli vecchia**: il cerchio del paese tagliava l'isola a metà
  - Scritta il 22/12/2026 in una sessione cloud, **non provata in gioco**. L'isola c'è tutta (`lobi` in `world.json`: un secondo cerchio), con gli isolati veri del DBT, su un pianoro a 7-14 m chiuso dalle mura (`Mura.cs`, `Tools/terrapieni.py`): porto, castello e spiaggia della Purità stanno in basso.
  - Da guardare: salire in auto dal castello alla città; la rampa a piedi dalla Purità; che non si cada attraverso il suolo o le mura lungo il bordo; che i passanti camminino sul pianoro e non dentro il muro; che le auto del traffico non finiscano giù; il tempo di caricamento arrivando a Gallipoli.
  - Manca: modelli veri di cattedrale di Sant'Agata, ponte del Seicento e mercato del pesce (oggi edifici generici).
- [ ] **Isolati in salita**: un isolato intero stava a una quota sola e a valle un muraglione copriva portoni e vetrine (via De Pace a Gallipoli, Castro)
  - Scritto il 22/12/2026 in una sessione cloud, **non provato in gioco** (il C# compila; i paesi sono stati costruiti fuori da Unity col codice vero e guardati). `OsmTownBuilder.Gradoni`: 462 isolati in 12 paesi diventano file di case, ognuna alla sua quota, con il muro in comune liscio. Castro ha quasi il doppio dei triangoli di prima.
  - Da guardare: fotogrammi al secondo e tempo di caricamento a Castro; si entra nei negozi di via De Pace; nessuna fessura fra una casa e l'altra.
- [ ] **Otranto vecchia**: sul porto le case sono alte 5-6 piani perché l'altezza vera comprende i bastioni, che nel gioco mancano. Servono le mura, come a Gallipoli (`Tools/terrapieni.py`)
- [ ] **Nardò**: innestare la Guglia dell'Immacolata dettagliata (`nardo_guglia_immacolata` nello script) nella piazza
- [ ] **Castello di Gallipoli**: scegliere la versione
- [ ] **Paesi non ricontrollati** dopo le ultime modifiche: Copertino e Corigliano (fossati), Torre San Giovanni e Porto Cesareo (scoglio a quota bassa)
