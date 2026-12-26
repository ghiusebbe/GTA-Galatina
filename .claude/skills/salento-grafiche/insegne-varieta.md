# Fare insegne tutte diverse (il metodo)

Nato quando l'utente, davanti a 54 insegne pulite e leggibili, ha detto due volte «ci vorrebbe più varietà di stile». Erano tutte lo stesso
disegno: rettangolo con cornice, figura a sinistra, nome a destra, motto sotto. Cambiare colori, legno e caratteri **non conta**: da lontano si
vede la sagoma. La varietà si decide prima di disegnare, scegliendo **che cosa è** l'insegna.

## 0. Prima il nome: semplice, e deve voler dire qualcosa

Regole dell'utente, dalle sue correzioni:

- **Cognomi, nomi di persona e marche si storpiano** di una lettera: Moscara → Moscarda, Nils → Nirs, Leonardo → Leonaldo.
- **Il dialetto va bene**: Maggio → Maggiu, Salento → Salentu, da Mimmo → da Mimmu.
- **Le parole comuni si scrivono giuste**: «La Penisora», «Il Gerato», «Della Sdazione» sembrano errori. Se il nome ce l'hanno in tanti si tiene com'è (Bar della Stazione, La Lampara,
  Caffè della Libertà). Se invece è particolare, e quindi riconoscibile, si cambia una parola con un'altra vera e vicina: La Tipografia → La Stamperia, Fontana Greca → Pozzo Greco, Take Off → Decollo.
- **Niente battute al posto del nome.** Provate (Pescheria Aprile, Scarpe Diem, Bar del Treno Perso, Gozzoviglia) e bocciate. La fantasia va nel disegno, non nel nome.
- Una parola rara ma vera non è un errore: «porticciuolo» esiste. Nel dubbio si cerca sul vocabolario prima di cambiarla.

- I nomi con `ispirato_a` ma **senza** `"fonte": "overture"` in `Tools/negozi_<paese>.json` li ha fatti un programma (`negozi_auto.py`). Quelli dei paesi che ci sono già sono stati riletti tutti;
  in un paese nuovo vanno riletti subito, uno per uno: lettere scambiate nelle parole, e articoli sbagliati («Il Scoglio», «La Zuccherino Vita»).
- Si cambia in due file: `titolo`, `nome`, `motto` in `Tools/negozi_<paese>.json` e `name`, `signNome`, `signTitolo`, `signMotto` in `Resources/Salento/negozi.json`.
  **L'`id` non si tocca**: è il nome del file dell'insegna, e nessuno lo legge.
- Tanti nomi da cambiare insieme: prima se ne mostrano all'utente cinque o sei, poi si fa il resto.

## 1. Scegliere l'idea: una riga per negozio, prima di scrivere codice

Scrivi l'elenco dei negozi del giro e accanto a ognuno una riga: «che oggetto è» oppure «con che tecnica è fatta». Poi rileggi l'elenco in colonna:

- la stessa idea compare **una volta sola** in tutto il gioco (guarda `Docs/Salento/anteprime/insegne.jpg` e la tabella sotto; le idee già pensate sono dopo la tabella);
- al massimo **un terzo** può essere una targa rettangolare, e sono quelle dove è giusto: lapide di marmo, targa di via, maiolica;
- due insegne dello stesso paese, o dello stesso mestiere, non hanno la stessa sagoma: se il primo panificio è un filone, il secondo è la pala del forno;
- «una lettera per oggetto» (panni, palle di Natale, casette) funziona solo con nomi corti, e non più di uno su otto.

Da dove viene l'idea, in quest'ordine:

1. **Il nome preso alla lettera.** Lungimirante è un cannocchiale, Positano il bucato sul filo, Dafni senza Cloe due cornici di cui una vuota, Natare le palle di Natale.
   Se il nome ha una battuta, la battuta è il disegno (Pesce Fresco da Amletu: è rimasta la lisca, con la corona).
2. **L'attrezzo del mestiere**, enorme: mannaia, pala del forno, gruccia, padella, brugola.
3. **Quello che vende**: pasticciotto, cono, sigaro, scarpa, pinsa.
4. **Un posto**: castello, tempio, portico, bocca del forno, dune.
5. **Una tecnica**, se il nome non dice niente: vedi la tabella.

| Famiglia | Già fatte (non rifarle uguali) |
|---|---|
| L'insegna è l'oggetto | pesce spada, sgombro, lisca, gozzo, filone, pinsa, pasticciotto, ghiacciolo, cono, formaggio-casa, occhiali, cannocchiale, bottiglia col messaggio, botte, mannaia, padella, pala del forno, calderone, sigaro, scarpa, gruccia, testiera del letto, sottomarino, musicassetta, tavola da surf, smeraldo, cappello, fioriera, matita, morsetto, libro aperto, tartaruga-valigia, tappeto volante, mattarello, tovaglia col piatto, pezzo di strada, balla di paglia, graticola, chiave di casa, macchina fotografica, rullino, foglia, osso, panzerotto, cialda con la crema, cannolo, tappo col cavatappi, cartellino del prezzo, carrello, bilanciere, vasca da bagno, torta a piani, cassetta di frutta, campana del cameriere, molletta da bucato, cofanetto con l'anello, tarallo, scatola di fiammiferi, rocchetto di filo, stadera, conchiglia, boccetta di profumo, coppa di gelato, cappello coi baffi del cuoco, televisore, cornetto, macinapepe, spazzola, annaffiatoio, tazza da cappuccino, segnavento, pennello con la pennellata, hamburger, salvadanaio, lampada magica, pipa col fumo, cartella della tombola, divano, maglia a righe, scatoletta di sardine, peperoncino, treccia, vaschetta di fritto, biglietto del treno, phon, ventaglio, ombrellone, tavolozza, stilografica, bicicletta, borsetta, bustina di camomilla, mezza roulette, cornice dorata, mensola della dispensa, orologio a cucù, tronco col cuore inciso, megafono, pettine, caramella incartata, carota, torta con la tasca da pasticciere, calzino steso, rubinetto, foglio timbrato, motorino col cassone, interruttore, lampadario, fetta d'anguria, coltellino multiuso, sacco di caffè, lente d'ingrandimento, stereo portatile, freccia nel bersaglio, tastiera del computer, fisarmonica, cartolina, cuscino, scontrino, lampadina, urna con la scheda, spina e presa, pallottoliere, bistecca, àncora col nastro, microfono, tamburo, skateboard, giornale arrotolato, scatola delle uova, sportello del frigo con le calamite, cartone del latte, corona, cravatta, limone, telaio, tagliere, mascara, contachilometri, racchetta, ananas, chiave inglese con gli ingranaggi, scarpetta da ballo, paravento, cappello da giullare, armadio aperto, panettone con la sciarpa, elmo col pennacchio, forziere, diploma col tocco, cattedra, mappa piegata (la O è il segnaposto), valigia con gli adesivi, puntaspilli a pomodoro, lucchetto a combinazione, bussola, tasca dei jeans, orologio da polso, calendario a strappo, bomba con la miccia di salsicce, fornello a gas, sassi impilati, rossetto con la strisciata, cassa stampigliata, disco che esce dalla copertina, boccia dei pesci |
| Un animale (o un tipo) lungo quanto l'insegna | tigre, panda, granchio, formiche con la fetta di pizza, giraffa sotto l'acacia, delfino, coccodrillo, gallina coi baffi, lucertola sul muretto, polpo, balena, bassotto col gatto sopra, gatto dietro il bordo, toro con la maschera da sub, riccio di mare, testa di robot, Medusa coi bigodini, pappagallo al telefono, dinosauro, lupo che ulula alla luna, carlino con l'aureola, lepre, farfalla, ragno sulla tela, sarcofago coricato, naso coi baffi, maiale tirato dai due lati, ranocchio coronato, gambero col boccale |
| Una scena | treno e vagone, cammello sulle dune, onde di legno, sole a raggiera, vite con le radici, rete da pesca, bandiera al vento, vela sul pennone, nuvola col sole, Vesuvio al pomodoro, manica a vento, orsi dietro la focaccia, spiedo sul fuoco, sbarra di frontiera col cartello, girandola, fumetto con le orecchie, ghirlanda di bacche, filobus, pontile, porta di calcio, legni portati dal mare, angolo del ring, spartito con le note, tavola appesa a una catena sola, canna da pesca con lo scarpone, bolide con la caffettiera alla guida, semaforo, spaccato della terra, catasta di legna, linea dell'autobus, bocca coi denti, pecora con la cannuccia, muso d'auto coi fanali, fiamme dell'inferno col forcone, telefoni sempre più vecchi, nave romana, dirigibile fra le nuvole, bancarella senza tenda, città fatta di barattoli e bottiglie, pianeta con l'anello, razzo in partenza, Italia coricata, macchina degli sposi, palla da discoteca, cometa, scacchiera apparecchiata, monte col sole rosso, laghi dentro gli occhiali, macchina volante di Leonardo, sette cappelli e la mela, nave carica di un panino, airone fra le canne |
| Un edificio | castello, tempio, portico, bocca del forno, casette giocattolo, chalet coi gerani, sipario di teatro, balaustra coi vasi, guglie barocche, tendone del circo, chiosco, scalone, ingresso liberty della metropolitana, arco di pietra coi grappoli, saracinesca alzata a metà, castello di sabbia, Colosseo con la mozzarella, casa col tetto di taralli |
| Una lettera per oggetto | dadi esagonali, piatti di ceramica, panni stesi, palle di Natale, ciondoli, casette, blocchetti da stampa, cocci di vaso, barattoli, dorsi di libri, buste della spesa, lingotti, gradini, luci del semaforo, foglietti attaccati (una sillaba l'uno), biscotti morsicati, cubi di legno, anelli del bruco, batuffoli di cotone |
| Lettere sole sul muro | Kòriandolo, Vossignoria, Petalo (la O è il fiore), Saromi (la O è un occhio), Molo63 (le O sono salvagenti), Palmieli, Magrio col metro da sarta, UVS (la V è una cerniera), Pilastri (le I sono colonne), Orobella (palloncini), Familia (le lettere hanno occhi e cappelli), Tuttocento (le O sono monete), Fabio Er (tagliato a metà dalle forbici), Acca Muta (la H ha il cerotto), Rooftop (in piedi sul tetto, col gatto) |
| Una tecnica | luminarie, neon tagliato attorno al nome, mosaico, led a punti, palette delle partenze, lavagna, etichetta di stoffa, giornale, carta nautica, manifesto scrostato, lamiera traforata, freccia con le lampadine, stuoia di canne, vetrata a piombo, scoppio da volantino, quattro contorni anni Settanta uno dentro l'altro, scarabocchio a pastello, lettere ritagliate dai giornali, omini di carta tagliati con le forbici, tabella dell'oculista, icona a quadretti in una finestra da computer, nome scritto con una stringa da scarpe |
| A bandiera (sporge dal muro) | barba, accendino, paletta del capostazione, scudo coi leoni, lampara, stemma, padella, pacco regalo, albero, cartellone del cantastorie, boccale, campana, portone, orologio della stazione, fiasco impagliato, volpe |

Ancora libere, senza un negozio: chitarra, cassetta della posta, cassapanca, dado da gioco, ruota del mulino, targa smaltata bombata, insegna di latta pubblicitaria,
etichetta di vino, bilancia a due piatti, gabbietta, rastrelliera, aquilone, mongolfiera, carta da gioco, macchina da cucire, puntina e bacheca,
stendipanni, ferro di cavallo, zucca, melone, medaglia.

### Catene: prima loro

Un marchio con più sedi si disegna **una volta sola** e `insegne_installa.py` copia l'insegna in tutte le altre: è il lavoro che rende di più. Quante sedi ha ognuno,
dove sono e quali mancano sta in `Docs/Salento/INSEGNE.md` («Catene e negozi con più sedi»), che si rifà da solo.

- L'elenco dei marchi è `Tools/sorgenti/insegne/catene.json`: `catene` (nome, titolo ed eventuali `mestieri`) e `omonimi` (stesso nome ma negozi diversi: Bar Centrale). Se
  `insegne_elenco.py` avvisa di un nome ripetuto che non è in nessuno dei due, mettilo in quello giusto.
- **Tutte le sedi hanno lo stesso `titolo`**, storpiato allo stesso modo: si cambia sia in `negozi_<paese>.json` sia in `negozi.json`.
- L'altezza della tela la decide il **muro più basso** fra tutte le sedi (`insegne_prove.py muri` con gli id di tutte).
- L'idea viene dal nome storpiato, non dal marchio: niente colori, caratteri o simbolo dell'insegna vera.

### Idee già pensate per i prossimi giri

Trovate leggendo i nomi, ancora da disegnare: si parte da qui. Chi ne disegna una la toglie da questo elenco e la mette nella tabella.

| Paese | Negozio → idea |
|---|---|
| Marchi con una sede sola | McRonald's → fattoria; Vecchio West → cactus col cappello; Foot Docker → piede sul molo; Sephola → seppia; Thon → tonno; Penna Market → penna d'oca nel carrello; La Feltrinello → pennarello; Giunti al Puntino → tubi giuntati; Goldenboint → cane golden; Geix → geco; Napabijri → pinguino; Timbelland → boscaiolo; Original Marinai → berretto da marinaio; Súper Omega → mantello; Kika Milano → Duomo col rossetto; Euronix → banconota; Giocoleria → clave in aria; Todos → toro da rodeo |
| Lecce | Laboratorio dell'Artigianato → cassetta degli attrezzi; Putea del Piccolo Artigiano → cavallo a dondolo; Yuma Izakaya → tenda di stoffa e lanterne |
| Maglie, Melpignano | Vecchia Via di Mezzo → palo con le frecce; Mieru e Meraviglia → calice rovesciato con la macchia; Del Palco → palco coi fari; Tucson → porte del saloon |
| Gallipoli | Antico Ingrosso → carretto; Blanc Cafe → paralume |
| Tricase, Corsano | Beta → suola di scarpa; Superstudio → foto istantanee; Hi Tech → microchip; Del Viale → viale alberato; Biuti & Stail → boccetta di smalto |
| Otranto, Castro, Leuca | Arbor Vitae → albero della vita; Varpan → tostapane; La Chianchetta → lastricato di chianche |
| Soleto, Cutrofiano, Corigliano | Schin → tubetto di crema; Divini Vini → ali e aureola |
| Casarano, Ugento, Torre San Giovanni | Numero 3 → palla da biliardo e stecca; In Cattedrale → rosone; Nauticus → timone |
| Porto Cesareo, San Cataldo | Claudietta → specchio da camerino; Sisters Wash → due lavatrici; Tarandini → salsicce in fila |
| Salice, Aradeo | Disinfolab → floppy; La Cucina → mestoli appesi; Silver → cucchiaino; Anno Uno → dolmen; La Puccia Carda → guanto da forno |
| Tuglie, Santa Maria, San Foca | La Ricreazione → astuccio; La Caffetteria → macchina dell'espresso; Birrette → cassa di birra; Da Rida → striscia a fumetti; Cuncetta → grembiule |

## 2. Le misure del gioco

- Larghezza fissa **3,2 m**, centro a 3,1 m da terra; l'altezza segue l'immagine. `scena(tela=(3.2, h))`: h da 1,0 a 1,5.
- Sotto **-0,55** c'è la tenda: resta vuoto. In alto fino a +0,72.
- Muro sotto i 4 m: h al massimo 1,1. A bandiera: 0,9 × 1,0 m al massimo, muro libero 3,1 m a sinistra e alto 4 m. Lo dice
  `python3 Tools/insegne_prove.py muri <id...>`.
- **Il nome è la cosa più grossa**: lettere alte almeno 0,25 m (0,20 se sono due righe). L'oggetto deve essere lungo e basso apposta per farcelo stare:
  si corica (cono, bottiglia, cannocchiale, sigaro) invece di rimpicciolire la scritta.
- **Il motto è quello di `negozi_<paese>.json`**, alto 0,08-0,11 m. Se sull'oggetto non c'è posto va su una tavoletta o una pillola sotto (`rett(w, .17, .085)`).
- Lettere senza fondo: il muro può essere bianco, giallo o rosa. Colore scuro o molto pieno, stile `"scatola"`, oppure `contorno` crema di 26-34 mm.

## 3. Costruire la sagoma

| Che cosa serve | Attrezzo |
|---|---|
| Forma morbida (scarpa, pala, sigaro, testa di pesce) | `curva([punti])`: passa per tutti i punti, ne bastano 8-18. Aperta con `curva(p, False)` (rami, lische) |
| Forma con una formula (vela, botte, bandiera) | bordo di sopra e di sotto con la stessa funzione: `[(x, f(x)) ...] + [(x, g(x)) ...][::-1]` |
| Pannello di qualsiasi forma con cornice e filetto | `sagoma(anelli, colore, bordo, filo)`, che dà anche la quota `z` per le scritte |
| Unire, allargare, stringere, mordere | `margine(anelli, metri, tondo, unione=True, meno=[...])`; `tondo` 0,01-0,03 toglie le punte |
| Lampadine, perle, borchie, acini | `lampadine(punti, materiale, z, raggio)`; punti a passo costante con `lungo(sagoma, passo)` |
| Tubi, corde, manici, neon | `tubi([linee], materiale, z, raggio)`; code, tentacoli, corna e rami che si assottigliano: `fine=.2` |
| Animale lungo, coi pezzi attaccati al bordo | `da_a(corpo, x)` in `insegne_paesi.py` dà il bordo di sotto e di sopra a quella x: creste, macchie, pance e fasce ci si appoggiano |
| Scritta che segue un'onda o un arco | `testo(..., piega=lambda x, y: (x, y + onda(x)))`, `arco(r)`, `pancia(mezza, k)` |
| Una lettera per oggetto | `lettera(c, font, x, y, z, alt, mat, stile, contorno=...)`, dentro un `for` |
| Nome a lettere staccate, storte o con un oggetto al posto di una lettera | `in_fila(parola, font, larg, alt, vuoto, {"O": mezza larghezza})` dà posto e misura di ognuna; mai calcolarlo a mano |
| Motto su una pillola, nome in corona attorno a un tondo, tacche in fila | `pillola`, `corona`, `tonda`, `passi` in `insegne_paesi.py` |
| Vasi, campane, colonne | `specchia(metà destra)`; `sposta` e `gira` per metterli a posto; `cuciture(sagoma, ...)` per stoffa e pelle |
| Mosaico, fiori, onde | `mosaico`, `fiore`, `onde` |
| Caso ripetibile (codette, crepe, mattoni) | `random.Random(numero)`, mai `random` da solo: l'insegna deve venire uguale ogni volta |

- Una costa o un confine si fanno dalle coordinate vere (longitudine × 0,737), non a occhio: la «penisola» a occhio sembrava un fagiolo.
- Le figure di game-icons vanno bene come **particolare** (il cammello, la corona), non come soggetto accanto al nome: è lì che si torna alla targa.
  Se dentro la figura si vede il muro, dare `fondo`.
- Tre piani di profondità bastano: dietro (z negativa o zero), corpo, scritte. L'ombra portata fa il resto.

## 4. Gli errori che ricapitano

| Si vede | Perché | Rimedio |
|---|---|---|
| Chiazze **nere** dove due pezzi si toccano | due forme alla stessa quota si sovrappongono | una quota diversa per ognuna: `z + .0025 * i` |
| Un pezzo o una scritta **non c'è** | sta dentro il corpo | la cima di `forma` è `z + alto + 2 * smusso`: la scritta parte 0,5-1 mm sopra |
| Spigoli che **schizzano** | smusso più largo della punta | `margine(sagoma, 0, tondo)` prima, o smusso più piccolo; lo trova `schegge` |
| Macchie nere fra una lettera e l'altra | i contorni si toccano | `in_fila` con `vuoto` almeno doppio del contorno |
| Pezzo tagliato al bordo | `curva` esce dai punti dati, fino al 10% | tenersi a ±1,45, o aggiungere un punto sul lato dritto |
| Metallo **nero** in un punto piccolo | riflette il vuoto | metallo 0,2-0,3 invece di 1 |
| Scritta mangiata dalla vernice scrostata | `scrosta` sulle lettere | `scrosta` solo sul fondo |
| Solchi fra due pezzi (doghe, denti, tasti) che **non si vedono** | lo smusso allarga il pezzo: due strisce accostate si coprono | farle più strette di due smussi più il solco |
| Una linea chiusa di `tubi` con un taglietto, o una toppa nera | i capi non coincidono, o si sovrappongono | il primo e l'ultimo punto devono essere **uguali**: allora `tubi` chiude l'anello da solo |
| Un corpo che finisce **davanti** al nome o al motto | il corpo bombato è più alto della targhetta | la targhetta parte sopra la cima del corpo, non dalla parete |
| Il disegno **sembra un'altra cosa** (vapore = coscia di pollo, macchina volante = insetto) | manca il pezzo che lo spiega | guardare la prova come se non si sapesse cos'è; aggiungere il dettaglio che toglie il dubbio (gli sbuffi tondi, l'omino che pedala) |
| Parole attaccate | una lettera per oggetto senza stacco | 8-10 cm fra una parola e l'altra, con dentro qualcosa (alberelli, stelle) |

## 5. Il giro completo

```bash
python3 Tools/insegne_elenco.py <paese> 6                                   # che cosa conviene fare
python3 Tools/insegne_prove.py muri <id...>                                 # quanto può essere alta, se può sporgere
#   scrivi le funzioni in Tools/insegne_paesi.py (a Galatina insegne_galatina.py), una trentina alla volta
python3 Tools/insegne_prove.py disegna <scratchpad>/prova --prova <id...>   # 10 s l'una: guarda foglio.png TUTTO INSIEME
#   correggi, e rifai solo quelle corrette, finché il foglio non ha difetti
python3 Tools/insegne_prove.py schegge <id...>                              # deve dire "nessuna scheggia"
python3 Tools/insegne_prove.py disegna <scratchpad>/finali <id...>          # in sottofondo: 15-30 s l'una con quattro gruppi
python3 Tools/insegne_prove.py foglio <scratchpad>/finali <file.png> --piccole <id...>   # il nome si legge a 250 px?
python3 Tools/insegne_installa.py <scratchpad>/finali <id...>               # con gli id sostituisce anche quelle che ci sono già
```

- Il foglio si guarda **due volte**: una per i difetti, una a occhi socchiusi per la varietà. Se due vicine hanno la stessa sagoma, una si rifà.
- Un'insegna che diventa a bandiera cambia nome (`<id>_bandiera`): il vecchio `<id>.png` lo toglie da solo `insegne_installa.py`.
- Una figura nuova va in `Tools/sorgenti/insegne/LEGGIMI.md`; una che nessuno usa più si toglie.
- Alla fine aggiorna la tabella delle idee già usate qui sopra.
- All'utente si manda il foglio **senza gli id**, prima e dopo se sono rifatte, e si dice che nel gioco non si sono ancora viste.
