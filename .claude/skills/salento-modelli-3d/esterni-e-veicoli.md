# Veicoli e modelli esterni

## Veicoli

- **Veicoli**: `Modelli/veicoli.py` (ruote `Ruota0..3` separate) oppure starter pack CC0 Kenney in `Modelli/packs_cc0/kenney_auto/` e `kenney_moto_pickup/` (esportati in `Assets/Salento/Veicoli/`).

## Importare un modello fatto altrove (Hunyuan3D, Tripo AI, RealityScan, Kenney, Quaternius, Mixamo)

```bash
"$B" -b --python Tools/importa_modello_esterno.py -- <input.glb|fbx|obj> <id> --tipo landmark|veicolo|personaggio|prop [--height M | --length M] [--yaw DEG] [--preview out.png]
```
- Normalizza origine (base `Z=0`, centrato X/Y), scala, texture, LOD0/LOD1/collider (o conserva `Armature` se riggato).
- Guida con esempi per ogni tipo: `Docs/Salento/WORKFLOW_VELOCE.md`.
- Un modello generato si controlla come uno fatto a mano (vedi `coerenza.md`), e fonte, licenza, strumento e prompt
  vanno annotati.
