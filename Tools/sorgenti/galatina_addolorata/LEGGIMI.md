# Chiesa della Madonna Addolorata (Galatina): fonti

Oratorio del 1710 in Via Pietro Siciliani, in fondo a Via Pietro Cavoti (civici 97 e 99). La data e la confraternita si leggono sul cartiglio sotto la statua: «DOLORVM MATRI ORATORIVM / HOC DEVOTIONIS ERE OPE OPERE / ET LABORE AD DEIPARE SOLAMEN / AD NATI GLORIAM CIVIVM FRATRVMQ PIETAS EREXIT / ANNO DNI 1710». Facciata stretta e alta di pietra leccese: due porte uguali, l'Addolorata nella nicchia, il finestrone tondo coi vetri colorati, i raccordi curvi coi vasi di foglie e la croce luminosa in cima. Ricetta: `Modelli/galatina_addolorata.py`; rilievi e statua in `Modelli/galatina_addolorata_figure.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 304. Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), controllata sulle foto aeree 2016, 2019 e 2023 e sulla Carta Tecnica (Regione Puglia - SIT Puglia). Margine circa mezzo metro.
- Due case della mappa entravano nella chiesa: le divide `Tools/stacca_case.py galatina_addolorata`, da rilanciare se si reimporta il paese.
- Il luogo ha `terrenoVero`: il terreno resta quello misurato del paese (`terreno.json`), e il marciapiede lo segue.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, [scheda w0001708](https://mcid.mcah.columbia.edu/work/w0001708): due foto della facciata e una panoramica dalla strada, da cui è tagliata la vista di tre quarti (`v3` in `misure.json`).

## Misurato
- Le macchine delle tre viste sono ricostruite con gli stessi punti (`misure.json`); la scala viene dalla pianta.
- Facciata intera: larga 9,74 m, alta 16 m al cornicione e 19,2 con la croce; porte 1,26 x 2,35; nicchia, mensola, cartiglio, cornicioni, capitelli, raccordi, vasi, lampioni, zoccolo di travertino, cordolo giallo e nero, cavi e numeri civici.
- Le due scritte (cartiglio e base della statua) sono copiate dalle foto.
- I colori sono confrontati zona per zona con le foto.

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro e tetto**: forma dalla pianta e dalle foto aeree; altezza della navata e finestrella ad arco dalla panoramica, il resto è semplice.
- **Parte bassa a destra**: nelle foto la coprono un'auto e un balcone; è lo specchio della sinistra.
- **Vetri del finestrone**: i colori e i giri sono quelli, il disegno esatto delle tessere no.

## Semplificato o cambiato apposta
- **Cartiglio**: sopra la prima riga c'è un'altra scritta che non si legge; manca.
- **Tetto**: nelle foto aeree c'è una macchia scura sulla falda, forse un lucernario; non si capisce e non è stata messa.
- La croce in cima nel vero è luminosa: qui è bianca, senza luce sua. Le porte sono chiuse.
- Le luminarie di Natale e i segnali stradali delle foto non ci sono.
- Il viso della statua viene da un passante di Microsoft Rocketbox (MIT), rimpicciolito e senza capelli.
