# Pasticceria De Paolis, Galatina (`galatina_pasticceria`)

Luogo inventato: nessun locale vero è stato copiato. Fuori è quella di prima (stesso posto, stesso ingombro: 12 x 9 m); dentro si gira a piedi.

| Stanza | Cosa c'è |
|---|---|
| Negozio | volta a padiglione coi lampadari, boiserie color crema, marmette ottagone; torta nuziale e pasta reale nelle due vetrine sulla strada; banco di marmo con la parte a vetri (pasticciotti, fruttoni, bocche di dama, cannoli), cassa a manovella, scaffale coi confetti e i rosoli, frigo delle torte, un tavolino |
| Laboratorio | forno a legna del 1961 acceso, forno elettrico a tre camere, carrello delle teglie, frigorifero, scaffale, sacchi, lavello, impastatrice, carrello delle ordinazioni; in mezzo il tavolo di marmo. La porta sul vicolo è finta |

- **Modello**: `Modelli/galatina_pasticceria.py`. La facciata è `facciata()` di `Modelli/galatina_bar.py`, con altri colori; mobili e attrezzi vengono da `Modelli/interni.py`.
- **Dettagli legati alla storia**: il cartone sul vetro rotto (missione "Pasticciotti": «Nienti. Ventu.»); sul tavolo del laboratorio le stecche di sigarette sotto i pasticciotti, e negli scatoloni con scritto MANDORLE altre stecche; sul banco il quaderno dei crediti, una pagina intera di Gino. La marca LEVANTE è inventata.
- **Foto alle pareti** (`foto/`): scattate da `Tools/foto_interni.py` ai personaggi del gioco. Quella del 1961 ha la faccia di Uccio, apposta, come il nonno nelle nozze di casa di nonna Tetta.
- **Dialetto**: *giurnu* e *fatìa* sono le forme di Galatina.
- **Gente, lampade e banco**: campo `interno` del luogo in `world.json` (`Scripts/World/Interno.cs`). La facciata sta mezzo metro davanti al punto del luogo: `z` = −`d` − 0,5. Quando una missione mette Cosimo fuori, il banco resta vuoto da solo.

Per rifarla da capo:

```bash
blender -b --python Tools/foto_interni.py -- galatina_pasticceria          # solo se cambiano le foto (servono gli FBX dei personaggi: git lfs pull)
python3 Tools/figure_interni.py pasticceria
blender -b Modelli/galatina_pasticceria.blend --python Modelli/galatina_pasticceria.py      # "-- bozza" = svelto, senza togliere le facce nascoste
blender -b Modelli/galatina_pasticceria.blend --python Tools/blender_landmark.py -- esporta
blender -b Modelli/galatina_pasticceria.blend --python Tools/anteprima_modello.py -- --scatto dentro.png 0.2,1.85,-0.7 -1.6,1.35,-4.3 17 900,560 interno
```
