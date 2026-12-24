# Piazza Garibaldi a Tuglie: Chiesa Madre di Maria SS. Annunziata e Monumento ai Caduti — fonti

Un lato intero della piazza: facciata a due ordini con le volute, torre dell'orologio (1884), sagrato rialzato con la balaustra, canonica,
campanile (1831). A parte, il Monumento ai Caduti e il lato alto della piazza: scalinata, muro ad archi e strada alta.
Ricette: `Modelli/tuglie_chiesa_madre.py`, `Modelli/tuglie_monumento_caduti.py`, `Modelli/tuglie_terrazza.py`.

## Posizione
- Pianta della Carta Tecnica Regionale e ortofoto della Regione Puglia del 2019 e del 2023 (`Tools/controlla_aerea.py --modelli tuglie_chiesa_madre`):
  il contorno del modello combacia, sagrato compreso.
- `heading` 27: la facciata guarda quasi a sud, verso la piazza.
- Il monumento sta sull'aiuola disegnata da OpenStreetMap: rispetto all'ortofoto può essere spostato di circa 1 m verso est.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Vista | Da dove | Autore e licenza |
|---|---|---|---|
| annunziata | da sinistra, con torre e facciata | Wikimedia Commons, `File:Chiesa Annunziata di Tuglie.jpg` | Lupiae, 20/05/2011, CC BY-SA 3.0 |
| piazza | da più lontano, con canonica e monumento | Wikimedia Commons, `File:Piazza di Tuglie.jpg` | Lupiae, 18/05/2011, CC BY-SA 3.0 |
| (solo guardata) | facciata di sera | Wikimedia Commons, `File:Tuglie - Chiesa di Maria Santissima Annunziata - 2024-09-30 00-46-56 001.jpeg` | Massi Picciotti, 30/09/2024, CC BY-SA 4.0 |
| (solo guardata) | canonica e campanile | Wikimedia Commons, `File:Tuglie01.jpg` | Claud, 10/05/2005, CC BY 2.0 |
| (solo guardata) | la piazza verso nord, con scalinata, muro ad archi e case dai colori veri | `tuglie.com/piazza_garibaldi.asp` | sito locale, diritti riservati: solo per forme e colori |

Date e notizie: `tuglie.com/centenario_piazza.asp` (la piazza e la scalinata), `it.wikipedia.org/wiki/Chiesa_di_Maria_Santissima_Annunziata_(Tuglie)` e `nelsalento.com/guide/tuglie.html`.

## Misurato
- Due foto risolte insieme con 39 punti e tre cerchi veri (i due occhi e il quadrante). Sono due sole, dello stesso autore e quasi dallo stesso
  lato: per questo la quota di chi fotografa è fissata (`"occhio"`: a piedi nella piazza, 1,6 m sotto il sagrato più l'altezza degli occhi).
- Controprova: le quote di gronda della Carta Tecnica, che non erano servite per la facciata. Con il sagrato a 79,8 m sul mare, torre, navata,
  campanile e canonica tornano entro 0,7 m.
- Altezze di navate laterali, cappella a destra e stanze sul retro: prese dalla Carta Tecnica (dalla piazza non si vedono).
- Terreno: la piazza è a 78,4 m (`spianata` in `world.json`) e tutto il paese, stazione compresa, passa per le quote dei bordi delle vie nel
  Database Topografico della Regione (`Tools/dbt_cache/tuglie_quote.json`, le scarica `Tools/quote_vie.py`).
- Davanti alla facciata il terreno non è piano: scende fino a 48 cm sotto la base verso la torre. Per questo `VASCHE` e `DISSUASORI` nello script hanno un terzo
  numero (quanto scendere) e i muri continuano di `FONDO` sotto terra: se cambiano le quote della piazza, vanno rimisurati.
- Livelli (`"tuglie"` in `Tools/sorgenti/terrapieni.json`): piazza 78,4 m; in fondo un muro a picco e sopra la strada alta, a 84,1 in cima alla
  scalinata (+5,7). Da lì la strada scende piano: 83,3-83,6 all'angolo della canonica, 81,6 dietro il coro, 80,8 a levante della chiesa.
  Nella prima versione era tutto un pendio liscio, ed era sbagliato: lo ha visto l'utente. Nella seconda la strada alta era piana a 84,1 e a levante
  si finiva a 79,4, troppo in basso di quasi un metro e mezzo: quelle quote erano prese al piede delle case (Carta Tecnica, livello 61160000).
- Fra la piazza e la strada alta il Database non serve: non sa del muro e segna quote a metà strada. Lì valgono le foto e i gradini contati.
  In cima alla scalinata il Database dà 84,3-84,4: 20-30 cm più del modello, che è rimasto alla quota delle foto.
- Scalinata a sinistra del monumento, larga circa 4 m (pianta dalla Carta Tecnica, quote contando i gradini nelle foto): prima rampa ad angolo verso
  il vicolo fino a +1,2, pianerottolo, seconda rampa fino a +3,3, pianerottolo, cordonata fino a +5,7. Parapetti di 0,95 m.
- Muro ad archi: cinque porte ad arco, cornice a 5,1-5,6 m, cima del parapetto a circa 6,4 m.

## Stimato
- Scalinata: numero esatto dei gradini della cordonata, vasi, lampade, la porta del deposito; la lapide è senza scritta. Le porte del muro ad archi
  sono chiuse: che cosa ci sia dietro non si sa.
- Muretto a nord della strada alta: posizione dalla Carta Tecnica, altezza e varco dalle foto. Le case sopra sono quelle del gioco, ridipinte
  coi colori delle foto (`vernici`).
- Retro e fianco destro della chiesa: finestre, cornici, cupolino del coro (forma dall'ortofoto, altezza a occhio).
- Porte a terra della canonica: nelle foto le nascondono gli alberi.
- Fianchi e retro del monumento, e le parti piccole della statua. Le iscrizioni non si leggono: ci sono solo righe, nessun nome.
- Alberelli nelle vasche: lecci della libreria al posto degli aranci.
- Lancette ferme: nel gioco l'orologio non cammina.
