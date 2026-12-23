# Muri e scalinate di Ugento, attorno al castello

Modello `ugento_muri` (`Tools/modelli/ugento_muri.py`, senza Blender) e livelli del terreno in `Tools/sorgenti/terrapieni.json`, voce `ugento`.
Metri dal centro del paese: x = est, y = nord. Quote sul mare.

## Da dove vengono le misure

- **Quote e pianta**: vertici di strade, marciapiedi, case e muri del Database Topografico (Regione Puglia – SIT Puglia, servizio pubblico),
  scaricati con `python3 Tools/quote_vie.py ugento` (`Tools/dbt_cache/ugento_quote.json`, 29.796 punti). `genera_rilievo.py` li usa per tutto
  il paese al posto della sola Carta Tecnica. Provato nascondendo un quinto delle misure, a quadrati di 25 m: nove punti su dieci stanno entro
  39 cm (prima 94), e il 3% resta oltre il metro (prima il 9%).
- **Foto aeree** della Regione, più anni (2010-2023), e foto da terra: solo guardate, per capire quali linee sono muri, dove sono i gradini e quanti.
  Nessuna foto sta nel progetto.

## Misurato

| Cosa | Valore |
|---|---|
| Via Castello, lungo il muro | da 100,9 m (sud) a 99,7 m (nord), pendenza 5-6% |
| Piede del muro, su Via dei Cesari | 98,8-99,1 m: il muro è alto da 0 a 1,9 m, più il parapetto |
| Aiuola fra Via Porta del Paradiso e Via Monterotto | 2,1-2,3 m sopra Via Monterotto (quota del piano, 99,2 m, stimata dalle ombre) |
| Slargo di Via Santi Medici | 93,4-93,8 m, da 1,5 a 2,2 m sotto Via dei Cesari |

| Scala | Gradini | Alzata | Pedata |
|---|---|---|---|
| Vico Gradoni | 13 (contati) | 13,5 cm | 38 cm |
| Salita Monte di Dio | 8 | 13,7 cm | 58 cm |
| Via Santi Medici | 15 | 17,2 cm | 24 cm |
| Salita Brancia (cordonata) | 18 | 11,4 cm | 94 cm |
| Traversa di Via Monterotto (cordonata) | 9 | 17,4 cm | 80 cm |
| Vico Lungo, sotto la via | 8 | 16,2 cm | 93 cm |
| Vico Lungo (cordonata) | 9 | 17,0 cm | 91 cm |

Il dislivello di ogni scala è misurato; il numero dei gradini viene dalle foto, dove si leggono, o dal passo che si intravede.

## Stimato, da correggere se arrivano foto

- Pietra, copertine e altezza dei parapetti (0,75-0,90 m) e del muro di cinta a mezzogiorno di Vico Gradoni (1,9 m).
- La scaletta di Via Santi Medici: posto e dislivello misurati, forma e gradini no.
- Il marciapiede di Via Castello, largo 2 m.
- Il muretto fra il passaggio stretto di Via Monterotto e lo slargo: posto misurato e visibile nella foto aerea, altezza (0,9 m) no.

## Lasciato aperto

Il Database segna un muro di traverso in fondo alla cordonata di Salita Brancia, attorno a (71, 34), e un parapetto in cima a Salita Monte di
Dio. Non sono nel modello: avrebbero chiuso due vicoli che nelle foto si percorrono.

## Se si cambia qualcosa

`terrapieni.json` -> `python3 Tools/terrapieni.py ugento` -> `python3 Tools/genera_rilievo.py` -> `python3 Tools/modelli/ugento_muri.py`.
Il modello legge le quote da `terrapieni.json`; i gradini stanno 6 cm sopra le rampe del terreno.
