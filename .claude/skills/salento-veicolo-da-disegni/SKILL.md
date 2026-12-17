---
name: salento-veicolo-da-disegni
description: Fare un veicolo di GTA-Galatina che non esiste nella serie scaricata partendo da disegni in proiezione ortogonale, scheda tecnica e foto trovati su internet, con misure e linee lette sui disegni e controllo sovrapponendo il modello ai disegni. Usala quando l'utente chiede un mezzo nuovo "dai disegni", "dalla proiezione", "uguale al disegno", o un veicolo da modellare in officina. Carica prima salento-modelli-3d.
---

# Veicolo da disegni (Salento Stories)

Serve a fare un mezzo che non esiste nella serie scaricata, **uguale al mezzo vero**: forma, linee, pezzi. Si
costruisce da misure e linee lette su disegni trovati su internet, mai a occhio, e si controlla sovrapponendo il
modello ai disegni prima di dire "fatto".

Tutto il resto (ambiente, Blender, nomi dei pezzi, materiali, livree, controlli) è nella skill del repo
`salento-modelli-3d`: caricala per prima e leggi `veicoli-stile.md`, `blender.md` e `coerenza.md`. Se qualcosa
qui la contraddice, vince lei.

Cosa vuole l'utente (detto da lui):
- **conta ogni linea, non solo la forma**: pieghe della lamiera, fessure di portiere, cofano e paraurti, prese
  d'aria, fari, vetri, spoiler, sotto. La sagoma giusta con le linee sbagliate non basta;
- il risultato si vede in immagini, presto e spesso: contorni e linee lette dal disegno **prima** di modellare,
  il primo blocco prima dei dettagli. Più di una volta ha visto lui l'errore nelle immagini di controllo;
- niente Meshy o altri generatori: i modelli li fai tu in Blender.

## 0. Prima di cominciare

1. Guarda `Modelli/veicoli_esterni/LEGGIMI.md` e la serie di Daniel Zhabotinsky su Sketchfab: se c'è un'auto con
   forma ed epoca vicine, la strada giusta è aggiungerla a `Modelli/veicoli_esterni.json`, non modellarla. Dillo
   all'utente e fermati.
2. Se il modello vero è ambiguo (più serie, 3 o 5 porte, prima o dopo il restyling), chiedi quale: una domanda.
3. Niente marchi veri: nome storpiato come gli altri del gioco, nessuno stemma o scritta del costruttore.

## 1. Riferimenti da internet: senza un buon disegno non si comincia

Il disegno decide il risultato. Con la tavola della 599 da 556 pixel è venuta "veramente brutta" (parole
dell'utente); con quella da 3631 pixel le viste combaciano al millimetro con la scheda tecnica.

- **Disegno al tratto** con fianco, davanti, dietro e sopra, tutte alla stessa scala. Minimo **300 pixel per
  metro** (la vista di fianco di un'utilitaria larga almeno 1.200 px), meglio 600-800. Un disegno a quadretti,
  sfocato o con le viste di scale diverse non basta per "uguale".
- Dove cercare: getoutlines.com (`https://getoutlines.com/search?q=<marca+modello>`; le pagine vanno aperte con
  l'indirizzo intero, `.../blueprints/<id>/<nome-della-pagina>`: senza il nome danno 404; "Dimensions" dice i
  pixel, la licenza è CC BY 4.0), the-blueprints.com, altri archivi. Guarda **tutte** le versioni dello stesso
  modello (v2, v3, anni diversi): la più grande spesso è nascosta fra le altre.
- **Scheda tecnica** da almeno due fonti: lunghezza, larghezza senza specchi, altezza, passo, carreggiate, misura
  delle gomme. Serve a calibrare e a scoprire i disegni sbagliati.
- **Foto vere** a tre quarti davanti e dietro, interni, fari, cerchi: per ciò che il disegno non dice.
- Se non c'è un disegno abbastanza grande, **fermati e chiedi all'utente** con le alternative: comprare il
  disegno vettoriale (getoutlines lo vende, sui 15-25 dollari), oppure foto di fianco, davanti e dietro prese da
  lontano (Wikimedia Commons) da raddrizzare e calibrare sulla scheda. Viste generate con l'IA solo come ultima
  scelta e mai da sole: inventano proporzioni.

Regole: disegni e foto restano nella cartella di lavoro (scratchpad), mai nel repo e mai come texture. Nel repo
vanno la tavola di calibrazione, le linee in metri e l'elenco delle fonti (URL, autore, licenza) nel docstring
della ricetta. Se un sito non si apre o un'immagine non si scarica, non aggirare il blocco: chiedi all'utente.

## 2. Calibrare la tavola

`Tools/tavola_disegno.py` (python3 con numpy e pillow) legge il disegno; il formato di `tavola.json` è scritto
in cima al file. Per ogni vista: riquadro, origine, scala in pixel per metro e assi.

1. Guarda il disegno intero, poi ingrandito: `tavola_disegno.py griglia <disegno> <tavola> <vista> <out.png>
   x0 y0 x1 y1 10 1600` fa un ritaglio con la griglia in pixel (righe ogni 10, numeri ogni 50).
2. Leggi sulla griglia i punti di calibrazione: terra (sotto le gomme), centro e raggio delle ruote, estremi di
   muso e coda, mezzeria di fronte, dietro e sopra (centro fra due punti simmetrici, non a occhio).
3. Scala: dal passo e dalla lunghezza della scheda, poi **controlla** con diametro delle gomme (dalla misura:
   245/40 R19 → 0,679 m), altezza e larghezza nelle altre viste. Deve tornare la stessa scala in tutte le viste
   entro l'1%; se una vista non torna, cerca il motivo (quota letta male, vista di un'altra versione) prima di
   andare avanti. Le misure del disegno comandano su quelle della scheda solo se le viste vanno d'accordo fra loro.
4. Scrivi la tavola in `Modelli/officina/<nome>_tavola.json`.

## 3. Contorni e linee dal disegno (e mostrarli all'utente)

1. **Contorni**: `tavola_disegno.py contorni <disegno> <tavola> <out.json> <controllo>` dà, in metri, il profilo
   di sopra e di sotto del fianco (gomme tolte), la mezza larghezza da sopra, da davanti e da dietro, più
   un'immagine per vista col contorno colorato sopra il disegno. **Guarda le immagini**: le frecce e le scritte
   delle quote, gli stemmi e gli specchietti finiscono nel contorno se non li togli (`togli`, `semi`, `ponti`).
   Si sistema la tavola, non il risultato a mano.
2. **Inventario delle linee**: guarda ogni vista ingrandita e scrivi l'elenco di **tutte** le linee del disegno,
   con il tipo:
   - pieghe e spigoli della lamiera (cresta del parafango, spalla, cintura, linea bassa della fiancata);
   - bordi fra pezzi (fessure di portiere, cofano, portellone, paraurti, sportellino del serbatoio);
   - contorni di parti (vetri, fari, fanali, griglie, prese d'aria, maniglie, specchietti, spoiler, scarichi);
   - per ognuna, in quali viste si vede. Una linea vista in due viste dà la sua posizione nello spazio
     (fianco y,z + sopra y,x; oppure fronte x,z + sopra o fianco sulla coordinata comune).
3. **Tracciare**: `tavola_disegno.py linee <disegno> <tavola> <guide.json> <out.json> <controllo>`. In `guide.json`
   pochi punti di guida per linea (letti sulla griglia, ogni 100-150 px e vicino agli incroci): l'attrezzo segue
   il tratto vero fra un punto e l'altro, come il lazo magnetico. Guarda le immagini di controllo: se la linea
   salta su una vicina, aggiungi un punto di guida lì.
4. Manda all'utente **un'immagine** con contorni e linee tracciate sopra il disegno prima di modellare.

Da non rifare: leggere le linee in automatico dallo scheletro del disegno (le spezza in centinaia di pezzi), e
leggere le coordinate "a occhio" dall'immagine intera senza griglia ingrandita.

## 4. Modellare

Segui "Officina" in `veicoli-stile.md`: ricetta `Modelli/officina/<nome>.py` con `kit.py`, pezzi coi nomi della
serie, vernice `<nome>_Bodymat` bianca, luci e interni dagli atlanti comuni, ruote dalla raccolta di cerchi.

**Il metodo dipende dalla forma:**
- **Mezzi squadrati** (Ape, furgoni, camion, trattori): carrozzeria ad anelli orizzontali,
  `kit.scafo_ad_anelli(sagome, Z_ANELLI, ...)`, un anello per quota, con tabelle ripulite a mano per i pezzi
  che sporgono (esempio: `Modelli/officina/ape50.py`). Sull'Ape combacia al 95-97%.
- **Auto** (soprattutto sportive e tondeggianti): gli anelli orizzontali **non** funzionano. Non fanno
  parafanghi più alti del cofano, passaruota, montanti e fari avvolti (provato sulla 599: bocciata). La
  carrozzeria va costruita **a sezioni che passano per le linee** del punto 3:
  - le linee lunghe (fondo, soglia, larghezza massima, linea bassa, spalla/cintura, bordo del cofano che
    diventa montante e bordo del tetto, mezzeria) sono i "binari";
  - a ogni stazione lungo l'auto (più fitte dove la forma cambia: muso, passaruota, base del parabrezza,
    montanti, coda) la sezione passa per i punti dei binari, con curve morbide fra un binario e l'altro e spigolo
    vivo dove il disegno ha una piega;
  - tutte le sezioni hanno gli stessi punti nello stesso ordine: le facce seguono le linee come in un modello
    fatto a mano (vetri, cofano e portiere si ritagliano poi lungo i binari).
  È il metodo in prova (dicembre 2026): va verificato col banco di prova del punto 6 prima di usarlo per un'auto
  nuova. Se a `kit.py` manca l'attrezzo, aggiungilo lì come funzione riusabile, non dentro la ricetta.

Poi, per tutti:
1. **Blocco della carrozzeria e controllo subito** (punto 5) prima dei dettagli. Mostra il blocco all'utente.
2. **Passaruota** come archi veri (`kit.passaruota`), con le vasche scure.
3. **Ogni linea dell'inventario** diventa geometria: le pieghe sono spigoli, le fessure sono solchi col fondo
   scuro (materiale indice 1, `UV_SCURO`: bianco su bianco non si leggono), prese d'aria e griglie sono incavi
   scuri, vetri e fari sono pezzi a parte ritagliati lungo le loro linee (`kit.taglia_vista`, `kit.decalco`).
   Fari e fanali come nella serie: `Headlights` + `Headlights_Glass`, vetro che sporge, cornice.
4. **Pezzi a parte** quello che nel disegno sta fuori dalla carrozzeria: specchietti, spoiler, scarichi,
   tergicristalli, paraspruzzi, cassoni.
5. **Sotto e interni**: pianale, serbatoio, scarico, sospensioni (`Bottom*`), sedili, cruscotto, volante
   (`Interior*`): si vedono dai vetri e da sotto quando l'auto si ribalta.
6. **Triangoli**: la serie fa carrozzeria 1.500-2.800, in tutto 13.000-26.000 (tabella pezzo per pezzo con
   `git lfs pull` dei due mezzi della serie più vicini per tipo). Prima la fedeltà: se le linee lo chiedono la
   carrozzeria può arrivare a 1,5 volte la serie; oltre, togli sezioni dove la forma è dritta, mai le linee.
   Il convertitore riduce ruote, interni e sotto; carrozzeria, paraurti, fanali e specchietti mai.

Da non rifare: intersezione delle tre sagome (`kit.scafo_da_sagome`, facce piatte); anelli coi punti a distanza
uguale o a raggiera (pieghe); fette lungo Y su griglia fissa (scalini); bordi letti col raggio dal centro ruota
(parafango accartocciato).

## 5. Controllo sui disegni (obbligatorio, a giri)

1. Ricostruisci: `blender -b --python Modelli/officina/<nome>.py`, poi
   `blender -b --python Modelli/veicoli_esterni.py -- <id>`.
2. **Sagome**: `blender -b --python Tools/livree_viste.py -- <cartella> <id>` e
   `python3 Tools/sagome_coincidenza.py <disegno> <cartella> <id>` (grigio coincide, rosso solo nel disegno, blu
   solo nel modello). Obiettivo: 97% di fianco, 95% nelle altre viste.
3. **Linee**: gli spigoli e i bordi dei pezzi del modello, proiettati nelle quattro viste, sopra il disegno
   (`tavola_disegno.py sovrapponi`): ogni linea dell'inventario deve cadere sulla sua entro 1 cm. Guarda le
   immagini zona per zona, ingrandite.
4. Misure entro l'1% della scheda, assi entro 1 cm. Correggi linee e sezioni, non il modello a mano, e ripeti.
5. Poi i controlli della skill del repo: foglio di confronto con la `406` e due vicini della serie (stessa
   inquadratura e luce, pavimento scuro), render EEVEE d'insieme e primi piani (muso, fianco, coda), ogni PNG
   aperto e guardato. Se accanto alla `406` sembra più povero o più spigoloso, non è finito. Il metro di
   paragone è solo la serie scaricata: i mezzi di `Modelli/veicoli.py` e quelli vecchi dell'officina no.

Dopo tre giri, se una zona non torna, dillo all'utente con l'immagine invece di nasconderla.

## 6. Banco di prova del metodo

Un metodo nuovo (o cambiato) si prova prima su un'auto che **c'è già** nella serie, rifatta da zero **solo dai
riferimenti trovati su internet** (punti 1-5), come se fosse nuova. Il modello scaricato **non si guarda mentre
si lavora**: serve solo alla fine, per misurare quanto il risultato gli somiglia (sagome nelle quattro viste,
distanza fra le superfici in millimetri, linee sovrapposte, triangoli pezzo per pezzo). Quando lo scarto è
piccolo, il metodo si può usare per le auto che non abbiamo. Prova in corso: Fiat Punto 3 porte (1993) contro la
`406` Milano '95.

## 7. Livrea

La tavola trovata online serve per colori, bande e posizioni. La livrea si fa col metodo del progetto:
viste piatte con `Tools/livree_viste.py`, un foglio solo all'utente insieme alla tavola di riferimento, lui lo fa
dipingere, poi `Tools/livree_ritaglia.py` e il campo `"livrea": {"dipinto": ...}` nel JSON. Mai scritte disegnate
nella texture della carrozzeria e mai l'immagine scaricata usata come texture.

## 8. Consegna

- `esporta_zip`, voce in `Modelli/veicoli_esterni.json` con `"autore": "GTA-Galatina"`, poi
  `veicoli_esterni.py -- <id>` e l'anteprima.
- In Unity non serve un menu: l'FBX in `Assets/Salento/Resources/Salento/Veicoli/<id>.fbx` viene importato da
  solo e il gioco lo carica per id. Di' chiaramente se non hai potuto provare in gioco.
- Aggiorna `Docs/Salento/MODELLI_ELENCO.md` e il `README.md` nello stesso commit; lancia `Tools/validate_salento.py`.
- All'utente: un'immagine sola con il mezzo accanto alla `406`, la sovrapposizione col disegno (sagome e linee)
  e due righe su cosa hai dovuto stimare.
