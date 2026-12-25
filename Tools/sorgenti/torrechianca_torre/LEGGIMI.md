# Torre Chianca (Porto Cesareo): fonti

Torre costiera quadrata del Cinquecento, detta anche Torre di Santo Stefano, sulla punta bassa di Scala di Furno. Ricetta: `Modelli/torrechianca_torre.py`; pezzi comuni con Torre Lapillo in `Modelli/torri_cesareo.py`.

## Posizione
- Il punto del luogo è il centro della torre; `heading` 72.1: la facciata con la porta guarda circa a ovest. Pianta da OpenStreetMap e dalle ortofoto 2016, 2019 e 2023 (Regione Puglia - SIT Puglia).
- La punta su cui sta è la riva vera a misura reale: `Tools/punte.py` e `Tools/sorgenti/punte.json`. Ci si arriva dalla stradina `st_torre_chianca`.
- Il luogo ha `terrenoVero`; il terreno sotto il modello è in `terreno.json` (`python3 Tools/terreno_modello.py torrechianca_torre --largo 6 --controlla`).

## Foto (solo guardate e misurate: non sono nel progetto né sul modello)
- [Tesi di Loris Palese, Politecnico di Torino](https://webthesis.biblio.polito.it/11751/1/tesi.pdf), pagg. 65-69: foto di Mino Pellico.
- [Tesi di Alessia Giannone, Politecnico di Torino](https://webthesis.biblio.polito.it/secure/10112/1/tesi.pdf), pagg. 94-95.

## Misurato
- Le macchine delle due foto sono trovate insieme alla torre (`misure.json`): scarti medi 1-2 pixel. Base 16,1 m, alta 17,5 m.
- Lati ovest e nord: scarpa, cordone, porta, finestre, beccatelli, caditoie e parapetto coi cordoni. Staccionata, panchine e pannello da foto e ortofoto.

## Stimato, da correggere se arrivano altre foto
- **Lati sud ed est**: mai visti in foto. Le caditoie si contano nelle ortofoto, i muri sono lisci perché non si sa se ci sono finestre.
- **Terrazzo**: quota a occhio (16,45 m); il riparo della scaletta è al posto giusto, l'altezza è a occhio. Anche la profondità di pannello e panchine.

## Semplificato o cambiato apposta
- La porta è chiusa e l'interno non c'è.
- Il prato attorno è piatto; nel vero scende di circa mezzo metro verso la staccionata.
- Non fatti: il canale a est della torre e un lampione accanto alla porta che si vede solo nella foto più vecchia.
