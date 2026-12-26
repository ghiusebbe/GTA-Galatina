# Come si scrive una missione

Ogni missione è un file JSON in `Assets/Salento/Resources/Salento/missions/`. Non serve toccare il codice C#.
Dopo ogni modifica lancia il controllo:

```bash
python3 Tools/validate_salento.py     # errori nei luoghi, nei tag, nei prerequisiti
python3 Tools/preview_map.py          # rigenera Docs/Salento/mappa_anteprima.png
python3 Tools/anteprima_missione.py <id> <immagine.png>   # distanze, timer e punti di una missione
```

## Struttura

```json
{
  "id": "c1_02_pasticciotti",
  "chapter": 1,
  "title": "Pasticciotti caldi",
  "dialectTitle": "Pasticciotti caudi",
  "giver": "Zio Cosimo",
  "startPoi": "galatina_pasticceria",
  "startOffset": { "x": 3, "y": -6 },
  "requires": ["c1_01_lu_ritornu"],
  "summary": "Testo per il diario (tasto J).",
  "steps": [ ... ],
  "reward": 150,
  "outro": "Com'è andata a finire: si legge nel riepilogo, fino a circa 190 caratteri."
}
```

- `startPoi` / `poi`: id di un luogo (`pois`) o di una città (`towns`) di `world.json`.
- `offset`: spostamento in metri dal luogo (`x` = est, `y` = nord).
- `chapter`: capitolo della storia; **0 = missione secondaria** (colonna verde, sezione a parte nel diario).
- `repeatable`: `true` per le missioni che si possono rifare (consegne, gare): tornano disponibili dopo ogni completamento.
- `requires`: missioni da completare prima. Una missione è disponibile quando tutte quelle richieste sono completate:
  sulla mappa compare una colonna gialla, e premendo **Y** dentro il cerchio si inizia.
- Tasti nei testi: scrivili fra graffe, `"premi {E}"`. Nell'`outro` e nel testo dell'obiettivo il gioco mette il nome giusto
  per tastiera o pad in uso ("E" oppure "Croce su"). Mai "premi E" scritto a mano: col pad sarebbe sbagliato.

## Tipi di passo

| `type` | Campi | Cosa fa |
|---|---|---|
| `dialogue` | `lines: [{speaker, text, it, duration}]` | Sottotitoli uno dopo l'altro (Spazio per saltare). `it` = traduzione dal dialetto. |
| `goto` | `poi, offset, radius, text` | Raggiungi il punto. |
| `deliver` | come `goto` + `vehicleTag, passaggio` | Raggiungi il punto **a bordo** del veicolo indicato. Con `passaggio: true` è una tappa in corsa: ci si passa senza fermarsi e i passeggeri restano a bordo (senza, scendono all'arrivo). |
| `spawnVehicle` | `tag, poi, offset, heading, model, mustSurvive, locked` | Crea un veicolo. Con `locked: true` è chiuso a chiave: chi prova a salirci legge «Chiusa a chiave», e si apre al passo `enterVehicle` con lo stesso `tag`. |
| `enterVehicle` | `tag, text` | Sali sul veicolo. |
| `spawnPeds` | `tag, poi, offset, heading, model` o `models[], count, behaviour, weapon` (`-1` = disarmato)`, andatura, mustSurvive` | Crea personaggi: `behaviour` = `idle` (fermi), `hostile` (ti attaccano), `ally` (ti seguono). Se vengono subito dopo un `goto`, compaiono già quando sei a 90 m (fermi; i nemici ti attaccano quando arrivi), così non spuntano dal nulla davanti a te. Chi deve entrare in scena va creato subito prima del suo dialogo e fatto arrivare con `cammina`. |
| `killAll` | `tag, text` | Elimina tutti i personaggi col tag. |
| `escape` | `tag, radius, text` | Allontanati di `radius` metri dai personaggi col tag. |
| `chase` | `tag, count, model, models, weapon, radius, text` | Inseguimento armato: `count` auto (modello `model`, 580 se manca) con scagnozzi (`models`) che ti inseguono e sparano dal finestrino con `weapon`. Finisce quando ogni auto è distrutta, il tiratore è morto o l'hai seminata a più di `radius` metri (170 se manca). Se scendi e ti sono addosso, scendono e ti attaccano a piedi. |
| `protect` | `tag, seconds` | Resisti `seconds` secondi: se il tag muore, missione fallita. |
| `timer` / `clearTimer` | `seconds` | Avvia / ferma il limite di tempo (a zero la missione fallisce). |
| `wait` | `seconds` | Pausa. |
| `setHour` | `hour, minute` | Cambia l'ora del giorno (missioni notturne). |
| `giveWeapon` | `weapon` | Dà un'arma al giocatore. |
| `despawn` | `tag` | Rimuove i personaggi/veicoli col tag. |
| `incendio` | `tag, poi` | Dà fuoco al luogo: gli oggetti passano subito da "prima" a "dopo" e i "fuochi" si accendono, con una colonna di fumo che si vede da lontano (vedi sotto). Mettilo quando il giocatore è lontano, a inizio missione. `despawn` col tag spegne: fiamme in pochi secondi, fumo in un minuto. Il fuoco non fa male. |
| `fuochiArtificio` | `tag, poi, offset` | I fuochi di una festa, sparati da quel punto: vanno avanti finché la missione finisce (o al `despawn` del tag), poi chiudono col gran finale e la batteria di colpi. Solo di notte (`setHour` prima). Metti il punto a 200-300 m da dove si gioca, dalla parte dove il giocatore guarda: più vicino bisogna alzare la testa. |
| `scoppio` | `poi, offset, radius` | Una carica che salta in quel punto (bancomat, cassaforte): botto, fuoco e danni a persone e mezzi entro `radius` metri (7 se manca), pieni al centro e zero al bordo. Prima fai allontanare il giocatore con un `goto`, e tieni chi ha `mustSurvive` fuori dal raggio. |
| `message` | `text, seconds` | Scritta grande al centro. |
| `bet` | `text, minStake` | Apre la Sala Slot & Virtualini (`SalentoActivities`) e attende che il giocatore completi una giocata. |
| `heal` | `amount` | Ripristina `amount` punti vita al giocatore (`0` = cura completa). |
| `playAs` | `model, poi, offset, heading, text` | Da qui si gioca con un altro personaggio (`7` = Gino, `0` = Uccio): stesso corpo, altro aspetto. Con `poi` il giocatore riparte da lì; `text` è la scritta grande. Nelle battute il giocatore si chiama col suo nome (`Gino`), e `Uccio` diventa un personaggio normale: va creato con `spawnPeds` (model 0) e messo nel `cast`. Se la missione riesce il cambio resta nel salvataggio (`playerModel`); se fallisce torna chi era. |
| `attack` | `tag` | I personaggi col tag (anche quelli appena usati in una scena) attaccano il giocatore. |

## Luoghi che cambiano con una missione

Un luogo di `world.json` può avere oggetti che ci sono solo prima o solo dopo una missione (esempio: `uliveto_nonna`, ulivi secchi che
diventano ulivi bruciati col cartello del parco):

```json
"cambi": [{ "missione": "c1_03_gli_ulivi",
            "prima": "ulivo_secco_1:-14,-13.7,0.8;erba_secca:-18.2,-3.5",
            "dopo": "uliveto_bruciato_1:-14,-13.7;uliveto_cartello:-9.6,-10.2,1,292",
            "fuochi": "-14,-13.7,0.8" }]
```

- `prima` e `dopo`: come `arredi`, cioè `nome:x,z[,scala[,giro]]` separati da `;`, in metri dal luogo già girato da `heading` (`giro` in gradi).
- `fuochi`: `x,z[,forza]` (forza da 0 a 1), servono solo al passo `incendio`.
- Decide il salvataggio: missione compiuta = "dopo". Se la missione fallisce il luogo torna com'era, ma solo quando il giocatore è a più di 300 m.

## Scene animate (come nei GTA)

Ogni `dialogue` diventa una scena se chi parla è lì vicino: bande nere, telecamera che stacca su chi parla e si muove piano,
chi parla gesticola, chi ascolta si gira, sposta il peso e ogni tanto annuisce. Al volante o al telefono resta coi soli sottotitoli.

- **`cast`** (nella missione): `[{"name": "Zio Cosimo", "tag": "cosimo"}]` lega il nome in `speaker` al personaggio. "Uccio" è sempre il giocatore.
  Si può omettere: chi parla viene cercato da solo tra i `spawnPeds` (una parola del nome di 4+ lettere nel tag, o nel `nome` del modello in
  `personaggi.json`). Le voci `(al telefono)` restano senza corpo.
- **`nota`** (nella battuta): nota di recitazione. Se manca `mood`, l'umore si ricava dalle parole chiave (ride, urla, supplica, stanco, sorpreso, disprezzo...);
  "pausa" allunga la battuta.
- **In auto**: se la scena parte con Uccio al volante e il passo dopo è un `goto`/`deliver`, la meta si vede subito; un urto interrompe la battuta,
  che riparte quando la guida torna tranquilla, e se il `deliver` chiede la macchina la chiacchierata aspetta che risali. Chi parla nella scena dopo
  un `enterVehicle` e sta entro 40 m sale con Uccio (nascosto, come l'autista) e scende all'arrivo del `goto`/`deliver`.
- **`mood`** (nella battuta): `felice`, `triste`, `arrabbiato`, `sorpreso`, `paura`, `disperato`, `disgusto`, `boh`. Cambia il corpo di chi parla
  (protesta, testa bassa, mani nei capelli, apre le mani sorpreso, ridacchia, prega a mani giunte, fa no con la testa, alza appena le spalle)
  e, per chi ha la faccia animata (Uccio e i personaggi della storia), sopracciglia, occhi e bocca. Chi parla muove le labbra sulla battuta. Se chi parla ha già
  un'azione nella battuta (un pugno, una camminata), quella vince sull'umore.
- **`shot`** (nella battuta): `campo` (tutti e due di lato), `spalle` (dietro chi ascolta), `primo` (primo piano), `alto`. Se manca si alternano da sole.
- **`actions`** (nella battuta): cosa fanno i personaggi mentre si parla. `who`/`target` = tag o "Uccio"; un'azione su un tag vale per tutti i suoi personaggi.

| `act` | Campi | Cosa fa |
|---|---|---|
| `cammina` / `corri` | `target` o `poi`+`offset` (o solo `offset` dalla posizione attuale) | Va lì; i compagni dello stesso tag si mettono di fianco. |
| `guarda` | `target` | Si gira verso il target. |
| `colpisci` / `calcia` | `target` | Gancio o calcio: il target finisce a terra e si rialza. |
| `spara` | `target` (o in aria), `weapon` | Spara. |
| `arma` | `weapon` | Prende in mano l'arma. |
| `sale` / `scende` | `target` = tag del veicolo | Sale in auto (o sulla Vespa) / scende. |
| `andatura` | `andatura` | Da qui alla fine della scena cammina e sta fermo in un altro modo. Il campo si può mettere anche su un'altra azione (`cammina` con `"andatura": "marcia"`). |
| uno stato animato | | `Fuma`, `Telefono`, `Braccia`, `Gesticola`, `Guarda`, `Riparati`, `Atterrato`, `Calcio`, `Gancio`, `Mazzata`. |

**Gesti dei dialoghi** (`Resources/Salento/gesti.json`): li sceglie il gioco, non serve scriverli. Chi ha un tono normale parla con uno dei `Discorre`, chi ha un `mood` con quelli
di quell'umore, chi ascolta fa uno degli `Ascolta` (teso se l'altro è arrabbiato) e una volta su tre fa sì con la testa. Una battuta che comincia con «Sine», «No» o «Boh» si dice anche con la testa.
Anche questi si possono chiedere come `act`: `Discorre1`...`5`, `Protesta`, `Accusa`, `Agitato`, `Supplica`, `Abbattuto`, `Manineicapelli`, `Ridacchia`, `Ascolta1`...`3`, `AscoltaTeso`,
`Annuisce1`, `Annuisce2`, `Nega1`, `Scrolla1`, `Stupito`; le donne fanno da sole la loro versione. Chi sta in una posa chiesta da un'azione la tiene mentre ascolta; quando parla tiene solo telefono, sigaretta e riparo.
Chi ha un'arma da fuoco in pugno non gesticola. Uccio (o Gino) la mette via da solo per tutta la scena, se nessun altro di quelli che parlano è armato; con le azioni `arma` e `spara` la riprende.

**Andature** (`Resources/Salento/andature.json`): `vecchio`, `manidietro`, `tasche`, `robusto`, `spavaldo`, `spallate`, `fiero`, `marcia`, `prete`, `turista`,
`telefono`, `fretta`, `arrabbiato`, `triste`, `felice`, `zoppo`, `inseguito` (si guarda alle spalle), `ubriaco`, `furtivo`, e `normale` (come tutti).

- Ogni personaggio ha la sua in `personaggi.json` (`andatura`; per la folla `andature` dell'archetipo, coi pesi). In `spawnPeds` il campo `andatura` la cambia per tutta la missione.
- Se chi parla sta camminando e la battuta ha un `mood`, prende da solo quella dell'umore: `arrabbiato`, `triste` (anche `disperato`), `felice`, `inseguito` (`paura`).
- Molte sono lente (0,6-1 m/s contro 1,6). Da solo il gioco usa un'andatura lenta solo se il personaggio arriva in 6 secondi, altrimenti cammina normale; quella scritta nell'azione
  invece vale sempre: controlla che la strada sia corta, perché a fine scena chi è ancora per via si ferma.

Esempio (`c1_01_lu_ritornu.json`): gli esattori arrivano camminando, uno spinge a terra lo zio, poi `attack` li fa combattere.
```json
{ "speaker": "Esattore", "text": "Mesciu Cosimu! Ete fine mese.", "shot": "campo",
  "actions": [ { "who": "esattori", "act": "cammina", "target": "cosimo" } ] }
```

La missione **fallisce** se il giocatore muore, se scade il timer o se muore/esplode qualcosa con `mustSurvive: true`.
Tutto ciò che la missione ha creato viene rimosso alla fine.

## Id dei modelli (dai file di San Andreas)

Personaggi, veicoli e armi sono tutti del progetto; il campo `model` usa ancora la vecchia numerazione di San Andreas,
tenuta per non riscrivere le missioni. I numeri validi sono quelli di `veicoli.json`, `personaggi.json` e `Core/Weapons.cs`.
Gli id usati nella storia sono qui sotto: **verificali in gioco** (menu di pausa → Peds / Vehicles)
e cambiali nei JSON se un personaggio non "somiglia" al ruolo.

| Ruolo | Id | | Veicolo | Id |
|---|---|---|---|---|
| Zio Cosimo (anziano) | 44 | | Motorino | 462 |
| Nonna Tetta (anziana) | 39 | | Pick-up da campagna | 478 |
| Padre Vito (prete) | 68 | | Berlina | 445 |
| Ninetta | 40 | | Furgone | 418 |
| Mesciu Ninu / un pescatore qualsiasi | 900 / 32 | | Auto di Scrascia | 409 |
| Ottavio Scrascia | 113 | | | |
| Avv. Carrozzo / Ing. Marra | 147 | | **Arma** | **Id** |
| Gino (barista) / Don Mimmo (meccanico) | 7 / 50 | | Mazza | 336 |
| Maresciallo Greco (carabiniere) | 280 | | Pistola | 346 |
| Uomini di Scrascia | 124–127 | | Doppietta | 350 |
| Ladri e teppisti | 21, 28, 29 | | Apetta | 600 |
| | | | Fucile da caccia | 357 |
| Secondaria di Tuglie: sposa, sposo, testimone, suocera, comare, vecchio delle macchine | 906–911 | | Mitraglietta | 352 |
| Secondaria di Casarano: i due calzolai gemelli (912 Tore, 913 Carminu), 914 Damianu, 915 capubanda, 916–918 musicisti della banda | 912–918 | | | |
| Secondarie di Noha e di Tricase: zia Filomena / za' Nunziata | 928 / 929 | | | |

Le barche non sono usate: il mare del Salento è generato da noi e non ha ancora la fisica dell'acqua.
