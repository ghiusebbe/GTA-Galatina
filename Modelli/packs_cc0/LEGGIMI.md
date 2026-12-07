# Pack 3D Starter CC0 (Veicoli e Personaggi)

Tutti i file presenti in questa cartella sono distribuiti con licenza **CC0 1.0 Universal (Pubblico Dominio)** — utilizzabili, modificabili e ridistribuibili liberamente senza restrizioni.

## Contenuto scaricato

### `kenney_auto/` (8 auto cittadine CC0 — Kenney Car Kit)
- **Autore / Licenza**: [Kenney](https://kenney.nl/assets/car-kit) — CC0 1.0 (da mirror `shorepine/kenney`)
- **File**: `sedan.glb`, `hatchback-sports.glb`, `suv.glb`, `van.glb`, `delivery.glb`, `taxi.glb`, `police.glb`, `ambulance.glb` + `Textures/colormap.png`

### `kenney_moto_pickup/` (4 veicoli CC0 — Kenney Starter Kit Racing)
- **Autore / Licenza**: [Kenney](https://github.com/KenneyNL/Starter-Kit-Racing) — CC0 1.0
- **File**: `vehicle-motorcycle.glb`, `vehicle-truck-red.glb`, `vehicle-truck-green.glb`, `vehicle-truck-yellow.glb` + `Textures/colormap.png`

### `quaternius_personaggi/` (3 cittadini umanoidi riggati CC0)
- **Autore / Licenza**: [Quaternius](https://quaternius.com/) — CC0 1.0 (*Modular Men* / *Modular Women*, da mirror `trebeljahr/quaternius-showcase`)
- **File**:
  - `uomo_casual_1.glb`, `uomo_casual_2.glb` — cittadini uomo low-poly gia' **riggati con Armature e animazioni**
  - `donna_casual_1.glb` — cittadina donna low-poly gia' **riggata con Armature e animazioni**

## Come importare in Unity

Usa lo script universale `Tools/importa_modello_esterno.py`:

```powershell
# Esempio auto (lunghezza 4.3 m, LOD0/LOD1/collider automatici)
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" -b --python Tools\importa_modello_esterno.py -- Modelli\packs_cc0\kenney_auto\sedan.glb auto_berlina_cc0 --tipo veicolo --length 4.3

# Esempio auto con ruote separate (per WheelCollider in Unity)
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" -b --python Tools\importa_modello_esterno.py -- Modelli\packs_cc0\kenney_auto\sedan.glb auto_berlina_parti --tipo veicolo --length 4.3 --keep-parts

# Esempio cittadino riggato (altezza 1.78 m, conserva Armature e animazioni)
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" -b --python Tools\importa_modello_esterno.py -- Modelli\packs_cc0\quaternius_personaggi\uomo_casual_1.glb cittadino_uomo_cc0 --tipo personaggio --height 1.78
```

## Pack extra consigliati (gratis, CC0)
- **Kenney Car Kit completo (40+ modelli)**: https://kenney.nl/assets/car-kit
- **Quaternius Universal Base Characters & Animation Library**: https://quaternius.com/
- **Mixamo (auto-rigging + animazioni camminata/corsa/guida gratis)**: https://www.mixamo.com/
