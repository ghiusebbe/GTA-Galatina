# Torre Inserraglio, o Critò (Nardò): fonti

Torre costiera del Cinquecento sulla costa piatta fra Sant'Isidoro e Porto Selvaggio, bassa e intonacata, con una casa a due piani aggiunta verso terra.
Ricetta: `Modelli/torreinserraglio_torre.py`, con l'intonaco scrostato di `Modelli/intonaco.py`.

## Posizione
- Il punto del luogo è il centro della pianta; `heading` 252,4: la facciata (quella della casa) guarda a est-nord-est, verso terra.
- Quota 1,9 m sul mare, come nel vero (DBT). Ci si arriva dalla stradina sterrata `st_torre_inserraglio`.
- Il terreno sotto il modello è in `terreno.json` (`python3 Tools/terreno_modello.py torreinserraglio_torre --largo 6 --controlla`).

## Fonti (solo guardate e misurate: nessuna immagine è nel progetto o sul modello)
- [Tesi di Loris Palese, Politecnico di Torino](https://webthesis.biblio.polito.it/11751/1/tesi.pdf), pagg. 58-59: una foto da sud-est e i prospetti della
  facciata e del fianco di nord, in scala (I. Piccione).
- Ortofoto 2016, 2019 e 2023 e quote del DBT: Regione Puglia - SIT Puglia. Pianta: © OpenStreetMap contributors (ODbL).

## Misurato
- Una foto risolta (`misure.json`), scarto mediano 1 pixel su 1400: fianco di sud, facciata, altezze, finestre, cartello del parco.
- Fianco di nord e facciata: dai due prospetti, compresa l'unica caditoia (margine 15 cm).
- Lato verso il mare, casotto sul tetto, stradina e tamerici: dalle ortofoto; la pianta combacia nel 2016 e nel 2019.

## Stimato, da correggere se arrivano foto
- **Lato verso il mare**: nessuna foto; fatto liscio, senza finestre.
- **Portone a terra**: nei disegni è un vano rotto; qui ha due ante di lamiera chiuse.
- **Macchie dell'intonaco** sui lati di nord e del mare: disposte come sul lato di sud.
- **Tetto**: visto solo dall'alto.

## Semplificato
- Il cartello ha una figura inventata e righe che non si leggono. Dentro non si entra.
