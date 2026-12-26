# Cosa c'è nel gioco, nei dettagli

La versione corta è nel [README](../../README.md). Qui c'è tutto, argomento per argomento.

- **Il mondo**: [Mappa del Salento](#mappa-del-salento) · [Paesi reali](#paesi-reali) · [Centri storici](#centri-storici) · [Strade, muretti e tetti](#strade-muretti-e-tetti) · [Chiese e piazze](#chiese-e-piazze) · [Viabilità e segnaletica](#viabilità-e-segnaletica) · [Semafori](#semafori) · [Locali](#locali) · [Vita in strada](#vita-in-strada) · [Cielo](#cielo) · [Stile PS2](#stile-ps2)
- **Storia e missioni**: [Storia](#storia) · [Sistema missioni](#sistema-missioni) · [Scene delle missioni](#scene-delle-missioni)
- **Giocare**: [HUD](#hud) · [Combattimento](#combattimento) · [Polizia](#polizia) · [Veicoli e barche](#veicoli-e-barche) · [Aeroporto militare](#aeroporto-militare) · [Attività](#attività) · [Radio](#radio) · [Animazioni](#animazioni)
- **Modelli e modding**: [Modelli 3D](#modelli-3d) · [Veicoli e pubblicità](#veicoli-e-pubblicità) · [Modding](#modding)

## Il mondo

### Mappa del Salento

- Generata a runtime da `world.json`.
- **Costa** vera da OpenStreetMap: circa 2.400 punti, allineata ai paesi di mare.
- **Dove finisce la mappa** (sulla terra: a nord sopra Casalabate, a ovest oltre Torre Colimena) non ci sono montagne finte: la campagna continua, ma corrono uno dopo l'altro campi fotovoltaici recintati, muri a secco alti, muri di masseria e canali con le canne. La litoranea, poco sopra Casalabate, si ferma a un cantiere che non finisce mai; le due linee del treno per Brindisi e Manduria si vedono proseguire oltre la recinzione, ma lì c'è un tronchino. Chi passa lo stesso si ritrova sulla strada più vicina; in mare aperto la barca vira da sola.
- **32 paesi**: Galatina, Lecce, Gallipoli, Otranto, Leuca, Casarano, Soleto, Aradeo, Tuglie, Salice Salentino, Squinzano, San Pancrazio... con le marine di Frigole, San Foca, Santa Maria al Bagno e Santa Caterina, e Torre Colimena in fondo a nord-ovest.
- **Superstrade** a doppia carreggiata (SS101 Lecce–Gallipoli, SS16 Lecce–Maglie–Otranto, SS274 Gallipoli–Leuca) con guard-rail, svincoli, cavalcavia e cartelli come quelli veri.
- **Statali, provinciali e litoranee**: da un paese ai vicini si va quasi sempre diretti, e lungo tutta la costa: da sopra Casalabate a Frigole, San Cataldo, Otranto, Leuca, Gallipoli e Porto Cesareo.
- **58 stradine di campagna** dove passano quelle vere (Trepuzzi, Vernole, Leverano, Presicce, Minervino, Alezio...), fino a Punta Palascia, all'uliveto di nonna, a Casalabate, alle torri sulla costa di Porto Cesareo e di Nardò e a qualche spiaggia.
- **Ferrovia** con 21 stazioni (tutti i paesi del gioco che ce l'hanno nella realtà): binari con traversine, ghiaia ed erbacce, passaggi a livello con le sbarre. Il giro è quello delle linee vere, comprese la Gallipoli–Casarano che passa accanto a Taviano e le due che escono dalla mappa.
- **Ponti e sottopassi** dove ci sono davvero: cavalcavia su terrapieni d'erba con travi, piloni e reti, ponti di ferro su spalle di tufo per il treno. A Otranto la tangenziale passa su due viadotti alti più di 20 metri, coi piloni nella valle e le stradine sotto.
- **Stazione di Lecce** vera: atrio che si attraversa a piedi, orologio, pensiline sulle quattro banchine, lo scalo e i tronchini in fondo ai binari.
- **Uliveti**, anche quelli seccati dalla Xylella. Quello di nonna Tetta è mezzo sano e mezzo secco, con l'aia, le reti per la raccolta e il casolare crollato in cui si entra. Poi pini, lecci, palme e pajare.
- **Muretti a secco** di pietre vere tutte diverse (con tratti crollati) e guard-rail ai bordi delle strade, messi dove li segnano OpenStreetMap e la carta della Regione e alternati a tratti aperti da cui si esce nei campi.
- **Campi** di forma e misura diversa orientati come la strada vicina, divisi da muretti a secco con i varchi e da stradelle bianche.
- **Monumenti**: Guglia di Soleto, Faro di Leuca, castelli, chiese in pietra leccese.
- Distanze fra paesi in scala ~1:3 (un po' più larghe attorno a Galatina, se no i paesi si toccano), paesi in scala 1:1.
- **Rilievo** vero: dentro i paesi le quote misurate di vie, case e curve di livello (errore tipico sulle vie 5-10 cm), fuori il modello Copernicus. Galatina ~76 m, le serre fino a ~190 m. Strade e paesi seguono salite e discese.
- **Falesie** a picco da Otranto a Leuca, a Porto Selvaggio e a Sant'Andrea, alte come quelle vere fino a 26 m, con strati di calcare, grotte e frane da cui si risale; scogli bassi con le pozze dove la costa è bassa.
- **Spiagge**: quasi 29 km, dove sono davvero. Sabbia chiara sullo Ionio e dorata sull'Adriatico, battigia, posidonia, dune con la staccionata, acqua bassa e turchese in cui si cammina prima di nuotare.
- **Lidi**: un'ottantina, con ombrelloni e lettini, chiosco, cabine, bagnino e pedalò (c'è anche il Lido Ombrellone Selvaggio della radio), e in mezzo la spiaggia libera.
- **Gente in costume** che prende il sole, fa il bagno, passeggia sulla riva e sta al chiosco: tanta a metà mattina e nel pomeriggio, meno a pranzo o col brutto tempo, nessuno di notte.
- **Campagne** dall'uso del suolo vero della Regione Puglia: uliveti e seminativi a campi, pinete, macchia, incolti, spiagge di sabbia e scogliere, ognuno dov'è davvero. I suoli e i campi sono sfumati fra loro da uno shader, e attorno al giocatore ci sono ciuffi d'erba, cespugli e sassi.
- Nei campi vigne, orti con lo spaventapasseri, serre, pannelli solari, balle di fieno e papaveri, fichi d'India e agavi lungo i muretti, casolari (anche in rovina), pozzi, vasche, traìni, menhir, dolmen e specchie, e i pali della luce lungo le strade.
- I palazzi restano dritti (piani e tetti orizzontali, la base scende fino a terra).
- Anteprime: [il rilievo](rilievo_anteprima.png) e [l'uso del suolo](suolo_anteprima.png).

### Paesi reali

- Tutti i 32 paesi hanno vie, piazze, parchi, binari ed edifici presi da OpenStreetMap.
- Sagome degli edifici dal DBT Puglia e altezza vera casa per casa dalla Carta Tecnica Regionale (41.000 corpi di fabbrica misurati).
- Isolati veri tutti al loro posto, anche al bordo del paese.
- Larghezza vera delle vie, marciapiedi rialzati con cordolo, alberi, arredi, aree verdi e muri di cinta in tufo al loro posto.
- Squinzano, a nord di Lecce, è l'ultima fermata prima di Brindisi: la stazione col suo piazzale, il centro storico attorno a Piazza San Nicola, il viale largo di Piazza Vittoria e, oltre i binari, il Santuario dell'Annunziata. Via Diaz passa sotto la ferrovia, come nella realtà.
- San Pancrazio Salentino, nell'angolo a nord-ovest che prima era tutto campagna: Piazza Umberto Primo con la chiesa madre, il corso dritto fino a Via Taranto, i quartieri fitti di case basse e, oltre la ferrovia per Manduria, la parte nuova. Ci si arriva da Salice in auto o in treno, e da lì parte la strada per Avetrana e Torre Colimena.
- Appena fuori San Pancrazio, in fondo a una stradina che parte da Via San Donaci, c'è la **vecchia pista dei bombardieri** della guerra: 1.300 metri di lastre di cemento spaccate, con l'erba nei giunti e i cespugli ai bordi, tutta dritta e in piano. Ci si corre in auto e ci si può atterrare col jet. All'inizio ci sono i **due bunker** di guardia, e si entra.
- Frigole, il borgo di bonifica a nord-est di Lecce: le case basse attorno alla chiesa di Santa Maria Goretti, la pineta, i campi, la spiaggia coi lidi e il porticciolo. Dietro il ponte ci sono la darsena, il canale fino al bacino di Acquatina e il piazzale con un centinaio di barche tirate a secco, messe in fila come nella foto aerea.
- Ogni paese si costruisce quando ti avvicini e si smonta quando ti allontani.
- Nei paesi di mare c'è la costa vera, che scende in acqua con scogli, spiagge, banchine e massi, e i porti hanno pontili, fanali e più di 2.000 barche ormeggiate dove stanno nella realtà.
- Gallipoli vecchia c'è tutta: l'isola intera sul suo pianoro, chiusa dalle mura a picco sul porto e sulla spiaggia della Purità. La piazza del castello sta in alto e la banchina delle barche sette metri più sotto; dal ponte si scende a piedi, per due scalinate, al parcheggio e al mercato del pesce. Nella città nuova piazza Malta e il lungomare Marconi stanno sopra il loro muro, col mare davanti.
  - Ci si arriva dal ponte del Seicento, con le arcate sull'acqua e la ringhiera fra i pilastrini bianchi. Sotto la curva c'è il mercato del pesce, con le tettoie, i banchi e gli ombrelloni.
  - Di fronte, nel porto, c'è il ristorante Malechiaro sul suo pontile di legno: ci si arriva dalla passerella, si entra in sala e si sale in terrazza.
  - Sul Corso Roma, da tutta la città vecchia, si vede il Palazzo di Vetro: la torre scura di 52 metri sospesa sopra una base a fasce chiare.
- I palazzi alti fuori dai centri storici sono condomini degli anni '60-'80, ognuno diverso: intonaco, mattoncini o mosaico, balconi pieni o con la ringhiera, tende da sole, panni stesi, condizionatori, parabole, verande chiuse, vetrocemento sulle scale, antenne e botteghe al piano terra. Prima erano case antiche tirate su fino a dieci piani. Di notte si accendono le finestre, qualcuna presto e qualcuna tardi.
- Otranto vecchia ha le sue: bastione sul porto, Torre Matta, Porta Terra e Porta Alfonsina da attraversare, il castello dentro il fossato coi pini, dove si passeggia sotto i ponti ad archi; la piazza della Cattedrale in salita; fuori, lungomare, riviera e porto sopra i loro muraglioni, coi tornanti e le scalinate che scendono al mare.
- A Melpignano, dietro le ultime case a levante, c'è la cava di pietra leccese: una buca bianca larga 150 metri e profonda più di venti, con le pareti tagliate dritte dalla sega. Si guarda dal muretto di Via Maiorano e si scende fino in fondo, a piedi o in auto, da nord-est. Più a sud, oltre la stradina, ce n'è una seconda, con la rampa dei camion e le cataste di blocchi pronti da caricare.
- Nelle vie in salita gli isolati sono file di case a gradini, ognuna alla sua altezza, con porte e serrande a livello della strada e un piano in più dove il terreno scende (Castro, Otranto, Leuca, via De Pace a Gallipoli).
- Nei cortili, negli orti e in campagna ci sono capanni, garage e stanzini bassi, circa 5.000 in tutti i paesi: intonaco, tufo, blocchi o lamiera, con la porticina o la basculante e il tetto piano o a falde.
- Le marine nate nel Novecento (Porto Cesareo, San Cataldo, Torre San Giovanni, San Foca, Santa Maria al Bagno, Torre Colimena) non hanno un centro storico finto: vie asfaltate, case moderne, scoglio libero, spiagge, giardini e pinete dove stanno davvero (13.000 alberi e cespugli dalla foto aerea della Regione). A Santa Maria e a Santa Caterina il lungomare corre alla sua altezza vera, 4-6 metri sul mare, sopra un muro di pietra col muretto basso: agli scogli, alle spiagge e ai moli si scende da otto scalette e tre rampe. Anche a San Foca il lungomare sta in alto sul suo muro, con la terrazza rotonda sulla spiaggia, la Torre sopra il porto, le scalette e la discesa alla sabbia; a Torre San Giovanni Corso Annibale corre sopra gli scogli, con sette scalette, e il mare entra nel canale: 330 metri d'acqua fra due sponde di pietra, in cui si cammina passando sotto quattro ponti. A Torre Colimena il lungomare non ha muro, come dal vero: corre in alto sugli scogli, da 4 metri a ponente a uno e mezzo vicino al porticciolo.
- Castro sta alla sua altezza vera, quasi cento metri sopra il mare, e scende al porto per la pineta. Il porto è a piani, come nella realtà: banchina, camminamento a mezza costa, piazza e parcheggio, borgo della marina, coi muri di sostegno e le scalinate fra l'uno e l'altro. Una strada scende dalla litoranea alla Grotta Zinzulusa.
- Fra Castro e Leuca la litoranea scende fino al mare a Tricase Porto, accanto a una caletta di sabbia fra gli scogli, e poi risale.
- A Leuca la collina del faro è quella vera: 5.500 alberi al posto giusto (pini, lecci, lentischi, ulivi), prati secchi e scogliera presi dalle mappe e dalla foto aerea della Regione, sentieri. La cascata dell'Acquedotto e le due scalinate gemelle sono quelle vere: si salgono dalla piazza della colonna romana al belvedere, girando attorno al muro a metà e in cima, e ogni sera dalle 20:30 alle 23:30 l'acqua scende fra le rocce, illuminata a colori (dal vero succede poche sere l'anno). In cima il faro com'è davvero: torre ottagonale bianca, porta sul piazzale e lente nella lanterna. Sul piazzale, davanti agli archi, la statua di bronzo di papa Benedetto XVI.
  - In cima il piazzale del santuario è in piano, con i suoi monumenti: la colonna con la Madonna, il portico ad archi da attraversare verso il mare, la croce del 1901 con le iscrizioni, la Croce Pietrina nella pineta e la colonna romana in fondo alla cascata.
  - Il lungomare corre sopra il suo muro, col belvedere rotondo e la scala che scende agli scogli e alla spiaggia; la strada alta e la rotonda della colonna romana stanno fino a sei metri sopra il porto.
  - Il molo del porto è quello vero: piazzale di cemento, massi verso il mare aperto e, fra i due bracci, lo specchio d'acqua chiuso.
- Monumenti alle coordinate reali.
- Anteprima: [tutti i paesi sulla mappa](minimappa.png).

### Centri storici

- Intonaci diversi casa per casa (calce a pennello, frattazzo, spruzzato fine), con la vernice vecchia che si sfoglia.
- Pietra leccese in conci da 25-30 cm, dorata, chiara o vecchia: ogni chiesa ha la sua.
- 46 stili di facciata da foto vere: case a corte, a schiera, palazzi e botteghe del centro di Galatina; pietra leccese a vista, balaustre e balconi lunghi a Lecce, Nardò, Galatone, Copertino e Maglie; calce bianca e case pastello nei paesi di mare.
- Ogni paese usa soprattutto gli stili della sua zona.
- Crepe, intonaco caduto sul tufo, vernice sfogliata, colate e macchie d'umido sparsi a caso (`Facciata.shader`), diversi da casa a casa: qualcuna quasi pulita, qualcuna malmessa.
- Tende dei negozi una diversa dall'altra (`SiepiTende.cs`): a tinta unita, a righe larghe, strette o doppie, con fasce e bordi chiari; a telo, a cappottina o spezzate; orlo dritto, a smerli, a punte o a merli; nuove o scolorite dal sole.
- Finestre, portali, balconi ed edicole votive (teca a vetri, nicchia, cornice barocca, con santi diversi, anche San Paolo) sono pezzi 3D sopra il disegno.
- Vie del centro a chianche dove lo sono davvero, qualche centimetro sotto l'asfalto; le altre sono asfaltate, con marciapiedi, STOP e posti auto.

### Strade, muretti e tetti

- Chianche di calcare chiaro nei centri, marciapiedi a mattonelle, sterrati e pietrisco con la loro grana, guaina a teli sui tetti piani.
- Tre versioni per tipo: asfalto nuovo sulle vie principali, consumato o rattoppato sulle altre, con buche, toppe, scavi e crepe sparsi a caso (`Asfalto.shader`), mai uguali da una via all'altra.
- Pajare in pietra chiara, dorata o vecchia coi licheni a seconda della zona.
- Coppi e prati dei parchi misti, nuovi o vecchi, verdi o secchi.
- Siepi e fioriere di otto piante (pitosforo, alloro, lentisco con le bacche, rosmarino, oleandro, bouganvillea, gerani, mezza secca), squadrate, bombate o a cespugli, coi ciuffi che spuntano dal bordo (`Tools/genera_texture_suoli.py`).
- Siepi basse attorno ai parchi, coi varchi per entrare, e villette di periferia arretrate, col giardino davanti, la siepe e i pilastrini del cancello.

### Chiese e piazze

- Le chiese dei paesi senza un modello proprio hanno i fianchi con lesene, finestroni e porta laterale, e la facciata sul lato giusto (controllato paese per paese sulle foto aeree della Regione): barocca a due ordini con volute, nicchie dei santi e campanile a cupoletta di maiolica, romanica a capanna col rosone e il protiro, intonacata col campanile a vela, cappella.
- Davanti, il sagrato a chianche con i gradini e i paracarri.
- Al centro di molte piazze grandi una fontana in pietra leccese o una colonna votiva col santo; statue, busti, croci, stele e monumenti ai caduti stanno dove sono davvero; gradini di pietra davanti ai portoni delle case vecchie.
- Modellati sul vero, con colonne, telamoni, santi scolpiti, stemmi e iscrizioni:
  - **Galatina**: la Chiesa Madre e la Torre dell'Orologio; su Corso Federico Mezio la Chiesa del Carmine, con la facciata del 1724 piena di statue, il portale con la Madonna sui cherubini e il sagrato rialzato fra le palme, dove si entra a piedi dal cancello di destra; in Via Vito Vallone la Chiesa di San Biagio, con gli archi antichi murati in facciata, i cavalli alati sul portale, il finestrone del 1619 e il sagrato più basso della strada; in Via Marcantonio Zimara la Chiesa dei Battenti, dal muro liscio e dal portale tutto scolpito: la Madonna che apre il manto sui confratelli, colonne e girali, i draghi sui parapetti dei gradini; su Corso Re d'Italia, davanti a Piazza Dante, Santa Maria della Grazia, con la grande facciata a volute, gli angeli seduti sul portale, i vetri colorati e, a destra, il cancello coi pilastri che dà sul prato; in fondo a Via Pietro Cavoti l'Addolorata, stretta e alta, con la Madonna trafitta dalla spada nella nicchia, il finestrone tondo a tessere colorate e i due vasi di foglie sui lati.
  - **Lecce**: Santa Croce, la Colonna di Sant'Oronzo, il mosaico della lupa nel pavimento della piazza (lo stemma della città, in mezzo all'ovale di basole scure), la Basilica del Rosario, Sant'Irene dei Teatini (con la porta di rame verde e la lupa della città sotto il leccio), San Matteo (con la facciata curva, la "colonna del diavolo" e il campanile a vela) e il Sedile con la chiesetta di San Marco (si entra nella sala a vetri, dove c'è la statua antica di Sant'Oronzo). Accanto al Sedile, l'anfiteatro romano scavato nella piazza: si scende sul camminamento, fra i pilastri e gli archi in rovina, sulle gradinate e nell'arena, quasi 7 metri sotto. Dietro il convento di Santa Chiara c'è il teatro romano, 5 metri sotto la strada: si entra dal cancello all'angolo, si scende fra i gradoni col muschio fino all'orchestra e si sale sul palco di roccia. Alle porte della città, Porta Rudiae coi tre santi e i busti dei fondatori leggendari (si passa sotto in auto da Via Libertini) e Porta San Biagio, con la lupa sotto il leccio, lo stemma dei Borbone e il santo in cima. Sul viale che porta il suo nome c'è la Torre del Parco (1419): si passa in auto sotto i due archi, a piedi si sale lo scalone fino alla terrazza coi tavolini, si attraversa il ponte di legno e si scende nel fossato. Vicino a Piazza Sant'Oronzo c'è il Teatro Apollo: si salgono i gradini e si passa fra le colonne del portico (le porte sono chiuse); dietro, il palazzetto col balcone traforato. In via Rubichi c'è la Chiesa del Gesù: in cima il pellicano coi piccoli, sotto i simboli della Passione, sopra la porta i due angeli e il sole col monogramma IHS. In piazzetta Tancredi c'è la Chiesa del Carmine: statue nelle nicchie, la Madonna nella ghirlanda sopra la porta e, dietro, il campanile coi balconcini e la cupola di maiolica a rombi verdi e bianchi. In Piazza Vittorio Emanuele II c'è la Chiesa di Santa Chiara: la facciata si piega ai lati, le nicchie sono vuote con la conchiglia in cima, sopra la porta due putti reggono la ghirlanda e in alto, dietro la facciata, ci sono le due campane. In Piazza Sant'Oronzo c'è la Chiesa di Santa Maria della Grazia: si salgono nove gradini fino alla porta fra le colonne, coi due santi nelle nicchie, i putti attorno alla Madonna, il finestrone col balcone e la statua in cima. Dove si incontrano Via Manfredi e Via Gualtiero I di Brienne c'è la chiesa di Sant'Angelo, dedicata a Santa Maria di Costantinopoli, con la facciata lasciata a metà: sotto aquile a due teste, nicchie, putti e la Madonna sul portale, sopra colonne tagliate a mezza altezza e un muro nudo (la porta è chiusa). In Via Imperatore Adriano, fra i lecci, il santuario di Sant'Antonio a Fulgenzio: due campanili gotici con le croci traforate, il rosone a vetri blu, la ghiera di foglie e il santo di bronzo sopra la porta, dietro la cancellata verde sempre aperta. Su Viale XXV Luglio, accanto al castello, c'è il Teatro Politeama Greco (1884): portoni verdi con le borchie, lanterne di ferro, la maschera che ride sotto l'arcone e le locandine nelle bacheche, dall'Aida a una notte di pizzica (le porte sono chiuse).
  - **Nardò**: il Castello Acquaviva, con la facciata a bugne, i torrioni, il mastio e il cortile dove si sale la scala; la Cattedrale, con la facciata del Settecento e il campanile; il Teatro Comunale, con la scalinata e i lampioni; San Domenico; Sant'Antonio da Padova, bianca e gialla, col fastigio a volute e gli obelischi; la chiesa del Carmine, coi leoni ai lati della porta sotto il grande arco, e accanto il portale del convento dove si entra nell'androne; San Francesco da Paola su Via Roma, bianca, con le grandi volute ai lati, la croce in cima e la scalinata tonda da salire; Santa Chiara su Via Zuccaro, di pietra dorata, coi puttini seduti sui festoni, le nicchie vuote, il portone verde intagliato e il cornicione annerito dove cresce l'erba; il Tempietto dell'Osanna in mezzo alla rotatoria fuori Porta San Paolo, dove si sale dalla passerella.
  - **Soleto**: la Guglia di Raimondello e, attaccata, la Chiesa Madre dell'Assunta, col portone mezzo nascosto dietro la torre, i contrafforti e il campanile delle campane; in via Ospedale la chiesetta trecentesca di Santo Stefano, rosa, col rosone e il campanile a vela.
  - **Copertino**: la Basilica di Santa Maria ad Nives, la chiesa madre, col campanile di 35 metri pieno di colonne, il portale dei due leoni sulla piazza, i portoni sulla facciata e il sagrato a tre gradini coi vasi. E il Santuario di San Giuseppe, il santo che volava: facciata curva a due piani color miele, col portale bianco, le volute, le guglie e la croce in cima. Su Via Magistrato Mariano la chiesa del Rosario, di mattoni rossi e pietra: due rosoni traforati, la croce di ferro sul frontone, il campanile con l'orologio e, sotto, il calvario di marmo nel suo recinto.
  - **Otranto**: la Basilica di San Pietro, chiesetta bizantina coi tetti di coppi, il tamburo tondo e le tre absidi; la Torre dell'Orologio in piazza del Popolo, col quadrante verde a numeri romani, le due campane nella vela e la casetta con la terrazza accanto; sul lungomare il Monumento agli Eroi e ai Martiri del 1480, con la figura di bronzo coronata che stringe la croce e la bandiera, a dieci metri da terra.
  - **Corigliano d'Otranto**: la Chiesa Madre di San Nicola, con la torre di guardia diventata campanile, il portale scolpito del 1573 e la scala fra le due aiuole; la Torre dell'Orologio in piazza San Nicola, col quadrante fra le testine alate, le due campane nella vela e, sul fianco, lo stemma e il vecchio quadrante dipinto.
  - **Gallipoli**: la Cattedrale di Sant'Agata; San Francesco d'Assisi sulla Riviera, con la facciata curva, il portico dove si entra a piedi e la cappella a otto lati; poco più in là, davanti alla spiaggia, Santa Maria della Purità, la chiesa bianca degli scaricatori del porto, coi tre pannelli di maiolica in facciata, la croce di ferro della Passione e il campanile a vela. Sul porto, prima del ponte, il Santuario di Santa Maria del Canneto: si salgono i gradini e si entra a piedi nella loggia dai tre archi (le porte della chiesa sono chiuse). Nel centro storico, in Via Antonietta De Pace, la chiesa di San Giuseppe e della Buona Morte: un lungo muro ocra quasi senza finestre, col portale del Cinquecento mangiato dal sale. Sulla Riviera, davanti al mare, Santa Maria degli Angeli: bianca, con due porte gemelle, un grande pannello di maioliche con la Madonna sopra l'isola di Sant'Andrea e una croce di pietra a raggi in cima. Lì vicino San Domenico al Rosario, color miele: la facciata piega in tre, con lesene scanalate, nicchie a conchiglia, cherubini sotto le finestre e una tenda rossa nella porta mezza aperta. Accanto, l'oratorio del Santissimo Crocifisso, crema e arancio: due porte uguali, un pannello di maioliche con la Madonna e i frati e, in alto, una nicchia tutta scolpita con una croce di tronchi e la scritta «In hoc signo vinces». Accanto a San Francesco, in Via Raymondo Alessandro Pasca, l'oratorio dell'Immacolata: ocra e azzurro, con due porte a timpano, un finestrone con la stella a sei punte, il cornicione scrostato dal sale e davanti le aiuole di piante grasse. Sulla banchina del porto, fra la piazza e le barche, la cappellina di Santa Cristina: una scatola bianca col tetto di coppi, un frontoncino di tufo sopra la porta e due palle di pietra agli spigoli. Nella città nuova, su Piazza Tellini, la chiesa del Sacro Cuore: quattro pilastri di pietra chiara che salgono fino a 25 metri, tre portali a triangolo, un mosaico, un grande rosone e il campanile con l'orologio. Dal cancello aperto si entra a piedi nel cortile con gli ulivi.
  - **Galatone**: la Porta San Sebastiano, con le quattro colonne, gli stemmi e la statua del santo in cima, da cui si entra nel centro in auto o a piedi; la Chiesa di San Sebastiano, con la facciata a due piani, il finestrone traforato e i due leoni ai lati della porta; il Santuario del Crocifisso, la Chiesa Madre dell'Assunta col suo campanile a tre piani, il Castello con la torre a scarpa, il portale a bugne e il cortile dove si entra a piedi, e tutto il suo centro storico.
  - **Maglie**: il Duomo, con la facciata ondulata e il campanile di 47 m. In Piazza Aldo Moro il Municipio, col portico a cinque archi dove si cammina, i draghi di ferro che reggono le luci e, in cima, l'orologio fra il Tempo con le ali e un putto; davanti, dentro la cancellata, il monumento di marmo a Francesca Capece, la signora anziana che dà il libro e la croce a un ragazzo.
  - **Santa Maria al Bagno**: le Quattro Colonne, i bastioni della Torre del Fiume rimasti in piedi dopo il crollo. Dalla scala accanto alla rotonda si sale sulla terrazza e si gira fra le torri.
  - **Santa Caterina**: la torre costiera in cima alla pineta sopra il porticciolo, con le caditoie, i merli rotti e la torretta di guardia. Si sale lo scalone di pietra fino alla porta (chiusa) e si passa sotto i suoi archi.
  - **Tuglie**: Piazza Garibaldi intera e sui suoi livelli veri. La Chiesa Madre con la torre dell'orologio e il sagrato rialzato, il Monumento ai Caduti e, in fondo, il muro ad archi con la scalinata che porta alla strada alta, quasi 6 metri sopra, che poi scende dietro la chiesa.
  - **Casarano**: Via Roma coi suoi livelli veri, asfaltata coi marciapiedi in pietra. La collina di Via Vitali sta due metri e mezzo sopra la via e ci si sale con la scalinata larga; una scala d'angolo gira nel vicolo di corte II Vitali, un'altra scende in Via Principe Amedeo, e il giardino della chiesa dell'Immacolata ha il suo muretto e i suoi gradini. In Piazza Umberto I la strada davanti ai negozi corre più bassa del passeggio alberato: in mezzo il muro e una scala. Corte III Mazzini è una stradina infossata.
  - **Ugento**: la Cattedrale di Santa Maria Assunta, col pronao a quattro colonne bianche, lo stemma del vescovo in cima, la scala della porta laterale nel vicolo e il campanile con le campane; il Castello con la torre tonda, le due logge sul bastione e il cortile, dove si entra dal portone; e le tre strade sotto il castello alle loro quote vere. Via Castello corre col suo marciapiede sopra un muro alto fino a due metri, Via Monterotto le passa sotto e Via dei Cesari sta in cresta; da lì i vicoli scendono con sette scalinate, dai tredici gradini di Vico Gradoni alla cordonata larga di Salita Brancia.
  - **Aradeo**: la Porta San Nicola con la Torre dell'Orologio. Si passa sotto l'arco, a piedi o in auto; sopra ci sono il santo nella nicchia, l'orologio e le campane nella gabbia di ferro.
  - **Salice Salentino**: la Chiesa Madre di Santa Maria Assunta, con la facciata a volute e guglie, i santi nelle nicchie, l'Assunta coi due putti sopra il portone e il campanile con la cupolina di maioliche a zig zag.
  - **Torre Colimena**: la torre costiera del 1568 in riva al mare, con le caditoie, i merli rotti, il camino a obelisco sul terrazzo e la scala di pietra su tre archi, fra i fichi d'India e le agavi. Si sale a piedi fino alla porta.
  - **San Foca**: la torre costiera del 1568 davanti al porto, tutta a scarpa e intonacata, con le nicchie ad arco, l'antenna della Guardia Costiera sul terrazzo e la piazzola coi muretti di pietra.
  - **Cutrofiano**: la Chiesa Madre di Santa Maria della Neve, con la facciata chiara del 1894, le porte verdi, i rosoni a stella anche sui fianchi bianchi e il campanile con la cupolina di maioliche verdi a zig zag. Si sale dai gradini o dalla rampa di lato.
  - **Sogliano Cavour**: la Chiesa dell'Annunziata, con la facciata dorata del 1660, la Vergine sul portale e i due santi senza testa nelle nicchie, e accanto il Municipio bianco con l'arco di pietra e le bandiere.
  - **Corsano**: la Chiesa dell'Immacolata, detta la Congrega, con la facciata del Settecento che si piega ai lati, le lesene rosate, la Madonna nell'ovale sulla porta e il campanile a vela con la campana. Davanti c'è il sagrato di pietra col muretto. In Piazza Umberto I la chiesa madre di Santa Sofia, di pietra dorata coi due torrini e il rosone; poco più in là San Biagio, la chiesa rosa a sei lati del 1967 col campanile di mattoni a tre punte e la statua del santo sul portico, e la cappellina di San Bartolo del 1714 col campaniletto a vela.
  - **Noha**: la Torre dell'orologio del 1861, rossa e azzurra, con l'aquila di pietra che tiene il quadrante e le due campane in cima; e le Casiceddhre, tre palazzetti in miniatura di pietra leccese che spuntano dal muro sopra il portale di Via Castello.
- Accanto a San Domenico c'è Piazza Salandra intera: la Guglia dell'Immacolata, il Palazzo di Città col loggiato aperto, il Sedile con le vetrate e San Trifone.
- Sulla costa a nord di Porto Cesareo ci sono le sue tre torri, ognuna sulla propria punta di scogli e con la sua stradina: **Torre Lapillo**, del 1568, coi merli consumati e lo scalone su tre archi che si sale a piedi; **Torre Chianca**, col piede largo e le caditoie fino in cima, dentro la staccionata di legno; e i **ruderi di Torre Castiglione**, un cumulo di pietre coi mozziconi dei muri, dove si sale da un sentierino fra i massi.
- Più a sud, sulla costa alta di Nardò, sopra la baia di Uluzzo, c'è la **Torre Uluzzo** mezza crollata: intero solo il lato verso il mare, squarciati gli altri, con l'erba cresciuta fra le macerie del piano alto.
- Fra Porto Selvaggio e Santa Caterina, a picco sul mare, la **Torre dell'Alto**: la più bella della costa di Nardò, quadrata, coi beccatelli e lo scalone di pietra su tre archi. Si sale fino alla porta; alle spalle arriva la pineta.
- Più a nord la costa si abbassa: **Torre Inserraglio**, tozza e scrostata, con una casa a due piani appoggiata addosso, in mezzo alle tamerici.
- Sulla spiaggia di **Torre Sant'Isidoro** c'è una delle torri grandi di Nardò: rosa di intonaco vecchio in basso, grigia in alto, coi merli e la torretta. Si sale lo
  scalone fino alla porta, e sotto il suo arco si passa a piedi.
- Più a nord ancora, sulla punta di roccia bianca, **Torre Squillace**: pietra mangiata dal vento, la torretta senza tetto e lo scalone su due archi, dentro un
  recinto di pietre a secco. Si sale fino alla porta.
- Sulla litoranea a sud di San Foca c'è la **Grotta della Poesia**: ci si tuffa nella vasca dalla roccia, si risale dalla scaletta scavata e si esce in mare a nuoto sotto la volta. Accanto, il pozzo della Poesia Piccola e la Madonna; di fronte, sull'isolotto che si raggiunge a nuoto, la Torre di Roca Vecchia mezza crollata.
- Più a sud, davanti alla scogliera di Torre dell'Orso, spuntano dal mare i faraglioni delle **Due Sorelle**, col terzo scoglio mezzo crollato: ci si nuota attorno.
  Sulla punta, in fondo a una stradina che si stacca dalla litoranea, c'è la **Torre dell'Orso** che dà il nome alla baia: quadrata, larga, con la stanza a volta rimasta aperta
  da quando un angolo è crollato.
- A Leuca ci sono dieci delle ville dell'Ottocento: **Villa Mellacqua**, rossa e con quattro torri da castello; **Villa Episcopo**, detta "la Pagoda", col doppio tetto cinese blu e le due scale curve che si salgono; **La Meridiana**, a righe crema e rosse, col belvedere sul tetto; **Villa Daniele**, albicocca e bianca in stile moresco, con la loggia ad archi a ferro di cavallo: dal cancello sul lungomare si attraversa il giardino, si sale la scala fino alla terrazza e si gira attorno alla casa fino al cortile rotondo; **Villa Colosso**, bianca con le persiane verdi, col balcone sui mensoloni a voluta e la scala larga che porta alla terrazza coi tavolini; **Villa Sangiovanni**, tutta bianca con la tenda blu sulla loggia: si entra dal cancello aperto e dietro si sale la scala a farfalla fra i vasi di gerani; **Villa Sorelle Maruccia**, nell'interno in via Fuortes, a fasce rosse e crema, con la torretta, i due portici ad arco in cui si entra e le tende arancioni sulle terrazze; **Villa Pia**, in via Quinto Ennio, un castelletto con la torre merlata, le finestre a quadrifoglio e il cancello fra due pilastri a forma di torretta: si entra in giardino fra i cipressi; **Casina Arditi**, sul lungomare Colombo, una delle prime ville del paese (1857), color ocra e con le persiane verdi: dal giardino dietro si sale sulla terrazza lunga davanti alla casa; accanto il **Villino Arditi** (1889), bianco con gli spigoli di carparo: si entra dal cancello, si attraversa il giardino con la pergola e si sale fino alla veranda curva sotto l'arco.
- Fra Galatina e Soleto, sulla provinciale per Corigliano, c'è il **Cementificio** intero a grandezza naturale (in gioco "Colacalce", nome inventato): la torre col camino bianco e rosso alta 100 metri si vede da lontano. Dal cancello si entra in macchina e si gira fra il forno rotante, i silos, i mulini, i nastri trasportatori e i capannoni.
- **Porto Selvaggio**: si lascia l'auto al parcheggio sotto il portale di legno e si scende a piedi nella pineta. C'è la radura coi tavoli, il giro dei pini, il belvedere con la panca sul mare e una scalinata di tronchi (92 gradini) che porta alla caletta di ciottoli con la sorgente fredda. Le frecce di legno dicono dove andare. I pini sono pini d'Aleppo, storti dal vento, e il bosco continua tutt'attorno.
- Subito a sud di Otranto, in fondo a una sterrata che esce da Via Orte, **Torre del Serpe**: il rudere tondo dello stemma della città, aperto a metà, sul ciglio
  della scogliera. Dalla finestra si vede il mare.
  Lungo la stessa sterrata, sul pianoro, c'è la **Torre dell'Orte**: un fortino quadrato, largo e basso, coi cespugli che pendono dai muri, la stalla addossata e il vecchio recinto.
- Più a sud, fra Punta Palascia e Porto Badisco, una sterrata lascia la litoranea e finisce a pochi passi dalla **Torre Sant'Emiliano**: tonda, di pietra, squarciata in alto e scavata alla base, sul ciglio della rupe.
- Sul ciglio della Serra, sopra la litoranea fra Castro e Tricase Porto, una sterrata e un sentiero arrivano alla **Torre del Sasso**: quadrata, mezza crollata, con la finestrella ad arco da cui si vede il cielo. Sul mucchio di pietre si sale a piedi.
- Sotto la litoranea ionica, a ponente di Leuca, una sterrata a tornante scende fino a **Torre Vado**: tonda, intonacata, con le finestre ad arco e i merli, dentro un cortile col muro merlato e i fichi d'India.
- Nella marina di Ugento una via si stacca dalla litoranea e passa accanto a **Torre Mozza**: tonda, consumata dal mare, con la cima rotta e l'edera addosso, in mezzo a un giardinetto col vialetto rosso.
- A sud di Gallipoli, sulla sterrata di Punta Pizzo, c'è la **Torre del Pizzo**: tonda, bianca di calce e tutta scrostata, con la scala che le gira attorno e si può salire fino alla porta verde.
- Fra Taviano e Racale una stradina sale a **Castelforte**, il castello abbandonato sulla collina: torre merlata, logge sulla pianura, scala di pietra e giardino selvatico. Poco più in là, nel cortile, spunta la **guglia gotica**: sottile, alta quasi 30 metri, con la loggetta, le garitte appese e le maioliche in cima. Si gira tutto attorno, dentro non si entra.
- A sud di Otranto, da una sterrata della strada di Punta Palascia, si arriva alla **Cava di bauxite**: terra rossa scavata dalla pioggia e in fondo il laghetto verde fra le canne. Si scende dai viottoli e ci si nuota.
- Fra Cutrofiano e Melpignano c'è la **Cava di pietra** delle missioni: gradoni di tufo segato su cui si sale a piedi, tre gallerie, la vecchia gru e i fusti che non dovrebbero esserci. Si entra dal cancello o dal passaggio laterale.
- A Punta Palascia c'è il faro vero, sul punto più a est d'Italia, con la casa dei fanalisti, il cortile e la scogliera.
- A San Cataldo c'è il faro vero, sulla spiaggia: la torre ottagonale bianca, la casa dei fanalisti e il recinto di muro scrostato. Il cancello è aperto e si sale fino alle porte.
- Sulla stessa spiaggia c'è il Molo di Adriano, il porto romano di Lecce: si sale dal giardino e si cammina sulle pietre fino alla punta in mare, fra i blocchi squadrati, quelli col foro delle gru e i massi caduti in acqua.
- La Cappella di San Paolo a Galatina è dov'è davvero, dentro Palazzo Tondi-Vignola: si entra nella cappella con l'altare e, dal portone, nella corte col pozzo delle tarantate.
- La Pupa di Piazza Alighieri (la "Lampada senza luce" di Gaetano Martinez) è una fontana vera: quattro zampilli a calice che salgono e ricadono, l'acqua increspata, il rumore quando ti avvicini e, di notte, i fari sott'acqua.
- Nel giardino di Piazza Alighieri, in mezzo all'aiuola tonda, c'è il Monumento ai Caduti di Galatina, alto quasi 11 metri: il fante di bronzo sulla roccia, la lampada votiva, in cima la Patria con l'insegna romana e, sul retro, la quadriga.
- In Piazza d'Italia a Lecce c'è il Monumento ai Caduti com'è davvero: un muro di pietra scura lungo 15 metri con le lastre bianche, l'obelisco col globo rosso e, davanti, la Vittoria alata di bronzo con la palma.
- A Lecce, all'angolo fra Vico dei Crety e Via Malennio, c'è la **Bottega della cartapesta** delle missioni: si entra dal portone, sotto la volta a stella, fra il bancone, le teste sugli scaffali e quattro statue che mostrano come nasce un santo, dalla paglia al colore.
- Sempre a Lecce, all'angolo fra Via degli Ammirati e Vico dei Maresgalli, c'è lo **Studio dell'avvocato Carrozzo**: un palazzetto coi balconi panciuti in cui si entra, con la libreria dei codici, la mappa dei terreni sul muro e la sala d'attesa.
- A Sogliano c'è un **frantoio ipogeo** in cui si scende davvero: dal portale di pietra si entra nel cortile anche in auto, e una scala porta quasi 5 metri sotto terra, fra la macina, i torchi di legno, le giare dell'olio e la stalla del mulo col focolare.
- All'ingresso di Cutrofiano c'è la **Fornace delle ceramiche** delle missioni: dal cancello coi pumi si entra anche in camion; si gira nella bottega dei vasi, nel laboratorio coi torni e sotto il portico, e si sale nel forno tondo dove si cuociono le pignate. La ciminiera di mattoni si vede da lontano.
- A Soleto, lungo viale Raimondello Orsini, il Monumento ai Caduti sono due pilastri di cemento bianco alti più di 7 metri che stringono un rilievo di terracotta: figure intrecciate una sull'altra. Attorno aiuole, paletti e catene.
- A Galatone, nel giardino di Largo Sant'Antonio, il Monumento ai Caduti è un gruppo di marmo alto quasi 5 metri sul suo piedistallo: un angelo, con un'ala distesa e l'altra dritta verso il cielo, si china sul soldato morente. Ai piedi il fucile e l'elmetto.
- A Copertino, in Piazza Umberto I, il Monumento ai Caduti è un pilastro di blocchi di pietra incastrati: in cima il fante di bronzo col fucile al fianco e la bandiera, a quasi 7 metri da terra; accanto, su una base bassa, un gruppo di corpi di pietra avvinghiati. Attorno la siepe.
- A Gallipoli, nei giardini di viale Bovio, il Monumento ai Caduti è un obelisco di 15 metri sopra una fontana: da quattro conchiglie di pietra scende l'acqua in una vasca a forma di quadrifoglio.
- A Ugento, in Piazza Immacolata, il Monumento ai Caduti è un cippo di marmo fra due lapidi inclinate come un libro aperto; sopra, un grande pannello di bronzo tutto pieghe e, ai piedi, proiettili, due cannoncini e un elmetto color verderame.
- A Casarano, nella villetta di Piazza Garibaldi, c'è la Vittoria Alata di Renato Brozzi: il cippo sui gradini tondi, l'aquila di bronzo che stringe la lapide e, in cima, la Vittoria con le ali spiegate, a 10 metri e mezzo da terra.
- Sempre a Casarano, in fondo al paese verso sud, c'è Casaranello (Santa Maria della Croce), una delle chiese più antiche del Salento: facciata di tufo col rosoncino, due sante di pietra sugli spigoli, abside di pietrame e campaniletto a vela. Si guarda da fuori.
- La chiesa madre di Casarano, l'Annunziata: facciata color pesca a due piani con le colonne, otto gradini, il portale scolpito con due angeli, tre santi nelle nicchie e la balaustra con le urne. Sul tetto, dietro, il campanile a vela con tre campane.
- San Domenico a Casarano, sulla sua piazza: la grande facciata dai fianchi curvi fra due pilastri, il finestrone sotto la cornice ad arco, cinque nicchie gialle e i sei gradini che si salgono fino alla porta.
- L'Immacolata a Casarano, in fondo al giardino su Via Roma: la facciata crema con la Madonna, due statue e due vasi in fila sopra i coppi, la finestra blu, la scaletta accanto e, dietro, una grande conchiglia in cui si può entrare.
- Il Castello Pio di Casarano, villa neogotica dietro il muro merlato: bifore con le persiane verdi, loggia, torre col balcone traforato e la scala doppia con la statua in mezzo. Si gira tutto attorno, passando sotto gli archi fino al cortile di dietro.
- A Tricase, in piazza Pisanelli davanti a Palazzo Gallone, c'è San Domenico (1688): facciata arancio piena di stucchi bianchi, finestrone a forma di pera, portale di pietra coi busti dei santi, scalinata a ventaglio e campanile con la guglia. Si guarda da fuori. Dall'altra parte c'è la Chiesa Madre della Natività, con la facciata curva dorata e il campanile coi medaglioni; l'arco di Porta Terra la lega al palazzo e ci si passa sotto anche in auto.
- A Melpignano, in piazza San Giorgio, c'è la chiesa col santo a cavallo che infilza il drago sopra la porta. Attaccate ci sono la torre dell'orologio, con le campane in un castelletto di ferro battuto, e la cappella dell'Assunta col portale barocco. Si guardano da fuori.
- A Melpignano, in Via Roma, c'è il Palazzo Marchesale: una facciata di cinquanta metri con la scritta in latino sotto il tetto e il balcone sulle due colonne. Il portone è mezzo aperto: si scende per l'androne, si arriva nel cortile con la balaustra e si esce dal cancello nel giardino. Dietro si vedono le logge; accanto restano il muro vecchio e la torre tonda.

### Viabilità e segnaletica

- Sensi unici, rotatorie, limiti, ZTL, divieti di sosta e svolte vietate veri (OpenStreetMap) in tutti i paesi, rispettati dal traffico, che si ferma agli stop e dà la precedenza.
- Cartelli italiani ai loro posti, 118 tipi: stop, precedenze, divieti, limiti, sosta con gli orari, scuole, dossi, ZTL, parcheggi, inizio e fine del paese.
- Indicazioni agli incroci grandi coi paesi vicini e i km veri, targhe di marmo coi nomi delle vie e numeri civici, passi carrabili, specchi.
- Sull'asfalto: strisce, STOP, frecce di corsia, limiti, SCUOLA, BUS, posti auto bianchi, blu, gialli e per disabili (con le auto parcheggiate dentro), carico e scarico, isole zebrate, cordoli gialli e neri.
- Fra i paesi: chilometriche, delineatori, frecce nelle curve strette, avvisi e croci dei passaggi a livello, bivi, cantieri coi coni.
- Dove la mappa non segna stop, precedenze e cartelli minori, sono dedotti dalle strade con le regole del Codice.

### Semafori

- 70 incroci e attraversamenti con il semaforo in 16 paesi, nei punti veri (OpenStreetMap, controllati sulle foto aeree): verde a turno fra le due strade, giallo, linea d'arresto.
- Le auto si fermano al rosso e fanno la coda.

### Locali

- ~2.900 attività vere nella loro posizione, con il nome storpiato (es. "Keys" → "Bar Chiavi", "Conad" → "Conat") e un'insegna originale, non il logo vero.
- Bar, pizzerie, ristoranti, pub, gelaterie e panifici ci sono in tutti i paesi: 28 a Galatone, 138 a Nardò, 77 a Casarano. Anche gli altri negozi (alimentari, macellerie, tabacchi, parrucchieri, abbigliamento, ferramenta...): Tuglie ne ha 45 in tutto, Aradeo 82, Copertino 109. I nomi sono storpiati uno per uno (Dolce Vita → La Vita Amara, La Fenice → La Pernice).
- A Galatina hanno un'insegna tutta loro 71 negozi, quasi tutte a forma di qualcosa: la matita della cartoleria, la tartaruga-valigia della pelletteria, la balla di paglia con l'ago, il sipario del teatro, le lettere infilate nello spiedo della rosticceria. Dieci sporgono dal muro.
- Negli altri paesi hanno un'insegna tutta loro 398 locali, catene comprese: quelli vicini ai punti delle missioni a Lecce, Gallipoli, Otranto, Maglie e Nardò, e almeno due in ogni altro paese.
- Quasi nessuna è una targa: sono oggetti e scene con la battuta del nome. Un pesce spada di tre metri, la lisca con la corona di Pesce Fresco da Amletu, il bucato steso di Positano, le palle di Natale di Natare, un gozzo pieno di gelati, una scarpa, un pasticciotto, il cannocchiale di Lungimirante, il castello di Maniero, la bocca del forno col fuoco acceso, il filobus del Caffè Cittadino, l'hamburger nero di Buio Burger, la treccia de Le Bionde, il bolide con la caffettiera al volante, il bassotto lungo tre metri di Bau & Miao, il toro con la maschera da sub di Olè del Mar, le formiche che si portano via la pizza della Briciola.
- Altre sono fatte con una tecnica loro: luminarie della festa, neon, mosaico, cartello a led mezzo spento (Elettrobuio), tabellone delle partenze, lavagna dei Digiuni dove resta solo l'acqua, prima pagina di giornale, lettere sole sul muro. Sette sporgono dalla facciata.
- Le catene hanno lo stesso nome e la stessa insegna in tutti i paesi, come quelle vere: sono 72 marchi per 212 negozi. Conat City è una città fatta di barattoli e bottiglie, Vodafon un pappagallo al telefono, Tum un tamburo, Terraveccia un dinosauro, San Carlino un carlino con l'aureola. Quante sedi ha ogni catena, dove sono e quali insegne mancano è scritto in [INSEGNE.md](INSEGNE.md).
- Alcune insegne e cartelloni sono fatti con l'IA (`Tools/grafiche_ia/`, prompt in `Docs/Salento/PROMPT_GRAFICHE.md`).

### Vita in strada

- **Radar** con la mappa del Salento: vie ed edifici veri, obiettivi e missioni, e in viola la strada da fare fino all'obiettivo o al segnaposto che metti sulla mappa grande. Nei paesi è nitida, a 0,75 m per pixel.
- **Mappa grande** a tutto schermo col tasto Tab, disegnata dal gioco coi dati veri: si ingrandisce verso il puntatore con la rotellina (o Q/E) e si trascina col mouse. Più ti avvicini più cose compaiono, da tutto il Salento a 160 m: campi, vie coi nomi, case, giardini, barche ai moli, botteghe. Vedi [il centro di Galatina](mappa_centro.png).
- Sulla mappa ci sono icone per missioni, attività, tamburelli, stazioni e monumenti, con un elenco cliccabile che ti porta alla più vicina.
- **Traffico** con auto guidate dall'IA sulle strade vere e **pedoni** che passeggiano sui marciapiedi dei paesi.
- I passanti commentano in dialetto quello che succede (il tempo, la sera, la tua macchina) e protestano se li sfiori o li urti con l'auto.
- I passanti sono persone vere come i protagonisti (Microsoft Rocketbox, 41 facce diverse, con la faccia animata), e fra loro non girano più copie dei personaggi della storia.
- Sei sono **anziani veri**, con facce da ottant'anni e il corpo curvo: la vedova in nero con gli occhiali, la nonna col foulard a fiori, quella col golf lilla, il contadino con la coppola e i baffi bianchi, uno in camicia e cravatta, uno col golf a rombi.
- La stessa faccia non ha sempre lo stesso **corpo**: magro, con la pancetta, panciuto, robusto, grosso, muscoloso. Chi è grosso lo è dappertutto, collo e polpacci compresi, con le proporzioni di persone vere. Vale anche per scagnozzi e carabinieri.
- In spiaggia i bagnanti stanno stesi, seduti o in acqua, parlano del mare in dialetto, e se si spara o gli arriva addosso un'auto si alzano e scappano.
- I passanti derubati non spariscono sotto gli occhi.
- Di sera si accendono le luci delle vie, una ogni 12 metri circa: pali e lanterne a muro si alternano (nei vicoli dove il palo non ci sta e davanti ai portoni, lanterna a muro).
- La luce è un trucco leggero, pensato anche per i telefoni: una mappa di luce vista dall'alto ricorda per ogni punto il lampione più vicino, e lo shader lo illumina come una lampada vera (selciato, facciate di fronte e piani alti).
- La lanterna ha un alone visibile fino in fondo alla via (come le corone di GTA San Andreas), e solo i lampioni più vicini fanno una luce vera, debole, per illuminare le persone.
- Case e strade usano uno shader proprio, semplice, al posto dello Standard di Unity.

### Cielo

- Azzurro sfumato con le nuvole bianche che girano piano col vento, veli sottili in alto, sole e luna con l'alone, stelle.
- Segue l'ora e il meteo: alba e tramonto arancio e viola, scirocco lattiginoso di sabbia, coltre grigia quando è coperto, cielo nero coi lampi nel temporale.
- Il sole sorge a est e tramonta a ovest: a Gallipoli va giù verso il mare.
- All'orizzonte sfuma nella foschia (`World/Cielo.cs`, `Cielo.shader`, nuvole da `Tools/genera_cielo.py`).
- Il mare riflette il cielo di quel momento: azzurro con le nuvole di giorno, arancio al tramonto, grigio nel temporale, con la scia del sole o della luna spezzata dalle onde.

### Stile PS2

- Filtro leggero: immagine a 720 righe, morbida e con i bordi lisciati, e una correzione colore che cambia con l'ora: giorno caldo e saturo senza bianchi bruciati, tramonto arancio, notte blu scura con la luna che fa ombre e le pozze dei lampioni che si staccano.
- I fari si accendono al tramonto col loro ritmo vero (Punta Palascia un lampo ogni 5 secondi, Leuca tre ogni 15, Torre San Giovanni due secondi accesa e due spenta, San Cataldo due accesa e tre spenta).
- Luce ambiente a tre toni (cielo, orizzonte, riflesso della pietra da terra); texture piccole ma filtrate, misure degli edifici vere (DBT Puglia).
- Le regole sono in [STILE.md](STILE.md).

## Storia e missioni

### Storia

- 24 missioni principali in 5 atti, sul modello dei vecchi GTA: il ritorno col borsone, i lavori per i capi, il tradimento, l'esilio in campagna, il re. Più 39 missioni secondarie nei paesi.
- Storia rifatta a dicembre 2026: un salvataggio vecchio va ricominciato.
- Dialoghi in dialetto salentino con traduzione.
- Vedi [STORIA.md](STORIA.md).

### Sistema missioni

- Missioni in JSON, senza scrivere codice: dialoghi, spostamenti, veicoli, nemici, alleati, timer, ora del giorno, incendi.
- Nella notte di San Paolo i fuochi d'artificio della festa si vedono sopra la masseria per tutta la missione, coi botti che arrivano dopo la luce, e chiudono col gran finale.
- I luoghi possono cambiare con la storia: in "L'ulivo che brucia" gli ulivi secchi del nonno prendono fuoco davvero, col fumo che si vede dalla strada, e restano neri col cartello del parco agrivoltaico.
- Vedi [MISSIONI.md](MISSIONI.md).

### Scene delle missioni

- I dialoghi delle missioni sono scene come nei GTA: bande nere, la telecamera stacca su chi parla (campo largo, di spalle, primo piano) e si muove piano, i personaggi camminano, gesticolano, fumano, si girano e si picchiano mentre parlano; segnalini e minimappa spariscono.
- "Il ritorno" è la prima missione scritta così.
- Ogni battuta può avere un umore: chi parla punta il dito arrabbiato, abbassa la testa triste, si mette le mani nei capelli, si tira indietro sorpreso coi palmi aperti, ride, implora a mani giunte o alza le spalle.
- Uccio e 20 personaggi della storia e delle secondarie (dal 23/12/2026 anche Don Totò, Mamma Nzina e la commissaria, dal 26/12/2026 donna Cesira, cummare Ndata e mesciu Chiccu, che prima avevano il corpo di un passante, e zia Filomena e za' Nunziata, che avevano la faccia di nonna Tetta) hanno la faccia animata (da Microsoft Rocketbox): muovono le labbra sulle parole della battuta, sbattono le palpebre e cambiano espressione; i passanti che chiacchierano muovono la bocca.
- **Nonna Tetta, zia Filomena, za' Nunziata, donna Cesira, cummare Ndata e mesciu Chiccu** sono anziani per davvero, ognuno con una faccia sua; quando un anziano parla la bocca si apre e si vedono i denti.
- Chi parla si riconosce da solo in tutte le missioni (dal nome o dal personaggio) e le note di recitazione del copione diventano gesti ed espressioni.
- In auto le chiacchiere scorrono mentre guidi verso la meta, già segnata: se sbatti chi parla si zittisce e quando torni a guidare tranquillo ridice la battuta interrotta; se scendi la chiacchierata aspetta.
- Chi chiacchiera con te sale davvero in macchina e scende all'arrivo.
- Le telefonate cominciano con lo squillo e, se sei fermo a piedi, Uccio si porta il telefono all'orecchio (con il telefonino in mano, anche i passanti che telefonano); in basso a destra spunta il telefono con la faccia di chi chiama; nei sottotitoli chi parla al telefono o alla radio ha il nome azzurro, con scritto "al telefono" o "alla radio".
- Le battute secche durano poco, così gli scambi veloci restano veloci.

## Giocare

### HUD

- All'avvio il logo del gioco compare sopra uno di tre dipinti, a caso: Apetta fra gli ulivi, festa in piazza, Pandora a Porto Selvaggio (`Resources/Salento/Hud/caricamento_1..3.jpg`).
- Ogni paese ha un logo suo (e anche Porto Selvaggio e Santa Caterina), col materiale del posto: roccia e sale a Corsano, cartapesta ad Aradeo, mosaico stellato a Casarano. La prima volta che ci entri compare per 5 secondi in alto, sopra il personaggio; le volte dopo esce il nome scritto in basso a destra, anche in dialetto.
- I loghi sono in `Resources/Salento/Loghi/<id>.png` (per aggiungerne uno basta un file con l'id del paese o del luogo). Sei li disegna `Tools/loghi_paesi.py`, gli altri sono fatti con l'IA.
- Il gioco ha un carattere suo, [Salento Tufo](hud/carattere.jpg): le lettere del logo, scolpite nella pietra. Ci sono scritti ora, soldi, paesi e titoli delle missioni.
- In alto a destra, come nei GTA: icona dell'arma, ora, barra rossa della vita, soldi color tufo e stelle di ricercato. Quando incassi o paghi il numero gira e sotto esce quanto; la vita persa resta chiara un attimo, sotto un quarto la barra lampeggia.
- In basso a sinistra il radar è il tamburello del logo: gira con la visuale, la N scorre lungo il bordo, missioni e obiettivo restano lì vicino quando sono lontani. Le icone non si coprono: se due finiscono nello stesso punto si vede la più importante.
- Al volante, in basso a destra, il tachimetro a lancetta con la spia dell'officina (gialla quando l'auto è malconcia, rossa e lampeggiante quando sta per cedere); in barca segna i nodi, sul jet ci sono quota e velocità.
- In alto al centro l'obiettivo, con la freccia che punta lì, la distanza e il tempo che resta; in basso i sottotitoli.
- I tasti da usare compaiono per qualche secondo quando cambi situazione (a piedi, in auto, in barca, a nuoto, in volo) e poi spariscono. I pulsanti del pad, il mouse e le frecce sono icone, qui e in tutti i menu; cambiano da sole se passi dalla tastiera al pad. Il diario è su **J**.
- Tenendo premuto il tasto delle armi (**Q**, L1 sul pad) si apre la [ruota delle armi](hud/ruota_armi.jpg): il tamburello diviso a spicchi, uno per arma, e il gioco va al rallentatore. Si sceglie con la levetta o col mouse e si prende lasciando il tasto. In mezzo ci sono danno, gittata e velocità; di quelle che non hai c'è l'impronta, e quanto costano in ferramenta. Un tocco cambia arma come prima.
- Quando ti colpiscono, attorno al mirino un [arco rosso](hud/colpi.jpg) punta verso chi è stato e lo segue mentre ti giri; i bordi dello schermo si fanno rossi da quel lato, di più se il colpo è forte. Se il colpo l'ha preso l'auto (o il jet) l'arco è color ambra.
- Il [telefono](hud/telefono.jpg) (**T**, croce sinistra sul pad) sale in basso a destra e il gioco va avanti: si cammina e si guida, ma non si corre e non si spara. In rubrica ci sono nonna Tetta (segna sulla mappa la prossima missione), Gino (porta una Pandora dove sei), il taxi (ti porta in un altro paese) e Don Mimmo (ripara l'auto dov'è, e più avanti cerca auto da rubare); chi c'è cambia con la storia. Dentro anche le ultime chiamate, la suoneria e lo sfondo. Come funziona e che cosa manca: [TELEFONO.md](TELEFONO.md).
- Niente si copre: ogni scritta cerca un posto libero, e se non c'è aspetta il suo turno (il nome del paese dopo il dialogo, un titolo dopo l'altro). Con diario, mappa o negozi aperti il resto della HUD aspetta.
- Come si vede: [a piedi](hud/a_piedi.jpg), [inseguiti di notte](hud/in_auto.jpg), [a missione finita](hud/missione_compiuta.jpg), [tutto insieme](hud/tutto_insieme.jpg).

### Diario, menu e mappa grande

- Hanno lo stile della HUD: cornice di legno coi sonagli del tamburello, titoli in lettere di tufo, i soldi in alto a destra, la voce scelta color oro e in basso i tasti da usare.
- Il [diario](hud/diario.jpg) (**J**) ha sei schede: storia, attività, tamburelli, vestiti, numeri e comandi. Si apre sulla missione in corso e, per abbandonarla, chiede conferma.
- La [pausa](hud/pausa.jpg) (**Esc**, **Start** sul pad) ferma il tempo e i suoni: fa vedere il logo del paese dove sei, l'ora, a che punto è la storia e che cosa devi fare. Da lì si aprono mappa e diario, si lascia la missione e si esce dal gioco. C'è anche l'ingresso della [Gym](GYM.md), le stanze per provare una cosa del gioco alla volta.
- Se una [missione fallisce](hud/riprova.jpg) il gioco si ferma, dice perché, fin dove eri arrivato e dà un consiglio. *Riprova* riporta subito all'inizio, alla stessa ora e col mezzo che avevi, senza ospedale né multa, e le scene già viste si saltano con un tasto; *Lascia stare* la rimette sulla mappa.
- A [missione compiuta](hud/compiuta.jpg), dopo il titolo, c'è il riepilogo: quanto hai guadagnato, quanto ci hai messo, in quanti tentativi, com'è andata a finire e che cosa hai sbloccato (armi e missioni nuove). *Segna la prossima* mette il segnaposto sulla missione che viene dopo, e la linea viola ti ci porta.
- Nella scheda [Comandi](hud/pausa_comandi.jpg), della pausa e del diario, ogni azione ha il suo tasto sulla tastiera e sul pad, con le icone del pad collegato (PlayStation o Xbox).
- Nelle [opzioni](hud/pausa_opzioni.jpg) si regolano volumi, velocità della visuale, scossa, schermo e nitidezza; ogni volume si sente mentre lo cambi.
- Bar, ferramenta, officina, bacheca, stazione e sala slot dicono di ogni cosa che effetto ha e quanto costa. La ferramenta mostra l'icona di ogni arma, la stazione il logo del paese dove si va.
- La [briscola](hud/briscola.jpg) non ha un pannello: ci si siede al tavolo, fuori dal bar, e si gioca coi propri occhi. Le carte napoletane si tengono in mano e si calano sul panno, la puntata è una banconota, i punti li segna un quaderno; di fronte c'è Gino o Zi' Ntoni, che pensa, commenta e gioca con quello che ha visto passare. La carta da buttare si sceglie passandoci sopra col mouse (o coi tasti): si alza dal ventaglio, e in basso c'è scritto quale stai per calare. Per il resto sullo schermo ci sono solo le battute.
- A tutti e due i tavoli [nessuna carta si muove da sola](hud/carte_mani.jpg): chi fa il mazzo lo prende, lo mescola e dà le carte facendole scivolare; ognuno raccoglie le sue, le apre a ventaglio e le cala una alla volta. Chi parla muove la bocca e cambia faccia: ride, si arrabbia, resta male.
- Il [patrunu](hud/patrunu.jpg), il «patruni e sotto» delle puteche salentine, si gioca allo stesso modo, fuori da tre cantine (Galatina, Soleto, Corigliano): in quattro, senza squadre, con le carte, un rsulu di vino e la lavagna. Si comincia subito dalla primiera: chi ha la più alta è il *patrunu* e versa, il secondo è il *sutta*. Per ogni bicchiere il patrunu dice a chi tocca e il sutta risponde «quistu passa», o lo manda a un altro: allora chi ce l'ha davanti deve passarlo avanti. Dopo quattro mani perde chi è rimasto a secco («all'urmu») e chi ha bevuto troppo e dorme sul tavolo; gli altri si dividono il piatto. Una serata dura 6-8 minuti, con calma; chi ha già letto una battuta va avanti con E.
- Il [vino si sente](hud/sbornia.jpg), anche dopo essersi alzati: si vede doppio, si cammina e si guida storti, i suoni arrivano ovattati, a correre si inciampa. Passa da solo in qualche minuto, prima con un caffè; la birra del bar fa il contrario. Chi crolla al tavolo si sveglia da un'altra parte del paese. Dentro una missione passa subito.
- In [officina](hud/officina.jpg), dentro, il pannello sta di lato e lascia vedere l'auto.
- Nella [mappa grande](hud/mappa_grande.jpg) i paesi sono scritti in lettere di tufo; a destra l'elenco di quello che c'è, in basso il nome del posto sotto il puntatore.
- Tutto si usa con mouse, tastiera o pad. Il terminale delle scommesse di SalentoBet ha un aspetto suo, da macchina vera (vedi *Attività*).

### Combattimento

- Pugni e armi da fuoco con mira, salto e accovacciamento, telecamera libera.
- Accovacciati si è alti 1,10 m: si passa sotto le cose basse e, stando a ridosso di un muretto alto un metro, i nemici lontani non ti vedono. Sotto un soffitto basso non ci si rialza.
- La mira si aggancia da sola al nemico vicino al mirino (poco col mouse, di più col pad).
- Ogni colpo d'arma da fuoco dà un rinculo che alza un attimo la visuale e una piccola scossa, più forti con doppietta e fucile.
- A mani nude Uccio scatta sul bersaglio, i colpi spingono indietro e interrompono chi li prende.
- Calcio, mazza e auto buttano a terra: chi è steso non colpisce e non spara finché non si rialza, e chi ha solo pugni o mazza aspetta che si rialzi.
- Al caricamento si riparte con in mano l'arma che si aveva (dall'ospedale e dalla caserma si esce a mani nude).
- La vita risale da sola dopo 10 secondi senza danni.
- Ricovero all'ospedale quando si viene messi KO.

### Polizia

- Livello di ricercato da 1 a 5 stelle: per seminarli sparisci dalla vista, cambia auto o rivernicia in officina; da 3 stelle trovi posti di blocco.
- Con una stella sola non sparano: ti corrono dietro e, se ti restano addosso, ti arrestano (multa e rilascio in paese); dalla seconda tirano fuori la pistola.
- Le "Gazzelle" dei Carabinieri inseguono sulle strade vere, con lampeggianti e sirena; quando le hai seminate spengono la sirena e se ne vanno per strada.
- Non scatta negli scontri delle missioni.
- I carabinieri hanno la divisa vera (berretto con la fiamma, bandoliera bianca, alamari, banda rossa) con i segni del grado (carabiniere, appuntato, maresciallo) e ognuno ha una faccia diversa, scelta a caso.

### Veicoli e barche

- Si possono rubare le auto, anche con qualcuno dentro.
- Fisica di guida rifatta, esplosioni con palla di fuoco e scintille, fumo dal motore danneggiato sempre più scuro, auto in fiamme e relitti che fumano (particellari in `Core/Effetti.cs`).
- Le gomme fumano quando si derapa col freno a mano o si inchioda; fuori strada, sulle sterrate e sulla sabbia le ruote alzano la polvere. Su piazze e parcheggi no, e nemmeno sotto il temporale: è bagnato.
- Gli sportelli (auto, furgoni, camion, Ape) si aprono quando sali e scendi, i vetri si rompono con colpi e botte, paraurti e fari si rovinano.
- Quando si accendono le luci, i fari a scomparsa della Ferruri Testadura e della Lancetta Stratosfera si alzano.
- In moto si sta seduti sulla sella con le mani strette sulle manopole e i piedi sulle pedane (chinati in avanti sulle sportive) e in curva piegano insieme moto, ruote e pilota.
- Officina come in GTA: arrivi al volante, la serranda si alza ed entri; dentro la telecamera gira attorno all'auto e scegli vernice, cerchi, alettoni e motore vedendoli prima di pagare.
- In mare si nuota e si guidano gozzi e motoscafi.

### Aeroporto militare

- La base aerea vera, a nord di Galatina, a grandezza naturale e ricostruita sulla mappa: pista 14/32 di 2 km con numeri, soglie e luci di bordo, raccordi, piazzali, cinque hangar, ricoveri dei jet, torre di controllo, caserme, serbatoio a scacchi, radar, 8 km di rete col filo spinato e quindici altane.
- Funziona come Fort Zancudo: davanti ai due cancelli esce l'avviso, se entri (anche volando sotto i 70 m) dopo due secondi e mezzo scattano quattro stelle, la sirena e gli avieri che sparano, con altri che arrivano di corsa finché sei dentro.
- Fuori dalla rete ci pensano i Carabinieri.
- Sui piazzali ci sono quattordici jet da addestramento Maccarruni M-33 da rubare: si decolla, si fanno virate, giri della morte e tonneau, si atterra dove c'è spazio; se va male ti lanci col seggiolino e scendi col paracadute.
- Sotto le ali hanno due cannoni: i colpi scoppiano dove arrivano (persone, auto, altri jet, la sbarra dei cancelli), il mirino segna il punto esatto e si aggancia da solo a militari e pattuglie vicini alla linea di tiro, mai ai passanti; sparare sulla base fa scattare le quattro stelle anche da lassù.
- È la base del 69° Stormo, scuola di volo inventata: nello stemma c'è un dodo, l'uccello che non vola. Sta sulla torre di controllo, sul monumento, all'uscita del portale, sugli hangar e sulla coda dei jet col numero 69.

### Attività

- Si aprono nei marcatori viola (**E**).
- **Sala slot e "virtualini"**: nella sala si entra a piedi, come un centro scommesse.
  - Le slot [La Taranta d'Oro](hud/slot.jpg) si giocano senza pannello: ci si siede sullo sgabello, si sceglie la puntata e si tira la leva. I rulli girano davvero (limone, campana, pasticciotto, tamburello, taranta e sette) e si fermano uno alla volta; soldi, puntata e vincita sono sui display della macchina, i premi scritti sul vetro. Alle altre macchine giocano i clienti.
  - Sul televisore accanto c'è la [corsa dei cavalli](hud/cavalli.jpg): sei cavalli coi loro fantini, che escono dalle gabbie, si superano e arrivano sotto la tribuna, con gli ultimi metri al rallentatore. Va avanti da sola; davanti allo schermo si sceglie il cavallo e la puntata, e quote, classifica e vincita sono nella diretta.
  - Ai banconi, ai totem e alla cassa c'è il [terminale SalentoBet](hud/salentobet.jpg): una macchina da sala scommesse con lo schermo a tocco, il lettore di biglietti, l'ingresso delle banconote e la stampante.
  - Nel palinsesto ogni partita ha sette quote: 1, X, 2, Under e Over 2,5, Goal e No goal. Si toccano per comporre una singola o una multipla; mentre si gioca si accendono di verde quelle che stanno passando.
  - Quando si scommette [il biglietto esce dalla stampante](hud/salentobet_biglietto.jpg), col codice a barre. In *I miei biglietti* si rivede col segno accanto a ogni giocata e, [alla cassa o al totem](hud/salentobet_cassa.jpg), si riscuote.
  - Ci sono anche i risultati delle ultime dieci giornate e la classifica con le ultime cinque partite di ogni squadra.
  - La giornata si guarda in diretta sui televisori o a tutto schermo, con spezzoni di calcio veri a bassa risoluzione montati a caso secondo la partita virtuale, quando ci sono in `Tools/sorgenti/video_calcio/`.
  - Sopra c'è la grafica da TV di SalentoBet: tabellone coi colori delle squadre, [scheda con le quote](hud/salentobet_diretta.jpg) prima del fischio, le proprie schedine di lato, fascia del gol, fine primo tempo e risultato finale.
  - Si sentono la folla, l'"ohhh" sui tiri, il boato ai gol e i fischi dell'arbitro, fatti dal gioco.
  - Poco dopo il fischio finale i risultati escono sul televisore e una freccia ti dice dove guardarli, poi ti porta alla cassa a riscuotere.
- **Pasticceria e bar**: il caffè leccese fa correre di più.
- **Ristorante Malechiaro** a Gallipoli, sull'acqua: ricci, gambero viola e linguine allo scoglio per recuperare vita.
- **Ferramenta/armeria**, **officina e garage**, **taglie**.
- **Treno**, nelle stazioni: si sceglie il paese, si paga il biglietto (4 € più 70 centesimi al chilometro) e si arriva, con l'orologio avanti del tempo del viaggio.
- A piedi l'officina ripara e noleggia; le modifiche si fanno entrando con l'auto (dentro c'è un'officina vera: ponte a due colonne, banchi, gomme, fusti d'olio, il calendario del ricambista e in fondo l'insegna dell'officina).
- Corse a tempo tra paesi (**L** su auto e moto).
- **Auto su commissione**: dopo *Cavallo di ritorno* Don Mimmo manda sul telefono una [lista di tre mezzi](hud/lista_don_mimmo.jpg) da rubare, con paese, via e prezzo.
  - Due sono parcheggiati nella loro via e hanno l'antifurto: se qualcuno ti vede, prendi una stella. Il terzo gira per il paese, guidato da qualcuno. Da vicino una freccia dice qual è; vale qualunque mezzo rubato di quel modello.
  - Si porta sotto la serranda dell'officina di Galatina, senza carabinieri dietro. Ogni botta abbassa il prezzo, che si legge in alto mentre guidi. A lista finita c'è un premio e ne arriva un'altra, con mezzi più cari in paesi più lontani.
  - Oppure il [**cavallo di ritorno**](hud/cavallo_di_ritorno.jpg): appena rubata, in rubrica c'è il numero del padrone. Lo chiami, fissate in campagna e gliela rivendi al doppio, ma la lista resta senza premio. All'appuntamento c'è chi paga, chi si è portato i carabinieri e chi i cugini con la mazza: si capisce da come parla al telefono, e arrivando da che cosa c'è attorno.
  - Le auto care hanno spesso il **localizzatore**, e allora i carabinieri ci sono sempre. Per saperlo si nasconde l'auto in campagna e si va via: dopo otto ore di gioco o l'hanno trovata, o è pulita e il padrone paga ancora di più.
- [**Tassista abusivo**](hud/tassista_abusivo.jpg), a Lecce su un'auto qualsiasi (**L** tenuto premuto): qualcuno alza la mano sul marciapiede, sale, dice dove va e ne arriva subito un altro.
  - Nove clienti, che cambiano con l'ora: turisti ubriachi, spose e sposi in ritardo, emigranti alla stazione. Ognuno ha le sue battute, in viaggio e quando scende.
  - Una barra dice come sta: gli ubriachi vomitano sui sedili se fai le curve forte, le spose si innervosiscono se vai piano, gli emigranti si spaventano per le botte e il contromano. Se si riempie, scende e non paga; al terzo perso il turno finisce.
  - Paga di più chi arriva presto, e la mancia dipende dalla barra. Dieci clienti in un turno danno un premio.
  - Dopo tre clienti può arrivare **quello con la licenza**, col taxi bianco: o lo semini, o ti fermi e litigate. Poi al telefono il taxi di Lecce se lo ricorda.
- [**Guerra dei parcheggi**](hud/guerra_parcheggi.jpg), a Gallipoli: alla stazione, sul lungomare e al porto c'è un abusivo con la pettorina, l'ombrellone e la sdraio. Lu Capustazione, lu Manager e lu Capitanu.
  - Arrivi in auto e ti guida a un posto libero, con la mano alzata. Quando scendi viene a chiederti **5 €**, che valgono mezza giornata. Se non paghi, all'auto succede qualcosa mentre non guardi, e la colpa è del vento.
  - Te lo puoi **comprare** (400, 700 o 1.000 €) o **cacciare**: allora chiama gli amici, da due a quattro, qualcuno con la mazza.
  - Poi il posto è tuo e ci metti Gigi, Vitu o Pippi, che incassano da soli: di più quando la spiaggia e i locali sono pieni, poco col temporale, niente di notte. I soldi si vanno a ritirare, e nel marsupio ce ne stanno 260.
  - Ogni tanto ti **chiamano**: o è tornato il vecchio padrone con gli amici, e se non arrivi in tempo si riprende tutto; o sta passando **il vigile**, e i soldi vanno presi prima che li sequestri lui. Chi è stato pagato torna più tardi di chi è stato cacciato.
  - Sulla mappa grande e sul radar c'è una P: grigia è loro, verde è tua, rossa lampeggiante c'è da correre. Presi tutti e tre c'è un premio.
- Lavoro ripetibile: consegne di pasticciotti con l'Apetta (**L**), sempre più lontane a ogni livello.
- Da collezionare: i 10 Tamburelli della Taranta.

### Radio

- In auto e in barca (**R**): Radio Norma, Radio Grecìa (con le notizie di Ninetta sui capitoli fatti), TeleRamo FM e Radio Eden (reggae e raggamuffin salentino).
- Un tocco passa alla stazione dopo; tenendo premuto si apre la [ruota della radio](hud/ruota_radio.jpg), con i loghi delle stazioni, che cosa suonano e il brano in onda.
- Le stazioni sono in un file solo, `Resources/Salento/radio.json`: se cambiano, la ruota si adatta da sola (da 3 a 7).
- Ogni stazione suona i brani che trova nella sua cartella in `Resources/Salento/Radio/`; la musica si abbassa quando qualcuno parla e si spegne quando scendi.

### Animazioni

- Non camminano più tutti allo stesso modo: 19 andature prese da una persona vera (dataset 100STYLE), ognuna col suo modo di stare fermi. Gli anziani vanno curvi o con le mani dietro la schiena, gli scagnozzi si allargano o danno spallate, i giovani tengono le mani in tasca o telefonano camminando, i turisti guardano in alto, padre Vito tiene le mani giunte.
- Ognuno va alla velocità vera della sua camminata, così i piedi non pattinano; chi scappa o si batte torna a muoversi come tutti.
- Nelle scene delle missioni chi cammina lo fa col suo umore (arrabbiato, triste, felice, impaurito), e la banda di Casarano va a passo di marcia.
- Nei dialoghi delle missioni nessuno sta più impalato: chi parla muove le mani come una persona vera (33 gesti, quasi tutti registrati da attori: Microsoft Rocketbox), diverso se è tranquillo, arrabbiato, impaurito o triste, e diverso fra uomini e donne; chi ascolta sposta il peso, si irrigidisce se l'altro alza la voce e ogni tanto annuisce. Se Uccio ha la pistola in mano la mette via finché si parla.
- Da fermi si sta in piedi come persone, coi piedi vicini e le braccia giù, e ogni tanto si sposta il peso o ci si guarda intorno: Uccio, i personaggi, i passanti. A gambe larghe, in guardia, si mette solo chi ha un'arma in mano o si sta battendo.
- I passanti si fermano a parlare fra loro, in due o in tre, faccia a faccia: uno parla e gli altri ascoltano e annuiscono, poi tocca a un altro; alla fine si salutano e ognuno va per la sua strada. Se succede qualcosa scappano.
- I passanti fermi da soli parlano al telefono, stanno a braccia conserte o fumano; agli spari vicini alcuni si buttano giù con le mani sulla testa e poi scappano, e attorno a una rissa la gente si ferma a guardare.
- Uccio apre la portiera e si infila in auto, scende dall'auto e dalla Vespa; chi viene derubato dell'auto finisce a terra e si rialza.
- Il terzo colpo a mani nude è un calcio, la mazza si dà con tutto il corpo, e calci e mazzate buttano a terra.
- Si muore in due modi. Saltando contro un muretto basso Uccio ci sale sopra con le mani, e dopo un volo alto rotola o cade a terra.

## Modelli e modding

### Modelli 3D

- **Monumenti** fatti con script Blender da foto vere. Per esempio la Quercia Vallonea di Tricase, nel suo posto vero sulla strada per il mare; la Basilica di Santa Caterina, con facciata raddrizzata, affreschi e volte; il Castello di Gallipoli, col Rivellino in cui si entra dal ponte levatoio (dentro c'è il vecchio cinema all'aperto).
- **Veicoli presi da Sketchfab** (49, CC-BY), modulari, nello stile che faranno tutti: `Modelli/veicoli_esterni.py`.
  - Gli sportelli davanti delle auto si aprono: sono tagliati sulla fessura vera di ogni auto, con spessore, pannello interno e cerniera (in su quelli della Lamborghina Diavulu).
  - Fra questi la Gazzella dei Carabinieri, la Pantera della Polizia, il taxi di Lecce e l'ambulanza del 118, con le livree dipinte con Nano Banana sulle viste del modello (`Tools/livree_viste.py`, `Tools/livree_ritaglia.py`).
  - Poi la Vespetta, otto fra moto e scooter e un quad (`Modelli/moto.py`: Ducatti, Moto Guzzo, Aprilla, Cagivo e la Vespetta della pizzeria col bauletto), il furgone della Pasticceria De Paolis, l'auto dei Vigili del Fuoco e il carro attrezzi.
- **Veicoli nostri**, fatti da zero con l'"officina" (`Modelli/officina/`: ricette che costruiscono il veicolo nel formato della serie, con le texture comuni del material system, e lo passano dallo stesso convertitore):

  | Veicolo | Com'è | Da cosa è misurato |
  |---|---|---|
  | Ape 50 | | Disegno in proiezione ortogonale: combacia al 95-97% con le tre viste |
  | Lancetta Stratosfera | Fari a scomparsa | Disegni quotati, sagoma controllata sopra al disegno |
  | Fiet 128 (402) | Utilitaria anni '70: muso inclinato, paraurti con la gomma, sportelli che si aprono | Disegno a quattro viste e scheda tecnica: 95-99% |
  | Fiet Duo (436) | Utilitaria di fine anni '80 a tre porte: paraurti di plastica nera, fasce sui fianchi, sportelli che si aprono | Disegno a quattro viste: 95-99% |
  | Fiet Cinquino (401) | La piccola tonda degli anni '60: mezzo tetto di tela, feritoie del motore dietro, sportelli che si aprono | Disegno a quattro viste: 95-97% |
  | Lancetta Ipsilon (427) | Utilitaria del 2011 a cinque porte: scudo cromato, maniglie di dietro nascoste, fanali alti sui fianchi, sportelli davanti che si aprono | Dieci foto di due esemplari e scheda tecnica: lunghezza e altezza tornano al centimetro |
  | Chia Riu (428) | Utilitaria coreana del 2011 a cinque porte: griglia stretta fra i fari a goccia, tre prese d'aria sotto, fiancata che sale verso dietro, spoiler sul lunotto, sportelli davanti che si aprono | Cinque foto dello stesso esemplare e scheda tecnica: le linee cadono su quelle vere, lunghezza entro l'1% |
  | Fiet Seicentu (408) | Utilitaria del 1998 a tre porte: muso tondo coi fari e le frecce arancio agli angoli, paraurti in tinta con la fascia nera, fanali bassi con tre gemme, antenna sul tetto, sportelli che si aprono | Disegno a quattro viste e scheda tecnica: 93-98% |
  | Fiet Moltiplica (412) | Monovolume del 1998 a sei posti, tre davanti e tre dietro: gradino sotto il parabrezza con i due fari piccoli, muso basso coi fari tondi, vetri laterali in una fascia nera, specchi a orecchia, fanali a goccia, sportelli davanti che si aprono | Disegno a quattro viste e scheda tecnica: 96-99% |
  | Fiet Moltiplica Nova (429) | La stessa monovolume a sei posti rifatta nel 2004, col muso normale: cofano dritto fino alla griglia nera dei tergicristalli, mascherina scura coi listelli argento, fari grandi a mandorla con la striscia arancio, prese d'aria coi listelli in tinta, fanali quasi quadrati col riquadro chiaro, sensori di parcheggio, sportelli davanti che si aprono | Disegno quotato a quattro viste, scheda tecnica e foto: 95% di fianco, 96% davanti, 93% dietro, 99% da sopra |
  | Fiet Scudetto (482) | Furgone lamierato del 2007: muso corto con la mascherina larga e i fari a goccia, paraurti e fasce di plastica nera, cassone chiuso coi pannelli stampati, porta scorrevole a destra, due porte dietro fra i fanali alti, cabina a tre posti con la paratia | Disegno quotato a tre viste, scheda tecnica e foto: 95% di fianco e dietro, 91% davanti |
  | OMM Gattino (499) | Camioncino degli anni '50 col muso tondo: griglia alta cromata, parabrezza in due pezzi coi tergicristalli appesi, cabina sopra il motore, due finestrini dietro, cassone a sponde, ruote dietro gemellate, sportelli che si aprono controvento | Cinque foto dello stesso esemplare e dépliant quotato: errore medio 1-3 pixel |
  | Lamborghina Trattore R1 (531) | Trattore scoperto del 1961, arancio e azzurro: cofano col muso a griglia, motore a vista, marmitta in piedi, sedile a conchiglia sulla molla, ruote dietro alte 1,19 m coi tasselli, parafanghi, barra di traino | Otto foto dello stesso esemplare: errore medio 1-2 pixel |
  | Fiet Bassa Marea SW (404) | Familiare di fine anni '90: portellone col vetro nero, fanali alti sui montanti, barre sul tetto, montanti scuri, sportelli davanti che si aprono | Disegno a quattro viste e scheda tecnica: 97-99% |
  | Fiet Cromo (426) | Berlina del 1985 col portellone: muso squadrato con mascherina a listelli, paraurti scuri con la riga chiara, fascia nera fra i fanali, sportelli davanti che si aprono | Disegni a quattro viste e scheda tecnica: 94-98% |
  | Alfa Remo 165 (405) | Berlina sportiva di fine anni '80: scudetto col cofano a V, fascia bassa grigio scuro con le righe, fanali da un lato all'altro, sportelli davanti che si aprono | Disegno a quattro viste e scheda tecnica: 93-98% |
  | Lancetta Flavio (585) | Berlina del 1971 a tre volumi: scudo grande in mezzo alla mascherina, quattro fari tondi, paraurti e cornici cromate, sportelli davanti che si aprono | Disegno a quattro viste e scheda tecnica: 95-98%, 89% davanti (il disegno non mostra il sotto) |
  | Lancetta Aurelio (507) | Scoperta a due posti del 1956: scudo che sporge dal muso, parabrezza avvolgente, paraurti spezzati, ruote a raggi, sedili di cuoio, volante di legno, sportelli che si aprono | Disegno a quattro viste e scheda tecnica: 96-97% |
  | Alfa Remo Giulietto (540) | Compatta a cinque porte del 2010: scudetto cromato con la targa di lato, fari a goccia scuri coi led, maniglie dietro nascoste nel finestrino, fanali a lama, spoiler, sportelli davanti che si aprono | Disegno di fianco, davanti e dietro, due foto e scheda tecnica: 92-97% |
  | Maserotti Cinqueporte (580) | Ammiraglia sportiva del 2008-2012: griglia ovale cromata a stecche con la V in alto, nervature a V sul cofano, tre prese d'aria per parafango, finestrini bordati di cromo, fanali a triangolo, quattro scarichi, sportelli davanti che si aprono | Disegno a quattro viste e scheda tecnica: 94-97% |
  | Mercedez Classe Z Limousine (409) | Ammiraglia tedesca del 2020: griglia larga cromata a listelli, fari sottili coi led, tre prese d'aria bordate di cromo, finestrini con la cornice cromata, maniglie a filo, fanali a triangolo uniti da un listello, quattro scarichi, sportelli davanti che si aprono | Disegno quotato a quattro viste: 95-99% |
  | Autobus delle Ferrovie del Sud Estremo (431) | Corriera azzurra di fine anni '80, lunga 12 metri: parabrezza grande con gli angoli tondi, finestrini divisi in alto, sportelli dei bagagli, griglie del motore in coda, sedili blu, cappelliere, posto di guida, numero di vettura ed emblema della compagnia | Sei foto di mezzi uguali (`Tools/foto_simmetria.py`) |
  | Pullman delle Ferrovie del Sud Estremo (437) | Gran turismo azzurro di metà anni 2000, lungo 12 metri: vetri alti con la fascia nera a onda, specchi a orecchio, fari a mandorla, colonne di fanali tondi in coda, condizionatore sul tetto, poltrone blu su due file, pannello bianco SALENTO dietro la porta, numero di vettura ed emblema della compagnia | Sei foto di mezzi uguali (`Tools/foto_simmetria.py`) |
  | Fiet 1101 (467) | Berlina di famiglia del 1962-66, con la targa nera: fari tondi cromati in punta ai parafanghi, griglia a rete, modanatura cromata sul fianco, passaruota bordati, codine coi fanali a goccia, feritoie dietro la porta, rostri di gomma, sportelli davanti che si aprono | Due disegni, scheda tecnica e foto: 92-97% |
  | Ciaone 50 (481) | Motorino a pedali | Quattro foto vere dello stesso esemplare (`Tools/foto_veicolo.py`) |
  | Gilerra Saturnu 500 (523) | Moto rossa dei primi anni '50 col motore tutto a vista: alette, carburatore, catena, scarico, cavi | Sei foto, allo stesso modo |

- **Arredi urbani** CC0 in GPU instancing.
- Vedi [MODELLI.md](MODELLI.md).

### Veicoli e pubblicità

- I veicoli hanno nomi di marche storpiate (Fiet Pandora, Piaggo Apetta, Alfa Remo Giulietto, Lancetta Dedalo, Mercedez...), mostrati quando sali, e lo stemma della marca sulla mascherina, o sul serbatoio per le due Ducatti.
- Targhe italiane con le misure vere, diverse per epoca (nere con la provincia arancione, bianche, moderne con le bande blu), da moto, da cinquantino, dei Carabinieri, della Polizia e dei Vigili del Fuoco, con un numero a caso per ogni auto.
- Le auto parcheggiate sono soprattutto utilitarie e pick-up da campagna.
- Lungo le strade ci sono cartelloni illustrati con marchi salentini storpiati (Caffè Quinta, Birra Ruffo, Radio Norma, Ferrovie del Sud Estremo, La Notte della Tarantola...).

### Modding

- Personaggi, vestiti, veicoli, missioni, negozi e mappa sono file JSON: si estende il gioco senza scrivere C#.
- Vedi [MODDING.md](MODDING.md).
