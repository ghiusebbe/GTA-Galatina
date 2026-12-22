# Skill generiche: quando usarle e cosa cambia in questo progetto

Leggilo prima di caricare una delle skill generiche in inglese di `.claude/skills/`.

In `.claude/skills/` ci sono sedici skill generiche in inglese, copiate da un catalogo esterno e dal repository ufficiale
di Unity (vedi `THIRD_PARTY/`).
Caricale quando il lavoro tocca il loro argomento. **Le regole di questa skill vincono sempre**, e per ciascuna vale
quanto segue, perché sono scritte per progetti diversi da questo:

| Skill | Quando | Cosa cambia in questo progetto |
|---|---|---|
| `unity-physics` | `Car`, `Boat`, armi, esplosioni, collisioni, trigger | `Ped` usa `CharacterController` (per spostarlo spegni e riaccendi il controller); l'urto auto→pedone sta in `Car.Investi` (da `OnCollisionEnter`): l'auto riprende la velocità di prima, il pedone vivo viene spinto di lato. Query sempre con `~0, QueryTriggerInteraction.Ignore` e buffer `static` `NonAlloc`. Ignora la parte 2D. |
| `unity-navmesh` | Percorsi, `SalentoNavMesh` | La NavMesh non è cotta: `SalentoNavMesh` la aggiorna attorno al giocatore. I personaggi **non usano `NavMeshAgent`**: chiedono la direzione a `Ped.PathDirection`. Non aggiungere agenti né `NavMeshSurface`. |
| `game-ai` | `PedAI`, `VehicleAI`, `WantedSystem` | `PedAI` è una macchina a stati con `enum Mode` e timer: estendila, niente behavior tree o librerie nuove. Gli esempi sono in GDScript: prendi le regole, non il codice. |
| `performance-optimization` | Lag, scatti, FPS | Vale insieme alla sezione Prestazioni di `SKILL.md`. Ignora le parti su Godot, Unreal, Roblox. |
| `audio-design` | `SalentoAudio`, `SalentoRadio`, sirene | Niente `AudioMixer`: i volumi sono `AudioVolumes` moltiplicati nel codice (`m_vol.master * m_vol.<categoria>`), e ogni sorgente nuova deve passare da lì. Abbassare la musica = un moltiplicatore a parte come `uiDuck`. Colpi singoli dal gruppo `m_pool`. |
| `camera-systems` | `FollowCamera` (in `Core/Player.cs`) | Camera scritta a mano, senza Cinemachine: non aggiungere il pacchetto. Lo smorzamento è già `1 - Mathf.Exp(-rate * dt)` in `LateUpdate`: tienilo così. |
| `game-feel` | Colpi, urti, esplosioni che "non si sentono" | Oggi non c'è nessuno scossone, fermo-immagine o rinculo: si parte da zero. Lo scossone è uno scostamento sommato per ultimo in `FollowCamera`, in **gradi** (la skill ragiona in pixel 2D: qui un colpo piccolo è 0,2-1°). `FollowCamera` non ha un `Instance`: il resto del gioco le parla con campi statici, come `Showroom*`. Il punto mirato si calcola dalla camera in `Update`, prima di `LateUpdate`: uno scostamento sposta anche la mira del colpo dopo. Nessun codice usa `Time.timeScale`. Il fermo-immagine non deve toccare `Time.timeScale` mentre è aperto un menu o una scena animata (`PlayerController.UiOpen`, `CutsceneActive`). |
| `physics-tuning` | Auto che tremano, saltano o attraversano i muri | Passo fisso 0,02 s (`ProjectSettings/TimeManager.asset`), `Car` già con `Interpolate`, urti `Discrete`. Contro l'attraversamento di muri sottili ad alta velocità (fino a ~60 m/s col turbo, muretti da 0,5 m) usa `CollisionDetectionMode.Continuous` sul `Rigidbody`, non il passo fisso: quello si cambia solo con il consenso dell'utente, tocca tutta la guida. |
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

Le sezioni di verifica di queste skill ("Check it", prove automatiche, sonde) sono scritte per Godot o per il Unity CLI, e
qui non c'è una cartella di test: al loro posto scrivi all'utente che cosa provare in Play, come dice `SKILL.md`.
