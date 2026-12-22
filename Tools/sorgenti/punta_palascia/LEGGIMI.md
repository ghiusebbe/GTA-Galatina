# Faro di Punta Palascia (Capo d'Otranto) — fonti

Faro del 1867 sul punto più a est d'Italia, con la casa dei fanalisti, il deposito a monte e un casotto. Ricetta: `Modelli/punta_palascia.py`.

## Posizione
- Punto del luogo: il piazzale a sud-ovest degli edifici (40.107236, 18.519806). Facciata del cortile verso ovest-sud-ovest: `heading` 77,5.
- `offset` di 61 m verso ovest e 18 verso sud: fuori dai paesi la mappa è accorciata (0,30) e la costa del gioco passa più a monte di quella vera. Più a est il
  faro starebbe in parte su celle di mare, cioè per aria.
- `spianata` (quota 27 m, piano 70 m, raccordo 330 m): il promontorio vero scende verso il mare; nel gioco c'è un ripiano e una salita regolare
  verso monte (al massimo 26%), così ci si arriva e si riparte in macchina. A est resta la scogliera.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; licenza libera non trovata: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| siv1 | da ovest, dall'alto | `siviaggia.it/posti-incredibili/faro-punta-palascia-puglia/547141/` |
| mitur | da ovest | `italia.it/it/puglia/otranto/faro-di-punta-palascia` |
| tug1, tug3, tug5 | da sud-ovest, da ovest, da nord | blog Tug Pull Push Stop, `tugpullpushstop.blogspot.com/2019/03/lighthouse-of-week-march-17-23-2019.html` |
| wix1, wix4 (e un primo piano di cornicione e persiane) | da sud, da ovest | `otrantowelcome.it/en/faro-palascia` |

Pianta: ortofoto 2016, 2019, 2023 della Regione Puglia (SIT Puglia).

## Misurato
- Sette foto risolte tutte insieme con un calcolo fatto apposta: spigoli degli edifici, bordi della torre come cerchi veri, orizzonte del mare
  a livello. Le camere in `misure.json` vengono da lì e **non vanno ricalcolate** con `Tools/fotocamera_foto.py`. Scarto medio 0,5-1,4 pixel.
- **Controprova**: dal pavimento alla punta 32,6 m; Wikipedia (`en.wikipedia.org/wiki/Punta_Palascia_Lighthouse`) dice 32 m.
- In metri: casa 18,5 × 10,2, parapetto a 9,4; torre di raggio 2,6 in basso e 2,1 in cima; ballatoio a 28,5; cupola a 31,9.
- Sull'ortofoto le distanze est-ovest vengono più larghe del 10-12% (anche la lanterna è ovale): la ripresa è inclinata e il terreno è in
  pendenza, quindi i tetti a valle scivolano più in là di quelli a monte. Valgono le foto.

## Stimato
- **Lato verso il mare** della casa: non si vede in nessuna foto. Finestre uguali agli altri lati.
- Muro del deposito verso il cortile, interno del cortile, feritoie a metà torre, lente dentro la lanterna.
- Rocce, cespugli, piazzale e staccionata: del tipo che c'è sul posto, posizione indicativa. Il rialzo sotto il deposito segue le quote lette
  dalle foto vicino agli edifici, poi scende al piano del gioco.
- L'intonaco caduto è quello delle foto più vecchie; nelle foto recenti la casa è ridipinta di bianco.
- Luce: un lampo bianco ogni 5 secondi ("Fl W 5s", elenco dei fari di Wikipedia e ibiblio.org/lighthouse/itasse.htm); la lente è a 31,5 m dal piazzale nel modello
