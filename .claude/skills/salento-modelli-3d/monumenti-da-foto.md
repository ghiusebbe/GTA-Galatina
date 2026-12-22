# Chiese, guglie, palazzi e fontane veri: dalle foto al modello

Leggilo quando fai o **rifai** un monumento vero. È il metodo con cui è uscita San Domenico a Nardò, approvata dall'utente
("molto bella questa", dicembre 2026): è lei il livello da raggiungere. Le regole generali restano in `luoghi.md`.

Esempio completo da guardare: `nardo_san_domenico()` in `Modelli/citta_salento.py`, con
`Tools/sorgenti/nardo_san_domenico/` (`misure.json` e fonti).

## Attrezzi

| Attrezzo | A cosa serve |
|---|---|
| `Tools/fotocamera_foto.py` | dai punti segnati su più foto ricava le fotocamere e le misure vere, col margine |
| `Tools/anteprima_modello.py -- --foto` | foto, modello dallo stesso punto e sovrapposizione, in un'immagine sola |
| `Modelli/scultura.py` | figure scolpite pronte (santi, telamoni, erme, angeli, cherubini, stemmi, capitelli), `scolpisci()` per farne altre, `colonna()`, `cornicione()`, `girali()` (fregio), `righe()` (scanalature), `togli_nascoste()` |
| `Tools/controlla_aerea.py --modelli <id>` | pianta e posizione sull'ortofoto |
| `Tools/scrivi_prefab.py` | prefab e `.meta` quando Unity non c'è |

## 1. Foto e pianta

1. Pianta da OSM e ortofoto. **Controlla la larghezza OSM della facciata sull'ortofoto**: a San Domenico era 13,7 m contro 17,2 m, con l'asse spostato di 2,3 m.
2. Dalla categoria di Commons servono: una foto di fronte, una da lontano, una di lato, più fianco, retro, campanile e primi piani delle sculture. Se non bastano dillo subito.
3. Le foto stanno nello scratchpad. Nel repo vanno solo le misure e l'elenco con autori e licenze (`LEGGIMI.md`).

## 2. Misure (mai a occhio, mai direttamente su una foto dal basso)

1. Segna su ogni foto 15-20 punti riconoscibili: spigoli del basamento, tondi, capitelli, davanzali, cornici, punta del cornicione. A coppie simmetriche quando si può. Ingrandisci i ritagli per leggere i pixel.
2. Scrivi `Tools/sorgenti/<id>/misure.json` (formato in cima a `fotocamera_foto.py`) e lancia `python3 Tools/fotocamera_foto.py`. Dura un secondo: rifallo finché lo scarto è sotto i 5-6 pixel e nessun punto è fuori da solo.
3. **Sporgenze** (cornicioni, portali, balconi): valgono solo con tre foto. Con una sola "più alto" e "più sporgente" si confondono.
4. La scala viene da una misura certa: ortofoto, porta, persona, auto. Scrivi il margine (di solito ±5%).

## 3. Costruire, nell'ordine

1. **Masse**: muri, tetti, transetto, campanile, retro. Poi subito il confronto con le foto (punto 4). Non aggiungere dettagli su masse sbagliate.
2. **Ordini**: basamento, colonne, trabeazioni con le loro risalite. Un pezzo che aggetta trascina anche la cornice sopra.
3. **Aperture incassate** davvero (almeno 0,3 m), con cornice, davanzale e grata.
4. **Sculture**: `scultura.figure()` e `posa()`. Conta quante sono e in che posa stanno sulla foto. Se ne serve una nuova usa `scolpisci()`: pezzi fusi e lisciati, non coni e palline accostati. Voxel intorno a un centesimo dell'altezza della figura: più grosso, il viso si scioglie.
5. **Materiali**: 4-6 tinte di pietra vicine, non una sola (muro, membrature, sculture, zoccolo, cima annerita, ombra sotto le cornici). Guarda le foto con luce normale, non al tramonto. Fregi con `girali()`, fusti con `righe()`.
6. **Lati che non si vedono nelle foto**: semplici e coerenti, segnati come stimati.
7. `kit.build()`, poi sempre `scultura.togli_nascoste(ob)`.

## 4. Controllo della prospettiva (obbligatorio, a ogni giro)

```bash
blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- --foto Tools/sorgenti/<id>/misure.json <cartella foto> <uscita.png> [foto...]
```

Circa 15 secondi a foto. Guarda **tutte** le foto, soprattutto quella di lato: da davanti un tetto che sporge troppo non si nota.
Poi un primo piano delle sculture a 5-8 m e una vista d'insieme con fianco e retro.

Errori già fatti, da cercare apposta:

| Si vede | Causa | Rimedio |
|---|---|---|
| Il tetto sembra una visiera | soletta liscia al posto del cornicione | `scultura.cornicione()`: lastra sottile, mensole alte e chiare, ombra sotto |
| Portale o cornice troppo in fuori | sporgenza letta da una foto sola | tre foto in `misure.json` |
| Statue come birilli o teschi | figure troppo semplici, voxel grosso | figure del catalogo, o voxel più fine |
| Pietra arancione | colore preso da una foto al tramonto | confronto con la foto più neutra |
| Sfarfallio di superfici | due facce sullo stesso piano | sfalsale di almeno 1 cm |
| Tutto piatto | poche tinte, aperture non incassate | punti 3 e 5 qui sopra |

## 5. Triangoli e telefono

**Nessun tetto per il modello da vicino** (`_LOD0`), per nessun tipo di modello (deciso dall'utente, dicembre 2026), purché
un telefono regga. San Domenico ne ha 106.000. In pratica:

- i triangoli si spendono dove si vedono (sculture, capitelli, cornici), mai dietro o dentro: `togli_nascoste()`;
- `_LOD1` resta sotto 25.000: ci pensa `esporta`. Alle qualità basse, quelle del telefono, si vede quasi sempre lui: **guardalo**;
- `_collider` sotto 2.000-3.000: se il conteggio è più alto metti una collezione `Collider`;
- arredi e pezzi ripetuti molte volte (lampioni, panchine, case) restano leggeri: lì il numero si moltiplica;
- texture da 128 a 256 px: sul telefono pesano più dei triangoli;
- oltre 150.000 triangoli in un luogo solo fermati: di solito c'è qualcosa di sprecato. Se servono davvero, dillo all'utente.

## 6. Rifare un monumento già fatto

1. Prima il confronto con le foto del modello che c'è: elenca cosa non va, dal difetto più grosso (masse, poi ordini, poi sculture).
2. Tieni quello che funziona (id, punto in `world.json`, pianta, collisioni) e riscrivi la funzione, non un file nuovo.
3. Il `.meta` dell'FBX non si tocca: il prefab resta collegato. `scrivi_prefab.py` non serve, a meno che cambino i materiali o gli ingombri.
4. Se Blender 4.4 dice "incomplete header" il `.blend` (scaricato davvero, non un segnaposto) è probabilmente salvato da Blender 5: a dicembre 2026 succede con `castro_cattedrale`, `leuca_basilica`, `gallipoli_fontana_greca`, `nardo_fontana_toro`. Il modello sta tutto nello script: rifai il file con `crea` e rilancia lo script.
5. Mostra **prima e dopo** in una sola immagine, accanto alla foto vera.

## 7. Consegna

Un'immagine sola: foto e modello dallo stesso punto (fronte e lato), insieme, primo piano. Poi i controlli di `CLAUDE.md`,
`MODELLI_ELENCO.md`, `LEGGIMI.md` con fonti e stime. Se Unity non c'è, di' che il modello non è stato visto in gioco.
