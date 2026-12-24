# Cose da fare nelle strade vuote

Elenco del 24/12/2026: 23 posti fuori dai paesi, a partire dai tratti di strada più vuoti. **Niente di questo è ancora fatto.**
I numeri continuano quelli di [ATTIVITA_IDEE.md](ATTIVITA_IDEE.md) (1-15), così un numero vuol dire una cosa sola.
Gli spunti veri, coi link, sono in [CRONACA.md](CRONACA.md).

**Che cosa vuole l'utente** (24/12/2026): cose divertenti e poco criminali, **ma da GTA**. La prima stesura era in parte troppo tranquilla (contare, raccogliere,
accompagnare) ed è stata rifatta. La regola per ogni voce: un mezzo da guidare forte o qualcosa da sfasciare, un guaio a metà che ribalta tutto,
e qualcosa che resta al giocatore. Il casino sì; clan, sparatorie e morti ammazzati no.

![Le strade vuote e i 23 posti](vuoti_mappa.png)

## Quanto è vuoto

Fuori dai paesi ci sono 350 km di strade. Le missioni ne usano circa 92: su tre quarti delle strade non si passa mai per un motivo.

| Zona | Strade | Senza missioni | Tratto vuoto più lungo |
|---|---|---|---|
| Nord-ovest: Salice, Monteruga, Carmiano, Leverano, Torre Colimena | 53 km | 53 km | 10,1 km, Salice–San Pancrazio–Torre Colimena |
| Ionio e Capo: litoranea Gallipoli–Leuca, Taviano, Salve, Presicce | 49 km | 41 km | 8,2 km, Gallipoli–Torre San Giovanni |
| Est: Vernole, Calimera, Cannole, litoranea adriatica | 40 km | 40 km | 7,8 km, Lecce–Vernole–San Foca |
| Serre: Ruffano, Supersano, Taurisano, Casarano–Maglie | 30 km | 30 km | 5,6 km, Casarano–Ruffano–Tricase |
| Maglie–Castro: Poggiardo, Minervino, Giurdignano | 17 km | 17 km | 4,6 km, Maglie–Poggiardo |

Le altre strade (161 km, soprattutto superstrade e centro) sono già usate per metà.

Come è fatto il conto: km misurati su `strade.json`; per le missioni si prende la strada più corta fra una tappa e l'altra, quindi è una stima.
I km sono quelli del gioco, dove le distanze fra i paesi sono accorciate.

## Da dove partire

1. **Il furgone dei fuochi (34)**: la più da GTA di tutte. Un furgone, una strada, un conto alla rovescia, e le esplosioni ci sono già.
2. **73 in un pullman (20)**: il bus c'è già, si guida e si carica gente.
3. **La pantera (16)**: è nel tratto più vuoto, e la pantera è un pupazzo.

**Mancano tre basi**, e ognuna serve a più voci:

| Base | Oggi | Serve a |
|---|---|---|
| **Inseguimento senza pistole**: ti speronano, ti tirano pomodori, ti corrono dietro con le scope | chi insegue spara sempre (passo `chase`) | 19, 23, 26, 27, 29, 32 |
| **Carico vero**: roba che cade, rotola o si trascina con la catena | non c'è | 18, 27, 29, 32, 33 |
| **Animali** che corrono, si spaventano e si cavalcano | nel gioco non ce n'è nemmeno uno | 31, 35, 36, 38 |

Lavoro: **poco** = pezzi che ci sono già; **medio** = un modello, una regola o una base nuova; **grosso** = un posto intero o gli animali.
Si gioca con Gino, come nelle altre secondarie: non spara, e se si arriva alle mani sono al massimo in tre.

## Nord-ovest

- [ ] **16. La pantera di Guagnano** (medio), strada Salice–San Pancrazio.
  - Si gioca: di notte mezzo paese va a caccia della pantera, coi fuoristrada e i fari in mezzo agli ulivi, sparando a qualsiasi ombra. Tu guidi il pick-up coi cacciatori ubriachi nel cassone.
  - Il guaio: qualcuno vede una cosa nera sul tuo cofano, e la preda diventi tu. Li semini al buio. La pantera è un peluche.
  - Ti resta: il peluche da legare sul tetto dell'auto. La gente scappa, le auto sterzano, qualcuno chiama i carabinieri. Interno: il bar dei cacciatori.
  - Di vero: il peluche su un tronco d'ulivo. Inventata la battuta.
- [ ] **17. Monteruga, il paese vuoto** (grosso), strada Salice–Torre Colimena.
  - Si gioca: due youtuber vanno a filmare i fantasmi nel borgo abbandonato, e tu sei pagato per fare il fantasma. Porte che sbattono, luci, un trattore che parte da solo nella piazza. Più scappano, più prendi.
  - Il guaio: a un certo punto si accende una luce che non hai acceso tu. Si scappa tutti e tre sullo stesso furgone.
  - Ti resta: il borgo aperto, con scuola, chiesa, dopolavoro e frantoio dove entrare, e un garage.
  - Di vero: il borgo, vuoto da più di trent'anni.
- [ ] **18. Il falò in corsa** (medio), strada Salice–Lecce, dalle parti di Novoli.
  - Si gioca: porti al falò l'ultimo carico di fascine, col trattore e una montagna di legna dietro.
  - Il guaio: il carico prende fuoco. Se rallenti brucia tutto, se corri si ribalta. Arrivi in piazza con una palla di fuoco dietro, salti giù all'ultimo e il trattore accende il falò da solo.
  - Ti resta: il trattore, un po' bruciacchiato.
  - Di vero: un falò di circa 25 metri per 20, fatto coi tralci delle vigne. Il santo resta sullo sfondo.
- [ ] **19. Il pappagallo che sa tutto** (medio), strada Lecce–Carmiano.
  - Si gioca: riporti in Apetta un pappagallo scappato. Urla i segreti di mezzo paese, e chi li sente parte all'inseguimento per farlo stare zitto.
  - Il guaio: ti dà anche le indicazioni, sempre sbagliate.
  - Ti resta: il pappagallo al Bar Sport, che commenta quello che combini.
  - Di vero: il pappagallo sull'albero e la strada bloccata dai curiosi.
- [ ] **20. 73 in un pullman** (poco), strada Copertino–Leverano.
  - Si gioca: arriva l'ispettore, e i 73 braccianti di un campo esistono solo sulla carta. Prendi un pullman e in dieci minuti carichi chiunque: i vecchi del bar, i bagnanti in costume, la banda, una sposa.
  - Il guaio: l'ispettore è già sul pullman, seduto in prima fila dalla seconda fermata.
  - Ti resta: il pullman. Nei guai ci finisce il padrone del campo.
  - Di vero: i 73 braccianti sulla carta.
- [ ] **21. La festa sulla tartaruga** (medio), litoranea fra Torre Colimena e Porto Cesareo.
  - Si gioca: una festa abusiva coi fuoristrada sulla spiaggia, proprio sopra il nido di una tartaruga. La sfasci: tiri le auto in acqua col trattore, la consolle in mare, e te la vedi con tre buttafuori.
  - Il guaio: arrivano altre auto, e devi reggere fino all'alba, quando le tartarughine vanno al mare in mezzo ai rottami.
  - Ti resta: un fuoristrada. Più in là, i fenicotteri della salina.
  - Di vero: il nido fra gli ombrelloni e i fenicotteri. Inventata la festa.

## Ionio e Capo

- [ ] **22. Le Maldive del Salento** (medio), litoranea Torre San Giovanni–Leuca.
  - Si gioca: due turisti credono di andare alle Maldive, quelle vere. Li porti in motoscafo a tutta velocità, saltando sulle onde, così non leggono i cartelli.
  - Il guaio: a riva li saluta una signora con le friselle. Capiscono tutto, non pagano e ti rubano il motoscafo. Li insegui con l'unica cosa rimasta a riva: un gozzo, poi il primo motoscafo che trovi.
  - Ti resta: il taxi del mare, da rifare quando vuoi.
  - Di vero: la spiaggia la chiamano proprio così.
- [ ] **23. La Caremma più brutta** (medio), litoranea sotto Torre San Giovanni.
  - Si gioca: gara fra paesi alla vecchia di pezza più brutta. La notte prima vai a rubare quella dei rivali, la leghi sul tetto dell'Apetta e scappi con tutto il paese dietro, scope e pomodori.
  - Il guaio: non era la pupazza. Era una vecchia vera che dormiva al fresco, e adesso ti prende a borsate mentre guidi.
  - Ti resta: la vecchia, che da quel giorno saluta dal balcone. A modo suo.
  - Di vero: la gara, col premio alla più brutta.
- [ ] **24. La corsa dei campanili** (medio), strada Racale–Taviano–Ugento.
  - Si gioca: gara senza regole fra quattro paesi, Apette contro motorini, un campanile per ogni tappa. Scorciatoie nei cortili, nei mercati e giù per le scale.
  - Il guaio: all'ultima tappa la strada è piena: c'è la banda. O ti fermi, o passi dalla cucina di qualcuno.
  - Ti resta: la gara, da rifare con le scommesse.
  - Di vero: una mezza maratona sotto i campanili di quattro paesi, col caldo che fermava la gente.
- [ ] **25. La pajara falsa** (medio), strada di Presicce, verso Corsano.
  - Si gioca: fra tante pajare antiche una è finta, col cemento e la vasca idromassaggio sul tetto. La trovi e la butti giù col trattore. Se butti giù quella sbagliata arrivano i carabinieri.
  - Il guaio: nella vasca c'è il padrone. La vasca parte giù per la discesa con lui dentro, e gli corri dietro.
  - Ti resta: la pajara vera accanto, come rifugio. Interno: una stanza al buio, al fresco.
  - Di vero: le pajare rifatte col cemento e le vasche in cima.
- [ ] **26. La villa è un garage** (medio), litoranea sotto Gallipoli.
  - Si gioca: sette turisti hanno pagato una villa sul mare e hanno trovato un box. Li carichi tutti e sette sul furgone e date la caccia al furbo, sulla litoranea, con loro che ti urlano dietro in tedesco.
  - Il guaio: il furbo una villa con la piscina ce l'ha davvero, la sua.
  - Ti resta: la villa, con la festa. Il furbo dorme nel box. Interni: il box e la villa.
  - Di vero: i sette turisti e il box.

## Est

- [ ] **27. Il camion delle lumache** (medio), strada Martano–Otranto, dalle parti di Cannole.
  - Si gioca: porti alla sagra un camion di lumache, coi rivali che vogliono arrivare prima. Apri il portellone e la strada dietro diventa sapone: volano fuori nelle curve.
  - Il guaio: comincia a piovere, le lumache si svegliano e salgono sul parabrezza. Si guida coi tergicristalli e la testa fuori.
  - Ti resta: da mangiare gratis alla sagra. E un pezzo di strada che scivola, per un giorno.
  - Di vero: la festa e il soprannome del paese, «cuzzari», quelli delle lumache.
- [ ] **29. Duecento ulivi** (medio), strada Lecce–Vernole.
  - Si gioca: hanno rubato duecento ulivi appena piantati. Trovi il camion, te lo riprendi e scappi con tre auto dietro.
  - Il guaio: a ogni botta e a ogni buca ne vola via qualcuno. Quelli che arrivano sono quelli che si piantano.
  - Ti resta: un campo che nei giorni dopo cresce davvero, fitto o spelacchiato a seconda di come hai guidato.
  - Di vero: gli ulivi rubati di notte.
- [ ] **30. Il cannone di sabbia** (medio), litoranea San Foca–Otranto.
  - Si gioca: un villaggio di lusso si aspira la sabbia della spiaggia libera. Arrivi di notte in motoscafo, prendi il tubo della pompa e lo giri: un cannone di sabbia sulla festa in piscina.
  - Il guaio: la pompa si inceppa al massimo e il tubo comincia a trascinarti in giro. Poi si scappa per mare.
  - Ti resta: la spiaggia libera, che la mattina è tornata larga.
  - Di vero: la sabbia aspirata dal fondale.

## Serre

- [ ] **31. Il cammello di Ugento** (grosso, dopo gli animali), strada Ugento–Taurisano.
  - Si gioca: un cammello cammina in mezzo alla provinciale. Ci sali sopra. Lui parte al galoppo fra le auto, taglia le rotonde e i campi, coi furgoni del circo dietro.
  - Il guaio: non ha i freni, e decide lui quando girare.
  - Ti resta: il cammello, libero all'uliveto di nonna Tetta, da cavalcare quando vuoi. Interno: il tendone.
  - Di vero: il cammello fra le auto. L'articolo lo descrive stremato: qui è lui che vince, non si ride di lui.
- [ ] **32. Il menhir che cammina** (medio), strada di Supersano.
  - Si gioca: un menhir rubato è finito in una villa, con la doccia della piscina attaccata. Sfondi il cancello col camion, lo leghi con la catena e te lo porti via.
  - Il guaio: il menhir striscia dietro e spazza tutto: nani, gazebo, auto parcheggiate. E tre guardiani ti inseguono.
  - Ti resta: il menhir di nuovo in piedi al suo posto, col tubo della doccia ancora attaccato.
  - Di vero: i menhir spariti con un mezzo meccanico. Inventata la doccia.
- [ ] **33. La zucca da un quintale** (medio), strada Ugento–Tricase.
  - Si gioca: porti alla fiera una zucca enorme, sull'Apetta.
  - Il guaio: alla prima salita cade e comincia a rotolare in discesa, più veloce di te. La insegui e la spingi col muso per tenerla in strada, mentre travolge bancarelle, motorini e un matrimonio.
  - Ti resta: il primo premio, se arriva intera. Se no, zuppa per tutti.
  - Di vero: una zucca di quasi cento chili, a Tricase.
- [ ] **34. Il furgone dei fuochi** (medio), strada Ruffano–Tricase.
  - Si gioca: porti i fuochi della festa su un furgone, e hai fretta.
  - Il guaio: una scintilla. I fuochi partono dal furgone mentre guidi, uno dopo l'altro, da tutte le parti: se rallenti scoppia. Ai lati la gente ferma con le quattro frecce applaude, convinta che sia lo spettacolo.
    Arrivi al campo, ti butti fuori, e il gran finale lo fa il furgone.
  - Ti resta: la gente che lo vuole anche l'anno dopo. Si può rifare, per i soldi e per il tempo.
  - Di vero: la fila di auto con le quattro frecce a guardare i fuochi, ogni anno.

## Maglie–Castro

- [ ] **35. Cinque vitelli** (grosso, è la base degli animali), strada Maglie–Poggiardo.
  - Si gioca: cinque vitelli da due quintali scappano dalla masseria. Li spingi verso casa col clacson e con l'Apetta, mentre l'elicottero dei pompieri li spaventa ancora di più.
  - Il guaio: entrano in una sala ricevimenti, in pieno matrimonio. Tavoli, torta, fotografo.
  - Ti resta: il video del matrimonio, che passa in televisione. Uno dei cinque è tornato a casa da solo.
  - Di vero: i vitelli, l'elicottero, quello tornato da solo. Inventato il matrimonio.
- [ ] **36. Il palio dei ciucci** (medio, dopo gli animali), Vaste, vicino a Poggiardo.
  - Si gioca: corsa di asini fra quattro rioni, coi colpi bassi: carote lanciate davanti ai ciucci degli altri, balle di fieno in mezzo, secchiate d'acqua.
  - Il guaio: il tuo ciuccio esce dal percorso e continua la gara per il paese, dentro un bar.
  - Ti resta: il ciuccio. Niente frusta: si guida solo a carote.
  - Di vero: i quattro rioni, i giochi in sella e il rispetto per gli animali.

## Sorprese lungo la strada

Non sono missioni: capitano, o si trovano girando. In GTA sono quelle che si raccontano agli amici.

- [ ] **28. La pietra col buco** (medio), strada di Calimera: una chiesetta di campagna con un masso forato. Se ci passi attraverso, per un giorno hai fortuna: le slot pagano di più e i carabinieri ti perdono prima.
  Interno: la chiesetta. Vera l'usanza di Pasquetta, inventati gli effetti; il rito non si prende in giro.
- [ ] **37. Il giardino delle pietre** (poco), strada di Giurdignano: menhir e dolmen da trovare, come i tamburelli ma fuori dai paesi. A trovarli tutti si apre un frantoio sotto terra (lavoro medio, a parte: è il primo pezzo della voce 6)
  con dentro un'auto d'epoca. Vere le circa 25 pietre.
- [ ] **38. Il pony della statale** (medio, dopo gli animali), superstrada Lecce–Gallipoli: certe mattine un pony galoppa contromano fra le auto. Se gli salti in groppa è tuo. Vero il pony, alle otto e un quarto.

## Rimasto fuori

- **Ancora scoperte**: Lecce–Frigole, San Cataldo–San Foca, superstrada Lecce–Maglie, Casarano–Maglie. Non ho trovato fatti adatti e non ho voluto forzare.
- **Il treno fermo davanti alle auto** (Salice): il passaggio a livello rimasto aperto e nessuno che passa per primo. Da GTA sarebbe saltarlo in auto col treno che arriva. Aspetta i treni che si muovono.
- **Il cane che va a messa** (San Donaci): bella, ma triste. Meglio un cane da incontrare, senza missione.
- **Tenuti apposta lontani**: tuffi (già tolti dall'utente), animali uccisi, incidenti con feriti.
