---
name: salento-dialetto
description: Scrivere o correggere battute in dialetto salentino per GTA-Galatina (dialoghi delle missioni, radio, passanti, titoli, scritte), distinguendo Galatina, Lecce, Grecìa, Gallipoli e gli altri paesi, con il Vocabolario di Rohlfs, il Dizionario leccese di Garrisi, i dizionari griko di Castrignano e Rize Grike e il controllo automatico Tools/controlla_dialetto.py. Usala ogni volta che c'è da scrivere, tradurre o controllare del dialetto, o quando l'utente chiede "in dialetto", "in salentino", "come si dice".
---

# Dialetto salentino

Il gioco parla il salentino **del paese di chi parla**. La base è Galatina (la storia parte da lì).
L'utente è di zona e conosce il dialetto: **quando non sei sicuro di una parola o di una coniugazione, chiediglielo**
(raccogli i dubbi in un'unica domanda) invece di inventare. Le sue risposte vanno nel file giusto (vedi sotto) cambiando il segno **?** in **✔**.

## File della skill (leggi solo quello che serve)

| File | Quando aprirlo |
|---|---|
| `SKILL.md` (questo) | sempre: regole d'oro, esempi, come si lavora, zone, grafia |
| `grammatica.md` | per coniugare un verbo, articoli, pronomi, imperativi, futuro e passato a Galatina |
| `situazioni.md` | per scrivere saluti, ordini, liti, telefonate, battute dei passanti |
| `parolacce.md` | per insulti, minacce, imprecazioni (stile volgare e diretto, mai bestemmie) |
| `lessico.md` | forme confermate dall'utente, modi di dire approvati/bocciati, toponimi, parole da evitare |

**Frasi dei passanti**: stanno in `Assets/Salento/Resources/Salento/frasi_salento.json`, una lista per situazione
(`chiacchiere`, `sera`, `scirocco`, `pioggia`, `panico`, `autoVicina`, `urtato`, `ricercato`, `autoLusso`); le sceglie
`Core/SalentoChatter.cs`. Sono solo testo, senza campo `it`, e il fumetto ne tiene circa 70 caratteri. I passanti non hanno
un paese: scrivile in galatinese. Il controllo automatico le tratta come zona "altro", quindi il suo "0 errori" su di loro
non copre le regole di Galatina: rileggile a mano. Una situazione nuova chiede codice (skill `salento-unity`).

Segni nei file: **✔** confermato dall'utente · **R** Rohlfs/Garrisi · **?** bozza: non darla per buona, chiedila.

## Regole d'oro (errori già corretti dall'utente: non rifarli)

1. **Chi parla dialetto**: i **carabinieri parlano sempre italiano**, anche Ninetta e gli speaker in italiano. **Uccio metà e metà**: dialetto con famiglia, amici, anziani e gente del paese, quando si arrabbia o si commuove; italiano con forestieri, Ninetta, Marra e carabinieri. Il dialetto segue il **paese del personaggio** (zona in `VOCE` di `Tools/genera_copione.py` e in `Docs/Salento/VOCI.md`), non il luogo della missione.
2. **Grafia**: il suono retroflesso è sempre **ddhr** (*beddhru, quiddhri, n'addhra*), mai *ddh*.
3. **Galatina ≠ Lecce**: Galatina *iu, cchiùi, de, j* (*pija, fiju, oju, meju*), nessuno = *ciuvieddhri*; Lecce *ièu, cchiù, te, gghi* (*pigghia, fìgghiu*), nessuno = *nisciunu*; Gallipoli *ciujeddhri*.
4. **Parole fisse**: parlare = *cuntare*; correre/scappare = *fuscire* (*Fusci!*); aspettare = *spettare*; vomitare = *fummacare*; oggi = *osci*; soldi = *sordi*; dappertutto = *a tutte vande*; di nuovo = *ntorna* alternato a *n'addhra fiata*; vergognarsi = *scornare*; fretta = *pressa* (*tegnu pressa*).
5. **Mena** spesso, nei due sensi "sbrigati" (*Mena, fusci!*) e "ma dai!" (*Mena, Uccio!*); non vuol dire "dare".
6. **Parenti col possessivo attaccato**: *sìrama / sìrata / sìrasa* (padre), *zìuma, fràtuta, marìtusa, mujèrama, fìjuma*; madre: *màtrima, màmmata, màmmasa* (basso Salento *màuma / mama*). Mai *lu patre tou*.
7. **Santi**: *Santu Paulu, Santu Pietru* (mai *San* nel dialetto; nei nomi ufficiali di vie e piazze resta *San*).
8. **Niente italianismi**: una parola in **-o** in una battuta dialettale è quasi sempre sbagliata (*quadernu, eranu, propriu, ziu*); eccezioni *no, mo'*, nomi propri, citazioni tra «».
9. **Modi di dire veri** al posto delle traduzioni parola per parola, ma solo quelli approvati (`lessico.md`), senza ripeterli troppo; *ucca de furnu* è riservato a un futuro personaggio obeso.
10. **Rispetto**: niente bestemmie, tradizioni e santi mai presi in giro; niente persone reali né marchi veri (parodie: Birra Ruffo, Banca Impopolare Pugliese).

## Esempi: prima → dopo (correzioni vere dell'utente)

| Prima (sbagliato) | Dopo (giusto) | Perché |
|---|---|---|
| *Nu parlare, curri!* | *Nu cuntare, fusci!* | parlare = cuntare, correre = fuscire |
| *Aggiu aspettatu tre anni* | *Aggiu spettatu tre anni* | aspettare = spettare |
| *Lu patre tou* / *mamma toa* | *Sìrata* / *Màmmata* | possessivo attaccato ai parenti |
| *Ieu ogghiu la controra* (galatinese) | *Iu oju la controra* | *ieu, gghi* sono leccesi |
| *Nisciunu lu sape* (galatinese) | *Ciuvieddhri lu sape* | nessuno a Galatina |
| *Beddhu stu quaderno* | *Beddhru stu quadernu* | sempre ddhr; -o finale = italianismo |
| *Di nuovo tie?* / *n'atra fiata* | *Ntorna tie?* / *n'addhra fiata* | |
| *San Paulu ne iuta* | *Santu Paulu ne iuta* | santi con *Santu* |
| *Sembri nu pasticciottu* | *Pari carne a la pignata* | immagine vera del posto, non il cliché |
| Maresciallo: *Ce faci quai?* | Maresciallo: *Che fai qui?* | i carabinieri parlano italiano |

## Come si lavora

1. Scrivi la battuta (con la traduzione nel campo `it`, vedi la skill salento-missioni) controllando le parole dubbie con Rohlfs/Garrisi.
2. Controlla in automatico, poi valida e rigenera il copione:
   ```bash
   python3 Tools/controlla_dialetto.py -a     # regole d'oro su missioni e passanti: 0 errori; gli avvisi guardali uno a uno
   python3 Tools/validate_salento.py           # 0 errori
   python3 Tools/genera_copione.py
   ```
   Sul PC dell'utente non c'è Python di sistema: lì si lanciano con Blender, es.
   `"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/controlla_dialetto.py -- -a`.
   Il controllo legge le battute con `it` diverso dal testo (cioè in dialetto). La radio (`SalentoRadio*.cs`) e il copione non li controlla: lì guarda a occhio con le regole d'oro.
3. **Elenca all'utente le forme di cui non sei sicuro** (e quelle segnate **?** che hai usato); quando risponde aggiorna il file giusto (**?** → **✔**, o la forma corretta) e, se la regola si può controllare a macchina, aggiungila a `Tools/controlla_dialetto.py`.

## Fonti

Usa **Rohlfs** come fonte principale per **lessico, varianti per singolo paese, voci grike, traduzione italiano → salentino e toponimi/nomignoli**; usa **Garrisi** per **coniugazioni verbali complete e modi di dire leccesi**.

1. **Gerhard Rohlfs, *Vocabolario dei dialetti salentini (Terra d'Otranto)*** (Bayerische Akademie der Wissenschaften, Monaco 1956–1961, 3 voll., Open Access CC BY 4.0 su `publikationen.badw.de`).
   Copre 100 comuni della provincia di Lecce (più Brindisi e Taranto), i termini **griko** (marcati `•`), il **Repertorio italiano-salentino** (Vol. 3) e l'**Indice dei comuni, abitanti e nomignoli** (Vol. 3).
   Cercaci con lo strumento del repo (estrae via HTTP Range solo il testo OCR in `%TEMP%/rohlfs`, senza scaricare gli 1,1 GB di immagini e senza copiare i volumi nel repo):
   ```bash
   python3 Tools/rohlfs.py pijare spettare cautu              # lemmi salentini e varianti (accetta "ddh")
   python3 Tools/rohlfs.py -p galatina carusu scasciare       # filtra per paese (nome, sigla o zona: zona-galatina, grecia, sud...)
   python3 Tools/rohlfs.py -it caldo rompere altrimenti       # italiano -> salentino (Repertorio Vol. 3 + definizioni)
   python3 Tools/rohlfs.py -comune Galatina Gallipoli Lecce   # nomi dialettali, abitanti e nomignoli (Vol. 3)
   python3 Tools/rohlfs.py -griko pane mare                   # voci grike (marcate con •)
   python3 Tools/rohlfs.py --sync                             # opzionale: pre-scarica in cache tutti e 3 i volumi
   ```
   *(Su Windows al posto di `python3` usa il Python di Blender: `"/c/Program Files/Blender Foundation/Blender 4.4/4.4/python/bin/python.exe"`, oppure `"$B" -b --python Tools/rohlfs.py -- ...`.)*
   - **Come leggere le sigle di Rohlfs**: `L` = prov. di Lecce, `B` = Brindisi, `T` = Taranto, `BLT` = tutte e tre. Le **sigle in minuscolo** (`ga`, `gp`, `ml`, `ot`) sono inchieste dirette sul campo; i **numeri** (`L 3`, `L 6`, `L 24`) sono fonti scritte (es. `L 3` = Gorgoni, oriundo di Galatina; `L 6` = Manno, S. Cesario/leccese; `L 24` = pesci di Gallipoli).
   - **Nota sull'OCR dei PDF BAdW**: nei risultati possono comparire dieresi al posto degli accenti (`ä/ö/ü` per `à/ò/ù`) o qualche carattere sporco; `rohlfs.py` li normalizza in ricerca, ma quando riporti una parola nelle battute convertila sempre nella **grafia del gioco** qui sotto.
2. **Antonio Garrisi, *Dizionario leccese-italiano*** (Capone, 1990), testo integrale su `antoniogarrisiopere.it`.
   È il dialetto **di Lecce**, prezioso soprattutto perché le voci dei verbi riportano la **coniugazione completa** (pres., impf., p. rem., cong., pp.) e molti proverbi/esempi:
   ```bash
   B="/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"
   "$B" -b --python Tools/garrisi.py -- pigghiare spettare     # voci che iniziano così (accetta "ddh")
   "$B" -b --python Tools/garrisi.py -- -it Vendere Rompere    # voci il cui significato è quello
   ```
   Il dizionario di Garrisi è un'opera protetta: **non copiarlo nel repo**, cita solo le forme che usi.
3. **Griko (Grecìa salentina)**: due dizionari in rete, cercati insieme da `Tools/griko.py` (non stanno nel repo: nessuna licenza, cita solo le parole che usi):
   - **C** = *Dizionario griko-italiano* del Comune di Castrignano dei Greci (`castrignanodeigreci.it`), circa 2100 voci con la categoria grammaticale;
   - **R** = *Vocabolario* di Rize Grike (`rizegrike.com/vocabolario.php`), con frasi d'esempio e fonti (Rohlfs, Cassoni).
   ```bash
   "$B" -b --python Tools/griko.py -- thàlassa agàpi       # griko -> italiano (voci che iniziano così)
   "$B" -b --python Tools/griko.py -- -it mare amore       # italiano -> griko
   ```
   Il griko è greco, non salentino romanzo: usalo solo per chi è della Grecìa (Corigliano, Martano, Calimera, Castrignano) e solo per colore
   (saluti, esclamazioni, nomi di cose), con la traduzione `it`; incrocia con `rohlfs.py -griko` e nel dubbio chiedi all'utente.
4. **Wikipedia italiana**: "Dialetti salentini", "Dialetto leccese", "Galatina" (sezione Dialetto). Fonte delle differenze areali riassunte qui sotto.
5. **L'utente** per Galatina e per tutto quello che le fonti non dicono (o dove differiscono dall'uso vivo).

## Zone (chi parla come)

| Zona | Paesi del gioco | Sigle Rohlfs (`L ...`) | Tratti |
|---|---|---|---|
| **Galatina** (centrale, con tratti meridionali) | Galatina, Noha, Sogliano, Soleto, Cutrofiano, Galatone | `ga`, `n`, `so`, `sl`, `cu` (`L 18`), `g` (`L 30`), `L 3` (Gorgoni) | *de* per "di"; **j** dove Lecce ha *gghi* (*fiju, pija, buttije, oju, meju, Sujanu, Maje*); *quai* "qui"; **-nd- e -mb- restano** (*quandu, mundu*); pronome dopo *sta*: **"sta me dole"**; *susu* "sopra"; *fòcu* più che *fuècu*; *ve* "vi" |
| **Lecce** (centrale) — Garrisi | Lecce, Cavallino, Lizzanello | `l`, `cv` (`L 21`), `li`, `ce` (`L 6`), `L 1, 7, 33` | *te* per "di" (*te lu nonnu, te Turinu*); **gghi** (*fìgghiu, pigghiare, ògghiu*); *cquài* "qui"; *ièu* "io"; *nnu / nna* "un / una"; pronome prima di *sta*: **"me sta dole"**; *bu* "vi" (*spustatibu*); *osçe* "oggi"; *-mb-* > *-mm-* |
| **Grecìa** (centrale con influsso greco) | Soleto, Martano, Corigliano, Melpignano, Cutrofiano, Zollino | `sl`, `ma`, `co`, `mp`, `cu`, `z`, `cl` (`L 15`), `st`, `cs` (griko: `•`) | come Galatina, e **passato remoto anche per cose appena successe** (*osci scìu a mmare* "oggi è andato al mare"); lessico griko dove serve colore (`griko.py`, `rohlfs.py -griko`) |
| **Arneo / nord-ovest** | Copertino, Nardò, Porto Cesareo | `cp`, `na` (`L 9, 29`), `lv`, `vg` | articolo *li* anche al femminile plurale, *tune* "tu" (Copertino), *mève / tève* (Nardò, Galatone) |
| **Meridionale** | Gallipoli, Maglie, Otranto, Tricase, Leuca, Ugento, Castro | `gp` (`L 24, 27, 34`), `ml` (`L 10`), `ot` (`L 26`), `tr`, `leu`, `u` (NB: `ug` = Uggiano), `cr` | vocali più chiuse, poca metafonia; Gallipoli ha *ḍḍr* (*Caddhripuli*); nel Capo/Galatone spesso *còtu* per "caldo", e in alcuni paesi del Capo (Tricase, Alessano) *dd* < *ll* perde la cacuminalità (Rohlfs Vol. 1 p. 8) |

Tratti comuni a tutto il Salento (Rohlfs + Wikipedia):
- niente futuro: *sta + presente* (*crai sta bau fore*) o *aggiu + infinito* (*aggiu scire*), o presente semplice con avverbio (*lu fazzu crai*, Rohlfs);
- dopo "volere" e verbi di volontà, **cu + indicativo** invece dell'infinito (*ògghiu cu bau* "voglio andare"), altrimenti *ca* (*pensu ca egnu*, *sàcciu ca nu bbène*); l'infinito resta solo dopo "potere" (*pozzu scire*);
- tempi progressivi con *sta*: *sta fazzu* "sto facendo", *sta facìa* "stavo facendo";
- possessivo dopo il nome o attaccato (*lu cane meu*, *fràtuta* "tuo fratello", *zìuta* "tuo zio");
- complemento oggetto personale spesso introdotto da *a* (*quannu me vide a mmie*, Rohlfs Vol. 1 `a³`);
- -d- tra vocali diventa -t- (*pete* "piede", *strata* "strada"); spesso *meju / megghiu* per "migliore".

## Grafia del gioco

- Il suono retroflesso (Garrisi: **ḍḍ**, Rohlfs: **ḍḍ / dd**) si scrive sempre **ddhr** (utente, dic 2026: *ddh* e *ddhr* sono lo stesso suono, usare solo *ddhr*): *beddhru, quiddhri, iddhru, tamburrieddhri, Caddhripuli, ciuvieddhri, n'addhra*.
- *sç* di Garrisi (*sçire, osçe*) / *šc* di Rohlfs si scrive **sc** (*scire, osce / osci*) nelle battute di Galatina e dei paesi.
- Nelle voci di Rohlfs, *sc* senza segno diacritico vale talvolta la *c* dolce toscana (*pasce* "pace"), *z* / *ẓ* distinguono sorda/sonora e *b-* iniziale si rafforza (*bbeddhru*): adatta sempre alla grafia leggibile del gioco.
- Accenti solo dove servono a leggere (*fìgghiu, fatìa, ìndere*); apostrofo per le forme tronche (*su', mo', pe'*).
- Raddoppio dopo *nu, cu, a, e* come lo scrivono Garrisi e Rohlfs (*nu ppote, cu mme, a ccasa*) nelle battute di Lecce; a Galatina più leggero, segui gli esempi dell'utente.
