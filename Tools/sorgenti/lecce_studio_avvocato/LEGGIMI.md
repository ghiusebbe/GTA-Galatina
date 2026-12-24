# Studio dell'avv. Carrozzo (Lecce) — note

Ricetta: `Modelli/lecce_studio_avvocato.py`. È un luogo **inventato**: nessun palazzo vero copiato, nessuna foto usata, nessuna persona o studio vero.
Serve a due missioni: `c2_07_l_asta` («L'asta») e `c3_01_lu_bursone` («Il borsone giallo»).

## Posizione
- Angolo fra Via degli Ammirati e Vico dei Maresgalli, davanti alla Piazzetta Raimondello Orsini. Lì c'è una casa vera: il modello ne prende la pianta sulla strada.
- **Prima** il luogo cadeva in mezzo a Via degli Ammirati e la vecchia scatola di pietra la chiudeva: per questo è stato spostato (24/12/2026).
- La facciata guarda a tramontana (`heading` 169,3). Nella ricetta `x` va a destra di chi guarda e `d` verso la piazzetta:
  **est = -0,983x - 0,185d, nord = -0,185x + 0,983d**.
- Dietro e a levante restano le case della mappa: `python3 Tools/stacca_case.py lecce_studio_avvocato`. Va rilanciato se si reimporta Lecce.
- `terrenoVero`: il terreno resta com'è; i muri scendono sotto terra quanto basta.
- Foto aerea: nel 2019 (presa quasi a piombo) il contorno combacia col tetto; nel 2016 e nel 2023 i tetti sono inclinati di 4-5 metri verso levante e
  sembra che il modello copra il vicolo: non è così.

## Che cosa è inventato
- La casa vera ha la gronda a circa 6,3 m dalla strada (Carta Tecnica). Il palazzetto è **più alto apposta**: 9,25 m col parapetto, per il piano nobile coi tre balconi.
- Facciata sul modo dei palazzetti leccesi del Settecento: portone a punte di diamante, balconi a petto d'oca su mensole, colonna sullo spigolo.
  Lo stemma (una ruota di carro) e la data 1742 non sono di nessuno.
- Dentro: androne con la volta e la scala, studio con libreria, scrivania e mappa del catasto (sei terreni rossi attorno a uno verde), sala d'attesa con le
  aste in bacheca. La porta in cima alla scala è chiusa.

## Punti delle missioni (est, nord dal luogo)
Inizio dell'asta (-0,3, 5,7), Carrozzo (-0,3, 1,4), ritorno (-0,3, 3,4); consegna del borsone (0, 2,8), uomini di Torino (3,6, 18,5).
Gli `offset` non girano con `heading`: se si sposta lo studio vanno rifatti.

## Da sapere
- La vetrina generata «La Stamperia» (`lecce_la_tipoglafia`) cade sul muro di ponente del modello: il gioco non la disegna sui muri dei modelli.
- La volta a stella è `volta_stella` in `Modelli/scultura.py`, la stessa della Bottega della cartapesta.

## Peso
49 mila triangoli, 20 mila da lontano, 612 di collisioni.

## Controllato
- Si entra dal portone, si va nelle due stanze e in cima alla scala senza incastrarsi; punti delle missioni liberi; nessun buco nei muri; foto aerea.
- **Non provato in gioco.**
