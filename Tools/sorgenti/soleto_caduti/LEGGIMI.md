# Soleto, Monumento ai Caduti: fonti

Modello `soleto_caduti` (`Modelli/soleto_caduti.py`). Tutto modellato, texture dipinte dallo script, nessuna foto nel modello.

## Che cos'è
Monumento moderno: due pilastri di cemento bianco, alti e stretti, coi giunti dei getti e i fori dei tiranti in vista, che stringono un rilievo di
terracotta alto più di sei metri. Le figure si intrecciano dall'alto in basso: una a braccia alzate sotto un manto, col panno attorno ai fianchi; una riversa
col braccio sotto la testa; altre avvinghiate a metà; una testa e una mano a destra; un fascio in fondo. Sotto, due aiuole di cemento a punta e una lastra
bianca inclinata con la scritta "SOLETO / AI SUOI CADUTI / DI TUTTE LE GUERRE". Attorno cordolo, prato, paletti verdi e catene.
Autore e anno: **non trovati**. Che cosa rappresentino di preciso le figure non è scritto da nessuna parte: la descrizione qui sopra è quello che si legge nella foto.

## Posto
OpenStreetMap, sagoma 424246246 (40,1883392 N, 18,2096125 E), lungo viale Raimondello Orsini. Il centro torna con le foto aeree 2016, 2019 e 2023
entro mezzo metro. La fronte guarda a sud-sud-ovest, verso il piazzale (`heading` 19: girata la foto aerea di 19 gradi, la pianta è simmetrica).

## Foto
- `a`: "File:Soletocaduti.jpg", Wikimedia Commons, pubblico dominio, 568x424: l'unica trovata. I pixel di `misure.json` sono della foto ingrandita per 4.
- Il Comune scrive che il 4 novembre la corona si depone qui, passando per viale Raimondello Orsini:
  https://www.comune.soleto.le.it/vivere-il-comune/attivita/notizie/item/4-novembre-commemorazione-dei-caduti-di-tutte-le-guerre
- Pianta: ortofoto pubbliche usate da `Tools/controlla_aerea.py` (2016, 2019, 2023); non sono nel progetto.

## Misure
Una fotocamera sola, errore medio 6 pixel sulla foto ingrandita (un pixel e mezzo su quella vera). La scala viene dalla pianta aerea: cordolo 9,4 x 6,6 m.
Pilone alto 7,6 m (margine 20 cm), largo 1,50 e profondo 1,20: la profondità si vede dal fianco destro, più basso in prospettiva, e la larghezza torna con quella dell'ombra
nell'aerea del 2023. Lastra della dedica larga 2,03 m in basso. Paletti uno al metro. Rilievo ricalcato pixel per pixel; un pixel della foto vale 2,3 cm.

## Visi
Le quattro teste partono da teste generiche già usate nel gioco (passanti `folla_donna_02` e `folla_uomo_02`, Microsoft Rocketbox, licenza MIT).

## Stimato
- **Il retro**: nessuna foto. Pilastri uguali al davanti e un fondo di cemento liscio; se dietro c'è un altro rilievo, manca.
- **Quanto sporgono le figure**, i visi e le dita: la foto è di fronte e piccola.
- Il terzo destro del rilievo, che nella foto è in ombra piena: solo pieghe basse.
- La parte dietro delle aiuole (pianta dall'aerea, altezze uguali al davanti).
Per migliorarlo bastano tre foto dal telefono: il rilievo da vicino, un fianco, il retro.
