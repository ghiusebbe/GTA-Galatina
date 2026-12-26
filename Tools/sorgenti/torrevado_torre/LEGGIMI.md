# Torre Vado (Morciano di Leuca): fonti

Torre tonda del Cinquecento sul porticciolo di Torre Vado, restaurata e intonacata, con finestre ad arco acuto e merli aggiunti in tempi recenti. Ricetta: `Modelli/torrevado_torre.py`.

## Posizione
- Centro: il punto di OpenStreetMap coincide col cerchio disegnato nel DBT della Regione Puglia (raggio 5,6 m). `heading` 0: nella ricetta x è levante, y tramontana.
- `offset` di 25 m verso l'interno (22 a levante, 12 a tramontana): nella mappa accorciata il punto vero finisce a filo dell'acqua. `spianata` a 4,9 m.
- La base sta circa 4,3 m sul mare: più in alto del vero.
- La litoranea del gioco passa a 150 m e 40 m più su. La sterrata a tornante è disegnata nel modello (`sentiero()`, 336 m, pendenza media 12%): nel vero la torre è in mezzo alle case del porto.
- In `torrevado_torre.prefab` il centro (`m_LocalReferencePoint`) è messo a mano sulla torre: lo script usa la metà dell'ingombro, che con la sterrata cade 60 m più in là.
- `clearArea` è la terra del modello più la striscia della sterrata: se cambia `SENTIERO` va rifatta.

## Foto e carte (solo guardate e misurate: nessuna immagine è nel progetto o sul modello)
- Burgenwelt, sei foto, tutti i diritti riservati: <https://www.burgenwelt.org/italien/morciano_torre-vado/object.php>
- Ortofoto 2016 e 2019 e DBT: Regione Puglia - SIT Puglia.
- Elenco e forma: <https://it.wikivoyage.org/wiki/Torri_costiere_del_Salento>
- Schede del catalogo, lette solo nel riassunto della ricerca, da ricontrollare: <https://sigecweb.beniculturali.it/sigec/item/print/ICCD16287748> e <https://sigecweb.beniculturali.it/sigec/item/print/ICCD16287745>

## Misurato (le sei foto risolte insieme, scarto medio circa un pixel; scala dal DBT)
- Raggio 5,82 m a terra, 5,05 al cordone (5,6 m), 5,00 sotto il parapetto; parapetto 5,12; cima dei merli 11,07 m. 36 merli, 80 beccatelli.
- Sei coppie di finestre, una sopra l'altra: azimut 236, 219, 144, 125, 44, 322; quattro caditoie.
- Torretta sul tetto 3,3 × 2,2 m, cima 12,55 m.
- Muri merlati, porticina, recinto tondo, cancello coi vasi, muro a scarpa col comignolo: posizioni e altezze.
- Zoccolo di roccia, scalini e muraglione a ponente.

## Stimato, da correggere se arrivano foto o misure
- La porta della torre e la scala curva che ci sale: da fuori si vede solo il parapetto.
- I lati della casa bassa e del cortile verso la torre, con porte e finestre.
- Il lato fra tramontana e levante, che nessuna foto prende da vicino.
- Rocce, piante, aiuole e chiazze dell'asfalto. Gli scalini sono più numerosi del vero, perché qui il terreno scende di più.
