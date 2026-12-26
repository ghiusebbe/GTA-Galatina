# Comandi

Pagina del [README](../../README.md): lì c'è la versione corta. Nel gioco i tasti, tastiera e pad insieme, sono nella scheda *Comandi* della pausa e del diario. Vai a: [tastiera e mouse](#tastiera-e-mouse) · [Gym](#gym) · [jet](#jet) · [gamepad](#gamepad)

## Tastiera e mouse

| Tasto | A piedi | In auto / in barca |
|---|---|---|
| **WASD** / **Shift** | Cammina / corri | Gas, freno/retro, sterzo |
| **Mouse** | Gira la telecamera (clic per catturare il mouse; pausa e menu lo liberano) | |
| **Tasto sinistro** / **destro** | Spara (senza arma: pugno) / mira | |
| **Q**, **1–6** | Cambia arma. **Q** tenuto: ruota delle armi | Lo stesso |
| In auto: **destro** + **sinistro** | Spara dal finestrino (solo pistola e mitraglietta): tieni il destro, gira la telecamera verso il bersaglio e spara | |
| **Spazio** | Salta; salta la battuta di dialogo | Freno a mano / derapata |
| **C** | Accovacciati | Guarda indietro (tenuto) |
| **V** | | Cambia telecamera |
| **H** | Accanto a un parcheggiatore abusivo: caccialo | Clacson |
| **F** | Sali in auto o in barca (anche se c'è qualcuno dentro) | Scendi |
| **E** | Attività (marcatori viola). Accanto a un parcheggiatore: paga la sosta; tenuto premuto, compra il parcheggio; se è già tuo, ritira i soldi | |
| **R** | | Stazione radio dopo. Tenuto: ruota della radio |
| **T** | Telefono: vedi [sotto](#il-telefono) | Lo stesso (non sul jet) |
| **Y** | Inizia la missione (dentro la colonna gialla) | |
| **L** | | Sull'Apetta: inizia o finisce le consegne di pasticciotti. Da fermo su auto e moto: corsa a tempo verso un altro paese. A Lecce, tenuto premuto in auto: turno da tassista abusivo (un altro tocco lo finisce) |
| **Invio** / **Backspace** | Salta la battuta di dialogo. Se riprovi una missione fallita, salta tutta la scena già vista | Salta la battuta di dialogo |
| **J** | Diario delle missioni | |
| **Tab** | Mappa grande (rotellina = zoom dove punti, trascina o frecce = sposta, **clic** = metti il segnaposto, clic sul segnaposto = toglilo, clic su una voce dell'elenco = vai alla più vicina, **C** = torna da Uccio) | |
| **Esc** | Pausa: il gioco si ferma, coi suoni. Da lì mappa, diario, [opzioni](#opzioni), abbandona la missione, esci dal gioco | Pausa |
| **F3** | Fotogrammi al secondo e memoria in alto a sinistra (sul telefono: quattro dita sullo schermo) | Fotogrammi al secondo |

## Gym

Solo nelle [stanze di prova](GYM.md), che si aprono dalla pausa.

| Tastiera | Pad | |
|---|---|---|
| **G** o **Tab** | **Back** | Elenco delle stanze |
| **N** | prima voce dell'elenco | Rimette a posto la stanza |
| **E** | **Croce su** | Bottoni per terra, ascensori e totem |

## Jet

In volo la velocità e la quota sono in basso a destra.

| Tastiera | Pad | |
|---|---|---|
| **W** / **S** | **RT** / **LT** | Gas / freno (da fermo: indietro) |
| **A** / **D** | **Levetta sinistra** di lato | Vira (a terra: sterza) |
| **Freccia giù** / **su** | **Levetta sinistra** verso di te / avanti | Alza / abbassa il muso. Per decollare: gas a fondo e, passati i 200 km/h, freccia giù |
| **Freccia sinistra** / **destra** | | Rollio |
| **Spazio** o **clic sinistro** (tenuto) | **X** o **A** | Cannone: i colpi vanno dove sta il mirino, dritto davanti al muso. Funziona anche a terra |
| **F** | **Y** | A terra scendi, in volo ti lanci col paracadute |

## Gamepad

I nomi sono quelli Xbox. I pad PlayStation sono riconosciuti da soli: A = croce, B = cerchio, X = quadrato, Y = triangolo, Back = Share, Start = Options.
Tutto è in `Scripts/Core/Comandi.cs`.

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
| **LB** | Arma dopo. Tenuto: ruota delle armi | Lo stesso |
| **Croce su** | Azione vicina: missione, attività, parcheggiatore (tenuta: compra il parcheggio) | Lavoro: consegne con l'Apetta, corsa a tempo da fermo; tenuta, a Lecce, tassista abusivo |
| **Croce destra** | | Stazione radio dopo. Tenuta: ruota della radio |
| **Croce sinistra** | Telefono: vedi [sotto](#il-telefono) | Lo stesso |
| **Croce giù** | Accanto a un parcheggiatore: caccialo | Clacson |
| **Start** | Pausa. Da lì si apre anche il diario | Pausa |
| **Back** | Mappa grande (**LB** / **RB** zoom, **A** mette o toglie il segnaposto al centro, **croce giù** cambia voce dell'elenco, **croce destra** va alla più vicina) | Mappa grande |

### La ruota delle armi e della radio

Si apre tenendo premuto il tasto; intanto il gioco va a un quarto della velocità, ma si continua a camminare e a guidare.

| | Tastiera | Pad |
|---|---|---|
| Scegliere | **mouse** o **rotellina** | **levetta destra** |
| Prendere | lasciare **Q** / **R** | lasciare **LB** / **croce destra** |
| Chiudere senza cambiare | **Esc** | **B** |

### Il telefono

Il gioco non si ferma: con **WASD** o la levetta si continua a camminare e a guidare, ma non si corre e non si spara.

| | Tastiera | Pad |
|---|---|---|
| Aprire | **T** | **croce sinistra** |
| Spostarsi | **frecce** o **rotellina** | **croce** |
| Scegliere, chiamare, passare alla battuta dopo | **Invio** o **clic sinistro** | **A** |
| Indietro, riagganciare, mettere via | **Backspace** o **clic destro** (**T** ed **Esc** lo mettono via subito) | **B** |

### Al tavolo di briscola

| | Tastiera e mouse | Pad |
|---|---|---|
| Sedersi | **E** | **Y** |
| Scegliere la carta | **mouse** sopra la carta, **1** **2** **3**, **A** / **D** o **rotellina** | **croce o levetta sinistra** |
| Cambiare puntata | **A** / **D** o **rotellina** | **croce o levetta sinistra** |
| Buttare la carta scelta, puntare | **E**, **Invio** o **clic sinistro** | **A** |
| Far sbrigare chi dà le carte | **E** o **Invio** | **A** |
| Alzarsi (a partita cominciata si preme due volte e si perde la puntata) | **Esc** | **B** |

### Al tavolo del patrunu

| | Tastiera e mouse | Pad |
|---|---|---|
| Sedersi | **E** | **Y** |
| Cambiare puntata | **A** / **D** o **rotellina** | **croce o levetta sinistra** |
| Puntare, calare la primiera, bere | **E**, **Invio** o **clic sinistro** | **A** |
| Scegliere a chi tocca il bicchiere | **mouse** sulla persona (in basso ci sei tu), **A** / **D** o **rotellina** | **croce o levetta sinistra** |
| Dirlo | **E**, **Invio** o **clic sinistro** | **A** |
| Passare alla battuta dopo, far sbrigare chi dà le carte | **E** o **Invio** | **A** |
| Alzarsi, in ogni momento (a serata cominciata si preme due volte e si perde la puntata) | **Esc** | **B** |

### Alla slot

| | Tastiera e mouse | Pad |
|---|---|---|
| Sedersi | **E** | **Y** |
| Cambiare puntata | **A** / **D** o **rotellina** | **croce o levetta sinistra** |
| Tirare la leva | **E**, **Invio** o **clic sinistro** | **A** |
| Alzarsi | **Esc** | **B** |

### Alla corsa dei cavalli

| | Tastiera e mouse | Pad |
|---|---|---|
| Mettersi davanti al televisore | **E** | **Y** |
| Scegliere il cavallo | **W** / **S** | **croce o levetta sinistra**, su e giù |
| Cambiare puntata | **A** / **D** o **rotellina** | **croce o levetta sinistra**, di lato |
| Puntare | **E**, **Invio** o **clic sinistro** | **A** |
| Allontanarsi | **Esc** | **B** |

### Nei menu

Vale per tutti (sala slot, bar, negozi, officina, bacheca, biglietteria del treno, diario, pausa, missione fallita o compiuta): la voce scelta è color oro.

| | Tastiera | Pad |
|---|---|---|
| Spostare la scelta | **frecce** o **WASD** | **croce o levetta sinistra** |
| Confermare | **Invio** | **A** |
| Cambiare scheda | **Q** / **E** | **LB** / **RB** |
| Alzare o abbassare un volume o la puntata | **destra** / **sinistra** | **croce destra / sinistra** |
| Tornare indietro o chiudere | **Esc** | **B** |

Il terminale SalentoBet si usa allo stesso modo (la scelta è il bordo azzurro). L'importo si può anche scrivere coi **numeri** della tastiera; **Backspace** cancella.

Col mouse: un clic sulla voce, sulla scheda o sul tasto disegnato in basso; la rotellina scorre gli elenchi, le tacche dei volumi si possono trascinare. In officina il primo clic sceglie e mostra il pezzo sull'auto, il secondo lo compra.

### Opzioni

Nella seconda scheda della pausa. Restano anche per le partite dopo; *Rimetti com'era* riporta tutto all'inizio.

| | |
|---|---|
| **Suoni** | tutto, radio, effetti (motori, spari, sirene, menu), ambiente (cicale, mare, pioggia, fontane) |
| **Visuale** | velocità col mouse e col pad, su e giù al contrario, quanto trema quando si spara |
| **Schermo** | intero o in finestra; immagine da PS2 (480 righe), normale (720) o nitida (1080) |

Col pad la mira si aggancia al nemico più facilmente che col mouse.
