# Chiesa Madre della Natività e Porta Terra (Tricase): fonti

La chiesa e l'arco che la lega a Palazzo Gallone. Il palazzo ha il suo modello (`tricase_palazzo_gallone`). Ricetta: `Modelli/tricase_nativita.py`.

## Posizione
- Il punto del luogo sta 8 m dietro la facciata, sull'asse della porta; `heading` 106,2: la facciata guarda piazza Don Tonino Bello, il fianco destro
  piazza Pisanelli.
- Nelle misure z=0 è il sagrato davanti alla porta. Nel modello tutto sta 50 cm più su (`RIALZO`): nel gioco Palazzo Gallone mette in piano le due piazze
  alla sua quota (96,3 m), così i tre gradini del sagrato escono da terra. `terrenoVero`: verso est il terreno scende di quasi 5 m, come nel vero,
  e i muri vanno giù fino a lì.
- La via sotto l'arco in OpenStreetMap passa 1,8 m di fianco, e quella davanti sfiora i gradini: le sposta `Tools/correggi_vie.py`
  (`Tools/sorgenti/vie.json`), che sotto l'arco toglie anche corsie e frecce dipinte.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | File su Wikimedia Commons | Autore e licenza |
|---|---|---|
| facciata (`M.jpg`) | `Chiesa Madre di Tricase.jpg` | Lupiae, CC BY-SA 3.0 |
| fianco (`A3.jpg`) | `Tricase - Chiesa della Natività della Beata Vergine Maria - 2023-09-24 15-43-08 003.jpg` | Tommasopaiano, CC BY-SA 4.0 |
| (non agganciata: porta sul fianco) | `Particolare chiesa Tricase.JPG` | The_Doc, CC BY 2.5 |
| (non agganciata: sotto l'arco) | `Tricase - Castello dei Principi Gallone - 2023-09-24 22-23-40 006.jpg` | Tommasopaiano, CC BY-SA 4.0 |
| (non agganciata: l'attacco col palazzo) | `Palazzo Gallone Tricase.jpg` | Colar, CC BY-SA 3.0 |

Ortofoto della Regione Puglia - SIT Puglia; pianta © OpenStreetMap contributors (ODbL); quote della Carta Tecnica.

## Misurato
- Facciata: ali concave, lesene coi capitelli, ovali, portale a quattro colonne con l'edicola, cornicione, ordine alto col finestrone a pera, vasi e volute.
- Fianco verso piazza Pisanelli: navata coi nicchioni e i contrafforti, transetto, porta laterale, campanile coi due medaglioni e la cella delle campane.
- Porta Terra verso la chiesa: arco, finestre, targa, bacheca.
- Pianta di navata, transetti, tamburo, coro e sacrestia dalle ortofoto.

## Stimato, da correggere se arrivano foto
- **Il lato nord** (Via Campane) ripete quello sud, senza campanile.
- **Coro, abside, sacrestia e retro**: volumi da ortofoto e Carta Tecnica; finestre, porte e cornici sono di fantasia.
- **Porta Terra verso piazza Pisanelli**: nelle foto si vede solo di scorcio, un'estremità; il fronte è fatto simmetrico.

## Semplificato
- Il quadro della Madonna nella finestrella del campanile è fatto di poche macchie di colore, come si vede dalla piazza.
- Mancano i cavi e i cartelli. Le porte sono chiuse: l'interno non c'è.
