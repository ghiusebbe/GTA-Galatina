# Attività da aggiungere

Idee nate il 23/12/2026 confrontando la nostra mappa con quella di GTA 6. **Niente di questo è ancora fatto**, salvo dove è scritto.
L'utente non ha ancora scelto da quale partire; la proposta è cominciare da punti panoramici, tuffi e salti.
Quando una voce si comincia, lo stato va in [DA_FARE.md](DA_FARE.md); quando è nel gioco, in [COSA_CE.md](COSA_CE.md).

![Dove metterle](attivita_mappa.png)

Cerchio rosso = paese dove non passa nessuna missione. Riquadro blu = la mappa di GTA 6 alla stessa scala.

## Il confronto

| | GTA 6 | Salento Stories |
|---|---|---|
| Terra | 83-114 km² (stime dei fan; Rockstar non dà cifre) | circa 450 km² |
| Mappa intera, mare compreso | circa 16 × 11 km | la terra sola occupa circa 28 × 29 km |
| Centri abitati | 1 metropoli e una dozzina di cittadine | 29 paesi, l'8% della terra |
| Cose da trovare e sfide sparse | 397 acrobazie, 100 canestri, 42 prove coi droni, 40 gare | 10 tamburelli |
| Negozi | oltre 600 | 1.700, quasi tutti solo facciata |

**Conclusione**: non serve altra mappa, serve roba da fare in quella che c'è.

Paesi senza nessuna missione: Casarano, Aradeo, Tuglie, Corsano, Torre San Giovanni, Salice, Torre Colimena, San Foca, Santa Maria al Bagno.

## Prima: poco lavoro, riempie subito la mappa

- [ ] **1. Punti panoramici e foto**: fari, torri costiere, scogliere. La mappa parte coperta e si scopre girando.
  - Dove: Punta Palascia, Porto Selvaggio, i fari, le torri.
- [ ] **2. Tuffi e salti**: tuffi dalle scogliere, salti in auto, voli col jet sotto i cavalcavia, lanci col paracadute (che c'è già in `Core/Ped.cs`).
  - Dove: il Ciolo (vicino a Leuca, da aggiungere alla mappa), Santa Maria al Bagno, Leuca.
- [ ] **3. Pesca**: dai moli e dal gozzo, pesci diversi tra Ionio e Adriatico, da vendere al mercato di Gallipoli.
  - Dove: Gallipoli, San Foca, Castro, Torre Colimena, Torre San Giovanni.

## Poi: lavoro medio

- [ ] **4. Gare con avversari**: rally a Casarano, kart a Ugento, Apette nei vicoli. Oggi si corre solo contro il tempo (`SalentoJobs`).
  - Da controllare: i posti veri di rally e kart, messi a memoria.
- [ ] **5. Sagre a rotazione**: ogni giorno un paese in festa. A Melpignano la pizzica a ritmo; vicino a Salice il falò della Focara di Novoli.
- [ ] **6. Case, garage e masserie da comprare**: danno un senso ai soldi. Anche nei paesi vuoti: Aradeo, Tuglie, Corsano.
- [ ] **7. La caccia a lu Laurieddhu**: il folletto col berretto rosso, cercato di notte in campagna (in GTA 6 c'è lo Skunk Ape). Chi gli ruba il berretto gli toglie i poteri.

## Più avanti: lavoro grosso

- [ ] **8. Anello di Nardò**: pista rotonda, 12,6 km nella realtà, vicino a Porto Cesareo. Nel gioco più piccola e con un nome inventato (niente marchi veri).
- [ ] **9. Immersioni**: le colonne romane sommerse di Porto Cesareo e la Grotta Zinzulusa. Oggi si nuota solo in superficie.

## Altre idee

- Bocce e calcio balilla nei bar, al posto di golf, droni e basket di GTA 6, che col Salento c'entrano poco.
- Una missione secondaria in ognuno dei nove paesi vuoti.

## Fonti

Le guide di GTA 6 in qualche punto si contraddicono: numeri indicativi.

- GTA 6: [misure della mappa](https://gta6-maps.net/guides/map-size), attività ([Timesaver](https://timesaver.gg/blog/gta-6-side-activities), [GameLeap](https://www.gameleap.com/articles/gta-6-side-activities-businesses), [games.gg](https://games.gg/grand-theft-auto-vi/guides/grand-theft-auto-6-side-activities-how-to-find-and-start-them/)).
- Salento: [Anello di Nardò](https://it.motor1.com/news/359380/nardo-technical-center-collaudo-puglia/), [colonne di Porto Cesareo](https://www.greenme.it/viaggi/italia/porto-cesareo-colonne-antiche/), [Ciolo](https://moveo.telepass.com/riapre-ponte-del-ciolo-salento/), [Focara](https://www.italia.it/it/puglia/lecce/cosa-fare/evento-focara-novoli), [Laurieddhu](https://going-for-awalk.blogspot.com/2020/05/folclore-popolare-la-figura-del-lauro.html).
- Le nostre misure vengono da `world.json` (costa, paesi) e dai file delle missioni, al 23/12/2026.
