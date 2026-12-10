---
name: salento-dialetto
description: Scrivere o correggere battute in dialetto salentino per GTA-Galatina (dialoghi delle missioni, titoli, nomi, scritte), distinguendo Galatina, Lecce, Grecìa e gli altri paesi, con il Vocabolario dei dialetti salentini di Gerhard Rohlfs (tutta la Terra d'Otranto + griko + repertorio italiano-salentino) e il Dizionario leccese-italiano di Antonio Garrisi. Usala ogni volta che c'è da scrivere, tradurre o controllare del dialetto, o quando l'utente chiede "in dialetto", "in salentino", "come si dice".
---

# Dialetto salentino

Il gioco parla il salentino **del paese dove sta il personaggio**. La base è Galatina (la storia parte da lì).
L'utente è di zona e conosce il dialetto: **quando non sei sicuro di una parola o di una coniugazione, chiediglielo**
(raccogli i dubbi in un'unica domanda) invece di inventare. Le sue risposte vanno aggiunte in fondo a questo file.

## Fonti

Usa **Rohlfs** come fonte principale per **lessico, varianti per singolo paese, voci grike, traduzione italiano → salentino e toponimi/nomignoli**; usa **Garrisi** per **coniugazioni verbali complete e modi di dire leccesi**.

1. **Gerhard Rohlfs, *Vocabolario dei dialetti salentini (Terra d'Otranto)*** (Bayerische Akademie der Wissenschaften, Monaco 1956–1961, 3 voll., Open Access CC BY 4.0 su `publikationen.badw.de`).
   Copre 100 comuni della provincia di Lecce (più Brindisi e Taranto), i termini **griko** (marcati `•`), il **Repertorio italiano-salentino** (Vol. 3) e l'**Indice dei comuni, abitanti e nomignoli** (Vol. 3).
   Cercaci con lo strumento del repo (estrae via HTTP Range solo il testo OCR in `%TEMP%/rohlfs`, senza scaricare gli 1,1 GB di immagini e senza copiare i volumi nel repo):
   ```bash
   PY="/c/Program Files/Blender Foundation/Blender 4.4/4.4/python/bin/python.exe"
   "$PY" Tools/rohlfs.py pijare spettare cautu              # lemmi salentini e varianti (accetta "ddh")
   "$PY" Tools/rohlfs.py -p galatina carusu scasciare       # filtra per paese (nome, sigla o zona: zona-galatina, grecia, sud...)
   "$PY" Tools/rohlfs.py -it caldo rompere altrimenti       # italiano -> salentino (Repertorio Vol. 3 + definizioni)
   "$PY" Tools/rohlfs.py -comune Galatina Gallipoli Lecce   # nomi dialettali, abitanti e nomignoli (Vol. 3)
   "$PY" Tools/rohlfs.py -griko pane mare                   # voci grike (marcate con •)
   "$PY" Tools/rohlfs.py --sync                             # opzionale: pre-scarica in cache tutti e 3 i volumi
   ```
   *(Funziona anche tramite `"$B" -b --python Tools/rohlfs.py -- ...` come `garrisi.py`.)*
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
3. **Wikipedia italiana**: "Dialetti salentini", "Dialetto leccese", "Galatina" (sezione Dialetto). Fonte delle differenze areali riassunte qui sotto.
4. **L'utente** per Galatina e per tutto quello che le fonti non dicono (o dove differiscono dall'uso vivo).

## Zone (chi parla come)

| Zona | Paesi del gioco | Sigle Rohlfs (`L ...`) | Tratti |
|---|---|---|---|
| **Galatina** (centrale, con tratti meridionali) | Galatina, Noha, Sogliano, Soleto, Cutrofiano, Galatone | `ga`, `n`, `so`, `sl`, `cu` (`L 18`), `g` (`L 30`), `L 3` (Gorgoni) | *de* per "di"; **j** dove Lecce ha *gghi* (*fiju, pija, buttije, oju, meju, Sujanu, Maje*); *quai* "qui"; **-nd- e -mb- restano** (*quandu, mundu*); pronome dopo *sta*: **"sta me dole"**; *susu* "sopra"; *fòcu* più che *fuècu*; *ve* "vi" |
| **Lecce** (centrale) — Garrisi | Lecce, Cavallino, Lizzanello | `l`, `cv` (`L 21`), `li`, `ce` (`L 6`), `L 1, 7, 33` | *te* per "di" (*te lu nonnu, te Turinu*); **gghi** (*fìgghiu, pigghiare, ògghiu*); *cquài* "qui"; *ièu* "io"; *nnu / nna* "un / una"; pronome prima di *sta*: **"me sta dole"**; *bu* "vi" (*spustatibu*); *osçe* "oggi"; *-mb-* > *-mm-* |
| **Grecìa** (centrale con influsso greco) | Soleto, Martano, Corigliano, Melpignano, Cutrofiano, Zollino | `sl`, `ma`, `co`, `mp`, `cu`, `z`, `cl` (`L 15`), `st`, `cs` (griko: `•`) | come Galatina, e **passato remoto anche per cose appena successe** (*osci scìu a mmare* "oggi è andato al mare"); lessico griko dove serve colore (`rohlfs.py -griko`) |
| **Arneo / nord-ovest** | Copertino, Nardò, Porto Cesareo | `cp`, `na` (`L 9, 29`), `lv`, `vg` | articolo *li* anche al femminile plurale, *tune* "tu" (Copertino), *mève / tève* (Nardò, Galatone) |
| **Meridionale** | Gallipoli, Maglie, Otranto, Tricase, Leuca, Ugento, Castro | `gp` (`L 24, 27, 34`), `ml` (`L 10`), `ot` (`L 26`), `tr`, `leu`, `u` (NB: `ug` = Uggiano), `cr` | vocali più chiuse, poca metafonia; Gallipoli ha *ḍḍr* (*Caddhripuli*); nel Capo/Galatone spesso *còtu* per "caldo", e in alcuni paesi del Capo (Tricase, Alessano) *dd* < *ll* perde la cacuminalità (Rohlfs Vol. 1 p. 8) |

Tratti comuni a tutto il Salento (Rohlfs + Wikipedia):
- niente futuro: *sta + presente* (*crai sta bau fore*) o *aggiu + infinito* (*aggiu scire*), o presente semplice con avverbio (*lu fazzu crai*, Rohlfs);
- dopo "volere" e verbi di volontà, **cu + indicativo** invece dell'infinito (*ògghiu cu bau* "voglio andare"), altrimenti *ca* (*pensu ca egnu*, *sàcciu ca nu bbène*); l'infinito resta solo dopo "potere" (*pozzu scire*);
- tempi progressivi con *sta*: *sta fazzu* "sto facendo", *sta facìa* "stavo facendo";
- possessivo dopo il nome o attaccato (*lu cane meu*, *fràtuta* "tuo fratello", *zìuta* "tuo zio");
- complemento oggetto personale spesso introdotto da *a* (*quannu me vide a mmie*, Rohlfs Vol. 1 `a³`);
- -d- tra vocali diventa -t- (*pete* "piede", *strata* "strada"); spesso *meju / megghiu* per "migliore".

## Nomi dei paesi, abitanti e nomignoli (Rohlfs Vol. 1 e Vol. 3)

Utili per battute, insegne e prese in giro bonarie tra paesi (per gli altri comuni usa `rohlfs.py -comune <nome>`):
- **Galatina**: *Calatina / Sampietru* (griko *Aspèdro*) · abitanti *Sampetrani / sampitraru* · nomignolo *cuccuàsci*
- **Noha**: *Nòve* · **Soleto**: *Sulìtu* (confermato dall'utente; Rohlfs *Sulitu*) (*Sulitani*) · **Cutrofiano**: *Cutrufianu* (*Cutrufiani*)
- **Galatone**: *Galàtune* (*Galatunisi / galatunitu*) · **Copertino**: *Cupirtinu* (confermato dall'utente; Rohlfs *Cupertinu*) (*Cupertinisi*, nomignolo *macinnulari*)
- **Lecce**: *Lecce* (griko *Luppìu*) · *Leccese / Leccisu* · nomignolo *sona-campane*
- **Melpignano**: *Merpignanu* (griko *Lipignana*) · **Nardò**: *Nardò* (*Nardioti / Nardojani*)
- **Gallipoli**: *Caddhripuli* (Rohlfs: *Caddipuli*) · *Caddhripulinu* · nomignoli *ciucci, uttari*
- **Maglie**: *Maje* (*Majese*) · **Otranto**: *Òtruntu / Utràntu* (griko *Derentò*, *Utrantinu*)
- **Tricase**: *Tricase* (*Tricasinu*) · **Leuca**: *Lèuche* (*Leuchini*)

## Grafia del gioco

- Il suono retroflesso (Garrisi: **ḍḍ**, Rohlfs: **ḍḍ / dd**) si scrive sempre **ddhr** (utente, dic 2026: *ddh* e *ddhr* sono lo stesso suono, usare solo *ddhr*): *beddhru, quiddhri, iddhru, tamburrieddhri, Caddhripuli, ciuvieddhri, n'addhra*.
- *sç* di Garrisi (*sçire, osçe*) / *šc* di Rohlfs si scrive **sc** (*scire, osce / osci*) nelle battute di Galatina e dei paesi.
- Nelle voci di Rohlfs, *sc* senza segno diacritico vale talvolta la *c* dolce toscana (*pasce* "pace"), *z* / *ẓ* distinguono sorda/sonora e *b-* iniziale si rafforza (*bbeddhru*): adatta sempre alla grafia leggibile del gioco.
- Accenti solo dove servono a leggere (*fìgghiu, fatìa, ìndere*); apostrofo per le forme tronche (*su', mo', pe'*).
- Raddoppio dopo *nu, cu, a, e* come lo scrivono Garrisi e Rohlfs (*nu ppote, cu mme, a ccasa*) nelle battute di Lecce; a Galatina più leggero, segui gli esempi dell'utente.

## Verbi

Da Garrisi (Lecce) integrato con Rohlfs (varianti di paese; a Galatina cambiano *gghi* > *j*):
| Italiano | Infinito | Presente | Altro |
|---|---|---|---|
| essere | èssere | suntu (su'), sinti (si'), ete (è), simu, siti, suntu (su') | |
| avere | aìre | àggiu, ài, ae (à), [a]ìmu, [a]ìti, ànu | p. rem. ibbi, ibbe; pp. aùtu (come verbo pieno si usa *tenire*) |
| volere | ulìre | ògghiu (Galatina *oju*), uèi, ole, ulimu, uliti, òlenu | negativo *nu mbògghiu, nu mbole*; cong. ògghia |
| potere | putìre | pozzu, pueti, pote (po'), putimu, putiti, pòtenu | |
| venire | enìre | egnu, ieni, ene, enimu, eniti, ènenu | imper. ieni |
| andare | sçire | au (bau), ai, ae, ... | *sçiamu* "andiamo" |
| fare | fare | fazzu, faci, face, facimu, faciti, fàcenu | impf. facìa; p. rem. fici, fice, fìcera |
| dire | dire | dicu, ... decimu | impf. decìa; p. rem. dissi, disse; pp. dittu |
| tenere/avere | tenire | tegnu, tieni, tene, tenimu, ..., tènenu | |
| prendere | pigghiare (Gal. *pijare*) | pìgghiu (Gal. *piju*) | Rohlfs: *pijare* anche a `gp, nl, tr`; pp. *pigghiatu* (Gal. *pijatu*) |
| aspettare | spettare | spettu, spietti, spetta, spettamu | Rohlfs: *ci sta spetti?* "chi aspetti?" |
| vedere | ìtere / vitire | ìsçiu / visciu, iti, ite, etimu, etiti, ìtenu | Galatina: **vidire**, *vidi quai*; Rohlfs: *visciu* a `cu, ml, ot, ar` |
| sapere | sapìre | sàcciu, sai, sape, sapimu, sapiti, sàpenu | |
| credere | crìtere | crìsçiu, criti, crite | Rohlfs: *no ccrisciu* (`cu`) |
| vendere | ìndere | indu, ..., endimu | imper. indi |
| chiudere | chiùtere | chiùu, ..., chiutimu | pp. chiusu |
| servire | sèrvere | servu, siervi, serve, servimu | |
| battere (picchiare) | àttere | attu, attimu | "àttime" = picchiami, non "battimi in gara" |
| tornare | turnare | tornu, tuerni, torna, turnamu | |
| cominciare | ncignare | ncignu, ncignamu | |
| finire / smettere | spicciare | spìcciu | Rohlfs (`BLT`): *doppu spicciatu*; Galatina: *aggiu spicciatu* "ho smesso" |
| lavorare | fatiare | fatìu, fatìi, fatìa, fatiàmu, fatiàti, fatìanu | |
| imparare / insegnare | mparare | mparu, mparamu | |
| ricordare | rrecurdare | rrecordu, rrecuerdi, rrecorda | |
| arrivare | rriare | rriu, rrii, rria, rriamu, rriati, rrìanu | |
| salire | nchianare | nchianu | |
| comprare | ccattare | ccattu | |
| rubare | rrubbare | rrubbu | |
| lasciare | lassare | lassu | |
| guardare | tenire mente / mirare | | Galatina: *vidi quai* "guarda qua" |

Confermati dall'utente (Galatina):
- **rompere** *rumpire* (Rohlfs: *rùmpere / rumpire*, pp. *ruttu*): "Nu la rumpire!"
- **sentire** *sientire*: "Allora sienti:", "Sienti?"
- **scegliere** *scocchiare* (Rohlfs: *scucchiare / scocchiare*): "Mesciu Pascali sape scocchiare"
- **smettere** *spicciare*: "ma poi aggiu spicciatu"
- **bruciare (in bocca)** *ardire* (Rohlfs: *àrdere / ardire*): "la crema te arde la lingua"
- **riempire** *inchire* (Rohlfs `L ga, ot`: *inchjire*): "la pineta se inchie de buttije"
- **benedire** *benadire*
- **dolere** *dulire*: "sta me dole la schiena"
- **vedere** *vidire*: "vidi quai"
- **rotto** *scasciatu / scasciata* (Garrisi/Rohlfs: *scasciare* "sfasciare, rompere"): "La vetrina è scasciata"
- **essere**: a Galatina *suntu*, scritto per intero (non *sunu*, non *su'*)
- **io**: *iu* a Galatina, *ièu* a Lecce
- **chiodo** *chiou*: "siccu comu nu chiou" va bene a Galatina
- **vogliono** *òlenu*
- **benedire**, congiuntivo: "cu te benadicanu"
- **parenti col possessivo attaccato** (confermato dall'utente, dic 2026; Rohlfs `ga` = Galatina): **-ma** "mio/mia", **-ta** "tuo/tua", **-sa** "suo/sua". Vale per tutti i parenti; non scrivere *lu patre tou*, *lu ziu tou*, *me sire*, *lu maritu meu*:
  - padre: *sìrama* "mio padre", *sìrata* "tuo padre", *sìrasa* "suo padre" (non *tàtuta*); con un nome si dice *lu sire de Scrascia*
  - zio: *zìuma*, *zìuta*, *zìusa*; fratello: *fràtuma*, *fràtuta*; marito: *marìtuma*, *marìtuta*, *marìtusa*; moglie: *mujèrama* (Galatina); figlio: *fìjuma*
  - **madre, eccezione** (confermato dall'utente, dic 2026): a Galatina *màtrima* "mia madre", **màmmata** "tua madre", **màmmasa** "sua madre"; nel basso Salento *màuma* o *mama* "mia madre". Rohlfs dà *màmmata* anche a Lecce; non usare *màtrita* (Sogliano) né *mamma toa*
- **pagare** *pacare*: "cu nu pacu" ("se non pago"), "comu se paca"
- confermati anche: *se scioca a briscula*, *stìa priparandu*, *me chiùdene*, *prufessionista / ingegneri*
- **di nuovo / un'altra volta** (utente, dic 2026): *ntorna* (Rohlfs: "di nuovo") e *n'addhra fiata* a Galatina (non *n'atra fiata*; anche *l'addhra fiata* "l'altra volta"). Alternale, non ripetere sempre la stessa
- **mena** (utente, dic 2026): usarlo spesso, in due sensi: "sbrigati/su" (*Mena, fusci!*) e "ma dai!" (*Mena, Uccio!*). Non vuol dire "dare"
- **dappertutto**: *a tutte vande* (utente; Rohlfs *vanna/vanda* "parte, lato")
- **modi di dire approvati dall'utente** (già nelle missioni, da non ripetere troppo): *tantu si longu, quantu si fessa*; *mìntite la facce intra lu furnu* (vergognati); *iu dicu fave e tie capisci piseddhri* (dico una cosa e capisci un'altra); *megghiu curnutu ca fessa: lu curnutu è curnutu a casa soa, lu fessa a tutte vande*; *a lu squajare de la nive pàrenu li strunzi*; *nu corpu a la utte e unu a lu tampagnu* (piede in due scarpe; non *na botta*); *maru comu na cìcora* (senza *marsalura*); *rimanere comu na zita mparata*. Approvati in un secondo giro (fonti: dizionariosalentino.wordpress.com, Wikipedia, blog; grafia adattata), da usare solo dove stanno bene: *tene la facce comu na cazzafitta* (bianco come l'intonaco); *capu de tròzzula* (testa vuota, volubile); *canusciutu comu lu sette de denari*; *lu tirchiu è comu lu puercu: è buenu dopu muertu*; *ucca de furnu* (mangione: **riservato a un futuro personaggio obeso**, non usarlo per altri); *ci lavi la capu a lu ciucciu nci perdi la lissìa e lu sapone*; *tàccaru* (pezzo di legno, persona insensibile); *pampasciune, babbu, ttuppatu* (stupido), *mazzaru* (tamarro); *bbascia l'ali!*; *cacarone* (fifone); *porcu binchiatu svota la pila* (l'ingrato; **svota**, non *spota*); *lu ciucciu porta la pagghia e lu ciucciu se la spagghia*; *mo' quannu ene lu tata te cunza!*; *ci t'à criatu!*; *oimmena!*; *lampu!* / *sangu!*; *sputa ca ncoddhra* (parli del diavolo); *scornu!* (*scornare* = vergognarsi); *curnutu, vattutu e cacciatu de casa*; *lu mare è na taula*. Bocciati: *veni pane ca te mangiu*, *lu purpu se coce cu l'acqua soa* e i proverbi generici
- **chi parla dialetto** (utente, dic 2026): **i carabinieri parlano sempre italiano** (Maresciallo Greco, pattuglie, anche se sono del posto). **Uccio metà e metà**: dialetto con famiglia, Gino, anziani e gente del paese, quando si arrabbia o si commuove; italiano con forestieri, turisti, Ninetta, Marra, carabinieri e per le battute "da torinese"
- **correre** *fuscire*: "Fusci!", "Ma fusci." — non *curri* (dic 2026)
- **parlare** *cuntare*: "Cuntamu de fatìa", "cunti troppu", "sta cunta de politica" — mai *parlare* nel dialetto (confermato dall'utente, dic 2026)
- **nessuno** *ciuvieddhri* a Galatina (Rohlfs Vol. 1 `ciuveddi`: *ciuvieddi* `L ga, so`; *ciuveddi* a Maglie, Leuca, Tricase, Alessano e altri paesi del Capo; *ciujeddi* a Gallipoli → nel gioco *ciujeddhri*, confermato dall'utente per Gallipoli). **nisciunu** si usa di più ad Aradeo: non usarlo nei paesi che dicono *ciuvieddhri*. È un pronome ("nessuno" persona): per "nessun graffio" usa *mancu nu graffiu*
- **nessuno a Lecce** (ricerca dic 2026, non ancora confermata dall'utente): Rohlfs attesta per il leccese (`L 6`) sia *nisciunu* sia *ceddi* (*ceddi* anche a Cavallino `L 21`, Nardò e altri; *cieddi* `L 11, 14, 16`); in rete, nei testi e proverbi leccesi (*Nisciunu nasce mparatu*) si trova solo *nisciunu*. Per i personaggi di Lecce (Scrascia, esattori, Carrozzo, Lu Scarpone) usa **nisciunu**; *ceddi* suona più antico/rurale

Forme entrate nelle missioni con la revisione del dialetto (dic 2026), da riusare uguali:
- **Galatina**: *cchiùi* "più" · *ncora* "ancora" · *noscia* "nostra" · *daveru* "davvero" · *ete* "è" (anche *è*) · *à dittu* "ha detto" · *ànu* "hanno" · *resta* "rimani" · *se rrecorda* · *ncigna* "comincia" · *rria* "arriva" · *egnu* "vengo" · *tegnu cunti* "ho conti" · *tènenu* · *inde* "vende" · *misi* "mesi" · *fatìa* "fatica/lavoro" · *piacìre* "favore" · *crai* "domani" · *osci* "oggi" (Lecce *osçe*) · *stasira* · *sordi* "soldi" · *pisce / pisci / piscaturi* · *rizzi* "ricci" · *oju* "olio" · *meju* "migliore" · *ulie* "olive" · *trappitu* "frantoio" · *menzadia* "mezzogiorno" · *strata* · *mundu* · *crita* "argilla/terracotta" · *capase, cutrubbi, pignate* (vasi) · *sape de mare* "sa di mare" · *se rùmpene* "si rompono" · *va chianu* "vai piano" · *fuscire* "scappare, correre" · *nchiana* "sali" · *intra* "dentro / in" · *fìcera* "fecero" · *restara* "restarono" · *dìcenu* · *sèrvenu* · *nci metti* "ci metti" · *de cchiùi* "in più" · *bònu* "bene" (pagano bene) · *frischi frischi*
- **Lecce** (Spada, esattori, Lu Scarpone): *te* "di" · *ièu* · *cce criti?* "che credi?" · *ccattatu* · *muerti* · *nc'aggiu fattu* · *pigghia* · *carusi, cquài!* · *crianza* · *me sta dole*
- **Toponimi nelle battute**: *Portu Sarvaggiu* · *Cupirtinu* · *Curiànu* (Corigliano) · *Sulìtu* · *Cutrufianu* · *Maje* · *Otrantu* · *Caddhripuli* · *Turinu* · *Guja* (la Guglia di Soleto)
- **Santi maschili: sempre *Santu*** (confermato dall'utente; Rohlfs: *Santu Pietru, Santu Vitu, Santu Lasi*): *Santu Paulu, Santu Pietru, Santu Giuseppe, Santu Catàudu*. Mai «San Paulu». Nelle battute in italiano e nei nomi ufficiali (Piazza San Pietro, Cappella di San Paolo, Via San Giuseppe) resta «San».
- Nomi propri in dialetto: *Cosimu, Pascali, Santu Paulu*; *zìuta* "tuo zio"; *bole / ole* "vuole".

## Parole da evitare (errori già fatti)

- *mieru* è il **vino** (Rohlfs: *mieru*, `L 1, 6, ml, na, so...`), non il "male": "ho mal di schiena" = *sta me dole la schiena*.
- *picciotti* è siciliano: i ragazzi sono *carusi* (Rohlfs `L ga, 3`: *carusu*) o *vagnuni / vagnoni* (Rohlfs `L 3`: *vagnòne*), **sempre con la v** (anche se Garrisi scrive *uagnuni*).
- "aspettare" non è *aspettare*: *spettare*.
- *àttere* è **picchiare**: "àttime" = "picchiami". Per "battimi (in gara)" usa *vinci tie*.
- niente *sennò*: per "altrimenti" usa *ci nu / ci noni / casenò* (Rohlfs Vol. 3) o *auramente* (Garrisi/Rohlfs).
- italianismi già corretti, da non rimettere: *sunu* (→ *suntu*), *cchiù* a Galatina (→ *cchiùi*), *pesce* (→ *pisce*), *soldi* (→ *sordi*), *scappare* (→ *fuscire*), *odora* (→ *sape de*), *vende* (→ *inde*), *arriva* (→ *rria*), *parlare* (→ *cuntare*), *comincia* (→ *ncigna*), *sali* (→ *nchiana*), *oggi* (→ *osci*), *favore* (→ *piacìre*), *Porto Selvaggio* (→ *Portu Sarvaggiu*), *terracotta* (→ *crita*), *vomitare* (→ *fummacare*: «fùmmacanu», confermato dall'utente per Galatina; Rohlfs: fommacare L 28, fummacare gp), *ballare* (→ *abballare*), *bruciare* (→ *àrdere*/*abbrusciare*), *cacciare via* (→ *mminare fore*), *contro* (→ *contru*), *serata* (→ *sirata*), *cartolina* (→ *cartulina*), *oro* (→ *oru*), *due* (→ *doi*), *la parlata* (→ *cunta comu...*).
- controllo rapido: in una battuta dialettale una parola che finisce in **-o** è quasi sempre un italianismo (il dialetto chiude in **-u**: *decoru*, *contru*, *oru*); eccezioni: *no*, *mo'*, nomi propri, parole tra «virgolette» citate in italiano.
- niente *caudu*: "caldo" è *cautu / cauti* (a Leuca/Galatone Rohlfs attesta anche *còtu*).

## Regole per le battute

- Ogni battuta in dialetto ha la traduzione nel campo `it` (vedi la skill salento-missioni).
- Il dialetto segue il **paese del personaggio**, non del luogo della missione: un leccese a Galatina parla leccese.
- Prima di usare una parola di un paese specifico (es. Gallipoli, Otranto, Maglie, Grecìa), controllala con `Tools/rohlfs.py -p <paese>` o `-it <parola>`.
- Battute brevi e naturali, parlate: meglio un modo di dire vero (cercalo negli esempi di Rohlfs e Garrisi) che una traduzione parola per parola dall'italiano.
- Dopo aver scritto o corretto: valida le missioni (skill salento-missioni) e **elenca all'utente le forme di cui non sei sicuro**.
