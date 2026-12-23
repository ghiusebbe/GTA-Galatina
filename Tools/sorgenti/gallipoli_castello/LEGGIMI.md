# Castello di Gallipoli e Rivellino: fonti

Modello tutto di geometria (`gallipoli_castello()` in `Modelli/citta_salento.py`), senza foto proiettate.

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL): Castello Angioino, relazione 6344776 (contorno way 426643874,
  cortile way 426644117, Rivellino way 1372779248 con il suo recinto interno way 1373005547); ex mercato coperto
  way 1188923108; passaggio pedonale verso il portale way 1188923111.
- **Alzati**, foto di Wikimedia Commons (categoria "Castello di Gallipoli") usate solo come riferimento:
  - serie "105… 126 Castell de Gallipoli…" (facciata ovest, portale, torri di nord-est e nord-ovest, torrione
    poligonale dal Seno del Canneto, ex mercato), di Enric, CC BY-SA 4.0;
  - "Castello rivellino Gallipoli.JPG", di Chiocciolasud, CC BY-SA 3.0;
  - "Castello Angioino.jpg", di Sylva-ae, CC BY-SA 4.0;
  - "L07 880/881/882 Castello di Gallipoli.jpg", di Falk2, CC BY-SA 4.0;
  - "Gallipoli - Castello di Gallipoli - 2023-09-15 16-49-37 00x.jpg" (cortile), di Tommasopaiano, CC BY-SA 4.0.

Dalle foto: le due torri tonde a nord con scarpa, cordone, archetti pensili e parapetto; la bandiera sulla torre di
nord-est; le cortine di nord e di est con gli archetti; la cortina sud con la fila di finestre e il piano alto
arretrato; il torrione poligonale con due cordoni e l'erba sull'orlo; il portale a ovest con la scritta
"CASTELLO" e le ringhiere; il Rivellino staccato, con la testa tonda, gli archetti tutto intorno, l'erba e la casamatta
diroccata; il cortile intonacato col pozzo e le persiane verde-azzurro; l'ex mercato coperto color crema con arconi
vetrati sotto e finestre ad arco in riquadri sopra.

Plausibili (non misurati o non visti bene): le altezze (mura 14,4 m, torri 15,8 m, stimate dalle foto), numero e posizione di finestre, feritoie e troniere, le porte del cortile, i finestroni
murati del fronte ovest, il fronte di città dell'ex mercato (ripete il ritmo del lato visto in foto), l'arco del
passaggio, la casamatta (forma semplificata), i vasi.

Semplificazioni: niente interni nel castello; il mare
non è nel modello: mura, torri e banchina scendono fino a -3,6 m, sotto il mare del gioco (a -0,6 m); il mercato del pesce a nord resta un luogo a parte.

**Torrione, rifatto il 22/12/2026.** La prima versione aveva un prato in cima ed era 3 m troppo basso. Fonti: ortofoto della
Regione Puglia 2016, 2019 e 2023 (SIT Puglia) e Carta Tecnica Regionale 1:5.000, elemento 525122 (© Regione Puglia, CC BY 4.0).
- Dalla Carta Tecnica: terrazza a 14,7 m s.l.m. con la banchina a 1,9, cioè alla quota di quella del castello; la punta di
  nord del poligono, che in OSM è mozzata. Le stesse quote danno il Rivellino a 8,3-8,5 m e il suo interno a 3,0 m.
- Dalle ortofoto: terrazza di pietra senza erba, continua con quella del castello salvo un muretto; parapetto largo 4-5 m con
  ciuffi secchi e un cespuglio a sud; edificio a nord (circa 11 x 9 m e una parte più bassa di 11 x 6 m). Le tre foto sono
  riprese da angoli diversi: il punto che non si sposta è a terra, quello che si sposta di più è più alto.
- Stimati: pendenza del parapetto (da 12,2 a 14,4 m), altezza dell'edificio (17,6 e 16,2 m, dalle ombre), le sue finestre e la porta,
  l'intonaco dei muri.
- OSM qui è circa 5 m più a est delle ortofoto: il modello segue OSM, come il resto del paese.

**Rivellino, svuotato il 22/12/2026.** Prima era pieno d'erba fin quasi in cima e più alto di circa un metro e mezzo.
- Carta Tecnica: recinto a 3,0 m s.l.m., terrazza di ovest a 8,3, testa tonda a 8,5. Nel modello le quote sono scese di 1,5 m
  (1,5 / 6,8 / 7,0), così il dislivello con la terrazza del castello è quello vero.
- Recinto: way 1373005547 di OSM, con i muri di nord e di sud ingrossati a 3-3,4 m come nelle ortofoto.
- Ortofoto 2016, 2019 e 2023: terrazza di pietra a ovest col doppio parapetto e una casetta accanto al muretto, chiazze di cemento e di
  erba secca sul fondo, muro lungo e sottile in fondo a est (circa 11 m), più alto delle mura, palco basso davanti, casamatta dietro.
- Fu un cinema all'aperto: iris.poliba.it/handle/11589/192125 o 166463 (De Cadilhac, Rossi) e ilsonline.it/gallipoli/2.html. Per questo il muro
  in fondo è fatto come uno schermo: che lo fosse proprio quello è dedotto da forma e posizione.
- Ci si entrava da un ponte levatoio di legno: fondoambiente.it/luoghi/il-rivellino-di-gallipoli.
- Stimati: posizione e forma del portale e dell'androne, la scala nel recinto (serve per salire sulle mura), catene, riquadro bianco
  dello schermo, altezza di schermo (11 m), casetta e casamatta, uso della casetta, buche delle travi, posizione dei ciuffi.

Dettagli aggiunti dopo. Dalle foto: i cespugli di cappero sulle mura, la ringhiera attorno alla torre di nord-est, i
portali di travi e la passerella davanti al portale, la lingua d'erba al piede del Rivellino e la scultura del riccio
di mare lì accanto (forma semplificata), le barche e le reti sulla banchina del Seno del Canneto. Plausibili: numero,
colori e posizione di barche, reti, bitte, lampioni e panchine (panchine e lampioni sono arredi CC0 di Poly Haven),
le buche pontaie, i doccioni, i camini, la scala del cortile, le porte, i lumi e i dentelli dell'ex mercato.

**Due livelli, rifatti il 23/12/2026.** Prima piazza e banchina stavano alla stessa quota, in basso.
- Quote dal Database Topografico (© Regione Puglia - SIT Puglia, punti in `Tools/dbt_cache/gallipoli_quote.json`): piazza, portale e via
  dell'ex mercato alla quota della città vecchia; banchina del Seno del Canneto circa sette metri più sotto. Nel modello `GAL_PASSO`
  (6,1 m), `GAL_CORTILE` (5,85 m) e `GAL_BANCHINA` (-0,85 m), rispetto al punto del luogo.
- Dalle foto già elencate sopra: facciata ovest con gli arconi murati, le finestre chiuse e il portale nella sua cornice con la scritta; il
  tamburo della torre di nord-ovest, più alto; le facciate dell'ex mercato sulla via, sulla piazza e sulla banchina.
- La pianta dell'ex mercato a nord tocca la torre di nord-ovest, come nell'ortofoto 2023.
- Stimati: passo e misure degli arconi, finestre e cornici delle tre facciate dell'ex mercato, muretto e ringhiera della piazza.
- Semplificati: il fossato asciutto col ponticello davanti al portale è riempito; il sottopassaggio pedonale sotto la strada del ponte (OSM
  438413705) non c'è; nel cortile non si entra.
- Il terreno attorno è quello misurato (`"terrenoVero": true` in `world.json`): il gioco non lo spiana.
