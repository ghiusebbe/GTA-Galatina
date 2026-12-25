# La Gym: le stanze di prova

Piano del 25/12/2026. **A che punto siamo**: le sei stanze della prima tappa e l'atrio sono costruiti e si guardano in 3D (qui sotto).
Nel gioco **non ci sono ancora**: manca il codice che le monta in Unity, quindi nessuno ci ha ancora giocato.

Una mappa piccola, separata dal Salento, con una stanza per ogni meccanica. Si entra, si prova una cosa sola, si vede subito se funziona.

**A cosa serve qui.** In [DA_FARE.md](DA_FARE.md) ci sono 73 capitoli con almeno una cosa mai provata in gioco. Una dozzina sono meccaniche
(combattimento, polizia, traffico, fumo delle gomme, auto lontane...) e uno solo, la HUD coi menu, ha 37 caselle vuote. Queste si provano nella Gym.
Gli altri sono quasi tutti luoghi (Gallipoli, Leuca, Otranto, i monumenti): quelli vanno guardati nella mappa vera, la Gym non li sostituisce.

![La Gym vista dall'alto](gym/pianta.png)

## Come si usa

- Si nasce nell'atrio. Un pannello elenca le stanze: ne scegli una e sei lì, senza camminare.
- Un tasto rimette a posto la stanza: auto, nemici, vita, munizioni.
- Ogni ostacolo ha scritta la misura e una luce: **verde** se è andata come deve, **rossa** se no.
- Ci sono già soldi e tutte le armi. Quello che fai qui non tocca la partita vera.

## Le stanze

| | Stanza | Che cosa si prova | Misure, dal gioco di oggi |
|---|---|---|---|
| 1 | **Corpo** | camminare, saltare, scavalcare, accovacciarsi, cadere | muretti fino a 1,4 m; salto in lungo di circa 5,8 m; ci si fa male da circa 9 m |
| 2 | **Poligono** | mira, rinculo, danno, sparo dal finestrino | sagome a 5, 24, 48, 65, 100 e 150 m: 24 è il limite della doppietta, 48 della mitraglietta, 65 della pistola, 150 del fucile |
| 3 | **Arena** | pugni, sparatorie, chi è a terra, da che parte arrivano i colpi | 1, 3 o 5 nemici, con la mazza o con le armi; muretti da 1 m per le coperture future |
| 4 | **Guida** | spunto, freni, curve, salti, urti, fumo e polvere | da rifare uguali: sportiva 0-100 in 4,3 s, Cinquino in 6,3 s; da 50 all'ora ci si ferma in 7 m; muro spesso 50 cm preso a 155 all'ora |
| 5 | **Menu e schermo** | negozi, officina, telefono, SalentoBet, pausa, ruote, missione fallita e compiuta | un totem per ogni pannello, col mouse, con la tastiera e col pad |
| 6 | **Vicoli e telecamera** | la visuale non entra nei muri, a piedi e in auto | corridoi da 1,2 / 1,6 / 2,5 / 4 m, un gomito, un arco basso |
| 7 | **Autorimessa** | sedersi, sportelli, targhe, stemmi, mani sul manubrio, auto viste da lontano | tutti i 75 mezzi in fila |
| 8 | **Paesino** | semaforo, traffico, passanti, stelle, posto di blocco, come seminare i Carabinieri | quattro isolati e un incrocio, fatti come un paese vero |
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
| ![Atrio e stanza vuota](gym/3d_atrio.jpg) | |

Rispetto al piano sono cambiate tre cose:

- **Guida**: in più due dossi, un cordolo da 15 cm e un pezzo di fondo a onde, per provare le sospensioni.
- **Arena**: in più tre blocchi alti 2,6 m, per vedere se i nemici ti perdono di vista.
- **Rettilineo lungo**: è il lato di levante dell'anello. Ha partenza, cartelli ogni 50 m, riga di frenata coi metri per terra e il muro in fondo.

## In che ordine

1. **Prima tappa: atrio e stanze 1, 2, 3, 4, 5 e 12.** Sono le cose che si sentono di più giocando, e c'è dentro la HUD.
2. **Seconda: 6, 7 e 8.** Il paesino è la stanza più difficile, perché serve una rete di strade vera.
3. **Terza: 9, 10 e 11.**

Ogni tappa si gioca prima di cominciare quella dopo.

## Senza Unity: che cosa si può fare

| | Senza Unity | Con Unity |
|---|---|---|
| Stanze, misure, ostacoli | Tutto. Si guardano in 3D con Blender | |
| Codice | Si scrive e si compila con le librerie di Unity, come è già stato fatto per altre parti | |
| Sapere se funziona davvero | No | Sì |

Per **giocarci** le strade sono due:

- **Unity nel cloud** (consigliata per cominciare). Il sito di Unity costruisce il gioco e dà uno
  [zip da scaricare](https://docs.unity.com/en-us/build-automation/check-build-results/overview): sul PC Windows si apre e si gioca, senza
  installare Unity. Serve un account. La preparazione è in [PROVE_CLOUD.md](PROVE_CLOUD.md), con i limiti del piano gratuito. **Non l'abbiamo
  mai usato**: la prima volta può volerci qualche tentativo.
- **Unity sul PC**, versione 6000.6.3f1. Più comodo quando si ritocca una stanza tante volte, perché non si aspetta ogni volta la costruzione.

## La regola da qui in poi

Una meccanica nuova nasce nella stanza vuota. Quando funziona diventa una stanza sua, e solo allora va nel Salento.
La prima candidata è **muoversi di nascosto** (vista, udito e giri di guardia dei nemici): è la base dei covi in [ATTIVITA_IDEE.md](ATTIVITA_IDEE.md).

## Note per chi la costruisce

**Una seconda mappa, non una scena vuota.** Senza `SalentoWorld` costruito si fermano `WantedSystem`, `SalentoNavMesh`, fumo e polvere
(`Car.UpdateRuote`), minimappa e mappa grande. Con una mappa piccola gira il codice vero, e la Gym prova il gioco e non una sua copia.

- **Mappa**: `SalentoWorldData.LoadFromResources(path)` accetta già il nome del file; `SalentoWorld.Build` lo chiama senza. Basta un campo
  `mappa` che per la Gym vale `Salento/gym_world`: costa di pochi punti (il mare serve alla stanza 9), un paese, nessun ulivo (`oliveGroves = 0`).
- **File del Salento da non leggere nella Gym**: `rilievo`, `suolo`, `negozi`, `segnali_strade`, `cartelli`, `strade`. Oggi si caricano sempre.
  Senza `rilievo` la mappa viene in piano da sola (`Rilievo.Quota` dà 0).
- **Strade**: quelle che non stanno in `strade.json` passano da `Curvify`, che le fa serpeggiare. Il rettilineo deve portarsi i suoi punti.
- **Stanze** (fatto): `Resources/Salento/gym.json` lo scrive `Tools/genera_gym.py`, che in cima spiega ogni campo. Si cambia lo script, mai il JSON.
  `validate_salento.py` dà errore se il JSON è rimasto indietro e avvisa se in `Ped.cs` o `Weapons.cs` cambiano i numeri su cui sono misurate le stanze.
- **Foto** (fatto): `Tools/anteprima_gym.py` costruisce le stanze in Blender dallo stesso JSON. I comandi sono in cima al file.
- **Montarle in Unity** (da fare): `World/Gym.cs` con `MeshBatcher` (collider accesi), `Car.Create`, `PedAI.Spawn`. I pezzi con `g` (sagome, coni, luci,
  ascensori, totem) sono oggetti a sé: cadono, si accendono o si toccano, quindi non vanno uniti agli altri. `mezzi`, `nemici` e `prove` sono già nel JSON.
- **Paesino**: un file `towns/` come gli altri, così semafori, traffico e pedoni sono quelli veri.
- **Avvio**: `SalentoBootstrap.OnSceneLoaded` guarda il nome della scena: aggiungere `Gym`. `BuildWindows` mette nell'eseguibile solo la scena
  Salento: ci va anche la Gym, con un modo per aprirla.
- **Salvataggio**: `SalentoSave` usa una chiave sola in `PlayerPrefs`. La Gym ne usa un'altra, se no cancella la partita vera.
- **Missioni**: `MissionManager` carica tutta la cartella `missions/`. La missione finta sta in una cartella sua e non deve comparire nel gioco.
- **Pannelli**: `Missions/Menu.cs` per l'elenco delle stanze; le scritte a schermo passano da `Hud.Posto`.
- **Prova automatica**: dallo stesso `gym.json`, una prova in `ProveAutomatiche.cs` fa girare gli ostacoli con un esito misurabile (scavalca o no,
  tempo 0-100, metri di frenata). Così le stesse luci verdi e rosse arrivano dal cloud senza giocare.
- **Numeri di oggi**: `Core/Ped.cs` (corsa 5,5 m/s, salto 5,2 m/s, `TryVault` da 0,4 a 1,4 m, caduta: gesto oltre 8,5 m/s, danno oltre 13),
  `Core/Weapons.cs` (portate). Gradini (30 cm) e pendenza (45°) sono i valori di partenza del `CharacterController`: nel codice non sono impostati.
- **Da misurare**: quanto ci mette a caricarsi. Deve essere questione di secondi, se no non serve.
