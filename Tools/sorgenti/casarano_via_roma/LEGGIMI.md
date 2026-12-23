# Casarano: scalinate di Via Roma, fonti

Via Roma corre in basso, fra 101,5 e 103 m sul mare. A ponente la collina di Via Vitali sta cinque metri più su; a levante il giardino della
chiesa dell'Immacolata è una terrazza a 104,7 m. In gioco erano una discesa dolce: ora i livelli sono quelli veri, con quattro scalinate e i muri.

| Cosa | File |
|---|---|
| Livelli del terreno, rampe sotto le scale, vie accorciate | `"casarano"` in `Tools/sorgenti/terrapieni.json` |
| Gradini, muri, parapetti | `Tools/modelli/casarano_scalinate.py` → `Props/casarano_scalinate.json`, `Textures/props/casarano_gradini.png` |
| Il luogo e lo spazio senza lampioni e arredi (`clearArea`) | `casarano_scalinate` in `world.json` |

Se cambia una scala nello script, lo script stampa il `"piano"` nuovo da copiare in `terrapieni.json`; poi `Tools/genera_rilievo.py`.
Se si reimporta Casarano da OpenStreetMap: `python3 Tools/terrapieni.py casarano` dopo gli altri passaggi.

## Misurato

- **Carta Tecnica Regionale 1:5.000**, elementi 526142 e 526153 (© Regione Puglia, SIT Puglia, CC BY 4.0): pianta di ogni scalinata (linee dei gradini,
  livello 22580000), muri (23110080), quote della via (16110000), del terreno (67110000) e del piede delle case (61160000).
- **Foto aerea** della Regione Puglia (2023): chiesa, giardino, alberi, marciapiede.

| Scalinata | In pianta | Da | A |
|---|---|---|---|
| Via Vitali | larga 10,5 m per i primi 6, poi 4,1 m; corsa di 17 m | 101,6 | 106,7 |
| D'angolo, verso corte II Vitali | 2,5 m lungo la facciata, poi gira e sale nel vicolo, larga 1,2 m | 101,9 | 106,4 |
| Via Principe Amedeo | larga 2,8 m, sei gradini profondi 1,5 m | 102,8 | 103,9 |
| Giardino dell'Immacolata | larga 1,9 m, 17 gradini profondi 1 m | 102,0 | 104,7 |

Attorno a Via Roma, su 40 quote della carta: metà entro 31 cm (prima 74), 9 su 10 entro 1 m (prima 1,4). La quota 102,4 in (16, -184) è
stata lasciata fuori: è in cima alla collina, e tutto attorno la carta dà 106,7.

## Stimato (non ho trovato foto fatte da terra)

- **Numero e altezza dei gradini** di Via Vitali e della scala d'angolo: sulla carta le linee sono disegnate a un metro l'una dall'altra per convenzione.
  Qui: alzate da 16 cm, senza pianerottoli in Via Vitali perché la carta non ne segna.
- **Muri**: conci di carparo, parapetti di 85-95 cm con la copertina di pietra. Altezza dei parapetti, pietra e colore sono di fantasia.
- **Muro fra il giardino e l'aiuola bassa** a nord: la carta segna 2,3 m di salto in 3 metri ma non dice se è un muro o una scarpata.
- **Piazzetta in cima alla scala d'angolo**: la carta segna i gradini solo sul lato sud del vicolo; il resto è stato tenuto alla quota di sopra.

## Non fatto

- I quattro gradini del cortile in (66, -232), in fondo alla corte II Roma (21, -160) e davanti alla chiesa (107, -287): poche decine di centimetri, e dalla
  carta non si capisce da che parte salgono.
- Le scalinate senza un dislivello fra due vie: San Domenico, Chiesa Madre, Piazza Umberto I, Tribunale.
- La scalinata del santuario della Madonna della Campana: è sulla collina, fuori dalla mappa di Casarano.
