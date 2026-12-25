# Villa Daniele a Santa Maria di Leuca: fonti

Villa del 1880 sul lungomare Cristoforo Colombo, dell'ing. Achille Rossi, in stile neomoresco: loggia a tre archi a ferro di cavallo verso il mare, fronte curvo fra due ali, torretta a sei lati coi merli, facciata di terra concava attorno al cortile. Color albicocca con le fasce bianche, su uno zoccolo di carparo. Ricetta: `Modelli/leuca_daniele.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la loggia; `heading` 341.4 (la loggia guarda il mare). Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), terrazza, cortile, aiuole e tetti dalle foto aeree (Regione Puglia - SIT Puglia), gronda dalla Carta Tecnica. Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`), e terrazza, giardino, cortile e recinto lo seguono. A Leuca vale il terreno della zona del lungomare (`terrapieni.json`): dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_daniele --controlla`.
- La quota della villa è un compromesso di pochi decimetri fra la gronda della Carta Tecnica, la via e le foto.

## Foto (solo guardate e misurate: diritti del sito, non sono nel progetto né sul modello)
[leucaweb.it, scheda "Villa Daniele"](https://www.leucaweb.it/it/leuca-guida-turistica/ville-storiche-lungomare-levante/villa-daniele/80565/): fronte dal lungomare, vista da est, due del cortile. Da lì vengono anche data, progettista e storia. Quella grande del cortile è scattata quasi da terra.

## Misurato
- Le macchine delle quattro foto sono trovate insieme, con le stesse misure (`misure.json`): davanti e da est villa e foto combaciano quasi al pixel.
- Loggia (archi, colonne, capitelli, bordo a ventaglio, ringhiera), bifore, fasce, merli e trafori dei parapetti, torretta con le trifore e la scala, portale del cortile con la ghiera, le stelle e i tre riquadri, lampade, pilastri del cancello e recinto coi trafori a palmetta.
- Lo stemma sulla chiave del portale si vede in una foto sola: tenuto, con lo scudo liscio.

## Stimato, da correggere se arrivano altre foto
- **Fianchi e retro delle ali**: bifore a passo regolare, come quelle davanti.
- **Giardino**: scala dalla terrazza, vialetto, vasca con la spalliera (se ne vede solo la cima), lampione di destra, piante; nelle foto è quasi tutto coperto dagli alberi.
- **Porte sotto le ali e nella pietra**: si vede solo la parte alta. I portoni del piano di sotto oggi sono murati: qui c'è la tamponatura di pietra con la finestrella scura.
- **Rampe ai lati della casa, seconda scala della torretta, disegno del pavimento del cortile**.

## Semplificato o cambiato apposta
- Gli alberi fitti davanti alla villa sono pochi e bassi, se no non si vedrebbe niente dalla strada.
- Il recinto a destra è un po' più basso del vero in fondo: lì il terreno del gioco scende di più.
- Le porte sono chiuse e l'interno non c'è; nella loggia si vede il fondo ma non ci si sale.
