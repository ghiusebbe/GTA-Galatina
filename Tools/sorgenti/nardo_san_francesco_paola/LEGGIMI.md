# Chiesa di San Francesco da Paola a Nardò: fonti

Su Via Roma, davanti a Piazzale Antonio "Nino". Ricetta: `Modelli/nardo_san_francesco_paola.py`; pezzi comuni in `Modelli/facciata.py`.

## Posizione
- In OpenStreetMap la sagoma prende solo la navata e il transetto (8,9 m davanti): la facciata vera è più larga e sporge da tutte e due le parti. Il punto del luogo sta 5 m dietro la facciata, che guarda a est-sud-est: `heading` 291,7. Controllata sulla foto aerea (Regione Puglia - SIT Puglia) del 2016 e del 2019.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py nardo_san_francesco_paola --controlla`.
- La casa attaccata a sinistra arrivava fin dentro la facciata: `python3 Tools/stacca_case.py nardo_san_francesco_paola` ne toglie la striscia sotto il modello (53 m²). Va rilanciato se si reimporta Nardò.
- I due alberi davanti sono quelli della mappa: restano fuori dalla pianta del modello.

## Foto (solo guardata e misurata, non è nel progetto né sul modello)
- [Diocesi di Nardò-Gallipoli, "San Francesco da Paola, Nardò"](https://diocesinardogallipoli.it/wp-content/uploads/2024/01/sanfrancescodapaola_nardo.jpg): la facciata di fronte, raddrizzata, con la scalinata (`v1`).

## Misurato
- Una foto sola, di fronte (`misure.json`). La scala viene dalla distanza fra i due pinnacoli, 6,84 m, letta dalla loro ombra nella foto aerea. Tornano anche la larghezza della navata, lo spigolo della casa accanto sulla carta e l'altezza del corrimano. Facciata larga 13,56 m, 16,3 m fino alle tegole di sopra, 20,6 fino alla croce, contati dal ripiano davanti alla porta. Errore stimato: 8 cm sulla facciata, 15-20 cm su sporgenze e scalinata.
- Due ordini di lesene doppie coi capitelli, spigoli tondi in basso, cornicioni con gli strati di tegole, finestra mistilinea col cappello a punta e i riccioli, volute grandi ai lati, timpano coi riccioli, pinnacoli, palla e croce, cartiglio sotto la cornice, portale con la cornice spezzata, scalinata tonda di nove alzate, muretti e corrimano di ferro.
- Pianta del resto dalla foto aerea e dalla Carta Tecnica; dalla carta anche le gronde: navata 13,3 m, transetto 15, coro 12,4, campanile 21,5.

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro e campanile**: nessuna foto da terra. Finestre, lesene e cornici sono a senso; il campanile ha due ordini e quattro finestroni, ma dall'alto se ne vedono solo la pianta e la terrazza incavata.
- **Sporgenze** della facciata: ricavate dalle ombre e da come si spostano le parti alte nella foto.
- **Capitelli e ornamenti del portale**: sulla foto sono alti 25-60 pixel. Volute, fiori e foglie sono al posto giusto, il disegno minuto no. Il mascherone sul timpano, la testina nel medaglione e la testina dei capitelli alti sono consumati anche dal vero.

## Semplificato o cambiato apposta
- La porta è aperta come nella foto, con le tende rosse, ma dentro c'è solo buio: non si entra.
- La scritta nel cartiglio non si legge: segni incisi che non formano parole. Lo stemma sul portale è liscio.
- Non ci sono gli striscioni dell'anniversario ai lati della porta, i vasi, le piante e la telecamera.
- Da lontano capitelli e ornamenti usano una copia più leggera.
