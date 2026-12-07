# Lu Mussu te la Taranta — Storie della Terra d'Otranto

*Titolo di lavoro.* Un gioco open-world ambientato nel **Salento**, con una storia salentina che parte da **Galatina**,
nato sul motore open source [SanAndreasUnity](https://github.com/in0finite/SanAndreasUnity) (licenza MIT) e ora con un nucleo di gioco tutto suo.

![Anteprima della mappa](Docs/Salento/mappa_anteprima.png)

## Cosa c'è

| | |
|---|---|
| **Mappa del Salento** | Generata a runtime da `world.json`: costa, 20 paesi (Galatina, Lecce, Gallipoli, Otranto, Leuca, Soleto...), statali e provinciali, uliveti (anche quelli seccati dalla Xylella), muretti a secco, pajare, monumenti (Guglia di Soleto, Faro di Leuca, castelli, chiese in pietra leccese). Distanze fra paesi in scala ~1:3, paesi in scala 1:1. |
| **Storia** | 13 missioni in 6 capitoli, da Galatina a Santa Maria di Leuca. Dialoghi in dialetto salentino con traduzione. Vedi [STORIA.md](Docs/Salento/STORIA.md). |
| **Sistema missioni** | Missioni in JSON, senza scrivere codice: dialoghi, spostamenti, veicoli, nemici, alleati, timer, ora del giorno. Vedi [MISSIONI.md](Docs/Salento/MISSIONI.md). |
| **HUD** | Nome del paese (anche in dialetto) quando ci entri, obiettivi con distanza e direzione, sottotitoli, soldi, diario (**J**). |
| **Paesi reali** | Tutti i 20 paesi hanno vie, piazze, parchi, binari ed edifici presi da OpenStreetMap; dove OSM non ha gli edifici vengono generate case a schiera lungo le vie vere. Nei paesi di mare c'è la costa vera (l'isola di Gallipoli, il porto di Otranto, la baia di Leuca). Monumenti alle coordinate reali. Vedi [anteprima](Docs/Salento/paesi_anteprima.png). |
| **Locali** | ~1.500 attività vere nella loro posizione, con il nome storpiato (es. "Keys" → "Bar Chiavi", "Conad" → "Conat") e un'insegna originale, non il logo vero. |
| **Veicoli e pubblicità** | I veicoli hanno nomi di marche italiane storpiate (Fiet Pandora, Piaggo Apetta, Alfa Remo Giulietto, Lancetta Dedalo...), mostrati quando sali; le auto parcheggiate sono soprattutto utilitarie e pick-up da campagna. Lungo le strade ci sono cartelloni illustrati con marchi salentini storpiati (Caffè Quinta, Birra Ruffo, Radio Norma, Ferrovie del Sud Estremo, La Notte della Tarantola...). |
| **Vita in strada** | Minimappa del Salento (vie ed edifici veri, obiettivi e missioni), traffico con auto guidate dall'IA sulle strade vere e pedoni che passeggiano sui marciapiedi dei paesi. |
| **Modelli 3D** | Ogni monumento può essere sostituito da un modello vero (fotogrammetria o Blender): vedi [MODELLI.md](Docs/Salento/MODELLI.md). |

## Requisiti

- **Unity 6** (6000.x), con un account Unity collegato in Unity Hub (licenza Personal gratuita).
- Nessun file di altri giochi: mondo, personaggi, veicoli e armi sono tutti nostri o CC0.

## Come provarlo

1. Apri il progetto con Unity 6.
2. Menu **Salento → 1. Crea scena Salento** (crea `Assets/Scenes/Salento.unity`, vuota: il resto lo crea il codice).
3. Premi **Play**. Si parte dalla stazione di Galatina: entra nella colonna gialla e premi **Y**.

Per guardare la mappa senza giocare: **Salento → 2. Anteprima mappa nell'editor**.

| Tasto | |
|---|---|
| **WASD** / **Shift** | Cammina / corri (in auto: gas, freno/retro, sterzo) |
| **Mouse** | Gira la telecamera (clic per catturare il mouse, **Esc** per liberarlo) |
| **Tasto destro** / **sinistro** | Mira / spara (senza arma: pugno) |
| **F** | Sali / scendi dall'auto (anche quelle con qualcuno dentro) |
| **Spazio** | Freno a mano; salta la battuta di dialogo |
| **Y** | Inizia la missione (dentro la colonna gialla) |
| **J** | Diario delle missioni |
| **Tab** | Mappa grande (rotellina = zoom, frecce = sposta) |

## Struttura

```
Assets/Salento/
  Resources/Salento/world.json        ← la mappa: costa, paesi, strade, luoghi
  Resources/Salento/missions/*.json   ← le missioni
  Resources/Salento/towns/<id>.json   ← vie, edifici e costa reali da OpenStreetMap (tutti i paesi)
  Resources/Salento/negozi.json       ← i locali (generato da Tools/genera_negozi.py)
  Resources/Salento/veicoli.json      ← nomi dei veicoli e quanto spesso compaiono parcheggiati
  Resources/Salento/Pubblicita/       ← cartelloni (generati da Tools/genera_pubblicita.py)
  Resources/Salento/Landmarks/        ← modelli 3D dei monumenti (<id del luogo>.prefab)
  Resources/Salento/Veicoli/, Persone/ ← veicoli (Modelli/veicoli.py) e persone CC0 (.glb di Scitizia People)
  Scripts/Core/       personaggi, veicoli, armi, IA, comandi e telecamera
  Scripts/World/      generatori: terra e mare, paesi, campagna, monumenti, NavMesh
  Scripts/Missions/   gestore missioni, marcatori, HUD, salvataggio
  Scripts/SalentoBootstrap.cs         avvio della scena "Salento" e punto di partenza
  Scripts/Editor/     menu "Salento" in Unity
Tools/
  validate_salento.py   controlla mappa e missioni
  preview_map.py        disegna Docs/Salento/mappa_anteprima.png
  osm_download.py       scarica un'area da OpenStreetMap
  osm_to_salento.py     la converte per il gioco (+ case generate dove mancano)
  preview_town.py       disegna la pianta di un paese importato
  negozi_auto.py        nomi storpiati automatici per le attività vere di un paese (negozi_<paese>.json)
  genera_negozi.py      mette i locali al loro posto e prepara le insegne (tutti i negozi_*.json)
  genera_pubblicita.py  disegna i cartelloni da pubblicita.json
  genera_minimappa.py   disegna la minimappa e salva le curve delle strade (strade.json)
  modelli/              script per Blender dei monumenti (FBX in Resources/Salento/Landmarks)
Docs/Salento/          storia, formato delle missioni, roadmap
```


## Roadmap

Vedi [ROADMAP.md](Docs/Salento/ROADMAP.md).

## Licenze e crediti

- Nato da [SanAndreasUnity](https://github.com/in0finite/SanAndreasUnity) © James King e contributori, licenza MIT (vedi `LICENSE`).
- Persone: [Scitizia People](https://github.com/kayquer/scitizia-pessoas-64), CC0. I veicoli sono nostri (script Blender in `Modelli/veicoli.py`).
  README originale: [Docs/README_SanAndreasUnity.md](Docs/README_SanAndreasUnity.md).
- Dati dei paesi e delle attività: © OpenStreetMap contributors, licenza ODbL (va citato nei crediti del gioco).
- Storia, personaggi e attività commerciali sono inventati. I luoghi pubblici sono reali.
