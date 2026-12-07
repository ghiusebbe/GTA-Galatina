---
name: salento-modelli-3d
description: Fare o migliorare i modelli 3D di GTA-Galatina (luoghi, chiese, piazze, edifici, veicoli e personaggi in stile GTA) con script Blender, mantenendoli coerenti tra loro, dettagliati e leggeri. Usala quando l'utente chiede un modello, un monumento, una piazza, un arredo, un veicolo, un personaggio, o di "migliorare" / "affinare" i dettagli di un modello esistente.
---

# Modelli 3D di GTA-Galatina (Luoghi, Veicoli e Personaggi)

L'utente non modella a mano: i modelli li costruisci tu con script Python eseguiti da Blender in background,
e glieli fai vedere con render PNG (spesso è al telefono). Guida completa: `Docs/Salento/MODELLI.md` e `Docs/Salento/WORKFLOW_VELOCE.md`.

## Ambiente

- Blender: `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"` (sempre con `-b`). Sul PC **non c'è Python di
  sistema**: qualunque script Python del repo si lancia con `blender -b --python <script>`.
- Unity 6 (`6000.6.3f1`) è installato (vedi la skill `salento-unity` per compilare in batch); se non puoi provarlo in gioco, dillo.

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

### 2. Personaggi stile GTA (MCP Meshy / Hugging Face + Import)
- Per personaggi umani espressivi e vestiti in vero stile GTA San Andreas / Vice City, **usa i server MCP 3D** configurati in `.agents/plugins/salento-3d-mcp/mcp_config.json` e `.mcp.json` (**Meshy MCP** per Text/Image-to-3D Low-Poly + Auto-Rig + animazioni, oppure **Hugging Face MCP** con FLUX + Hunyuan3D-2/TRELLIS + Mixamo), quindi normalizza l'FBX/GLB con `Tools/importa_modello_esterno.py`.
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

## Regole di stile e dettagli (coerenti, stile GTA PS2/PS3, leggeri)

### Luoghi ed edifici
1. **Colori da `kit.COLORS`** (allineati a `SalentoMaterials.cs`); aggiungi nuove tinte lì con commento.
2. **Texture ≤ 256 px** per edifici/arredi (`kit._textures`, `Tools/genera_texture_citta.py`); fino a **512 px** per personaggi e monumenti hero.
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

## Fedeltà ai luoghi veri

- Monumenti reali: cerca foto su **Wikimedia Commons** (`commons.wikimedia.org/w/api.php`), scarica nello scratchpad, misura in proporzione alla sagoma OSM e cita le licenze CC BY-SA.

## Controllo visivo obbligatorio prima di dire "fatto"

- **Render EEVEE con sole e ombre**: sempre **vista d'insieme + primo piano ravvicinato** (sui volti e dettagli sartoriali per i personaggi; su facciata, ingressi e arredi per gli edifici).
- **Ispeziona SEMPRE ogni PNG con `read_file`** controllando esplicitamente:
  - zero chiazze/righe UV o texture sfalsate;
  - zero bordi seghettati su maniche, giacche, colletti e pantaloni;
  - zero compenetrazioni (pelle sotto i vestiti, dita dalle scarpe, arredi sulle strade OSM);
  - colori caldi, leggibili e fedeli allo stile GTA-Galatina;
  - triangoli/ossa entro budget.
- Mostra all'utente un'anteprima visiva chiara (artifact con figura intera + primo piano, o immagine composita).
