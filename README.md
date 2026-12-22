# Salento Stories

![Salento Stories](Docs/Salento/logo_salento_stories.png)

Un gioco open-world ambientato nel **Salento**, con una storia salentina che parte da **Galatina**,
nato sul motore open source [SanAndreasUnity](https://github.com/in0finite/SanAndreasUnity) (licenza MIT) e ora con un nucleo di gioco tutto suo.

![La mappa del gioco](Docs/Salento/mappa_gioco.png)

*La mappa grande (Tab) con tutto il Salento. Avvicinandosi compaiono vie coi nomi, case, giardini, chiese, botteghe: [mappa_centro.png](Docs/Salento/mappa_centro.png) è il centro di Galatina. (Anteprime fatte fuori dal gioco, con gli stessi dati.) Schema con i luoghi delle missioni: [mappa_anteprima.png](Docs/Salento/mappa_anteprima.png).*

![Il rilievo del Salento usato nel gioco](Docs/Salento/rilievo_anteprima.png)

*Il rilievo: quote vere del terreno dal modello Copernicus, con le serre a sud (fino a ~190 m) e le scogliere tra Otranto e Leuca. Lo genera `Tools/genera_rilievo.py`.*

![Le piante dei paesi](Docs/Salento/paesi_anteprima.png)

*Le piante di 20 dei 29 paesi, con vie ed edifici veri presi da OpenStreetMap: da Galatina e Lecce fino a Gallipoli, Otranto e Leuca.*

| | | |
|---|---|---|
| ![L'officina vista dalla strada](Docs/Salento/foto_officina_fuori.jpg) | ![La serranda si alza quando arrivi in auto](Docs/Salento/foto_officina_serranda.jpg) | ![L'interno dell'officina col menu delle modifiche](Docs/Salento/foto_officina_interno.jpg) |

*Galatina, dicembre 2026: l'officina di Don Mimmo a piedi, la serranda che si alza quando arrivi al volante, e l'interno dove si modifica l'auto. In alto a destra arma, ora, vita e soldi.*

## Cosa c'è

| | |
|---|---|
| **Mappa del Salento** | Generata a runtime da `world.json`: costa vera da OpenStreetMap (circa 2.000 punti, allineata ai paesi di mare), 29 paesi (Galatina, Lecce, Gallipoli, Otranto, Leuca, Casarano, Soleto, Aradeo, Tuglie, Salice Salentino...) con le marine di San Foca, Santa Maria al Bagno e Santa Caterina, e Torre Colimena in fondo a nord-ovest, superstrade a doppia carreggiata (SS101 Lecce–Gallipoli, SS16 Lecce–Maglie–Otranto, SS274 Gallipoli–Leuca) con guard-rail, svincoli, cavalcavia e cartelli come quelli veri, statali e provinciali (da un paese ai vicini si va quasi sempre diretti), le litoranee lungo tutta la costa, da San Cataldo a Otranto, Leuca, Gallipoli e Porto Cesareo, 38 stradine di campagna dove passano quelle vere (Vernole, Leverano, Presicce, Minervino, Alezio...), fino a Punta Palascia, all'uliveto di nonna e a qualche spiaggia, la ferrovia con 19 stazioni (tutti i paesi del gioco che ce l'hanno nella realtà), binari con traversine, ghiaia ed erbacce, passaggi a livello con le sbarre, ponti e sottopassi dove ci sono davvero (cavalcavia su terrapieni d'erba con travi, piloni e reti, ponti di ferro su spalle di tufo per il treno), la stazione vera di Lecce (atrio che si attraversa a piedi, orologio, pensiline sulle quattro banchine) col suo scalo e i tronchini in fondo ai binari, uliveti (anche quelli seccati dalla Xylella; quello di nonna Tetta è mezzo sano e mezzo secco, con l'aia, le reti per la raccolta e il casolare crollato in cui si entra), pini, lecci e palme, pajare, muretti a secco di pietre vere tutte diverse (con tratti crollati) e guard-rail ai bordi delle strade, messi dove li segnano OpenStreetMap e la carta della Regione e alternati a tratti aperti da cui si esce nei campi, campi di forma e misura diversa orientati come la strada vicina, divisi da muretti a secco con i varchi e da stradelle bianche, monumenti (Guglia di Soleto, Faro di Leuca, castelli, chiese in pietra leccese). Distanze fra paesi in scala ~1:3 (un po' più larghe attorno a Galatina, se no i paesi si toccano), paesi in scala 1:1. Rilievo vero: quote del terreno dal modello Copernicus (Galatina ~80 m, le serre fino a ~190 m, falesie a picco da Otranto a Leuca, a Porto Selvaggio e a Sant'Andrea, alte come quelle vere fino a 26 m, con strati di calcare, grotte, frane da cui si risale e scogli bassi con le pozze dove la costa è bassa), quasi 29 km di spiagge dove sono davvero (sabbia chiara sullo Ionio e dorata sull'Adriatico, battigia, posidonia, dune con la staccionata, acqua bassa e turchese in cui si cammina prima di nuotare), con un'ottantina di lidi (ombrelloni e lettini, chiosco, cabine, bagnino, pedalò: c'è anche il Lido Ombrellone Selvaggio della radio) e in mezzo la spiaggia libera, con la gente in costume che prende il sole, fa il bagno, passeggia sulla riva e sta al chiosco (tanta a metà mattina e nel pomeriggio, meno a pranzo o col brutto tempo, nessuno di notte), strade e paesi seguono salite e discese; campagne dall'uso del suolo vero della Regione Puglia (uliveti e seminativi a campi, pinete, macchia, incolti, spiagge di sabbia e scogliere, ognuno dov'è davvero), con i suoli e i campi sfumati fra loro da uno shader, e attorno al giocatore ciuffi d'erba, cespugli e sassi; nei campi vigne, orti con lo spaventapasseri, serre, pannelli solari, balle di fieno e papaveri, fichi d'India e agavi lungo i muretti, casolari (anche in rovina), pozzi, vasche, traìni, menhir, dolmen e specchie, e i pali della luce lungo le strade; i palazzi restano dritti (piani e tetti orizzontali, la base scende fino a terra). Vedi [anteprima](Docs/Salento/rilievo_anteprima.png). |
| **Storia** | 20 missioni principali in 6 capitoli, da Galatina a Santa Maria di Leuca, più 37 missioni secondarie nei paesi. Dialoghi in dialetto salentino con traduzione. Vedi [STORIA.md](Docs/Salento/STORIA.md). |
| **Sistema missioni** | Missioni in JSON, senza scrivere codice: dialoghi, spostamenti, veicoli, nemici, alleati, timer, ora del giorno, incendi. I luoghi possono cambiare con la storia: in "L'ulivo che brucia" gli ulivi secchi del nonno prendono fuoco davvero, col fumo che si vede dalla strada, e restano neri col cartello del parco agrivoltaico. Vedi [MISSIONI.md](Docs/Salento/MISSIONI.md). |
| **HUD** | All'avvio il logo del gioco compare sopra uno di tre dipinti, a caso: Apetta fra gli ulivi, festa in piazza, Pandora a Porto Selvaggio (`Resources/Salento/Hud/caricamento_1..3.jpg`). Quasi ogni paese (e Porto Selvaggio) ha un logo suo, da Lecce a Torre Colimena, Salice Salentino e Tuglie: la prima volta che ci entri compare per 5 secondi in alto, sopra il personaggio; le volte dopo esce il nome scritto in basso a destra, anche in dialetto. I loghi sono in `Resources/Salento/Loghi/<id>.png` (per aggiungerne uno basta un file con l'id del paese o del luogo). In alto a destra, come nei GTA: icona dell'arma, ora, barra rossa della vita, soldi e stelle di ricercato. Poi obiettivi con distanza e direzione, sottotitoli, tachimetro con lo stato del mezzo, tasti a schermo secondo la situazione (a piedi, in auto, in barca, a nuoto), diario (**J**). |
| **Combattimento** | Pugni e armi da fuoco con mira, salto e accovacciamento, telecamera libera. La mira si aggancia da sola al nemico vicino al mirino (poco col mouse, di più col pad). Ogni colpo d'arma da fuoco dà un rinculo che alza un attimo la visuale e una piccola scossa, più forti con doppietta e fucile. A mani nude Uccio scatta sul bersaglio, i colpi spingono indietro e interrompono chi li prende. La vita risale da sola dopo 10 secondi senza danni. Ricovero all'ospedale quando si viene messi KO. |
| **Polizia** | Livello di ricercato da 1 a 5 stelle: per seminarli sparisci dalla vista, cambia auto o rivernicia in officina; da 3 stelle trovi posti di blocco. Con una stella sola non sparano: ti corrono dietro e, se ti restano addosso, ti arrestano (multa e rilascio in paese); dalla seconda tirano fuori la pistola. Le "Gazzelle" dei Carabinieri inseguono sulle strade vere, con lampeggianti e sirena. Non scatta negli scontri delle missioni. I carabinieri hanno la divisa vera (berretto con la fiamma, bandoliera bianca, alamari, banda rossa) con i segni del grado (carabiniere, appuntato, maresciallo) e ognuno ha una faccia diversa, scelta a caso. |
| **Veicoli e barche** | Si possono rubare le auto, anche con qualcuno dentro. Fisica di guida rifatta, esplosioni con palla di fuoco e scintille, fumo dal motore danneggiato sempre più scuro, auto in fiamme e relitti che fumano (particellari in `Core/Effetti.cs`). Gli sportelli (auto, furgoni, camion, Ape) si aprono quando sali e scendi, i vetri si rompono con colpi e botte, paraurti e fari si rovinano. Quando si accendono le luci, i fari a scomparsa della Ferruri Testadura e della Lancetta Stratosfera si alzano. In moto si sta seduti sulla sella con le mani strette sulle manopole e i piedi sulle pedane (chinati in avanti sulle sportive) e in curva piegano insieme moto, ruote e pilota. Officina come in GTA: arrivi al volante, la serranda si alza ed entri; dentro la telecamera gira attorno all'auto e scegli vernice, cerchi, alettoni e motore vedendoli prima di pagare. In mare si nuota e si guidano gozzi e motoscafi. |
| **Aeroporto militare** | La base aerea vera, a nord di Galatina, a grandezza naturale e ricostruita sulla mappa: pista 14/32 di 2 km con numeri, soglie e luci di bordo, raccordi, piazzali, cinque hangar, ricoveri dei jet, torre di controllo, caserme, serbatoio a scacchi, radar, 8 km di rete col filo spinato e quindici altane. Funziona come Fort Zancudo: davanti ai due cancelli esce l'avviso, se entri (anche volando sotto i 70 m) dopo due secondi e mezzo scattano quattro stelle, la sirena e gli avieri che sparano, con altri che arrivano di corsa finché sei dentro. Fuori dalla rete ci pensano i Carabinieri. Sui piazzali ci sono quattordici jet da addestramento Maccarruni M-33 da rubare: si decolla, si fanno virate, giri della morte e tonneau, si atterra dove c'è spazio; se va male ti lanci col seggiolino e scendi col paracadute. Sotto le ali hanno due cannoni: i colpi scoppiano dove arrivano (persone, auto, altri jet, la sbarra dei cancelli), il mirino segna il punto esatto e si aggancia da solo a militari e pattuglie vicini alla linea di tiro, mai ai passanti; sparare sulla base fa scattare le quattro stelle anche da lassù. Lo stormo ("Scuola di volo «Le Cuccuasce»") è inventato. |
| **Attività** | Nei marcatori viola (**E**): sala slot e "virtualini" (nella sala si entra a piedi, come un centro scommesse: ai banconi, ai totem e alla cassa c'è il terminale SalentoBet, rosso e bianco come il logo, con il palinsesto a conto alla rovescia, la schedina singola o multipla e lo scontrino; la giornata si guarda in diretta sui televisori o a tutto schermo, con spezzoni di calcio veri a bassa risoluzione montati a caso secondo la partita virtuale, quando ci sono in `Tools/sorgenti/video_calcio/`, e sopra la grafica da TV di SalentoBet: tabellone coi colori delle squadre, scheda con le quote su fondo neutro prima del fischio, fascia del gol, fine primo tempo e risultato finale; si sentono la folla, l'"ohhh" sui tiri, il boato ai gol e i fischi dell'arbitro, fatti dal gioco; poco dopo il fischio finale i risultati escono sul televisore e una freccia ti dice dove guardarli, poi ti porta alla cassa a riscuotere), pasticceria e bar (il caffè leccese fa correre di più), ferramenta/armeria, officina e garage, taglie, e nelle stazioni il treno: si sceglie il paese, si paga il biglietto (4 € più 70 centesimi al chilometro) e si arriva, con l'orologio avanti del tempo del viaggio. A piedi l'officina ripara e noleggia; le modifiche si fanno entrando con l'auto (dentro c'è un'officina vera: ponte a due colonne, banchi, gomme, fusti d'olio, il calendario del ricambista e in fondo l'insegna dell'officina). Corse a tempo tra paesi (**L** su auto e moto). Lavoro ripetibile: consegne di pasticciotti con l'Apetta (**L**), sempre più lontane a ogni livello. Da collezionare: i 10 Tamburelli della Taranta. |
| **Radio** | In auto e in barca (**R**): Radio Norma, Radio Grecìa (con le notizie di Ninetta sui capitoli fatti), TeleRamo FM e Radio Eden (reggae e raggamuffin salentino). Ogni stazione suona i brani che trova nella sua cartella in `Resources/Salento/Radio/`; la musica si abbassa quando qualcuno parla e si spegne quando scendi. |
| **Stile PS2** | Filtro leggero: immagine a 720 righe, morbida e con i bordi lisciati, e una correzione colore che cambia con l'ora: giorno caldo e saturo senza bianchi bruciati, tramonto arancio, notte blu scura con la luna che fa ombre e le pozze dei lampioni che si staccano. I fari si accendono al tramonto col loro ritmo vero (Punta Palascia un lampo ogni 5 secondi, Leuca tre ogni 15, Torre San Giovanni due secondi accesa e due spenta). Luce ambiente a tre toni (cielo, orizzonte, riflesso della pietra da terra); texture piccole ma filtrate, misure degli edifici vere (DBT Puglia). Le regole sono in [STILE.md](Docs/Salento/STILE.md). |
| **Cielo** | Azzurro sfumato con le nuvole bianche che girano piano col vento, veli sottili in alto, sole e luna con l'alone, stelle. Segue l'ora e il meteo: alba e tramonto arancio e viola, scirocco lattiginoso di sabbia, coltre grigia quando è coperto, cielo nero coi lampi nel temporale. Il sole sorge a est e tramonta a ovest: a Gallipoli va giù verso il mare. All'orizzonte sfuma nella foschia (`World/Cielo.cs`, `Cielo.shader`, nuvole da `Tools/genera_cielo.py`). Il mare riflette il cielo di quel momento: azzurro con le nuvole di giorno, arancio al tramonto, grigio nel temporale, con la scia del sole o della luna spezzata dalle onde. |
| **Paesi reali** | Tutti i 29 paesi hanno vie, piazze, parchi, binari ed edifici presi da OpenStreetMap; sagome degli edifici dal DBT Puglia e altezza vera casa per casa dalla Carta Tecnica Regionale (31.000 corpi di fabbrica misurati); isolati veri tutti al loro posto, anche al bordo del paese; larghezza vera delle vie, marciapiedi rialzati con cordolo, alberi, arredi, aree verdi e muri di cinta in tufo al loro posto. Ogni paese si costruisce quando ti avvicini e si smonta quando ti allontani. Nei paesi di mare c'è la costa vera, che scende in acqua con scogli, spiagge, banchine e massi, e i porti hanno pontili, fanali e più di 2.000 barche ormeggiate dove stanno nella realtà. Gallipoli vecchia c'è tutta: l'isola intera sul suo pianoro, chiusa dalle mura a picco sul porto e sulla spiaggia della Purità. Otranto vecchia ha le sue: bastione sul porto, Torre Matta, Porta Terra e Porta Alfonsina da attraversare, il castello dentro il fossato coi pini, dove si passeggia sotto i ponti ad archi. Nelle vie in salita gli isolati sono file di case a gradini, ognuna alla sua altezza, con porte e serrande a livello della strada e un piano in più dove il terreno scende (Castro, Otranto, Leuca, via De Pace a Gallipoli). A Leuca la collina del faro è quella vera: 5.500 alberi al posto giusto (pini, lecci, lentischi, ulivi), prati secchi e scogliera presi dalle mappe e dalla foto aerea della Regione, sentieri, e la Scalinata Monumentale dell'Acquedotto da salire a piedi, con la cascata di massi in mezzo. Monumenti alle coordinate reali. Vedi [anteprima](Docs/Salento/paesi_anteprima.png). |
| **Centri storici** | Intonaci diversi casa per casa (calce a pennello, frattazzo, spruzzato fine), con la vernice vecchia che si sfoglia. Pietra leccese in conci da 25-30 cm, dorata, chiara o vecchia: ogni chiesa ha la sua. 46 stili di facciata da foto vere: case a corte, a schiera, palazzi e botteghe del centro di Galatina; pietra leccese a vista, balaustre e balconi lunghi a Lecce, Nardò, Galatone, Copertino e Maglie; calce bianca e case pastello nei paesi di mare. Ogni paese usa soprattutto gli stili della sua zona. Crepe, intonaco caduto sul tufo, vernice sfogliata, colate e macchie d'umido sparsi a caso (`Facciata.shader`), diversi da casa a casa: qualcuna quasi pulita, qualcuna malmessa. Tende dei negozi una diversa dall'altra (`SiepiTende.cs`): a tinta unita, a righe larghe, strette o doppie, con fasce e bordi chiari; a telo, a cappottina o spezzate; orlo dritto, a smerli, a punte o a merli; nuove o scolorite dal sole. Finestre, portali, balconi ed edicole votive (teca a vetri, nicchia, cornice barocca, con santi diversi, anche San Paolo) sono pezzi 3D sopra il disegno. Vie del centro a chianche, qualche centimetro sotto l'asfalto. |
| **Strade, muretti e tetti** | Chianche di calcare chiaro nei centri, marciapiedi a mattonelle, sterrati e pietrisco con la loro grana, guaina a teli sui tetti piani. Tre versioni per tipo: asfalto nuovo sulle vie principali, consumato o rattoppato sulle altre, con buche, toppe, scavi e crepe sparsi a caso (`Asfalto.shader`), mai uguali da una via all'altra; pajare in pietra chiara, dorata o vecchia coi licheni a seconda della zona; coppi e prati dei parchi misti, nuovi o vecchi, verdi o secchi; siepi e fioriere di otto piante (pitosforo, alloro, lentisco con le bacche, rosmarino, oleandro, bouganvillea, gerani, mezza secca), squadrate, bombate o a cespugli, coi ciuffi che spuntano dal bordo (`Tools/genera_texture_suoli.py`). Siepi basse attorno ai parchi, coi varchi per entrare, e villette di periferia arretrate, col giardino davanti, la siepe e i pilastrini del cancello. |
| **Chiese e piazze** | Le chiese dei paesi senza un modello proprio hanno i fianchi con lesene, finestroni e porta laterale, e la facciata sul lato giusto (controllato paese per paese sulle foto aeree della Regione): barocca a due ordini con volute, nicchie dei santi e campanile a cupoletta di maiolica, romanica a capanna col rosone e il protiro, intonacata col campanile a vela, cappella. Davanti, il sagrato a chianche con i gradini e i paracarri. Al centro di molte piazze grandi una fontana in pietra leccese o una colonna votiva col santo; statue, busti, croci, stele e monumenti ai caduti stanno dove sono davvero; gradini di pietra davanti ai portoni delle case vecchie. San Domenico a Nardò, la Chiesa Madre e la Torre dell'Orologio di Galatina, Santa Croce, la Colonna di Sant'Oronzo, la Basilica del Rosario e San Matteo (con la facciata curva, la "colonna del diavolo" e il campanile a vela) a Lecce, la Guglia di Raimondello a Soleto, la Cattedrale di Sant'Agata a Gallipoli il Santuario del Crocifisso a Galatone (che adesso ha tutto il suo centro storico) e il Duomo di Maglie con la facciata ondulata e il campanile di 47 m sono modellate sul vero, con colonne, telamoni, santi scolpiti, stemmi e iscrizioni. Accanto a San Domenico c'è Piazza Salandra intera: la Guglia dell'Immacolata, il Palazzo di Città col loggiato aperto, il Sedile con le vetrate e San Trifone. A Punta Palascia c'è il faro vero, sul punto più a est d'Italia, con la casa dei fanalisti, il cortile e la scogliera. La Cappella di San Paolo a Galatina è dov'è davvero, dentro Palazzo Tondi-Vignola: si entra nella cappella con l'altare e, dal portone, nella corte col pozzo delle tarantate. La Pupa di Piazza Alighieri (la "Lampada senza luce" di Gaetano Martinez) è una fontana vera: quattro zampilli a calice che salgono e ricadono, l'acqua increspata, il rumore quando ti avvicini e, di notte, i fari sott'acqua. Nel giardino accanto, in mezzo all'aiuola tonda, c'è il Monumento ai Caduti: il fante sulla roccia, la lampada votiva e in cima la Patria con l'insegna romana. |
| **Animazioni** | I passanti fermi parlano al telefono, stanno a braccia conserte, fumano o parlano a gesti con la mano a pigna; agli spari vicini alcuni si buttano giù con le mani sulla testa e poi scappano, e attorno a una rissa la gente si ferma a guardare. Uccio apre la portiera e si infila in auto, scende dall'auto e dalla Vespa; chi viene derubato dell'auto finisce a terra e si rialza. Il terzo colpo a mani nude è un calcio, la mazza si dà con tutto il corpo, e calci e mazzate buttano a terra. Si muore in due modi; saltando contro un muretto basso Uccio ci sale sopra con le mani, e dopo un volo alto rotola o cade a terra. |
| **Scene delle missioni** | I dialoghi delle missioni sono scene come nei GTA: bande nere, la telecamera stacca su chi parla (campo largo, di spalle, primo piano) e si muove piano, i personaggi camminano, gesticolano, fumano, si girano e si picchiano mentre parlano; segnalini e minimappa spariscono. "Il ritorno" è la prima missione scritta così. Ogni battuta può avere un umore: chi parla punta il dito arrabbiato, abbassa la testa triste, si mette le mani nei capelli, si tira indietro sorpreso coi palmi aperti, ride, implora a mani giunte o alza le spalle. Uccio e i 12 personaggi della storia hanno la faccia animata (da Microsoft Rocketbox): muovono le labbra sulle parole della battuta, sbattono le palpebre e cambiano espressione; i passanti che chiacchierano muovono la bocca. Chi parla si riconosce da solo in tutte le missioni (dal nome o dal personaggio) e le note di recitazione del copione diventano gesti ed espressioni. In auto le chiacchiere scorrono mentre guidi verso la meta, già segnata: se sbatti chi parla si zittisce e quando torni a guidare tranquillo ridice la battuta interrotta; se scendi la chiacchierata aspetta. Chi chiacchiera con te sale davvero in macchina e scende all'arrivo. Le telefonate cominciano con lo squillo e, se sei fermo a piedi, Uccio si porta il telefono all'orecchio (con il telefonino in mano, anche i passanti che telefonano); nei sottotitoli chi parla al telefono ha il nome azzurro col simbolo ☎ (♫ se parla alla radio). Le battute secche durano poco, così gli scambi veloci restano veloci. |
| **Locali** | ~1.700 attività vere nella loro posizione, con il nome storpiato (es. "Keys" → "Bar Chiavi", "Conad" → "Conat") e un'insegna originale, non il logo vero. Alcune insegne e cartelloni sono fatti a mano con l'IA (`Tools/grafiche_ia/`, prompt in `Docs/Salento/PROMPT_GRAFICHE.md`); le insegne a bandiera sporgono dal muro. |
| **Veicoli e pubblicità** | I veicoli hanno nomi di marche storpiate (Fiet Pandora, Piaggo Apetta, Alfa Remo Giulietto, Lancetta Dedalo, Mercedez...), mostrati quando sali, e lo stemma della marca sulla mascherina (fatto con l'IA); targhe italiane con le misure vere, diverse per epoca (nere con la provincia arancione, bianche, moderne con le bande blu), da moto, da cinquantino, dei Carabinieri, della Polizia e dei Vigili del Fuoco, con un numero a caso per ogni auto; le auto parcheggiate sono soprattutto utilitarie e pick-up da campagna. Lungo le strade ci sono cartelloni illustrati con marchi salentini storpiati (Caffè Quinta, Birra Ruffo, Radio Norma, Ferrovie del Sud Estremo, La Notte della Tarantola...). |
| **Semafori** | 65 incroci e attraversamenti con il semaforo in 15 paesi, nei punti veri (OpenStreetMap, controllati sulle foto aeree): verde a turno fra le due strade, giallo, linea d'arresto. Le auto si fermano al rosso e fanno la coda. |
| **Viabilità e segnaletica** | Sensi unici, rotatorie, limiti, ZTL, divieti di sosta e svolte vietate veri (OpenStreetMap) in tutti i paesi, rispettati dal traffico, che si ferma agli stop e dà la precedenza. Cartelli italiani ai loro posti, 118 tipi: stop, precedenze, divieti, limiti, sosta con gli orari, scuole, dossi, ZTL, parcheggi, inizio e fine del paese. Indicazioni agli incroci grandi coi paesi vicini e i km veri, targhe di marmo coi nomi delle vie e numeri civici, passi carrabili, specchi. Sull'asfalto: strisce, STOP, frecce di corsia, limiti, SCUOLA, BUS, posti auto bianchi, blu, gialli e per disabili (con le auto parcheggiate dentro), carico e scarico, isole zebrate, cordoli gialli e neri. Fra i paesi: chilometriche, delineatori, frecce nelle curve strette, avvisi e croci dei passaggi a livello, bivi, cantieri coi coni. Dove la mappa non segna stop, precedenze e cartelli minori, sono dedotti dalle strade con le regole del Codice. |
| **Vita in strada** | Minimappa del Salento (vie ed edifici veri, obiettivi e missioni, e in viola la strada da fare fino all'obiettivo o al segnaposto che metti sulla mappa grande; nei paesi è nitida, a 0,75 m per pixel) e mappa grande a tutto schermo col tasto Tab, disegnata dal gioco coi dati veri: si ingrandisce verso il puntatore con la rotellina (o Q/E), si trascina col mouse, e più ti avvicini più cose compaiono (da tutto il Salento a 160 m: campi, vie coi nomi, case, giardini, barche ai moli, botteghe); icone per missioni, attività, tamburelli, stazioni e monumenti, con un elenco cliccabile che ti porta alla più vicina, traffico con auto guidate dall'IA sulle strade vere e pedoni che passeggiano sui marciapiedi dei paesi. I passanti commentano in dialetto quello che succede (il tempo, la sera, la tua macchina) e protestano se li sfiori o li urti con l'auto. I passanti sono persone vere come i protagonisti (Microsoft Rocketbox, 23 facce diverse, con la faccia animata), e fra loro non girano più copie dei personaggi della storia. In spiaggia i bagnanti stanno stesi, seduti o in acqua, parlano del mare in dialetto, e se si spara o gli arriva addosso un'auto si alzano e scappano. I passanti derubati non spariscono sotto gli occhi. Di sera si accendono le luci delle vie, una ogni 12 metri circa: pali e lanterne a muro si alternano (nei vicoli dove il palo non ci sta e davanti ai portoni, lanterna a muro). La luce è un trucco leggero, pensato anche per i telefoni: una mappa di luce vista dall'alto ricorda per ogni punto il lampione più vicino, e lo shader lo illumina come una lampada vera: selciato, facciate di fronte e piani alti, la lanterna ha un alone visibile fino in fondo alla via (come le corone di GTA San Andreas) e solo i lampioni più vicini fanno una luce vera, debole, per illuminare le persone. Case e strade usano uno shader proprio, semplice, al posto dello Standard di Unity. |
| **Modelli 3D** | Monumenti fatti con script Blender da foto vere (es. la Quercia Vallonea di Tricase, nel suo posto vero sulla strada per il mare, la Basilica di Santa Caterina, con facciata raddrizzata, affreschi e volte, o il Castello di Gallipoli, col Rivellino in cui si entra dal ponte levatoio: dentro c'è il vecchio cinema all'aperto), veicoli modulari (cinquanta presi da Sketchfab, CC-BY; le auto con gli sportelli davanti che si aprono (tagliati sulla fessura vera di ogni auto, con spessore, pannello interno e cerniera; in su quelli della Lamborghina Diavulu), nello stile che faranno tutti: `Modelli/veicoli_esterni.py`, anteprima in `Docs/Salento/veicoli_esterni.png`; fra questi la Gazzella dei Carabinieri, la Pantera della Polizia, il taxi di Lecce e l'ambulanza del 118 con le livree dipinte con Nano Banana sulle viste del modello (`Tools/livree_viste.py`, `Tools/livree_ritaglia.py`), la Vespetta, otto fra moto e scooter e un quad (`Modelli/moto.py`: Ducatti, Moto Guzzo, Aprilla, Cagivo e la Vespetta della pizzeria col bauletto), il furgone della Pasticceria De Paolis, l'auto dei Vigili del Fuoco e il carro attrezzi; l'Ape 50 (dal disegno in proiezione ortogonale, combacia al 95-97% con le tre viste) e la Lancetta Stratosfera (dai disegni quotati, sagoma controllata sopra al disegno) sono nostre, fatte da zero con l'"officina" (`Modelli/officina/`: ricette che costruiscono il veicolo nel formato della serie, con le texture comuni del material system, e lo passano dallo stesso convertitore); allo stesso modo è fatta la Fiet 128 (modello 402), utilitaria italiana anni '70 costruita dal disegno a quattro viste e dalla scheda tecnica, con muso inclinato, paraurti con la gomma e sportelli che si aprono (combacia al 95-99% con le quattro viste), e la Fiet Duo (modello 436), l'utilitaria di fine anni '80 in versione tre porte, coi paraurti di plastica nera, le fasce sui fianchi e gli sportelli che si aprono (combacia al 95-99% con le quattro viste), e la Fiet Cinquino (modello 401), la piccola tonda degli anni '60 col mezzo tetto di tela, le feritoie del motore dietro e gli sportelli che si aprono (combacia al 95-97% con le quattro viste), e il motorino a pedali Ciaone 50 (modello 481), misurato su quattro foto vere dello stesso esemplare (`Tools/foto_veicolo.py`), e la Gilerra Saturnu 500 (modello 523), moto rossa dei primi anni '50 col motore tutto a vista (alette, carburatore, catena, scarico, cavi), misurata allo stesso modo su sei foto, arredi urbani CC0 in GPU instancing. Vedi [MODELLI.md](Docs/Salento/MODELLI.md). |
| **Modding** | Personaggi, vestiti, veicoli, missioni, negozi e mappa sono file JSON: si estende il gioco senza scrivere C#. Vedi [MODDING.md](Docs/Salento/MODDING.md). |

## Requisiti

- **Unity 6** (il progetto è su 6000.6.3f1), con un account Unity collegato in Unity Hub (licenza Personal gratuita).
- **Git LFS**, per scaricare i file pesanti (`.blend`, `.fbx`, `.glb`, `.bin`...): `git lfs install` prima di clonare.
- Nessun file di altri giochi: mondo, personaggi, veicoli e armi sono tutti nostri, CC0 o CC-BY (citati qui sotto).

## Come provarlo

1. Apri il progetto con Unity 6.
2. Menu **Salento → 1. Crea scena Salento** (crea `Assets/Scenes/Salento.unity`, vuota: il resto lo crea il codice).
3. Premi **Play**. Si parte dalla stazione di Galatina: entra nella colonna gialla e premi **Y**.

Altre voci del menu **Salento**:

| Voce | |
|---|---|
| **2. Anteprima mappa nell'editor** / **3. Rimuovi anteprima** | Guarda la mappa senza giocare |
| **4. Crea eseguibile Windows** | Build del gioco |
| **Controllo missioni (circa 4 min)** | Avvia una per una tutte le missioni e segnala quelle che non partono, falliscono da sole o danno errori |
| **Foto dei luoghi delle missioni (in Play)** | Fogli 4×4 con le foto di tutti i posti usati dalle missioni |
| **Controllo partita (30 s)** | Avvia il Play, chiama i Carabinieri e dopo 30 s scrive OK o FALLITO (errori in console, RAM oltre 5,5 GB, nessuna volante arrivata) |
| **Giro di misura (circa 1 min)** | Porta Uccio nel centro di Lecce, a Galatina, in campagna e al porto di Gallipoli, misura i fotogrammi al secondo in ognuno e li scrive in `Logs/misure_fps.txt`: per confrontare prima e dopo un cambiamento |
| **Verifica sistemi (Self-Test)** | Controlla che i sistemi di gioco siano a posto |
| **Test → Prova prima missione e armi** | Prova veloce della missione 1 |
| **Crea prefab dei monumenti dai modelli** / **Crea animazioni personaggi** | Rigenera prefab e animazioni dopo aver cambiato i modelli |
| **Azzera salvataggio** | Ricomincia da capo |

Le prove automatiche (sistemi, jet e cannone) sono in *Window > General > Test Runner*, scheda *EditMode*; girano anche nel cloud di Unity, senza PC: [Docs/Salento/PROVE_CLOUD.md](Docs/Salento/PROVE_CLOUD.md).

| Tasto | A piedi | In auto / in barca |
|---|---|---|
| **WASD** / **Shift** | Cammina / corri | Gas, freno/retro, sterzo |
| **Mouse** | Gira la telecamera (clic per catturare il mouse, **Esc** per liberarlo) | |
| **Tasto sinistro** / **destro** | Spara (senza arma: pugno) / mira | |
| **Q**, **1–6** | Cambia arma | |
| In auto: **destro** + **sinistro** | Spara dal finestrino (solo pistola e mitraglietta): tieni il destro, gira la telecamera verso il bersaglio e spara | |
| **Spazio** | Salta; salta la battuta di dialogo | Freno a mano / derapata |
| **C** | Accovacciati | Retromarcia |
| **V** | | Cambia telecamera |
| **H** | | Clacson |
| **F** | Sali in auto o in barca (anche se c'è qualcuno dentro) | Scendi |
| **E** | Attività (marcatori viola) | |
| **R** | | Cambia stazione radio |
| **Y** | Inizia la missione (dentro la colonna gialla) | |
| **L** | | Sull'Apetta: inizia o finisce le consegne di pasticciotti. Da fermo su auto e moto: corsa a tempo verso un altro paese |
| **Invio** / **Backspace** | Salta la battuta di dialogo | Salta la battuta di dialogo |
| **J** | Diario delle missioni | |
| **Tab** | Mappa grande (rotellina = zoom dove punti, trascina o frecce = sposta, **clic** = metti il segnaposto, clic sul segnaposto = toglilo, clic su una voce dell'elenco = vai alla più vicina, **C** = torna da Uccio) | |
| **F3** | Fotogrammi al secondo in alto a sinistra | Fotogrammi al secondo |

**Jet** (in volo la velocità e la quota sono in basso a destra)

| Tastiera | Pad | |
|---|---|---|
| **W** / **S** | **RT** / **LT** | Gas / freno (da fermo: indietro) |
| **A** / **D** | **Levetta sinistra** di lato | Vira (a terra: sterza) |
| **Freccia giù** / **su** | **Levetta sinistra** verso di te / avanti | Alza / abbassa il muso. Per decollare: gas a fondo e, passati i 200 km/h, freccia giù |
| **Freccia sinistra** / **destra** | | Rollio |
| **Spazio** o **clic sinistro** (tenuto) | **X** o **A** | Cannone: i colpi vanno dove sta il mirino, dritto davanti al muso. Funziona anche a terra |
| **F** | **Y** | A terra scendi, in volo ti lanci col paracadute |

**Gamepad** (nomi Xbox; i pad PlayStation sono riconosciuti da soli: A = croce, B = cerchio, X = quadrato, Y = triangolo, Back = Share, Start = Options). Tutto in `Scripts/Core/Comandi.cs`.

| Pulsante | A piedi | In auto / in barca |
|---|---|---|
| **Levetta sinistra** | Cammina | Sterzo |
| **Levetta destra** | Gira la telecamera | Gira la telecamera |
| **Levetta destra premuta** | | Cambia telecamera |
| **RT** | Spara (senza arma: pugno) | Gas |
| **LT** | Mira | Freno e retromarcia |
| **A** | Corri (tenuto) | Freno a mano |
| **B** | Accovacciati | Guarda indietro |
| **X** | Salta; salta la battuta di dialogo | Freno a mano |
| **Y** | Sali in auto o in barca | Scendi |
| **LB** | Cambia arma | |
| **Croce su** | Azione vicina: missione, attività | Lavoro: consegne con l'Apetta, corsa a tempo da fermo |
| **Croce destra** | | Cambia stazione radio |
| **Croce giù** | | Clacson |
| **Start** | Mappa grande (**LB** / **RB** zoom, **A** mette o toglie il segnaposto al centro, **croce giù** cambia voce dell'elenco, **croce destra** va alla più vicina) | Mappa grande |
| **Back** | Diario delle missioni | Diario delle missioni |

Nei menu (sala slot, bar e briscola, negozi, officina, bacheca, biglietteria del treno, diario): il pulsante scelto è giallo, **croce o levetta sinistra** spostano la scelta, **A** conferma, **B** torna indietro. Col pad la mira si aggancia al nemico più facilmente che col mouse.

## Struttura

```
Assets/Salento/
  Resources/Salento/world.json        ← la mappa: costa, paesi, strade, luoghi
  Resources/Salento/missions/*.json   ← le missioni
  Resources/Salento/towns/<id>.json   ← vie, edifici e costa reali da OpenStreetMap (tutti i paesi)
  Resources/Salento/aeroporto.json    ← la base aerea: pista, edifici, rete, cancelli, posti di guardia, jet (generato da Tools/aeroporto.py)
  Resources/Salento/rilievo.bytes     ← quote del terreno (generato da Tools/genera_rilievo.py)
  Resources/Salento/suolo.bytes       ← uso del suolo (generato da Tools/genera_suolo.py)
  Resources/Salento/negozi.json       ← i locali (generato da Tools/genera_negozi.py)
  Resources/Salento/veicoli.json      ← nomi dei veicoli e quanto spesso compaiono parcheggiati
  Resources/Salento/personaggi.json   ← protagonista, vestiti, personaggi delle missioni e folla
  Resources/Salento/facciate.json     ← texture delle facciate delle case comuni
  Resources/Salento/audio.json, frasi_salento.json ← suoni, radio e frasi dei passanti
  Resources/Salento/PsxPost.shader    ← l'effetto immagine in stile PS2
  Resources/Salento/Hud/              ← icone delle armi, carattere della HUD, logo e dipinti d'avvio (crediti in LEGGIMI.md)
  Resources/Salento/Props/            ← arredi e oggetti ripetuti in JSON leggero (alberi, vetrine, serrande, interno dell'officina)
  Resources/Salento/targhe.png, targhe.json ← disegni delle targhe (Tools/genera_targhe.py); targhe_veicoli.json dice dove vanno su ogni veicolo
  Resources/Salento/VeicoliLontani/   ← auto semplificate che si vedono oltre i 40 m (generate da Tools/veicoli_lontani.py)
  Resources/Salento/Pubblicita/       ← cartelloni (generati da Tools/genera_pubblicita.py)
  Resources/Salento/Landmarks/        ← modelli 3D dei monumenti (<id del luogo>.prefab)
  Resources/Salento/Veicoli/, Personaggi/, Persone/ ← veicoli (Modelli/veicoli.py) e personaggi CC0/MIT
  Scripts/Core/       personaggi, veicoli, barche, armi, polizia, IA, comandi, telecamera, stile PS2
  Scripts/World/      generatori: terra e mare, paesi, campagna, monumenti, arredi, traffico, pedoni, NavMesh
  Scripts/Missions/   gestore missioni, marcatori, HUD, minimappa, attività, radio, salvataggio
  Scripts/Geo/        lettura di world.json e proiezione delle coordinate
  Scripts/SalentoBootstrap.cs         avvio della scena "Salento" e punto di partenza
  Scripts/Editor/     menu "Salento" in Unity
Tools/
  semafori.py           mette i semafori agli incroci veri (da OpenStreetMap)
  viabilita.py          sensi unici, limiti, ZTL, svolte vietate, strisce e cartelli veri (rifà anche i semafori); --mappa disegna il paese
                        (le regole dei segnali minori, delle targhe e della vernice a terra sono in segnali_minori.py)
  segnali_strade.py     cartelli, vernice e delineatori delle strade fra i paesi (segnali_strade.json)
  rete_paesi.py         quale paese si raggiunge da ogni uscita e a quanti km veri: lo usano i cartelli di direzione
  guarda_segnali.py     disegna dall'alto la segnaletica di un punto qualsiasi, per controllarla
  genera_segnali.py     disegna i cartelli stradali, le scritte a terra, le lettere delle targhe e i cartelli d'inizio e fine paese
  validate_salento.py   controlla mappa e missioni
  scrivi_prefab.py      prefab di un monumento senza aprire Unity (sessioni cloud)
  fotocamera_foto.py    misure di un edificio dalle foto, senza errori di prospettiva
  pilota_moto.py        anteprima di chi guida sulle moto: sella, mani sulle manopole, piedi sulle pedane
  controlla_aerea.py    confronta modelli e chiese con le foto aeree della Regione
  preview_map.py        disegna lo schema Docs/Salento/mappa_anteprima.png (paesi e luoghi delle missioni)
  osm_download.py       scarica un'area da OpenStreetMap
  osm_to_salento.py     la converte per il gioco (+ case generate dove mancano)
  preview_town.py       disegna la pianta di un paese importato
  anteprima_missione.py distanze, tempi dei timer e mappa dei punti di una missione
  anteprima_modello.py  (con Blender) viste di un modello e confronto in scala con gli altri
  linea_sportelli.py    (con Blender) legge sul modello la linea degli sportelli e controlla come si aprono
  negozi_auto.py        nomi storpiati automatici per le attività vere di un paese (negozi_<paese>.json)
  genera_negozi.py      mette i locali al loro posto e prepara le insegne (tutti i negozi_*.json)
  genera_pubblicita.py  disegna i cartelloni da pubblicita.json
  costa_osm.py          costa della terraferma da OpenStreetMap (natural=coastline) per world.json
  genera_icone_mappa.py foglio delle icone delle mappe (da Tools/sorgenti/icone_mappa/)
  genera_minimappa.py   disegna la minimappa (coi colori della mappa grande, World/Carta.cs) e salva le curve di strade e ferrovia (strade.json); quelle già tracciate restano ferme
  strade_nuove.py       traccia le strade aggiunte in world.json, con incroci, bivi, ponti e passaggi a livello (lo usa genera_minimappa.py)
  bordi_veri.py         muretti e guard-rail veri lungo le strade fra i paesi, da OpenStreetMap e DBT Puglia (Tools/sorgenti/bordi_veri.json)
  bordi_strade.py       li riporta sulle strade del gioco e completa dove le mappe non dicono niente (dopo genera_minimappa.py)
  ferrovia.py           fa posto a binari e stazioni nei paesi importati, scali e tronchini compresi (dopo ogni reimportazione di un paese)
  proiezione.py         da coordinate vere a coordinate di gioco, la stessa formula di GeoProjection.cs
  genera_cartelli.py    cartelli delle superstrade e loro posizioni (cartelli.json): dopo genera_minimappa.py se cambiano le strade
  porti.py              riva vera e porti dei paesi di mare: scogli, spiagge, banchine, pontili, barche, fanali (dati in Tools/sorgenti/porti.json)
  terrapieni.py         città chiuse da mura, con fossato, ponti e porte (Gallipoli e Otranto vecchie; Tools/sorgenti/terrapieni.json): dopo porti.py, prima di genera_rilievo.py
  aeroporto.py          pianta della base aerea di Galatina dai dati veri (Tools/sorgenti/aeroporto): aeroporto.json e la sagoma del luogo
  avieri_divisa.py      divisa mimetica degli avieri, ridipinta su quella dei carabinieri
  genera_rilievo.py     quote vere del terreno (rilievo.bytes): rilanciarlo se cambiano costa, paesi, luoghi, strade o mura
  monumenti.py          la forma vera di ogni monumento (statua, busto, croce, caduti...) da OpenStreetMap; lo usa dettagli_citta.py
  natura_paesi.py       verde vero dentro un paese, albero per albero, con sentieri, scalinate e strade asfaltate (per ora Leuca): sempre per ultimo
  genera_suolo.py       uso del suolo vero (suolo.bytes: colture, incolti, pinete, macchia, spiagge, roccia) dal DBT della Regione Puglia
  modelli/spiaggia.py   ombrelloni, lettini, chioschi, cabine e tutto quello che c'è sulle spiagge, più la texture della sabbia (li posa World/Lidi.cs)
  bagnanti.py           la gente in costume delle spiagge, senza Blender: corpi MakeHuman (corpo_makehuman.py) sullo scheletro e sotto le teste dei passanti (fbx_corpo.py), pose da mare e figure leggere per chi è lontano
  altezze_dbt.py        sagome degli edifici e una prima altezza per isolato dal DBT Puglia (cache in Tools/dbt_cache)
  riempi_isolati.py     rimette le case vere che mancano (isolati del DBT rimasti vuoti, al bordo del paese o coperti da case inventate)
  altezze_ctr.py        altezza vera di ogni casa dalla Carta Tecnica Regionale 1:5.000, dividendo gli isolati dove cambia (estratti in Tools/ctr_cache)
  stacca_case.py        divide le case della mappa che entrano in parte sotto il modello di un luogo (per ora Piazza Salandra a Nardò): dopo altezze_ctr.py
  tavola_disegno.py     legge un disegno di veicolo: calibrazione delle viste, griglia (in pixel e in metri), contorni, linee seguite sul tratto, vetri, e confronto delle sagome col modello
  foto_veicolo.py       misura un veicolo da foto vere quando il disegno non c'è: da dove è stata scattata ogni foto, viste raddrizzate, larghezze, e quanto il modello ci combacia
  officina_viste.py     render di controllo di un veicolo dell'officina: viste con sole e ombre, viste dritte, un colore per pezzo, triangoli (con Blender)
  sagome_coincidenza.py    quanto un modello combacia col disegno (percentuale per vista e immagini rosso/blu)
  confronta_modelli.py  confronta un veicolo dell'officina con quello della serie (sagome, distanza delle superfici zona per zona, misure nello stesso punto, triangoli; con Blender)
  modelli/              script per Blender dei monumenti (FBX in Resources/Salento/Landmarks) e degli arredi (Resources/Salento/Props)
  icone_hud.py          prepara le icone delle armi della HUD dai disegni CC0
  genera_effetti.py     texture di fumo, fuoco, esplosione, lampo dello sparo, scintille e acqua delle fontane (Resources/Salento/Effetti)
  sagome_da_proiezioni.py  profili di una carrozzeria da un disegno in proiezione ortogonale (per Modelli/officina)
  genera_texture_suoli.py  strade, pavimenti, muretti a secco, tufo, pietra leccese, tetti e prato, con il rilievo
  genera_calendario_officina.py  disegna il calendario appeso nell'officina (texture props/off_calendario.png)
  veicoli_lontani.py    versione leggera di ogni veicolo, da rilanciare quando se ne rifà uno (Blender)
  genera_targhe.py      disegna le targhe italiane (tutte in un foglio) con i numeri del gioco
  posa_targhe.py        misura dove attaccarle su ogni veicolo, da rilanciare quando se ne rifà uno (Blender; "anteprima" fa le foto)
  video_calcio.py       taglia gli spezzoni di calcio per il televisore della sala (da Tools/sorgenti/video_calcio/tagli.json; serve ffmpeg)
Modelli/               file .blend, script dei veicoli (veicoli.py) e arredi CC0
Docs/Salento/          storia, missioni, modelli, stile, modding, workflow, roadmap
```


## Documentazione

| | |
|---|---|
| [STORIA.md](Docs/Salento/STORIA.md) | Trama, personaggi e capitoli |
| [MISSIONI.md](Docs/Salento/MISSIONI.md) | Come si scrive una missione in JSON |
| [MODELLI.md](Docs/Salento/MODELLI.md) | Monumenti, veicoli e personaggi 3D |
| [STILE.md](Docs/Salento/STILE.md) | Regole grafiche (stile PS2, misure vere, asset ammessi) |
| [MODDING.md](Docs/Salento/MODDING.md) | Licenze ammesse e come estendere il gioco coi JSON |
| [WORKFLOW_VELOCE.md](Docs/Salento/WORKFLOW_VELOCE.md) | Unity MCP, Git LFS e strumenti per lavorare più in fretta |
| [COPIONE_DOPPIAGGIO.md](Docs/Salento/COPIONE_DOPPIAGGIO.md) | Copione per il doppiaggio in dialetto |
| [ROADMAP.md](Docs/Salento/ROADMAP.md) | Cosa è fatto e cosa resta da fare |
| [DA_FARE.md](Docs/Salento/DA_FARE.md) | Lista da spuntare: cosa manca perché il gioco si giochi bene |
| [PROVE_CLOUD.md](Docs/Salento/PROVE_CLOUD.md) | Provare il gioco nel cloud di Unity, senza PC |

## Licenze e crediti

- Nato da [SanAndreasUnity](https://github.com/in0finite/SanAndreasUnity) © James King e contributori, licenza MIT (vedi `LICENSE`).
- Personaggi: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) (MIT; da lì viene anche la base dei visi della Pupa e delle statue del Monumento ai Caduti); fiamma dei carabinieri da "Fiamma dei carabinieri.svg" di Wikimedia Commons (pubblico dominio); la mimetica degli avieri è ridipinta sulla stessa base (`Tools/avieri_divisa.py`), animazioni [Quaternius Universal Animation Library 1 e 2](https://quaternius.com/) (CC0), folla di [Scitizia People](https://github.com/kayquer/scitizia-pessoas-64) (CC0). Corpi dei bagnanti: [MakeHuman / MPFB](https://www.makehumancommunity.org/) (`mpfb` e `makehuman_system_assets`, CC0), con le teste di Rocketbox; costumi nostri (`Tools/bagnanti.py`).
- Icone delle mappe: [Maki](https://github.com/mapbox/maki) (Mapbox) e [Temaki](https://github.com/rapideditor/temaki) (Rapid), CC0.
- Mappa: © contributori di [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL); sagome, uso del suolo e altezze degli edifici da DBT e Carta Tecnica Regionale, © Regione Puglia – SIT Puglia (la carta è CC BY 4.0); quote del terreno Copernicus DEM.
- Texture dei suoli (sabbia, incolto, sottobosco, roccia, scogliere, seminativo): [Poly Haven](https://polyhaven.com/textures), CC0 (coast_sand_01, grass_path_2, brown_mud_dry, rocks_ground_05, dry_ground_rocks, marble_cliff_06).
- Arredi urbani: [Poly Haven](https://polyhaven.com/models), CC0 (elenco in `Modelli/props_cc0/LEGGIMI.md`); da lì anche una parte degli arredi dell'officina (`Tools/modelli/officina.py`). I monumenti sono nostri (script Blender in `Modelli/`), e così i veicoli tranne quelli elencati qui sotto.
- Veicoli 400, 403, 406, 407, 410, 411, 413, 414, 415, 416, 418, 419, 420, 421, 422, 423, 424, 425, 427, 440, 445, 451, 455, 466, 478, 479, 492, 498, 516, 525, 529, 543, 544, 546, 547, 549, 550, 551, 566 e 588: modelli "Low poly model" di [Daniel Zhabotinsky](https://sketchfab.com/DanielZhabotinsky) su Sketchfab; Vespetta 462: "Old Scooter" di [Nadia Ribitis](https://sketchfab.com/ribitis) su Sketchfab. Moto e quad, sempre da Sketchfab: 461 "Red Motorcycle" di [dgeraci](https://sketchfab.com/dgeraci); 521 "Motorcycle" di [eriklys](https://sketchfab.com/eriklys); 463 "Honda Magna 750cc" di [Beep (62thman)](https://sketchfab.com/k_413775); 586 "moto guzzi v-twin" di [Alexios Apokaukos](https://sketchfab.com/Alexios_Apokaukos); 468 "Dt125" di [Emanuel Restrepo Velez (e-restrepo1114)](https://sketchfab.com/EmanuelRestrepoVelez); 522 "yamaha yzf-r3 2017" di [Emanuel Restrepo Velez (e-restrepo1114)](https://sketchfab.com/EmanuelRestrepoVelez); 581 "Cagiva v593" di [Yudha Mfr](https://sketchfab.com/yudhamfr); 448 "Vespa 50 Special scooter" di [AlessioPassera](https://sketchfab.com/AlessioPassera); 471 "ATV Model 001" di [fsyu2005](https://sketchfab.com/fsyu2005). Lampeggiante delle auto di servizio: "Lightbar Low Poly" di [Soldier73s](https://sketchfab.com/audypalma) su Sketchfab. Licenza [CC-BY 4.0](http://creativecommons.org/licenses/by/4.0/), modificati (elenco e link in `Modelli/veicoli_esterni/LEGGIMI.md`). Texture comuni della serie: "Low Poly Car material System" di Daniel Zhabotinsky (licenza Sketchfab Standard).
- Treno: basato su ["Simple Italian Train 3D model"](https://sketchfab.com/3d-models/simple-italian-train-3d-model-2ce6f009744b4807a25ef5f7b4e36b8b) di [pasticcia](https://sketchfab.com/pasticciona), licenza [CC-BY 4.0](http://creativecommons.org/licenses/by/4.0/), ridipinto e alleggerito (va citato nei crediti del gioco).
  README originale: [Docs/README_SanAndreasUnity.md](Docs/README_SanAndreasUnity.md).
- Sala slot (interno): slot, totem, banconi e cassa da [Sketchfab](https://sketchfab.com), licenza CC-BY 4.0: "Slot Machine" di deepakyhr, "Train Ticket Machine" di Nader.Kaseb, "Reception Desk" di Guilherme Sena, "Reception Desk" di mrhopps, "Cash register - Free low poly" di LagzDesign (link in `Tools/sorgenti/sala_slot_interno/LEGGIMI.md`); gli altri arredi da Poly Haven (CC0).
- Officina (interno): ponte sollevatore, banchi, gru per motori, portagomme, carrelli, sgabello, cric, pannello forato e fusti da [Sketchfab](https://sketchfab.com), licenza CC-BY 4.0 (autori e link in `Tools/sorgenti/officina_interno/LEGGIMI.md`).
- Filmati di calcio sul televisore della sala: spezzoni da partite di [VBS - Italia](https://www.youtube.com/channel/UCdvpwpJp6y7pqE9tgtiA7yw) e [FLASH SPORT](https://www.youtube.com/watch?v=JIzvyjBdyK0) su YouTube, licenza [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), tagliati, rimpiccioliti, senza audio, senza loghi né tabelloni (va citato nei crediti del gioco; dettagli in `Tools/sorgenti/video_calcio/tagli.json`).
- HUD: icone delle armi da "10 pixel weapons" di pixelmannen (OpenGameArt, CC0) e "Gray Fist" (Openclipart, CC0); carattere [Passion One](https://fonts.google.com/specimen/Passion+One) (SIL OFL 1.1). Dettagli in `Assets/Salento/Resources/Salento/Hud/LEGGIMI.md`.
- Dati dei paesi e delle attività: © OpenStreetMap contributors, licenza ODbL (va citato nei crediti del gioco).
- Quote del terreno: Copernicus DEM GLO-30, © DLR e.V. 2010-2014 e © Airbus Defence and Space GmbH 2014-2018, fornito nell'ambito di COPERNICUS dall'Unione Europea e dall'ESA (va citato nei crediti del gioco).
- Storia, personaggi e attività commerciali sono inventati. I luoghi pubblici sono reali.
