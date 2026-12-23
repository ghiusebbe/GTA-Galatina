---
name: salento-monumenti-statue
description: Fare per Salento Stories il modello vero di un monumento ai caduti, una statua su piedistallo, un busto, un cippo o un obelisco con figure, al posto di quello generico - foto, misure, posto sulla mappa, figure in bronzo o pietra scolpite con Blender, controlli e consegna. Usala quando l'utente chiede "gli altri monumenti ai caduti", il monumento o la statua di un paese (Lecce, Soleto, Casarano, Galatone, Copertino, Gallipoli...), o dice che un monumento è nel punto sbagliato, è generico o non somiglia a quello vero. Carica prima salento-modelli-3d; per il posto serve anche salento-mondo.
---

# Monumenti con statue (Salento Stories)

Serve a rifare gli altri monumenti come il **Monumento ai Caduti di Galatina** (`galatina_caduti`, dicembre 2026), che è l'esempio
completo: `Modelli/galatina_caduti.py`, `Tools/sorgenti/galatina_caduti/`.

Il metodo generale (foto, camere, materiali, LOD, errori già fatti) è in `salento-modelli-3d`: leggi `luoghi.md` e
`monumenti-da-foto.md`. Qui c'è solo quello che cambia quando il pezzo forte è una **figura**. Se si contraddicono, vince `salento-modelli-3d`.

| File | Quando |
|---|---|
| `da-fare.md` | subito: quali mancano, dove sono, quali foto esistono, da quale partire. **Aggiornalo** quando ne finisci uno |
| `Modelli/statue.py` | prima di scolpire: teste, elmetto, patina, scatole di collisione già pronti |

## Regole che non si discutono

- **Non inventare.** Quello che non si vede in nessuna foto si fa semplice e si scrive "stimato" in `LEGGIMI.md`.
- **Nomi dei caduti: mai.** Sulle lastre solo righe incise che non si leggono (`nomi()` in `galatina_caduti.py`). La dedica
  ("AI SUOI CADUTI") si scrive solo se si legge in una foto.
- **Statue di persone vere** (politici, santi recenti, letterati): la regola del progetto è "niente persone reali". Resta la forma generica;
  per farne una chiedi prima all'utente. Allegorie (Vittoria, Patria, fante senza nome) vanno bene. Chiedi anche se il monumento porta simboli del ventennio.
- **Foto**: solo per guardare e misurare, restano nello scratchpad. Nell'immagine per l'utente entrano solo foto con licenza libera, con
  autore e licenza scritti sotto; quelle con tutti i diritti riservati si guardano e basta.
- **Una fonte letta solo nel riassunto di una ricerca è una pista**, non un fatto: scrivi "da ricontrollare".

## Passi

1. **Scegli** da `da-fare.md`. Guarda se un'altra sessione ci lavora già: `git fetch`, rami e pull request aperte.
2. **Foto prima di tutto.** Ne servono almeno tre da punti diversi (fronte, tre quarti, vicino alla figura), meglio col retro. Con una o due
   non si misura: dillo all'utente e chiedigliene (basta il telefono: davanti, di lato, dietro, primo piano della figura) invece di tirare a indovinare.
   Commons da cloud risponde spesso 429: una richiesta ogni 10-15 secondi, larghezze standard (500, 960, 1280), e se insiste riprova più tardi.
3. **Che tipo è?** Guarda la foto intera e scrivi in una riga i pezzi, dal basso in alto. Non dare per scontato che sia "cippo con soldato": quello di Lecce è un
   obelisco di pietra scura con due ali, quello di Soleto due lastre alte con un rilievo di terracotta in mezzo.
4. **Posto**: sezione qui sotto. Va fatto prima di modellare.
5. **Misure**: `misure.json` e `Tools/fotocamera_foto.py`; per colonne, cippi e obelischi vale il punto 9 di `monumenti-da-foto.md`.
6. **Pietra**: gradini, base, piedistallo, fusto. Confronto con le foto (`--foto`) **prima** di toccare le figure: se il fusto non combacia, la statua finisce fuori posto.
7. **Figure**: sezione qui sotto. Una per volta, con uno scatto dopo ognuna.
8. **Esporta, prefab, controlli, documenti**: ultima sezione.

## Posto sulla mappa

1. Codice e coordinate da `da-fare.md`. Se in OpenStreetMap è una **sagoma** (`w...`) il centro è buono; se è un punto (`n...`) può essere fuori di metri.
2. Voce in `pois` di `world.json`, come questa (id = `<paese>_<nome>`):

   ```json
   {"id": "galatina_caduti", "name": "Monumento ai Caduti", "town": "galatina", "lat": 40.1750135, "lon": 18.1684155, "landmark": "",
    "clearRadius": 5, "heading": 336.5, "spianata": {"quota": 76.6, "piano": 10, "raccordo": 40}, "clearArea": "x,y;x,y;..."}
   ```

   `heading`: 0 = la fronte guarda a sud, 90 = ovest, 180 = nord, 270 = est. Si ricava dall'azimut della fronte + 180°.
3. **`spianata` quasi sempre.** Senza, il rilievo spiana circa 100 m attorno al modello e nei giardini nasce un gradone (a Galatina oltre 1 m). La
   quota è quella naturale del punto, da leggere **prima** di aggiungere il luogo (controprova: la CTR, `Tools/ctr_cache/<paese>.json`):
   `python3 Tools/monumenti.py --quota <paese> <lat> <lon>` la stampa per il punto e per 10 e 40 m attorno.
4. `clearArea` deve comprendere anche siepi e palmette del modello, se no il gioco ci pianta alberi dentro.
5. `python3 Tools/genera_rilievo.py` (fino a due minuti: lancialo in sottofondo). Confronta il file con quello di prima: devono cambiare **poche celle** attorno al
   monumento. Se cambia solo quello, rimetti com'era `Docs/Salento/rilievo_anteprima.png`.
6. **Togli il doppione generico**: col prefab già esistente, `python3 Tools/monumenti.py <estratto.json> <paese>` leva da `towns/<paese>.json` il
   monumento che cade entro `clearRadius` (almeno 4 m). Come si scarica l'estratto è scritto in cima allo script. Se resta, il punto di OSM è lontano: eccezione in `Tools/sorgenti/monumenti.json`.
7. `python3 Tools/controlla_aerea.py <scratchpad>/aerea --modelli <id>` appena c'è un FBX, anche grezzo.

## Figure

**Leggi le giunture sulla foto, non a occhio.** Trovate le camere, ogni pixel dà il punto vero se sai quanto sporge:

```bash
python3 Tools/fotocamera_foto.py Tools/sorgenti/<id>/misure.json --leggi <foto> 'spalla sx=690,1582,1.00' 'gomito sx=672,1650,0.98' ...
```

Servono: cima, mento, collo, spalle, gomiti, polsi, cintura, anche, ginocchia, caviglie, punte dei piedi, orli della veste, i due capi di ogni
oggetto in mano. La profondità `d` viene da una foto di lato; senza, si parte dal busto e si corregge confrontando due foto.

**Controlla le proporzioni prima di scolpire**: persona in piedi = 7,5-8 teste, mezzo corpo all'inguine. Le statue in alto spesso hanno testa
e busto più grandi apposta: se due foto lo confermano, tienilo.

**Quattro pelli separate, non una**, fuse ognuna con `scultura.scolpisci()`: quello che è sottile vuole un voxel più fine. Per una figura di 1,8-2 m:

| Pelle | Voxel | Triangoli | Lisciate |
|---|---|---|---|
| corpo | 0,0105-0,0125 | 6.500-7.000 | 2-4 |
| gambe, vesti e pieghe | 0,0085-0,0098 | 4.000-7.500 | 1 |
| cinghie, giberne, cuoi | 0,0072 | 3.600 | 1 |
| mani | 0,0062-0,0078 | 2.600-3.400 | 1 |

Per figure più grandi o più piccole scala il voxel con l'altezza. `leggera()` per quelle ripetute.

- **Testa**: `statue.testa("folla_uomo_02", altezza, giro, giu)` prende un viso dei passanti (Rocketbox, licenza MIT; va detto in `LEGGIMI.md` e `CREDITI.md`), senza
  capelli. Solo passanti `folla_*`, mai personaggi della storia: il giocatore li riconoscerebbe. Elmo, corona e capelli si aggiungono sopra.
  In cloud prima `git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/<file>.fbx"`.
- **Mani**: ogni dito è una `catena()` di 3-4 punti che gira **attorno** all'oggetto. Un pugno liscio sembra un moncone.
- **Pieghe**: `catena()` che si allarga scendendo (raggio da 0,008 a 0,025), a gruppi irregolari, mai a passo uguale. Pieghe anche dietro, bastano larghe.
- **Aste, canne, lance**: `kit.tube` diritto, fuori dalla fusione: il voxel le farebbe storte.
- **Elmi, scudi, ruote, bracieri**: gusci chiusi (`statue.elmetto`, `lathe`), non fusi.
- **Rilievi**: si leggono in pixel da una foto e si convertono con una funzione sola (`Q()` in `quadriga()`); sporgenza 2-6 cm, fondo più scuro.
- **Il piede tocca davvero**: scatto basso di lato. Una statua sospesa di 2 cm si vede per l'ombra.

**Bronzo**: tinta quasi nera e verde spento, colature chiare corte e verticali dipinte nella texture, niente lucido. `statue.patina(ob, materiale)`
dopo `kit.build()`: una proiezione sola, se no la patina si spezza a ogni triangolo. Il verde colato sulla pietra sta **solo sotto** il bronzo.
**Pietra e terracotta**: 4-6 tinte vicine come nelle chiese; le figure entro il 3-5% dal fusto, tranne se nella foto sono un altro materiale.

Scatto dopo ogni figura (circa 20 secondi), dallo stesso lato della foto:

```bash
blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- --scatto <uscita.png> <x,z,d camera> <x,z,d guardato> [lente] [larg,alt] [sole]
```

## Errori già fatti

| Si vede | Causa | Rimedio |
|---|---|---|
| Da lontano la statua perde testa, mani o gambe | LOD1 butta i pezzi piccoli | `ob["lod1_min"] = 0.14`; guarda LOD1 dall'FBX, non solo LOD0 |
| Collisioni con 10.000 triangoli | rocce, ciotole e statue nella mesh `Collider` | `sol(False)` mentre le fai e al loro posto `statue.ingombro()`: a Galatina da 11.810 a 302 |
| Busto generico come un birillo | un cilindro con una palla | petto, collo, testa, naso: quattro pezzi bastano (`Natura.cs`) |
| Monumento doppio, o nel punto sbagliato | targhe e busti presi per monumenti ai caduti, o il generico rimasto sotto | `Tools/monumenti.py`; mai spostare a mano gli oggetti in `towns/*.json` |
| Il giardino attorno diventa un piano | manca `spianata` | vedi "Posto sulla mappa" |
| Statua giusta in una foto e spostata in un'altra | profondità sbagliata | incrocia due foto, poi trasla solo il pezzo (`assesta()` in `fante()`) |
| Testa che guarda dalla parte sbagliata | segno di `giro` | `giro` > 0 = verso la destra di chi osserva |

## Controlli e consegna

1. `blender_landmark.py -- esporta`, poi `scrivi_prefab.py`. Guarda l'FBX con le facce posteriori nascoste, LOD0 e LOD1, davanti e dietro.
2. `anteprima_modello.py -- --foto` su **tutte** le foto; `--confronto` con `galatina_caduti` e un vicino.
3. Triangoli: Galatina ne ha 65.264 (LOD1 25.000, collisioni 302). Non c'è un tetto, ma per una statua sola su piedistallo di solito ne bastano 20-30.000.
4. `Tools/sorgenti/<id>/LEGGIMI.md`: fonti con licenze, misure col margine, che cosa è stimato. Poi `MODELLI_ELENCO.md`, `COSA_CE.md`, `da-fare.md` qui accanto.
5. `python3 Tools/validate_salento.py` e gli altri controlli di `CLAUDE.md`.
6. All'utente **un'immagine sola**: foto e modello dallo stesso punto, intero, primo piano di ogni figura, retro. E in parole semplici: che cosa è stimato, che cosa
   guardare in gioco (appoggia a terra? alberi dentro? si vede bene da lontano?), e se non è stato provato in Unity.
