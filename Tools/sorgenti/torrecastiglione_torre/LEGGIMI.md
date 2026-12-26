# Ruderi di Torre Castiglione (Porto Cesareo): fonti

Torre costiera quadrata del Cinquecento, crollata: resta un cumulo di pietre coi mozziconi dei muri. Ricetta: `Modelli/torrecastiglione_torre.py`.
Come e quando sia crollata non è scritto nelle fonti qui sotto: nel gioco e nei documenti non lo si dice.

## Posizione
- Il punto del luogo è vicino al centro dei ruderi; `heading` 0. Pianta dalle ortofoto 2016 e 2019, quote dal DBT (Regione Puglia - SIT Puglia).
- La punta su cui sta è la riva vera a misura reale: `Tools/punte.py` e `Tools/sorgenti/punte.json`. Ci si arriva dalla stradina `st_torre_castiglione`.
- Il luogo ha `terrenoVero`; il terreno sotto il modello è in `terreno.json` (`python3 Tools/terreno_modello.py torrecastiglione_torre --largo 6 --controlla`).

## Foto (solo guardata: non è nel progetto né sul modello)
[Tesi di Loris Palese, Politecnico di Torino](https://webthesis.biblio.polito.it/11751/1/tesi.pdf), pag. 69: una sola, da nord, controluce, di Mino Pellico (25/02/2019). La tesi dice anche che della torre si riconoscono solo la pianta quadrata e i muri spessi circa 2,5 m.

## Misurato
- Dalle ortofoto (margine circa mezzo metro): i cinque mozziconi, la conca di terra, il bordo del pietrame, il sentierino da nord, quello più debole da sud-ovest, le file di massi e i cespugli.
- Dal DBT: la cima sta circa 4-4,6 m sopra il prato attorno.

## Stimato, da correggere se arrivano altre foto
- **Facce dei muri**: solo quelle a nord si vedono in foto, e in ombra. Conci, buche e crolli sulle altre sono a occhio, e così la quota della conca (2,7 m).
- **Le pietre**: grandezza e quantità come nella foto, ma una per una sono messe a caso.

## Semplificato o cambiato apposta
- Il prato attorno è a quota 0; nel vero la punta sta a circa 3 m sul mare.
- Ai due sentieri si sale a piedi fino alla conca; le pietre piccole non fanno inciampare, i massi grossi sì.
