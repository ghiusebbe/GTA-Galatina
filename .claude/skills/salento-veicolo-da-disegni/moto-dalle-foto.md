# Moto, scooter e motorini dalle foto

Per i mezzi a due ruote (e per qualunque mezzo di cui un disegno a quattro viste non si trova) le misure si leggono su **foto vere
dello stesso esemplare**. Provato sul Ciaone 50 (`Modelli/officina/ciaone_50.py`, voce 481): risultati in `banchi-di-prova.md`, n. 6.

## Quando conviene farla da zero

| Mezzo | Strada |
|---|---|
| Motorino a pedali, scooter: motore dietro carter o scocca | da zero, con questo metodo |
| Moto carenata | da zero si può; prima guarda se su Sketchfab ce n'è una CC-BY adatta |
| Moto col motore a vista (custom, naked, enduro) | prima un modello scaricato, con `Modelli/moto.py`. Il motore sono decine di pezzi piccoli e diversi (alette, carter, carburatore, collettori, cavi, catena): servono molte più foto, da vicino e dai due lati, e tanti triangoli; le sagome non lo controllano, perché sta dentro il contorno. **Non è impossibile**: se si prova, si comincia da un monocilindrico semplice |

## 1. Le foto

- Almeno **quattro foto dello stesso mezzo**: i due fianchi e due tre quarti (davanti e dietro, meglio da lati opposti). Intere, non
  ritagliate, da 1.500 pixel in su, sterzo il più dritto possibile. **Fondo bianco** (musei, aste, concessionari): serve a `combacia`.
- Mai mescolare esemplari o versioni: cambia un parafango e i conti non tornano più.
- Le foto stanno in `$L`, mai nel repo e mai come texture. Fonte e autore nel `"fonte"` del JSON e in cima alla ricetta.
- Dalla scheda bastano **passo** e misura delle gomme. Lunghezza e larghezza si tengono da parte: sono la prova che i conti tornano.

## 2. Da dove è stata scattata ogni foto

`Tools/foto_veicolo.py` (comandi e formato del JSON in cima al file; esempio vero: `Modelli/officina/ciaone_50_foto.json`).

1. `griglia` per leggere i pixel. Per ogni foto: gli ovali delle due ruote, a occhio, e **almeno 8 punti** sparsi in alto, in basso,
   davanti, dietro e a larghezze diverse: dadi, viti, angoli netti. Lo stesso punto in più foto vale doppio; i pezzi uguali a destra e
   a sinistra si segnano `"coppia"`.
2. `camere`: errore medio **sotto i 3-4 pixel** per foto. Un punto con l'errore molto più grande degli altri è letto male o non è lo
   stesso pezzo: si toglie, non si aggiusta. Pedivelle, manubrio e tutto quello che gira **non** sono simmetrici né uguali fra le foto.
3. Prova del nove: lunghezza e larghezza che escono contro la scheda. Se non tornano entro il 2% non si modella ancora.

## 3. Leggere le misure

- **Fianco**: `piano` raddrizza la foto a una certa x (la larghezza a cui sta il pezzo) con una riga ogni 5 cm: da lì si leggono i
  profili. **La x conta**: un pezzo sulla mezzeria letto sul piano del carter viene più piccolo (qui 1,7% per 5 cm).
- **Larghezze**: `misura`, da una foto di tre quarti, dà la x di un punto che sta su una linea del fianco già nota.
- **Punti isolati** (specchietto, leve, attacchi): `punto`, lo stesso pixel in due foto; lo scarto deve stare sotto il centimetro.

## 4. Modellare

Ricetta con `kit_moto.py` accanto a `kit.py`. Un pezzo per nome, il materiale è già quello del gioco (`vernice`, `plastica`, `gomma`,
`cromo`, `alluminio`, `ferro`, `fanale`, `fanale_rosso`, `fanale_freccia`...: l'elenco è `COLORI` in `moto.py`), niente texture.

| Attrezzo | A cosa serve |
|---|---|
| `off = OfficinaMoto(nome)`, `off.bm("Pezzo", "materiale")`, `off.consegna()` | come `Officina`: con `-- <cartella>` prova, senza scrive la zip |
| `sezioni(bm, stazioni)` | telaio stampato, forcella: sezioni che cambiano larghezza lungo un profilo |
| `piastra(bm, poli, x0, x1)`, `blocco(bm, poli, mezza)` | carter, coperchi, pedana, faro: contorno letto di fianco con lo spessore e lo smusso |
| `asta(bm, stazioni, tondo)`, `tubo_curvo(bm, punti, r)`, `curva`, `cammina` | bracci, tubi, manubrio, cavi, cavalletto |
| `parafango(bm, fuori, dentro, mezza, n)` | lamiera a U da due linee del fianco. **Il pezzo si chiama `Parafango...`**: il convertitore gli dà anche il dietro |
| `sella(bm, fette)` | sella a fette |
| `ruota_a_raggi(off, "Wheel_F", ...)` | gomma, cerchio, mozzo e raggi incrociati; `Wheel_F` e `Wheel_R` sono i nomi che fanno girare le ruote |
| `tornio`, `loft`, `specchia` | mozzi, dadi, pezzi tondi; l'altro lato |

Prima gomme, telaio e forcella, poi il controllo del punto 5, poi il resto. Le scritte e gli stemmi veri non si fanno.

## 5. Controllo sulle foto (a giri, come per i disegni)

```bash
V="blender -b $L/m/<nome>.blend --python Tools/officina_viste.py --"
$V foto $L/foto/<nome>_foto_camere.json <foto> $L/m/f.png 1600                      # il modello dallo stesso punto della foto
python3 Tools/foto_veicolo.py sovrapponi <misure.json> <foto> $L/m/f.png $L/m/s.png --cartella $L/foto     # i suoi bordi sulla foto
python3 Tools/foto_veicolo.py combacia   <misure.json> <foto> $L/m/f.png --cartella $L/foto                # percentuale e scarto in mm
```

- Obiettivo: **92% in tutte le foto**, contorno a 4 mm di mediana. Una moto è fatta di tubi e buchi: il 95% delle auto non vale.
- `combacia` conta i cerchi pieni (i raggi sporcano il numero) e salta le zone `"togli"` (cavalletto giù, ombra).
- Un vetro trasparente su fondo bianco risulta "mancante": è la foto, non il modello.
- L'interno del contorno (viti, coperchi, cavi) si guarda sull'immagine di `sovrapponi`: la percentuale non lo vede.

## 6. Consegna

1. Voce in `veicoli_esterni.json` con `"moto": {"nostra": true, "aggiunte": [["targa", {...}]]}`: è già dritta, in metri e coi materiali
   giusti. La targa si mette sul portatarga (`y`, `z`, `inclina`), se no `posa_targhe.py` ne sceglie il posto da solo e può finire sotto la sella.
2. Voce in `veicoli.json` con `"seat"` e `"manubrio"` (come si misurano: `salento-modelli-3d/veicoli-stile.md`, "Moto nuove"); i
   cinquantini hanno `"targa": "ciclomotore"`. Poi `posa_targhe.py`, `veicoli_lontani.py`, `pilota_moto.py` con due personaggi.
3. **Guarda l'FBX da vicino** (ruota, parafango, forcella) col retro delle facce nascosto, come in gioco, e accanto a `462` e `448`.

## Errori già fatti, da non rifare

- togliere le facce nascoste guardandole da pochi punti: spariscono triangoli visibili a metà e il bordo gomma-cerchio viene a
  dentini, il parafango bucato. Per i mezzi nostri c'è `facce_nostre` (`moto.py`), che guarda 15 punti per faccia;
- gomma e cerchio che si sovrappongono di qualche millimetro: si vedono uno attraverso l'altro. Partono dallo stesso bordo;
- segnare la pedivella destra come copia della sinistra: sono girate di mezzo giro, e i conti di tutte le foto si spostano;
- fidarsi della percentuale coi raggi dentro: due pixel di differenza sui raggi costano dieci punti che non esistono;
- la targa da moto su un cinquantino: ha la sua, più piccola (14 x 12 cm).
