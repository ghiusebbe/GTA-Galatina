# Chiesa del Sacro Cuore a Gallipoli: fonti

Su Piazza Tellini, nella città nuova. Ricetta: `Modelli/gallipoli_sacro_cuore.py`; pezzi comuni in `Modelli/facciata.py`.

## Posizione
- Pianta di OpenStreetMap, controllata sulle foto aeree del 2016 e del 2019 (Regione Puglia - SIT Puglia) e sulla Carta Tecnica: combacia. Il muro bruno della facciata (`d` = 0) sta 1,65 m più avanti del bordo di OpenStreetMap,
  che si ferma al tetto. Il punto del luogo sta 5 m dietro la facciata, che guarda a nord: `heading` 181,5.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py gallipoli_sacro_cuore --controlla`.
- La `clearArea` prende chiesa, convento, cortile e la striscia della cancellata con le panchine: lì il gioco non mette la sua recinzione né le sue panchine, che sono rifatte nel modello. Il giardino a sinistra resta fuori apposta:
  alberi e recinzione sul lato di Via Tricarico li mette il gioco.

## Foto (solo guardata e misurata, non è nel progetto né sul modello)
- [Diocesi di Nardò-Gallipoli, "Gallipoli, Sacro Cuore"](https://diocesinardogallipoli.it/wp-content/uploads/2023/10/GALLIPOLI-sacrocuore-WEB.jpg): di fronte, dalla piazza (`v1`).

## Misurato
- Una foto sola, di fronte (`misure.json`): la macchina è stata ricostruita insieme alle misure, 24 punti con scarto massimo di mezzo pixel. La scala viene dalle larghezze sulla foto aerea e dalle quote della Carta Tecnica.
  Errore stimato: 5 cm sulla facciata, 10-15 cm su campanile, convento e cancellata.
- Facciata: pilastri a coste alti 25,6 e 17,2 m, muro del rosone 20,8 m, tre portali a triangolo coi gradoni, porte, mosaico (vertice a 7,9 m), rosone largo 5,2 m, navate basse con gli archetti.
- Campanile: riseghe a 18,3, 19,5 e 25,3 m, cella con tre aperture per lato, orologio, lanterna a 30,2 m.
- Convento: parapetto a 17 m, trifora sotto il grande arco, trifora con gli scuri di legno al piano di mezzo, archetti, finestra ad arco a terra, monofora e portico nella rientranza.
- Cancellata sulla piazza: pilastrini, sbarre, quadrifogli, cancello con un'anta aperta; ulivi, panchine e vasi.
- Pianta e altezze del resto da foto aerea e Carta Tecnica: navata e transetto 20,8 m, navate basse 13,4, blocco dell'abside 15,3, mezza cupola, colmi a stella sui terrazzi.

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro, transetto e abside**: nessuna foto da terra. Finestre, contrafforti e la porta sul fianco destro sono a senso, la forma viene dall'alto.
- **Metà sinistra del convento e i suoi altri lati**: fuori dalla foto. La seconda serie di trifore è uguale alla prima.
- **Portico**: nella foto si vedono due archi; il terzo, dietro l'ulivo, e la porta in fondo sono a senso.
- **Cancellata a sinistra del giardino, lato di Via Matteo Calò, siepe**: nella foto si vedono solo in parte. Il passaggio fra cortile e giardino è stimato.
- **Disegni del rosone**: archi e raggi sono contati sulla foto, i trafori fini sono a senso.

## Semplificato o cambiato apposta
- Il mosaico è ridisegnato a macchie di colore: il Sacro Cuore si riconosce, i particolari no.
- Le porte sono chiuse. Il cancello è un po' più aperto che nella foto, per passarci bene a piedi.
- Non ci sono la grata sul campanile, i pali della luce, i fili e il pavimento a triangoli della piazza (lo fa il gioco).
- Da lontano archetti, colonnine, sbarre e foglie usano una copia più leggera.
