# Voci dei personaggi

Come parla ogni personaggio, per scrivere dialoghi umani e coerenti. Vale per missioni, radio, battute di strada.
Il dialetto di ognuno segue la skill **salento-dialetto**; qui c'è il *carattere* della voce.

## Regole generali

1. **Niente spiegoni.** I personaggi non si dicono cose che sanno già. Le informazioni per il giocatore vanno negli
   obiettivi, nel riassunto del diario, nella radio, o le capisce da solo dalla scena dopo.
2. **Sottotesto.** La gente non dice quello che prova: lo zio cambia discorso, la nonna racconta altro, Ninu tace.
   La battuta migliore è spesso quella che risponde a una domanda diversa.
3. **Battute corte.** Una frase, spesso mezza. Puntini, «ca?», «e allora?», domande lasciate senza risposta.
4. **Chi scherza dipende dall'età.** Uccio e i giovani (Gino, Ninetta, l'esattore giovane, il corriere) sono i comici:
   battute, autoironia, paragoni moderni (call center, WhatsApp, LinkedIn, le Sud Est). Gli anziani (zio Cosimo,
   nonna Tetta, Mesciu Ninu, Padre Vito, Don Totò) scherzano poco: umorismo asciutto, da adulti, spesso amaro.
   Non fanno gag. Quando un anziano dice una cosa seria, Uccio può sdrammatizzare; a volte l'anziano non ride.
5. **Dettagli inutili e veri.** La crema che si fredda, il cliente delle sette e mezza, «l'altro Uccio».
   Sono quelli che fanno sembrare vero un posto.
6. **Ognuno vuole qualcosa** anche in una scena di tre righe. Se un personaggio non vuole niente, non deve parlare.
7. **Prova finale:** leggi ad alta voce. Se non la diresti al bar, si riscrive.

## Personaggi

### Uccio
- **Vuole**: non farsi fregare un'altra volta; in fondo, un posto dove stare.
- **Evita**: dire che ha paura di restare, e che a Torino era solo.
- **Come parla**: metà e metà. Galatinese con la famiglia, Gino, gli anziani e la gente del paese, e quando è arrabbiato o commosso; italiano "di Torino" con forestieri, turisti, Ninetta, i carabinieri e nelle battute da torinese. I carabinieri invece parlano sempre italiano. Fa spesso battute, soprattutto su sé stesso (Torino, il call center,
  i soldi che non ha). Scherza per sdrammatizzare, ma nei momenti veri si ferma. Quando è sincero o arrabbiato
  gli scappa il dialetto (*«Ziu...»*). Fa domande corte e insiste: «Zio. Il pallone?»
- **Mai**: discorsi, morali. Una battuta per volta, non a raffica. Dopo le frasi che contano (la firma, «pe' dire no tocca cu parti», Don Totò in macchina) non fa nessuna battuta: la scena finisce lì.

### Zio Cosimo
- **Vuole**: che nessuno si preoccupi per lui; che il nipote mangi.
- **Evita**: parlare di soldi, di debiti, di Scrascia. Ammettere che ha paura.
- **Come parla**: «Nienti, nienti». Minimizza, cambia discorso offrendo da mangiare, si attacca ai dettagli pratici
  (la crema, il forno, l'orario). Si contraddice: «Va' chianu. Ma curri.»
- **Tic**: il cibo come risposta a tutto.

### Nonna Tetta
- **Vuole**: che Uccio resti, senza mai chiederglielo.
- **Evita**: le domande dirette, a cui risponde raccontando altro.
- **Come parla**: lenta, ordini brevi (*«Assèttate.» «Mangia.»*), ricordi che sembrano divagazioni e sono la risposta.
  Ha la memoria di tutti: nasi, parentele, chi era il nonno di chi.

### Gino "Lu Barista"
- **Vuole**: compagnia, una partita a carte, non pensare ai debiti.
- **Come parla**: forte, ripete i nomi allungandoli (*«Uccioooo!»*), fa domande e si risponde da solo.
  Sotto la caciara, ogni tanto una frase vera detta di passaggio («Nu lu sape mai nisciunu»).

### Padre Vito
- **Vuole**: proteggere la parrocchia e la sua gente, senza esporsi troppo.
- **Come parla**: italiano colto, ironia secca, prudenza («Io non ti ho detto niente, eh»). Si ricorda delle
  marachelle di tutti. Non fa prediche: quando parla di San Paolo o delle tarantate lo fa con rispetto e semplicità.

### Ninetta
- **Vuole**: la notizia, ma anche che qualcuno, almeno una volta, stia dalla sua parte.
- **Come parla**: italiano veloce, da radio, frasi a raffica; una parola di griko quando si emoziona.
  Pratica, impaziente, odia i giri di parole. Non è mai simpatica per forza.

### Mesciu Ninu
- **Vuole**: chiudere i conti col passato prima di morire.
- **Come parla**: pochissimo. Frasi di tre parole, pause. Umorismo asciutto e amaro, mai gag. Gallipolino.
  Quando racconta del padre di Uccio, parla del mare e non del padre.

### Ottavio Scrascia
- **Vuole**: essere amato. Il potere gli serve per quello.
- **Come parla**: leccese, cortese, caldo, mai una minaccia diretta: favori, gentilezze, «nu te preoccupare».
  Sa sempre una cosa che tu non sai, e te la fa capire con mezza frase («Ah. Nu te l'à dittu.»).
- **Mai**: urlare. Quando è pericoloso parla più piano.

### Lu Scarpone e gli esattori
- **Vogliono**: i soldi, senza fatica.
- **Come parlano**: leccese, falsa educazione («Bonasira, tuttu a postu?»), commenti sulla vetrina rotta come
  se parlassero del tempo. Diventano volgari solo quando perdono la pazienza.

## Animazioni che servono ai dialoghi

Oggi i personaggi stanno fermi mentre parlano. Quando ci saranno le clip, si collegano alle battute con un campo
`anim` (da aggiungere a `DialogueLine`, insieme a `tag` per dire quale personaggio la fa).

| Già presenti | Dove |
|---|---|
| parlare in piedi, parlare seduto, seduto, interagire, raccogliere, spingere, colpito, morte | `Personaggi/Clip` |
| salutare con la mano, indicare, festeggiare, fare il tifo, spingere, sedersi | `Persone/Clip` (folla) |

| Mancano (in ordine di utilità) | Per cosa |
|---|---|
| telefonare (telefono all'orecchio, in piedi e in auto) | Scrascia, lo zio e Ninetta parlano spesso al telefono |
| abbracciare (due personaggi) | lo zio che accoglie Uccio, la festa finale |
| scrollare le spalle / mani aperte | «Nienti, nienti», Uccio ironico |
| gesticolare parlando (mano a carciofo, mani che si muovono) | il parlato salentino, quasi tutte le battute |
| scuotere la testa / annuire | risposte senza parole |
| porgere un oggetto | il pasticciotto, il registro, il quaderno, il libro |
| mani nei capelli / disperazione | lo zio davanti alla vetrina, Don Totò |
| ridere | Gino, Uccio, Ninetta |
| asciugarsi gli occhi | nonna Tetta, la festa finale |
| fumare / accendersi una sigaretta | Mesciu Ninu, gli esattori che aspettano |
| braccia conserte / appoggiato al muro | esattori, Lu Scarpone, Ninetta che aspetta |
| indicare (sui personaggi, non solo sulla folla) | «Guarda dietro di te», gli esattori |

## Tormentoni e tono (stile GTA)

Studiati sui copioni di GTA V e San Andreas: il protagonista fa da spalla seria, chi gli sta intorno esagera;
si litiga per sciocchezze mentre succedono cose gravi; il momento serio arriva subito dopo la risata.
Battute corte (3–12 parole), monologhi lunghi solo per il cattivo nel finale.

| Tormentone | Chi | Dove torna |
|---|---|---|
| «Ventu» — la vetrina, e chi non paga, si rompe sempre per il vento | Zio Cosimo | c1_01 → c3_03 → c6_03 («Lu ventu sta in Procura») |
| «Ài mangiatu?» — cambia discorso col cibo | Zio Cosimo | c2_00, c3_03 («s'à mpazzita la crema»), c5_02, ultima battuta del gioco |
| «Era già rotto» | Uccio | c1_02, c1_03 |
| «Quantu stai? Na simana?» | Gino | c1_02 → c6_02 («"Vediamo". Quistu ete già nu sì») |
| «Nu lu sape mai ciuvieddhri» | Gino, Nonna | c1_02 → c6_03 |
| Trecento ascoltatori, quattrocento con la casa di riposo | Ninetta, Uccio | c2_01, c2_02b, c6_02 |
| Pasticciotto senza zucchero e insulina | Scrascia, Uccio | c1_03, c2_00, c2_02b, c5_01 (la borsa frigo), c5_01b, c6_01 (Uccio gliela riporta) |
| «Mi piace la calligrafia» | Uccio, Lu Scarpone | c2_02 → c2_02b → c2_03 (la trappola) → c5_01 (Uccio la ripete a lui) |
| «Una formalità» — la firma da testimone | Carrozzo, Uccio, Ninetta, Don Totò | c2_00 → c3_01 → c3_02 → c4_01b → c5_01b → c6_01 → c6_02 |
| «Pescatore. Innocuo.» | Mesciu Ninu | c5_01b → c6_01 («pagina dodici l'hanno sbagliata») |
| Il camioncino senza la quarta (era del padre) | Zio Cosimo, Mesciu Ninu, Uccio | c1_02b → c4_02 → c6_03 |
| La diretta del matrimonio | Ninetta, Lu Scarpone, Padre Vito | c1_03, c2_01, c2_02 |
| «Pari nu stendinu» — passa da Uccio al magistrato | Zio Cosimo, esattori | c1_01 → c3_03 → c6_01 (lo zio in Procura) → ultima battuta del gioco |
| Le armi: la pistola del cruscotto, il fucile del nonno, il borsone del casolare | Scrascia, zio Cosimo, Uccio | c2_01 («tene cchiù impronte toi ca mei») → c2_03 (i tordi) → c2_04 (il borsone) → c6_01 («portu nu borsone ca nu è miu») |
| Il casco da Ape del nonno di Ninetta | Ninetta, Uccio | c2_02b → c6_02 («tienilo tu») |
| Il libro nero | Scrascia, Uccio | c2_00 (lo vede scrivere) → c2_00b («Educato») → c2_02b (lo dice a Ninetta) → c3_03 («stae scrittu») → c5_01b → c5_02 |
| I tre caffè e «lu ventu tene nu nome» | Gino, Uccio | c1_01 (il vento) → c2_00b → c6_02 («li tre cafè me li devi sempre») |
| Il forno da trentamila euro | Zio Cosimo, Scrascia | c2_00 (il debito) → c3_03 (brucia: «lu debitu nu bruscia mai») → c6_03 (forno nuovo, a rate, in banca) |
| Il no del padre | Don Mimmo, Mesciu Ninu, Maresciallo | c2_00b («nu trasìa cu la manu stesa») → c4_01 → c5_01b (pagina trentuno) → c6_01 |
| I morti sotto la cava («su' partuti pe' la Germania») | Uccio, Scrascia, Maresciallo, Radio Grecìa | c2_01 (i primi tre) → c2_03 (la cava) → c3_03 (Scrascia li fa sparire) → radio → c6_01 (Uccio dice dove stanno) → c6_02 («tre ure pe' quiddhri de la cava») |
| La firma | Carrozzo, Don Totò, Nonna Tetta | c2_00 («na formalità») → c3_01 → c3_02 → c6_01 → c6_03 (la firma del giudice: arresti a casa della nonna) |
| «Logistica» invece di contrabbando (l'unica battuta di Ninu) | Mesciu Ninu, Uccio | c4_01 |

Le chiacchiere si mettono soprattutto **in macchina** (dialogo subito dopo `enterVehicle`) e nelle **telefonate**
(`Personaggio (al telefono)`), come in GTA. Non esistono ancora battute che scattano se il giocatore sbatte o resta indietro.

## Stile comico: volgare e diretto (scelto dall'utente, dic 2026)

Riferimento: il teatro dialettale leccese di Raffaele Protopapa (A. Bitonti, «Il teatro dialettale di Raffaele Protopapa:
lingue, comicità, scortesia», L'Idomeneo 25, 2018). Fa ridere la **scortesia**, non la battuta brillante:
(il metodo completo, mossa per mossa, con i culacchi di Papa Galeazzo, è in `.claude/skills/salento-dialoghi/metodo.md`)

- **Insulti a catena e botta e risposta veloci**: «Si' preputente.» / «Sinti puntusa.» / «Pati fetente.» / «Tora scamùsa.»
- **Minacce esagerate e concrete**: «Mo' te apru la capu e tte nde lleu le ragnatele», «Iu te ùnchiu li mussi».
- **Imprecazioni inventate**: «Mannaggia la ciuccia zzoppa de...», «Mannaggia lu casu recotta de...».
- **Soprannomi burleschi** (Pinu, Ciccittu, «lu stendinu», «lu turinese»).
- **Insulti affettuosi tra amici** («fiju de ndrocchia», «cornutu», «fessa»): tra amici sono segno di affetto. «Fiju de ndrocchia» è di Gino: gli altri hanno il loro (lo zio «fessa» e «la ciuccia zzoppa», Ninu «faccia de cazzu» e «capu vacante»), così le voci non si confondono.
- **Italiano storpiato** quando uno si arrabbia o vuole fare il fine.
- Parolacce sì (*cazzu, merda, fessa, fiju de ndrocchia*), bestemmie e santi mai.
- Gli anziani insultano secco e senza ridere; i giovani si insultano ridendo.
