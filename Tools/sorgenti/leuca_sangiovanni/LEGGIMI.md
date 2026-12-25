# Villa Sangiovanni a Santa Maria di Leuca: fonti

Villa del 1877 sul lungomare Cristoforo Colombo 45 ("Casina Fratelli Sangiovanni"), dell'arch. Carlo Luigi Arditi. Un blocco bianco a due piani: sotto liscio, sopra diviso da lesene e riquadri incavati, uguali sui quattro lati; al centro della facciata la loggia. Negli anni Trenta furono tolte le due colonne doriche della loggia (al loro posto c'è il balconcino) e due delle tre porte a terra diventarono finestre. Dietro, la scala a farfalla porta al primo piano. Ricetta: `Modelli/leuca_sangiovanni.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 339 (la facciata guarda il mare). Pianta dalla carta della Regione (sagome 533 e 534 di `leuca.json`) e dalle ortofoto 2016 e 2023 (Regione Puglia - SIT Puglia), riportate al suolo: nelle foto aeree i tetti pendono di 15-30 cm per ogni metro d'altezza. Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). A Leuca vale il terreno della zona del lungomare (`terrapieni.json`): dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_sangiovanni --controlla`.

## Foto (solo guardate e misurate: diritti del sito, non sono nel progetto né sul modello)
[leucaweb.it, scheda "Casina Fratelli Sangiovanni"](https://www.leucaweb.it/it/leuca-guida-turistica/ville-storiche-lungomare-levante/villa-sangiovanni/80571/): una da destra davanti, una del retro da sinistra, una d'epoca di fronte (con le colonne e i conci a vista). Da lì vengono anche data, progettista e storia.

## Misurato
- Le macchine delle tre foto sono trovate insieme, con le stesse misure (`misure.json`): villa e foto combaciano entro due o tre pixel. La larghezza (15,8 m) e la profondità (16,2 m) vengono dalla carta e dalle ortofoto.
- Facciata, primo piano dei fianchi e del retro (lesene, riquadri, finestre, cornici, parapetto), loggia, balcone con la ringhiera a cerchi e le cassette, tenda blu, portone.
- Dietro: scala a farfalla (muretti, pianerottoli, pilastrini, ringhiera), stanzino col tettuccio e la porticina a lamelle, cancelletti bianchi, campanella, lanterne di cotto, muri del cortiletto, sedile basso sullo spigolo.
- Muro sul lungomare, i due cancelli, muro fra i due giardini, siepi del viale, tettoia bianca, gazebo: pianta dalle ortofoto.

## Stimato, da correggere se arrivano altre foto
- **Persiane blu ovunque**: nella foto del retro, più recente, sono blu; in quella davanti, più vecchia, sembrano marroni.
- **Fianco destro oltre la terza campata, retro del corpo basso, porte sotto la tettoia**: nessuna foto.
- **Finestre basse dei fianchi**: a sinistra si vedono solo in parte sopra il muro, a destra sono coperte dal verde.
- **Cancelli e gazebo**: dall'alto si vede solo dove sono; disegno e altezza sono a occhio. Così anche il muro sotto il pianerottolo della scala, il casotto e i comignoli sul tetto (altezze dalle foto, posto dall'aerea).

## Semplificato o cambiato apposta
- Il giardino è quello dell'ortofoto 2016 (palme, oleandri, viale): nel 2023 ci sono anche una piscina, i pannelli solari sul tetto e un telo sul cortile, che nel modello non ci sono.
- Il cancello del viale è aperto, così si può entrare. Tre gradini davanti al portone: nel gioco il terreno lì è una ventina di centimetri più basso che nella foto.
- Una delle vasche di cemento dietro è più piccola del vero, per lasciare libera la porticina. L'antenna sul tetto non c'è. Le porte sono chiuse e l'interno non c'è.
