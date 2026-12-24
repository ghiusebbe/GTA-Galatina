# Immagini del README

Sono fatte coi modelli e i disegni che usa il gioco, ma **fuori dal gioco**: luce, cielo e piazza sono di Blender.
Vanno rifatte quando cambia il modello che mostrano: un'immagine vecchia nel README è peggio di nessuna immagine.

| Immagine | Comando |
|---|---|
| `copertina.jpg`, `loghi_paesi.jpg` | `python3 Tools/anteprime_readme.py grafiche` |
| `insegne.jpg` | `python3 Tools/insegne_elenco.py` (rifà anche `INSEGNE.md`; parte da solo quando si installa un'insegna) |
| `veicoli.jpg` | `... veicoli Docs/Salento/anteprime/veicoli.jpg 402:C96A2B 541:C8202A 436:2F5FA8 414 523:B01E24 401:E8C860 600:5E8F5A 462` |
| `maglie_duomo.jpg` | `... luogo Docs/Salento/anteprime/maglie_duomo.jpg maglie_duomo 20 36 24 401:-3.3:10.8:-55:E8C860 600:3.7:10.8:40:5E8F5A` |
| `lecce_santa_croce.jpg` | `... luogo Docs/Salento/anteprime/lecce_santa_croce.jpg lecce_santa_croce 18 45 32` |
| `lecce_san_matteo.jpg` | `... luogo Docs/Salento/anteprime/lecce_san_matteo.jpg lecce_san_matteo 18 40 31` |
| `gallipoli_cattedrale.jpg` | `... luogo Docs/Salento/anteprime/gallipoli_cattedrale.jpg gallipoli_cattedrale 18 42 32` |
| `galatina_torre_orologio.jpg` | `... luogo Docs/Salento/anteprime/galatina_torre_orologio.jpg galatina_torre_orologio 25 28 28` |
| `soleto_guglia.jpg` | `... luogo Docs/Salento/anteprime/soleto_guglia.jpg soleto_guglia 25 56 25` |
| `punta_palascia.jpg` | ritaglio 930x620 di `Docs/Salento/modelli/punta_palascia.png`, che ha anche scogliera e mare |

I puntini stanno per `blender -b --python Tools/anteprime_readme.py --`. Ogni immagine prende circa un minuto.
In una sessione cloud prima si scaricano i modelli: `git lfs pull --include="Assets/Salento/Modelli/<id>.fbx"`
(i veicoli sono in `Assets/Salento/Resources/Salento/Veicoli/`).

La mappa del README è `Docs/Salento/minimappa.png`, che si rifà da sola con `Tools/genera_minimappa.py`.

Le foto prese dal gioco sono meglio di tutto questo: quando se ne fanno di nuove in Unity, vanno messe qui e nel README
al posto dei render, con la data. Quelle di prima del 15 dicembre 2026 (`foto_officina_*.jpg`, `pr_p3_p4/`) non si usano
più: cielo, cartelli, targhe e interno dell'officina sono cambiati.
