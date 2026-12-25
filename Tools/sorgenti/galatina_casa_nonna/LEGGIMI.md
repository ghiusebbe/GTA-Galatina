# Casa di nonna Tetta, Galatina (`galatina_casa_nonna`)

Luogo inventato: nessuna casa vera è stata copiata. Fuori è quella di prima (casa a corte bianca, 11,2 x 8,8 m, stesso posto e stesso ingombro); dentro si gira tutta a piedi.

| Stanza | Cosa c'è |
|---|---|
| Cucina | volta a stella, cementine, camino col fuoco e le pignate, fucile del nonno sopra la cappa, tavola apparecchiata per due, pila di pietra, fornelli, piattaia, cristalliera, televisore e poltrona, foto di famiglia |
| Dispensa | vasetti di salsa e sottoli, capasoni, damigiane, trecce appese, scala degli ulivi; per terra la chianca con l'anello, dove nell'atto 4 sta la cassa |
| Scala | dritta, 24 gradini da 17,5 cm, larga un metro, col finestrino sulla corte |
| Camera della nonna | letto di ferro col copriletto all'uncinetto, comò con lo specchio, armadio, macchina da cucire. **Ci si passa per forza** per andare da Uccio: rientrare tardi senza farsi sentire è impossibile |
| Camera di Uccio | com'era dieci anni fa: letto, manifesto e sciarpa del Galatina, trofei, stereo, armadio aperto, scrivania; la valigia non è ancora disfatta. Porta aperta sul balcone |

- **Modello**: `Modelli/galatina_casa_nonna.py`, coi mobili e gli attrezzi di `Modelli/interni.py`. Il comignolo sul tetto sta sopra il camino vero, e la canna attraversa la camera di Uccio.
- **Foto alle pareti** (`foto/`): scattate da `Tools/foto_interni.py` ai personaggi del gioco. Nelle nozze il nonno da giovane ha la faccia di Uccio, apposta.
- **Dettagli legati alla storia**: la pendola segna le sette e dodici (il borsone sparisce alle diciannove e undici), sul calendario è cerchiato il 29 giugno, sul quaderno dei conti c'è la riga "Uccio 500.000".
- **Dialetto**: *viernu* e *oju* sono le forme di Galatina (Rohlfs); *purpette* è da confermare.
- **Gente e lampade**: campo `interno` del luogo in `world.json` (`Scripts/World/Interno.cs`). La facciata sta mezzo metro davanti al punto del luogo: `z` = −`d` − 0,5. Le persone possono stare solo al piano terra (il campo ha un pavimento solo).
- La corte resta chiusa dal cancello, come prima.

Per rifarla da capo:

```bash
blender -b --python Tools/foto_interni.py -- galatina_casa_nonna          # solo se cambiano le foto (servono gli FBX dei personaggi: git lfs pull)
python3 Tools/figure_interni.py nonna
blender -b Modelli/galatina_casa_nonna.blend --python Modelli/galatina_casa_nonna.py      # "-- bozza" = svelto, senza togliere le facce nascoste
blender -b Modelli/galatina_casa_nonna.blend --python Tools/blender_landmark.py -- esporta
blender -b Modelli/galatina_casa_nonna.blend --python Tools/anteprima_modello.py -- --scatto dentro.png -2.6,1.85,-0.7 -1.9,1.35,-4.6 17 900,560 interno
```
