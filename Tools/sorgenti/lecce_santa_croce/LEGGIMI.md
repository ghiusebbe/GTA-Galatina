# Basilica di Santa Croce (Lecce): fonti

Modello tutto di geometria (`lecce_santa_croce()` e `_sc_facciata()` in `Modelli/citta_salento.py`), senza foto incollate: 178.266
triangoli da vicino, 25.000 da lontano, 2.672 per le collisioni. A dicembre 2026 la facciata è stata rifatta tenendo il corpo del
modello di prima: pianta OpenStreetMap (© contributori OSM, ODbL), navata, transetto e cupola.

Foto di Wikimedia Commons usate solo come riferimento, mai come texture:

| Nome in `misure.json` | File su Commons | Autore | Licenza |
|---|---|---|---|
| fronte (`facciata.jpg`, qui, 960 px) | `Basilica di Santa Croce a Lecce - FG01 - Cropped.jpg` | Fabrizio Garrisi, 2021 | la pagina indica CC BY 4.0 e CC BY-SA 4.0: vale la più stretta, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| dritta | `Lecce - Santa Croce - 16.jpg` | Benjamin Smith, 2025 | CC BY-SA 4.0 |
| scorcio | `Lecce Santa Croce.jpg` | MatthiasKabel, 2006 | CC BY-SA 3.0 / CC BY 2.5 |
| alta | `Lecce S. Croce 1.jpg` | Bultro, 2021 | CC BY-SA 4.0 |
| (primi piani di rosone e portale) | `Lecce - Santa Croce - 02.jpg`, `Lecce - Santa Croce - 13.jpg` | Benjamin Smith, 2025 | CC BY-SA 4.0 |

## Come sono state prese le misure

Quattro fotocamere ricostruite con `Tools/fotocamera_foto.py` (punti e misure in `misure.json`; scarto medio 3-4 pixel su foto
larghe 960). La foto "dritta" su Commons è già raddrizzata ma schiacciata in altezza: prima di usarla va allungata (altezza divisa
per 0,90, da 960 a 1067 pixel), e così il rosone torna tondo; il file nella cartella di lavoro si chiama `c037_alta.jpg`.

La facciata nel codice è in "unità di foto": 1 unità = 1,045 m (±5%), dalla larghezza OSM della fronte. z = 0 è il piano in cima
alla gradinata, alto 0,75 m. Rispetto al modello di prima l'ordine basso è più basso di circa l'8%, il cornicione alto scende
di circa 70 cm e le colonne sono più snelle.

## Stimati o plausibili

- Altezze del fastigio: ±0,3 m (si vede solo dal basso, e altezza e sporgenza si confondono).
- Retro, fianchi, transetto e cupola: quelli del modello di prima, non ricontrollati sulle foto.
- Sculture: numero, posto e posa dalle foto, ma sono figure di tipo, non copie. Lo stesso vale per i girali e per lo stemma sul
  portone, che di proposito non riproduce quello vero.

`Tools/modelli/lecce_santa_croce_texture.py --prova griglia.png` disegna la griglia in metri su `facciata.jpg`: serve solo a
un'occhiata veloce. Il modello non è ancora stato visto in gioco.
