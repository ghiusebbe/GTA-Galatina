---
name: salento-monumenti-statue
description: Fare per Salento Stories il modello vero di un monumento ai caduti, una statua su piedistallo, un busto, un cippo o un obelisco con figure, al posto di quello generico - foto, misure, posto sulla mappa, figure in bronzo o pietra scolpite con Blender, controlli e consegna. Usala quando l'utente chiede "gli altri monumenti ai caduti", il monumento o la statua di un paese (Lecce, Soleto, Casarano, Galatone, Copertino, Gallipoli...), o dice che un monumento è nel punto sbagliato, è generico o non somiglia a quello vero. Carica prima salento-modelli-3d; per il posto serve anche salento-mondo.
---

# Monumenti con statue (Salento Stories)

Serve a rifare gli altri monumenti come gli otto già fatti (dicembre 2026). Parti da quello che somiglia di più al tuo:

| Esempio | Tipo | Da copiare |
|---|---|---|
| `Modelli/galatina_caduti.py` | cippo alto con figure davanti, in cima e sul retro | fante in piedi, rilievo, roccia, scritte |
| `Modelli/lecce_caduti.py` | muro lungo con obelisco e una figura seduta davanti | blocchi `pila()`, lastre, palmette, ali, figura **ricalcata sulla foto** |
| `Modelli/casarano_caduti.py` | cippo su gradini tondi, statua alata in cima, rilievo davanti | veste con le pieghe della foto, `penna()`, aquila raddrizzata `A()` |
| `Modelli/soleto_caduti.py` | due pilastri di cemento con un rilievo alto in mezzo, aiuole, recinto | rilievo a più figure, `grezza()`, `pieghe()`, `tinte()`, paletti e catene |
| `Modelli/galatone_caduti.py` | piedistallo quadrato con gruppo di marmo in cima | due figure abbracciate, **pieghe scolpite** nella pelle, ali grandi, roccia, fucile, foglie sdraiate |
| `Modelli/copertino_caduti.py` | pilastro di blocchi incastrati col fante in cima, gruppo di pietra su una base accanto, siepe | `blocco()`, siepe con foglie `ciuffo()`, corpi avvinghiati fusi in **una pelle sola**, bandiera raccolta `drappo()`, fasce alle gambe |
| `Modelli/otranto_eroi.py` | figura vestita con manto, croce e bandiera su piedistallo con fascia di rilievi | veste dai contorni della foto `giro_veste()`, `lembo()`, corona e capelli `capo()`, teschi di bue, greca |
| `Modelli/gallipoli_caduti.py` | obelisco su piedistallo con frontoni, festoni e conchiglie, dentro una fontana a quattro lobi: nessuna figura | un lato solo ripetuto sui quattro con `lati()`, vasca `lobi()`, festone di foglie `festone()`, `conchiglia()`, bugnato grezzo, acqua viva |
| `Modelli/maglie_capece.py` | gruppo di marmo vestito (signora seduta e ragazzo) su piedistallo con acanto, festoni e scudi, cancellata coi ricci | panni veri a pieghe `telo()`, braccia, gambe e colli che si stringono morbidi `arto()`, cuffie e maniche a crespe `uovo()`, sporco sfumato `sfuma()`, vesti a sezioni `sezioni()`, pizzo `pizzo()`, capelli corti `capelli()` |

Il metodo generale (foto, camere, materiali, LOD, errori già fatti) è in `salento-modelli-3d`: leggi `luoghi.md` e
`monumenti-da-foto.md`. Qui c'è solo quello che cambia quando il pezzo forte è una **figura**. Se si contraddicono, vince `salento-modelli-3d`.

| File | Quando |
|---|---|
| `da-fare.md` | subito: quali mancano, dove sono, quali foto esistono, da quale partire. **Aggiornalo** quando ne finisci uno |
| `Modelli/statue.py` | prima di scolpire: `Ricalco` (la figura presa dalla foto), teste, elmetto, foglie, patina, scatole di collisione già pronti |
| `Modelli/strati.py` | statue in una nicchia o altorilievi, viste solo di fronte: contorni e pieghe letti in pixel su un ritaglio raddrizzato, una pelle sola in due secondi. Esempi in `Modelli/galatina_carmine_figure.py` |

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

1. **Scegli** da `da-fare.md`. Guarda se un'altra sessione ci lavora già (`bash Tools/modelli_in_corso.sh`) e segnati in "In lavorazione": regole in `salento-modelli-3d`, "Tenere traccia".
2. **Foto prima di tutto.** Ne servono almeno tre da punti diversi (fronte, tre quarti, vicino alla figura), meglio col retro. Con una o due
   non si misura: dillo all'utente e chiedigliene (basta il telefono: davanti, di lato, dietro, primo piano della figura) invece di tirare a indovinare.
   Commons da cloud risponde spesso 429: una richiesta ogni 10-15 secondi, larghezze standard (500, 960, 1280), e se insiste riprova più tardi.
   Può anche rifiutare del tutto le sessioni cloud: non cercare di aggirarlo, usa le foto che hai già e chiedi le altre all'utente. Nelle richieste mai la sua email: solo
   l'indirizzo pubblico del progetto, e se è d'accordo.
   **Se Commons rifiuta** o ne ha una sola: articoli sul restauro, blog d'arte, associazioni del paese (guarda prima `robots.txt`; sono coi diritti riservati: si guardano e basta).
   **Cartoline vecchie in vendita** (Delcampe): spesso mostrano la piazza da più lati. Se la foto della cartolina è storta, raddrizzala coi quattro angoli prima di segnare i punti;
   la siepe e l'arredo di allora possono essere cambiati: controlla sulla foto aerea.
   Bastano foto da 220-300 pixel, ingrandite 4-5 volte prima di segnare i punti. Focale e modello della macchina nei dati EXIF danno `focale`.
3. **Che tipo è?** Guarda la foto intera e scrivi in una riga i pezzi, dal basso in alto. Non dare per scontato che sia "cippo con soldato": quello di Lecce è un
   obelisco di pietra scura fra due muri, quello di Soleto due lastre alte con un rilievo di terracotta in mezzo.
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
   Se non sai da che parte guarda, lo dicono le **ombre nella foto aerea**: una statua o una palma che sporge solo davanti fa ombra solo da quel lato. Guarda due anni diversi.
3. **`spianata` quasi sempre.** Senza, il rilievo spiana circa 100 m attorno al modello e nei giardini nasce un gradone (a Galatina oltre 1 m). La
   quota è quella naturale del punto, da leggere **prima** di aggiungere il luogo (controprova: la CTR, `Tools/ctr_cache/<paese>.json`):
   `python3 Tools/monumenti.py --quota <paese> <lat> <lon>` la stampa per il punto e per 10 e 40 m attorno.
4. `clearArea` deve comprendere anche siepi e palmette del modello, se no il gioco ci pianta alberi dentro. È in metri **est, nord** dal punto e **non gira con `heading`**:
   la pianta del modello va ruotata prima (a Lecce era rimasta dritta su un monumento a 45°).
5. `python3 Tools/genera_rilievo.py` (fino a due minuti: lancialo in sottofondo). Confronta il file con quello di prima: devono cambiare **poche celle** attorno al
   monumento. Se cambia solo quello, rimetti com'era `Docs/Salento/rilievo_anteprima.png`.
6. **Togli il doppione generico**: col prefab già esistente, `python3 Tools/monumenti.py <estratto.json> <paese>` leva da `towns/<paese>.json` il
   monumento che cade entro `clearRadius` (almeno 4 m). Senza rete o senza estratto: `python3 Tools/monumenti.py --doppioni <paese>`, che toglie solo quello. Come si scarica l'estratto è scritto in cima allo script. Se resta, il punto di OSM è lontano: eccezione in `Tools/sorgenti/monumenti.json`.
7. `python3 Tools/controlla_aerea.py <scratchpad>/aerea --modelli <id>` appena c'è un FBX, anche grezzo.

## Figure

**Leggi le giunture sulla foto, non a occhio.** Trovate le camere, ogni pixel dà il punto vero se sai quanto sporge:

```bash
python3 Tools/fotocamera_foto.py Tools/sorgenti/<id>/misure.json --leggi <foto> 'spalla sx=690,1582,1.00' 'gomito sx=672,1650,0.98' ...
```

Servono: cima, mento, collo, spalle, gomiti, polsi, cintura, anche, ginocchia, caviglie, punte dei piedi, orli della veste, i due capi di ogni
oggetto in mano. La profondità `d` viene da una foto di lato, oppure da `--incrocia` (lo stesso punto segnato su due foto dà anche `d`; "manca" sotto i 5 cm
va bene, sopra i 10 non è lo stesso punto). Senza, si parte dal busto e si corregge confrontando due foto.

**Meglio ancora: ricalca.** Con una foto buona da vicino la figura si scrive direttamente in pixel, e combacia al primo colpo (a Lecce posa e proporzioni erano giuste subito):

```python
r = statue.Ricalco("lecce_caduti", "fg2")               # misure.json già risolto
q += r.linea([(568, 318, 1.95), (590, 360, 1.93)], 0.04, 0.02)   # px, py sulla foto e sporgenza d: bordo, penna, braccio
pelle = r.sopra(corpo)                                  # corpo = quello che rende scolpisci()
q += pelle([(470, 172, 2.26), (508, 195, 2.38)], 0.02)  # pieghe appoggiate sul corpo: con d sbagliata non spariscono dentro
```

Quello che la foto non fa vedere (schiena, fianco lontano) si completa in metri.

**La foto ricalcata torna sempre: la prova è un'altra foto.** Se lì il corpo è spostato, è sbagliata `d`, non la posa. A Casarano i piedi stavano 19 cm più indietro
del petto: è bastata una correzione che cresce verso il basso (`PASSO`), e il ricalco non si è mosso.
**Un rilievo o una lapide presi di fronte** si leggono senza fotocamera: i quattro spigoli della lastra danno la conversione da pixel a metri (`_piano()` in `casarano_caduti.py`).
**Una foto sola può bastare** se è di fronte e il monumento è semplice: la scala e le profondità le dà la pianta aerea (punti a terra con `tol` stretta), e un fianco visto
di scorcio dà lo spessore, perché i suoi giunti stanno più in basso di quelli della fronte. A Soleto è venuto così; il retro resta stimato e va detto.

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
- **Pieghe**: `catena()` che si allarga scendendo (raggio da 0,008 a 0,025), a gruppi irregolari, mai a passo uguale. Leggile una per una su un ingrandimento e posale con un raggio sul corpo,
  larghe e basse (`posata()` in `casarano_caduti.py`): alte e strette sembrano vermi. Pieghe, cintura e orlo girano anche dietro (`attorno()`).
  Una piega lunga con pochi punti taglia dentro il corpo e sparisce a tratti: `statue.curva()` la infittisce e `statue.filo()` ne fa un tubo solo
  (`sopra(corpo, unisci=filo)`). Con centinaia di `"c"` la fusione passa da secondi a minuti.
- **Pieghe nel marmo, meglio ancora**: non si appoggiano, si **scolpiscono**. `Ricalco.scolpisci_pieghe(pelle, [(punti, larga in pixel, alta in metri)])` alza una cresta con un
  solco per lato sulla pelle fitta (`scolpisci` con tris = 10**6), poi `alleggerisci()`. Altezze: vesti 1,5-2,4 cm, giubba e maniche 0,7-1,2, orli 2-2,6 ma stretti, fasce e cuciture
  negative (da -0,3 a -0,9). Anelli a passo uguale attorno a un braccio sembrano salsicciotti: pieghe oblique e disuguali. Esempio: `corpo(..., righe=[...])` in `galatone_caduti.py`.
- **Creta e terracotta**: lisce sembrano plastica. `grezza()` le smuove di pochi millimetri, `tinte()` scurisce gli incavi e ingrigisce la cima (tre materiali scelti
  dopo `patina()`), e il fondo mosso riempie i vuoti fra una figura e l'altra (`soleto_caduti.py`).
- **Aste, canne, lance**: `kit.tube` diritto, fuori dalla fusione: il voxel le farebbe storte.
- **Elmi, scudi, ruote, bracieri**: gusci chiusi (`statue.elmetto`, `lathe`), non fusi. Un elmo vuoto ha un profilo solo che fa dentro, orlo e fuori, più un fondo
  scuro (`guscio()` in `lecce_caduti.py`); una coppa aperta in gioco è trasparente da un lato.
- **Ali**: prima la massa piena (righe orizzontali fitte dal bordo alla scapola), poi l'arco in alto, poi le penne che escono solo in basso. Arco e penne da soli sembrano un ragno.
  Per ali grandi le penne sono lame sovrapposte come tegole (`penna()`), non capsule: larghe quanto il loro posto, così non restano buchi.
- **Foglie, alloro, palme**: `statue.foglia()`, fuori dalla fusione. L'alloro sta sdraiato sui capelli: foglie dritte in su fanno la Statua della Libertà.
- **Rilievi**: si leggono in pixel da una foto e si convertono con una funzione sola (`Q()` in `quadriga()`); sporgenza 2-6 cm, fondo più scuro.
- **Il piede tocca davvero**: scatto basso di lato. Una statua sospesa di 2 cm si vede per l'ombra.

**Bronzo**: tinta quasi nera e verde spento, chiazze chiare larghe e sfumate più qualche colatura corta, dipinte nella texture, niente lucido. Al sole il verde raddoppia: nella tinta
di base rosso e verde quasi pari (a Lecce 0,30 0,30 0,25). Colature strette e lunghe sembrano righe di vernice. `statue.patina(ob, materiale)`
dopo `kit.build()`: una proiezione sola, se no la patina si spezza a ogni triangolo. Il verde colato sulla pietra sta **solo sotto** il bronzo.
**Ogni materiale vuole una texture**, anche una tinta unita (`dipingi(nome, 32, ...)`): senza, `kit` prende il colore come lineare e viene molto più chiaro.
**Pietra e terracotta**: 4-6 tinte vicine come nelle chiese; le figure entro il 3-5% dal fusto, tranne se nella foto sono un altro materiale.

Scatto dopo ogni figura (circa 20 secondi), dallo stesso lato della foto:

```bash
blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- --scatto <uscita.png> <x,z,d camera> <x,z,d guardato> [lente] [larg,alt] [sole] [bozza]
```

Con `bozza` in fondo è quattro volte più svelto: usalo sempre mentre lavori, e lancia due o tre scatti insieme. In un ciclo `while read` metti `</dev/null` a Blender, se no si mangia le righe.

## Monumenti larghi, e lati che nessuna foto mostra

- **La pianta viene dalla foto aerea**: gira il ritaglio finché il monumento è dritto, mettici sopra una griglia in metri e leggi gradino, avancorpi e muro. Le foto da terra danno
  le altezze e quello che sta sulla fronte.
- **La profondità di un fusto** si vede nella foto di tre quarti: quanto fianco si vede rispetto alla fronte. A Lecce l'obelisco, creduto quadrato, è profondo poco più di metà.
- **Il retro senza foto** si fa come il davanti ma liscio, con le misure dell'aerea, e si scrive "stimato". Se all'utente interessa, gli si chiede una foto.

## Monumenti a pianta quadrata, e fontane

- **Quattro lati uguali aiutano le misure**: uno spigolo sta a metà larghezza anche in profondità (`d` = `x`), quindi una foto sola di tre quarti dà già le sporgenze. Le camere si risolvono
  insieme, con le stesse misure per tutte le foto.
- **Frontoni e cornici sembrano sempre più sporgenti**: la misura giusta è nella sagoma dei lati **accanto**, che si vedono di profilo contro il cielo (a Gallipoli da 1,72 a 1,53 m).
- **Un dettaglio visto su un lato solo** (la data su una lastra) non si copia sui lati che nessuna foto mostra.
- **Acqua**: la mette il gioco dal campo `fontana` del luogo in `world.json` (`World/Fontana.cs`, misure nelle coordinate del modello). Vasca tonda: basta `raggio`. Di altra forma: anche
  `specchio`, il contorno "x,d;x,d;..." preso dallo script e portato 1-2 cm dentro il muro; dal centro si devono vedere tutti i punti (lo controlla il validatore). Acqua che cade da una
  bocca: `alto` quasi zero e `largo` piccolo, col getto appena oltre il labbro.
- **Collisioni di una vasca curva**: non i giri fitti del modello, ma la stessa pianta con pochi punti (`urto()`): da 1.424 a 526 triangoli.

## Errori già fatti

| Si vede | Causa | Rimedio |
|---|---|---|
| Da lontano la statua perde testa, mani o gambe | LOD1 butta i pezzi piccoli | `ob["lod1_min"] = 0.14`; guarda LOD1 dall'FBX, non solo LOD0 |
| Da lontano spariscono scritte e foglie | pezzi più piccoli di `lod1_min` | `lod1_min` 0.025 e i materiali in `lod1_fermi` |
| Collisioni con 10.000 triangoli | rocce, ciotole e statue nella mesh `Collider` | `sol(False)` mentre le fai e al loro posto `statue.ingombro()`: a Galatina da 11.810 a 302 |
| Busto generico come un birillo | un cilindro con una palla | petto, collo, testa, naso: quattro pezzi bastano (`Natura.cs`) |
| Monumento doppio, o nel punto sbagliato | targhe e busti presi per monumenti ai caduti, o il generico rimasto sotto | `Tools/monumenti.py`; mai spostare a mano gli oggetti in `towns/*.json` |
| Il giardino attorno diventa un piano | manca `spianata` | vedi "Posto sulla mappa" |
| Statua giusta in una foto e spostata in un'altra | profondità sbagliata | incrocia due foto, poi trasla solo il pezzo (`assesta()` in `fante()`) |
| Le misure non tornano per una foto sola | lastre o colonnine uguali contate male: il punto è segnato su quella accanto | numera gli elementi da un capo sulla foto prima di segnarli |
| La statua sta dietro o davanti al suo posto | `d` stimata dal busto | `--incrocia` su due foto, prima di scolpire |
| Di fronte è giusta, di lato l'ala è staccata dal corpo | l'attacco era nascosto nella foto e l'ala partiva dal bordo della schiena | osso e penne nascono **dentro** la schiena, più un ventaglio fitto di `catena()` per la scapola (`angelo()` in `galatone_caduti.py`); guarda sempre l'attacco di lato e da dietro |
| Da lontano i blocchi di pietra sembrano gonfi | il LOD1 mangia gli spigoli smussati | tutte le pietre in `ob["lod1_fermi"]`: si dimezzano solo statue e foglie |
| Dove due corpi si toccano il bordo è a denti di sega | pelli separate che si attraversano | corpi avvinghiati dello stesso materiale: una lista di pezzi sola e un `scolpisci()` solo |
| Bozzo dietro la nuca, o capelli che spariscono nel cranio | il viso `folla_donna_03` ha la coda di cavallo e il cranio largo | togli i vertici dietro la nuca e abbassa il cranio **prima** di `gira`; i capelli come superficie a solchi, non ciocche sottili fuse (`capo()` in `otranto_eroi.py`) |
| Da lontano croce, corona e asta si sfaldano | sono pezzi sottili dentro il materiale della statua | un materiale gemello solo per loro in `lod1_fermi` (`otr_bronzo_intero`) |
| Macchie scure a denti di sega dove due pezzi si toccano | due o tre tinte scelte triangolo per triangolo (`tinte()`) | una tinta sola: `sfuma()` in `maglie_capece.py` calcola quanto ogni vertice è incassato e lo mette nella u di una texture sfumata; tiene anche nel LOD1 |
| Collo a tubo infilato nelle spalle, testa posata sopra | collo, spalle e nuca sono pezzi separati | nella stessa pelle del busto: un `arto()` dalla nuca al petto e due dal collo alle spalle (`ragazzo()` in `maglie_capece.py`); il bordo tagliato del viso rientra verso il collo invece di finire a denti (`viso()`) |
| Righe orizzontali chiare e scure sul marmo | macchie dipinte in una texture dove la u dice lo sporco: si stirano | texture senza macchie, le chiazze le mette `sfuma()` punto per punto |
| Panni che sembrano dita o artigli | fatti di rotoli `filo()` accostati | `telo()`: una griglia di pochi punti con `onde()` per le pieghe |
| Bordi seghettati lungo le pieghe scolpite | cresta alta e stretta sulla pelle fitta | `liscia_()` prima di `alleggerisci()`, e pieghe più larghe che alte |
| Una lastra curva (schienale) è scura e in gioco sparisce da un lato | guscio aperto: Blender gira le facce in dentro | chiudilo anche sopra e sotto; controlla che il volume venga positivo |
| Testa che guarda dalla parte sbagliata | segno di `giro` | `giro` > 0 = verso la destra di chi osserva |

## Controlli e consegna

1. `blender_landmark.py -- esporta`, poi `scrivi_prefab.py`. Guarda l'FBX con le facce posteriori nascoste, LOD0 e LOD1, davanti e dietro.
2. `anteprima_modello.py -- --foto` su **tutte** le foto; `--confronto` con `galatina_caduti` e un vicino (in cloud prima `git lfs pull` del suo `.blend`).
3. Triangoli: Galatina ne ha 65.264 (LOD1 25.000, collisioni 302), Lecce 57.352 (LOD1 25.000, collisioni 904), Casarano 50.548 (LOD1 25.000, collisioni 1.536), Soleto 40.954 (LOD1 21.957, collisioni 1.128), Galatone 59.107 (LOD1 24.999, collisioni 448), Copertino 74.157 (LOD1 25.000, collisioni 620), Gallipoli 65.135 (LOD1 25.000, collisioni 526), Maglie 86.219 (LOD1 25.000, collisioni 132). Non c'è un tetto, ma per una statua sola su piedistallo di solito ne bastano 20-30.000.
4. `Tools/sorgenti/<id>/LEGGIMI.md`: fonti con licenze, misure col margine, che cosa è stimato. Poi `MODELLI_ELENCO.md`, `COSA_CE.md`, `da-fare.md` qui accanto.
5. `python3 Tools/validate_salento.py` e gli altri controlli di `CLAUDE.md`.
6. All'utente **un'immagine sola**: foto e modello dallo stesso punto, intero, primo piano di ogni figura, retro. E in parole semplici: che cosa è stimato, che cosa
   guardare in gioco (appoggia a terra? alberi dentro? si vede bene da lontano?), e se non è stato provato in Unity.
