# Provare il gioco nel cloud di Unity (senza PC)

Unity Build Automation scarica il progetto da GitHub, lo compila con l'Unity vero e fa girare le nostre prove automatiche.
Si comanda dal sito, anche dal telefono. Le voci in inglese qui sotto vengono dalla guida ufficiale letta il 22/12/2026
([docs.unity.com](https://docs.unity.com/en-us/build-automation)): sul sito qualcuna può essere cambiata.

## Quanto costa

Il piano gratuito comprende 200 minuti su macchine Windows "Micro" ([prezzi](https://unity.com/products)). Se si superano, il
servizio si blocca e non fa pagare ([piano gratuito](https://docs.unity.com/en-us/devops/pricing/free-plan)): non attivare piani
a pagamento. Ogni scaricamento da zero prende circa 1,1 GB di file pesanti da GitHub, che ne regala 10 GB al mese, contando anche
quelli scaricati dagli altri. Per questo **le prove si lanciano a mano**, non a ogni modifica.

## Preparazione (una volta sola)

1. Entra in [cloud.unity.com](https://cloud.unity.com) con lo stesso account Unity del PC.
2. **Home > Projects > Create project**: nome `Salento Stories`. Alla domanda COPPA: il gioco non è rivolto ai bambini sotto i 13 anni.
3. **Development > Build Automation > Configurations > Get started** (se Build Automation non si vede: **+** accanto a *Shortcuts*).
4. Sorgente: **Manual setup > Git**, indirizzo `https://github.com/ghiusebbe/GTA-Galatina.git`. Il progetto è pubblico: niente chiavi.
5. **Target setup** (non *Quick*, che non fa vedere le prove):

| Voce | Valore |
|---|---|
| Piattaforma | Windows 64 bit |
| Target name | `Prove` |
| Branch | il ramo da provare, oppure `main` |
| Auto detect Unity version | acceso |
| Builder operating system | Windows 11 |
| Machine | **Micro** |
| Caching | **Cache library directory** |
| Auto-build | **spento** |

6. **Advanced settings > Tests**: accendi *Run my project's unit tests when building*, *Run EditMode tests* e *Mark build as failed
   if any test fails*. Lascia spento *Run PlayMode tests*. Salva.

## Lanciare una prova

**Configurations > Build** accanto a `Prove`. La prima volta è la più lunga, perché Unity importa tutto il progetto.
Il risultato è in **Build history**: riepilogo delle prove e log da scaricare. Le righe che contano cominciano con `[Prova]`.

## Che cosa provano

`Assets/Salento/Scripts/Editor/ProveAutomatiche.cs`. In Unity sul PC sono in *Window > General > Test Runner*, scheda *EditMode*.

- `Sistemi`: la stessa "Verifica sistemi" del menu Salento.
- `PartitaJetECannone`: carica la mappa vera e controlla i jet parcheggiati, il cannone su un'auto, le stelle, decollo, salita, virata,
  raffica in volo, paracadute, e che la console resti senza errori.

Le macchine gratuite non hanno scheda grafica: queste prove non dicono niente su aspetto, fluidità, suono e comodità dei comandi.

**Da confermare con la prima prova**: durata, se l'indirizzo pubblico basta senza chiave, se qualche errore viene solo dalla mancanza
della scheda grafica.
