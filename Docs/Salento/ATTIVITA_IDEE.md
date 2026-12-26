# Attività da aggiungere

Idee nate il 23/12/2026 confrontando la nostra mappa con quella di GTA 6. **Niente di questo è ancora fatto**, salvo dove è scritto.
L'utente vuole prima di tutto qualcosa **da vero action-adventure** (23/12/2026): il cuore sono le voci 1-6, le altre sono contorno.
Ha tolto i tuffi: non riproporli. Il 26/12/2026 ha scelto quattro voci nuove, [qui sotto](#scelte-dallutente-26122026): si comincia da quelle.
Quando una voce si comincia, lo stato va in [DA_FARE.md](DA_FARE.md); quando è nel gioco, in [COSA_CE.md](COSA_CE.md).

## Scelte dall'utente (26/12/2026)

L'utente ha scelto queste quattro fra dodici proposte: vengono **prima** delle altre idee. **La 16 e la 17 sono nel gioco, da provare in Unity; le altre non sono cominciate.** L'ordine è proposto, dalla più veloce da
giocare. Quello che c'è già è stato controllato nel codice il 26/12/2026; dove c'è scritto *proposta* l'utente non si è ancora espresso.

- [x] **16. Auto su commissione** (poco lavoro): Don Mimmo dà una lista di mezzi da rubare e da portare interi.
  - **Fatta il 26/12/2026** in due parti (la lista, poi il cavallo di ritorno con la quarantena), da provare in Unity: [DA_FARE.md](DA_FARE.md). Com'è: [COSA_CE.md](COSA_CE.md).
  - Come si gioca: chiami Don Mimmo, ti dice marca, modello e la zona dove gira. La trovi, la rubi, semini i carabinieri e la consegni. Ogni botta abbassa il prezzo.
  - Alla consegna scegli: a Don Mimmo per i ricambi (meno soldi, subito) o il **cavallo di ritorno**: chiami il padrone e gliela rivendi (più soldi, ma all'appuntamento può
    esserci chi non ti aspetti). Da `CRONACA.md`: la telefonata fatta dal proprio cellulare, l'auto lasciata "in quarantena" qualche giorno per vedere se ha il localizzatore.
  - C'è già: il furto con le stelle (`WantedSystem.NotifyCarStolen`), 75 veicoli in `veicoli.json`, i danni (`Car.Health`), Don Mimmo in rubrica (oggi ripara e basta).
  - Da non ripetere: le missioni *Cavallo di ritorno* e *L'Alfa Remo di Don Mimmo* usano già il tema. La lista si apre dopo la prima.
- [x] **17. Tassista abusivo** (poco lavoro): turisti ubriachi, spose in ritardo, emigranti alla stazione.
  - **Fatta il 26/12/2026** (Lecce, nove clienti, e anche il tassista vero che si offende), da provare in Unity: [DA_FARE.md](DA_FARE.md). Com'è: [COSA_CE.md](COSA_CE.md).
  - Come si gioca: su un'auto qualsiasi cominci il turno, qualcuno alza la mano, sale e dice dove. La paga dipende da quanto corri; la mancia da quanto lo spaventi: c'è chi
    vuole correre e chi vomita sui sedili. Ogni cliente ha due o tre battute.
  - C'è già: il lavoro a livelli col tempo (`SalentoJobs`), chi sale e scende dall'auto nelle missioni (`Imbarca`, `Sbarca` in `MissionManager`), le stazioni.
  - Manca: clienti fuori dalle missioni, l'indice di spavento (urti, derapate, contromano), le battute per tipo di cliente, un tasto: con **L** in auto oggi parte la corsa a tempo.
  - *Proposta*: il tassista vero, che sul telefono c'è già, si offende e ti viene a cercare; la missione *Taxi barocco* resta la strada onesta.
  - Prima versione: Lecce, tre tipi di cliente, una corsa dopo l'altra.
- [x] **18. La guerra dei parcheggi** (lavoro medio): d'estate ogni spiaggia ha il suo parcheggiatore abusivo.
  - **Fatta il 26/12/2026** (tre parcheggi a Gallipoli: stazione, lungomare, porto), da provare in Unity: [DA_FARE.md](DA_FARE.md). Com'è: [COSA_CE.md](COSA_CE.md).
  - Come si gioca: arrivi, c'è uno con la pettorina che ti chiede cinque euro. Paghi, lo cacci o te lo compri. Ci metti uno dei tuoi e incassi ogni giorno, di più
    quando la spiaggia è piena. Ogni tanto il vecchio padrone torna con gli amici, o passano i vigili.
  - C'è già: i parcheggi veri coi posti dipinti (Gallipoli 25, Santa Maria al Bagno 13, Leuca 10, San Foca 8, Porto Cesareo 6), i bagnanti che cambiano con l'ora e il tempo
    (`GenteMare.Quanti`), le risse.
  - Mancava, e adesso c'è: di chi è ogni parcheggio (salvato, e segnato sulla mappa grande), l'incasso che matura da solo, l'attacco da respingere, chi paga se l'auto la lasci tu.
  - Si lega a *Il dazio* (il lido di Junior e il suo parcheggio) e a `CRONACA.md` («Il pizzo sugli abusivi», con lo sconto nei giorni fiacchi). Niente fatti o persone vere riconoscibili.
  - *Per dopo*: gli altri paesi di mare; il pizzo sugli abusivi della cronaca, con qualcuno che vuole la sua parte su quello che incassi.
- [ ] **19. Rapine ai negozi, con la maschera o senza** (lavoro medio): entri, punti l'arma e la cassa si apre.
  - **Deciso dall'utente**: **senza maschera** ti riconoscono (la cassiera conosce tua nonna, che poi ti telefona); **con la maschera** niente di tutto questo: nessuno ti riconosce
    e nessuna battuta su di te, solo la rapina.
  - Come si gioca: più a lungo minacci più soldi escono, ma più è facile che qualcuno chiami i carabinieri.
  - *Proposte*: senza maschera quel negozio per qualche giorno non ti serve, e nonna Tetta prima si scandalizza e poi vuole sapere quanto c'era in cassa; con la maschera
    addosso per strada la gente si allarma, quindi si mette all'ultimo e si toglie presto.
  - Maschere, *proposta*: il passamontagna dal ferramenta e una maschera di carnevale in cartapesta, leccese. Mai santi (`STORIA.md`, rispetto per le tradizioni).
  - C'è già: 2.727 negozi, quasi tutti solo facciata; il modo di entrare in una stanza (`SalaSlotInterno`); un oggetto attaccato alla testa (gli occhiali della folla in
    `CharacterRandomizer`); la nonna in rubrica con le sue risposte.
  - Manca: almeno un interno piccolo da riusare con arredi diversi (tabacchi, alimentari), la cassiera che alza le mani, la maschera su Uccio, le telefonate **ricevute** fuori
    dalle missioni, i negozi che si ricordano di te.
  - Prima versione: un tabacchi a Galatina, il passamontagna, la telefonata della nonna.
  - **A che punto è (26/12/2026, lavoro fermo)**: ci sono i due interni, `negozio_tabacchi_interno` e `negozio_alimentari_interno` (`Tools/modelli/negozio.py`, disegni in
    `negozio_texture.py`), **non ancora collegati al gioco**: nei negozi non si entra. L'alimentari è da riesportare dopo gli ultimi ritocchi; `negozio_cassetto` (il cassetto della
    cassa) e `negozio_mazzetta` (i soldi sul banco) sono nello script ma non esportati né guardati. Manca tutto il codice: stanza, cassiera, passanti alla vetrina, maschera, nonna.

**Che cosa le unisce**: soldi che entrano ogni giorno e gente che si ricorda di te. Vanno scritte una volta sola, nel salvataggio, quando si fa la prima che ne ha bisogno (la 18 e la 19).

## Il cuore: action-adventure

![Dove si combatte e si esplora](azione_mappa.png)

**Prima serve una base comune: muoversi di nascosto.** Oggi un nemico è fermo, ostile o alleato (`Core/PedAI.cs`): non vede, non sente, non cerca.
Servono vista e udito dei nemici, giri di guardia, allarme, colpo silenzioso alle spalle; poi coperture e parata, che mancano già in `DA_FARE.md`.
Senza questa base i covi e i colpi sono solo altre sparatorie.

- [ ] **1. Covi da liberare** (lavoro medio, dopo la base): un covo degli uomini di Scrascia in ognuno dei nove paesi senza missioni: una masseria, un deposito, un lido.
  - Come si gioca: lo guardi da lontano, segni le guardie, scegli se entrare di nascosto o sparando, prendi il registro del pizzo e batti il capo.
  - Che cosa cambia: il paese smette di pagare il contributo, torna la gente in piazza e lì hai un rifugio, sconti e una missione nuova.
- [ ] **2. Taglie coi boss** (poco lavoro): la bacheca del Maresciallo c'è già, con 4 taglie tutte uguali. Diventano ricercati col nome e la faccia, da trovare con gli
  indizi dei passanti, ognuno col suo modo di combattere e di scappare.
- [ ] **3. Assalti ai convogli** (lavoro medio): un furgone di Scrascia con la scorta attraversa la mappa sulle superstrade. Lo fermi, lo rubi o lo segui fino al covo.
  - Le auto che inseguono e sparano ci sono già (passo `chase` delle missioni).
- [ ] **4. Sbarchi da fermare, di notte** (lavoro medio): in motoscafo a luci spente, si intercetta chi scarica e si insegue in mare.
  - Con la storia di oggi Uccio li ferma; con quella nuova può anche rubarsi il carico.
- [ ] **5. Colpi grossi, da preparare** (lavoro grosso, dopo la base): due o tre, solo contro la roba di Scrascia. Sopralluogo, scelta del piano (di nascosto, travestito, di
  forza), complici (Don Mimmo per l'auto, Ninetta per le informazioni), fuga.
  - Dove: la cassa della sala SalentoBet di Lecce, che ha già l'interno; uno yacht a Gallipoli.
- [ ] **6. Il Salento di sotto** (lavoro grosso): frantoi ipogei, grotte e sotterranei con la torcia, passaggi da aprire, tesori e tombaroli che arrivano prima di te.
  - Dove: Sogliano, Castro, Lecce. Vanno costruiti gli interni. Cripte e santi con rispetto (`STORIA.md`).

**Deciso** (dicembre 2026): con la trama nuova ([STORIA.md](STORIA.md)) dopo il finale si gioca ancora con Uccio, quindi queste attività si possono fare con lui, prima e dopo.

**In GTA 6** le cose simili sono i furti dei negozi, la guerra ai laboratori di Tyrone, i lavori di rapina e le auto da rubare su lista.

## Il confronto con GTA 6

Nelle mappe: cerchio rosso = paese dove non passa nessuna missione; riquadro blu = la mappa di GTA 6 alla stessa scala.

| | GTA 6 | Salento Stories |
|---|---|---|
| Terra | 83-114 km² (stime dei fan; Rockstar non dà cifre) | circa 450 km² |
| Mappa intera, mare compreso | circa 16 × 11 km | la terra sola occupa circa 28 × 29 km |
| Centri abitati | 1 metropoli e una dozzina di cittadine | 29 paesi, l'8% della terra |
| Cose da trovare e sfide sparse | 397 acrobazie, 100 canestri, 42 prove coi droni, 40 gare | 10 tamburelli |
| Negozi | oltre 600 | 1.700, quasi tutti solo facciata |

**Conclusione**: non serve altra mappa, serve roba da fare in quella che c'è.

Paesi senza nessuna missione: Aradeo, Corsano, Torre San Giovanni, Salice, Torre Colimena, San Foca, Santa Maria al Bagno.

## Il contorno: esplorare e guadagnare

![Il contorno](attivita_mappa.png)

Poco lavoro:

- [ ] **7. Punti panoramici e foto**: fari, torri costiere, scogliere. La mappa parte coperta e si scopre girando.
- [ ] **8. Salti in auto, voli e paracadute**: rampe, voli col jet sotto i cavalcavia, lanci (il paracadute c'è già in `Core/Ped.cs`).
- [ ] **9. Pesca**: dai moli e dal gozzo, pesci diversi tra Ionio e Adriatico, da vendere al mercato di Gallipoli.

Lavoro medio:

- [ ] **10. Gare con avversari**: rally a Casarano, kart a Ugento, Apette nei vicoli. Oggi si corre solo contro il tempo (`SalentoJobs`).
  - Da controllare: i posti veri di rally e kart, messi a memoria.
- [ ] **11. Sagre a rotazione**: ogni giorno un paese in festa. A Melpignano la pizzica a ritmo; vicino a Salice il falò della Focara di Novoli.
- [ ] **12. Case, garage e masserie da comprare**: danno un senso ai soldi. Anche nei paesi vuoti: Aradeo, Tuglie, Corsano.
- [ ] **13. La caccia a lu Laurieddhu**: il folletto col berretto rosso, cercato di notte in campagna (in GTA 6 c'è lo Skunk Ape). Chi gli ruba il berretto gli toglie i poteri.

Lavoro grosso:

- [ ] **14. Anello di Nardò**: pista rotonda, 12,6 km nella realtà, vicino a Porto Cesareo. Nel gioco più piccola e con un nome inventato (niente marchi veri).
- [ ] **15. Immersioni**: le colonne romane sommerse di Porto Cesareo e la Grotta Zinzulusa. Oggi si nuota solo in superficie.

## Altre idee

- Proposte all'utente il 26/12/2026 insieme alle quattro scelte, né scelte né scartate: la controra (paese chiuso nel primo pomeriggio), scirocco e tramontana che decidono su quale costa
  si sta bene, «a ci appartieni?» (la fama paese per paese), i muretti a secco da riparare, l'uliveto della nonna da ripiantare, la frisa da bagnare, l'impero (le attività di Scrascia
  che rendono soldi), i fuochi d'artificio come arma.
- Bocce e calcio balilla nei bar, al posto di golf, droni e basket di GTA 6, che col Salento c'entrano poco.
- Una missione secondaria in ognuno dei sette paesi vuoti (Tuglie e Casarano ce l'hanno dal 24/12/2026).

## Fonti

Le guide di GTA 6 in qualche punto si contraddicono: numeri indicativi.

- GTA 6: [misure della mappa](https://gta6-maps.net/guides/map-size), attività ([Timesaver](https://timesaver.gg/blog/gta-6-side-activities), [GameLeap](https://www.gameleap.com/articles/gta-6-side-activities-businesses), [games.gg](https://games.gg/grand-theft-auto-vi/guides/grand-theft-auto-6-side-activities-how-to-find-and-start-them/)).
- Salento: [Anello di Nardò](https://it.motor1.com/news/359380/nardo-technical-center-collaudo-puglia/), [colonne di Porto Cesareo](https://www.greenme.it/viaggi/italia/porto-cesareo-colonne-antiche/), [Focara](https://www.italia.it/it/puglia/lecce/cosa-fare/evento-focara-novoli), [Laurieddhu](https://going-for-awalk.blogspot.com/2020/05/folclore-popolare-la-figura-del-lauro.html).
- Le nostre misure vengono da `world.json` (costa, paesi) e dai file delle missioni, al 23/12/2026.
