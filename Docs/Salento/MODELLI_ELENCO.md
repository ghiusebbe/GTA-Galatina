# Elenco dei modelli: fatti e da fare

Questo file tiene il conto dei modelli 3D: luoghi (monumenti, piazze, edifici della storia), pezzi ripetuti, personaggi e veicoli.
**Va aggiornato ogni volta che si fa, si rifà o si toglie un modello**: sposta la riga da "Da fare" a "Fatti"
e segna la data. Come si fanno i modelli è scritto in `MODELLI.md` e `STILE.md`.

## In breve (controllato sui file il 23/12/2026)

| Che cosa | Ci sono | Mancano |
|---|---|---|
| Luoghi | 93 modelli propri sulla mappa | 1 paese senza nessun modello proprio (Noha, monumento già scelto); 9 luoghi famosi scelti in più; chiese, palazzi e torri ancora generici: vedi "Da fare" |
| Pezzi ripetuti (case, chiese, strade, campagna, porti, spiagge) | 575 in `Props/`, compresi 15 dei luoghi qui sopra | niente di urgente |
| Personaggi | tutti quelli delle missioni hanno un corpo | nessuno |
| Veicoli | 73 su 73 hanno un modello: 19 nostri, 49 da Sketchfab | 5 sono ancora il modello semplice, da rifare |

Quasi tutto quello fatto a dicembre 2026 **non è ancora stato visto in gioco**: lo dice la nota di ogni riga.

Stato dei modelli fatti:

- **in gioco**: c'è il prefab o l'FBX in `Assets/Salento/Resources/Salento/Landmarks/`, il gioco lo usa già.
- **scritto, da provare in gioco**: i file ci sono e il gioco li usa, ma nessuno li ha ancora guardati giocando.
- **da importare**: c'è solo l'FBX in `Assets/Salento/Modelli/`. In Unity va lanciato
  **Salento → Crea prefab dei monumenti dai modelli**, poi va rifatto `python3 Tools/genera_rilievo.py`.
  Oggi non ce n'è nessuno.

## Fatti

| Paese | Luogo | id | Stato | Note |
|---|---|---|---|---|
| Galatina | Basilica di Santa Caterina d'Alessandria | `galatina_santa_caterina` | in gioco | con interno; facciata da foto (vecchia regola) |
| Galatina | Chiesa Madre dei SS. Pietro e Paolo | `galatina_chiesa_madre` | in gioco | rifatta a dicembre 2026, tutta modellata; 147.172 triangoli; versione nuova non ancora vista in gioco; stimati navata, transetto e coro (vedi `Tools/sorgenti/galatina_chiesa_madre/LEGGIMI.md`) |
| Galatina | Cappella di San Paolo | `galatina_cappella` | in gioco | rifatta a dicembre 2026: è una stanza di Palazzo Tondi-Vignola, quindi c'è il palazzo intero, con cappella, androne e corte del pozzo visitabili; 68.557 triangoli; versione nuova non ancora vista in gioco; stimati interno, corte e retro (vedi `Tools/sorgenti/galatina_cappella/LEGGIMI.md`) |
| Galatina | Piazza San Pietro | `galatina_piazza` | in gioco | |
| Galatina | Lampada senza luce (la Pupa) | `galatina_pupa` | in gioco | rifatta il 22/12/2026 sulle misure di quattro foto: statua scolpita, vasca, isola e palme dalla foto aerea, girata dalla parte giusta; 43.304 triangoli; acqua viva dal campo `fontana` (`Scripts/World/Fontana.cs`); versione nuova non ancora vista in gioco; stimati retro della statua, getti e tre fari su quattro (vedi `Tools/sorgenti/galatina_pupa/LEGGIMI.md`) |
| Galatina | Monumento ai Caduti | `galatina_caduti` | in gioco | nuovo, 22/12/2026, sulle misure di quattro foto: fante, Patria con l'insegna e quadriga sul retro scolpiti; 65.264 triangoli; non ancora visto in gioco; stimati la base, i fianchi e il retro delle statue, i nomi sulle lastre non si leggono (vedi `Tools/sorgenti/galatina_caduti/LEGGIMI.md`) |
| Galatina | Piazza Fortunato Cesari (villetta) | `galatina_villa` | in gioco | |
| Galatina | Stazione | `galatina_stazione` | in gioco | |
| Galatina | Bar Sport (fittizio) | `galatina_bar` | in gioco | |
| Galatina | Pasticceria De Paolis (fittizia) | `galatina_pasticceria` | in gioco | |
| Galatina | Casa di nonna Tetta | `galatina_casa_nonna` | in gioco | |
| Campagna | Masseria Li Ragni (fittizia) | `masseria_li_ragni` | in gioco | |
| Tutti (sale slot) | Sala Slot SalentoBet, interno (fittizia) | `sala_slot_interno` | in gioco | dic 2026; oggetto JSON in `Props/`, ci si entra a piedi; slot, totem, banconi e cassa da Sketchfab (CC-BY), il resto Poly Haven (CC0); non ancora visto in gioco |
| Tutte (officine) | Officina, interno (fittizia) | `officina_interno` | in gioco | rifatto dic 2026: ponte, banchi, gru, portagomme, carrelli, fusti da Sketchfab (CC-BY), il resto Poly Haven (CC0); cemento macchiato, pareti vissute e calendario generati, insegna montata dal gioco con il nome dell'officina; non ancora visto in gioco |
| Soleto | Guglia di Raimondello | `soleto_guglia` | in gioco | rifatta dic 2026 con le misure da cinque foto: quote giuste, bifore con strombo a cordoni, archetti su mensole con mascherine, grifi, balaustra traforata, lanterna aperta, cupola a zig-zag; 159.903 triangoli (24.992 da lontano); nuova versione non ancora vista in gioco |
| Corigliano d'Otranto | Castello de' Monti | `corigliano_castello` | in gioco | |
| Corigliano d'Otranto | Chiesa Madre di San Nicola Vescovo | `corigliano_chiesa_madre` | in gioco | nuova, 23/12/2026, sulle misure di sei foto, ortofoto e Carta Tecnica: torre di guardia diventata campanile, a tre piani con le cornici ad archetti trilobati e i leoncini, campane, rosone traforato, portale del 1573 con colonne intagliate e lunetta con Redentore, Madonna e San Nicola, scala di sette gradini fra due balaustre curve e due aiuole; navata, transetto e cupoletta a gradoni; 92.127 triangoli (25.000 da lontano, collisioni 1.968); stimati fianchi, retro e la cima della torre (vedi `Tools/sorgenti/corigliano_chiesa_madre/LEGGIMI.md`); non ancora vista in gioco |
| Melpignano | Convento degli Agostiniani | `melpignano_convento` | in gioco | |
| Copertino | Castello | `copertino_castello` | in gioco | |
| Lecce | Basilica di Santa Croce | `lecce_santa_croce` | in gioco | facciata rifatta a dicembre 2026 sul modello che c'era (corpo e cupola tenuti); 178.266 triangoli, il più pesante; versione nuova non ancora vista in gioco; stimati retro e cupola (vedi `Tools/sorgenti/lecce_santa_croce/LEGGIMI.md`) |
| Lecce | Porta Napoli | `lecce_porta_napoli` | in gioco | |
| Lecce | Piazza Sant'Oronzo | `lecce_santoronzo` | in gioco | rifatta dic 2026 con le misure da sei foto: 25,5 m alla mitria, piedistallo liscio (tolti gradini, riquadri e l'iscrizione inventata), fusto venato con otto cerchiature, due capitelli con volute e angioletti, statua com'è oggi (copia in bronzo del 2024), panchine di pietra; 62.882 triangoli (25.000 da lontano); retro della statua stimato; nuova versione non ancora vista in gioco |
| Lecce | Mosaico della lupa, Piazza Sant'Oronzo | `lecce_mosaico` | scritto, da provare in gioco | nuovo, 23/12/2026, senza Blender (`Tools/modelli/lecce_mosaico.py`): lo stemma della città nel pavimento (Giuseppe Nicolardi, 1953), 6,90 x 4,15 m, al posto vero letto su quattro ortofoto; lupa, leccio con le ghiande, scudo e corona ricalcati a mano su tre foto, fatti di tessere; attorno l'ovale di basole grigio scuro, 47,6 x 27,7 m, col contorno preso dalle stesse ortofoto; 304 triangoli, tre texture da 512 |
| Lecce | Basilica di San Giovanni Battista al Rosario | `lecce_rosario` | in gioco | nuova, dic 2026, misurata su quattro foto e su due ortofoto: facciata di Giuseppe Zimbalo a due ordini, colonne con le fasce a spirale, balaustre coi putti, quattro grandi vasi di fiori, finestrone e frontone spezzato; tetto ottagonale a coppi e campanile mozzo; 198.105 triangoli (25.000 da lontano), la più pesante finora: da provare sul telefono; stimati fianchi, retro e volti (vedi `Tools/sorgenti/lecce_rosario/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Chiesa di San Matteo | `lecce_san_matteo` | in gioco | nuova, dic 2026, poi corretta con le fonti della parrocchia, la Carta Tecnica Regionale e le ortofoto dal 2006 al 2023: è un quinto più grande di prima (30 m con la croce), navata larga 16,4 m e alta 22,1, campanile a vela con due campane, trifora sul retro, finestre a coppie, volti barbuti, testo vero delle due epigrafi; facciata convessa sotto e concava sopra, squame, punte di diamante, "colonna del diavolo"; 119.262 triangoli (22.863 da lontano); stimati la forma del campanile e gli archi rampanti (vedi `Tools/sorgenti/lecce_san_matteo/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Sedile e chiesetta di San Marco | `lecce_sedile` | in gioco | nuovo, dic 2026: pilastri a ovali, arconi acuti, trofei d'armi, loggia, sala in cui si entra, portale col leone di San Marco; 123.928 triangoli (24.999 da lontano, collisioni 1.572); stimati la grandezza entro il 7%, la porta sul fianco di San Marco e la disposizione dentro la sala; vetri non disegnati (vedi `Tools/sorgenti/lecce_sedile/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Castello Carlo V | `lecce_castello` | in gioco | nuovo, dic 2026, sulla pianta del rilievo e su sei foto: cortina con quattro bastioni, Porta Reale e Porta Falsa con lo stemma imperiale, fossato, Torre Magistra coi beccatelli, cortile con portico, loggia, cappella e scavo; si attraversa da porta a porta e si sale sugli spalti dalla rampa; 77.930 triangoli (24.914 da lontano, collisioni 3.068); stimate molte finestre verso il fossato, le volte degli androni e i muretti dello scavo (vedi `Tools/sorgenti/lecce_castello/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Anfiteatro romano | `lecce_anfiteatro` | in gioco | nuovo, dic 2026, sulla pianta del rilievo laser, sulle ortofoto e su cinque foto: la metà scoperta in Piazza Sant'Oronzo, scavata davvero nel terreno per 6,7 m; arena, gradinate coi boccaporti, camminamento coi paracarri, scale e stanze coi cancelli, pilastri e archi dell'anello esterno, la rovina alta a sud-ovest, blocchi crollati, muro e balaustra della piazza; si scende da due scale fino all'arena; 49.943 triangoli (18.688 da lontano, collisioni 5.957); stimate le altezze dei pilastri (±0,3-0,5 m) e le due scale dalla piazza (vedi `Tools/sorgenti/lecce_anfiteatro/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Chiesa di Sant'Irene dei Teatini | `lecce_santirene` | in gioco | nuova, dic 2026, sulle misure di cinque foto e sulle ortofoto: facciata di Francesco Grimaldi a due ordini, coi pilastri scanalati a fasci, capitelli di foglie, festoni e trofei, nicchie a conchiglia, portale con la statua di Sant'Irene, porta foderata di rame verde, lupa sotto il leccio coronato nel frontone spezzato, iscrizioni, finestrone, volute, pinnacoli e croce di ferro; navata, cappelle, transetto e campanile; 129.063 triangoli (25.000 da lontano, collisioni 2.961); stimati fianchi, retro e campanile (vedi `Tools/sorgenti/lecce_santirene/LEGGIMI.md`); non ancora vista in gioco |
| Santa Maria al Bagno | Quattro Colonne (Torre del Fiume di Galatena) | `santamaria_quattro_colonne` | in gioco | nuovo, dic 2026, su cinque foto (due cartoline d'epoca), ortofoto e Carta Tecnica: quattro bastioni alti 16,3 m con cordoni, mensole e parapetto, la rottura di pietrame con le nicchie, il monticello in mezzo, la terrazza con la rotonda ad archi, la scala e il cancello bianco; si sale e si gira fra le torri; 38.380 triangoli (21.048 da lontano, collisioni 1.088); stimate le nicchie di tre torri, il retro della rotonda e i muri a sud-est (vedi `Tools/sorgenti/santamaria_quattro_colonne/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Monumento ai Caduti, Piazza d'Italia | `lecce_caduti` | in gioco | nuovo, 23/12/2026, sulle misure di tre foto: obelisco col globo rosso, muro con le lastre, Vittoria alata di bronzo scolpita; 57.352 triangoli; non ancora visto in gioco; stimati tutto il retro, i fianchi e la schiena della statua, i nomi sulle lastre non si leggono (vedi `Tools/sorgenti/lecce_caduti/LEGGIMI.md`) |
| Soleto | Monumento ai Caduti, viale Raimondello Orsini | `soleto_caduti` | in gioco | nuovo, 23/12/2026, da una foto di fronte e dalla pianta delle foto aeree: due pilastri di cemento coi fori dei tiranti, rilievo di terracotta a figure intrecciate ricalcato sulla foto, aiuole, dedica, paletti e catene; 40.954 triangoli (21.957 da lontano); non ancora visto in gioco; stimati il retro e quanto sporgono le figure (vedi `Tools/sorgenti/soleto_caduti/LEGGIMI.md`) |
| Galatone | Monumento ai Caduti, Largo Sant'Antonio | `galatone_caduti` | in gioco | nuovo, 23/12/2026, da una foto di fronte e una di tre quarti della base: gradini, piedistallo con quattro lastre e borchie, gruppo di marmo ricalcato sulla foto (l'angelo chino sul soldato morente, roccia, fucile, elmetto, foglie); 59.107 triangoli (24.999 da lontano); non ancora visto in gioco; stimati il retro, i fianchi e quanto sporgono le figure (vedi `Tools/sorgenti/galatone_caduti/LEGGIMI.md`) |
| Copertino | Monumento ai Caduti, Piazza Umberto I | `copertino_caduti` | in gioco | nuovo, 23/12/2026, misurato su tre cartoline degli anni Settanta-Ottanta: pilastro di blocchi incastrati con la lastra dei nomi, fante di bronzo con bandiera e fucile, gruppo di pietra con le figure avvinghiate, siepe quadrata; 74.157 triangoli (25.000 da lontano); non ancora visto in gioco; stimati il lato est, il fianco destro del fante e il retro del gruppo (vedi `Tools/sorgenti/copertino_caduti/LEGGIMI.md`) |
| Gallipoli | Monumento ai Caduti, viale Giovanni Bovio | `gallipoli_caduti` | in gioco | nuovo, 23/12/2026, misurato su tre foto di visitatori: obelisco di 15 m su piedistallo con frontoni, festoni d'alloro e quattro lastre di marmo, quattro conchiglie da cui scende l'acqua, vasca a quattro lobi su gradoni; acqua viva dal campo `fontana`; 65.135 triangoli (25.000 da lontano); non ancora visto in gioco; stimati i due lati che le foto non mostrano (vedi `Tools/sorgenti/gallipoli_caduti/LEGGIMI.md`) |
| Casarano | Monumento ai Caduti, Piazza Garibaldi | `casarano_caduti` | in gioco | nuovo, 23/12/2026, sulle misure di tre foto: cippo sui gradini tondi, aquila che stringe la lapide, Vittoria alata di bronzo ricalcata sulla foto; 50.548 triangoli; non ancora visto in gioco; stimati tutto il retro e la schiena della statua, i nomi sulle lastre non si leggono (vedi `Tools/sorgenti/casarano_caduti/LEGGIMI.md`) |
| Otranto | Castello Aragonese | `otranto_castello` | in gioco | texture da foto (vecchia regola) |
| Otranto | Faro di Punta Palascia | `punta_palascia` | in gioco | nuovo, dic 2026, misurato su sette foto: torre di 32,6 m, casa dei fanalisti, deposito con la scala esterna, casotto, cortile e punta rocciosa; 23.035 triangoli (13.393 da lontano); lato verso il mare stimato; di notte la luce gira (un lampo ogni 5 s); non ancora visto in gioco |
| Santa Maria di Leuca | Faro | `leuca_faro` | in gioco | rifatto il 23/12/2026, senza Blender (`Tools/modelli/leuca_faro.py`), misurato sulle foto: torre ottagonale bianca, porta verso il piazzale (prima era girato al contrario), lanterna con la lente; 4.397 triangoli (1.143 da lontano); lato mare in parte stimato; di notte la luce gira (tre lampi ogni 15 s); non ancora visto in gioco (vedi `Tools/sorgenti/leuca_faro/LEGGIMI.md`) |
| Galatone | Chiesa Madre (Collegiata dell'Assunta) | `galatone_chiesa_madre` | in gioco | nuova, 23/12/2026, misurata su due foto con la fotocamera ricostruita, ortofoto e Carta Tecnica: facciata di carparo a tre ordini alta 25 m, con la bifora sotto il frontone spezzato, le balaustre, le nicchie e le mensole dell'attico; navata coi finestroni, transetto, campanile a tre piani; 56.994 triangoli (15.514 da lontano); stimati retro e fianco destro; non ancora vista in gioco; fonti in `Tools/sorgenti/galatone_chiesa_madre` |
| Galatone | Castello (Palazzo marchesale Belmonte Pignatelli) | `galatone_castello` | in gioco | nuovo, 23/12/2026, sulle piante del rilievo, cinque foto con la fotocamera ricostruita, ortofoto e Carta Tecnica: torre a scarpa di 17 m con la torretta della scala, portale del 1698 a colonne bugnate, palazzo di tre piani con l'angolo smussato e lo stemma, cortile con gli archetti in cui si entra a piedi, scuderia e frantoio; 35.493 triangoli (11.247 da lontano); stimati via Castello, via Garibaldi e il retro; stanze chiuse; non ancora visto in gioco; fonti in `Tools/sorgenti/galatone_castello` |
| Galatone | Santuario del Crocifisso della Pietà | `galatone_crocifisso` | in gioco | nuovo, dic 2026, misurato su quattro foto e sulle ortofoto: facciata di 19 m a tre ordini in carparo, con i quattro Evangelisti, il Cristo sul portale, i santi e gli angeli in cima; cupola ottagonale a coppi, campanile del 1702; 137.917 triangoli (25.000 da lontano); stimati retro, fianco sinistro e volti delle statue (vedi `Tools/sorgenti/galatone_crocifisso/LEGGIMI.md`); non ancora visto in gioco |
| Maglie | Duomo di San Nicola (Collegiata) e campanile | `maglie_duomo` | in gioco | nuovo, dic 2026, misurato su dieci foto e sull'ortofoto: facciata ondulata di 21 m a due ordini, portale coi putti, drappi scolpiti alle campate d'angolo, campanile del 1686-1690 alto 47 m con la cupola di maiolica; 139.375 triangoli (25.000 da lontano); stimati fianco destro, parti basse del retro e tetti (vedi `Tools/sorgenti/maglie_duomo/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | Cattedrale di Sant'Agata | `gallipoli_cattedrale` | in gioco | nuovo, dic 2026, misurato su quattro foto e sull'ortofoto: facciata di 25 m in carparo tutta scolpita, campanile con orologio e meridiana, navata bianca e tetti di coppi; 149.452 triangoli (25.000 da lontano); stimati fianco destro, retro e coro (vedi `Tools/sorgenti/gallipoli_cattedrale/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | San Francesco d'Assisi | `gallipoli_san_francesco` | in gioco | nuova, 23/12/2026, misurata su quattro foto con la fotocamera ricostruita e sulle ortofoto: facciata in carparo del 1736 col portico in cui si entra a piedi, loggia concava coi due archi aperti, balaustre, bassorilievi, attico con guglie e croce; cappella a otto lati con l'intonaco caduto; 30.811 triangoli (11.149 da lontano); stimati fianco nord, retro e altezza delle navatelle; porta chiusa; non ancora visto in gioco; fonti in `Tools/sorgenti/gallipoli_san_francesco` |
| Castro | Castello Aragonese | `castro_castello` | in gioco | dicembre 2026; rivisto il 24/12/2026 (porte alla quota della strada); non ancora visto in gioco |
| Castro | Cattedrale dell'Annunziata | `castro_cattedrale` | in gioco | dicembre 2026; rivisto il 24/12/2026 (porte e gradini alla quota della strada); non ancora visto in gioco |
| Castro | Torre Capanne e mura | `castro_torrione` | in gioco | dicembre 2026; rivisto il 24/12/2026 (base e terrazzo sul terreno vero); non ancora visto in gioco; vasi con gazanie CC0 |
| Castro | Porto vecchio e depositi dei pescatori | `castro_porto_vecchio` | in gioco | dicembre 2026; non ancora visto in gioco |
| Castro | Grotta Zinzulusa | `castro_zinzulusa` | in gioco | dicembre 2026; non ancora visto in gioco |
| Gallipoli | Castello Angioino e Rivellino | `gallipoli_castello` | in gioco | dicembre 2026; torrione poligonale rifatto il 22/12/2026 su foto aeree e Carta Tecnica (terrazza di pietra al posto del prato); Rivellino svuotato lo stesso giorno: ci si entra, dentro c'è il vecchio cinema all'aperto; il 23/12/2026 messo su due livelli (piazza e portale in alto, banchina in basso), con la facciata ovest ad arconi murati e le tre facciate dell'ex mercato; 72.875 triangoli, 21.361 da lontano; versione nuova non ancora vista in gioco |
| Gallipoli | Mercato del pesce | `gallipoli_mercato` | in gioco | nuovo, 22/12/2026, senza Blender (`Tools/modelli/gallipoli_mercato.py`): due tettoie curve, undici botteghe, tendoni, ombrelloni, ingresso, e la tettoia bianca lunga accanto al ponte; 7.471 triangoli; interni stimati, insegne inventate (vedi `Tools/sorgenti/gallipoli_mercato/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | Ristorante Malechiaro, sull'acqua (nella realtà Marechiaro) | `gallipoli_malechiaro` | in gioco | nuovo, 22/12/2026, senza Blender (`Tools/modelli/gallipoli_malechiaro.py`): pontile su pali, sala dove si entra, loggia, terrazza sul tetto con scala e pergolato, passerella, moletti e lettini; 23.649 triangoli; interno stimato (vedi `Tools/sorgenti/gallipoli_malechiaro/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | Ponte del Seicento | costruito dal gioco (`World/Mura.cs`) | in gioco | nuovo, 22/12/2026: strada rialzata con le arcate sull'acqua, pilastrini bianchi, ringhiera a croci e lampioni a tre lanterne (`lampione_tre`, 364 triangoli); numeri in `Tools/sorgenti/terrapieni.json`; non ancora visto in gioco |
| Gallipoli | Palazzo di Vetro, la torre sul Corso Roma | `gallipoli_palazzo_vetro` | in gioco | nuovo, 22/12/2026, senza Blender (`Tools/modelli/gallipoli_palazzo_vetro.py`): base a fasce, piani arretrati, lastra di vetro, scatola in cima, finestre accese di notte; 1.508 triangoli; lato est stimato (vedi `Tools/sorgenti/gallipoli_palazzo_vetro/LEGGIMI.md`); non ancora visto in gioco |
| Tutti i paesi | Pezzi dei condomini: balconi, tende, panni, condizionatori, parabole, verande, pensiline, torrini, antenne | `palazzo_*` in `Props/` | in gioco | nuovi, 22/12/2026, senza Blender (`Tools/modelli/palazzi.py`): 25 pezzi da 6 a 248 triangoli, inventati "di tipo"; non ancora visti in gioco |
| Gallipoli | Fontana Greca | `gallipoli_fontana_greca` | in gioco | dicembre 2026; non ancora visto in gioco; rilievi modellati, lato nord liscio |
| Nardò | Piazza Salandra: Guglia dell'Immacolata, Palazzo di Città, Sedile, San Trifone e case attorno | `nardo_piazza` | in gioco | dicembre 2026; 76.215 triangoli, 10.545 da lontano; il 22/12/2026 staccate le case della mappa che riempivano il loggiato e coprivano una vetrata del Sedile (`Tools/stacca_case.py`); non ancora vista in gioco; altezze stimate dalle foto (vedi `Tools/sorgenti/nardo_piazza/LEGGIMI.md`) |
| Nardò | Fontana del Toro | `nardo_fontana_toro` | in gioco | dicembre 2026; non ancora visto in gioco; colori stimati da foto in bianco e nero |
| Nardò | Chiesa di San Domenico | `nardo_san_domenico` | in gioco | dicembre 2026; 106.363 triangoli; prefab scritto senza Unity, non ancora visto in gioco; stimati campanile, lato destro e coro (vedi `Tools/sorgenti/nardo_san_domenico/LEGGIMI.md`) |
| Nardò | Cattedrale di Santa Maria Assunta | `nardo_cattedrale` | in gioco | nuovo, 23/12/2026, sulle misure di cinque foto, ortofoto e Carta Tecnica: facciata del 1725 tutta modellata, navata con gli archetti, muro sud col portale, cappellone a sei lati e campanile di circa 32 m con le campane; 78.448 triangoli, 25.000 da lontano, 1.876 di collisioni; senza interno; prefab scritto senza Unity, non ancora visto in gioco; stimati finestre e portale del lato sud, retro, piani del campanile e testo della lapide (vedi `Tools/sorgenti/nardo_cattedrale/LEGGIMI.md`) |
| Nardò | Teatro Comunale, in Largo Fioravante Nanni | `nardo_teatro` | in gioco | nuovo, 23/12/2026, sulle misure di tre foto, ortofoto e Carta Tecnica: piano terra a bugnato coi tre archi, scalinata, cinque finestre con le balaustre, colonne corinzie, cornicione a mensole, fianchi a sette campate, tetto della sala e del palco, due lampioni a tre luci; 72.698 triangoli, 25.000 da lontano, 436 di collisioni; senza interno; prefab scritto senza Unity, non ancora visto in gioco; stimati fianco sinistro, retro e altezze del tetto (vedi `Tools/sorgenti/nardo_teatro/LEGGIMI.md`) |
| Nardò | Tempietto dell'Osanna, fuori Porta San Paolo | `nardo_osanna` | in gioco | nuovo, dic 2026, su quattro foto (una del 1930) e ortofoto; 69.846 triangoli, 21.458 da lontano, 692 di collisioni: otto colonne attorno a una centrale, archi a lobi con l'oculo, mensole a voluta, iscrizione del 1603, cupola a squame con otto guglie e lanterna, volta con 48 rose, cinque gradoni, isola con ringhiera e passerella; prefab scritto senza Unity, non ancora visto in gioco; ricostruite le parti illeggibili dell'iscrizione (vedi `Tools/sorgenti/nardo_osanna/LEGGIMI.md`) |
| Santa Maria di Leuca | Basilica De Finibus Terrae | `leuca_basilica` | in gioco | dicembre 2026; non ancora visto in gioco; corpo dietro e portici del convento semplificati; il 23/12/2026 tolti colonna e muretto ad archi, ora luoghi a parte (il `.blend` va rifatto sul PC con `Modelli/citta_salento.py`) |
| Santa Maria di Leuca | Colonna della Madonna, sul piazzale | `leuca_colonna` | in gioco | nuovo, 23/12/2026, senza Blender (`Tools/modelli/leuca_monumenti.py`): piedistallo con gli stemmi, fusto a rocchi, capitello a foglie e volute, Madonna di marmo; 19.178 triangoli; retro stimato (vedi `Tools/sorgenti/leuca_monumenti/LEGGIMI.md`); non ancora visto in gioco |
| Santa Maria di Leuca | Portico del piazzale | `leuca_porticato` | in gioco | nuovo, 23/12/2026, stesso script: 14 archi dritti e 8 in curva, si passa sotto; 12.224 triangoli; il 23/12/2026 spostati di circa un metro gli archi in curva (ora i pilastri cadono dove li mostra la foto aerea) e rifatti gli stemmi, più piccoli e del colore del muro; uno è preso dalla foto, gli altri stimati; non ancora visto in gioco |
| Santa Maria di Leuca | Statua di papa Benedetto XVI, davanti al portico | `leuca_papa` | scritto, da provare in gioco | nuovo, 23/12/2026, senza Blender (`Tools/modelli/leuca_papa.py`): bronzo di 2,13 m su base di pietra con la targa; 27.324 triangoli; testa e mani da MakeHuman (CC0); persona vera chiesta dall'utente; retro e profondità della base stimati (vedi `Tools/sorgenti/leuca_papa/LEGGIMI.md`) |
| Santa Maria di Leuca | Croce del Redentore (1901) | `leuca_croce_1901` | in gioco | nuovo, 23/12/2026, stesso script: tronco di piramide con le quattro iscrizioni e la croce di pietra; 850 triangoli; non ancora visto in gioco |
| Santa Maria di Leuca | Croce Pietrina | `leuca_croce_pietrina` | in gioco | nuovo, 23/12/2026, stesso script: pilastro ottagonale consumato con la croce di ferro; 1.318 triangoli; non ancora visto in gioco |
| Santa Maria di Leuca | Colonna romana della cascata | `leuca_colonna_romana` | in gioco | nuovo, 23/12/2026, stesso script; 11.788 triangoli; capitello e piedistallo in parte stimati; non ancora visto in gioco |
| Santa Maria di Leuca | Cascata monumentale dell'Acquedotto e le due scalinate | `leuca_cascata`, `leuca_cascata_acqua` | scritto, da provare in gioco | nuovo, 23/12/2026, senza Blender (`Tools/modelli/leuca_cascata.py`): letto di pietre, scale coi muri a gradoni, fontana con la carta della Puglia, piazza, gradinate laterali e giardino roccioso; 52.826 triangoli più 1.286 d'acqua; di sera l'acqua si apre (`World/Cascata.cs`); stimati numero dei gradini, lastra e nicchie in cima (vedi `Tools/sorgenti/leuca_cascata/LEGGIMI.md`) |
| Lecce | Palazzo dei Celestini | `lecce_celestini` | in gioco | dicembre 2026 |
| Lecce | Piazza Duomo | `lecce_duomo` | in gioco | dicembre 2026 |
| Otranto | Cattedrale | `otranto_cattedrale` | in gioco | dicembre 2026; il 24/12/2026 tolta la piazza piatta (ora la fa il terreno, in salita come nella realtà), campanile alla quota della sua strada |
| Otranto | Basilica di San Pietro | `otranto_san_pietro` | in gioco | nuova, 23/12/2026, sulle misure di sei foto e delle ortofoto: chiesetta bizantina a croce greca di 9,6 m per lato, quattro bracci a capanna coi coppi, tamburo tondo, tre absidi col tetto a lastre, archi ciechi, conci e rappezzi al posto giusto, porta a griglia, campaniletto a vela; 18.171 triangoli (8.573 da lontano, collisioni 600); senza interno; stimati i tetti e la cima del tamburo (vedi `Tools/sorgenti/otranto_san_pietro/LEGGIMI.md`); non ancora vista in gioco |
| Porto Cesareo | Torre Cesarea | `portocesareo_torre` | in gioco | dicembre 2026 |
| San Cataldo | Faro di San Cataldo | `sancataldo_faro` | in gioco | nuovo, 23/12/2026, sulle misure di cinque foto e delle ortofoto: torre ottagonale bianca del 1897 (lanterna a 24,4 m dalla strada), casa dei fanalisti con cornicione e persiane, due scale, casotto con loggia, cortile rialzato, recinto scrostato, casottino; 13.375 triangoli (9.453 da lontano, collisioni 416); di notte la luce è fissa: 2 s accesa, 3 spenta; stimati cancello, porte dei casotti e profondità della loggia (vedi `Tools/sorgenti/sancataldo_faro/LEGGIMI.md`); non ancora visto in gioco |
| Torre San Giovanni | Faro a scacchi | `torresangiovanni_faro` | in gioco | dicembre 2026; di notte la luce è fissa: 2 s accesa, 2 spenta |
| Tricase | Palazzo Gallone e Piazza Pisanelli | `tricase_palazzo_gallone` | in gioco | dicembre 2026 |
| Galatina | Torre dell'Orologio | `galatina_torre_orologio` | in gioco | rifatta dic 2026 con le misure da sei foto: 19,6 m al colmo, lesene a coppie, stemma con chiavi e civetta, scudi sabaudi, volute con ghirlanda, ore romane, due campane, pilastro d'angolo col trofeo d'armi (non un leone); 29.970 triangoli (14.840 da lontano); retro e fianco stimati; nuova versione non ancora vista in gioco |
| Tutti (tranne Galatina e Lecce) | Stazione ferroviaria | `stazione` | in gioco | dicembre 2026; una sola per 14 paesi (campo `modello` del luogo), il nome sui cartelli lo scrive il gioco. Script `Modelli/stazione.py` |
| Lecce | Stazione di Lecce | `stazione_lecce` | scritto, da provare in gioco | dicembre 2026; fabbricato, atrio attraversabile e pensiline, 16.700 triangoli. Senza Blender: lo script `Tools/modelli/stazione_lecce.py` scrive un modello della libreria (`Props/stazione_lecce.json`); stimati atrio, testate delle ali e pensilina di ferro (vedi `Tools/sorgenti/lecce_stazione/LEGGIMI.md`) |
| Tutti | Semaforo | `semaforo` | in gioco | dicembre 2026; arredo (`Tools/modelli/semaforo.py`), 432 triangoli; la luce accesa la disegna `Semafori.cs` |
| Tutti | Panchina da piazza in ghisa e legno | `panchina` | rifatta, da provare in gioco | 22/12/2026; quella di prima era un kit CC0 con i pezzi staccati, mai montato. Modellata da noi: `kit.panchina()` in `Modelli/kit.py`, 1,80 m, 708 triangoli, un materiale solo. La stessa nelle vie (`Tools/modelli/props_citta.py -- panchina`) e nelle piazze `galatina_piazza`, `galatina_pupa`, `lecce_santoronzo` |
| Tutti | Lampione di ghisa a tre lanterne | `lampione_tre_luci` | nuovo, da provare in gioco | 22/12/2026; quello di Piazza Garibaldi a Tuglie, 4,25 m, 1.192 triangoli (`Tools/modelli/props_citta.py -- lampione_tre_luci`). Messo con `arredi` si accende di notte |
| Tutta la linea | Binario | `binario_1`..`binario_8` | scritto, da provare in gioco | dicembre 2026; moduli da 3 m con traversine, piastre, sassi ed erbacce. Script `Tools/modelli/binario.py` |
| Porti | Barche: gozzi (4), gommoni (2), motoscafi (2), cabinati (2), pescherecci (2), vele (2) | `barca_*` (14) | scritto, da provare in gioco | dicembre 2026; `Tools/modelli/barche.py`, 180-540 triangoli l'una, disegnate a copie; nomi e numeri inventati |
| Porti | Massi delle scogliere, bitta, colonnina di acqua e luce, fanali rosso e verde | `masso_1`..`masso_5`, `porto_*` (4) | scritto, da provare in gioco | dicembre 2026; `Tools/modelli/barche.py`, 20-160 triangoli l'uno |
| Spiagge | Ombrelloni aperti, chiusi e di paglia, lettini, sdraio, asciugamani, tavolino, cabine, chiosco-bar (3 insegne), torretta del bagnino, pattino, pedalò, passerella, staccionata ed erba della duna, borsa frigo, giochi, boe | `spiaggia_*` (56) | scritto, da provare in gioco | dicembre 2026; `Tools/modelli/spiaggia.py`, 20-290 triangoli l'uno, una texture sola; li posa `Lidi.cs`; nomi dei lidi inventati |
| Spiagge | Bagnanti: quattro uomini e quattro donne, da giovani ad anziani, con 23 costumi (il bagnino, calzoncini, canottiere, interi, due pezzi, pareo) | `bagnante_uomo_01`..`04`, `bagnante_donna_01`..`04` in `Personaggi/` | scritto, da provare in gioco | 22/12/2026; `Tools/bagnanti.py`, senza Blender: corpi MakeHuman (CC0) sotto le teste dei passanti (Rocketbox, MIT), 5.700-6.400 triangoli; per chi è lontano `gente_mare.bytes`, 1.200 e 420 triangoli; li mettono `Lidi.cs` e `Bagnanti.cs` |
| Campagna | Arredi dei campi: fichi d'India, vigne, orti, balle, serra, pannelli solari, casolari (3), pozzo, vasca, menhir, dolmen, specchia, traìno, palo della luce... | `Props/` (28 pezzi) | scritto, da provare in gioco | dicembre 2026; `Tools/modelli/campagna_arredi.py`, 12-1.550 triangoli l'uno |
| Campagna | Uliveto di nonna Tetta (inventato) | `uliveto_nonna`, `uliveto_bruciato_1`..`3`, `uliveto_ceppo_1`..`2`, `uliveto_cartello` | scritto, da provare in gioco | 22/12/2026; casolare in tufo mezzo crollato in cui si entra, cancello, aia, reti, ulivi bruciati e tagliati, cartello del parco agrivoltaico: 2.400 triangoli il modello, 130-550 gli alberi. Gli ulivi sani e secchi sono quelli della campagna. `Tools/modelli/uliveto_nonna.py` scrive anche la riga del luogo in `world.json` |
| Casarano | Scalinate e muri di Via Roma, del giardino dell'Immacolata e di Piazza Umberto I | `casarano_scalinate` | scritto, da provare in gioco | rifatto il 23/12/2026, senza Blender (`Tools/modelli/casarano_scalinate.py`): nella prima versione i dislivelli erano quasi il doppio del vero. Sei rampe, muri e parapetti fra i livelli del terreno; 2.871 triangoli. Pianta e quote dal Database Topografico e dalla Carta Tecnica; numero dei gradini, pietra e parapetti stimati, senza foto da terra (`Tools/sorgenti/casarano_via_roma/LEGGIMI.md`) |
| Ugento | Cattedrale di Santa Maria Assunta | `ugento_cattedrale` | in gioco | rifatta il 23/12/2026 sul rilievo dell'impresa del restauro (pianta, coperture, tre prospetti, sezione), controllato su sei foto; prima versione dello stesso giorno su cinque foto: facciata neoclassica di 20 m in carparo col grande timpano, pronao a quattro colonne ioniche con l'iscrizione, porta di bronzo, stemma del vescovo Bruni, quattro arconi ciechi a sinistra, porta laterale con la scala a destra, tiburio, corpi bassi, retro con le sue finestre, campanile di 32 m con le campane; 57.181 triangoli (14.498 da lontano); stimate le finestre a sinistra del transetto e la scritta piccola sopra la porta; non ancora vista in gioco; fonti in `Tools/sorgenti/ugento_cattedrale` |
| Ugento | Castello di Ugento | `ugento_castello` | in gioco | nuovo, 23/12/2026, misurato su otto foto con la fotocamera ricostruita, ortofoto e quote della Regione: torre angioina tonda, torre quadrata coi pinnacoli, bastione con le due logge, portone su Via Castello e cortile in cui si entra, con la balconata sulle arcate bugnate; 39.913 triangoli (13.767 da lontano); stimati l'ala sul fossato, il lato di ponente e i colmi dei tetti; fossato e giardino non fatti; non ancora visto in gioco; fonti in `Tools/sorgenti/ugento_castello` |
| Aradeo | Porta San Nicola e Torre dell'Orologio | `aradeo_porta_san_nicola` | in gioco | nuova, 23/12/2026, misurata su tre foto risolte insieme alla pianta della Regione: arco a sesto acuto in cui si passa, due avancorpi coi riccioli, stemma, San Nicola nella nicchia, due statuette, orologio, balaustrata e campane nella gabbia di ferro; 30.722 triangoli (3.960 da lontano); non ancora vista in gioco; stimati il lato verso Piazzetta Indipendenza e il disegno dello stemma |
| Salice Salentino | Chiesa Madre di Santa Maria Assunta | `salice_chiesa_madre` | in gioco | nuova, 23/12/2026, misurata su tre foto risolte insieme alla carta della Regione: facciata a tre ordini larga 20,6 m, portale in pietra leccese con l'Assunta, i putti e i vasi, quattro santi nelle nicchie (quello in alto a sinistra senza testa, come nella realtà), volute coi vasi fiammeggianti, gradinata a mezzo ottagono, campanile di 39 m con la cupolina di maioliche a zig zag, navate, transetto e corpi bassi; 62.567 triangoli (13.216 da lontano); non ancora vista in gioco; stimati il fianco sinistro e il retro |
| Ugento | Muri e scalinate attorno a Via Castello, Via Monterotto e Via dei Cesari | `ugento_muri` | scritto, da provare in gioco | nuovo, 23/12/2026, senza Blender (`Tools/modelli/ugento_muri.py`): sette scalinate nei vicoli, muri di sostegno, parapetti e il marciapiede di Via Castello fra i livelli del terreno; 2.910 triangoli. Pianta e quote dal Database Topografico della Regione Puglia; pietra, parapetti e numero di alcuni gradini stimati (`Tools/sorgenti/ugento_muri/LEGGIMI.md`) |
| Torre Colimena | Torre Colimena, la torre costiera del 1568 | `torrecolimena_torre` | in gioco | nuova, 23/12/2026, misurata su quattro foto risolte insieme e sulle ortofoto della Regione: base a scarpa di 12,9 m, cordoni, mensole e caditoie in aggetto, merli rotti, stanze sul terrazzo fino a 20,4 m, camino a obelisco, scala su tre archi che si sale fino alla porta, rampicanti, fichi d'India e agavi attorno (`arredi`); 22.958 triangoli (5.340 da lontano); non ancora vista in gioco; stimati il lato verso il mare e quello di levante |
| San Foca | Torre di San Foca, la torre costiera del 1568 | `sanfoca_torre` | in gioco | nuova, 23/12/2026, misurata su quattro foto risolte insieme, ortofoto e Carta Tecnica della Regione: corpo a scarpa di 9,9 m alla base, alto 10,4 m, dodici nicchie ad arco, finestre, porta con la targa, terrazzo con comignolo e antenna, intonaco macchiato come nelle foto, piazzola coi muretti, siepi e agavi attorno (`arredi`); 9.596 triangoli (3.212 da lontano); non ancora vista in gioco; stimati il terrazzo e gli infissi |
| Cutrofiano | Chiesa Madre di Santa Maria della Neve | `cutrofiano_chiesa_madre` | in gioco | nuova, 23/12/2026, misurata su due foto risolte insieme alla carta della Regione: facciata neoclassica del 1894 a due ordini con volute e vasi, portale con lo stemma del vescovo, porte verdi, rosoni a stella anche sui fianchi bianchi, campanile di 31 m con la lanterna ottagona e la cupolina di maioliche a zig zag, sagrato coi gradini e la rampa; 67.015 triangoli (22.243 da lontano); non ancora vista in gioco; stimati il retro, l'abside e la sagrestia |
| Sogliano Cavour | Chiesa di Maria Santissima Annunziata e Municipio | `sogliano_annunziata` | in gioco | nuova, 23/12/2026, misurata su due foto risolte insieme e sulle ortofoto: facciata del 1660 a un ordine gigante, portale corinzio con la Vergine fra volute spezzate e guglie, finestrone datato con la grata, stemma dei Filomarino, due santi senza testa nelle nicchie a conchiglia; accanto la facciata bianca dell'ex convento con l'arco e le bandiere; 36.140 triangoli (5.113 da lontano); non ancora vista in gioco; stimati la torretta delle campane, il fianco e il retro |
| Corsano | Chiesa dell'Immacolata | `corsano_immacolata` | in gioco | nuova, 24/12/2026, misurata su due foto risolte insieme e sulle ortofoto: facciata del Settecento a due ordini con le campate laterali che piegano indietro, lesene rosate coi triglifi e coi capitelli a volute, portale con la Madonna nell'ovale e i riccioli, finestrone a campana, San Francesco di Paola e Sant'Antonio col Bambino nelle nicchie, fastigio a volute col campanile a vela e la campana, guglie, contrafforti coi doccioni, sagrato di basole col muretto. In gioco la facciata era sul fianco nord: ora sta a est, sul sagrato, come nelle foto. 23 mila triangoli, 4 mila da lontano. Stimati il retro, il fianco sud e le finestre della navata. Non ancora vista in gioco |
| Tricase | Quercia Vallonea, detta dei Cento Cavalieri | `tricase_quercia` | scritto, da provare in gioco | 22/12/2026; al suo posto vero, sulla strada per il mare (prima era in mezzo alle case). Chioma di 32 m con la pianta delle ortofoto, tronco di 4,25 m di giro, rami veri sotto, recinto di muretti a secco, slargo per l'auto e tabella: 17.800 triangoli. Fatta su una foto sola da terra: lato ovest e disegno dei rami stimati (`Tools/sorgenti/tricase_quercia`). `Tools/modelli/tricase_quercia.py` scrive anche la riga del luogo in `world.json` |
| Tuglie | Chiesa Madre di Maria SS. Annunziata, torre dell'orologio, canonica e campanile | `tuglie_chiesa_madre` | scritto, da provare in gioco | nuovo, 22/12/2026: facciata a due ordini con le volute, torre del 1884 coi due quadranti, sagrato rialzato con scale e balaustra, canonica ocra, campanile del 1831, vasche e dissuasori della piazza; 61.363 triangoli (15.579 da lontano). Misurata su due foto e controllata con la Carta Tecnica e l'ortofoto; stimati retro e fianco destro (vedi `Tools/sorgenti/tuglie_chiesa_madre/LEGGIMI.md`) |
| Tuglie | Monumento ai Caduti di Piazza Garibaldi | `tuglie_monumento_caduti` | scritto, da provare in gioco | nuovo, 22/12/2026: stele con stella e fiamma, lapide senza nomi, figura di bronzo con la palma, aiuola fiorita; 15.058 triangoli (1.638 da lontano); stimati fianchi e retro |
| Tuglie | Lato alto di Piazza Garibaldi: scalinata, muro ad archi, muretti della strada alta | `tuglie_terrazza` | scritto, da provare in gioco | nuovo, 22/12/2026: scalinata a due rampe e cordonata che sale di 5,7 m, muro con cinque porte ad arco, parapetti, lampade e vasi; rifatti i muretti il 23/12/2026, che ora scendono con la strada; 7.696 triangoli (2.282 da lontano). Pianta e quote dalla Carta Tecnica, alzati dalle foto (vedi `Tools/sorgenti/tuglie_chiesa_madre/LEGGIMI.md`) |
| Stazioni | Automotrice | `treno` | in gioco | dicembre 2026; modello di pasticcia (Sketchfab, CC-BY 4.0) ridipinto celeste e bianco, script `Modelli/treno.py` |
| Galatina | Aeroporto militare: cinque hangar veri più quello lungo a tettoia, torre di controllo, ricoveri dei jet, altana, corpo di guardia, portale d'ingresso, sbarra, radar, serbatoio a scacchi, torre faro, manica a vento, camion, jersey, cartelli, monumento | `aer_*` (21, in `Props/`) | scritto, da provare in gioco | 22/12/2026; `Tools/modelli/aeroporto.py`, senza Blender. Piante vere (OpenStreetMap), alzati e colori stimati, monumento e stemma inventati (vedi `Tools/sorgenti/aeroporto/LEGGIMI.md`); il resto della base lo costruisce `World/Aeroporto.cs` da `aeroporto.json` |

## Pezzi ripetuti dei paesi e della campagna

Modelli piccoli in `Props/`, che il gioco ripete dove servono. Barche, spiaggia, binari, campi, condomini, panchina, lampione a tre
lanterne, semaforo e aeroporto sono già nella tabella qui sopra; qui ci sono gli altri. Dove manca un modello proprio, chiese e monumenti usano questi.

| Pezzi | id | Quanti | Script (in `Tools/modelli/`) |
|---|---|---|---|
| Facciate delle case: finestre (151), finestre e porte moderne (56), portoni (34), portali (29), balconi (24), altro (4) | `kit_*` | 298 | `kit_facciate.py` |
| Logge dei palazzi storici, con il loro vano | `loggia_*` | 6 | `logge.py` |
| Edicole votive: quattro tipi per quattro santi | `edicola_*` | 16 | `edicole.py` |
| Chiese generiche: quattro facciate e tre pezzi dei fianchi | `chiesa_*` | 7 | `chiese_piazze.py` |
| Campanili generici | `campanile_1`, `campanile_2` | 2 | `chiese_piazze.py` |
| Piazze: fontana, colonna votiva, monumento ai caduti generico | `fontana_piazza`, `colonna_votiva`, `monumento_caduti` | 3 | `chiese_piazze.py` |
| Gradini davanti ai portoni | `gradini_1`, `gradini_2` | 2 | `chiese_piazze.py` |
| Negozi e portoni: vetrine, serrande, portone | `vetrina_*`, `serranda_*`, `portone` | 5 | `vetrine.py`, `props_citta.py` |
| Luci: lampione e lanterna a muro | `lampione`, `lanterna_muro` | 2 | `props_citta.py` |
| Vasi, tavolino del bar, lavagnetta | `vaso_*`, `tavolino_bar`, `lavagnetta` | 4 | `props_citta.py` |
| Alberi dei paesi: pini, lecci, palme | `pino_*`, `leccio_*`, `palma_*` | 6 | `alberi_citta.py`, `palma_cc0.py` |
| Ulivi sani (4) e secchi (2), pajare (2) | `ulivo_*`, `pajara_*` | 8 | `props_campagna.py` |
| Muretti a secco: 16 moduli e 2 testate | `muretto_*` | 18 | `muretto_secco.py` |

## Personaggi

File in `Assets/Salento/Resources/Salento/Personaggi/`, elenco in `personaggi.json`. I bagnanti sono nella tabella dei luoghi.

| Chi | Modelli |
|---|---|
| Uccio | 7 vestiti: `uccio`, `uccio_camicia`, `uccio_jeans`, `uccio_quadri`, `uccio_estate`, `uccio_tuta`, `uccio_elegante` |
| Personaggi della storia con un corpo loro | 15: `don_toto`, `mamma_nzina`, `commissaria`, `mesciu_ninu`, `zio_cosimo`, `nonna_tetta`, `ninetta`, `padre_vito`, `don_mimmo`, `gino`, `spada`, `carrozzo`, `greco`, `scarpone`, `pescatore_01` |
| Scagnozzi e ladri | 3: `scagnozzo_01`, `scagnozzo_02`, `scagnozzo_03` |
| Carabinieri | 5: `carabiniere_01`..`05`; gli avieri sono gli stessi con la mimetica |
| Passanti | 23: `folla_uomo_01`..`09`, `folla_donna_01`..`11`, `folla_anziano_01`, `folla_anziana_01`, `folla_elegante_01` |

Gli ultimi fatti:

| Chi | File | Stato | Note |
|---|---|---|---|
| Don Totò | `don_toto` | scritto, da provare in gioco | 23/12/2026, da Rocketbox: baffi e barba bianchi, pelle cotta dal sole, gilet, camicia a righe e cappello di paglia modellato; 7.458 triangoli; da guardare se il cappello tocca il tetto delle auto basse |
| Mamma Nzina | `mamma_nzina` | scritto, da provare in gioco | 23/12/2026, da Rocketbox: capelli brizzolati, camicetta a fiorellini, grembiule bordeaux; 7.544 triangoli |
| La commissaria | `commissaria` | scritto, da provare in gioco | 23/12/2026, da Rocketbox: tailleur blu scuro, caschetto grigio, occhiali; 8.903 triangoli; da guardare in Unity la trasparenza delle lenti |
| Terzo scagnozzo: Guardia Li Fiacchi e un ladro del porto | `scagnozzo_03` | scritto, da provare in gioco | 23/12/2026, da Rocketbox: il più grosso e vecchio dei tre, corpo appesantito, rasato, barba corta, cicatrice sul sopracciglio, taranta tatuata sul collo, felpa scura; 7.068 triangoli |

Età, capelli, vestiti e cappello li dipinge `Tools/personaggi_trucco.py`; la ricetta è in `Modelli/personaggi/folla_salento.json`.

## Veicoli

73 veicoli in `veicoli.json`, tutti con un modello. Fonti e licenze sono in `Modelli/veicoli_esterni/LEGGIMI.md` e `Modelli/veicoli_esterni.json`.

- **Nostri, dall'officina (19)**: 401, 402, 404, 405, 408, 412, 426, 427, 436, 467, 481, 482, 507, 523, 540, 541, 580, 585, 600.
- **Da Sketchfab, ritoccati (49)**: 400, 403, 406, 407, 410, 411, 413, 414, 415, 416, 418, 419, 420, 421, 422, 423, 424, 425, 440, 445, 448, 451,
  455, 461, 462, 463, 466, 468, 471, 478, 479, 492, 498, 516, 521, 522, 525, 529, 543, 544, 546, 547, 549, 550, 551, 566, 581, 586, 588.
- **Ancora il modello semplice (5), da rifare** nello stile della serie:

| Voce | Veicolo | Ispirato a |
|---|---|---|
| 409 | Mercedez Classe Z Limousine | Mercedes Classe S |
| 431 | Autobus delle Ferrovie del Sud Estremo | Ferrovie del Sud Est |
| 437 | Pullman delle Ferrovie del Sud Estremo | Ferrovie del Sud Est |
| 499 | OMM Gattino | OM Leoncino |
| 531 | Lamborghina Trattore R1 | trattori Lamborghini |

Gli ultimi fatti o rifatti:

| Voce | Veicolo | Stato | Note |
|---|---|---|---|
| 461, 521, 463, 586, 468, 522, 581, 448, 471 | Moto, Vespetta Pizza e quad | da provare in Unity | rifatti a dicembre 2026 con modelli Sketchfab CC-BY 4.0 (`Modelli/moto.py`): prima erano tutti copie della stessa moto semplice. Via scritte, stemmi e cavalletti; targhe, luci, bauletto della pizza, borse e parabrezza della California e pedane della 461 sono nostri. Ruota davanti e manubrio della 461 raddrizzati (la ruota era 5 cm di lato e piegata di 5 gradi) |
| 462 | Vespetta 125 | da provare in Unity | dicembre 2026: era girata al contrario (manubrio dietro), ora va nel verso giusto; sterzo raddrizzato e marchi veri tolti dalla vernice |
| 481 | Ciaone 50 | da provare in Unity | nuovo, dicembre 2026, nostro (`Modelli/officina/ciaone_50.py`): motorino a pedali misurato su quattro foto dello stesso esemplare (sagome in comune al 92-94%). Targa da ciclomotore. Stimati l'interno fra i carter, il lato interno della forcella e il cavalletto alzato |
| 523 | Gilerra Saturnu 500 | da provare in Unity | nuova, dicembre 2026, nostra (`Modelli/officina/gilerra_saturnu.py`): moto del 1952 col monocilindrico a vista, misurata su sei foto dello stesso esemplare (sagome in comune al 94-96%); 35.000 triangoli, più delle altre moto. Targa quadrata vecchia. Stimati il lato interno dei carter, quello che sta sotto il serbatoio e il cavalletto alzato |
| 413 | Ferruri Testadura | da provare in Unity | rifatta a dicembre 2026 con "Cheetah '84" di Daniel Zhabotinsky (CC-BY 4.0); sportelli e fari a scomparsa che si aprono |
| 451 | Lamborghina Diavulu | da provare in Unity | dicembre 2026, "Saba V12 '95" di Daniel Zhabotinsky (CC-BY 4.0); sportelli che si alzano |
| 541 | Lancetta Stratosfera | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/lancetta_stratosfera.py`), dai disegni quotati; sportelli e fari a scomparsa che si aprono; rigenerata con guarnizioni intere; stimati interni, scarico e disegno dei cerchi |
| 401 | Fiet Cinquino | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_cinquino.py`), quella degli anni '60 col mezzo tetto di tela, dal disegno a quattro viste; prima era il modello semplice. Targa nera. Il tettuccio è sempre chiuso. Stimati interni, sotto, carreggiate e altezza da terra |
| 436 | Fiet Duo | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_duo.py`), seconda serie a tre porte, dal disegno a quattro viste; prima era il modello semplice a cinque porte. Stimati interni, sotto, coppe ruota e tappo del serbatoio |
| 402 | Fiet 128 | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_128.py`), dal disegno a quattro viste; rigenerata con guarnizioni intere, cerchi pieni e vernice senza macchie |
| 426 | Fiet Cromo | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_cromo.py`), la prima serie del 1985, da due disegni riportati alla stessa scala, dalla scheda tecnica e da due foto dell'epoca; prima era il modello semplice. 25.000 triangoli. Stimati interni, sotto, tergicristalli e antenna; colori di paraurti e fanali guardati sulle foto |
| 405 | Alfa Remo 165 | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/alfaremo_165.py`), la prima serie di fine anni '80, dal disegno a quattro viste e dalla scheda tecnica; prima era il modello semplice. 28.400 triangoli. Stimati interni, sotto, tergicristalli e antenna; colori della fascia, dello scudetto e dei fanali guardati sulle foto; cerchi della raccolta, i più vicini ai veri |
| 585 | Lancetta Flavio | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/lancetta_flavio.py`), l'ultima serie del 1971 con lo scudo grande, dal disegno a quattro viste e dalla scheda tecnica; prima era il modello semplice. 28.800 triangoli. Targa nera. Stimati interni, sotto e tergicristalli; cromature, colori dei fanali e listelli guardati sulle foto; cerchi della raccolta, i più vicini ai veri |
| 467 | Fiet 1101 | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_1101.py`), la 1100 D del 1962-66, da due disegni, la scheda tecnica e le foto; prima era il modello semplice. 33.900 triangoli. Il tetto dei disegni era 4-5 cm basso ed è stato alzato a 1,45 m. Stimati interni e sotto; cerchi della raccolta comune |
| 580 | Maserotti Cinqueporte | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/maserotti_cinqueporte.py`), la serie tonda del 2008-2012, da un disegno a quattro viste e la scheda tecnica; prima era il modello semplice. 33.900 triangoli. Stimati interni, sotto, dentro dei fari, profondità di griglia e prese d'aria; cerchi della raccolta comune |
| 540 | Alfa Remo Giulietto | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/alfaremo_giulietto.py`), la cinque porte del 2010, da un disegno a tre viste, due foto e la scheda tecnica; prima era il modello semplice con la targa nera: ora ha la targa di oggi, di lato allo scudetto. 28.400 triangoli. Stimati interni, sotto e rete delle prese d'aria; cerchi della raccolta |
| 507 | Lancetta Aurelio | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/lancetta_aurelio.py`), la scoperta a due posti del 1956, dal disegno a quattro viste e dalla scheda tecnica; prima era il modello semplice, una berlina: ora è di classe sportiva. 22.000 triangoli. Targa nera. Senza capote né finestrini. Stimati strumenti, pannelli delle porte, rivestimento e sotto; ruote a raggi della raccolta |
| 408 | Fiet Seicentu | da provare in Unity | nuova, dicembre 2026, nostra (`Modelli/officina/fiet_seicento.py`), la tre porte del 1998, dal disegno a quattro viste e dalla scheda tecnica. 27.700 triangoli. Stimati interni, sotto e incavi dei cerchi; frecce arancio, fanali, sportellino del serbatoio e antenna guardati sulle foto |
| 482 | Fiet Scudetto | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_scudetto.py`), il furgone lamierato della seconda serie, 2007, passo corto, da un disegno quotato a tre viste, dalla scheda tecnica e dalle foto; prima era il modello semplice. 22.700 triangoli. Porte davanti che si aprono; porta scorrevole (solo a destra) e porte dietro disegnate ma chiuse. Stimati pianta del muso (manca la vista da sopra), interni, sotto e cerchi (raccolta comune) |
| 412 | Fiet Moltiplica | da provare in Unity | nuova, dicembre 2026, nostra (`Modelli/officina/fiet_moltiplica.py`), la sei posti del 1998 col gradino sotto il parabrezza, dal disegno a quattro viste e dalla scheda tecnica. 29.400 triangoli. Stimati interni, sotto e cerchi (raccolta comune); colori di frecce e fanali, sportellino del serbatoio e antenna guardati sulle foto |
| 404 | Fiet Bassa Marea SW | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/fiet_marea.py`), la familiare di fine anni '90, dal disegno a quattro viste e dalla scheda tecnica; prima era il modello semplice. 29.000 triangoli, coi cerchi interi (prima si vedeva attraverso, fra cerchio e gomma). Stimati interni, sotto, disegno dei cerchi e antenna; freccia laterale, sportellino del serbatoio, fari e fanali guardati sulle foto |
| 427 | Lancetta Ipsilon | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/lancetta_ipsilon.py`), la 1.2 a cinque porte del 2011, misurata su dieci foto; prima era "Ace '11" di Daniel Zhabotinsky. 26.200 triangoli. Stimati interni, sotto e disegno dei cerchi; tetto e muso sotto la targa sono i punti meno sicuri |
| 600 | Ape 50 | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/ape50.py`), dal disegno; tolte le sbarrette nere sui vetri; ruote senza buchi e guarnizioni dei vetri intere |
| `aer_jet` | Maccarruni M-33 (jet da addestramento) | da provare in Unity | 22/12/2026, nostro (`Tools/modelli/aeroporto.py`): inventato, nello stile degli addestratori italiani, misure tipiche della categoria; carrello a parte (`aer_jet_carrello`) e paracadute (`aer_paracadute`); due cannoni in gondola sotto le ali (`gondole()`). Lo guida `Core/Aereo.cs`, spara `Core/Cannone.cs` |
| tutte le auto (43) | Sportelli davanti | da provare in Unity | rifatti a dicembre 2026 sulla fessura vera, con spessore, battuta e cerniera (`Modelli/sportelli.py`); prima mancavano su 400, 403, 422, 423 e 588. Lo scooter 462 non ne ha |

## Da fare

Sono proposte, non decisioni. "Generico" vuol dire che in gioco l'edificio c'è, al posto giusto e con la pianta vera, ma con muri e facciata uguali ad altri.
I personaggi e i veicoli che mancano sono nelle loro sezioni, qui sopra.

### Monumenti e lavori da finire

| Paese | Luogo proposto | Note |
|---|---|---|
| Gallipoli (Caduti del Mare), Salice, Corsano, Castro e Ugento | Monumenti ai caduti | posto giusto ma modello generico: elenco, foto e ordine in `.claude/skills/salento-monumenti-statue/da-fare.md` |
| Gallipoli | Fontana Greca, lato nord del 1765 | serve una foto dritta di quel lato |
| Otranto | Castello: rifare senza foto incollate | solo se l'utente lo chiede |
| Galatina | Santa Caterina: rifare la facciata senza foto incollate | solo se l'utente lo chiede |
| Maglie | Piazza Aldo Moro con il monumento | nessun modello |
| San Cataldo | Molo di Adriano | nessun modello; il faro è già fatto |
| Otranto | Monumento agli Eroi | oggi una statua generica |
| Ugento | Statua "L'Emigrante" | oggi una statua generica |

### Paesi senza nessun modello proprio

| Paese | Luogo proposto | Note |
|---|---|---|
| Noha | Torre dell'orologio e Casiceddhre | |

### Scelti in più il 23/12/2026

Monumenti e luoghi famosi che mancavano da questa lista, nell'ordine consigliato. Il numero di foto è quello della categoria di
Wikimedia Commons: le foto non sono ancora state guardate una a una. Prima di modellare si controlla il punto sulla foto aerea.

| Paese | Luogo | Foto | Note |
|---|---|---|---|
| Lecce | Porta Rudiae | [36](https://commons.wikimedia.org/wiki/Category:Porta_Rudiae_%28Lecce%29) | in gioco è una scatola alta 2,6 m; con Porta Napoli (fatta) e San Biagio chiude il giro delle porte |
| Lecce | Porta San Biagio | [29](https://commons.wikimedia.org/wiki/Category:Porta_San_Biagio_%28Lecce%29) | in gioco è una scatola alta 4,9 m, vicino al Monumento ai Caduti già fatto |
| Santa Maria di Leuca | Ville dell'Ottocento sul lungomare: Episcopo, Mellacqua, La Meridiana | [20](https://commons.wikimedia.org/wiki/Category:Villas_in_Santa_Maria_di_Leuca) | oggi sono case qualsiasi col nome giusto; da contare le foto di ogni villa |
| San Foca, litoranea | Grotta della Poesia e torre diroccata di Roca Vecchia | [41 e 32](https://commons.wikimedia.org/wiki/Category:Grotta_della_Poesia) | luogo nuovo, a circa 230 m dalla litoranea; ci si potrebbe tuffare (serve codice); 40.28586, 18.42963 |
| Otranto | Cava di bauxite col laghetto | [30](https://commons.wikimedia.org/wiki/Category:Otranto_bauxite_mine) | luogo nuovo: terra rossa e acqua verde; è terreno da scavare più che un modello; punto da prendere sulla mappa vera |
| Soleto | Chiesetta di Santo Stefano | [12](https://commons.wikimedia.org/wiki/Category:Santo_Stefano_%28Soleto%29) | piccola, in centro; famosa per gli affreschi, che non si copiano dalle foto |
| Nardò | Castello Acquaviva | [7](https://commons.wikimedia.org/wiki/Category:Castello_di_Nard%C3%B2) | la piazza e le chiese ci sono, il castello no; 40.17621, 18.03118 |
| Lecce | Teatro romano | [44](https://commons.wikimedia.org/wiki/Category:Ancient_Roman_theatre_%28Lecce%29) | scavato sotto la strada come l'Anfiteatro già fatto: va scavato il terreno |
| Torre dell'Orso, litoranea | Faraglioni delle Due Sorelle | [5](https://commons.wikimedia.org/wiki/Category:Due_sorelle_%28Torre_dell'Orso%29) | luogo nuovo, in mare, a circa 210 m dalla litoranea; 40.26982, 18.43688 |

Scartati per ora, senza una categoria di foto trovata: Porta Alfonsina a Otranto (c'è già nelle mura), Abbazia di Cerrate, Chiesa dei Diavoli a Tricase.
Il Centopietre di Patù ha 51 foto, ma quasi tutte dell'interno.

### Edifici importanti ancora generici negli altri paesi

| Paese | Edifici |
|---|---|
| Lecce | Chiesa del Gesù, Chiesa del Carmine, Torre del Parco, Teatro Politeama Greco, Teatro Apollo |
| Gallipoli | Santa Maria della Purità, Santuario del Canneto |
| Copertino | Basilica di Santa Maria ad Nives, Santuario di San Giuseppe |
| Casarano | Chiesa di Santa Maria della Croce (Casaranello), Chiesa di Maria Santissima Annunziata, Castello Pio |
| Otranto | Torre dell'Orologio |
| Corigliano d'Otranto | Torre dell'Orologio |
| Melpignano | Palazzo Marchesale, Chiesa di San Giorgio, Torre dell'Orologio |
| Soleto | Chiesa Madre di Maria Santissima Assunta, accanto alla Guglia |
| Tricase | Chiesa Madre della Natività, San Domenico |
| Santa Caterina (con Santa Maria al Bagno) | Torre Santa Caterina |

### Luoghi delle missioni fatti solo con forme semplici

| Paese | Luogo | Oggi in gioco |
|---|---|---|
| Lecce | Bottega della cartapesta e Studio dell'avv. Carrozzo (fittizi) | una scatola di pietra con porta e insegna |
| Campagna | Cava di pietra (fittizia) | blocchi e pareti squadrate |
| Porto Selvaggio | Pineta | alberi sparsi, nessun modello proprio |
