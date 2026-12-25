# Bar Sport, Galatina (`galatina_bar`)

Luogo inventato: nessun bar vero è stato copiato. Fuori è quello di prima (stesso ingombro, 12 x 9 m), dentro è un bar di paese degli anni Settanta rimasto com'era.

- **Modello**: `Modelli/galatina_bar.py`, coi mobili e gli attrezzi di `Modelli/interni.py` (da riusare per gli altri interni).
- **Foto alle pareti** (`foto/`): scattate da `Tools/foto_interni.py` ai personaggi del gioco messi in posa. Niente persone vere e niente foto prese da internet.
- **Scritte, cornici, listino, giochi**: `python3 Tools/figure_interni.py bar` li disegna, li mette in tre fogli da 256 px (`Modelli/textures/bar_*.png`) e segna dove stanno in `figure.json`.
- **Colori della squadra**: bianco e nero con la stella. Lo dicono il comunicato delle maglie nuove
  ([dp24.it](https://www.dp24.it/eccellenza-puglia/galatina-anteprima-nuove-maglie-prossima-stagione/)), la maglia 1965-66
  ([footballkitarchive.com](https://www.footballkitarchive.com/galatina-1965-66-home-kit-534708/)) e l'utente, che è del posto: maglia bianca con la stella nera, o viceversa.
  Il disegno preciso della stella è di fantasia, e così "Galatina F.C.", le date e le partite.
- **Gente, lampade, bancone e tavolo**: campo `interno` del luogo in `world.json` (`Scripts/World/Interno.cs`). La facciata sta mezzo metro davanti al punto del luogo: `z` = −`d` − 0,5.

Per rifarlo da capo:

```bash
blender -b --python Tools/foto_interni.py -- galatina_bar            # solo se cambiano le foto (servono gli FBX dei personaggi: git lfs pull)
python3 Tools/figure_interni.py bar
blender -b Modelli/galatina_bar.blend --python Modelli/galatina_bar.py      # "-- bozza" = svelto, senza togliere le facce nascoste
blender -b Modelli/galatina_bar.blend --python Tools/blender_landmark.py -- esporta
blender -b Modelli/galatina_bar.blend --python Tools/anteprima_modello.py -- --scatto dentro.png 1.2,1.75,-0.8 -2.2,1.35,-4.6 18 900,560 interno
```
