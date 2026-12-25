# Villino Luigi Arditi a Santa Maria di Leuca: fonti

Villa neoclassica sul lungomare Cristoforo Colombo, all'angolo con via Novara, accanto alla Casina Arditi: progetto del 1889 dell'arch. Carlo Luigi Arditi, finita nel 1899. Un piano solo sopra la terrazza, bianca, con pilastri e cornici di carparo e la veranda a mezza ellisse sotto l'arco. Ricetta: `Modelli/leuca_villino_arditi.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 341,9. Pianta dalla carta della Regione (sagome 280 e 475 di `leuca.json`), controllata sulla foto aerea 2016 (Regione Puglia - SIT Puglia). Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_villino_arditi --controlla`.
- La `clearArea` comprende giardino, cinta e viale carraio, e anche il corpo beige (sagoma 475): lì la casa e i muri generici della mappa spariscono e restano quelli del modello.

## Foto (solo guardata e misurata: diritti del sito, non è nel progetto né sul modello)
[leucaweb.it, scheda "Villino Arditi"](https://www.leucaweb.it/it/leuca-guida-turistica/ville-storiche-lungomare-levante/villino-arditi/82303/): una sola, dal lungomare (da sud-ovest). Da lì vengono anche date, progettista, la veranda "a mezza ellisse" e i pilastrini di carparo della recinzione. Le torri rosse dietro la casa sono di un'altra villa.

## Misurato
- La macchina della foto è ricostruita (`misure.json`): scarto medio 0,9 pixel. La scala e le profondità vengono dalla pianta; la strada della foto e quella del gioco stanno alla stessa quota entro 10 cm.
- Facciata: attico, cornicioni, pilastri d'angolo coi capitelli, arco con archivolto e chiave, cornici d'imposta, porta e lanterne, le quattro finestre dall'altezza delle siepi in su.
- Corpo beige: altezza, cornicione, lunetta, porta verde, parapetto bianco curvo; altezza e prima porta del corpo basso.
- Cinta: i quattro pilastrini a sinistra, cordone, copertina, rientro e pilastri del cancello, muro bianco di via Novara.
- Dalle ortofoto: vialetto, pergola col telo, macchie di alberi, antenne, lucernario sul tetto.

## Stimato, da correggere se arrivano altre foto
- **Terrazza, balaustra e rampe**: nella foto gli alberi le coprono; pianta e varchi dall'aereo, altezze e disegno a occhio.
- **Finestre delle ali**: sono fatte come portefinestre fino al pavimento, il piede non si vede.
- **Retro e fianco su via Novara**: volumi dalla carta, porte e finestre a occhio.
- **Corpo basso**: seconda e terza porta.
- **Cinta a destra del cancello e cancello carraio**: ripetuta come a sinistra, la foto la mostra solo in parte.
- **Giardino**: specie delle piante e siepi.

## Semplificato o cambiato apposta
- La piastrella accanto alla finestra destra è senza numero, perché non si legge.
- Porte e finestre sono chiuse, l'interno non c'è. Cartelli stradali e armadietto davanti alla cinta non ci sono.
