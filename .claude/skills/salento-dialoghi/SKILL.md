---
name: salento-dialoghi
description: Rivedere i dialoghi di Salento Stories (missioni, radio, passanti) per renderli più naturali, più divertenti e più immersivi — togliere battute troppo scritte, spiegoni, chiuse a effetto e aforismi; aggiungere comicità salentina (la cosa sbagliata al momento sbagliato, scortesia, tormentoni) e dettagli veri di paese; tenere il ritmo da GTA. Usala quando l'utente chiede di "sistemare", "umanizzare", "rendere più naturali", "più divertenti" o "più immersivi" i dialoghi o il copione, o dopo aver scritto battute nuove, prima di dire "fatto".
---

# Dialoghi naturali

Questa skill è la passata di revisione sulle battute. Ha due metà: **togliere** quello che non suona
(questo file) e **aggiungere** quello che fa ridere e fa sembrare vero il posto (`metodo.md`: le mosse comiche ricavate dal teatro di Protopapa e dai culacchi di Papa Galeazzo, con le
fonti; `divertente.md`: chi fa ridere come, dettagli di paese, il mondo che reagisce). Prima si toglie, poi si aggiunge. Non decide la trama (skill **salento-missioni**) e non
decide le forme del dialetto (skill **salento-dialetto**): decide se una battuta la direbbe una persona.

Prima di toccare una riga leggi `Docs/Salento/VOCI.md`: lì ci sono il carattere di ogni voce, i tormentoni
e dove tornano. Quello che segue dà per letto quel documento.

## Come si lavora

1. **Leggi la scena intera, non la battuta.** Chi vuole cosa da chi? Se un personaggio non vuole niente, la
   sua battuta è la prima candidata al taglio.
2. **Lancia `python3 Tools/controlla_dialoghi.py`** (o con un prefisso: `… c2_`) per avere i candidati, poi
   **trova cosa non suona** prima di riscrivere (elenco qui sotto). Spesso basta togliere mezza battuta.
   Una battuta che funziona non si tocca.
3. **Taglia, non sostituire.** Se togli una morale, non scriverne un'altra al suo posto. Se togli una gag,
   la scena può finire sulla battuta prima.
4. **Se la scena è corretta ma piatta**, apri `metodo.md` e scegli una mossa, poi un dettaglio vero da `divertente.md`.
5. **Rileggi ad alta voce**, in dialetto dove c'è dialetto. Se non la diresti al bar, si riscrive.
6. **Confronta con l'originale**: la scena dà ancora al giocatore le stesse informazioni? Il tormentone è
   ancora al suo posto? Il campo `it` dice ancora la stessa cosa del campo `text`?

## Cosa non si tocca

- **I tormentoni** e le loro riprese (tabella in `VOCI.md`): «Ventu», «Ài mangiatu?», «la calligrafia»,
  «una formalità», «Pescatore. Innocuo.». Se ne cambi uno, cambiano tutte le sue riprese.
- **Le battute che reggono il tema**: «Iu dissi sì. E suntu rimastu.», «Tie dillu. E resta.»,
  «Nienti. Nu lu scrìvere.». Dopo queste non viene nessuna battuta: la scena finisce lì.
- **Proverbi e modi di dire veri** (*Curnutu, vattutu e cacciatu de casa*; *Porcu binchiatu svota la pila*):
  sembrano frasi a effetto ma sono parlato. Si tolgono solo se spiegano quello che la scena ha già mostrato.
- **Le forme di dialetto già riviste**: non riscrivere una battuta giusta solo per accorciarla, perché ogni
  forma nuova va di nuovo controllata e confermata.
- **`nota`, `shot`, `mood`, `actions`**: se cambi il testo, guarda che la nota di regia valga ancora.

## Cosa non suona (e come si cura)

Ogni difetto ha un esempio preso dalle revisioni già fatte su questo copione.

### 1. La chiusa che spiega la battuta
La gag è finita e arriva una frase in più che la commenta o ne tira la morale.

> «Quindi la Chiesa mi manda a rubare a un matrimonio. ~~A Torino al catechismo non me l'avevano detto.~~»
> «Energia pulita sopra.» / «Veleno sotto. ~~È il modello di business.~~»
> «Te duvìanu. ~~Nu ete la stessa cosa.~~»

Cura: si taglia la seconda frase. Vale doppio per i momenti seri.

### 2. L'aforisma
Una frase che starebbe bene su una maglietta. Nessuno parla così, tanto meno una che ha fretta.

> ~~«Quando la barca affonda, i topi nuotano benissimo.»~~ → «Ha prenotato con la targa di Scrascia. Un genio.»
> ~~«La pizzica è nata per curare un veleno. Stasera la vendono tra due pubblicità di materassi.»~~
> → «Mia nonna la ballava scalza, tre giorni di fila. Domani c'è il televoto.»

Cura: al posto dell'idea generale, un fatto preciso che il personaggio sa.

### 3. I frammenti in fila
Punto. Punto. Punto. Una frase normale spezzata per fare scena.

> ~~«Due ore. In macchina. Abbracciata a un registratore.»~~ → «Due ore, in macchina, abbracciata a un registratore.»
> ~~«Armi. No sigarette. Armi.»~~ → «…ulìa cu purtamu armi, no sigarette.»

Cura: si ricuce. **Eccezioni vere**: Mesciu Ninu e la nonna parlano a frasi di tre parole per carattere
(«Assèttate. Mangia.»), e lo zio minimizza a pezzi («Nienti. Ventu.»). Lì il frammento è la voce.

### 4. La coda a effetto
«X. Con Y.» / «X. Come Z.»: una codina staccata dopo il punto. Una ogni tanto fa ridere («Con buffet.»),
a ogni battuta è un tic di chi scrive.

> «E la casa di riposo vota compatta. ~~Come un esercito.~~»

Cura: contale nella scena. Più di una per scena, e dello stesso personaggio, si tagliano.

### 5. Lo spiegone
Due personaggi si dicono quello che sanno già, per informare il giocatore.

Cura: l'informazione va nell'obiettivo, nel `message`, nel riassunto della missione o nella radio. Oppure
la dice chi non dovrebbe dirla, per sbaglio.

### 6. L'eco
Uno ripete con parole sue quello che l'altro ha appena detto, senza aggiungere niente.

> «Sulu le bollette me rrìvanu.» / ~~«Le bollette rrìvanu puru a li morti. Ete l'unica cosa ca funziona in Italia.»~~

Cura: si taglia la seconda. L'eco resta solo quando è una presa in giro («Spaventata. Io.»).

### 7. Lo stesso stampo due volte
«Perfetto. [riassunto assurdo della situazione].» fa ridere la prima volta. Se Uccio lo fa in due missioni,
la seconda si toglie. Vale per ogni costruzione riconoscibile: cerca nel copione prima di usarla.

### 8. Lo slogan nel finale
La frase da trailer detta in faccia al cattivo («Ci hai dato le luci, ma…»). In questo gioco i finali si
chiudono con un gesto piccolo (l'insulina, una teglia in più), non con una sentenza.

### 9. La svolta comoda
Non è un difetto di battuta ma si vede nelle battute: qualcuno sa una cosa senza che si capisca come, o un
oggetto è lì per caso. Chiediti «e questo come lo sa?» e fallo dire in mezza riga («E tu come lo sai?»).
Se la risposta non c'è, il problema è di trama: passa alla skill **salento-storia**.

## Il controllo automatico

`Tools/controlla_dialoghi.py` non trova errori, trova **battute da rileggere**: frammenti in fila [3], code a
effetto ripetute nella stessa scena [4], eco [6], lo stesso attacco in più missioni [7], battute oltre le
26 parole, scene oltre le 12 battute, dialetto senza campo `it`. I numeri sono quelli dei difetti qui sopra.

- Una parte degli avvisi va bene così: un elenco voluto (i nomi del quaderno), la retorica da radio di
  Ninetta, un'eco che è la battuta («Tenìa ragione.»). Non si lavora per arrivare a zero.
- Non vede i difetti di senso: chiuse che spiegano [1], aforismi [2], spiegoni [5], slogan [8], svolte
  comode [9]. Quelli si trovano solo leggendo.
- Se un avviso torna sempre ed è giusto così, aggiungi la voce a `VOCI_SECCHE` o il nome a `VOCATIVI`
  nello script, invece di cambiare la battuta.

## La prova per voce

Una domanda sola per personaggio. Se la risposta è no, la battuta è di un altro o di chi scrive.

| Voce | La battuta passa se… |
|---|---|
| Uccio | è una battuta sola, su sé stesso o sulla situazione, e non arriva dopo una frase che conta |
| Zio Cosimo | minimizza, cambia discorso o parla di cibo; non dice mai «ho paura» né una cifra se non costretto |
| Nonna Tetta | è un ordine di due parole o un ricordo che risponde di traverso |
| Gino | fa rumore, si risponde da solo, e la frase vera la dice di passaggio |
| Ninetta | ha fretta e dice un fatto (un nome, un'ora, un numero), non un'idea |
| Padre Vito | è prudente e asciutto, e non predica |
| Mesciu Ninu | sta in tre parole, o parla del mare invece che del padre |
| Scrascia | è gentile; la minaccia è un favore, un saluto o una cosa che sa e tu no |
| Lu Scarpone, esattori | sono educati finché non perdono la pazienza; poi volgari |
| Don Totò | parla di terra, carte e anni; non fa gag |

## Cosa invece è giusto così

La comicità di questo gioco è **volgare e diretta**, sul modello del teatro dialettale leccese (riferimenti
in `VOCI.md`). Fa ridere la scortesia, non la battuta brillante. Quindi non "ripulire":

- **Insulti a catena e botta e risposta** veloci, anche se sembrano ripetitivi.
- **Minacce esagerate e concrete** («te ùnchiu li mussi finu a quannu nu pari carne a la pignata»).
- **Imprecazioni inventate** («Mannaggia la ciuccia zzoppa»), soprannomi, italiano storpiato di chi vuole
  fare il fine.
- **Insulti affettuosi**: ogni voce ha i suoi (elenco in `VOCI.md`), non si scambiano tra personaggi.
- **Dettagli inutili e veri**: la crema sul fuoco, la cognata del barbiere, i quattro Uccio del paese.
  Sembrano tagliabili e sono la cosa più viva della scena.
- **Chi si contraddice** («Va chianu. …Ma fusci.») e chi cambia idea a metà frase.

Parolacce sì, bestemmie e santi mai. Le tradizioni non si prendono in giro.

## Il ritmo da GTA

- **Uccio è la spalla seria**: chi gli sta intorno esagera, lui commenta con una battuta sola, mai a raffica.
- **Si litiga per una sciocchezza mentre succede una cosa grave** (la crema mentre arrivano gli esattori).
- **Il momento serio arriva subito dopo la risata**, e non viene sdrammatizzato.
- **3–12 parole** a battuta. Un discorso lungo ce l'ha solo il cattivo, una volta, nel finale.
- **Le chiacchiere stanno in macchina** (dialogo dopo `enterVehicle`) **e al telefono**: lì può stare la
  battuta che non serve alla trama. Nelle scene d'azione, solo ordini e urla.
- **Giovani comici, anziani asciutti.** Se una gag è in bocca a un anziano, o passa a Uccio o si toglie.

## Prima di dire "fatto"

```bash
python3 Tools/controlla_dialoghi.py        # riletti gli avvisi (non devono essere zero)
python3 Tools/validate_salento.py          # 0 errori
python3 Tools/controlla_dialetto.py -a     # 0 errori
python3 Tools/genera_copione.py            # rigenera Docs/Salento/COPIONE_DOPPIAGGIO.md
```

(Sul PC senza Python di sistema, gli stessi script si lanciano col Python di Blender: vedi **salento-missioni**.)

- Se hai scritto forme di dialetto nuove, aggiungile all'elenco "da confermare" (Parte 7 del copione, in
  `Tools/genera_copione.py`) e dillo all'utente. Togli dall'elenco quelle delle battute che hai tagliato.
- Se hai toccato un tormentone o una battuta citata in `Docs/Salento/STORIA.md` o `VOCI.md`, aggiorna anche lì.
- Di' all'utente quante battute hai cambiato e quali hai tagliato, con il prima e il dopo delle più importanti.

## Da dove viene

I difetti 1–4 e 6–7 adattano al dialogo parlato lo schema della skill *humanizer* di blader (licenza MIT),
che è pensata per la prosa in inglese. Lo stile comico e il ritmo vengono da `Docs/Salento/VOCI.md`.
