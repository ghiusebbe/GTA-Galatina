# Copione di doppiaggio — *Salento Stories* (BOZZA TEMPORANEA)

> ⚠️ Versione provvisoria: battute e dialetto ancora da rivedere, non registrare.

Copione di tutte le battute del gioco, rigenerato dalle missioni con `python3 Tools/genera_copione.py`.

- **Parte 1:** missioni principali (capitoli 1–6, 23 missioni — 627 battute)
- **Parte 2:** missioni secondarie (329 battute)
- **Parti 3–6:** Uccio fuori missione, pedoni e automobilisti, nemici e alleati, piazza e Radio Norma (246 battute)
- **Parte 7:** forme dialettali da confermare prima di registrare

**Totale:** **1202 battute.** Il carattere di ogni voce è in `Docs/Salento/VOCI.md`.

---

## Guida rapida alla registrazione

- **Dove salvare i file:** `Assets/Salento/Resources/Salento/Audio/` con il nome della colonna `ID file` (es. `c1_01_01_uccio.wav`).
  Gli ID seguono l'ordine delle battute: se si riscrive una missione, si rigenera il copione e si riregistrano quelle battute.
- **Formato:** WAV mono, 44.1 kHz / 24 bit (poi convertiti in `.ogg` normalizzati per Unity).
- **Stanza:** piccola, con tende o armadio aperto contro l'eco; microfono a ~15 cm, leggermente di lato.
- **Take:** due take per battuta, un secondo di silenzio prima e dopo.
- **Tono:** battute corte e parlate, come al bar. Le pause scritte (*...*) sono vere pause. Chi «svia» il discorso
  (lo zio, la nonna) non deve sembrare che lo stia facendo apposta.

### Cast e piano voci

| Voce | Battute nelle missioni | Zona / Registro | Come recitarla |
|---|---:|---|---|
| **Uccio** | 227 | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Spiritoso, autoironico; si ferma nei momenti veri |
| **Gino** | 147 | Galatina | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| **Ninetta** | 103 | Italiano veloce (radio), qualche parola griko | Rapida, pratica, impaziente |
| **Mesciu Ninu** | 69 | Gallipoli | Poche parole, pause, umorismo asciutto e amaro |
| **Zio Cosimo** | 68 | Galatina | Caldo, minimizza, svia sul cibo |
| **Ottavio Scrascia** | 51 | Lecce | Cortese, caldo; più è pericoloso più parla piano |
| **Maresciallo Greco** | 33 | Italiano (i carabinieri parlano sempre italiano) | Calmo, stanco, onesto |
| **Nonna Tetta** | 31 | Galatina | Lenta, ordini brevi, ricordi come risposte |
| **Lu Scarpone** | 19 | Lecce | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| **Mamma Nzina** | 19 | Galatina | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| **Don Mimmo** | 13 | Galatina | Appassionato di motori, parla dei pezzi come di persone |
| **Don Totò** | 13 | Copertino (Arneo) | Dignitoso, stanco, amaro |
| **Padre Vito** | 12 | Italiano colto, cadenza salentina | Ironia secca, prudente, mai predica |
| **Esattore** | 11 | Lecce | Falsa educazione, commenta i danni come il meteo |
| **Avv. Carrozzo** | 8 | Lecce, registro alto | Altezzoso, poi panico |
| **La commissaria** | 5 | Italiano (Roma, registro da prefettura) | Asciutta, stanca, non si stupisce più di niente |
| **Uomo di Scrascia** | 4 | Lecce | Strafottente |
| **Esattore giovane** | 3 | Lecce | Annoiato, legge tutto dal telefono, parla troppo |
| **La sposa** | 2 | Italiano da influencer | Sempre in diretta, eccitata anche dalle disgrazie |
| **Radio Norma** | 2 | Italiano (speaker notturno) | Voce impastata, battute da radio di notte |
| **Il corriere** | 2 | Gallipoli / Nardò | Spaccone, sgasa e sfotte |
| **Radio Grecìa** | 2 | Italiano (speaker) | Tono da notiziario |
| **Lo sposo** | 1 | Italiano | Disperato, ignorato |
| Personaggi delle secondarie (pellegrina, turisti, falegname, ladri...) | 111 | Ognuno col dialetto del suo paese | Vedi colonna zona |

---

## PARTE 1 — Missioni principali (capitoli 1–6)

> Generata da `Tools/genera_copione.py`: le battute sono **alla lettera** quelle dei JSON in `Assets/Salento/Resources/Salento/missions/`. Per cambiare una battuta si cambia il JSON e si rigenera.
> Dove `it` è «—» la battuta è già in italiano.

### Capitolo 1 — Galatina

#### `c1_01_lu_ritornu` — *Il ritorno* (*Lu ritornu*)

> Uccio torna a Galatina da Torino, senza lavoro e senza soldi. Lo zio Cosimo dice che va tutto bene. La vetrina della pasticceria dice un'altra cosa.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_01_01_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Prontu? Uccio? Sinti tie? | Pronto? Uccio? Sei tu? | Urla nel telefono |
| `c1_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | No, ziu. Suntu la Finanza. | No, zio. È la Finanza. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_03_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Nu scherzare cu ste cose, ca me vene nu corpu! | Non scherzare con queste cose, che mi viene un colpo! | Al telefono. Spaventato davvero |
| `c1_01_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Aggiu nuleggiatu na Pandora. Diciannove euro a lu giornu. | Ho noleggiato una Pandora. Diciannove euro al giorno. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_05_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Diciannove euro?! E ci sinti, lu fiju de lu notaru? | Diciannove euro?! E chi sei, il figlio del notaio? | Al telefono. Caldo, minimizza, svia sul cibo |
| `c1_01_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quattordici ore di treno, zio. A Foggia un bambino mi ha vomitato sulla scarpa. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_07_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | A Foggia? Vabbè, a Foggia fùmmacanu tutti. | A Foggia? Vabbè, a Foggia vomitano tutti. | Al telefono. Come fosse ovvio |
| `c1_01_08_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Ieni a la putéa, ca t'aggiu fattu na sorpresa. | Vieni in bottega, che ti ho fatto una sorpresa. | Al telefono. Cambia tono, troppo allegro |
| `c1_01_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. La sorpresa ete la vetrina scasciata? | Zio. La sorpresa è la vetrina sfasciata? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_10_zio_cosimo` | Zio Cosimo | Galatina | Ce vetrina? Ah, quista. Nienti. Ventu. | Che vetrina? Ah, questa. Niente. Vento. | Caldo, minimizza, svia sul cibo |
| `c1_01_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il vento. Col mattone dentro. Con scritto sopra «PAGA». | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_12_zio_cosimo` | Zio Cosimo | Galatina | ...Ventu cu la penna. | ...Vento con la penna. | Serissimo |
| `c1_01_13_zio_cosimo` | Zio Cosimo | Galatina | Fatte vidire. Madonna mia, si' tuttu ossa. Pari nu stendinu. | Fatti vedere. Madonna mia, sei tutto ossa. Sembri uno stendino. | Lo palpa come al mercato |
| `c1_01_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Puru tie stai benissimu, ziu. Tieni la facce de unu ca nu dorme de lu 2015. | Pure tu stai benissimo, zio. Hai la faccia di uno che non dorme dal 2015. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_15_zio_cosimo` | Zio Cosimo | Galatina | De lu 2010. | Dal 2010. | Secco |
| `c1_01_16_esattore` | Esattore | Lecce | Mesciu Cosimu! Bonasira. Uh, cce macellu. Ci è statu, lu ventu? | Mastro Cosimo! Buonasera. Uh, che macello. Chi è stato, il vento? | Gentilissimo, finto |
| `c1_01_17_esattore` | Esattore | Lecce | Cuntributu voluntariu pe' le luminarie: duemila. Màncanu doi misi a Santu Paulu, e le lampadine nu se ddùmanu cu le preghiere. | Contributo volontario per le luminarie: duemila. Mancano due mesi a San Paolo, e le lampadine non si accendono con le preghiere. | Falsa educazione, commenta i danni come il meteo |
| `c1_01_18_zio_cosimo` | Zio Cosimo | Galatina | Simana ca ene, Pinu. Te lu giuru su l'anima de màtrima. | La settimana prossima, Pino. Te lo giuro sull'anima di mamma. | Caldo, minimizza, svia sul cibo |
| `c1_01_19_esattore` | Esattore | Lecce | Màmmata è morta te vint'anni, Cosimu. A st'ura l'anima soa me deve puru l'interessi. | Tua madre è morta da vent'anni, Cosimo. A quest'ora la sua anima mi deve anche gli interessi. | Falsa educazione, commenta i danni come il meteo |
| `c1_01_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scusati. Bui ci cazzu siti? | Scusate. Voi chi cazzo siete? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_21_esattore` | Esattore | Lecce | E quistu ci ete? Lu stendinu? | E questo chi è? Lo stendino? | Falsa educazione, commenta i danni come il meteo |
| `c1_01_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Suntu lu nipote. Voluntariu? E ci unu nu ole? | Sono il nipote. Volontario? E se uno non vuole? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_23_esattore` | Esattore | Lecce | Allora ete obbligatoriu. | Allora è obbligatorio. | Paziente, come a un bambino |
| `c1_01_24_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Duemila euro pe' doi lampadine de merda? | Duemila euro per due lampadine di merda? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_25_esattore` | Esattore | Lecce | Lampadine te merda? Vagnò, quiste suntu luminarie artistiche! Ènenu li giapponesi cu le fotocamere! | Lampadine di merda? Ragazzo, queste sono luminarie artistiche! Vengono i giapponesi con le macchine fotografiche! | Offeso nell'arte |
| `c1_01_26_esattore_giovane` | Esattore giovane | Lecce | L'annu passatu nc'era puru nu cinese ca chiangìa! | L'anno scorso c'era anche un cinese che piangeva! | Annoiato, legge tutto dal telefono, parla troppo |
| `c1_01_27_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Piangeva per il prezzo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_28_esattore` | Esattore | Lecce | Sienti, turinese. O pachi, o te ùnchiu li mussi finu a quannu nu pari carne a la pignata. | Senti, torinese. O paghi, o ti gonfio la faccia finché non sembri carne nella pignatta. | Falsa educazione, commenta i danni come il meteo |
| `c1_01_29_esattore_giovane` | Esattore giovane | Lecce | Bella quista, Pinu! Carne a la pignata! | Bella questa, Pino! Carne nella pignatta! | Entusiasta |
| `c1_01_30_esattore` | Esattore | Lecce | Ciccittu, cazzu, statte cittu ca la scena ete mia! | Ciccittu, cazzo, stai zitto che la scena è mia! | Falsa educazione, commenta i danni come il meteo |
| `c1_01_31_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. Trasi intra. | Zio. Vai dentro. | Calmo. È il punto di non ritorno |
| `c1_01_32_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Ce ài cumbinatu?! | Uccio! Che hai combinato?! | Senza fiato |
| `c1_01_33_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ho chiuso il negozio. Per vento. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_34_zio_cosimo` | Zio Cosimo | Galatina | Mannaggia la ciuccia zzoppa... Mo' tòrnanu cu li cumpari. E li cumpari tènenu li cumpari. | Mannaggia l'asina zoppa... Ora tornano con i compari. E i compari hanno i compari. | Caldo, minimizza, svia sul cibo |
| `c1_01_35_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Duemila euro, ziu. De quantu tiempu paghi? | Duemila euro, zio. Da quanto tempo paghi? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_36_zio_cosimo` | Zio Cosimo | Galatina | Quindici anni. Pàcanu tutti. Ci nu paca... ventu. | Quindici anni. Pagano tutti. Chi non paga... vento. | Indica la vetrina |
| `c1_01_37_zio_cosimo` | Zio Cosimo | Galatina | Trasi, ca te fazzu nu pasticciottu. Ca pari nu stendinu. | Entra, che ti faccio un pasticciotto. Che sembri uno stendino. | Caldo, minimizza, svia sul cibo |

#### `c1_02_pasticciotti` — *Pasticciotti caldi* (*Pasticciotti cauti*)

> Le consegne del mattino in motorino: il Bar Sport, poi nonna Tetta. In tempo, perché la crema non aspetta. Al bar Gino spiega chi dà lavoro a Galatina.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_02_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Sùsite! Mena! | Uccio! Alzati! Muoviti! | Entra urlando |
| `c1_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu... suntu le sei e quaranta. | Zio... sono le sei e quaranta. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_03_zio_cosimo` | Zio Cosimo | Galatina | E lu ragioniere a le sette, ci nu tene lu pasticciottu, sputa velenu. L'addhra fiata à minatu lu cafè an faccia a lu barista. | E il ragioniere alle sette, se non ha il pasticciotto, sputa veleno. L'altra volta ha tirato il caffè in faccia al barista. | Caldo, minimizza, svia sul cibo |
| `c1_02_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Zio, tu non sei un pasticciere. Sei il suo spacciatore. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_05_zio_cosimo` | Zio Cosimo | Galatina | Va chianu cu lu motorinu, ca ete de lu cumpare. ...Ma fusci. | Vai piano col motorino, che è del compare. ...Ma corri. | Caldo, minimizza, svia sul cibo |
| `c1_02_06_gino` | Gino (al telefono) | Galatina | Uccio! Fiju de ndrocchia! Sì turnatu e nu me dici nienti?! | Uccio! Figlio di buona donna! Sei tornato e non mi dici niente?! | Al telefono, felicissimo e offeso |
| `c1_02_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino, suntu rrivatu ieri sira. | Gino, sono arrivato ieri sera. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_08_gino` | Gino (al telefono) | Galatina | E iu lu sacciu de la cugnata de lu barbiere! Pare ca suntu lu curnutu de lu paese: l'ultimu ca sape le cose! | E io lo so dalla cognata del barbiere! Sembra che sia il cornuto del paese: l'ultimo che sa le cose! | Al telefono. Forte, allegro, una frase vera di passaggio |
| `c1_02_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino, sei il cornuto del paese da quando avevi dodici anni. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_10_gino` | Gino (al telefono) | Galatina | Megghiu curnutu ca fessa, Uccio. Lu curnutu è curnutu a casa soa. Lu fessa a tutte vande. Comu a tie. | Meglio cornuto che fesso, Uccio. Il cornuto è cornuto a casa sua. Il fesso dappertutto. Come te. | Al telefono. Forte, allegro, una frase vera di passaggio |
| `c1_02_11_gino` | Gino (al telefono) | Galatina | Mena, porta li pasticciotti, ca lu ragioniere sta me minaccia cu lu cucchiarinu! | Dai, porta i pasticciotti, che il ragioniere mi sta minacciando col cucchiaino! | Al telefono. Forte, allegro, una frase vera di passaggio |
| `c1_02_12_gino` | Gino | Galatina | Uccioooo! Lu turinese! Mena quai, fatte basare! Ce puzza de nebbia ca tieni! | Uccioooo! Il torinese! Vieni qua, fatti baciare! Che puzza di nebbia che hai! | Braccia al cielo, a tutto il bar |
| `c1_02_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tie t'ài mangiatu puru lu bancone, Gino. | E tu ti sei mangiato pure il bancone, Gino. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_14_gino` | Gino | Galatina | Megghiu grassu ca siccu comu nu chiou. A Turinu nu te fannu mangiare? | Meglio grasso che secco come un chiodo. A Torino non ti fanno mangiare? | Forte, allegro, una frase vera di passaggio |
| `c1_02_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A Turinu la gente saluta e nu te tocca. | A Torino la gente saluta e non ti tocca. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_16_gino` | Gino | Galatina | Pe' quistu sinti turnatu. | Per questo sei tornato. | Lo dice di passaggio, senza smettere di stringerlo |
| `c1_02_17_gino` | Gino | Galatina | Quantu stai? Na simana? Tutti dìcenu na simana. | Quanto resti? Una settimana? Tutti dicono una settimana. | Forte, allegro, una frase vera di passaggio |
| `c1_02_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vidimu. Sta cercu fatìa. | Vediamo. Sto cercando lavoro. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_19_gino` | Gino | Galatina | Fatìa? Quai? E ci te la dae? Scrascia. Le luminarie? Scrascia. Li lidi? Scrascia. Li virtualini mei? Scrascia. | Lavoro? Qui? E chi te lo dà? Scrascia. Le luminarie? Scrascia. I lidi? Scrascia. I miei virtualini? Scrascia. | Si fa le domande e si risponde da solo |
| `c1_02_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E ci ete stu Scrascia? | E chi è questo Scrascia? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_21_gino` | Gino | Galatina | Quiddhru ca te saluta pe' primu. E poi lu salutu li lu devi tie. | Quello che ti saluta per primo. E poi il saluto glielo devi tu. | Di passaggio, è la frase vera |
| `c1_02_22_gino` | Gino | Galatina | Ah, la vetrina de zìuta... Iu nu sacciu nienti. Quai nu sape mai nienti ciuvieddhri. | Ah, la vetrina di tuo zio... Io non so niente. Qui non sa mai niente nessuno. | Abbassa la voce |
| `c1_02_23_gino` | Gino | Galatina | Però a lu bar ne cuntamu tutti. | Però al bar ne parliamo tutti. | Torna a voce alta |
| `c1_02_24_nonna_tetta` | Nonna Tetta | Galatina | Uccio. Fatte vidire. ...Tieni lu nasu de sìrata. Mannaggia. | Uccio. Fatti vedere. ...Hai il naso di tuo padre. Mannaggia. | Lo squadra, secca |
| `c1_02_25_nonna_tetta` | Nonna Tetta | Galatina | Assèttate. Mangia. | Siediti. Mangia. | Lenta, ordini brevi, ricordi come risposte |
| `c1_02_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nonna, suntu le sette de matina. | Nonna, sono le sette di mattina. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_27_nonna_tetta` | Nonna Tetta | Galatina | E allora? A Turinu de matina ce mangiati? Lu cornettu vacante? | E allora? A Torino la mattina cosa mangiate? Il cornetto vuoto? | Con disprezzo sincero |
| `c1_02_28_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Sì. | — | Asciutto; ironico solo quando è a disagio |
| `c1_02_29_nonna_tetta` | Nonna Tetta | Galatina | Vacante. Comu la capu de ci l'à mbintatu. | Vuoto. Come la testa di chi l'ha inventato. | Senza sorridere |
| `c1_02_30_nonna_tetta` | Nonna Tetta | Galatina | Quannu era piccinna, a Santu Paulu purtavanu le tarantate. Ballavanu tre giorni. E tuttu lu paese sunava cu iddhre. | Quando ero piccola, a San Paolo portavano le tarantate. Ballavano tre giorni. E tutto il paese suonava con loro. | Cambia tono, lenta |
| `c1_02_31_nonna_tetta` | Nonna Tetta | Galatina | Nu le lassavanu sule. | Non le lasciavano sole. | Lenta, ordini brevi, ricordi come risposte |
| `c1_02_32_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nonna... pecché me lu cunti? | Nonna... perché me lo racconti? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_33_nonna_tetta` | Nonna Tetta | Galatina | Zìuta nu sta bonu, Uccio. Nu te lu dice. Ma sta maru comu na cìcora. | Tuo zio non sta bene, Uccio. Non te lo dice. Ma è amaro come la cicoria. | Piano. È il cuore della scena |
| `c1_02_34_nonna_tetta` | Nonna Tetta | Galatina | ...Mangia, ca se freddà. | ...Mangia, che si fredda. | Chiude il discorso, secca |

#### `c1_02b_gli_ulivi` — *L'ulivo che brucia* (*Fòcu a l'ulivetu*)

> C'è fumo nell'uliveto del nonno, quello con gli alberi seccati dalla Xylella. Ad aprile. Qualcuno ha fretta di farli sparire.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_02b_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! À chiamatu Ucciu... no, l'atru Ucciu, quiddhru fessa de la campagna. | Uccio! Ha chiamato Uccio... no, l'altro Uccio, quello scemo della campagna. | Caldo, minimizza, svia sul cibo |
| `c1_02b_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quanti Uccio nc'ete a stu paese? | Quanti Uccio ci sono in questo paese? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_03_zio_cosimo` | Zio Cosimo | Galatina | Quattru. Unu fessa, unu mortu, unu in galera. E tie. | Quattro. Uno scemo, uno morto, uno in galera. E tu. | Contando sulle dita |
| `c1_02b_04_zio_cosimo` | Zio Cosimo | Galatina | Dice ca nc'è fumu a l'ulivetu de lu nonnu. | Dice che c'è fumo nell'uliveto del nonno. | Caldo, minimizza, svia sul cibo |
| `c1_02b_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ma suntu secchi de anni. La Xylella. | Ma sono secchi da anni. La Xylella. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_06_zio_cosimo` | Zio Cosimo | Galatina | Appuntu. De aprile l'ulivi secchi pìjanu focu sulu quannu sèrve a quarche strunzu. | Appunto. Ad aprile gli ulivi secchi prendono fuoco solo quando serve a qualche stronzo. | Caldo, minimizza, svia sul cibo |
| `c1_02b_07_zio_cosimo` | Zio Cosimo | Galatina | Pija lu camioncinu. E ci me lu scasci, la prima fiata ca te egnu a nsennu te zziccu pe' capiddhri. | Prendi il camioncino. E se me lo sfasci, la prima volta che ti vengo in sogno ti prendo per i capelli. | Caldo, minimizza, svia sul cibo |
| `c1_02b_08_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Uccio, la seconda nu trase. Usa la terza. | Uccio, la seconda non entra. Usa la terza. | Al telefono |
| `c1_02b_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E la quarta? | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_10_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Nu nc'è. | Non c'è. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c1_02b_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Comu nu nc'è? | Come non c'è? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_12_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Nu nc'è e basta! Ce sinti, l'ingegneri de la Fiet? Guida! | Non c'è e basta! Cosa sei, l'ingegnere della Fiet? Guida! | Al telefono, perde la pazienza |
| `c1_02b_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Perfetto. Vado a spegnere un incendio in terza. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_14_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Oh! Ci cazzu sinti? Cquài ete proprietà privata! | Oh! Chi cazzo sei? Qui è proprietà privata! | Strafottente |
| `c1_02b_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Appunto. Di mio nonno, coglione. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_16_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Te lu nonnu? E lu nonnu sape ca sta facimu la bonifica? | Del nonno? E il nonno sa che stiamo facendo la bonifica? | Improvvisa |
| `c1_02b_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La bonifica. Con la tanica di benzina. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_18_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Bonifica ecologica, turinese te merda. Mo' te nde vai, o te facimu concime puru a tie. | Bonifica ecologica, torinese di merda. Ora te ne vai, o facciamo concime anche di te. | Strafottente |
| `c1_02b_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Hanno lasciato un cartello. «Parco Agrivoltaico San Paolo. Energia pulita per un Salento pulito». | — | Asciutto; ironico solo quando è a disagio |
| `c1_02b_20_zio_cosimo` | Zio Cosimo | Galatina | Pulitu... Prima lu brùcianu, poi lu pulìscenu. | Pulito... Prima lo bruciano, poi lo puliscono. | Amaro, a mezza voce |
| `c1_02b_21_zio_cosimo` | Zio Cosimo | Galatina | Lu nonnu chiantàu quiddhri arberi quannu nascisti tie. Dicìa: a trent'anni l'ulive suntu de Uccio. | Il nonno piantò quegli alberi quando sei nato tu. Diceva: a trent'anni le olive sono di Uccio. | Caldo, minimizza, svia sul cibo |
| `c1_02b_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tegnu trentadoi anni, ziu. | Ho trentadue anni, zio. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02b_23_zio_cosimo` | Zio Cosimo | Galatina | E l'ulive nu ci suntu cchiùi. | E le olive non ci sono più. | Pausa |
| `c1_02b_24_zio_cosimo` | Zio Cosimo | Galatina | Vane da Padre Vito. Iddhru sape de ci ete la terra a Galatina. | Vai da Padre Vito. Lui sa di chi è la terra a Galatina. | Caldo, minimizza, svia sul cibo |

#### `c1_03_san_paolo` — *La cappella di San Paolo* (*Lu santu de le tarante*)

> Dalla parrocchia è sparito il registro delle terre. Padre Vito non accusa nessuno, ma sa dov'è: alla Masseria Li Ragni, dove stanotte si sposa un'influencer.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_03_01_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Uccio De Paolis. L'ultima volta che sei entrato qui avevi dieci anni e hai rotto un candelabro. | — | Senza alzare gli occhi |
| `c1_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Era già rotto, padre. Lo giuro su... | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_03_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Non giurare in chiesa, Uccio. Mentire basta e avanza. | — | Secco |
| `c1_03_04_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Hanno rubato il registro delle terre della parrocchia. Confini, eredità, mezza Galatina. Anche i vostri ulivi. | — | Torna serio |
| `c1_03_05_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Scrascia voleva la cappella per una sfilata di abiti da sposa. Gli ho detto no. Due giorni dopo, il registro è sparito. Sarò malizioso io. | — | Ironia secca, prudente, mai predica |
| `c1_03_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E dov'è? | — | Asciutto; ironico solo quando è a disagio |
| `c1_03_07_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Nell'ufficio di Scrascia, alla Masseria Li Ragni. Stasera lì si sposa una con un milione di follower: guardano tutti lei. Io non ti ho detto niente. | — | Sottovoce |
| `c1_03_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quindi la Chiesa mi manda a rubare a un matrimonio. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_09_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Come diceva Papa Galeazzo: fate come dico, non come faccio. | — | Ironia secca, prudente, mai predica |
| `c1_03_10_la_sposa` | La sposa | Italiano da influencer | Ragazzi! C'è uno nella suite! Guys, un LADRO al mio matrimonio! Inquadrate, inquadrate! | — | Telefono in mano, voce da diretta, eccitatissima |
| `c1_03_11_lo_sposo` | Lo sposo | Italiano | Amore, chiamo la sicurezza? | — | Disperato |
| `c1_03_12_la_sposa` | La sposa | Italiano da influencer | No! Prima la diretta! Siamo a trecentomila! Mandate i cuoricini! | — | Sempre in diretta, eccitata anche dalle disgrazie |
| `c1_03_13_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | ...Non ti chiedo come hai fatto. | — | Guarda il registro, poi Uccio |
| `c1_03_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Meglio, padre. | — | Col fiatone, mezzo sorriso |
| `c1_03_15_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Mia nipote mi ha mandato il video. Non so cosa sia un like, ma dice che ne hai tanti. | — | Ironia secca, prudente, mai predica |
| `c1_03_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ottantamila. A Torino in dieci anni ne ho presi dodici. Undici dello zio e uno di un bot russo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_17_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio De Paolis? Ottavio Scrascia. No, nu chiùtere, ca nu te indu nienti. | Uccio De Paolis? Ottavio Scrascia. No, non chiudere, che non ti vendo niente. | Al telefono. Cordiale, come un vecchio amico |
| `c1_03_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Peccato. Con quelli del call center almeno so come si attacca in faccia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_19_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | M'ài rovinatu nu matrimoniu te centumila euro. Ma la diretta à fattu doi milioni, e lu sponsor è cuntentu. Mo' sinti canusciutu comu lu sette te denari. | Mi hai rovinato un matrimonio da centomila euro. Ma la diretta ha fatto due milioni, e lo sponsor è contento. Ora ti conoscono tutti, come il sette di denari. | Al telefono. Ride piano |
| `c1_03_20_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Crai passa te la masseria. Cuntamu te fatìa. E te lu debitu te zìuta. | Domani passa dalla masseria. Parliamo di lavoro. E del debito di tuo zio. | Al telefono. Pausa prima del debito |
| `c1_03_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Ce debitu? | ...Che debito? | Gelato |
| `c1_03_22_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Ah. Nu te l'à dittu. | Ah. Non te l'ha detto. | Al telefono. Quasi dispiaciuto |
| `c1_03_23_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | E porta nu pasticciottu. Senza zùccaru, ca ièu tegnu lu diabete. | E porta un pasticciotto. Senza zucchero, che io ho il diabete. | Al telefono. Leggero, riattacca |
| `c1_03_24_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Se va male, lo ammazzo con un pasticciotto normale. | — | Spiritoso, autoironico; si ferma nei momenti veri |

### Capitolo 2 — Soleto, Melpignano, Corigliano, Cutrofiano (Grecìa)

#### `c2_00_lu_piacire` — *Il primo favore* (*Lu primu piacìre*)

> La vetrina della pasticceria è nuova, e non l'ha pagata nessuno. Alla Masseria Li Ragni Ottavio Scrascia offre a Uccio un lavoro: una busta da portare a Lecce, con la sua macchina. E scrive il suo nome in un libro nero.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_00_01_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. La vetrina. | Zio. La vetrina. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_02_zio_cosimo` | Zio Cosimo | Galatina | L'ànu misa stanotte. Iu nu aggiu chiamatu a ciuvieddhri. | L'hanno messa stanotte. Io non ho chiamato nessuno. | Caldo, minimizza, svia sul cibo |
| `c2_00_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E ci la paca? | E chi la paga? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_04_zio_cosimo` | Zio Cosimo | Galatina | Ciuvieddhri. Ete quistu lu fattu. | Nessuno. È questo il fatto. | Guarda il vetro nuovo come un guasto |
| `c2_00_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ce debitu tieni cu Scrascia, ziu? | Che debito hai con Scrascia, zio? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_06_zio_cosimo` | Zio Cosimo | Galatina | ...Ài mangiatu? | ...Hai mangiato? | Al telefono. Lunga pausa |
| `c2_00_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. | Zio. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_08_zio_cosimo` | Zio Cosimo | Galatina | Lu furnu. Trentamila. La banca disse no. Iddhru disse: «Cosimu, e ce suntu trentamila euro tra amici?» | Il forno. Trentamila. La banca disse no. Lui disse: «Cosimo, e cosa sono trentamila euro tra amici?» | Piano, senza guardarlo |
| `c2_00_09_zio_cosimo` | Zio Cosimo | Galatina | Tra amici suntu trentamila euro. Cchiùi le luminarie. | Tra amici sono trentamila euro. Più le luminarie. | Caldo, minimizza, svia sul cibo |
| `c2_00_10_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio! Trasi, trasi. Lu pasticciottu l'ài purtatu? | Uccio! Entra, entra. Il pasticciotto l'hai portato? | Gli va incontro, mani aperte |
| `c2_00_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Normale. Con lo zucchero. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_12_ottavio_scrascia` | Ottavio Scrascia | Lecce | Bravu. Tieni curaggiu. Roccu, pigghialu tie, ca ièu nu pozzu. | Bravo. Hai coraggio. Rocco, prendilo tu, che io non posso. | Ride davvero |
| `c2_00_13_lu_scarpone` | Lu Scarpone | Lecce | Quistu ete quiddhru te la diretta? | Questo è quello della diretta? | Mastica, non gli toglie gli occhi di dosso |
| `c2_00_14_ottavio_scrascia` | Ottavio Scrascia | Lecce | La vetrina te zìuta l'ài vista? Nu me ringraziare. Tra cristiani se face. | La vetrina di tuo zio l'hai vista? Non ringraziarmi. Tra persone si fa. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gliel'hanno rotta i suoi. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_16_ottavio_scrascia` | Ottavio Scrascia | Lecce | Li mei? Lu ventu, Uccio. Ièu suntu quiddhru ca cunza. | I miei? Il vento, Uccio. Io sono quello che aggiusta. | Tranquillo, quasi offeso |
| `c2_00_17_ottavio_scrascia` | Ottavio Scrascia | Lecce | Zìuta me deve trentamila euro. Fatìa pe' mie finu a Santu Paulu, e la carta la strazzu. | Tuo zio mi deve trentamila euro. Lavora per me fino a San Paolo, e la carta la straccio. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E che lavoro è? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_19_ottavio_scrascia` | Ottavio Scrascia | Lecce | Osçe? Na busta. La porti a Lecce, a l'avvocatu Carrozzo. Pigghia la machina mia: cu la Pandora me faci fare brutta figura. | Oggi? Una busta. La porti a Lecce, dall'avvocato Carrozzo. Prendi la mia macchina: con la Pandora mi fai fare brutta figura. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00_20_lu_scarpone` | Lu Scarpone | Lecce | Ottà, ièu te quistu nu me fidu. | Ottavio, io di questo non mi fido. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_00_21_ottavio_scrascia` | Ottavio Scrascia | Lecce | Roccu nu se fida te nisciunu. Pe' quistu lu pacu. | Rocco non si fida di nessuno. Per questo lo pago. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00_22_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ma unu ca me face danni te fore, megghiu cu lu tegnu intra. | Ma uno che mi fa danni da fuori, meglio tenerlo dentro. | A Rocco, come se Uccio non ci fosse |
| `c2_00_23_ottavio_scrascia` | Ottavio Scrascia | Lecce | Spetta, ca te scriu. «De Paolis Antonio, nipote te Cosimu. Machina prestata.» | Aspetta, che ti scrivo. «De Paolis Antonio, nipote di Cosimo. Macchina prestata.» | Apre un libro grosso, nero, e scrive a penna |
| `c2_00_24_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scrive anche i prestiti? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_25_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ièu nu mprestu, Uccio. Ièu fazzu piacìri. E li piacìri se scrìvenu, ca la memoria te la gente ete curta. | Io non presto, Uccio. Io faccio favori. E i favori si scrivono, che la memoria della gente è corta. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00_26_gino` | Gino (al telefono) | Galatina | Uccio! T'ànu vistu cu la machina de Scrascia! Lu barbiere dice ca t'à pijatu a fatiare! | Uccio! Ti hanno visto con la macchina di Scrascia! Il barbiere dice che ti ha preso a lavorare! | Al telefono, tra l'invidia e la paura |
| `c2_00_27_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ete na busta, Gino. Una. | È una busta, Gino. Una. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_28_gino` | Gino (al telefono) | Galatina | Na busta, na busta... Puru iu aggiu ncignatu cu na schedina. | Una busta, una busta... Anch'io ho cominciato con una schedina. | Al telefono. La frase vera, buttata lì |
| `c2_00_29_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | La busta te lu cavalier Scrascia? Finalmente. Favorisca, favorisca. | La busta del cavalier Scrascia? Finalmente. Favorisca, favorisca. | Untuoso |
| `c2_00_30_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | E non si appoggi alla scrivania: ete nuce, l'à fatta lu falegname te lu Vescuvu. | E non si appoggi alla scrivania: è noce, l'ha fatta il falegname del Vescovo. | Comincia in italiano, gli scappa il dialetto |
| `c2_00_31_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | E mo' na firma cquài. Testimone. Na formalità. | E adesso una firma qui. Testimone. Una formalità. | Altezzoso, poi panico |
| `c2_00_32_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Testimone di cosa? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_33_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Te na compravendita. N'ulivetu a Cupirtinu. Lu venditore nu pote enire: è... impeditu. | Di una compravendita. Un uliveto a Copertino. Il venditore non può venire: è... impedito. | Cerca la parola |
| `c2_00_34_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E io cosa ho visto, di preciso? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_35_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Nienti. Pe' quistu la pacanu bonu: millecinquecentu euro pe' lu disturbu. | Niente. Per questo la pagano bene: millecinquecento euro per il disturbo. | Altezzoso, poi panico |
| `c2_00_36_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Dov'è che firmo? | — | Dopo una pausa. Non scherza |
| `c2_00_37_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bravu, Uccio. Vidi? Nu minutu. La machina tienila finu a crai. | Bravo, Uccio. Vedi? Un minuto. La macchina tienila fino a domani. | Al telefono. Caldo |
| `c2_00_38_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Millecinquecento euro per una firma. A Torino erano due mesi di cuffie. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00_39_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Crai notte tegnu n'addhra cosa pe' tie. Cchiù facile ncora. | Domani notte ho un'altra cosa per te. Ancora più facile. | Al telefono |

#### `c2_00b_lu_cuntributu` — *Il vento ha un nome* (*Lu cuntributu*)

> Il secondo lavoro è ancora più facile: riscuotere il «contributo» per le luminarie, con la faccia buona. Una busta è di Don Mimmo, il meccanico. L'altra è di Gino.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_00b_01_lu_scarpone` | Lu Scarpone | Lecce | Turinese. Don Ottavio dice ca tieni la facce bona. Osçe la usi. | Torinese. Don Ottavio dice che hai la faccia buona. Oggi la usi. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_00b_02_lu_scarpone` | Lu Scarpone | Lecce | Doi putèi. Lu cuntributu pe' le luminarie. Tie tuzzi, saluti e pigghi la busta. | Due botteghe. Il contributo per le luminarie. Tu bussi, saluti e prendi la busta. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_00b_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E se uno non ce l'ha? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00b_04_lu_scarpone` | Lu Scarpone | Lecce | Tie nu faci nienti. Tie sinti quiddhru educatu. Pe' lu restu nc'ete lu ventu. | Tu non fai niente. Tu sei quello educato. Per il resto c'è il vento. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_00b_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E a me quanto viene? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00b_06_lu_scarpone` | Lu Scarpone | Lecce | Duecentu euro a putèa, pe' dire bongiornu. | Duecento euro a bottega, per dire buongiorno. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_00b_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A Torino per duecento euro dicevo buongiorno quattromila volte. | — | Fa il conto. Gli piace |
| `c2_00b_08_don_mimmo` | Don Mimmo | Galatina | Uccio De Paolis. Lu fiju de Pascali, cu la busta de Scrascia a manu. | Uccio De Paolis. Il figlio di Pasquale, con la busta di Scrascia in mano. | Si pulisce le mani con uno straccio, piano |
| `c2_00b_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ete pe' le luminarie, Don Mimmo. | È per le luminarie, Don Mimmo. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00b_10_don_mimmo` | Don Mimmo | Galatina | Tè. Cùntali, ca iu de tie nu me fidu. Sìrata intra a st'officina nu trasìa cu la manu stesa. | Tieni. Contali, che io di te non mi fido. Tuo padre in quest'officina non entrava con la mano tesa. | Appassionato di motori, parla dei pezzi come di persone |
| `c2_00b_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Bona sciurnata, Don Mimmo. | Buona giornata, Don Mimmo. | Non conta. Esce in fretta |
| `c2_00b_12_gino` | Gino | Galatina | Uccio! Lu cafè ete pacatu! ...Pecché tieni quiddhra facce? | Uccio! Il caffè è offerto! ...Perché hai quella faccia? | Forte, allegro, una frase vera di passaggio |
| `c2_00b_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino. Suntu vinutu pe' lu cuntributu. | Gino. Sono venuto per il contributo. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00b_14_gino` | Gino | Galatina | Tie? ...Mena, Uccio. Stu mese nu li tegnu: li virtualini, lu sai. Dìcili ca li portu sabatu. | Tu? ...Dai, Uccio. Questo mese non li ho: i virtualini, lo sai. Digli che li porto sabato. | Forte, allegro, una frase vera di passaggio |
| `c2_00b_15_gino` | Gino | Galatina | Sinti tie, no? Tra nui se pote. | Sei tu, no? Tra noi si può. | Forte, allegro, una frase vera di passaggio |
| `c2_00b_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Fore nc'ete doi carusi cu la mazza, Gino. Nu su' cu mie. Ma su' vinuti cu mie. | Fuori ci sono due ragazzi con la mazza, Gino. Non sono con me. Ma sono venuti con me. | È la cosa più onesta che riesce a dire |
| `c2_00b_17_gino` | Gino | Galatina | ...Pija la cascia. Nc'è l'incassu de la briscula. | ...Prendi la cassa. C'è l'incasso della briscola. | Non lo guarda |
| `c2_00b_18_gino` | Gino | Galatina | Lu ventu, dicìamu sempre. Mo' lu ventu tene nu nome, e me deve puru tre cafè. | Il vento, dicevamo sempre. Adesso il vento ha un nome, e mi deve pure tre caffè. | Forte, allegro, una frase vera di passaggio |
| `c2_00b_19_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio! Doi buste su doi. Roccu ne porta una su tre, e l'addhre doi le porta rutte. | Uccio! Due buste su due. Rocco ne porta una su tre, e le altre due le porta rotte. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00b_20_ottavio_scrascia` | Ottavio Scrascia | Lecce | Vidi? A tie la gente te apre. Ete nu donu. | Vedi? A te la gente apre. È un dono. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00b_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Uno era un amico mio. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_00b_22_ottavio_scrascia` | Ottavio Scrascia | Lecce | Megghiu. L'amici pàcanu prima. | Meglio. Gli amici pagano prima. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00b_23_ottavio_scrascia` | Ottavio Scrascia | Lecce | Quattrucentu euro. E te scriu: «De Paolis. Educatu.» | Quattrocento euro. E ti scrivo: «De Paolis. Educato.» | Apre il libro nero e scrive, senza fretta |
| `c2_00b_24_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Stamattina il barbiere non mi ha fatto pagare. | — | Piano. Non sa se gli piace |
| `c2_00b_25_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ete lu rispettu, Uccio. A Turinu quantu te custava? | È il rispetto, Uccio. A Torino quanto ti costava? | Cortese, caldo; più è pericoloso più parla piano |
| `c2_00b_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Diciotto euro. E parlava pure. | — | Spiritoso, autoironico; si ferma nei momenti veri |

#### `c2_01_guglia` — *La notte dei diavoli* (*La notte de li diauli*)

> Il secondo incarico: a mezzanotte, sotto la Guglia di Soleto, «convincere» una giornalista di Radio Grecìa a smettere di fare domande. Ma Lu Scarpone non si fida, e ha mandato anche qualcun altro.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_01_01_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio! Puntuale. Me piace. Li turinesi suntu puntuali: ete l'unica cosa bona ca tiniti. | Uccio! Puntuale. Mi piace. I torinesi sono puntuali: è l'unica cosa buona che avete. | Al telefono. Allegro |
| `c2_01_02_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Mo' rria na carusa te na radio. Face troppe dumande. Spiègali ca le dumande fannu male a la salute. | Adesso arriva una ragazza di una radio. Fa troppe domande. Spiegale che le domande fanno male alla salute. | Al telefono |
| `c2_01_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Alla salute di chi? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_04_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | A la soa. La mia è già rovinata te lu diabete. | Alla sua. La mia è già rovinata dal diabete. | Al telefono |
| `c2_01_05_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | E nu la tuccare, eh. Nui simu gente perbene. Pe' le cose brutte nc'ete l'addhri. | E non toccarla, eh. Noi siamo gente perbene. Per le cose brutte ci sono gli altri. | Al telefono. Più piano |
| `c2_01_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quali altri? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_07_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bonanotte, Uccio. | Buonanotte, Uccio. | Al telefono. Riattacca |
| `c2_01_08_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tu sei il nuovo di Scrascia? Quello del matrimonio. Ti ho visto: correvi come una gallina col registro in mano. | — | Arriva veloce, per niente spaventata |
| `c2_01_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Era una corsa tattica. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_10_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Due milioni di visualizzazioni. Io con la radio ne faccio trecento. Quattrocento se accendono la casa di riposo. | — | Rapida, pratica, impaziente |
| `c2_01_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Senti, mi hanno mandato a spaventarti. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_12_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E spaventami. Ho tre minuti, poi chiudo il pezzo su quel ladro di Malafronte. | — | Rapida, pratica, impaziente |
| `c2_01_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Bu. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_14_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | La Guglia l'hanno alzata i diavoli in una notte, dicono. Il parco solare di Scrascia uguale: permessi firmati di domenica, alle quattro di mattina. | — | Rapida, pratica, impaziente |
| `c2_01_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Va bene, ho fatto il mio lavoro. Torno a dormire. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_16_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tu sì. Quelli dietro di te, invece, non sono venuti a dire «bu». | — | Calma, guarda oltre la spalla di Uccio |
| `c2_01_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nel cruscotto della macchina di Scrascia c'è una pistola. Stamattina l'ho presa per un accendino. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Destra! L'altra destra! | — | Rapida, pratica, impaziente |
| `c2_01_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | C'è una destra sola! | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E tu hai preso l'altra! | — | Rapida, pratica, impaziente |
| `c2_01_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci cazzu eranu quiddhri? | Chi cazzo erano quelli? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Gente di Lu Scarpone. Raccoglie voti per Scrascia. Un pieno di benzina, una preferenza. | — | Rapida, pratica, impaziente |
| `c2_01_23_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scrascia manda me a dire «bu» e loro a sparare. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_24_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tu sei quello presentabile. Benvenuto in azienda. | — | Rapida, pratica, impaziente |
| `c2_01_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A Torino almeno avevo un contratto. | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_26_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Qui ti licenziano con la pala. | — | Rapida, pratica, impaziente |
| `c2_01_27_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ninetta. Quei tre sotto la Guglia non si rialzano. Un mese fa vendevo contratti della luce. | — | Guarda la strada. Non è una battuta |
| `c2_01_28_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Hanno sparato prima loro. Ricordatelo, perché da domani te lo chiederai tutte le notti. | — | Rapida, pratica, impaziente |
| `c2_01_29_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio. M'ànu dittu ca nc'è statu muvimentu sutta la Guglia. | Uccio. Mi hanno detto che c'è stato movimento sotto la Guglia. | Al telefono. Calmo, troppo |
| `c2_01_30_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | I suoi mi hanno sparato addosso. Mi sono difeso. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_31_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Li mei? Roccu, sarà. È troppu zelante. Li cuntu ièu. E la carusa? | I miei? Rocco, sarà. È troppo zelante. Gli parlo io. E la ragazza? | Al telefono |
| `c2_01_32_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Spaventata. | — | Guarda Ninetta |
| `c2_01_33_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bravu. E la pistola te lu cruscottu tienila. Ormai tene cchiù impronte toi ca mei. Bonanotte. | Bravo. E la pistola del cruscotto tienila. Ormai ha più impronte tue che mie. Buonanotte. | Al telefono. Come un regalo. Riattacca |
| `c2_01_34_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Spaventata. Io. | — | Rapida, pratica, impaziente |
| `c2_01_35_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lui paga millecinquecento a busta. Tu cosa offri? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_36_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Niente. Però non ti sparo. | — | Rapida, pratica, impaziente |
| `c2_01_37_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Resta dentro, Uccio. Mi servono occhi da Scrascia. | — | Rapida, pratica, impaziente |
| `c2_01_38_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Due stipendi? | — | Asciutto; ironico solo quando è a disagio |
| `c2_01_39_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uno. E non è il mio. | — | Già se ne va |

#### `c2_02_pizzica` — *Tarantate a gettone* (*Pizzica e tamburrieddhri*)

> Domani Scrascia porta la festa di Melpignano in TV e ha messo Uccio a trovare le comparse: tarantate a cinquanta euro e il pranzo. Stasera la piazza è vuota: a un tavolo sotto il convento Lu Scarpone compra voti con i pieni di benzina e segna tutto su un quaderno. Ninetta lo vuole fotografato, senza che lui se ne accorga.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_02_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Allora, capo delle comparse. Com'è la squadra? | — | Rapida, pratica, impaziente |
| `c2_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Dodici tarantate. Cinquanta euro e il pranzo. Tre sono Erasmus di Valencia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Una mi ha chiesto se il ragno lo danno loro o se deve portarselo da casa. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Mia nonna la ballava scalza, tre giorni di fila. Domani c'è il televoto. | — | Amara |
| `c2_02_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Lu Scarpone è al tavolo sotto il convento. Ha un quaderno: nomi, voti, pieni di benzina. | — | Rapida, pratica, impaziente |
| `c2_02_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Non rubarlo. Fotografalo. Se sparisce il quaderno, sparisci anche tu. | — | Rapida, pratica, impaziente |
| `c2_02_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Alle dieci Scrascia lo chiama, tutte le sere. E lui col capo davanti alla gente non parla: si alza. | — | Rapida, pratica, impaziente |
| `c2_02_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E io quanto tempo ho? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_09_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Una telefonata. | — | Rapida, pratica, impaziente |
| `c2_02_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Perché lo chiamano Scarpone? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_11_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Guardagli i piedi e lo capisci. | — | Rapida, pratica, impaziente |
| `c2_02_12_lu_scarpone` | Lu Scarpone | Lecce | Lu turinese. Le tarantate toi abbàllanu fore tiempu. | Il torinese. Le tue tarantate ballano fuori tempo. | Senza alzare gli occhi dal quaderno |
| `c2_02_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tre sono di Valencia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_14_lu_scarpone` | Lu Scarpone | Lecce | Na preferenza: nu pienu. Doi preferenze: pienu e lavaggiu. Tre: te portu la bombola a casa e te la ttaccu puru. | Una preferenza: un pieno. Due preferenze: pieno e lavaggio. Tre: ti porto la bombola a casa e te la attacco pure. | Recita il listino a memoria, da imbonitore |
| `c2_02_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Beddhru stu quadernu. | Bello questo quaderno. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_16_lu_scarpone` | Lu Scarpone | Lecce | Quistu? Ete la Bibbia te lu paese, carusu. Ci nu stae cquài intra, nu vota. E ci nu vota, nu mangia. | Questo? È la Bibbia del paese, ragazzo. Chi non sta qui dentro non vota. E chi non vota non mangia. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_02_17_lu_scarpone` | Lu Scarpone | Lecce | ...Ma tie pecché lu sta guardi? | ...Ma tu perché lo stai guardando? | Sospettoso di colpo |
| `c2_02_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mi piace la calligrafia. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_19_lu_scarpone` | Lu Scarpone | Lecce | La calligrafia. | La calligrafia. | Lo fissa a lungo |
| `c2_02_20_lu_scarpone` | Lu Scarpone | Lecce | Don Ottà. Sine, sine. ...Tie nu tuccare nienti. | Don Ottà. Sì, sì. ...Tu non toccare niente. | Gli squilla il telefono: si alza e si allontana per parlare, il quaderno resta sul tavolo |
| `c2_02_21_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Trecentoquaranta nomi. Mezzo consiglio comunale. Due sagrestani. Un vigile. E uno che ha venduto il voto per una ruota di scorta. | — | Sfoglia, incredula |
| `c2_02_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | ...E tua zia Filomena di Noha. | — | Rapida, pratica, impaziente |
| `c2_02_23_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Zia Filomena?! Pe' nu pienu? Nu tene mancu la patente! | Zia Filomena?! Per un pieno? Non ha neanche la patente! | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_24_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Per una bombola del gas. | — | Rapida, pratica, impaziente |
| `c2_02_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mi aveva detto che votava per «quello bello». | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_26_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E chi era quello bello? | — | Rapida, pratica, impaziente |
| `c2_02_27_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Malafronte. | — | Asciutto; ironico solo quando è a disagio |
| `c2_02_28_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tua zia ha dei gusti di merda. | — | Rapida, pratica, impaziente |

#### `c2_02b_radio_pirata` — *Radio libera* (*La voce de la Grecìa*)

> Il ripetitore di Radio Grecìa è stato sabotato. Riaccendilo sotto la Guglia e difendi Ninetta mentre legge in diretta i nomi del quaderno. Col casco in testa: nessuno deve riconoscerti.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_02b_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Hanno tagliato il cavo del ripetitore sotto la Guglia. Stasera leggo i nomi in diretta, o domani quel quaderno cambia pagine. | — | Rapida, pratica, impaziente |
| `c2_02b_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quanti ascoltatori? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_03_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Trecento. Quattrocento con la casa di riposo. E la casa di riposo vota compatta. | — | Rapida, pratica, impaziente |
| `c2_02b_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Prendi l'Alfa e vola. E mettiti questo. | — | Rapida, pratica, impaziente |
| `c2_02b_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Un casco. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Di mio nonno. Se ti riconoscono, sei morto tu ed è morta la mia fonte. | — | Rapida, pratica, impaziente |
| `c2_02b_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | È un casco da Ape. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_08_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Mio nonno era prudente. | — | Rapida, pratica, impaziente |
| `c2_02b_09_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, una cosa. Non toccare l'autoradio dell'Alfa. | — | Al telefono. Rapida, pratica, impaziente |
| `c2_02b_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Perché? | — | Sospettoso, breve |
| `c2_02b_11_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | È sintonizzata su Radio Norma. Se la cambi, il proprietario se ne accorge. | — | Al telefono. Rapida, pratica, impaziente |
| `c2_02b_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E chi è il proprietario? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_13_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | ...Guida, Uccio. | — | Al telefono. Chiude subito |
| `c2_02b_14_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Buonasera Grecìa. Stasera niente musica. Stasera leggiamo nomi. | — | Voce da radio, calda e lentissima |
| `c2_02b_15_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Chi ha venduto il voto per un pieno, si metta comodo. Chi l'ha venduto per una bombola, pure. Chi l'ha venduto per una ruota di scorta: vergognati, Ntoni. | — | Rapida, pratica, impaziente |
| `c2_02b_16_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Primo nome: assessore Malafronte. Lui non ha venduto niente. Lui comprava. | — | Rapida, pratica, impaziente |
| `c2_02b_17_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uccio... è uscita l'agenzia. Il Prefetto ha sospeso il consiglio comunale di Galatina. Infiltrazioni! | — | Rapida, pratica, impaziente |
| `c2_02b_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sospeso tipo... finito? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_19_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Tipo che lo sciolgono. Diciotto mesi di commissaria da Roma, poi si rivota. | — | Rapida, pratica, impaziente |
| `c2_02b_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E Scrascia? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_21_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Ha già mandato un comunicato: «Piena fiducia nella magistratura». E ha offerto il rinfresco alla commissaria. | — | Rapida, pratica, impaziente |
| `c2_02b_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Pasticciotti? | — | Asciutto; ironico solo quando è a disagio |
| `c2_02b_23_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Senza zucchero. Ha il diabete, lo stronzo. | — | Rapida, pratica, impaziente |
| `c2_02b_24_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E il parco solare? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_25_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Va avanti. Senza consiglio firma il dirigente. Che è il cognato di Carrozzo. | — | Rapida, pratica, impaziente |
| `c2_02b_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quindi abbiamo sciolto un Comune e non è cambiato niente. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_27_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | È cambiato che i nomi adesso li sanno tutti. Ma erano i nomi di chi vende. Chi compra è uno solo. | — | Rapida, pratica, impaziente |
| `c2_02b_28_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lui ha un libro. Grosso, nero. Ci scrive i favori, a penna. Ci ha scritto anche me, due volte. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_29_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | ...E dove lo tiene? | — | Smette di fare altro |
| `c2_02b_30_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Non alla masseria. Quando ha finito di scrivere lo ha dato a Scarpone, e Scarpone è uscito. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_31_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Adesso Scarpone cerca chi ha letto il suo quaderno. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02b_32_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Cerca uno con un casco da Ape. | — | Rapida, pratica, impaziente |
| `c2_02b_33_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Cerca uno a cui piaceva la calligrafia. | — | Non ride |

#### `c2_03_cava` — *Materiale inerte* (*Petra e veleni*)

> Due giorni dopo il quaderno, Scrascia manda Uccio da solo, di notte, alla cava di pietra con un carico di «materiale inerte». È una prova, o una trappola. Sotto il futuro parco solare si interra qualcosa che di inerte non ha niente.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_03_01_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Uccio, fìgghiu miu. Na fatìa facile facile. Nu caricu te materiale inerte a la cava. Stanotte. | Uccio, figlio mio. Un lavoro facile facile. Un carico di materiale inerte alla cava. Stanotte. | Al telefono. Affettuoso |
| `c2_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Inerte tipo? | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_03_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Terra, Uccio. Petre. Cose ca nu se mòvenu. Comu lu Comune te Galatina, prima ca lu scioglìanu. | Terra, Uccio. Pietre. Cose che non si muovono. Come il Comune di Galatina, prima che lo sciogliessero. | Al telefono |
| `c2_03_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E pecché de notte? | E perché di notte? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_05_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Pe' rispettu te la gente ca dorme. Ièu tegnu nu core, Uccio. Malatu, ma lu tegnu. | Per rispetto della gente che dorme. Io ho un cuore, Uccio. Malato, ma ce l'ho. | Al telefono |
| `c2_03_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Materiale inerte. Alle quattro e mezza di notte. | — | Rapida, pratica, impaziente |
| `c2_03_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ha detto che è terra. Per rispetto della gente che dorme. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_08_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E i ragazzi che caricano, li hai visti? | — | Rapida, pratica, impaziente |
| `c2_03_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Con le maschere antigas. Ho pensato che fosse per la polvere. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_10_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Uccio. Sei scemo o ci fai? | — | Rapida, pratica, impaziente |
| `c2_03_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Un po' e un po'. Dipende dall'orario. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_12_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Due giorni dopo il quaderno ti manda da solo in una cava. Non ci andare. | — | Rapida, pratica, impaziente |
| `c2_03_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Se non ci vado, lo sa di sicuro. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mi porto il fucile da caccia di mio nonno. Lo zio lo tiene dietro il forno, per i ladri di olive. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_15_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E la sai usare? | — | Rapida, pratica, impaziente |
| `c2_03_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Andavo a tordi con lui, a dodici anni. Non ne ho mai preso uno. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_17_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | I tordi volano. Tu, se è quello che penso, porta via tutto: furgone e carico. | — | Rapida, pratica, impaziente |
| `c2_03_18_radio_norma` | Radio Norma | Italiano (speaker notturno) | Radio Norma, la radio che ti tiene sveglio. Sono le quattro e trentuno. | — | Speaker notturno, voce impastata |
| `c2_03_19_radio_norma` | Radio Norma | Italiano (speaker notturno) | Se sei sveglio a quest'ora, o sei fornaio, o stai facendo qualcosa che non devi. Ciao, fornaio. | — | Voce impastata, battute da radio di notte |
| `c2_03_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Fornaio. Diciamo fornaio. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_21_lu_scarpone` | Lu Scarpone (al telefono) | Lecce | Turinese. Sinti rrivatu. Scrascia dicìa: nu ene. Ièu dicìa: ene. | Torinese. Sei arrivato. Scrascia diceva: non viene. Io dicevo: viene. | Al telefono. Soddisfatto, piano |
| `c2_03_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ho portato la terra. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_23_lu_scarpone` | Lu Scarpone (al telefono) | Lecce | Bravu. Mo' li carusi te la mìntenu te subra. | Bravo. Adesso i ragazzi te la mettono sopra. | Al telefono |
| `c2_03_24_lu_scarpone` | Lu Scarpone (al telefono) | Lecce | La calligrafia, eh? | La calligrafia, eh? | Al telefono. Riattacca |
| `c2_03_25_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Fusti. Amianto, oli esausti, roba d'ospedale. Li interrano sotto il parco solare. Figli di puttana. | — | Con la torcia, furiosa |
| `c2_03_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Energia pulita sopra. | — | Asciutto; ironico solo quando è a disagio |
| `c2_03_27_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Veleno sotto. | — | Rapida, pratica, impaziente |
| `c2_03_28_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scarpone mi aspettava. Lo sanno. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_29_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Benvenuto dalla parte sbagliata. Si sta stretti. | — | Rapida, pratica, impaziente |
| `c2_03_30_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Io ho uno zio con una vetrina nuova, Ninetta. | — | Serio. Nessuna battuta |
| `c2_03_31_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | ...Lo so. | — | Pausa. Non ha una risposta |

#### `c2_04_la_ronda` — *La ronda* (*La ronda de notte*)

> Scrascia sa dove abita lo zio. Alle tre di notte una raffica contro il camioncino, sotto la finestra della nonna. I carabinieri scriveranno «ignoti»: stanotte la ronda la fa Uccio, col fucile da caccia del nonno.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_04_01_zio_cosimo` | Zio Cosimo | Galatina | Vinti corpi, Uccio. L'aggiu cuntati de sutta a lu liettu. | Venti colpi, Uccio. Li ho contati da sotto il letto. | In pigiama, in mezzo alla strada |
| `c2_04_02_zio_cosimo` | Zio Cosimo | Galatina | Lu camioncinu pare nu sculapasta. E la nonna stìa a la finestra. | Il camioncino sembra uno scolapasta. E la nonna era alla finestra. | Caldo, minimizza, svia sul cibo |
| `c2_04_03_nonna_tetta` | Nonna Tetta | Galatina | Stìa a la finestra e l'aggiu visti. Eranu tre, cu nu furgone jancu. Su' sciuti pe' la strata vecchia de l'ulivetu. | Ero alla finestra e li ho visti. Erano tre, con un furgone bianco. Sono andati per la strada vecchia dell'uliveto. | Calma. Ne ha viste |
| `c2_04_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Chiamamu li carabinieri. | Chiamiamo i carabinieri. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_05_zio_cosimo` | Zio Cosimo | Galatina | Ènenu, scrìvenu «ignoti» e se ne vannu. A Cutrufianu n'ànu scippati centuvinti arberi de ulie, e ncora stannu scrivendu. | Vengono, scrivono «ignoti» e se ne vanno. A Cutrofiano hanno sradicato centoventi ulivi, e stanno ancora scrivendo. | Caldo, minimizza, svia sul cibo |
| `c2_04_06_zio_cosimo` | Zio Cosimo | Galatina | De tandu li cristiani fannu la ronda de notte. Stanotte tocca a nui. Pija lu fucile de lu nonnu. | Da allora la gente fa la ronda di notte. Stanotte tocca a noi. Prendi il fucile del nonno. | Caldo, minimizza, svia sul cibo |
| `c2_04_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu, tie resti cu la nonna. Vau iu. | Zio, tu resti con la nonna. Vado io. | Non scherza |
| `c2_04_08_nonna_tetta` | Nonna Tetta | Galatina | Uccio. A li turdi sparavi cu l'occhi chiusi. Stanotte tienili aperti. | Uccio. Ai tordi sparavi con gli occhi chiusi. Stanotte tienili aperti. | Lenta, ordini brevi, ricordi come risposte |
| `c2_04_09_uomo_di_scrascia` | Uomo di Scrascia | Lecce | Oh, lu turinese! Cu la Vespa e la scupetta te lu nonnu! Ci sinti, lu guardianu te li arberi muerti? | Oh, il torinese! Con la Vespa e lo schioppo del nonno! Chi sei, il guardiano degli alberi morti? | Ride. Ha una mitraglietta |
| `c2_04_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Avete sparato sotto la finestra di mia nonna. Ha novant'anni e vi ha contati. | — | Italiano. Piano |
| `c2_04_11_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, sono le quattro. Chi è morto? | — | Al telefono. Rapida, pratica, impaziente |
| `c2_04_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il camioncino dello zio. Venti colpi. E nel casolare dell'uliveto tengono un borsone di armi. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_13_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Portalo ai carabinieri. Adesso. | — | Al telefono. Rapida, pratica, impaziente |
| `c2_04_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E gli dico che l'ho trovato come? Sparando con un fucile che nessuno denuncia dal Sessantotto? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_15_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Allora lascialo dov'è. | — | Al telefono. Rapida, pratica, impaziente |
| `c2_04_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Così tornano a prenderlo, e ripassano da casa. Lo tengo io. Lo porto quando ho da portare tutto il resto. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_17_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio. Una settimana fa gli dicevi «bu». | — | Al telefono. Rapida, pratica, impaziente |
| `c2_04_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Una settimana fa non sparavano dove dorme mia nonna. | — | Serio. Chiude lui |

### Capitolo 3 — Lecce e Copertino

#### `c3_01_barocco` — *Barocco e carte bollate* (*Carte e barocco*)

> Dopo la raffica sotto casa, Uccio vuole sapere cosa ha firmato nello studio dell'Avv. Carrozzo, a Lecce. Lì dentro ci sono gli atti con cui Scrascia compra gli uliveti secchi. Rubali e scappa per i vicoli del barocco.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_01_01_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lo studio è lì sopra. Gli ho portato una busta, e ho firmato da testimone per un uliveto a Copertino. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_02_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E me lo dici adesso? | — | Rapida, pratica, impaziente |
| `c3_01_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Te lo dico adesso che hanno sparato sotto casa di mia nonna. Voglio sapere cosa ho firmato. | — | Serio. L'ha deciso lui |
| `c3_01_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Carrozzo. Avvocato, consulente, mediatore. E cugino di un sottosegretario, dice lui. Il sottosegretario dice di no. | — | Rapida, pratica, impaziente |
| `c3_01_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Compra uliveti secchi a mille euro l'ettaro e li rivende a Scrascia a duecentomila. Gli atti stanno lì dentro. | — | Rapida, pratica, impaziente |
| `c3_01_06_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | All'una chiude per pranzo. Un avvocato leccese non salta il pranzo neanche se gli brucia lo studio. | — | Rapida, pratica, impaziente |
| `c3_01_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E se oggi è a dieta? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_08_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Allora è morto. Controlla che non sia lui. | — | Rapida, pratica, impaziente |
| `c3_01_09_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Ohè! Cce faci cu quiddhre carte? Latru, mascalzone e screanzatu! | Ehi! Che fai con quelle carte? Ladro, mascalzone e screanzato! | Altezzoso, poi panico |
| `c3_01_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La credevo a pranzo, avvocato. | — | Asciutto; ironico solo quando è a disagio |
| `c3_01_11_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Aggiu turnatu pe' lu pasticciottu ca m'aggiu scurdatu! ...Ma tie sinti lu testimone! Quiddhru te la busta! | Sono tornato per il pasticciotto che avevo dimenticato! ...Ma tu sei il testimone! Quello della busta! | Lo riconosce a metà frase |
| `c3_01_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ho cambiato lavoro. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_13_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Mo' chiamu li carabinieri... No. Megghiu te no. Carusi! Cquài! Scupàtelu! | Ora chiamo i carabinieri... No. Meglio di no. Ragazzi! Qua! Spazzatelo via! | Altezzoso, poi panico |
| `c3_01_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mi hanno sparato sotto Porta Napoli. All'una, in mezzo ai turisti. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_15_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | A Lecce all'una stanno tutti a tavola. Vedrai che non ha visto niente nessuno. | — | Rapida, pratica, impaziente |
| `c3_01_16_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Ho messo gli atti accanto al registro di Padre Vito. Guarda le firme: questo venditore è morto nel 2019. Questo nel 2021. | — | Rapida, pratica, impaziente |
| `c3_01_17_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E questo non risulta nemmeno nato. | — | Rapida, pratica, impaziente |
| `c3_01_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Un uliveto venduto da uno mai nato. Che talento, cazzo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_19_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Scrascia compra la terra dai morti, Uccio. | — | Rapida, pratica, impaziente |
| `c3_01_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Certo. Sono gli unici che non gli dicono mai di no. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_21_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | E questo. Uliveto a Copertino. Venditore deceduto nel 2023. Atto firmato il mese scorso. | — | Rapida, pratica, impaziente |
| `c3_01_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Testimone: De Paolis Antonio. | — | Alza gli occhi dal foglio |
| `c3_01_23_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Era una formalità. | — | Piano |
| `c3_01_24_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | È sempre una formalità. | — | Senza cattiveria. È peggio |

#### `c3_02_il_prestanome` — *Il morto che cammina* (*Lu muertu ca camina*)

> Don Totò, contadino di Copertino, è vivo, ma per l'anagrafe è morto da tre anni: così Carrozzo ha venduto la sua terra, con la firma di Uccio come testimone. Ora i sicari vogliono mettere in pari il certificato. Portalo al Castello di Copertino. E diglielo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_02_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Don Totò, contadino di Copertino. Il venditore del tuo atto. Morto nel 2023, dicono le carte. | — | Rapida, pratica, impaziente |
| `c3_02_02_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Stamattina ha chiamato in radio per lamentarsi della grandine. | — | Rapida, pratica, impaziente |
| `c3_02_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Un morto che si lamenta della grandine. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_04_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | È un contadino. Si lamentano della grandine anche da morti. | — | Rapida, pratica, impaziente |
| `c3_02_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Si nasconde nella bottega della cartapesta. Gli uomini di Carrozzo vogliono rendere vero il certificato. | — | Rapida, pratica, impaziente |
| `c3_02_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci vado io. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Lo so che ci vai tu. Hai firmato tu. | — | Rapida, pratica, impaziente |
| `c3_02_08_don_tot` | Don Totò | Copertino (Arneo) | Tie sinti quiddhru de la radio? Iu suntu muertu de tre anni. Pe' lu Comune. | Tu sei quello della radio? Io sono morto da tre anni. Per il Comune. | Stanco, dignitoso |
| `c3_02_09_don_tot` | Don Totò | Copertino (Arneo) | Nu me rriva la pensione, nu pozzu vindere l'ulive, nu pozzu votare. Sulu le bollette me rrìvanu. | Non mi arriva la pensione, non posso vendere le olive, non posso votare. Solo le bollette mi arrivano. | Anziano incredulo, quasi divertito |
| `c3_02_10_don_tot` | Don Totò | Copertino (Arneo) | E moi quisti òlenu cu lu fazzu daveru. | E ora questi vogliono che lo faccia davvero. | Dignitoso, stanco, amaro |
| `c3_02_11_don_tot` | Don Totò | Copertino (Arneo) | Va chianu, vagnone. | Vai piano, ragazzo. | Anziano incredulo, quasi divertito |
| `c3_02_12_don_tot` | Don Totò | Copertino (Arneo) | Trent'anni aggiu zappatu quiddhra terra. E nu mèticu ca nu aggiu mai vistu me l'à luata cu na firma. | Trent'anni ho zappato quella terra. E un medico che non ho mai visto me l'ha tolta con una firma. | Dignitoso, stanco, amaro |
| `c3_02_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Le firme suntu doi, Don Totò. | ...Le firme sono due, Don Totò. | Guarda la strada. Gli costa |
| `c3_02_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu mèticu. E lu testimone. Lu testimone suntu iu. | Il medico. E il testimone. Il testimone sono io. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_15_don_tot` | Don Totò | Copertino (Arneo) | ... | — | Silenzio lungo. Guarda fuori dal finestrino |
| `c3_02_16_don_tot` | Don Totò | Copertino (Arneo) | Quantu t'ànu datu? | Quanto ti hanno dato? | Dignitoso, stanco, amaro |
| `c3_02_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Millecinquecentu. | Millecinquecento. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_18_don_tot` | Don Totò | Copertino (Arneo) | Trent'anni de zappa. Millecinquecentu euro. | Trent'anni di zappa. Millecinquecento euro. | Fa il conto, senza rabbia |
| `c3_02_19_don_tot` | Don Totò | Copertino (Arneo) | Camina. | Guida. | Non lo guarda più |
| `c3_02_20_don_tot` | Don Totò | Copertino (Arneo) | Lu Comune m'à fattu muertu, e moi lu Comune nu nc'è cchiùi. Ci me face turnare vivu? | Il Comune mi ha fatto morto, e ora il Comune non c'è più. Chi mi fa tornare vivo? | Anziano incredulo, quasi divertito |
| `c3_02_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Una commissaria da Roma. Servono tre moduli e una marca da bollo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_22_don_tot` | Don Totò | Copertino (Arneo) | Quannu tornu vivu, ne cuntamu. Iu e tie. | Quando torno vivo, ne parliamo. Io e te. | Scende senza salutare |

#### `c3_03_vendetta_ragno` — *La vendetta del Ragno* (*La vendetta de lu Ragnu*)

> Scrascia sa chi gli ha rubato gli atti e manda i suoi in Piazza San Pietro. Mentre Uccio tiene la piazza, qualcuno passa dal retro della pasticceria. Poi Scrascia telefona, e parla di tuo padre.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_03_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Ànu telefunatu. Stanotte ènenu a la putéa. Dìcenu ca è pe' tie. | Uccio! Hanno telefonato. Stanotte vengono in bottega. Dicono che è per te. | Agitato, col grembiule |
| `c3_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci à telefunatu? | Chi ha telefonato? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_03_03_zio_cosimo` | Zio Cosimo | Galatina | Nu nùmeru privatu. Ma tenìa na voce gentile. Quiddhri gentili suntu li peggiori. | Un numero privato. Ma aveva una voce gentile. Quelli gentili sono i peggiori. | Caldo, minimizza, svia sul cibo |
| `c3_03_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Zio, chiùditi intra e nu te mòvere. | Zio, chiuditi dentro e non muoverti. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_03_05_zio_cosimo` | Zio Cosimo | Galatina | E la crema? Aggiu la crema sul focu! | E la crema? Ho la crema sul fuoco! | Caldo, minimizza, svia sul cibo |
| `c3_03_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Zio, cazzu, la crema! | Zio, cazzo, la crema! | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_03_07_zio_cosimo` | Zio Cosimo | Galatina | Mena, va bonu, va bonu. Stutu lu focu. ...Quisti me fannu perdere puru la crema. | Ma dai, va bene, va bene. Spengo il fuoco. ...Questi mi fanno perdere pure la crema. | Caldo, minimizza, svia sul cibo |
| `c3_03_08_esattore_giovane` | Esattore giovane | Lecce | Pinu! Ete lu stendinu! Lu stendinu è turnatu! | Pino! È lo stendino! Lo stendino è tornato! | Da lontano, gridando, quasi felice |
| `c3_03_09_esattore` | Esattore | Lecce | Ciccittu, statte cittu e spara! | Ciccittu, stai zitto e spara! | Falsa educazione, commenta i danni come il meteo |
| `c3_03_10_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Lu furnu! Nu me sparati a lu furnu, ca lu staju pacandu a rate! | Uccio! Il forno! Non sparatemi al forno, che lo sto pagando a rate! | Urla da dentro |
| `c3_03_11_zio_cosimo` | Zio Cosimo | Galatina | Suntu sanu, Uccio. Lu furnu no. | Sto bene, Uccio. Il forno no. | Seduto sul gradino, con la teglia in mano |
| `c3_03_12_zio_cosimo` | Zio Cosimo | Galatina | Quindici anni aggiu pacatu pe' quiddhru furnu, e moi me l'ànu brusciatu. E lu debitu resta: lu debitu nu bruscia mai. | Quindici anni ho pagato per quel forno, e ora me l'hanno bruciato. E il debito resta: il debito non brucia mai. | Caldo, minimizza, svia sul cibo |
| `c3_03_13_zio_cosimo` | Zio Cosimo | Galatina | Curnutu, vattutu e cacciatu de casa. | Cornuto, bastonato e cacciato di casa. | Caldo, minimizza, svia sul cibo |
| `c3_03_14_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bonasira, Uccio. Bella sirata, eh? Galatina te notte pare na cartulina. Cu nu picca te fumu. | Buonasera, Uccio. Bella serata, eh? Galatina di notte sembra una cartolina. Con un po' di fumo. | Al telefono. Dolce |
| `c3_03_15_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Sette carusi mei nu tòrnanu cchiù a casa. A le mamme aggiu dittu ca su' partuti pe' la Germania. | Sette ragazzi miei non tornano più a casa. Alle madri ho detto che sono partiti per la Germania. | Al telefono. Senza rabbia |
| `c3_03_16_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Stannu sutta a la cava, cu lu materiale inerte. Ièu nu te denunciu, Uccio. | Stanno sotto la cava, col materiale inerte. Io non ti denuncio, Uccio. | Al telefono |
| `c3_03_17_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Mo' tie sai te li fusti, e ièu sacciu te li muerti toi. | Adesso tu sai dei fusti, e io so dei tuoi morti. | Al telefono. È un favore, e lo scrive |
| `c3_03_18_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | T'aggiu datu fatìa, sordi, rispettu. E tie dai nu corpu a la utte e unu a lu tampagnu. | Ti ho dato lavoro, soldi, rispetto. E tu tieni il piede in due scarpe. | Al telefono. Più piano |
| `c3_03_19_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Lu nome tou stae scrittu a lu libru miu. E ièu li cunti li chiutu tutti. | Il tuo nome sta scritto nel mio libro. E io i conti li chiudo tutti. | Al telefono |
| `c3_03_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vafanculu, Scrascia. | Vaffanculo, Scrascia. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_03_21_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Comu sìrata. Iddhru puru mandava a fanculu. Poi disse no, e se ne scìu. | Come tuo padre. Anche lui mandava a quel paese. Poi disse no, e se ne andò. | Al telefono. Quasi con affetto |
| `c3_03_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sìrama? Ce cazzu c'entra sìrama? | Mio padre? Che cazzo c'entra mio padre? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_03_23_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Criti ca era nu santu? Dumanda a Caddhripuli, a Mesciu Ninu, pe' ci fatiava. Poi me dici ci sinti megghiu te mie. | Credi che fosse un santo? Chiedi a Gallipoli, a Mastro Nino, per chi lavorava. Poi mi dici se sei meglio di me. | Al telefono. È il colpo vero |
| `c3_03_24_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Saluti a zìuta. E dìcili ca lu furnu ci lu pacu ièu. Cu l'interessi. | Saluti a tuo zio. E digli che il forno glielo pago io. Con gli interessi. | Al telefono. Riattacca |
| `c3_03_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. Pe' ci fatiava sìrama? | Zio. Per chi lavorava mio padre? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_03_26_zio_cosimo` | Zio Cosimo | Galatina | ...S'à mpazzita la crema. | ...È impazzita la crema. | Si gira verso il forno. Non risponde |

### Capitolo 4 — Gallipoli e Porto Selvaggio

#### `c4_01_mesciu_ninu` — *Le bionde di Mesciu Ninu* (*Le bionde de Mesciu Ninu*)

> A Gallipoli Mesciu Ninu, ex contrabbandiere, conosceva il padre di Uccio. Prima di raccontare vuole il mercato del pesce libero dagli esattori di Scrascia, che ora affitta case vacanza a diciassette persone per volta.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_01_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tie sinti lu fiju de Pascali. | Tu sei il figlio di Pasquale. | Senza girarsi, aggiusta una rete |
| `c4_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Comu lu sapiti? | Come lo sa? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tieni la stessa faccia de cazzu ca facìa iddhru quannu nu li piacìa quarcosa. | Hai la stessa faccia di cazzo che faceva lui quando qualcosa non gli piaceva. | Secco, senza ridere |
| `c4_01_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tre anni intra a nu motoscafu, iu e iddhru. Cchiùi de nu matrimoniu. | Tre anni dentro un motoscafo, io e lui. Più di un matrimonio. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Te cuntu tuttu. Ma prima, nu piacìre. | Ti racconto tutto. Ma prima, un favore. | Poche parole, pause, ride delle cose gravi |
| `c4_01_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ovviamente. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_07_mesciu_ninu` | Mesciu Ninu | Gallipoli | A lu mercatu ci suntu l'esattori de Scrascia. Mo' affitta case a li turisti: diciassette milanesi intra na casa pe' nove. | Al mercato ci sono gli esattori di Scrascia. Ora affitta case ai turisti: diciassette milanesi in una casa per nove. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | E lu pizzu lu pàcanu li piscaturi. Pe' lu «decoro». | E il pizzo lo pagano i pescatori. Per il «decoro». | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E bui pecché nu li mmeniti fore de sulu? | E lei perché non li butta fuori da solo? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_10_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ci li mmenu fore iu, tòrnanu. Ci li mmeni fore tie, se ricòrdanu la faccia. Quiddhra faccia. | Se li caccio io, tornano. Se li cacci tu, si ricordano la faccia. Quella faccia. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01_11_mesciu_ninu` | Mesciu Ninu | Gallipoli | Bravu. Pari sìrata. Puru cu le mani. | Bravo. Sembri tuo padre. Anche con le mani. | Poche parole, pause, ride delle cose gravi |
| `c4_01_12_mesciu_ninu` | Mesciu Ninu | Gallipoli | Anni Novanta. Iu e Pascali purtavamu le bionde cu lu motoscafu. Pe' lu sire de Scrascia. | Anni Novanta. Io e Pasquale portavamo le sigarette col motoscafo. Per il padre di Scrascia. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sìrama facìa lu contrabbandieri?! E a mie nu me facìa rrubbare mancu le figurine! | Mio padre faceva il contrabbandiere?! E a me non faceva rubare neanche le figurine! | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_14_mesciu_ninu` | Mesciu Ninu | Gallipoli | Contrabbandiere ete na parola brutta. Nui facìamu... logistica. | Contrabbandiere è una parola brutta. Noi facevamo... logistica. | Serissimo |
| `c4_01_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Na notte lu vecchiu Scrascia ulìa cu purtamu armi, no sigarette. | Una notte il vecchio Scrascia voleva che portassimo armi, non sigarette. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01_16_mesciu_ninu` | Mesciu Ninu | Gallipoli | Sìrata disse no. Na parola sula. La simana dopu partìu pe' Turinu. | Tuo padre disse no. Una parola sola. La settimana dopo partì per Torino. | Poche parole, pause, ride delle cose gravi |
| `c4_01_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A me ha sempre detto che era partito per la fabbrica. | — | Asciutto; ironico solo quando è a disagio |
| `c4_01_18_mesciu_ninu` | Mesciu Ninu | Gallipoli | Puru pe' quiddhru. Ma quai, pe' dire no, tocca cu parti. | Anche per quello. Ma qui, per dire no, devi partire. | Lento |
| `c4_01_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E vui? | E lei? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_20_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iu dissi sì. E suntu rimastu. | Io dissi sì. E sono rimasto. | Guarda il mare. Fine della scena, nessuna battuta dopo |

#### `c4_01b_corsa_molo` — *Scommesse sul molo* (*La cursa de la notte*)

> Sabato Scrascia fa sbarcare qualcosa a Porto Selvaggio, e l'ora la sa solo il suo corriere, che ogni notte porta a Nardò gli incassi degli affitti in nero. Gara clandestina in Alfa Remo 157, macchina contro macchina: se vinci, la sua è tua, con quello che c'è dentro.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_01b_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tie uèi lu libru. Lu libru stae addù stannu li sordi, e sabatu li sordi sbàrcanu a Portu Sarvaggiu. L'ura la sape sulu lu corriere sou. | Tu vuoi il libro. Il libro sta dove stanno i soldi, e sabato i soldi sbarcano a Porto Selvaggio. L'ora la sa solo il suo corriere. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quiddhru cu la catenina d'oru e la capu vacante. Ogni sira porta l'incassi a Nardò. | Quello con la catenina d'oro e la testa vuota. Ogni sera porta gli incassi a Nardò. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Scummessa: machina contru machina. L'ura stae intra la soa, cu l'incassi. | Scommessa: macchina contro macchina. L'ora sta dentro la sua, con gli incassi. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E ci perdu? | E se perdo? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Te pìjanu l'Alfa. E la dignità. | Ti prendono l'Alfa. E la dignità. | Poche parole, pause, ride delle cose gravi |
| `c4_01b_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La dignità l'aggiu persa a Lecce. Cu na firma. | La dignità l'ho persa a Lecce. Con una firma. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_07_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tandu nu tieni nienti de perdire. Fusci. | Allora non hai niente da perdere. Corri. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_08_il_corriere` | Il corriere | Gallipoli / Nardò | Ohu, pampasciune turinese! A Turinu tèniti li tornanti? Quai tenimu le rotonde. Quattrucentu. E nu le sape fare ciujeddhri. | Ehi, torinese scemo! A Torino avete i tornanti? Qui abbiamo le rotonde. Quattrocento. E non le sa fare nessuno. | Dal finestrino, sgasando |
| `c4_01b_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Me la sbrigu. | Me la sbrigo. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_10_il_corriere` | Il corriere | Gallipoli / Nardò | Ci perdi, l'Alfa la vindu a nu tedescu. E a tie te vindu a n'albanese, ca te mette a lu call center. | Se perdi, l'Alfa la vendo a un tedesco. E te ti vendo a un albanese, che ti mette al call center. | Spaccone, sgasa e sfotte |
| `c4_01b_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci sono già stato. Si mangia meglio che a Torino. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_12_mesciu_ninu` | Mesciu Ninu (al telefono) | Gallipoli | Vagnone, nu guardare lu corriere. Guarda la strata. Sìrata facìa cussì. | Ragazzo, non guardare il corriere. Guarda la strada. Tuo padre faceva così. | Al telefono, calmo |
| `c4_01b_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sìrama facìa le gare? | Mio padre faceva le gare? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_14_mesciu_ninu` | Mesciu Ninu (al telefono) | Gallipoli | In motoscafu. Senza luci. Cu la Finanza retu. Mena, fusci. | In motoscafo. Senza luci. Con la Finanza dietro. Sbrigati, corri. | Al telefono. Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu corriere à bbasciatu l'ali e à lassatu le chiavi. Ma l'incassi nu su' li soi: mo' rrìanu quiddhri ca li òlenu arretu. | Il corriere ha abbassato le ali e ha lasciato le chiavi. Ma gli incassi non sono suoi: adesso arrivano quelli che li rivogliono. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Na scummessa persa nu se paca, a Caddhripuli? | Una scommessa persa non si paga, a Gallipoli? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_17_mesciu_ninu` | Mesciu Ninu | Gallipoli | Se paca. Cu lu chiummu. | Si paga. Col piombo. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_18_mesciu_ninu` | Mesciu Ninu | Gallipoli | Intra lu cruscottu, sutta a li sordi, nu bigliettu: «Sabato, mezzanotte, P.S.» | Nel cruscotto, sotto i soldi, un biglietto: «Sabato, mezzanotte, P.S.» | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Post scriptum? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_20_mesciu_ninu` | Mesciu Ninu | Gallipoli | Portu Sarvaggiu, capu vacante. | Porto Selvaggio, testa vuota. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_01b_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mezzanotte, in pineta, coi soldi di Scrascia. Cosa può andare storto? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01b_22_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tuttu. | Tutto. | Poche parole, pause, umorismo asciutto e amaro |

#### `c4_02_porto_selvaggio` — *Porto Selvaggio* (*Portu Sarvaggiu*)

> Mezzanotte nella pineta di Porto Selvaggio: lo sbarco di Scrascia non porta sigarette ma contanti, per comprarsi le prossime elezioni. E ogni busta ha scritto sopra un numero di pagina. Con Mesciu Ninu, fermali.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_02_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Trent'anni ca nu egnu a Portu Sarvaggiu de notte. Nchiana. | Trent'anni che non vengo a Porto Selvaggio di notte. Sali. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quistu ete lu camioncinu de zìuta? Quiddhru senza la quarta? | Questo è il camioncino di tuo zio? Quello senza la quarta? | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu canusciti? | Lo conosce? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu canùsciu. Sìrata lu guidava, prima ca lu pigghiava zìuta. | Lo conosco. Tuo padre lo guidava, prima che lo prendesse tuo zio. | Poche parole, pause, ride delle cose gravi |
| `c4_02_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sìrama? Cu stu catorciu? | Mio padre? Con questo catorcio? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Catorciu ete la capu toa. Quistu ete nu camioncinu onestu. | Catorcio è la tua testa. Questo è un camioncino onesto. | Secco |
| `c4_02_07_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iddhru guidava cu na manu. L'atra fore de lu finestrinu. | Lui guidava con una mano. L'altra fuori dal finestrino. | Guarda fuori, piano |
| `c4_02_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E de ce cuntavati? | E di cosa parlavate? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_09_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iddhru cuntava le stelle. Dicìa ca a Turinu nu se vìdenu. Tenìa ragione? | Lui contava le stelle. Diceva che a Torino non si vedono. Aveva ragione? | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tenìa ragione. | Aveva ragione. | Niente battuta. Guarda il cielo dal parabrezza |
| `c4_02_11_mesciu_ninu` | Mesciu Ninu | Gallipoli | Varda quai: sacchi de sordi. E manifesti già stampati. «Malafronte sindaco». | Guarda qua: sacchi di soldi. E manifesti già stampati. «Malafronte sindaco». | Poche parole, pause, ride delle cose gravi |
| `c4_02_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu Comune nu nc'è cchiùi, e iddhru già se candida. | Il Comune non c'è più, e lui già si candida. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_13_mesciu_ninu` | Mesciu Ninu | Gallipoli | Varda le buste. Ognuna tene nu nùmeru. «Pagina 41». «Pagina 112». | Guarda le buste. Ognuna ha un numero. «Pagina 41». «Pagina 112». | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Pagine de ce? | Pagine di cosa? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu vecchiu Scrascia tenìa nu libru. Ci li duvìa quarcosa, stìa scrittu ddhrai. Lu fiju à mparatu. | Il vecchio Scrascia teneva un libro. Chi gli doveva qualcosa, stava scritto lì. Il figlio ha imparato. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E addù stae? | E dove sta? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_17_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ci lu sapìa, l'ìa brusciatu trent'anni fa. | Se lo sapevo, l'avrei bruciato trent'anni fa. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_18_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, Scrascia sa dello sbarco e dà la colpa a Lu Scarpone. E lui scappa: traghetto dell'alba, da Otranto, con la macchina del capo e la cassa. | — | Al telefono. Rapida, pratica, impaziente |
| `c4_02_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tu come lo sai? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_20_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Ha prenotato con la targa di Scrascia. Un genio. Se c'è uno che sa dov'è quel libro, è lui. | — | Al telefono. Rapida, pratica, impaziente |

### Capitolo 5 — Otranto, Castro e la litoranea

#### `c5_01_otranto` — *Il castello di Otranto* (*Lu castellu*)

> All'alba, sotto il castello aragonese: Lu Scarpone ha capito che Scrascia affonda e scappa in traghetto, con la macchina del capo e la cassa. È l'unico che sa dov'è il libro. Corri al porto prima che si imbarchi.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_01_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Il traghetto parte alle cinque e venti. Scarpone ha il biglietto. Tu no. | — | Rapida, pratica, impaziente |
| `c5_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Hai dormito? | — | Asciutto; ironico solo quando è a disagio |
| `c5_01_03_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Due ore, in macchina, abbracciata a un registratore. E tu puzzi. | — | Rapida, pratica, impaziente |
| `c5_01_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ho dormito in un camioncino senza quarta, con Mesciu Ninu che russava come un gozzo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Hai cinque minuti. | — | Rapida, pratica, impaziente |
| `c5_01_06_lu_scarpone` | Lu Scarpone | Lecce | Fermu! Fermu! Nu sparare! Ièu nu aggiu fattu nienti! Ièu scrivìa sulu! | Fermo! Fermo! Non sparare! Io non ho fatto niente! Io scrivevo soltanto! | Mani in alto, esce da dietro la macchina |
| `c5_01_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La calligrafia, eh? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_08_lu_scarpone` | Lu Scarpone | Lecce | Lu quadernu miu è nienti. Voti, benzina. Lu libru veru lu tene iddhru. | Il mio quaderno è niente. Voti, benzina. Il libro vero ce l'ha lui. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c5_01_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Addù? | Dove? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_10_lu_scarpone` | Lu Scarpone | Lecce | Ci te lu dicu, me lassi nchianare? | Se te lo dico, mi lasci salire? | Guarda il traghetto |
| `c5_01_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci me lu dici, te lassu a li carabinieri. Ci noni, a li piscaturi de Caddhripuli. | Se me lo dici, ti lascio ai carabinieri. Se no, ai pescatori di Gallipoli. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_12_lu_scarpone` | Lu Scarpone | Lecce | ...A la Zinzulusa. Intra la grotta. Na cascia te fierru. | ...Alla Zinzulusa. Dentro la grotta. Una cassa di ferro. | Ci pensa poco |
| `c5_01_13_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Scarpone se lo prende il Maresciallo. Cosa c'è in macchina? | — | Al telefono. Rapida, pratica, impaziente |
| `c5_01_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La cassa. E una borsa frigo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_15_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Cosa c'è nella borsa frigo? | — | Al telefono. Rapida, pratica, impaziente |
| `c5_01_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Pasticciotti senza zucchero. E l'insulina. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_17_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Ha rubato la macchina al suo capo con le medicine dentro. | — | Al telefono. Rapida, pratica, impaziente |
| `c5_01_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | ...Quasi mi fa pena. | — | Pausa |
| `c5_01_19_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Quasi. | — | Al telefono. Rapida, pratica, impaziente |

#### `c5_01b_castro_covo` — *Il libro dei favori* (*Lu libru de li piacìri*)

> Alla Grotta Zinzulusa, dove trent'anni fa si nascondevano le sigarette, Scrascia tiene il suo vero tesoro: il libro dei favori, con il nome di tutti quelli che gli devono qualcosa. Ci sono proprio tutti.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_01b_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Vagnone. Aggiu durmitu doi ure e suntu vinutu. | Ragazzo. Ho dormito due ore e sono venuto. | Poche parole, pause, umorismo asciutto e amaro |
| `c5_01b_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Iu zeru. Però aggiu mangiatu tre pasticciotti. Senza zùccaru. | Io zero. Però ho mangiato tre pasticciotti. Senza zucchero. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | E ce c'entra lu culu cu le quattru tempure? | E che c'entra il culo con le Quattro Tempora? | Serio. È un modo di dire |
| `c5_01b_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | La Zinzulusa. Ddhrai ammucciàvamu le bionde. Lu fiju nu à cangiatu mancu lu postu. | La Zinzulusa. Lì nascondevamo le sigarette. Il figlio non ha cambiato neanche il posto. | Quasi deluso |
| `c5_01b_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sciamu a vidire. | Andiamo a vedere. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu sai pecché se chiama Zinzulusa? Pe' li zinzuli, li stracci. Le petre pèndenu comu stracci. | Lo sai perché si chiama Zinzulusa? Per gli zinzuli, gli stracci. Le pietre pendono come stracci. | Poche parole, pause, ride delle cose gravi |
| `c5_01b_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vui sapiti tuttu. | Lei sa tutto. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Aggiu ammucciatu sigarette intra a tutte le grotte de lu Capu. Le canùsciu meju de li speleologi. | Ho nascosto sigarette in tutte le grotte del Capo. Le conosco meglio degli speleologi. | Fiero |
| `c5_01b_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E la Finanza? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_10_mesciu_ninu` | Mesciu Ninu | Gallipoli | La Finanza sapìa. Tutti sapìanu, e facìanu finta de nienti. | La Finanza sapeva. Tutti sapevano, e facevano finta di niente. | Poche parole, pause, umorismo asciutto e amaro |
| `c5_01b_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | C'è tutto il Salento. Sindaci, assessori, baristi, un primario in pensione... | — | Sfoglia, sempre più piano |
| `c5_01b_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino. «Virtualini». Lu sapìa, ddhru fessa. | Gino. «Virtualini». Lo sapevo, quel fesso. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Zio Cosimo. «Forno: trentamila. Luminarie: quindici anni, mai un ritardo». Pure col pizzo è puntuale. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E io. «De Paolis Antonio. Testimone, atto di Copertino. Fedeltà: da verificare». | — | Legge piano. Non commenta |
| `c5_01b_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Gira a lu principiu. Lu libru l'à ncignatu lu sire. Pagina trentunu. | Vai all'inizio. Il libro l'ha cominciato il padre. Pagina trentuno. | Poche parole, pause, umorismo asciutto e amaro |
| `c5_01b_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | «De Paolis Pasquale. Richiesto: un viaggio. Risposta: no.» E basta. Non c'è scritto altro. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_17_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ete la pagina cchiùi curta de lu libru. | È la pagina più corta del libro. | Quasi con invidia |
| `c5_01b_18_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stamu tutti intra a lu libru, vagnone. Puru iu. Pagina dodici. | Siamo tutti dentro il libro, ragazzo. Anche io. Pagina dodici. | Dopo una pausa |
| `c5_01b_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ce nc'è scrittu? | Cosa c'è scritto? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01b_20_mesciu_ninu` | Mesciu Ninu | Gallipoli | «Pescatore. Innocuo.» | «Pescatore. Innocuo.» | Poche parole, pause, ride delle cose gravi |
| `c5_01b_21_mesciu_ninu` | Mesciu Ninu | Gallipoli | Trent'anni aggiu fattu finta de essere innocuu. A la fine l'ànu cretutu. | Trent'anni ho fatto finta di essere innocuo. Alla fine ci hanno creduto. | Poche parole, pause, umorismo asciutto e amaro |

#### `c5_02_litoranea` — *La litoranea* (*La strata de lu mare*)

> Il libro dei favori va alla commissaria, a Leuca. Dentro ci sono lo zio Cosimo, Gino e Uccio stesso: basterebbe strappare tre pagine. Lungo la costa Scrascia ha messo i suoi posti di blocco, e la macchina che guidi è la sua: la riconoscono tutti.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_02_01_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu, intra lu libru nci sinti puru tie. Lu furnu, le luminarie. E nci suntu iu. | Zio, nel libro ci sei anche tu. Il forno, le luminarie. E ci sono io. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_02_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | ...Ài mangiatu? | ...Hai mangiato? | Al telefono. Lunga pausa |
| `c5_02_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. Strazzu tre pagine. La toa, la mia, quiddhra de Gino. Nu lu sape ciuvieddhri. | Zio. Strappo tre pagine. La tua, la mia, quella di Gino. Non lo sa nessuno. | In fretta. Ci ha già pensato |
| `c5_02_04_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | E Totò lu furnaru? E la cummare Rosaria? Strazzi puru le loru? | E Totò il fornaio? E la comare Rosaria? Strappi anche le loro? | Al telefono. Calmo |
| `c5_02_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nu li canusciu. | Non li conosco. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_06_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Appuntu. Strazzi le pagine de l'amici toi. Comu face iddhru. | Appunto. Strappi le pagine degli amici tuoi. Come fa lui. | Al telefono. È la cosa più dura che abbia mai detto |
| `c5_02_07_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Quindici anni aggiu pacatu e suntu statu cittu, Uccio. Sìrata disse no e se ne scìu. | Quindici anni ho pagato e sono stato zitto, Uccio. Tuo padre disse no e se ne andò. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c5_02_08_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Tie dillu. E resta. | Tu dillo. E resta. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c5_02_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La commissaria è a Leuca, a un convegno sulla legalità. Con buffet. | — | Asciutto; ironico solo quando è a disagio |
| `c5_02_10_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Fusci. E a lu buffet nu mangiare li dolci, ca suntu tutti surgelati. | Corri. E al buffet non mangiare i dolci, che sono tutti surgelati. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c5_02_11_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, che macchina stai guidando? | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quella di Scrascia. È comoda. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_13_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio. Quella macchina la conosce tutta la provincia. | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Era l'unica col pieno. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_15_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Da Castro in giù lavorano tutti per lui. Non fermarti nemmeno ai semafori. | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ninetta. Retu de mie nc'ete doi machine nere. | Ninetta. Dietro di me ci sono due macchine nere. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_17_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Cambia macchina! | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Dentro c'è il libro! E l'insulina! | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_19_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Che te ne fai dell'insulina?! | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nu lu sacciu! Mena, mena... Sta me spàranu! | Non lo so! Dai, dai... Mi stanno sparando! | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_21_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | E allora chiudi il telefono e guida, cretino! | — | Al telefono. Rapida, pratica, impaziente |
| `c5_02_22_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | Il convegno è su invito. E lei ha un vetro rotto nei capelli. | — | Bicchiere d'acqua in mano. Non si scompone |
| `c5_02_23_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ho un libro per lei. L'ha scritto Ottavio Scrascia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_24_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | ...Qui dentro c'è mezza provincia. | — | Sfoglia in piedi, veloce |
| `c5_02_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A pagina duecentosei c'è mio zio. A duecentosette ci sono io. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_26_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | E me lo porta lo stesso. | — | Asciutta, stanca, non si stupisce più di niente |
| `c5_02_27_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mio zio dice di sì. Io ho solo guidato. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_28_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | A pagina uno ci sono io. «Offerto rinfresco. Ha preso solo l'acqua.» | — | Quasi sorride |
| `c5_02_29_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ha fatto bene. I dolci sono surgelati. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_30_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | Lo so. Li ha offerti lui. | — | Asciutta, stanca, non si stupisce più di niente |

### Capitolo 6 — Santa Maria di Leuca e Galatina

#### `c6_01_leuca` — *De finibus terrae* (*La fine de la terra*)

> Scrascia si è chiuso al faro di Leuca in attesa di un elicottero. I carabinieri arrivano da Lecce; Mesciu Ninu è già lì, col fucile. Ultimo confronto, dove finisce la terra.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_01_01_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Uccio, Scrascia è salito al faro. Ha un elicottero prenotato e un discorso pronto. | — | Al telefono. Rapida, pratica, impaziente |
| `c6_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Un discorso? | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_03_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | L'ha mandato alle redazioni. «Il Salento che ho amato». Due pagine, quattro errori di grammatica e nessun nome. | — | Al telefono. Rapida, pratica, impaziente |
| `c6_01_04_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Ci pensano i carabinieri. Stanno arrivando. | — | Al telefono. Rapida, pratica, impaziente |
| `c6_01_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Da Lecce, con quella strada. Intanto gli porto la merenda. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_01_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Vagnone. A lu faru nu nchiani sulu. Trent'anni fa a sìrata l'aggiu lassatu partire sulu. | Ragazzo. Al faro non sali da solo. Trent'anni fa tuo padre l'ho lasciato partire da solo. | Poche parole, pause, umorismo asciutto e amaro |
| `c6_01_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mesciu Ninu. E «pescatore, innocuo»? | Mesciu Ninu. E «pescatore, innocuo»? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_01_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Pagina dodici l'ànu sbajata. | Pagina dodici l'hanno sbagliata. | Al telefono. Poche parole, pause, umorismo asciutto e amaro |
| `c6_01_09_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio De Paolis. Assèttate. L'elicotteru ritarda. | Uccio De Paolis. Siediti. L'elicottero ritarda. | Seduto, pallido. Voce bassa |
| `c6_01_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Doveva prendere le Sud Est. Almeno sapeva già che non arrivava. | — | Asciutto; ironico solo quando è a disagio |
| `c6_01_11_ottavio_scrascia` | Ottavio Scrascia | Lecce | Nu rria. Era nu piacìre. E te stamane li piacìri mei nu vàlenu cchiù nienti. | Non arriva. Era un favore. E da stamattina i miei favori non valgono più niente. | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_12_ottavio_scrascia` | Ottavio Scrascia | Lecce | Cce criti, ca suntu nu mostru? Ièu aggiu datu a stu Salentu fatìa, feste, luci, turisti. | Cosa credi, che sia un mostro? Io ho dato a questo Salento lavoro, feste, luci, turisti. | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_13_ottavio_scrascia` | Ottavio Scrascia | Lecce | Senza te mie, cquài nc'ete sulu petra, vecchi e treni ca nu rrìanu. | Senza di me, qui ci sono solo pietre, vecchi e treni che non arrivano. | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_14_ottavio_scrascia` | Ottavio Scrascia | Lecce | Me ulìanu bene, Uccio. Tutti. A la festa me basàvanu le mani. | Mi volevano bene, Uccio. Tutti. Alla festa mi baciavano le mani. | È la cosa che gli fa più male |
| `c6_01_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Te duvìanu. | Ti dovevano. | In dialetto. Senza rabbia |
| `c6_01_16_ottavio_scrascia` | Ottavio Scrascia | Lecce | Porcu binchiatu svota la pila. T'aggiu datu fatìa, e m'ài purtatu li carabinieri. | Il maiale sazio rovescia la mangiatoia. Ti ho dato lavoro, e mi hai portato i carabinieri. | Cortese, caldo; più è pericoloso più parla piano |
| `c6_01_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | T'aggiu purtatu puru quista. | Ti ho portato anche questa. | Posa la borsa frigo accanto a lui |
| `c6_01_18_ottavio_scrascia` | Ottavio Scrascia | Lecce | ...L'insulina. | ...L'insulina. | La guarda a lungo |
| `c6_01_19_ottavio_scrascia` | Ottavio Scrascia | Lecce | E cce uèi a cangiu? | E cosa vuoi in cambio? | Non conosce un altro modo |
| `c6_01_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nienti. Nu lu scrìvere. | Niente. Non scriverlo. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_01_21_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Ottavio Scrascia. Venga con noi. Piano, che la scala è ripida. | — | Calmo, stanco |
| `c6_01_22_ottavio_scrascia` | Ottavio Scrascia | Lecce | Marescià. A sìrasa te stu vagnone lu canuscìi? | Maresciallo. Il padre di questo ragazzo lo conosceva? | Si alza da solo |
| `c6_01_23_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Lo conoscevo. Diceva di no anche a me. | — | Calmo, stanco, onesto |
| `c6_01_24_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | E tu, De Paolis. In due mesi sono spariti ventitré uomini suoi. Nessuna denuncia, nessun funerale. | — | A Uccio, senza alzare la voce |
| `c6_01_25_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Le madri dicono che sono in Germania. Qui non parla nessuno, neanche per i morti. | — | Calmo, stanco, onesto |
| `c6_01_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Stanno sotto la cava di Cutrofiano, coi fusti. Ce li ha messi lui, per farmi un favore. Ma a terra li ho mandati io. | — | Lo dice tutto di fila, prima di cambiare idea |
| `c6_01_27_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Portati un avvocato. Non Carrozzo. | — | Calmo, stanco, onesto |
| `c6_01_28_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Uccio. Suntu a Lecce. In Procura. Aggiu purtatu li pasticciotti. | Uccio. Sono a Lecce. In Procura. Ho portato i pasticciotti. | Al telefono. Ha paura e non lo dice |
| `c6_01_29_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Lu magistratu dice ca nu pote accettare. L'aggiu dittu: mangia e statte cittu, ca pari nu stendinu. | Il magistrato dice che non può accettare. Gli ho detto: mangia e stai zitto, che sembri uno stendino. | Al telefono. Caldo, minimizza, svia sul cibo |
| `c6_01_30_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu, spèttame. Egnu puru iu. Aggiu firmatu na carta, e l'aggiu dire. E portu nu borsone ca nu è miu. | Zio, aspettami. Vengo anch'io. Ho firmato una carta, e lo devo dire. E porto un borsone che non è mio. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_01_31_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | ...Allora ne portu n'addhra teglia. | ...Allora ne porto un'altra teglia. | Al telefono |

#### `c6_02_san_paolo` — *Il 29 di giugno* (*Lu vintinove de giugnu*)

> La festa dei Santi Pietro e Paolo. Quest'anno le luminarie le hanno montate i ragazzi del paese, e non le paga nessuno. In piazza ci sono tutti, anche chi era morto.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_02_01_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Quest'anno le luminarie le hanno montate i ragazzi del paese. Storte. | — | Guarda in alto |
| `c6_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Una dice «BUONA FESA». Gino dice che è voluto: fa più salentino. | — | Asciutto; ironico solo quando è a disagio |
| `c6_02_03_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Non le ha pagate nessuno. | — | Ironia secca, prudente, mai predica |
| `c6_02_04_zio_cosimo` | Zio Cosimo | Galatina | Pasticciotti aggratis stasira! Lu cuntributu pe' la festa lu dau iu, e lu dau cuntentu! | Pasticciotti gratis stasera! Il contributo per la festa lo do io, e lo do contento! | A tutta la piazza |
| `c6_02_05_gino` | Gino | Galatina | Uccio! Lu magistratu se n'à mangiati doi! Cauti! E poi v'à interrogati lu stessu! | Uccio! Il magistrato se n'è mangiati due! Caldi! E poi vi ha interrogati lo stesso! | Lo racconta a tutta la piazza |
| `c6_02_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quattru ure. Una pe' la firma, e tre pe' quiddhri de la cava. | Quattro ore. Una per la firma, e tre per quelli della cava. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_02_07_gino` | Gino | Galatina | Allora? Quantu stai? Na simana? | Allora? Quanto resti? Una settimana? | Forte, allegro, una frase vera di passaggio |
| `c6_02_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vidimu, Gino. | Vediamo, Gino. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_02_09_gino` | Gino | Galatina | «Vidimu». Mena, quistu ete già nu sì, fiju de ndrocchia! | «Vediamo». Ma dai, questo è già un sì, figlio di buona donna! | Lo abbraccia |
| `c6_02_10_gino` | Gino | Galatina | E li tre cafè me li devi sempre. | E i tre caffè me li devi sempre. | Forte, allegro, una frase vera di passaggio |
| `c6_02_11_don_tot` | Don Totò | Copertino (Arneo) | Vagnone. M'ànu fattu vivu: tre moduli e na marca da bollu. M'ànu dittu: «Lei risulta in vita». Lu sapìa. | Ragazzo. Mi hanno fatto vivo: tre moduli e una marca da bollo. Mi hanno detto: «Lei risulta in vita». Lo sapevo. | Serio. Gli mostra un foglio |
| `c6_02_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Don Totò... iu... | Don Totò... io... | Non trova le parole |
| `c6_02_13_don_tot` | Don Totò | Copertino (Arneo) | Quannu me tòrnanu la terra, nc'ete de zappare. Ieni tie. Senza sordi. | Quando mi ridanno la terra, c'è da zappare. Vieni tu. Senza soldi. | È il suo modo di chiudere il conto |
| `c6_02_14_mesciu_ninu` | Mesciu Ninu | Gallipoli | Pascali cuntava le stelle. Stasira, cu ste luci storte, nu se ne vide mancu una. | Pasquale contava le stelle. Stasera, con queste luci storte, non se ne vede neanche una. | Guarda in alto |
| `c6_02_15_mesciu_ninu` | Mesciu Ninu | Gallipoli | Meju cussì. | Meglio così. | Poche parole, pause, umorismo asciutto e amaro |
| `c6_02_16_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Mi ha chiamata un giornale di Roma. Uno vero, con lo stipendio e la mensa. | — | Rapida, pratica, impaziente |
| `c6_02_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E vai? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_02_18_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Ho detto che ci penso. Qui ho quattrocento ascoltatori e una fonte che non mi ha mai chiesto un euro. | — | Rapida, pratica, impaziente |
| `c6_02_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La fonte adesso è indagata. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_02_20_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | La fonte aveva uno zio con un forno, e io l'ho mandata avanti lo stesso. Lo rifarei. Ma mi dispiace, Uccio. | — | Lo guarda. È la prima volta che non ha fretta |
| `c6_02_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Io sono partito a ventidue anni, e ce ne ho messi dieci a tornare. Tu fai prima se resti. | — | Serio. Nessuna battuta |
| `c6_02_22_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | ...Il casco di mio nonno tienilo tu. Vado, che sono in onda. | — | Quasi sorride |
| `c6_02_23_ninetta` | Ninetta (alla radio) | Italiano veloce (radio), qualche parola griko | Radio Grecìa in diretta dalla festa di San Paolo. Stasera siamo in quattrocento. Senza la casa di riposo: la casa di riposo è in piazza che balla. | — | Rapida, pratica, impaziente |
| `c6_02_24_nonna_tetta` | Nonna Tetta | Galatina | Vidi, Uccio? Lu paese ntieru abballa. Comu quannu era piccinna. | Vedi, Uccio? Il paese intero balla. Come quando ero piccola. | Lenta, ordini brevi, ricordi come risposte |
| `c6_02_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tie nu abballi, nonna? | E tu non balli, nonna? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_02_26_nonna_tetta` | Nonna Tetta | Galatina | Iu? Tegnu novant'anni, fessa. ...Dàmme la manu, sù. | Io? Ho novant'anni, scemo. ...Dammi la mano, su. | Prima seccata, poi gli tende la mano |

#### `c6_03_nuovo_inizio` — *Il giorno dopo* (*Lu giurnu doppu*)

> La mattina dopo la festa arriva il Maresciallo: Uccio è agli arresti a casa della nonna, in attesa del processo. Il giro per Galatina lo fa Gino.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_03_01_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | De Paolis Antonio. Il giudice ha firmato stanotte: arresti domiciliari, in attesa del processo. | — | Calmo, stanco, onesto |
| `c6_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Domiciliari? Marescià, iu già stau a casa de nonnama. | Domiciliari? Maresciallo, io sto già a casa di mia nonna. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_03_03_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Appunto: qui. Da questa porta non esci. Niente telefono e niente Vespa. E ringrazia: per quelli della cava, il pubblico ministero voleva Borgo San Nicola. | — | Calmo, stanco, onesto |
| `c6_03_04_nonna_tetta` | Nonna Tetta | Galatina | Marescià, lu tegnu iu. De casa mia nu è mai fusciutu ciuvieddhri: mancu maritama, ca nci pruvàu. | Maresciallo, lo tengo io. Da casa mia non è mai scappato nessuno: nemmeno mio marito, che ci provò. | Lenta, ordini brevi, ricordi come risposte |
| `c6_03_05_nonna_tetta` | Nonna Tetta | Galatina | Na firma t'à nguaiatu, e na firma te tene quai. Trasi, ca lu cafè se fridda. | Una firma ti ha messo nei guai, e una firma ti tiene qui. Entra, che il caffè si raffredda. | Lenta, ordini brevi, ricordi come risposte |
| `c6_03_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nonna, lu furnu de lu ziu, li arberi de chiantare... Ci nci vae, mo'? | Nonna, il forno dello zio, gli alberi da piantare... Chi ci va, adesso? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_03_07_gino` | Gino | Galatina | Nci vau iu. Me devi tre cafè, De Paolis: finu a quandu nu me li pachi, li cunti toi su' li mei. | Ci vado io. Mi devi tre caffè, De Paolis: finché non me li paghi, i conti tuoi sono i miei. | Forte, allegro, una frase vera di passaggio |
| `c6_03_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Pija la Vespetta. E nu la tirare, ca tene cchiùi anni de tie. | Prendi la Vespetta. E non tirarla, che ha più anni di te. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_03_09_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | La Vespa a lui sì: è incensurato. Non so come, ma è incensurato. | — | Calmo, stanco, onesto |
| `c6_03_10_radio_grecia` | Radio Grecìa | Italiano (speaker) | Ultim'ora: depositata la prima lista per le elezioni di Galatina. Capolista: Ottavio Scrascia junior, ventitré anni. | — | Tono da notiziario |
| `c6_03_11_radio_grecia` | Radio Grecìa | Italiano (speaker) | Programma: «Luci per tutti». Il candidato promette luminarie gratis. Pagano gli altri. | — | Tono da notiziario |
| `c6_03_12_gino` | Gino | Galatina | Vintitré anni, e già prumette cose cu li sordi de l'addhri. Tale e quale a lu sire. | Ventitré anni, e già promette cose con i soldi degli altri. Tale e quale al padre. | Forte, allegro, una frase vera di passaggio |
| `c6_03_13_scrascia_junior` | Scrascia junior (al telefono) | — | Signor Gino? Ottavio Scrascia. Per l'assessorato al turismo ho pensato a lei: dal suo bar passa tutta Galatina. | — | Al telefono. — |
| `c6_03_14_gino` | Gino | Galatina | Appuntu. Passa tutta Galatina, e crai l'aggiu guardare an facce. No, grazie. | Appunto. Passa tutta Galatina, e domani la devo guardare in faccia. No, grazie. | Forte, allegro, una frase vera di passaggio |
| `c6_03_15_scrascia_junior` | Scrascia junior (al telefono) | — | Ci pensi con calma. Mio padre diceva che un favore non si rifiuta: si rimanda. | — | Al telefono. — |
| `c6_03_16_gino` | Gino | Galatina | Aggiu dittu no. Madonna mia, aggiu dittu no! Ce cazzu m'à cumbinatu Uccio? Me sta face diventare onestu. | Ho detto no. Madonna mia, ho detto no! Che cazzo mi ha combinato Uccio? Mi sta facendo diventare onesto. | Forte, allegro, una frase vera di passaggio |
| `c6_03_17_zio_cosimo` | Zio Cosimo | Galatina | Gino. L'ànu chiusu a casa de la nonna, è veru? Meju: armenu sacciu addù stae. | Gino. L'hanno chiuso a casa della nonna, vero? Meglio: almeno so dove sta. | Caldo, minimizza, svia sul cibo |
| `c6_03_18_zio_cosimo` | Zio Cosimo | Galatina | Vidi lu furnu novu? A rate. Stavota la banca à dittu sì: tenìa paura cu dice no a unu ca è statu in Procura. | Vedi il forno nuovo? A rate. Stavolta la banca ha detto sì: aveva paura di dire no a uno che è stato in Procura. | Orgoglioso |
| `c6_03_19_gino` | Gino | Galatina | E lu ventu, quist'annu, nu passa? | E il vento, quest'anno, non passa? | Forte, allegro, una frase vera di passaggio |
| `c6_03_20_zio_cosimo` | Zio Cosimo | Galatina | Lu ventu sta in Procura. A lu squajare de la nive, pàrenu li strunzi. | Il vento è in Procura. Quando si scioglie la neve, vengono fuori gli stronzi. | Caldo, minimizza, svia sul cibo |
| `c6_03_21_zio_cosimo` | Zio Cosimo | Galatina | Dinni a Uccio ca li dieci arberi li chiantu iu, crai, addù c'era lu focu. Leccino: resìstenu a la Xylella. | Di' a Uccio che i dieci alberi li pianto io, domani, dove c'era il fuoco. Leccino: resistono alla Xylella. | Caldo, minimizza, svia sul cibo |
| `c6_03_22_gino` | Gino | Galatina | E quantu ci òlenu pe' l'ulive? | E quanto ci vuole per le olive? | Forte, allegro, una frase vera di passaggio |
| `c6_03_23_zio_cosimo` | Zio Cosimo | Galatina | Vint'anni. L'avvocatu dice ca a iddhru ne dannu ottu: face a tiempu. | Vent'anni. L'avvocato dice che a lui ne danno otto: fa in tempo. | Caldo, minimizza, svia sul cibo |
| `c6_03_24_zio_cosimo` | Zio Cosimo | Galatina | Te', pòrtali sti pasticciotti. E dinni ca lu camioncinu lu cangiu: cu la quarta. | Tieni, portagli questi pasticciotti. E digli che il camioncino lo cambio: con la quarta. | Caldo, minimizza, svia sul cibo |
| `c6_03_25_gino` | Gino | Galatina | Lu furnu è novu, li arberi li chianta lu ziu crai, e Scrascia junior se candida. A mie m'à offertu lu turismu. | Il forno è nuovo, gli alberi li pianta lo zio domani, e Scrascia junior si candida. A me ha offerto il turismo. | Forte, allegro, una frase vera di passaggio |
| `c6_03_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tie ce l'ài dittu? | E tu che gli hai detto? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_03_27_gino` | Gino | Galatina | No. E nu me dumandare percé, ca nu lu sacciu mancu iu. | No. E non chiedermi perché, che non lo so nemmeno io. | Forte, allegro, una frase vera di passaggio |
| `c6_03_28_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vint'anni pe' l'ulive, ottu pe' mie. Quandu iessu, me tocca puru cu spettu. | Vent'anni per le olive, otto per me. Quando esco, mi tocca pure aspettare. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_03_29_gino` | Gino | Galatina | Crai tornu, cu li giurnali. Tie nu te mòvere de quai. | Domani torno, coi giornali. Tu non muoverti da qui. | Forte, allegro, una frase vera di passaggio |
| `c6_03_30_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quista la tenìi pronta de stamatina. | Questa ce l'avevi pronta da stamattina. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c6_03_31_nonna_tetta` | Nonna Tetta | Galatina | Trasi, Gino. Li arresti su' de Uccio, ma la taula è pe' tutti. | Entra, Gino. Gli arresti sono di Uccio, ma la tavola è per tutti. | Lenta, ordini brevi, ricordi come risposte |
| `c6_03_32_gino` | Gino | Galatina | Nonna Tetta, iu tegnu lu bar apertu, e ciuvieddhri a retu a lu bancu. | Nonna Tetta, io ho il bar aperto, e nessuno dietro al banco. | Forte, allegro, una frase vera di passaggio |
| `c6_03_33_nonna_tetta` | Nonna Tetta | Galatina | Ài mangiatu? Ca pari nu stendinu. | Hai mangiato? Che sembri uno stendino. | Lenta, ordini brevi, ricordi come risposte |

---

## PARTE 2 — Missioni secondarie (37 missioni)

#### `s_copertino_pellegrini` — *Il santo che volava* (*Lu santu ca vulava*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_copertino_pellegrini_01_pellegrina` | Pellegrina | Copertino (Arneo) | Fiju miu, ne porti a Galatina pe' la festa de Santu Paulu? La corriera la duminica nu passa cchiùi. Mancu lu luni, a dire la verità. | Figlio mio, ci porti a Galatina per la festa di San Paolo? La corriera la domenica non passa più. Nemmeno il lunedì, a dire la verità. | — |
| `s_copertino_pellegrini_02_gino` | Gino | Galatina | Signora, iu tegnu nu bar, nu nu taxi. Però a Galatina nci tornu lu stessu: salìti. Se paca a cafè. | Signora, io ho un bar, non un taxi. Però a Galatina ci torno lo stesso: salite. Si paga a caffè. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_copertino_pellegrini_03_pellegrina` | Pellegrina | Copertino (Arneo) | Lu cafè te lu pijamu. Ma li sordi li tene iddhru, e nu li caccia mai. | Il caffè te lo prendiamo. Ma i soldi li ha lui, e non li tira fuori mai. | Indica il marito, asciutta |
| `s_copertino_pellegrini_04_pellegrina` | Pellegrina | Copertino (Arneo) | Va chianu, fiju. Nu tanimu pressa: sessant'anni ca facimu sta strata. | Vai piano, figlio. Non abbiamo fretta: sessant'anni che facciamo questa strada. | — |
| `s_copertino_pellegrini_05_pellegrino` | Pellegrino | — | Sessantadoi. | Sessantadue. | Dal sedile dietro, preciso |
| `s_copertino_pellegrini_06_pellegrina` | Pellegrina | Copertino (Arneo) | Iddhru cunta tuttu. Puru li sordi. Specialmente li sordi. | Lui conta tutto. Anche i soldi. Specialmente i soldi. | — |
| `s_copertino_pellegrini_07_gino` | Gino | Galatina | Sessantadoi anni a pede finu a Galatina. Iu de lu bancu a la machina de lu cafè fazzu tre passi, e me pare già na processione. | Sessantadue anni a piedi fino a Galatina. Io dal banco alla macchina del caffè faccio tre passi, e mi sembra già una processione. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_copertino_pellegrini_08_pellegrino` | Pellegrino | — | E li fedeli, a lu bar tou, vènenu? | E i fedeli, al tuo bar, vengono? | — |
| `s_copertino_pellegrini_09_gino` | Gino | Galatina | Ogne matina a le sei. Nu pàcanu mai, ma vènenu. | Ogni mattina alle sei. Non pagano mai, ma vengono. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_copertino_pellegrini_10_pellegrino` | Pellegrino | — | Ognunu tene la fede soa. | Ognuno ha la sua fede. | Asciutto |
| `s_copertino_pellegrini_11_pellegrina` | Pellegrina | Copertino (Arneo) | Grazie, fiju miu. Santu Paulu e Santu Giuseppe cu te benadicanu. | Grazie, figlio mio. San Paolo e San Giuseppe ti benedicano. | — |
| `s_copertino_pellegrini_12_pellegrino` | Pellegrino | — | E trovate na zita. A trent'anni sulu nu se sta. | E trovati una fidanzata. A trent'anni da solo non si sta. | — |
| `s_copertino_pellegrini_13_gino` | Gino | Galatina | La benedizione me la pìju. Pe' la zita nci ole nu miraculu, e Santu Paulu cu mie à già datu. | La benedizione me la prendo. Per la fidanzata ci vuole un miracolo, e San Paolo con me ha già dato. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_corigliano_pensione` — *Il padre in Svizzera* (*Lu sire a Svizzera*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_corigliano_pensione_01_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Gino, mi serve una mano a Corigliano. Uno dice che suo padre è in Svizzera. I vicini dicono che la Svizzera puzza. | — | Calmo, stanco, onesto |
| `s_corigliano_pensione_02_gino` | Gino | Galatina | La Svizzera ca puzza. E vui, Marescià, chiamati lu barista? | La Svizzera che puzza. E voi, Maresciallo, chiamate il barista? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_corigliano_pensione_03_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | A te aprono la porta. A me no. Porta due mascherine, e non mangiare prima. | — | Calmo, stanco, onesto |
| `s_corigliano_pensione_04_il_figlio` | Il figlio | Corigliano (Grecìa) | Sìrama è in Svizzera! Quiddhru intra casa nu è iddhru! | Mio padre è in Svizzera! Quello dentro casa non è lui! | Urla dalla finestra, sudato |
| `s_corigliano_pensione_05_gino` | Gino | Galatina | E ci ete, tandu? | E chi è, allora? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_corigliano_pensione_06_il_figlio` | Il figlio | Corigliano (Grecìa) | Nu lu sàcciu, nu l'aggiu mai vistu! ...Cuggì! Cuggì, mena, ca lu barista de Galatina sape tuttu! | Non lo so, non l'ho mai visto! ...Cugino! Cugino, vieni, che il barista di Galatina sa tutto! | — |
| `s_corigliano_pensione_07_gino` | Gino | Galatina | Nc'ete sempre nu cuggì. A lu Salentu lu cuggì te lu dànnu nsieme a lu codice fiscale. | C'è sempre un cugino. In Salento il cugino te lo danno insieme al codice fiscale. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_corigliano_pensione_08_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Undici mesi di pensione. Il vecchio stava dentro il congelatore, sotto i piselli. | — | Calmo, stanco, onesto |
| `s_corigliano_pensione_09_gino` | Gino | Galatina | Sutta li piseddhri. Iu pe' n'annu piseddhri nu ne mangiu. Forse doi. | Sotto i piselli. Io per un anno piselli non ne mangio. Forse due. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_corigliano_pensione_10_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Stai zitto, Gino. Hai la faccia bianca come l'intonaco. | — | Asciutto |
| `s_corigliano_pensione_11_gino` | Gino | Galatina | Marescià, comu cazzu se rria a na cosa de quiste? | Maresciallo, come cazzo si arriva a una cosa così? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_corigliano_pensione_12_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Qui i vecchi sono l'unico stipendio fisso, Gino. | — | Stanco, senza ironia |

#### `s_cutrofiano_pignate` — *Le pignate di Cutrofiano* (*Le pignate*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_cutrofiano_pignate_01_mesciu_pasquale` | Mesciu Pasquale | — | Pignate, capase, cutrubbi. A Cutrufianu li facimu de cinquecent'anni. Cu la stessa crita. | Pignatte, capase, orci. A Cutrofiano li facciamo da cinquecento anni. Con la stessa argilla. | — |
| `s_cutrofiano_pignate_02_gino` | Gino | Galatina | E ci ne rumpu una? | E se ne rompo una? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_cutrofiano_pignate_03_mesciu_pasquale` | Mesciu Pasquale | — | Tandu sinti lu primu fessa in cinquecent'anni. | Allora sei il primo fesso in cinquecento anni. | Serio |
| `s_cutrofiano_pignate_04_mesciu_pasquale` | Mesciu Pasquale | — | Va chianu. Ma lu mercatu de Maje chiude a menzadia. | Vai piano. Ma il mercato di Maglie chiude a mezzogiorno. | — |
| `s_cutrofiano_pignate_05_gino` | Gino | Galatina | Chianu ma de pressa. L'ìanu scrivere su la bandiera de lu Salentu. | Piano ma in fretta. Dovrebbero scriverlo sulla bandiera del Salento. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_cutrofiano_pignate_06_venditrice` | Venditrice | — | Tutte sane! Mesciu Pascali sape scocchiare li curieri. | Tutte sane! Mastro Pasquale sa scegliere i corrieri. | — |
| `s_cutrofiano_pignate_07_gino` | Gino | Galatina | Aggiu guidatu comu ci purtava le tazzine de lu serviziu bonu. Aggiu frenatu puru pe' le furmìche. | Ho guidato come se portassi le tazzine del servizio buono. Ho frenato pure per le formiche. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_cutrofiano_pignate_08_venditrice` | Venditrice | — | Comunque una era già rutta. Mesciu Pascali la mette sempre, pe' vidire ci si' onestu. | Comunque una era già rotta. Mastro Pasquale la mette sempre, per vedere se sei onesto. | — |
| `s_cutrofiano_pignate_09_gino` | Gino | Galatina | E iu nu l'aggiu dittu. | E io non l'ho detto. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_cutrofiano_pignate_10_venditrice` | Venditrice | — | Appuntu. Mo' lu sape. | Appunto. Adesso lo sa. | — |

#### `s_galatina_caffe_leccese` — *Giro del caffè in ghiaccio* (*Lu caffè cu lu ghiacciu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_caffe_leccese_01_mamma_nzina` | Mamma Nzina | Galatina | Gino! Sta face nu cautu ca se squaja puru la petra leccese. E tie stai ssettatu sutta a lu ventilatore. | Gino! Fa un caldo che si scioglie pure la pietra leccese. E tu stai seduto sotto il ventilatore. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_galatina_caffe_leccese_02_mamma_nzina` | Mamma Nzina | Galatina | Tre bar ànu chiamatu: ghiacciu e latte de mandorla. Ci rrivi tardi, invece de cafè in ghiacciu porti brodu. E lu brodu a agostu lu bìvenu sulu li milanesi. | Tre bar hanno chiamato: ghiaccio e latte di mandorla. Se arrivi tardi, invece del caffè in ghiaccio porti brodo. E il brodo ad agosto lo bevono solo i milanesi. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_galatina_caffe_leccese_03_gino` | Gino | Galatina | Mà, nui tanimu nu bar. Pecché purtamu la rrobba a l'addhri bar? | Ma', noi abbiamo un bar. Perché portiamo la roba agli altri bar? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_caffe_leccese_04_mamma_nzina` | Mamma Nzina | Galatina | Pecché iddhri pàcanu. Li clienti toi sègnanu. Mena, fusci! | Perché loro pagano. I tuoi clienti segnano. Dai, corri! | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_galatina_caffe_leccese_05_mamma_nzina` | Mamma Nzina (al telefono) | Galatina | Rrivatu tuttu? Lu ghiacciu è sanu? | Arrivato tutto? Il ghiaccio è intero? | Al telefono. La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_galatina_caffe_leccese_06_gino` | Gino | Galatina | Menzu. L'addhru menzu lu tegnu intra a le mutande: aggiu pijatu na curva stretta. | Mezzo. L'altro mezzo ce l'ho nelle mutande: ho preso una curva stretta. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_caffe_leccese_07_mamma_nzina` | Mamma Nzina (al telefono) | Galatina | Va bonu. Armenu pe' na fiata tieni lu sangu friddu. | Va bene. Almeno per una volta hai il sangue freddo. | Al telefono. La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |

#### `s_galatina_finto_maresciallo` — *Il finto maresciallo* (*Lu maresciallu fàusu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_finto_maresciallo_01_nonna_tetta` | Nonna Tetta | Galatina | Gino! Unu vestutu de carabinieri à dittu a Za' Rosina ca la fija à fattu n'incidente. S'à pijatu tuttu l'oru de la dote. | Gino! Uno vestito da carabiniere ha detto a zia Rosina che la figlia ha fatto un incidente. Si è preso tutto l'oro della dote. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_finto_maresciallo_02_gino` | Gino | Galatina | Nonna Tetta, e pecché chiamati a mie? | Nonna Tetta, e perché chiamate me? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_finto_maresciallo_03_nonna_tetta` | Nonna Tetta | Galatina | Za' Rosina à chiamatu a mie. Nepùtema tene li guai soi, e tie sai sempre addù stae la gente. Li carabinieri veri li chiamamu dopu. Prima le cose serie. | Zia Rosina ha chiamato me. Mio nipote ha i suoi guai, e tu sai sempre dove sta la gente. I carabinieri veri li chiamiamo dopo. Prima le cose serie. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_finto_maresciallo_04_nonna_tetta` | Nonna Tetta | Galatina | Moi ete a la villa, cu nu cumpare sou. Fusci! E ci lu piji, nu lu tuccare troppu. Lassalu a Za' Rosina, ca ete peggiu de tie. | Adesso è alla villa, con un suo compare. Corri! E se lo prendi, non toccarlo troppo. Lascialo a zia Rosina, che è peggio di te. | Secca, già col cappotto |
| `s_galatina_finto_maresciallo_05_gino` | Gino | Galatina | Allora lu vattu chianu? | Allora lo picchio piano? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_finto_maresciallo_06_nonna_tetta` | Nonna Tetta | Galatina | Ci t'à criatu! Iu dicu fave e tie capisci piseddhri. Nu lu tuccare: lu pigghi e lu porti a Za' Rosina. | Ma chi ti ha fatto! Io dico una cosa e tu ne capisci un'altra. Non toccarlo: lo prendi e lo porti a zia Rosina. | Spazientita |
| `s_galatina_finto_maresciallo_07_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Bravo Gino. Questo girava per tutto il Salento: Salice, Maglie, Galatina. I vecchi aprono la porta a una divisa. | — | Calmo, stanco, onesto |
| `s_galatina_finto_maresciallo_08_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Dillo a tutti: i carabinieri veri non chiedono mai l'oro. E non chiamano mai per una figlia in ospedale. | — | Calmo, stanco, onesto |
| `s_galatina_finto_maresciallo_09_gino` | Gino | Galatina | Lu dicu a tutti: de lu bar miu passa menzu paese. L'addhru menzu lu avvisa mamma. | Lo dico a tutti: dal mio bar passa mezzo paese. L'altro mezzo lo avvisa mamma. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_finto_maresciallo_10_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Tua madre è più veloce della centrale operativa. L'ho detto anche al comandante. | — | Calmo, stanco, onesto |
| `s_galatina_finto_maresciallo_11_nonna_tetta` | Nonna Tetta | Galatina | Za' Rosina dice ca te ole pe' la niputa. Iu l'aggiu dittu ca no. | Zia Rosina dice che ti vuole per la nipote. Io le ho detto di no. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_finto_maresciallo_12_gino` | Gino | Galatina | Grazie, nonna Tetta. ...Pecché no? | Grazie, nonna Tetta. ...Perché no? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_finto_maresciallo_13_nonna_tetta` | Nonna Tetta | Galatina | Pecché la niputa tene giudiziu. E tie tieni trentadoi anni e li cunti te li face ncora mammata. Scornu. | Perché la nipote ha giudizio. E tu hai trentadue anni e i conti te li fa ancora tua madre. Che vergogna. | Lenta, ordini brevi, ricordi come risposte |

#### `s_galatina_olive` — *Le olive di nonna Tetta* (*Le ulie de la nonna*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_olive_01_nonna_tetta` | Nonna Tetta | Galatina | La Xylella s'à pijatu mezzu ulivetu. Ma l'arberi ca restanu ànu fattu ulie belle. | La Xylella si è presa mezzo uliveto. Ma gli alberi rimasti hanno fatto olive belle. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_olive_02_nonna_tetta` | Nonna Tetta | Galatina | Nepùtema tene addhru a la capu. Pija tie l'Apetta de lu nonnu e portale a lu trappitu de Sujanu. | Mio nipote ha altro per la testa. Prendi tu l'Apetta del nonno e portale al frantoio di Sogliano. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_olive_03_gino` | Gino | Galatina | L'Apetta? Parte ncora? Tene cchiùi anni de mie e de Uccio misi nsieme. | L'Apetta? Parte ancora? Ha più anni di me e di Uccio messi insieme. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_olive_04_nonna_tetta` | Nonna Tetta | Galatina | E la matina parte meju de tie. Ma nu li dire ca ài dubitatu: è permalosa. | E la mattina parte meglio di te. Ma non dirle che hai dubitato: è permalosa. | Lenta, ordini brevi, ricordi come risposte |
| `s_galatina_olive_05_raccoglitore` | Raccoglitore | — | Le cassette suntu pronte. Mena, ca lu trappitu chiude a menzadia! E nu curvare forte, ca l'Apetta se gira comu na tartaruca. | Le cassette sono pronte. Dai, che il frantoio chiude a mezzogiorno! E non curvare forte, che l'Apetta si ribalta come una tartaruga. | — |
| `s_galatina_olive_06_frantoiano` | Frantoiano | — | Ulie sane! Quist'annu l'oju de la nonna Tetta ete lu meju de lu paese. | Olive sane! Quest'anno l'olio di nonna Tetta è il migliore del paese. | Entusiasta |
| `s_galatina_olive_07_gino` | Gino | Galatina | Ci lu dicu. Lu sape già, ma li piace cu se lu sente dire. | Glielo dico. Lo sa già, ma le piace sentirselo dire. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_olive_08_frantoiano` | Frantoiano | — | Dinni puru ca l'annu passatu lu meju era lu meu. Cussì se ncazza e l'annu ca ene torna. | Dille pure che l'anno scorso il migliore era il mio. Così si arrabbia e l'anno prossimo torna. | — |

#### `s_galatina_pasticciotti` — *Pasticciotti a domicilio* (*Pasticciotti a casa*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_pasticciotti_01_zio_cosimo` | Zio Cosimo | Galatina | Gino. Tre vassoi pe' li bar de lu centru. Tre minuti. | Gino. Tre vassoi per i bar del centro. Tre minuti. | Caldo, minimizza, svia sul cibo |
| `s_galatina_pasticciotti_02_gino` | Gino | Galatina | Mesciu Cosimu, iu tegnu nu bar. Mo' fazzu puru le cunsegne a la cuncurrenza? | Mastro Cosimo, io ho un bar. Adesso faccio pure le consegne alla concorrenza? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_pasticciotti_03_zio_cosimo` | Zio Cosimo | Galatina | La cuncurrenza paca. Tie li pasticciotti li pìji a creditu de Natale. | La concorrenza paga. Tu i pasticciotti li prendi a credito da Natale. | Caldo, minimizza, svia sul cibo |
| `s_galatina_pasticciotti_04_gino` | Gino | Galatina | E ci cadu de la Vespetta? | E se cado dalla Vespetta? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_pasticciotti_05_zio_cosimo` | Zio Cosimo | Galatina | Sarva lu vassoiu. Tie te rripari de sulu. | Salva il vassoio. Tu ti aggiusti da solo. | Senza alzare gli occhi |
| `s_galatina_pasticciotti_06_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Tuttu cautu? | Tutto caldo? | Al telefono. Caldo, minimizza, svia sul cibo |
| `s_galatina_pasticciotti_07_gino` | Gino | Galatina | Cautu cautu. Unu l'aggiu pruvatu, pe' cuntrollu. Doi. | Caldissimo. Uno l'ho assaggiato, per controllo. Due. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_pasticciotti_08_zio_cosimo` | Zio Cosimo (al telefono) | Galatina | Lu sapìa. Ne aggiu misu unu de cchiùi. L'addhru lu segnu a lu cuntu tou, ca è già longu. | Lo sapevo. Ne ho messo uno in più. L'altro lo segno sul tuo conto, che è già lungo. | Al telefono. Caldo, minimizza, svia sul cibo |

#### `s_galatina_virtualini` — *Serata ai virtualini* (*Na serata a li virtualini*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_virtualini_01_compare_peppe` | Compare Peppe | — | Uè Gino! Stasira virtualini: Galatina contru Lecce. Cavalli finti, sordi veri! | Ehi Gino! Stasera virtualini: Galatina contro Lecce. Cavalli finti, soldi veri! | — |
| `s_galatina_virtualini_02_gino` | Gino | Galatina | Peppe, aggiu giuratu a mamma ca nu nci tornu. Suntu cavalli disegnati a lu computer. | Peppe, ho giurato a mamma che non ci torno. Sono cavalli disegnati al computer. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_virtualini_03_compare_peppe` | Compare Peppe | — | E allora? Puru certi assessori pàrenu disegnati, e l'imu vutati. Armenu li cavalli fùscenu. | E allora? Pure certi assessori sembrano disegnati, e li abbiamo votati. Almeno i cavalli corrono. | — |
| `s_galatina_virtualini_04_compare_peppe` | Compare Peppe | — | Gioca unu quai, poi pija la Pandora mia e rria a Maje pe' la rivincita! | Gioca uno qui, poi prendi la mia Pandora e vai a Maglie per la rivincita! | — |
| `s_galatina_virtualini_05_compare_peppe` | Compare Peppe | — | Vistu comu gira? Moi mena versu Maje! | Visto come gira? Ora vai verso Maglie! | — |
| `s_galatina_virtualini_06_gino` | Gino | Galatina | Aggiu persu dieci euro, Peppe. E nu giuramentu. | Ho perso dieci euro, Peppe. E un giuramento. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_virtualini_07_compare_peppe` | Compare Peppe | — | Mena, tandu la rivincita te serve cchiùi a tie ca a mie! Iu aggiu persu cinquanta, ma suntu abituatu. | Ma dai, allora la rivincita serve più a te che a me! Io ho perso cinquanta, ma sono abituato. | — |
| `s_galatina_virtualini_08_compare_peppe` | Compare Peppe (al telefono) | — | Gino, la Pandora tira a destra. Nu ete nienti: tieni lu vulante a manca. | Gino, la Pandora tira a destra. Non è niente: tieni il volante a sinistra. | Al telefono. — |
| `s_galatina_virtualini_09_gino` | Gino | Galatina | Quantu a manca? | Quanto a sinistra? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatina_virtualini_10_compare_peppe` | Compare Peppe (al telefono) | — | Tantu. Tantu tantu. E ci freni, prea. | Tanto. Tanto tanto. E se freni, prega. | Al telefono. — |
| `s_galatina_virtualini_11_gino` | Gino | Galatina | Vau a Maje tuttu stortu e senza freni. Comu li cunti de lu bar. | Vado a Maglie tutto storto e senza freni. Come i conti del bar. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_galatone_mozart` — *Il Mozart di Galatone* (*Lu Mozart de Galàtune*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatone_mozart_01_il_collezionista` | Il collezionista | Italiano (Lecce bene) | Ammiri pure: un Mozart in bronzo, autentico! Pagato duemila euro a due gentiluomini di Galatone. | — | — |
| `s_galatone_mozart_02_gino` | Gino | Galatina | Quiddhru ete lu cantante de lu lungomare de Caddhripuli. Mozart nu purtava l'occhiali de sule. E mancu la camisa aperta finu a lu viddhricu. | Quello è il cantante del lungomare di Gallipoli. Mozart non portava gli occhiali da sole. E nemmeno la camicia aperta fino all'ombelico. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatone_mozart_03_il_collezionista` | Il collezionista | Italiano (Lecce bene) | ...Ecco perché non gli trovavo il violino. E i due gentiluomini stanno tornando: mi hanno promesso un Beethoven. | — | — |
| `s_galatone_mozart_04_ladro_di_galatone` | Ladro di Galatone | Galatone | Dottore! V'imu purtatu Beethoven! Ete nu picca cchiùi beddhru de lu sindacu de Nardò, ma ete iddhru. ...Mmerda, lu barista de Galatina! Quiddhru canusce a tutti! Compà, fusci! | Dottore! Le abbiamo portato Beethoven! È un po' più bello del sindaco di Nardò, ma è lui. ...Merda, il barista di Galatina! Quello conosce tutti! Compare, scappa! | — |
| `s_galatone_mozart_05_gino` | Gino | Galatina | Allora, Mozart: se torna a Caddhripuli. Tie stai cittu e guarda lu mare. E nu cantare, pe' piacìre. | Allora, Mozart: si torna a Gallipoli. Tu stai zitto e guarda il mare. E non cantare, per favore. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatone_mozart_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Li piedi l'ànu lassati sopra a lu basamentu. Moi lu turnamu a postu. | I piedi li hanno lasciati sul basamento. Ora lo rimettiamo a posto. | Asciutto |
| `s_galatone_mozart_07_gino` | Gino | Galatina | Armenu stavota nu è fusciutu. | Almeno stavolta non è scappato. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatone_mozart_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Senza piedi nu fusce ciujeddhri. | Senza piedi non scappa nessuno. | Poche parole, pause, umorismo asciutto e amaro |

#### `s_galatone_trattore` — *Il trattore di Galatone* (*Lu trattore de Galàtune*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatone_trattore_01_compare_saro` | Compare Saro | — | Me dole la schena e nu pozzu guidare. Porta stu trattore a l'ulivetu e poi a lu trappitu de Sujanu. | Mi fa male la schiena e non posso guidare. Porta questo trattore all'uliveto e poi al frantoio di Sogliano. | — |
| `s_galatone_trattore_02_compare_saro` | Compare Saro | — | Va chianu. Ete cchiùi vecchiu de tie, e funziona meju. Comu mie. | Vai piano. È più vecchio di te, e funziona meglio. Come me. | — |
| `s_galatone_trattore_03_compare_saro` | Compare Saro | — | E ci me lu graffi, l'ulivetu te lu fazzu zappare cu le mani. | E se me lo graffi, l'uliveto te lo faccio zappare con le mani. | Calmo. Non scherza |
| `s_galatone_trattore_04_gino` | Gino | Galatina | Na Lamborghini! Crai a lu bar lu cuntu a tutti. Ca è nu trattore nu lu dicu. | Una Lamborghini! Domani al bar lo racconto a tutti. Che è un trattore non lo dico. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_galatone_trattore_05_gino` | Gino | Galatina | Vinti a l'ura. M'à passatu na signura cu la bicicletta. M'à puru mandatu a fanculu. Cu affettu. | Venti all'ora. Mi ha sorpassato una signora in bicicletta. Mi ha pure mandato a fanculo. Con affetto. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_gallipoli_pesce` — *Pesce fresco per Nardò* (*Pisce friscu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pesce_01_pescivendolo` | Pescivendolo | — | Rizzi, cozze, scampi. Lu pisce de Caddhripuli se mangia la matina stessa, o ete peccatu. | Ricci, cozze, scampi. Il pesce di Gallipoli si mangia la mattina stessa, o è peccato. | — |
| `s_gallipoli_pesce_02_gino` | Gino | Galatina | La matina stessa. Su' le sei: a st'ura iu aggiu già fattu trenta cafè e sentutu trenta lamenti. | La mattina stessa. Sono le sei: a quest'ora io ho già fatto trenta caffè e sentito trenta lamentele. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pesce_03_pescivendolo` | Pescivendolo | — | Ci nu sape de mare quannu rria, a Nardò te lu mènanu a la capu. | Se non sa di mare quando arriva, a Nardò te lo tirano in testa. | — |
| `s_gallipoli_pesce_04_cuoco` | Cuoco | — | Sape de mare. Stasira crudu pe' tutti. | Sa di mare. Stasera crudo per tutti. | — |
| `s_gallipoli_pesce_05_gino` | Gino | Galatina | Puru pe' l'autista? | Anche per l'autista? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pesce_06_cuoco` | Cuoco | — | L'autista lava li piatti. Tantu sape de pisce puru iddhru. | L'autista lava i piatti. Tanto sa di pesce pure lui. | — |

#### `s_gallipoli_pirati` — *I pirati del porto* (*Li pirati de lu portu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pirati_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stanotte ànu rrubbatu doi motori. Suntu sempre li stessi carusi, a lu molu. Fessa e senza rispettu. | Stanotte hanno rubato due motori. Sono sempre gli stessi ragazzi, al molo. Fessi e senza rispetto. | Poche parole, pause, umorismo asciutto e amaro |
| `s_gallipoli_pirati_02_gino` | Gino | Galatina | A li tempi vosci le sigarette, mo' li motori. Lu cuntrabbandu s'à mudernizzatu. | Ai vostri tempi le sigarette, adesso i motori. Il contrabbando si è modernizzato. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pirati_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | A li tempi mei nu se rrubbava a li piscaturi. Se rrubbava a lu Statu. | Ai miei tempi non si rubava ai pescatori. Si rubava allo Stato. | Serissimo |
| `s_gallipoli_pirati_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Bravu. Li motori suntu sani. Crai se pesca: lu mare è na taula. | Bravo. I motori sono sani. Domani si pesca: il mare è piatto come un tavolo. | Poche parole, pause, umorismo asciutto e amaro |
| `s_gallipoli_pirati_05_gino` | Gino | Galatina | Me purtati a piscare? | Mi porta a pescare? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pirati_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | No. | No. | Poche parole, pause, umorismo asciutto e amaro |
| `s_gallipoli_pirati_07_gino` | Gino | Galatina | Pecché? | Perché? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pirati_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Pecché cunti. Li pisci te sèntenu finu a Corfù. | Perché parli. I pesci ti sentono fino a Corfù. | Poche parole, pause, umorismo asciutto e amaro |

#### `s_gallipoli_pollaio` — *La casa pollaio* (*La casa de li puddhri*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pollaio_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Diciassette milanesi intra na casa pe' nove. Lu padrone ole cinquanta euro a testa pe' lu bagnu. | Diciassette milanesi in una casa per nove. Il padrone vuole cinquanta euro a testa per il bagno. | Poche parole, pause, ride delle cose gravi |
| `s_gallipoli_pollaio_02_gino` | Gino | Galatina | Cinquanta euro pe' lu bagnu? Iu a lu bar lu bagnu lu dau aggratis. Basta ca se pìjanu armenu nu cafè. | Cinquanta euro per il bagno? Io al bar il bagno lo do gratis. Basta che si prendano almeno un caffè. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pollaio_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quiddhri de lu padrone suntu a lu molu. Mmènali fore e porta li turisti a Nardò, a nu postu onestu. | Quelli del padrone sono al molo. Buttali fuori e porta i turisti a Nardò, in un posto onesto. | Poche parole, pause, umorismo asciutto e amaro |
| `s_gallipoli_pollaio_04_turista` | Turista | Italiano (Milano) | Scusi, questo è un tour organizzato? | — | — |
| `s_gallipoli_pollaio_05_gino` | Gino | Galatina | Sine. Se chiama «evacuazione». Lu cazzottu de benvenutu era cumpresu. | Sì. Si chiama «evacuazione». Il cazzotto di benvenuto era compreso. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pollaio_06_turista` | Turista | Italiano (Milano) | Che bello! Gli mettiamo cinque stelle. | — | — |
| `s_gallipoli_pollaio_07_turista` | Turista | Italiano (Milano) | Che vacanza autentica! Il mare, la pizzica, la rissa sul molo. L'anno prossimo torniamo! | — | Milanese entusiasta |
| `s_gallipoli_pollaio_08_gino` | Gino | Galatina | Bonu. E in quanti siti? | Bene. E in quanti siete? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gallipoli_pollaio_09_turista` | Turista | Italiano (Milano) | In diciotto. Ma ci stringiamo. | — | — |
| `s_gallipoli_pollaio_10_gino` | Gino | Galatina | Ve preparu lu bagnu. Cinquanta euro. | Vi preparo il bagno. Cinquanta euro. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_gino_01_debiti` — *I debiti del Bar Sport* (*Li debiti de lu Bar Sport*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gino_01_debiti_01_mamma_nzina` | Mamma Nzina | Galatina | Gino! È binutu unu de Scrascia. Dice ca tene le cambiali de lu bar. Ce cambiali, Gino? | Gino! È venuto uno di Scrascia. Dice che ha le cambiali del bar. Che cambiali, Gino? | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_01_debiti_02_gino` | Gino | Galatina | Nienti, mà. Na cosa piccinna. A li virtualini. | Niente, ma'. Una cosa piccola. Ai virtualini. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_01_debiti_03_mamma_nzina` | Mamma Nzina | Galatina | Na cosa piccinna? Ci nu pachi stasira, ne chiùdenu. Stu bar l'à apertu sìrata cu la liquidazione! | Una cosa piccola? Se non paghi stasera, ci chiudono. Questo bar l'ha aperto tuo padre con la liquidazione! | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_01_debiti_04_mamma_nzina` | Mamma Nzina | Galatina | Gino. Suntu cavalli disegnati. | Gino. Sono cavalli disegnati. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_01_debiti_05_gino` | Gino | Galatina | Lu sacciu, cazzu! Ma unu se chiamava «Galatina Bella». Comu facìa cu nu lu giocu? Era patriottismu! | Lo so, cazzo! Ma uno si chiamava «Galatina Bella». Come facevo a non giocarlo? Era patriottismo! | Forte, allegro, una frase vera di passaggio |
| `s_gino_01_debiti_06_gino` | Gino | Galatina | Mo' vau a la Sala Slot e nci le dicu quattru. | Adesso vado alla Sala Slot e gliene dico quattro. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_01_debiti_07_mamma_nzina` | Mamma Nzina | Galatina | Tie? Lu cacarone ca chiangìa pe' na puntura? ...Pìjate lu fierru de la saracinesca. | Tu? Il fifone che piangeva per un'iniezione? ...Prenditi il ferro della saracinesca. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_01_debiti_08_esattore` | Esattore | Lecce | Lu barista! Tantu chiacchiari, quantu si fessa. Criti ca li debiti toi se cancellanu a chiacchiere? | Il barista! Tanto chiacchieri, quanto sei fesso. Credi che i tuoi debiti si cancellino a chiacchiere? | Falsa educazione, commenta i danni come il meteo |
| `s_gino_01_debiti_09_gino` | Gino | Galatina | Li virtualini vosci suntu truccati. Dàtime le cambiali mei e la spicciamu quai. | I vostri virtualini sono truccati. Datemi le mie cambiali e la finiamo qui. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_01_debiti_10_esattore` | Esattore | Lecce | Truccati? Nui li chiamamu «ottimizzati». Carusi! Ottimizzàtelu puru a iddhru! | Truccati? Noi li chiamiamo «ottimizzati». Ragazzi! Ottimizzate pure lui! | Falsa educazione, commenta i danni come il meteo |
| `s_gino_01_debiti_11_mamma_nzina` | Mamma Nzina | Galatina | Stracciate. Mo' giura ca a li virtualini nu nci torni cchiùi. | Stracciate. Adesso giura che ai virtualini non ci torni più. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_01_debiti_12_gino` | Gino | Galatina | Giuru, mà. Subbra a lu bar. | Giuro, ma'. Sul bar. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_01_debiti_13_gino` | Gino | Galatina | ...A menu ca nu nc'è n'addhru cavallu cu nu nome bellu. | ...A meno che non ci sia un altro cavallo con un nome bello. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_01_debiti_14_mamma_nzina` | Mamma Nzina | Galatina | Gino, sinti nu fessa. | Gino, sei un fesso. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_01_debiti_15_gino` | Gino | Galatina | Lu sacciu. Ma lu cafè pe' tie, mà, ete aggratis. Pe' sempre. Cioè, pe' nu mese. Cioè, finu a giovedì. | Lo so. Ma il caffè per te, ma', è gratis. Per sempre. Cioè, per un mese. Cioè, fino a giovedì. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_01_debiti_16_mamma_nzina` | Mamma Nzina | Galatina | Lu bar ete miu, fessa. | Il bar è mio, scemo. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |

#### `s_gino_02_torneo_briscola` — *La sera della Briscola* (*La briscula de la piazza*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gino_02_torneo_briscola_01_mamma_nzina` | Mamma Nzina | Galatina | Gino, disastru! Stasira tanimu lu torneu de briscula cu l'anziani de Sampietru, e quiddhri de Scrascia s'ànu pijatu lu furgone cu la birra e lu cafè! | Gino, disastro! Stasera abbiamo il torneo di briscola con gli anziani di San Pietro, e quelli di Scrascia si sono presi il furgone con la birra e il caffè! | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_02_torneo_briscola_02_gino` | Gino | Galatina | Nu torneu de briscula senza birra? | Un torneo di briscola senza birra? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_02_torneo_briscola_03_mamma_nzina` | Mamma Nzina | Galatina | Senza birra l'anziani se mìntenu a cuntare de politica. E finisce a sèggie n'faccia. | Senza birra gli anziani si mettono a parlare di politica. E finisce a sedie in faccia. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_02_torneo_briscola_04_gino` | Gino | Galatina | Addù l'ànu purtatu? | Dove l'hanno portato? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_02_torneo_briscola_05_mamma_nzina` | Mamma Nzina | Galatina | Sutta la Guja de Sulìtu. Mena, mezz'ora! Poi Zi' Ntoni se ncazza, e nu lu ferma ciuvieddhri. | Sotto la Guglia di Soleto. Sbrigati, mezz'ora! Poi zio Antonio si incazza, e non lo ferma nessuno. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_02_torneo_briscola_06_mamma_nzina` | Mamma Nzina | Galatina | Lampu! Le buttije suntu ncora frische! Stasira se scioca finu a menzanotte! | Caspita! Le bottiglie sono ancora fresche! Stasera si gioca fino a mezzanotte! | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_02_torneo_briscola_07_gino` | Gino | Galatina | E ci vince, stasira? | E chi vince, stasera? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_02_torneo_briscola_08_mamma_nzina` | Mamma Nzina | Galatina | Sempre lu stessu: Zi' Ntoni, novantadoi anni. Bara. | Sempre lo stesso: zio Antonio, novantadue anni. Bara. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_02_torneo_briscola_09_gino` | Gino | Galatina | Bara a briscula a novantadoi anni? | Bara a briscola a novantadue anni? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_gino_02_torneo_briscola_10_mamma_nzina` | Mamma Nzina | Galatina | Ete l'unicu sport ca li resta. E nu paca mai lu cafè. Lu tirchiu è comu lu puercu: è buenu dopu muertu. | È l'unico sport che gli resta. E non paga mai il caffè. L'avaro è come il maiale: è buono da morto. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_gino_02_torneo_briscola_11_mamma_nzina` | Mamma Nzina | Galatina | Ah: passa de Don Mimmu a l'officina. À dumandatu de tie. | Ah: passa da Don Mimmo in officina. Ha chiesto di te. | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |

#### `s_greco_01_soffiata` — *La soffiata del Maresciallo* (*La suffiata de lu Maresciallu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_greco_01_soffiata_01_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Gino, fermati un minuto. Dal tuo bar passa tutta Galatina, e tu ascolti anche quando fai finta di asciugare le tazzine. | — | Calmo, stanco, onesto |
| `s_greco_01_soffiata_02_gino` | Gino | Galatina | Marescià, ci ve vìdenu cu mie, a vui ve llèvanu la pensione. E a mie li clienti. | Maresciallo, se vi vedono con me, a voi tolgono la pensione. E a me i clienti. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_greco_01_soffiata_03_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Mi mancano sei mesi. Se me la tolgono, vado a pescare. I pesci almeno non firmano carte. | — | Calmo, stanco, onesto |
| `s_greco_01_soffiata_04_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | L'avvocato Carrozzo mi blocca ogni carta in procura. Ma stasera a Corigliano passa il corriere di Scrascia, con le bustarelle per i permessi di Porto Selvaggio. | — | Calmo, stanco, onesto |
| `s_greco_01_soffiata_05_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Portami la cartella qui alla Villetta. Io non so niente. | — | Calmo, stanco, onesto |
| `s_greco_01_soffiata_06_gino` | Gino | Galatina | Vui nu sapiti nienti, e iu su' barista: nu sacciu nienti pe' mestiere. | Voi non sapete niente, e io sono barista: non so niente di mestiere. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_greco_01_soffiata_07_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Qui dentro c'è anche la firma dell'ingegner Marra. Quello che disegna il resort. | — | Calmo, stanco, onesto |
| `s_greco_01_soffiata_08_gino` | Gino | Galatina | Quiddhru ca ole lu cimentu a Portu Selvaggiu? Quiddhru face nu parcheggiu puru su la luna. A pacamentu. | Quello che vuole il cemento a Porto Selvaggio? Quello fa un parcheggio pure sulla luna. A pagamento. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_greco_01_soffiata_09_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Stai pronto, Gino. Quando arriviamo a Lecce, questo fascicolo fa saltare tutto. | — | Calmo, stanco, onesto |

#### `s_greco_02_retata_copertino` — *Retata a Copertino* (*La retata a Cupirtinu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_greco_02_retata_copertino_01_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Gino, dopo il colpo a Lecce l'avvocato Carrozzo sta traslocando tutti i timbri falsi a Copertino, davanti al Castello. | — | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_02_gino` | Gino | Galatina | Ma quanti timbri tene stu Carrozzo? | Ma quanti timbri ha questo Carrozzo? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_greco_02_retata_copertino_03_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Più della Prefettura. E funzionano meglio. | — | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_04_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Se bruciano le carte prima che arrivi la pattuglia, perdiamo tutto. Vai a Copertino. | — | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_05_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Furgone intatto e timbri sequestrati. Carrozzo stavolta non può insabbiare niente. | — | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_06_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Grazie, Gino. E questa non me la segnare sul conto. | — | Calmo, stanco, onesto |
| `s_greco_02_retata_copertino_07_gino` | Gino | Galatina | Marescià, vui me duviti vintidoi cafè de lu duemilaedicianove. | Maresciallo, voi mi dovete ventidue caffè dal duemiladiciannove. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_greco_02_retata_copertino_08_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Ventitré. Stamattina non ho pagato. | — | Calmo, stanco, onesto |

#### `s_lecce_cartapesta` — *Il santo di cartapesta* (*Lu santu de cartapesta*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_lecce_cartapesta_01_mastro_cartapestaio` | Mastro cartapestaio | — | Carta, colla e gessu. Tre misi de fatìa pe' sta statua de Santu Paulu. | Carta, colla e gesso. Tre mesi di lavoro per questa statua di San Paolo. | — |
| `s_lecce_cartapesta_02_gino` | Gino | Galatina | Tre misi de fatìa. E iu l'aggiu purtare a Galatina intra vinti minuti. Tranquillu. | Tre mesi di lavoro. E io devo portarla a Galatina in venti minuti. Tranquillo. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_cartapesta_03_mastro_cartapestaio` | Mastro cartapestaio | — | Padre Vito la spetta a Galatina. Ci la rumpi, nu turnare a Lecce. Anzi, nu turnare propriu. | Padre Vito la aspetta a Galatina. Se la rompi, non tornare a Lecce. Anzi, non tornare proprio. | Senza sorridere |
| `s_lecce_cartapesta_04_gino` | Gino | Galatina | Vau chianu su le fosse. Cioè, nci provu: Lecce è na fossa cu quarche strata ntornu. | Vado piano sulle buche. Cioè, ci provo: Lecce è una buca con qualche strada intorno. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_cartapesta_05_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | È perfetta. La porteremo in processione il 29 giugno. | — | Ironia secca, prudente, mai predica |
| `s_lecce_cartapesta_06_gino` | Gino | Galatina | Aggiu guidatu comu ci a retu tenìa mamma. Cu la cucchiara a manu. | Ho guidato come se dietro avessi mamma. Col mestolo in mano. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_cartapesta_07_padre_vito` | Padre Vito | Italiano colto, cadenza salentina | Hai fatto bene. Il mastro avrebbe chiamato prima me. E poi tua madre. | — | Ironia secca, prudente, mai predica |

#### `s_lecce_taxi` — *Taxi barocco* (*Lu taxi de lu barroccu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_lecce_taxi_01_tassista` | Tassista | — | Me dole la schena... Fàmme lu piacìre, porta tie li turisti osce. Lu taxi lu sai guidare? | Mi fa male la schiena... Fammi il favore, porta tu i turisti oggi. Il taxi lo sai guidare? | — |
| `s_lecce_taxi_02_gino` | Gino | Galatina | Fazzu cinquanta cafè prima de le ottu, cu la gente ca me grida de tutte le parti. Lecce nu me face paura. | Faccio cinquanta caffè prima delle otto, con la gente che mi grida da tutte le parti. Lecce non mi fa paura. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_taxi_03_tassista` | Tassista | — | Lecce ete cchiùi difficile. Quai la gente attraversa quannu li pare. E ci la mmesti, la curpa ete toa. Puru ci ete mbriaca. | Lecce è più difficile. Qui la gente attraversa quando le pare. E se la investi, la colpa è tua. Anche se è ubriaca. | — |
| `s_lecce_taxi_04_turista_inglese` | Turista inglese | Inglese (turista straniera) | Hello! Santa Croce, please? The baroque church! | — | — |
| `s_lecce_taxi_05_gino` | Gino | Galatina | Yes! Sali, sali. Welcome to the Florence of the South. | — | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_taxi_06_turista_inglese` | Turista inglese | Inglese (turista straniera) | Florence? Is it far? | — | — |
| `s_lecce_taxi_07_gino` | Gino | Galatina | No, no. It's a... compliment. Sort of. Never say it to a Florentine. | — | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_taxi_08_turista_inglese` | Turista inglese | Inglese (turista straniera) | Wow... it looks like lace made of stone! | — | — |
| `s_lecce_taxi_09_gino` | Gino | Galatina | Pietra leccese. Very soft. Very old. Like my customers. | — | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_lecce_taxi_10_turista_inglese` | Turista inglese | Inglese (turista straniera) | Grazie! This is for you. | — | — |
| `s_lecce_taxi_11_gino` | Gino | Galatina | ...Two euros. Thank you. Come to my bar in Galatina. Coffee with ice. Is mandatory. Is the law. | — | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_leuca_litoranea` — *La litoranea in Vespa* (*La litoranea*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_leuca_litoranea_01_giovane` | Giovane | — | La litoranea Leuca–Otrantu ete la strata cchiùi bella de lu mundu. Iu la fazzu in diciottu minuti. Tie? | La litoranea Leuca–Otranto è la strada più bella del mondo. Io la faccio in diciotto minuti. Tu? | — |
| `s_leuca_litoranea_02_gino` | Gino | Galatina | Iu la fazzu guardandu lu panorama. | Io la faccio guardando il panorama. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_leuca_litoranea_03_giovane` | Giovane | — | Tandu nci metti tre giorni, nonnu. | Allora ci metti tre giorni, nonno. | — |
| `s_leuca_litoranea_04_gino` | Gino | Galatina | Chiàmame n'addhra fiata nonnu, e lu panorama te lu fazzu vidire de lu fundu de la scogliera. | Chiamami un'altra volta nonno e il panorama te lo faccio vedere dal fondo della scogliera. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_leuca_litoranea_05_giovane` | Giovane | — | Uh, lu barista s'à ncazzatu! Va bonu, va bonu. Diciottu minuti... nonnu. | Uh, il barista si è incazzato! Va bene, va bene. Diciotto minuti... nonno. | Ride e scappa |

#### `s_maglie_mercato` — *Il furgone di Maglie* (*Lu furgone de Maje*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_maglie_mercato_01_mesciu_pippi` | Mesciu Pippi | — | Carusu, aiutame! M'ànu rrubbatu lu Ducatone cu tutta la merce de lu mercatu! | Ragazzo, aiutami! Mi hanno rubato il Ducatone con tutta la merce del mercato! | — |
| `s_maglie_mercato_02_gino` | Gino | Galatina | Ce merce era? | Che merce era? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_maglie_mercato_03_mesciu_pippi` | Mesciu Pippi | — | Calzetti, mutande e pignate. | Calzini, mutande e pignatte. | — |
| `s_maglie_mercato_04_gino` | Gino | Galatina | Tre delinquenti pe' rrubbare mutande. | Tre delinquenti per rubare mutande. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_maglie_mercato_05_mesciu_pippi` | Mesciu Pippi | — | La crisi, fiju miu. Ci nu tene sordi, se rrobba le mutande. Ci li tene, se rrobba li Comuni. | La crisi, figlio mio. Chi non ha soldi si ruba le mutande. Chi li ha si ruba i Comuni. | Asciutto |
| `s_maglie_mercato_06_mesciu_pippi` | Mesciu Pippi | — | Li ànu visti a Via San Giuseppe. | Li hanno visti in Via San Giuseppe. | — |
| `s_maglie_mercato_07_mesciu_pippi` | Mesciu Pippi | — | Lu furgone miu! Mancu nu graffiu! Maje nu se scorda de ci aiuta. | Il mio furgone! Neanche un graffio! Maglie non si scorda di chi aiuta. | — |
| `s_maglie_mercato_08_gino` | Gino | Galatina | Pozzu tenire nu paru de calzetti pe' ricordu? | Posso tenere un paio di calzini come ricordo? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_maglie_mercato_09_mesciu_pippi` | Mesciu Pippi | — | Pìjate li calzetti. Le mutande no: quiddhre se pàcanu. Puru li eroi. | Prenditi i calzini. Le mutande no: quelle si pagano. Pure gli eroi. | — |

#### `s_marra_01_progetto` — *L'architetto del cemento* (*L'architettu de lu cementu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_marra_01_progetto_01_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Gino, sei a Lecce? Bene. Dalle carte di Carrozzo salta fuori un nome: ingegner Corrado Marra. È lui la mente del resort di cemento a Porto Selvaggio. | — | Al telefono. Rapida, pratica, impaziente |
| `s_marra_01_progetto_02_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | Alle sei incontra gli uomini di Scrascia davanti a Santa Croce, con le varianti truccate. Uccio non può. Prendi tu i rilievi. | — | Al telefono. Rapida, pratica, impaziente |
| `s_marra_01_progetto_03_gino` | Gino | Galatina | N'ingegnere ca ole cu mmura na pineta. Ce fantasia. | Un ingegnere che vuole murare una pineta. Che fantasia. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_marra_01_progetto_04_ninetta` | Ninetta (al telefono) | Italiano veloce (radio), qualche parola griko | È un ingegnere di qui. La fantasia non è richiesta. Il cemento sì. | — | Al telefono. Rapida, pratica, impaziente |
| `s_marra_01_progetto_05_ing_marra` | Ing. Marra | — | Chi è questo? Avevo detto massima discrezione! Io sono un professionista, non un bandito di paese! | — | Giacca bianca, scandalizzato |
| `s_marra_01_progetto_06_gino` | Gino | Galatina | Iu su' barista de paese, ca è peggiu: nui sapimu tuttu. Dàtime li disegni, ingegnè, o ve li fazzu gnuttire rutulati. | Io sono barista di paese, che è peggio: noi sappiamo tutto. Mi dia i disegni, ingegnere, o glieli faccio ingoiare arrotolati. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_marra_01_progetto_07_ing_marra` | Ing. Marra | — | Ragazzi, toglietemelo davanti! Ma non sulla giacca, è di lino! | — | — |
| `s_marra_01_progetto_08_ing_marra` | Ing. Marra | — | Fermo, fermo! Prendi la chiavetta, prendi tutto! Se Scrascia scopre che ho perso i progetti, mi fa sparire prima di domani... | — | In ginocchio, terrorizzato |
| `s_marra_01_progetto_09_gino` | Gino | Galatina | Pensàtinci prima de firmare, la prossima fiata. E sparìti de Lecce: cu sta giacca janca ve vìdenu de Brindisi. Puru li cucali. | Ci pensi prima di firmare, la prossima volta. E sparisca da Lecce: con questa giacca bianca la vedono da Brindisi. Pure i gabbiani. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_marra_02_tradimento` — *Il tradimento dell'Ingegnere* (*Lu tradimentu de Marra*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_marra_02_tradimento_01_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Gino! L'ingegner Marra mi ha chiamato disperato: vuole testimoniare contro Scrascia, ma i suoi uomini l'hanno bloccato al porto di Otranto. | — | Calmo, stanco, onesto |
| `s_marra_02_tradimento_02_gino` | Gino | Galatina | Marra? Quiddhru ca m'à chiamatu «bandito di paese»? Lassàmulu ddhrai n'uretta, ca li face bene. | Marra? Quello che mi ha chiamato «bandito di paese»? Lasciamolo lì un'oretta, che gli fa bene. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_marra_02_tradimento_03_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Quello. Corri al porto e portalo vivo qui sotto il Castello. Se muore, perdiamo il testimone. | — | Calmo, stanco, onesto |
| `s_marra_02_tradimento_04_ing_marra` | Ing. Marra | — | Grazie al cielo! Scrascia è impazzito, volevano buttarmi a mare! Portami subito dal Maresciallo, firmo tutto! | — | — |
| `s_marra_02_tradimento_05_gino` | Gino | Galatina | Ingegnè, lu barista de paese ve saluta. Camenàti. E chiudìtive la giacca, ca ve trema. | Ingegnere, il barista di paese la saluta. Cammini. E si chiuda la giacca, che le trema. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_marra_02_tradimento_06_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Eccolo qua. Ingegnere, stasera dorme al sicuro, e domattina parla col giudice. | — | Calmo, stanco, onesto |
| `s_marra_02_tradimento_07_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Gino, con la testimonianza di Marra Scrascia ha i giorni contati. | — | Calmo, stanco, onesto |
| `s_marra_02_tradimento_08_gino` | Gino | Galatina | E Marra, ce fine face? | E Marra, che fine fa? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_marra_02_tradimento_09_maresciallo_greco` | Maresciallo Greco | Italiano (i carabinieri parlano sempre italiano) | Marra ha una cella. Senza vista mare. | — | Calmo, stanco, onesto |

#### `s_melpignano_tamburelli` — *Tamburelli per la Notte* (*Tamburrieddhri*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_melpignano_tamburelli_01_la_tamburellista` | La tamburellista | — | Lu concertone ncigna fra dece minuti e li tamburrieddhri suntu restati a Curiànu e a Sulìtu! | Il concertone comincia fra dieci minuti e i tamburelli sono rimasti a Corigliano e a Soleto! | — |
| `s_melpignano_tamburelli_02_gino` | Gino | Galatina | Comu cazzu se scordanu li tamburrieddhri a na festa de tamburrieddhri? | Come cazzo si dimenticano i tamburelli a una festa di tamburelli? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_melpignano_tamburelli_03_la_tamburellista` | La tamburellista | — | Comu lu telefunu: lu tieni sempre, e poi no. Mena, fusci! | Come il telefono: lo hai sempre, e poi no. Sbrigati, corri! | — |
| `s_melpignano_tamburelli_04_la_tamburellista` | La tamburellista (al telefono) | — | Gino! Lu presentatore sta cunta barzellette pe' perdere tempu. Ete na tortura. La gente sta chiange. Fusci! | Gino! Il presentatore sta raccontando barzellette per perdere tempo. È una tortura. La gente sta piangendo. Corri! | Al telefono. — |
| `s_melpignano_tamburelli_05_gino` | Gino | Galatina | Sta rriu! Dinni cu cunta quiddhra de lu carabinieri: dura de cchiùi e ete uguale a tutte l'addhre. | Arrivo! Digli di raccontare quella del carabiniere: dura di più ed è uguale a tutte le altre. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_melpignano_tamburelli_06_la_tamburellista` | La tamburellista | — | Giusti giusti! Sienti? Mo' sì ca la pizzica pote ncignare. | Giusti giusti! Senti? Adesso sì che la pizzica può cominciare. | Esultante |
| `s_melpignano_tamburelli_07_gino` | Gino | Galatina | E iu? Abballu? | E io? Ballo? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_melpignano_tamburelli_08_la_tamburellista` | La tamburellista | — | Tie? Cu quiddhri piedi de barista? Sempre a retu a lu bancu: pari na sèggia mbriaca. Batti le mani. | Tu? Con quei piedi da barista? Sempre dietro al banco: sembri una sedia ubriaca. Batti le mani. | — |

#### `s_mimmo_01_alfa_rubata` — *L'Alfa Remo di Don Mimmo* (*L'Alfa de Don Mimmu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_mimmo_01_alfa_rubata_01_don_mimmo` | Don Mimmo | Galatina | Gino. Tie sai sempre tuttu prima de l'addhri. Stanotte m'ànu rrubbatu l'Alfa. Tre misi de fatìa. | Gino. Tu sai sempre tutto prima degli altri. Stanotte mi hanno rubato l'Alfa. Tre mesi di lavoro. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_02_gino` | Gino | Galatina | Ci è statu? | Chi è stato? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_mimmo_01_alfa_rubata_03_don_mimmo` | Don Mimmo | Galatina | Li Fiacchi. L'ànu purtata a la Masseria Li Ragni. | I Fiacchi. L'hanno portata alla Masseria Li Ragni. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_04_gino` | Gino | Galatina | A Li Ragni? Ddhrai me canùscenu: li portu li cafè a li matrimoni. Macari me fannu lu scuntu. | Ai Ragni? Lì mi conoscono: gli porto i caffè ai matrimoni. Magari mi fanno lo sconto. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_mimmo_01_alfa_rubata_05_don_mimmo` | Don Mimmo | Galatina | Riportamela sana. Quiddhra machina tene cchiùi anima de certi cristiani. E de tutti li Fiacchi messi nsieme. | Riportamela sana. Quella macchina ha più anima di certe persone. E di tutti i Fiacchi messi insieme. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_06_don_mimmo` | Don Mimmo | Galatina | Sienti comu canta. Mancu nu graffiu. | Senti come canta. Neanche un graffio. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_07_gino` | Gino | Galatina | Canta? A mie me pare ca tossisce. | Canta? A me sembra che tossisca. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_mimmo_01_alfa_rubata_08_don_mimmo` | Don Mimmo | Galatina | Tossisce pecché l'ànu guidata li fessa. Cu tie respira. Cu mie canta. | Tossisce perché l'hanno guidata i fessi. Con te respira. Con me canta. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_01_alfa_rubata_09_don_mimmo` | Don Mimmo | Galatina | Quannu uèi elaborare na machina, cambiare culure o rinforzare la carrozzeria, fèrmate quai. | Quando vuoi elaborare una macchina, cambiare colore o rinforzare la carrozzeria, fermati qui. | Appassionato di motori, parla dei pezzi come di persone |

#### `s_mimmo_02_pezzi_gallipoli` — *Ricambi da Gallipoli* (*Li pezzi te Caddhripuli*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_mimmo_02_pezzi_gallipoli_01_don_mimmo` | Don Mimmo | Galatina | Gino, n'atru piacìre: a Caddhripuli, a l'officina de lu portu, tènenu li carburatori doppi pe' la gara. | Gino, un altro favore: a Gallipoli, all'officina del porto, hanno i carburatori doppi per la gara. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_02_pezzi_gallipoli_02_gino` | Gino | Galatina | Carburatori doppi. Li muntamu su la machina de lu cafè? | Carburatori doppi. Li montiamo sulla macchina del caffè? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_mimmo_02_pezzi_gallipoli_03_don_mimmo` | Don Mimmo | Galatina | La machina de lu cafè toa nu tene bisognu de carburatori. Tene bisognu de n'esorcista. | La tua macchina del caffè non ha bisogno di carburatori. Ha bisogno di un esorcista. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_02_pezzi_gallipoli_04_don_mimmo` | Don Mimmo | Galatina | Pija lu furgone. E sta' attentu a la strata de Nardò: quiddhri de Scrascia la spìanu. | Prendi il furgone. E stai attento alla strada di Nardò: quelli di Scrascia la sorvegliano. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_02_pezzi_gallipoli_05_meccanico_del_porto` | Meccanico del Porto | — | Cassa caricata! Dì a Don Mimmu ca cu sti pezzi pure n'Apetta vola! E ci vola, nu ete curpa mia. | Cassa caricata! Di' a Don Mimmo che con questi pezzi pure un'Apetta vola! E se vola, non è colpa mia. | — |
| `s_mimmo_02_pezzi_gallipoli_06_don_mimmo` | Don Mimmo | Galatina | Ete tuttu sanu. Cu sti carburatori, la prossima machina ca me porti la fazzu addiventare nu fulmine. | È tutto sano. Con questi carburatori, la prossima macchina che mi porti la faccio diventare un fulmine. | Appassionato di motori, parla dei pezzi come di persone |
| `s_mimmo_02_pezzi_gallipoli_07_gino` | Gino | Galatina | Basta ca tene la quarta. Lu camioncinu de Mesciu Cosimu ncora la sta cerca. | Basta che abbia la quarta. Il camioncino di mastro Cosimo la sta ancora cercando. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_mimmo_02_pezzi_gallipoli_08_don_mimmo` | Don Mimmo | Galatina | La quarta ete n'optional. Comu lu cervellu pe' li carusi de osci. | La quarta è un optional. Come il cervello per i ragazzi di oggi. | Appassionato di motori, parla dei pezzi come di persone |

#### `s_noha_spesa` — *La spesa di zia Filomena* (*La spisa a Nòha*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_noha_spesa_01_nonna_tetta` | Nonna Tetta | Galatina | Gino, porta sta cassetta de fiche e friselle a sorma Filomena, a Nòha. | Gino, porta questa cassetta di fichi e friselle a mia sorella Filomena, a Noha. | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_02_nonna_tetta` | Nonna Tetta | Galatina | E nu fuscire cu l'Apetta: ci me rumpi le bottije de salsa, a lu bar tou nu trase cchiùi ciuvieddhri. Basta ca lu dicu a la missa. | E non correre con l'Apetta: se mi rompi le bottiglie di salsa, al tuo bar non entra più nessuno. Basta che lo dico a messa. | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_03_gino` | Gino | Galatina | Nonna Tetta, ete na minaccia? | Nonna Tetta, è una minaccia? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_noha_spesa_04_nonna_tetta` | Nonna Tetta | Galatina | Ete na promessa. Le minacce le face Scrascia. Iu mantegnu. | È una promessa. Le minacce le fa Scrascia. Io mantengo. | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_05_zia_filomena` | Zia Filomena | — | Uè Gino, lu fiju de Nzina! Pija ste sei bottije de salsa e dinni a Tetta ca la salutu. | Ehi Gino, il figlio di Nzina! Prendi queste sei bottiglie di salsa e di' a Tetta che la saluto. | — |
| `s_noha_spesa_06_gino` | Gino | Galatina | Zia Filomè... ma è veru ca ài vindutu lu votu pe' na bombola? | Zia Filomena... ma è vero che hai venduto il voto per una bombola? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_noha_spesa_07_zia_filomena` | Zia Filomena | — | Face friddu a Nòha, fiju miu. La bombola scarfa. Lu sindacu no. | Fa freddo a Noha, figlio mio. La bombola scalda. Il sindaco no. | Tranquillissima |
| `s_noha_spesa_08_gino` | Gino | Galatina | E Malafronte? Quiddhru beddhru? | E Malafronte? Quello bello? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_noha_spesa_09_zia_filomena` | Zia Filomena | — | Mena, Gino. Beddhru era beddhru. Ma la bombola dura de cchiùi. | Ma dai, Gino. Bello era bello. Ma la bombola dura di più. | — |
| `s_noha_spesa_10_nonna_tetta` | Nonna Tetta | Galatina | Tutte intere. Bravu. | Tutte intere. Bravo. | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_11_nonna_tetta` | Nonna Tetta | Galatina | Pija sti sordi. E nu li spendere a li virtualini. | Prendi questi soldi. E non spenderli ai virtualini. | Lenta, ordini brevi, ricordi come risposte |
| `s_noha_spesa_12_gino` | Gino | Galatina | Nonna Tetta, comu faciti cu sapiti de li virtualini? | Nonna Tetta, come fate a sapere dei virtualini? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_noha_spesa_13_nonna_tetta` | Nonna Tetta | Galatina | Iu sacciu tuttu. Mammata cunta. E tie tieni la capu de tròzzula. | Io so tutto. Tua madre parla. E tu hai la testa che gira a vuoto. | Lenta, ordini brevi, ricordi come risposte |

#### `s_otranto_alba` — *L'alba più a est d'Italia* (*L'arba*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_otranto_alba_01_fotografa` | Fotografa | — | A Punta Palascia il sole sorge prima che in tutta Italia. Se arriviamo tardi, niente foto. | — | — |
| `s_otranto_alba_02_gino` | Gino | Galatina | Lu primu sule d'Italia. Iu apru lu bar a le cinque: lu sule lu vìsciu sempre de retu a la machina de lu cafè. | Il primo sole d'Italia. Io apro il bar alle cinque: il sole lo vedo sempre da dietro la macchina del caffè. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_otranto_alba_03_gino` | Gino | Galatina | Sali. Lu sule nu spetta a ciuvieddhri. | Sali. Il sole non aspetta nessuno. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_otranto_alba_04_fotografa` | Fotografa | — | Posso mettere la musica? | — | — |
| `s_otranto_alba_05_gino` | Gino | Galatina | Basta ca nu ete pizzica. Quist'annu n'aggiu sentuta pe' tre vite. | Basta che non sia pizzica. Quest'anno ne ho sentita per tre vite. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_otranto_alba_06_fotografa` | Fotografa | — | E cosa ascolti, allora? | — | — |
| `s_otranto_alba_07_gino` | Gino | Galatina | Lu silenziu. A lu bar nu l'aggiu mai sentutu: puru quannu è vacante, cunta la televisione. | Il silenzio. Al bar non l'ho mai sentito: pure quando è vuoto, parla la televisione. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_otranto_alba_08_fotografa` | Fotografa | — | Eccolo... il primo sole d'Italia. E noi siamo i primi a vederlo. | — | Sussurrato, incantata |
| `s_otranto_alba_09_gino` | Gino | Galatina | Beddhru. ...Ci lu cuntu a mamma, me dumanda pecché nu stava a lu bar. E cu ci. | Bello. ...Se lo racconto a mamma, mi chiede perché non ero al bar. E con chi. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_otranto_ape` — *L'Apetta di Mesciu Ronzu* (*L'Apetta de Mesciu Ronzu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_otranto_ape_01_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | Vagnone! M'ànu rrubbatu l'Apetta. Cu tuttu lu pisce de stanotte susu. | Ragazzo! Mi hanno rubato l'Apetta. Con tutto il pesce di stanotte sopra. | — |
| `s_otranto_ape_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A li piscaturi li rrùbbanu la barca, no l'Ape. | Ai pescatori rubano la barca, non l'Ape. | Spiritoso, autoironico; si ferma nei momenti veri |
| `s_otranto_ape_03_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | La barca nu la òlenu: cu quiddhra ànu fatiare. L'Apetta camina sula. | La barca non la vogliono: con quella devono lavorare. L'Apetta cammina da sola. | — |
| `s_otranto_ape_04_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | Doi carusi. L'ànu vista ca scìa versu la Palascia. | Due ragazzi. L'hanno vista che andava verso la Palascia. | — |
| `s_otranto_ape_05_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | Lu pisce sta intra lu chietru. Ci squaja, aggiu persu la sciurnata. Pija la Vespa de fìjuma e mena! | Il pesce sta nel ghiaccio. Se si scioglie, ho perso la giornata. Prendi la Vespa di mio figlio e sbrigati! | — |
| `s_otranto_ape_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quell'Ape ha un padrone. E il padrone ha un remo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `s_otranto_ape_07_ladro_dellapetta` | Ladro dell'Apetta | Otranto (meridionale) | Stìa cu le chiavi susu. Ci la trova, se la tene. | Stava con le chiavi attaccate. Chi la trova, se la tiene. | — |
| `s_otranto_ape_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Allora mo' truvati puru le mazzate. | Allora adesso trovate pure le botte. | Spiritoso, autoironico; si ferma nei momenti veri |
| `s_otranto_ape_09_mesciu_ronzu` | Mesciu Ronzu (al telefono) | Otranto (meridionale) | L'ài truvata? Mena, ca lu chietru sta spiccia! | L'hai trovata? Sbrigati, che il ghiaccio sta finendo! | Al telefono. — |
| `s_otranto_ape_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Dieci anni a Torino per finire a fare l'ambulanza delle orate. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `s_otranto_ape_11_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | Lu chietru c'è ncora. Bravu, vagnone. | Il ghiaccio c'è ancora. Bravo, ragazzo. | — |
| `s_otranto_ape_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | N'addhra fiata le chiavi nu le lassare susu. | Un'altra volta le chiavi non lasciarle attaccate. | Spiritoso, autoironico; si ferma nei momenti veri |
| `s_otranto_ape_13_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | Trent'anni ca le lassu susu. Ci la ole n'Apetta ca sape de pisce? | Trent'anni che le lascio attaccate. Chi la vuole un'Apetta che sa di pesce? | — |
| `s_otranto_ape_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Doi carusi de la Palascia. E mo' sàpenu de pisce puru iddhri. | Due ragazzi della Palascia. E adesso sanno di pesce pure loro. | Spiritoso, autoironico; si ferma nei momenti veri |
| `s_otranto_ape_15_mesciu_ronzu` | Mesciu Ronzu | Otranto (meridionale) | Pija sti sordi. E crai passa, ca te fazzu lu pisce frittu. | Prendi questi soldi. E domani passa, che ti faccio il pesce fritto. | — |

#### `s_portocesareo_ricci` — *Ricci di mare per Lecce* (*Li rizzi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_portocesareo_ricci_01_pescatore` | Pescatore | — | Li rizzi se mangianu cu lu pane, a la riva. Ma a Lecce li pàcanu bonu, ci rrìvanu frischi. | I ricci si mangiano col pane, sulla riva. Ma a Lecce li pagano bene, se arrivano freschi. | — |
| `s_portocesareo_ricci_02_gino` | Gino | Galatina | Li mangiava de piccinnu, quai. Cu sìrama. | Li mangiavo da bambino, qui. Con mio padre. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_portocesareo_ricci_03_pescatore` | Pescatore | — | Tandu sai ca nu se mangianu in machina. Mena. | Allora sai che non si mangiano in macchina. Vai. | Asciutto |
| `s_portocesareo_ricci_04_cuoco` | Cuoco | — | Frischi frischi! Spaghetti cu li rizzi pe' tutti stasira. | Freschissimi! Spaghetti coi ricci per tutti stasera. | Soddisfatto |
| `s_portocesareo_ricci_05_gino` | Gino | Galatina | M'aggiu puntu tre fiate. Una pe' curva. | Mi sono punto tre volte. Una per curva. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_portocesareo_ricci_06_cuoco` | Cuoco | — | Tre spine pe' na cena de rizzi. Ete lu prezzu giustu. | Tre spine per una cena di ricci. È il prezzo giusto. | — |

#### `s_portoselvaggio_pulito` — *Porto Selvaggio pulita* (*Portu Sarvaggiu pulitu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_portoselvaggio_pulito_01_volontaria` | Volontaria | — | Ogni estate la pineta se inchie de buttije e plastica. Ne sèrvenu doi manu de cchiùi. | Ogni estate la pineta si riempie di bottiglie e plastica. Servono due mani in più. | Determinata, amichevole |
| `s_portoselvaggio_pulito_02_gino` | Gino | Galatina | Ma ci ene a la pineta cu le buttije e se ne vae senza? | Ma chi viene in pineta con le bottiglie e se ne va senza? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_portoselvaggio_pulito_03_volontaria` | Volontaria | — | Tutti. Poi su Instagram scrìvenu «paradiso». Paradiso de merda, cu li pannolini sutta li pini. | Tutti. Poi su Instagram scrivono «paradiso». Paradiso di merda, coi pannolini sotto i pini. | — |
| `s_portoselvaggio_pulito_04_gino` | Gino | Galatina | Sta begnu. A lu bar li bicchieri de l'addhri li ccoju iu de quindici anni: tegnu l'allenamentu. | Arrivo. Al bar i bicchieri degli altri li raccolgo io da quindici anni: sono allenato. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_portoselvaggio_pulito_05_volontaria` | Volontaria | — | Diciotto sacchi! Il record era dodici. | — | — |
| `s_portoselvaggio_pulito_06_gino` | Gino | Galatina | Aggiu truvatu na ciabatta, nu materassinu e nu frigoriferu. Nu frigoriferu. A la pineta. Ci cazzu se porta nu frigoriferu a mare? | Ho trovato una ciabatta, un materassino e un frigorifero. Un frigorifero. In pineta. Chi cazzo si porta un frigorifero al mare? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_portoselvaggio_pulito_07_volontaria` | Volontaria | — | L'anno scorso una lavatrice. Con dentro il bucato. | — | — |

#### `s_sancataldo_corsa` — *Volata a San Cataldo* (*La cursa a lu mare*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_sancataldo_corsa_01_tot_lu_vespista` | Totò lu Vespista | — | Vidi ce bestia: na Ducatti Monstro! Da Porta Napoli finu a lu mare de Santu Catàudu in menu de cinque minuti! | Guarda che bestia: una Ducatti Monstro! Da Porta Napoli fino al mare di San Cataldo in meno di cinque minuti! | — |
| `s_sancataldo_corsa_02_gino` | Gino | Galatina | Na Monster pe' scire a mare. Iu a mare nci vau cu la Vespetta e l'ombrellone ttaccatu a retu. | Una Monster per andare al mare. Io al mare ci vado con la Vespetta e l'ombrellone legato dietro. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_sancataldo_corsa_03_tot_lu_vespista` | Totò lu Vespista | — | Ci vinci tie, te pacu la cena de pisce. Ci perdi, la paghi tie. E iu mangiu comu nu porcu. | Se vinci tu, ti pago la cena di pesce. Se perdi, la paghi tu. E io mangio come un maiale. | — |
| `s_sancataldo_corsa_04_gino` | Gino | Galatina | E ci cadu? | E se cado? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_sancataldo_corsa_05_tot_lu_vespista` | Totò lu Vespista | — | Tandu la cena la facimu a lu funerale tou. Cu le cozze. | Allora la cena la facciamo al tuo funerale. Con le cozze. | — |

#### `s_soleto_gara` — *La gara della Guglia* (*La cursa de la Guja*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_soleto_gara_01_tot_lu_vespista` | Totò lu Vespista | — | Dìcenu ca la Guja la fìcera li diauli intra na notte. Iu fazzu lu giru de la Grecìa intra dece minuti. | Dicono che la Guglia l'abbiano fatta i diavoli in una notte. Io faccio il giro della Grecìa in dieci minuti. | — |
| `s_soleto_gara_02_gino` | Gino | Galatina | Li diauli armenu tenìanu tutta la notte. E nu stìanu su na Vespa. | I diavoli almeno avevano tutta la notte. E non stavano su una Vespa. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_soleto_gara_03_tot_lu_vespista` | Totò lu Vespista | — | Vinci tie, e la Vespetta ete toa pe' osci. Perdi tie, e pe' na simana me chiami «mesciu». | Vinci tu, e la Vespetta è tua per oggi. Perdi tu, e per una settimana mi chiami «maestro». | — |

#### `s_tricase_loculo` — *Il loculo XL* (*Lu loculu strittu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_tricase_loculo_01_za_nunziata` | Za' Nunziata | Tricase (Capo) | Vagnone, marìtuma, bonanima, pisava centucinquanta chili. E lu Comune à fattu li loculi de settanta centimetri! | Ragazzo, mio marito, buonanima, pesava centocinquanta chili. E il Comune ha fatto i loculi di settanta centimetri! | — |
| `s_tricase_loculo_02_za_nunziata` | Za' Nunziata | Tricase (Capo) | A Maje ce sta nu falegname ca face casce strette. Portala e torna prima de menzadia: lu prete nu spetta. | A Maglie c'è un falegname che fa casse strette. Portala e torna prima di mezzogiorno: il prete non aspetta. | — |
| `s_tricase_loculo_03_gino` | Gino | Galatina | Na cascia a dieta. Va bonu. Nu fazzu dumande. | Una cassa a dieta. Va bene. Non faccio domande. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_loculo_04_za_nunziata` | Za' Nunziata | Tricase (Capo) | Bravu. Puru iddhru nu facìa dumande. Mangiava. | Bravo. Neanche lui faceva domande. Mangiava. | Asciutta, nessun sorriso |
| `s_tricase_loculo_05_gino` | Gino | Galatina | Bonanima, scusati pe' le fosse. Lu Comune face li loculi stritti e le fosse larghe. Armenu ete coerente. | Buonanima, scusate per le buche. Il Comune fa i loculi stretti e le buche larghe. Almeno è coerente. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_loculo_06_mesciu_rocco` | Mesciu Rocco | Maglie | Settanta centimetri? Lu Comune misura li loculi cu lu metru de li vivi. Dàmme dieci minuti. | Settanta centimetri? Il Comune misura i loculi col metro dei vivi. Dammi dieci minuti. | — |
| `s_tricase_loculo_07_mesciu_rocco` | Mesciu Rocco | Maglie | Fatta. Sessantanove. Quarant'anni ca fazzu casce, e na cosa cussì mai. | Fatta. Sessantanove. Quarant'anni che faccio casse, e una cosa così mai. | — |
| `s_tricase_loculo_08_gino` | Gino | Galatina | Speramu ca ciuvieddhri li dice ca ete stritta. | Speriamo che nessuno gli dica che è stretta. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_loculo_09_mesciu_rocco` | Mesciu Rocco | Maglie | Iddhru nu se lamenta cchiùi. La mujere sì. | Lui non si lamenta più. La moglie sì. | — |
| `s_tricase_loculo_10_za_nunziata` | Za' Nunziata | Tricase (Capo) | Trasìu! Comu nu guantu! Diu te lu paca, fiju. | È entrato! Come un guanto! Dio te lo paghi, figlio. | — |
| `s_tricase_loculo_11_gino` | Gino | Galatina | De nienti, signura. Cundoglianze. E cumplimenti a lu falegname. | Di niente, signora. Condoglianze. E complimenti al falegname. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_loculo_12_za_nunziata` | Za' Nunziata | Tricase (Capo) | Li cumplimenti dalli a lu Comune. Ca la prossima fiata li fazzu iu, li loculi. | I complimenti dalli al Comune. Che la prossima volta i loculi li faccio io. | — |

#### `s_tricase_quercia` — *La quercia dei cento cavalieri* (*La cerqua*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_tricase_quercia_01_guida` | Guida | — | Si racconta che sotto la Quercia Vallonea abbiano trovato riparo cento cavalieri. Andiamo a vederla? | — | Cordiale, professionale |
| `s_tricase_quercia_02_gino` | Gino | Galatina | Sciamu. La machina stae quai. Centu cavalieri no, ma cinque turisti nci stannu. | Andiamo. La macchina è qui. Cento cavalieri no, ma cinque turisti ci stanno. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_quercia_03_guida` | Guida | — | Cento cavalieri sotto una quercia sola. | — | — |
| `s_tricase_quercia_04_gino` | Gino | Galatina | E li cavalli addù li mintìanu? E addù pisciàvanu, centu cavalieri? | E i cavalli dove li mettevano? E dove pisciavano, cento cavalieri? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_quercia_05_guida` | Guida | — | ...Non me l'ha mai chiesto nessuno. | — | — |
| `s_tricase_quercia_06_gino` | Gino | Galatina | Na vita a retu a nu bancu. Le dumande de cazzu le sentu tutte: quarcheduna m'è rimasta. | Una vita dietro a un banco. Le domande del cazzo le sento tutte: qualcuna mi è rimasta. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tricase_quercia_07_guida` | Guida | — | Eccola: secoli di storia sotto queste fronde. In Salento anche gli alberi hanno qualcosa da raccontare. | — | Calorosa |
| `s_tricase_quercia_08_gino` | Gino | Galatina | Centu cavalieri, na quercia, e mancu nu parcheggiu. Tiempi belli. | Cento cavalieri, una quercia, e nemmeno un parcheggio. Bei tempi. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `s_ugento_contrabbando` — *Notte a Ugento* (*Na notte a Ugentu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_ugento_contrabbando_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stanotte fazzu ntorna la strata ca facìa cu lu sire de Uccio. Ma cu gamberi rossi, stavolta. | Stanotte rifaccio la strada che facevo col padre di Uccio. Ma con gamberi rossi, stavolta. | Poche parole, pause, umorismo asciutto e amaro |
| `s_ugento_contrabbando_02_gino` | Gino | Galatina | Gamberi. Gamberi veri, sine? | Gamberi. Gamberi veri, sì? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_ugento_contrabbando_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Gamberi. Lu restu l'aggiu chiusu trent'anni fa. | Gamberi. Il resto l'ho chiuso trent'anni fa. | Poche parole, pause, umorismo asciutto e amaro |
| `s_ugento_contrabbando_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Porta le casse a lu portu de Caddhripuli prima de menzanotte. Su la statale nu te fermare pe' ciujeddhri. | Porta le casse al porto di Gallipoli prima di mezzanotte. Sulla statale non fermarti per nessuno. | Poche parole, pause, umorismo asciutto e amaro |
| `s_ugento_contrabbando_05_gino` | Gino | Galatina | Gamberi. Gamberi veri, eh? E ci me ferma la Finanza? | Gamberi. Gamberi veri, eh? E se mi ferma la Finanza? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_ugento_contrabbando_06_mesciu_ninu` | Mesciu Ninu | Gallipoli | Offri nu gamberu. Funzionava puru cu le sigarette. | Offri un gambero. Funzionava anche con le sigarette. | Serissimo |

#### `s_ugento_tombaroli` — *I tombaroli* (*Li tombaroli*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_ugento_tombaroli_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stanotte ànu apertu tre tombe. Cercanu l'oru de li muerti: fedi, catenine, denti. | Stanotte hanno aperto tre tombe. Cercano l'oro dei morti: fedi, catenine, denti. | Poche parole, pause, ride delle cose gravi |
| `s_ugento_tombaroli_02_gino` | Gino | Galatina | Puru li denti? ...Va bonu. Nu dicu nienti. | Anche i denti? ...Va bene. Non dico niente. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_ugento_tombaroli_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Bravu. | Bravo. | Poche parole, pause, umorismo asciutto e amaro |
| `s_ugento_tombaroli_04_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iu nu suntu nu santu, vagnone. Ma li muerti nu se tòccanu. Quisti suntu peggiu de li vermi: li vermi armenu nu rivìndenu. | Io non sono un santo, ragazzo. Ma i morti non si toccano. Questi sono peggio dei vermi: i vermi almeno non rivendono. | Poche parole, pause, umorismo asciutto e amaro |
| `s_ugento_tombaroli_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Crai matina li turnamu a le famije. | Domattina li restituiamo alle famiglie. | Poche parole, pause, umorismo asciutto e amaro |
| `s_ugento_tombaroli_06_gino` | Gino | Galatina | Dittu de nu cuntrabbandiere. | Detto da un contrabbandiere. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_ugento_tombaroli_07_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ex. E nu aggiu mai rrubbatu a ciujeddhri ca nu putìa fuscire. | Ex. E non ho mai rubato a nessuno che non potesse scappare. | Poche parole, pause, umorismo asciutto e amaro |

---

## PARTE 3 — Uccio fuori missione (Free-roam & Gameplay)

> Uccio è di **Galatina**, ma torna da Torino: alterna battute in galatinese schietto ad altre in italiano sporcato di dialetto.

### 3.1 Quando prende/ruba un veicolo

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_auto_01` | Scusa, me serve nu picca. Poi te la tornu! | Scusa, mi serve un po'. Poi te la riporto! | Ruba un'auto (ironico, di corsa) |
| `uccio_auto_02` | Scindi, mena, ca tegnu pressa! | Scendi, dai, che ho fretta! | Tira fuori il conducente |
| `uccio_auto_03` | Na Fiet Pandora... pure a Torino la sognanu sta macchina. | Una Fiet Pandora... pure a Torino la sognano questa macchina. | Sale su una Pandora |
| `uccio_auto_04` | L'Apetta! Chianu ma rriamu. | L'Apetta! Piano ma arriviamo. | Sale su una Piaggo Apetta |
| `uccio_auto_05` | Vespetta e ientu nfacce. Comu na fiata. | Vespetta e vento in faccia. Come una volta. | Sale sul motorino |
| `uccio_auto_06` | Mena, sciamu! | Dai, andiamo! | Generica quando parte |

### 3.2 Incidenti, guida e traffico

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_urto_01` | Mannaggia! E guarda addù vai! | Mannaggia! E guarda dove vai! | Tamponamento / incidente |
| `uccio_urto_02` | Oh, spustate! La strata nu ete toa! | Oh, spostati! La strada non è tua! | Clacson / macchina in mezzo |
| `uccio_urto_03` | Ahi... moi la macchina è scasciata daveru. | Ahi... ora la macchina è rotta davvero. | Botto forte |
| `uccio_urto_04` | Comu guiti?! Ma la patente addù l'ài pijata? | Come guidi?! Ma la patente dove l'hai presa? | Auto che taglia la strada |

### 3.3 Combattimento e azione

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_cmb_01` | Mena, ieni quai se tieni curaggiu! | Dai, vieni qui se hai coraggio! | Inizio rissa / provocazione |
| `uccio_cmb_02` | Moi te passanu le voglie! | Ora ti passano le voglie! | Colpisce un nemico |
| `uccio_cmb_03` | Ahi! Mannaggia... | Ahi! Mannaggia... | Colpito (breve, secco) |
| `uccio_cmb_04` | Nu bastava uno, eh? | Non bastava uno, eh? | Più nemici addosso |
| `uccio_cmb_05` | Spicciatu. N'atru ca ole provare? | Finito. Un altro che vuole provare? | Scontro vinto |
| `uccio_cmb_06` | E mo' fusci! | E ora scappa! | Nemico / situazione di fuga |

### 3.4 Esplorazione del Salento (commenti liberi)

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_free_01` | Mamma mia ce cautu osce... ce me mangiava nu caffè in ghiacciu. | Mamma mia che caldo oggi... cosa mi mangerei un caffè in ghiaccio. | Giorno / caldo estivo |
| `uccio_free_02` | Lu mare de lu Salentu... e iu stìa a Torino intra la nebbia. | Il mare del Salento... e io stavo a Torino dentro la nebbia. | Vicino alla costa (Gallipoli, Otranto, Leuca) |
| `uccio_free_03` | Quanti ulivi sicchi... sta Xylella s'à pijatu tuttu. | Quanti ulivi secchi... questa Xylella si è presa tutto. | Passando in campagna tra ulivi secchi |
| `uccio_free_04` | Tegnu na fame... nu pasticciottu cautu mo' me salvava la vita. | Ho una fame... un pasticciotto caldo ora mi salverebbe la vita. | Passeggiando in paese |
| `uccio_free_05` | Mo' sciamu a vidire ce succede. | Ora andiamo a vedere cosa succede. | Generica / inizio esplorazione |

### 3.5 Fallimento / Sconfitta / Morte

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_fail_01` | Mannaggia... aggiu sbagliatu tuttu. | Mannaggia... ho sbagliato tutto. | Missione fallita |
| `uccio_fail_02` | Troppu tardi... | Troppo tardi... | Timer scaduto |
| `uccio_fail_03` | No... nu pote spicciare così... | No... non può finire così... | Uccio a terra / KO |

---

## PARTE 4 — Pedoni e Automobilisti per strada (NPC)

> Il gioco riconosce in quale paese ti trovi (`SalentoWorld.GetNearestTown`): possiamo far parlare i pedoni nel **dialetto della loro zona**!

### 4.1 Saluti e chiacchiere da marciapiede (quando gli NPC si fermano)

#### Zona Galatina *(Galatina, Noha, Sogliano, Galatone)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_gal_chiac_01` | Uomo | Uè, comu stai? Tuttu a postu? | Ehi, come stai? Tutto a posto? | Cordiale, da piazza |
| `npc_gal_chiac_02` | Uomo | Osce face nu cautu ca se more! | Oggi fa un caldo che si muore! | Sbuffa, lento |
| `npc_gal_chiac_03` | Donna | Vidi quai, lu pane friscu ete già spicciatu! | Guarda qua, il pane fresco è già finito! | Signora con la spesa |
| `npc_gal_chiac_04` | Anziano | Quandu spira tramuntana, se sta comu nu rre. | Quando soffia tramontana, si sta come un re. | Anziano sulla panchina |
| `npc_gal_chiac_05` | Uomo | Sienti, crai sciamu a mare o restamu a fatiare? | Senti, domani andiamo al mare o restiamo a lavorare? | Amichevole |

#### Zona Lecce *(Lecce, San Cataldo)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_lec_chiac_01` | Uomo | Uè, fìgghiu miu! Cce se dice osçe a Lecce? | Ehi, figlio mio! Che si dice oggi a Lecce? | Espansivo |
| `npc_lec_chiac_02` | Donna | Ièu me sta pìgghiu nnu caffè in ghiacciu, ca nu sse respira. | Io mi sto prendendo un caffè in ghiaccio, che non si respira. | Veloce, elegante |
| `npc_lec_chiac_03` | Uomo | Quandu ieni a ccasa, porta lu mieru! | Quando vieni a casa, porta il vino! | Al telefono / con un amico |
| `npc_lec_chiac_04` | Anziano | Cquài nna fiata era tutta campagna... mo' sulu macchine! | Qui una volta era tutta campagna... ora solo macchine! | Brontolone simpatico |

#### Zona Grecìa *(Soleto, Corigliano, Melpignano, Cutrofiano)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_gre_chiac_01` | Anziano | Kalimera! Osce scìu a lu mercatu e ccattàu le ulie. | Buongiorno! Oggi è andato al mercato e ha comprato le olive. | Passato remoto tipico della Grecìa |
| `npc_gre_chiac_02` | Donna | Sienti? Osce fice cchiùi cautu de ieri! | Senti? Oggi ha fatto più caldo di ieri! | Passato remoto recente |
| `npc_gre_chiac_03` | Giovane | Stasira se balla pizzica a la chiazza! | Stasera si balla pizzica in piazza! | Allegro |
| `npc_gre_chiac_04` | Anziano | Kalinifta, vagnuni! Chianu cu li motorini! | Buonanotte, ragazzi! Piano coi motorini! | Sera, voce da anziano |

#### Zona Sud / Gallipoli *(Gallipoli, Maglie, Otranto, Tricase, Castro, Ugento, Leuca)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_sud_chiac_01` | Pescatore | Osce lu mare ete oju. Bona pescata! | Oggi il mare è olio (piatto). Buona pescata! | Calmo, sorridente |
| `npc_sud_chiac_02` | Uomo | A Caddhripuli lu tramontu nu lu vince nisciunu! | A Gallipoli il tramonto non lo batte nessuno! | Fiero |
| `npc_sud_chiac_03` | Donna | Mena, ca sta rrìanu li turisti e nu truamu mancu postu! | Dai, che stanno arrivando i turisti e non troviamo nemmeno posto! | Di fretta |

#### Zona Arneo *(Copertino, Nardò, Porto Cesareo)*
| ID file | Voce | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_arn_chiac_01` | Uomo | Tune addù vai a st'ora? Sta sciamu a la riva! | Tu dove vai a quest'ora? Stiamo andando in riva al mare! | `tune` tipico di Copertino |
| `npc_arn_chiac_02` | Uomo | Pure a mève me piacenu li rizzi, ma chianu cu lu mieru! | Pure a me piacciono i ricci, ma piano col vino! | `mève` tipico di Nardò |
| `npc_arn_chiac_03` | Donna | Li strate d'estate se inchienu de macchine, nu se passa cchiùi! | Le strade d'estate si riempiono di macchine, non si passa più! | `li` al femm. pl. |

---

### 4.2 Pedoni urtati dal giocatore

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_urto_gal_01` | Galatina | Oh! E guarda addù metti li peti! | Oh! E guarda dove metti i piedi! | Infastidito |
| `npc_urto_gal_02` | Galatina | Sinti pacciu?! M'ài tuzzatu! | Sei pazzo?! Mi hai urtato! | Sorpreso/arrabbiato |
| `npc_urto_gal_03` | Galatina | Chianu, fiju miu, ca nu stai currendu a la gara! | Piano, figlio mio, che non stai correndo alla gara! | Anziano rimprovera |
| `npc_urto_gal_04` | Galatina | Spustate nu picca, no? | Spostati un po', no? | Seccato |
| `npc_urto_lec_01` | Lecce | Uè! Spustatibu! Cce siti ciecati?! | Ehi! Spostatevi! Siete ciechi?! | `spustatibu` leccese |
| `npc_urto_lec_02` | Lecce | Ma cce sta faci?! Mo' me stizzu! | Ma che stai facendo?! Ora mi arrabbio! | Arrabbiato |
| `npc_urto_sud_01` | Sud | E camina chianu, ca m'ài fattu cadire! | E cammina piano, che mi hai fatto cadere! | Infastidito |
| `npc_urto_arn_01` | Arneo | Tune sinti scemu o fessa?! | Tu sei scemo o fesso?! | Copertino (`tune`) |

---

### 4.3 Pedoni spaventati / in fuga (pugni, spari, pericoli)

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_fuga_01` | Galatina | Santu Paulu miu! Stu cristianu ete pacciu! | San Paolo mio! Quest'uomo è pazzo! | Urlando mentre scappa |
| `npc_fuga_02` | Galatina | Fusci! Fusci ca sta spara! | Scappa! Scappa che sta sparando! | Panico |
| `npc_fuga_03` | Galatina | Chiamati li carbunieri! Prestu! | Chiamate i carabinieri! Presto! | Urlando |
| `npc_fuga_04` | Lecce | Madonna mia! Scappamu te cquài! | Madonna mia! Scappiamo da qui! | Panico, leccese |
| `npc_fuga_05` | Lecce | Iutu! Lu pacciu! | Aiuto! Il pazzo! | Voce spezzata |
| `npc_fuga_06` | Sud | No, no, no! Lassame stare, iu nu aggiu fattu nienti! | No, no, no! Lasciami stare, io non ho fatto niente! | Spaventato |
| `npc_fuga_07` | Galatina | Mamma mia! Curri, curri! | Mamma mia! Corri, corri! | Fiatone |

---

### 4.4 Quando rubi l'auto a un NPC

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_furto_01` | Galatina | Oh! La macchina mia! Latru! | Oh! La mia macchina! Ladro! | Urlando dietro all'auto |
| `npc_furto_02` | Galatina | Scindi! Scindi ca te scasciu la capu! | Scendi! Scendi che ti spacco la testa! | Furioso |
| `npc_furto_03` | Lecce | Ma cce sta faci?! Ete la macchina te lu tata! | Ma che stai facendo?! È la macchina di papà! | Disperato, leccese |
| `npc_furto_04` | Galatina | Ncora l'aggiu pagare a rate! Fermate! | Devo ancora pagarla a rate! Fermati! | Comico/disperato |
| `npc_furto_05` | Sud | E pija la macchina, basta ca nu me faci male! | E prendi la macchina, basta che non mi fai male! | Impaurito |

---

### 4.5 Automobilisti nel traffico (clacson, tamponamenti, blocchi)

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `npc_traf_01` | Galatina | Mena! Ca lu semaforu ete verde de ieri! | Dai! Che il semaforo è verde da ieri! | Impaziente dal finestrino |
| `npc_traf_02` | Galatina | Oh! M'ài scasciatu lu paraurti! | Oh! Mi hai rotto il paraurti! | Dopo tamponamento |
| `npc_traf_03` | Lecce | Spustati cchiùi ddhai, ca nu se passa! | Spostati più in là, che non si passa! | Dal finestrino |
| `npc_traf_04` | Galatina | Ma comu guiti?! Cu li peti?! | Ma come guidi?! Coi piedi?! | Infastidito |
| `npc_traf_05` | Sud | Va' chianu, ca quai nu ete la pista! | Vai piano, che qui non è la pista! | Rimprovero |

---

## PARTE 5 — Nemici (*Li Fiacchi*, Esattori, Ladri) e Alleati

### 5.1 Nemici — Avvistamento & provocazione

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `cmb_fiacchi_spot_01` | Lecce | Ecculu! Lu nipote te lu pasticceri! | Eccolo! Il nipote del pasticciere! | Riconoscimento, tono duro |
| `cmb_fiacchi_spot_02` | Lecce | Carusi! Sta rria! Pigghiatelu! | Ragazzi! Sta arrivando! Prendetelo! | Urla ai compagni |
| `cmb_fiacchi_spot_03` | Galatina | A ddu vai? Sta festa spiccia moi! | Dove vai? Questa festa finisce ora! | Minaccioso |
| `cmb_fiacchi_spot_04` | Lecce | Lu signor Scrascia te manda li saluti! | Il signor Scrascia ti manda i saluti! | Beffardo |
| `cmb_fiacchi_spot_05` | Galatina | Vagnuni, quai! Nu lu faciti scappare! | Ragazzi, qui! Non fatelo scappare! | Allarme |
| `cmb_fiacchi_spot_06` | Galatina | Mo' te damu nui li pasticciotti... de mazzate! | Ora ti diamo noi i pasticciotti... di botte! | Spavaldo |

### 5.2 Nemici — In combattimento / sotto tiro

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `cmb_fiacchi_fight_01` | Lecce | Spara! Cce stai spettandu?! | Spara! Cosa stai aspettando?! | Urlando |
| `cmb_fiacchi_fight_02` | Galatina | Sta' fermu, fessa! | Stai fermo, fesso! | Sparando / inseguendo |
| `cmb_fiacchi_fight_03` | Lecce | Circondatelu! Nu ppote fusçere! | Circondatelo! Non può fuggire! | Tattico, aggressivo |
| `cmb_fiacchi_fight_04` | Galatina | E mo' vidi ce te fazzu! | E ora vedi cosa ti faccio! | Carica in avanti |
| `cmb_fiacchi_fight_05` | Sud | Li motori suntu nosci! Lassane stare! | I motori sono nostri! Lasciaci stare! | Specifica per i ladri del porto (`s_gallipoli_pirati`) |

### 5.3 Nemici — Colpiti / Sconfitti / Fuga

| ID file | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|
| `cmb_fiacchi_hit_01` | Galatina | Ahi! M'à pijatu! | Ahi! Mi ha preso! | Dolore, secco |
| `cmb_fiacchi_hit_02` | Lecce | Mannaggia... me sta dole tuttu! | Mannaggia... mi fa male tutto! | Gemente |
| `cmb_fiacchi_hit_03` | Galatina | Stu carusu mena forte! | Questo ragazzo picchia forte! | Sorpreso, col fiatone |
| `cmb_fiacchi_hit_04` | Lecce | Basta, basta! Nu sparare cchiùi! | Basta, basta! Non sparare più! | Resa / fuga |
| `cmb_fiacchi_hit_05` | Galatina | Scrascia nu se la scorda sta cosa... | Scrascia non se la dimentica questa cosa... | A terra, rancoroso |

### 5.4 Alleati in combattimento (`Mesciu Ninu` e `Ninetta`)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|---|
| `ally_ninu_01` | Mesciu Ninu | Gallipoli / Sud | Sta' dietro a mie, fiju! | Stai dietro di me, figlio! | Protettivo, ruvido |
| `ally_ninu_02` | Mesciu Ninu | Gallipoli / Sud | N'atru a terra! Nc'aggiu ncora la manu ferma! | Un altro a terra! Ho ancora la mano ferma! | Soddisfatto |
| `ally_ninu_03` | Mesciu Ninu | Gallipoli / Sud | Attentu a destra! | Attento a destra! | Avviso veloce |
| `ally_ninu_04` | Mesciu Ninu | Gallipoli / Sud | Mena, nchiana ca sciamu! | Dai, sali che andiamo! | Vicino al veicolo |
| `ally_ninetta_01` | Ninetta | Italiano | Uccio, coprimi! | — | Urgenza |
| `ally_ninetta_02` | Ninetta | Italiano | Arrivano da dietro, attento! | — | Avviso |
| `ally_ninetta_03` | Ninetta | Italiano | Via, via, saliamo in macchina! | — | Fuga |
| `ally_ninetta_04` | Ninetta | Italiano | Sei tutto intero? Andiamo! | — | Fine scontro |

---

## PARTE 6 — Vita di piazza, Mercato e Spot *Radio Norma*

### 6.1 Voci d'ambiente (piazza, bar, mercato)

| ID file | Ruolo | Zona | Battuta | Traduzione (`it`) | Nota |
|---|---|---|---|---|---|
| `amb_bar_01` | Barista | Galatina | Caffè in ghiacciu cu latte de mandorla! Ci lu ole? | Caffè in ghiaccio con latte di mandorla! Chi lo vuole? | Da bancone |
| `amb_bar_02` | Barista | Galatina | Pasticciotti appena sfurnati! Cauti cauti! | Pasticciotti appena sfornati! Caldissimi! | Richiamo allegro |
| `amb_merc_01` | Pescivendolo | Gallipoli | Pisce friscu de matina! Cozze, rizzi, calamari! | Pesce fresco di mattina! Cozze, ricci, calamari! | Cantilenato da mercato |
| `amb_merc_02` | Fruttivendolo | Galatina | Pomodori, fichi, anguria russa comu lu fòcu! | Pomodori, fichi, anguria rossa come il fuoco! | Voce alta |
| `amb_piazza_01` | Anziano | Galatina | Ahi, li carusi de osce... sempre cu lu telefoninu mmanu! | Ahi, i ragazzi di oggi... sempre col telefonino in mano! | Sorridente, sulla panchina |
| `amb_piazza_02` | Anziano | Galatina | Lu 29 de giugnu la chiazza se inchie comu na fiata! | Il 29 di giugno la piazza si riempie come una volta! | Orgoglioso |
| `amb_piazza_03` | Suonatore | Melpignano | Mena cu lu tamburrieddhu! Pizzica, pizzica! | Dai col tamburello! Pizzica, pizzica! | Festa / concertone |
| `amb_piazza_04` | Tifoso | Lecce | Forza Lupi! St'annu li facimu niri a tutti! | Forza Lupi! Quest'anno li facciamo neri tutti! | Entusiasta |

### 6.2 Spot & Stacchetti *Radio Norma* (dai cartelloni del gioco in `Tools/pubblicita.json`)

| ID file | Prodotto / Jingle | Registro | Testo dello spot | Nota recitazione |
|---|---|---|---|---|
| `radio_norma_01` | **Stacchetto Radio Norma** | Speaker radiofonico (accento salentino) | *Radio Norma! Sempre accesa, comu la nonna... e pizzica la domenica!* | Radiofonico brillante |
| `radio_norma_02` | **Caffè Quinta** | Speaker caldo | *Caffè Quinta: lu caffè de Lecce, tostatu comu na fiata. Senza caffè, la matina nu ncigna!* | Caldo, avvolgente |
| `radio_norma_03` | **Birra Ruffo** | Speaker estivo | *Na Birra Ruffo e passa la calura! Fresca comu lu ientu de tramuntana.* | Fresco, estivo |
| `radio_norma_04` | **Birra Paroni** | Speaker ironico | *Chiamami Paroni, e portamene doi! Bevi responsabilmente... mena!* | Scherzoso |
| `radio_norma_05` | **Pasticceria De Paolis** | Voce Zio Cosimo | *Pasticceria De Paolis, chiazza Santu Pietru a Galatina. Rustici, purcidduzzi e caffè in ghiacciu: se nu te arde la lingua, nu ete nosciu!* | Fatto da Zio Cosimo, simpatico |
| `radio_norma_06` | **Ferrovie del Sud Estremo** | Annuncio da stazione | *Ferrovie del Sud Estremo: Lecce, Galatina, Gallipoli, Otranto, Leuca. Prima o poi... arriviamo!* | Tono da altoparlante stazione, ironico |
| `radio_norma_07` | **Banca Impopolare Pugliese** | Speaker veloce | *Banca Impopolare Pugliese: i tuoi soldi, i nostri interessi. Mutui a tassi... ne sentimu!* | Spot comico stile GTA |
| `radio_norma_08` | **La Notte della Tarantola** | Speaker entusiasta | *Torna a Melpignano La Notte della Tarantola! Tamburrieddhi, pizzica e lu sule ca nasce. Nu mancare!* | Carico, da evento |

### 6.3 Radio in auto (da `SalentoRadio.cs` e `SalentoRadio.Programmi.cs`)

Radio Norma e TeleRamo montano i programmi **a caso** da frammenti: ogni frammento si registra da solo, il gioco li incolla.
Nei frammenti, `{0}` è il nome di chi telefona (si registra anche la versione col nome generico, o si taglia).
Le barre « / » nei pezzi fissi sono i cambi di sottotitolo: si registra un pezzo unico con una piccola pausa.

#### Radio Norma — pezzi fissi

| ID file | Testo | Nota |
|---|---|---|
| `radio_norma_fisso_01` | *dedica de Cosimino de Cutrofiano a la zita, Addolorata: «Te oiu bene comu lu mare a scirocco, comu la frisa a lu pummitoru.» / Addolorata è in linea. Ce rispunni? «Cosimì, ridamme le chiavi de la machina. E la tessera de lu supermercatu: li punti sò mei.» / Cosimino? «Addolorata, cu li punti aggiu pijatu la pentola a pressione. È pe' tie.» «Tienitila.» / Bellu, l'amore! Mo' na pizzica pe' Cosimino, ca stasera mangia sulu.* | DJ di paese, caldo e sornione |
| `radio_norma_fisso_02` | *Torna lu concorsu «Lu cchiùi fessa de lu paese»! Lu premiu: nu viaggiu a Leuca, sulu andata. / Avimu ricevutu trecentu telefonate. Tutte de lu stessu numeru. Signore, avimu capitu: vinci tie. / Mo' lu signore ole cu telefona n'addhra fiata pe' votare mujèrasa. Mena, ca è na famiglia de campioni!* | DJ di paese, caldo e sornione |

#### Oroscopo de la nonna — attacchi

| ID file | Testo | Nota |
|---|---|---|
| `radio_oro_intro_01` | *Radio Norma — L'oroscopo de la nonna Assunta!* | Voce della nonna Assunta, solenne |
| `radio_oro_intro_02` | *Radio Norma — Nonna Assunta legge le stelle. Senza ucchiali.* | Voce della nonna Assunta, solenne |
| `radio_oro_intro_03` | *Radio Norma — L'oroscopo: la nonna à guardatu lu celu, e puru lu fundu de lu caffè.* | Voce della nonna Assunta, solenne |

#### Oroscopo — segni (si dicono da soli)

| ID file | Testo | Nota |
|---|---|---|
| `radio_oro_segno_01` | *Ariete* | Nonna, scandito |
| `radio_oro_segno_02` | *Toru* | Nonna, scandito |
| `radio_oro_segno_03` | *Gemelli* | Nonna, scandito |
| `radio_oro_segno_04` | *Cancru* | Nonna, scandito |
| `radio_oro_segno_05` | *Leone* | Nonna, scandito |
| `radio_oro_segno_06` | *Vergine* | Nonna, scandito |
| `radio_oro_segno_07` | *Bilancia* | Nonna, scandito |
| `radio_oro_segno_08` | *Scorpione* | Nonna, scandito |
| `radio_oro_segno_09` | *Sagittariu* | Nonna, scandito |
| `radio_oro_segno_10` | *Capricornu* | Nonna, scandito |
| `radio_oro_segno_11` | *Acquariu* | Nonna, scandito |
| `radio_oro_segno_12` | *Pesci* | Nonna, scandito |

#### Oroscopo — previsioni

| ID file | Testo | Nota |
|---|---|---|
| `radio_oro_prev_01` | *sta simana l'amore te cerca. Nu te fare truvare, ca tieni la canottiera sporca.* | Nonna, sicura di sé |
| `radio_oro_prev_02` | *Marte te dice cu cangi fatìa. La nonna te dice cu te nzuri. Marte nu capisce nu cazzu.* | Nonna, sicura di sé |
| `radio_oro_prev_03` | *nu scire a mare dopu mangiatu. E mancu prima. Stai a casa, ca è megghiu.* | Nonna, sicura di sé |
| `radio_oro_prev_04` | *Venere è cuntenta. Màmmata no.* | Nonna, sicura di sé |
| `radio_oro_prev_05` | *la furtuna gira. Gira, gira... e se ne scia a Copertino.* | Nonna, sicura di sé |
| `radio_oro_prev_06` | *ccatta nu bigliettu de la lotteria. Poi stràzzalu, ca tantu nu vinci.* | Nonna, sicura di sé |
| `radio_oro_prev_07` | *ncontri na persona speciale a lu mercatu. È la cumare, e te cunta tutti li fatti soi.* | Nonna, sicura di sé |
| `radio_oro_prev_08` | *nu prestare la machina a lu cumpare. Mai. Mancu sta simana.* | Nonna, sicura di sé |
| `radio_oro_prev_09` | *tieni la luna storta. Mìntite la maglia de lana e nu cuntare cu ciuvieddhri.* | Nonna, sicura di sé |
| `radio_oro_prev_10` | *la salute è bona. La panza puru troppu.* | Nonna, sicura di sé |
| `radio_oro_prev_11` | *nu te scurdare lu compleannu de la socra. Iddha nu se scorda de tie, purtroppu.* | Nonna, sicura di sé |
| `radio_oro_prev_12` | *Giove te porta sordi. Sìrata te li leva prima ca rrìvanu.* | Nonna, sicura di sé |
| `radio_oro_prev_13` | *sta simana nu fare nienti. Comu l'addhre simane, ma cu la cuscienza a postu.* | Nonna, sicura di sé |

#### Oroscopo — chiusure

| ID file | Testo | Nota |
|---|---|---|
| `radio_oro_fine_01` | *Tutti l'addhri segni: mìntite la maglia de lana, ca lu friddu nu guarda lu calendariu!* | Nonna, affettuosa |
| `radio_oro_fine_02` | *Pe' tutti l'addhri: la nonna dice ca site sciupati. Mangiati!* | Nonna, affettuosa |
| `radio_oro_fine_03` | *Bona simana, e nu ve fidati de le stelle: fidàtive de la nonna.* | Nonna, affettuosa |

#### Telefonate — nomi e paesi (si dicono da soli)

| ID file | Testo | Nota |
|---|---|---|
| `radio_tel_nome_01` | *Uccia* | DJ di paese, caldo e sornione |
| `radio_tel_nome_02` | *Addolorata* | DJ di paese, caldo e sornione |
| `radio_tel_nome_03` | *Assunta* | DJ di paese, caldo e sornione |
| `radio_tel_nome_04` | *Lucia* | DJ di paese, caldo e sornione |
| `radio_tel_nome_05` | *Immacolata* | DJ di paese, caldo e sornione |
| `radio_tel_nome_06` | *Ninella* | DJ di paese, caldo e sornione |
| `radio_tel_nome_07` | *Cosimino* | DJ di paese, caldo e sornione |
| `radio_tel_nome_08` | *Ninu* | DJ di paese, caldo e sornione |
| `radio_tel_nome_09` | *Pippi* | DJ di paese, caldo e sornione |
| `radio_tel_nome_10` | *Totò* | DJ di paese, caldo e sornione |
| `radio_tel_nome_11` | *Rocco* | DJ di paese, caldo e sornione |
| `radio_tel_nome_12` | *Uccio de lu bar* | DJ di paese, caldo e sornione |
| `radio_tel_nome_13` | *Sogliano* | DJ di paese, caldo e sornione |
| `radio_tel_nome_14` | *Cutrofiano* | DJ di paese, caldo e sornione |
| `radio_tel_nome_15` | *Nardò* | DJ di paese, caldo e sornione |
| `radio_tel_nome_16` | *Maglie* | DJ di paese, caldo e sornione |
| `radio_tel_nome_17` | *Soleto* | DJ di paese, caldo e sornione |
| `radio_tel_nome_18` | *Copertino* | DJ di paese, caldo e sornione |
| `radio_tel_nome_19` | *Aradeo* | DJ di paese, caldo e sornione |
| `radio_tel_nome_20` | *Galatone* | DJ di paese, caldo e sornione |
| `radio_tel_nome_21` | *Collepasso* | DJ di paese, caldo e sornione |
| `radio_tel_nome_22` | *Noha* | DJ di paese, caldo e sornione |

#### Telefonate — problemi (ascoltatrici)

| ID file | Testo | Nota |
|---|---|---|
| `radio_tel_donna_01` | *«Marituma è sciutu a pijare lu pane intra lu novantottu. Ogni tantu manda na cartolina de Caracas.»* | Al telefono, voce di donna, seria |
| `radio_tel_donna_02` | *«Aggiu fattu le friseddhre pe' tutta la famiglia. Simu in tre. Ne aggiu fatte quattrucentu.»* | Al telefono, voce di donna, seria |
| `radio_tel_donna_03` | *«Lu gattu miu se mangia sulu lu pesce de Gallipoli. Quiddhru de Taranto lu guarda stortu.»* | Al telefono, voce di donna, seria |
| `radio_tel_donna_04` | *«Fìjama s'à fattu nu tatuaggiu cu lu nome de lu zitu. Lu zitu nu è cchiùi lu zitu.»* | Al telefono, voce di donna, seria |
| `radio_tel_donna_05` | *«Me chiama ogni giurnu nu call center. Mo' simu amici: dumane ene a mangiare a casa.»* | Al telefono, voce di donna, seria |

#### Telefonate — problemi (ascoltatori)

| ID file | Testo | Nota |
|---|---|---|
| `radio_tel_omu_01` | *«Aggiu pijatu na multa pe' eccessu de velocità. Cu l'Ape. In discesa. Sò fieru.»* | Al telefono, voce d'uomo, seria |
| `radio_tel_omu_02` | *«Lu vicinu canta a le tre de notte. Se crite ca è a Sanremo.»* | Al telefono, voce d'uomo, seria |
| `radio_tel_omu_03` | *«Màtrima ole cu me nzuru. Tegnu sessant'anni, e stau bonu cussì.»* | Al telefono, voce d'uomo, seria |
| `radio_tel_omu_04` | *«Aggiu lassatu la machina a Lecce tre simane fa. Nu me ricordu la strada. Mancu la machina.»* | Al telefono, voce d'uomo, seria |
| `radio_tel_omu_05` | *«Aggiu pittatu la casa de giallu. Lu Comune dice ca pare na banana. Iu dicu ca è arte.»* | Al telefono, voce d'uomo, seria |

#### Telefonate — risposte del DJ

| ID file | Testo | Nota |
|---|---|---|
| `radio_tel_risp_01` | *Eh, {0}, a tutte vande è la stessa storia.* | DJ di paese, caldo e sornione |
| `radio_tel_risp_02` | *{0}, quistu è lu Salento: o ridi, o ridi.* | DJ di paese, caldo e sornione |
| `radio_tel_risp_03` | *Nu te preoccupare, {0}: ntorna a telefonare dumane e vidimu.* | DJ di paese, caldo e sornione |
| `radio_tel_risp_04` | *{0}, la nonna Assunta dice ca è colpa de la luna.* | DJ di paese, caldo e sornione |
| `radio_tel_risp_05` | *Oimmena, {0}! Mancu a la televisione se sentenu ste cose.* | DJ di paese, caldo e sornione |

#### Telefonate — chiusure

| ID file | Testo | Nota |
|---|---|---|
| `radio_tel_fine_01` | *E la canzone? «Na cosa allegra.» Mena, partimu!* | DJ di paese, caldo e sornione |
| `radio_tel_fine_02` | *Te dedicamu na pizzica, {0}. Bàllala, ca passa tuttu!* | DJ di paese, caldo e sornione |
| `radio_tel_fine_03` | *Grazie {0}! E mo', pubblicità.* | DJ di paese, caldo e sornione |

#### Meteo de Mesciu Pippi — previsioni

| ID file | Testo | Nota |
|---|---|---|
| `radio_meteo_01` | *Dumane: sule. Dopudumane: sule. Lu fine settimana? Sule, cu na nuvola. Ma nu è la noscia, è de Brindisi.* | Mesciu Pippi, anziano, dal balcone |
| `radio_meteo_02` | *Scirocco a Gallipoli: ci tene li capiddhri longhi, cu nu nesca. Ci li tene curti, cu li saluta.* | Mesciu Pippi, anziano, dal balcone |
| `radio_meteo_03` | *Tramuntana a Otranto: stindite li panni e salutali. Li ritrovi a Corfù.* | Mesciu Pippi, anziano, dal balcone |
| `radio_meteo_04` | *A Lecce trentottu gradi a l'ùmbra. L'ùmbra però nu se trova.* | Mesciu Pippi, anziano, dal balcone |
| `radio_meteo_05` | *Chioe su la Grecìa: dieci minuti. Poi se ne lamentanu tutti pe' na simana.* | Mesciu Pippi, anziano, dal balcone |
| `radio_meteo_06` | *Mare: calmu a Leuca, mossu a Gallipoli, agitatu a casa mia, ca màtrima à vistu la bolletta.* | Mesciu Pippi, anziano, dal balcone |

#### Meteo — chiusure

| ID file | Testo | Nota |
|---|---|---|
| `radio_meteo_fine_01` | *Ci ole la nive, cu se ne scia a Torinu. Iu me ne vau a la controra.* | Mesciu Pippi |
| `radio_meteo_fine_02` | *Bona giurnata, e mìntite la crema.* | Mesciu Pippi |
| `radio_meteo_fine_03` | *Previsioni garantite. Ci nu è veru, lamentàtive cu lu celu.* | Mesciu Pippi |

#### Avvisi urgenti — veicoli e posti (si dicono da soli)

| ID file | Testo | Nota |
|---|---|---|
| `radio_avv_dove_01` | *na Punto grigia* | DJ di paese, caldo e sornione |
| `radio_avv_dove_02` | *n'Ape verde* | DJ di paese, caldo e sornione |
| `radio_avv_dove_03` | *na Panda cu lu portapacchi* | DJ di paese, caldo e sornione |
| `radio_avv_dove_04` | *na Vespa senza specchietti* | DJ di paese, caldo e sornione |
| `radio_avv_dove_05` | *nu trattore rossu* | DJ di paese, caldo e sornione |
| `radio_avv_dove_06` | *in doppia fila davanti a la chiesa de Galatina* | DJ di paese, caldo e sornione |
| `radio_avv_dove_07` | *a mmenzu a la rotonda de Maglie* | DJ di paese, caldo e sornione |
| `radio_avv_dove_08` | *sopra lu marciapiede a Lecce* | DJ di paese, caldo e sornione |
| `radio_avv_dove_09` | *davanti a lu mercatu de Nardò* | DJ di paese, caldo e sornione |
| `radio_avv_dove_10` | *intra lu parcheggiu de lu cimiteru de Soleto, de tre giurni* | DJ di paese, caldo e sornione |

#### Avvisi urgenti — guai

| ID file | Testo | Nota |
|---|---|---|
| `radio_avv_guai_01` | *Lu vigile sta scrive la multa de mezz'ora: è rrivatu a pagina dudici, e tene nu finale a sorpresa.* | DJ di paese, caldo e sornione |
| `radio_avv_guai_02` | *Na signora ci à misu sopra le friseddhre a seccare.* | DJ di paese, caldo e sornione |
| `radio_avv_guai_03` | *Nu cane ci à fattu casa. Tene già lu campanellu.* | DJ di paese, caldo e sornione |
| `radio_avv_guai_04` | *Nu turista la sta fotografa: crite ca è nu monumentu.* | DJ di paese, caldo e sornione |

#### Avvisi urgenti — chiusure

| ID file | Testo | Nota |
|---|---|---|
| `radio_avv_fine_01` | *Mena, ca a pagina trenta more lu protagonista!* | DJ di paese, caldo e sornione |
| `radio_avv_fine_02` | *Mena, prima ca diventa patrimoniu de l'Unesco!* | DJ di paese, caldo e sornione |
| `radio_avv_fine_03` | *Mena, o se la pija lu sindacu pe' la campagna elettorale.* | DJ di paese, caldo e sornione |

#### TeleRamo FM — spot fissi

| ID file | Testo | Nota |
|---|---|---|
| `radio_teleramo_fisso_01` | *Caffè Quinta — lu caffè de Lecce, tostatu comu 'na fiata!* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_02` | *Birra Ruffo! Na Ruffo e passa la calura!* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_03` | *Forza Lupi! Domenica tutti allo stadio — e in sala slot già girano i virtualini!* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_04` | *Ferrovie del Sud Estremo — prima o poi arriviamo.* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_05` | *Banca Impopolare Pugliese — i tuoi soldi, i nostri interessi!* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_06` | *Stanco di fermarti agli stop? Di guardare negli specchietti? Di frenare? Autoscuola Mena Mena! / Patente in tre giorni. Primo giorno: avanti. Secondo: retromarcia. Terzo: scappare dai vigili. / La precedenza? A ci rria primu! La rotonda? Si fa come si vuole, anche al contrario. / Autoscuola Mena Mena. (Non rispondiamo di multe, fossi, muretti a secco e cassonetti.)* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_07` | *Insonnia? Mal di schiena? Una moglie che russa come una Vespa senza marmitta? Materassi Ronfalò! / Memory foam, molle insacchettate e un pizzico di controra in ogni cucitura. / Dormirai come uno zio dopo il pranzo della domenica: bocca aperta e televisore acceso sul televideo. / Rate da zero euro per novecento anni. Gli eredi ringraziano. Materassi Ronfalò!* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_08` | *Sogni le Maldive? Sabbia bianca, acqua cristallina, palme? Viaggi Fuciddhru ti porta tutto questo... / ...a Porto Cesareo! Palme di plastica incluse, pesci tropicali dipinti a mano dal cugino. / Pacchetto «Luna di Miele»: una settimana in roulotte con vista parcheggio. Suocera inclusa, non rimovibile. / Viaggi Fuciddhru. Il ritorno? Quando vi va. Il rimborso? Mai.* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_09` | *Quest'estate a Gallipoli vuoi farti guardare? Palestra Bicipite d'Oro! / Istruttori professionisti: Ciccio, Cosimo e Ciccio il grande. Nessun diploma, tanta convinzione. / Programma «Lido 30»: trenta giorni di panche, pesi e pittule. Il petto lo guardano. La pancia pure. / Primo mese gratis, gli altri cinque li paghi doppi. Bicipite d'Oro: aria condizionata dal 2031.* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_10` | *Hai tamponato? Sfondato? Investito una fontana barocca? Non è colpa tua! / Studio Legale Torto & Ragione: hai ragione anche se guidavi contromano sulla spiaggia. / Chiama ora: ti diciamo quello che vuoi sentire, a novanta euro l'ora più IVA, più caffè. / Torto & Ragione. Tu hai sempre ragione. Noi abbiamo sempre la parcella.* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_11` | *Gelateria Scirocco presenta i gusti dell'estate! Frisella e pomodoro. Cozza cruda. Caffè in ghiaccio. / E la novità: gusto «Controra». Non sa di niente, ma ti addormenti sulla sdraio. / Il cono? Portatelo da casa. Gelateria Scirocco: freddo fuori, caldo dentro, solo contanti.* | Spot comico stile GTA: entusiasta |
| `radio_teleramo_fisso_12` | *SalentoBet presenta «Indovina la Sagra»! Punta su quante pittule si mangia il sindaco stasera. / Trenta pittule: quota uno e mezzo. Cinquanta: quota tre. Il sindaco che balla la pizzica: quota duecento. / SalentoBet. Vietato ai minori. Può causare dipendenza, debiti e cugini che ti chiedono soldi.* | Spot comico stile GTA: entusiasta |

#### TeleRamo FM — marchi (prima parte dello spot)

| ID file | Testo | Nota |
|---|---|---|
| `radio_spot_marchio_01` | *Mobilificio Sdraio d'Oro! Divani così comodi che la suocera non si alza più.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_02` | *Ruggine Motors! Auto usate da un solo proprietario. Più i suoi sei cugini.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_03` | *Ottica Vedi Lontano! Occhiali nuovi: finalmente vedrai le buche prima di finirci dentro.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_04` | *Ristorante Da Totò! Cucina tipica, porzioni da matrimonio, conto da divorzio.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_05` | *Ferramenta Il Bullone! Tutto quello che serve per finire i lavori iniziati nel 1994.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_06` | *Acqua Fonte Secca! Leggera, purissima, introvabile ad agosto.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_07` | *Lido Ombrellone Selvaggio! Prima fila a novanta euro. Il mare si vede dalla quinta, se ti alzi.* | Spot comico stile GTA: entusiasta |
| `radio_spot_marchio_08` | *Scuola di Pizzica Taranta Turbo! Impari in un weekend, il ginocchio lo recuperi in un mese.* | Spot comico stile GTA: entusiasta |

#### TeleRamo FM — offerte

| ID file | Testo | Nota |
|---|---|---|
| `radio_spot_offerta_01` | *Solo questa settimana: paghi uno, prendi uno! Sì, è normale. Ma detto alla radio sembra un affare.* | Spot comico stile GTA: entusiasta |
| `radio_spot_offerta_02` | *Finanziamento a tasso zero! Lo zero è il tasso. Il resto è tutto da pagare.* | Spot comico stile GTA: entusiasta |
| `radio_spot_offerta_03` | *Chiama ora: risponde mia cugina. Se non risponde, è a mare.* | Spot comico stile GTA: entusiasta |
| `radio_spot_offerta_04` | *Ci trovi a Galatina, Lecce e Maglie! Cioè, solo a Maglie. Ma il furgone gira.* | Spot comico stile GTA: entusiasta |
| `radio_spot_offerta_05` | *Ai primi cento clienti un portachiavi in omaggio! Agli altri, un portachiavi uguale.* | Spot comico stile GTA: entusiasta |
| `radio_spot_offerta_06` | *Aperti tutti i giorni, tranne la controra, la domenica, i ponti e quando gioca il Lecce.* | Spot comico stile GTA: entusiasta |

#### TeleRamo FM — avvertenze finali

| ID file | Testo | Nota |
|---|---|---|
| `radio_spot_avv_01` | *(Offerta valida fino a esaurimento della pazienza del titolare.)* | Velocissimo, sottovoce, come nelle pubblicità vere |
| `radio_spot_avv_02` | *(Le immagini sono puramente indicative. Anche alla radio.)* | Velocissimo, sottovoce, come nelle pubblicità vere |
| `radio_spot_avv_03` | *(Prodotto non testato sulle suocere. Leggere attentamente le avvertenze.)* | Velocissimo, sottovoce, come nelle pubblicità vere |
| `radio_spot_avv_04` | *(Il titolare non risponde di cugini, buche, scirocco e altre cause di forza maggiore.)* | Velocissimo, sottovoce, come nelle pubblicità vere |
| `radio_spot_avv_05` | *(Prezzi IVA esclusa, caffè escluso, simpatia inclusa.)* | Velocissimo, sottovoce, come nelle pubblicità vere |

#### Radio Grecìa — notizie assurde (fisse)

| ID file | Testo | Nota |
|---|---|---|
| `radio_grecia_news_01` | *Maglie, terzo giorno di presidio per il signor Tommaso, ottantun anni, fermo con la Panda all'ingresso della rotonda. / «Aspetto che qualcuno mi dia la precedenza», ha detto ai nostri microfoni. Dietro di lui, quattro chilometri di coda. / La moglie gli porta da mangiare tre volte al giorno. Il sindaco vuole intitolargli la rotonda. Lui: «Prima passo».* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_02` | *Cutrofiano inaugura il suo primo semaforo. Taglio del nastro, banda e rinfresco. / Ventidue auto sono rimaste ferme due ore al verde. «Era troppo bello per essere vero», spiega un pensionato. / Al rosso, invece, sono passati tutti. Il Comune ne valuta uno solo giallo: «Così ognuno fa come vuole, come sempre».* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_03` | *Tensione sul lungomare di Gallipoli: un turista ha ordinato un cappuccino alle sei di sera. / Il barista, sotto shock, è stato soccorso dai colleghi con un caffè in ghiaccio. La piazza si è ammutolita. / Il turista ha poi chiesto il pesce «ben cotto». È stato accompagnato con gentilezza fino alla statale.* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_04` | *Lecce, segnalato un parcheggio libero in pieno centro. Decine di automobilisti si sono precipitati. / Era un miraggio dovuto al caldo. Si cercano ancora una Multipla e il suo conducente, avvistati l'ultima volta in tangenziale.* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_05` | *Otranto, un polpo ha sottratto lo smartphone a un turista che faceva il bagno sotto le mura. / In poche ore ha pubblicato tre storie, un balletto e una recensione negativa di un lido. Ha più follower del Comune. / Il turista chiede la restituzione. Il polpo ha risposto con la foto di un piede. Anzi, di otto.* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_06` | *Nardò, la sagra del cecio resta senza ceci: il camion è finito per errore a una sagra rivale. / Gli organizzatori non si arrendono: stasera «sagra dell'attesa». Si mangia quando arrivano. Sedie portate da casa.* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_07` | *tramontana fortissima su Leuca. Un ombrellone del lido «La Sirenetta» si è alzato in volo alle nove. / Alle undici è stato avvistato sopra Valona. Le autorità albanesi confermano: ha chiesto asilo. / Il gestore del lido: «Lo capisco. Da noi stava al sole dieci ore al giorno, senza ferie».* | Ninetta, tono da TG serissimo |
| `radio_grecia_news_08` | *Soleto, ritrovata in uno scantinato comunale una pratica edilizia del 1972. / La pratica è stata evasa ieri, con timbro e firma. Il richiedente, oggi novantaquattrenne, può costruire il garage. / «Ormai non guido più», ha detto commosso. «Ma ci metterò i nipoti».* | Ninetta, tono da TG serissimo |

---

## PARTE 7 — Forme dialettali da confermare

Prima di registrare, controlla queste forme (le altre sono già state riviste; le regole sono nella skill `salento-dialetto`):

- **Capitolo 1:** *Sùsite!* · *la putéa* («la bottega») · *aggratis* · *te scippa le ricchie* · *Simana ca ene* ·
  *Tieni lu nasu de sìrata* · *se ne sta scìa a pùttane* («va a rotoli») · *sta parla* / *stamu facimu* ·
  *nu à mai bisugnatu* · *se freddà* · *chiantàu* / *nascisti* · *ete toa* · *dò milioni* · *passa te l'ufficiu*
- **Capitoli 2–6:** *Cuntali* · *Spiegali* · *nu la tuccare* · *Ieu tegnu nu core* · *Ce faci cu quiddhre carte?* ·
  *Aggiu turnatu* · *Megghiu de no* · *nu me ole cchiùi vidire* · *nu nc'è vinutu mancu nu cane* · *n'atru picca* ·
  *s'à mpazzita* (la crema) · *Iu caccio sulu li rizzi* · *tèniti li tornanti?* · *fore de lu finestrinu* · *avìa dittu* ·
  *ammucciatu* · *zinzuli* · *pèndenu* · *se ne ole scire* · *Dàmme la manu, sù* · *Me sta faci diventare onestu* ·
  *se stutanu* · *scotu* («sciolto») · *se ne scìu* / *scìu a fatiare* · *fusciu* / *fusciutu* · *Lu libru de li piacìri* · *n'atra fiata*
- **Lecce:** per «nessuno» i leccesi dicono *nisciunu* (scelta provvisoria) o *ceddi*?
- **Riscrittura della storia (dic 2026), forme nuove:** *De aprile* · *Ce ài cumbinatu?* · *sta me minaccia* · *Sta cercu fatìa* ·
  *li lu devi tie* · *L'ànu misa stanotte* · *Ete quistu lu fattu* · *la carta la strazzu* / *Strazzu tre pagine* · *quiddhru ca cunza* ·
  *aggiu ncignatu cu na schedina* · *Iu dissi sì. E suntu rimastu* · *Tandu nu tieni nienti de perdire* ·
  *l'ìa brusciatu* · *ammucciàvamu* · *Sciamu a vidire* · *nci sinti puru tie* · *Totò lu furnaru* · *Comu face iddhru* ·
  *Sta me spàranu* · *nu nchiani sulu* · *l'ànu sbajata* · *Te duvìanu* · *spèttame* · *l'aggiu dire* · *se n'à mangiati doi* ·
  *Quattru ure* · *nu è mai fusciutu ciuvieddhri: mancu maritama, ca nci pruvàu* · *Ci nci vae, mo'?* · *finu a quandu nu me li pachi* · *nu la tirare* · *l'aggiu guardare an facce* · *Me sta face diventare onestu* · *armenu sacciu addù stae* · *face a tiempu* · *Te', pòrtali* · *me tocca puru cu spettu* · *Quista la tenìi pronta de stamatina* · *la taula è pe' tutti* · *a retu a lu bancu* · *Quannu me tòrnanu la terra, nc'ete de zappare* · *machina contru machina* · *facìanu finta de nienti* · *L'aggiu cuntati de sutta a lu liettu* · *pare nu sculapasta* · *nu furgone jancu* · *Su' sciuti pe' la strata vecchia* · *n'ànu scippati centuvinti arberi de ulie* · *De tandu li cristiani fannu la ronda* · *A li turdi sparavi cu l'occhi chiusi* · *portu nu borsone ca nu è miu* · *l'aggiu lassatu partire sulu* (Ninu) · *nu trasìa cu la manu stesa* · *Bona sciurnata* · *Nu su' cu mie. Ma su' vinuti cu mie* · *Mo' lu ventu tene nu nome* · *lu debitu nu bruscia mai* · *Lu libru stae addù stannu li sordi* (Ninu) · *Lu libru l'à ncignatu lu sire* (Ninu) · *la pagina cchiùi curta* (Ninu) · *Tegnu l'obbligu de firma: ogni luni, a la caserma* · *Na firma t'à nguaiatu, e na firma te tene quai* · *tenìa paura cu dice no* · *li tre cafè me li devi sempre* · *tre pe' quiddhri de la cava* · *l'incassi nu su' li soi: mo' rrìanu quiddhri ca li òlenu arretu* (Ninu) · *Se paca. Cu lu chiummu.* (Ninu) · *Cuntributu voluntariu* / *E ci unu nu ole?* / *obbligatoriu* · *la prima fiata ca te egnu a nsennu te zziccu pe' capiddhri* (da Protopapa, leccese: a Galatina?) · *Latru, mascalzone e screanzatu* · *Ce c'entra lu culu cu le quattru tempure?* · *t'ài mangiatu puru lu bancone* · *Megghiu grassu ca siccu comu nu chiou* · *nu te fannu mangiare?* · *ete nuce, l'à fatta lu falegname te lu Vescuvu* (Carrozzo) · *Tale e quale a lu sire* · *Ci uèi cu lassa stare a zìuta, tocca cu li pigghi li sordi* (Ninu) · *E ci me lu graffi, l'ulivetu te lu fazzu zappare cu le mani* (Galatone) · *à lassatu le chiavi* · *nu egnu* · *Meju cussì* · *Quannu tornu vivu, ne cuntamu* · *Camina* («guida»)
- **Riscrittura, leccese (Scrascia, Lu Scarpone, Carrozzo):** *nu chiùtere* · *tieni la facce bona* · *Tie tuzzi, saluti e pigghi la busta* · *le porta rutte* · *L'amici pàcanu prima* · *Ièu nu mprestu. Ièu fazzu piacìri* · *la memoria te la gente ete curta* · *li cunti li chiutu tutti* · *Sette carusi mei nu tòrnanu cchiù a casa* · *su' partuti pe' la Germania* · *ièu sacciu te li muerti toi* · *tene cchiù impronte toi ca mei* · *la scupetta te lu nonnu* · *lu guardianu te li arberi muerti* · *nu te indu* · *zùccaru* · *pigghialu tie* · *Osçe* · *muvimentu* ·
  *impeditu* · *la pacanu bonu* · *abbàllanu fore tiempu* · *megghiu cu lu tegnu intra* · *nu ene / ene* · *te la mìntenu te subra* · *megghiu te mie* ·
  *me lassi nchianare* · *Ci noni* · *na cascia te fierru* · *nu vàlenu cchiù nienti* · *Me ulìanu bene* · *me basàvanu le mani* ·
  *cce uèi a cangiu?* · *Nu lu scrìvere* · *lu canuscìi?* (al Maresciallo, dandogli del voi)
- **Secondarie:** *scegghiere* · *Tandu sinti lu primu* · *Ete na promessa* · *La bombola scarfa* · *Pìjate li calzetti* ·
  *calzetti* («calzini») · *Lu restu l'aggiu chiusu* · *nu te fermare pe' ciujeddhri* · *Ognunu tene la fede soa* ·
  *la tieni sempre, e poi no* · *face zumpare tuttu* · *Me dole la schena* (Lecce)
- **Fuori missione (Parti 3–6):** *guitare* / *guidare* · *tuzzare* («urtare») · *aiutu!* ·
  i costrutti *sta spara* / *sta rria*
