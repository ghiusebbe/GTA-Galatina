# Chiesa Madre di Galatone: fonti

Collegiata dell'Assunta, in Largo Chiesa. Ricetta: `Modelli/galatone_chiesa_madre.py`.

Costruita fra il 1591 e il 1595 sopra una chiesa più vecchia, da Scipione Fanuli di Galatone e Giovanni Maria Tarantino di Nardò. Croce latina, quattro cappelle per lato, facciata di carparo a tre ordini. Il campanile è del 1599-1750: i primi due piani entro il 1614, il terzo nel 1750.

## Posizione
- Pianta da OpenStreetMap e Carta Tecnica, controllata sulle ortofoto dal 2006 al 2023. Il punto del luogo sta 8 m dietro la facciata, dentro la sagoma; `heading` 288,8.
- Nella mappa chiesa e campanile sono due case: la `clearArea` le toglie tutte e due.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| W: facciata, fianco sinistro e campanile, 2012, di Lupiae | Wikimedia Commons, "Collegiata dell'Assunta Galatone.jpg" | CC BY-SA 3.0 |
| M: lo stesso lato da più lontano, di Nadia Giammarco | moto-ontheroad.it | non dichiarata: non ripubblicare |
| pianta, altezze, tetti | ortofoto e Carta Tecnica, Regione Puglia - SIT Puglia | dati pubblici |

Le camere in `misure.json` vengono da un calcolo più rigido di quello di `Tools/fotocamera_foto.py`: in più ci sono la gronda della navata orizzontale, il fianco a piombo e il campanile quadrato. Rilanciare lo strumento le riscrive con quelle normali, un po' meno precise. Scarto medio 2,9 pixel su W (larga 1920) e 1,8 su M (larga 1200).

## Misurato
- Facciata: primo ordine (cornice a 11,5 m), secondo (20,9 m), attico (25,4 m); lesene, arco e porta, finestre, bifora, frontone spezzato, balaustre, nicchie, mensole. Lo stesso punto letto sulle due foto torna di solito entro 10 cm.
- Campanile: tre piani, 25,6 m (la Carta Tecnica dice 25,7). Cappelle: 10 m (la Carta 10,1).
- Navata: gronda a 19,8 m. La quota 16,4 m della Carta sta sul transetto, che dalle ombre delle ortofoto è più basso della navata.
- Fianco sinistro: le prime due campate della navata e la prima lesena in basso.

## Stimato
- Il resto del fianco sinistro ripete le prime campate; il fianco destro è uguale al sinistro. Finestre del transetto e del coro, tutto il retro.
- Colmo del tetto (21,9 m). Lato destro e retro del campanile, uguali agli altri con meno dettagli.
- Quanto sporgono i gradini (2,5 m): dalla foto si vede bene la larghezza, meno la profondità.

## Semplificato
- Stella e conchiglia dei due archetti in alto, fregi e lapide consumata: disegno generale. Lo stemma del frontone è inventato.
- La porta è chiusa: niente interno. La targa della via è liscia, i cartelli stradali li mette il gioco.
- Le collisioni della scalinata sono una rampa liscia, perché la via del gioco le passa accanto.
