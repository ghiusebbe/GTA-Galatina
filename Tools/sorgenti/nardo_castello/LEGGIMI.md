# Castello Acquaviva-Personè di Nardò — fonti

Il castello del Quattrocento degli Acquaviva, in Piazza Cesare Battisti, con la facciata rifatta a palazzo dai baroni Personè; è del Comune dal 1933.
Ricetta: `Modelli/nardo_castello.py`.

## Posizione
- Origine = metà della facciata; facciata verso nord-nord-est (`heading` 212.4). Pianta presa dalle case della mappa (blocco, due torrioni davanti, ala bassa col
  torrione di ponente) e controllata sulle ortofoto della Regione Puglia (2016 e 2022): i muri tornano entro 10-40 cm.
- La strada è a zero, il piazzale davanti al portone e il cortile stanno 1,60 m più su. `spianata` a 39,9 m (quota vera di Via Roma e della piazza).
- `clearArea` toglie le quattro case della mappa; `ingombro` comprende anche piazzale e aiuole. Se cambia la pianta: ricetta, poi questi due, prefab,
  `genera_rilievo.py` e `bordi_strade.py`.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| facciata da destra e da sinistra, fianco, torrione | [Wikimedia Commons, "Castello di Nardò"](https://commons.wikimedia.org/wiki/Category:Castello_di_Nard%C3%B2) ("Castello Acquaviva di Nardò", "Castello di Nardò", "La Bandiera", "Nardò LE, Italy - panoramio (14)") | vedi le singole pagine |
| facciata di fronte, fianco col torrione, cortile | [souvenirdiviaggio.it](https://souvenirdiviaggio.it/nardo-cosa-vedere-in-citta-spiagge-piu-belle/) | del sito: solo guardate |
| balcone, conchiglie, trofei da vicino | [Fondazione Terra d'Otranto](https://www.fondazioneterradotranto.it/2012/09/27/note-storiche-sul-castello-aragonese-di-nardo/) | del sito: solo guardate |
| lato di Via Roma e torrione a mandorla | [Cultura Salentina](https://culturasalentina.wordpress.com/2009/11/18/il-bastione-a-mandorla-degli-acquaviva-di-nardo/) | del sito: solo guardate |
| ortofoto, quote del terreno e delle gronde | Regione Puglia - SIT Puglia | dati pubblici |

Storia (Belisario Acquaviva, fossato riempito ai primi del Novecento, facciata dell'ingegnere Generoso De Maglie, Comune dal 1933):
[FAI](https://fondoambiente.it/luoghi/castello-acquaviva-persone), [museionline.info](https://www.museionline.info/tipologie-museo/castello-acquaviva).

## Misurato (quattro foto con la macchina ricalcolata, scarto tipico 1-3 pixel)
- Facciata: zoccolo, corsi di bugne, finestre, balcone, marcapiano, conchiglie (15 per ala, 12 in mezzo), cornicione, merli; il pianterreno che continua fino al torrione.
- Torrione di levante (beccatelli, feritoie, cordone, parapetto), fianco di carparo, mastio, torretta quadrata con quella tonda sopra.
- Gradinata (10 alzate), aiuole alte a bastioncino coi merletti, rampe ai due lati, muro della villa.

## Stimato
- Lato verso la villa comunale: nessuna foto; altezza vera (Carta Tecnica), finestre inventate a passo regolare.
- Torrione di ponente e ala bassa su Via Roma: pianta e altezza vere, finestre e porte a occhio.
- Cortile: due lati da una foto sola; gli altri due (verso la facciata e a sinistra di chi entra) hanno finestre semplici. Dentro le stanze non si entra.
- Il cancello è aperto e la scala si sale fino al ballatoio.
