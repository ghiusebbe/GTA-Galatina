# Torre dell'Orologio (Galatina) — fonti

Torre civica del 1861, dedicata a Vittorio Emanuele II, in Via Vittorio Emanuele II 35 (oggi ufficio turistico).

## Pianta
OpenStreetMap, way 424291232 (un solo contorno per la torre e la chiesa accanto, senza nome) e nodo 7837345686
(`amenity=clock`, a muro), © OpenStreetMap contributors, ODbL. Coordinate in metri rispetto al luogo
`galatina_torre_orologio` (lat 40.173985, lon 18.171098, facciata a sud-ovest: `heading` 55).
In `towns/galatina.json` il contorno è stato diviso a mano in due: la parte a nord (cinque punti, circa 10 × 12 m)
è la torre, il resto è il palazzo accanto. Se si rilancia `Tools/osm_to_salento.py` su Galatina la divisione
va rifatta, altrimenti il modello della torre fa sparire anche il palazzo.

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
- **Larghezza del fronte di pietra: 7 m** (stima dalla foto di scorcio; il lato della sagoma OSM è lungo 10 m, i
  due tratti ai lati sono pietra liscia). Profondità della torre sopra il primo ordine: 3,2 m, a occhio.
- Testo della lapide: non lo conosco, ci sono solo righe illeggibili. Niente scritta inventata.
- Stemma sopra il portale, formelle dell'attico e medaglioni delle volute: nella foto non si leggono, sono forme
  generiche (scudo coronato, tondo con un ricciolo, ovale liscio).
- Leone di destra: messo per simmetria (nella foto quel punto è coperto da un palazzo).
- Fianchi della cella campanaria (arco cieco), retro della torre, corpo in pietra dietro la facciata col suo
  terrazzo, paraste e finestre del fianco su Via Lillo: non fotografati, plausibili.
- **Palazzo accanto**: OSM e il DBT (uso 05) lo danno come chiesa, ma è sbagliato. Nelle foto aeree della Regione Puglia
  (SIT, 2006-2023) ha tetti piani a più livelli, terrazze e un cortiletto; in quella del 2016 si vede la facciata su Via
  Umberto I con una fila di finestre al primo piano. In `towns/galatina.json` è corretto a mano: `kind` "yes", altezza
  9,9 m (stima: come l'isolato accanto; i 13,6 m del DBT sono una quota sola per palazzo e torre). Da rifare se si
  rilancia `osm_to_salento.py`.
- Ora segnata: le dieci e dieci, di fantasia.
