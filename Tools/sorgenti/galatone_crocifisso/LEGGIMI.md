# Santuario del SS. Crocifisso della Pietà (Galatone) — fonti

Facciata in carparo e pietra leccese a tre ordini, tre navate, transetto, cupola ottagonale, campanile. Ricetta: `Modelli/galatone_crocifisso.py`.

## Posizione
- Ortofoto della Regione Puglia del 2019 e del 2023 e Carta Tecnica Regionale (`Tools/controlla_aerea.py --modelli galatone_crocifisso`).
- **Il contorno di OpenStreetMap comprende il sagrato**: la facciata vera sta 4,7 m più indietro e l'asse della chiesa è girato di circa 6° rispetto
  a OSM. Per questo in `world.json` il punto ha `heading` 36 e non 30, e il modello non segue la linea rossa di `controlla_aerea.py`.
- Il santuario e il centro storico erano fuori dal cerchio del paese. Aggiunti due `lobi` a Galatone in `world.json` e reimportato il paese
  (strade, case, altezze, arredi). `negozi.json` non è stato rigenerato: Galatone non ha negozi e lo script spostava quelli di altri paesi.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| wan | di fronte | `app.wanderlog.com/place/details/151785` |
| mcr | dal basso, un po' da sinistra | `masseriachiccorizzo.it/tra-barocco-e-storia-medievale-cosa-vedere-a-galatone-in-un-giorno/` |
| gem | da destra, col fianco | `bblegemelle.it/magazine/il-bellissimo-borgo-di-galatone/` |
| ital | parte alta da sinistra, con cupola e campanile | `italia.it/it/puglia/galatone` |

Notizie da `it.wikipedia.org/wiki/Santuario_del_Santissimo_Crocifisso_della_Pietà`: costruito fra il 1683 e il 1694 dopo il crollo della chiesa del 1623,
pianta di fra' Nicolò da Lequile, decorazione con Giuseppe Zimbalo, porta del 1696, campanile del 1702; elenco dei santi in facciata.

## Misurato
- Quattro foto risolte insieme: scarto medio wan 2,5, mcr 4,6, gem 5,0, ital 5,7 pixel. Margine sulle quote ±3%.
- Controprova: cornice del primo ordine a 10,0 m (Carta Tecnica 10,1).
- In metri dalla piazza: sagrato 0,45; facciata larga 19,3; cornice del primo ordine 10,1; del secondo 17,4 (larga 13,1); attico 20,7; punta della
  croce 24,0; transetto 16,2; gronda della cupola 20,8, cima del lanternino 26; campanile largo 3,4 e alto 27 con la croce.

## Stimato
- Retro, sagrestia, fianco sinistro (copia del destro), porticina laterale, facce del campanile non visibili, pendenza dei tetti, altezza del
  presbiterio (dall'ombra sull'ortofoto).
- Volti, vesti e attributi delle statue: si riconoscono, ma non sono copie. Quale Evangelista stia in quale nicchia non è scritto nelle fonti trovate.
- Non modellati: i lecci sul fianco destro, i pali e i cartelli.
