# Faraglioni delle Due Sorelle, Torre dell'Orso (Melendugno) — fonti

Ricetta: `Modelli/due_sorelle.py` (la roccia la fa `Modelli/roccia.py`).

## Posizione
- Punto vero: 40.26982, 18.43688. Lì, nel gioco, è mare: gli scogli stanno esattamente al loro posto, a 38 m dalla scogliera (veri: circa 55).
- Il punto del luogo è a terra, sulla scogliera di fronte (`offset`). Se cambia il rilievo lì attorno, va rilanciata la ricetta: la quota la legge da `rilievo.bytes`.

## Dati
- `misure.json`: contorni al pelo dell'acqua dalla Carta Tecnica 1:5.000 (foglio 513103), fotocamere ricostruite e sagome dei due scogli contro mare e cielo.
- Ortofoto della Regione Puglia 2016, 2019, 2022: contorni, macchie d'arbusti, terzo scoglio. Regione Puglia - SIT Puglia.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Vista | Da dove |
|---|---|
| dal mare, a ponente (posizione GPS e focale) | [Torre dell'Orso - Le due sorelle.jpg](https://commons.wikimedia.org/wiki/File:Torre_dell%27Orso_-_Le_due_sorelle.jpg) |
| dalla scogliera, a sud (posizione GPS) | [L08 056 Le due Sorelle.jpg](https://commons.wikimedia.org/wiki/File:L08_056_Le_due_Sorelle.jpg) |
| dalla spiaggia, con il terzo scoglio, 2010 | [Torre dell'orso due gemelle.jpg](https://commons.wikimedia.org/wiki/File:Torre_dell%27orso_due_gemelle.jpg) |
| controllo a occhio | [Le due sorelle (Torre dell'Orso).JPG](https://commons.wikimedia.org/wiki/File:Le_due_sorelle_(Torre_dell%27Orso).JPG) |

## Misurato
- Le tre fotocamere sono risolte insieme, sui contorni della carta e su tre punti in comune (le due vette e il masso in mezzo): scarto di pochi pixel (il peggiore una decina), le due posizioni
  col GPS cadono a circa 3 m da quello delle foto. Vengono circa 11,5 m di altezza per lo scoglio di ponente e 11 per quello di levante.
- La roccia resta solo dove cade dentro la carta e dentro la sagoma in tutte e tre le foto.

## Stimato
- Il lato verso il mare aperto (nord): nelle foto non si vede; segue la carta e le sagome viste da dietro.
- Il terzo scoglio: nel 2016 era un cuneo di 18 m, dal 2022 ne resta la testa di ponente (pianta dall'ortofoto); altezza attuale (circa 6 m) e macerie a occhio.
- Banchi, crepe e parte sommersa: a occhio.
