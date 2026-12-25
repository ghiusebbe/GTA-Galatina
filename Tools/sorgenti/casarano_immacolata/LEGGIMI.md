# Chiesa dell'Immacolata a Casarano: fonti

In fondo al giardino su Via Roma, col retro su Piazza Umberto I. Ricetta: `Modelli/casarano_immacolata.py`; pezzi comuni in `Modelli/facciata.py`.

## Posizione
- In OpenStreetMap è un edificio con la sua pianta. Il punto del luogo sta 5 m dietro la facciata, che guarda a nord: `heading` 162. Controllata sulla foto aerea (Regione Puglia - SIT Puglia) del 2016 e del 2019: il contorno sta sui tetti.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py casarano_immacolata --controlla`.
- Il modello prende anche il posto dell'edificio basso attaccato a sinistra (la porta con la scaletta si apre lì): `clearArea` li comprende tutti e due. Aiuole, muretti e gradini del giardino sono nel modello `casarano_scalinate` e qui non si rifanno.

## Foto (solo guardata e misurata, non è nel progetto né sul modello)
- [Diocesi di Nardò-Gallipoli, "Immacolata, Casarano"](https://diocesinardogallipoli.it/wp-content/uploads/2025/02/CASARANO_immacolata-esterno.jpg): la facciata di tre quarti da destra, col fianco e l'edificio basso (`v1`).

## Misurato
- Una foto sola: la macchina è stata ricostruita insieme alle misure (`misure.json`, scarto 1,3 pixel, stessa soluzione da dieci partenze diverse). La scala viene dalla larghezza della facciata sulla carta (8,43 m). Errore stimato: 3-5 cm sulla facciata, 10 cm su sporgenze e statue, 15-20 cm sul fianco.
- Pilastri coi capitelli ionici, fascia, cornicione con tre file di coppi, frontone coi riccioli e il medaglione, finestra mistilinea, portale, riquadri dipinti, lampade; posto e grandezza di statue e vasi; sul fianco destro le due finestre ad arco dagli sguanci giallini; la porta a sinistra coi cinque scalini e le ringhiere.
- Pianta dalla carta; gronde dalla Carta Tecnica (corpo dietro 10,2 m, edificio basso 5,7 m, conchiglia 10,8 m).

## Stimato, da correggere se arrivano altre foto
- **Fianco sinistro, retro e lato sulla via di sinistra**: nessuna foto da terra. Finestre del retro, dell'edificio basso e del braccio destro sono a senso; il fianco sinistro è uguale al destro.
- **Conchiglia** (la grande nicchia a mezza cupola dietro, verso Piazza Umberto I): si vede solo dall'alto e nella carta, che ne dà pianta e altezza. Forma della volta, colore e che cosa ci sia dentro non si sanno: è liscia.
- **Campanile a vela** sul tetto: si vede solo dall'alto, con le tre campane; altezza a senso.
- **Statue**: sulla foto sono alte 60-90 pixel. La Madonna con le braccia alzate si riconosce; la figura velata a sinistra e quella con le ali a destra sono fatte solo dalla sagoma. Le altre due facce dei vasi sono uguali a quella che si vede.

## Semplificato o cambiato apposta
- I due riquadri dipinti sono sbiaditi già nella foto: nel modello ci sono macchie di colore al posto giusto, non una copia.
- L'iscrizione sul portale non si legge: segni incisi che non formano parole.
- Alla scaletta di sinistra c'è un gradino in più in basso, perché lì il terreno del gioco è 20 cm più giù del sagrato vero. La porticina in fondo al fianco destro è rialzata per lo stesso motivo.
- Lampioni, siepi, piante nei vasi e palma non ci sono. I globi delle lampade sulla facciata non si accendono.
