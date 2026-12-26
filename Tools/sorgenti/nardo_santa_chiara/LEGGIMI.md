# Chiesa di Santa Chiara a Nardò: fonti

Su Via Giovanni Zuccaro, nel centro storico. Ricetta: `Modelli/nardo_santa_chiara.py`; pezzi comuni in `Modelli/facciata.py`.

## Posizione
- In OpenStreetMap la sagoma prende solo la navata (11,1 m davanti): la facciata vera è larga 12,56 m e copre il capo delle due case accanto. Il punto del luogo sta 5 m dietro la facciata, che guarda a sud-ovest: `heading` 43,2. Controllata sulla foto aerea (Regione Puglia - SIT Puglia) del 2016, 2019 e 2023.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese, quasi piano sulla via (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py nardo_santa_chiara --controlla`.
- Le case accanto arrivavano sotto gli spigoli della facciata, e il loro cornicione li avrebbe bucati: `python3 Tools/stacca_case.py --strisce nardo_santa_chiara` toglie quelle strisce. Va rilanciato se si reimporta Nardò.

## Foto (solo guardate e misurate, non sono nel progetto né sul modello)
- [Chiesa di Santa Chiara Nardò](https://commons.wikimedia.org/wiki/File:Chiesa_di_Santa_Chiara_Nardò.jpg), di Lupiae, CC BY-SA 3.0: la facciata da sinistra, più lontano (`sinistra`).
- [Chiesa di Santa Chiara a Nardò](https://commons.wikimedia.org/wiki/File:Chiesa_di_Santa_Chiara_a_Nardò.jpg), di Lupiae, CC BY-SA 3.0: la facciata da sinistra, più vicino e a grande risoluzione (`destra`).
- Altre diciotto foto su Commons (interno e particolari) non si sono potute scaricare: due, dell'interno, sono state solo guardate.

## Misurato
- Le due foto sono risolte insieme (`misure.json`): scarto medio 4 pixel. La scala viene dalla foto aerea (distanza fra i pinnacoli e larghezza del cornicione). Facciata larga 12,56 m; cornicione basso a 10,1 m, cornicione alto a 16,4, fastigio a 20,7, pinnacolo di destra a 19,4, contati dalla strada davanti alla porta. Errore stimato: 5 cm sulle quote, 5-10 cm sulle sporgenze.
- Lesene dei due ordini coi loro gradini, architravi, dentelli, nicchie con mostre e cappelli, stemmi, festoni, portale, formelle della porta (sette file per sei), gradini, corrimano, finestrone, cornice ad arco del fastigio, oculo, lapide consumata, il tratto di cornicione che manca sotto l'oculo.
- Fianco sinistro fin dove si vede: cornicione che gira, doppia lesena, gronda di pietra a 17,1 m, marcapiano, prima finestra ad arco.
- Pianta di navata, presbiterio e campaniletto dalla foto aerea.

## Stimato, da correggere se arrivano altre foto
- **Fianchi oltre la prima finestra, retro, presbiterio e campaniletto a vela**: nessuna foto da terra. Le finestre seguono il passo della prima; campaniletto, finestre del presbiterio e la sua altezza sono a senso.
- **Colmo del tetto** (19,7 m): dalla pendenza delle tegole.
- **Capitelli, puttini, stemmi e ghirlande**: posizioni e forma d'insieme sono quelle vere, il disegno minuto no.

## Semplificato o cambiato apposta
- La porta è chiusa come nelle foto: non si entra.
- I rilievi mangiati dal sale (lapide, dadi dei pinnacoli, bordi delle nicchie alte) sono gobbe di pietra senza figure: non si leggono nemmeno dal vero.
- Non ci sono il cartello turistico, il lampione, i pluviali e i cavi.
- Da lontano capitelli e ornamenti usano una copia più leggera.
