# Torre dell'Orologio (Galatina) — fonti

Torre civica del 1861, dedicata a Vittorio Emanuele II, in Via Vittorio Emanuele II 35 (oggi ufficio turistico).

## Pianta
Lotto d'angolo fra Via Vittorio Emanuele II (fronte, a nord) e Via Umberto I, dalla sagoma DBT della Regione Puglia.
**Il punto di OpenStreetMap è sbagliato** (nodo 7837345686, `amenity=clock`): mette l'orologio sull'edificio dall'altra
parte dell'incrocio, way 424291232, che segna anche come chiesa. Le prove del posto giusto: foto aeree della Regione
2006-2023 (la torre si vede, e nel 2013 e 2019 anche la sua ombra sulla strada), il cartello dell'ufficio turistico sulla
facciata nella foto di Wikimedia (il nodo IAT è lì, al numero 35) e la prospettiva della stessa foto.
Luogo: lat 40.1738601, lon 18.1708408, facciata a nord (`heading` 160). In `towns/galatina.json` l'isolato DBT è stato
diviso a mano: lotto della torre (9,8 x 9,2 m) e resto, alzato da 4,6 a 9,9 m (nella foto sono palazzi a due piani). Se
si rilancia `Tools/osm_to_salento.py` o `altezze_dbt.py` su Galatina la divisione va rifatta, altrimenti il modello della
torre fa sparire tutto l'isolato.

## Foto (Wikimedia Commons)
- «Galatina Clocktower.JPG», di Kuebkamen, 4 giugno 2007, CC BY 3.0 / GFDL: la torre in fondo a Via Vittorio
  Emanuele II, di scorcio e da lontano (la torre occupa circa 130 × 440 pixel).
- «Untitled - panoramio - Luca Margheriti (1).jpg»: è nella stessa categoria ma non sono riuscito a scaricarla
  (il sito rifiutava le richieste), quindi non l'ho guardata.

**Ho una sola foto, non le tre che servirebbero.** La foto serve solo da riferimento: nel modello non c'è nessuna
foto proiettata.

## Dalla foto
Quattro ordini che si restringono salendo: fronte a bugnato a fasce con quattro paraste, portale ad arco col
portone di legno e uno stemma coronato sopra; attico con la lapide al centro e una formella per lato; ordine
dell'orologio in una specchiatura quadrata, tra due grandi volute con un medaglione ovale; cella campanaria con
un fornice ad arco, due campane una sull'altra, paraste d'angolo, timpano triangolare, sfera e banderuola.
Un leone seduto sullo spigolo sinistro della prima cornice.

## Stimato o plausibile
- **Altezza: 16,9 m al colmo del timpano.** Ricavata dalla foto (cartello e auto come metro), non da un rilievo.
  Quote degli ordini in proporzione: 7,0 - 8,8 - 12,6 - 15,9 m.
- **Larghezza del fronte: 8,4 m** (dalla foto, corretta per lo scorcio di circa 50 gradi; il lotto è largo 9,8 m, i
  due tratti ai lati sono pietra liscia). Profondità della torre sopra il primo ordine: 3,2 m, a occhio.
- Testo della lapide: non lo conosco, ci sono solo righe illeggibili. Niente scritta inventata.
- Stemma sopra il portale, formelle dell'attico e medaglioni delle volute: nella foto non si leggono, sono forme
  generiche (scudo coronato, tondo con un ricciolo, ovale liscio).
- Leone di destra: messo per simmetria (nella foto quel punto è coperto da un palazzo).
- Fianchi della cella campanaria (arco cieco), retro della torre, corpo in pietra dietro la facciata col suo
  terrazzo, paraste e finestre del fianco su Via Umberto I: non fotografati, plausibili.
- **Palazzo di fronte** (dove prima stava la torre): OSM e il DBT (uso 05) lo danno come chiesa, ma è sbagliato. Nelle foto aeree della Regione Puglia
  (SIT, 2006-2023) ha tetti piani a più livelli, terrazze e un cortiletto; in quella del 2016 si vede la facciata su Via
  Umberto I con una fila di finestre al primo piano. In `towns/galatina.json` è corretto a mano: `kind` "yes", altezza
  9,9 m (stima: come gli isolati attorno; i 13,6 m del DBT sono una quota sola per palazzo e torre). Da rifare se si
  rilancia `osm_to_salento.py`.
- Ora segnata: le dieci e dieci, di fantasia.
