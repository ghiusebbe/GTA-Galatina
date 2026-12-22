# Stazione di Lecce: fonti

Modello `stazione_lecce`, scritto da `Tools/modelli/stazione_lecce.py` (senza Blender). Tutto di geometria e disegni fatti dallo
script: nessuna foto vera nel modello né nel progetto.

- **Pianta**: foto aerea 2023 della Regione Puglia (SIT Puglia), raddrizzata sull'asse della stazione; binari da OpenStreetMap
  (© contributori OSM, ODbL). Il contorno del modello sovrapposto alla foto combacia: corpo centrale, ali, pensiline.
- **Alzati**: serie di foto "Gare Lecce - Lecce (IT75) - 2026-10-26" su Wikimedia Commons, categoria "Lecce train station":
  fronte sul piazzale, orologio, binario 1, banchine.
  Usate solo per misure e colori. Autore e licenza non letti (Commons non rispondeva): vanno controllati sulle pagine dei file
  prima di citarle altrove.
- Altezze dalla foto del fronte, in scala con la larghezza misurata dall'alto (35,8 m): fascia 5,1 m, parapetto del piano terra
  6,1 m, cornicione 9,95 m, parapetto alto 10,9 m, cima dell'orologio 13 m.

## Dalle foto

Corpo davanti a un piano con nove archi, piano alto arretrato con nove finestre, torretta con l'orologio (fermo alle 10:45 come
nella foto), due ali basse (159 m in tutto), intonaco giallo e cornici chiare davanti, mattoni verso i binari; pensilina color
ruggine con le doghe sotto, colonne di ghisa e trave a traliccio sul binario 1, tetti di cemento sulle banchine 2-3 e 4-5,
tettoia azzurra a botte sulla 6-7.

## Stimato o semplificato

- L'atrio: misure, pilastri, biglietteria, bar, panche e tabellone sono plausibili, non rilevati (le foto degli interni non
  si sono potute scaricare).
- Numero di archi e porte delle ali, testate, lato binari dietro le colonne; passo e altezze della pensilina di ferro.
- Scale del sottopassaggio, ascensori e servizi non ci sono: i cartelli li indicano soltanto.
- Il palazzo della stazione è pieno, tranne l'atrio. Il logo vero delle ferrovie non è stato copiato: sull'insegna c'è lo stemma
  inventato delle Ferrovie del Sud Estremo.
- I binari 3 e 5 di OpenStreetMap passavano dentro le banchine viste dall'alto: spostati di 1-2 m in `Tools/sorgenti/ferrovia.json`,
  che dà alle banchine 4,6-5,7 m di larghezza.
