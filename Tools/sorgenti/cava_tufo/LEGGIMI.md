# Cava di pietra delle missioni — note

Ricetta: `Modelli/cava_tufo.py`. È un luogo **inventato**: nessuna cava vera copiata, nessuna foto usata. Segue il modo in cui si cavava il tufo nel
Salento: fronti segati a gradoni di 2,5 m, tufi da 50 x 25 x 25 cm, tagliatrice a disco su binari, qualche galleria.

## Posizione
- Il punto del luogo è in mezzo al piazzale; l'ingresso guarda a ponente (`heading` 90), dov'è sempre stato, sulla sterrata `sp_cava`.
- Nella ricetta `x` va verso sud e `d` verso ovest: **est = -d, nord = -x**.
- La sterrata passa a 72 m dal centro e gira attorno all'angolo di maestrale: lì la cava è tagliata a scalini (`STRADA`, copiata da `strade.json`).
  Se la strada si sposta, si aggiorna `STRADA` e si rilancia.
- Per ritracciare `sp_cava` da capo si toglie prima il luogo da `world.json` e poi lo si rimette: la sua `clearArea` conta come ostacolo.
- Il terreno attorno è piatto (74,5-75 m): la cava non è scavata sotto la campagna, sta a terra con l'argine degli scarti attorno. Così non servono `scavo`
  né quote speciali, e i personaggi delle missioni nascono alla quota giusta.

## Spazio che serve alle missioni
Cinque missioni (`c1_01`, `c2_03`, `c2_04`, `c2_05`, `c4_05`) usano punti a tanti metri dal centro. Il piazzale lì è piano e vuoto (`LIBERI`), e la ricetta
avvisa se un blocco ci finisce dentro. In `c4_05` chi scappa va verso (-60, 40) in est e nord: è il passaggio laterale `FUGA`, largo 10 m.
Se si cambiano gli `offset` delle missioni bisogna aggiornare `LIBERI` e `FUGA`.

## Si va a piedi
Piazzale, prima rampa (2,5 m), primo gradone, seconda rampa (5 m), secondo gradone, scala scavata, cima (8 m). Le tre gallerie sono unite in fondo.

## Controllato
- Collisioni contro modello, facce al rovescio, corridoi di ingresso e fuga, camminata fino in cima. **Non provata in gioco.**
