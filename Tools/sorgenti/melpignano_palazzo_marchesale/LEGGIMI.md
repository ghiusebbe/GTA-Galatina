# Palazzo Marchesale Castriota (Melpignano): fonti

Il palazzo dei marchesi Castriota in Via Roma: facciata lunga 50 metri con otto finestre a timpano, portale con due colonne che reggono il balcone, cornicione con l'iscrizione latina e frontone. A destra l'ala vecchia con la guardiola e il muro fino alla torre tonda. Dietro, verso il giardino, l'arcone, la loggia con le colonne, le logge a est e il cortile chiuso dalla balaustra. Ricetta: `Modelli/melpignano_palazzo_marchesale.py`.

## Storia
- Costruito nel Seicento (la data che si legge più spesso è il 1636) sopra una fortificazione più vecchia, di cui restano il muro e la torre tonda. Poi restaurato.
- Pagine lette: https://www.italia.it/it/puglia/melpignano/palazzo-marchesale-castriota , https://iltaccodibacco.it/melpignano/palazzo-marchesale-castriota , https://www.borghiautenticiditalia.it/news/presentato-parigi-il-recupero-del-palazzo-marchesale-di-melpignano-le , https://www.lavocedimaruggio.it/wp/fortezze-e-castelli-di-puglia-il-palazzo-marchesale-castriota-scanderbeg-di-melpignano.html

## Posizione
- Il punto del luogo sta 3 m dietro la facciata, sull'asse del portone. `heading` 157,4 (la facciata guarda quasi a nord).
- Pianta da OpenStreetMap, controllata sulle ortofoto (il cortile col cancello si vede bene in quelle del 2016 e del 2019) e sulla Carta Tecnica.
- `scavo`: androne, cortile e gradini del cancello stanno sotto la quota della strada, quindi li' il terreno del gioco va tolto. Se cambia la pianta del cortile o dell'androne va cambiato anche quello.

## Foto (solo riferimento: nessuna e' nel progetto o sul modello)

| Nome | File | Che cosa | Da dove |
|---|---|---|---|
| c0, c1 | `misure.json` | facciata, di fronte e di lato | https://capriellorestauri.com/en/restoration/marchesale-de-luca-palace-melpignano-le/ (Capriello Restauri) |
| it | `misure.json` | facciata intera con l'ala vecchia | https://www.italia.it/it/puglia/melpignano/palazzo-marchesale-castriota |
| c2, c7 | `misure_giardino.json` | lato giardino, da fuori la balaustra e dal cortile | Capriello Restauri, stessa pagina |

Licenze non dichiarate: guardate e basta, da non ripubblicare. Altre foto delle stesse pagine sono servite per i dettagli (portale, stemma, loggia, androne). Ortofoto e Carta Tecnica: Regione Puglia - SIT Puglia.

## Misurato
- Facciata: tutte le aperture, timpani dritti e curvi, festoni, portale con le colonne e le bugne, balcone, stemma, mensole, iscrizione parola per parola, cornicione, frontone.
- Ala vecchia: muro, porta, guardiola sulle mensole.
- Lato giardino: arcone e secondo arco, loggia, logge a est sui tre piani, finestre, tiranti di ferro, balaustra a punte di diamante, cancello. Le due foto danno le stesse misure a 15 cm.
- La foto c2 ha le verticali raddrizzate: senza dirlo al programma (`"occhio": [1.0, 1.0]`) la macchina finiva a 10 metri d'altezza e tutte le quote venivano sbagliate di mezzo metro.

## Stimato, da correggere se arrivano foto
- **Quota del cortile**: 1 m sotto la strada, a 20 cm circa. La discesa dell'androne (11%) viene da li'.
- **Primo e ultimo pezzo dell'iscrizione**: nelle foto si leggono male.
- **Iscrizione sopra la porta della loggia**: solo i segni delle righe, senza parole.
- **Muro fino alla torre e torre tonda**: altezza e cima rotta a occhio.
- **Retro a ovest** (dietro l'ala vecchia): liscio, nessuna foto. Anche la forma dei tetti di quella parte viene solo dall'ortofoto.
- **Loggia rotta sopra l'ala vecchia**: fatta a occhio.

## Adattato al gioco
- Si passa dal portone aperto a meta' (un'anta sola), si scende per l'androne al cortile e si esce dal cancello nel giardino. Le stanze sono chiuse.
- Il giardino vero sta circa mezzo metro sotto la strada, qui e' alla stessa quota: per questo il cancello ha cinque gradini.
- Attorno al cortile c'e' solo una striscia di prato; il resto del giardino e' il terreno del gioco.
