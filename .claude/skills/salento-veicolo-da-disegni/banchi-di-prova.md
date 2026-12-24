# Banchi di prova: i risultati misurati

Ogni giro: un'auto della serie rifatta da zero dai riferimenti di internet, confrontata **solo alla fine** con
`Tools/confronta_modelli.py` (SKILL.md, punto 6). Obiettivo: sagome ≥ 95%, mediana delle distanze ≤ 1 cm, 80%
della superficie entro 3 cm. In tre giri l'obiettivo sulle distanze non è mai stato raggiunto, e ogni volta più di
metà dello scarto veniva da misure sbagliate **della serie** (cofani e tetti bassi fino a 11 cm, gomme piccole):
per questo conta di più il controllo sul disegno (punto 5) e sulla scheda. Il confronto con la serie serve a
trovare i pezzi dimenticati e gli errori grossi, non a dare il voto.

| Giro | Nostra | Serie | Disegno (px/m) | Sul disegno: fianco / davanti / dietro / sopra | Contro la serie: sagome | Distanza mediana | Triangoli nostri / serie |
|---|---|---|---|---|---|---|---|
| 1 | Lancetta Epsilon (`lancetta_epsilon.py`) | `466` Asti Stradale '89 | getoutlines, 770 | n.d. | 93-96% | 2,2 cm (65-68% entro 3 cm) | 14.400 / 20.900 |
| 2 | Austena Mignon (`austena_mignon.py`) | `547` Lasley '67 | getoutlines 22816, 253 | 97,4 / 94,6 / 96,0 / 98,3 | 92,4 / 90,8 / 97,7 | 3,3 cm (44% entro 3 cm) | 12.600 / 21.000 |
| 3 | Cosacca '79 (`cosacca_79.py`) | `549` Ukrainer '79 | getoutlines 11116, 343 (fatto a mano) | 96,6 / 97,0 / 95,9 / 97,9 | 85,0 / 82,2 / 92,6 | 5,6-6,6 cm (16-23% entro 3 cm) | 14.600 / 13.800 |

## 1. Lancetta Epsilon contro la 466 (dicembre 2026)

Stesso ingombro (3,905 × 1,84 × 1,38 m). Lo scarto, diviso per zona:
- **larghezza, più di metà** (porte, minigonne, spalle, parafanghi): la nostra è 5-8 cm più larga per lato.
  Ai parafanghi la nostra fa 1,70 m come la scheda e la 466 1,58: lì sbaglia la serie. Alle porte la nostra fa
  1,68 m contro 1,62 della Delta normale: dal sopra era stata presa la larghezza delle minigonne (**errore
  nostro**, ora scritto in `attrezzi.md`);
- **altezze, un terzo** (tetto, cofano, muso): la nostra è 2-3 cm più alta. Il tetto nostro (1,38) sta nella
  scheda, quello della 466 (1,35) è basso;
- **ruote**: passo 2,46 il nostro, 2,52 la 466, 2,48 il vero;
- **pezzi mancanti**: spoiler sul tetto (il disegno ha solo un labbro: guarda anche le foto) e il sotto.

Cosa ha insegnato: il metodo a binari funziona (linee, vetri, fessure, fari e passaruota al loro posto); le
larghezze vanno lette da davanti e da dietro; serve un attrezzo per il sotto (fatto: `kit.sottoscocca`).

## 2. Austena Mignon contro la 547 (dicembre 2026)

Passo uguale (2,019 / 2,020). Quasi tutto lo scarto viene dalla serie, controllato con la scheda:
- **altezze**: la 547 ha il cofano 8 cm più basso sopra l'asse davanti (0,80 contro 0,88: la nostra segue il
  disegno al millimetro) e il tetto a 1,324 m, contro 1,35 della scheda (nostra 1,358);
- **ruote**: la 547 ha gomme da 0,472 m e carreggiata più larga di 4 cm per lato (è una Cooper coi parafanghi
  allargati); le nostre da 0,498 m tornano con la misura vera 5.20-10;
- **triangoli**: la 547 ne spende 7.000 in dettagli della scocca (fari supplementari, gocciolatoi, listelli) e
  4.200 nelle ruote (le nostre 765 l'una, sotto la serie).

Cosa ha insegnato: il metodo regge anche su un'auto tonda e piccola e con un disegno da 253 px/m; le viste di
uno stesso disegno possono avere scale diverse (corrette nella tavola); i vetri vanno letti come inviluppo
convesso; il fondo scuro si sceglie per posizione; il guscio dopo `alleggerisci`. Da qui sono nati
`tavola_disegno.py vetri / raccogli / foglio`, `Tools/officina_viste.py` e i pezzi comuni in fondo a `kit.py`.

## 3. Cosacca '79 contro la 549 (dicembre 2026)

Tre volumi, motore dietro, forma squadrata; disegno al tratto fatto a mano. Sul disegno è il giro venuto meglio
(tutte le viste sopra il 95% al secondo giro di controllo), contro la serie il peggiore. Passo uguale (2,157 /
2,145), ma **la 549 è schiacciata**:
- **altezze, quasi tutto lo scarto**: tetto a 1,293 m contro 1,40 del disegno e della scheda (1,37-1,40),
  cofano 12 cm più basso, gomme da 0,512 m contro 0,60 della misura vera (6.15-13);
- **larghezze**: 4 cm più stretta alle porte, 7-9 ai parafanghi. La nostra fa 1,506 m di scocca e 1,58 al
  paraurti davanti (scheda: 1,57);
- **allestimento diverso**: la 549 ha quattro feritoie sul fianco, listello cromato alla cintura, paraurti neri
  e due specchietti; il disegno ha la griglia grande, nessun listello e uno specchietto solo. Non è un errore
  di nessuno dei due: si segue il disegno e si scrive nel docstring.

Cosa ha insegnato:
- **la scheda si legge dalla pagina, non a memoria**: la larghezza "ricordata" (1,49) era sbagliata, e per
  farla tornare la vista da sopra era stata schiacciata del 3,6%. La pagina scaricata diceva 1,57: è la
  larghezza al paraurti, che la vista davanti dava già giusta;
- **disegno fatto a mano**: le gomme erano disegnate più grandi del vero (non usarle per calibrare), il
  paraspruzzi di sbieco, le viste non d'accordo sulla larghezza del muso. Comandano fianco, davanti e dietro;
- **un `togli` troppo largo apre il contorno** (qui cancellava mezza gomma dietro: 2 punti persi di fianco);
- **leggere bene i colori di `confronta`** (rosso = solo modello): due "orecchie" rosse erano punte del modello,
  non un pezzo mancante;
- **le percentuali non vedono il muso**: con tutte le viste sopra il 95% il muso era una faccia piatta con i
  fari a disco su un tubo, e l'utente l'ha visto subito. Rifatto leggendo il fianco ingrandito a griglia
  metrica: la lamiera sta 2 cm più indietro di dove l'avevo messa e davanti sporgono il labbro del cofano
  (5,5 cm), l'anello e la cupola dei fari (10 cm); sotto il paraurti la lamiera gira indietro. Le sagome non
  sono cambiate (96,6 / 97,0): per muso e coda si guarda il primo piano accanto al ritaglio del disegno;
- attrezzi nati qui: passaruota non tondi (`passaruota` con un contorno), `kit.luce_tonda` (fari e gemme che
  sporgono, anche a cupola), `kit.tubo` a tronco di cono, `kit.uv_interni`, `vetri` con più semi, materiale
  scuro pieno nei render di prova. Sono in
  `attrezzi.md`.

## 4. Fiet 128: la prima consegnata nel gioco (dicembre 2026)

Non è un banco di prova (nella serie non c'è): è il modello `402`, fatto dal disegno getoutlines 4441
(246 px/m, quattro viste) e dalla scheda. Sul disegno: 96,7 / 97,3 / 95,4 / 98,9. Misure: 3,63 × 1,53 × 1,345 m,
passo 2,225. Triangoli: 14.200 nella zip, 16.700 nell'FBX del gioco (ruote ridotte, ma tagli degli sportelli e pannello
interno in più): la `406` ne ha 11.300, la `547` 13.700. Pesa la scocca a sezioni (7.000 contro 3.100-5.500):
è il primo posto dove alleggerire.

Cosa ha insegnato (tutto in `attrezzi.md`):
- **il convertitore va guardato**: la prima conversione di un'auto d'officina con listelli e guarnizioni scure
  aveva i pezzi neri trasparenti (alfa della texture delle fessure), punte nere agli angoli del parabrezza
  (guscio interno semplificato) e lo sportello tagliato 24 cm dietro la fessura. Corretti nel convertitore
  (`veicoli_esterni.py`) e nel kit; da qui il passo "guarda l'FBX" nella consegna;
- muso che pende e coda che rientra con `inclina_faccia`; fanale che gira l'angolo con `luce_avvolta`;
- tratti sottili del disegno chiusi con `chiudi` nella tavola (parabrezza, fondo delle gomme);
- stimati, perché il disegno non li dà: interni, sotto, spessore dello specchietto, forma del cerchio.

## 5. Fiet Duo: la prima con muso e coda curvi (dicembre 2026)

Modello `436`, dal disegno getoutlines 8121 (128 px/m, ingrandito quattro volte) e dalla scheda. Sul disegno: 97,6 / 95,5 /
98,7 / 95,3. Misure: 3,69 x 1,56 m, passo 2,362. Triangoli: 19.600 nella zip, 25.000 nell'FBX.

Cosa ha insegnato (il come è in `attrezzi.md` e in `salento-modelli-3d/sportelli.md`):
- **il disegno più grande era di un'altra auto**: i due da 250 px/m sono la versione sudamericana, col muso diverso. Ha
  vinto quello piccolo ma giusto;
- **la vernice si macchia per i tagli**, non per la forma: vetri con `convesso`, cuciture sul bordo alto senza tagli
  (`riga_nera`), `liscia(..., pesata=True)`;
- **i difetti veri si vedono solo nell'FBX col retro delle facce nascosto** (`linea_sportelli.py prova`): guarnizioni a tratti,
  ruote bucate, fili di luce, normali storte. Nel `.blend` era tutto a posto;
- 402 e 541 avevano gli stessi difetti: rigenerate con il kit corretto (`convesso`, `pesata`, `fianchi`, ruote a 1300) senza
  cambiare forma. Quando si corregge un attrezzo, si rigenerano anche le auto fatte prima;
- targa e stemma si controllano dopo ogni carrozzeria nuova: `Tools/posa_targhe.py`, poi `Tools/posa_stemmi.py`, poi si guarda dove cade.

## 6. Ciaone 50: la prima a due ruote, dalle foto (dicembre 2026)

Modello `481`, prova del metodo di `moto-dalle-foto.md`: nessun disegno, quattro foto dello stesso motorino (Museo Nicolis) e la scheda.
- Foto: errore medio 2,5-3,1 pixel. Al calcolo è stato dato solo il passo (1,025 m): il modello è venuto lungo **1,60 m, come la
  scheda**, che non era stata usata.
- Sagome dal punto di ogni foto: 93,7 / 92,6 di fianco, 93,1 / 92,1 di tre quarti; contorno a 3-4 mm di mediana, 10-11 mm nel 90%.
  Una parte è delle foto: vetro del faro trasparente sul bianco, sterzo un po' girato.
- 46 pezzi, 14.900 triangoli nella zip e 13.800 nell'FBX (4.000 di ruote a raggi).
- Stimati: quello che sta fra i due carter, il lato interno della forcella, il cavalletto alzato.

Cosa ha insegnato: gli attrezzi delle auto (`scafo_a_binari`, vetri, fessure) qui non servono, ne sono nati altri (`kit_moto.py`,
`Tools/foto_veicolo.py`); la foto di tre quarti dà le larghezze che il fianco non ha; il convertitore delle moto scaricate rovinava un
modello già pulito (`"nostra"`).

## 7. Gilerra Saturnu 500: il motore a vista (dicembre 2026)

Modello `523`, prova del punto 4b di `moto-dalle-foto.md`: sei foto dello stesso esemplare (Museo Nicolis) e la scheda, monocilindrico
del 1952 con motore, scarico, catena e ammortizzatori tutti fuori.
- Foto: errore medio 1,6-2,2 pixel (circa 2 mm); le viti del motore, viste in tre foto, tornano entro 2 mm.
- Sagome dal punto di ogni foto: 96,1 / 94,0 di fianco, 95,3 / 95,6 / 94,6 / 96,2 di tre quarti; contorno a 2-5 mm di mediana. Al primo
  giro era già 93,5-96,0: i giri dopo sono serviti ai pezzi dentro il contorno.
- Scheda: larga 0,67 m (0,68), alta 1,03 (1,03), lunga 2,18 (2,10). La lunghezza della scheda non può valere per questa versione: passo e
  gomme da soli fanno 2,12 m.
- 65 pezzi, 38.500 triangoli nella zip e 35.000 nell'FBX, 2.500 da lontano. È **il doppio del Ciaone e più delle scaricate** (che col
  loro budget vanno da 8.000 a 27.000): il prezzo del motore a vista. Pesano soprattutto motore, telaio e dadi.
- Stimati: il lato interno dei carter, quello che sta sotto il serbatoio, il cavalletto alzato, la larghezza dello scudo del freno dietro.

Cosa ha insegnato: **un motore a vista da zero si fa**, il limite era leggere e trasformare cento contorni a mano, e l'ha tolto `profili`;
le viti danno le profondità; senza scuro fra le alette e senza cavi il motore non sembra vero anche se le misure sono giuste. Non dice
niente su motori a più cilindri o moderni.

## 8. Fiet Cinquino: l'auto tonda, fatta a maglia (dicembre 2026)

Modello `401`, dal disegno getoutlines 24926 (circa 460 px/m) e dalla scheda. Sul disegno: 95,6 / 96,2 / 97,0 / 95,4. Misure: 2,97
x 1,34 m, alta 1,345 (scheda 2,97 x 1,32 x 1,32-1,335), passo 1,840. Triangoli: 16.800 nella zip, 24.700 nell'FBX, 2.300 da lontano.

Cosa ha insegnato (il come è in `attrezzi.md`):
- **due pieghe girano attorno a tutta l'auto**: con le sezioni si schiacciavano a muso e coda; con gli anelli (`scafo_a_maglia`) le
  viste sono tornate al primo blocco (92,8-95,5);
- **un disegno grande può essere stirato**: questo era alto il 4-5% in più. L'hanno detto tre disegni più piccoli della stessa auto,
  confrontati linea per linea. Il titolo diceva 1957, le linee sono quelle della serie dopo il 1965: vale quello che si vede;
- **la piega vera non basta**: di fronte a una luce piatta la cintura spariva. Sporge 5-7 mm, con una striscia in ombra sotto;
- le percentuali erano già buone con le chiazze nere sulla porta e una lastra che usciva dalla coda: si vedono solo guardando i
  render da più lati, e la lastra solo nell'FBX.

## 9. Fiet Bassa Marea SW: un disegno piccolo ma pulito (dicembre 2026)

Modello `404`, dal disegno getoutlines 4614 (687x363 px, cioè **100 px/m**, ingrandito 4 volte), dalla scheda e da poche foto. Sul
disegno: 97,3 / 98,9 / 97,0 / 97,0. Misure: 4,48 x 1,74 m, alta 1,50 con le barre, passo 2,54. Triangoli: 22.600 nella zip, 27.300
nell'FBX, 2.300 da lontano.

Cosa ha insegnato:
- **100 px/m possono bastare** se il tratto è pulito, le quattro viste hanno la stessa scala e la scheda torna: un pixel è 1 cm, quindi
  linee a mezzo centimetro nel migliore dei casi. Fari, fanali e stacchi di colore si leggono dalle foto. Le percentuali alte dicono che
  il modello segue il disegno, non che il disegno sia giusto al millimetro;
- **l'FBX ha mostrato due difetti che il `.blend` non aveva**: il filo della porta davanti sparito e le fasce coi denti (rimedi in `attrezzi.md`).

## 10. Fiet Cromo: due disegni messi insieme (dicembre 2026)

Modello `426`, prima serie del 1985. Nessun disegno solo bastava: fianco e fronte dal getoutlines 24978 (prima serie, 151 px/m), pianta e
coda dal 4589 (174 px/m, ma è il restyling), altezze della coda dal 16177. Sul disegno: 95,8 / 98,1 / 93,9 / 95,9. Misure: 4,52 x 1,75 m,
alta 1,43, passo 2,66. Triangoli: 17.400 nella zip, 25.000 nell'FBX, 2.500 da lontano.

Cosa ha insegnato:
- **viste di disegni diversi si possono unire** in una tavola sola (stessa scala, stessa disposizione, un file per versione dell'auto): la
  calibrazione e i ritagli in metri valgono per tutte. Prima si controlla che passo, lunghezza e larghezza tornino in ognuna, e si scrive
  nel `"fonte"` che cosa viene da dove. I pezzi cambiati col restyling (fanali, paraurti) si prendono dalla versione giusta e dalle foto;
- **la lamina va bene anche per un'auto squadrata**: le pieghe si aggiungono sopra, come gradino di qualche millimetro (`_piega` in
  `fiet_cromo_forma.py`: 7 mm sulla fiancata, 3 cm per la mensola sotto i fanali). Il primo giro era già sopra il 92%;
- **le percentuali basse erano della tavola**: riga di terra disegnata, specchietti tagliati dal riquadro. `togli` a pezzi, senza toccare
  le gomme (se il contorno della gomma si apre, la gomma si svuota), e `semi` negli angoli chiusi dagli specchietti;
- **due linee unite in una lista** hanno tirato un filo nero di traverso sulla porta: dopo ogni unione si guarda il fianco dell'FBX.

## 11. Alfa Remo 165: la berlina con le righe che girano (dicembre 2026)

Modello `405`, prima serie di fine anni '80. Disegno getoutlines 61 (175 px/m), controllato col 62 (stessa auto, tratto più pulito, con gli
specchietti). Sul 62: 95,3 fianco / 98,2 sopra / 95,9 fronte / 92,6 dietro. Misure: 4,55 x 1,76 m, passo 2,66. Triangoli: 21.000 nella
zip, 28.400 nell'FBX, 2.600 da lontano.

Cosa ha insegnato:
- **partire dalla ricetta più vicina** (`fiet_cromo.py`): scritte le misure, la carrozzeria era giusta al primo giro. Cambiano la forma
  sopra la cintura, muso e coda; interni, ruote, fili e consegna restano;
- **due righe della fiancata come righe della maglia** (`riga_bassa` e `riga_alta`), con una lamina sotto, una sopra e la lamiera dritta in
  mezzo: davanti diventano il bordo dei fari, sulle porte lo smusso, dietro la fascia dei fanali. Più semplice del gradino della Cromo;
- **una piega dolce non si vede** se la normale è morbida: la V del cofano (16 gradi) è comparsa solo marcando vivi i suoi spigoli
  (`pieghe`, poi `kit.liscia(..., vivi=True)`);
- **il disegno 61 dava 84-90%** perché il tratto è interrotto e il riempimento entrava nella sagoma: con lo stesso modello il 62 dà
  95-98%. Se il rosso riempie un pannello intero, è il disegno che perde, non il modello;
- **un pannello curvo fatto con una faccia sola** (il fondo dello scudetto) copre le barre in mezzo: a strisce, una per quota.

## 12. Lancetta Flavio: la berlina cromata (dicembre 2026)

Modello `585`, ultima serie del 1971. Disegno getoutlines 26506 (205 px/m, quattro viste rimesse in tavola a 480 px/m): 95,1 fianco /
97,9 sopra / 88,8 fronte / 95,0 dietro. Davanti manca solo il sotto dell'auto, che il disegno non mostra. Misure: 4,57 x 1,60 m, passo 2,65.
Triangoli: 21.800 nella zip, 28.800 nell'FBX, 2.400 da lontano.

Cosa ha insegnato:
- **il nome del disegno non basta**: "Flavia S2" aveva già il muso della versione dopo. Prima di calibrare si guarda una foto e si chiede
  all'utente quale vuole;
- **mai tagliare un vetro nella vista dove il suo bordo è concavo**: `inviluppo` riempie la rientranza. Il lunotto, che da sopra ha il bordo alto
  incurvato in dentro, si taglia da dietro;
- **le cromature si fermano ai bordi della porta e stanno un filo dentro** (9 mm): sulla linea del taglio si sbriciolano. Il gocciolatoio non
  scende sul montante davanti;
- **`alleggerisci` a 3 gradi** lascia triangoli lunghi sulla spalla dietro la porta e la luce fa una piega finta: a 1,5 gradi sparisce (1.700 triangoli in più);
- **i listelli della mascherina si fermano alla ghiera del faro**: se la attraversano, di sbieco il cromo sembra coi denti.

## 13. Lancetta Aurelio: la scoperta (dicembre 2026)

Modello `507`, spider del 1956. Disegno getoutlines 26464 (284 px/m, a colori, raddoppiato a 568): 96,6 fianco / 97,0 sopra / 95,8 fronte /
96,4 dietro. Misure: 4,17 x 1,59 m, passo 2,45. Triangoli: 19.700 nella zip, 22.000 nell'FBX, 2.500 da lontano.

Cosa ha insegnato:
- **disegno a colori con l'ombra**: prima si riduce a sagoma piena; da sopra si usa la metà senza ombra, specchiata;
- **due lamine sulla stessa nuvola di punti** (fianco in giro, sopra come un telo): il raccordo fra parafango e cofano viene morbido senza
  anelli. Rilievi (parafango dietro, labbri dei passaruota) dopo, lungo la normale; i labbri dopo il taglio, se no l'orlo è seghettato;
- **auto aperta: l'interno è carrozzeria**. Il convertitore riduceva sedili e volante a 900 triangoli e la corona del volante spariva:
  `"budget": {"Interni": 4500}`;
- **il vano si guarda dall'alto e a porta aperta** (`Porta0` girata di 64 gradi, retro delle facce nascosto, sfondo verde): da fuori spine di cuoio e
  fessure non si vedono;
- **sagoma del paraurti da sopra**: il bordo letto sul disegno può essere la mezzeria. Si controlla la lunghezza totale (mancavano 6 cm).

## 14. Alfa Remo Giulietto: tre viste e due foto (dicembre 2026)

Modello `540`, cinque porte del 2010. Disegno getoutlines 22398 (254 px/m, al tratto, **senza la vista da sopra**): 95,9 fianco / 96,6 fronte /
92,4 dietro. Misure: 4,37 x 1,80 m, passo 2,634. Triangoli: 21.100 nella zip, 28.400 nell'FBX, 2.400 da lontano.

Cosa ha insegnato:
- **un taglio che corre quasi sopra una riga della maglia** lascia triangoli a scheggia e grinze di luce (la fascia nera sotto il tetto). Il bordo si
  lascia fare alla maglia: si tagliano solo le facce della zona, col poligono che lì passa più in fuori;
- **la pianta si ricava anche senza la vista da sopra**: ogni linea che si vede di fianco (y, z) e di fronte o dietro (x, z) dà il punto intero alla
  stessa quota. Per la fiancata, che di fronte non mostra dove passano le porte, si calcola da dove sono state scattate due foto (una davanti e una
  dietro a tre quarti) con i punti già noti: una fessura verticale nella foto dà la sua x entro 1 cm. Le linee quasi orizzontali (cintura, piega)
  no: l'errore si moltiplica;
- **la piega viva della spalla** viene da due lamine (sopra e sotto) che hanno in comune solo i punti della piega, con quegli spigoli marcati vivi;
- **fari moderni**: il vetro rigato della texture sembra sporco. Meglio il grigio fumo liscio con sopra proiettore, abbagliante e led;
- **targa di lato**: `Tools/posa_targhe.py` la riportava al centro, sopra lo scudetto. Le auto così vanno in `DI_LATO`;
- **`tutta()` vuole le linee dalla mezzeria in fuori**: al contrario fa una riga dritta da un lato all'altro del cofano;
- **contorno aperto** (coincidenza 35% con le sagome giuste a occhio): il tratto era chiaro, bastava alzare la `soglia` della tavola a 150.

## 15. Maserotti Cinqueporte: tre volumi tonda, quattro viste (dicembre 2026)

Modello `580`, serie 2008-2012. Disegno getoutlines 16445 (296 px/m, al tratto): 94,3 fianco / 95,1 fronte / 94,3 dietro / 97,3 sopra.
Di fianco lo scarto è quasi tutto nei passaruota, dove il disegno è vuoto fra gomma e parafango. Misure: 5,12 x 1,90 m, passo 3,064.
Triangoli: 27.700 nella zip, 33.900 nell'FBX, 2.400 da lontano.

Cosa ha insegnato:
- **parafanghi larghi e quasi piatti in alto**: la lamina r(s, z) lì non regge (2 mm di quota spostano 5 cm di larghezza). La fascia bassa si ferma
  2-3 cm sotto la spalla, dove la lamiera è ancora ripida; da lì le sezioni passano per spalla, cresta, bordo del cofano e nervatura;
- **leggere le linee in tre viste prima di scrivere** (ritagli `metri` di tutte e quattro le viste, quote segnate a mano) ha dato le sagome giuste al
  primo blocco, senza giri di correzione;
- **cerchi a razze larghe** (`Wheel_Motion_m7`): con 1.200 triangoli le razze si rovinano, ne servono 1.500 (`"budget": {"Ruota": 1500}`);
- **stemma dentro la griglia**: la quota si dà in `QUOTE` di `Tools/posa_stemmi.py`; una stecca che passa in mezzeria gli fa da appoggio.

## 16. Fiet 1101: tre volumi con le codine, due disegni piccoli (dicembre 2026)

Modello `467`, la 1100 D del 1962-66. Disegni getoutlines 24873 (fianco e fronte, 111 px/m) e 12998 (dietro e sopra, 85 px/m): 94,6 fianco /
92,1 fronte / 95,0 dietro / 97,3 sopra. Misure: 3,90 x 1,45 (scocca) x 1,45 m, passo 2,342.
Triangoli: 24.700 nella zip, 33.900 nell'FBX, 2.300 da lontano.

Cosa ha insegnato:
- **due disegni diversi in una tavola sola**: ogni vista ricampionata alla stessa scala con uno script, dopo aver controllato passo, gomme e
  lunghezza. A 100 px/m il tratto è largo 1-2 cm: le sagome non passano il 95%, e le linee si controllano sulle foto;
- **tetto disegnato basso** (1,40 contro 1,47 della scheda): si guarda sulle foto dove manca l'altezza. Qui la fiancata tornava e mancava solo
  sopra la modanatura: si stira solo quella parte e si scrive nel `"fonte"`;
- **lunotto curvo in pianta**: sezioni con un esponente fisso fanno una gobba all'angolo del tetto. Meglio prendere la mezzeria e spostarla in
  avanti di quanto dice la vista da sopra a ogni x (`tetto_dietro` in `fiet_1101_forma.py`);
- **vetro col bordo di sotto ad arco**: l'inviluppo convesso lo fa dritto e taglia il cofano. Si taglia a fette convesse (`fette` in `fiet_1101.py`), poi
  `remove_doubles`: le schegge fra una fetta e l'altra fanno barre nere sul vetro;
- **cornice del lunotto a filo del baule**: un listello appoggiato alla lamiera salta fra vetro e baule e ondeggia. Lì va un tondino che legge la y
  sul vetro 3 cm più su;
- **vetri curvi**: vanno lisciati (`kit.liscia`), se no riflettono a quadretti;
- **labbro dei passaruota**: tre tagli concentrici e i vertici spinti in fuori in 2,4 cm; in 1,6 cm il bordo viene seghettato.

## 17. Fiet Seicentu: due volumi corta, un disegno quotato (dicembre 2026)

Modello `408`, la tre porte del 1998. Disegno getoutlines 4639 (216 px/m, ingrandito 4 volte), metodo a lamina partendo dalla `404`: 95,2 fianco /
93,0 fronte / 94,7 dietro / 98,4 sopra. Misure: 3,36 (con la targa) x 1,51 m, passo 2,20. Triangoli: 20.000 nella zip, 27.700 nell'FBX, 2.200 da lontano.

Cosa ha insegnato:
- **coda corta e ripida**: dove le sezioni passano dai punti del tetto a quelli del portellone la maglia si piega su se stessa e nell'angolo del
  lunotto spunta una scheggia. Serve una sezione di passaggio coi punti a metà strada (`FR_PASSO` in `fiet_seicento_forma.py`). Si trova prima di
  tagliare i vetri: due facce vicine con le normali a più di 45° dove non c'è uno spigolo voluto;
- **disegno quotato di fabbrica**: l'auto è carica, gomme schiacciate e terra troppo alta. La terra si mette dal raggio della gomma;
- **linea dello sportello dalle misure**: il convertitore centra l'auto sulla lunghezza (qui 7,2 cm): la y va spostata di altrettanto, se no taglia fuori dal solco;
- **`Wheel_OEMCarter1` lascia vedere attraverso** fra cerchio e gomma se il convertitore lo riduce (già a 1.200 triangoli): va lasciato intero, `"budget": {"Ruota": 1650}`,
  come sulla `404`. `Wheel_OEM6HoleB` è pieno. Si vede solo dove il retro delle facce non si disegna: `linea_sportelli.py prova`.

## 18. Fiet Moltiplica: cabina e corpo separati da un gradino (dicembre 2026)

Modello `412`, la sei posti del 1998. Disegno getoutlines 4616 (156 px/m, ingrandito 4 volte: sotto il minimo di 250, ma le misure tornano entro l'1% con la
scheda): 96,0 fianco / 96,1 fronte / 96,1 dietro / 98,9 sopra. Misure: 4,00 x 1,68 m senza antenna, passo 2,654. Triangoli: 22.300 nella zip, 29.400
nell'FBX, 2.100 da lontano.

Cosa ha insegnato:
- **gradino che gira attorno all'auto**: una maglia sola si schiaccia. Meglio due che si toccano lungo la linea di cintura (`fiet_moltiplica_forma.py`): sotto le
  colonne del corpo più le sezioni del cofano, sopra le colonne della parete che partono dalla mezzeria davanti, girano l'angolo e arrivano in coda, più il tetto.
  Prima dei dettagli si contano gli spigoli aperti: devono essere zero;
- **il disegno piccolo si aiuta con quello del restyling**: la cabina è la stessa e lì è più nitida. Il muso no: si legge solo sulla prima serie;
- **fessura del muso**: disegnata con le facce della maglia viene a denti. Va ritagliata con `kit.incavo_vista(..., fondo=0)`, che cambia solo il colore;
- **stemma**: il raggio di `posa_stemmi.py` prende il cofano. Se sta più in alto serve la quota in `QUOTE`.

## 19. Fiet Scudetto: il primo furgone, senza vista da sopra (dicembre 2026)

Modello `482`, il lamierato del 2007 a passo corto. Disegno getoutlines 8711 (296 px/m, quotato, solo fianco, fronte e dietro) più sei foto del passo lungo:
95,4 fianco / 91,0 fronte / 95,0 dietro. Misure: 4,77 x 1,91 m senza specchi, passo 3,000. Triangoli: 18.000 nella zip, 22.700 nell'FBX, 2.050 da lontano.

Cosa ha insegnato:
- **una vista può mentire**: di fronte il tetto era 8-10 cm più stretto che da dietro. Le foto davano ragione al dietro: la percentuale davanti resta sotto il 92%
  e va bene così. Prima di inseguire una vista si guarda quale delle altre la smentisce;
- **senza vista da sopra** la pianta del muso si ricava dai punti che si riconoscono di fronte e di fianco (angoli dei fari, bordi del paraurti);
- **scatola a due griglie** (`fiet_scudetto_forma.py`): una parete che gira da mezzeria davanti a mezzeria dietro e un tetto. Le colonne vicine agli angoli
  vanno legate all'angolo quota per quota: con la y fissa si scavalcano, e se la maglia si incrocia `kit.passaruota` restituisce il vuoto;
- **filo della porta**: dove la fiancata è molto curva il convertitore toglie i tratti più lunghi di 3 cm (li prende per schegge). Passo 0.026;
- **fari appoggiati su uno spigolo tondo**: servono 5 anelli e 15 mm di spessore, sennò la vernice buca il vetro.

## 20. OMM Gattino: un camion senza disegno, da cinque foto e un dépliant (dicembre 2026)

Modello `499`, la prima serie degli anni '50 a passo corto. Nessun disegno a più viste abbastanza grande: cabina da cinque foto (1400 x 1050) dello stesso
esemplare, cassone e telaio dal dépliant quotato (281 px/m, fianco e pianta). Errore medio 0,9-2,8 pixel per foto; fuori dai conti, tetto (2,07 m) e cabina
tornano col dépliant. Misure: 4,89 x 2,00 (2,12 con gli specchi) x 2,07 m, passo 2,60. Triangoli: 20.600 nella zip, 25.400 nell'FBX, circa 2.300 da lontano.

Cosa ha insegnato:
- **la simmetria vale il doppio delle foto**: lo stesso faro a destra e a sinistra sono due punti noti. Con `Tools/foto_simmetria.py` bastano 20 pezzi e la
  posizione di ogni linea esce in metri, senza ruote perfettamente di fianco e senza conoscere la macchina fotografica;
- **il render va sopra le foto** dalla stessa posizione (`camere <json> <camere.json>`): ha scoperto il tetto 4-6 cm basso e gli specchi 9 cm avanti, che nelle
  viste dritte sembravano giusti;
- **un allestimento diverso non disturba** (qui era una cisterna), se la parte che manca si prende da un'altra fonte quotata;
- **gomme**: il dépliant le disegna cariche d'aria (0,43), le foto dicono 0,405. Vale la foto, e si abbassa tutto il mezzo;
- **cabina senza cofano**: la paratia e il taglio degli sportelli erano pensati per le auto. Opzioni nuove `"verso": "dietro"`, `"paratia"` e `"schegge"`
  (`salento-modelli-3d/sportelli.md`). La paratia che bucava il muso si vedeva solo nel render EEVEE dell'FBX accanto alla 406: quel controllo non si salta.

## 21. Lamborghina Trattore R1: un trattore a motore scoperto, solo dalle foto (dicembre 2026)

Modello `531`, trattore scoperto del 1961. Otto foto da 2200 pixel dello stesso esemplare, nessun disegno: errore medio 1,3-2,3 pixel. Passo 1,60, gomme
0,69 e 1,19 m. Fatto con `kit_moto.py` e consegnato come una moto (`"moto": {"nostra": true, "quad": true}`), senza texture. 34.500 triangoli nell'FBX, 2.800 da lontano.

Cosa ha insegnato:
- **zoom diversi da foto a foto**: con una focale sola l'errore non scendeva. Ora ogni foto di `foto_simmetria.py` può avere la sua `"focale"`;
- **ruote sterzate e fanali montati storti** non sono simmetrici: come punti "uguali a destra e a sinistra" rovinano il conto di tutte le foto. Si tolgono;
- **`foto_simmetria.py vista`** raddrizza una foto su un piano con la griglia da 5 cm: il motore si legge lì, pezzo per pezzo, come su un disegno;
- **ruote di due misure**: `Car.cs` dava a tutte il raggio di quella davanti, e quelle dietro sarebbero affondate di 25 cm. Ora ogni ruota ha il suo;
- **colori fissi**: con `vernice` il traffico lo avrebbe dipinto a caso. L'arancio e l'azzurro sono materiali loro (`arancio_trattore`, `blu_trattore`), e l'officina
  del gioco può comunque ridipingere l'arancio;
- **stemma**: `posa_stemmi.py` lo cerca basso, sul paraurti, che qui non c'è: quota data a mano in `QUOTE`.

## 22. Chia Riu: un'auto tonda moderna, solo da cinque foto (dicembre 2026)

Modello `428`, la cinque porte del 2011. Nessun disegno a più viste abbastanza grande: cinque foto dello stesso esemplare (davanti, dietro, fianco e i due tre quarti),
con la posizione delle riprese calcolata su 40 punti comuni. Controllo: spigoli del modello sopra le cinque foto, a occhio e ingranditi (nessuna percentuale).
Misure: 4,035 x 1,72 x 1,45 m senza specchi e antenna (scheda 4,045 x 1,72 x 1,455), passo 2,570. Triangoli: 23.200 nella zip, 31.900 nell'FBX, 2.300 da lontano.

Cosa ha insegnato:
- **riflessi quadrati sul paraurti**: dopo i tagli di griglia e prese d'aria le normali ondeggiano di 5-6 gradi anche con la media pesata, e sul lucido si vede un
  rettangolo. `lucida` (in `chia_riu.py`) riprende l'ombreggiatura dalla lamiera di prima dei tagli e lascia stare pieghe e bordi. Si vede solo da vicino, nell'FBX;
- **linea dello sportello**: il convertitore ricentra l'auto sulla mezza lunghezza. Se la linea si prende dalla ricetta va spostata della stessa misura (qui +8,45 cm);
- **nomi dei pezzi**: tutto quello che ha `trim` nel nome viene sfoltito. I dettagli in tinta che si vedono (maniglie, specchi, spoiler) si chiamano `Body_Details`;
- **cerchi**: la lega della raccolta è grigio scuro. Per averli color argento basta spostare le UV sulla scala di grigi della stessa texture (`cerchi_argento`);
- **`posa_stemmi.py -- <numero>`** rifà un veicolo solo: in una sessione cloud gli altri FBX sono segnaposto e senza numero le loro righe sparirebbero.

## 23. Fiet Moltiplica Nova: il restyling di un'auto che c'è già (dicembre 2026)

Modello `429`, la seconda serie del 2004. Disegno getoutlines 8674 (274 px/m, quotato): 95,4 fianco / 96,2 fronte / 92,9 dietro / 98,9 sopra (dietro manca solo il
pianale che si vede sotto la coda e che il disegno lascia bianco). Misure: 4,094 x 1,691 m senza targhe e antenna (scheda 4,090 x 1,690), passo 2,654. Triangoli:
26.200 nella zip, 33.100 nell'FBX, 2.400 da lontano.

Cosa ha insegnato:
- **prima il disegno nuovo sulla ricetta vecchia**: le sagome della 412 sopra il disegno della 429 hanno detto subito che cosa era uguale (la cabina) e che cosa da
  rifare. La ricetta nuova importa la vecchia (`V`), le passa le sue misure (`V.F, V.D, V.L, V.P = ...`) e riusa interni, maniglie, specchi e modanature;
- **rileggere anche la parte uguale**: col disegno più nitido tetto e parabrezza stavano 2-4 cm più in alto di quanto letto sulla 412. Copiare i numeri vecchi li avrebbe tenuti;
- **le viste non sono alla stessa quota**: sul muso il fronte era 2,5 cm più alto del fianco, dietro 3 cm più basso sotto la cintura. Comanda il fianco, le altre danno le larghezze;
- **pieghe basse del cofano** (25-35 gradi): `lucida` le spianava. Vanno segnate vive e saltate (`lucida(corpo, intera, salta)`); al contrario uno spigolo che nel disegno
  non c'è si tiene tondo con `kit.liscia(..., morbidi=...)`;
- **linea dello sportello sopra la cintura**: il montante pende. Se si salta il punto in cima, la linea taglia l'angolo del vetro e si vede un filo di lamiera in tinta.
