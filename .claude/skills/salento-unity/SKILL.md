---
name: salento-unity
description: Scrivere o correggere codice C# e configurazione Unity di GTA-Galatina (mondo del Salento sopra SanAndreasUnity), e tenere il gioco fluido. Usala quando l'utente chiede una funzione di gioco, una correzione nel codice, strumenti per l'editor, o quando parla di prestazioni, lag, FPS, draw call, LOD, collisioni.
---

# Codice Unity e prestazioni

Progetto: Unity **2020.3.26f1** (`ProjectSettings/ProjectVersion.txt`), base **SanAndreasUnity** (MIT). Il codice nostro
è tutto in `Assets/Salento/Scripts/` (namespace `Salento.*`); il resto è SanAndreasUnity e va toccato il meno possibile.

**Unity non è installato su questo PC**: non puoi compilare né provare. Scrivi codice che compila su C# 8 / .NET 4.x
di Unity 2020.3, rileggilo con attenzione, e dì sempre all'utente cosa è da verificare all'apertura del progetto.
`Docs/Salento/ROADMAP.md` dice che il primo test in Unity non è ancora stato fatto: errori di compilazione sono possibili.

## Mappa del codice

| Cartella | Cosa fa |
|---|---|
| `World/SalentoWorld.cs` | Costruisce tutto da `world.json`: costa, paesi, strade, luoghi; posizioni dei POI |
| `World/OsmTownBuilder.cs`, `TownGenerator.cs` | Paesi da OSM o procedurali |
| `World/LandmarkBuilder.cs` | Monumenti: prefab da `Resources/Salento/Landmarks/<id>`, altrimenti forma generata |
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
- Niente `Find`, `FindObjectOfType` o `GetComponent` dentro `Update`: prendi i riferimenti una volta e tienili.
- Gli strumenti dell'editor vanno in `Scripts/Editor/` con `[MenuItem("Salento/...")]`.
- Testi visibili al giocatore in italiano (o dialetto con traduzione, vedi la skill `salento-missioni`).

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

- Rileggi il diff: tipi e metodi devono esistere davvero (cercali con Grep nel progetto, anche in SanAndreasUnity).
- Se tocchi i dati, lancia il validatore con il Python di Blender:
  `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py`
- Elenca all'utente cosa controllare in Unity (errori in Console, il comportamento da provare in Play).
