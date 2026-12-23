# Lecce, Monumento ai Caduti — fonti

Modello `lecce_caduti` (`Modelli/lecce_caduti.py`). Tutto modellato, texture dipinte dallo script, nessuna foto nel modello.

## Che cos'è
Monumento ai caduti in Piazza d'Italia: gradinata, muro lungo di pietra scura con dodici lastre bianche di nomi, ai capi avancorpi con palma e
corona, al centro un obelisco con una croce incisa e un globo rosso in cima. Davanti una Vittoria alata di bronzo, seduta all'ara, con una
palma e un elmo; due vasi chiari su piedistallo.
Autore Eugenio Maccagnani, 1928: lo scrivono i titoli delle foto su Wikimedia Commons. Inaugurazione il 28 ottobre 1928: letta solo nel
riassunto di una ricerca, **da ricontrollare**.

## Posto
OpenStreetMap, sagoma 299717893, centro spostato di mezzo metro sulla foto aerea (40,3490364 N, 18,1732543 E). La fronte guarda a nord-ovest
(azimut 315°, `heading` 135): lo dicono le ombre delle foto aeree 2016 e 2019 (SIT Puglia), dove palma e Vittoria cadono verso la piazza tonda.

## Foto guardate (solo come riferimento: non sono nel progetto)
Per rifare il confronto vanno riscaricate con questi nomi. Tutte da Wikimedia Commons, CC BY-SA 4.0.
- `fg1.jpg` (intero): "Eugenio Maccagnani, Monumento ai Caduti, 1928. Lecce. -FG01.jpg", Fabrizio Garrisi, 25/2/2021.
- `fg2.jpg` (la Vittoria): stessa serie, "-FG02.jpg". La licenza è letta nel riassunto di una ricerca, da ricontrollare.
- `a21.jpg` (intero, da sinistra): "Lecce - Monumento ai caduti - 2021.jpg", Saggittarius A, 27/8/2021.

## Misure
`misure.json`: tre fotocamere ricostruite con `Tools/fotocamera_foto.py`, errore medio 1,7, 1,0 e 1,5 pixel. Altezza totale circa 10,7 m, obelisco fino a
circa 9,2 m e largo 1,8 m al piede, muro alto circa 4 m, gradino più basso largo 15,4 m. La scala viene dalla foto aerea: margine 20-50 cm sull'altezza.

## Visi
La testa della Vittoria parte da una testa generica già usata nel gioco (passante `folla_donna_03`, Microsoft Rocketbox, licenza MIT). Il resto è
scolpito nello script, ricalcando la foto `fg2.jpg`.

## Stimato
- **Tutto il retro**: nessuna foto lo mostra. È fatto uguale al davanti ma liscio, senza lastre, palme e corone; dalla foto aerea si vedono solo i gradini e le palmette.
- La profondità della Vittoria (una foto sola da vicino), le sue ali viste di lato e la schiena.
- I motivi dell'ara coperti dalla palma, e i fianchi degli avancorpi.
- **I nomi sulle lastre**: non vanno copiati. Nel modello sono righe che non si leggono.
- I fiori nei vasi. Le siepi attorno non ci sono.
