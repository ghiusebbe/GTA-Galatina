# Cattedrale di Sant'Agata (Gallipoli) — fonti

Facciata in carparo a due ordini, navata bianca, transetto, coro e campanile con orologio e meridiana. Ricetta: `Modelli/gallipoli_cattedrale.py`.

## Posizione
- Pianta da OpenStreetMap e DBT Puglia, controllata sull'ortofoto della Regione Puglia (`Tools/controlla_aerea.py --modelli gallipoli_cattedrale`):
  il contorno combacia. Facciata su via Duomo, `heading` 74.
- In `towns/gallipoli.json` l'edificio unico "Duomo e Curia Vescovile" è stato diviso a mano in cattedrale, Curia e casa bianca a destra.
  **Se si rilanciano `osm_to_salento.py` o `altezze_dbt.py` su Gallipoli la divisione va rifatta.**
  Se si rilancia `altezze_ctr.py` la Curia diventa alta 15,7 m: prende la gronda del transetto. Va rimessa a 11 (stimata).

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| m21, m22 | da sinistra e di fronte, 2020 (uso su richiesta) | Media Center for Art History, Columbia University: `mcid.mcah.columbia.edu/image/1920_puglia2020_basilicacattedraledisantagata_img_021` e `_022` |
| gb | dal basso, con il campanile | `gbviaggi.it/blog/posti-da-visitare/gallipoli-cosa-vedere` |
| food | da sinistra, di giorno | `nuovo.foodismo.it/en/?p=2437` |
| (dettagli) | sculture da vicino | `danheller.com/puglia-gallipoli-cathedral.html` |

Scartate due immagini del web ritoccate o generate (porte al posto delle nicchie).

Notizie: prima pietra 1629, architetto Giovanni Bernardino Genuino (`siia.mcah.columbia.edu/node/320`); parte alta attribuita a Giuseppe Zimbalo,
data 1696 sul frontone (Commons, categoria "Cathedral (Gallipoli)"; Lonely Planet Francia).

## Misurato
- Quattro foto risolte insieme, con i bordi dei due quadranti del campanile come cerchi veri e la gronda del fianco tenuta orizzontale.
  Le camere in `misure.json` sono quelle finali. Scarto medio: m21 6,9, m22 5,5, gb 7,6, food 3,7 pixel. Margine sulle quote ±3-5%.
- **Controprove**: fianco 16,5 m (OSM 17); gronda della navata 18,6 m (DBT 18,6); dalla Carta Tecnica Regionale, sopra la quota della piazza (14,8 m):
  terzo piano del campanile 20,0 m (modello 20,0), terrazza delle navate laterali 9,7 m (modello 9,95), transetto 15,0 m (imposta della volta 14,1, colmo 16,4).
- In metri: facciata 25,0; cornice del primo ordine a 10,4; attico 12,3; cornice alta 18,7; cima 23,5; gronda del fianco 10,5; crociera 21,6;
  campanile largo 4,4 e alto 25, orologio di raggio 1,11 a 13,5, meridiana di raggio 1,14 a 18,5.
- La prima soluzione dava la facciata più alta del 12-13% e la sovrapposizione sembrava comunque buona: nella ricetta la classe `Quota` traduce
  le quote lette allora in quelle vere.
- Tetti dall'ortofoto: navata a due falde e crociera a padiglione in coppi rosati, terrazze chiare sul resto. La pendenza delle falde è stimata.

## Stimato
- Fianco destro, retro e coro (alto circa 15 m), testate del transetto, facce posteriori del campanile, finestre dentro gli arconi della navata.
- Chi sono i santi in cima. Nelle nicchie: San Fausto, Santa Teresa d'Avila, Sant'Agata e San Sebastiano (`komoot.com/highlight/7342650`).
- Non modellati: paracarri con la catena, palme e fioriere. Nella mappa del gioco via Duomo passa a filo della facciata e finirebbero sulla
  strada; per lo stesso motivo i gradini sono più corti (1,55 m).
