# Teatro romano di Lecce — fonti

La parte scoperta fra Via del Teatro Romano, Via Arte della Cartapesta e il convento di Santa Chiara. Ricetta: `Modelli/lecce_teatro.py`.

## Posizione
- Origine = centro dei cerchi dell'orchestra; asse girato di 6,9 gradi (`heading` 353.1). Messo a posto su una foto da drone a piombo, sulle ortofoto della
  Regione Puglia (2016 e 2022) e sulle case della mappa: i muri tornano entro 10-40 cm.
- `scavo` in `world.json` è il giro interno dei muri (lo stesso `HOLE` della ricetta, girato); `clearArea` è 30-50 cm più larga e toglie i muretti della mappa.
- Se cambia la pianta: prima la ricetta, poi `scavo` e `clearArea`, il prefab, `genera_rilievo.py` e `bordi_strade.py`.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| foto dal drone, dalla strada, facciate del convento e della casa del museo | [Wikimedia Commons, "Ancient Roman theatre (Lecce)"](https://commons.wikimedia.org/wiki/Category:Ancient_Roman_theatre_%28Lecce%29) | libere, vedi le singole pagine |
| ortofoto, quote del terreno e delle gronde | Regione Puglia - SIT Puglia | dati pubblici |

Storia e misure pubblicate (età di Augusto, scoperto nel 1929, 12 gradoni da 35 x 75 cm in 6 spicchi, palco alto 70 cm, profondo 7,70 m e largo 30):
[Musei Puglia](https://museipuglia.cultura.gov.it/musei-puglia/anfiteatro-e-teatro-romano-di-lecce/), [museionline.info](https://www.museionline.info/tipologie-museo/teatro-romano-di-lecce),
[Sharryland](https://www.sharry.land/en/wonders/il-teatro-romano-di-lecce).

## Misurato (due foto con la macchina ricalcolata più la foto a piombo)
- Raggi e quote delle tre file dei seggi, della transenna di marmo coi tre varchi e degli undici gradoni; le tre scalette che si vedono; dove i gradoni sono crollati.
- Palco: bordo, blocchi, solchi, fossa, toppa di cemento, ghiaia; canale del sipario; muretto e viottolo dietro.
- Muro a ponente (terrazza, arco murato, finestroni a sesto acuto), pilastro a scarpa, facciata del convento (prime tre file di finestre, balcone), casa del museo.

## Stimato
- Finestre del convento oltre la terza verso levante: stesso passo delle prime (3,27 m).
- Muro della casa a levante e la sua loggetta: visti solo di sbieco. Il fondo della scala sotto la terrazza.
- Il cancello a sud-est c'è; qui è lasciato aperto e di lì si scende (dal vero si entra dal museo).
- Muschio, erba e pietre sparse sono a zone come nella foto, non uno per uno. Fra un gradone e l'altro (35 cm) le collisioni hanno un mezzo gradino: il giocatore sale al massimo 30 cm.
