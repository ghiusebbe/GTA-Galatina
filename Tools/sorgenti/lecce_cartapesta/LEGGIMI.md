# Bottega della cartapesta (Lecce) — note

Ricetta: `Modelli/lecce_cartapesta.py`. È un luogo **inventato**: nessuna bottega vera copiata, nessuna foto usata, nessun artigiano o marchio vero.
Serve a due missioni: `s_lecce_cartapesta` («Il santo di cartapesta») e `s_galatone_mozart` («Il Mozart di Galatone»).

## Posizione
- Angolo fra Vico dei Crety e Via Malennio: una casa bassa vera (5,1 m di gronda sulla Carta Tecnica) con uno spiazzo libero davanti. Il punto è 3 m dentro la porta.
- **Prima** il luogo cadeva in mezzo a Viale Marconi e la vecchia scatola di pietra chiudeva mezza strada: per questo è stato spostato (24/12/2026).
- La facciata guarda a levante (`heading` 289,9). Nella ricetta `x` va a destra di chi guarda e `d` verso lo spiazzo:
  **est = 0,340x + 0,940d, nord = 0,940x - 0,340d**.
- Il modello prende solo l'ala sullo spiazzo; il braccio della casa su Vico dei Crety resta della mappa: `python3 Tools/stacca_case.py lecce_cartapesta`.
  Va rilanciato se si reimporta Lecce.
- `terrenoVero`: lì la pendenza è circa l'1% e il terreno resta com'è; i muri scendono sotto terra quanto basta.

## Punti delle missioni (est, nord dal luogo)
Inizio (2,7, -5,5), chi dà il lavoro (1,2, -3,2), furgone (7,5, 3,9), ladri (10,0, 14,4). Gli `offset` non girano con `heading`: se si sposta la bottega vanno
rifatti. Dal posto nuovo la consegna a Galatina dura circa 445 secondi: il tempo della missione è passato da 510 a 560.

## Come si lavora la cartapesta
Le quattro statue in fila mostrano le fasi: paglia legata, carta incollata, gesso, colore.
- Trovato nelle fonti: fogli di carta incollati e lasciati asciugare all'aria, colla di farina con l'allume («ponnula»), i ferri caldi passati sulla carta
  («focheggiatura»): per questo c'è il braciere coi ferri.
- **Da ricontrollare**: anima di paglia e filo di ferro, forme di gesso per teste e mani. Sono messe a memoria, le fonti lette non le confermano.
- Fonti, lette solo nel riassunto della ricerca (da ricontrollare anche queste): [Google Arts & Culture](https://artsandculture.google.com/story/NAVhgJOARBgA8A?hl=it),
  [idealista](https://www.idealista.it/news/node/160049), [Museo della Cartapesta](https://cultura.gov.it/luogo/museo-della-cartapesta),
  [Visit Italy](https://www.visititaly.eu/it/arte-e-cultura/made-in-italy-4-produzioni-dell-artigianato-salentino-), [Italia su Misura](https://italia-sumisura.it/en/?p=2875).

## Teste
Tre visi vengono dai passanti `folla_uomo_02`, `folla_uomo_05` e `folla_donna_03` (Microsoft Rocketbox, licenza MIT), senza capelli e molto semplificati; occhi, sopracciglia
e labbra sono macchie posate sopra (`tratti`). Nessuna persona vera.

## Peso
66 mila triangoli, 25 mila da lontano, 312 di collisioni.

## Controllato
- Si entra dal portone, si gira dentro e si esce dalla porta piccola senza incastrarsi; punti delle missioni liberi; nessun buco nei muri; foto aerea.
- **Non provata in gioco.**
