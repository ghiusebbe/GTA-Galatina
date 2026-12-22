# Chiesa di San Matteo, Lecce — fonti

Costruita fra il 1667 e il 1700 su disegno di Giovanni Andrea (o Achille) Larducci, finita probabilmente da Giuseppe Zimbalo. Facciata convessa sotto e concava sopra, sul modello di San Carlo alle Quattro Fontane del Borromini. Ricetta: `Modelli/lecce_san_matteo.py`.

## Posizione
- Ortofoto della Regione Puglia del 2019 e del 2023 (`Tools/controlla_aerea.py --modelli lecce_san_matteo`) e sagome di OpenStreetMap.
- Il punto in `world.json` sta 18 m dietro il filo della facciata. `heading` 77,1: la facciata guarda verso via dei Perroni. Le case vicine toccano i fianchi senza entrarci: `clearArea` non serve.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| cic | da destra, dal basso | `ciceru.com/blog/places/italy/lecce/chiesa-di-san-matteo-eba1eec3` |
| corr | ordine basso e sagrato (panorama ricucito: il bordo in basso non è affidabile) | `corrieresalentino.it/2023/11/alla-scoperta-del-salento-la-chiesa-di-san-matteo/` |
| gps | ordine alto, da sinistra | `gpsmycity.com`, scheda 61409 |
| info1 | intera, da sinistra | `infopointlecce.it/portfolio-item/chiesa-di-san-matteo/` |
| sigec | intera, da destra (bianco e nero) | `sigecweb.beniculturali.it/sigec/item/print/ICCD11973810` |
| (senza misure) | primi piani di fastigio ed edicola | `nomads-travel-guide.com/places/chiesa-di-san-matteo` |

Storia: `visitlecce.eu/it/luogo/chiesa-di-san-matteo`; leggenda della colonna: `leccenews24.it/turismo/viaggi-itinerari/colonna-del-diavolo-chiesa-san-matteo-lecce.htm`.

## Misurato
- Pianta curva dei due ordini, colonne, cornici, mensole, porta, edicola, serliana, nicchie, pinnacoli, fastigio e croce: dalle cinque foto risolte insieme (scarti quasi tutti sotto 15 cm).
- Navata, presbiterio e tetti: pianta dalle ortofoto.

## Stimato
- Fianchi e retro: finestre, lesene, fasce e altezza delle cappelle.
- Volti, mascheroni e fiori: si riconoscono, ma non sono copie. L'iscrizione della lapide è solo il segno delle righe.
- La metà destra e la sinistra sono specchiate, tranne la colonna strigliata.
- Non modellati: interno, lampione, cartelli.
