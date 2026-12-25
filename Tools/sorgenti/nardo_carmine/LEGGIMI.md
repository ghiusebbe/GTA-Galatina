# Chiesa del Carmine e portale del convento (Nardò): fonti

Chiesa dei Carmelitani su Largo Fioravante Nanni, con un lato lungo Corso Vittorio Emanuele. Il portale sta sotto un grande arco fra due piloni, coi leoni ai lati della porta; accanto, ad angolo, l'ala del convento col suo portale, datato 1500 nell'iscrizione. Ricetta: `Modelli/nardo_carmine.py`; le sculture sono in `Modelli/nardo_carmine_figure.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 68,6. Pianta controllata sulla foto aerea.
- Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL) e Carta Tecnica; tetti e volumi dietro sulle ortofoto. Carta e ortofoto: Regione Puglia - SIT Puglia.
- Lo slargo è in leggera pendenza: il luogo ha `terrenoVero` e il lastricato davanti alla porta sta 12 cm sotto il terreno del punto (`GIU`).
- `stacca_case.py nardo_carmine` divide in tre la casa della mappa che teneva insieme convento e palazzo: va rilanciato se si reimporta Nardò, poi `altezze_ctr.py nardo` e `correggi_vie.py nardo`.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda `w0001709`, fotografie di Gabriel Rodriguez, gennaio 2020: quattro foto (ala del convento, facciata, portale da vicino, tutto l'angolo) e una panoramica a giro intero. I numeri delle macchine in `misure.json` sono per i file elencati lì accanto a `lato`.

## Misurato
- Le quattro foto e la panoramica sono risolte insieme: scarto medio 3-4 pixel su foto larghe 1920. Facciata larga 10,99 m (10,95 sulla mappa), gronda del muro alto a 15,1 m (circa 15,2 sulla Carta Tecnica).
- Portale: porta, colonne, architrave, fregio, timpano, leoni e piedistalli. Arcone, piloni, nicchie, tondi, archetti a conchiglia, muro alto con la vetrata e l'oculo.
- Convento: portale con l'iscrizione, porta e finestre, cornici, due logge con le vetrate, tondi, mensole, pluviali. Palazzo bianco: cornici, finestre, mezza colonna d'angolo.
- L'iscrizione è quella letta nelle foto; le abbreviazioni e i punti rovinati possono avere qualche lettera sbagliata.

## Stimato, da correggere se arrivano altre foto
- **Campanile**: visto solo dall'alto. Pianta dalla foto aerea, altezza e finestre per stima.
- **Fianco lungo il Corso, finestre alte della navata e retro**: altezze dalla Carta Tecnica, finestre semplici.
- **Androne**: volta e pavimento come si intravedono dal cancello; in fondo c'è un portone chiuso che nella realtà non c'è (si prosegue nel chiostro).
- **Fianco del palazzo bianco** verso la strada.

## Semplificato o cambiato apposta
- Fregio, capitelli e volta hanno posizioni e misure vere, ma disegno più semplice.
- I rotoli del fregio, la targhetta sopra la porta e i cartelli hanno righe che non si leggono.
- I visi dell'Annunziata e delle testine sono visi generici (Microsoft Rocketbox, licenza MIT).
- Luminarie, bicicletta e addobbi delle foto non ci sono: erano temporanei.
- La porta della chiesa è chiusa e l'interno non c'è.
