# Sala Slot SalentoBet, interno (`sala_slot_interno`)

Interno inventato (la sala e il marchio SalentoBet sono fittizi), con l'aspetto di un centro scommesse
italiano di oggi: pavimento chiaro, pareti bianche con fascia blu e filo giallo, parete di schermi,
banconi per le schedine, cassa con insegna, totem self-service, angolo slot. Nessun marchio vero.

- Script: `Tools/modelli/sala_slot.py` (Blender 4.4). Esporta `Assets/Salento/Resources/Salento/Props/sala_slot_interno.json`
  e le texture `Assets/Salento/Resources/Salento/Textures/props/sala_*.png`; anteprime in `Docs/Salento/modelli/sala_slot_interno_*.png`.
- Texture di pavimento e schermi (quote, classifica, campo, marchio): generate dallo script.
- Misure stimate: stanza 9 x 12 m alta 3,4; slot alte 1,85 m; totem 1,75 m; banconi alti 1,1 m; cassa 1,05 m;
  schermi da 70 pollici (1,56 x 0,88 m). I modelli scaricati vengono riscalati a queste misure.

## Arredi CC0 (Poly Haven, https://polyhaven.com, pubblico dominio)

Scaricati in glTF 1k in `Tools/ref_models/polyhaven/<id>/`; lo script li alleggerisce e riduce la texture a 128 px.

| id | Modello | Uso |
|---|---|---|
| `bar_chair_round_01` | Bar Chair Round 01 | sgabelli alle slot e ai banconi |
| `modern_arm_chair_01` | Modern Arm Chair 01 | poltroncine davanti agli schermi |
| `security_camera_01` | Security Camera 01 | telecamere agli angoli |
| `WetFloorSign_01` | Wet Floor Sign 01 | cartello del pavimento bagnato all'ingresso |
| `office_notepads` | Office Notepads | block-notes sui banconi |
| `potted_plant_02` | Potted Plant 02 | piante all'ingresso (già usata dall'officina) |

## Arredi CC-BY (Sketchfab, licenza Creative Commons Attribution 4.0)

Totem, banconi e cassa sono modelli già fatti, scaricati da Sketchfab in `Tools/ref_models/sketchfab/<nome>/model.glb`.
La licenza CC-BY chiede di citare l'autore: i crediti sono qui e in `Docs/Salento/CREDITI.md`.
Lo script li alleggerisce, li riscala alle misure vere e riduce le texture a 128 px.

| nome | Modello (autore) | Link | Uso |
|---|---|---|---|
| `slot_jackpot` | "Slot Machine" di deepakyhr | https://sketchfab.com/3d-models/slot-machine-aff86b4e07fe4a22bc1b6bc3fa91d662 | non più usato (dal 25/12/2026 le slot sono nostre: `Tools/modelli/slot_taranta.py`) |
| `totem_biglietti` | "Train Ticket Machine" di Nader.Kaseb | https://sketchfab.com/3d-models/train-ticket-machine-1dcdc3cc7052413f8822878470bca9c6 | i tre totem self-service |
| `bancone_curvo` | "Reception Desk" di Guilherme Sena | https://sketchfab.com/3d-models/reception-desk-b6785150cb1f4855b5c9d13cb7d32550 | i banconi delle schedine |
| `bancone_l` | "Reception Desk" di mrhopps | https://sketchfab.com/3d-models/reception-desk-d3c80240c2fc446688958311a8e3c086 | il bancone della cassa |
| `cassa_pos` | "Cash register - Free low poly" di LagzDesign | https://sketchfab.com/3d-models/cash-register-free-low-poly-61e3aada0b7b4c6db8fd67215e526bdd | i registratori di cassa |

Per scaricarne altri serve il token API di Sketchfab (impostazioni dell'account): usa solo modelli CC0 o CC-BY,
mai "NonCommercial" o "NoDerivatives", e scarta quelli con personaggi o marchi veri.
