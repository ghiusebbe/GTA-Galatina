# Chiesa di Sant'Antonio da Padova (Nardò): fonti

La chiesa dei frati Minori in Piazza Sant'Antonio, nata nel 1497 dalla sinagoga che il duca Belisario Acquaviva fece diventare chiesa (altri scrivono 1499), rinnovata fra il 1599 e il 1680, con la facciata rifatta nel 1710.
Facciata a due ordini di lesene, portale a colonnine con la scritta "VNA EX SEPTEM ECCLESIIS", fastigio a volute con due obelischi, muro a volute col vaso sul lato di Via San Giovanni. Ricetta: `Modelli/nardo_santantonio.py`.

Date: scheda `w0001727` della Columbia University (`mcid.mcah.columbia.edu`); la storia della sinagoga viene dal catalogo dei beni culturali, letto solo nel riassunto di una ricerca: **da ricontrollare**.

## Posizione
- Il punto del luogo sta sull'asse della chiesa, 5 m dietro la facciata; `heading` 27,9 (la facciata guarda a sud-ovest, verso la piazza).
- Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL) e dal DBT, corretta sulle ortofoto di tre anni. Carta e ortofoto: Regione Puglia - SIT Puglia.
- Le case della mappa prese sotto il modello sono divise da `Tools/stacca_case.py nardo_santantonio`: rilancialo dopo `altezze_ctr.py nardo`. Via San Giovanni è spostata di 70 cm da `Tools/correggi_vie.py nardo`.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, raccolta "Art and Architecture of Puglia", foto di Gabriel Rodriguez, gennaio 2020 (con il sostegno della Getty Foundation). Schede: `mcid.mcah.columbia.edu/record/1920_puglia2020_chiesadisantantoniodipadova_img_001` ... `_003`.

| Nome in `misure.json` | File | Scheda | Che cosa si vede |
|---|---|---|---|
| fronte | `v1.jpg` | `_001` | facciata di fronte |
| tre | `v2.jpg` | `_002` | facciata da destra, muro a volute |
| lontano, lontano2 | `v3.jpg` | `_003` | chiesa intera, fianco sul vicolo, convento |

I file sono le stesse foto ridotte (1920 pixel di larghezza le prime due, 2880 la terza).

## Misurato
- Tutta la facciata: i due ordini, le cornici che risaltano su ogni lesena, i riquadri, il portale, il tondo, il finestrone, il fastigio, gli obelischi. Foto e modello raddrizzati sulla stessa griglia combaciano di solito entro 10 cm; la croce arriva a 17,8 m.
- Muro a volute col vaso, finestrella con la grata, altezza della gronda (12,1 m) e del muro del vicolo (6,5 m), prima campata del convento (10,6 m), transenne, lampioni.
- Lunghezza e larghezza della navata, corridoi del convento, coro e campanile a vela in pianta: dalle ortofoto.

## Stimato, da correggere se arrivano foto
- **Retro e coro**: altezza (10 m) e finestre. Nessuna foto li mostra da terra.
- **Campanile a vela**: si vede solo dall'alto; altezza, tre archi e campane sono a occhio.
- **Fianco sul vicolo**: finestrelle, porta e pluviali si vedono molto di scorcio, la loro distanza dalla facciata ha un margine di circa un metro.
- **Rilievi piccoli** (stipiti antichi, cartiglio, foglie dei capitelli): forme semplificate.

## Adattato al gioco
- La porta è chiusa: nelle foto un'anta è aperta, ma l'interno non c'è.
- Il grande leccio della piazza (circa 9 m a sinistra dell'asse e 7 m davanti) non c'è: coprirebbe la facciata. L'aiuola grande accanto c'è già nella mappa del paese.
- Del convento c'è solo la prima campata; il resto è la casa della mappa.
- Mancano il pannello dei lavori appoggiato alla facciata e i paletti marroni nella piazza.
- Il cartello turistico ha un disegno generico.
