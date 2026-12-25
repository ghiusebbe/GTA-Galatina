# Casina Cav. Giacomo Arditi a Santa Maria di Leuca: fonti

Una delle prime case di villeggiatura di Leuca: 1857, ing. Giuseppe Magliola, lungomare Cristoforo Colombo 71-73. Un corpo alto e semplice sopra un lungo basamento con la terrazza. Nella mappa si chiama "Villa Arditi", come in OpenStreetMap. Ricetta: `Modelli/leuca_arditi.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 340,2. Pianta dalla carta della Regione (sagome 274 e 275 di `leuca.json`), controllata sulla foto aerea 2016 (Regione Puglia - SIT Puglia). Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_arditi --controlla`.
- La `clearArea` comprende cortile e muro sulla strada: il muro generico della mappa lì sparisce e resta quello del modello.

## Foto (solo guardate e misurate: diritti del sito, non sono nel progetto né sul modello)
[leucaweb.it, scheda "Casina Arditi"](https://www.leucaweb.it/it/leuca-guida-turistica/ville-storiche-lungomare-levante/casina-arditi/80566/): una di oggi dal lungomare (da sud-ovest) e una d'epoca (da sud-est). Da lì vengono anche data, progettista e la notizia che la casa è rimasta com'era, tranne gli occhi chiusi sopra le porte e le ringhiere sulla terrazza.

## Misurato
- Le macchine delle due foto sono trovate insieme, con le stesse misure (`misure.json`): scarto medio 1,2-1,3 pixel. La scala viene dalla pianta; controprova sulla Carta Tecnica: gronda a 17,1 m sul mare (z 10,3 nel modello), tetto del basamento a 11,4 (4,6).
- Corpo alto: avancorpo, cornicione, attico, porta-finestra e due finestre con le persiane, lampioncini, comignolo.
- Basamento: cinque porte, cornicione scuro di carparo, blocchi del parapetto con la ringhiera in mezzo, il fianco a ponente con finestra ad arco e balconcino.
- Muro sulla strada con le fessure a capi tondi, il gomito e la cimasa.
- Fianco a levante con le due finestrelle: dalla foto d'epoca.

## Stimato, da correggere se arrivano altre foto
- **Retro e rientranza**: la forma è quella della carta, porte e finestre sono a occhio.
- **Scala dal giardino alla terrazza**: dall'aereo si vede solo il varco nel parapetto.
- **Portone della scuderia** a ponente: nella foto è un vano scuro.
- **Marciapiede dietro il muro**: quota presa dal cordone della strada.
- **Cortile**: aiuola curva e cespugli dalla foto aerea; le specie sono a occhio.

## Semplificato o cambiato apposta
- La palma della foto non c'è: nelle foto aeree dal 2016 in poi non si vede più.
- Porte e finestre sono chiuse, l'interno (con la cappella di San Pietro) non c'è.
