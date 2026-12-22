# Monumenti da fare, dal più pronto al meno pronto

Situazione al 22/12/2026. Oggi in gioco questi monumenti sono al posto giusto ma hanno tutti **lo stesso modello generico** (`monumento_caduti`).
Coordinate e codici: OpenStreetMap (`w` = sagoma, `n` = punto). "Vista" = foto aperta e guardata; "pista" = letto solo nel riassunto di una ricerca, **da ricontrollare**.

| # | Paese | OSM | Lat, lon | Foto libere (Wikimedia Commons) | Che cos'è |
|---|---|---|---|---|---|
| 1 | Lecce, Piazza d'Italia | w299717893 | 40.3490326, 18.1732518 | tante: 64 risultati cercando "monumento caduti Lecce", categoria "Monumento ai caduti (Lecce)" | **Vista**: grande monumento di pietra scura. Obelisco al centro con un braciere rosso in cima e una croce incisa; ai lati due ali basse con lastre bianche dei nomi fra colonnine, chiuse da due pilastri con palma e corona; gradinata. Davanti all'obelisco una Vittoria alata di bronzo verde, seduta di lato con una palma, e due vasi chiari su piedistallo |
| 2 | Casarano | w204276189 | 40.0075405, 18.1631621 | una: "File:Vittoria alata.jpg", CC BY-SA 4.0. Esiste, non vista (errore 429) | **Pista**: base di tre gradini, piedistallo, cippo alto; in cima una Vittoria alata di bronzo di circa 4 m, una seconda figura di bronzo (o un'aquila) davanti in basso |
| 3 | Soleto | w424246246 | 40.1883392, 18.2096125 | una piccola: "File:Soletocaduti.jpg", 568×424, pubblico dominio | **Vista**: due lastre bianche alte e strette con in mezzo un rilievo di terracotta a figure intrecciate, su un basamento basso e largo con la scritta; recinto di paletti e catene. Moderno: niente bronzo |
| 4 | Galatone | w410272637 | 40.1497030, 18.0707217 | una: "File:Monumento ai caduti, Galatone (LE).jpg", pubblico dominio, 2008. Esiste, non vista (errore 429) | **Pista**: allegoria della morte del soldato |
| 5 | Copertino | w286634418 | 40.2718479, 18.0488999 | nessuna trovata | da vedere |
| 6 | Gallipoli | n4800645658 | 40.0563849, 17.9882798 | nessuna trovata | **Pista**: fontana con obelisco, inaugurata nel 1924 |
| 7 | Gallipoli, Caduti del Mare | n4083169794 | 40.0567726, 17.9842425 | nessuna trovata | da vedere |
| 8 | Salice Salentino | w243192606 | 40.3854390, 17.9626085 | nessuna trovata | da vedere |
| 9 | Corsano | w378906493 | 39.8907168, 18.3651920 | nessuna trovata | da vedere |
| 10 | Castro, vittime in mare | w399072252 | 40.0059502, 18.4267005 | nessuna trovata | da vedere |
| 11 | Ugento, seconda guerra | n13092939207 | 39.9318536, 18.1589151 | nessuna sicura (tre "Ugento - Comune di Ugento - 2023-09-22" non aperte) | da vedere |

**Da quale partire**: Lecce, l'unico con foto da ogni lato. Per Casarano, Soleto e Galatone una foto sola non basta a misurare: prima chiedi all'utente tre o quattro
foto. Dal 5 in giù servono foto sue.

## Da sapere

- **Lecce**: OSM dice `height=5`, ma in foto l'obelisco è molto più alto: non usarlo per la scala. Autore: Commons scrive Eugenio Maccagnani, 1928; un'altra ricerca
  dava un altro nome per Piazza d'Italia. Da ricontrollare. È grande: guarda sull'ortofoto quanto spazio occupano le due ali, il modello generico è molto più piccolo.
- **Schede del Catalogo generale dei beni culturali** (`sigecweb.beniculturali.it/sigec/item/print/<codice>`): il 22/12/2026 rispondevano tutte 503. Quando tornano hanno
  misure, autore e materiali. Sicura per Casarano: ICCD14311189. Da provare per Lecce e gli altri paesi: ICCD11428808, ICCD11428817, ICCD12428563, ICCD14311218, ICCD14311178.
- `rete.comuni-italiani.it` ha la pagina solo per Galatina: per gli altri paesi dà 404.

## Altri, oltre ai caduti

| Che cosa | OSM | Nota |
|---|---|---|
| Nardò, tempietto dell'Osanna | w417662567 | oggi non è disegnato: è un tempietto a colonne, metodo delle chiese e non questo |
| Otranto, Monumento agli Eroi | n3076573979 | in gioco è una statua generica (40.1467472, 18.4906408) |
| Ugento, "L'Emigrante" | n12790375065 | statua generica (39.9296812, 18.1600343) |
| Statue e busti di persone vere (Lecce, Maglie, Tricase, Galatina...) | in `Tools/monumenti.py` | restano generici: prima di farne una si chiede all'utente |

## Fatti

| Paese | Id | Quando |
|---|---|---|
| Galatina | `galatina_caduti` | 22/12/2026, non ancora visto in gioco |
