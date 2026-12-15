# Officina, interno (`officina_interno`)

Officina di paese inventata, vissuta: cemento con aloni e macchie d'olio, zoccolo a smalto verde e intonaco
ingiallito, neon al soffitto. Nessun marchio vero.

- Script: `Tools/modelli/officina.py` (Blender 4.4). Esporta `Assets/Salento/Resources/Salento/Props/officina_interno.json`
  e le texture `Assets/Salento/Resources/Salento/Textures/props/off_*.png`; anteprime in `Docs/Salento/modelli/officina_interno_*.png`.
- Texture di pavimento, pareti e macchie d'olio: generate dallo script. Il calendario (ricambista inventato,
  "Ricambi Lu Pistone") lo disegna `Tools/genera_calendario_officina.py`.
- L'insegna in fondo non è nel modello: la monta il gioco (`OfficinaGarage.cs`) con nome, colori e icona dell'officina
  (`signNome`, `signTitolo`, `signMotto` in `world.json`), perché l'interno è lo stesso per tutte le officine.
- Misure: stanza 11 x 13 m alta 4,4; ponte a due colonne alto circa 3,2 m con le colonne a 3,44 m l'una dall'altra;
  banco 3,7 m; portagomme alto 2,4 m; fusti da 200 litri (0,6 x 0,88 m). I modelli scaricati vengono riscalati.

## Arredi CC-BY (Sketchfab, licenza Creative Commons Attribution 4.0)

Scaricati in `Tools/ref_models/sketchfab/<nome>/model.glb`; lo script li alleggerisce e riduce le texture a 128-256 px.

| Nome | Modello | Autore | Link |
|---|---|---|---|
| `ponte_due_colonne` | Car lift | eaglefromfuture | https://sketchfab.com/3d-models/ba71df728bca4be3ad5211974825e7b3 |
| `banco_officina` | Workbench | jjchalupnik | https://sketchfab.com/3d-models/9634d6a81a494925a909512c8048f446 |
| `banco_vecchio` | Workbench | Heroinfather | https://sketchfab.com/3d-models/9903d3f3a9c94c478cca7eee8ba9e6ab |
| `gru_motori` | Engine Crane | AlexTSK | https://sketchfab.com/3d-models/27e241254b2848739f99e68f6a3e595c |
| `portagomme` | Tire Rack | roughdominator | https://sketchfab.com/3d-models/3e4fdc69fe5f428082242a32a343c28a |
| `carrello_rosso` | Mechanic Tool Cart | dinoxwave | https://sketchfab.com/3d-models/b6845c7028ff4c73a0b62e78ef2b3500 |
| `sgabello_meccanico` | Mechanic Stool | dinoxwave | https://sketchfab.com/3d-models/8bbe9eb987144c478e466a91f6eaea10 |
| `carrellino_meccanico` | Mechanic Creeper | dinoxwave | https://sketchfab.com/3d-models/0b6cb4e14cbf4664839328192deb9642 |
| `cric` | Car Jack | alterbotcreations | https://sketchfab.com/3d-models/846619bef5ad4aa6b5b4951203900efe |
| `pannello_forato` | Tool Storage Board | sousinho | https://sketchfab.com/3d-models/a298746adb5946b997cc19618cb110e5 |
| `fusto_blu` | Oil Drum (Game Model) | makivic | https://sketchfab.com/3d-models/6a6a7ece4bc04105b8a229594d30b5ef |
| `fusto_rosso` | Oil Drum | staticcc | https://sketchfab.com/3d-models/19dd57bd8ce143098a2d0c9f0ad19d3e |

## Arredi CC0 (Poly Haven, https://polyhaven.com, pubblico dominio)

`rollershutter_door`, `old_tyre`, `rusted_wheel_rim_01`, `metal_tool_chest`, `metal_jerrycan`, `old_military_compressor`,
`steel_frame_shelves_01`, `barrel_03`, `tool_cart`, `korean_fire_extinguisher_01` (glTF 1k in `Tools/ref_models/polyhaven/<id>/`).
