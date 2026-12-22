# Basilica di San Giovanni Battista al Rosario, Lecce — fonti

Ultima opera di Giuseppe Zimbalo (dal 1691). Facciata a due ordini, aula ottagonale con quattro bracci, campanile mozzo. Ricetta: `Modelli/lecce_rosario.py`.

## Posizione
- Ortofoto della Regione Puglia del 2019 e del 2023 (`Tools/controlla_aerea.py --modelli lecce_rosario`) e sagome di OpenStreetMap.
- La larghezza della facciata in OpenStreetMap è sbagliata: quella giusta viene dalle ombre a terra e dalle foto.
- Le due ortofoto pendono in modo diverso: dal confronto escono l'asse vero e le altezze.
- `heading` 174,3: la facciata guarda a nord, verso via Libertini. `clearArea` toglie le due casette che OpenStreetMap disegna al posto delle terrazze.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| info1 | di fronte (colori) | `infopointlecce.it/portfolio-item/chiesa-del-rosario-o-di-san-giovanni-battista/` |
| arteit | di scorcio, dal basso | `arte.it`, scheda "Chiesa del Rosario o di San Giovanni Battista" (2981) |
| sigec | facciata (bianco e nero) | `sigecweb.beniculturali.it/sigec/item/print/ICCD11973430` |
| mus | dal basso, da vicino | `museionline.info` |
| (senza misure) | primi piani del portale | `maridagalloni.com/2021/07/30/lecce-via-libertini-le-chiese-e-porta-rudiae/` |

## Misurato
- Primo e secondo ordine, cornici, colonne, nicchie, balaustre, vasi, finestrone, frontone, piedistalli e gradini: dalle quattro foto insieme.
- Ottagono, bracci, navata, campanile: pianta e altezze dalle ortofoto (tetto 32,4 m al colmo, campanile circa 32 m).

## Stimato
- Fianchi e retro: finestre, fasce, balaustre delle terrazze (viste solo in parte). Corpi bassi dietro: pianta vera, altezza (7,9 m) inventata.
- Volti e pose minute delle statue, disegno dello stemma, fiori dei vasi: si riconoscono, ma non sono copie.
- Non modellati: interno, lampioni, cartelli.
