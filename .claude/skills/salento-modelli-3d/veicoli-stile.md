# Veicoli: lo stile di riferimento (serie "Low poly model" di Daniel Zhabotinsky)

Deciso dall'utente (dic 2026): **tutti i mezzi devono somigliare a questi**. Il riferimento della famiglia
"veicoli" è la `406` (Milano '95). Sei sono già nel gioco, presi da Sketchfab (CC-BY 4.0):
`406` Milano '95, `414` Gazzella (dall'Interceptor), `466` Asti Stradale '89, `566` Sanremo '70,
`422` Nevada Special '92, `588` furgone della pasticceria, `416` ambulanza 118, `462` Vespetta (scooter di un altro autore). Gli zip originali sono in `Modelli/veicoli_esterni/`.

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
  portiere e cofano, 112 dietro, lampeggiante moderno basso preso da Sketchfab (`lampeggiante_lowpoly.zip`, estremità rifatte
  in calotte blu `LenteSx`/`LenteDx` che il gioco fa lampeggiare **solo blu**), niente rastrelliere o luci rosse all'americana. Mai lampeggianti a cubetti.
- **Ambulanza 118** (416): bianca, la livrea americana dipinta nella texture si toglie con `"pulisci"` (rettangoli UV
  da lasciare stare, es. i dettagli delle porte); banda arancio fluorescente con riga blu, EMERGENZA SANITARIA,
  118 blu sul vano, AMBULANZA **a specchio** sul cofano; barra blu come la Gazzella.
- **Polizia** (415): materiale `azzurro_ps`, banda bianca con filo rosso sotto e POLIZIA blu, 113 dietro, POLIZIA
  bianco sul cofano, barra blu. **Taxi Lecce** (420): `bianco_auto`, TAXI / COMUNE DI LECCE / numero sulle portiere,
  insegna TAXI sul tetto (`"insegna_taxi"`: scatoletta `Mod_Insegna`, materiale `fanale_taxi`, scritta davanti e dietro).
  `Core/Looks.cs` conosce già i materiali fissi `blu_cc`, `azzurro_ps`, `giallo_taxi`, `bianco_auto`.
- **Moto e scooter** (`"ruote": 2`, es. 462 da "Old Scooter" di Nadia Ribitis, altro autore): le ruote sono pezzi staccati
  dentro una mesh sola. Lo script trova le due gomme a terra, raddrizza il modello sulla linea fra le gomme (il
  gioco tiene le ruote delle moto sull'asse, `Car.cs`), mette il perno al centro della gomma, toglie il cavalletto
  abbassato e crea `Ruota1`/`Ruota3` vuoti sugli stessi centri (Car vuole 4 ruote).
- Altri campi del JSON: senza `"muso"` lo capisce dai nomi delle ruote FL/RL; le ruote si raggruppano per posizione
  (l'ambulanza ha due ruote chiamate "RL"); `"togli"` guarda anche i nomi dei materiali; `"materiali"` dà un nome
  fisso (non ricolorato) a un materiale del modello; `"texture_px"` per un modello con un atlante solo (scooter: 512).
- **Livree belle: le dipinge Nano Banana** (deciso con l'utente, dic 2026; le scritte fatte col nostro font gli
  sembravano "orribili"). `blender -b --python Tools/livree_viste.py -- <cartella> <id>...` fa le viste piatte
  (fianco sinistro, destro, dall'alto, 200 px/m) e un foglio unico: l'utente lo dà a Nano Banana chiedendo di
  dipingere la livrea **senza spostare niente**, poi `python3 Tools/livree_ritaglia.py <cartella> <foglio_dipinto>`
  ritaglia e rimette a misura ogni vista (`Modelli/veicoli_esterni/dipinto_<id>_*.png`). Nel JSON:
  `"livrea": {"materiale": ..., "dipinto": "veicoli_esterni/dipinto_<id>", "retro": [rgb]}`: ogni faccia di
  carrozzeria prende i colori dalla vista verso cui guarda; muso e coda il colore pieno `retro`.
  Fatti così: Gazzella 414, Pantera 415, ambulanza 416, taxi 420. Manda all'utente **un file solo**, non dodici.
- `Modelli/veicoli.py` salta gli id che stanno in `veicoli_esterni.json`.
- Crediti: `Modelli/veicoli_esterni/LEGGIMI.md` e `README.md` (CC-BY: il nome dell'autore va nei crediti).

## Fare un mezzo nuovo nello stesso stile (senza Sketchfab)

1. Proporzioni da un'auto vera dell'epoca (misure di catalogo), nome storpiato in `veicoli.json`.
2. Carrozzeria tinta unita `vernice`, 1.500-2.800 triangoli, dettagli modellati (solchi delle portiere,
   prese d'aria), cofano e paraurti come pezzi separati, paraurti interni scuri.
3. Fari, fanali, interni, sotto e ruote **con le texture prese dagli atlanti delle auto già importate**
   (stessi materiali `fanale`, `interni`, `plastica_sotto`, `gomma`): così il mezzo nuovo è della stessa famiglia.
4. Foglio di confronto con la `406` e i vicini (`coerenza.md`) prima di dire "fatto".

La serie intera (60 auto, quasi tutte americane) si elenca con l'API di Sketchfab (`/v3/search?type=models&user=DanielZhabotinsky`,
token salvato dall'utente per api.sketchfab.com). Per ogni mezzo del gioco si sceglie quella con forma ed epoca più vicine
all'auto italiana vera (es. Kiri '86 per la Prisma, Tozzo '98 per la 156, LCT 3000 per il Daily), con la sua lunghezza vera;
le auto da poliziotti, taxi e camion americani si lasciano stare. Elenco di cosa sostituisce cosa: `Modelli/veicoli_esterni/LEGGIMI.md`.

Se l'utente trova un altro modello della stessa serie, va solo aggiunto a `veicoli_esterni.json` (id, zip, muso,
lunghezza) e controllato in anteprima: le regole sui nomi dei pezzi funzionano già per tutta la serie.

## Sportelli apribili (`"sportelli": true`)

- `sportelli()` in `Modelli/veicoli_esterni.py` ritaglia gli sportelli davanti seguendo i vetri laterali del modello
  (Glass_Driver / Glass_Passanger): tagli dritti, pannello interno scuro, cerniera davanti, vetro figlio dello sportello.
  Provato su tutta la serie (dic 2026): va bene quasi ovunque; sui modelli senza vetri separati (422, 588) non fa
  niente; sulla Campagnola 400 viene male ed è spento.
- Dopo aver spostato l'oggetto porta serve `view_layer.update()`, altrimenti la livrea dipinta finisce storta sullo sportello.
- Il gioco apre solo i due davanti (`CarParts`: Porta0 guida, Porta1 passeggero).

## Material System della serie

`Modelli/veicoli_esterni/low_poly_car_material_system.zip` (licenza Sketchfab Standard, non CC-BY): le texture comuni
(UCB_*, gomme, targhe, stemmi, interni) e circa 60 cerchi. Si usa per fare veicoli nostri nello stesso stile o
cambiare i cerchi. `Modelli/veicoli_serie.py` prende la forma da `Modelli/veicoli.py` (che poi salta quell'id) e ci
mette sopra un cerchio della raccolta (stessa misura della ruota nostra, disegno verso fuori) e fari/fanalini ritagliati
da UCB_Lights_and_Glass (tabella RITAGLI, pixel su 2048). Primo veicolo: l'Apetta 600, con `fessure` (linea scura di 7 mm lungo il bordo della pelle degli sportelli, dentro il pezzo Porta) e `griglia` (lamelle di UCB_BOTTOM_GT appoggiate sul muso con raggi sulla Scocca). Niente Pillow: gira anche sul PC
dell'utente col Python di Blender. Sportelli spenti anche su 403 (Smart) e 423 (Bokaroo): vengono male.
