# La Gym: le stanze di prova

Piano del 25/12/2026. **A che punto siamo**: le prime due tappe (atrio e stanze da 1 a 8, più la 12) sono nel gioco, stanze e codice.
Il codice compila con le librerie di Unity 6000.6.3, ma **nessuno ci ha ancora giocato**: vedi [che cosa è stato provato](#che-cosa-è-stato-provato).

Una mappa piccola, separata dal Salento, con una stanza per ogni meccanica. Si entra, si prova una cosa sola, si vede subito se funziona.

**A cosa serve qui.** In [DA_FARE.md](DA_FARE.md) ci sono 73 capitoli con almeno una cosa mai provata in gioco. Una dozzina sono meccaniche
(combattimento, polizia, traffico, fumo delle gomme, auto lontane...) e uno solo, la HUD coi menu, ha 37 caselle vuote. Queste si provano nella Gym.
Gli altri sono quasi tutti luoghi (Gallipoli, Leuca, Otranto, i monumenti): quelli vanno guardati nella mappa vera, la Gym non li sostituisce.

![La Gym vista dall'alto](gym/pianta.png)

## Come si usa

**Per entrarci**: nel gioco, *Pausa* → **Gym: le stanze di prova**. Il gioco si chiude e si riapre lì; per uscire, *Pausa* → **Torna al Salento**.
In Unity c'è anche il menu **Salento → Gym: prova le stanze**.

| | Tastiera | Pad |
|---|---|---|
| Elenco delle stanze: ne scegli una e sei lì | **G** o **Tab** | **Back** |
| Rimetti a posto la stanza (mezzi, sagome, nemici, lampade, stelle, vita) | **N** | prima voce dell'elenco |
| Bottoni per terra, ascensori, totem | **E** | **Croce su** |

- Ogni ostacolo ha scritta la misura e, nella stanza Corpo, una lampada: **verde** se è andata come deve, **rossa** se no. Come deve può voler dire che *non* si passa.
- Il risultato esce anche in alto, coi numeri: vita persa cadendo, metri della sagoma colpita, tempo da 0 a 100, metri di frenata, coni toccati.
- Nell'Arena scegli quanti nemici e che cosa hanno in mano.
- Nei **Vicoli** la lampada dice se la visuale è entrata in un muro, e per quanti secondi: attraversa ogni passaggio girandola. Per ripartire ci sono quattro mezzi all'ingresso.
- Nell'**Autorimessa** un bottone apre e chiude tutti gli sportelli. Dal cerchio arancio, le auto oltre la riga blu sono quelle leggere: la differenza non si deve notare.
- Nel **Paesino** traffico e passanti compaiono quando entri. Appena dentro, a destra, tre bottoni: una stella, tre stelle, posto di blocco. Quando li semini esce il tempo.
- Se muori, dopo due secondi e mezzo sei di nuovo alla porta della stanza.
- Ci sono già soldi e tutte le armi. Quello che fai qui ha un salvataggio suo e non tocca la partita vera. È sempre mattina e c'è sempre il sole.

## Le stanze

| | Stanza | Che cosa si prova | Misure, dal gioco di oggi |
|---|---|---|---|
| 1 | **Corpo** | camminare, saltare, scavalcare, accovacciarsi, cadere | muretti fino a 1,4 m; salto in lungo di circa 5,8 m; ci si fa male da circa 9 m |
| 2 | **Poligono** | mira, rinculo, danno, sparo dal finestrino | sagome a 5, 24, 48, 65, 100 e 150 m: 24 è il limite della doppietta, 48 della mitraglietta, 65 della pistola, 150 del fucile |
| 3 | **Arena** | pugni, sparatorie, chi è a terra, da che parte arrivano i colpi | 1, 3 o 5 nemici, con la mazza o con le armi; muretti da 1 m per le coperture future |
| 4 | **Guida** | spunto, freni, curve, salti, urti, fumo e polvere | da rifare uguali: sportiva 0-100 in 4,3 s, Cinquino in 6,3 s; da 50 all'ora ci si ferma in 7 m; muro spesso 50 cm preso a 155 all'ora |
| 5 | **Menu e schermo** | negozi, officina, telefono, SalentoBet, pausa, ruote, missione fallita e compiuta | un totem per ogni pannello, col mouse, con la tastiera e col pad |
| 6 | **Vicoli e telecamera** | la visuale non entra nei muri, a piedi e in auto | corridoi da 1,2 / 1,6 / 2,5 / 4 m, un anello con due gomiti, un arco da 2,3 m, un portico |
| 7 | **Autorimessa** | sedersi, sportelli, targhe, stemmi, mani sul manubrio, auto viste da lontano | tutti i 75 mezzi, col nome per terra; da 40 m in là le auto sono quelle leggere |
| 8 | **Paesino** | semaforo, traffico, passanti, stelle, posto di blocco, come seminare i Carabinieri | quattro isolati, un incrocio, due vicoli e una piazza: lo costruisce lo stesso codice dei paesi veri |
| 9 | **Porto e nuoto** | entrare in acqua, nuotare, salire e scendere dalla barca | spiaggia in pendenza, un molo, gozzo e motoscafo |
| 10 | **Camerino** | personaggi, vestiti, movimenti, luce di giorno e di notte | 67 personaggi e i 7 vestiti del giocatore |
| 11 | **Missione finta** | tutti i tipi di passo in fila, poi morire apposta e *Riprova* | i 22 tipi di passo usati nelle 63 missioni |
| 12 | **Stanza vuota** | la prossima meccanica | |

I jet restano fuori: hanno già la loro prova automatica nella base vera ([PROVE_CLOUD.md](PROVE_CLOUD.md)).

Ecco com'è fatta una stanza da vicino:

![La stanza Corpo, con le misure](gym/corpo.png)

## Le stanze pronte, in 3D

Sono foto fatte con Blender, non del gioco. **Arancio** = ci devi riuscire, **blu** = non ci devi riuscire. L'omino è alto 1,75 m, come nel gioco.

| | |
|---|---|
| ![Tutta la Gym](gym/3d_insieme.jpg) | ![Corpo](gym/3d_corpo.jpg) |
| ![Poligono](gym/3d_poligono.jpg) | ![Arena](gym/3d_arena.jpg) |
| ![Guida](gym/3d_guida.jpg) | ![Menu e schermo](gym/3d_menu.jpg) |
| ![Atrio e stanza vuota](gym/3d_atrio.jpg) | ![Vicoli](gym/3d_vicoli.jpg) |
| ![Autorimessa](gym/3d_autorimessa.jpg) | ![Paesino](gym/3d_paesino.jpg) |

Il **paesino** è diverso dalle altre: case, balconi, lampioni e strisce li ha costruiti il codice del gioco, fatto girare fuori da Unity. Colori e luci sono di Blender, e nelle foto
mancano auto e gente.

Rispetto al piano sono cambiate tre cose:

- **Guida**: in più due dossi, un cordolo da 15 cm e un pezzo di fondo a onde, per provare le sospensioni.
- **Arena**: in più tre blocchi alti 2,6 m, per vedere se i nemici ti perdono di vista.
- **Rettilineo lungo**: è il lato di levante dell'anello. Ha partenza, cartelli ogni 50 m, riga di frenata coi metri per terra e il muro in fondo.

## In che ordine

1. **Prima tappa: atrio e stanze 1, 2, 3, 4, 5 e 12.** Sono le cose che si sentono di più giocando, e c'è dentro la HUD.
2. **Seconda: 6, 7 e 8.** Fatta. Il paesino era la stanza più difficile, perché serve una rete di strade vera.
3. **Terza: 9, 10 e 11.**

Ogni tappa si gioca prima di cominciare quella dopo.

## Senza Unity: che cosa si può fare

| | Senza Unity | Con Unity |
|---|---|---|
| Stanze, misure, ostacoli | Tutto. Si guardano in 3D con Blender | |
| Codice | Si scrive e si compila con le librerie di Unity | |
| Sapere se funziona davvero | No | Sì |

Per **giocarci** le strade sono due:

- **Unity nel cloud** (consigliata per cominciare). Il sito di Unity costruisce il gioco e dà uno
  [zip da scaricare](https://docs.unity.com/en-us/build-automation/check-build-results/overview): sul PC Windows si apre e si gioca, senza
  installare Unity. Serve un account. La preparazione è in [PROVE_CLOUD.md](PROVE_CLOUD.md), con i limiti del piano gratuito. **Non l'abbiamo
  mai usato**: la prima volta può volerci qualche tentativo.
- **Unity sul PC**, versione 6000.6.3f1. Più comodo quando si ritocca una stanza tante volte, perché non si aspetta ogni volta la costruzione.

## Che cosa è stato provato

Tutto **fuori da Unity**, il 25/12/2026:

- Il codice compila, sia per il gioco sia per l'editor (tranne `ProveAutomatiche.cs`, che lì non si può compilare e non è stato toccato).
- I pezzi delle stanze della prima tappa, costruiti dal codice del gioco, hanno le misure e le facce giuste.
- Un omino e un'auto simulati hanno fatto le 22 prove della stanza Corpo e sei di quelle di Guida: 22 lampade verdi su 22.
- Il cunicolo da 1,3 m era rosso per un difetto del gioco: accovacciandosi Uccio non diventava più basso. **Corretto** in `Ped.cs`: il corpo scende da 1,75 a 1,10 m.
  Provato con PhysX, il motore fisico di Unity, da solo: in piedi si ferma all'imbocco, accovacciato entra, sotto il soffitto non si rialza, fuori sì.
- **Da guardare: il gradino da 40 cm.** Deve fermarlo, ma con PhysX dipende da un'impostazione di Unity che da fuori non si vede: con una si ferma, con l'altra sale. Se giocando la lampada
  viene rossa, Uccio sale davvero 40 cm: o va bene così, e si cambia l'attesa in `genera_gym.py`, o gli si abbassa il passo in `Ped.cs`.
- In piedi, all'imbocco del cunicolo da 1,9 m, PhysX lo faceva inceppare quasi un secondo: per salire i gradini lo solleva di 30 cm a ogni passo. **Corretto** in `Ped.cs` (`Sblocca`):
  chi si blocca prova col passo corto. Con PhysX da solo passa senza fermarsi sotto porte da 1,8 a 2 m, anche correndo e di sbieco; gradini, scale e salite sono come prima.

Della seconda tappa, sempre fuori da Unity:

- **Paesino**: il codice vero lo costruisce senza errori. Sulla sua rete 1.500 giri di auto a caso non sono mai usciti dalla stanza, ogni via ha traffico, il semaforo ferma chi arriva,
  il posto di blocco cade sul corso dopo l'incrocio, e ci sono circa 40 auto ferme.
- **Vicoli**: la telecamera del gioco, rifatta uguale, ha attraversato i sette passaggi 964 volte, a piedi e in auto.
  **Ha trovato un difetto del gioco**: camminando accanto a un muro con la visuale girata di pochi gradi, un angolo dell'immagine entrava di qualche centimetro nel muro e lì si vedeva attraverso (94 volte su 964).
  Succedeva perché l'immagine cominciava a 30 cm dalla telecamera, che dai muri si tiene a 25. **Corretto** in `Player.cs` (`FollowCamera`), per tutto il gioco: ora comincia più vicino, quanto basta per lo
  schermo e il campo visivo del momento (22 cm su uno schermo normale). Rifatta la prova con schermi da 4:3 a 32:9, mirando e in velocità: 0 volte su 964.
- **Autorimessa**: nessun mezzo tocca l'altro, con le misure vere. Lo controlla anche `validate_salento.py`.

Da guardare giocando: che la Gym si apra e si chiuda dalla pausa, che i totem aprano i pannelli, che le scritte si leggano dal verso giusto, che i nemici girino
attorno ai muretti, e che le lampade dicano le stesse cose con la fisica vera. Nel paesino: che auto e passanti compaiano senza scatti e che i Carabinieri si riescano a seminare
nei vicoli. Nel Salento, all'aperto: che da lontano strisce, finestre e insegne non sfarfallino più di prima (è il rischio della correzione alla visuale). Nell'autorimessa: che i 75 mezzi non facciano rallentare il gioco.

## La regola da qui in poi

Una meccanica nuova nasce nella stanza vuota. Quando funziona diventa una stanza sua, e solo allora va nel Salento.
La prima candidata è **muoversi di nascosto** (vista, udito e giri di guardia dei nemici): è la base dei covi in [ATTIVITA_IDEE.md](ATTIVITA_IDEE.md).

## Note per chi la costruisce

**Una seconda mappa, non una scena vuota.** Senza `SalentoWorld` costruito si fermano `WantedSystem`, `SalentoNavMesh`, fumo e polvere
(`Car.UpdateRuote`) e minimappa. Con una mappa piccola gira il codice vero, e la Gym prova il gioco e non una sua copia.

| Dove | Che cosa c'è |
|---|---|
| `Tools/genera_gym.py` | Le stanze: pezzi, scritte, mezzi, nemici, prove. Scrive `gym.json`, `gym_paesino.json` (la stanza 8, nel formato di `towns/`), le texture a quadretti e la pianta del radar. Si cambia questo, mai il JSON |
| `Resources/Salento/gym_scene.json` | Le missioncine dei totem (telefonata, dialogo, fallita, compiuta), nel formato di [MISSIONI.md](MISSIONI.md) |
| `World/Gym.cs`, `Gym.Costruzione.cs` | Se si è nella Gym (`Gym.Attiva`), come si riavvia, lettura dei dati, forme, lampade, coni, scritte |
| `World/SalentoWorld.Gym.cs` | Il mondo: terra, strade, posti dei totem. Rilievo, negozi e cartelli del Salento non si caricano |
| `Missions/GymStanze.cs` | Pannello, spostamenti, "rimetti a posto", nemici, bottoni |
| `Missions/GymStanze.Prove.cs` | Le misure e le lampade |
| `Missions/GymStanze.Paese.cs` | I bottoni di paesino e autorimessa, il traffico che si accende solo lì, il tempo per seminare i Carabinieri |
| `Editor/GymEditor.cs` | La voce di menu, e il Play che riparte dalla parte giusta |

- **Avvio**: la scena è sempre `Salento`; `Gym.Attiva` si decide all'inizio (argomento `-gym`, o il menu nell'editor) e `SalentoBootstrap.AvviaGym` accende
  gli stessi sistemi senza quello che riempie i paesi. Per passare da una mappa all'altra il gioco si chiude e si riapre: così niente resta a metà.
- **Un pezzo nuovo di gioco che cerca paesi, luoghi o sistemi** deve reggere anche quando non ci sono: nella Gym mancano lavori, barche, jet, base militare e briscola.
  I paesi sono due, uno dentro l'altro: `gym` (tutta la mappa) e `gym_paesino` (la stanza 8). `GetNearestTown` dà il secondo solo a chi è vicino.
- **Una stanza nuova**: si scrive in `genera_gym.py`, si alza `Gym.TappaFatta` e, se ha una misura di tipo nuovo, si aggiunge il suo caso in `GymStanze.Prove.cs`.
- **Log**: ogni esito finisce anche nel log con `[Gym]` davanti.
- **Paesino**: `gym_paesino.json` non sta in `towns/` perché lì gli strumenti della mappa prendono tutto. `TrafficManager.maxCars` e `PedestrianManager.maxPeds` sono 0 finché non si entra
  nella stanza; `soloInPaese` tiene il traffico fuori da viale e anello, e le `svolte` vietate gli impediscono di uscire. Le Gazzelle vanno dappertutto.
- **I mezzi** nascono quando ci si avvicina alla loro stanza, due per fotogramma. Un veicolo nuovo in `veicoli.json` va da solo nell'autorimessa: si rilancia `genera_gym.py` (se no il validatore avvisa).
- **Porto** (terza tappa): serve una costa vera; oggi la Gym è tutta terra.
- **Prova automatica** (da fare): dalle stesse `prove`, una in `ProveAutomatiche.cs` che guidi omino e auto, così le luci arrivano dal cloud senza giocare.
- **Numeri di oggi**: `Core/Ped.cs` (corsa 5,5 m/s, salto 5,2 m/s, `TryVault` da 0,4 a 1,4 m, caduta: gesto oltre 8,5 m/s, danno oltre 13),
  `Core/Weapons.cs` (portate). Gradini (30 cm) e pendenza (45°) sono i valori di partenza del `CharacterController`: nel codice non sono impostati.
  Se cambiano, `validate_salento.py` avvisa.
- **Da misurare**: quanto ci mette a caricarsi (lo scrive nel log). Deve essere questione di secondi, se no non serve.
