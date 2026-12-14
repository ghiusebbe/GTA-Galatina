---
name: salento-unity
description: Scrivere o correggere codice C# e configurazione Unity di GTA-Galatina (mondo del Salento e nucleo di gioco in Core/), e tenere il gioco fluido. Usala quando l'utente chiede una funzione di gioco, una correzione nel codice, strumenti per l'editor, o quando parla di prestazioni, lag, FPS, draw call, LOD, collisioni.
---

# Codice Unity e prestazioni

Progetto: **Unity 6** (6000.6.3f1, in `C:/Program Files/Unity/Hub/Editor/`). SanAndreasUnity è stato tolto: tutto il codice è
in `Assets/Salento/Scripts/` (namespace `Salento.*`). Il nucleo di gioco è in `Core/`: `Ped` (personaggio), `Car` (veicolo
con WheelCollider), `PedAI`, `PlayerController` + `FollowCamera`, `Weapons`, `Looks` (aspetto: prefab da
`Resources/Salento/Persone|Veicoli`, altrimenti primitive). API Unity 6: `linearVelocity`, `FindAnyObjectByType`.

Compila in batch (serve la licenza attiva in Unity Hub):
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

In `.claude/skills/` ci sono sei skill generiche in inglese, copiate da un catalogo esterno (vedi `THIRD_PARTY/`).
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

Dove una di queste propone strumenti che il progetto non ha (Unity CLI, Cinemachine, AudioMixer, Input System, FMOD),
non introdurli: adatta l'idea al codice che c'è, o chiedi prima all'utente.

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
- Se tocchi i dati, lancia il validatore con il Python di Blender:
  `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py`
- Elenca all'utente cosa controllare in Unity (errori in Console, il comportamento da provare in Play).

## Tenere aggiornato il README

Quando una modifica cambia qualcosa che si vede o si usa (una funzione di gioco nuova, un sistema rifatto, nuovi
paesi o stili di edifici, comandi, requisiti, strumenti in `Tools/`), aggiorna anche `README.md` nello stesso
commit. Di solito basta la riga giusta della tabella "Cosa c'è", oppure "Come provarlo" o "Struttura".
Le correzioni piccole e i ritocchi senza effetti visibili non vanno nel README.
Prima di pushare fai `git fetch`: il README a volte viene aggiornato anche da altre sessioni, e va unito con un rebase.
