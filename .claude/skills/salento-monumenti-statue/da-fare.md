# Monumenti da fare, dal più pronto al meno pronto

Situazione al 25/12/2026. Oggi in gioco questi monumenti sono al posto giusto ma hanno tutti **lo stesso modello generico** (`monumento_caduti`).
Coordinate e codici: OpenStreetMap (`w` = sagoma, `n` = punto). "Vista" = foto aperta e guardata; "pista" = letto solo nel riassunto di una ricerca, **da ricontrollare**.

| # | Paese | OSM | Lat, lon | Foto libere (Wikimedia Commons) | Che cos'è |
|---|---|---|---|---|---|
| 7 | Gallipoli, Caduti del Mare | n4083169794 | 40.0567726, 17.9842425 | nessuna trovata | dall'alto: basamento di circa 5 m dentro una siepe, accanto alla sede dei marinai sul lungomare Marconi, con sopra qualcosa di alto. Foto solo su un sito che vieta i programmi automatici |
| 8 | Salice Salentino | w243192606 | 40.3854390, 17.9626085 | nessuna trovata | pista: inaugurato nel 1971. Dall'alto: pedana di 14 x 12 m con le palme |
| 9 | Corsano | w378906493 | 39.8907168, 18.3651920 | nessuna trovata | dall'alto: dentro un giardinetto alberato, non si distingue |
| 10 | Castro, vittime in mare | w399072252 | 40.0059502, 18.4267005 | nessuna trovata | dall'alto: circa 4 m di lato, in un'aiuola a triangolo sotto il castello |

**Da quale partire**: da quello di cui l'utente manda le foto (tre o quattro: davanti, di lato, dietro, primo piano della figura o della scritta). Il 24 e 25/12/2026 li ho cercati tutti e quattro su Commons, Openverse,
Panoramax, Pietre della Memoria, Catalogo dei beni culturali, siti dei Comuni e giornali locali: niente. Non rifare la stessa ricerca. A Galatone, per la base,
è servito un fermo immagine di un telegiornale locale: si guarda e si misura, ma ha tutti i diritti riservati e non entra né nel progetto né nell'anteprima.

## Da sapere

- **Tavole di concorso e progetti di piazze** (archilovers.com, divisare.com: "riqualificazione piazza <paese>"): a Ugento una tavola da 4740 pixel mostrava il monumento che nessuna foto aveva. Diritti riservati:
  si guarda e si misura, mai nell'anteprima. La scala si ricava dall'ombra nell'ortofoto: si provano altezze diverse finché l'ombra calcolata copre quella vera.
- **Cartoline in vendita** (Delcampe: "<paese> monumento ai caduti"): a Copertino hanno dato le tre viste che nessun archivio libero aveva. Sono coi diritti riservati: si guardano e si
  misurano nello scratchpad, mai nel progetto né nell'anteprima. Le altre piazze della lista ne hanno quasi di sicuro.
- **Foto di visitatori**: le pagine di Wanderlog ("<paese> war memorial") ne mostrano di grandi, ma il server delle immagini vieta i programmi automatici nel suo `robots.txt`: dal cloud non si scaricano. Le guarda l'utente e manda le sue.
- **Schede del Catalogo generale dei beni culturali** (`sigecweb.beniculturali.it/sigec/item/print/<codice>`): il 22/12/2026 rispondevano 503, il 23 si aprono: sono PDF, si leggono con
  `pdftotext -layout`. Hanno storia, autore, che cosa c'era e che cosa è stato tolto, di rado le misure. Letta: ICCD14311218 (Gallipoli). Da provare per Lecce e gli altri paesi: ICCD11428808, ICCD11428817, ICCD12428563, ICCD14311178.
- **Commons**: l'originale può rispondere 429 ("use thumbnail sizes") mentre la miniatura da 1280 si scarica subito.
- `rete.comuni-italiani.it` ha la pagina solo per Galatina: per gli altri paesi dà 404.

**Nei paesi nuovi**: Squinzano (già in gioco) e, quando ci saranno, San Pancrazio, Calimera, Cellino, Borgagne, Poggiardo, Taviano, Avetrana, più il Bersagliere di Torrepaduli e la Vittoria Alata di Ruffano.
Punti e piste in `Docs/Salento/MODELLI_ELENCO.md`, "Monumenti dei paesi nuovi". Si cominciano quando il paese è in `main`.

## Altri, oltre ai caduti

| Che cosa | OSM | Nota |
|---|---|---|
| Ugento, "L'Emigrante" | n12790375065 | statua generica (39.9296812, 18.1600343), Piazza Pompeo Colonna, inaugurata il 30 luglio 2022: un uomo con la valigia che aspetta il treno, su un basamento che ricorda i binari. Cercate foto il 24/12/2026: nessuna mostra la statua, serve quella dell'utente |
| Leuca: due statue (39.7969, 18.3679 e 39.7967, 18.3683), Cristo Risorto (39.7976, 18.3671), pietra "km 0", Via Crucis di bronzo | in `Tools/sorgenti/leuca_monumenti/LEGGIMI.md` | nessuna foto libera trovata: servono foto dell'utente |
| Statue e busti di persone vere (Lecce, Maglie, Tricase, Galatina...) | in `Tools/monumenti.py` | restano generici: prima di farne una si chiede all'utente |

## Fatti

| Paese | Id | Quando |
|---|---|---|
| Galatina | `galatina_caduti` | 22/12/2026, non ancora visto in gioco |
| Lecce | `lecce_caduti` | 23/12/2026, non ancora visto in gioco; il retro è stimato: una foto da dietro lo migliorerebbe |
| Casarano | `casarano_caduti` | 23/12/2026, non ancora visto in gioco; il retro è stimato: una foto da dietro lo migliorerebbe |
| Soleto | `soleto_caduti` | 23/12/2026, non ancora visto in gioco; una foto sola, di fronte: retro e sporgenze stimati |
| Galatone | `galatone_caduti` | 23/12/2026, non ancora visto in gioco; una foto intera sola, di fronte: fianchi e retro stimati |
| Copertino | `copertino_caduti` | 23/12/2026, non ancora visto in gioco; tre cartoline degli anni Settanta-Ottanta: lato est, fianco destro del fante e retro del gruppo stimati |
| Gallipoli | `gallipoli_caduti` | 23/12/2026, non ancora visto in gioco; tre foto di visitatori: i due lati che non mostrano sono fatti uguali agli altri |
| Otranto | `otranto_eroi` | 24/12/2026, non ancora visto in gioco; due foto intere e due primi piani: retro e lati della fascia di bronzo stimati |
| Ugento | `ugento_caduti` | 25/12/2026, non ancora visto in gioco; una tavola di concorso sola, di fronte: retro, profondità e riquadro stimati |
| Maglie | `maglie_capece` | 25/12/2026, non ancora visto in gioco; statua di una persona vera, fatta perché l'utente l'ha chiesto: volti generici e tunica al ragazzo; quattro foto libere, dietro e lato est stimati |
| Tuglie | `tuglie_monumento_caduti` | 22/12/2026, fatto con la piazza da un'altra sessione |
| Leuca | `leuca_papa` | 23/12/2026, senza Blender (`Tools/modelli/leuca_papa.py`: vesti con `scolpire.py`, testa e mani MakeHuman CC0), non ancora visto in gioco |
| Leuca | `leuca_colonna`, `leuca_porticato`, `leuca_croce_1901`, `leuca_croce_pietrina`, `leuca_colonna_romana` | 23/12/2026, senza Blender (statua con `Tools/modelli/scolpire.py`), non ancora visti in gioco |
