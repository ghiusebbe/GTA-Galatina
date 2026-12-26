# Com'è fatto il progetto

Pagina del [README](../../README.md), per chi ci mette le mani. Vai a: [cartelle](#cartelle-del-gioco) · [attrezzi](#attrezzi-in-tools) · [menu di Unity](#menu-salento-in-unity) · [controlli](#controlli)

## Cartelle del gioco

```
Assets/Salento/
  Resources/Salento/world.json        ← la mappa: costa, paesi, strade, luoghi
  Resources/Salento/missions/*.json   ← le missioni
  Resources/Salento/towns/<id>.json   ← vie, edifici e costa reali da OpenStreetMap (tutti i paesi)
  Resources/Salento/aeroporto.json    ← la base aerea: pista, edifici, rete, cancelli, posti di guardia, jet (generato da Tools/aeroporto.py)
  Resources/Salento/pista_guerra.json ← la vecchia pista dei bombardieri di San Pancrazio: stato di ogni lastra di cemento, erba e cespugli (generato da Tools/pista_guerra.py)
  Resources/Salento/gym.json          ← le stanze di prova della Gym: pezzi, scritte, misure ed esito atteso (generato da Tools/genera_gym.py); gym_paesino.json è la sua stanza 8, nel formato di towns/; gym_scene.json ha le missioni finte dei suoi totem
  Resources/Salento/rilievo.bytes     ← quote del terreno (generato da Tools/genera_rilievo.py)
  Resources/Salento/suolo.bytes       ← uso del suolo (generato da Tools/genera_suolo.py)
  Resources/Salento/negozi.json       ← i locali (generato da Tools/genera_negozi.py)
  Resources/Salento/veicoli.json      ← nomi dei veicoli e quanto spesso compaiono parcheggiati
  Resources/Salento/personaggi.json   ← protagonista, vestiti, personaggi delle missioni, folla e corporature
  Resources/Salento/andature.json     ← i modi di camminare: clip e velocità vere (generato da Tools/andature_100style.py; chi li usa è scritto in personaggi.json)
  Resources/Salento/gesti.json        ← i gesti: chi parla, chi ascolta, cenni, come si sta fermi e in posa (generato da Tools/gesti_rocketbox.py)
  Resources/Salento/facciate.json     ← texture delle facciate delle case comuni
  Resources/Salento/palazzi.json      ← i condomini: da che altezza una casa lo diventa, stili, colori di muri, balconi e tende
  Resources/Salento/Palazzo.shader    ← facciate con le finestre che si accendono di notte (condomini e Palazzo di Vetro)
  Resources/Salento/audio.json, frasi_salento.json ← suoni, radio e frasi dei passanti
  Resources/Salento/briscola.json     ← tavoli di briscola: dove stanno, chi ci gioca e quanto è bravo, che cosa dice e con che faccia (umori); posa_carte.json è la posa di chi sta seduto (Tools/posa_carte.py)
  Resources/Salento/patrunu.json      ← il gioco del patrunu: tavoli, compagni (quanto sono bravi, quanta sete hanno, quanto reggono), battute e facce (umori), dove ci si sveglia
  Resources/Salento/Carte/            ← il mazzo napoletano, le banconote e il quaderno in un foglio solo (Tools/genera_carte.py), carattere della penna
  Resources/Salento/slot.json         ← la slot: puntate, simboli, quanto pagano e quanto escono, ordine sui rulli (poi Tools/genera_slot.py rifà le figure)
  Resources/Salento/cavalli.json      ← la corsa dei cavalli: nomi, quote, colori delle casacche, puntate (le figure le fa Tools/corsa_cavalli.py)
  Resources/Salento/radio.json        ← le stazioni radio: nome, genere, logo (Hud/<logo>.png, se manca la ruota scrive il nome), cartella dei brani in Radio/, chi parla. Da 3 a 7: "spenta" la aggiunge il gioco
  Resources/Salento/telefono.json     ← il telefono: chi c'è in rubrica e da quando, prezzi, che cosa risponde, facce di chi chiama
  Resources/Salento/auto_commissione.json ← le auto che cerca Don Mimmo: fra che prezzi, in quanti paesi, premi (quanto vale ogni mezzo: "valore" in veicoli.json)
  Resources/Salento/cavallo_di_ritorno.json ← i padroni delle auto rubate: che cosa dicono, chi paga e chi no, chi si portano, quanto pagano, quante auto hanno il localizzatore, ore di quarantena
  Resources/Salento/tassista.json     ← il tassista abusivo: clienti (chi, a che ora, da dove, che cosa li spaventa, mancia, battute), posti di Lecce, tariffe, il tassista vero
  Resources/Salento/parcheggi.json    ← la guerra dei parcheggi: dove sono, chi li tiene e chi ci metti tu, prezzi, incassi, ogni quanto arrivano i guai, battute
  Resources/Salento/PsxPost.shader    ← l'effetto immagine in stile PS2
  Resources/Salento/Hud/              ← icone delle armi e dei tasti, figure della missione fallita e compiuta, caratteri, radar e quadranti della HUD, cornice dei menu, ruote delle armi e della radio, telefono con facce e sfondi, logo e dipinti d'avvio (crediti in LEGGIMI.md)
  Resources/Salento/Props/            ← arredi e oggetti ripetuti in JSON leggero (alberi, vetrine, serrande, interno dell'officina)
  Resources/Salento/targhe.png, targhe.json ← disegni delle targhe (Tools/genera_targhe.py); targhe_veicoli.json dice dove vanno su ogni veicolo
  Resources/Salento/VeicoliLontani/   ← auto semplificate che si vedono oltre i 40 m (generate da Tools/veicoli_lontani.py)
  Resources/Salento/Pubblicita/       ← cartelloni (generati da Tools/genera_pubblicita.py)
  Resources/Salento/Landmarks/        ← modelli 3D dei monumenti (<id del luogo>.prefab)
  Resources/Salento/Veicoli/, Personaggi/, Persone/ ← veicoli (Modelli/veicoli.py) e personaggi CC0/MIT
  Scripts/Core/       personaggi, veicoli, barche, armi, polizia, IA, comandi, telecamera, stile PS2, livello Cellulare (Cellulare.cs), comandi a tocco (Tocco.cs)
  Scripts/World/      generatori: terra e mare, paesi, campagna, monumenti, arredi, traffico, pedoni, NavMesh
  Scripts/Missions/   gestore missioni, marcatori, HUD, minimappa, attività, radio, salvataggio
  Scripts/Geo/        lettura di world.json e proiezione delle coordinate
  Scripts/SalentoBootstrap.cs         avvio della scena "Salento" e punto di partenza
  Scripts/Editor/     menu "Salento" in Unity
Modelli/               file .blend, script dei veicoli (veicoli.py) e arredi CC0
Docs/Salento/          storia, missioni, modelli, stile, modding, workflow, roadmap
```

## Attrezzi in `Tools/`

```
  semafori.py           mette i semafori agli incroci veri (da OpenStreetMap)
  fondi_aerea.py        asfalto o pietra nelle vie del centro, dal colore della foto aerea (sorgenti/fondi_aerea.json): prima di viabilita.py
  viabilita.py          sensi unici, limiti, ZTL, svolte vietate, strisce e cartelli veri (rifà anche i semafori); --mappa disegna il paese
  correggi_vie.py       sposta i punti di vie che OSM dà storti e che finirebbero contro un muro vero, coi loro cartelli (sorgenti/vie.json): dopo viabilita.py
                        (le regole dei segnali minori, delle targhe e della vernice a terra sono in segnali_minori.py)
  segnali_strade.py     cartelli, vernice e delineatori delle strade fra i paesi (segnali_strade.json)
  rete_paesi.py         quale paese si raggiunge da ogni uscita e a quanti km veri: lo usano i cartelli di direzione
  guarda_segnali.py     disegna dall'alto la segnaletica di un punto qualsiasi, per controllarla
  genera_segnali.py     disegna i cartelli stradali, le scritte a terra, le lettere delle targhe e i cartelli d'inizio e fine paese
  validate_salento.py   controlla mappa e missioni
  compila_csharp.py     compila il C# del gioco senza aprire Unity e dice gli errori, come la Console (sessioni cloud e GitHub); prima librerie_unity.sh
  librerie_unity.sh     scarica le librerie di Unity e un compilatore per compila_csharp.py (una volta per sessione cloud; niente licenza)
  scrivi_prefab.py      prefab di un monumento senza aprire Unity (sessioni cloud)
  fotocamera_foto.py    misure di un edificio dalle foto, senza errori di prospettiva
  pilota_moto.py        anteprima di chi guida sulle moto: sella, mani sulle manopole, piedi sulle pedane
  controlla_aerea.py    confronta modelli e chiese con le foto aeree della Regione
  preview_map.py        disegna lo schema Docs/Salento/mappa_anteprima.png (paesi e luoghi delle missioni)
  osm_download.py       scarica un'area da OpenStreetMap
  osm_to_salento.py     la converte per il gioco (+ case generate dove mancano)
  preview_town.py       disegna la pianta di un paese importato
  anteprima_missione.py distanze, tempi dei timer e mappa dei punti di una missione (porti agganciati alla riva come in gioco); avvisa se un punto cade dentro una casa o in mare
  tempi_strada.py       tempo in auto fra due punti per le strade del gioco, vie di paese comprese (lo usa anteprima_missione.py)
  anteprima_modello.py  (con Blender) viste di un modello (col fossato aperto, se il luogo ha `scavo`; con `arredi` anche alberi e muretti) e confronto in scala con gli altri
  linea_sportelli.py    (con Blender) legge sul modello la linea degli sportelli e controlla come si aprono
  negozi_auto.py        nomi storpiati automatici per le attività vere di un paese (negozi_<paese>.json)
  negozi_overture.py    bar, locali e negozi veri che OpenStreetMap non ha, da Overture Maps
  genera_negozi.py      mette i locali al loro posto e prepara le insegne (tutti i negozi_*.json)
  genera_pubblicita.py  disegna i cartelloni da pubblicita.json
  costa_osm.py          costa della terraferma da OpenStreetMap (natural=coastline) per world.json
  punte.py              punte di costa a misura vera attorno a un luogo fuori dai paesi, come le torri di Porto Cesareo (sorgenti/punte.json): dopo costa_osm.py e genera_suolo.py
  modelli_in_corso.sh   chi sta facendo quale modello 3D: guarda tutti i rami su GitHub e segnala i doppioni
  genera_icone_mappa.py foglio delle icone delle mappe (da Tools/sorgenti/icone_mappa/)
  genera_minimappa.py   disegna la minimappa (coi colori della mappa grande, World/Carta.cs) e salva le curve di strade e ferrovia (strade.json); quelle già tracciate restano ferme
  strade_nuove.py       traccia le strade aggiunte in world.json, con incroci, bivi, ponti e passaggi a livello (lo usa genera_minimappa.py)
  bordi_veri.py         muretti e guard-rail veri lungo le strade fra i paesi, da OpenStreetMap e DBT Puglia (Tools/sorgenti/bordi_veri.json)
  bordi_strade.py       li riporta sulle strade del gioco e completa dove le mappe non dicono niente (dopo genera_minimappa.py)
  ferrovia.py           fa posto a binari e stazioni nei paesi importati, scali e tronchini compresi (dopo ogni reimportazione di un paese)
  proiezione.py         da coordinate vere a coordinate di gioco, la stessa formula di GeoProjection.cs
  genera_cartelli.py    cartelli delle superstrade e loro posizioni (cartelli.json): dopo genera_minimappa.py se cambiano le strade
  porti.py              riva vera e porti dei paesi di mare: scogli, spiagge, banchine, pontili, barche, fanali (dati in Tools/sorgenti/porti.json)
  terrapieni.py         città chiuse da mura, con fossato, ponti e porte, e la strada sulle arcate di Gallipoli (Gallipoli e Otranto vecchie), e piazze e vie su più livelli (Tuglie, Via Roma e Piazza Umberto I a Casarano, attorno al castello di Ugento) e lungomari sopra il muro della riva (Santa Maria al Bagno, piazza Malta e lungomare Marconi a Gallipoli, Leuca, Otranto, San Foca, Torre San Giovanni), anche a più piani uno sopra l'altro (porto di Castro), le cave di Melpignano coi blocchi accatastati, e il canale di Torre San Giovanni coi suoi ponti, e i due viadotti della tangenziale di Otranto, e gli scogli bassi senza muro alla quota vera (Torre Colimena, "rivaVera"); Tools/sorgenti/terrapieni.json: dopo porti.py, prima di genera_rilievo.py
  aeroporto.py          pianta della base aerea di Galatina dai dati veri (Tools/sorgenti/aeroporto): aeroporto.json e la sagoma del luogo
  pista_guerra.py       la vecchia pista di San Pancrazio: con --foto legge le lastre dalle ortofoto (Tools/sorgenti/pista_guerra), senza argomenti scrive pista_guerra.json, le texture del cemento e la sagoma del luogo
  genera_gym.py         le stanze di prova (GYM.md): gym.json, gym_paesino.json, le texture a quadretti e la pianta per il radar
  anteprima_gym.py      le stesse stanze in 3D e le loro foto (Blender)
  avieri_divisa.py      divisa mimetica degli avieri, ridipinta su quella dei carabinieri
  sposa_vestito.py      vestito bianco della sposa di Tuglie, ridipinto su quello di una passante
  banda_personaggi.py   musicisti della banda (bandista_01..04.fbx), dai carabinieri senza fondina, radio e pistola
  casarano_vestiti.py   divisa della banda e del capobanda, e i gilet dei due calzolai di Casarano
  genera_rilievo.py     quote vere del terreno (rilievo.bytes): rilanciarlo se cambiano costa, paesi, luoghi, strade o mura
  quote_vie.py          quote vere di vie, case e muri di un paese dal DBT della Regione Puglia (Tools/dbt_cache/<paese>_quote.json, tutti i paesi; a Torre Colimena con --carta, solo le quote confermate dalla Carta Tecnica; con --riva anche scogli, spiagge e moli in <paese>_riva.json): se il file c'è, genera_rilievo.py lo usa
  monumenti.py          la forma vera di ogni monumento (statua, busto, croce, caduti...) da OpenStreetMap; lo usa dettagli_citta.py
  natura_paesi.py       verde vero dentro un paese, albero per albero, con spiagge, scoglio, sentieri e scalinate (Leuca, le sei marine e Melpignano): sempre per ultimo, dopo viabilita.py; dove i colori ingannano, zone a mano in Tools/sorgenti/natura_zone.json (--solo-zone)
  genera_suolo.py       uso del suolo vero (suolo.bytes: colture, incolti, pinete, macchia, spiagge, roccia) dal DBT della Regione Puglia; --solo-pinete rifà solo i boschi messi a mano (Porto Selvaggio)
  modelli/spiaggia.py   ombrelloni, lettini, chioschi, cabine e tutto quello che c'è sulle spiagge, più la texture della sabbia (li posa World/Lidi.cs)
  modelli/cava.py       la texture della parete di cava (Melpignano), senza Blender
  modelli/scolpire.py   statue e rilievi senza Blender: forme fuse, lisciate e sfoltite, con le ombre delle pieghe
  modelli/leuca_monumenti.py  colonna, portico, croci e colonna romana di Leuca, senza Blender
  modelli/leuca_papa.py  la statua di papa Benedetto XVI a Leuca, senza Blender
  modelli/lecce_mosaico.py  il mosaico della lupa in Piazza Sant'Oronzo, senza Blender
  modelli/leuca_faro.py  il faro di Leuca, senza Blender
  modelli/leuca_cascata.py  cascata e scalinate di Leuca, senza Blender: modello, acqua, livelli del terreno e piante (l'acqua la muove World/Cascata.cs)
  modelli/livelli.py    attrezzi per i paesi su più livelli, senza Blender: gradini, muri a filari, parapetti e facce fra un livello e l'altro; li usano casarano_scalinate.py e ugento_muri.py
  modelli/arbusti.py    oleandri, lentischi e palme nane leggeri per aiuole e giardini, senza Blender
  modelli/confine.py    cantiere eterno, recinzioni e cartelli del confine della mappa, senza Blender (li posa World/Confine.cs lungo la linea `confine` di world.json)
  fbx_modello.py        rifà forme e colori di un modello dentro il suo FBX, senza Blender: nomi e prefab restano gli stessi
  togli_pezzo_fbx.py    toglie o accorcia un pezzo dentro un FBX, senza Blender
  modelli/palazzi.py    facciate, insegne e pezzi dei condomini (balconi, tende, panni, condizionatori...), senza Blender: li monta World/OsmTownBuilder.Palazzi.cs
  andature_100style.py  i modi di camminare e di stare fermi dal dataset 100STYLE, senza Blender: li scarica, sceglie il giro migliore, li porta sul nostro scheletro e scrive clip e andature.json
  gesti_rocketbox.py    i gesti dei dialoghi e il modo di stare fermi dalle animazioni di Microsoft Rocketbox, senza Blender: sceglie il pezzo più calmo, scrive clip, gesti.json e gli stati di Personaggio.controller
  corporature.py        le corporature di passanti, scagnozzi e carabinieri, senza Blender: la differenza fra due corpi MakeHuman portata sui vestiti come forma dell'FBX (Corpo_*), con pancia e grosso tarati su misure di persone vere (VERE); si rilancia dopo aver rifatto un passante
  anziani.py            gli anziani (passanti, nonna Tetta, zia Filomena, za' Nunziata, donna Cesira, cummare Ndata, mesciu Chiccu), in Blender: la testa di un modello vecchio davvero (Sketchfab, voci "teste" di folla_salento.json) fusa col collo di un corpo Rocketbox, bocca che si apre coi denti, occhiali rifatti, corpo da anziano, scarpe basse, gonna più lunga; dopo genera_folla_rocketbox.py e prima di corporature.py
  anteprima_andature.py li fa vedere coi personaggi del gioco, con Blender: foglio di pose o video, col pavimento che scorre alla velocità vera
  bagnanti.py           la gente in costume delle spiagge, senza Blender: corpi MakeHuman (corpo_makehuman.py) sullo scheletro e sotto le teste dei passanti (fbx_corpo.py), pose da mare e figure leggere per chi è lontano
  altezze_dbt.py        sagome degli edifici e una prima altezza per isolato dal DBT Puglia (cache in Tools/dbt_cache)
  riempi_isolati.py     rimette le case vere che mancano (isolati del DBT rimasti vuoti, al bordo del paese o coperti da case inventate)
  altezze_ctr.py        altezza vera di ogni casa dalla Carta Tecnica Regionale 1:5.000, dividendo gli isolati dove cambia (estratti in Tools/ctr_cache); con --curve le curve di livello, per i pendii senza vie né case; con --mancanti solo le case rimaste senza misura
  stacca_case.py        divide le case della mappa che entrano in parte sotto il modello di un luogo (Piazza Salandra a Nardò, Piazza Duomo a Lecce, campanile di Otranto, Sogliano, Noha; con --strisce anche i capi delle case dietro gli spigoli di una facciata larga): dopo altezze_ctr.py
  altezze_foto.py       corregge l'altezza delle case dove la carta sbaglia, con le misure prese su una foto (Tools/sorgenti/altezze_foto.json): dopo altezze_ctr.py
  tavola_disegno.py     legge un disegno di veicolo: calibrazione delle viste, griglia (in pixel e in metri), contorni, linee seguite sul tratto, vetri, e confronto delle sagome col modello
  foto_veicolo.py       misura un veicolo da foto vere quando il disegno non c'è: da dove è stata scattata ogni foto, viste raddrizzate, larghezze, e quanto il modello ci combacia
  foto_simmetria.py     misura auto, furgoni, camion e trattori da 4-8 foto dello stesso mezzo, usando i pezzi uguali a destra e a sinistra
  officina_viste.py     render di controllo di un veicolo dell'officina: viste con sole e ombre, viste dritte, un colore per pezzo, triangoli (con Blender)
  sagome_coincidenza.py    quanto un modello combacia col disegno (percentuale per vista e immagini rosso/blu)
  confronta_modelli.py  confronta un veicolo dell'officina con quello della serie (sagome, distanza delle superfici zona per zona, misure nello stesso punto, triangoli; con Blender)
  modelli/              script per Blender dei monumenti (FBX in Resources/Salento/Landmarks) e degli arredi (Resources/Salento/Props)
  genera_carattere.py   disegna il carattere del gioco, Salento Tufo, dalle lettere del logo (SalentoTufo.ttf)
  terminale_salentobet.py  la macchina del terminale SalentoBet, in Blender: telaio, stampante, biglietto, simboli (Resources/Salento/Hud)
  genera_hud.py         cornici a tamburello del radar e dei menu, lettere in rilievo, quadranti, icone delle armi e dei tasti, figure della missione fallita e compiuta, ruote da 4 a 8 spicchi, archi dei colpi (Resources/Salento/Hud)
  genera_telefono.py    il telefono di Uccio e di Gino: corpo, icone, facce tonde, sfondi (Resources/Salento/Hud)
  genera_tocco.py       i pulsanti dei comandi a tocco: disco, anello, pomello della leva e un simbolo per pulsante (Resources/Salento/Hud/tocco.png)
  ritratti_telefono.py  (con Blender) fotografa il volto dei personaggi per il telefono
  pettorine.py          (con Blender) dipinge sui vestiti la pettorina dei parcheggiatori e la divisa del vigile
  stemmi_radio.py       i loghi delle stazioni radio, in smalto come gli stemmi delle marche (Resources/Salento/Hud)
  icone_armi.py         (con Blender) fotografa un modello d'arma per la sua icona
  genera_effetti.py     texture di fumo, fuoco, esplosione, lampo dello sparo, scintille e acqua delle fontane (Resources/Salento/Effetti)
  sagome_da_proiezioni.py  profili di una carrozzeria da un disegno in proiezione ortogonale (per Modelli/officina)
  genera_texture_suoli.py  strade, pavimenti, muretti a secco, tufo, pietra leccese, tetti e prato, con il rilievo
  genera_calendario_officina.py  disegna il calendario appeso nell'officina (texture props/off_calendario.png)
  veicoli_lontani.py    versione leggera di ogni veicolo, da rilanciare quando se ne rifà uno (Blender)
  stemmi.py             disegna gli stemmi delle marche senza IA: cromo, smalto e rilievo (Resources/Salento/Marche)
  stemma_stormo.py      stemma del 69° Stormo col dodo, per l'aeroporto (poi si rilancia Tools/modelli/aeroporto.py)
  insegne_galatina.py   le insegne dei negozi di Galatina, una funzione l'una (Blender)
  insegne_paesi.py      quelle dei locali più in vista degli altri paesi (Blender)
  insegne_blender.py    i pezzi con cui sono fatte: legno, marmo, pietra, maiolica, neon, cassonetto, lettere e figure (scritte da lettere.py)
  insegne_prove.py      le disegna quattro alla volta, le affianca in un foglio, cerca spigoli storti e misura il muro del negozio
  insegne_installa.py   le mette nel gioco, col loro .meta, e copia quelle delle catene in tutti i loro negozi
  insegne_elenco.py     quali negozi hanno l'insegna disegnata, quante sedi ha ogni catena e quali conviene fare adesso (Docs/Salento/INSEGNE.md, si rifà da solo)
  sorgenti/insegne/catene.json  i marchi con più sedi: stesso nome e stessa insegna dappertutto
  loghi_paesi.py        i loghi dei paesi fatti senza IA: lettere scolpite, bordo e contorno (Resources/Salento/Loghi)
  loghi_figure.py       i disegnini accanto al nome (torri, faro, lanterna, maschera...), in Tools/sorgenti/loghi (Blender)
  posa_stemmi.py        misura dove attaccare gli stemmi su ogni veicolo, da rilanciare quando se ne rifà uno (Blender)
  genera_carte.py       compone il foglio delle carte da briscola dalle scansioni in Tools/sorgenti/carte, con le banconote della Banca Impopolare Pugliese e il quaderno
  soggetti_banconote.py  fotografa i monumenti del gioco per le banconote (Blender), poi genera_carte.py li incide
  simboli_slot.py       i sei simboli della slot, modellati e fotografati (Blender), in Tools/sorgenti/slot
  genera_slot.py        tutte le figure della slot in un foglio: rulli, arco di luminarie, premi, cifre (legge slot.json)
  corsa_cavalli.py      la corsa dei cavalli: fotografa cavalli, fantini e ippodromo (Blender) e li monta in un foglio (Python)
  posa_carte.py         la posa di chi gioca a carte, presa dalla clip seduta (Resources/Salento/posa_carte.json)
  genera_targhe.py      disegna le targhe italiane (tutte in un foglio) con i numeri del gioco
  posa_targhe.py        misura dove attaccarle su ogni veicolo, da rilanciare quando se ne rifà uno (Blender; "anteprima" fa le foto)
  video_calcio.py       taglia gli spezzoni di calcio per il televisore della sala (da Tools/sorgenti/video_calcio/tagli.json; serve ffmpeg)
  anteprime_readme.py   le immagini del README, coi modelli di adesso (comandi in Docs/Salento/anteprime/LEGGIMI.md)
```

## Menu Salento in Unity

| Voce del menu **Salento** | Cosa fa |
|---|---|
| **2. Anteprima mappa nell'editor** / **3. Rimuovi anteprima** | Guarda la mappa senza giocare |
| **4. Crea eseguibile Windows** | Build del gioco. Si può fare anche senza Unity, dal sito: [PROVE_CLOUD.md](PROVE_CLOUD.md) |
| **5. Crea pacchetto Android di prova** | Il gioco per telefono, in `Build/Android/SalentoStories.apk`; quanto pesa e che cosa pesa in `Logs/pacchetto_android.txt`. Serve il modulo Android di Unity; senza PC si fa dal sito: [PROVE_CLOUD.md](PROVE_CLOUD.md) |
| **Prova il livello Cellulare sul PC** | Dal prossimo Play il gioco gira come sul telefono (480 righe, nebbia più vicina, ombre corte) e coi [comandi a tocco](COMANDI.md#sul-telefono-a-tocco) sullo schermo, dove il dito è il mouse: per vedere com'è senza telefono. Tastiera e pad continuano a funzionare. Si spegne dalla stessa voce |
| **Gym: prova le stanze** | Preme Play dentro le stanze di prova ([GYM.md](GYM.md)). Il Play normale parte sempre nel Salento |
| **Controllo missioni (circa 4 min)** | Avvia una per una tutte le missioni e segnala quelle che non partono, falliscono da sole o danno errori |
| **Foto dei luoghi delle missioni (in Play)** | Fogli 4×4 con le foto di tutti i posti usati dalle missioni |
| **Controllo partita (30 s)** | Avvia il Play, chiama i Carabinieri e dopo 30 s scrive OK o FALLITO (errori in console, RAM oltre 5,5 GB, nessuna volante arrivata) |
| **Giro di misura (circa 1 min)** | Porta Uccio nel centro di Lecce, a Galatina, in campagna e al porto di Gallipoli, misura i fotogrammi al secondo in ognuno e li scrive in `Logs/misure_fps.txt`: per confrontare prima e dopo un cambiamento |
| **Verifica sistemi (Self-Test)** | Controlla che i sistemi di gioco siano a posto |
| **Test → Prova prima missione e armi** | Prova veloce della missione 1 |
| **Crea prefab dei monumenti dai modelli** / **Crea animazioni personaggi** | Rigenera prefab e animazioni dopo aver cambiato i modelli |
| **Azzera salvataggio** | Ricomincia da capo |

Le prove automatiche (sistemi, jet e cannone) sono in *Window > General > Test Runner*, scheda *EditMode*; girano anche nel cloud di Unity, senza PC: [PROVE_CLOUD.md](PROVE_CLOUD.md).

## Controlli

```bash
python3 Tools/validate_salento.py        # mappa, missioni, veicoli e personaggi: deve finire con "0 errori"
python3 Tools/controlla_dialetto.py -a   # dialetto delle battute
bash Tools/librerie_unity.sh && python3 Tools/compila_csharp.py   # il C# si compila? Dove Unity non c'è (la prima volta scarica le librerie: qualche minuto)
```

Girano da soli su GitHub a ogni pull request e a ogni push su `main` (`.github/workflows/controlli.yml`; si lanciano anche a mano dalla scheda *Actions*).
Il controllo del C# dice solo se il codice si compila: non apre Unity e non prova il gioco. Per costruire il gioco senza PC ci sono il cloud di Unity
e, per il pacchetto Android, GitHub stesso (`.github/workflows/pacchetto_android.yml`, a mano): tutti e due in [PROVE_CLOUD.md](PROVE_CLOUD.md).
Su GitHub serve la licenza gratuita di Unity salvata fra i segreti del repository, e il file della licenza nasce solo su un computer con Unity Hub.
