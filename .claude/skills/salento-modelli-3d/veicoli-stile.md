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
  Le portiere **non** sono staccate: le taglia `Modelli/sportelli.py` (vedi `sportelli.md`); il Nevada ha cofano e sponda con il perno.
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
- **Poi rifai la versione da lontano**: `blender -b --python Tools/veicoli_lontani.py -- <id>` (anche nel cloud, senza id fa solo
  quelli cambiati). Oltre i 40 m il gioco mostra quella (`Resources/Salento/VeicoliLontani/<id>.bytes`): se resta vecchia, da
  lontano si vede un'altra auto. `Tools/validate_salento.py` avvisa. Per guardarla accanto all'auto intera, a 40 m e con le
  720 righe del gioco: `... veicoli_lontani.py -- anteprima <png> 40 <id>...`.
- **Poi rifai i pezzi dell'officina** (solo auto e Ape): `blender -b --python Tools/modifiche_veicoli.py -- <id>`. Alettoni, motori a vista,
  strisce e passaruota sono misurati sulla carrozzeria: su un modello cambiato restano sospesi o affondano. Il validatore avvisa.
  Per guardarli: `... modifiche_veicoli.py -- anteprima <png> <id> SpoilerAlto,MotoreV8 davanti 0.7,0.1,0.1`. Un mezzo nuovo di carabinieri,
  polizia, vigili del fuoco, ambulanza o taxi va fra le `vietate` di `modifiche.json`: non si modificano (chiesto dall'utente).
- **Poi la targa e lo stemma**: `blender -b --python Tools/posa_targhe.py -- <id>` e poi `blender -b --python Tools/posa_stemmi.py`;
  guarda la foto con `... posa_targhe.py -- anteprima <png> <id>`. Le targhe le monta il gioco (`Core/Targhe.cs`, tipo nel campo `targa`
  di `veicoli.json`): quella del modello viene nascosta se è l'oggetto `Targhe` o un materiale `targa*`. Se invece è dipinta nella
  texture, il punto da coprire va scritto in `DIPINTE` dentro `posa_targhe.py`. L'ordine è targa, stemma, versione da lontano. Dettagli in
  `Docs/Salento/MODELLI.md`, "Targhe dei veicoli".
- Rinomina i pezzi come li cerca il gioco: `Ruota0..3` (0 davanti sinistra; origine al centro), `Vetro_*`
  (si crepano), `ParaurtiAnt/Post`, `FariAnt/Post` (materiali `fanal*` che si spengono), `Mod_Spoiler`,
  `Mod_Lampeggiante` (la Gazzella in inseguimento lo nasconde e mette la barra che lampeggia).
- Materiali coi nomi del gioco: la carrozzeria è `vernice` (bianca: `Looks.Tint` le dà il colore); le livree fisse
  sono `blu_cc` (carabinieri) e `bianco_auto` (furgone), che il traffico non ricolora.
- Texture ridotte a 256 px. **Non semplificare carrozzeria, paraurti, fanali e specchietti**: il Decimate li rovina
  (ruote a spigoli, specchietti a punta, deciso dopo che l'utente l'ha visto). Si semplificano solo ruote (poco),
  interni e sotto (budget nel JSON).
- Via stemmi e scritte del modello (marchi inventati, bandiere, "POLICE", scritte in francese, paraurti a spinta
  americano); la targa va lasciata al suo posto (oggetto `Targhe`): serve a sapere dove montare quella italiana.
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
- **Moto nuove: `Modelli/moto.py`** (voci con `"moto": {...}`: 461, 521, 463, 586, 468, 522, 581, 448 e il quad 471). Le moto
  scaricate sono di autori diversi: il modulo le porta allo stesso stile leggendo i colori dalla texture e dando a ogni faccia
  un materiale del gioco (niente texture finali), trova e raddrizza le ruote, gira o toglie le facce (Unity non mostra il retro),
  resta nei triangoli del `budget`. I campi sono spiegati in cima al file. Cosa si è imparato:
  - la zip si alleggerisce prima con `Tools/zip_leggero.py` (le texture 4K servono solo a leggere i colori);
  - scritte e stemmi: `macchie` le assorbe nel colore attorno, `togli`/`togli_zona` levano i pezzi, `facce_zona` ricopre un punto;
    si controlla anche la targa vecchia e il retro dello scudo;
  - muso verso -Y **guardando dov'è il manubrio**: la Vespetta 462 è stata per giorni al contrario perché da ferma non si nota;
  - chi guida: ogni moto ha in `veicoli.json` il posto `"seat"` (y = sella - 0,49; z = 0,33 - distanza della seduta dietro al
    centro: la clip tiene le anche 33 cm dietro all'origine del personaggio e Unity **non** le ricentra) e la manopola destra
    `"manubrio"` (capo interno e capo esterno, letti sui vertici della gomma nell'FBX; Unity x = -Blender x, z = -Blender y).
    Terza misura, `"pedane"`: il punto **sopra** la pedana destra dove poggia la pianta (a metà della gomma, x abbastanza in fuori
    che il piede, largo 10 cm, non entri nel carter). Tre numeri se la sinistra è allo specchio, sei se è diversa (pedali del
    Ciaone, una avanti e una dietro); su scooter e quad è il piano della pedana. Se il modello non ha pedane si aggiungono con
    `"aggiunte": ["scatola", ...]` in `veicoli_esterni.json` (come la 461), se no i piedi poggiano sul niente.
    `Core/ManiManubrio.cs` china il busto, piega braccia e gambe e chiude le dita; con le pedane molto indietro (sportive) alza
    il tallone da solo. Prima di dire "fatto":
    `blender -b --python Tools/pilota_moto.py -- <uscita.png> --viste fianco,tre,sinistra,mano,piede,piede_s,piedi <id>`, con
    almeno due personaggi (`--chi folla_donna_01`); braccia distese oltre 0,99 = sella troppo indietro; ginocchia dentro il
    serbatoio o la carena = `"gambe"` (di solito 4-14 gradi).
    Se si cambia la posa in C# si cambia anche lo script: devono dare la stessa cosa;
  - sterzo storto nel modello (462, girato di 12 gradi sul cavalletto): campo `"sterzo"` in `veicoli_esterni.json`, con una zona
    per la ruota (asse verticale) e una per il manubrio (asse inclinato), se no la ruota resta piegata di lato. In `moto.py`
    (461) basta una zona sola: il davanti gira finché l'asse della ruota è orizzontale e si centra **sulla gomma**, non
    sull'ingombro (il manubrio non è simmetrico: la ruota era rimasta 5 cm di lato). Si controlla guardando la moto **di fronte**:
    centro della gomma uguale in alto e in basso, manopole alla stessa altezza; poi si rimisura `"manubrio"`;
  - marchi veri dentro una texture dipinta: campo `"cancella"` (rettangoli in pixel, riempiti col colore attorno);
  - moto fatte da noi (481, 523 e, con `"quad": true`, il trattore 531, `Modelli/officina/` con `kit_moto.py`, metodo in `salento-veicolo-da-disegni/moto-dalle-foto.md`): campo
    `"nostra": true`, che salta colori, scala e raddrizzamento e toglie solo le facce che non si vedono da nessun punto;
  - in gioco (`Car.cs`) ruote e pilota piegano con la moto; il quad (ruote distanti più di 30 cm) tiene la sua carreggiata e non piega.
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
- Crediti: `Modelli/veicoli_esterni/LEGGIMI.md` e `Docs/Salento/CREDITI.md` (CC-BY: il nome dell'autore va nei crediti).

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
lunghezza) e controllato in anteprima: le regole sui nomi dei pezzi funzionano già per tutta la serie. Poi la linea degli
sportelli (`sportelli.md`).

## Sportelli e fari che si aprono

- **Sportelli davanti** (`Porta0` guida, `Porta1` passeggero): linea in `Modelli/sportelli.json`, taglio con spessore,
  battuta e cerniera in `Modelli/sportelli.py`. Metodo, comandi e controlli in `sportelli.md`: leggilo prima di
  toccare una portiera o di aggiungere un'auto. Un'auto senza linea resta con gli sportelli chiusi.
- **Fari a scomparsa**: pezzi `Popup_*` (o i coperchi mandati a `"Faro"` con `"pezzi"`) diventano `Faro0` / `Faro1` col perno sul
  bordo dietro; `CarParts` li alza di 38° con le luci. Se il modello ha solo i coperchi, `"fari_scomparsa"` aggiunge la
  cassetta coi fari (413). I 38° stanno in `LampAngle` (C#) e `FARO_ALZATO` (convertitore e ricetta): vanno cambiati insieme.

## Material System della serie

`Modelli/veicoli_esterni/low_poly_car_material_system.zip` (licenza Sketchfab Standard, non CC-BY): le texture comuni
(UCB_*, gomme, targhe, stemmi, interni) e circa 60 cerchi. Si usa per fare veicoli nostri nello stesso stile o
cambiare i cerchi.

## Officina: veicoli nostri nel formato della serie (`Modelli/officina/`)

Metodo per fare un veicolo da zero che stia accanto alla serie (primo: l'Ape 50, voce 600):
1. Una **ricetta** (`Modelli/officina/<nome>.py`) usa `kit.py`: `Officina(nome)` carica il material system, poi
   la carrozzeria si fa a **fette orizzontali** (`rettangolo_tondo` + `guscio_a_fette`, misure in tabelle
   `[(z, valore)]` lette con `interpola`), i finestrini con tagli dritti (`taglia`) e `apri_finestra` (vetro +
   guarnizione), la parete interna con `parete_interna`; fari e fanali sono dischi/scatole con le UV su un
   ritaglio di UCB_Lights_and_Glass (`LUCI`, `rett_luce`); le ruote sono cerchi della raccolta (`ruota`).
2. I pezzi hanno i **nomi della serie** (Body, Glass_Driver/Glass_Passanger, Windshield, Glass_Rear,
   Headlights, Taillights, Numberplate_*, Interior*, Bottom*/Suspension*, *Trim*, Wheel_FL/RL/RR): il
   convertitore li riconosce da solo. La vernice è `<nome>_Bodymat` (bianca), le luci `<nome>_Lights`
   (diventano "fanale" con la texture); fessure e maniglie vanno sul punto nero `UV_SCURO` di UCB_GenMaskTrim.
3. La ricetta finisce con `off.consegna()`: lanciata con `-- <cartella>` è una prova (salva lì `.blend`,
   triangoli e zip, da guardare con `Tools/officina_viste.py`); senza, scrive
   `Modelli/veicoli_esterni/<nome>_officina.zip` (le ricette vecchie chiamano `esporta_zip`). La voce in
   `veicoli_esterni.json` ha
   `"autore": "GTA-Galatina"` e passa da `veicoli_esterni.py` come un modello scaricato (sportelli, targa,
   budget, texture a 256 px). Opzioni nate qui: `"ruote": 3` (Ape: davanti Ruota0, Ruota1 vuoto). La linea
   degli sportelli va in `Modelli/sportelli.json` (`sportelli.md`).
4. **Da un disegno in proiezione ortogonale**: l'utente vuole il modello *uguale* alle viste e a ogni linea del
   disegno, non "ispirato". Il procedimento completo (riferimenti da internet, calibrazione con
   `Tools/tavola_disegno.py`, linee tracciate, metodo per le auto a sezioni, banco di prova) è nella skill
   `salento-veicolo-da-disegni`. Qui sotto il metodo ad anelli, valido per i **mezzi squadrati** (Ape, furgoni):
   per le auto tondeggianti non funziona (599 bocciata).
   Per l'Ape: `Tools/sagome_da_proiezioni.py` riempie le viste, toglie ruote, cassone e specchietti
   (restano pezzi a sé) e scrive il contorno di ogni vista, lisciato lungo la linea e poi semplificato;
   `kit.scafo_ad_anelli` fa la carrozzeria con un anello orizzontale (`rettangolo_tondo`) per ogni quota: muso
   dal fianco (meglio una tabella `MUSO = [(z, y)]` ripulita dai tremolii del tratto), mezza larghezza dal fronte,
   e lungo il fianco la larghezza della sagoma "sopra". Quote fitte dove il profilo cambia (base del parabrezza,
   tetto), rade dove è dritto: oblique lisce, spigoli morbidi, 3.000-3.500 triangoli. Lascia fuori dagli anelli
   quello che nel disegno sta davanti o di lato (parafango, cassone: `muso=`, `mezza_max=`, `y_pianta=`) e fallo
   come pezzo a parte con le sue tabelle (`kit.loft` di sezioni). Da non rifare: l'intersezione delle tre sagome
   (`kit.scafo_da_sagome`) viene "scolpita" a facce piatte; anelli coi punti presi a distanza uguale lungo il
   contorno o a raggiera fanno pieghe; fette lungo Y su griglia fissa fanno scalini sulle oblique.
   Solchi e modanature come nella serie: `rilievi=[kit.solco(z), kit.modanatura(z)]` aggiunge anelli rientrati o
   sporgenti; il fondo dei solchi e la faccia del listello vanno nel materiale 1 (scuro, `UV_SCURO`), altrimenti
   bianco su bianco non si leggono. Le fessure degli sportelli seguono solo i bordi veri del taglio.
   `kit.Sagome` dà le misure per appoggiarci fari e dettagli.
   Le costanti del disegno (bordi, terra, ruota) sono in cima allo script. Il disegno non entra nel progetto, solo
   il JSON. Controllo: le viste del modello (`livree_viste.py` fa anche "fronte") con le linee del disegno sopra,
   e la coincidenza delle sagome piene (intersezione / unione, senza la linea di terra): Ape 50 fianco 95%,
   fronte 97%, sopra 97%. Quasi sempre lo scarto sono pezzi sotto (silenziatore, fiancate, paraspruzzi): guarda
   il disegno ingrandito in quella zona prima di toccare la carrozzeria.
5. `scatola` ritorna le **facce** (lo smusso rifà i vertici). Un piano di `taglia` che cade su uno spigolo già
   esistente lascia facce di area zero (sbarrette nere sui vetri dell'Ape): `taglia` ora le toglie da sola.
Niente Pillow: gira anche sul PC dell'utente col Python di Blender.
