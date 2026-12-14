# Trappole di C# in Unity 6

Leggilo quando crei, rinomini o sposti script, quando cambi campi serializzati, o davanti a "Missing script",
riferimenti nulli strani e avvisi di API obsolete.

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
