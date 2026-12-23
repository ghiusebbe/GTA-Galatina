# Cattedrale di Ugento: fonti

Cattedrale di Santa Maria Assunta, nella piazza in cima al paese. Ricetta: `Modelli/ugento_cattedrale.py`.

Costruita dal 1718 al 1743 (consacrata il 30 giugno 1743) coi mastri De Giovanni di Galatina e Pasquale Margoleo di Martano. Il campanile è del 1843; la facciata col pronao è del 1855, voluta dal vescovo Francesco Bruni: lo dice l'iscrizione sotto il timpano, e lo stemma in cima è il suo. Notizie da it.wikipedia.org e cattedraleugento.it.

## Posizione
- Pianta da OpenStreetMap, controllata sulle ortofoto dal 2006 al 2023. Il punto del luogo sta 8 m dietro la facciata, dentro la sagoma; `heading` 52,65 (misurato sul rilievo appoggiato all'ortofoto). Il pronao non c'è nella sagoma di OpenStreetMap: la `clearArea` lo comprende.
- Il terreno scende di circa 5 m dalla piazza al retro. La chiesa ha un livello suo in `Tools/sorgenti/terrapieni.json` ("cattedrale, sotto il pavimento", 99,55 m), nascosto dentro i muri e sotto i gradini: il gioco spiana solo quello, e le vie e le scalinate attorno restano alle quote vere. I muri del modello scendono fino a 8 m sotto la piazza: nel vero, sulla strada di dietro, sono circa 10.

## Rilievo (solo riferimento: i disegni non sono nel progetto)
Pianta, pianta delle coperture, tre prospetti e una sezione pubblicati dall'impresa del restauro: https://ferima.it/portfolio/cattedrale-di-ugento/ (non liberi: non ripubblicare). Comandano su tutto il resto. Scala presa dalla larghezza della facciata, controllata su sei foto con la fotocamera ricostruita (scarto medio 1,6-3 pixel): due della stessa pagina, una di nelsalento.com, una di appulia.net, una da un articolo sul restauro; la sesta, molto di scorcio, torna solo a 10 pixel e non è stata usata per le misure.

## Foto della prima versione (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Da dove | Licenza |
|---|---|---|
| fronte, 2017, di Fabrizio Garrisi | Wikimedia Commons, "469.56 - Cattedrale di Ugento.jpg" | CC BY-SA 4.0 |
| larga, 2011, di Lupiae | Wikimedia Commons, "Cattedrale di Ugento.jpg" | CC BY-SA 3.0 |
| alta, 2023, di Tommasopaiano | Wikimedia Commons, "Ugento - Cattedrale di Santa Maria Assunta - 2023-09-14 05-46-35 009.jpg" | CC BY-SA 4.0 |
| notte, 2026, di Poec77 (di lato, raddrizzata dall'autore) | Wikimedia Commons, "\"Come un tempio\".jpg" | CC BY-SA 4.0 |
| parrocchia, di Luigi Mauramati | cattedraleugento.it | non libera: non ripubblicare |
| pianta, tetti, quote del terreno | ortofoto, Database Topografico e Carta Tecnica, Regione Puglia - SIT Puglia | dati pubblici |

Le camere in `misure.json` sono della prima versione (l'asse della facciata di oggi è 57 cm più a sinistra). Vengono da un calcolo più rigido di quello di `Tools/fotocamera_foto.py` (cinque foto insieme, colonne tutte sullo stesso piano, focali vere dove la foto le dice): rilanciare lo strumento le riscrive con altre meno precise. Scarto medio da 1,6 a 2,9 pixel. La foto di sera è schiacciata in altezza del 10%: per sovrapporla va prima riportata a 1280 x 1066 (e il penultimo numero della camera va diviso per 0,901).

## Misurato
- Facciata: larga 17 m, alta 20 m; cornici, due timpani, finestra a mezzo tondo, porta, stemma, dentelli e mensole.
- Pronao: quattro colonne ioniche, trabeazione, timpano, gradini, lampioni e rampa.
- Fianco sinistro: quattro grandi arconi ciechi. Fianco destro: finestroni, riseghe del muro, porta laterale, sagrestia intonacata, casa bassa con la terrazza a 9,25 m e la scaletta che sale al tetto.
- Transetto, tiburio, coro e retro con le sue finestre, la cornice marcapiano e il parapetto a gradoni.
- Campanile: base a scozia, specchiature, archi con campane e balaustre, tetto a padiglione; la croce arriva a 32,4 m dalla piazza (la prima versione, stimata dall'ortofoto, era alta 28).
- Iscrizioni: lette sulle foto. Quella sopra la porta è piccola: "VINCENTIO L. ET MARTYRI" e "SACRUM" sono la lettura più probabile.

## Stimato
- Finestre del braccio sinistro del transetto: nessun disegno o foto le mostra per intero.
- Colori del retro e dei corpi bassi: dalle foto del cantiere.

## Diverso dal vero
- Scala della porta laterale: il vicolo del gioco sta circa due metri più in basso del vero, quindi ha 17 gradini lungo il muro invece di sei davanti alla porta.
- La porta è chiusa: niente interno. Manca lo stemma ovale del vescovo appeso sopra la porta, che cambia con il vescovo.
