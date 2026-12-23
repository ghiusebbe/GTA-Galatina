# San Francesco d'Assisi a Gallipoli: fonti

Sulla Riviera, di fronte al mare, nella città vecchia. Ricetta: `Modelli/gallipoli_san_francesco.py`.

Chiesa e convento dei francescani, del Duecento secondo la tradizione (1217, non confermato), rifatti fra Quattro e Cinquecento. La facciata in carparo è del 1736, dell'architetto Mauro Manieri: uno schermo a due ordini, col portico sotto e una loggia concava sopra. Dentro, dieci altari barocchi e la cappella "degli Spagnoli" col Malladrone.

## Posizione
- Il punto del luogo sta 8 m dietro la facciata; `heading` 72,1. L'asse è spostato di 60 cm verso nord rispetto alla mezzeria di OpenStreetMap: così tornano insieme la foto aerea del 2023 e gli spigoli della cappella.
- `clearRadius` 0: la sagoma di OpenStreetMap contiene già tutta la pianta e la toglie il gioco.

## Fonti (solo riferimento: nessuna foto è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| F: facciata di fronte; D: facciata e cappella da destra; altre della cappella e dell'interno (gennaio 2020) | Media Center for Art History, Columbia University (mcid.mcah.columbia.edu) | solo consultazione: non ripubblicare |
| G: facciata da destra, da vicino | gallipolinelsalento.it | non dichiarata: non ripubblicare |
| R: facciata e cappella da lontano | religiana.com | non dichiarata: non ripubblicare |
| storia | it.wikipedia.org; gallipolinostra (pineli.wixsite.com) | testi, solo consultati |
| pianta | OpenStreetMap | ODbL |
| ortofoto 2006-2023, Carta Tecnica 1:5.000 | Regione Puglia - SIT Puglia | dati pubblici |

Le camere in `misure.json` vengono da un calcolo a parte, con le quattro foto risolte insieme sugli stessi spigoli (i `punti` non ci sono: il file serve al confronto di `anteprima_modello.py --foto`, non va rilanciato `fotocamera_foto.py`). Scarto medio: fra 1,6 e 2,3 pixel.

## Misurato
- Facciata: larga 19,2 m, alta 18,8 m (20 con la croce). Ordini, lesene, cornici, arcone ribassato, balaustre cieche, finestra, curva della loggia coi due archi aperti, attico, vasi e guglie.
- Il muro pende all'indietro di 3 cm ogni metro: nel modello c'è (`scarpa()`), senza le cime non tornano sulle foto.
- Portico: profondo 3,2 m, porta di 1,7 x 3,4 m, mostra e timpano spezzato.
- Cappella a otto lati: alta 10,1 m, finestre a nicchia, pluviali, macchie d'intonaco caduto.
- Tetti: navata, muretto di traverso, corpi a sud (ortofoto).

## Stimato
- Fianco nord su via Saponere e fianco sud dietro la cappella: finestre e porta messe a occhio. Navatella e cappelle alte 7 m, navata 10,6.
- Retro: due finestrelle una sull'altra, viste solo dall'alto.
- Il fondo della finestra alta, nascosto dalla cornice.

## Semplificato
- Bassorilievi ed emblema francescano: disegno generale, non copie esatte.
- La porta è chiusa: si entra nel portico, non in chiesa. Cartelli, cassonetti e dissuasori non ci sono.
