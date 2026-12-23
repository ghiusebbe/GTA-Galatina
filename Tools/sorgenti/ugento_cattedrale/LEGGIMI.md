# Cattedrale di Ugento: fonti

Cattedrale di Santa Maria Assunta, nella piazza in cima al paese. Ricetta: `Modelli/ugento_cattedrale.py`.

Costruita dal 1718 al 1743 (consacrata il 30 giugno 1743) coi mastri De Giovanni di Galatina e Pasquale Margoleo di Martano. Il campanile è del 1843; la facciata col pronao è del 1855, voluta dal vescovo Francesco Bruni: lo dice l'iscrizione sotto il timpano, e lo stemma in cima è il suo. Notizie da it.wikipedia.org e cattedraleugento.it.

## Posizione
- Pianta da OpenStreetMap, controllata sulle ortofoto dal 2006 al 2023. Il punto del luogo sta 8 m dietro la facciata, dentro la sagoma; `heading` 52,5. Il pronao non c'è nella sagoma di OpenStreetMap: la `clearArea` lo comprende.
- Il terreno scende di circa 5 m dalla piazza al retro. La chiesa ha un livello suo in `Tools/sorgenti/terrapieni.json` ("cattedrale, sotto il pavimento", 99,55 m), nascosto dentro i muri e sotto i gradini: il gioco spiana solo quello, e le vie e le scalinate attorno restano alle quote vere. I muri del modello scendono fino a 6,5 m sotto il pavimento.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Da dove | Licenza |
|---|---|---|
| fronte, 2017, di Fabrizio Garrisi | Wikimedia Commons, "469.56 - Cattedrale di Ugento.jpg" | CC BY-SA 4.0 |
| larga, 2011, di Lupiae | Wikimedia Commons, "Cattedrale di Ugento.jpg" | CC BY-SA 3.0 |
| alta, 2023, di Tommasopaiano | Wikimedia Commons, "Ugento - Cattedrale di Santa Maria Assunta - 2023-09-14 05-46-35 009.jpg" | CC BY-SA 4.0 |
| notte, 2026, di Poec77 (di lato, raddrizzata dall'autore) | Wikimedia Commons, "\"Come un tempio\".jpg" | CC BY-SA 4.0 |
| parrocchia, di Luigi Mauramati | cattedraleugento.it | non libera: non ripubblicare |
| pianta, tetti, quote del terreno | ortofoto, Database Topografico e Carta Tecnica, Regione Puglia - SIT Puglia | dati pubblici |

Le camere in `misure.json` vengono da un calcolo più rigido di quello di `Tools/fotocamera_foto.py` (cinque foto insieme, colonne tutte sullo stesso piano, focali vere dove la foto le dice): rilanciare lo strumento le riscrive con altre meno precise. Scarto medio da 1,6 a 2,9 pixel. La foto di sera è schiacciata in altezza del 10%: per sovrapporla va prima riportata a 1280 x 1066 (e il penultimo numero della camera va diviso per 0,901).

## Misurato
- Facciata: larga 16,3 m (OpenStreetMap), alta 20 m (la Carta Tecnica dice circa 21). Cornici, timpani, finestra a mezzo tondo, porta, stemma, dentelli e mensole.
- Pronao: quattro colonne ioniche alte 8,6 m, trabeazione, timpano, tre gradini, lampioni e rampa.
- Iscrizioni: lette sulle foto. Quella sopra la porta è piccola: "VINCENTIO L. ET MARTYRI" e "SACRUM" sono la lettura più probabile.
- Transetto, coro e torre in pianta; la torre ha gli angoli smussati e un tettuccio basso a spicchi. La sua altezza, circa 28 m, viene da quanto si inclina fra due ortofoto.
- Finestra del braccio destro del transetto: si vede nella foto di sera.

## Stimato, da correggere se arrivano foto
- **Le quattro facce del campanile**: nessuna foto da terra le mostra. Archi, lesene e cornici sono plausibili.
- Finestre della navata e del transetto (copiate dall'unica che si vede), quelle del retro (dall'alto se ne intuiscono le file), altezze dei tetti dietro la facciata (17-20 m).
- Il fianco sinistro, attaccato agli altri palazzi.

## Semplificato
- La porta è chiusa: niente interno. Manca lo stemma ovale del vescovo appeso sopra la porta, che cambia con il vescovo.
- Santa, stelle e testine dello stemma grande: disegno generale.
