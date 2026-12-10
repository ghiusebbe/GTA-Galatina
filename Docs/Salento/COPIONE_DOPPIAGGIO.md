# Copione di doppiaggio — *Lu Mussu te la Taranta*

Copione di tutte le battute del gioco, rigenerato dalle missioni con `python3 Tools/genera_copione.py`.

- **Parte 1:** missioni principali (capitoli 1–6, 20 missioni — 454 battute)
- **Parte 2:** missioni secondarie (138 battute)
- **Parti 3–6:** Uccio fuori missione, pedoni e automobilisti, nemici e alleati, piazza e Radio Norma (108 battute)
- **Parte 7:** forme dialettali da confermare prima di registrare

**Totale:** **700 battute.** Il carattere di ogni voce è in `Docs/Salento/VOCI.md`.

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

| Voce | Battute nelle missioni | Zona / Registro | Come recitarla |
|---|---:|---|---|
| **Uccio** | 193 | Italiano di Torino, scappa il galatinese | Spiritoso, autoironico; si ferma nei momenti veri |
| **Ninetta** | 81 | Italiano veloce (radio), qualche parola griko | Rapida, pratica, impaziente |
| **Mesciu Ninu** | 55 | Gallipoli | Poche parole, pause, umorismo asciutto e amaro |
| **Zio Cosimo** | 54 | Galatina | Caldo, minimizza, svia sul cibo |
| **Ottavio Scrascia** | 27 | Lecce | Cortese, caldo; più è pericoloso più parla piano |
| **Nonna Tetta** | 23 | Galatina | Lenta, ordini brevi, ricordi come risposte |
| **Gino** | 22 | Galatina | Forte, allegro, una frase vera di passaggio |
| **Maresciallo Greco** | 18 | Galatina, registro da caserma | Calmo, stanco, onesto |
| **Padre Vito** | 14 | Italiano colto, cadenza salentina | Ironia secca, prudente, mai predica |
| **Don Totò** | 9 | Copertino (Arneo) | Dignitoso, stanco, amaro |
| **Esattore** | 8 | Lecce | Falsa educazione, commenta i danni come il meteo |
| **Don Mimmo** | 7 | Galatina | Appassionato di motori, parla dei pezzi come di persone |
| **Lu Scarpone** | 5 | Lecce | Sbrigativo, sospettoso |
| **Uomo di Scrascia** | 4 | Lecce | Strafottente |
| **Esattore giovane** | 3 | Lecce | Annoiato, legge tutto dal telefono, parla troppo |
| **Avv. Carrozzo** | 3 | Lecce, registro alto | Altezzoso, poi panico |
| **La sposa** | 2 | Italiano da influencer | Sempre in diretta, eccitata anche dalle disgrazie |
| **Radio Norma** | 2 | Italiano (speaker notturno) | Voce impastata, battute da radio di notte |
| **Il corriere** | 2 | Gallipoli / Nardò | Spaccone, sgasa e sfotte |
| **Radio Grecìa** | 2 | Italiano (speaker) | Tono da notiziario |
| **Barista Gino** | 2 | Galatina | Forte, allegro |
| Personaggi delle secondarie (pellegrina, turisti, falegname, ladri...) | 56 | Ognuno col dialetto del suo paese | Vedi colonna zona |

---

## PARTE 1 — Missioni principali (capitoli 1–6)

> Generata da `Tools/genera_copione.py`: le battute sono **alla lettera** quelle dei JSON in `Assets/Salento/Resources/Salento/missions/`. Per cambiare una battuta si cambia il JSON e si rigenera.
> Dove `it` è «—» la battuta è già in italiano.

### Capitolo 1 — Galatina

#### `c1_01_lu_ritornu` — *Il ritorno* (*Lu ritornu*)

> Uccio torna a Galatina da Torino, senza lavoro e senza soldi. Lo zio Cosimo dice che va tutto bene. La vetrina della pasticceria dice un'altra cosa.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_01_01_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Prontu? Uccio? Sinti tie? | Pronto? Uccio? Sei tu? | Urla nel telefono come se fosse una radio |
| `c1_01_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio, mi hai chiamato tu. | — | Stanco del viaggio |
| `c1_01_03_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | E ce sacciu iu ci rispunde! Addu sinti? | E che ne so io chi risponde! Dove sei? | Al telefono. Caldo, minimizza, svia sul cibo |
| `c1_01_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Stazione. Ho noleggiato una Pandora. Diciannove euro al giorno. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_05_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Diciannove euro?! Te venìa a pigghiare iu. | Diciannove euro?! Venivo a prenderti io. | Al telefono. Scandalizzato |
| `c1_01_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Col camioncino, zio? Arrivavamo per la festa. Quella dell'anno prossimo. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_07_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Ieni a la putéa, ca t'aggiu fattu na sorpresa. | Vieni in negozio, che ti ho fatto una sorpresa. | Al telefono. Cambia tono, troppo allegro |
| `c1_01_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio. La sorpresa è la vetrina? | — | Fermo davanti al vetro rotto |
| `c1_01_09_zio_cosimo` | Zio Cosimo | Galatina | Ce vetrina? Ah, quista. Nienti, nienti. Ventu. | Che vetrina? Ah, questa. Niente, niente. Vento. | Liquida la cosa con la mano |
| `c1_01_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Il vento. Con un mattone dentro. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_11_zio_cosimo` | Zio Cosimo | Galatina | Ventu forte. Quist'annu tira forte. | Vento forte. Quest'anno tira forte. | Guarda altrove |
| `c1_01_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Sì, ho visto. Tira pure i mattoni. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_13_zio_cosimo` | Zio Cosimo | Galatina | Fatte vidire... Madonna, quantu si' sciupatu! A Turinu ce mangiati, la nebbia? | Fatti vedere... Madonna, quanto sei sciupato! A Torino cosa mangiate, la nebbia? | Lo afferra per le braccia, sincero |
| `c1_01_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lavoravo in un call center, zio. Non in miniera. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_15_zio_cosimo` | Zio Cosimo | Galatina | E mo'? | E adesso? | Caldo, minimizza, svia sul cibo |
| `c1_01_16_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mo' l'hanno spostato in Albania. Pure il capo. Dice che si trova benissimo. | — | Ironico, ma gli brucia |
| `c1_01_17_zio_cosimo` | Zio Cosimo | Galatina | Visti? Se ne vannu tutti e stannu tutti bonu. Restamu nui, cu lu ventu. | Visto? Se ne vanno tutti e stanno tutti bene. Restiamo noi, col vento. | Ride, ma non è una battuta |
| `c1_01_18_esattore` | Esattore | Lecce | Mesciu Cosimu! Bonasira. Uh, la vetrina. Ce peccatu. | Mastro Cosimo! Buonasera. Uh, la vetrina. Che peccato. | Gentilissimo, finto |
| `c1_01_19_esattore` | Esattore | Lecce | Lu ventu, eh? Brutta bestia lu ventu, quist'annu. | Il vento, eh? Brutta bestia il vento, quest'anno. | Falsa educazione, commenta i danni come il meteo |
| `c1_01_20_esattore_giovane` | Esattore giovane | Lecce | Allora... De Paolis Cosimo, pasticceria. Quota luminarie: duemila. | Allora... De Paolis Cosimo, pasticceria. Quota luminarie: duemila. | Legge dal telefono, annoiato, come un impiegato |
| `c1_01_21_esattore_giovane` | Esattore giovane | Lecce | Più la vetrina, ca quiddha la facimu nui... cioè, la rifacimu nui. | Più la vetrina, che quella l'abbiamo fatta noi... cioè, la rifacciamo noi. | Si accorge tardi di cosa ha detto |
| `c1_01_22_esattore` | Esattore | Lecce | Chiudi lu telefonu, ca cunti troppu. | Chiudi il telefono, che parli troppo. | Senza girarsi |
| `c1_01_23_zio_cosimo` | Zio Cosimo | Galatina | Simana ca ene. Ve lu giuru su la crema. | La settimana prossima. Ve lo giuro sulla crema. | Supplica, poi si vergogna |
| `c1_01_24_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Duemila euro per due lampadine? | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_25_esattore` | Esattore | Lecce | Lampadine? Carusu, quiddha è arte. Ènenu de la Germania pe' le luminarie. | Lampadine? Ragazzo, quella è arte. Vengono dalla Germania per le luminarie. | Offeso, quasi sincero |
| `c1_01_26_esattore` | Esattore | Lecce | Tie de addu ieni? | Tu da dove vieni? | Falsa educazione, commenta i danni come il meteo |
| `c1_01_27_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Torino. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_28_esattore` | Esattore | Lecce | Ah, lu Nord. Allora capisci de economia. Quistu è indottu. | Ah, il Nord. Allora capisci di economia. Questo è indotto. | Falsa educazione, commenta i danni come il meteo |
| `c1_01_29_uccio` | Uccio | Italiano di Torino, scappa il galatinese | A Torino lo chiamano estorsione. Ma lì fa freddo, sono pessimisti. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_30_esattore_giovane` | Esattore giovane | Lecce | Cumpà, ma è veru ca a Turinu a la pizza ne mintenu l'ananas? | Compare, ma è vero che a Torino sulla pizza ci mettono l'ananas? | Curiosità genuina, fuori luogo |
| `c1_01_31_uccio` | Uccio | Italiano di Torino, scappa il galatinese | No. Quello è... lascia stare. | — | Si arrende |
| `c1_01_32_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio, entra dentro. Il negozio è chiuso. Pure per il vento. | — | Calmo. È il punto di non ritorno |
| `c1_01_33_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Ma a Turinu ce faciai, lu call center o lu pugile? | Uccio! Ma a Torino che facevi, il call center o il pugile? | Senza fiato, metà paura metà orgoglio |
| `c1_01_34_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Otto ore al giorno con gente che ti urla addosso. Impari a sfogarti. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_35_zio_cosimo` | Zio Cosimo | Galatina | Mannaggia... mo' tòrnanu cu li cumpari. | Mannaggia... adesso tornano con gli amici. | Caldo, minimizza, svia sul cibo |
| `c1_01_36_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Duemila euro, zio. E tu paghi? | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_37_zio_cosimo` | Zio Cosimo | Galatina | Pàcanu tutti. Lu barbiere, lu farmacista, lu fiuraru. Puru lu prete, pe' le luci de la prucessione. | Pagano tutti. Il barbiere, il farmacista, il fioraio. Anche il prete, per le luci della processione. | Elenca come fosse normale |
| `c1_01_38_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E il vigile? | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_39_zio_cosimo` | Zio Cosimo | Galatina | Lu vigile è lu cugnatu de unu de quiddhi. | Il vigile è il cognato di uno di quelli. | Stanco, normale |
| `c1_01_40_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ah. Azienda a conduzione familiare. | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_41_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E chi non paga? | — | Asciutto; ironico solo quando è a disagio |
| `c1_01_42_zio_cosimo` | Zio Cosimo | Galatina | ...Ventu. | ...Vento. | Indica la vetrina. Pausa |
| `c1_01_43_zio_cosimo` | Zio Cosimo | Galatina | Trasi, ca te fazzu nu pasticciottu. Cautu. | Entra, che ti faccio un pasticciotto. Caldo. | Torna allegro di colpo |

#### `c1_02_pasticciotti` — *Pasticciotti caldi* (*Pasticciotti cauti*)

> Le consegne del mattino in motorino: il Bar Sport, poi nonna Tetta. In tempo, perché la crema non aspetta.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_02_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Sùsite! Ete tardu! | Uccio! Alzati! È tardi! | Entra urlando |
| `c1_02_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio... sono le sei e quaranta. | — | Mezzo addormentato |
| `c1_02_03_zio_cosimo` | Zio Cosimo | Galatina | Appuntu! Lu ragioniere a le sette, se nu tene lu pasticciottu, se mette a cuntare de politica. | Appunto! Il ragioniere alle sette, se non ha il pasticciotto, si mette a parlare di politica. | Caldo, minimizza, svia sul cibo |
| `c1_02_04_zio_cosimo` | Zio Cosimo | Galatina | E ciuvieddhri lu ole sentire. | E nessuno lo vuole sentire. | Sbrigativo, già pensa ai vassoi |
| `c1_02_05_zio_cosimo` | Zio Cosimo | Galatina | Quisti a lu Bar Sport, quisti a la nonna. Va chianu cu lu motorinu, ca ete de lu cumpare. | Questi al Bar Sport, questi alla nonna. Vai piano col motorino, che è del compare. | Caldo, minimizza, svia sul cibo |
| `c1_02_06_zio_cosimo` | Zio Cosimo | Galatina | ...Ma fusci. | ...Ma corri. | Subito dopo, serissimo |
| `c1_02_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Piano ma veloce. Tipo le Sud Est, ma al contrario. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_08_gino` | Gino (al telefono) | Galatina | Uccio! È veru ca sì turnatu? Me l'à dittu la cugnata de lu barbiere. | Uccio! È vero che sei tornato? Me l'ha detto la cognata del barbiere. | Al telefono, gridando sopra il rumore del bar |
| `c1_02_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ciao Gino. Sono arrivato ieri sera. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_10_gino` | Gino (al telefono) | Galatina | Ieri sira! E iu lu sacciu stamatina! Quistu paese se ne sta scìa a pùttane, Uccio. | Ieri sera! E io lo so stamattina! Questo paese sta andando a rotoli, Uccio. | Al telefono. Offeso davvero |
| `c1_02_11_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Gino, la cognata del barbiere è più veloce di WhatsApp. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_12_gino` | Gino (al telefono) | Galatina | Porta li pasticciotti, ca quai lu ragioniere già sta cunta de li dazi. | Porta i pasticciotti, che qui il ragioniere sta già parlando dei dazi. | Al telefono. Forte, allegro, una frase vera di passaggio |
| `c1_02_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Arrivo, arrivo. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_14_gino` | Gino | Galatina | Uccioooo! Lu turinese! Fatte vidire! Ce ài, la barba de lu filosofu? | Uccioooo! Il torinese! Fatti vedere! Che hai, la barba del filosofo? | Braccia al cielo, a tutto il bar |
| `c1_02_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ciao Gino. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_16_gino` | Gino | Galatina | «Ciao Gino». Dieci anni e «ciao Gino». Quantu stai? Na simana? | «Ciao Gino». Dieci anni e «ciao Gino». Quanto resti? Una settimana? | Imita la voce di Uccio |
| `c1_02_17_gino` | Gino | Galatina | Tutti dìcenu na simana. Poi se fannu la villa a Santa Maria e nu li vidi cchiui. | Tutti dicono una settimana. Poi si fanno la villa a Santa Maria e non li vedi più. | Forte, allegro, una frase vera di passaggio |
| `c1_02_18_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Con la liquidazione del call center, Gino, a Santa Maria mi compro un ombrellone. Usato. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_19_gino` | Gino | Galatina | Ragionie'! Lu vidi quistu? Quistu è l'Uccio ca rumpìu lu vitru de la scola cu lu pallone! | Ragioniere! Lo vedi questo? Questo è l'Uccio che ruppe il vetro della scuola col pallone! | Al bar intero |
| `c1_02_20_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Era già rotto. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_21_gino` | Gino | Galatina | Sì, sì. Comu la vetrina de zìuta. | Sì, sì. Come la vetrina di tuo zio. | Abbassa la voce di colpo, una frase vera |
| `c1_02_22_gino` | Gino | Galatina | ...Tranquillu. Quai nu sape mai nienti ciuvieddhri. Ete specialità de lu paese, comu lu pasticciottu. | ...Tranquillo. Qui non sa mai niente nessuno. È una specialità del paese, come il pasticciotto. | Torna allegro, ma ha detto quello che doveva |
| `c1_02_23_nonna_tetta` | Nonna Tetta | Galatina | Uccio! Fatte vidire... sì, sinti tie. Tieni lu nasu de sìrata. Purtroppu. | Uccio! Fatti vedere... sì, sei tu. Hai il naso di tuo padre. Purtroppo. | Lo squadra, secca |
| `c1_02_24_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Grazie, nonna. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_25_nonna_tetta` | Nonna Tetta | Galatina | Assèttate. Mangia. | Siediti. Mangia. | Lenta, ordini brevi, ricordi come risposte |
| `c1_02_26_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Nonna, sono le sette di mattina. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_27_nonna_tetta` | Nonna Tetta | Galatina | E allora? A Turinu de matina ce mangiati? Lu cornettu vacante? | E allora? A Torino la mattina cosa mangiate? Il cornetto vuoto? | Con disprezzo sincero |
| `c1_02_28_uccio` | Uccio | Italiano di Torino, scappa il galatinese | ...Sì. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_29_nonna_tetta` | Nonna Tetta | Galatina | Vacante. | Vuoto. | Una parola sola, disgustata |
| `c1_02_30_uccio` | Uccio | Italiano di Torino, scappa il galatinese | È light, nonna. Ripieno di aria torinese. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_31_nonna_tetta` | Nonna Tetta | Galatina | Mangia. | Mangia. | Non ride |
| `c1_02_32_nonna_tetta` | Nonna Tetta | Galatina | Quannu era piccinna, a Santu Paulu purtavanu le tarantate. Ballavanu tre giorni. | Quando ero piccola, a San Paolo portavano le tarantate. Ballavano tre giorni. | Cambia tono, lenta, guarda lontano |
| `c1_02_33_nonna_tetta` | Nonna Tetta | Galatina | E tuttu lu paese sunava cu iddhe. Nu le lassavanu sule. | E tutto il paese suonava con loro. Non le lasciavano sole. | Lenta, ordini brevi, ricordi come risposte |
| `c1_02_34_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Nonna... perché me lo racconti? | — | Capisce che c'è qualcosa sotto |
| `c1_02_35_nonna_tetta` | Nonna Tetta | Galatina | Lu ziu tou nu sta bonu, Uccio. Nu te lu dice. Ma nu sta bonu. | Tuo zio non sta bene, Uccio. Non te lo dice. Ma non sta bene. | Piano. È il cuore della scena |
| `c1_02_36_nonna_tetta` | Nonna Tetta | Galatina | ...Mangia, ca se freddà. | ...Mangia, che si fredda. | Chiude il discorso, secca |

#### `c1_02b_gli_ulivi` — *L'ulivo che brucia* (*Fòcu a l'ulivetu*)

> C'è fumo nell'uliveto del nonno, quello con gli alberi seccati dalla Xylella. Qualcuno ha fretta di farli sparire.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_02b_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! À chiamatu Ucciu... no, l'atru Ucciu, quiddhu de la campagna. | Uccio! Ha chiamato Uccio... no, l'altro Uccio, quello della campagna. | Col telefono ancora in mano |
| `c1_02b_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Quanti Uccio ci sono in questo paese? | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_03_zio_cosimo` | Zio Cosimo | Galatina | Quattru, cu tie. | Quattro, con te. | Caldo, minimizza, svia sul cibo |
| `c1_02b_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Dovremmo numerarci. Io sono Uccio quattro. Quello di Torino. Quello sfigato. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_05_zio_cosimo` | Zio Cosimo | Galatina | Dice ca nc'è fumu a l'ulivetu de lu nonnu. | Dice che c'è fumo nell'uliveto del nonno. | Caldo, minimizza, svia sul cibo |
| `c1_02b_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ma sono secchi da anni. La Xylella. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_07_zio_cosimo` | Zio Cosimo | Galatina | Appuntu. Ad agostu l'ulivi secchi pìgghianu focu sulu quannu sèrve a quarchedunu. | Appunto. Ad agosto gli ulivi secchi prendono fuoco solo quando serve a qualcuno. | Caldo, minimizza, svia sul cibo |
| `c1_02b_08_zio_cosimo` | Zio Cosimo | Galatina | Pija lu camioncinu. E nu fare lu fessu. | Prendi il camioncino. E non fare il fesso. | Gli lancia le chiavi |
| `c1_02b_09_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Uccio, la seconda nu trase. Usa la terza. | Uccio, la seconda non entra. Usa la terza. | Al telefono, si è appena ricordato |
| `c1_02b_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E la quarta? | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_11_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | ...La quarta nu nc'è. | ...La quarta non c'è. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c1_02b_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Come non c'è? | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_13_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Quarant'anni ca camina senza. Camina puru osci. | Quarant'anni che cammina senza. Cammina anche oggi. | Al telefono, orgoglioso |
| `c1_02b_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ok. Vado a spegnere un incendio in terza. Mi sento molto pompiere. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_15_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Oh! Ma ci sinti? Quai è proprietà privata! | Oh! Ma chi sei? Qui è proprietà privata! | Strafottente |
| `c1_02b_16_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Appunto. È di mio nonno. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_17_uomo_di_scrascia` | Uomo di Scrascia | Lecce | ...Ah. E lu nonnu sape ca stamu facimu la bonifica? Simu de la ditta. | ...Ah. E il nonno sa che stiamo facendo la bonifica? Siamo della ditta. | Improvvisa |
| `c1_02b_18_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Bonifica. Con la tanica di benzina. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_19_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Bonifica ecologica. A modu nosciu. | Bonifica ecologica. A modo nostro. | Strafottente |
| `c1_02b_20_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Cumpà, fatte nu giru, pìgghiate nu gelatu. Quai stamu fatiandu. | Compare, fatti un giro, prenditi un gelato. Qui stiamo lavorando. | Strafottente |
| `c1_02b_21_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Il gelato lo prendo dopo. La bonifica la faccio io. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_22_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Hanno lasciato un cartello. «Parco Agrivoltaico San Paolo. Energia pulita per un Salento pulito». | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_23_zio_cosimo` | Zio Cosimo | Galatina | Pulitu, sì. Prima lu brùcianu, poi lu pulìscenu. | Pulito, sì. Prima lo bruciano, poi lo puliscono. | Caldo, minimizza, svia sul cibo |
| `c1_02b_24_zio_cosimo` | Zio Cosimo | Galatina | ...Santu Paulu. Ci hannu misu puru lu santu. | ...San Paolo. Ci hanno messo pure il santo. | Amaro |
| `c1_02b_25_zio_cosimo` | Zio Cosimo | Galatina | Lu nonnu chiantàu quiddhi arberi quannu nascisti tie. Dicìa: a trent'anni l'ulive suntu de Uccio. | Il nonno piantò quegli alberi quando sei nato tu. Diceva: a trent'anni le olive sono di Uccio. | Gli scappa, dolce |
| `c1_02b_26_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ho trentadue anni, zio. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_27_zio_cosimo` | Zio Cosimo | Galatina | E l'ulive nu ci suntu cchiui. | E le olive non ci sono più. | Pausa |
| `c1_02b_28_zio_cosimo` | Zio Cosimo | Galatina | Vane da Padre Vito. Iddhu sape de ci ete la terra a Galatina. Iddhu e Diu. | Vai da Padre Vito. Lui sa di chi è la terra a Galatina. Lui e Dio. | Caldo, minimizza, svia sul cibo |

#### `c1_03_san_paolo` — *La cappella di San Paolo* (*Lu santu de le tarante*)

> Dalla parrocchia è sparito il registro delle terre. Padre Vito non accusa nessuno, ma sa dov'è: alla Masseria Li Ragni, dove stanotte si sposa un'influencer.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_03_01_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Uccio De Paolis. L'ultima volta che sei entrato qui avevi dieci anni e hai rotto un candelabro. | — | Senza alzare gli occhi, divertito |
| `c1_03_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Era già rotto, padre. | — | Pronto, da bambino colto in fallo |
| `c1_03_03_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Certo. Come la vetrina di tuo zio. A Galatina le cose si rompono da sole. Un miracolo continuo. | — | Secco |
| `c1_03_04_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Hanno rubato il registro delle terre della parrocchia. Confini, eredità, mezza Galatina. Anche i vostri ulivi. | — | Torna serio |
| `c1_03_05_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | La settimana scorsa Scrascia voleva la cappella per una sfilata di abiti da sposa. Gli ho detto no. | — | Calmo |
| `c1_03_06_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Due giorni dopo il registro è sparito. Sarò malizioso io. | — | Alza le spalle |
| `c1_03_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E dov'è? | — | Asciutto; ironico solo quando è a disagio |
| `c1_03_08_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Alla Masseria Li Ragni. Stasera si sposa una con un milione di follower e zero parenti invitati. | — | Sottovoce, guardandosi intorno |
| `c1_03_09_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Io non ti ho detto niente. Io qui confesso, non denuncio. | — | Ironia secca, prudente, mai predica |
| `c1_03_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E se dopo vengo a confessarmi, padre? Facciamo prima. | — | Asciutto; ironico solo quando è a disagio |
| `c1_03_11_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Vai, Uccio. | — | Non raccoglie, lo benedice con lo sguardo |
| `c1_03_12_la_sposa` | La sposa | Italiano da influencer | Ragazzi, aspettate, c'è uno nella suite! Guys, un ladro al mio matrimonio! | — | Telefono in mano, voce da diretta, eccitatissima |
| `c1_03_13_la_sposa` | La sposa | Italiano da influencer | No, non fermatelo! Prima la diretta! Mandate i cuoricini! | — | Felice, è il giorno più bello della sua vita |
| `c1_03_14_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | ...Non ti chiedo come hai fatto. | — | Guarda il registro, poi Uccio |
| `c1_03_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Meglio, padre. | — | Col fiatone, mezzo sorriso |
| `c1_03_16_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Mia nipote mi ha mandato il video. Non so cosa sia un like, ma dice che ne hai tanti. | — | Ironia secca, prudente, mai predica |
| `c1_03_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ottantamila, padre. A Torino in dieci anni ne ho fatti dodici. Undici erano dello zio. | — | Asciutto; ironico solo quando è a disagio |
| `c1_03_18_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio De Paolis? Ottavio Scrascia. No, nu chiudire. Nu suntu de lu call center. | Uccio De Paolis? Ottavio Scrascia. No, non chiudere. Non sono del call center. | Al telefono. Cordiale, come un vecchio amico |
| `c1_03_19_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Peccato. Con quelli almeno so come si chiude la chiamata. | — | Asciutto; ironico solo quando è a disagio |
| `c1_03_20_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Ài rovinatu nnu matrimoniu de centumila euro. Ma la diretta à fattu dò milioni. Lu sponsor è cuntentu. | Hai rovinato un matrimonio da centomila euro. Ma la diretta ha fatto due milioni. Lo sponsor è contento. | Al telefono. Ride piano, sincero |
| `c1_03_21_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Chi le ha dato questo numero? | — | Asciutto; ironico solo quando è a disagio |
| `c1_03_22_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Carusu, a Galatina li numeri li tegnu tutti. Puru quiddhu de zìuta. | Ragazzo, a Galatina i numeri li ho tutti. Anche quello di tuo zio. | Al telefono. Dolce |
| `c1_03_23_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Crai passa te l'ufficiu. Cuntamu de fatìa. E de lu debitu de zìuta. | Domani passa in ufficio. Parliamo di lavoro. E del debito di tuo zio. | Al telefono. Pausa prima del debito |
| `c1_03_24_uccio` | Uccio | Italiano di Torino, scappa il galatinese | ...Che debito? | — | Gelato |
| `c1_03_25_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Ah. Nu te l'à dittu. | Ah. Non te l'ha detto. | Al telefono. Quasi dispiaciuto: è la battuta più cattiva |
| `c1_03_26_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Porta nu pasticciottu, crai. Iu lu pigghiu senza zuccheru. | Porta un pasticciotto, domani. Io lo prendo senza zucchero. | Al telefono. Leggero, chiude e riattacca |
| `c1_03_27_uccio` | Uccio | Italiano di Torino, scappa il galatinese | ...Il pasticciotto senza zucchero. Questo è davvero un criminale. | — | Da solo, col telefono in mano |

### Capitolo 2 — Soleto, Melpignano, Corigliano, Cutrofiano (Grecìa)

#### `c2_01_guglia` — *La notte dei diavoli* (*La notte de li diauli*)

> Il primo incarico per Scrascia: a mezzanotte, sotto la Guglia di Soleto, «convincere» una giornalista di Radio Grecìa a smettere di fare domande. Ma Lu Scarpone ha mandato anche qualcun altro.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_01_01_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio! Puntuale. Me piace. Lu turinese è puntuale. | Uccio! Puntuale. Mi piace. Il torinese è puntuale. | Al telefono. Caldo, soddisfatto |
| `c2_01_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mi ha detto mezzanotte sotto la Guglia. Sono le undici e cinquantotto. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_03_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bravu. Mo' rria na carusa. Scrive pe' na radio. Face troppe dumande. | Bravo. Adesso arriva una ragazza. Scrive per una radio. Fa troppe domande. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E io cosa devo fare? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_05_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Nienti de male. Cuntali. Spiegali ca le dumande fannu male a la salute. | Niente di male. Parlale. Spiegale che le domande fanno male alla salute. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Alla salute di chi? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_07_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | ...A la soa, Uccio. Ieu stau benissimu. | ...Alla sua, Uccio. Io sto benissimo. | Al telefono. Ride piano |
| `c2_01_08_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | E nu la tuccare, eh. Nui simu gente perbene. Pe' l'atre cose ci suntu l'atri. | E non toccarla, eh. Noi siamo gente perbene. Per le altre cose ci sono gli altri. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Quali altri? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_10_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bonanotte, Uccio. | Buonanotte, Uccio. | Al telefono. Riattacca |
| `c2_01_11_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Primo giorno di lavoro e già niente straordinari. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_12_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Sei tu il nuovo di Scrascia? Quello del matrimonio. Due milioni di visualizzazioni. | — | Arriva veloce, mani in tasca, per niente spaventata |
| `c2_01_13_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Io con la radio ne faccio trecento. Quattrocento se accendono la casa di riposo. | — | Rapida, pratica, impaziente |
| `c2_01_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mi hanno detto di parlarti. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_15_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Parlami. Hai tre minuti, poi chiudo il pezzo sull'assessore Malafronte. | — | Rapida, pratica, impaziente |
| `c2_01_16_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | La sai la leggenda? La Guglia l'hanno alzata i diavoli in una notte. | — | Rapida, pratica, impaziente |
| `c2_01_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Me la raccontava la nonna. Con molta più paura. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Il parco solare di Scrascia, uguale. In una notte. Permessi firmati da Malafronte alle quattro del mattino. Di domenica. | — | Elenca, sempre più veloce |
| `c2_01_19_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ecco: devo dirti di smettere con le domande. L'ho detto. Possiamo andare a dormire? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tu sì. Quelli invece non mi sa che sono venuti a parlare. Girati. | — | Calma, guarda oltre la spalla di Uccio |
| `c2_01_21_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Gira a destra. No, l'altra destra. | — | In macchina, col fiatone |
| `c2_01_22_uccio` | Uccio | Italiano di Torino, scappa il galatinese | C'è una destra sola. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_23_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | In Grecìa no. Qui pure le strade parlano due lingue. | — | Rapida, pratica, impaziente |
| `c2_01_24_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Chi erano quelli? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_25_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Gente di Lu Scarpone. Raccoglie voti per Scrascia. Un pieno di benzina, una preferenza. | — | Rapida, pratica, impaziente |
| `c2_01_26_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E Scrascia ha mandato pure me. Perché? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_27_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tu sei quello che si vede. Loro sono quelli che non si vedono. Benvenuto in azienda. | — | Rapida, pratica, impaziente |
| `c2_01_28_uccio` | Uccio | Italiano di Torino, scappa il galatinese | A Torino almeno avevo un contratto. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_29_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Qui il contratto è uno sguardo. Vale finché non abbassi gli occhi. | — | Rapida, pratica, impaziente |
| `c2_01_30_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Bello. Lo metto su LinkedIn. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_31_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Efcharistò. In griko vuol dire grazie. | — | Rapida, pratica, impaziente |
| `c2_01_32_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Prego. In torinese vuol dire «ma cosa sto facendo». | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_33_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Resta dentro, Uccio. Mi servono occhi da Scrascia. Lavori per lui e per me. | — | Rapida, pratica, impaziente |
| `c2_01_34_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Due stipendi? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_35_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uno. E non è il mio. | — | Già se ne va |

#### `c2_02_pizzica` — *Tarantate a gettone* (*Pizzica e tamburrieddhi*)

> Scrascia organizza la festa di Melpignano per la TV e ha messo Uccio a gestire le comparse: tarantate a cinquanta euro e il pranzo. Intanto Lu Scarpone compra voti con i pieni di benzina, e Ninetta vuole il suo quaderno.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_02_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Allora, capo delle comparse. Com'è la squadra? | — | Rapida, pratica, impaziente |
| `c2_02_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Dodici tarantate. Cinquanta euro e il pranzo. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Due sono Erasmus di Valencia. Una mi ha chiesto se il ragno è compreso nel prezzo. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E l'altra? | — | Rapida, pratica, impaziente |
| `c2_02_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Se può ballare con le cuffiette. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | La pizzica è nata per curare un veleno. Stasera la vendono in prima serata, tra due pubblicità di materassi. | — | Amara, senza fermarsi |
| `c2_02_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Lu Scarpone è vicino al palco. Ha un quaderno: nomi, voti, pieni di benzina. Lo voglio. | — | Rapida, pratica, impaziente |
| `c2_02_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E come glielo prendo? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_09_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Sei del giro. Vai a salutarlo. Poi improvvisa. | — | Rapida, pratica, impaziente |
| `c2_02_10_lu_scarpone` | Lu Scarpone | Lecce | Ohu! Lu turinese de la diretta! Ce te serve? Na preferenza, nu pienu. | Ehi! Il torinese della diretta! Che ti serve? Una preferenza, un pieno. | Da imbonitore, braccia larghe |
| `c2_02_11_lu_scarpone` | Lu Scarpone | Lecce | Doi preferenze: pienu e lavaggiu. Tre: te portu puru la bombola a casa. | Due preferenze: pieno e lavaggio. Tre: ti porto anche la bombola a casa. | Sbrigativo, sospettoso |
| `c2_02_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Bel quaderno. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_13_lu_scarpone` | Lu Scarpone | Lecce | Quistu? Ete la Bibbia, carusu. Ci nu stae quai intra, nu vota. | Questo? È la Bibbia, ragazzo. Chi non sta qui dentro, non vota. | Sbrigativo, sospettoso |
| `c2_02_14_lu_scarpone` | Lu Scarpone | Lecce | ...Ma tie pecché lu sta guardi? | ...Ma tu perché lo stai guardando? | Sospettoso di colpo |
| `c2_02_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mi piace la calligrafia. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_16_lu_scarpone` | Lu Scarpone | Lecce | La calligrafia. Lu turinese. Carusi! Cquài! Quistu face troppe dumande! | La calligrafia. Il torinese. Ragazzi! Qua! Questo fa troppe domande! | Urla, indietreggia |
| `c2_02_17_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Trecentoquaranta nomi. Mezzo consiglio comunale. Due sagrestani. Un vigile. | — | Sfoglia, incredula e divertita |
| `c2_02_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | ...E tua zia Filomena di Noha. | — | Rapida, pratica, impaziente |
| `c2_02_19_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zia Filomena? Per un pieno? Non ha nemmeno la macchina! | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Per una bombola del gas. A novembre fa freddo. | — | Rapida, pratica, impaziente |
| `c2_02_21_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mi aveva detto che votava per «quello bello». | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E chi era quello bello? | — | Rapida, pratica, impaziente |
| `c2_02_23_uccio` | Uccio | Italiano di Torino, scappa il galatinese | ...Malafronte. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_24_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Ecco. | — | Rapida, pratica, impaziente |

#### `c2_02b_radio_pirata` — *Radio libera* (*La voce de la Grecìa*)

> Il ripetitore di Radio Grecìa è stato sabotato. Riaccendilo sotto la Guglia e difendi Ninetta mentre legge in diretta i nomi del quaderno.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_02b_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Hanno tagliato il cavo del ripetitore sotto la Guglia. Stasera leggo il quaderno in diretta, o domani lo bruciano. | — | Rapida, pratica, impaziente |
| `c2_02b_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Quanti ascoltatori? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_03_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Trecento. Quattrocento con la casa di riposo. E la casa di riposo vota tutta. | — | Seria, è un dato elettorale |
| `c2_02b_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Prendi l'Alfa. Io scaldo la voce. | — | Rapida, pratica, impaziente |
| `c2_02b_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Una radio che va in onda solo se uno di Torino guida come un pazzo. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Benvenuto nel servizio pubblico. | — | Rapida, pratica, impaziente |
| `c2_02b_07_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, una cosa. Non toccare l'autoradio dell'Alfa. | — | Al telefono. Rapida, pratica, impaziente |
| `c2_02b_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Perché? | — | Rapida, pratica, impaziente |
| `c2_02b_09_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | È sintonizzata su Radio Norma. Se la cambi, il proprietario se ne accorge. | — | Al telefono. Rapida, pratica, impaziente |
| `c2_02b_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E chi è il proprietario? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_11_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | ...Guida, Uccio. | — | Al telefono. Chiude subito |
| `c2_02b_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Perfetto. Guido un'auto di non so chi per salvare la libertà di stampa. Lo zio sarebbe fiero. Poi mi chiederebbe se ho mangiato. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_13_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Buonasera Grecìa. Stasera niente musica. Stasera leggiamo nomi. | — | Voce da radio, calda e lentissima |
| `c2_02b_14_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Chi ha venduto il voto per un pieno di benzina si metta comodo. Chi l'ha venduto per una bombola, pure. Sono tanti. | — | Rapida, pratica, impaziente |
| `c2_02b_15_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Primo nome: assessore Malafronte. Lui non ha venduto niente. Lui comprava. | — | Rapida, pratica, impaziente |
| `c2_02b_16_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uccio... è uscita l'agenzia. Il Prefetto ha sciolto il consiglio comunale di Galatina. Infiltrazioni. | — | Legge dal telefono, le tremano le mani |
| `c2_02b_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Sciolto tipo... finito? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tipo diciotto mesi di commissaria da Roma. Poi si rivota. | — | Rapida, pratica, impaziente |
| `c2_02b_19_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E Scrascia? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Ha già mandato un comunicato. «Piena fiducia nella magistratura». | — | Rapida, pratica, impaziente |
| `c2_02b_21_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E ha offerto il rinfresco alla commissaria. | — | Rapida, pratica, impaziente |
| `c2_02b_22_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Pasticciotti? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_23_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Senza zucchero. | — | Rapida, pratica, impaziente |

#### `c2_03_cava` — *Materiale inerte* (*Petra e veleni*)

> Scrascia mette alla prova Uccio: un carico di «materiale inerte» da portare di notte alla cava di pietra. Sotto il futuro parco solare si interra qualcosa che di inerte non ha niente.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_03_01_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio, fiju miu. Na fatìa facile facile. Nu caricu de materiale inerte a la cava. Stanotte. | Uccio, figlio mio. Un lavoro facile facile. Un carico di materiale inerte alla cava. Stanotte. | Al telefono. Paterno |
| `c2_03_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Inerte tipo? | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_03_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Terra, Uccio. Terra. Petre. Cose ca nu se mòvenu. | Terra, Uccio. Terra. Pietre. Cose che non si muovono. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c2_03_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E perché di notte? | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_05_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Pe' rispettu de la gente ca dorme. Ieu tegnu nu core, Uccio. | Per rispetto della gente che dorme. Io ho un cuore, Uccio. | Al telefono. Quasi commosso da sé stesso |
| `c2_03_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Materiale inerte. Alle quattro e mezza di notte. | — | Rapida, pratica, impaziente |
| `c2_03_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ha detto che è terra. Per rispetto della gente che dorme. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_08_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E i ragazzi che caricano, li hai visti? | — | Rapida, pratica, impaziente |
| `c2_03_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Con le maschere antigas. Ho pensato che fosse per la polvere. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_10_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uccio. | — | Rapida, pratica, impaziente |
| `c2_03_11_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lo so. | — | Pausa. Lo sa |
| `c2_03_12_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Se è quello che penso, prendi il furgone e portalo via. Con tutto il carico. | — | Rapida, pratica, impaziente |
| `c2_03_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E se è terra davvero? | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_14_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Allora ti offro un caffè e chiedo scusa a Scrascia. In diretta. | — | Rapida, pratica, impaziente |
| `c2_03_15_radio_norma` | Radio Norma | Italiano (speaker notturno) | Radio Norma, la radio che ti tiene sveglio. Sono le quattro e trentuno. | — | Speaker notturno, voce impastata |
| `c2_03_16_radio_norma` | Radio Norma | Italiano (speaker notturno) | Se sei sveglio a quest'ora, o sei fornaio, o stai facendo qualcosa che non devi. | — | Voce impastata, battute da radio di notte |
| `c2_03_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | ...Fornaio. Diciamo fornaio. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Fusti. Amianto, oli esausti, roba d'ospedale. Li interrano sotto il parco agrivoltaico. | — | Senza fiato, con la torcia |
| `c2_03_19_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Energia pulita sopra. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Veleno sotto. È il modello di business. | — | Rapida, pratica, impaziente |
| `c2_03_21_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Adesso Scrascia sa che sono con te. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Benvenuto dalla parte sbagliata. Si sta stretti, ma si respira. | — | Rapida, pratica, impaziente |
| `c2_03_23_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mi devi un caffè, comunque. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_24_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Perché? | — | Rapida, pratica, impaziente |
| `c2_03_25_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Avevi ragione. Mi sarebbe piaciuto avere torto. | — | Piano, stanco |

### Capitolo 3 — Lecce e Copertino

#### `c3_01_barocco` — *Barocco e carte bollate* (*Carte e barocco*)

> Nello studio dell'Avv. Carrozzo, a Lecce, ci sono gli atti con cui Scrascia compra gli uliveti secchi. Rubali e scappa per i vicoli del barocco. Le firme dei venditori nascondono una sorpresa.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_01_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Lo studio di Carrozzo è lì sopra. Avvocato, consulente, mediatore. E cugino del vescovo, dice lui. | — | Rapida, pratica, impaziente |
| `c3_01_02_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Compra uliveti secchi a mille euro l'ettaro. Li rivende a Scrascia per il parco solare a duecentomila. | — | Rapida, pratica, impaziente |
| `c3_01_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ottimo margine. | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Non fare il torinese. | — | Rapida, pratica, impaziente |
| `c3_01_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | All'una chiude per pranzo. Un avvocato leccese non salta il pranzo nemmeno per la Cassazione. | — | Rapida, pratica, impaziente |
| `c3_01_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E se oggi digiuna? | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Allora è morto qualcuno. Controlla che non sia lui. | — | Rapida, pratica, impaziente |
| `c3_01_08_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Ohè! Ce faci cu quiddhe carte? Suntu riservate! | Ehi! Che fai con quelle carte? Sono riservate! | Entra col tovagliolo ancora al collo |
| `c3_01_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | La credevo a pranzo, avvocato. | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_10_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Ieu? Aggiu turnatu pe' lu pasticciottu ca m'aggiu scurdatu! E trovu nu latru! | Io? Sono tornato per il pasticciotto che avevo dimenticato! E trovo un ladro! | Offeso soprattutto per il pranzo interrotto |
| `c3_01_11_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Mo' chiamu li carabinieri... No. Megghiu de no. Carusi! Cquài! | Ora chiamo i carabinieri... No. Meglio di no. Ragazzi! Qua! | Ci ripensa a metà frase |
| `c3_01_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Avvocato, il pasticciotto glielo lascio. Le carte no. | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_13_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Guarda le firme. Questo venditore è morto nel 2019. Questo nel 2021. | — | Rapida, pratica, impaziente |
| `c3_01_14_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E questo non risulta nemmeno nato. | — | Rapida, pratica, impaziente |
| `c3_01_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Un uliveto venduto da uno mai nato. Che talento. | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_16_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Scrascia compra la terra dai morti, Uccio. | — | Rapida, pratica, impaziente |
| `c3_01_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Certo. Sono gli unici che non gli dicono mai di no. | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uno però l'ha detto. Stamattina. In radio. | — | Sorride, ha una notizia |

#### `c3_02_il_prestanome` — *Il morto che cammina* (*Lu muertu ca camina*)

> Don Totò, contadino di Copertino, è vivo, ma per l'anagrafe è morto da tre anni: Carrozzo l'ha fatto «defunto» per vendere la sua terra. Ora i sicari vogliono mettere in pari il certificato. Portalo al Castello di Copertino.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_02_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Don Totò, contadino di Copertino. Morto nel 2023, dicono gli atti. | — | Rapida, pratica, impaziente |
| `c3_02_02_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Stamattina ha chiamato in radio per lamentarsi del tempo. | — | Rapida, pratica, impaziente |
| `c3_02_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Un morto che si lamenta del tempo. | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | È un contadino. Si lamentano del tempo anche da morti. | — | Rapida, pratica, impaziente |
| `c3_02_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Si nasconde nella bottega della cartapesta. Gli uomini di Carrozzo vogliono rendere vero il certificato. | — | Rapida, pratica, impaziente |
| `c3_02_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E io? | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tu lo porti via. Vivo. Possibilmente. | — | Rapida, pratica, impaziente |
| `c3_02_08_don_tot` | Don Totò | Copertino (Arneo) | Tie sinti quiddhu de la radio? Iu suntu muertu de tre anni. Pe' lu Comune. | Tu sei quello della radio? Io sono morto da tre anni. Per il Comune. | Stanco, dignitoso, tra le statue |
| `c3_02_09_don_tot` | Don Totò | Copertino (Arneo) | Nu me rriva la pensione, nu pozzu vindere l'ulive, nu pozzu votare. Sulu le bollette me rrìvanu. | Non mi arriva la pensione, non posso vendere le olive, non posso votare. Solo le bollette mi arrivano. | Anziano incredulo, quasi divertito |
| `c3_02_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Le bollette arrivano pure ai morti. È l'unica cosa che funziona in Italia. | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_11_don_tot` | Don Totò | Copertino (Arneo) | E moi quisti òlenu cu lu fazzu daveru. | E ora questi vogliono che lo faccia davvero. | Asciutto, senza paura |
| `c3_02_12_don_tot` | Don Totò | Copertino (Arneo) | Va chianu, vagnone. | Vai piano, ragazzo. | Anziano incredulo, quasi divertito |
| `c3_02_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Tranquillo, Don Totò. Il certificato ce l'ha già, non serve fare la prova. | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_14_don_tot` | Don Totò | Copertino (Arneo) | A la mia età de quiddhu nu se scherza. | Alla mia età di quello non si scherza. | Serio, non arrabbiato |
| `c3_02_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Scusi. | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_16_don_tot` | Don Totò | Copertino (Arneo) | Trent'anni aggiu zappatu quiddha terra. E na firma me l'à luata. | Trent'anni ho zappato quella terra. E una firma me l'ha tolta. | Guarda fuori dal finestrino |
| `c3_02_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Gliela ridiamo, Don Totò. E le facciamo pure un certificato di nascita nuovo. La facciamo rinascere giovane. | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_18_don_tot` | Don Totò | Copertino (Arneo) | Basta cu me fannu vivu. Giòvane nu serve. | Basta che mi facciano vivo. Giovane non serve. | Quasi sorride |
| `c3_02_19_don_tot` | Don Totò | Copertino (Arneo) | Lu Comune m'à fattu muertu, e moi lu Comune nu nc'è cchiùi. Ci me face turnare vivu? | Il Comune mi ha fatto morto, e ora il Comune non c'è più. Chi mi fa tornare vivo? | Anziano incredulo, quasi divertito |
| `c3_02_20_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Una commissaria da Roma. Dicono che sia brava a resuscitare la gente. Servono tre moduli e una marca da bollo. | — | Asciutto; ironico solo quando è a disagio |
| `c3_02_21_don_tot` | Don Totò | Copertino (Arneo) | Aggiu aspettatu tre anni. Aspettu n'atru picca. | Ho aspettato tre anni. Aspetto un altro po'. | Calmo |

#### `c3_03_vendetta_ragno` — *La vendetta del Ragno* (*La vendetta de lu Ragnu*)

> Scrascia scopre chi gli ha rubato gli atti e manda i suoi in Piazza San Pietro. Difendi zio Cosimo e la pasticceria. Poi Scrascia telefona, e parla di tuo padre.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_03_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Ànu telefunatu. Stanotte ènenu a la pasticceria. Dìcenu ca è pe' tie. | Uccio! Hanno telefonato. Stanotte vengono alla pasticceria. Dicono che è per te. | Agitato, col grembiule |
| `c3_03_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Chi ha telefonato? | — | Asciutto; ironico solo quando è a disagio |
| `c3_03_03_zio_cosimo` | Zio Cosimo | Galatina | Nu nùmeru privatu. Ma tenìa na voce gentile. Quiddhi gentili suntu li peggiori. | Un numero privato. Ma aveva una voce gentile. Quelli gentili sono i peggiori. | Caldo, minimizza, svia sul cibo |
| `c3_03_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio, chiuditi dentro e stai giù. | — | Asciutto; ironico solo quando è a disagio |
| `c3_03_05_zio_cosimo` | Zio Cosimo | Galatina | E la crema? Aggiu la crema sul focu! | E la crema? Ho la crema sul fuoco! | Caldo, minimizza, svia sul cibo |
| `c3_03_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio! | — | Asciutto; ironico solo quando è a disagio |
| `c3_03_07_zio_cosimo` | Zio Cosimo | Galatina | Va bonu, va bonu. Stutu lu focu. | Va bene, va bene. Spengo il fuoco. | Brontola rientrando |
| `c3_03_08_zio_cosimo` | Zio Cosimo | Galatina | ...Mo' rria lu ventu, eh? | ...Adesso arriva il vento, eh? | Dalla porta, mezzo sorriso, ha paura |
| `c3_03_09_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Lu furnu! Nu me sparati a lu furnu! | Uccio! Il forno! Non mi sparate al forno! | Urla da dentro il negozio |
| `c3_03_10_zio_cosimo` | Zio Cosimo | Galatina | Suntu sanu, Uccio. Suntu sanu. | Sto bene, Uccio. Sto bene. | Seduto per terra, sotto shock |
| `c3_03_11_zio_cosimo` | Zio Cosimo | Galatina | Sessant'anni de lu nonnu, sta putéa... | Sessant'anni del nonno, questa bottega... | Caldo, minimizza, svia sul cibo |
| `c3_03_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | La rimettiamo a posto, zio. A Torino ho montato tre armadi Ikea da solo. Uno è ancora in piedi. | — | Asciutto; ironico solo quando è a disagio |
| `c3_03_13_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bonasira, Uccio. Bella serata, eh? Galatina de notte pare na cartolina. | Buonasera, Uccio. Bella serata, eh? Galatina di notte sembra una cartolina. | Al telefono. Rilassato |
| `c3_03_14_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | T'aggiu datu fatìa. Sordi. Rispettu. E tie me rrubbi le carte e le porti a na radio ca la sèntenu quattrucentu cristiani. | Ti ho dato lavoro. Soldi. Rispetto. E tu mi rubi le carte e le porti a una radio che la sentono quattrocento persone. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c3_03_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Trecento. Quattrocento con la casa di riposo. | — | Asciutto; ironico solo quando è a disagio |
| `c3_03_16_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Ah, scherzi. Comu sìrata. Iddhu puru scherzava. Poi disse no, e se ne scìu. | Ah, scherzi. Come tuo padre. Anche lui scherzava. Poi disse no, e se ne andò. | Al telefono. La voce si raffredda |
| `c3_03_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mio padre? Cosa c'entra mio padre? | — | Asciutto; ironico solo quando è a disagio |
| `c3_03_18_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Dumanda a Caddhripuli. Dumanda a Mesciu Ninu. Iddhu se ricorda tuttu, quannu nu è mbriacu. | Chiedi a Gallipoli. Chiedi a Mastro Nino. Lui si ricorda tutto, quando non è ubriaco. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c3_03_19_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Saluti a zìuta. E dìcili ca lu pasticciottu, ieu, lu pigghiu sempre senza zuccheru. | Saluti a tuo zio. E digli che il pasticciotto, io, lo prendo sempre senza zucchero. | Al telefono. Gentilissimo. Riattacca |

### Capitolo 4 — Gallipoli e Porto Selvaggio

#### `c4_01_mesciu_ninu` — *Le bionde di Mesciu Ninu* (*Le bionde de Mesciu Ninu*)

> A Gallipoli Mesciu Ninu, ex contrabbandiere, conosceva il padre di Uccio. Prima di raccontare vuole il mercato del pesce libero dagli esattori di Scrascia, che ora affitta case vacanza a diciassette persone per volta.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_01_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tie sinti lu fiju de Pascali. | Tu sei il figlio di Pasquale. | Senza girarsi, aggiusta una rete |
| `c4_01_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Come lo sa? | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tieni la stessa faccia ca facìa iddhu quannu nu li piacìa quarcosa. | Hai la stessa faccia che faceva lui quando qualcosa non gli piaceva. | Lo guarda a lungo |
| `c4_01_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lei conosceva mio padre? | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tre anni intra a nu motoscafu, iu e iddhu. | Tre anni dentro un motoscafo, io e lui. | Poche parole, pause, ride delle cose gravi |
| `c4_01_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Te cuntu tuttu. Ma prima, nu piacìre. | Ti racconto tutto. Ma prima, un favore. | Poche parole, pause, ride delle cose gravi |
| `c4_01_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ovviamente. Qui niente è gratis, neanche i ricordi. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | A lu mercatu ci suntu l'esattori de Scrascia. Mo' affitta case a li turisti: diciassette cristiani intra na casa pe' nove. | Al mercato ci sono gli esattori di Scrascia. Ora affitta case ai turisti: diciassette persone in una casa per nove. | Poche parole, pause, ride delle cose gravi |
| `c4_01_09_mesciu_ninu` | Mesciu Ninu | Gallipoli | E lu pizzu lu pàcanu li piscaturi. Pe' lu «decoro». | E il pizzo lo pagano i pescatori. Per il «decoro». | Sputa la parola |
| `c4_01_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E lei perché non li caccia da solo? | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_11_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ci li caccio iu, tòrnanu. Ci li cacci tie, se ricòrdanu la faccia. | Se li caccio io, tornano. Se li cacci tu, si ricordano la faccia. | Poche parole, pause, ride delle cose gravi |
| `c4_01_12_mesciu_ninu` | Mesciu Ninu | Gallipoli | Bravu. Pari sìrata. Puru cu le mani. | Bravo. Sembri tuo padre. Anche con le mani. | Poche parole, pause, ride delle cose gravi |
| `c4_01_13_mesciu_ninu` | Mesciu Ninu | Gallipoli | Anni Novanta. Iu e Pascali purtavamu le bionde cu lu motoscafu. Pe' lu patre de Scrascia. | Anni Novanta. Io e Pasquale portavamo le sigarette col motoscafo. Per il padre di Scrascia. | Poche parole, pause, ride delle cose gravi |
| `c4_01_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mio padre faceva il contrabbandiere? | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Contrabbandiere ete na parola brutta. Nui facìamu... logistica. | Contrabbandiere è una parola brutta. Noi facevamo... logistica. | Serissimo |
| `c4_01_16_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Logistica. Tipo Amazon, ma col motoscafo e senza recensioni. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_17_mesciu_ninu` | Mesciu Ninu | Gallipoli | Na notte lu vecchiu Scrascia ulìa cu purtamu armi. No sigarette. Armi. | Una notte il vecchio Scrascia voleva che portassimo armi. Non sigarette. Armi. | Smette di ridere |
| `c4_01_18_mesciu_ninu` | Mesciu Ninu | Gallipoli | Sìrata disse no. Na parola sula. La simana dopu partìu pe' Turinu. | Tuo padre disse no. Una parola sola. La settimana dopo partì per Torino. | Poche parole, pause, ride delle cose gravi |
| `c4_01_19_uccio` | Uccio | Italiano di Torino, scappa il galatinese | A me ha sempre detto che era partito per la fabbrica. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_20_mesciu_ninu` | Mesciu Ninu | Gallipoli | Puru pe' quiddhu. Ma quai, pe' dire no, tocca cu parti. | Anche per quello. Ma qui, per dire no, devi partire. | Lento |
| `c4_01_21_mesciu_ninu` | Mesciu Ninu | Gallipoli | Sabatu Scrascia face sbarcare quarcosa a Portu Sarvaggiu. Pe' sapire l'ura, tocca cu vinci na cursa. | Sabato Scrascia fa sbarcare qualcosa a Porto Selvaggio. Per sapere l'ora, devi vincere una corsa. | Poche parole, pause, ride delle cose gravi |
| `c4_01_22_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Una corsa. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_23_mesciu_ninu` | Mesciu Ninu | Gallipoli | Contru lu corriere sou. Iddhu tene l'ura. | Contro il suo corriere. Lui ha l'ora. | Poche parole, pause, ride delle cose gravi |

#### `c4_01b_corsa_molo` — *Scommesse sul molo* (*La cursa de la notte*)

> Gara clandestina notturna in Alfa Remo 157 contro il corriere di Scrascia, che ogni notte porta a Nardò gli incassi degli affitti in nero. Se vinci, ti dice l'ora dello sbarco.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_01b_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu corriere ete quiddhu cu la catenina d'oro. Ogni sira porta l'incassi de l'affitti a Nardò. | Il corriere è quello con la catenina d'oro. Ogni sera porta gli incassi degli affitti a Nardò. | Poche parole, pause, ride delle cose gravi |
| `c4_01b_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Scummessa: ci vinci tie, te dice l'ura de lu sbarcu. | Scommessa: se vinci tu, ti dice l'ora dello sbarco. | Poche parole, pause, ride delle cose gravi |
| `c4_01b_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E se perdo? | — | Asciutto; ironico solo quando è a disagio |
| `c4_01b_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Te pìjanu l'Alfa. E la dignità. | Ti prendono l'Alfa. E la dignità. | Poche parole, pause, ride delle cose gravi |
| `c4_01b_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | La dignità l'ho persa al matrimonio in diretta. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01b_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | La dignità nu se perde a nu matrimoniu. Se perde quannu dici sì a la gente sbagliata. | La dignità non si perde a un matrimonio. Si perde quando dici sì alla gente sbagliata. | Serio, guarda il mare |
| `c4_01b_07_il_corriere` | Il corriere | Gallipoli / Nardò | Ohu, turinese! A Turinu tèniti li tornanti? Quai tenimu le rotonde. Quattrucentu. | Ehi, torinese! A Torino avete i tornanti? Qui abbiamo le rotonde. Quattrocento. | Dal finestrino, sgasando |
| `c4_01b_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Me la caverò. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01b_09_il_corriere` | Il corriere | Gallipoli / Nardò | Ci perdi, l'Alfa la vindu a nu tedescu. Li tedeschi pàcanu bonu. | Se perdi, l'Alfa la vendo a un tedesco. I tedeschi pagano bene. | Spaccone, sgasa e sfotte |
| `c4_01b_10_mesciu_ninu` | Mesciu Ninu (al telefono) | Gallipoli | Vagnone, nu guardare lu corriere. Guarda la strada. Sìrata facìa cussì. | Ragazzo, non guardare il corriere. Guarda la strada. Tuo padre faceva così. | Al telefono, calmo |
| `c4_01b_11_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mio padre faceva le gare in macchina? | — | Asciutto; ironico solo quando è a disagio |
| `c4_01b_12_mesciu_ninu` | Mesciu Ninu (al telefono) | Gallipoli | In motoscafu. Senza luci. Fusci. | In motoscafo. Senza luci. Corri. | Al telefono. Poche parole, pause, ride delle cose gravi |
| `c4_01b_13_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu corriere à cuntatu. Sabatu, a menzanotte, Portu Sarvaggiu. | Il corriere ha parlato. Sabato, a mezzanotte, Porto Selvaggio. | Poche parole, pause, ride delle cose gravi |
| `c4_01b_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mezzanotte, in pineta, coi soldi di Scrascia. Sembra l'inizio di una barzelletta. Di quelle che finiscono male. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01b_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tandu nu rrivare tardu. | Allora non arrivare tardi. | Poche parole, pause, ride delle cose gravi |

#### `c4_02_porto_selvaggio` — *Porto Selvaggio* (*Portu Sarvaggiu*)

> Mezzanotte nella pineta di Porto Selvaggio: lo sbarco di Scrascia non porta sigarette ma contanti, per comprarsi le prossime elezioni. Con Mesciu Ninu, fermali.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_02_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Trent'anni fa a Portu Sarvaggiu sbarcavanu sigarette. Moi sbàrcanu le elezioni. | Trent'anni fa a Porto Selvaggio sbarcavano sigarette. Ora sbarcano le elezioni. | Poche parole, pause, ride delle cose gravi |
| `c4_02_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quistu ete lu camioncinu de zìuta? Quiddhu senza la quarta? | Questo è il camioncino di tuo zio? Quello senza la quarta? | Poche parole, pause, ride delle cose gravi |
| `c4_02_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lo conosce? | — | Asciutto; ironico solo quando è a disagio |
| `c4_02_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu canùsciu. Sìrata lu guidava, prima ca lu pigghiava zìuta. | Lo conosco. Tuo padre lo guidava, prima che lo prendesse tuo zio. | Poche parole, pause, ride delle cose gravi |
| `c4_02_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mio padre? Con questo catorcio? | — | Asciutto; ironico solo quando è a disagio |
| `c4_02_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Cu na manu. L'atra fore de lu finestrinu. | Con una mano. L'altra fuori dal finestrino. | Guarda fuori, piano |
| `c4_02_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E di cosa parlavate? | — | Asciutto; ironico solo quando è a disagio |
| `c4_02_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iddhu cuntava le stelle. Dicìa ca a Turinu nu se vìdenu. Tenìa ragione? | Lui contava le stelle. Diceva che a Torino non si vedono. Aveva ragione? | Poche parole, pause, ride delle cose gravi |
| `c4_02_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Aveva ragione. | — | Asciutto; ironico solo quando è a disagio |
| `c4_02_10_mesciu_ninu` | Mesciu Ninu | Gallipoli | Varda quai: sacchi de sordi. E manifesti già stampati. «Malafronte sindaco». | Guarda qua: sacchi di soldi. E manifesti già stampati. «Malafronte sindaco». | Poche parole, pause, ride delle cose gravi |
| `c4_02_11_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu Comune è scotu, e iddhu già se candida. | Il Comune è sciolto, e lui già si candida. | Poche parole, pause, ride delle cose gravi |
| `c4_02_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Da noi le cose sciolte si rapprendono. Come il gelato rimesso in frigo. | — | Asciutto; ironico solo quando è a disagio |
| `c4_02_13_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu gelatu. Pascali avìa dittu la stessa cosa. | Il gelato. Pasquale avrebbe detto la stessa cosa. | Sorride appena |
| `c4_02_14_mesciu_ninu` | Mesciu Ninu | Gallipoli | Scrascia è fusciutu versu Otrantu. Ninetta te spetta a lu castellu, a l'alba. | Scrascia è scappato verso Otranto. Ninetta ti aspetta al castello, all'alba. | Poche parole, pause, ride delle cose gravi |
| `c4_02_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lei viene? | — | Asciutto; ironico solo quando è a disagio |
| `c4_02_16_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iu aggiu fattu la parte mia trent'anni fa. Moi tocca a bui. | Io ho fatto la mia parte trent'anni fa. Ora tocca a voi. | Poche parole, pause, ride delle cose gravi |

### Capitolo 5 — Otranto, Castro e la litoranea

#### `c5_01_otranto` — *Il castello di Otranto* (*Lu castellu*)

> All'alba, sotto il castello aragonese: l'auto di Scrascia con le sue carte sta per imbarcarsi al porto di Otranto. Corri.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_01_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Qui sorge il primo sole d'Italia. Ed è il primo posto da cui Scrascia imbarca le carte, per farle sparire oltre il canale. | — | Rapida, pratica, impaziente |
| `c5_01_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Hai dormito? | — | Asciutto; ironico solo quando è a disagio |
| `c5_01_03_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Due ore. In macchina. Abbracciata a un registratore. | — | Rapida, pratica, impaziente |
| `c5_01_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Hai tre minuti. Il traghetto non aspetta nessuno. Nemmeno i delinquenti. Che pagano in anticipo. | — | Rapida, pratica, impaziente |
| `c5_01_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Nel bagagliaio c'è solo metà delle carte. E una borsa frigo. | — | Rapida, pratica, impaziente |
| `c5_01_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Cosa c'è nella borsa frigo? | — | Asciutto; ironico solo quando è a disagio |
| `c5_01_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Pasticciotti. Senza zucchero. | — | Rapida, pratica, impaziente |
| `c5_01_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | ...Si era portato la merenda. | — | Asciutto; ironico solo quando è a disagio |
| `c5_01_09_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | L'altra metà delle carte, dicono, è alla Zinzulusa. | — | Rapida, pratica, impaziente |
| `c5_01_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | In una grotta. Ma certo. Dove, se no. | — | Asciutto; ironico solo quando è a disagio |

#### `c5_01b_castro_covo` — *Il libro dei favori* (*Lu libru de li piaciri*)

> Alla Grotta Zinzulusa Scrascia nasconde il suo vero tesoro: il libro dei favori, con il nome di tutti quelli che gli devono qualcosa. Ci sono proprio tutti.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_01b_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Vagnone. Aggiu durmitu doi ure e suntu vinutu. Pe' tie. | Ragazzo. Ho dormito due ore e sono venuto. Per te. | Poche parole, pause, ride delle cose gravi |
| `c5_01b_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Io ne ho dormite zero. Però ho mangiato tre pasticciotti, quindi siamo pari. | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Pe' tie e pe' lu libru. A la Zinzulusa Scrascia tene la cascia cchiùi mpurtante: lu libru de li piacìri. | Per te e per il libro. Alla Zinzulusa Scrascia tiene la cassa più importante: il libro dei favori. | Poche parole, pause, ride delle cose gravi |
| `c5_01b_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ci li deve quarcosa, sta scrittu addài intra. | Chi gli deve qualcosa, è scritto lì dentro. | Poche parole, pause, ride delle cose gravi |
| `c5_01b_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Andiamo a leggere chi siamo. | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu sai pecché se chiama Zinzulusa? Pe' li zinzuli, li stracci. Le petre pèndenu comu stracci. | Lo sai perché si chiama Zinzulusa? Per gli zinzuli, gli stracci. Le pietre pendono come stracci. | Poche parole, pause, ride delle cose gravi |
| `c5_01b_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lei sa tutto. | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Aggiu ammucciatu sigarette intra a tutte le grotte de lu Capu. Le canùsciu meju de li speleologi. | Ho nascosto sigarette in tutte le grotte del Capo. Le conosco meglio degli speleologi. | Fiero |
| `c5_01b_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E la finanza? | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_10_mesciu_ninu` | Mesciu Ninu | Gallipoli | La finanza sapìa. Tutti sapìanu. Quai nu se ammuccia nienti: se face finta de nu vidire. | La finanza sapeva. Tutti sapevano. Qui non si nasconde niente: si fa finta di non vedere. | Poche parole, pause, ride delle cose gravi |
| `c5_01b_11_uccio` | Uccio | Italiano di Torino, scappa il galatinese | C'è tutto il Salento. Sindaci, assessori, baristi, un vescovo in pensione... | — | Sfoglia, sempre più piano |
| `c5_01b_12_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Gino. «Virtualini». Lo sapevo. | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio Cosimo. «Luminarie: quindici anni, mai un ritardo». | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mai un ritardo. Pure col pizzo, lo zio è puntuale. | — | Prova a scherzare, gli viene male |
| `c5_01b_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E c'è il mio nome. «Uccio De Paolis: debito dello zio cancellato. Fedeltà: da verificare». | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_16_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stamu tutti intra a lu libru, vagnone. Puru iu. Pagina dodici. | Siamo tutti dentro il libro, ragazzo. Anche io. Pagina dodici. | Dopo una pausa |
| `c5_01b_17_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Cosa c'è scritto? | — | Asciutto; ironico solo quando è a disagio |
| `c5_01b_18_mesciu_ninu` | Mesciu Ninu | Gallipoli | «Pescatore. Innocuo.» | «Pescatore. Innocuo.» | Poche parole, pause, ride delle cose gravi |
| `c5_01b_19_mesciu_ninu` | Mesciu Ninu | Gallipoli | Trent'anni aggiu fattu finta de essere innocuu. A la fine l'ànu cretutu. | Trent'anni ho fatto finta di essere innocuo. Alla fine ci hanno creduto. | Amaro, senza ridere |
| `c5_01b_20_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu fattu nu ete ci ce stae intra. Ete ci se ne ole scire. | Il punto non è chi ci sta dentro. È chi ne vuole uscire. | Poche parole, pause, ride delle cose gravi |

#### `c5_02_litoranea` — *La litoranea* (*La strata de lu mare*)

> Il libro dei favori va alla commissaria, a Leuca, anche se dentro c'è lo zio Cosimo. Lungo la costa Scrascia ha messo i suoi posti di blocco.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_02_01_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio, nel libro ci sei anche tu. Quindici anni di luminarie. Se lo porto alla commissaria, finisci nei guai. | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_02_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | ...Ài mangiatu? | ...Hai mangiato? | Al telefono. Lunga pausa |
| `c5_02_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio. | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_04_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Aggiu fattu na teglia de pasticciotti. Te la mandu a Leuca? | Ho fatto una teglia di pasticciotti. Te la mando a Leuca? | Al telefono. Caldo, minimizza, svia sul cibo |
| `c5_02_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio. Il libro. | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_06_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Trent'anni aggiu pacatu e statu zittu, Uccio. Sìrata disse no e se ne scìu. | Trent'anni ho pagato e sono stato zitto, Uccio. Tuo padre disse no e se ne andò. | Al telefono. Finalmente serio |
| `c5_02_07_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Tie dillu. E resta. | Tu dillo. E resta. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c5_02_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | La commissaria è a Leuca, a un convegno sulla legalità. Con buffet. | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_09_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Fusci, Uccio. | Corri, Uccio. | Al telefono. Commosso, non lo dà a vedere |
| `c5_02_10_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, sei in diretta. Cioè, non tu. Io. Racconto la tua corsa sulla litoranea. | — | Al telefono, eccitata |
| `c5_02_11_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Non dire dove sono! | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_12_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Ho detto «un ragazzo coraggioso, zona Tricase». Poi ho messo un pezzo di musica. | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ninetta! Sto andando a Tricase! | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_14_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | ...Ah. Allora corri. | — | Al telefono. Rapida, pratica, impaziente |

### Capitolo 6 — Santa Maria di Leuca e Galatina

#### `c6_01_leuca` — *De finibus terrae* (*La fine de la terra*)

> Scrascia si è chiuso al faro di Leuca in attesa di un elicottero. Ultimo confronto, dove finisce la terra.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_01_01_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, Scrascia è salito al faro. Ha un elicottero prenotato per le sette e un discorso pronto. | — | Al telefono. Rapida, pratica, impaziente |
| `c6_01_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Un discorso? | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_03_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | L'ha mandato alle redazioni. Due pagine. Si intitola «Il Salento che ho amato». | — | Al telefono. Rapida, pratica, impaziente |
| `c6_01_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Lo leggo dopo. | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_05_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Io l'ho letto. Quattro errori di grammatica e nessun nome. | — | Al telefono. Rapida, pratica, impaziente |
| `c6_01_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Due pagine e un elicottero. Io quando sono andato via da Torino avevo una Pandora a noleggio. | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_07_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio De Paolis. Lu fiju de Pascali, ca disse no e scìu a fatiare pe' li piemontesi. | Uccio De Paolis. Il figlio di Pasquale, che disse no e andò a lavorare per i piemontesi. | Seduto, giacca sulle spalle, calmo |
| `c6_01_08_ottavio_scrascia` | Ottavio Scrascia | Lecce | Assèttate. L'elicotteru ritarda. Ete de na ditta de Brindisi. | Siediti. L'elicottero ritarda. È di una ditta di Brindisi. | Sinceramente seccato |
| `c6_01_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Doveva prendere le Sud Est. Almeno sapeva già che non arrivava. | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_10_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ce criti, ca suntu nu mostru? Ieu aggiu datu a stu Salentu fatìa, feste, luci, turisti. | Cosa credi, che sia un mostro? Io ho dato a questo Salento lavoro, feste, luci, turisti. | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_11_ottavio_scrascia` | Ottavio Scrascia | Lecce | Senza de mie, quai ete sulu petra, vecchi e treni ca nu rrìvanu. | Senza di me, qui ci sono solo pietre, vecchi e treni che non arrivano. | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_12_ottavio_scrascia` | Ottavio Scrascia | Lecce | Tie a Turinu ce ài fattu? Call center. Pe' na ditta ca mo' sta in Albania. Ieu almenu li sordi li tegnu quai. | Tu a Torino cos'hai fatto? Call center. Per una ditta che adesso sta in Albania. Io almeno i soldi li tengo qui. | Sale di tono, per la prima volta |
| `c6_01_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Ci hai dato le luci, Scrascia. Ma le hai fatte pagare a chi stava al buio. | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_14_ottavio_scrascia` | Ottavio Scrascia | Lecce | ...Bella. Te l'à scritta la carusa de la radio? | ...Bella. Te l'ha scritta la ragazza della radio? | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_15_uccio` | Uccio | Italiano di Torino, scappa il galatinese | No. Me l'ha detta mia nonna. In dialetto suonava meglio. | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_16_ottavio_scrascia` | Ottavio Scrascia | Lecce | Peccatu. Unu comu tie me servìa. | Peccato. Uno come te mi serviva. | Si alza, piano |
| `c6_01_17_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | È finita. La commissaria ha il libro dei favori. La Procura tutto il resto. | — | Rapida, pratica, impaziente |
| `c6_01_18_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E lo zio? | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_19_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tuo zio si è presentato in Procura da solo. Con un vassoio di pasticciotti. | — | Rapida, pratica, impaziente |
| `c6_01_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Ha confessato quindici anni di luminarie. Poi ha chiesto al magistrato se li voleva caldi. | — | Rapida, pratica, impaziente |
| `c6_01_21_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E il magistrato? | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Li ha presi caldi. | — | Rapida, pratica, impaziente |

#### `c6_02_san_paolo` — *Il 29 di giugno* (*Lu vintinove de giugnu*)

> La festa dei Santi Pietro e Paolo. Quest'anno le luminarie le hanno montate i ragazzi del paese, e non le paga nessuno.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_02_01_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Quest'anno le luminarie le hanno montate i ragazzi del paese. Storte. | — | Guarda in alto |
| `c6_02_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Una dice «BUONA FESA». Gino dice che è voluto: fa più salentino. | — | Asciutto; ironico solo quando è a disagio |
| `c6_02_03_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Non le ha pagate nessuno. A me basta questo. | — | Ironia secca, prudente, mai predica |
| `c6_02_04_nonna_tetta` | Nonna Tetta | Galatina | Vidi, Uccio? Lu paese ntieru balla. Comu quannu era piccinna. | Vedi, Uccio? Il paese intero balla. Come quando ero piccola. | Lenta, ordini brevi, ricordi come risposte |
| `c6_02_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E tu non balli, nonna? | — | Asciutto; ironico solo quando è a disagio |
| `c6_02_06_nonna_tetta` | Nonna Tetta | Galatina | Iu? Tegnu novant'anni. ...Dàmme la manu, sù. | Io? Ho novant'anni. ...Dammi la mano, su. | Prima seccata, poi gli tende la mano |
| `c6_02_07_zio_cosimo` | Zio Cosimo | Galatina | Pasticciotti aggratis stasira! Lu cuntributu pe' la festa lu dau iu, e lu dau cuntentu! | Pasticciotti gratis stasera! Il contributo per la festa lo do io, e lo do contento! | A tutta la piazza |
| `c6_02_08_gino` | Gino | Galatina | Uccio! Allora? Quantu stai? Na simana? | Uccio! Allora? Quanto resti? Una settimana? | Forte, allegro, una frase vera di passaggio |
| `c6_02_09_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Vediamo, Gino. | — | Asciutto; ironico solo quando è a disagio |
| `c6_02_10_gino` | Gino | Galatina | «Vediamo». Quistu ete già nu sì. | «Vediamo». Questo è già un sì. | Lo abbraccia |
| `c6_02_11_mesciu_ninu` | Mesciu Ninu | Gallipoli | Sìrata se ne fusciu pe' dire no. Tie l'ài dittu restandu. Ete cchiùi difficile. | Tuo padre scappò per dire no. Tu l'hai detto restando. È più difficile. | Poche parole, pause, ride delle cose gravi |
| `c6_02_12_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Radio Grecìa in diretta dalla festa di San Paolo. Stasera siamo in quattrocento. Senza la casa di riposo: la casa di riposo è in piazza. | — | Rapida, pratica, impaziente |
| `c6_02_13_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Papà... sono a casa. | — | Tra sé, piano |
| `c6_02_14_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | San Paolo guariva dal morso della taranta. Il veleno di oggi è più lento: si chiama «tanto lo fanno tutti». Buona festa, figli miei. | — | Ironia secca, prudente, mai predica |

#### `c6_03_nuovo_inizio` — *Il giorno dopo* (*Lu giurnu doppu*)

> La mattina dopo la festa: un giro in Vespetta per Galatina libera. Libera, più o meno: a dicembre si vota.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_03_01_nonna_tetta` | Nonna Tetta | Galatina | Uccio, la commissaria se ne vae a dicembre. Poi se vota n'atra fiata. | Uccio, la commissaria se ne va a dicembre. Poi si vota un'altra volta. | Lenta, ordini brevi, ricordi come risposte |
| `c6_03_02_nonna_tetta` | Nonna Tetta | Galatina | E tie? Resti o fusci? | E tu? Resti o scappi? | Lenta, ordini brevi, ricordi come risposte |
| `c6_03_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Non lo so ancora, nonna. | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_04_nonna_tetta` | Nonna Tetta | Galatina | Nu lu sape mai ciuvieddhri. | Non lo sa mai nessuno. | Lo guarda, quasi sorride |
| `c6_03_05_nonna_tetta` | Nonna Tetta | Galatina | Pija la Vespetta e fatte nu giru. Quistu è lu paese tou. Nu lu lassare a ci lu ole sulu pe' lu vindere. | Prendi la Vespetta e fatti un giro. Questo è il tuo paese. Non lasciarlo a chi lo vuole solo per venderlo. | Lenta, ordini brevi, ricordi come risposte |
| `c6_03_06_radio_grecia` | Radio Grecìa | Italiano (speaker) | Ultim'ora: depositata la prima lista per le elezioni di Galatina. Capolista: Ottavio Scrascia junior, ventitré anni. | — | Tono da notiziario |
| `c6_03_07_radio_grecia` | Radio Grecìa | Italiano (speaker) | Programma: «Luci per tutti». Il candidato promette luminarie gratis. Pagano gli altri. | — | Tono da notiziario |
| `c6_03_08_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Certo. Il ragno cade e la ragnatela si candida. | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_09_gino` | Gino (al telefono) | Galatina | Uccio! Lu sai? Scrascia junior m'à offertu nu postu da assessore a lu turismu! | Uccio! Lo sai? Scrascia junior mi ha offerto un posto da assessore al turismo! | Al telefono, agitatissimo |
| `c6_03_10_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E tu? | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_11_gino` | Gino (al telefono) | Galatina | Aggiu dittu no. | Ho detto no. | Al telefono. Forte, allegro, una frase vera di passaggio |
| `c6_03_12_gino` | Gino (al telefono) | Galatina | Aggiu dittu no, Uccio! Ce m'ài cumbinatu? Me sta faci diventare onestu! | Ho detto no, Uccio! Che mi hai combinato? Mi stai facendo diventare onesto! | Al telefono. Disperato e fiero |
| `c6_03_13_zio_cosimo` | Zio Cosimo | Galatina | Vidi la vetrina nova? L'aggiu pacata cu li sordi de lu cuntributu ca nu aggiu pacatu. | Vedi la vetrina nuova? L'ho pagata coi soldi del contributo che non ho pagato. | Orgoglioso, la lucida con la manica |
| `c6_03_14_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Niente vento, quest'anno? | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_15_zio_cosimo` | Zio Cosimo | Galatina | Lu ventu? Lu ventu sta in Procura. | Il vento? Il vento è in Procura. | Caldo, minimizza, svia sul cibo |
| `c6_03_16_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Zio, domani pianto dieci ulivi nuovi dove c'era il fuoco. Leccino. Resistono alla Xylella. | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_17_zio_cosimo` | Zio Cosimo | Galatina | E quantu ci òlenu pe' l'ulive? | E quanto ci vuole per le olive? | Caldo, minimizza, svia sul cibo |
| `c6_03_18_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Vent'anni. | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_19_zio_cosimo` | Zio Cosimo | Galatina | Vint'anni? ...Allora te tocca cu resti. | Vent'anni? ...Allora ti tocca restare. | Pausa, poi lo dice come una cosa da niente |
| `c6_03_20_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mi sa di sì. Però il camioncino lo cambiamo. Voglio la quarta. | — | Asciutto; ironico solo quando è a disagio |
| `c6_03_21_zio_cosimo` | Zio Cosimo | Galatina | Ài mangiatu? | Hai mangiato? | Ultima battuta del gioco. Felice |

---

## PARTE 2 — Missioni secondarie (36 missioni)

#### `s_copertino_pellegrini` — *Il santo che volava* (*Lu santu ca vulava*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_copertino_pellegrini_01_pellegrina` | Pellegrina | Copertino (Arneo) | Quai a Cupirtinu nc'era Santu Giuseppe, lu santu ca vulava. Iu invece nu nchianu cchiùi mancu le scale! | Qui a Copertino c'era San Giuseppe, il santo che volava. Io invece non salgo più nemmeno le scale! | — |
| `s_copertino_pellegrini_02_pellegrina` | Pellegrina | Copertino (Arneo) | Ne porti a Galatina pe' la festa de Santu Paulu? | Ci porti a Galatina per la festa di San Paolo? | — |
| `s_copertino_pellegrini_03_pellegrina` | Pellegrina | Copertino (Arneo) | Grazie, fiju miu. Santu Paulu e Santu Giuseppe cu te benadicanu tutti e doi! | Grazie, figlio mio. San Paolo e San Giuseppe ti benedicano tutti e due! | — |

#### `s_corigliano_pensione` — *Il padre in Svizzera* (*Lu sire a Svizzera*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_corigliano_pensione_01_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Uccio, me serve na manu a Curiànu. Unu dice ca lu sire è a Svizzera. Li vicini dìcenu ca la Svizzera puzza. | Uccio, mi serve una mano a Corigliano. Uno dice che il padre è in Svizzera. I vicini dicono che la Svizzera puzza. | Calmo, stanco, onesto |
| `s_corigliano_pensione_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Arrivo. Porto anche una mascherina. | — | Asciutto; ironico solo quando è a disagio |
| `s_corigliano_pensione_03_il_figlio` | Il figlio | Corigliano (Grecìa) | Me sire è a Svizzera! Quiddhu intra casa nu è iddhu! | Mio padre è in Svizzera! Quello dentro casa non è lui! | — |
| `s_corigliano_pensione_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | E allora chi è? | — | Asciutto; ironico solo quando è a disagio |
| `s_corigliano_pensione_05_il_figlio` | Il figlio | Corigliano (Grecìa) | ...Nu lu sàcciu. Ma nu è iddhu! Cuggì, aiutame! | ...Non lo so. Ma non è lui! Cugino, aiutami! | — |
| `s_corigliano_pensione_06_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Undici misi de pensione. Lu vecchiu stava intra lu congelatore, sutta li piseddhi. | Undici mesi di pensione. Il vecchio stava nel congelatore, sotto i piselli. | Calmo, stanco, onesto |
| `s_corigliano_pensione_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Maresciallo... come si arriva a fare una cosa così? | — | Asciutto; ironico solo quando è a disagio |
| `s_corigliano_pensione_08_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Quai li vecchi suntu l'unicu stipendiu fissu, Uccio. Quannu li carusi pàrtenu, ci resta campa de ci more. | Qui i vecchi sono l'unico stipendio fisso, Uccio. Quando i ragazzi partono, chi resta campa di chi muore. | Calmo, stanco, onesto |

#### `s_cutrofiano_pignate` — *Le pignate di Cutrofiano* (*Le pignate*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_cutrofiano_pignate_01_mesciu_pasquale` | Mesciu Pasquale | — | Pignate, capase, cutrubbi e fischietti de crita. A Cutrufianu li facimu de cinquecent'anni. | Pignatte, capase, cutrubbi e fischietti di creta. A Cutrofiano li facciamo da cinquecento anni. | — |
| `s_cutrofiano_pignate_02_mesciu_pasquale` | Mesciu Pasquale | — | Portali a lu mercatu de Maje. Va chianu, ca se rùmpene! | Portali al mercato di Maglie. Vai piano, che si rompono! | — |
| `s_cutrofiano_pignate_03_venditrice` | Venditrice | — | Tutte sane! Mesciu Pascali sape scocchiare li curieri. | Tutte intere! Mastro Pasquale sa scegliere i corrieri. | Soddisfatta, vivace |

#### `s_galatina_caffe_leccese` — *Giro del caffè in ghiaccio* (*Lu caffè cu lu ghiacciu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_caffe_leccese_01_barista_gino` | Barista Gino | Galatina | Uccio, me serve na manu! Sta face nu cautu ca se squaja puru la petra! | Uccio, mi serve una mano! Sta facendo un caldo che si scioglie pure la pietra! | Forte, allegro |
| `s_galatina_caffe_leccese_02_barista_gino` | Barista Gino | Galatina | Porta sti sacchi de ghiacciu e latte de mandorla a tre bar de lu centru prima ca diventa acqua. Mena! | Porta questi sacchi di ghiaccio e latte di mandorla a tre bar del centro prima che diventi acqua. Sbrigati! | Forte, allegro |

#### `s_galatina_finto_maresciallo` — *Il finto maresciallo* (*Lu maresciallu fàusu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_finto_maresciallo_01_nonna_tetta` | Nonna Tetta | Galatina | Uccio! Unu vestutu de carabinieri à dittu a Za' Rosina ca la fija à fattu n'incidente. S'à pijatu tuttu l'oru de la dote! | Uccio! Uno vestito da carabiniere ha detto a Za' Rosina che la figlia ha avuto un incidente. Si è preso tutto l'oro della dote! | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_finto_maresciallo_02_nonna_tetta` | Nonna Tetta | Galatina | Moi ete a la villa, cu nu cumpare sou. Fusci! | Ora è alla villa, con un suo compare. Corri! | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_finto_maresciallo_03_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Bravu Uccio. Quistu girava pe' tuttu lu Salentu: Salice, Maje, Galatina. Li vecchi àprenu la porta a na divisa. | Bravo Uccio. Questo girava per tutto il Salento: Salice, Maglie, Galatina. I vecchi aprono la porta a una divisa. | Calmo, stanco, onesto |
| `s_galatina_finto_maresciallo_04_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Dinni a tutti: li carabinieri veri nu ccèrcanu mai l'oru. E nu chiamanu mai pe' na fija in ospedale. | Dillo a tutti: i carabinieri veri non chiedono mai l'oro. E non chiamano mai per una figlia in ospedale. | Calmo, stanco, onesto |
| `s_galatina_finto_maresciallo_05_nonna_tetta` | Nonna Tetta | Galatina | Za' Rosina dice ca t'ole cu te sposi la niputa. Iu l'aggiu dittu ca no. | Za' Rosina dice che vuole che tu sposi la nipote. Io le ho detto di no. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_finto_maresciallo_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Grazie, nonna. | — | Asciutto; ironico solo quando è a disagio |

#### `s_galatina_olive` — *Le olive di nonna Tetta* (*Le ulie de la nonna*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_olive_01_nonna_tetta` | Nonna Tetta | Galatina | La Xylella s'à pijatu mezzu uliveto. Ma l'arberi ca restanu ànu fattu ulie belle. | La Xylella si è presa mezzo uliveto. Ma gli alberi che restano hanno fatto olive belle. | Un po' malinconica, poi fiera |
| `s_galatina_olive_02_nonna_tetta` | Nonna Tetta | Galatina | Pija l'Apetta de lu nonnu e portale a lu trappitu de Sujanu. | Prendi l'Apetta del nonno e portale al frantoio di Sogliano. | Pratica |
| `s_galatina_olive_03_raccoglitore` | Raccoglitore | — | Le cassette suntu pronte. Mena, ca lu trappitu chiude a menzadia! | Le cassette sono pronte. Dai, che il frantoio chiude a mezzogiorno! | Sudato, svelto |
| `s_galatina_olive_04_frantoiano` | Frantoiano | — | Ulie sane! Quist'annu l'oju de la nonna Tetta ete lu meju de lu paese. | Olive sane! Quest'anno l'olio di nonna Tetta è il migliore del paese. | Entusiasta |

#### `s_galatina_pasticciotti` — *Pasticciotti a domicilio* (*Pasticciotti a casa*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_pasticciotti_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Tre vassoi pe' li bar de lu centru. Ca lu pasticciottu friddu nu se inde! | Uccio! Tre vassoi per i bar del centro. Che il pasticciotto freddo non si vende! | Di corsa, dal laboratorio |

#### `s_galatina_virtualini` — *Serata ai virtualini* (*Na serata a li virtualini*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_virtualini_01_compare_peppe` | Compare Peppe | — | Uè Uccio! Serata libera? Quai in sala slot stanno partendu li virtualini: Galatina contro Lecce! | Ehi Uccio! Serata libera? Qui in sala slot stanno partendo i virtualini: Galatina contro Lecce! | — |
| `s_galatina_virtualini_02_compare_peppe` | Compare Peppe | — | Facimu na sfida tra amici: gioca nu virtualinu quai, poi pija la Pandora mia e rria a la sala slot de Maje prima ca chiude la giornata! | Facciamo una sfida tra amici: gioca un virtualino qua, poi prendi la mia Pandora e arriva alla sala slot di Maglie prima che chiuda la giornata! | — |
| `s_galatina_virtualini_03_compare_peppe` | Compare Peppe | — | Vistu comu giranu li virtualini? Moi sali subitu su la Pandora e mena versu Maje! | Visto come girano i virtualini? Ora sali subito sulla Pandora e fila verso Maglie! | — |

#### `s_galatone_mozart` — *Il Mozart di Galatone* (*Lu Mozart de Galàtune*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatone_mozart_01_il_collezionista` | Il collezionista | Italiano (Lecce bene) | Ammiri pure: un Mozart in bronzo, autentico! Pagato duemila euro a due gentiluomini di Galatone. | — | — |
| `s_galatone_mozart_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | È la statua del cantante del lungomare di Gallipoli. Mozart non portava gli occhiali da sole. | — | Asciutto; ironico solo quando è a disagio |
| `s_galatone_mozart_03_il_collezionista` | Il collezionista | Italiano (Lecce bene) | ...Ecco perché non gli trovavo il violino. E i due gentiluomini stanno tornando: mi hanno promesso un Beethoven. | — | — |
| `s_galatone_mozart_04_ladro_di_galatone` | Ladro di Galatone | Galatone | Dottore! V'imu purtatu Beethoven! Ete nu picca cchiùi beddhu de lu sindacu de Nardò, ma ete iddhu. | Dottore! Vi abbiamo portato Beethoven! È un po' più bello del sindaco di Nardò, ma è lui. | — |
| `s_galatone_mozart_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Turnatu! Moi manca sulu cu nci mettimu li piedi: quiddhi ànu lassatu sulu li piedi, sopra a lu basamentu. | Tornato! Adesso manca solo di rimettergli i piedi: quelli hanno lasciato solo i piedi, sul basamento. | Poche parole, pause, ride delle cose gravi |
| `s_galatone_mozart_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Almeno non è scappato. | — | Asciutto; ironico solo quando è a disagio |

#### `s_galatone_trattore` — *Il trattore di Galatone* (*Lu trattore de Galàtune*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatone_trattore_01_compare_saro` | Compare Saro | — | Sta me dole la schiena e nu pozzu guidare! Porta stu trattore Lamborghina a l'ulivetu e poi a lu frantoiu de Sujanu. | Mi fa male la schiena e non posso guidare! Porta questo trattore Lamborghina all'uliveto e poi al frantoio di Sogliano. | — |
| `s_galatone_trattore_02_compare_saro` | Compare Saro | — | Va chianu ma passa dappertuttu! Niente fretta, godete la campagna! | Va piano ma passa dappertutto! Niente fretta, goditi la campagna! | — |

#### `s_gallipoli_pesce` — *Pesce fresco per Nardò* (*Pisce friscu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pesce_01_pescivendolo` | Pescivendolo | — | Rizzi, cozze, scampi. Lu pisce de Caddhripuli se mangia la matina stessa, ci nu ete peccatu! | Ricci, cozze, scampi. Il pesce di Gallipoli si mangia la mattina stessa, sennò è peccato! | — |
| `s_gallipoli_pesce_02_cuoco` | Cuoco | — | Mmh, sape de mare. Stasira crudu de mare pe' tutti! | Mmh, sa di mare. Stasera crudo di mare per tutti! | Goloso, compiaciuto |

#### `s_gallipoli_pirati` — *I pirati del porto* (*Li pirati de lu portu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pirati_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stanotte ànu rrubbatu doi motori. Suntu sempre li stessi carusi, a lu molu. | Stanotte hanno rubato due motori. Sono sempre gli stessi ragazzi, al molo. | Infastidito, duro |
| `s_gallipoli_pirati_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Bravu. Li motori suntu sani. Crai se pesca! | Bravo. I motori sono a posto. Domani si pesca! | Soddisfatto |

#### `s_gallipoli_pollaio` — *La casa pollaio* (*La casa de li puddhi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pollaio_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Diciassette milanesi intra na casa pe' nove. Lu padrone ole cinquanta euro a testa pe' lu bagnu. | Diciassette milanesi in una casa per nove. Il padrone vuole cinquanta euro a testa per il bagno. | Poche parole, pause, ride delle cose gravi |
| `s_gallipoli_pollaio_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quiddhi de lu padrone suntu sopra a lu molu. Caccia l'esattori e porta li turisti a Nardò, a nu postu onestu. | Quelli del padrone sono sul molo. Caccia gli esattori e porta i turisti a Nardò, in un posto onesto. | Poche parole, pause, ride delle cose gravi |
| `s_gallipoli_pollaio_03_turista` | Turista | Italiano (Milano) | Che vacanza autentica! Il mare, la pizzica, la rissa sul molo. L'anno prossimo torniamo! | — | — |
| `s_gallipoli_pollaio_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Bene. In quanti? | — | Asciutto; ironico solo quando è a disagio |
| `s_gallipoli_pollaio_05_turista` | Turista | Italiano (Milano) | In diciotto. Ma ci stringiamo. | — | — |

#### `s_gino_01_debiti` — *I debiti del Bar Sport* (*Li debiti de lu Bar Sport*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gino_01_debiti_01_gino` | Gino | Galatina | Uccio! Oh, ancora nu te cridu ca sinti turnatu! Me servi na manu gruessa. | Uccio! Oh, ancora non ci credo che sei tornato! Mi serve una mano grossa. | Forte, allegro, una frase vera di passaggio |
| `s_gino_01_debiti_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Gino, lu caffè è bbuenu comu na fiata, ma tie tieni na faccia bianca. Ce è successu? | Gino, il caffè è buono come una volta, ma tu hai una faccia bianca. Cosa è successo? | Asciutto; ironico solo quando è a disagio |
| `s_gino_01_debiti_03_gino` | Gino | Galatina | Aggiu fattu lu fessu ai virtualini de la Sala Slot... e quiddhi de Scrascia me tènenu le cambiali de lu bar. Cu nu pacu stasira, me chiùdene. | Ho fatto lo stupido ai virtualini della Sala Slot... e quelli di Scrascia tengono le cambiali del bar. Se non pago stasera, mi chiudono. | Forte, allegro, una frase vera di passaggio |
| `s_gino_01_debiti_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Stai tranquillu. Vau iu a cuntare cu quiddhi signori. | Stai tranquillo. Vado io a parlare con quei signori. | Asciutto; ironico solo quando è a disagio |
| `s_gino_01_debiti_05_esattore` | Esattore | Lecce | Ancora tie? Cce criti, ca li debiti te lu barista se cancellanu a chiacchiere? | Ancora tu? Che credi, che i debiti del barista si cancellano a chiacchiere? | Falsa educazione, commenta i danni come il meteo |
| `s_gino_01_debiti_06_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Li virtualini vosci suntu truccati. Damme le cambiali de Gino e spicciamula quai. | I vostri virtualini sono truccati. Dammi le cambiali di Gino e finiamola qui. | Asciutto; ironico solo quando è a disagio |
| `s_gino_01_debiti_07_esattore` | Esattore | Lecce | Carusi, fàteli vidire comu se paca cquài! | Ragazzi, fategli vedere come si paga qui! | Falsa educazione, commenta i danni come il meteo |
| `s_gino_01_debiti_08_gino` | Gino | Galatina | Me l'ài salvatu lu bar, Uccio! Giuru ca ai virtualini nu nci tornu cchiùi. | Me l'hai salvato il bar, Uccio! Giuro che ai virtualini non ci torno più. | Forte, allegro, una frase vera di passaggio |
| `s_gino_01_debiti_09_gino` | Gino | Galatina | Quandu uèi, intra a lu bar t'aspetta lu tavulu de la briscula... e lu caffè te lu offrimu nui! | Quando vuoi, dentro al bar ti aspetta il tavolo della briscola... e il caffè te lo offriamo noi! | Forte, allegro, una frase vera di passaggio |

#### `s_gino_02_torneo_briscola` — *La sera della Briscola* (*La briscula de la piazza*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gino_02_torneo_briscola_01_gino` | Gino | Galatina | Uccio, stasira tenimu lu torneu de briscula cu tutti l'anziani de Sampietru, ma quiddhi de Scrascia m'ànu rrubbatu lu furgone cu la Birra Ruffo e lu Caffè Quinta! | Uccio, stasera abbiamo il torneo di briscola con tutti gli anziani di Galatina, ma quelli di Scrascia mi hanno rubato il furgone con la Birra Ruffo e il Caffè Quinta! | Forte, allegro, una frase vera di passaggio |
| `s_gino_02_torneo_briscola_02_gino` | Gino | Galatina | L'ànu vistu fuscire versu Sulìtu, sutta la Guja. Ci me lu riporti intra a na mezz'ora, lu torneu nu se ferma! | L'hanno visto scappare verso Soleto, sotto la Guglia. Se me lo riporti entro mezz'ora, il torneo non si ferma! | Forte, allegro, una frase vera di passaggio |
| `s_gino_02_torneo_briscola_03_gino` | Gino | Galatina | A posto! Le buttije suntu ncora frischi! Stasira se scioca a briscula finu a menzanotte! | A posto! Le bottiglie sono ancora fresche! Stasera si gioca a briscola fino a mezzanotte! | Forte, allegro, una frase vera di passaggio |
| `s_gino_02_torneo_briscola_04_gino` | Gino | Galatina | Sienti a mie, Uccio: passa puru de Don Mimmu a l'officina, ca tene na storia sua cu quiddhi de Scrascia. | Ascoltami, Uccio: passa anche da Don Mimmo all'officina, che ha una faccenda sua con quelli di Scrascia. | Forte, allegro, una frase vera di passaggio |

#### `s_greco_01_soffiata` — *La soffiata del Maresciallo* (*La suffiata de lu Maresciallu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_greco_01_soffiata_01_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Uccio, fermate nu minutu. Conoscìa a sìrata: era n'omu d'onore. E iu nu me la sentu cchiùi de stare a guardare. | Uccio, fermati un minuto. Conoscevo tuo padre: era un uomo d'onore. E io non me la sento più di stare a guardare. | Calmo, stanco, onesto |
| `s_greco_01_soffiata_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Maresciallu Greco? Se ve videnu cuntare cu mie... | Maresciallo Greco? Se vi vedono parlare con me... | Asciutto; ironico solo quando è a disagio |
| `s_greco_01_soffiata_03_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | L'avvocatu Carrozzo me blocca ogni carta in procura. Ma stasira a Curiànu, sutta lu Castellu de' Monti, passa lu currieri de Scrascia cu le bustarelle pe' li permessi de Portu Sarvaggiu. | L'avvocato Carrozzo mi blocca ogni pratica in procura. Ma stasera a Corigliano, sotto il Castello de' Monti, passa il corriere di Scrascia con le tangenti per i permessi di Porto Selvaggio. | Calmo, stanco, onesto |
| `s_greco_01_soffiata_04_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Fermalu prima ca sparisce e portame la cartella quai a la Villetta. Iu nu sacciu nienti. | Fermalo prima che sparisca e portami la cartella qui alla Villetta. Io non so niente. | Calmo, stanco, onesto |
| `s_greco_01_soffiata_05_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Quai intra nc'ete pure la firma de l'ingegneri Marra, quiddu ca sta disegna lu resort abusivu! | Qui dentro c'è anche la firma dell'ingegner Marra, quello che sta progettando il resort abusivo! | Calmo, stanco, onesto |
| `s_greco_01_soffiata_06_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Stai prontu, Uccio. Quandu rriamu a Lecce, chistu fascicolu face saltare tuttu. | Stai pronto, Uccio. Quando arriviamo a Lecce, questo fascicolo fa saltare tutto. | Calmo, stanco, onesto |

#### `s_greco_02_retata_copertino` — *Retata a Copertino* (*La retata a Cupirtinu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_greco_02_retata_copertino_01_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Uccio, doppu lu colpu a Lecce l'avvocatu Carrozzo sta trasloca tutti li timbri falsi a Cupirtinu, propriu davanti a lu Castellu. | Uccio, dopo il colpo a Lecce l'avvocato Carrozzo sta spostando tutti i timbri falsi a Copertino, proprio davanti al Castello. | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_02_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Se rrianu a bruciare le carte prima ca rria la mia pattuglia, perdimu tuttu. Va a Cupirtinu e tieni fermi li carusi de Scrascia! | Se riescono a bruciare le carte prima che arrivi la mia pattuglia, perdiamo tutto. Vai a Copertino e tieni fermi gli uomini di Scrascia! | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_03_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Furgone intattu e timbri sequestrati! Carrozzo stavolta nu pote cchiùi insabbiare nienti. | Furgone intatto e timbri sequestrati! Carrozzo stavolta non può più insabbiare niente. | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_04_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Grazii, Uccio. Sìrata sarìa statu fieru de tie. | Grazie, Uccio. Tuo padre sarebbe stato fiero di te. | Calmo, stanco, onesto |

#### `s_lecce_cartapesta` — *Il santo di cartapesta* (*Lu santu de cartapesta*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_lecce_cartapesta_01_mastro_cartapestaio` | Mastro cartapestaio | — | Carta, colla e gessu. Tre misi te fatìa pe' sta statua te Santu Paulu. | Carta, colla e gesso. Tre mesi di fatica per questa statua di San Paolo. | — |
| `s_lecce_cartapesta_02_mastro_cartapestaio` | Mastro cartapestaio | — | Padre Vito la spetta a Galatina pe' la festa. Nu la rumpire! | Padre Vito la aspetta a Galatina per la festa. Non romperla! | Severo, preoccupato |
| `s_lecce_cartapesta_03_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | È perfetta. Sembra che stia per parlare. La porteremo in processione il 29 giugno. | — | Meravigliato |

#### `s_lecce_taxi` — *Taxi barocco* (*Lu taxi de lu barroccu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_lecce_taxi_01_tassista` | Tassista | — | Me sta dole la schiena... Fammi lu piacìre, porta tie li turisti osçe. | Ho il mal di schiena... Fammi il favore, porta tu i turisti oggi. | Si tiene la schiena, stanco |
| `s_lecce_taxi_02_turista` | Turista | Italiano (Milano) | Hello! Ehm... Santa Croce, please? The baroque church! | — | Entusiasta, accento inglese |
| `s_lecce_taxi_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mena, sali. Ti faccio vedere la Firenze del Sud. | — | Simpatico, disinvolto |
| `s_lecce_taxi_04_turista` | Turista | Italiano (Milano) | Wow... it looks like lace made of stone! | — | Stupita |
| `s_lecce_taxi_05_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Pietra leccese. Morbida da scolpire, dura da dimenticare. | — | Mezzo sorriso (cita Ninetta!) |
| `s_lecce_taxi_06_turista` | Turista | Italiano (Milano) | Grazie! This is for you. | — | Grata |
| `s_lecce_taxi_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Grazie a tie. E mangia nu pasticciottu, prima de partire! | — | Cordiale, salutando |

#### `s_leuca_litoranea` — *La litoranea in Vespa* (*La litoranea*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_leuca_litoranea_01_giovane` | Giovane | — | La litoranea Leuca–Otrantu ete la strata cchiùi bella de lu mundu. Ma tie quantu nci metti? | La litoranea Leuca–Otranto è la strada più bella del mondo. Ma tu quanto ci metti? | Sfidante, gasato |

#### `s_maglie_mercato` — *Il furgone di Maglie* (*Lu furgone de Maje*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_maglie_mercato_01_mesciu_pippi` | Mesciu Pippi | — | Carusu, aiutame! Tre delinquenti m'hannu rrubbatu lu Ducatone cu tutta la merce de lu mercatu! | Ragazzo, aiutami! Tre delinquenti mi hanno rubato il Ducatone con tutta la merce del mercato! | — |
| `s_maglie_mercato_02_mesciu_pippi` | Mesciu Pippi | — | Li hannu visti vicinu a Via San Giuseppe. Ci me lu riporti, te pagu bene! | Li hanno visti vicino a Via San Giuseppe. Se me lo riporti, ti pago bene! | — |
| `s_maglie_mercato_03_mesciu_pippi` | Mesciu Pippi | — | Lu furgone miu! Senza nu graffiu! Grazie davvero, Maje nu se scorda de ci aiuta! | Il mio furgone! Senza un graffio! Grazie davvero, Maglie non si dimentica di chi aiuta! | — |

#### `s_marra_01_progetto` — *L'architetto del cemento* (*L'architettu de lu cementu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_marra_01_progetto_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uccio, guarda che nome salta fuori dalle carte di Carrozzo: Ingegner Corrado Marra. È lui la mente del resort di cemento a Porto Selvaggio. | — | Rapida, pratica, impaziente |
| `s_marra_01_progetto_02_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Alle sei incontra la scorta di Scrascia davanti alla Basilica di Santa Croce per consegnare le varianti truccate. Fermali e prendi i rilievi! | — | Rapida, pratica, impaziente |
| `s_marra_01_progetto_03_ing_marra` | Ing. Marra | — | Chi è questo? Avevo detto massima discrezione! Io sono un professionista, non un bandito di paese! | — | — |
| `s_marra_01_progetto_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Nu prufessionista ca ole murare Portu Sarvaggiu cu lu cementu. Damme li disegni, ingegneri. | Un professionista che vuole murare Porto Selvaggio col cemento. Dammi i progetti, ingegnere. | Asciutto; ironico solo quando è a disagio |
| `s_marra_01_progetto_05_ing_marra` | Ing. Marra | — | Ragazzi, toglietemelo davanti subito! | — | — |
| `s_marra_01_progetto_06_ing_marra` | Ing. Marra | — | Fermo, fermo! Prendi la chiavetta, prendi tutto! Ma se Scrascia scopre che ho perso i progetti, mi fa sparire prima di domani... | — | — |
| `s_marra_01_progetto_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Penzaci prima de firmare la prossima fiata. Moi scomparisci de Lecce. | Pensaci prima di firmare la prossima volta. Ora sparisci da Lecce. | Asciutto; ironico solo quando è a disagio |

#### `s_marra_02_tradimento` — *Il tradimento dell'Ingegnere* (*Lu tradimentu de Marra*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_marra_02_tradimento_01_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Uccio! L'ingegneri Marra m'à chiamatu disperatu: ole testimoniare contru Scrascia, ma li sicari l'ànu bluccatu a lu portu de Otrantu! | Uccio! L'ingegner Marra mi ha chiamato disperato: vuole testimoniare contro Scrascia, ma i sicari l'hanno bloccato al porto di Otranto! | Calmo, stanco, onesto |
| `s_marra_02_tradimento_02_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Corri a lu portu, salvalu vivu e portalu quai sutta lu Castellu! Ci more, perdimu lu testimone chiave. | Corri al porto, salvalo vivo e portalo qui sotto il Castello! Se muore, perdiamo il testimone chiave. | Calmo, stanco, onesto |
| `s_marra_02_tradimento_03_ing_marra` | Ing. Marra | — | Grazie al cielo! Scrascia è impazzito, voleva buttarmi a mare! Portami subito dal Maresciallo, firmo tutto! | — | — |
| `s_marra_02_tradimento_04_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Ecculu quai! Ingegneri, sta sera dormi a lu sicuru e crai matina cunti cu lu giudice. | Eccolo qui! Ingegnere, stasera dormi al sicuro e domani mattina parli col giudice. | Calmo, stanco, onesto |
| `s_marra_02_tradimento_05_maresciallo_greco` | Maresciallo Greco | Galatina, registro da caserma | Uccio, cu la testimonianza de Marra l'imperu de Scrascia è finitu prima ncora de Lèuche. | Uccio, con la testimonianza di Marra l'impero di Scrascia è finito prima ancora di Leuca. | Calmo, stanco, onesto |

#### `s_melpignano_tamburelli` — *Tamburelli per la Notte* (*Tamburrieddhi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_melpignano_tamburelli_01_la_tamburellista` | La tamburellista | — | Lu concertone ncigna fra cinque minuti e li tamburrieddhi restara a Curiànu e a Sulìtu! | Il concertone comincia tra cinque minuti e i tamburelli sono rimasti a Corigliano e a Soleto! | — |
| `s_melpignano_tamburelli_02_la_tamburellista` | La tamburellista | — | Giusti giusti! Sienti? Mo' sì ca la pizzica pote ncignare. | Giusto in tempo! Senti? Ora sì che la pizzica può cominciare. | Esultante |

#### `s_mimmo_01_alfa_rubata` — *L'Alfa Remo di Don Mimmo* (*L'Alfa de Don Mimmu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_mimmo_01_alfa_rubata_01_don_mimmo` | Don Mimmo | Galatina | Uccio! Sinti propriu lu nipote de Cosimu. Sienti: stanotte m'ànu rrubbatu l'Alfa Remo 157 ca stìa priparandu de tri misi. | Uccio! Sei proprio il nipote di Cosimo. Senti: stanotte mi hanno rubato l'Alfa Remo 157 che stavo preparando da tre mesi. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Sempre la stessa gente, Don Mimmu? | Sempre la stessa gente, Don Mimmo? | Asciutto; ironico solo quando è a disagio |
| `s_mimmo_01_alfa_rubata_03_don_mimmo` | Don Mimmo | Galatina | Sì, Li Fiacchi. L'ànu purtata a la Masseria Li Ragni pe' se la tenire. Pijala e riportamela sana: poi te fazzu vidire iu comu se pripara nu mutore! | Sì, Li Fiacchi. L'hanno portata alla Masseria Li Ragni per tenersela. Prendila e riportamela sana: poi ti faccio vedere io come si prepara un motore! | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_04_don_mimmo` | Don Mimmo | Galatina | Sienti comu canta stu mutore! Mancu nu graffiu! Bravu Uccio, tieni la manu bona. | Senti come canta questo motore! Neanche un graffio! Bravo Uccio, hai la mano buona. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_05_don_mimmo` | Don Mimmo | Galatina | Quandu uèi elaborare na macchina, cambiare culure o rinforzare la carrozzeria, fermate quai a l'officina! | Quando vuoi elaborare un'auto, cambiare colore o rinforzare la carrozzeria, fermati qui all'officina! | Appassionato di motori, parla dei pezzi come di persone |

#### `s_mimmo_02_pezzi_gallipoli` — *Ricambi da Gallipoli* (*Li pezzi te Caddhripuli*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_mimmo_02_pezzi_gallipoli_01_don_mimmo` | Don Mimmo | Galatina | Uccio, me serve n'autru piacìre: a Caddhripuli, a l'officina de lu portu, tènenu li carburatori doppi pe' la prossima gara. | Uccio, mi serve un altro favore: a Gallipoli, all'officina del porto, hanno i carburatori doppi per la prossima gara. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_02_pezzi_gallipoli_02_don_mimmo` | Don Mimmo | Galatina | Pija lu furgone miu e va a Caddhripuli. Ma sta' attentu a lu ritornu, ca quiddhi de Scrascia spìanu la strata de Nardò. | Prendi il mio furgone e vai a Gallipoli. Ma stai attento al ritorno, che quelli di Scrascia spiano la strada di Nardò. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_02_pezzi_gallipoli_03_meccanico_del_porto` | Meccanico del Porto | — | Cassa caricata! Dì a Don Mimmu ca cu sti pezzi pure n'Apetta vola! | Cassa caricata! Di' a Don Mimmo che con questi pezzi pure un'Apetta vola! | — |
| `s_mimmo_02_pezzi_gallipoli_04_don_mimmo` | Don Mimmo | Galatina | Ete tuttu sanu! Cu sti carburatori, Uccio, la prossima macchina ca porti quai la fazzu addiventare nu fulmine. | È tutto intero! Con questi carburatori, Uccio, la prossima auto che porti qui la faccio diventare un fulmine. | Appassionato di motori, parla dei pezzi come di persone |

#### `s_noha_spesa` — *La spesa di zia Filomena* (*La spisa a Nòha*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_noha_spesa_01_nonna_tetta` | Nonna Tetta | Galatina | Uccio beddhu, famme stu piacire: porta sta cassetta de fiche e friselle a zia Filomena a Nòha. | Uccio bello, fammi questo piacere: porta questa cassetta di fichi e friselle a zia Filomena a Noha. | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_02_nonna_tetta` | Nonna Tetta | Galatina | E nu correre cu l'Apetta, ca ci me rumpi le bottije de salsa te fazzu vidire iu! | E non correre con l'Apetta, che se mi rompi le bottiglie di salsa ti faccio vedere io! | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_03_zia_filomena` | Zia Filomena | — | Uè Uccio! Sinti sempre cchiù bellu! Pija ste sei buttije de salsa de pomodoru fresca e dì a Tetta ca la salutu! | Ehi Uccio! Sei sempre più bello! Prendi queste sei bottiglie di salsa di pomodoro fresca e di' a Tetta che la saluto! | — |
| `s_noha_spesa_04_nonna_tetta` | Nonna Tetta | Galatina | Bravu nipote miu! Tutte intere! Pija sti sordi e vatte a mangiare nu pasticciottu! | Bravo nipote mio! Tutte intere! Prendi questi soldi e vatti a mangiare un pasticciotto! | Lenta, ordini brevi, ricordi come risposte |

#### `s_otranto_alba` — *L'alba più a est d'Italia* (*L'arba*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_otranto_alba_01_fotografa` | Fotografa | — | A Punta Palascia il sole sorge prima che in tutta Italia. Ma se arriviamo tardi, niente foto! | — | Premurosa, svelta |
| `s_otranto_alba_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Mena, nchiana. Lu sule nu spetta a ciuvieddhri. | Dai, sali. Il sole non aspetta nessuno. | Asciutto; ironico solo quando è a disagio |
| `s_otranto_alba_03_fotografa` | Fotografa | — | Eccolo... il primo sole d'Italia. E noi siamo i primi a vederlo. | — | Sussurrato, incantata |

#### `s_portocesareo_ricci` — *Ricci di mare per Lecce* (*Li rizzi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_portocesareo_ricci_01_pescatore` | Pescatore | — | Li rizzi se mangianu cu lu pane, a la riva. Ma a Lecce li paganu bònu, ci rrìanu frischi! | I ricci si mangiano col pane, in riva al mare. Ma a Lecce li pagano bene, se arrivano freschi! | — |
| `s_portocesareo_ricci_02_cuoco` | Cuoco | — | Frischi frischi! Spaghetti cu li rizzi pe' tutti stasira. | Freschissimi! Spaghetti ai ricci per tutti stasera. | Soddisfatto |

#### `s_portoselvaggio_pulito` — *Porto Selvaggio pulita* (*Portu Sarvaggiu pulitu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_portoselvaggio_pulito_01_volontaria` | Volontaria | — | Ogni estate la pineta se inchie de buttije e plastica. Ne sèrvenu doi manu de cchiùi. | Ogni estate la pineta si riempie di bottiglie e plastica. Servono due mani in più. | Determinata, amichevole |

#### `s_sancataldo_corsa` — *Volata a San Cataldo* (*La cursa a lu mare*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_sancataldo_corsa_01_tot_lu_vespista` | Totò lu Vespista | — | Vidi quai ce bestia: na Ducatti Monstro! Da Porta Napoli finu a lu mare de Santu Catàudu in menu de cinque minuti! | Guarda qua che bestia: una Ducatti Monstro! Da Porta Napoli fino al mare di San Cataldo in meno di cinque minuti! | — |
| `s_sancataldo_corsa_02_tot_lu_vespista` | Totò lu Vespista | — | Ci vinci tie, te pagu la cena de pesce! | Se vinci tu, ti pago la cena di pesce! | — |

#### `s_soleto_gara` — *La gara della Guglia* (*La cursa de la Guja*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_soleto_gara_01_tot_lu_vespista` | Totò lu Vespista | — | Dìcenu ca la Guja la fìcera li diauli intra na notte. Iu fazzu lu giru de la Grecìa intra tre minuti. | Dicono che la Guglia l'hanno fatta i diavoli in una notte. Io faccio il giro della Grecìa in tre minuti. | — |
| `s_soleto_gara_02_tot_lu_vespista` | Totò lu Vespista | — | Vinci tie, e la Vespetta ete toa pe' osci. | Vinci tu, e la Vespetta è tua per oggi. | — |

#### `s_tricase_loculo` — *Il loculo XL* (*Lu loculu strittu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_tricase_loculo_01_za_nunziata` | Za' Nunziata | Tricase (Capo) | Vagnone, lu maritu meu, bonanima, pisava centucinquanta chili. E lu Comune à fattu li loculi de settanta centimetri! | Ragazzo, mio marito, buonanima, pesava centocinquanta chili. E il Comune ha fatto i loculi di settanta centimetri! | — |
| `s_tricase_loculo_02_za_nunziata` | Za' Nunziata | Tricase (Capo) | A Maje ce sta nu falegname ca face casce strette. Portala e torna prima de menzadia: lu prete nu spetta. | A Maglie c'è un falegname che fa casse strette. Portala e torna prima di mezzogiorno: il prete non aspetta. | — |
| `s_tricase_loculo_03_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Una bara a dieta. Va bene. Non faccio domande. | — | Asciutto; ironico solo quando è a disagio |
| `s_tricase_loculo_04_mesciu_rocco` | Mesciu Rocco | Maglie | Settanta centimetri? Lu Comune misura li loculi cu lu metru de li vivi. Dammi dieci minuti. | Settanta centimetri? Il Comune misura i loculi col metro dei vivi. Dammi dieci minuti. | — |
| `s_tricase_loculo_05_mesciu_rocco` | Mesciu Rocco | Maglie | Fatta: sessantanove. E nu te preoccupare, lu signore intra nu s'è lamentatu. | Fatta: sessantanove. E non preoccuparti, il signore dentro non si è lamentato. | — |
| `s_tricase_loculo_06_za_nunziata` | Za' Nunziata | Tricase (Capo) | Trasìu! Comu nu guantu! Diu te lu paca, fiju. | È entrato! Come un guanto! Dio te lo renda, figlio. | — |
| `s_tricase_loculo_07_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Prego, signora. Le mie condoglianze. E i miei complimenti al falegname. | — | Asciutto; ironico solo quando è a disagio |

#### `s_tricase_quercia` — *La quercia dei cento cavalieri* (*La cerqua*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_tricase_quercia_01_guida` | Guida | — | Si racconta che sotto la Quercia Vallonea abbiano trovato riparo cento cavalieri. Andiamo a vederla? | — | Cordiale, professionale |
| `s_tricase_quercia_02_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Sciamu. La macchina ete quai. | Andiamo. La macchina è qui. | Spiccio |
| `s_tricase_quercia_03_guida` | Guida | — | Eccola: secoli di storia sotto queste fronde. In Salento anche gli alberi hanno qualcosa da raccontare. | — | Calorosa |

#### `s_ugento_contrabbando` — *Notte a Ugento* (*Na notte a Ugentu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_ugento_contrabbando_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Sta notte corrimu comu na fiata, ma cu pesce veru: gamberi rossi de Gallipoli! | Stanotte corriamo come una volta, ma con pesce vero: gamberi rossi di Gallipoli! | Poche parole, pause, ride delle cose gravi |
| `s_ugento_contrabbando_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Pija sta Alfa Remo e porta le casse a lu portu de Caddhripuli prima de mezzanotte. Sta' attentu su la statale! | Prendi questa Alfa Remo e porta le casse al porto di Gallipoli prima di mezzanotte. Stai attento sulla statale! | Poche parole, pause, ride delle cose gravi |

#### `s_ugento_tombaroli` — *I tombaroli* (*Li tombaroli*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_ugento_tombaroli_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stanotte ànu apertu tre tombe. Cercanu l'oru de li muerti: fedi, catenine, denti. | Stanotte hanno aperto tre tombe. Cercano l'oro dei morti: fedi, catenine, denti. | Poche parole, pause, ride delle cose gravi |
| `s_ugento_tombaroli_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iu nu suntu nu santu, vagnone. Ma li muerti nu se tòccanu. | Io non sono un santo, ragazzo. Ma i morti non si toccano. | Poche parole, pause, ride delle cose gravi |
| `s_ugento_tombaroli_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Li muerti nu tènenu bisognu de oru. Ma li vivi tènenu bisognu de rispettu. Crai matina li turnamu a le famije. | I morti non hanno bisogno dell'oro. Ma i vivi hanno bisogno di rispetto. Domattina li restituiamo alle famiglie. | Poche parole, pause, ride delle cose gravi |
| `s_ugento_tombaroli_04_uccio` | Uccio | Italiano di Torino, scappa il galatinese | Detto da un contrabbandiere. | — | Asciutto; ironico solo quando è a disagio |
| `s_ugento_tombaroli_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ex. E nu aggiu mai rrubbatu a ciujeddhri ca nu putia scappare. | Ex. E non ho mai derubato nessuno che non potesse scappare. | Poche parole, pause, ride delle cose gravi |

---

## PARTE 3 — Uccio fuori missione (Free-roam & Gameplay)

> Uccio è di **Galatina**, ma torna da Torino: alterna battute in galatinese schietto ad altre in italiano sporcato di dialetto.

### 3.1 Quando prende/ruba un veicolo

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_auto_01` | Scusa, me serve nu picca. Poi te la tornu! | Scusa, mi serve un po'. Poi te la riporto! | Ruba un'auto (ironico, di corsa) |
| `uccio_auto_02` | Scindi, mena, ca tegnu premura! | Scendi, dai, che ho fretta! | Tira fuori il conducente |
| `uccio_auto_03` | Na Fiet Pandora... pure a Torino la sognanu sta macchina. | Una Fiet Pandora... pure a Torino la sognano questa macchina. | Sale su una Pandora |
| `uccio_auto_04` | L'Apetta! Chianu ma rriamu. | L'Apetta! Piano ma arriviamo. | Sale su una Piaggo Apetta |
| `uccio_auto_05` | Vespetta e ientu nfacce. Comu na fiata. | Vespetta e vento in faccia. Come una volta. | Sale sul motorino |
| `uccio_auto_06` | Mena, sciamu! | Dai, andiamo! | Generica quando parte |

### 3.2 Incidenti, guida e traffico

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_urto_01` | Mannaggia! E guarda addù vai! | Mannaggia! E guarda dove vai! | Tamponamento / incidente |
| `uccio_urto_02` | Oh, spustate! La strata nu ete toa! | Oh, spostati! La strada non è tua! | Clacson / macchina in mezzo |
| `uccio_urto_03` | Ahi... moi la macchina è scasciata daveru. | Ahi... ora la macchina è rotta davvero. | Botto forte |
| `uccio_urto_04` | Comu guiti?! Ma la patente addù l'ài pijata? | Come guidi?! Ma la patente dove l'hai presa? | Auto che taglia la strada |

### 3.3 Combattimento e azione

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_cmb_01` | Mena, ieni quai se tieni curaggiu! | Dai, vieni qui se hai coraggio! | Inizio rissa / provocazione |
| `uccio_cmb_02` | Moi te passanu le voglie! | Ora ti passano le voglie! | Colpisce un nemico |
| `uccio_cmb_03` | Ahi! Mannaggia... | Ahi! Mannaggia... | Colpito (breve, secco) |
| `uccio_cmb_04` | Nu bastava uno, eh? | Non bastava uno, eh? | Più nemici addosso |
| `uccio_cmb_05` | Spicciatu. N'atru ca ole provare? | Finito. Un altro che vuole provare? | Scontro vinto |
| `uccio_cmb_06` | E mo' fusci! | E ora scappa! | Nemico / situazione di fuga |

### 3.4 Esplorazione del Salento (commenti liberi)

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_free_01` | Mamma mia ce cautu osce... ce me mangiava nu caffè in ghiacciu. | Mamma mia che caldo oggi... cosa mi mangerei un caffè in ghiaccio. | Giorno / caldo estivo |
| `uccio_free_02` | Lu mare de lu Salentu... e iu stìa a Torino intra la nebbia. | Il mare del Salento... e io stavo a Torino dentro la nebbia. | Vicino alla costa (Gallipoli, Otranto, Leuca) |
| `uccio_free_03` | Quanti ulivi sicchi... sta Xylella s'à pijatu tuttu. | Quanti ulivi secchi... questa Xylella si è presa tutto. | Passando in campagna tra ulivi secchi |
| `uccio_free_04` | Tegnu na fame... nu pasticciottu cautu mo' me salvava la vita. | Ho una fame... un pasticciotto caldo ora mi salverebbe la vita. | Passeggiando in paese |
| `uccio_free_05` | Mo' sciamu a vidire ce succede. | Ora andiamo a vedere cosa succede. | Generica / inizio esplorazione |

### 3.5 Fallimento / Sconfitta / Morte

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_fail_01` | Mannaggia... aggiu sbagliatu tuttu. | Mannaggia... ho sbagliato tutto. | Missione fallita |
| `uccio_fail_02` | Troppu tardi... | Troppo tardi... | Timer scaduto |
| `uccio_fail_03` | No... nu pote spicciare così... | No... non può finire così... | Uccio a terra / KO |

---

## PARTE 4 — Pedoni e Automobilisti per strada (NPC)

> Il gioco riconosce in quale paese ti trovi (`SalentoWorld.GetNearestTown`): possiamo far parlare i pedoni nel **dialetto della loro zona**!

### 4.1 Saluti e chiacchiere da marciapiede (quando gli NPC si fermano)

#### Zona Galatina *(Galatina, Noha, Sogliano, Galatone)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_gal_chiac_01` | Uomo | Uè, comu stai? Tuttu a postu? | Ehi, come stai? Tutto a posto? | Cordiale, da piazza |
| `npc_gal_chiac_02` | Uomo | Osce face nu cautu ca se more! | Oggi fa un caldo che si muore! | Sbuffa, lento |
| `npc_gal_chiac_03` | Donna | Vidi quai, lu pane friscu ete già spicciatu! | Guarda qua, il pane fresco è già finito! | Signora con la spesa |
| `npc_gal_chiac_04` | Anziano | Quandu spira tramuntana, se sta comu nu rre. | Quando soffia tramontana, si sta come un re. | Anziano sulla panchina |
| `npc_gal_chiac_05` | Uomo | Sienti, crai sciamu a mare o restamu a fatiare? | Senti, domani andiamo al mare o restiamo a lavorare? | Amichevole |

#### Zona Lecce *(Lecce, San Cataldo)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_lec_chiac_01` | Uomo | Uè, fìgghiu miu! Cce se dice osçe a Lecce? | Ehi, figlio mio! Che si dice oggi a Lecce? | Espansivo |
| `npc_lec_chiac_02` | Donna | Ièu me sta pìgghiu nnu caffè in ghiacciu, ca nu sse respira. | Io mi sto prendendo un caffè in ghiaccio, che non si respira. | Veloce, elegante |
| `npc_lec_chiac_03` | Uomo | Quandu ieni a ccasa, porta nnu pasticciottu! | Quando vieni a casa, porta un pasticciotto! | Al telefono / con un amico |
| `npc_lec_chiac_04` | Anziano | Cquài nna fiata era tutta campagna... mo' sulu macchine! | Qui una volta era tutta campagna... ora solo macchine! | Brontolone simpatico |

#### Zona Grecìa *(Soleto, Corigliano, Melpignano, Cutrofiano)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_gre_chiac_01` | Anziano | Kalimera! Osce scìu a lu mercatu e ccattàu le ulie. | Buongiorno! Oggi è andato al mercato e ha comprato le olive. | Passato remoto tipico della Grecìa |
| `npc_gre_chiac_02` | Donna | Sienti? Osce fice cchiùi cautu de ieri! | Senti? Oggi ha fatto più caldo di ieri! | Passato remoto recente |
| `npc_gre_chiac_03` | Giovane | Stasira se balla pizzica a la chiazza! | Stasera si balla pizzica in piazza! | Allegro |
| `npc_gre_chiac_04` | Anziano | Kalinifta, vagnuni! Chianu cu li motorini! | Buonanotte, ragazzi! Piano coi motorini! | Sera, voce da anziano |

#### Zona Sud / Gallipoli *(Gallipoli, Maglie, Otranto, Tricase, Castro, Ugento, Leuca)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_sud_chiac_01` | Pescatore | Osce lu mare ete oju. Bona pescata! | Oggi il mare è olio (piatto). Buona pescata! | Calmo, sorridente |
| `npc_sud_chiac_02` | Uomo | A Caddhripuli lu tramontu nu lu vince nisciunu! | A Gallipoli il tramonto non lo batte nessuno! | Fiero |
| `npc_sud_chiac_03` | Donna | Mena, ca sta rrìanu li turisti e nu truamu mancu postu! | Dai, che stanno arrivando i turisti e non troviamo nemmeno posto! | Di fretta |

#### Zona Arneo *(Copertino, Nardò, Porto Cesareo)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_arn_chiac_01` | Uomo | Tune addù vai a st'ora? Sta sciamu a la riva! | Tu dove vai a quest'ora? Stiamo andando in riva al mare! | `tune` tipico di Copertino |
| `npc_arn_chiac_02` | Uomo | Pure a mève me piacenu li rizzi, ma chianu cu lu mieru! | Pure a me piacciono i ricci, ma piano col vino! | `mève` tipico di Nardò |
| `npc_arn_chiac_03` | Donna | Li strate d'estate se inchienu de macchine, nu se passa cchiùi! | Le strade d'estate si riempiono di macchine, non si passa più! | `li` al femm. pl. |

---

### 4.2 Pedoni urtati dal giocatore

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_urto_gal_01` | Galatina | Oh! E guarda addù metti li peti! | Oh! E guarda dove metti i piedi! | Infastidito |
| `npc_urto_gal_02` | Galatina | Sinti pacciu?! M'ài tuzzatu! | Sei pazzo?! Mi hai urtato! | Sorpreso/arrabbiato |
| `npc_urto_gal_03` | Galatina | Chianu, fiju miu, ca nu stai currendu a la gara! | Piano, figlio mio, che non stai correndo alla gara! | Anziano rimprovera |
| `npc_urto_gal_04` | Galatina | Spustate nu picca, no? | Spostati un po', no? | Seccato |
| `npc_urto_lec_01` | Lecce | Uè! Spustatibu! Cce siti ciecati?! | Ehi! Spostatevi! Siete ciechi?! | `spustatibu` leccese |
| `npc_urto_lec_02` | Lecce | Ma cce sta faci?! Mo' me stizzu! | Ma che stai facendo?! Ora mi arrabbio! | Arrabbiato |
| `npc_urto_sud_01` | Sud | E camina chianu, ca m'ài fattu cadire! | E cammina piano, che mi hai fatto cadere! | Infastidito |
| `npc_urto_arn_01` | Arneo | Tune sinti scemu o fessa?! | Tu sei scemo o fesso?! | Copertino (`tune`) |

---

### 4.3 Pedoni spaventati / in fuga (pugni, spari, pericoli)

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_fuga_01` | Galatina | Santu Paulu miu! Stu cristianu ete pacciu! | San Paolo mio! Quest'uomo è pazzo! | Urlando mentre scappa |
| `npc_fuga_02` | Galatina | Fusci! Fusci ca sta spara! | Scappa! Scappa che sta sparando! | Panico |
| `npc_fuga_03` | Galatina | Chiamati li carbunieri! Prestu! | Chiamate i carabinieri! Presto! | Urlando |
| `npc_fuga_04` | Lecce | Madonna mia! Scappamu te cquài! | Madonna mia! Scappiamo da qui! | Panico, leccese |
| `npc_fuga_05` | Lecce | Iutu! Lu pacciu! | Aiuto! Il pazzo! | Voce spezzata |
| `npc_fuga_06` | Sud | No, no, no! Lassame stare, iu nu aggiu fattu nienti! | No, no, no! Lasciami stare, io non ho fatto niente! | Spaventato |
| `npc_fuga_07` | Galatina | Mamma mia! Curri, curri! | Mamma mia! Corri, corri! | Fiatone |

---

### 4.4 Quando rubi l'auto a un NPC

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_furto_01` | Galatina | Oh! La macchina mia! Latru! | Oh! La mia macchina! Ladro! | Urlando dietro all'auto |
| `npc_furto_02` | Galatina | Scindi! Scindi ca te scasciu la capu! | Scendi! Scendi che ti spacco la testa! | Furioso |
| `npc_furto_03` | Lecce | Ma cce sta faci?! Ete la macchina te lu tata! | Ma che stai facendo?! È la macchina di papà! | Disperato, leccese |
| `npc_furto_04` | Galatina | Ncora l'aggiu pagare a rate! Fermate! | Devo ancora pagarla a rate! Fermati! | Comico/disperato |
| `npc_furto_05` | Sud | E pija la macchina, basta ca nu me faci male! | E prendi la macchina, basta che non mi fai male! | Impaurito |

---

### 4.5 Automobilisti nel traffico (clacson, tamponamenti, blocchi)

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_traf_01` | Galatina | Mena! Ca lu semaforu ete verde de ieri! | Dai! Che il semaforo è verde da ieri! | Impaziente dal finestrino |
| `npc_traf_02` | Galatina | Oh! M'ài scasciatu lu paraurti! | Oh! Mi hai rotto il paraurti! | Dopo tamponamento |
| `npc_traf_03` | Lecce | Spustati cchiùi ddhai, ca nu se passa! | Spostati più in là, che non si passa! | Dal finestrino |
| `npc_traf_04` | Galatina | Ma comu guiti?! Cu li peti?! | Ma come guidi?! Coi piedi?! | Infastidito |
| `npc_traf_05` | Sud | Va' chianu, ca quai nu ete la pista! | Vai piano, che qui non è la pista! | Rimprovero |

---

## PARTE 5 — Nemici (*Li Fiacchi*, Esattori, Ladri) e Alleati

### 5.1 Nemici — Avvistamento & provocazione

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `cmb_fiacchi_spot_01` | Lecce | Ecculu! Lu nipote te lu pasticceri! | Eccolo! Il nipote del pasticciere! | Riconoscimento, tono duro |
| `cmb_fiacchi_spot_02` | Lecce | Carusi! Sta rria! Pigghiatelu! | Ragazzi! Sta arrivando! Prendetelo! | Urla ai compagni |
| `cmb_fiacchi_spot_03` | Galatina | A ddu vai? Sta festa spiccia moi! | Dove vai? Questa festa finisce ora! | Minaccioso |
| `cmb_fiacchi_spot_04` | Lecce | Lu signor Scrascia te manda li saluti! | Il signor Scrascia ti manda i saluti! | Beffardo |
| `cmb_fiacchi_spot_05` | Galatina | Vagnuni, quai! Nu lu faciti scappare! | Ragazzi, qui! Non fatelo scappare! | Allarme |
| `cmb_fiacchi_spot_06` | Galatina | Mo' te damu nui li pasticciotti... de mazzate! | Ora ti diamo noi i pasticciotti... di botte! | Spavaldo |

### 5.2 Nemici — In combattimento / sotto tiro

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `cmb_fiacchi_fight_01` | Lecce | Spara! Cce stai spettandu?! | Spara! Cosa stai aspettando?! | Urlando |
| `cmb_fiacchi_fight_02` | Galatina | Sta' fermu, fessa! | Stai fermo, fesso! | Sparando / inseguendo |
| `cmb_fiacchi_fight_03` | Lecce | Circondatelu! Nu ppote fusçere! | Circondatelo! Non può fuggire! | Tattico, aggressivo |
| `cmb_fiacchi_fight_04` | Galatina | E mo' vidi ce te fazzu! | E ora vedi cosa ti faccio! | Carica in avanti |
| `cmb_fiacchi_fight_05` | Sud | Li motori suntu nosci! Lassane stare! | I motori sono nostri! Lasciaci stare! | Specifica per i ladri del porto (`s_gallipoli_pirati`) |

### 5.3 Nemici — Colpiti / Sconfitti / Fuga

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `cmb_fiacchi_hit_01` | Galatina | Ahi! M'à pijatu! | Ahi! Mi ha preso! | Dolore, secco |
| `cmb_fiacchi_hit_02` | Lecce | Mannaggia... me sta dole tuttu! | Mannaggia... mi fa male tutto! | Gemente |
| `cmb_fiacchi_hit_03` | Galatina | Stu carusu mena forte! | Questo ragazzo picchia forte! | Sorpreso, col fiatone |
| `cmb_fiacchi_hit_04` | Lecce | Basta, basta! Nu sparare cchiùi! | Basta, basta! Non sparare più! | Resa / fuga |
| `cmb_fiacchi_hit_05` | Galatina | Scrascia nu se la scorda sta cosa... | Scrascia non se la dimentica questa cosa... | A terra, rancoroso |

### 5.4 Alleati in combattimento (`Mesciu Ninu` e `Ninetta`)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|---|
| `ally_ninu_01` | Mesciu Ninu | Gallipoli / Sud | Sta' dietro a mie, fiju! | Stai dietro di me, figlio! | Protettivo, ruvido |
| `ally_ninu_02` | Mesciu Ninu | Gallipoli / Sud | N'atru a terra! Nc'aggiu ncora la manu ferma! | Un altro a terra! Ho ancora la mano ferma! | Soddisfatto |
| `ally_ninu_03` | Mesciu Ninu | Gallipoli / Sud | Attentu a destra! | Attento a destra! | Avviso veloce |
| `ally_ninu_04` | Mesciu Ninu | Gallipoli / Sud | Mena, nchiana ca sciamu! | Dai, sali che andiamo! | Vicino al veicolo |
| `ally_ninetta_01` | Ninetta | Italiano | Uccio, coprimi! | — | Urgenza |
| `ally_ninetta_02` | Ninetta | Italiano | Arrivano da dietro, attento! | — | Avviso |
| `ally_ninetta_03` | Ninetta | Italiano | Via, via, saliamo in macchina! | — | Fuga |
| `ally_ninetta_04` | Ninetta | Italiano | Sei tutto intero? Andiamo! | — | Fine scontro |

---

## PARTE 6 — Vita di piazza, Mercato e Spot *Radio Norma*

### 6.1 Voci d'ambiente (piazza, bar, mercato)

| ID file | Ruolo | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|---|
| `amb_bar_01` | Barista | Galatina | Caffè in ghiacciu cu latte de mandorla! Ci lu ole? | Caffè in ghiaccio con latte di mandorla! Chi lo vuole? | Da bancone |
| `amb_bar_02` | Barista | Galatina | Pasticciotti appena sfurnati! Cauti cauti! | Pasticciotti appena sfornati! Caldissimi! | Richiamo allegro |
| `amb_merc_01` | Pescivendolo | Gallipoli | Pisce friscu de matina! Cozze, rizzi, calamari! | Pesce fresco di mattina! Cozze, ricci, calamari! | Cantilenato da mercato |
| `amb_merc_02` | Fruttivendolo | Galatina | Pomodori, fichi, anguria russa comu lu fòcu! | Pomodori, fichi, anguria rossa come il fuoco! | Voce alta |
| `amb_piazza_01` | Anziano | Galatina | Ahi, li carusi de osce... sempre cu lu telefoninu mmanu! | Ahi, i ragazzi di oggi... sempre col telefonino in mano! | Sorridente, sulla panchina |
| `amb_piazza_02` | Anziano | Galatina | Lu 29 de giugnu la chiazza se inchie comu na fiata! | Il 29 di giugno la piazza si riempie come una volta! | Orgoglioso |
| `amb_piazza_03` | Suonatore | Melpignano | Mena cu lu tamburrieddhu! Pizzica, pizzica! | Dai col tamburello! Pizzica, pizzica! | Festa / concertone |
| `amb_piazza_04` | Tifoso | Lecce | Forza Lupi! St'annu li facimu niri a tutti! | Forza Lupi! Quest'anno li facciamo neri tutti! | Entusiasta |

### 6.2 Spot & Stacchetti *Radio Norma* (dai cartelloni del gioco in `Tools/pubblicita.json`)

| ID file | Prodotto / Jingle | Registro | Testo dello spot | Nota recitazione |
|---|---|---|---|---|
| `radio_norma_01` | **Stacchetto Radio Norma** | Speaker radiofonico (accento salentino) | *Radio Norma! Sempre accesa, comu la nonna... e pizzica la domenica!* | Radiofonico brillante |
| `radio_norma_02` | **Caffè Quinta** | Speaker caldo | *Caffè Quinta: lu caffè de Lecce, tostatu comu na fiata. Senza caffè, la matina nu ncigna!* | Caldo, avvolgente |
| `radio_norma_03` | **Birra Ruffo** | Speaker estivo | *Na Birra Ruffo e passa la calura! Fresca comu lu ientu de tramuntana.* | Fresco, estivo |
| `radio_norma_04` | **Birra Paroni** | Speaker ironico | *Chiamami Paroni, e portamene doi! Bevi responsabilmente... mena!* | Scherzoso |
| `radio_norma_05` | **Pasticceria De Paolis** | Voce Zio Cosimo | *Pasticceria De Paolis, chiazza Santu Pietru a Galatina. Lu pasticciottu originale: se nu te arde la lingua, nu ete nosciu!* | Fatto da Zio Cosimo, simpatico |
| `radio_norma_06` | **Ferrovie del Sud Estremo** | Annuncio da stazione | *Ferrovie del Sud Estremo: Lecce, Galatina, Gallipoli, Otranto, Leuca. Prima o poi... arriviamo!* | Tono da altoparlante stazione, ironico |
| `radio_norma_07` | **Banca Impopolare Pugliese** | Speaker veloce | *Banca Impopolare Pugliese: i tuoi soldi, i nostri interessi. Mutui a tassi... ne sentimu!* | Spot comico stile GTA |
| `radio_norma_08` | **La Notte della Tarantola** | Speaker entusiasta | *Torna a Melpignano La Notte della Tarantola! Tamburrieddhi, pizzica e lu sule ca nasce. Nu mancare!* | Carico, da evento |

---

---

---

---

---

---

---

---

---

## PARTE 7 — Forme dialettali da confermare

Prima di registrare, controlla queste forme (le altre sono già state riviste; le regole sono nella skill `salento-dialetto`):

- **Capitolo 1:** *Sùsite!* · *la putéa* («la bottega») · *aggratis* · *te scippa le ricchie* · *Simana ca ene* ·
  *Tieni lu nasu de sìrata* · *se ne sta scìa a pùttane* («va a rotoli») · *sta parla* / *stamu facimu* ·
  *nu à mai bisugnatu* · *se freddà* · *chiantàu* / *nascisti* · *ete toa* · *dò milioni* · *passa te l'ufficiu*
- **Capitoli 2–6:** *Cuntali* · *Spiegali* · *nu la tuccare* · *Ieu tegnu nu core* · *Ce faci cu quiddhe carte?* ·
  *Aggiu turnatu* · *Megghiu de no* · *nu me ole cchiùi vidire* · *nu nc'è vinutu mancu nu cane* · *n'atru picca* ·
  *s'à mpazzita* (la crema) · *Iu caccio sulu li rizzi* · *tèniti li tornanti?* · *fore de lu finestrinu* · *avìa dittu* ·
  *ammucciatu* · *zinzuli* · *pèndenu* · *se ne ole scire* · *Dàmme la manu, sù* · *Me sta faci diventare onestu* ·
  *se stutanu* · *scotu* («sciolto») · *se ne scìu* / *scìu a fatiare* · *fusciu* / *fusciutu* · *Lu libru de li piacìri* · *n'atra fiata*
- **Lecce:** per «nessuno» i leccesi dicono *nisciunu* (scelta provvisoria) o *ceddi*?
- **Fuori missione (Parti 3–6):** *guitare* / *guidare* · *tuzzare* («urtare») · *aiutu!* · *tegnu premura* o *tegnu prescia* ·
  i costrutti *sta spara* / *sta rria*
