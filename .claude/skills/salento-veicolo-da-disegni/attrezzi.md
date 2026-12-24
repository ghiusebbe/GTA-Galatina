# Attrezzi, ordine dei passi ed errori già fatti

Da leggere prima di scrivere una ricetta. Gli attrezzi stanno in `Modelli/officina/kit.py`; se ne manca uno,
aggiungilo lì come funzione riusabile, non dentro la ricetta.

## L'ordine dentro la ricetta di un'auto

L'ordine conta: ogni passo lavora sul risultato del precedente. È quello di `austena_mignon.py`.

| # | Passo | Attrezzo | Perché in questo punto |
|---|---|---|---|
| 1 | misure | `D = kit.Disegno("<nome>_disegno.json")` | `D.mezza(y)`, `D.fronte(z)`, `D.dietro(z)`, `D.sopra(y)`, `D.sotto(y)`, `D.linea(nome)`, `D.vetro(nome)`, `D["ruote"]` |
| 2 | scocca | `scafo_a_binari(binari, stazioni, tra, spigoli)` | tutte le sezioni con gli stessi punti nello stesso ordine |
| 3 | tappi | `tappi_in_triangoli(bm)` | subito: se no griglia e targa sbordano fino agli angoli |
| 4 | passaruota | `passaruota` + `facce_passaruota` | booleano sulla scocca ancora chiusa; le facce del tunnel si fanno scure |
| 5 | vetri | `apri_vetri(off, bm, prove)` | prima delle fessure: le porte passano accanto ai vetri |
| 6 | fessure e pieghe | `solco_vista`, `incavo_vista` | porte, cofano, baule, sportellino, prese d'aria, vano targa |
| 7 | muso e coda | `luce`, `luce_tonda`, `incavo_vista`, `fascia`, `tubo` | fari, frecce, fanali, griglia, targhe, cornici; e ciò che **sporge** dalla lamiera, pezzo per pezzo: labbro del cofano, anelli e cupole dei fari, staffe dei rostri |
| 8 | fondo scuro | `scurisci_fondo` | dopo i tagli, prima di alleggerire (che non unisce materiali diversi) |
| 9 | pulizia | `alleggerisci(bm)` | toglie gli spigoli piatti: dimezza i triangoli |
| 10 | guscio | `guscio_interno(off, bm, archi)` | **dopo** `alleggerisci`, se no pesa il triplo. Non serve se il mezzo ha gli sportelli che si aprono |
| 11 | UV e pezzo | `uv_punto`, `off.oggetto("Body", ...)`, `liscia` | |
| 12 | rilievi | `fascia`, `prisma`, `unisci` → `Body_Seams`, `Body_Chrome` | seguono la lamiera finita |
| 13 | pezzi a parte | paraurti, specchietti, `Interior` (`uv_interni`), ruote (`off.ruota`) | |
| 14 | sotto | `sottoscocca(off, y0, y1, mezza, z, assi, motore, trazione, scarico, luce)` | `Bottom` |
| 15 | fine | `off.consegna()` | con `-- <cartella>` prova lì; senza, zip per il gioco |

## Attrezzi

| Attrezzo | A cosa serve |
|---|---|
| `scafo_a_binari(binari, stazioni, tra, spigoli)` | la carrozzeria a sezioni; `tra` = punti fra un binario e l'altro, `spigoli` = binari con piega viva |
| `scafo_a_maglia(maglia, colmo, vivi, vive, materiale)` | la carrozzeria delle auto tonde: `maglia[k][j]` = anelli dal fondo al tetto, ognuno dal centro del muso al centro della coda con lo stesso numero di colonne. Una piega che gira attorno all'auto è un anello (`vivi`); un montante che continua la piega del cofano è una colonna. `materiale(k, j)`: il bordo del cofano è una striscia nera fra due anelli vicini, senza tagliare. Le colonne non si devono mai scambiare di posto da un anello all'altro: la lamiera si ripiega. Una piega di 5-7 mm che sporge, con l'ombra sotto, si legge; una piega "giusta" in piano no |
| `curva(pts)` | funzione morbida che passa per pochi punti letti sul disegno, senza sorpassarli: per piante e profili. Con l'interpolazione dritta sulla lamiera si vedono le spezzate |
| `inclina_faccia(bm, y_faccia, profilo)` | muso che pende in avanti, coda che rientra: lo scafo a binari chiude muso e coda con una faccia dritta, questo la fa scorrere lungo Y secondo `profilo = [(z, y)]` (due punti, letti di fianco), sfumando in 15 cm. Da fare subito dopo lo scafo |
| `inclina_faccia(..., arco)`, `tappo_a_strisce`, `scorrimento` | muso e coda curvi **anche visti da sopra** (anni '80 e '90): prima `tappo_a_strisce(bm, y, xs)`, poi `inclina_faccia` con `arco = [(\|x\|, dy)]`. `scorrimento` dà la stessa funzione alla ricetta, per scrivere i binari alla posizione finale |
| `paraurti_a_profilo(pianta, profilo, lato, y_fine)` | paraurti di plastica che gira fino ai passaruota: guscio chiuso, poi `passaruota` con gli archi della scocca |
| `passaruota` + `facce_passaruota` | archi veri col booleano (niente vasche: fanno righe). Arco `(y, z, r, profondità)`; con un quinto valore, un contorno chiuso `[(y, z)]`, l'arco non è tondo (schiacciato, a trapezio, che copre mezza gomma: `ARCO_POST` in `cosacca_79.py`) |
| `taglia_vista(bm, poli, vista, segno, scelta, locale, soglia)` | ritaglia un poligono di una vista sulla lamiera. `locale=True` taglia solo vicino al bordo, come un coltello; `locale=False` taglia tutto e poi `alleggerisci` toglie i tagli in più. `soglia` bassa (0,08) per le facce inclinate |
| `apri_vetri(off, bm, prove)` | tutti i vetri in un colpo: taglio, vetro, guarnizione scura, rientro. `prove = [(nome, poligono, vista, segno, scelta)]`. I vetri davanti si chiamano `Glass_Driver` e `Glass_Passanger`: il convertitore li affida agli sportelli (la linea del taglio sta in `Modelli/sportelli.json`). **Ricette nuove: `convesso=True`**: taglia solo le facce che servono (niente macchie sui montanti) e chiude lo spessore fra lamiera e guarnizione |
| `incavo_vista(poli, vista, fondo, bordo)` | prese d'aria, griglie, alloggi dei fari, vano targa, maniglie: incavo scuro con cornice. `fondo=0`: solo il colore, per le fessure che attraversano una piega o un gradino (lo scavo lì lascia triangoli neri) |
| `solco_vista(linea, vista, largo, fondo)` | fessure di portiere, cofano, sportellino: solco col fondo scuro (bianco su bianco non si legge) |
| `linea_3d(bm, punti, largo, scostamento, chiusa)`, `nastro_3d(bm, a, b, nt, nw, ...)` | filo nero o fascia (fari, cromature) stesi sulla lamiera da punti nello spazio, senza tagliarla: su fiancate tonde i solchi veri lasciano macchie di luce (427). Il filo della portiera va 7 mm **dentro** la linea di `sportelli.json`, così si apre con lei e con tratti corti (`passo` 0,034): coi tratti di 5,5 cm il taglio dello sportello li prende per schegge e il filo sparisce, solo nell'FBX (404). Le altre linee possono stare a `passo` 0,10, ma quelle che attraversano la porta (righe della fascia, bordi di colore) si spezzano ai suoi bordi: un tratto a cavallo del taglio sparisce tutto (`fili` in `alfaremo_165.py`) |
| `lamina.py` (`Giro`, `lamina_in_giro`, `inviluppo`) | la carrozzeria come una lastra sola che gira da muso a fianco a coda: si dà quanto è in fuori ogni punto lungo il giro e a ogni quota. Per le auto tonde dagli anni '90 in poi: `fiet_marea_forma.py` (dal disegno), `fiet_cromo_forma.py` (squadrata, con le pieghe a gradino), `alfaremo_165_forma.py` (tre volumi, con le righe della fiancata che girano fino ai fanali), `alfaremo_giulietto_forma.py` (compatta moderna: due lamine che si toccano a spigolo sulla piega della spalla e diventano una sola su muso e coda; senza vista da sopra), `maserotti_cinqueporte_forma.py` (tre volumi tonda moderna: una lamina sola fin sotto la spalla e sopra sezioni che passano per spalla, cresta del parafango e bordo del cofano), `fiet_1101_forma.py` (tre volumi anni '50-'60 con le codine: parafanghi più alti del cofano, lunotto curvo in pianta, labbri dei passaruota spinti in fuori), `lancetta_flavio_forma.py` (tre volumi anni '60-'70, muso dritto, cromature, dosso sul cofano), `lancetta_aurelio_forma.py` (scoperta anni '50: due lamine, fianco in giro e sopra come un telo, che passano per gli stessi punti; parafanghi e labbri spinti lungo la normale), `lancetta_ipsilon_forma.py` (dalle foto), `fiet_moltiplica_forma.py` (monovolume col gradino: corpo e cabina a due maglie che si toccano sulla cintura) |
| nomi dei pezzi appoggiati | mai `trim` nel nome per fasce e barre che si devono vedere: il convertitore le mette in `DettagliScocca` e le sfoltisce, e vengono coi denti. `Body_Seams` e `Body_Plastics` restano intere |
| `luce(dest, src, poli, vista, rett, anelli)` | fari, frecce, fanali: il pezzo di luce copiato dalla lamiera e mappato sull'atlante (`LUCI` ha i rettangoli). Sulla lamiera curva `anelli=3`, se no la lamiera spunta dal vetro piatto |
| `luce_tonda(dest, centro, normale, r, rett, spessore, fianchi, bombatura, anelli)` | faro o gemma tondi che **non** si appoggiano alla lamiera: fari dentro un anello che sporge, frecce che escono dal parafango. `luce` su un angolo tondo segue le normali e il vetro viene a punte. Con `bombatura` (quanto sporge la cima) il vetro è una cupola: i fari tondi veri lo sono, e di lato un disco piatto sembra un tappo |
| `luce_avvolta(dest, src, raggi, z0, z1, rett)` | fanale a nastro che gira attorno a un angolo tondo (dietro e di fianco): `raggi = [((x, y), (dx, dy))]` lanciati in piano contro la lamiera, dritti sulla coda e a ventaglio attorno al centro dell'angolo |
| `decalco(src, poli, vista)` | pezzo sottile appoggiato alla lamiera senza tagliarla: file di feritoie, targhe. Dieci incavi vicini fra loro o al bordo vengono a blocchi (locale) o costano 4.000 triangoli (intero) |
| `fascia(src, linea, largo, vista)` | rilievi che seguono la lamiera (labbri dei passaruota, listelli, cuciture). Una linea che finisce dove comincia fa un anello chiuso (cornici di fari); stessi punti del pezzo che circonda |
| `riquadro`, `specchia_u`, `striscia`, `cerchio` | poligoni per gli attrezzi qui sopra (rettangoli con gli angoli tondi, copia dall'altro lato) |
| `prisma`, `scatola`, `tubo`, `disco`, `unisci` | pezzi a parte: paraurti, cerniere, maniglie, scarichi. `tubo(..., r2=)` è un tronco di cono: l'anello cromato di un faro che esce dalla lamiera |
| `scurisci_fondo(bm, dentro, y0, y1)` | il fondo scuro come nella serie, scelto per **posizione** (quanto sta dentro il fianco), non per pendenza |
| `guscio_interno(off, bm, archi, z_min, serve)` | **Solo per i mezzi senza sportelli in `sportelli.json`**: per gli altri la fodera la fa il convertitore, e il guscio è un doppione (sulla Fiet Cinquino 7.500 triangoli, più una paratia che spuntava dalla coda). `Interior_Shell`: la lamiera vista da dentro, scura. `z_min` fino alla soglia (se resta più su, dai vetri si vede una striscia in tinta). Il convertitore **non** lo semplifica (a 2,5 cm dalla lamiera la bucherebbe: punte nere agli angoli del parabrezza), quindi con `serve` si salta dove non si vede mai: vano motore, baule sotto la cappelliera (da 2.950 a 1.650 triangoli sulla Fiet 128). `materiali`: gli indici da coprire, se la scocca ha anche plastica e guarnizioni proprie (se no da dentro si vedono fili di luce) |
| `uv_interni(bm, facce)` | UV di sedili e cruscotto dentro il pannello scuro della texture degli interni. Con `uv_scatola` cadono a caso sull'atlante e dai vetri si vedono rettangoli bianchi e fanalini |
| `sottoscocca(...)` | `Bottom`: pianale con la texture della serie, assali, coppa, cambio, albero se serve, scarico, serbatoio. Niente sotto l'altezza da terra |
| `off.ruota(nome, centro, raggio, larga, cerchio)` | ruote dalla raccolta di cerchi della serie |
| `off.consegna()` | fine della ricetta (vedi SKILL.md, punto 5 e 8) |
| `liscia(o, angolo, pesata=True)` | per la scocca delle ricette nuove: le facce grandi contano di più, e le schegge dei tagli non macchiano la vernice. `vivi=True` tiene gli spigoli già marcati da `scafo_a_maglia` |
| `liscia_linea`, `tab` | togliere i gradini dei pixel da una linea letta dal disegno |

Materiali di `off.m(...)`: `corpo` (vernice bianca, indice 0 della scocca), `fessura` (indice 1: lo scuro di
solchi, incavi, guarnizioni e fondo, col punto `UV_SCURO`), `vetro`, `luci`, `interni`, `targa`, `sotto`, `gomma`,
`cromo` (il nome contiene "Chrome": il convertitore lo fa cromato). La scocca è
`off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))`. Un pezzo a parte scuro (listelli di plastica,
paraspruzzi, tergicristalli) prende `fessura` come secondo materiale e `uv_punto`.

## Quando usare il taglio locale e quando quello intero

- **Intero** (`locale=False`): vetri (lo fa `apri_vetri`), griglia, tutto ciò che sta su una faccia grande e
  piatta (tetto, faccia del muso). Lì il coltello locale rimette insieme pezzi dentro e fuori dal poligono:
  finestrini a gradini, griglia che sborda.
- **Locale** (`locale=True`, di serie per `incavo_vista` e `solco_vista`): fessure e incavi piccoli sulla
  fiancata e sul cofano. Non riempie di triangoli tutta la fiancata.
- Se un incavo o un solco esce a gradini o sborda: passa a `locale=False`.

## Leggere il disegno: cosa sbaglia o nasconde

- **Vetri**: volante, poggiatesta e specchietto interno disegnati dentro il vetro fanno tacche: per questo
  `tavola_disegno.py vetri` dà l'inviluppo convesso. Per un vetro non convesso (deflettore a punta) il quarto
  valore `true` nel seme.
- **Viste che non vanno d'accordo** (sulla Mini il dietro ha l'abitacolo 4% più stretto del davanti:
  impossibile, è la stessa scocca): usa la **media** e controllala con la terza vista (il sopra).
- **La vista da sopra alle estremità è il paraurti**, non la scocca: muso e coda della scocca si leggono da
  davanti e da dietro, con gli angoli arrotondati (`pianta()` in `austena_mignon.py`); se no i fari escono più
  larghi del frontale.
- **La vista da sopra a metà auto è la larghezza massima** (minigonne, parafanghi allargati): la porta è più
  stretta. Controlla con la scheda sia la larghezza della scocca sia quella ai parafanghi.
- **Un riquadro tracciato a gradini di pixel** (coperchio del baule, vano targa) si ridisegna dritto con
  `kit.riquadro` e le misure lette sul tratto. I pezzi che si toccano (coperchio, vano targa, cerniere) si
  controllano insieme: un riquadro che scende sotto la fessura del coperchio viene tagliato.
- **Disegno fatto a mano** (tratto irregolare, linee doppie): le gomme possono essere disegnate più grandi
  del vero (si calibra su passo e altezza, la gomma si prende dalla misura), un pezzo sottile può essere
  disegnato di sbieco (paraspruzzi), le viste possono non andare d'accordo sulla larghezza di muso e paraurti:
  comandano davanti e dietro, la vista da sopra dà solo la forma in pianta (il poligono del paraurti si allarga
  alla misura letta da davanti).
- **Tratto sottile o grigio** (la mezzeria del parabrezza di fianco, il fondo di una gomma col trattino del
  centro): la soglia lo perde e il contorno si apre. Nella tavola, `"chiudi": [[[x, y], ...]]` ridisegna quei
  pezzi in nero prima di riempire; le coordinate si leggono su un ritaglio ingrandito con la griglia in pixel.
- **Il contorno della vista davanti e dietro è la larghezza massima dell'auto** (le porte), non il muso né il
  paraurti: quelli si leggono dalle linee dentro la vista o dal sopra (sulla Fiet 128 il paraurti letto dal
  contorno era 0,76, quello vero 0,715).
- **Una linea che `linee` non riesce a seguire** (salta fra due tratti vicini anche con più punti di guida) si
  scrive a mano come poligono nella ricetta, coi punti letti sulla griglia.
- **La stessa auto venduta altrove può avere un altro muso** (la Uno sudamericana): il disegno più grande non è per forza
  quello giusto. Si confrontano muso e coda con una foto dell'auto italiana prima di calibrare. Un disegno piccolo
  (128 px/m) ma pulito e a colori pieni va bene se ingrandito quattro volte: sulla Fiet Duo 95-99%;
- **Il disegno può essere di un'altra versione** (anno, allestimento): le differenze piccole (fanali, maniglie)
  si prendono dalle foto dell'anno giusto, la scocca dal disegno.

## Errori già fatti, da non rifare

Lettura:
- scrivere la scheda tecnica **a memoria**: una larghezza ricordata male ha fatto schiacciare una vista del
  3,6% per farla tornare. Ogni numero della scheda viene da una pagina aperta in questa sessione, con accanto
  cosa misura (con o senza paraurti e specchietti);
- un `togli` che tocca il contorno della scocca o di una gomma: lo apre e la sagoma si svuota. Riguarda
  l'immagine dei contorni dopo ogni `togli`;
- un seme dei vetri caduto fuori dal vetro: il poligono copre mezza auto. `vetri` con più semi stampa una riga
  per seme: una zona enorme si vede subito;
- leggere le linee in automatico dallo scheletro del disegno (le spezza in centinaia di pezzi);
- leggere le coordinate "a occhio" dall'immagine intera, senza la griglia ingrandita;
- prendere dal sopra la larghezza delle porte (erano le minigonne: Delta 6 cm troppo larga).

Scocca:
- intersezione delle tre sagome (`kit.scafo_da_sagome`): facce piatte;
- anelli orizzontali per un'auto: niente parafanghi, montanti, fari avvolti (599);
- anelli coi punti a distanza uguale o a raggiera: pieghe; fette lungo Y su griglia fissa: scalini;
- bordi letti col raggio dal centro ruota: parafango accartocciato;
- guscio interno fatto dalle facce già unite da `alleggerisci` su una carrozzeria tutta curva: spostate in dentro bucano
  la lamiera, e fuori si vedono chiazze nere grandi mezza porta che sembrano fessure sbagliate. `officina_viste.py pezzi`
  dice subito di chi è la macchia.

Dettagli:
- `scelta` dei vetri troppo stretta (il centro della faccia fuori di pochi centimetri): la guarnizione esce con un angolo
  mancante. Tenersi larghi 10 cm oltre il vetro;
- interni aperti in basso: panchetta e paratia devono arrivare al pavimento, se no il convertitore aggiunge una lastra sua
  in fondo all'abitacolo;
- scegliere le facce del guscio dal **centro**: dopo `alleggerisci` la fiancata è una faccia sola e il centro
  cade vicino al passaruota (guscio bucato). Si guardano i vertici (lo fa `guscio_interno`);
- scurire il fondo per **pendenza**: la soglia cambia colore a metà porta e gli spigoli tondi di muso e coda
  fanno una scaletta. Si sceglie per posizione (lo fa `scurisci_fondo`);
- faro piatto su lamiera curva: la lamiera spunta dal vetro (`anelli=3`);
- faro appoggiato (`luce`) su un angolo o con uno scostamento grande: punte di 7 cm di lato (`luce_tonda`);
- **muso o coda fatti come una faccia piatta con le cose incollate sopra**: sembra un giocattolo. Di fianco si
  legge, a griglia metrica, dove sta la lamiera e che cosa sporge (labbro del cofano, anello e cupola dei fari,
  gonna sotto il paraurti che gira indietro): `faccia_y` è la lamiera, il resto sono pezzi con la loro misura;
- anello o guscio di un faro che parte da dentro la scocca: se il faro tocca il fianco, spunta dal parafango
  (una tacca grigia di fianco). Parte dalla faccia, col raggio che ci sta;
- placca o stemma a meno di 8 mm da una superficie curva: la lamiera ci passa attraverso (triangolo seghettato);
- tappo di un prisma concavo (una placca piegata): triangoli sbagliati. Si fa a facce di quattro lati;
- binari campionati con passi diversi vicino a muso e coda (mezzeria ogni 1,5 cm, bordo del cofano ogni 5):
  lo spigolo alto della faccia viene ondulato. Stessi punti per tutti i binari di un cofano;
- fessura di un cofano che arriva al bordo chiusa con un lato sul bordo: triangolo nero. La linea esce dal bordo;
- cornice del faro con una linea aperta: resta una tacca (linea chiusa: primo punto = ultimo);
- vano targa che scende sotto il bordo del baule aperto: fessure scure sotto la targa;
- correggere a mano la tabella del profilo alto (spigolo del muso, labbro della coda) ma costruire il binario
  di mezzeria dalla lista non corretta: gli altri binari scendono e il centro no, e sul baule resta una piega
  a V. Tutti i binari leggono la stessa tabella;
- profilo di `inclina_faccia` con tre o più punti non in fila: ammaccatura a V sul cofano. Due punti;
- gomma del paraurti come secondo guscio sopra la lama: agli angoli i due gusci si incrociano e la gomma viene
  a pezzi. Una lama sola, con la fascia della gomma spinta in fuori di 6 mm e il materiale scuro;
- `solco_vista` con un cerchio chiuso (tappo della benzina): non taglia. Un anello di `fascia` scura;
- `incavo_vista` col coltello locale per un incavo piccolo (maniglia): viene tre volte più grande. Un
  `decalco` scuro e la leva cromata sopra;
- fessura o solco tagliati **sul bordo alto** (cucitura del cofano, montante, gronda, bordo del portellone): lì la lamiera
  curva e ogni taglio lascia ammaccature nella luce. Si fa senza tagliare: due binari vicini (6-8 mm) e la striscia
  in mezzo di materiale scuro (`riga_nera` in `fiet_duo.py`);
- fessura della porta portata fin sopra la base dei vetri: una T nera sul bordo della spalla. Si ferma sotto;
- abitacolo senza pavimento: dai vetri si vede la strada (in Blender il fondo in tinta, da dentro);
- divano e pannelli delle porte larghi quanto l'abitacolo: spuntano nel passaruota dietro (426). Fra gli archi stanno entro la
  profondità del taglio (`ARCHI`, quarto valore);
- `facce_passaruota` con una piega che attraversa l'arco: salta metà della volta, che resta in tinta. Si scelgono le facce per
  centro e direzione (`passaruota_neri` in `fiet_cromo.py`).

Controllo:
- normale di una faccia appena creata (`faces.new`): è zero finché non si chiama `normal_update()`. Girarla con un
  confronto fatto prima dà guarnizioni a tratti: una faccia sì e una no guarda dentro, e nel gioco non si vede;
- ruote ridotte col budget di serie (520 triangoli): i cerchi a fori si bucano. Si guarda da vicino e, se serve, si alza
  nella voce di `veicoli_esterni.json` (`"budget": {"Ruota": 1300}`);
- fidarsi della percentuale senza `semi` sotto l'auto in fronte e dietro (86% finto);
- leggere i colori al contrario: in `confronta` **rosso = solo modello**, blu = solo disegno;
- scambiare un riflesso di EEVEE sul nero lucido per un difetto (o il contrario): guarda la vista `orto`;
- inseguire lo scarto con la serie quando è la serie a sbagliare (vedi `banchi-di-prova.md`);
- guardare solo il `.blend` dell'officina e non l'FBX convertito: la conversione può cambiare il mezzo (pezzi
  neri trasparenti, guscio semplificato che buca la lamiera, sportello tagliato nel posto sbagliato). Prima di
  consegnare si guarda l'FBX accanto alla `406`, anche con uno sportello aperto.
