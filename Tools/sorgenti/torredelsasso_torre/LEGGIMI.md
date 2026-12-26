# Torre del Sasso (Tricase): fonti

Torre quadrata del Cinquecento in rovina, sul ciglio della Serra sopra la litoranea fra Marina di Andrano e Tricase Porto. In piedi restano il lato di tramontana e metà dei due fianchi; il lato di mezzogiorno e la volta sono crollati.
Ricetta: `Modelli/torredelsasso_torre.py`.

## Posizione
- Centro ricavato dal muro di tramontana disegnato nel DBT della Regione Puglia (il punto degli elenchi sta 5 m più a ponente). `heading` 193: quel lato guarda a nord (azimut 13°). Il DBT dà 11°, l'ortofoto 2019 15°, i ponteggi del 2023 8°.
- Le ortofoto 2016 e 2019 mostrano la torre spostata di qualche metro, ogni anno in modo diverso: sul ciglio di un dirupo il raddrizzamento sbaglia. Per questo vale il DBT.
- L'`offset` (circa 118 m a ponente) serve perché la mappa accorciata metterebbe la torre giù dal ciglio: così sta in alto e la litoranea le passa sotto, come dal vero.
- Si arriva da sopra con la sterrata `st_torre_sasso` e un sentiero.

## Rilievo e foto (solo guardati e misurati: nessuna immagine è nel progetto o sul modello)
- Loris Palese, «Torri costiere in Terra d'Otranto. Analisi, recupero e valorizzazione: quattro casi studio», Politecnico di Torino, 2020, CC BY-NC-ND: <https://webthesis.biblio.polito.it/15043/>. Pianta e quattro prospetti in scala, foto.
- Ortofoto e DBT: Regione Puglia - SIT Puglia.
- Nell'ortofoto 2023 attorno alla torre ci sono i ponteggi: il modello mostra il rudere com'era nel rilievo, prima dei lavori.

## Misurato
- Pianta di 8,2 m per lato a terra; scarpa fino a circa 6 m, poi muro dritto; punto più alto a 10,1 m.
- Sagome del parapetto (`CRESTA`), della breccia (`BR_L`, `BR_P`) e della finestrella ad arco (`FINESTRA`); fin dove arrivano i due fianchi (`FL_FINE`, `NU_L`, `NU_P`).
- Il buco della volta (`BUCO`), il mucchio del crollo (`MUCCHIO`) e il terreno addossato ai muri (`ATTORNO`).
- Dove la pietra è scoperta e dove resta l'intonaco (`NUDA`), i cantonali, i fori (`BUCHI`) e le piante sui muri (`CIUFFI`).

## Stimato, da correggere se arrivano foto o misure
- Lo spessore di alcune rotture e la forma del mucchio fra un prospetto e l'altro.
- Le singole pietre: hanno la misura e il colore giusti, zona per zona, ma non sono ricalcate una per una.
- Rocce, piante e sentieri attorno alla torre.

## Semplificato
- Il buco della volta si vede ma non ci si cade dentro: la stanza di sotto non è fatta.
- La rupe è il terreno della mappa con dei massi: meno a picco del vero.
