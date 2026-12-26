# Personaggi

Leggilo quando fai o ritocchi un personaggio. **Ordine di scelta, deciso dall'utente a dicembre 2026:**

1. **Microsoft Rocketbox** (flusso 1 qui sotto): prima scelta per i personaggi della storia.
2. **MPFB** (flusso 2): ripiego, quando in Rocketbox non c'è una persona adatta.
3. **Modelli generati da immagine o da testo** (Meshy, TRELLIS, Hunyuan3D, Tripo): **non per i personaggi animati**.
   Sono stati provati e scartati (vedi flusso 3). Restano utili per oggetti fermi e, per gli anziani, per la **sola testa** su un corpo Rocketbox (`Tools/anziani.py`).

Blender 5 con MPFB c'è solo sul PC dell'utente (vedi "Ambiente" in `SKILL.md`).

## 1. Rocketbox + animazioni Quaternius (prima scelta)

[Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) ha 115 persone realistiche già riggate, con licenza MIT. L'utente le ha trovate molto più belle di MPFB.
- Per scegliere, scarica le anteprime da `raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/<Adults|Professions>/<Nome>/<Nome>.png` (il repo non usa LFS). Per un personaggio servono `Export/<Nome>.fbx` e `Textures/*.tga`.
- Dentro ci sono anche animali utili al Salento: asini, capre, galline, cani, mucche.
- Uccio = `Male_Adult_20` (viso mediterraneo, felpa scura, jeans), circa 7k triangoli.
- Procedura:
  1. Apri l'FBX in Blender e ricollega le immagini a `Textures/`, perché i percorsi puntano a una cartella interna di Microsoft.
  2. Salva il `.blend`.
  3. Lancia `Tools/rig_ual.py` sul `.blend`, come per MPFB: riconosce lo scheletro Biped (`Bip01 ...`) e passa i pesi delle ossa del viso alla testa.

**Personaggio della storia con testa o vestiti già visti**: `Tools/genera_folla_rocketbox.py --viso --solo <id>` con `"trucco": true` nella ricetta
(`Modelli/personaggi/folla_salento.json`) passa da `Tools/personaggi_trucco.py`, che dipinge rughe, capelli grigi, baffi e colori dei vestiti
e può aggiungere un cappello. Le teste Rocketbox hanno lo stesso disegno UV: le rughe valgono per tutte. Servono Rocketbox e `uccio.fbx` (`git lfs pull`), non Unity.

**Passante nuovo**: una voce in `folla_salento.json` con `testa`, `corpo` (possono essere di due modelli diversi) e `"aspetto"`, senza codice: età, capelli, pelle, occhi, colori
e fantasie dei vestiti (elenco nel docstring di `passante` in `personaggi_trucco.py`). Poi il nome fra le `risorse` di un archetipo in `personaggi.json`. L'ordine è:
1. `genera_folla_rocketbox.py --viso --solo <id>` (Blender e clone di Rocketbox, fuori dal progetto).
2. Se la voce ha `"vecchio"`: `blender -b --python Tools/anziani.py -- ... <id>`, che attacca a un corpo Rocketbox **la testa di un modello che è vecchio davvero** (voci `"teste"`
   della ricetta: indirizzo Sketchfab, autore, licenza e dove stanno occhi, naso, bocca e taglio). Bocciati dall'utente: capelli bianchi e rughe dipinte su una faccia giovane
   («sembrano giovani coi capelli bianchi e basta») e la faccia giovane deformata («non sembrano umani»). Una testa nuova: licenza CC0 o CC BY, espressione calma, autore in `CREDITI.md`;
   poi guardala **anche da dietro e dai due lati** (nuca, orlo del foulard, resti di colletto) e con le forme del viso (`AA_VI_10_aa`, `AK_09`).
   Vale anche per i personaggi della storia (nonna Tetta, zia Filomena, za' Nunziata, donna Cesira, cummare Ndata, mesciu Chiccu), che però non passano da `corporature.py`. Buona fonte: restore50 su Sketchfab (persone intere, calme, CC BY).
   La bocca di questi modelli è un disegno: lo script la taglia lungo la riga scura fra i due angoli `bocca` della ricetta e ci mette i denti. Se parlando viene storta o strappata, gli angoli sono sbagliati: rileggili sulla foto con la griglia.
   Gli occhiali fusi col viso (`"occhiali": true`) si tolgono e si rifanno: tenerli rovina la texture. Dopo ogni rifacimento guarda il peso di `*_head_color.png`: 5 KB vuol dire texture nera.
   Capelli castani o biondi: `tingi` li fa bianchi o grigi senza toccare il viso. Collo grosso scartato come se fosse un vestito: `largo` più alto. Collo o capelli che bucano il colletto: `colletto`.
   Se stampa "stesa di nuovo", guarda i capelli da dietro: possono restare chiazze color pelle. Guarda anche in fondo allo scollo e ai polsi (polsini chiari su un vestito tinto: `polsini`; un sottogiacca nello scollo: `"nudo": "solo"`).
3. `python3 Tools/corporature.py ... <id>`: rifare un modello cancella le forme `Corpo_*`; se manca questo passo lo segnala il validatore.
   La pancia l'utente la vuole **proporzionata**: poco in fuori (5 cm al massimo) e un po' su petto, fianchi e schiena. Si giudica di profilo, al massimo di quello che `personaggi.json` permette, non solo da davanti.
   Le proporzioni del grasso non si fanno a occhio: `VERE` in `corporature.py` dice di quanti centimetri cresce ogni parte in una persona vera (ANSUR II, NHANES), e `tara` porta il corpo
   a quelle misure. Il grasso solo su pancia e fianchi, con collo, braccia e polpacci da magro, l'utente l'ha fatto rifare.

Le facce di Rocketbox all'utente piacciono più di quelle di MakeHuman: da MakeHuman si prende solo la **differenza** (giovane e vecchio, magro e grosso), mai la persona.
- Medical_Male_03 è la stessa faccia di Male_Adult_14 (zio Cosimo) coi baffi: non usarla per un altro personaggio.
- Nelle anteprime Blender collega la trasparenza al colore: rimettila sull'uscita Alpha, se no gli occhiali sembrano da sole.

## 2. MPFB + animazioni Quaternius (ripiego)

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

### Senza Blender: corpi MakeHuman sotto le teste che abbiamo già (`Tools/bagnanti.py`)

Per chi mostra la pelle (la gente delle spiagge). I corpi fatti a mano con cilindri e sezioni sono stati bocciati due volte
("sono ancora strani i corpi", "si vedono i colletti"): si parte da un corpo vero.
- `corpo_makehuman.py` legge i due zip CC0 (indirizzi nel suo docstring; tenerli fuori dal progetto) e modella il corpo a pochi
  poligoni: età, muscoli, peso. `fbx_corpo.py` legge, mette in posa e riscrive gli FBX di `Personaggi/`.
- `bagnanti.py` prende un `folla_*.fbx`, ne tiene testa, scheletro e nomi dei materiali, e sotto il collo mette il corpo nuovo.
  I vertici della testa restano ai loro numeri: le forme del viso li chiamano per numero.
- La stoffa che non aderisce (calzoncini, canottiera, pareo) è geometria a sé; il resto del costume è dipinto. Un corpo senza
  costume non si scrive e non si guarda mai, nemmeno per prova. Solo adulti.
- Un costume nuovo: una voce in `CORPI`, si rilancia con `--solo <numero>`, poi la riga in `personaggi.json`
  (1000 + corpo x 3 + costume, `texture` = cartella `_tex_2` o `_tex_3`). Dopo ogni cambio `--lontani` rifà le figure leggere.
- Le pose (steso, seduto, sullo sgabello) sono in `bagnanti.py` e finiscono in `pose_mare.json`: `--pose`.

## 3. Modelli generati (Meshy / Hugging Face): solo oggetti fermi, non personaggi animati

- **Da immagine (TRELLIS, Meshy, UniRig, Mesh2Motion): provato e scartato** (dic 2026). Il corpo e le animazioni venivano finti, e gli script sono stati cancellati. Per un modello statico da foto resta lo Space HF `trellis-community/TRELLIS`, che col token gratuito in `HF_TOKEN` fa circa un modello al giorno; i personaggi animati si fanno con i flussi 1 e 2 qui sopra.
- I server MCP 3D sono configurati in `.agents/plugins/salento-3d-mcp/mcp_config.json` e `.mcp.json` (Meshy; Hugging Face con FLUX, Hunyuan3D-2 e TRELLIS). Il risultato si normalizza con `Tools/importa_modello_esterno.py` (vedi `esterni-e-veicoli.md`).
- **Meshy, piano gratuito** (100 crediti/mese): fa un task alla volta e l'API **rifiuta `download_model`** ("upgrade plan"), sia per i modelli normali sia per quelli riggati. Prima di spendere crediti per rig/animazioni, controlla che il download funzioni (sito meshy.ai o piano a pagamento); altrimenti rigga gratis con Mixamo dopo aver scaricato il modello dal sito.
- Evita di estrudere vestiti procedurali via codice su corpi nudi (sembrano manichini anziche' personaggi GTA).

## Regole di qualità (obbligatorie)

1. **Stile GTA vero, mai pupazzetti cubici o manichini procedurali**: si parte da un corpo vero già riggato (Rocketbox, poi MPFB; in alternativa basi riggate pronte come Mixamo o Quaternius), non da un corpo generato.
2. **Import e ottimizzazione per Unity (`Tools/importa_modello_esterno.py`)**:
   - Scala sempre all'altezza reale (`--height 1.78` uomo, `1.68` donna, `1.72` anziano), base esatta a `Z=0`, centrato `X/Y`.
   - Conserva sempre `Armature` e animazioni (non decimare mai mesh skinned automaticamente!).
   - Riduci le texture a **256–512 px** (`--tex-size 512` per il protagonista, `256` per pedoni) per coerenza PS2/PS3 e leggerezza.
3. **Controllo qualità visiva**:
   - Scarpe chiuse (niente piedi/dita che compenetrano), vestiti con pieghe e contrasti leggibili da lontano, volto espressivo con incarnato mediterraneo caldo, zero chiazze/artefatti UV, scheletro compatibile **Unity Humanoid** (Mixamo-ready).
4. **Budget personaggi**: ~2.500–8.000 triangoli per pedoni, fino a ~12.000 per il protagonista.

Nota: i personaggi MPFB escono a circa 16k triangoli, sopra il budget scritto qui sopra. Se il numero conta
(tanti personaggi in scena), chiedi all'utente quale dei due vale.

### Camminate e pose da fermo dal dataset 100STYLE (`Tools/andature_100style.py`)

- 100 stili (vecchio, ubriaco, marcia, zoppo...), ognuno con camminata, corsa e fermo. CC BY 4.0: l'autore è già in `CREDITI.md`. Il dataset non va nel repo: `--scarica` prende solo gli stili che servono.
- Uno nuovo: una voce in `STILI`, `--solo <id>`, poi `Tools/anteprima_andature.py` e si guardano **tutte** le pose, anche da fermo.
- Le clip sono testo `.anim` scritto da Python: niente Unity né Blender, e non passano da Git LFS. «Crea animazioni personaggi» non le tocca.
- Guardale di fronte e di lato, sui personaggi che le useranno: le mani giunte di `prete` finivano tutte dentro la pancia e da lontano non si vedeva. Si corregge con `mani` in `STILI`.
- **Misura**: gli attori di 100STYLE calcano la mano, e all'utente sono sembrati troppo espressivi (25/12/2026). `quanto` tiene solo una parte dello stile (0,4-0,8) e il resto è la camminata normale dello stesso attore; `braccia=1` dove le mani devono arrivare in un punto preciso. Lo stesso vale per i gesti.
- Trappole già risolte nello script: la testa di 100STYLE sta 10° più bassa della nostra, il nostro stinco a riposo pende di 5°, chi ha registrato camminava piano (`ritmo`), e gli stili a caso (`giri: 4`) girano in tondo e vanno raddrizzati.

### Gesti dei dialoghi dalle animazioni di Rocketbox (`Tools/gesti_rocketbox.py`)

- Circa 200 riprese (parlare, ascoltare, annuire, stare fermi, sedersi) con le dita, MIT. Vanno su uno scheletro Biped: i nostri corpi vengono da lì, quindi il passaggio è esatto. Il deposito non va nel repo.
- Uno nuovo: una voce in `GESTI`, `--solo <id>`, poi `Tools/anteprima_andature.py ... --clip` di fronte e di lato, su un uomo, su uno grosso e su una donna. `"=NomeClip"` prende il busto di una clip nostra e lo mette sulle gambe normali.
- **Provali dentro una scena, in due, uno di fronte all'altro**: da soli sembravano tutti buoni; in scena si è visto che la nonna si raddrizzava a ogni battuta, che dopo un cenno si tornava a gambe larghe e che la mano si alzava a battuta finita.
- **Tutte le pose di Quaternius stanno sulla guardia da pugile** (`Idle_Loop`: piedi a mezzo metro, bacino girato di 13°): telefono, braccia conserte, sigaretta... Per chi sta tranquillo il busto si prende con `=` e le gambe da Rocketbox; la guardia resta a chi mira o fa a pugni.
- Le riprese `*_idle_*` cominciano e finiscono ferme, coi piedi piantati: buone per chi aspetta (`chi: attesa`). `chi: posa` cambia solo la clip di uno stato che il controller ha già.
- Se cambiano `Fermo`, `Discorre1` o `Braccia`, rilancia `Tools/bagnanti.py --lontani`: le figure lontane in spiaggia hanno le stesse pose.
- Le battute durano 2-4 secondi: il giro di chi parla comincia appena prima che la mano si alzi (lo fa lo script).
