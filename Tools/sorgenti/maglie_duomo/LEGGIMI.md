# Duomo di San Nicola, collegiata di Maglie — fonti

Facciata ondulata settecentesca a due ordini, tre navate, transetto, coro, campanile a cinque piani. Ricetta: `Modelli/maglie_duomo.py`.

## Posizione
- Ortofoto della Regione Puglia del 2019 e del 2023 e Carta Tecnica Regionale (`Tools/controlla_aerea.py --modelli maglie_duomo`).
- L'ortofoto pende: i muri alti cadono di lato di circa 1,3 m. L'asse della chiesa è stato corretto con il campanile, visto anche nelle foto da terra.
- `heading` 79,4: la facciata guarda quasi a ovest, verso via Roma.
- **Piazza Duomo**: OpenStreetMap la disegna come contorno (strada `area=yes`) e nel gioco era diventata una strada larga 7 m ad anello, addosso alla
  chiesa. Ora è una piazza; la via sul fianco sinistro è larga 4,5 m. `osm_to_salento.py` è corretto per le prossime importazioni; gli altri paesi
  hanno altre vie ad anello, non controllate.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| pano | da sinistra, col campanile (colori) | `hotelpanoramico.net/salento/297-visita-maglie-in-un-giorno-le-attrazioni-da-non-perdere` |
| best | da sinistra, più vicina | `bestofpuglia.it/cosa-vedere-a-maglie-comune-salentino/` |
| ita | campanile dal retro | `italia.it/it/puglia/lecce/maglie` |
| c574, c575, c578, c579, c581, c583, c577 | facciata, parte alta, campata destra, portale, campanile (bianco e nero) | Fototeca della Bibliotheca Hertziana, `nav.biblhertz.it/browse/FLD_28803` |

Notizie sul campanile (circa 48 m, 1686-1690, pietra leccese, cinque piani) da `fondoambiente.it/luoghi/campanile-duomo-di-maglie`.

## Misurato
- Sette foto della facciata risolte insieme: scarto medio da 1,7 a 5,2 pixel. Campanile risolto a parte dalle quattro balaustre: da 2,3 a 4,6 pixel.
- Controprova: il cornicione del coro, letto nella foto del campanile, esce a 15,25 m in quattro punti diversi.
- In metri dal sagrato (0,45 sopra la strada): facciata larga 20,8; cornice del primo ordine 8,7; cima del secondo 16,4; attico d'angolo 10,8;
  transetto 15,85; coro 15,25; campanile con balaustre a 11,05 / 19,8 / 27,8 / 35,7, cupolino 44,9, bulbo 46,2.

## Stimato
- Fianco destro (copia del sinistro), finestre dei fianchi alti, finestrone destro e parte bassa del retro, piano terra del campanile, tetti.
- La cornice alta della facciata: le foto dal basso e di lato non concordano per 15-20 cm.
- Volti dei putti e dettaglio degli stemmi: si riconoscono, ma non sono copie. Disegno delle maioliche semplificato in un motivo a zig-zag.
- Non modellati: alberi, fioriere, cartelli.
