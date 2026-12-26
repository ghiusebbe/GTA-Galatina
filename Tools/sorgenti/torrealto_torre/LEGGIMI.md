# Torre dell'Alto, o di Santa Maria dell'Alto (Nardò): fonti

Torre costiera quadrata del 1568-69, in cima alla scogliera fra Porto Selvaggio e Santa Caterina. Ricetta: `Modelli/torrealto_torre.py`, con i pezzi
comuni di `Modelli/torri_cesareo.py` e `Modelli/pietrame.py`.

## Posizione
- Nel vero sta a 40.14293, 17.97676 (centro letto sulle ortofoto 2016, 2019 e 2023; il punto di OpenStreetMap è 10 metri più a est, perché conta lo
  scalone). Nella mappa accorciata cadrebbe addosso alla caletta di Porto Selvaggio, quindi il luogo ha coordinate spostate apposta su una punta sua:
  per il confronto con la foto aerea si usano quelle vere.
- `heading` 213: la facciata con lo scalone guarda a nord-nord-est (azimut 33). Quota 36 m, come il piede vero.
- `terrenoVero` e `spianata`; il terreno sotto il modello è in `terreno.json` (`python3 Tools/terreno_modello.py torrealto_torre --largo 6 --controlla`).
- I 180 pini d'Aleppo a levante sono `arredi` del luogo: li scrive in `world.json` la ricetta con `-- arredi`.

## Fonti (solo guardate e misurate: nessuna immagine è nel progetto o sul modello)
- Ferrari, Giuri, Giuri, [Torre di Santa Maria dell'Alto, Nardò](https://doi.org/10.4995/Fortmed2025.2025.20358), FORTMED 2025 (CC BY-NC-SA): piante,
  prospetti e sezione in scala da un rilievo laser del 2024. Da qui vengono quasi tutte le misure.
- [Tesi di Loris Palese, Politecnico di Torino](https://webthesis.biblio.polito.it/11751/1/tesi.pdf), pagg. 55 e 71: la foto dello scalone.
- Ortofoto 2016, 2019 e 2023 e quote del DBT: Regione Puglia - SIT Puglia. Pianta: © OpenStreetMap contributors (ODbL).

## Misurato
- Doppio zoccolo, scarpa fino al cordone, muri, beccatelli e caditoie, merli, torretta sul terrazzo, porta alta nel riquadro bianco, finestre:
  dai prospetti in scala (margine 10 cm).
- Scalone di tre rampe su tre archi con l'invito a mezzo tondo, compreso il cancelletto nel pilone.
- Controllo: una foto con 25 punti (`misure.json`), scarto mediano 5 pixel su 827.

## Stimato, da correggere se arrivano foto
- **Colore e pietre** dei tre lati senza scalone: forma dai prospetti, tinta copiata dalla facciata.
- **Terrazzo**: torretta, comignolo e cassone hanno la pianta giusta, l'aspetto è semplice.
- **Roccia, agavi e cespugli** attorno: disposti a caso, coi sentieri presi dalle ortofoto.

## Semplificato
- La porta è chiusa: sullo scalone si sale, dentro non si entra.
