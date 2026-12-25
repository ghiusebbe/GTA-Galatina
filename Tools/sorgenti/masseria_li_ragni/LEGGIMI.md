# Masseria Li Ragni (`masseria_li_ragni`)

Luogo inventato: nessuna masseria vera è stata copiata, e nessuna persona o famiglia vera. Fuori è quella di prima (stesso posto, stesso ingombro al centimetro); adesso gli archi sono aperti, la scala esterna si sale davvero e dentro si gira a piedi.

| Stanza | Cosa c'è |
|---|---|
| Salone delle feste | quattro campate con volte a stella (costole, rosone in chiave) e lampadari a ruota di carro; guida rossa coi petali fino al tavolo degli sposi, sotto l'arco di luminarie, con ghirlande, candelabri e le iniziali G e M; quattro tavoli tondi (SULE, MARE, IENTU, PIZZICA) apparecchiati per sei, con centrotavola di rose e olivo, bomboniere e sedie col fiocco; torta a cinque piani con la cascata di rose; buffet coi cartellini (pittule, rustici, frise, taralli), piramide di coppe, rosato in ghiaccio, cassetta delle buste; angolo della banda (tre bandisti e il capobanda) con microfono e organetto. Alle pareti maioliche con la masseria, piatti dipinti, tamburelli coi nastri, pumi; ai pilastri le lanterne. La porta della cucina è finta |
| Cantina | volta a botte di tufo, macina, botti, scaffale di vino e rosato, tavolo d'assaggio; in fondo il deposito della ditta: slot TARANTA D'ORO «guaste», pannelli di luminarie, casse di fuochi, mortai |
| Studio di Scrascia (di sopra) | scrivania col ragno, mappa delle feste coi fili che partono tutti da qui, registro, cassaforte, quattro telecamere, librerie di faldoni, foto con Lido Junior, tarantola nella teca. La porta interna è finta |

- **Modello**: `Modelli/masseria_li_ragni.py` (prima stava in `Modelli/monumenti.py`); mobili e attrezzi vengono anche da `Modelli/interni.py`, tavole e fiori da `Modelli/nozze.py`.
- **Dettagli legati alla storia**: la ditta delle feste fa da copertura al clan, quindi niente è nascosto: slot, fuochi, mappa e registro sono in vista. Gli sposi del cartello, Giulia e Marco, sono inventati, e i tavoli hanno nomi in dialetto.
- **Foto alle pareti** (`foto/`): scattate da `Tools/foto_interni.py` ai personaggi del gioco. I quattro riquadri delle telecamere (`cam_*.png`) sono riprese del modello stesso.
- **Gente e lampade**: campo `interno` del luogo in `world.json` (`Scripts/World/Interno.cs`). Le stanze sono tre, anche a quote diverse, e si accendono le quattro lampade più vicine. `vuoto` elenca le missioni in cui dentro non c'è nessuno (la notte dei fuochi, il finale, il furto dell'auto). La facciata è a `z` = −`d`.

Per rifarla da capo:

```bash
git lfs pull --include="Modelli/masseria_li_ragni.blend,Modelli/props/**"       # solo in cloud
blender -b --python Tools/foto_interni.py -- masseria_li_ragni          # solo se cambiano le foto (servono gli FBX dei personaggi)
python3 Tools/figure_interni.py masseria
blender -b Modelli/masseria_li_ragni.blend --python Modelli/masseria_li_ragni.py      # "-- bozza" = svelto, senza togliere le facce nascoste
blender -b Modelli/masseria_li_ragni.blend --python Tools/blender_landmark.py -- esporta
blender -b Modelli/masseria_li_ragni.blend --python Tools/anteprima_modello.py -- --scatto dentro.png 0.0,1.9,-12.3 -0.6,1.35,-17.5 16 1000,620 interno
```

Riprese delle telecamere (prima dei disegni, con la stessa opzione `--scatto`, 232 x 176, `interno bozza`):

| Riquadro | da | verso | lente |
|---|---|---|---|
| cortile | 6.6,4.4,0.4 | -2.0,1.0,-9.0 | 15 |
| cancello | 0.2,4.6,-7.5 | 0.0,1.4,4.0 | 15 |
| salone | 0.0,3.0,-12.4 | 0.0,0.9,-17.6 | 17 |
| cantina | 9.9,3.4,-11.2 | 9.9,0.7,-3.5 | 20 |
