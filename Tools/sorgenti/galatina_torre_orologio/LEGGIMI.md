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

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | File | Da dove | Licenza |
|---|---|---|---|
| via, stemma, portale | col003, col002, col001 | Columbia University, Media Center for Art History, `mcid.mcah.columbia.edu/record/1920_puglia2020_torredellorologio_img_003` (e `_002`, `_001`), Gabriel Rodriguez, gennaio 2020 | uso su richiesta: **non** ripubblicarle, nemmeno nelle anteprime |
| strada | wm | Wikimedia Commons, «Galatina Clocktower.JPG», Kuebkamen, 4 giugno 2007 | CC BY 3.0 / GFDL |
| telefono | souv | `souvenirdiviaggio.it/galatina-cosa-vedere-pizzica-arte-pasticciotto/` | non indicata: solo da guardare |
| angolo | paesi | `paesionline.it/italia/monumenti-ed-edifici-storici-galatina/torre-dell-orologio` (180 x 267 pixel) | non indicata: solo da guardare |

## Misurato
Sei foto, camere risolte con `Tools/fotocamera_foto.py`: scarto medio 0,4-2,5 pixel. Le foto sono tutte di scorcio e larghezza e
altezza si confondevano (il colmo ballava fra 18,9 e 21 m): le hanno fissate i due cerchi veri, la ghiera del quadrante e l'arco del portone.
- **Scala**: 0,97 metri per unità, dal lotto DBT largo 9,8 m (pilastro d'angolo compreso). **Altezze: margine 3%.**
- In metri: cornicione 7,4, attico 9,4, cornice dell'orologio 13,9, colmo del timpano 19,6 (prima era 16,9), banderuola 21,7.
  Fronte 8,0; attico 7,5; ordine dell'orologio 3,7; cella 3,6; quadrante con la ghiera 2,3 di diametro; portone 2,6 x 4,2.
- Dalle foto anche: due coppie di lesene, corsi alterni ogni 0,33 m, giunti dei cunei dell'arco, riquadro e stemma, formelle, volute col rullo,
  pilastro smussato a sinistra (smusso 1,7 m a 48 gradi) con cornice propria, lapide e trofeo, spessore della cella (1 m), vano in pietra grezza dietro.

## Corretto rispetto alla prima versione
- Sullo spigolo sinistro **non c'è un leone**: è un trofeo d'armi (corazza, elmo, due cannoni, raggiera di fronde) sopra un pilastro smussato che
  mancava. A destra non c'è niente: la torre tocca il palazzo vicino.
- Le lesene sono lisce e in coppia, il bugnato sta fra una e l'altra. Il portone è nero, senza archivolto.

## Stimato o plausibile
- Lapide dell'attico: nelle foto si legge con certezza solo «VITTORIO EMANUELE II RE D'ITALIA». Le altre righe sono tratti illeggibili, non
  inventate. La lapide sul pilastro è di un carabiniere: il nome non è riportato.
- Trofeo: i pezzi principali vengono dalle foto, i panneggi e lo scudo tondo sono semplificati. Lampada di bronzo sopra la lapide: forma approssimata.
- Retro della torre, terrazzo, fianco su Via Umberto I con le due finestre: non fotografati.
- Profondità dell'attico (1,3 m) e del corpo dietro.
- Ora: l'una e cinque, come nelle foto del 2020.
- Non rifatti: bacheca, cavi, luminarie e lampione, che non sono della torre.
- **Palazzo di fronte** (dove prima stava la torre): OSM e il DBT (uso 05) lo danno come chiesa, ma è sbagliato. Nelle foto aeree della Regione Puglia
  (SIT, 2006-2023) ha tetti piani a più livelli, terrazze e un cortiletto; in quella del 2016 si vede la facciata su Via
  Umberto I con una fila di finestre al primo piano. In `towns/galatina.json` è corretto a mano: `kind` "yes", altezza
  9,9 m (stima: come gli isolati attorno; i 13,6 m del DBT sono una quota sola per palazzo e torre). Da rifare se si
  rilancia `osm_to_salento.py`.
