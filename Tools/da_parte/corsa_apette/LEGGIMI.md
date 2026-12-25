# Corsa delle Apette, messa da parte

Una corsa per il televisore della sala SalentoBet: Lamborghina Trattore, Apetta Turbo di Totò, Vespetta Bianca e Fiet Pandora '89 su una
strada di campagna. Il 25/12/2026 l'utente ha voluto al suo posto la corsa dei cavalli, e poi ha chiesto di tenere anche questa.
**Il gioco non la usa**: sta fuori da `Assets/`, quindi Unity non la vede. Com'è: `anteprima.jpg`.

Provata fuori da Unity il 25/12/2026 dai file di questa cartella: compila insieme al codice dei cavalli, 4.000 corse senza errori, torna
circa l'86% del puntato. In gioco non è mai stata provata.

## Per rimetterla

I nomi sono diversi da quelli dei cavalli (`CorsaCavalli`, `DirettaCavalli`, `CavalliTv`): le due corse possono stare insieme.

| File | Dove va |
|---|---|
| `CorsaApette.cs`, `DirettaApette.cs`, `ApetteTv.cs` | `Assets/Salento/Scripts/Missions/` |
| `apette.json` | `Assets/Salento/Resources/Salento/` |
| `corsa_apette.png`, `corsa_apette_misure.json` | `Assets/Salento/Resources/Salento/Hud/` (il `.meta` del PNG si copia da `corsa_cavalli.png.meta`, con un `guid` nuovo) |
| `corsa_apette.py` | `Tools/` (serve solo per rifare le figure) |
| `foto/` | `Tools/sorgenti/apette/` (come sopra) |
| `pezzi.txt` | suoni in `Core/SalentoAudio.cs`, scheda del pannello in `SalentoActivities.Menu.cs` |

Poi serve un televisore: in `SalaSlotInterno.cs` si fa come per `m_cavalli` (`CavalliTv`), con un altro schermo o alternando le due corse
sullo stesso. Se nel frattempo è cambiato `GiocoSeduto.cs`, da cui viene `ApetteTv`, va riguardato.
