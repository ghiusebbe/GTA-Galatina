# Copione di doppiaggio — *Salento Stories* (BOZZA TEMPORANEA)

> ⚠️ Versione provvisoria: battute e dialetto ancora da rivedere, non registrare.

Copione di tutte le battute del gioco, rigenerato dalle missioni con `python3 Tools/genera_copione.py`.

- **Parte 1:** missioni principali (capitoli 1–5, 24 missioni — 439 battute)
- **Parte 2:** missioni secondarie (483 battute)
- **Parti 3–6:** Uccio fuori missione, pedoni e automobilisti, nemici e alleati, piazza e Radio Norma (246 battute)
- **Parte 7:** forme dialettali da confermare prima di registrare
- **Parte 8:** attività e telefono (390 battute), dai loro file di dati

**Totale:** **1558 battute.** Il carattere di ogni voce è in `Docs/Salento/VOCI.md`.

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
| **Gino** | 201 | Galatina | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| **Uccio** | 170 | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Spiritoso, autoironico; si ferma nei momenti veri |
| **Nonna Tetta** | 39 | Galatina | Lenta, ordini brevi, ricordi come risposte |
| **Ottavio Scrascia** | 34 | Lecce | Cortese, caldo; più è pericoloso più parla piano |
| **Mesciu Ninu** | 33 | Gallipoli | Poche parole, pause, umorismo asciutto e amaro |
| **Don Totò** | 29 | Copertino (Arneo) | Dignitoso, stanco, amaro |
| **Lu Scarpone** | 27 | Lecce | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| **Maresciallo Greco** | 25 | Italiano (i carabinieri parlano sempre italiano) | Calmo, stanco, onesto |
| **Mamma Nzina** | 23 | Galatina | La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| **Don Mimmo** | 18 | Galatina | Appassionato di motori, parla dei pezzi come di persone |
| **Zio Cosimo** | 17 | Galatina | Caldo, minimizza, svia sul cibo |
| **Il Ragioniere** | 15 | Italiano (Torino), sempre al telefono | Gentilissimo, preciso; conta gli interessi come il meteo |
| **Junior** | 13 | Italiano con inglese da manager | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| **Ninetta** | 11 | Italiano veloce (radio), qualche parola griko | Rapida, pratica, impaziente |
| **La commissaria** | 10 | Italiano (Roma, registro da prefettura) | Asciutta, stanca, non si stupisce più di niente |
| **Avv. Carrozzo** | 8 | Lecce, registro alto | Altezzoso, poi panico |
| **Esattore** | 7 | Lecce | Falsa educazione, commenta i danni come il meteo |
| **Uomo del Ragioniere** | 6 | Italiano (Torino) | Educato, senza fretta |
| **Incappucciato** | 4 | Lecce | Poche parole |
| **Ferramenta** | 3 | Galatina | Si lamenta e paga |
| **Giostraio** | 3 | Galatina | Spaccone, poi no |
| **Ladro** | 3 | Lecce | Strafottente, poi spaventato |
| **Esattore giovane** | 2 | Lecce | Annoiato, legge tutto dal telefono, parla troppo |
| **Piromane** | 2 | Lecce | Sbrigativo |
| **Contadino** | 2 | Corigliano | Arrabbiato, in ronda |
| **Lu Mutu** | 2 | Lecce | Non parla: dice solo «Bum» |
| **Parcheggiatore** | 2 | Porto Cesareo (Arneo) | Minaccia gentile |
| **Geometra** | 2 | Italiano | Pauroso |
| **Il terzo** | 2 | Italiano (Lecce bene) | Arrogante |
| **Padre Vito** | 2 | Italiano colto, cadenza salentina | Ironia secca, prudente, mai predica |
| **Abusivo** | 1 | Galatina | Urla dall'alto |
| **Radio Grecìa** | 1 | Italiano (speaker) | Tono da notiziario |
| Personaggi delle secondarie (pellegrina, turisti, falegname, ladri...) | 205 | Ognuno col dialetto del suo paese | Vedi colonna zona |

---

## PARTE 1 — Missioni principali (capitoli 1–5)

> Generata da `Tools/genera_copione.py`: le battute sono **alla lettera** quelle dei JSON in `Assets/Salento/Resources/Salento/missions/`. Per cambiare una battuta si cambia il JSON e si rigenera.
> Dove `it` è «—» la battuta è già in italiano.

### Capitolo 1 — Il ritorno (Galatina)

#### `c1_01_lu_ritornu` — *Il ritorno* (*Lu ritornu*)

> Uccio torna a Galatina dopo dieci anni con un borsone giallo che non è suo: mezzo milione del Ragioniere di Torino, da consegnare alla cava vecchia alle sette.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_01_01_gino` | Gino | Galatina | Uccioooo! Dece anni! Te si' fattu bruttu. | Uccioooo! Dieci anni! Ti sei fatto brutto. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tie si' sempre lu stessu. Nu ete nu cumplimentu. | E tu sei sempre lo stesso. Non è un complimento. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_03_gino` | Gino | Galatina | E stu bursone giallu? Ce porti, li panni? | E questo borsone giallo? Che porti, i panni? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Panni. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_05_gino` | Gino | Galatina | Pìsanu, sti panni. | Pesano, questi panni. | Prova a sollevarlo |
| `c1_01_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tegnu pressa, Gino. Nchiana. | Ho fretta, Gino. Sali. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_07_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Antonio. Sono le diciotto e quarantadue. La consegna è alle diciannove. | — | Al telefono. Torinese, gentilissimo |
| `c1_01_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sto andando, Ragioniere. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_09_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Li conti davanti al sensale, banconota per banconota. Poi mi telefona. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_01_10_gino` | Gino | Galatina | Ci era? | Chi era? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu principale. | Il principale. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_12_gino` | Gino | Galatina | E ce fatìa faci, a Turinu? | E che lavoro fai, a Torino? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Portu cose. | Porto cose. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_14_gino` | Gino | Galatina | Comu lu postinu. | Come il postino. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Comu lu postinu. Ma li cani suntu cchiùi grossi. | Come il postino. Ma i cani sono più grossi. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nu c'è ciuvieddhri. | Non c'è nessuno. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_17_gino` | Gino | Galatina | Meju. Turnamu a casa. | Meglio. Torniamo a casa. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_18_incappucciato` | Incappucciato | Lecce | Bonasira. Lu bursone. | Buonasera. Il borsone. | Poche parole |
| `c1_01_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Io aspetto il sensale. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_20_incappucciato` | Incappucciato | Lecce | Lu sensale nu ene. Lu bursone. | Il sensale non viene. Il borsone. | Poche parole |
| `c1_01_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lo sapete di chi sono, questi soldi? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_22_incappucciato` | Incappucciato | Lecce | Mo' suntu li nosci. | Adesso sono nostri. | Poche parole |
| `c1_01_23_gino` | Gino | Galatina | Iu vau cu chiamu aiutu! | Io vado a chiamare aiuto! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_24_incappucciato` | Incappucciato | Lecce | Vui doi: mparàtili la strata te casa. | Voi due: insegnategli la strada di casa. | Poche parole |
| `c1_01_25_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Sono le diciannove e undici. Non mi ha telefonato. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_01_26_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Me li hanno presi. Erano in tre, col passamontagna. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_27_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Mi dispiace molto. Allora sono cinquecentomila, più il tre per cento a settimana. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_01_28_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il tre a settimana? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_29_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Non sono io, Antonio. È la matematica. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_01_30_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Mi dicono che lì a fine giugno fate una bella festa. Facciamo per San Paolo. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_01_31_gino` | Gino | Galatina | Uccio! Stai bbuenu? L'aggiu cuntati: èranu tre. | Uccio! Stai bene? Li ho contati: erano tre. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_32_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E l'aiutu? | E l'aiuto? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_33_gino` | Gino | Galatina | Nu pijava. | Non prendeva. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_01_34_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sciamu a casa de nonna. | Andiamo a casa di nonna. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_35_nonna_tetta` | Nonna Tetta | Galatina | Ài mangiatu? | Hai mangiato? | Lenta, ordini brevi, ricordi come risposte |
| `c1_01_36_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nonna, aggiu persu menzu milione de euru. | Nonna, ho perso mezzo milione di euro. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_01_37_nonna_tetta` | Nonna Tetta | Galatina | Allora nu ài mangiatu. Assèttate. | Allora non hai mangiato. Siediti. | Lenta, ordini brevi, ricordi come risposte |

#### `c1_02_pasticciotti` — *Pasticciotti e bionde* (*Pasticciotti e bionde*)

> Lo zio Cosimo consegna pasticciotti all'alba, e sotto i vassoi ci mette le sigarette. Tre bar prima che si sveglino i vigili.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_02_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! T'à fattu mangiare, la nonna? | Uccio! Ti ha fatto mangiare, la nonna? | Caldo, minimizza, svia sul cibo |
| `c1_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu, la vetrina è scasciata. | Zio, la vetrina è sfasciata. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_03_zio_cosimo` | Zio Cosimo | Galatina | Nienti. Ventu. | Niente. Vento. | Caldo, minimizza, svia sul cibo |
| `c1_02_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu, me sèrvenu sordi. Tanti. | Zio, mi servono soldi. Tanti. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_05_zio_cosimo` | Zio Cosimo | Galatina | Tanti nu ne tegnu. Tegnu le cunsegne de la matina. | Tanti non ne ho. Ho le consegne del mattino. | Caldo, minimizza, svia sul cibo |
| `c1_02_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Pasticciotti. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_07_zio_cosimo` | Zio Cosimo | Galatina | Pasticciotti. E sutta, le bionde. | Pasticciotti. E sotto, le bionde. | Caldo, minimizza, svia sul cibo |
| `c1_02_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ziu. Tie indi sigarette de contrabbandu? | Zio. Tu vendi sigarette di contrabbando? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_09_zio_cosimo` | Zio Cosimo | Galatina | Iu indu pasticciotti. Le bionde li fàcenu cumpagnia. | Io vendo pasticciotti. Le bionde gli fanno compagnia. | Caldo, minimizza, svia sul cibo |
| `c1_02_10_zio_cosimo` | Zio Cosimo | Galatina | Tre bar, prima cu rrìanu li vigili. Va' chianu. Ma fusci. | Tre bar, prima che arrivino i vigili. Vai piano. Ma corri. | Caldo, minimizza, svia sul cibo |
| `c1_02_11_esattore` | Esattore | Lecce | Bongiornu. Tie sinti lu nipote te mesciu Cosimu. | Buongiorno. Tu sei il nipote di mastro Cosimo. | Falsa educazione, commenta i danni come il meteo |
| `c1_02_12_esattore` | Esattore | Lecce | Zìuta inde bionde e nu paca lu cuntributu te le luminarie. | Tuo zio vende bionde e non paga il contributo delle luminarie. | Falsa educazione, commenta i danni come il meteo |
| `c1_02_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Le luminarie. Sulle sigarette. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_14_esattore_giovane` | Esattore giovane | Lecce | Stae tuttu scrittu cquài: duemila a putea. Cchiù le bionde. | Sta tutto scritto qui: duemila a bottega. Più le bionde. | Legge dal telefono, annoiato |
| `c1_02_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E a chi lo devo, questo contributo? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_16_esattore` | Esattore | Lecce | A la festa. La festa ete te tutti. | Alla festa. La festa è di tutti. | Falsa educazione, commenta i danni come il meteo |
| `c1_02_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Allora offro io. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_18_gino` | Gino | Galatina | Uccio! Quiddhri suntu de Scrascia! | Uccio! Quelli sono di Scrascia! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_02_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E ci è Scrascia? | E chi è Scrascia? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_20_gino` | Gino | Galatina | Lu re de le feste. Luminarie, bande, matrimoni. Quai fatìanu tutti pe' iddhru. | Il re delle feste. Luminarie, bande, matrimoni. Qui lavorano tutti per lui. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_02_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tutti? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_02_22_gino` | Gino | Galatina | Iu no. Iu tegnu sulu nu debitu cu iddhru. | Io no. Io ho solo un debito con lui. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `c1_03_gli_ulivi` — *L'ulivo che brucia* (*Fòcu a l'ulivetu*)

> Un uomo con la giacca ha offerto mille euro a ettaro per l'uliveto secco della nonna. Lei ha detto no. Stanotte dall'uliveto sale il fumo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_03_01_nonna_tetta` | Nonna Tetta | Galatina | Osci s'à presentatu unu cu la giacca. Mille euru a ettaru. | Oggi si è presentato uno con la giacca. Mille euro a ettaro. | Lenta, ordini brevi, ricordi come risposte |
| `c1_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tre ettari de ulivi sicchi. Nonna, indi. | Tre ettari di ulivi secchi. Nonna, vendi. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_03_nonna_tetta` | Nonna Tetta | Galatina | L'ulivi nu se ìndenu. | Gli ulivi non si vendono. | Lenta, ordini brevi, ricordi come risposte |
| `c1_03_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Suntu muerti, nonna. | Sono morti, nonna. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_05_nonna_tetta` | Nonna Tetta | Galatina | Puru nonnuta è muertu. E nu l'aggiu indutu. | Anche tuo nonno è morto. E non l'ho venduto. | Lenta, ordini brevi, ricordi come risposte |
| `c1_03_06_nonna_tetta` | Nonna Tetta | Galatina | Vidi fore. Ddhrai, versu l'ulivetu. | Guarda fuori. Lì, verso l'uliveto. | Lenta, ordini brevi, ricordi come risposte |
| `c1_03_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | …Fumu. | …Fumo. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_08_nonna_tetta` | Nonna Tetta | Galatina | La scupetta de nonnuta sta a la casetta. Mena. | Il fucile di tuo nonno sta alla casetta. Sbrigati. | Lenta, ordini brevi, ricordi come risposte |
| `c1_03_09_piromane` | Piromane | Lecce | Vidi ca la vecchia tene nu nipote. | Guarda che la vecchia ha un nipote. | Sbrigativo |
| `c1_03_10_piromane` | Piromane | Lecce | E lu nipote tene na scupetta. Spara! | E il nipote ha un fucile. Spara! | Sbrigativo |
| `c1_03_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | «Parco Agrivoltaico San Paolo. Energia pulita per il Salento.» Il volantino ce l'avevano loro. | — | Legge un foglio preso dal furgone |
| `c1_03_12_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | L'ài stutatu? | L'hai spento? | Al telefono. Lenta, ordini brevi, ricordi come risposte |
| `c1_03_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Stutatu. Nonna, lu canusci a Scrascia? | Spento. Nonna, lo conosci Scrascia? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_14_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | Quiddhru de le luminarie. Saluta sempre pe' primu. | Quello delle luminarie. Saluta sempre per primo. | Al telefono. Lenta, ordini brevi, ricordi come risposte |
| `c1_03_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ole la terra toa. | Vuole la tua terra. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_03_16_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | La òlenu tutti. Ete la mia. | La vogliono tutti. È mia. | Al telefono. Lenta, ordini brevi, ricordi come risposte |

#### `c1_04_cavallo_de_ritornu` — *Cavallo di ritorno* (*Lu cavaddhru de ritornu*)

> L'idea è di Gino: rubare una macchina grossa e farsi pagare per ridarla. Fuori dalla sala slot ce n'è una che sembra una nave.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c1_04_01_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Antonio, prima settimana. Siamo a cinquecentoquindicimila. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_04_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci sto lavorando, Ragioniere. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_03_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Lo so. Anche la matematica. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c1_04_04_gino` | Gino | Galatina | Uccio, tegnu n'idea. | Uccio, ho un'idea. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | L'urtima idea toa era nu lidu a Sujanu. | La tua ultima idea era un lido a Sogliano. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_06_gino` | Gino | Galatina | Lu mare nu c'era, vabbè. Sienti: pijamu na machina grossa e telefunamu a lu patrunu. | Il mare non c'era, vabbè. Senti: prendiamo una macchina grossa e telefoniamo al padrone. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_07_gino` | Gino | Galatina | Ci la ole ntorna, paca. | Se la rivuole, paga. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il cavallo di ritorno. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_09_gino` | Gino | Galatina | Fore a la sala slot ci n'è una ca pare na nave. Fidate de mie. | Fuori dalla sala slot ce n'è una che sembra una nave. Fidati di me. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_10_don_mimmo` | Don Mimmo | Galatina | Ci me l'à purtata, sta signura? | Chi me l'ha portata, questa signora? | Accarezza il cofano |
| `c1_04_11_gino` | Gino | Galatina | Mo' telefunu iu. Pronto? Tanimu la machina voscia. Cincumila, e la truvati sana. | Adesso telefono io. Pronto? Abbiamo la vostra macchina. Cinquemila, e la trovate sana. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino. Da che telefono stai chiamando? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_13_gino` | Gino | Galatina | De lu meu. Tegnu li minuti gratis. | Dal mio. Ho i minuti gratis. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_14_don_mimmo` | Don Mimmo | Galatina | Uccio. Sta machina ete de Scrascia. | Uccio. Questa macchina è di Scrascia. | Appassionato di motori, parla dei pezzi come di persone |
| `c1_04_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_16_gino` | Gino | Galatina | Ah. Eccu percé parìa na nave. | Ah. Ecco perché sembrava una nave. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c1_04_17_don_mimmo` | Don Mimmo | Galatina | Tie'. Quista l'à lassata nu cliente ca nu è turnatu cchiùi. | Tieni. Questa l'ha lasciata un cliente che non è più tornato. | Gli passa una pistola |
| `c1_04_18_don_mimmo` | Don Mimmo | Galatina | Intantu l'aggiu luatu tre rote. Pe' sicurezza. | Intanto le ho tolto tre ruote. Per sicurezza. | Appassionato di motori, parla dei pezzi come di persone |
| `c1_04_19_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Bonasira. Sinti tie ca m'ài pigghiatu la machina? | Buonasera. Sei tu che mi hai preso la macchina? | Al telefono. Calmo, quasi divertito |
| `c1_04_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Dipende. Chi parla? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_21_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Ottavio. Tre te li mei stannu a nterra, sentu. | Ottavio. Tre dei miei stanno a terra, sento. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c1_04_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Hanno sparato prima loro. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_23_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Nu te preoccupare. Ànu sbagliatu iddhri. | Non ti preoccupare. Hanno sbagliato loro. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c1_04_24_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Unu ca me inde la machina mia, lu ogghiu canuscere. Crai, a la masseria. | Uno che mi vende la macchina mia, lo voglio conoscere. Domani, alla masseria. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c1_04_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E la macchina? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c1_04_26_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Pòrtamela. Cu tutte le rote. | Portamela. Con tutte le ruote. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |

### Capitolo 2 — I capi (Galatina, le cave, la costa, Lecce)

#### `c2_01_lu_cuntributu` — *Il contributo* (*Lu cuntributu*)

> Scrascia non è arrabbiato per la macchina. Anzi: dice che troverà chi ha rubato il borsone, e intanto dà a Uccio un lavoro. Tre amici non hanno pagato le luminarie.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_01_01_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio De Paolis. Lu nipote te lu pasticciere. | Uccio De Paolis. Il nipote del pasticciere. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Le ho riportato la macchina. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_03_ottavio_scrascia` | Ottavio Scrascia | Lecce | Cu tre rote noe. Bravu. Lu Scarpone ulìa cu te minamu intra na cava. | Con tre ruote nuove. Bravo. Lo Scarpone voleva che ti buttassimo in una cava. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_04_lu_scarpone` | Lu Scarpone | Lecce | Ncora lu ogghiu. | Lo voglio ancora. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_01_05_ottavio_scrascia` | Ottavio Scrascia | Lecce | Aggiu saputu ca t'ànu rrubbatu. A casa mia! Me scornu ièu pe' iddhri. | Ho saputo che ti hanno derubato. A casa mia! Mi vergogno io per loro. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lei sa chi è stato? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_07_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ncora no. Ma cquài nu se move fogghia ca ièu nu sacciu. Nu te preoccupare: li truamu. | Ancora no. Ma qui non si muove foglia che io non sappia. Non ti preoccupare: li troviamo. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_08_ottavio_scrascia` | Ottavio Scrascia | Lecce | Intantu fatìi pe' mie. Tre amici nu ànu pacatu le luminarie. Va' e salùtali. | Intanto lavori per me. Tre amici non hanno pagato le luminarie. Vai e salutali. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E se non salutano? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_10_ottavio_scrascia` | Ottavio Scrascia | Lecce | Saluta cchiù forte. | Saluta più forte. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_11_ferramenta` | Ferramenta | Galatina | Duemila? L'annu passatu èranu mille! | Duemila? L'anno scorso erano mille! | Si lamenta e paga |
| `c2_01_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Auannu le luci suntu a led. | Quest'anno le luci sono a led. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_13_ferramenta` | Ferramenta | Galatina | …Tie'. E salutame a zìuta. | …Tieni. E salutami tuo zio. | Si lamenta e paga |
| `c2_01_14_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Ce te dau? Su' cauti cauti. | Uccio! Che ti do? Sono caldi caldi. | Caldo, minimizza, svia sul cibo |
| `c2_01_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Duemila euru, ziu. Pe' le luminarie. | Duemila euro, zio. Per le luminarie. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_16_zio_cosimo` | Zio Cosimo | Galatina | …Mo' fatìi pe' iddhru. | …Adesso lavori per lui. | Caldo, minimizza, svia sul cibo |
| `c2_01_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Pe' mo'. | Per adesso. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_18_zio_cosimo` | Zio Cosimo | Galatina | Tie': mille, e dùdici pasticciotti. Lu restu, ventu. | Tieni: mille, e dodici pasticciotti. Il resto, vento. | Caldo, minimizza, svia sul cibo |
| `c2_01_19_giostraio` | Giostraio | Galatina | Iu a Scrascia nu li dau cchiùi nienti. Aggiu chiamatu li cuggini mei. | Io a Scrascia non do più niente. Ho chiamato i miei cugini. | Spaccone, poi no |
| `c2_01_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quanti cuggini? | Quanti cugini? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_21_giostraio` | Giostraio | Galatina | Tre. Cu le pistole. | Tre. Con le pistole. | Spaccone, poi no |
| `c2_01_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Allora su' seimila. | Allora sono seimila. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_23_giostraio` | Giostraio | Galatina | Tie'! Pìjate tuttu! Puru li biglietti de le giostre! | Tieni! Prenditi tutto! Anche i biglietti delle giostre! | Spaccone, poi no |
| `c2_01_24_ottavio_scrascia` | Ottavio Scrascia | Lecce | Mancanu tricentu euru. | Mancano trecento euro. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_25_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Spese. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_01_26_ottavio_scrascia` | Ottavio Scrascia | Lecce | Bravu. Ci nu rrubba picca, rrubba mutu. | Bravo. Chi non ruba poco, ruba molto. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_01_27_lu_scarpone` | Lu Scarpone | Lecce | Ièu nu me fidu. | Io non mi fido. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_01_28_ottavio_scrascia` | Ottavio Scrascia | Lecce | Tie nu te fidi mancu te màmmata. Pe' quistu te tegnu. | Tu non ti fidi neanche di tua madre. Per questo ti tengo. | Cortese, caldo; più è pericoloso più parla piano |

#### `c2_02_le_buste` — *Le buste* (*Le buste de li ziti*)

> Stasera alla Masseria Li Ragni si sposano due di Milano. Trecento invitati a tavola, e i regali nei bagagliai: è lì che i ladri vanno a cercare.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_02_01_ottavio_scrascia` | Ottavio Scrascia | Lecce | Stasira se spòsanu doi te Milanu. Tricentu invitati. | Stasera si sposano due di Milano. Trecento invitati. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_02_02_ottavio_scrascia` | Ottavio Scrascia | Lecce | L'annu passatu, mentre tagghiàvanu la torta, m'ànu apertu vinti machine. | L'anno scorso, mentre tagliavano la torta, mi hanno aperto venti macchine. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_02_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Rubano dalle macchine, non dai tavoli. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_04_ottavio_scrascia` | Ottavio Scrascia | Lecce | A li tàuli nc'è la gente. Statte a lu parcheggiu. E nu mangiare li cunfetti. | Ai tavoli c'è la gente. Stai al parcheggio. E non mangiare i confetti. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_02_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scrascia? Sono già passati. Li seguo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_06_ottavio_scrascia` | Ottavio Scrascia (al telefono) | Lecce | Vidi ca la torta la tàgghianu a le undici. | Guarda che la torta la tagliano alle undici. | Al telefono. Cortese, caldo; più è pericoloso più parla piano |
| `c2_02_07_ladro` | Ladro | Lecce | Quistu ete lu carusu te la limousine! | Questo è il ragazzo della limousine! | Strafottente, poi spaventato |
| `c2_02_08_ladro` | Ladro | Lecce | Lu Scarpone à dittu ca a lu parcheggiu nu nc'era nisciunu! | Lo Scarpone ha detto che al parcheggio non c'era nessuno! | Strafottente, poi spaventato |
| `c2_02_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lo Scarpone? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_10_ottavio_scrascia` | Ottavio Scrascia | Lecce | Centuquaranta buste. Nu ne manca una. | Centoquaranta buste. Non ne manca una. | Cortese, caldo; più è pericoloso più parla piano |
| `c2_02_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Erano ragazzi dello Scarpone. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_02_12_ottavio_scrascia` | Ottavio Scrascia | Lecce | Lu sacciu. | Lo so. | Piano, senza guardarlo |
| `c2_02_13_lu_scarpone` | Lu Scarpone | Lecce | Ottaviu, ièu… | Ottavio, io… | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_02_14_ottavio_scrascia` | Ottavio Scrascia | Lecce | Roccu. Ncora sta dici? | Rocco. Stai ancora dicendo? | Cortese, caldo; più è pericoloso più parla piano |
| `c2_02_15_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio, tie'. E te crai fatìi cu iddhru: cussì ve canusciti. | Uccio, tieni. E da domani lavori con lui: così vi conoscete. | Cortese, caldo; più è pericoloso più parla piano |

#### `c2_03_la_guardiania` — *La guardiania* (*La guardiania*)

> Lu Scarpone vende ai contadini la guardiania dei campi. A Corigliano c'è uno che non la paga, e ha un trattore nuovo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_03_01_lu_scarpone` | Lu Scarpone | Lecce | Tie a mie nu me piaci. | Tu a me non piaci. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Me lo dicono in tanti. Poi mi conoscono, e peggiora. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_03_lu_scarpone` | Lu Scarpone | Lecce | A Curiànu nc'è unu ca nu paca la guardiania. Tene nu tratture nou. | A Corigliano c'è uno che non paga la guardiania. Ha un trattore nuovo. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_03_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E noi glielo guardiamo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_05_lu_scarpone` | Lu Scarpone | Lecce | Nui ni lu pigghiamu. Poi iddhru paca, e lu tratture torna. | Noi glielo prendiamo. Poi lui paga, e il trattore torna. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_03_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Prima lo derubate, poi lo proteggete. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_07_lu_scarpone` | Lu Scarpone | Lecce | Se chiama serviziu cumpletu. | Si chiama servizio completo. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_03_08_contadino` | Contadino | Corigliano | Ci sinti? Quai facimu la ronda, ogne notte! | Chi sei? Qui facciamo la ronda, ogni notte! | Arrabbiato, in ronda |
| `c2_03_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Aggiu sbagliatu strata. | Ho sbagliato strada. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_10_contadino` | Contadino | Corigliano | A le doi de notte? Pijati le mazze! | Alle due di notte? Prendete le mazze! | Arrabbiato, in ronda |
| `c2_03_11_lu_scarpone` | Lu Scarpone | Lecce | Crai lu chiamu ièu. Milleduecentu l'annu, e li torna lu tratture. | Domani lo chiamo io. Milleduecento l'anno, e gli torna il trattore. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_03_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E se non paga nemmeno così? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_03_13_lu_scarpone` | Lu Scarpone | Lecce | Tene puru le pecure. | Ha anche le pecore. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |

#### `c2_04_materiale_inerte` — *Materiale inerte* (*Petra e veleni*)

> Venti fusti da portare di notte alla cava. Lu Scarpone dice che è materiale inerte, e che sotto i pannelli non scava nessuno per trent'anni.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_04_01_lu_scarpone` | Lu Scarpone | Lecce | Fusti. Vinti. Nu li fare catìre e nu li ndurare. | Fusti. Venti. Non farli cadere e non annusarli. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_04_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Cosa c'è dentro? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_03_lu_scarpone` | Lu Scarpone | Lecce | Materiale inerte. | Materiale inerte. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_04_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Inerte. E perché fuma? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_05_lu_scarpone` | Lu Scarpone | Lecce | Ete inerte ca fuma. | È inerte che fuma. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_04_06_lu_scarpone` | Lu Scarpone | Lecce | Li mini a la cava. Sutta li pannelli nu scava nisciunu pe' trent'anni. | Li butti alla cava. Sotto i pannelli non scava nessuno per trent'anni. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_04_07_abusivo` | Abusivo | Galatina | Sta cava è occupata! Stanotte scaricamu nui! | Questa cava è occupata! Stanotte scarichiamo noi! | Urla dall'alto |
| `c2_04_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | C'è la fila anche per i veleni. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_09_lu_scarpone` | Lu Scarpone (al telefono) | Lecce | Ài scaricatu? | Hai scaricato? | Al telefono. Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_04_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | C'era altra gente che scaricava. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_11_lu_scarpone` | Lu Scarpone (al telefono) | Lecce | Tutti scàricanu cquài. Ete lu postu cchiù sicuru te lu Salentu. | Tutti scaricano qui. È il posto più sicuro del Salento. | Al telefono. Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_04_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Io qui ci sono già stato. Con un borsone giallo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_04_13_lu_scarpone` | Lu Scarpone (al telefono) | Lecce | Cquài nci pàssanu tutti. | Qui ci passano tutti. | Al telefono. Dopo una pausa |

#### `c2_05_la_marmotta` — *La marmotta* (*La marmotta*)

> Un ferro pieno di polvere infilato nella fessura del bancomat: la chiamano marmotta. Il Muto la piazza, Uccio tiene la piazza. Quaranta secondi.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_05_01_lu_scarpone` | Lu Scarpone | Lecce | Lu Mutu te spetta a Aradeo, a lu bancomat te la Banca Impopolare. | Il Muto ti aspetta ad Aradeo, al bancomat della Banca Impopolare. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_05_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il Muto. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_05_03_lu_scarpone` | Lu Scarpone | Lecce | Nu dice mai nienti. Face sulu bum. | Non dice mai niente. Fa solo bum. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_05_04_lu_scarpone` | Lu Scarpone | Lecce | Se chiama marmotta: nu fierru chinu te pòrvere, intra la fessura. Tie tieni la chiazza. | Si chiama marmotta: un ferro pieno di polvere, dentro la fessura. Tu tieni la piazza. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_05_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quanto ci mette? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_05_06_lu_scarpone` | Lu Scarpone | Lecce | Quaranta secondi. Li metronotte, trenta. | Quaranta secondi. I metronotte, trenta. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_05_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tu sei il Muto. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_05_08_lu_mutu` | Lu Mutu | Lecce | … | — | Annuisce e infila il ferro nel bancomat |
| `c2_05_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Piacere. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_05_10_lu_mutu` | Lu Mutu | Lecce | Bum. | — | Indica di allontanarsi |
| `c2_05_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ha parlato. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_05_12_lu_scarpone` | Lu Scarpone | Lecce | Quarantamila. Menu la parte te Ottaviu, menu la mia, menu lu Mutu… | Quarantamila. Meno la parte di Ottavio, meno la mia, meno il Muto… | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c2_05_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Meno la matematica. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_05_14_lu_scarpone` | Lu Scarpone | Lecce | Te rèstanu millecincucentu. | Ti restano millecinquecento. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |

#### `c2_06_lu_daziu` — *Il dazio* (*Lu daziu*)

> Il figlio di Scrascia ha un lido a Porto Cesareo e un problema: il lido accanto non paga il dazio. Un quarto dell'incasso, più il parcheggio.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_06_01_junior` | Junior | Italiano con inglese da manager | Tu sei quello nuovo di papà. Io sono Junior, CEO del Lido Ionio Experience. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | CEO di un lido. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_06_03_junior` | Junior | Italiano con inglese da manager | Papà fa le feste, io faccio l'experience. Lettino, ombrellone, storytelling: quaranta euro. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_04_junior` | Junior | Italiano con inglese da manager | Il problema è il lido accanto. Non paga il dazio. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il dazio. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_06_06_junior` | Junior | Italiano con inglese da manager | Un quarto dell'incasso, più il parcheggio, più due ragazzi nostri alla sicurezza. È una partnership. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E se dicono di no? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_06_08_junior` | Junior | Italiano con inglese da manager | Per questo papà ha mandato te. Io non posso sudare, ho un meeting. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_09_parcheggiatore` | Parcheggiatore | Porto Cesareo (Arneo) | Cinque euru, capu. Ci nu, la machina se riga sula. | Cinque euro, capo. Altrimenti la macchina si riga da sola. | Minaccia gentile |
| `c2_06_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vengo da parte del Lido Experience. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_06_11_parcheggiatore` | Parcheggiatore | Porto Cesareo (Arneo) | Dilli a Junior cu se ccatta nu mare sou! | Di' a Junior di comprarsi un mare suo! | Minaccia gentile |
| `c2_06_12_junior` | Junior | Italiano con inglese da manager | Quanto c'è? | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tremilaquattro. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_06_14_junior` | Junior | Italiano con inglese da manager | In un giorno? Io col brand ne faccio la metà. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vendi lettini a quaranta euro. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_06_16_junior` | Junior | Italiano con inglese da manager | È un posizionamento. …Non dirlo a papà. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c2_06_17_junior` | Junior | Italiano con inglese da manager | A te ti fa guidare la limousine. A me mai. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |

#### `c2_07_l_asta` — *L'asta* (*L'asta*)

> Alle dieci il tribunale di Lecce mette all'asta sei ettari di terra secca a Galatina. Si sono presentati in quattro. L'avvocato Carrozzo ne vuole uno solo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_07_01_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | De Paolis. Il signor Scrascia mi dice che lei è una persona pratica. | — | Altezzoso, poi panico |
| `c2_07_02_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Alle dieci vanno all'asta sei ettari a Galatina. Terra secca. Si sono presentati in quattro. | — | Altezzoso, poi panico |
| `c2_07_03_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E ne deve arrivare uno. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_04_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Il mio. Il primo degli altri è un geometra: cento euro e un assegno postdatato. | — | Altezzoso, poi panico |
| `c2_07_05_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Il secondo ama molto la sua macchina. Il terzo è armato. | — | Altezzoso, poi panico |
| `c2_07_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E lei da che parte sta? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_07_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Io sto con chi vince. Stessa tariffa. | — | Altezzoso, poi panico |
| `c2_07_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Geometra. Cento euro e un assegno, e lei stamattina ha la febbre. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_09_geometra` | Geometra | Italiano | L'assegno è postdatato. | — | Pauroso |
| `c2_07_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Come la febbre. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_11_geometra` | Geometra | Italiano | …Mi sento già poco bene. | — | Pauroso |
| `c2_07_12_il_terzo` | Il terzo | Italiano (Lecce bene) | Tu sei quello di Carrozzo. Diglielo: la terra di Galatina la compro io. | — | Arrogante |
| `c2_07_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sei ettari di ulivi secchi. A che ti servono? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_14_il_terzo` | Il terzo | Italiano (Lecce bene) | Chiedilo a quelli di Torino. Pagano il triplo. | — | Arrogante |
| `c2_07_15_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Aggiudicato. Sei ettari, cento euro più le spese. | — | Altezzoso, poi panico |
| `c2_07_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quello di Santa Croce diceva che a Torino pagano il triplo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_17_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | A Torino pagano sempre. È arrivare, che è difficile. | — | Sorride, poi smette |
| `c2_07_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Cosa vuol dire? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_07_19_avv_carrozzo` | Avv. Carrozzo | Lecce, registro alto | Niente. Una battuta da avvocato. | — | Altezzoso, poi panico |

#### `c2_08_la_legalita` — *La legalità* (*La legalità*)

> A Galatina il Comune è sciolto, e da Roma hanno mandato una commissaria a portare la legalità. Ha una fotografia del bancomat di Aradeo, ed è venuta bene.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c2_08_01_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | De Paolis Antonio. Aradeo, ore tre e dodici. Guardi com'è venuto bene. | — | Gli mostra una fotografia |
| `c2_08_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Non sono io. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_08_03_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | L'Alfa è rubata, ma la Pandora parcheggiata dietro è a noleggio a nome suo. | — | Asciutta, stanca, non si stupisce più di niente |
| `c2_08_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Cosa vuole? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_08_05_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | Mi hanno mandata da Roma a portare la legalità. La legalità costa. | — | Asciutta, stanca, non si stupisce più di niente |
| `c2_08_06_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | La sala scommesse di Maglie non versa niente al Comune. Cioè a me. Stanotte lei va a prendere l'incasso. | — | Asciutta, stanca, non si stupisce più di niente |
| `c2_08_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | È di Scrascia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_08_08_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | Per questo ci va lei e non i vigili. | — | Asciutta, stanca, non si stupisce più di niente |
| `c2_08_09_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | Quarantadue. Bene. | — | Asciutta, stanca, non si stupisce più di niente |
| `c2_08_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E la mia parte? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_08_11_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | La sua parte è che la fotografia resta nel mio cassetto. | — | Asciutta, stanca, non si stupisce più di niente |
| `c2_08_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scrascia cercherà chi è stato. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c2_08_13_la_commissaria` | La commissaria | Italiano (Roma, registro da prefettura) | Certo. E glielo dirò io, quando mi converrà. | — | Asciutta, stanca, non si stupisce più di niente |

### Capitolo 3 — Il tradimento (Lecce, la masseria)

#### `c3_01_lu_bursone` — *Il borsone giallo* (*Lu bursone giallu*)

> Scrascia ha un lavoro di fiducia: portare un borsone all'avvocato Carrozzo, a Lecce, con la Maserotti. Il borsone è giallo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_01_01_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Antonio, sesta settimana. Cinquecentonovantasettemila e ventisei. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c3_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ne ho messi da parte quarantamila. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_03_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Lo vede? Con la matematica non si vince. Si rimanda. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c3_01_04_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio, fìgghiu. Stu bursone a l'avvocatu Carrozzo, a Lecce. Pe' le terre. | Uccio, figliolo. Questo borsone all'avvocato Carrozzo, a Lecce. Per le terre. | Cortese, caldo; più è pericoloso più parla piano |
| `c3_01_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | …È giallo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_06_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ete nu bursone. | È un borsone. | Cortese, caldo; più è pericoloso più parla piano |
| `c3_01_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ne avevo uno uguale. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_08_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ne ìndenu tanti. Pigghia la Maserotti: osce è la toa. | Ne vendono tanti. Prendi la Maserotti: oggi è tua. | Cortese, caldo; più è pericoloso più parla piano |
| `c3_01_09_lu_scarpone` | Lu Scarpone | Lecce | Va' chianu. Nu te pèrdere. | Vai piano. Non ti perdere. | Sorride, per la prima volta |
| `c3_01_10_uomo_del_ragioniere` | Uomo del Ragioniere | Italiano (Torino) | Antonio. Il Ragioniere ti saluta. | — | Educato, senza fretta |
| `c3_01_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Dov'è Carrozzo? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_12_uomo_del_ragioniere` | Uomo del Ragioniere | Italiano (Torino) | L'avvocato oggi è in ferie. Bel borsone. | — | Educato, senza fretta |
| `c3_01_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Me l'ha dato Scrascia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_14_uomo_del_ragioniere` | Uomo del Ragioniere | Italiano (Torino) | Il signor Scrascia ci ha telefonato. Dice che ha trovato il ladro, e che gira ancora con la nostra borsa. | — | Educato, senza fretta |
| `c3_01_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | …Mi ha venduto. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_16_uomo_del_ragioniere` | Uomo del Ragioniere | Italiano (Torino) | È la matematica, Antonio. | — | Educato, senza fretta |
| `c3_01_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino. Ci lu sapìa ca rriava a le sei e menza cu nu bursone? | Gino. Chi lo sapeva che arrivavo alle sei e mezza con un borsone? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_18_gino` | Gino | Galatina | Uccio, ce sta dici… | Uccio, che stai dicendo… | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c3_01_19_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu sapìi sulu tie. | Lo sapevi solo tu. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_20_gino` | Gino | Galatina | M'ànu luatu lu debitu! Dudicimila euru, Uccio! | Mi hanno tolto il debito! Dodicimila euro, Uccio! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c3_01_21_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Menzu milione pe' dudicimila. | Mezzo milione per dodicimila. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_01_22_gino` | Gino | Galatina | Nu sapìa quantu c'era! Tie dicìi «panni»! | Non sapevo quanto c'era! Tu dicevi «panni»! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |

#### `c3_02_lassatu_pe_muertu` — *Lasciato per morto* (*Lassatu pe' muertu*)

> Uccio va alla masseria a salutare Scrascia. Più forte.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c3_02_01_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | Addù stai? | Dove sei? | Al telefono. Lenta, ordini brevi, ricordi come risposte |
| `c3_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Vau cu salutu a Scrascia. | Vado a salutare Scrascia. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_03_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | Ài mangiatu? | Hai mangiato? | Al telefono. Lenta, ordini brevi, ricordi come risposte |
| `c3_02_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Doppu, nonna. | Dopo, nonna. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_05_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio. Me sta spari a li carusi. | Uccio. Mi stai sparando ai ragazzi. | Piano, senza alzarsi |
| `c3_02_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il borsone l'avevi tu. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_07_ottavio_scrascia` | Ottavio Scrascia | Lecce | Ièu li sordi me li su' tenuti, e le terre puru. Tie eri lu postinu. | Io i soldi me li sono tenuti, e le terre pure. Tu eri il postino. | Cortese, caldo; più è pericoloso più parla piano |
| `c3_02_08_ottavio_scrascia` | Ottavio Scrascia | Lecce | Te ulìa bene, sai. Ma nu ladru nci ulìa. | Ti volevo bene, sai. Ma un ladro ci voleva. | Cortese, caldo; più è pericoloso più parla piano |
| `c3_02_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scrascia, io adesso ti… | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_10_lu_scarpone` | Lu Scarpone | Lecce | Mo' sì ca me piaci. | Adesso sì che mi piaci. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c3_02_11_ottavio_scrascia` | Ottavio Scrascia | Lecce | Nu te preoccupare. Te pòrtanu a casa quiddhri te Turinu. | Non ti preoccupare. Ti portano a casa quelli di Torino. | Cortese, caldo; più è pericoloso più parla piano |
| `c3_02_12_don_tot` | Don Totò | Copertino (Arneo) | Sinti vivu? | Sei vivo? | Dignitoso, stanco, amaro |
| `c3_02_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nu lu sacciu. | Non lo so. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_14_don_tot` | Don Totò | Copertino (Arneo) | T'aggiu truvatu intra lu campu meu. T'ànu sparatu doi fiate. Male. | Ti ho trovato nel mio campo. Ti hanno sparato due volte. Male. | Dignitoso, stanco, amaro |
| `c3_02_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Male comu? | Male come? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_16_don_tot` | Don Totò | Copertino (Arneo) | Male pe' iddhri. Sinti vivu. | Male per loro. Sei vivo. | Dignitoso, stanco, amaro |
| `c3_02_17_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tie ci sinti? | E tu chi sei? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_18_don_tot` | Don Totò | Copertino (Arneo) | Totò. Iu suntu muertu de tre anni. Pe' lu Comune. | Totò. Io sono morto da tre anni. Per il Comune. | Dignitoso, stanco, amaro |
| `c3_02_19_don_tot` | Don Totò | Copertino (Arneo) | Scrascia m'à fattu murire cu na firma, e s'à pijatu la terra. | Scrascia mi ha fatto morire con una firma, e si è preso la terra. | Dignitoso, stanco, amaro |
| `c3_02_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E comu se stae, de muerti? | E come si sta, da morti? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c3_02_21_don_tot` | Don Totò | Copertino (Arneo) | Nu se pàcanu tasse. | Non si pagano tasse. | Dignitoso, stanco, amaro |

### Capitolo 4 — L'esilio (Copertino, Gallipoli, le campagne)

#### `c4_01_la_ronda` — *La ronda* (*La ronda de notte*)

> Alle quattro di notte vengono a prendersi le angurie di Don Totò: quarantacinque quintali, col furgone. In campagna la ronda se la fanno i contadini.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_01_01_don_tot` | Don Totò | Copertino (Arneo) | Sai sparare? | Sai sparare? | Dignitoso, stanco, amaro |
| `c4_01_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ultimamente sì. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_03_don_tot` | Don Totò | Copertino (Arneo) | Stanotte ènenu pe' li sarginischi. Quarantacinque quintali, cu lu furgone. | Stanotte vengono per le angurie. Quarantacinque quintali, col furgone. | Dignitoso, stanco, amaro |
| `c4_01_04_don_tot` | Don Totò | Copertino (Arneo) | Prima te rrùbbanu. Poi te ìndenu la guardiania. | Prima ti derubano. Poi ti vendono la guardiania. | Dignitoso, stanco, amaro |
| `c4_01_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Servizio completo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_06_don_tot` | Don Totò | Copertino (Arneo) | Tie': la doppietta de sìrama. Iu su' muertu, nu pozzu sparare. | Tieni: la doppietta di mio padre. Io sono morto, non posso sparare. | Dignitoso, stanco, amaro |
| `c4_01_07_ladro` | Ladro | Lecce | Ci sinti? Cquài lu patrunu ete muertu! | Chi sei? Qui il padrone è morto! | Strafottente, poi spaventato |
| `c4_01_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Appunto. Mi manda lui. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_09_don_tot` | Don Totò | Copertino (Arneo) | Quattru? | Quattro? | Dignitoso, stanco, amaro |
| `c4_01_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quattru. | Quattro. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_11_don_tot` | Don Totò | Copertino (Arneo) | Lu furgone ete de lu Scarpone. Canuscu la targa. | Il furgone è dello Scarpone. Conosco la targa. | Dignitoso, stanco, amaro |
| `c4_01_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Totò. Tie lu sai addù tene li sordi, Scrascia? | Totò. Tu lo sai dove tiene i soldi, Scrascia? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_13_don_tot` | Don Totò | Copertino (Arneo) | Sacciu addù tene tuttu. Aggiu fatiatu trent'anni pe' iddhru, prima cu moru. | So dove tiene tutto. Ho lavorato trent'anni per lui, prima di morire. | Dignitoso, stanco, amaro |
| `c4_01_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Allora ni li sciamu a pijare. | Allora ce li andiamo a prendere. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_01_15_don_tot` | Don Totò | Copertino (Arneo) | A menzi. | A metà. | Dignitoso, stanco, amaro |

#### `c4_02_le_bionde` — *Le bionde di Mesciu Ninu* (*Le bionde de Mesciu Ninu*)

> A Gallipoli le sigarette le ha sbarcate per trent'anni Mesciu Ninu. Adesso le sbarca Junior, a Porto Selvaggio, e Ninu paga per pescare.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_02_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Tie sinti lu muertu de Scrascia. | Tu sei il morto di Scrascia. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Girano le voci. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu mare cunta. | Il mare parla. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Stanotte Junior sbarca le bionde a Portu Sarvaggiu. | Stanotte Junior sbarca le sigarette a Porto Selvaggio. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_05_mesciu_ninu` | Mesciu Ninu | Gallipoli | Trent'anni l'aggiu sbarcate iu. Mo' sbarca iddhru, e iu pacu. | Trent'anni le ho sbarcate io. Adesso sbarca lui, e io pago. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ni le pijamu ntorna. A menzi. | Ce le riprendiamo. A metà. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_07_mesciu_ninu` | Mesciu Ninu | Gallipoli | Nchiana. | Sali. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_08_mesciu_ninu` | Mesciu Ninu | Gallipoli | Stuta li fari. | Spegni i fari. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nu se vide nienti. | Non si vede niente. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_10_mesciu_ninu` | Mesciu Ninu | Gallipoli | Appuntu. | Appunto. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_11_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quattru. Doi cu la mitraglietta. | Quattro. Due con la mitraglietta. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tie? | E tu? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_13_mesciu_ninu` | Mesciu Ninu | Gallipoli | Iu guardu lu furgone. | Io guardo il furgone. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_14_mesciu_ninu` | Mesciu Ninu | Gallipoli | Ottanta casse. | Ottanta casse. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_02_15_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quaranta e quaranta. | Quaranta e quaranta. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_02_16_mesciu_ninu` | Mesciu Ninu | Gallipoli | Quaranta e trentanove. Una l'aggiu aperta. | Quaranta e trentanove. Una l'ho aperta. | Poche parole, pause, umorismo asciutto e amaro |

#### `c4_03_lu_portavalori` — *Il portavalori* (*Lu furgone de li sordi*)

> Ogni venerdì l'incasso delle slot di Scrascia va da Maglie a Lecce su un furgone, con la scorta. Passa dalla strada di Corigliano.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_03_01_nonna_tetta` | Nonna Tetta | Galatina | Dicìanu ca eri muertu. | Dicevano che eri morto. | Lenta, ordini brevi, ricordi come risposte |
| `c4_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quasi, nonna. | Quasi, nonna. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_03_03_nonna_tetta` | Nonna Tetta | Galatina | Ài mangiatu? | Hai mangiato? | Lenta, ordini brevi, ricordi come risposte |
| `c4_03_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nonna, li sordi ca portu li tieni tie. Sutta la chianca. | Nonna, i soldi che porto li tieni tu. Sotto la chianca. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_03_05_nonna_tetta` | Nonna Tetta | Galatina | Quanti? | Quanti? | Lenta, ordini brevi, ricordi come risposte |
| `c4_03_06_don_tot` | Don Totò | Copertino (Arneo) | Lu furgone de le slot. Ogne venerdìa, de Maje a Lecce: centumila. | Il furgone delle slot. Ogni venerdì, da Maglie a Lecce: centomila. | Dignitoso, stanco, amaro |
| `c4_03_07_nonna_tetta` | Nonna Tetta | Galatina | La chianca ete grande. | La chianca è grande. | Lenta, ordini brevi, ricordi come risposte |
| `c4_03_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mintu lu camiu de traversu a la strata de Curiànu, e li spettamu. | Metto il camion di traverso sulla strada di Corigliano, e li aspettiamo. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_03_09_nonna_tetta` | Nonna Tetta | Galatina | Novantanovemila novecentu ottanta. | Novantanovemila novecento ottanta. | Ha già contato tutto |
| `c4_03_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mancanu vinti euru. | Mancano venti euro. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_03_11_don_tot` | Don Totò | Copertino (Arneo) | Aggiu pijatu le sigarette. | Ho preso le sigarette. | Dignitoso, stanco, amaro |

#### `c4_04_ura_de_chiusura` — *L'ora di chiusura* (*L'ura de chiusura*)

> La domenica delle partite la sala scommesse di Galatina tiene dentro l'incasso fino al lunedì. Uccio entra da cliente e non esce. Don Totò passa dal muro.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_04_01_don_tot` | Don Totò | Copertino (Arneo) | Domenica de partite. Li sordi stannu intra finu a crai. | Domenica di partite. I soldi stanno dentro fino a domani. | Dignitoso, stanco, amaro |
| `c4_04_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Iu trasu de cliente e me chiudu intra lu bagnu. | Io entro da cliente e mi chiudo nel bagno. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_04_03_don_tot` | Don Totò | Copertino (Arneo) | Iu trasu de la casa vacante de costi. Lu muru ete de tufu: lu canuscu. | Io entro dalla casa vuota accanto. Il muro è di tufo: lo conosco. | Dignitoso, stanco, amaro |
| `c4_04_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Quantu ci minti? | Quanto ci metti? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_04_05_don_tot` | Don Totò | Copertino (Arneo) | Aggiu fattu lu cavamonti quarant'anni. Nu quartu d'ura. | Ho fatto il cavamonti quarant'anni. Un quarto d'ora. | Dignitoso, stanco, amaro |
| `c4_04_06_don_tot` | Don Totò (al telefono) | Copertino (Arneo) | Su' trasutu. Pija li sacchi. | Sono entrato. Prendi i sacchi. | Al telefono. Dignitoso, stanco, amaro |
| `c4_04_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Totò, nc'è na telecamera. | Totò, c'è una telecamera. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_04_08_don_tot` | Don Totò (al telefono) | Copertino (Arneo) | E nc'è puru lu guardianu. Mo' rria. | E c'è anche il guardiano. Adesso arriva. | Al telefono. Dignitoso, stanco, amaro |
| `c4_04_09_don_mimmo` | Don Mimmo (al telefono) | Galatina | Uccio! Stau fore cu la 157. Nchiana, ca lu mutore è cautu. | Uccio! Sto fuori con la 157. Sali, che il motore è caldo. | Al telefono. Appassionato di motori, parla dei pezzi come di persone |
| `c4_04_10_don_mimmo` | Don Mimmo | Galatina | Sittantamila. E la 157 mancu nu graffiu. | Settantamila. E la 157 neanche un graffio. | Appassionato di motori, parla dei pezzi come di persone |
| `c4_04_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Don Mimmo, de crai la sala la apru iu. | Don Mimmo, da domani la sala la apro io. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_04_12_don_mimmo` | Don Mimmo | Galatina | E Scrascia? | E Scrascia? | Appassionato di motori, parla dei pezzi come di persone |
| `c4_04_13_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Scrascia paca ncora la luce. | Scrascia paga ancora la luce. | Spiritoso, autoironico; si ferma nei momenti veri |

#### `c4_05_la_cava` — *La cava* (*La cava*)

> Sotto la cava di Lu Scarpone ci sono i fusti, e sopra devono arrivare i pannelli. Chi ha la cava ha in mano tutti e due.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_05_01_don_tot` | Don Totò | Copertino (Arneo) | La cava ete lu core de lu Scarpone. Sutta stannu li fusti, susu ènenu li pannelli. | La cava è il cuore dello Scarpone. Sotto stanno i fusti, sopra vengono i pannelli. | Dignitoso, stanco, amaro |
| `c4_05_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ci tene la cava tene li fusti. E ci tene li fusti tene a Scrascia. | Chi ha la cava ha i fusti. E chi ha i fusti ha Scrascia. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_05_03_don_tot` | Don Totò | Copertino (Arneo) | Sei cristiani. E iddhru. | Sei uomini. E lui. | Dignitoso, stanco, amaro |
| `c4_05_04_don_tot` | Don Totò | Copertino (Arneo) | Va' chianu, ca la doppietta ete carica. | Vai piano, che la doppietta è carica. | Dignitoso, stanco, amaro |
| `c4_05_05_don_tot` | Don Totò | Copertino (Arneo) | Ne mancanu tre. E iddhru. | Ne mancano tre. E lui. | Dignitoso, stanco, amaro |
| `c4_05_06_lu_scarpone` | Lu Scarpone | Lecce | De Paolis! Tie eri muertu! | De Paolis! Tu eri morto! | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c4_05_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mi hanno sparato male. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_05_08_lu_scarpone` | Lu Scarpone | Lecce | La prossima fiata te sparu ièu. | La prossima volta ti sparo io. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c4_05_09_don_tot` | Don Totò | Copertino (Arneo) | Se n'è fusciutu. | Se n'è scappato. | Dignitoso, stanco, amaro |
| `c4_05_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Torna. Intantu la cava ete noscia. | Torna. Intanto la cava è nostra. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_05_11_don_tot` | Don Totò | Copertino (Arneo) | E li fusti? | E i fusti? | Dignitoso, stanco, amaro |
| `c4_05_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | I fusti sono l'assicurazione. | — | Spiritoso, autoironico; si ferma nei momenti veri |

#### `c4_06_lu_fiju` — *Il figlio del re* (*Lu fiju de lu re*)

> Junior fa l'experience sotto l'ombrellone, con quattro guardie. Mesciu Ninu vuole il lido. Uccio vuole sapere dove sta suo padre la notte di San Paolo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c4_06_01_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lu fiju de lu re. Quattru guardie. | Il figlio del re. Quattro guardie. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_06_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E iddhru? | E lui? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_06_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Sutta l'ombrellone. | Sotto l'ombrellone. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_06_04_junior` | Junior | Italiano con inglese da manager | Non sparare! Ti do il lido! Ti do il brand! | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c4_06_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Tuo padre mi ha venduto a Torino. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_06_06_junior` | Junior | Italiano con inglese da manager | Venderebbe anche me, se valessi qualcosa! | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c4_06_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La notte di San Paolo. Dove sta? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_06_08_junior` | Junior | Italiano con inglese da manager | Alla masseria. Fa i fuochi per gli amici, con quattro uomini. Gli altri sono tutti in piazza per le luminarie. | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c4_06_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il lido da oggi lo tiene Mesciu Ninu. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c4_06_10_mesciu_ninu` | Mesciu Ninu | Gallipoli | Lettinu, vinti euru. | Lettino, venti euro. | Poche parole, pause, umorismo asciutto e amaro |
| `c4_06_11_junior` | Junior | Italiano con inglese da manager | Venti? Ma è un posizionamento sbagl… | — | Il figlio di Scrascia: pieno di sé, vigliacco, parla di brand |
| `c4_06_12_mesciu_ninu` | Mesciu Ninu | Gallipoli | Vinti. | Venti. | Poche parole, pause, umorismo asciutto e amaro |

### Capitolo 5 — Il re (Galatina, Corigliano, la masseria)

#### `c5_01_lu_cuntu` — *Il conto di Gino* (*Lu cuntu de Ginu*)

> Uccio torna a Galatina. Al Bar Sport c'è un conto aperto da due mesi, e non è di caffè.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_01_01_esattore` | Esattore | Lecce | Dudicimila, Ginu. Lu debitu è turnatu. | Dodicimila, Gino. Il debito è tornato. | Falsa educazione, commenta i danni come il meteo |
| `c5_01_02_gino` | Gino | Galatina | Ma Scrascia me l'à luatu! | Ma Scrascia me l'ha tolto! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_03_esattore` | Esattore | Lecce | Lu debitu nu more mai. | Il debito non muore mai. | Falsa educazione, commenta i danni come il meteo |
| `c5_01_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Buonasera. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_05_esattore_giovane` | Esattore giovane | Lecce | …Quistu nu era muertu? | …Questo non era morto? | Annoiato, legge tutto dal telefono, parla troppo |
| `c5_01_06_gino` | Gino | Galatina | Uccio! Lu sapìa ca eri vivu! Lu sapìa! | Uccio! Lo sapevo che eri vivo! Lo sapevo! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Gino. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_08_gino` | Gino | Galatina | Ccìdime. Tieni ragione. Ccìdime. | Uccidimi. Hai ragione. Uccidimi. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Nu te ccidu. Vivu me costi menu. | Non ti uccido. Da vivo mi costi meno. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_10_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu debitu tou mo' lu tegnu iu. Cafè gratis pe' sempre. E guidi tie. | Il tuo debito adesso lo tengo io. Caffè gratis per sempre. E guidi tu. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_11_gino` | Gino | Galatina | Pe' sempre quantu? | Per sempre quanto? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Sempre. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_13_gino` | Gino | Galatina | Addù sciamu? | Dove andiamo? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | A cuntare le guardie de Scrascia. | A contare le guardie di Scrascia. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_15_gino` | Gino | Galatina | Tegnu n'idea. | Ho un'idea. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | No. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_17_gino` | Gino | Galatina | Uccio, crai è Santu Paulu. | Uccio, domani è San Paolo. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lu sacciu. | Lo so. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_19_gino` | Gino | Galatina | A Santu Paulu nu se spara. | A San Paolo non si spara. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Li fochi còprenu tuttu. | I fuochi coprono tutto. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_21_nonna_tetta` | Nonna Tetta | Galatina | Stu fessa ce face quai? | Questo fesso che ci fa qui? | Lenta, ordini brevi, ricordi come risposte |
| `c5_01_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Guida. | Guida. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_01_23_gino` | Gino | Galatina | Nonna Tetta, iu… | Nonna Tetta, io… | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_01_24_nonna_tetta` | Nonna Tetta | Galatina | Nu sta cuntu cu tie. Uccio: ài mangiatu? | Non sto parlando con te. Uccio: hai mangiato? | Lenta, ordini brevi, ricordi come risposte |

#### `c5_02_in_onda` — *In onda* (*A l'aria*)

> Alla commissaria serve un colpevole per domani, davanti alle telecamere. Ninetta di Radio Grecìa ha un mese di telefonate registrate, e dodici minuti per mandarle in onda.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_02_01_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | De Paolis. Lei è quello morto. | — | Rapida, pratica, impaziente |
| `c5_02_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ormai è un titolo. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_03_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | La commissaria ha firmato un ordine per lei. Le serve un colpevole per domani, alla festa, con le telecamere. | — | Rapida, pratica, impaziente |
| `c5_02_04_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | E tu come lo sai? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_05_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Registro le sue telefonate da un mese. «La legalità costa»: quarantadue minuti. | — | Rapida, pratica, impaziente |
| `c5_02_06_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mandali in onda. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_07_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Dodici minuti per caricarli. E lei lo sa: sta mandando i vigili che ha assunto lei. | — | Rapida, pratica, impaziente |
| `c5_02_08_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | I vigili. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_09_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Hanno il porto d'armi. | — | Rapida, pratica, impaziente |
| `c5_02_10_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | Sessanta per cento! | — | Rapida, pratica, impaziente |
| `c5_02_11_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Più veloce. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_12_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | È una radio di paese, non la Nasa! | — | Rapida, pratica, impaziente |
| `c5_02_13_ninetta` | Ninetta | Italiano veloce (radio), qualche parola griko | In onda. | — | Rapida, pratica, impaziente |
| `c5_02_14_radio_grecia` | Radio Grecìa (alla radio) | Italiano (speaker) | «…la sala di Maglie non versa niente al Comune. Cioè a me.» | — | Tono da notiziario |
| `c5_02_15_la_commissaria` | La commissaria (al telefono) | Italiano (Roma, registro da prefettura) | De Paolis. Complimenti. Lo sa come finisce? | — | Al telefono. Asciutta, stanca, non si stupisce più di niente |
| `c5_02_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La arrestano. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_02_17_la_commissaria` | La commissaria (al telefono) | Italiano (Roma, registro da prefettura) | Mi promuovono. A Roma promuovono sempre. | — | Al telefono. Asciutta, stanca, non si stupisce più di niente |

#### `c5_03_santu_paulu` — *La notte di San Paolo* (*La notte de Santu Paulu*)

> A mezzanotte cominciano i fuochi della festa, e per mezz'ora in campagna non si sente altro. Scrascia è alla masseria con quattro uomini e Lu Scarpone.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_03_01_don_tot` | Don Totò | Copertino (Arneo) | Li fochi ncìgnanu a menzanotte. | I fuochi cominciano a mezzanotte. | Dignitoso, stanco, amaro |
| `c5_03_02_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Finu a menzanotte e menza nu sente nienti ciuvieddhri. | Fino a mezzanotte e mezza non sente niente nessuno. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_03_mesciu_ninu` | Mesciu Ninu | Gallipoli | Menz'ura. | Mezz'ora. | Poche parole, pause, umorismo asciutto e amaro |
| `c5_03_04_don_tot` | Don Totò | Copertino (Arneo) | Basta. | Basta. | Dignitoso, stanco, amaro |
| `c5_03_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Intra. | Dentro. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_06_lu_scarpone` | Lu Scarpone | Lecce | T'aggiu dittu: la prossima fiata te sparu ièu. | Te l'ho detto: la prossima volta ti sparo io. | Sospettoso, parla poco e guarda molto; vigliacco quando resta solo |
| `c5_03_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Spari male anche tu? | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_08_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio. Ài vistu ce fochi? L'aggiu pacati ièu. | Uccio. Hai visto che fuochi? Li ho pagati io. | Seduto, piano |
| `c5_03_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Con i soldi miei. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_10_ottavio_scrascia` | Ottavio Scrascia | Lecce | Cu li sordi te Turinu. Su' cchiù beddhri, cu li sordi te l'addhri. | Coi soldi di Torino. Sono più belli, coi soldi degli altri. | Cortese, caldo; più è pericoloso più parla piano |
| `c5_03_11_ottavio_scrascia` | Ottavio Scrascia | Lecce | Assèttate. Tie e ièu simu uguali. Te dau la metà. | Siediti. Tu e io siamo uguali. Ti do la metà. | Cortese, caldo; più è pericoloso più parla piano |
| `c5_03_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La metà ce l'ho già. La cava, la sala, il lido. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_13_ottavio_scrascia` | Ottavio Scrascia | Lecce | E l'addhra metà? | E l'altra metà? | Cortese, caldo; più è pericoloso più parla piano |
| `c5_03_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | L'altra metà va a Torino. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_15_uomo_del_ragioniere` | Uomo del Ragioniere | Italiano (Torino) | Antonio. Ci avevi promesso un ladro e un borsone. | — | Educato, senza fretta |
| `c5_03_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il ladro è lui. Il borsone è quello giallo. È vuoto: ci ha pagato i fuochi. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_17_ottavio_scrascia` | Ottavio Scrascia | Lecce | Uccio, fìgghiu… nu te preoccupare, ne mintimu d'accordu… | Uccio, figliolo… non ti preoccupare, ci mettiamo d'accordo… | Cortese, caldo; più è pericoloso più parla piano |
| `c5_03_18_uomo_del_ragioniere` | Uomo del Ragioniere | Italiano (Torino) | Signor Scrascia, venga. Il Ragioniere le spiega la matematica. | — | Educato, senza fretta |
| `c5_03_19_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Antonio. Ottimo lavoro. Resta la questione della terra. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c5_03_20_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | La terra adesso è mia. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_21_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | E quanto costa? | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c5_03_22_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Il doppio. Più il tre per cento a settimana. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_03_23_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | … | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c5_03_24_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Non sono io, Ragioniere. È la matematica. | — | Spiritoso, autoironico; si ferma nei momenti veri |

#### `c5_04_lu_re` — *Il re delle feste* (*Lu re de le feste*)

> Il ventinove di giugno, la mattina di San Paolo. In piazza qualcuno cerca Uccio per il contributo delle luminarie. Stavolta per darglielo.

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `c5_04_01_zio_cosimo` | Zio Cosimo | Galatina | Uccio! Le luminarie de auannu su' le cchiùi beddhre. | Uccio! Le luminarie di quest'anno sono le più belle. | Caldo, minimizza, svia sul cibo |
| `c5_04_02_gino` | Gino | Galatina | Cafè. Gratis. Comu sempre. | Caffè. Gratis. Come sempre. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `c5_04_03_ferramenta` | Ferramenta | Galatina | Uccio… lu cuntributu. Duemila, comu l'addhra fiata? | Uccio… il contributo. Duemila, come l'altra volta? | Si lamenta e paga |
| `c5_04_04_zio_cosimo` | Zio Cosimo | Galatina | Uccio. Quistu te sta dae sordi. | Uccio. Questo ti sta dando soldi. | Caldo, minimizza, svia sul cibo |
| `c5_04_05_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mille. E salutame a mujèrata. | Mille. E salutami tua moglie. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_06_zio_cosimo` | Zio Cosimo | Galatina | E la vetrina mia? | E la mia vetrina? | Caldo, minimizza, svia sul cibo |
| `c5_04_07_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Ventu, ziu. | Vento, zio. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_08_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | A l'ulivetu nc'è gente cu la giacca. | All'uliveto c'è gente con la giacca. | Al telefono. Lenta, ordini brevi, ricordi come risposte |
| `c5_04_09_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Mille euru a ettaru? | Mille euro a ettaro? | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_10_nonna_tetta` | Nonna Tetta (al telefono) | Galatina | Nu ànu dittu nienti. Tènenu le pistole. | Non hanno detto niente. Hanno le pistole. | Al telefono. Lenta, ordini brevi, ricordi come risposte |
| `c5_04_11_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Antonio. Quattro collaboratori in meno. Li aggiungo al conto. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c5_04_12_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Aggiunga. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_13_il_ragioniere` | Il Ragioniere (al telefono) | Italiano (Torino), sempre al telefono | Allora ci rivediamo. | — | Al telefono. Gentilissimo, preciso; conta gli interessi come il meteo |
| `c5_04_14_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Lo sa dove sto. | — | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_15_nonna_tetta` | Nonna Tetta | Galatina | L'ài stutati? | Li hai spenti? | Lenta, ordini brevi, ricordi come risposte |
| `c5_04_16_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | Stutati. | Spenti. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_17_nonna_tetta` | Nonna Tetta | Galatina | Ài mangiatu? | Hai mangiato? | Lenta, ordini brevi, ricordi come risposte |
| `c5_04_18_uccio` | Uccio | Metà italiano di Torino, metà galatinese: dialetto con famiglia, amici e gente del posto, italiano con forestieri e Ninetta | No, nonna. | No, nonna. | Spiritoso, autoironico; si ferma nei momenti veri |
| `c5_04_19_nonna_tetta` | Nonna Tetta | Galatina | Allora nu ài spicciatu. | Allora non hai finito. | Lenta, ordini brevi, ricordi come risposte |

---

## PARTE 2 — Missioni secondarie (39 missioni)

#### `s_casarano_scarpe` — *Due scarpe sinistre* (*Doi scarpe mancine*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_casarano_scarpe_01_gino` | Gino | Galatina | Mesciu Tore, ste scarpe suntu doi mancine. | Mesciu Tore, queste scarpe sono due sinistre. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_02_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | E certu. Ieu fazzu sulu mancine. | E certo. Io faccio solo sinistre. | — |
| `s_casarano_scarpe_03_gino` | Gino | Galatina | E la dritta? | E la destra? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_04_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | La face quiddhru de susu. | La fa quello di sopra. | — |
| `s_casarano_scarpe_05_gino` | Gino | Galatina | Carminu, lu frate vosciu. | Carmine, vostro fratello. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_06_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Ieu frati nu ne tegnu. Tegnu unu ca stae de susu. | Io fratelli non ne ho. Ho uno che sta di sopra. | — |
| `s_casarano_scarpe_07_capubanda` | Capubanda | Casarano (meridionale) | Mesciu Tore, a le sei la banda esse! Quaranta cristiani, cu le sole rutte! | Mesciu Tore, alle sei la banda esce! Quaranta persone, con le suole rotte! | — |
| `s_casarano_scarpe_08_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Le mancine suntu pronte de luni. Cu scinne iddhru, cu le dritte. | Le sinistre sono pronte da lunedì. Che scenda lui, con le destre. | — |
| `s_casarano_scarpe_09_capubanda` | Capubanda | Casarano (meridionale) | E iddhru ole cu nchiani tie. | E lui vuole che salga tu. | — |
| `s_casarano_scarpe_10_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Gino, va' dinne ca le dritte soi fannu rumore comu li cavaddhri. | Gino, vai a dirgli che le sue destre fanno rumore come i cavalli. | — |
| `s_casarano_scarpe_11_gino` | Gino | Galatina | Mesciu Tore, stae a vinti metri. Ne sta guarda. | Mesciu Tore, sta a venti metri. Ci sta guardando. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_12_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Ieu suntu curtu de vista. Nchiana. | Io sono corto di vista. Sali. | — |
| `s_casarano_scarpe_13_gino` | Gino | Galatina | Mesciu Carminu… lu frate vosciu dice… | Mesciu Carmine… vostro fratello dice… | Ansima, dopo le scale |
| `s_casarano_scarpe_14_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Aggiu ntisu. Ci le mei suntu cavaddhri, iddhru ete lu ciucciu. | Ho sentito. Se le mie sono cavalli, lui è l'asino. | — |
| `s_casarano_scarpe_15_gino` | Gino | Galatina | E puru iddhru ve sente. | E anche lui vi sente. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_16_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Ieu cu iddhru nu cuntu de unnici anni. | Io con lui non parlo da undici anni. | — |
| `s_casarano_scarpe_17_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Dudici! | Dodici! | Urla da sotto la scalinata |
| `s_casarano_scarpe_18_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Unnici e menzu. Dinne cu se mpara li cunti. | Undici e mezzo. Digli che impari a fare i conti. | — |
| `s_casarano_scarpe_19_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | E ca la coddhra soa, quannu chiove, se squaja. | E che la sua colla, quando piove, si scioglie. | — |
| `s_casarano_scarpe_20_gino` | Gino | Galatina | Le dritte, mesciu. La banda spetta. | Le destre, mesciu. La banda aspetta. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_21_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Prima le mancine soi. | Prima le sue sinistre. | — |
| `s_casarano_scarpe_22_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Prima le dritte soi! | Prima le sue destre! | Urla da sotto |
| `s_casarano_scarpe_23_gino` | Gino | Galatina | Dice ca… ve saluta. | Dice che… vi saluta. | Ci prova |
| `s_casarano_scarpe_24_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | À dittu ciucciu. Aggiu ntisu. | Ha detto asino. Ho sentito. | — |
| `s_casarano_scarpe_25_gino` | Gino | Galatina | E allora iu ce nchianu a fare? | E allora io che salgo a fare? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_26_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Pe' educazione. | Per educazione. | — |
| `s_casarano_scarpe_27_capubanda` | Capubanda | Casarano (meridionale) | Suntu le cinque e menza! | Sono le cinque e mezza! | — |
| `s_casarano_scarpe_28_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Dinne ca la coddhra me l'à mparata lu tata. A mie, no a iddhru. | Digli che la colla me l'ha insegnata papà. A me, non a lui. | — |
| `s_casarano_scarpe_29_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | E a mie li chiovi! | E a me i chiodi! | Urla da sopra la scalinata |
| `s_casarano_scarpe_30_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Ce à dittu? | Che ha detto? | A Gino, serio |
| `s_casarano_scarpe_31_gino` | Gino | Galatina | L'aviti ntisu! | L'avete sentito! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_32_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Nchiana e dumanda. | Sali e chiedi. | — |
| `s_casarano_scarpe_33_gino` | Gino | Galatina | Iu de quai nu me movu cchiùi. | Io da qui non mi muovo più. | Fermo a metà scala, senza fiato |
| `s_casarano_scarpe_34_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | E la mmasciata? | E il messaggio? | — |
| `s_casarano_scarpe_35_gino` | Gino | Galatina | Tenìa ragione mamma. Casarani, machi e zocculari! | Aveva ragione mamma. Casaranesi, matti e zoccolai! | «Machi e zocculari» è il soprannome vero dei casaranesi (Rohlfs) |
| `s_casarano_scarpe_36_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Zocculari a ci? | Zoccolai a chi? | — |
| `s_casarano_scarpe_37_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Nui facimu scarpe! | Noi facciamo scarpe! | Ha detto «noi» e non se n'è accorto |
| `s_casarano_scarpe_38_gino` | Gino | Galatina | E dàtile! Ci noni la banda se le ccatta de plastica, cu lu velcru. | E datele! Se no la banda se le compra di plastica, col velcro. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_39_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | De plastica? | Di plastica? | — |
| `s_casarano_scarpe_40_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Cu lu velcru? | Col velcro? | — |
| `s_casarano_scarpe_41_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Damianu! Carica le mancine! | Damiano! Carica le sinistre! | — |
| `s_casarano_scarpe_42_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Damianu! Carica prima le dritte! | Damiano! Carica prima le destre! | — |
| `s_casarano_scarpe_43_damianu` | Damianu | Casarano (meridionale) | Una perunu! | Una per uno! | Dalla strada, già con le scarpe in mano |
| `s_casarano_scarpe_44_damianu` | Damianu | Casarano (meridionale) | Via Roma ete chiusa pe' la festa. Te navigu ieu. | Via Roma è chiusa per la festa. Ti faccio io da navigatore. | — |
| `s_casarano_scarpe_45_gino` | Gino | Galatina | Tie de ci si' fiju? | Tu di chi sei figlio? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_46_damianu` | Damianu | Casarano (meridionale) | De quiddhru de sutta. Ma fatiu cu quiddhru de susu. | Di quello di sotto. Ma lavoro con quello di sopra. | — |
| `s_casarano_scarpe_47_gino` | Gino | Galatina | E a Natale? | E a Natale? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_48_damianu` | Damianu | Casarano (meridionale) | Pranzu susu, cena sutta. | Pranzo sopra, cena sotto. | — |
| `s_casarano_scarpe_49_gino` | Gino | Galatina | E navigare, ci te l'à mparatu? | E a navigare, chi te l'ha insegnato? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_50_damianu` | Damianu | Casarano (meridionale) | Fazzu li rally, la dumineca. Nu simu mai rrivati. | Faccio i rally, la domenica. Non siamo mai arrivati. | — |
| `s_casarano_scarpe_51_damianu` | Damianu | Casarano (meridionale) | Centu metri, dritta doi! | Cento metri, destra due! | Voce da navigatore, senza respirare |
| `s_casarano_scarpe_52_gino` | Gino | Galatina | La scarpa o la strata? | La scarpa o la strada? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_53_damianu` | Damianu | Casarano (meridionale) | La strata! E poi dritta tre! | La strada! E poi destra tre! | — |
| `s_casarano_scarpe_54_damianu` | Damianu | Casarano (meridionale) | Mancina doi! Centu metri, mancina una! | Sinistra due! Cento metri, sinistra uno! | — |
| `s_casarano_scarpe_55_gino` | Gino | Galatina | Quante mancine. Pari sìrata. | Quante sinistre. Sembri tuo padre. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_56_damianu` | Damianu | Casarano (meridionale) | Dritta tre, zig zag, e poi drittu! | Destra tre, zig zag, e poi dritto! | — |
| `s_casarano_scarpe_57_gino` | Gino | Galatina | Dritta o drittu? | Destra o dritto? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_58_damianu` | Damianu | Casarano (meridionale) | Drittu! Cu la u! | Dritto! Con la u! | — |
| `s_casarano_scarpe_59_damianu` | Damianu | Casarano (meridionale) | Mancina una, e subbitu mancina doi! Tieni le scarpe! | Sinistra uno, e subito sinistra due! Tieni le scarpe! | — |
| `s_casarano_scarpe_60_gino` | Gino | Galatina | Cu ce manu? Sta guidu! | Con che mano? Sto guidando! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_61_damianu` | Damianu | Casarano (meridionale) | N'è volata una! | Ne è volata una! | — |
| `s_casarano_scarpe_62_gino` | Gino | Galatina | Mancina o dritta? | Sinistra o destra? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_63_damianu` | Damianu | Casarano (meridionale) | E ce ne sacciu? Ieu guardu nanti! Dritta doi! | E che ne so? Io guardo avanti! Destra due! | — |
| `s_casarano_scarpe_64_capubanda` | Capubanda | Casarano (meridionale) | Quaranta mancine e quaranta dritte? | Quaranta sinistre e quaranta destre? | — |
| `s_casarano_scarpe_65_gino` | Gino | Galatina | Cuntàtile vui. Una è volata a Corso Vittorio. | Contatele voi. Una è volata in Corso Vittorio. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_66_capubanda` | Capubanda | Casarano (meridionale) | Quaranta e quaranta. Giuste. | Quaranta e quaranta. Giuste. | — |
| `s_casarano_scarpe_67_gino` | Gino | Galatina | Giuste? | Giuste? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_68_capubanda` | Capubanda | Casarano (meridionale) | Banda! Mintìtive le scarpe! | Banda! Mettetevi le scarpe! | — |
| `s_casarano_scarpe_69_capubanda` | Capubanda | Casarano (meridionale) | E lassati li strumenti. Prima lu passu, ca v'aggiu ntisi. | E lasciate gli strumenti. Prima il passo, che vi ho sentiti. | — |
| `s_casarano_scarpe_70_capubanda` | Capubanda | Casarano (meridionale) | Banda! Unu, doi! | Banda! Uno, due! | — |
| `s_casarano_scarpe_71_capubanda` | Capubanda | Casarano (meridionale) | La sintiti? La dritta sona. La mancina no. | La sentite? La destra suona. La sinistra no. | Ascolta il passo: un colpo sì e uno no |
| `s_casarano_scarpe_72_gino` | Gino | Galatina | Ete nu difettu? | È un difetto? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_73_capubanda` | Capubanda | Casarano (meridionale) | Ete lu tiempu! De vint'anni ca nu sciamu a tiempu! | È il tempo! Da vent'anni non andavamo a tempo! | — |
| `s_casarano_scarpe_74_gino` | Gino | Galatina | Mesciu Carminu, e la dritta mia? | Mesciu Carmine, e la mia destra? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_75_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | N'aggiu fatte quarantuna. Una era la toa. | Ne ho fatte quarantuno. Una era la tua. | — |
| `s_casarano_scarpe_76_damianu` | Damianu | Casarano (meridionale) | Quiddhra ca è volata. | Quella che è volata. | Piano, senza guardare Gino |
| `s_casarano_scarpe_77_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Gino, dinne a quiddhru… | Gino, di' a quello… | — |
| `s_casarano_scarpe_78_gino` | Gino | Galatina | Noni. Stati a nu metru. | No. State a un metro. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_casarano_scarpe_79_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | …La toa sona. | …La tua suona. | Al fratello, senza guardarlo |
| `s_casarano_scarpe_80_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | La toa nu se sente. | La tua non si sente. | Lo stesso: è un complimento |
| `s_casarano_scarpe_81_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Lu tata mintìa prima la coddhra, e poi li chiovi. | Papà metteva prima la colla, e poi i chiodi. | — |
| `s_casarano_scarpe_82_mesciu_carminu` | Mesciu Carminu | Casarano (meridionale) | Spettava na notte, cu ssicca. | Aspettava una notte, che si asciugasse. | — |
| `s_casarano_scarpe_83_mesciu_tore` | Mesciu Tore | Casarano (meridionale) | Na notte. A mie nu me l'ìa dittu. | Una notte. A me non l'aveva detto. | Piano. La scena finisce qui |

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

#### `s_tuglie_machina` — *Di chi è questa macchina?* (*De ci ete sta machina?*)

| ID file | Personaggio | Zona / Lingua | Battuta | Traduzione (`it`) | Nota recitazione |
|---|---|---|---|---|---|
| `s_tuglie_machina_01_compare_rafele` | Compare Rafele | Tuglie | Gino! De ci ete sta machina? | Gino! Di chi è questa macchina? | — |
| `s_tuglie_machina_02_gino` | Gino | Galatina | E ce sacciu? Iu suntu quiddhru de li cafè. | E che ne so? Io sono quello dei caffè. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_03_compare_rafele` | Compare Rafele | Tuglie | Sta chiude la strada a la zita. Ete a lu terzu giru de lu paese. | Blocca la strada alla sposa. È al terzo giro del paese. | — |
| `s_tuglie_machina_04_gino` | Gino | Galatina | E cu scinde quai, e se la face a pete. | E che scenda qui, e se la faccia a piedi. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_05_compare_rafele` | Compare Rafele | Tuglie | Nu mangia de tre misi, pe' trasire intra a lu vestitu. Cinquanta metri a pete e ne cate a nterra. | Non mangia da tre mesi, per entrare nel vestito. Cinquanta metri a piedi e ci cade per terra. | — |
| `s_tuglie_machina_06_gino` | Gino | Galatina | Rafele, aggiu segnati centuvinti cafè. Ci nu se spòsanu, a mie ci me paca? | Raffaele, ho segnato centoventi caffè. Se non si sposano, a me chi mi paga? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_07_compare_rafele` | Compare Rafele | Tuglie | E allora trova lu patrunu! A menzadia don Pantaleu tene nu battesimu. | E allora trova il padrone! A mezzogiorno don Pantaleo ha un battesimo. | — |
| `s_tuglie_machina_08_compare_rafele` | Compare Rafele | Tuglie | Dumanda a Mesciu Chiccu, a lu monumentu. Stae ddhrai de lu settantaquattru. | Chiedi a Mesciu Chiccu, al monumento. Sta lì dal settantaquattro. | — |
| `s_tuglie_machina_09_gino` | Gino | Galatina | Mesciu Chiccu, la machina nanti la chiesa la canusciti? | Mesciu Chiccu, la macchina davanti alla chiesa la conoscete? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_10_mesciu_chiccu` | Mesciu Chiccu | Tuglie | Comu no. Revisione a marzu, gomme noe de nanti, e la frizione stacca auta. | Come no. Revisione a marzo, gomme nuove davanti, e la frizione stacca alta. | Orgoglioso, come parlasse di un nipote |
| `s_tuglie_machina_11_gino` | Gino | Galatina | E de ci ete? | E di chi è? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_12_mesciu_chiccu` | Mesciu Chiccu | Tuglie | Ah, quiddhru nu lu sacciu. Iu guardu le machine. | Ah, quello non lo so. Io guardo le macchine. | — |
| `s_tuglie_machina_13_mesciu_chiccu` | Mesciu Chiccu | Tuglie | Li cristiani li guarda la Ndata, de susu a le scale. | Le persone le guarda la Ndata, da sopra le scale. | — |
| `s_tuglie_machina_14_mesciu_chiccu` | Mesciu Chiccu | Tuglie | Fusci, ca mo' trase: tene lu sucu susu lu focu. | Corri, che adesso rientra: ha il sugo sul fuoco. | — |
| `s_tuglie_machina_15_gino` | Gino | Galatina | Cummare Ndata… de ci ete… la machina? | Comare Ndata… di chi è… la macchina? | Ansima, dopo le scale |
| `s_tuglie_machina_16_cummare_ndata` | Cummare Ndata | Tuglie | Iu li fatti de l'addhri nu li sacciu. | Io i fatti degli altri non li so. | — |
| `s_tuglie_machina_17_gino` | Gino | Galatina | E nu ài vistu nienti. | E non hai visto niente. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_18_cummare_ndata` | Cummare Ndata | Tuglie | Nienti. È rrivata a le nove e dece, cu tre manovre, e s'à ggiustati li capiddhri a lu specchiettu. | Niente. È arrivata alle nove e dieci, con tre manovre, e si è aggiustata i capelli allo specchietto. | — |
| `s_tuglie_machina_19_gino` | Gino | Galatina | Ci? | Chi? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_20_cummare_ndata` | Cummare Ndata | Tuglie | Nu lu sacciu. Ete la mamma de lu zitu, ma de mie nu l'ài saputu. | Non lo so. È la madre dello sposo, ma da me non l'hai saputo. | Piano, guardandosi attorno |
| `s_tuglie_machina_21_gino` | Gino | Galatina | La mamma de lu zitu à lassata fore la zita? | La madre dello sposo ha lasciato fuori la sposa? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_22_cummare_ndata` | Cummare Ndata | Tuglie | E ce ne sacciu iu? Stae a retu a la chiesa, cu le chiavi a manu. | E che ne so io? Sta dietro la chiesa, con le chiavi in mano. | — |
| `s_tuglie_machina_23_gino` | Gino | Galatina | Ndata, sape de brusciatu. | Ndata, c'è odore di bruciato. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_24_cummare_ndata` | Cummare Ndata | Tuglie | Lu sucu! | Il sugo! | — |
| `s_tuglie_machina_25_gino` | Gino | Galatina | Donna Cesira, spustàti la machina. | Donna Cesira, spostate la macchina. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_26_donna_cesira` | Donna Cesira | Tuglie | Quale machina? | Quale macchina? | — |
| `s_tuglie_machina_27_gino` | Gino | Galatina | Quiddhra de le chiavi ca taniti a manu. | Quella delle chiavi che avete in mano. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_28_donna_cesira` | Donna Cesira | Tuglie | La zita ete de Paràbbita. | La sposa è di Parabita. | — |
| `s_tuglie_machina_29_gino` | Gino | Galatina | Suntu tre chilometri! | Sono tre chilometri! | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_30_donna_cesira` | Donna Cesira | Tuglie | E ole cu mangiamu tisi! A lu matrimoniu de fìjuma, tisi, comu li ciucci! | E vuole che mangiamo in piedi! Al matrimonio di mio figlio, in piedi, come gli asini! | — |
| `s_tuglie_machina_31_donna_cesira` | Donna Cesira | Tuglie | Sòcrama tene novantaquattr'anni. Addù se ssetta, susu la torta? | Mia suocera ha novantaquattro anni. Dove si siede, sopra la torta? | — |
| `s_tuglie_machina_32_gino` | Gino | Galatina | E ci portu iu cinquanta segge de lu bar? | E se porto io cinquanta sedie del bar? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_33_donna_cesira` | Donna Cesira | Tuglie | Cu la spaddhrera? | Con lo schienale? | Tratta, come al mercato |
| `s_tuglie_machina_34_gino` | Gino | Galatina | Cu la spaddhrera. Doi suntu zoppe. | Con lo schienale. Due sono zoppe. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_35_donna_cesira` | Donna Cesira | Tuglie | Quiddhre, a li parienti de Paràbbita. | Quelle, ai parenti di Parabita. | — |
| `s_tuglie_machina_36_donna_cesira` | Donna Cesira | Tuglie | Te'. La frizione stacca auta. | Tieni. La frizione stacca alta. | Gli mette le chiavi in mano |
| `s_tuglie_machina_37_gino` | Gino | Galatina | Tegnu le chiavi. Chiama la zita. | Ho le chiavi. Chiama la sposa. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_38_compare_rafele` | Compare Rafele | Tuglie | Sta a la stazione. A lu settimu giru ete spicciata la benzina. | È alla stazione. Al settimo giro è finita la benzina. | — |
| `s_tuglie_machina_39_gino` | Gino | Galatina | E manda a quarchedunu. | E manda qualcuno. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_40_compare_rafele` | Compare Rafele | Tuglie | E cu cce? Stamu tutti chiusi a retu a sta machina. | E con che cosa? Siamo tutti chiusi dietro a questa macchina. | — |
| `s_tuglie_machina_41_gino` | Gino | Galatina | Iu era vinutu pe' li cafè. | Io ero venuto per i caffè. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_42_compare_rafele` | Compare Rafele | Tuglie | Don Pantaleu spetta finu a le undici e menza. Fusci! | Don Pantaleo aspetta fino alle undici e mezza. Corri! | — |
| `s_tuglie_machina_43_mamma_nzina` | Mamma Nzina (al telefono) | Galatina | Gino! Cinquanta segge? | Gino! Cinquanta sedie? | Al telefono. La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_tuglie_machina_44_gino` | Gino | Galatina | E a tie ci te l'à dittu? | E a te chi te l'ha detto? | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_45_mamma_nzina` | Mamma Nzina (al telefono) | Galatina | La cummare Ndata. Dice ca iddhra nu sape nienti. | La comare Ndata. Dice che lei non sa niente. | Al telefono. La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_tuglie_machina_46_gino` | Gino | Galatina | Mamma, crai te le portu tutte. | Mamma, domani te le riporto tutte. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_47_mamma_nzina` | Mamma Nzina (al telefono) | Galatina | E osci li cristiani addù li mintu? Ssettati susu lu bancu? | E oggi la gente dove la metto? Seduta sul bancone? | Al telefono. La madre di Gino: tiene il bar e i conti. Secca, non alza la voce, sa tutto |
| `s_tuglie_machina_48_gino` | Gino | Galatina | Sta guidu, mamma. | Sto guidando, mamma. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_49_mamma_nzina` | Mamma Nzina (al telefono) | Galatina | Cinquanta, Gino. Le cuntu. | Cinquanta, Gino. Le conto. | Al telefono. Calma: è peggio |
| `s_tuglie_machina_50_marilena` | Marilena | Parabita | Zìuma è sciutu pe' benzina cu na buttija de l'acqua. Tie ci sinti? | Mio zio è andato a prendere la benzina con una bottiglia dell'acqua. Tu chi sei? | — |
| `s_tuglie_machina_51_gino` | Gino | Galatina | Gino, quiddhru de li cafè. Nchiana, ca don Pantaleu spetta. | Gino, quello dei caffè. Sali, che don Pantaleo aspetta. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_52_marilena` | Marilena | Parabita | Quista ete la machina de sòcrama. | Questa è la macchina di mia suocera. | — |
| `s_tuglie_machina_53_gino` | Gino | Galatina | Ci uèi cu vai a pete, suntu settecentu metri. | Se vuoi andare a piedi, sono settecento metri. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_54_marilena` | Marilena | Parabita | Nu mangiu de tre misi. Tieni quarche cosa? | Non mangio da tre mesi. Hai qualcosa? | — |
| `s_tuglie_machina_55_gino` | Gino | Galatina | Nu pasticciottu. Ete de stamatina. | Un pasticciotto. È di stamattina. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_56_marilena` | Marilena | Parabita | Damme quai. | Dammi qua. | — |
| `s_tuglie_machina_57_marilena` | Marilena | Parabita | L'à misa nanti la chiesa apposta? | L'ha messa davanti alla chiesa apposta? | A bocca piena |
| `s_tuglie_machina_58_gino` | Gino | Galatina | Pe' lu buffè. Dice ca tisi mangianu li ciucci. | Per il buffet. Dice che in piedi mangiano gli asini. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_59_marilena` | Marilena | Parabita | Lu buffè l'à ulutu fìjusa! | Il buffet l'ha voluto suo figlio! | — |
| `s_tuglie_machina_60_gino` | Gino | Galatina | Iddhra sape ca l'ài ulutu tie. | Lei sa che l'hai voluto tu. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_61_marilena` | Marilena | Parabita | E ci ne l'à dittu? | E chi gliel'ha detto? | — |
| `s_tuglie_machina_62_gino` | Gino | Galatina | …Fìjusa. | …Suo figlio. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_63_marilena` | Marilena | Parabita | E iu osci me lu sposu. | E io oggi me lo sposo. | Piano, masticando |
| `s_tuglie_machina_64_gino` | Gino | Galatina | A iddhru lu cafè ne lu portu friddu. | A lui il caffè glielo porto freddo. | Forte, allegro, una frase vera di passaggio. Nelle secondarie è il giocatore: dialetto con tutti, battute dal banco del bar |
| `s_tuglie_machina_65_marilena` | Marilena | Parabita | Tieni nu fazzulettu? Lu sedile ete tuttu muddhricule. | Hai un fazzoletto? Il sedile è tutto briciole. | — |
| `s_tuglie_machina_66_donna_cesira` | Donna Cesira | Tuglie | Ci à mangiatu intra la machina mia? | Chi ha mangiato nella mia macchina? | — |
| `s_tuglie_machina_67_marilena` | Marilena | Parabita | Iu. Stìa a disciunu de tre misi. | Io. Ero a digiuno da tre mesi. | — |
| `s_tuglie_machina_68_marilena` | Marilena | Parabita | E lu buffè l'à ulutu Giuanni. | E il buffet l'ha voluto Giovanni. | — |
| `s_tuglie_machina_69_donna_cesira` | Donna Cesira | Tuglie | Giuanni. | Giovanni. | Si gira piano verso il figlio |
| `s_tuglie_machina_70_giuanni` | Giuanni | Tuglie | Mamma, trasimu, ca ete tardu. | Mamma, entriamo, che è tardi. | — |
| `s_tuglie_machina_71_donna_cesira` | Donna Cesira | Tuglie | Te'. La frizione stacca auta. | Tieni. La frizione stacca alta. | A Marilena: le dà le chiavi, senza guardarla |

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
- **Capitoli 2–5:** *Cuntali* · *Spiegali* · *nu la tuccare* · *Ieu tegnu nu core* · *Ce faci cu quiddhre carte?* ·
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

---

## PARTE 8 — Attività e telefono

> Generata da `Tools/genera_copione.py` dai file delle attività in `Assets/Salento/Resources/Salento/`: per cambiare una battuta si cambia il JSON e si rigenera.
> Le parole fra graffe (`{a}`, `{prezzo}`...) le riempie il gioco. Dove `it` è «—» la battuta è già in italiano. Gli ID sono provvisori: seguono l'ordine del file.

### Il telefono: chi risponde (`telefono.json`, 59 battute)

| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |
|---|---|---|---|---|
| `att_telefono_001` | Nonna Tetta (al telefono) | Ài mangiatu? | Hai mangiato? | Nonna Tetta · normale |
| `att_telefono_002` | Uccio | Sine, nonna. | Sì, nonna. | Nonna Tetta · normale |
| `att_telefono_003` | Nonna Tetta (al telefono) | Te cerca {chi}. Mena. | Ti cerca {chi}. Sbrigati. | Nonna Tetta · normale |
| `att_telefono_004` | Nonna Tetta (al telefono) | Addù stai? | Dove sei? | Nonna Tetta · normale |
| `att_telefono_005` | Uccio | Fore, nonna. | Fuori, nonna. | Nonna Tetta · normale |
| `att_telefono_006` | Nonna Tetta (al telefono) | Te cerca {chi}. E mangia. | Ti cerca {chi}. E mangia. | Nonna Tetta · normale |
| `att_telefono_007` | Nonna Tetta (al telefono) | Ài mangiatu? | Hai mangiato? | Nonna Tetta · casa |
| `att_telefono_008` | Uccio | Noni, nonna. | No, nonna. | Nonna Tetta · casa |
| `att_telefono_009` | Nonna Tetta (al telefono) | Allora te spettu a casa. | Allora ti aspetto a casa. | Nonna Tetta · casa |
| `att_telefono_010` | Nonna Tetta (al telefono) | Osci nu te cerca ciuvieddhri. Mangia. | Oggi non ti cerca nessuno. Mangia. | Nonna Tetta · niente |
| `att_telefono_011` | Nonna Tetta (al telefono) | Ài spicciatu? | Hai finito? | Nonna Tetta · missione |
| `att_telefono_012` | Uccio | Noni, nonna. | No, nonna. | Nonna Tetta · missione |
| `att_telefono_013` | Nonna Tetta (al telefono) | Allora mena. | Allora sbrigati. | Nonna Tetta · missione |
| `att_telefono_014` | Nonna Tetta (al telefono) | A li carabinieri aggiu dittu ca sta mangi. | Ai carabinieri ho detto che stai mangiando. | Nonna Tetta · stelle |
| `att_telefono_015` | Nonna Tetta (al telefono) | Uccio, stau quai. | Uccio, sono qui. | Nonna Tetta · qui |
| `att_telefono_016` | Gino (al telefono) | Uccioooo! Ntorna a pede? | Uccioooo! Di nuovo a piedi? | Gino · normale |
| `att_telefono_017` | Uccio | Me serve na machina. | Mi serve una macchina. | Gino · normale |
| `att_telefono_018` | Gino (al telefono) | Te portu la Pandora. Cinquanta euru. Fidate de mie. | Ti porto la Pandora. Cinquanta euro. Fidati di me. | Gino · normale |
| `att_telefono_019` | Gino (al telefono) | Pronto? Uccioooo! | Pronto? Uccioooo! | Gino · normale |
| `att_telefono_020` | Uccio | La Pandora, Gino. | La Pandora, Gino. | Gino · normale |
| `att_telefono_021` | Gino (al telefono) | Cinquanta euru. E la quarta nu la tuccare. | Cinquanta euro. E la quarta non toccarla. | Gino · normale |
| `att_telefono_022` | Gino (al telefono) | Uccioooo! Ntorna a pede? | Uccioooo! Di nuovo a piedi? | Gino · gratis |
| `att_telefono_023` | Uccio | Me serve na machina. | Mi serve una macchina. | Gino · gratis |
| `att_telefono_024` | Gino (al telefono) | Te portu la Pandora. Gratis. Comu sempre. | Ti porto la Pandora. Gratis. Come sempre. | Gino · gratis |
| `att_telefono_025` | Gino (al telefono) | La Pandora? Cinquanta euru. | La Pandora? Cinquanta euro. | Gino · senza_soldi |
| `att_telefono_026` | Uccio | Nu li tegnu. | Non li ho. | Gino · senza_soldi |
| `att_telefono_027` | Gino (al telefono) | Tandu a pede, Uccio. | Allora a piedi, Uccio. | Gino · senza_soldi |
| `att_telefono_028` | Gino (al telefono) | Tieni li carabinieri a retu! Iu nu te canuscu! | Hai i carabinieri dietro! Io non ti conosco! | Gino · stelle |
| `att_telefono_029` | Gino (al telefono) | Uccio, sta guidi. A ce te serve? | Uccio, stai guidando. A che ti serve? | Gino · auto |
| `att_telefono_030` | Gino (al telefono) | Uccio! Stau quai! | Uccio! Sono qui! | Gino · qui |
| `att_telefono_031` | Taxi di Lecce (al telefono) | Taxi di Lecce, dica. | — | Taxi di Lecce · normale |
| `att_telefono_032` | Uccio | Devo andare a {dove}. | — | Taxi di Lecce · normale |
| `att_telefono_033` | Taxi di Lecce (al telefono) | Cinque minuti e siamo lì. | — | Taxi di Lecce · normale |
| `att_telefono_034` | Taxi di Lecce (al telefono) | Taxi di Lecce, buongiorno. | — | Taxi di Lecce · normale |
| `att_telefono_035` | Uccio | Un taxi per {dove}. | — | Taxi di Lecce · normale |
| `att_telefono_036` | Taxi di Lecce (al telefono) | Contanti. E l'aria condizionata è rotta. | — | Taxi di Lecce · normale |
| `att_telefono_037` | Taxi di Lecce (al telefono) | Taxi di Lecce, dica. | — | Taxi di Lecce · senza_soldi |
| `att_telefono_038` | Uccio | Devo andare a {dove}. | — | Taxi di Lecce · senza_soldi |
| `att_telefono_039` | Taxi di Lecce (al telefono) | Si paga prima di salire. | — | Taxi di Lecce · senza_soldi |
| `att_telefono_040` | Taxi di Lecce (al telefono) | Adesso non abbiamo macchine libere. | — | Taxi di Lecce · missione |
| `att_telefono_041` | Taxi di Lecce (al telefono) | Con i lampeggianti dietro non carichiamo nessuno. | — | Taxi di Lecce · stelle |
| `att_telefono_042` | Taxi di Lecce (al telefono) | Lei sta già guidando, si sente il motore. Quando si ferma, richiami. | — | Taxi di Lecce · auto |
| `att_telefono_043` | Taxi di Lecce (al telefono) | Taxi di Lecce, dica. | — | Taxi di Lecce · abusivo |
| `att_telefono_044` | Uccio | Devo andare a {dove}. | — | Taxi di Lecce · abusivo |
| `att_telefono_045` | Taxi di Lecce (al telefono) | E la macchina sua? Ah no, quella è per lavoro. | — | Taxi di Lecce · abusivo |
| `att_telefono_046` | Don Mimmo (al telefono) | Ce l'ài fattu, a sta machina? | Che le hai fatto, a questa macchina? | Don Mimmo · normale |
| `att_telefono_047` | Uccio | Nienti, Don Mimmo. | Niente, Don Mimmo. | Don Mimmo · normale |
| `att_telefono_048` | Don Mimmo (al telefono) | Spetta ddhrai. Ottanta euru, e mancu nu graffiu. | Aspetta lì. Ottanta euro, e neanche un graffio. | Don Mimmo · normale |
| `att_telefono_049` | Don Mimmo (al telefono) | Ottanta euru, {io}. Quandu li tieni, me chiami. | Ottanta euro, {io}. Quando li hai, mi chiami. | Don Mimmo · senza_soldi |
| `att_telefono_050` | Don Mimmo (al telefono) | Sta machina nu tene nienti. Tie tieni bisognu de n'esorcista. | Questa macchina non ha niente. Tu hai bisogno di un esorcista. | Don Mimmo · sana |
| `att_telefono_051` | Don Mimmo (al telefono) | E la machina addù stae? | E la macchina dov'è? | Don Mimmo · niente_auto |
| `att_telefono_052` | Don Mimmo (al telefono) | Prima spiccia. Poi me la porti. | Prima finisci. Poi me la porti. | Don Mimmo · missione |
| `att_telefono_053` | Don Mimmo (al telefono) | Tieni li carabinieri a retu. Chiama dopu. | Hai i carabinieri dietro. Chiama dopo. | Don Mimmo · stelle |
| `att_telefono_054` | Don Mimmo (al telefono) | {io}, stau quai. | {io}, sono qui. | Don Mimmo · qui |
| `att_telefono_055` | Don Mimmo | Tie nu m'ài purtatu nienti. E iu nu t'aggiu vistu. | Tu non mi hai portato niente. E io non ti ho visto. | Don Mimmo · consegna |
| `att_telefono_056` | Don Mimmo | Beddhra. Crai matina nu la canusce mancu lu patrunu. | Bella. Domani mattina non la riconosce neanche il padrone. | Don Mimmo · consegna |
| `att_telefono_057` | Don Mimmo | Me l'ài purtata a piezzi. A piezzi te pacu. | Me l'hai portata a pezzi. A pezzi ti pago. | Don Mimmo · rovinata |
| `att_telefono_058` | Don Mimmo | Nu suntu rriate tutte. E lu pensieru nu rria mancu iddhru. | Non sono arrivate tutte. E il pensiero non arriva neanche lui. | Don Mimmo · lista_mancante |
| `att_telefono_059` | Don Mimmo | Tutte e tre. Quistu ete lu pensieru meu. Mo' scrivu l'addhre. | Tutte e tre. Questo è un pensiero da parte mia. Adesso scrivo le altre. | Don Mimmo · lista_finita |

### Tassista abusivo (Lecce) (`tassista.json`, 85 battute)

| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |
|---|---|---|---|---|
| `att_tassista_001` | Il turista | Mi porti {a}. Che paese è, questo? | — | il turista · sale |
| `att_tassista_002` | Uccio | Lecce. | — | il turista · sale |
| `att_tassista_003` | Il turista | Ah. Bella Lecce. | — | il turista · sale |
| `att_tassista_004` | Il turista | Gira la strada o gira lei? | — | il turista · meta |
| `att_tassista_005` | Il turista | Avanti, è aperto. | — | il turista · botta |
| `att_tassista_006` | Il turista | Accosti. Il rosato torna su. | — | il turista · basta |
| `att_tassista_007` | Il turista | Quanto vuole per la macchina? | — | il turista · bene |
| `att_tassista_008` | Il turista | Di qui ci siamo già passati. Due volte. | — | il turista · male |
| `att_tassista_009` | La testimone | Siamo un addio al nubilato. {A}, per favore. | — | la testimone · sale |
| `att_tassista_010` | Uccio | E la sposa? | — | la testimone · sale |
| `att_tassista_011` | La testimone | L'avevamo fino alle nove. | — | la testimone · sale |
| `att_tassista_012` | La testimone | Non girare così, ho mangiato dodici ricci. | — | la testimone · meta |
| `att_tassista_013` | La testimone | Era la sposa? | — | la testimone · botta |
| `att_tassista_014` | La testimone | I ricci. Fermati. | — | la testimone · basta |
| `att_tassista_015` | La testimone | Se la vedi, ha un velo con le lucine. | — | la testimone · bene |
| `att_tassista_016` | La testimone | Adesso cercano pure me. | — | la testimone · male |
| `att_tassista_017` | L'inglese | Hello. My house, please. | — | l'inglese · sale |
| `att_tassista_018` | Uccio | Which house? | — | l'inglese · sale |
| `att_tassista_019` | L'inglese | White. With a cat. It is on the key. | — | l'inglese · sale |
| `att_tassista_020` | Uccio | Sulla chiave c'è scritto {dove}. | — | l'inglese · sale |
| `att_tassista_021` | L'inglese | Slowly. The wine is moving. | — | l'inglese · meta |
| `att_tassista_022` | L'inglese | Have we arrived? | — | l'inglese · botta |
| `att_tassista_023` | L'inglese | Stop. Stop. The octopus. | — | l'inglese · basta |
| `att_tassista_024` | L'inglese | That is the cat! | — | l'inglese · bene |
| `att_tassista_025` | L'inglese | This is not my cat. | — | l'inglese · male |
| `att_tassista_026` | La sposa | {A}, fusci. L'organista sta sona te n'ura. | {A}, corri. L'organista suona da un'ora. | la sposa · sale |
| `att_tassista_027` | Uccio | De n'ura? E tie? | Da un'ora? E tu? | la sposa · sale |
| `att_tassista_028` | La sposa | Li capiddhri. Doi fiate. | I capelli. Due volte. | la sposa · sale |
| `att_tassista_029` | La sposa | Fusci, ca quiddhru cangia idea. | Corri, che quello cambia idea. | la sposa · meta |
| `att_tassista_030` | La sposa | Lu velu! | Il velo! | la sposa · botta |
| `att_tassista_031` | La sposa | A ppete facìa prima. | A piedi facevo prima. | la sposa · lento |
| `att_tassista_032` | La sposa | Fèrmate. Me la fazzu a ppete. | Fermati. Me la faccio a piedi. | la sposa · basta |
| `att_tassista_033` | La sposa | Trasi puru tie, ca ne manca nu testimone. | Entra pure tu, che ci manca un testimone. | la sposa · bene |
| `att_tassista_034` | La sposa | Nu nc'è cchiù nisciunu. Mancu lu prete. | Non c'è più nessuno. Nemmeno il prete. | la sposa · male |
| `att_tassista_035` | Lo sposo | Aggiu sbagliatu chiesa. {A}, fusci. | Ho sbagliato chiesa. {A}, corri. | lo sposo · sale |
| `att_tassista_036` | Uccio | E quandu te nd'ài ddunatu? | E quando te ne sei accorto? | lo sposo · sale |
| `att_tassista_037` | Lo sposo | Quannu è rriata la sposa. Nu era la mia. | Quando è arrivata la sposa. Non era la mia. | lo sposo · sale |
| `att_tassista_038` | Lo sposo | Lu prete tene pressa puru iddhru. | Il prete ha fretta pure lui. | lo sposo · meta |
| `att_tassista_039` | Lo sposo | Li nieddhri! Addù suntu li nieddhri? | Gli anelli! Dove sono gli anelli? | lo sposo · botta |
| `att_tassista_040` | Lo sposo | Quiddhra me ccite. | Quella mi ammazza. | lo sposo · lento |
| `att_tassista_041` | Lo sposo | Scindu. Ci me ole, me spetta. | Scendo. Se mi vuole, mi aspetta. | lo sposo · basta |
| `att_tassista_042` | Lo sposo | Quista ete. La canuscu te comu grida. | È questa. La riconosco da come grida. | lo sposo · bene |
| `att_tassista_043` | Lo sposo | Ànu chiusu. Crai ni lu dicu. | Hanno chiuso. Domani glielo dico. | lo sposo · male |
| `att_tassista_044` | La sposa in fuga | Alla stazione. Presto. | — | la sposa in fuga · sale |
| `att_tassista_045` | Uccio | La chiesa è di là. | — | la sposa in fuga · sale |
| `att_tassista_046` | La sposa in fuga | Lo so dov'è la chiesa. | — | la sposa in fuga · sale |
| `att_tassista_047` | La sposa in fuga | Se chiama lui, qui non c'è nessuno. | — | la sposa in fuga · meta |
| `att_tassista_048` | La sposa in fuga | Continui, continui. | — | la sposa in fuga · botta |
| `att_tassista_049` | La sposa in fuga | Mia suocera a piedi va più forte. | — | la sposa in fuga · lento |
| `att_tassista_050` | La sposa in fuga | Lasci stare. Torno di là. | — | la sposa in fuga · basta |
| `att_tassista_051` | La sposa in fuga | Tenga il resto. E pure il bouquet. | — | la sposa in fuga · bene |
| `att_tassista_052` | La sposa in fuga | È partito. Mi sa che mi sposo. | — | la sposa in fuga · male |
| `att_tassista_053` | L'emigrante | {A}, nipote. E chianu, ca tegnu li bicchieri. | {A}, nipote. E piano, che ho i bicchieri. | l'emigrante · sale |
| `att_tassista_054` | Uccio | De addù ieni? | Da dove vieni? | l'emigrante · sale |
| `att_tassista_055` | L'emigrante | Te Stoccarda. Quarant'anni aggiu fatti. | Da Stoccarda. Quarant'anni ho fatto. | l'emigrante · sale |
| `att_tassista_056` | L'emigrante | A Stoccarda nu fùscenu cusì. | A Stoccarda non corrono così. | l'emigrante · meta |
| `att_tassista_057` | L'emigrante | Li bicchieri! | I bicchieri! | l'emigrante · botta |
| `att_tassista_058` | L'emigrante | A Stoccarda te lèanu la patente. | A Stoccarda ti tolgono la patente. | l'emigrante · contromano |
| `att_tassista_059` | L'emigrante | Lassame cquài. La strata me la ricordu. | Lasciami qui. La strada me la ricordo. | l'emigrante · basta |
| `att_tassista_060` | L'emigrante | Quista era casa noscia. Moi ete nu B&B. | Questa era casa nostra. Adesso è un B&B. | l'emigrante · bene |
| `att_tassista_061` | L'emigrante | Te Stoccarda a cquài nc'aggiu misu te menu. | Da Stoccarda a qui ci ho messo di meno. | l'emigrante · male |
| `att_tassista_062` | Il ragazzo | {A}, fusci. Màtrima à calata la pasta. | {A}, corri. Mia madre ha calato la pasta. | il ragazzo · sale |
| `att_tassista_063` | Uccio | Quandu? | Quando? | il ragazzo · sale |
| `att_tassista_064` | Il ragazzo | Quannu stìa a Brindisi. | Quando ero a Brindisi. | il ragazzo · sale |
| `att_tassista_065` | Il ragazzo | À chiamatu. La sta scula. | Ha chiamato. La sta scolando. | il ragazzo · meta |
| `att_tassista_066` | Il ragazzo | Nu murimu pe' la pasta. | Non moriamo per la pasta. | il ragazzo · botta |
| `att_tassista_067` | Il ragazzo | Se sta scoce. | Si sta scuocendo. | il ragazzo · lento |
| `att_tassista_068` | Il ragazzo | Fèrmate. Moi ete scotta. | Fermati. Ormai è scotta. | il ragazzo · basta |
| `att_tassista_069` | Il ragazzo | Trasi, ca nd'à fattu nu chilu. | Entra, che ne ha fatto un chilo. | il ragazzo · bene |
| `att_tassista_070` | Il ragazzo | La sienti? Sta grida te casa. | La senti? Sta gridando da casa. | il ragazzo · male |
| `att_tassista_071` | La ragazza | Alla stazione. Piano, che c'è il sugo. | — | la ragazza · sale |
| `att_tassista_072` | Uccio | Quanto? | — | la ragazza · sale |
| `att_tassista_073` | La ragazza | Tre bottiglie. Mia madre dice che a Bologna non c'è. | — | la ragazza · sale |
| `att_tassista_074` | La ragazza | Si muove. Il sugo, si muove. | — | la ragazza · meta |
| `att_tassista_075` | La ragazza | È sugo o sono io? | — | la ragazza · botta |
| `att_tassista_076` | La ragazza | Il treno lo vorrei prendere viva. | — | la ragazza · contromano |
| `att_tassista_077` | La ragazza | Si è aperta la terza. Scendo. | — | la ragazza · basta |
| `att_tassista_078` | La ragazza | Tre su tre. Una la tenga lei. | — | la ragazza · bene |
| `att_tassista_079` | La ragazza | È partito. Mia madre sarà contenta. | — | la ragazza · male |
| `att_tassista_080` | Il tassista | Ci te l'à data la licenza? | Chi te l'ha data la licenza? | prima |
| `att_tassista_081` | Uccio | Ce licenza? | Che licenza? | prima |
| `att_tassista_082` | Il tassista | Centumila euru l'aggiu pacata, ièu. Scindi. | Centomila euro l'ho pagata, io. Scendi. | prima |
| `att_tassista_083` | Il tassista | N'addhra fiata tie? | Un'altra volta tu? | ancora |
| `att_tassista_084` | Uccio | Sta portu l'amici. | Sto portando gli amici. | ancora |
| `att_tassista_085` | Il tassista | Quanti amici tieni. | Quanti amici hai. | ancora |

### Guerra dei parcheggi (Gallipoli) (`parcheggi.json`, 85 battute)

| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |
|---|---|---|---|---|
| `att_parcheggi_001` | Lu Capustazione | Cinque euru, lu bigliettu. | Cinque euro, il biglietto. | Lu Capustazione · chiede |
| `att_parcheggi_002` | Uccio | E lu bigliettu? | E il biglietto? | Lu Capustazione · paga |
| `att_parcheggi_003` | Lu Capustazione | Rria cu quaranta minuti de ritardu. | Arriva con quaranta minuti di ritardo. | Lu Capustazione · paga |
| `att_parcheggi_004` | Lu Capustazione | Ete passatu lu trenu. | È passato il treno. | Lu Capustazione · vento |
| `att_parcheggi_005` | Uccio | Intra lu parcheggiu? | Dentro il parcheggio? | Lu Capustazione · vento |
| `att_parcheggi_006` | Lu Capustazione | Nu merci. | Un merci. | Lu Capustazione · vento |
| `att_parcheggi_007` | Uccio | {prezzo} euru, e te ne vai in pensione. | {prezzo} euro, e te ne vai in pensione. | Lu Capustazione · vendi |
| `att_parcheggi_008` | Lu Capustazione | Finalmente unu ca rria in orariu. | Finalmente uno che arriva in orario. | Lu Capustazione · vendi |
| `att_parcheggi_009` | Lu Capustazione | Cu quisti nu rrivi mancu a Alezio. | Con questi non arrivi nemmeno ad Alezio. | Lu Capustazione · nosordi |
| `att_parcheggi_010` | Uccio | De osci stu parcheggiu ete lu meu. | Da oggi questo parcheggio è mio. | Lu Capustazione · caccia |
| `att_parcheggi_011` | Lu Capustazione | Carusi! Nc'è unu senza bigliettu! | Ragazzi! C'è uno senza biglietto! | Lu Capustazione · caccia |
| `att_parcheggi_012` | Lu Capustazione | Soppressu. Ànu soppressu tuttu. | Soppresso. Hanno soppresso tutto. | Lu Capustazione · perde |
| `att_parcheggi_013` | Lu Capustazione | Lu serviziu è ripresu. Carusi, a le carrozze! | Il servizio è ripreso. Ragazzi, in carrozza! | Lu Capustazione · torna |
| `att_parcheggi_014` | Gigi | Unu à pacatu cu le marange. L'aggiu mangiate. | Uno ha pagato con le arance. Le ho mangiate. | Gigi · ecco |
| `att_parcheggi_015` | Gigi | Me ciàmanu capustazione puru a mie. | Chiamano capostazione anche me. | Gigi · ecco |
| `att_parcheggi_016` | Gigi | Ancora nienti. Lu trenu è vacante. | Ancora niente. Il treno è vuoto. | Gigi · vuoto |
| `att_parcheggi_017` | Gigi | Ntorna quiddhru! Dice ca lu trenu miu ete partutu. | Di nuovo quello! Dice che il mio treno è partito. | Gigi · attacco |
| `att_parcheggi_018` | Uccio | Spetta a lu binariu. Sta rriu. | Aspetta al binario. Sto arrivando. | Gigi · attacco |
| `att_parcheggi_019` | Gigi | Partuti. E senza ritardu. | Partiti. E senza ritardo. | Gigi · salvo |
| `att_parcheggi_020` | Gigi | Nu rriare cchiùi. Soppressu. | Non arrivare più. Soppresso. | Gigi · perso |
| `att_parcheggi_021` | Gigi | Nc'è lu vigile! M'aggiu lleatu la pettorina. | C'è il vigile! Mi sono tolto la pettorina. | Gigi · vigili |
| `att_parcheggi_022` | Uccio | E li sordi? | E i soldi? | Gigi · vigili |
| `att_parcheggi_023` | Gigi | Quiddhri sònanu. | Quelli suonano. | Gigi · vigili |
| `att_parcheggi_024` | Il vigile | Lei che fa qui? | — | Gigi · controllo |
| `att_parcheggi_025` | Gigi | Spettu lu trenu. | Aspetto il treno. | Gigi · controllo |
| `att_parcheggi_026` | Il vigile | È appena passato. | — | Gigi · controllo |
| `att_parcheggi_027` | Gigi | Spettu quiddhru de crai. | Aspetto quello di domani. | Gigi · controllo |
| `att_parcheggi_028` | Lu Manager | Cinque euru. Nu ete parcheggiu, ete n'esperienza. | Cinque euro. Non è un parcheggio, è un'esperienza. | Lu Manager · chiede |
| `att_parcheggi_029` | Uccio | E ce nc'è intra l'esperienza? | E che c'è dentro l'esperienza? | Lu Manager · paga |
| `att_parcheggi_030` | Lu Manager | Lu parcheggiu. | Il parcheggio. | Lu Manager · paga |
| `att_parcheggi_031` | Lu Manager | Lu ientu. Nu era intra lu pacchettu. | Il vento. Non era nel pacchetto. | Lu Manager · vento |
| `att_parcheggi_032` | Uccio | {prezzo} euru e me ccattu la società. | {prezzo} euro e mi compro la società. | Lu Manager · vendi |
| `att_parcheggi_033` | Lu Manager | La società suntu iu e la seggia. | La società siamo io e la sedia. | Lu Manager · vendi |
| `att_parcheggi_034` | Uccio | La seggia resta. | La sedia resta. | Lu Manager · vendi |
| `att_parcheggi_035` | Lu Manager | Torna cu n'investitore. | Torna con un investitore. | Lu Manager · nosordi |
| `att_parcheggi_036` | Uccio | La società chiude osci. | La società chiude oggi. | Lu Manager · caccia |
| `att_parcheggi_037` | Lu Manager | Ne cunti cu l'ufficiu legale. Carusi! | Ne parli con l'ufficio legale. Ragazzi! | Lu Manager · caccia |
| `att_parcheggi_038` | Lu Manager | Cangiu settore. Me mintu cu li monopattini. | Cambio settore. Mi metto coi monopattini. | Lu Manager · perde |
| `att_parcheggi_039` | Lu Manager | Aggiu truvatu nuovi soci. Quistu tene la mazza. | Ho trovato nuovi soci. Questo ha la mazza. | Lu Manager · torna |
| `att_parcheggi_040` | Vitu | Unu m'à datu nu gettone de le giostre. È valitu. | Uno mi ha dato un gettone delle giostre. È valido. | Vitu · ecco |
| `att_parcheggi_041` | Vitu | Nu tedescu olìa lu scontrinu. L'aggiu fattu a pinna. | Un tedesco voleva lo scontrino. L'ho fatto a penna. | Vitu · ecco |
| `att_parcheggi_042` | Vitu | Ancora nienti. Suntu rrivati tutti a pete. | Ancora niente. Sono arrivati tutti a piedi. | Vitu · vuoto |
| `att_parcheggi_043` | Vitu | È turnatu quiddhru de l'esperienza. Ole lu rimborsu. | È tornato quello dell'esperienza. Vuole il rimborso. | Vitu · attacco |
| `att_parcheggi_044` | Uccio | Tienilu a chiacchiere. Sta rriu. | Tienilo a chiacchiere. Sto arrivando. | Vitu · attacco |
| `att_parcheggi_045` | Vitu | M'ànu lassatu una stella. A l'ecchiu. | Mi hanno lasciato una stella. All'occhio. | Vitu · salvo |
| `att_parcheggi_046` | Vitu | S'ànu pijatu lu parcheggiu. E la pettorina. | Si sono presi il parcheggio. E la pettorina. | Vitu · perso |
| `att_parcheggi_047` | Vitu | Rria lu vigile! E iu tegnu lu marsupiu chinu. | Arriva il vigile! E io ho il marsupio pieno. | Vitu · vigili |
| `att_parcheggi_048` | Uccio | Llèate la pettorina e fà lu turista. | Togliti la pettorina e fai il turista. | Vitu · vigili |
| `att_parcheggi_049` | Il vigile | Lei aspetta qualcuno? | — | Vitu · controllo |
| `att_parcheggi_050` | Vitu | La zita. | La fidanzata. | Vitu · controllo |
| `att_parcheggi_051` | Il vigile | Da tre giorni? | — | Vitu · controllo |
| `att_parcheggi_052` | Vitu | Se sta trucca. | Si sta truccando. | Vitu · controllo |
| `att_parcheggi_053` | Lu Capitanu | Cinque euru, l'ormeggiu. | Cinque euro, l'ormeggio. | Lu Capitanu · chiede |
| `att_parcheggi_054` | Uccio | Finu a quandu vale? | Fino a quando vale? | Lu Capitanu · paga |
| `att_parcheggi_055` | Lu Capitanu | Finu a quandu cangia lu ientu. | Fino a quando cambia il vento. | Lu Capitanu · paga |
| `att_parcheggi_056` | Lu Capitanu | Ete statu lu sciroccu. | È stato lo scirocco. | Lu Capitanu · vento |
| `att_parcheggi_057` | Uccio | Cu le chiai? | Con le chiavi? | Lu Capitanu · vento |
| `att_parcheggi_058` | Lu Capitanu | Sciroccu forte. | Scirocco forte. | Lu Capitanu · vento |
| `att_parcheggi_059` | Uccio | {prezzo} euru e scindi de la nave. | {prezzo} euro e scendi dalla nave. | Lu Capitanu · vendi |
| `att_parcheggi_060` | Lu Capitanu | Nu capitanu nu scinde mai. | Un capitano non scende mai. | Lu Capitanu · vendi |
| `att_parcheggi_061` | Uccio | Suntu tutti de vinti. | Sono tutti da venti. | Lu Capitanu · vendi |
| `att_parcheggi_062` | Lu Capitanu | Mina la passerella. | Butta la passerella. | Lu Capitanu · vendi |
| `att_parcheggi_063` | Lu Capitanu | Cu quisti te dau nu remu. | Con questi ti do un remo. | Lu Capitanu · nosordi |
| `att_parcheggi_064` | Uccio | Capitanu, sta nave cangia padrone. | Capitano, questa nave cambia padrone. | Lu Capitanu · caccia |
| `att_parcheggi_065` | Lu Capitanu | Ammutinamentu! Carusi, minàtilu a mare! | Ammutinamento! Ragazzi, buttatelo a mare! | Lu Capitanu · caccia |
| `att_parcheggi_066` | Lu Capitanu | Prima lu capitanu! Poi le fìmmene e li piccinni! | Prima il capitano! Poi le donne e i bambini! | Lu Capitanu · perde |
| `att_parcheggi_067` | Lu Capitanu | Lu capitanu è turnatu a bordu! | Il capitano è tornato a bordo! | Lu Capitanu · torna |
| `att_parcheggi_068` | Pippi | Suntu tutti spicci. Sta bau zzoppu. | Sono tutti spiccioli. Cammino zoppo. | Pippi · ecco |
| `att_parcheggi_069` | Pippi | Na signora de Milano à dittu ca suntu pittorescu. | Una signora di Milano ha detto che sono pittoresco. | Pippi · ecco |
| `att_parcheggi_070` | Pippi | Ancora nienti. Iu lu fischiettu lu sonu. | Ancora niente. Io il fischietto lo suono. | Pippi · vuoto |
| `att_parcheggi_071` | Pippi | Lu Capitanu è turnatu! Suntu quattru e iu tegnu lu fischiettu! | Il Capitano è tornato! Sono in quattro e io ho il fischietto! | Pippi · attacco |
| `att_parcheggi_072` | Uccio | Fischia. | Fischia. | Pippi · attacco |
| `att_parcheggi_073` | Pippi | L'aggiu fatti fuscire. | Li ho fatti scappare. | Pippi · salvo |
| `att_parcheggi_074` | Uccio | Tie? | Tu? | Pippi · salvo |
| `att_parcheggi_075` | Pippi | Cu lu fischiettu. | Col fischietto. | Pippi · salvo |
| `att_parcheggi_076` | Pippi | S'ànu pijatu tuttu. Puru lu fischiettu. | Si sono presi tutto. Anche il fischietto. | Pippi · perso |
| `att_parcheggi_077` | Pippi | Li vigili! Iu suntu nu turista, ma lu marsupiu sona! | I vigili! Io sono un turista, ma il marsupio suona! | Pippi · vigili |
| `att_parcheggi_078` | Uccio | Statte fermu. | Stai fermo. | Pippi · vigili |
| `att_parcheggi_079` | Il vigile | Lei che fa qui? | — | Pippi · controllo |
| `att_parcheggi_080` | Pippi | Guardu lu mare. | Guardo il mare. | Pippi · controllo |
| `att_parcheggi_081` | Il vigile | Il mare è dall'altra parte. | — | Pippi · controllo |
| `att_parcheggi_082` | Pippi | Quiddhru l'aggiu già vistu. | Quello l'ho già visto. | Pippi · controllo |
| `att_parcheggi_083` | Il vigile | E questi {sacca} euro in monetine? | — | prende |
| `att_parcheggi_084` | Lui | Suntu pe' lu cafè. | Sono per il caffè. | prende |
| `att_parcheggi_085` | Il vigile | Offre lei. Sequestrati. | — | prende |

### Cavallo di ritorno: i padroni delle auto (`cavallo_di_ritorno.json`, 80 battute)

| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |
|---|---|---|---|---|
| `att_cavallo_di_ritorno_001` | Uccio | La machina toa la tegnu iu. | La tua macchina ce l'ho io. | parmigiana · telefono |
| `att_cavallo_di_ritorno_002` | La padrona | E la parmigiana? | — | parmigiana · telefono |
| `att_cavallo_di_ritorno_003` | Uccio | Ce parmigiana? | Che parmigiana? | parmigiana · telefono |
| `att_cavallo_di_ritorno_004` | La padrona | Intra lu cofanu. Era pe' sòcrama. | Nel cofano. Era per mia suocera. | parmigiana · telefono |
| `att_cavallo_di_ritorno_005` | Uccio | {prezzo} euru. {dove}. | {prezzo} euro. {dove}. | parmigiana · telefono |
| `att_cavallo_di_ritorno_006` | La padrona | Egnu. E nu la tuccare. | Vengo. E non toccarla. | parmigiana · telefono |
| `att_cavallo_di_ritorno_007` | La padrona | Addù stae la parmigiana? | Dov'è la parmigiana? | parmigiana · incontro |
| `att_cavallo_di_ritorno_008` | Uccio | Era bona. | Era buona. | parmigiana · incontro |
| `att_cavallo_di_ritorno_009` | La padrona | Allora vinti euru de menu. | Allora venti euro in meno. | parmigiana · incontro |
| `att_cavallo_di_ritorno_010` | Uccio | La machina toa la tegnu iu. | La tua macchina ce l'ho io. | patente · telefono |
| `att_cavallo_di_ritorno_011` | Il padrone | Cittu. Sìrama sta dorme. | Zitto. Mio padre sta dormendo. | patente · telefono |
| `att_cavallo_di_ritorno_012` | Uccio | Nu lu sape? | Non lo sa? | patente · telefono |
| `att_cavallo_di_ritorno_013` | Il padrone | La machina ete soa. | La macchina è sua. | patente · telefono |
| `att_cavallo_di_ritorno_014` | Uccio | {prezzo} euru. {dove}. | {prezzo} euro. {dove}. | patente · telefono |
| `att_cavallo_di_ritorno_015` | Il padrone | Li tegnu. Eranu pe' la patente. | Ce li ho. Erano per la patente. | patente · telefono |
| `att_cavallo_di_ritorno_016` | Il padrone | Sìrama ole la machina. Aggiu dittu ca sta se lava. | Mio padre vuole la macchina. Ho detto che si sta lavando. | patente · incontro |
| `att_cavallo_di_ritorno_017` | Uccio | E mo' comu te ne tuerni? | E adesso come torni a casa? | patente · incontro |
| `att_cavallo_di_ritorno_018` | Il padrone | Chianu chianu. | Piano piano. | patente · incontro |
| `att_cavallo_di_ritorno_019` | Uccio | La sua macchina ce l'ho io. | — | geometra · telefono |
| `att_cavallo_di_ritorno_020` | Il padrone | Mi fa la fattura? | — | geometra · telefono |
| `att_cavallo_di_ritorno_021` | Uccio | No. | — | geometra · telefono |
| `att_cavallo_di_ritorno_022` | Il padrone | Allora niente IVA. Quanto viene? | — | geometra · telefono |
| `att_cavallo_di_ritorno_023` | Uccio | {prezzo} euro. {dove}. | — | geometra · telefono |
| `att_cavallo_di_ritorno_024` | Il padrone | Contanti. Che non resti traccia. | — | geometra · telefono |
| `att_cavallo_di_ritorno_025` | Il padrone | Una firma qui, per ricevuta. | — | geometra · incontro |
| `att_cavallo_di_ritorno_026` | Uccio | Una firma. | — | geometra · incontro |
| `att_cavallo_di_ritorno_027` | Il padrone | Ha ragione. L'abitudine. | — | geometra · incontro |
| `att_cavallo_di_ritorno_028` | Uccio | La sua macchina ce l'ho io. | — | turista · telefono |
| `att_cavallo_di_ritorno_029` | Il padrone | Il cavallo di ritorno! C'è sulla guida, a pagina sei. | — | turista · telefono |
| `att_cavallo_di_ritorno_030` | Uccio | {prezzo} euro. {dove}. | — | turista · telefono |
| `att_cavallo_di_ritorno_031` | Il padrone | Posso portare mia moglie? Fa le foto. | — | turista · telefono |
| `att_cavallo_di_ritorno_032` | Uccio | No. | — | turista · telefono |
| `att_cavallo_di_ritorno_033` | Il padrone | Capisco. Più autentico. | — | turista · telefono |
| `att_cavallo_di_ritorno_034` | Il padrone | Bellissimo. Le minacce sono a parte? | — | turista · incontro |
| `att_cavallo_di_ritorno_035` | Uccio | Sono comprese. | — | turista · incontro |
| `att_cavallo_di_ritorno_036` | Il padrone | Trenta euro in più, per lei. Cinque stelle. | — | turista · incontro |
| `att_cavallo_di_ritorno_037` | Uccio | La sua macchina ce l'ho io. | — | solissimo · telefono |
| `att_cavallo_di_ritorno_038` | Il padrone | Può ripetere più forte? Con nome e cognome. | — | solissimo · telefono |
| `att_cavallo_di_ritorno_039` | Uccio | {prezzo} euro. {dove}. Da solo. | — | solissimo · telefono |
| `att_cavallo_di_ritorno_040` | Il padrone | Aspetti, che lo segniamo. Che lo segno. | — | solissimo · telefono |
| `att_cavallo_di_ritorno_041` | Uccio | Da solo, ho detto. | — | solissimo · telefono |
| `att_cavallo_di_ritorno_042` | Il padrone | Solo. Siamo solissimo. | — | solissimo · telefono |
| `att_cavallo_di_ritorno_043` | Il padrone | Può dirlo di nuovo? Qui, vicino al terzo bottone. | — | solissimo · incontro |
| `att_cavallo_di_ritorno_044` | Uccio | Che cosa c'è, nel terzo bottone? | — | solissimo · incontro |
| `att_cavallo_di_ritorno_045` | Il padrone | Un maresciallo. | — | solissimo · incontro |
| `att_cavallo_di_ritorno_046` | Uccio | La machina toa la tegnu iu. | La tua macchina ce l'ho io. | suggeritore · telefono |
| `att_cavallo_di_ritorno_047` | La padrona | Spetta. Dice cu me dici addù stai. | Aspetta. Dice di dirmi dove stai. | suggeritore · telefono |
| `att_cavallo_di_ritorno_048` | Uccio | Ci lu dice? | Chi lo dice? | suggeritore · telefono |
| `att_cavallo_di_ritorno_049` | La padrona | Ciuvieddhri. Stau sula. | Nessuno. Sono da sola. | suggeritore · telefono |
| `att_cavallo_di_ritorno_050` | Uccio | {prezzo} euru. {dove}. | {prezzo} euro. {dove}. | suggeritore · telefono |
| `att_cavallo_di_ritorno_051` | La padrona | Chianu, ca sta scrive. | Piano, che sta scrivendo. | suggeritore · telefono |
| `att_cavallo_di_ritorno_052` | La padrona | Mo' iu aggiu dire: «Ecco i soldi». | Adesso io devo dire: «Ecco i soldi». | suggeritore · incontro |
| `att_cavallo_di_ritorno_053` | Uccio | E poi? | — | suggeritore · incontro |
| `att_cavallo_di_ritorno_054` | La padrona | Poi me mintu a terra. L'ànu dittu iddhri. | Poi mi metto a terra. L'hanno detto loro. | suggeritore · incontro |
| `att_cavallo_di_ritorno_055` | Uccio | La machina toa la tegnu iu. | La tua macchina ce l'ho io. | cuggini · telefono |
| `att_cavallo_di_ritorno_056` | Il padrone | Beddhru. Addù ne vidimu? | Bello. Dove ci vediamo? | cuggini · telefono |
| `att_cavallo_di_ritorno_057` | Uccio | {prezzo} euru. {dove}. Sulu. | {prezzo} euro. {dove}. Da solo. | cuggini · telefono |
| `att_cavallo_di_ritorno_058` | Il padrone | Sulu. Iu e li cuggini. | Da solo. Io e i cugini. | cuggini · telefono |
| `att_cavallo_di_ritorno_059` | Uccio | Sulu ole dire sulu. | Solo vuol dire solo. | cuggini · telefono |
| `att_cavallo_di_ritorno_060` | Il padrone | Li cuggini suntu famija. | I cugini sono famiglia. | cuggini · telefono |
| `att_cavallo_di_ritorno_061` | Il padrone | Quisti suntu li cuggini. | Questi sono i cugini. | cuggini · incontro |
| `att_cavallo_di_ritorno_062` | Uccio | Bonasera. | Buonasera. | cuggini · incontro |
| `att_cavallo_di_ritorno_063` | Il padrone | Unu tene la mazza. L'addhru nu tene bisognu. | Uno ha la mazza. L'altro non ne ha bisogno. | cuggini · incontro |
| `att_cavallo_di_ritorno_064` | Il padrone | Basta, basta. Li sordi suntu quai. | Basta, basta. I soldi sono qui. | cuggini · dopo |
| `att_cavallo_di_ritorno_065` | Uccio | La sua macchina ce l'ho io. | — | caffe · telefono |
| `att_cavallo_di_ritorno_066` | La padrona | Non siamo arrabbiati. Vero, ragazzi? | — | caffe · telefono |
| `att_cavallo_di_ritorno_067` | Uccio | Quali ragazzi? | — | caffe · telefono |
| `att_cavallo_di_ritorno_068` | La padrona | Nessuno. Mi dica il posto. | — | caffe · telefono |
| `att_cavallo_di_ritorno_069` | Uccio | {prezzo} euro. {dove}. | — | caffe · telefono |
| `att_cavallo_di_ritorno_070` | La padrona | Perfetto. Il caffè lo portiamo noi. | — | caffe · telefono |
| `att_cavallo_di_ritorno_071` | La padrona | Il caffè è finito. | — | caffe · incontro |
| `att_cavallo_di_ritorno_072` | Uccio | E allora? | — | caffe · incontro |
| `att_cavallo_di_ritorno_073` | La padrona | Allora restano loro due. | — | caffe · incontro |
| `att_cavallo_di_ritorno_074` | La padrona | Va bene. Avevamo detto {prezzo}, giusto? | — | caffe · dopo |
| `att_cavallo_di_ritorno_075` | Il padrone | La machina tene lu localizzatore. L'aggiu vista susu lu telefonu. | La macchina ha il localizzatore. L'ho vista sul telefono. | — |
| `att_cavallo_di_ritorno_076` | Uccio | E mo' me lu dici? | E adesso me lo dici? | — |
| `att_cavallo_di_ritorno_077` | Il padrone | Lu restu te lu dìcenu iddhri. | Il resto te lo dicono loro. | — |
| `att_cavallo_di_ritorno_078` | Il padrone | C'è il localizzatore. La guardo da un'ora sul telefono. | — | — |
| `att_cavallo_di_ritorno_079` | Uccio | E non me lo poteva dire? | — | — |
| `att_cavallo_di_ritorno_080` | Il padrone | Volevo vedere se metteva benzina. | — | — |

### Briscola al tavolo (`briscola.json`, 18 battute)

| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |
|---|---|---|---|---|
| `att_briscola_001` | Gino | Mena, assèttate! Famme vidire se a Turinu t'ài scurdatu la briscula! | Dai, siediti! Fammi vedere se a Torino ti sei scordato la briscola! | saluta |
| `att_briscola_002` | Gino | Ntorna tie? Mena, assèttate. | Di nuovo tu? Dai, siediti. | torna |
| `att_briscola_003` | Gino | A casa mia! Stu caricu è miu! | A casa mia! Questo carico è mio! | prende |
| `att_briscola_004` | Gino | Mannaggia! M'ài pijatu lu caricu! | Mannaggia! Mi hai preso il carico! | perde_carico |
| `att_briscola_005` | Gino | Ah! A Sampietru la briscula la cumandamu nui! | Ah! A San Pietro la briscola la comandiamo noi! | vince |
| `att_briscola_006` | Gino | T'ài mparatu buenu! Lu cafè lu pacu iu. | Hai imparato bene! Il caffè lo pago io. | perde |
| `att_briscola_007` | Gino | Sessanta a testa. Ntorna, mena! | Sessanta a testa. Di nuovo, dai! | pari |
| `att_briscola_008` | Gino | Mena, ca lu cafè se scarfa! | Sbrigati, che il caffè si scalda! | aspetta |
| `att_briscola_009` | Gino | Te nde vai? E li sordi restanu quai. | Te ne vai? E i soldi restano qui. | lascia |
| `att_briscola_010` | Zi' Ntoni | Assèttate. Osci te mparu comu se perde. | Siediti. Oggi ti insegno come si perde. | saluta |
| `att_briscola_011` | Zi' Ntoni | Ntorna quai? Allora te piace cu perdi. | Di nuovo qui? Allora ti piace perdere. | torna |
| `att_briscola_012` | Zi' Ntoni | Novantadoi anni, fiju meu. E lu caricu lu piju iu. | Novantadue anni, figlio mio. E il carico lo prendo io. | prende |
| `att_briscola_013` | Zi' Ntoni | Furtuna. Sulu furtuna. | Fortuna. Solo fortuna. | perde_carico |
| `att_briscola_014` | Zi' Ntoni | Nu m'à vintu mai ciuvieddhri. E lu cafè lu pachi tie. | Non mi ha mai vinto nessuno. E il caffè lo paghi tu. | vince |
| `att_briscola_015` | Zi' Ntoni | Nu tenìa l'ucchiali. Ntorna! | Non avevo gli occhiali. Di nuovo! | perde |
| `att_briscola_016` | Zi' Ntoni | Pari. A l'età mia è comu cu vinci. | Pari. All'età mia è come vincere. | pari |
| `att_briscola_017` | Zi' Ntoni | Mena, fiju meu, ca iu tantu tiempu nu ne tegnu. | Sbrigati, figlio mio, che io tanto tempo non ne ho. | aspetta |
| `att_briscola_018` | Zi' Ntoni | Vane, vane. Li sordi stanu buenu cu mie. | Vai, vai. I soldi stanno bene con me. | lascia |

### Patrunu al tavolo (`patrunu.json`, 63 battute)

| ID file | Personaggio | Battuta | Traduzione (`it`) | Quando |
|---|---|---|---|---|
| `att_patrunu_001` | Un compagno di tavolo, chiunque | Assèttate, ca manca lu quartu! Osci se sciòca a patrunu. | Siediti, che manca il quarto! Oggi si gioca a patrunu. | saluta |
| `att_patrunu_002` | Un compagno di tavolo, chiunque | Mena, {io}, assèttate! Lu mieru ete de casa. | Dai, {io}, siediti! Il vino è fatto in casa. | saluta |
| `att_patrunu_003` | Un compagno di tavolo, chiunque | Ntorna quai? Allora lu mieru ete buenu! | Di nuovo qui? Allora il vino è buono! | torna |
| `att_patrunu_004` | Un compagno di tavolo, chiunque | Ah, {io}! Lu quartu sinti sempre tie. | Ah, {io}! Il quarto sei sempre tu. | torna |
| `att_patrunu_005` | Un compagno di tavolo, chiunque | Ci tene la primiera cchiùi auta ete lu patrunu. Quiddhru dopu ete lu sutta. | Chi ha la primiera più alta è il padrone. Quello dopo è il «sotto». | regole1 |
| `att_patrunu_006` | Un compagno di tavolo, chiunque | Lu patrunu dice a ci tocca lu bicchieri. Lu sutta dice ci passa o ci nu passa. | Il padrone dice a chi tocca il bicchiere. Il «sotto» dice se passa o se non passa. | regole2 |
| `att_patrunu_007` | Un compagno di tavolo, chiunque | Ci nu bbive mai resta all'urmu e perde. Ci bbive troppu, crolla. E perde lu stessu. | Chi non beve mai resta a secco e perde. Chi beve troppo, crolla. E perde lo stesso. | regole3 |
| `att_patrunu_008` | Un compagno di tavolo, chiunque | Ah! Osci lu patrunu suntu iu! | Ah! Oggi il padrone sono io! | patrunu |
| `att_patrunu_009` | Un compagno di tavolo, chiunque | Cumandu iu! Dàtime lu rsulu. | Comando io! Datemi la brocca. | patrunu |
| `att_patrunu_010` | Un compagno di tavolo, chiunque | {punti}! Lu mieru ete miu. | {punti}! Il vino è mio. | patrunu |
| `att_patrunu_011` | Un compagno di tavolo, chiunque | Mannaggia! Cumanda {io}. | Mannaggia! Comanda {io}. | patrunu_io |
| `att_patrunu_012` | Un compagno di tavolo, chiunque | Lu patrunu ete {io}. Mena, ca tegnu site! | Il padrone è {io}. Dai, che ho sete! | patrunu_io |
| `att_patrunu_013` | Uccio | Cumandu iu. | Comando io. | io_patrunu |
| `att_patrunu_014` | Uccio | Lu patrunu suntu iu! | Il padrone sono io! | io_patrunu |
| `att_patrunu_015` | Un compagno di tavolo, chiunque | Stu bicchieri ete pe' {nome}. Passa? | Questo bicchiere è per {nome}. Passa? | offre |
| `att_patrunu_016` | Un compagno di tavolo, chiunque | Lu mandu a {nome}. Ce dici, cumpare? | Lo mando a {nome}. Che dici, compare? | offre |
| `att_patrunu_017` | Un compagno di tavolo, chiunque | {nome} me pare siccu siccu. Passa? | {nome} mi sembra bello asciutto. Passa? | offre |
| `att_patrunu_018` | Un compagno di tavolo, chiunque | Iu dicu ca quistu tocca a {nome}. | Io dico che questo tocca a {nome}. | offre |
| `att_patrunu_019` | Un compagno di tavolo, chiunque | Quistu ete pe' tie, cumpare. Passa? | Questo è per te, compare. Passa? | offre_tie |
| `att_patrunu_020` | Un compagno di tavolo, chiunque | Tie, cumpare! Stu bicchieri ete lu tou. | A te, compare! Questo bicchiere è il tuo. | offre_tie |
| `att_patrunu_021` | Uccio | Quistu ete pe' {nome}. Passa? | Questo è per {nome}. Passa? | offre |
| `att_patrunu_022` | Uccio | Lu mandu a {nome}. | Lo mando a {nome}. | offre |
| `att_patrunu_023` | Uccio | Quistu ete pe' tie, cumpare. | Questo è per te, compare. | offre_tie |
| `att_patrunu_024` | Un compagno di tavolo, chiunque | Quistu passa! | Questo passa! | passa |
| `att_patrunu_025` | Un compagno di tavolo, chiunque | Passa, passa. Alla salute! | Passa, passa. Alla salute! | passa |
| `att_patrunu_026` | Un compagno di tavolo, chiunque | E sia: passa. | E sia: passa. | passa |
| `att_patrunu_027` | Uccio | Quistu passa! | Questo passa! | passa |
| `att_patrunu_028` | Un compagno di tavolo, chiunque | E dàmmelu a mie! Passa. | E dammelo a me! Passa. | passa_mie |
| `att_patrunu_029` | Un compagno di tavolo, chiunque | Passa, passa. Ca tegnu site. | Passa, passa. Che ho sete. | passa_mie |
| `att_patrunu_030` | Uccio | Passa. Quistu me lu bbiu iu. | Passa. Questo me lo bevo io. | passa_mie |
| `att_patrunu_031` | Un compagno di tavolo, chiunque | Nu passa! Meju a {nome}. | Non passa! Meglio a {nome}. | contro |
| `att_patrunu_032` | Un compagno di tavolo, chiunque | No, no. Quistu lu mandamu a {nome}. | No, no. Questo lo mandiamo a {nome}. | contro |
| `att_patrunu_033` | Un compagno di tavolo, chiunque | Nu passa. Tocca a {nome}. | Non passa. Tocca a {nome}. | contro |
| `att_patrunu_034` | Uccio | Nu passa. Meju a {nome}. | Non passa. Meglio a {nome}. | contro |
| `att_patrunu_035` | Un compagno di tavolo, chiunque | Nu passa! Lu bbivi tie, cumpare. | Non passa! Lo bevi tu, compare. | contro_tie |
| `att_patrunu_036` | Un compagno di tavolo, chiunque | A iddhru? No. Quistu ete lu tou. | A lui? No. Questo è il tuo. | contro_tie |
| `att_patrunu_037` | Uccio | Nu passa. Lu bbivi tie. | Non passa. Lo bevi tu. | contro_tie |
| `att_patrunu_038` | Un compagno di tavolo, chiunque | Quistu me lu bbiu iu. | Questo me lo bevo io. | mie |
| `att_patrunu_039` | Un compagno di tavolo, chiunque | Lu patrunu tene site. Alla salute! | Il padrone ha sete. Alla salute! | mie |
| `att_patrunu_040` | Uccio | Quistu me lu bbiu iu. | Questo me lo bevo io. | mie |
| `att_patrunu_041` | Un compagno di tavolo, chiunque | Nu passa! E allora me lu bbiu iu. | Non passa! E allora me lo bevo io. | rifiuta |
| `att_patrunu_042` | Uccio | Nu passa. Me lu bbiu iu. | Non passa. Me lo bevo io. | rifiuta |
| `att_patrunu_043` | Un compagno di tavolo, chiunque | Scinde ca pare oju! | Scende che sembra olio! | beve |
| `att_patrunu_044` | Un compagno di tavolo, chiunque | Ah! Quistu ete mieru. | Ah! Questo sì che è vino. | beve |
| `att_patrunu_045` | Cici | Buenu! N'addhru! | Buono! Un altro! | beve |
| `att_patrunu_046` | Zi' Ntoni | Novantadoi anni, e mai na fiata mbriacu. | Novantadue anni, e mai una volta ubriaco. | beve |
| `att_patrunu_047` | Vitu | Mamma mia, ce forte! | Mamma mia, com'è forte! | beve |
| `att_patrunu_048` | Un compagno di tavolo, chiunque | {io}... quanti siti? | {io}... quanti siete? | brillo |
| `att_patrunu_049` | Un compagno di tavolo, chiunque | Lu tavulu... sta se move. | Il tavolo... si sta muovendo. | brillo |
| `att_patrunu_050` | Un compagno di tavolo, chiunque | Sta gira tuttu lu paise! | Sta girando tutto il paese! | brillo |
| `att_patrunu_051` | Un compagno di tavolo, chiunque | Nu suntu mbriacu. Ete la seggia ca ete storta. | Non sono ubriaco. È la sedia che è storta. | brillo |
| `att_patrunu_052` | Un compagno di tavolo, chiunque | E a mie? Me lassati all'urmu? | E a me? Mi lasciate a secco? | urmu |
| `att_patrunu_053` | Un compagno di tavolo, chiunque | Osci nu m'à tuccatu mancu nu bicchieri! | Oggi non mi è toccato nemmeno un bicchiere! | urmu |
| `att_patrunu_054` | Un compagno di tavolo, chiunque | {nome} ete sciutu! Lassàtilu durmire. | {nome} è andato! Lasciatelo dormire. | crolla |
| `att_patrunu_055` | Un compagno di tavolo, chiunque | Unu de menu. {nome} s'à ncasciatu! | Uno di meno. {nome} si è riempito! | crolla |
| `att_patrunu_056` | Un compagno di tavolo, chiunque | {io}? {io}! Mannaggia, ete sciutu. | {io}? {io}! Mannaggia, è andato. | crolla_io |
| `att_patrunu_057` | Un compagno di tavolo, chiunque | Sordi mei, beddhri mei! | Soldi miei, belli miei! | vince |
| `att_patrunu_058` | Zi' Ntoni | Puru li vecchi sàpenu bbìvere! | Anche i vecchi sanno bere! | vince |
| `att_patrunu_059` | Un compagno di tavolo, chiunque | Ài bbiutu buenu, {io}. Li sordi suntu li toi. | Hai bevuto bene, {io}. I soldi sono i tuoi. | perde |
| `att_patrunu_060` | Un compagno di tavolo, chiunque | Mannaggia a lu mieru! | Mannaggia al vino! | perde |
| `att_patrunu_061` | Un compagno di tavolo, chiunque | Mena, ca lu mieru se scarfa! | Sbrigati, che il vino si scalda! | aspetta |
| `att_patrunu_062` | Un compagno di tavolo, chiunque | {io}, a ci tocca? Tegnu site! | {io}, a chi tocca? Ho sete! | aspetta |
| `att_patrunu_063` | Un compagno di tavolo, chiunque | Te nde vai? E li sordi restanu quai. | Te ne vai? E i soldi restano qui. | lascia |

