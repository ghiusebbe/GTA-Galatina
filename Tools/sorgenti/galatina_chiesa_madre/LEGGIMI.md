# Chiesa Madre dei Santi Pietro e Paolo (Galatina): fonti

Modello tutto di geometria (`Modelli/galatina_chiesa_madre.py`), senza foto incollate: 147.172 triangoli da vicino, 24.997 da
lontano, 5.644 per le collisioni (nicchie, porte e gradini compresi).

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL); ortofoto della Regione Puglia (SIT Puglia) per navata, transetto e coro.
  La facciata è larga 29,1 m, uguale su OSM e sull'ortofoto: è la misura che dà la scala a tutto.
- **Alzati**, foto di Wikimedia Commons usate solo come riferimento, mai come texture:
  - "Chiesa Madre of Galatina.jpg", di Alexander van Loon, CC BY-SA 2.0 (`fronte`);
  - "Gallatina - Cathedral - panoramio.jpg", di Michael Paraskevas, CC BY-SA 3.0 (`fronte2`);
  - "Galatina - Chiesa parrocchiale dei Ss. Pietro e Paolo - 0 Facciata.jpg", di FabriGarri, CC BY-SA 3.0 (`destra`);
  - "Centro Storico, 73013 Galatina LE, Italy - panoramio - Luca Margheriti" (9) e (8), CC BY-SA 3.0 (`scorcio` e `angolo`);
  - "Chiesa matrice galatina.JPG", di M4tt3o, CC BY-SA 3.0; "La prima pietra.jpg", di Rp architecture, CC BY-SA 4.0; foto del
    2023 di Paulacastelli e Eletto Luigi, CC BY-SA 4.0; "Galatina - Santi Pietro e Paolo.jpg" (autore non letto): dettagli.

## Come sono state prese le misure

Trenta punti segnati su cinque foto risolte insieme con `Tools/fotocamera_foto.py`: scarto medio 1,5-3,5 pixel su foto larghe
960. `destra` e `scorcio` sono foto tagliate da un lato (`"ritagliata": true`): senza dirlo, la fotocamera usciva nel posto
sbagliato. La soglia delle porte (z = 0 in `misure.json`) sta 0,95 m sopra la piazza (`"terra"`). Poi il modello è stato visto dalle stesse
fotocamere: così si è corretto il timpano (45 cm più alto della prima lettura) e i dadi delle pigne (65 cm più bassi).

## Iscrizioni

In basso, come sulla chiesa: PRINCIPI APOSTOLORVM; ORDO SACER ET CIVES GALATINAE VRBIS REAEDIFICAVERE; AÑO DÑI MDCXXXIII.
In alto: INCHOATVM OLIM OPVS TANDEM PIETATE CIVIVM PERFECTVM A·D·1770 D·ANGELO VERNALEONE SYN (sulla chiesa è "SYNDICO", qui
abbreviato per farlo stare sulla lesena).

## Stimati o plausibili

- Navata, transetto e coro: pianta giusta, altezze e tetti stimati dall'ortofoto. Il lato sinistro è attaccato a un palazzo: liscio.
- Fianco destro: altezza e ovali dalle foto, il numero degli ovali è stimato (le foto ne mostrano l'inizio).
- Sculture: pose e numero dalle foto, ma sono figure di tipo, non copie. Lo stesso vale per il disegno dei fregi e degli stemmi.

Il prefab è quello di prima, collegato allo stesso FBX: il modello nuovo non è ancora stato visto in gioco.
