# Torre Lapillo (Porto Cesareo): fonti

Torre costiera quadrata del 1568, detta anche Torre di San Tommaso, su una punta di scogli bassi. Ricetta: `Modelli/torrelapillo_torre.py`; pezzi comuni con Torre Chianca in `Modelli/torri_cesareo.py`.

## Posizione
- Il punto del luogo è il centro della torre; `heading` 186.2: la facciata con lo scalone guarda a nord. Pianta da OpenStreetMap e dalle ortofoto 2016, 2019 e 2023 (Regione Puglia - SIT Puglia). Nelle foto aeree il tetto è spostato rispetto al piede perché la foto pende: vale il piede.
- La punta su cui sta è la riva vera a misura reale: `Tools/punte.py` e `Tools/sorgenti/punte.json`. Ci si arriva dalla stradina `st_torre_lapillo`.
- Il luogo ha `terrenoVero`; il terreno sotto il modello è in `terreno.json` (`python3 Tools/terreno_modello.py torrelapillo_torre --largo 6 --controlla`).

## Foto e rilievi (solo guardati e misurati: non sono nel progetto né sul modello)
- [Tesi di Loris Palese, Politecnico di Torino](https://webthesis.biblio.polito.it/11751/1/tesi.pdf), pagg. 65-69: foto di Mino Pellico, disegni da I. Piccione.
- [Tesi di Alessia Giannone, Politecnico di Torino](https://webthesis.biblio.polito.it/secure/10112/1/tesi.pdf), pagg. 94-95.

## Misurato
- Le macchine delle due foto da nord-ovest sono trovate insieme alla torre (`misure.json`): scarti medi 1,8 pixel su 827 e 0,6 su 410. Base 15,8 m, alta 16,6 m, scalone lungo 18,9 m su tre archi.
- Facciata nord e lato ovest: scarpa, cordone, porte, finestre, beccatelli, caditoie e merli. Piazzale, muretto, prati, panchine e vasi dalle ortofoto e dalle stesse foto.

## Stimato, da correggere se arrivano altre foto
- **Lati sud ed est**: nessuna foto da vicino. Feritoie e finestre vengono dai rilievi, le loro quote sono a occhio; i merli dalle ortofoto.
- **Casotto sul terrazzo**: posto e pianta dalle ortofoto, altezza a occhio.

## Semplificato o cambiato apposta
- Le porte sono chiuse e l'interno non c'è. Si sale lo scalone fino alla porta e si passa sotto i tre archi.
- Non fatti: il canaletto accanto alla torre, il bunker tondo a ovest del piazzale, gli striscioni.
