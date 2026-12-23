# Leuca: monumenti attorno al santuario, fonti

Colonna della Madonna, portico del piazzale, croce del 1901, Croce Pietrina e colonna romana: `Tools/modelli/leuca_monumenti.py` (senza
Blender; le figure si scolpiscono con `Tools/modelli/scolpire.py`). Nessuna foto vera nei modelli né nel progetto: le foto sono servite solo
per misurare. Posizioni e piante: OpenStreetMap (© contributori OSM, ODbL), ricontrollate sulla foto aerea 2023 (© Regione Puglia, SIT Puglia).

| Luogo | OSM | Fonti per la forma | Misure |
|---|---|---|---|
| `leuca_colonna` | w378619787 | Wikimedia Commons: "Statue of Santa Maria di Leuca 01" e "03", "Basilica di Santa Maria de Finibus Terrae 21" e "22" | base 2,1 x 2,0 m girata di 13°; alta 13,3 m con la statua (margine 0,7 m) |
| `leuca_porticato` | w666527569, w666527570 | Commons: "Castrignano del Capo - Basilica santuario... 2023-09-25 15-24-28 001", "Santa Maria di Leuca, il piazzale. - panoramio", "Santa Maria di Leuca,Puglia - panoramio (19)" | 14 archi dritti e 8 in curva, uno ogni 3,8-3,9 m (quelli in curva dalle ombre dei pilastri nelle foto aeree 2016, 2019 e 2023), larghi 2 m e alti 2,7; muro di 3,6 m |
| `leuca_croce_1901` | w378620674 | due foto di leucaweb.it (tutti i diritti riservati: solo guardate); iscrizioni dal sito della basilica | base 2,75 x 2,5 m; alta 7,3 m (margine 0,5 m) |
| `leuca_croce_pietrina` | n11640716950 | due foto di leucaweb.it (solo guardate); "forma ottagonale" dal sito della basilica | pilastro largo 1 m, alto 4,1 m; croce di ferro 1,8 m |
| `leuca_colonna_romana` | w378619822 | Commons: "Leuca Acquedotto Pugliese spillway Cascata Monumentale-3213" e "3214" (dall'alto); scheda ICCD16287454 | base 3 x 2,7 m girata di 19°; alta 13,1 m |

Altezze: dalle proporzioni nelle foto, tarate sulla pianta di OpenStreetMap, e dall'ombra nella foto aerea confrontata con quella del faro.

## Dalle foto

- **Colonna** (1694): dado a blocchi con lo stemma grande consumato a nord e uno piccolo in cornice a ovest, cornice a gradoni, fusto a rocchi con
  le giunte che si vedono, capitello composito, tamburo tondo, Madonna di marmo bianco col velo e il manto e un globo fra le mani. Guarda a nord.
- **Portico**: archi tondi in blocchi di pietra, dorso a spiovente più grigio; verso il piazzale lesene basse con la cornicetta e stemmi consumati.
- **Croce del 1901**: tronco di piramide a filari con licheni chiari, croce massiccia di pietra; a est stemma del vescovo e lapide. Le quattro
  iscrizioni sono quelle riportate dal sito della basilica (`page.php?id=58`); nella foto si legge e combacia solo quella a est.
- **Croce Pietrina** (1571): zoccolo quadrato, gradino ottagonale, pilastro ottagonale mangiato dal vento, cornice, cima spezzata, croce sottile di
  tondino di ferro con le punte a trifoglio.
- **Colonna romana**: fusto grigio tutto d'un pezzo, capitello chiaro, base di marmo, piedistallo di lastre, gradone.

## Stimato

- Stemmi: scudi generici, il disegno vero non si legge. Fa eccezione quello a sinistra della statua del papa (calotta e conchiglia a spicchi, 45 x 50 cm),
  preso da una foto; lo stesso è ripetuto su un altro pilastro.
- Quali pilastri del tratto dritto del portico hanno lo stemma; il fianco del portico verso il mare è liscio come nella foto (19).
- Colonna romana: capitello (una didascalia di Wikipedia dice "corinzia", nelle foto dall'alto è piccolo) e profilo del piedistallo. Le scritte del
  1939 non si leggono in nessuna foto e non ci sono: piedistallo liscio.
- Verso della Croce Pietrina: braccia da nord a sud, zoccolo girato di 32°.
- Il retro della Madonna.

## Restano generiche, apposta

- La statua di (427.2, -12.5): forse un santo recente, resta generica. Quella di papa Benedetto XVI davanti al portico invece è fatta, su richiesta
  dell'utente: `Tools/sorgenti/leuca_papa/LEGGIMI.md`.
- Cristo Risorto (351.2, 69.6), le due statue di (413, -6.4) e (452.9, -31.6), la pietra "km 0" (505.2, -101.5) e la scultura del lungomare (227.9, -42.2):
  nessuna foto trovata.
- Le 14 stazioni di bronzo della Via Crucis nella pineta (2001) non sono in gioco: nessuna foto libera. Punti in OpenStreetMap.

## Cambi ai pezzi vicini

- La colonna e un muretto ad archi erano dentro il modello della basilica: tolti da `leuca_basilica.fbx` con `Tools/togli_pezzo_fbx.py` (e dallo script in
  `Modelli/citta_salento.py`), coi gradini accorciati fin dove finisce la chiesa. Il file `.blend` va rifatto sul PC rilanciando lo script.
- Il piazzale è in piano (`spianata` con `"netta": true` in `world.json`), a 59,5 m: nella Carta Tecnica la basilica è a 61,3 e il
  faro a 58,3. Prima scendeva di 8 m verso ovest.
- Anche la piazzetta della colonna romana è quasi in piano, a 14 m (prima scendeva di 8 m da un lato all'altro).
