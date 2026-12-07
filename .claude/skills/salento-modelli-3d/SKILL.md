---
name: salento-modelli-3d
description: Fare o migliorare i modelli 3D dei luoghi di GTA-Galatina (chiese, piazze, botteghe, monumenti) con script Blender, mantenendoli coerenti tra loro, in stile GTA e leggeri. Usala quando l'utente chiede un modello, un monumento, una piazza, un arredo, o di "migliorare" / "fare meglio" un modello esistente.
---

# Modelli 3D dei luoghi del Salento

L'utente non modella a mano: i modelli li costruisci tu con script Python eseguiti da Blender in background,
e glieli fai vedere con render PNG (spesso è al telefono). Guida completa per gli umani: `Docs/Salento/MODELLI.md`.

## Ambiente

- Blender: `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"` (sempre con `-b`). Sul PC **non c'è Python di
  sistema**: qualunque script Python del repo si lancia con `blender -b --python <script>`.
- Unity 6 è installato (vedi la skill salento-unity per compilare in batch); se non puoi provarlo in gioco, dillo.

## Il flusso

```bash
B="/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"
"$B" -b --python Tools/blender_landmark.py -- crea <id>                      # una volta: Modelli/<id>.blend in scala, origine sul luogo
"$B" -b Modelli/<id>.blend --python Modelli/<script>.py                      # (ri)costruisce la collezione "Modello"
"$B" -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta     # FBX in Assets/Salento/Modelli/
```

- `<id>` è l'id del luogo in `Assets/Salento/Resources/Salento/world.json` (es. `galatina_bar`). Il gioco carica
  `Resources/Salento/Landmarks/<id>.prefab` e toglie la sagoma OSM che contiene il punto del luogo.
- In Unity il menu **Salento → Crea prefab dei monumenti dai modelli** trasforma gli FBX in prefab.
- `esporta` unisce tutto in una mesh e crea `<id>_LOD0`, `<id>_LOD1` (senza pezzi < 1 m, metà triangoli) e `<id>_collider`.

## Dove scrivere

- Veicoli: `Modelli/veicoli.py` (una funzione per modello, registrata in `VEICOLI`; ruote `Ruota0..3` separate).
  Persone: .glb CC0 di Scitizia People in `Resources/Salento/Persone` (vedi `Modelli/persone_cc0/LEGGIMI.md`). `veicoli.py -- anteprima` fa il render.

- Luoghi nuovi: aggiungi una funzione in `Modelli/piazza.py` (o uno script nuovo per un gruppo di luoghi) e registrala in `WHAT`.
- Usa **solo** gli attrezzi di `Modelli/kit.py`: `box`, `prism`, `wedge`, `slab`, `lathe`, `tube`, `disc`, `arch_band`,
  `spiral`, `entablature`, `statue`, `inscription`, `prop`/`place` (arredi CC0), `build`, `save`.
  Il piano di facciata: x lungo il muro, z in alto, d verso chi guarda; `set_origin` / `set_frame` lo spostano.
- `Modelli/galatina_chiesa_madre.py` è lo script più dettagliato: guardalo come esempio di statue, nicchie, stemmi.

## Regole di stile (l'utente le ha chieste: coerenti, tipo GTA, deve girare bene)

1. **Colori solo da `kit.COLORS`**, che ricalca `SalentoMaterials.cs`. Non inventare tinte: se serve un materiale nuovo,
   aggiungilo lì con un commento che dice a cosa corrisponde nel gioco.
2. **Texture ≤ 256 px**, generate in `kit._textures`. Niente foto: gli arredi CC0 vengono abbassati da `kit._low_res`.
3. **Forme grosse e leggibili da lontano**: cornicioni, tende, insegne, persiane. Il dettaglio fine (dentelli, lettere,
   pieghe) solo dove l'utente lo chiede.
4. **Budget di triangoli (LOD0)**: bottega o casa 2–5k, piccola chiesa 3–6k, piazza con arredi ≤ 10k, monumento
   importante ≤ 15k. La Chiesa Madre è a ~44k **perché l'utente ha chiesto 45k**: non è il riferimento per gli altri.
5. **Arredi** (lampioni, panchine, tavolini, vasi, cestini): da `Modelli/props_cc0/` via `kit.prop(id, triangoli)`,
   con budget 150–500 triangoli ciascuno. Modelli nuovi solo da **Poly Haven** (CC0) o licenze che permettono il riuso:
   aggiungili a `Modelli/props_cc0/LEGGIMI.md`. Mai modelli estratti da altri giochi.
6. **Niente marchi reali** sulle insegne: le attività commerciali della storia sono inventate (vedi `Docs/Salento/STORIA.md`).

## Fedeltà ai luoghi veri

- Monumenti reali: cerca foto su **Wikimedia Commons** con l'API
  (`commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch=...`), scarica in una cartella
  nuova dello scratchpad, ritaglia i dettagli con Blender e guardali. Misura in proporzione alla larghezza OSM della facciata.
- Iscrizioni: trascrivi quello che leggi; dove la pietra è rovinata e completi tu, dillo all'utente.
- Cita le foto usate (licenza CC BY-SA) nella risposta e nel docstring dello script.

## Controllo prima di dire "fatto"

- Render EEVEE con sole e ombre: vista d'insieme + primo piano di ogni parte nuova. Leggi i PNG tu prima di mandarli.
- Per un luogo nella piazza, controlla anche la mappa dall'alto con le strade OSM: niente edifici o arredi sulle strade,
  facciata rivolta verso la via (`heading` in `world.json`: 0 = facciata a sud, 90 = ovest, 180 = nord, 270 = est).
- Riporta i triangoli di LOD0 / LOD1 / collider stampati da `esporta`.
- Manda all'utente **un solo PNG** che metta insieme le viste (in alto la foto di riferimento, se c'è) con `SendUserFile`.
