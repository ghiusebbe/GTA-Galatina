# Trappole degli script Blender

Leggilo quando scrivi o correggi uno script `bpy`, o quando uno script funziona su una versione di Blender e non sull'altra.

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

## Attrezzi di `Modelli/kit.py` e render

- Ordine degli argomenti: `box(mat, x0, x1, z0, z1, d0, d1)` con `d` positivo verso l'esterno della facciata;
  `lathe(mat, x, d, z, ...)` ma `ball(mat, x, z, d, r)`. Controlla la firma prima di usarli.
- `kit.build()` riscrive le texture condivise `Modelli/textures/salento_*.png` (il disegno casuale dipende dai
  materiali usati): dopo la costruzione fai `git checkout -- Modelli/textures` se non le volevi cambiare.
- **Anteprime e foglio di confronto: non scriverli a mano**, c'è `Tools/anteprima_modello.py`:
  ```bash
  "$B" -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- <cartella> [insieme fronte dettaglio retro]
  "$B" -b --python Tools/anteprima_modello.py -- --confronto <immagine.png> <id> <id già fatto> [...]
  ```
  La camera si regola sulle misure del modello e nei primi piani nasconde la collezione `Riferimento`. Stampa anche
  misure, triangoli e lato delle texture. Una vista dura 20-40 s: con un tempo limite di due minuti chiedine due o tre
  per comando.
  Con `--scatto`: `arredi` aggiunge alberi e muretti del luogo, `mare=<quota>` l'acqua fino alla riva vera, `suolo=suolo_bosco` il terreno del gioco. Con 200 pini uno
  scatto dura minuti: per le prove le ombre degli alberi vanno tenute semplici (`use_transparent_shadow` spento, `shadow_maximum_resolution` 0,04).
- Nel confronto i modelli vecchi presi da Git LFS hanno le texture con i percorsi del PC: lo script li mostra senza
  texture e lo dice. Per loro il confronto vale per scala e dettaglio, non per i colori. Non rilanciare il loro
  script solo per questo.
