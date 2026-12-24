# Moto, scooter e motorini dalle foto

> **Auto, furgoni e camion** di cui ci sono solo foto: stesso metodo, ma con `Tools/foto_simmetria.py` (4-8 foto, ognuna con la sua `"focale"` se lo zoom cambia, una
> ventina di pezzi uguali a destra e a sinistra; non servono gli ovali delle ruote). Esempi: `omm_gattino_foto.json`, banco n. 20, e
> `lamborghina_trattore_foto.json` (motore a vista: `vista` raddrizza la foto su un piano con la griglia), banco n. 21.

Per i mezzi a due ruote (e per qualunque mezzo di cui un disegno a quattro viste non si trova) le misure si leggono su **foto vere
dello stesso esemplare**. Provato su un motorino (Ciaone 50, `Modelli/officina/ciaone_50.py`, voce 481) e su una moto col motore a
vista (Gilerra Saturnu 500, `gilerra_saturnu.py`, voce 523): risultati in `banchi-di-prova.md`, n. 6 e 7.

## Quando conviene farla da zero

| Mezzo | Strada |
|---|---|
| Motorino a pedali, scooter: motore dietro carter o scocca | da zero, con questo metodo |
| Moto carenata | da zero si può; prima guarda se su Sketchfab ce n'è una CC-BY adatta |
| Moto classica col motore a vista (un cilindro, raffreddata ad aria) | da zero, con questo metodo più il punto 4b: è venuta meglio delle scaricate. Servono sei foto grandi (2.500 pixel) e il doppio della lettura |
| Naked, custom, enduro moderne (due o quattro cilindri, tubi, radiatore, cavi ovunque) | mai provata da zero: prima un modello scaricato, con `Modelli/moto.py` |

## 1. Le foto

- Almeno **quattro foto dello stesso mezzo**: i due fianchi e due tre quarti (davanti e dietro, meglio da lati opposti). Intere, non
  ritagliate, da 1.500 pixel in su, sterzo il più dritto possibile. **Fondo liscio** (musei, aste, concessionari): serve a `combacia`; se
  è sfumato o colorato, nel JSON `"fondo": "sfumato"`. Col motore a vista servono sei foto (i due fianchi e quattro tre quarti).
- Mai mescolare esemplari o versioni: cambia un parafango e i conti non tornano più.
- Le foto stanno in `$L`, mai nel repo e mai come texture. Fonte e autore nel `"fonte"` del JSON e in cima alla ricetta.
- Dalla scheda bastano **passo** e misura delle gomme (davanti e dietro diverse: `"raggio": {"ant": ..., "post": ...}`). Lunghezza e larghezza si tengono da parte: sono la prova che i conti tornano.

## 2. Da dove è stata scattata ogni foto

`Tools/foto_veicolo.py` (comandi e formato del JSON in cima al file; esempio vero: `Modelli/officina/ciaone_50_foto.json`).

1. `griglia` per leggere i pixel. Per ogni foto: gli ovali delle due ruote, a occhio, e **almeno 8 punti** sparsi in alto, in basso,
   davanti, dietro e a larghezze diverse: dadi, viti, angoli netti. Lo stesso punto in più foto vale doppio; i pezzi uguali a destra e
   a sinistra si segnano `"coppia"`.
2. `camere`: errore medio **sotto i 3-4 pixel** per foto. Un punto con l'errore molto più grande degli altri è letto male o non è lo
   stesso pezzo: si toglie, non si aggiusta. Pedivelle, manubrio e tutto quello che gira **non** sono simmetrici né uguali fra le foto.
   Di manopole, pedane e gommini si segna sempre il **capo esterno**: è l'unico che si vede uguale da tutte le parti.
3. Prova del nove: lunghezza e larghezza che escono contro la scheda. Se non tornano entro il 2% non si modella ancora.

## 3. Leggere le misure

- **Fianco**: `piano` raddrizza la foto a una certa x (la larghezza a cui sta il pezzo) con una riga ogni 5 cm: da lì si leggono i
  profili. **La x conta**: un pezzo sulla mezzeria letto sul piano del carter viene più piccolo (qui 1,7% per 5 cm).
- **Larghezze**: `misura`, da una foto di tre quarti, dà la x di un punto che sta su una linea del fianco già nota.
- **Punti isolati** (specchietto, leve, attacchi): `punto`, lo stesso pixel in due foto; lo scarto deve stare sotto il centimetro.
- **Tanti contorni** (motore, telaio): non si trascrivono a mano in metri. Si leggono in pixel sulle viste di `piano`, si scrivono in un
  JSON con la x vera del pezzo, e `profili` li porta in metri tutti insieme (`<nome>_profili.json`, che la ricetta apre con
  `profili("<nome>")`). Così un pezzo si legge su una vista comoda anche se sta a un'altra larghezza, e si corregge rileggendo.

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
| `sella(bm, fette)`, `serbatoio(bm, fette, incavo=...)` | sella; serbatoio a goccia con l'incavo per le ginocchia |
| `ruota_a_raggi(off, "Wheel_F", ...)` | gomma, cerchio, mozzo e raggi incrociati; `Wheel_F` e `Wheel_R` sono i nomi che fanno girare le ruote |
| `tornio`, `loft`, `specchia` | mozzi, dadi, pezzi tondi; l'altro lato |

Prima gomme, telaio e forcella, poi il controllo del punto 5, poi il resto. Le scritte e gli stemmi veri non si fanno.

## 4b. Il motore a vista

La percentuale delle sagome non lo vede (sta dentro il contorno), quindi si legge e si controlla a parte.

1. **Una vista raddrizzata per lato**, solo motore, a 3.000 pixel per metro o più: si legge come un disegno. Prima l'elenco di tutti i
   pezzi che si vedono, poi i contorni, un nome per uno. Sulla Saturnu erano 110 contorni.
2. **Le profondità dalle viti**: la stessa vite in tre foto (`punto`) dice a che x sta il coperchio, con 1-2 mm di scarto. Bastano 3-4
   viti per coperchio. È la cosa che fa sembrare vero il motore: coperchi a quote diverse, non un disegno piatto.
3. **Attrezzi**: `alette` (cilindro e testa), `coperchio` (contorno che si gonfia, con la flangia), `blocco` (carter, magnete), `vite`,
   `dado` e `fila`, `tornio` (candela, carburatore, dinamo), `tubo_curvo` (scarico, cavi), `catena`, `molla`, `bollo` (fori).
4. **Fra un'aletta e l'altra ci vuole scuro**: fusto e condotti in `ferro`, alette in `alluminio`. Tutto dello stesso grigio, le alette
   spariscono. Spesse 4 mm su un passo di 10: più sottili, da lontano non si vedono.
5. **Due grigi**: coperchi lucidati in `cerchione`, fusioni opache in `alluminio`, tubi e dadi in `cromo`, viti in `ferro`.
6. **I cavi si fanno**: candela, benzina, gas, freno, impianto. Sono pochi triangoli e senza sembra un modellino. Le punte devono finire
   **dentro** un altro pezzo, e non devono attraversare il serbatoio: si guarda nell'FBX.
7. **Triangoli**: dadi e viti sono cento e più, contano loro. Un dado con rondella e punta sta sotto i 60, una vite sotto i 25, un foro 4.
   Tubi a otto lati con `off.consegna(angolo=47)` e `"angolo": 47` nella voce `"moto"`: restano tondi alla vista.
8. **Controllo**: foto e modello **accanto**, ingranditi sul motore, dalle sei foto. Un giro per lato, pezzo per pezzo con l'elenco.

## 5. Controllo sulle foto (a giri, come per i disegni)

```bash
V="blender -b $L/m/<nome>.blend --python Tools/officina_viste.py --"
$V foto $L/foto/<nome>_foto_camere.json <foto> $L/m/f.png 1600                      # il modello dallo stesso punto della foto
python3 Tools/foto_veicolo.py sovrapponi <misure.json> <foto> $L/m/f.png $L/m/s.png --cartella $L/foto     # i suoi bordi sulla foto
python3 Tools/foto_veicolo.py combacia   <misure.json> <foto> $L/m/f.png --cartella $L/foto                # percentuale e scarto in mm
```

- Obiettivo: **92% in tutte le foto**, contorno a 4 mm di mediana. Una moto è fatta di tubi e buchi: il 95% delle auto non vale.
- `combacia` conta i cerchi pieni (i raggi sporcano il numero) e salta le zone `"togli"` (cavalletto giù, ombra). Con un quarto nome di
  file salva la maschera (rosso solo modello, blu solo foto): prima di correggere si guarda dove sta l'errore.
- Un vetro trasparente su fondo bianco risulta "mancante": è la foto, non il modello.
- L'interno del contorno (viti, coperchi, cavi) si guarda sull'immagine di `sovrapponi`: la percentuale non lo vede.

## 6. Consegna

1. Voce in `veicoli_esterni.json` con `"moto": {"nostra": true, "aggiunte": [["targa", {...}]]}` (quattro ruote: anche `"quad": true`): è già dritta, in metri e coi materiali
   giusti. La targa si mette sul portatarga (`y`, `z`, `inclina`), se no `posa_targhe.py` ne sceglie il posto da solo e può finire sotto la sella.
2. Voce in `veicoli.json` con `"seat"`, `"manubrio"` e `"pedane"` (come si misurano: `salento-modelli-3d/veicoli-stile.md`, "Moto nuove"); i
   cinquantini hanno `"targa": "ciclomotore"`. Poi `posa_targhe.py`, `veicoli_lontani.py`, `pilota_moto.py` con due personaggi.
3. **Guarda l'FBX da vicino** (ruota, parafango, forcella) col retro delle facce nascosto, come in gioco, e accanto a `462` e `448`.

## Errori già fatti, da non rifare

- un pezzo appoggiato al serbatoio col bordo dietro a filo: restano fessure chiare. Il bordo che non si vede va **dentro**, di 3-4 cm;
- FBX e zip appena fatti, prima di allinearsi con `main`: con `git stash` tornano segnaposto da 130 byte. Si rifanno, o `git lfs smudge`;
- un pezzo largo (portatarga, sella) letto sul bordo ma messo in mezzeria: viene spostato di 2 cm. Conta la x di **quello che si vede**;
- percentuali basse (65-85%) al primo giro con linee già giuste: era il fondo della foto, non il modello. Prima si guarda la maschera;
- togliere le facce nascoste guardandole da pochi punti: spariscono triangoli visibili a metà e il bordo gomma-cerchio viene a
  dentini, il parafango bucato. Per i mezzi nostri c'è `facce_nostre` (`moto.py`), che guarda 15 punti per faccia;
- gomma e cerchio che si sovrappongono di qualche millimetro: si vedono uno attraverso l'altro. Partono dallo stesso bordo;
- segnare la pedivella destra come copia della sinistra: sono girate di mezzo giro, e i conti di tutte le foto si spostano;
- fidarsi della percentuale coi raggi dentro: due pixel di differenza sui raggi costano dieci punti che non esistono;
- la targa da moto su un cinquantino: ha la sua, più piccola (14 x 12 cm).
