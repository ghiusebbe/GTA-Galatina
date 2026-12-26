# La guglia gotica di Castelforte — fonti

Torre sottile di fantasia nel cortile a sud-est del castello (`taviano_castelforte`), fra Taviano e Racale: Novecento, abbandonata e di proprietà privata. Ricetta: `Modelli/taviano_castelforte_guglia.py`.

## Posizione
- Punto (39.979451, 18.058944): ortofoto 2019 e 2023 della Regione Puglia (SIT Puglia, CC BY 4.0), dalla base della torre e dalla sua ombra. Non è in un paese.
- Fuori dai paesi la mappa è accorciata: l'`offset` rimette fra guglia e castello la distanza vera (102,6 m a est, 114,4 m a sud). Per questo `controlla_aerea.py` disegna il contorno blu
  spostato: per controllare la pianta si toglie l'`offset` da una copia di `world.json`. Fatto: muro, rigiri e basamento combaciano.
- Il cortile è in piano a 78,4 m (Carta Tecnica e DBT), poi la collina scende a nord-est.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Che cos'è | Licenza |
|---|---|---|
| sud | dal cortile, facce sud-ovest e sud-est, da `phmuseum.com/projects/castelforte` | riservata: non ripubblicare |
| nord | da nord, facce nord-est e nord-ovest, da `komoot.com/highlight/2957656` | riservata: non ripubblicare |
| lontano | da nord, da `komoot.com/highlight/5170152` | riservata: non ripubblicare |

## Misurato
- Altezze e larghezze di ogni piano (`livelli` in `misure.json`): tre foto risolte insieme, con la scala presa dall'ortofoto. Altezza 28,5 m, con un errore di circa 1 m in tutto; le proporzioni sono più precise.
- Facce sud-ovest e sud-est: finestre, feritoie, loggetta, garitte, maioliche, colori della punta. Sovrapposte alla foto combaciano.
- Muro del cortile: posto, lunghezza e luce delle aperture dall'ortofoto e dalla sua ombra.

## Stimato
- Facce nord-est e nord-ovest: sagoma e finestre grandi si vedono nella foto da nord, le feritoie piccole sono a specchio delle altre due.
- Basamento sotto i 2,8 m, porticina e gradino: nelle foto non si vedono, li coprono gli alberi o l'inquadratura.
- Muro: altezza (3,1 m) e disegno degli archi. Il muro vero continua a chiudere il cortile; qui ci sono solo i primi metri dei due lati, chiusi da un pilastro.
- Pini e cespugli: posto dall'ortofoto, tipo a occhio. Non si entra e non si sale.
