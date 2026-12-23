# Monumenti da fare, dal più pronto al meno pronto

Situazione al 23/12/2026. Oggi in gioco questi monumenti sono al posto giusto ma hanno tutti **lo stesso modello generico** (`monumento_caduti`).
Coordinate e codici: OpenStreetMap (`w` = sagoma, `n` = punto). "Vista" = foto aperta e guardata; "pista" = letto solo nel riassunto di una ricerca, **da ricontrollare**.

| # | Paese | OSM | Lat, lon | Foto libere (Wikimedia Commons) | Che cos'è |
|---|---|---|---|---|---|
| 7 | Gallipoli, Caduti del Mare | n4083169794 | 40.0567726, 17.9842425 | nessuna trovata | da vedere |
| 8 | Salice Salentino | w243192606 | 40.3854390, 17.9626085 | nessuna trovata | **Fermo: serve una foto dell'utente.** Nelle foto aeree (viste) è un piazzaletto chiaro e moderno di circa 15 m, palme ai due lati, una piattaforma girata rispetto alla strada e forse muri ad angolo: da terra non si sa com'è. **Pista**: inaugurato nel 1971 (archivio foto del Comune, pagina ora sparita). Cercato a vuoto il 23/12/2026: Delcampe, SIGEC (20 schede), Pietre della Memoria, Spazio Aperto Salento, Panoramax; Commons e archive.org non rispondevano. Non confonderlo col monumento ai Caduti sul Lavoro del 2023, che è in un'altra piazza |
| 9 | Corsano | w378906493 | 39.8907168, 18.3651920 | nessuna trovata | **Fermo: serve una foto dell'utente.** Nelle foto aeree (viste) è chiaro, con una base di circa 2 m, sottile e alto (ombra lunga), in mezzo al giardinetto triangolare di Piazza dei Caduti; nelle aeree cade 1-3 m a ovest del punto. Da terra non si sa com'è. Cercato a vuoto il 23/12/2026: Delcampe (sei cartoline guardate, nessuna lo mostra), Wikipedia, Pietre della Memoria, Il Gallo, Panoramax; il sito del Comune rifiuta (403), Commons rispondeva 429 |
| 10 | Castro, vittime in mare | w399072252 | 40.0059502, 18.4267005 | nessuna trovata | da vedere |
| 11 | Ugento, seconda guerra | n13092939207 | 39.9318536, 18.1589151 | nessuna sicura (tre "Ugento - Comune di Ugento - 2023-09-22" non aperte) | da vedere |

**Da quale partire**: nessuno di questi ha abbastanza foto libere per misurarlo; una prima ricerca del 23/12/2026 su Castro, Ugento e Caduti del Mare non ha dato foto (per Ugento c'è solo la scheda ICCD12428912, che è una lapide della prima guerra, non questo). Prima cerca articoli di restauro, blog e associazioni locali (a Casarano sono bastati); poi chiedi all'utente tre o quattro
foto (davanti, di lato, dietro, primo piano della figura). Qui servono solo foto sue. A Galatone, per la base,
è servito un fermo immagine di un telegiornale locale: si guarda e si misura, ma ha tutti i diritti riservati e non entra né nel progetto né nell'anteprima.

## Da sapere

- **Cartoline in vendita** (Delcampe: "<paese> monumento ai caduti"): a Copertino hanno dato le tre viste che nessun archivio libero aveva. Sono coi diritti riservati: si guardano e si
  misurano nello scratchpad, mai nel progetto né nell'anteprima. Le altre piazze della lista ne hanno quasi di sicuro.
- **Foto di visitatori**: le pagine di Wanderlog ("<paese> war memorial") ne hanno di grandi, scattate col telefono e di pochi anni fa: a Gallipoli sono bastate loro. Tutti i diritti riservati, stesse regole delle cartoline.
- **Schede del Catalogo generale dei beni culturali** (`sigecweb.beniculturali.it/sigec/item/print/<codice>`): il 22/12/2026 rispondevano 503, il 23 si aprono: sono PDF, si leggono con
  `pdftotext -layout`. Hanno storia, autore, che cosa c'era e che cosa è stato tolto, di rado le misure. Letta: ICCD14311218 (Gallipoli). Da provare per Lecce e gli altri paesi: ICCD11428808, ICCD11428817, ICCD12428563, ICCD14311178.
- **Commons**: l'originale può rispondere 429 ("use thumbnail sizes") mentre la miniatura da 1280 si scarica subito.
- `rete.comuni-italiani.it` ha la pagina solo per Galatina: per gli altri paesi dà 404.

## Altri, oltre ai caduti

| Che cosa | OSM | Nota |
|---|---|---|
| Otranto, Monumento agli Eroi | n3076573979 | in gioco è una statua generica (40.1467472, 18.4906408) |
| Ugento, "L'Emigrante" | n12790375065 | statua generica (39.9296812, 18.1600343) |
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
| Tuglie | `tuglie_monumento_caduti` | 22/12/2026, fatto con la piazza da un'altra sessione |
| Leuca | `leuca_colonna`, `leuca_porticato`, `leuca_croce_1901`, `leuca_croce_pietrina`, `leuca_colonna_romana` | 23/12/2026, senza Blender (statua con `Tools/modelli/scolpire.py`), non ancora visti in gioco |
