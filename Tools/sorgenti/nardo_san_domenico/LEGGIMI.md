# Chiesa di San Domenico (Nardò): fonti

Modello tutto di geometria (`nardo_san_domenico()` in `Modelli/citta_salento.py`), senza foto incollate: 106.363 triangoli
da vicino, 24.999 da lontano, 884 per le collisioni.

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL) per fianco, transetto e coro; ortofoto della Regione Puglia 2019 e
  2023 (SIT Puglia) per asse e larghezza della facciata; DBT Puglia per l'altezza del colmo (16,6 m).
- **Storia**: Wikipedia, "Chiesa di San Domenico (Nardò)" (facciata in due fasi, rifatta dopo il terremoto del 1743 tranne
  facciata e muro sinistro).
- **Alzati**, foto di Wikimedia Commons (categoria "San Domenico (Nardò)") usate solo come riferimento, mai come texture:
  - "Nardò - Chiesa di San Domenico - 2023-09-29 15-34-48 001.jpg", di Giacomo Resta, CC BY-SA 4.0 (di fronte);
  - "Nardò - Chiesa di San Domenico - 2023.jpg", di Pietro1873, CC BY-SA 4.0 (di fronte, da lontano);
  - "Chiesa di San Domenico di Nardò.jpg" e "Chiesa di San Domenico Nardò.jpg", di Lupiae, CC BY-SA 3.0 (lato sinistro, fianco);
  - "San Domenico - panoramio.jpg", di Luca Margheriti, CC BY-SA 3.0 (angolo sinistro);
  - "... 2023-09-16 22-25-58 001.jpg", di Luigi.cl, CC BY-SA 4.0 (campanile);
  - "... 2023-09-17 10-43-03 001.jpeg", di Primerio, e "... 14-54-44 001.jpg", di Rubina2019, CC BY-SA 4.0 (transetto);
  - Touring Club Italiano, 1930, s06132, CC BY-SA 4.0 (facciata).

## Come sono state prese le misure

Le foto sono tutte dal basso: misurarle così com'erano avrebbe dato una facciata storta. Si è ricostruita la fotocamera della
foto di fronte (posizione, inclinazione, focale) dalla simmetria della facciata e dai tondi, e si è letto il prospetto
raddrizzato. Con una foto sola "più alto" e "più sporgente" si confondono: le sporgenze di cornicione e portale vengono da tre
foto di punti diversi risolte insieme (scarto medio 3,5-5 pixel su foto larghe 960). Poi il modello è stato visto dalle
stesse tre fotocamere e messo accanto alle foto.
Punti segnati, misure e fotocamere sono in `misure.json` (si rifà con `Tools/fotocamera_foto.py`).

La facciata nel codice è in "unità di foto": 1 unità = 1,25 m (±5%), dall'ortofoto, da una persona e da un'auto.
**La sagoma OSM della facciata è sbagliata**: 13,7 m contro 17,2 m, e l'asse vero è 2,3 m più verso la Fontana del Toro.

## Stimati o plausibili

- Altezze: ±5% in facciata (in tutto circa 21 m); testata del transetto (circa 20 m) dalla Fontana del Toro alta 7,2 m.
- Campanile: forma dalla foto, altezza (27,6 m) stimata.
- Fianco destro, testata destra e coro, chiusi nei cortili: semplici, non visti nelle foto.
- Sculture: pose e numero dalle foto, ma sono figure di tipo, non copie. Lo stesso vale per il disegno del fregio (texture
  generata) e per gli stemmi. Sul cartiglio c'è "S·M", come sembra dalle foto.

Il prefab è scritto da `Tools/scrivi_prefab.py` (senza Unity): il modello non è ancora stato visto in gioco.
