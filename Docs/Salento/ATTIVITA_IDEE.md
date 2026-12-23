# Attività da aggiungere

Idee nate il 23/12/2026 confrontando la nostra mappa con quella di GTA 6. **Niente di questo è ancora fatto**, salvo dove è scritto.
L'utente vuole prima di tutto qualcosa **da vero action-adventure** (23/12/2026): il cuore sono le voci 1-6, le altre sono contorno.
Ha tolto i tuffi: non riproporli. Non ha ancora scelto da quale voce partire; la proposta è un covo solo, fatto bene.
Quando una voce si comincia, lo stato va in [DA_FARE.md](DA_FARE.md); quando è nel gioco, in [COSA_CE.md](COSA_CE.md).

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

**Da decidere**: con la storia nuova proposta in [STORIA_NUOVA.md](STORIA_NUOVA.md) Uccio è libero dopo il finale se resta, e il problema sparisce; se parte si gioca con Gino, e va deciso se Gino spara. Con quella di oggi, dopo il finale si gioca con Gino, che non spara mai (`STORIA.md`). O queste attività si fanno con Uccio prima del finale, o con Gino solo di nascosto e con la mazza.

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

Paesi senza nessuna missione: Casarano, Aradeo, Tuglie, Corsano, Torre San Giovanni, Salice, Torre Colimena, San Foca, Santa Maria al Bagno.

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

- Bocce e calcio balilla nei bar, al posto di golf, droni e basket di GTA 6, che col Salento c'entrano poco.
- Una missione secondaria in ognuno dei nove paesi vuoti.

## Fonti

Le guide di GTA 6 in qualche punto si contraddicono: numeri indicativi.

- GTA 6: [misure della mappa](https://gta6-maps.net/guides/map-size), attività ([Timesaver](https://timesaver.gg/blog/gta-6-side-activities), [GameLeap](https://www.gameleap.com/articles/gta-6-side-activities-businesses), [games.gg](https://games.gg/grand-theft-auto-vi/guides/grand-theft-auto-6-side-activities-how-to-find-and-start-them/)).
- Salento: [Anello di Nardò](https://it.motor1.com/news/359380/nardo-technical-center-collaudo-puglia/), [colonne di Porto Cesareo](https://www.greenme.it/viaggi/italia/porto-cesareo-colonne-antiche/), [Focara](https://www.italia.it/it/puglia/lecce/cosa-fare/evento-focara-novoli), [Laurieddhu](https://going-for-awalk.blogspot.com/2020/05/folclore-popolare-la-figura-del-lauro.html).
- Le nostre misure vengono da `world.json` (costa, paesi) e dai file delle missioni, al 23/12/2026.
