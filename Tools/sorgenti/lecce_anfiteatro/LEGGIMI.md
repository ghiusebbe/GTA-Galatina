# Anfiteatro romano di Lecce — fonti

La parte scoperta in Piazza Sant'Oronzo (circa un terzo del monumento: il resto è sotto la piazza e i palazzi). Ricetta: `Modelli/lecce_anfiteatro.py`.

## Posizione
- Ortofoto della Regione Puglia (2016 e 2022): bordo dello scavo, arena, gradinate, camminamento e pilastri combaciano.
- `Tools/controlla_aerea.py` qui non basta: vede solo quello che supera la quota della piazza, cioè la rovina a sud-ovest.
- `heading` 0; `scavo` è il muro della piazza preso da OpenStreetMap, `clearArea` lo stesso giro 80 cm più largo (toglie i muretti della mappa).

## Foto e disegni (solo riferimento: nessuno è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| v1, v2, v4, v5, v6: gradinate, arena, archi | `visitlecce.eu/it/luogo/anfiteatro-romano` | non dichiarata: non ripubblicare |
| vista dall'alto del rilievo laser | `ideha.cnr.it/en/anfiteatro-di-lecce/` | non dichiarata: non ripubblicare |
| quote del terreno e delle gronde | Carta Tecnica, Regione Puglia - SIT | dati pubblici |

Storia e misure pubblicate (102 x 83 m in tutto, arena 53 x 34 m, 68 arcate in origine): `italia.it`, `quisalento.it`, `quotidiano.net`.

## Misurato
- Pianta: due ellissi (scarto dell'arena 18 cm) e, lungo l'anello, muri, scale e stanze letti sul rilievo laser raddrizzato.
- Alzata dei gradoni (circa 48 cm), corridoio, parapetto, podio, muro in alto: la stessa pietra ritrovata in due foto.
- Boccaporti, scale nel muro in alto, bocca del corridoio, porte dell'arena, arco murato nel muro a sud, paracarri.
- Profondità: scavo esterno e cima della rovina confrontati con le quote della Carta Tecnica.

## Stimato
- Altezza dei pilastri e degli archi dell'anello: +/- 0,3-0,5 m.
- Le due scale dalla piazza (a est e a sud-ovest): il posto è quello vero, i gradini no.
- Stanze e corridoi dietro i cancelli: chiusi, non modellati. Balaustra a quota uguale tutto attorno.
- I blocchi crollati sono a file e a zone come nel rilievo, non uno per uno.
- I fregi dell'arena sono al museo: qui non ci sono, come dal vero.
