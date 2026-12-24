# San Giorgio, Torre dell'Orologio e Cappella dell'Assunta (Melpignano): fonti

Il lato della chiesa in piazza San Giorgio: tre edifici attaccati, un modello solo. Ricetta: `Modelli/melpignano_san_giorgio.py`.

La chiesa ha il portale del Cinquecento con San Giorgio e il drago; il resto della facciata è barocco (le fonti non sono d'accordo sulle date).
La torre con l'orologio è del 1901.

## Posizione
- Il punto del luogo sta 8 m dietro la facciata, sull'asse della porta; `heading` 59,8: la facciata guarda verso ovest-sud-ovest, sulla piazza.
- Il contorno esterno è quello di OpenStreetMap e combacia con le ortofoto. **Le divisioni interne di OpenStreetMap no**: la torre comincia 2,7 m più a
  sinistra e la cappella è larga 9,6 m. Lo dicono d'accordo le foto da terra, tre ortofoto (2016, 2019, 2023) e la Carta Tecnica.
- Nelle misure z=0 è la soglia della porta; la piazza sta 0,52 m più in basso, ai piedi dei due gradini (`terra` in `misure.json`).
- **Strada corretta** in `towns/melpignano.json`: il contorno della piazza era una via chiusa che passava lungo la facciata e sotto i portici. È rimasto
  solo il tratto sul lato opposto. Se si reimporta il paese da OpenStreetMap va tolto di nuovo (via "Piazza San Giorgio" chiusa: via i vertici da
  -6.0,-8.8 a -9.5,29.3).

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | File su Wikimedia Commons | Autore e licenza |
|---|---|---|
| fronte | `Chiesa di San Giorgio Melpignano` | Lupiae, CC BY-SA 3.0 |
| destra | `Melpignano - panoramio` | Michael Paraskevas, CC BY-SA 3.0 |
| portici | `Particolare della Chiesa di San Giorgio dai portici Melpignano` | Lupiae, CC BY-SA 3.0 |
| piazza | `Piazza san Giorgio di Melpignano` | Lupiae, CC BY-SA 3.0 |
| lontana | `Chiesa Madre Melpignano` | Colar, CC BY-SA 3.0 |
| dettagli | `Melpignano - Chiesa di San Giorgio Martire - 2023-09-19`, 19-15-07 001 e 19-15-53 001 | Paulacastelli, CC BY-SA 4.0 |
| dettagli | `San Giorgio (28774)` | Đuro Jiří, CC BY-SA 3.0 |
| dettagli | `San Giorgio, portale (Melpignano)`, `Piazza San Giorgio (Melpignano)` | Tatjana Todorovic, CC BY 2.0 |

Ortofoto della Regione Puglia - SIT Puglia; pianta © OpenStreetMap contributors (ODbL).
Le cinque foto sono risolte insieme; la scala viene dalla larghezza di tutto il fronte sulla mappa (29,1 m). Scarto mediano 0,9-1,6 pixel.

## Misurato
- Chiesa: facciata, cornicione, attico curvo con pinnacoli, statue e nicchia, finestrone e finestre mistilinee, portale, lapide, lampade.
- Torre: i tre ordini, l'orologio, il castello di ferro con le due campane (posizione e altezza da due foto).
- Cappella: portale barocco, finestre traforate, porticina.
- Fianco sinistro intonacato con i finestroni, transetto con la vetrata, sagrato coi due gradini, rampa, ringhiera, lampioni.

## Stimato, da correggere se arrivano foto
- **Campanile dietro il coro**: dalla piazza non si vede e non se ne trovano foto. Pianta e altezza (19 m) da ortofoto e Carta Tecnica; aperture e cornici
  sono semplici e di fantasia.
- **Coro, sacrestia, fianco destro e cortiletto**: volumi dalla pianta e dalla Carta Tecnica, muri lisci.

## Semplificato
- La lapide ai caduti ha righe di segni, senza nomi leggibili.
- Le statue sono figure generiche nelle stesse pose, non ritratti di quelle vere.
- Mancano i portici della piazza, i paletti con le catene, l'antenna e le scatole elettriche sulla torre.
- Le porte sono chiuse: l'interno non c'è.
