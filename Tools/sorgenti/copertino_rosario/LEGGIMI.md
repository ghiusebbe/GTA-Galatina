# Chiesa della Beata Vergine del Rosario a Copertino: fonti

Su Via Magistrato Cosimo Mariano. Ricetta: `Modelli/copertino_rosario.py`; pezzi comuni in `Modelli/facciata.py`.

## Posizione
- In OpenStreetMap la sagoma prende navata, transetto e coro (10,6 m davanti): la facciata vera è larga 21 m, più il campanile a sinistra. Foto aeree (Regione Puglia - SIT Puglia) del 2016 e del 2019 e Carta Tecnica
  dicono anche che la facciata è girata di 2,75° rispetto al corpo della chiesa: il modello la fa così (`carta()` nella ricetta). Il punto del luogo sta 5 m dietro la facciata, che guarda a sud-est: `heading` 334,7.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py copertino_rosario --controlla`.
- La `clearArea` toglie la chiesa di OpenStreetMap, il campanile e le navate basse del DBT. Il vecchio convento a sinistra resta una casa del gioco: il suo centro cade a 70 cm dalla `clearArea`, che non va allargata da quella parte.

## Foto (solo guardata e misurata, non è nel progetto né sul modello)
- [Diocesi di Nardò-Gallipoli, "Rosario, Copertino"](https://diocesinardogallipoli.it/wp-content/uploads/2024/01/rosario_copertino.jpg): di tre quarti da sinistra, col campanile e il calvario (`v1`).

## Misurato
- Una foto sola, di tre quarti (`misure.json`): la macchina è stata ricostruita insieme alle misure, scarto 0,94 pixel. La scala viene dalla larghezza della facciata sulla foto aerea
  e dalla quota del campanile sulla Carta Tecnica (21,5 m dal piede; sulla foto la punta del parapetto viene 21,7). Errore stimato: 5 cm su facciata e campanile, 10-15 cm su ornamenti e calvario.
- Facciata: due ordini di lesene e mattoni, cornicioni coi dentelli, capitelli a volute, rosoni, portale coi mezzi frontoni curvi e la statuetta, finestrone a grata con l'arco di foglie, volute, mezzi frontoni sulle ali, frontone rosa,
  dadi coi pinnacoli, croce di ferro traforata alta 3,2 m.
- Campanile: tre ordini, finestre a grata, orologio sul lato sinistro, cella con balaustrini e due campane, parapetto a croci traforate.
- Calvario di marmo contro il fianco sinistro del campanile: base, croce, figure, gradini e recinto di ferro.
- Pianta e altezze del resto da foto aerea e Carta Tecnica: navata 13,7 m, navate basse 8,1, tamburo 17,6, coro 14,9. Il colmo del transetto (15,3 m) si vede anche nella foto.

## Stimato, da correggere se arrivano altre foto
- **Fianco destro, retro, transetto, cupola e coro**: nessuna foto da terra. Finestre e contrafforti sono a senso, la forma viene dall'alto.
- **Lati destro e posteriore del campanile**: uguali agli altri due ma senza finestre a grata né orologio.
- **Statuetta sul portale**: nella foto è alta 30 pixel. È una Madonna col Bambino col braccio destro teso, il resto è a senso. Lo stesso vale per il disegno minuto di foglie, rosette e candelabre.
- **Visi del calvario**: in ombra nella foto.

## Semplificato o cambiato apposta
- La porta è chiusa; nella foto un battente è socchiuso.
- La targa di marmo sul campanile non si legge: è rimasta liscia.
- I visi del Crocifisso e della Madonna del calvario vengono da due passanti di Microsoft Rocketbox (licenza MIT), senza capelli.
- Non ci sono le bacheche accanto alla porta, i pali della luce, i fili e la bandiera.
- Da lontano ornamenti, grate e figure usano una copia più leggera.
