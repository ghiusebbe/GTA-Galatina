# Il gioco costruito nel cloud (senza installare Unity)

Unity Build Automation scarica il progetto da GitHub, lo costruisce con l'Unity vero e dà uno zip col gioco da aprire sul PC Windows.
Si comanda dal sito, anche dal telefono. Le voci in inglese vengono dalla guida ufficiale letta il 25/12/2026
([docs.unity.com](https://docs.unity.com/en-us/build-automation)): sul sito qualcuna può essere cambiata.

**Stato**: progetto preparato il 25/12/2026, **mai costruito**. La prima volta può fallire: vedi "Se va male".

## Quanto costa

Niente, stando attenti a due limiti:

- **Minuti**: il piano gratuito comprende 200 minuti al mese su macchine Windows "Micro" ([prezzi](https://unity.com/products)). Se si superano, il
  servizio si blocca e non fa pagare ([piano gratuito](https://docs.unity.com/en-us/devops/pricing/free-plan)): non attivare piani a pagamento.
- **File pesanti**: ogni scaricamento da zero prende circa 2,4 GB da GitHub, che ne regala 10 al mese
  ([limiti](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)). Finiti quelli, modelli e immagini non si scaricano più per nessuno fino al mese dopo.
  In pratica: **tre costruzioni da zero al mese** al massimo, sempre lanciate a mano.

## Preparazione (una volta sola)

1. Entra in [cloud.unity.com](https://cloud.unity.com). Se non hai un account Unity, crealo lì: è gratis.
2. **Home > Projects > Create project**: nome `Salento Stories`. Alla domanda COPPA: il gioco non è rivolto ai bambini sotto i 13 anni.
3. **Development > Build Automation > Configurations > Get started** (se Build Automation non si vede: **+** accanto a *Shortcuts*).
4. Sorgente: **Manual setup > Git**, indirizzo `https://github.com/ghiusebbe/GTA-Galatina.git`. Il progetto è pubblico: niente chiavi.
5. Scegli **Target setup** (non *Quick*) e riempi così:

| Voce | Valore |
|---|---|
| Piattaforma | Windows 64 bit |
| Target name | `Gioco` |
| Branch | `claude/bold-lamport-u2o3v6` finché la Gym non è in `main`, poi `main` |
| Auto detect Unity version | acceso |
| Builder operating system | Windows 11 |
| Machine | **Micro** |
| Caching | **Cache entire project / workspace** (dalla seconda volta dovrebbe scaricare solo le novità) |
| Auto-build | **spento** |

Il resto si lascia com'è. Salva.

## Costruire e giocare

1. **Configurations > Build** accanto a `Gioco`. La prima volta è la più lunga, perché Unity importa tutto il progetto: quanto, non lo sappiamo ancora.
   Se dopo due ore e mezza non ha finito, fermala: i minuti del mese stanno per finire.
2. Quando è verde: **Build history > tre puntini > Download .ZIP file**. Scaricalo dal PC, non dal telefono.
3. Sul PC: tasto destro sullo zip, **Estrai tutto**, poi apri il file `.exe` (non `UnityCrashHandler64.exe`). Senza estrarre non parte.
4. Se compare "PC protetto da Windows": **Ulteriori informazioni > Esegui comunque**. Succede perché il gioco non ha una firma a pagamento.
5. Per la Gym: **Esc** (pausa), poi **Gym: le stanze di prova** e **Sì, vai**. Il gioco si chiude e si riapre lì.

## Il pacchetto per telefono Android

Preparato il 26/12/2026, **mai costruito**. Serve a vedere se il gioco parte su un telefono, a leggere quanta memoria usa e a provare
i [comandi a tocco](COMANDI.md#sul-telefono-a-tocco), scritti senza un telefono in mano. Con un pad Bluetooth i pulsanti sullo schermo spariscono.

Ci sono due strade. Questa, dal sito di Unity, si fa tutta dal telefono ma ha 200 minuti al mese, e non sappiamo se bastano.
L'altra, [da GitHub](#il-pacchetto-android-da-github), non ha limiti di tempo ma chiede una volta un computer per cinque minuti.

Un secondo target nello stesso progetto, come `Gioco` ma con:

| Voce | Valore |
|---|---|
| Piattaforma | Android |
| Target name | `Telefono` |
| Branch | `prova-cellulare` finché non è in `main` |
| Bundle ID | `com.SalentoStories.SalentoStories` |
| Credentials | **Auto Generated Debug Keystore** (la firma di prova: basta per installarlo, non per il negozio; [guida](https://docs.unity.com/en-us/build-automation/sign-build-artifacts/sign-an-android-application)) |
| Auto-build | **spento** |

1. **Configurations > Build** accanto a `Telefono`. Sarà più lunga di quella per Windows: Unity rifà tutte le immagini nel formato dei telefoni.
   Vale lo stesso limite: se dopo due ore e mezza non ha finito, fermala.
2. Quando è verde, apri il sito **dal telefono**: **Build history > tre puntini > Download**. Si scarica un file `.apk`.
3. Toccalo per installarlo. Android chiede il permesso di installare app da quella sorgente (il browser o File): dallo solo per questa volta.
4. Aprilo. In alto a sinistra ci sono fotogrammi al secondo e memoria; quattro dita sullo schermo li tolgono e li rimettono.
5. Che cosa segnare: i due numeri appena parte, a Galatina e arrivando a Lecce; se si chiude da solo, dopo quanto e dove.
   Nel log della costruzione, dopo la riga `[Costruzione] peso`, c'è quanto pesa ogni cartella.

Dal PC, con il modulo Android installato, la stessa cosa la fa **Salento > 5. Crea pacchetto Android di prova**.

## Il pacchetto Android da GitHub

Preparato il 26/12/2026, **mai costruito** (`.github/workflows/pacchetto_android.yml`, con [GameCI](https://game.ci), che è gratuito). Le macchine di GitHub
costruiscono il gioco con l'Unity vero: per un repository pubblico come questo non si paga e non ci sono minuti da contare.

Serve la licenza gratuita di Unity salvata fra i "segreti" del repository. Il file della licenza nasce solo su un computer con Unity Hub:
dal telefono non si può. Va bene un computer qualsiasi, anche non tuo, e Unity non va installato.

**Una volta sola**

1. Sul computer: installa [Unity Hub](https://unity.com/download), entra col tuo account, poi **Preferences > Licenses > Add > Get a free personal license**.
2. Trova il file `Unity_lic.ulf`: su Windows in `C:\ProgramData\Unity\` (la cartella è nascosta: incolla il percorso nella barra di Esplora file),
   su Mac in `/Library/Application Support/Unity/`. Aprilo col Blocco note e copia tutto il testo.
3. Su GitHub, anche dal telefono: il repository, **Settings > Secrets and variables > Actions > New repository secret**. Tre segreti:
   `UNITY_LICENSE` (il testo copiato), `UNITY_EMAIL` e `UNITY_PASSWORD` (quelli del tuo account Unity).
4. Se il computer non è tuo, alla fine esci dall'account in Unity Hub.

I segreti non li può leggere nessuno, nemmeno Claude: li usa solo la macchina che costruisce. **Non incollarli mai in una chat.**

**Costruire**

1. Finché il lavoro è nel ramo `prova-cellulare`, chiedi a Claude di lanciare la costruzione. Quando sarà in `main`: scheda **Actions > Pacchetto Android > Run workflow**.
2. La prima volta è lunga (Unity importa tutto il progetto e rifà le immagini nel formato dei telefoni): quanto, non lo sappiamo ancora. Il limite è cinque ore e mezza.
   Dalla seconda dovrebbe riprendere da dove era arrivata.
3. Quando è verde, apri la pagina della costruzione **dal telefono** (nel browser, entrato in GitHub): in fondo, **Artifacts > SalentoStories-apk**.
   È uno zip: aprilo con l'app File e tocca il file `.apk` per installarlo. Poi come ai punti 3-5 qui sopra.

Senza i tre segreti la costruzione non parte e lo scrive. I file pesanti (2,7 GB) li scarica una volta e li tiene: GitHub ne regala 10 GB al mese.

## Se va male

- **La costruzione è rossa**: in *Build history* scarica il log e mandalo a Claude. Contano le righe con `error` e quelle che cominciano con `[Costruzione]`.
- **Il gioco parte ma c'è qualcosa che non va**: una foto dello schermo e il file `Player.log`. Per trovarlo premi Windows+R e incolla
  `%USERPROFILE%\AppData\LocalLow\SalentoStories\Salento Stories`.

## Che cosa cambia fra l'editor e il gioco costruito

Costruendo, Unity butta quello che crede inutile. Qui sbaglia, perché la scena salvata è vuota e il mondo nasce dal codice. Sistemato il 25/12/2026:

| Sarebbe successo | Rimedio |
|---|---|
| Niente foschia | `GraphicsSettings`: nebbia lineare sempre tenuta |
| Alberi, lampioni, muretti e auto lontane invisibili o sbagliati | `GraphicsSettings`: instancing sempre tenuto |
| Facciate senza rilievo | `Mondo.shader` e `Palazzo.shader`: `multi_compile` al posto di `shader_feature` |
| Costruzione lunghissima (decine di migliaia di versioni dello shader Standard, per tre fasce di schede e due motori grafici) | `Editor/VariantiShader.cs` tiene solo quelle usate; su Windows resta solo DirectX 11 |

`Tools/validate_salento.py` controlla che nessuno rimetta questi difetti. Vale anche per **Salento > 4. Crea eseguibile Windows**.

## Le prove automatiche

Un secondo target, nello stesso progetto: come `Gioco`, ma con nome `Prove`, branch `main` e, in **Advanced settings > Tests**, accesi *Run my project's
unit tests when building*, *Run EditMode tests* e *Mark build as failed if any test fails* (spento *Run PlayMode tests*).
Si lancia allo stesso modo, e consuma gli stessi minuti. Nel log contano le righe che cominciano con `[Prova]`.

`Assets/Salento/Scripts/Editor/ProveAutomatiche.cs`. In Unity sul PC sono in *Window > General > Test Runner*, scheda *EditMode*.

- `Sistemi`: la stessa "Verifica sistemi" del menu Salento.
- `PartitaJetECannone`: carica la mappa vera e controlla i jet parcheggiati, il cannone su un'auto, le stelle, decollo, salita, virata,
  raffica in volo, paracadute, e che la console resti senza errori.

Le macchine gratuite non hanno scheda grafica: queste prove non dicono niente su aspetto, fluidità, suono e comodità dei comandi.

**Da confermare con la prima costruzione**: durata, spazio occupato, se l'indirizzo pubblico basta senza chiave, se qualche errore delle prove viene solo
dalla mancanza della scheda grafica.
