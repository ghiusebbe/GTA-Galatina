# Muri, scalinate e livelli di Casarano: Via Roma, Piazza Umberto I, corte III Mazzini

Modello `casarano_scalinate` (`Tools/modelli/casarano_scalinate.py`, senza Blender) e livelli del terreno in `Tools/sorgenti/terrapieni.json`, voce `casarano`.
Metri dal centro del paese: x = est, y = nord. Quote sul mare.

## La prima versione era sbagliata

Nella prima versione (23/12/2026, mattina) la collina di Via Vitali stava cinque metri sopra Via Roma. Ne sta due e mezzo. L'errore veniva dalle quote
"piede delle case" della Carta Tecnica (livello 61160000), che attorno ai cortili alti sono sbagliate. Le quote del terreno (67110000) e della via
(16110000) della stessa carta erano giuste, e tornano col Database Topografico. Anche il Monumento ai Caduti stava più basso: due metri.

## Da dove vengono le misure

- **Quote e pianta**: vertici di strade, marciapiedi, case e muri del Database Topografico (Regione Puglia – SIT Puglia, servizio pubblico), scaricati con
  `python3 Tools/quote_vie.py casarano` (`Tools/dbt_cache/casarano_quote.json`). `genera_rilievo.py` li usa per tutto il paese. I punti lontani dalle vie
  (cortili, orti) pesano meno di un terzo degli altri (`"pesoCortili": 0.3`): senza, i cortili bassi tiravano giù la strada accanto.
- **Carta Tecnica Regionale 1:5.000**, elementi 526142 e 526153 (© Regione Puglia, SIT Puglia, CC BY 4.0): dove stanno i gradini e i muri, controprova delle quote.
- **Foto aeree** della Regione, più anni: solo guardate. Nessuna foto sta nel progetto.

## Misurato

| Cosa | Valore |
|---|---|
| Via Roma | da 101,8 m a 103,4 m |
| Collina di Via Vitali | 104,5 m |
| Corte II Vitali | 103,1 m |
| Strada bassa di Piazza Umberto I | da 100,9 m (nord) a 99,7 m (sud) |
| Muro fra la strada bassa e il passeggio con gli alberi | alto 1,7 m a nord, scende a zero a sud |
| Corte III Mazzini | stretta, fra i 3 e i 4 metri sotto il terreno a levante nel punto più fondo |

| Scala | Gradini | Alzata | Da | A |
|---|---|---|---|---|
| Via Vitali | 18 | 14,0 cm | 101,9 | 104,5 |
| D'angolo, verso corte II Vitali (gira nel vicolo) | 5 + 6 | 8,3 cm | 102,2 | 103,1 |
| Via Principe Amedeo (da Via Roma si scende) | 3 | 7,2 cm | 103,3 | 103,1 |
| Giardino dell'Immacolata | 6 | 6,7 cm | 102,5 | 102,9 |
| Passeggio di Piazza Umberto I | 11 | 14,5 cm | 100,9 | 102,5 |

Il dislivello di ogni scala è misurato, il numero dei gradini no (vedi sotto).
Il piede di Via Principe Amedeo era a 103,0: troppo basso (il Database dà 103,15-103,26 e la via lì attorno sta a 103,1), e ai piedi della scala restava uno
scalino di 18 cm. Dal 25/12/2026 i due capi stanno alla quota della via.

## Stimato, da correggere se arrivano foto da terra

- **Numero dei gradini**: sulla carta le linee sono disegnate a distanza fissa per convenzione. Qui sono scelti perché l'alzata sia comoda.
- **Muri**: conci di carparo, parapetti di 85-95 cm con la copertina di pietra. Altezza dei parapetti, pietra e colore sono di fantasia.
- **Muretto del giardino dell'Immacolata**: basso, da 5 a 40 cm sopra la via; il posto è misurato, la forma no.

## Lasciato fuori apposta

- **Lato nord di Piazza Umberto I**: i vertici del Database al piede delle case danno 100,7-101,4 m, ma la Carta Tecnica e le foto aeree mostrano un parcheggio
  piano a 102,7-103,1. Quei punti sono interpolati fra la piazza e i cortili dietro e non sono stati usati.
- Le scale private di Via Bormida, Via Sciesa, Via Toma e Via Boccaccio.
- Gradini di poche decine di centimetri: San Domenico, Chiesa Madre, Tribunale, il cortile in (66, -232), corte II Roma, davanti alla chiesa (107, -287).

## Se si cambia qualcosa

`terrapieni.json` -> `python3 Tools/terrapieni.py casarano` -> `python3 Tools/genera_rilievo.py` -> `python3 Tools/modelli/casarano_scalinate.py`.
Il modello legge le quote da `terrapieni.json`; i gradini stanno 6 cm sopra le rampe del terreno. Se si reimporta Casarano da OpenStreetMap basta rilanciare i quattro passi.
