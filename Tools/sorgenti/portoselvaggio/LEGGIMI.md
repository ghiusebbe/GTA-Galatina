# Pineta di Porto Selvaggio (Nardò) — note

Ricetta: `Modelli/portoselvaggio.py`. Il posto è vero, ma qui la mappa è **accorciata**: la pineta, che copre centinaia di ettari, diventa un pendio
di 160 metri fra la strada e il mare. Quindi non è una copia misurata: è il posto **com'è fatto**, con le sue parti nell'ordine giusto.
Serve a due missioni: `c4_02_le_bionde` («Le bionde di Mesciu Ninu») e `s_portoselvaggio_pulito` (i rifiuti nella pineta).

## Che cosa dicono le fonti (lette nei riassunti di ricerca: da ricontrollare)
- Pineta piantata negli anni Cinquanta, area protetta di oltre 1.100 ettari.
- Le auto restano al parcheggio in alto; il sentiero scende nella pineta per circa un chilometro, con tratti ripidi, fino a una caletta di **ciottoli**
  fra gli scogli. Una sorgente rende l'acqua fredda.
- <https://siviaggia.it/idee-di-viaggio/spiaggia-porto-selvaggio-nardo-lecce/134527/>, <https://travel.thewom.it/italia/puglia/porto-selvaggio.html>,
  <https://www.spiagge.it/magazine/porto-selvaggio-salento/>, <https://www.travel365.it/spiaggia-porto-selvaggio-puglia.htm>,
  <https://www.pianetamamma.it/il-bambino/trasporto-e-viaggi/porto-selvaggio-con-i-bambini-gita-nel-salento-tra-pineta-grotte-e-sorgenti-fredde.html>
- Nessuna foto usata.

## Che cosa è inventato
Portale di legno col nome, bacheca con la carta, frecce, tavoli, scalinata di tronchi, belvedere, segnavia bianchi e rossi, muretti, pino caduto e
cataste. Cartelli generici: nessun marchio, né del parco né di altri. Se arrivano foto del posto si correggono queste cose per prime.

## Com'è posato
- Segue il terreno del gioco: `terreno.json` qui accanto, scritto da `python3 Tools/terreno_modello.py portoselvaggio --largo 6`. Se cambia il rilievo lì
  attorno, rilanciare quello e poi la ricetta. `--controlla` dice se è ancora buono.
- `terrenoVero` nel luogo: né il gioco né `genera_rilievo.py` spianano il pendio (il rilievo è rimasto identico).
- Pini, cespugli, massi, teli e cestini sono `arredi` del luogo, i muretti a secco sono `muretti`: li riscrive `blender -b Modelli/portoselvaggio.blend
  --python Modelli/portoselvaggio.py -- arredi`. Non toccarli a mano in `world.json`.
- Il bosco **attorno** lo pianta il gioco: `PINETE` in `Tools/genera_suolo.py` (`--solo-pinete`) fa pineta terra, incolto e macchia per 330 metri.
- La riva lì è di scogli, quindi il gioco non ci stende la sabbia: i ciottoli del modello si fermano a tre metri dall'acqua.
- `landmark: "pineta"` resta per l'icona sulla mappa.

## Punti delle missioni (est, nord dal luogo): devono restare liberi
(0, 0), (35, 20), (-30, 25), (20, -35), (-40, -20); uomini dello sbarco (-30, -8) e (-24, -12). Il sentiero dal parcheggio alla radura (-30, 25) è
largo per il furgone e senza sbarre.

## Peso
31 mila triangoli, 17 mila da lontano, 1.942 di collisioni; più 232 pini (550 triangoli l'uno, disegnati in instancing).

## Controllato
- Si cammina dal parcheggio alla caletta e ritorno, sul belvedere e sul giro dei pini senza incastrarsi né salti; ci passa un furgone largo 2,4 m fino
  alla radura; punti delle missioni liberi; nessuna faccia al rovescio.
- Anteprime con alberi e mare: `Tools/anteprima_modello.py -- --scatto ... arredi mare=-24.3 suolo=suolo_bosco`.
- **Non provato in gioco.**
