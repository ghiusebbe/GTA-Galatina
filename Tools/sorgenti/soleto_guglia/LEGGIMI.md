# Guglia di Raimondello (Soleto): fonti

Modello tutto di geometria (`soleto_guglia()` in `Modelli/citta_salento.py`), senza foto incollate: 159.903 triangoli da vicino,
24.992 da lontano, 128 per le collisioni. A dicembre 2026 è stato rifatto partendo dal modello di prima: restano la pianta, il posto,
la struttura a cinque piani e i materiali.

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL), way 676484480 (torre, `height=43`), accostata alla Chiesa di
  Maria Santissima Assunta (way 424640528). Lato di base 5,2 m (voce "Guglia di Raimondello" di Wikipedia in italiano).
- **Alzati**, foto di Wikimedia Commons usate solo come riferimento, mai come texture:

| Nome in `misure.json` | File della cartella di lavoro | File su Commons | Autore | Licenza |
|---|---|---|---|---|
| ovest | `12.jpg` | `Chiesa e guglia di Soleto.jpg` | Lupiae, 2010 | CC BY-SA 3.0 |
| strada | `4.jpg` | `Soleto - Guglia di Raimondello.JPG` | Freddyballo, 2008 | CC BY-SA 3.0 |
| spigolo | `7.jpg` | `Soleto Guglia di Raimondello.JPG` | Freddyballo, 2008 | CC BY-SA 3.0 |
| tetti | `11.jpg` | `Soleto - Chiesa di Maria Santissima Assunta - 2023-09-24 18-31-39 001.jpg` | Maerkat, 2023 | CC BY-SA 4.0 |
| alinari | `1.jpg` | `Gebrüder Alinari - Glockenturm in Soleto (Zeno Fotografie).jpg` | Fratelli Alinari | pubblico dominio |

Per il dettaglio della bifora anche `Soleto finestrone della torre xilografia di Mantellio.jpg` (pubblico dominio).

## Come sono state prese le misure

La torre è quadrata e uguale sui quattro lati, quindi ogni foto vale per tutte le facce. Dagli spigoli segnati sulle cinque foto
sono uscite insieme le fotocamere e le quote di tutte le cornici (scarto 1-2 pixel, circa 10 cm). La scala viene dal lato di base; l'altezza
totale che ne esce, 43,0 m, è la stessa di OpenStreetMap.

Il modello di prima, misurato su una foto sola, aveva la parte in carparo alta 19,4 m invece di 15,4 e la lanterna schiacciata.
Quote vere (cima delle cornici): 8,15 - 15,4 - 22,4 - 29,5; balaustra 30,6; basamento della lanterna 31,8; lanterna 36,1;
centro della sfera 39,7; asta 43,0.

## Stimati o plausibili

- Bestie, mascherine, fogliami e capitelli: posto e grandezza dalle foto, ma sono figure di tipo, non copie. Lo stemma al centro
  della balaustra è un rilievo generico.
- La faccia verso la chiesa (est) non si vede nelle foto: è uguale alle altre, col carparo fino a terra.
- La parte bassa rifatta in conci chiari segue la foto a ovest; a nord e a sud l'orlo è indicativo.
- La balaustra ha i trafori scuri, non bucati davvero. La torre è dritta (quella vera pende un poco verso sud).
- La chiesa accanto non è nel modello: la disegna il gioco da OpenStreetMap.

Il modello non è ancora stato visto in gioco.
