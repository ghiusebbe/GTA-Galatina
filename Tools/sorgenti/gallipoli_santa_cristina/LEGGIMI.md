# Cappella di Santa Cristina a Gallipoli: fonti

La cappellina bianca sulla banchina del porto, vicino alla Fontana Greca. Ricetta: `Modelli/gallipoli_santa_cristina.py`.

## Posizione
- In OpenStreetMap è la "Chiesetta Santa Christina" (sagoma 12 di `gallipoli.json`). Il punto del luogo sta 5 m dietro la facciata, che guarda a levante, verso piazza Aldo Moro: `heading` 276,2. Controllata sulla foto aerea 2016 (Regione Puglia - SIT Puglia): il contorno sta sul tetto entro mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`), che lungo la facciata sale di pochi centimetri. Dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py gallipoli_santa_cristina --controlla`.
- Fra il retro e il filo della banchina ci sono 4,6 m. La stradina di servizio, disegnata larga 5,6, entrava nella cappella: corretta in `Tools/sorgenti/vie.json` (`correggi_vie.py gallipoli`).

## Foto (solo guardata e misurata, non è nel progetto né sul modello)
[Media Center for Art History, Columbia University, "Capella Santa Cristina"](https://mcid.mcah.columbia.edu/media-record/1920_puglia2020_capellasantacristina_img_001): una sola, dalla piazza, quasi di fronte e un po' da sinistra.

## Misurato
- La macchina della foto è ricostruita (`misure.json`): scarto medio 1,3 pixel, massimo 3,4. Larghezza e profondità vengono dalla foto aerea e dalla carta.
- Facciata: muro alto 3,99 m fino alla cimasa, vano della porta (spostato 30 cm a destra dell'asse), soglia, frontoncino, pilastrino con la base a volute, porta coi quadrifogli.
- Gronda del fianco sinistro, le due palle di pietra coi loro conci, leggio con la targa.

## Stimato, da correggere se arrivano altre foto
- **Fianco destro e retro**: muri lisci; nella foto non si vedono.
- **Tetto**: due falde di coppi (si vedono dall'aereo e sul fianco sinistro), altezza del colmo a occhio.
- **Dietro del pilastrino**: uguale al davanti ma liscio.

## Semplificato o cambiato apposta
- Nella realtà la banchina sta due gradini di pietra più su della piazza: nel gioco il terreno scende piano e i gradini non ci sono.
- Pannello e targa hanno righe che non si leggono; la santa nel tondo è solo una macchia di colore.
- La stella cometa appesa al muro è una luminaria di Natale: non c'è. La porta è chiusa, l'interno non c'è.
- L'anno di costruzione non è scritto da nessuna parte perché non ho trovato una fonte.
