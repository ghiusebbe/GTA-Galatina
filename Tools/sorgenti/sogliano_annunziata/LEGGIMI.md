# Chiesa di Maria Santissima Annunziata e Municipio a Sogliano Cavour: fonti

In Piazza Armando Diaz, all'angolo con Via Rimembranza. Ricetta: `Modelli/sogliano_annunziata.py`.

Chiesa del convento degli Agostiniani, finita nel 1660 (la data è sul finestrone). Sulla facciata lo stemma dei Filomarino e, nelle nicchie, Sant'Agostino e San Nicola da Tolentino. Il convento accanto è del Comune dal 1867 e oggi è il Municipio. Notizie da [Wikipedia](https://it.wikipedia.org/wiki/Sogliano_Cavour).

## Posizione
- Il punto del luogo sta 8 m dietro la facciata, sull'asse; `heading` 56. Pianta dalle ortofoto della Regione (2006, 2019, 2023; quella del 2016 è deformata sulla navata).
- La carta dà la chiesa e il convento come un isolato solo alto 5 m: `Tools/stacca_case.py` lo divide lungo il modello. Il convento dietro resta alto 5 m, meno del vero (la facciata è a 9,6 m).

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Da dove | Licenza |
|---|---|---|
| commons_verticale, 20 novembre 2010, di Lupiae | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Chiesa_dell%27Annunziata_Sogliano_Cavour.jpg) | CC BY-SA 3.0 |
| commons_orizzontale, stesso giorno e autore | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Chiesa_dell%27Annunziata_Sogliano_Cavour1.jpg) | CC BY-SA 3.0 |
| pianta | ortofoto, Regione Puglia - SIT Puglia | dati pubblici |

Le due foto sono frontali e risolte insieme, con la simmetria della facciata. Scarto: da 1 a 3 pixel su 1280. La scala viene dal cornicione, lungo 11,85 m nelle ortofoto.

## Misurato
- Facciata: 10,5 m di larghezza, 15 m di altezza; paraste d'angolo, trabeazione coi dentelli, zoccolo.
- Finestrone con grata, stemma, portale (porta 2,2 x 4,4 m), colonne, volute spezzate, statua della Vergine, guglie, nicchie.
- Municipio: arco, finestra delle bandiere, prima finestra piccola, targhe, cornice a 9,6 m.

## Stimato, da correggere se arrivano foto
- **Torretta delle campane**: posizione e altezza (circa 19 m) dalle ombre nelle ortofoto; la forma è inventata.
- **Fianco sinistro e retro**: tre finestre alte e lesene si intuiscono dall'alto; il presbiterio è solo pianta e altezza.
- Terza e quarta finestra del Municipio: posizione dalle ortofoto, misure uguali alla seconda.
- Disegno esatto dello stemma e dei due santi, che nella realtà sono consumati e senza testa.

## Semplificato
- Fioriere, transenne, segnali stradali, cavi e adesivi sul muro del Municipio non ci sono.
