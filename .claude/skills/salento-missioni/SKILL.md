---
name: salento-missioni
description: Scrivere, modificare o controllare missioni, dialoghi e storia di Salento Stories (file JSON in Resources/Salento/missions, dialetto salentino con traduzione). Usala quando l'utente chiede una missione nuova o secondaria, di cambiare dialoghi, personaggi o capitoli, o di bilanciare tempi e difficoltà.
---

# Missioni e storia

Le missioni sono dati, non codice: un file JSON per missione in `Assets/Salento/Resources/Salento/missions/`,
letto da `Assets/Salento/Scripts/Missions/MissionManager.cs`. Il formato completo e i tipi di passo sono in
`Docs/Salento/MISSIONI.md`; trama, personaggi e tono in `Docs/Salento/STORIA.md`. Leggili prima di scrivere.

## Regole della storia

- **Tono**: storia originale sul tarantismo come metafora (i debiti e i favori di Scrascia, la cura della comunità).
  La metafora non si dice mai in una battuta. Per trama, svolte e finale usa la skill **salento-storia**.
  Tradizioni, santi e feste sono lo sfondo e la cura, **mai da prendere in giro**.
- **Dialetto + `it`**: ogni battuta in salentino ha la traduzione nel campo `it`. Il dialetto cambia da paese a paese
  (Galatina ≠ Lecce ≠ Gallipoli; griko nella Grecìa): per scriverlo usa la skill **salento-dialetto**.
- **Niente persone o clan reali**; luoghi pubblici veri sì, attività commerciali sempre inventate.
- Battute brevi (una o due frasi), da sottotitolo: chi parla si capisce dal campo `speaker`.
- Dopo aver scritto o cambiato dei dialoghi, ripassali con la skill **salento-dialoghi** (battute troppo scritte, spiegoni, chiuse a effetto).

## Come si costruisce una missione

1. Storia: `id` = `c<capitolo>_<nn>_<nome>`, `requires` collega la missione alla precedente.
   Secondarie: `id` = `s_<paese>_<nome>`, `chapter: 0`, `requires: ["c1_01_lu_ritornu"]` (si sbloccano dopo la prima).
   `startPoi` è un luogo di `world.json`. Un JSON nuovo non ha bisogno del `.meta`: lo crea Unity.
2. Struttura tipica: `setHour` (se conta l'ora) → `spawnPeds`/`spawnVehicle` → `dialogue` → obiettivo
   (`goto`, `deliver`, `killAll`, `escape`, `protect`, `chase` = inseguimento armato in auto) → `dialogue` di chiusura → `reward` e `outro`.
3. Ogni `tag` va creato (`spawnPeds`/`spawnVehicle`) prima di essere usato da un altro passo.
4. **Offset**: in metri dal luogo, `x` = est, `y` = nord. Metti personaggi e veicoli **fuori** dagli edifici:
   se il luogo ha un modello 3D (`Assets/Salento/Modelli/`), guarda dove sta la facciata (`heading` del luogo).
5. Il campo `model` è un numero (la vecchia numerazione di San Andreas, tenuta per non riscrivere le missioni):
   i veicoli validi sono quelli di `veicoli.json`, i personaggi quelli di `personaggi.json`, le armi quelle di `Core/Weapons.cs`.
   Quale numero per quale ruolo: tabella in `MISSIONI.md`. Non inventarne di nuovi: il validatore lo segnala come errore.
6. Dopo una missione nuova: riga in `STORIA.md`, conteggio delle missioni nel `README.md` e in `COSA_CE.md`, zona di chi parla in
   `Tools/genera_copione.py` (`VOCE` per i personaggi della storia, `ZONA_SIDE` per quelli delle secondarie), poi
   `python3 Tools/genera_copione.py`.

## Ritmo e difficoltà

- Tempi: misura la distanza tra i luoghi e dai un `timer` che si fa a ~70% della velocità massima del veicolo: deve
  essere teso, non frustrante. **Attenzione alla scala**: dentro un paese è 1:1, ma tra un paese e l'altro (e per i
  luoghi fuori paese) la distanza vera va moltiplicata per `mapScale` (0,35 in `world.json`), altrimenti il timer viene
  quasi triplo. Non fare il conto a mano: `python3 Tools/anteprima_missione.py <id missione> <immagine.png>` stampa per
  ogni tappa distanza e tempo al 70% con il veicolo usato (dentro i paesi alla velocità delle vie: 50-80 km/h, vedi
  `Tools/tempi_strada.py`), dice se ogni `timer` è stretto, giusto o largo, e disegna
  dove compaiono personaggi, veicoli e obiettivi sulla pianta del paese (mostrala all'utente). Per due luoghi soli:
  `python3 Tools/anteprima_missione.py --distanza <luogo A> <luogo B> [model del veicolo]`. In auto la distanza è quella
  delle strade del gioco; a piedi è una stima (linea d'aria × 1,4). Le velocità in paese sono stime: dillo all'utente.
  Un `timer` che copre anche uno scontro (`clearTimer` dopo il `killAll`) deve avanzare tempo per lo scontro. Fuori dai paesi la pianta non c'è (solo mare e terra): lì i punti vanno provati in gioco.
  **Porti** (`"landmark": "porto"`): il gioco aggancia il luogo alla riva, 5 m dentro terra dal mare più vicino, e
  l'anteprima fa lo stesso. Quindi il mare è sempre a pochi metri da un lato: guarda l'immagine prima di scrivere gli
  offset, e tienili dal lato della terra (a Gallipoli a est, a Leuca a est, a Porto Cesareo a nord, a Otranto a sud-ovest).
  Se stampa `ATTENZIONE ... cade dentro una casa` o `cade in mare`, il gioco sposta quel punto al primo posto libero (`FindFreeSpot`), anche di
  10-15 m: «davanti alla chiesa» diventa «sul fianco», e un nemico finisce addosso al giocatore. Sposta l'offset su un
  punto libero della pianta (il centro di un luogo grande è dentro l'edificio: la facciata sta a 20-40 m).
- Una missione = un'idea. Niente più di 2 obiettivi d'azione di fila senza un dialogo o un cambio di luogo.
- Prima missione di ogni capitolo: facile, insegna o ricorda una meccanica. Ultima: la più dura del capitolo.
- `mustSurvive: true` solo su chi è davvero indispensabile alla storia: ogni vincolo in più è un modo in più di fallire.

- **Curva di tensione**: prima di scrivere i passi, dai a ognuno un'intensità da 0 a 1 (dialogo 0,1 · guida 0,3 ·
  consegna a tempo 0,6 · sparatoria o inseguimento 0,9). Deve salire a denti di sega: mai più di due passi di fila
  sopra 0,7, e una pausa (dialogo, guida tranquilla, `heal`) prima del picco finale.
- **Misure prese dal gioco, non a memoria**: velocità dei veicoli da `maxSpeed` in `Core/Car.cs` (e dal catalogo dei
  veicoli), corsa a piedi 5,5 m/s (`runSpeed` in `Core/Ped.cs`). Se cambiano, i `timer` vanno ricontrollati.
- **Ciò che non si può disfare va annunciato**: un `timer` che parte, un punto di non ritorno o un agguato vanno fatti
  capire con una battuta o un `message` prima, non scoperti morendo.
- **Missioni `repeatable`**: la ricompensa si prende a ogni giro. Tienila bassa rispetto alla storia e non darci
  armi o oggetti unici.

## Dopo il finale si gioca con Gino

Nell'ultima missione (c6_03) Uccio finisce agli arresti a casa della nonna, e il passo `playAs` (model 7)
passa il gioco a Gino: il cambio resta nel salvataggio (`playerModel`) e nel giro libero si è lui.

- Una missione **nuova ambientata dopo il finale** è di Gino: metti `"playAs": 7` in testa alla missione,
  scrivi le battute del giocatore con speaker `Gino`, e Uccio, se serve, sta a casa della nonna
  (`spawnPeds` model 0 + voce nel `cast`). Non esce, non telefona.
- Le **secondarie sono tutte di Gino** (`"playAs": 7`), anche quelle che si aprono durante la storia: per la
  durata della missione si gioca con lui, poi torna chi dice il salvataggio. Vanno scritte **senza tempo**:
  devono reggere sia prima sia dopo il finale. Quindi Uccio non compare e non telefona; se serve nominarlo,
  una frase che vale sempre («nepùtema tene li guai soi», «Uccio non può»).
- Le missioni della **storia** (`c*`) non hanno `playAs` e restano di Uccio.
- **Perché chiamano Gino**: dal bar passa tutto il paese e lui sa sempre dove sta la gente; a un barista la
  porta la aprono; e ha conti aperti con tutti (pasticciotti a credito, caffè segnati). Un motivo per missione.
- **Mamma Nzina** (model 903) tiene il bar e i conti quando Gino è in giro: le missioni del Bar Sport le dà lei.
  Gino non può dare missioni a se stesso né comparire come personaggio (`model 7`) in una missione sua.
- **Gino non spara.** È incensurato, e il finale regge su questo (chi ha sparato è agli arresti). Nelle sue
  missioni i nemici hanno al massimo mazze, sono al massimo tre, e `giveWeapon` è solo `336`.
  Il gioco gli lascia comunque in mano le armi del salvataggio (sono le stesse di Uccio): è un limite del codice.
- La voce: dialetto di Galatina con tutti, anche coi forestieri (non passa all'italiano come Uccio). Niente
  Torino e niente call center: le sue battute vengono dal banco, dalla macchina del caffè, dai conti e da mamma.
  Dà del voi a nonna Tetta e al Maresciallo.
- Gino non ha il guardaroba. A briscola, quando si gioca con lui, l'avversario è Zi' Ntoni.

## Vicoli ciechi (la missione non deve mai restare appesa)

Il validatore controlla la forma dei dati, non se la missione si può finire. Prima di consegnare, ripercorri i passi
uno per uno chiedendoti: **"come finisce questo passo, e come fallisce?"**

- Ogni passo d'attesa (`goto`, `deliver`, `enterVehicle`, `killAll`, `escape`, `protect`, `chase`, `bet`) deve potersi
  concludere con quello che il giocatore ha in quel momento: il luogo è raggiungibile con quel veicolo (niente auto in un
  vicolo pedonale o su una scalinata), i nemici di `killAll` sono in un punto dove si arriva, l'arma serve se ci sono
  nemici armati (`giveWeapon` prima).
- Un `despawn` non deve togliere un `tag` che un passo successivo aspetta.
- `escape` con `radius` più grande dello spazio libero attorno (mare, bordo della mappa) non si chiude mai.
- Dopo un `timer` serve sempre un `clearTimer`, altrimenti il tempo continua a scorrere nei dialoghi di chiusura.
- Con `bet`, controlla che il giocatore abbia sicuramente i soldi di `minStake` a quel punto della storia.

## Simulare gli scontri prima di chiedere una prova

`python3 Tools/simula_scontri.py` (storia) e `python3 Tools/simula_scontri.py s_` (secondarie) giocano ogni `killAll`
migliaia di volte coi numeri di `Core/Weapons.cs` e `Core/PedAI.cs`. L'ultima colonna dice a quanti metri dal punto
d'arrivo compaiono i nemici (letti dagli offset): l'avviso «da vicino» esce solo sotto i 15 m. Cose imparate così (dic 2026):

- **Le doppiette nemiche da vicino sono letali** (10 punti vita al secondo l'una a 8 m): mai più di due, e mai in
  uno spazio stretto.
- **Quattro con la mazza insieme non si reggono**: chi prende una mazzata resta a terra 2,4 s e da terra non colpisce
  (i nemici con la mazza aspettano che si rialzi, poi ripartono uno alla volta). Massimo tre.
- **Le risse sono simulate anche loro** (`rissa()` nello stesso script): il giocatore del modello resta fermo e colpisce,
  quindi il «poco pratico» contro tre mazze perde quasi sempre. Se un giocatore vero dice che una rissa non si vince,
  si toglie un nemico alla missione; i tempi delle regole (`PedAI.AttesaRialzo*`, `TurnoRissa`) valgono per tutte.
- **`giveWeapon` cambia l'arma in mano**: dare la doppietta contro quattro pistole a 20 m peggiora le cose. Dai
  l'arma giusta per la distanza dello scontro.
- **I nemici sono vivi anche durante un `message`**: prima il messaggio, poi `spawnPeds`. Nei `dialogue` invece
  stanno fermi.
- Falli comparire ad almeno 15-20 m dal punto dove arriva il giocatore.

## Cosa chiedere all'utente dopo la prova

Non puoi vedere giocare: chiedi risposte precise, non "com'è?". Per esempio: "Fai la missione una volta senza aiuti.
Dimmi: dove non sapevi dove andare; quante volte hai fallito e in quale passo; quanti secondi restavano sul timer;
se un dialogo copriva l'azione; quanto è durata in tutto." Poi correggi i dati del passo indicato, non tutta la missione.

## Controllo prima di dire "fatto"

Dove stai lavorando (PC dell'utente o sessione cloud) cambia il comando: vedi "Dove stai lavorando" in `CLAUDE.md`.

```bash
python3 Tools/validate_salento.py                                          # sessione cloud, o dovunque ci sia python3
"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py   # PC dell'utente
```

Poi controlla il dialetto con `Tools/controlla_dialetto.py -a` (stesso comando, regole nella skill salento-dialetto): 0 errori.
Deve finire con `0 errori`. Controlla luoghi, prerequisiti, tipi di passo e tag usati prima di essere creati.
Se non hai Unity a disposizione (sessione cloud senza UnityMCP collegato) non puoi provare la missione: dillo all'utente e indica cosa verificare giocando.
Se aggiungi un capitolo o un personaggio, aggiorna la tabella in `Docs/Salento/STORIA.md`.
