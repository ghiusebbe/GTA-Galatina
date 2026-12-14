# Veicoli: lo stile di riferimento (serie "Low poly model" di Daniel Zhabotinsky)

Deciso dall'utente (dic 2026): **tutti i mezzi devono somigliare a questi**. Il riferimento della famiglia
"veicoli" è la `406` (Milano '95). Sei sono già nel gioco, presi da Sketchfab (CC-BY 4.0):
`406` Milano '95, `414` Gazzella (dall'Interceptor), `466` Asti Stradale '89, `566` Sanremo '70,
`422` Nevada Special '92, `588` furgone della pasticceria. Gli zip originali sono in `Modelli/veicoli_esterni/`.

## Com'è fatta un'auto di questa serie (studiata dai file glTF)

- **Pezzi separati e nominati** (~30): `Body`, `Hood`, `Bumper_Front/Rear` + `_Inner` scuro, `Bottom` (sotto, vano
  motore, griglie), `Suspension`, `Interior`, `Steering_Wheel`, `Headlights` + `Headlights_Glass`, `Brakelights`,
  `Reverse`, `Blinkers`, `Taillights_Glass`, `Windshield`, `Glass_Rear`, `Glass_Driver/Passenger`, `Glass`,
  `Numberplates_Front/Rear`, `Body_Badges`, `Wheel_FL/FR/RL/RR` + `Caliper`, varianti (`Kit`, `Trim`, `Spoiler`).
  Le portiere **non** sono staccate (le auto non le aprono); il Nevada ha cofano e sponda con il perno.
- **Carrozzeria senza texture**: un materiale tinta unita, lucido. I dettagli (linee delle portiere, prese d'aria,
  modanature) sono **nella geometria**, con normali morbide e spigoli vivi solo dove serve.
- **Triangoli**: carrozzeria 1.500-2.800, ogni ruota 900-1.150, interni 700-3.700, sotto 3.600-6.000;
  in tutto 13.000-26.000. Il Nevada "retro" ne ha 3.300 in tutto, con texture un po' più dipinte.
- **Atlanti condivisi da tutta la serie**: `UCB_Lights_and_Glass` (fari, fanali, frecce, catarifrangenti),
  `UCB_Interiors_2` (cruscotto, sedili), `UCB_BOTTOM` (plastica nera, griglie, telaio), `RB1c_Tire` (gomma, cerchio,
  pinza), `Numberplates`. È questo che rende **coerenti** auto diverse: stessi fari, stessi interni, stesse gomme.
- **Proporzioni vere** (misure di auto reali degli anni '70-'90), ruote grandi e ben riempite nei passaruota,
  vetri scuri quasi neri, fari con riflettore disegnato.

## Come si mettono nel gioco

`Modelli/veicoli_esterni.py` + `Modelli/veicoli_esterni.json` (dati prima del codice):

```bash
"$B" -b --python Modelli/veicoli_esterni.py -- 406           # rifà Veicoli/406.fbx
"$B" -b --python Modelli/veicoli_esterni.py -- anteprima     # Docs/Salento/veicoli_esterni.png
python3 Tools/genera_livree.py                               # (cloud) disegni delle livree in Modelli/veicoli_esterni/
```

- **Dopo ogni rifacimento, in Unity: menu `Salento > Veicoli: estrai le texture dai modelli`.** Unity non usa le immagini chiuse
  nell'FBX: senza questo passo in gioco spariscono livree, cerchi, griglie e targhe, anche se l'anteprima di Blender è perfetta.
  Le immagini finiscono in `Assets/Salento/Modelli/TextureVeicoli/<id>/`. Controlla con una foto **in gioco**.
- Rinomina i pezzi come li cerca il gioco: `Ruota0..3` (0 davanti sinistra; origine al centro), `Vetro_*`
  (si crepano), `ParaurtiAnt/Post`, `FariAnt/Post` (materiali `fanal*` che si spengono), `Mod_Spoiler`,
  `Mod_Lampeggiante` (la Gazzella in inseguimento lo nasconde e mette la barra che lampeggia).
- Materiali coi nomi del gioco: la carrozzeria è `vernice` (bianca: `Looks.Tint` le dà il colore); le livree fisse
  sono `blu_cc` (carabinieri) e `bianco_auto` (furgone), che il traffico non ricolora.
- Texture ridotte a 256 px. **Non semplificare carrozzeria, paraurti, fanali e specchietti**: il Decimate li rovina
  (ruote a spigoli, specchietti a punta, deciso dopo che l'utente l'ha visto). Si semplificano solo ruote (poco),
  interni e sotto (budget nel JSON).
- Via stemmi e scritte del modello (marchi inventati, bandiere, "POLICE", scritte in francese, paraurti a spinta
  americano); targhe italiane disegnate dallo script.
- **Livree (carabinieri, furgoni con scritte)**: questi modelli usano lo stesso pezzo di texture per più parti
  (i due fianchi del furgone, kit e carrozzeria della Milano): scritte disegnate nella texture escono doppie, storte
  o a specchio (l'utente l'ha visto). Quindi: fondo in tinta unita, tetto bianco come materiale `bianco_auto` sulle
  facce del tetto, righe e scritte su una **pellicola** (copia dei triangoli staccata di 3 mm, UV sue) dai disegni
  in metri di `Tools/genera_livree.py` (fianco sinistro, fianco destro col muso a destra, cofano).
- **Gazzella uguale a quella vera**: blu notte, tetto bianco, banda rossa lungo il fianco, CARABINIERI bianco su
  portiere e cofano, 112 dietro, barra blu sottile arrotondata (calotte `LenteSx`/`LenteDx` che il gioco fa
  lampeggiare **solo blu**), niente rastrelliere o luci rosse all'americana. Mai lampeggianti a cubetti.
- `Modelli/veicoli.py` salta gli id che stanno in `veicoli_esterni.json`.
- Crediti: `Modelli/veicoli_esterni/LEGGIMI.md` e `README.md` (CC-BY: il nome dell'autore va nei crediti).

## Fare un mezzo nuovo nello stesso stile (senza Sketchfab)

1. Proporzioni da un'auto vera dell'epoca (misure di catalogo), nome storpiato in `veicoli.json`.
2. Carrozzeria tinta unita `vernice`, 1.500-2.800 triangoli, dettagli modellati (solchi delle portiere,
   prese d'aria), cofano e paraurti come pezzi separati, paraurti interni scuri.
3. Fari, fanali, interni, sotto e ruote **con le texture prese dagli atlanti delle auto già importate**
   (stessi materiali `fanale`, `interni`, `plastica_sotto`, `gomma`): così il mezzo nuovo è della stessa famiglia.
4. Foglio di confronto con la `406` e i vicini (`coerenza.md`) prima di dire "fatto".

Se l'utente trova un altro modello della stessa serie, va solo aggiunto a `veicoli_esterni.json` (id, zip, muso,
lunghezza) e controllato in anteprima: le regole sui nomi dei pezzi funzionano già per tutta la serie.
