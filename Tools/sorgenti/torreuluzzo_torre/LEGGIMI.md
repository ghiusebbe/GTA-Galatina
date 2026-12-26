# Torre Uluzzo (Nardò): fonti

Torre costiera del 1568, detta anche Crustano, mezza crollata sopra la baia di Uluzzo, nel parco di Porto Selvaggio. Ricetta: `Modelli/torreuluzzo_torre.py`,
con i pezzi per i ruderi di `Modelli/pietrame.py`. Perché e quando sia crollata non è scritto nelle fonti qui sotto: nel gioco e nei documenti non lo si dice.

## Posizione
- Il punto del luogo è il centro della torre; `heading` 32: x corre verso sud-est, la faccia di riferimento è quella di sud-ovest, con le caditoie, che guarda il mare.
- La torre è a 28 m sul mare (nel vero circa 30: DBT). La costa attorno è la riva vera a misura reale: `Tools/punte.py` e `Tools/sorgenti/punte.json`.
  Ci si arriva dalla stradina `st_torre_uluzzo`, che si stacca dalla litoranea, e poi a piedi.
- Il luogo ha `terrenoVero`; il terreno sotto il modello è in `terreno.json` (`python3 Tools/terreno_modello.py torreuluzzo_torre --largo 6 --controlla`).

## Fonti (solo guardate e misurate: nessuna immagine è nel progetto o sul modello)
- [Tesi di Loris Palese, Politecnico di Torino](https://webthesis.biblio.polito.it/11751/1/tesi.pdf), pagg. 56-57 e 113-134: prospetti disegnati e misurati (I. Piccione)
  e le quattro foto dal drone di Marco Biagio Monopoli, una per spigolo.
- [Tesi di Alessia Giannone, Politecnico di Torino](https://webthesis.biblio.polito.it/secure/10112/1/tesi.pdf), pag. 88 e seguenti: altre foto, per controllo.
- Ortofoto 2016 e 2019 e quote del DBT: Regione Puglia - SIT Puglia. Pianta: © OpenStreetMap contributors (ODbL).

## Misurato
- Le quattro foto dal drone sono risolte insieme (`misure.json`), scarto medio 3 pixel su 1654; la scala viene dal prospetto (9,4 m alla base, 8,3 in cima).
- Muri a scarpa fino in cima, 9,3 m di lato a terra; cornice a 7 m; cima da 5 a 8,4 m, il dente di nord a 10. Profilo dei crolli letto faccia per faccia (margine 20 cm).
- Pavimento del piano alto a circa 4,9 m: sotto la torre è piena. Le due grotte alla base, i resti delle caditoie, gli spigoli di blocchi, l'intonaco rimasto.
- I lentischi più grandi e i sentieri, dalle ortofoto; il muretto a secco crollato di nord-est.

## Stimato, da correggere se arrivano foto
- **Dentro**: macerie ed erba si vedono solo dall'alto; la nicchia murata nel dente di nord è letta da una foto sola.
- **Fondo delle due grotte** (2,5 e 1,4 m): nelle foto è in ombra.
- **Le pietre**: grandezza e quantità come nelle foto, ma una per una sono messe a caso.

## Semplificato
- Il prato attorno è in piano; nel vero scende piano verso la scogliera.
- Dentro la torre non si sale: nessuna scala né nel vero né qui.
