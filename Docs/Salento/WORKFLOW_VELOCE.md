# Workflow Veloce — Salento Stories

Guida pratica ai 3 strumenti configurati nel repository per velocizzare costruzione, importazione 3D e iterazione in Unity 6000.6.

---

## 1. Unity MCP + Git LFS (gia' configurati)

### Unity MCP (`CoplayDev/unity-mcp`) + MCP 3D Gratuiti (`Meshy` e `Hugging Face`)
Permettono a Claude / Antigravity sia di controllare Unity sia di generare/riggare direttamente modelli 3D low-poly stile GTA senza passaggi manuali:

- **Unity MCP**: pacchetto gia' aggiunto in `Packages/manifest.json` (`com.coplaydev.unity-mcp`) e in `.mcp.json`.
- **Meshy MCP (`https://mcp.meshy.ai/mcp`)**: piano gratuito con crediti mensili, fa **Text-to-3D Low-Poly → Auto-Rigging → Animazioni** direttamente via MCP.
- **Hugging Face MCP (`https://huggingface.co/mcp`)**: 100% gratuito, collega l'agente agli Space pubblici (**FLUX** per immagini 2D + **Hunyuan3D-2** / **TRELLIS** per il 3D).
- **Dove sono configurati**:
  - **Antigravity**: plugin di progetto pronto in `.agents/plugins/salento-3d-mcp/mcp_config.json` (aprilo da **`...` → MCP Servers** e fai il login gratuito OAuth la prima volta, poi avvia una nuova chat per usare subito i tool).
  - **Claude Code**: gia' in `.mcp.json` nella root del progetto (lancia `/mcp` in Claude Code per completare il login OAuth).
- **Unico prerequisito locale per Unity MCP** (una volta sola, serve `uvx` per il bridge Unity; Meshy e Hugging Face sono remoti e non richiedono nulla sul PC):
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- **Come attivare Unity MCP**:
  1. Apri il progetto in Unity 6000.6 (`Tools > MCP for Unity` o `Window > MCP for Unity`) e verifica che lo stato sia **Connected / Running**.
  2. Riavvia la sessione Claude Code nella cartella del progetto: leggera' `.mcp.json` e vedra' subito i tool `UnityMCP`, `meshy` e `huggingface`.

### Git LFS
Gia' inizializzato localmente e configurato in `.gitattributes` per tutti i nuovi file binari pesanti (`.blend`, `.fbx`, `.glb`, `.bin`, `.psd`, `.wav`, `.ogg`).
- Non devi cambiare nulla nel tuo flusso Git (`git add`, `git commit`, `git push`): i nuovi asset 3D verranno caricati tramite Git LFS senza appesantire la cronologia del repo.

---

## 2. Pipeline Universale 3D -> Unity (`Tools/importa_modello_esterno.py`)

Qualsiasi modello `.glb`, `.gltf`, `.fbx` o `.obj` proveniente da **Hunyuan3D**, **Tripo AI**, **Meshy**, **RealityScan**, **Mixamo**, **Quaternius** o **Kenney** si converte in un asset pronto per Salento Stories con **un solo comando**:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" -b --python Tools\importa_modello_esterno.py -- <input> <id> [opzioni]
```

### Cosa fa in automatico
1. Centra il modello su `X=0, Y=0` e poggia la base a `Z=0` (in metri reali).
2. Scala all'altezza (`--height`) o alla lunghezza (`--length`) scelta e orienta con `--yaw`.
3. Ridimensiona le texture a `<= 256 px` (o `--tex-size 512` per monumenti/veicoli principali) e le esporta pulite in `<id>.fbm/`.
4. **Se il modello e' statico**: decima al budget triangoli (`--tris`) e genera `<id>_LOD0`, `<id>_LOD1` e `<id>_collider` (compatibili con `LandmarkPrefabTools.cs` in Unity).
5. **Se il modello ha uno scheletro (`Armature`)**: conserva automaticamente ossa, skinning e animazioni per Unity Humanoid/Generic (puoi forzare con `--rigged` o `--static`).
6. Con `--preview anteprima.png` salva un render EEVEE 3/4 per verificare scala, orientamento e texture prima di aprire Unity.

### Esempi pronti all'uso

| Sorgente | Comando |
|---|---|
| **Monumento / Edificio** da Hunyuan3D, Tripo o RealityScan | `blender -b --python Tools\importa_modello_esterno.py -- scaricato.glb otranto_castello --tipo landmark --height 18 --tris 12000 --tex-size 512` |
| **Veicolo statico / traffico** (auto, Ape, moto) | `blender -b --python Tools\importa_modello_esterno.py -- auto.glb fiet_pandora --tipo veicolo --length 3.8 --tris 3500` |
| **Veicolo con ruote separate** (per `WheelCollider`) | `blender -b --python Tools\importa_modello_esterno.py -- auto.glb fiet_pandora --tipo veicolo --length 3.8 --keep-parts` |
| **Personaggio riggato** (Kenney / Quaternius / Mixamo) | `blender -b --python Tools\importa_modello_esterno.py -- pedone.fbx cittadino_01 --tipo personaggio --height 1.75` |
| **Prop d'arredo urbano** (statua, insegna, tavolo) | `blender -b --python Tools\importa_modello_esterno.py -- lampione.glb lampione_barocco --tipo prop --height 3.5 --tris 500` |

> **Consiglio su Hunyuan3D / Tripo AI (generazione da foto reali del Salento):**
> Hai una **RTX 4060 (8 GB VRAM)**, quindi puoi generare modelli da foto gratis sia online (es. **Tripo3D.ai** piano free o **Hunyuan3D 2** su Hugging Face Spaces) sia in locale (versione Turbo/Mini quantizzata), scaricare il `.glb` e passarlo direttamente a `Tools/importa_modello_esterno.py`.
> Per **fotogrammetria dal telefono** (es. portali barocchi o statue fotografate dal vivo a Galatina), usa **RealityScan** (Epic Games, gratis) -> esporta `.glb`/`.fbx` -> passa a `importa_modello_esterno.py`.

---

## 3. Starter Pack CC0 Veicoli & Personaggi + Workflow Mixamo

Nel repo sono gia' scaricati e testati i primi modelli CC0 (Pubblico Dominio) in `Modelli/packs_cc0/` (vedi `Modelli/packs_cc0/LEGGIMI.md`):
- **Veicoli (12 modelli CC0)** in `Modelli/packs_cc0/kenney_auto/` (berlina `sedan.glb`, hatchback `hatchback-sports.glb`, SUV `suv.glb`, van `van.glb`, furgone consegne `delivery.glb`, taxi `taxi.glb`, polizia `police.glb`, ambulanza `ambulance.glb`) e `Modelli/packs_cc0/kenney_moto_pickup/` (moto `vehicle-motorcycle.glb` e 3 pickup `vehicle-truck-*.glb`). Alcuni sono gia' stati convertiti e verificati in `Assets/Salento/Veicoli/`.
- **Personaggi umanoidi riggati (3 modelli CC0)** in `Modelli/packs_cc0/quaternius_personaggi/`: `uomo_casual_1.glb`, `uomo_casual_2.glb`, `donna_casual_1.glb` (Quaternius, completi di Armature e animazioni) -> gia' convertiti in `Assets/Salento/Personaggi/cittadino_uomo_cc0.fbx` e `cittadino_donna_cc0.fbx`.

### Come ottenere un cast completo di pedoni animati in 5 minuti (gratis, CC0)
1. Scarica un pack CC0 di personaggi (es. **Quaternius Universal Base Characters** su `quaternius.com` oppure **Kenney Mini Characters** su `kenney.nl/assets/mini-characters`) o auto (**Kenney Car Kit** su `kenney.nl/assets/car-kit`, 40+ modelli).
2. Carica il personaggio (T-pose `.fbx`/`.obj`) su **[Mixamo.com](https://www.mixamo.com/)** (account Adobe gratuito):
   - Auto-Rig automatico in 30 secondi.
   - Scarica le animazioni base in formato **FBX for Unity (.fbx)**: `Idle`, `Walking`, `Running`, `Driving`, `Sitting`, `Talking`.
   - Nel primo download scegli **With Skin**, negli altri **Without Skin** (riutilizzano tutti lo stesso Avatar Humanoid in Unity!).
3. In Unity seleziona il personaggio importato in `Assets/Salento/Personaggi/` -> tab **Rig** -> **Animation Type: Humanoid** -> **Apply**. Tutte le animazioni Mixamo funzionano subito su qualunque cittadino del Salento!
