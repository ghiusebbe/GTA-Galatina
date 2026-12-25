# Villa Sorelle Maruccia a Santa Maria di Leuca: fonti

Villa del 1878 in via Tommaso Fuortes, dell'ing. Giuseppe Ruggieri; sulla carta si chiama anche Villa Scipione Sangiovanni. Torretta rossa a riquadri crema al centro, ai lati due portici ad arco con le terrazze sopra, tutto il piano terra a fasce rosse e crema. Un restauro recente ha rimesso i colori di prima. Ricetta: `Modelli/leuca_maruccia.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 332. Pianta dalla carta della Regione (sagoma 460 di `leuca.json`) e dalle ortofoto 2016, 2019 e 2023 (Regione Puglia - SIT Puglia). Nelle foto aeree il tetto sembra spostato di circa un metro perché pende: vale la sagoma della carta. Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_maruccia --controlla`.
- La `clearArea` toglie anche il muro di cinta che OpenStreetMap disegna senza cancello su via Fuortes: al suo posto c'è quello del modello.

## Foto (solo guardate e misurate: diritti del sito, non sono nel progetto né sul modello)
[leucaweb.it, scheda "Villa Sorelle Maruccia"](https://www.leucaweb.it/it/leuca-guida-turistica/vie-interne-ville-storiche/villa-sorelle-maruccia/80581/): una di fronte dal vialetto, una da vicino dell'ala sinistra, una del 1891 da lontano, con la strada e il muro di allora. Da lì vengono anche data, progettista e restauro.

## Misurato
- Le macchine delle tre foto sono trovate insieme, con le stesse misure (`misure.json`): villa e foto combaciano entro uno o due pixel (3-5 cm). La larghezza (13,5 m) e la profondità vengono dalla carta e dalle ortofoto; la torretta è alta 11,7 m dal piazzale al colmo.
- Tutta la facciata: fasce del bugnato e raggiera degli archi, chiavi azzurre, porta al centro con la grata a rombi e la ringhierina, cornici, parapetti, riquadri, finestre e frontoni a schiena d'asino, quello della torretta con l'apertura a lente. Terrazze con le tende e le lanterne; a sinistra un'anta della persiana è aperta.
- Davanti: gradinata, aiuole alte col muretto, vasi, lampioncini, coppa di pietra, le due palme. Vialetti e slarghi dalle ortofoto.

## Stimato, da correggere se arrivano altre foto
- **Fianchi e retro**: nessuna foto. Le fasce girano attorno come davanti (nelle foto aeree i colori sono quelli); finestre e porta di dietro sono messe a occhio.
- **Muro e cancello su via Fuortes**: la scheda dice che sono stati rifatti, ma non c'è una foto. Il disegno (pilastri bugnati, muretto, ringhiera) è quello del 1891; la linea è quella della carta.
- **Gradini dei portici**: oggi sono coperti dal verde, vengono dalla foto del 1891.

## Semplificato o cambiato apposta
- Il cancello è aperto, così si può entrare. Le porte sono chiuse e l'interno non c'è; sulle terrazze non si sale.
- Il giardino è meno fitto del vero: dalle foto aeree i pini coprono quasi tutto e la villa non si vedrebbe.
