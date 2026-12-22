# Coerenza fra i modelli (devono sembrare dello stesso gioco)

Leggilo prima di fare una serie di modelli, quando importi un modello generato, o quando l'utente dice che qualcosa
"stona" o "non c'entra".

Un modello bello da solo ma di un altro stile è da rifare. La coerenza si controlla **per famiglia** (monumenti,
case e botteghe, arredi, veicoli, personaggi) contro un **modello di riferimento** già approvato dall'utente:
per i monumenti è `nardo_san_domenico` (dicembre 2026; prima era `galatina_chiesa_madre`); per le altre famiglie usa l'ultimo modello che l'utente ha approvato, e
se non ce n'è uno chiediglielo prima di farne una serie.

**Cosa resta uguale dentro una famiglia** (cambia solo il soggetto):

| Cosa | Regola |
|---|---|
| Colori | Solo da `kit.COLORS`. Prima di aggiungere una tinta controlla che non ce ne sia già una quasi uguale: i doppioni vicini sono il primo segno di deriva. |
| Grana delle texture | Pixel per metro costanti: lato della texture diviso i metri di `kit.TILE` (pietra 256 px su 4 m = 64 px/m). Una texture nuova deve stare vicino a quella dei materiali accanto, non quattro volte più fitta. |
| Quantità di dettaglio | Stessa misura minima dei particolari (cornici, infissi, modanature) della famiglia. Un tetto di triangoli non c'è (vedi `monumenti-da-foto.md`, punto 5), ma vanno spesi dove si vedono. Un modello generato arriva spesso molto più fitto degli altri: va semplificato, non accettato. |
| Luce nelle texture | Nessuna luce o ombra dipinta nel colore. I modelli generati (Meshy, Hunyuan, Tripo) hanno spesso riflessi dipinti che puntano in un'altra direzione rispetto al sole del gioco: vanno appiattiti. |
| Spigoli | Stesso trattamento per tutta la famiglia (spigoli vivi sugli edifici, smussi solo dove ci sono anche nel riferimento). |
| Proporzioni dei personaggi | Altezza reale, stesso rapporto testa/corpo e stesso spessore degli arti del riferimento. |
| Misure tecniche | Scala 1:1 applicata, base a `Z=0`, origine sul punto del luogo, stessi nomi (`_LOD0`, `_LOD1`, `_collider`, `Ruota0..3`). |

**Come si lavora per non derivare:**

- Per una serie (cinque balconi, tre pedoni) parti ogni volta dal riferimento, **non dall'ultimo fatto**: copiando la
  copia, lo stile scivola un po' a ogni passo.
- Una variabile per volta: se correggi i colori non toccare anche le forme nello stesso giro.
- Per i modelli generati tieni fissa la parte del prompt che descrive lo stile e cambia solo quella sul soggetto.
  Scrivi strumento, versione e prompt accanto al modello in `Docs/Salento/MODELLI_ELENCO.md` (o nel `LEGGIMI.md`
  della cartella), insieme a fonte e licenza: senza, non si può rifarne uno uguale.
- Un modello generato si controlla come uno fatto a mano: normali, facce interne, UV, materiali, pesi. Il render
  di anteprima dello strumento non dimostra niente di tutto questo.
- Se un modello è uscito diverso, torna al riferimento e rifai con un vincolo in più. Non continuare a ritoccare
  quello sbagliato finché "va bene": diventerebbe lui il nuovo riferimento per sbaglio.

**Foglio di confronto (obbligatorio per ogni modello nuovo o rifatto):** un solo render con il modello nuovo
**accanto al riferimento e a due vicini della stessa famiglia**, stessa scala, stesso sole, stessa camera, su fondo
neutro. Guardalo a tre distanze:

1. **Da gioco** (la distanza della camera in terza persona, immagine ridotta a 720 righe): si riconosce? stona?
2. **Da vicino**: spigoli, cuciture, grana delle texture a confronto con i vicini.
3. **Nel posto vero**: nella piazza o nella via dove andrà, con gli edifici attorno.

Segni di deriva da cercare: più colori o colori più saturi dei vicini, texture più nitide o più rumorose,
dettagli più piccoli, ombre dipinte, altezza dei piani diversa (4,3 m case storiche, 3,3 m recenti), personaggi con
testa o mani di un'altra taglia. Un modello che convince solo ingrandito non va bene per il gioco.
