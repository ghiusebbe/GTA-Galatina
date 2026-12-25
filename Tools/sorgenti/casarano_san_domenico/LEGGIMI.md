# Chiesa di San Domenico a Casarano: fonti

Sulla piazza omonima, all'angolo di Via Cavour. Ricetta: `Modelli/casarano_san_domenico.py`; i pezzi comuni alle chiese con una foto sola stanno in `Modelli/facciata.py`.

## Posizione
- In OpenStreetMap è un edificio con la sua pianta (navata, transetto, coro e sagrestia). Il punto del luogo sta 5 m dietro la facciata, che guarda a nord-ovest: `heading` 152,8. Controllata sulla foto aerea (Regione Puglia - SIT Puglia): il contorno sta sul tetto.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py casarano_san_domenico --controlla`.
- `clearArea` ha una tacca dietro il transetto, a destra: lì cade il centro del palazzo accanto, che gira attorno alla chiesa senza toccarla. Senza la tacca il gioco toglierebbe il palazzo.

## Foto (solo guardata e misurata, non è nel progetto né sul modello)
- [Diocesi di Nardò-Gallipoli, "San Domenico, Casarano"](https://diocesinardogallipoli.it/wp-content/uploads/2024/01/sandomenico_casarano.jpg): la facciata di fronte, con la luminaria della festa davanti (`v1`).

## Misurato
- La foto è diritta e frontale (`misure.json`). La scala viene dalla larghezza della facciata sulla carta (21,24 m), la distanza di chi fotografa dalle pedate della scalinata, l'altezza dell'occhio dal piede dei pilastri. Errore stimato: 5 cm sulla facciata.
- Pilastri, fianchi a gola, trabeazione, cornice ad arco, attico col timpano spezzato, le cinque nicchie, le due finestre a grata, il portale e i sei gradini.
- Pianta dalla carta, gronda di navata e transetto dalla Carta Tecnica (14,9 m).

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro e tetti**: nessuna foto da terra. Il posto dei volumi è quello della foto aerea; altezze di cappelle, coro e sagrestia, forma e numero delle finestre sono a senso.
- **Campanile a vela** fra coro e sagrestia: si vede solo dall'alto e dall'ombra.
- **Piede del finestrone**: coperto dalla luminaria. **Nicchia bassa a sinistra**: coperta da un albero, fatta uguale a quella di destra.
- **Sporgenze** di cornici e nicchie: dalle ombre e dallo scorcio, errore 10-15 cm.

## Semplificato o cambiato apposta
- La dedica sul fregio nella foto si legge solo a pezzi: nel modello ci sono segni incisi che non formano parole.
- Luminaria, alberi, lampione e cartelli non ci sono. Il palazzo accanto resta la casa del gioco.
