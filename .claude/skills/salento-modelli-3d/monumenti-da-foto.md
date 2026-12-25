# Chiese, guglie, palazzi e fontane veri: dalle foto al modello

Leggilo quando fai o **rifai** un monumento vero. È il metodo con cui è uscita San Domenico a Nardò, approvata dall'utente
("molto bella questa", dicembre 2026): è lei il livello da raggiungere. Le regole generali restano in `luoghi.md`.

Esempi completi da guardare: `Modelli/galatina_chiesa_madre.py` (una chiesa, un file solo, il più comodo da cui partire),
`Modelli/galatina_cappella.py` (un palazzo con interni in cui si entra) e
`nardo_san_domenico()` in `Modelli/citta_salento.py`; misure e fonti in `Tools/sorgenti/<id>/`.

## Attrezzi

| Attrezzo | A cosa serve |
|---|---|
| `Tools/fotocamera_foto.py` | dai punti segnati su più foto ricava le fotocamere e le misure vere, col margine |
| `Tools/fotocamera_foto.py misure.json --leggi <foto> px,py,d` | a camere trovate, x e z veri di un pixel (giunture di una statua, pieghe, oggetti) |
| `Tools/anteprima_modello.py -- --foto` | foto, modello dallo stesso punto e sovrapposizione, in un'immagine sola |
| `Tools/anteprima_modello.py -- --scatto` | uno scatto solo dal punto che vuoi, per i primi piani |
| `Modelli/statue.py` | teste, elmetto, patina del bronzo, scatole di collisione: vedi la skill `salento-monumenti-statue` |
| `Modelli/roccia.py` | coste, grotte, faraglioni e ruderi come volume pieno scavato: `superficie()`, `alleggerisci()`, `taglia_su()` (esempi: `roca_poesia.py`, `roca_torre.py`; `due_sorelle.py` lo scolpisce dalle sagome delle foto) |
| `Modelli/scultura.py` | figure scolpite pronte: `figure()` (telamoni, erme, angeli, cherubini, stemmi, capitelli) e `santi()` (Immacolata, Pietro, Giuseppe, orante, soldato, martiri, putto seduto, testina alata, stemma con corona, grappolo, pigna, capitello di lesena) e `bestiario()` (telamoni e bestie da balconata, capitelli con figure e aquile, sirene, leoni, vasi, draghi, rilievi da rosone); `scolpisci()` per farne altre, `leggera()` per le copie da ripetere tante volte, `tornito()` e `muro_tondo()` (rosoni e oculi incassati), `colonna()`, `cornicione()`, `girali()` (fregio), `righe()` (scanalature), `pietre_texture()`, `vesti()`, `arco_muro()`, `cordone()` (colonnine e archi tortili), `punte()` (file di punte di diamante), `collisioni_inizio()/_fine()`, `togli_nascoste()`, `lontano()` (pezzi solo per il `_LOD1`) |
| `Tools/controlla_aerea.py --modelli <id>` | pianta e posizione sull'ortofoto |
| `Tools/scrivi_prefab.py` | prefab e `.meta` quando Unity non c'è |

## 1. Foto e pianta

1. Pianta da OSM e ortofoto. **Controlla la larghezza OSM della facciata sull'ortofoto**: a San Domenico era 13,7 m contro 17,2 m, con l'asse spostato di 2,3 m.
2. Dalla categoria di Commons servono: una foto di fronte, una da lontano, una di lato, più fianco, retro, campanile e primi piani delle sculture. Se non bastano dillo subito.
3. **Controlla che cos'è davvero**: la Cappella di San Paolo era stata fatta come chiesetta isolata, invece è una stanza dentro un palazzo. Leggi una guida e cerca l'ingresso sulla foto aerea prima di disegnare. Se sta dentro un isolato, il suo rettangolo va tolto da `towns/<paese>.json`, ruotato con la strada (come in `Tools/sorgenti/galatina_cappella/LEGGIMI.md`).
4. Le foto stanno nello scratchpad. Nel repo vanno solo le misure e l'elenco con autori e licenze (`LEGGIMI.md`).

## 2. Misure (mai a occhio, mai direttamente su una foto dal basso)

1. Segna su ogni foto 15-20 punti riconoscibili: spigoli del basamento, tondi, capitelli, davanzali, cornici, punta del cornicione. A coppie simmetriche quando si può; se lo scarto resta sui 4-5 pixel il palazzo non è simmetrico: dai due nomi ai punti di destra e di sinistra. Ingrandisci i ritagli per leggere i pixel.
2. Scrivi `Tools/sorgenti/<id>/misure.json` (formato in cima a `fotocamera_foto.py`) e lancia `python3 Tools/fotocamera_foto.py`. Dura da pochi secondi a un minuto: rifallo finché lo scarto è sotto i 5-6 pixel e nessun punto è fuori da solo. Con due foto sole, o tutte dallo stesso lato, le altezze possono venire sbagliate anche con lo scarto basso: guarda la quota della camera stampata e fissala con `"occhio"` (e `"intera"` per le foto non ritagliate), poi controlla i tetti con le `gronde` di `Tools/ctr_cache/<paese>.json`, che danno anche le altezze del retro.
3. **Sporgenze** (cornicioni, portali, balconi): valgono solo con tre foto. Con una sola "più alto" e "più sporgente" si confondono.
4. **Foto ritagliata da un lato** (la chiesa sta tutta a sinistra o a destra, o il fianco si vede quando la fotocamera trovata dice che non si potrebbe): metti `"ritagliata": true` alla foto.
5. **Foto già "raddrizzata"** (linee verticali perfette, presa dal basso): spesso è anche schiacciata in altezza, e la fotocamera viene lontanissima (170 m). Allungala finché un rosone o un oculo misura tondo (a Santa Croce: altezza divisa per 0,90) e usa le colonne a piombo come vincolo (`tol` di pochi centimetri su x).
6. Se le porte stanno sopra una gradinata tieni z = 0 sulla soglia, metti `"terra": <altezza>` in `modello` e alza tutto nella ricetta: il `.blend` deve comunque poggiare a 0.
7. **Torre o guglia uguale su tutti i lati**: ogni foto vale per tutte le facce, da qualunque parte sia presa. Segna i due spigoli di ogni cornice e ricava fotocamere, mezza larghezza e quota di ogni livello tutte insieme (a Soleto cinque foto, scarto 2 pixel). Le quote del modello vecchio non sono un punto di partenza: a Soleto il carparo era alto 4 m di troppo. Controprova: l'altezza totale di OSM.
8. **Foto tutte di scorcio**: larghezza e altezza si confondono (alla Torre dell'Orologio il colmo ballava di 2 m con lo stesso scarto in pixel). Aggiungi in `"cerchi"` 8-12 punti sul bordo di un cerchio vero: quadrante, rosone, arco a tutto sesto. Prova anche a cambiare le stime di partenza: quanto si muovono le quote è il margine da scrivere.
9. **Colonna, obelisco, statua su piedistallo**: per ogni livello una sola incognita di larghezza (raggio o mezzo lato) e una di quota, uguali in tutte le foto; di un tondo si segnano i due bordi e il punto più alto della curva. Scala dal diametro del fusto, controprova con l'altezza pubblicata del solo fusto: le altezze "totali" delle guide spesso sono sbagliate (Sant'Oronzo: 29 m scritti, 25,5 misurati).
10. **Uno spigolo sul bordo della foto è quasi sempre tagliato**: non segnarlo. A Sant'Oronzo un angolo finto spostava il fusto di 20 pixel mentre lo scarto sembrava ottimo: guarda la sovrapposizione anche dove non hai segnato punti.
11. Prima di fidarti di una vecchia descrizione ingrandisci: il "leone" della torre era un trofeo d'armi, su un pilastro che nel modello mancava.
12. La scala viene da una misura certa: ortofoto, porta, persona, auto. Scrivi il margine (di solito ±5%).
13. **La sovrapposizione che combacia non basta a dire che le quote sono giuste.** A Sant'Agata la facciata veniva alta il 12% di troppo e le foto sembravano a posto lo stesso. Controlla con ciò che sai già: la gronda di un fianco lungo deve venire orizzontale, la sua lunghezza deve essere quella di OSM, il colmo quello del DBT, la focale una misura normale (24-35 mm). Vincola la gronda e prova più altezze: vale quella con lo scarto più basso.
14. Se le quote risultano sbagliate a ricetta già scritta, non riscrivere i numeri: una tabella "letta → vera" davanti a `kit.P` (classe `Quota` in `gallipoli_cattedrale.py`), che sposta senza schiacciare ciò che è tondo o scolpito.
15. **Foto ritoccate o fatte con l'IA** girano anche sui siti turistici: se le aperture non coincidono fra due foto, scartala.
16. **Ortofoto anche alla fine**, e guarda i tetti: le foto dal basso non li mostrano. A Sant'Agata ha scoperto le falde di coppi sulla navata e un pezzo di tetto mancante (nel contorno blu un buco vuol dire "qui non c'è niente").
17. **Il monumento è dentro il paese del gioco?** Prima di tutto controlla che il punto cada nel `radius` del paese e che attorno ci siano le case: a Galatone il santuario e quasi tutto il centro storico erano fuori. Si allarga con `lobi` in `world.json` e poi si reimporta il paese (skill `salento-mondo`).
18. **Il contorno di OSM può comprendere il sagrato.** A Galatone la facciata vera sta 4,7 m più indietro e l'asse è girato di 6°. Confronta le ortofoto di due anni (cambiano ombre e inclinazione) e metti in `misure.json` anche spigoli lontani dalla facciata (transetto, gronda, cupola) con la profondità presa dalla pianta: senza, focale e distanza si confondono e il fianco viene corto.
19. **Cupola ottagonale**: prima decidi quale faccia porta la finestra, poi dai il nome agli spigoli. Uno spigolo scambiato sposta tutto di 3 m.
20. **Dopo la prima sovrapposizione affianca ritagli stretti** (capitello, transenna, voluta, piedistallo), foto a sinistra e modello a destra: da lontano tutto sembrava giusto, da vicino i capitelli avevano una forma sbagliata e i fregi un colore diverso dal muro.
21. **Guarda anche l'FBX esportato con le facce posteriori nascoste** (`use_backface_culling`), dall'alto e da dietro: in Blender un tetto con le facce girate sembra a posto, in Unity è un buco. `kit.build()` ricalcola il verso delle facce, quindi correggere l'ordine dei punti non serve: fai le falde come un solido chiuso.
22. **Transenne e grate**: lastra scura intera dietro, pietra traforata davanti a riquadri sotto 0,85 m. Da lontano (`_LOD1`) i riquadri spariscono e resta la finestra scura, non un pannello di pietra.
23. Paracarri, fioriere e gradini: prima di farli controlla dove passa la strada del gioco (`towns/<paese>.json`), spesso è a filo della facciata.
24. **Facciate ondulate**: una sola linea di pianta (x, d) letta sulle foto, e zoccolo, muro, architrave e cornici fatti scorrere su quella (`corsa` in
    `Modelli/maglie_duomo.py`). Le cornici che sporgono molto seguono una pianta semplificata, senza i rientri fra le lesene.
25. **Ogni camera calcolata va controllata prima di leggerci sopra**: lente plausibile (focale/larghezza da 0,6 in su, più lunga per i dettagli) e altezza
    dell'occhio credibile. Una camera impossibile può avere uno scarto piccolo e dare quote sbagliate di mezzo metro.
26. **Torri uguali sui quattro lati**: la foto della sola torre va bene da quattro posizioni. Scegli quella in cui i corpi vicini non la coprono, e
    controllala con una riga del muro accanto: deve uscire alla stessa quota in più punti.
27. **L'ortofoto pende**: prima di fidarti di asse e larghezza, correggi con un punto alto di cui conosci la posizione.
28. **Guarda anche `_LOD1` esportato**: i pezzi piccoli spariscono. Una cupola di tessere separate svanisce: guscio intero sotto, tessere sopra, e il
    guscio escluso da `togli_nascoste` con `tieni`.
29. **`robots.txt` si guarda prima di scaricare**, sito per sito: se esclude tutti o i programmi di Anthropic (ClaudeBot, anthropic-ai), quel sito
    non si usa. La Fototeca Hertziana (`biblhertz.it`) ci esclude: le sue foto non si usano più, neanche solo per misurare.
30. **Larghezza vera di una facciata quando OSM sbaglia**: si legge dalle ombre a terra nell'ortofoto, non dai tetti, che pendono.
31. **Due ortofoto di anni diversi pendono in modo diverso**: un punto alto che si sposta fra le due dà insieme la posizione vera e l'altezza.
    Al Rosario di Lecce il campanile mozzo è venuto 32,5 m da entrambe.
32. **Statue e vasi staccati dal muro**: la posizione si trova incrociando due foto (`scultura`: `incrocio`, `scosta`, `corsa` per le piante mosse).
    Una cornice sporge quasi sempre uguale in avanti e di lato: usalo come vincolo quando le foto dal basso non bastano.
33. **Le case della mappa attorno al modello**: controlla che nessuna sagoma vicina finisca dentro i volumi nuovi, e chiudi con corpi bassi i vuoti
    che restano dove il gioco toglie la chiesa di OSM. Si fa con `clearArea` (vedi `salento-mondo`).
34. **Facciate curve** (San Matteo a Lecce): la pianta si legge dalle cornici. Una cornice sta tutta alla stessa quota: segna una decina di punti sul suo
    bordo, taglia i raggi della camera col piano orizzontale a quella quota ed esce la curva vera. Fallo da due foto: se le curve non coincidono, la quota è sbagliata.
35. **Costruire sulla curva**: in `scultura` c'è `Filo(pl)` (una linea in pianta: `volto(t)` mette il piano di lavoro in un suo punto, `ogni(passo, fai)` ripete
    dentelli e ovoli), `muro_curvo`, `corsa`, `onda` (cornice che sale e scende), `sagoma` (cornice lungo un arco del prospetto), `squame`, `punte_curve`,
    `fusto_strigilato`, `mazzo`. Le mezze facciate si fanno una volta e si specchiano con `s = ±1`; le cornici dei tratti curvi vanno allungate sotto quelle dei risalti.
36. **La scala non si appende mai a una misura sola.** Le foto danno le proporzioni, non la grandezza: San Matteo era tutta un quinto più piccola del vero
    perché l'unico metro era la larghezza di OSM, coperta dalle case ai lati. Servono almeno due metri indipendenti che vadano d'accordo:
    - `Tools/ctr_cache/<paese>.json` (Carta Tecnica Regionale): `gronde` e `piedi` sono quote; gronda meno piede = altezza vera di ogni corpo;
      `corpi` e `divisori` danno pianta e muri interni. Guardala **prima** di stimare navata, presbiterio e retro;
    - l'ombra dei pinnacoli su un tetto piano nell'ortofoto: due punti alla stessa altezza tengono la loro distanza vera;
    - l'altezza degli occhi di chi ha scattato (circa 1,6 m sopra la strada), come controllo grossolano.
    Se la facciata è già scritta, si ingrandisce alla fine (`VERO` e `ingrandisci()` in `lecce_san_matteo.py`); il corpo si scrive in metri veri.
37. **Prima di scrivere "stimato", cerca il sito della parrocchia e il tour virtuale.** Le parrocchie pubblicano il testo delle epigrafi, il numero delle
    finestre, le campane. Un panorama a 360° è una foto a lente nota (una faccia del cubo = 90°): bastano 6-7 punti del modello per ritrovare da dove è
    stato scattato, e poi si rende il modello dallo stesso punto. È la vista del giocatore: fa vedere errori che le foto da lontano nascondono.
    Il `robots.txt` si controlla prima; le immagini restano fuori dal repo.
38. **Tutte le annate delle ortofoto**, non due: campanile, archi rampanti e finestre si vedono solo in quelle in cui il tetto pende dalla parte giusta.

**In riva al mare** l'orizzonte è un regalo: dice inclinazione e rollio della camera senza segnare altri punti. **Fari e torri tonde**: i bordi
sinistro e destro si segnano come tangenti a cerchi veri. Esempio: `Tools/sorgenti/punta_palascia/`.
39. **Edificio a base quadrata, visto sempre di spigolo** (Sedile a Lecce): gli elementi uguali fanno da righello. I quattro pilastri identici, presi in foto da
    parti diverse, bastano a risolvere insieme camere, lati e quote. Se una camera viene sottoterra o a 8 m d'altezza, la soluzione è sbagliata anche con scarto
    piccolo: lega l'altezza degli occhi a 1,2-2 m e lascia libero il centro dell'immagine (le foto dei siti sono quasi sempre ritagliate).
40. **La sagoma di OSM può comprendere la cornice**: quella del Sedile è più larga dei muri dell'11-13%. Il metro migliore è un vicino semplice e attaccato (la chiesetta: altezza dalla
    CTR, larghezza da OSM) che compare nella stessa foto.
41. **Archi acuti: leggi 6-7 punti, non due archi di cerchio.** Quelli del Sedile sono quasi dritti verso la punta; col compasso venivano panciuti (`acuto()` in `lecce_sedile.py`).
42. **Sala in cui si entra**: la volta va fatta come solido chiuso (sopra un piano nascosto), altrimenti le facce guardano in su e in Unity il soffitto sparisce; `togli_nascoste(ob, tieni=...)`
    per l'interno; poi una passeggiata sulla mesh `Collider` (raggi in giù ogni 15 cm: gradini sotto 0,2 m, nessun ostacolo a 0,9 m) prova che si passa. I vetri non si disegnano: costole, giunti e attacchi, più le scatole di collisione.
43. **Da lontano, prima i muri ma non troppo**: se i materiali in `lod1_fermi` mangiano quasi tutti i 25.000 triangoli, le sculture diventano schegge. Conta i triangoli di `_LOD1` materiale per materiale:
    fermi solo muri, archi, colonne lisce e cornici grandi; modanature piccole e filetti si alleggeriscono con le sculture.
44. **Pannelli di rilievo fotografati sul posto**: chi racconta un castello spesso fotografa la pianta e le sezioni appese all'ingresso. Raddrizzale sull'ortofoto e controlla la scala
    verticale con una quota nota: quelle di Carlo V erano schiacciate in altezza. Le gallerie turistiche mischiano monumenti diversi: ogni foto va riconosciuta prima di usarla.
45. **Ortofoto inclinata**: i tetti pendono da una parte (a Lecce nel 2023 mezzo metro a est per metro di altezza). Prima di leggere la posizione di camini e torri togli quello scarto.
46. **Castello o chiostro**: l'origine può stare nel cortile, dove OSM non ha niente. Servono `clearArea` sul giro esterno e, per scavi e fossati sotto terra, `scavo` in `world.json`
    (il terreno lì non si posa fino a 3 m oltre il bordo: il pavimento del modello deve coprirlo).
47. **Muri con tante aperture**: `solido()` in `lecce_castello.py` fa una lastra con quanti fori e nicchie servono, e la sua collisione semplice. Due facce sullo stesso piano (lastrico e testa del muro)
    lampeggiano: tienine una 3 cm più bassa.
48. **Cortili e fossati**: `togli_nascoste(..., occhi=[(x, y, z)...])` coi punti in cui può stare il giocatore. Senza, sparisce il sotto delle cornici: ha davanti il pavimento, non il cielo.
49. **Finestre da lontano**: le mostre alleggerite si accartocciano e coprono i vetri. Mettile in un materiale loro, scrivi quel materiale (e i telai) in `ob["lod1_via"]` e dai al loro posto una fascia piatta con
    `scultura.lontano()` + `lontano_fine()`: va solo nel `_LOD1`. I vetri vanno in `lod1_fermi`.
50. **Prova a piedi di tutto il giro**, con un percorso per ogni strada possibile. Qui ha trovato una fessura in cima alla rampa, una scatola invisibile davanti a una porta e un parapetto di troppo: nelle immagini non si vedevano.
51. **Pianta curva (anfiteatro, teatro, abside)**: scrivi tutto in coordinate lungo la curva, come `Q(s, r)` e `piano(s, r)` di `lecce_anfiteatro.py`: foto, rilievo e ricetta parlano la stessa lingua.
52. **Altezza dei gradini uguali**: segna lo stesso spigolo in due foto e incrocia i raggi. Una foto sola dà quota e distanza mescolate. Una camera che si appoggia a una parte sola della foto può sbagliare di 8 m:
    sovrapponi sempre la griglia del modello **anche al primo piano**.
53. **Modello scavato sotto terra**: `togli_nascoste(..., suolo=-9)`, se no sotto zero sparisce tutto. Un bordo di pavimento largo 3,5 m attorno allo `scavo` copre lo scalino del terreno.
54. **Rovine**: scatole perfette sembrano mattoncini. `masso()` di `lecce_anfiteatro.py` sposta gli spigoli e smussa la cima; il giro annerito solo dove la pietra è davvero in cima, non sotto gli archi.
55. **Guarda sempre anche con le facce singole** (come in Unity): qui mancava tutto un muro, e nei render normali non si vedeva.
56. **Scavo: cerca i buchi nel pavimento dall'alto.** La prova a piedi segue solo i percorsi che scegli tu. Manda un raggio in giù ogni 15-20 cm su tutta la sagoma dello `scavo`, sulle collisioni e sul modello: dove non
    trova niente si cade sotto la mappa (qui: i passaggi fra le gradinate e una fessura contro il muro a est). Guarda anche se il centro del paese cade nello scavo: è lì che si riparte dopo arresto e ospedale.
57. **Pezzi uguali ripetuti** (quattro torri, colonne gemelle): scrivi un pezzo solo in coordinate sue e giralo; anche il calcolo delle camere usa una sola pianta. Cinque foto di lati diversi si aiutano a vicenda.
    Controprova della scala: l'occhio del fotografo deve venire fra 1,5 e 2 m da terra.
58. **Cartoline d'epoca**: fanno vedere il lato che oggi nessuno fotografa e i pezzi nascosti dalle piante. Prima di usarle guarda sull'ortofoto che cosa c'è ancora.
59. **Muri aperti e rovine: conta le facce viste da dietro.** Da punti a terra e sul modello lancia raggi: se il primo colpo è il retro di una faccia, in Unity lì c'è un buco. Tre cause trovate: `kit.build` ricalcola il verso dei
    materiali fuori da `FLAT_SHEETS` (lastre aperte: usa un materiale gemello che sta nella lista), `togli_nascoste` rovescia quello che si vede solo da dietro (`gira=False`), le fessure fra paramento e nucleo (fai proseguire
    il nucleo un metro dietro i conci).
60. **Un secondo strato girato all'indietro va scostato di 1 cm**: se coincide, nel LOD1 i due si saldano e spariscono. Guarda sempre anche il LOD1; una rete irregolare di pietre va in `lod1_fermi`.
61. **Pietrame**: `pietrame()` di `santamaria_quattro_colonne.py` fa pietre irregolari con la malta (i conci sembrano mattoni). Macchie dei muri leggere (0,15 o meno), se no sembra una mimetica.
62. **In riva al mare fai scendere muri e gradini almeno 1 m sotto zero**: il terreno del gioco cala fra una cella e l'altra, e una scala finisce sospesa.
63. **Edifici a pianta regolare (tempietti, cupole, torri a più lati)**: un solo calcolo per tutte le foto, con la pianta che si ripete ogni 45°. Scala e verso dall'ortofoto (qui i gradoni), poi controlla che ogni fotocamera cada in un posto
    dove si può stare in piedi. Se l'altezza della macchina esce assurda, aggiungi l'orizzonte (teste delle persone e tetti delle auto lontane). Un solo punto con l'errore grande di solito è un pezzo storto davvero: toglilo dal calcolo e fallo storto.
64. **Una texture condivisa porta con sé anche il colore**: `img[NUOVO] = img[VECCHIO]` dà ai due lo stesso colore e `kit.COLORS` di NUOVO non conta. Se serve una tinta diversa, il materiale va messo in `pietre_texture`.
65. **Rilievi che stanno sempre in ombra** (volte, sotto gli archi): la geometria da sola non si legge. Fondo un po' più scuro dei rilievi, senza esagerare.
66. **`kit.inscription` con lettere piccole**: con `res=1` le O e le C si chiudono. Usa `res=3`.
67. **Gradoni più alti di 30 cm**: il personaggio non li sale. Collisione a piano inclinato sotto i 45°, e una prova a piedi sull'FBX fino in cima.
68. **Isole e aiuole non hanno per forza lo stesso centro del monumento**: misurale a parte sull'ortofoto; varchi e passerelle si calcolano da tutti e due i centri.
69. **Sovrapponi i contorni, non solo le immagini affiancate**: bordi della foto in rosso e del modello in blu sullo stesso foglio. A Sant'Irene affiancate parevano uguali, sovrapposte l'arco del portale era piccolo e i bracci del frontone alti 25 cm di troppo.
70. **Se un gruppo di pezzi simmetrici risulta tutto spostato di lato, è sbagliata la profondità, non la larghezza**: con la camera di fianco lo scarto è (scarto in profondità) × (distanza laterale / distanza frontale). Due foto da punti diversi che danno lo stesso valore lo confermano.
71. **Foglie dei capitelli fatte a mano, non col volume a cubetti** (`foglia_acanto()` in `lecce_santirene.py`): lobi, costola e cima rovesciata, circa 70 triangoli. Lo spessore deve girare con la foglia, se no la punta si interseca e Unity la vede bucata. Campana dietro di un tono più scuro, così le foglie si leggono anche in ombra.
72. **Festoni**: un cordone coperto di rombi a scaglia sfalsati, che scendono verso il mezzo (`festone()`), non un tubo con le palline.
73. **Dentelli e solchi in ombra**: una striscia più scura dietro ai dentelli e nei solchi degli archi; senza, in ombra spariscono.
74. **Nasi delle statue piccole**: quello di `viso()` sotto i 12 cm di testa pare un becco; sostituisci quel pezzo con uno più corto.
75. **Raddrizza le foto col metro sopra**: trovate le fotocamere, ritaglia ogni zona come prospetto piatto con una griglia ogni 50 cm e leggi lì le misure dei dettagli, non sulla foto storta.
76. **Quanto è incassato un rosone** (o una finestra) lo dice lo spostamento fra il suo bordo e il traforo nelle foto prese da punti diversi.
77. **Archetti in fila**: una striscia sola col profilo ripetuto (`striscia()`), non un pezzo per arco: meno facce e nessuna fessura.
78. **Quello che sta a terra davanti alla facciata** (aiuole, scale, muretti) si controlla su tutte le annate dell'ortofoto: in ognuna la chiesa pende da un lato diverso e ne copre una parte. Guarda anche `muri` in `towns/<paese>.json`: spesso è il rilievo vero di quei muretti (e va coperto dalla `clearArea`, se no restano doppi).
79. **Vicoli accanto al modello**: misura lo spazio fra aiuole o gradini e le case della mappa; sotto 1 m il vicolo è chiuso. La prova a piedi sul solo modello non se ne accorge.
80. **Edificio visto da ogni lato**: risolvi insieme foto di facce diverse nello stesso sistema (origine al centro, spigoli e gronde in comune). Gli archi valgono come curve (centro, imposta, raggio), non come punti; dai un valore atteso alla focale e trova prima ogni camera da sola.
81. **Il lato vero si misura sull'ortofoto prima di modellare**: a occhio San Pietro sembrava 12 m, è 9,6. Se ortofoto, OSM e pianta dicono lo stesso numero, quella è la scala.
82. **Rappezzi**: conci, intonaci e pietrame sono lastrine di 1 cm coi bordi a dente (`rappezzo` in `otranto_san_pietro.py`), messe leggendo le foto raddrizzate. L'intonaco vuole denti bassi e irregolari (corsi da 15 cm), se no sembra un foglio incollato; una macchia non deve mai uscire dalla pendenza del frontone.
83. **Spigolo fra due muri**: uno solo dei due lo tiene, l'altro si ferma al filo interno; una parete tutta dello stesso materiale sta su un piano solo, se no si vedono righe verticali.
84. **Griglie e cartelli da lontano**: il materiale del telaio e del foglio va in `lod1_fermi`, se no nel LOD1 il cartello si accartoccia.
85. **In riva al mare simula `Rilievo.Spiana` prima di esportare**: i nodi di mare restano a zero, quindi verso l'acqua il terreno scende sotto la base del modello (San Cataldo: 1,3 m). Muri e basamenti di quel lato si allungano sotto terra (`FO` in `sancataldo_faro.py`).
86. **Torre a facce inclinate**: ogni faccia è un solido chiuso spesso 35 cm sul suo piano (`faccia`, `lastra_inclinata`), divisa in strisce attorno alle finestre; i bordi si stringono di tan(180/n) verso il centro, così gli spigoli combaciano.
87. **Quota di un muro in primo piano**: una foto sola inganna; confrontala con l'orizzonte del mare in una foto da lontano (l'orizzonte è alto quanto l'occhio a ogni distanza).
88. **Piante e pali**: la posizione è dove si incrociano i raggi di due foto; se le quote non tornano, è cresciuta o è stata potata.
89. **Cerca il rilievo del restauro**: imprese e studi pubblicano piante, prospetti e sezioni nella pagina del lavoro ("restauro <monumento> impresa"). Un rilievo dice fianchi, retro e campanile che nessuna foto mostra: cercalo prima di stimare, e controlla la scala su almeno due foto.
90. **Edificio in pendio**: un livello di terreno suo, nascosto dentro i muri (`terrapieni.json`, come "cattedrale, sotto il pavimento" a Ugento), così `Rilievo.Spiana` spiana solo quello e le vie attorno restano in discesa. I muri scendono sotto il terreno più basso; le porte laterali si controllano sulla quota del gioco, non su quella vera (a Ugento la scala è diventata lunga il doppio).
91. **Prima di cominciare, a metà lavoro e prima di consegnare** `bash Tools/modelli_in_corso.sh`: un'altra sessione può fare lo stesso monumento (è successo a Ugento e due volte a Copertino). Regole in `SKILL.md`, "Tenere traccia".

## 3. Costruire, nell'ordine

1. **Masse**: muri, tetti, transetto, campanile, retro. Poi subito il confronto con le foto (punto 4). Non aggiungere dettagli su masse sbagliate.
2. **Ordini**: basamento, colonne, trabeazioni con le loro risalite. Un pezzo che aggetta trascina anche la cornice sopra.
3. **Aperture incassate** davvero (almeno 0,3 m), con cornice, davanzale e grata.
4. **Sculture**: `scultura.figure()` e `posa()`. Conta quante sono e in che posa stanno sulla foto. Se ne serve una nuova usa `scolpisci()`: pezzi fusi e lisciati, non coni e palline accostati. Voxel intorno a un centesimo dell'altezza della figura: più grosso, il viso si scioglie.
5. **Materiali**: 4-6 tinte di pietra vicine, non una sola (muro, membrature, sculture, zoccolo, cima annerita, ombra sotto le cornici). Guarda le foto con luce normale, non al tramonto. Fregi con `girali()`, fusti con `righe()`.
6. **Lati che non si vedono nelle foto**: semplici e coerenti, segnati come stimati.
7. `kit.build()`, poi sempre `scultura.togli_nascoste(ob)`. Se ci sono interni in cui si entra passa `tieni=<funzione(centro)>`: il cielo non lo vedono, e sparirebbero. Lo stesso per la parete di un fossato (`lecce_torre_parco`). Le porte percorribili si provano sull'FBX: almeno 0,40 m liberi attorno al percorso.

## 4. Controllo della prospettiva (obbligatorio, a ogni giro)

```bash
blender -b Modelli/<id>.blend --python Tools/anteprima_modello.py -- --foto Tools/sorgenti/<id>/misure.json <cartella foto> <uscita.png> [foto...]
```

Circa 15 secondi a foto. Se la macchina ricostruita cade mezzo passo dentro un muro, `"taglia": metri` in quella foto salta quello che ha davanti al naso. Guarda **tutte** le foto, soprattutto quella di lato: da davanti un tetto che sporge troppo non si nota.
Poi un primo piano delle sculture a 5-8 m e una vista d'insieme con fianco e retro.

Errori già fatti, da cercare apposta:

| Si vede | Causa | Rimedio |
|---|---|---|
| Il tetto sembra una visiera | soletta liscia al posto del cornicione | `scultura.cornicione()`: lastra sottile, mensole alte e chiare, ombra sotto |
| Portale o cornice troppo in fuori | sporgenza letta da una foto sola | tre foto in `misure.json` |
| Statue come birilli o teschi | figure troppo semplici, voxel grosso | figure del catalogo, o voxel più fine |
| Pietra arancione | colore preso da una foto al tramonto | confronto con la foto più neutra |
| Sfarfallio di superfici | due facce sullo stesso piano | sfalsale di almeno 1 cm |
| Le O delle iscrizioni sono rotte | lettere troppo grossolane | `kit.inscription(..., res=3)`; una scritta per ogni piano, se passa sopra le lesene |
| Scritte sparite o visibili solo da dietro | materiale delle lettere non dichiarato piatto | `kit.FLAT_SHEETS += ("<materiale delle scritte>",)` |
| Fregio a macchie di leopardo | `girali()` troppo contrastato su superfici grandi | `forza=0.6` |
| Zone alte sfalsate di mezzo metro | quota letta senza contare la sporgenza | ritaglia foto e modello affiancati alla stessa scala e correggi |
| Sculture che sembrano appiccicate | tinta delle figure troppo diversa dal muro | la pietra è una: figure e membri entro il 3-5% di tinta, scuri solo i fondi |
| Coronamento troppo alto o basso visto da sotto | sporgenza sbagliata di mezzo metro | sulle parti alte un errore di sporgenza diventa altezza: confronta foto e modello affiancati, poi correggi la quota |
| Statua fuori posto in una foto sola | profondità sbagliata | incrocia due foto: la posizione giusta è dove le due linee di vista si toccano |
| Vetri degli oculi spariti | `togli_nascoste()` non vede i fondi stretti | `tieni=` attorno ai vetri incassati |
| Buchi in una superficie colorata a pezzetti (maioliche) | ogni quadretto è un foglio singolo e il verso viene scelto a caso | materiali in `kit.FLAT_SHEETS`, verso deciso a mano, `remove_doubles` dopo `kit.build()` |
| Fondo scuro di un oculo sparito | bordo e centro erano coperti dalla cornice e dal fiore | `togli_nascoste()` ora prova anche i punti a metà raggio |
| Anteprima con le texture vecchie | l'FBX di prova pesca la `.fbm` del modello di prima | una cartella separata per ogni FBX |
| Stemma impastato, trofeo che sembra una faccia | tutto fuso in un voxel solo | pezzi netti (`nastro`, `chiocciola`, `tornito`, `tube`) per scudi, cannoni, corone; `scolpisci()` solo per corpi, foglie e panneggi |
| Grana strisciata o a raggiera | materiale con texture ma senza misura | ogni materiale vestito vuole la sua voce in `kit.TILE` |
| Porta sparita dietro un muro | il corpo dietro la facciata arriva più avanti del portone | arretralo oltre il fondo dei vani |
| Da lontano spariscono ore, bugne e rosette | `lod1_min` troppo alto | abbassalo (0,12) e metti i muri a corsi in `lod1_fermi`, finché LOD1 resta sotto 25.000 |
| Mantello, vela o mitria con un pezzo mancante | lamiera non chiusa: le normali si girano e `togli_nascoste()` leva la faccia sbagliata | guscio chiuso su tutti i bordi (anche quello coperto), un materiale solo, spessore che non si rovescia in punta. Controlla l'FBX con `use_backface_culling` acceso: è quello che fa Unity |
| Vesti a salsicciotti | pieghe fatte tutte con `scolpisci()` | corpo, testa e mani scolpiti; mantello, cotta e mantellina come lamiere sottili ondulate (`_so_telo()`, `_so_piviale()` in `monumenti.py`) |
| Fondi scuri che vengono chiari | materiale a tinta unita accanto a materiali con texture | dai una texture anche ai fondi |
| Pareti curve delle nicchie sparite | facce fatte a mano col verso sbagliato: `togli_nascoste()` le crede coperte | usa `conca()` di `galatone_crocifisso.py` (guscio chiuso). Mai quadretti sciolti: `kit.build()` ne sceglie il verso a caso. Dal dicembre 2026 `togli_nascoste()` gira da solo le facce rovesce, scrive quante sono e tiene tutto ciò che si vede da fuori; controlla lo stesso con `use_backface_culling` |
| Da lontano cornici, spigoli e quadranti si sfaldano | troppi pezzi piccoli tenuti, il taglio a 25.000 rovina i muri | `lod1_min` più alto (0,85) e in `lod1_fermi` tutti i materiali di muri e cornici: si alleggeriscono solo figure e statue |
| Terreno, pareti o pavimenti aperti trasparenti o senza collisione | `kit.build()` e l'esportatore ricalcolano il verso, che sulle superfici aperte viene a caso | `segna()` e `rimetti_versi()` di `cava_tufo.py`, e `ob["versi_giusti"] = True` sulla mesh delle collisioni |
| Una sala sotto terra pesa anche da lontano | il LOD1 la tiene tutta | `ob["lod1_sotto"] = -0.5` (via tutto sotto quella quota) e un fondo scuro in `scultura.lontano()` nel buco della scala |
| Stanze piene di vasi e attrezzi: da lontano mangiano tutti i triangoli | il LOD1 ne tiene metà e rovina il resto | `ob["lod1_dentro"] = "x0,x1,d0,d1,misura"`: lì dentro via i pezzi più piccoli di `misura`. Il rettangolo sta **dentro** i muri, se no spariscono anche gli archi |
| Muro tondo che da un lato si vede attraverso | facce staccate: Blender le gira a caso, una sì e una no | vertici in comune (`tamburo()` in `cutrofiano_fornace.py`); il guscio di dentro in un foglio di `kit.FLAT_SHEETS`, girato a mano |
| Spicchi di una conchiglia spariti a metà, solo in alto | pezzo sottile e curvo tutto intero: Blender ne ricalcola il verso guardando il punto più lontano, e su una curva sbaglia | tre tratti corti per spicchio, con la costola che esce verso il centro della nicchia (`conchiglia()` in `lecce_grazia.py`) |
| Sbarra di traverso davanti a una nicchia | `anello()` richiude sempre il giro: su una mostra aperta in basso l'ultimo punto torna al primo | `aperto()` in `lecce_grazia.py` |
| Statua giusta nelle misure ma generica come un manichino | pezzi messi a memoria | foto raddrizzata a 400 pixel al metro e `Figura` di `lecce_grazia.py`: sagoma riga per riga, pieghe in pixel, testa di `statue.testa()` con ricci e barba |
| Panneggio a salsicciotti, ali e foglie lisce | tubi appoggiati sulla pelle | `incidi()` in `lecce_angelo.py`: pelle fitta (`tris` = 10**6), creste con un solco per lato e incisioni in metri, poi `alleggerisci()`; vale anche per penne e nervature |
| Ghiere ad arco bucate da lontano | `kit.arch_band` le fa a pezzetti, più piccoli di `lod1_min` | `fascia()` in `cutrofiano_fornace.py`: un pezzo solo |
| Da lontano muri fatti di facce staccate sembrano gonfi | la saldatura del LOD1 arrotonda gli angoli | `ob["lod1_spigoli"] = True` |
| Ghirlande e festoni a palline | sfere in fila | tralcio di foglie (`tralcio()` in `gallipoli_cattedrale.py`) |
| Tutto piatto | poche tinte, aperture non incassate | punti 3 e 5 qui sopra |
| Buchi nel terreno o nelle rocce | `togli_nascoste()` su quadrati non piani: il centro della faccia sta sotto la sua stessa piega | terreni e nastri sempre in triangoli (`chiusa()` in `punta_palascia.py`) |
| Intonaco caduto "a leopardo" | chiazze tonde sparse | manca dal basso: fascia col bordo alto frastagliato (`risalita()` in `punta_palascia.py`), chiazze libere solo una o due |
| Nastro (sentiero, strada) bucato dalla roccia sotto | quota presa dalla formula e non dai triangoli veri | interpola sugli stessi triangoli della rete, più 10-15 cm |
| Pianta dell'ortofoto più larga di quella delle foto | ripresa inclinata su terreno in pendenza (torre che pende, cerchi ovali), oppure immagine chiesta in gradi e letta come quadrata | misura un cerchio vero o la lunghezza lungo il pendio: se è ovale, valgono le foto. In gradi l'altezza in pixel va moltiplicata per il rapporto fra i gradi |

## 5. Triangoli e telefono

**Nessun tetto per il modello da vicino** (`_LOD0`), per nessun tipo di modello (deciso dall'utente, dicembre 2026), purché
un telefono regga. San Domenico ne ha 106.000, la Chiesa Madre di Galatina 147.000, Santa Croce a Lecce 178.000, la Guglia di Soleto 160.000, Sant'Agata a Gallipoli 149.000, il Crocifisso di Galatone 135.000, San Matteo a Lecce 119.000, il Sedile 124.000, il Castello di Lecce 78.000; la Colonna di Sant'Oronzo ne vuole solo 63.000. In pratica:

- i triangoli si spendono dove si vedono (sculture, capitelli, cornici), mai dietro o dentro: `togli_nascoste()`;
- `_LOD1` resta sotto 25.000: ci pensa `esporta`. Alle qualità basse, quelle del telefono, si vede quasi sempre lui: **guardalo**. Perde i pezzi sotto 1 m: se spariscono ringhiere o conci del bugnato metti `ob["lod1_min"] = 0.45` dopo `kit.build()`. Se si mescolano i colori (maioliche, muri di due pietre) metti `ob["lod1_fermi"] = "mat1,mat2"`: quei materiali non vengono alleggeriti. Le lastre da 1-2 cm sul muro da lontano spariscono: fai due muri veri;
- `_collider` sotto 2.000-3.000: se il conteggio è più alto metti una collezione `Collider`, e per le parti alte bastano scatole invisibili (`masse_alte()` in `gallipoli_cattedrale.py`: da 7.240 a 1.024);
- arredi e pezzi ripetuti molte volte (lampioni, panchine, case) restano leggeri: lì il numero si moltiplica;
- texture da 128 a 256 px: sul telefono pesano più dei triangoli;
- oltre 150.000 triangoli in un luogo solo fermati: di solito c'è qualcosa di sprecato. Se servono davvero, dillo all'utente.

## 6. Rifare un monumento già fatto

1. Prima il confronto con le foto del modello che c'è: elenca cosa non va, dal difetto più grosso (masse, poi ordini, poi sculture).
2. Tieni quello che funziona (id, punto in `world.json`, pianta, collisioni) e riscrivi la funzione, non un file nuovo.
3. Il `.meta` dell'FBX non si tocca: il prefab resta collegato. `scrivi_prefab.py` lancialo se ci sono texture nuove: crea i `.meta` che mancano e non tocca il prefab. Togli dalla cartella `.fbm` le texture vecchie.
4. Se Blender 4.4 dice "incomplete header" il `.blend` (scaricato davvero, non un segnaposto) è probabilmente salvato da Blender 5: a dicembre 2026 succede con `castro_cattedrale`, `leuca_basilica`, `gallipoli_fontana_greca`, `nardo_fontana_toro`. Il modello sta tutto nello script: rifai il file con `crea` e rilancia lo script.
5. Mostra **prima e dopo** in una sola immagine, accanto alla foto vera.

## 7. Consegna

Un'immagine sola: foto e modello dallo stesso punto (fronte e lato), insieme, primo piano. Poi i controlli di `CLAUDE.md`,
`MODELLI_ELENCO.md`, `LEGGIMI.md` con fonti e stime. Se Unity non c'è, di' che il modello non è stato visto in gioco.
