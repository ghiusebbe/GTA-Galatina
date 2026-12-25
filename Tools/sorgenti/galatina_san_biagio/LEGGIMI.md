# Chiesa di San Biagio, già Santa Caterina Novella (Galatina): fonti

Chiesa parrocchiale su Via Vito Vallone, vicino a Piazzale Bianchini. In facciata si leggono ancora i tre archi di volte più antiche, murati; il portale ha i cavalli alati nel fregio, il finestrone porta la data 1619. Ricetta: `Modelli/galatina_san_biagio.py`; le figure in rilievo sono in `Modelli/galatina_san_biagio_figure.py`.

## Posizione
- Il punto del luogo sta sull'asse della navata, 5 m dietro la facciata; `heading` 64,8. Pianta controllata sulla foto aerea.
- Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL) e Carta Tecnica; tetti e volumi dietro sulle ortofoto di più anni. Carta e ortofoto: Regione Puglia - SIT Puglia.
- La porta sta più in basso della strada: il modello parte 68 cm sotto il terreno del punto (`GIU`). Il luogo ha `terrenoVero` e uno `scavo` (il buco nel terreno del gioco); dentro lo scavo e per 3 m attorno i pavimenti li fa il modello.
- `stacca_case.py galatina_san_biagio` divide in due una casa della mappa che finiva sotto il corpo a sinistra: va rilanciato se si reimporta Galatina.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda `w0001713`, 12 gennaio 2020: quattro foto (tre quarti da destra, portale, facciata intera, tre quarti da vicino). I numeri delle macchine in `misure.json` sono per i file elencati lì accanto a `lato`.

## Misurato
- Le quattro macchine sono risolte insieme su facciata e sagrato: scarto medio 3-5 pixel su foto larghe 1920.
- Navata larga 15 m e alta 18,2; corpo destro alto 11,3 davanti e 10,1 dietro; campanile circa 33 m.
- Portale (colonne con tralci e putti, fregio dei cavalli alati, timpano spezzato), finestrone (leoni, angioletti, mascheroni, balaustra), mensole, archi, pietre chiare e scure, macchie.
- Sagrato: vialetto in discesa fra le due ringhiere, gradoni e scaletta a sinistra, passaggio basso lungo il muro, aiuola, muretto grezzo, mattonelle rosse, quattro palme nelle loro buche.
- A sinistra: porta scura e ufficio parrocchiale con la mezza colonna d'angolo e la targa a due scudi.

## Stimato, da correggere se arrivano altre foto
- **Il retro e il lato nord**: nelle foto non si vedono. Pianta e altezze dalla Carta Tecnica, muri lisci, finestre semplici. La navata bassa a sinistra è alta 6,4 m per stima.
- **Il fondo dello spiazzo incassato a destra**: nelle foto è coperto da un presepe di Natale. Qui è terra con un po' d'erba.
- **I pannelli sopra la porta**: coperti da un addobbo natalizio, fatti di legno scuro come il resto.

## Semplificato o cambiato apposta
- Tralci, foglie e capitelli hanno posizione e misura vere, ma disegno più semplice.
- I visi dei cherubini sono visi generici (Microsoft Rocketbox, licenza MIT).
- Il marciapiede è più largo di circa un metro e mezzo: il cordolo vero sta a 8,9 m dalla facciata, l'asfalto del gioco comincia a 10,5.
- Il presepe e gli addobbi non ci sono: erano temporanei. Gli orari delle messe sono righe che non si leggono.
- La porta è chiusa e l'interno non c'è.
- Le palme sono pezzi della libreria del gioco (`palma_4`, `Tools/modelli/palme_ventaglio.py`), messi col campo `arredi`.
