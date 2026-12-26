---
name: salento-mondo
description: Lavorare sulla mappa e sui luoghi di Salento Stories — world.json (paesi, strade, luoghi/POI), import da OpenStreetMap, posizione e orientamento dei luoghi, level design di piazze e quartieri. Usala quando l'utente chiede di aggiungere o spostare un luogo, un paese o una strada, di importare un paese da OSM, o di sistemare come è fatta una zona.
---

# Mappa, paesi e luoghi

Il mondo è generato da dati: `Assets/Salento/Resources/Salento/world.json` (costa, paesi, strade, luoghi) e
`Resources/Salento/towns/<paese>.json` (vie, piazze, edifici veri da OSM). Codice: `Scripts/World/SalentoWorld.cs`,
`OsmTownBuilder.cs`, `TownGenerator.cs`, `LandmarkBuilder.cs`.

## Coordinate (la cosa che si sbaglia più spesso)

- `world.json` → `origin` è il centro di Galatina. Tra un paese e l'altro la mappa è in scala ridotta (`mapScale` 0.35);
  **dentro un paese la scala è 1:1** (metri veri), relativa al centro del paese.
  Attorno a Galatina la mappa è anche stirata (`mapPush`, `mapPushRadius`): per passare da lat/lon a coordinate di gioco
  usa sempre `Tools/proiezione.py` (o `GeoProjection.ToWorld`), mai una moltiplicazione per `mapScale`. Se cambi uno dei
  tre numeri rilancia, in ordine: `costa_osm.py`, `genera_suolo.py`, `punte.py`, `genera_minimappa.py --solo-strade`,
  `genera_rilievo.py`, `genera_minimappa.py`, `genera_cartelli.py`.
- Posizione di un luogo con `town`: centro del paese + metri reali da (lat, lon) + `offset` (`x` = est, `y` = nord).
  Formula identica a `GeoProjection.RealMetersBetween`: x = Δlon · 111320 · cos(lat origine), y = Δlat · 110574.
- `heading` ruota il luogo: la facciata guarda a **0 = sud, 90 = ovest, 180 = nord, 270 = est**.
- **Case della mappa dentro un modello** (un loggiato murato, una vetrata coperta): il gioco toglie una casa solo se il suo centro
  cade nella `clearArea`, quindi un isolato grande resta intero. Allarga la `clearArea` fino al retro dei volumi del modello (30 cm
  meno della loro profondità) e lancia `python3 Tools/stacca_case.py <id luogo>`: divide le case lungo quella linea (anche i pezzi a L). Una facciata più larga della sua navata copre il capo delle case accanto, e il loro cornicione ne buca lo spigolo: `--strisce` toglie anche quei pezzetti. Accorciare
  solo le sagome non basta: nel vuoto il gioco rimette case generate. Se il punto del luogo cade in un cortile (castello di Castro) il gioco non toglie
  niente: la `clearArea` ci vuole sempre, con la pianta intera del modello (senza, `riempi_isolati.py` lo prende per un vuoto: è successo alla Cappella di San Paolo). Dopo `stacca_case.py` rilancia `altezze_ctr.py` e `terrapieni.py` del paese.
- `lastricato`: contorno (come `clearArea`) del piazzale di pietra o cemento che sta **nel modello** di un luogo fuori dai paesi: lì le auto non alzano
  polvere. Le piazze e i parcheggi di OSM (`areas` dei paesi) il gioco li conosce già.
- `clearRadius`: raggio (m) in cui il gioco non mette case generate. Va > 0 se il luogo non ha una sagoma OSM sotto
  e lì ci sarebbero edifici procedurali.
- Se un luogo ha un modello (`Landmarks/<id>.prefab`), il gioco toglie la sagoma OSM **che contiene il punto del luogo**:
  per un monumento vero, il punto deve cadere dentro l'edificio, vicino alla facciata.

## Rilievo (quote del terreno)

La mappa non è piatta: `Resources/Salento/rilievo.bytes` ha le quote vere (Copernicus DEM 30 m) nelle coordinate di gioco,
a celle di 25 m. Lo genera `python3 Tools/genera_rilievo.py` (numpy + pillow; tessere in `Tools/dem_cache/`, non in git) e
va **rilanciato** quando cambiano costa, paesi (posizione o raggio), luoghi con modello o monumento, porti o `strade.json`:
il rilievo spiana il terreno sotto i modelli, lungo le strade fra i paesi e attorno ai porti. A riva scende a quota 0 su spiagge, porti e coste basse; dove la
costa vera è di roccia e a picco resta alta fino all'orlo (`scogliere()`, massimo 26 m) e la parete la costruisce `Riva.cs`.
Accanto alle strade fra i paesi il terreno sta alla quota della strada, anche in riva: dove una spiaggia è a meno di 32 m dall'asfalto è la strada
a scendere a 1,2 m e a risalire (`RIDOSSO`, `QUOTA_MARINA`: succede a Tricase Porto), e lo script lo stampa ("scende alla spiaggia in ...").
Le spiagge le stende `Spiagge.cs` sopra il terreno e sotto l'acqua: chi posa qualcosa vicino alla riva chiede `Spiagge.Leggi` (quota della
sabbia, metri dall'acqua) o `SalentoWorld.SullaSabbia`. Lidi e ombrelloni li mette `Lidi.cs`; per un posto da lasciare libero basta un `clearRadius`.
Il satellite liscia i gradini delle colline (un punto ogni 30 m) e sta 2-4 m troppo alto: i paesi in `MISURATI` (`genera_rilievo.py`: tutti; un paese nuovo va aggiunto dopo
`altezze_ctr.py`) passano invece per le quote al piede delle case della Carta Tecnica (`Tools/ctr_cache/<paese>.json`, `piedi`). Fra i `piedi` ci sono anche i fondi dei fossati: un castello
col fossato deve avere il suo `scavo`, altrimenti finisce alla quota del fondo. Se cambi il terreno di un paese, le sue case comuni cambiano colore e porte (un sorteggio solo per paese). La stessa carta (`gronde`) dà le altezze vere dei tetti: usala per controllare un modello.
Dentro i paesi le pendenze sono quelle vere (1:1); fra i paesi le quote sono vere ma le distanze accorciate, quindi le
salite sono più ripide del vero. Un modello su un pendio ripido vuole `"spianata": { "quota": m, "piano": raggio, "raccordo": raggio }` nel luogo
(vedi `punta_palascia`): decide lui la quota e la rampa, altrimenti a monte del modello nasce una parete; anche la strada che ci passa entro `piano` si mette a quella quota. Un edificio **a cavallo dell'orlo di una collina** fuori dai paesi (`taviano_castelforte`) vuole il pendio vero, non uno spiazzo: `"spianata": {"vero": raggio, "raccordo": raggio}` con
`"terrenoVero": true`, e le quote misurate in `Tools/sorgenti/<id>/quote.json` (`punti`: est, nord dal luogo, quota sul mare, peso). Le celle sono di 25 m: resta circa mezzo metro di scarto, quindi i muri
scendono sotto terra. Spostare l'`offset` di qualche metro può dimezzare lo scarto. Poi `terreno_modello.py <id>`. In riva al mare controlla che tutta
la pianta stia su celle con i quattro nodi sopra zero: `Rilievo.Spiana` non alza i nodi di mare e il modello resterebbe per aria. Controlla l'anteprima `Docs/Salento/rilievo_anteprima.png` e le quote stampate per paese.
In `world.json` e nei paesi le coordinate restano in pianta: la quota la mette il gioco (`Scripts/World/Rilievo.cs`).

## Mare, porti e città murate

- **Dimensione di un paese**: `radius` più, se serve, `"lobi": [x, y, raggio, ...]` in `world.json` (altri cerchi, in metri dal
  centro). Usali quando il cerchio taglia un'isola o un molo e attorno c'è solo mare (Gallipoli vecchia, molo di Castro). Nei
  programmi la distanza dal bordo si chiede a `Tools/zona.py` (`fuori`, `norma`, `mezzo`), in C# a `Zona` e a
  `OsmTownData.Fuori`: mai un confronto diretto con `radius`. Un lobo conta come centro storico, tranne con
  `"lobiModerni": true` (il quartiere della stazione di Tuglie e Salice, la cava di Melpignano). Un lobo aggiunto dopo l'importazione:
  `terrapieni.py`, `natura_paesi.py`, di nuovo `terrapieni.py`, `genera_rilievo.py`, `genera_minimappa.py --paesi <paese>`.
- **Paesi vicini in una zona sola** (Santa Maria al Bagno e Santa Caterina): `"frazioni"` in `world.json`, ognuna con id, nome, punto e
  raggio; nome a schermo, cartelli d'ingresso e nomi sulla mappa vengono dalla frazione. `"moderno": true` = niente centro storico
  (marine del Novecento). `"esce"` in una strada dice da quali vie uscire da un paese (`"pezzo di nome|altro pezzo"`), se da sola sbaglia.
- **Riva e porti**: `python3 Tools/porti.py [paese]` scrive in `towns/<paese>.json` maschera terra/mare, tipo di ogni tratto di
  costa, suoli, pontili, barche, fanali. Quello che OSM non dice sta in `Tools/sorgenti/porti.json` (vedi `_note`). `--mappa
  <cartella>` disegna il risultato. Il file del paese non si tocca a mano. Per cambiare solo il tipo di un tratto di riva (`riva` in `porti.json`) basta `porti.py <paese> --solo-riva`: non vuole `osm_cache`, va anche in cloud. Palafitte e pontili che OSM dà come terra: `stacca` taglia la costa,
  `vuoti` toglie gli ormeggi, `ormeggiate` mette barche precise,
  `bacini` scava l'acqua chiusa in mezzo alla terra (dentro il molo di Leuca), `piazzali` fa di cemento un molo intero (poi `natura_paesi.py`). Un luogo su palafitte ha il punto sulla banchina: in mare il gioco lo sposta a terra.
- **Mura a picco** (due quote sullo stesso bordo): `Tools/sorgenti/terrapieni.json` e `python3 Tools/terrapieni.py [paese]`, dopo
  `porti.py` e **prima** di `genera_rilievo.py`, che scrive le quote del pianoro in coda a `rilievo.bytes`. Alle `porte` del giro le due
  quote coincidono e le strade passano; altrove le vie vengono tagliate.
  Attorno a un paese a un giro solo si aggiungono strade rialzate (`aggiunti`, genere `strada`: il ponte di Gallipoli): si dà l'asse con le
  quote e lo script cerca quelle dei nodi; le `porte` devono avere uno scarto sotto 0,05 m. Lo stesso script toglie barche, posti auto e
  marciapiedi finiti sui muri nuovi. Anche un lungomare si può aggiungere così (`aggiunti`, genere `lungomare`, `"misurato": true`: piazza
  Malta a Gallipoli): lì il gioco non inventa case. `coperti` = lati contro il muro più alto di un altro pezzo; `rialzi` = quote della parte
  bassa messe a mano sui nodi da 25 m, di solito la mediana dei punti misurati lì attorno.
  Un paese può avere un solo `giro` (Gallipoli) o più `strati` (Otranto): `pianoro`, `fossato`, `basamento` (castello), `torre`,
  `ponte` e `passerella` (senza parapetto), in ordine di precedenza: dove si sovrappongono vale il primo, quindi ponti e castello
  prima di città e fossato. `cava` (Melpignano) = scavo con le pareti tagliate dritte nella pietra, senza parapetto: fondo da `quote` e dalle curve,
  `porte` lungo i lati da cui si esce in piano (**almeno uno**, se no chi cade non risale), `recinti` = muri di cinta sull'orlo dove passa una strada,
  `cataste` = blocchi di pietra accatastati, `vieCorrette` = una via disegnata spostata, o tagliata al vecchio bordo di un paese allargato con un lobo.
  `canale` (Torre San Giovanni) = scavo col fondo sotto il mare (che è a -0,6: con fondo -1,5 ci si cammina), un solo giro dal mare alla fine, coi `ponte`
  sopra **prima** nell'elenco (diventano ponti piatti col muretto). `scalette` = aperture da cui si scende lungo la sponda (**almeno due**, se no chi cade
  non risale), `varchi` = sponde di scoglio senza muretto, `coperti` = il lato aperto sul mare, `foce` = i due punti dove si apre la costa. Il fondo va fatto di
  `roccia` in `natura_zone.json` solo dove è scoperto: la natura è una pianta sola, sotto i ponti metterebbe sassi sul piano del ponte. I ponti su un
  lungomare toccano il `filo` coi loro capi, e lì il `filo` ha un `passi`.
  I muri nascono da soli dove due strati si toccano; `porte` = nessun muro, `varchi` = muro senza parapetto,
  `archi` = porte a volta. Si può rilanciare quante volte si vuole: non deve cambiare niente. Nessuna riga "ATTENZIONE".
- **Piazza su più livelli** nell'entroterra (Tuglie): stesso file, voce con `assi` (misure lungo la facciata: x a destra, d verso la piazza),
  `strati` a quota fissa (`quota`) o in salita (`piano`: tre punti con la quota) e `nodi` (quote della griglia attorno, che fanno combaciare
  il resto del terreno). Qui i muri **non** nascono da soli: li fa un modello (`Modelli/tuglie_terrazza.py`), scale comprese. `giunti` = linee dove si passa
  a piedi o in auto: lo scalino stampato deve restare sotto i 15 cm. Se è alto solo in mezzo, il terreno lì piega (lati e diagonali della griglia da 25 m): spezza il triangolo in quel punto. `muriVia`, `vieVia`, `vie` aggiustano muri e strade di OSM; `vernici` =
  colore vero delle case che si riconoscono; `posti` = parcheggi disegnati sulle chianche, senza asfalto. Un pendio liscio al posto di un
  muro si nota subito: **prima di dire che le quote sono giuste, guarda nelle foto se ci sono muri e scale**.
- **Pendii senza vie né case** (Leuca): le quote di vie e case non dicono niente di quello che c'è in mezzo, e il terreno lì è inventato anche di 20 m. `python3
  Tools/altezze_ctr.py --curve <paese>` scrive le curve di livello (`ctr_cache/<paese>_curve.json`) e `"curve": true` nella voce del paese le fa usare a
  `genera_rilievo.py` e a `livelli()`; vicino alle vie misurate comanda la via. Servono anche da controprova: sono una misura diversa dal DBT.
  `quoteSbagliate` = giri dentro cui le quote del DBT non si usano (al faro di Leuca dicono 15-45 m, è a 57); `quotePiu` = [x, y, quota] a mano;
  `curveDalleVie` = da quanti metri dalle vie valgono le curve (22 se manca; di più se una via accanto a un pendio si storce: confronta le pendenze prima e dopo);
  `curveSbagliate` = giri dentro cui non contano le curve (una parete a picco accanto a una via: la griglia da 25 m tirerebbe giù la via);
  `stratiAMano` = strati da aggiungere a quelli che scrive lo script di un modello. Un luogo in piano su un pendio: `"spianata": {"quota": m, "giro":
  "x,y;x,y;..."}` (metri dal luogo) mette in piano solo i nodi lì dentro; dove la terra scende dietro il modello, i suoi muri vanno allungati sotto lo zero.
- **Quote dell'entroterra**: tutti i paesi hanno `_quote.json`; in `terrapieni.json` le voci senza strati (da `corsano` in giù) dicono
  solo `curve` e che cosa scartare. Il DBT dà la quota di quello che si vede dall'alto: ponti, sottopassi e, nei vicoli, i tetti (sotto la Cattedrale di
  Nardò disegnava una collina di 10 metri). Prima di credere a un rilievo o a una buca nuova confronta **tre fonti**: DBT, piedi delle case
  (`ctr_cache/<paese>.json`, a Lecce qualcuna sbaglia di 6 m) e satellite, guardando quanto il gruppo sporge dalle vie attorno, non la quota assoluta.
  A Torre Colimena anche i `piedi` ingannano: il DBT mescola due rilievi che si incrociano (fino a 2 m), e i piedi delle case seguono quello storto.
  Lì il file si fa con `quote_vie.py --carta <paese>`: tiene solo le quote confermate dalle linee e dai punti a terra della Carta Tecnica. Se due fonti
  litigano, gli arbitri sono la riva (sta in piano) e il satellite **in aperta campagna**: in mezzo alle case legge i tetti e dà ragione a chi sbaglia.
  Dentro un paese i binari li liscia `quote_binari()`. In `genera_rilievo.py`: `SCARPATE` = dove si ferma, in metri dal
  bordo del paese (negativi = dentro), la spianata delle strade fra i paesi (di solito fuori, se no storta le ultime vie); `RIVA_MISURATA` = paesi con
  misure e curve fino agli scogli (Castro, Leuca), dove l'orlo della costa è il terreno misurato e non il satellite.
- **Lungomare di una marina** (Santa Maria al Bagno): stesso file, voce con `lungomare`. Prima `python3 Tools/quote_vie.py <paese>` e
  `quote_vie.py --riva <paese>` (quote di vie e di scogli). `filo` = la linea del muro, con la **terra a sinistra** (di solito il `city_wall` di OSM);
  `dietro` = la chiusura nell'entroterra, ad almeno 70 m dal muro; `varchi` = imboccature delle rampe; `scale` = [x, y, larghezza] in mezzo a un lato
  del filo, almeno mezzo metro lontano dai vertici e **mai davanti a una casa o a un chiosco**; `rampe` con le quote: capo e fine devono dare quelle stampate da `genera_rilievo.py`
  (se no scrive ATTENZIONE). Qui il muro nasce da solo e il suolo resta quello del paese. Le scalinate vere si trovano fra i `sentieri` di genere `gradini`.
  Dopo `natura_paesi.py`, che rimette quelle di OSM, rilancia `terrapieni.py`.
- **Porto o pendio a più piani** (Castro): come il lungomare, con `"misurato": true`. `lungomare` è l'elenco dei piani, dal più alto al più
  basso: vale il primo che contiene il punto, e dove due piani si toccano nasce il muro. Il terzo numero dei punti di `filo` è la quota misurata
  della cima del muro (DBT, strato 15). Le quote dei nodi le trova `livelli()` da `_quote.json` e `_riva.json`; `quote` ne aggiunge a mano
  dove mancano, `oltre` toglie case a cavallo del bordo. Nelle `rampe`: `"gradini": true` = scalinata, `senza` = lato senza parapetto
  (-1 sinistra, 1 destra, 2 tutti e due). Le quote dei capi vanno messe uguali a quelle stampate da `genera_rilievo.py`.
  `passi` = lati del filo senza muro, dove una strada scende al piano di sotto: lì le due quote coincidono; `parapetti`: true se le cime
  misurate sono quelle dei muretti e non della strada; `muriBassi` = altezza che prendono i muri
  di OSM troppo alti rimasti lì attorno.
  Se nello stesso paese c'è già una piazza fatta da un modello con i suoi `nodi` (la cascata di Leuca), le due parti convivono nella stessa
  voce: quei nodi restano fermi e il resto si appoggia; `rifai` = cerchi [x, y, raggio] dove ricalcolare anche il terreno normale.
  `misureFino` = fin dove valgono le misure, in metri dal bordo del paese (di solito -5): sopra lo zero anche fuori, con `rifai` sul posto
  (San Foca: la litoranea appena fuori calava verso il mare accorciato).
  Dopo, guarda il verde: la roccia della foto finisce spesso sulla passeggiata e il lastricato fra gli scogli. Si corregge in `natura_zone.json`
  col filo come confine, poi `natura_paesi.py <paese> --solo-zone` **prima** di `terrapieni.py <paese>`.
  Un luogo con modello lì in mezzo vuole `"terrenoVero": true` in `world.json`: se no il gioco spiana il terreno attorno al modello e si porta giù i piani sopra.
- **Lungomare senza muro, coi soli scogli** (Torre Colimena): niente `filo`, basta `"rivaVera": 6` nella voce del paese. La griglia da 25 m porta la terra a zero
  anche a 30-40 m dall'acqua, e una strada che corre lì vicino scende con lei: così i nodi a più di 6 m dalla costa di `scoglio` restano alla quota misurata
  (spiagge, banchine e 25 m attorno no); la roccia più alta la fa `Riva.cs`. Prima di scegliere fra `filo` e `rivaVera` guarda i muri del DBT (strato 15) e la foto aerea.
- **Paese alto a picco sul mare** (Castro): la mappa accorciata gli porta il mare addosso e lo abbassa. Si mette in `LARGHI`
  (`Tools/proiezione.py`): la costa si piega attorno alla forma vera del paese, lobi compresi, quindi i lobi devono coprire tutta la terra
  fra paese e mare. Poi `RIPIDI` in `genera_rilievo.py` (pendenza vera, non addolcita) e `"declivio"` nei luoghi accanto (quanto l'approdo
  tira giù il terreno attorno; 0 = niente). Dopo: `costa_osm.py --paese <paese>` (solo la costa lì vicino), import del paese da capo,
  `genera_suolo.py`, `genera_rilievo.py`. Controlla dove finiscono i luoghi fuori paese lì attorno e gli `offset` delle missioni.
- **Città murata e lungomare insieme** (Otranto): la stessa voce ha `strati` e `lungomare`, e `livelli()` li risolve in una volta sola.
  `scartaSotto` e `scartaSopra` = [punto a, punto b, distanza, quota]: lungo quel tratto di mura non contano le misure più basse (l'acqua) o più alte
  (il camminamento, le torri); un quinto numero 1 = solo quelle fuori dalle mura. `vieScostate: true` = le strade disegnate a filo del muro si
  spostano dentro.
- **Viadotto dentro un paese** (la tangenziale di Otranto): `viadotti` nella voce del paese: `asse` [x, y, quota] del piano da una testata all'altra,
  `largo` da bordo a bordo, `rilevati` = gli accessi, dove è il terreno a mettersi alla quota della strada. Il piano è uno strato di genere `viadotto`,
  sotto resta il terreno; cemento, guard-rail e piloni li fa `Viadotti.Impalcato`. Le testate stanno ad almeno 50 m da quello che passa sotto, se no la
  griglia da 25 m lo tira su. Le vie che ci passano sotto `terrapieni.py` le taglia ai fianchi e mette il pezzo di mezzo in `sottovie`; case lì sotto: `edificiVia`.
- **Un modello in mezzo a quote misurate** vuole un `basamento` suo in `terrapieni.json`, prima dello strato della città e mezzo metro dentro i suoi muri
  (Cattedrale e San Pietro a Otranto): se no `Rilievo.Spiana` porta alla quota del luogo tutto il terreno fino a 36 m dal modello, e in
  `rilievo.bytes` non si vede. Il modello non deve avere una piazza piatta sua, e i muri scendono fino alla via più bassa.
  Con `"misurato": true`, `attorno` (metri, a Castro 90) usa anche le misure fino a quella distanza dai muri degli strati: serve se il terreno lì fuori peggiora.
  Un modello piccolo su un pendio (Torre Capanne) vuole invece `"terrenoVero": true`: né il gioco né `genera_rilievo.py` gli spianano il cerchio attorno,
  e la sua base deve seguire la pendenza.
  Lo stesso per un modello grande su un terreno in discesa (Molo di Adriano a San Cataldo): `python3 Tools/terreno_modello.py <id>` salva le quote del gioco in
  `Tools/sorgenti/<id>/terreno.json`; la ricetta ci stende pavimenti e gradini, l'anteprima `--scatto` ci disegna il prato (dentro Otranto e Gallipoli vecchia legge le quote della città murata). Dopo `genera_rilievo.py`: `--controlla`.
  Vale anche fuori dai paesi (`portoselvaggio`): `--largo 6` prende 150 metri per parte, e con `terrenoVero` il rilievo lì non cambia.
- **Punta di costa fuori dai paesi** (le torri di Porto Cesareo): accorciata e semplificata diventerebbe uno spuntone largo pochi metri. La riva vera a misura reale sta in
  `Tools/sorgenti/punte.json` e la mette `python3 Tools/punte.py` (costa e suoli); va rilanciato dopo `costa_osm.py` e dopo `genera_suolo.py`, che la cancellano, e prima di `genera_rilievo.py`.
  Dove la costa è alta, `parete` dà l'altezza della scogliera punto per punto (Torre dell'Alto). Dopo `genera_rilievo.py` **sempre** `python3 Tools/luoghi_mossi.py`: dice quali luoghi già fatti hanno
  cambiato terreno. Un promontorio può finire davanti a un modello vicino (stava per interrare la caletta di Porto Selvaggio), e una punta lunga quanto non deve sposta le scogliere fino a Castro (vedi `_note` in `punte.json`).
  Il luogo vuole `"terrenoVero": true` e una `spianata` con `"netta": true`, che si applica per ultima e non viene tirata giù dal mare vicino.
- **Bosco attorno a un luogo fuori dai paesi**: `PINETE` in `Tools/genera_suolo.py`, poi `python3 Tools/genera_suolo.py --solo-pinete` (non scarica niente). In `suolo.bytes`
  il mare ha la stessa classe della terra (0): chi cambia le classi a mano deve togliere l'acqua con la linea di costa.
- `ingombro` in un luogo con modello: la pianta che i passanti evitano, al posto del rettangolo intero (serve quando nel mezzo si cammina).
- **Verde dentro un paese** (colline, pinete, scogliere che sarebbero lastricate): `python3 Tools/natura_paesi.py <paese>
  [--anteprima file.png]` scrive in `towns/<paese>.json` `natura` (una classe ogni 3,5 m), `piante`, `sentieri` (e a Leuca la forma dei
  monumenti), dal DBT e dalla foto aerea (cache in `Tools/orto_cache/`, non in git: la foto non entra nel progetto). Va lanciato
  **per ultimo**, dopo `viabilita.py`, e si può ripetere. Fatto a Leuca, a Otranto, nelle marine e a Melpignano (le cave: classe `cava`, pietra bianca, solo a mano); in gioco `Natura.cs`. Dove c'è, il gioco non
  aggiunge più case inventate nei vuoti (`CaseNelVuoto`): un vuoto è un prato o uno scoglio. Guarda sempre l'anteprima: i colori delle classi
  sopra la foto. Dove i colori ingannano (ghiaia chiara presa per cemento) si disegna la zona a mano in `Tools/sorgenti/natura_zone.json` e si
  lancia `natura_paesi.py <paese> --solo-zone`, che non tocca alberi e sentieri (`"solo": "roccia"` = cambia solo i quadretti di quella classe, per un errore sparso su mezzo paese; `"spoglia": true` = via anche gli alberi). Le foto si chiedono in EPSG:3857 con le proporzioni dell'immagine, se no il servizio allarga il riquadro da solo.
  Un cancello aperto in un muro o in una recinzione di OSM: una riga in `CANCELLI` di quello script, poi `natura_paesi.py <paese> --solo-cancelli` (va bene
  anche senza verde; da rilanciare dopo `dettagli_citta.py`).
- Ordine dopo una reimportazione di un paese di mare: tutti i passi di "Importare un paese", poi `porti.py`, `terrapieni.py`,
  `genera_rilievo.py`, `genera_minimappa.py --paesi <paese>` (solo il riquadro del paese, non tocca `strade.json`).

## Ferrovia

Binari dentro i paesi e tratte fra un paese e l'altro: `Tools/sorgenti/ferrovia.json` (`"paese:0"` o `"paese:1"` sceglie da
quale capo del binario si parte); incroci veri con le strade: `incroci_ferrovia.json`. `genera_minimappa.py` traccia la
linea e scrive in `strade.json` passaggi a livello (`incroci`) e tratti rialzati (`rialzi`); le strade che passano sopra
hanno `ponti`. Deve stampare zero righe "ATTENZIONE" (curve sotto i 120 m, binari che si tagliano). Le stazioni sono luoghi
con `"landmark": "stazione"`, col binario 12 m dietro la facciata.
**Un paese nuovo sulla ferrovia**: binario in `binari` (quello vero di OSM; `"inventato": true` se passa troppo lontano), tratte, luogo
`<paese>_stazione`, il paese in fondo a `towns` della ferrovia in `world.json`, poi `ferrovia.py <paese>` e `genera_minimappa.py --solo-strade`:
traccia solo le tratte che mancano, le altre non si muovono, e una tratta tolta da `ferrovia.json` sparisce coi suoi cavalcavia. I capi del
binario devono uscire dal cerchio verso fuori, non correre lungo il bordo. Una stradina che finisce sul binario nuovo va tolta da
`strade.json` prima di lanciarlo (si ritraccia da sola, e con `"esce"` si sceglie un'altra via).
**Una tratta nuova fra paesi che hanno già la stazione** basta scriverla in `tratte`. `passa` (`"da-a"`: punti lat, lon) la fa andare dove va quella vera; `oltre` è
il posto dove una linea esce dalla mappa (poco prima del confine, poi in fondo alla campagna che si vede di là) e in `tratte` si usa come un paese: lì il gioco mette
un tronchino (`Confine.LineaInterrotta`). Il percorso vero si guarda nel DBT della Regione, strato 47. Per ritentare rimetti lo `strade.json` di prima.
Binari di servizio: quelli importati da OSM, tranne dove `ferrovia.json` ha uno scalo in `scali` (Lecce: binari, banchine rialzate,
arredi, sottopassaggi da togliere). `python3 Tools/ferrovia.py [paese ...]` li mette nei paesi e aggiunge un `paraurti` in fondo a
ogni binario morto. I binari di servizio stanno a terra: devono finire prima delle salite verso i ponti (lo controlla il validatore).
La stazione di Lecce ha il suo modello (`Tools/modelli/stazione_lecce.py`): legge le banchine da `scali.lecce` per metterci sopra le
pensiline e il punto e il verso del luogo da `world.json`. Se cambiano, rilancia nell'ordine `ferrovia.py lecce` e `stazione_lecce.py`.
`scali.lecce.fabbricato` è la pianta che toglie case e arredi e che si vede sulla minimappa.
L'aspetto del binario (disegni e pezzi 3D) lo fa `Tools/modelli/binario.py`, con le stesse misure di `Scripts/World/Ferrovia.cs`.

## Bordi delle strade fra i paesi

`strade.json` ha per ogni tratto il campo `bordi` (muretto, guard-rail, o niente = si esce nei campi), scritto da
`python3 Tools/bordi_strade.py` (`--mappa <file.png>` per controllarlo). Va rilanciato dopo `genera_minimappa.py`, che riscrive
`strade.json`, e dopo `genera_rilievo.py`. Usa le posizioni vere di `Tools/sorgenti/bordi_veri.json` (`Tools/bordi_veri.py`: va
rilanciato solo se cambiano i paesi collegati da una strada: completa quello che manca). Quanto è murata una strada: `muretti` (0-1) in `world.json`; l'utente
vuole che la maggior parte abbia i bordi e che alcune restino aperte. Per aprire un passaggio in un punto preciso (una spiaggia): `"varchi": [lat, lon, metri]` nella strada.
Rilanciare `genera_minimappa.py` non sposta le strade già tracciate (vedi sotto).

## Confine della mappa

`confine` in `world.json` = la linea fin dove si va sulla terra (dal mare a nord-est verso ovest e poi verso sud: la mappa resta a sinistra; i due capi in mare).
Oltre, la terra si vede e basta: tienine un chilometro di gioco, così la foschia copre il bordo. Reti, muri e canali li mette `Confine.cs` da solo. Una strada che
passa la linea finisce in un cantiere, al massimo una volta (lo controlla il validatore); lì `bordi_strade.py` lascia aperti i bordi da solo, per il cartellone.

**Allungare la mappa**: sposta `OVEST` e `NORD` in `costa_osm.py` (un chilometro di gioco oltre il nuovo `confine`), poi in ordine:
`costa_osm.py --allunga` (aggiunge solo i pezzi nuovi, la costa di prima non si muove), `confine` e strade nuove in `world.json`, `genera_suolo.py --tieni`
(tiene il suolo di prima), `punte.py`, `genera_minimappa.py --solo-strade`, `genera_rilievo.py`, poi i passi 3 in poi di "Aggiungere una strada" e `segnali_strade.py`.
Alla fine `luoghi_mossi.py` confronta la parte vecchia anche se la griglia è cresciuta: deve dire "luoghi col terreno cambiato: 0".

## Aggiungere una strada fra i paesi

1. In `world.json`, in fondo a `roads` (l'ordine conta per i muretti): `id`, `name`, `kind` (`provinciale`, `litoranea` = segue la riva,
   `statale`), `width`, `towns` (paesi, o un luogo a cui arriva già una strada). Scegli una strada che esiste davvero. Facoltativi:
   `passa` ([lat, lon, ...] di un paesino vero che nel gioco non c'è), `svincolo` (id della superstrada: parte dalla sua bretella),
   `bivio` + `bivioDopo` (si stacca da un'altra strada, a tanti metri dal paese).
   **Stradine**: `towns` vuoto e al suo posto `da` e `a` (un paese o l'id di una strada scritta prima: ci si stacca con un bivio),
   `verso` ([lat, lon]: dove staccarsi da `a`), `passa`, `luogo` (id di un luogo delle missioni: ci si accosta a meno di 20 m).
   Senza `a` finiscono sull'ultimo punto di `passa` (una spiaggia). Scelgono da sole le salite più dolci.
2. `python3 Tools/genera_minimappa.py --solo-strade`: traccia solo le strade che mancano in `strade.json` (`Tools/strade_nuove.py`), con
   incroci, bivi, ponti e passaggi a livello. Zero righe "ATTENZIONE". Per ritentare toglila da `strade.json`.
   `--da-capo` rifà tutte le strade e sposta quelle già provate, ferrovia compresa: non usarlo senza motivo.
3. In ordine: `genera_rilievo.py` (poi controlla che gli scavi non siano enormi: dove serve cambia il punto di partenza),
   `bordi_veri.py` (non serve per le stradine; scarica solo le strade nuove; se il server risponde 504 rilancialo), `bordi_strade.py`, `genera_cartelli.py`
   (se `cartelli.json` non cambia, annulla le immagini), `genera_minimappa.py`, di nuovo `bordi_strade.py`.
4. Due strade si incrociano a raso solo se hanno un vertice in comune: lì il traffico può svoltare e le strisce si interrompono.

## Aggiungere o spostare un luogo

1. Prendi lat/lon veri (OSM o Wikipedia) per i luoghi reali; per quelli inventati scegli un punto plausibile.
2. Controlla dove cade rispetto a strade ed edifici: con Blender disegna la mappa dall'alto (strade da `ways`,
   edifici da `buildings`, luoghi da `pois`). Un luogo non deve stare sull'asse di una strada.
3. Orienta la facciata verso la via o la piazza da cui ci si arriva (`heading`), e controlla che la porta non dia
   su un muro o un vicolo cieco.
4. Se il luogo è usato da missioni (`grep` dell'id in `missions/`), uno spostamento sposta anche i loro punti:
   ricontrolla gli `offset` dei passi e dillo all'utente.
5. Se il luogo ha un modello 3D o un monumento, o è un porto, rilancia `Tools/genera_rilievo.py`.
6. **Controlla il posto sulla foto aerea vera** (vedi sotto): obbligatorio per ogni luogo con un modello.
7. Se una strada lo indica come `luogo`, guarda quanto ci passa vicino (`strade.json`) e rilancia anche `bordi_strade.py`.
8. **Faro**: `"faro": { "luce": {x, y, z}, "periodo": s, "lampi": n, "acceso": s }` accende la luce di notte (`World/LuceFaro.cs`).
   `luce` è il centro della lanterna nelle coordinate del modello (x e y di Blender sono x e z, l'altezza è y; si legge dal `.fbx`).
   Il ritmo è quello vero, dagli elenchi dei fari: "Fl(3) 15s" = periodo 15, lampi 3; "Iso 4s" = periodo 4, acceso 2 (luce fissa, senza fasci).
9. **Laghetto**: `"lago": { "giro": "x,z;x,z;...", "quota": m }` stende l'acqua e ci fa nuotare (`World/Laghi.cs`). `giro` è la riva in metri dal punto
   del luogo (come `scavo`), `quota` è relativa al terreno in quel punto. Fondo e rive li porta il modello (esempio: `otranto_bauxite`).
10. Lancia il validatore (sotto).

## Controllo con la foto aerea (obbligatorio per i luoghi con modello)

I punti di OpenStreetMap a volte sono sbagliati: la Torre dell'Orologio di Galatina era dall'altra parte dell'incrocio, e
dai soli dati non si vedeva. Ogni volta che un modello è nuovo, rifatto o spostato:

```bash
python3 Tools/controlla_aerea.py <scratchpad>/aerea --modelli <id> [id...]   # senza id: tutti i modelli
python3 Tools/controlla_aerea.py <scratchpad>/aerea <paese> [paese...]       # chiese generiche e luoghi di un paese
```

Guarda l'immagine: il **contorno blu** (pianta vera del modello) deve stare sul palazzo della foto, la facciata sulla via o
piazza giusta (nomi in azzurro). Se non torna, prima di spostare qualcosa cerca la controprova: un altro anno
(`--anno 2016`, `--anno 2019`: i tetti alti sono inclinati in modo diverso), l'ombra del monumento, una foto da terra.
Servono pillow, Blender e gli FBX veri (in cloud: `git lfs pull`). Le foto restano nello scratchpad, mai nel progetto.

Chiese senza modello: lato verde = dove il gioco mette la facciata. Se è sbagliato (o l'edificio non è una chiesa), aggiungi
una voce a `Tools/sorgenti/chiese.json` e lancia `Tools/correggi_chiese.py`; non toccare `towns/*.json` a mano. Con `"nuova": true` e i
`punti` aggiunge una chiesa che OSM non ha.

## Importare un paese da OpenStreetMap

```bash
B="/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"     # sul PC non c'è Python di sistema; in cloud B=blender
"$B" -b --python Tools/osm_download.py -- ...                       # vedi il docstring per gli argomenti
"$B" -b --python Tools/osm_to_salento.py -- <file.osm> <id paese>
"$B" -b --python Tools/altezze_dbt.py -- <id paese>                # SEMPRE dopo osm_to_salento
"$B" -b --python Tools/correggi_chiese.py                          # poi: correzioni a mano delle chiese (tutti i paesi)
"$B" -b --python Tools/dettagli_citta.py -- <id paese>             # poi: larghezze vie, verde, alberi, muri...
"$B" -b --python Tools/ferrovia.py                                  # poi: via case e doppioni da binari e stazioni
"$B" -b --python Tools/riempi_isolati.py -- <id paese>             # poi: le case vere che mancano ancora
"$B" -b --python Tools/altezze_ctr.py -- <id paese>                # poi: altezza vera casa per casa (dopo, a Gallipoli e Otranto: terrapieni.py)
python3 Tools/stacca_case.py --strisce nardo_santa_chiara; python3 Tools/stacca_case.py nardo_piazza nardo_santantonio nardo_carmine nardo_san_francesco_paola   # solo Nardò (a Lecce: lecce_duomo; a Otranto: otranto_cattedrale), poi: case divise dietro la piazza
python3 Tools/altezze_foto.py <id paese>                          # poi, se il paese è in Tools/sorgenti/altezze_foto.json (Lecce): altezze misurate su foto, dove la carta dà a un isolato intero quella del palazzo più alto
python3 Tools/fondi_aerea.py <id paese>                             # poi: asfalto o pietra dal colore della foto aerea
python3 Tools/viabilita.py <id paese>                               # poi: sensi unici, cartelli, strisce e semafori veri
python3 Tools/correggi_vie.py <id paese>                            # poi, se il paese è in sorgenti/vie.json: vie storte sotto gli archi
"$B" -b --python Tools/genera_negozi.py -- --senza-insegne          # poi: vetrine sulle facciate nuove (TUTTI i paesi)
```

Bar e negozi: OpenStreetMap ne ha pochi fuori dai centri turistici. Per un paese nuovo prendili anche da Overture Maps con
`Tools/negozi_overture.py` (come si fa: `Docs/Salento/MODELLI.md`, "Bar, locali e negozi da Overture Maps"; `--negozi` per le botteghe) e **riscrivi i nomi a mano**.
Per aggiungerne a un paese già fatto usa sempre `genera_negozi.py --senza-insegne --fermi`, che lascia dov'è quello che c'è.

`viabilita.py` mette nei dati del paese `ways[].senso/limite/ztl/sosta/fondo` (`fondo`: 1 = asfalto anche nel centro storico, 2 = pietra
anche fuori; senza, il gioco lastrica le vie del centro), `segnali`, `svolte` e `semafori`; controlla il
risultato con `--mappa <cartella>` e i semafori con `semafori.py --controllo <cartella>`. In gioco: `Segnaletica.cs` (cartelli
e vernice), `Semafori.cs`, `RoadNetwork.cs` (archi `contromano`, `cieca`). Un cartello nuovo si disegna in `genera_segnali.py`
(poi va rilanciato `viabilita.py`, se cambia la misura di un segnale).

Il resto della segnaletica: `segnali_minori.py` (lo chiama `viabilita.py`) scrive nel paese `terra` (vernice: disegni e rettangoli
colorati), `targhe` (sui muri), `stalli` (auto parcheggiate lungo le vie, `ways[].stalli` = metri di carreggiata che prendono) e i
pannelli scritti `"=stile|altezza|testo"` dentro `segnali`. `python3 Tools/segnali_strade.py` fa lo stesso per le strade fra i
paesi (`segnali_strade.json`): va rilanciato quando cambiano `strade.json` o `rilievo.bytes`. Le distanze sui cartelli sono i km
veri, non quelli della mappa ridotta: si cambia solo in `Paesi.km` di `rete_paesi.py`. Per guardare un punto:
`python3 Tools/guarda_segnali.py <paese|strade> <x> <y> <metri> <file.png>`.

`dettagli_citta.py` legge `Tools/osm_cache/<paese>.osm` (scaricalo una volta con `osm_download.py --town <paese> --km 0.8`)
e gli strati DBT 51/50/19/15. Nel DBT le aree stradali vanno da facciata a facciata: la larghezza misurata è
il totale, e il marciapiede (`ways[].marciapiede`) si stima dal totale dove il DBT non lo disegna.
Aggiunge `oggetti` (alberi, lampioni, panchine, fontane, strisce...) e `muri` veri. I monumenti li sceglie `monumenti.py`: `forma` da OSM
(punti e sagome), niente targhe e murales, niente doppioni dei modelli; eccezioni in `Tools/sorgenti/monumenti.json`. Per rifare solo quelli
si lancia `monumenti.py` con un estratto Overpass (la richiesta è nel docstring).

`altezze_dbt.py` prende dal DBT 2006 della Regione Puglia (servizio ArcGIS pubblico del SIT) le altezze vere
(EDIFC_QE − quota del terreno) e sostituisce le case `procedurale` con le sagome vere (`kind: "dbt"`).
Gli isolati DBT che contengono un luogo con modello 3D vengono saltati, a meno che il luogo abbia `clearArea` (la pianta la toglie
il gioco). Quelli che contengono una chiesa o un palazzo di OSM vengono ritagliati attorno (`sottrai`).
Cache in `Tools/dbt_cache/`. Ricordarsi di citare "Regione Puglia – SIT Puglia" nei crediti.

`riempi_isolati.py` rimette gli isolati veri che `altezze_dbt.py` scarta interi: a cavallo del bordo del paese (li taglia), con un
altro edificio in mezzo, o dove ci sono case `procedurale` (le toglie). Dall'isolato toglie cortili, vie, binari, stazioni, luoghi e
torri delle mura. Su un paese già fatto si rilancia da solo, poi: `altezze_ctr.py <paese>`, `terrapieni.py` se è Otranto, `stacca_case.py nardo_piazza` se è Nardò (`lecce_duomo` se è Lecce, `otranto_cattedrale` se è Otranto),
`genera_negozi.py --senza-insegne --fermi` (sposta solo le vetrine rimaste senza muro o murate) e `genera_minimappa.py --paesi <paese>`.
Dove la carta e il DBT non bastano si guarda la foto aerea: per il DBT anche un bastione è un "edificio".

`altezze_ctr.py` corregge le altezze con la Carta Tecnica 1:5.000. La quota del DBT è **una per isolato** (di solito la gronda più
alta) e parte dal punto più basso: con un condominio in mezzo diventavano alte cinque piani tutte le case attorno. La carta ha
gronda e piede di ogni corpo e i muri che li dividono: l'isolato si taglia solo dove l'altezza cambia di più di 2 m.
`--mancanti` riempie solo le case senza misura e non muove le altre: si può lanciare anche dopo `stacca_case.py` e `terrapieni.py`.
Campi in `buildings[]`: `height` (dalla strada davanti alla gronda), `sopra` (dal terreno più alto attorno, solo in pendio),
`gronda` (quota s.l.m.: dice al gioco che l'altezza è misurata) e `comuni` (numeri dei lati che sono muri fra due case: niente
porte, finestre e cornici). Una casa senza `gronda` ha ancora l'altezza del DBT o di OSM. Le case con un negozio non scendono
sotto 3,9 m e non si tagliano addosso alla vetrina. Se ricalcoli Gallipoli o Otranto rilancia poi `terrapieni.py`.
Un'altezza che sembra sbagliata si controlla nell'estratto `Tools/ctr_cache/<paese>.json` (`gronde` e `piedi`: x, y, quota).

Prima di lanciarli verifica che leggano gli argomenti da `sys.argv` dopo `--`: se no, adattali o passa i valori
in un piccolo script. Rispetta le regole dell'API OSM: un download per paese, niente ripetizioni inutili.
`Tools/preview_map.py` e `preview_town.py` usano PIL, che Blender non ha: per le anteprime renderizza con Blender.

## La base aerea di Galatina

Un luogo solo (`galatina_aeroporto`, `landmark: "aeroporto"`), a scala 1:1 come i paesi. La pianta non si tocca in `aeroporto.json` né nella
`clearArea` di `world.json`: si cambia `Tools/aeroporto.py` (o i dati veri in `Tools/sorgenti/aeroporto/`) e si rilancia. Dopo, nell'ordine:
`Tools/modelli/aeroporto.py` se cambiano gli hangar, poi `genera_rilievo.py` (spiana la base a una quota sola), `bordi_strade.py`,
`genera_minimappa.py`, di nuovo `bordi_strade.py`, `segnali_strade.py`. Se cambia solo qualcosa dentro la rete basta
`genera_minimappa.py --paesi aeroporto`.

La vecchia pista di San Pancrazio (`sanpancrazio_pista`, `landmark: "pista"`) è fatta allo stesso modo con `Tools/pista_guerra.py`, che stampa la `clearArea` da copiare in
`world.json`. La `clearArea` è un ostacolo per le strade nuove: una stradina che ci finisce troppo vicino le gira attorno per chilometri invece di arrivarci dritta.

## Level design di piazze e quartieri

- **Punti di riferimento**: ogni zona deve avere un edificio riconoscibile da lontano (chiesa, torre, insegna grande)
  che orienti il giocatore. Galatina: la Chiesa Madre su Piazza San Pietro.
- **Flusso**: le missioni partono e finiscono in piazze o slarghi raggiungibili in auto, non in vicoli ciechi.
  Lascia libero il centro delle piazze (è dove compaiono giocatore e personaggi) e i sagrati delle chiese.
- **Densità**: centro storico fitto e a due piani, periferia rada (lo fa già `OsmTownBuilder`); non riempire a mano.
- **Coerenza col vero**: luoghi pubblici reali al loro posto; attività commerciali inventate, ma in zone credibili.
- **Stile e fedeltà** (vedi `Docs/Salento/STILE.md`): misure sempre reali, look PS2. I palazzi e i monumenti storici devono essere molto simili a quelli veri, guardando foto vere di quell'edificio solo come riferimento (non si incollano sul modello: i dettagli si modellano); le case comuni usano texture "di tipo".

- **Guida con la vista, non con i muri**: se il giocatore si perde, di solito manca una linea di vista, una luce
  (lampioni, insegna) o un punto di riferimento, non una barriera in più.
- **Prima la forma, poi il dettaglio**: una zona nuova si prova con i volumi semplici (case generate, piazza vuota).
  Arredi e modelli si aggiungono quando ci si gira bene a piedi e in auto: rifarli dopo costa molto di più.

### Misure del giocatore (prese dal codice: ricontrollale se cambiano)

| Cosa | Valore | Dove |
|---|---|---|
| Personaggio | alto 1,75 m, raggio 0,3 m | `Core/Ped.cs` (`CharacterController`) |
| Passo / corsa | 1,6 / 5,5 m/s | `walkSpeed`, `runSpeed` in `Core/Ped.cs` |
| Muretto scavalcabile | da 0,4 a 1,4 m | `TryVault` in `Core/Ped.cs` |
| Ingombro dei veicoli | `size` per tipo (ape 1,3 m di larghezza, trattore 1,8 m) | `VehicleSpec` in `Core/Car.cs` |

Usale per dimensionare: un passaggio pedonale ≥ 1 m, una via dove deve passare un'auto di missione larga almeno
l'auto più 1 m, un muro che deve fermare il giocatore alto più di 1,4 m, un muretto da scavalcare sotto 1,4 m.

### Controlli di una zona

1. **Si arriva e si riparte**: dal centro della zona a ogni luogo usato dalle missioni c'è un percorso in auto, e da
   ogni punto in cui si può cadere o entrare (cortile, molo, fossato) si riesce a uscire a piedi.
2. **Le misure tornano**: confronta i passaggi stretti con la tabella sopra.
3. **Prova per interposta persona**: all'utente chiedi cose precise. "Dalla piazza raggiungi la pasticceria senza
   guardare la mappa: dove hai esitato? Ti sei incastrato da qualche parte con l'auto? C'è un punto da cui non
   riuscivi a uscire?" Poi correggi i dati di quel punto.

## Controllo prima di dire "fatto"

```bash
"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py
```

Deve finire con `0 errori`. Poi una mappa dall'alto renderizzata in Blender, letta da te e mandata all'utente
con `SendUserFile`. Se non hai Unity a disposizione (sessione cloud senza UnityMCP collegato) non puoi verificare in gioco: dillo.
Nelle sessioni cloud il validatore si lancia con `python3 Tools/validate_salento.py` (vedi `CLAUDE.md`).
