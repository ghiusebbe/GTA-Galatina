# Elenco dei modelli dei luoghi: fatti e da fare

Questo file tiene il conto dei modelli 3D dei luoghi (monumenti, piazze, edifici della storia).
**Va aggiornato ogni volta che si fa, si rifà o si toglie un modello**: sposta la riga da "Da fare" a "Fatti"
e segna la data. Come si fanno i modelli è scritto in `MODELLI.md` e `STILE.md`.

Stato dei modelli fatti:

- **in gioco**: c'è il prefab o l'FBX in `Assets/Salento/Resources/Salento/Landmarks/`, il gioco lo usa già.
- **da importare**: c'è solo l'FBX in `Assets/Salento/Modelli/`. In Unity va lanciato
  **Salento → Crea prefab dei monumenti dai modelli**, poi va rifatto `python3 Tools/genera_rilievo.py`.
  Nessuno di questi è stato ancora visto in gioco.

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
| Melpignano | Convento degli Agostiniani | `melpignano_convento` | in gioco | |
| Copertino | Castello | `copertino_castello` | in gioco | |
| Lecce | Basilica di Santa Croce | `lecce_santa_croce` | in gioco | facciata rifatta a dicembre 2026 sul modello che c'era (corpo e cupola tenuti); 178.266 triangoli, il più pesante; versione nuova non ancora vista in gioco; stimati retro e cupola (vedi `Tools/sorgenti/lecce_santa_croce/LEGGIMI.md`) |
| Lecce | Porta Napoli | `lecce_porta_napoli` | in gioco | |
| Lecce | Piazza Sant'Oronzo | `lecce_santoronzo` | in gioco | rifatta dic 2026 con le misure da sei foto: 25,5 m alla mitria, piedistallo liscio (tolti gradini, riquadri e l'iscrizione inventata), fusto venato con otto cerchiature, due capitelli con volute e angioletti, statua com'è oggi (copia in bronzo del 2024), panchine di pietra; 62.882 triangoli (25.000 da lontano); retro della statua stimato; nuova versione non ancora vista in gioco |
| Lecce | Basilica di San Giovanni Battista al Rosario | `lecce_rosario` | in gioco | nuova, dic 2026, misurata su quattro foto e su due ortofoto: facciata di Giuseppe Zimbalo a due ordini, colonne con le fasce a spirale, balaustre coi putti, quattro grandi vasi di fiori, finestrone e frontone spezzato; tetto ottagonale a coppi e campanile mozzo; 198.105 triangoli (25.000 da lontano), la più pesante finora: da provare sul telefono; stimati fianchi, retro e volti (vedi `Tools/sorgenti/lecce_rosario/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Chiesa di San Matteo | `lecce_san_matteo` | in gioco | nuova, dic 2026, poi corretta con le fonti della parrocchia, la Carta Tecnica Regionale e le ortofoto dal 2006 al 2023: è un quinto più grande di prima (30 m con la croce), navata larga 16,4 m e alta 22,1, campanile a vela con due campane, trifora sul retro, finestre a coppie, volti barbuti, testo vero delle due epigrafi; facciata convessa sotto e concava sopra, squame, punte di diamante, "colonna del diavolo"; 119.262 triangoli (22.863 da lontano); stimati la forma del campanile e gli archi rampanti (vedi `Tools/sorgenti/lecce_san_matteo/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Sedile e chiesetta di San Marco | `lecce_sedile` | in gioco | nuovo, dic 2026: pilastri a ovali, arconi acuti, trofei d'armi, loggia, sala in cui si entra, portale col leone di San Marco; 123.928 triangoli (24.999 da lontano, collisioni 1.572); stimati la grandezza entro il 7%, la porta sul fianco di San Marco e la disposizione dentro la sala; vetri non disegnati (vedi `Tools/sorgenti/lecce_sedile/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Castello Carlo V | `lecce_castello` | in gioco | nuovo, dic 2026, sulla pianta del rilievo e su sei foto: cortina con quattro bastioni, Porta Reale e Porta Falsa con lo stemma imperiale, fossato, Torre Magistra coi beccatelli, cortile con portico, loggia, cappella e scavo; si attraversa da porta a porta e si sale sugli spalti dalla rampa; 77.930 triangoli (24.914 da lontano, collisioni 3.068); stimate molte finestre verso il fossato, le volte degli androni e i muretti dello scavo (vedi `Tools/sorgenti/lecce_castello/LEGGIMI.md`); non ancora visto in gioco |
| Lecce | Monumento ai Caduti, Piazza d'Italia | `lecce_caduti` | in gioco | nuovo, 23/12/2026, sulle misure di tre foto: obelisco col globo rosso, muro con le lastre, Vittoria alata di bronzo scolpita; 57.352 triangoli; non ancora visto in gioco; stimati tutto il retro, i fianchi e la schiena della statua, i nomi sulle lastre non si leggono (vedi `Tools/sorgenti/lecce_caduti/LEGGIMI.md`) |
| Otranto | Castello Aragonese | `otranto_castello` | in gioco | texture da foto (vecchia regola) |
| Otranto | Faro di Punta Palascia | `punta_palascia` | in gioco | nuovo, dic 2026, misurato su sette foto: torre di 32,6 m, casa dei fanalisti, deposito con la scala esterna, casotto, cortile e punta rocciosa; 23.035 triangoli (13.393 da lontano); lato verso il mare stimato; di notte la luce gira (un lampo ogni 5 s); non ancora visto in gioco |
| Santa Maria di Leuca | Faro | `leuca_faro` | in gioco | di notte la luce gira (tre lampi ogni 15 s) |
| Galatone | Santuario del Crocifisso della Pietà | `galatone_crocifisso` | in gioco | nuovo, dic 2026, misurato su quattro foto e sulle ortofoto: facciata di 19 m a tre ordini in carparo, con i quattro Evangelisti, il Cristo sul portale, i santi e gli angeli in cima; cupola ottagonale a coppi, campanile del 1702; 137.917 triangoli (25.000 da lontano); stimati retro, fianco sinistro e volti delle statue (vedi `Tools/sorgenti/galatone_crocifisso/LEGGIMI.md`); non ancora visto in gioco |
| Maglie | Duomo di San Nicola (Collegiata) e campanile | `maglie_duomo` | in gioco | nuovo, dic 2026, misurato su dieci foto e sull'ortofoto: facciata ondulata di 21 m a due ordini, portale coi putti, drappi scolpiti alle campate d'angolo, campanile del 1686-1690 alto 47 m con la cupola di maiolica; 139.375 triangoli (25.000 da lontano); stimati fianco destro, parti basse del retro e tetti (vedi `Tools/sorgenti/maglie_duomo/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | Cattedrale di Sant'Agata | `gallipoli_cattedrale` | in gioco | nuovo, dic 2026, misurato su quattro foto e sull'ortofoto: facciata di 25 m in carparo tutta scolpita, campanile con orologio e meridiana, navata bianca e tetti di coppi; 149.452 triangoli (25.000 da lontano); stimati fianco destro, retro e coro (vedi `Tools/sorgenti/gallipoli_cattedrale/LEGGIMI.md`); non ancora visto in gioco |
| Castro | Castello Aragonese | `castro_castello` | in gioco | dicembre 2026; non ancora visto in gioco |
| Castro | Cattedrale dell'Annunziata | `castro_cattedrale` | in gioco | dicembre 2026; non ancora visto in gioco |
| Castro | Torre Capanne e mura | `castro_torrione` | in gioco | dicembre 2026; non ancora visto in gioco; vasi con gazanie CC0 |
| Castro | Porto vecchio e depositi dei pescatori | `castro_porto_vecchio` | in gioco | dicembre 2026; non ancora visto in gioco |
| Castro | Grotta Zinzulusa | `castro_zinzulusa` | in gioco | dicembre 2026; non ancora visto in gioco |
| Gallipoli | Castello Angioino e Rivellino | `gallipoli_castello` | in gioco | dicembre 2026; torrione poligonale rifatto il 22/12/2026 su foto aeree e Carta Tecnica (terrazza di pietra al posto del prato); Rivellino svuotato lo stesso giorno: ci si entra, dentro c'è il vecchio cinema all'aperto; 72.647 triangoli, 19.713 da lontano; versione nuova non ancora vista in gioco |
| Gallipoli | Mercato del pesce | `gallipoli_mercato` | in gioco | nuovo, 22/12/2026, senza Blender (`Tools/modelli/gallipoli_mercato.py`): due tettoie curve, undici botteghe, tendoni, ombrelloni, ingresso, e la tettoia bianca lunga accanto al ponte; 7.471 triangoli; interni stimati, insegne inventate (vedi `Tools/sorgenti/gallipoli_mercato/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | Ristorante Malechiaro, sull'acqua (nella realtà Marechiaro) | `gallipoli_malechiaro` | in gioco | nuovo, 22/12/2026, senza Blender (`Tools/modelli/gallipoli_malechiaro.py`): pontile su pali, sala dove si entra, loggia, terrazza sul tetto con scala e pergolato, passerella, moletti e lettini; 23.649 triangoli; interno stimato (vedi `Tools/sorgenti/gallipoli_malechiaro/LEGGIMI.md`); non ancora visto in gioco |
| Gallipoli | Ponte del Seicento | costruito dal gioco (`World/Mura.cs`) | in gioco | nuovo, 22/12/2026: strada rialzata con le arcate sull'acqua, pilastrini bianchi, ringhiera a croci e lampioni a tre lanterne (`lampione_tre`, 364 triangoli); numeri in `Tools/sorgenti/terrapieni.json`; non ancora visto in gioco |
| Gallipoli | Palazzo di Vetro, la torre sul Corso Roma | `gallipoli_palazzo_vetro` | in gioco | nuovo, 22/12/2026, senza Blender (`Tools/modelli/gallipoli_palazzo_vetro.py`): base a fasce, piani arretrati, lastra di vetro, scatola in cima, finestre accese di notte; 1.508 triangoli; lato est stimato (vedi `Tools/sorgenti/gallipoli_palazzo_vetro/LEGGIMI.md`); non ancora visto in gioco |
| Tutti i paesi | Pezzi dei condomini: balconi, tende, panni, condizionatori, parabole, verande, pensiline, torrini, antenne | `palazzo_*` in `Props/` | in gioco | nuovi, 22/12/2026, senza Blender (`Tools/modelli/palazzi.py`): 25 pezzi da 6 a 248 triangoli, inventati "di tipo"; non ancora visti in gioco |
| Gallipoli | Fontana Greca | `gallipoli_fontana_greca` | in gioco | dicembre 2026; non ancora visto in gioco; rilievi modellati, lato nord liscio |
| Nardò | Piazza Salandra: Guglia dell'Immacolata, Palazzo di Città, Sedile, San Trifone e case attorno | `nardo_piazza` | in gioco | dicembre 2026; 76.215 triangoli, 10.545 da lontano; il 22/12/2026 staccate le case della mappa che riempivano il loggiato e coprivano una vetrata del Sedile (`Tools/stacca_case.py`); non ancora vista in gioco; altezze stimate dalle foto (vedi `Tools/sorgenti/nardo_piazza/LEGGIMI.md`) |
| Nardò | Fontana del Toro | `nardo_fontana_toro` | in gioco | dicembre 2026; non ancora visto in gioco; colori stimati da foto in bianco e nero |
| Nardò | Chiesa di San Domenico | `nardo_san_domenico` | in gioco | dicembre 2026; 106.363 triangoli; prefab scritto senza Unity, non ancora visto in gioco; stimati campanile, lato destro e coro (vedi `Tools/sorgenti/nardo_san_domenico/LEGGIMI.md`) |
| Santa Maria di Leuca | Basilica De Finibus Terrae | `leuca_basilica` | in gioco | dicembre 2026; non ancora visto in gioco; corpo dietro e portici del convento semplificati; il 23/12/2026 tolti colonna e muretto ad archi, ora luoghi a parte (il `.blend` va rifatto sul PC con `Modelli/citta_salento.py`) |
| Santa Maria di Leuca | Colonna della Madonna, sul piazzale | `leuca_colonna` | in gioco | nuovo, 23/12/2026, senza Blender (`Tools/modelli/leuca_monumenti.py`): piedistallo con gli stemmi, fusto a rocchi, capitello, Madonna di marmo; 11.938 triangoli; retro stimato (vedi `Tools/sorgenti/leuca_monumenti/LEGGIMI.md`); non ancora visto in gioco |
| Santa Maria di Leuca | Portico del piazzale | `leuca_porticato` | in gioco | nuovo, 23/12/2026, stesso script: 14 archi dritti e 8 in curva, si passa sotto; 12.524 triangoli; stemmi stimati; non ancora visto in gioco |
| Santa Maria di Leuca | Croce del Redentore (1901) | `leuca_croce_1901` | in gioco | nuovo, 23/12/2026, stesso script: tronco di piramide con le quattro iscrizioni e la croce di pietra; 842 triangoli; non ancora visto in gioco |
| Santa Maria di Leuca | Croce Pietrina | `leuca_croce_pietrina` | in gioco | nuovo, 23/12/2026, stesso script: pilastro ottagonale consumato con la croce di ferro; 1.318 triangoli; non ancora visto in gioco |
| Santa Maria di Leuca | Colonna romana della cascata | `leuca_colonna_romana` | in gioco | nuovo, 23/12/2026, stesso script; 5.948 triangoli; capitello e piedistallo in parte stimati; non ancora visto in gioco |
| Lecce | Palazzo dei Celestini | `lecce_celestini` | in gioco | dicembre 2026 |
| Lecce | Piazza Duomo | `lecce_duomo` | in gioco | dicembre 2026 |
| Otranto | Cattedrale | `otranto_cattedrale` | in gioco | dicembre 2026 |
| Porto Cesareo | Torre Cesarea | `portocesareo_torre` | in gioco | dicembre 2026 |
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
| Tricase | Quercia Vallonea, detta dei Cento Cavalieri | `tricase_quercia` | scritto, da provare in gioco | 22/12/2026; al suo posto vero, sulla strada per il mare (prima era in mezzo alle case). Chioma di 32 m con la pianta delle ortofoto, tronco di 4,25 m di giro, rami veri sotto, recinto di muretti a secco, slargo per l'auto e tabella: 17.800 triangoli. Fatta su una foto sola da terra: lato ovest e disegno dei rami stimati (`Tools/sorgenti/tricase_quercia`). `Tools/modelli/tricase_quercia.py` scrive anche la riga del luogo in `world.json` |
| Tuglie | Chiesa Madre di Maria SS. Annunziata, torre dell'orologio, canonica e campanile | `tuglie_chiesa_madre` | scritto, da provare in gioco | nuovo, 22/12/2026: facciata a due ordini con le volute, torre del 1884 coi due quadranti, sagrato rialzato con scale e balaustra, canonica ocra, campanile del 1831, vasche e dissuasori della piazza; 61.363 triangoli (15.579 da lontano). Misurata su due foto e controllata con la Carta Tecnica e l'ortofoto; stimati retro e fianco destro (vedi `Tools/sorgenti/tuglie_chiesa_madre/LEGGIMI.md`) |
| Tuglie | Monumento ai Caduti di Piazza Garibaldi | `tuglie_monumento_caduti` | scritto, da provare in gioco | nuovo, 22/12/2026: stele con stella e fiamma, lapide senza nomi, figura di bronzo con la palma, aiuola fiorita; 15.058 triangoli (1.638 da lontano); stimati fianchi e retro |
| Tuglie | Lato alto di Piazza Garibaldi: scalinata, muro ad archi, muretti della strada alta | `tuglie_terrazza` | scritto, da provare in gioco | nuovo, 22/12/2026: scalinata a due rampe e cordonata che sale di 5,7 m, muro con cinque porte ad arco, parapetti, lampade e vasi; 7.704 triangoli (2.282 da lontano). Pianta e quote dalla Carta Tecnica, alzati dalle foto (vedi `Tools/sorgenti/tuglie_chiesa_madre/LEGGIMI.md`) |
| Stazioni | Automotrice | `treno` | in gioco | dicembre 2026; modello di pasticcia (Sketchfab, CC-BY 4.0) ridipinto celeste e bianco, script `Modelli/treno.py` |
| Galatina | Aeroporto militare: cinque hangar veri più quello lungo a tettoia, torre di controllo, ricoveri dei jet, altana, corpo di guardia, portale d'ingresso, sbarra, radar, serbatoio a scacchi, torre faro, manica a vento, camion, jersey, cartelli, monumento | `aer_*` (21, in `Props/`) | scritto, da provare in gioco | 22/12/2026; `Tools/modelli/aeroporto.py`, senza Blender. Piante vere (OpenStreetMap), alzati e colori stimati, monumento e stemma inventati (vedi `Tools/sorgenti/aeroporto/LEGGIMI.md`); il resto della base lo costruisce `World/Aeroporto.cs` da `aeroporto.json` |

## Veicoli

L'elenco completo, con fonti e licenze, è in `Modelli/veicoli_esterni/LEGGIMI.md` e `Modelli/veicoli_esterni.json`. Qui gli ultimi.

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
| 600 | Ape 50 | da provare in Unity | dicembre 2026, nostra (`Modelli/officina/ape50.py`), dal disegno; tolte le sbarrette nere sui vetri; ruote senza buchi e guarnizioni dei vetri intere |
| `aer_jet` | Maccarruni M-33 (jet da addestramento) | da provare in Unity | 22/12/2026, nostro (`Tools/modelli/aeroporto.py`): inventato, nello stile degli addestratori italiani, misure tipiche della categoria; carrello a parte (`aer_jet_carrello`) e paracadute (`aer_paracadute`); due cannoni in gondola sotto le ali (`gondole()`). Lo guida `Core/Aereo.cs`, spara `Core/Cannone.cs` |
| tutte le auto (43) | Sportelli davanti | da provare in Unity | rifatti a dicembre 2026 sulla fessura vera, con spessore, battuta e cerniera (`Modelli/sportelli.py`); prima mancavano su 400, 403, 422, 423 e 588. Lo scooter 462 non ne ha |

## Da fare

Idee, in ordine sparso: sono proposte, non decisioni. I paesi segnati "nessun modello" oggi hanno solo
edifici generici.

| Paese | Luogo proposto | Note |
|---|---|---|
| Lecce, Casarano, Soleto, Galatone e altri sei paesi | Monumenti ai caduti | posto giusto ma modello generico: elenco, foto e ordine in `.claude/skills/salento-monumenti-statue/da-fare.md` |
| Gallipoli | Fontana Greca, lato nord del 1765 | serve una foto dritta di quel lato |
| Otranto | Castello: rifare senza foto incollate | solo se l'utente lo chiede |
| Galatina | Santa Caterina: rifare la facciata senza foto incollate | solo se l'utente lo chiede |
| Santa Maria di Leuca | Cascata monumentale e scalinata | sotto il faro e la basilica |
| Maglie | Piazza Aldo Moro con il monumento | nessun modello |
| Casarano | Chiesa di Santa Maria della Croce (Casaranello) | nessun modello |
| Ugento | Castello | nessun modello |
| Noha | Torre dell'orologio e Casiceddhre | nessun modello |
| Cutrofiano | da scegliere | nessun modello |
| Sogliano Cavour | da scegliere | nessun modello |
| Corsano | da scegliere | nessun modello |
| San Cataldo | Faro e molo di Adriano | nessun modello; controllare prima che non sia nell'altra PR |
