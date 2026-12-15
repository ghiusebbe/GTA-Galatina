---
name: salento-storia
description: Rendere più bella la storia di Salento Stories — trama, svolte, archi dei personaggi, tema, finale — con nove prove e un metodo per trovare i pretesti nella cronaca locale, ricavati da fonti vere (De Martino sul tarantismo, le regole di Pixar, il «ma/quindi» di Parker e Stone, la commedia all'italiana, la dissonanza tra gioco e racconto). Usala quando l'utente chiede di migliorare o sistemare la storia, una svolta di trama, un capitolo, un personaggio o il finale, quando si aggiunge o si toglie una missione principale, o quando una scena "non torna" e il problema non è nelle battute.
---

# La storia

Questa skill decide **cosa succede e perché**. Come si scrive il file della missione lo dice
**salento-missioni**; come suonano le battute, **salento-dialoghi**; le forme del dialetto,
**salento-dialetto**. Si lavora dall'alto in basso: prima la storia, poi la missione, poi le battute.

Prima di toccare qualcosa leggi `Docs/Salento/STORIA.md` (trama, personaggi, tabella delle missioni) e
lancia:

```bash
python3 Tools/controlla_storia.py     # la storia in fila: da cosa dipende ogni missione, chi c'è in scena, come finisce
```

## La storia in una riga (da non perdere)

Con lo schema di Pixar (regola 4):

> C'era una volta **Uccio**, tornato a Galatina dopo dieci anni di call center a Torino. Ogni giorno
> **il paese pagava Scrascia e diceva «ventu»**. Un giorno **gli bruciano gli ulivi del nonno e scopre che
> lo zio deve trentamila euro**. Per questo **va a lavorare per Scrascia, firma una carta e riscuote da
> un amico, e quasi gli piace**. Per questo **finisce scritto nel libro nero, e quando cambia parte gli
> bruciano il forno dello zio**. Finché **non porta il libro a chi di dovere, con dentro anche la sua
> pagina, e quella di suo padre con scritto «no»**.

Il padre disse no e partì. Mesciu Ninu disse sì e restò. Lo zio pagò e stette zitto. La domanda della
storia è se si può **dire no e restare**. Ogni missione principale deve spostare Uccio rispetto a
quella domanda; se non lo sposta, è una secondaria.

## Il tema: il morso che torna

Il gioco usa il tarantismo come metafora, e la metafora ha una forma precisa. De Martino (*La terra del
rimorso*, 1961; qui dall'introduzione di M. Massenzio all'edizione Einaudi 2023):

- il morso del ragno è «il sintomo di una situazione di crisi» che «periodicamente torna a farsi
  sentire»: **rimorso** vuol dire «morso che si ripete»;
- la cura è nel rito: «Demorsi Appuli curantur sono, saltu, cantu, coloribus» (i morsi di Puglia si
  curano col suono, il salto, il canto, i colori);
- il rito è «evocazione e deflusso di conflitti irrisolti»;
- nel 1959 il rito fatto **in casa** era ancora vivo, quello nella **cappella di San Paolo a Galatina**
  era in declino.

| Nel rito | Nella storia |
|---|---|
| il morso | il favore, il debito, la firma che «è una formalità» |
| il morso torna ogni anno, a San Paolo | il «contributo» per le luminarie, ogni anno, da quindici anni |
| il conflitto di cui non si parla | «ventu»; «Ài mangiatu?»; nessuno «sa mai niente» |
| la cura è di tutti, in casa, con la musica | la pasticceria, il bar, la radio, i pescatori, la festa fatta dai ragazzi |
| il rito svuotato | la pizzica in prima serata col televoto, le tarantate a cinquanta euro |
| non si guarisce una volta per tutte | Scrascia junior si candida; Uccio pianta ulivi che daranno olive tra vent'anni |

**Regola: la metafora non si dice mai.** Niente «ragno», «ragnatela», «veleno» in bocca ai personaggi o
nei testi di fine missione. La nonna racconta delle tarantate e basta; il resto lo fa la forma.

## Le nove prove

Si fanno su una missione nuova, su una svolta che non convince, o su tutta la storia prima di dire
"fatto". Ogni prova ha la sua fonte in fondo.

### 1. Ma / quindi
Metti in fila le missioni e scrivi cosa le lega. Deve essere **«quindi»** (conseguenza) o **«ma»**
(ostacolo). Se l'unica parola che ci sta è **«e poi»**, lì c'è un buco: la missione dopo non nasce da
quella prima.

> c3_03: Scrascia nomina il padre → **quindi** Uccio va a Gallipoli → **ma** Ninu vuole prima un favore.
> Buco trovato e chiuso (dic 2026): c4_01 → c4_01b era un «e poi». Ora Ninu dice perché serve lo sbarco:
> «Ci uèi cu lassa stare a zìuta, tocca cu li pigghi li sordi.»

### 2. Le coincidenze
Una coincidenza che **mette nei guai** va bene. Una che **tira fuori dai guai** è barare. Vale anche per
le informazioni: per ogni cosa che un personaggio sa, chiediti **«e questo come lo sa?»**, e fallo dire
in mezza riga.

> La corrente che salta da sola a Melpignano: tolta. Ora Ninetta sa che Scrascia chiama alle dieci.
> La fuga di Lu Scarpone arrivava per caso proprio quando serviva: ora scappa **perché** Scrascia gli dà
> la colpa dello sbarco.

### 0. Prima le fondamenta, poi le giunture
Le prove da 1 a 9 trovano difetti piccoli, e ritoccare dà l'idea di aver finito. Prima chiediti se la
storia mantiene quello che promette nella riga qui sopra (errore fatto a dic 2026: tre passate di
ritocchi su una trama in cui Uccio non diventava mai «uno di loro»). Cinque domande:

- Il protagonista **fa davvero** la cosa brutta che la storia dice che fa, sapendolo? E gli piace, almeno un po'?
- Chi **decide** in ogni capitolo? Se è sempre un altro, il protagonista è un fattorino.
- Il cattivo gli **toglie** qualcosa che non torna, a metà?
- L'oggetto che tutti cercano alla fine **si vede** nel primo terzo?
- Una vittoria a un terzo della storia **cambia qualcosa**, o deve rivelarsi vuota?

### 3. La scelta che costa
In ogni capitolo Uccio deve **scegliere** una cosa e **pagarla**. Un protagonista che esegue ordini non
piace a nessuno. Se in una missione decide tutto un altro (Ninetta, Ninu, lo zio), cerca il punto in cui
Uccio può dire sì o no.

> Capitolo 2: firma da testimone per millecinquecento euro (paga nel capitolo 3, davanti a Don Totò);
> riscuote da Gino sapendo cosa fa (paga subito: Gino non lo guarda).
> Capitolo 3: è lui a voler rubare gli atti. Paga con il forno dello zio.
> Capitolo 5: vuole strappare tre pagine; lo zio gli dice di portare il libro intero.

### 4. Il contrario di quello che sa fare
Uccio sa fare due cose: **scherzare** e **andarsene**. Le scene migliori gliele tolgono tutte e due: deve
dire una cosa sul serio, e restare. Vale per tutti: lo zio sa cambiare discorso, e alla fine va in
Procura a parlare; Ninu sa tacere, e sale al faro.

### 5. Semina e raccolta
Ogni cosa che conta nel finale deve essere **comparsa almeno un capitolo prima**, come cosa da niente.
E ogni cosa seminata va **raccolta**, o tolta. L'elenco sta nella tabella dei tormentoni di
`Docs/Salento/VOCI.md`: aggiornala quando semini.

> L'insulina: battuta nel capitolo 1, oggetto nel 5, gesto nel 6.
> Seme senza raccolto trovato (dic 2026): il registro di Padre Vito, recuperato in c1_03 e mai più usato.
> Ora in c3_01 Ninetta lo mette accanto agli atti di Carrozzo.

### 6. Il gioco dice la stessa cosa
Quello che il giocatore **fa** deve raccontare la stessa cosa delle battute. Se la scena dice «Uccio non
è come loro» e l'obiettivo è `killAll` con il mitra, il gioco smentisce la storia (è la «dissonanza
ludonarrativa» di C. Hocking).

- Scegli il tipo di passo dal senso della scena: `escape` se deve non farsi vedere, `protect` se deve
  tenere a qualcuno, `deliver` se deve portare una cosa intera, `chase` se sta scappando.
- Nei testi degli obiettivi: «caccia», «ferma», «metti in fuga», non «uccidi».
- Il finale non è uno scontro col cattivo: Uccio gli riporta l'insulina.
- **Se Uccio spara, la storia deve dire perché, con che cosa, e chi ha cominciato** (deciso con
  l'utente, dic 2026: si spara, ma con un pretesto). La scala è questa, e ogni gradino ha la sua scena:

  | Quando | Con cosa | Perché ce l'ha |
  |---|---|---|
  | cap. 1 | mani e mazza | sono risse: nessuno ha ancora sparato |
  | c2_01 | la pistola del cruscotto | è nella macchina di Scrascia; lui gliela lascia: «ormai tene cchiù impronte toi ca mei» |
  | c2_03 | il fucile da caccia del nonno | lo zio la tiene dietro il forno per i ladri di olive; Uccio andava a tordi |
  | c2_04 in poi | doppietta a canne mozze e mitraglietta | il borsone di Scrascia nel casolare, trovato dopo la raffica sotto casa |

  Dal capitolo 3 c'è uno scontro a fuoco in quasi ogni missione (deciso con l'utente), e ognuno nasce
  da un «ma»: a Porta Napoli gli tagliano la strada, sul molo chi perde non paga, a Castro c'è un
  furgone di traverso. Fa eccezione il mercato di Gallipoli (c4_01): lì Uccio deve farlo «cu le mani».
  Le **secondarie** sono di Gino, e Gino non spara: sono tutte risse, mazza contro mazze (vedi
  `salento-missioni`, «Dopo il finale si gioca con Gino»).
  Anche i nemici salgono la scala: fino a c2_03 hanno mazze e pistole, doppiette e mitragliette solo
  da c2_04. I nomi sono quelli che mostra il gioco (350 «Doppietta», 357 «Fucile da caccia»).
  **Chi viene colpito muore, e la storia lo dice.** Niente feriti di comodo («se gli spari, non
  sopravvivono»: l'utente, dic 2026). Il conto dei morti è nella trama: Uccio lo sente la prima volta
  (c2_01: «un mese fa vendevo contratti della luce»); Scrascia i suoi morti non li denuncia, li fa
  sparire sotto la cava e alle madri dice «Germania», e così tiene Uccio in pugno (c3_03); al faro è
  Uccio a dire al Maresciallo dove stanno (c6_01). Il silenzio che lo proteggeva è quello di sempre:
  per uscirne deve parlare contro di sé. Nel finale non è assolto: il Maresciallo gli notifica gli arresti
  a casa della nonna in attesa del processo (c6_03), e da lì si gioca con Gino, che gli fa da gambe.
  Chi ha sparato non torna a girare libero: una missione nuova dopo il finale è di Gino, non di Uccio.
  Sparano sempre prima loro. Le armi non sono mai sue, e alla fine le porta in Procura (c6_01).
  Se aggiungi uno scontro a fuoco prima di c2_04, o un'arma che non sta in questa scala, manca un gradino.
- I testi degli obiettivi restano «caccia», «ferma», «respingi».

### Il pretesto dalla cronaca
Quando la storia ha bisogno di una cosa che il tono non regge (Uccio che spara, un'arma, un nemico
nuovo, un posto), **non inventarla: cercala nella cronaca locale**. Il Salento vero ha già il pretesto,
e di solito è più strano di quello inventato.

1. Scrivi cosa serve in una riga: «perché uno del call center ha un mitra?».
2. Cerca **fatti** di cronaca salentina, non analisi: paese + oggetto («Galatina», «casolare», «fucile»,
   «ulivi rubati», «ronde»). Leggi l'articolo, non il titolo: servono i dettagli (venti colpi, canne
   mozze, cento cartucce, il poliziotto che fa footing).
3. Di ogni fatto tieni **il meccanismo e un dettaglio**, mai nomi, date e persone: nel gioco è tutto
   finto.
4. Mettili in fila come **scala**: ogni gradino alza la posta e lo sale prima il cattivo. Poi prova 1
   (ma/quindi) e prova 2 (come fa a saperlo?).
5. Decidi subito **dove si paga**: un'arma presa è un debito, come una firma.
6. Segna la fonte qui sotto, con quello che hai letto davvero.

> c2_04 «La ronda» viene da quattro notizie: la raffica contro l'auto e la casa a Muro Leccese (2023),
> le armi nel casolare a Noha di Galatina (2019), il borsone sotto i detriti a San Cataldo (2019), i
> centoventi ulivi sradicati a Cutrofiano e le ronde notturne degli agricoltori (2022).

### 7. Il finale non aggiusta tutto
Modello: la commedia all'italiana, che fa ridere su un fondo di tristezza e quasi mai ha il lieto fine
pieno. Alla fine qualcosa si è **perso** e qualcosa **resta in sospeso**.

> Si perde: gli ulivi del nonno, quindici anni di soldi dello zio. Resta in sospeso: l'interrogatorio in
> Procura, la terra di Don Totò («quannu me tòrnanu la terra»), Scrascia junior candidato.
> Non aggiungere scene che chiudono questi conti.
> Ninetta e Uccio (c6_02): lei chiede scusa senza pentirsi, lui le dice di restare, lei non risponde.
> Una chiusura è una cosa detta, non una cosa risolta.

### 8. Prima la fine, poi il mezzo; e meno roba
Decidi **come finisce** una missione o un capitolo prima di scrivere il mezzo. Poi togli: unisci due
personaggi in uno, salta le deviazioni, fai dire un nome invece di mettere una persona in scena.

- **Pochi personaggi in scena** (richiesta dell'utente, dic 2026: «troppi npc in game»): massimo 8 per
  missione, e niente folle. Una festa si racconta la sera prima a piazza vuota, o con la radio.
  Per scendere: un alleato con un nome al posto di una squadra (al faro sale Mesciu Ninu, non «i
  pescatori»), ondate da tre o quattro, e chi parla e basta lo si sente al telefono.
- Un'informazione, una scena. Se una scena fa due cose, la seconda va altrove.

### 9. Perché questa scena, e cosa sente lui
Per ogni scena nuova: **cosa c'è in palio** se va male? E **cosa proverebbe uno vero** lì, in quel
momento? Uno che ha appena scoperto la sua firma su un atto falso non fa una battuta: dice «...Era una
formalità.» Se la scena è solo "figa", non è ancora una scena.

## Cosa vuole l'utente (dalle sue correzioni)

- **Svolte naturali**: niente oggetti che stanno lì per caso, niente personaggi che sanno senza motivo.
- **Pochi NPC**: vedi prova 8.
- **Fonti vere**: quando si cerca un metodo o un riferimento, si legge una fonte e la si cita. Niente
  "si sa che".
- **Battute articolate**: niente scambi di una parola sola (regola in **salento-dialoghi**).
- **Si vede prima di dire fatto**: dopo ogni passata, aggiorna la pagina di lettura e di' cosa è cambiato.

## Prima di dire "fatto"

1. `python3 Tools/controlla_storia.py` e `python3 Tools/controlla_storia.py s_`: rileggi la fila e gli
   avvisi. Lo script controlla anche i vicoli ciechi di **salento-missioni** che si vedono dai dati; gli
   agguati non annunciati e la curva di tensione vanno guardati a mano.
2. Fai a mano la prova 1 sul capitolo toccato e su quello dopo.
3. `python3 Tools/simula_scontri.py` (e `s_`): simula gli scontri coi numeri veri del gioco. Dice se uno
   scontro è sbilanciato sulla carta, non se è divertente; leggi in testa al file cosa non vede.
4. Aggiorna `Docs/Salento/STORIA.md` (trama in breve e tabella delle missioni) e, se hai seminato o
   raccolto, la tabella dei tormentoni in `VOCI.md`.
5. Ripassa le battute nuove con **salento-dialoghi**, poi i controlli di **salento-missioni**.
6. Di' all'utente quali prove hanno trovato qualcosa, cosa hai cambiato e cosa hai lasciato aperto.
   In Unity non si può provare: di' cosa va verificato giocando.

## Le fonti

- **E. De Martino, *La terra del rimorso*** (1961): letta l'introduzione di M. Massenzio all'edizione
  Einaudi 2023, nell'estratto pubblicato dall'editore. Il libro intero non è stato letto: i dettagli del
  rito (fasi, strumenti, colori) vanno presi da lì prima di usarli.
  <https://www.einaudi.it/content/uploads/2023/01/Pagine-da-INT_de_martino_la_terra_del_rimorso.pdf>
- **Le 22 regole di Emma Coats** (ex storyboard artist Pixar), lette per intero. Prove 2 (regola 19:
  «Coincidences to get characters into trouble are great; coincidences to get them out of it are
  cheating»), 3 (13 e 16), 4 (6), 8 (5, 7 e 22), 9 (15 e 21), e lo schema della storia in una riga (4).
  <https://laughingsquid.com/22-rules-of-storytelling/>
- **Trey Parker e Matt Stone, «but / therefore»**: «this happened, THEREFORE this happened, BUT this
  happened», mai «and then». Letto in un riassunto, non dalla lezione originale. Prova 1.
  <https://thehustle.co/storytelling-secrets-netted-matt-stone-trey-parker-600-million>
- **Dissonanza ludonarrativa** (C. Hocking, 2007, su BioShock): letta solo la voce di Wikipedia. Prova 6.
  <https://en.wikipedia.org/wiki/Ludonarrative_dissonance>
- **Commedia all'italiana**: letta solo la voce di Wikipedia (fondo di tristezza e critica sociale,
  quasi mai il lieto fine). Prova 7. <https://en.wikipedia.org/wiki/Commedia_all%27italiana>
- **Cronaca salentina** (per «Il pretesto dalla cronaca»), articoli letti per intero:
  Noha di Galatina, lite per un cavallo, pistola e canne mozze nel casolare (Il Giornale, 15 nov 2019)
  <https://www.ilgiornale.it/news/cronache/lecce-finisce-sparatoria-compravendita-cavallo-1784785.html>;
  San Cataldo, il borsone con tre pistole e un kalashnikov (Il Giornale, 5 nov 2019)
  <https://www.ilgiornale.it/news/cronache/lecce-poliziotto-mentre-fa-footing-scopre-giro-criminale-1779568.html>;
  Muro Leccese, venti colpi contro auto e casa (Open, 16 apr 2023)
  <https://www.open.online/2023/04/16/salento-agguato-kalashnikov-casa-militare/>;
  Cutrofiano, 120 ulivi sradicati e ronde notturne (Oltre il Fatto, 15 feb 2022)
  <https://www.oltreilfatto.it/2022/02/campagne-pugliesi-saccheggiate-registrati-furti-di-prodotti-trattori-rame-e-gasolio/>;
  Vernole, 200 ulivi resistenti rubati (Dissapore, 10 mag 2021)
  <https://www.dissapore.com/notizie/xylella-in-salento-rubati-200-ulivi-resistenti-al-batterio/>.
  Sono testate nazionali che riprendono fatti locali: LeccePrima e Quotidiano di Puglia la ricerca non
  li ha restituiti. L'assalto al portavalori sulla Lecce-Brindisi (feb 2026) è noto solo dai titoli.
- La prova 5 è la regola nota come «fucile di Čechov»: non ne ho letto una fonte, la tengo come
  pratica comune.
