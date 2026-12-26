# Castelforte, fra Taviano e Racale — fonti

Castello di fantasia costruito fra gli anni Quaranta e Sessanta (PhMuseum) sulla collina di Castelforte, oggi abbandonato e di proprietà privata. Ricetta: `Modelli/taviano_castelforte.py`.

## Posizione
- Punto (39.980485, 18.057742): OpenStreetMap, ortofoto 2006-2023, Carta Tecnica e DBT della Regione Puglia (SIT Puglia, CC BY 4.0). Non è in un paese.
- `offset` (-4, -4) serve solo a far cadere bene la griglia del terreno: in `controlla_aerea.py` il contorno blu risulta spostato di quei 4 metri.
- Il pendio è quello vero (`spianata.vero`): `quote.json` viene dai punti quotati e dai piedi dei muri di DBT e Carta Tecnica. Scarto medio 0,6 m, al massimo 1,2 m (in basso, verso la valle).
- La strada `st_castelforte` è la Strada Antica di Castelforte.

## Misure nella ricetta
s = lungo l'ala da sud-est (0) a nord-ovest, t = dal giardino (0) alla valle, z = quota sul mare. Lo zero del modello è `Q0`: va riscritto se cambia il terreno
(`python3 Tools/terreno_modello.py taviano_castelforte --largo 4`, poi si rilancia la ricetta).

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Che cos'è | Licenza |
|---|---|---|
| commons | da ovest, 10/05/2020, Skafah, Wikimedia Commons | CC BY-SA 4.0: si può mostrare col nome dell'autore |
| ovest | dalla strada, 18/12/2022, da `komoot.com/highlight/5170152` | riservata: non ripubblicare |
| valle | dalla pianura, a nord-est, da `komoot.com/highlight/2957656` | riservata: non ripubblicare |
| giardino | dal giardino, a sud, da `komoot.com/highlight/2957656` | riservata: non ripubblicare |

Altri dettagli (pietra, logge) guardati in `phmuseum.com/projects/castelforte`: riservate, non ripubblicare.

## Misurato
- Pianta, altezze e quasi tutte le aperture di torre, blocco della loggia, corpo di mezzo e ala: quattro foto risolte insieme con la pianta del DBT, scarto di pochi pixel.
- Quote dei tetti: Carta Tecnica (96,1 e 99,4 m).

## Stimato
- Fianco sud-est del blocco della loggia, terrazze viste solo dall'alto, muri del giardino basso, dove gli alberi coprono: posto dall'ortofoto, altezza a occhio.
- Stanze: nelle finestre passanti c'è solo un fondo scuro. Non si entra.
- La porta fra il corpo di mezzo e la terrazza della loggia: nella foto dal giardino il cielo si vede attraverso le ultime due monofore, quindi un'apertura c'è.
- Sesto dei vani del padiglioncino; massi e cespugli sono messi a mano dove la foto aerea mostra roccia e verde.
- Le scritte sui muri ci sono solo nella realtà.
