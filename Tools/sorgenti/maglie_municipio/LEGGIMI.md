# Municipio di Maglie, Piazza Aldo Moro: fonti

Ricetta: `Modelli/maglie_municipio.py`. Tutto modellato, texture dipinte dallo script, nessuna immagine nel modello.

## Che cos'è
Il palazzo del Comune sul lato est della piazza: portico a cinque archi col bugnato, sei draghi di ferro che reggono i globi della luce, un balcone lungo quanto la
facciata, il piano nobile con le lesene ioniche e lo stemma, l'attico macchiato di nero e, in cima, l'orologio fra il Tempo con le ali e un putto, con le due campane una sull'altra.

## Posto
Pianta da OpenStreetMap, controllata su tre ortofoto e sulla Carta Tecnica: il contorno del modello combacia coi muri nella foto aerea. Il punto del luogo sta 8 m dietro la facciata;
`heading` 82 (la facciata guarda a ovest). Quota della piazza 80,45 m, tenuta in piano per 14 m col campo `spianata`.
La casa bassa attaccata a sud era alta 15,3 m nei dati: nella foto di fronte arriva a circa 9,5 (`Tools/sorgenti/altezze_foto.json`).

## Foto (solo per misurare: nessuna è nel progetto)
Tutte da Wikimedia Commons, categoria "Piazza Aldo Moro (Maglie)".

| Nome in `misure.json` | File | Autore, data | Licenza |
|---|---|---|---|
| `fronte` | Piazza Aldo Moro, Maglie.jpg | Uhooep, 3/9/2024 | CC0 |
| `sinistra` | Piazza Aldo Moro Maglie.jpg | Lupiae, 28/1/2010 | CC BY-SA 3.0 |
| `destra` | Centro Storico, 73024 Maglie LE, Italy - panoramio.jpg | Luca Margheriti | CC BY-SA 3.0 |

Pianta, altezze e tetti: ortofoto e Carta Tecnica della Regione Puglia (SIT Puglia, dati pubblici).

## Misurato
Tre fotocamere risolte insieme, scarto medio 3-4,5 pixel: archi, piloni, balcone, finestre, lesene, cornicione, attico, orologio, campane e draghi.

## Stimato
- **Fianchi e retro**: forma e altezza dei corpi dalle ortofoto e dalla Carta Tecnica; le finestre del retro sono messe a passo regolare.
- **Dentro il portico**: porte e lapide si vedono in ombra nella foto di fronte; la lapide ha solo righe che non si leggono.
- **Orologio**: segna un'ora fissa e non porta la firma di chi l'ha fatto.

## Semplificato
- I portoni sono chiusi: sotto il portico si cammina, nel palazzo non si entra.
- Le statue dell'orologio sono figure generiche nella stessa posa di quelle vere.
