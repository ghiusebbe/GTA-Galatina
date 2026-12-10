# Copione di Doppiaggio — *Lu Mussu te la Taranta*

> ⚠️ **Da rigenerare (dicembre 2026):** la storia principale è stata riscritta (Uccio lavora per Ottavio Scrascia, il «re delle feste»; Spada non esiste più).
> Le battute della Parte 1 qui sotto sono quelle vecchie: per il doppiaggio fanno fede i file JSON delle missioni.

Copione completo di tutte le battute del gioco:
- **Parte 1:** Missioni principali (Capitoli 1–6, 13 missioni — 66 battute già nei JSON)
- **Parte 2:** Missioni secondarie (15 missioni — 39 battute già nei JSON)
- **Parte 3:** Uccio fuori missione (reazioni, auto, combattimento, esplorazione — 24 battute)
- **Parte 4:** Pedoni e automobilisti per strada, divisi per zona dialettale (42 battute)
- **Parte 5:** Nemici (*Li Fiacchi*, esattori, ladri) e alleati in combattimento (24 battute)
- **Parte 6:** Vita di piazza, mercato e spot per **Radio Norma** (16 battute)

**Totale:** **211 battute** (105 già presenti nelle missioni + 106 nuove per NPC, free-roam e radio).

---

## Guida rapida alla registrazione

- **Dove salvare i file:** `Assets/Salento/Resources/Salento/Audio/` con il nome indicato nella colonna `ID file` (es. `c1_01_01_uccio.wav` o `.ogg`).
- **Formato consigliato:** registra in **WAV mono, 44.1 kHz / 24 bit** (poi li convertiamo in `.ogg` normalizzati per Unity).
- **Stanza:** stanza piccola con tende/letto/armadio aperto per evitare eco; microfono a ~15 cm leggermente di lato (evita le "p" esplosive).
- **Take:** registra 2 take di fila per le battute brevi, tenendo 1 secondo di silenzio prima e dopo; per i versi/urla di combattimento abbassa un po' il gain del microfono.

### Cast e piano voci (cosa puoi doppiare tu)

| Voce / Gruppo | Battute | Zona / Registro | Suggerimento doppiaggio |
|---|---:|---|---|
| **Uccio** (protagonista) | 35 (11 missioni + 24 free-roam) | Italiano "del nord" che torna al galatinese | **Tua voce naturale** |
| **Zio Cosimo** | 10 | Galatina, caldo e paterno, anziano | Tua voce (più calda/posata) o Speech-to-Speech |
| **Mesciu Ninu** | 14 (10 missioni + 4 alleato) | Gallipoli / Sud, ruvido, pescatore anziano | Tua voce (più bassa/rauca) o Speech-to-Speech |
| **Ottavio Spada** | 2 | Lecce, freddo, arrogante | Tua voce (tono duro/calmo) |
| **Lu Scarpone & Esattori / Li Fiacchi** | 23 (3 missioni + 20 combat) | Lecce / Galatina, sfrontati | **Tua voce** (variando ritmo e aggressività) |
| **Padre Vito** | 7 | Italiano pacato, accento salentino lieve | Tua voce (tono solenne/calmo) |
| **Avv. Carrozzo** | 1 | Italiano formale, leccese elegante | Tua voce (tono altezzoso) |
| **NPC uomini secondarie** (Barista, Mesciu Pasquale, Raccoglitore, Frantoiano, Pescivendolo, Cuochi, Mastro cartapestaio, Tassista, Giovane Leuca, Pescatore, Totò) | 15 | Varia per paese (vedi colonne) | **Tua voce** (cambiando parlata/ritmo per paese) |
| **Pedoni, automobilisti, piazza, Radio Norma** | 58 | Galatina, Lecce, Grecìa, Arneo, Sud | **Tua voce** (per gli uomini) + voci extra / Speech-to-Speech per le donne |
| **Voci femminili principali & secondarie** (Ninetta 21 + 4 combat, Nonna Tetta 6, Pellegrina 3, Venditrice 1, Turista EN 3, Tamburellista 2, Fotografa 2, Volontaria 1, Guida 2) | 45 | Varie (Ninetta e Fotografa/Guida italiano; Nonna Tetta Galatina; Pellegrina Copertino; Turista inglese) | Voce femminile (amica/parente) **oppure** reciti tu in dialetto e convertiamo timbro via *Speech-to-Speech* |

---

## PARTE 1 — Missioni Principali (Capitoli 1–6)

> Le battute di Parte 1 e Parte 2 riprendono **alla lettera** i file in `Assets/Salento/Resources/Salento/missions/*.json`.
> Dove il campo `it` è vuoto, la battuta originale è già in italiano (o inglese per la turista).

### Capitolo 1 — Galatina

#### 1.1 `c1_01_lu_ritornu` — *Il ritorno* (*Lu ritornu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_01_01_uccio` | Uccio | Italiano (accento nordico leggero) | Dieci anni a Torino, e alla fine la fabbrica ha chiuso lo stesso. | — | Stanco, amaro, appena sceso dal treno |
| `c1_01_02_uccio` | Uccio | Galatina | Galatina... lu sule, li campanili, l'odore de li pasticciotti. Nu è cangiatu nienti. | Galatina... il sole, i campanili, l'odore dei pasticciotti. Non è cambiato niente. | Nostalgico, mezzo sorriso |
| `c1_01_03_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Fiju miu! Sinti turnatu daveru! | Uccio! Figlio mio! Sei tornato davvero! | Felicissimo, braccia aperte |
| `c1_01_04_uccio` | Uccio | Galatina | Ziu, ce t'è successu? La vetrina è scasciata. | Zio, cosa ti è successo? La vetrina è rotta. | Sorpreso, preoccupato |
| `c1_01_05_zio_cosimo` | Zio Cosimo | Galatina | Nienti... cose de debiti. Ci à dittu ca nu se pote cchiùi campare cu li pasticciotti? | Niente... cose di debiti. Chi ha detto che non si può più vivere coi pasticciotti? | Rassegnato ma orgoglioso |
| `c1_01_06_zio_cosimo` | Zio Cosimo | Galatina | Quiddhi de Spada. 'Li Fiacchi', li chiamanu. Òlenu la pasticceria, la terra de lu nonnu, tuttu. | Quelli di Spada. 'Li Fiacchi', li chiamano. Vogliono la pasticceria, la terra del nonno, tutto. | Voce bassa, amareggiato |
| `c1_01_07_esattore` | Esattore | Lecce / centrale | Mesciu Cosimu! Ete fine mese. Lu signor Spada spetta. | Mastro Cosimo! È fine mese. Il signor Spada aspetta. | Spavaldo, arrogante |
| `c1_01_08_uccio` | Uccio | Galatina | Lu signor Spada pote spettare ncora nu picca. | Il signor Spada può aspettare ancora un po'. | Calmo, provocatorio |
| `c1_01_09_esattore` | Esattore | Lecce | E tie ci sinti? Lu nipote te Turinu? Moi te la mparamu nui la crianza. | E tu chi sei? Il nipote di Torino? Ora te la insegniamo noi l'educazione. | Minaccioso, sarcastico |
| `c1_01_10_zio_cosimo` | Zio Cosimo | Galatina | Mannaggia... moi Spada se rrecorda de nui. Ma grazie, Uccio. | Mannaggia... ora Spada si ricorderà di noi. Ma grazie, Uccio. | Preoccupato ma grato |
| `c1_01_11_zio_cosimo` | Zio Cosimo | Galatina | Resta cu mie, fiju. Tocca cu me dai na manu. | Resta con me, figlio. Devi darmi una mano. | Affettuoso, serio |

#### 1.2 `c1_02_pasticciotti` — *Pasticciotti caldi* (*Pasticciotti cauti*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_02_01_zio_cosimo` | Zio Cosimo | Galatina | Lu pasticciottu se mangia cautu, cu la crema ca te arde la lingua. Auramente nu è pasticciottu. | Il pasticciotto si mangia caldo, con la crema che ti brucia la lingua. Altrimenti non è un pasticciotto. | Convinto, da maestro pasticciere |
| `c1_02_02_zio_cosimo` | Zio Cosimo | Galatina | Pija lu motorinu. Prima lu bar, poi la nonna Tetta. Spicciate! | Prendi il motorino. Prima il bar, poi nonna Tetta. Sbrigati! | Energico, mette fretta |
| `c1_02_03_barista` | Barista | Galatina | Uè, finalmente! Lu caffè cu lu pasticciottu, comu Diu cumanda. | Ehi, finalmente! Il caffè col pasticciotto, come Dio comanda. | Allegro, soddisfatto |
| `c1_02_04_nonna_tetta` | Nonna Tetta | Galatina | Uccio beddhu! Fatte vidire... sinti siccu comu nu chiou! | Uccio bello! Fatti vedere... sei magro come un chiodo! | Dolcissima, tipica nonna |
| `c1_02_05_nonna_tetta` | Nonna Tetta | Galatina | Lu Cosimu nu te dice tuttu. Spada nu bole la pasticceria: ole la terra noscia a Portu Sarvaggiu. | Cosimo non ti dice tutto. Spada non vuole la pasticceria: vuole la nostra terra a Porto Selvaggio. | Si fa seria, tono confidenziale |
| `c1_02_06_nonna_tetta` | Nonna Tetta | Galatina | Passa de la cappella de San Paulu. Padre Vito te cerca. | Passa dalla cappella di San Paolo. Padre Vito ti cerca. | Ferma, decisa |

#### 1.3 `c1_03_san_paolo` — *La cappella di San Paolo* (*Lu santu de le tarante*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_03_01_padre_vito` | Padre Vito | Italiano (cadenza salentina) | Sai la storia, Uccio? Il 29 giugno qui venivano le tarantate. Pizzicate dal ragno, dicevano. | — | Pacato, narrativo |
| `c1_03_02_padre_vito` | Padre Vito | Italiano (cadenza salentina) | Ballavano per giorni, al ritmo dei tamburelli, finché San Paolo non le liberava dal veleno. | — | Evocativo, lento |
| `c1_03_03_padre_vito` | Padre Vito | Italiano (cadenza salentina) | Oggi i ragni camminano su due gambe. Hanno rubato il registro delle terre della parrocchia: senza quello, Spada si prende tutto. | — | Duro, accorato |
| `c1_03_04_padre_vito` | Padre Vito | Italiano (cadenza salentina) | L'hanno portato alla Masseria Li Ragni, sulla strada per Soleto. Vai, e che il Santo ti protegga. | — | Solenne |
| `c1_03_05_padre_vito` | Padre Vito | Italiano (cadenza salentina) | Il registro... Grazie, figliolo. Qui c'è scritto che la pineta di Porto Selvaggio non è di Spada. Non lo sarà mai. | — | Sollevato, deciso |
| `c1_03_06_padre_vito` | Padre Vito | Italiano (cadenza salentina) | Ma adesso ti cercheranno. A Soleto c'è una ragazza che fa domande su Spada da mesi. Ninetta. Trovala. | — | Preoccupato, urgente |

---

### Capitolo 2 — Soleto, Corigliano, Melpignano, Cutrofiano (Grecìa)

#### 2.1 `c2_01_guglia` — *La notte dei diavoli* (*La notte de li diauli*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_01_01_ninetta` | Ninetta | Italiano (cadenza salentina) | Sei Uccio? Padre Vito dice che hai la testa dura. Bene: serve. | — | Sveglia, ironica |
| `c2_01_02_ninetta` | Ninetta | Italiano (cadenza salentina) | Lo sai che dicono di questa Guglia? Che Raimondello la fece costruire ai diavoli, in una notte sola. | — | Sottovoce, notte |
| `c2_01_03_ninetta` | Ninetta | Italiano (cadenza salentina) | Spada fa uguale: compra in una notte gli uliveti seccati dalla Xylella, a due soldi. E poi ci costruisce sopra. | — | Indignata, veloce |
| `c2_01_04_ninetta` | Ninetta | Italiano (cadenza salentina) | Ho le prove. Ma da stasera qualcuno mi segue... | — | Si guarda intorno, tesa |
| `c2_01_05_ninetta` | Ninetta | Italiano + griko | Qui, nella Grecìa, ancora si parla griko. 'Kalinifta', buonanotte. Mio nonno me lo diceva sempre. | — | Più rilassata, affettuosa |
| `c2_01_06_ninetta` | Ninetta | Italiano (cadenza salentina) | Domani a Melpignano c'è la festa della pizzica. Gli uomini di Spada raccolgono il pizzo dai venditori. Ci vediamo lì. | — | Determinata |

#### 2.2 `c2_02_pizzica` — *Pizzica a Melpignano* (*Pizzica e tamburrieddhi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_02_01_ninetta` | Ninetta | Italiano (cadenza salentina) | Senti i tamburelli? Diecimila persone a ballare. E in mezzo, tre uomini di Spada che girano coi soldi dei venditori. | — | Urlando leggermente sopra la musica |
| `c2_02_02_ninetta` | Ninetta | Italiano (cadenza salentina) | Quello col borsello è Rocco, detto 'Lu Scarpone'. Se lo prendiamo, prendiamo il libro dei conti. | — | Concentrata |
| `c2_02_03_lu_scarpone` | Lu Scarpone | Lecce | E tie ci sinti? Ah... lu nipote te lu pasticceri. Carusi! Cquài! | E tu chi sei? Ah... il nipote del pasticciere. Ragazzi! Qui! | Beffardo, poi urla agli scagnozzi |
| `c2_02_04_ninetta` | Ninetta | Italiano (cadenza salentina) | Guarda qua: 'Cava, martedì, tre camion'. Spada nasconde qualcosa nella vecchia cava tra Cutrofiano e Melpignano. | — | Eccitata, sfogliando il taccuino |

#### 2.3 `c2_03_cava` — *La cava* (*La cava de petra*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_03_01_ninetta` | Ninetta | Italiano (cadenza salentina) | Cutrofiano: qui facevano le pignate e i piatti di terracotta. Ora Spada usa la cava qui vicino come magazzino. | — | Operativa, chiara |
| `c2_03_02_ninetta` | Ninetta | Italiano (cadenza salentina) | Prendi il pick-up, vai alla cava e porta via il furgone col carico. Io ti aspetto a Corigliano. | — | Diretta |
| `c2_03_03_ninetta` | Ninetta | Italiano (cadenza salentina) | Sigarette, documenti falsi... e queste. Planimetrie. 'Resort Porto Selvaggio'. Lo vuole costruire davvero. | — | Sorpresa, grave |
| `c2_03_04_ninetta` | Ninetta | Italiano (cadenza salentina) | Le carte originali sono nello studio del suo avvocato a Lecce. Carrozzo. Dobbiamo prenderle. | — | Decisa |

---

### Capitolo 3 — Lecce

#### 3.1 `c3_01_barocco` — *Barocco e carte bollate* (*Carte e barocco*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_01_01_ninetta` | Ninetta | Italiano (cadenza salentina) | Lecce, la Firenze del Sud. Tutta pietra leccese: morbida da scolpire, dura da dimenticare. | — | Ammirata, poetica |
| `c3_01_02_ninetta` | Ninetta | Italiano (cadenza salentina) | Carrozzo pranza sempre all'una e mezza. Hai venti minuti, prima che torni. Lo studio è dietro la piazza. | — | Tono da colpo/briefing |
| `c3_01_03_avv_carrozzo` | Avv. Carrozzo | Italiano (leccese elegante) | Fermo! Lei non sa con chi ha a che fare. Vigilanza! | — | Furioso, altezzoso |
| `c3_01_04_ninetta` | Ninetta | Italiano (cadenza salentina) | Ecco: atti di compravendita firmati da 'proprietari' morti da vent'anni. E un nome: Mesciu Ninu, Gallipoli. | — | Soddisfatta, veloce |
| `c3_01_05_ninetta` | Ninetta | Italiano (cadenza salentina) | Era contrabbandiere negli anni Novanta, quando di notte arrivavano i motoscafi con le 'bionde'. Lui sa come Spada fa arrivare la merce. | — | Informativa |

---

### Capitolo 4 — Gallipoli & Porto Selvaggio

#### 4.1 `c4_01_mesciu_ninu` — *Le bionde di Mesciu Ninu* (*Le bionde de Mesciu Ninu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_01_01_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Lu nipote de Cosimu... Lu pasticciottu de zìuta ete l'unica cosa onesta ca nc'ete a Galatina. | Il nipote di Cosimo... Il pasticciotto di tuo zio è l'unica cosa onesta che c'è a Galatina. | Voce roca, mezzo sorriso |
| `c4_01_02_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Iu facìa le bionde, sine. Ma poi aggiu spicciatu. Spada no. | Io facevo le sigarette di contrabbando, sì. Ma poi ho smesso. Spada no. | Secco, disincantato |
| `c4_01_03_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Li vagnuni soi stannu a lu mercatu de lu pisce e se pijanu lu pizzu de li pescatori. Falli scappare e te cuntu tuttu. | I suoi ragazzi stanno al mercato del pesce e prendono il pizzo dai pescatori. Falli scappare e ti racconto tutto. | Serio, ti mette alla prova |
| `c4_01_04_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Bravu. Allora sienti: stanotte nu motoscafu rria a Portu Sarvaggiu, sutta la pineta. | Bravo. Allora senti: stanotte un motoscafo arriva a Porto Selvaggio, sotto la pineta. | Approvazione, voce bassa |
| `c4_01_05_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Iu egnu cu tie. Aggiu cunti de sistemare. | Io vengo con te. Ho dei conti da sistemare. | Duro, determinato |

#### 4.2 `c4_02_porto_selvaggio` — *Porto Selvaggio* (*Portu Sarvaggiu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_02_01_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Sciamu. E sta' attentu: a Portu Sarvaggiu li pini tènenu l'ecchi. | Andiamo. E stai attento: a Porto Selvaggio i pini hanno gli occhi. | Notturno, guardingo |
| `c4_02_02_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Vidi quai... nu suntu sigarette. Suntu sordi. Casse de sordi. | Guarda qua... non sono sigarette. Sono soldi. Casse di soldi. | Sorpreso, grave |
| `c4_02_03_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | Spada stanotte scappa. Cu la barca de Otrantu, versu l'Albania. Ma prima passa cu se pija li sordi a lu castellu. | Spada stanotte scappa. Con la barca da Otranto, verso l'Albania. Ma prima passa a prendere i soldi al castello. | Urgente |

---

### Capitolo 5 — Otranto & La Litoranea

#### 5.1 `c5_01_otranto` — *Il castello di Otranto* (*Lu castellu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_01_01_ninetta` | Ninetta | Italiano (cadenza salentina) | Otranto: la città più a est d'Italia. Il primo sole d'Italia sorge qui. | — | Breve pausa di respiro |
| `c5_01_02_ninetta` | Ninetta | Italiano (cadenza salentina) | L'auto di Spada è al porto. Dentro ci sono i registri originali. Senza quelli, niente processo. | — | Urgente, tesa |

#### 5.2 `c5_02_litoranea` — *La litoranea* (*La strata de lu mare*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_02_01_ninetta` | Ninetta *(al telefono)* | Italiano (cadenza salentina) | La litoranea è bellissima, Uccio. Ma oggi non guardare il mare: guarda gli specchietti. | — | Filtro telefonico in post; tesa, premurosa |

---

### Capitolo 6 — Santa Maria di Leuca & Finale a Galatina

#### 6.1 `c6_01_leuca` — *De finibus terrae* (*La fine de la terra*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_01_01_uccio` | Uccio | Italiano | Dicono che qui i due mari si incontrano, e si vede la linea dove cambiano colore. | — | Riflessivo, prima dello scontro |
| `c6_01_02_uccio` | Uccio | Italiano | Nonna Tetta dice che le tarantate guarivano solo quando la musica finiva. Stasera finisce la musica di Spada. | — | Freddo, risoluto |
| `c6_01_03_ottavio_spada` | Ottavio Spada | Lecce | Lu nipote te lu pasticceri. Cce te criti? Ca lu Salentu se salva cu li pasticciotti? | Il nipote del pasticciere. Cosa credi? Che il Salento si salva coi pasticciotti? | Sprezzante, gelido |
| `c6_01_04_ottavio_spada` | Ottavio Spada | Lecce | Ièu aggiu ccattatu ulivi muerti e nc'aggiu fattu oru. Sta terra ete te ci se la pigghia. | Io ho comprato ulivi morti e ci ho fatto oro. Questa terra è di chi se la prende. | Cinico, potente |
| `c6_01_05_uccio` | Uccio | Galatina | Sta terra ete de ci la fatìa. E de ci la balla. | Questa terra è di chi la lavora. E di chi la balla. | Fermo, intenso |
| `c6_01_06_ninetta` | Ninetta *(al telefono)* | Italiano (cadenza salentina) | Uccio! I Carabinieri stanno arrivando. Le prove sono in Procura. È finita. | — | Filtro telefonico; sollievo, fiatone |
| `c6_01_07_uccio` | Uccio | Galatina | No, Ninetta. Mo' ncigna la festa. | No, Ninetta. Adesso comincia la festa. | Sorriso stanco, liberatorio |

#### 6.2 `c6_02_san_paolo` — *Il 29 di giugno* (*Lu vintinove de giugnu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c6_02_01_zio_cosimo` | Zio Cosimo | Galatina | La pasticceria ete ncora noscia. E stanotte li pasticciotti suntu gratis pe tutti! | La pasticceria è ancora nostra. E stanotte i pasticciotti sono gratis per tutti! | Festoso, voce alta |
| `c6_02_02_nonna_tetta` | Nonna Tetta | Galatina | Uccio, beddhu miu. Lu santu t'à fattu la grazia. Moi balla, ca la pizzica cura tuttu. | Uccio, bello mio. Il santo ti ha fatto la grazia. Ora balla, che la pizzica cura tutto. | Commossa, felice |
| `c6_02_03_padre_vito` | Padre Vito | Italiano (cadenza salentina) | La pineta di Porto Selvaggio resterà di tutti. Il registro è tornato al suo posto. | — | Sereno, sorridente |
| `c6_02_04_mesciu_ninu` | Mesciu Ninu | Gallipoli / Sud | E iu tornu a pescare. Pisci veri, stavolta. | E io torno a pescare. Pesci veri, stavolta. | Ironico, in pace |
| `c6_02_05_ninetta` | Ninetta | Italiano (cadenza salentina) | Allora, torinese? Riparti? | — | Complicità, presa in giro dolce |
| `c6_02_06_uccio` | Uccio | Galatina | Iu? Iu restu. Quai nc'ete tantu de fare. | Io? Io resto. Qui c'è tanto da fare. | Caldo, definitivo |

---

## PARTE 2 — Missioni Secondarie (15 missioni)

#### S.1 `s_copertino_pellegrini` — *Il santo che volava* (*Lu santu ca vulava*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_copertino_01_pellegrina` | Pellegrina | Copertino (Arneo) | Quai a Cupirtinu nc'era San Giuseppe, lu santu ca vulava. Iu invece nu nchianu cchiùi mancu le scale! | Qui a Copertino c'era San Giuseppe, il santo che volava. Io invece non salgo più nemmeno le scale! | Anziana simpatica, ridacchia |
| `s_copertino_02_pellegrina` | Pellegrina | Copertino (Arneo) | Ne porti a Galatina pe' la festa de San Paulu? | Ci porti a Galatina per la festa di San Paolo? | Gentile, speranzosa |
| `s_copertino_03_pellegrina` | Pellegrina | Copertino (Arneo) | Grazie, fiju miu. San Paulu e San Giuseppe cu te benadicanu tutti e doi! | Grazie, figlio mio. San Paolo e San Giuseppe ti benedicano tutti e due! | Riconoscente, affettuosa |

#### S.2 `s_cutrofiano_pignate` — *Le pignate di Cutrofiano* (*Le pignate*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_cutrofiano_01_mesciu_pasquale` | Mesciu Pasquale | Cutrofiano (Galatina/Grecìa) | Pignate, piatti, fischietti de terracotta. A Cutrufianu le facimu de cinquecent'anni. | Pignate, piatti, fischietti di terracotta. A Cutrofiano le facciamo da cinquecento anni. | Fiero, artigiano anziano |
| `s_cutrofiano_02_mesciu_pasquale` | Mesciu Pasquale | Cutrofiano (Galatina/Grecìa) | Portale a lu mercatu de Maje. Chianu, ca suntu fràggili! | Portale al mercato di Maglie. Piano, che sono fragili! | Si raccomanda col dito alzato |
| `s_cutrofiano_03_venditrice` | Venditrice | Maglie / Galatina | Tutte sane! Mesciu Pascali sape scocchiare li curieri. | Tutte intere! Mastro Pasquale sa scegliere i corrieri. | Soddisfatta, vivace |

#### S.3 `s_galatina_olive` — *Le olive di nonna Tetta* (*Le ulie de la nonna*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_olive_01_nonna_tetta` | Nonna Tetta | Galatina | La Xylella s'à pijatu mezzu uliveto. Ma l'arberi ca restanu ànu fattu ulie belle. | La Xylella si è presa mezzo uliveto. Ma gli alberi che restano hanno fatto olive belle. | Un po' malinconica, poi fiera |
| `s_galatina_olive_02_nonna_tetta` | Nonna Tetta | Galatina | Pija l'Apetta de lu nonnu e portale a lu trappitu de Sujanu. | Prendi l'Apetta del nonno e portale al frantoio di Sogliano. | Pratica |
| `s_galatina_olive_03_raccoglitore` | Raccoglitore | Galatina | Le cassette suntu pronte. Mena, ca lu trappitu chiude a menzadia! | Le cassette sono pronte. Dai, che il frantoio chiude a mezzogiorno! | Sudato, svelto |
| `s_galatina_olive_04_frantoiano` | Frantoiano | Sogliano (Galatina) | Ulie sane! Quist'annu l'oju de la nonna Tetta ete lu meju de lu paese. | Olive sane! Quest'anno l'olio di nonna Tetta è il migliore del paese. | Entusiasta |

#### S.4 `s_galatina_pasticciotti` — *Pasticciotti a domicilio* (*Pasticciotti a casa*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_galatina_past_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Tre vassoi pe' li bar de lu centru. Ca lu pasticciottu friddu nu se inde! | Uccio! Tre vassoi per i bar del centro. Che il pasticciotto freddo non si vende! | Di corsa, dal laboratorio |

#### S.5 `s_gallipoli_pesce` — *Pesce fresco per Nardò* (*Pisce friscu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pesce_01_pescivendolo` | Pescivendolo | Gallipoli | Ricci, cozze, scampi. Lu pisce de Caddhripuli se mangia la matina stessa, auramente ete peccatu! | Ricci, cozze, scampi. Il pesce di Gallipoli si mangia la mattina stessa, sennò è peccato! | Voce squillante da mercato |
| `s_gallipoli_pesce_02_cuoco` | Cuoco | Nardò (Arneo) | Mmh, sape de mare. Stasira crudu de mare pe' tutti! | Mmh, sa di mare. Stasera crudo di mare per tutti! | Goloso, compiaciuto |

#### S.6 `s_gallipoli_pirati` — *I pirati del porto* (*Li pirati de lu portu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_gallipoli_pirati_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stanotte ànu rrubbatu doi motori. Suntu sempre li stessi carusi, a lu molu. | Stanotte hanno rubato due motori. Sono sempre gli stessi ragazzi, al molo. | Infastidito, duro |
| `s_gallipoli_pirati_02_mesciu_ninu` | Mesciu Ninu | Gallipoli | Bravu. Li motori suntu sani. Crai se pesca! | Bravo. I motori sono a posto. Domani si pesca! | Soddisfatto |

#### S.7 `s_lecce_cartapesta` — *Il santo di cartapesta* (*Lu santu de cartapesta*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_lecce_carta_01_mastro` | Mastro cartapestaio | Lecce | Carta, colla e gessu. Tre misi te fatìa pe' sta statua te San Paulu. | Carta, colla e gesso. Tre mesi di fatica per questa statua di San Paolo. | Orgoglioso, lento |
| `s_lecce_carta_02_mastro` | Mastro cartapestaio | Lecce | Padre Vito la spetta a Galatina pe' la festa. Nu la rumpire! | Padre Vito la aspetta a Galatina per la festa. Non romperla! | Severo, preoccupato |
| `s_lecce_carta_03_padre_vito` | Padre Vito | Italiano (cadenza salentina) | È perfetta. Sembra che stia per parlare. La porteremo in processione il 29 giugno. | — | Meravigliato |

#### S.8 `s_lecce_taxi` — *Taxi barocco* (*Lu taxi de lu barroccu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_lecce_taxi_01_tassista` | Tassista | Lecce | Me sta dole la schiena... Fammi lu piacìre, porta tie li turisti osçe. | Ho il mal di schiena... Fammi il favore, porta tu i turisti oggi. | Si tiene la schiena, stanco |
| `s_lecce_taxi_02_turista` | Turista | Inglese | Hello! Ehm... Santa Croce, please? The baroque church! | — | Entusiasta, accento inglese |
| `s_lecce_taxi_03_uccio` | Uccio | Italiano + Galatina | Mena, sali. Ti faccio vedere la Firenze del Sud. | — | Simpatico, disinvolto |
| `s_lecce_taxi_04_turista` | Turista | Inglese | Wow... it looks like lace made of stone! | — | Stupita |
| `s_lecce_taxi_05_uccio` | Uccio | Italiano | Pietra leccese. Morbida da scolpire, dura da dimenticare. | — | Mezzo sorriso (cita Ninetta!) |
| `s_lecce_taxi_06_turista` | Turista | Inglese | Grazie! This is for you. | — | Grata |
| `s_lecce_taxi_07_uccio` | Uccio | Galatina | Grazie a tie. E mangia nu pasticciottu, prima de partire! | — | Cordiale, salutando |

#### S.9 `s_leuca_litoranea` — *La litoranea in Vespa* (*La litoranea*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_leuca_lit_01_giovane` | Giovane | Leuca / Sud | La litoranea Leuca–Otrantu ete la strata cchiùi bella de lu mundu. Ma tie quantu nci metti? | La litoranea Leuca–Otranto è la strada più bella del mondo. Ma tu quanto ci metti? | Sfidante, gasato |

#### S.10 `s_melpignano_tamburelli` — *Tamburelli per la Notte* (*Tamburrieddhi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_melpignano_01_tamburellista` | La tamburellista | Melpignano (Grecìa) | Lu concertone ncigna tra cinque minuti e li tamburrieddhi suntu rimasti a Curiglianu e a Sulìtu! | Il concertone comincia tra cinque minuti e i tamburelli sono rimasti a Corigliano e a Soleto! | Agitata, di fretta |
| `s_melpignano_02_tamburellista` | La tamburellista | Melpignano (Grecìa) | Giusti giusti! Sienti? Mo' sì ca la pizzica pote ncignare. | Giusto in tempo! Senti? Ora sì che la pizzica può cominciare. | Esultante |

#### S.11 `s_otranto_alba` — *L'alba più a est d'Italia* (*L'arba*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_otranto_alba_01_fotografa` | Fotografa | Italiano | A Punta Palascia il sole sorge prima che in tutta Italia. Ma se arriviamo tardi, niente foto! | — | Premurosa, svelta |
| `s_otranto_alba_02_uccio` | Uccio | Galatina | Mena, nchiana. Lu sule nu spetta a nisciunu. | Dai, sali. Il sole non aspetta nessuno. | Rapido, sicuro |
| `s_otranto_alba_03_fotografa` | Fotografa | Italiano | Eccolo... il primo sole d'Italia. E noi siamo i primi a vederlo. | — | Sussurrato, incantata |

#### S.12 `s_portocesareo_ricci` — *Ricci di mare per Lecce* (*Li rizzi*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_pcesareo_01_pescatore` | Pescatore | Porto Cesareo (Arneo) | Li rizzi se mangianu cu lu pane, a la riva. Ma a Lecce li paganu bene, se rrìanu frischi! | I ricci si mangiano col pane, in riva al mare. Ma a Lecce li pagano bene, se arrivano freschi! | Pratico, gioviale |
| `s_pcesareo_02_cuoco` | Cuoco | Lecce / centrale | Frischi frischi! Spaghetti cu li rizzi pe' tutti stasira. | Freschissimi! Spaghetti ai ricci per tutti stasera. | Soddisfatto |

#### S.13 `s_portoselvaggio_pulito` — *Porto Selvaggio pulita* (*Portu Sarvaggiu pulitu*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_pselvaggio_01_volontaria` | Volontaria | Nardò / Galatina | Ogni estate la pineta se inchie de buttije e plastica. Ne sèrvenu doi manu de cchiùi. | Ogni estate la pineta si riempie di bottiglie e plastica. Servono due mani in più. | Determinata, amichevole |

#### S.14 `s_soleto_gara` — *La gara della Guglia* (*La cursa de la Guja*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_soleto_gara_01_toto` | Totò lu Vespista | Soleto (Grecìa/Galatina) | Dìcenu ca la Guja la fìcera li diauli intra na notte. Iu fazzu lu giru de la Grecìa in tre minuti. | Dicono che la Guglia l'hanno fatta i diavoli in una notte. Io faccio il giro della Grecìa in tre minuti. | Sborone, divertente |
| `s_soleto_gara_02_toto` | Totò lu Vespista | Soleto (Grecìa/Galatina) | Vinci tie, e la Vespetta ete toa pe' osce. | Vinci tu, e la Vespetta è tua per oggi. | Guascone |

#### S.15 `s_tricase_quercia` — *La quercia dei cento cavalieri* (*La cerqua*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_tricase_01_guida` | Guida | Italiano | Si racconta che sotto la Quercia Vallonea abbiano trovato riparo cento cavalieri. Andiamo a vederla? | — | Cordiale, professionale |
| `s_tricase_02_uccio` | Uccio | Galatina | Sciamu. La macchina ete quai. | Andiamo. La macchina è qui. | Spiccio |
| `s_tricase_03_guida` | Guida | Italiano | Eccola: secoli di storia sotto queste fronde. In Salento anche gli alberi hanno qualcosa da raccontare. | — | Calorosa |

---

## PARTE 3 — Uccio fuori missione (Free-roam & Gameplay)

> Uccio è di **Galatina**, ma torna da Torino: alterna battute in galatinese schietto ad altre in italiano sporcato di dialetto.

### 3.1 Quando prende/ruba un veicolo

| ID file | Battuta | Traduzione (`it`) | Situazione / Nota |
|---|---|---|---|
| `uccio_auto_01` | Scusa, me serve nu picca. Poi te la tornu! | Scusa, mi serve un po'. Poi te la riporto! | Ruba un'auto (ironico, di corsa) |
| `uccio_auto_02` | Scindi, mena, ca tegnu premura! | Scendi, dai, che ho fretta! | Tira fuori il conducente |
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
| `npc_lec_chiac_03` | Uomo | Quandu ieni a ccasa, porta nnu pasticciottu! | Quando vieni a casa, porta un pasticciotto! | Al telefono / con un amico |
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
| `npc_fuga_01` | Galatina | San Paulu miu! Stu cristianu ete pacciu! | San Paolo mio! Quest'uomo è pazzo! | Urlando mentre scappa |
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
| `cmb_fiacchi_spot_04` | Lecce | Lu signor Spada te manda li saluti! | Il signor Spada ti manda i saluti! | Beffardo |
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
| `cmb_fiacchi_hit_05` | Galatina | Spada nu se la scorda sta cosa... | Spada non se la dimentica questa cosa... | A terra, rancoroso |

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
| `radio_norma_05` | **Pasticceria De Paolis** | Voce Zio Cosimo | *Pasticceria De Paolis, Piazza San Pietro a Galatina. Lu pasticciottu originale: se nu te arde la lingua, nu ete nosciu!* | Fatto da Zio Cosimo, simpatico |
| `radio_norma_06` | **Ferrovie del Sud Estremo** | Annuncio da stazione | *Ferrovie del Sud Estremo: Lecce, Galatina, Gallipoli, Otranto, Leuca. Prima o poi... arriviamo!* | Tono da altoparlante stazione, ironico |
| `radio_norma_07` | **Banca Impopolare Pugliese** | Speaker veloce | *Banca Impopolare Pugliese: i tuoi soldi, i nostri interessi. Mutui a tassi... ne sentimu!* | Spot comico stile GTA |
| `radio_norma_08` | **La Notte della Tarantola** | Speaker entusiasta | *Torna a Melpignano La Notte della Tarantola! Tamburrieddhi, pizzica e lu sule ca nasce. Nu mancare!* | Carico, da evento |

---

## PARTE 7 — Forme dialettali da confermare (revisione prima di registrare)

Come da regola della skill `salento-dialetto`, ecco le forme delle **nuove battute** (e due piccoli dettagli già nei JSON) su cui conviene un tuo ok da parlante di zona prima di registrarle:

1. **Verbi / forme usate nelle battute nuove (Galatina):**
   - `guitare` (*comu guiti?*) per "guidare" — a Galatina usate `guitare` o `guidare`?
   - `tuzzare` (*m'ài tuzzatu*) per "urtare" — va bene o preferisci un altro verbo (es. `mbestire` / `spingere`)?
   - `fuscere` (*fusci!*) vs `scappare` — per "scappa!" a Galatina viene più naturale `fusci!` o `scappa!`?
   - `iutu` vs `aiutu` (a Lecce Garrisi ha `iutu`) — per "aiuto!" urlando in fuga va meglio `aiutu!`?
   - `cangiatu` / `scasciare la capu` / `mazzate` / `pacciu` / `scindi` ("scendi") — tornano tutte naturali a Galatina?
   - `sta spara` / `sta rria` / `sta scìamu` — il costrutto con `sta` per gli NPC ti suona bene così?
   - `tegnu premura` ("ho fretta") — si usa a Galatina o preferisci `tegnu prescia` / `sta fazzu tardi`?
2. **Due piccole cose già nei JSON delle missioni (se vuoi sistemarle prima di registrare):**
   - In `c1_02_pasticciotti.json`, Nonna Tetta dice `nu bole` (con la `b` invece di `nu mbole` / `nu ole`) — a Galatina come si dice "non vuole"?
   - In `s_galatina_olive.json` e `c4_01_mesciu_ninu.json`, `uliveto` e `cunti de sistemare`: controlla se in lettura ti scorrono naturali o preferisci cambiarli leggermente mentre doppi.
