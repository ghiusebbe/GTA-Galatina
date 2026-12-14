---
name: salento-modelli-3d
description: Fare o migliorare i modelli 3D di GTA-Galatina (luoghi, chiese, piazze, edifici, veicoli e personaggi in stile GTA) con script Blender, mantenendoli coerenti tra loro, dettagliati e leggeri. Usala quando l'utente chiede un modello, un monumento, una piazza, un arredo, un veicolo, un personaggio, o di "migliorare" / "affinare" i dettagli di un modello esistente.
---

# Modelli 3D di GTA-Galatina (Luoghi, Veicoli e Personaggi)

L'utente non modella a mano: i modelli li costruisci tu con script Python eseguiti da Blender in background,
e glieli fai vedere con render PNG (spesso è al telefono). Guida completa: `Docs/Salento/MODELLI.md` e `Docs/Salento/WORKFLOW_VELOCE.md`.

## Ambiente

Prima guarda dove stai lavorando (`command -v blender python3`; dettagli in `CLAUDE.md`):

- **PC dell'utente (Windows)**: Blender è `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"` (sempre con `-b`).
  Lì **non c'è Python di sistema**: qualunque script Python del repo si lancia con `blender -b --python <script>`.
  Unity 6 (`6000.6.3f1`) è installato (vedi la skill `salento-unity` per compilare in batch).
- **Sessione cloud (Linux)**: se l'ambiente del progetto è quello giusto, `blender` (4.4) è già nel PATH e `B=blender`;
  c'è anche `python3` con numpy e pillow. I `.blend`, `.fbx` e `.glb` sono in Git LFS e arrivano come segnaposto
  da 130 byte: scarica quelli che ti servono con `git lfs pull --include="Modelli/<id>.blend"`. I render EEVEE
  funzionano senza scheda grafica (circa 20 s l'uno; i messaggi `EGL Error` si possono ignorare se il PNG viene salvato).
  Un `.blend` aperto qui può avere le texture rosa (percorsi del PC): rilancia lo script del modello, che le rigenera.
  Blender 5 con MPFB (`$B5`, personaggi) qui non c'è. Unity non c'è: se non puoi provare in gioco, dillo.

## I flussi principali

### 1. Monumenti e luoghi (`Tools/blender_landmark.py`)
```bash
B="/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"
"$B" -b --python Tools/blender_landmark.py -- crea <id>                      # una volta: Modelli/<id>.blend in scala, origine sul luogo
"$B" -b Modelli/<id>.blend --python Modelli/<script>.py                      # (ri)costruisce la collezione "Modello"
"$B" -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta     # FBX in Assets/Salento/Modelli/
```
- `<id>` è l'id del luogo in `Assets/Salento/Resources/Salento/world.json` (es. `galatina_bar`).
- `esporta` unisce tutto in una mesh e crea `<id>_LOD0`, `<id>_LOD1` (senza pezzi < 1 m, metà triangoli) e `<id>_collider`.

### 2. Personaggi della storia: Microsoft Rocketbox + animazioni Quaternius (prima scelta, dic 2026)
[Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) ha 115 persone realistiche già riggate, con licenza MIT. L'utente le ha trovate molto più belle di MPFB.
- Per scegliere, scarica le anteprime da `raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/<Adults|Professions>/<Nome>/<Nome>.png` (il repo non usa LFS). Per un personaggio servono `Export/<Nome>.fbx` e `Textures/*.tga`.
- Dentro ci sono anche animali utili al Salento: asini, capre, galline, cani, mucche.
- Uccio = `Male_Adult_20` (viso mediterraneo, felpa scura, jeans), circa 7k triangoli.
- Procedura:
  1. Apri l'FBX in Blender e ricollega le immagini a `Textures/`, perché i percorsi puntano a una cartella interna di Microsoft.
  2. Salva il `.blend`.
  3. Lancia `Tools/rig_ual.py` sul `.blend`, come per MPFB: riconosce lo scheletro Biped (`Bip01 ...`) e passa i pesi delle ossa del viso alla testa.

### 2a. Personaggi MPFB + animazioni Quaternius (ripiego: per chi non ha un Rocketbox adatto)
I modelli generati da immagine (TRELLIS/Meshy + UniRig/Mesh2Motion) sono stati scartati: l'utente ha detto che "non sembrano
corpi veri" e la corsa veniva storta. Ora si usano corpi MakeHuman veri e animazioni fatte a mano:
```bash
B5=<scratchpad>/tools/blender-5.3.0-windows-x64/blender.exe   # Blender 5.3 portatile, con l'estensione MPFB 2.0.18
"$B5" -b --python Tools/persona_mpfb.py -- Modelli/personaggi/<nome>.json <scratch>/<nome>_mpfb.blend
"$B5" -b <scratch>/<nome>_mpfb.blend --python Tools/rig_ual.py -- <AnimationLibrary_Godot_Standard.glb> \
     Assets/Salento/Resources/Salento/Personaggi/<nome>.fbx Idle_Loop,Walk_Loop,Jog_Fwd_Loop,...
```
- **Il json** (`Modelli/personaggi/uccio.json`, `mesciu_ninu.json` come esempi) contiene:
  - `phenotype`: età, peso, muscoli, altezza;
  - `skin`, `proxy` (male1591), `hair` e `clothes` presi dalla libreria MPFB;
  - `colori` {capo: [r,g,b,(luce)]}: ritinge sulla luminanza della texture; `luce` schiarisce, per esempio i capelli grigi;
  - `pelle` [r,g,b]: scalda l'incarnato;
  - `ritocca` {capo: [[x0,y0,x1,y1]]}: cancella loghi e scritte (es. "MAKEHUMAN" sulla maglietta);
  - `sotto` {capo: [capi sopra]}: toglie i bordi che spuntano.
  Tutte le tinte sono scritte nei pixel, perché l'FBX non porta i nodi.
- **Asset CC0**: MPFB (estensione da extensions.blender.org). Pacchetti `makehuman_system_assets`, `shirts01`, `pants01`, `shoes01`, `hats01`, `hats02` (`*_cc0.zip` da files.makehumancommunity.org), caricati con `bpy.ops.mpfb.load_pack`. Le versioni 02 di shirts, pants e shoes non esistono in CC0. Non c'è una giacca di jeans.
- **Animazioni**: Universal Animation Library 1 di Quaternius, CC0 (opengameart.org), 45 clip.
- **Come lavora `rig_ual.py`**:
  - porta MPFB dalla A-pose alla T-pose di Quaternius;
  - toglie la pelle coperta dai vestiti con un raggio lungo la normale;
  - smussa i pesi dei vestiti, contro le "spalline" del maglione;
  - sposta lo scheletro Quaternius sulle articolazioni, così le animazioni restano intatte;
  - riduce le texture a 512 px (1024 la pelle) e le scarpe sopra i 3.000 poligoni;
  - esporta con `axis_forward='Z'`, così in Unity il personaggio guarda +Z.
  - **Non usare Corrective Smooth**: fa rientrare i vestiti nel corpo.
- **Unity**: `PersonaAnimator` importa la cartella `Personaggi` come Generic, toglie il ".001" che Blender aggiunge ai nomi delle clip, mette il loop alle `*_Loop` e crea `Personaggio.controller` con gli stessi parametri di Ped. `Looks.Named` collega l'id modello al file: 0 = uccio (il giocatore), 900 = mesciu_ninu (nelle missioni con `"tag": "ninu"`).
- Circa 16k triangoli e 11 MB per personaggio, quasi tutti di animazioni campionate.

### 2b. Personaggi da immagine (MCP Meshy / Hugging Face + Import) — solo comparse o oggetti
- Per personaggi umani espressivi e vestiti in vero stile GTA San Andreas / Vice City, **usa i server MCP 3D** configurati in `.agents/plugins/salento-3d-mcp/mcp_config.json` e `.mcp.json` (**Meshy MCP** per Text/Image-to-3D Low-Poly + Auto-Rig + animazioni, oppure **Hugging Face MCP** con FLUX + Hunyuan3D-2/TRELLIS + Mixamo), quindi normalizza l'FBX/GLB con `Tools/importa_modello_esterno.py`.
- **Meshy, piano gratuito** (100 crediti/mese): fa un task alla volta e l'API **rifiuta `download_model`** ("upgrade plan"), sia per i modelli normali sia per quelli riggati. Prima di spendere crediti per rig/animazioni, controlla che il download funzioni (sito meshy.ai o piano a pagamento); altrimenti rigga gratis con Mixamo dopo aver scaricato il modello dal sito.
- **Da immagine (TRELLIS, Meshy, UniRig, Mesh2Motion): provato e scartato** (dic 2026). Il corpo e le animazioni venivano finti, e gli script sono stati cancellati. Per un modello statico da foto resta lo Space HF `trellis-community/TRELLIS`, che col token gratuito in `HF_TOKEN` fa circa un modello al giorno; i personaggi animati si fanno con il flusso 2.
- Evita di estrudere vestiti procedurali via codice su corpi nudi (sembrano manichini anziche' personaggi GTA).

### 3. Modelli esterni (Hunyuan3D, Tripo AI, RealityScan, Kenney, Quaternius, Mixamo)
```bash
"$B" -b --python Tools/importa_modello_esterno.py -- <input.glb|fbx|obj> <id> --tipo landmark|veicolo|personaggio|prop [--height M | --length M] [--yaw DEG] [--preview out.png]
```
- Normalizza origine (base `Z=0`, centrato X/Y), scala, texture, LOD0/LOD1/collider (o conserva `Armature` se riggato).

## Dove scrivere

- **Luoghi**: `Modelli/piazza.py`, `Modelli/monumenti.py` (o script dedicato) usando gli attrezzi di `Modelli/kit.py` (`box`, `prism`, `wedge`, `slab`, `lathe`, `tube`, `disc`, `arch_band`, `spiral`, `entablature`, `statue`, `inscription`, `prop`/`place`, `build`, `save`). `Modelli/galatina_chiesa_madre.py` è il riferimento per facciate barocche ricche.
- **Veicoli**: `Modelli/veicoli.py` (ruote `Ruota0..3` separate) oppure starter pack CC0 Kenney in `Modelli/packs_cc0/kenney_auto/` e `kenney_moto_pickup/` (esportati in `Assets/Salento/Veicoli/`).
- **Personaggi**: generati via MCP (`meshy` / `huggingface`) o scaricati da Mixamo/CC0 -> importati e normalizzati con `Tools/importa_modello_esterno.py --tipo personaggio` in `Assets/Salento/Personaggi/`.

## Stile deciso: PS2 con misure vere (leggi `Docs/Salento/STILE.md`)

- Lo stile è **PS2** (GTA San Andreas): texture da 128 a 256 px, filtrate, niente PBR. Quando l'utente dice "psx" intende la PS2.
- **Le misure restano quelle reali.**
- **Palazzi e monumenti storici**: devono essere **molto simili all'edificio vero**.
  - **Niente foto vere incollate sul modello** (deciso dall'utente, dic 2026): rilievi, statue, stemmi, portali e cornici si **modellano** in geometria semplificata, con texture di pietra generate. Vedi `gallipoli_fontana_greca` in `Modelli/citta_salento.py`.
  - Le foto vere di quell'edificio (Wikimedia Commons, Mapillary, foto dell'utente) servono solo come riferimento: per misure, proporzioni, posizioni e colori. Non entrano nel progetto come texture.
  - I monumenti già fatti con la foto in facciata restano così finché l'utente non chiede di rifarli.
  - L'IA generativa non deve mai inventare la facciata.
- **Case comuni**: bastano texture "di tipo" che sembrino Galatina, prese da foto di case qualsiasi o da immagini generate dall'utente. Il formato è in `STILE.md`.

## Regole di stile e dettagli (coerenti, stile GTA PS2, leggeri)

### Luoghi ed edifici
1. **Colori da `kit.COLORS`** (allineati a `SalentoMaterials.cs`); aggiungi nuove tinte lì con commento.
2. **Texture da 128 a 256 px** per edifici e arredi (`kit._textures`, `Tools/genera_texture_citta.py`). Fino a **512 px** solo per la facciata intera di un monumento importante e per il protagonista.
3. **Dettaglio leggibile e non "a scatola"**: ogni edificio deve avere cornicioni, fasce marcapiano, balconi 3D, persiane/infissi incassati, zoccolatura a piano terra, comignoli/parapetti e arredi coerenti.
4. **Budget LOD0**: bottega/casa 2–5k, piccola chiesa 3–6k, piazza con arredi ≤ 10k, monumento importante ≤ 15k (Chiesa Madre ~44k solo su richiesta esplicita).
5. **Arredi CC0**: da `Modelli/props_cc0/` via `kit.prop(id, triangoli)` (150–500 tris). Solo CC0 (Poly Haven, Kenney, Quaternius, MakeHuman) documentati in `LEGGIMI.md`. Mai modelli estratti da altri giochi.
6. **Niente marchi reali** sulle insegne (vedi `Docs/Salento/STORIA.md`).

### Personaggi in stile GTA (qualità obbligatoria)
1. **Stile GTA vero (mai pupazzetti cubici o manichini procedurali)**: genera i personaggi via **Meshy MCP** (modalità Low-Poly + Auto-Rig) o **Hunyuan3D-2 / Tripo AI** (in T-pose/A-pose su sfondo bianco, estetica GTA San Andreas / PS2-PS3 con texture dipinte ricche di carattere) oppure usa basi riggate pronte (Mixamo / Avaturn).
2. **Import e ottimizzazione per Unity (`Tools/importa_modello_esterno.py`)**:
   - Scala sempre all'altezza reale (`--height 1.78` uomo, `1.68` donna, `1.72` anziano), base esatta a `Z=0`, centrato `X/Y`.
   - Conserva sempre `Armature` e animazioni (non decimare mai mesh skinned automaticamente!).
   - Riduci le texture a **256–512 px** (`--tex-size 512` per il protagonista, `256` per pedoni) per coerenza PS2/PS3 e leggerezza.
3. **Controllo qualità visiva**:
   - Scarpe chiuse (niente piedi/dita che compenetrano), vestiti con pieghe e contrasti leggibili da lontano, volto espressivo con incarnato mediterraneo caldo, zero chiazze/artefatti UV, scheletro compatibile **Unity Humanoid** (Mixamo-ready).
4. **Budget personaggi**: ~2.500–8.000 triangoli per pedoni, fino a ~12.000 per il protagonista.

## Texture dei monumenti in Unity

- Unity non usa le immagini messe dentro l'FBX: cerca la texture **per nome del file** in `Assets/Salento/Resources/Salento/Textures/`. Se un monumento usa una texture nuova (es. `coppi.png`), copiala anche lì, altrimenti in gioco quella parte esce grigia.
- L'FBX porta la texture solo se l'Image Texture è collegata **direttamente** al Base Color. Nodi in mezzo (AO, Mix per tinte) → in Unity il modello esce tutto bianco anche se il render Blender è perfetto. `galatina_santa_caterina.py` ricollega le texture prima di `esporta()` e poi ripristina i nodi: copia quel blocco. Controlla sempre con le foto in gioco, non solo col render.
- (Solo per i vecchi modelli con la foto in facciata: per i nuovi le foto non si incollano più.) Facciate da foto prese di sbieco: raddrizzale con un'omografia (4 spigoli di un rettangolo vero + un cerchio, es. il rosone, che deve venire tondo), vedi `_genera_facciata_intera` in `galatina_santa_caterina.py`. Le parti su un altro piano (pilastri, fianchi visibili) restano storte: correggile a mano. Misura altezze vere dalla foto raddrizzata e confrontale con l'interno prima di costruire.
- Foto proiettate su pareti spesse (`uv_planare_x/y`): le facce di taglio (sottarchi, fianchi dei pilastri) vanno su un altro materiale, se no la foto si stira a righe (vedi `_lati_a_parte`).
- Alberi dei paesi: `Tools/modelli/alberi_citta.py` (pino_1-2, leccio_1-2, palma_1). Per metterli attorno a un monumento (villette, sagrati) non modellarli dentro: campo `arredi` del luogo in `world.json`, `"nome:x,z[,scala];..."` (x = est, z = nord dal punto del luogo), li piazza `LandmarkBuilder.Arredi`. Vetrine dei negozi: `Tools/modelli/vetrine.py` (vetrina_1-2). Le parti con il nome che comincia per `vetro` diventano vetro trasparente. Per un luogo largo e non tondo (un parco) il campo `clearArea` (`"x,z;x,z;..."`, metri dal punto del luogo) tiene libera la sagoma vera invece di un cerchio enorme: vedi `galatina_villa`. Per un fossato o una cava il campo `scavo` (stessa forma) fa il buco nel terreno: terra e selciato non vengono stesi dentro la sagoma, e il modello deve portare fondo, muri e un bordo largo almeno 3,6 m a quota 0,09 che copre lo scalino del terreno: vedi `copertino_castello`. Dove si passa da varchi stretti (androni, ponti) metti nel .blend una collezione `Collider` con i soli pezzi strutturali: l'esportatore la usa così com'è al posto della copia decimata.
- Con `box()` di `_comune.py` l'origine dell'oggetto è nell'origine del mondo: per inclinare un pezzo usa `o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(...))`, non `rotation_euler`.

## Fedeltà ai luoghi veri

- Monumenti reali: cerca foto su **Wikimedia Commons** (`commons.wikimedia.org/w/api.php`), scarica nello scratchpad, misura in proporzione alla sagoma OSM. Le foto restano nello scratchpad come riferimento: non vanno incollate sul modello né salvate nel progetto.

## Elenco dei modelli fatti e da fare

- `Docs/Salento/MODELLI_ELENCO.md` tiene il conto: leggilo prima di scegliere un modello nuovo (c'è anche cosa è in lavorazione in altre PR) e aggiornalo nello stesso commit ogni volta che fai, rifai o togli un modello.

## Coerenza fra i modelli (devono sembrare dello stesso gioco)

Un modello bello da solo ma di un altro stile è da rifare. La coerenza si controlla **per famiglia** (monumenti,
case e botteghe, arredi, veicoli, personaggi) contro un **modello di riferimento** già approvato dall'utente:
per i monumenti è `galatina_chiesa_madre`; per le altre famiglie usa l'ultimo modello che l'utente ha approvato, e
se non ce n'è uno chiediglielo prima di farne una serie.

**Cosa resta uguale dentro una famiglia** (cambia solo il soggetto):

| Cosa | Regola |
|---|---|
| Colori | Solo da `kit.COLORS`. Prima di aggiungere una tinta controlla che non ce ne sia già una quasi uguale: i doppioni vicini sono il primo segno di deriva. |
| Grana delle texture | Pixel per metro costanti: lato della texture diviso i metri di `kit.TILE` (pietra 256 px su 4 m = 64 px/m). Una texture nuova deve stare vicino a quella dei materiali accanto, non quattro volte più fitta. |
| Quantità di dettaglio | Stessa misura minima dei particolari (cornici, infissi, modanature) e budget di triangoli della famiglia. Un modello generato arriva spesso molto più fitto degli altri: va semplificato, non accettato. |
| Luce nelle texture | Nessuna luce o ombra dipinta nel colore. I modelli generati (Meshy, Hunyuan, Tripo) hanno spesso riflessi dipinti che puntano in un'altra direzione rispetto al sole del gioco: vanno appiattiti. |
| Spigoli | Stesso trattamento per tutta la famiglia (spigoli vivi sugli edifici, smussi solo dove ci sono anche nel riferimento). |
| Proporzioni dei personaggi | Altezza reale, stesso rapporto testa/corpo e stesso spessore degli arti del riferimento. |
| Misure tecniche | Scala 1:1 applicata, base a `Z=0`, origine sul punto del luogo, stessi nomi (`_LOD0`, `_LOD1`, `_collider`, `Ruota0..3`). |

**Come si lavora per non derivare:**

- Per una serie (cinque balconi, tre pedoni) parti ogni volta dal riferimento, **non dall'ultimo fatto**: copiando la
  copia, lo stile scivola un po' a ogni passo.
- Una variabile per volta: se correggi i colori non toccare anche le forme nello stesso giro.
- Per i modelli generati tieni fissa la parte del prompt che descrive lo stile e cambia solo quella sul soggetto.
  Scrivi strumento, versione e prompt accanto al modello in `Docs/Salento/MODELLI_ELENCO.md` (o nel `LEGGIMI.md`
  della cartella), insieme a fonte e licenza: senza, non si può rifarne uno uguale.
- Un modello generato si controlla come uno fatto a mano: normali, facce interne, UV, materiali, pesi. Il render
  di anteprima dello strumento non dimostra niente di tutto questo.
- Se un modello è uscito diverso, torna al riferimento e rifai con un vincolo in più. Non continuare a ritoccare
  quello sbagliato finché "va bene": diventerebbe lui il nuovo riferimento per sbaglio.

**Foglio di confronto (obbligatorio per ogni modello nuovo o rifatto):** un solo render con il modello nuovo
**accanto al riferimento e a due vicini della stessa famiglia**, stessa scala, stesso sole, stessa camera, su fondo
neutro. Guardalo a tre distanze:

1. **Da gioco** (la distanza della camera in terza persona, immagine ridotta a 480 righe): si riconosce? stona?
2. **Da vicino**: spigoli, cuciture, grana delle texture a confronto con i vicini.
3. **Nel posto vero**: nella piazza o nella via dove andrà, con gli edifici attorno.

Segni di deriva da cercare: più colori o colori più saturi dei vicini, texture più nitide o più rumorose,
dettagli più piccoli, ombre dipinte, altezza dei piani diversa (4,3 m case storiche, 3,3 m recenti), personaggi con
testa o mani di un'altra taglia. Un modello che convince solo ingrandito non va bene per il gioco.

## Trappole degli script Blender

- Dopo `mesh.from_pydata()` chiama `mesh.update()`; dopo aver usato `bmesh` chiama `bm.free()`.
- Preferisci `bpy.data` (crea e collega gli oggetti direttamente) a `bpy.ops`, che dipende dal contesto: se usi un
  operatore, imposta prima in modo esplicito l'oggetto attivo, la selezione e la modalità.
- Un oggetto non collegato a una collezione non esiste nella scena e non viene esportato.
- Per mesh grandi (oltre 10.000 facce) un solo passaggio `bmesh`, non tanti `bpy.ops` in fila.
- Armature: `edit_bones` in Edit mode, vincoli e fotogrammi chiave in Pose mode; torna in Object mode prima di salvare.
- Un'azione attiva vince sulle strisce NLA: metti `animation_data.action = None` se devono comandare le strisce.
- **Differenze fra Blender 4.4 (`$B`) e 5 (`$B5`)**: in 5 non esistono più `action.fcurves`, `action.groups` e
  `action.id_root` (si passa dagli slot e dal channelbag). OBJ si importa ed esporta con `wm.obj_import` /
  `wm.obj_export` dalla 4.0; FBX e glTF restano sotto `import_scene` / `export_scene`. Uno script che deve girare su
  tutte e due le versioni va provato su tutte e due.

## Controllo visivo obbligatorio prima di dire "fatto"

- **Foglio di confronto** con il riferimento e i vicini della famiglia (vedi "Coerenza fra i modelli"): se stona lì, non è finito.
- **Render EEVEE con sole e ombre**: sempre **vista d'insieme + primo piano ravvicinato** (sui volti e dettagli sartoriali per i personaggi; su facciata, ingressi e arredi per gli edifici).
- **Ispeziona SEMPRE ogni PNG con `read_file`** controllando esplicitamente:
  - zero chiazze/righe UV o texture sfalsate;
  - zero bordi seghettati su maniche, giacche, colletti e pantaloni;
  - zero compenetrazioni (pelle sotto i vestiti, dita dalle scarpe, arredi sulle strade OSM);
  - colori caldi, leggibili e fedeli allo stile GTA-Galatina;
  - triangoli/ossa entro budget.
- Mostra all'utente un'anteprima visiva chiara (artifact con figura intera + primo piano, o immagine composita).
