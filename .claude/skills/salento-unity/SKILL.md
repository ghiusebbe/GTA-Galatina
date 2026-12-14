---
name: salento-unity
description: Scrivere o correggere codice C# e configurazione Unity di GTA-Galatina (mondo del Salento e nucleo di gioco in Core/), e tenere il gioco fluido. Usala quando l'utente chiede una funzione di gioco, una correzione nel codice, strumenti per l'editor, o quando parla di prestazioni, lag, FPS, draw call, LOD, collisioni.
---

# Codice Unity e prestazioni

Progetto: **Unity 6** (6000.6.3f1, in `C:/Program Files/Unity/Hub/Editor/`). SanAndreasUnity è stato tolto: tutto il codice è
in `Assets/Salento/Scripts/` (namespace `Salento.*`). Il nucleo di gioco è in `Core/`: `Ped` (personaggio), `Car` (veicolo
con WheelCollider), `PedAI`, `PlayerController` + `FollowCamera`, `Weapons`, `Looks` (aspetto: prefab da
`Resources/Salento/Persone|Veicoli`, altrimenti primitive). API Unity 6: `linearVelocity`, `FindAnyObjectByType`.

Compila in batch sul PC dell'utente (serve la licenza attiva in Unity Hub; nelle sessioni cloud Unity non c'è, vedi `CLAUDE.md`):
`"/c/Program Files/Unity/Hub/Editor/6000.6.3f1/Editor/Unity.exe" -batchmode -nographics -projectPath <progetto> -quit -logFile <log>`
poi cerca `error CS` nel log.

## Mappa del codice

| Cartella | Cosa fa |
|---|---|
| `World/SalentoWorld.cs` | Costruisce tutto da `world.json`: costa, paesi, strade, luoghi; posizioni dei POI |
| `World/OsmTownBuilder.cs`, `TownGenerator.cs` | Paesi da OSM o procedurali |
| `World/LandmarkBuilder.cs` | Monumenti: prefab da `Resources/Salento/Landmarks/<id>`, altrimenti forma generata |
| `World/Rilievo.cs` | Quota del terreno (`rilievo.bytes`): `Quota`, `Su`, `A`; `Posa` taglia la geometria sulle facce del terreno |
| `World/MeshBuilder.cs` | `MeshBatcher`: unisce la geometria per materiale in pezzi da ≤ 60.000 vertici |
| `World/SalentoMaterials.cs` | Tavolozza e materiali (la stessa che usano i modelli Blender in `Modelli/kit.py`) |
| `World/SalentoNavMesh.cs` | NavMesh dinamica attorno al giocatore |
| `Missions/` | Missioni da JSON, HUD, marcatori, salvataggi |
| `Editor/` | Menu "Salento": scena, prefab dei monumenti dai modelli |

## Regole per il codice

- **Dati prima del codice**: missioni, luoghi e paesi si cambiano nei JSON. Aggiungi codice solo per un comportamento
  che i dati non possono esprimere, e allora rendilo guidato da un campo JSON.
- Riusa quello che c'è: `MeshBatcher` per la geometria generata, `SalentoMaterials.Get` per i materiali,
  `TryGetPoi` / `RealMetersBetween` per le posizioni. Niente singleton nuovi o manager "che fanno tutto".
- **Il mondo non è piatto.** I costruttori (`OsmTownBuilder`, `LandmarkBuilder`, campagna...) lavorano "in piano":
  `y` è l'altezza dal suolo e `MeshBatcher` posa tutto sul rilievo quando svuota (`Rilievo.Posa`). Lo stesso fanno
  `PropInstancer.Add` e `Lampioni.Add`. Un oggetto creato a mano (`Instantiate`, `new GameObject`, `Car.Create`,
  `Ped.Spawn`) va messo con `Rilievo.Su(p)` (p in piano) o `Rilievo.A(p)` (appoggiato a terra). Le posizioni che
  `SalentoWorld` dà al gioco (`TryGetPoi`, `GetTownCenter`, `FindFreeSpot`) sono già alla quota vera; dentro i
  costruttori non usarne la `y`. Mai scrivere `y = 0` per dire "a terra".
- Niente `Find`, `FindObjectOfType` o `GetComponent` dentro `Update`: prendi i riferimenti una volta e tienili.
- **Oggetti Unity distrutti**: `?.`, `??` e `is null` non vedono la distruzione e trattano l'oggetto come vivo.
  Su tutto ciò che deriva da `UnityEngine.Object` usa `if (x)` o `x == null`.
- **Ricerche nella scena su Unity 6000.6**: `FindAnyObjectByType` e `FindObjectsByType<T>()`. `FindFirstObjectByType` e
  la versione con `FindObjectsSortMode` sono obsolete dalla 6.4. Tutte scorrono la scena: salva il risultato.
- **Rinominare un campo serializzato** ne cancella i valori salvati in scene e prefab: aggiungi
  `[FormerlySerializedAs("vecchioNome")]` (`UnityEngine.Serialization`).
- **Spostare o rinominare un file** sempre insieme al suo `.meta` (`git mv` di tutti e due): un `.meta` nuovo vuol
  dire GUID nuovo e "Missing script" ovunque fosse usato. Un file nuovo non ha bisogno di `.meta`: lo scrive Unity.
  Ogni `MonoBehaviour` sta in un file con lo stesso nome della classe.
- **Ordine di avvio**: in `Awake` solo i riferimenti ai propri componenti; ciò che dipende da altri oggetti va in
  `Start` (tutti gli `Awake` finiscono prima di qualsiasi `Start`, ma l'ordine fra `Awake` non è garantito).
  `OnEnable`/`OnDisable` per iscriversi e disiscriversi dagli eventi.
- **Coroutine**: `SetActive(false)` le ferma (spegnere solo il componente no); se devono ripartire, riavviale in
  `OnEnable`. Crea i `WaitForSeconds` una volta e riusali. Con `async`, passa `destroyCancellationToken` alle attese.
- **API di cui non sei sicuro**: il progetto non è su una LTS, quindi controlla la pagina della versione giusta
  (`docs.unity3d.com/6000.6/Documentation/ScriptReference/`) o i documenti del pacchetto in
  `Library/PackageCache/<pacchetto>@*/Documentation~/`, invece di andare a memoria.
- Gli strumenti dell'editor vanno in `Scripts/Editor/` con `[MenuItem("Salento/...")]`.
- Testi visibili al giocatore in italiano (o dialetto con traduzione, vedi la skill `salento-missioni`).

## Stile PS2 (vedi `Docs/Salento/STILE.md`)

- `Core/PsxLook.cs` sulla camera principale, aggiunto da `SalentoBootstrap`, con `Resources/Salento/PsxPost.shader`: immagine a 480 righe, morbida, dithering leggero. L'HUD in OnGUI resta nitido. Non tornare ai 240p della PS1.
- Priorità dell'utente: **prima le meccaniche**, tante cose da fare. Lista di idee (MIT, senza codice): github.com/raduacg/game-mechanics-optimizations.

## Skill generiche (da usare insieme a questa)

In `.claude/skills/` ci sono sedici skill generiche in inglese, copiate da un catalogo esterno e dal repository ufficiale
di Unity (vedi `THIRD_PARTY/`).
Caricale quando il lavoro tocca il loro argomento. **Le regole di questa skill vincono sempre**, e per ciascuna vale
quanto segue, perché sono scritte per progetti diversi da questo:

| Skill | Quando | Cosa cambia in questo progetto |
|---|---|---|
| `unity-physics` | `Car`, `Boat`, armi, esplosioni, collisioni, trigger | `Ped` usa `CharacterController` (urti in `OnControllerColliderHit`; per spostarlo spegni e riaccendi il controller). Query sempre con `~0, QueryTriggerInteraction.Ignore` e buffer `static` `NonAlloc`. Ignora la parte 2D. |
| `unity-navmesh` | Percorsi, `SalentoNavMesh` | La NavMesh non è cotta: `SalentoNavMesh` la aggiorna attorno al giocatore. I personaggi **non usano `NavMeshAgent`**: chiedono la direzione a `Ped.PathDirection`. Non aggiungere agenti né `NavMeshSurface`. |
| `game-ai` | `PedAI`, `VehicleAI`, `WantedSystem` | `PedAI` è una macchina a stati con `enum Mode` e timer: estendila, niente behavior tree o librerie nuove. Gli esempi sono in GDScript: prendi le regole, non il codice. |
| `performance-optimization` | Lag, scatti, FPS | Vale insieme alla sezione Prestazioni qui sotto. Ignora le parti su Godot, Unreal, Roblox. |
| `audio-design` | `SalentoAudio`, `SalentoRadio`, sirene | Niente `AudioMixer`: i volumi sono `AudioVolumes` moltiplicati nel codice (`m_vol.master * m_vol.<categoria>`), e ogni sorgente nuova deve passare da lì. Abbassare la musica = un moltiplicatore a parte come `uiDuck`. Colpi singoli dal gruppo `m_pool`. |
| `camera-systems` | `FollowCamera` (in `Core/Player.cs`) | Camera scritta a mano, senza Cinemachine: non aggiungere il pacchetto. Lo smorzamento è già `1 - Mathf.Exp(-rate * dt)` in `LateUpdate`: tienilo così. |
| `game-feel` | Colpi, urti, esplosioni che "non si sentono" | Oggi non c'è nessuno scossone, fermo-immagine o rinculo: si parte da zero. Lo scossone è uno scostamento sommato per ultimo in `FollowCamera`. Il fermo-immagine non deve toccare `Time.timeScale` mentre è aperto un menu o una scena animata (`PlayerController.UiOpen`, `CutsceneActive`). |
| `physics-tuning` | Auto che tremano, saltano o attraversano i muri | Passo fisso 0,02 s (`ProjectSettings/TimeManager.asset`), `Car` già con `Interpolate`. Cambia il passo fisso solo con il consenso dell'utente: tocca tutta la guida. |
| `unity-animation` | `Animator` dei personaggi | I parametri sono gli hash `P_*` in `Core/Ped.cs`; le animazioni arrivano da Blender (`Tools/rig_ual.py`, `Tools/esporta_animazioni.py`): un parametro nuovo va aggiunto in tutti e due i posti. |
| `save-systems` | `Missions/SalentoSave.cs` | Il salvataggio è un JSON in `PlayerPrefs`, senza numero di versione. Prima di cambiare o togliere un campo aggiungi una versione e la migrazione dei salvataggi vecchi. Non spostarlo su file senza chiederlo. |
| `shader-programming` | Shader in `Resources/Salento/*.shader` | Pipeline Built-in, shader scritti a mano in ShaderLab/HLSL: niente URP né Shader Graph. Lo stile è quello di `Docs/Salento/STILE.md`. |

Le cinque qui sotto sono di Unity e sono scritte per il **Unity CLI** (`unity command ...`), che qui non c'è. Dove dicono
di usarlo: se nella sessione ci sono gli strumenti UnityMCP (`read_console`, `execute_code`, `run_tests`,
`manage_profiler`) usa quelli, altrimenti compila in batch e chiedi all'utente di provare. Alcune dicono di applicare le
correzioni senza chiedere e di fare un commit a ogni passo: qui valgono le regole dell'utente e della sessione, non quelle.

| Skill | Quando | Cosa cambia in questo progetto |
|---|---|---|
| `fix-3d-physics-collisions` | Un urto o un trigger non scatta, un raggio manca il bersaglio | Diagnosi a liste di controllo. Usala insieme a `unity-physics`; il suo script `CollisionDebugger.cs` va copiato nel progetto solo per la prova e poi tolto con il `.meta`. |
| `project-auditor-fixes` | L'utente chiede un controllo generale del progetto | Su Unity 6000.6 Project Auditor è dentro l'editor. Serve un editor aperto: senza, dillo e fermati. Correzioni a piccoli gruppi. |
| `optimize-audio` | Memoria e peso dei file audio importati (radio, voci) | Molti suoni sono generati dal codice in `SalentoAudio` e non hanno impostazioni d'importazione. Non c'è `AudioMixer`: salta quella parte. |
| `create-ui` | HUD, menu, finestre dell'editor | L'interfaccia è in `OnGUI` (IMGUI): leggi `references/imgui-skill.md` e resta lì. Non migrare a UI Toolkit o uGUI senza chiederlo. |
| `craft-game-floors` | Rifinitura generale: "sembra vuoto", "manca qualcosa" | Usala come lista di cose da controllare. Lo stile è già deciso (`STILE.md`): salta direzione artistica e telemetria, e non installare pacchetti. |

Dove una di queste propone strumenti che il progetto non ha (Unity CLI, Cinemachine, AudioMixer, Input System, FMOD),
non introdurli: adatta l'idea al codice che c'è, o chiedi prima all'utente.

## Armi e comandi

**Armi** (`Core/Weapons.cs`, sparo in `Core/Ped.cs`):

- Le armi sono dati (`damage`, `range`, `interval`, `pellets`, `spread`). Per bilanciare, calcola la tabella dei
  **secondi per uccidere**: `(colpi necessari − 1) × interval`, per ogni arma contro la vita dei bersagli. Si corregge
  la tabella, non un numero alla volta; il colpo alla testa vale ×1,75.
- **Cadenza indipendente dagli FPS**: il colpo successivo si programma con `prossimo += interval`, non con
  `prossimo = adesso + interval`, che butta via il resto del frame. La mitraglietta (0,09 s) a 30 FPS perderebbe colpi.
- **Terza persona**: un raggio dalla camera trova il punto mirato, poi il colpo parte dalla canna verso quel punto,
  così un riparo davanti all'arma blocca davvero.
- **Rinculo** come scostamento che torna a zero, non scritto nell'angolo di visuale (altrimenti lotta col giocatore).
- **Nemici**: 0,3-0,6 s prima del primo colpo dopo averti visto, e i primi colpi imprecisi. Senza, sembrano barare.
- Campi nuovi (calo del danno con la distanza, rinculo) vanno nella struttura `Weapon`, non in `if` sparsi per arma.

**Comandi** (`Core/Comandi.cs`, vecchio Input Manager: non aggiungere il pacchetto Input System):

- Il gioco legge tastiera e pad attraverso `Comandi`: una lettura nuova va lì, con il suo equivalente per il pad,
  non come `Input.GetKey` in mezzo al codice di gioco.
- **Levette**: zona morta radiale (sul vettore intero, non per asse, che taglia le diagonali), poi una curva di
  risposta separata dalla sensibilità.
- **Mouse e levetta non sono la stessa cosa**: lo spostamento del mouse è già una distanza e non va moltiplicato per
  `deltaTime`; la levetta è una velocità e sì.
- **Premuto ora o tenuto**: azioni singole (sali, spara un colpo, conferma) sul fronte, azioni continue (gas, mira)
  sullo stato. Scambiarle dà ripetizioni a ogni frame o comandi persi.
- **Pressioni in anticipo**: un comando arrivato un attimo prima che sia valido si tiene per 0,1-0,2 s di tempo di
  gioco (non di orologio: in pausa non deve scadere) e si consuma una volta sola.
- **Scritte a schermo**: mostra il tasto del dispositivo usato per ultimo (`Comandi.PadInUso`), senza riavvio.

## Prestazioni (l'utente ha chiesto che "giri bene")

- **Draw call**: la geometria generata è già unita per materiale da `MeshBatcher`. I modelli 3D arrivano come una mesh
  sola per luogo: non spezzarli in tanti oggetti.
- **Materiali**: pochi e condivisi (`sharedMaterial`); non creare materiali nuovi per singolo oggetto o a runtime nel loop.
- **LOD**: i modelli esportati hanno `_LOD0` / `_LOD1` e il menu imposta il `LODGroup` (passaggio a LOD1 al 30%
  dell'altezza dello schermo, sparizione sotto l'1%). Per oggetti generati molto numerosi (ulivi, case) valuta di
  saltare i dettagli oltre una distanza, invece di aggiungere LOD a ognuno.
- **Collisioni**: `MeshCollider` solo su mesh semplici (`_collider` dei modelli); arredi piccoli senza collisione o con
  `BoxCollider`. Mai collider sulla mesh dettagliata di una chiesa.
- **Texture**: ≤ 256 px per i materiali generati, mipmap attive.
- **Allocazioni**: niente `new` di liste o stringhe ogni frame in `Update`/`LateUpdate`; niente LINQ nei percorsi caldi.
- Quando l'utente segnala lag: chiedigli di aprire il **Profiler** (Window → Analysis → Profiler) e dirti cosa pesa
  (CPU: script, fisica, rendering; memoria). Non ottimizzare alla cieca.

## Prima di dire "fatto"

- Rileggi il diff: tipi e metodi devono esistere davvero (cercali con Grep nel progetto), poi compila in batch.
- Se tocchi i dati, lancia il validatore: `python3 Tools/validate_salento.py` dove c'è `python3` (sessioni cloud); sul PC
  dell'utente, con il Python di Blender:
  `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py`
- Elenca all'utente cosa controllare in Unity (errori in Console, il comportamento da provare in Play).

## Tenere aggiornato il README

Quando una modifica cambia qualcosa che si vede o si usa (una funzione di gioco nuova, un sistema rifatto, nuovi
paesi o stili di edifici, comandi, requisiti, strumenti in `Tools/`), aggiorna anche `README.md` nello stesso
commit. Di solito basta la riga giusta della tabella "Cosa c'è", oppure "Come provarlo" o "Struttura".
Le correzioni piccole e i ritocchi senza effetti visibili non vanno nel README.
Prima di pushare fai `git fetch`: il README a volte viene aggiornato anche da altre sessioni, e va unito con un rebase.
