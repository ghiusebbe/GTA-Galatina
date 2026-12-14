# Veicoli e modelli esterni

## Veicoli

- **Lo stile dei veicoli è deciso**: leggi prima `veicoli-stile.md` (serie Sketchfab di riferimento, `Modelli/veicoli_esterni.py`).
- Gli altri mezzi sono ancora quelli di `Modelli/veicoli.py` (ruote `Ruota0..3` separate), da portare a quello stile;
  gli starter pack CC0 Kenney in `Modelli/packs_cc0/` non si usano più come aspetto.

## Importare un modello fatto altrove (Hunyuan3D, Tripo AI, RealityScan, Kenney, Quaternius, Mixamo)

```bash
"$B" -b --python Tools/importa_modello_esterno.py -- <input.glb|fbx|obj> <id> --tipo landmark|veicolo|personaggio|prop [--height M | --length M] [--yaw DEG] [--preview out.png]
```
- Normalizza origine (base `Z=0`, centrato X/Y), scala, texture, LOD0/LOD1/collider (o conserva `Armature` se riggato).
- Guida con esempi per ogni tipo: `Docs/Salento/WORKFLOW_VELOCE.md`.
- Un modello generato si controlla come uno fatto a mano (vedi `coerenza.md`), e fonte, licenza, strumento e prompt
  vanno annotati.
