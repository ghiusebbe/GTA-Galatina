# Santuario di San Giuseppe da Copertino (Copertino): fonti

Chiesa del Settecento in via San Giuseppe, dedicata al santo nato in paese: facciata curva a due ordini, ali in fuori e centro in dentro, davanti a una navata a otto lati con un cupolino bianco sul presbiterio. Ricetta: `Modelli/copertino_san_giuseppe.py`.

## Storia
- Costruita fra il 1754 e il 1758 dal capomastro Adriano Preite: https://dialnet.unirioja.es/descarga/articulo/8620672.pdf
- Altre pagine lette: https://www.nelsalento.com/guide/copertino.html , https://www.hdsalento.com/en/copertino/ , https://gcatholic.org/churches/italia/126455 , https://sigecweb.beniculturali.it/sigec/item/print/ICCD11973676
- Iscrizione sopra il portone, letta dalla foto s1: DIVO IOSEPHO / CIVI CVPERTINENSI / DICATVM («dedicato a san Giuseppe, cittadino di Copertino»).

## Posizione
- Il punto del luogo sta 3 m dietro il filo delle ali, sull'asse del portone. `heading` 166,2: la facciata guarda a nord-nordovest, verso via San Giuseppe.
- `clearArea` e `ingombro` seguono la pianta intera del modello. Attorno il terreno è quasi piano.
- OpenStreetMap disegna l'incrocio con Via Iconella addosso alla facciata: spostato in `Tools/sorgenti/vie.json`. Dopo aver reimportato il paese: `python3 Tools/correggi_vie.py copertino`.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)

| Nome | Che cosa | Da dove |
|---|---|---|
| n5 | facciata a colori col sole di taglio: pietra, licheni, portale bianco, lampioni | nelsalento.com (in origine «Santuario San Giuseppe da Copertino», Wikimedia Commons) |
| s1 | facciata quasi intera in bianco e nero, la più nitida | scheda ICCD 1600032117, Catalogo generale dei beni culturali |

Licenze non verificate: guardate e basta, da non ripubblicare. Ortofoto 2016, 2019 e 2023 e Carta Tecnica: Regione Puglia - SIT Puglia.

## Misurato
- Fotocamere delle due foto ricostruite insieme e quote dei punti in `misure.json`; il modello sovrapposto alle due foto combacia.
- Facciata larga 19,9 m (21,3 con la cornice), cornice bassa a 11,4 m, cornice alta a 17,7, palla in cima a 21,9.
- Pianta della facciata: ali sul filo, avancorpi in fuori fino a circa mezzo metro (di più in alto), centro rientrato di 1,6 m, lesene di sbieco sulla curva.
- Pianta del retro, ottagoni, contrafforti, terrazze e cortiletti dalle ortofoto; altezze dalla Carta Tecnica e dalle ombre.

## Stimato, da correggere se arrivano foto
- **Fianchi e retro**: nessuna foto da terra. Muri lisci, senza finestre: quelle vere della navata mancano.
- **Contrafforti a destra**: copiati da quelli di sinistra, che si vedono meglio dall'alto.
- **Cupolino**: altezza a occhio, dall'ombra.
- **Ala sinistra**: nella foto è mezza coperta da una casa; fatta uguale alla destra.
- **Parte bassa del portone** e zoccolo: nella foto a colori non si vedono; presi da quella in bianco e nero.
- **Stemma in alto e medaglione azzurro**: figure semplificate, i particolari non si leggono.
- **Nicchie**: vuote, come nelle due foto.
