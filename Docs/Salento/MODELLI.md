# Come fare i modelli 3D dei monumenti

> **Stile**: PS2 con misure vere. I monumenti devono somigliare a quelli veri: misure e proporzioni prese da pianta e foto, dettagli modellati, niente foto incollate e niente facciate inventate. Regole complete in [STILE.md](STILE.md); se questo documento e `STILE.md` non vanno d'accordo, vince `STILE.md`.

Il gioco usa già un modello 3D al posto della forma semplice, se lo trova. Basta salvare un **prefab** con
l'id del luogo (quello di `world.json`) in:

```
Assets/Salento/Resources/Salento/Landmarks/<id del luogo>.prefab
```

Esempi: `galatina_chiesa_madre.prefab`, `galatina_cappella.prefab`, `galatina_santa_caterina.prefab`,
`soleto_guglia.prefab`, `leuca_faro.prefab`.
Quando il prefab c'è, la sagoma presa da OpenStreetMap sotto quel punto viene tolta automaticamente.

---

## I primi modelli (vecchia procedura, non aggiungerne)

Questi cinque sono nati con gli script di `Tools/modelli/` e l'FBX direttamente in `Landmarks/`. Restano così finché non si rifanno; i modelli nuovi seguono "Come si fa oggi un modello", più sotto.

![Modelli](modelli_anteprima.png)

| Luogo | File | Script |
|---|---|---|
| Guglia di Raimondello, Soleto | `Landmarks/soleto_guglia.fbx` | `Modelli/citta_salento.py` (rifatta) |
| Porta Napoli, Lecce (con il fornice percorribile) | `Landmarks/lecce_porta_napoli.fbx` | `Tools/modelli/lecce_porta_napoli.py` |
| Colonna di Sant'Oronzo, Lecce | `Landmarks/lecce_santoronzo.fbx` | `Tools/modelli/lecce_santoronzo.py` |
| Castello Aragonese di Otranto | `Landmarks/otranto_castello.fbx` | `Tools/modelli/otranto_castello.py` |
| **Basilica di Santa Caterina, Galatina (esplorabile)** | `Landmarks/galatina_santa_caterina.fbx` | `Tools/modelli/galatina_santa_caterina.py` |

### Basilica di Santa Caterina d'Alessandria, Galatina — esplorabile

![Basilica fuori](modelli/galatina_santa_caterina.png) ![Basilica dentro](modelli/galatina_santa_caterina_interno.png)

Si entra dal portale centrale. Dentro: cinque navate con archi a sesto acuto, volta della navata centrale,
coro ottagonale di pietra chiara con altare semplice e i sepolcri degli Orsini del Balzo (forme
semplificate), pavimento a lastre di pietra, panche, vetrate, punti luce (nel gioco
diventano luci calde). Pareti e volte sono **affrescate in stile** (texture disegnate da `Tools/genera_texture.py`:
registri di scene con santi, cieli stellati con medaglioni): non sono copie degli affreschi veri.
Misure e orientamento dall'ingombro reale su OpenStreetMap. Script: `Tools/modelli/galatina_santa_caterina.py`.

### Campagna: ulivi, pajare, muretti a secco

![Campagna](modelli/campagna.png)

`Tools/modelli/props_campagna.py` crea 4 ulivi secolari, 2 ulivi seccati dalla Xylella e 2 pajare, esportati come
JSON leggero in `Resources/Salento/Props/`: il gioco li copia migliaia di volte nella campagna.

![Muretti a secco e guard-rail](modelli/muretti.jpg)

**Binario**: `python3 Tools/modelli/binario.py` (numpy e pillow, niente Blender) disegna la massicciata con le traversine, i bordi
sfrangiati e la rotaia, e crea 8 moduli da 3 m tutti diversi (traversine, piastre, sassi, ciuffi d'erba). In gioco
(`Scripts/World/Ferrovia.cs`) la striscia corre su tutta la linea e i moduli si vedono entro 70 m, sopra le traversine dipinte.
Le misure sono in tutti e due i file: se ne cambi una, cambiala nell'altro.

**Ponti**: `python3 Tools/modelli/ponti.py` (numpy e pillow, niente Blender) disegna cemento, travi di ferro, rete e le sbarre delle recinzioni
(`cancellata.png`, montata da `OsmTownBuilder.Cancellata`). Le forme le
costruisce il gioco: `Scripts/World/Viadotti.cs` (terrapieni, cavalcavia) e `Ferrovia.cs` (ponti di ferro). L'erba delle scarpate
è lo shader del terreno con `_Scarpata` a 1, così al piede si confonde col suolo intorno.

**Muretti a secco**: `python3 Tools/modelli/muretto_secco.py` (numpy e pillow, niente Blender) crea 16 pezzi da 2 m tutti
diversi (12 interi, 4 mezzo crollati, circa 1.300 triangoli) e 2 testate. Le pietre sono sparse a caso: poche grandi, molte medie,
zeppe nei buchi. Tre tipi di giunto fanno combaciare i pezzi in qualsiasi ordine, così il disegno non si ripete.
In gioco (`Scripts/World/Muretto.cs`) ogni muretto ha la sua altezza, la sua tinta e il suo stato; le pietre si disegnano entro
80 m, più lontano resta il nucleo con la stessa faccia dipinta. Se cambi l'elenco dei pezzi, cambialo in tutti e due i file.
Gli stessi pezzi dividono i campi (`Scripts/World/MurettiCampi.cs`), creati solo attorno alla camera.

**Arredi dei campi**: `python3 Tools/modelli/campagna_arredi.py` (Python e basta, senza Blender) crea quello che riempie i campi: fichi
d'India, agave, vigna ad alberello e a spalliera, orti, spaventapasseri, erba, balle di fieno, serra, pannelli solari, tre
casolari, pozzo, vasca, menhir, dolmen, specchia, legna, cassette, traìno, palo e filo della luce, più le texture
`Textures/props/cmp_*.png`. Nel JSON la voce `box` sono le scatole di collisione. Li dispone `Scripts/World/Colture.cs`, campo per
campo attorno alla camera. La pietra a secco di pajare, casolari in rovina e specchie è `Resources/Salento/Textures/muretto*.png`
(per le pajare in tre versioni: chiara, dorata, vecchia; `Tools/genera_texture_suoli.py`).

**Uliveto di nonna Tetta**: `python3 Tools/modelli/uliveto_nonna.py` (senza Blender) rifà il casolare, gli ulivi bruciati, i ceppi e il cartello, le
texture `Textures/props/uli_*.png` e la riga di `uliveto_nonna` in `world.json` (alberi, erba, muretti, zona libera, `cambi`): si cambia lo script,
non la riga. I punti delle missioni sono in metri dal luogo: l'aia attorno a (0-14, 0-10) deve restare libera, e (22, 16) è dentro il casolare.

**Mercato del pesce di Gallipoli**: `python3 Tools/modelli/gallipoli_mercato.py` (senza Blender) rifà tettoie, botteghe, banchi e
insegne, il lampione a tre lanterne e la pietra del ponte del Seicento; il ponte lo costruisce `World/Mura.cs`.

**Ristorante Malechiaro di Gallipoli**: `python3 Tools/modelli/gallipoli_malechiaro.py` (senza Blender) rifà pontile, sala, terrazze e moletti; i
pezzi di base vengono da `gallipoli_mercato.py`. Lo script si ferma se un tavolo del pontile finisce sull'acqua. Il posto dove si mangia è
`act_food_mare` in `SalentoActivities.BuildSpots`: ha la sua altezza, perché sotto c'è il mare.

**Palazzo di Vetro di Gallipoli**: `python3 Tools/modelli/gallipoli_palazzo_vetro.py` (senza Blender). In `world.json` ha `"rigido": true`: un modello
della libreria (`Props/`) che sta tutto alla quota del suo punto, coi soli piedi che seguono il terreno. Serve per le torri; una tettoia lunga ne fa a meno.
Un materiale di `Props/*.json` può avere `luci` (disegno in bianco dei vetri), `celle` (stanze per texture) e `accese` (quante, da 0 a 1): di notte
quelle finestre si accendono (`Palazzo.shader`).

**Cascata di Leuca**: `python3 Tools/modelli/leuca_cascata.py [--forma]` (senza Blender) rifà modello, acqua, livelli del terreno e riga in `world.json`; poi
`Tools/terrapieni.py leuca` e `Tools/genera_rilievo.py`. L'acqua è un pezzo a parte coi materiali `ferma`, `schiuma`, `velo` e `bolle`: orari, fari e schizzi
stanno nel campo `cascata` del luogo. Negli `arredi` un quinto numero alza il pezzo sopra il terreno (le piante sulle rocce). Fonti: `Tools/sorgenti/leuca_cascata/LEGGIMI.md`.

**Monumenti di Leuca**: `python3 Tools/modelli/leuca_monumenti.py [texture] [nome...]` (senza Blender) rifà colonna della Madonna, portico, croce del 1901,
Croce Pietrina e colonna romana; tutti `"rigido": true`. Le figure si scolpiscono con `Tools/modelli/scolpire.py`: forme semplici fuse fra loro, lisciate e
sfoltite, con le ombre delle pieghe nella texture. La colonna e un muretto stavano dentro `leuca_basilica.fbx`: si tolgono con `Tools/togli_pezzo_fbx.py`, che
toglie o sposta un pezzo di un FBX senza Blender (poi va corretto anche lo script del modello, se no torna).
La statua del papa ha il suo script, `python3 Tools/modelli/leuca_papa.py` (circa 25 secondi): vesti scolpite, testa e mani già pronte in
`Tools/sorgenti/leuca_papa/testa_mani.npz`, tinta del bronzo in una tavolozza (`leuca_bronzo.png`: in orizzontale fondo piega → cresta, in verticale bronzo → verde).

**Muri e scalinate di Casarano e di Ugento**: `python3 Tools/modelli/casarano_scalinate.py` e `python3 Tools/modelli/ugento_muri.py` (senza Blender). Gli attrezzi in comune
(muri a filari, gradini, parapetti, facce fra un livello e l'altro) stanno in `Tools/modelli/livelli.py`. Sono modelli `"rigido"`: gradini e muri fanno da parete fra i livelli
del terreno, che leggono da `Tools/sorgenti/terrapieni.json`: se cambia il terreno basta rilanciarli. Lungo ogni confine fra due livelli mettono una faccia di pietra
(`fodera`), così non restano fessure. Misure e stime: `Tools/sorgenti/casarano_via_roma/LEGGIMI.md` e `Tools/sorgenti/ugento_muri/LEGGIMI.md`.

**Condomini**: `python3 Tools/modelli/palazzi.py [disegni|pezzi]` (senza Blender) rifà le facciate `palazzo_a..f` (sedici riquadri da 3,6 x 3,05 m: muro,
finestra, portafinestra, vetrata, bagno, vetrocemento...), il piano terra, le insegne e i pezzi `Props/palazzo_*`. Li mette insieme
`World/OsmTownBuilder.Palazzi.cs`; colori, stili e altezze minime sono in `palazzi.json`.

**Mosaico della lupa di Lecce**: `python3 Tools/modelli/lecce_mosaico.py [anteprima.png]` (senza Blender, 10 secondi) rifà pezzo e texture `Textures/props/lecce_mosaico_*.png`.
Il disegno sta nello script, in metri; il posto è il campo `arredi` di `lecce_santoronzo` in `world.json`.

**Quercia Vallonea di Tricase**: `python3 Tools/modelli/tricase_quercia.py` (senza Blender) rifà albero, prato, slargo e tabella, le texture
`Textures/props/quercia_*.png` e la riga di `tricase_quercia` in `world.json`. Muretti e slargo seguono la strada `st_marina_serra`: se cambia, va
rilanciato. L'albero segue la pendenza, quindi il terreno sotto non è spianato. Le missioni usano lo slargo, attorno a (28, -20): deve restare libero.

Un pezzo con le lanterne (campo `luci` nel suo JSON, scritto da `esporta_prop(nome, luci)`) si accende da solo di notte anche qui: per ora `lampione_tre_luci`.
Nei luoghi di `world.json`, `arredi` è l'elenco dei pezzi della libreria attorno al punto (`nome:x,z,scala,giro;...`, scala e giro si possono omettere) e `muretti` sono muretti a
secco veri (`x,z;x,z|x,z;x,z`: una spezzata per ogni `|`), nelle misure del luogo già girato da `heading`.
Quello che cambia con la storia sta in `cambi`: vedi "Luoghi che cambiano con una missione" in [MISSIONI.md](MISSIONI.md).

Sono **modelli stilizzati** (poche centinaia/migliaia di facce, colori pieni): riconoscibili, ma non copie esatte.
Ogni modello è uno script Python: si apre, si cambia una misura, si rilancia.

```bash
blender -b --python Tools/modelli/soleto_guglia.py     # uno
sh Tools/modelli/esporta_tutti.sh                       # tutti
```

L'FBX finisce direttamente in `Resources/Salento/Landmarks/` (il gioco lo carica da solo, aggiunge i collider e
scrive nella Console le dimensioni) e l'anteprima in `Docs/Salento/modelli/`. Le funzioni comuni (pietra leccese,
colonne, archi, cornici, aperture vere con la sottrazione booleana) sono in `Tools/modelli/_comune.py`.

Se in Unity un modello risulta **girato**, aggiungi `"modelYaw": 180` (o 90, 270) al luogo in `world.json`.

## Come si fa oggi un modello

La procedura è una sola, ed è quella della skill `salento-modelli-3d` (file `luoghi.md`):

1. **Pianta vera**: la sagoma dell'edificio da OpenStreetMap (`Tools/preview_town.py <paese>` dà la pianta in scala).
2. **Foto vere come riferimento**: almeno tre viste (Wikimedia Commons, o foto tue) per altezze, aperture e colori.
   Le foto **non si incollano** sul modello: rilievi, statue, stemmi e portali si modellano in geometria semplice.
3. **Base pronta**: `Tools/blender_landmark.py` crea il `.blend` in scala, con origine sul punto del luogo, facciata
   verso -Y e i vicini nella collezione *Riferimento*. Lo script del modello costruisce la collezione *Modello*.
4. **Anteprime**: `Tools/anteprima_modello.py` fa le viste e il foglio di confronto con i modelli già fatti.
5. **Esporta** e importa in Unity (sotto).

```
blender -b --python Tools/blender_landmark.py -- crea <id>
blender -b Modelli/<id>.blend --python Modelli/citta_salento.py
blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- <cartella>
blender -b --python Tools/anteprima_modello.py -- --confronto <immagine.png> <id> <id di un modello già fatto>
blender -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta
```

Cosa è stimato e da dove vengono le fonti si scrive in `Tools/sorgenti/<id>/LEGGIMI.md`; lo stato del modello in
[MODELLI_ELENCO.md](MODELLI_ELENCO.md).

**Altre strade**: fotogrammetria col telefono e modelli scaricati danno risultati pesanti e in uno stile diverso da
quello deciso, quindi si usano solo se lo chiedi tu. Un oggetto esterno deve essere CC0 o con licenza compatibile,
annotato come dice la skill.

---

## Regole per importarli nel gioco

| | |
|---|---|
| **Unità** | 1 unità = 1 metro. Una porta è alta circa 2,2 m. |
| **Punto di origine (pivot)** | Al centro della **base** dell'edificio, a quota 0. |
| **Orientamento** | La **facciata** deve guardare verso **-Z** (all'indietro rispetto alla freccia blu di Unity). Il gioco poi ruota il modello secondo il campo `heading` del luogo. |
| **Peso** | Nessun tetto di triangoli da vicino (deciso dall'utente, dicembre 2026), purché un telefono regga: conta che somigli al vero. La versione da lontano sta sotto i 25.000 (la limita l'esportatore) e le collisioni restano semplici. Texture piccole, 128–256 px, filtrate. |
| **Collisioni** | Aggiungi un **Mesh Collider** (o dei Box Collider semplici) al prefab, sennò si passa attraverso i muri. |
| **Formato** | Esporta in **FBX** o **glTF** (per il glTF serve il pacchetto *glTFast* in Unity). |

### Passi in Unity

1. Trascina il file `.fbx` nella cartella `Assets/Salento/Modelli/` (creala).
2. Trascinalo nella scena, controlla scala e orientamento (facciata verso -Z) e aggiungi il collider.
3. Trascina l'oggetto dalla scena in `Assets/Salento/Resources/Salento/Landmarks/` e rinominalo con l'id del luogo.
4. Premi Play: il monumento compare al posto giusto, con la sua insegna.

**Scorciatoia**: il menu **Salento → Crea prefab dei monumenti dai modelli** fa i passi 2 e 3 da solo per tutti gli
FBX di `Assets/Salento/Modelli/` (aggiunge un Mesh Collider a ogni pezzo e salva il prefab col nome giusto).

### Modelli già fatti da script

Ogni modello ha un `.blend` in `Modelli/` e uno script che lo rigenera da zero; poi si esporta con `esporta`.

| Luogo (id in `world.json`) | Script | Note |
|---|---|---|
| `galatina_chiesa_madre` | `Modelli/galatina_chiesa_madre.py` | Tutta modellata, misure da cinque foto con la fotocamera ricostruita: due ordini, tre portali, sette santi, volute e pigne, conchiglia con la croce, sagrato a gradini, iscrizioni vere (147k triangoli) |
| `galatina_piazza` | `Modelli/piazza.py` | Basolato sulla sagoma OSM, lampioni, panchine, cestini |
| `galatina_bar` | `Modelli/piazza.py` | Bar Sport (di fantasia), ingombro 12 x 9 m come il segnaposto |
| `galatina_pasticceria` | `Modelli/piazza.py` | Pasticceria De Paolis (di fantasia) |
| `galatina_cappella` | `Modelli/galatina_cappella.py` | Cappella di San Paolo dentro Palazzo Tondi-Vignola, misurata su cinque foto: facciata col balcone, cappella con l'altare, androne e corte col pozzo di San Paolo, tutti visitabili |
| `galatina_pupa` | `Modelli/piazza.py` | "Lampada senza luce", la Pupa di Gaetano Martinez, misurata su quattro foto: bronzo, vasca, isola con le palme (43k triangoli); zampilli, suono e fari li mette il gioco (campo `fontana`) |
| `lecce_porta_napoli` | `Modelli/monumenti.py` | Porta Napoli dalle foto Wikimedia, allineata alla sagoma OSM, stemma di Carlo V e iscrizione |
| `lecce_santoronzo` | `Modelli/monumenti.py` | Colonna di Sant'Oronzo misurata su sei foto (`Tools/sorgenti/lecce_santoronzo`): piedistallo liscio, fusto venato con le cerchiature, due capitelli sovrapposti, statua scolpita |
| `galatina_casa_nonna` | `Modelli/monumenti.py` | Casa di nonna Tetta: casa a corte salentina con cancello in ferro e arredi CC0 Poly Haven |
| `soleto_guglia` | `Modelli/citta_salento.py` | Guglia di Raimondello, rifatta a dicembre 2026 con le misure ricavate da cinque foto: due piani in conci di carparo coi cantonali chiari e la parte bassa rifatta, file di archetti trilobati su mensole e mascherine, due ordini in pietra leccese con bifore aperte (strombo a tre colonnine per parte, a cordone in alto, archi concentrici, bestie sulle imposte), grifi sugli spigoli, balaustra traforata, lanterna ottagonale aperta con otto bifore a ghimberga e cupola a maioliche a zig-zag (160k triangoli) |
| `leuca_faro` | `Tools/modelli/leuca_faro.py` (senza Blender) | Faro di Santa Maria di Leuca, rifatto il 23/12/2026 sulle misure delle foto: torre ottagonale bianca e liscia verso il mare, edificio a due piani con la porta sul piazzale, lanterna con lente, passerella e cupola a spicchi. `Tools/fbx_modello.py` riscrive forme e colori dentro l'FBX che c'era, così il prefab resta quello; il vecchio `Modelli/leuca_faro.blend` non va più esportato. Fonti in `Tools/sorgenti/leuca_faro/LEGGIMI.md` |
| `masseria_li_ragni` | `Modelli/monumenti.py` | Masseria fortificata salentina con torre colombaia, portale carraio apribile e corte con arredi CC0 |
| `galatina_stazione` | `Modelli/citta_salento.py` | Stazione di Galatina, tutta modellata: pianta, pensilina e marciapiedi da OpenStreetMap; fronte (lesene a bugne, tre arcate vetrate, nicchie, attico a gradino, insegna verde) e pensilina a piramidi dalle foto; lato binari, giardini e casotto plausibili. Le palme sono la `palma_2` della libreria (campo `arredi`). 36k triangoli, collisioni a mano. Fonti in `Tools/sorgenti/galatina_stazione/LEGGIMI.md` |
| `galatina_carmine` | `Modelli/galatina_carmine.py` | Chiesa del Carmine (Galatina), sulle misure di cinque foto (`Tools/sorgenti/galatina_carmine`). Da riusare: **statue da nicchia ricalcate su una foto raddrizzata** (`Modelli/strati.py`: contorni a strati che si gonfiano, pieghe incise, tubi per braccia e veli; esempi in `galatina_carmine_figure.py`: due frati, due monache, Madonna col Bambino, cherubini coi riccioli, ali a penne), pietra che cambia colore con la quota senza toccare i pezzi (`aggiungi`), sagome delle statue per la versione da lontano (`da_lontano`), capitelli con volute e corinzi (`capitello`), foglia d'acanto (`acanto`), sagrato rialzato con muro e ringhiera che seguono il pendio (`lungo_muro`, `ringhiera`), palme messe con `arredi`. ![](modelli/galatina_carmine.png) |
| `galatina_san_biagio` | `Modelli/galatina_san_biagio.py` | Chiesa di San Biagio (Galatina), sulle misure di quattro foto (`Tools/sorgenti/galatina_san_biagio`). Da riusare: **muffa nera colata dentro la texture** (`ammuffito`: fasce in metri del modello, invece di macchie appoggiate al muro), muro di pietre a concio di due colori sotto gli archi (`rustico`, `conci_arco`), colonne coi tralci e i riccioli (`fusto`, `girale`, `tralcio`), figure piccole in rilievo (`galatina_san_biagio_figure.py`: cavalli alati, putti, leoni, mascheroni), griglia della finestra dipinta (`ferri`), mattonelle a esagono (`mattonelle`), sagrato più basso della strada con lo `scavo` (`pavimenti`, `scende`, `via`). ![](modelli/galatina_san_biagio.png) |
| `galatina_battenti` | `Modelli/galatina_battenti.py` | Chiesa dei Battenti (Galatina), sulle misure di una panoramica (`Tools/sorgenti/galatina_battenti`). Da riusare: **lo sporco negli incavi** (`ombre()` divide un rilievo in facce chiare e scure da solo: basta usare `posa()` di questo file), `pannello()` (contorni letti in pixel su un pannello visto di sbieco e portati in metri), `avvolta()` (rilievo piano attorno a una colonna), `colato()` (colature nere al posto giusto, dentro la texture), la crosta nera sotto l'orlo dei parapetti. In `galatina_battenti_figure.py`: Madonna della Misericordia, testa coronata a tutto tondo (`testa`), drago, mostro di foglie, mascherone, girali, candelabra ![](modelli/galatina_battenti.png) |
| `galatina_grazia` | `Modelli/galatina_grazia.py` | Chiesa di Santa Maria della Grazia (Galatina), sulle misure di quattro foto (`Tools/sorgenti/galatina_grazia`). Da riusare: **`cornice()`** (la modanatura ricca da vicino e, da lontano, lo stesso profilo ridotto da solo ai punti che contano: fa stare le cornici nei 25 mila triangoli), `conci_tenui()` (conci di pietra leccese quasi uguali, coi giunti appena visibili, invece dell'effetto mattone), `cavata()` (pietra mangiata dal sale), `striscia()` (pavimenti e muretti che seguono il terreno), `rotolo()` (cartigli), riquadro mistilineo (`muri()`), volute e raccordi (`attico()`), pilastri di cancello (`cancello()`). In `galatina_grazia_figure.py`: Madonna col Bambino a mezza figura sui cherubini, angeli seduti con le ali a tre file di penne (`ala`, `gira`), stemma coronato, capitello con frutta, conchiglia e testa allo spigolo, campanule da ghirlanda. ![](modelli/galatina_grazia.png) |
| `galatina_addolorata` | `Modelli/galatina_addolorata.py` | Chiesa della Madonna Addolorata (Galatina), sulle misure di due foto e di una vista tagliata da una panoramica (`Tools/sorgenti/galatina_addolorata`). Da riusare: **`crosta()`** (guscio chiuso fra due griglie di punti: nicchie e catini senza facce al rovescio) e `nel_nicchio()` (pezzi che `togli_nascoste` non deve toccare), `finestrone()` (vetrata tonda a tessere irregolari), `conci()` (pietre annerite sparse, più fitte vicino alla lesena), `travertino()`, `lanterne()` (lampione a muro a globo), `raccordi()` (curva con treccia di foglie). In `galatina_addolorata_figure.py`: Addolorata con le mani al petto e la spada, `vaso` a tutto tondo col ciuffo di foglie, `capitello` e `mezzo_cap`, `girale`, `cartiglio` col putto, `mazzetto`, `treccia`. ![](modelli/galatina_addolorata.png) |
| `nardo_piazza` | `Modelli/citta_salento.py` | Piazza Salandra (Nardò), tutta modellata: pianta da OpenStreetMap; Guglia dell'Immacolata ottagonale (stemmi, mensoloni a voluta, festone, quattro statue, pannelli scolpiti, pinnacoli, sfera e statua con l'aureola di stelle), Palazzo di Città col loggiato a sette arcate e l'orologio, Sedile con gli arconi a grata e le tre statue, San Trifone, case del perimetro coi balconi, selciato, panchine e lampioni; lumi a muro; alzati da foto Wikimedia (76k triangoli); infissi con traversi e persiane, portoni a pannelli, dentelli, balaustrini, grondaie, comignoli, vasi e tavolini (dettagli plausibili) |
| `nardo_san_domenico` | `Modelli/citta_salento.py` | Chiesa di San Domenico (Nardò), tutta modellata: colonne binate, erme e telamoni scolpiti, portale, ordine alto coi due santi, fianco, testata del transetto dietro la Fontana del Toro, campanile; misure da tre foto con la fotocamera ricostruita (106k triangoli) |
| `nardo_cattedrale` | `Modelli/nardo_cattedrale.py` | Cattedrale di Santa Maria Assunta (Nardò), sulle misure di cinque foto con la fotocamera ricostruita, ortofoto e Carta Tecnica (`Tools/sorgenti/nardo_cattedrale`): facciata a due ordini con volute, finestrone e stemma papale, navata e lato sud, cappellone a sei lati, campanile traforato; triglifi e raggi delle finestre hanno una versione semplice da lontano (`lontano`), le parti traforate hanno collisioni a scatola (`masse`) (78k triangoli) |
| `nardo_teatro` | `Modelli/nardo_teatro.py` | Teatro Comunale di Nardò, sulle misure di tre foto con la fotocamera ricostruita, ortofoto e Carta Tecnica (`Tools/sorgenti/nardo_teatro`): bugnato a cuscino con i conci a gomito attorno ai tre archi (`bugna`, `centro_bugnato`), finestre ad arco con balaustra e vetri gialli, cornicione a mensole che gira tutto intorno (`pianta`, `cornici`), fianchi ad archi ciechi; bugne, mensole, balaustre, cancelli e lampioni hanno una versione semplice da lontano (`lontana`, `lontano_tornito`) (73k triangoli) |
| `nardo_osanna` | `Modelli/nardo_osanna.py` | Tempietto dell'Osanna (Nardò), su quattro foto con la fotocamera ricostruita e ortofoto (`Tools/sorgenti/nardo_osanna`): ottagono scritto per facce e per spigoli (`faccia(k)`, `spigolo(k)`), arco a lobi e oculo passanti da un contorno solo, cupola a squame, volta con le rose, gradoni a conci consumati; ci si sale dalla passerella e le collisioni dei gradoni sono un piano inclinato (70k triangoli) |
| `nardo_castello` | `Modelli/nardo_castello.py` | Castello Acquaviva-Personè (Nardò), sulle misure di quattro foto con la fotocamera ricostruita, ortofoto e Carta Tecnica (`Tools/sorgenti/nardo_castello`): corsi di bugne smussate che si fermano attorno alle finestre (`bugnato`, `bugna`), archetti con la conchiglia (`fregio`), finestre del piano nobile (`finestra_nobile`), torrioni coi beccatelli (`torrione`), cordoni attorcigliati (`corda`), merli; si passa dall'androne al cortile, con la scala sulle colonne e il ballatoio ![](modelli/nardo_castello.png) |
| `roca_poesia` | `Modelli/roca_poesia.py` | Grotta della Poesia a Roca Vecchia, da Carta Tecnica, ortofoto e foto (`Tools/sorgenti/roca_poesia`): la roccia è un volume di cubetti da mezzo metro (`volume`), da cui si tolgono vasca, volte, canale e pozzo; `Modelli/roccia.py` ne tira fuori la pelle, la alleggerisce e divide i triangoli lungo i confini fra erba, sterrato e battigia. Da riusare per coste, grotte e faraglioni ![](modelli/roca_poesia.png) |
| `roca_torre` | `Modelli/roca_torre.py` | Torre di Roca Vecchia sul suo isolotto, fatta allo stesso modo: la torre è scolpita a cubetti di 20 cm, coi crolli a gradoni di conci (`torre`), le vasche della cava e la casamatta ![](modelli/roca_torre.png) |
| `due_sorelle` | `Modelli/due_sorelle.py` | Faraglioni delle Due Sorelle a Torre dell'Orso (`Tools/sorgenti/due_sorelle`): il volume si scolpisce da solo con le sagome vere (`sagoma`: un cubetto resta se cade dentro il profilo in tutte le foto e dentro la carta), poi solchi, crepe e cespugli (`sorella`). Da riusare quando di una roccia o di un rudere ci sono almeno due foto da lati diversi ![](modelli/due_sorelle.png) |
| `leuca_mellacqua` | `Modelli/leuca_mellacqua.py` | Villa Mellacqua a Leuca (`Tools/sorgenti/leuca_mellacqua`), neogotica. Da riusare: archi a sesto acuto (`acuto`, `vano`), quadrifogli e trifogli, `archetti`, `lanterna` con le guglie. Anteprima: `Docs/Salento/modelli/leuca_mellacqua.png` |
| `leuca_episcopo` | `Modelli/leuca_episcopo.py` | Villa Episcopo a Leuca, "la Pagoda" (`Tools/sorgenti/leuca_episcopo`). Da riusare: `fascia` (cornici attorno a un ottagono), `muro` e `scala` (parapetti e gradini che seguono una curva in salita), `cicade`. Anteprima: `Docs/Salento/modelli/leuca_episcopo.png` |
| `leuca_meridiana` | `Modelli/leuca_meridiana.py` | Villa La Meridiana a Leuca (`Tools/sorgenti/leuca_meridiana`). Da riusare: `modanatura` (cornici lungo una pianta qualsiasi), `righe` (strisce dipinte che si fermano alle finestre), `bugne`, `ionico`, `spicchi` (cupole a strisce), `comignolo`, `ringhiera`. Anteprima: `Docs/Salento/modelli/leuca_meridiana.png` |
| `leuca_daniele` | `Modelli/leuca_daniele.py` | Villa Daniele a Leuca, neomoresca, sulle misure di quattro foto (`Tools/sorgenti/leuca_daniele`). Da riusare, per tutto quello che è moresco: `loggia` (archi a ferro di cavallo col bordo a ventaglio, `capitello_fine`, `ringhiera`), `bifora`, `trifora`, `portale` con la ghiera; `fasce` (strisce bianche e rosa lungo un muro curvo), `fregio` e `recinto` (parapetti traforati, con i trafori scuri da lontano), `pavimento` che segue il pendio, `rupe()` (roccia viva con luce dall'alto), `carparo()`. Terreno: `terra(x, d)` legge `terreno.json`. ![](modelli/leuca_daniele.png) |
| `leuca_colosso` | `Modelli/leuca_colosso.py` | Villa Colosso a Leuca, sulle misure di tre foto, una d'epoca (`Tools/sorgenti/leuca_colosso`). Da riusare: `loggia` (archi su mensoloni a voluta e imposte a dentelli), `riga`/`riquadro` (intonaco inciso), `persiana` e `chiusa` (persiane verdi con le stecche nella texture), `ringhiera`, `grata` (graticcio a rombi), `scala` larga fra muretti di carparo, `lampione` a globo, `ombrellone` chiuso, `sedia`, `tavolo`. ![](modelli/leuca_colosso.png) |
| `leuca_sangiovanni` | `Modelli/leuca_sangiovanni.py` | Villa Sangiovanni a Leuca, sulle misure di tre foto, una d'epoca (`Tools/sorgenti/leuca_sangiovanni`). Da riusare: `parete` (un lato con lesene, riquadri incavati, finestre e mostre, uguale sui quattro lati), `giro` (filo di lesene e muri tutto attorno, per far risaltare cornici e parapetto), `orlo` (balcone con gli angoli tondi), scala a farfalla (`scala`, `gradini`, `muretto` con la cima inclinata, `cappello`), `chioma`/`vaso`/`fioriera` (gerani leggeri), `siepe` e `muro_terra` (seguono il terreno), `cancello` (anche aperto), `gazebo`. ![](modelli/leuca_sangiovanni.png) |
| `leuca_maruccia` | `Modelli/leuca_maruccia.py` | Villa Sorelle Maruccia a Leuca, sulle misure di tre foto, una del 1891 (`Tools/sorgenti/leuca_maruccia`). Da riusare: `bugne` (fasce in rilievo che girano attorno alla casa saltando porte e finestre, con la raggiera sopra gli archi), `giro`/`tratti` (una linea in pianta spezzata dai vuoti), `riquadro` (specchio con la cornice incavata), `attico` (frontone a schiena d'asino con le fasce parallele e l'apertura a lente), `portico` (vano ad arco in cui si entra), `tende` (telo teso su tubi), `lampioncino`/`lanterna` (fanale verde a quattro vetri), `vaso_grande`/`ciotola` di cotto, `pilastro` bugnato di una cinta. ![](modelli/leuca_maruccia.png) |
| `leuca_pia` | `Modelli/leuca_pia.py` | Villa Pia (Villino Ruggieri) a Leuca, castelletto del 1891, sulle misure di tre foto (`Tools/sorgenti/leuca_pia`). Da riusare: `corona_torre`/`corona_ali` (beccatelli con gli archetti, conchiglie negli angoli e merli attorno a una pianta qualsiasi, anche a T), `merlo` (coda di rondine, semplice o d'angolo, con la feritoia), `quadrifoglio`/`quadri` (finestra a quattro foglie con la cornice), `lancetta`, `traforo` (archetti intrecciati), `balcone` (parapetto a lancette e patere su mensoloni doppi), `denti` (conci alternati attorno a un vano), `infisso` (ante ad arco con gli scuri dietro i vetri), `conci` (texture di blocchi squadrati), `cipresso`, `pilastro` a otto lati con la corona merlata, `ringhiera` a lance, `sagoma` (figura con lo spessore, solo per la versione da lontano). ![](modelli/leuca_pia.png) |
| `leuca_arditi` | `Modelli/leuca_arditi.py` | Casina Cav. Giacomo Arditi a Leuca (1857), sulle misure di due foto (`Tools/sorgenti/leuca_arditi`). Da riusare: `corpo`/`giro_cornici` (muri coi vani attorno a una pianta qualsiasi, lesene d'angolo e cornicione che le segue), `basso` (basamento con terrazza e parapetto a blocchi di carparo), `scuri` (persiane chiuse col telaio in rilievo), `portone` (doghe e bandelle), `mostra`, `muro_strada` (muro traforato a fessure tonde lungo una linea spezzata), `scala` fra due muretti, `cortile` (aiuola curva e pavimento che segue il terreno), `lampade`. ![](modelli/leuca_arditi.png) |
| `leuca_villino_arditi` | `Modelli/leuca_villino_arditi.py` | Villino Luigi Arditi a Leuca (1889-1899), sulle misure di una foto (`Tools/sorgenti/leuca_villino_arditi`). Da riusare: `arco` (arco ribassato: superellisse con luce e freccia a piacere), `avancorpo` (telaio di carparo coi pannelli bianchi attorno all'arco, veranda a mezza ellisse con la volta che la segue), `lesena` (pilastro d'angolo di conci col capitello e il risalto nell'attico), `scuri`/`mostra`, `balaustra` (colonnine tornite da vicino, blocchetti da lontano), `terrazza` (due rampe parallele alla facciata col parapetto inclinato), `pergola` (tettoia di telo coi rampicanti sui bordi), `cinta` (muro basso con cordone, copertina e pilastrini a cuscino, che si piega verso il cancello), `anta`. ![](modelli/leuca_villino_arditi.png) |
| `otranto_bauxite` | `Modelli/otranto_bauxite.py` | Cava di bauxite di Otranto (`Tools/sorgenti/otranto_bauxite`): il terreno nasce dalle curve di livello della Carta Tecnica (`carta`), poi pioggia finta che scava i solchi (`erosione`), costoni (`costoni`) e viottoli (`lungo`); i colori dalle ortofoto (`tinte`). `pelle` infittisce i triangoli solo dove serve. L'acqua e le canne non sono nel modello: `lago` e `arredi` in `world.json`, che la ricetta riscrive con `-- arredi`. Da riusare per cave, calanchi e conche. Anteprima: `Docs/Salento/modelli/otranto_bauxite.png` |
| `galatina_cementificio` | `Modelli/galatina_cementificio.py` | Cementificio di Galatina (`Tools/sorgenti/galatina_cementificio`), lo stabilimento intero, 715 metri. Da riusare per fabbriche, porti e centrali: `unisci_tinte` (tutte le tinte unite in un materiale solo da 64 pixel), `lamiera` (capannoni a fasce), `ballatoio`, `ringhiera`, `traliccio`, `pilone`, `cavalletto`, `tornio` (silos e cicloni), `capannone`, `suolo` (piazzali, asfalto e prato da poligoni che non si sovrappongono), `urto` (collisioni semplici). Lampioni con gli arredi, non con le `luce_*`: quelle farebbero di tutto lo stabilimento un interno. Anteprima: `Docs/Salento/modelli/galatina_cementificio.png` |
| `portoselvaggio` | `Modelli/portoselvaggio.py` | Pineta di Porto Selvaggio (`Tools/sorgenti/portoselvaggio`), un pendio di 160 metri fuori dai paesi. Da riusare per parchi, sentieri e calette: `linea` e `sentiero` (terra battuta coi bordi di aghi che segue il terreno), `chiazza` (ghiaia o ciottoli dentro un contorno), `scalinata` (gradini di tronchi da soli, dalla pendenza), `frecce`, `bacheca`, `tavolo`, `panca`, `portale`, `sasso`, `bosco` (pini e cespugli lontani dai sentieri, scritti in `world.json` con `-- arredi`). Anteprima: `Docs/Salento/modelli/portoselvaggio.png` |
| `cava_tufo` | `Modelli/cava_tufo.py` | Cava di pietra delle missioni, inventata (`Tools/sorgenti/cava_tufo`). Da riusare per cave a gradoni: la pianta è una griglia di quadretti da 2 m con la quota di ognuno (`pianta`), da cui nascono da soli piani, pareti a fette segate e collisioni (`roccia`); `argine` è il terrapieno attorno; `LIBERI` e `FUGA` tengono sgombri i punti delle missioni. Le superfici aperte vogliono `segna` e `rimetti_versi`, se no in gioco si vedono al rovescio; `ob["lod1_spigoli"]` tiene vivi gli angoli da lontano. Cespugli e spazio libero in `world.json` li riscrive con `-- bozza arredi`. Anteprima: `Docs/Salento/modelli/cava_tufo.png` |
| `gallipoli_castello` | `Modelli/citta_salento.py` | Castello di Gallipoli col Rivellino, tutto modellato: pianta da OpenStreetMap; due torri tonde con archetti pensili e bandiera, mura a scarpa col cordone, torrione poligonale con la terrazza di pietra, il parapetto da cannoni e l'edificio in cima, facciata ovest con gli arconi murati e il portale con la scritta alla quota della piazza, cortile col pozzo, Rivellino visitabile (ponte levatoio, androne, recinto col vecchio cinema all'aperto, scala per le mura, casamatta), ex mercato coperto con tre facciate (via, piazza, banchina) e il passaggio accanto al castello; piede delle mura fin sotto il mare, banchina sette metri sotto la piazza (`GAL_PASSO`, `GAL_BANCHINA`) con barche, bitte, lampioni e reti, cespugli di cappero sulle scarpe, scultura del riccio; 73k triangoli (LOD1 21k). In `world.json` ha `"terrenoVero": true`: il gioco non spiana il terreno attorno. Fonti in `Tools/sorgenti/gallipoli_castello/LEGGIMI.md` |
| `otranto_cattedrale` | `Modelli/citta_salento.py` | Cattedrale di Otranto, tutta modellata: pianta da OpenStreetMap; facciata a salienti col rosone a sedici raggi, portale barocco con colonne binate, stemma e angeli, monofore, tetti a falde e Torre Campanaria con la vela (posizione stimata), col piede 5,85 m sotto la porta della chiesa; Piazza Basilica in salita la fa il terreno del gioco e i muri scendono fino alla strada (`OTR_PIEDE`); colonne scanalate, dentelli, borchie della porta, rosone a tre giri di trafori, lesene e archetti pensili sui fianchi; interni visitabili dal portale aperto: tre navate su colonne, soffitto a cassettoni dorati, mosaico con l'Albero della Vita lungo la navata, arco trionfale, presbiterio col coro, pulpito, banchi e Cappella dei Martiri ottagonale con sette teche di teschi e ossa, altare, Madonna dorata e stemma con l'aquila; 108k triangoli (LOD1 17k). Fonti in `Tools/sorgenti/otranto_cattedrale/LEGGIMI.md` |
| `lecce_duomo` | `Modelli/citta_salento.py` | Piazza Duomo a Lecce, tutta modellata: pianta da OpenStreetMap; Duomo con la facciata nord (colonne, nicchie, balaustra, edicola di Sant'Oronzo) e la facciata ovest (plausibile), campanile di 70 m a cinque piani con balaustre, monofore e cupolino, Episcopio col loggiato e l'orologio, Seminario a bugne col portale e la trifora, palazzi gemelli e propilei dell'ingresso; colonne scanalate con capitelli, statue nelle nicchie, porte con le ante, mensole, urne e rosette sul campanile, semicolonne e lanterne dell'Episcopio, bugne e mensole del Seminario, persiane, lastricato con la guida chiara sull'asse e le lastre in diagonale, lampioni; terrazzi con parapetti e torrini (plausibili), cortile del Seminario col pozzo (stimato); 91k triangoli (LOD1 20k). Fonti in `Tools/sorgenti/lecce_duomo/LEGGIMI.md` |
| `lecce_celestini` | `Modelli/citta_salento.py` | Palazzo dei Celestini a Lecce, accanto a Santa Croce, tutto modellato: pianta da OpenStreetMap col chiostro aperto; facciata ovest dalle foto (zoccolo a specchiature, due ordini di paraste bugnate, trabeazioni con rosette, finestre ricche con timpani, volute e conchiglie, portale con lo stemma, lampioni); ala intonacata, altri lati, terrazzo e archi del chiostro plausibili; 36k triangoli (LOD1 10k). Fonti in `Tools/sorgenti/lecce_celestini/LEGGIMI.md` |
| `tricase_palazzo_gallone` | `Modelli/citta_salento.py` | Palazzo Gallone a Tricase con Piazza Pisanelli, tutto modellato: pianta da OpenStreetMap con la corte e l'androne passante; dalle foto la facciata sulla piazza (finestre irregolari, portale ad arco con cancello e bandiere, cornicione a dentelli), il torrione a scarpa con beccatelli e garitta, il monumento a Pisanelli e la statua di don Tonino Bello (figure di bronzo in posa, non ritratti); lampioni e panchine; i lecci sono quelli della libreria del gioco (campo `arredi`). Posizione del portale, altezze, loggia a est, lati sul retro e corte stimati o plausibili (vedi `Tools/sorgenti/tricase_palazzo_gallone/LEGGIMI.md`). Dettagli: portale a conci con cancello di ferro e androne a botte, finestre con orecchie e cimase, pluviali, lanterne, doccioni, cordoni tondi, archetti e resti dei merli sul torrione, comignoli, portale barocco e vasi nella corte, cestini. Statue con abito modellato (risvolti, bottoni, tasche, polsini), mani con le dita e viso. 46k triangoli, LOD1 9k. ![](modelli/tricase_palazzo_gallone.png) |
| `galatina_torre_orologio` | `Modelli/citta_salento.py` | Torre dell'Orologio di Galatina (1861), modellata sul vero: pianta dal DBT, alzato da sei foto con le camere risolte. Primo ordine bugnato con lesene a coppie, portone ad arco e stemma della città; attico con la lapide a Vittorio Emanuele II e due scudi sabaudi; quadrante fra le volute; cella con due campane; pilastro d'angolo col trofeo d'armi. Retro e fianco su Via Umberto I stimati, vedi `Tools/sorgenti/galatina_torre_orologio/LEGGIMI.md` |
| `portocesareo_torre` | `Modelli/citta_salento.py` | Torre Cesarea a Porto Cesareo, tutta modellata: pianta quadrata da OpenStreetMap (17,8 m di lato, alta 16 m), fusto che si restringe salendo, fascia scura al piede, tre cordoni, beccatelli con archetti, parapetto con le caditoie, finestre con gli scuri dalle foto dei lati sulla piazza; corpi bassi bianchi, cancello di legno, scala esterna. Lati verso terra, scala e terrazzo plausibili; le palme sono `palma_2` della libreria (campo `arredi`). Davanti: aiuola a prato, panchine azzurre e lampioni moderni a due dischi; a est la fontana a ripiani con la scogliera e la scultura di bronzo (sagoma, posizione stimata). 11k triangoli. ![](modelli/portocesareo_torre.png) |
| `torrelapillo_torre` | `Modelli/torrelapillo_torre.py` | Torre Lapillo (`Tools/sorgenti/torrelapillo_torre`). I pezzi in comune con Torre Chianca stanno in `Modelli/torri_cesareo.py`, da riusare per un'altra torre costiera quadrata: `materiali` (una tavolozza di pietre per torre, con gemelle per le facce opposte), `Torre` (scarpa, cordone, beccatelli, caditoie, merli), `terreno` (quota del terreno del gioco sotto il modello), `muretto` di pietrame, `cespo`, `ciotola`, `masso`. ![](modelli/torrelapillo_torre.png) |
| `torrechianca_torre` | `Modelli/torrechianca_torre.py` | Torre Chianca (`Tools/sorgenti/torrechianca_torre`), con gli stessi pezzi. Suoi: il parapetto alto coi tre cordoni e la staccionata di pali incrociati. ![](modelli/torrechianca_torre.png) |
| `torrecastiglione_torre` | `Modelli/torrecastiglione_torre.py` | Ruderi di Torre Castiglione (`Tools/sorgenti/torrecastiglione_torre`). Da riusare per altri ruderi: `quota` e `cumulo` (mucchio di pietrame come griglia di quote, con erba e sentieri ritagliati lungo il loro bordo), `muri` (mozziconi scolpiti a cubetti di 16 cm, con una versione semplice per quando si guarda da lontano), `pietre` e `sasso` (1.500 sassi a venti facce che non si accavallano e lasciano liberi i sentieri). ![](modelli/torrecastiglione_torre.png) |
| `torreuluzzo_torre` | `Modelli/torreuluzzo_torre.py` | Torre Uluzzo mezza crollata (`Tools/sorgenti/torreuluzzo_torre`). Pezzi per altri ruderi in `Modelli/pietrame.py`: `texture` (pietre incastrate senza giunte), `semina` (sassi sulle rotture), `in_fuori` (pietre che sporgono dal muro), `cantonale` (blocchi veri sugli spigoli), `ciuffo`, `posa` e `lontano`. La massa è un volume a cubetti di 14 cm con la cima dei muri data come profili letti dalle foto. ![](modelli/torreuluzzo_torre.png) |
| `torrealto_torre` | `Modelli/torrealto_torre.py` | Torre dell'Alto con lo scalone (`Tools/sorgenti/torrealto_torre`). Usa la classe di `Modelli/torri_cesareo.py`; la roccia attorno segue il terreno del gioco ed è fatta due volte, fitta e da lontano (`pt.lontano`). I pini sono `arredi` del luogo: si rifanno con `-- arredi`. ![](modelli/torrealto_torre.png) |
| `torreinserraglio_torre` | `Modelli/torreinserraglio_torre.py` | Torre Inserraglio con la casa (`Tools/sorgenti/torreinserraglio_torre`). Pezzi per altri muri intonacati in `Modelli/intonaco.py`: `texture` (intonaco scrostato, anche coi conci sotto), `pelle` (una faccia a scarpa tagliata in macchie morbide, coi vani), `vano`, `tamerice`. Con le macchie `lod1_min` va tenuto basso (0,02), se no da lontano restano buchi nel muro. ![](modelli/torreinserraglio_torre.png) |
| `torresantisidoro_torre` | `Modelli/torresantisidoro_torre.py` | Torre Sant'Isidoro con la casa accanto (`Tools/sorgenti/torresantisidoro_torre`). Pietra mangiata dal vento con `intonaco.eroso`; cordoni con `T.giro()`, che ora gira nel verso giusto (tondi, non piatti). ![](modelli/torresantisidoro_torre.png) |
| `torresquillace_torre` | `Modelli/torresquillace_torre.py` | Torre Squillace col recinto di pietre a secco (`Tools/sorgenti/torresquillace_torre`). Muri in due versioni con `intonaco.pelle(..., lontano=passo)`: quella rada va in `lod1_via` e dimezza il modello da lontano. Muro a secco con `secco()`. ![](modelli/torresquillace_torre.png) |
| `torreserpe_torre` | `Modelli/torreserpe_torre.py` | Torre del Serpe in rovina, col prato attorno (`Tools/sorgenti/torreserpe_torre`). Tutto si scrive in angolo e altezza (`T()`), le facce dei buchi si girano da sole con `rivolte()`, le collisioni sono un guscio a parte (`canna_urto()`). ![](modelli/torreserpe_torre.png) |
| `torredellorso_torre` | `Modelli/torredellorso_torre.py` | Torre dell'Orso mezza crollata, col piazzale (`Tools/sorgenti/torredellorso_torre`). La torre è un volume solo scavato a cubetti (`campo()`): i quattro lati, la volta, la finestra e il bordo rotto sono formule e tabelle in metri. I blocchi (`disegno()`) sono gli stessi nella forma e nella texture, così i giunti cadono dove la pietra è incavata. ![](modelli/torredellorso_torre.png) |
| `torreorte_torre` | `Modelli/torreorte_torre.py` | Torre dell'Orte con la stalla e il recinto (`Tools/sorgenti/torreorte_torre`). Volume a cubetti come la Torre dell'Orso, ma coi conci regolari: buchi (`BUCHI`), ciuffi (`VERDI`) e cespugli secchi (`SECCHI`) sono tabelle per lato, lette sulle foto raddrizzate. Da riusare: `cappero()` e `cespo_secco()` per le piante sui muri, `secco()` per i muretti a secco, `lastra()` per le file scavate dal vento. ![](modelli/torreorte_torre.png) |
| `torrepizzo_torre` | `Modelli/torrepizzo_torre.py` | Torre del Pizzo (`Tools/sorgenti/torrepizzo_torre`), scritta in giro (gradi dalla porta), raggio e quota. L'intonaco è una tela srotolata: `dipingi()` disegna calce, patina, colature, conci scoperti, crepe e macchie leggendo le tabelle `CADUTO`, `TOPPE`, `CREPE` e `MACCHIE` (giro, quota), e la stessa `caduto()` incava la forma, così colore e rilievo combaciano. Da riusare per le altre torri tonde e per i muri intonacati e scrostati. ![](modelli/torrepizzo_torre.png) |
| `torresantemiliano_torre` | `Modelli/torresantemiliano_torre.py` | Torre Sant'Emiliano (`Tools/sorgenti/torresantemiliano_torre`), scritta in giro, raggio e quota. Volume a cubetti (`campo()`) con le pietre irregolari in rilievo: `Corsi` le dispone attorno alla torre e `muro()` dice in ogni punto se c'è pietra o intonaco (tabella `NUDA`), e la stessa risposta serve alla forma e alle due tele dipinte. Da riusare per le altre torri tonde di pietrame in rovina: si cambiano `RAGGI`, `ORLO`, `BRECCIA`, `CAVITA`, `NUDA`, `TOPPE` e `CIUFFI`. ![](modelli/torresantemiliano_torre.png) |
| `torredelsasso_torre` | `Modelli/torredelsasso_torre.py` | Torre del Sasso (`Tools/sorgenti/torredelsasso_torre`), rudere quadrato. Volume a cubetti (`campo()`): tre facce in piedi, muri rotti, mucchio e terreno addossato scritti come punti misurati (`MUCCHIO`, `ATTORNO`) e riempiti da `roccia.quote`. Tre tele dipinte per i muri (`muro()` decide pietra, cantonale o intonaco, per la forma e per la pittura) e una per la stanza (`dipingi_stanza()`). Da riusare per le altre torri quadrate in rovina: si cambiano sagome, `NUDA`, `BUCHI` e `CIUFFI`. ![](modelli/torredelsasso_torre.png) |
| `torrevado_torre` | `Modelli/torrevado_torre.py` | Torre Vado (`Tools/sorgenti/torrevado_torre`), torre tonda a scarpa. `pelle()` stende il muro in azimut e quota e ci taglia i fori veri delle finestre, `finestra()` fa sguancio, archivolto, infisso o grata, `corona()` beccatelli, caditoie e merli; due tele dipinte per l'intonaco. Attorno `merlato()`, `scarpa()`, `zoccolo()` e `sentiero()`, una sterrata lunga che segue il pendio col muretto a secco a valle. Da riusare per le altre torri tonde intere: si cambiano raggi, quote e `AZ`. Il centro nel prefab è messo a mano sulla torre, perché la sterrata sposterebbe la metà dell'ingombro. ![](modelli/torrevado_torre.png) |
| `torremozza_torre` | `Modelli/torremozza_torre.py` | Torre Mozza (`Tools/sorgenti/torremozza_torre`), torre tonda rotta in cima. `ORLO` dà per ogni direzione dove finisce la faccia e quanto sale il rottame dietro, `cima()` lo scolpisce a strati; `muro()` decide punto per punto se si vede pietrame, blocchi o intonaco, con le tabelle dei toni `CHIARO` e `CALDO` lette sulle foto, e dipinge due tele. Attorno `giardino()` in coordinate lungo la riva (`sn()`), con un prato semplice apposta per la vista da lontano. Da riusare per le torri tonde in rovina: si cambiano raggi, `ORLO`, aperture e tabelle. ![](modelli/torremozza_torre.png) |
| `torresangiovanni_faro` | `Modelli/citta_salento.py` | Faro di Torre San Giovanni (marina di Ugento), tutto modellato: torre costiera ottagonale da OpenStreetMap (circa 14 m di larghezza), scarpa bianca, cordone tondo, fusto a spigoli, beccatelli con una caditoia per lato, terrazzo con parapetto e ringhiera; sopra, la casa del faro e la torretta quadrata con la lanterna nera a fascia rossa. Scacchi bianchi e neri sui lati verso il mare, bianco verso terra, come nelle foto. Altezze stimate (terrazzo 10 m, cima 24 m circa); porta al piede, finestre verso terra e corpo basso plausibili. Dettagli dalle foto: scacchi a piastrelle, caditoie con le mensole a gradini, lapide sotto il cordone ad arco (senza scritta), pluviali, finestre della torretta, lampione a braccio, antenne, recinzione verso il mare. 7k triangoli. ![](modelli/torresangiovanni_faro.png) |
| `galatone_crocifisso` | `Modelli/galatone_crocifisso.py` | Santuario del SS. Crocifisso della Pietà (Galatone), modellato sulle misure di quattro foto (`Tools/sorgenti/galatone_crocifisso`): primo ordine a lesene scanalate con portale, Cristo fra gli angeli ed edicole degli Evangelisti, secondo ordine col finestrone a transenna, San Sebastiano e il Battista nelle nicchie, Pietro e Paolo sui piedistalli, attico col timpano spezzato e la croce; navate, transetto, cupola ottagonale a coppi, campanile, sagrato con i lampioni (138k triangoli). Retro e fianco sinistro stimati |
| `ugento_cattedrale` | `Modelli/ugento_cattedrale.py` | Cattedrale di Santa Maria Assunta (Ugento, Settecento, campanile del 1843, facciata del 1855), sul rilievo pubblicato dall'impresa del restauro e controllata su sei foto (`Tools/sorgenti/ugento_cattedrale`): facciata in carparo coi due timpani a dentelli (`falda`), pronao ionico (`capitello`), porta di bronzo a losanghe con le borchie, stemma del vescovo Bruni; muri coi vani veri (`lato`, `muro`), arconi ciechi, tiburio, corpi bassi, retro e campanile con campane e balaustre (57k triangoli). Sta su un livello del terreno suo (`terrapieni.json`), perché la chiesa è in pendio. ![](modelli/ugento_cattedrale.png) |
| `ugento_castello` | `Modelli/ugento_castello.py` | Castello di Ugento (torre angioina, bastione del Cinquecento, palazzo dei d'Amore dal 1643). I punti in pianta sono scritti direttamente in metri est e nord dal centro del paese (`B` li porta in Blender) e le altezze sono quote vere meno 103,4: per correggere un muro basta il punto letto su una mappa. `parete` fa un muro fra due punti coi vani veri, `giro_muri` un corpo intero, `scarpa` le facce inclinate del bastione, `arcate` le arcate bugnate con la balconata, `edicola` le finestre a tettuccio, `padiglione` i tetti. Otto foto risolte insieme (`Tools/sorgenti/ugento_castello`). Si entra dal portone nel cortile (40k triangoli). Ha un livello del terreno suo e un `ingombro`, così i passanti girano attorno ai muri. ![](modelli/ugento_castello.png) |
| `aradeo_porta_san_nicola` | `Modelli/aradeo_porta_san_nicola.py` | Porta San Nicola con la Torre dell'Orologio (Aradeo, porta del paese murato, torre dell'Ottocento), sulle misure di tre foto (`Tools/sorgenti/aradeo_porta_san_nicola`): arco acuto passante (`VANO`, `BORDO`), avancorpi (`avancorpo`) col fastigio a volute (`ricciolo`), statuette (`statuette`), torre con la nicchia di San Nicola (`san_nicola`), orologio a numeri romani (`orologio`), balaustrata e gabbia di ferro con le campane (`castello_campana`). Il lato verso la piazzetta (`retro`) è stimato |
| `salice_chiesa_madre` | `Modelli/salice_chiesa_madre.py` | Chiesa Madre di Santa Maria Assunta (Salice Salentino, ricostruita dopo il crollo del 1689, campanile di fine Settecento), sulle misure di tre foto (`Tools/sorgenti/salice_chiesa_madre`): ali (`ala`), tre ordini (`primo_ordine`, `secondo_ordine`, `terzo_ordine`) coi cornicioni che seguono le lesene (`risalti`, `cornicione`), portale (`portale`, `fregio_verticale`), statue (`sculture`), guglie, volute e croce, gradinata, navate e transetto, campanile con balaustrata, tamburo aperto (`lanterna`) e maioliche in rilievo (`cupola`). Fianco sinistro e retro (`dietro`) sono stimati |
| `torrecolimena_torre` | `Modelli/torrecolimena_torre.py` | Torre Colimena (torre costiera, 1568), sulle misure di quattro foto (`Tools/sorgenti/torrecolimena_torre`): pelle dei muri corso per corso (`parete`), dove `nord`, `ovest` e `mare` scelgono il materiale di ogni concio (intonaco, pietra consumata, colata scura); cordoni, mensole, caditoie e merli (`corona`), stanze sul terrazzo (`stanze`), canna a obelisco (`camino`), scala su tre archi (`scala`), rampicanti (`edera`). Da lontano un telo liscio dietro la pelle (`fondo_lontano`) chiude i vuoti delle pietre piccole. Le piante a terra sono `arredi` del luogo. Lato mare e levante stimati |
| `sanfoca_torre` | `Modelli/sanfoca_torre.py` | Torre di San Foca (torre costiera, 1568), sulle misure di quattro foto (`Tools/sorgenti/sanfoca_torre`): ogni faccia è un piano solo tagliato lungo i bordi di nicchie, finestre e macchie (`faccia`, `triangola`); dove l'intonaco è sporco lo decide `sporco`, in cinque toni, e `contorni` ne disegna i confini. Spigoli e orlo arrotondati (`spigoli`), porta (`porta`), terrazzo, piazzola e muretti. Da lontano la pelle si rifà più semplice (`pelle(..., lontano)`). Tutto sale di `ALZA` sul terreno del gioco. Le piante a terra sono `arredi` del luogo |
| `cutrofiano_chiesa_madre` | `Modelli/cutrofiano_chiesa_madre.py` | Chiesa Madre di Santa Maria della Neve (Cutrofiano, facciata di Pietro Micheli, 1894), sulle misure di due foto (`Tools/sorgenti/cutrofiano_chiesa_madre`). Le altezze della ricetta partono dal piede della Carta Tecnica: `main` alza tutto di `QS` per avere lo zero sulla strada. Primo ordine coi triglifi (`primo_ordine`, `trabeazione`), portale con stemma e statuina (`portale`), rosoni a stella (`traforo`), attico con volute e vasi (`attico`), finestrone e frontone (`secondo_ordine`, `finestra`, `frontone`), sagrato e rampa con ringhiera (`sagrato`), fianchi che seguono la pianta vera (`fianco`), campanile, lanterna e maioliche (`campanile`, `lanterna`, `cupola`). Retro, abside e sagrestia sono stimati ![](modelli/cutrofiano_chiesa_madre.png) |
| `sogliano_annunziata` | `Modelli/sogliano_annunziata.py` | Chiesa di Maria Santissima Annunziata (Sogliano Cavour, 1660) e facciata del Municipio, sulle misure di due foto (`Tools/sorgenti/sogliano_annunziata`). Facciata con paraste, trabeazione e dentelli (`facciata`), nicchie a conchiglia coi due santi (`nicchia`), finestrone datato (`finestrone`), stemma (`stemma`), portale con colonne, volute, statua e guglie (`portale`, `fastigio`), ex convento con arco e bandiere (`municipio`, `androne`, `bandiera`). `gobba` fa le sagome smussate che si vedono da lontano. Fianco, retro e campaniletto (`navata`, `torretta`) sono stimati ![](modelli/sogliano_annunziata.png) |
| `corsano_immacolata` | `Modelli/corsano_immacolata.py` | Chiesa dell'Immacolata (Corsano, Settecento), sulle misure di due foto e delle ortofoto (`Tools/sorgenti/corsano_immacolata`). Le piante dei due ordini sono `BASSO` e `ALTO` (metà destra, con la campata laterale piegata di mezzo metro); `muri`, `ordine_basso`, `ordine_alto`, `capitello_ionico`; portale coi riccioli (`portale`, `fusto`), `finestrone`, `fastigio` col campanile a vela, `guglia`; navata bassa coi contrafforti (`fianchi`, `CONTRAFFORTI`), `sagrato`. Santi, Madonna e foglie in `sculture` ![](modelli/corsano_immacolata.png) |
| `corsano_santa_sofia` | `Modelli/corsano_santa_sofia.py` | Chiesa di Santa Sofia (Corsano, 1934-1939), sulle misure di tre foto, delle ortofoto e della Carta Tecnica (`Tools/sorgenti/corsano_santa_sofia`). `archetti`, `finestra` con la grata, `fronte_navatella`; il fianco ovest è lo specchio di quello est ![](modelli/corsano_santa_sofia.png) |
| `corsano_san_biagio` | `Modelli/corsano_san_biagio.py` | Chiesa di San Biagio (Corsano, 1967), sulle misure di tre foto e delle ortofoto (`Tools/sorgenti/corsano_san_biagio`). Esagono col tetto a sei falde (`tetto`), portico e pedana, campanile a tre punte; la statua è in `santo` ![](modelli/corsano_san_biagio.png) |
| `corsano_san_bartolo` | `Modelli/corsano_san_bartolo.py` | Cappella di San Bartolo (Corsano, 1714), da una foto sola e dalla pianta (`Tools/sorgenti/corsano_san_bartolo`). `facciata`, `porta`, `vela`, `lato_strada` col portale murato; la pietra scrostata è la texture `pietra` ![](modelli/corsano_san_bartolo.png) |
| `noha_orologio` | `Modelli/noha_orologio.py` | Torre dell'orologio e casa accanto (Noha, 1861), sulle misure di tre foto risolte insieme (`Tools/sorgenti/noha_orologio`). `casa`, `finestra_grande`, `balcone` con la `ringhiera` a lira; `torre` con specchio, targa e quadrante; `cella` con le campane e `tetto_cella`; `casetta` bianca. Aquila, stemma e fregio in `sculture` ![](modelli/noha_orologio.png) |
| `noha_casiceddhre` | `Modelli/noha_casiceddhre.py` | Le Casiceddhre (Noha, primo Novecento), tre case in miniatura sul terrazzo sopra un portale (`Tools/sorgenti/noha_casiceddhre`). `muro` col portone; `casa_torre`, `casa_balcone` (`balconcino` traforato), `casa_cupola`. `guscio` fa i muri coi vani veri su quattro lati, `lati` gira il piano di lavoro sulle facce ![](modelli/noha_casiceddhre.png) |
| `casarano_casaranello` | `Modelli/casarano_casaranello.py` | Santa Maria della Croce, detta Casaranello (V secolo), sulle misure di quattro foto risolte insieme (`Tools/sorgenti/casarano_casaranello`). `facciata` con `portale`, `rosoncino`, `cornice` e le due sante; `fianco_nord`, `navate`; `muro_pietra` fa le pareti di blocchi e pietrame con la finestra ad arco; `transetto`, `coro`, `braccio_sud` col campaniletto a vela; `casetta`. `tufo` e `pietrame` disegnano le texture dei muri irregolari ![](modelli/casarano_casaranello.png) |
| `casarano_annunziata` | `Modelli/casarano_annunziata.py` | Chiesa di Maria Santissima Annunziata (Casarano, 1699-1712), su due foto risolte insieme (`Tools/sorgenti/casarano_annunziata`). Da riusare: `nicchia` (conchiglia fra lesene doppie, col santo), `candelabra` e `capitello_portale`, `voluta_angelo`, `urna` a spicchi, `pilastrino_angolo`, `gradino`/`scalinata` con gli angoli tagliati, `campanile` a vela |
| `casarano_castello_pio` | `Modelli/casarano_castello_pio.py` | Castello Pio (Casarano, villa neogotica di fine Ottocento), su sette foto risolte insieme (`Tools/sorgenti/casarano_castello_pio`). Da riusare: `coronamento` (archetti, fascia a costole e merli lungo una pianta), `merlo` e `merlo_coda`, `bifora`, `loggetta`, `traforata` (balcone a quadrifogli), `balcone_dietro` con le `mensola_tonda`, `balaustrini` anche in salita, `crociera`, `ciuffo` (piante in vaso e cespugli), `palmetta` |
| `galatone_chiesa_madre` | `Modelli/galatone_chiesa_madre.py` | Chiesa Madre di Galatone (Collegiata dell'Assunta, 1591-1595), sulle misure di due foto con la fotocamera ricostruita, ortofoto e Carta Tecnica (`Tools/sorgenti/galatone_chiesa_madre`): primo ordine a lesene ioniche con l'arco cieco del portale, secondo con monofore strombate (`finestra_alta`) e la bifora fra due colonne (`centro`, `frontone`), attico a nicchie e mensole; navata, cappelle, transetto, coro; campanile a tre piani fatto faccia per faccia (`edicola`, `bifora`, `monofora`) (57k triangoli). Retro e fianco destro stimati |
| `galatone_castello` | `Modelli/galatone_castello.py` | Castello di Galatone (Palazzo marchesale Belmonte Pignatelli), sulle piante del rilievo e su cinque foto con la fotocamera ricostruita (`Tools/sorgenti/galatone_castello`): torre a scarpa (`sbieco` inclina i muri coi loro fori), portale a raggiera con le semicolonne a bugne, palazzo con finestre scolpite e lesena d'angolo, due ali con gli archetti pensili, scuderia, frantoio (35k triangoli). Ogni muro si disegna in piano con `piano()`, `est()`, `ovest()`, `dietro()`; i fori sono veri (`scultura.solido`). Si entra nel cortile, le stanze sono chiuse |
| `lecce_rosario` | `Modelli/lecce_rosario.py` | Basilica di San Giovanni Battista al Rosario (Lecce), modellata sulle misure di quattro foto (`Tools/sorgenti/lecce_rosario`): due ordini di lesene coi capitelli a cavalli e ad aquile, colonne a fasce elicoidali, portale con San Domenico fra gli arabeschi, nicchie coi santi, medaglie, balaustre coi putti sui globi, vasi di fiori, finestrone strombato, frontone spezzato; tiburio ottagonale a coppi, bracci, cappelle, terrazze curve, campanile mozzo, sagrato a gradini (198k triangoli). Fianchi e retro stimati |
| `lecce_san_matteo` | `Modelli/lecce_san_matteo.py` | Chiesa di San Matteo (Lecce), modellata sulle misure di cinque foto (`Tools/sorgenti/lecce_san_matteo`): facciata borrominiana convessa sotto e concava sopra, squame e punte di diamante, colonna strigliata, cornicione su mensole a S, portale con le mensole a riccio, edicola, serliana, nicchie, pinnacoli, fastigio e croce di ferro; navata, presbiterio e altezze dalla Carta Tecnica Regionale, tre coppie di finestre per lato, trifora e campanile a vela sul retro, epigrafi del 1667 e del 1700, sagrato curvo (119k triangoli) |
| `lecce_sedile` | `Modelli/lecce_sedile.py` | Sedile e chiesetta di San Marco (Lecce, Piazza Sant'Oronzo), sulle misure di cinque foto (`Tools/sorgenti/lecce_sedile`): pilastri con le colonne chiuse dentro gli ovali, arconi acuti con ghirlanda, trofei d'armi scolpiti, stemma della città e stemma reale, loggia a tre archi sui quattro lati, gradinata; dentro si entra: crociera dipinta, camino, busto di Carlo di Borbone, statua antica di Sant'Oronzo; San Marco col portale intagliato, il leone alato e l'oculo (124k triangoli) |
| `lecce_castello` | `Modelli/lecce_castello.py` | Castello Carlo V (Lecce), sulla pianta del rilievo e su sei foto (`Tools/sorgenti/lecce_castello`): mura a scarpa con cordone, quattro bastioni a punta, troniere, due porte con gli stemmi, fossato con le casermette, Torre Magistra, cortile con portico, loggia, muro diroccato con la finestra rinascimentale, cappella e scavo archeologico scavato davvero nel terreno; percorribile da porta a porta, nel fossato e sugli spalti (78k triangoli) |
| `lecce_anfiteatro` | `Modelli/lecce_anfiteatro.py` | Anfiteatro romano (Lecce), la parte scoperta, su rilievo laser, ortofoto e cinque foto (`Tools/sorgenti/lecce_anfiteatro`): pianta scritta in coordinate dell'ellisse (`Q(s, r)`), arena e gradinate, camminamento, pilastri e archi in rovina, scavato nel terreno con `scavo`; percorribile dalla piazza all'arena (50k triangoli) |
| `lecce_santirene` | `Modelli/lecce_santirene.py` | Chiesa di Sant'Irene dei Teatini (Lecce), su cinque foto con la fotocamera ricostruita (`Tools/sorgenti/lecce_santirene`): piante dei due ordini scritte come linee spezzate (`BASSA`, `ALTA`, `ATTICO`) che guidano trabeazioni e dentelli, foglia d'acanto fatta a mano (`foglia_acanto`), festoni a scaglie (`festone`), lettere incise larghe quanto quelle vere (`scritta`), statua e lupa scolpite (129k triangoli) |
| `lecce_porta_rudiae` | `Modelli/lecce_porta_rudiae.py` | Porta Rudiae (Lecce, 1703), sulle misure del rilievo pubblicato (`Tools/sorgenti/lecce_porta_rudiae`): `fronte` con colonne, busti e nicchie; `trabeazione`, `fastigio` coi santi, `passaggio` a volta, `interno` verso Via Libertini. `vescovo` (santo con la mitria), `baccellato` (vaso a spicchi) e `portico` (muro con l'arco) si riusano. Le scritte le fa `Modelli/lettere.py`: lettere a tratti con pochi triangoli ![](modelli/lecce_porta_rudiae.png) |
| `lecce_porta_san_biagio` | `Modelli/lecce_porta_san_biagio.py` | Porta San Biagio (Lecce, 1774), da una foto frontale in scala (`Tools/sorgenti/lecce_porta_san_biagio`): `dadi` con le colonne, `arcone` con gli stemmi, `trabeazione` dorica con mensole, `fastigio` con lapide, volute e santo, `passaggio` che si allarga verso il centro ![](modelli/lecce_porta_san_biagio.png) |
| `lecce_teatro` | `Modelli/lecce_teatro.py` | Teatro romano (Lecce), da una foto a piombo, due foto dalla strada e le ortofoto (`Tools/sorgenti/lecce_teatro`): `cavea` a cerchi (`pol(raggio, gradi)`, un `blocco` alla volta; da lontano `da_lontano`), `palco` coi solchi, `recinto` coi muri e i finestroni, `casa` e `convento` come fondali, scavato nel terreno con `scavo`; si scende fino all'orchestra ![](modelli/lecce_teatro.png) |
| `sancataldo_faro` | `Modelli/sancataldo_faro.py` | Faro di San Cataldo (Lecce, 1897), su cinque foto con la fotocamera ricostruita (`Tools/sorgenti/sancataldo_faro`): torre a otto facce inclinate con le finestre vere (`faccia`, `lastra_inclinata`), capitello e ballatoio a ottagono (`ottagono`), lanterna con la lente, casa con cornicione e toro (`giro`), recinto con intonaco scrostato (`muretto`), cortile rialzato con la rampa; si sale fino alle due porte (13k triangoli) |
| `otranto_san_pietro` | `Modelli/otranto_san_pietro.py` | Basilica di San Pietro (Otranto), bizantina, su sei foto con la fotocamera ricostruita (`Tools/sorgenti/otranto_san_pietro`): ogni parete si lavora nel suo piano (`vai`), muri a strisce coi vani ad arco (`muro`), absidi a spicchi (`abside`), falde e file di coppi (`falda`, `coppo`), macchie di conci e intonaco lette sulle foto raddrizzate (`rappezzo`, `cunei`); si sale fino alla porta (18k triangoli) |
| `corigliano_chiesa_madre` | `Modelli/corigliano_chiesa_madre.py` | Chiesa Madre di San Nicola (Corigliano d'Otranto), su sei foto con la fotocamera ricostruita (`Tools/sorgenti/corigliano_chiesa_madre`): archetti trilobati fatti come una striscia sola (`striscia`, `fascia_archi`), portale con girali a voluta (`voluta`, `tralcio`), colonne a candelabra, lunetta con tre statue, rosone traforato, sagrato con balaustre a ellisse e aiuole; si sale fino alla porta (92k triangoli) |
| `santamaria_quattro_colonne` | `Modelli/santamaria_quattro_colonne.py` | Quattro Colonne (Santa Maria al Bagno), su cinque foto, ortofoto e carta (`Tools/sorgenti/santamaria_quattro_colonne`): una torre sola scritta in `u, v` e girata quattro volte, rottura a rete irregolare con texture di pietrame, terrazza, rotonda, scala e cancello; percorribile (38k triangoli) |
| `maglie_duomo` | `Modelli/maglie_duomo.py` | Duomo di San Nicola a Maglie, modellato sulle misure di dieci foto (`Tools/sorgenti/maglie_duomo`): facciata ondulata settecentesca con una sola pianta spezzata che tutte le cornici seguono (`corsa`), capitelli rococò, portale con stemma e putti, quadrifoglio, volute con foglie d'acanto; navate, transetto, coro, campanile a cinque piani con balaustre, campane, vasi e cupolino a zig-zag verde, bianco e ocra; sagrato a tre gradini coi lampioni (139k triangoli) |
| `gallipoli_cattedrale` | `Modelli/gallipoli_cattedrale.py` | Cattedrale di Sant'Agata (Gallipoli), tutta modellata sulle misure di quattro foto (`Tools/sorgenti/gallipoli_cattedrale`): primo ordine a lesene scanalate con portale, porte laterali e nicchie coi santi, attico a balaustra, ordine alto col finestrone fra le erme, volute, frontoni spezzati e arco in cima, statue; fianco in carparo, navata bianca ad arconi, transetto, crociera, coro, campanile con orologio, meridiana e due campane (149k triangoli). Retro e fianco destro stimati |
| `gallipoli_purita` | `Modelli/gallipoli_purita.py` | Santa Maria della Purità (Gallipoli, 1662-65), sulle misure di quattro foto risolte insieme (`Tools/sorgenti/gallipoli_purita`). `attico` con `voluta`, `pilastrino` e `pilone`; `fianco`, `presbiterio`, `campanile`, `portale`, `croce_passione`. I pannelli di maiolica si disegnano con `Tela` (campiture piatte misurate in piastrelle) e `dipingi` li stende interi sulla loro faccia: da riusare per altre maioliche e affreschi ![](modelli/gallipoli_purita.png) |
| `tricase_san_domenico` | `Modelli/tricase_san_domenico.py` | San Domenico (Tricase, 1688), sulle misure di quattro foto risolte insieme (`Tools/sorgenti/tricase_san_domenico`). Gli stucchi sono contorni letti dalla foto raddrizzata (`CAMPO_ALTO`, `MEDAGLIA`, `MASCHERA`...): `liscio` li arrotonda e `stucco` li ritaglia nell'intonaco, da riusare per altre facciate barocche dipinte. `portale` con `edicola`, `mezzo_busto` e `putto`; `scalinata`, `navata`, `cappelle`, `campanile`. In `masse` le scale sono piani inclinati, così si sale a piedi ![](modelli/tricase_san_domenico.png) |
| `melpignano_san_giorgio` | `Modelli/melpignano_san_giorgio.py` | Chiesa di San Giorgio, Torre dell'Orologio e Cappella dell'Assunta (Melpignano), sulle misure di cinque foto risolte insieme (`Tools/sorgenti/melpignano_san_giorgio`). Da riusare: `conci` (muro di pietra pulito, coi giunti sottili), `colatura` (macchie d'acqua sotto le cornici, disegnate sul muro), `finestra` (mistilinea, da un mezzo contorno), `finestra_traforata` (transenna a ottagoni), `lampione` a cinque globi, `ordine_orologio` coi numeri romani, `castello` (ferro battuto a riccioli), `san_giorgio` (gruppo a cavallo). `da_lontano` rimette sagome semplici dove la versione da lontano perde i pezzi piccoli ![](modelli/melpignano_san_giorgio.png) |
| `soleto_assunta` | `Modelli/soleto_assunta.py` | Chiesa Madre dell'Assunta (Soleto), sulle misure di sette foto agganciate alla Guglia, che era già misurata (`Tools/sorgenti/soleto_assunta`). Da riusare: `nord`, `sud` e `faccia` (piano di lavoro su un fianco, con le stesse misure della pianta), `finestrone` (strombo ad arco con la grata chiara), `conci` anche con la malta chiara, `striscia` (fili d'acqua sottili), `contrafforte`, `campanile` con le campane sul ceppo di ferro, `portale_laterale` con le mensole a voluta, `rosone` a raggiera. Nell'immagine c'è anche la Guglia, che è un altro modello ![](modelli/soleto_assunta.png) |
| `soleto_santo_stefano` | `Modelli/soleto_santo_stefano.py` | Chiesa di Santo Stefano (Soleto, Trecento), sulle misure di sette foto risolte insieme (`Tools/sorgenti/soleto_santo_stefano`). Da riusare: `ghiera` e `mensola` per gli archetti a scala, `tarlata` e `vermi` per la pietra mangiata dal sale (un rilievo a griglia, niente buchi ritagliati), `rilievo` per foglie e ghiere consumate |
| `copertino_basilica` | `Modelli/copertino_basilica.py` | Basilica di Santa Maria ad Nives (Copertino), su cinque foto riportate alla stessa pianta (`Tools/sorgenti/copertino_basilica`). Da riusare: `facce_torre` e `anello_torre` per un campanile uguale sui quattro lati, `finestrone` per le finestre a pera barocche, `capitello`, `tralci` e `ovoli` per i portali, `leone` |
| `copertino_san_giuseppe` | `Modelli/copertino_san_giuseppe.py` | Santuario di San Giuseppe (Copertino), su due foto riportate alla stessa pianta (`Tools/sorgenti/copertino_san_giuseppe`). Da riusare: `doppia` e le mezze piante `MURO1`/`TRAB1` per una facciata curva coi pilastri girati, `volute`, `fastigio`, `tiburio`, la texture `carparo` a blocchi |
| `copertino_rosario` | `Modelli/copertino_rosario.py` | Chiesa della Beata Vergine del Rosario a Copertino, sulle misure di una foto sola di tre quarti (`Tools/sorgenti/copertino_rosario`). Da riusare: `mattoni` (texture di mattoncini lunghi, col contrasto dei giunti a scelta), `traforo` (grate di pietra a ovali in fila o a maglie sfalsate, con poche sbarre da lontano), `lontana` e `_verso` (pezzo semplice per il modello lontano con le facce già girate in fuori), `faccia` (lavorare sui quattro lati di un campanile), `orologio`, `recinto`, `_cristo` e `_dolente` (calvario). ![](modelli/copertino_rosario.png) |
| `tricase_nativita` | `Modelli/tricase_nativita.py` | Chiesa Madre della Natività con l'arco di Porta Terra (Tricase), sulle misure di due foto agganciate alla pianta (`Tools/sorgenti/tricase_nativita`). Da riusare: `curvo` (tutto quello che si disegna dentro segue un muro concavo), `blocco` (un volume da una pianta qualsiasi), `ovale`, `cuscino`, `ventaglio` (conchiglia), `capitello` di foglie, `nicchione` con la volta, `grata`, `volta` dell'arco con l'intonaco caduto, `medaglione`. `RIALZO` alza tutto di mezzo metro sulla piazza che il gioco mette in piano. Nell'immagine c'è anche Palazzo Gallone, che è un altro modello ![](modelli/tricase_nativita.png) |
| `lecce_torre_parco` | `Modelli/lecce_torre_parco.py` | Torre del Parco (Lecce, 1419) col fossato, il ponte, la terrazza sui due archi del viale e lo scalone, sulle misure di sei foto risolte insieme (`Tools/sorgenti/lecce_torre_parco`). Da riusare: pelle di pietra curva coi conci più chiari e consumati, merli e sporti su una torre tonda, fossato (`SCAVO`, uguale allo `scavo` di `world.json`; la parete di roccia va esclusa da `togli_nascoste` con `tieni=parete` e girata verso l'interno), aquila a due teste, pergole. ![](modelli/lecce_torre_parco.png) |
| `santacaterina_torre` | `Modelli/santacaterina_torre.py` | Torre Santa Caterina (marina di Nardò), sorella di Torre Colimena, sulle misure di quattro foto risolte insieme (`Tools/sorgenti/santacaterina_torre`). Da riusare: scalone fuori squadra fatto con un telaio obliquo (`OBLIQUO`: x resta sull'asse della scala), parapetti con la copertina tonda (`cimasa`, `copri`), passaggi sotto la scala più stretti dell'arco (`ARCHI` e `DENTRO`), torre su un pendio col punto del luogo spostato dove il terreno è in piano (`AVANTI`) e i muri che scendono dietro. ![](modelli/santacaterina_torre.png) |
| `lecce_teatro_apollo` | `Modelli/lecce_teatro_apollo.py` | Teatro Apollo (Lecce): portico corinzio, torre scenica e palazzetto sul retro, sulle misure di sette foto risolte insieme (`Tools/sorgenti/lecce_teatro_apollo`). Da riusare: capitello corinzio tondo visto da ogni lato (`capitello`), mensola a doppia voluta con conchiglia e boccioli (`mensola`), cornicione con ovoli e dentelli su fondo scuro (`profilo_cornicione`, `uovo`, `dentelli`), finestra a timpano curvo con ghirlanda (`finestra_nobile`), balcone traforato (`balcone`), scritta a lettere di pietra con la versione piatta da lontano (`lettera`). Chi importa `lecce_santirene` deve rimettere a posto `kit.P` (`_P`): quel file alza tutto di 1,1 m. ![](modelli/lecce_teatro_apollo.png) |
| `gallipoli_buona_morte` | `Modelli/gallipoli_buona_morte.py` | Chiesa della Confraternita di San Giuseppe e della Buona Morte (Gallipoli), sulle misure di due foto dalla via (`Tools/sorgenti/gallipoli_buona_morte`). Da riusare: muro d'intonaco lungo in tre texture da 7 m che continuano una nell'altra senza giunta, con le colature solo sotto la cimasa (`intonaco`), intonaco stinto a grappoli di chiazze e piede umido che segue la discesa della via (`scrostature`), fondi più scuri dietro foglie e ovoli perché il rilievo si legga anche all'ombra (`fondo`), muro che piega (`piega`), pietra bucherellata dal sale (`tufo`), ringhierina col cestello (`ringhiera`), cartello turistico (`cartello`), terrazza col parapetto da una pianta qualsiasi (`vasca`). ![](modelli/gallipoli_buona_morte.png) |
| `gallipoli_angeli` | `Modelli/gallipoli_angeli.py` | Santa Maria degli Angeli (Gallipoli), sulle misure di due foto (`Tools/sorgenti/gallipoli_angeli`). Da riusare: pannello di maioliche dipinto dallo script con pennellate vere (`gallipoli_angeli_maiolica.py`) e tagliato su due texture da 256 px, fastigio a volute con fascia che segue il profilo, cherubino, palmetta e festone (`gallipoli_angeli_figure.py`), vaso a spicchi, lanterna quadrata su mensola, `parete()` per i muri fuori squadra | ![](modelli/gallipoli_angeli.png) |
| `gallipoli_san_domenico` | `Modelli/gallipoli_san_domenico.py` | San Domenico al Rosario (Gallipoli), sulle misure di due foto (`Tools/sorgenti/gallipoli_san_domenico`). Da riusare: `faccia()` per lavorare su muri girati e sul loro specchio, `scindi()` (le sculture si dividono in parti in vista e incavi più scuri), `conca()` (conchiglia di nicchia), `scanalata()` (lesene), `in_fila()` con le foglie inclinate lungo le cornici, `cespo()` e `riccio()` (acanto arricciato), carparo a corsi disuguali con la calce che sborda | ![](modelli/gallipoli_san_domenico.png) |
| `gallipoli_crocifisso` | `Modelli/gallipoli_crocifisso.py` | Oratorio del Santissimo Crocifisso (Gallipoli), sulle misure di una panoramica e di una foto (`Tools/sorgenti/gallipoli_crocifisso`). Da riusare: urne a spicchi con fiori e conchiglie (`vasi()` in `gallipoli_crocifisso_figure.py`), mascherone col viso più fine del resto (`testa()`), `pettine()` (fascia a scanalature), `rullo()` e `occhio()` (volute delle mensole), `scritta()` (lettere dipinte a tratti), `incavi()` (le facce chiuse fra le sculture prendono la tinta scura), `zpav()` e `bordo()` (marciapiede che segue la strada in pendenza) | ![](modelli/gallipoli_crocifisso.png) |
| `gallipoli_immacolata` | `Modelli/gallipoli_immacolata.py` | Oratorio dell'Immacolata Concezione (Gallipoli), sulle misure di una panoramica (`Tools/sorgenti/gallipoli_immacolata`). Da riusare: `soffio()` (rumore sfumato che si ripete senza giunte e senza quadretti), `scrostata()` e `velata()` (tinta a calce caduta a scaglie o consumata a puntini), `ritocchi()` (cornicione scrostato fascia per fascia), `tegole()` (fila di coppi tondi), `foglia()`, `aloe()`, `crassula()` e `cespuglio()` in `gallipoli_immacolata_figure.py` | ![](modelli/gallipoli_immacolata.png) |
| `gallipoli_santa_cristina` | `Modelli/gallipoli_santa_cristina.py` | Cappella di Santa Cristina sul porto di Gallipoli, sulle misure di una foto (`Tools/sorgenti/gallipoli_santa_cristina`). Da riusare: `tetto` (due falde di coppi veri, uno per uno, che da lontano diventano due piani dipinti), `quadrifoglio` (contorno a quattro lobi), `frontoncino` (timpano di tufo consumato), `palle` (dissuasori di pietra), `leggio` (pannello turistico inclinato con la targa sotto, senza scritte vere). ![](modelli/gallipoli_santa_cristina.png) |
| `galatone_porta_san_sebastiano` | `Modelli/galatone_porta_san_sebastiano.py` | Porta San Sebastiano a Galatone, sulle misure di due foto (`Tools/sorgenti/galatone_porta_san_sebastiano`). Da riusare: `risalti` (pianta di una cornice che gira attorno alle colonne), `corroso` (spezza una cornice lunga e la muove di pochi millimetri: sembra consumata), `gobba` con `scultura.onda` (cornicione dritto che al centro sale ad arco), `conci_mossi` (conci che sporgono appena, contro l'effetto carta da parati), `passaggio` (volta a botte che si allarga), `pinnacoli` (vaso e fiamma), `santo` (figura intera letta in pixel sulla foto, coi capelli che girano con la testa). ![](modelli/galatone_porta_san_sebastiano.png) |
| `galatone_san_sebastiano` | `Modelli/galatone_san_sebastiano.py` | Chiesa di San Sebastiano a Galatone, sulle misure di tre foto risolte insieme (`Tools/sorgenti/galatone_san_sebastiano`). Da riusare: `carparo` (conci con tinte vicine, giunti sottili e buchi a gruppi, come la pietra mangiata dal mare), `intonaco` (calce bianca con chiazze e colature), `cornice` e `pianta` (la stessa pianta di lesene per tutte le fasce, ricca da vicino e con pochi punti da lontano), `conca` (nicchia col catino liscio o a conchiglia), `finestrone` (transenna a fori veri, giro di perle, tettoia che sale al centro con `onda`), dentelli col fondo scuro che si leggono da lontano, muro accanto lavorato con `leuca_daniele.lato`; in `galatone_san_sebastiano_figure.py` ricciolo a palla per i bordi dei frontoni, vaso, pinnacolo e fastigio di foglie, scudi, `rosa`, grottesche a moduli. ![](modelli/galatone_san_sebastiano.png) |
| `casarano_san_domenico` | `Modelli/casarano_san_domenico.py` | Chiesa di San Domenico a Casarano, sulle misure di una foto frontale (`Tools/sorgenti/casarano_san_domenico`). È la prima fatta con `Modelli/facciata.py`, i pezzi comuni alle chiese di cui si conosce bene solo la facciata: `prepara` (materiali, terreno e quota), `cornice` (ricca da vicino, leggera da lontano), `fascia` (mostre di archi e porte), `crosta`, `grata`, `scala`, `macchia`, `orecchie`, intonaci e conci, `costruisci` (pulizia, collisioni, versione da lontano, salvataggio). Da riusare qui: fianchi a gola con la cresta di pietra (`GOLA`), cornice ad arco ribassato (`_arco`), timpano spezzato, `corpo` e `tetto` per i volumi dietro. ![](modelli/casarano_san_domenico.png) |
| `casarano_immacolata` | `Modelli/casarano_immacolata.py` | Chiesa dell'Immacolata a Casarano con l'edificio basso accanto, sulle misure di una foto sola di tre quarti (`Tools/sorgenti/casarano_immacolata`). Ha aggiunto a `Modelli/facciata.py`: `gronda` (file di coppi sull'orlo di una cornice, anche alla romana), `spostato` (portali e finestre fuori asse), `tetto`, `dipinto` (riquadro affrescato sbiadito nella texture). Da riusare qui: `blocco` (volume a pianta qualsiasi col cordolo), `finestrina`, `vaso` a spicchi, `_velata` e `_angelo` (statue consumate viste da lontano), capitello ionico coi rotoli sul fianco, `conchiglia` (mezza cupola aperta). ![](modelli/casarano_immacolata.png) |
| `gallipoli_canneto` | `Modelli/gallipoli_canneto.py` | Santuario di Santa Maria del Canneto (Gallipoli), sul porto, sulle misure di tre foto risolte insieme (`Tools/sorgenti/gallipoli_canneto`). Da riusare: loggia ad archi con pianta a risalti (`pianta_loggia`, `loggia`), volte a crociera col profilo ribassato (`quota_volta`, `volte`), ghiera scolpita con la mensola in chiave (`ghiera`), cancellata con le punte a lancia che da lontano resta leggera e si vede dai due lati (`cancello`, `due_facce`), `fianco` per lavorare sui muri laterali con le stesse funzioni della facciata, porte e finestre semplici per la versione leggera (`porta`, `finestrella`). ![](modelli/gallipoli_canneto.png) |
| `gallipoli_sacro_cuore` | `Modelli/gallipoli_sacro_cuore.py` | Chiesa del Sacro Cuore a Gallipoli, sulle misure di una foto sola di fronte (`Tools/sorgenti/gallipoli_sacro_cuore`). Da riusare: `pilastri` e `portali` (coste e gradoni a triangolo), `travertino`, `filari`, `blocchi` e `zigzag` (texture di pietra), `archetti` (archetti pensili, lisci da lontano), `cancellata` con `_quadrifoglio` e `muretto` (seguono il terreno), `ulivo` e `siepe` (masse scure e foglioline a una faccia per parte, le foglie spariscono da lontano), `panchina`. ![](modelli/gallipoli_sacro_cuore.png) |
| `lecce_gesu` | `Modelli/lecce_gesu.py` | Chiesa del Gesù (Lecce), sulle misure di tre foto risolte insieme (`Tools/sorgenti/lecce_gesu`). Da riusare: scaglie a scudetto su fondo scuro (`squama`), con cui si fanno ghirlande e code (`ghianda`) e penne d'uccello (`penne`); testina con le ali ripiegate (`cherubino`), angelo di profilo in preghiera (`angelo`, `with_ali`), ovale raggiato (`ovale`), merletto a losanghe (`merletto`), triglifi e simboli della Passione (`triglifo`, `metopa`), volute col ricciolo (`volute`), capitello semplice per la versione leggera (`capitello_lontano`). I fondi scuri (`OM`) stanno in `lod1_via`: da lontano, senza gli intagli davanti, sembrerebbero buchi. ![](modelli/lecce_gesu.png) |
| `lecce_santa_chiara` | `Modelli/lecce_santa_chiara.py` | Chiesa di Santa Chiara (Lecce), sulle misure di tre foto risolte insieme (`Tools/sorgenti/lecce_santa_chiara`). Da riusare: facciata che si piega (`piano`: si lavora su ogni faccia della pianta come se fosse diritta, anche specchiata), conchiglia a spicchi dentro la calotta di una nicchia (`valva`), vaso di fiori (`vaso_fiori`), cartigli (`cartiglio_cuore`, `volu`), frutta in fila (`frutta`), stipiti a candelabra (`candelabra`), aula a pianta ottagonale col tetto a falde (`aula`), campanile a vela con le campane (`campanile`), scanalature e fogliame disegnati nella texture per la versione da lontano (`tinte_lontane`). ![](modelli/lecce_santa_chiara.png) |
| `lecce_grazia` | `Modelli/lecce_grazia.py` | Chiesa di Santa Maria della Grazia (Lecce), sulle misure di una foto frontale (`Tools/sorgenti/lecce_grazia`). Da riusare: statua ricalcata su una foto raddrizzata (`Figura`: `corpo` riempie la sagoma letta riga per riga, `piega` appoggia le pieghe sulla pelle, `tubo` fa braccia e lembi), testa coi ricci e la barba (`testa_santo`), cornici a dentelli e ovoli che seguono un arco o uno spiovente (`cornice_timpano`, `dentelli_su`, `uovo`), pinnacolo di foglie arricciate (`pigna`, `lingua`), conchiglia che in gioco non perde facce (`conchiglia`), gradinata a piramide (`gradinata`). ![](modelli/lecce_grazia.png) |
| `lecce_angelo` | `Modelli/lecce_angelo.py` | Chiesa di Sant'Angelo, o Santa Maria di Costantinopoli (Lecce), con la facciata rimasta a metà, sulle misure di due foto di scorcio (`Tools/sorgenti/lecce_angelo`). Da riusare: pieghe, penne e nervature **scolpite** nella pelle anche senza macchina fotografica (`incidi`, in metri), putto da nove giunture (`putto`), donna seduta (`seduta`), aquila a due teste con le penne incise, corona, foglia d'acanto (`catalogo`), fondo a sassolini dei rilievi (`grana`), nicchia col frontone a ricci e il vaso (`nicchia`), capitello ionico (`ionico`), volute laterali (`volute_laterali`), lettere in rilievo (`lettere`). ![](modelli/lecce_angelo.png) |
| `lecce_fulgenzio` | `Modelli/lecce_fulgenzio.py` | Chiesa di Sant'Antonio a Fulgenzio (Lecce), sulle misure di due foto (`Tools/sorgenti/lecce_fulgenzio`). Da riusare, per tutto quello che è gotico: `ogiva()` (arco acuto da imposta, mezza luce e cima) e `ghiera()` (archi concentrici del portale), `archetti()` rampanti, `bifora()`, `trifora()`, `colonnina()`, croci traforate (`croce_patente`, `croce_potenziata`), `faccia()` (si lavora su un lato e si ripete sugli altri), `lance()` (ringhiera a punte), `pilastro()`; `lichene()` (pietra coperta a metà dalla patina grigia), `patina()` (bronzo in quattro toni); **`GEMELLI`** (pezzi fini che da lontano spariscono, col loro sostituto fatto con `piana()` e `scatola()`: da 54 a 25 mila triangoli senza buchi). In `lecce_fulgenzio_figure.py`: `lunetta` col santo e la mula, `foglia`, `palmetta`, `cap_foglie`, `peduccio`. ![](modelli/lecce_fulgenzio.png) |
| `nardo_santantonio` | `Modelli/nardo_santantonio.py` | Chiesa di Sant'Antonio da Padova (Nardò), sulle misure di tre foto risolte insieme (`Tools/sorgenti/nardo_santantonio`). Da riusare: capitello composito di lesena (`capitello`), conchiglia a spicchi gonfi fra due rami di foglie (`conchiglia`), riquadro con gli angoli incavati (`mistilineo`, `riquadro`), nastro che si allarga e si stringe per volute e cartigli (`fascia`), finestrone a spalle e arco ribassato (`vano_alto`), transenna di ferro ad arco e catena (`archetto`, `catena`), palma nana in vaso (`palma`), lampione a quattro luci (`lampione`), intonaco a chiazze e colature che si ripete senza giunte (`intonaco`). ![](modelli/nardo_santantonio.png) |
| `nardo_carmine` | `Modelli/nardo_carmine.py` | Chiesa del Carmine e portale del convento (Nardò), sulle misure di quattro foto e una panoramica risolte insieme (`Tools/sorgenti/nardo_carmine`). Da riusare: sculture disegnate in metri (`nardo_carmine_figure.py`: leone seduto, Padre Eterno a mezzo busto, angioletti, fregio di girali col toro e i putti, angelo, Annunziata), pietra consumata a scaglie (`rotta`), arcone con la volta a cassettoni (`arcone`, `spazio`), zoccolo di grossi blocchi col fondo delle fughe che non viene potato (`blocchi`, `FONDI`), loggia ad arco mistilineo (`loggia`, `finestrone`), portale con iscrizione incisa (`portale_convento`, `scritta`), cancello aperto e androne a volta (`anta`, `androne`). ![](modelli/nardo_carmine.png) |
| `nardo_san_francesco_paola` | `Modelli/nardo_san_francesco_paola.py` | Chiesa di San Francesco da Paola a Nardò, sulle misure di una foto sola di fronte (`Tools/sorgenti/nardo_san_francesco_paola`). Da riusare: `modana` (cornice che segue una pianta con lesene doppie e spigolo tondo, senza ripiegarsi negli angoli), `rilievo` (ogni scultura con la sua copia leggera per il modello lontano), `al_piano` (punti letti sul muro riportati alla loro sporgenza vera), `_foglia` e `_voluta` (capitello composito), `cartiglio` inclinato in avanti, `scalinata` a mezza ellisse. ![](modelli/nardo_san_francesco_paola.png) |
| `nardo_santa_chiara` | `Modelli/nardo_santa_chiara.py` | Chiesa di Santa Chiara a Nardò, sulle misure di due foto di scorcio (`Tools/sorgenti/nardo_santa_chiara`). Da riusare, tutto in `facciata.py`: `linea` e `modana` (cornici che seguono una pianta di lesene, col risvolto giusto), `centina` (cornice diritta che in mezzo si alza ad arco: fastigi e cappelli di finestra) e `dadi_arco` (i suoi dentelli), `acanto` (foglia a coste per capitelli), `drappo` (panno a pieghe per i festoni), `rilievo` (scultura con la copia per il modello lontano). Nella ricetta: `capitello`, `_putto`, `_stemma`, `_rotte` (lastre consumate sull'orlo di un cornicione), `porta` a formelle. ![](modelli/nardo_santa_chiara.png) |
| `lecce_carmine` | `Modelli/lecce_carmine.py` | Chiesa del Carmine (Lecce), sulle misure di quattro foto risolte insieme (`Tools/sorgenti/lecce_carmine`). Da riusare: cupola a scaglie di maiolica col disegno a rombi (`cupola`: ogni scaglia ha sotto un filo di malta scura; da lontano calotta liscia e rombi piatti), lanterna traforata (`lanterna`), campanile quadrato fatto una volta e girato sui quattro lati (`torre_bassa`, `torre_alta`, con bugne, balaustre e tondi), ringhiera a esagoni (`ringhiera`), cornici mosse che seguono la pianta (`corsa`) con foglie e dentelli in fila (`fila`), vasi di frutta (`vaso_grande`), statue col velo e putti (`velo`, `putti`). `quota` e `arretra` spostano in alto o indietro tutto quello che si disegna dentro. ![](modelli/lecce_carmine.png) |
| `corigliano_torre_orologio` | `Modelli/corigliano_torre_orologio.py` | Torre dell'Orologio (Corigliano d'Otranto), sulle misure di due foto risolte insieme (`Tools/sorgenti/corigliano_torre_orologio`). Da riusare: quadrante coi numeri a bastone, le lancette e la cornice a ovoli (`quadrante`, `cifre`), testine con le ali a penne (`catalogo`), drappo annodato (`fiocco`), lapidi con righe illeggibili che non inventano parole (`righe_scritte`), muro grezzo con macchie senza giunte (`rustica`, `nebbia`), pietra coi licheni (`licheni`), vela coi riccioli e campane una sopra l'altra (`vela`, `campane`). ![](modelli/corigliano_torre_orologio.png) |
| `otranto_torre_orologio` | `Modelli/otranto_torre_orologio.py` | Torre dell'Orologio (Otranto), sulle misure di tre foto risolte insieme (`Tools/sorgenti/otranto_torre_orologio`), con la casetta accanto. Da riusare: muro di conci restaurati, ognuno col suo colore, malta chiara e resti d'intonaco (`conci_vivi`), quadrante coi numeri romani girati verso il centro (`quadrante`, `ROMANI`), mostra a tre lati per porte e finestre (`cornice`), campane coi ceppi di legno (`campane`), sportelli di lamiera con le feritoie, pluviale e cavi lungo il muro (`casetta`), vasi, ciuffi d'erba e rami secchi (`vaso`, `ciuffo`, `rami`). ![](modelli/otranto_torre_orologio.png) |
| `melpignano_palazzo_marchesale` | `Modelli/melpignano_palazzo_marchesale.py` | Palazzo Marchesale Castriota (Melpignano), sulle misure di cinque foto con la fotocamera ricostruita (`Tools/sorgenti/melpignano_palazzo_marchesale`); androne e cortile più bassi della strada, col terreno tolto (`scavo` nel luogo). Da riusare: `retro`, `est`, `ovest` (disegnare sugli altri lati con le stesse funzioni), `alzato` (tutto più in alto), `parola` (iscrizione stirata fra due punti misurati), `finestra` (timpano dritto o curvo coi festoni), `ovulo` e `fila_ovoli` (fregi), `tratto` (balaustra a campate sulle punte di diamante), `volta` e `rampa` (androne), `rovina` (muro rotto in cima). ![](modelli/melpignano_palazzo_marchesale.png) |
| `lecce_politeama` | `Modelli/lecce_politeama.py` | Teatro Politeama Greco (Lecce), sulle misure di tre foto con le fotocamere ricostruite (`Tools/sorgenti/lecce_politeama`). Da riusare per teatri, cinema e facciate dell'Ottocento: `lanterna` e `lampioni` (fanale a sei lati su mensola di ferro), `buccia` con la texture `scaglie` (zoccolo scalpellato), `ante` e `pannello` (portoni a riquadri con le borchie), `grata` (rombi sul vetro buio), `bugne`, `trabeazione`, `arcone` (arco che rompe il cornicione, con lunetta dipinta a strati sottili) e `maschera` nel catalogo delle sculture, `bacheca` e `locandina` (manifesti inventati, con titolo e data), `cespuglione` (fioriera tonda col cespuglio), `parete` e `capo` (piano di lavoro su un muro qualsiasi della pianta), `ferro_cavallo` (tetto della sala). ![](modelli/lecce_politeama.png) |
| `lecce_cartapesta` | `Modelli/lecce_cartapesta.py` | Bottega della cartapesta (Lecce), inventata (`Tools/sorgenti/lecce_cartapesta`). Da riusare per botteghe in cui si entra: `volta` (volta a stella leccese, ora `volta_stella` in `scultura.py`), `facciata` e `anta` (portone, vetrina e porta aperti), `bancone`, `trespolo`, `edicola`, `insegna`; per le statuette `santino` e `grande`, coi visi dipinti da `tratti`. Collisioni a scatole in `urti`. Anteprima: `Docs/Salento/modelli/lecce_cartapesta.png` |
| `lecce_studio_avvocato` | `Modelli/lecce_studio_avvocato.py` | Studio dell'avv. Carrozzo (Lecce), inventato (`Tools/sorgenti/lecce_studio_avvocato`). Da riusare per i palazzetti in cui si entra: `facciata` (balconi a petto d'oca, finestre con le grate), `portone` (stipiti a punte di diamante), `androne` (volta e scala), `studio` e `attesa` (libreria, scrivania, schedari, sedie). La volta a stella ora è `volta_stella` in `scultura.py`. Collisioni a scatole in `urti`. Anteprima: `Docs/Salento/modelli/lecce_studio_avvocato.png` |
| `sogliano_frantoio` | `Modelli/sogliano_frantoio.py` | Frantoio ipogeo (Sogliano Cavour), inventato (`Tools/sorgenti/sogliano_frantoio`): cortile e tre sale scavate a quasi 5 metri sotto terra. Da riusare per grotte, cantine e ipogei: `rocce` (sale e gallerie scavate a colpi di piccone, da un volume), `scala`, `lucernario`, `ombra` (lastra nascosta che ripara dal sole), `macina`, `torchio`, `giara`, `sacco`, `cesta`, `fiscoli`, `focolare`, `lucerna`. Come si apre il terreno e come si illumina è scritto nelle note. Anteprima: `Docs/Salento/modelli/sogliano_frantoio.png` |
| `cutrofiano_fornace` | `Modelli/cutrofiano_fornace.py` | Fornace delle ceramiche (Cutrofiano), inventata (`Tools/sorgenti/cutrofiano_fornace`). Da riusare: `vaso` (nove forme di terracotta, coi manici: `FORME`), `fila` (vasi su una tavola), `scaffale`, `piatto` e `galletto` (piatti dipinti: i centri vanno a multipli di 1,3 m), `pumo`, `tornio`, `carriola`, `tetto` (coppi e capriate), `fascia` (ghiera ad arco tutta d'un pezzo, che da lontano non sparisce), `tamburo` (muro tondo con una porta), `qui` (piano di lavoro girato, anche uno dentro l'altro). Anteprima: `Docs/Salento/modelli/cutrofiano_fornace.png` |
| `sancataldo_molo` | `Modelli/sancataldo_molo.py` | Molo di Adriano (San Cataldo), su pianta, prospetti e sezioni in scala di uno studio (`Tools/sorgenti/sancataldo_molo`). Da riusare per rovine, mura e scogliere: `blocco` (concio consumato, anche su una pianta storta con `su_pianta`), `massa` (nucleo di conglomerato da sezioni quotate, che segue il terreno), `pietra` e `pietre` (sassi che sporgono), `forato` (blocco col foro tondo), texture `ciottoli` e `calcarenite`; `sabbia` rifà in Python la spiaggia di `Spiagge.cs` (82k triangoli) |
| `otranto_eroi` | `Modelli/otranto_eroi.py` | Monumento agli Eroi e ai Martiri (Otranto, 1922), sulle misure di due foto risolte insieme (`Tools/sorgenti/otranto_eroi`). Da riusare per statue vestite: `T` (punto letto sulla foto a tanti metri davanti all'asse della figura), `giro_veste` (veste e manto dai contorni della foto, col dietro a pieghe), `lembo` (panno che pende fra due bordi letti), capelli come superficie a solchi e corona (`capo`); poi `bucranio`, `festone` di scudi e foglie, `greca`, `rotolo` a volute, figure a bassorilievo in pose diverse (`_uomo`) |
| `gallipoli_san_francesco` | `Modelli/gallipoli_san_francesco.py` | San Francesco d'Assisi (Gallipoli), sulle misure di quattro foto (`Tools/sorgenti/gallipoli_san_francesco`): portico con volta e lunette (`volta()`), muro concavo della loggia (`Curva`: punti in metri lungo la curva), trabeazione unica da un capo all'altro (`giro()`), facciata che pende all'indietro come la vera (`scarpa()`), cappella a otto lati con le macchie d'intonaco (31k triangoli). Si entra nel portico, la porta è chiusa |
| `punta_palascia` | `Modelli/punta_palascia.py` | Faro di Punta Palascia (Otranto, 1867), tutto modellato sulle misure di sette foto (`Tools/sorgenti/punta_palascia`): torre con ballatoio, lanterna e lente, casa a due piani con cornicione, marcapiano e persiane a stecche, intonaco caduto, deposito con la scala che gira fuori, casotto, cortile, rialzo di roccia con muretto a secco, scogli, macchia e staccionata. Terreno: campo `spianata` in `world.json` |
| `tuglie_chiesa_madre` | `Modelli/tuglie_chiesa_madre.py` | Piazza Garibaldi a Tuglie, modellata sulle misure di due foto e sulle quote della Carta Tecnica (`Tools/sorgenti/tuglie_chiesa_madre`): facciata a due ordini con cornici spezzate, volute e coronamento mosso, nicchie con l'Arcangelo e l'Annunziata, torre dell'orologio con la vela della campana, sagrato rialzato con tre scale e balaustra, canonica, campanile, navate e cupolino. Alberelli e lampioni a tre luci sono della libreria (campo `arredi`). Terreno: campo `spianata` |
| `tuglie_monumento_caduti` | `Modelli/tuglie_monumento_caduti.py` | Monumento ai Caduti della stessa piazza: stele su gradoni, lapide, festone, figura di bronzo, aiuola fiorita |
| `tuglie_terrazza` | `Modelli/tuglie_terrazza.py` | Il lato alto della stessa piazza: scalinata a sinistra del monumento, muro ad archi, muretti della strada alta. Fa da muro fra i livelli del terreno (`"tuglie"` in `Tools/sorgenti/terrapieni.json`): le due cose vanno cambiate insieme |
| `galatina_villa` | `Modelli/monumenti.py` | Piazza Fortunato Cesari (Villetta San Francesco): il giardino vero, 65 × 95 m. **Da OpenStreetMap**: contorno, posto del monumento, area giochi, bagni, fontanella, tettoia. **Dalle foto** (vedi `Tools/sorgenti/galatina_villa/LEGGIMI.md`): monumento a Fortunato Cesari (disco di marmo con aquila e volute su base azzurra, iscrizione trascritta, pedana, colonnine con catene), cancellata su muretto, bagni verdi, gomma verde dei giochi con altalena in legno, fontanella in bronzo, betonelle. **Verosimile**: disegno di viali, piazzale e aiuole, arredi CC0, posizione degli alberi. **Generica, da rifare con una foto**: la statua di San Francesco al centro. Gli alberi li mette il gioco (`arredi` in `world.json`); `clearArea` tiene libera la sagoma del parco. |
| `lecce_santa_croce` | `Modelli/citta_salento.py` | Basilica di Santa Croce (Lecce): facciata tutta modellata sulle misure di quattro foto con la fotocamera ricostruita: sei colonne con capitelli figurati, archetti pensili, fregi con sirene, leoni e angeli col cartiglio, balconata su 13 fra telamoni e bestie, balaustra coi putti, portale a colonne binate, oculi strombati, rosone a 24 raggi con quattro giri di rilievi, nicchie coi santi, Fede e Fortezza, fastigio con la croce fiorita fra due mezze lunette; corpo in conci sulla sagoma OSM con navata, transetto e cupola a costoloni. LOD0 178.266 triangoli, LOD1 25.000, collisioni 2.672 fatte a mano. Sculture: `scultura.bestiario()`. Fonti e stime: `Tools/sorgenti/lecce_santa_croce/LEGGIMI.md` |
| `corigliano_castello` | `Modelli/citta_salento.py` | Castello de' Monti (Corigliano d'Otranto), tutto modellato: pianta, 4 torrioni e fossato vero (`scavo`) da OpenStreetMap; facciata barocca del 1667 con statue, busti e balcone, ponte a due archi, cortile e mastio dalle foto. Nel cortile pozzo e panche (plausibili), portoni, piante in vaso e lanterne CC0 di Poly Haven. Porte a un'anta con architrave e portoni a due ante con arco ribassato. All'ingresso le ante vere aperte nell'androne, sul retro cancello in ferro battuto tra due pilastri. 56k triangoli, collisioni a mano. Fonti in `Tools/sorgenti/corigliano_castello/LEGGIMI.md` |
| `melpignano_convento` | `Modelli/citta_salento.py` | Convento degli Agostiniani e chiesa del Carmine (Melpignano), tutto modellato: pianta e piazzale con i prati da OpenStreetMap; facciata a due ordini, muro con la balconata a nove archi e corpo d'angolo dalle foto; colonne scanalate con capitelli, dentelli, nicchie a conchiglia, frontoni curvi spezzati e semicolonne della loggia (ornato generico, non copiato pezzo per pezzo); chiostro (prato, vialetti, pozzo con arco di ferro, vasi), retro e palco plausibili. 59k triangoli, collisioni a mano. Fonti in `Tools/sorgenti/melpignano_convento/LEGGIMI.md` |
| `copertino_castello` | `Modelli/citta_salento.py` | Castello di Copertino (1540): mura a stella sulla sagoma OSM con scarpa e due cordoni, fossato vero (campo `scavo`) con ponte a due arcate e rampa, portale rinascimentale modellato, androne percorribile, cortile dalla pianta (portico, scala e loggia, cappella di San Marco, pozzo) e maschio angioino. 21.578 triangoli, collisioni a mano (collezione `Collider`). Fonti in `Tools/sorgenti/copertino_castello/` |

`Modelli/kit.py` contiene gli attrezzi comuni (forme, texture generate, scritte) e alleggerisce gli arredi CC0 di
Poly Haven che stanno in `Modelli/props_cc0/`.

**Regole di stile (per restare coerenti e leggeri)**
- Colori e materiali vengono da `Modelli/kit.py`, che ricalca la tavolozza di `SalentoMaterials.cs`: un modello nuovo
  usa quei materiali, non colori suoi.
- Texture piccole (256 px al massimo), dettagli grossi e leggibili da lontano, niente superfici fotografiche.
- `esporta` unisce il modello in una mesh sola e aggiunge `<id>_LOD1` (versione da lontano, senza i pezzi sotto 1 m)
  e `<id>_collider` (mesh semplice per le collisioni): il menu di Unity li collega da solo.

### Dove regolare la posizione

Se il modello risulta spostato o ruotato, correggi `lat`, `lon`, `offset` e `heading` del luogo in
`Assets/Salento/Resources/Salento/world.json` (`heading`: 0 = facciata a sud, 90 = ovest, 180 = nord, 270 = est).

---

## Personaggi

Sono fatti dal progetto, non vengono più da San Andreas: corpi con scheletro e animazioni, elencati in
`Assets/Salento/Resources/Salento/personaggi.json`. Come si fanno è nella skill `salento-modelli-3d` (`personaggi.md`).
I veicoli sono più sotto, in "Veicoli".

## Da quali monumenti partire

1. **Chiesa Madre dei SS. Pietro e Paolo** (Piazza San Pietro): è dove inizia la storia.
2. **Cappella di San Paolo**: è una stanza sola, quindi facile da scansionare, ed è il cuore del tema della taranta.
3. **Basilica di Santa Caterina d'Alessandria**.
4. Fuori Galatina: **Guglia di Soleto**, **Faro di Leuca**, **Castello di Otranto**.

---

## Insegne e loghi dei locali

Ogni luogo può avere un'insegna con un'immagine: basta un PNG (meglio con sfondo trasparente, circa 1024×320 px) in

```
Assets/Salento/Resources/Salento/Insegne/<id del luogo>.png
```

Esempi già presenti, disegnati apposta per il gioco: `galatina_pasticceria.png` (Pasticceria De Paolis) e `galatina_bar.png` (Bar Sport).
Se l'immagine non c'è, al suo posto compare una scritta col nome.

**Locali veri di Galatina.** Nomi e loghi di attività reali sono marchi dei loro proprietari. Inoltre nella storia
alcuni locali subiscono il pizzo da un clan: associarli a un'attività esistente potrebbe danneggiarla.
Due strade corrette:
- **con il permesso** del titolare: si usano nome e logo veri (te li dà lui). Può diventare anche una collaborazione:
  "il tuo bar dentro il gioco ambientato a Galatina";
- **senza permesso**: nomi e insegne inventati, con lo stile del posto (colori, dialetto, mestiere), ma non riconducibili
  a un'attività precisa.

### I locali dei paesi

![Insegne di Galatina](insegne_galatina.png)

Circa **2.800 attività vere** dei 30 paesi (bar, caffè, ristoranti, pasticcerie, negozi, supermercati) sono nel gioco
**nella loro posizione reale**, con il **nome storpiato** e un'**insegna originale** (non il logo vero). I dati vengono da OpenStreetMap
e, per i bar, i locali e i negozi che lì mancano, da Overture Maps (voci con `"fonte": "overture"`).

- **Galatina**: nomi scelti a mano e insegne fatte una per una (`Resources/Salento/Insegne/real_*.png`).
- **I 1.024 da Overture** (22 paesi, dicembre 2026: 450 bar e locali, 574 negozi): nomi storpiati scritti a mano, uno per uno.
- **Tutti gli altri**: nomi generati in automatico da `Tools/negozi_auto.py`. Per le parole comuni usa un sinonimo
  (Sole → Luna, Porto → Molo), per le catene una storpiatura fissa (Conad → Conat) e per i nomi propri scambia una
  lettera simile (Girone → Gilone). L'insegna la compone il gioco: pannello colorato, testi e icona da `_icone.png`.

Ogni paese ha il suo elenco `Tools/negozi_<paese>.json`, con il nome nel gioco (`nome` + `titolo`), il motto, l'icona,
i colori, le coordinate e `ispirato_a` (il nome reale, solo per riferimento). Se il posto vero è appena fuori dal paese,
`entro` dice entro quanti metri cercargli una facciata (di solito 25). **I nomi automatici sono un punto di
partenza**: correggi a mano quelli che non ti piacciono, poi rilancia

```bash
python3 Tools/genera_negozi.py
```

Per aggiungere le attività nuove di un paese senza perdere le tue correzioni:

```bash
python3 Tools/osm_download.py --town lecce --km 1.6 Tools/osm_cache/lecce.osm
python3 Tools/negozi_auto.py lecce Tools/osm_cache/lecce.osm
python3 Tools/genera_negozi.py --senza-insegne --fermi
```

**Bar, locali e negozi da Overture Maps**: in molti paesi OpenStreetMap ne ha pochissimi (a Galatone nessuno).

```bash
python3 Tools/negozi_overture.py --scarica            # una volta; serve pyarrow
python3 Tools/negozi_overture.py maglie --prova       # elenco: che cosa aggiungerebbe
python3 Tools/negozi_overture.py maglie               # lo scrive in Tools/negozi_maglie.json
python3 Tools/negozi_overture.py maglie --negozi      # lo stesso con le botteghe: alimentari, tabacchi, parrucchieri...
python3 Tools/genera_negozi.py --senza-insegne --fermi
```

I nomi che scrive sono automatici: vanno rifatti a mano, corti (fino a 12 lettere restano grandi sull'insegna) e diversi da
qualunque locale vero. Con `--negozi` restano fuori uffici, banche, medici e
concessionarie; nei paesi grandi `--sicuro 0.98` prende solo i più sicuri (fatto a Nardò e Casarano). Quello che non è un locale (patronati, sale scommesse, distributori) si toglie da `negozi` e il suo nome vero
va in `scartati`, così non torna. Questi locali prendono solo facciate buone: casa alta almeno 3,9 m, davanti libero, niente
muro di cinta né monumento, vetrina rivolta verso una via. Se non ce n'è una entro 40 m lo script scrive ATTENZIONE e il locale resta fuori (sono 30).
Maglie, Gallipoli, Otranto, Tricase, San Foca, Lecce e Galatina non sono stati toccati: ne avevano già di più, o quanti Galatina.

### Grafiche fatte a mano con l'IA (Nano Banana)

L'utente fa insegne, cartelloni, loghi e scritte con Nano Banana, partendo dai prompt che gli prepara Claude
(formato in prima riga, oggetto visto di fronte, sfondo verde pieno `#00FF00` dove non è rettangolare).
Le immagini preparate stanno in `Tools/grafiche_ia/` e **vincono su quelle disegnate dagli script**:

| Cartella | Cosa | Chi la usa |
|---|---|---|
| `grafiche_ia/insegne/<id>.png` | insegna del locale, tela trasparente 1024×320 (= 3,2 × 1 m) | `genera_negozi.py` (paesi con `insegne_png`) |
| `grafiche_ia/pubblicita/<id>.jpg` | cartellone 1536×768 | `genera_pubblicita.py` |
| `grafiche_ia/marche/<marca>.png` | stemma della marca (`prepara_grafica.py --logo 256`), copiato in `Resources/Salento/Marche/`; le scritte dei modelli vanno in `Marche/scritte/<modello>.png` | `Core/Stemmi.cs`, posizioni da `Tools/posa_stemmi.py` |
| `grafiche_ia/da_usare/` | grafiche pronte per cui il gioco non ha ancora un posto (scritte sui furgoni, graffiti, manifesti) | nessuno, per ora |

Tutti i prompt (A loghi delle auto, H interfaccia, I insegne) sono in `Docs/Salento/PROMPT_GRAFICHE.md`, con il
codice di ogni grafica e la *misura* con cui prepararla; li scrive `Tools/grafiche_ia/prompt_grafiche.py`.

**Senza IA**: Claude può disegnare stemmi (`Tools/stemmi.py`: Ducatti, Pegiò, Renò, Vulva, Gip) e insegne (`Tools/insegne_galatina.py`: 65 di
Galatina, rifatte una diversa dall'altra) con rilievo e materiali. Vanno nelle stesse cartelle. Il metodo è nella skill `salento-grafiche`.

**Stemmi sui veicoli**: `blender -b --python Tools/posa_stemmi.py` spara un raggio sul muso e sul portellone di ogni
`Veicoli/<n>.fbx` (servono i file veri: `git lfs pull --include="Assets/Salento/Resources/Salento/Veicoli/*"`) e
scrive `Resources/Salento/stemmi_veicoli.json`. Va rilanciato quando si rifà un veicolo. Lo stemma occupa quanto un quadrato
di 14 cm sulle auto (17 su furgoni e Ape, 22 sui trattori, 26 su bus e camion) e sta attaccato al pezzo che colpisce, così cade con il paraurti.
Sulle moto va sui due fianchi del serbatoio, per ora solo sulle due Ducatti (461 e 521): il punto si sceglie in `SERBATOIO`, dentro lo script.
Pegiò, Renò, Vulva e Gip hanno lo stemma pronto ma nessun veicolo: si vedranno col primo di quella marca.

**Targhe dei veicoli**: il gioco nasconde quelle dei modelli (misura americana, 30 × 15 cm) e monta targhe italiane con le misure
vere (`Core/Targhe.cs`). Il tipo è il campo `targa` di `veicoli.json`; il numero cambia da un'auto all'altra ed è lo stesso davanti e dietro.

| `targa` | Quale | Misure (davanti / dietro) |
|---|---|---|
| vuoto | moderna, con le due bande blu (su moto e Ape quella da moto) | 36 × 11 / 52 × 11 oppure 30 × 21 cm; moto 17,7 × 17,7 |
| `bianca` | 1985-1994, sigla della provincia e numeri neri | 32,5 × 10,7 / 48,6 × 10,9 oppure 33,6 × 20,2 cm |
| `nera` | fino al 1985, provincia arancione e numeri bianchi | 26,2 × 5,7 / 27,5 × 20 cm |
| `moto_vecchia` | moto degli anni Novanta, senza bande | 16,5 × 16,5 cm |
| `ciclomotore` | cinquantini: sei lettere e numeri su due righe, bordo nero (D.P.R. 153/2006) | 14,1 × 12,1 cm |
| `carabinieri`, `polizia`, `vigili` | sigla rossa del corpo | come le moderne |

I numeri sono inventati e fuori dalle serie vere (lettere mai arrivate, province oltre i numeri rilasciati). Tre passaggi, in quest'ordine:

```bash
python3 Tools/genera_targhe.py [campioni.png]                      # i disegni: Resources/Salento/targhe.png e targhe.json
"$B" -b --python Tools/posa_targhe.py -- [id...]                   # dove vanno: targhe_veicoli.json
"$B" -b --python Tools/posa_stemmi.py                              # stemma e scritta girano attorno alla targa
"$B" -b --python Tools/posa_targhe.py -- anteprima <png> [id...]   # foto da vicino, davanti e dietro (fino a 4 veicoli con le ombre)
```

Per una targa nuova basta aggiungere il numero in `genera_targhe.py`. Se cambia il `targa` di un veicolo vanno rifatti il posto e la
versione da lontano (`Tools/veicoli_lontani.py -- <id>`), dove la targa ha solo il suo colore medio. Le versioni da lontano fatte prima di
dicembre 2026 hanno ancora quella del modello: è bianca lo stesso, quindi sono state rifatte solo quelle con la targa nera.

![Targhe](targhe_anteprima.png)

**Insegne a bandiera**: se in `grafiche_ia/insegne/` c'è `<id>_bandiera.png` (solo il pannello, preparato con
`--bandiera <metri>`, 400 px = 1 m), il gioco lo appende perpendicolare al muro a sinistra della vetrina, leggibile dai due
lati, con staffa e catenelle in 3D (`LandmarkBuilder.Bandiera`), al posto dell'insegna sulla facciata.

Per prepararle: `python3 Tools/prepara_grafica.py <immagine> <uscita> --insegna <larghezza in metri>`
(toglie il verde e mette l'insegna alla misura vera, es. `0.85` per un pannello di 85 cm), `--logo 256` oppure
`--cartellone` (ritaglia a 2:1). Poi copia il file in `Resources/Salento/Insegne` o `Pubblicita`, oppure rilancia lo script.

Conviene tenere questi locali **fuori dalle vicende criminali** della storia: le missioni usano solo posti inventati
(Pasticceria De Paolis, Bar Sport...).

---

## Veicoli

![Veicoli](veicoli_anteprima.png)

I veicoli sono fatti da noi, a pezzi, con `Modelli/veicoli.py`. Hanno nomi di marche italiane storpiate.
Servono due file:

- `Assets/Salento/Resources/Salento/veicoli.json`: l'elenco che usa il gioco.
  - `model`: numero del veicolo (il file 3D è `Resources/Salento/Veicoli/<model>.fbx`);
  - `marca` e `modello`: il nome mostrato quando sali (es. "Fiet Pandora", "Piaggo Apetta Car");
  - `peso`: quanto spesso compare nel traffico e tra le auto parcheggiate (0 = mai);
  - `classe`: come si guida (utilitaria, berlina, sportiva, supercar...).
- `Modelli/veicoli_modelli.json`: la forma di ogni mezzo, senza toccare il codice.
  - `archetipi`: misure in metri e stile (fari, mascherina, paraurti, cerchi, moduli). La `legenda` in cima al file spiega ogni voce.
  - `mappa`: quale archetipo usa ogni numero.
  - `base`: un archetipo può copiarne un altro e cambiare solo qualche voce. La Gazzella dei carabinieri è l'Alfa Remo 157 con `tinta`, `tetto` e `striscia` diversi.

### Aggiungere un veicolo

1. In `veicoli_modelli.json` aggiungi un archetipo (anche solo `{"base": "pandora", "moduli": ["bagagli"]}`) e collegalo a un numero libero in `mappa`.
2. Aggiungi lo stesso numero a `veicoli.json` con nome, peso e classe.
3. Rigenera il modello e guardalo:

```bash
blender -b --python Modelli/veicoli.py -- 410 424        # esporta solo quei numeri (senza numeri: tutti)
blender -b --python Modelli/veicoli.py -- scheda 410 424 # fianco, davanti e dietro: Docs/Salento/veicoli_scheda.png
blender -b --python Modelli/veicoli.py -- anteprima      # tutta la flotta: Docs/Salento/veicoli_anteprima.png
```

### I pezzi

Ogni FBX è diviso in parti con un nome, così il gioco le accende, le spegne e le colora:

- struttura: `Scocca`, `DettagliScocca`, `Abitacolo`, `Interni`, `ParaurtiAnt`, `ParaurtiPost`, `Mascherina`, `FariAnt`, `FariPost`, `Specchietti`, `Scarico`, `Ruota0..3`;
- moduli di serie (`Mod_*`): fasce, modanature, barre sul tetto, valigie, paracolpi, ruota di scorta, insegna del taxi, lampeggiante, spoiler, carena delle moto;
- moduli dell'Officina Don Mimmo (`Mod_Opt_*`, spenti finché non li compri): alettone, minigonne, presa d'aria.
- sportelli (auto, furgoni, camion e Ape; bus e moto no): `Porta0..3`, con l'origine sulla cerniera davanti. 0 guidatore, 1 passeggero, 2 e 3 dietro.
  Sotto c'è un abitacolo vero (pavimento, sedili, plancia), perché la scocca viene scavata;
  Sulle auto di `Modelli/veicoli_esterni.json` si aprono i due davanti: la linea del taglio, letta sulla fessura vera di ogni
  modello, sta in `Modelli/sportelli.json` e `Modelli/sportelli.py` ci fa bordo spesso, pannello interno, battuta e
  cerniera. Si legge e si controlla con `Tools/linea_sportelli.py` (metodo: skill `salento-modelli-3d`, `sportelli.md`);
- vetri (tutti i veicoli con un vetro: anche furgoni `Vetro_Dietro0/1`, bus `Vetro_Lato0..N`, cupolino e parabrezza delle moto): `Vetro_Parabrezza`, `Vetro_Lunotto`, `Vetro_Lato0/1` e `Vetro_Porta0..3`. In gioco conta solo il prefisso `Vetro_`. Quelli delle porte sono
  figli dello sportello e si aprono con lui;
- fari a scomparsa: `Faro0` (sinistra) e `Faro1` (destra), con l'origine sul bordo dietro del coperchio;
- uno sportello con dentro un punto vuoto `Verso_Su*` si apre ruotando in alto (Lamborghina Diavulu);
- i tratti di modanature, fasce e strisce che stanno su uno sportello sono figli dello sportello e si chiamano
  `<pezzo>_P0..3` (es. `Mod_Fascia_P0`).

In gioco se ne occupa `Core/CarParts.cs`: apre gli sportelli quando sali e scendi, alza i fari a scomparsa quando si accendono le luci, crepa e rompe i vetri con colpi e
urti, storce i paraurti e spegne i fari. L'officina rimette tutto a posto.

![Sportelli aperti e danni](veicoli_sportelli.png)

![Furgoni, camion, bus, Ape e moto](veicoli_furgoni_moto.png)

Per vedere gli sportelli aperti nella scheda: `APRI=1 blender -b --python Modelli/veicoli.py -- scheda 410 516`.

Il materiale `vernice` lo colora il gioco, un colore diverso per ogni auto. Le livree (`blu_cc`, `azzurro_ps`, `bianco_auto`) restano fisse.

Marche: Fiat → Fiet, Lancia → Lancetta, Alfa Romeo → Alfa Remo, Piaggio → Piaggo, Ducati → Ducatti,
Moto Guzzi → Moto Guzzo, Aprilia → Aprilla, Maserati → Maserotti, Ferrari → Ferruri, Iveco → Iveko, Autobianchi → Autonera,
Lamborghini (trattori) → Lamborghina, Lada → Lata.

## Cartelloni pubblicitari

![Cartelloni](pubblicita.png)

Lungo le strade extraurbane, circa uno ogni chilometro, con un manifesto per lato (immagini 1536x768).
Ogni manifesto ha una scena di sfondo (tramonto sul mare, campagna con ulivi e pajare, facciata barocca,
notte della pizzica, studio, stadio), il prodotto illustrato e i testi.

- **Marchi salentini storpiati**, con slogan in dialetto: Caffè Quinta, Birra Ruffo, Nuovissimo Quotidiano di Puglia,
  TeleRamo, Radio Norma, Banca Impopolare Pugliese, Ferrovie del Sud Estremo, La Notte della Tarantola.
- **Altre marche** storpiate (Birra Paroni, Fiet Pandora, Piaggo Apetta).
- **Inventati**: Olio Santu Ulivu, Pasticceria De Paolis e il resort di Scrascia (dalla storia).

Sono in `Tools/pubblicita.json` (titolo, slogan, scena, prodotto, colori); per cambiarli o aggiungerne:

```bash
python3 Tools/genera_pubblicita.py
```
