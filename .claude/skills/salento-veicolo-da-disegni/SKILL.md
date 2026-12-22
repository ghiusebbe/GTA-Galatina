---
name: salento-veicolo-da-disegni
description: Fare un veicolo di GTA-Galatina che non esiste nella serie scaricata partendo da disegni in proiezione ortogonale, scheda tecnica e foto trovati su internet, con misure e linee lette sui disegni e controllo sovrapponendo il modello ai disegni. Usala quando l'utente chiede un mezzo nuovo "dai disegni", "dalla proiezione", "uguale al disegno", o un veicolo da modellare in officina; vale anche per moto, scooter e motorini, che si misurano sulle foto. Carica prima salento-modelli-3d.
---

# Veicolo da disegni (Salento Stories)

Serve a fare un mezzo che non esiste nella serie scaricata, **uguale al mezzo vero**: forma, linee, pezzi. Si
costruisce da misure e linee lette su disegni trovati su internet, mai a occhio, e si controlla sovrapponendo il
modello ai disegni prima di dire "fatto".

Tutto il resto (ambiente, Blender, nomi dei pezzi, materiali, livree, controlli) è nella skill del repo
`salento-modelli-3d`: caricala per prima e leggi `veicoli-stile.md`, `blender.md` e `coerenza.md`. Se qualcosa
qui la contraddice, vince lei.

In questa cartella:

| File | Quando leggerlo |
|---|---|
| `attrezzi.md` | prima di scrivere la ricetta: attrezzi di `kit.py`, ordine dei passi, errori già fatti |
| `moto-dalle-foto.md` | moto, scooter, motorini, o un mezzo di cui ci sono solo foto: prende il posto dei punti 1-5 |
| `banchi-di-prova.md` | prima di cambiare il metodo, o per sapere quanto ci si può fidare: i risultati misurati |

Cosa vuole l'utente (detto da lui):
- **conta ogni linea, non solo la forma**: pieghe della lamiera, fessure di portiere, cofano e paraurti, prese
  d'aria, fari, vetri, spoiler, sotto. La sagoma giusta con le linee sbagliate non basta;
- il risultato si vede in immagini, presto e spesso, **una per volta** (un foglio, non dodici file): contorni
  e linee lette dal disegno **prima** di modellare, il primo blocco prima dei dettagli. Più di una volta ha
  visto lui l'errore nelle immagini di controllo;
- niente Meshy o altri generatori: i modelli li fai tu in Blender.

Tutti i file di lavoro (disegni scaricati, ritagli, render, zip di prova) stanno in una cartella fuori dal repo
(lo scratchpad della sessione): qui sotto è `$L`. Nel repo vanno solo ricetta, tavola e misure.

## 0. Prima di cominciare

1. Guarda `Modelli/veicoli_esterni/LEGGIMI.md` e la serie di Daniel Zhabotinsky su Sketchfab: se c'è un'auto con
   forma ed epoca vicine, la strada giusta è aggiungerla a `Modelli/veicoli_esterni.json`, non modellarla. Dillo
   all'utente e fermati.
2. Se il modello vero è ambiguo (più serie, 3 o 5 porte, prima o dopo il restyling), chiedi quale: una domanda.
3. **Due ruote**: il disegno a quattro viste quasi non esiste e gli attrezzi delle carrozzerie non servono. Segui
   `moto-dalle-foto.md`, che dice anche come si fa un motore a vista e quando conviene invece un modello scaricato.
4. Niente marchi veri: nome storpiato come gli altri del gioco, nessuno stemma o scritta del costruttore.

## 1. Riferimenti da internet: senza un buon disegno non si comincia

Il disegno decide il risultato. Con la tavola della 599 da 556 pixel è venuta "veramente brutta" (parole
dell'utente); con quella da 3631 pixel le viste combaciano al millimetro con la scheda tecnica.

- **Disegno** con fianco, davanti, dietro e sopra, tutte alla stessa scala, al tratto o a colori pieni. Minimo
  **250 pixel per metro** (la Mini a 253 px/m è venuta al 95-98%), meglio 600-800. Un disegno a quadretti,
  sfocato o con le viste di scale diverse non basta per "uguale".
- Dove cercare: **getoutlines.com**. La ricerca del sito non si legge da qui: apri l'elenco della marca,
  `https://getoutlines.com/car-blueprints/<marca>` (minuscolo, trattini), e prendi gli indirizzi
  `/blueprints/<id>/<nome-della-pagina>` (senza il nome danno 404). La pagina dice i pixel ("Dimensions") e la
  licenza (CC BY 4.0). Guarda **tutte** le versioni dello stesso modello (anni e allestimenti diversi): la più
  grande spesso è nascosta fra le altre. Altri archivi: the-blueprints.com, drawingdatabase.com.
- **Scheda tecnica** da almeno due fonti **aperte in questa sessione, mai a memoria**: lunghezza, larghezza
  (scrivi se è con o senza paraurti e specchietti), altezza, passo, carreggiate, misura delle gomme, altezza da
  terra, dove sta il motore e quali ruote spingono. Serve a calibrare, a scoprire i disegni sbagliati e a fare
  il sotto. Un numero ricordato male fa "correggere" una vista che era giusta.
- **Foto vere** a tre quarti davanti e dietro, interni, fari, cerchi: per ciò che il disegno non dice.
- Se non c'è un disegno abbastanza grande, **fermati e chiedi all'utente** con le alternative: comprare il
  disegno vettoriale (getoutlines lo vende, sui 15-25 dollari), oppure foto di fianco, davanti e dietro prese da
  lontano (Wikimedia Commons) da raddrizzare e calibrare sulla scheda. Viste generate con l'IA solo come ultima
  scelta e mai da sole: inventano proporzioni.

Regole: disegni e foto restano in `$L`, mai nel repo e mai come texture. Le fonti (URL, autore, licenza) vanno
nel `"fonte"` della tavola e nel docstring della ricetta. Se un sito non si apre o un'immagine non si scarica,
non aggirare il blocco: chiedi all'utente. Ogni file scaricato in una cartella sua, letto con `python3 -I`.

## 2. Calibrare la tavola

`Tools/tavola_disegno.py` (python3 con numpy e pillow) legge il disegno; il formato di `tavola.json` è scritto
in cima al file. Per ogni vista: riquadro, origine, scala in pixel per metro e assi.

1. Guarda il disegno intero, poi ingrandito: `tavola_disegno.py griglia <disegno> <tavola> <vista> <out.png>
   x0 y0 x1 y1 10 1600` fa un ritaglio con la griglia in pixel (righe ogni 10, numeri ogni 50). Per il primo
   giro basta una tavola con solo i riquadri (`"box"`), origine e scala provvisorie.
2. Leggi sulla griglia i punti di calibrazione: terra (sotto le gomme), centro e raggio delle ruote, estremi di
   muso e coda, mezzeria di fronte, dietro e sopra (centro fra due punti simmetrici, non a occhio).
3. Scala: dal passo e dalla lunghezza della scheda, poi **controlla** con diametro delle gomme (dalla misura:
   245/40 R19 → 0,679 m; 5.20-10 → 0,50 m), altezza e larghezza nelle altre viste. Deve tornare la stessa
   scala in tutte le viste entro l'1%. Se una vista è disegnata più grande o schiacciata (succede: sulla Mini
   il dietro era +2,1% e il sopra -4,5% in larghezza) dalle la sua `"scala"` e scrivi nel `"fonte"` quale vista
   comanda. Se il passo non torna con la scheda oltre il 2%, il disegno è di un'altra versione: cercane un altro.
   Prima di schiacciare una vista, **rileggi la scheda**: se lo scarto è su un asse solo, forse stai
   confrontando due misure diverse (scocca e paraurti).
4. Scrivi la tavola in `Modelli/officina/<nome>_tavola.json`.

## 3. Leggere il disegno (e mostrarlo all'utente)

Quattro letture, poi un file solo per la ricetta. `T=Tools/tavola_disegno.py`,
`TAV=Modelli/officina/<nome>_tavola.json`.

1. **Contorni**: `python3 $T contorni <disegno> $TAV $L/contorni.json $L/c` dà, in metri, il profilo di sopra e
   di sotto del fianco (gomme tolte), la mezza larghezza da sopra, da davanti e da dietro, più un'immagine per
   vista col contorno colorato sopra il disegno. **Guarda le immagini**: quote, scritte, stemmi e specchietti
   finiscono nel contorno se non li togli (`togli`, `ponti`); lo sfondo chiuso sotto l'auto fra le gomme va
   dato con `semi` in **ogni** vista (senza, la coincidenza del punto 5 scende di 8-9 punti). Si sistema la
   tavola, non il risultato a mano.
2. **Inventario delle linee**: guarda ogni vista ingrandita e scrivi l'elenco di **tutte** le linee, col tipo:
   - pieghe e spigoli della lamiera (cresta del parafango, spalla, cintura, linea bassa della fiancata);
   - bordi fra pezzi (fessure di portiere, cofano, baule, paraurti, sportellino del serbatoio, cuciture);
   - contorni di parti (vetri, fari, fanali, griglie, prese d'aria, maniglie, specchietti, spoiler, scarichi);
   - per ognuna, in quali viste si vede. Una linea vista in due viste dà la sua posizione nello spazio.
3. **Linee**: `python3 $T linee <disegno> $TAV $L/guide.json $L/linee.json $L/l`. In `guide.json` pochi punti
   di guida per linea (letti sulla griglia, ogni 100-150 px e vicino agli incroci): l'attrezzo segue il tratto
   vero fra un punto e l'altro, come il lazo magnetico. Se nell'immagine di controllo la linea salta su una
   vicina, aggiungi un punto di guida lì.
4. **Vetri**: `python3 $T vetri <disegno> $TAV $L/semi.json $L/vetri.json $L/v`, con un punto dentro ogni vetro
   (`{"parabrezza": ["fronte", px, py], "porta": ["fianco", px, py], ...}`). Esce l'inviluppo convesso della
   zona bianca: volante e poggiatesta disegnati dentro il vetro non fanno tacche. Se un tergicristallo o un
   montantino spezza il vetro in più zone, più semi: `["fronte", [[px, py], [px, py]]]`.
5. **Misure a mano** in `$L/misure.json`, lette sulla griglia: `ruote` e `archi` (centro e raggio), `muso` e
   `coda` (fari, frecce, fanali, griglia, targhe, paraurti), `fianco_dettagli` (maniglie, specchietti). Lo
   schema è quello di `Modelli/officina/austena_mignon_disegno.json`.
   **Muso e coda si leggono in metri e in tre viste**: `python3 $T metri <disegno> $TAV fianco $L/muso_f.png
   <y0> <z0> <y1> <z1>` (lo stesso con `fronte` e `sopra`) dà il ritaglio ingrandito con una riga ogni 5 cm.
   Di fianco scrivi **dove sta la lamiera** (`faccia_y`) e, una per una, le cose che ne sporgono con la loro
   quota: labbro del cofano, anello e vetro dei fari (sono a cupola), paraurti e rostri, la gonna sotto il
   paraurti che gira indietro. Un muso fatto come una faccia piatta con i fari incollati sembra un giocattolo
   anche se le sagome tornano (ricetta di esempio: il muso di `cosacca_79.py`).
6. `python3 $T raccogli $TAV $L/contorni.json $L/linee.json $L/vetri.json Modelli/officina/<nome>_disegno.json
   $L/misure.json`: il file che la ricetta apre con `kit.Disegno`.
7. Manda all'utente **un'immagine** con contorni e linee tracciate sopra il disegno prima di modellare
   (`python3 $T foglio $L/letture.png 2 $L/l_fianco.png $L/l_fronte.png ...`).

Cosa il disegno sbaglia o nasconde, e cosa non rifare: `attrezzi.md`, "Leggere il disegno".

## 4. Modellare

Segui "Officina" in `veicoli-stile.md`: ricetta `Modelli/officina/<nome>.py` con `kit.py`, pezzi coi nomi della
serie, vernice `<nome>_Bodymat` bianca, luci e interni dagli atlanti comuni, ruote dalla raccolta di cerchi.
**Leggi `attrezzi.md`** prima di scrivere: ha gli attrezzi, l'ordine dei passi e gli errori già fatti.

**Il metodo dipende dalla forma:**
- **Mezzi squadrati** (Ape, furgoni, camion, trattori): carrozzeria ad anelli orizzontali,
  `kit.scafo_ad_anelli`, un anello per quota (esempio: `Modelli/officina/ape50.py`, combacia al 95-97%).
- **Auto**: gli anelli orizzontali **non** funzionano (599 bocciata). La carrozzeria va costruita **a sezioni
  che passano per le linee** del punto 3 (`kit.scafo_a_binari`): le linee lunghe (mezzeria, bordo alto di cofano,
  montanti e tetto, cintura, larghezza massima, fondo delle porte, soglia, bordo del fondo) sono i "binari"; a
  ogni stazione lungo l'auto la sezione passa per i punti dei binari, morbida fra un binario e l'altro e a
  spigolo dove il disegno ha una piega. **Parti dalla ricetta più vicina e cambia le misure**:
  `austena_mignon.py` (due volumi, tonda; è l'esempio pulito che usa i pezzi comuni del kit),
  `cosacca_79.py` (tre volumi, squadrata, motore dietro, passaruota non tondi) o `lancetta_epsilon.py` (due
  volumi, squadrata, parafanghi allargati).
- **Auto tonde degli anni '50-'60** (500, 600, maggiolini): se nel disegno una piega o una cucitura corre sui fianchi
  **e gira attorno a muso e coda**, le sezioni lì si schiacciano. Carrozzeria a maglia, `kit.scafo_a_maglia`: anelli
  chiusi che fanno il giro dell'auto, uno per ogni linea che gira, e colonne lungo le linee che salgono (esempio:
  `fiet_cinquino.py`, combacia al 95-97%).

L'ordine, per tutti:
1. **Blocco della carrozzeria e controllo subito** (punto 5) prima dei dettagli. Mostra il blocco all'utente.
2. **Passaruota**, **vetri**, poi **ogni linea dell'inventario** come geometria: le pieghe sono spigoli, le
   fessure solchi col fondo scuro, prese d'aria e griglie incavi scuri, cuciture e listelli fasce in rilievo,
   fari e fanali pezzi di luce sull'atlante, con la cornice.
3. **Pezzi a parte** quello che nel disegno sta fuori dalla carrozzeria: paraurti, specchietti, spoiler,
   maniglie, cerniere, tergicristalli, cassoni.
4. **Interni** (sedili, cruscotto, volante, leva: si vedono dai vetri), **guscio interno** e **sotto**
   (`kit.sottoscocca`: pianale, assali, scarico, coppa; si vede quando l'auto si ribalta).
5. **Triangoli**: la serie fa carrozzeria 1.500-2.800 (più 5.000-7.000 di dettagli della scocca), ruote
   900-1.150 l'una, in tutto 13.000-26.000. Prima la fedeltà: se le linee lo chiedono la carrozzeria può
   arrivare a 1,5 volte la serie; oltre, togli sezioni dove la forma è dritta, mai le linee. Il convertitore
   riduce ruote, interni e sotto; carrozzeria, paraurti, fanali e specchietti mai.

## 5. Controllo sui disegni (obbligatorio, a giri)

Un giro è questo, e si rifà a ogni modifica della ricetta (un minuto):

```bash
blender -b --python Modelli/officina/<nome>.py -- $L/m          # .blend, triangoli e zip di prova in $L/m
python3 Tools/tavola_disegno.py confronta <disegno> Modelli/officina/<nome>_tavola.json \
        $L/m/<nome>_triangoli.npz $L/m/cf                       # percentuali e cf_tutte.png
V="blender -b $L/m/<nome>.blend --python Tools/officina_viste.py --"
$V eevee $L/m/e av,di,fianco,muso,coda,vetro,sotto              # render con sole e ombre
$V orto $L/m/o_fianco.png fianco                                # viste dritte senza riflessi (anche fronte, dietro, sopra)
$V conta                                                        # triangoli pezzo per pezzo
```

1. **Sagome** (`confronta`): grigio coincide, rosso solo modello, blu solo disegno. Obiettivo: **95% di fianco,
   92% nelle altre viste**. Misure entro l'1% della scheda, assi entro 1 cm.
2. **Linee**: gli spigoli e i bordi dei pezzi, sopra il disegno (`tavola_disegno.py sovrapponi`): ogni linea
   dell'inventario deve cadere sulla sua entro 1 cm. Guarda zona per zona, ingrandito.
3. **Apri e guarda ogni PNG.** Sempre: l'abitacolo dal parabrezza (`vetro`: lamiera in tinta vista da dentro
   vuol dire guscio mancante), il bordo basso di muso e coda, i fari da vicino (`orto ... fronte <x> <z> 0.6`),
   **muso e coda dritti accanto al ritaglio del disegno** (`orto` di fronte e di fianco con lo stesso
   riquadro del ritaglio `metri`, uniti con `foglio`: le percentuali delle sagome lì non vedono niente),
   la fascia sotto le porte, il sotto. Una macchia che non capisci: `$V pezzi $L/m/pezzi.png <vista>` dà un
   colore per pezzo e l'elenco; la vista `orto` dice se è geometria o un riflesso di EEVEE.
4. Correggi misure e ricetta, non il modello a mano, e ripeti. **Larghezze**: la vista da sopra dà la larghezza
   **massima** a ogni y (minigonne, parafanghi allargati, paraurti alle estremità), non quella della portiera:
   la fiancata si legge da davanti e da dietro. **Altezze**: cofano e muso si controllano anche da davanti.
5. Poi i controlli della skill del repo: foglio di confronto con la `406` e due vicini della serie (stessa
   inquadratura e luce), ogni PNG aperto e guardato. Se accanto alla `406` sembra più povero o più spigoloso,
   non è finito. Il metro di paragone è solo la serie scaricata, non i mezzi di `Modelli/veicoli.py`.

Dopo tre giri, se una zona non torna, dillo all'utente con l'immagine invece di nasconderla.

## 6. Banco di prova del metodo

Un metodo nuovo (o cambiato) si prova su un'auto che **c'è già** nella serie, rifatta da zero **solo dai
riferimenti trovati su internet** (punti 1-5), come se fosse nuova. Il modello scaricato **non si guarda mentre
si lavora** (al più l'anteprima `Docs/Salento/veicoli_esterni.png` per capire che auto è): serve alla fine,

```bash
blender -b --python Tools/confronta_modelli.py -- $L/m/<nome>_officina.zip -Y \
        Modelli/veicoli_esterni/<serie>.zip <muso> $L/cfr
```

(`<muso>`: il campo `"muso"` della voce in `veicoli_esterni.json`; se manca prova +X e -Y e tieni quello che
dà il passo uguale e la sagoma di fianco più alta). Dà sagome sovrapposte,
distanza fra le superfici, render delle due auto con la stessa luce, triangoli pezzo per pezzo e, in
`confronto.json`, lo scarto diviso per zona (`zone`) e le stesse misure prese nello stesso punto (`misure_m`).
Obiettivo: sagome ≥ 95%, mediana delle distanze ≤ 1 cm, almeno l'80% della superficie entro 3 cm.

**La serie non è la verità.** Anche i modelli scaricati hanno misure sbagliate (cofani e tetti bassi di 8-11 cm,
gomme piccole, allestimenti diversi dal disegno). Dove le due auto non vanno d'accordo, decidi con la scheda tecnica e le foto
chi ha ragione prima di cambiare la ricetta: lo scarto che viene dalla serie non si insegue.

Risultati dei giri fatti e cosa hanno insegnato: `banchi-di-prova.md`. Aggiungi lì ogni giro nuovo.

## 7. Livrea

La tavola trovata online serve per colori, bande e posizioni. La livrea si fa col metodo del progetto:
viste piatte con `Tools/livree_viste.py`, un foglio solo all'utente insieme alla tavola di riferimento, lui lo fa
dipingere, poi `Tools/livree_ritaglia.py` e il campo `"livrea": {"dipinto": ...}` nel JSON. Mai scritte disegnate
nella texture della carrozzeria e mai l'immagine scaricata usata come texture.

## 8. Consegna

- Solo quando il mezzo entra nel gioco: `blender -b --python Modelli/officina/<nome>.py` (senza cartella) scrive
  la zip in `Modelli/veicoli_esterni/`; voce in `Modelli/veicoli_esterni.json` con `"autore": "GTA-Galatina"`,
  poi `veicoli_esterni.py -- <id>` e l'anteprima. Un banco di prova non si consegna: la zip resta in `$L`.
- **Sportelli**: la ricetta disegna solo il solco della portiera e la lascia attaccata alla scocca; il deflettore prende
  lo stesso nome del vetro della porta. La linea del taglio si legge sul mezzo convertito con
  `Tools/linea_sportelli.py` e va in `Modelli/sportelli.json`: metodo in `salento-modelli-3d/sportelli.md`.
- **Guarda l'FBX, non solo il `.blend`**: importa `Veicoli/<id>.fbx` accanto a `406.fbx`, tre quarti davanti e
  dietro e uno sportello aperto. Quello è il mezzo che vede il giocatore.
- In Unity non serve un menu: l'FBX in `Assets/Salento/Resources/Salento/Veicoli/<id>.fbx` viene importato da
  solo e il gioco lo carica per id. Di' chiaramente se non hai potuto provare in gioco.
- Aggiorna `Docs/Salento/COSA_CE.md` ("Modelli 3D") e il numero dei veicoli nel `README.md` nello stesso commit se il mezzo si vede in gioco; lancia `Tools/validate_salento.py`.
- All'utente: **un'immagine sola** con il mezzo accanto alla `406` (o all'auto della serie, nel banco di prova),
  la sovrapposizione col disegno (`cf_tutte.png`) e due righe su cosa hai dovuto stimare.
